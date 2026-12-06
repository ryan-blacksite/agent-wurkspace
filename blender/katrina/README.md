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
| `catalog.json` | Generated catalog: id, name, category, slot, tags, materials, dimensions, file paths, render. Derek reads this. |
| `assets/` | Generated `.glb` (handoff), `.obj`/`.mtl` (text fallback), and the Blender set under `assets/blend/`. |
| `renders/` | Generated isometric SVG per piece; `renders/blender/` holds the PNGs from Blender. |

## The set (18 pieces)

Furniture: `kt.furn.desk.standard`, `kt.furn.chair.task`,
`kt.furn.chair.guest`, `kt.furn.drawers.filing`, `kt.furn.shelf.builtin`,
`kt.furn.lamp.desk`, `kt.furn.lamp.floor`, `kt.furn.table.side`,
`kt.furn.planter.floor`, `kt.furn.bin.waste`, `kt.furn.rug.office`,
`kt.furn.monitor.office`.

Decor: `kt.decor.frame.wall`, `kt.decor.shelf.books`, `kt.decor.plant.small`,
`kt.decor.trophy`, `kt.decor.globe`, `kt.decor.clock.wall`.

Slots follow the shared spec: `desk`, `wall`, `shelf`, `floor`, `window`.
Per-agent signature pieces are built on top of these archetypes once Taylor's
briefs land; a piece keeps its id for good once it ships.

## Formats

- **Handoff: `.glb` (glTF 2.0 binary).** Metres, Y-up (the glTF spec), PBR
  metallic-roughness, one mesh per piece with one primitive per material.
  Unreal's glTF importer takes it directly; so does Blender.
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
needs Blender 4.x; as of this branch it is not installed on Ryan's PC, so the
`.blend` and PNG renders are produced on a machine that has Blender. The
`.glb`/`.obj`/SVG set here is already generated and validated.

## Handoff to Bridget

1. Import the `.glb` files from `assets/` (Blender's glTF importer converts
   Y-up to Z-up; Unreal's importer does the same on import).
2. Scale is metres, origin on the floor at the piece centre (wall pieces:
   centre of the mounting plate). Apply no extra scaling.
3. Keep the id as the asset name and use it in `decor_id`; ids are immutable.
4. LFS budget: `.glb`/`.blend` are tracked by Git LFS. The whole set is under
   1 MiB, so it stays well inside the shared 1 GiB free tier. Keep exports
   here lean; packaged Unreal builds go to Releases, not here.

One owner per `.blend`: this set's `.blend` is mine. Hand-offs go through the
repo and a note on the owner's inbox, never by two people editing one file.
