"""City plan: the one shared layout every city job builds on (no Unreal calls; import it, don't run it).

Ryan (Dec 9): "This whole city is going to be like dubai ... just way better! Think the coolest downtown areas in the
world. ... a virtual city that is going to continually grow as users start using it more. ... we can have some empty
buildings downtown that people start to occupy ... we're going to need to pretty much redo the entire city because the
buildings that are built around are tiny little buildings."

Units: cm, z up. Ground z -3800 (G). Plan view: the tower stands at x -1544..1544, y -1394..1394 with its entrance on
the -x face; the bay is east (+x, water A from x 6500) and north-east (+y, water B for x -2500..6500 from y 6500).
The city goes west (-x) of the tower, on the flat land. The level landscape is flat (z -3900..-3700) for about
x -50400..25200, y -25200..25200 and rises into hills beyond; blocks that reach into the hills are marked
`needs_grading` by the grid job after it measures the terrain (line traces), and stay empty until a later phase.

Layout (all rectangles are (x0, x1, y0, y1)):
- PASEO: the street out front (Ryan's street photos). Carriageway x -5330..-3330 (20 m: two lanes each way, parking
  both sides, a planted median), and a 20 m pedestrian promenade x -7330..-5330 with cafe seating, market stalls,
  palms and trees in string lights. The tower plaza (x -3330..tower) stays as it is.
- AXIS: a 30 m boulevard on the tower's axis, y -1500..1500, running west from the Paseo.
- A grid of 90 m x 90 m blocks with 30 m streets between them: columns A..D going west, rows N2, N1, S1, S2, S3.
- Zones per block (ZONE): paseo (storefront podium on the Paseo face, towers set back behind), enterable (a real
  empty tower people can walk into and later occupy), landmark (the supertall), core (towers), midrise, growth.
- GROWTH: everything outside the grid is left open for the city to grow into (phase 2: grading the hills).
- REAL_BUILDINGS: blocks where one of OUR buildings (an enterable HQ-style tower, built by building_kit.py) replaces
  the generated skyscraper. To swap a downtown skyscraper for a real building: add ONE line to REAL_BUILDINGS below,
  e.g. "C-S2": {"kind": "hq", "variant": "bronze", "floors": 26, "name": "HARBOUR GATE"}, then re-run
  city_towers.py (it skips every block listed there) and city_hq_kit.py (it builds them). Remove the line and re-run
  both to get the generated tower back. kind "hq" is job 22; job 23 adds "midrise", "retail" and "residential" (city_bldg_types.py).
"""

G = -3800.0          # ground / street level
WATER_Z = -3750.0    # bay water surface
STOREY = 380.0       # floor-to-floor height used for towers (matches the office tower)

# ------------------------------------------------------------------ the street out front
PASEO_ROAD = (-5330.0, -3330.0, -37500.0, 25500.0)      # carriageway, kerb at both x edges
PASEO_MEDIAN = (-4430.0, -4230.0)                        # planted median strip (x range) inside the carriageway
PASEO_WALK = (-7330.0, -5330.0, -37500.0, 25500.0)      # pedestrian promenade between the road and the shopfronts
PASEO_FRONT_X = -7330.0                                  # the building line the storefronts face onto

# ------------------------------------------------------------------ grid
BLOCK = 9000.0       # block size (90 m)
STREET = 3000.0      # street width (30 m: 2 lanes each way + parking + 5 m sidewalks)
SIDEWALK = 500.0     # sidewalk width on each side of every grid street (part of STREET)

COLS = {             # x ranges, west of the Paseo
    "A": (-16330.0, -7330.0),
    "B": (-28330.0, -19330.0),
    "C": (-40330.0, -31330.0),
    "D": (-52330.0, -43330.0),
}
ROWS = {             # y ranges; the AXIS boulevard (y -1500..1500) runs between N1 and S1
    "N2": (13500.0, 22500.0),
    "N1": (1500.0, 10500.0),
    "S1": (-10500.0, -1500.0),
    "S2": (-22500.0, -13500.0),
    "S3": (-34500.0, -25500.0),
}

AXIS = (-55330.0, -7330.0, -1500.0, 1500.0)

# streets running along y (between columns), and along x (between rows); each is (x0, x1, y0, y1)
AVENUES = [
    (-19330.0, -16330.0, -37500.0, 25500.0),
    (-31330.0, -28330.0, -37500.0, 25500.0),
    (-43330.0, -40330.0, -37500.0, 25500.0),
    (-55330.0, -52330.0, -37500.0, 25500.0),   # west edge road: the city's growth front
]
CROSS_STREETS = [
    (-55330.0, -7330.0, 22500.0, 25500.0),     # north edge
    (-55330.0, -7330.0, 10500.0, 13500.0),
    AXIS,
    (-55330.0, -7330.0, -13500.0, -10500.0),
    (-55330.0, -7330.0, -25500.0, -22500.0),
    (-55330.0, -7330.0, -37500.0, -34500.0),   # south edge
]

ZONE = {
    # column A faces the Paseo: a 3-4 storey storefront podium along x -7330, towers set back behind it
    "A-N2": "paseo", "A-N1": "paseo", "A-S1": "paseo", "A-S2": "paseo", "A-S3": "paseo",
    # the first empty, enterable towers, next to Ryan's tower
    "B-N1": "enterable", "B-S1": "enterable",
    # the Dubai statement: one supertall, on the axis, visible from the street and the bay
    "C-N1": "landmark",
    "B-N2": "core", "B-S2": "core", "C-N2": "core", "C-S1": "core", "C-S2": "core",
    "B-S3": "midrise", "C-S3": "midrise",
    "D-N2": "growth", "D-N1": "midrise", "D-S1": "midrise", "D-S2": "growth", "D-S3": "growth",
}

HEIGHTS = {          # roof height above ground, cm (min, max); towers pick within this with a fixed seed per block
    "paseo": (9000.0, 22000.0),        # the towers behind the storefronts; the podium itself is 1200-1600
    "enterable": (12000.0, 18000.0),
    "landmark": (60000.0, 60000.0),
    "core": (15000.0, 45000.0),
    "midrise": (4000.0, 10000.0),
    "growth": (0.0, 0.0),              # empty, graded pad with a sign; nothing built yet
}
PODIUM_STOREFRONT_H = (1200.0, 1600.0)   # Paseo storefront podium height range (3-4 storeys)


def block(name):
    """(x0, x1, y0, y1) of a block named like 'B-N1'."""
    c, r = name.split("-")
    x0, x1 = COLS[c]
    y0, y1 = ROWS[r]
    return (x0, x1, y0, y1)


def blocks():
    """Every block name in a fixed order (column, then row)."""
    return [f"{c}-{r}" for c in COLS for r in ROWS]


def seed(name):
    """A stable integer seed for a block, so every job draws the same random choices for it."""
    return sum((i + 1) * ord(ch) for i, ch in enumerate(name)) * 7919


# Blocks whose skyscraper is replaced by one of our own enterable buildings (see the docstring). city_towers.py leaves
# them out, city_hq_kit.py builds the kind "hq" ones (label prefix hqk_). Keys are block names like "B-N2".
#   kind     "hq" (job 22, building_kit.build_hq_tower, city_hq_kit.py)
#            "midrise" | "retail" | "residential" (job 23, building_types.py, city_bldg_types.py)
#   variant  hq: "hq" | "silver" | "bronze" | "dark"; midrise: "terracotta" | "limestone"; retail: "limestone" | "brick";
#            residential: "linen" | "oak"       exterior look
#   floors   total storeys incl. the 2-storey lobby / ground storey (380 cm each; 14 floors = 53 m, 38 floors = 144 m):
#            hq 8..40, midrise 6..12, retail 3..4 (ground storey 7.6 m + 1-2 upper levels), residential 10..20
#   name     invented building name on the canopy fascia (never a real brand)
#   facing   optional "E" | "W" | "N" | "S": the street the entrance faces (default: the side toward the HQ / Paseo)
REAL_BUILDINGS = {
    "B-N2": {"kind": "hq", "variant": "hq", "floors": 14, "name": "BRIGHTWATER HOUSE"},
    "B-S2": {"kind": "hq", "variant": "silver", "floors": 22, "name": "ARGENT COURT"},
    "C-S1": {"kind": "hq", "variant": "bronze", "floors": 30, "name": "COPPERGATE TOWER"},
    "C-N2": {"kind": "hq", "variant": "dark", "floors": 38, "name": "NORTHLIGHT TOWER"},
    # job 23 (city_bldg_types.py, building_types.py): other real building types
    "B-S3": {"kind": "midrise", "variant": "terracotta", "floors": 9, "name": "KILN COURT"},
    "C-S3": {"kind": "residential", "variant": "linen", "floors": 16, "name": "THE HALCYON"},
    "C-S2": {"kind": "retail", "variant": "limestone", "floors": 3, "name": "SAFFRON ARCADE"},
}

# The old city these jobs replace (built by tower_city_bay.py): every actor in folder Bay/City (bay_b*_*), plus the
# old road grid, lamps, street trees and cars that served it. The far-shore skyline (Bay/FarShore) across the bay stays.
OLD_CITY_FOLDERS = ("Bay/City",)
