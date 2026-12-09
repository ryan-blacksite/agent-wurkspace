# Office swarm: the job list

Ryan (Dec 9): go on the office swarm. Read `RULES.md` first. Take the first `open` job whose "needs" are done.
Claim it with a `swarm/<job-id>` branch (see `RULES.md`). PC and Mac workers share this list; the claim branch
is what stops two workers taking the same job, so always claim before you start.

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
