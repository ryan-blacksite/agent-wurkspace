"""District plan: Ryan's city direction (Dec 11-12) turned into places on the map (jobs 54-66, and the themes for
35-39 and 45-47). Import it, don't run it. No Unreal calls.

Source: Taylor's write-up of Ryan's city planning session, blacksite-comms PR #36
(references/city-planning/city-planning-direction-2026-12-11.md), tracked in Wurkit as AWK-32. The short version:
an island city reached only by boat, every district a different night out, all upscale, none run down, a teleport
landmark at each district centre, an elevated tram linking them, and the River Walk as the social heart.

Don't tear down what's built. Everything here goes on empty ground or on jobs that are still open.

Units cm, z up, +y north, +x toward the bay. Rectangles are (x0, x1, y0, y1).
"""
import math

import city_plan as CP

G = CP.G                 # street level, -3800
WATER_Z = CP.WATER_Z     # bay water surface, -3750

# ------------------------------------------------------------------ the River Walk (jobs 54-59)
# Ryan: "the big empty area to the right of the park", out into the grass. In his top-down shots +y is left, so
# "right of the park" is south (-y) of the bayfront park (bay_lawn, y -12400..-3900): the bare ground_mid strip and
# the west part of ground_south. The harbour water is the bay (water A, x > 6500, y > -9000).
RW_SITE = (-3290.0, 20000.0, -40000.0, -12400.0)   # everything the River Walk jobs build stays inside this

FALLS_DROP = 610.0                       # "about 20 feet"
RW_WATER_Z = WATER_Z - FALLS_DROP        # lower river surface, -4360
RW_WALK_Z = RW_WATER_Z + 100.0           # river-level walkways, 1 m above the water: -4260 (4.6 m below the street)
RW_FLOOR_Z = RW_WATER_Z - 200.0          # channel bed, 2 m of water

# The inlet: cut from the bay's south shore straight south to the loop, at bay water level, crossing the shore deck
# and road_bay_drive (y -11900..-10300) under a road bridge.
INLET = (7500.0, 9100.0, -16000.0, -9000.0)        # water rectangle, 16 m wide
FALLS_Y = -16000.0                                  # the lip: bay level north of it, RW_WATER_Z south of it
FALLS_X = (INLET[0], INLET[1])

# The loop: an ellipse of river round an island. Centreline semi-axes A (along x) and B (along y).
LOOP_C = (8300.0, -26700.0)
LOOP_A, LOOP_B = 8200.0, 9000.0
CHANNEL_W = 1800.0       # water width, 18 m
WALK_W = 600.0           # river-level walkway on each bank, 6 m
BANK_W = 1600.0          # building strip behind the outer walkway (buildings sit in the bank, river level + up)
ISLAND_RING_W = 1400.0   # building ring on the island's edge, facing the water

# Offsets from the centreline to each ring (positive = outward). ring(o) gives the ellipse semi-axes at offset o.
RING = {
    "outer_bank": CHANNEL_W / 2 + WALK_W + BANK_W,      # back of the outer bank buildings (street level beyond)
    "outer_walk": CHANNEL_W / 2 + WALK_W,               # outer walkway's back edge (the retaining wall / shopfronts)
    "outer_edge": CHANNEL_W / 2,                        # outer water edge
    "inner_edge": -CHANNEL_W / 2,                       # inner water edge
    "inner_walk": -(CHANNEL_W / 2 + WALK_W),            # island walkway's back edge
    "island_ring": -(CHANNEL_W / 2 + WALK_W + ISLAND_RING_W),   # inside of the island ring; the island plaza is inside it
}

# Angles in degrees on the ellipse (0 = east/+x, 90 = north/+y, where the falls come in).
BRIDGES = [0.0, 180.0, 270.0]            # street-level footbridges, outer bank to island, 6 m wide
FALLS_OVERLOOK_Y = -14800.0              # a street-level bridge over the inlet just north of the falls, for the view
STAIRS_OUTER = [20.0, 65.0, 115.0, 160.0, 205.0, 240.0, 300.0, 335.0]   # street down to the outer walkway
STAIRS_ISLAND = [45.0, 135.0, 225.0, 315.0]                            # island plaza down to the island walkway
STAIR_W = 400.0
GAP_DEG = 6.0            # keep plots this many degrees clear of a stair, bridge or the falls (90)


def ring(offset):
    """Semi-axes (a, b) of the ellipse at this offset from the loop centreline."""
    return LOOP_A + offset, LOOP_B + offset


def at(theta_deg, offset=0.0):
    """(x, y) on the ring at this offset, and the outward normal's yaw in degrees."""
    a, b = ring(offset)
    t = math.radians(theta_deg)
    x, y = LOOP_C[0] + a * math.cos(t), LOOP_C[1] + b * math.sin(t)
    nx, ny = b * math.cos(t), a * math.sin(t)          # gradient of the ellipse: outward normal
    return x, y, math.degrees(math.atan2(ny, nx))


def _arcs(stops):
    stops = sorted(s % 360.0 for s in stops)
    out = []
    for i, s in enumerate(stops):
        e = stops[(i + 1) % len(stops)] + (360.0 if i == len(stops) - 1 else 0.0)
        a0, a1 = s + GAP_DEG, e - GAP_DEG
        if a1 - a0 > 8.0:
            out.append((a0, a1))
    return out


# Building plots: arcs between the stairs and bridges. Each is (theta0, theta1); a plot spans its arc between two rings.
OUTER_PLOTS = _arcs(BRIDGES + STAIRS_OUTER + [90.0])          # job 56: between RING outer_walk and outer_bank
ISLAND_PLOTS = _arcs(BRIDGES + STAIRS_ISLAND + [90.0])        # job 57: between RING inner_walk and island_ring
ISLAND_LANDMARK = LOOP_C                                      # the River Walk's teleport landmark, island plaza centre

# ------------------------------------------------------------------ districts
# Each is a different night out, all upscale. Where an existing job already owns the ground, the theme rides on it.
DISTRICTS = {
    "business": {"name": "The Business District", "where": "downtown grid as built (city_plan)", "jobs": [63, 62],
                 "centre": (-30000.0, 0.0)},
    "riverwalk": {"name": "The River Walk", "where": "RW_SITE", "jobs": [54, 55, 56, 57, 58, 59],
                  "centre": LOOP_C},
    "strip": {"name": "The Strip", "where": "south district (outskirts_plan 'south'), boulevard y -49500..-46500",
              "jobs": [36, 64, 65], "centre": (-30000.0, -48000.0)},
    "arts": {"name": "The Arts District", "where": "west district (outskirts_plan 'west')", "jobs": [37],
             "centre": (-72000.0, -6000.0)},
    "neon": {"name": "The Neon District", "where": "the east pad across the bay (NEON_PAD, bay_slab_e)",
             "jobs": [42, 43, 44, 69, 70, 71], "centre": (32000.0, 1000.0)},
    "northwest": {"name": "Northwest", "where": "northwest district (outskirts_plan 'northwest')", "jobs": [38],
                  "centre": (-72000.0, 42000.0)},
    "uptown": {"name": "Uptown", "where": "north district (outskirts_plan 'north')", "jobs": [35],
               "centre": (-30000.0, 42000.0)},
    "marina": {"name": "The Marina", "where": "north pad in the bay (jobs 45-47) and the harbour walk (job 29)",
               "jobs": [29, 45, 46, 47], "centre": (2500.0, 32000.0)},
    "neighborhoods": {"name": "The neighborhoods", "where": "southwest district (outskirts_plan 'southwest')",
                      "jobs": [39], "centre": (-72000.0, -60000.0)},
    # ring 2 (Dec 13): outskirts_plan.DISTRICTS_RING2
    "oldtown": {"name": "Old Town", "where": "ring 2 south (A-D x S7-S8)", "jobs": [113], "centre": (-30000.0, -85500.0)},
    "sports": {"name": "The Sports Quarter", "where": "ring 2 southwest (E-I x S7-S8)", "jobs": [114],
               "centre": (-84000.0, -85500.0)},
    "gardens": {"name": "The Garden District", "where": "ring 2 west, south half (H-I x S1-S6)", "jobs": [115],
                "centre": (-103330.0, -36000.0)},
    "techpark": {"name": "Tech Park", "where": "ring 2 west, north half (H-I x N1-N5)", "jobs": [116],
                 "centre": (-103330.0, 30000.0)},
    "hillside": {"name": "Hillside", "where": "ring 2 northwest (E-I x N6-N7)", "jobs": [117],
                 "centre": (-84000.0, 72000.0)},
    "wellness": {"name": "The Wellness Quarter", "where": "ring 2 north (A-D x N6-N7)", "jobs": [118],
                 "centre": (-30000.0, 72000.0)},
    # ring 3 (Dec 13): outskirts_plan.DISTRICTS_RING3
    "lakeside": {"name": "Lakeside", "where": "ring 3 north (A-D x N8-N9)", "jobs": [191], "centre": (-30000.0, 96000.0)},
    "campus": {"name": "The Campus", "where": "ring 3 north (E-G x N8-N9)", "jobs": [192], "centre": (-72000.0, 96000.0)},
    "estates": {"name": "The Estates", "where": "ring 3 northwest (H-K x N8-N9)", "jobs": [193],
                "centre": (-114000.0, 96000.0)},
    "fashion": {"name": "Fashion Row", "where": "ring 3 west, north (J-K x N1-N7)", "jobs": [194],
                "centre": (-125830.0, 42000.0)},
    "market": {"name": "The Night Market", "where": "ring 3 west, south (J-K x S1-S4)", "jobs": [195],
               "centre": (-125830.0, -24000.0)},
    "music": {"name": "Music Row", "where": "ring 3 west, far south (J-K x S5-S8)", "jobs": [196],
              "centre": (-125830.0, -72000.0)},
    "cinema": {"name": "The Cinema Quarter", "where": "ring 3 south (A-D x S9-S10)", "jobs": [197],
               "centre": (-30000.0, -108000.0)},
    "resort": {"name": "The Lagoon Resort", "where": "ring 3 southwest (E-K x S9-S10)", "jobs": [198],
               "centre": (-96000.0, -108000.0)},
}

# What fills a themed district's blocks, in place of outskirts_plan.MIX: the fraction of its blocks for each use.
# Round to whole blocks, but never round a use with a fraction above zero down to no blocks at all.
THEMES = {
    "uptown": {"lux_tower": 0.35, "lounge_row": 0.25, "fine_pub": 0.15, "park": 0.15, "parking": 0.10},
    "neon": {"club": 0.30, "rooftop_pool_club": 0.15, "late_spa": 0.10, "lounge_row": 0.20, "hotel": 0.15,
             "parking": 0.10},
    "arts": {"gallery": 0.20, "showroom": 0.20, "market_hall": 0.10, "classrooms": 0.10, "small_theater": 0.10,
             "cafe_row": 0.15, "park": 0.10, "parking": 0.05},
    "strip": {"hotel_fountain": 0.45, "club": 0.10, "marquee_mall": 0.15, "park": 0.05, "parking": 0.10,
              "arena": 0.0, "theater": 0.0},       # arena and theatre are jobs 64 and 65 on their own blocks
    "northwest": {"midrise_apartments": 0.55, "shops": 0.20, "park": 0.15, "parking": 0.10},
    "neighborhoods": {"townhomes": 0.35, "resort_apartments": 0.35, "shops": 0.10, "park": 0.15, "parking": 0.05},
    # ring 2 (Dec 13, jobs 113-118), outskirts_plan.DISTRICTS_RING2
    "oldtown": {"square": 0.15, "wine_bar_row": 0.25, "bistro_court": 0.20, "boutique_hotel": 0.15, "clock_tower": 0.05,
                "park": 0.10, "parking": 0.10},
    "sports": {"stadium": 0.20, "sports_bar_row": 0.20, "rec_center": 0.15, "practice_fields": 0.15,
               "aquatic_center": 0.10, "park": 0.10, "parking": 0.10},
    "gardens": {"conservatory": 0.10, "garden_restaurant": 0.20, "botanical_park": 0.25, "terrace_apartments": 0.25,
                "flower_market": 0.10, "parking": 0.10},
    "techpark": {"glass_campus": 0.35, "lab_block": 0.20, "rooftop_bar": 0.10, "food_hall": 0.10, "park": 0.15,
                 "parking": 0.10},
    "hillside": {"villa_terrace": 0.50, "lookout_lounge": 0.10, "hill_hotel": 0.10, "vineyard_terrace": 0.15,
                 "park": 0.15},
    "wellness": {"thermal_baths": 0.15, "spa_hotel": 0.20, "yoga_pavilion": 0.10, "garden_cafe_row": 0.20,
                 "wellness_court": 0.15, "park": 0.15, "parking": 0.05},
    # ring 3 (Dec 13, jobs 191-198), outskirts_plan.DISTRICTS_RING3
    "lakeside": {"lake": 0.30, "lakeside_restaurant": 0.20, "boathouse_club": 0.10, "lake_lofts": 0.25, "park": 0.10,
                 "parking": 0.05},
    "campus": {"quad": 0.15, "lecture_hall": 0.20, "library": 0.10, "student_theater": 0.10, "beer_garden": 0.10,
               "dorm_block": 0.20, "park": 0.10, "parking": 0.05},
    "estates": {"mansion": 0.70, "estate_park": 0.15, "country_club": 0.10, "gatehouse": 0.05},
    "fashion": {"flagship_store": 0.30, "boutique_row": 0.25, "design_hotel": 0.15, "rooftop_terrace": 0.10,
                "park": 0.10, "parking": 0.10},
    "market": {"night_market": 0.25, "food_hall": 0.20, "street_food_lane": 0.20, "market_lofts": 0.15, "park": 0.10,
               "parking": 0.10},
    "music": {"concert_hall": 0.15, "live_music_row": 0.30, "jazz_club": 0.15, "record_store_row": 0.10,
              "music_lofts": 0.15, "park": 0.05, "parking": 0.10},
    "cinema": {"grand_cinema": 0.20, "studio_backlot": 0.20, "rooftop_cinema": 0.10, "cinema_cafe_row": 0.20,
               "film_lofts": 0.15, "park": 0.05, "parking": 0.10},
    "resort": {"lagoon_pool": 0.20, "resort_hotel": 0.30, "cabana_row": 0.15, "beach_club": 0.10, "resort_villas": 0.15,
               "parking": 0.10},
}
# The Neon District (Ryan, Dec 12: "a city across the bay"): the old east pad, rebuilt. Job 42 lays its streets and
# writes the blocks to bayx_east_blocks.json; 43, 44 and 69-71 build on those blocks, not on outskirts blocks.
NEON_PAD = (24000.0, 40000.0, -10000.0, 12000.0)     # bay_slab_e
NEON_SLAB_Z = -3740.0                                # slab top
NEON_GLOBE_D = 5000.0                                # the glass club globe, 50 m across (job 69)
NEON_GLOBE_FLOORS = 5                                # club floors inside it, each its own look and music

# Blocks kept for single landmark jobs (nobody else builds on them).
STRIP_ARENA_BLOCKS = ["D-S4", "D-S5"]       # job 64, the far west end of the Strip
STRIP_THEATER_BLOCK = "B-S5"                 # job 65, mid-Strip
CONF_CENTER_BLOCK = "D-S2"                   # job 63, front two thirds of a downtown growth pad (job 24's garage
                                             # takes the back third; job 30 no longer builds here)
OBS_TOWER_BLOCK = "C-N1"                     # job 62, the existing landmark supertall (towx_)

# ------------------------------------------------------------------ the elevated tram (job 60)
# "You go up to a station and it runs throughout the city above the streets." One loop, both ways, on columns.
TRAM_RAIL_Z = G + 900.0          # top of rail 9 m above the street: clears buses, trucks and lamp heads
TRAM_GAUGE_W = 900.0             # guideway deck width for two tracks
TRAM_COLUMN_EVERY = 3000.0       # column spacing, 30 m
# The loop's corner points, in order (it closes back to the first). Downtown it runs over the Paseo's planted median
# (x -4430..-4230); outside it runs down the middle of job 34's edge roads.
TRAM_LOOP = [
    (-4330.0, 60000.0),          # Paseo north end, on the north edge road
    (-4330.0, -72000.0),         # down the Paseo median past the Marina, the tower, the River Walk and the Strip
    (-89830.0, -72000.0),        # west along the south edge road
    (-89830.0, 60000.0),         # north along the outer edge road
]
TRAM_STATIONS = {                # name: (x, y) on the loop; island platform, glass canopy, lifts and stairs to the street
    "Marina": (-4330.0, 32000.0),
    "Tower Plaza": (-4330.0, 0.0),            # Business District, Ryan's tower, the ferry pier to the port of entry
    "River Walk": (-4330.0, -26700.0),        # stairs land on the River Walk's west street, then down the river stairs
    "The Strip": (-4330.0, -48000.0),
    "Neighborhoods": (-72000.0, -72000.0),
    "Arts District": (-89830.0, -6000.0),
    "Northwest": (-89830.0, 42000.0),        # was "Neon District"; the Neon District moved across the bay (Dec 12)
    "Uptown": (-30000.0, 60000.0),
}
TRAM_STATION_LEN = 6000.0        # platform length, 60 m

# ------------------------------------------------------------------ the port of entry (job 61)
# "The only way in is by boat ... you arrive, fill out your information, then enter the world."
PORT_SEARCH = (12000.0, 22000.0, 14000.0, 30000.0)   # open bay water to put the island in (check it's clear)
PORT_ISLAND = (7000.0, 9000.0)                       # island footprint, 70 m x 90 m
PORT_FERRY_MAINLAND = (6500.0, 2000.0)               # the mainland ferry pier, off the tower's waterfront plaza


def theme_blocks(district):
    """The blocks a themed district builds on (outskirts districts), minus single-landmark blocks."""
    import outskirts_plan as OP
    if district == "neon":
        raise ValueError("The Neon District is the east pad across the bay now: build on bayx_east_blocks.json")
    key = {"uptown": "north", "northwest": "northwest", "arts": "west", "strip": "south", "neighborhoods": "southwest",
           "oldtown": "oldtown", "sports": "sports", "gardens": "gardens", "techpark": "techpark",
           "hillside": "hillside", "wellness": "wellness",
           "lakeside": "lakeside", "campus": "campus", "estates": "estates", "fashion": "fashion", "market": "market",
           "music": "music", "cinema": "cinema", "resort": "resort"}[district]
    keep = set(STRIP_ARENA_BLOCKS + [STRIP_THEATER_BLOCK])
    return [b for b in OP.district_blocks(key) if b not in keep]


# Ryan, Dec 14: ring 3's estates, market, music, cinema and resort moved to the nearest open land
# (outskirts_plan.RELOCATE); point their centres at the new blocks when running in the editor.
try:
    import unreal  # noqa: F401
    import outskirts_plan as _OP
    for _t in _OP.RELOCATE:
        if _t in DISTRICTS:
            _c = _OP.relocated_centre(_t)
            if _c:
                DISTRICTS[_t]["centre"] = _c
except ImportError:
    pass
