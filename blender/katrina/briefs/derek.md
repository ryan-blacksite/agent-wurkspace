# Brief: Derek — light work

Objects and palette below are the ones built for Derek in `catalog.json` / `piece_specs.py`.
The original prose of Taylor's brief was not in the PC inbox fetch, so this file is
reconstructed from the shipped geometry; it is a record, not new art direction.

## Signature objects

| Piece | Id | Slot | Reads as |
| --- | --- | --- | --- |
| First-day Team Photo | `kt.decor.derek.teamphoto` | wall | Wood-framed cream photo with five blue figures and five white head discs. |
| Tiny Toolbox | `kt.decor.derek.toolbox` | shelf | Red steel toolbox with a black lid, latch and two handle posts. |

## Wall piece

`kt.decor.derek.teamphoto` is `0.60 × 0.45 m` on a wood-oak frame: back face at
`Y=0`, bottom edge at `Z=0`, centred on `X`, facing `-Y`.

## Palette

`paper_cream`, `wood_oak`, `fly_blue`, `ceramic_white`, `led_red`, `black_steel`.

## Build

```sh
blender --background --python-exit-code 1 --python scripts/derek.py
```

Exports `assets/kt.decor.derek.*.glb` + `.obj/.mtl` and `renders/blender/kt.decor.derek.*.png`.
