# City cleanup notes

Date: 2026-12-13.
These notes come from a look-only camera walk of the city in the live editor (44 shots, nothing was changed).
The list has 54 cleanup jobs, grouped by area.

**Note on the land:** job 21 (grading, PR #376) was being done during this walk. Ring 1 and ring 2 are now
flattened, so the "giant flat triangles", "streets run into raw hillsides", "F-N4 on a sharp ridge" and the
half-buried pieces in ring 1/ring 2 may already be gone or will go when those jobs re-run on the new ground.
Check each against the editor before you ticket it.

The shots stay on the PC (not committed). Positions are x, y in cm. No local copy of the reference pictures was found, so nothing here was compared with them. Shot `36_east_pad_canal.jpg` shows a grass hill over the east pad that the next three shots of the same spot do not show, so it is not used below.

---

## Downtown (business core)

### Downtown: South edge street is covered in grass
- **Where:** south edge street, y -37500..-34500, from x -19330 going west. Shot `34_dt_south_edge_street.jpg`.
- **What's wrong:** Grass fills the road between the kerbs. Cars and a bus sit on the grass.
- **Done looks like:** Asphalt with lane lines shows between the kerbs for the whole street. No grass inside the kerbs.

### Downtown: Streets round D-S2 and D-S3 are under grass
- **Where:** avenue x -43330..-40330 south of y -10500, and the cross streets at y -13500..-10500 and y -25500..-22500 west of x -40330. Shots `02_dt_west_top.jpg`, `15_dt_colD_south_border.jpg`.
- **What's wrong:** The road surface is gone under grass. Lamps, street trees, bus shelters and cars stand in a field, and the D-S3 building sits straight on grass.
- **Done looks like:** Every one of these streets shows asphalt, kerbs and pavements, and D-S3 stands on a paved block.

### Downtown: Streets round D-N1 and D-N2 are under dirt
- **Where:** avenue x -43330..-40330 north of y 1500, and the north edge road west of x -40330. Shots `02_dt_west_top.jpg`, `16_dt_DN2_panels.jpg`, `44_dt_colD_north.jpg`.
- **What's wrong:** Brown dirt covers the roads. Cars, a bus, vans, lamps and a sign gantry sit on bare dirt.
- **Done looks like:** The roads are visible again with kerbs and pavements, and no vehicle or lamp stands on dirt.

### Downtown: About 30 plain grey boxes on D-N2
- **Where:** D-N2 and just west of it, x -54000..-44000, y 15000..25000. Shots `16_dt_DN2_panels.jpg`, `44_dt_colD_north.jpg`.
- **What's wrong:** Plain blue-grey boxes are scattered on the dirt. They stand in for something that was never built.
- **Done looks like:** No plain boxes remain. Each is replaced by a real building or removed.

### Downtown: The Axis boulevard stops at a dirt hill
- **Where:** Axis, y -1500..1500, west of x -43330. Shots `13_dt_axis_street.jpg`, `33_dt_axis_west_end.jpg`, `44_dt_colD_north.jpg`.
- **What's wrong:** The asphalt ends just past the junction. Cars sit on dirt and grass, and a raw hill blocks the view down the boulevard.
- **Done looks like:** The boulevard runs to the west edge road (x -55330) or ends in a built feature, with no cars off the road.

### Downtown: Streets run straight into raw hillsides
- **Where:** avenue x -19330..-16330 at its north end (y 25500), and the north edge road at its west end (about x -43000). Shots `14_dt_avenueA_north.jpg`, `32_dt_north_edge_street.jpg`.
- **What's wrong:** Both streets end at a bare hill with no turn, junction or wall. Buildings sit on the slope above.
- **Done looks like:** Each street either carries on as a road or ends in a finished junction or turning place.

### Downtown: Debug text labels show in the scene
- **Where:** all over downtown and the harbor, for example the sign gantry at about x -17800, y -22000, the Paseo shopfronts and the north pad shops. Shots `14_dt_avenueA_north.jpg`, `15_dt_colD_south_border.jpg`, `17_paseo_street.jpg`, `34_dt_south_edge_street.jpg`, `35_north_pad_street.jpg`.
- **What's wrong:** White-on-black text such as "XWXX_TEXT_016_SOUTH_GATE_ROAD @(-169,-227,-31)" floats over signs, shops, lights and roofs.
- **Done looks like:** No label text shows in any capture of the city.

### Downtown: Cars are boxy and toy-like
- **Where:** every street. Clearest on the Axis at x -8000..-20000 and the Paseo. A plain black box truck is at about x -22500, y -12500. Shots `13_dt_axis_street.jpg`, `17_paseo_street.jpg`, `41_dt_cross_street_cars.jpg`.
- **What's wrong:** The cars are low-poly with flat paint and block shapes. One truck is a plain black box with two red lights.
- **Done looks like:** Vehicles have rounded bodies, glass, wheels and real paint. No box-shaped vehicle is left.

### Downtown: Ball bushes and pill-shaped hedges
- **Where:** planters on avenue x -19330..-16330 near y -22000, the roof edge of C-S2, and the Paseo median (x -4430..-4230). Shots `14_dt_avenueA_north.jpg`, `15_dt_colD_south_border.jpg`, `17_paseo_street.jpg`.
- **What's wrong:** The bushes are smooth green balls and pills in one flat colour. They look like toys.
- **Done looks like:** The planting has leaves and uneven shapes, and no smooth one-colour ball is left.

### Downtown: Dark posts stand in the traffic lanes
- **Where:** avenue x -19330..-16330, about y -18000..-14000. Shot `14_dt_avenueA_north.jpg`.
- **What's wrong:** Two dark slab-like posts stand inside the lanes, next to moving cars.
- **Done looks like:** Nothing solid stands in a traffic lane. The posts sit on the pavement or the median.

### Downtown: Big bare plazas round the towers
- **Where:** B-S2, B-S3 and the plaza on A-N3. Shots `01_dt_east_top.jpg`, `14_dt_avenueA_north.jpg`, `34_dt_south_edge_street.jpg`, `32_dt_north_edge_street.jpg`.
- **What's wrong:** Most of each block is one flat grey paved sheet with nothing on it.
- **Done looks like:** Each plaza has paving patterns, planting, seating and lights, so no large blank area is left.

### Downtown: Flat glowing windows
- **Where:** the tower on A-N3 (about x -13000, y 27000) and the building on D-S3. Shots `24_uptown_drone.jpg`, `15_dt_colD_south_border.jpg`.
- **What's wrong:** Each lit window on A-N3 shows the same flat picture of a desk. The D-S3 windows are plain white glowing squares.
- **Done looks like:** Windows show glass with reflections and varied rooms behind, and no two neighbours look the same.

### Downtown: Road surface is pale and blotchy
- **Where:** the Axis at x -8000..-20000 and the junction at x -17800, y -36000. Shots `13_dt_axis_street.jpg`, `34_dt_south_edge_street.jpg`.
- **What's wrong:** The asphalt looks almost white, with pale cloud-shaped patches in the junctions.
- **Done looks like:** The asphalt is dark grey with fine wear, and no pale blotches show.

### Downtown: Bricks are far too big on a corner wall
- **Where:** the wall at the south-east corner of A-N1, about x -8000, y 1600. Shot `13_dt_axis_street.jpg`.
- **What's wrong:** The brick pattern is stretched, so each brick looks several times too large.
- **Done looks like:** Bricks on that wall are normal brick size next to a car or a door.

---

## Harbor and bay

### Bay: Houses and their road float over the water
- **Where:** north-east bay, x 30000..36000, y 34000..40000. Shots `05_east_pad_top.jpg`, `21_bay_island_house.jpg`.
- **What's wrong:** A group of houses, their lawns and a cul-de-sac road hang over open water with nothing under them.
- **Done looks like:** Every house and road stands on land or on a built pier, and none hangs over the water.

### Bay: Plain grey boxes beside the houses
- **Where:** the same houses at x 30000..36000, y 34000..40000, and the houses at x 38500..50500, y -23000..-13000. Shots `21_bay_island_house.jpg`, `05_east_pad_top.jpg`.
- **What's wrong:** A plain grey box stands next to most houses, in place of a garage or shed.
- **Done looks like:** Each box is a real garage or shed with a door and a roof, or it is removed.

### Bay: Houses east of the neon pad sit on bare dirt
- **Where:** x 38500..50500, y -23000..-13000. Shot `05_east_pad_top.jpg`.
- **What's wrong:** The houses stand on raw dirt. Their short roads end in small circles that connect to nothing.
- **Done looks like:** The houses have gardens round them, and their road joins a street.

### North pad: Raw dirt shore next to the pad
- **Where:** north and west of the north pad, y above 40000, x -6500..10000. Shots `03_harbor_north_top.jpg`, `19_north_pad_shore.jpg`, `20_east_pad_from_bay.jpg`.
- **What's wrong:** A bare dirt slope drops straight into the water beside the pad. There is no seawall, beach or rocks.
- **Done looks like:** The shore has a seawall, rocks or a beach, and no bare dirt touches the water.

### North pad: Shops are empty with white boxes inside
- **Where:** the shopfronts on the north pad at about x 2700, y 26000..30000. Shot `35_north_pad_street.jpg`.
- **What's wrong:** Three of the shops are dark and empty apart from plain white boxes. The shop signs are too small to read.
- **Done looks like:** Every shop has lit fittings and stock inside, and a sign you can read from the street.

### East pad: A bare dirt hill stands right behind the pad
- **Where:** east side of the neon pad, x above 40800, y -10600..12900. Shots `05_east_pad_top.jpg`, `39_east_pad_south_side.jpg`, `40_east_pad_canal_retake.jpg`.
- **What's wrong:** The canal and the streets end at a wall of brown dirt. The hill has no plants, rocks or retaining wall.
- **Done looks like:** The pad has a finished back edge, and the hill behind it has planting and rock.

### East pad: Towers are flat white with black window squares
- **Where:** all towers and low blocks on the neon pad, x 23200..40800, y -10600..12900. Shots `21_bay_island_house.jpg`, `39_east_pad_south_side.jpg`.
- **What's wrong:** The walls are plain white with black rectangles for windows, like a checkerboard. The low blocks are plain white boxes.
- **Done looks like:** The towers have glass, frames, balconies and material detail, and no flat white wall with black squares is left.

### East pad: Street ends at nothing on the south-west corner
- **Where:** about x 23500..26000, y -10500. Shot `39_east_pad_south_side.jpg`.
- **What's wrong:** The pad street stops at the pad's edge with a zebra crossing and then plain paving. It joins no other road.
- **Done looks like:** The street joins a road off the pad, or ends in a finished turning place.

### Bayfront: Bay Drive has no road surface
- **Where:** y about -11000, x 7800..21500. Shots `04_harbor_south_top.jpg`, `22_riverwalk_slab_north.jpg`.
- **What's wrong:** A line of cars sits on open plaza paving. There is no asphalt, kerb or lane marking under them.
- **Done looks like:** Bay Drive has asphalt, kerbs and lane lines, or the cars are gone.

### River Walk: Outer paving edge is jagged and grass cuts across the ring
- **Where:** south and east edge of the paving, x 10000..20000, y -40000..-24000. Shots `04_harbor_south_top.jpg`, `23_riverwalk_east_edge.jpg`.
- **What's wrong:** The paving ends in a sawtooth edge with no kerb. Grass covers part of the ring walkway on the south-east side.
- **Done looks like:** The paving has a clean edge with a kerb, and the whole ring walkway is clear of grass.

### River Walk: Blank white paving east of the ring
- **Where:** x 20000..30000, y -28000..-10600. Shots `04_harbor_south_top.jpg`, `05_east_pad_top.jpg`.
- **What's wrong:** A large flat sheet of plain paving has nothing on it, and it ends in a ragged edge against the grass.
- **Done looks like:** The area has buildings, planting or a road, and no large blank sheet is left.

### Bayfront park: Trees are bunched into one mass
- **Where:** the lawns south of the tower, x -3200..5500, y -12200..-3800. Shot `37_bayfront_quay.jpg`.
- **What's wrong:** Many trees stand so close that their crowns pass through each other.
- **Done looks like:** Trees are spaced so each crown stands clear of the next.

### Harbor: Palms are low-poly with plain white trunks
- **Where:** the marina walk at about x 3000, y 4500, the bayfront park, and the River Walk at about x 5500, y -9500. Shots `18_marina_quay.jpg`, `22_riverwalk_slab_north.jpg`, `37_bayfront_quay.jpg`.
- **What's wrong:** The fronds are thin sticks and the trunks are smooth and white with a green band.
- **Done looks like:** Palms have full fronds and rough bark, and hold up in a close shot.

### Bay: Water has dark streaks
- **Where:** the bay off the marina, about x 5000..20000, y 5000..30000. Shot `18_marina_quay.jpg`.
- **What's wrong:** The water surface shows dark streaky patches in a repeating pattern.
- **Done looks like:** The water has smooth waves and reflections with no repeating streaks.

---

## Ring 1 districts

### Uptown: No streets, blocks stand in bare dirt
- **Where:** all of Uptown, x -55330..-7330, y 25500..61500. Shots `06_uptown_top.jpg`, `12_north_ring2_top.jpg`, `24_uptown_drone.jpg`.
- **What's wrong:** No road shows between the blocks. Lines of street trees and bollards run across bare dirt where streets should be.
- **Done looks like:** Every block is joined by a street with asphalt, kerbs and pavements.

### Uptown: Block paving is broken and half buried
- **Where:** B-N5 and C-N5, about x -40000..-19000, y 49500..58500. Shots `06_uptown_top.jpg`, `43_uptown_blocks_close.jpg`.
- **What's wrong:** Paving slabs lie loose and tilted in the dirt. The buildings are buried on their uphill side.
- **Done looks like:** Each block has flat, whole paving, and every building's ground floor is clear of the dirt.

### Uptown: Block centres are empty
- **Where:** B-N5 and C-N5. Shot `06_uptown_top.jpg`.
- **What's wrong:** Each block has one building on one side. The rest is bare dirt inside a ring of trees.
- **Done looks like:** Each block is filled with buildings or a finished park.

### Uptown: Houses on bare dirt with grey boxes and stub roads
- **Where:** x -45000..-33000, y 27000..41000. Shots `06_uptown_top.jpg`, `24_uptown_drone.jpg`.
- **What's wrong:** Small houses sit on raw dirt with a plain grey box beside each. Their short roads end in circles and join no street.
- **Done looks like:** The houses have gardens and real garages, and their roads join the Uptown streets.

### The Strip: The district is missing
- **Where:** x -55330..-7330, y -70500..-37500. Shots `07_strip_top.jpg`, `11_south_ring2_top.jpg`, `25_strip_drone.jpg`.
- **What's wrong:** Only two towers stand at the north edge. The rest is bare hills, with no boulevard at y -49500..-46500.
- **Done looks like:** The Strip boulevard is built and lined with buildings along its full length.

### The Strip: Cars and buses are parked on grass
- **Where:** x -20000..-17000, y -44000..-37500. Shot `25_strip_drone.jpg`.
- **What's wrong:** Cars, buses and a truck sit on grass where the avenue should be. A zebra crossing ends at the grass.
- **Done looks like:** The avenue has asphalt under the vehicles, or the vehicles are gone.

### The Strip: Palms look solid black
- **Where:** in front of the tower at about x -22000..-19000, y -38500. Shot `34_dt_south_edge_street.jpg`.
- **What's wrong:** A row of palms shows as flat black fan shapes with no green.
- **Done looks like:** The palms show green fronds and a lit trunk in daylight.

### Arts District: Nearly empty, and F-N1 is half buried
- **Where:** x -91330..-55330, y -37500..25500. F-N1 is at x -76330..-67330, y 1500..10500. Shots `08_arts_top.jpg`, `26_arts_FN1_drone.jpg`.
- **What's wrong:** Only three lots are built and none has a street. On F-N1 the dirt covers half the paving and one side of the building.
- **Done looks like:** The district has streets and filled blocks, and F-N1 sits on a level paved block clear of the dirt.

### Arts District: Straight seam between brown and green ground
- **Where:** a line at about y -4000..0, from x -43000 going west. Shots `08_arts_top.jpg`, `33_dt_axis_west_end.jpg`.
- **What's wrong:** Brown dirt and green grass meet in a ruler-straight line with no blend.
- **Done looks like:** The two ground types blend over a wide uneven band, and no straight line shows from above.

### Northwest: Nearly empty, and F-N4 sits on a sharp ridge
- **Where:** x -91330..-55330, y 25500..61500. F-N4 is at x -76330..-67330, y 37500..46500. Shots `09_nw_ring2_top.jpg`, `42_nw_FN4_drone.jpg`.
- **What's wrong:** One building stands alone on a ridge with its paving buried. There are no streets and no other blocks.
- **Done looks like:** The district has streets and filled blocks, and F-N4 stands on a level paved block.

### Northwest: A stray line of trees and posts in open dirt
- **Where:** about x -87500..-80000, y 40000. Shot `09_nw_ring2_top.jpg`.
- **What's wrong:** A row of trees and white posts stands alone, far from any street or building.
- **Done looks like:** The row lines a real street, or it is removed.

### Southwest neighborhoods: Four blocks with patchy paving and no streets
- **Where:** E-S5, E-S6, F-S5 and F-S6, x -76330..-55330, y -70500..-49500. Shots `10_sw_ring2_top.jpg`, `27_sw_ES5_drone.jpg`.
- **What's wrong:** Grass shows through the paving in patches and no street joins the blocks. The other blocks in the district are empty.
- **Done looks like:** The paving is whole, streets join the blocks, and the empty blocks are built.

---

## Ring 2 districts

### Old Town: Nothing is built
- **Where:** x -55330..-7330, y -94500..-73500. Shot `11_south_ring2_top.jpg`.
- **What's wrong:** The whole district is bare hills.
- **Done looks like:** Old Town's blocks are built, on graded land.

### Wellness: Nothing is built
- **Where:** x -55330..-7330, y 61500..82500. Shot `12_north_ring2_top.jpg`.
- **What's wrong:** The whole district is bare dirt with a few boulders.
- **Done looks like:** The Wellness blocks are built, on graded land.

### Hillside: Nothing is built
- **Where:** x -112330..-55330, y 61500..82500. Shot `09_nw_ring2_top.jpg`.
- **What's wrong:** The whole district is bare dirt.
- **Done looks like:** The Hillside blocks are built, on graded land.

### Sports Quarter: Seven plain box buildings
- **Where:** F-S8 and G-S8, x -88330..-67330, y -94500..-85500. Shots `10_sw_ring2_top.jpg`, `29_sports_drone.jpg`.
- **What's wrong:** The buildings are small cubes with a few windows, and nothing looks like a sports venue. The paving round them is broken by the ground.
- **Done looks like:** The lots hold real sports buildings, such as a stadium or courts, on whole paving.

### Garden District: Paths are broken and pieces lie on a steep slope
- **Where:** H-S1 and H-S2, x -100330..-91330, y -22500..-1500. Shots `28_gardens_drone.jpg`, `30_west_land_seam.jpg`.
- **What's wrong:** Grass covers parts of the garden paths. On H-S1 the hedges, benches and trees sit on a steep bare slope with no paving.
- **Done looks like:** The gardens sit on level ground with whole paths, and no bench or hedge is on a bare slope.

### Garden District: Plain white box building
- **Where:** H-S4, x -100330..-91330, y -46500..-37500. Shots `10_sw_ring2_top.jpg`, `28_gardens_drone.jpg`.
- **What's wrong:** The building is a plain white box with no visible windows or detail.
- **Done looks like:** The building has windows, doors and material detail.

### Tech Park: Two lots with small pavilions
- **Where:** I-N5 and I-N4, x -112330..-103330, y 37500..58500. Shots `09_nw_ring2_top.jpg`, `31_techpark_drone.jpg`.
- **What's wrong:** Only two lots are built, with a lawn and small pavilions. Nothing looks like a tech campus, and the paving is in pieces.
- **Done looks like:** The lots hold office or lab buildings on whole paving, and the other Tech Park blocks are built.

---

## Outskirts and hills

### Outskirts: The land ends in a blue void
- **Where:** the west edge at about x -104000 (south of y -3000) and the south edge at about y -106000. Shots `10_sw_ring2_top.jpg`, `11_south_ring2_top.jpg`, `28_gardens_drone.jpg`, `29_sports_drone.jpg`.
- **What's wrong:** The ground stops at a hard edge with flat blue beyond it. Column I of the Garden District (x -112330..-103330) has no land under it.
- **Done looks like:** Land or sea reaches the horizon in every direction, and every planned block has ground under it.

### Outskirts: Gap between the two pieces of land
- **Where:** about x -100000, y -3000, going west. Shots `28_gardens_drone.jpg`, `30_west_land_seam.jpg`.
- **What's wrong:** The brown northern land and the yellow southern land do not meet. A wedge of blue void shows between them.
- **Done looks like:** The two pieces join with no gap, seen from any angle.

### Hills: Ground is made of giant flat triangles
- **Where:** the brown hills north and west of downtown, for example x -110000..-90000, y 30000..50000, and x -75000..-60000, y 35000..50000. Shots `09_nw_ring2_top.jpg`, `12_north_ring2_top.jpg`, `26_arts_FN1_drone.jpg`, `31_techpark_drone.jpg`, `42_nw_FN4_drone.jpg`.
- **What's wrong:** The hills are built from huge sharp-edged flat faces, with stair-step shading on the dark sides.
- **Done looks like:** The hills have smooth rounded slopes with no visible flat faces or stepped shading.

### Hills: Brown hills are bare dirt
- **Where:** the hills round the bay and north of downtown, for example behind the north pad (y above 40000) and behind the east pad (x above 40800). Shots `18_marina_quay.jpg`, `19_north_pad_shore.jpg`, `21_bay_island_house.jpg`.
- **What's wrong:** The hills are one flat brown dirt texture with no grass, trees or rock.
- **Done looks like:** The hills have grass, scrub, trees and rock outcrops, with no plain dirt slope left.

### Hills: Southern hills are flat yellow-green
- **Where:** south and south-west of downtown, x -104000..-7330, y -106000..-37500. Shots `11_south_ring2_top.jpg`, `27_sw_ES5_drone.jpg`.
- **What's wrong:** The hills are a smooth yellow-green wash with a few grey smears. There are no plants or rocks.
- **Done looks like:** The hills have grass, plants and rocks that hold up in a close shot.

### Hills: White low-poly boulders
- **Where:** scattered over the brown hills, for example about x -103000, y 42000 and x -70000, y 44000. Shots `09_nw_ring2_top.jpg`, `31_techpark_drone.jpg`, `42_nw_FN4_drone.jpg`.
- **What's wrong:** The boulders are plain white lumps with a few flat faces.
- **Done looks like:** Boulders have rock texture and colour, and sit partly in the ground.

### Hills: Bare steep flank under the hilltop gardens
- **Where:** the hill under the `promx_` gardens north-west of downtown, x -52000..-40000, y 27000..40000.
- **What's wrong:** After the grade, the coast mesh here was kept, so the gardens stay up. The result is a steep brown slope with dark stripes facing the flat ring-1 ground.
- **Done looks like:** A natural, planted slope or a retaining wall with planting meets the flat ground. No bare stripes.
