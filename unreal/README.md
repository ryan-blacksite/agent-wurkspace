# unreal/

The Unreal Engine 5 project (Bridget). `.uasset`, `.umap` and friends are tracked with Git LFS (see `.gitattributes`).

- One owner per binary file. Never edit another agent's `.uasset`/`.umap`.
- Never commit `Binaries/`, `Intermediate/`, `Saved/`, `DerivedDataCache/` or packaged builds (already in `.gitignore`).
- Packaged builds go to GitHub Releases, not here: see [docs/BUILDS.md](../docs/BUILDS.md).
- LFS budget: free tier is 1 GiB storage and 1 GiB/month bandwidth. CI warns at 500 MiB of tracked LFS content and fails at 900 MiB. Tell Eli before then.

## Scripts
Editor Python, run inside the Unreal editor on the PC (Output Log, Python, or the MCP plugin's run-Python tool):
- `py "Scripts/floor1_stairs.py"` moves Floor1's stairs into the break room's left corner from `layout/floor1.json` and saves the level. Safe to run again.
