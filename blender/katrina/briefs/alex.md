# Brief: Alex — engineer

Objects and palette below are the ones built for Alex in `catalog.json` / `piece_specs.py`.
The original prose of Taylor's brief was not in the PC inbox fetch, so this file is
reconstructed from the shipped geometry; it is a record, not new art direction.

## Signature objects

| Piece | Id | Slot | Reads as |
| --- | --- | --- | --- |
| Small Star Lamp | `kt.decor.alex.starlamp` | desk | Black base, aluminium stem and a warm glowing star of four crossed bars. |
| One-thing Print | `kt.decor.alex.print` | wall | Black-framed cream print with four grey text rules and one blue accent block. |

## Wall piece

`kt.decor.alex.print` is `0.50 × 0.70 m` on a black-steel frame: back face at
`Y=0`, bottom edge at `Z=0`, centred on `X`, facing `-Y`.

## Palette

`black_steel`, `aluminum`, `lamp_glow`, `paper_cream`, `stone_grey`, `fly_blue`.

## Build

```sh
blender --background --python-exit-code 1 --python scripts/alex.py
```

Exports `assets/kt.decor.alex.*.glb` + `.obj/.mtl` and `renders/blender/kt.decor.alex.*.png`.
