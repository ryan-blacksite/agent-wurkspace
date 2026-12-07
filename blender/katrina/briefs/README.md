> **Retired (Ryan, Dec 7):** the personal props from these briefs are no longer placed. Ryan wants generic,
> real-looking decor in a modern monochrome office, not made-up custom pieces. `layout/make_layout.py` and the
> hire step in `service/decor/hire.ts` skip every `kt.decor.<agent>.<thing>` piece plus `kt.decor.frame.wall`,
> `kt.decor.trophy` and `kt.decor.globe`. The pieces stay in the catalog. New decor must look like a real product.

# Decor briefs — one Blender script per agent office

The thirteen briefs are the thirteen agent offices. Each brief is one script in
`../scripts/<agent>.py` that builds that agent's signature pieces at real size
(metres, Z-up, front `-Y`) and exports them. Geometry lives in `../piece_specs.py`;
the scripts only select pieces, so adding a piece never means editing a script.

One brief ships per PR (two or three pieces), so the set merges as it is ready.

| # | Agent | Pieces | Script |
| --- | --- | --- | --- |
| 1 | Eli Thompson | `kt.decor.eli.orgchart`, `kt.decor.eli.worldclock`, `kt.decor.eli.baton` | `scripts/eli.py` |
| 2 | Taylor Monroe | `kt.decor.taylor.mirror`, `kt.decor.taylor.bell` | `scripts/taylor.py` |
| 3 | Grady | `kt.decor.grady.deployphoto`, `kt.decor.grady.launchbutton`, `kt.decor.grady.rocket` | `scripts/grady.py` |
| 4 | Bridget | `kt.decor.bridget.colorwheel`, `kt.decor.bridget.brushjar` | `scripts/bridget.py` |
| 5 | Kori | `kt.decor.kori.blueprint`, `kt.decor.kori.lunaglobe` | `scripts/kori.py` |
| 6 | Katrina | `kt.decor.katrina.checklist`, `kt.decor.katrina.stamp`, `kt.decor.katrina.bugplush` | `scripts/katrina.py` |
| 7 | Trinity | `kt.decor.trinity.thumbgrid`, `kt.decor.trinity.clapperboard` | `scripts/trinity.py` |
| 8 | Alex | `kt.decor.alex.starlamp`, `kt.decor.alex.print` | `scripts/alex.py` |
| 9 | Zane | `kt.decor.zane.rinkphoto`, `kt.decor.zane.hockeystick` | `scripts/zane.py` |
| 10 | Quinn | `kt.decor.quinn.watercolor`, `kt.decor.quinn.teapot` | `scripts/quinn.py` |
| 11 | Max | `kt.decor.max.emblem`, `kt.decor.max.letteropener` | `scripts/max.py` |
| 12 | Derek | `kt.decor.derek.teamphoto`, `kt.decor.derek.toolbox` | `scripts/derek.py` |
| 13 | Ryan | `kt.decor.ryan.shieldprint`, `kt.decor.ryan.pindisplay` | `scripts/ryan.py` |

## Run a brief

```sh
blender --background --python-exit-code 1 --python scripts/eli.py
```

Each run writes, per piece:

* `assets/<id>.glb` — the handoff model (real Blender export replaces the pure-Python placeholder).
* `assets/<id>.obj` + `assets/<id>.mtl` — Z-up text fallback.
* `renders/blender/<id>.png` — framed preview for the catalog.

## CI hook (for Grady)

Run every shipped brief and fail the job on the first bad build:

```sh
for script in scripts/*.py; do
  blender --background --python-exit-code 1 --python "$script" || exit 1
done
```

`../briefs_check.py` is a plain-Python structural check (no Blender): every squad
agent has a brief and a script, every script names its real piece ids, ids are
unique and slots are valid. `--require-all` turns the still-queued briefs into
errors once all thirteen exist.

## Note on the source prose

Taylor's original brief text was not delivered to this PC's inbox; only the built
objects were. These records are reconstructed from `piece_specs.py` and should be
treated as the record of what shipped, not as new art direction.
