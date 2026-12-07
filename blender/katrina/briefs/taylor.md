# Brief: Taylor Monroe — executive assistant

Objects and palette below are the ones built for Taylor in `catalog.json` / `piece_specs.py`.
The original prose of Taylor's brief was not in the PC inbox fetch, so this file is
reconstructed from the shipped geometry; it is a record, not new art direction.

## Signature objects

| Piece | Id | Slot | Reads as |
| --- | --- | --- | --- |
| Small Gilt Mirror | `kt.decor.taylor.mirror` | wall | Round gold mirror with a polished glass disc and a small gold bracket at the top. |
| Brass Desk Bell | `kt.decor.taylor.bell` | desk | Walnut base, brass dome, gold button and a small brass handle on top. |

## Wall piece

`kt.decor.taylor.mirror` is a `0.60 m` gold ring around a `0.51 m` mirror, mounted with the
back at `Y=0`, bottom edge at `Z=0`, centred on `X`, facing `-Y`.

## Palette

`gold`, `mirror_glass`, `walnut`, `brass`.

## Build

```sh
blender --background --python-exit-code 1 --python scripts/taylor.py
```

Exports `assets/kt.decor.taylor.*.glb` + `.obj/.mtl` and `renders/blender/kt.decor.taylor.*.png`.
