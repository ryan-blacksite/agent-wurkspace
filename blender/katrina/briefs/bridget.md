# Brief: Bridget — frontend lead

Objects and palette below are the ones built for Bridget in `catalog.json` / `piece_specs.py`.
The original prose of Taylor's brief was not in the PC inbox fetch, so this file is
reconstructed from the shipped geometry; it is a record, not new art direction.

## Signature objects

| Piece | Id | Slot | Reads as |
| --- | --- | --- | --- |
| Painted Color Wheel | `kt.decor.bridget.colorwheel` | wall | Whiteboard disc with six painted wedges (red, orange, yellow, green, blue, purple) around a small white centre. |
| Jar of Brushes | `kt.decor.bridget.brushjar` | desk | White ceramic jar with an aluminium rim and five brushes in red, orange, blue, green and purple, each with a wood handle. |

## Wall piece

`kt.decor.bridget.colorwheel` is a `0.68 × 0.68 m` disc: back face at `Y=0`, bottom
edge at `Z=0`, centred on `X`, facing `-Y`.

## Palette

`whiteboard`, `led_red`, `orange`, `highlight_yellow`, `earth_green`, `fly_blue`,
`purple`, `ceramic_white`, `aluminum`, `wood_oak`.

## Build

```sh
blender --background --python-exit-code 1 --python scripts/bridget.py
```

Exports `assets/kt.decor.bridget.*.glb` + `.obj/.mtl` and `renders/blender/kt.decor.bridget.*.png`.
