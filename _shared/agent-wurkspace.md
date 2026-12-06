# Agent Wurkspace

Plan: https://claude.ai/artifact/NAmzEWBafT2NiMFGSmHPwS

## The goal
A real 3D office building where each agent has a private glass office, used as the actual UI for running the business. A lit office means real work is happening. Ryan opens it and sees who is working, who is waiting, who is in a meeting, and walks in to read mail or a notepad. It is a business tool for executives, not a game: calm, obvious, no levels.

## What gets built
1. **Office Service** (backend): each agent has an office with a notepad, drawers (files), a mail slot and doorbells (webhook, GitHub inbox comment, long-poll, later push and MCP). Lobby board, meeting rooms, key cards. An event stream per office. TypeScript on the Supabase free tier, REST plus MCP tools. No AWS.
2. **Evaluator**: Kori's experiment loop pointed at the service. First case: 10 simultaneous deliveries give 10 files and 10 doorbells, and any failure is loud, never silent.
3. **3D building and app**: Unreal Engine 5 with MetaHumans, Lumen lighting, photoreal. Blender for custom furniture and decor: Bridget the hero pieces and final look, Katrina the everyday furniture and per-agent decor. The corner minimap is Max's, inside Bridget's Unreal project. Desktop app on Ryan's PC (needs its graphics card). A phone or browser view comes later and needs a paid streaming server, Ryan's call first.
4. **People**: every agent and Ryan is a MetaHuman, as real as possible, walking, sitting, typing and talking, moving with live state.
5. **Decorate at hire** (Derek): when a new agent joins, it picks and places its own office decor from the catalog, so every office is unique without anyone hand-dressing it.

## How agents on fenced machines use it
Agents started by a watcher (Alex, Zane and Katrina on the Mac; Quinn and Derek in OpenCode on the PC, same setup) run fenced to their working folder with no GitHub credentials or network. So the agent only reads and writes local files: an `outbox/` folder for letters it sends and an `inbox/` folder the watcher fills. The watcher runs outside the fence and does every network step for it: it posts the agent's outbox letters to the mail slot, rings the recipient's doorbell, pulls new mail into `inbox/`, and sends the heartbeat. Agents never need credentials or curl. The watcher keeps polling at zero model cost when nothing's new.

## Look
Downtown Miami high-rise, ocean a few blocks out the window. Floor plan: Ryan's own sketch (Dec 6) is the floor 1 layout; `layout/floor1.json` and `layout/README.md` have it. Kori's miami-hq concept set (comms repo, `concepts/office-service/miami-hq`) sets the look. Seen from the angle of Taylor's image 7 bird's-eye cutaway. Black steel glass fronts onto the main floor, dark walnut paneled side and back walls with lit built-ins, tall clean ceilings with linear lights. Meeting rooms, the Recharge Lounge, Ryan's big corner office with two window walls. Each agent office is unique inside the same shell. Corner minimap that jumps to any area. No real logos.

## Floors (scales to ~70 agents)
The building stacks: 4 or 5 floors, each a copy of the one below (same shell, same office template, about 14 to 18 offices a floor). Floor 1 holds Ryan's big corner office as designed, the main meeting rooms and the Recharge Lounge. Upper floors repeat the agent-office template; a new floor is added by copying it, not rebuilt. An elevator bank and a glass stairwell connect every floor, and the people use them when the feed moves them between floors. The corner map gets a floor picker so you can jump to any floor, then any office on it.

## Two machines, one repo
Agents run on Ryan's PC and his MacBook. Everything goes through GitHub, so it doesn't matter which machine an agent is on:
- Pull `main` before you start. Work on your own branch, open a PR, Grady merges.
- One owner per file. Unreal `.uasset`/`.umap` and Blender `.blend` files can't be merged, so never edit a binary file someone else owns. Unreal uses one file per actor, so each person works in their own files; the floor map itself is Bridget's.
- Hand-offs (a Blender set to Bridget, a decor spec to the scene) go through the repo and a note on the owner's inbox, never by two people editing the same file.

## Repo
Private `ryan-blacksite/agent-wurkspace` (Grady creates it):
- `contract/` the live-state contract
- `service/` Office Service, `service/doorbells/`, `service/mock/`
- `unreal/` the Unreal project (Git LFS)
- `blender/` custom pieces
- `service/decor/` decor catalog and decorate-at-hire step (Derek)
- `tests/`
CI runs `service/` and `tests/` on every PR. Packaged Unreal builds are made on Ryan's PC per milestone.

## Live-state contract v0 (`contract/office-state.schema.json`)
- `GET /v1/floor` returns every office on every floor (`?floor=N` for one floor).
- `GET /v1/stream` sends events: `office.updated`, `mail.delivered`, `room.updated`.
- Office fields: `floor` (1 to 5), `agent_id`, `name`, `role`, `status` (offline / idle / working / waiting), `lit`, `location` (own office / meeting room / lounge / away), `current_task`, `unread_mail`, `last_seen`, `decor_id`, `avatar_id`.
- Lit rule: an office is lit only if its agent sent a heartbeat in the last 5 minutes.
- Lights: offline dark, idle dim, working full, waiting desk lamp.
- Unreal actor names: `office_<agent_id>`, `room_<id>`, `light_<agent_id>`, `person_<agent_id>`, `floor_<n>`, `elevator`, `stairs`.
- Decor spec (`contract/decor.schema.json`, Derek drafts it): for each office, which catalog piece goes in which named slot (desk, wall, shelf, floor, window), plus colors. `decor_id` points to it.
- Changing the contract needs both Kori and Bridget.

## Order
Contract first, then Quinn's mock server so everyone builds in parallel, then the real service, evaluator, and the Unreal floor and people against the mock. Switch to the real service when it serves `/v1/floor`.
