# Brief: Katrina — developer and QA

Objects and palette below are the ones built for Katrina in `catalog.json` / `piece_specs.py`.
The original prose of Taylor's brief was not in the PC inbox fetch, so this file is
reconstructed from the shipped geometry; it is a record, not new art direction.

## Signature objects

| Piece | Id | Slot | Reads as |
| --- | --- | --- | --- |
| All-green Checklist | `kt.decor.katrina.checklist` | wall | Cream board with six grey checklist lines and a green tick beside each. |
| Break-it QA Stamp | `kt.decor.katrina.stamp` | desk | Red ink pad and a wood stamp with a post handle and round knob. |
| Bug Plush | `kt.decor.katrina.bugplush` | shelf | Purple plush bug with a smaller head, two white eyes and black antennae. |

## Wall piece

`kt.decor.katrina.checklist` is `0.70 × 0.90 m` on a walnut frame: back face at
`Y=0`, bottom edge at `Z=0`, centred on `X`, facing `-Y`.

## Palette

`paper_cream`, `stone_grey`, `led_green`, `walnut`, `ink_red`, `wood_oak`,
`bug_purple`, `paper_white`, `rubber_black`.

## Build

```sh
blender --background --python-exit-code 1 --python scripts/katrina.py
```

Exports `assets/kt.decor.katrina.*.glb` + `.obj/.mtl` and `renders/blender/kt.decor.katrina.*.png`.
