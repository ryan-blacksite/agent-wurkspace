# Brief: Ryan — CEO

Objects and palette below are the ones built for Ryan in `catalog.json` / `piece_specs.py`.
The original prose of Taylor's brief was not in the PC inbox fetch, so this file is
reconstructed from the shipped geometry; it is a record, not new art direction.

## Signature objects

| Piece | Id | Slot | Reads as |
| --- | --- | --- | --- |
| Winged FLY Shield Print | `kt.decor.ryan.shieldprint` | wall | Fly-blue field with a gold winged shield mark; our own FLY mark, not a real logo. |
| Lions Pin Display | `kt.decor.ryan.pindisplay` | desk | Walnut base and stand holding a navy board with six gold pins in red centres. |

## Wall piece

`kt.decor.ryan.shieldprint` is `0.90 × 0.80 m` on a gold frame: back face at
`Y=0`, bottom edge at `Z=0`, centred on `X`, facing `-Y`.

## Palette

`fly_blue`, `fly_gold`, `walnut`, `navy`, `led_red`.

## Build

```sh
blender --background --python-exit-code 1 --python scripts/ryan.py
```

Exports `assets/kt.decor.ryan.*.glb` + `.obj/.mtl` and `renders/blender/kt.decor.ryan.*.png`.
