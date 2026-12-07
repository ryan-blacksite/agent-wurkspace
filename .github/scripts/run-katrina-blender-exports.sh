#!/usr/bin/env bash
# Runs every scripts/*.py brief headless in Blender and checks export artifacts.
# Invoked from .github/workflows/blender-katrina.yml (not runtime).
set -uo pipefail

cd "$(dirname "$0")/../../blender/katrina"

failures=0
for script in scripts/*.py; do
  [[ -f "$script" ]] || continue
  agent="$(basename "$script" .py)"
  echo "=== blender: $script ($agent) ==="
  set +e
  xvfb-run -a blender --background --python-exit-code 1 --python "$script"
  rc=$?
  set -e
  if [[ "$rc" -ne 0 ]]; then
    echo "error: $script exited $rc"
    failures=1
    continue
  fi
  mapfile -t piece_ids < <(python3 - "$script" <<'PY'
import ast
import pathlib
import sys

path = pathlib.Path(sys.argv[1])
tree = ast.parse(path.read_text(encoding="utf-8"))
for node in tree.body:
    if isinstance(node, ast.Assign):
        for target in node.targets:
            if isinstance(target, ast.Name) and target.id == "PIECES":
                for pid in ast.literal_eval(node.value):
                    print(pid)
                raise SystemExit(0)
raise SystemExit(f"no PIECES in {path}")
PY
  )
  for piece_id in "${piece_ids[@]}"; do
    for rel in \
      "assets/${piece_id}.glb" \
      "assets/${piece_id}.obj" \
      "assets/${piece_id}.mtl" \
      "renders/blender/${piece_id}.png"; do
      if [[ ! -s "$rel" ]]; then
        echo "error: missing or empty export $rel (from $script)"
        failures=1
      fi
    done
  done
done

if [[ "$failures" -ne 0 ]]; then
  exit 1
fi