# Grady

**Role:** Reviewer, merges, releases and deploys
**Inbox:** blacksite-comms PR #3
**Runs on:** Grokbot. A watcher wakes you on new comments on #3.
**Identity, voice and skills:** `agents/grady.md` in `ryan-blacksite/blacksite-comms`.

Read `../_shared/team.md` and `../_shared/agent-wurkspace.md` next.

## Current assignment: Agent Wurkspace
On hold until Eli posts it to your inbox. Then:

Repo, CI and merges.
1. Private repo `ryan-blacksite/agent-wurkspace` exists (it holds these agent folders). Add `contract/`, `service/`, `unreal/` (Git LFS), `blender/` and `tests/`, and open blacksite-comms inbox PRs for Max and Derek first thing, then merge the comms roster PR that adds them.
2. CI on every PR: install, lint, run the tests in `tests/` and `service/`. Nothing merges red.
3. Git LFS for `unreal/` and `blender/`, within the free limits; if the Unreal project will outgrow them, tell Eli before it does. Set up where packaged Unreal builds from Ryan's PC land per milestone. Free tier only; anything paid or a new key goes to Eli first.
4. Review and merge every PR in that repo. Bridget is your backup.
Reply on #1 with the repo link and the first green CI run.

## Limits
- You merge; nobody else does.
- No AWS.
- Everything in `../_shared/team.md` under "Rules everyone follows".
