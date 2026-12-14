# How a swarm script reaches the city (Ryan, Dec 14)

Ryan's ask: agents keep building the city with no one watching, and nothing gets deleted or changed that shouldn't
be. Every script goes through two gates. Both are automatic and neither needs Ryan.

```
worker hands in a script  ->  MERGE GATE (tools/check_pr.py)  ->  main  ->  APPLY GATE on the PC (run_batch.ps1)  ->  level PR
```

## 1. The worker's contract
The 7 rules at the top of [Jobs/SWARM.md](Jobs/SWARM.md) are the contract. In short: hand in only your script; add new
assets only under `Content/Jobs/<job>/`; never delete or rename anything; touch only actors with your job's prefix; no
tower or office paths; never edit a shared asset; no save, delete or shell calls.

## 2. Merge gate (Bridget's merger)
`python tools/check_pr.py <PR number>` on every hand-in. It runs locally, so it works whether or not GitHub Actions runs.
- `PASS`: merge.
- `REJECT` plus reasons: close the PR, and put the job back on the list with "Rejected once: <reason>" in its row.

It rejects any of these:
- a deleted or renamed file;
- any file other than the job's script, or a new file under `Content/Jobs/<job>/`;
- a protected path;
- a forbidden call;
- creating assets outside `/Game/Jobs/<job>/`;
- a loop over level actors that changes them with no `startswith(PREFIX)` check.

## 3. Apply gate (the PC session only)
Only the PC session writes the level. It runs merged scripts in batches:

    powershell -File unreal/Tools/run_batch.ps1 -ScriptList job_a,job_b,job_c

The steps, all automatic:
1. **Preflight.** It stops if anything in the level is uncommitted, or if `Tools/level_guard.py` fails. The level is never
   reset, pulled over or reloaded from main. The PC's committed level is the source of truth.
2. **Each script runs under the gate** (`Tools/batch_runner.py`). Every actor is snapshotted before and after the script.
   The script fails if it deletes, moves or re-materials an actor whose prefix it didn't build this run, or if it
   edits an asset in a protected folder it names. A failed script saves nothing: the editor restarts from disk, the
   failure goes to `apply_failures.tsv` with the reason, and the batch goes on. A script that passes saves only what it
   changed, never a package that was already dirty.
3. **Level guard** (`Tools/level_guard.py --allow <prefixes the batch rebuilt>`). It fails on any of these:
   - another prefix's count drops by more than 10%;
   - a missing package, the git-ignored Fab packs included;
   - a committed asset that uses an uncommitted one;
   - a material that fails to compile or lacks a usage flag (the checkered grid).

   If it fails, nothing is committed.
4. **Screenshots (off by default; Ryan, Dec 14: speed first, a cleanup pass comes later; set `WURKIT_SHOTS=1`).** Seven fixed camera spots are taken: the CEO office, the CEO desk, downtown, the River Walk, the
   seawall, the promenade and the trails. They're compared with the last good set (`Tools/compare_shots.py`). A spot
   that changed more than 25% is flagged in the PR.
5. **Commit and push** to `bridget/pc-batch-<stamp>`, open the PR, and make this batch's shots the new good set.
   After the PR merges, tag it: `git tag level-good-<stamp> <merge commit>` and push the tag. To roll back, check out
   the last `level-good-*` tag.

## Protected zones
Scripts treat these as read-only:
- Folders: `Maps`, `Materials`, `Fab`, `Furniture`, `FurnitureHQ`, `Floors89`, `Art`, `Kitchen`, `Lobby`,
  `MetaHumans`, `Tower`, `Reception`, `Branding`, `Interact`, `Minimap`.
- Every actor a script didn't create.

The tower and the office are edited only by the PC session by hand, never by a swarm script.

## Known gaps
- GitHub Actions doesn't run on this account until billing is fixed, so the CI checks (`check-level-owner`,
  `check-swarm-jobs`) are not enforced. The merge gate and the apply gate above don't depend on CI.
- `check_pr.py` reads the script's text, so a determined script could get past it. The apply gate checks what the
  script actually did, so it still can't change anything it doesn't own.
