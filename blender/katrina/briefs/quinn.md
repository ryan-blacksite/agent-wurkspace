# Brief: Quinn — light work

Objects and palette below are the ones built for Quinn in `catalog.json` / `piece_specs.py`.
The original prose of Taylor's brief was not in the PC inbox fetch, so this file is
reconstructed from the shipped geometry; it is a record, not new art direction.

## Signature objects

| Piece | Id | Slot | Reads as |
| --- | --- | --- | --- |
| Still-lake Watercolor | `kt.decor.quinn.watercolor` | wall | Wood-framed cream watercolour of a blue lake and green shoreline with a yellow sun. |
| Slow-brewing Teapot | `kt.decor.quinn.teapot` | desk | White ceramic round teapot with a brass knob, a spout and a side handle. |

## Wall piece

`kt.decor.quinn.watercolor` is `0.55 × 0.45 m` on a wood-oak frame: back face at
`Y=0`, bottom edge at `Z=0`, centred on `X`, facing `-Y`.

## Palette

`paper_cream`, `watercolor_blue`, `earth_green`, `highlight_yellow`, `wood_oak`,
`ceramic_white`, `brass`.

## Build

```sh
blender --background --python-exit-code 1 --python scripts/quinn.py
```

Exports `assets/kt.decor.quinn.*.glb` + `.obj/.mtl` and `renders/blender/kt.decor.quinn.*.png`.
