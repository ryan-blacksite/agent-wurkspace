# Office swarm: the job list

Ryan (Dec 9): go on the office swarm. Read `RULES.md` first. Take the first `open` job whose "needs" are done.
Claim it with a `swarm/<job-id>` branch (see `RULES.md`). PC and Mac workers share this list; the claim branch
is what stops two workers taking the same job, so always claim before you start.

Build it and hand it in. No self-review write-up, no review passes (Ryan, Dec 14).

## Two rules, then build (Ryan, Dec 14: "build the motherfucker out")

Ryan: "we don't need very much in terms of guardrails for the city. We just want to build the motherfucker out. We can
do a last pass later." And: "Let's just build some stuff and then have those free agents do all of the work."

1. **Never delete or rename a file.** Not a script, not an asset, not a map.
2. **Never change or destroy anything that isn't yours.** Spawn and change only actors whose label starts with your
   job's prefix, make your own materials rather than editing shared ones, and keep out of the tower and the office
   (`/Game/Tower`, `/Game/Lobby`, `/Game/Reception`, `/Game/Floors89`, `/Game/FurnitureHQ`, `/Game/Furniture/`,
   `/Game/Branding`, `/Game/Interact`, `/Game/Maps`, `/Game/Minimap`). No save, delete or shell calls in a script.
3. **Leave the three empty downtown lots empty.** The grass lots beside the round plaza and the promenade, where three
   towers used to stand, are kept for real towers Ryan will build later (Dec 14). Build nothing on them.

**Dec 17, Ryan: nothing in the city is for looks only.** "Nothing in this town can be for looks only." Everything a
visitor would expect to use has to work: rides ride, pools swim, doors open, lifts go, courses play. Build every new
piece to the "Everything works" contract (rows 1162-1196) so the city's plugins can run it, and the `use_` rows bring
what's already built up to the same bar, hot-air balloons first.

That's the whole gate. Push your script to your `swarm/<job>` branch and it goes straight onto main: no PR, no review,
no second pass. Run `python -m py_compile` on it before you push; that's all the checking needed.

**Who builds: free models first.** Luna, OpenCode Go free models, SubQ, Quinn on the local Qwen, Gemini, DeepSeek,
Hermes, Zed, Cursor and the like take the jobs. Paid models (Claude, Codex/ChatGPT, Muse, Grok) take only an
occasional job when no free worker is open. Pass, review, cross-check, critic, verify and grading jobs are dropped.
The `final_<district>` rows are held: no final passes until the city is about 95% built (Ryan, Dec 14).

**Ryan: no final passes on the city until he says.** Dec 14: "get 95% of the bulk work done. And then once we're close
to having the full city built out using the free models. We'll then go in with Fable and GPT Astra. And do some final
passes." Until then the free models do all the building, and no city job goes to a final pass.

**Dec 13, Ryan: the city is a utopia, a virtual world to hang out in.** His words: "We need to remember this needs to
be utopia. Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and enjoy the ambiance of
that place while talking to others. This is a virtual world!" Then: "That doesn't mean change a lot ... just add that
stuff in everywhere." So every city job **adds** places where people gather and talk (clubs, bars, pubs, lounges,
rooftop terraces with views, beach clubs, pools, cafes, plazas with seating) on top of what is built. Never tear out,
move or swap a built building for this. The hangout layer is jobs 265-289 (see "Hangout layer" below). Open jobs that
build new lots (Ring 3 191, 192, 198 and the cleanup jobs that fill empty blocks) give a good share of their new lots
to hangout places too.

**Dec 13, Ryan: apartments have to be awesome.** His words: "Apartments can't be normal apartments... they have to be
fucking awesome to explore and have absurd amenities like lagunas/wave pools with beaches and water parks (that the user
can actually go on). all the ridiculous amenities of the top societies in the world. And everything beautiful! LFG"
Same add-only rule: keep every built apartment, townhome and mansion and add the amenities round and on top of them
(jobs 290-299, "Apartment amenities" below). Slides people can actually ride are the PC's ride system, job 290.

**Dec 13, Ryan: parking has to be wise, not random.** His words: "One thing I am noticing is random parking structures
way away from anything that would need it. No parking downtown though. Parking has to be wise, not random... Oh, don't
worry, up on the hill 3 miles away is a parking structure." So parking goes only where people go (downtown, the River
Walk, the Strip and arena, the conference centre, the shopping streets, the stadium, the Neon District, the resort),
sized to it and mostly hidden: underground entrances, garages wrapped with shopfronts, rooftop lounges or gardens on
top, valet drop-offs at hotels and clubs. No standalone garage in a district with nothing to serve, out in the hills
or on empty land. A district script's `parking` use becomes a hangout plaza unless the district is a hub. Jobs 300-317.

**Dec 13, Ryan: beaches.** "Get some nice beaches with all kinds of nice beach side pools with bars in the pools and
seating area's and gazebos and cabanas and that nice shit on the beaches." Several beach clubs along the coast, not
one: jobs 318-323.

**Dec 13, Ryan: mansions on the ship channel.** "On the mountains that the ships enter the city through, have some
houses along the side that are like 4 story tall mansions like you see along the river at Parker Damn. The bougie
ones!" Job 324.

**Dec 13: a different AI checks every script (from a solo UE dev's workflow Ryan shared).** A script written by one model
family is reviewed by a worker from a **different** family before it merges. The writer never checks its own hand-in for
this. Families: Claude (Haiku, Sonnet, Opus, Fable), OpenAI (Luna, Codex, Astra), Meta (Muse Spark, Muse Ember), DeepSeek,
Google (Gemini), Qwen (local Qwen4), SubQ (Savant), Inkling. How it works, in `RULES.md` under "Cross-check": the hand-in
names its model; any free worker of another family takes the oldest open swarm PR with no cross-check yet and posts one
review comment starting `Cross-check (<model>):` with P1 (breaks the run, touches another job's pieces, deletes what
isn't its own) and P2 items. Bridget merges once a cross-check from another family is on the PR and its P1s are fixed.
Codex counts as an OpenAI cross-check when it has usage left. This adds to the self-review passes; it doesn't replace them.

**Dec 13: eyes on every batch.** After the PC places a batch, it takes the same fixed camera shots per district (job 325),
and a cheap vision model grades each shot against the photoreal bar and the utopia rule (job 326). Any shot under the
pass mark becomes a cleanup job in this list automatically, with the shot named in the row. Still no final passes.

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
| 24 | `city_parking` | Parking garages: multi-storey decks with ramps, entries and parked cars inside (Quinn) | `pkgx_` | `City/Parking` | | done (PR #265) |
| 25 | `city_plazas` | Plazas and pocket parks on the free block corners | `plzx_` | `City/Plazas` | | done (on main) |
| 26 | `city_shops` | Street-level shops and cafes along the grid streets (not the Paseo) | `cafx_` | `City/Shops` | | done (on main) |
| 27 | `city_furniture` | Street furniture and lighting on the grid sidewalks | `furnx_` | `City/Furniture` | | done (on main) |
| 28 | `city_vehicles` | More traffic and parked cars, buses, taxis, vans on every street | `vehx_` | `City/Vehicles` | | script in, waits on the PC run (Alex) |
| 29 | `city_marina` | The Marina: pontoons, berths, yachts, a harbour walk (district theme, see 54-67) | `marx_` | `Bay/Marina` | | done (PR #251) |
| 30 | `city_outskirts` | Outskirts residential blocks on the flat growth pads | `resx_` | `City/Outskirts` | | claimed (cloud Bridget's workers, Dec 12 night) |
| 31 | `city_signage` | Signage and storefront detail on existing ground floors | `sgnx_` | `City/Signage` | | done (on main; detail fix job 127) |
| 32 | `city_crossings` | Sidewalk and crosswalk detail: signals, ramps, markings, drains | `xwkx_` | `City/Crossings` | | done (PR #266) |
| 33 | `city_rooftops` | Rooftop detail on the existing towers | `rtopx_` | `City/Rooftops` | | done (PR #263) |
| 34 | `out_roads` | Outskirts streets: the grid carried out past the city edge, with kerbs, lamps, trees | `oroadx_` | `City/Outskirts/Roads` | | done (PR #217/#232) |
| 35 | `out_north` | Uptown: lux towers, lounges, cigar and jazz, fine pubs (north district) | `onorx_` | `City/Outskirts/North` | | done (on main) |
| 36 | `out_south` | The Strip: fountain hotels, marquees, clubs on the boulevard (south district) | `osoux_` | `City/Outskirts/South` | | done (PR #230; fixed in #297, follow-up fix job 132) |
| 37 | `out_west` | The Arts District: galleries, showrooms, market hall, classrooms (west district) | `owesx_` | `City/Outskirts/West` | | done (PR #231) |
| 38 | `out_northwest` | Northwest: mid-rise apartments over ground-floor shops, a small park (the Neon District moved across the bay) | `onwx_` | `City/Outskirts/Northwest` | | done (PR #246) |
| 39 | `out_southwest` | The neighborhoods: townhomes and resort apartments (southwest district) | `oswx_` | `City/Outskirts/Southwest` | | done (PR #247) |
| 40 | `city_trees` | Trees only, all over town: the basic trees made real, plus trees where it's bare | `treesx_` | `City/Trees` | PC disk cleanup, Fab tree pack | held |
| 41 | `bay_inlet` | A natural inlet joining the bay to the ocean, east of the River Walk (PC Claude session only: landscape edit) | `inletx_` | `Bay/Inlet` | PC polish done | queued (PC) |
| 42 | `bayx_east_streets` | East pad: hide the old blocky towers, lay a real street grid | `bxes_` | `Bay/East/Streets` | | claimed (cloud Bridget's workers, Dec 12 night) |
| 43 | `bayx_east_towers` | The Neon District (east pad across the bay): sculpted neon-edged towers, apartments on both banks, clubs, pool club hotel | `bxet_` | `Bay/East/Towers` | 42, 71 | done (PR #264) |
| 44 | `bayx_east_life` | The Neon District: invented holographic signs, sports cars, lit palms, people, boats | `bxel_` | `Bay/East/Life` | 43, 69, 70, 71 | script on main; seam fixes in PR #268 |
| 45 | `bayx_north_streets` | The Marina pad: hide the old blocky towers, lay a real street grid | `bxns_` | `Bay/North/Streets` | | done (PR #227/#239) |
| 46 | `bayx_north_towers` | The Marina pad: waterfront condo towers and mid-rises | `bxnt_` | `Bay/North/Towers` | 45 | claimed (cloud Bridget's workers, Dec 12 night) |
| 47 | `bayx_north_life` | The Marina pad: cars, palms, lamps, lit shops, yacht berths on the waterfront walk | `bxnl_` | `Bay/North/Life` | 45, 46 | claimed (cloud Bridget's workers, Dec 12 night, after 46) |
| 48 | `bayx_south_streets` | The big empty lot, east of the River Walk: streets tied into the east pad | `bxss_` | `Bay/South/Streets` | 41 | held |
| 49 | `bayx_south_blocks` | The big empty lot, east of the River Walk: buildings and a park | `bxsb_` | `Bay/South/Blocks` | 48 | held |
| 50 | `bayx_mid_park` | The bare strip south of the bayfront park (now the River Walk's ground) | `bxmp_` | `Bay/MidPark` | | replaced by 54-59: stop, do not build on the River Walk ground (x -3290..20000, y -40000..-12400) |
| 51 | `coast_houses` | The far-coast villages: toy houses made real | `coastx_` | `Bay/CoastHouses` | | done (PR #244) |
| 52 | `terr_hills` | The brown hills: smooth the jagged low-poly facets (PC Claude session only) | `hillx_` | `Terrain/Hills` | | queued (PC) |
| 53 | `debug_line` | Find and remove the thin magenta line in the air near the tower (PC Claude session only) | | | | queued (PC) |
| 54 | `rw_river` | River Walk: the inlet, the 20 ft falls and the river loop (PC Claude session only: landscape edit) | `rwr_` | `City/RiverWalk/River` | | queued (PC): now just the dig and ground planes; water and falls moved to 201 |
| 55 | `rw_banks` | River Walk: walls, river-level walkways, stairs down, footbridges, the falls overlook | `rwb_` | `City/RiverWalk/Banks` | 54 | review (PR #235) |
| 56 | `rw_lounges` | River Walk: lounges, pubs, coffee shops and shops in the outer bank, patios on the water | `rwl_` | `City/RiverWalk/Lounges` | 54 | on main (seam fix PR #286); runs in its wave |
| 57 | `rw_island` | River Walk: the island, its ring of shops at river level and its plaza and landmark above | `rwi_` | `City/RiverWalk/Island` | 54 | done (PR #238) |
| 58 | `rw_life` | River Walk: patio seating, string lights, planters, river boats, light on the water | `rwx_` | `City/RiverWalk/Life` | 55, 56, 57 | on main; runs in its wave |
| 59 | `rw_streets` | River Walk: the street level round it, railings to look down, tie-ins to the Paseo and bay drive | `rws_` | `City/RiverWalk/Streets` | 54 | on main (seam fix PR #284); runs in its wave |
| 201 | `rw_water_falls` | River Walk FIRST: the water and the 20 ft falls as a script (inlet sheet, lower river, plunge pool, glassy lip, falling sheet, mist, foam, granite faces) | `rwf_` | `City/RiverWalk/Falls` | | done |
| 202 | `pass_rw_lounges` | River Walk: photoreal pass on rw_lounges.py (job 56): lounges, pubs, coffee shops and shops | `rwl_` | `City/RiverWalk/Lounges` | | done |
| 203 | `pass_rw_life` | River Walk: photoreal pass on rw_life.py (job 58): patios, string lights, boats, light on the water | `rwx_` | `City/RiverWalk/Life` | | done (#437) |
| 204 | `pass_rw_island` | River Walk: photoreal pass on rw_island.py (job 57): island shops, plaza, fountain, The Halo | `rwi_` | `City/RiverWalk/Island` | | done |
| 205 | `pass_rw_streets` | River Walk: photoreal pass on rw_streets.py (job 59): the promenade along the top, railings, lamps, signs | `rws_` | `City/RiverWalk/Streets` | | done (#438) |
| 206 | `pass_rw_banks` | River Walk: photoreal pass on rw_banks.py (job 55): walls, walkways, stairs, bridges, the overlook | `rwb_` | `City/RiverWalk/Banks` | | done |
| 207 | `fix_r3_market` | Fix on r3_market.py (base: main): see Fix jobs | `mktx_` | `City/Ring3/Market` |  | done (#436, moved over r3_market.py) |
| 208 | `fix_r3_music` | Fix on r3_music.py (base: main): see Fix jobs | `musx_` | `City/Ring3/Music` |  | done |
| 209 | `cl_dt_south_grass` | Cleanup: Downtown south edge street: grass fills the road under cars and a bus (PC Claude session only: landscape) | `cl209x_` | `City/Cleanup/Downtown` | | queued (PC) |
| 210 | `cl_dt_ds_grass` | Cleanup: Downtown: streets round D-S2/D-S3 under grass; D-S3 on grass (PC Claude session only: landscape) | `cl210x_` | `City/Cleanup/Downtown` | | queued (PC) |
| 211 | `cl_dt_dn_dirt` | Cleanup: Downtown: streets round D-N1/D-N2 under dirt (PC Claude session only: landscape) | `cl211x_` | `City/Cleanup/Downtown` | | queued (PC) |
| 212 | `cl_dt_dn2_boxes` | Cleanup: Downtown D-N2: about 30 plain grey placeholder boxes to replace or remove | `cl212x_` | `City/Cleanup/Downtown` | | done |
| 213 | `cl_dt_axis_end` | Cleanup: Downtown: carry the Axis boulevard to the west edge road, no cars off the road | `cl213x_` | `City/Cleanup/Downtown` | | done |
| 214 | `cl_dt_dead_ends` | Cleanup: Downtown: two streets end at a bare hill; finish each with a junction or turning place | `cl214x_` | `City/Cleanup/Downtown` | | done |
| 215 | `cl_dt_debug_text` | Cleanup: City-wide: hide the floating debug label text (XWXX_TEXT_...) and stop the script that makes it | `cl215x_` | `City/Cleanup/Labels` | | done |
| 216 | `cl_dt_boxy_cars` | Cleanup: City-wide: photoreal cars (rounded bodies, glass, wheels, paint); no box trucks | `cl216x_` | `City/Cleanup/Cars` | | done |
| 217 | `cl_dt_ball_bushes` | Cleanup: Downtown: replace smooth ball bushes and pill hedges with leafy planting | `cl217x_` | `City/Cleanup/Planting` | | done |
| 218 | `cl_dt_lane_posts` | Cleanup: Downtown avenue A: move the two dark posts out of the traffic lanes | `cl218x_` | `City/Cleanup/Downtown` | | done |
| 219 | `cl_dt_bare_plazas` | Cleanup: Downtown: dress the bare plazas on B-S2, B-S3 and A-N3 | `cl219x_` | `City/Cleanup/Plazas` | | done |
| 220 | `cl_dt_flat_windows` | Cleanup: Downtown A-N3 tower and D-S3: real glass windows with varied rooms | `cl220x_` | `City/Cleanup/Windows` | | done |
| 221 | `cl_dt_pale_roads` | Cleanup: Downtown: dark worn asphalt, no pale blotches at junctions | `cl221x_` | `City/Cleanup/Roads` | | done |
| 222 | `cl_dt_big_bricks` | Cleanup: Downtown A-N1 corner wall: bricks at real size | `cl222x_` | `City/Cleanup/Downtown` | | done |
| 223 | `cl_bay_float_houses` | Cleanup: Bay: houses and a cul-de-sac float over water; put them on land or a pier | `cl223x_` | `City/Cleanup/Bay` | | done |
| 224 | `cl_bay_grey_boxes` | Cleanup: Bay houses: grey boxes become real garages or sheds | `cl224x_` | `City/Cleanup/Bay` | | done |
| 225 | `cl_bay_dirt_houses` | Cleanup: Houses east of the Neon pad: gardens, and roads that join a street | `cl225x_` | `City/Cleanup/Bay` | | done |
| 226 | `cl_np_dirt_shore` | Cleanup: North pad: seawall, rocks or beach where bare dirt meets the water | `cl226x_` | `City/Cleanup/NorthPad` | | done |
| 227 | `cl_np_empty_shops` | Cleanup: North pad shops: lit fittings, stock and readable signs | `cl227x_` | `City/Cleanup/NorthPad` | | done |
| 228 | `cl_ep_dirt_hill` | Cleanup: Neon pad: a finished back edge, retaining wall and planting on the hill behind | `cl228x_` | `City/Cleanup/EastPad` | | done |
| 229 | `cl_ep_flat_towers` | Cleanup: Neon pad towers: glass, frames, balconies, no white walls with black squares | `cl229x_` | `City/Cleanup/EastPad` | | done |
| 230 | `cl_ep_sw_street` | Cleanup: Neon pad: south-west street joins a road or ends in a turning place | `cl230x_` | `City/Cleanup/EastPad` | | done |
| 231 | `cl_bay_drive` | Cleanup: Bay Drive: asphalt, kerbs and lane lines under the cars | `cl231x_` | `City/Cleanup/Bayfront` | | done |
| 232 | `cl_rw_edge` | Cleanup: River Walk: clean kerbed paving edge, no grass on the ring walk | `cl232x_` | `City/Cleanup/RiverWalk` | | done |
| 233 | `cl_rw_blank_paving` | Cleanup: River Walk: fill the blank paving east of the ring | `cl233x_` | `City/Cleanup/RiverWalk` | | done |
| 234 | `cl_park_tree_spacing_r` | Cleanup: Bayfront park: space the trees so crowns stand clear | `cl234x_` | `City/Cleanup/Bayfront` |  | done |
| 235 | `cl_palms` | Cleanup: Harbor palms: full fronds and rough bark | `cl235x_` | `City/Cleanup/Planting` | | done |
| 236 | `cl_bay_water` | Cleanup: Bay water: smooth waves and reflections, no repeating streaks | `cl236x_` | `City/Cleanup/Water` | | done |
| 237 | `cl_up_streets` | Cleanup: Uptown: streets between all blocks | `cl237x_` | `City/Cleanup/Uptown` | | held: re-check after the grade (#376) and the PC re-runs |
| 238 | `cl_up_paving` | Cleanup: Uptown B-N5/C-N5: whole flat paving, buildings clear of dirt | `cl238x_` | `City/Cleanup/Uptown` | | held: re-check after the grade (#376) and the PC re-runs |
| 239 | `cl_up_empty_blocks` | Cleanup: Uptown B-N5/C-N5: fill the empty block centres | `cl239x_` | `City/Cleanup/Uptown` | | done |
| 240 | `cl_up_houses` | Cleanup: Uptown houses: gardens, real garages, roads that join a street | `cl240x_` | `City/Cleanup/Uptown` | | done |
| 241 | `cl_strip_missing` | Cleanup: The Strip: boulevard and buildings along its full length | `cl241x_` | `City/Cleanup/Strip` | | held: re-check after the grade (#376) and the PC re-runs |
| 242 | `cl_strip_grass_cars` | Cleanup: The Strip: asphalt under the parked cars and buses | `cl242x_` | `City/Cleanup/Strip` | | held: re-check after the grade (#376) and the PC re-runs |
| 243 | `cl_strip_black_palms` | Cleanup: The Strip: palms show green fronds and lit trunks | `cl243x_` | `City/Cleanup/Planting` | | done |
| 244 | `cl_arts_empty` | Cleanup: Arts District: streets, filled blocks, F-N1 on level paving | `cl244x_` | `City/Cleanup/Arts` | | held: re-check after the grade (#376) and the PC re-runs |
| 245 | `cl_arts_seam` | Cleanup: Arts District: blend the straight brown/green ground seam (PC Claude session only: landscape) | `cl245x_` | `City/Cleanup/Arts` | | queued (PC) |
| 246 | `cl_nw_empty` | Cleanup: Northwest: streets, filled blocks, F-N4 on level paving | `cl246x_` | `City/Cleanup/Northwest` | | held: re-check after the grade (#376) and the PC re-runs |
| 247 | `cl_nw_stray_trees` | Cleanup: Northwest: remove or give a street to the stray tree and post line | `cl247x_` | `City/Cleanup/Northwest` | | done |
| 248 | `cl_sw_blocks` | Cleanup: Southwest: whole paving, streets, built empty blocks | `cl248x_` | `City/Cleanup/Southwest` | | held: re-check after the grade (#376) and the PC re-runs |
| 249 | `cl_ot_empty` | Cleanup: Old Town: build the blocks on graded land | `cl249x_` | `City/Cleanup/OldTown` | | held: re-check after the grade (#376) and the PC re-runs |
| 250 | `cl_well_empty` | Cleanup: Wellness: build the blocks on graded land | `cl250x_` | `City/Cleanup/Wellness` | | held: re-check after the grade (#376) and the PC re-runs |
| 251 | `cl_hill_empty` | Cleanup: Hillside: build the blocks on graded land | `cl251x_` | `City/Cleanup/Hillside` | | held: re-check after the grade (#376) and the PC re-runs |
| 252 | `cl_sports_boxes` | Cleanup: Sports Quarter F-S8/G-S8: real sports buildings instead of seven cubes | `cl252x_` | `City/Cleanup/Sports` | | done |
| 253 | `cl_gardens_paths` | Cleanup: Garden District H-S1/H-S2: level ground, whole paths | `cl253x_` | `City/Cleanup/Gardens` | | held: re-check after the grade (#376) and the PC re-runs |
| 254 | `cl_gardens_white_box` | Cleanup: Garden District H-S4: windows, doors and detail on the white box | `cl254x_` | `City/Cleanup/Gardens` | | done |
| 255 | `cl_techpark_lots` | Cleanup: Tech Park: office and lab buildings on whole paving | `cl255x_` | `City/Cleanup/TechPark` | | done |
| 256 | `cl_blue_void` | Cleanup: Outskirts: land or sea to the horizon, ground under every block (PC Claude session only: landscape) | `cl256x_` | `City/Cleanup/Land` | | queued (PC) |
| 257 | `cl_land_gap` | Cleanup: Outskirts: join the two land pieces at x -100000, y -3000 (PC Claude session only: landscape) | `cl257x_` | `City/Cleanup/Land` | | queued (PC) |
| 258 | `cl_hill_triangles` | Cleanup: Hills: smooth slopes, no giant flat faces (PC Claude session only: landscape) | `cl258x_` | `City/Cleanup/Land` | | queued (PC) |
| 259 | `cl_hill_dirt` | Cleanup: Brown hills: grass, scrub, trees and rock (PC Claude session only: landscape) | `cl259x_` | `City/Cleanup/Land` | | queued (PC) |
| 260 | `cl_hill_yellow` | Cleanup: Southern hills: grass, plants and rocks (PC Claude session only: landscape) | `cl260x_` | `City/Cleanup/Land` | | queued (PC) |
| 261 | `cl_boulders_r` | Cleanup: Hills: textured boulders set into the ground | `cl261x_` | `City/Cleanup/Land` |  | done |
| 262 | `cl_garden_flank` | Cleanup: Hilltop gardens flank: planted slope or retaining wall, no bare stripes | `cl262x_` | `City/Cleanup/Land` | | done |
| 263 | `fix_r3_cinema` | Fix on r3_cinema.py (base: main): see Fix jobs | `cinx_` | `City/Ring3/Cinema` |  | done |
| 264 | `fix_r3_estates` | Fix on r3_estates.py (base: main): see Fix jobs | `estx_` | `City/Ring3/Estates` |  | done |
| 265 | `hang_rooftops` | Hangout layer (add-only): Downtown rooftop bars: Athens-style view terraces, lounges, pool decks and cocktail bars on the downtown tower and real-building roofs | `hrtx_` | `City/Hangout/Downtown` | 33 (PC order) | done |
| 266 | `hang_business` | Hangout layer (add-only): Business District street life: cafe patios, wine bars, lounge terraces with fire pits, seating clusters in the plazas | `hbzx_` | `City/Hangout/Business` | 219 (PC order) | done |
| 267 | `hang_riverwalk` | Hangout layer (add-only): River Walk: waterside bars and lounges on the walkways, a floating deck bar, an island plaza lounge, bank-top terraces | `hrwx_` | `City/Hangout/RiverWalk` | 56, 57, 58 (PC order) | done |
| 268 | `hang_strip` | Hangout layer (add-only): The Strip nightlife (Vegas): club entries with rope lines, neon bar fronts, rooftop pool clubs on the hotels, lounge patios | `hstx_` | `City/Hangout/Strip` | 36, 241 (PC order) | done |
| 269 | `hang_neon` | Hangout layer (add-only): Neon District: rooftop lounges, canal-side bars, club terraces round the globe | `hnex_` | `City/Hangout/Neon` | 43, 71 (PC order) | done |
| 270 | `hang_marina` | Hangout layer (add-only): Marina and harbour walk: yacht club lounge, waterfront seafood patios, dock bars, a sunset deck | `hmrx_` | `City/Hangout/Marina` | 29, 47 (PC order) | done |
| 271 | `hang_beach_club` | Hangout layer (add-only): Bay beach club (Miami/Hawaii): a sand beach on open shore with cabanas, daybeds, umbrellas, a beach bar, fire pits, palms | `hbcx_` | `City/Hangout/BeachClub` | 10, 13 (PC order) | done |
| 272 | `hang_uptown` | Hangout layer (add-only): Uptown luxury street (Rodeo Drive): palm-lined boutique patios, a champagne bar, awning cafes, valet stands with lux cars | `hupx_` | `City/Hangout/Uptown` | 35, 237, 239 (PC order) | done |
| 273 | `hang_arts` | Hangout layer (add-only): Arts District: gallery wine bars, courtyard cafes, a rooftop sculpture terrace bar | `hartx_` | `City/Hangout/Arts` | 37, 244 (PC order) | done |
| 274 | `hang_northwest` | Hangout layer (add-only): Northwest: neighbourhood pubs, rooftop lounges on the apartments, a beer garden | `hnwx_` | `City/Hangout/Northwest` | 38, 246 (PC order) | done |
| 275 | `hang_neighborhoods` | Hangout layer (add-only): Neighborhoods: corner cafes, pubs, a pool club at the resort apartments | `hnbx_` | `City/Hangout/Neighborhoods` | 39, 248 (PC order) | done |
| 276 | `hang_oldtown` | Hangout layer (add-only): Old Town: rooftop tavernas with views (Athens), wine bars and cafe tables on the square | `hotx_` | `City/Hangout/OldTown` | 113, 249 (PC order) | done |
| 277 | `hang_sports_r` | Hangout layer (add-only): Sports Quarter: sports bar patios, a rooftop watch lounge with big screens, a beer garden by the stadium | `hspx_` | `City/Hangout/Sports` | 114, 252 (PC order | done |
| 278 | `hang_gardens` | Hangout layer (add-only): Garden District: garden restaurant terraces, a conservatory tea lounge, a cocktail garden | `hgdx_` | `City/Hangout/Gardens` | 115, 253 (PC order) | done |
| 279 | `hang_techpark` | Hangout layer (add-only): Tech Park: rooftop bars on the glass campus, food hall terraces, outdoor work-and-talk lounges | `htpx_` | `City/Hangout/TechPark` | 116, 255 (PC order) | done |
| 280 | `hang_hillside` | Hangout layer (add-only): Hillside: lookout lounges, vineyard terrace bars, an infinity pool club with the view | `hhlx_` | `City/Hangout/Hillside` | 117, 251 (PC order) | done |
| 281 | `hang_wellness` | Hangout layer (add-only): Wellness Quarter: juice bars, a thermal pool lounge, rooftop tea terraces, a spa cafe garden | `hwlx_` | `City/Hangout/Wellness` | 118, 250 (PC order) | done |
| 282 | `hang_lakeside` | Hangout layer (add-only): Lakeside: lake deck bars, a floating lounge, the boathouse club terrace | `hlkx_` | `City/Hangout/Lakeside` | 191 (PC order) | done |
| 283 | `hang_campus` | Hangout layer (add-only): The Campus: student bars, a rooftop cafe on the library, quad-side seating | `hcpx_` | `City/Hangout/Campus` | 192 (PC order) | done |
| 284 | `hang_estates` | Hangout layer (add-only): The Estates: country club terrace bar, an estate park pavilion lounge, poolside cabanas (never inside a mansion lot) | `hesx_` | `City/Hangout/Estates` | 193 (PC order) | done |
| 285 | `hang_fashion` | Hangout layer (add-only): Fashion Row: champagne bars, rooftop terraces on the flagships, boutique cafe patios | `hfsx_` | `City/Hangout/Fashion` | 194, 200 (PC order) | done |
| 286 | `hang_market` | Hangout layer (add-only): Night Market: bar stalls, a rooftop beer terrace, lantern-lit seating courts | `hmkx_` | `City/Hangout/Market` | 195 (PC order) | done |
| 287 | `hang_music` | Hangout layer (add-only): Music Row: a rooftop jazz terrace, bar patios outside the live rows, an outdoor stage lawn | `hmux_` | `City/Hangout/Music` | 196, 208 (PC order) | done |
| 288 | `hang_cinema` | Hangout layer (add-only): Cinema Quarter: a rooftop cocktail bar, cafe patios, an outdoor screening lawn with loungers | `hcnx_` | `City/Hangout/Cinema` | 197, 263 (PC order) | done |
| 289 | `hang_resort` | Hangout layer (add-only): Lagoon Resort (Hawaii): a swim-up bar, beach club daybeds, tiki bars, sunset cabanas | `hrsx_` | `City/Hangout/Resort` | 198 (PC order) | done |
| 290 | `amen_rides` | Apartment amenities (add-only): Rideable water slides, lazy rivers and wave pools: the ride system that lets the player go down any slide the amenity jobs build (PC Claude session only: needs a Blueprint and the player pawn) | `amrx_` | `City/Amenities/Rides` |  | queued (PC) |
| 291 | `amen_northwest` | Apartment amenities (add-only): Northwest apartments: rooftop infinity pools and sky gardens on the midrises, a resident lagoon with a sand beach, a slide tower | `amnwx_` | `City/Amenities/Northwest` | 38, 246 (PC order) | done |
| 292 | `amen_neighborhoods` | Apartment amenities (add-only): Neighborhoods resort apartments: a wave pool with a beach, a lazy river, a water park slide tower, cabanas; townhome roof decks with hot tubs | `amnbx_` | `City/Amenities/Neighborhoods` | 39, 248 (PC order) | done |
| 293 | `amen_gardens` | Apartment amenities (add-only): Garden District terrace apartments: sky garden terraces, rooftop infinity pools, a garden lagoon with a waterfall | `amgdx_` | `City/Amenities/Gardens` | 115, 253 (PC order) | done |
| 294 | `amen_hillside` | Apartment amenities (add-only): Hillside villas: cliff-edge infinity pools, a grotto pool under a waterfall, a slide down the slope into a splash pool | `amhlx_` | `City/Amenities/Hillside` | 117, 251 (PC order) | done |
| 295 | `amen_estates` | Apartment amenities (add-only): The Estates: infinity and swim-up pools on the mansion lots, a private beach club lagoon with slides in the estate park | `amesx_` | `City/Amenities/Estates` | 193, 264 (PC order) | done |
| 296 | `amen_lakeside` | Apartment amenities (add-only): Lakeside lofts: floating pool decks on the lake, a slide off the boathouse into the water, a lakeside beach | `amlkx_` | `City/Amenities/Lakeside` | 191 (PC order) | done |
| 297 | `amen_uptown` | Apartment amenities (add-only): Uptown luxury towers: rooftop infinity pools with glass edges, sky lounges, a rooftop helipad club | `amupx_` | `City/Amenities/Uptown` | 35, 237 (PC order) | done |
| 298 | `amen_downtown` | Apartment amenities (add-only): Downtown residential and real buildings (bldk_, entx_, hqk_ copies): rooftop pools, sky gardens, roof cabanas | `amdtx_` | `City/Amenities/Downtown` | 23, 265 (PC order) | done |
| 299 | `amen_waterpark` | Apartment amenities (add-only): A public water park by the Lagoon Resort: a big wave pool with a beach, a lazy river, six or more slide towers, kids' splash zone | `amwpx_` | `City/Amenities/Waterpark` | 198 (PC order) | done |
| 300 | `parking_audit` | Parking audit (PC Claude session only): list every parking structure and what it serves; after 301-317 run, remove any garage still standing away from demand | `pkaux_` | `City/Parking/Audit` | 301-316 merged and re-run | queued (PC) |
| 301 | `park_city_parking` | Parking fix on city_parking.py (base: main): hide the garage; see Parking | `pkgx_` | `City/Parking` |  | done |
| 302 | `park_out_north` | Parking fix on out_north.py (base: main): hide the garage; see Parking | `onorx_` | `City/Outskirts/North` |  | done |
| 303 | `park_out_south` | Parking fix on out_south.py (base: main): hide the garage; see Parking | `osoux_` | `City/Outskirts/South` |  | done |
| 304 | `park_r2_sports` | Parking fix on r2_sports.py (base: main): hide the garage; see Parking | `sptx_` | `City/Ring2/Sports` |  | done |
| 305 | `park_r3_fashion` | Parking fix on r3_fashion.py (base: main): hide the garage; see Parking | `fshx_` | `City/Ring3/Fashion` |  | done |
| 306 | `park_bayx_east_towers` | Parking fix on bayx_east_towers.py (base: main): hide the garage; see Parking | `bxet_` | `Bay/East/Towers` |  | done |
| 307 | `park_out_northwest` | Parking fix on out_northwest.py (base: main): replace the standalone garage with a hangout plaza; see Parking | `onwx_` | `City/Outskirts/Northwest` |  | done |
| 308 | `park_out_southwest` | Parking fix on out_southwest.py (base: main): replace the standalone garage with a hangout plaza; see Parking | `oswx_` | `City/Outskirts/Southwest` |  | done |
| 309 | `park_out_west` | Parking fix on out_west.py (base: main): replace the standalone garage with a hangout plaza; see Parking | `owesx_` | `City/Outskirts/West` |  | done |
| 310 | `park_r2_oldtown` | Parking fix on r2_oldtown.py (base: main): replace the standalone garage with a hangout plaza; see Parking | `otwx_` | `City/Ring2/OldTown` |  | done |
| 311 | `park_r2_gardens` | Parking fix on r2_gardens.py (base: main): replace the standalone garage with a hangout plaza; see Parking | `gdnx_` | `City/Ring2/Gardens` |  | done |
| 312 | `park_r2_wellness_r` | Parking fix on r2_wellness.py (base: main): replace the standalone garage with a hangout plaza; see Parking | `wlnx_` | `City/Ring2/Wellness` | | done |
| 313 | `park_r2_techpark` | Parking fix on r2_techpark.py (base: main): replace the standalone garage with a hangout plaza; see Parking | `tchx_` | `City/Ring2/TechPark` |  | done |
| 314 | `park_r3_market` | Parking fix on r3_market.py (base: main): replace the standalone garage with a hangout plaza; see Parking | `mktx_` | `City/Ring3/Market` |  | done |
| 315 | `park_r3_cinema` | Parking fix on r3_cinema.py (base: main): replace the standalone garage with a hangout plaza; see Parking | `cinx_` | `City/Ring3/Cinema` |  | done |
| 316 | `park_r3_music` | Parking fix on r3_music.py (base: main): replace the standalone garage with a hangout plaza; see Parking | `musx_` | `City/Ring3/Music` |  | done |
| 317 | `parking_downtown` | Downtown parking, hidden: underground garage entrances on side streets, two or three shop-wrapped podium garages with rooftop lounges or gardens, valet drop-offs at hotels, clubs and towers | `pkdx_` | `City/Parking/Downtown` | 301 | done |
| 318 | `beach_bayfront` | Beach clubs (add-only) on the bay's west and south shore by the bayfront park and promenade: sand beaches, beachside pools with swim-up bars, cabanas, gazebos, daybeds, fire pits, boardwalk bars | `bchbx_` | `City/Beaches/Bayfront` | 10, 13, 271 (PC order) | done |
| 319 | `beach_north_pad` | Beach clubs (add-only) on the north pad's shore (the Marina pad): sand beaches, beachside pools with swim-up bars, cabanas, gazebos, daybeds, fire pits, boardwalk bars | `bchnx_` | `City/Beaches/NorthPad` | 226 (PC order) | done |
| 320 | `beach_east_pad` | Beach clubs (add-only) on the east pad's shore round the Neon District: sand beaches, beachside pools with swim-up bars, cabanas, gazebos, daybeds, fire pits, boardwalk bars | `bchex_` | `City/Beaches/EastPad` | 228 (PC order) | done |
| 321 | `beach_far_coast` | Beach clubs (add-only) on the far coast across the water, between the coast villages: sand beaches, beachside pools with swim-up bars, cabanas, gazebos, daybeds, fire pits, boardwalk bars | `bchfx_` | `City/Beaches/FarCoast` | 51 (PC order) | done |
| 322 | `beach_channel` | Beach clubs (add-only) on the coves where the hills run down into the north-east sea channel (city_ocean.py): sand beaches, beachside pools with swim-up bars, cabanas, gazebos, daybeds, fire pits, boardwalk bars | `bchcx_` | `City/Beaches/Channel` | 324 (PC order) | done |
| 323 | `beach_resort` | Beach clubs (add-only) on the Lagoon Resort's sand edges and the sea shore beyond it: sand beaches, beachside pools with swim-up bars, cabanas, gazebos, daybeds, fire pits, boardwalk bars | `bchrx_` | `City/Beaches/Resort` | 198, 299 (PC order) | done |
| 324 | `channel_mansions` | Hillside mansions on both slopes of the ship channel (Parker Strip look): four-storey glass houses stepped into the slope, terraces, infinity pools, docks, lifts down to the water | `chmx_` | `City/ChannelMansions` |  | done |
| 325 | `shot_cams` | Fixed camera shots per district after every PC batch (eye level and three-quarter aerial), saved for grading | `shotx_` | `City/ShotCams` |  | dropped (no review passes, Ryan Dec 14) |
| 326 | `shot_grade_r` | Grade every shot from 325 with a cheap vision model against the photoreal bar and the utopia rule; low scores become cleanup rows | `grdx_` | `none (no level pieces)` | 32 | done |
| 327 | `wonder_skybridges` | Downtown: 3 to 5 glass sky bridges between neighbouring towers, each with a lounge bar and views (Dubai look) | `wsbx_` | `City/Wonders/SkyBridges` |  | done |
| 328 | `wonder_wheel` | A big observation wheel on the bay front by the marina, lit at night, with a plaza, bars and a queue garden round its base | `wwhx_` | `City/Wonders/Wheel` |  | done |
| 329 | `wonder_cablecar` | A cable car from the bay front up to the hilltop gardens: towers, cables, glass cabins, a station with a bar at each end (cabins stand still; PC animates later) | `wccx_` | `City/Wonders/CableCar` |  | done |
| 330 | `wonder_speakeasies` | Six hidden bars behind plain doors in Old Town and downtown back streets: lit doorway, small sign, a glimpse of a warm bar inside | `wspx_` | `City/Wonders/Speakeasies` |  | done |
| 331 | `wonder_light_art` | Light-art pieces in the big plazas and parks (glowing sculptures, light tunnels, lit water mirrors), 8 to 12 across the city | `wlax_` | `City/Wonders/LightArt` |  | done |
| 332 | `night_downtown` | Night lights for Downtown: string lights over patios, uplit palms and trees, lit pool edges, lanterns, warm window glow on hangout spots | `nl332x_` | `City/Night/Downtown` |  | done |
| 333 | `night_riverwalk` | Night lights for the River Walk: string lights over patios, uplit palms and trees, lit pool edges, lanterns, warm window glow on hangout spots | `nl333x_` | `City/Night/Riverwalk` |  | done |
| 334 | `night_strip` | Night lights for the Strip and Neon District: string lights over patios, uplit palms and trees, lit pool edges, lanterns, warm window glow on hangout spots | `nl334x_` | `City/Night/Strip` |  | done |
| 335 | `night_marina` | Night lights for the marina and bay front: string lights over patios, uplit palms and trees, lit pool edges, lanterns, warm window glow on hangout spots | `nl335x_` | `City/Night/Marina` |  | done |
| 336 | `night_beaches` | Night lights for the beach clubs: string lights over patios, uplit palms and trees, lit pool edges, lanterns, warm window glow on hangout spots | `nl336x_` | `City/Night/Beaches` |  | done |
| 337 | `night_ring2` | Night lights for ring 2: string lights over patios, uplit palms and trees, lit pool edges, lanterns, warm window glow on hangout spots | `nl337x_` | `City/Night/Ring2` |  | done |
| 338 | `night_ring3` | Night lights for ring 3: string lights over patios, uplit palms and trees, lit pool edges, lanterns, warm window glow on hangout spots | `nl338x_` | `City/Night/Ring3` |  | done |
| 339 | `fix_rw_keepout` | River Walk keep-out: no trees or palms in the river channel, walkways or inlet, and nothing on Bay Drive where the road bridge lands | `rwkx_` | `none (script fixes)` |  | done |
| 340 | `fix_city_shops_towers` | city_shops builds no cafes on B-N1 or B-S1: those lots are city_enterable's walk-in towers | `cafx_` | `City/Shops` |  | done |
| 341 | `rerun_rw_fixes` | PC: after 339 and 340 merge, re-run the fixed tree and palm scripts, city_shops, rw_banks (road bridge), city_enterable, then rw_water_falls (job 201) | `none` | `none` | 339, 340, 342-347 | queued (PC) |
| 342 | `fix_kp_bay_trees_detail` | Bay shore palms and trees: skip every spot inside the River Walk keep-out (hand in `fix_bay_trees_detail.py`) | `kp342x_` | `none (script fix)` | 339 | done |
| 343 | `fix_kp_street_life` | Street-life trees and shrubs: skip every spot inside the River Walk keep-out (hand in `fix_street_life.py`) | `kp343x_` | `none (script fix)` | 339 | done |
| 344 | `fix_kp_cl_palms` | Cleanup palms: skip every spot inside the River Walk keep-out (hand in `fix_cl_palms.py`) | `kp344x_` | `none (script fix)` | 339 | done |
| 345 | `fix_kp_cl_bay_drive` | Bay Drive cleanup planting: skip every spot inside the River Walk keep-out (not needed: cl_bay_drive.py lays the road, no planting, and its road must butt the bridge with no gap; the hand-in was not moved over) | `kp345x_` | `none (script fix)` | 339 | done |
| 346 | `fix_kp_out_park` | Outside park trees: skip every spot inside the River Walk keep-out (hand in `fix_out_park.py`) | `kp346x_` | `none (script fix)` | 339 | done (#572, moved #577) |
| 347 | `fix_kp_out_promenade` | Promenade trees: skip every spot inside the River Walk keep-out (hand in `fix_out_promenade.py`) | `kp347x_` | `none (script fix)` | 339 | done (#573, moved #577) |
| 348 | `cl_falls_mist` | River Walk falls: the side mist reads as blobs; make it a fine, soft, even spray drifting off the falling sheet (hand in `fix_rw_water_falls.py`, a copy of rw_water_falls.py with only the mist changed) | `cl348x_` | `none (script fix)` |  | done |
| 349 | `r3_lakeside_life` | Lakeside street life: lakeside cafe decks with string lights, paddle-boat docks, lake-view benches, lit jetty lamps, bikes | `lakl_` | `City/Ring3/Lakeside/Life` | 191 | done |
| 350 | `r3_campus_life` | Campus street life: quad benches and picnic lawns, bike racks, lit paths, a food-truck row, outdoor study tables | `cmpl_` | `City/Ring3/Campus/Life` | 192 | done |
| 351 | `r3_estates_life` | Estates life: lit drive gates, cars in drives, garden lighting, pool loungers, hedges and topiary along the lanes | `estl_` | `City/Ring3/Estates/Life` | 193 | done |
| 352 | `r3_fashion_life` | Fashion Row street life: valet stands, lit planters, cafe terraces, a runway plaza with seating, luxury cars at the kerb | `fshl_` | `City/Ring3/Fashion/Life` | 194 | done |
| 353 | `r3_market_life` | Night Market street life: lantern strings over the lanes, stall carts, shared tables, neon menu boards, scooters | `mktl_` | `City/Ring3/Market/Life` | 195 | done |
| 354 | `r3_music_life` | Music Row street life: marquee-lit sidewalks, busker corners, outdoor bar patios, gig posters on kiosks, tour buses | `musl_` | `City/Ring3/Music/Life` | 196 | done |
| 355 | `r3_cinema_life` | Cinema Quarter street life: premiere carpets and rope lines, popcorn kiosks, lit poster cases, cafe terraces | `cinl_` | `City/Ring3/Cinema/Life` | 197 | done |
| 356 | `r3_resort_life` | Lagoon Resort life: pool bars, floating loungers, cabana rows with lights, tiki torches, beach volleyball, palm groves | `rsrl_` | `City/Ring3/Resort/Life` | 198 | done |
| 357 | `r3_traffic` | Ring 3 parked cars along the kerbs and a few moving-car lanes, same car look as job 20 | `r3tr_` | `City/Ring3/Traffic` | 190 | done |
| 358 | `r3_pockets` | Ring 3 pocket parks on leftover corners: lawn, trees, benches, a small fountain, a play area or a dog park | `r3pk_` | `City/Ring3/Pockets` | 190-198 | done |
| 359 | `r3_seams` | Where ring 3's roads meet ring 2's edge roads: patch gaps, steps and overlaps with kerb, sidewalk, lamp and planting pieces | `r3sm_` | `City/Ring3/Seams` | 190 | done |
| 360 | `amen_campus_r` | Apartment amenities (add-only): Campus dorms: a rooftop pool deck with daybeds on the dorm blocks, a campus lagoon with a sand beach and a slide tower by the quad | `amcpx_` | `City/Amenities/Campus` | 192 (PC order) | done (#621: the original claim handed in at 12:07; don't build the _r copy) |
| 361 | `amen_fashion_r` | Apartment amenities (add-only): Fashion Row lofts and the design hotel: rooftop infinity pools with glass edges, a sky bar, cabanas and fire pits | `amfsx_` | `City/Amenities/Fashion` | 194 (PC order) | done |
| 362 | `amen_market_r` | Apartment amenities (add-only): Night Market lofts: rooftop plunge pools and sky gardens with lanterns, a roof hot tub terrace over the food lanes | `ammkx_` | `City/Amenities/Market` | 195 (PC order) | done |
| 363 | `amen_music_r` | Apartment amenities (add-only): Music Row lofts: rooftop pools with stage decks and lounge seating, a hot tub terrace with a view of the concert hall | `ammux_` | `City/Amenities/Music` | 196 (PC order) | done |
| 364 | `amen_cinema_r` | Apartment amenities (add-only): Cinema Quarter lofts: a rooftop pool facing an outdoor screen, float-in cinema loungers, a sky lounge | `amcix_` | `City/Amenities/Cinema` | 197 (PC order) | done (#616: the original claim handed in at 11:50; don't build the _r copy) |
| 365 | `amen_resort_r` | Apartment amenities (add-only): Lagoon Resort hotels and villas: swim-up bars, private plunge pools at the villas, a slide tower from a hotel terrace into the lagoon | `amrsx_` | `City/Amenities/Resort` | 198 (PC order | done |
| 366 | `amen_oldtown` | Apartment amenities (add-only): Old Town apartments: courtyard pools with tiled edges, rooftop terraces with plunge pools and pergolas | `amolx_` | `City/Amenities/OldTown` | 113 (PC order) | done |
| 367 | `amen_techpark` | Apartment amenities (add-only): Tech Park apartments: sky gardens and rooftop infinity pools on the towers, a resident wave pool with a beach | `amtpx_` | `City/Amenities/TechPark` | 116 (PC order) | done |
| 368 | `amen_wellness` | Apartment amenities (add-only): Wellness District residences: terraced thermal pools, a hot-spring grotto, cliff-edge infinity pools, cabanas | `amspx_` | `City/Amenities/Wellness` | 118 (PC order) | done |
| 369 | `par_sky_pools` | Glass-bottom sky pools spanning between two downtown towers, two or three of them, with sky decks, loungers and a bar at each end | `pskx_` | `City/Paradise/SkyPools` |  | done |
| 370 | `par_tropical_trails` | Hawaii-style jungle garden trails in the big parks: waterfalls into koi ponds, stone paths, tiki-lit bridges, a hidden garden bar | `ptrx_` | `City/Paradise/Trails` |  | done |
| 371 | `par_island_clubs` | Two or three small islands in the bay with day clubs: sand, palms, pools, cabanas, a pier for boats; boats moored at each | `pisx_` | `City/Paradise/Islands` |  | done |
| 372 | `par_party_barges` | Floating bars and party barges moored in the bay and marina: lit decks, lounge seating, a dance floor, string lights | `pbgx_` | `City/Paradise/Barges` |  | done |
| 373 | `par_hilltop_lookouts` | Athens-style lookout terraces on the coast hills: white stone terraces with rooftop-style bars, pergolas and views of the city | `phlx_` | `City/Paradise/Lookouts` |  | done |
| 374 | `par_food_truck_parks` | Food truck parks in ring 2 and ring 3: trucks, shared tables, string lights, a small stage, lawn games | `pftx_` | `City/Paradise/FoodTrucks` |  | done |
| 375 | `par_gateway_arches` | A lit landmark gateway arch or sign where each main avenue enters a district, with the district's invented name | `pgax_` | `City/Paradise/Gateways` |  | done |
| 376 | `night_r3_lights` | Night light for all of ring 3: path and street lamps along walks, warm glow on bar and cafe fronts, string lights over patios, soft uplights on each district's landmark buildings | `nr3lx_` | `City/Night/Ring3` | 191-198 (PC order) | done |
| 377 | `hang_r3_rooftops` | Athens-style rooftop lounges on 6 to 10 ring 3 buildings with the best views: glass rails, daybeds, a bar, planters, shade sails | `hr3rx_` | `City/Hangouts/Ring3Rooftops` | 191-198 (PC order) | done |
| 378 | `par_ziplines` | Two or three ziplines from the coast hills down toward the beaches or the bay front: launch towers with a lounge bar at the top, landing decks with a beach bar | `pzlx_` | `City/Paradise/Ziplines` |  | done |
| 379 | `par_skate_bowls` | Skate and BMX bowl plazas in ring 2 and ring 3: concrete bowls and rails, a cafe with a terrace, bleachers, string lights | `pskbx_` | `City/Paradise/SkateBowls` |  | done |
| 380 | `par_botanic_dome` | A big glass botanic dome in one of the large parks: tropical trees, a waterfall into a koi lagoon, walkways, and a bar under the canopy | `pbdx_` | `City/Paradise/BotanicDome` |  | done |
| 381 | `par_canopy_walks` | Treetop canopy walkways through the big parks and wooded hills: rope-rail bridges between platforms, one platform with a small bar, lanterns | `pcwx_` | `City/Paradise/CanopyWalks` |  | done |
| 382 | `par_rooftop_cinemas` | Open-air rooftop cinemas on 3 or 4 ring 2 and ring 3 roofs: a big screen, rows of loungers and beanbags, a snack bar, low warm light | `prcx_` | `City/Paradise/RooftopCinemas` |  | done |
| 383 | `par_cliff_bars` | Cliff-edge bars where the hills drop to the bay or the ship channel: stepped glass-rail terraces, fire tables, a bar, lounge seating | `pcbx_` | `City/Paradise/CliffBars` |  | done |
| 384 | `par_mini_golf` | Two or three tropical mini-golf courses with waterfalls, rock caves, palms, and a bar at the clubhouse | `pmgx_` | `City/Paradise/MiniGolf` |  | done |
| 385 | `par_night_markets` | Night market lanes on plazas and pedestrian streets (never on roads): stalls, lantern strings overhead, long shared tables, a stage | `pnmx_` | `City/Paradise/NightMarkets` |  | done |
| 386 | `par_aquarium` | A glass-walled aquarium on the bay front: big tanks, a walk-through glass tunnel, a jellyfish hall, and a rooftop bar over the water | `paqx_` | `City/Paradise/Aquarium` |  | done |
| 387 | `par_ice_rink` | An open-air ice rink plaza in ring 2: lit rink with rails, a glass lodge bar, fire pits, benches, string lights | `pirx_` | `City/Paradise/IceRink` |  | done |
| 388 | `par_go_karts` | A go-kart track at the edge of ring 3: curbed track with barriers, a pit lane, a grandstand, and a clubhouse bar overlooking it | `pgkx_` | `City/Paradise/GoKarts` |  | done |
| 389 | `par_lighthouse` | A lighthouse on a point where the bay meets the open sea, with a bar terrace at its base and a lounge in the lantern room | `plhx_` | `City/Paradise/Lighthouse` |  | done |
| 390 | `par_art_walks` | Art walks along pedestrian paths in old town and ring 2 pockets: freestanding mural walls, sculptures, lit benches, small gallery kiosks | `pawx_` | `City/Paradise/ArtWalks` |  | done |
| 391 | `par_rooftop_gardens` | Downtown rooftop gardens on 4 to 6 roofs: glass greenhouses, pergolas, raised beds, a garden bar, lounge chairs | `prgx_` | `City/Paradise/RooftopGardens` |  | done |
| 392 | `par_boardwalk` | A pier boardwalk off one beach: carousel, a small Ferris ring, prize-game stalls (no gambling), snack bars, lamps along the rail | `pbwx_` | `City/Paradise/Boardwalk` |  | done |
| 393 | `par_observation_decks` | Cantilevered glass observation decks on 3 or 4 of the tallest business towers, each with a bar and loungers | `pobx_` | `City/Paradise/ObservationDecks` |  | done |
| 394 | `par_water_taxis` | Water taxi stops around the bay and up the ship channel: floating docks, a covered kiosk with seats, two or three moored taxi boats each | `pwtx_` | `City/Paradise/WaterTaxis` |  | done |
| 395 | `par_hot_springs` | Terraced hot spring pools stepping down a hillside, steam cards, stone edges, a lodge with a bar and day beds | `phsx_` | `City/Paradise/HotSprings` |  | done |
| 396 | `par_cliff_diving` | A cliff-diving cove where the coast hills meet deep water: three jump platforms at different heights, a ladder back up, a rock-ledge bar | `pcdx_` | `City/Paradise/CliffDiving` |  | done |
| 397 | `par_swim_platforms` | Floating swim platforms moored off the beaches: sun decks, a slide into the water, a diving board, buoy lines | `pspfx_` | `City/Paradise/SwimPlatforms` |  | done |
| 398 | `par_overwater_dining` | Over-water dining decks on stilts along the ship channel and quiet bay coves: tables, a glass-walled kitchen bar, lanterns, steps down to a boat landing | `pwdx_` | `City/Paradise/OverwaterDining` |  | done |
| 399 | `par_fountain_show` | A dancing-fountain lake in front of The Strip (`out_south.py`): rows of jets and underwater lights, a viewing promenade with seating and two bars (jets stand still; PC animates later) | `pfsx_` | `City/Paradise/FountainShow` |  | done |
| 400 | `par_drive_in` | A retro drive-in cinema at the edge of ring 3: a big screen, parked classic cars facing it, a chrome diner with a patio, string lights | `pdix_` | `City/Paradise/DriveIn` |  | done |
| 401 | `par_glamping` | Luxury glamping on the far coast: safari tents on decks, fire pits, hammocks, a lantern-lit bar tent, a path down to the beach | `pglx_` | `City/Paradise/Glamping` |  | done |
| 402 | `par_neon_arcades` | Neon-lit covered arcades over pedestrian lanes in the Neon District (`bayx_east_towers.py`): new freestanding canopies with neon signs (invented names), bar kiosks and lounge seating underneath | `pnax_` | `City/Paradise/NeonArcades` |  | done |
| 403 | `par_splash_pads` | Splash pads in ring 2 and ring 3 parks: ground jets, water arches, shade sails, a cafe kiosk, benches | `pspdx_` | `City/Paradise/SplashPads` |  | done |
| 404 | `par_beach_volleyball` | Beach volleyball courts on the wider beaches: nets, court lines, small bleachers, a beach bar beside each set of courts | `pbvx_` | `City/Paradise/BeachVolleyball` |  | done |
| 405 | `par_lawn_games` | Lawn game gardens in ring 2: bocce courts, giant chess, croquet lawn, a pergola bar, lounge chairs | `pbcx_` | `City/Paradise/LawnGames` |  | done |
| 406 | `par_luau_grounds` | Hawaii-style luau lawns by the beaches: tiki torches, long banquet tables, a fire-show stage, a thatch-roof bar, palms with uplights | `plux_` | `City/Paradise/Luau` |  | done |
| 407 | `par_tide_pools` | Tide pool walks on the rocky stretches of coast: low boardwalks and stepping stones over the pools, rails, a small cafe deck | `ptpx_` | `City/Paradise/TidePools` |  | done |
| 408 | `par_kayak_launches` | Kayak and paddleboard launches on calm bay coves and the lakeside: rental huts, racks of boards and kayaks, a short dock, a smoothie bar | `pkyx_` | `City/Paradise/KayakLaunches` |  | done |
| 409 | `par_supper_clubs` | Bougie Chicago-style supper clubs: low glass pavilions with terraces, a piano lounge inside, a lit drive-up canopy, set in ring 2 | `pscx_` | `City/Paradise/SupperClubs` |  | done |
| 410 | `par_tea_gardens` | Japanese-style tea gardens in ring 2 and ring 3 parks: raked gravel, a koi pond, a stone bridge, a glass tea pavilion with a bar | `ptgx_` | `City/Paradise/TeaGardens` |  | done |
| 411 | `par_art_deco_lounges` | Miami art deco lounge pavilions on the bay front: pastel curved walls, neon trim (invented names), terraces with loungers and a bar | `padx_` | `City/Paradise/ArtDecoLounges` |  | done |
| 412 | `par_balloon_field` | A hot-air balloon field on open ground at the city's edge: four or five tethered balloons, launch baskets, a field bar with lawn seating (balloons stand still; PC animates later) | `pbfx_` | `City/Paradise/BalloonField` |  | done |
| 413 | `par_olive_terraces` | Athens-style hillside terrace restaurants: whitewashed walls, blue accents, olive trees, stepped dining terraces with views over the bay | `potx_` | `City/Paradise/OliveTerraces` |  | done |
| 414 | `par_bandshells` | Park bandshells for live music: curved shell stages, lawn seating with blankets and low chairs, two bars, festoon lights | `pbsx_` | `City/Paradise/Bandshells` |  | done |
| 415 | `par_hammock_groves` | Hammock groves under palms near the beaches and lagoons: hammocks strung between trees, a smoothie bar, lanterns, sand paths | `phgx_` | `City/Paradise/HammockGroves` |  | done |
| 416 | `audit_overlaps` | Read-only audit script for the PC: find hangout pieces (jobs 265-423) that overlap another job's pieces, and write `unreal/Jobs/AUDIT_OVERLAPS.md` | `audovx_` | `none (read-only)` |  | done |
| 417 | `audit_ground` | Read-only audit script for the PC: find hangout pieces (jobs 265-423) floating above or sunk into the ground, and write `unreal/Jobs/AUDIT_GROUND.md` | `audgrx_` | `none (read-only)` |  | done |
| 418 | `par_muscle_beach` | Outdoor beach gyms on the wider beaches: rings, pull-up rigs, a lifting platform, a juice bar, shade sails | `pmbx_` | `City/Paradise/MuscleBeach` |  | done |
| 419 | `par_pickleball` | Pickleball courts in ring 2 and ring 3: three or four lit courts, a clubhouse bar with a terrace, bleachers | `pplx_` | `City/Paradise/Pickleball` |  | done |
| 420 | `par_climbing_parks` | Outdoor climbing and bouldering parks: sculpted climbing walls, soft-fall ground, a cafe deck, lights | `pclx_` | `City/Paradise/ClimbingParks` |  | done |
| 421 | `par_sunset_swings` | Bali-style giant swings on hill edges with views over the bay: tall frames, a deck, daybeds and a small bar | `pssx_` | `City/Paradise/SunsetSwings` |  | done |
| 422 | `par_dance_pavilions` | Open-air dance pavilions: a polished floor under a light canopy, a DJ booth, a bar, lounge seating around the edge | `pdvx_` | `City/Paradise/DancePavilions` |  | done |
| 423 | `par_waterfall_bars` | Bars tucked beside man-made waterfalls in the big parks: rock falls into a pool, a bar deck behind a glass rail, lanterns | `pwbx_` | `City/Paradise/WaterfallBars` |  | done |
| 424 | `pass_par_sky_pools` | Photoreal pass on par_sky_pools.py (job 369) by a different AI family from its author (SubQ Savant; Muse Spark and Muse Ember are one family), edits that script | `pskx_` | `City/Paradise/SkyPools` |  | done |
| 425 | `pass_par_island_clubs` | Photoreal pass on par_island_clubs.py (job 371) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family), edits that script | `pisx_` | `City/Paradise/Islands` |  | done |
| 426 | `pass_par_party_barges` | Photoreal pass on par_party_barges.py (job 372) by a different AI family from its author, edits that script | `pbgx_` | `City/Paradise/Barges` |  | done |
| 427 | `pass_par_ziplines` | Photoreal pass on par_ziplines.py (job 378) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family), edits that script | `pzlx_` | `City/Paradise/Ziplines` |  | done |
| 428 | `pass_par_botanic_dome` | Photoreal pass on par_botanic_dome.py (job 380) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family), edits that script | `pbdx_` | `City/Paradise/BotanicDome` |  | done |
| 429 | `pass_par_aquarium` | Photoreal pass on par_aquarium.py (job 386) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family), edits that script | `paqx_` | `City/Paradise/Aquarium` |  | done |
| 430 | `pass_par_lighthouse` | Photoreal pass on par_lighthouse.py (job 389) by a different AI family from its author, edits that script | `plhx_` | `City/Paradise/Lighthouse` |  | done |
| 431 | `pass_par_boardwalk` | Photoreal pass on par_boardwalk.py (job 392) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family), edits that script | `pbwx_` | `City/Paradise/Boardwalk` |  | done |
| 432 | `pass_par_observation_decks` | Photoreal pass on par_observation_decks.py (job 393) by a different AI family from its author, edits that script | `pobx_` | `City/Paradise/ObservationDecks` |  | done |
| 433 | `pass_par_fountain_show` | Photoreal pass on par_fountain_show.py (job 399) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family), edits that script | `pfsx_` | `City/Paradise/FountainShow` |  | done |
| 434 | `pass_amen_campus` | Photoreal pass on amen_campus.py (job 360) by a different AI family from its author (SubQ Savant), edits that script | `amcpx_` | `City/Amenities/Campus` |  | done |
| 435 | `pass_amen_cinema` | Photoreal pass on amen_cinema.py (job 364) by a different AI family from its author (SubQ Savant), edits that script | `amcix_` | `City/Amenities/Cinema` |  | done |
| 436 | `pass_amen_fashion_r` | Photoreal pass on amen_fashion_r.py (job 361) by a different AI family from its author (SubQ Savant), edits that script | `amfsx_` | `City/Amenities/Fashion` |  | done |
| 437 | `pass_hang_business` | Photoreal pass on hang_business.py (job 266) by a different AI family from its author (SubQ Savant), edits that script | `hbzx_` | `City/Hangout/Business` |  | done |
| 438 | `pass_hang_hillside` | Photoreal pass on hang_hillside.py (job 280) by a different AI family from its author (SubQ Savant), edits that script | `hhlx_` | `City/Hangout/Hillside` |  | done |
| 439 | `pass_hang_r3_rooftops` | Photoreal pass on hang_r3_rooftops.py (job 377) by a different AI family from its author (SubQ Savant), edits that script | `hr3rx_` | `City/Hangouts/Ring3Rooftops` |  | done |
| 440 | `pass_hang_wellness` | Photoreal pass on hang_wellness.py (job 281) by a different AI family from its author (SubQ Savant), edits that script | `hwlx_` | `City/Hangout/Wellness` |  | done |
| 441 | `pass_par_cliff_diving` | Photoreal pass on par_cliff_diving.py (job 396) by a different AI family from its author (SubQ Savant), edits that script | `pcdx_` | `City/Paradise/CliffDiving` |  | done |
| 442 | `pass_par_hot_springs` | Photoreal pass on par_hot_springs.py (job 395) by a different AI family from its author (SubQ Savant), edits that script | `phsx_` | `City/Paradise/HotSprings` |  | done |
| 443 | `pass_par_luau_grounds` | Photoreal pass on par_luau_grounds.py (job 406) by a different AI family from its author (SubQ Savant), edits that script | `plux_` | `City/Paradise/Luau` |  | done |
| 444 | `pass_par_overwater_dining` | Photoreal pass on par_overwater_dining.py (job 398) by a different AI family from its author (SubQ Savant), edits that script | `pwdx_` | `City/Paradise/OverwaterDining` |  | done |
| 445 | `pass_par_swim_platforms` | Photoreal pass on par_swim_platforms.py (job 397) by a different AI family from its author (SubQ Savant), edits that script | `pspfx_` | `City/Paradise/SwimPlatforms` |  | done |
| 446 | `pass_par_tropical_trails` | Photoreal pass on par_tropical_trails.py (job 370) by a different AI family from its author (SubQ Savant), edits that script | `ptrx_` | `City/Paradise/Trails` |  | done |
| 447 | `pass_par_water_taxis` | Photoreal pass on par_water_taxis.py (job 394) by a different AI family from its author (SubQ Savant), edits that script | `pwtx_` | `City/Paradise/WaterTaxis` |  | done |
| 448 | `pass_night_r3_lights` | Photoreal pass on night_r3_lights.py (job 376) by a different AI family from its author (SubQ Savant), edits that script | `nr3lx_` | `City/Night/Ring3` |  | done |
| 449 | `pass_night_ring2_r` | Photoreal pass on night_ring2.py (job 337) by a different AI family from its author (SubQ Savant, so not a SubQ worker), edits that script | `nl337x_` | `City/Night/Ring2` |  | done |
| 450 | `pass_r2_seams` | Photoreal pass on r2_seams.py (job 187) by a different AI family from its author (SubQ Savant), edits that script | `r2smx_` | `City/Ring2/Seams` |  | done |
| 451 | `pass_r3_campus` | Photoreal pass on r3_campus.py (job 192) by a different AI family from its author (SubQ Savant), edits that script | `cmpx_` | `City/Ring3/Campus` |  | done |
| 452 | `pass_r3_campus_life` | Photoreal pass on r3_campus_life.py (job 350) by a different AI family from its author (SubQ Savant), edits that script | `cmpl_` | `City/Ring3/Campus/Life` |  | done |
| 453 | `pass_r3_estates_life` | Photoreal pass on r3_estates_life.py (job 351) by a different AI family from its author (SubQ Savant), edits that script | `estl_` | `City/Ring3/Estates/Life` |  | done |
| 454 | `pass_r3_fashion_life` | Photoreal pass on r3_fashion_life.py (job 352) by a different AI family from its author (SubQ Savant), edits that script | `fshl_` | `City/Ring3/Fashion/Life` |  | done |
| 455 | `pass_r3_lakeside` | Photoreal pass on r3_lakeside.py (job 191) by a different AI family from its author (SubQ Savant), edits that script | `lakx_` | `City/Ring3/Lakeside` |  | done |
| 456 | `pass_r3_lakeside_life` | Photoreal pass on r3_lakeside_life.py (job 349) by a different AI family from its author (SubQ Savant), edits that script | `lakl_` | `City/Ring3/Lakeside/Life` |  | done |
| 457 | `pass_r3_market_life` | Photoreal pass on r3_market_life.py (job 353) by a different AI family from its author (SubQ Savant), edits that script | `mktl_` | `City/Ring3/Market/Life` |  | done |
| 458 | `pass_r3_resort` | Photoreal pass on r3_resort.py (job 198) by a different AI family from its author (SubQ Savant), edits that script | `rsrx_` | `City/Ring3/Resort` |  | done |
| 459 | `pass_wonder_cablecar` | Photoreal pass on wonder_cablecar.py (job 329) by a different AI family from its author (SubQ Savant), edits that script | `wccx_` | `City/Wonders/CableCar` |  | done |
| 460 | `pass_wonder_skybridges_r` | Photoreal pass on wonder_skybridges.py (job 327) by a different AI family from its author (SubQ Savant, so not a SubQ worker), edits that script | `wsbx_` | `City/Wonders/SkyBridges` |  | done |
| 461 | `pass_wonder_wheel_r` | Photoreal pass on wonder_wheel.py (job 328) by a different AI family from its author (SubQ Savant, so not a SubQ worker), edits that script | `wwhx_` | `City/Wonders/Wheel` |  | done |
| 462 | `pass_hang_arts` | Photoreal pass on hang_arts.py (job 273) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hartx_` | `City/Hangout/Arts` |  | done |
| 463 | `pass_hang_beach_club` | Photoreal pass on hang_beach_club.py (job 271) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hbcx_` | `City/Hangout/BeachClub` |  | done |
| 464 | `pass_hang_campus` | Photoreal pass on hang_campus.py (job 283) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hcpx_` | `City/Hangout/Campus` |  | done |
| 465 | `pass_hang_cinema` | Photoreal pass on hang_cinema.py (job 288) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hcnx_` | `City/Hangout/Cinema` |  | done |
| 466 | `pass_hang_estates` | Photoreal pass on hang_estates.py (job 284) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hesx_` | `City/Hangout/Estates` |  | done |
| 467 | `pass_hang_fashion` | Photoreal pass on hang_fashion.py (job 285) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hfsx_` | `City/Hangout/Fashion` |  | done |
| 468 | `pass_hang_gardens` | Photoreal pass on hang_gardens.py (job 278) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hgdx_` | `City/Hangout/Gardens` |  | done |
| 469 | `pass_hang_lakeside` | Photoreal pass on hang_lakeside.py (job 282) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hlkx_` | `City/Hangout/Lakeside` |  | done |
| 470 | `pass_hang_marina` | Photoreal pass on hang_marina.py (job 270) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hmrx_` | `City/Hangout/Marina` |  | done |
| 471 | `pass_hang_market` | Photoreal pass on hang_market.py (job 286) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hmkx_` | `City/Hangout/Market` |  | done |
| 472 | `pass_hang_music` | Photoreal pass on hang_music.py (job 287) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hmux_` | `City/Hangout/Music` |  | done |
| 473 | `pass_hang_neighborhoods` | Photoreal pass on hang_neighborhoods.py (job 275) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hnbx_` | `City/Hangout/Neighborhoods` |  | done |
| 474 | `pass_hang_neon` | Photoreal pass on hang_neon.py (job 269) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hnex_` | `City/Hangout/Neon` |  | done |
| 475 | `pass_hang_northwest` | Photoreal pass on hang_northwest.py (job 274) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hnwx_` | `City/Hangout/Northwest` |  | done |
| 476 | `pass_hang_oldtown` | Photoreal pass on hang_oldtown.py (job 276) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hotx_` | `City/Hangout/OldTown` |  | done |
| 477 | `pass_hang_resort` | Photoreal pass on hang_resort.py (job 289) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hrsx_` | `City/Hangout/Resort` |  | done |
| 478 | `pass_hang_riverwalk` | Photoreal pass on hang_riverwalk.py (job 267) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hrwx_` | `City/Hangout/RiverWalk` |  | done |
| 479 | `pass_hang_rooftops` | Photoreal pass on hang_rooftops.py (job 265) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hrtx_` | `City/Hangout/Downtown` |  | done |
| 480 | `pass_hang_sports` | Photoreal pass on hang_sports_r.py (job 277) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hspx_` | `City/Hangout/Sports` |  | done |
| 481 | `pass_hang_strip` | Photoreal pass on hang_strip.py (job 268) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hstx_` | `City/Hangout/Strip` |  | done |
| 482 | `pass_hang_techpark` | Photoreal pass on hang_techpark.py (job 279) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `htpx_` | `City/Hangout/TechPark` |  | done |
| 483 | `pass_hang_uptown` | Photoreal pass on hang_uptown.py (job 272) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `hupx_` | `City/Hangout/Uptown` |  | done |
| 484 | `pass_amen_downtown` | Photoreal pass on amen_downtown.py (job 298) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `amdtx_` | `City/Amenities/Downtown` |  | done |
| 485 | `pass_amen_estates` | Photoreal pass on amen_estates.py (job 295) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `amesx_` | `City/Amenities/Estates` |  | done |
| 486 | `pass_amen_gardens` | Photoreal pass on amen_gardens.py (job 293) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `amgdx_` | `City/Amenities/Gardens` |  | done |
| 487 | `pass_amen_hillside` | Photoreal pass on amen_hillside.py (job 294) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `amhlx_` | `City/Amenities/Hillside` |  | done |
| 488 | `pass_amen_lakeside` | Photoreal pass on amen_lakeside.py (job 296) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `amlkx_` | `City/Amenities/Lakeside` |  | done |
| 489 | `pass_amen_market` | Photoreal pass on amen_market_r.py (job 362) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `ammkx_` | `City/Amenities/Market` |  | done |
| 490 | `pass_amen_music` | Photoreal pass on amen_music_r.py (job 363) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `ammux_` | `City/Amenities/Music` |  | done |
| 491 | `pass_amen_neighborhoods` | Photoreal pass on amen_neighborhoods.py (job 292) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `amnbx_` | `City/Amenities/Neighborhoods` |  | done |
| 492 | `pass_amen_northwest` | Photoreal pass on amen_northwest.py (job 291) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `amnwx_` | `City/Amenities/Northwest` |  | done |
| 493 | `pass_amen_oldtown` | Photoreal pass on amen_oldtown.py (job 366) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `amolx_` | `City/Amenities/OldTown` |  | done |
| 494 | `pass_amen_resort` | Photoreal pass on amen_resort_r.py (job 365) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `amrsx_` | `City/Amenities/Resort` |  | done |
| 495 | `pass_amen_techpark` | Photoreal pass on amen_techpark.py (job 367) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `amtpx_` | `City/Amenities/TechPark` |  | done |
| 496 | `pass_amen_uptown` | Photoreal pass on amen_uptown.py (job 297) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `amupx_` | `City/Amenities/Uptown` |  | done |
| 497 | `pass_amen_waterpark` | Photoreal pass on amen_waterpark.py (job 299) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `amwpx_` | `City/Amenities/Waterpark` |  | done |
| 498 | `pass_amen_wellness` | Photoreal pass on amen_wellness.py (job 368) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `amspx_` | `City/Amenities/Wellness` |  | done |
| 499 | `pass_night_beaches` | Photoreal pass on night_beaches.py (job 336) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `nl336x_` | `City/Night/Beaches` |  | done |
| 500 | `pass_night_downtown` | Photoreal pass on night_downtown.py (job 332) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `nl332x_` | `City/Night/Downtown` |  | done |
| 501 | `pass_night_marina` | Photoreal pass on night_marina.py (job 335) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `nl335x_` | `City/Night/Marina` |  | done |
| 502 | `pass_night_ring3` | Photoreal pass on night_ring3.py (job 338) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `nl338x_` | `City/Night/Ring3` |  | done |
| 503 | `pass_night_riverwalk` | Photoreal pass on night_riverwalk.py (job 333) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `nl333x_` | `City/Night/Riverwalk` |  | done |
| 504 | `pass_night_strip` | Photoreal pass on night_strip.py (job 334) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `nl334x_` | `City/Night/Strip` |  | done |
| 505 | `audit_runs` | Run `unreal/Scripts/audit_overlaps.py` and `unreal/Scripts/audit_ground.py` in Floor1 (both read-only, scripts from 416/417) and open a PR adding `unreal/Jobs/AUDIT_OVERLAPS.md` and `unreal/Jobs/AUDIT_GROUND.md` (PC Claude session only) | `none` | `none (read-only)` | 416, 417 | queued (PC) |
| 506 | `shot_grade_run` | After 325 pushes a `shots/<date>` branch, run `py unreal/Tools/shot_grade.py --open-pr` (needs GEMINI_API_KEY or OPENAI_API_KEY set on the PC; if neither is set, say so on #4 and stop) (PC Claude session only) | `none` | `none (no level pieces)` | 325, 326 | dropped (no review passes, Ryan Dec 14) |
| 507 | `pass_par_art_deco_lounges` | Photoreal pass on par_art_deco_lounges.py (job 411) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `padx_` | `City/Paradise/ArtDecoLounges` |  | done |
| 508 | `pass_par_art_walks` | Photoreal pass on par_art_walks.py (job 390) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pawx_` | `City/Paradise/ArtWalks` |  | done |
| 509 | `pass_par_balloon_field` | Photoreal pass on par_balloon_field.py (job 412) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pbfx_` | `City/Paradise/BalloonField` |  | dropped (no review passes, Ryan Dec 14) |
| 510 | `pass_par_bandshells` | Photoreal pass on par_bandshells.py (job 414) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pbsx_` | `City/Paradise/Bandshells` |  | done |
| 511 | `pass_par_beach_volleyball` | Photoreal pass on par_beach_volleyball.py (job 404) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pbvx_` | `City/Paradise/BeachVolleyball` |  | dropped (no review passes, Ryan Dec 14) |
| 512 | `pass_par_canopy_walks` | Photoreal pass on par_canopy_walks.py (job 381) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pcwx_` | `City/Paradise/CanopyWalks` |  | dropped (no review passes, Ryan Dec 14) |
| 513 | `pass_par_cliff_bars` | Photoreal pass on par_cliff_bars.py (job 383) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pcbx_` | `City/Paradise/CliffBars` |  | dropped (no review passes, Ryan Dec 14) |
| 514 | `pass_par_climbing_parks` | Photoreal pass on par_climbing_parks.py (job 420) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pclx_` | `City/Paradise/ClimbingParks` |  | dropped (no review passes, Ryan Dec 14) |
| 515 | `pass_par_dance_pavilions` | Photoreal pass on par_dance_pavilions.py (job 422) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pdvx_` | `City/Paradise/DancePavilions` |  | dropped (no review passes, Ryan Dec 14) |
| 516 | `pass_par_drive_in` | Photoreal pass on par_drive_in.py (job 400) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pdix_` | `City/Paradise/DriveIn` |  | done |
| 517 | `pass_par_food_truck_parks` | Photoreal pass on par_food_truck_parks.py (job 374) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pftx_` | `City/Paradise/FoodTrucks` |  | done |
| 518 | `pass_par_gateway_arches` | Photoreal pass on par_gateway_arches.py (job 375) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pgax_` | `City/Paradise/Gateways` |  | done |
| 519 | `pass_par_glamping` | Photoreal pass on par_glamping.py (job 401) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pglx_` | `City/Paradise/Glamping` |  | done |
| 520 | `pass_par_go_karts` | Photoreal pass on par_go_karts.py (job 388) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pgkx_` | `City/Paradise/GoKarts` |  | dropped (no review passes, Ryan Dec 14) |
| 521 | `pass_par_hammock_groves` | Photoreal pass on par_hammock_groves.py (job 415) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `phgx_` | `City/Paradise/HammockGroves` |  | dropped (no review passes, Ryan Dec 14) |
| 522 | `pass_par_hilltop_lookouts` | Photoreal pass on par_hilltop_lookouts.py (job 373) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `phlx_` | `City/Paradise/Lookouts` |  | dropped (no review passes, Ryan Dec 14) |
| 523 | `pass_par_ice_rink` | Photoreal pass on par_ice_rink.py (job 387) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pirx_` | `City/Paradise/IceRink` |  | done |
| 524 | `pass_par_kayak_launches` | Photoreal pass on par_kayak_launches.py (job 408) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pkyx_` | `City/Paradise/KayakLaunches` |  | done |
| 525 | `pass_par_lawn_games` | Photoreal pass on par_lawn_games.py (job 405) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pbcx_` | `City/Paradise/LawnGames` |  | done |
| 526 | `pass_par_mini_golf` | Photoreal pass on par_mini_golf.py (job 384) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pmgx_` | `City/Paradise/MiniGolf` |  | done |
| 527 | `pass_par_muscle_beach` | Photoreal pass on par_muscle_beach.py (job 418) by a different AI family from its author (SubQ Savant; so not a SubQ worker), edits that script | `pmbx_` | `City/Paradise/MuscleBeach` |  | done |
| 528 | `pass_par_neon_arcades` | Photoreal pass on par_neon_arcades.py (job 402) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pnax_` | `City/Paradise/NeonArcades` |  | done |
| 529 | `pass_par_night_markets` | Photoreal pass on par_night_markets.py (job 385) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pnmx_` | `City/Paradise/NightMarkets` |  | done |
| 530 | `pass_par_olive_terraces` | Photoreal pass on par_olive_terraces.py (job 413) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `potx_` | `City/Paradise/OliveTerraces` |  | done |
| 531 | `pass_par_pickleball` | Photoreal pass on par_pickleball.py (job 419) by a different AI family from its author (SubQ Savant; so not a SubQ worker), edits that script | `pplx_` | `City/Paradise/Pickleball` |  | done |
| 532 | `pass_par_rooftop_cinemas` | Photoreal pass on par_rooftop_cinemas.py (job 382) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `prcx_` | `City/Paradise/RooftopCinemas` |  | done |
| 533 | `pass_par_rooftop_gardens` | Photoreal pass on par_rooftop_gardens.py (job 391) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `prgx_` | `City/Paradise/RooftopGardens` |  | done |
| 534 | `pass_par_skate_bowls` | Photoreal pass on par_skate_bowls.py (job 379) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pskbx_` | `City/Paradise/SkateBowls` |  | done |
| 535 | `pass_par_splash_pads` | Photoreal pass on par_splash_pads.py (job 403) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pspdx_` | `City/Paradise/SplashPads` |  | done |
| 536 | `pass_par_sunset_swings` | Photoreal pass on par_sunset_swings.py (job 421) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pssx_` | `City/Paradise/SunsetSwings` |  | done |
| 537 | `pass_par_supper_clubs` | Photoreal pass on par_supper_clubs.py (job 409) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pscx_` | `City/Paradise/SupperClubs` |  | done |
| 538 | `pass_par_tea_gardens` | Photoreal pass on par_tea_gardens.py (job 410) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `ptgx_` | `City/Paradise/TeaGardens` |  | dropped (no review passes, Ryan Dec 14) |
| 539 | `pass_par_tide_pools` | Photoreal pass on par_tide_pools.py (job 407) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `ptpx_` | `City/Paradise/TidePools` |  | done |
| 540 | `pass_par_waterfall_bars` | Photoreal pass on par_waterfall_bars.py (job 423) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pwbx_` | `City/Paradise/WaterfallBars` |  | done |
| 541 | `pass_beach_bayfront` | Photoreal pass on beach_bayfront.py (job 318) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `bchbx_` | `City/Beaches/Bayfront` |  | done |
| 542 | `pass_beach_channel` | Photoreal pass on beach_channel.py (job 322) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `bchcx_` | `City/Beaches/Channel` |  | done |
| 543 | `pass_beach_east_pad` | Photoreal pass on beach_east_pad.py (job 320) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `bchex_` | `City/Beaches/EastPad` |  | dropped (no review passes, Ryan Dec 14) |
| 544 | `pass_beach_far_coast` | Photoreal pass on beach_far_coast.py (job 321) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `bchfx_` | `City/Beaches/FarCoast` |  | done |
| 545 | `pass_beach_north_pad` | Photoreal pass on beach_north_pad.py (job 319) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `bchnx_` | `City/Beaches/NorthPad` |  | done |
| 546 | `pass_beach_resort` | Photoreal pass on beach_resort.py (job 323) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `bchrx_` | `City/Beaches/Resort` |  | dropped (no review passes, Ryan Dec 14) |
| 547 | `pass_channel_mansions` | Photoreal pass on channel_mansions.py (job 324) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `chmx_` | `City/ChannelMansions` |  | done |
| 548 | `pass_wonder_light_art` | Photoreal pass on wonder_light_art.py (job 331) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `wlax_` | `City/Wonders/LightArt` |  | dropped (no review passes, Ryan Dec 14) |
| 549 | `pass_wonder_speakeasies` | Photoreal pass on wonder_speakeasies.py (job 330) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `wspx_` | `City/Wonders/Speakeasies` |  | done |
| 550 | `par_jazz_clubs` | Jazz and piano clubs in Old Town, Uptown and the Arts District: a low stage, a grand piano, velvet booths, a long bar, warm lamps, a street-side terrace | `pjzx_` | `City/Paradise/JazzClubs` |  | done |
| 551 | `par_tiki_bars` | Tiki bars on the beaches and the marina: thatch roofs on carved posts, a horseshoe bar, tiki torches, bamboo stools, sand floors | `ptkx_` | `City/Paradise/TikiBars` |  | done |
| 552 | `par_surf_lagoon` | A surf lagoon park in ring 3 by the water: a big wave pool with a sand beach, surf shacks, a lifeguard tower, a beach bar, daybeds | `psfx_` | `City/Paradise/SurfLagoon` |  | done |
| 553 | `par_lazy_rivers` | Lazy rivers that loop round the absurd apartment towers' pool decks: a winding channel with bridges, floating tubes, a swim-up bar, palms | `plrx_` | `City/Paradise/LazyRivers` |  | done |
| 554 | `par_canal_gondolas` | Vegas-style canal walks on the east pad canals: painted gondolas at landing steps, striped mooring poles, bridges, cafe tables at the water | `pcgx_` | `City/Paradise/CanalGondolas` |  | done |
| 555 | `par_luxury_boulevard` | A Rodeo Drive-style luxury shopping boulevard in Uptown: palm-lined median, glass shopfronts with invented names, awnings, valet stands, flower planters | `plbx_` | `City/Paradise/LuxuryBoulevard` |  | done |
| 556 | `par_rooftop_tavernas` | Athens-style rooftop tavernas on the hill edges: whitewashed walls, blue shutters, vine pergolas, long tables, string lights, views over the bay | `prtx_` | `City/Paradise/RooftopTavernas` |  | done |
| 557 | `par_yacht_club` | A yacht club on the marina: a clubhouse with a wraparound deck, a burgee mast, a dock bar, sun loungers, tenders tied at the floats | `pycx_` | `City/Paradise/YachtClub` |  | done |
| 558 | `par_karaoke_lounges` | Karaoke and party lounges on the Strip and in the Neon District: neon fronts, private booth rooms seen through glass, a small stage, a cocktail bar | `pkrx_` | `City/Paradise/KaraokeLounges` |  | done |
| 559 | `par_bowling_lanes` | Boutique bowling lounges in ring 2: eight lanes, a lounge bar, sofas behind the lanes, a games corner, a patio | `pbwlx_` | `City/Paradise/BowlingLanes` |  | done |
| 560 | `par_comedy_clubs` | Comedy clubs in the Music and Arts districts: a brick-backed stage, a mic stand, cabaret tables, a marquee sign, a lobby bar | `pcmx_` | `City/Paradise/ComedyClubs` |  | done |
| 561 | `par_wine_terraces` | Vineyard wine terraces on the outskirts' slopes: rows of vines, a tasting room, a stone terrace with long tables and umbrellas, barrels | `pwnx_` | `City/Paradise/WineTerraces` |  | done |
| 562 | `par_beach_fire_pits` | Beach fire-pit circles on every beach: sunken stone rings, low sofas round them, driftwood-look benches, lanterns, a drinks cart | `pbfpx_` | `City/Paradise/BeachFirePits` |  | done |
| 563 | `par_floating_cinema` | A floating cinema on the bay: a screen on a barge, small floating pods with daybeds, a dockside snack bar, string lights | `pfcx_` | `City/Paradise/FloatingCinema` |  | done |
| 564 | `par_sculpture_parks` | Sculpture parks in the big parks: abstract steel and stone pieces on plinths, gravel paths, benches, uplights, a small cafe kiosk | `pspx_` | `City/Paradise/SculptureParks` |  | done |
| 565 | `par_dog_parks` | Dog parks in the neighbourhoods: fenced lawns, agility hoops and ramps, water fountains, shade trees, benches, a coffee window | `pdgx_` | `City/Paradise/DogParks` |  | done |
| 566 | `par_stargazing_decks` | Stargazing decks on the high hills: a wide timber deck, reclining loungers, telescopes on stands, low path lights, a small bar | `psgx_` | `City/Paradise/StargazingDecks` |  | done |
| 567 | `par_chess_plazas` | Chess and games plazas in the old town squares: stone tables with boards, a giant chess set, shade trees, cafe seating, lamps | `pchx_` | `City/Paradise/ChessPlazas` |  | done |
| 568 | `par_bike_trails` | Bike and scooter trails along the shoreline and the River Walk: a coloured path, rental racks, water stops, rest benches, lights | `pbtx_` | `City/Paradise/BikeTrails` |  | done |
| 569 | `par_outrigger_beach` | Hawaii-style outrigger beach: outrigger canoes on the sand, a paddle hut, a lei stand, palms, a shave-ice kiosk, tiki torches | `porx_` | `City/Paradise/OutriggerBeach` |  | done |
| 570 | `fix_rw_bridge_palms` | rw_banks.py road bridge: the PC run found it blocked by `bay_shore_palms` (one instanced actor with every shore palm). Clear just the palm instances on the bridge and ramp spot, then build (hand in `fix_rw_banks.py`) | `rwb_` | `none (script fix)` |  | open |
| 571 | `fix_enterable_trees` | city_enterable.py: the PC run found B-N1's tower blocked by a plaza tree and B-S1's by a traffic-island tree. Clear trees only from each tower and forecourt box, then build (hand in `fix_city_enterable.py`) | `entx_` | `none (script fix)` |  | done (moved over city_enterable.py, #858; the PC re-runs it) |
| 572 | `fix_cl_palms_own` | cl_palms.py still wraps 0 harbor palms after #769: the own-palm check fails, so every palm blocks its own wrap. Find out why from the log and fix it (hand in `fix_cl_palms.py`) | `cl235x_` | `none (script fix)` |  | done (moved over cl_palms.py, includes #769's rect fix; the PC re-runs it) |
| 573 | `par_slide_towers` | Absurd water-slide towers on the apartment towers: tube slides spiralling from a roof deck down into the podium pools, a launch cabin, a splash pool, lifeguard chairs | `pstx_` | `City/Paradise/SlideTowers` |  | failed (claim only), requeued as #1091 |
| 574 | `par_podium_beaches` | Private man-made beaches on the apartment podiums: white sand, a shallow lagoon pool with a gentle wave edge, cabanas, palms, a pool bar | `ppbx_` | `City/Paradise/PodiumBeaches` |  | failed (claim only), requeued as #1084 |
| 575 | `par_souks` | Dubai-style covered souks in the market districts: arcades under carved screens, brass lanterns, spice and fabric stalls with invented names, a tea corner | `psqx_` | `City/Paradise/Souks` |  | done |
| 576 | `par_desert_camps` | Desert camp lounges on the dry outskirts slopes: low tents with open sides, rugs and floor cushions, fire bowls, lanterns, a dune viewing deck | `pdcx_` | `City/Paradise/DesertCamps` |  | failed (claim only), requeued as #1074 |
| 577 | `par_festival_grounds` | A music festival ground in ring 3: a big main stage with a light rig, a lawn, a second tent stage, food and drink rows, a lit entrance arch | `pfgx_` | `City/Paradise/FestivalGrounds` |  | done |
| 578 | `par_roman_baths` | Open-air Roman-style baths in the wellness areas: colonnades round warm pools, mosaic floors, marble loungers, steam rising, a juice bar | `prbx_` | `City/Paradise/RomanBaths` |  | done |
| 579 | `par_palm_courtyards` | Miami-style palm courtyards inside the Strip and Uptown blocks: a tiled fountain, palms in planters, bistro tables, a cocktail window, pastel walls | `ppcx_` | `City/Paradise/PalmCourtyards` |  | done |
| 580 | `par_sky_gardens` | Hanging sky gardens on downtown tower terraces: tiered planters spilling greenery, trees in big pots, glass rails, lounge seats, a small bar | `psgdx_` | `City/Paradise/SkyGardens` |  | done |
| 581 | `par_lagoon_villas` | Overwater villas on a calm bay lagoon: thatch-roofed huts on stilts along a curving boardwalk, each with a deck, a ladder and a plunge pool | `plvx_` | `City/Paradise/LagoonVillas` |  | done |
| 582 | `par_food_halls` | Open-sided food halls in ring 2: a steel and glass shed, counters with invented names, long shared tables, a central bar, string lights, a terrace | `pfhx_` | `City/Paradise/FoodHalls` |  | done |
| 583 | `par_cabana_rows` | Cabana rows round the biggest resort and apartment pools: white cabanas with curtains, daybeds, ceiling fans, a service bar, palms | `pcrx_` | `City/Paradise/CabanaRows` |  | done |
| 584 | `par_street_cafes` | Paris-style street cafes along the boulevards: awnings, small round tables and woven chairs facing the street, planters, heaters, menus on stands | `pscfx_` | `City/Paradise/StreetCafes` |  | done |
| 585 | `par_lantern_walks` | Lantern walks along the canals and the River Walk: paper and glass lanterns strung between posts, small bridges, benches, a tea stall | `plwx_` | `City/Paradise/LanternWalks` |  | done |
| 586 | `par_tennis_clubs` | Tennis clubs in the estates and ring 3: lit hard and clay courts, a white clubhouse with a terrace bar, seating along the courts | `ptcx_` | `City/Paradise/TennisClubs` |  | done |
| 587 | `par_driving_range` | A golf driving range and lounge on the outskirts: a two-level hitting deck with bays, a target field, a rooftop bar, lights | `pdrx_` | `City/Paradise/DrivingRange` |  | done |
| 588 | `par_kite_beach` | A kite and windsurf beach on the far coast: rigging lawn, board racks, a gear shack, a beach bar, flags | `pkbx_` | `City/Paradise/KiteBeach` |  | done |
| 589 | `par_rooftop_tracks` | Rooftop running tracks and fitness decks on wide ring 2 roofs: a lane-marked loop, an outdoor gym corner, a juice bar, glass rails | `prkx_` | `City/Paradise/RooftopTracks` |  | done |
| 590 | `par_cocktail_gardens` | Garden cocktail bars in the park edges: a glasshouse bar, hedged lawn rooms with lounge sets, fairy lights in the trees, a fountain | `pcgdx_` | `City/Paradise/CocktailGardens` |  | done |
| 591 | `par_helipad_lounges` | Helipad sky lounges on a few downtown tower roofs: the H pad marking, a glass-walled lounge beside it, loungers, wind screens, lights | `phpx_` | `City/Paradise/HelipadLounges` |  | done |
| 592 | `par_cliff_pools` | Infinity-edge cliff pools on the hills facing the bay: a pool whose edge drops away, a stone deck, loungers, a pool bar, lights in the water | `pcpx_` | `City/Paradise/CliffPools` |  | done |
| 593 | `pass_par_jazz_clubs` | Photoreal pass on par_jazz_clubs.py (job 550) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pjzx_` | `City/Paradise/JazzClubs` |  | done |
| 594 | `pass_par_tiki_bars` | Photoreal pass on par_tiki_bars.py (job 551) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `ptkx_` | `City/Paradise/TikiBars` |  | dropped (no review passes, Ryan Dec 14) |
| 595 | `pass_par_surf_lagoon` | Photoreal pass on par_surf_lagoon.py (job 552) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `psfx_` | `City/Paradise/SurfLagoon` |  | dropped (no review passes, Ryan Dec 14) |
| 596 | `pass_par_lazy_rivers` | Photoreal pass on par_lazy_rivers.py (job 553) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `plrx_` | `City/Paradise/LazyRivers` |  | done |
| 597 | `pass_par_canal_gondolas` | Photoreal pass on par_canal_gondolas.py (job 554) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pcgx_` | `City/Paradise/CanalGondolas` |  | done |
| 598 | `pass_par_luxury_boulevard` | Photoreal pass on par_luxury_boulevard.py (job 555) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `plbx_` | `City/Paradise/LuxuryBoulevard` |  | done |
| 599 | `pass_par_rooftop_tavernas` | Photoreal pass on par_rooftop_tavernas.py (job 556) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `prtx_` | `City/Paradise/RooftopTavernas` |  | dropped (no review passes, Ryan Dec 14) |
| 600 | `pass_par_yacht_club` | Photoreal pass on par_yacht_club.py (job 557) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pycx_` | `City/Paradise/YachtClub` |  | dropped (no review passes, Ryan Dec 14) |
| 601 | `pass_par_karaoke_lounges` | Photoreal pass on par_karaoke_lounges.py (job 558) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pkrx_` | `City/Paradise/KaraokeLounges` |  | dropped (no review passes, Ryan Dec 14) |
| 602 | `pass_par_bowling_lanes` | Photoreal pass on par_bowling_lanes.py (job 559) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pbwlx_` | `City/Paradise/BowlingLanes` |  | done |
| 603 | `pass_par_comedy_clubs` | Photoreal pass on par_comedy_clubs.py (job 560) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pcmx_` | `City/Paradise/ComedyClubs` |  | done |
| 604 | `pass_par_wine_terraces` | Photoreal pass on par_wine_terraces.py (job 561) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pwnx_` | `City/Paradise/WineTerraces` |  | done |
| 605 | `pass_par_beach_fire_pits` | Photoreal pass on par_beach_fire_pits.py (job 562) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pbfpx_` | `City/Paradise/BeachFirePits` |  | done |
| 606 | `pass_par_floating_cinema` | Photoreal pass on par_floating_cinema.py (job 563) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pfcx_` | `City/Paradise/FloatingCinema` |  | done |
| 607 | `pass_par_sculpture_parks` | Photoreal pass on par_sculpture_parks.py (job 564) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pspx_` | `City/Paradise/SculptureParks` |  | done |
| 608 | `pass_par_dog_parks` | Photoreal pass on par_dog_parks.py (job 565) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pdgx_` | `City/Paradise/DogParks` |  | dropped (no review passes, Ryan Dec 14) |
| 609 | `pass_par_stargazing_decks` | Photoreal pass on par_stargazing_decks.py (job 566) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `psgx_` | `City/Paradise/StargazingDecks` |  | done |
| 610 | `pass_par_chess_plazas` | Photoreal pass on par_chess_plazas.py (job 567) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pchx_` | `City/Paradise/ChessPlazas` |  | done |
| 611 | `pass_par_bike_trails` | Photoreal pass on par_bike_trails.py (job 568) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pbtx_` | `City/Paradise/BikeTrails` |  | dropped (no review passes, Ryan Dec 14) |
| 612 | `pass_par_outrigger_beach` | Photoreal pass on par_outrigger_beach.py (job 569) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `porx_` | `City/Paradise/OutriggerBeach` |  | done |
| 613 | `pass_par_souks` | Photoreal pass on par_souks.py (job 575) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `psqx_` | `City/Paradise/Souks` |  | done |
| 614 | `pass_par_festival_grounds` | Photoreal pass on par_festival_grounds.py (job 577) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pfgx_` | `City/Paradise/FestivalGrounds` |  | done |
| 615 | `pass_par_roman_baths` | Photoreal pass on par_roman_baths.py (job 578) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `prbx_` | `City/Paradise/RomanBaths` |  | dropped (no review passes, Ryan Dec 14) |
| 616 | `pass_par_palm_courtyards` | Photoreal pass on par_palm_courtyards.py (job 579) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `ppcx_` | `City/Paradise/PalmCourtyards` |  | done |
| 617 | `pass_par_sky_gardens` | Photoreal pass on par_sky_gardens.py (job 580) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script   | `psgdx_` | `City/Paradise/SkyGardens` |  | done |
| 618 | `pass_par_lagoon_villas` | Photoreal pass on par_lagoon_villas.py (job 581) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `plvx_` | `City/Paradise/LagoonVillas` |  | dropped (no review passes, Ryan Dec 14) |
| 619 | `pass_par_food_halls` | Photoreal pass on par_food_halls.py (job 582) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pfhx_` | `City/Paradise/FoodHalls` |  | done |
| 620 | `pass_par_cabana_rows` | Photoreal pass on par_cabana_rows.py (job 583) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pcrx_` | `City/Paradise/CabanaRows` |  | dropped (no review passes, Ryan Dec 14) |
| 621 | `pass_par_street_cafes` | Photoreal pass on par_street_cafes.py (job 584) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pscfx_` | `City/Paradise/StreetCafes` |  | done |
| 622 | `pass_par_lantern_walks` | Photoreal pass on par_lantern_walks.py (job 585) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script   | `plwx_` | `City/Paradise/LanternWalks` |  | done |
| 623 | `pass_par_tennis_clubs` | Photoreal pass on par_tennis_clubs.py (job 586) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `ptcx_` | `City/Paradise/TennisClubs` |  | done |
| 624 | `pass_par_driving_range` | Photoreal pass on par_driving_range.py (job 587) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pdrx_` | `City/Paradise/DrivingRange` |  | dropped (no review passes, Ryan Dec 14) |
| 625 | `pass_par_kite_beach` | Photoreal pass on par_kite_beach.py (job 588) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pkbx_` | `City/Paradise/KiteBeach` |  | done |
| 626 | `pass_par_rooftop_tracks` | Photoreal pass on par_rooftop_tracks.py (job 589) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script   | `prkx_` | `City/Paradise/RooftopTracks` |  | done |
| 627 | `pass_par_cocktail_gardens` | Photoreal pass on par_cocktail_gardens.py (job 590) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pcgdx_` | `City/Paradise/CocktailGardens` |  | done |
| 628 | `pass_par_helipad_lounges` | Photoreal pass on par_helipad_lounges.py (job 591) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script   | `phpx_` | `City/Paradise/HelipadLounges` |  | done |
| 629 | `pass_par_cliff_pools` | Photoreal pass on par_cliff_pools.py (job 592) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script   | `pcpx_` | `City/Paradise/CliffPools` |  | done |
| 630 | `par_infinity_pools` | Rooftop infinity pools on the hotel and apartment towers: a glass-edged pool that looks like it spills into the sky, a swim-up bar, daybeds, glass balustrades, underwater lights | `pinfx_` | `City/Paradise/InfinityPools` |  | done |
| 631 | `par_aquarium_bars` | Aquarium lounges on the waterfront: a floor-to-ceiling glass tank wall with fish and coral, blue-lit booths, a curved bar, a terrace on the water | `paqbx_` | `City/Paradise/AquariumBars` |  | done |
| 632 | `par_ferris_wheel` | An observation wheel on the pier: a tall steel wheel with closed glass cabins, LED rim lights, a boarding platform, a queue garden and a snack kiosk | `pfwx_` | `City/Paradise/FerrisWheel` |  | done |
| 633 | `par_hot_springs` | Terraced hot springs on the hills: stepped stone pools with steam, timber changing huts, a tea bar, lanterns on paths, bay views | `phspx_` | `City/Paradise/HotSprings` |  | open |
| 634 | `par_treehouse_bars` | Treehouse bars in the big parks: timber decks up in the trees, rope bridges between them, a spiral stair, string lights, a bar in each house | `pthx_` | `City/Paradise/TreehouseBars` |  | done |
| 635 | `par_rooftop_dj_decks` | Rooftop clubs on the Strip and the Neon District: a raised DJ booth, a lit dance floor, lounge sofas, a long bar, glass windbreaks, beam lights | `pdjx_` | `City/Paradise/RooftopDJ` |  | done |
| 636 | `par_marina_boardwalk` | A timber boardwalk round the Marina: shop kiosks, ice cream and juice carts, benches, lamp posts with festoons, railings over the water | `pmbwx_` | `City/Paradise/MarinaBoardwalk` |  | done |
| 637 | `par_wave_pools` | Wave-pool beaches in the apartment podiums (rideable): a sloped sand beach into a wave pool, a wave machine house, lifeguard towers, cabanas, a beach bar | `pwvx_` | `City/Paradise/WavePools` |  | done |
| 638 | `par_cabana_islands` | Floating cabana islands in the lagoons and lakes: round decks with shaded cabanas, a footbridge or boat dock to each, loungers, a floating bar | `pcix_` | `City/Paradise/CabanaIslands` |  | done |
| 639 | `par_sunset_piers` | Sunset piers on the west-facing shores: a long timber pier, benches, lamp posts, a round platform at the end with a small bar | `pspix_` | `City/Paradise/SunsetPiers` |  | done |
| 640 | `par_garden_mazes` | Hedge mazes in the estates and parks: tall clipped hedges, a fountain at the centre, gravel paths, benches, a viewing tower at the edge | `pgmzx_` | `City/Paradise/GardenMazes` |  | done |
| 641 | `par_open_air_theaters` | Small open-air theaters in the hill parks and Old Town: stone tiered seats in a half-circle, a stage with a backdrop wall, lanterns, a bar at the back | `poatx_` | `City/Paradise/OpenAirTheaters` |  | done |
| 642 | `par_skybridge_lounges` | Glass skybridges between paired towers downtown and on the Strip: an enclosed bridge with a lounge, a bar, sofas and a glass floor panel | `pgsbx_` | `City/Paradise/SkybridgeLounges` |  | done |
| 643 | `par_ice_bars` | Ice bars in the Neon District and Uptown: a cold room with ice-block walls, an ice bar counter, blue lighting, fur-throw benches, a warm lobby | `picbx_` | `City/Paradise/IceBars` |  | done |
| 644 | `par_rooftop_hot_tubs` | Hot tubs on the apartment roofs: round sunken tubs, timber decks, glass balustrades, fire tables, loungers, planters | `prhtx_` | `City/Paradise/RooftopHotTubs` |  | done |
| 645 | `par_fountain_lakes` | Show fountain lakes on the Strip: a big shallow lake with rows of jet nozzles and lights, a viewing promenade, benches and lamp posts round it | `pfnsx_` | `City/Paradise/FountainLakes` |  | done |
| 646 | `par_surf_shacks` | Surf rental shacks on the beaches: a timber shack with boards in racks, a wetsuit rail, a shower post, a juice window, a shade deck | `psrfx_` | `City/Paradise/SurfShacks` |  | done |
| 647 | `par_whiskey_lounges` | Whiskey and cocktail lounges in Old Town and the bougie districts: a back-lit bottle wall, leather club chairs, a long bar, low lamps, a fireplace | `pwkx_` | `City/Paradise/WhiskeyLounges` |  | done |
| 648 | `par_grotto_pools` | Grotto pools at the resorts: a rock cave with a pool inside, a waterfall over the mouth, a swim-through, a bar in the grotto, warm lights | `pgrtx_` | `City/Paradise/GrottoPools` |  | done |
| 649 | `par_boat_bars` | Floating boat bars moored along the River Walk and the canals: a barge with a deck bar, stools, shade sails, string lights, a gangway | `pboax_` | `City/Paradise/BoatBars` |  | done |
| 650 | `par_beer_gardens` | Beer gardens in Old Town and the hill parks: long timber tables under chestnut-style trees, a bar hut, festoon lights, a gravel yard, a small band stage | `pbgdx_` | `City/Paradise/BeerGardens` |  | done |
| 651 | `par_ziplines` | Ziplines across the hill parks and over a lagoon: launch towers with stairs, steel cables, landing decks, safety nets, a gear hut | `pzipx_` | `City/Paradise/Ziplines` |  | open |
| 652 | `par_hammock_bars` | Hammock bars on the beaches: palm posts strung with hammocks, a thatched bar, low tables, lanterns, a sand path to the water | `phbsx_` | `City/Paradise/HammockBars` |  | done |
| 653 | `par_river_beaches` | Town beaches along the River Walk: sand banks with steps into the water, umbrellas, loungers, a kiosk, lifeguard chair | `prvrx_` | `City/Paradise/RiverBeaches` |  | done |
| 654 | `par_carousels` | Carousels on the piers and plazas: a domed carousel with horses and benches, mirrored centre, bulb lights, a ticket booth | `pcarx_` | `City/Paradise/Carousels` |  | done |
| 655 | `par_sky_lounges` | Sky lounges on the top floors of the tallest towers on the Strip and downtown: glass walls, a bar, lounge sofas, a telescope deck, warm lights | `pobsx_` | `City/Paradise/SkyLounges` |  | done |
| 656 | `par_day_spas` | Day spas in the resort and wellness districts: a courtyard with a plunge pool, treatment cabanas, a steam house, reflecting pools, palms | `pspax_` | `City/Paradise/DaySpas` |  | done |
| 657 | `par_glow_golf` | Glow-in-the-dark mini golf halls in the Neon District: black-lit holes with neon props, a lounge bar, arcade corner | `pgldx_` | `City/Paradise/GlowGolf` |  | done |
| 658 | `par_bike_parks` | Pump-track bike parks on the outskirts: dirt rollers and berms, a start ramp, a bike hut, benches and shade sails | `pbkpx_` | `City/Paradise/BikeParks` |  | done |
| 659 | `par_snow_dome` | An indoor snow dome on the Strip (rideable): a huge glazed shed with a ski slope, a chair lift, a snow park, a lodge bar at the bottom | `psnox_` | `City/Paradise/SnowDome` |  | done |
| 660 | `par_boardwalk_rides` | A boardwalk ride strip on the east beach (rideable): a small roller coaster, a swing ride, a drop tower, game stalls, a candy kiosk | `pbrdx_` | `City/Paradise/BoardwalkRides` |  | done |
| 661 | `par_piano_bars` | Dueling piano bars on the Strip: two grand pianos on a stage, a horseshoe bar, booths, neon signs with invented names | `ppnox_` | `City/Paradise/PianoBars` |  | done |
| 662 | `par_street_art_alleys` | Street-art alleys in the Arts District and Old Town: murals on walls, festoon lights over the lane, cafe tables, planters, a small gallery | `pstrx_` | `City/Paradise/StreetArtAlleys` |  | done |
| 663 | `par_cliff_clubs` | Cliff beach clubs on the hill shores: decks stepped down the cliff, a pool, cabanas, a DJ booth, stairs to a cove | `pclbx_` | `City/Paradise/CliffClubs` |  | done |
| 664 | `par_farmers_markets` | Weekend farmers markets in the plazas: striped stalls with produce crates, a flower stand, a juice cart, picnic tables | `pmrkx_` | `City/Paradise/FarmersMarkets` |  | done |
| 665 | `par_float_spas` | Floating spa decks in the lagoons: timber platforms with hot tubs, saunas, cold plunges, loungers, a boardwalk to shore | `pfltx_` | `City/Paradise/FloatSpas` |  | done |
| 666 | `par_cave_bars` | Cave bars cut into the hills: a stone-arched entrance, a vaulted cave lounge, candle niches, a long bar, a terrace outside | `pcavx_` | `City/Paradise/CaveBars` |  | done |
| 667 | `par_swim_up_suites` | Swim-up suites at the resorts: ground-floor rooms with private terraces that step straight into a long winding pool, loungers, palms | `pswpx_` | `City/Paradise/SwimUpSuites` |  | done |
| 668 | `par_zen_gardens` | Zen gardens in the estates and the wellness district: raked gravel, stones, a koi pond with a bridge, a tea house, maples and bamboo | `pzenx_` | `City/Paradise/ZenGardens` |  | done |
| 669 | `par_rooftop_yoga` | Rooftop yoga and fitness decks on apartment towers: timber decks with mats, a shade pergola, a juice bar, planters, glass balustrades | `pyogx_` | `City/Paradise/RooftopYoga` |  | done |
| 670 | `pass_par_infinity_pools` | Photoreal pass on par_infinity_pools.py (job 630) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pinfx_` | `City/Paradise/InfinityPools` |  | done |
| 671 | `pass_par_aquarium_bars` | Photoreal pass on par_aquarium_bars.py (job 631) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `paqbx_` | `City/Paradise/AquariumBars` |  | done |
| 672 | `pass_par_ferris_wheel` | Photoreal pass on par_ferris_wheel.py (job 632) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script   | `pfwx_` | `City/Paradise/FerrisWheel` |  | done |
| 673 | `pass_par_treehouse_bars` | Photoreal pass on par_treehouse_bars.py (job 634) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script   | `pthx_` | `City/Paradise/TreehouseBars` |  | done |
| 674 | `pass_par_rooftop_dj_decks` | Photoreal pass on par_rooftop_dj_decks.py (job 635) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script   | `pdjx_` | `City/Paradise/RooftopDJ` |  | done |
| 675 | `pass_par_marina_boardwalk` | Photoreal pass on par_marina_boardwalk.py (job 636) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script   | `pmbwx_` | `City/Paradise/MarinaBoardwalk` |  | done |
| 676 | `pass_par_wave_pools` | Photoreal pass on par_wave_pools.py (job 637) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script   | `pwvx_` | `City/Paradise/WavePools` |  | done |
| 677 | `pass_par_cabana_islands` | Photoreal pass on par_cabana_islands.py (job 638) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pcix_` | `City/Paradise/CabanaIslands` |  | done |
| 678 | `pass_par_sunset_piers` | Photoreal pass on par_sunset_piers.py (job 639) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script   | `pspix_` | `City/Paradise/SunsetPiers` |  | done |
| 679 | `pass_par_garden_mazes` | Photoreal pass on par_garden_mazes.py (job 640) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pgmzx_` | `City/Paradise/GardenMazes` |  | dropped (no review passes, Ryan Dec 14) |
| 680 | `pass_par_open_air_theaters` | Photoreal pass on par_open_air_theaters.py (job 641) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `poatx_` | `City/Paradise/OpenAirTheaters` |  | done |
| 681 | `pass_par_skybridge_lounges` | Photoreal pass on par_skybridge_lounges.py (job 642) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script   | `pgsbx_` | `City/Paradise/SkybridgeLounges` |  | done |
| 682 | `pass_par_ice_bars` | Photoreal pass on par_ice_bars.py (job 643) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `picbx_` | `City/Paradise/IceBars` |  | done |
| 683 | `pass_par_rooftop_hot_tubs` | Photoreal pass on par_rooftop_hot_tubs.py (job 644) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script   | `prhtx_` | `City/Paradise/RooftopHotTubs` |  | done |
| 684 | `pass_par_fountain_lakes` | Photoreal pass on par_fountain_lakes.py (job 645) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pfnsx_` | `City/Paradise/FountainLakes` |  | done |
| 685 | `pass_par_surf_shacks` | Photoreal pass on par_surf_shacks.py (job 646) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `psrfx_` | `City/Paradise/SurfShacks` |  | done |
| 686 | `pass_par_whiskey_lounges` | Photoreal pass on par_whiskey_lounges.py (job 647) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pwkx_` | `City/Paradise/WhiskeyLounges` |  | done |
| 687 | `pass_par_grotto_pools` | Photoreal pass on par_grotto_pools.py (job 648) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pgrtx_` | `City/Paradise/GrottoPools` |  | done |
| 688 | `pass_par_boat_bars` | Photoreal pass on par_boat_bars.py (job 649) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pboax_` | `City/Paradise/BoatBars` |  | dropped (no review passes, Ryan Dec 14) |
| 689 | `pass_par_beer_gardens` | Photoreal pass on par_beer_gardens.py (job 650) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pbgdx_` | `City/Paradise/BeerGardens` |  | dropped (no review passes, Ryan Dec 14) |
| 690 | `pass_par_hammock_bars` | Photoreal pass on par_hammock_bars.py (job 652) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `phbsx_` | `City/Paradise/HammockBars` |  | dropped (no review passes, Ryan Dec 14) |
| 691 | `pass_par_carousels` | Photoreal pass on par_carousels.py (job 654) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pcarx_` | `City/Paradise/Carousels` |  | dropped (no review passes, Ryan Dec 14) |
| 692 | `pass_par_sky_lounges` | Photoreal pass on par_sky_lounges.py (job 655) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pobsx_` | `City/Paradise/SkyLounges` |  | dropped (no review passes, Ryan Dec 14) |
| 693 | `pass_par_day_spas` | Photoreal pass on par_day_spas.py (job 656) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pspax_` | `City/Paradise/DaySpas` |  | dropped (no review passes, Ryan Dec 14) |
| 694 | `pass_par_glow_golf` | Photoreal pass on par_glow_golf.py (job 657) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pgldx_` | `City/Paradise/GlowGolf` |  | dropped (no review passes, Ryan Dec 14) |
| 695 | `pass_par_boardwalk_rides` | Photoreal pass on par_boardwalk_rides.py (job 660) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pbrdx_` | `City/Paradise/BoardwalkRides` |  | dropped (no review passes, Ryan Dec 14) |
| 696 | `pass_par_piano_bars` | Photoreal pass on par_piano_bars.py (job 661) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `ppnox_` | `City/Paradise/PianoBars` |  | dropped (no review passes, Ryan Dec 14) |
| 697 | `par_moonlit_cinemas` | Drive-in style moonlit cinemas on the beaches: a big screen on the sand, beanbags and loungers in rows, a popcorn hut, string lights | `pmnsx_` | `City/Paradise/MoonlitCinemas` |  | done |
| 698 | `par_cobble_bistros` | Cobbled bistro lanes in Old Town: narrow lanes with cafe tables, flower boxes on windows, lanterns, awnings, a small fountain square | `pcblx_` | `City/Paradise/CobbleBistros` |  | done |
| 699 | `par_belt_walks` | Elevated green walks over the city blocks (like a high line): a planted walkway on steel legs, benches, lookouts, a kiosk at each stair | `pbltx_` | `City/Paradise/BeltWalks` |  | done |
| 700 | `par_jungle_trails` | Jungle trails in the lush parks: winding paths under dense palms and ferns, a rope bridge, a waterfall pool, a hidden bar hut | `pjngx_` | `City/Paradise/JungleTrails` |  | done |
| 701 | `par_cosmo_lounges` | Space-themed cocktail lounges in the Neon District: domed ceilings with star lights, curved white booths, a glowing bar, a telescope window | `pcsmx_` | `City/Paradise/CosmoLounges` |  | done |
| 702 | `par_reef_snorkel` | Snorkel reefs off the resort beaches (swimmable): a shallow lagoon with coral shapes, a floating platform, a gear hut, marker buoys | `prfrx_` | `City/Paradise/ReefSnorkel` |  | done |
| 703 | `par_canopy_bars` | Canopy bars on rooftops downtown: a deep pergola covered in vines and lanterns, a central bar, banquettes, glass balustrades | `pcanx_` | `City/Paradise/CanopyBars` |  | done |
| 704 | `par_sun_decks` | Sun decks on the ship channel slopes: timber decks stepped down the slope, loungers, parasols, a bar shed, views across the water | `psunx_` | `City/Paradise/SunDecks` |  | done |
| 705 | `par_water_taxis_stops` | Water-taxi lounges at each taxi stop: a covered pontoon with seats, a coffee window, planters, lamp posts and a map board | `pwtsx_` | `City/Paradise/WaterTaxiLounges` |  | done |
| 706 | `par_night_gardens` | Night gardens in the estates: lit pathways, glowing planters, a reflecting pool with floating lights, benches, a tea pavilion | `pnghx_` | `City/Paradise/NightGardens` |  | done |
| 707 | `par_lagoon_slides` | Lagoon slide platforms (rideable): a tall timber platform at a lagoon edge with two tube slides into the water, a ladder, a lifeguard chair | `plgnx_` | `City/Paradise/LagoonSlides` |  | done |
| 708 | `par_vineyard_hills` | A vineyard on the far hills: rows of vines on terraces, a tasting house with a terrace, a barrel shed, olive trees on the paths | `pvntx_` | `City/Paradise/VineyardHills` |  | done |
| 709 | `par_parisian_squares` | Parisian-style squares in Uptown: a central fountain, clipped plane trees, cafe chairs, kiosks, iron lamp posts, a carousel spot left open | `pprsx_` | `City/Paradise/ParisianSquares` |  | done |
| 710 | `par_marina_restaurants` | Waterfront restaurants on the Marina: glass pavilions on the quay, terraces over the water, white tablecloths, lanterns, a boat dock | `pmrsx_` | `City/Paradise/MarinaRestaurants` |  | done |
| 711 | `par_bamboo_bars` | Bamboo bars on the lagoon shores: woven bamboo pavilions, a round bar, hanging lamps, low cushions, a sand floor | `pbmbx_` | `City/Paradise/BambooBars` |  | done |
| 712 | `par_chateau_hotels` | Chateau-style boutique hotels on the estates' edge: a stone house with a courtyard pool, a terrace restaurant, clipped gardens | `pchtx_` | `City/Paradise/ChateauHotels` |  | done |
| 713 | `par_gallery_rooftops` | Gallery rooftops in the Arts District: sculpture decks, a glass pavilion gallery, a bar, lounge seating, lit plinths | `pglrx_` | `City/Paradise/GalleryRooftops` |  | done |
| 714 | `par_salsa_halls` | Salsa and dance halls in Old Town: a wooden dance floor, a live band stage, a bar, booths, ceiling fans, a street-side terrace | `psalx_` | `City/Paradise/SalsaHalls` |  | done |
| 715 | `par_links_lounges` | A seaside golf course clubhouse on the outskirts: a clubhouse with a terrace bar, a putting green, a few links holes along the shore | `plnkx_` | `City/Paradise/LinksLounges` |  | done |
| 716 | `par_tiki_huts_islands` | Tiki-hut islets in the bay off the resort beaches: small sand islets with a tiki hut bar, palms, hammocks, a boat dock | `ptkhx_` | `City/Paradise/TikiIslets` |  | done |
| 717 | `pass_par_street_art_alleys` | Photoreal pass on par_street_art_alleys.py (job 662) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pstrx_` | `City/Paradise/StreetArtAlleys` |  | dropped (no review passes, Ryan Dec 14) |
| 718 | `pass_par_cliff_clubs` | Photoreal pass on par_cliff_clubs.py (job 663) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pclbx_` | `City/Paradise/CliffClubs` |  | dropped (no review passes, Ryan Dec 14) |
| 719 | `pass_par_farmers_markets` | Photoreal pass on par_farmers_markets.py (job 664) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pmrkx_` | `City/Paradise/FarmersMarkets` |  | dropped (no review passes, Ryan Dec 14) |
| 720 | `pass_par_float_spas` | Photoreal pass on par_float_spas.py (job 665) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pfltx_` | `City/Paradise/FloatSpas` |  | dropped (no review passes, Ryan Dec 14) |
| 721 | `pass_par_cave_bars` | Photoreal pass on par_cave_bars.py (job 666) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pcavx_` | `City/Paradise/CaveBars` |  | dropped (no review passes, Ryan Dec 14) |
| 722 | `pass_par_swim_up_suites` | Photoreal pass on par_swim_up_suites.py (job 667) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pswpx_` | `City/Paradise/SwimUpSuites` |  | dropped (no review passes, Ryan Dec 14) |
| 723 | `pass_par_zen_gardens` | Photoreal pass on par_zen_gardens.py (job 668) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pzenx_` | `City/Paradise/ZenGardens` |  | dropped (no review passes, Ryan Dec 14) |
| 724 | `pass_par_rooftop_yoga` | Photoreal pass on par_rooftop_yoga.py (job 669) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pyogx_` | `City/Paradise/RooftopYoga` |  | dropped (no review passes, Ryan Dec 14) |
| 725 | `pass_par_moonlit_cinemas` | Photoreal pass on par_moonlit_cinemas.py (job 697) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pmnsx_` | `City/Paradise/MoonlitCinemas` |  | dropped (no review passes, Ryan Dec 14) |
| 726 | `pass_par_cobble_bistros` | Photoreal pass on par_cobble_bistros.py (job 698) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pcblx_` | `City/Paradise/CobbleBistros` |  | dropped (no review passes, Ryan Dec 14) |
| 727 | `pass_par_belt_walks` | Photoreal pass on par_belt_walks.py (job 699) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pbltx_` | `City/Paradise/BeltWalks` |  | dropped (no review passes, Ryan Dec 14) |
| 728 | `pass_par_jungle_trails` | Photoreal pass on par_jungle_trails.py (job 700) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pjngx_` | `City/Paradise/JungleTrails` |  | dropped (no review passes, Ryan Dec 14) |
| 729 | `pass_par_cosmo_lounges` | Photoreal pass on par_cosmo_lounges.py (job 701) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pcsmx_` | `City/Paradise/CosmoLounges` |  | dropped (no review passes, Ryan Dec 14) |
| 730 | `pass_par_reef_snorkel` | Photoreal pass on par_reef_snorkel.py (job 702) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `prfrx_` | `City/Paradise/ReefSnorkel` |  | dropped (no review passes, Ryan Dec 14) |
| 731 | `pass_par_canopy_bars` | Photoreal pass on par_canopy_bars.py (job 703) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pcanx_` | `City/Paradise/CanopyBars` |  | dropped (no review passes, Ryan Dec 14) |
| 732 | `pass_par_sun_decks` | Photoreal pass on par_sun_decks.py (job 704) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `psunx_` | `City/Paradise/SunDecks` |  | dropped (no review passes, Ryan Dec 14) |
| 733 | `pass_par_water_taxis_stops` | Photoreal pass on par_water_taxis_stops.py (job 705) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pwtsx_` | `City/Paradise/WaterTaxiLounges` |  | dropped (no review passes, Ryan Dec 14) |
| 734 | `pass_par_lagoon_slides` | Photoreal pass on par_lagoon_slides.py (job 707) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `plgnx_` | `City/Paradise/LagoonSlides` |  | dropped (no review passes, Ryan Dec 14) |
| 735 | `pass_par_vineyard_hills` | Photoreal pass on par_vineyard_hills.py (job 708) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pvntx_` | `City/Paradise/VineyardHills` |  | dropped (no review passes, Ryan Dec 14) |
| 736 | `pass_par_parisian_squares` | Photoreal pass on par_parisian_squares.py (job 709) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pprsx_` | `City/Paradise/ParisianSquares` |  | dropped (no review passes, Ryan Dec 14) |
| 737 | `pass_par_marina_restaurants` | Photoreal pass on par_marina_restaurants.py (job 710) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pmrsx_` | `City/Paradise/MarinaRestaurants` |  | dropped (no review passes, Ryan Dec 14) |
| 738 | `pass_par_bamboo_bars` | Photoreal pass on par_bamboo_bars.py (job 711) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pbmbx_` | `City/Paradise/BambooBars` |  | dropped (no review passes, Ryan Dec 14) |
| 739 | `par_rooftop_pool_clubs` | Rooftop pool clubs on the downtown towers: a long glass-edged pool, daybeds, a DJ booth, a cocktail bar, city views | `pprcx_` | `City/Paradise/RooftopPoolClubs` |  | done |
| 740 | `par_lantern_canals` | Lantern canals through the old town: narrow stone canals with floating paper lanterns, footbridges, canal-side wine bars | `plncx_` | `City/Paradise/LanternCanals` |  | done |
| 741 | `par_cigar_lounges` | Cigar and cognac lounges with terraces: club chairs in grey and black, a humidor wall, a terrace over the river | `pcgrx_` | `City/Paradise/CigarLounges` |  | done |
| 742 | `par_mermaid_lagoons` | Swimmable mermaid lagoons: clear shallow lagoons with a sandy floor, a sunken bar, glass-bottom viewing decks (rideable: the user can swim in it) | `pmrmx_` | `City/Paradise/MermaidLagoons` |  | done |
| 743 | `par_cliff_slides` | Cliffside water slides into the bay: tube slides down the channel slopes into a swim area, a launch deck you can walk to (rideable) | `pcslx_` | `City/Paradise/CliffSlides` |  | done |
| 744 | `par_sky_bars_cranes` | Sky bars on cranes: a platform bar lifted on a tower crane over the harbor, with seats around the rail and a lift up | `pskcx_` | `City/Paradise/SkyCraneBars` |  | done |
| 745 | `par_tapas_terraces` | Tapas terraces on the hillside streets: stepped terraces with small tables, a tapas counter, string lights, sea views | `ptapx_` | `City/Paradise/TapasTerraces` |  | done |
| 746 | `par_rooftop_tennis` | Rooftop tennis and padel clubs with a lounge: courts on podium roofs, a clubhouse bar, shaded seating | `prtnx_` | `City/Paradise/RooftopTennis` |  | done |
| 747 | `par_mirror_mazes` | Mirror maze pavilions by the boardwalk: glass and mirror pavilions with a neon entrance and a cafe | `pmmzx_` | `City/Paradise/MirrorMazes` |  | done |
| 748 | `par_floating_spas` | Floating spa platforms in the calm coves: decks with plunge pools, saunas, loungers, a gangway to shore | `pfspx_` | `City/Paradise/FloatingSpas` |  | done |
| 749 | `par_ramen_alleys` | Ramen and noodle alleys: narrow lanes with counter bars, hanging lanterns, steam vents, stools | `prmnx_` | `City/Paradise/RamenAlleys` |  | done |
| 750 | `par_sunset_amphitheaters` | Sunset amphitheaters on the west shore: stone tiers facing the water, a small stage, a bar at the top | `psamx_` | `City/Paradise/SunsetAmphitheaters` |  | done |
| 751 | `par_glass_bottom_bridges` | Glass-bottom footbridges between towers with a lounge in the middle, walkable from both towers | `pgbbx_` | `City/Paradise/GlassBridges` |  | done |
| 752 | `par_luge_track` | Rideable hillside luge track: a continuous track down a slope with a lift back up and a cafe at the top (rideable) | `plugx_` | `City/Paradise/LugeTrack` |  | done |
| 753 | `par_oyster_bars` | Oyster bars on the piers: open-air raw bars with stools, ice displays, a deck over the water | `poysx_` | `City/Paradise/OysterBars` |  | done |
| 754 | `par_secret_gardens` | Secret walled gardens downtown: walled courtyards with fountains, climbing flowers, benches, a small tea bar | `psgwx_` | `City/Paradise/SecretGardens` |  | done |
| 755 | `par_speakeasies` | Speakeasy bars behind shopfronts: a plain shopfront with a hidden door, a dark lounge with a long bar inside | `pspkx_` | `City/Paradise/Speakeasies` |  | done |
| 756 | `par_pier_arcades` | Pier arcades and rides: a pier with an arcade hall, a small drop tower, games stalls, a bar at the end | `ppacx_` | `City/Paradise/PierArcades` |  | done |
| 757 | `par_rooftop_greenhouses` | Rooftop greenhouse restaurants: glass greenhouses on the rooftops with dining tables among plants | `prghx_` | `City/Paradise/RooftopGreenhouses` |  | done |
| 758 | `par_moon_pools` | Moon pools with night lighting: round lit pools in the resort gardens with swim-up seats and a bar | `pmplx_` | `City/Paradise/MoonPools` |  | done |
| 759 | `pass_par_chateau_hotels` | Photoreal pass on par_chateau_hotels.py (job 712) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pchtx_` | `City/Paradise/ChateauHotels` |  | dropped (no review passes, Ryan Dec 14) |
| 760 | `pass_par_gallery_rooftops` | Photoreal pass on par_gallery_rooftops.py (job 713) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pglrx_` | `City/Paradise/GalleryRooftops` |  | dropped (no review passes, Ryan Dec 14) |
| 761 | `pass_par_salsa_halls` | Photoreal pass on par_salsa_halls.py (job 714) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `psalx_` | `City/Paradise/SalsaHalls` |  | dropped (no review passes, Ryan Dec 14) |
| 762 | `pass_par_links_lounges` | Photoreal pass on par_links_lounges.py (job 715) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `plnkx_` | `City/Paradise/LinksLounges` |  | dropped (no review passes, Ryan Dec 14) |
| 763 | `pass_par_tiki_huts_islands` | Photoreal pass on par_tiki_huts_islands.py (job 716) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `ptkhx_` | `City/Paradise/TikiIslets` |  | dropped (no review passes, Ryan Dec 14) |
| 764 | `pass_par_rooftop_pool_clubs` | Photoreal pass on par_rooftop_pool_clubs.py (job 739) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pprcx_` | `City/Paradise/RooftopPoolClubs` |  | dropped (no review passes, Ryan Dec 14) |
| 765 | `pass_par_lantern_canals` | Photoreal pass on par_lantern_canals.py (job 740) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `plncx_` | `City/Paradise/LanternCanals` |  | dropped (no review passes, Ryan Dec 14) |
| 766 | `pass_par_cigar_lounges` | Photoreal pass on par_cigar_lounges.py (job 741) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pcgrx_` | `City/Paradise/CigarLounges` |  | dropped (no review passes, Ryan Dec 14) |
| 767 | `pass_par_mermaid_lagoons` | Photoreal pass on par_mermaid_lagoons.py (job 742) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pmrmx_` | `City/Paradise/MermaidLagoons` |  | dropped (no review passes, Ryan Dec 14) |
| 768 | `pass_par_cliff_slides` | Photoreal pass on par_cliff_slides.py (job 743) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pcslx_` | `City/Paradise/CliffSlides` |  | dropped (no review passes, Ryan Dec 14) |
| 769 | `pass_par_sky_bars_cranes` | Photoreal pass on par_sky_bars_cranes.py (job 744) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pskcx_` | `City/Paradise/SkyCraneBars` |  | dropped (no review passes, Ryan Dec 14) |
| 770 | `pass_par_tapas_terraces` | Photoreal pass on par_tapas_terraces.py (job 745) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `ptapx_` | `City/Paradise/TapasTerraces` |  | dropped (no review passes, Ryan Dec 14) |
| 771 | `pass_par_rooftop_tennis` | Photoreal pass on par_rooftop_tennis.py (job 746) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `prtnx_` | `City/Paradise/RooftopTennis` |  | dropped (no review passes, Ryan Dec 14) |
| 772 | `pass_par_mirror_mazes` | Photoreal pass on par_mirror_mazes.py (job 747) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pmmzx_` | `City/Paradise/MirrorMazes` |  | dropped (no review passes, Ryan Dec 14) |
| 773 | `pass_par_floating_spas` | Photoreal pass on par_floating_spas.py (job 748) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pfspx_` | `City/Paradise/FloatingSpas` |  | dropped (no review passes, Ryan Dec 14) |
| 774 | `pass_par_ramen_alleys` | Photoreal pass on par_ramen_alleys.py (job 749) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `prmnx_` | `City/Paradise/RamenAlleys` |  | dropped (no review passes, Ryan Dec 14) |
| 775 | `pass_par_sunset_amphitheaters` | Photoreal pass on par_sunset_amphitheaters.py (job 750) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `psamx_` | `City/Paradise/SunsetAmphitheaters` |  | dropped (no review passes, Ryan Dec 14) |
| 776 | `pass_par_glass_bottom_bridges` | Photoreal pass on par_glass_bottom_bridges.py (job 751) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pgbbx_` | `City/Paradise/GlassBridges` |  | dropped (no review passes, Ryan Dec 14) |
| 777 | `par_rooftop_bbq_terraces` | Rooftop grill terraces on the apartment towers: big shared grills, long tables, fire bowls, a bar and city views | `prbqx_` | `City/Paradise/RooftopGrills` |  | done |
| 778 | `par_lazy_canal_tubes` | Rideable lazy canal for tubes winding through the resort gardens past swim-up bars (rideable: continuous loop the user can float) | `plctx_` | `City/Paradise/LazyCanalTubes` |  | done |
| 779 | `par_bioluminescent_bay` | Glowing night swim cove: a calm cove with soft blue glowing water at night, kayak racks, a beach bar (rideable: swimmable) | `pbiox_` | `City/Paradise/GlowCove` |  | done |
| 780 | `par_bookshop_cafes` | Bookshop cafes with reading terraces on the old town streets: shelves, armchairs in grey, a coffee counter, a terrace | `pbkcx_` | `City/Paradise/BookshopCafes` |  | done |
| 781 | `par_rooftop_cinema_pools` | Pool cinemas on resort roofs: a big screen over a pool with floating loungers and a bar | `prcpx_` | `City/Paradise/PoolCinemas` |  | done |
| 782 | `par_flower_markets` | Covered flower markets: glass and steel market halls full of flower stalls, a cafe in the middle | `pflmx_` | `City/Paradise/FlowerMarkets` |  | done |
| 783 | `par_cliff_restaurants` | Cliff-edge restaurants on the channel slopes: cantilevered glass dining rooms with sea views and a terrace bar | `pcrsx_` | `City/Paradise/CliffRestaurants` |  | done |
| 784 | `par_rope_courses` | Rope courses in the canopy parks: high rope bridges, nets, platforms, a ground cafe (rideable: walkable course) | `prpcx_` | `City/Paradise/RopeCourses` |  | done |
| 785 | `par_plaza_fountains_dance` | Dancing fountain plazas downtown: jet fountains in a stone plaza with cafes around the edge and benches | `ppfdx_` | `City/Paradise/DanceFountains` |  | done |
| 786 | `par_marina_pool_decks` | Marina pool decks: a pool deck on the marina edge with loungers, cabanas and a bar looking at the yachts | `pmpdx_` | `City/Paradise/MarinaPoolDecks` |  | done |
| 787 | `par_wine_caves` | Wine caves in the hillsides: arched stone cellars with tasting tables and a terrace outside | `pwcvx_` | `City/Paradise/WineCaves` |  | done |
| 788 | `par_beach_clubs_cabanas_north` | Beach clubs on the north beaches: daybeds, cabanas, a restaurant pavilion, a DJ deck, umbrellas | `pbcnx_` | `City/Paradise/NorthBeachClubs` |  | done |
| 789 | `par_sky_observatories` | Sky observatory lounges on the tallest towers: a glass dome lounge with telescopes and a bar | `psobx_` | `City/Paradise/SkyObservatories` |  | done |
| 790 | `par_harbor_swim_baths` | Harbor swim baths: open-air sea baths built into the harbor with lanes, a sauna, sun decks (rideable: swimmable) | `phsbx_` | `City/Paradise/HarborBaths` |  | done |
| 791 | `par_art_deco_hotels_pools` | Art deco hotel pool courtyards: white deco hotels around a pool courtyard with palms and a bar | `padpx_` | `City/Paradise/DecoPools` |  | done |
| 792 | `par_rooftop_mini_golf` | Rooftop mini golf on podium roofs: a nine-hole course with a bar and lounge seating (rideable: playable course) | `prmgx_` | `City/Paradise/RooftopMiniGolf` |  | done |
| 793 | `par_jazz_barges` | Jazz barges moored on the river: barges with a small stage, a bar and deck seating, a gangway to the walk | `pjzbx_` | `City/Paradise/JazzBarges` |  | done |
| 794 | `par_chocolate_cafes` | Chocolate and dessert cafes on the luxury streets: glass shopfronts, terrace tables, a dessert counter | `pchcx_` | `City/Paradise/DessertCafes` |  | done |
| 795 | `par_garden_bridges` | Garden footbridges over the river walk: planted bridges with benches and lights, walkable end to end | `pgfbx_` | `City/Paradise/GardenBridges` |  | done |
| 796 | `par_sunrise_yoga_decks` | Sunrise decks on the east beaches: timber-free stone decks with mats, a juice bar and showers | `psrdx_` | `City/Paradise/SunriseDecks` |  | done |
| 797 | `pass_par_luge_track` | Photoreal pass on par_luge_track.py (job 752) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `plugx_` | `City/Paradise/LugeTrack` |  | dropped (no review passes, Ryan Dec 14) |
| 798 | `pass_par_oyster_bars` | Photoreal pass on par_oyster_bars.py (job 753) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `poysx_` | `City/Paradise/OysterBars` |  | dropped (no review passes, Ryan Dec 14) |
| 799 | `pass_par_secret_gardens` | Photoreal pass on par_secret_gardens.py (job 754) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `psgwx_` | `City/Paradise/SecretGardens` |  | dropped (no review passes, Ryan Dec 14) |
| 800 | `pass_par_speakeasies` | Photoreal pass on par_speakeasies.py (job 755) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pspkx_` | `City/Paradise/Speakeasies` |  | dropped (no review passes, Ryan Dec 14) |
| 801 | `pass_par_pier_arcades` | Photoreal pass on par_pier_arcades.py (job 756) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `ppacx_` | `City/Paradise/PierArcades` |  | dropped (no review passes, Ryan Dec 14) |
| 802 | `pass_par_rooftop_greenhouses` | Photoreal pass on par_rooftop_greenhouses.py (job 757) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `prghx_` | `City/Paradise/RooftopGreenhouses` |  | dropped (no review passes, Ryan Dec 14) |
| 803 | `pass_par_moon_pools` | Photoreal pass on par_moon_pools.py (job 758) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pmplx_` | `City/Paradise/MoonPools` |  | dropped (no review passes, Ryan Dec 14) |
| 804 | `pass_par_rooftop_bbq_terraces` | Photoreal pass on par_rooftop_bbq_terraces.py (job 777) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `prbqx_` | `City/Paradise/RooftopGrills` |  | dropped (no review passes, Ryan Dec 14) |
| 805 | `pass_par_lazy_canal_tubes` | Photoreal pass on par_lazy_canal_tubes.py (job 778) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `plctx_` | `City/Paradise/LazyCanalTubes` |  | dropped (no review passes, Ryan Dec 14) |
| 806 | `pass_par_bioluminescent_bay` | Photoreal pass on par_bioluminescent_bay.py (job 779) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pbiox_` | `City/Paradise/GlowCove` |  | dropped (no review passes, Ryan Dec 14) |
| 807 | `pass_par_bookshop_cafes` | Photoreal pass on par_bookshop_cafes.py (job 780) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pbkcx_` | `City/Paradise/BookshopCafes` |  | dropped (no review passes, Ryan Dec 14) |
| 808 | `pass_par_rooftop_cinema_pools` | Photoreal pass on par_rooftop_cinema_pools.py (job 781) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `prcpx_` | `City/Paradise/PoolCinemas` |  | dropped (no review passes, Ryan Dec 14) |
| 809 | `pass_par_flower_markets` | Photoreal pass on par_flower_markets.py (job 782) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pflmx_` | `City/Paradise/FlowerMarkets` |  | dropped (no review passes, Ryan Dec 14) |
| 810 | `pass_par_cliff_restaurants` | Photoreal pass on par_cliff_restaurants.py (job 783) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pcrsx_` | `City/Paradise/CliffRestaurants` |  | dropped (no review passes, Ryan Dec 14) |
| 811 | `pass_par_rope_courses` | Photoreal pass on par_rope_courses.py (job 784) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `prpcx_` | `City/Paradise/RopeCourses` |  | dropped (no review passes, Ryan Dec 14) |
| 812 | `pass_par_plaza_fountains_dance` | Photoreal pass on par_plaza_fountains_dance.py (job 785) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `ppfdx_` | `City/Paradise/DanceFountains` |  | dropped (no review passes, Ryan Dec 14) |
| 813 | `pass_par_marina_pool_decks` | Photoreal pass on par_marina_pool_decks.py (job 786) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pmpdx_` | `City/Paradise/MarinaPoolDecks` |  | dropped (no review passes, Ryan Dec 14) |
| 814 | `pass_par_wine_caves` | Photoreal pass on par_wine_caves.py (job 787) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pwcvx_` | `City/Paradise/WineCaves` |  | dropped (no review passes, Ryan Dec 14) |
| 815 | `pass_par_beach_clubs_cabanas_north` | Photoreal pass on par_beach_clubs_cabanas_north.py (job 788) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pbcnx_` | `City/Paradise/NorthBeachClubs` |  | dropped (no review passes, Ryan Dec 14) |
| 816 | `pass_par_sky_observatories` | Photoreal pass on par_sky_observatories.py (job 789) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `psobx_` | `City/Paradise/SkyObservatories` |  | dropped (no review passes, Ryan Dec 14) |
| 817 | `pass_par_art_deco_hotels_pools` | Photoreal pass on par_art_deco_hotels_pools.py (job 791) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `padpx_` | `City/Paradise/DecoPools` |  | dropped (no review passes, Ryan Dec 14) |
| 818 | `par_infinity_edge_bars` | Cliff-edge infinity bars: a bar counter on a glass-edged pool that looks straight out over the bay, loungers around it | `pebrx_` | `City/Paradise/InfinityEdgeBars` |  | done |
| 819 | `par_wave_rider_park` | Rideable surf simulator park: standing-wave rides with viewing bleachers, a cafe and a sun deck (rideable) | `pwrpx_` | `City/Paradise/WaveRiderPark` |  | done |
| 820 | `par_lighthouse_bars` | Lighthouse bars on the breakwater points: a white lighthouse with a bar at its base and a terrace around it | `plhbx_` | `City/Paradise/LighthouseBars` |  | done |
| 821 | `par_sky_trams` | Rideable sky tram over the channel: cable cars between two hilltop stations, each with a lounge (rideable: cabins move on a loop) | `pstmx_` | `City/Paradise/SkyTrams` |  | done |
| 822 | `par_courtyard_jazz` | Courtyard jazz gardens in the old town: a walled garden with a little bandstand, bistro tables, string lights | `pcjzx_` | `City/Paradise/CourtyardJazz` |  | done |
| 823 | `par_floating_markets` | Floating markets on the canals: moored market boats with fruit, flowers and food, footbridges between them | `pfmkx_` | `City/Paradise/FloatingMarkets` |  | done |
| 824 | `par_glass_igloos` | Glass igloo lounges on the hilltops: clear domes with sofas and fire tables for night views | `pgigx_` | `City/Paradise/GlassIgloos` |  | done |
| 825 | `par_poolside_bowling` | Bowling and pool halls with a terrace: lanes, billiard tables, a long bar, a patio over the water | `ppbwx_` | `City/Paradise/BowlingHalls` |  | done |
| 826 | `par_resort_river_rapids` | Rideable rapids river in a resort: a raft ride through rocks and waterfalls with a lift back up (rideable) | `prrrx_` | `City/Paradise/ResortRapids` |  | done |
| 827 | `par_terrace_vineyard_bars` | Vineyard terrace bars on the south slopes: stepped vines with a glass tasting pavilion and lounge chairs | `ptvbx_` | `City/Paradise/VineyardBars` |  | done |
| 828 | `par_skydeck_swings` | Skydeck swings on the supertall: a viewing deck with big outdoor swings over the edge behind glass, and a bar | `pssdx_` | `City/Paradise/SkydeckSwings` |  | done |
| 829 | `par_beach_bonfire_lounges` | Beach bonfire lounges at the coves: sunken seating rings around fire pits, a hut bar, lanterns | `pbblx_` | `City/Paradise/BonfireLounges` |  | done |
| 830 | `par_canal_side_galleries` | Canal-side galleries with cafes: white gallery fronts on the canals with sculpture terraces and coffee bars | `pccgx_` | `City/Paradise/CanalGalleries` |  | done |
| 831 | `par_rooftop_tiki_lounges` | Rooftop tiki lounges on the resort hotels: thatch-look umbrellas in grey, a tiki bar, plunge pool, palms | `prtkx_` | `City/Paradise/RooftopTiki` |  | done |
| 832 | `par_harbor_food_piers` | Food piers on the harbor: a long pier lined with food stalls, shared tables and a bar at the end | `phfpx_` | `City/Paradise/FoodPiers` |  | done |
| 833 | `par_hillside_hot_tubs` | Hillside hot tub terraces: stepped stone terraces with hot tubs facing the sunset and a small spa bar | `phhtx_` | `City/Paradise/HillsideHotTubs` |  | done |
| 834 | `par_dune_buggy_park` | Rideable dune park on the desert edge: a sand track loop for dune buggies, a lookout bar, shade sails (rideable) | `pdbpx_` | `City/Paradise/DuneBuggyPark` |  | done |
| 835 | `par_jazz_rooftops` | Rooftop jazz lounges downtown: a small stage, low sofas, a long bar, glass rails over the city | `pjrfx_` | `City/Paradise/RooftopJazz` |  | done |
| 836 | `par_lagoon_pavilions` | Lagoon pavilions over the water: white pavilions on stilts with daybeds, linked by walkways to the shore | `plgpx_` | `City/Paradise/LagoonPavilions` |  | done |
| 837 | `par_garden_tea_houses` | Garden tea houses by the ponds: glass and stone tea pavilions with water lilies, stepping stones and benches | `pgthx_` | `City/Paradise/TeaHouses` |  | done |
| 838 | `pass_par_harbor_swim_baths` | Photoreal pass on par_harbor_swim_baths.py (job 790) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `phsbx_` | `City/Paradise/HarborBaths` |  | dropped (no review passes, Ryan Dec 14) |
| 839 | `pass_par_rooftop_mini_golf` | Photoreal pass on par_rooftop_mini_golf.py (job 792) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `prmgx_` | `City/Paradise/RooftopMiniGolf` |  | dropped (no review passes, Ryan Dec 14) |
| 840 | `pass_par_jazz_barges` | Photoreal pass on par_jazz_barges.py (job 793) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pjzbx_` | `City/Paradise/JazzBarges` |  | dropped (no review passes, Ryan Dec 14) |
| 841 | `pass_par_chocolate_cafes` | Photoreal pass on par_chocolate_cafes.py (job 794) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pchcx_` | `City/Paradise/DessertCafes` |  | dropped (no review passes, Ryan Dec 14) |
| 842 | `pass_par_garden_bridges` | Photoreal pass on par_garden_bridges.py (job 795) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pgfbx_` | `City/Paradise/GardenBridges` |  | dropped (no review passes, Ryan Dec 14) |
| 843 | `pass_par_sunrise_yoga_decks` | Photoreal pass on par_sunrise_yoga_decks.py (job 796) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `psrdx_` | `City/Paradise/SunriseDecks` |  | dropped (no review passes, Ryan Dec 14) |
| 844 | `pass_par_infinity_edge_bars` | Photoreal pass on par_infinity_edge_bars.py (job 818) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pebrx_` | `City/Paradise/InfinityEdgeBars` |  | dropped (no review passes, Ryan Dec 14) |
| 845 | `pass_par_wave_rider_park` | Photoreal pass on par_wave_rider_park.py (job 819) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pwrpx_` | `City/Paradise/WaveRiderPark` |  | dropped (no review passes, Ryan Dec 14) |
| 846 | `pass_par_lighthouse_bars` | Photoreal pass on par_lighthouse_bars.py (job 820) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `plhbx_` | `City/Paradise/LighthouseBars` |  | dropped (no review passes, Ryan Dec 14) |
| 847 | `pass_par_sky_trams` | Photoreal pass on par_sky_trams.py (job 821) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pstmx_` | `City/Paradise/SkyTrams` |  | dropped (no review passes, Ryan Dec 14) |
| 848 | `pass_par_courtyard_jazz` | Photoreal pass on par_courtyard_jazz.py (job 822) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pcjzx_` | `City/Paradise/CourtyardJazz` |  | dropped (no review passes, Ryan Dec 14) |
| 849 | `pass_par_floating_markets` | Photoreal pass on par_floating_markets.py (job 823) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pfmkx_` | `City/Paradise/FloatingMarkets` |  | dropped (no review passes, Ryan Dec 14) |
| 850 | `pass_par_glass_igloos` | Photoreal pass on par_glass_igloos.py (job 824) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pgigx_` | `City/Paradise/GlassIgloos` |  | dropped (no review passes, Ryan Dec 14) |
| 851 | `pass_par_resort_river_rapids` | Photoreal pass on par_resort_river_rapids.py (job 826) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `prrrx_` | `City/Paradise/ResortRapids` |  | dropped (no review passes, Ryan Dec 14) |
| 852 | `pass_par_terrace_vineyard_bars` | Photoreal pass on par_terrace_vineyard_bars.py (job 827) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `ptvbx_` | `City/Paradise/VineyardBars` |  | dropped (no review passes, Ryan Dec 14) |
| 853 | `pass_par_skydeck_swings` | Photoreal pass on par_skydeck_swings.py (job 828) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pssdx_` | `City/Paradise/SkydeckSwings` |  | dropped (no review passes, Ryan Dec 14) |
| 854 | `pass_par_beach_bonfire_lounges` | Photoreal pass on par_beach_bonfire_lounges.py (job 829) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pbblx_` | `City/Paradise/BonfireLounges` |  | dropped (no review passes, Ryan Dec 14) |
| 855 | `pass_par_canal_side_galleries` | Photoreal pass on par_canal_side_galleries.py (job 830) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pccgx_` | `City/Paradise/CanalGalleries` |  | dropped (no review passes, Ryan Dec 14) |
| 856 | `pass_par_rooftop_tiki_lounges` | Photoreal pass on par_rooftop_tiki_lounges.py (job 831) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `prtkx_` | `City/Paradise/RooftopTiki` |  | dropped (no review passes, Ryan Dec 14) |
| 857 | `pass_par_harbor_food_piers` | Photoreal pass on par_harbor_food_piers.py (job 832) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `phfpx_` | `City/Paradise/FoodPiers` |  | dropped (no review passes, Ryan Dec 14) |
| 858 | `pass_par_hillside_hot_tubs` | Photoreal pass on par_hillside_hot_tubs.py (job 833) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `phhtx_` | `City/Paradise/HillsideHotTubs` |  | dropped (no review passes, Ryan Dec 14) |
| 859 | `pass_par_dune_buggy_park` | Photoreal pass on par_dune_buggy_park.py (job 834) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pdbpx_` | `City/Paradise/DuneBuggyPark` |  | dropped (no review passes, Ryan Dec 14) |
| 860 | `pass_par_garden_tea_houses` | Photoreal pass on par_garden_tea_houses.py (job 837) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pgthx_` | `City/Paradise/TeaHouses` |  | dropped (no review passes, Ryan Dec 14) |
| 861 | `par_cascade_pools` | Cascade pools down the resort hillside: a chain of pools stepping down the slope with small falls between them and swim-up bars (rideable: swimmable) | `pcspx_` | `City/Paradise/CascadePools` |  | done |
| 862 | `par_rooftop_wine_bars` | Rooftop wine bars on the luxury streets: wine walls behind glass, high tables, olive trees in planters, city views | `prwbx_` | `City/Paradise/RooftopWineBars` |  | done |
| 863 | `par_sea_caves_kayak` | Rideable sea cave kayak trail along the cliffs: kayak launch, a marked water route through lit sea caves, a beach bar at the end (rideable) | `pskyx_` | `City/Paradise/SeaCaveKayak` |  | done |
| 864 | `par_garden_rooftop_bars` | Garden rooftop bars on the mid-rise blocks: lawns, planters, fairy lights, a container-style bar in grey | `pgrbx_` | `City/Paradise/GardenRooftopBars` |  | done |
| 865 | `par_bay_view_ferris` | Second big wheel on the north pier: a lit observation wheel with a plaza, cafes and benches around its base (rideable: turning cabins) | `pbvfx_` | `City/Paradise/NorthWheel` |  | done |
| 866 | `par_night_swim_clubs` | Night swim clubs: lit pools under the stars with a DJ booth, loungers, a cocktail bar, glowing paths | `pnscx_` | `City/Paradise/NightSwimClubs` |  | done |
| 867 | `par_market_food_halls_waterfront` | Waterfront food halls: glass halls on the quay with counters, long shared tables and an outdoor deck | `pwfhx_` | `City/Paradise/WaterfrontFoodHalls` |  | done |
| 868 | `par_canyon_bridges` | Canyon footbridges on the island's inland hills: a suspended walkway across a ravine with lookouts and a tea hut (rideable: walkable) | `pcnbx_` | `City/Paradise/CanyonBridges` |  | done |
| 869 | `par_luxury_cabana_pools` | Luxury cabana pools at the mansions' club: a long pool lined with private cabanas, fire tables and a grill bar | `plcpx_` | `City/Paradise/CabanaPools` |  | done |
| 870 | `par_boulevard_cafes_palms` | Palm boulevard cafes: a wide palm-lined boulevard with cafe terraces down both sides and a central fountain walk | `pbcpx_` | `City/Paradise/PalmBoulevardCafes` |  | done |
| 871 | `par_harbor_lounges_glass` | Glass harbor lounges on pontoons: floating glass rooms with sofas and a bar, linked by gangways | `phlgx_` | `City/Paradise/HarborGlassLounges` |  | failed (claim only), requeued as #1078 |
| 872 | `par_sculpture_beaches` | Sculpture beaches: large abstract metal sculptures along a beach walk with shade sails and benches | `psbcx_` | `City/Paradise/SculptureBeaches` |  | done |
| 873 | `par_climbing_towers` | Rideable climbing towers by the beach: tall climbing walls with auto belays, a viewing deck, a juice bar (rideable: climbable) | `pctwx_` | `City/Paradise/ClimbingTowers` |  | done |
| 874 | `par_rooftop_dance_floors` | Rooftop dance floors on the club district: lit dance floors, a DJ stage, lounges and a bar along the rail | `prdfx_` | `City/Paradise/RooftopDanceFloors` |  | done |
| 875 | `par_lily_pond_bistros` | Lily pond bistros in the parks: bistro terraces on the edge of lily ponds with little bridges and lanterns | `plpbx_` | `City/Paradise/LilyPondBistros` |  | done |
| 876 | `par_sunset_catamarans` | Sunset catamaran docks: a dock with moored party catamarans, a ticket kiosk and a waiting lounge | `pscmx_` | `City/Paradise/CatamaranDocks` |  | done |
| 877 | `par_rain_gardens_spas` | Rain garden spas: a glass spa pavilion with a rain wall, warm pools, a quiet garden and loungers | `prgsx_` | `City/Paradise/RainGardenSpas` |  | done |
| 878 | `par_rooftop_hammock_decks` | Rooftop hammock decks on the resort towers: rows of hammocks under shade frames, a smoothie bar, sea views | `prhdx_` | `City/Paradise/RooftopHammocks` |  | done |
| 879 | `par_pier_supper_clubs` | Pier supper clubs: a long glass dining room at the end of a pier with a terrace and a small stage | `ppscx_` | `City/Paradise/PierSupperClubs` |  | done |
| 880 | `par_moonlight_mazes` | Moonlight hedge mazes with lit paths: tall hedges, glowing path lights, a fountain court in the centre with a bar | `pmlmx_` | `City/Paradise/MoonlightMazes` |  | done |
| 881 | `pass_par_jazz_rooftops` | Photoreal pass on par_jazz_rooftops.py (job 835) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pjrfx_` | `City/Paradise/RooftopJazz` |  | dropped (no review passes, Ryan Dec 14) |
| 882 | `pass_par_lagoon_pavilions` | Photoreal pass on par_lagoon_pavilions.py (job 836) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `plgpx_` | `City/Paradise/LagoonPavilions` |  | dropped (no review passes, Ryan Dec 14) |
| 883 | `pass_par_cascade_pools` | Photoreal pass on par_cascade_pools.py (job 861) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pcspx_` | `City/Paradise/CascadePools` |  | dropped (no review passes, Ryan Dec 14) |
| 884 | `pass_par_rooftop_wine_bars` | Photoreal pass on par_rooftop_wine_bars.py (job 862) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `prwbx_` | `City/Paradise/RooftopWineBars` |  | dropped (no review passes, Ryan Dec 14) |
| 885 | `pass_par_sea_caves_kayak` | Photoreal pass on par_sea_caves_kayak.py (job 863) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pskyx_` | `City/Paradise/SeaCaveKayak` |  | dropped (no review passes, Ryan Dec 14) |
| 886 | `pass_par_garden_rooftop_bars` | Photoreal pass on par_garden_rooftop_bars.py (job 864) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pgrbx_` | `City/Paradise/GardenRooftopBars` |  | dropped (no review passes, Ryan Dec 14) |
| 887 | `pass_par_bay_view_ferris` | Photoreal pass on par_bay_view_ferris.py (job 865) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pbvfx_` | `City/Paradise/NorthWheel` |  | dropped (no review passes, Ryan Dec 14) |
| 888 | `pass_par_night_swim_clubs` | Photoreal pass on par_night_swim_clubs.py (job 866) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pnscx_` | `City/Paradise/NightSwimClubs` |  | dropped (no review passes, Ryan Dec 14) |
| 889 | `pass_par_market_food_halls_waterfront` | Photoreal pass on par_market_food_halls_waterfront.py (job 867) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pwfhx_` | `City/Paradise/WaterfrontFoodHalls` |  | dropped (no review passes, Ryan Dec 14) |
| 890 | `pass_par_canyon_bridges` | Photoreal pass on par_canyon_bridges.py (job 868) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pcnbx_` | `City/Paradise/CanyonBridges` |  | dropped (no review passes, Ryan Dec 14) |
| 891 | `pass_par_luxury_cabana_pools` | Photoreal pass on par_luxury_cabana_pools.py (job 869) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `plcpx_` | `City/Paradise/CabanaPools` |  | dropped (no review passes, Ryan Dec 14) |
| 892 | `pass_par_boulevard_cafes_palms` | Photoreal pass on par_boulevard_cafes_palms.py (job 870) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pbcpx_` | `City/Paradise/PalmBoulevardCafes` |  | dropped (no review passes, Ryan Dec 14) |
| 893 | `pass_par_sculpture_beaches` | Photoreal pass on par_sculpture_beaches.py (job 872) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `psbcx_` | `City/Paradise/SculptureBeaches` |  | dropped (no review passes, Ryan Dec 14) |
| 894 | `pass_par_climbing_towers` | Photoreal pass on par_climbing_towers.py (job 873) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pctwx_` | `City/Paradise/ClimbingTowers` |  | dropped (no review passes, Ryan Dec 14) |
| 895 | `pass_par_rooftop_dance_floors` | Photoreal pass on par_rooftop_dance_floors.py (job 874) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `prdfx_` | `City/Paradise/RooftopDanceFloors` |  | dropped (no review passes, Ryan Dec 14) |
| 896 | `pass_par_lily_pond_bistros` | Photoreal pass on par_lily_pond_bistros.py (job 875) by a different AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `plpbx_` | `City/Paradise/LilyPondBistros` |  | dropped (no review passes, Ryan Dec 14) |
| 897 | `pass_par_sunset_catamarans` | Photoreal pass on par_sunset_catamarans.py (job 876) by a different AI family from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script | `pscmx_` | `City/Paradise/CatamaranDocks` |  | dropped (no review passes, Ryan Dec 14) |
| 898 | `par_skyline_rooftop_pools_east` | Rooftop pools on the east skyline towers: a long lap pool with a glass end over the street, daybeds, a bar | `psrex_` | `City/Paradise/EastRooftopPools` |  | done |
| 899 | `par_waterfront_steps` | Waterfront sitting steps along the bay: wide stone steps down to the water with cafes at the top and lights | `pwstx_` | `City/Paradise/WaterfrontSteps` |  | done |
| 900 | `par_river_cruise_docks` | River cruise docks on the River Walk: small glass river boats moored at a dock with a ticket kiosk and benches | `prcdx_` | `City/Paradise/RiverCruiseDocks` |  | done |
| 901 | `par_alpine_slide` | Rideable alpine slide on the hills: a winding track down the slope with a chairlift back up and a hut cafe (rideable) | `palsx_` | `City/Paradise/AlpineSlide` |  | done |
| 902 | `par_cocktail_terraces_bay` | Cocktail terraces over the bay: stepped glass-railed terraces with low sofas, fire tables and a long bar | `pctbx_` | `City/Paradise/BayCocktailTerraces` |  | done |
| 903 | `par_open_air_markets_coast` | Open-air craft markets on the coast road: shaded stalls, a central food court, palms and seating | `poamx_` | `City/Paradise/CoastMarkets` |  | done |
| 904 | `par_pool_bars_sunken` | Sunken pool bars: a bar sunk into the middle of a resort pool with stools in the water and loungers around (rideable: swimmable) | `ppsbx_` | `City/Paradise/SunkenPoolBars` |  | done |
| 905 | `par_trampoline_parks` | Outdoor trampoline parks by the beach: big trampoline fields with nets, a foam pit, a snack bar (rideable: usable) | `ptrpx_` | `City/Paradise/TrampolineParks` |  | done |
| 906 | `par_rooftop_lounge_gardens_west` | West rooftop lounges with gardens: planted roofs with cabanas, a bar and sunset views over the water | `prlwx_` | `City/Paradise/WestRooftopLounges` |  | done |
| 907 | `par_marina_yacht_bars` | Yacht club bars on the marina: a white clubhouse with a terrace bar, flags and a dock lounge | `pmybx_` | `City/Paradise/YachtBars` |  | done |
| 908 | `par_hillside_villas_pools` | Hillside villas with infinity pools on the channel slopes: white villas each with a pool deck and garden | `phvpx_` | `City/Paradise/HillsideVillas` |  | done |
| 909 | `par_light_tunnel_walks` | Light tunnel walks in the parks: arched tunnels of soft lights over a garden path with benches and a cafe | `pltwx_` | `City/Paradise/LightTunnels` |  | done |
| 910 | `par_beach_pavilion_restaurants` | Beach pavilion restaurants: open pavilions on the sand with long tables, a grill bar and lanterns | `pbprx_` | `City/Paradise/BeachPavilions` |  | done |
| 911 | `par_sky_garden_bridges` | Sky garden bridges linking the twin towers: a planted bridge with a lounge and bar, walkable from both towers | `psgbx_` | `City/Paradise/SkyGardenBridges` |  | done |
| 912 | `par_quay_side_brasseries` | Quay-side brasseries: glass-fronted brasseries on the old harbor quay with awnings and terrace tables | `pqbrx_` | `City/Paradise/QuayBrasseries` |  | failed (claim only), requeued as #1085 |
| 913 | `par_waterpark_tower` | Rideable waterpark tower at the lagoon apartments: a tall slide tower with three tube slides into a splash pool (rideable) | `pwptx_` | `City/Paradise/WaterparkTower` |  | done |
| 914 | `par_rooftop_karaoke_decks` | Rooftop karaoke decks: a small stage with screens, sofas, a bar and string lights on a club roof | `prkdx_` | `City/Paradise/RooftopKaraoke` |  | done |
| 915 | `par_island_bridges_lounges` | Island footbridges with lounges: walkways from the beach to small islets, each with a seating lounge at the end | `pibix_` | `City/Paradise/IslandBridges` |  | done |
| 916 | `par_courtyard_pools_old_town` | Courtyard pools in old town hotels: arched stone courtyards around a tiled pool with palms and a bar | `pcpox_` | `City/Paradise/OldTownPools` |  | failed (claim only), requeued as #1072 |
| 917 | `par_harbor_view_decks` | Harbor view decks on the breakwater: raised decks with telescopes, benches and a kiosk bar | `phvdx_` | `City/Paradise/HarborViewDecks` |  | done |
| 918 | `pass_par_poolside_bowling` | Photoreal pass on par_poolside_bowling.py (job 825) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `ppbwx_` | `City/Paradise/BowlingHalls` |  | dropped (no review passes, Ryan Dec 14) |
| 919 | `pass_par_rain_gardens_spas` | Photoreal pass on par_rain_gardens_spas.py (job 877) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `prgsx_` | `City/Paradise/RainGardenSpas` |  | dropped (no review passes, Ryan Dec 14) |
| 920 | `pass_par_rooftop_hammock_decks` | Photoreal pass on par_rooftop_hammock_decks.py (job 878) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `prhdx_` | `City/Paradise/RooftopHammocks` |  | dropped (no review passes, Ryan Dec 14) |
| 921 | `pass_par_pier_supper_clubs` | Photoreal pass on par_pier_supper_clubs.py (job 879) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `ppscx_` | `City/Paradise/PierSupperClubs` |  | dropped (no review passes, Ryan Dec 14) |
| 922 | `pass_par_moonlight_mazes` | Photoreal pass on par_moonlight_mazes.py (job 880) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `pmlmx_` | `City/Paradise/MoonlightMazes` |  | dropped (no review passes, Ryan Dec 14) |
| 923 | `pass_par_skyline_rooftop_pools_east` | Photoreal pass on par_skyline_rooftop_pools_east.py (job 898) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `psrex_` | `City/Paradise/EastRooftopPools` |  | dropped (no review passes, Ryan Dec 14) |
| 924 | `pass_par_waterfront_steps` | Photoreal pass on par_waterfront_steps.py (job 899) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `pwstx_` | `City/Paradise/WaterfrontSteps` |  | dropped (no review passes, Ryan Dec 14) |
| 925 | `pass_par_river_cruise_docks` | Photoreal pass on par_river_cruise_docks.py (job 900) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `prcdx_` | `City/Paradise/RiverCruiseDocks` |  | dropped (no review passes, Ryan Dec 14) |
| 926 | `pass_par_alpine_slide` | Photoreal pass on par_alpine_slide.py (job 901) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `palsx_` | `City/Paradise/AlpineSlide` |  | dropped (no review passes, Ryan Dec 14) |
| 927 | `pass_par_cocktail_terraces_bay` | Photoreal pass on par_cocktail_terraces_bay.py (job 902) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `pctbx_` | `City/Paradise/BayCocktailTerraces` |  | dropped (no review passes, Ryan Dec 14) |
| 928 | `pass_par_open_air_markets_coast` | Photoreal pass on par_open_air_markets_coast.py (job 903) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `poamx_` | `City/Paradise/CoastMarkets` |  | dropped (no review passes, Ryan Dec 14) |
| 929 | `pass_par_pool_bars_sunken` | Photoreal pass on par_pool_bars_sunken.py (job 904) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `ppsbx_` | `City/Paradise/SunkenPoolBars` |  | dropped (no review passes, Ryan Dec 14) |
| 930 | `pass_par_trampoline_parks` | Photoreal pass on par_trampoline_parks.py (job 905) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `ptrpx_` | `City/Paradise/TrampolineParks` |  | dropped (no review passes, Ryan Dec 14) |
| 931 | `pass_par_rooftop_lounge_gardens_west` | Photoreal pass on par_rooftop_lounge_gardens_west.py (job 906) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `prlwx_` | `City/Paradise/WestRooftopLounges` |  | dropped (no review passes, Ryan Dec 14) |
| 932 | `pass_par_marina_yacht_bars` | Photoreal pass on par_marina_yacht_bars.py (job 907) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `pmybx_` | `City/Paradise/YachtBars` |  | dropped (no review passes, Ryan Dec 14) |
| 933 | `pass_par_hillside_villas_pools` | Photoreal pass on par_hillside_villas_pools.py (job 908) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `phvpx_` | `City/Paradise/HillsideVillas` |  | dropped (no review passes, Ryan Dec 14) |
| 934 | `pass_par_light_tunnel_walks` | Photoreal pass on par_light_tunnel_walks.py (job 909) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `pltwx_` | `City/Paradise/LightTunnels` |  | dropped (no review passes, Ryan Dec 14) |
| 935 | `pass_par_beach_pavilion_restaurants` | Photoreal pass on par_beach_pavilion_restaurants.py (job 910) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `pbprx_` | `City/Paradise/BeachPavilions` |  | dropped (no review passes, Ryan Dec 14) |
| 936 | `pass_par_sky_garden_bridges` | Photoreal pass on par_sky_garden_bridges.py (job 911) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `psgbx_` | `City/Paradise/SkyGardenBridges` |  | dropped (no review passes, Ryan Dec 14) |
| 937 | `pass_par_waterpark_tower` | Photoreal pass on par_waterpark_tower.py (job 913) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `pwptx_` | `City/Paradise/WaterparkTower` |  | dropped (no review passes, Ryan Dec 14) |
| 938 | `pass_par_rooftop_karaoke_decks` | Photoreal pass on par_rooftop_karaoke_decks.py (job 914) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `prkdx_` | `City/Paradise/RooftopKaraoke` |  | dropped (no review passes, Ryan Dec 14) |
| 939 | `pass_par_island_bridges_lounges` | Photoreal pass on par_island_bridges_lounges.py (job 915) by a different AI family from the one that wrote it (see the claim line in its merge commit), edits that script and brings it up to the merge gate rules | `pibix_` | `City/Paradise/IslandBridges` |  | dropped (no review passes, Ryan Dec 14) |
| 940 | `pass_par_harbor_view_decks` | Photoreal pass on par_harbor_view_decks.py (job 917) by a different AI family from its author (muse-spark-1.3-contributor), edits that script and brings it up to the merge gate rules | `phvdx_` | `City/Paradise/HarborViewDecks` |  | dropped (no review passes, Ryan Dec 14) |
| 941 | `par_observatory_bars` | Rooftop observatory bars: domed roof bars with a big telescope, star-map ceilings, curved booths and a bar counter | `pobyx_` | `City/Paradise/ObservatoryBars` |  | done |
| 942 | `par_canal_gelato_walks` | Canal gelato walks: canal-side promenades with gelato kiosks, cafe tables under awnings and little footbridges | `pcgwx_` | `City/Paradise/GelatoWalks` |  | failed (claim only), requeued as #1066 |
| 943 | `par_glass_sky_decks` | Glass-floor sky decks: cantilevered glass decks off tall towers with lounge chairs, rails and a small bar | `pgsdx_` | `City/Paradise/GlassSkyDecks` |  | done |
| 944 | `par_botanical_dome_cafes` | Botanical dome cafes: glass domes full of palms and ferns with cafe tables and a coffee bar inside | `pbdcx_` | `City/Paradise/BotanicalDomes` |  | failed (claim only), requeued as #1065 |
| 945 | `par_rooftop_bowling_lounges` | Rooftop bowling lounges: open-air rooftop lanes with sofas, a bar and string lights | `prblx_` | `City/Paradise/RooftopBowling` |  | done |
| 946 | `par_roller_rinks_neon` | Neon roller rinks: open-air rinks with neon trim, a DJ booth and rinkside seating | `prrnx_` | `City/Paradise/RollerRinks` |  | done |
| 947 | `par_lagoon_zipline` | Lagoon zipline (rideable): towers on two shores with a zipline across the lagoon and a landing deck bar; the user can ride it | `plzpx_` | `City/Paradise/LagoonZipline` |  | done |
| 948 | `par_cliff_wine_terraces` | Cliffside wine terraces: stepped terraces with long tables, pergolas and a tasting bar facing the sea | `pcwtx_` | `City/Paradise/CliffWine` |  | done |
| 949 | `par_piano_lounges_waterfront` | Waterfront piano lounges: glass-walled lounges with a grand piano, low sofas and water views | `ppwlx_` | `City/Paradise/PianoLounges` |  | failed (claim only), requeued as #1083 |
| 950 | `par_sculpture_garden_plazas` | Sculpture garden plazas: open plazas with large abstract sculptures, benches, shade trees and a kiosk cafe | `psgpx_` | `City/Paradise/SculptureGardens` |  | failed (claim only), requeued as #1088 |
| 951 | `par_floating_cinema_barges` | Floating cinema barges: barges with a big screen, deck loungers and a snack bar, moored in calm water off the boat lanes | `pfcbx_` | `City/Paradise/CinemaBarges` |  | done |
| 952 | `par_sunset_yoga_decks` | Sunset yoga decks: timber-free stone and composite decks on the shore with mats, shade sails and a juice bar | `psydx_` | `City/Paradise/YogaDecks` |  | done |
| 953 | `par_bonfire_beach_circles` | Beach fire circles: sunken seating rings with fire pits on the beaches, lanterns and a beach bar nearby | `pbfcx_` | `City/Paradise/FireCircles` |  | done |
| 954 | `par_waterfall_grotto_bars` | Waterfall grotto bars: bars set in rock grottos behind small waterfalls with pool seating | `pwgbx_` | `City/Paradise/GrottoBars` |  | done |
| 955 | `par_lazy_river_loop` | Lazy river loop (rideable): a winding lazy river through a resort garden with tubes, bridges and a swim-up bar; the user can float it | `plrlx_` | `City/Paradise/LazyRiver` |  | done |
| 956 | `par_rooftop_mini_golf_east` | East rooftop mini golf: 9-hole rooftop courses with a bar and lounge seating on east-side towers | `prmex_` | `City/Paradise/EastMiniGolf` |  | done |
| 957 | `par_night_market_boats` | Night market boats: moored food boats along a quay with lantern strings, tables and a dock walk | `pnmbx_` | `City/Paradise/MarketBoats` |  | done |
| 958 | `par_arcade_lounges_retro` | Retro arcade lounges: open-front arcade halls with cabinets, a bar and street-side seating | `parlx_` | `City/Paradise/ArcadeLounges` |  | done |
| 959 | `par_mezcal_cantinas` | Mezcal cantinas: open-front cantinas with tiled bars, string lights, low lounge chairs and street patios | `pmcx_` | `City/Paradise/MezcalCantinas` |  | done |
| 960 | `par_pubs_old_town` | Old-world pubs: wood-and-brass pubs with snugs, a long bar, dart boards and sidewalk benches | `ppotx_` | `City/Paradise/PubsOldTown` |  | done |
| 961 | `par_gastropubs_riverwalk` | Riverwalk gastropubs: glass-front pubs on the river with terrace tables over the water | `pgr1x_` | `City/Paradise/GastropubsRiverwalk` |  | done |
| 962 | `par_irish_pubs_harbor` | Harbor Irish pubs: stone-front pubs with green awnings, booths and a beer garden at the back | `piphx_` | `City/Paradise/IrishPubsHarbor` |  | failed (claim only), requeued as #1079 |
| 963 | `par_vinyl_listening_bars` | Vinyl listening bars: low-lit hi-fi bars with record walls, big speakers and leather lounge seats | `pvlbx_` | `City/Paradise/VinylListeningBars` |  | done |
| 964 | `par_board_game_cafes` | Board game cafes: big-window cafes with long tables, shelves of games and a coffee counter | `pbgcx_` | `City/Paradise/BoardGameCafes` |  | done |
| 965 | `par_esports_lounges` | Esports lounges: neon gaming halls with screen walls, gamer chairs, a bar and a stage | `pelx_` | `City/Paradise/EsportsLounges` |  | done |
| 966 | `par_vr_arcades` | VR arcades: glossy arcade pods, a viewing lounge with sofas and a juice bar | `pvax_` | `City/Paradise/VrArcades` |  | done |
| 967 | `par_axe_throwing_bars` | Axe and darts bars: lanes behind netting, high-top tables and a long bar | `patbx_` | `City/Paradise/AxeThrowingBars` |  | failed (claim only), requeued as #1064 |
| 968 | `par_shuffleboard_bars` | Shuffleboard bars: long shuffleboard tables, booths and a rooftop deck | `psbx_` | `City/Paradise/ShuffleboardBars` |  | failed (claim only), requeued as #1090 |
| 969 | `par_sports_bars_big_screens` | Sports bars: huge screen walls, stadium-style booths and an open patio | `psbbsx_` | `City/Paradise/SportsBarsBigScreens` |  | done |
| 970 | `par_casino_lounges_strip` | Strip casino lounges: glittering casino halls with tables, a center bar and chandeliers (Vegas) | `pclsx_` | `City/Paradise/CasinoLoungesStrip` |  | failed (claim only), requeued as #1067 |
| 971 | `par_dayclub_mega_pools` | Dayclub mega pools: Vegas-style dayclub pools with cabanas, a DJ booth and daybeds | `pdmpx_` | `City/Paradise/DayclubMegaPools` |  | failed (claim only), requeued as #1073 |
| 972 | `par_champagne_bars_skyline` | Champagne bars: high-rise glass bars with gold accents, velvet seating and skyline views | `pcbsx_` | `City/Paradise/ChampagneBarsSkyline` |  | failed (claim only), requeued as #1069 |
| 973 | `par_caviar_oyster_terraces` | Caviar terraces: marble bar terraces on the water with umbrellas and lounge seating | `pcotx_` | `City/Paradise/CaviarOysterTerraces` |  | failed (claim only), requeued as #1070 |
| 974 | `par_rodeo_boutique_cafes` | Rodeo Drive boutique cafes: luxury storefront cafes with palm-lined patios and valet bays | `prbcx_` | `City/Paradise/RodeoBoutiqueCafes` |  | done |
| 975 | `par_supercar_showroom_lounges` | Supercar showroom lounges: glass showrooms with cars on plinths, a bar and a mezzanine lounge | `psslx_` | `City/Paradise/SupercarShowroomLounges` |  | done |
| 976 | `par_santorini_terraces` | Santorini terraces: whitewashed cliffside terraces with blue domes, cushions and sea views | `pst1x_` | `City/Paradise/SantoriniTerraces` |  | failed (claim only), requeued as #1089 |
| 977 | `par_dubai_dune_lounges` | Dune lounges: carpeted majlis tents on sand with lanterns, fire bowls and low sofas | `pddlx_` | `City/Paradise/DubaiDuneLounges` |  | failed (claim only), requeued as #1076 |
| 978 | `par_gold_souk_arcades` | Gold arcades: covered gold-trim shopping arcades with tea stalls and benches | `pgsax_` | `City/Paradise/GoldSoukArcades` |  | failed (claim only), requeued as #1077 |
| 979 | `par_shave_ice_stands_beach` | Beach shave ice stands: bright Hawaiian stands with picnic tables and shade sails | `psisbx_` | `City/Paradise/ShaveIceStandsBeach` |  | failed (claim only), requeued as #1092 |
| 980 | `par_poke_beach_bars` | Poke beach bars: thatched beach bars serving poke, with stools in the sand and tiki torches | `ppbbx_` | `City/Paradise/PokeBeachBars` |  | done |
| 981 | `par_hula_stages_lagoon` | Lagoon hula stages: open-air stages by a lagoon with torches and tiered lawn seating | `phslx_` | `City/Paradise/HulaStagesLagoon` |  | done |
| 982 | `par_tequila_rooftops` | Tequila rooftops: rooftop bars with agave planters, firepits and sunset seating | `ptr1x_` | `City/Paradise/TequilaRooftops` |  | failed (claim only), requeued as #1093 |
| 983 | `par_dessert_bars_promenade` | Dessert bars: glass-front patisserie bars with counter stools and promenade tables | `pdbp1x_` | `City/Paradise/DessertBarsPromenade` |  | failed (claim only), requeued as #1075 |
| 984 | `par_bubble_tea_plazas` | Bubble tea plazas: kiosks round a plaza with shade trees, benches and swings | `pbtpx_` | `City/Paradise/BubbleTeaPlazas` |  | done |
| 985 | `par_library_lounges` | Library lounges: double-height reading lounges with book walls, armchairs and a coffee bar | `pllx_` | `City/Paradise/LibraryLounges` |  | failed (claim only), requeued as #1013 |
| 986 | `par_escape_room_halls` | Escape room halls: themed fronts in a row, a waiting lounge and a bar | `perhx_` | `City/Paradise/EscapeRoomHalls` |  | done |
| 987 | `par_country_saloons` | Country saloons: dance-hall saloons with a wooden floor, a stage and a long bar | `pcsx_` | `City/Paradise/CountrySaloons` |  | failed (claim only), requeued as #1012 |
| 988 | `par_monorail_station_lounges` | Monorail station lounges: elevated stations with lounge decks and a cafe looking over the city | `pmslx_` | `City/Paradise/MonorailStationLounges` |  | failed (claim only), requeued as #1014 |
| 1012 | `par_country_saloons_v2` | Country saloons (requeued): dance-hall saloons with a wooden floor, a stage and a long bar | `pcs2x_` | `City/Paradise/CountrySaloons2` |  | done |
| 1013 | `par_library_lounges_v2` | Library lounges (requeued): double-height reading lounges with book walls, armchairs and a coffee bar | `pll2x_` | `City/Paradise/LibraryLounges2` |  | done |
| 1014 | `par_monorail_station_lounges_v2` | Monorail station lounges (requeued): elevated stations with lounge decks and a cafe looking over the city | `pmsl2x_` | `City/Paradise/MonorailLounges2` |  | done |
| 1015 | `par_skydeck_infinity_bars` | Skydeck infinity bars: glass-edged rooftop pool bars on the tallest towers with daybeds and city views | `psibx_` | `City/Paradise/SkydeckInfinityBars` |  | done |
| 1016 | `par_athens_terrace_tavernas` | Athens terrace tavernas: stepped white terraces with blue-trim tavernas, olive trees and rooftop views | `patt1x_` | `City/Paradise/AthensTavernas` |  | done |
| 1017 | `par_wave_pool_beach_club` | Wave pool beach club (rideable): a big wave pool with sand beach, cabanas and a swim-up bar the user can swim in | `pwpbx_` | `City/Paradise/WavePoolBeachClub` |  | failed (claim only), requeued as #1096 |
| 1018 | `par_waterslide_tower_park` | Waterslide tower park (rideable): a tall slide tower with tube and body slides into a splash pool, with loungers | `pwst2x_` | `City/Paradise/WaterslideTower` |  | failed (claim only), requeued as #1095 |
| 1019 | `par_jazz_supper_clubs` | Jazz supper clubs: low-lit rooms with a stage, round booths, a brass bar and a street awning | `pjscx_` | `City/Paradise/JazzSupperClubs` |  | failed (claim only), requeued as #1080 |
| 1020 | `par_cigar_lounges_uptown` | Uptown cigar lounges: leather-and-walnut lounges with humidor walls and a sidewalk terrace | `pcl2x_` | `City/Paradise/CigarLoungesUptown` |  | failed (claim only), requeued as #1071 |
| 1021 | `par_neon_karaoke_alley` | Neon karaoke alley: a narrow alley of karaoke bars with vertical neon signs and outdoor stools | `pnkax_` | `City/Paradise/NeonKaraokeAlley` |  | failed (claim only), requeued as #1082 |
| 1022 | `par_rooftop_cinema_lawns` | Rooftop cinema lawns: rooftop lawns with a big screen, beanbags, string lights and a bar cart | `prclx_` | `City/Paradise/RooftopCinemaLawns` |  | failed (claim only), requeued as #1087 |
| 1023 | `par_champagne_garden_bars` | Champagne garden bars: hedge-walled garden bars with fountains, white umbrellas and lounge sofas | `pcgbx_` | `City/Paradise/ChampagneGardens` |  | failed (claim only), requeued as #1068 |
| 1024 | `par_rodeo_drive_promenade` | Rodeo Drive promenade: a palm-lined luxury shopping street with glass storefronts, valet stands and cafe seating | `prdpx_` | `City/Paradise/RodeoPromenade` |  | failed (claim only), requeued as #1086 |
| 1025 | `par_marina_yacht_lounges` | Marina yacht lounges: dockside lounges beside moored superyachts with teak decks and fire tables | `pmylx_` | `City/Paradise/YachtLounges` |  | failed (claim only), requeued as #1081 |
| 1026 | `par_tiki_lagoon_village` | Tiki lagoon village: thatched huts on stilts over a lagoon with walkways, a tiki bar and torches | `ptlvx_` | `City/Paradise/TikiLagoonVillage` |  | failed (claim only), requeued as #1094 |
| 1027 | `par_sky_bridge_bars` | Sky bridge bars: glass bridges between towers with bars and lounge seating in the middle | `psbbx_` | `City/Paradise/SkyBridgeBars` |  | done |
| 1028 | `par_speakeasy_row` | Speakeasy row: a street of hidden-door speakeasies with lantern-lit entries and brick facades | `pspk2x_` | `City/Paradise/SpeakeasyRow` |  | done |
| 1029 | `par_cliffside_cocktail_decks` | Cliffside cocktail decks: wooden decks on the coastal cliffs with cocktail bars and sunset loungers | `pccdx_` | `City/Paradise/CliffDecks` |  | done |
| 1030 | `par_lantern_canal_walk` | Lantern canal walk: a narrow canal with lantern-strung bridges, cafes on both banks and gondola docks | `plcwx_` | `City/Paradise/LanternCanal` |  | done |
| 1031 | `par_hot_spring_lounges` | Hot spring lounges: terraced warm pools with stone edges, steam, lounge chairs and a tea bar | `phslx2_` | `City/Paradise/HotSpringLounges` |  | done |
| 1032 | `par_wine_bar_courtyards` | Wine bar courtyards: vine-covered courtyards with barrel tables, a tasting bar and string lights | `pwbcx_` | `City/Paradise/WineCourtyards` |  | done |
| 1033 | `par_surf_shack_strip` | Surf shack strip: a row of surf shacks and juice bars on the beach with board racks and hammocks | `psssx_` | `City/Paradise/SurfShackStrip` |  | done |
| 1034 | `par_floating_pool_barges` | Floating pool barges: pool barges moored in the bay with a bar, loungers and a gangway to the quay | `pfpbx_` | `City/Paradise/PoolBarges` |  | done |
| 1035 | `par_bowling_lounges` | Bowling lounges: upscale bowling halls with lounge seating, a cocktail bar and big street windows | `pblx2_` | `City/Paradise/BowlingLounges` |  | done |
| 1036 | `par_piano_bars_strip` | Piano bars on The Strip: dueling-piano bars with stage lights, booths and marquee signs | `ppbsx_` | `City/Paradise/PianoBarsStrip` |  | done |
| 1037 | `par_garden_maze_lounges` | Garden maze lounges: hedge mazes with hidden lounges, a fountain center and a garden bar | `pgmlx_` | `City/Paradise/GardenMaze` |  | done |
| 1038 | `par_lagoon_swim_up_suites` | Lagoon swim-up apartments (rideable): apartment blocks whose ground floors open onto a swimmable lagoon with a beach | `plsux_` | `City/Paradise/LagoonSwimUp` |  | done |
| 1039 | `par_sunset_ferris_pier` | Sunset ferris pier: a pier with a big ferris wheel, food stalls, lights and benches over the water | `psfpx_` | `City/Paradise/FerrisPier` |  | done |
| 1040 | `par_night_food_halls` | Night food halls: open-sided food halls with lantern ceilings, communal tables and a cocktail bar | `pnfhx_` | `City/Paradise/NightFoodHalls` |  | done |
| 1041 | `par_island_viewpoint_bars` | Island viewpoint bars: hilltop bars with wraparound decks looking over the city and the sea | `pivbx_` | `City/Paradise/ViewpointBars` |  | done |
| 1042 | `par_lagoon_cliff_jumps` | Lagoon cliff jumps (rideable): rock ledges over a deep lagoon the user can jump from, with a beach and snack hut | `plcjx_` | `City/Paradise/CliffJumps` |  | done |
| 1043 | `par_tropical_rain_gardens` | Tropical rain gardens: misty glass-roof gardens with palms, waterfalls and a lounge cafe | `ptrgx_` | `City/Paradise/RainGardens` |  | done |
| 1044 | `par_overwater_bungalow_bars` | Overwater bungalow bars: bars on stilts over turquoise water with glass floors and hammock nets | `pobbx_` | `City/Paradise/OverwaterBars` |  | done |
| 1045 | `par_streetside_bistros_uptown` | Uptown bistros: corner bistros with wicker chairs, awnings and flower boxes | `psbu2x_` | `City/Paradise/UptownBistros` |  | done |
| 1046 | `par_neon_rooftop_skate` | Neon rooftop rink: a glowing rooftop roller rink with a DJ booth and a snack bar | `pnrsx_` | `City/Paradise/NeonRink` |  | done |
| 1047 | `par_sunken_fire_lounges` | Sunken fire lounges: sunken plaza lounges with fire pits, curved sofas and a bar kiosk | `psflx_` | `City/Paradise/SunkenFireLounges` |  | done |
| 1048 | `par_dubai_fountain_plaza` | Dubai-style fountain plaza: a big choreographed fountain lake ringed by restaurant terraces | `pdfpx_` | `City/Paradise/FountainPlaza` |  | done |
| 1049 | `par_boardwalk_arcades` | Boardwalk arcades: a wooden boardwalk with arcades, ice cream stands and a carousel | `pbwax_` | `City/Paradise/BoardwalkArcades` |  | done |
| 1050 | `par_lazy_river_bars` | Lazy river bars (rideable): a second lazy river with floating bars and tube rental the user can float | `plrbx_` | `City/Paradise/LazyRiverBars` |  | done |
| 1051 | `par_cabana_pool_clubs` | Cabana pool clubs: big resort pools ringed by private cabanas, a DJ deck and palm islands | `pcpcx_` | `City/Paradise/CabanaPoolClubs` |  | done |
| 1052 | `par_glass_elevator_lookouts` | Glass elevator lookouts: outdoor glass lifts up tower faces to lookout bars | `pgelx_` | `City/Paradise/GlassLookouts` |  | done |
| 1053 | `par_flower_market_lanes` | Flower market lanes: lanes of flower stalls under pergolas with cafes and benches | `pfmlx_` | `City/Paradise/FlowerLanes` |  | done |
| 1054 | `par_martini_bars_strip` | Martini bars on The Strip: chrome-and-velvet bars with big windows onto the boulevard | `pmbsx_` | `City/Paradise/MartiniBars` |  | done |
| 1055 | `par_rooftop_golf_simulators` | Rooftop golf lounges: rooftop driving nets and simulator bays with a lounge bar | `prgsx2_` | `City/Paradise/RooftopGolf` |  | done |
| 1056 | `par_poolside_supper_clubs` | Poolside supper clubs: dinner terraces around lit pools with a band stage | `ppscx2_` | `City/Paradise/PoolsideSupper` |  | done |
| 1057 | `par_rum_bar_docks` | Rum bar docks: dockside rum bars with barrels, rope lights and boat moorings | `prbdx_` | `City/Paradise/RumDocks` |  | done |
| 1058 | `par_glow_beach_nights` | Glow beach: a beach with glowing paths, light-up loungers and a night bar | `pgbnx_` | `City/Paradise/GlowBeach` |  | done |
| 1059 | `par_terrace_steps_cafes` | Terrace step cafes: wide public steps lined with cafes and seating looking over the bay | `ptscx_` | `City/Paradise/StepCafes` |  | done |
| 1060 | `par_gondola_sky_line` | Sky gondola (rideable): a cable gondola from the marina to a hilltop lounge | `pgslx_` | `City/Paradise/SkyGondola` |  | done |
| 1061 | `par_mansion_pool_parties` | Mansion pool decks: mansion estates with infinity pools, lawns and party pavilions | `pmppx_` | `City/Paradise/MansionPools` |  | done |
| 1062 | `par_beach_cinema` | Beach cinema: a big screen on the sand with daybeds and a popcorn bar | `pbcix_` | `City/Paradise/BeachCinema` |  | done |
| 1063 | `par_harbor_light_promenade` | Harbor light promenade: a lit harbor walk with light art, kiosks and benches | `phlpx_` | `City/Paradise/HarborLights` |  | done |
| 1064 | `par_axe_throwing_bars_v2` | Axe and darts bars (requeued): lanes behind netting, high-top tables and a long bar | `patb2x_` | `City/Paradise/AxeThrowingBars2` |  | done |
| 1065 | `par_botanical_dome_cafes_v2` | Botanical dome cafes (requeued): glass domes full of palms and ferns with cafe tables and a coffee bar inside | `pbdc2x_` | `City/Paradise/BotanicalDomes2` |  | done |
| 1066 | `par_canal_gelato_walks_v2` | Canal gelato walks (requeued): canal-side promenades with gelato kiosks, cafe tables under awnings and little footbridges | `pcgw2x_` | `City/Paradise/GelatoWalks2` |  | done |
| 1067 | `par_casino_lounges_strip_v2` | Strip casino lounges (requeued): glittering casino halls with tables, a center bar and chandeliers (Vegas) | `pcls2x_` | `City/Paradise/CasinoLoungesStrip2` |  | done |
| 1068 | `par_champagne_garden_bars_v2` | Champagne garden bars (requeued): hedge-walled garden bars with fountains, white umbrellas and lounge sofas | `pcgb2x_` | `City/Paradise/ChampagneGardens2` |  | done |
| 1069 | `par_champagne_bars_skyline_v2` | Champagne bars (requeued): high-rise glass bars with gold accents, velvet seating and skyline views | `pcbs2x_` | `City/Paradise/ChampagneBarsSkyline2` |  | done |
| 1070 | `par_caviar_oyster_terraces_v2` | Caviar terraces (requeued): marble bar terraces on the water with umbrellas and lounge seating | `pcot2x_` | `City/Paradise/CaviarOysterTerraces2` |  | done |
| 1071 | `par_cigar_lounges_uptown_v2` | Uptown cigar lounges (requeued): leather-and-walnut lounges with humidor walls and a sidewalk terrace | `pcl3x_` | `City/Paradise/CigarLoungesUptown2` |  | done |
| 1072 | `par_courtyard_pools_old_town_v2` | Courtyard pools in old town hotels (requeued): arched stone courtyards around a tiled pool with palms and a bar | `pcpo2x_` | `City/Paradise/OldTownPools2` |  | done |
| 1073 | `par_dayclub_mega_pools_v2` | Dayclub mega pools (requeued): Vegas-style dayclub pools with cabanas, a DJ booth and daybeds | `pdmp2x_` | `City/Paradise/DayclubMegaPools2` |  | done |
| 1074 | `par_desert_camps_v2` | Desert camp lounges on the dry outskirts slopes (requeued): low tents with open sides, rugs and floor cushions, fire bowls, lanterns, a dune viewing deck | `pdc2x_` | `City/Paradise/DesertCamps2` |  | done |
| 1075 | `par_dessert_bars_promenade_v2` | Dessert bars (requeued): glass-front patisserie bars with counter stools and promenade tables | `pdbp2x_` | `City/Paradise/DessertBarsPromenade2` |  | done |
| 1076 | `par_dubai_dune_lounges_v2` | Dune lounges (requeued): carpeted majlis tents on sand with lanterns, fire bowls and low sofas | `pddl2x_` | `City/Paradise/DubaiDuneLounges2` |  | done |
| 1077 | `par_gold_souk_arcades_v2` | Gold arcades (requeued): covered gold-trim shopping arcades with tea stalls and benches | `pgsa2x_` | `City/Paradise/GoldSoukArcades2` |  | done |
| 1078 | `par_harbor_lounges_glass_v2` | Glass harbor lounges on pontoons (requeued): floating glass rooms with sofas and a bar, linked by gangways | `phlg2x_` | `City/Paradise/HarborGlassLounges2` |  | done |
| 1079 | `par_irish_pubs_harbor_v2` | Harbor Irish pubs (requeued): stone-front pubs with green awnings, booths and a beer garden at the back | `piph2x_` | `City/Paradise/IrishPubsHarbor2` |  | done |
| 1080 | `par_jazz_supper_clubs_v2` | Jazz supper clubs (requeued): low-lit rooms with a stage, round booths, a brass bar and a street awning | `pjsc2x_` | `City/Paradise/JazzSupperClubs2` |  | done |
| 1081 | `par_marina_yacht_lounges_v2` | Marina yacht lounges (requeued): dockside lounges beside moored superyachts with teak decks and fire tables | `pmyl2x_` | `City/Paradise/YachtLounges2` |  | done |
| 1082 | `par_neon_karaoke_alley_v2` | Neon karaoke alley (requeued): a narrow alley of karaoke bars with vertical neon signs and outdoor stools | `pnka2x_` | `City/Paradise/NeonKaraokeAlley2` |  | done |
| 1083 | `par_piano_lounges_waterfront_v2` | Waterfront piano lounges (requeued): glass-walled lounges with a grand piano, low sofas and water views | `ppwl2x_` | `City/Paradise/PianoLounges2` |  | done |
| 1084 | `par_podium_beaches_v2` | Private man-made beaches on the apartment podiums (requeued): white sand, a shallow lagoon pool with a gentle wave edge, cabanas, palms, a pool bar | `ppb2x_` | `City/Paradise/PodiumBeaches2` |  | done |
| 1085 | `par_quay_side_brasseries_v2` | Quay-side brasseries (requeued): glass-fronted brasseries on the old harbor quay with awnings and terrace tables | `pqbr2x_` | `City/Paradise/QuayBrasseries2` |  | done |
| 1086 | `par_rodeo_drive_promenade_v2` | Rodeo Drive promenade (requeued): a palm-lined luxury shopping street with glass storefronts, valet stands and cafe seating | `prdp2x_` | `City/Paradise/RodeoPromenade2` |  | done |
| 1087 | `par_rooftop_cinema_lawns_v2` | Rooftop cinema lawns (requeued): rooftop lawns with a big screen, beanbags, string lights and a bar cart | `prcl2x_` | `City/Paradise/RooftopCinemaLawns2` |  | done |
| 1088 | `par_sculpture_garden_plazas_v2` | Sculpture garden plazas (requeued): open plazas with large abstract sculptures, benches, shade trees and a kiosk cafe | `psgp2x_` | `City/Paradise/SculptureGardens2` |  | done |
| 1089 | `par_santorini_terraces_v2` | Santorini terraces (requeued): whitewashed cliffside terraces with blue domes, cushions and sea views | `pst2x_` | `City/Paradise/SantoriniTerraces2` |  | done |
| 1090 | `par_shuffleboard_bars_v2` | Shuffleboard bars (requeued): long shuffleboard tables, booths and a rooftop deck | `psb2x_` | `City/Paradise/ShuffleboardBars2` |  | done |
| 1091 | `par_slide_towers_v2` | Absurd water-slide towers on the apartment towers (requeued): tube slides spiralling from a roof deck down into the podium pools, a launch cabin, a splash pool, lifeguard chairs | `pst3x_` | `City/Paradise/SlideTowers2` |  | done |
| 1092 | `par_shave_ice_stands_beach_v2` | Beach shave ice stands (requeued): bright Hawaiian stands with picnic tables and shade sails | `psisb2x_` | `City/Paradise/ShaveIceStandsBeach2` |  | done |
| 1093 | `par_tequila_rooftops_v2` | Tequila rooftops (requeued): rooftop bars with agave planters, firepits and sunset seating | `ptr2x_` | `City/Paradise/TequilaRooftops2` |  | done |
| 1094 | `par_tiki_lagoon_village_v2` | Tiki lagoon village (requeued): thatched huts on stilts over a lagoon with walkways, a tiki bar and torches | `ptlv2x_` | `City/Paradise/TikiLagoonVillage2` |  | done |
| 1095 | `par_waterslide_tower_park_v2` | Waterslide tower park (rideable) (requeued): a tall slide tower with tube and body slides into a splash pool, with loungers  | `pwst3x_` | `City/Paradise/WaterslideTower2` |  | open |
| 1096 | `par_wave_pool_beach_club_v2` | Wave pool beach club (rideable) (requeued): a big wave pool with sand beach, cabanas and a swim-up bar the user can swim in | `pwpb2x_` | `City/Paradise/WavePoolBeachClub2` |  | done |
| 1097 | `par_sphere_concert_dome` | Vegas-style sphere venue: a giant glowing LED sphere concert hall with a plaza bar ring around it | `pscdx_` | `City/Paradise/SphereVenue` |  | done |
| 1098 | `par_vegas_wedding_chapels` | Wedding chapel row: little neon wedding chapels with garden arches and a champagne lounge | `pvwcx_` | `City/Paradise/WeddingChapels` |  | done |
| 1099 | `par_magic_show_theaters` | Magic show theaters: small velvet theaters with marquee lights and a lobby cocktail bar | `pmstx_` | `City/Paradise/MagicTheaters` |  | done |
| 1100 | `par_neon_sign_garden` | Neon sign garden: a walk-through yard of giant vintage neon signs with a night bar | `pnsgx_` | `City/Paradise/NeonSignGarden` |  | done |
| 1101 | `par_cuban_cafe_windows` | Miami cafe windows: Cuban coffee walk-up windows with stools, domino tables and murals | `pccwx_` | `City/Paradise/CafeWindows` |  | done |
| 1102 | `par_flamingo_gardens` | Pink flamingo gardens: lagoon gardens with flamingo statues, pink pavilions and a juice bar | `pfg2x_` | `City/Paradise/FlamingoGardens` |  | done |
| 1103 | `par_blues_clubs_riverwalk` | Chicago blues clubs: brick blues bars with small stages and river patios | `pbcrx_` | `City/Paradise/BluesClubs` |  | done |
| 1104 | `par_deep_dish_pizzerias` | Deep dish pizzerias: corner pizzerias with red booths, sidewalk tables and beer taps | `pddpx_` | `City/Paradise/DeepDish` |  | done |
| 1105 | `par_lakefront_beach_houses` | Lakefront beach houses: Chicago-style beach houses with rooftop decks, volleyball and a grill bar | `plbhx_` | `City/Paradise/BeachHouses` |  | done |
| 1106 | `par_walk_of_fame` | Walk of fame boulevard: a star-paved boulevard with red-carpet cafes and a photo plaza | `pwofx_` | `City/Paradise/WalkOfFame` |  | done |
| 1107 | `par_black_sand_beach` | Black sand beach: a dark volcanic beach cove with fire bowls, a shack bar and hammocks | `pbsbx_` | `City/Paradise/BlackSandBeach` |  | done |
| 1108 | `par_volcano_view_lounges` | Volcano view lounges: hillside lava-rock lounges with glowing fire features and long views | `pvvlx_` | `City/Paradise/VolcanoLounges` |  | done |
| 1109 | `par_dhow_cruise_docks` | Dhow cruise docks: Dubai wooden dhow dinner boats moored at lantern-lit docks | `pdcdx_` | `City/Paradise/DhowDocks` |  | done |
| 1110 | `par_shisha_lounges` | Shisha lounges: Arabic courtyard lounges with low sofas, rugs, lanterns and fountains | `pslx_` | `City/Paradise/ShishaLounges` |  | done |
| 1111 | `par_riad_courtyards` | Riad courtyards: Moroccan tiled courtyards with plunge pools, orange trees and a tea bar | `prc2x_` | `City/Paradise/RiadCourtyards` |  | done |
| 1112 | `par_italian_piazzas` | Italian piazzas: stone piazzas with a central fountain, gelato and wine bar terraces | `pipx_` | `City/Paradise/ItalianPiazzas` |  | done |
| 1113 | `par_greek_windmill_bars` | Windmill bars: white Greek windmills turned into hilltop bars with sunset terraces | `pgwbx_` | `City/Paradise/WindmillBars` |  | done |
| 1114 | `par_flamenco_tablaos` | Flamenco halls: tiled Spanish halls with a dance stage, tapas counters and patio seating | `pft2x_` | `City/Paradise/FlamencoHalls` |  | done |
| 1115 | `par_samba_clubs` | Samba clubs: bright Rio-style dance clubs with a percussion stage and a street-side bar | `psc2x_` | `City/Paradise/SambaClubs` |  | done |
| 1116 | `par_sake_bars` | Sake bars: lantern-lit Japanese bars with wooden counters and small garden patios | `psb3x_` | `City/Paradise/SakeBars` |  | done |
| 1117 | `par_brewery_taprooms` | Brewery taprooms: big copper-tank taprooms with long tables and outdoor lawn games | `pbt2x_` | `City/Paradise/BreweryTaprooms` |  | done |
| 1118 | `par_retro_diners` | Retro diners: chrome fifties diners with neon, booths, jukeboxes and a parking lot hangout | `prdx_` | `City/Paradise/RetroDiners` |  | done |
| 1119 | `par_padel_clubs` | Padel clubs: glass padel courts with a clubhouse bar and shaded terraces | `ppc2x_` | `City/Paradise/PadelClubs` |  | done |
| 1120 | `par_rooftop_basketball` | Rooftop courts: basketball courts on rooftops with bleachers, a juice bar and skyline views | `prb2x_` | `City/Paradise/RooftopCourts` |  | done |
| 1121 | `par_sauna_docks` | Sauna docks: wooden floating saunas on the water with plunge ladders and a fire-pit lounge | `psdx_` | `City/Paradise/SaunaDocks` |  | done |
| 1122 | `par_glass_bottom_boats` | Glass-bottom boat docks: reef boat docks with a waiting lounge and a seafood shack | `pgbb2x_` | `City/Paradise/GlassBottomBoats` |  | done |
| 1123 | `par_pirate_ship_bar` | Pirate ship bar (walkable): a big moored pirate ship with decks, rigging and a bar the user can board | `ppsb2x_` | `City/Paradise/PirateShipBar` |  | done |
| 1124 | `par_underwater_dining` | Underwater dining: a glass-dome restaurant under the lagoon reached by a glass tunnel | `pudx_` | `City/Paradise/UnderwaterDining` |  | done |
| 1125 | `par_circus_tents` | Circus tents: striped big-top tents with aerial rigs, a midway and a cocktail lounge | `pctx_` | `City/Paradise/CircusTents` |  | done |
| 1126 | `par_silent_disco_lawns` | Silent disco lawns: glowing lawns with DJ pods, light poles and lounge beanbags | `psdlx_` | `City/Paradise/SilentDisco` |  | done |
| 1127 | `par_slide_apartments` | Slide apartments: apartment towers with a spiral tube slide from the roof down to a resort pool | `psax_` | `City/Paradise/SlideApartments` |  | done |
| 1128 | `par_moat_river_apartments` | Moat apartments: apartment blocks ringed by a rideable lazy river with swim-up bars | `pmrax_` | `City/Paradise/MoatApartments` |  | done |
| 1129 | `par_treetop_apartments` | Treetop apartments: apartment pods in giant trees linked by rope bridges, with a canopy bar | `ptax_` | `City/Paradise/TreetopApartments` |  | done |
| 1130 | `par_cat_cafes` | Cat cafes: cozy cafes with window seats, climbing shelves and sidewalk tables | `pccx_` | `City/Paradise/CatCafes` |  | done |
| 1131 | `par_waffle_crepe_street` | Waffle and crepe street: a pedestrian lane of dessert stands, fairy lights and bistro tables | `pwcsx_` | `City/Paradise/CrepeStreet` |  | done |

## Fable notes pass, Dec 14 (Ryan)

Ryan, Dec 14: "do a Fable 5.2 pass on the entire city to take notes on what's broken, missing, wrong or needs changed. Put together that list and give that instruction to our free models. Similar to what we did before."

Fable looked over the whole city in the editor (54 pictures) and wrote one row per fix. The full notes and pictures are in
blacksite-comms: `notes/city-fable-notes-2026-12-14.md` and `screenshots/fable-notes-2026-12-14/`. Free models take these like any other
open row. Each row says where (world x, y in cm), what is wrong, what to do and what done looks like. Positions are read off
pictures, so treat them as good to about 20 m and find the exact pieces by label or with `city_clear`.

- **Add-only rows** build new pieces under the row's own prefix and never delete, move, hide or edit another job's actors.
  Where a row says to cover an old piece, read that piece's bounds by its label and build your shell round it.
- **Script-fix rows** hand in `fix_<script>.py`, a corrected copy of the owning script with only the named thing changed,
  the way the earlier `fix_` rows did. They keep the owning script's prefix; the prefix in the row is for any new pieces.
- Not in these rows: the three empty downtown tower lots (they stay empty for real towers), the office and tower interior,
  and anything that only needs a merged script run on the PC (see the notes file for that list).

| # | Job id | What | Label prefix | Folder | Needs | Status |
|---|---|---|---|---|---|---|
| 1132 | `fix_dt_intersection_paint` | Downtown (low). Where: the downtown intersections inside x -42000..-17000, y -12000..13000, for example the one centred near (-41600, -700). Wrong: each crossing is a bare square of asphalt about 40 m across with no stop lines, lane arrows or turn lanes, so it reads unfinished at street level. Do: lay thin road paint 0.5 cm above the asphalt on every approach (stop line, lane arrows, centre line carried through) and two small planted refuge islands on each crossing wider than 30 m, clear of every car path. Done: from (-43000, -500, -3450) looking +x every approach has a stop line and arrows and no piece sits in a driving lane. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fdipx_` | `City/Fix/Downtown/Intersections` |  | open |
| 1133 | `fix_uptown_mound_houses` | Uptown (high). Where: the dirt mound in the grid at x -56000..-28000, y 22000..50000 (worst round (-50000, 27000)). Wrong: about 25 plain grey-blue boxes and gable blocks with no material stand on the dirt as a whitebox village (old `promx_house_*`, `promx_garage_*`, `promx_basement_*` pieces). Do: read each grey piece's bounds by label and build a real house shell round it under your prefix, 10 cm bigger on every side so the grey box is fully inside: stucco or stone walls, tiled roof, windows, door, a terrace with seating; never touch the grey piece itself. Done: from (-56000, 24000, 500) looking yaw 25 no plain grey box is visible, only finished houses. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fumhx_` | `City/Fix/Uptown/MoundHouses` |  | open |
| 1134 | `fix_uptown_mound_ground` | Uptown (high). Where: the same mound, x -56000..-28000, y 22000..50000. Wrong: the whole hill is bare brown dirt in the middle of the city, with cars parked on the dirt and loose paving slabs. Do: dress it as a hill park without changing the landscape: grass terraces held by low stone walls, stair paths from each surrounding street to the top, gravel drives under the parked cars, shrubs, palms and trees, and one hilltop lounge terrace with a bar and city view near (-38000, 36000). Done: from (-68000, 36000, 10000) looking +x the mound reads green and terraced with paths, and no bare dirt band wider than 5 m remains. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fumgx_` | `City/Fix/Uptown/MoundGround` |  | open |
| 1135 | `fix_uptown_mound_street_ends` | Uptown (medium). Where: the streets that run into the mound, near (-54000, 36000), (-41600, 24000) and (-41600, 48300). Wrong: each street stops dead against the dirt slope with no kerb, turning place or way up. Do: finish each end with a small paved turning circle with a kerb, bollards, two benches, a lamp and a wide public stair up the slope that meets the mound paths. Done: each of the three ends shows a closed kerb line and a stair, and no asphalt edge runs raw into dirt. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fumsx_` | `City/Fix/Uptown/MoundStreets` |  | open |
| 1136 | `fix_bay_floating_boxes` | Bay / ship channel (high). Where: the ship channel at x 27500..35500, y 36000..41000, and the east bank beside it near (24000, 43000). Wrong: about ten plain grey cubes hang in the air 10 to 20 m above the water (old far-coast house boxes, label `bay_coast_coast_house_*`, left behind when the channel was dug). Do: read each cube's bounds by label and turn it into an overwater villa under your prefix: a shell 10 cm bigger than the cube with walls, roof, windows and a deck, on timber piles down into the water, joined by a boardwalk to the east bank with a small dock bar; never touch the cube itself. Done: from (22000, 35000, 1500) looking yaw 15 no bare grey cube is visible and every villa stands on piles. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fbfbx_` | `City/Fix/Bay/FloatingBoxes` |  | open |
| 1137 | `fix_hills_access_north_shore` | North shore hills (high). Where: the hillside venues north of the Marina, x -3000..26000, y 42000..72000 (pool decks, cliff pools, beach clubs on white pads). Wrong: about a dozen venues sit alone on the bare slope with no path, stair or road to any of them. Do: build a lit path network on the ground from the road stub near (-4500, 47000) to every pad: stone stairs and switchback paths 3 m wide with handrails, lamps every 12 m and a rest terrace with benches halfway up each climb. Done: every pad in the box has a path from its edge down to the road, and no path crosses water or runs through a pad. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fhanx_` | `City/Fix/Hills/AccessNorth` |  | open |
| 1138 | `fix_hills_access_east_of_neon` | Neon District hills (high). Where: the slope east of the Neon pad, x 40000..52000, y -8000..24000 (lookouts, fire pits, hammock bars, villas). Wrong: the venues are scattered on bare hillside with nothing joining them to the Neon District or to each other. Do: build stone stairs and switchback paths with handrails and lamps from the pad's east edge near (40000, 2000) up to every venue, and a small funicular-style stair plaza with a kiosk bar at the bottom. Done: every venue in the box can be reached on a path from the Neon pad. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fhaex_` | `City/Fix/Hills/AccessEast` |  | open |
| 1139 | `fix_hills_access_hot_springs` | West bay hills (medium). Where: the slope west of the Neon pad up to the hot springs, x 32000..66000, y -32000..-12000 (hill village near (35000, -18000), hot springs near (61800, -16500), cliff and infinity bars). Wrong: pads and the village sit on bare slope with no road or path between them or down to the lawn at (30000, -22000). Do: build a 4 m lit hill path from the lawn edge up through the village to the hot springs, with side stairs to each pad, handrails, lamps, two lookout benches and a shuttle stop at the bottom. Done: every pad and the hot springs connect by path to the lawn edge. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fhawx_` | `City/Fix/Hills/AccessWest` |  | open |
| 1140 | `fix_hills_pad_plinths` | Bay hills (medium). Where: every Paradise venue pad on the bay hills: x -3000..26000, y 42000..72000; x 32000..66000, y -32000..24000. Wrong: the white pads stick out of the slope with the downhill side hanging in the air and an open underside. Do: under each pad add a stone-clad plinth under your prefix from 5 cm below the pad underside down to 50 cm below the lowest ground under it, on all four sides, with a planted bank at the foot. Done: from (2000, 42000, 4000) looking yaw 55 no pad shows daylight or an open underside beneath it. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fhppx_` | `City/Fix/Hills/Plinths` |  | open |
| 1141 | `fix_hills_venue_gardens` | Bay hills (medium). Where: round each hillside venue on the bare brown hills (same boxes as the plinth row). Wrong: each venue is a lit white pad on flat brown dirt, with no planting at all. Do: plant a garden island 40 to 60 m round every pad with instanced shrubs, grasses, boulders, palms and a few trees, thinning out toward the edge so it fades into the hill; one InstancedStaticMeshComponent per plant type; nothing on a pad, path or water. Done: from (50000, -26000, 14000) looking yaw 38 every pad sits in green, and the instance count is logged. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fhvgx_` | `City/Fix/Hills/Gardens` |  | open |
| 1142 | `fix_neon_tower_facades` | Neon District (medium). Where: the Neon District towers on the east pad, x 24000..40000, y -10000..12000. Wrong: the tower walls are flat white with random black window blocks, so from the bay they read like a QR code, well under the district's street-level quality. Do: hand in `fix_bayx_east_towers.py`, a copy of `bayx_east_towers.py` (prefix `bxet_`) with only the facade changed: a real glass curtain wall with floor bands and mullions, windows in even rows, about a third lit warm or violet. Done: from (8000, 1000, 9000) looking +x the towers read as glass towers with regular floors and no random black blocks. Script fix in the style of the earlier `fix_` rows: change only what is named, keep the script's own prefix and everything else as it is (RULES.md). | `fntfx_` | `City/Fix/Neon/Towers` |  | open |
| 1143 | `fix_neon_sign_ultraviolet` | Neon District (low). Where: the bar sign on the canal walk near (25500, 2500), seen from (25000, 1000) looking +x. Wrong: the sign reads `ULT T VIOLET`: letters overlap and two are missing. Do: hand in `fix_par_neon_arcades.py`, a copy of `par_neon_arcades.py` (prefix `pnax_`) with only the sign text fixed so ULTRAVIOLET is one word with even spacing, sized to fit its board with a 10 percent margin; check every other sign string in the script the same way. Done: the sign reads ULTRAVIOLET with no overlapping letters. Script fix in the style of the earlier `fix_` rows: change only what is named, keep the script's own prefix and everything else as it is (RULES.md). | `fnsux_` | `City/Fix/Neon/Signs` |  | open |
| 1144 | `fix_rw_fountain_jets` | River Walk (low). Where: the island plaza pools round (8300, -26700). Wrong: the fountain nozzles are bare white pegs standing in the water with no jets. Do: add a water jet on each peg under your prefix: a thin translucent column 1.5 to 3 m tall with a splash ring at the base and a small warm light, heights stepped in a pattern round the plaza. Done: from (8300, -26700, -3350) looking yaw 200 every peg carries a jet. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `frfjx_` | `City/Fix/RiverWalk/Jets` |  | open |
| 1145 | `fix_rw_lounge_interiors` | River Walk (medium). Where: the outer-bank buildings of the River Walk, starting with the unit round (15000, -18000). Wrong: inside, the units are empty shells with a blurred glowing picture for windows, so a visitor who walks in finds nothing. Do: fit out six units as real lounges under your prefix: bar counter, back bar, sofas and low tables, pendant lights, rugs and plants, all inside the shell and clear of the doors. Done: from inside the unit at (15000, -18000, -3300) a furnished lounge is visible, and six units are logged. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `frlix_` | `City/Fix/RiverWalk/Interiors` |  | open |
| 1146 | `fix_bayfront_giant_bulbs` | Bayfront (medium). Where: the pavilion on Bay Drive at (-7500, -2000). Wrong: its hanging light bulbs are about 1.5 m tall, as big as a car. Do: find the script that builds the pavilion (search `unreal/Scripts` and the run logs for a pavilion or pergola with pendant or Edison bulbs near (-7500, -2000)) and hand in `fix_<script>.py` with only the bulb size changed to 25 cm or less, cords and shades scaled to match. Done: from (-7500, -2000, -3450) looking +y no bulb is taller than 30 cm. Script fix in the style of the earlier `fix_` rows: change only what is named, keep the script's own prefix and everything else as it is (RULES.md). | `fbgbx_` | `City/Fix/Bayfront/Bulbs` |  | open |
| 1147 | `fix_strip_boulevard_frontage` | The Strip (high). Where: the Strip boulevard, y -49500..-46500, x -62000..-20000, and the lots facing it. Wrong: the boulevard is an empty six-lane road between lawns: no marquees, casino fronts, neon or crowds, nothing like the Bellagio end of Vegas (held job 241 re-checked Dec 14: still missing). Do: line both sides with add-only frontage on the lawn edges: porte-cochere canopies, lit marquee towers every 60 m, neon blade signs, palm rows with uplights, pavement cafes and two fountain forecourts, never on the road or on a built lot. Done: from (-52000, -48440, -2780) looking +x both sides show continuous lit frontage for 300 m. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fsbfx_` | `City/Fix/Strip/Frontage` |  | open |
| 1148 | `fix_oldtown_street_terraces` | Old Town (medium). Where: Old Town's main street along y -85100, x -52000..-20000. Wrong: the old quarter is cut by a six-lane asphalt road with nothing on it, so it does not feel like an old town. Do: build a raised cobble terrace 2 cm above the asphalt over the outer lane on each side: cafe tables under awnings, planters, bollards, lantern posts and string lights across the street every 25 m; leave the middle four lanes clear. Done: from (-48000, -85100, -1000) looking +x both kerbs carry terraces with seating and lights overhead. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fostx_` | `City/Fix/OldTown/Terraces` |  | open |
| 1149 | `fix_sports_arena_lot` | Sports Quarter (medium). Where: the surface car park beside the arena, about x -97000..-90000, y -86000..-80000. Wrong: a bare asphalt field with white blotches, open to the street. Do: hide and soften it add-only: tree rows between the bays, shade canopies over the middle rows, a hedge and low wall on the street edges, and a fan plaza on the arena side with food trucks, beer-garden tables and string lights. Done: from (-86000, -84000, 3500) looking yaw 222 the lot reads as a planted car park with a fan plaza. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fsalx_` | `City/Fix/Sports/ArenaLot` |  | open |
| 1150 | `fix_sports_bare_lots` | Sports Quarter (medium). Where: the empty lots of the Sports Quarter, x -100000..-75000, y -97000..-70000. Wrong: most lots are bare ochre ground with one small box building. Do: fill the clear part of each lot with things to do: tennis and padel courts, a five-a-side pitch, a skate bowl, a running loop, lawns with shade trees, and a sports bar terrace on each block corner. Done: from (-86000, -68000, 8000) looking -y no lot is more than a third bare ground. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fsblx_` | `City/Fix/Sports/Lots` |  | open |
| 1151 | `fix_west_edge_promenade` | West edge (high). Where: the city's west edge, the line x = -101000 from y -97000 to y -7000. Wrong: the lawn stops in a ruler-straight line and drops into the ocean: no seawall, beach or walk. Do: build a waterfront along the edge under your prefix: a stepped stone seawall, a 10 m promenade with palms, lamps and benches, four sunset decks out over the water with bars and daybeds, and three pocket sand beaches with stairs down. Done: from (-90000, -40000, 5000) looking yaw -150 the edge reads as a designed waterfront with no raw lawn-to-water line. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fwepx_` | `City/Fix/WestEdge/Promenade` |  | open |
| 1152 | `fix_west_cliff_foot` | Northwest edge (medium). Where: the foot of the cliff behind the western blocks, x -104000..-100000, y -5000..80000. Wrong: a bare vertical cliff wall rises straight behind the blocks, and the blocks themselves stand on bare brown dirt. Do: screen and use the cliff foot add-only: a dense belt of tall trees and climbers on trellis along the foot, lawn and paving over the dirt between the blocks, and three cliff-side lounge terraces with fire pits and uplights on the rock. Done: from (-93000, 30000, 9000) looking yaw 180 trees cover the lower third of the wall and no dirt shows between the blocks. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fwcfx_` | `City/Fix/WestEdge/CliffFoot` |  | open |
| 1153 | `fix_south_shore_beach_clubs` | South shore (high). Where: the south shore sand strip, y -103500..-99500, x -95000..-15000. Wrong: a kilometre of bare sand with nothing on it but two gateway arches; no beach job covers this shore. Do: build five beach clubs spaced along it: a beachside pool with a swim-up bar, cabanas, daybeds, umbrellas, a gazebo, fire pits and a boardwalk bar each, plus umbrella rows and a timber walk joining them; keep 5 m back from the water line and off the road. Done: from (-75000, -99500, 1500) looking +x at least two clubs are in view and five are logged. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fssbx_` | `City/Fix/SouthShore/Beach` |  | open |
| 1154 | `fix_meadow_paths` | West meadow (medium). Where: the open meadow west of the River Walk, x -5000..35000, y -100000..-42000, with one terraced bar alone near (11500, -54500). Wrong: about 30 hectares of empty grass between downtown and the coast, and the one venue has no path to it. Do: lay a park path network on the ground: a 5 m main walk from the River Walk edge near (8000, -40000) to the bar and on to the coast at (15000, -103000), side loops, lamps every 15 m, benches, picnic lawns and four small pavilions with seating. Done: from (-6000, -70000, 8000) looking +x the paths are visible and the bar is joined to the River Walk. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fmdpx_` | `City/Fix/Meadow/Paths` |  | open |
| 1155 | `fix_meadow_coast_beach` | West meadow (medium). Where: the ocean shore of the meadow, y -108000..-103000, x -5000..40000. Wrong: the best ocean frontage near downtown is bare grass down to the water. Do: build three beach clubs with sand aprons laid over the grass: pools with swim-up bars, cabanas, gazebos, daybeds, a pier bar and a sunset stage, joined by a boardwalk. Done: from (-6000, -70000, 8000) looking +x the shore shows sand and three clubs. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fmcbx_` | `City/Fix/Meadow/Beach` |  | open |
| 1156 | `fix_ne_empty_blocks` | Northeast / Wellness (high). Where: the north-east blocks, x -52000..-12000, y 55000..86000. Wrong: eight blocks are lawn with one small object each, so the whole quarter reads empty. Do: on the clear part of each block build one hangout venue fitting the Wellness Quarter: a thermal pool garden, a tea house, a yoga lawn with a juice bar, a rooftop-style pergola lounge, each with seating for 20 or more, lights and planting. Done: from (-30000, 56000, 8000) looking +y every block shows a venue and no block is more than half empty lawn. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fnebx_` | `City/Fix/Northeast/Blocks` |  | open |
| 1157 | `fix_outskirt_road_ends` | Northeast edge (medium). Where: the road stubs that stop in the grass near (-6000, 60400), (-6000, 73400), (-6000, 85750) and (-4500, 47000). Wrong: each road ends raw in the grass at the hill foot with no kerb or reason to be there. Do: close each end with a paved lookout circle: kerb, bollards, a low wall, benches facing the view, a lamp and a small kiosk bar. Done: all four ends show a closed kerb and a lookout. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `forex_` | `City/Fix/Northeast/RoadEnds` |  | open |
| 1158 | `fix_east_outskirt_plinths` | Northeast edge (medium). Where: the houses and venue pads on the open slope east of the grid, x -62000..-56000, y 62000..83000. Wrong: their flat pads overhang the slope, with one side floating above the ground. Do: add a stone plinth under each pad from 5 cm below its underside to 50 cm below the lowest ground under it, steps from the pad down to the nearest road, and planting round the base. Done: from (-70000, 56000, 8000) looking yaw 40 no pad edge floats. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `feopx_` | `City/Fix/Northeast/Plinths` |  | open |
| 1159 | `fix_ocean_surface` | Ocean (high). Where: the open ocean west and south of the city (everything outside the bay: x below -101000, and y below -104000). Wrong: the sea is a flat matte blue sheet with no waves, reflections or shore foam, next to a bay that has real water. Do: lay your own water sheets 2 cm above the flat blue using the same water material the bay uses (read it from `bay_water_A`; do not edit that material), and add a soft white foam strip along the south and west shore lines. Done: from (-75000, -99500, 1500) looking +x the ocean shows waves and reflections like the bay, with no flicker. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `focsx_` | `City/Fix/Ocean/Surface` |  | open |
| 1160 | `fix_marina_shopfronts` | The Marina (low). Where: the ground-floor units on the Marina pad's main street, x -2000..9000, y 26000..40000. Wrong: most units are empty white boxes behind glass. Do: fit out eight units add-only so they read as open: a yacht-club lounge, a wine bar, a gelato shop, a gallery and so on, each with a counter, seating, shelves or art, warm lights and a blade sign outside. Done: from (-1500, 32500, -3420) looking +x the units on both sides show furnished interiors. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fmsfx_` | `City/Fix/Marina/Shopfronts` |  | open |
| 1161 | `fix_arts_roof_terraces` | Arts District (medium). Where: the flat roofs of the Arts District blocks, x -96000..-60000, y -20000..12000. Wrong: every roof is an empty dark slab and the district reads as plain white boxes, with nothing that says art. Do: on twelve roofs build rooftop terraces: a sculpture garden, an open-air gallery bar, a cinema deck, pergolas, planters and string lights, with a glass rail at the edge, and put one large sculpture on the forecourt of six blocks. Done: from (-98000, -6000, 8000) looking +x at least eight roofs in view carry terraces. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fartx_` | `City/Fix/Arts/Roofs` |  | open |

### Everything works: the Dec 17 attractions and making the city usable (1162-1196)

Ryan, Dec 17: "A Ferris will that is probably the biggest one in the world... A cruise liner that picks people up. And
takes him to a tropical island... A theme park with roller coasters all over the place... Ridiculously amazing water
park. A mega mall with tons of shopping... five floors... a hangout location that's like a food court... a golf course
and give people the ability to play golf". Then: "All of that stuff needs to be things that you can actually do...
Nothing in this town can be for looks only." And: "I see that there's hot air balloons in the city. Those need to be
actual ridable hot air balloons."

1162 picks every site first; the attraction rows need it. 1163-1167 are engine plugins (new files under
`unreal/Plugins`, C++, Unreal's own components only); the PC compiles them when Unreal is closed. The attraction and
`use_` rows don't wait for the plugins: build to the contract below and it works once the plugin is in.

**The contract (tags on actors).**
- **Rides:** every actor of one ride carries `ride:<id>` (id starts with your prefix). One WurkRideStation box where
  you press E and get off, tagged `type:track`, `type:wheel`, `type:tower`, `type:cable` or `type:balloon` (add
  `slide` on water slides). Path: point actors labelled `<prefix>trk_<ride>_<0000>`, tagged WurkRidePoint and `i:<n>`,
  every 2-5 m (closer on curves; the point's roll is the track's bank), with `lift`, `launch:<km/h>` or `brake` on the
  point where that segment starts. Cars, cabins and baskets: tagged WurkRideCar and `car:<n>`, `seat:<cm>` for seat
  height. Wheels: a WurkRideHub actor and WurkFerrisCabin cabins with their origin at the hang point.
- **Water:** hidden, no-collision box actors tagged WurkSwim from the surface down to the floor; WurkCurrent point
  chains (`i:<n>`) on rivers; WurkWaves on wave pools; WurkSurf on surf waves.
- **Movers:** WurkEscalator with two end points, WurkElevator with a car and `stop:<n>` points, WurkDoor on doors.
- **Golf** and **ships:** the tags in rows 1166, 1167, 1182 and 1185.

Same add-only rules as every city job: own prefix and folder, `city_clear.Clearance` before every piece, invented
names, no real brands, no browns on furniture, never Ryan's tower or the three empty downtown lots. Script-fix rows
(`use_` rows without their own prefix) hand in `fix_<script>.py` copies as the earlier `fix_` rows did. Real scale:
these are meant to beat the biggest real ones. No final pass.

| # | Job id | What | Label prefix | Folder | Needs | Status |
|---|---|---|---|---|---|---|
| 1162 | `sys_attraction_sites` | Site plan for the Dec 17 attractions. Run in the editor: measure open land with `city_clear` and write `unreal/Scripts/attractions_sites.json`, one rectangle per site (world cm x0 x1 y0 y1 plus ground z), none overlapping each other or any built piece: `wheel` (300 m square on the waterfront, in view from downtown), `theme_park` (at least 600 x 600 m, split into plots `gate`, `midway`, `hyper`, `launch`, `wooden`, `inverted`, `wing`, `family`), `water_park` (at least 400 x 350 m, plots `wave`, `slides`, `river`), `mall` (at least 320 x 220 m by a main road, near downtown), `golf` (at least 1300 x 700 m for 18 holes), `cruise_terminal` (shore with 500 m of open ocean frontage), `island` (open ocean 4-6 km offshore, room for a 1.6 x 1 km island), and `voyage` (ordered waypoints terminal to island, clear of land and boat lanes). Where the mainland has no room, the site is new ground built out from the coast into the ocean (say so in the json). Never the three empty downtown lots, Ryan's tower, the bay boat lanes or a built district's blocks. Log every site. | `atsx_` | `City/Attractions/Sites` |  | open |
| 1163 | `sys_ride_runtime` | Ride system, a new engine plugin `unreal/Plugins/WurkitRides` (C++, enabled by default, new files only). Every ride built to the contract in "Everything works" becomes rideable: walk up to its station, E to ride, seated first-person in the car, cabin or basket, the ride runs and lets you off at the station (E to get off early only at a stop). Types: `track` (coasters, flumes, raft slides; speed from gravity plus lift, launch and brake segments, loops and inversions), `wheel` (turning wheel, cabins stay upright), `tower` (drop and swing rides), `cable` (gondolas, cable cars, ziplines), `balloon` (rise, drift a set route, land). It also picks up the scripts already tagged WurkRide, WurkFerrisCabin and WurkCableCabin. Unreal's own components only. The PC compiles it the next time Unreal is closed. | - | `Plugins/WurkitRides` |  | open |
| 1164 | `sys_swim` | Swimming and water play, a new plugin `unreal/Plugins/WurkitSwim`: WurkSwim volumes become water you can swim, float and dive in, climbing out at ladders, steps and beach edges; WurkCurrent point chains carry swimmers along (lazy rivers); WurkWaves makes a wave pool's water and swimmers rise and fall; WurkSurf is a standing wave you ride on a board. The PC compiles it the next time Unreal is closed. | - | `Plugins/WurkitSwim` |  | open |
| 1165 | `sys_movers` | Escalators, elevators and doors, a new plugin `unreal/Plugins/WurkitMovers`: WurkEscalator carries you between its two end points, WurkElevator runs a car between its `stop:<n>` floors with E for the call and floor buttons, WurkDoor slides or swings open as you come near. For the mall, the cruise liner and every enterable lobby. The PC compiles it the next time Unreal is closed. | - | `Plugins/WurkitMovers` |  | open |
| 1166 | `sys_golf` | Playable golf, a new plugin `unreal/Plugins/WurkitGolf`: E at a tee starts a round; pick a club, aim, a power and accuracy swing meter, ball flight with spin and wind, roll that differs on WurkFairway, WurkRough, WurkSand, WurkGreen and WurkWater, a drop after water, putting with a read line on the green, holing out in WurkGolfCup, strokes against par per hole, a scorecard, then on to the next tee. The city's mini golf courses play with the putter. The PC compiles it the next time Unreal is closed. | - | `Plugins/WurkitGolf` |  | open |
| 1167 | `sys_voyage` | Ship voyages, a new plugin `unreal/Plugins/WurkitVoyage`: an actor tagged WurkShip and everything attached to it sail along WurkShipRoute points (`i:<n>` order) at about 20 knots, dock at each end at a WurkShipBerth, wait, and sail back on a timetable shown on WurkShipBoard boards. Visitors walk freely on board while it moves and carry along with the decks, board and leave over WurkGangway gangways, and the ship and everyone on it stay loaded the whole way. Shows the arrival a minute before docking. The PC compiles it the next time Unreal is closed. | - | `Plugins/WurkitVoyage` |  | open |
| 1168 | `wonder_mega_wheel` | The world's biggest Ferris wheel on the `wheel` site: measure the tallest tower other than the 600 m landmark supertall and make the wheel at least that tall (the core towers reach 450 m), never above 560 m. Steel rim trusses, cable spokes, a lit hub, splayed legs, 64 big glass cabins, each its own actor (hub tagged WurkRideHub, cabins WurkFerrisCabin, all `ride:wmwx_mega`), a boarding deck level with the lowest cabin and a WurkRideStation, a plaza with bars, a queue garden and LED rim lights. A `wheel` ride. | `wmwx_` | `City/Attractions/MegaWheel` | 1162 | open |
| 1169 | `tp_gate_midway` | Theme park (invented name) on the `theme_park` site, plots `gate` and `midway`: a grand gate with ticket arches, a main street of shops and hangout cafes you can walk into, paths to every other plot, plazas with seating and shade, a lake if the plots leave room, lamps and night lights. | `tpgx_` | `City/Attractions/ThemePark/Gate` | 1162 | open |
| 1170 | `tp_hyper_coaster` | Theme park plot `hyper`: a steel hyper coaster bigger than any real one: 140 m lift hill, 130 m first drop, airtime hills, an overbanked turn, a covered queue and station, trains of open cars. A `track` ride that runs end to end. | `tphx_` | `City/Attractions/ThemePark/Hyper` | 1162 | open |
| 1171 | `tp_launch_coaster` | Theme park plot `launch`: a launch coaster, 0 to 200 km/h, a 160 m top-hat tower, a vertical spike and a lap round the plot. A `track` ride with a launch segment. | `tplx_` | `City/Attractions/ThemePark/Launch` | 1162 | open |
| 1172 | `tp_wooden_coaster` | Theme park plot `wooden`: a giant wooden coaster on a timber lattice: steep drops, a tunnel, a long twisting out-and-back. A `track` ride. | `tpwx_` | `City/Attractions/ThemePark/Wooden` | 1162 | open |
| 1173 | `tp_inverted_coaster` | Theme park plot `inverted`: an inverted coaster, cars under the rail: a vertical loop, a cobra roll and two corkscrews threaded through rockwork and a waterfall. A `track` ride. | `tpix_` | `City/Attractions/ThemePark/Inverted` | 1162 | open |
| 1174 | `tp_wing_coaster` | Theme park plot `wing`: a wing coaster, seats beside the rail, diving over a lake this job builds and through keyholes in themed towers. A `track` ride. | `tpvx_` | `City/Attractions/ThemePark/Wing` | 1162 | open |
| 1175 | `tp_family_rides` | Theme park plot `family`: a 120 m drop tower, a giant swing ride, a carousel, a log flume with a big splashdown, a spinning coaster, a kids' coaster and bumper cars, each wired as a ride (`tower`, `wheel` or `track`), with queues and snack and drink kiosks. | `tpfx_` | `City/Attractions/ThemePark/Family` | 1162 | open |
| 1176 | `wp_wave_lagoon` | Water park (invented name) on the `water_park` site, plot `wave`: the world's biggest wave pool with a sand beach (WurkSwim and WurkWaves), a standing surf wave (WurkSurf), swim-up bars, cabanas, daybeds, shade sails, and an entry pavilion with lockers and a lounge. | `wpwx_` | `City/Attractions/WaterPark/Wave` | 1162 | open |
| 1177 | `wp_slide_mountain` | Water park plot `slides`: a rock slide mountain with at least 15 slides: body slides, raft slides, a free-fall capsule, a 6-lane mat racer, a funnel bowl and a water coaster that climbs uphill on jets. Each slide is a `track` ride with `slide` and ends in a swimmable splash pool; stairs and towers to the tops. | `wpsx_` | `City/Attractions/WaterPark/Slides` | 1162 | open |
| 1178 | `wp_lazy_river` | Water park plot `river`: a 1 km lazy river loop with a current (WurkSwim and WurkCurrent), caves, waterfalls and a swim-up bar; a kids' splash fort with a tipping bucket and small slides (rides); hammock groves and hangout decks. | `wplx_` | `City/Attractions/WaterPark/River` | 1162 | open |
| 1179 | `mall_shell` | Mega mall (invented name) on the `mall` site: five floors, about 300 x 200 m, a full-height glass atrium with skylights, galleries on every floor, WurkEscalator escalators and WurkElevator glass lifts between all five floors, stairs, WurkDoor entrances on every side, a car park wrapped in shopfronts with a valet drop-off, and a roof terrace bar. Every floor walkable end to end. | `mlsx_` | `City/Attractions/Mall/Shell` | 1162 | open |
| 1180 | `mall_shops` | Mega mall: fit out every store unit on all five floors as an open shop you can walk into, with invented brands: fashion, sneakers, tech, home, sports, toys, books, jewellery, beauty, and a department store anchor at each end; lit shelves, racks, counters, fitting rooms and window displays. The top-floor hangout court is job 1181's. | `mlfx_` | `City/Attractions/Mall/Shops` | 1179 | open |
| 1181 | `mall_hangout_court` | Mega mall: in place of a food court, a hangout court over the atrium on the top two floors, with no food counters, only places to be together: lounge pits, sofa islands, big screens, a game zone (pool, ping pong and arcade cabinets that play), a small stage, fire tables, swings, booths, plants and a skylight garden. | `mlhx_` | `City/Attractions/Mall/Hangout` | 1179 | open |
| 1182 | `golf_course` | Golf course (invented name) on the `golf` site: 18 holes, par 72, real lengths (140-560 m): shaped ground built as meshes over the land (no landscape edits), tees, fairways, rough, bunkers, greens with cups and flags, water hazards and an island green, cart paths and yardage markers, every surface tagged for the golf system (WurkFairway, WurkRough, WurkSand, WurkGreen, WurkWater; WurkGolfTee with `hole:<n>` and `par:<p>`; WurkGolfCup with `hole:<n>`). | `glfx_` | `City/Attractions/Golf/Course` | 1162 | open |
| 1183 | `golf_clubhouse` | Golf clubhouse by the 1st tee and 18th green: a terrace bar over 18, a pro shop, a locker lounge, a 19th-hole lounge, a playable practice putting green and short-game area, and a starter hut. | `glcx_` | `City/Attractions/Golf/Clubhouse` | 1162 | open |
| 1184 | `cruise_terminal` | Cruise terminal on the `cruise_terminal` site: a check-in hall, a lounge bar, a WurkShipBoard departures board, a 450 m WurkShipBerth and a covered WurkGangway boarding bridge to the liner's deck 5, and a waterfront plaza. | `crtx_` | `City/Attractions/Cruise/Terminal` | 1162 | open |
| 1185 | `cruise_liner_hull` | An omega-class cruise liner bigger than any real one: 420 m long, 66 m wide, 22 decks, berthed at the terminal. Hull, superstructure with balcony rows, bridge, funnels and lifeboats; every deck a walkable floor with stairs, WurkElevator lift banks and WurkDoor doors. One root actor `crhx_root` tagged WurkShip, and everything this job and jobs 1186-1188 build is attached to it so the whole ship sails. Also the WurkShipRoute points from the `voyage` route. | `crhx_` | `City/Attractions/Cruise/Hull` | 1162 | open |
| 1186 | `cruise_liner_promenade` | Cruise liner inside, attached to `crhx_root`: a seven-deck open-air central park with real trees, a boardwalk deck with a carousel (ride), a mall boulevard of shops you can walk into, a main theater and an aqua theater with a diving stage, clubs, lounges, a jazz bar, a comedy club, and an atrium with glass lifts. | `crpx_` | `City/Attractions/Cruise/Promenade` | 1185 | open |
| 1187 | `cruise_liner_pool_decks` | Cruise liner top decks, attached to `crhx_root`: six pools (main, adults-only infinity, wave, kids, hot tubs; all WurkSwim), a water park with eight slides including a drop slide and a raft slide (`track` rides with `slide`), a surf simulator (WurkSurf), a zipline across the open park (`cable` ride), a climbing wall, a sports court, top-deck clubs and cabanas. | `crdx_` | `City/Attractions/Cruise/PoolDecks` | 1185 | open |
| 1188 | `cruise_liner_cabins` | Cruise liner cabin decks, attached to `crhx_root`: numbered corridors on every cabin deck and fitted cabins of every class you can walk into (inside, ocean view, balcony, suite, a two-storey loft suite, a top-deck owner's villa), each behind a WurkDoor. Booking a cabin is job 1190, later. | `crcx_` | `City/Attractions/Cruise/Cabins` | 1185 | open |
| 1189 | `tropical_island` | A new tropical island on the `island` site: built landform with beaches all round, palms, a lagoon, a volcano hill with a lookout, a cruise pier the liner docks at (WurkShipBerth and WurkGangway), beach clubs, swim-up bars, a swimmable snorkel reef lagoon, a zipline and a small water park, all usable. | `tisx_` | `City/Attractions/Island` | 1162 | open |
| 1190 | `cruise_cabin_booking` | **Held.** Buying a cabin on the liner like a real cruise. Ryan: "you purchase space on it you would a normal cruise liner. That can be something later." Nobody takes this until he says. | - | - | 1188 | held |
| 1191 | `use_balloon_field` | Ridable hot-air balloons (Ryan, Dec 17, first of the existing look-only things). Script-fix row: hand in `fix_par_balloon_field.py`, a copy of job 412's script (`pbfx_`) where each balloon (envelope, burner and basket) is its own actor tagged WurkRideCar and `ride:<id>`, with a boarding step and gate at each basket, a WurkRideStation on the field, and a flight route of WurkRidePoint points that rises to about 300 m, drifts over the bay and the skyline and lands back on the field. A `balloon` ride. Do the same for any other balloon in the city (search the scripts for balloon). | `pbfx_` | `City/Attractions/Use/Balloons` |  | open |
| 1192 | `use_existing_wheels` | Script-fix rows for every observation wheel so each is a `wheel` ride: `wonder_wheel` (328), `par_ferris_wheel` (632), `par_bay_view_ferris` (865), `par_sunset_ferris_pier` (1039) and the Ferris ring in `par_boardwalk` (392). Hand in a `fix_<script>.py` per script that splits any cabins baked into one mesh into their own actors and adds the hub, cabin and station tags. | - | `City/Attractions/Use/Wheels` |  | open |
| 1193 | `use_existing_cable` | Script-fix rows so every cable car, gondola and zipline is a `cable` ride: `wonder_cablecar` (329), `par_gondola_sky_line` (1060), `par_ziplines` (378 and 651), and any other zip or cable line the scripts build: route points along the cable, cabins or harness seats as ride cars, a station at each end. | - | `City/Attractions/Use/Cable` |  | open |
| 1194 | `use_existing_rides` | Script-fix rows for everything already tagged WurkRide (about 40 scripts: boardwalk rides 660, waterpark tower 913, the luge, the alpine slide, lazy rivers, river rapids, climbing towers and more): give each the contract's points, cars, station and type tags so it runs. | - | `City/Attractions/Use/Rides` |  | open |
| 1195 | `use_existing_water` | Make every pool, wave pool, lagoon, lazy river, hot tub and swim beach in the city swimmable: new WurkSwim volumes (and WurkCurrent on rivers, WurkWaves on wave pools) under this prefix, fitted to each water body's bounds. Add-only: new actors, nothing else touched. | `uswx_` | `City/Attractions/Use/Water` |  | open |
| 1196 | `use_existing_audit` | Find every other look-only thing in the city a visitor would expect to use: boats, water taxis and kayaks, the pirate ship, swings, slides, carousels, mini golf, bowling, arcades, pool tables, cinemas, bikes, karts, elevators in enterable towers, doors that don't open. Write them to `unreal/Jobs/USE_AUDIT.md`, one line each with the script, the prefix, what it should do and which system it needs (rides, swim, movers, golf, voyage, or a new one). Bridget turns the list into `use_` rows. | - | `City/Attractions/Use/Audit` |  | open |
| 1197 | `use_twin_lifts` | Working lifts in Ryan's twin downtown towers (Dec 17: "nothing for looks only"). The towers are the round-2 `twin_*` scripts, which the PC builds in Floor1 before this row is applied, so find their actors by label at run time (`TWIN_*`) and read `unreal/Scripts/twin_kit.py` and `twin_parts.py` for the plan. Each tower's core and the podium get WurkElevator lifts per the contract: a car you step into, with a `stop:<n>` point at every storey it serves: garage levels B2-B1, the podium (mall storeys 4-6, the storey-15 podium roof deck), the apartments, the skybridge doorways (the mid bridge is at storey 25), the rooftop lounge and the roof (storey 68). Fit the cars inside the existing core walls and add call buttons at every stop. Add-only: new actors under this prefix, never move or change a `TWIN_` actor. | `utlx_` | `City/Twin/Use/Lifts` |  | open |
| 1198 | `use_twin_escalators` | Working escalators in the twin towers' podium mall: every escalator `twin_kit.escalator` builds (court escalators storeys 1-3, atrium escalators storeys 4-6, any others in `twin_b_mall.py` and the `twin_p_*` scripts) gets a WurkEscalator actor with its two end points at the bottom and top landings, so it carries you up or down. Find them at run time by label (`TWIN_*`). Add-only, new actors under this prefix. | `utex_` | `City/Twin/Use/Escalators` |  | open |
| 1199 | `use_twin_pools` | Swimmable pools on the twin towers' amenity decks (podium roof decks, shoulder decks, rooftop lounges): a hidden, no-collision WurkSwim box from each pool's water surface down to its floor, fitted to each `*_pool_water` piece the `twin_r_*` scripts build (found by label at run time). Add WurkWaves only if a pool is a wave pool. Add-only, new actors under this prefix. | `utwx_` | `City/Twin/Use/Pools` |  | open |
| 1200 | `use_twin_audit` | Audit the twin towers for anything a visitor would expect to use that is still look-only after 1197-1199: floors, stairs, and club and lounge floors you can't stand on (the scripts switch collision off on `_club_floor`, `_ceiling` and some other pieces; check each has a walkable surface under it), skybridges you can't walk across end to end, doorways blocked by glass or frames, mall shop units and clubs you can't walk into, apartments with no way in, and garages with no way down. Read the `twin_*` scripts and write each finding to `unreal/Jobs/USE_AUDIT.md` under a "Twin towers" heading: script, label, what it should do, and which system it needs (movers, swim, a collision fix in a `fix_twin_<script>.py` copy, or a new one). Bridget turns the list into `use_` rows. | - | `City/Twin/Use/Audit` |  | open |


## Later passes, one per district (held)

Held. Ryan, Dec 14: no final passes until the free models have the city about 95% built; then he brings in Fable and
GPT Astra. Nobody takes these rows until he says.

| # | Job | What | Prefix | Folder | Needs | Status |
|---|-----|------|--------|--------|-------|--------|
| 989 | `final_business` | **Held.** Later pass on The Business District (district_plan key `business`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_business.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `finbusinx_` | `City/Final/Business` | 63, 62 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 990 | `final_riverwalk` | **Held.** Later pass on The River Walk (district_plan key `riverwalk`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_riverwalk.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `finriverx_` | `City/Final/Riverwalk` | 54, 55, 56, 57, 58, 59 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 991 | `final_strip` | **Held.** Later pass on The Strip (district_plan key `strip`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_strip.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `finstripx_` | `City/Final/Strip` | 36, 64, 65 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 992 | `final_arts` | **Held.** Later pass on The Arts District (district_plan key `arts`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_arts.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `finartsx_` | `City/Final/Arts` | 37 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 993 | `final_neon` | **Held.** Later pass on The Neon District (district_plan key `neon`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_neon.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `finneonx_` | `City/Final/Neon` | 42, 43, 44, 69, 70, 71 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 994 | `final_northwest` | **Held.** Later pass on Northwest (district_plan key `northwest`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_northwest.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `finnorthx_` | `City/Final/Northwest` | 38 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 995 | `final_uptown` | **Held.** Later pass on Uptown (district_plan key `uptown`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_uptown.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `finuptowx_` | `City/Final/Uptown` | 35 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 996 | `final_marina` | **Held.** Later pass on The Marina (district_plan key `marina`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_marina.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `finmarinx_` | `City/Final/Marina` | 29, 45, 46, 47 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 997 | `final_neighborhoods` | **Held.** Later pass on The neighborhoods (district_plan key `neighborhoods`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_neighborhoods.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `finneighx_` | `City/Final/Neighborhoods` | 39 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 998 | `final_oldtown` | **Held.** Later pass on Old Town (district_plan key `oldtown`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_oldtown.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `finoldtox_` | `City/Final/Oldtown` | 113 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 999 | `final_sports` | **Held.** Later pass on The Sports Quarter (district_plan key `sports`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_sports.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `finsportx_` | `City/Final/Sports` | 114 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 1000 | `final_gardens` | **Held.** Later pass on The Garden District (district_plan key `gardens`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_gardens.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `fingardex_` | `City/Final/Gardens` | 115 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 1001 | `final_techpark` | **Held.** Later pass on Tech Park (district_plan key `techpark`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_techpark.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `fintechpx_` | `City/Final/Techpark` | 116 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 1002 | `final_hillside` | **Held.** Later pass on Hillside (district_plan key `hillside`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_hillside.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `finhillsx_` | `City/Final/Hillside` | 117 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 1003 | `final_wellness` | **Held.** Later pass on The Wellness Quarter (district_plan key `wellness`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_wellness.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `finwellnx_` | `City/Final/Wellness` | 118 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 1004 | `final_lakeside` | **Held.** Later pass on Lakeside (district_plan key `lakeside`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_lakeside.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `finlakesx_` | `City/Final/Lakeside` | 191 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 1005 | `final_campus` | **Held.** Later pass on The Campus (district_plan key `campus`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_campus.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `fincampux_` | `City/Final/Campus` | 192 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 1006 | `final_estates` | **Held.** Later pass on The Estates (district_plan key `estates`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_estates.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `finestatx_` | `City/Final/Estates` | 193 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 1007 | `final_fashion` | **Held.** Later pass on Fashion Row (district_plan key `fashion`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_fashion.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `finfashix_` | `City/Final/Fashion` | 194 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 1008 | `final_market` | **Held.** Later pass on The Night Market (district_plan key `market`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_market.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `finmarkex_` | `City/Final/Market` | 195 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 1009 | `final_music` | **Held.** Later pass on Music Row (district_plan key `music`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_music.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `finmusicx_` | `City/Final/Music` | 196 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 1010 | `final_cinema` | **Held.** Later pass on The Cinema Quarter (district_plan key `cinema`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_cinema.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `fincinemx_` | `City/Final/Cinema` | 197 | held (Ryan Dec 14: no final passes until the city is about 95% built) |
| 1011 | `final_resort` | **Held.** Later pass on The Lagoon Resort (district_plan key `resort`): walk every piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add `final_resort.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or the office | `finresorx_` | `City/Final/Resort` | 198 | held (Ryan Dec 14: no final passes until the city is about 95% built) |

| 60 | `tram_line` | Elevated tram: guideway on columns, eight stations, trains | `tramx_` | `City/Tram` | 34, 35-39, 59 | on main (PR #254); runs after its districts |
| 61 | `port_entry` | Port of entry: an island in the bay with the arrivals hall, ferry piers and ferries | `portx_` | `Bay/Port` | 29, 42, 45, 46 | on main (PR #259); runs after its districts |
| 62 | `obs_deck` | Observation deck and sky lounge on top of the landmark supertall | `obsx_` | `City/ObsDeck` | | on main; runs in its wave |
| 63 | `conf_center` | Conference center on a downtown growth pad | `confx_` | `City/ConfCenter` | 24 | script in (PR #191); runs after its districts |
| 64 | `strip_arena` | The arena at the west end of the Strip, with bars round it | `arenx_` | `City/Strip/Arena` | 34, 36 | claimed (cloud Bridget's workers, Dec 12 night): finishing the draft |
| 65 | `strip_theater` | The Greek theater mid-Strip | `thtx_` | `City/Strip/Theater` | 34, 36 | on main (PR #242); runs after its districts |
| 66 | `city_ads` | Rentable billboards and ad frames across the city, most on the Strip | `adsx_` | `City/Ads` | 34-39, 43, 60, 63-65 | script in (PR #193); runs after its districts |
| 67 | `teleport_marks` | A landmark and spawn point at each district centre | `tpx_` | `City/Landmarks` | PR #180 merged; every district (runs last) | held |
| 68 | `uptown_blvd` | Uptown's palm boulevard down to the Marina: cafes, topiary, lanterns, a waterfront plaza | `upbx_` | `City/Uptown/Boulevard` | 29, 34, 35 | done (PR #248); label fix coming |
| 69 | `neon_globe` | The Neon District's glass globe: five club floors, each its own look and music, in a palm plaza | `nglx_` | `Bay/East/Globe` | 42, 71 | claimed (cloud Bridget's workers, Dec 12 night, after 42) |
| 70 | `neon_catwalk` | The Neon District's elevated glass catwalk looping over the district | `ncwx_` | `Bay/East/Catwalk` | 43, 69 | done (PR #222) |
| 71 | `neon_canal` | The Neon District's lit river through the pad, with bridges (PC Claude session only: cuts the slab) | `ncanx_` | `Bay/East/Canal` | 42 | queued (PC) |
| 72 | `kit89_glass9` | Floors 8/9 custom: rounded glass office fronts for the floor 9 wall offices (glb) | `f89.` | `kit/f89/glass9` | | claimed (cloud Bridget's Blender workers, Dec 12) |
| 73 | `kit89_glass8` | Floors 8/9 custom: one-story curved glass office fronts with wood panels, floor 8 hallways (glb) | `f89.` | `kit/f89/glass8` | | claimed (cloud Bridget's Blender workers, Dec 12) |
| 74 | `kit89_moss_arch` | Floors 8/9 custom: the moss arch wall (glb) | `f89.` | `kit/f89/moss_arch` | | done (PR #205) |
| 75 | `kit89_stage` | Floors 8/9 custom: the low curved wood stage (glb) | `f89.` | `kit/f89/stage` | | done (PR #206) |
| 76 | `kit89_planter` | Floors 8/9 custom: the round wood planter with its tree bed (glb) | `f89.` | `kit/f89/planter` | | done (PR #207) |
| 77 | `kit89_reception` | Floors 8/9 custom: reception counter, half-round moss backdrop, Wurkit sign (glb) | `f89.` | `kit/f89/reception` | | claimed (cloud Bridget's Blender workers, Dec 12) |
| 78 | `kit89_cove` | Floors 8/9 custom: wavy cove ceiling sections (glb) | `f89.` | `kit/f89/cove` | | done (PR #202) |
| 79 | `f89_build` | Floors 8/9: shell, library pieces, custom pieces placed, lighting, dressing (PC Claude session only) | | | 72-78 for the custom pieces | running (PC) |
| 80 | `uptown_infill` | Uptown: fill the blocks job 35 left empty or skipped (lux towers, lounge rows, a members' club) | `upix_` | `City/Outskirts/North/Infill` | 35 | done (PR #278) |
| 81 | `strip_infill` | The Strip: fill skipped lots (fountain hotels, marquee malls, a casino-free resort tower) | `stix_` | `City/Outskirts/South/Infill` | 36 | done (PR #279; fix job 120) |
| 82 | `arts_infill` | The Arts District: fill skipped lots (studio lofts, a design school, a glass gallery pavilion) | `artix_` | `City/Outskirts/West/Infill` | 37 | done (PR #280) |
| 83 | `northwest_infill` | Northwest: fill skipped lots (mid-rise apartments over shops, a small library) | `nwix_` | `City/Outskirts/Northwest/Infill` | 38 | done (PR #281) |
| 84 | `hoods_infill` | The neighborhoods: fill skipped lots (townhome rows, a school, a community pool) | `hdix_` | `City/Outskirts/Southwest/Infill` | 39 | done (fixed version merged in #301 as hoods_infill.py; follow-up fix job 133) |
| 85 | `marina_infill` | The Marina pad: fill blocks job 46 left empty (low condos, a yacht club, a chandlery) | `mrix_` | `Bay/North/Infill` | 46 | done (PR #283; fix job 121) |
| 86 | `neon_infill` | The Neon District: fill empty lots (a night market hall, smaller clubs, a late-night diner) | `neix_` | `Bay/East/Infill` | 43 | done (PR #285; fix job 122) |
| 87 | `uptown_life` | Uptown street life: lux cars parked and moving, valet stands, lit canopies, terraces, median palms | `upl_` | `City/Outskirts/North/Life` | 35, 80 | done (PR #287; fixed in #298) |
| 88 | `strip_life` | The Strip street life: lit fountains running, invented marquee signs, taxis and limos, median palms | `stl_` | `City/Outskirts/South/Life` | 36, 81 | done (PR #288; fix job 124) |
| 89 | `arts_life` | The Arts District street life: invented murals, sculptures, food trucks, string lights, bike racks | `artl_` | `City/Outskirts/West/Life` | 37, 82 | done (fixed version merged in #325; follow-up 152) |
| 90 | `northwest_life_r` | Northwest street life: street parking, bus stops, cafe terraces, a playground | `nwl_` | `City/Outskirts/Northwest/Life` | 38, 83 | done (#354) |
| 91 | `hoods_life_r` | The neighborhoods' street life: cars in driveways, mailboxes, garden fences, hedges, pool loungers | `hdl_` | `City/Outskirts/Southwest/Life` | 39, 84 | done (#347) |
| 92 | `out_parks_r` | One landmark park per outskirts district (sculpture garden, lake park, fountain plaza, playground park) | `oprk_` | `City/Outskirts/Parks` | 35-39 | done (#367 + #368) |
| 93 | `city_buses_r` | Bus routes across every district: stops with glass shelters, buses at stops and on the road | `busx_` | `City/Buses` | 34, 35-39 | done (#350) |
| 94 | `pass_city_towers` | Photoreal pass on city_towers.py (job 16), edits that script | `towx_` | `City/Towers` |  | claimed (Katrina, Mac) |
| 95 | `pass_street_storefronts` | Photoreal pass on street_storefronts.py (job 18), edits that script | `shopx_` | `City/Storefronts` |  | committed on the Mac (Katrina); needs a push |
| 96 | `pass_street_life` | Photoreal pass on street_life.py (job 19), edits that script | `lifex_` | `City/StreetLife` |  | claimed (Zane) |
| 97 | `pass_street_traffic` | Photoreal pass on street_traffic.py (job 20), edits that script | `trafx_` | `City/Traffic` |  | claimed (Quinn) |
| 98 | `pass_city_outskirts` | Photoreal pass on city_outskirts.py (job 30), edits that script | `resx_` | `City/Outskirts` |  | claimed (Max) |
| 99 | `pass_city_enterable` | Photoreal pass on city_enterable.py (job 17), edits that script | `entx_` | `City/Enterable` |  | done (fixed version merged in #326) |
| 100 | `pass_city_hq_kit_r` | Photoreal pass on city_hq_kit.py (job 22), edits that script | `hqk_` | `City/RealBuildings` |  | done (#349) |
| 101 | `pass_city_bldg_types_r` | Photoreal pass on city_bldg_types.py (job 23), edits that script | `bldk_` | `City/RealBuildings` |  | done (#359) |
| 102 | `pass_city_plazas_r` | Photoreal pass on city_plazas.py (job 25), edits that script | `plzx_` | `City/Plazas` |  | done (#360) |
| 103 | `pass_out_park` | Photoreal pass on out_park.py (job 9), edits that script | `parkx_` | `Bay/ParkDetail` |  | done (PR #291; fixed in #299) |
| 104 | `pass_out_seawall_r` | Photoreal pass on out_seawall.py (job 10), edits that script | `wallx_` | `Bay/SeawallDetail` |  | done (#386) |
| 105 | `pass_out_promenade_r` | Photoreal pass on out_promenade.py (job 13), edits that script | `promx_` | `Bay/PromenadeDetail` |  | done (#390) |
| 106 | `pass_out_ship_r` | Photoreal pass on out_ship.py (job 11), edits that script | `shipx_` | `Bay/ShipDetail` |  | done (#361) |
| 107 | `pass_bay_boats_detail_r2` | Photoreal pass on bay_boats_detail.py (job 1), edits that script | `boatd_` | `Bay/BoatsDetail` | | done |
| 108 | `pass_bay_cars_detail_r` | Photoreal pass on bay_cars_detail.py (job 3), edits that script | `carx_` | `Bay/CarsDetail` |  | done (#400) |
| 109 | `pass_bay_trees_detail` | Photoreal pass on bay_trees_detail.py (job 5), edits that script | `treex_` | `Bay/TreesDetail` |  | done (PR #292; fixed in #300) |
| 110 | `pass_bay_lamps_detail` | Photoreal pass on bay_lamps_detail.py (job 6), edits that script | `lampx_` | `Bay/LampsDetail` |  | done (fixed version merged in #321; follow-up 151) |
| 111 | `pass_bay_quay_detail` | Photoreal pass on bay_quay_detail.py (job 7), edits that script | `quayx_` | `Bay/QuayDetail` |  | done (PR #294) |
| 112 | `ring2_roads` | Ring 2 streets: every avenue and cross street carried on across ring 2, a new outer edge road, kerbs, lamps, trees | `r2rdx_` | `City/Ring2/Roads` | 34 | done (PR #306; fixed in #314) |
| 113 | `r2_oldtown` | Old Town: cobbled squares, wine bar rows, bistro courts, boutique hotels, a clock tower plaza | `otwx_` | `City/Ring2/OldTown` | 112 (PC order) | done (PR #313; fix job 141) |
| 114 | `r2_sports` | The Sports Quarter: a stadium, sports bar rows, a rec centre, practice fields, an aquatic centre | `sptx_` | `City/Ring2/Sports` | 112 (PC order) | done (PR #309; fixed in #317, follow-up 142) |
| 115 | `r2_gardens` | The Garden District: a glass conservatory, garden restaurants, botanical parks, terrace apartments, a flower market | `gdnx_` | `City/Ring2/Gardens` | 112 (PC order) | done (PR #308; fixed in #316) |
| 116 | `r2_techpark` | Tech Park: glass office campuses, lab blocks, rooftop bars, a food hall, a central park | `tchx_` | `City/Ring2/TechPark` | 112 (PC order) | done (PR #307; fixed in #315) |
| 117 | `r2_hillside` | Hillside: terraced villas up the hills, a lookout lounge, a hill hotel, vineyard terraces | `hilx_` | `City/Ring2/Hillside` | 112 (PC order) | done (#364) |
| 118 | `r2_wellness` | The Wellness Quarter: thermal baths, spa hotels, yoga pavilions, garden cafe rows, wellness courts | `wlnx_` | `City/Ring2/Wellness` | 112 (PC order) | done (PR #303; fix job 135) |
| 119 | `fix_out_south` | Fix job 36 out_south.py (base: main): see Fix jobs | `osoux_` | `City/Outskirts/South` |  | done (PR #297; follow-up 132) |
| 120 | `fix_strip_infill` | Fix job 81 strip_infill.py (base: main): see Fix jobs | `stix_` | `City/Outskirts/South/Infill` |  | done (#333) |
| 121 | `fix_marina_infill` | Fix job 85 marina_infill.py (base: main): see Fix jobs | `mrix_` | `Bay/North/Infill` |  | done (#328) |
| 122 | `fix_neon_infill` | Fix job 86 neon_infill.py (base: main): see Fix jobs | `neix_` | `Bay/East/Infill` |  | done (#329) |
| 123 | `fix_uptown_life` | Fix job 87 uptown_life.py (base: main): see Fix jobs | `upl_` | `City/Outskirts/North/Life` |  | done (PR #298) |
| 124 | `fix_strip_life` | Fix job 88 strip_life.py (base: main): see Fix jobs | `stl_` | `City/Outskirts/South/Life` |  | done (#334) |
| 125 | `fix_out_park` | Fix job 103 out_park.py (base: main): see Fix jobs | `parkx_` | `Bay/ParkDetail` |  | done (PR #299) |
| 126 | `fix_bay_trees_detail` | Fix job 109 bay_trees_detail.py (base: main): see Fix jobs | `treex_` | `Bay/TreesDetail` |  | done (PR #300) |
| 127 | `fix_city_signage` | Fix job 31 city_signage.py (base: main): see Fix jobs | `sgnx_` | `City/Signage` |  | done (#327) |
| 128 | `fix_hoods_infill` | Fix job 84 hoods_infill.py (base: swarm/hoods_infill): see Fix jobs | `hdix_` | `City/Outskirts/Southwest/Infill` |  | done (PR #301; follow-up 133) |
| 129 | `fix_arts_life` | Fix job 89 arts_life.py (base: swarm/arts_life): see Fix jobs | `artl_` | `City/Outskirts/West/Life` |  | done (#325; follow-up 152) |
| 130 | `fix_city_enterable` | Fix job 99 city_enterable.py (base: swarm/pass_city_enterable): see Fix jobs | `entx_` | `City/Enterable` |  | done (#326) |
| 131 | `fix_bay_lamps_detail` | Fix job 110 bay_lamps_detail.py (base: swarm/pass_bay_lamps_detail): see Fix jobs | `lampx_` | `Bay/LampsDetail` |  | done (#321; follow-up 151) |
| 132 | `fix2_out_south` | Second fix on out_south.py (base: main): see Fix jobs | `osoux_` | `City/Outskirts/South` |  | done (#323) |
| 133 | `fix2_hoods_infill` | Second fix on hoods_infill.py (base: main): see Fix jobs | `hdix_` | `City/Outskirts/Southwest/Infill` |  | done (#322) |
| 134 | `fix_r2_hillside` | Fix job 117 r2_hillside.py (base: swarm/r2_hillside): see Fix jobs | `hilx_` | `City/Ring2/Hillside` |  | done (#336) |
| 135 | `fix_r2_wellness` | Fix job 118 r2_wellness.py (base: main): see Fix jobs | `wlnx_` | `City/Ring2/Wellness` |  | done (#332) |
| 136 | `fix_ring2_roads` | Fix job 112 ring2_roads.py (base: main): see Fix jobs | `r2rdx_` | `City/Ring2/Roads` |  | done (PR #314) |
| 137 | `fix_r2_techpark` | Fix job 116 r2_techpark.py (base: main): see Fix jobs | `tchx_` | `City/Ring2/TechPark` |  | done (PR #315) |
| 138 | `fix_r2_gardens` | Fix job 115 r2_gardens.py (base: main): see Fix jobs | `gdnx_` | `City/Ring2/Gardens` |  | done (PR #316) |
| 139 | `fix_r2_sports` | Fix job 114 r2_sports.py (base: main): see Fix jobs | `sptx_` | `City/Ring2/Sports` |  | done (PR #317; follow-up 142) |
| 140 | `fix2_bay_lamps_detail` | Second fix on bay lamps (base: swarm/fix_bay_lamps_detail): see Fix jobs | `lampx_` | `Bay/LampsDetail` |  | done (#321; follow-up 151) |
| 141 | `fix_r2_oldtown` | Fix job 113 r2_oldtown.py (base: main): see Fix jobs | `otwx_` | `City/Ring2/OldTown` |  | done (#331) |
| 142 | `fix2_r2_sports` | Second fix on r2_sports.py (base: main): see Fix jobs | `sptx_` | `City/Ring2/Sports` |  | done (#324) |
| 143 | `r2_oldtown_life` | Old Town street life: cafe tables under awnings, flower boxes, bistro lights, bikes, a market stall square | `otwl_` | `City/Ring2/OldTown/Life` | 113 | done (#362) |
| 144 | `r2_sports_life` | Sports Quarter street life: fan plazas, ticket kiosks, team-colour banners (invented teams), bike racks, food carts | `sptl_` | `City/Ring2/Sports/Life` | 114 | done (#372) |
| 145 | `r2_gardens_life` | Garden District life: benches along paths, garden lamps, pergolas, flower carts, pond lily pads and stepping stones | `gdnl_` | `City/Ring2/Gardens/Life` | 115 | done (#355) |
| 146 | `r2_techpark_life` | Tech Park life: courtyard seating, scooter docks, glass bus shelters, lit wayfinding totems, outdoor work pods | `tcpl_` | `City/Ring2/TechPark/Life` | 116 | done (#357) |
| 147 | `r2_hillside_life_r` | Hillside life: terrace lighting, infinity-edge pool furniture, lookout telescopes, stone stairs and rails between terraces | `hlsl_` | `City/Ring2/Hillside/Life` | 11 | done |
| 148 | `r2_wellness_life` | Wellness Quarter life: loungers by the outdoor pools, steam vents, reed planting, lanterns, quiet garden benches | `wlnl_` | `City/Ring2/Wellness/Life` | 118 | done (#344) |
| 149 | `r2_traffic` | Ring 2 parked cars along the kerbs and a few moving-car lanes, same car look as job 20 | `r2tr_` | `City/Ring2/Traffic` | 112 | done (#338) |
| 150 | `r2_pockets` | Ring 2 pocket parks on leftover corners: lawn, trees, benches, a small fountain or play area | `r2pk_` | `City/Ring2/Pockets` | 112-118 | done (#343) |
| 151 | `fix3_bay_lamps_detail` | Third fix on bay_lamps_detail.py (base: main): see Fix jobs | `lampx_` | `Bay/LampsDetail` |  | done (#339) |
| 152 | `fix2_arts_life` | Second fix on arts_life.py (base: main): see Fix jobs | `artl_` | `City/Outskirts/West/Life` |  | done (#340) |
| 153 | `fix2_r2_hillside` | Second fix on r2_hillside.py (base: main): see Fix jobs | `hilx_` | `City/Ring2/Hillside` | 134 | done (#348) |
| 154 | `fix_r2_traffic` | Fix on r2_traffic.py (base: main): see Fix jobs | `r2tr_` | `City/Ring2/Traffic` |  | done (#351) |
| 155 | `fix_r2_pockets` | Fix on r2_pockets.py (base: main): see Fix jobs | `r2pk_` | `City/Ring2/Pockets` |  | done (#353) |
| 156 | `fix_r2_wellness_life` | Fix on r2_wellness_life.py (base: main): see Fix jobs | `wlnl_` | `City/Ring2/Wellness/Life` |  | done (#358) |
| 157 | `fix_hoods_life_r` | Fix on hoods_life_r.py (base: main): see Fix jobs | `hdl_` | `City/Outskirts/Southwest/Life` |  | done (#373) |
| 158 | `fix3_r2_hillside` | Third fix on r2_hillside.py (base: main): see Fix jobs | `hilx_` | `City/Ring2/Hillside` |  | done (#364) |
| 159 | `fix_city_hq_kit` | Fix on city_hq_kit.py (base: main): see Fix jobs | `hqk_` | `City/RealBuildings` |  | done (#366) |
| 160 | `fix_city_buses_r` | Fix on city_buses_r.py (base: main): see Fix jobs | `busx_` | `City/Buses` |  | done (#365) |
| 161 | `fix_northwest_life` | Fix on northwest_life.py (base: main): see Fix jobs | `nwl_` | `City/Outskirts/Northwest/Life` |  | done (#377) |
| 162 | `fix_r2_gardens_life` | Fix on r2_gardens_life.py (base: main): see Fix jobs | `gdnl_` | `City/Ring2/Gardens/Life` |  | done (#378) |
| 163 | `fix_r2_techpark_life` | Fix on r2_techpark_life.py (base: main): see Fix jobs | `tcpl_` | `City/Ring2/TechPark/Life` |  | done (#380) |
| 164 | `fix_city_bldg_types` | Fix on city_bldg_types.py (base: main): see Fix jobs | `bldk_` | `City/RealBuildings` |  | done (#369) |
| 165 | `fix_out_ship` | Fix on out_ship.py (base: main): see Fix jobs | `shipx_` | `Bay/ShipDetail` |  | done (#371) |
| 166 | `fix_r2_oldtown_life` | Fix on r2_oldtown_life.py (base: main): see Fix jobs | `otwl_` | `City/Ring2/OldTown/Life` |  | done (#379) |
| 167 | `fix2_hoods_life_r` | Second fix on hoods_life_r.py (base: main): see Fix jobs | `hdl_` | `City/Outskirts/Southwest/Life` |  | done (#392) |
| 168 | `fix_r2_sports_life` | Fix on r2_sports_life.py (base: main): see Fix jobs | `sptl_` | `City/Ring2/Sports/Life` |  | done (#399) |
| 169 | `pass_ring2_roads` | Photoreal pass on ring2_roads.py (job 112), edits that script | `r2rdx_` | `City/Ring2/Roads` |  | done (#408) |
| 170 | `pass_r2_oldtown` | Photoreal pass on r2_oldtown.py (job 113), edits that script | `otwx_` | `City/Ring2/OldTown` |  | done (#414) |
| 171 | `pass_r2_sports` | Photoreal pass on r2_sports.py (job 114), edits that script | `sptx_` | `City/Ring2/Sports` |  | done (#415) |
| 172 | `pass_r2_gardens` | Photoreal pass on r2_gardens.py (job 115), edits that script | `gdnx_` | `City/Ring2/Gardens` |  | done (#394) |
| 173 | `pass_r2_techpark` | Photoreal pass on r2_techpark.py (job 116), edits that script | `tchx_` | `City/Ring2/TechPark` |  | done (#389) |
| 174 | `pass_r2_hillside` | Photoreal pass on r2_hillside.py (job 117), edits that script | `hilx_` | `City/Ring2/Hillside` |  | done (#395) |
| 175 | `pass_r2_wellness` | Photoreal pass on r2_wellness.py (job 118), edits that script | `wlnx_` | `City/Ring2/Wellness` |  | done (#396) |
| 176 | `fix_out_seawall` | Fix on out_seawall.py (base: main): see Fix jobs | `wallx_` | `Bay/SeawallDetail` |  | done (#393) |
| 177 | `fix_out_promenade` | Fix on out_promenade.py (base: main): see Fix jobs | `promx_` | `Bay/PromenadeDetail` |  | done (#412) |
| 178 | `fix_pass_r2_gardens` | Fix on r2_gardens.py (base: main): see Fix jobs | `gdnx_` | `City/Ring2/Gardens` |  | done (#402) |
| 179 | `fix_pass_r2_hillside` | Fix on r2_hillside.py (base: main): see Fix jobs | `hilx_` | `City/Ring2/Hillside` |  | done (#403) |
| 180 | `pass_r2_oldtown_life` | Photoreal pass on r2_oldtown_life.py (job 143), edits that script | `otwl_` | `City/Ring2/OldTown/Life` |  | done (#406) |
| 181 | `pass_r2_sports_life` | Photoreal pass on r2_sports_life.py (job 144), edits that script | `sptl_` | `City/Ring2/Sports/Life` |  | done (#407) |
| 182 | `pass_r2_gardens_life` | Photoreal pass on r2_gardens_life.py (job 145), edits that script | `gdnl_` | `City/Ring2/Gardens/Life` |  | done (#404) |
| 183 | `pass_r2_techpark_life` | Photoreal pass on r2_techpark_life.py (job 146), edits that script | `tcpl_` | `City/Ring2/TechPark/Life` |  | done (#413) |
| 184 | `pass_r2_wellness_life` | Photoreal pass on r2_wellness_life.py (job 148), edits that script | `wlnl_` | `City/Ring2/Wellness/Life` |  | done (#405) |
| 185 | `pass_r2_traffic` | Photoreal pass on r2_traffic.py (job 149), edits that script | `r2tr_` | `City/Ring2/Traffic` |  | done (#418) |
| 186 | `pass_r2_pockets_r` | Photoreal pass on r2_pockets.py (job 150), edits that script | `r2pk_` | `City/Ring2/Pockets` | | done |
| 187 | `r2_seams` | Ring 1 / ring 2 seams: walk every place ring 2 roads and districts meet ring 1's edge roads and districts; fill gaps, steps and overlaps in kerbs, sidewalks, lamps and planting with new pieces | `r2smx_` | `City/Ring2/Seams` | 112-118 | done |
| 188 | `fix_bay_cars_detail` | Fix on bay_cars_detail.py (base: main): see Fix jobs | `carx_` | `Bay/CarsDetail` |  | done (#411) |
| 189 | `fix_pass_r2_oldtown_life` | Fix on r2_oldtown_life.py (base: main): see Fix jobs | `otwl_` | `City/Ring2/OldTown/Life` |  | done (#417) |
| 190 | `ring3_roads_r` | FIRST, 191-198 wait on it (the 06:54 claim was never handed in): Ring 3 streets: every avenue and cross street carried on across ring 3, a new outer edge road, kerbs, lamps, trees | `r3rdx_` | `City/Ring3/Roads` | 112 | done | done (script is `unreal/Scripts/ring3_roads_r.py`, merged in #575; 191-198 can run) 
| 191 | `r3_lakeside` | Lakeside: a big lake with a lit promenade, lakeside restaurants on decks, a boathouse club, glass lake lofts | `lakx_` | `City/Ring3/Lakeside` | 190 (PC order) | done |
| 192 | `r3_campus` | The Campus: a green quad, lecture halls, a glass library, a student theatre, a beer garden, dorm blocks | `cmpx_` | `City/Ring3/Campus` | 190 (PC order) | done |
| 193 | `r3_estates` | The Estates: gated mansions on big lots with drives, pools and lawns, an estate park, a country club, gatehouses | `estx_` | `City/Ring3/Estates` | 190 (PC order) | done (#432) |
| 194 | `r3_fashion` | Fashion Row: glass flagship stores, boutique rows with lit windows, a design hotel, rooftop terraces | `fshx_` | `City/Ring3/Fashion` | 190 (PC order) | done (#420) |
| 195 | `r3_market` | The Night Market: covered market halls, a food hall, lantern-lit street food lanes, market lofts | `mktx_` | `City/Ring3/Market` | 190 (PC order) | done (#423) |
| 196 | `r3_music` | Music Row: a concert hall, live music bar rows with marquees, jazz clubs, record store rows, music lofts | `musx_` | `City/Ring3/Music` | 190 (PC order) | done (#427) |
| 197 | `r3_cinema` | The Cinema Quarter: grand cinemas with marquees, a studio backlot of set streets, a rooftop cinema, cafe rows | `cinx_` | `City/Ring3/Cinema` | 190 (PC order) | done (#431) |
| 198 | `r3_resort` | The Lagoon Resort: a huge lagoon pool with sand edges, resort hotels, cabana rows, a beach club, villas | `rsrx_` | `City/Ring3/Resort` | 190 (PC order) | done |
| 199 | `fix_pass_r2_sports` | Fix on r2_sports.py (base: main): see Fix jobs | `sptx_` | `City/Ring2/Sports` |  | done (#422) |
| 200 | `fix_r3_fashion` | Fix on r3_fashion.py (base: main): see Fix jobs | `fshx_` | `City/Ring3/Fashion` |  | done (#435) |

## Wave 2 (Ryan, Dec 12 night): jobs 80-111, in three layers

Ryan: "There's a lot more that we still need to build, so I want you to let her rip." About twenty workers on the PC
and the MacBook share this list. Claim before you start (RULES.md step 2); the claim branch is `swarm/<job-id>`, and
only one push can win, so the two machines never take the same job. Take the first `open` job in the lowest layer.

1. **District buildings (80-86):** fill what the district jobs left empty. Find empty blocks at run time: a block
   where `city_clear.Clearance` finds no building is empty; never guess. Build on `district_plan.theme_blocks(...)`
   with that district's theme and the same rules as 35-39 (`EDGE_KEEP`, plinths, skip steep lots). If the district's
   own script isn't on main yet, read it on its branch (`swarm/out_north`, `swarm/out_south`, `swarm/out_west`) and
   build against it.
2. **Streets and blocks (87-93):** street life, parks and buses on top of the buildings. Stand everything on
   `clear.ground(x, y)`, stay off the asphalt except parked and moving cars, and keep kerbs and crossings clear.
3. **Detail and props (94-111):** photoreal passes on scripts built before the bar. These edit the named script in
   place (same prefix, same folder): real meshes instead of engine cubes, real thickness and materials, lit glass,
   no browns, no people. Keep what it places where it places it unless something is plainly wrong; log any move.

Needs here is the PC's run order, not a reason to wait: write the script now. Every job keeps the usual rules:
additions only, never save, destroy only your own prefix, `Clearance(own_prefix=...)`, no people, no real brands,
and the bug and cleanup passes listed in the hand-in. Bridget reviews and merges in layers, seams first.


## Dec 13: fix jobs first, then ring 2 (jobs 112-131)

Ryan (Dec 12, going to bed): "just get everybody to keep working because tomorrow when I wake up I want to see a whole
bunch of new fucking districts in this city looking good." Take jobs in this order: **fix jobs (119-131) first**, then
ring 2 (112-118), then the open layer 2 and layer 3 jobs above (90-93, 100-108).

**Re-issued jobs (90-93, 100-102, 104-108).** Their Dec 12 claim branches sat for hours with no hand-in, and claim
branches can't be deleted from here, so these jobs now have new ids ending in `_r`. Claim `swarm/<id>_r` (for example
`swarm/northwest_life_r`), but write or edit the script under its old name (`unreal/Scripts/northwest_life.py`, or the
script a pass job names). Hand in within three hours of claiming, or push what you have.

**Dec 12 drafts not taken (100, 101, 108).** The PC launcher pushed drafts for these on `swarm/<old id>`; they only added
clearance checks, so they aren't the photoreal pass the job asks for. Start again from main:
- 100 `pass_city_hq_kit_r`, 101 `pass_city_bldg_types_r`: each HQ / building block still has the generated `towx_` tower
  these jobs replace by design. Give your `Clearance` an exception for `towx_` on your own blocks, or every building is
  skipped. Then do the real pass: facade depth, mullions, lit glass, lobbies, roof plant.
- 108 `pass_bay_cars_detail_r`: job 3 replaces the old box cars (`bay_cars_body_car_*`, `bay_cars_cabs`) by its own design;
  that stays. Don't stop the script; do the photoreal pass on the cars it builds (body shape, glass, wheels, lights).

### Fix jobs (119-131)
Each one fixes review findings in one script. Same prefix and folder as the job it fixes; change nothing else.
- **Base: main.** Claim `swarm/<fix-id>` from `origin/main` as usual and edit the script on main.
- **Base: swarm/<branch>.** That script isn't on main yet. Claim from its branch instead:
  `git fetch origin && git switch -c swarm/<fix-id> origin/swarm/<branch> && git commit --allow-empty -m "claim <fix-id> (<machine>, <tool>)" && git push origin swarm/<fix-id>`.
- Fix every point listed, do the bug and cleanup passes, run `python -m py_compile` and `pyflakes`, push, and hand in
  with what you changed for each point.

- **119 `fix_out_south`** (`out_south.py`): `build_mall` checks clearance only to block-local x 1050, but the marquee reaches
  x 1480 and the arcade roof x 1270. Check both projections before queuing them, and claim their slabs and columns.
- **120 `fix_strip_infill`** (`strip_infill.py`): the empty-block test counts job 34's sidewalk railing posts (15 cm outside
  the block line, inside the 50 cm clearance margin), so blocks with railings read as occupied. Ignore `oroadx_` pieces
  (or test with no margin past the block line) so only buildings make a block occupied.
- **121 `fix_marina_infill`** (`marina_infill.py`): (a) `chan_walls` is one solid cube over the chandlery footprint, burying
  the west shop glass and door; build the walls as pieces round the shopfront opening. (b) condo slab tops skip the 735 cm
  level (420, 1050, 1365, 1680): put a slab at every `H1 + k*FH`, and start balconies at the first upper floor.
- **122 `fix_neon_infill`** (`neon_infill.py`): the diner's full-height opaque core (cx +-836, cy +-136) runs through the
  counter and its neon strip. Remove it or shrink it to a back-of-house wall behind the counter.
- **123 `fix_uptown_life`** (`uptown_life.py`): (a) the car obstacle check rejects job 34's pitched road segments
  (`oroadx_`), so sloped streets get no cars: leave the road surface out of the car check. (b) the body pitch sign is the
  opposite of the wheels on a grade: tilt the body and glass the same way as the wheels.
- **124 `fix_strip_life`** (`strip_life.py`): (a) taxis, the limo loop and travel lanes face the wrong way. We drive on the
  right as `street_traffic.py` does: +x traffic on the +y (north) half of the street. (b) palm checks and claims cover only
  200 x 200 cm; cover the frond reach (fronds 300-380 cm plus lean).
- **125 `fix_out_park`** (`out_park.py`): (a) bench back slats share the `bench_slat` batch key with the seat slats, so they
  render as seat slats: give them their own key. (b) the plaza ring's 26 segments still overlap: size them so neighbours
  butt edge to edge, no overlap.
- **126 `fix_bay_trees_detail`** (`bay_trees_detail.py`): removing the old `blob` guard changed how many random numbers each
  crown draws, so every later tree changes size. Draw the same numbers as before so heights and crowns match.
- **127 `fix_city_signage`** (`city_signage.py`): the street-name sign's 2 cm spine runs through both blades and the lettering
  (faces 0.65 cm off the axis). Move the spine behind the blades or set the faces and text out past it.
- **128 `fix_hoods_infill`** (`hoods_infill.py`, base `swarm/hoods_infill`): (a) the pool house is built in world coordinates
  (lands near world -1500, 1600, z 30): build it with `mf.sub(cx, cy, z=30.0)` in the pool's frame. (b) the plinth cap
  covers the lap pool: leave an opening over the basin. (c) the spa body is a solid cylinder over the water: make it a wall
  round a lower floor so the water shows.
- **129 `fix_arts_life`** (`arts_life.py`, base `swarm/arts_life`): (a) `Batch.bar()` and `Batch.seg()` pass eight arguments
  to the nine-argument `xform()`, so every bike, ring sculpture and string wire raises TypeError and the whole block is
  lost: pass yaw, pitch, roll, sx, sy, sz in the declared order. (b) the food court's fallback spots check and claim with
  `f.yaw` but build at `f.yaw + yaw`: check the final rotation.
- **130 `fix_city_enterable`** (`city_enterable.py`, base `swarm/pass_city_enterable`): the clearance box starts below
  `ground_z`, so a raised lot pad (`city_grid.lot()`, from -3810 up) blocks its own tower, after the old towers were already
  deleted. Start the check just above the pad top.
- **131 `fix_bay_lamps_detail`** (`bay_lamps_detail.py`, base `swarm/pass_bay_lamps_detail`): (a) `Clearance` is made before
  the old `bay_street_lamp_poles` are destroyed, so every replacement is rejected at its own spot and the lamps are lost.
  Make the Clearance after removing them (or ignore them). (b) the arm mesh runs from local 0 to 100 but is placed at its
  old centred midpoint: anchor it at the collar.


**Edit the script in place.** Fix jobs 119-131 were handed in as copies named `fix_<name>.py`; Bridget moved each one
over its original name when it merged. For 132 onward, edit the original script (`out_south.py`, `hoods_infill.py`,
`r2_hillside.py`, `r2_wellness.py`) and don't add a `fix_` copy.

- **132 `fix2_out_south`** (`out_south.py`): the arcade claim (block-local x 2000-2180, up to `base + g1 + 50`) is made
  before the marquee check (x 2000-2420, from `base + g1 + 10`), so the marquee always fails against the arcade's own
  claim. Run both `is_clear` checks first, then claim both.
- **133 `fix2_hoods_infill`** (`hoods_infill.py`): `build_school()` claims the school site out to local x 370 before
  `school_yard()`, but the play court starts at x 350 and `level_pad()` checks it with a 10 cm margin, so the court is
  always rejected. Start the court past the claim (x 390 or more) or check it before the school claim.
- **134 `fix_r2_hillside`** (`r2_hillside.py`, base `swarm/r2_hillside`): (a) crash: the vineyard sign passes `70.0` as
  `rgb` and the colour tuple as `yaw` (`Frame.text` takes `size, rgb, yaw` after `zc`), so both vineyard blocks are lost.
  (b) `curtain_band`'s fourth argument is the bottom height, not a side offset: the villa glazing floats at z 1000. Build
  it on a sub-frame moved to y 1000 so it covers the living level's front (z 0-640). (c) lookout glass panels are turned
  to `90 - a`; the tangent for a panel placed at angle `a` is `90 + a`, as the glass rail loop does.
- **135 `fix_r2_wellness`** (`r2_wellness.py`): (a) cafe signs use `b.text` with local offsets, so they land near the
  world origin: use `f.text`. (b) the court pergola, turned 90 degrees, runs to local y 2750 but the plinth stops at 1950:
  turn it along the court edge or check and build a site that covers it. (c) the fountain's 540 x 540 stone box covers
  the water: build the rim from four side pieces so the water shows.

- **136 `fix_ring2_roads`** (`ring2_roads.py`): (a) a tie to ring 1 is accepted wherever `ground()` hits, even where
  `out_roads.py` skipped that street, so a road can end below the terrain: accept a tie only where ring 1's footway
  (`oroadx_walk`) is actually there, otherwise leave a stopped end. (b) the junction height solver doesn't reject water
  samples as `sample_link()` does: call `water_at()` there too and skip a junction with water under it.
- **137 `fix_r2_techpark`** (`r2_techpark.py`): the terrace hedges ignore their 90 degree turn and run across the pool and
  footbridge, past the +-1700 cm terrace: turn them along the side borders and keep them inside the checked terrace.
- **138 `fix_r2_gardens`** (`r2_gardens.py`): (a) heaters, herb boxes and the parterre fountain add `f.oz` to a world
  height from `spot_ok()`, so they sink a whole site height: subtract `f.oz` or use a ground-level frame. (b) apartment
  slabs swap `dt` and `wt`: pass `dt + 70` as x and `wt + 70` as y. (c) towers have no roof slab under the roof garden:
  add a roof deck at `top` with the top tier's footprint.
- **139 `fix_r2_sports`** (`r2_sports.py`): (a) the rec hall checks its lot as W x D but builds D x W, so it overhangs
  the plinth: pass the built dimensions to `find_lot`. (b) the aquatic hall's long glass walls are turned along y and run
  through the pool: turn those frames to face +-y so they close the long sides.
- **140 `fix2_bay_lamps_detail`** (base `swarm/fix_bay_lamps_detail`; write the result as `bay_lamps_detail.py` and
  delete `fix_bay_lamps_detail.py`): (a) the old `bay_street_lamp_poles` / `_heads` are read but left in place, so old and
  new lamps overlap: destroy those listed actors after reading their transforms. (b) the waterfront pole check starts at
  -3802, below the seawall top (-3700), so every quay lamp fails against its own wall: start the check above the support
  or leave the quay walls out. (c) the 11 south-deck lamps (x 7000-22000, y -9250) sit inside `city_clear.WATER`'s east
  rectangle: let those known deck spots through the water rule, still checking real obstacles.

- **141 `fix_r2_oldtown`** (`r2_oldtown.py`): on the wine-bar, bistro, hotel and parking blocks the four forecourt strips
  each run out to `PAVE_LINE` (4495) but only to `FACE` (3200) along the street, so every outer corner keeps a 13 x 13 m
  unpaved square: run the strips (or add corner pieces) so the corners are paved too.
- **142 `fix2_r2_sports`** (`r2_sports.py`): the aquatic hall's lengthened roof ribs slope the wrong way: positive roll
  turns local +y toward -z, but `ang` assumes +y turns toward +z. Flip the roll sign so each rib joins its chord.

- **151 `fix3_bay_lamps_detail`** (`bay_lamps_detail.py`): the new `SM_LampX_*` meshes are built with simple collision
  off, so the poles are walk-through. Give the pole and base meshes simple collision the way `city_furniture.py` does its
  upright posts; leave lens and trim visual-only.
- **152 `fix2_arts_life`** (`arts_life.py`): (a) `bar()` negates the pitch, so every sloped bar slopes the wrong way
  (positive pitch raises local +x); drop the negation in `bar()` only, `seg()` keeps its own convention. (b) The `yaw=0`
  mural fallback in `build_block()` and the `yaw=0` fallback in `bike_rack()` check a box along x while the piece runs
  along y; compute the checked and claimed box from the final frame and the real footprint.
- **153 `fix2_r2_hillside`** (`r2_hillside.py`): on flat or gentle lots the lower terrace is forced
  220 cm under the middle one and ends up buried (the platform box inverts and is dropped). Set each terrace's height
  from the ground under that terrace, or raise the site base so every step stays above ground.
  Also: the hill hotel's forecourt overlaps the upper wing's platform; move it clear of that platform.

**154 fix_r2_traffic.** Cars on graded ring 2 streets get rejected by the asphalt fill under them (`r2rdx_asph_*` boxes from ring2_roads count as obstacles in Clearance). Leave the supporting road boxes out of the car clearance check (for example skip labels starting `r2rdx_asph`), and keep checking real obstacles.

**155 fix_r2_pockets.** (1) The slide runs along the same line as the swings and goes through the first swing seat. Move the slide off the swing line (for example offset it sideways by the swing frame's width plus 60 cm). (2) The name monolith's text faces the wrong way and starts inside the stone. Put the text on the monolith's broad face, just in front of the surface, facing out.

**156 fix_r2_wellness_life.** `Clearance.ground()` accepts roofs and water as ground, so lanterns and furniture can land on hotel roofs or in pools (for example `gap lantern B-N6 2`). Reject a hit whose actor is a building or water (by label prefix) and skip that spot.

**157 fix_hoods_life_r.** (1) Pool loungers can land on water: the out_southwest lagoon water (ellipse 860 x 660 cm) counts as ground in Clearance. Check every lounger footprint corner is outside the water ellipse and on the deck. (2) Car lamps and number plates use yaw 0, so on north/south cars they stick out sideways. Pass the car's yaw and grade to those boxes like the body.

**158 fix3_r2_hillside.** Hotel forecourt: if any forecourt ground sample is None, skip the forecourt. If the ground under the forecourt rises above the deck, skip it (don't clamp the deck under the terrain).

**159 fix_city_hq_kit.** The roof railing is a rectangle inset 70 cm, but the bronze tower's roof has 250 cm chamfered corners, so the corner posts float. Build the railing along the chamfered roof outline.

**160 fix_city_buses_r.** (1) After a stopped bus slides to a fallback spot, recheck its whole footprint with clear_of_juncs() so it never sits in a junction. (2) BUS STOP text faces the wrong way and sits inside the sign blade; put it on the blade's broad faces, just in front of each surface.

**161 fix_northwest_life.** Bus stop height probes at ±200 cm run across the sidewalk, so one lands 5 cm from the block edge, misses the walk and every stop is skipped. Sample along the sidewalk (parallel to the kerb) instead.

**162 fix_r2_gardens_life.** Lily pads use the pond's centre height, so they sit inside the opaque water. Put them on the water's top surface plus 0.5 cm.

**163 fix_r2_techpark_life.** (1) Scooter dock markings are 0.4 cm thick and Batch.box drops anything under 0.5 cm, so none appear; make them 0.6 cm. (2) The shelter ad panel runs through the +y glass side wall; move the whole ad assembly inside the wall.

**164 fix_city_bldg_types.** A REAL_BUILDINGS entry without `name` now passes None to the text actor and can abort the build. Restore `name = name or look.upper()` before constructing the building.

**165 fix_out_ship.** Navigation lights are swapped. +y is port, so it gets red (`navred`), and -y is starboard, so it gets green (`navgreen`).

**166 fix_r2_oldtown_life.** The festoon wires pass centre/size arguments to Frame.box, which takes bottom/top heights then width/depth, so the wires come out as 36 m rods. Build each wire segment with Batch.seg between the bulb points.

**167 fix2_hoods_life_r.** The lounger-vs-pool ellipse test only checks corners and the centre, so a footprint edge can cross the water (e.g. lagoon radii 860 x 660, 480 x 420 footprint at (1060, 0) yaw 90). Also test points along each footprint edge (every 20 cm) against the ellipse.

**168 fix_r2_sports_life.** Fan plaza bulb wire endpoints are only translated, not rotated with the plaza, so on turned plazas the wire floats away from the bulbs. Put both endpoints through Frame.world() (or use a frame seg helper) before queuing the segments.

**176 fix_out_seawall.** The wall-course clearance check runs once over a whole bank edge, so one boat hull touching it (e.g. bay_boat0_hull on the west bank) skips all 155 m of ashlar after the old actors are gone. Check each block, or spans of a few metres, and skip only the blocked ones.

**177 fix_out_promenade.** The new lit-window mask hashes `along - L.x`, mixing a world coordinate with a window-local one, so on turned or scaled houses one pane flickers between lit and unlit strips. Hash the window centre in one space (world centre of the window). Also send the warm interior light to emissive as well as base colour, so lit windows still glow in shade and at dusk.

**178 fix_pass_r2_gardens.** The garage cars' lamp tuples use the lamp height as its z, so sedan and SUV lamps float below the body (body starts at 22/26 cm). Use r2_traffic.py's lamp centres (sedan 62/64 cm, SUV 72/76 cm) and convert centre and height to bottom and top.

**179 fix_pass_r2_hillside.** The lookout's lit ceiling (z 390-395, r 1590) sits inside the solid `lookout_head` cylinder (z 374-396, r 1630), so nobody sees it. Drop the ceiling just under the head's underside, or make the head a ring.

**188 fix_bay_cars_detail.** The number plates are scaled down twice: `build_plate_mesh()` already makes a 1.2 x 52 x 11 cm mesh, then `put()` divides the size by 100 again, so plates come out as flat strips. Place the real-sized plate mesh at unit scale (no size arguments), like the body and glass.

**189 fix_pass_r2_oldtown_life.** The new segmented bike tyres float about 1.5 cm above the ground: with ten segments starting at 0 degrees the lowest segment never reaches local z 0. Turn the ring half a segment, or size it, so the tyre underside touches the ground where `bike_rack()` stands the frame.

**199 fix_pass_r2_sports.** The aquatic hall's new inner side-wall panes are offset along local y, which runs along the hall on the turned long walls, so they sit inside the outer glass. Offset them along local x, toward the hall, to leave a real double-glazing gap.

**200 fix_r3_fashion.** (a) The flagship, hotel and gallery build depth on local x and width on local y, but `find_lot`, the plinth and the clearance claims get `(W, D)` the other way round, so the buildings overhang their plinths unchecked; the rooftop terraces also use width on x and hang past their roofs (hotel terrace to x 1900 over a crown ending at 920). Keep lot, plinth, claims and terraces in the building's own axes. (b) The window and entry frames are solid black-metal boxes in front of the glass, hiding every lit window and glass door. Build them from perimeter bars (or put a backing panel behind the glass instead).

**207 fix_r3_market.** (a) The full-size `loft_core` cube fills the lofts' ground floor up to the facade, hiding the recessed shopfronts behind solid render; split it into walls round the openings or move its front back behind the shops. (b) On slopes the market hall's entrance steps are always rejected by the hall's own claim (claimed 20 cm out, steps start 4 cm out); check the steps before claiming, or claim them together.

**208 fix_r3_music.** (a) The live rows, jazz club, record row and lofts build depth on local x and width on local y, but `find_lot`, `plinth` and `claim_site` get them the other way round, so row ends hang off their plinths unchecked; keep all of them in the building's own axes. (b) `upper_windows` puts a solid black-metal box over every pane; build the frame from perimeter bars so lit windows show.

**263 fix_r3_cinema.** (a) The marquee claim overlaps the forecourt bounds, so the forecourt `is_clear()` rejects the cinema's own claim, and the forecourt claim then blocks its own blade sign and ticket booth: on a clear flat lot you get a marquee but no blade sign, booth or forecourt paving. Check all the overlapping parts first, then claim their combined footprint. (b) The rooftop cinema building's 110 windows sit inside its 60 cm opaque walls (same y centres, 8 cm thick), so the five-storey facade looks blank. Split the walls round the window openings or move the window faces outside the wall surface.

**264 fix_r3_estates.** (a) The full granite pool deck (z -130 to +2) and the coping enclose the water and steps, so pools render as stone slabs. Build deck and coping as perimeter strips with an open centre, allowing for the ground below. (b) The parasol panels' frame uses absolute z `z0 + 222` instead of `f.oz`, so on raised ground they float far above the pole; build that frame from `f.sub` or add `f.oz`. (c) Both entry wall strips cross the gate opening at `cx + 850` (the first runs to `cx + 1300`, the second starts at `cx + 400`), so the first walls off the gate and its claim skips the second. End each strip at the gate post on its own side to leave the 900 cm opening.

### City cleanup (209-262, Dec 13)
From the PC's look-only camera walk of the whole city (`unreal/Jobs/CLEANUP_NOTES.md`, PR #383). Each job is one
heading in that file (list below): read it for where, what's wrong and what done looks like.
These are cleanup and build-out jobs, not final passes.
- **Fix it at the source.** Find the script that makes the broken piece (search `unreal/Scripts` for the place, the
  label prefix or the mesh) and fix it there, keeping that script's prefix and folder. Hand in the changed script.
- **Only if no script owns it**, write `unreal/Scripts/cl_<slug>.py` with the job's own prefix and folder. It must clear
  only its own prefix on a re-run and must never delete another script's actors.
- **Positions** in the notes are world x, y in cm. Check every placement against the ground with `city_clear`, as the
  other city scripts do; the land was being graded (job 21, #376) during the walk.
- **PC jobs** (landscape: roads buried under grass or dirt, the blue void, the land gap, hill shape and ground
  materials, the ground seam) are for the PC Claude session after the grade. Workers don't take them.
- **Held jobs** (ring 1 and ring 2 "nothing built", half-buried blocks, streets missing) wait until the grade and the
  ring 1/ring 2 re-runs land. Bridget re-opens or closes each one from the PC's next shots.
- Do the bug and cleanup passes, run `python -m py_compile` and `pyflakes`, and hand in with what done looks like met.

Job to heading in `CLEANUP_NOTES.md`:
- **209 `cl_dt_south_grass`**: "Downtown: South edge street is covered in grass"
- **210 `cl_dt_ds_grass`**: "Downtown: Streets round D-S2 and D-S3 are under grass"
- **211 `cl_dt_dn_dirt`**: "Downtown: Streets round D-N1 and D-N2 are under dirt"
- **212 `cl_dt_dn2_boxes`**: "Downtown: About 30 plain grey boxes on D-N2"
- **213 `cl_dt_axis_end`**: "Downtown: The Axis boulevard stops at a dirt hill"
- **214 `cl_dt_dead_ends`**: "Downtown: Streets run straight into raw hillsides"
- **215 `cl_dt_debug_text`**: "Downtown: Debug text labels show in the scene"
- **216 `cl_dt_boxy_cars`**: "Downtown: Cars are boxy and toy-like"
- **217 `cl_dt_ball_bushes`**: "Downtown: Ball bushes and pill-shaped hedges"
- **218 `cl_dt_lane_posts`**: "Downtown: Dark posts stand in the traffic lanes"
- **219 `cl_dt_bare_plazas`**: "Downtown: Big bare plazas round the towers"
- **220 `cl_dt_flat_windows`**: "Downtown: Flat glowing windows"
- **221 `cl_dt_pale_roads`**: "Downtown: Road surface is pale and blotchy"
- **222 `cl_dt_big_bricks`**: "Downtown: Bricks are far too big on a corner wall"
- **223 `cl_bay_float_houses`**: "Bay: Houses and their road float over the water"
- **224 `cl_bay_grey_boxes`**: "Bay: Plain grey boxes beside the houses"
- **225 `cl_bay_dirt_houses`**: "Bay: Houses east of the neon pad sit on bare dirt"
- **226 `cl_np_dirt_shore`**: "North pad: Raw dirt shore next to the pad"
- **227 `cl_np_empty_shops`**: "North pad: Shops are empty with white boxes inside"
- **228 `cl_ep_dirt_hill`**: "East pad: A bare dirt hill stands right behind the pad"
- **229 `cl_ep_flat_towers`**: "East pad: Towers are flat white with black window squares"
- **230 `cl_ep_sw_street`**: "East pad: Street ends at nothing on the south-west corner"
- **231 `cl_bay_drive`**: "Bayfront: Bay Drive has no road surface"
- **232 `cl_rw_edge`**: "River Walk: Outer paving edge is jagged and grass cuts across the ring"
- **233 `cl_rw_blank_paving`**: "River Walk: Blank white paving east of the ring"
- **234 `cl_park_tree_spacing`**: "Bayfront park: Trees are bunched into one mass"
- **235 `cl_palms`**: "Harbor: Palms are low-poly with plain white trunks"
- **236 `cl_bay_water`**: "Bay: Water has dark streaks"
- **237 `cl_up_streets`**: "Uptown: No streets, blocks stand in bare dirt"
- **238 `cl_up_paving`**: "Uptown: Block paving is broken and half buried"
- **239 `cl_up_empty_blocks`**: "Uptown: Block centres are empty"
- **240 `cl_up_houses`**: "Uptown: Houses on bare dirt with grey boxes and stub roads"
- **241 `cl_strip_missing`**: "The Strip: The district is missing"
- **242 `cl_strip_grass_cars`**: "The Strip: Cars and buses are parked on grass"
- **243 `cl_strip_black_palms`**: "The Strip: Palms look solid black"
- **244 `cl_arts_empty`**: "Arts District: Nearly empty, and F-N1 is half buried"
- **245 `cl_arts_seam`**: "Arts District: Straight seam between brown and green ground"
- **246 `cl_nw_empty`**: "Northwest: Nearly empty, and F-N4 sits on a sharp ridge"
- **247 `cl_nw_stray_trees`**: "Northwest: A stray line of trees and posts in open dirt"
- **248 `cl_sw_blocks`**: "Southwest neighborhoods: Four blocks with patchy paving and no streets"
- **249 `cl_ot_empty`**: "Old Town: Nothing is built"
- **250 `cl_well_empty`**: "Wellness: Nothing is built"
- **251 `cl_hill_empty`**: "Hillside: Nothing is built"
- **252 `cl_sports_boxes`**: "Sports Quarter: Seven plain box buildings"
- **253 `cl_gardens_paths`**: "Garden District: Paths are broken and pieces lie on a steep slope"
- **254 `cl_gardens_white_box`**: "Garden District: Plain white box building"
- **255 `cl_techpark_lots`**: "Tech Park: Two lots with small pavilions"
- **256 `cl_blue_void`**: "Outskirts: The land ends in a blue void"
- **257 `cl_land_gap`**: "Outskirts: Gap between the two pieces of land"
- **258 `cl_hill_triangles`**: "Hills: Ground is made of giant flat triangles"
- **259 `cl_hill_dirt`**: "Hills: Brown hills are bare dirt"
- **260 `cl_hill_yellow`**: "Hills: Southern hills are flat yellow-green"
- **261 `cl_boulders`**: "Hills: White low-poly boulders"
- **262 `cl_garden_flank`**: "Hills: Bare steep flank under the hilltop gardens"

### Hangout layer (265-289, Dec 13): add-only

Ryan's design rule (top of this file): a utopia loaded with places to hang out, added in everywhere, nothing torn out.
One job per district, plus downtown rooftops and a bay beach club. Each script is `unreal/Scripts/hang_<key>.py`.

Rules for every hangout job:
- **Additions only.** Destroy only your own prefix first. Never destroy, move or hide another job's actors. Find space
  with `city_clear.Clearance(own_prefix="<prefix>")`: empty lots, plaza edges, wide sidewalks (keep at least 3 m of
  clear walking width), waterfronts and roofs. Keep clear of lanes, crossings, doors, stairs, the tram line and the
  River Walk walkways. A district with no room logs that and ends cleanly.
- **Each place is somewhere you'd want to sit and talk:** seating clusters (lounge sofas, bar stools at a counter,
  dining tables), a bar with a back-bar and lit bottles, warm light (string lights, lanterns, uplights, fire pits),
  shade (umbrellas, pergolas, awnings), planting (palms, planters), glass rails on any edge over 1 m high, and a lit name
  sign with an invented name. Meshes built at run time the way the other photoreal scripts do it; no engine cubes, no
  people, no real brands, no browns on facades.
- **Roofs** (Athens-style views): find them with a downward trace the way `city_rooftops.py` does. Use a flat free roof
  at least 12 m x 12 m and at least 15 m up, keep 4 m from rooftop plant (`rtopx_`), cranes, helipads and hatches, and
  put a glass rail round the edge. Never on Ryan's tower (the clearance check's protected area).
- **Mix the looks** by district theme: Dubai (gold, glass, infinity edges), Vegas (neon, marquees, pool clubs), Miami
  (pastel, palms, cabanas), upscale Chicago (dark glass, brass, lounges), Rodeo Drive (palms, boutique patios),
  Hawaii (thatch, tiki torches, sand).
- Aim for 6 to 12 places per district where space allows, at least two of them on a roof or with a water or skyline
  view. Log each place and where it went.
- Self-review passes per `RULES.md` before handing in. No final pass (Ryan's hold).

- **265 `hang_rooftops`** (`hang_rooftops.py`): Downtown rooftop bars: Athens-style view terraces, lounges, pool decks and cocktail bars on the downtown tower and real-building roofs.
- **266 `hang_business`** (`hang_business.py`): Business District street life: cafe patios, wine bars, lounge terraces with fire pits, seating clusters in the plazas.
- **267 `hang_riverwalk`** (`hang_riverwalk.py`): River Walk: waterside bars and lounges on the walkways, a floating deck bar, an island plaza lounge, bank-top terraces.
- **268 `hang_strip`** (`hang_strip.py`): The Strip nightlife (Vegas): club entries with rope lines, neon bar fronts, rooftop pool clubs on the hotels, lounge patios.
- **269 `hang_neon`** (`hang_neon.py`): Neon District: rooftop lounges, canal-side bars, club terraces round the globe.
- **270 `hang_marina`** (`hang_marina.py`): Marina and harbour walk: yacht club lounge, waterfront seafood patios, dock bars, a sunset deck.
- **271 `hang_beach_club`** (`hang_beach_club.py`): Bay beach club (Miami/Hawaii): a sand beach on open shore with cabanas, daybeds, umbrellas, a beach bar, fire pits, palms.
- **272 `hang_uptown`** (`hang_uptown.py`): Uptown luxury street (Rodeo Drive): palm-lined boutique patios, a champagne bar, awning cafes, valet stands with lux cars.
- **273 `hang_arts`** (`hang_arts.py`): Arts District: gallery wine bars, courtyard cafes, a rooftop sculpture terrace bar.
- **274 `hang_northwest`** (`hang_northwest.py`): Northwest: neighbourhood pubs, rooftop lounges on the apartments, a beer garden.
- **275 `hang_neighborhoods`** (`hang_neighborhoods.py`): Neighborhoods: corner cafes, pubs, a pool club at the resort apartments.
- **276 `hang_oldtown`** (`hang_oldtown.py`): Old Town: rooftop tavernas with views (Athens), wine bars and cafe tables on the square.
- **277 `hang_sports`** (`hang_sports.py`): Sports Quarter: sports bar patios, a rooftop watch lounge with big screens, a beer garden by the stadium.
- **278 `hang_gardens`** (`hang_gardens.py`): Garden District: garden restaurant terraces, a conservatory tea lounge, a cocktail garden.
- **279 `hang_techpark`** (`hang_techpark.py`): Tech Park: rooftop bars on the glass campus, food hall terraces, outdoor work-and-talk lounges.
- **280 `hang_hillside`** (`hang_hillside.py`): Hillside: lookout lounges, vineyard terrace bars, an infinity pool club with the view.
- **281 `hang_wellness`** (`hang_wellness.py`): Wellness Quarter: juice bars, a thermal pool lounge, rooftop tea terraces, a spa cafe garden.
- **282 `hang_lakeside`** (`hang_lakeside.py`): Lakeside: lake deck bars, a floating lounge, the boathouse club terrace.
- **283 `hang_campus`** (`hang_campus.py`): The Campus: student bars, a rooftop cafe on the library, quad-side seating.
- **284 `hang_estates`** (`hang_estates.py`): The Estates: country club terrace bar, an estate park pavilion lounge, poolside cabanas (never inside a mansion lot).
- **285 `hang_fashion`** (`hang_fashion.py`): Fashion Row: champagne bars, rooftop terraces on the flagships, boutique cafe patios.
- **286 `hang_market`** (`hang_market.py`): Night Market: bar stalls, a rooftop beer terrace, lantern-lit seating courts.
- **287 `hang_music`** (`hang_music.py`): Music Row: a rooftop jazz terrace, bar patios outside the live rows, an outdoor stage lawn.
- **288 `hang_cinema`** (`hang_cinema.py`): Cinema Quarter: a rooftop cocktail bar, cafe patios, an outdoor screening lawn with loungers.
- **289 `hang_resort`** (`hang_resort.py`): Lagoon Resort (Hawaii): a swim-up bar, beach club daybeds, tiki bars, sunset cabanas.

### Apartment amenities (290-299, 360-368, Dec 13): add-only

Ryan's apartment rule (top of this file): over-the-top amenities people can explore and use, everything beautiful.
Every rule of the hangout layer (265-289) holds here too: additions only, your own prefix, `Clearance`, no people, no
real brands, logs, self-review passes, no final pass. On top of that:
- **Water that reads as water:** the city's water material, tiled or stone pool edges, steps and ledges you can see
  under the surface, sand beaches that slope into the water, wet-edge darkening. Never water hidden inside a solid deck
  (see fix 264).
- **The amenities of the richest places in the world:** lagoons and wave pools with beaches, slide towers, lazy rivers,
  rooftop and cliff-edge infinity pools with glass edges, swim-up bars, sky gardens, cabanas, daybeds, fire pits,
  palms, lifeguard stands, beach club lounges. Bright slide colours on steel towers with stairs to the top and a splash
  pool at each exit.
- **Rooftop pools:** only on flat free roofs at least 15 m x 15 m, found the way `city_rooftops.py` finds roofs, 4 m
  from rooftop plant, cranes, helipads and hatches, never on Ryan's tower.
- **Rides (for job 290):** for every slide or lazy river, write its centreline to `unreal/Content/Rides/<prefix><n>.json`
  (points in cm along the middle of the water channel, tube or flume width, `top` and `exit` points), and put an actor
  labelled `<prefix>ride_<n>` with the tag `WurkRide` at the top of the slide. The geometry is the worker's job; making
  it rideable is the PC's.

- **290 `amen_rides` (PC Claude session only):** the ride system. Walking into a `WurkRide` actor at a slide top
  carries the player down the slide's centreline from its json at a believable speed (tilting on the bends) and drops
  them into the splash pool; lazy rivers float the player along; wave pools push gently. The player can step off at
  the exit. It must work for every json in `unreal/Content/Rides/`, so new slides become rideable with no extra code.
- **291 `amen_northwest`** (`amen_northwest.py`): Northwest apartments: rooftop infinity pools and sky gardens on the midrises, a resident lagoon with a sand beach, a slide tower.
- **292 `amen_neighborhoods`** (`amen_neighborhoods.py`): Neighborhoods resort apartments: a wave pool with a beach, a lazy river, a water park slide tower, cabanas; townhome roof decks with hot tubs.
- **293 `amen_gardens`** (`amen_gardens.py`): Garden District terrace apartments: sky garden terraces, rooftop infinity pools, a garden lagoon with a waterfall.
- **294 `amen_hillside`** (`amen_hillside.py`): Hillside villas: cliff-edge infinity pools, a grotto pool under a waterfall, a slide down the slope into a splash pool.
- **295 `amen_estates`** (`amen_estates.py`): The Estates: infinity and swim-up pools on the mansion lots, a private beach club lagoon with slides in the estate park.
- **296 `amen_lakeside`** (`amen_lakeside.py`): Lakeside lofts: floating pool decks on the lake, a slide off the boathouse into the water, a lakeside beach.
- **297 `amen_uptown`** (`amen_uptown.py`): Uptown luxury towers: rooftop infinity pools with glass edges, sky lounges, a rooftop helipad club.
- **298 `amen_downtown`** (`amen_downtown.py`): Downtown residential and real buildings (bldk_, entx_, hqk_ copies): rooftop pools, sky gardens, roof cabanas.
- **299 `amen_waterpark`** (`amen_waterpark.py`): A public water park by the Lagoon Resort: a big wave pool with a beach, a lazy river, six or more slide towers, kids' splash zone.

### Parking, beaches and channel mansions (300-324, Dec 13)

**Parking (300-317).** Ryan's parking rule is at the top of this file. The parking fix jobs 301-316 each change one
script's standalone garage, same prefix and folder, base: main, nothing else changed:
- **301 `park_city_parking`** (`city_parking.py`): **Keep it, hidden:** Drop the growth-block garages (the hill garages). Keep the core and midrise ones downtown, hidden: shopfronts on the street faces, a rooftop lounge or garden on the top deck.
- **302 `park_out_north`** (`out_north.py`): **Keep it, hidden:** Uptown is a shopping hub: keep one garage, hidden (shop-wrapped street faces, rooftop garden), entrance off a side street.
- **303 `park_out_south`** (`out_south.py`): **Keep it, hidden:** The Strip is a hub (hotels, arena): keep its garage, hidden (wrapped with shops and a marquee face, rooftop pool club or lounge).
- **304 `park_r2_sports`** (`r2_sports.py`): **Keep it, hidden:** The stadium is a hub: keep one garage beside it, hidden (wrapped, rooftop sports lounge).
- **305 `park_r3_fashion`** (`r3_fashion.py`): **Keep it, hidden:** Fashion Row is a shopping hub: keep one garage, hidden (boutique-wrapped faces, rooftop terrace).
- **306 `park_bayx_east_towers`** (`bayx_east_towers.py`): **Keep it, hidden:** The Neon District is a nightlife hub: keep its garage, hidden (wrapped with club fronts, rooftop lounge).
- **307 `park_out_northwest`** (`out_northwest.py`): **Replace it:** the `parking` block gets a hangout plaza (the script's park builder plus seating clusters, a cafe or bar kiosk, shade and lights, utopia rule), no garage.
- **308 `park_out_southwest`** (`out_southwest.py`): **Replace it:** the `parking` block gets a hangout plaza (the script's park builder plus seating clusters, a cafe or bar kiosk, shade and lights, utopia rule), no garage.
- **309 `park_out_west`** (`out_west.py`): **Replace it:** the `parking` block gets a hangout plaza (the script's park builder plus seating clusters, a cafe or bar kiosk, shade and lights, utopia rule), no garage.
- **310 `park_r2_oldtown`** (`r2_oldtown.py`): **Replace it:** the `parking` block gets a hangout plaza (the script's park builder plus seating clusters, a cafe or bar kiosk, shade and lights, utopia rule), no garage.
- **311 `park_r2_gardens`** (`r2_gardens.py`): **Replace it:** the `parking` block gets a hangout plaza (the script's park builder plus seating clusters, a cafe or bar kiosk, shade and lights, utopia rule), no garage.
- **312 `park_r2_wellness`** (`r2_wellness.py`): **Replace it:** the `parking` block gets a hangout plaza (the script's park builder plus seating clusters, a cafe or bar kiosk, shade and lights, utopia rule), no garage. Also drop the parking-lot dressing in r2_wellness_life.py for that block (same job, both scripts).
- **313 `park_r2_techpark`** (`r2_techpark.py`): **Replace it:** the `parking` block gets a hangout plaza (the script's park builder plus seating clusters, a cafe or bar kiosk, shade and lights, utopia rule), no garage.
- **314 `park_r3_market`** (`r3_market.py`): **Replace it:** the `parking` block gets a hangout plaza (the script's park builder plus seating clusters, a cafe or bar kiosk, shade and lights, utopia rule), no garage.
- **315 `park_r3_cinema`** (`r3_cinema.py`): **Replace it:** the `parking` block gets a hangout plaza (the script's park builder plus seating clusters, a cafe or bar kiosk, shade and lights, utopia rule), no garage. Base on main after fix 263.
- **316 `park_r3_music`** (`r3_music.py`): **Replace it:** the `parking` block gets a hangout plaza (the script's park builder plus seating clusters, a cafe or bar kiosk, shade and lights, utopia rule), no garage.
- **300 `parking_audit` (PC Claude session only):** list every parking structure in the level (any label with garage,
  parking or deck, whatever the prefix) and what draws people within 400 m of it, into `CLEANUP_NOTES.md`. After
  301-317 are merged and re-run, remove any garage still standing more than 400 m from a hub. Note which script made
  each one, so a stray garage that no script owns gets removed too.
- **317 `parking_downtown` (`parking_downtown.py`):** underground garage entrances on downtown side streets (a ramp
  down to a lit portal with a "P" sign, barrier arms, a short lit tunnel mouth; never in the Paseo, a crossing or a
  bus stop), two or three garages on blocks with room, wrapped with lit shopfronts on every street face and with a
  rooftop lounge or garden on the top deck, and valet drop-off lay-bys with a canopy at the hotels, clubs and towers.
  Additions only, `Clearance`, never on Ryan's tower block.

**Beaches (318-323).** Each job builds 3 to 6 beach clubs along its stretch of shore, never on top of another job's
beach (job 271 included; use `Clearance`). Every rule of the hangout layer holds. A beach club is: a wide sand beach
that slopes into the water at the shore (a sand surface on the ground or over the seawall edge, wet sand darker at
the waterline, never floating over open water), beachside pools with swim-up bars and stools in the water, lounge
seating areas, gazebos, curtained cabanas, daybeds and umbrellas in rows, palms, fire pits, and a boardwalk with bars.
Pools follow the water rules of the apartment amenities (290-299).
- **318 `beach_bayfront`** (`beach_bayfront.py`): the bay's west and south shore by the bayfront park and promenade.
- **319 `beach_north_pad`** (`beach_north_pad.py`): the north pad's shore (the Marina pad).
- **320 `beach_east_pad`** (`beach_east_pad.py`): the east pad's shore round the Neon District.
- **321 `beach_far_coast`** (`beach_far_coast.py`): the far coast across the water, between the coast villages.
- **322 `beach_channel`** (`beach_channel.py`): the coves where the hills run down into the north-east sea channel (city_ocean.py).
- **323 `beach_resort`** (`beach_resort.py`): the Lagoon Resort's sand edges and the sea shore beyond it.

**324 `channel_mansions` (`channel_mansions.py`).** Ships come in through the north-east sea channel that
`city_ocean.py` cut (heading `HC` 40 degrees, half width `HW` plus falloff `HF`, from `R0` to `R1`). On both slopes of
that channel, facing the water, build 10 to 16 mansions in the style of the river houses on the Parker Strip below
Parker Dam, the bougie ones: about four storeys stepped into the slope (each storey set back up the hill), white and
stone walls, full glass walls facing the water, big terraces and balconies with glass rails, infinity pools, a private
dock at the water with a boat and a boat lift, an inclined lift or stairs down to the dock, a switchback driveway up to
a road along the ridge, and warm lights for night. Use real terrain heights: sample `clear.ground()` at every corner of
each storey and build foundation walls down to the lowest ground, so nothing floats or is buried. Skip spots with no
ground or too steep for three tiers, and log them. Additions only, prefix `chmx_`, no people, no real brands.

### Eyes on every batch (325-326, Dec 13)

**325 `shot_cams` (PC, `shot_cams.py`).** Places one camera actor per shot, labelled `shotx_<district>_<n>`, tagged
`WurkShotCam`: for each district in `district_plan.DISTRICTS` plus the River Walk, the bay, the beaches and the ship
channel, three shots at eye level (170 cm over the traced ground, on a pavement or plaza, looking along the main street
or at the main hangout spot) and one three-quarter aerial (about 120 m up, 35 degrees down, over the district centre).
Camera spots never move between runs, so shots compare night to night. After each batch the PC renders every camera at
1600x900, saves JPEGs (quality 85) as `unreal/Shots/<YYYY-MM-DD>/<district>_<n>.jpg` and pushes them on a branch
`shots/<YYYY-MM-DD>` (never to main, so main stays small), plus `unreal/Shots/<YYYY-MM-DD>/index.json` listing each shot
with its district, camera position and the jobs that last built there (from the actor prefixes in view).

**326 `shot_grade` (worker, any family with image input; Gemini or Luna is the cheap pick).** Write
`unreal/Tools/shot_grade.py`, a plain Python script (not Unreal) that reads the newest `shots/<date>` branch's
`index.json` and sends each shot to a vision model with this rubric, scored 1 to 10 each: **photoreal** (would it pass
for a photo of a real, high-end place: no blocks, boxes, toy shapes, flat or smeared materials, floating or buried
pieces, debug text, empty slabs), **utopia** (are there places to hang out in view: bars, lounges, terraces, pools, plazas
with seating, people-scale life), **finish** (roads, kerbs, planting and edges finished; no bare dirt, dead ends or gaps).
Pass mark: 7 on every score. For each shot under the mark it writes one line to `unreal/Jobs/SHOT_GRADES.md`
(date, shot file, scores, the two or three things the model names, the job prefixes in view) and one new SWARM row
after the highest number: job id `cl_shot_<district>_<n>_<date>`, prefix `cs<n>x_`, folder `City/Cleanup/Shots`, What =
the model's top problem in plain words, needs = blank, status `open`. It opens one PR with both files; Bridget merges it.
The model's key comes from the worker's own environment, never from the repo. The script makes no change to the level.
Cleanup rows it writes follow the add-only and no-final-pass rules like every other cleanup job.

### Wonders and night lights (327-338, Dec 13): add-only

The utopia rule asks for Dubai, Vegas, Miami, bougie Chicago, Rodeo Drive and Hawaii, loaded with places to hang out.
These jobs add the landmark pieces people would travel to see, and the light that makes the hangout spots feel alive
after dark. Same rules as every city job: add only (never tear out, move or re-material a built piece), every spot
checked with `Scripts/city_clear.py`, real-looking pieces only, no real brands, the self-review passes and a cross-check
from another AI family. No final pass.

- **327 `wonder_skybridges`:** pick tower pairs in the `business` district whose facing walls are 25 to 60 m apart and
  both taller than 120 m. Bridge at 60 to 75 percent of the shorter tower's height: steel truss under a glass tube,
  lounge furniture, a bar, planting, warm light. Ends meet the walls cleanly (no gaps, no poking through).
- **328 `wonder_wheel`:** about 110 m tall, 32 to 40 glass cabins, white steel rim and spokes, on the bay front near the
  marina on clear ground. Base plaza with seating, two bars, a lit queue garden. Rim lights in a soft white (no brands).
- **329 `wonder_cablecar`:** from the bay front to the hilltop gardens (`gardens` district). Station at each end with a
  bar terrace, 4 to 6 towers following the ground (trace each), two cables, 10 to 14 cabins spaced along them. Cabins are
  separate actors labelled `wccx_cabin_<n>` and tagged `WurkCableCabin` so the PC can move them later.
- **330 `wonder_speakeasies`:** in `oldtown` and `business` side streets, on building walls that face a pavement.
  A plain door with a small lit sign, a peephole, and behind a half-open door a warm bar room (bar, stools, bottles,
  low light). Never cut into another job's building: place the room as a shallow box against the outside wall.
- **331 `wonder_light_art`:** in plazas and parks with at least 30 x 30 m of clear paving or grass. Pieces glow from
  emissive materials, not dozens of lights (at most one shadowless light per piece).
- **332-338 `night_<area>`:** lights for the hangout spots in that area: festoon strings between posts or buildings
  over patios and terraces, uplights at the foot of palms and trees, lit edges on pools and water features, lanterns on
  paths, and a warm emissive glow on windows of bars and restaurants that read flat at night. Area = the districts in
  `district_plan.DISTRICTS` named in the row (downtown = `business`; ring 2 = arts, northwest, uptown, neighborhoods,
  oldtown, sports, gardens, techpark, hillside, wellness; ring 3 = lakeside, campus, estates, fashion, market, music,
  cinema, resort), plus the River Walk, marina and bay front, and the beach clubs where the row says so. Lights cast no
  shadows, and each job places at most 150 real light actors; the rest is emissive.

### River Walk and enterable-tower gaps from the PC (339-341, Dec 13)

The PC dug the River Walk (rw_river.py, job 54) and built jobs 55-59 (PR #548). Three things got in each other's way.
**These go before every other open job:** workers take 339 and 340 first.

- **339 `fix_rw_keepout`.** (a) Add to `district_plan.py` one helper, `rw_keepout(x, y)`, True inside the River Walk
  dig as `rw_river.py`'s docstring lists it (the river channel and plunge pool, both river-level walkways, the inlet
  north of `FALLS_Y` to y -9000, and the OUTER_PLOTS and ISLAND_PLOTS arcs), and inside the road bridge box that
  `rw_banks.road_bridge()` needs on road_bay_drive (`ROAD_X`, `ROAD_Y` from `rw_banks.py`, with 3 m extra each side).
  Use the same constants those scripts use; don't copy numbers by hand where a constant exists. (b) In every script that
  places trees, palms or shrubs in or near the River Walk site, skip any spot where `DP.rw_keepout(x, y)` is True and
  log the count skipped. Check at least `bay_trees_detail.py`, `city_trees.py`, `street_life.py`, `cl_palms.py`,
  `cl_bay_drive.py`, `out_park.py`, `out_promenade.py` and the bay/bayx street scripts; change only the placement
  checks, nothing else in them. The rw_ scripts plant their own trees outside the cut and stay as they are. Hand in one
  branch with all the edits and list each script changed. Why: the PC found street trees standing in the dry river
  channel, and bay shore palms on Bay Drive stopped rw_banks building the road bridge.
- **340 `fix_city_shops_towers`.** `city_shops.py` puts cafes on B-N1's south face and B-S1's north face (see the
  `block == "B-N1"` check near line 568), which is exactly where `city_enterable.py`'s two walk-in towers and their
  entrances stand, so city_enterable skips both towers. Make city_shops build nothing on B-N1 or B-S1 (log it), and
  keep every other shop as it is. City_enterable's towers are the plan for those two lots.
- **341 `rerun_rw_fixes` (PC).** After 339 and 340 merge: re-run each script 339 changed, then city_shops, rw_banks
  (the road bridge builds once Bay Drive is clear), city_enterable, then `rw_water_falls.py` (job 201, on main since
  PR #478) so the river has water and the boats float.

- **342-347 `fix_kp_<script>`, one per script (added after 339 landed).** Workers can only add their own files, so
  339 handed in the helper as `unreal/Scripts/rw_keepout.py` (`RWK.rw_keepout(x, y)`, import-safe) and these six jobs
  apply it. Each hands in `fix_<script>.py`: a copy of that script from main whose only change is, at every point where
  it places a tree, palm, shrub or planting, `import rw_keepout as RWK` and skip the spot when `RWK.rw_keepout(x, y)` is
  True, counting the skips and logging the total. Keep the original's prefix, folder, seeds and everything else the same.
  Bridget moves each over its original on merge. The scripts: bay_trees_detail.py (342), street_life.py (343),
  cl_palms.py (344), cl_bay_drive.py (345), out_park.py (346), out_promenade.py (347).

- **348 `cl_falls_mist`.** The PC built the falls (job 201, fixes in #562) and the mist at the sides looks blobby. Change
  only `mat_mist()` and the mist pieces in `build_falls()` of `rw_water_falls.py`: many small, thin, soft-edged mist
  cards in place of a few big ones, faded at their edges and at the top, kept unlit with the colour on emissive (as #562
  set it), and still clear of the walkways. Hand in `fix_rw_water_falls.py`; Bridget moves it over the original.

### Ring 2: new districts (112-118)
The city's second ring, laid out in `outskirts_plan.py` (`COLS_RING2`, `ROWS_RING2`, `RING2_AVENUES`,
`RING2_CROSS_STREETS`, `DISTRICTS_RING2`) with themes in `district_plan.THEMES` and centres in `district_plan.DISTRICTS`.
Nobody has checked that the landscape reaches all of ring 2: where `clear.ground(x, y)` finds nothing, or only water,
skip that spot and log it. Every other rule of 34-39 holds: follow the ground, plinths from the lowest ground, `SLOPE_*`,
`EDGE_KEEP`, `outskirts_plan.seed(block)`, additions only, no people, no real brands, invented names.

- **112 `ring2_roads`:** build `RING2_AVENUES` and `RING2_CROSS_STREETS` the way `out_roads.py` (job 34) builds its streets:
  asphalt following the ground up to `SLOPE_ROAD`, kerbs, sidewalks, lamps, street trees, crossings at junctions, joined
  cleanly to ring 1's edge roads with no gap, overlap or step. Read `out_roads.py` and reuse its look exactly.
- **113-118 districts:** build on `district_plan.theme_blocks("<theme>")` with the uses in `district_plan.THEMES["<theme>"]`,
  the way `out_north.py` builds Uptown (read it first; same quality bar). Each district must read as its own place:
  - **113 Old Town (`oldtown`):** stone and white-render three to five storey buildings round cobbled squares, wine bar rows
    with lit awnings and terraces, bistro courts with trees and string lights, small boutique hotels, a clock tower plaza
    at the district centre. Warm lit windows; stone, cream render, dark metal; no browns on facades.
  - **114 The Sports Quarter (`sports`):** one stadium (oval bowl, tiered seats, roof ring, floodlight masts, lit concourse),
    sports bar rows with big lit screens and patios, a rec centre with glass gym fronts, practice fields with real line
    markings and fences, an aquatic centre with a glass hall over the pools.
  - **115 The Garden District (`gardens`):** a big glass conservatory dome, garden restaurants in glass pavilions, botanical
    parks with paths, ponds and dense planting, terrace apartments with planted balconies, a covered flower market.
  - **116 Tech Park (`techpark`):** low-rise glass office campuses round green courtyards, lab blocks with metal fins,
    rooftop bars with glass rails, a food hall, a central park with a lake or long pool.
  - **117 Hillside (`hillside`):** villas stepping up the hills on retaining walls (white, glass, flat roofs, pools on their
    terraces), a lookout lounge on the highest buildable lot, a hill hotel, vineyard terraces in rows on the slopes. This is
    the one district where steeper lots are the point: terrace them with walls rather than skipping, up to 2x `SLOPE_BUILD`.
  - **118 The Wellness Quarter (`wellness`):** thermal baths (stone halls, steaming outdoor pools), spa hotels, timber-free
    yoga pavilions in glass and white, garden cafe rows, wellness courts with fountains and planting.

### Ring 2 life (143-150, Dec 13)
Layer 2 for ring 2: what stands on and between the buildings 112-118 put up. Read that district's script first
(`r2_oldtown.py` etc.) and match its look; find its buildings at run time with `city_clear.Clearance` and dress around
them, never through them. Stand everything on `clear.ground(x, y)`; stay off asphalt except parked and moving cars
(149); keep kerbs, crossings and building doors clear. Stay inside your district's blocks from
`outskirts_plan.DISTRICTS_RING2` (149 and 150 cover all six). Invented names only, no real brands, no people, no
browns on furniture. Every RULES.md pass (bug pass, cleanup pass, the photoreal bar) holds.

### Ring 2 layer 3 (180-187, Dec 13)
Photoreal passes on the ring 2 life scripts (180-186): each edits only its own script, keeps its prefix and folder, and
raises it to the photoreal bar (real materials and bevels, believable scale and spacing, no floating or buried pieces,
nothing on asphalt or through buildings). 187 `r2_seams` adds new pieces only, in its own folder: where ring 2's roads,
sidewalks and districts meet ring 1's edge roads (`outskirts_plan.NEW_AVENUES`, `NEW_CROSS_STREETS`), find gaps, steps
and overlaps with `city_clear.Clearance` and patch them with kerb, sidewalk, lamp and planting pieces matching
`out_roads.py`. Never edit another job's script. Every RULES.md pass holds.

### Ring 3: new districts (190-198, Dec 13)
A third ring round ring 2, laid out in `outskirts_plan.py` (`COLS_RING3`, `ROWS_RING3`, `RING3_AVENUES`,
`RING3_CROSS_STREETS`, `DISTRICTS_RING3`) with themes in `district_plan.THEMES` and centres in `district_plan.DISTRICTS`.
Nobody has checked that the landscape reaches ring 3: where `clear.ground(x, y)` finds nothing, or only water, skip that
spot and log it (a district with nothing to stand on logs that and ends cleanly). Every other rule of 112-118 holds:
follow the ground, plinths from the lowest ground, `SLOPE_*`, `EDGE_KEEP`, `outskirts_plan.seed(block)`, additions only,
no people, no real brands, invented names, no browns on facades.

- **190 `ring3_roads`:** build `RING3_AVENUES` and `RING3_CROSS_STREETS` the way `ring2_roads.py` (job 112) does: same
  asphalt, kerbs, sidewalks, lamps, street trees and crossings, joined cleanly to ring 2's edge roads with no gap, overlap
  or step. Read `ring2_roads.py` and reuse its look exactly; drop exact repeats in the plan lists as it does.
- **191-198 districts:** build on `district_plan.theme_blocks("<theme>")` with the uses in `district_plan.THEMES["<theme>"]`,
  the way `r2_oldtown.py` builds Old Town (read it first; same quality bar). Each must read as its own place:
  - **191 Lakeside (`lakeside`):** one big lake across the `lake` blocks (dark water, stone edge, a lit promenade with
    benches and lamps), restaurants on stone and glass decks over the water, a boathouse club, glass lofts.
  - **192 The Campus (`campus`):** a lawn quad with crossing paths and trees, stone and glass lecture halls, a glass library,
    a student theatre, a beer garden with long tables and string lights, dorm blocks.
  - **193 The Estates (`estates`):** big modern mansions (white, glass, flat roofs, pools, lawns, long drives, gates and
    walls), one per lot, an estate park, a country club with a clubhouse and greens, gatehouses on the entry streets.
  - **194 Fashion Row (`fashion`):** tall glass flagship stores with lit display windows and invented brand names, boutique
    rows, a design hotel, rooftop terraces with glass rails.
  - **195 The Night Market (`market`):** covered market halls (steel and glass roofs), a food hall, street food lanes with
    lantern strings and stalls, market lofts above shopfronts.
  - **196 Music Row (`music`):** a concert hall with a glass foyer, live music bar rows with lit marquees, jazz clubs, record
    store rows, music lofts.
  - **197 The Cinema Quarter (`cinema`):** grand cinemas with bulb-lit marquees, a studio backlot of facade set streets
    behind a gate, a rooftop cinema with a screen and loungers, cinema cafe rows, film lofts.
  - **198 The Lagoon Resort (`resort`):** one huge lagoon pool with sand edges and palms across the `lagoon_pool` blocks,
    resort hotels round it, cabana rows, a beach club, resort villas.
- **Ryan's utopia rule (Dec 13) for the open ring 3 jobs (191, 192, 198):** give a good share of each district's lots
  to hangout places (lakeside bars, a student bar street, swim-up and beach bars) on top of the listed uses.

## City run order (Dec 12): districts first, then what stands on them

The PC's first run of the landmark jobs (60-66) had to come back out: the tram's stations and track, the theater and
the billboards landed where their districts aren't built yet (empty hills, no ground), and trees and shrubs stopped
the rest. So the city runs in waves. A job runs only once every job in its Needs is done **and in the level**; the
numbers are ids, not the run order. The PC builds the runner from this list.

1. **Ground and water** (PC only): 52 `terr_hills`, 41 `bay_inlet`, 54 `rw_river`.
2. **Streets:** 34 `out_roads`, 42 `bayx_east_streets`, 45 `bayx_north_streets`, 48 `bayx_south_streets` (after 41),
   59 `rw_streets` (after 54), then 71 `neon_canal` (PC, after 42).
3. **District buildings:** 35-39 (Uptown, the Strip, Arts, Northwest, the neighborhoods), 43, 46, 49, 55-57, 29, 51.
4. **District life:** 44, 47, 58, 68, 69, 70.
5. **Landmarks:** 60 `tram_line`, 61 `port_entry`, 62 `obs_deck`, 63 `conf_center`, 64 `strip_arena`,
   65 `strip_theater`; then 66 `city_ads`; then 67 `teleport_marks` last.

**Landmarks clear their own spot.** Jobs 60-66 build with `city_clear.Clearance(..., clear_vegetation=True)`: trees,
palms, shrubs, hedges and scrub inside a piece's box are removed and logged, and the spot counts as clear. Buildings,
towers, the bay and the protected tower plaza still block, and nothing is removed when they do. Every other job stays
additions only.

No district sub-levels: `Floor1` is World Partition, which already saves each actor in its own file.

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

**Which models (Ryan, Dec 12, 12:33 AM, replaces the Dec 11 rule):** bulk city work runs on **Claude Haiku** (3-4 worker
sessions), **ChatGPT Luna** (Codex), **OpenCode Go on the free model**, **Muse Spark** ("We need to use MuseSpark") and the
**local Qwen4 35B A3B on the Mac**. Each worker does its own second pass before handing in (the self-review rule in `RULES.md`).
No Grok, no larger Claude models on worker jobs, and no local models on the PC while Unreal is open. **Astra** (Kori) is only
for faces and office interiors ("Astra is only supposed to be used for critical features"), never city, outside or props.
Bridget reviews and merges all city and office swarm work (Ryan, Dec 12); Grady keeps FLY/app merges and releases. A hand-in is
sent back unless it lists what its own second pass fixed, meets the photoreal bar, and adds only inside its own job area.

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
**Picture to match:** blacksite-comms `references/city/port-of-entry.png`. Falling short of it gets the hand-in sent back.
A marina in the bay: floating pontoons with cleats and power pedestals, finger piers, a fuel dock, a harbourmaster kiosk in
white and glass, a harbour walk with railings, and moored yachts (reuse the boat builders in `bay_boats_detail.py`).
**Where:** on the water along the bay shore, clear of the existing boats (`boatd_`), the ship (`shipx_`), the quay
(`quayx_`), the seawall (`wallx_`) and the promenade (`promx_`). This is the only job allowed over the water
(`Clearance(..., allow_water=True)`); keep 60 m clear of the tower's waterside and never in Ryan's view straight out from his
office windows (the east face of the tower, y -1400..1400): put the marina north-east or south-east of it.

## 30. `city_outskirts`
Residential blocks for the outskirts: 4-8 storey apartment buildings in white render and glass with balconies, a row or two
of modern townhouses, internal courtyards with trees, a small corner shop. Exteriors only (not enterable). **Where:** the
flat `growth` blocks (`D-N2`, and `D-S3` only if it isn't `needs_grading` in `city_grid_terrain.json`; `D-S2` is job
63's since Dec 12), the front two thirds (job 24 may take the back third). Keep the growth sign where it stands and 10 m clear around it.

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
`Scripts/city_clear.py`, scripts only, one shared checkout, no big files. Workers on these follow the model rule above (Haiku, Luna, OpenCode Go free,
Muse Spark, local Qwen4 on the Mac; no local models on the PC while Unreal is open). **Removes: nothing.**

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
**Themes (Ryan, Dec 12; see "The city direction" below).** Each district is now a different night out, so the mix
below is replaced by its theme: build on `district_plan.theme_blocks("<theme>")` with the uses in
`district_plan.THEMES["<theme>"]` (35 Uptown, 36 the Strip, 37 the Arts District, 38 the Neon District, 39 the
neighborhoods; each theme is described under "The city direction" at the end). The building rules in this section still hold: plinths,
`EDGE_KEEP`, `outskirts_plan.seed(block)`, skip steep lots. Parks and garages are the same as before.

The old generic mix, for reference:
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
  (`outskirts_plan.OUTER` ends at x -7330). A gentle, natural curve, not a straight cut. **Dec 12: also stay east of
  x 21000**, clear of the River Walk (`district_plan.RW_SITE`, x -3290..20000), which gets the west part of the pad.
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

## 43. `bayx_east_towers` (needs 42, 71)
**Picture to match:** blacksite-comms `references/city/neon-district.png`. Falling short of it gets the hand-in sent back.
**Dec 12: the east pad is the Neon District now** (Ryan: "a city across the bay ... a little bit sci-fi, but also still
realistic"; see the theme under "The city direction"). On the blocks in `bayx_east_blocks.json`, minus the globe block
(job 69) and the canal (job 71), with the uses in `district_plan.THEMES["neon"]`: sculpted towers that curve and taper
like sails (white panels and glass, 15-45 storeys, teal and pink light strips running up the edges and round each floor
plate), one spiral landmark tower wrapped in a pink-lit ribbon, apartment towers with curved balconies on both banks of
the canal, clubs at the foot of the towers (each a different look, glowing invented signs), a hotel with a rooftop pool
club, a late-night spa, lounges. Leave a podium terrace on each tower at catwalk height (`district_plan.NEON_SLAB_Z` +
1500) for job 70 to land on, and log where. Real floor-to-floor heights (3.6-4 m, 3.1 m residential). Exteriors only,
plus lit lobbies. Keep 3 m inside each block line.

## 44. `bayx_east_life` (needs 43, 69, 70, 71)
**Picture to match:** blacksite-comms `references/city/neon-district.png`. Falling short of it gets the hand-in sent back.
Holographic-looking signs over the streets and plazas (glowing glass panels with invented abstract graphics, no
brands), sports cars on the curving roads and at the club doors, palms with uplit trunks in planters, people, small lit
boats on the canal, light pooled on the wet-look paving. Then, on the east pad's streets and sidewalks: parked and moving cars in the lanes, palms and street trees in grates between the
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
The big empty lot west of the bay (`bay_ground_south`), **east of x 21000 only** since Dec 12: the River Walk
(`district_plan.RW_SITE`) takes the west part. Job 41's inlet runs across it, so this waits until the channel is in. Then: a street grid on the dry land either side of the channel, carried on from the downtown grid's streets and tied
into job 42's avenue, with a bridge (job 41's look) wherever a street crosses the channel. Write
`unreal/Scripts/bayx_south_blocks.json`.

## 49. `bayx_south_blocks` (held: needs 48)
On `bayx_south_blocks.json`: mostly 6-14 storey mid-rise and residential with lit ground floors, one block as a park
(lawns, paths, trees, a fountain or reflecting pool, benches), and street life as in job 44.

## 50. `bayx_mid_park` (replaced by 54-59)
Replaced on Dec 12: this strip is the River Walk's ground now. Kept here for the record. The bare strip south of the bayfront park (`bay_ground_mid` south of `bay_lawn`: x -3290..6500, y -40000..-12400): carry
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

---

**Claimed before the Dec 12 rewrite:** workers on 30, 35, 36 and 37 read the job text again before building. Job 30 skips `D-S2` (job 63's). 35, 36 and 37 build the Uptown, Strip and Arts themes from `district_plan.THEMES` and `theme_blocks()`, and leave `D-S4`, `D-S5` and `B-S5` to jobs 64 and 65. Job 50 is gone; take another open job.

# The city direction (Dec 12): jobs 54-67

**Reference pictures (Ryan, Dec 12): "this is the kind of shit that I want don't fall short of it."** Six pictures in
blacksite-comms `references/city/` set the bar for these jobs: `river-walk.png` (54-59), `strip-at-night.png` (the Strip at night: Bellagio-style fountains and marquees; 36, 64-66),
`elevated-tram.png` (60; a loose guide, "something like that, but maybe not exactly", so the quality bar, not the layout) `port-of-entry.png` (61, 29), `neon-district.png` (43, 44, 69-71) and `uptown.png` (35, 68). Match each picture's fidelity, night lighting, density and life (people,
boats, cars, cafe tables, string lights, fountains). Layout still comes from this file and `district_plan.py`. Bridget sends back
any hand-in that falls short of its picture, and the PC checks its shots against the picture when it runs the script in.


Ryan's city planning session (Dec 11-12), written up by Taylor in blacksite-comms PR #36
(`references/city-planning/city-planning-direction-2026-12-11.md`) and tracked in Wurkit as AWK-32. Read it once before
you take one of these jobs. The short version: an island city you reach only by boat; "everyone lives like a rock star",
no run-down streets anywhere; every district a different night out; "everywhere you walk needs to be the fun part";
"the city should look better at night". **Don't tear down what's built**: these jobs go on empty ground or ride on jobs
that are still open.

Every place, size and angle below lives in `unreal/Scripts/district_plan.py`. Import it; don't copy numbers out of this
page. Same rules as jobs 24-53: every spot checked with `Scripts/city_clear.py`, scripts only, the self-review passes,
whites, greys, glass, brushed and dark metal, **no browns**, real proportions, invented names and no real brands, props
from the asset kit once it lands. Lit and warm at night is part of every job here: lit windows, lit signs, uplights on
trees and facades, light on the water.

**The districts** (`district_plan.DISTRICTS`):
- **The Business District**: downtown as built. Adds the conference center (63) and the observation deck (62).
- **The River Walk**: the social heart, below street level on the water (54-59).
- **The Strip**: the Bellagio end of Las Vegas, never the trashy end. The south district (36), arena (64), theater (65).
- **The Arts District**: galleries, showrooms, market hall, classrooms, daytime energy. The west district (37).
- **The Neon District**: where the night ends. Clubs, rooftop pool club, late spa, signs glowing. Not a red light district,
  no strip clubs. The city across the bay, on the east pad (42-44, 69-71).
- **Uptown**: the classy end of nightlife, an older and richer crowd. Lounges, cigar and jazz, fine pubs, luxury
  residential towers above, a Rodeo Drive feel by the Marina. The north district (35) and its boulevard (68).
- **The Marina**: yachts, waterfront condos, Sunday afternoon. The north pad (45-47) and the harbour walk (29).
- **The neighborhoods**: townhomes and resort apartments, quieter streets, still gorgeous. The southwest district (39).

## River Walk (jobs 54-59)
Ryan: like San Antonio's River Walk, "but it has to make San Antonio look boring". Super upscale, Dubai-level. Cut an
inlet from the harbour, a waterfall drop of about 20 feet from the bay down into a lower river that loops in a big circle,
lounges, pubs, coffee shops and shops on both banks down below with patios on the water, and stairs down from the street.
"A restaurant is set dressing, a lounge is where real virtual people actually hang out and talk." Don't carve anything
through the finished downtown.

Where it goes: the empty ground south of the bayfront park and the west part of the big lot (`RW_SITE`). The river loop
is an ellipse round an island (`LOOP_C`, `LOOP_A`, `LOOP_B`); the rings (`RING`, `ring()`, `at()`) give every edge:
water, walkway, bank. River level is `RW_WATER_Z` (-4360), walkways `RW_WALK_Z` (-4260), the street -3800.

**Dec 13 (Ryan asked why the River Walk hasn't moved):** 55-59 are all on main but nothing shows until job 54 digs the
ground. To make 54 smaller, its water and falls are now job 201 `rw_water_falls`, a script any worker can write: job 54
is only the landscape dig and the hide-and-re-lay of the ground planes. 201 builds, from `district_plan` alone: the inlet
water at `WATER_Z` from y -9000 to `FALLS_Y` (`INLET` width), the lower river at `RW_WATER_Z` between the `outer_walk` and
`inner_walk` rings and the plunge pool south of `FALLS_Y`, all as thin water slabs with the bay water material; and the
falls exactly as job 54's "The falls" bullet says (glassy lip, translucent panning falling sheet, mist and foam, dark
granite faces either side). It touches no landscape and hides nothing. 202-206 are photoreal passes on 55-59's scripts
against `references/city/river-walk.png` (blacksite-comms): each edits only its own script. All of 201-206 go first.

## 54. `rw_river` (PC Claude session only)
**Picture to match:** blacksite-comms `references/city/river-walk.png`. Falling short of it gets the hand-in sent back.
**Not a worker job**: it lowers the landscape, so the PC Claude session does it in the editor. The ground there is the
landscape plus the flat `bay_ground_mid` and `bay_ground_south` planes at -3799.3, so the river can only show once both
are opened up. First take one top-down shot of `RW_SITE` and check it really is empty ground south of the bayfront park;
if anything built is in the way, stop and tell Bridget.
- **Landscape:** lower it under the inlet (`INLET`), the plunge pool south of `FALLS_Y`, and the loop between the
  `outer_walk` and `inner_walk` rings, down to `RW_FLOOR_Z` under the water and `RW_WALK_Z` under the walkways (edit
  layer, so it can be undone). Nothing outside those shapes.
- **Ground planes:** hide `bay_ground_mid` and `bay_ground_south` (hide, never delete) and lay new planes at the same
  height and material that cover exactly what they covered, minus the cut. Log the old and new extents.
- **Water:** bay water material at `WATER_Z` in the inlet, from the bay's south shore (y -9000) to `FALLS_Y`, so it reads as
  one sheet with the bay; the lower river at `RW_WATER_Z` round the whole loop and the plunge pool. The inlet crosses the
  shore deck and `road_bay_drive`: cut them for the inlet's width (hide and re-lay, same rule) and leave the gap; job 55
  bridges it.
- **The falls:** a 6.1 m drop the full width of the inlet at `FALLS_Y`: a smooth glassy lip, a white falling sheet (a
  translucent animated or panning material, not a solid slab), mist and foam where it lands, a stone or dark granite face
  either side. It's the centrepiece people see from the overlook bridge, so it has to look real.
- Push what you used as `unreal/Scripts/rw_river.py` and log in `unreal/Scripts/rw_river.txt`.

## 55. `rw_banks` (needs 54)
**Picture to match:** blacksite-comms `references/city/river-walk.png`. Falling short of it gets the hand-in sent back.
The hard edges and the ways down, all from `district_plan`:
- **Walls:** retaining walls from river level to the street on the outer side of the outer walkway and round the island,
  light limestone or pale grey stone with a dark coping, set back in short steps where planters go.
- **Walkways:** 6 m river-level walkways on both banks at `RW_WALK_Z`, pale stone paving with a darker band at the water
  edge, a low kerb lip, no railing at the water except at the falls and on bridges (San Antonio has none).
- **Stairs:** `STAIRS_OUTER` from the street down to the outer walkway, `STAIRS_ISLAND` from the island plaza to the island
  walkway, `STAIR_W` wide, stone treads, glass and steel railings, lit treads. Each landing is a little viewpoint.
- **Bridges:** street-level footbridges at `BRIDGES` (6 m wide, slim white arch or flat deck, glass balustrade, lit
  underside); a wider overlook bridge over the inlet at `FALLS_OVERLOOK_Y` facing the falls; a road bridge carrying
  `road_bay_drive` over the inlet (same lanes and kerbs as the road, the job 41 look).

## 56. `rw_lounges` (needs 54)
**Picture to match:** blacksite-comms `references/city/river-walk.png`. Falling short of it gets the hand-in sent back.
The outer bank, `OUTER_PLOTS` between the `outer_walk` and `outer_bank` rings: a continuous ring of buildings built into
the bank, so their lowest floor opens onto the river walkway and their upper floors (one to three) face the street above.
- Mix along the ring: about half **lounges and bars** (each a different vibe: cocktail lounge, wine bar, whisky room,
  rooftop lounge, piano bar), the rest **pubs, coffee shops and small shops**. Name each one (invented names), lit sign.
- **River-level fronts:** full-height glass that folds open, a patio on the walkway with seating, an awning or pergola.
- **Walk-in lounges:** at least six lounges fully enterable at river level: real-scale rooms, a bar, many separate seating
  groups (sofas, low tables, booths, a fireplace or two) so people can sit and talk, warm low lighting, soft finishes in
  whites, greys, blacks, deep blues and greens. These are the hangouts; spend the detail here.
- Upper floors: terraces and roof decks looking over the river, string lights, planters.

## 57. `rw_island` (needs 54)
**Picture to match:** blacksite-comms `references/city/river-walk.png`. Falling short of it gets the hand-in sent back.
The island inside the loop. At river level, `ISLAND_PLOTS` between the `inner_walk` and `island_ring` rings: a ring of
coffee shops, a gelato bar, small shops and two more walk-in lounges, glass fronts and patios on the island walkway like
job 56. At street level, inside `island_ring`: the island plaza, a garden with trees and lawns, seating, a large fountain or
water feature, and at `ISLAND_LANDMARK` the River Walk's landmark (a tall, lit, modern sculpture people would meet under;
job 67 puts the spawn point beside it).
- **PC, before running `rw_island.py`:** job 54 leaves the island at street level, so dig the unit footprints first:
  in each `ISLAND_PLOTS` arc, lower the landscape (edit layer) between `inner_walk` and `island_ring` to `RW_WALK_Z` and
  cut any street ground plane there (hide and re-lay). The script's street terrace roofs them at street level; it skips
  any unit whose footprint isn't dug and refuses the whole run if either walk-in lounge can't be built.

## 58. `rw_life` (needs 55, 56, 57)
**Picture to match:** blacksite-comms `references/city/river-walk.png`. Falling short of it gets the hand-in sent back.
Everything that makes it lively: patio tables, chairs and umbrellas at every river-level front; string lights zigzagging
over the river between the banks; planters and climbing green on the walls; uplights on the walls and trees; lights under
the bridges reflecting on the water; three or four slow open river boats (tour barges with bench seating and canopies) on
the loop; buskers' spots (an empty small stage or a piano on a landing); benches on the stair landings. Keep a 2.5 m walking
lane clear on every walkway.

## 59. `rw_streets` (needs 54)
**Picture to match:** blacksite-comms `references/city/river-walk.png`. Falling short of it gets the hand-in sent back.
The street level round the River Walk: a promenade along the top of the outer wall with railings to look down, trees in
grates, lamps every 25 m, benches; the street fronts of job 56's upper floors; a plaza where the tram station's stairs
land on the west side (job 60, station "River Walk", at the Paseo); paths tying into the bayfront park to the north and
into `road_bay_drive`. Signs at the street entrances with the River Walk's name and a map.

## 60. `tram_line` (needs 34, 35-39, 59: the edge roads and the districts its stations stand in)
**Picture to match:** blacksite-comms `references/city/elevated-tram.png` (quality bar, not the exact layout). Falling short of it gets the hand-in sent back.
Ryan: "The tram is elevated. You go up to a station and it runs throughout the city above the streets ... you see the city
as you go. The ride itself is part of the fun." One loop (`TRAM_LOOP`), two tracks, rail top at `TRAM_RAIL_Z` (9 m up).
- **Guideway:** a slim white or pale grey concrete box deck `TRAM_GAUGE_W` wide with glass parapets, on single columns every
  `TRAM_COLUMN_EVERY` (30 m), curved at the corners (no sharp turns, at least 60 m radius). Downtown the columns stand in the
  Paseo's planted median; outside they stand on the edge roads' centre line. Columns must miss crossings, lamps and trees
  (check every one with `city_clear.py`; shift along the line, never into a lane).
- **Stations** (`TRAM_STATIONS`, `TRAM_STATION_LEN` long): an island platform under a long glass canopy, lifts and stairs
  down to both sides of the street, the station name in lit letters, a route map board (a drawn map of the loop with all
  eight stations), benches.
- **Trains:** a sleek three-car train (glass-heavy, white and dark grey, lit inside) at four of the stations, both
  directions. They don't move yet.

## 61. `port_entry` (needs 29, 42, 45, 46: the bay's pads and harbour, so its search sees the final shoreline)
**Picture to match:** blacksite-comms `references/city/port-of-entry.png`. Falling short of it gets the hand-in sent back.
"The only way in is by boat. The port of entry is Ellis Island: you arrive, fill out your information, then enter the
world." Find a clear spot of open bay water inside `PORT_SEARCH` (water all round, at least 80 m from any shore, pad or
pier; log it) and build an island of `PORT_ISLAND` size there: a stone seawall edge, a landing plaza with palms, and the
**arrivals hall**: a grand, bright, modern glass and white-stone hall (think a modern take on a historic immigration hall:
tall arched windows, a clock), with welcome desks inside where people "fill out their information", seating, and big doors
out to the plaza. Two ferry piers with two ferries (sleek white passenger ferries). On the mainland, a matching ferry pier
at `PORT_FERRY_MAINLAND` off the tower's waterfront plaza, a short walk from the "Tower Plaza" tram station.

## 62. `obs_deck` (needs nothing)
Ryan: "the stupid-tall building in the middle of the city ... with a hangout area at the top." That's the landmark
supertall on `OBS_TOWER_BLOCK` (job 16's `towx_` landmark, 600 m). Add a crown to it: the top two storeys become a glass
sky lounge (floor-to-ceiling glass all round, a bar, seating groups facing the view, a walk-round outdoor terrace behind a
tall glass wall), and a lit spire above. Enterable at the top. Don't move or rebuild the tower; add on top and log the
roof height you found. At its base, a grand entrance lobby on the street with the deck's name.

## 63. `conf_center` (needs 24: the garage on the same pad)
On the front two thirds of `CONF_CENTER_BLOCK` (a downtown growth pad; job 24's garage takes its back third and
serves the venue): a conference center for real summits. A long low glass hall with a deep
canopy over a front plaza, a main hall (column-free, a stage, rows of seats, two big screens), four breakout rooms, a
pre-function foyer with a café, and banner frames on the facade for whatever event is on (job 66's frames). Exteriors
fully detailed; the main hall and foyer enterable.

## 36. The Strip (theme for job 36, plus 64 and 65)
**Picture to match:** blacksite-comms `references/city/strip-at-night.png`. Falling short of it gets the hand-in sent back.
The boulevard is the cross street between rows S4 and S5 (y -49500..-46500), from the Paseo west to the west edge avenue.
Hotels on the S4 and S5 blocks face it, set back behind **fountain lakes** (a long pool between the hotel and the sidewalk,
with fountain heads in rows; they don't need to dance yet), lit porte-cocheres, marquee signs, a few low lit malls and
clubs between. The towers are tall, curved or stepped glass in white, silver and pale grey (no gold, no brown), lit at night.
`STRIP_ARENA_BLOCKS` and `STRIP_THEATER_BLOCK` are kept for 64 and 65.

## Themes for 35, 37, 38 and 39, the Neon District, and the Marina (45-47, 29)
- **35 Uptown:** luxury residential towers (slim, tall, glass and white stone, big terraces, a lit crown) over a base of
  lounges, a cigar lounge, a jazz club and fine pubs with dark glass fronts and warm light. Quieter streets, wide planted
  sidewalks, valet drop-offs. **Picture to match (Dec 12): `references/city/uptown.png`**, "bougie and gangster",
  Rodeo Drive / Sunset Boulevard by the Marina. Along every Uptown street, a street wall of 4-7 storey white and cream
  classical stone buildings (carved cornices, balustraded balconies, tall arched windows, striped awnings over lit
  boutiques and cafes) with the towers set back behind it; one corner building with a copper-and-verdigris dome (it's in
  Ryan's picture, so it's the one exception to no browns); red carpets, gold stanchions and a canopy at each hotel and
  apartment entrance with a luxury car at the kerb; sidewalk cafe seating; topiary in stone planters; and a marble
  fountain plaza with cherub statues in Uptown's park block. Job 68 does the boulevard down to the Marina.
- **37 The Arts District:** galleries with big white rooms behind tall glass, furniture and design showrooms (Ryan: walk
  round a couch instead of looking at website pictures; the ground floor is one big lit showroom with sofas, tables and
  lamps set out), a market hall with rows of small stalls for trinkets and small sellers, classrooms, two small theaters,
  and coffee shops. Mostly 3-8 storeys, lots of trees and public art.
- **The Neon District (Dec 12: moved across the bay to the east pad, jobs 42-44 and 69-71):** Ryan: "a little bit
  sci-fi, but also still realistic ... neon lights everywhere ... the badass catwalk that runs over the city ... globe in
  the middle with multiple layers of like clubs where you hang out and hear different kinds of music ... the little river
  that runs through it ... apartments on the left ... and on the right." Picture: `references/city/neon-district.png`.
  Clubs (each a different look, glowing signs and light strips on the facades), a hotel with a rooftop pool club, a
  late-night spa, lounges. It should glow the most of any district after the Strip. Upscale, never seedy: no strip
  clubs, no red light. Reached across the bay by boat for now.
- **38 Northwest (Dec 12, Eli):** the bridge between downtown and the outskirts. Build on
  `district_plan.theme_blocks("northwest")` with `THEMES["northwest"]`: 6-12 storey apartment buildings (glass, white and
  grey panel, balconies, lit lobbies) over ground-floor shops and cafes with lit glass fronts and awnings, wide sidewalks
  with street trees, and one small park (lawn, trees, paths, benches, a fountain). **Picture to match:** the street
  photos in blacksite-comms `references/street/`; falling short of them gets the hand-in sent back.
- **39 The neighborhoods:** rows of modern townhomes with small gardens and roof terraces, and resort apartment blocks
  round a big courtyard with a "mini-beach" pool (sand edge, palms, cabanas), gyms and lounges on the ground floor.
  Quiet, gorgeous streets.
- **The Marina (45-47, 29):** job 46 builds waterfront condo towers and mid-rises (balconies, glass, white) instead of
  office towers; job 47 adds yacht berths and a harbour walk with cafés along its water edge, matched to job 29's marina.

## 64. `strip_arena` (needs 34, 36: the Strip's roads and blocks)
**Picture to match:** blacksite-comms `references/city/strip-at-night.png`. Falling short of it gets the hand-in sent back.
On `STRIP_ARENA_BLOCKS` at the west end of the Strip: an arena for game nights and concerts. An oval glass and white
panel bowl with a lit LED band round the top (showing a generic event graphic), a big forecourt plaza facing the
boulevard, and a row of sports bars and pubs with patios along the forecourt. Exterior only, plus the main entrance hall.

## 65. `strip_theater` (needs 34, 36: the Strip's roads and blocks)
**Picture to match:** blacksite-comms `references/city/strip-at-night.png`. Falling short of it gets the hand-in sent back.
On `STRIP_THEATER_BLOCK`: Ryan's Greek theater, a rentable stage for lectures and performances. A modern open-air
amphitheatre: a semicircle of pale stone tiers (real seat height and depth, aisles and handrails), a stage with a slim
white canopy and a back wall, lighting towers, and a garden round it with olive trees. Seats about 2,000.

## 66. `city_ads` (needs 34-39, 43, 60, 63-65: it hangs frames on what they build)
**Picture to match:** blacksite-comms `references/city/strip-at-night.png`. Falling short of it gets the hand-in sent back.
Ryan loves this: billboards and ad space all over the city, rentable later. Build empty, well-made ad frames (lit LED
screens and backlit poster frames, in sizes: tower-top screens, building-wrap screens, street-level poster frames, bus
shelter panels) on the Strip first (most of them, big and glowing), then a few in the Neon District, downtown and at the
tram stations. Show generic invented ads for now (the city's own districts, events at the arena and the conference
center, the River Walk), never a real brand. Each frame gets a label ending in its size so they can be rented by size.

## 67. `teleport_marks` (held: needs PR #180 merged)
A teleport landmark at each district centre (`DISTRICTS[...]["centre"]`; the River Walk's is job 57's sculpture): a lit
landmark people meet at (a sculpture, a clock, a fountain, each different), the district's name on a low stone sign, and a
spawn point beside it named after the district, made with `launch_spawn_points.py` (the helper the CEO desk spot uses,
which lands with PR #180). Check every spot with `city_clear.py`; on a district that isn't built yet, put the landmark on
its centre block's corner and log it.

## 68. `uptown_blvd` (needs 29, 34, 35)
**Picture to match:** blacksite-comms `references/city/uptown.png`. Falling short of it gets the hand-in sent back.
Ryan (Dec 12): Uptown is "where all of the rich, bougie, expensive people live ... close to the marina ... a Rodeo Drive
Sunset Boulevard type feel. Eateries out on the streets ... red fucking carpet into some of the hotels or the apartments."
Pick the street from `outskirts_plan` that runs from Uptown's blocks east to the bay edge facing the Marina pad (log
which), and make it the boulevard: a double row of tall palms with uplit trunks, a planted median, warm lanterns on
black posts, cobble-look crossings, topiary in carved stone planters, sidewalk cafe seating with cream umbrellas, and at
the water end a fountain plaza looking out over the yachts. Dress the sidewalks and median only; job 34 owns the asphalt
and kerbs and job 35 the buildings. Every spot checked with `city_clear.py`.

## 69. `neon_globe` (needs 42, 71)
**Picture to match:** blacksite-comms `references/city/neon-district.png`. Falling short of it gets the hand-in sent back.
On the pad block nearest `district_plan.DISTRICTS["neon"]["centre"]` (log which): a glass globe about
`NEON_GLOBE_D` (50 m) across, on a lit plinth in a round palm plaza beside the canal. A fine grid of glowing teal ribs
over clear glass, and `NEON_GLOBE_FLOORS` club floors stacked inside, each with its own look (colour, bar, booths, a DJ
riser, light rig) so you can see them from outside, and a label per floor naming its music (invented club names). A
grand entrance at plaza level, lifts and a stair in the core. The plaza: palms in lit planters, benches, light in the
paving.

## 70. `neon_catwalk` (needs 43, 69)
**Picture to match:** blacksite-comms `references/city/neon-district.png`. Falling short of it gets the hand-in sent back.
An elevated glass skywalk that loops over the district at about 15 m: an enclosed glass tube with a white
structure, teal light strips along both edges, landing on the podium terraces job 43 logged and passing beside the globe.
Slim curved columns down to the streets where it has to; never on a crossing, junction or the canal's water. People on
it, benches at the bends.

## 71. `neon_canal` (PC Claude session only, needs 42)
**Picture to match:** blacksite-comms `references/city/neon-district.png`. Falling short of it gets the hand-in sent back.
**Not a worker job.** It cuts through the pad's slab, so the PC Claude session does it. A canal about 15-20 m wide running
through the pad from one bay edge to another in a gentle curve, past the globe block, on one of job 42's interior
streets (that street becomes canal-side promenades on both banks, cars off it). Water at the bay's height, lit teal from
below; stone banks with railings, steps down to small boat landings, footbridges and one road bridge where streets cross.
Hide the slab under the channel (hide, never delete) and log it in `unreal/Scripts/neon_canal.txt`.

## Floors 8/9 custom pieces (jobs 72-79, Ryan, Dec 12)
**Pictures to match:** blacksite-comms `references/floor8-9/v2/` (the five pictures and `BRIEF.md`). Each job names
the picture its piece comes from. A piece that doesn't read like the one in its picture goes back.

Ryan said go on a five-step plan: the PC builds the shell, places standard pieces (chairs, sofas, poufs, desks, plants,
paper lanterns, globe pendants, props) from Fab and Megascans, then lights and dresses the floors. Jobs 72-78 are only
the custom pieces no library has. The bar is AAA, not a C-grade game. These are not Unreal scripts: the hand-in is glb.
- **Tools:** Blender (headless, 5.x; in the cloud it's the `bpy` package from PyPI on Python 3.11) or Sculta. Sculta
  makes no UVs, so any piece modelled there gets its UVs in Blender. `sculta/trial-2026-12-11/` shows the setup.
- **Who (Dec 12):** cloud Bridget's Blender workers build 72-78. The Mac workers have no Blender and no current copy
  of the repo, so these jobs moved off them; a worker without Blender and a fresh clone doesn't take a glb job.
- **Materials:** the PC puts real scanned materials (oak, concrete, moss, glass, black metal) on the pieces in Unreal.
  So give every piece clean UVs at real-world scale (1 UV unit = 1 m) and one material slot per surface, named after
  it: `oak`, `oak_fluted`, `oak_dark`, `concrete`, `plaster_white`, `moss`, `fern`, `glass`, `black_metal`, `stone`,
  `soil`, `led`. Pack preview textures of your own into the glb so the render reads right; they get swapped later.
- **Format:** glTF 2.0 binary (`.glb`), metres, one piece per file, in your job's folder only. Ids
  `f89.<arch|furn|decor>.<kind>.<variant>`, used as the file name. Floor pieces sit on Z=0 at their footprint centre;
  wall pieces have the back face at Y=0, bottom at Z=0, centred on X. Everything faces -Y. No negative scale, no
  leftover modifiers, bevelled edges (nothing perfectly sharp). Add a `catalog.json` in your folder (id, size, file,
  material slots, picture it matches).
- **Preview:** render each piece with `sculta/trial-2026-12-11/tools/judge_render.py` and put the render next to the
  crop of its picture in `previews/` in your folder.
- **Self-review:** the passes in `RULES.md` apply: at least one bug pass and one cleanup pass, held against the
  picture at the photoreal bar. List what each found in your PR.
- **Hand-in:** a PR from `swarm/<job-id>` that adds files under your folder and nothing else. Bridget reviews and
  merges it, or sends it back.

## 72. `kit89_glass9` (cloud Blender worker)
From `floor9-wall-offices.png`: the glass fronts of the floor 9 wall offices. Sections in straight and rounded-corner
shapes, floor-to-ceiling glass in thin black frames, a glass door per office with a slim black pull. Give each
section's width, height and corner radius in `catalog.json` so the PC can line them up along the wall.

## 73. `kit89_glass8` (cloud Blender worker, after 72)
From `floor8-stairs-view.png` and `floor8-offices.png`: the floor 8 hallway office fronts, one story only. Glass in
thin black frames with warm wood panels below or between the panes, glass doors (single and double), sections that
follow a curve (give the radius of each, and supply straight ones too). Sized for one story, never two.

## 74. `kit89_moss_arch` (cloud Blender worker)
From `floor8-stairs-view.png`: the arch in the white wall filled with a moss and fern wall. The white wall section
with the arched opening, a deep reveal, and the moss panel inside with ferns that stand out from it. Use the arch's
proportions in the picture; give its width and height in `catalog.json`. **The moss is a living fern wall, not a flat moss surface** (Ryan, Dec 12: the first pass's scanned moss read flat):
dense, layered ferns and leafy plants sticking out 10-30 cm from a moss base at different depths, at least three fern and
leaf kinds in a few sizes and greens, no bare flat patch bigger than a hand. Build the clusters in Blender as real leaf
geometry or alpha leaf cards; moss base on slot `moss`, leaves on `fern`. Render it in raking light beside the picture.

## 75. `kit89_stage` (cloud Blender worker)
From `floor8-stairs-view.png`: the low curved wood stage under the moss arch. A shallow curved platform, warm wood
with real board seams, a small shadow gap at the floor, sized to sit under the arch.

## 76. `kit89_planter` (cloud Blender worker)
From `floor8-stairs-view.png`: the round wood planter in front of the stage, with its tree bed: a round wood-slatted
or bent-wood tub, soil, and a ground-cover bed. Leave the tree out; the PC sets a library tree in it. Give the
opening's diameter in `catalog.json`.

## 77. `kit89_reception` (cloud Blender worker)
From `floor8-elevator-entry.png`: the curved reception counter with a fluted wood front and a dark top, the white
wall panel with the half-round moss backdrop set into it, and the Wurkit sign on the moss. The sign uses our logo from
`unreal/SourceArt/Branding/wurkit_lockup_dark.png` (traced to real 3D letters in Blender), never the logo in the picture. The backdrop's **moss is a living fern wall, not a flat moss surface** (Ryan, Dec 12: the first pass's scanned moss read flat):
dense, layered ferns and leafy plants sticking out 10-30 cm from a moss base at different depths, at least three fern and
leaf kinds in a few sizes and greens, no bare flat patch bigger than a hand. Build the clusters in Blender as real leaf
geometry or alpha leaf cards; moss base on slot `moss`, leaves on `fern`. Render it in raking light beside the picture.

## 78. `kit89_cove` (cloud Blender worker)
From `floor8-stairs-view.png` and `floor9-open-seating.png`: the wavy cove ceiling sections under and around floor
9's slab edge: soft curving plaster with a recessed slot for a warm LED line (slot `led`). Sections tile end to end
along a curve; give their length and radius in `catalog.json`.

## 79. `f89_build` (PC Claude session only)
**Not a worker job.** Follow `BRIEF.md`: the shell with scanned materials, standard pieces from Fab and Megascans
matched to each picture, the merged custom pieces from 72-78 placed with scanned materials on their slots, then the
lighting pass and dressing, then the shots from each picture's angle.
### Passes on 825-917 and paradise layer 11 (918-958, Dec 14)
918-940 are photoreal passes on done scripts by a different AI family from the author; each pass also brings
the script up to the merge gate rules at the top of this file (assets only under `/Game/Jobs/<job>/`, no tower/office
paths, own prefix only), or the gate sends it back. 941-958 are add-only hangouts for every family: own prefix
and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that finds
nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every earlier
job's pieces and every boat lane. The rideable ones (par_lagoon_zipline, par_lazy_river_loop) must be usable by the user. Every merge gate
and RULES.md rule holds. No final pass.

### Passes on 835-876 and paradise layer 10 (881-917, Dec 13)
881-897 are photoreal passes on done scripts, all written by Muse models, so SubQ Savant or Quinn take
them, never a Muse worker. 898-917 are add-only hangouts for every family, with the same rules as 739-758: own
prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every
earlier job's pieces. The rideable ones (901 alpine slide, 904 pool bars sunken, 905 trampoline parks, 913 waterpark tower) must be usable by the user. Anything in the bay stays
clear of every boat lane. Every RULES.md pass holds. No final pass.

### Passes on 790-834 and paradise layer 9 (838-880, Dec 13)
838-860 are photoreal passes on done scripts, all written by Muse models, so SubQ Savant or Quinn take
them, never a Muse worker. 861-880 are add-only hangouts for every family, with the same rules as 739-758: own
prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every
earlier job's pieces. The rideable ones (861 cascade pools, 863 sea caves kayak, 865 bay view ferris, 868 canyon bridges, 873 climbing towers) must be usable by the user. Anything in the bay stays
clear of every boat lane. Every RULES.md pass holds. No final pass.

### Passes on 752-789 and paradise layer 8 (797-837, Dec 13)
797-817 are photoreal passes on done scripts, all written by Muse models, so SubQ Savant or Quinn take
them, never a Muse worker. 818-837 are add-only hangouts for every family, with the same rules as 739-758: own
prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every
earlier job's pieces. The rideable ones (819 wave rider park, 821 sky trams, 826 resort river rapids, 834 dune buggy park) must be usable by the user. Anything in the bay stays
clear of every boat lane. Every RULES.md pass holds. No final pass.

### Passes on 712-751 and paradise layer 7 (759-796, Dec 13)
759-776 are photoreal passes on done scripts, all written by Muse models, so SubQ Savant or Quinn take
them, never a Muse worker. 777-796 are add-only hangouts for every family, with the same rules as 739-758: own
prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every
earlier job's pieces. The rideable ones (778 lazy canal tubes, 779 bioluminescent bay, 784 rope courses, 790 harbor swim baths, 792 rooftop mini golf) must be usable by the user. Anything in the bay stays
clear of every boat lane. Every RULES.md pass holds. No final pass.

### Passes on 662-711 and paradise layer 6 (717-758, Dec 13)
717-738 are photoreal passes on the done 662-711 scripts, all written by Muse models, so SubQ Savant or Quinn take
them, never a Muse worker. 739-758 are add-only hangouts for every family, with the same rules as 697-716: own
prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every
earlier job's pieces. The rideable ones (742 mermaid lagoons, 743 cliff slides, 752 luge track) must be usable: water
the user can swim in, a slide with a walkable launch, a continuous track. Anything in the bay stays clear of every boat
lane. Every RULES.md pass holds. No final pass.

### Passes on 630-661 and paradise layer 5 (670-716, Dec 13)
670-696 are photoreal passes on the 630-661 scripts, all written by Muse models, so SubQ Savant or Quinn take
them, never a Muse worker. 697-716 are add-only hangouts for every family, with the same rules as 650-669: own
prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every
earlier job's pieces. The rideable ones (702 snorkel reef, 707 lagoon slides) must be usable: water
the user can swim in, a slide with a walkable launch. Anything in the bay stays clear of every boat lane. Every
RULES.md pass holds. No final pass.

### Paradise layer 4 (650-669, Dec 13): add-only
Same rules as 630-649: your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no real brands, no browns on
furniture, never Ryan's tower, clear of every earlier job's pieces. 659 and 660 must be rideable: a continuous track or
slope the user can follow, with a walkable start. 655 adds the lounge inside an existing tower's top floor only (never
a new tower). 653 builds on the river's own banks, never in the boat lane. Every RULES.md pass holds. No final pass.

### Passes on 550-592 and paradise layer 3 (593-649, Dec 13)
593-629 are photoreal passes on the 550-592 scripts. Every one was written by a Muse model (Muse Spark 1.3 or Muse
Ember 1.1, one family), so no Muse worker takes them: they go to SubQ Savant or Quinn. A pass edits only that script,
keeps its prefix, folder and placements, fixes P1s first, then raises the look. Name your model in the claim.
630-649 are new add-only hangouts for every family. Same rules as 550-569 and 573-592: your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing,
invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's
pieces. 637 wave pools must be rideable: a walkable sand slope into the water and a wave house, inside the apartment
podiums next to the amenity decks without moving them. 638 and 649 stay clear of every boat lane. 642 bridges only
towers that stand as a pair already; build the bridge, never a tower. 645 goes on the Strip's open ground only. Every
RULES.md pass holds. No final pass.

### More utopia (573-592, Dec 13): add-only
Ryan (Dec 13): "Apartments can't be normal apartments... absurd amenities like lagunas/wave pools with beaches and water
parks (that the user can actually go on)... And everything beautiful!" Same rules as 550-569: additions only, your own
prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing usable. Invented names, no people, no real brands, no browns on furniture, never Ryan's tower, never
inside another job's footprint, clear of every earlier hangout and paradise job's pieces. 573, 574 and 583 join the
apartment pool decks from the amenity jobs and 553's lazy rivers without moving them; slides must be rideable (a
continuous tube with a walkable launch). 584 builds on the boulevards' pavements only, never the road. 581 goes on
the lagoon side of the bay clear of every boat lane (bay_boats, water taxis 394). 588 goes on sand only. Every RULES.md
pass holds. No final pass.

### PC blocker fixes (570-572, Dec 13)
From the PC's run report. Each one edits one script and hands in a `fix_<name>.py` copy that I move over the original.
Keep the script's prefix, folder, placements and everything else it builds; change only what's named here.
- **570:** for the road bridge and its approach ramps only (`ROAD_X` on Bay Drive), make a second
  `city_clear.Clearance(own_prefix=P, log=log, clear_vegetation=True)`, call `is_clear` for the deck and each ramp, and
  `commit()` once all of them pass, then build (`rollback()` if any fails). That removes only the palm instances inside
  those boxes, one instance at a time, and leaves the rest of `bay_shore_palms` alone. Log how many palms went. Every
  other piece in rw_banks keeps its normal clearance.
- **571:** the same for each tower's tower-plus-forecourt box in `run()` (the `clear.is_clear(... enterable tower and
  forecourt)` call): clear trees, palms and shrubs only, with `commit()` before `claim()` and `build_tower()`. Anything
  that isn't a plant still blocks. Log what was cleared on B-N1 and B-S1.
- **572:** `blocked_except_own` skips own-palm vegetation only when the box centre is within `OWN_SKIP_R` (180 cm) of the
  palm's axis. A leaning palm's crown, or a palm whose parts are one big box, fails that. First log the blocking label
  and box for the first ten palms. Then count a vegetation box as the palm's own when its x/y extents contain the axis
  and it is no wider than 12 m, and let a neighbouring palm's fronds overlap the new crown (crown box only, never the
  trunk sleeve). It must wrap more than 0 palms; say how many in the hand-in.
All three are add-or-fix only, keep every RULES.md pass, and the PC re-runs them later. No final pass.

### Utopia nights out (550-569, Dec 13): add-only
Ryan (Dec 13): "Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!) ... just add that
stuff in everywhere." Same rules as 418-423: additions only, your own prefix and folder, `city_clear.Clearance` before every
piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing usable. Invented names, no people, no real
brands, no browns on furniture, never Ryan's tower, never inside another job's footprint, and keep clear of every earlier
paradise and hangout job's pieces (read their prefixes at run time). 551, 562 and 569 sit on sand only and never cut a
beach from 318-323. 553 joins the apartment pool decks from the amenity jobs and never moves them. 554 stays on the canal
banks and promenades. 555 keeps the boulevard's road and kerbs; pieces go on pavements and the median only. Every
RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family). No final pass.

### Photoreal passes on the paradise, beach and wonder scripts (507-549, Dec 13)
Same rules as 462-483: edit only that script, keep its prefix, folder and placements, raise detail to the photoreal bar,
fix bugs, list what you changed at the top, keep it safe to re-run. Each row names the author's family; the picker
keeps a worker off its own family. Beach passes (541-546) keep every beach's sand edge where it is. Every RULES.md pass
holds. No final pass.

### PC runs for the audits and shot grades (505-506, Dec 13)
The audit scripts (416, 417) and the shot grader (326) are written and merged, but nothing runs them. 505 and 506 are
the PC's runs. Both are read-only on the level. Their reports are what the next cleanup rows come from, so run 505
after the current PC batch and 325 then 506 after it. None of this is a final pass.

### Photoreal passes on the amenity and night-light scripts (484-504, Dec 13)
Same rules as 462-483: edit only that script, keep its prefix, folder and placements, raise detail to the photoreal bar,
fix bugs, list what you changed at the top, keep it safe to re-run. All were written by Muse Spark or Muse Ember, so
any non-Muse worker can take them. Amenity passes keep every pool, slide and ride where it is and still rideable.
Night passes (499-504) tune the lights already placed (colour, brightness, glare, flicker) and add none outside their
district. Every RULES.md pass holds. No final pass.

### Photoreal passes on the hangout scripts (462-483, Dec 13)
Same rules as 434-447: edit only that script, keep its prefix, folder and placements, raise detail to the photoreal bar,
fix bugs, list what you changed at the top, keep it safe to re-run. All were written by Muse Spark or Muse Ember, which
are one family, so any non-Muse worker can take them. Keep every bar, lounge and terrace where it is and keep the
ground and clearance checks. Every RULES.md pass holds. No final pass.

### More photoreal passes on SubQ-built scripts (448-461, Dec 13)
Same rules as 434-447: edit only that script, keep its prefix, folder and placements, raise detail to the photoreal bar,
fix bugs, list what you changed at the top, keep it safe to re-run. All were written by SubQ Savant, so any non-SubQ
worker can take them. Ring 3 district passes (451, 455, 458) keep every building's footprint and door exactly where it
is, because the ring 3 life scripts dress around them. Every RULES.md pass holds. No final pass.

### Photoreal passes on SubQ-built scripts (434-447, Dec 13)
Same rules as 424-433: edit only that script, keep its prefix, folder and placements, raise detail to the photoreal bar,
fix bugs, list what you changed at the top, keep it safe to re-run. All fourteen were written by SubQ Savant, so any
Muse, Claude, GPT, Gemini, DeepSeek or other non-SubQ worker can take them. Every RULES.md pass holds. No final pass.

### Photoreal passes on the paradise landmarks (424-433, Dec 13)
Ten second passes on the biggest paradise pieces, each by a different AI family from the one that wrote the script (the
row names the author model; Muse Spark and Muse Ember count as one family, so a Muse worker skips a Muse-built script). Edit only that script and keep its prefix
and folder. Keep every piece where it is: no new footprints, nothing moved past the spots the script already claims.
Raise the detail to the photoreal bar: bevelled edges, trims and frames, glass that reads as glass, real-looking materials,
softer, warmer light. Fix any bug you find, list what you changed at the top of the script, and keep it safe to re-run.
Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar). No final pass.

### Audits and more hangouts (416-423, Dec 13)
**416-417 are read-only audits.** They make no actors and change nothing in the level: no spawn, no destroy, no move, no
material change, no save. Read the prefix column of every SWARM.md row from 265 to 423 at run time (parse the table,
don't hard-code), so new jobs are covered. 416: for each actor with one of those prefixes, compare its bounds with the
actors of every other prefix (skip landscape, water surfaces, roads and kerbs) and list each overlap deeper than 10 cm:
both labels, both job ids, where, and how deep. Group by job, worst first. 417: for each such actor, trace down from the
centre and four corners and list it when its bottom sits more than 20 cm above the ground or more than 50 cm below it
(skip pools, ponds and anything on water). Both write only their own `.md` file under `unreal/Jobs/` and their own log.
The PC runs them after the hangout scripts; I turn the reports into fix jobs.

**418-423** follow the hangout rules: additions only, your own prefix and folder, `city_clear.Clearance` before every
piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing usable. Invented names, no people, no real
brands, no browns on furniture, never Ryan's tower, never inside another job's footprint. 418 sits on sand only and
never cuts a beach built by 318-323. 419, 420 and 422 read blocks from `outskirts_plan.py` and stay off asphalt. 421
keeps clear of the lookouts (373), cliff bars (383), hot springs (395) and olive terraces (413). 423 goes in the big
parks, clear of the trails (370), the dome (380), the canopy walks (381) and the tea gardens (410). Every RULES.md pass
holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family).

### Island evenings (406-415, Dec 13): add-only
Still Ryan's utopia rule, in new places only. Additions only, your own prefix and folder, `city_clear.Clearance` before
every piece, stand on `clear.ground(x, y)`, and where that finds nothing usable, skip the spot and log it. Invented
names, no people, no real brands, no browns on furniture. Never build on Ryan's tower or inside another job's footprint;
skip and log instead. 406, 407, 408, 411 and 415 stay off the River Walk keep-out (`rw_keepout.py`), shipping lanes, the
port piers and the marina berths, and never cut a beach built by 318-323 or a pier from 392. 409, 410 and 414 read
blocks from `outskirts_plan.py` and stay off asphalt; 410 and 414 go in parks, clear of the trails (370), the dome (380)
and the canopy walks (381). 412 stays on open ground, 30 m or more from any building. 413 keeps clear of the lookouts
(373), the cliff bars (383) and the hot springs (395). Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar,
cross-check by another AI family).

### Water and Vegas touches (396-405, Dec 13): add-only
Still Ryan's utopia rule, in new places only. Additions only, your own prefix and folder, `city_clear.Clearance` before
every piece, stand on `clear.ground(x, y)` (on the water's surface for 397's platforms), and where that finds nothing
usable, skip the spot and log it. Invented names, no people, no real brands, no browns on furniture. Never build on
Ryan's tower or inside another job's footprint; skip and log instead. 396, 397, 398 and 401 stay off the River Walk
keep-out (`rw_keepout.py`), shipping lanes, the port piers and the marina berths, and never cut a beach built by 318-323
or a pier from 392. 399 sits in open ground in front of The Strip's hotels and leaves their doors and drives clear. 402
canopies stand on their own posts and never touch a building. 400, 403 and 405 read blocks from `outskirts_plan.py` and
stay off asphalt; 400's cars stand inside its own lot. 404 courts sit on sand only. 396 keeps clear of the cliff bars
(383) and hot springs (395). Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI
family).

### Play and wonder (386-395, Dec 13): add-only
Still Ryan's utopia rule, in new places only. Additions only, your own prefix and folder, `city_clear.Clearance` before
every piece, stand on `clear.ground(x, y)` (on the water's surface for 394), and where that finds nothing usable, skip
the spot and log it. Invented names, no people, no real brands, no browns on furniture. Never build on Ryan's tower or
inside another job's footprint; skip and log instead. 386, 389, 392 and 394 stay off the River Walk keep-out
(`rw_keepout.py`), shipping lanes, the port piers and the marina berths; 392's pier is a new piece and never cuts a beach
built by 318-323. 391 and 393 find towers and roofs the way `city_rooftops.py` does, never Ryan's tower, never a roof or
wall another job already dressed (skybridges 327, sky pools 369, rooftop cinemas 382); 393's decks meet the wall cleanly,
no gaps and no poking through. 387, 388 and 390 read blocks from `outskirts_plan.py` and stay off asphalt. 395 keeps
clear of the lookouts from 373 and the cliff bars from 383. Every RULES.md pass holds (bug pass, cleanup pass, photoreal
bar, cross-check by another AI family).

### Ring 3 nights and more paradise (376-385, Dec 13): add-only
More of Ryan's utopia rule, in new places only. Additions only, your own prefix and folder, `city_clear.Clearance`
before every piece, stand on `clear.ground(x, y)`, and where that finds nothing or only water, skip the spot and log it.
Invented names, no people, no real brands, no browns on furniture. Never build on Ryan's tower or inside another job's
footprint; skip and log instead. 376-377 run after the PC has built 191-198 and stay inside
`outskirts_plan.DISTRICTS_RING3`; read each district's script first and match its look; 376 adds light only, never
re-lights or re-materials a built piece. 377 and 382 find roofs the way `city_rooftops.py` does, never Ryan's tower and
never a roof another job already dressed. 378 and 383 stay off the River Walk keep-out (`rw_keepout.py`), shipping lanes
and the port; 378's lines keep 8 m clear of every building and tree crown. 379, 382 and 385 read blocks and avenues from
`outskirts_plan.py`; 385 never sits on asphalt. 380 and 381 go in the big parks, clear of the trails from 370 and the
lookouts from 373. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family).

### Paradise hangouts (369-375, Dec 13): add-only
More of Ryan's utopia rule ("Dubai + Vegas + Miami + bougie Chicago + Rodeo Drive + Hawaii paradise ... loaded with places
to hang out"), in new places only. Additions only, your own prefix and folder, `city_clear.Clearance` before every
piece, stand on `clear.ground(x, y)` (on the water's surface for 371-372), invented names, no people, no real brands,
no browns on furniture. Never build on Ryan's tower or inside another job's footprint; skip and log instead. 369 goes on
roofs found the way `city_rooftops.py` finds them, never on Ryan's tower. 371-372 keep clear of shipping lanes, the
port piers and the marina berths; 371's islands are new land pieces in the bay, kept off the River Walk inlet and keep-
out (`rw_keepout.py`). 375 reads the avenues from `outskirts_plan.py`. Every RULES.md pass holds (bug pass, cleanup pass,
photoreal bar, cross-check by another AI family).

### Ring 3 life (349-359, Dec 13): add-only
Layer 2 for ring 3, the same way Ring 2 life (143-150) was done: what stands on and between the buildings 190-198 put up,
loaded with places to hang out (Ryan's utopia rule). Read that district's script first (`r3_lakeside.py` etc.) and
match its look; find its buildings at run time with `city_clear.Clearance` and dress around them, never through them.
Stand everything on `clear.ground(x, y)`, and where that finds nothing or only water, skip the spot and log it (ring 3's
landscape is unchecked). Stay off asphalt except parked and moving cars (357); keep kerbs, crossings and building doors
clear. Stay inside your district's blocks from `outskirts_plan.DISTRICTS_RING3` (357-359 cover all of ring 3). Invented
names only, no real brands, no people, no browns on furniture. 359 `r3_seams` works like 187 `r2_seams`: new pieces
only, matching `ring3_roads_r.py`/`ring2_roads.py`. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar,
cross-check by another AI family).

