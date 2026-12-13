"""Outskirts plan: where the city grows past its edge (jobs 34-39). Import it, don't run it. No Unreal calls.

Ryan (Dec 11): "Get all those agents working on shit in the city. I want to blast the fuck out of it to make it grow.
Don't tear anything down. Just add new shit where needed. Outskirts of the city to expand the city."

The downtown grid (city_plan.py) runs x -55330..-7330, y -37500..25500. The outskirts continue the same grid pitch
(90 m blocks, 30 m streets, 120 m centre to centre) outward, so every new street lines up with an existing one:
- north of the grid (rows N3..N5), south of it (rows S4..S6), west of it (columns E..G), and the two west corners.
The land out there rises into hills and is NOT graded (job 21, grading, still waits on Ryan). So nothing here changes
the landscape: streets follow the ground, and buildings sit on a stone plinth from the lowest ground under their
footprint. Measure the ground with city_clear.Clearance.ground() and skip any spot that is too steep (see SLOPE_*).

Units cm, z up. Rectangles are (x0, x1, y0, y1).
"""
import city_plan as CP

# ------------------------------------------------------------------ the extended grid
COLS_OUT = {                       # west of column D; the street between D and E is city_plan's west edge avenue
    "E": (-64330.0, -55330.0),
    "F": (-76330.0, -67330.0),
    "G": (-88330.0, -79330.0),
}
ROWS_OUT = {                       # north of N2 and south of S3
    "N3": (25500.0, 34500.0),
    "N4": (37500.0, 46500.0),
    "N5": (49500.0, 58500.0),
    "S4": (-46500.0, -37500.0),
    "S5": (-58500.0, -49500.0),
    "S6": (-70500.0, -61500.0),
}
ALL_COLS = dict(CP.COLS, **COLS_OUT)
ALL_ROWS = dict(CP.ROWS, **ROWS_OUT)

OUTER = (-91330.0, -7330.0, -73500.0, 61500.0)   # the whole city once the outskirts are built (streets included)

# New streets (job 34 builds all of them). Avenues run along y between columns, cross streets along x between rows.
NEW_AVENUES = [
    (-67330.0, -64330.0, -73500.0, 61500.0),
    (-79330.0, -76330.0, -73500.0, 61500.0),
    (-91330.0, -88330.0, -73500.0, 61500.0),      # the new outer edge road
] + [  # the four downtown avenues carried north and south past the grid
    (a[0], a[1], 25500.0, 61500.0) for a in CP.AVENUES
] + [
    (a[0], a[1], -73500.0, -37500.0) for a in CP.AVENUES
]
NEW_CROSS_STREETS = [
    (-91330.0, -7330.0, 34500.0, 37500.0),
    (-91330.0, -7330.0, 46500.0, 49500.0),
    (-91330.0, -7330.0, 58500.0, 61500.0),        # the new north edge road
    (-91330.0, -7330.0, -49500.0, -46500.0),
    (-91330.0, -7330.0, -61500.0, -58500.0),
    (-91330.0, -7330.0, -73500.0, -70500.0),      # the new south edge road
] + [  # the downtown cross streets carried west past the west edge avenue
    (-91330.0, -55330.0, c[2], c[3]) for c in CP.CROSS_STREETS
]
PASEO_NORTH = (-5330.0, -3330.0, 25500.0, 61500.0)   # the Paseo carriageway carried north (only if it's dry land)

# ------------------------------------------------------------------ districts: one job each, no shared blocks
DISTRICTS = {
    "north": {"cols": ["A", "B", "C", "D"], "rows": ["N3", "N4", "N5"]},        # job 35
    "south": {"cols": ["A", "B", "C", "D"], "rows": ["S4", "S5", "S6"]},        # job 36
    "west": {"cols": ["E", "F", "G"], "rows": ["N2", "N1", "S1", "S2", "S3"]},  # job 37
    "northwest": {"cols": ["E", "F", "G"], "rows": ["N3", "N4", "N5"]},         # job 38
    "southwest": {"cols": ["E", "F", "G"], "rows": ["S4", "S5", "S6"]},         # job 39
}

# Mix per district: what fraction of its blocks get each use (rounded; at least one park and one garage per district).
MIX = {"midrise": 0.45, "housing": 0.30, "shops": 0.10, "park": 0.10, "parking": 0.05}

# ------------------------------------------------------------------ ring 2 (Dec 13, jobs 112-118)
# Ryan (Dec 12): "tomorrow when I wake up I want to see a whole bunch of new fucking districts in this city looking
# good." A second ring of blocks round the outskirts at the same pitch (90 m blocks, 30 m streets), so every street
# lines up again. Nobody has checked that the landscape reaches all of it: where Clearance.ground() finds no ground, or
# only water, skip the spot and log it. Same rules as ring 1: follow the ground, plinths, SLOPE_*, EDGE_KEEP.
COLS_RING2 = {                     # west of column G; the street between G and H is ring 1's outer edge road
    "H": (-100330.0, -91330.0),
    "I": (-112330.0, -103330.0),
}
ROWS_RING2 = {                     # north of N5 (past the north edge road) and south of S6 (past the south edge road)
    "N6": (61500.0, 70500.0),
    "N7": (73500.0, 82500.0),
    "S7": (-82500.0, -73500.0),
    "S8": (-94500.0, -85500.0),
}
ALL_COLS.update(COLS_RING2)
ALL_ROWS.update(ROWS_RING2)
OUTER_RING2 = (-115330.0, -7330.0, -97500.0, 85500.0)   # the whole city once ring 2 is built (streets included)

# Ring 2's new streets (job 112 builds all of them, joined to ring 1's edge roads where they meet).
RING2_AVENUES = [
    (-103330.0, -100330.0, -97500.0, 85500.0),    # between H and I
    (-115330.0, -112330.0, -97500.0, 85500.0),    # the new outer edge road
] + [  # every ring 1 avenue (and the downtown avenues) carried on north and south across ring 2
    (a[0], a[1], 61500.0, 85500.0) for a in CP.AVENUES + NEW_AVENUES[:3]
] + [
    (a[0], a[1], -97500.0, -73500.0) for a in CP.AVENUES + NEW_AVENUES[:3]
] + [
    (-91330.0, -88330.0, 61500.0, 85500.0), (-91330.0, -88330.0, -97500.0, -73500.0),   # ring 1's outer edge road on
]
RING2_CROSS_STREETS = [
    (-115330.0, -7330.0, 70500.0, 73500.0),       # between N6 and N7
    (-115330.0, -7330.0, 82500.0, 85500.0),       # the new north edge road
    (-115330.0, -7330.0, -85500.0, -82500.0),     # between S7 and S8
    (-115330.0, -7330.0, -97500.0, -94500.0),     # the new south edge road
] + [  # ring 1's cross streets and edge roads carried west across H and I
    (-115330.0, -91330.0, c[2], c[3]) for c in CP.CROSS_STREETS + NEW_CROSS_STREETS[:6]
]

# Ring 2's districts: one job each (113-118), no shared blocks. Themes are in district_plan.THEMES.
DISTRICTS_RING2 = {
    "oldtown": {"cols": ["A", "B", "C", "D"], "rows": ["S7", "S8"]},                       # job 113
    "sports": {"cols": ["E", "F", "G", "H", "I"], "rows": ["S7", "S8"]},                   # job 114
    "gardens": {"cols": ["H", "I"], "rows": ["S1", "S2", "S3", "S4", "S5", "S6"]},        # job 115
    "techpark": {"cols": ["H", "I"], "rows": ["N5", "N4", "N3", "N2", "N1"]},             # job 116
    "hillside": {"cols": ["E", "F", "G", "H", "I"], "rows": ["N6", "N7"]},                 # job 117
    "wellness": {"cols": ["A", "B", "C", "D"], "rows": ["N6", "N7"]},                      # job 118
}
DISTRICTS.update(DISTRICTS_RING2)

SLOPE_BUILD = 600.0    # max ground height difference under a building footprint (cm); more than this: skip the lot
SLOPE_ROAD = 0.10      # max road grade (10 %); a street segment steeper than this stops there
EDGE_KEEP = 1500.0     # keep buildings 15 m inside their block (sidewalk + setback)


def block(name):
    """(x0, x1, y0, y1) of any block, downtown or outskirts, named like 'F-N4'."""
    c, r = name.split("-")
    x0, x1 = ALL_COLS[c]
    y0, y1 = ALL_ROWS[r]
    return (x0, x1, y0, y1)


def district_blocks(district):
    d = DISTRICTS[district]
    return [f"{c}-{r}" for c in d["cols"] for r in d["rows"]]


def seed(name):
    return CP.seed(name)
