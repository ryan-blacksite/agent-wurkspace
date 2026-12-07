# Brief: Trinity — content lead

Objects and palette below are the ones built for Trinity in `catalog.json` / `piece_specs.py`.
The original prose of Taylor's brief was not in the PC inbox fetch, so this file is
reconstructed from the shipped geometry; it is a record, not new art direction.

## Signature objects

| Piece | Id | Slot | Reads as |
| --- | --- | --- | --- |
| Best-post Thumbnail Grid | `kt.decor.trinity.thumbgrid` | wall | Black-framed whiteboard with a 3 × 3 grid of coloured thumbnail blocks. |
| Clapperboard | `kt.decor.trinity.clapperboard` | desk | Black clapperboard base with a hinged top stick and five white diagonal marks. |

## Wall piece

`kt.decor.trinity.thumbgrid` is `0.76 × 0.76 m` on a black-steel frame: back face at
`Y=0`, bottom edge at `Z=0`, centred on `X`, facing `-Y`.

## Palette

`whiteboard`, `black_steel`, `fly_blue`, `led_red`, `highlight_yellow`, `teal`,
`purple`, `orange`, `earth_green`, `led_green`, `fly_gold`, `hockey_white`.

## Build

```sh
blender --background --python-exit-code 1 --python scripts/trinity.py
```

Exports `assets/kt.decor.trinity.*.glb` + `.obj/.mtl` and `renders/blender/kt.decor.trinity.*.png`.
