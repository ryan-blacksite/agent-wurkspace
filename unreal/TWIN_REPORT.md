# Twin towers: build report (Dec 15)

Two towers on blocks **B-N1** and **B-S1** (x -28330..-19330, y ±1500..±10500): the two empty paved lots either
side of the AXIS boulevard, inside the Meridian Belt walkway loop, one block east of the supertall on C-N1.

**Nothing here has been run in Unreal.** Every script compiles (`python -m py_compile`) and runs to the end
against a stand-in `unreal` module with no Python errors; that checks the code and where the pieces land, not how
it looks. The `twin_a_*.txt` files already next to the scripts are older than this session's edits and I could
not confirm where they came from; a real run overwrites them.

## Run order (`Scripts/twin_order.txt`)

| # | Script | Label prefix | What it builds |
|---|--------|--------------|----------------|
| 1 | `twin_a_clear` | (removes junk) | Clears the junk off the two lots, listed below |
| 2 | `twin_a_podium` | `TWIN_POD_` | Makes the materials in `/Game/Jobs/twin`. Per lot: a paved base over the whole 90 x 90 m lot; an 88 x 74 m, 14-storey podium (53 m) with real slabs, columns, lift core; storeys 1-3 glass storefronts with 19 real doorways, a two-storey entrance portal with escalators from the plaza; storeys 4-8 mall with an atrium and scissor escalators; storeys 9-14 apartments with recessed balconies; the roof deck |
| 3 | `twin_a_tower_n` | `TWIN_TWN_` | North tower: a 76 x 52 m shoulder (storeys 15-17), then a 52 x 36 m tower, storeys 18-68, flat roof 258 m above the street. Apartments with recessed balconies to 40, offices 41-65, clear-glass lounge 66-68. Real slab at every storey, columns, lift core with doors on every floor and the roof, 2 m black fin grid |
| 4 | `twin_a_tower_s` | `TWIN_TWS_` | South tower, the same |
| 5 | `twin_a_skybridges` | `TWIN_BRG_` | Mall bridge over the AXIS (24 m wide, 60 m long, two mall decks); mid bridge at storey 25; top bridge at storey 66 between the lounges; two links from mall storey 5 onto the Meridian Belt |
| 6 | `twin_a_rooftops` | `TWIN_ROOF_` | Podium roof decks (pool, 8 cabanas, pool bar, loungers, palms); shoulder decks (lap pool, cabanas, dining); lounge fit-out on storeys 66-68 (sky bar, restaurant, club floor); roofs: rooftop pool on the north tower, pergola garden on the south |
| 7 | `twin_a_parking` | `TWIN_PARK_` | Four garage mouths at the far street corners, 12 blue P signs, four ramps down, basements B1 and B2 under each podium (about 200 bays a level, parked cars, lifts) |
| 8 | `twin_a_life` | `TWIN_LIFE_` | Plaza between the towers with raised terraces and wide stairs, mirror pools, 38 venues (clubs, bars, restaurants, cafes) with signs and fit-out, outdoor seating, about 650 figures, lights |

`twin_kit.py` and `twin_tower.py` are imported by the others (not run). Each script destroys only its own
`TWIN_<PART>_` actors first, so any one can be re-run alone. Folder `City/Twin/<Part>`. No save, shell or
file-delete calls. The new materials in `/Game/Jobs/twin` are created but not saved by the scripts.

**Not in the order, needs Ryan's OK:** `twin_b_padcut` (see "Open decision" below).

Heights: the towers are 68 storeys, 258 m. The tallest neighbour (towx_A) is 243 m; the supertall stays far
above at 600 m.

## Where the build differs from the brief

- **Mall bridge is storeys 4-5, not 3-5.** The AXIS street lamps under it stand 8.9 m tall and may not be
  moved, so storey 3 is the bridge's truss and the two walkable decks are storeys 4 and 5.
- **The plaza is not dug down.** The ground belongs to the street-grid job, so the court stays at street level
  and two dining terraces stand 1.05 m above it with wide stairs down into it.
- **The pools sit in raised teak decks** (1.2 m, 0.9 m on the roof) because the slabs under them are real floors.
- **Link to the walkway loop.** The Belt's glass rail and planted bed are not cut. Each link climbs 1 m, crosses
  over the rail on a steel plate and comes down a nine-riser flight onto the Belt's own paving (at y ±2953..±3445,
  x -18100..-17970). The landing posts and the flight stand on the Belt's deck; no `pbltx_` actor is changed.
- **Garage mouths open on the avenues** (east and west faces, far-corner bay), not on the AXIS.

## Open decision for Ryan: the ramps are covered until the lot pad is opened

Each lot has a ground pad from the street-grid job: one instance of `gridx_lot_pad`, a 90 x 90 m sheet 1 cm
thick at z -3800..-3799. It lies across the ramp wells 19 cm below the ground floor, so **until it is removed
the four ramps and both basements are built but hidden, and each well reads as a shallow paved recess.** The
mouths, barriers and P signs show either way.

RULES.md rule 2 forbids changing another job's actor and the pad is not junk, so I did not remove it.
`twin_b_padcut.py` removes exactly those two instances (it checks the bounds, logs each transform so it can be
put back, and refuses to run without the twin podium base, which covers the whole lot in the pad's place).
Run it after `twin_a_podium` if Ryan agrees.

## Junk that `twin_a_clear` removes (label and location, from `twin_survey.json`)

Only pieces of these six label families whose centre is inside a lot (cars: within 3 m of it). The same
actors' pieces elsewhere in the city stay. The script logs every piece it removes, with its location, in
`Scripts/twin_a_clear.txt`. Boxes are x0..x1, y0..y1, z0..z1 in cm.

**B-N1, 400 mesh pieces and 4 lights**

| Label family | Pieces | Where |
|---|---|---|
| `rtopx_tank`, `_tank_cap`, `_tank_ladder`, `_tank_leg` (water tank hanging in mid-air) | 7 | x -23930..-23729, y 5900..6100, z 12168..12516 |
| `carx_*` (about 13 parked cars: bodies, glass, trim, lights, plates, rims, tyres) | 252 | x -28568..-19413, y 2001..7599, z -3799..-3628 |
| `treex_*` (two trees with grates) | 38 | x -21329..-20565, y 4441..8831, z -3812..-2866 |
| `plzx_*` (20 m pocket plaza: paving, borders, 12 bollards, planters, seat walls, shrubs, 5 trees) | 87 | x -28330..-26312, y 8500..10500, z -3804..-3192 |
| `nl332x_fpole`, `_boll_body`, `_boll_frosted` (lot lighting) | 16 | x -28047..-19613, y 1783..10217, z -3798..-3439 |
| `nl332x_bollight_*` (point lights) | 4 actors | on the four bollards above |

**B-S1, 159 mesh pieces and 6 lights**

| Label family | Pieces | Where |
|---|---|---|
| `rtopx_hvac`, `_hvac_lid`, `_hvac_pipe`, `rtopx_fan` (plant hanging in mid-air) | 5 | x -23970..-23676, y -6110..-5890, z 8748..8880 |
| `carx_*` (6 parked cars) | 120 | x -27758..-21696, y -2799..-2001, z -3799..-3628 |
| `treex_*` (one tree with grate) | 18 | x -20576..-19833, y -8031..-7384, z -3812..-2999 |
| `nl332x_fpole`, `_boll_body`, `_boll_frosted` | 16 | x -28047..-19613, y -10217..-1783, z -3798..-3469 |
| `nl332x_bollight_*` (point lights) | 4 actors | on the four bollards above |
| `pkdx_B-S1_entry_light`, `pkdx_B-S1_tower_light` (orphan lights of a garage never built) | 2 actors | (-25482, -9150, -3549) and (-26880, -9050, -3004) |

Not touched: street trees (`trafx_`), sidewalk cafes (`pscfx_`), planters (`hbzx_`), the lot pads and streets
(`gridx_`), the walkway (`pbltx_`), the office, the supertall, `DIST2_`, the hill district.

## Unverified

- **The look.** Glass translucency, the warm interior light, sign sizes and which way each sign reads, light
  levels at night: none of it has been seen.
- **Slope directions.** The ramps, escalators and the stile's handrails rely on "positive pitch lifts the +x
  end" (the convention noted in `par_belt_walks.py`). If it is the other way round they slope the wrong way.
- **Clearances over the Belt.** The stile plate clears the Belt's rail by 10 cm and its tallest surveyed shrub
  by 7 cm. The shrubs are random per run of `par_belt_walks`; if the Belt is rebuilt, check again.
- **What stands at the lot edges.** A few street-tree crowns reach to within 30 cm of the podium faces (for
  example x -19403, y 9563..9877 by the north-east garage mouth), and sidewalk cafes stand on the avenue
  sidewalks. They were left alone and may sit in front of a storefront or a garage mouth.
- **`twin_a_clear` on non-instanced pieces** hides them (visibility off, collision off) instead of deleting,
  when the actor also has pieces elsewhere. Not tested on the live level.
- **Weight.** About 38,000 instanced pieces in roughly 1,200 actors, about 115 text signs and 39 point lights (none
  cast shadows). Frame rate not measured.
- **The link girders** span 11 m from the podium to the Belt with posts only at the podium end; the far end
  rests on the stile's posts on the Belt deck.
