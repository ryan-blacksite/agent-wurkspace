import { test } from "node:test";
import assert from "node:assert/strict";
import {
  AGENT_FENCED_PATHS,
  findDisallowedFiles,
  isPathAllowed,
  normalizeRepoPath,
  runPrBridge,
  sanitizeBranchName,
  validateBranchName,
} from "./pr-bridge.mjs";

const ALLOWED = ["service/doorbells/", "scripts/watcher/"];

// Fake deps: git/gh/fs are in-memory. pushBranch records calls (never forced:
// the fake has no force flag, mirroring the real wiring which runs plain
// `git push origin <branch>`).
function makeDeps(overrides = {}) {
  const state = {
    request: { branch: "alex/my-work", title: "My work", body: "Details" },
    requestRemoved: false,
    files: ["service/doorbells/webhook.ts"],
    pushes: [],
    pushError: null,
    openPr: null,
    created: [],
    updated: [],
    inbox: new Map(),
    eliNotes: [],
  };
  const deps = {
    agentId: "alex",
    baseBranch: "main",
    allowedPrefixes: [...ALLOWED],
    readPrRequest: () => state.request,
    removePrRequest: () => {
      state.requestRemoved = true;
    },
    listChangedFiles: () => [...state.files],
    pushBranch: async (branch) => {
      state.pushes.push(branch);
      if (state.pushError) throw state.pushError;
    },
    findOpenPr: async () => state.openPr,
    createPr: async (input) => {
      state.created.push(input);
      return { number: 42, url: "https://github.com/o/r/pull/42" };
    },
    updatePr: async (number, input) => {
      state.updated.push({ number, input });
      return { number, url: `https://github.com/o/r/pull/${number}` };
    },
    writeInboxFile: (filename, body) => {
      state.inbox.set(filename, body);
    },
    postEliNote: (line) => {
      state.eliNotes.push(line);
    },
  };
  // Overrides for scenario data (request, files, openPr, pushError, ...) go to
  // `state`; everything else (agentId, allowedPrefixes, dep functions) to `deps`.
  for (const [key, value] of Object.entries(overrides)) {
    if (Object.hasOwn(state, key)) state[key] = value;
    else deps[key] = value;
  }
  return { deps, state };
}

test("happy path pushes, creates the PR, reports to inbox and Eli", async () => {
  const { deps, state } = makeDeps();
  const result = await runPrBridge(deps);
  assert.equal(result.status, "pushed");
  assert.equal(result.prUrl, "https://github.com/o/r/pull/42");
  assert.deepEqual(state.pushes, ["alex/my-work"]);
  assert.equal(state.created.length, 1);
  assert.equal(state.created[0].branch, "alex/my-work");
  assert.equal(state.created[0].base, "main");
  assert.equal(state.created[0].title, "My work");
  assert.ok(state.inbox.has("pr-bridge-alex-my-work.md"));
  assert.match(state.inbox.get("pr-bridge-alex-my-work.md"), /https:\/\/github\.com\/o\/r\/pull\/42/);
  assert.equal(state.eliNotes.length, 1);
  assert.match(state.eliNotes[0], /alex\/my-work.*pull\/42/);
  assert.equal(state.requestRemoved, true);
});

test("updates the open PR for the branch instead of opening a second one", async () => {
  const { deps, state } = makeDeps({
    openPr: { number: 7, url: "https://github.com/o/r/pull/7" },
  });
  const result = await runPrBridge(deps);
  assert.equal(result.status, "pushed");
  assert.equal(result.updated, true);
  assert.equal(result.prUrl, "https://github.com/o/r/pull/7");
  assert.equal(state.created.length, 0);
  assert.equal(state.updated.length, 1);
  assert.equal(state.updated[0].number, 7);
  assert.equal(state.updated[0].input.title, "My work");
});

test("refuses the base branch and pushes nothing", async () => {
  const { deps, state } = makeDeps({ request: { branch: "main", title: "T", body: "" } });
  const result = await runPrBridge(deps);
  assert.equal(result.status, "refused");
  assert.match(result.reason, /protected|base branch/);
  assert.deepEqual(state.pushes, []);
  assert.equal(state.created.length, 0);
  assert.ok([...state.inbox.keys()].some((k) => k.startsWith("pr-bridge-refused-")));
  assert.equal(state.eliNotes.length, 1);
  assert.equal(state.requestRemoved, true);
});

test("refuses someone else's branch and pushes nothing", async () => {
  const { deps, state } = makeDeps({
    request: { branch: "kori/sneaky", title: "T", body: "" },
  });
  const result = await runPrBridge(deps);
  assert.equal(result.status, "refused");
  assert.match(result.reason, /must start with 'alex\/'/);
  assert.deepEqual(state.pushes, []);
  assert.equal(state.created.length, 0);
  assert.equal(state.requestRemoved, true);
});

test("refuses files outside the fence and names them, pushes nothing", async () => {
  const { deps, state } = makeDeps({
    files: ["service/doorbells/webhook.ts", "contract/office-state.schema.json", "unreal/map.umap"],
  });
  const result = await runPrBridge(deps);
  assert.equal(result.status, "refused");
  assert.match(result.reason, /outside your fenced paths/);
  assert.match(result.reason, /contract\/office-state\.schema\.json/);
  assert.match(result.reason, /unreal\/map\.umap/);
  assert.deepEqual(state.pushes, []);
  assert.equal(state.created.length, 0);
  const refused = [...state.inbox.values()].join("\n");
  assert.match(refused, /Nothing was pushed/);
});

test("refuses path traversal and absolute paths as outside the fence", async () => {
  const { deps, state } = makeDeps({ files: ["../outside.txt", "/etc/passwd", "C:\\temp\\x.txt"] });
  const result = await runPrBridge(deps);
  assert.equal(result.status, "refused");
  assert.deepEqual(state.pushes, []);
});

test("a rejected push is reported, never forced or retried", async () => {
  const { deps, state } = makeDeps({ pushError: new Error("non-fast-forward") });
  const result = await runPrBridge(deps);
  assert.equal(result.status, "push-failed");
  assert.match(result.reason, /non-fast-forward/);
  assert.deepEqual(state.pushes, ["alex/my-work"]);
  assert.equal(state.created.length, 0);
  assert.ok(state.inbox.has("pr-bridge-push-failed-alex-my-work.md"));
  assert.equal(state.eliNotes.length, 1);
  assert.match(state.eliNotes[0], /push rejected/);
  assert.equal(state.requestRemoved, true);
});

test("no request means no work and no side effects", async () => {
  const { deps, state } = makeDeps({ request: null });
  const result = await runPrBridge(deps);
  assert.equal(result.status, "no-request");
  assert.deepEqual(state.pushes, []);
  assert.equal(state.inbox.size, 0);
  assert.equal(state.eliNotes.length, 0);
  assert.equal(state.requestRemoved, false);
});

test("empty diff and missing title are refused without pushing", async () => {
  const empty = makeDeps({ files: [] });
  assert.equal((await runPrBridge(empty.deps)).status, "refused");
  assert.deepEqual(empty.state.pushes, []);

  const noTitle = makeDeps({ request: { branch: "alex/x", title: "  ", body: "" } });
  assert.equal((await runPrBridge(noTitle.deps)).status, "refused");
  assert.deepEqual(noTitle.state.pushes, []);
});

test("unknown agent fails closed until fenced paths are configured", async () => {
  const { deps } = makeDeps({ agentId: "derek", allowedPrefixes: undefined });
  await assert.rejects(() => runPrBridge(deps), /no fenced paths configured for agent 'derek'/);
});

test("starter map covers alex and fails closed for unlisted agents", () => {
  assert.deepEqual(AGENT_FENCED_PATHS.alex, ["service/doorbells/", "scripts/watcher/"]);
  assert.ok(AGENT_FENCED_PATHS.bridget.includes("unreal/") && AGENT_FENCED_PATHS.bridget.includes("layout/"));
  assert.ok(isPathAllowed("tests/layout-decor.test.mjs", AGENT_FENCED_PATHS.bridget));
  assert.equal(AGENT_FENCED_PATHS.derek, undefined);
});

test("max fence is narrower than bridget and covers the minimap plugin paths", () => {
  const maxPaths = AGENT_FENCED_PATHS.max;
  assert.ok(isPathAllowed("unreal/Plugins/WurkitMinimap/Source/WurkitMinimap/Private/Foo.cpp", maxPaths));
  assert.ok(isPathAllowed("unreal/Content/Minimap/fixtures/floor_collection.json", maxPaths));
  assert.ok(isPathAllowed("tests/minimap.test.mjs", maxPaths));
  assert.ok(isPathAllowed("layout/floor2.json", maxPaths));
  assert.ok(isPathAllowed("tests/layout-floor2.test.mjs", maxPaths));
  assert.equal(isPathAllowed("unreal/map.umap", maxPaths), false);
  assert.equal(isPathAllowed("unreal/OtherPlugin/x.uplugin", maxPaths), false);
  assert.ok(isPathAllowed("unreal/Plugins/WurkitMinimap/x", AGENT_FENCED_PATHS.bridget));
});

test("validateBranchName accepts own branches, rejects main and others", () => {
  assert.equal(validateBranchName("alex", "alex/my-work"), null);
  assert.equal(validateBranchName("Alex", "ALEX/my-work"), null);
  assert.match(validateBranchName("alex", "main"), /protected|base branch/);
  assert.match(validateBranchName("alex", "master"), /protected/);
  assert.match(validateBranchName("alex", "kori/work", "main"), /must start with/);
  assert.match(validateBranchName("alex", "alex"), /must start with/);
  assert.match(validateBranchName("alex", ""), /non-empty branch/);
  assert.throws(() => validateBranchName("", "alex/x"), /agentId is required/);
});

test("path helpers allow the fence, block escapes and near-misses", () => {
  assert.equal(isPathAllowed("service/doorbells/webhook.ts", ALLOWED), true);
  assert.equal(isPathAllowed("scripts/watcher/pr-bridge.mjs", ALLOWED), true);
  assert.equal(isPathAllowed("service/doorbells", ALLOWED), true);
  assert.equal(isPathAllowed("service/other.ts", ALLOWED), false);
  assert.equal(isPathAllowed("service/doorbells-evil/x.ts", ALLOWED), false);
  assert.equal(isPathAllowed("scripts/watcher-bak/x.mjs", ALLOWED), false);
  assert.equal(isPathAllowed("service\\doorbells\\w.ts", ALLOWED), true);
  assert.equal(normalizeRepoPath("../x"), null);
  assert.equal(normalizeRepoPath("/etc/passwd"), null);
  assert.deepEqual(findDisallowedFiles(["service/doorbells/a.ts", "unreal/b"], ALLOWED), ["unreal/b"]);
  assert.equal(sanitizeBranchName("alex/my work!"), "alex-my-work");
});
