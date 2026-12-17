# unreal/

The Unreal Engine 5 project (Bridget). `.uasset`, `.umap` and friends are tracked with Git LFS (see `.gitattributes`).

- One owner per binary file. Never edit another agent's `.uasset`/`.umap`.
- **Only the PC Claude session edits the Floor 1 level** (`Content/Maps/`, `Content/__ExternalActors__/`, `Content/__ExternalObjects__/`, `Content/Materials/`), from branches named `bridget/pc-*` (Ryan, Dec 7). Everyone else sends level changes as editor Python in `Scripts/`; the PC session runs it and saves. CI fails any other PR that touches those paths.
- Never commit `Binaries/`, `Intermediate/`, `Saved/`, `DerivedDataCache/` or packaged builds (already in `.gitignore`).
- Packaged builds go to GitHub Releases, not here: see [docs/BUILDS.md](../docs/BUILDS.md).
- LFS budget: free tier is 1 GiB storage and 1 GiB/month bandwidth. CI warns at 500 MiB of tracked LFS content and fails at 900 MiB. Tell Eli before then.

## Working habits (Eli and Ryan, Dec 7)
For all Unreal work, by people and agents alike:
- **If a step fails, or can't be done the way it was asked, stop and say so.** Don't quietly work around it. Report what failed and what you'd need, then wait.
- **After two failed fixes on the same problem, roll back to the last good commit and retry in a smaller piece.** Don't stack a third fix on top.
- **Custom pieces follow the reference loop** in [blender/README.md](../blender/README.md#how-a-custom-piece-gets-made): reference, measurements, Blender build, render and compare (up to 3 rounds), then Unreal.

## Keeping the level safe (Ryan, Dec 13)
The PC session is the only writer of the level. On Dec 13 the city lost about 1,280 actors that had only ever lived in the PC's working copy, and the office went checkered. These steps stop that happening again. The full pipeline, from hand-in to level, is in [PIPELINE.md](PIPELINE.md); batches run with `Tools/run_batch.ps1`.
- **Never reset, pull over or reload the level without committing first.** Before any `git reset`, `checkout` or pull on the PC checkout, commit every uncommitted actor and asset to a `bridget/pc-*` branch and push it. Nothing in the level exists only on the PC.
- **Run batches with `Tools/batch_runner.py`** (`-ExecCmds="py <path>"`; the script list is `order.txt` in the runner folder). After each script it saves only what that script changed, in folders that script names. It never saves packages that were already dirty, which is how the Dec 13 batch wrote a broken `M_CEO_Walnut`.
- **Run `python unreal/Tools/level_guard.py` before every push of the level, and after reopening the editor.** It fails if any actor prefix in `Tools/level_baseline.tsv` (districts, buildings, office) drops by more than 10%, if anything the content references is missing on disk (the git-ignored Fab packs included), or if the editor log shows a material that failed to compile (the checkered grid). Pass `--allow <prefixes>` only for prefixes the batch rebuilt on purpose. When it passes after a good batch, run it with `--update` and commit the new baseline with the level.
- **Commit and push the level after every batch**, then tag main once the batch's PR is merged: `git tag level-good-YYYYMMDD-HHMM <merge commit> && git push origin <tag>`. To roll back, check out the last `level-good-*` tag.
- **Fab packs aren't in git.** If the guard reports a missing `/Game/Fab/...` package, copy it back from another checkout on the PC or reinstall the pack ([Content/FAB_PACKS.md](Content/FAB_PACKS.md)) before saving anything.

## Scripts
Editor Python, run inside the Unreal editor on the PC (Output Log, Python, or the MCP plugin's run-Python tool):
- `py "Scripts/floor1_stairs.py"` moves Floor1's stairs into the break room's left corner from `layout/floor1.json` and saves the level. Safe to run again.
- `py "Scripts/floor1_finish.py"`, after the stairs: the offices' solid outside walls become framed window glass (the wall behind the lift stays solid), glass walls, windows and doors get a clear glass material (frames go dark metal), every glass door slides open so each office has a doorway, the white floors and walls get base surfaces (light stone floors, wood office floors, painted walls, dark stone lift), and every room without a light gets ceiling lights. Saves the level. Safe to run again.
- `py "Scripts/dress_offices.py"`, after the finish: imports the photoreal furniture GLBs from `blender/katrina/assets_hq/` into `/Game/FurnitureHQ/` (falling back to Katrina's first pass in `blender/katrina/assets/` for any piece not there) and places every item in `layout/floor1.json` (outliner folder Floor1/Furniture). Old white graybox furniture is hidden and listed in the log. Safe to run again; set `REIMPORT = True` to pull in fresh copies after the GLBs change. If every piece faces the wrong way, change `YAW_OFFSET` at the top and rerun.

## Opening the office from the chat dashboard (Ryan's desk)
Clicking Ryan's own desk on the chat dashboard offers "Enter the 3D office", a `wurkitoffice://enter?spawn=ceo-desk` link.
- `Plugins/WurkitLaunch` reads the spot from the command line (`-Spawn=ceo-desk` or the link itself) and starts player 0 at the actor tagged `WurkitSpawn` + `ceo-desk`. Test in Play with the console command `Wurkit.GoTo ceo-desk`.
- `py "Scripts/launch_spawn_points.py"` places that spot beside Ryan's desk chair and saves the level. Safe to run again.
- `pwsh Scripts/register_launch_link.ps1 -Exe <packaged WurkitOffice.exe>` (or `-Editor <UnrealEditor.exe> -Project <WurkitOffice.uproject>` before there's a packaged build) makes the link open the office on this PC, for the signed-in user only. `-Remove` undoes it.
- Later, for phones: the same spot works behind Pixel Streaming; only the link changes.
