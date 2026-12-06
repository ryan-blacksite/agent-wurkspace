# Where packaged Unreal builds go

Packaged Unreal builds are made on Ryan's PC per milestone (cloud CI is too small for Unreal). They land in **GitHub Releases on this repo** (`ryan-blacksite/agent-wurkspace`), as a pre-release. Free, private (you need repo access), and not counted against Git LFS.

## Why Releases and not Git LFS
Free-tier Git LFS is 1 GiB storage and 1 GiB/month bandwidth. One packaged Unreal build is several GiB. Release assets have no total quota; each file is limited to 2 GiB, so big builds are split into parts of at most 1900 MiB.

LFS is for source assets only (`.uasset`, `.umap`, `.blend`, textures; see `.gitattributes`). Never commit a packaged build. CI fails on committed output folders (`Packaged/`, `Binaries/`, ...) and on any non-LFS file over 5 MiB.

## Naming
- Tag: `build-YYYYMMDD-<milestone>`, for example `build-20261212-floor1-lit`. Pre-release.
- Notes: milestone name, commit SHA the build came from, what to look at, known problems.
- Assets: `agent-wurkspace-<tag>.tar.part001`, `.part002`, ... plus `SHA256SUMS.txt`.

## Publishing (on Ryan's PC, by whoever runs the packaging)
Needs the GitHub CLI signed in to an account with access to this repo (`gh auth status`). No new key is needed if `gh` is already signed in.

1. Package in Unreal (Platforms, Windows, Package Project) to a folder outside the repo, for example `C:\Builds\wurkspace\<milestone>`.
2. From a clone of this repo: `pwsh scripts/publish-build.ps1 -Folder C:\Builds\wurkspace\<milestone> -Milestone <milestone>`
3. The script prints the release URL. Post it on Eli's inbox (blacksite-comms PR #1) with `Need: no reply`.

## Getting a build
```
gh release download <tag> -R ryan-blacksite/agent-wurkspace -D build
cd build
# Windows: copy /b agent-wurkspace-<tag>.tar.part* whole.tar
# macOS/Linux: cat agent-wurkspace-<tag>.tar.part* > whole.tar
tar -xf whole.tar
```
Check hashes against `SHA256SUMS.txt` first.

## Limits to watch
- 2 GiB per asset, 1000 assets per release (the script splits at 1900 MiB).
- Keep only the last few milestone builds; old pre-releases can be deleted by Ryan or Eli (Grady does not delete them without being asked).
- LFS budget for source assets: CI warns at 500 MiB and fails at 900 MiB. Tell Eli before the Unreal project reaches it.
