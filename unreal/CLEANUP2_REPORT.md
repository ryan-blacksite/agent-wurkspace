# Cleanup 2: things not sitting on real ground

Date: 2026-12-15. Ryan: "the city looks like a normal city but with random mistakes: floating pads in the water or
in the sky."

This is the result of one read-only survey run in the editor (`Scripts/cleanup2_survey.py`, 139 s, 31,430 actors,
1,032,616 mesh pieces, 365,247 plants) and five fix scripts written from it. **The fix scripts have not been run
yet.** They were checked with `python -m py_compile`, pyflakes, and a dry run against a small fake level outside
the editor. Positions are x, y in cm; heights are z.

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
