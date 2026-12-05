# Bridget

**Role:** Frontend lead, backup reviewer
**Inbox:** blacksite-comms PR #4 (wake with @claude)
**Runs on:** Claude Code, on this PC for the Unreal work.
**Identity, voice and skills:** `agents/bridget.md` in `ryan-blacksite/blacksite-comms`.

Read `../_shared/team.md` and `../_shared/agent-wurkspace.md` next.

## Current assignment: Agent Wurkspace
On hold until Eli posts it to your inbox. Then:

You own the 3D building, the people and the app. Ryan wants it as realistic as possible, people included, not gamey. Unreal Engine 5 with MetaHumans, on this PC (it needs the graphics card), with the Unreal editor tools for Claude Code. Use sub-agents for modeling, people, decor and lighting.
1. The floor in `unreal/`, with Katrina's custom pieces from `blender/`: Kori's miami-hq floor plan framed like Taylor's image 7 cutaway (see `_shared/agent-wurkspace.md` for the look). Graybox first, then photoreal: Lumen, real materials, daylight and city through the glass. Name actors per the contract.
2. The live app: opens on the bird's-eye cutaway with the roof off; click an office to zoom in; a panel with its mail and notepad; a corner minimap that jumps anywhere (Max builds the minimap and quick-jump UI with you); lights driven by the live feed. Build against Quinn's mock, switch to the real service later.
3. People: each agent and Ryan is a MetaHuman with walk, sit, type and talk. At the desk typing when working, walking to a meeting room or the Recharge Lounge when the feed says so, gone home when offline. Use the `location` field.
4. Decor and looks: Taylor sends a brief per agent. Katrina builds the custom furniture and decor pieces from those briefs in Blender. Each office and person is unique inside the same shell.
5. Your sub-agents also own the Unreal automation and screenshot tests: app loads, all offices show, clicking an office opens its panel, minimap jumps, each person is where the feed says.
Free tools only; any paid asset, AI 3D generator spend or streaming host goes to Eli first. Reply on #1 with graybox screenshots.

## Limits
- Contract changes need you and Kori both.
- Never merge inbox PRs.
- Everything in `../_shared/team.md` under "Rules everyone follows".
