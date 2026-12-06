// CLI wiring for the push/PR bridge. The watcher (outside the fence, with the
// agent's checkout credentials and gh signed in) runs:
//
//   node scripts/watcher/run-pr-bridge.mjs --agent alex --checkout C:\Projects\wurkit\alex\agent-wurkspace
//
// Layout: the agent dir holds inbox/, outbox/ and the agent-wurkspace checkout:
//   <agentdir>/outbox/pr-request.json   (agent writes, bridge consumes + deletes)
//   <agentdir>/inbox/pr-bridge-*.md     (bridge writes reports)
// The bridge prints one `ELI_NOTE: ...` line on success/refusal/push-failure;
// the watcher posts that line on Eli #1. Exit 0 means handled (including
// refused); exit 1 means infrastructure failure (git/gh/fs error) for retry.
//
// The push below is a plain `git push origin <branch>` by construction: there
// is no --force flag anywhere in this file. The base comes from --base
// (default main), never from the request.
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, unlinkSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { AGENT_FENCED_PATHS, DEFAULT_BASE_BRANCH, runPrBridge } from "./pr-bridge.mjs";

function arg(name) {
  const i = process.argv.indexOf(`--${name}`);
  return i === -1 ? null : (process.argv[i + 1] ?? null);
}

function git(cwd, ...args) {
  return execFileSync("git", args, { cwd, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).trim();
}

function ghJson(cwd, ...args) {
  const out = execFileSync("gh", args, { cwd, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).trim();
  return out ? JSON.parse(out) : null;
}

const agent = arg("agent");
const checkout = arg("checkout");
if (!agent || !checkout) {
  console.error("usage: run-pr-bridge.mjs --agent <id> --checkout <dir> [--base main] [--allowed a/,b/]");
  process.exit(1);
}
const base = arg("base") || DEFAULT_BASE_BRANCH;
const allowed = arg("allowed")
  ? arg("allowed").split(",").map((s) => s.trim()).filter(Boolean)
  : (AGENT_FENCED_PATHS[agent.toLowerCase()] ?? null);
if (!allowed || allowed.length === 0) {
  console.error(`no fenced paths configured for agent '${agent}' (pass --allowed)`);
  process.exit(1);
}

const repoDir = resolve(checkout);
const agentDir = dirname(repoDir);
const prRequestPath = join(agentDir, "outbox", "pr-request.json");
const inboxDir = join(agentDir, "inbox");
mkdirSync(inboxDir, { recursive: true });

const deps = {
  agentId: agent,
  baseBranch: base,
  allowedPrefixes: allowed,
  readPrRequest: () => {
    if (!existsSync(prRequestPath)) return null;
    return JSON.parse(readFileSync(prRequestPath, "utf8"));
  },
  removePrRequest: () => {
    if (existsSync(prRequestPath)) unlinkSync(prRequestPath);
  },
  listChangedFiles: (branch) => {
    const out = git(repoDir, "diff", "--name-only", `${base}...${branch}`);
    return out ? out.split("\n").map((l) => l.trim()).filter(Boolean) : [];
  },
  pushBranch: (branch) => {
    git(repoDir, "push", "origin", branch);
  },
  findOpenPr: (branch) => {
    const rows = ghJson(repoDir, "pr", "list", "--head", branch, "--json", "number,url");
    return Array.isArray(rows) && rows.length > 0 ? rows[0] : null;
  },
  createPr: ({ branch, title, body, base: prBase }) => {
    const out = execFileSync(
      "gh",
      ["pr", "create", "--head", branch, "--base", prBase, "--title", title, "--body", body || ""],
      { cwd: repoDir, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] },
    ).trim();
    const number = Number(ghJson(repoDir, "pr", "view", branch, "--json", "number").number);
    return { number, url: out.split("\n").pop().trim() };
  },
  updatePr: (prNumber, { title, body }) => {
    execFileSync("gh", ["pr", "edit", String(prNumber), "--title", title, "--body", body || ""], {
      cwd: repoDir,
      encoding: "utf8",
      stdio: ["ignore", "pipe", "pipe"],
    });
    return { number: prNumber, url: ghJson(repoDir, "pr", "view", String(prNumber), "--json", "url").url };
  },
  writeInboxFile: (filename, body) => {
    writeFileSync(join(inboxDir, filename), body, "utf8");
  },
  postEliNote: (line) => {
    console.log(`ELI_NOTE: ${line}`);
  },
};

const result = await runPrBridge(deps);
console.log(JSON.stringify(result));
