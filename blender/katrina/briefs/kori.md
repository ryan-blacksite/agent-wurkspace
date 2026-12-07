# Brief: Kori — backend lead

Objects and palette below are the ones built for Kori in `catalog.json` / `piece_specs.py`.
The original prose of Taylor's brief was not in the PC inbox fetch, so this file is
reconstructed from the shipped geometry; it is a record, not new art direction.

## Signature objects

| Piece | Id | Slot | Reads as |
| --- | --- | --- | --- |
| Backend Blueprint | `kt.decor.kori.blueprint` | wall | Fly-blue canvas on an aluminium frame with white plan lines and a central spine. |
| Luna Moon Globe | `kt.decor.kori.lunaglobe` | desk | Black base, brass stem and a grey moon sphere on a horizontal brass axis rod. |

## Wall piece

`kt.decor.kori.blueprint` is `0.90 × 0.60 m` on an aluminium frame: back face at
`Y=0`, bottom edge at `Z=0`, centred on `X`, facing `-Y`.

## Palette

`fly_blue`, `aluminum`, `hockey_white`, `black_steel`, `brass`, `moon_grey`.

## Build

```sh
blender --background --python-exit-code 1 --python scripts/kori.py
```

Exports `assets/kt.decor.kori.*.glb` + `.obj/.mtl` and `renders/blender/kt.decor.kori.*.png`.
