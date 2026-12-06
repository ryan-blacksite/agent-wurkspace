# Katrina Blender script CI

Pull requests that touch `blender/katrina/**` run
[`.github/workflows/blender-katrina.yml`](../../../.github/workflows/blender-katrina.yml).
The job installs Blender on `ubuntu-latest`, finds **changed** `.py` files under
`blender/katrina/`, and runs each entry-point script headless:

```text
blender -b -P <script>
```

Library modules and legacy tooling are listed in [`skip_scripts.txt`](skip_scripts.txt)
and are not executed by CI.

## Script contract (for authors without Blender locally)

Each validated script is run with these environment variables set:

| Variable | Required | Meaning |
| --- | --- | --- |
| `OUTPUT_DIR` | yes | Directory where the script must write at least one **model** file. CI creates it before your script runs. Use an absolute path from `os.environ["OUTPUT_DIR"]`. |
| `PREVIEW_PATH` | no | If set, write a still image here (`.png`/`.jpg`/`.webp`). When omitted, CI accepts any image under `OUTPUT_DIR`, or renders a fallback preview from the exported model. |

**Success rules**

1. Exit code `0` (no uncaught Python exception).
2. At least one model file under `OUTPUT_DIR` with extension:
   `.glb`, `.gltf`, `.obj`, `.fbx`, `.stl`, `.blend`, `.usd`, or `.usdz`.

For optional preview renders on CI runners, prefer **Cycles on CPU**
(`scene.render.engine = "CYCLES"`, `scene.cycles.device = "CPU"`). Eevee needs
EGL and is easy to break headless.

**Pivot and units** still follow the parent [`../README.md`](../README.md)
(metres, Z-up in Blender, front faces **-Y**).

**Minimal example** — [`samples/export_cube.py`](samples/export_cube.py):

```python
import os
import bpy

out = os.environ["OUTPUT_DIR"]
os.makedirs(out, exist_ok=True)
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.5))
bpy.ops.export_scene.gltf(filepath=os.path.join(out, "piece.glb"), export_format="GLB")
```

Place new piece scripts anywhere under `blender/katrina/` except paths in
`skip_scripts.txt`. Name files after the piece id when possible
(e.g. `kt.decor.katrina.example.py`).

## Local dry run

```bash
export BLENDER_BIN=blender   # or path to Blender 4.x linux tarball
export OUTPUT_DIR=/tmp/katrina-out
export PREVIEW_PATH=/tmp/katrina-out/preview.png
blender -b -P blender/katrina/ci/samples/export_cube.py

chmod +x blender/katrina/ci/run_pr_scripts.sh
ARTIFACT_ROOT=/tmp/ci-artifacts blender/katrina/ci/run_pr_scripts.sh origin/main HEAD
```

## CI artifacts

On each PR, GitHub Actions uploads `ci-artifacts/blender-katrina/` containing
per-script logs, exported models, preview PNGs, and `manifest.txt`.