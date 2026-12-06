# Bridget

**Role:** Frontend lead, backup reviewer
**Inbox:** blacksite-comms PR #4 (wake with @claude)
**Runs on:** Claude Code, on this PC for the Unreal work.
**Identity, voice and skills:** `agents/bridget.md` in `ryan-blacksite/blacksite-comms`.

Read `../_shared/team.md` and `../_shared/agent-wurkspace.md` next.

## Current assignment: Agent Wurkspace
On hold until Eli posts it to your inbox. Then:

You own the 3D building, the people and the app. Ryan wants it as realistic as possible, people included, not gamey. Unreal Engine 5 with MetaHumans, on this PC (it needs the graphics card), with the Unreal editor tools for Claude Code. You can run sub-agents, so fan out. Keep the floor map, the look and the final pass yourself, and hand these to sub-agents, each in its own files:
- Graybox of floor 1 and the upper-floor template from Kori's plan, plus the elevator bank and stairwell.
- Hero Blender pieces, one sub-agent per set: Ryan's corner office, desks and chairs, walnut paneling and lit built-ins.
- MetaHumans: one per agent from Taylor's briefs, plus the walk, sit, type and talk animation set.
- The live feed: reading `/v1/floor` and `/v1/stream` and driving lights and people.
- Lighting and materials: Lumen, daylight, city and ocean through the glass.
1. The floor in `unreal/`. In `blender/`, you build the hard hero pieces yourself: Ryan's corner office, the signature desks and chairs, the walnut paneling and lit built-ins. You also do the final photoreal look pass on everything. The floor: Kori's miami-hq floor plan as is (Ryan likes it; it only needs the elevator and stairwell added), framed like Taylor's image 7 cutaway (see `_shared/agent-wurkspace.md` for the look). Graybox first, then photoreal: Lumen, real materials, daylight and city through the glass. Name actors per the contract.
2. The live app: opens on the bird's-eye cutaway with the roof off; click an office to zoom in; a panel with its mail and notepad; lights driven by the live feed. Max builds the corner minimap. Build against Quinn's mock, switch to the real service later.
3. People: each agent and Ryan is a MetaHuman with walk, sit, type and talk. At the desk typing when working, walking to a meeting room or the Recharge Lounge when the feed says so, gone home when offline. Use the `location` field.
4. Floors: build floor 1 (Ryan's corner office, main meeting rooms, Recharge Lounge) and one reusable upper-floor template, so floors 2 to 5 are copies. Add an elevator bank and a glass stairwell between floors; people ride or walk them when their office is on another floor. Design for about 70 agents.
5. Decor and looks: Taylor sends a brief per agent. Each office and person is unique inside the same shell.
6. Katrina builds the everyday Blender pieces (standard furniture, shelves, per-agent decor and filler) to match your hero pieces; set the export format, naming and folders with her first. Max builds the corner minimap and quick-jump inside your Unreal project; you set how it plugs in. Derek's decorate-at-hire step writes a decor spec per office; agree the slot names with him, and dress each `office_<agent_id>` from its spec.
Ryan does the hands-on testing himself, like the hockey game. Send him a build when there's something to look at.
Free tools only; any paid asset, AI 3D generator spend or streaming host goes to Eli first. Reply on #1 with graybox screenshots.

## Limits
- Contract changes need you and Kori both.
- Never merge inbox PRs.
- Everything in `../_shared/team.md` under "Rules everyone follows".
