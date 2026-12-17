# Cleanup 2: things not sitting on real ground

Date: 2026-12-15. Ryan: "the city looks like a normal city but with random mistakes: floating pads in the water or
in the sky."

This is the result of one read-only survey run in the editor (`Scripts/cleanup2_survey.py`, 139 s, 31,430 actors,
1,032,616 mesh pieces, 365,247 plants) and five fix scripts written from it. **Update, Dec 15: fix scripts 1 to 5
have been run in the editor and saved (87 groups lowered onto the ground). Do not run them again.** The
"Needs a decision" list below is now answered by cleanup 3: see "Cleanup 3" and "Removed" at the end of this file.
Positions are x, y in cm; heights are z.

Raw results: `C:/Projects/wurkit/_runner/cleanup2_suspects.json` (suspects and groups; group ids such as `F121`
below are from that file) and `cleanup2_inventory.json`.

## How to run

Run order is in `Scripts/cleanup2_order.txt`. Run each fix script directly in the editor
(`py "Scripts/cleanup2_fix_1.py"`), **not through `run_batch.ps1`**: its gate fails any script that moves a piece it
didn't create, and moving listed pieces is the whole job here. Nothing is saved by the scripts; look, then save.

Each script moves only the pieces written out in it, and only if each is still at the x, y the survey saw. Heights
are measured by a trace when the script runs, so a second run moves nothing. Each writes a log next to itself
(`cleanup2_fix_<n>.txt`) that says, piece by piece, what was lowered, by how much, and what was left alone and why.

## Fixed by the scripts

| Script | What | Where | How many | Fix |
|---|---|---|---|---|
| `cleanup2_fix_1.py` | Coast houses (`bay_coast_coast_house_a/b/c`) hanging 1.4 to 13.5 m above the ground. The hills under them were graded lower after they were placed. | West of downtown, x -53000..-43000, y 11000..21000; north-east bay shore, x 27000..35000, y 36000..42000 | 26 houses | Lowered onto the ground, uphill side set in a little; a concrete plinth (`cl2f1_..._plinth`) closes the downhill gap. |
| `cleanup2_fix_2.py` | Cars, buses and motorbikes (`vehx_`) hanging 0.6 to 19 m above the streets. | West side of downtown, x -55000..-30500, y -30600..22000 | 55 vehicles, 866 parts | Each vehicle, all parts together, lowered until its wheels touch. |
| `cleanup2_fix_3.py` | Garden pads (`cl225x_lawn`, `_path`, `_wall` and cap) hanging 1.2 to 2 m over the slope. | Houses east of the neon pad, x 38800..40250, y -19000..-16750 | 6 pads, 7 pieces | Lowered onto the highest ground point under each; a stone base (`cl2f3_..._plinth`) fills in below. |
| `cleanup2_fix_4.py` | Small things over bare ground, 1 to 10.5 m up: `onorx` planters, `ppnox` planters, `musl` busker stools and amp, an `onwx` bike-rack hoop. | Uptown (-44850, 30300) and (-26810, 41700); the Strip (-25480..-22180, -55350..-52650); Music district (75000, -63300) and (87300, -39400); Northwest (-55720, 28130) | 14 things, 39 pieces | Lowered until they touch the ground. |
| `cleanup2_fix_5.py` | Two park benches (`pltwx_bench_`) built at height 90 instead of ground level: 38.9 m up. | Bayfront park south of the tower, x 2800..3500, y -5100..-4900 (outside the tower plaza) | 2 benches, 28 pieces | Lowered onto the park. |

Things the scripts will leave alone on purpose, and log (they then belong in the list below):
- A coast house with anything but bare ground under it. The survey saw `F121` (-46694, 11642) hanging over the
  street crossing `gridx_asph_cross`. Other west-side houses stand over the new street grid; the log will name them.
- A coast house another job has roofed.
- A vehicle that would land on another vehicle, a roof or water. The survey saw motorbike `F574` (-54390, 18890)
  hanging over a `trafx` car.

## Needs a decision

Nothing here is removed or moved. Each needs someone to say where it belongs.

1. **Coast houses over the new streets (west of downtown).** Houses from the old hill now hang over the downtown
   grid (`F121` over a crossing at -46694, 11642; more in the fix 1 log). Lowering them would put a house on a road.
   Move them to a lot, or drop them from the level?
2. **Two coast houses dressed by `cl224x`** at (33580, 36010) `F71` and (32201, 35763) `F99`. The house box hangs
   4.6 to 6.8 m up, but `cl224x` built an apron at ground level and a roof around it, so it may already read as a
   house. Left alone; needs a look.
3. **Promenade houses, cars, bins, planters and a garden below the surface** (`promx_house_a0/a3/a4`, `promx_car_*`,
   `promx_bin`, `promx_planter`, `promx_garden_stonefoot`, hedges), x 27500..36000, y 35000..42000, heights -4800 to
   -3690. The survey read these as standing on the old sea floor (-4550) under the bay water. The Landscape next to
   them is at about -3300, so most are probably buried under the regraded shore and out of sight. I could not tell
   which from one survey. Raise the street and its houses onto the new ground, or leave them buried?
4. **Rooftop gear in the sky over two empty lots** (`rtopx_hvac`, `_fan`, `_tank`): 125 m and 160 m above
   `gridx_lot_pad` at (-23820, -6000) and (-23830, 6000). There is no tower under either. These look like the
   lots of towers lost in the Dec 14 `city_enterable` re-run. Rebuild the towers, or take the gear down?
5. **A rooftop bar with no building found under it** (`hnex_`, 293 pieces), neon pad, x 33490..35110, y 8690..9710,
   height -1672: 20.5 m above the `nglx` paving. Needs a look: is the pod under it missing?
6. **Bollard globe lamps 15.4 m above the bay** (`pbltx_..._bollard_globe_bulb`, 62 clusters of 1 to 4 globes) in two rows at
   y -288 and y 288, x 6850..22860, height -2206, with only water under them. Their bollards or deck are not
   below them. Where do they belong?
7. **Fruit bowls at height 0** (`hwlx_fruit_*`, 4 sets) at (-10200, 77970), (-23400, 67170), (-23400, 80970),
   (-47400, 80370): 3 to 18 m above the pergolas they hang over. Built at height 0 instead of on their bar tops.
   The bar tops aren't directly under them, so I didn't guess.
8. **The `ppnox` plaza on the Strip hangs about 2 m over a slope** (481 pieces, x -25130..-22490,
   y -55400..-52920). One edge is 77 cm off the ground, the middle 2 m. It needs a level pad under it (a grading or
   pad job), not a drop: lowering it would bury the uphill half.
9. **`trafx` cars buried up to 10.8 m in the hill** north-west of downtown (214 car parts, x -51070..-36510,
   y -23700..25060). The streets they drive on run into the kept hill (already in `Jobs/CLEANUP_NOTES.md`). A
   ground decision, not a prop fix.
10. **Seven built groups with no road within 80 m.** Six are in ring 3 at y about 100000..106500: the `cmpx`
    beer garden at (-71800, 102000), the `lakx` garage and cars at (-47800, 102000), and four `hlkx` bars at
    (-32000, 102700), (-20000, 102700), (-8000, 102700), (-35800, 105850). Nearest road piece is 108 to 168 m
    away. The seventh is a `musl` cafe at (75200, -68500), 107 m from a road. Each needs a road or path to it; I did not
    lay one because the ground between is unbuilt hillside and the route is a planning choice.

## Looked at and judged fine (no change)

The survey lists 3,435 groups of pieces that touch each other but not the ground. Most are small parts sitting a
few centimetres off the thing that holds them, not objects in the air:
- String lights, bulbs, wires, pergola slats, awnings, sails, signs, rails and rail posts (for example 1,027
  `rwl_bulb` River Walk bulbs, `bldk` rooftop pergolas, `tchx_string`, `gdnx_string`).
- Rooftop and facade parts of buildings whose walls are window panels (`wlnx_hotel` crowns, `hqk_*` roof rails,
  `onorx_tw` masts, `shopx_box`, `musx_win`).
- Things that belong off the ground or on water: `pbfx_b0..b4` hot-air balloons, `rwx_boat` River Walk boats,
  fountain jets, mist, `pkbx` kites, the `cl236x_sheet` water patches.
- Crossing signal heads (`xwkx_`), 63 groups: they are at the right height over the street; the ground trace under
  them hit the Landscape, which is higher than the street there.
- Sky-deck furniture `pgsdx` at (-18600, 19970) and (480, -3790): it sits just under the `pobx` deck rails at the
  same spots, so it is on a tower deck, not loose in the sky.

Also listed by the survey and not acted on:
- **In water, 1,487 actors.** Almost all are the built waterfront standing in the 50 cm of bay over the bay floor:
  north pad (`bxnl`, `bxns`, `bxnt`), neon pad (`bxet`, `bxes`, `ncanx`, `nglx`, `pnax`), boardwalks and piers
  (`plvx`, `pbwx`, `pmbwx`, `pwdx`, `marx`), riprap (`cl226x`). The `cl227x` shop fittings on the north pad
  (x 160..5730, y 26455..30305) are inside the pad's shops.
- **"Buried" road pieces** (`r2rdx_asph_*`, `cl213x_asph_*`, 3,190 pieces): these are deep road bodies built 5 m
  thick on purpose.
- **Plants in the air, 332 actors.** Mostly tree crowns reported because the trunk is a separate piece. Not checked
  further; plants were out of scope for these fixes.
- **Duplicates (155 actor pairs) and overlapping props (188 pairs).** The overlaps are mostly a car's own body,
  trim and glass from different actors (`cl216x_`, `promx_car_`). The duplicates were not triaged.

## Limits of the survey

- "Touching" is tested on boxes (rotated footprints, 25 cm tolerance), so a piece inside another piece's box counts
  as held up. A pad floating inside the outline of a bigger structure would be missed.
- Under the bay the bay floor is only about 50 cm below the water, so a pad lying in the water counts as resting
  on the floor and shows up in the "in water" list rather than as floating.
- Where two ground layers overlap (the Landscape over the old coast mesh), the survey's height cache sometimes read
  the lower one. The fix scripts do not use the survey's heights; they trace again from above each piece.
- 34 large tilted pieces (ramps, cables) were not checked.

# Cleanup 3: the decision list and the leftovers

Date: 2026-12-15. Ryan approved removing junk level actors that cannot be snapped onto ground or connected to a
road (`C:/Projects/wurkit/_runner/fable/removal_policy.md`). Seven scripts, `Scripts/cleanup3_fix_1.py` to
`cleanup3_fix_7.py`, with shared code in `cleanup3_lib.py` and the lists of what to act on in `cleanup3_data.py`.

**These scripts have not been run.** They were checked with `python -m py_compile`, pyflakes, and a dry run against
a small fake level outside the editor (every script, run twice; the second run changed nothing). They have never
touched the real level, so the first real run is the real test: read each log before saving.

## How to run

Order is in `Scripts/cleanup3_order.txt`. Run each directly in the editor (`py "Scripts/cleanup3_fix_1.py"`), not
through `run_batch.ps1`, for the same reason as cleanup 2. Nothing is saved by the scripts; look, then save.

- Each script acts only on the labels and spots written in `cleanup3_data.py`, and re-checks each piece at its
  x, y (and measures the ground again) before acting. A piece that is no longer there, or no longer wrong, is left
  alone and logged.
- Nothing is touched inside the tower plaza, the plateau pad, the walkway loop blocks (x -42400..-17300,
  y -12600..12600, which holds B-N1, B-S1 and the supertall block) or with a `DIST2_` or `TWIN_` label. The one
  exception is `cleanup3_fix_2.py`, which moves the walkway's own lamp globes onto the walkway's own bollards
  (item 6). If you would rather the twin-tower job owned that, skip that script.
- If a script hits an error, it removes nothing it had planned.
- **Do not re-run `cleanup2_fix_1.py` after `cleanup3_fix_1.py`.** It finds houses by number, and removing two
  houses renumbers the rest.

**Most removals are single pieces, not whole actors.** In this level one actor usually holds every copy of a mesh
(one `promx_car_body` actor holds all promenade car bodies). Destroying that actor would also take the good
copies. So the scripts remove only the bad copies (`remove_instance`, as `twin_a_clear.py` does) and destroy an
actor only when every piece in it is junk or it ends up empty.

## What each script does

| Script | Item | What it does |
|---|---|---|
| `cleanup3_fix_1.py` | 1, and the cleanup 2 skips | Lowers coast house `F47b` (-46119, 17243) onto the ground with a plinth. Removes the two coast houses that hang over streets (`F57`, `F121`) and 11 `vehx` vehicles that cleanup 2 skipped because they would land on other traffic. |
| `cleanup3_fix_2.py` | 6 | Moves 168 lamp globes (84 `pbltx_<segment>_bollard_globe_bulb_Sphere` actors) from their stray rows at y -288 / 288 onto the bollards of their own walkway segment. Nothing removed. |
| `cleanup3_fix_3.py` | 5, 7, 8 | `hnex` rooftop bar: lowered 20.5 m onto the paving if the ground under it is flat and clear, otherwise removed. `hwlx_fruit` bowls built at height 0: removed. `ppnox` plaza: stone plinths (`cl3f3_..._plinth`) built under its two floor slabs so it no longer hangs over the slope. |
| `cleanup3_fix_4.py` | 3 | Removes the sunken promenade street (the villa and garden pads in the water): `promx` houses, cars, bins, planters and garden pieces below the shore surface. Also removes the fourth water-taxi stop (`pwtx`) if the ground is measured above its deck. |
| `cleanup3_fix_5.py` | 9 | Removes `trafx` cars buried 1.5 m or more in the hill north-west of downtown (17 cars) and 5 street lamps with buried poles. |
| `cleanup3_fix_6.py` | 10 | Removes the seven built groups with no road within 80 m. **This takes out whole venues (about 3,700 pieces). It is its own script so you can skip it**, or delete lines from `STRANDED` in `cleanup3_data.py` to keep some. |
| `cleanup3_fix_7.py` | duplicates | Removes exact copies: same mesh, same material, same place to 1 cm. |

## Decisions on the ten items

1. **Coast houses over the new streets.** `F57` and `F121` removed (a house cannot sit on a crossing and there is
   no free lot beside them). `F47b` lowered: only another script's plinth was under it.
2. **`F71` and `F99`, dressed by `cl224x`.** No change. They have an apron and walls at ground level.
3. **Sunken promenade street.** Removed. It is under the regraded shore or the water and no road reaches it.
4. **Rooftop gear over B-N1 / B-S1.** Not touched: those lots belong to the twin-tower job (`twin_a_clear.py`
   already removes this gear).
5. **`hnex` rooftop bar.** Lowered if possible, else removed. The script decides from what it measures and logs
   which.
6. **Bollard globes over the bay.** Snapped onto their bollards.
7. **Fruit bowls at height 0.** Removed (20 pieces). Their bar tops are not under them.
8. **`ppnox` plaza.** Kept, given plinths.
9. **Buried `trafx` cars.** The 17 deep ones and 5 lamps removed. 21 cars only 0.6 to 1.1 m under the slope are
   left; they need the street graded, not removal.
10. **Seven stranded groups.** Removed (optional, see above). The ground to the nearest road is unbuilt hillside
    at 15 to 60 % slope, 107 to 168 m away, so I did not invent a road.

Duplicates (155 pairs): three kinds were real and are removed by fix 7. The ring 2 road was laid twice
(`r2rdx_`, 25 labels, about 37,000 copies). The neon canal wall exists twice (`wallx_` and `ncanx_wall_`, about
4,300 copies; the `ncanx_wall_` set is kept). 53 other labels hold a piece twice in one actor (about 1,000
copies). The remaining pairs are two different layers at one spot on purpose (table top and rim, glass and
backing, LED strip and rail) and are left.

Overlapping props (188 pairs): all are parts of one object (car body, trim and glass; mist cards; sign box and
frame). No change.

## Removed

This is the planned list. The as-run list, piece by piece with label, class, x, y, z, mesh, material and
transform, is written when the scripts run:
- `Scripts/cleanup3_fix_<n>.txt` (log) and `Scripts/cleanup3_fix_<n>_removed.json` (per script)
- `C:/Projects/wurkit/_runner/cleanup2_removed.json` (all scripts together; each run adds to it, it never shrinks)

Those files do not exist until the scripts run. To put a piece back, add an instance with the recorded transform
to the actor with the recorded label (or re-create the actor from the recorded mesh and material).

Class is `Actor` holding an `InstancedStaticMeshComponent` unless the log says otherwise; "pieces" are instances.

| Group | Label | What is removed | x | y | z | Why |
|---|---|---|---|---|---|---|
| F57 | `bay_coast_coast_house_a` | 1 piece | -52651 | 16601 | -2778 | coast house over the street trees |
| F121 | `bay_coast_coast_house_b` | 1 piece | -46694 | 11642 | -3361 | coast house over a crossing |
| F154 | `vehx_*` bus | 17 pieces | -18670 | -30000 | -2903 | would land on other traffic |
| F155 | `vehx_*` bus | 17 pieces | -16990 | -18001 | -2903 | same |
| F166 | `vehx_*` bus | 17 pieces | -54670 | -6000 | -2903 | same |
| F265 | `vehx_*` car | 15 pieces | -54680 | 7042 | -2660 | same |
| F273 | `vehx_*` car | 15 pieces | -52980 | 18251 | -2783 | same |
| F277 | `vehx_*` car | 15 pieces | -52980 | 21480 | -2174 | same |
| F278 | `vehx_*` car | 15 pieces | -45477 | 12850 | -3335 | same |
| F283 | `vehx_*` car | 15 pieces | -42680 | 7753 | -3585 | same |
| F285 | `vehx_*` car | 15 pieces | -52980 | 7878 | -2895 | same |
| F286 | `vehx_*` car | 15 pieces | -49485 | 11150 | -2971 | same |
| F574 | `vehx_*` motorbike | 14 pieces | -54392 | 18886 | -2176 | over a `trafx` car |
| F53 | `hnex_*` (29 actors, 293 pieces) | whole actors, only if it cannot be lowered | 33490..35110 | 8690..9710 | -1672 | rooftop bar 20.5 m up, no building |
| item 7 | `hwlx_fruit_*` (3 actors, 20 pieces) | whole actors | -10200, -23400, -23400, -47400 | 77970, 67170, 80970, 80370 | 6..30 | fruit bowls built at height 0 |
| item 3 | `promx_house_*`, `promx_car_*`, `promx_bin*`, `promx_planter*`, `promx_garden_*` | pieces with their top below -3680 (houses: buried 3 m or more) | 27000..36500 | 34800..42600 | -4800..-3690 | sunken promenade street |
| item 3 | `pwtx_*` stop 4 | pieces, only if the ground is above the deck | 41280..43950 | 19800..22320 | about -3705 | water-taxi stop under the shore |
| item 9 | `trafx_body/trim/glass/tyre/rim/head/tail/plate/badge_*` | car parts within 2.6 m of each spot below, 50 cm or more under ground | below | below | | buried in the hill |
| item 9 | `trafx_lamp_*` | lamp parts within 2 m of each spot below | below | below | | pole buried 1 m or more |
| R0 | `cmpx_*`, `prmnx_*` (118 actors, 1,180 pieces) | pieces in the box | -74232..-69428 | 99596..104404 | 4335..5224 | beer garden, no road within 108 m |
| R1 | `lakx_*`, `nr3lx_*` (25 actors, 1,632 pieces) | pieces in the box | -49484..-46176 | 100346..103654 | 6391..8511 | garage and cars, no road within 119 m |
| R2 | `hlkx_*`, `nl338x_*` (66 actors, 179 pieces) | pieces in the box | -32663..-31413 | 101669..103669 | 2949..3272 | bar, no road within 132 m |
| R3 | `hlkx_*`, `nl338x_*` (66 actors, 217 pieces) | pieces in the box | -8663..-7413 | 101863..103469 | 1130..1473 | bar, no road within 135 m |
| R4 | `hlkx_*`, `nl338x_*` (55 actors, 197 pieces) | pieces in the box | -20663..-19413 | 101863..103469 | 4397..4720 | bar, no road within 111 m |
| R5 | `hlkx_*`, `nl338x_*` (55 actors, 197 pieces) | pieces in the box | -36630..-35024 | 105225..106475 | 3966..4289 | bar, no road within 168 m |
| R7 | `musl_*` (28 actors, 94 pieces) | pieces in the box | 74722..75753 | -68946..-68054 | 5186..5529 | cafe, no road within 107 m |
| dup | `r2rdx_*` (25 labels, `DUP_TWICE`) | the second copy of each piece, about 37,000; an emptied actor is destroyed | ring 2 road | | | road laid twice |
| dup | `wallx_coping`, `wallx_stones0..7` | copies that match an `ncanx_wall_*` piece, about 4,300 | neon canal | | | wall built twice |
| dup | 53 labels (`DUP_SAME`) | the second copy, about 1,000 | various | | | same piece twice in one actor |

Buried car spots (x, y, cm under ground): (-50310, 23130, 608), (-38268, 24854, 261), (-49069, 23136, 671),
(-46752, 23777, 563), (-39199, 24598, 234), (-46567, 23123, 537), (-37702, 24879, 255), (-46659, 24916, 838),
(-42399, 21460, 154), (-47839, 23124, 568), (-45271, 23129, 520), (-50993, 24647, 1081), (-50783, 23701, 705),
(-51069, 23039, 553), (-44603, 23045, 469), (-38895, 24889, 262), (-38798, 24212, 156).

Buried lamp spots (x, y): (-47830, 25060), (-45330, 25060), (-50330, 22940), (-47830, 22940), (-45330, 22940).

The counts above come from the Dec 15 survey. The real counts are whatever each log says after the run.

## Not handled

- **Two `vehx` vehicles inside the walkway loop blocks** (`F156`, `F160`): left to the twin-tower job.
- **21 `trafx` cars 0.6 to 1.1 m into the slope**, around x -49600..-36700, y 20500..24300; (-48600, 0);
  x -45200..-44400, y -12900..-11100; and x -42700..-39400, y -23700..-20500. Needs the street graded.
- **Half-buried props on slopes elsewhere** (`hlkx` bars at y 91000..92700, `musl`, `onorx` stanchions, `osoux`,
  `hilx` vine posts, `r3pk` lawns). They need grading or pads, which is a ground job; nothing was removed.
- **Standalone platforms over water** (`pwdx`, `pycx`, `pmpdx`, `pwtx` stops 1 to 3, `plvx`). The survey cannot
  tell whether each one reaches the shore. None was removed or bridged; they need a look in the editor. A
  floating pad you saw that is not in the promenade area above is probably one of these and is still there.
- **Lights.** The scripts move and remove mesh pieces. Lights belonging to the moved lamp globes and the removed
  street lamps were not moved or removed. Fix 6 does take the venue lights with the `nr3lx_` and `nl338x_`
  prefixes inside its boxes. Check for stray glows after the run.
- **Plants in the air** (332 actors): still not checked.
