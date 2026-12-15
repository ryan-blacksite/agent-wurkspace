# District 2 build plan (inland, north of the old town)

Ryan, Dec 14: "a new district for the city, right outside the current town ... new land next to it ... I'm envisioning this
part of the city to be in the middle of the island somewhere ... the part of town that's already built is where this part
will start, but not near the ocean." Dense 20-30 floor towers, an upscale business district about 30 years out. Built by
GPT Astra 6.3 from this plan. Do not change or carve up anything that is already built.

Layout data lives in `unreal/Scripts/dist2_layout.py` (run it to rewrite `DISTRICT2_LAYOUT.json`). Placeholders are made by
`unreal/Scripts/dist2_setup.py`; every placeholder is a grey box named `DIST2_*` that Astra replaces with the real piece.
Units are cm, +x east, +y north, z up. G = -3800 is the old town's street level. Storey 380 cm.

## The look (the reference image is not in the repo, so this is its description)
Dusk luxury street about 30 years from now: Chicago bones, Dubai polish, Tokyo lights. Limestone-and-glass tower bases
with gold trim, 20-30 floor towers packed close on both sides of the street. Living ground floors: a boutique, the pub
"The Finch", the cafe "Morrow". A basement jazz club, "Velvet", reached by wide lit stairs with a gold-railed glass
balustrade. Glass skybridges between towers. An elevated tram on curved concrete pillars that turns at intersections.
Parking only underground, with P signs at the ramps. The main street keeps going into the distance.

## The land (a survey of the real level, 6 m cells; nothing here is built)
North of the old town the ground climbs about 10% to a flat plateau 150-180 m above street level (z about 11200..14000).
The site is on that plateau, far from the ocean, starting at the town's north edge and connected by a gentle road.
New land only: build a fill pad on top of the ground (additive; do not edit the terrain mesh).
- Pad `DIST2_Pad`: x -160000..-112000, y 124000..160000 (480 x 360 m). Top z 13600 (174 m above G). Fill slab bottom z 8200.
  Clad the visible fill walls (up to about 25 m on the east side) with limestone retaining walls and plantings.
- The terrain under the pad runs 148-173 m above G, so the fill is only on the south and east edges.

## Streets (30 m wide, 120 m pitch, lot 90 m)
| Piece | Bounds (cm) |
|---|---|
| DIST2_Street_Ave_1 | x -149500..-146500, y 124000..160000 |
| DIST2_Street_Ave_2 | x -137500..-134500, y 124000..160000 |
| DIST2_Street_Ave_3 | x -125500..-122500, y 124000..160000 |
| DIST2_Street_Main | x -160000..-112000, y 134500..137500 |
| DIST2_Street_Cross | x -160000..-112000, y 146500..149500 |
| DIST2_Street_Main_Ext | x -190000..-160000, y 134500..137500 |

`DIST2_Street_Main` is the main street; its extension runs 300 m west into the distance, lined with lamps, towers fading out.

## Lots (12 towers, 20-30 floors at 3.8 m = 76-114 m)
Rows run south to north, columns west to east. Lot numbers go row by row.
| Lot | Cell | x (cm) | y (cm) | Floors | Height | Roof z |
|---|---|---|---|---|---|---|
| DIST2_Lot_01 | r0 c0 | -158500..-149500 | 125500..134500 | 24 | 91.2 m | 22720 |
| DIST2_Lot_02 | r0 c1 | -146500..-137500 | 125500..134500 | 28 | 106.4 m | 24240 |
| DIST2_Lot_03 | r0 c2 | -134500..-125500 | 125500..134500 | 22 | 83.6 m | 21960 |
| DIST2_Lot_04 | r0 c3 | -122500..-113500 | 125500..134500 | 30 | 114.0 m | 25000 |
| DIST2_Lot_05 | r1 c0 | -158500..-149500 | 137500..146500 | 26 | 98.8 m | 23480 |
| DIST2_Lot_06 | r1 c1 | -146500..-137500 | 137500..146500 | 20 | 76.0 m | 21200 |
| DIST2_Lot_07 | r1 c2 | -134500..-125500 | 137500..146500 | 29 | 110.2 m | 24620 |
| DIST2_Lot_08 | r1 c3 | -122500..-113500 | 137500..146500 | 25 | 95.0 m | 23100 |
| DIST2_Lot_09 | r2 c0 | -158500..-149500 | 149500..158500 | 27 | 102.6 m | 23860 |
| DIST2_Lot_10 | r2 c1 | -146500..-137500 | 149500..158500 | 21 | 79.8 m | 21580 |
| DIST2_Lot_11 | r2 c2 | -134500..-125500 | 149500..158500 | 23 | 87.4 m | 22340 |
| DIST2_Lot_12 | r2 c3 | -122500..-113500 | 149500..158500 | 30 | 114.0 m | 25000 |

Each tower: limestone-and-glass base with gold trim (storeys 1-3), a real shaft with window grid, roof plant. Ground floors
open onto the street: boutique, pub "The Finch" (lot 02), cafe "Morrow" (lot 05), lobbies. Keep the sidewalk 15 m deep.

## Tram (elevated, deck 10 m above the street, 6 m wide)
Waypoints (x, y, z): west terminus, east along Main, a 90 degree curve of radius 40 m at Ave_2, then north to the pad edge.
Pillars every 25 m on the street axis, curved concrete, flared where the deck turns. A stop with stairs and a lift at
Ave_2/Main. Names `DIST2_TramPath_00..`, pillars `DIST2_TramPillar_xx`, stop `DIST2_TramStop_01`.
1. (-159000, 136000, 14600)
2. (-140000, 136000, 14600)
3. (-139220, 136077, 14600)
4. (-138469, 136304, 14600)
5. (-137778, 136674, 14600)
6. (-137172, 137172, 14600)
7. (-136674, 137778, 14600)
8. (-136304, 138469, 14600)
9. (-136077, 139220, 14600)
10. (-136000, 140000, 14600)
11. (-136000, 159000, 14600)

## Skybridges (glass, 6 m wide, 30 m span; levels L1 = floor 8-10, Mid = floor 12, L2 = floor 14-16)
Each bridge has a real door on both towers on its floor, opening into a real corridor or lobby. Door names are given. No
bridge ends in midair; check every end touches a door frame.
| Bridge | Between | Floor | Height | Entrances |
|---|---|---|---|---|
| DIST2_Skybridge_L1_01 | DIST2_Lot_01 <-> DIST2_Lot_02 | F8 | z 16640 | DIST2_Lot_01_SkyDoor_F8_E ; DIST2_Lot_02_SkyDoor_F8_W |
| DIST2_Skybridge_L2_02 | DIST2_Lot_01 <-> DIST2_Lot_02 | F16 | z 19680 | DIST2_Lot_01_SkyDoor_F16_E ; DIST2_Lot_02_SkyDoor_F16_W |
| DIST2_Skybridge_Mid_03 | DIST2_Lot_02 <-> DIST2_Lot_03 | F12 | z 18160 | DIST2_Lot_02_SkyDoor_F12_E ; DIST2_Lot_03_SkyDoor_F12_W |
| DIST2_Skybridge_L1_04 | DIST2_Lot_03 <-> DIST2_Lot_04 | F8 | z 16640 | DIST2_Lot_03_SkyDoor_F8_E ; DIST2_Lot_04_SkyDoor_F8_W |
| DIST2_Skybridge_L2_05 | DIST2_Lot_03 <-> DIST2_Lot_04 | F16 | z 19680 | DIST2_Lot_03_SkyDoor_F16_E ; DIST2_Lot_04_SkyDoor_F16_W |
| DIST2_Skybridge_L1_06 | DIST2_Lot_05 <-> DIST2_Lot_06 | F8 | z 16640 | DIST2_Lot_05_SkyDoor_F8_E ; DIST2_Lot_06_SkyDoor_F8_W |
| DIST2_Skybridge_L2_07 | DIST2_Lot_05 <-> DIST2_Lot_06 | F16 | z 19680 | DIST2_Lot_05_SkyDoor_F16_E ; DIST2_Lot_06_SkyDoor_F16_W |
| DIST2_Skybridge_Mid_08 | DIST2_Lot_07 <-> DIST2_Lot_08 | F12 | z 18160 | DIST2_Lot_07_SkyDoor_F12_E ; DIST2_Lot_08_SkyDoor_F12_W |
| DIST2_Skybridge_L1_09 | DIST2_Lot_09 <-> DIST2_Lot_10 | F8 | z 16640 | DIST2_Lot_09_SkyDoor_F8_E ; DIST2_Lot_10_SkyDoor_F8_W |
| DIST2_Skybridge_L2_10 | DIST2_Lot_09 <-> DIST2_Lot_10 | F16 | z 19680 | DIST2_Lot_09_SkyDoor_F16_E ; DIST2_Lot_10_SkyDoor_F16_W |
| DIST2_Skybridge_Mid_11 | DIST2_Lot_10 <-> DIST2_Lot_11 | F12 | z 18160 | DIST2_Lot_10_SkyDoor_F12_E ; DIST2_Lot_11_SkyDoor_F12_W |
| DIST2_Skybridge_L1_12 | DIST2_Lot_02 <-> DIST2_Lot_06 | F10 | z 17400 | DIST2_Lot_02_SkyDoor_F10_N ; DIST2_Lot_06_SkyDoor_F10_S |
| DIST2_Skybridge_L2_13 | DIST2_Lot_03 <-> DIST2_Lot_07 | F14 | z 18920 | DIST2_Lot_03_SkyDoor_F14_N ; DIST2_Lot_07_SkyDoor_F14_S |
| DIST2_Skybridge_L1_14 | DIST2_Lot_06 <-> DIST2_Lot_10 | F10 | z 17400 | DIST2_Lot_06_SkyDoor_F10_N ; DIST2_Lot_10_SkyDoor_F10_S |
| DIST2_Skybridge_L2_15 | DIST2_Lot_07 <-> DIST2_Lot_11 | F14 | z 18920 | DIST2_Lot_07_SkyDoor_F14_N ; DIST2_Lot_11_SkyDoor_F14_S |

## Basement club stairs ("Velvet", 6 m below street)
8 m wide, slope 1:2, lit treads, gold-railed glass balustrade, street door at the top and a club door at the foot.
| Stair | Under | Footprint | Levels |
|---|---|---|---|
| DIST2_ClubStair_01 | under DIST2_Lot_06 | x -142400..-141600, y 137500..138700 | top z 13600, foot z 13000 |
| DIST2_ClubStair_02 | under DIST2_Lot_07 | x -130400..-129600, y 137500..138700 | top z 13600, foot z 13000 |

## Underground parking (P1-P3, 4 m storeys, 12 m below street, under the whole pad)
No surface lots. Ramps are two lanes, 12% slope, with P signs, offset 7 m from the street axis.
| Ramp | Street lane | Run | Depth |
|---|---|---|---|
| DIST2_ParkingRamp_01 | x -147300 | y 124500 heading north, 40 m long | down to z 12400 |
| DIST2_ParkingRamp_02 | x -123300 | y 124500 heading north, 40 m long | down to z 12400 |
| DIST2_ParkingRamp_03 | x -135300 | y 159500 heading south, 40 m long | down to z 12400 |
Each level is a real slab with ramps to the next level, lifts to every tower lobby, and lights. `DIST2_Parking_P1..P3`.

## Connector from the old town (grade 7.7%, never over 10%)
Starts on the north edge of the built town at the road end nearest (-93000, 111000) (find the real end with `city_clear.py`;
tie into it without touching it), climbs along the hillside, and enters the pad at its east gate on `DIST2_Street_Cross`.
Make the road deck a 2-lane street with sidewalk and rail, on an embankment or retaining wall to the ground.
1. (-93000, 111000) z 9300  (0 m along)
2. (-105000, 111000) z 10221  (120 m along)
3. (-105000, 148000) z 13062  (490 m along)
4. (-112000, 148000) z 13600  (560 m along)
Pieces `DIST2_Connector_00..`.

## Where Astra writes
- Map: the Floor 1 city level (the same one `run_batch.ps1` applies to). Content folder `unreal/Content/City/District2/`.
- Outliner folder `District2/...` (Land, Streets, Lots, Tram, Skybridges, Club, Parking, Connector). Every actor label
  starts with `DIST2_`. Run `dist2_setup.py` first, then replace the placeholders step by step (they can stay as the
  structure behind the real pieces, but no grey boxes may remain visible at the end).
- Scripts: `unreal/Scripts/dist2_a_*.py`, one per piece group (land and pad, streets and signs, towers 1-6, towers 7-12,
  tram, skybridges, club, parking, connector, lights and life). Run each through `unreal/Tools/run_batch.ps1 -ScriptList
  dist2_setup,dist2_a_land,...` so the apply gate and level guard run; commit and push when it passes.

## Rules
1. New land only. Delete, rename, move or edit nothing that was there before (the old town, tower, office, terrain).
   Only touch actors whose label starts with `DIST2_`. Follow `unreal/Jobs/RULES.md` (no saving or shell in scripts).
2. No fake facades: every tower is a full volume with real floors behind the glass and a real roof, not a painted card.
3. Nothing ends in midair: every skybridge, stair, ramp, tram stop and balcony joins a real door, floor or support.
4. Every skybridge end and every stair has a real entrance on both sides, as named above.
5. No surface parking; parking only underground via the ramps.
6. The pad, streets and connector must sit on or in the ground with no gaps and no flicker (no two surfaces at one height).
7. Cars drive on the right (+y is right of +x); signs face the street; no real brands.
8. After each batch: the level guard passes, and a screenshot from the east gate looking west down Main and one from the
   top of the connector check there are no floating or missing pieces.
