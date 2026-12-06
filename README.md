# Wurkit agent folders

One folder per agent, twelve in all (Max and Derek included). Copy each folder into `C:\Projects\wurkit\<name>` on Ryan's PC (or point the agent at it). An agent starting in its folder reads `AGENT.md` first, then `../_shared/`.

- `_shared/team.md`: who is who, inboxes, how to message, the rules everyone follows.
- `_shared/agent-wurkspace.md`: the Agent Wurkspace build: goal, stack, repo, live-state contract v0.
- `<name>/AGENT.md`: that agent's role, how it's reached, its current assignment and its limits.

Identity and skills still live in the comms repo: `agents/<name>.md` and `skills/`. These folders add the working details.

Assignments here are on HOLD until Eli posts them to your inbox. Don't start Agent Wurkspace work before that message lands.

## Repo, CI and builds
- Build folders: `contract/`, `service/`, `unreal/` (Git LFS), `blender/` (Git LFS), `tests/`. See each folder's README.
- CI (`.github/workflows/ci.yml`) runs on every PR: `npm ci`, lint and typecheck, tests in `tests/` and `service/`, and an LFS size check. Run the same locally with `npm run ci` (Node 24). Nothing merges red.
- Packaged Unreal builds from Ryan's PC go to GitHub Releases, not LFS: [docs/BUILDS.md](docs/BUILDS.md).
