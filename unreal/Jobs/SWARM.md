# Office swarm: the job list

Ryan (Dec 9): go on the office swarm. Read `RULES.md` first. Take the first `open` job whose "needs" are done.
Claim it with a `swarm/<job-id>` branch (see `RULES.md`). PC and Mac workers share this list; the claim branch
is what stops two workers taking the same job, so always claim before you start.

Before you hand in, do the self-review passes in `RULES.md` (at least one bug pass and one cleanup pass, held to the
photoreal bar) and list what each pass found. A script handed in without them goes back to the worker.

Bridget keeps the Status column up to date on main. Statuses: `open`, `claimed`, `review` (script in, Bridget
running it), `fixing` (worker has notes), `cleanup` (Bridget/Fable), `final` (Kori), `done`.

| # | Job id | What | Label prefix | Folder | Needs | Status |
|---|--------|------|--------------|--------|-------|--------|
| 1 | `bay_boats_detail` | Detailed motor yachts in the bay | `boatd_` | `Bay/BoatsDetail` | | done (PR #125) |
| 2 | `f10_reception_desk` | Three-quarter-circle reception booth, waiting area | `recp_` | `Floor1/Reception` | | done (PR #120; final pass PR #128) |
| 3 | `bay_cars_detail` | Detailed cars on the streets | `carx_` | `Bay/CarsDetail` | | done (PR #124) |
| 4 | `lobby_decor` | Small finishing decor in the ground lobby | `lobx_` | `Lobby/Decor` | | done (PR #119) |
| 5 | `bay_trees_detail` | Real street trees | `treex_` | `Bay/TreesDetail` | | done (PR #123) |
| 6 | `bay_lamps_detail` | Real street lamps | `lampx_` | `Bay/LampsDetail` | | done (PR #121) |
| 7 | `bay_quay_detail` | Bollards, mooring piles, quay ladders | `quayx_` | `Bay/QuayDetail` | | done (PR #122) |
| 8 | `f10_waiting_area` | Waiting area seating where the FLY wall was | `wait_` | `Floor1/Reception` | done | done (PR #127) |
| 9 | `out_park` | Bayfront park: real trees in groupings, real grass, paths, borders | `parkx_` | `Bay/ParkDetail` | | done (on main) |
| 10 | `out_seawall` | Riprap stone and a real seawall edge where water meets land | `wallx_` | `Bay/SeawallDetail` | | done (on main) |
| 11 | `out_ship` | A real-looking cargo ship instead of the box ship | `shipx_` | `Bay/ShipDetail` | | done (on main) |
| 12 | `out_skyline_glass` | Curtain-wall glass materials for the new towers | `skyx_` | `Bay/SkylineDetail` | | done (on main) |
| 13 | `out_promenade` | Promenade paving, steps and the far-coast houses | `promx_` | `Bay/PromenadeDetail` | | done (on main) |
| 14 | `street_front` | The street out front (split into 15-21 below) | | | | split |
| 15 | `city_grid` | Clear the old city; lay the new streets, sidewalks and crossings | `gridx_` | `City/Grid` | | done (on main) |
| 16 | `city_towers` | Real-scale downtown towers on the core, midrise and landmark blocks | `towx_` | `City/Towers` | 12 | done (on main) |
| 17 | `city_enterable` | Two empty towers people can walk into and occupy later | `entx_` | `City/Enterable` | | done (on main) |
| 18 | `street_storefronts` | The Paseo storefront podium: lit shops, signage, terraces | `shopx_` | `City/Storefronts` | | done (on main) |
| 19 | `street_life` | Paseo promenade: pavers, lights, trees, palms, cafes, stalls | `lifex_` | `City/StreetLife` | | done (on main) |
| 20 | `street_traffic` | Street lamps, street trees and cars re-placed on the new grid | `trafx_` | `City/Traffic` | 15 | done (on main) |
| 21 | `city_growth` | Grade the hills for the outskirts; growth plots | `growx_` | `City/Growth` | Ryan's OK | open (phase 2) |
| 22 | `city_hq_kit` | Our HQ tower as a reusable enterable building, copied to four blocks; one-line swap for a skyscraper | `hqk_` | `City/RealBuildings` | | done (on main) |
| 23 | `city_bldg_types` | More real building types: mid-rise office, retail podium with walk-in shops, residential block | `bldk_` | `City/RealBuildings` | 22 | done (on main) |
| 24 | `city_parking` | Parking garages: multi-storey decks with ramps, entries and parked cars inside (Quinn) | `pkgx_` | `City/Parking` | | open (Quinn) |
| 25 | `city_plazas` | Plazas and pocket parks on the free block corners | `plzx_` | `City/Plazas` | | done (on main) |
| 26 | `city_shops` | Street-level shops and cafes along the grid streets (not the Paseo) | `cafx_` | `City/Shops` | | done (on main) |
| 27 | `city_furniture` | Street furniture and lighting on the grid sidewalks | `furnx_` | `City/Furniture` | | done (on main) |
| 28 | `city_vehicles` | More traffic and parked cars, buses, taxis, vans on every street | `vehx_` | `City/Vehicles` | | script in, waits on the PC run (Alex) |
| 29 | `city_marina` | Waterfront and marina: pontoons, berths, yachts, a harbour walk | `marx_` | `Bay/Marina` | | open |
| 30 | `city_outskirts` | Outskirts residential blocks on the flat growth pads | `resx_` | `City/Outskirts` | | open |
| 31 | `city_signage` | Signage and storefront detail on existing ground floors | `sgnx_` | `City/Signage` | | done (on main) |
| 32 | `city_crossings` | Sidewalk and crosswalk detail: signals, ramps, markings, drains | `xwkx_` | `City/Crossings` | | done (on main) |
| 33 | `city_rooftops` | Rooftop detail on the existing towers | `rtopx_` | `City/Rooftops` | | done (on main) |
| 34 | `out_roads` | Outskirts streets: the grid carried out past the city edge, with kerbs, lamps, trees | `oroadx_` | `City/Outskirts/Roads` | | open |
| 35 | `out_north` | North district: new blocks past the north edge | `onorx_` | `City/Outskirts/North` | | open |
| 36 | `out_south` | South district: new blocks past the south edge | `osoux_` | `City/Outskirts/South` | | open |
| 37 | `out_west` | West district: new blocks past the west edge avenue | `owesx_` | `City/Outskirts/West` | | open |
| 38 | `out_northwest` | Northwest district | `onwx_` | `City/Outskirts/Northwest` | | open |
| 39 | `out_southwest` | Southwest district | `oswx_` | `City/Outskirts/Southwest` | | open |
| 40 | `city_trees` | Trees only, all over town: the basic trees made real, plus trees where it's bare | `treesx_` | `City/Trees` | PC disk cleanup, Fab tree pack | held |
| 41 | `bay_inlet` | A natural inlet joining the bay to the ocean (PC Claude session only: landscape edit) | `inletx_` | `Bay/Inlet` | PC polish done | queued (PC) |
| 42 | `bayx_east_streets` | East pad: hide the old blocky towers, lay a real street grid | `bxes_` | `Bay/East/Streets` | | open |
| 43 | `bayx_east_towers` | East pad: real towers and mid-rises on the new blocks | `bxet_` | `Bay/East/Towers` | 42 | open |
| 44 | `bayx_east_life` | East pad: cars, palms, lamps, lit shops, waterfront walk | `bxel_` | `Bay/East/Life` | 42, 43 | open |
| 45 | `bayx_north_streets` | North pad: hide the old blocky towers, lay a real street grid | `bxns_` | `Bay/North/Streets` | | open |
| 46 | `bayx_north_towers` | North pad: real towers and mid-rises on the new blocks | `bxnt_` | `Bay/North/Towers` | 45 | open |
| 47 | `bayx_north_life` | North pad: cars, palms, lamps, lit shops, waterfront walk | `bxnl_` | `Bay/North/Life` | 45, 46 | open |
| 48 | `bayx_south_streets` | The big empty lot west of the bay: streets tied into the grid and the east pad | `bxss_` | `Bay/South/Streets` | 41 | held |
| 49 | `bayx_south_blocks` | The big empty lot: buildings and a park on the new blocks | `bxsb_` | `Bay/South/Blocks` | 48 | held |
| 50 | `bayx_mid_park` | The bare strip south of the bayfront park: park extension and a plaza | `bxmp_` | `Bay/MidPark` | | open |
| 51 | `coast_houses` | The far-coast villages: toy houses made real | `coastx_` | `Bay/CoastHouses` | | open |
| 52 | `terr_hills` | The brown hills: smooth the jagged low-poly facets (PC Claude session only) | `hillx_` | `Terrain/Hills` | | queued (PC) |
| 53 | `debug_line` | Find and remove the thin magenta line in the air near the tower (PC Claude session only) | | | | queued (PC) |

The reception desk and the CEO office also got a final pass after Bridget's cleanup. Ryan moved it off Kori (Dec 9); Bridget ran it: desk PR #128, CEO office PR #129.

**No local GPU models on the PC while Unreal is running** (Ryan, Dec 9: Derek's local Qwen maxed out the GPU). Derek stays off the swarm; PC jobs go to cloud workers only.

---

## 1. `bay_boats_detail`
Brief: `C:\Projects\wurkit\derek\BOATS-TASK.md` on the PC. Replaces the ten small boats (`bay_boat<n>_*`).

## 2. `f10_reception_desk`
Ryan: "Can we remove the current receptionist desk and replace it with a 3 quarter circle desk/booth with the chair
in the middle. And have it placed in the middle of where the two walkways come together. Then remove the FLY logo
and the black wall/partition it is on. This will leave that little area a waiting area."
Floor 10 (`Floor1` level), floor top z 3.
- **Removes:** `furn_262_counter`, `furn_263_kt.furn.chair.task`, `furn_264_kt.furn.monitor.office`,
  `brand_FLY_0_panel`, `brand_FLY_0_logo`, `fly_lobby_spot`. Destroy them.
- **Where:** the front hall runs along y (x -1060..-725). The main walk comes in from +x (y -685..-190). They meet
  in the square x -1060..-725, y -685..-190; centre the booth on **(-892, -437)**. The reception room west of it
  (x -1475..-1060, y -525..135) is open to the hall and becomes the waiting area (job 8).
- **Booth:** a ring 270 degrees around, opening facing west (toward the waiting area, -x) so the receptionist
  walks in from behind. Outer radius about 105 cm, counter 30 cm deep, so people still pass on both sides.
  Counter height 105 cm with a lower 75 cm desk ledge inside. Build the ring from short straight segments
  (12 or more per quarter) with closed joints.
- **Look:** real and modern. White solid-surface outside face, light grey top, a thin matte black plinth recessed
  4 cm at the floor, a slim brushed-metal or black trim line at the top edge. Optional soft LED strip under the
  top lip (a thin emissive strip, not a light actor).
- Inside: a modern task chair at the centre (use the `kt.furn.chair.task` mesh that `furn_263` used: read its
  mesh before you destroy it), one slim monitor on the ledge, a small keyboard.
- New materials in `/Game/Reception/`.

## 3. `bay_cars_detail`
The cars on the city streets are plain boxes: instanced actors `bay_cars_body_car_b|k|r|s|w|y` (body colours) and
`bay_cars_cabs` (53 cabins), 53 cars total, each about 430 x 180 cm.
- **Removes:** those seven actors. Before destroying them, read each instance transform
  (`c.get_instance_count()`, `c.get_instance_transform(i, True)` on their `InstancedStaticMeshComponent`) and keep
  each car's position, yaw and body material.
- **Build:** at every old spot, a car that reads as a modern sedan/SUV from the office windows: shaped body
  (lower body, tapered nose and tail, a cabin with sloped screens), dark glass all round, four dark wheels with
  light rims, headlights and red tail lights (small emissive pieces), wheels touching the road (street z -3800).
  Keep the old body colour per car. Mix in some SUVs (taller) with `random.Random(11)`.
- Use instancing: one actor per car part per colour, about 20 actors total, not hundreds.

## 4. `lobby_decor`
The ground lobby (see `unreal/Scripts/tower_lobby.py` docstring for what is where). It is already furnished;
this job adds small finishing touches only, without moving or changing any `lobby_*` actor.
- **Removes:** nothing.
- **Build:** a few of: a slim black magazine rack or console by each sofa, low planters with real-looking leafy
  plants along the inside of the curtain wall, a framed abstract print on the wood-lined hall wall, a brass
  umbrella stand by the entrance, a small sign stand. Keep walkways clear (entrance centred on y -135, view runs
  +x). Lobby floor top z -3799 (check `lobby_floor`).
- Under 40 actors. Reuse `/Game/Materials/Lobby/` materials; new ones in `/Game/Materials/Lobby/Decor/`.

## 5. `bay_trees_detail`
Street trees are spheres on sticks: `bay_trees_trunks` (102 trunks), `bay_trees_crowns_leaf` (55 crowns),
`bay_trees_crowns_leaf2` (103 crowns). Palms (`bay_trees_palms`, `bay_shore_palms`) stay.
- **Removes:** those three actors, after reading their instance transforms (trunk base, height, crown size).
- **Build:** at each trunk, a tree that reads as real from the office: a tapering trunk with a few branches, and
  a crown made of several overlapping, slightly irregular clumps (not one ball), two or three greens, a round
  tree grate at the base. Vary size and turn with `random.Random(12)`. Instanced: one actor per part.

## 6. `bay_lamps_detail`
Street lamps are a cylinder and a box: `bay_street_lamp_poles` and `bay_street_lamp_heads` (65 each).
- **Removes:** those two actors, after reading their transforms (pole base and head direction).
- **Build:** a modern street light at each: tapered dark grey pole on a small base plate, a slim curved or angled
  arm, a flat LED head with a softly glowing underside (emissive, no light actors), height as before (about 8 m).
  Instanced: one actor per part.

## 7. `bay_quay_detail`
The quays have plain cylinders: `bay_shore_bollards` (8) and `bay_shore_piles` (32 under the piers).
- **Removes:** those two actors, after reading their transforms.
- **Build:** real cast-iron mooring bollards (mushroom head, dark paint) at the bollard spots; timber or steel
  piles with a dark wet band and a cap at the pile spots; add two steel quay ladders per pier side going down into
  the water (water z -3750, deck top z -3700). Instanced where repeated.

## 8. `f10_waiting_area` (needs 2)
The reception room (x -1475..-1060, y -525..135, floor 10, floor top z 3), once the FLY wall is gone.
- **Removes:** nothing (job 2 removes the wall). Don't move any `furn_*` actor; if one is in the way, list it in
  your reply instead.
- **Build:** a calm waiting area facing the booth: two or three modern lounge chairs or a low sofa, a small round
  coffee table, a tall plant, a floor lamp, a rug that sits 0.6 cm above the floor. White, light grey and black.
  Reuse FurnitureHQ meshes where they fit (`/Game/FurnitureHQ/`); new materials in `/Game/Reception/`.

## Outdoor quality pass (Dec 9)
Ryan: "there's still a lot of work to be done ... details are good in some places and absolute dog shit in other
places. All you gotta do is look around." The bar is photoreal, in his whites, greys, black metal and glass. Each
job: bulk script by a worker, Bridget runs it and sends shots, Fable 5.2 does the final cleanup, then merge.
Ground z -3800, water surface z -3750, boardwalk top z -3700. Everything these jobs replace was built by
`unreal/Scripts/tower_city_bay.py` (read it for labels, materials and the `Batch` instancing helper).

## 9. `out_park`
The bayfront lawn (`bay_lawn`, x -3000..5600, y -12400..-3900, top z -3799, `MI_Bay_Lawn`) reads as flat bright-green
turf with a hard edge, and its trees (now `treex_*` instances from job 5, the ones inside the lawn) look like
cartoon blobs scattered at random.
- **Removes:** may hide `bay_lawn` (set hidden in game and editor) if the new park covers it; may remove the
  `treex_*` instances that stand inside the lawn rect (rebuild the `treex_` instanced actors without them, keeping
  every street tree outside the lawn exactly as it is). List both in the log.
- **Build:** a designed city park: a real grass material (fine blade texture, colour variation, no flat green), a
  stone or concrete border/kerb round each lawn bed, two or three paved paths crossing it (pale stone pavers with
  joints) with a few benches, and trees planted on purpose: allées along the paths and a few groups, realistic
  crowns (many small leaf clusters, trunk and branches, not one blob), all instanced.

## 10. `out_seawall`
Two weak spots at the water: the rock beach (`bay_shore_rocks`, instanced ellipsoids at the west deck's south end)
is smooth grey balls; and where the water meets the far-shore slabs and aprons (`bay_apron_*`, `bay_slab_*`) and
the plaza edges, it meets a flat dark strip with no wall, kerb or railing.
- **Removes:** `bay_shore_rocks`. May hide `bay_apron_*` pieces that the new wall replaces (list them).
- **Build:** riprap: many angular, faceted quarry stones (irregular low-poly chunks, not spheres), packed in a
  sloped band into the water, wet darker below z -3740. A proper seawall along every land/water edge that lacks
  one: a vertical stone or concrete wall face down into the water, a pale stone coping 40 cm wide on top, and a
  black metal railing where people walk. Use the existing `bay_wall_*` walls as the style match.

## 11. `out_ship`
The cargo ship (`bay_ship_hull`, `bay_ship_bridge`, `bay_ship_cont_*`) is boxes; the bridge is a plain white box.
- **Removes:** those actors (read their transforms first; keep position and heading).
- **Build:** a real-looking container ship at the same spot: a shaped hull (raked bow, flared bow, rounded stern,
  dark hull with a red boot-top at the waterline), a stacked accommodation block with window bands, bridge wings
  and a funnel, deck cranes or hatch covers, and container stacks with varied colours and ribbed sides.

## 12. `out_skyline_glass`
The old skyline towers (`bay_b*`) used flat, stretched, repeating window textures and the round ones showed smeared
streaky glass. Those towers are being replaced (job 15), so this job now builds the **material library the new
towers use** (job 16 needs it), and leaves the old towers alone.
- **Removes:** nothing. Changes no actors except its own `skyx_` sample swatches.
- **Build:** facade materials in `/Game/Bay/SkylineDetail/`: three or four curtain-wall variants (blue-grey, silver,
  bronze, dark) with real mullions and transoms at 380 cm floor-to-floor, glass that reflects the sky, per-actor
  variation so the grid doesn't repeat, world-aligned mapping correct on curved and twisted surfaces, lit night
  windows (random per-floor pattern), plus a stone/metal spandrel variant. A row of `skyx_` swatch towers at
  x -60000, y 30000..40000 to review them, and a short README section in the script docstring on how job 16 applies
  each material.
## 13. `out_promenade`
The waterfront promenade (west and north banks of `Bay/Shore`) has flat, noisy paving and plain block steps, and the
far coast shows white box houses on the hills (`bay_coast_coast_house_*`).
- **Removes:** may hide the coast house actors if the replacement reads better hidden in the haze.
- **Build:** stone paving over the promenade with visible joints and a border band, real stair treads with a nosing
  on the steps down from the deck, and either small houses with pitched roofs and windows or nothing, whichever
  reads better from the shore at 1 km.

## 14. `street_front` (needs Ryan's street photos)
Ryan: "Let's get some bots to make that street out front look fucking real and amazing ... I want this kind of
fidelity and vibe and excitement downtown." His photos land at `references/street/` in blacksite-comms. They show an
upscale downtown promenade at dusk: warm-lit multi-storey storefronts, signage and neon (invented names only),
patterned pavers, bollards and slim light poles, trees in string lights, palms, café seating, market stalls, parked
luxury cars, wet-street reflections. Bridget splits it into jobs once the photos are in.

## The new city (Dec 9): jobs 15-21
Ryan: "This whole city is going to be like dubai ... just way better! Think the coolest downtown areas in the world."
He wants a city that grows: a dense downtown now, some empty buildings people move into, and open land on the
outskirts for users to build on later. The old city's buildings are far too small, so it is rebuilt at real
downtown scale. **Every city job imports `unreal/Scripts/city_plan.py`** for the blocks, streets, zones and
heights; don't invent your own grid. Ground-level look: Ryan's street photos in blacksite-comms
`references/street/` (an upscale downtown promenade at dusk). Invented brand names and logos only, never real
ones. The photos never go into this repo.

Job 12 now makes the curtain-wall material library the new towers use (the old towers are going away).

## 15. `city_grid`
- **Removes:** every actor in `Bay/City` (the old towers), and the old road grid that served them (find its labels in
  `tower_city_bay.py`'s roads stage). Also the old front street from `tower_exterior.py`: `ext_street`, `ext_kerb`,
  `ext_kerb_far`, `ext_sidewalk_far`, `ext_dash*`, `ext_zebra*`. Log every label removed.
- **Build:** every street in `city_plan.py` (Paseo carriageway with its median, AVENUES, CROSS_STREETS): asphalt
  (wet, with real lane markings), 15 cm granite kerbs, 5 m sidewalks of pale pavers, zebra crossings at every
  junction, simple drains. Measure the landscape height at each block's corners and centre with line traces;
  write `unreal/Scripts/city_grid_terrain.json` listing blocks whose terrain is above z -3700 (`needs_grading`).
  Under every block, a 1 cm lot pad so the hills' grass doesn't show through flat blocks.

## 16. `city_towers` (needs 12)
Real-scale towers on the `core`, `midrise` and `landmark` blocks and behind the Paseo podium (`paseo` blocks, set
back 25 m from x -7330). Footprints 30-60 m, heights from `HEIGHTS`, one or two towers per block plus a podium.
Variety like the world's best skylines: setbacks, chamfered and rounded corners, twisted or tapering forms, a
few with sky gardens and crowns; the landmark is a 600 m supertall with a spire, lit at night. Curtain walls
from job 12's materials, lit windows at night, rooftop plant and lights. Generated meshes and instancing; keep
the actor count low. Skip blocks listed as `needs_grading`.

## 17. `city_enterable`
On blocks `B-N1` and `B-S1`: an empty office tower each, built to walk into: a double-height glass lobby with
doors on the street, an elevator core with lifts, stairs, and open, empty floor plates (every 380 cm) with
lighting, a curtain wall, and nothing inside. Heights from `HEIGHTS["enterable"]`. Mark them as available:
a discreet lit "AVAILABLE" plaque at the door. The level's office tower (`tower_build.py`) is the style match.

## 18. `street_storefronts`
On the Paseo face of the `paseo` blocks (x -7330, the whole run y -34500..22500 less the cross streets): a 3-4
storey podium of shopfronts in the spirit of Ryan's photos: art-deco and modern frontages in cream stone and
bronze, tall glass with warm glowing interiors, invented illuminated signs and a little neon, canopies, a
corner tower or two, rooftop terraces with wood pergolas and hanging rattan lanterns, upper-floor balconies.
Every frontage is different. The towers behind are job 16; leave a 25 m setback free.

## 19. `street_life`
The Paseo promenade (`PASEO_WALK`) and median: patterned pavers, bollards, slim modern light poles with a warm
glow, palms and canopy trees wrapped in string lights, string lights overhead between poles, cafe tables and
chairs with umbrellas, a few market stalls with awnings, planters, benches. Busy and festive, like the photos.

## 20. `street_traffic` (needs 15)
The old lamps (job 6, `lampx_`), street trees (job 5, `treex_`) and cars (job 3, `carx_`) stood on the old road
grid. Rebuild those instanced actors along the new streets with the same part builders (lamps every 25 m on both
sidewalks, street trees between them, cars driving in lanes and parked along the kerbs, luxury models on the
Paseo with invented badges). Keep the ones outside the city grid (shore, park) where they are.

## 21. `city_growth` (phase 2, needs Ryan's OK)
Grading the hills west and south so the city can grow outward, and growth plots with road stubs. This reshapes
the landscape and the coast Ryan sees from his office, so it waits for his go-ahead.

## 22. `city_hq_kit` (review)
Ryan (Dec 10): "I feel like we need to copy our building in a few places, but change the exterior look slightly, and
alert the numbers of floors. That way we can have office spaces all over. And i can replace a sky scrapper quickly with
our real building and more tenants. I also think we need some other real building options."
- **Build:** `unreal/Scripts/building_kit.py` (importable kit, no side effects on import) and
  `unreal/Scripts/city_hq_kit.py` (the job). The kit is our HQ's look (proportions, black grid, bronze fins, marble
  pilasters, deep canopy with a lettered fascia, parapet) on top of city_enterable's walk-in system (open doorway,
  lifts, stair to the roof, slabs with collision and core holes, double-skin glass, AVAILABLE plaque), with variable
  floors (8..40) and four looks: `hq`, `silver` (setback terrace), `bronze` (chamfered, lit crown), `dark` (glass
  lantern). Four towers on core blocks B-N2 (14 floors), B-S2 (22), C-S1 (30), C-N2 (38), entrances facing the street
  toward the HQ / Paseo. Ground top is traced per block (lot plinths), `needs_grading` blocks are skipped, and a quick
  check is logged (doorway clear, slabs have core holes, stair reaches the roof, fits in block).
- **Swap a skyscraper:** `city_plan.REAL_BUILDINGS = {block: {"kind": "hq", "variant", "floors", "name"}}`; add one line,
  re-run `city_towers.py` (skips listed blocks) and `city_hq_kit.py`. Remove the line and re-run both to undo.
- **Removes:** only `hqk_*`. Doesn't touch `entx_` (B-N1, B-S1) or the HQ.

## 23. `city_bldg_types` (needs 22)
Ryan: "I also think we need some other real building options." Using `building_kit.py` from job 22 (import it, call its
pieces with your own footprint: `Tower`, `Tier`, `core_layout`, `Part`, `begin`), build a few more kinds of enterable
building and add them as kinds in `city_plan.REAL_BUILDINGS` (same one-line swap, `city_towers.py` already skips them):
a mid-rise office (6-12 floors), a retail podium with walk-in shops on the ground floor (lit, empty, to let), and a
residential block (balconies, smaller floor plates). Same walk-in standard as job 22 (real open doorway, lift and stair
core, slabs with collision, lit, AVAILABLE / TO LET plaque), invented names only. Label prefix `bldk_`, folder
`City/RealBuildings`, new assets in `/Game/City/RealBuildings` (names `M_BK_*`). Don't edit `building_kit.py` itself; if
it needs a change, ask Bridget.
- **Built (review):** `Scripts/city_bldg_types.py` (job script) + `Scripts/building_types.py` (module on top of the untouched
  `building_kit.py`: `Midrise`, `Retail`, `Residential`, materials `M_RBT_*`). Kinds `midrise` (looks terracotta,
  limestone; 6..12 floors), `retail` (limestone, brick; floors 3..4, 16 shops + entrance hall + 5 upper units),
  `residential` (linen, oak; 10..20 floors, balconies on every apartment). `REAL_BUILDINGS`: B-S3 midrise "KILN COURT" 9,
  C-S3 residential "THE HALCYON" 16, C-S2 retail "SAFFRON ARCADE" 3. Run `py "Scripts/city_bldg_types.py"`.

---

# City build-out (Dec 11): jobs 24-33

**Which models (Ryan, Dec 11):** "Use all my army outside of Claude, Grok, Muse and ChatGPT. We need to use those fuckers more
and stop burning my tokens." **Update (Ryan, Dec 12): "We need to use MuseSpark."** Muse Spark is allowed again (Alex and
Katrina run on it); Claude, Grok and ChatGPT/Codex are still out. Workers on jobs 24-40 use **no Claude (Haiku included), Grok, Muse (Muse CLI, Muse Spark) or
ChatGPT/Codex models**. Use Luna, Gemini, OpenCode with a non-Muse model (Inkling 2 Mini, DeepSeek and the like), Hermes,
Zed or Cursor on a non-Claude model, and local models on the Mac (none on the PC while Unreal is open). Bridget only
reviews and merges.

Ryan (Dec 11): "It doesn't replace the good stuff we recently did, right? I want it to start building out empty areas.
Also... there are no parking structures in this city!" and "There is a fuck ton that we could do. We have the army of
bots to throw at it. Why don't we get em to work?"

Read the **City build-out rules** at the end of `RULES.md` first. In short: additions only, every spot checked clear with
`Scripts/city_clear.py`, one shared checkout, scripts only, only the PC Claude session runs them. Each job below has its
own places to build so no two jobs want the same spot. **Removes: nothing** for every job.

The look for all of them: a modern Dubai-style downtown. Whites, light and mid greys, glass, brushed and dark metal, dark
greys and blacks. **No browns** (no wood, terracotta, tan or bronze-brown on anything new). Real-looking, real proportions,
nothing cartoonish. Street references: `references/street/` in blacksite-comms (PR #30). Invented names only, no real brands.

## 24. `city_parking` (Quinn)
Ryan: "there are no parking structures in this city!" Five or six multi-storey garages, 5-8 decks (about 3 m floor to
floor), open sides with slim spandrel panels or perforated metal screens, a lit ramp entry and exit with barrier arms and a
"P" sign on the street, a stair and lift tower at a corner, deck lighting, and some parked cars inside (reuse the car part
builders from `bay_cars_detail.py`). **Where:** the free back half of the `core` and `midrise` blocks (the half away from
the street the block's tower faces), and one on each `growth` block's back third. One garage per block at most. Measure each
spot with `city_clear.Clearance`; if the whole footprint isn't clear, shrink it in 10 m steps down to 30 x 40 m, then skip.

## 25. `city_plazas`
Plazas and pocket parks: stone paving a step above the sidewalk, planters with real trees and low shrubs, a water feature or
two (shallow reflecting pool, jets), seating walls, light bollards, a sculpture in steel or stone on the bigger ones.
**Where:** the front corners of every block where the corner is clear (a 20-35 m square at the street corner, inside the
block line), and the AXIS boulevard's central median west of the Paseo. Not on growth blocks (job 30).

## 26. `city_shops`
Single-storey glass retail pavilions and cafes, 8-20 m long, lit warm inside, with awnings and outdoor seating behind a
planter line. **Where:** the mid-stretch of each block's street faces (not the corners: job 25), set back to the block line,
on every grid street except the Paseo (jobs 18-19 own the Paseo). Leave every building entrance clear (keep 6 m either side
of a doorway).

## 27. `city_furniture`
Benches, litter bins, bike racks with bikes, bus shelters with glass and a lit ad panel (invented ads), bollards, planters,
newspaper boxes, a few kiosks. **Where:** the 5 m sidewalks of the grid streets and the AXIS (`city_plan.SIDEWALK`), in the
gaps between the lamps and trees `trafx_` already placed; keep a 2 m walking lane clear along the building side. Not on the
Paseo promenade (job 19) and not on corners (job 32 owns the crossing corners).

## 28. `city_vehicles`
More cars driving in lanes and parked along the kerbs, plus city buses at the shelters job 27 makes (place stops every
~250 m on the avenues and match them later if 27 isn't in yet), taxis, delivery vans, a few motorbikes. Reuse the car part
builders (`bay_cars_detail.py`) and add new bodies only where needed, in the same look (whites, silvers, greys, blacks).
**Where:** carriageways of the grid streets, cross streets and avenues only, never on sidewalks, crossings or the Paseo;
leave intersections clear. Gaps only: check each car against `trafx_` / `carx_` with the clear check.

## 29. `city_marina`
A marina in the bay: floating pontoons with cleats and power pedestals, finger piers, a fuel dock, a harbourmaster kiosk in
white and glass, a harbour walk with railings, and moored yachts (reuse the boat builders in `bay_boats_detail.py`).
**Where:** on the water along the bay shore, clear of the existing boats (`boatd_`), the ship (`shipx_`), the quay
(`quayx_`), the seawall (`wallx_`) and the promenade (`promx_`). This is the only job allowed over the water
(`Clearance(..., allow_water=True)`); keep 60 m clear of the tower's waterside and never in Ryan's view straight out from his
office windows (the east face of the tower, y -1400..1400): put the marina north-east or south-east of it.

## 30. `city_outskirts`
Residential blocks for the outskirts: 4-8 storey apartment buildings in white render and glass with balconies, a row or two
of modern townhouses, internal courtyards with trees, a small corner shop. Exteriors only (not enterable). **Where:** the
flat `growth` blocks (`D-N2`, `D-S2`, and `D-S3` only if it isn't `needs_grading` in `city_grid_terrain.json`), the front
two thirds (job 24 may take the back third). Keep the growth sign where it stands and 10 m clear around it.

## 31. `city_signage`
Storefront and street-level signage on what's already built: blade signs, lit lettering over shop doors, awnings, window
displays just inside the glass, address numbers, building name plaques, wayfinding totems. **Where:** attached to the ground
floor fronts of the existing city buildings (towers, midrise, hq_kit and bldg_types buildings, storefront podium), never
over a doorway or window an entrance needs, never above 8 m, and only fixed in front of a face (offset at least 0.5 cm, never
cut into it). Nothing on Ryan's tower.

## 32. `city_crossings`
Detail on what `city_grid` laid: kerb ramps with tactile paving at every crossing, traffic signals and pedestrian signals on
poles at every grid intersection, stop lines, lane arrows, street name signs (invented names) at the corners, storm drains
and manholes where missing. **Where:** the intersections and the 10 m of street and corner sidewalk around each one. Road
markings float 0.5 cm above the asphalt; check there is no existing marking there first.

## 33. `city_rooftops`
Rooftop detail on the existing towers: rooftop plant (HVAC units, ducts, cooling towers behind louvred screens), water tanks,
antennas and masts, window-cleaning cranes, aviation warning lights on the tallest, a helipad on one or two, a rooftop terrace
with planters on a few. **Where:** the roofs of the generated towers and the hq_kit / bldg_types / enterable buildings, found
with `Clearance.ground()` from above. Keep 4 m clear around any roof stair or hatch. **Not on Ryan's tower.**

---

# Growing the city outward (Dec 11): jobs 34-39

Ryan (Dec 11): "Get all those agents working on shit in the city. I want to blast the fuck out of it to make it grow.
Don't tear anything down. Just add new shit where needed. Outskirts of the city to expand the city."

Same rules as jobs 24-33 (the City build-out rules in `RULES.md`): additions only, every spot checked with
`Scripts/city_clear.py`, scripts only, one shared checkout, no big files. Workers on these follow the model rule above (no Claude, Grok,
Muse or ChatGPT; local models only on the Mac while Unreal is open on the PC). **Removes: nothing.**

The plan is `unreal/Scripts/outskirts_plan.py`: the downtown grid carried outward at the same pitch (90 m blocks,
30 m streets), so every new street lines up with an existing one. Each district job owns its own blocks
(`outskirts_plan.DISTRICTS`) and job 34 owns every new street, so nobody overlaps.

**The land out there is not graded.** Don't change the landscape (that's job 21, which still waits on Ryan). Trace the
ground with `Clearance.ground()`: streets follow it (up to `SLOPE_ROAD`), and every building sits on a stone plinth that
starts at the lowest ground under its footprint, so nothing floats or sinks. Skip a lot where the ground under it varies by
more than `SLOPE_BUILD` (6 m), and skip any point with no ground at all. Log every skip.

Look: the same modern downtown, a step quieter as it goes out. Whites, greys, glass, metal, dark greys and blacks, no
browns, real proportions, invented names.

## 34. `out_roads`
Every street in `NEW_AVENUES` and `NEW_CROSS_STREETS` (plus `PASEO_NORTH` where it's dry land and clear): asphalt
following the ground, kerbs, 5 m sidewalks, lane markings, zebra crossings at the junctions, lamps every 25 m and street
trees between them (reuse the part builders from `street_traffic.py` / `city_grid.py`, new prefix). Where a new street
meets an existing one, butt the asphalt edge to edge at the existing height (no overlap, no step). Stop a street where it
gets steeper than `SLOPE_ROAD` or runs into something; log where.

## 35-39. District jobs: `out_north`, `out_south`, `out_west`, `out_northwest`, `out_southwest`
Each fills its own blocks (`outskirts_plan.district_blocks("<district>")`) with a mix close to `outskirts_plan.MIX`:
- **Mid-rise:** 6-14 storey office and apartment buildings, glass and white or grey panel facades, lit lobbies, rooftop
  plant, one to three per block. Exteriors only.
- **Housing:** 4-8 storey apartment blocks round a courtyard with trees, or rows of modern townhouses with small
  front gardens.
- **Shops:** a low retail strip or a small market hall with lit glass fronts, a cafe, a grocery, parking in front.
- **Park:** at least one per district: lawns, paths, trees, a playground, benches, a pond or fountain.
- **Parking:** at least one 4-6 deck garage per district (same look as job 24, own prefix).
Keep buildings `EDGE_KEEP` (15 m) inside the block line so sidewalks and job 34's lamps stay clear. Pick each block's use
with `outskirts_plan.seed(block)`, so a re-run gives the same district. Leave a block empty (logged) rather than force a
building onto steep or blocked ground.

---

## 40. `city_trees` (held: waits on the PC disk cleanup and the tree pack)
Ryan (Dec 11): "Have one go around town hyperfocused on trees. Get the stupid basic looking ones cleaned up to look like
real trees."

One worker, trees only, the whole map (downtown, Paseo, bayfront park, promenade, outskirts once they're in).
- **Find the old trees.** List every instanced actor whose label is a tree part (trunk, branch, crown, canopy, foliage,
  leaf, palm, frond), whatever its prefix: today that's `treex_*`, the street trees in `trafx_*`, the Paseo trees and
  palms in `lifex_*`, the park trees in `parkx_*`, `bay_trees_palms` and `bay_shore_palms`. Grates, planters and pots are
  not trees: leave them. Log the full list first.
- **Replace them in place.** Read each trunk instance's spot, height and turn, build a real tree there, then hide the old
  tree actors (component visibility off, hidden in game). **This is the one job that may replace existing objects, and only
  trees: hide them, never delete them**, so the old trees come back if your actors are removed. If another job re-runs and
  respawns its basic trees, running this job again cleans them up again.
- **Real trees.** First search the project for real tree meshes already in it (the Asset Registry under `/Game`, Megascans
  or Fab plants, any static mesh named like a species) and use them if they exist. Otherwise build them: tapering trunks with
  root flares and bark-coloured grey trunks (no orange-brown), branching that splits two or three times, and crowns of many
  small leaf clusters with gaps, not balls. Mix species for the setting: date and royal palms on the Paseo and the bayfront,
  plane trees, oaks and olives on the streets, a few tall columnar trees by the towers, and a varied mix in the parks. Vary
  height (6-14 m), lean, turn and green. Instanced, one actor per part per species.
- **Where it's bare.** Add street trees every ~10 m along sidewalks that have none (between lamps, clear of doors,
  crossings and furniture) and groups of trees in parks and plazas that look empty. Check every new spot with
  `city_clear.py` like any other job.
- **Use the free Fab Megascans tree pack** (Eli, Dec 11: real-looking trees, not trees built from shapes). It is installed
  once, by the PC Claude session, into its own project copy, after the PC's disk cleanup has made room; nobody else downloads
  it. Until it's in, this job stays held. Then: use only meshes under that pack's `/Game/Fab/Megascans/3D/` folders, and
  build nothing from shapes except tree grates.

---

## 41. `bay_inlet` (PC Claude session only, after its current polish)
Ryan (Dec 11, with an overhead shot): "Can we have the ocen on the right connect with a inlet to the lake we have in the
middle?"

**Not a worker job.** It reshapes the landscape, so the PC Claude session does it in the editor itself; no worker writes it.

What Ryan's shot shows (top-down, the editor's axis gizmo at the tower plaza: +x pointing down the picture, +y to the left):
the bay sits on the +x side of the tower, the downtown grid on the -x side, a ring of hills round the whole basin, and the
ocean beyond the hills on the -y side (the right of his picture), running from the -x/-y corner down the -y edge. Between
the bay and the hills on the -y side is a wide, empty, flat light-grey pad. **Check the ocean's real position and water
height in the level first** (its water actor or plane), because this reading comes from a screenshot.

- **Route:** from the bay's -y shore, across the empty pad and through the lowest gap in the hills, to the ocean. Stay at
  x > -3330 (on the bay side of the Paseo), so the channel never touches the downtown grid or the outskirts land
  (`outskirts_plan.OUTER` ends at x -7330). A gentle, natural curve, not a straight cut.
- **Shape:** about 60-120 m wide, wider where it meets the bay and the ocean, banks that slope like a real tidal inlet,
  with rock at the narrow parts and sand or shingle where it's wide. Lower the landscape along the route (landscape spline
  or sculpt on an edit layer, so it can be undone); never touch any other part of the landscape.
- **Water:** the same water material and height as the bay. If the ocean sits at a different height from the bay, stop and
  tell Bridget before going on (one of them would have to move, and that's Ryan's view from the office).
- **Shoreline:** match `out_seawall`'s riprap and seawall where the inlet meets the built bay edge, natural banks elsewhere.
- **Bridges:** a modern bridge (white or grey concrete, slim deck, glass or steel railings, lit) wherever a road or path
  crosses the channel; it must clear a mid-size yacht.
- **Additions only, apart from the landscape:** don't move, hide or remove any actor. If the best route runs into something
  built (a park, promenade, a building), route round it or stop and say so. Log what was lowered (area, depth) in
  `unreal/Scripts/bay_inlet.txt`, and push any script you used as `unreal/Scripts/bay_inlet.py`.

---

# Outside cleanup (Dec 12): jobs 42-53

Ryan (Dec 12): "If you got a whole bunch of bots, a fucking swarm of bots working on the outside stuff to continue to clean
that shit up." And, of the old district across the bay: "We've got the good-looking city and then we've got the bullshit
shitty part of the city. Which looks fake as fuck and doesn't have any roads in it."

Bridget walked the outside on Dec 12 (aerial, top-down and street shots). The downtown grid, the Paseo, the bayfront park
and the promenade are the bar: real streets with lanes and cars, sidewalks, palms, lit shop fronts, real-scale towers.
What falls short:

- **The two old pads in the bay** (`tower_city_bay.py`, labels `bay_b1000`-`bay_b1040`): white boxes with cartoon square
  windows, plain glass cylinders with domed tops, stepped grey-blue towers, packed on a grey seawall slab with no roads,
  sidewalks, cars or street life. East pad: `bay_slab_e`, x 24000..40000, y -10000..12000 (`bay_b1000`-`bay_b1022`).
  North pad: `bay_slab_n`, x -4000..9000, y 24000..40000 (`bay_b1023`-`bay_b1040`). Slab top z -3740.
- **Empty white lots:** `bay_ground_south` (x 6500..30000, y -40000..-9000), the big flat lot west of the bay with a thin
  green edge; and the bare part of `bay_ground_mid` south of the bayfront park (x -3290..6500, y -40000..-12400). The bare
  ground on both sides of the downtown grid (y > 25500 and y < -37500) is already jobs 35 and 36.
- **The brown hills** round the basin are low-poly with jagged dark facets.
- **A thin magenta line** hangs in the air near the tower in Ryan's aerial shot.
- **The far-coast villages** (`promx_house_*`, `bay_coast_coast_house_*`) read as toy houses from the tower and the air.

Same rules as jobs 24-40 (the City build-out rules in `RULES.md`, the model rule above): every spot checked with
`Scripts/city_clear.py`, scripts only, one shared checkout, no big files, the look of the good side (whites, greys, glass,
brushed and dark metal, no browns, real proportions, invented names). Downtown streets are 30 m wide (`city_plan.py`); copy
their layout and their part builders (`city_grid.py`, `street_traffic.py`, `street_life.py`, `city_hq_kit.py`,
`city_bldg_types.py`, `bay_cars_detail.py`) under your own prefix.

**Props come from the asset kit once it lands** (Ryan, Dec 12: build desks, chairs, planters and the like as assets in
Blender or Sculpta, not as geometry made in Unreal). Until the kit is in, reuse the existing project meshes and builders
for cars, palms, lamps and benches; when a kit asset exists for a prop, use it instead. Your script builds only what
belongs to the level: roads, kerbs, paving, buildings, terrain.

**Hiding, not deleting.** Jobs 42 and 45 are the only ones here that touch existing actors, and only the old pad towers
listed: hide them (every component's visibility off, actor hidden in game), never delete them, so they come back if the
new pad is removed. `city_clear.Clearance` skips hidden actors, so the ground is free for jobs 43-44 and 46-47 after that.

## 42. `bayx_east_streets` (needs nothing)
Hide `bay_b1000`-`bay_b1022` (log each label; stop with an error if none are found on the first run). Then lay a street
grid on the east pad: blocks about 60-90 m, streets 20-30 m with asphalt, lane markings, kerbs, 5 m sidewalks, zebra
crossings at every junction, street lamps every 25 m, and a waterfront road or promenade round the pad's edge. Tie one
avenue into `bay_ground_south` where the pad meets it (x 24000..30000, y about -10000), butting the asphalt edge to edge at
the same height. Write the block rectangles you made to `unreal/Scripts/bayx_east_blocks.json` (x0, x1, y0, y1, ground z)
so jobs 43 and 44 build to them.

## 43. `bayx_east_towers` (needs 42)
On the blocks in `bayx_east_blocks.json`: a waterfront downtown that matches the good side. A mix of glass towers
(30-60 storeys, curtain walls with mullions and spandrels, set-backs, rooftop plant), 8-15 storey mid-rise offices and
residences, and podiums with lit, glass ground-floor shops and lobbies. One or two landmark towers. Real floor-to-floor
heights (3.6-4 m office, 3.1 m residential). Exteriors only. Keep 3 m inside each block line.

## 44. `bayx_east_life` (needs 42, 43)
On the east pad's streets and sidewalks: parked and moving cars in the lanes, palms and street trees in grates between the
lamps, benches, bins, bus stops, cafe seating outside the lit shops, string lights along the waterfront walk, railings at
the water edge. Never on crossings or junctions; keep a 2 m walking lane clear.

## 45. `bayx_north_streets` (needs nothing)
As job 42, on the north pad: hide `bay_b1023`-`bay_b1040` (including the 315 m spike, `bay_b1032`), lay the grid, tie an
avenue into the downtown ground at the pad's west edge (x about -4000), and write `unreal/Scripts/bayx_north_blocks.json`.

## 46. `bayx_north_towers` (needs 45)
As job 43, on `bayx_north_blocks.json`.

## 47. `bayx_north_life` (needs 45, 46)
As job 44, on the north pad.

## 48. `bayx_south_streets` (held: needs 41)
The big empty lot west of the bay (`bay_ground_south`). Job 41's inlet runs across it, so this waits until the channel is
in. Then: a street grid on the dry land either side of the channel, carried on from the downtown grid's streets and tied
into job 42's avenue, with a bridge (job 41's look) wherever a street crosses the channel. Write
`unreal/Scripts/bayx_south_blocks.json`.

## 49. `bayx_south_blocks` (held: needs 48)
On `bayx_south_blocks.json`: mostly 6-14 storey mid-rise and residential with lit ground floors, one block as a park
(lawns, paths, trees, a fountain or reflecting pool, benches), and street life as in job 44.

## 50. `bayx_mid_park` (needs nothing)
The bare strip south of the bayfront park (`bay_ground_mid` south of `bay_lawn`: x -3290..6500, y -40000..-12400): carry
the bayfront park on (same grass, paths, tree mix and benches as `parkx_`), with a paved plaza and a water feature where it
meets the promenade. Stay out of x > 6500 (job 48's lot) and of the inlet's route once job 41 has set it.

## 51. `coast_houses` (needs nothing)
The far-coast villages across the water (`promx_house_*`, `promx_garage_*`, `promx_basement_*`, `bay_coast_coast_house_*`):
build real houses in their place (white render and glass, flat or low roofs, terraces, pools, garden walls, real window
sizes and storey heights), then hide the old ones (the second exception to "additions only", same rule as 42: hide, never
delete). They're seen from 300 m and more, so spend the detail on silhouette and windows, not on small parts.

## 52. `terr_hills` (PC Claude session only)
The brown hills round the basin (`terrx_*` from `out_terrain.py`) show jagged dark facets from the tower and the air. Make
them read as real hills: a finer mesh or smoothed normals, a rock-and-scrub material with variation instead of flat brown,
and scattered scrub. Don't change the hills' outline as seen from Ryan's office.

## 53. `debug_line` (PC Claude session only)
Find what draws the thin magenta line hanging in the air near the tower in Ryan's Dec 12 aerial shot (a debug draw, a
spline, a stray thin mesh or a cable), and remove or hide it. Log what it was.
