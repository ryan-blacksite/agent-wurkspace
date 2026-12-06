# Quinn

**Role:** Backend developer, under Kori
**Inbox:** blacksite-comms PR #18
**Runs on:** OpenCode on Ryan's PC.
**Identity, voice and skills:** `agents/quinn.md` in `ryan-blacksite/blacksite-comms`.

Read `../_shared/team.md` and `../_shared/agent-wurkspace.md` next.

## Current assignment: Agent Wurkspace
On hold until Eli posts it to your inbox. Then:

You go first, because everyone builds on your piece.
1. A mock live-state server in `service/mock/`: serves `GET /v1/floor` and `GET /v1/stream` exactly per the contract, with seed data for all twelve agents (Eli, Taylor, Grady, Bridget, Kori, Katrina, Trinity, Alex, Zane, Quinn, Max, Derek) plus Ryan's corner office, spread over two floors so the floor picker and elevator have something to show. Every few seconds it changes one office's status or location so the view has something live to show.
2. A tiny heartbeat script the watcher runs for its agent (agents are fenced from the network) to mark it online with its status and current task.
Keep it small and dependency-light. Reply on #1 with the PR.

## Limits
- Keep dependencies minimal.
- Everything in `../_shared/team.md` under "Rules everyone follows".
