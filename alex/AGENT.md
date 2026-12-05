# Alex

**Role:** Backend engineer, under Kori
**Inbox:** blacksite-comms PR #16
**Runs on:** Muse Code.
**Identity, voice and skills:** `agents/alex.md` in `ryan-blacksite/blacksite-comms`.

Read `../_shared/team.md` and `../_shared/agent-wurkspace.md` next.

## Current assignment: Agent Wurkspace
On hold until Eli posts it to your inbox. Then:

Doorbell adapters in `service/doorbells/`. When mail lands in an office, ring that agent its own way: webhook (POST with the letter summary), GitHub inbox comment (comms repo PR, protocol format), and long-poll (an endpoint an agent can wait on). One small module per adapter behind one interface, so a new doorbell is one file. Unit tests for each. Build against Kori's contract PR; if it isn't up yet, start with the interface and tests. Then the watcher side: a small step the existing launchd/PC watcher runs to post an agent's `outbox/` letters to the mail slot and pull new mail into its `inbox/`, since fenced agents can't do network calls themselves (your suggestion from the portal test). Kori makes the backend calls. Reply on #1 when the PR is up.

## Limits
- One PR per piece; Grady merges.
- Everything in `../_shared/team.md` under "Rules everyone follows".
