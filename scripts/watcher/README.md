# Push/PR bridge (scripts/watcher/)

Fenced PC agents commit but cannot push or open PRs. The watcher runs the
bridge from outside the fence.

## Flow

1. Agent commits on `agentId/...` and writes `<agentdir>/outbox/pr-request.json`:
   `{ "branch": "alex/my-work", "title": "...", "body": "..." }`.
2. Watcher runs `node scripts/watcher/run-pr-bridge.mjs --agent <id> --checkout <agentdir>/agent-wurkspace`
   (optional `--base`, `--allowed a/,b/`). Credentials and `gh` live with the watcher.
3. The bridge refuses bad requests (protected branch, another agent's branch,
   files outside the fence) into `<agentdir>/inbox/pr-bridge-refused-*.md`
   without pushing. A rejected push lands in `pr-bridge-push-failed-*.md`,
   never forced or retried around.
4. On success the PR link lands in `<agentdir>/inbox/pr-bridge-*.md`, and the
   `ELI_NOTE:` line on stdout goes on Eli #1.

## Wiring checklist for the PC setup session

- One scheduled step per agent (or one step looping agents) that runs the CLI
  above, then posts any `ELI_NOTE:` line on Eli #1.
- `allowed` defaults come from `AGENT_FENCED_PATHS` in `pr-bridge.mjs`
  (Kori owns that map); pass `--allowed` to override per agent.
- The base always comes from `--base` (default `main`), never the request.

## Tests

`pr-bridge.test.mjs` covers the checks with fake git/gh: own-branch rule,
protected branches, fence containment (including traversal escapes), refusal
without push, rejected-push reporting, and PR create vs update.
