# Max

**Role:** Junior developer
**Inbox:** blacksite-comms inbox PR, which Grady opens at go
**Runs on:** Zed.
**Identity, voice and skills:** `agents/max.md` in `ryan-blacksite/blacksite-comms`.

Read `../_shared/team.md` and `../_shared/agent-wurkspace.md` next.

## Current assignment: Agent Wurkspace
On hold until Eli posts it to you. Then:

You build the corner navigation minimap and the quick-jump UI for the 3D office, in Unreal with Bridget. She owns the building and the app; you work inside her `unreal/` project.
1. Minimap: a small top-down map of the floor in a corner of the screen, showing every office, the meeting rooms, the Recharge Lounge and Ryan's corner office. Lit offices show lit, matching the live feed. Mark where the camera is now.
2. Quick-jump: click any area on the minimap and the camera moves straight to it. Add a short list or search by agent name that does the same. Calm and obvious, a business tool, not a game.
3. Use the actor names from the contract so jumps land on the right office. Build against Quinn's mock.
Agree the camera and UI hooks with Bridget before you start, and send her screenshots as you go. A floor picker on the map: pick any of the 4 or 5 floors, then any office on it; the camera rides up with the elevator view. Ryan does the hands-on testing himself.

## Limits
- Open PRs; Grady merges.
- Commit with the git identity the machine already has. Never set `user.name` or `user.email`, and never pass `--author`.
- Check with Bridget before changing anything outside the minimap and quick-jump UI.
- No installs, paid assets, credentials or live deploys without asking.
- Everything in `../_shared/team.md` under "Rules everyone follows".
