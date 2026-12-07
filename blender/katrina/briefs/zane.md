# Brief: Zane — engineer

Objects and palette below are the ones built for Zane in `catalog.json` / `piece_specs.py`.
The original prose of Taylor's brief was not in the PC inbox fetch, so this file is
reconstructed from the shipped geometry; it is a record, not new art direction.

## Signature objects

| Piece | Id | Slot | Reads as |
| --- | --- | --- | --- |
| Rink at Golden Hour | `kt.decor.zane.rinkphoto` | wall | Black-framed white rink photo with blue boards, a red centre line, a blue face-off circle and an orange puck. |
| Leaning Hockey Stick | `kt.decor.zane.hockeystick` | floor | Wood stick leaning on a black rubber puck base with a black blade sleeve at the top. |

## Wall piece

`kt.decor.zane.rinkphoto` is `0.80 × 0.50 m` on a black-steel frame: back face at
`Y=0`, bottom edge at `Z=0`, centred on `X`, facing `-Y`.

## Palette

`hockey_white`, `black_steel`, `fly_blue`, `led_red`, `orange`, `wood_oak`,
`rubber_black`.

## Build

```sh
blender --background --python-exit-code 1 --python scripts/zane.py
```

Exports `assets/kt.decor.zane.*.glb` + `.obj/.mtl` and `renders/blender/kt.decor.zane.*.png`.
