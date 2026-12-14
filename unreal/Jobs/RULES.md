# Swarm rules: writing one Unreal job script

Ryan (Dec 9): go on the office swarm. Small, separate pieces of the city and office, each built by one worker,
checked and run by Bridget, then cleaned up.

## Two rules, then build (Ryan, Dec 14: "build the motherfucker out")

Ryan: "we don't need very much in terms of guardrails for the city. We just want to build the motherfucker out. We can
do a last pass later." And: "Let's just build some stuff and then have those free agents do all of the work."

1. **Never delete or rename a file.** Not a script, not an asset, not a map.
2. **Never change or destroy anything that isn't yours.** Spawn and change only actors whose label starts with your
   job's prefix, make your own materials rather than editing shared ones, and keep out of the tower and the office
   (`/Game/Tower`, `/Game/Lobby`, `/Game/Reception`, `/Game/Floors89`, `/Game/FurnitureHQ`, `/Game/Furniture/`,
   `/Game/Branding`, `/Game/Interact`, `/Game/Maps`, `/Game/Minimap`). No save, delete or shell calls in a script.

That's the whole gate. Push your script to your `swarm/<job>` branch and it goes straight onto main: no PR, no review,
no second pass. Run `python -m py_compile` on it before you push; that's all the checking needed.

**Who builds: free models first.** Luna, OpenCode Go free models, SubQ, Quinn on the local Qwen, Gemini, DeepSeek,
Hermes, Zed, Cursor and the like take the jobs. Paid models (Claude, Codex/ChatGPT, Muse, Grok) take only an
occasional job when no free worker is open. Pass, review, cross-check, critic, verify and grading jobs are dropped.
Paid models take only the `final_<district>` rows marked paid only in `SWARM.md`; free workers skip those rows.

## Who does what
- You write a Python script and push it to your branch; it merges straight onto main if it keeps the two rules.
  The PC runs scripts in the editor.
- You can't run Unreal. Never edit `.uasset` / `.umap` files. Never save in your script.

## Taking a job
1. Pick the first job in `SWARM.md` whose status is `open` and whose "needs" are done.
2. Claim it so nobody else takes it. The claim is a branch on origin, and only one push can win:
   ```
   git fetch origin
   git switch -c swarm/<job-id> origin/main
   git commit --allow-empty -m "claim <job-id> (<machine>, <tool>)"
   git push origin swarm/<job-id>
   ```
   If the push is rejected, someone else has it: delete your local branch and pick the next job.
3. Work on that branch. Write one script, `unreal/Scripts/<job-id>.py`. Commit it and push the branch.
   Don't open a PR and don't merge; Bridget does.
4. Reply with the branch, the script path and what it builds. Put the model you
   ran on in the hand-in and the last commit message as `Model: <name>` (for example `Model: Muse Spark 1.3`).

## Before you hand in (Ryan, Dec 14)
Run `python -m py_compile <script>` and push. No review passes and no write-up: Ryan wants the free models building,
not reviewing. The checklist below is help for writing a script that works first time, not a gate.

Checklist, from bugs that reached Bridget on Dec 11-12:
1. **Start from current main.** `git fetch origin` and branch from `origin/main`. A stale copy brings back bugs already
   fixed and misses helpers that changed.
2. **Sky and ground aren't obstacles.** A clearance scan must skip the sky sphere and the terrain (bounds over 100 m on both
   axes), or every spot looks blocked and your job builds nothing. Use `city_clear.py` rather than your own scan.
3. **Floor traces start just above the floor**, never from the sky: a trace from z 60000 hits the roof or a slab above. Pass
   `[]`, not `None`, for actors to ignore.
4. **Every name is defined and spelled the same everywhere.** Run `python -m py_compile <script>` and, if you have it,
   `python -m pyflakes <script>`. A NameError stops the whole run.
5. **Nothing overlaps and everything stands on what it should.** Plants on shelves sit on the shelf, not the floor. Two
   pieces never fill the same space. No two surfaces at the same height (they flicker).
6. **Face the right way.** Match the conventions already in the level: cars drive on the right as `street_traffic.py`
   does (+y is to the right of +x), chairs face their table or desk, doors open onto a walkway.
7. **Map Check would be clean.** No empty material slots, no duplicate actors at the same spot, no zero-size or degenerate
   pieces, no lights casting shadows they don't need.
8. **Every asset and material path you load exists on main.** Check each one in `unreal/Content/`; a missing one
   raises and stops your section.

## What a script looks like
Copy the style of an existing one, for example `unreal/Scripts/floor1_reception_flip.py` or
`unreal/Scripts/tower_city_bay.py`.
- A docstring at the top: the job id, Ryan's request word for word, what it builds and where, and the run line
  `py "Scripts/<job-id>.py"`.
- `import unreal`, `eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)`.
  Find actors by label: `acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}`.
- **Only touch your own pieces.** Every actor you make gets your job's label prefix (in `SWARM.md`). On start,
  destroy every actor with that prefix, then build again, so running twice gives the same result.
  The only other actors you may change are the ones your job lists under "Removes". Stop with an error if one
  of those is missing on the first run (on a re-run they are already gone: that's fine, log it).
- Folder path for your actors: the one in your job.
- Spawn: `eas.spawn_actor_from_object(unreal.load_asset(mesh_path), unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=yaw))`,
  then `set_actor_label`, `set_actor_scale3d`, `set_folder_path`,
  `a.static_mesh_component.set_material(0, unreal.load_asset(material_path))`.
  Engine shapes are 100 cm across at scale 1, centred: `/Engine/BasicShapes/Cube`, `Cylinder` (100 cm tall),
  `Sphere`, `Plane`.
- Many copies of the same piece (lamps, trees, cars): don't spawn hundreds of actors. Put one
  `InstancedStaticMeshComponent` per part on one actor and add instances. See `Batch` in
  `unreal/Scripts/tower_city_bay.py` for a working example.
- Curves: many short straight pieces turned around a centre. Keep the joints closed.
- Rotated pieces: a local offset (lx forward, ly left) on an object at (x, y, yaw) is at
  `x + cos(yaw)*lx - sin(yaw)*ly`, `y + sin(yaw)*lx + cos(yaw)*ly`, piece yaw = object yaw.
- Units are centimetres, z is up.
- **No two surfaces at the same height over the same ground** (they flicker). Keep any new top at least 0.5 cm
  above or below a surface it touches, or butt pieces edge to edge.
- Write a short log next to the script: `os.path.splitext(__file__)[0] + ".txt"`. What you removed, what you
  made (counts), and any error (wrap everything in try/except and write the traceback).
- Look: real and modern. For the office: white, light grey and black with brushed metal or matte black trim.
  Reuse materials before making new ones. New materials go in the folder your job names.

## Reference: heights
- Office floor 10 (level `Floor1`): floor top z 3, ceiling about z 345.
- Ground and city (also in `Floor1`): plaza/street z -3800, water surface z -3750, boardwalk top z -3700.

## City build-out rules (Dec 11, jobs 24-33)
These are added to everything above, and win where they differ.
- **Additions only.** Never replace, move, hide or delete anything already built: the bay, the reception, Ryan's tower,
  the city towers and the new real buildings, the streets, everything. Your job's "Removes" is nothing. The only actors you
  destroy are your own prefix's, at the start of your run.
- **The one exception is job 40 (`city_trees`)**: it may replace trees, only trees, by hiding the old tree actors (never
  deleting them) and building real ones in the same spots.
- **Check every spot first.** Import `unreal/Scripts/city_clear.py`, make one `Clearance(own_prefix=P, log=log)` at the start,
  and call `is_clear(...)` before you place each piece (or each group). If it isn't clear, skip it and log what was in the way.
  After you place something big, `claim(...)` its box. Stand things on `clear.ground(x, y)`, never on a guessed height.
- **Stay in your job's places** (the "Where" line in `SWARM.md`). That's what keeps two jobs off the same spot.
- **Scripts only, one shared checkout.** Workers never open, run or save the Unreal level. On the PC there is no room for new
  project copies or worktrees: work from the one existing checkout of agent-wurkspace (or from the cloud), switch to your
  `swarm/<job-id>` branch there, commit, push. Don't clone WurkitOffice or copy the project. Don't add big files (meshes,
  textures, `.uasset`) to the repo; build from engine shapes and the existing materials. If your job really needs a big
  asset, stop and say so in your reply.
- **Only the PC Claude session runs the scripts**, after its current work, in the batches Bridget sends. Bridget reviews each
  branch, cleans it up on Fable, merges it to main, and tells Eli which branches are ready to run.
- **Done means merged to main**, not just pushed.
- **No paid tools** (no paid asset packs, APIs or services) without Eli's OK.
