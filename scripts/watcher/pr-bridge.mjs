// Push/PR bridge for fenced PC agents (Kori, Katrina, Derek, Quinn, Zane, Bridget, Max, Alex).
//
// Fenced agents can commit on their own branch but have no GitHub credentials and no
// network, so they cannot push or open a PR. The flow:
//
//   1. The agent commits on its own branch and writes outbox/pr-request.json:
//      { "branch": "alex/my-work", "title": "...", "body": "..." }.
//   2. The watcher (outside the fence, with credentials) runs this script. It checks
//      the branch is the agent's own (starts with "<agentId>/"), is not the base
//      branch, and that the branch's commits only touch that agent's fenced paths.
//   3. It pushes with plain `git push origin <branch>`. Never force-push. A rejected
//      push is reported back, never retried around.
//   4. It opens the PR with gh (or updates the open one for that branch), base = base.
//   5. It writes the PR link into the agent's inbox/ folder. The caller posts one
//      line on Eli #1 (this module returns the line; the CLI prints it).
//   6. Bad requests (protected branch, someone else's branch, files outside the
//      fence) are refused: the reason is written to inbox/ and nothing is pushed.
//
// The base branch always comes from watcher config, never from pr-request.json:
// letting the request pick the base would let it shrink the diff and hide files.
// Retries are safe: push of an already-pushed branch is a no-op, and an existing
// open PR is updated instead of duplicated.
//
// All git/gh/fs access is injected through `deps` so unit tests run offline with
// fakes. `run-pr-bridge.mjs` next to this file wires the real commands.

export const DEFAULT_BASE_BRANCH = "main";
export const PR_REQUEST_FILENAME = "pr-request.json";

// Starter map of agent -> repo paths that agent may touch. Kori owns this map;
// the watcher passes the agent's entry as `allowedPrefixes` (explicit config
// always wins over this map). Unknown agents fail closed: no entry means every
// file is refused until someone configures the agent.
export const AGENT_FENCED_PATHS = {
  alex: ["service/doorbells/", "scripts/watcher/"],
  kori: ["contract/", "service/"],
  quinn: ["service/mock/"],
  katrina: ["blender/"],
  bridget: [
    "unreal/",
    "layout/",
    "tests/layout-stairs.test.mjs",
    "tests/layout-exterior-glass.test.mjs",
    "tests/layout-decor.test.mjs",
  ],
  max: [
    "unreal/Plugins/WurkitMinimap/",
    "unreal/Content/Minimap/",
    "tests/minimap.test.mjs",
    "layout/",
    "tests/layout-floor2.test.mjs",
  ],
  zane: ["tests/"],
};

const PROTECTED_BRANCHES = new Set(["main", "master"]);
const MAX_LISTED_FILES = 10;

/** Filename-safe form of a branch name for inbox/ reports. */
export function sanitizeBranchName(branch) {
  const safe = String(branch ?? "")
    .replace(/[^a-zA-Z0-9._-]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 80);
  return safe || "branch";
}

/**
 * Null when the branch is acceptable, otherwise the refusal reason.
 * The branch must be the agent's own ("<agentId>/...") and must not be the
 * base branch or another protected branch.
 */
export function validateBranchName(agentId, branch, baseBranch = DEFAULT_BASE_BRANCH) {
  if (typeof agentId !== "string" || agentId.trim() === "") {
    throw new Error("agentId is required");
  }
  if (typeof branch !== "string" || branch.trim() === "") {
    return "pr-request needs a non-empty branch";
  }
  if (branch.includes("..")) {
    return `branch '${branch}' is not a valid branch name`;
  }
  const base = baseBranch || DEFAULT_BASE_BRANCH;
  if (branch === base) {
    return `branch '${branch}' is the base branch; commit on your own branch starting with '${agentId}/'`;
  }
  if (PROTECTED_BRANCHES.has(branch)) {
    return `branch '${branch}' is protected; commit on your own branch starting with '${agentId}/'`;
  }
  if (!branch.toLowerCase().startsWith(`${agentId.toLowerCase()}/`)) {
    return `branch '${branch}' is not yours; it must start with '${agentId}/'`;
  }
  return null;
}

/** Normalize a repo-relative path to posix form. Null when it escapes the repo. */
export function normalizeRepoPath(p) {
  if (typeof p !== "string") return null;
  let s = p.replace(/\\/g, "/").trim();
  s = s.replace(/^\.\/+/g, "");
  if (s === "" || s === ".") return null;
  if (s.startsWith("/") || /^[A-Za-z]:[\\/]/.test(s)) return null;
  const parts = s.split("/").filter((seg) => seg !== "" && seg !== ".");
  if (parts.some((seg) => seg === "..")) return null;
  if (parts.length === 0) return null;
  return parts.join("/");
}

function normalizePrefix(prefix) {
  const n = normalizeRepoPath(prefix);
  if (!n) return null;
  return { dir: String(prefix).replace(/\\/g, "/").trim().endsWith("/"), path: n };
}

/** True when a repo file sits inside one of the allowed prefixes. */
export function isPathAllowed(file, allowedPrefixes) {
  const n = normalizeRepoPath(file);
  if (!n) return false;
  for (const raw of allowedPrefixes ?? []) {
    const prefix = normalizePrefix(raw);
    if (!prefix) continue;
    if (prefix.dir) {
      if (n === prefix.path || n.startsWith(`${prefix.path}/`)) return true;
    } else if (n === prefix.path || n.startsWith(`${prefix.path}/`)) {
      return true;
    }
  }
  return false;
}

/** Every file in `files` that sits outside `allowedPrefixes`, in order. */
export function findDisallowedFiles(files, allowedPrefixes) {
  return (files ?? []).filter((f) => !isPathAllowed(f, allowedPrefixes));
}

function refusalFilename(branch) {
  return branch ? `pr-bridge-refused-${sanitizeBranchName(branch)}.md` : "pr-bridge-refused.md";
}

/**
 * One bridge pass. Reads one pr-request, validates, pushes, opens/updates the
 * PR, reports to inbox/ and returns the one line for Eli #1 as `eliNote`.
 *
 * All side effects go through `deps` (each may be sync or async):
 *   readPrRequest() -> { branch, title, body } | null
 *   removePrRequest()
 *   listChangedFiles(branch) -> string[] (files changed on branch vs base)
 *   pushBranch(branch) (plain push; must never force-push)
 *   findOpenPr(branch) -> { number, url } | null
 *   createPr({ branch, title, body, base }) -> { number, url }
 *   updatePr(prNumber, { title, body }) -> { number, url }
 *   writeInboxFile(filename, body)
 *   postEliNote(line)
 */
export async function runPrBridge(deps) {
  const agentId = deps?.agentId;
  if (typeof agentId !== "string" || agentId.trim() === "") {
    throw new Error("agentId is required");
  }
  const base = deps.baseBranch || DEFAULT_BASE_BRANCH;
  const allowedPrefixes =
    deps.allowedPrefixes ?? AGENT_FENCED_PATHS[agentId.toLowerCase()] ?? null;
  if (!Array.isArray(allowedPrefixes) || allowedPrefixes.length === 0) {
    throw new Error(`no fenced paths configured for agent '${agentId}'`);
  }
  for (const fn of [
    "readPrRequest",
    "removePrRequest",
    "listChangedFiles",
    "pushBranch",
    "findOpenPr",
    "createPr",
    "updatePr",
    "writeInboxFile",
    "postEliNote",
  ]) {
    if (typeof deps[fn] !== "function") throw new Error(`deps.${fn} is required`);
  }

  const req = await deps.readPrRequest();
  if (req == null) return { status: "no-request" };

  const fail = async (reason, branch) => {
    const body = [
      `PR bridge: request refused.`,
      ``,
      `Reason: ${reason}`,
      branch ? `Branch: ${branch}` : ``,
      ``,
      `Fix the request and write a new ${PR_REQUEST_FILENAME}. Nothing was pushed.`,
      ``,
    ]
      .filter((line, i, arr) => !(line === "" && arr[i - 1] === ""))
      .join("\n");
    await deps.writeInboxFile(refusalFilename(branch), body);
    const eliNote = `pr bridge: ${agentId} request refused${branch ? ` (${branch})` : ""}: ${reason}`;
    await deps.postEliNote(eliNote);
    await deps.removePrRequest();
    return { status: "refused", reason, ...(branch ? { branch } : {}) };
  };

  if (typeof req !== "object") {
    return fail("pr-request must be an object with { branch, title, body }", null);
  }
  const branch = req.branch;
  const title = typeof req.title === "string" ? req.title.trim() : "";
  const body = req.body === undefined ? "" : req.body;
  const branchProblem = validateBranchName(agentId, branch, base);
  if (branchProblem) return fail(branchProblem, typeof branch === "string" ? branch : null);
  if (title === "") return fail("pr-request needs a non-empty title", branch);
  if (typeof body !== "string") return fail("pr-request body must be a string", branch);

  const files = await deps.listChangedFiles(branch);
  if (!Array.isArray(files)) throw new Error("deps.listChangedFiles must return an array");
  if (files.length === 0) {
    return fail(`branch '${branch}' has no file changes vs '${base}'`, branch);
  }
  const bad = findDisallowedFiles(files, allowedPrefixes);
  if (bad.length > 0) {
    const shown = bad.slice(0, MAX_LISTED_FILES).join(", ");
    const more = bad.length > MAX_LISTED_FILES ? ` (+${bad.length - MAX_LISTED_FILES} more)` : "";
    return fail(
      `branch '${branch}' touches files outside your fenced paths (${shown}${more}); your paths are ${allowedPrefixes.join(", ")}`,
      branch,
    );
  }

  try {
    await deps.pushBranch(branch);
  } catch (err) {
    const reason = `push of '${branch}' was rejected: ${err?.message ?? err}`;
    const report = [
      `PR bridge: push failed.`,
      ``,
      `Reason: ${reason}`,
      `Branch: ${branch}`,
      ``,
      `The push was not retried or forced. Fix the branch (e.g. rebase on '${base}') and write a new ${PR_REQUEST_FILENAME}.`,
      ``,
    ].join("\n");
    await deps.writeInboxFile(`pr-bridge-push-failed-${sanitizeBranchName(branch)}.md`, report);
    const eliNote = `pr bridge: ${agentId} push rejected for ${branch}: ${err?.message ?? err}`;
    await deps.postEliNote(eliNote);
    await deps.removePrRequest();
    return { status: "push-failed", reason, branch };
  }

  const existing = await deps.findOpenPr(branch);
  let pr;
  let updated = false;
  if (existing) {
    pr = await deps.updatePr(existing.number, { title, body });
    updated = true;
  } else {
    pr = await deps.createPr({ branch, title, body, base });
  }
  if (!pr || typeof pr.url !== "string" || typeof pr.number !== "number") {
    throw new Error("gh step must return { number, url }");
  }
  const report = [
    `PR bridge: your branch is up.`,
    ``,
    `Branch: ${branch}`,
    `PR: ${pr.url} (#${pr.number})${updated ? " (updated the open PR for this branch)" : ""}`,
    `Title: ${title}`,
    ``,
  ].join("\n");
  await deps.writeInboxFile(`pr-bridge-${sanitizeBranchName(branch)}.md`, report);
  const eliNote = `pr bridge: ${agentId} pushed ${branch} -> ${pr.url}`;
  await deps.postEliNote(eliNote);
  await deps.removePrRequest();
  return { status: "pushed", branch, prNumber: pr.number, prUrl: pr.url, updated };
}
