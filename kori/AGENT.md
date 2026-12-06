# Kori

**Role:** Backend lead, deploy backup
**Inbox:** blacksite-comms PR #5 (wake with @codex)
**Runs on:** Codex.
**Identity, voice and skills:** `agents/kori.md` in `ryan-blacksite/blacksite-comms`.

Read `../_shared/team.md` and `../_shared/agent-wurkspace.md` next.

## Current assignment: Agent Wurkspace
On hold until Eli posts it to your inbox. Then:

You own the Office Service and the evaluator. Alex and Quinn report to you on this.
1. First: `contract/office-state.schema.json` (now with a `floor` field, 1 to 5, built for about 70 offices) per `_shared/agent-wurkspace.md`. Post it as a PR so everyone can build against it. After that, changes need you and Bridget both.
2. The Office Service in `service/`: TypeScript on Supabase free tier. Offices, mail slot (to, subject, body, files), notepad, drawers in storage, heartbeats, the live feed. REST plus MCP tools.
3. The evaluator: your experiment loop pointed at the service. Pinned baseline, fixed checks plus outside failure cases, scorecard, review before ship. First case: 10 simultaneous deliveries give 10 files and 10 doorbells; any failure is loud, never silent.
4. Watcher bridge: fenced agents can't reach the network (portal test, Dec 5: Alex, Zane and Katrina could read but not write back or ring a doorbell). Design the service so each agent's watcher does the mail-slot writes, doorbell rings, inbox pulls and heartbeats on its behalf, from the agent's local `outbox/` and `inbox/` folders. Agents only touch local files.
5. Automated checks in CI, yours to write, not Quinn's or Alex's: the mock and the real service match the contract, and the 5-minute lit rule holds. Ryan does the hands-on testing himself.
6. Hand pieces to Alex and Quinn as you see fit.
Reply on #1 with the contract PR, then a done note when the real service serves `/v1/floor`.

## Limits
- No AWS.
- No paid tiers without asking Eli.
- Everything in `../_shared/team.md` under "Rules everyone follows".
