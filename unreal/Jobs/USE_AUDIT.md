# USE_AUDIT: look-only things a visitor expects to use

SWARM row 1196 (`use_existing_audit`, Dec 17). This lists what is built in the city but cannot
be used: boardable boats, rideable carousels, swings and slides, playable mini golf, bowling,
arcades, pool tables, cinemas, bikes, karts, lifts that never move and doors that never open.
Bridget turns each line into a `use_` row.

Not repeated here, they already have their own `use_` rows:

- 1191 `use_balloon_field`: hot-air balloons (and any other balloon).
- 1192 `use_existing_wheels`: observation wheels (wonder_wheel 328, par_ferris_wheel 632,
  par_bay_view_ferris 865, par_sunset_ferris_pier 1039, the Ferris ring in par_boardwalk 392).
- 1193 `use_existing_cable`: cable cars, gondolas and ziplines (wonder_cablecar 329,
  par_gondola_sky_line 1060, par_ziplines 378 and 651, par_sky_trams).
- 1194 `use_existing_rides`: everything already tagged WurkRide (boardwalk rides 660, water
  park tower 913, the luge, the alpine slide, lazy rivers, river rapids, climbing towers,
  amenity slides and more).
- 1195 `use_existing_water`: every pool, wave pool, lagoon, lazy river, hot tub and swim beach.

Format: `- <script> (<prefix>): <what it is> - <what it should do>. System: <system>.`
Prefixes are the label prefixes the scripts use. Systems: `rides`, `swim`, `movers`, `golf`,
`voyage` are the five in the Dec 17 contract; `NEW <name>` is a proposed new plugin where none
of the five fits (Bridget may regroup them). Ryan's tower and the office are out of scope.

## Boats and watercraft

- par_water_taxis.py (`pwtx_`): the moored water-taxi boats at five stops - board a taxi, ride it to the next stop, get off. System: voyage.
- par_kayak_launches.py (`pkyx_`): kayaks and paddleboards in the racks - take one out and paddle. System: swim (paddle craft).
- par_sea_caves_kayak.py (`pskyx_`): the kayaks at the launch - paddle the marked sea-cave route and land at the beach bar. System: swim (paddle craft).
- par_outrigger_beach.py (`porx_`): the outrigger canoes on the sand - paddle one. System: swim (paddle craft).
- par_canal_gondolas.py (`pcgx_`): the gondolas at the landing steps - ride the canal. System: voyage.
- par_dhow_cruise_docks.py (`pdcdx_`): the moored dhows - board and take the dinner cruise. System: voyage.
- par_river_cruise_docks.py (`prcdx_`): the moored river boats - board and cruise the River Walk. System: voyage.
- par_glass_bottom_boats.py (`pgbb2x_`): the glass-bottom boats - board and ride out over the reef. System: voyage.
- par_sunset_catamarans.py (`pscmx_`): the moored catamarans - board and sail. System: voyage.
- par_party_barges.py (`pbgx_`): the party barges - board, use the bar and dance floor, ride. System: voyage.
- par_jazz_barges.py (`pjzbx_`): the jazz barges - board, sit, hear the set, ride. System: voyage.
- par_night_market_boats.py (`pnmbx_`): the moored food boats - step aboard and buy. System: voyage.
- par_floating_markets.py (`pfmkx_`): the market boats - walk from one to the next over the footbridges. System: voyage.
- par_boat_bars.py (`pboax_`): the boat bars - board and sit at the deck bar. System: voyage.
- par_marina_yacht_bars.py (`pmybx_`): the club's tenders and visiting boats - board, ride to the dock. System: voyage.
- par_marina_yacht_lounges_v2.py (`pmyl2x_`): the moored superyachts - board the teak decks. System: voyage.
- par_yacht_club.py (`pycx_`): the tenders at the floats - ride out to a yacht. System: voyage.
- par_pirate_ship_bar.py (`ppsb2x_`): the pirate ship - it is boardable by gangplank; make it sail a short loop and come back. System: voyage.
- bay_boats_detail.py (`boatd_`): the ten motor yachts and day cruisers in the bay - board. System: voyage.
- city_marina.py (`marx_`): the 12 moored yachts and 3 superyachts at the berths - board. System: voyage.
- out_ship.py (`shipx_`): the container ship in the bay - a harbour tour aboard. System: voyage.
- port_entry.py (`portx_`): the two passenger ferries and their piers - ride between the mainland pier and the port island. System: voyage.
- rw_life.py (`rwx_`): the river tour barges - board and ride the river. System: voyage.
- r3_lakeside_life.py (`lakl_`): the paddle boats at the dock - rent and pedal the lake. System: voyage.
- bayx_east_life.py (`bxel_`): the small lit canal boats - board and ride the canal. System: voyage.
- bayx_north_life.py (`bxnl_`): the yachts at the harbour berths - board. System: voyage.
- par_island_clubs.py (`pisx_`): the boats at the island piers - ferry out to an island. System: voyage.
- par_cabana_islands.py (`pcix_`): the boat dock at the floating cabana islands - ferry. System: voyage.
- par_tiki_huts_islands.py (`ptkhx_`): the boat dock at the tiki islets - ferry. System: voyage.
- par_floating_cinema.py (`pfcx_`): the floating cinema pods - board. System: voyage + shows.
- par_floating_cinema_barges.py (`pfcbx_`): the cinema barges - board. System: voyage + shows.
- par_sauna_docks.py (`psdx_`): the floating saunas - enter the sauna and use the plunge ladder. System: swim (plunge).

## Carousels, swings and slides

- par_carousels.py (`pcarx_`): the pier carousel ("THE GILDED GALLOPER") - ride it, horses go up and down, platform turns. System: rides (wheel).
- par_carousels.py (`pcarx_`): the plaza carousel ("STARLIGHT GALLOPER") - ride it. System: rides (wheel).
- par_boardwalk.py (`pbwx_`): the "AZURE GALLOPER" carousel - ride it. System: rides (wheel).
- par_boardwalk_arcades.py (`pbwax_`): the "SEABREEZE GALLOPER" carousel - ride it. System: rides (wheel).
- par_skydeck_swings.py (`pssdx_`): the skydeck swings on the supertall - sit and swing out over the edge. System: rides.
- par_sunset_swings.py (`pssx_`): the Bali-style giant swings - sit and swing. System: rides.
- par_swim_platforms.py (`pspfx_`): the slide into the water and the diving board - slide down, dive in. System: rides (slide) + swim.
- par_pier_arcades.py (`ppacx_`): the "PELICAN DROP" drop tower - ride it. System: rides (tower).
- par_snow_dome.py (`psnox_`): the indoor ski slope - ski down. System: rides (track).
- par_snow_dome.py (`psnox_`): the chairlift - ride up to the summit. System: rides (cable).

## Playgrounds

- r2_pockets.py (`r2pk_`): the playground swings and slide - swing and slide. System: NEW play.
- r3_pockets.py (`r3pk_`): the playground swings and slide - swing and slide. System: NEW play.
- out_parks_r.py (`oprk_`): the playground swings, slide tower and climbing dome - play. System: NEW play.
- hoods_infill.py (`hdix_`): the playground swings, slide tower and climbing dome - play. System: NEW play.
- northwest_life.py (`nwl_`): the playground swings, slide and monkey bars - play. System: NEW play.
- out_north.py / park_out_north.py (`onorx_`): the playground swings, slide tower and climbing dome - play. System: NEW play.
- out_south.py / park_out_south.py (`osoux_`): the playground swings, slide tower and climbing dome - play. System: NEW play.
- out_west.py / park_out_west.py (`owesx_`): the playground swings, slide tower and climbing dome - play. System: NEW play.
- out_southwest.py / park_out_southwest.py (`oswx_`): the playground swings, slide tower and climbing dome - play. System: NEW play.
- out_northwest.py / park_out_northwest.py (`onwx_`): the playground swings, slide tower and climbing dome - play. System: NEW play.
- par_bubble_tea_plazas.py (`pbtpx_`): the two double swing sets - sit and swing. System: NEW play.
- par_waffle_crepe_street.py (`pwcsx_`): the hanging swing bench - sit and swing. System: NEW play.

## Mini golf and golf

- par_mini_golf.py (`pmgx_`): the two or three tropical courses - play with a putter, ball into the hole. System: golf.
- par_glow_golf.py (`pgldx_`): the black-lit mini golf holes - play putt-putt. System: golf.
- par_rooftop_mini_golf.py (`prmgx_`): the nine-hole rooftop course - play. System: golf.
- par_rooftop_mini_golf_east.py (`prmex_`): the east rooftop courses - play. System: golf.
- par_driving_range.py (`pdrx_`): the hitting bays - take a club and hit balls at the targets. System: golf.
- par_links_lounges.py (`plnkx_`): the putting green - putt. System: golf.
- par_rooftop_golf_simulators.py (`prgsx2_`): the simulator bays - play a round on the screen. System: golf.

## Bowling, arcades, pool and games

- par_bowling_lanes.py (`pbwlx_`): the eight lanes - roll a ball, pins fall, scoreboard. System: NEW games.
- par_bowling_lanes.py (`pbwlx_`): the pool table, two arcade cabinets and dartboard - play. System: NEW games.
- par_bowling_lounges.py (`pblx2_`): the lanes - bowl. System: NEW games.
- par_bowling_lounges.py (`pblx2_`): the pool table and arcade cabinets - play. System: NEW games.
- par_poolside_bowling.py (`ppbwx_`): the lanes - bowl. System: NEW games.
- par_poolside_bowling.py (`ppbwx_`): the two pool tables, arcade cabinets and dartboard - play. System: NEW games.
- par_rooftop_bowling_lounges.py (`prblx_`): the open-air lanes - bowl. System: NEW games.
- par_arcade_lounges_retro.py (`parlx_`): the cabinet rows - play each cabinet. System: NEW games.
- par_boardwalk_arcades.py (`pbwax_`): the twelve cabinets in two pavilions - play. System: NEW games.
- par_pier_arcades.py (`ppacx_`): the arcade hall cabinets and game stalls - play. System: NEW games.
- par_boardwalk.py (`pbwx_`): the prize-game stalls - play the games. System: NEW games.
- par_boardwalk_rides.py (`pbrdx_`): the six prize-game stalls - play the skill games. System: NEW games.
- par_vr_arcades.py (`pvax_`): the VR pods - enter a pod and play. System: NEW games.
- par_esports_lounges.py (`pelx_`): the gaming stations - sit and play. System: NEW games.
- par_glow_golf.py (`pgldx_`): the three arcade cabinets - play. System: NEW games.
- par_country_saloons_v2.py (`pcs2x_`): the billiard table - rack and play. System: NEW games.
- par_board_game_cafes.py (`pbgcx_`): the game shelves - take a game to a table and play. System: NEW games.
- par_shuffleboard_bars_v2.py (`psb2x_`): the shuffleboard tables - slide a puck. System: NEW games.
- par_chess_plazas.py (`pchx_`): the stone chess tables and giant chess set - play. System: NEW games.
- par_lawn_games.py (`pbcx_`): the bocce courts, croquet lawn and giant chess - play. System: NEW games.
- par_escape_room_halls.py (`perhx_`): the escape rooms - enter and play a room. System: NEW games.
- par_axe_throwing_bars_v2.py (`patb2x_`): the axe lanes - throw. System: NEW games.
- par_karaoke_lounges.py (`pkrx_`): the karaoke booths and stage - sing. System: NEW games.

## Cinemas, theaters and stages

- r3_cinema.py (`cinx_`): the grand picture palaces and the rooftop cinema - walk in, sit, the film plays. System: NEW shows.
- hang_cinema.py (`hcnx_`): the screening lawn - sit on a lounger and watch. System: NEW shows.
- amen_cinema.py (`amcix_`): the rooftop pool screen - watch from the water or a lounger. System: NEW shows.
- strip_theater.py (`thtx_`): the Greek theater - a performance plays on stage. System: NEW shows.
- par_beach_cinema.py (`pbcix_`): the beach screen - sit on a daybed and watch. System: NEW shows.
- par_moonlit_cinemas.py (`pmnsx_`): the moonlit drive-in screens - pull up and watch. System: NEW shows.
- par_rooftop_cinemas.py (`prcx_`): the rooftop screens - watch. System: NEW shows.
- par_rooftop_cinema_lawns_v2.py (`prcl2x_`): the rooftop lawn screen - watch. System: NEW shows.
- par_rooftop_cinema_pools.py (`prcpx_`): the pool screen - watch from a floating lounger. System: NEW shows.
- par_drive_in.py (`pdix_`): the drive-in screen and parked classics - drive in, park, watch. System: NEW shows.
- par_floating_cinema.py (`pfcx_`): the screen barge - watch from a floating pod. System: NEW shows.
- par_floating_cinema_barges.py (`pfcbx_`): the screen barges - watch from the deck. System: NEW shows.
- par_sphere_concert_dome.py (`pscdx_`): the sphere hall - enter and a show plays. System: NEW shows.
- par_bandshells.py (`pbsx_`): the bandshell stages - live music plays. System: NEW shows.
- par_magic_show_theaters.py (`pmstx_`): the magic theaters - a show plays. System: NEW shows.
- par_open_air_theaters.py (`poatx_`): the open-air stages - a show plays. System: NEW shows.
- par_comedy_clubs.py (`pcmx_`): the comedy stage - a set plays. System: NEW shows.
- par_jazz_clubs.py (`pjzx_`): the jazz stage and grand piano - a set plays. System: NEW shows.

## Skating, sports and play

- par_ice_rink.py (`pirx_`): the ice rink - skate on it. System: NEW play.
- par_roller_rinks_neon.py (`prrnx_`): the roller rink - skate. System: NEW play.
- par_neon_rooftop_skate.py (`pnrsx_`): the rooftop rink - skate. System: NEW play.
- par_skate_bowls.py (`pskbx_`): the bowls and rails - skate or ride BMX. System: NEW play.
- par_pickleball.py (`pplx_`): the courts - play a rally. System: NEW play.
- par_padel_clubs.py (`ppc2x_`): the glass padel courts - play. System: NEW play.
- par_tennis_clubs.py (`ptcx_`): the hard and clay courts - play. System: NEW play.
- par_rooftop_tennis.py (`prtnx_`): the rooftop tennis and padel courts - play. System: NEW play.
- par_rooftop_basketball.py (`prb2x_`): the rooftop courts - shoot hoops. System: NEW play.
- par_beach_volleyball.py (`pbvx_`): the volleyball nets - play. System: NEW play.
- par_trampoline_parks.py (`ptrpx_`): the trampoline fields and foam pit - jump. System: NEW play.
- par_climbing_parks.py (`pclx_`): the climbing walls and boulders - climb. System: NEW play.
- par_rope_courses.py (`prpcx_`): the rope course - walk it. System: NEW play.
- par_muscle_beach.py (`pmbx_`): the rings, pull-up rigs and lifting platform - exercise. System: NEW play.
- par_splash_pads.py (`pspdx_`): the ground jets and water arches - run through. System: swim.

## Bikes and karts

- par_bike_parks.py (`pbkpx_`): the pump track - ride a bike round it. System: NEW drive.
- par_bike_trails.py (`pbtx_`): the bike trails - ride. System: NEW drive.
- par_go_karts.py (`pgkx_`): the go-kart track and karts - drive a lap. System: NEW drive.
- par_dune_buggy_park.py (`pdbpx_`): the dune buggy loop - drive. System: NEW drive.

## Lifts, trams and doors

- city_enterable.py (`entx_`): the four lifts in each walk-in tower - call, ride between floors, doors open; the stair and roof doors open. System: movers.
- building_kit.py (`core_`): the lift core in every walk-in tower - call, ride, doors open. System: movers.
- building_types.py (the caller's prefix): the lift core and apartment doors in the walk-in buildings - ride, open. System: movers.
- city_bldg_types.py (`bldk_`): the lift core in the real walk-in buildings - ride, doors open. System: movers.
- obs_deck.py (`obsx_`): the express lift to the sky lounge - ride up and down. System: movers.
- par_observation_decks.py (`pobx_`): the tower-top deck has no way up - add a lift from the street. System: movers.
- par_glass_sky_decks.py (`pgsdx_`): the glass sky deck has no way up - add a lift. System: movers.
- par_sky_observatories.py (`psobx_`): the sky observatory has no way up - add a lift. System: movers.
- par_glass_elevator_lookouts.py (`pgelx_`): the three outdoor glass lifts - ride up to the lookout bar. System: movers.
- city_parking.py / park_city_parking.py (`pkgx_`): the garage lifts - call and ride between decks. System: movers.
- parking_downtown.py (`pkdx_`): the garage lifts - call and ride. System: movers.
- tram_line.py (`tramx_`): the four trains - run the loop, stop at the eight stations, board and ride. System: NEW transit.
- par_monorail_station_lounges_v2.py (`pmsl2x_`): the monorail stations - a monorail arrives and boards. System: NEW transit.
- city_shops.py (`cafx_`): every shop and cafe door - open on approach. System: movers.
- street_storefronts.py (`shopx_`): the Paseo storefront doors - open. System: movers.
- rw_lounges.py (`rwl_`): the River Walk lounge, pub and shop doors - open. System: movers.
- par_speakeasies.py (`pspkx_`): the street and bookshelf doors - open. System: movers.
- wonder_speakeasies.py (`wspx_`): the hidden doors - open. System: movers.
- conf_center.py (`confx_`): the entrance sliding doors and the hall doors - slide or swing open. System: movers.
- port_entry.py (`portx_`): the entry doors - open. System: movers.
- marina_infill.py (`mrix_`): the yacht club and chandlery doors - open. System: movers.
- hang_marina.py (`hmrx_`): the marina lounge doors - open. System: movers.
- par_treetop_apartments.py (`ptax_`): the apartment doors - open. System: movers.
- par_ice_bars.py (`picbx_`): the ice-bar door - open. System: movers.
- par_irish_pubs_harbor_v2.py (`piph2x_`): the pub doors - open. System: movers.
- par_sky_lounges.py (`pobsx_`): the lounge doors - open. System: movers.
- every other `par_*` venue script with a door (own prefix): the door - open on approach. System: movers.
