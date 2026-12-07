# Katrina's furniture and decor

Everyday office furniture and per-agent decor for the Agent Wurkspace, one
piece per id in `catalog.json` for Derek's decor catalog. Bridget owns hero
pieces and the final look pass; this folder is the everyday set that dresses
every office.

## What is here

| File | Purpose |
| --- | --- |
| `piece_specs.py` | Single source of truth: every piece as primitive parts, real-world metres, Z-up. |
| `generate_assets.py` | Pure-Python exporter. Writes `.glb`, `.obj`+`.mtl`, the isometric SVG preview and `catalog.json`. |
| `validate_assets.py` | Checks the GLB structure, OBJ/MTL links, catalog ids, slots and dimensions. |
| `build_in_blender.py` | Runs inside Blender: imports the GLBs, lays out the set, saves the `.blend`, renders a PNG per piece. |
| `catalog.json` | Generated catalog: id, name, category, agent, slot, pivot, tags, materials, dimensions, file paths, render. Derek reads this. |
| `assets/` | Generated `.glb` (handoff), `.obj`/`.mtl` (text fallback), and the Blender set under `assets/blend/`. |
| `renders/` | Generated isometric SVG per piece; `renders/blender/` holds the PNGs from Blender. |

## The set (47 pieces)

Shared everyday set (18): `kt.furn.desk.standard`, `kt.furn.chair.task`,
`kt.furn.chair.guest`, `kt.furn.drawers.filing`, `kt.furn.shelf.builtin`,
`kt.furn.lamp.desk`, `kt.furn.lamp.floor`, `kt.furn.table.side`,
`kt.furn.planter.floor`, `kt.furn.bin.waste`, `kt.furn.rug.office`,
`kt.furn.monitor.office`; `kt.decor.frame.wall`, `kt.decor.shelf.books`,
`kt.decor.plant.small`, `kt.decor.trophy`, `kt.decor.globe`,
`kt.decor.clock.wall`.

Per-agent decor (29, from Taylor's decor briefs; `catalog.json` carries an
`agent` field on each):

| Agent | Pieces |
| --- | --- |
| Eli | `kt.decor.eli.orgchart` (wall), `kt.decor.eli.worldclock` (wall), `kt.decor.eli.baton` (desk) |
| Taylor | `kt.decor.taylor.mirror` (wall), `kt.decor.taylor.bell` (desk) |
| Grady | `kt.decor.grady.deployphoto` (wall), `kt.decor.grady.launchbutton` (desk), `kt.decor.grady.rocket` (desk) |
| Bridget | `kt.decor.bridget.colorwheel` (wall), `kt.decor.bridget.brushjar` (desk) |
| Kori | `kt.decor.kori.blueprint` (wall), `kt.decor.kori.lunaglobe` (desk) |
| Katrina | `kt.decor.katrina.checklist` (wall), `kt.decor.katrina.stamp` (desk), `kt.decor.katrina.bugplush` (shelf) |
| Trinity | `kt.decor.trinity.thumbgrid` (wall), `kt.decor.trinity.clapperboard` (desk) |
| Alex | `kt.decor.alex.print` (wall), `kt.decor.alex.starlamp` (desk) |
| Zane | `kt.decor.zane.rinkphoto` (wall), `kt.decor.zane.hockeystick` (floor) |
| Quinn | `kt.decor.quinn.watercolor` (wall), `kt.decor.quinn.teapot` (desk) |
| Max | `kt.decor.max.emblem` (wall), `kt.decor.max.letteropener` (desk) |
| Derek | `kt.decor.derek.teamphoto` (wall), `kt.decor.derek.toolbox` (shelf) |
| Ryan | `kt.decor.ryan.shieldprint` (wall), `kt.decor.ryan.pindisplay` (desk) |

Slots follow the shared spec: `desk`, `wall`, `shelf`, `floor`, `window`.
A piece keeps its id for good once it ships.

## Pivot and orientation (Bridget's import convention)

Every piece faces **-Y** in Blender, with no pre-scaling.

| Slot | Pivot |
| --- | --- |
| `wall` | Back-face centre, bottom edge: back at Y=0, bottom at Z=0, centred on X. |
| `floor` | Centre of the footprint on the floor: Z=0. |
| `desk`, `shelf`, `window` | The piece's own base, at Z=0. |

`catalog.json` records the convention as `pivot` per piece and in
`pivotConventions`, and `validate_assets.py` checks it against the geometry.
Wall art, clocks and mirrors all mount flush at Y=0 and project toward -Y.
The Ryan print uses our own winged FLY mark, not a real logo.

## Formats

- **Handoff: `.glb` (glTF 2.0 binary).** Metres, Y-up (the glTF spec), PBR
  metallic-roughness, one mesh per piece with one primitive per material.
  Unreal's glTF/Interchange importer takes it directly; so does Blender.
  Materials are solid PBR colours: no image textures, so nothing external is
  referenced and the embedded-texture limit is not a concern.
- **Fallback: `.obj` + `.mtl`.** Same geometry, Z-up, plain text, for any
  importer that prefers OBJ.
- **Blender set: `assets/blend/katrina_set.blend`.** One owner file, produced
  by `build_in_blender.py`.
- **Renders: `renders/<id>.svg`** is an isometric blockout generated with the
  assets. `renders/blender/<id>.png` is the real Eevee render.

## Regenerate

```
python generate_assets.py      # assets, renders, catalog (needs only Python 3)
python validate_assets.py      # must print OK
blender --background --python build_in_blender.py   # .blend + PNG renders
```

The pure-Python steps run anywhere, including this PC. `build_in_blender.py`
needs Blender 4.x or newer; Blender is not installed on Ryan's PC, so Eli runs
it on the cloud session (Blender 5.3) as soon as this branch is on GitHub. The
script takes either `blender --background --python build_in_blender.py` or a
plain `python` that has the `bpy` module. The `.glb`/`.obj`/SVG set here is
already generated and validated.

## Catalog check (AWK-9)

`tools/check-decor.mjs` keeps `catalog.json` and Derek's decor specs in
`service/decor/` from drifting apart. It fails on a bad or duplicate piece id,
a slot outside `desk`/`wall`/`shelf`/`floor`/`window` (`back_wall` is accepted
as a `wall` alias), a piece missing its model, render or `.blend`, a color that
is not `#RRGGBB`, and a spec `piece_id` that is not in the catalog. An empty
catalog passes.

```
node blender/katrina/tools/check-decor.mjs                            # exits 1 with the piece and reason on drift
node --test blender/katrina/tools/check-decor.test.mjs                # the check's own tests
```

CI wiring is a root-file change outside `blender/`, so Grady adds it: run
`node blender/katrina/tools/check-decor.mjs` as a step in
`.github/workflows/ci.yml` (and add `"blender/katrina/tools/**/*.test.mjs"` to
the `test` glob in `package.json`).

## Handoff to Bridget

1. Import the `.glb` files from `assets/` (Blender's glTF importer converts
   Y-up to Z-up; Unreal's importer does the same on import).
2. Scale is metres, front faces -Y, and the pivot follows the table above
   (floor pieces at the footprint centre, wall pieces at the back-face centre
   bottom edge). Apply no extra scaling.
3. Keep the id as the asset name and use it in `decor_id`; ids are immutable.
4. LFS budget: `.glb`/`.blend` are tracked by Git LFS. The whole set is about
   5 MiB, so it stays well inside the shared 1 GiB free tier. Keep exports
   here lean; packaged Unreal builds go to Releases, not here.

One owner per `.blend`: this set's `.blend` is mine. Hand-offs go through the
repo and a note on the owner's inbox, never by two people editing one file.
