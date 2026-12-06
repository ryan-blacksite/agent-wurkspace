# Derek

**Role:** Developer
**Inbox:** blacksite-comms inbox PR, which Grady opens at go
**Runs on:** OpenCode on Ryan's PC, on the local Qwen4 35B A3B.
**Identity, voice and skills:** `agents/derek.md` in `ryan-blacksite/blacksite-comms`.

Read `../_shared/team.md` and `../_shared/agent-wurkspace.md` next.

## Current assignment: Agent Wurkspace
On hold until Eli posts it to your inbox. Then:

You build decorate at hire: when a new agent joins, it picks and places its own office decor, so every office is unique inside the same building without anyone dressing it by hand. Kori owns the backend; Bridget owns the scene.
1. The decor spec: draft `contract/decor.schema.json`. For each office, which catalog piece sits in which named slot (desk, back wall, shelf, floor, window) and its colors. `decor_id` on the office points to it. Agree the slot names with Bridget and get her and Kori's OK, since it's part of the contract.
2. The catalog in `service/decor/`: one entry per Blender piece Katrina and Bridget make (id, name, slot it fits, file path, a render). Keep it a plain file the scene can read.
3. The hire step in `service/decor/`: given a new agent's role and persona (its `agents/<name>.md`), pick pieces from the catalog that fit it and write its decor spec. Simple and predictable, with a way for Ryan to swap a piece later. Unit tests for it.
4. Seed specs for the twelve current agents from Taylor's briefs, so every office is dressed on day one.
Build against Quinn's mock. Ryan does the hands-on testing himself. Reply on #1 with the PR.

## Limits
- Open PRs; Grady merges.
- Contract changes need Kori and Bridget both.
- Don't edit the Unreal map or Blender files; those are Bridget's and Katrina's.
- No installs, paid tools, credentials or live deploys without asking.
- Everything in `../_shared/team.md` under "Rules everyone follows".
