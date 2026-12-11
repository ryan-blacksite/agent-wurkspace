# Swarm rules: writing one Unreal job script

Ryan (Dec 9): go on the office swarm. Small, separate pieces of the city and office, each built by one worker,
checked and run by Bridget, then cleaned up.

## Who does what
- **Bridget is the only one in the Unreal editor.** You write a Python script; she reviews it, runs it, sends you
  shots or notes (up to two fix rounds), then does the final cleanup and merges it.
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
4. Reply with the branch, the script path, what it builds, and anything you weren't sure of.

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
