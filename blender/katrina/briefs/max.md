# Brief: Max — auditor

Objects and palette below are the ones built for Max in `catalog.json` / `piece_specs.py`.
The original prose of Taylor's brief was not in the PC inbox fetch, so this file is
reconstructed from the shipped geometry; it is a record, not new art direction.

## Signature objects

| Piece | Id | Slot | Reads as |
| --- | --- | --- | --- |
| Magnifier Emblem | `kt.decor.max.emblem` | wall | Cream board with a brass magnifier ring around a mirror lens and a wood handle. |
| Brass Letter Opener | `kt.decor.max.letteropener` | desk | Slim brass blade with a wood handle, lying at a slight angle. |

## Wall piece

`kt.decor.max.emblem` is `0.50 × 0.60 m` on a walnut frame: back face at
`Y=0`, bottom edge at `Z=0`, centred on `X`, facing `-Y`.

## Palette

`paper_cream`, `walnut`, `brass`, `mirror_glass`, `wood_oak`.

## Build

```sh
blender --background --python-exit-code 1 --python scripts/max.py
```

Exports `assets/kt.decor.max.*.glb` + `.obj/.mtl` and `renders/blender/kt.decor.max.*.png`.
