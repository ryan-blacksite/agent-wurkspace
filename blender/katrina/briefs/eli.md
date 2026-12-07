# Brief: Eli Thompson — technical orchestrator

Objects and palette below are the ones built for Eli in `catalog.json` / `piece_specs.py`.
The original prose of Taylor's brief was not in the PC inbox fetch, so this file is
reconstructed from the shipped geometry; it is a record, not new art direction.

## Signature objects

| Piece | Id | Slot | Reads as |
| --- | --- | --- | --- |
| Hand-drawn Org Chart | `kt.decor.eli.orgchart` | wall | Cream framed board, one teal card on top, three below it, three below those, joined by grey connector lines. |
| Team World Clock Board | `kt.decor.eli.worldclock` | wall | Walnut board with four clocks in a row, black bezels, cream faces, black hands. |
| Conductor's Baton | `kt.decor.eli.baton` | desk | Small walnut stand holding a white baton with an oak grip and tip. |

## Wall piece

`kt.decor.eli.orgchart` is `1.10 × 0.80 m` of art on a walnut frame: back face at
`Y=0`, bottom edge at `Z=0`, centred on `X`, facing `-Y` (Bridget's wall pivot).

## Palette

`paper_cream`, `teal`, `stone_grey`, `walnut`, `clock_face`, `black_steel`,
`paper_white`, `wood_oak`.

## Build

```sh
blender --background --python-exit-code 1 --python scripts/eli.py
```

Exports `assets/kt.decor.eli.*.glb` + `.obj/.mtl` and `renders/blender/kt.decor.eli.*.png`.
