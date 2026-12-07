# Brief: Grady — merge captain

Objects and palette below are the ones built for Grady in `catalog.json` / `piece_specs.py`.
The original prose of Taylor's brief was not in the PC inbox fetch, so this file is
reconstructed from the shipped geometry; it is a record, not new art direction.

## Signature objects

| Piece | Id | Slot | Reads as |
| --- | --- | --- | --- |
| First Clean Deploy Photo | `kt.decor.grady.deployphoto` | wall | Black-framed blue canvas with a gold rule and two green streaks, like a clean launch chart. |
| Big Green Launch Button | `kt.decor.grady.launchbutton` | desk | Black base, chrome ring, red warning ring and a large green dome. |
| Model Rocket | `kt.decor.grady.rocket` | desk | Walnut base, white body, red nose cone, two red fins. |

## Wall piece

`kt.decor.grady.deployphoto` is `0.70 × 0.50 m` on a black-steel frame: back face at
`Y=0`, bottom edge at `Z=0`, centred on `X`, facing `-Y`.

## Palette

`canvas_blue`, `black_steel`, `fly_gold`, `led_green`, `chrome`, `led_red`,
`hockey_white`, `paper_white`, `walnut`.

## Build

```sh
blender --background --python-exit-code 1 --python scripts/grady.py
```

Exports `assets/kt.decor.grady.*.glb` + `.obj/.mtl` and `renders/blender/kt.decor.grady.*.png`.
