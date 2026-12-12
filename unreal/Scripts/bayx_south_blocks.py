"""bayx_south_blocks: job 49 of the office swarm, the big lot east of the River Walk: mid-rise homes with lit shops,
one block as a park, and street life on job 48's streets.

SWARM.md job 49, word for word:
    "On `bayx_south_blocks.json`: mostly 6-14 storey mid-rise and residential with lit ground floors, one block as a
    park (lawns, paths, trees, a fountain or reflecting pool, benches), and street life as in job 44."
SWARM.md job 48, the job that writes the json, word for word:
    "The big empty lot west of the bay (`bay_ground_south`), **east of x 21000 only** since Dec 12: the River Walk
    (`district_plan.RW_SITE`) takes the west part. Job 41's inlet runs across it, so this waits until the channel is
    in. Then: a street grid on the dry land either side of the channel, carried on from the downtown grid's streets
    and tied into job 42's avenue, with a bridge (job 41's look) wherever a street crosses the channel. Write
    `unreal/Scripts/bayx_south_blocks.json`."
SWARM.md job 44, the street life this job copies, word for word (its Neon look, the holographic signs, the wet-look
paving and the canal boats belong to the Neon District and are not copied here):
    "Holographic-looking signs over the streets and plazas (glowing glass panels with invented abstract graphics, no
    brands), sports cars on the curving roads and at the club doors, palms with uplit trunks in planters, people,
    small lit boats on the canal, light pooled on the wet-look paving. Then, on the east pad's streets and sidewalks:
    parked and moving cars in the lanes, palms and street trees in grates between the lamps, benches, bins, bus
    stops, cafe seating outside the lit shops, string lights along the waterfront walk, railings at the water edge.
    Never on crossings or junctions; keep a 2 m walking lane clear."
Bridget's brief (Dec 12): the lot east of x 21000 only (the River Walk owns the west); job 41's inlet runs through the
lot, so every building keeps off the channel and its banks; no browns, real proportions and materials, no toy boxes,
no brands (the Wurkit logo is the only mark allowed, and none is placed here). Read the json defensively and skip a
block cleanly when a field is missing.

What it builds (label prefix bxsb_, folder Bay/South/Blocks, new assets only in /Game/Bay/South/Blocks):
- On every block of bayx_south_blocks.json but the park block, a residential block 3 m inside the block line:
  - a perimeter block of 14 m deep buildings round a courtyard garden when the block is big enough, else two
    parallel bars round a garden at least 12 m wide, else one bar 11-22 m deep (job 48's 20 m narrow plots take a
    14 m bar; on a deeper block, a 16 m bar on its avenue or widest street with a garden behind it); each bar is
    split into buildings 18-45 m wide;
  - 6-14 storeys each (5.4 m lit ground floor, then 3.15 m residential floors), corner buildings tallest, no two
    neighbours the same height or the same facade;
  - four facades, all whites, greys, stone, glass and metal: white render frames with stacked balconies (glass
    balustrades, steel caps, a warm light strip under each slab); a limestone grid of piers and spandrels over
    blue-grey glass with black Juliet rails and a cornice; a silver curtain wall with white floor bands and
    aluminium fins; light-grey render piers and bands with black window frames and Juliet rails. The glass is job
    12's curtain wall (lit flats at night), one actor per building because it maps from the actor's frame;
  - a lit ground floor on every street face: shops behind limestone piers (glass, black mullions and transoms, a
    lit ceiling, a counter and display plinths, an invented name on the limestone fascia) and one residents' lobby
    per building (double glass doors, a white canopy with a light line and the building's invented name, a marble
    wall, a desk and lit pendants). Courtyard faces get a stone base with lit residents' doors; party faces left
    open by a lower neighbour get a blank wall in the facade's own material;
  - a parapet with a metal coping, a roof membrane, and a louvred plant room with condenser units on the taller
    roofs; granite pavers in the 3 m forecourt (stopping behind job 48's granite lot edge where open ground lies
    beyond the block line), planters with shrubs at each lobby, and cafe tables with parasols
    outside one cafe, bakery, deli, wine bar or kitchen per building (in the forecourt, so the sidewalk keeps its
    walking lane); every shop has its own invented name (30 first words x 19 trades);
  - the courtyard garden: lawn beds in stone kerbs, a paved path, ornamental and flowering trees, benches.
- One block as a park (the json's park block if it names one, else the block with the most water frontage, else the
  one nearest the lot's middle; job 48's full blocks before its shore strips and narrow plots): a granite sett border, an edge band of lawn with an allee of plane and lime trees,
  a perimeter path, two axial paths from four entrances to a central plaza, four kerbed lawns with groups of oak,
  ornamental and flowering trees, a limestone reflecting pool with a row of lit jets, benches round the pool and
  along the paths, bins, and slim park lanterns with a few shadowless lights. Trees are job 9's park trees (out_park
  assets, many leaf clusters on a forked trunk and limbs), built by a copy of out_park's tree builder.
- Street life on job 48's streets, as job 44: palms (avenues and waterfront streets) and street trees (the rest) in
  steel grates between the lamps, a bench beside them, bins beside the lamps, glass bus shelters with a lit route
  panel and an invented stop name, cars moving in both lanes and queued at the stop lines (driving on the right,
  +y right of +x; on job 48's 20 m carriageways moving cars keep to the middle of the outer lane, off its painted
  lane lines), cars parked at the kerb where the json marks a street as having parking or, when it says nothing (job
  48 does not), on every carriageway 18 m or wider (job 48's section has a parking lane each side), and on a
  waterfront walk or job 48's channel promenades string lights and a brushed-steel railing where the trace finds
  water or a drop beyond its edge. No people (no
  person mesh on main, and no toy figures). Never on a junction, crossing, driveway or bridge; a 2 m walking lane
  stays clear on every sidewalk, and no car stands on the ramp up to one of job 48's raised street ends.

Where:
- Only east of x 21000 (the River Walk owns the west: district_plan.RW_SITE ends at x 20000 and the Dec 12 line is
  21000). A block west of it is skipped, a block across it is cut back to it; streets are used only east of it.
- Off job 41's channel and its banks: the channel or water shapes the json gives (keys channel, inlet, canal or water,
  as rectangles, job 48's spans or a centre line with a width) are kept off, 6 m from job 48's spans (they take in
  the lowered bank's foot, and job 48 keeps its blocks 8 m off them), 10 m from other water shapes and 3 m from named
  banks, and every
  building footprint is traced on a grid 6 m out round it: a sample with no ground, with water, or with ground more
  than 0.8 m below the lot top (or the street, if lower) skips the building (and the log says where). Actors
  labelled as job 41's inlet are kept off too. The bay's level (-37.5 m) sits half a metre above the lot top
  (-38.0 m), so a trace that lands at the water level reads as water, whichever side of the lot it is on.

Rules kept:
- Additions only: it destroys only its own bxsb_* actors at the start and touches nothing else.
- Every building, garden, park piece and street item is checked with one city_clear.Clearance (own prefix bxsb_)
  before it is placed and claimed after. The lot is inside city_clear's bay water rectangle (x > 6500), which is a
  plan guard for open water, so the Clearance is built with allow_water=True as jobs 42-47 do; the traces above keep
  every piece on dry ground.
- Ground-following: each building's lot top is traced 3 x 3 (landscape included, since job 41 reshapes it); a spread
  over 30 cm is skipped as too steep, and a smaller one gets a stone plinth down to the lowest point, so nothing
  floats or sinks. Street items are traced at their corners, so none hangs over a kerb, a bank or the water.
- Needs job 48 in the level and its bayx_south_blocks.json next to this script; stops with an error if the file is
  missing or holds no blocks. Missing fields skip that block or street and are logged.

No save step: whoever reviews the result saves it.
Run in the live editor (the PC session only, as RULES.md says), after job 48:
    py "Scripts/bayx_south_blocks.py"
Log: bayx_south_blocks.txt next to this script.
"""
import json
import math
import os
import re
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

# ------------------------------------------------------------------ names and paths
P = "bxsb_"
FOLDER = "Bay/South/Blocks"
ASSETS = "/Game/Bay/South/Blocks"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
BLOCKS_JSON = os.path.join(HERE, "bayx_south_blocks.json")
SEED = 4949

RW_X = 21000.0                                  # the River Walk owns everything west of this (Dec 12)
LOT = (21000.0, 30000.0, -40000.0, -9000.0)     # bay_ground_south east of the River Walk (tower_city_bay)
GZ = -3799.3                                    # bay_ground_south top (bayx_east_streets.GROUND_SOUTH_Z)
WATER_Z = -3750.0                               # bay water surface (district_plan.WATER_Z); job 41 matches it

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PALM = "/Game/Exterior/Props/SM_ext_palm"       # ~9.5 m palm, pivot at the base (tower_exterior_props.py)
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"     # ~1 m strap-leaf shrub, pivot at the soil
SL = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
PK = "/Game/Bay/ParkDetail/"                    # job 9's park (out_park.py): grass, paving, kerbs, tree meshes

EXISTING = {
    "white": "/Game/Materials/CEO/M_Break_White",
    "limestone": "/Game/City/RealBuildings/M_RBT_Limestone",
    "black": "/Game/Materials/Eli/M_Eli_MatteBlack",
    "steel": SL + "M_Lifex_BrushedSteel",
    "lightmetal": "/Game/City/RealBuildings/M_RB_LightMetal",
    "marble": "/Game/Materials/Exterior/M_Ext_BlackMarble",
    "floor": "/Game/Materials/M_Floor_Stone",
    "ceiling": "/Game/Materials/Exterior/M_Ext_WarmDownlight",
    "warm": "/Game/Materials/Exterior/M_Ext_WarmStrip",
    "membrane": "/Game/Materials/Tower/M_Roof_Membrane",
    "grille": "/Game/Materials/Tower/M_Roof_Grille",
    "planter": SL + "M_Lifex_PlanterStone",
    "soil": SL + "M_Lifex_Soil",
    "pavers": "/Game/City/Grid/MI_Grid_Pavers",
    "wire": SL + "M_Lifex_Wire",
    "bulb_a": SL + "M_Lifex_BulbWarm",
    "bulb_b": SL + "M_Lifex_BulbAmber",
    "lens": SL + "M_Lifex_UplightLens",
    "tabletop": SL + "M_Lifex_TableTop",
    "candle": SL + "M_Lifex_Candle",
    "lampglow": SL + "M_Lifex_LampGlow",
    "capglow": SL + "M_Lifex_BollardCap",
    "umbrella": SL + "M_Lifex_UmbCream",
    "grate": TR + "M_Traf_Grate",
    "shelter_glass": "/Game/City/Furniture/M_Furn_Glass",
    "darkmetal": "/Game/City/Furniture/M_Furn_DarkMetal",
    # cars (street_traffic.py)
    "car_glass": TR + "M_Traf_Glass", "car_trim": TR + "M_Traf_Trim", "car_plate": TR + "M_Traf_Plate",
    "car_chrome": TR + "M_Traf_Chrome", "car_head": TR + "M_Traf_Head", "car_tail": TR + "M_Traf_Tail",
    "car_tyre": TR + "M_Traf_Tyre", "car_rim_std": TR + "M_Traf_Rim_std", "car_rim_lux": TR + "M_Traf_Rim_lux",
    # job 9's park (out_park.py): only its stone, grass, bark and leaf materials (its mulch is brown: not used)
    "grass": PK + "MI_ParkX_Grass", "pave": PK + "MI_ParkX_Pave", "border": PK + "MI_ParkX_Border",
    "kerb": PK + "MI_ParkX_Kerb", "bark": PK + "MI_ParkX_Bark", "bark_dark": PK + "MI_ParkX_BarkDark",
    "bark_plane": PK + "MI_ParkX_BarkPlane", "leaf_plane": PK + "MI_ParkX_Leaf_plane",
    "leaf_lime": PK + "MI_ParkX_Leaf_lime", "leaf_oak": PK + "MI_ParkX_Leaf_oak", "leaf_orn": PK + "MI_ParkX_Leaf_orn",
    "leaf_bloomw": PK + "MI_ParkX_Leaf_bloomw",
}
TREE_MESH = {"flare": PK + "SM_ParkX_Flare", "trunk": PK + "SM_ParkX_Trunk", "limb": PK + "SM_ParkX_Limb",
             "leafA": PK + "SM_ParkX_LeafA", "leafB": PK + "SM_ParkX_LeafB"}
RHO_TRUNK, RHO_LIMB = 0.80, 0.62                # the taper of out_park's trunk and limb meshes per piece
SKY_FLAT = "/Game/Bay/SkylineDetail/MI_Sky_BlueGrey_Flat"     # job 12's curtain wall
SKY_SILVER = "/Game/Bay/SkylineDetail/MI_Sky_Silver_Flat"     # ... its lighter coated glass

# ------------------------------------------------------------------ sizes (cm)
FH = 315.0            # residential floor to floor (3.15 m)
H1 = 540.0            # ground floor: shops and lobbies (5.4 m)
PLATE_T = 100.0       # ground floor roof plate: the limestone fascia over the shops
INSET = 300.0         # block line to the building line (job 43's rule: 3 m inside each block line)
EDGE_W = 30.0         # job 48's granite edge inside a block line with open ground beyond (its EDGE_W)
SHOP_D = 600.0        # shop depth behind the glass
BACK_WALL = 20.0      # the wall between two shops back to back in a bar too shallow for two full-depth shops
CORNER = 90.0         # corner column of the ground floor
BAY = 720.0           # target shop bay width
LOBBY_W = 760.0       # residents' lobby bay width
DEPTH = 1400.0        # building depth (14 m: two flats either side of a corridor)
MIN_DEPTH = 1100.0
COURT_MIN = 1200.0    # smallest courtyard worth a perimeter block
MIN_W = 1800.0        # shortest building along its bar
SEG_W = 3400.0        # target building width along a bar
STOREYS = (6, 14)
GROUND_SPREAD = 30.0  # max spread of the traced lot top under one building
BANK_PAD = 600.0      # every building footprint is traced this far round for water, banks and drops
BANK_DROP = 80.0      # ground this far below the lot top within BANK_PAD is a bank
WATER_PAD = 1000.0    # off the json's water shapes (when it names no banks)
SPAN_PAD = 600.0      # off job 48's channel spans (they take in the lowered bank's foot; its blocks keep 8 m off them)
NAMED_BANK_PAD = 300.0
RAIL_H = 107.0
MAX_LIGHTS = 160      # every light in the job together (none casts shadows)
KW = 16.0             # lawn kerb width

FACADES = {
    # skin: the glass material; inset: glass behind the building line; band: (material, out, z0, z1 from the floor
    # line); pier: (material, out, width, spacing). Piers always stand further out than bands, so no two faces meet
    # in one plane.
    "white_balcony": {"skin": "skin_res", "inset": 35.0, "band": ("white", 14.0, -6.0, 24.0),
                      "pier": ("white", 20.0, 30.0, 540.0), "wall": "white", "balcony": True},
    "limestone_grid": {"skin": "skin_blue", "inset": 30.0, "band": ("limestone", 18.0, -60.0, 30.0),
                       "pier": ("limestone", 25.0, 44.0, 180.0), "wall": "limestone", "juliet": True,
                       "cornice": True},
    "silver_curtain": {"skin": "skin_silver", "inset": 25.0, "band": ("white", 12.0, -16.0, 16.0),
                       "pier": ("lightmetal", 30.0, 6.0, 150.0), "wall": "white"},
    "grey_frame": {"skin": "skin_res", "inset": 35.0, "band": ("render", 8.0, -30.0, 30.0),
                   "pier": ("render", 10.0, 70.0, 300.0), "wall": "render", "frames": True, "juliet": True},
}
FACADE_ORDER = ["white_balcony", "limestone_grid", "silver_curtain", "grey_frame"]

BUILDING_NAMES = ["LINDEN HOUSE", "THE CALDER", "MERIDIAN COURT", "OSIER HOUSE", "THE FERNLEY", "BRACKWATER",
                  "SALTMARSH HOUSE", "THE WEIR", "HALLAM COURT", "STILLWATER", "THE COPSE", "EASTBANK HOUSE",
                  "THE ASHGROVE", "SOUNDINGS", "REEDBANK HOUSE", "THE MOORINGS", "CHALKSTONE", "WILLOW REACH HOUSE",
                  "THE TIDESMILL", "HERON COURT"]
SHOP_FIRST = ["MORROW", "FIELDSTONE", "NINE PINES", "BASIN", "PEBBLEBANK", "STILL LIFE", "NORTHWIND", "LOAM",
              "SOUTHSIDE", "HONE", "GREY HERON", "FIG TREE", "INLET", "LARKFIELD", "ELDERBERRY", "QUAYSIDE", "MILLRACE",
              "TIDEWAY", "MARRAM", "SHINGLE", "HARBOURSIDE", "WILLOW LANE", "BRAMBLE", "REEDSIDE", "SANDPIPER",
              "LOWTIDE", "COBBLE", "FERNHILL", "CHALKWAY", "BRACKEN"]
SHOP_KIND = ["CAFE", "FLOWERS", "OPTICIANS", "BAKERY", "GROCER", "CYCLES", "BARBERS", "DELI", "BOOKS", "PHARMACY",
             "GALLERY", "WINE BAR", "HOMEWARES", "TAILORS", "STATIONERS", "KITCHEN", "TOYS", "LAUNDRY", "DENTAL"]
CAFE_WORDS = ("CAFE", "BAKERY", "DELI", "WINE", "KITCHEN")     # these shops get tables outside (one per building)
STOP_NAMES = ["INLET GARDENS", "SOUTH BASIN", "CHANNEL ROW", "WILLOW REACH"]
SIGN_COLOR = (255, 238, 212)

# street life (job 44's sizes)
LAMP_IN = 70.0            # street lamps stand about 70 cm in from the kerb face (job 42's rule; job 48 copies it)
TREE_IN = 110.0           # grate centre from the kerb (the grate spans 50..170)
BENCH_IN = 122.0          # bench centre from the kerb (it spans about 87..157)
STOP_IN = 105.0           # bus shelter centre from the kerb (it spans 25..185)
WALK_LANE = 200.0         # the walking lane kept clear on every sidewalk
TREE_STEP = 1200.0        # tree slots when the json gives no lamps for a sidewalk
JUNCTION_PAD = 900.0
CROSS_PAD = 300.0
FESTOON_STEP = 1000.0
KINDS = {   # cars: street_traffic.py's types (car-local cm, x forward), only the fields the assembly needs
    "sedan": {"len": 430.0, "bw": 90.0, "ax": 130.0, "tw": 24.0, "wheel": "std", "wr": 33.0,
              "head": (213.0, 62.0, 8.0), "tail": (-214.5, 64.0, 8.0), "hy": 42.0, "lw": 30.0, "plate": (45.0, 48.0),
              "badge": (55.0, 62.0), "wm": None},
    "hatch": {"len": 392.0, "bw": 88.0, "ax": 122.0, "tw": 22.0, "wheel": "std", "wr": 31.0,
              "head": (194.0, 62.0, 8.0), "tail": (-195.0, 64.0, 10.0), "hy": 40.0, "lw": 28.0, "plate": (44.0, 46.0),
              "badge": (54.0, 62.0), "wm": None},
    "suv": {"len": 430.0, "bw": 90.0, "ax": 130.0, "tw": 24.0, "wheel": "std", "wr": 36.0,
            "head": (213.5, 72.0, 9.0), "tail": (-214.5, 76.0, 12.0), "hy": 42.0, "lw": 30.0, "plate": (50.0, 54.0),
            "badge": (62.0, 90.0), "wm": None},
    "coupe": {"len": 452.0, "bw": 99.0, "ax": 138.0, "tw": 28.0, "wheel": "lux", "wr": 34.0,
              "head": (224.0, 40.0, 6.0), "tail": (-224.5, 52.0, 8.0), "hy": 60.0, "lw": 46.0, "plate": (None, 46.0),
              "badge": (39.0, 59.0), "wm": 35.0},
    "gt": {"len": 480.0, "bw": 96.0, "ax": 148.0, "tw": 27.0, "wheel": "lux", "wr": 35.0,
           "head": (238.0, 52.0, 8.0), "tail": (-238.5, 62.0, 8.0), "hy": 60.0, "lw": 46.0, "plate": (None, 46.0),
           "badge": (50.0, 68.0), "wm": 38.0},
    "bigsuv": {"len": 514.0, "bw": 102.0, "ax": 164.0, "tw": 30.0, "wheel": "lux", "wr": 43.0,
               "head": (255.0, 62.0, 12.0), "tail": (-256.0, 90.0, 14.0), "hy": 64.0, "lw": 48.0,
               "plate": (None, 62.0), "badge": (62.0, 80.0), "wm": 50.0},
}
STD_KINDS = [("sedan", 50.0), ("hatch", 25.0), ("suv", 25.0)]
LUX_KINDS = [("coupe", 30.0), ("gt", 30.0), ("bigsuv", 40.0)]
PAINT_STD = [("white", 3.0), ("black", 3.5), ("silver", 3.0), ("graphite", 3.0), ("grey", 2.0), ("navy", 1.5),
             ("blue", 1.0)]
PAINT_LUX = [("perla", 3.0), ("nero", 3.5), ("grigio", 2.5), ("argento", 2.0), ("notte", 2.0)]
BADGES = {"std": ["disc", "bar", "square"], "coupe": ["disc", "oval"], "gt": ["diamond", "twin"],
          "bigsuv": ["bar", "square"]}
WORDMARK = {"coupe": 6, "gt": 7, "bigsuv": 9}      # letters in the invented word mark (a chrome bar this long)
LUX_SHARE = 0.3           # a residential district: mostly everyday cars
PARK_IN = 112.0           # parked car centre line from the kerb face
CAR_JUNCTION_PAD = 800.0
CAR_CROSS_PAD = 300.0
CAR_END_PAD = 500.0
RAISED_END = 800.0        # job 48's raised street end: a 5 m footway (END_FOOT) and the 3 m ramp up to it (RAMP_END)
CAR_RAMP_PAD = 150.0      # cars stop this far short of the foot of that ramp
STOP_GAP_JUNCTION = 150.0
STOP_GAP_CROSSING = 200.0
QUEUE_GAP = (160.0, 260.0)

# park trees: out_park.SPECIES (job 9), plus a street tree with a 3 m clear stem
SPECIES = {
    "plane": dict(H=(1200, 1500), crown=0.43, rz=0.30, fork=(0.28, 0.34), scaf=(5, 6), n=300, leaf="plane",
                  bark="bark_plane"),
    "lime": dict(H=(950, 1150), crown=0.37, rz=0.36, fork=(0.26, 0.32), scaf=(5, 6), n=210, leaf="lime", bark="bark"),
    "oak": dict(H=(1100, 1400), crown=0.46, rz=0.27, fork=(0.27, 0.34), scaf=(5, 6), n=320, leaf="oak",
                bark="bark_dark"),
    "orn": dict(H=(420, 560), crown=0.46, rz=0.30, fork=(0.30, 0.40), scaf=(4, 5), n=90, leaf="orn", bark="bark"),
    "bloomw": dict(H=(430, 560), crown=0.46, rz=0.30, fork=(0.30, 0.40), scaf=(4, 5), n=110, leaf="bloomw",
                   bark="bark_dark", alt="orn", alt_share=0.30),
    "street": dict(H=(820, 960), crown=0.31, rz=0.30, fork=(0.33, 0.38), scaf=(4, 5), n=170, leaf="lime",
                   bark="bark"),
}

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MEL = unreal.MaterialEditingLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
L = []
STATS = {}
LIGHTS = [0]
MADE = {"skins": 0}


def log(msg):
    L.append(str(msg))
    print("BXSB", msg)


def stat(k, n=1):
    STATS[k] = STATS.get(k, 0) + n


# ------------------------------------------------------------------ small helpers
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def to_world(x, y, yaw, lx, ly):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return x + c * lx - s * ly, y + s * lx + c * ly


def grow(r, d):
    """Rectangle (x0, x1, y0, y1) grown by d on every side (shrunk when d < 0)."""
    return (r[0] - d, r[1] + d, r[2] - d, r[3] + d)


def overlaps(a, b, tol=1.0):
    """Rectangles a and b overlap or touch within tol (a negative tol needs a real overlap)."""
    return a[0] < b[1] + tol and b[0] < a[1] + tol and a[2] < b[3] + tol and b[2] < a[3] + tol


def _rect(p, q):
    return min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1])


def cut_out(lo, hi, cuts):
    """lo..hi minus the cut intervals (c0, c1, pad), each grown by its pad. Returns the stretches left."""
    out, a = [], lo
    for c0, c1, pad in sorted(cuts):
        c0, c1 = c0 - pad, c1 + pad
        if c1 <= a or c0 >= hi:
            continue
        if c0 > a:
            out.append((a, c0))
        a = max(a, c1)
    if a < hi:
        out.append((a, hi))
    return out


def wchoice(rng, table):
    tot = sum(w for _n, w in table)
    t = rng.uniform(0.0, tot)
    for n, w in table:
        t -= w
        if t <= 0.0:
            return n
    return table[-1][0]


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh + material. mat None keeps the mesh's own materials."""
    a = EAS.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(unreal.load_asset(sm) if isinstance(sm, str) else sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            MEL.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


def mat_id(mat):
    """A stable, hashable name for a material in a batch key (None: the mesh keeps its own materials)."""
    if mat is None:
        return ""
    try:
        p = mat.get_path_name()
    except Exception:
        p = None
    return p if isinstance(p, str) and p else "obj%d" % id(mat)


def mat_tag(mat):
    """The material's short asset name, for an actor label."""
    if mat is None:
        return "own"
    try:
        n = mat.get_name()
    except Exception:
        n = None
    return n if isinstance(n, str) and n else "m%d" % (id(mat) % 100000)


class Batch:
    """Instances queued by (part key, mesh, material); each triple becomes one ISM actor labelled bxsb_<key> (with
    the material's name added when one key carries several materials)."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        self.q.setdefault((key, mesh, mat_id(mat)), (mat, [], shadow))[1].append(t)

    def box(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05:
            return
        self.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0,
                                      (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0), shadow)

    def rbox(self, key, mat, r, z0, z1, shadow=True):
        self.box(key, mat, r[0], r[1], r[2], r[3], z0, z1, shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        z0, z1 = sorted((z0, z1))
        if z1 - z0 < 0.05 or r < 0.05:
            return
        self.add(key, CYL, mat, xform(x, y, (z0 + z1) / 2, 0.0, r / 50.0, r / 50.0, (z1 - z0) / 100.0), shadow)

    def sphere(self, key, mat, x, y, z, r, shadow=True):
        self.add(key, SPHERE, mat, xform(x, y, z, 0.0, r / 50.0), shadow)

    def mesh(self, key, mesh, x, y, z, yaw, s, shadow=True):
        self.add(key, mesh, None, xform(x, y, z, yaw, s), shadow)

    def seg3(self, key, mat, p0, p1, thick, ext=0.0, shadow=True):
        """A square bar from p0 to p1 (x, y, z), turned and pitched to the run, `thick` across."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        h = math.hypot(dx, dy)
        ln = math.sqrt(h * h + dz * dz)
        if ln < 0.05:
            return
        self.add(key, CUBE, mat, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2,
                                       math.degrees(math.atan2(dy, dx)), (ln + 2 * ext) / 100.0, thick / 100.0,
                                       thick / 100.0, pitch=math.degrees(math.atan2(dz, h))), shadow)

    def tseg(self, key, mesh, mat, p0, p1, r):
        """out_park's Batch.seg: a z-up, 100 cm tall, 50 cm radius mesh stretched from p0 (its bottom) to p1."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))     # negative pitch leans +z towards yaw
        yaw = math.degrees(math.atan2(dy, dx))
        self.add(key, mesh, mat, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2,
                                       yaw, r / 50.0, r / 50.0, ln / 100.0, pitch=pitch))

    def flush(self):
        n = 0
        groups = {}
        for k in self.q:
            groups.setdefault(k[0], []).append(k)
        for key in sorted(groups):
            ks = sorted(groups[key], key=lambda k: (str(k[1]), k[2]))
            for i, k in enumerate(ks):
                mat, ts, shadow = self.q[k]
                label = key if len(ks) == 1 else "%s_%s" % (key, mat_tag(mat))
                if len(ks) > 1 and sum(1 for o in ks if mat_tag(self.q[o][0]) == mat_tag(mat)) > 1:
                    label += "_%d" % i
                ism_actor(label, k[1], mat, ts, shadow)
                n += len(ts)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        self.q = {}
        return n


class Frame:
    """A local frame on the ground at (x, y, z) turned by yaw: lx forward, ly to the left, lz up."""

    def __init__(self, B, x, y, z, yaw):
        self.B, self.x, self.y, self.z, self.yaw = B, x, y, z, yaw

    def pt(self, lx, ly):
        return to_world(self.x, self.y, self.yaw, lx, ly)

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, pitch=0.0, roll=0.0, shadow=True):
        """A box centred at local (lx, ly, lz), sx long (forward), sy wide, sz tall."""
        wx, wy = self.pt(lx, ly)
        self.B.add(key, CUBE, mat, xform(wx, wy, self.z + lz, self.yaw, sx / 100.0, sy / 100.0, sz / 100.0,
                                         pitch=pitch, roll=roll), shadow)

    def cyl(self, key, mat, lx, ly, z0, z1, r, shadow=True):
        wx, wy = self.pt(lx, ly)
        self.B.cyl(key, mat, wx, wy, self.z + z0, self.z + z1, r, shadow)


# ------------------------------------------------------------------ single actors: glass bodies, names, lights
def skin_box(label, mat, r, z0, z1):
    """One glass body box as its own actor: job 12's curtain wall maps from the actor's frame and scale."""
    a = EAS.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector((r[0] + r[1]) / 2, (r[2] + r[3]) / 2,
                                                                          (z0 + z1) / 2), unreal.Rotator(0.0, 0.0, 0.0))
    a.set_actor_scale3d(unreal.Vector((r[1] - r[0]) / 100.0, (r[3] - r[2]) / 100.0, (z1 - z0) / 100.0))
    a.static_mesh_component.set_material(0, mat)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Glass")
    MADE["skins"] += 1
    return a


def text(label, words, x, y, z, yaw, size, color=SIGN_COLOR):
    """An invented name; yaw is the outward normal of the face it is on."""
    a = EAS.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw % 360.0))
    c = a.text_render
    for prop, val in (("text", words), ("world_size", float(size)),
                      ("text_render_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255)),
                      ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                      ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)):
        try:
            c.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            if prop == "text":
                c.set_text(words)
            else:
                log("text %s: %s not set (%s)" % (label, prop, e))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Names")
    stat("names")
    return a


def light_ok():
    """At most MAX_LIGHTS lights (none casts shadows); past that the lens or glow stays and the light is left out."""
    if LIGHTS[0] >= MAX_LIGHTS:
        stat("lights_left_out")
        return False
    return True


def spot_up(label, x, y, z, cd, radius, cone=24.0, color=(255, 214, 170)):
    if not light_ok():
        return
    lamp = EAS.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=90.0, yaw=0.0))
    c = lamp.spot_light_component
    for k, v in (("intensity", cd), ("attenuation_radius", radius), ("outer_cone_angle", cone),
                 ("inner_cone_angle", cone * 0.5), ("cast_shadows", False),
                 ("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))):
        c.set_editor_property(k, v)
    lamp.set_actor_label(P + label)
    lamp.set_folder_path(FOLDER + "/Lights")
    LIGHTS[0] += 1


def point_light(label, x, y, z, cd, radius, color=(255, 196, 140)):
    if not light_ok():
        return
    lamp = EAS.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = lamp.point_light_component
    for k, v in (("intensity", cd), ("attenuation_radius", radius), ("cast_shadows", False),
                 ("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))):
        c.set_editor_property(k, v)
    lamp.set_actor_label(P + label)
    lamp.set_folder_path(FOLDER + "/Lights")
    LIGHTS[0] += 1


# ------------------------------------------------------------------ materials
def _asset(name, cls, factory):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path)
    if m is None:
        m = TOOLS.create_asset(name, ASSETS, cls, factory)
    if m is None:
        raise RuntimeError("could not create %s" % path)
    return m


def _const(m, prop, val, y):
    k = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -250, y)
    k.set_editor_property("r", float(val))
    MEL.connect_material_property(k, "", prop)


def make_flat(name, rgb, rough, metal=0.0, glow=0.0, spec=None):
    m = _asset(name, unreal.Material, unreal.MaterialFactoryNew())
    MEL.delete_all_material_expressions(m)
    c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    MEL.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    if glow:
        e = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 200)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * glow, rgb[1] * glow, rgb[2] * glow, 1.0))
        MEL.connect_material_property(e, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    _const(m, unreal.MaterialProperty.MP_ROUGHNESS, rough, 400)
    _const(m, unreal.MaterialProperty.MP_METALLIC, metal, 500)
    if spec is not None:
        _const(m, unreal.MaterialProperty.MP_SPECULAR, spec, 600)
    MEL.recompile_material(m)
    return m


def make_glass(name, rgb, lo, hi, rough=0.03, spec=0.9):
    """Two-sided translucent glass, Fresnel-weighted opacity (lo face-on, hi at grazing angles): job 46's glass."""
    m = _asset(name, unreal.Material, unreal.MaterialFactoryNew())
    MEL.delete_all_material_expressions(m)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    for prop, val in (("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                      ("screen_space_reflections", False), ("allow_front_layer_translucency", False)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log("%s: property %s not set (%s)" % (name, prop, e))
    c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    MEL.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    fr = MEL.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    a = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    a.set_editor_property("r", float(lo))
    b = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    b.set_editor_property("r", float(hi))
    lerp = MEL.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    MEL.connect_material_expressions(a, "", lerp, "A")
    MEL.connect_material_expressions(b, "", lerp, "B")
    MEL.connect_material_expressions(fr, "", lerp, "Alpha")
    MEL.connect_material_property(lerp, "", unreal.MaterialProperty.MP_OPACITY)
    _const(m, unreal.MaterialProperty.MP_ROUGHNESS, rough, 200)
    _const(m, unreal.MaterialProperty.MP_METALLIC, 0.0, 300)
    _const(m, unreal.MaterialProperty.MP_SPECULAR, spec, 100)
    MEL.recompile_material(m)
    return m


def make_skin(name, parent_path, scalars):
    """A child of one of job 12's curtain-wall instances with residential floor heights, forced one-sided."""
    parent = unreal.load_asset(parent_path)
    if parent is None:
        raise RuntimeError("missing curtain wall %s (job 12, should be on main)" % parent_path)
    mi = _asset(name, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", parent)
    for k, v in scalars.items():
        MEL.set_material_instance_scalar_parameter_value(mi, k, float(v))
    try:
        o = mi.get_editor_property("base_property_overrides")
        o.set_editor_property("override_two_sided", True)
        o.set_editor_property("two_sided", False)
        mi.set_editor_property("base_property_overrides", o)
    except Exception as e:  # noqa: BLE001
        log("%s: one-sided override not set (%s)" % (name, e))
    MEL.update_material_instance(mi)
    return mi


def load_assets():
    M, G, missing = {}, {}, []
    for key, path in EXISTING.items():
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        M[key] = a
    meshes = {"palm": PALM, "shrub": SHRUB}
    meshes.update(TREE_MESH)
    for kind in KINDS:
        for part in ("Body", "Glass", "Trim"):
            meshes["car_%s_%s" % (part.lower(), kind)] = "%sSM_Traf_%s_%s" % (TR, part, kind)
    for w in ("std", "lux"):
        meshes["car_tyre_" + w] = TR + "SM_Traf_Tyre_" + w
        meshes["car_rim_" + w] = TR + "SM_Traf_Rim_" + w
    for name, _w in PAINT_STD + PAINT_LUX:
        M["paint_" + name] = unreal.load_asset(TR + "M_Traf_Paint_" + name)
        if M["paint_" + name] is None:
            missing.append(TR + "M_Traf_Paint_" + name)
    for key, path in meshes.items():
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        G[key] = a
    if missing:
        raise RuntimeError("missing assets (should be on main): " + ", ".join(missing))
    # residential glass: floor-to-ceiling panels on every 3.15 m floor, lit flats at night, some blinds drawn
    res = {"FloorH": FH, "PanelW": 150.0, "SpandH": 0.0, "LitWindows": 0.72, "LitDens": 0.26, "BlindFrac": 0.24}
    M["skin_res"] = make_skin("MI_Bxsb_Skin_Res", SKY_SILVER, res)
    M["skin_blue"] = make_skin("MI_Bxsb_Skin_Blue", SKY_FLAT, dict(res, PanelW=120.0))
    M["skin_silver"] = make_skin("MI_Bxsb_Skin_Silver", SKY_SILVER, dict(res, PanelW=150.0, LitDens=0.3))
    M["render"] = make_flat("M_Bxsb_RenderGrey", (0.50, 0.51, 0.52), 0.88)               # light-grey render
    M["railglass"] = make_glass("M_Bxsb_RailGlass", (0.52, 0.64, 0.64), 0.12, 0.78)      # low-iron balustrade glass
    M["shopglass"] = make_glass("M_Bxsb_ShopGlass", (0.20, 0.25, 0.26), 0.08, 0.80)      # clear shopfront glass
    M["glowball"] = make_flat("M_Bxsb_PendantGlow", (1.0, 0.86, 0.66), 0.4, glow=14.0)
    M["doorglow"] = make_flat("M_Bxsb_DoorLampGlow", (1.0, 0.90, 0.74), 0.4, glow=9.0)
    M["slat"] = make_flat("M_Bxsb_Slat", (0.40, 0.41, 0.42), 0.55)                       # pale grey composite, no wood
    M["poolfloor"] = make_flat("M_Bxsb_PoolFloor", (0.030, 0.034, 0.038), 0.6)           # dark slate pool floor
    M["water"] = make_flat("M_Bxsb_PoolWater", (0.012, 0.040, 0.052), 0.03, 0.0, spec=0.9)  # still, mirror-dark
    M["jet"] = make_flat("M_Bxsb_Jet", (0.80, 0.90, 0.96), 0.3, glow=2.2)                # lit water jets
    log("materials: %d existing loaded; made 3 curtain-wall children, render, 2 glasses, 6 flats in %s; %d meshes"
        % (len(EXISTING), ASSETS, len(G)))
    return M, G


# ------------------------------------------------------------------ the json (read defensively)
def _num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def _rect4(v):
    """A rectangle from [x0, x1, y0, y1], {x0, x1, y0, y1} or {rect: ...} (job 48's junctions); None when it is not
    one."""
    if isinstance(v, dict):
        v = v.get("rect") if "rect" in v and "x0" not in v else [v.get("x0"), v.get("x1"), v.get("y0"), v.get("y1")]
        if isinstance(v, dict):
            v = [v.get("x0"), v.get("x1"), v.get("y0"), v.get("y1")]
    if not isinstance(v, (list, tuple)) or len(v) != 4:
        return None
    r = [_num(a) for a in v]
    if any(a is None for a in r):
        return None
    x0, x1 = sorted(r[:2])
    y0, y1 = sorted(r[2:])
    if x1 - x0 < 1.0 or y1 - y0 < 1.0:
        return None
    return (x0, x1, y0, y1)


def _rects(v):
    """Every rectangle in v: one rectangle, or a list of them."""
    r = _rect4(v)
    if r is not None:
        return [r]
    out = []
    if isinstance(v, (list, tuple)):
        for a in v:
            r = _rect4(a)
            if r is not None:
                out.append(r)
    return out


def _street(s, i):
    """One street in either json form: job 42's (rect + carriageway) or job 45's (x0..y1 + carriageway_half)."""
    if not isinstance(s, dict):
        return None, "street %d is not an object" % i
    name = str(s.get("name") or "street%d" % i)
    r = _rect4(s.get("rect")) or _rect4(s)
    if r is None:
        return None, "street %s has no rectangle" % name
    ax = "y" if (r[3] - r[2]) >= (r[1] - r[0]) else "x"
    cw = _rect4(s.get("carriageway"))
    half = _num(s.get("carriageway_half"))
    if cw is None and half is not None and half > 0.0:
        if ax == "y":
            c = (r[0] + r[1]) / 2.0
            cw = (c - half, c + half, r[2], r[3])
        else:
            c = (r[2] + r[3]) / 2.0
            cw = (r[0], r[1], c - half, c + half)
    if cw is not None and (r[3] - r[2] >= r[1] - r[0]) != (cw[3] - cw[2] >= cw[1] - cw[0]):
        ax = "y" if (cw[3] - cw[2]) >= (cw[1] - cw[0]) else "x"
    if s.get("axis") in ("x", "y"):    # job 48 says which way each piece runs (a 20 m stub is wider than it is long)
        ax = s["axis"]
    kind = str(s.get("kind") or "")
    if "parking" in s or "parked" in s:
        park = bool(s.get("parking") or s.get("parked"))
    elif "parking" in kind:
        park = True
    else:              # job 48 marks none: its streets_note gives every 20 m carriageway a parking lane each side
        park = cw is not None and ((cw[1] - cw[0]) if ax == "y" else (cw[3] - cw[2])) >= PARK_CW_MIN
    ends = s.get("ends")    # job 48: what closes each end of the piece (J, E, edge, B), low end of the axis first
    ends = tuple(str(e) for e in ends) if isinstance(ends, (list, tuple)) and len(ends) == 2 else (None, None)
    return {"name": name, "kind": kind, "rect": r, "cw": cw, "axis": ax, "parking": park, "ends": ends}, None


def read_json():
    if not os.path.exists(BLOCKS_JSON):
        raise RuntimeError("bayx_south_blocks.json not found next to this script: job 48 (bayx_south_streets) must "
                           "run first and write it")
    with open(BLOCKS_JSON, "r", encoding="utf-8") as f:
        d = json.load(f)
    if not isinstance(d, dict):
        raise RuntimeError("bayx_south_blocks.json is not a json object")
    lv = d.get("levels") if isinstance(d.get("levels"), dict) else {}
    asphalt = _num(lv.get("asphalt_top"))
    walk = _num(lv.get("sidewalk_top"))
    lot = _num(lv.get("lot_top"))
    asphalt = asphalt if asphalt is not None else GZ + 0.7
    walk = walk if walk is not None else asphalt + 15.0
    lot = lot if lot is not None else walk - 0.5
    W = {"road_z": asphalt, "walk_z": walk, "lot_z": lot, "coping_z": _num(lv.get("coping_top")),
         "streets": [], "blocks": [], "walks": [], "lamps": [], "driveways": [], "skipped_blocks": []}
    for i, s in enumerate(d.get("streets") or []):
        st, why = _street(s, i)
        if st is None:
            log("  json: %s; skipped" % why)
            continue
        W["streets"].append(st)
    park_name = d.get("park_block")
    for i, b in enumerate(d.get("blocks") or []):
        if not isinstance(b, dict):
            W["skipped_blocks"].append(("block %d" % i, "not an object"))
            continue
        name = str(b.get("name") or "B%d" % i)
        r = _rect4(b)
        if r is None:
            r = _rect4(b.get("rect"))
        if r is None:
            W["skipped_blocks"].append((name, "no x0/x1/y0/y1 (or rect)"))
            continue
        use = str(b.get("use") or b.get("kind") or b.get("role") or "").lower()
        W["blocks"].append({"name": name, "rect": r, "z": _num(b.get("z")), "kind": use,
                            "faces": b.get("faces") if isinstance(b.get("faces"), dict) else {},
                            "park": use == "park" or (park_name is not None and str(park_name) == name)})
    for w in d.get("walks") or []:
        if isinstance(w, dict) and _rect4(w.get("rect")) is not None:
            W["walks"].append({"kind": str(w.get("kind") or ""), "rect": _rect4(w.get("rect"))})
    W["west_walk"] = _rects(d.get("west_walk") or [])     # job 48: the stretches of its west walk it laid
    for pr in d.get("promenades") or []:          # job 48: the 6 m promenade between a block and the channel
        if isinstance(pr, dict) and _rect4(pr.get("rect")) is not None:
            W["walks"].append({"kind": "waterfront promenade by block %s" % pr.get("block", "?"),
                               "rect": _rect4(pr.get("rect"))})
    wz = _num(lv.get("water"))
    if wz is not None and 0.5 < abs(wz - WATER_Z) <= 500.0:
        log("  json: water level %.1f, not %.1f as planned; this run tests water at %.1f" % (wz, WATER_Z, wz))
        globals()["WATER_Z"] = wz
    elif wz is not None and abs(wz - WATER_Z) > 500.0:
        log("  json: water level %.1f is more than 5 m off the plan's %.1f; ignored" % (wz, WATER_Z))
    W["junctions"] = _rects(d.get("junctions") or [])
    W["crossings"] = _rects(d.get("crossings") or [])
    for a in d.get("lamps") or []:
        if isinstance(a, (list, tuple)) and len(a) >= 2 and _num(a[0]) is not None and _num(a[1]) is not None:
            W["lamps"].append((_num(a[0]), _num(a[1]), str(a[2]) if len(a) > 2 else "street"))
        elif isinstance(a, dict) and _num(a.get("x")) is not None and _num(a.get("y")) is not None:
            W["lamps"].append((_num(a["x"]), _num(a["y"]), str(a.get("kind") or "street")))
    for dw in d.get("driveways") or []:
        if isinstance(dw, dict):
            W["driveways"].append(dict(dw))
    W["water"], W["banks"], W["lines"], W["bridges"] = channel_shapes(d)
    W["span_water"] = set(span_rects((d.get("channel") or {}).get("spans") if isinstance(d.get("channel"), dict)
                                     else None, SPAN_STEP))
    if not W["junctions"]:
        W["junctions"] = derived_junctions(W["streets"])
        if W["junctions"]:
            log("  json: no junctions given; %d derived where carriageways cross" % len(W["junctions"]))
    log("json (%s): %d streets, %d blocks (%d unreadable), %d walks, %d junctions, %d crossings, %d lamps, "
        "%d driveways; channel: %d water rects, %d bank rects, %d centre lines, %d bridges; asphalt z %.1f, "
        "sidewalk z %.1f, lot z %.1f"
        % (d.get("written_by") or d.get("job") or "?", len(W["streets"]), len(W["blocks"]),
           len(W["skipped_blocks"]), len(W["walks"]), len(W["junctions"]), len(W["crossings"]), len(W["lamps"]),
           len(W["driveways"]), len(W["water"]), len(W["banks"]), len(W["lines"]), len(W["bridges"]),
           W["road_z"], W["walk_z"], W["lot_z"]))
    for name, why in W["skipped_blocks"]:
        log("  block %s skipped: %s" % (name, why))
    if not W["blocks"]:
        raise RuntimeError("bayx_south_blocks.json holds no readable blocks")
    return W


def derived_junctions(streets):
    out = []
    for i, a in enumerate(streets):
        for b in streets[i + 1:]:
            if a["cw"] is None or b["cw"] is None or a["axis"] == b["axis"]:
                continue
            p, q = a["cw"], b["cw"]
            r = (max(p[0], q[0]), min(p[1], q[1]), max(p[2], q[2]), min(p[3], q[3]))
            if r[1] - r[0] > 1.0 and r[3] - r[2] > 1.0:
                out.append(r)
    return out


SPAN_STEP = 250.0          # job 48's scan step: each channel span is one 2.5 m row of wet samples


def span_rects(spans, step):
    """Job 48's channel spans ([y, x0, x1] per scan row, the row centred on y) as rectangles, rows with the same x0..x1
    one above the other merged into one. Wet there means open water or ground lowered below the lot (the banks' foot)."""
    rows = []
    for s in spans if isinstance(spans, (list, tuple)) else []:
        if isinstance(s, (list, tuple)) and len(s) >= 3:
            y, a, b = _num(s[0]), _num(s[1]), _num(s[2])
            if y is not None and a is not None and b is not None and abs(b - a) >= 1.0:
                rows.append((min(a, b), max(a, b), y))
    rows.sort()
    out = []
    for a, b, y in rows:
        last = out[-1] if out else None
        if last is not None and abs(last[0] - a) < 0.5 and abs(last[1] - b) < 0.5 and y - step / 2.0 <= last[3] + 0.5:
            last[3] = y + step / 2.0
        else:
            out.append([a, b, y - step / 2.0, y + step / 2.0])
    return [tuple(r) for r in out]


def channel_shapes(d):
    """Job 41's channel as job 48 describes it, in whatever form: under any of the keys channel, inlet, canal or water,
    rectangles (corridor, water_band, water, rect, rects), job 48's spans (one [y, x0, x1] per scan row), bank
    rectangles (banks, bank) and centre lines (centreline or centerline with a width); bridges under the same key or at
    the top level. Job 48's extent (the box round the whole channel) is not water and is not read."""
    water, banks, lines, bridges = [], [], [], []
    for key in ("channel", "inlet", "canal", "water"):
        c = d.get(key)
        if c is None:
            continue
        if isinstance(c, dict):
            for k in ("water_band", "water", "rect", "rects", "corridor", "band"):
                water += _rects(c.get(k))
            for k in ("banks", "bank"):
                banks += _rects(c.get(k))
            water += span_rects(c.get("spans"), _num(c.get("step")) or SPAN_STEP)
            for k in ("centreline", "centerline", "center_line", "centre_line", "line"):
                pts = c.get(k)
                wid = _num(c.get("width")) or _num(c.get("water_width")) or 9000.0
                if isinstance(pts, (list, tuple)):
                    pl = [(float(p[0]), float(p[1])) for p in pts
                          if isinstance(p, (list, tuple)) and len(p) >= 2 and _num(p[0]) is not None
                          and _num(p[1]) is not None]
                    if len(pl) >= 2:
                        lines.append((pl, wid / 2.0))
            bridges += _rects([b.get("rect") if isinstance(b, dict) and "rect" in b else b
                               for b in (c.get("bridges") or [])])
        else:
            water += _rects(c)
    bridges += _rects([b.get("rect") if isinstance(b, dict) and "rect" in b else b for b in (d.get("bridges") or [])])
    return water, banks, lines, bridges


# ------------------------------------------------------------------ keep-off ground: the channel, junctions, crossings
KEEP = []          # (what, rect): ground no street item goes on


def driveway_rects(W):
    """Job 48's vehicle crossovers: its form (the crossover's rect across the sidewalk) or job 42's (the kerb span on
    the named street)."""
    out = []
    for dw in W["driveways"]:
        q = _rect4(dw.get("rect"))
        if q is not None:
            out.append(q)
            continue
        st = next((s for s in W["streets"] if s["name"] == dw.get("street")), None)
        r = st["rect"] if st else None
        if r is None:
            continue
        if _num(dw.get("kerb_y")) is not None and _num(dw.get("x0")) is not None and _num(dw.get("x1")) is not None:
            k = float(dw["kerb_y"])
            y0, y1 = (r[2], k) if abs(k - r[2]) < abs(k - r[3]) else (k, r[3])
            out.append((float(dw["x0"]), float(dw["x1"]), y0, y1))
        elif _num(dw.get("kerb_x")) is not None and _num(dw.get("y0")) is not None and _num(dw.get("y1")) is not None:
            k = float(dw["kerb_x"])
            x0, x1 = (r[0], k) if abs(k - r[0]) < abs(k - r[1]) else (k, r[1])
            out.append((x0, x1, float(dw["y0"]), float(dw["y1"])))
    return out


def keep_off(W):
    KEEP[:] = [("junction", j) for j in W["junctions"]]
    KEEP.extend(("crossing", c) for c in W["crossings"])
    KEEP.extend(("driveway", r) for r in driveway_rects(W))
    KEEP.extend(("bridge", b) for b in W["bridges"])
    KEEP.extend(("channel water", r) for r in W["water"])
    KEEP.append(("River Walk ground west of x %.0f" % RW_X, (-1e7, RW_X, -1e7, 1e7)))
    log("keep off: %d junctions, %d crossings, %d driveways, %d bridges, %d water rects, and everything west of x %.0f"
        % (len(W["junctions"]), len(W["crossings"]), len(driveway_rects(W)), len(W["bridges"]), len(W["water"]),
           RW_X))


def kept(x0, x1, y0, y1):
    for what, k in KEEP:
        if x0 < k[1] and k[0] < x1 and y0 < k[3] and k[2] < y1:
            return what
    return None


def clear_ok(clear, x0, x1, y0, y1, z0, z1, margin=15.0, what=""):
    """Off the keep-off ground and clear in the Clearance."""
    k = kept(x0, x1, y0, y1)
    if k is not None:
        stat("kept_off")
        if STATS["kept_off"] <= 40:
            log("  skip %s: on the %s" % (what, k))
        return False
    return clear.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what=what)


def box_clear(clear, cx, cy, hx, hy, z0, z1, what, margin=15.0):
    return clear_ok(clear, cx - hx, cx + hx, cy - hy, cy + hy, z0, z1, margin=margin, what=what)


def box_claim(clear, cx, cy, hx, hy, z0, z1):
    clear.claim(cx - hx, cx + hx, cy - hy, cy + hy, z0, z1)


def _pt_rect_d(x, y, r):
    dx = max(r[0] - x, 0.0, x - r[1])
    dy = max(r[2] - y, 0.0, y - r[3])
    return math.hypot(dx, dy)


def channel_conflict(W, r, inlet_boxes):
    """Why rectangle r (a building footprint) is too near the channel by the json's shapes or job 41's actors, or
    None."""
    for q in W["water"]:
        pad_w = SPAN_PAD if q in W["span_water"] else (NAMED_BANK_PAD if W["banks"] else WATER_PAD)
        if overlaps(r, grow(q, pad_w), -1.0):
            return "within %.0f m of the channel water the json gives (%.0f..%.0f, %.0f..%.0f)" % (
                pad_w / 100.0, q[0], q[1], q[2], q[3])
    for q in W["banks"]:
        if overlaps(r, grow(q, NAMED_BANK_PAD), -1.0):
            return "on or within %.0f m of a channel bank the json gives" % (NAMED_BANK_PAD / 100.0)
    for pl, half in W["lines"]:
        for (ax, ay), (bx, by) in zip(pl, pl[1:]):
            n = max(1, int(math.hypot(bx - ax, by - ay) / 200.0))
            for i in range(n + 1):
                x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
                if _pt_rect_d(x, y, r) < half + WATER_PAD:
                    return "within %.0f m of the channel's centre line (half width %.0f m + %.0f m)" % (
                        (half + WATER_PAD) / 100.0, half / 100.0, WATER_PAD / 100.0)
    for label, q in inlet_boxes:
        if overlaps(r, grow(q, WATER_PAD), -1.0):
            return "within %.0f m of %s (job 41)" % (WATER_PAD / 100.0, label)
    return None


def inlet_actors():
    """Job 41's channel pieces in the level, by label (bay_inlet*, *inlet*, *channel*), as plan rectangles. One
    whose box covers more than half the lot (a landscape layer, say) tells nothing and is left out."""
    out = []
    lot_area = (LOT[1] - LOT[0]) * (LOT[3] - LOT[2])
    for a in EAS.get_all_level_actors():
        lb = a.get_actor_label()
        low = lb.lower()
        if lb.startswith(P) or not ("inlet" in low or "channel" in low):
            continue
        try:
            o, e = a.get_actor_bounds(False)
        except Exception:  # noqa: BLE001
            continue
        r = (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y)
        if r[1] - r[0] < 1.0 or r[3] - r[2] < 1.0 or not overlaps(r, LOT, 0.0):
            continue
        if (r[1] - r[0]) * (r[3] - r[2]) > 0.5 * lot_area:
            log("  %s covers most of the lot (%.0f..%.0f, %.0f..%.0f): not used as a keep-off" % (lb, *r))
            continue
        out.append((lb, r))
    if out:
        log("job 41 actors kept off: %s" % ", ".join(lb for lb, _r in out))
    return out


# ------------------------------------------------------------------ traces
_IGNORE = []


def hidden_actors():
    """Our own actors, and every actor whose meshes are all hidden (hidden towers keep their collision)."""
    out = []
    for a in EAS.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            out.append(a)
            continue
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


WATER_WORDS = ("water", "inlet", "ocean", "sea", "channel", "river", "lake")


def water_label(label):
    """A label naming water: one of WATER_WORDS as a whole word, or a word starting with one of the longer ones (job
    41's inletx_ prefix, waterbody...). Whole words only, so a seat or a seawall's coping is never taken for the sea."""
    for w in re.split(r"[^a-z]+", label.lower()):
        if w in WATER_WORDS or any(w.startswith(k) for k in WATER_WORDS if len(k) >= 5):
            return True
    return False


def trace_hit(x, y, z_from, z_to):
    """(z, wet) for the first visible thing between z_from and z_to at x, y, skipping our own, hidden and HLOD actors;
    (None, False) on no hit. The landscape counts (job 41 lowers it for the channel). wet: the hit is at the bay's
    level (within 8 cm) on a water actor (a Water* class, or a label that says water, inlet, ocean, sea, channel,
    river or lake), so ground that happens to sit at that level is never taken for water."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ignore = list(_IGNORE)
    for _ in range(12):
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, z_from), unreal.Vector(x, y, z_to),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, False
        t = h.to_tuple()
        if not t[0]:
            return None, False
        a = t[9] if len(t) > 9 else None
        if a is not None and "HLOD" in a.get_actor_label():
            ignore.append(a)
            continue
        z = t[5].z
        wet = False
        if abs(z - WATER_Z) <= 8.0:
            if a is None:
                wet = True
            else:
                try:
                    cls = a.get_class().get_name().lower()
                except Exception:  # noqa: BLE001
                    cls = ""
                wet = "water" in cls or water_label(a.get_actor_label())
        return z, wet
    return None, False


def trace_z(x, y, z_from, z_to):
    return trace_hit(x, y, z_from, z_to)[0]


def surface(x, y, ref, up=120.0, down=150.0):
    """The paved surface at x, y near the expected level ref; None over water (the bay's level, -37.5 m, is within
    reach of a trace from the street level, -37.8 m)."""
    z, wet = trace_hit(x, y, ref + up, ref - down)
    return None if wet else z


def footing(x, y, hx, hy, g, what, tol=6.0):
    """True when the ground under all four corners of the box (x +- hx, y +- hy) is within tol of g and not water,
    so a bench or a shelter never hangs over a bank, a kerb or the channel."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            z = surface(x + sx * hx, y + sy * hy, g, 40.0, 40.0)
            if z is None or abs(z - g) > tol:
                stat("off_footing")
                if STATS["off_footing"] <= 30:
                    log("  skip %s: ground under a corner is %s" % (
                        what, "missing or water" if z is None else "%.0f cm off" % (z - g)))
                return False
    return True


def measure_ground(r, ref):
    """The lot top under rectangle r: 3 x 3 traces from 20 m above the expected level. Returns (top, low, why); top is
    None when the ground is missing, at the water or steeper than GROUND_SPREAD."""
    zs, wets = [], 0
    for i in range(3):
        for j in range(3):
            x = r[0] + (r[1] - r[0]) * (0.05 + 0.45 * i)
            y = r[2] + (r[3] - r[2]) * (0.05 + 0.45 * j)
            z, wet = trace_hit(x, y, ref + 2000.0, ref - 1500.0)
            zs.append(z)
            wets += wet
    if any(z is None for z in zs):
        return None, None, "no ground under %d of 9 traces" % sum(1 for z in zs if z is None)
    lo, hi = min(zs), max(zs)
    if wets:                    # the bay's level (-37.5 m) sits above the lot top (-38.0 m)
        return None, None, "water (z %.1f) under %d of 9 traces" % (WATER_Z, wets)
    if hi - lo > GROUND_SPREAD:
        return None, None, "ground spread %.1f cm (z %.1f..%.1f), steeper than %.0f cm" % (hi - lo, lo, hi,
                                                                                            GROUND_SPREAD)
    if abs(hi - ref) > 40.0:
        log("  note: traced lot top z %.1f is %.1f cm off the json's %.1f; building on the trace" % (hi, hi - ref, ref))
    return hi, lo, "lot top z %.1f (spread %.1f cm)" % (hi, hi - lo)


def probe_banks(r, gz, pad=BANK_PAD, floor=None):
    """Why rectangle r is on or near the channel by the trace, or None: samples every 6 m or less over r grown by pad;
    any sample with no ground, with water, or with ground more than BANK_DROP below the lot top (or below `floor`, the
    street level, when that is lower) is a bank."""
    low = gz if floor is None else min(gz, floor)
    q = grow(r, pad)
    nx = max(2, int(math.ceil((q[1] - q[0]) / 600.0)) + 1)
    ny = max(2, int(math.ceil((q[3] - q[2]) / 600.0)) + 1)
    for i in range(nx):
        for j in range(ny):
            x = q[0] + (q[1] - q[0]) * i / (nx - 1)
            y = q[2] + (q[3] - q[2]) * j / (ny - 1)
            z, wet = trace_hit(x, y, gz + 1500.0, gz - 3000.0)
            if z is None:
                return "no ground at %.0f,%.0f within %.0f m (open channel?)" % (x, y, pad / 100.0)
            if wet:
                return "water at %.0f,%.0f within %.0f m" % (x, y, pad / 100.0)
            if z < low - BANK_DROP:
                return "ground drops %.0f cm at %.0f,%.0f within %.0f m (a bank)" % (gz - z, x, y, pad / 100.0)
    return None


# ------------------------------------------------------------------ faces of a building
class Face:
    """One side of an axis-aligned rectangle. `along` runs a0..a1 on the face, `out` is the distance outward from the
    face line F. name in E, N, W, S."""

    def __init__(self, name, r, sd=None):
        self.name = name
        self.sd = sd or dict.fromkeys("ENWS", SHOP_D)     # shop depth behind each face of the building
        if name == "E":
            self.ax, self.n, self.F, self.a0, self.a1, self.yaw = "y", (1, 0), r[1], r[2], r[3], 0.0
        elif name == "W":
            self.ax, self.n, self.F, self.a0, self.a1, self.yaw = "y", (-1, 0), r[0], r[2], r[3], 180.0
        elif name == "N":
            self.ax, self.n, self.F, self.a0, self.a1, self.yaw = "x", (0, 1), r[3], r[0], r[1], 90.0
        else:
            self.ax, self.n, self.F, self.a0, self.a1, self.yaw = "x", (0, -1), r[2], r[0], r[1], 270.0

    def pt(self, a, o):
        if self.ax == "x":
            return a, self.F + o * self.n[1]
        return self.F + o * self.n[0], a

    def rect(self, s0, s1, o0, o1):
        (xa, ya), (xb, yb) = self.pt(s0, o0), self.pt(s1, o1)
        return (min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb))


FACES = ("S", "E", "N", "W")
# a face's end (0: a0, 1: a1) and the face that shares that corner, with its end
ADJ = {("N", 0): ("W", 1), ("N", 1): ("E", 1), ("S", 0): ("W", 0), ("S", 1): ("E", 0),
       ("W", 1): ("N", 0), ("E", 1): ("N", 1), ("W", 0): ("S", 0), ("E", 0): ("S", 1)}


def edge_of(r, fn):
    return {"E": r[1], "W": r[0], "N": r[3], "S": r[2]}[fn]


def exposure(b, blds, r1):
    """Each face of building b as spans (s0, s1, kind) along it: kind street (on the block's building line), court
    (open, facing the courtyard or a gap) or covered (against a neighbour). Open slivers under 1.5 m count as
    covered."""
    br = b["rect"]
    out = {}
    for fn in FACES:
        f = Face(fn, br)
        covers = []
        for o in blds:
            if o is b:
                continue
            q = o["rect"]
            touch = {"N": abs(q[2] - br[3]) < 1.0, "S": abs(q[3] - br[2]) < 1.0,
                     "E": abs(q[0] - br[1]) < 1.0, "W": abs(q[1] - br[0]) < 1.0}[fn]
            if not touch:
                continue
            c0, c1 = ((q[0], q[1]) if f.ax == "x" else (q[2], q[3]))
            c0, c1 = max(c0, f.a0), min(c1, f.a1)
            if c1 - c0 > 1.0:
                covers.append((c0, c1))
        open_kind = "street" if abs(f.F - edge_of(r1, fn)) < 1.0 else "court"
        spans, pos = [], f.a0
        for c0, c1 in sorted(covers):
            if c0 > pos:
                spans.append([pos, c0, open_kind])
            spans.append([max(c0, pos), c1, "covered"])
            pos = max(pos, c1)
        if pos < f.a1:
            spans.append([pos, f.a1, open_kind])
        for sp in spans:
            if sp[2] != "covered" and sp[1] - sp[0] < 150.0:
                sp[2] = "covered"
        merged = []
        for sp in spans:
            if merged and merged[-1][2] == sp[2]:
                merged[-1][1] = sp[1]
            elif sp[1] - sp[0] > 0.5:
                merged.append(sp)
        out[fn] = [tuple(sp) for sp in merged]
    return out


def corner_kind(exp, fn, end, ground=False):
    """The kind of the corner at end `end` of face fn: corner (both faces open there; on the ground floor both must
    be street), edge (this face open, the other covered or not a street on the ground floor) or None (covered)."""
    sp = exp[fn][0] if end == 0 else exp[fn][-1]
    if sp[2] == "covered":
        return None
    afn, aend = ADJ[(fn, end)]
    asp = exp[afn][0] if aend == 0 else exp[afn][-1]
    if asp[2] == "covered":
        return "edge"
    if ground and (sp[2] != "street" or asp[2] != "street"):
        return "edge"
    return "corner"


def span_ends(exp, fn, i, ground=False):
    spans = exp[fn]
    e0 = corner_kind(exp, fn, 0, ground) if i == 0 else "edge"
    e1 = corner_kind(exp, fn, 1, ground) if i == len(spans) - 1 else "edge"
    return e0, e1


# ------------------------------------------------------------------ the blocks
def plan_blocks(W):
    out = []
    for b in sorted(W["blocks"], key=lambda q: q["name"]):
        r = b["rect"]
        if r[1] <= RW_X + 1.0:
            log("block %s skipped: west of x %.0f, River Walk ground" % (b["name"], RW_X))
            continue
        if r[0] < RW_X:
            log("block %s: cut back from x %.0f to x %.0f (the River Walk owns the west)" % (b["name"], r[0], RW_X))
            r = (RW_X, r[1], r[2], r[3])
        if not overlaps(r, LOT, -1.0):
            log("block %s: outside bay_ground_south east of the River Walk (%.0f..%.0f, %.0f..%.0f); built if its "
                "ground traces" % (b["name"], r[0], r[1], r[2], r[3]))
        if min(r[1] - r[0], r[3] - r[2]) < MIN_DEPTH + 2 * INSET:
            log("block %s skipped: %.0f x %.0f m is too small for a building 3 m inside its line"
                % (b["name"], (r[1] - r[0]) / 100.0, (r[3] - r[2]) / 100.0))
            continue
        out.append(dict(b, rect=r))
    return out


def water_frontage(W, b):
    """How much water lies round block b: by the json's shapes when it gives them (inverse distance), else by traces on
    a ring 25 m outside the block every 10 m."""
    r = b["rect"]
    if W["water"] or W["lines"]:
        d = min([math.hypot(max(q[0] - r[1], r[0] - q[1], 0.0), max(q[2] - r[3], r[2] - q[3], 0.0))
                 for q in W["water"]] +
                [min(_pt_rect_d(x, y, r) for x, y in pl) for pl, _h in W["lines"]])
        return 1e6 / (1000.0 + d)
    q = grow(r, 2500.0)
    n = 0
    for fn in FACES:
        f = Face(fn, q)
        k = max(2, int((f.a1 - f.a0) / 1000.0))
        for i in range(k + 1):
            x, y = f.pt(f.a0 + (f.a1 - f.a0) * i / k, 0.0)
            z, wet = trace_hit(x, y, W["lot_z"] + 1500.0, W["lot_z"] - 3000.0)
            n += z is None or wet
    return float(n)


def park_candidates(W, blocks):
    """Blocks to try for the park, best first: the one the json names; else blocks 26 m or more across, the one with
    the most water frontage first when one stands out, else the one nearest the lot's middle first. The next is
    tried only when the ground of the one before it will not take the park."""
    named = [b for b in blocks if b["park"]]
    big = [b for b in blocks if min(b["rect"][1] - b["rect"][0], b["rect"][3] - b["rect"][2]) >= 2600.0]

    def edge(q):                                  # job 48's shore strips and narrow plots go after its full blocks
        return 1 if q.get("kind") in ("strip", "narrow") else 0
    if named:
        log("park block: %s first (the json names it)" % named[0]["name"])
        return [named[0]] + sorted((b for b in big if b is not named[0]), key=lambda q: (edge(q), q["name"]))
    if not big:
        log("no block is big enough for the park (26 m across); no park")
        return []
    cx, cy = (max(RW_X, LOT[0]) + LOT[1]) / 2.0, (LOT[2] + LOT[3]) / 2.0

    def mid_d(q):
        return math.hypot((q["rect"][0] + q["rect"][1]) / 2 - cx, (q["rect"][2] + q["rect"][3]) / 2 - cy)
    scored = sorted(((water_frontage(W, b), b["name"], b) for b in big), key=lambda t: (edge(t[2]), -t[0], t[1]))
    if scored[0][0] > 0.0 and (len(scored) == 1 or edge(scored[1][2]) > edge(scored[0][2])
                                or scored[0][0] > scored[1][0]):
        log("park block: %s first (most water frontage)" % scored[0][1])
        return [t[2] for t in scored]
    order = sorted(big, key=lambda q: (edge(q), mid_d(q), q["name"]))
    log("park block: %s first (nearest the lot's middle; no water frontage stands out)" % order[0]["name"])
    return order


def split_bar(br, ax, rng):
    lo, hi = (br[0], br[1]) if ax == "x" else (br[2], br[3])
    ln = hi - lo
    n = max(1, int(round(ln / SEG_W)))
    while n > 1 and ln / n < MIN_W:
        n -= 1
    ws = [rng.uniform(0.8, 1.2) for _ in range(n)]
    cuts, acc = [lo], lo
    for wv in ws[:-1]:
        acc += ln * wv / sum(ws)
        cuts.append(round(acc / 10.0) * 10.0)
    cuts.append(hi)
    if any(b - a < MIN_W for a, b in zip(cuts, cuts[1:])):
        cuts = [lo + ln * i / n for i in range(n + 1)]
    return [(a, b, br[2], br[3]) if ax == "x" else (br[0], br[1], a, b) for a, b in zip(cuts, cuts[1:])]


def layout(r1, rng, front=None):
    """Bars of buildings inside the building line r1: (kind, building rects, courtyard rect or None), or None when r1
    is too small. A block too narrow for two bars round a 12 m court gets one bar, up to 22 m deep; deeper than that,
    a 16 m bar along the `front` side (N, S, E or W) and a garden behind it."""
    x0, x1, y0, y1 = r1
    w, h = x1 - x0, y1 - y0
    short = min(w, h)
    if short >= 2 * DEPTH + COURT_MIN:
        D = DEPTH            # a pinwheel of four bars, so every bar ends square against the next
        bars = [((x0, x1 - D, y1 - D, y1), "x"), ((x1 - D, x1, y0 + D, y1), "y"),
                ((x0 + D, x1, y0, y0 + D), "x"), ((x0, x0 + D, y0, y1 - D), "y")]
        return "perimeter block", [r for br, ax in bars for r in split_bar(br, ax, rng)], (x0 + D, x1 - D, y0 + D,
                                                                                         y1 - D)
    if short >= 2 * MIN_DEPTH + COURT_MIN:
        D = min(DEPTH, (short - COURT_MIN) / 2.0)
        if w >= h:
            bars, court = [((x0, x1, y1 - D, y1), "x"), ((x0, x1, y0, y0 + D), "x")], (x0, x1, y0 + D, y1 - D)
        else:
            bars, court = [((x0, x0 + D, y0, y1), "y"), ((x1 - D, x1, y0, y1), "y")], (x0 + D, x1 - D, y0, y1)
        return "two bars", [r for br, ax in bars for r in split_bar(br, ax, rng)], court
    if short < MIN_DEPTH:          # job 48's narrow plots (20 m) take one 14 m bar inside their 3 m insets
        return None
    ax = "x" if w >= h else "y"
    if short <= 2200.0:
        return "one bar", split_bar(r1, ax, rng), None
    D = 1600.0
    if ax == "x":
        side = front if front in ("N", "S") else "N"
        bar = (x0, x1, y1 - D, y1) if side == "N" else (x0, x1, y0, y0 + D)
        court = (x0, x1, y0, y1 - D) if side == "N" else (x0, x1, y0 + D, y1)
    else:
        side = front if front in ("E", "W") else "E"
        bar = (x1 - D, x1, y0, y1) if side == "E" else (x0, x0 + D, y0, y1)
        court = (x0, x1 - D, y0, y1) if side == "E" else (x0 + D, x1, y0, y1)
    return "one bar with a garden behind", split_bar(bar, ax, rng), court


def touching(a, b):
    """Rectangles a and b share an edge (not just a corner)."""
    ox = min(a[1], b[1]) - max(a[0], b[0])
    oy = min(a[3], b[3]) - max(a[2], b[2])
    return (abs(ox) < 1.0 and oy > 1.0) or (abs(oy) < 1.0 and ox > 1.0)


def assign(blds, r1, rng, names):
    """Storeys, facade and name for each building: corner buildings 11-14 storeys, the rest 6-10; touching neighbours
    never share a height or a facade."""
    for b in blds:
        exp = exposure(b, blds, r1)
        b["corner"] = any(corner_kind(exp, fn, e, ground=True) == "corner" for fn in FACES for e in (0, 1)
                          if exp[fn] and exp[fn][0 if e == 0 else -1][2] == "street")
    for i, b in enumerate(blds):
        nb = [o for o in blds[:i] if touching(o["rect"], b["rect"])]
        lo, hi = (11, STOREYS[1]) if b["corner"] else (STOREYS[0], 10)
        n = rng.randint(lo, hi)
        for _ in range(20):
            if all(o["storeys"] != n for o in nb):
                break
            n = rng.randint(lo, hi)
        b["storeys"] = n
        taken = {o["facade"] for o in nb}
        k0 = rng.randrange(len(FACADE_ORDER))
        b["facade"] = next(FACADE_ORDER[(k0 + k) % len(FACADE_ORDER)] for k in range(len(FACADE_ORDER))
                           if FACADE_ORDER[(k0 + k) % len(FACADE_ORDER)] not in taken or k == len(FACADE_ORDER) - 1)
        b["name"] = names[0][names[1] % len(names[0])]
        names[1] += 1


# ------------------------------------------------------------------ the lit ground floor (job 46's shop and lobby parts)
def storefront(B, M, f, g0, g1, gz, door):
    """Glass, mullions, transom and riser from g0 to g1 (the faces of the piers or corner columns either side)."""
    if g1 - g0 < 40.0:
        return
    top = gz + H1 - PLATE_T
    B.rbox("gf_riser", M["limestone"], f.rect(g0, g1, -10.0, 5.0), gz, gz + 12.0)
    B.rbox("gf_glass", M["shopglass"], f.rect(g0, g1, -2.0, 0.0), gz + 12.0, top, shadow=False)
    n = max(1, int(round((g1 - g0) / 150.0)))
    for i in range(1, n):
        s = g0 + (g1 - g0) * i / n
        B.rbox("gf_mullion", M["black"], f.rect(s - 3.0, s + 3.0, 0.0, 6.0), gz + 12.0, top)
    B.rbox("gf_transom", M["black"], f.rect(g0, g1, 0.5, 5.5), gz + 380.0, gz + 388.0)
    if door and n >= 2:
        dc = g0 + (g1 - g0) * (n // 2) / n
        B.rbox("gf_handle", M["steel"], f.rect(dc + 20.0, dc + 23.0, 6.0, 10.0), gz + 90.0, gz + 210.0)
        for z in (gz + 100.0, gz + 197.0):        # the bar's two stays, back to the glass
            B.rbox("gf_handle_stay", M["steel"], f.rect(dc + 20.5, dc + 22.5, 0.0, 6.0), z, z + 3.0)


def shop_interior(B, M, f, s0, s1, gz, kind):
    """The lit room behind a bay: floor, lit ceiling panel and the fit-out."""
    top = gz + H1 - PLATE_T
    depth = f.sd[f.name]
    B.rbox("gf_shopfloor", M["floor"], f.rect(s0, s1, -depth, -2.0), gz, gz + 10.0)
    B.rbox("gf_ceiling", M["ceiling"], f.rect(s0 + 30.0, s1 - 30.0, -depth + 30.0, -40.0), top - 3.0, top - 1.0,
           shadow=False)
    mid = (s0 + s1) / 2.0
    if kind == "shop":
        B.rbox("gf_counter", M["white"], f.rect(mid - 90.0, mid + 90.0, -depth + 40.0, -depth + 100.0),
               gz + 10.0, gz + 105.0)
        B.rbox("gf_counter_glow", M["warm"], f.rect(mid - 88.0, mid + 88.0, -depth + 100.0, -depth + 101.5),
               gz + 14.0, gz + 18.0, shadow=False)
        for d in (-0.25, 0.25):
            px = mid + d * (s1 - s0)
            B.rbox("gf_plinth", M["limestone"], f.rect(px - 55.0, px + 55.0, -300.0, -245.0), gz + 10.0, gz + 88.0)
    else:   # lobby: black marble feature wall, a white desk with a light line, a cluster of lit pendants
        B.rbox("lobby_wall", M["marble"], f.rect(s0 + 40.0, s1 - 40.0, -depth, -depth + 4.0), gz + 10.0, top - 5.0)
        B.rbox("lobby_desk", M["white"], f.rect(mid - 130.0, mid + 130.0, -depth + 170.0, -depth + 245.0),
               gz + 10.0, gz + 108.0)
        B.rbox("lobby_desk_glow", M["warm"], f.rect(mid - 126.0, mid + 126.0, -depth + 245.0, -depth + 246.5),
               gz + 16.0, gz + 20.0, shadow=False)
        for i in range(5):
            t = 2.0 * math.pi * i / 5.0
            x, y = f.pt(mid + 90.0 * math.cos(t), -depth / 2.0 + 70.0 * math.sin(t))
            zb = gz + 330.0 + 22.0 * (i % 3)
            B.box("lobby_pendant_wire", M["black"], x - 0.4, x + 0.4, y - 0.4, y + 0.4, zb + 14.0, top - 3.0,
                  shadow=False)
            B.sphere("lobby_pendant", M["glowball"], x, y, zb, 14.0, shadow=False)


def lobby_front(B, M, f, l0, l1, gz, name, label):
    """Double glass doors with sidelights, a steel frame, and a white canopy with a light line and the building's name.
    l0..l1 are the pier centres either side."""
    top = gz + H1 - PLATE_T
    mid = (l0 + l1) / 2.0
    g0, g1 = l0 + 30.0, l1 - 30.0
    dw = 105.0                                   # each door leaf
    B.rbox("gf_riser", M["limestone"], f.rect(g0, mid - dw - 6.0, -10.0, 5.0), gz, gz + 12.0)
    B.rbox("gf_riser", M["limestone"], f.rect(mid + dw + 6.0, g1, -10.0, 5.0), gz, gz + 12.0)
    B.rbox("gf_glass", M["shopglass"], f.rect(g0, mid - dw - 6.0, -2.0, 0.0), gz + 12.0, top, shadow=False)
    B.rbox("gf_glass", M["shopglass"], f.rect(mid + dw + 6.0, g1, -2.0, 0.0), gz + 12.0, top, shadow=False)
    B.rbox("gf_glass", M["shopglass"], f.rect(mid - dw - 6.0, mid + dw + 6.0, -2.0, 0.0), gz + 262.0, top,
           shadow=False)
    for s in (mid - dw - 6.0, mid, mid + dw + 6.0):           # frame posts and the meeting stile
        B.rbox("lobby_frame", M["steel"], f.rect(s - 3.0, s + 3.0, -6.0, 8.0), gz + 1.0, gz + 262.0)
    B.rbox("lobby_frame", M["steel"], f.rect(mid - dw - 9.0, mid + dw + 9.0, -6.0, 8.0), gz + 250.0, gz + 262.0)
    for sg in (-1.0, 1.0):                                    # the two door leaves: glass in a slim steel stile
        a, b = (mid - dw - 3.0, mid - 3.0) if sg < 0 else (mid + 3.0, mid + dw + 3.0)
        B.rbox("lobby_door_glass", M["shopglass"], f.rect(a, b, -1.0, 1.0), gz + 2.0, gz + 249.0, shadow=False)
        B.rbox("lobby_door_rail", M["steel"], f.rect(a, b, -1.5, 1.5), gz + 2.0, gz + 14.0)
        hx = mid + sg * 14.0
        B.rbox("lobby_door_pull", M["steel"], f.rect(hx - 1.5, hx + 1.5, 3.0, 7.0), gz + 85.0, gz + 195.0)
        for z in (gz + 95.0, gz + 182.0):
            B.rbox("lobby_door_pull_stay", M["steel"], f.rect(hx - 1.0, hx + 1.0, 1.0, 3.0), z, z + 3.0)
    for s in (g0 + (mid - dw - 6.0 - g0) / 2.0, mid + dw + 6.0 + (g1 - mid - dw - 6.0) / 2.0):
        B.rbox("lobby_frame", M["steel"], f.rect(s - 2.5, s + 2.5, 0.0, 10.0), gz + 12.0, top)
    # canopy: a white plate 2.5 m out over the forecourt (it stops 50 cm short of the block line), a light line under
    # its front edge
    B.rbox("lobby_canopy", M["white"], f.rect(l0 - 80.0, l1 + 80.0, 0.5, 250.0), gz + 430.0, gz + 455.0)
    B.rbox("lobby_canopy_glow", M["warm"], f.rect(l0 - 70.0, l1 + 70.0, 205.0, 218.0), gz + 428.5, gz + 430.0,
           shadow=False)
    tx, ty = f.pt(mid, 250.6)
    text(label + "_canopy", name, tx, ty, gz + 442.5, f.yaw, 16.0)
    tx, ty = f.pt(mid, 25.6)
    text(label + "_fascia", name, tx, ty, top + PLATE_T / 2.0, f.yaw, 34.0)


def shop_name(i):
    """An invented shop name, different for each of the first 570 shops: one of 30 first words with one of 19 trades
    (30 and 19 share no factor, so the pairs repeat only after 570)."""
    return "%s %s" % (SHOP_FIRST[i % len(SHOP_FIRST)], SHOP_KIND[i % len(SHOP_KIND)])


def street_run(B, M, b, f, s0, s1, e0, e1, gz, want_lobby, shop_i, cafes):
    """One street face of the ground floor: corner columns or end piers, a lobby in the middle if wanted, shop bays
    with piers and party walls between them, an invented name over every shop."""
    top = gz + H1 - PLATE_T
    start = (s0 + CORNER, True) if e0 == "corner" else (s0 + 30.0, False)    # (stop, is a corner column face)
    end = (s1 - CORNER, True) if e1 == "corner" else (s1 - 30.0, False)
    lob = None
    if want_lobby:
        m = (start[0] + end[0]) / 2.0
        lob = (m - LOBBY_W / 2.0, m + LOBBY_W / 2.0)
        spans = [(start[0], lob[0]), (lob[1], end[0])]
        if min(b_ - a_ for a_, b_ in spans) < 400.0:
            lob, spans = None, [(start[0], end[0])]
    else:
        spans = [(start[0], end[0])]
    stops = []
    for a_, b_ in spans:
        k = max(1, int(round((b_ - a_) / BAY)))
        stops += [a_ + (b_ - a_) * i / k for i in range(k + 1)]
    stops = sorted(set(round(s, 2) for s in stops))
    col = {start[0]: start[1], end[0]: end[1]}
    for s in stops:                                       # piers (none on a corner column's face)
        if col.get(s):
            continue
        B.rbox("gf_pier", M["limestone"], f.rect(s - 30.0, s + 30.0, -60.0, 30.0), gz, top)
        if s not in (start[0], end[0]):
            B.rbox("gf_partywall", M["white"], f.rect(s - 6.0, s + 6.0, -f.sd[f.name], -60.0), gz + 10.0, top)
    for a_, b_ in zip(stops, stops[1:]):
        g0 = a_ if col.get(a_) else a_ + 30.0
        g1 = b_ if col.get(b_) else b_ - 30.0
        if lob is not None and abs(a_ - lob[0]) < 1.0 and abs(b_ - lob[1]) < 1.0:
            lobby_front(B, M, f, a_, b_, gz, b["name"], b["label"])
            shop_interior(B, M, f, a_, b_, gz, "lobby")
            b["lobby"] = (f, a_, b_)
            continue
        storefront(B, M, f, g0, g1, gz, door=True)
        r0 = f.a0 + 2.0 if (col.get(a_) and f.ax == "x") else a_
        r1 = f.a1 - 2.0 if (col.get(b_) and f.ax == "x") else b_
        if f.ax == "y":                                    # rooms on E/W faces stop short of the corner shop round it
            if col.get(a_):
                r0 = s0 + f.sd["S"]
            if col.get(b_):
                r1 = s1 - f.sd["N"]
        if r1 - r0 >= 150.0:
            shop_interior(B, M, f, r0, r1, gz, "shop")
        if g1 - g0 >= 450.0:
            nm = shop_name(shop_i)
            shop_i += 1
            tx, ty = f.pt((g0 + g1) / 2.0, 25.6)
            text("%s_shop%02d" % (b["label"], shop_i), nm, tx, ty, top + PLATE_T / 2.0, f.yaw, 28.0)
            B.rbox("gf_shopfront_glow", M["warm"], f.rect(g0 + 10.0, g1 - 10.0, 8.0, 16.0), top - 1.5, top,
                   shadow=False)
            stat("shops")
            if any(w in nm for w in CAFE_WORDS) and not b.get("cafe"):
                b["cafe"] = True
                cafes.append((f, g0, g1, gz, nm))
    return shop_i


def court_base(B, M, f, s0, s1, cut0, cut1, gz):
    """A courtyard face of the ground floor: a limestone base with lit residents' doors."""
    top = gz + H1 - PLATE_T
    a0, a1 = s0 + cut0, s1 - cut1
    if a1 - a0 < 50.0:
        return
    B.rbox("gf_courtwall", M["limestone"], f.rect(a0, a1, -30.0, 0.0), gz, top)
    n = max(1, int((a1 - a0) / 1500.0))
    for i in range(n):
        d = a0 + (a1 - a0) * (i + 0.5) / n
        if d - 70.0 < a0 or d + 70.0 > a1:
            continue
        B.rbox("gf_courtdoor", M["shopglass"], f.rect(d - 55.0, d + 55.0, 0.0, 1.5), gz + 3.0, gz + 235.0,
               shadow=False)
        for s in (d - 57.5, d + 57.5):
            B.rbox("gf_courtdoor_frame", M["black"], f.rect(s - 2.5, s + 2.5, 0.0, 4.0), gz + 1.0, gz + 241.0)
        B.rbox("gf_courtdoor_frame", M["black"], f.rect(d - 60.0, d + 60.0, 0.0, 4.0), gz + 235.0, gz + 241.0)
        B.rbox("gf_courtdoor_lamp", M["doorglow"], f.rect(d - 9.0, d + 9.0, 0.0, 8.0), gz + 262.0, gz + 274.0,
               shadow=False)


def ground_floor(B, M, b, exp, gz, shop_i, cafes):
    br = b["rect"]
    top = gz + H1 - PLATE_T
    has_street = {fn: any(k == "street" for _s0, _s1, k in exp[fn]) for fn in FACES}
    sd = {fn: SHOP_D for fn in FACES}       # shops on both long faces of a bar under 12.2 m deep meet back to back
    for a, b_, span in (("W", "E", br[1] - br[0]), ("S", "N", br[3] - br[2])):
        if has_street[a] and has_street[b_] and span < 2.0 * SHOP_D + BACK_WALL:
            sd[a] = sd[b_] = (span - BACK_WALL) / 2.0
    core = (br[0] + (sd["W"] if has_street["W"] else 30.0), br[1] - (sd["E"] if has_street["E"] else 30.0),
            br[2] + (sd["S"] if has_street["S"] else 30.0), br[3] - (sd["N"] if has_street["N"] else 30.0))
    if core[1] - core[0] > 10.0 and core[3] - core[2] > 10.0:
        B.rbox("gf_core", M["white"], core, gz, top)     # back of house: its faces are the shops' back walls
    for (fn, e), (cx, cy) in (((("N", 0), (br[0], br[3]))), (("N", 1), (br[1], br[3])), (("S", 0), (br[0], br[2])),
                              (("S", 1), (br[1], br[2]))):
        if corner_kind(exp, fn, e, ground=True) == "corner":
            sx = -1.0 if cx == br[0] else 1.0
            sy = -1.0 if cy == br[2] else 1.0
            B.box("gf_column", M["limestone"], cx - sx * CORNER, cx + sx * 30.0, cy - sy * CORNER, cy + sy * 30.0,
                  gz, top)
    cand = [(s1 - s0, fn, i) for fn in FACES for i, (s0, s1, k) in enumerate(exp[fn]) if k == "street"]
    lob = max(cand) if cand else None
    for fn in FACES:
        f = Face(fn, br, sd)
        for i, (s0, s1, k) in enumerate(exp[fn]):
            if k == "covered":
                continue
            e0, e1 = span_ends(exp, fn, i, ground=True)
            if k == "street":
                want = lob is not None and lob[1] == fn and lob[2] == i and s1 - s0 >= LOBBY_W + 900.0
                shop_i = street_run(B, M, b, f, s0, s1, e0, e1, gz, want, shop_i, cafes)
                continue
            # a courtyard base stops short where it meets a street face's end pier or another base round the corner
            cuts = []
            for end in (0, 1):
                if (end == 0 and i != 0) or (end == 1 and i != len(exp[fn]) - 1):
                    cuts.append(0.0)
                    continue
                afn, aend = ADJ[(fn, end)]
                asp = exp[afn][0] if aend == 0 else exp[afn][-1]
                cuts.append(60.0 if asp[2] == "street" else (30.0 if (asp[2] == "court" and f.ax == "y") else 0.0))
            court_base(B, M, f, s0, s1, cuts[0], cuts[1], gz)
    B.rbox("gf_plate", M["limestone"], br, top, gz + H1)
    for fn in FACES:
        f = Face(fn, br)
        for i, (s0, s1, k) in enumerate(exp[fn]):
            if k != "street":
                continue
            e0, e1 = span_ends(exp, fn, i, ground=True)
            a0 = s0 - (25.0 if (f.ax == "x" and e0 == "corner") else 0.0)
            a1 = s1 + (25.0 if (f.ax == "x" and e1 == "corner") else 0.0)
            B.rbox("gf_fascia", M["limestone"], f.rect(a0, a1, 0.0, 25.0), top, gz + H1)
    return shop_i


# ------------------------------------------------------------------ the residential floors
def facade_span(B, M, T, f, s0, s1, e0, e1, kind, zb, top, n):
    """Bands, piers, balconies, rails and frames on one open span of one face, floors zb..top."""
    inset = T["inset"]
    bm, bo, bz0, bz1 = T["band"]
    pm, po, pw, psp = T["pier"]
    xf = f.ax == "x"
    a0 = s0 - (bo if (xf and e0 == "corner") else 0.0) + (inset if (not xf and e0 == "corner") else 0.0)
    a1 = s1 + (bo if (xf and e1 == "corner") else 0.0) - (inset if (not xf and e1 == "corner") else 0.0)
    for k in range(1, n - 1):
        z = zb + k * FH
        B.rbox("fa_band", M[bm], f.rect(a0, a1, -inset, bo), z + bz0, z + bz1)
    if T.get("cornice"):
        c0 = s0 - (45.0 if (xf and e0 == "corner") else 0.0) + (inset if (not xf and e0 == "corner") else 0.0)
        c1 = s1 + (45.0 if (xf and e1 == "corner") else 0.0) - (inset if (not xf and e1 == "corner") else 0.0)
        B.rbox("fa_cornice", M[bm], f.rect(c0, c1, -inset, 45.0), top - 60.0, top)
    lo = s0 + (pw / 2.0 if e0 == "edge" else inset / 2.0)
    hi = s1 - (pw / 2.0 if e1 == "edge" else inset / 2.0)
    m = max(1, int(round((hi - lo) / psp)))
    pos = [lo + (hi - lo) * j / m for j in range(m + 1)]
    for j, p in enumerate(pos):
        if (j == 0 and e0 == "corner") or (j == m and e1 == "corner"):
            continue                                   # the corner pier stands there
        B.rbox("fa_pier", M[pm], f.rect(p - pw / 2.0, p + pw / 2.0, -inset, po), zb, top)
    for j in range(m):
        oL = s0 + inset if (j == 0 and e0 == "corner") else pos[j] + pw / 2.0
        oR = s1 - inset if (j == m - 1 and e1 == "corner") else pos[j + 1] - pw / 2.0
        if oR - oL < 60.0:
            continue
        mid = (oL + oR) / 2.0
        for k in range(0, n - 1):
            zf = zb + k * FH
            if T.get("balcony") and oR - oL >= 250.0 and j % 2 == (0 if kind == "street" else 1):
                z0 = zf if k == 0 else zf + 2.0
                B.rbox("fa_balcony", M["white"], f.rect(oL - 2.0, oR + 2.0, 0.0, 160.0), z0, zf + 22.0)
                B.rbox("fa_balcony_glass", M["railglass"], f.rect(oL, oR, 148.0, 150.0), zf + 22.0,
                       zf + 22.0 + RAIL_H - 4.0, shadow=False)
                B.rbox("fa_balcony_cap", M["steel"], f.rect(oL - 1.0, oR + 1.0, 146.5, 151.5), zf + 18.0 + RAIL_H,
                       zf + 22.0 + RAIL_H)
                for sa, sb in ((oL + 0.5, oL + 2.5), (oR - 2.5, oR - 0.5)):
                    B.rbox("fa_balcony_glass", M["railglass"], f.rect(sa, sb, po + 1.0, 146.5), zf + 22.0,
                           zf + 22.0 + RAIL_H - 4.0, shadow=False)
                B.rbox("fa_balcony_glow", M["warm"], f.rect(oL + 20.0, oR - 20.0, 138.0, 146.0), z0 - 1.5, z0,
                       shadow=False)
                stat("balconies")
            if T.get("juliet") and k >= 1 and (j + k) % 2 == 0:
                d0 = bo + 2.0
                zr = zf + max(bz1, 0.0)
                for zz, hh in ((zr + 96.0, 4.0), (zr + 50.0, 2.5), (zr + 6.0, 3.0)):
                    B.rbox("fa_juliet", M["black"], f.rect(oL + 4.0, oR - 4.0, d0, d0 + 3.0), zz, zz + hh)
                for sa in (oL + 4.0, oR - 7.0):
                    B.rbox("fa_juliet", M["black"], f.rect(sa, sa + 3.0, d0, d0 + 3.0), zr, zr + 100.0)
            if T.get("frames"):
                B.rbox("fa_frame", M["black"], f.rect(oL, oR, -inset, -inset + 7.0), zf + bz1, zf + bz1 + 6.0)
                B.rbox("fa_frame", M["black"], f.rect(oL, oR, -inset, -inset + 7.0), zf + FH + bz0 - 6.0, zf + FH + bz0)
                B.rbox("fa_frame", M["black"], f.rect(mid - 2.5, mid + 2.5, -inset, -inset + 6.0), zf + bz1 + 6.0,
                       zf + FH + bz0 - 6.0)


def body(B, M, b, exp, gz):
    """The residential floors: the glass body, the facade on every open span, blank walls on party spans, corner
    piers. Returns the roof level."""
    T = FACADES[b["facade"]]
    br = b["rect"]
    n = b["storeys"]
    zb = gz + H1
    top = zb + (n - 1) * FH
    inset = T["inset"]
    pm, po = T["pier"][0], T["pier"][1]
    skin_box(b["label"] + "_glass", M[T["skin"]], grow(br, -inset), zb - 0.5, top)
    for fn in FACES:
        f = Face(fn, br)
        spans = exp[fn]
        for i, (s0, s1, k) in enumerate(spans):
            if k == "covered":
                a0, a1 = s0, s1
                for end in (0, 1):
                    if (end == 0 and i == 0) or (end == 1 and i == len(spans) - 1):
                        afn, aend = ADJ[(fn, end)]
                        asp = exp[afn][0] if aend == 0 else exp[afn][-1]
                        if asp[2] == "covered":
                            d = 20.0 if f.ax == "y" else 0.0   # E/W stops short where the N/S one runs on round it
                        else:              # the face round the corner is open: end 2 cm behind its line (inside
                            d = 2.0        # its ground floor's wall), not flush with its walls and plate
                        if end == 0:
                            a0 += d
                        else:
                            a1 -= d
                B.rbox("fa_partywall", M[T["wall"]], f.rect(a0, a1, -20.0, 0.0), gz, top)
                continue
            e0, e1 = span_ends(exp, fn, i)
            facade_span(B, M, T, f, s0, s1, e0, e1, k, zb, top, n)
    for (fn, e), (cx, cy) in (((("N", 0), (br[0], br[3]))), (("N", 1), (br[1], br[3])), (("S", 0), (br[0], br[2])),
                              (("S", 1), (br[1], br[2]))):
        if corner_kind(exp, fn, e) == "corner":
            sx = -1.0 if cx == br[0] else 1.0
            sy = -1.0 if cy == br[2] else 1.0
            B.box("fa_corner", M[pm], cx - sx * inset, cx + sx * po, cy - sy * inset, cy + sy * po, zb, top)
    stat("storeys", n)
    return top


def roof(B, M, b, top):
    T = FACADES[b["facade"]]
    br = b["rect"]
    wall = M[T["wall"]]
    for fn in ("N", "S"):
        f = Face(fn, br)
        B.rbox("roof_parapet", wall, f.rect(f.a0, f.a1, -25.0, 0.0), top, top + 110.0)
        B.rbox("roof_coping", M["lightmetal"], f.rect(f.a0 - 2.0, f.a1 + 2.0, -27.0, 2.0), top + 110.0, top + 114.0)
    for fn in ("E", "W"):
        f = Face(fn, br)
        B.rbox("roof_parapet", wall, f.rect(f.a0 + 25.0, f.a1 - 25.0, -25.0, 0.0), top, top + 110.0)
        B.rbox("roof_coping", M["lightmetal"], f.rect(f.a0 + 27.0, f.a1 - 27.0, -27.0, 2.0), top + 110.0, top + 114.0)
    B.rbox("roof_membrane", M["membrane"], grow(br, -25.0), top, top + 4.0)
    w, h = br[1] - br[0], br[3] - br[2]
    if b["storeys"] < 8 or min(w, h) < 900.0:
        return top + 114.0
    cx, cy = (br[0] + br[1]) / 2.0, (br[2] + br[3]) / 2.0
    pw_, pd_ = min(700.0, 0.4 * w), min(480.0, 0.4 * h)
    pr = (cx - pw_ / 2.0, cx + pw_ / 2.0, cy - pd_ / 2.0, cy + pd_ / 2.0)
    B.rbox("roof_plant", M["white"], pr, top + 4.0, top + 324.0)
    B.rbox("roof_plant_cap", M["lightmetal"], grow(pr, 6.0), top + 324.0, top + 330.0)
    for fn in FACES:                                   # louvre panels on every face of the plant room
        f = Face(fn, pr)
        if f.a1 - f.a0 > 260.0:
            B.rbox("roof_louvre", M["grille"], f.rect(f.a0 + 60.0, f.a1 - 60.0, 0.0, 3.0), top + 60.0, top + 270.0)
    ux = pr[1] + 120.0 if br[1] - pr[1] > 300.0 else pr[0] - 230.0
    for k in range(3):                                 # condenser units in a row beside the plant room
        uy = cy - 150.0 + 150.0 * k
        if not (br[2] + 80.0 < uy - 50.0 and uy + 50.0 < br[3] - 80.0):
            continue
        B.box("roof_condenser", M["lightmetal"], ux, ux + 110.0, uy - 45.0, uy + 45.0, top + 4.0, top + 120.0)
        B.cyl("roof_condenser_fan", M["grille"], ux + 55.0, uy, top + 120.0, top + 122.0, 34.0)
    return top + 330.0


def projections(b, exp, gz, top):
    """The boxes a building fills beyond its footprint: canopies, fascias and balconies over the forecourt (from 3 m
    up) and courtyard balconies (from the first floor)."""
    out = []
    T = FACADES[b["facade"]]
    for fn in FACES:
        f = Face(fn, b["rect"])
        for i, (s0, s1, k) in enumerate(exp[fn]):
            if k == "street":     # run on 50 cm round a corner for the cornices and bands that wrap it
                e0, e1 = span_ends(exp, fn, i)
                out.append((f.rect(s0 - (50.0 if e0 == "corner" else 0.0), s1 + (50.0 if e1 == "corner" else 0.0),
                                   0.0, 260.0), gz + 300.0, top))
            elif k == "court":
                out.append((f.rect(s0, s1, 0.0, 165.0 if T.get("balcony") else max(T["pier"][1], 45.0)),
                            gz + H1 - 5.0, top))
    return out


# ------------------------------------------------------------------ small street and garden pieces
def bench(B, M, clear, x, y, g, yaw, tag):
    """Job 44's bench facing yaw: pale composite slats on a black sled frame."""
    hx, hy = (35.0, 100.0) if abs(math.cos(math.radians(yaw))) > 0.5 else (100.0, 35.0)
    if not box_clear(clear, x, y, hx, hy, g + 1.0, g + 90.0, "bench %s" % tag):
        return False
    if not footing(x, y, hx - 5.0, hy - 5.0, g, "bench %s" % tag):
        return False
    f = Frame(B, x, y, g, yaw)
    for dx in (-18.0, -9.0, 0.0, 9.0, 18.0):                        # five seat slats
        f.box("bench_slat", M["slat"], dx, 0.0, 45.0, 7.5, 186.0, 2.4)
    for z in (60.0, 70.0, 80.0):                                    # three back slats, leaning back
        f.box("bench_slat", M["slat"], -25.4 - 0.176 * (z - 62.0), 0.0, z, 2.2, 186.0, 7.0, pitch=10.0)
    for sy in (-84.0, 84.0):                                        # sled frames
        f.box("bench_frame", M["black"], 20.0, sy, 21.5, 3.0, 4.0, 43.0)
        f.box("bench_frame", M["black"], -20.0, sy, 21.5, 3.0, 4.0, 43.0)
        f.box("bench_frame", M["black"], -28.0, sy, 62.0, 3.0, 3.5, 36.0, pitch=10.0)
        f.box("bench_frame", M["black"], -3.0, sy, 42.3, 56.0, 3.0, 3.0)
        f.box("bench_frame", M["black"], -2.0, sy, 63.0, 52.0, 3.0, 2.5)
        f.box("bench_frame", M["black"], 23.5, sy, 53.6, 2.5, 4.0, 19.6)
    f.box("bench_frame", M["black"], -20.0, 0.0, 8.0, 2.0, 166.0, 2.0)
    box_claim(clear, x, y, hx, hy, g, g + 90.0)
    stat("benches")
    return True


def litter_bin(B, M, clear, x, y, g, tag):
    if g is None or not box_clear(clear, x, y, 26.0, 26.0, g + 1.0, g + 100.0, "bin %s" % tag):
        return False
    if not footing(x, y, 24.0, 24.0, g, "bin %s" % tag):
        return False
    B.cyl("bin_base", M["black"], x, y, g, g + 4.0, 24.0)
    B.cyl("bin_body", M["steel"], x, y, g + 4.0, g + 88.0, 23.0)
    B.cyl("bin_band", M["black"], x, y, g + 70.0, g + 74.0, 23.6)
    B.cyl("bin_lid", M["black"], x, y, g + 88.0, g + 94.0, 24.5)
    B.cyl("bin_mouth", M["darkmetal"], x, y, g + 94.0, g + 95.0, 12.0)
    box_claim(clear, x, y, 26.0, 26.0, g, g + 100.0)
    stat("bins")
    return True


def bollard(B, M, clear, x, y, g, tag):
    """A low garden light: a dark steel post with a glowing cap."""
    if not box_clear(clear, x, y, 12.0, 12.0, g + 1.0, g + 95.0, "bollard %s" % tag, margin=8.0):
        return False
    B.cyl("bollard_post", M["darkmetal"], x, y, g, g + 78.0, 9.0)
    B.cyl("bollard_cap", M["capglow"], x, y, g + 78.0, g + 88.0, 8.5, shadow=False)
    B.cyl("bollard_lid", M["darkmetal"], x, y, g + 88.0, g + 92.0, 9.5)
    box_claim(clear, x, y, 12.0, 12.0, g, g + 95.0)
    stat("bollards")
    return True


def cafe_table(B, M, cx, cy, g, along, rng):
    """Job 44's bistro table: a chair at each end along the front, a candle and a 1.8 m cream parasol. On the ground
    it takes 2.0 m along by 0.8 m across."""
    B.cyl("cafe_table_base", M["darkmetal"], cx, cy, g + 0.5, g + 2.5, 23.0)
    B.cyl("cafe_table_stem", M["darkmetal"], cx, cy, g + 2.5, g + 72.0, 3.0)
    B.cyl("cafe_table_top", M["tabletop"], cx, cy, g + 72.0, g + 75.0, 37.0)
    kx, ky = to_world(cx, cy, along, 0.0, 16.0)
    B.cyl("cafe_candle_cup", M["shelter_glass"], kx, ky, g + 75.0, g + 81.0, 3.2, shadow=False)
    B.sphere("cafe_candle", M["candle"], kx, ky, g + 78.5, 1.8, shadow=False)
    ends = (0.0, 180.0) if rng.random() < 0.8 else (rng.choice((0.0, 180.0)),)
    for a in ends:
        a = along + a + rng.uniform(-6.0, 6.0)
        px, py = cx + 60.0 * math.cos(math.radians(a)), cy + 60.0 * math.sin(math.radians(a))
        cf = Frame(B, px, py, g + 0.5, a + 180.0)
        cf.box("cafe_chair_seat", M["slat"], 0.0, 0.0, 45.0, 40.0, 40.0, 3.0)
        cf.box("cafe_chair_back", M["slat"], -19.5, 0.0, 66.0, 2.5, 40.0, 30.0, pitch=8.0)
        for sx in (-17.0, 17.0):
            for sy in (-17.0, 17.0):
                cf.box("cafe_chair_leg", M["black"], sx, sy, 21.75, 2.4, 2.4, 43.5)
        for sy in (-18.5, 18.5):
            cf.box("cafe_chair_back_post", M["black"], -19.0, sy, 66.0, 2.4, 2.4, 40.0, pitch=8.0)
        stat("cafe_chairs")
    B.cyl("parasol_base", M["darkmetal"], cx, cy, g + 75.0, g + 77.0, 6.0)
    B.cyl("parasol_pole", M["darkmetal"], cx, cy, g + 77.0, g + 252.0, 2.2)
    for p in range(12):
        ay = p * 30.0
        px, py = to_world(cx, cy, ay, 44.0, 0.0)
        B.add("parasol_panel", CUBE, M["umbrella"], xform(px, py, g + 246.0 - 44.0 * math.sin(math.radians(16.0)),
                                                           ay, 0.92, 0.48, 0.02, pitch=-16.0), True)
    B.sphere("parasol_finial", M["darkmetal"], cx, cy, g + 254.0, 3.5)
    stat("cafe_tables")


# ------------------------------------------------------------------ trees: a copy of out_park.build_tree (job 9)
def _add(p, v, k=1.0):
    return (p[0] + v[0] * k, p[1] + v[1] * k, p[2] + v[2] * k)


def _lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t)


def chain(B, key, mesh, pts, r0, rho, mat):
    """Limb pieces through pts, radius shrinking by rho per piece, each run 3 % past its end so the joints close."""
    r = r0
    for i in range(len(pts) - 1):
        p0, p1 = pts[i], pts[i + 1]
        B.tseg(key, mesh, mat, p0, _lerp(p0, p1, 1.03), r)
        r *= rho


def build_tree(B, M, G, x, y, g, rng, sp, H):
    """out_park.build_tree (job 9), unchanged in shape: root flare, forked leaning trunk, scaffold limbs with sub-limbs
    and twigs, leaf clusters on the twigs and through the crown. No mulch disc (job 9's mulch is brown). Returns the
    number of leaf clusters."""
    R = H * sp["crown"] * rng.uniform(0.92, 1.08)
    Rz = H * sp["rz"]
    zc = g + H - Rz
    az = rng.uniform(0.0, 2.0 * math.pi)
    fork_h = H * rng.uniform(*sp["fork"])
    lean = fork_h * math.tan(math.radians(rng.uniform(0.8, 3.2)))
    F = (x + math.cos(az) * lean, y + math.sin(az) * lean, g + fork_h)
    cx, cy = F[0], F[1]
    rb = H * 0.0215 * rng.uniform(0.86, 1.14)
    kb = sp["bark"]
    bark = M[kb]
    B.tseg("tree_flare_" + kb, G["flare"], bark, (x, y, g - 10.0), (x, y, g + 60.0), rb * 0.98)
    mid = (x + (F[0] - x) * 0.5 + rng.uniform(-1, 1) * H * 0.008, y + (F[1] - y) * 0.5 + rng.uniform(-1, 1) * H * 0.008,
           g + fork_h * 0.5)
    chain(B, "tree_trunk_" + kb, G["trunk"], [(x, y, g + 55.0), mid, F], rb, RHO_TRUNK, bark)
    r_fork = rb * RHO_TRUNK ** 2
    clusters = []

    def clamp_in(p):
        q = ((p[0] - cx) / R, (p[1] - cy) / R, (p[2] - zc) / Rz)
        d = math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2])
        if d <= 0.95:
            return p
        f = 0.95 / d
        return (cx + q[0] * f * R, cy + q[1] * f * R, zc + q[2] * f * Rz)

    ns = rng.randint(*sp["scaf"])
    a0 = rng.uniform(0.0, 2.0 * math.pi)
    for i in range(ns):
        a = a0 + 2.0 * math.pi * i / ns + rng.uniform(-0.4, 0.4)
        h = rng.uniform(0.55, 0.9)
        tz = zc + Rz * rng.uniform(0.0, 0.85) * math.sqrt(max(0.05, 1.0 - h * h))
        tip = (cx + math.cos(a) * R * h, cy + math.sin(a) * R * h, tz)
        ln = math.sqrt((tip[0] - F[0]) ** 2 + (tip[1] - F[1]) ** 2 + (tip[2] - F[2]) ** 2)
        p1 = _add(_lerp(F, tip, 0.38), (rng.uniform(-1, 1) * ln * 0.07, rng.uniform(-1, 1) * ln * 0.07, ln * 0.06))
        p2 = _add(_lerp(F, tip, 0.72), (rng.uniform(-1, 1) * ln * 0.06, rng.uniform(-1, 1) * ln * 0.06, ln * 0.02))
        pts = [F, p1, p2, tip]
        rs = max(r_fork * rng.uniform(0.62, 0.78), 3.0)
        chain(B, "tree_limb_" + kb, G["limb"], pts, rs, RHO_LIMB, bark)
        clusters.append((tip[0], tip[1], tip[2] + 10.0, rng.uniform(1.0, 1.3)))
        for _s in range(rng.randint(2, 4)):
            t = rng.uniform(0.45, 0.85)
            seg_i = min(2, int(t * 3.0))
            st = _lerp(pts[seg_i], pts[seg_i + 1], t * 3.0 - seg_i)
            out = (st[0] - cx, st[1] - cy, 0.0)
            ol = math.hypot(out[0], out[1]) or 1.0
            rd = (rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.7)
            rl = math.sqrt(rd[0] ** 2 + rd[1] ** 2 + rd[2] ** 2) or 1.0
            ln2 = rng.uniform(0.22, 0.4) * R
            d = (out[0] / ol * 0.6 + rd[0] / rl * 0.8, out[1] / ol * 0.6 + rd[1] / rl * 0.8, rd[2] / rl * 0.8 + 0.1)
            dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) or 1.0
            end = clamp_in(_add(st, d, ln2 / dl))
            m1 = _add(_lerp(st, end, 0.5), (rng.uniform(-1, 1) * ln2 * 0.1, rng.uniform(-1, 1) * ln2 * 0.1, ln2 * 0.05))
            rr = max(rs * (RHO_LIMB ** (seg_i + 1)) * 0.6, 2.4)
            chain(B, "tree_limb_" + kb, G["limb"], [st, m1, end], rr, RHO_LIMB, bark)
            for _k in range(rng.randint(1, 2)):
                tl = rng.uniform(45.0, 90.0)
                td = (rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.5)
                tdl = math.sqrt(td[0] ** 2 + td[1] ** 2 + td[2] ** 2) or 1.0
                te = clamp_in(_add(end, td, tl / tdl))
                chain(B, "tree_limb_" + kb, G["limb"], [end, te], max(rr * 0.5, 1.8), RHO_LIMB, bark)
                clusters.append((te[0], te[1], te[2] + 8.0, rng.uniform(0.85, 1.2)))
    guard = 0
    while len(clusters) < sp["n"] and guard < 4000:
        guard += 1
        d = (rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))
        dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
        if dl < 1e-3:
            continue
        rf = rng.uniform(0.62, 1.0) ** 0.35
        p = (cx + d[0] / dl * R * rf, cy + d[1] / dl * R * rf, zc + d[2] / dl * Rz * rf)
        if p[2] < zc - Rz * 0.55 and rng.random() < 0.8:
            continue
        clusters.append((p[0], p[1], p[2], rng.uniform(1.0, 1.5)))
    sz = math.sqrt(H / 900.0)
    for (px, py, pz, s) in clusters:
        s = s * sz
        tag = "A" if rng.random() < 0.5 else "B"
        lk = sp["leaf"]
        if "alt" in sp and rng.random() < sp["alt_share"]:
            lk = sp["alt"]
        B.add("tree_leaf_%s_%s" % (lk, tag), G["leaf" + tag], M["leaf_" + lk],
              xform(px, py, pz, rng.uniform(0.0, 360.0), s, s * rng.uniform(0.9, 1.1), s * rng.uniform(0.62, 0.86),
                    pitch=rng.uniform(-22.0, 22.0), roll=rng.uniform(-22.0, 22.0)))
    return len(clusters)


def plant_tree(B, M, G, clear, x, y, g, rng, spname, what):
    """A tree of species spname with its foot at x, y, g, if its trunk and its whole crown are clear (kept off the
    keep-off ground too). Only the trunk is claimed, so crowns may overhang paths and lawns."""
    sp = SPECIES[spname]
    H = rng.uniform(*sp["H"])
    R = H * sp["crown"] * 1.08 + H * 0.025          # widest crown plus the trunk's lean
    zb = g + H * (1.0 - 2.0 * sp["rz"]) - 20.0
    if not box_clear(clear, x, y, 30.0, 30.0, g + 1.0, zb, "%s trunk" % what, margin=10.0):
        return False
    if not box_clear(clear, x, y, R, R, zb, g + H + 30.0, "%s crown" % what, margin=10.0):
        return False
    n = build_tree(B, M, G, x, y, g, rng, sp, H)
    box_claim(clear, x, y, 22.0, 22.0, g, g + H * sp["fork"][1])
    stat("trees_" + spname)
    stat("leaf_clusters", n)
    return True


# ------------------------------------------------------------------ lawns and paving
def sub_rect(q, p):
    """Rectangle q minus rectangle p, as up to four rectangles."""
    if not overlaps(q, p, -0.5):
        return [q]
    out = []
    if p[0] > q[0]:
        out.append((q[0], p[0], q[2], q[3]))
    if p[1] < q[1]:
        out.append((p[1], q[1], q[2], q[3]))
    mx0, mx1 = max(q[0], p[0]), min(q[1], p[1])
    if p[2] > q[2]:
        out.append((mx0, mx1, q[2], p[2]))
    if p[3] < q[3]:
        out.append((mx0, mx1, p[3], q[3]))
    return [r for r in out if r[1] - r[0] > 1.0 and r[3] - r[2] > 1.0]


def pave(B, M, key, mat, r, ztop, zlo):
    B.rbox(key, M[mat], r, zlo - 3.0, ztop)


def lawn_beds(B, M, beds, gz, zlo):
    """Lawns in stone kerbs: grass to gz + 0.9 and a 16 cm kerb round each bed, inside it, except where the bed meets
    another bed of the same lawn. N/S kerbs top out at gz + 6.0, E/W kerbs at gz + 5.4 and stop at the N/S ones."""
    for r in beds:
        B.rbox("lawn", M["grass"], r, zlo - 3.0, gz + 0.9)
        kerbed = {}
        for fn in FACES:
            f = Face(fn, r)
            cuts = []
            for o in beds:
                if o is r:
                    continue
                touch = {"N": abs(o[2] - r[3]) < 1.0, "S": abs(o[3] - r[2]) < 1.0,
                         "E": abs(o[0] - r[1]) < 1.0, "W": abs(o[1] - r[0]) < 1.0}[fn]
                if touch:
                    c0, c1 = (o[0], o[1]) if f.ax == "x" else (o[2], o[3])
                    cuts.append((c0, c1, 0.0))
            kerbed[fn] = cut_out(f.a0, f.a1, cuts)
        for fn in FACES:
            f = Face(fn, r)
            for s0, s1 in kerbed[fn]:
                if f.ax == "y":     # stop short of an N/S kerb that reaches this corner
                    if s0 <= r[2] + 1.0 and any(a <= (r[0] if fn == "W" else r[1]) + 1.0 and
                                                b >= (r[0] if fn == "W" else r[1]) - 1.0 for a, b in kerbed["S"]):
                        s0 += KW
                    if s1 >= r[3] - 1.0 and any(a <= (r[0] if fn == "W" else r[1]) + 1.0 and
                                                b >= (r[0] if fn == "W" else r[1]) - 1.0 for a, b in kerbed["N"]):
                        s1 -= KW
                if s1 - s0 < 2.0:
                    continue
                B.rbox("lawn_kerb", M["kerb"], f.rect(s0, s1, -KW, 0.0), zlo - 3.0,
                       gz + (6.0 if f.ax == "x" else 5.4))
        stat("lawn_m2", int((r[1] - r[0]) * (r[3] - r[2]) / 10000.0))


def open_edges(W, r):
    """Strips EDGE_W wide inside block r's line wherever job 48 laid nothing beyond it (no street, junction, walk,
    west walk or promenade): its granite lot edge, or its bare lot side, faces open ground there, and job 49's paving
    stops behind it instead of ending flush with it."""
    beyond = ([s["rect"] for s in W["streets"]] + list(W["junctions"]) + [w["rect"] for w in W["walks"]]
              + W.get("west_walk", []))
    out = []
    for fn in FACES:
        f = Face(fn, r)
        cuts = []
        for q in beyond:
            touch = {"N": abs(q[2] - r[3]) < 1.0, "S": abs(q[3] - r[2]) < 1.0,
                     "E": abs(q[0] - r[1]) < 1.0, "W": abs(q[1] - r[0]) < 1.0}[fn]
            if touch:
                cuts.append(((q[0], q[1]) if f.ax == "x" else (q[2], q[3])) + (0.0,))
        out += [f.rect(a0, a1, -EDGE_W, 0.0) for a0, a1 in cut_out(f.a0, f.a1, cuts) if a1 - a0 > 1.0]
    return out


# ------------------------------------------------------------------ forecourts, lobby planters, cafes
def forecourt(B, M, b, exp, gz, zlo, edges):
    """Granite pavers over the 3 m between the building line and the block line, in front of every street span; at a
    street corner the N/S face's strip runs on over the corner square. They stop behind job 48's granite edge
    (edges) where open ground lies beyond the block line."""
    for fn in FACES:
        f = Face(fn, b["rect"])
        for i, (s0, s1, k) in enumerate(exp[fn]):
            if k != "street":
                continue
            e0, e1 = span_ends(exp, fn, i, ground=True)
            a0 = s0 - (INSET if (f.ax == "x" and e0 == "corner") else 0.0)
            a1 = s1 + (INSET if (f.ax == "x" and e1 == "corner") else 0.0)
            for r in subtract_all([f.rect(a0, a1, 0.0, INSET)], edges):
                B.rbox("forecourt_pavers", M["pavers"], r, zlo - 3.0, gz + 1.5)
            stat("forecourt_m", int((a1 - a0) / 100.0))


def lobby_planters(B, M, G, clear, b, gz):
    """A stone planter with strap-leaf shrubs either side of the lobby doors, in front of the sidelights."""
    if not b.get("lobby"):
        return
    f, l0, l1 = b["lobby"]
    for s in (l0 + 95.0, l1 - 95.0):
        r = f.rect(s - 55.0, s + 55.0, 50.0, 112.0)
        if not clear_ok(clear, r[0], r[1], r[2], r[3], gz + 2.0, gz + 120.0, margin=3.0,
                        what="planter at %s" % b["name"]):
            continue
        B.rbox("planter_body", M["planter"], r, gz + 1.5, gz + 52.0)
        B.rbox("planter_rim", M["planter"], grow(r, 1.0), gz + 52.0, gz + 56.0)
        B.rbox("planter_soil", M["soil"], grow(r, -6.0), gz + 52.0, gz + 54.0)
        for k, d in enumerate((-26.0, 26.0)):
            px, py = f.pt(s + d, 81.0)
            B.mesh("planter_shrub", G["shrub"], px, py, gz + 54.0, (s * 0.7 + k * 131.0) % 360.0, 0.72)
        clear.claim(r[0], r[1], r[2], r[3], gz, gz + 120.0)
        stat("planters")


def shop_cafe(B, M, clear, c, rng):
    """Bistro tables in the forecourt in front of a cafe, bakery, deli or wine bar, under its fascia: the sidewalk
    keeps its walking lane."""
    f, g0, g1, gz, nm = c
    along = 0.0 if f.ax == "x" else 90.0
    hx, hy = (100.0, 92.0) if f.ax == "x" else (92.0, 100.0)
    mid, placed = (g0 + g1) / 2.0, 0
    for ds in (-170.0, 170.0):
        s = mid + ds
        if s - 100.0 < g0 - 40.0 or s + 100.0 > g1 + 40.0:
            continue
        cx, cy = f.pt(s, 150.0)
        if not box_clear(clear, cx, cy, hx, hy, gz + 3.0, gz + 258.0, "cafe table at %s %+.0f" % (nm, ds), 6.0):
            continue
        cafe_table(B, M, cx, cy, gz + 1.5, along, rng)
        box_claim(clear, cx, cy, hx, hy, gz, gz + 258.0)
        placed += 1
    if placed:
        stat("cafes")
    return placed


# ------------------------------------------------------------------ a residential block
def roof_top(b, gz):
    br = b["rect"]
    top = gz + H1 + (b["storeys"] - 1) * FH
    plant = b["storeys"] >= 8 and min(br[1] - br[0], br[3] - br[2]) >= 900.0
    return top, top + (330.0 if plant else 114.0)


def build_block(B, M, G, clear, W, blk, rng, names, inlet_boxes, counters, cafes):
    r0 = blk["rect"]
    r1 = grow(r0, -INSET)
    lay = layout(r1, rng, front_side(W, r0))
    if lay is None:
        log("block %s skipped: too small inside its 3 m forecourt" % blk["name"])
        return
    kind, rects, court = lay
    ref = blk["z"] if blk["z"] is not None else W["lot_z"]
    blds = []
    for i, r in enumerate(rects):
        b = {"rect": r, "label": "%s_b%d" % (re_label(blk["name"]), i)}
        why = channel_conflict(W, r, inlet_boxes)
        if why is None:
            gz, lo, note = measure_ground(r, ref)
            if gz is None:
                why = note
            else:
                why = probe_banks(r, gz, floor=W["road_z"])
        if why is not None:
            log("  block %s building %d (%.0f..%.0f, %.0f..%.0f) skipped: %s" % (blk["name"], i, r[0], r[1], r[2], r[3],
                                                                                 why))
            stat("buildings_skipped")
            continue
        b["gz"], b["lo"] = gz, lo
        blds.append(b)
    if not blds:
        log("block %s: no building passed the ground and channel checks" % blk["name"])
        return
    assign(blds, r1, rng, names)
    # the envelope: footprint up to the roof, and the canopies, fascias and balconies beyond it; a building that is not
    # clear is dropped and the rest checked again (a dropped neighbour opens a face)
    while True:
        drop = None
        for b in blds:
            exp = exposure(b, blds, r1)
            top, rt = roof_top(b, b["gz"])
            br = b["rect"]
            boxes = [(br, b["gz"] + 5.0, rt)] + projections(b, exp, b["gz"], top)
            for k, (r, z0, z1) in enumerate(boxes):
                if not clear_ok(clear, r[0], r[1], r[2], r[3], z0, z1, margin=8.0 if k == 0 else 4.0,
                                what="%s %s" % (b["name"], "footprint" if k == 0 else "projection")):
                    drop = b
                    break
            if drop is not None:
                break
        if drop is None:
            break
        log("  block %s: %s left out (not clear)" % (blk["name"], drop["name"]))
        stat("buildings_skipped")
        blds.remove(drop)
        if not blds:
            return
    log("block %s: %s, %d buildings (%s)" % (blk["name"], kind, len(blds), ", ".join(
        "%s %d storeys %s" % (b["name"], b["storeys"], b["facade"]) for b in blds)))
    edges = open_edges(W, r0)
    for b in blds:
        exp = exposure(b, blds, r1)
        gz, br = b["gz"], b["rect"]
        top, rt = roof_top(b, gz)
        clear.claim(br[0], br[1], br[2], br[3], gz - 5.0, rt)
        for r, z0, z1 in projections(b, exp, gz, top):
            clear.claim(r[0], r[1], r[2], r[3], z0, z1)
        if gz - b["lo"] > 2.0:
            B.rbox("plinth", M["limestone"], br, b["lo"] - 5.0, gz)
        counters["shop"] = ground_floor(B, M, b, exp, gz, counters["shop"], cafes)
        body(B, M, b, exp, gz)
        roof(B, M, b, top)
        forecourt(B, M, b, exp, gz, b["lo"], edges)
        lobby_planters(B, M, G, clear, b, gz)
        stat("buildings")
    if court is not None:
        garden(B, M, G, clear, W, court, r0, r1, ref, rng, re_label(blk["name"]))


def front_side(W, r0):
    """The block side its one bar faces: the side on an avenue or waterfront street, else the one on the widest
    street (job 48's streets touching the block line within 2 m)."""
    best = (None, -1.0)
    for fn in FACES:
        f = Face(fn, r0)
        for s in W["streets"]:
            q = s["rect"]
            gap = {"N": q[2] - r0[3], "S": r0[2] - q[3], "E": q[0] - r0[1], "W": r0[0] - q[1]}[fn]
            if not (-1.0 <= gap <= 200.0) or not overlaps(q, grow(r0, 200.0), -1.0):
                continue
            wid = (q[3] - q[2]) if f.ax == "x" else (q[1] - q[0])
            score = wid + (10000.0 if palm_street(s) else 0.0)
            if score > best[1]:
                best = (fn, score)
    return best[0]


def re_label(name):
    return "".join(ch if ch.isalnum() else "_" for ch in str(name))[:24]


# ------------------------------------------------------------------ the courtyard garden
def garden(B, M, G, clear, W, court, r0, r1, ref, rng, tag):
    """A courtyard garden: paving along the walls (the residents' doors open onto it), lawn beds in stone kerbs either
    side of a central path and between cross paths, ornamental and flowering trees down each bed, benches on the
    path facing the lawns, garden lights at the path ends. Where the court opens to the street (two bars), the
    forecourt pavers run across its end."""
    gz, lo, why = measure_ground(grow(court, -50.0), ref)
    if gz is None:
        log("  garden %s skipped: %s" % (tag, why))
        return
    why = probe_banks(court, gz, pad=0.0, floor=W["road_z"])
    if why is not None:
        log("  garden %s skipped: %s" % (tag, why))
        return
    if not clear_ok(clear, court[0] + 2.0, court[1] - 2.0, court[2] + 2.0, court[3] - 2.0, gz + 5.0, gz + 40.0,
                    margin=0.0, what="garden %s" % tag):
        log("  garden %s skipped: something stands in the court" % tag)
        return
    for fn in FACES:                              # an open end onto the street: forecourt pavers across it
        f = Face(fn, court)
        if abs(f.F - edge_of(r1, fn)) < 1.0:
            B.rbox("forecourt_pavers", M["pavers"], f.rect(f.a0, f.a1, 0.0, INSET), lo - 3.0, gz + 1.5)
    w, h = court[1] - court[0], court[3] - court[2]
    short, longd = min(w, h), max(w, h)
    lax = "x" if w >= h else "y"
    if short < 500.0:
        pave(B, M, "garden_paving", "pave", court, gz + 1.6, lo)
        log("  garden %s: %.0f m wide, paved only" % (tag, short / 100.0))
        return
    perim = 200.0 if short >= 1200.0 else 150.0
    inner = grow(court, -perim)
    for r in sub_rect(court, inner):
        pave(B, M, "garden_paving", "pave", r, gz + 1.6, lo)
    ishort = short - 2.0 * perim
    ilong = longd - 2.0 * perim
    PW, XW = 300.0, 240.0                         # main path, cross paths
    nseg = max(1, int(round(ilong / 1800.0)))
    # along the long axis: beds between cross paths
    a_lo = inner[0] if lax == "x" else inner[2]
    seg_len = (ilong - (nseg - 1) * XW) / nseg
    spans = [(a_lo + k * (seg_len + XW), a_lo + k * (seg_len + XW) + seg_len) for k in range(nseg)]
    c_lo, c_hi = (inner[2], inner[3]) if lax == "x" else (inner[0], inner[1])
    mid = (c_lo + c_hi) / 2.0
    across = [(c_lo, mid - PW / 2.0), (mid + PW / 2.0, c_hi)] if ishort >= 900.0 + PW else [(c_lo, c_hi)]

    def R(a0, a1, b0, b1):
        return (a0, a1, b0, b1) if lax == "x" else (b0, b1, a0, a1)
    beds = [R(a0, a1, b0, b1) for a0, a1 in spans for b0, b1 in across]
    paths = []
    if len(across) == 2:
        paths.append(R(inner[0] if lax == "x" else inner[2], inner[1] if lax == "x" else inner[3], mid - PW / 2.0,
                       mid + PW / 2.0))
    for (a0, a1), (b0, b1) in zip(spans, spans[1:]):
        for c0, c1 in across:
            paths.append(R(a1, b0, c0, c1))
    for r in paths:
        pave(B, M, "garden_paving", "pave", r, gz + 1.6, lo)
    for bd in beds:
        lawn_beds(B, M, [bd], gz, lo)
    nt = nb = 0
    for k, bd in enumerate(beds):
        bw_ = (bd[3] - bd[2]) if lax == "x" else (bd[1] - bd[0])
        bl_ = (bd[1] - bd[0]) if lax == "x" else (bd[3] - bd[2])
        if bw_ < 260.0:
            continue
        n = max(1, int(bl_ / 650.0))
        for j in range(n):
            a = (bd[0] if lax == "x" else bd[2]) + bl_ * (j + 0.5) / n
            c = ((bd[2] + bd[3]) if lax == "x" else (bd[0] + bd[1])) / 2.0
            x, y = (a, c) if lax == "x" else (c, a)
            sp = "bloomw" if (j + k) % 2 else "orn"
            nt += plant_tree(B, M, G, clear, x, y, gz + 0.9, rng, sp, "garden %s tree" % tag)
    if len(across) == 2:                          # benches on the main path, facing across it
        for a0, a1 in spans:
            am = (a0 + a1) / 2.0
            for side in (-1.0, 1.0):
                c = mid + side * (PW / 2.0 - 38.0)
                x, y = (am, c) if lax == "x" else (c, am)
                yaw = (270.0 if side > 0 else 90.0) if lax == "x" else (180.0 if side > 0 else 0.0)
                nb += bench(B, M, clear, x, y, gz + 1.6, yaw, "garden %s" % tag)
        for a2 in (a_lo - perim / 2.0, a_lo + ilong + perim / 2.0):    # on the wall paving, either side of the path
            for side in (-1.0, 1.0):
                c = mid + side * (PW / 2.0 - 20.0)
                x, y = (a2, c) if lax == "x" else (c, a2)
                bollard(B, M, clear, x, y, gz + 1.6, "garden %s" % tag)
    elif perim >= 200.0:                          # no main path: benches on the wall paving, facing the lawn
        for a0, a1 in spans:
            am = (a0 + a1) / 2.0
            c = c_lo - perim + 60.0             # back to the wall, 1 m of paving left in front
            x, y = (am, c) if lax == "x" else (c, am)
            nb += bench(B, M, clear, x, y, gz + 1.6, 90.0 if lax == "x" else 0.0, "garden %s" % tag)
    log("  garden %s: %.0f x %.0f m, %d beds, %d trees, %d benches" % (tag, w / 100.0, h / 100.0, len(beds), nt, nb))
    stat("gardens")


# ------------------------------------------------------------------ the park
PARK_SPREAD = 60.0      # the park takes up to 60 cm of fall across the block (its paving and lawns sit on one level)


def subtract_all(rects, cutters):
    for c in cutters:
        rects = [p for q in rects for p in sub_rect(q, c)]
    return rects


def park_ground(W, r, ref, inlet_boxes):
    """(top, low, None) when block r takes the park, else (None, None, why): no channel shape in it, ground under a
    5 x 5 trace grid within PARK_SPREAD of one level, and no water, hole or bank anywhere in it (sampled every 6 m)."""
    for q in W["water"] + W["banks"]:
        if overlaps(r, q, -1.0):
            return None, None, "the channel the json gives runs into it"
    for pl, half in W["lines"]:
        if any(_pt_rect_d(x, y, r) < half for x, y in pl):
            return None, None, "the channel's centre line runs through it"
    for label, q in inlet_boxes:
        if overlaps(r, q, -1.0):
            return None, None, "%s (job 41) is in it" % label
    zs, wets = [], 0
    for i in range(5):
        for j in range(5):
            z, wet = trace_hit(r[0] + (r[1] - r[0]) * (0.04 + 0.23 * i), r[2] + (r[3] - r[2]) * (0.04 + 0.23 * j),
                               ref + 2000.0, ref - 1500.0)
            zs.append(z)
            wets += wet
    if any(z is None for z in zs):
        return None, None, "no ground under %d of 25 traces" % sum(1 for z in zs if z is None)
    hi, lo = max(zs), min(zs)
    if wets:
        return None, None, "water (z %.1f) under %d of 25 traces" % (WATER_Z, wets)
    if hi - lo > PARK_SPREAD:
        return None, None, "ground falls %.1f cm across it (over %.0f)" % (hi - lo, PARK_SPREAD)
    why = probe_banks(r, hi, pad=0.0, floor=W["road_z"])
    if why is not None:
        return None, None, why
    return hi, lo, None


def lantern(B, M, clear, x, y, g, idx, lit):
    """A slim park lantern: a black post 3.6 m tall with a frosted lantern head; `lit` gives it a shadowless light."""
    if not box_clear(clear, x, y, 14.0, 14.0, g + 1.0, g + 420.0, "lantern %d" % idx, margin=10.0):
        return False
    B.cyl("lantern_base", M["darkmetal"], x, y, g, g + 6.0, 10.0)
    B.cyl("lantern_post", M["black"], x, y, g + 6.0, g + 362.0, 4.2)
    B.box("lantern_glow", M["lampglow"], x - 11.0, x + 11.0, y - 11.0, y + 11.0, g + 362.0, g + 398.0, shadow=False)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            B.box("lantern_frame", M["black"], x + sx * 11.0 - 1.2, x + sx * 11.0 + 1.2, y + sy * 11.0 - 1.2,
                  y + sy * 11.0 + 1.2, g + 360.0, g + 400.0)
    B.box("lantern_cap", M["black"], x - 14.0, x + 14.0, y - 14.0, y + 14.0, g + 400.0, g + 405.0)
    B.cyl("lantern_finial", M["black"], x, y, g + 405.0, g + 414.0, 2.5)
    if lit:
        point_light("park_lantern_%d" % idx, x, y, g + 380.0, 900.0, 1500.0)
    box_claim(clear, x, y, 14.0, 14.0, g, g + 420.0)
    stat("lanterns")
    return True


def park(B, M, G, clear, W, blk, gz, lo, rng):
    """Job 49's park on block blk: sett border, a lawn band with an allee of limes, a perimeter path, two axial paths
    from four entrances to a central plaza with a limestone reflecting pool and a row of lit jets, four kerbed lawns
    with groups of oak, plane, ornamental and flowering trees, benches, bins and lanterns."""
    r0 = blk["rect"]
    X0, X1, Y0, Y1 = r0
    cx, cy = (X0 + X1) / 2.0, (Y0 + Y1) / 2.0
    short = min(X1 - X0, Y1 - Y0)
    small = short < 4000.0
    BORDER, BAND, RING, AX = 40.0, (300.0 if small else 520.0), (300.0 if small else 350.0), 400.0
    e1, e2 = BORDER, BORDER + BAND
    e3 = e2 + RING
    inner = grow(r0, -e3)
    ishort = min(inner[1] - inner[0], inner[3] - inner[2])
    Q = min(max(0.5 * ishort, 1400.0), 2600.0, ishort - 400.0)
    plaza = (cx - Q / 2.0, cx + Q / 2.0, cy - Q / 2.0, cy + Q / 2.0)
    xpath = (X0, X1, cy - AX / 2.0, cy + AX / 2.0)
    ypath = (cx - AX / 2.0, cx + AX / 2.0, Y0, Y1)
    paths = subtract_all([xpath], [plaza]) + subtract_all([ypath], [plaza, xpath])
    border = subtract_all(sub_rect(r0, grow(r0, -e1)), [xpath, ypath])
    band = subtract_all(sub_rect(grow(r0, -e1), grow(r0, -e2)), [xpath, ypath])
    ring = subtract_all(sub_rect(grow(r0, -e2), inner), [xpath, ypath])
    lawns = subtract_all([inner], [xpath, ypath, plaza])
    edges = open_edges(W, r0)          # job 48's granite edge where open ground lies beyond: the border stops behind it
    border = subtract_all(border, edges)
    paths = subtract_all(paths, edges)
    skipped = []

    def surface_ok(r, what):
        if clear_ok(clear, r[0], r[1], r[2], r[3], gz + 4.0, gz + 40.0, margin=0.0, what="park %s" % what):
            return True
        skipped.append(what)
        return False
    for r in border:
        if surface_ok(r, "border"):
            pave(B, M, "park_border", "border", r, gz + 2.2, lo)
    for r in ring + paths:
        if surface_ok(r, "path"):
            pave(B, M, "park_path", "pave", r, gz + 1.6, lo)
    lawn_beds(B, M, [r for r in band if surface_ok(r, "edge lawn")], gz, lo)
    lawn_beds(B, M, [r for r in lawns if surface_ok(r, "lawn")], gz, lo)
    plaza_ok = surface_ok(plaza, "plaza")
    if plaza_ok:
        pave(B, M, "park_plaza", "pavers", plaza, gz + 1.8, lo)
    # the reflecting pool: limestone coping 45 cm tall and 45 cm wide, dark still water, a row of lit jets
    m = 300.0 if Q >= 1000.0 else 150.0
    pool = grow(plaza, -m)
    zp = gz + 1.8
    pool_ok = plaza_ok and box_clear(clear, cx, cy, (pool[1] - pool[0]) / 2.0, (pool[3] - pool[2]) / 2.0, zp + 1.0,
                                     zp + 160.0, "reflecting pool", margin=10.0)
    if pool_ok:
        inn = grow(pool, -45.0)
        for r in sub_rect(pool, inn):
            B.rbox("pool_coping", M["limestone"], r, zp - 1.0, zp + 45.0)
        B.rbox("pool_floor", M["poolfloor"], inn, zp - 1.0, zp + 2.0)
        B.rbox("pool_water", M["water"], inn, zp + 2.0, zp + 36.0, shadow=False)
        wz = zp + 36.0
        n = max(2, int((inn[1] - inn[0] - 150.0) / 150.0))
        for k in range(n + 1):
            x = inn[0] + 75.0 + (inn[1] - inn[0] - 150.0) * k / n
            h = 110.0 if k % 2 == 0 else 72.0
            B.cyl("pool_nozzle", M["darkmetal"], x, cy, wz - 3.0, wz + 1.0, 6.0)
            B.cyl("pool_jet", M["jet"], x, cy, wz + 1.0, wz + h, 2.4, shadow=False)
            B.sphere("pool_jet_crown", M["jet"], x, cy, wz + h, 6.0 if k % 2 == 0 else 4.5, shadow=False)
            if k % 2 == 0 and k // 2 < 6:
                spot_up("pool_jet_%d" % k, x, cy + 14.0, wz + 2.0, 260.0, 900.0, cone=18.0, color=(214, 236, 255))
            stat("pool_jets")
        clear.claim(pool[0], pool[1], pool[2], pool[3], zp, zp + 160.0)
        stat("pools")
    nb = 0
    if pool_ok and m >= 300.0:                   # benches round the pool, facing it, at the quarter points
        P = pool[1] - pool[0]
        for fn in FACES:
            f = Face(fn, pool)
            for d in (-P / 4.0, P / 4.0):
                bx, by = f.pt((f.a0 + f.a1) / 2.0 + d, 85.0)
                nb += bench(B, M, clear, bx, by, zp, (f.yaw + 180.0) % 360.0, "pool %s" % fn)
    # benches along the axial paths, facing across, a bin beside every other one
    for k, r in enumerate(paths):
        horiz = abs(r[2] - xpath[2]) < 1.0 and abs(r[3] - xpath[3]) < 1.0
        a0, a1 = (r[0], r[1]) if horiz else (r[2], r[3])
        a0, a1 = max(a0, (inner[0] if horiz else inner[2])), min(a1, (inner[1] if horiz else inner[3]))
        if a1 - a0 < 500.0:
            continue
        nseat = max(1, int((a1 - a0) / 1100.0))
        for j in range(nseat):
            am = a0 + (a1 - a0) * (j + 0.5) / nseat
            for side in (-1.0, 1.0):
                if horiz:
                    bx, by, yaw = am, cy + side * (AX / 2.0 - 38.0), (270.0 if side > 0 else 90.0)
                else:
                    bx, by, yaw = cx + side * (AX / 2.0 - 38.0), am, (180.0 if side > 0 else 0.0)
                if bench(B, M, clear, bx, by, gz + 1.6, yaw, "park path %d" % k):
                    nb += 1
                    if (j + (side > 0)) % 2 == 0:
                        tx, ty = (bx + 170.0, by) if horiz else (bx, by + 170.0)
                        litter_bin(B, M, clear, tx, ty, gz + 1.6, "park path %d" % k)
    # trees: the allee of limes down the edge band (off the entrances), then groups on the lawns
    nt = 0
    d_in = e1 + BAND / 2.0
    for fn in FACES:
        f = Face(fn, r0)
        lo_a = f.a0 + d_in + (0.0 if f.ax == "x" else 1000.0)
        hi_a = f.a1 - d_in - (0.0 if f.ax == "x" else 1000.0)
        mid_a = cx if f.ax == "x" else cy
        n = max(1, int(round((hi_a - lo_a) / 1000.0)))
        for k in range(n + 1):
            a = lo_a + (hi_a - lo_a) * k / n
            if abs(a - mid_a) < AX / 2.0 + 350.0:
                continue
            x, y = f.pt(a, -d_in)
            nt += plant_tree(B, M, G, clear, x, y, gz + 0.9, rng, "lime", "park allee")
    big = [("oak", 0.22), ("plane", 0.16), ("orn", 0.34), ("bloomw", 0.28)]
    for q in lawns:
        if min(q[1] - q[0], q[3] - q[2]) < 500.0:
            continue
        nx = max(1, int((q[1] - q[0] - 600.0) / 900.0) + 1)
        ny = max(1, int((q[3] - q[2] - 600.0) / 900.0) + 1)
        for i in range(nx):
            for j in range(ny):
                if rng.random() > 0.55:
                    continue                      # open lawn
                x = q[0] + 300.0 + (q[1] - q[0] - 600.0) * ((i + 0.5) / nx) + rng.uniform(-120.0, 120.0)
                y = q[2] + 300.0 + (q[3] - q[2] - 600.0) * ((j + 0.5) / ny) + rng.uniform(-120.0, 120.0)
                nt += plant_tree(B, M, G, clear, x, y, gz + 0.9, rng, wchoice(rng, big), "park lawn tree")
    # lanterns: at the plaza's corners (lit) and down the perimeter path on its lawn-band side (every other one lit,
    # at most 12 lit in all)
    li = lit = 0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            li += 1
            if lantern(B, M, clear, cx + sx * (Q / 2.0 - 40.0), cy + sy * (Q / 2.0 - 40.0), gz + 1.8, li, lit < 12):
                lit += 1
    for fn in FACES:
        f = Face(fn, grow(r0, -e2))
        n = max(1, int((f.a1 - f.a0 - 2.0 * RING) / 1800.0))
        mid_a = cx if f.ax == "x" else cy
        for k in range(n + 1):
            a = f.a0 + RING + (f.a1 - f.a0 - 2.0 * RING) * k / n
            if abs(a - mid_a) < AX / 2.0 + 150.0:
                continue
            x, y = f.pt(a, -30.0)
            li += 1
            on = lit < 12 and li % 2 == 0
            if lantern(B, M, clear, x, y, gz + 1.6, li, on) and on:
                lit += 1
    log("park %s: %.0f x %.0f m on z %.1f; plaza %.0f m, pool %s; %d trees, %d benches, %d lanterns (%d lit)%s"
        % (blk["name"], (X1 - X0) / 100.0, (Y1 - Y0) / 100.0, gz, Q / 100.0,
           "%.0f m square with %d jets" % ((pool[1] - pool[0]) / 100.0, STATS.get("pool_jets", 0)) if pool_ok else
           "not placed", nt, nb, STATS.get("lanterns", 0), lit,
           ("; surfaces left out where something stands: %s" % ", ".join(sorted(set(skipped)))) if skipped else ""))
    stat("parks")


# ------------------------------------------------------------------ street life on job 48's streets (job 44's kit)
MIN_WALK = 190.0 + WALK_LANE   # a sidewalk this wide or more takes furniture (it reaches 185 cm in) and keeps 2 m


def along_of(ax, r):
    return (r[2], r[3]) if ax == "y" else (r[0], r[1])


def palm_street(s):
    k = s["kind"].lower()
    return "avenue" in k or "boulevard" in k or "water" in k or "front" in k or "quay" in k


def sidewalk_runs(W):
    """Both sidewalks of every street that has a carriageway: name, axis, K (kerb line), sgn (the side of K the
    sidewalk is on), strip, width, segs (stretches 9 m off junctions, 3 m off crossings, other streets, bridges,
    driveways and the channel, and only east of x 21000), lamps (along coordinates on the lamp line) and palms
    (avenues and waterfront streets) or street trees."""
    out = []
    for s in W["streets"]:
        if s["cw"] is None:
            log("  street %s: no carriageway in the json; no street life" % s["name"])
            continue
        ax, r, cw = s["axis"], s["rect"], s["cw"]
        if ax == "y":
            if (r[0] + r[1]) / 2.0 < RW_X:
                continue
            sides = [("W", cw[0], -1.0, (r[0], cw[0], r[2], r[3])), ("E", cw[1], 1.0, (cw[1], r[1], r[2], r[3]))]
            lo, hi = r[2], r[3]
        else:
            sides = [("S", cw[2], -1.0, (r[0], r[1], r[2], cw[2])), ("N", cw[3], 1.0, (r[0], r[1], cw[3], r[3]))]
            lo, hi = max(r[0], RW_X + 300.0), r[1]
        if hi - lo < 1000.0:
            continue
        for tag, K, sgn, strip in sides:
            width = (strip[1] - strip[0]) if ax == "y" else (strip[3] - strip[2])
            if width < 50.0:
                continue
            cuts = [along_of(ax, j) + (JUNCTION_PAD,) for j in W["junctions"] if overlaps(j, strip)]
            cuts += [along_of(ax, c) + (CROSS_PAD,) for c in W["crossings"] if overlaps(c, strip)]
            cuts += [along_of(ax, o["rect"]) + (CROSS_PAD,) for o in W["streets"]
                     if o is not s and overlaps(o["rect"], strip, -1.0)]
            cuts += [along_of(ax, q) + (CROSS_PAD,) for q in W["bridges"] + W["water"] + W["banks"]
                     if overlaps(q, strip, -1.0)]
            cuts += [along_of(ax, q) + (150.0,) for q in driveway_rects(W) if overlaps(q, strip, -1.0)]
            segs = [(a + (0.0 if a > lo + 1.0 else 300.0), b - (0.0 if b < hi - 1.0 else 300.0))
                    for a, b in cut_out(lo, hi, cuts)]
            segs = [(a, b) for a, b in segs if b - a >= 1000.0]
            line = K + sgn * LAMP_IN
            lm = sorted((y if ax == "y" else x) for x, y, k in W["lamps"]
                        if "prom" not in k.lower() and "park" not in k.lower() and abs((x if ax == "y" else y) - line) < 40.0
                        and lo - 1.0 <= (y if ax == "y" else x) <= hi + 1.0)
            out.append({"name": "%s_%s" % (re_label(s["name"]), tag), "street": s, "axis": ax, "K": K, "sgn": sgn,
                        "strip": strip, "width": width, "segs": segs, "lamps": lm, "palms": palm_street(s)})
    for r in out:
        log("  sidewalk %s: %.1f m wide, kerb %.0f, stretches %s, %d lamps%s" % (
            r["name"], r["width"] / 100.0, r["K"], ", ".join("%.0f..%.0f" % sg for sg in r["segs"]) or "none",
            len(r["lamps"]), "" if r["width"] >= MIN_WALK else " (too narrow for furniture and a 2 m lane: none)"))
    return out


def run_pt(r, s, d):
    """World (x, y) on run r at along s, d in from the kerb."""
    if r["axis"] == "y":
        return r["K"] + r["sgn"] * d, s
    return s, r["K"] + r["sgn"] * d


def run_yaw(r):
    """Yaw pointing from the kerb into the sidewalk."""
    if r["axis"] == "y":
        return 0.0 if r["sgn"] > 0 else 180.0
    return 90.0 if r["sgn"] > 0 else 270.0


def furniture_slots(seg, lamps):
    """Tree slots on one stretch: midway between two lamps 20-30 m apart, midway between the stretch end and its last
    lamp when that leaves 11 m or more; every 12 m when the stretch has no lamps (job 44's rule)."""
    u0, u1 = seg
    ls = [s for s in lamps if u0 < s < u1]
    if not ls:
        n = max(1, int((u1 - u0) / TREE_STEP))
        return [u0 + (u1 - u0) * (k + 0.5) / n for k in range(n)]
    anchors = [(u0, False)] + [(s, True) for s in ls] + [(u1, False)]
    out = []
    for (a, la), (b, lb) in zip(anchors, anchors[1:]):
        if la and lb:
            if 2000.0 <= b - a <= 3000.0:
                out.append((a + b) / 2.0)
        elif b - a >= 1100.0:
            out.append((a + b) / 2.0)
    return out


def street_tree(B, M, G, clear, W, r, s, idx, rng):
    """A palm (avenues, waterfront streets) or a street tree with a 3 m clear stem, in a 1.2 m steel grate."""
    x, y = run_pt(r, s, TREE_IN)
    g = surface(x, y, W["walk_z"])
    if g is None:
        log("  tree at %.0f,%.0f skipped: no sidewalk traced" % (x, y))
        return False
    if not footing(x, y, 60.0, 60.0, g, "tree grate at %.0f,%.0f" % (x, y)):
        return False
    if r["palms"]:
        if not box_clear(clear, x, y, 60.0, 60.0, g + 1.0, g + 700.0, "palm at %.0f,%.0f" % (x, y)):
            return False
        B.box("grate", M["grate"], x - 60.0, x + 60.0, y - 60.0, y + 60.0, g - 2.0, g + 0.8)
        B.mesh("palm", G["palm"], x, y, g + 0.8, (s * 0.61 + idx * 47.0) % 360.0, 0.72 + 0.06 * (idx % 3))
        lx, ly = run_pt(r, s + 38.0, TREE_IN + 28.0)
        B.cyl("grade_uplight_ring", M["steel"], lx, ly, g + 0.8, g + 1.6, 9.0)
        B.cyl("grade_uplight_lens", M["lens"], lx, ly, g + 1.6, g + 2.1, 6.5, shadow=False)
        spot_up("palmup_%d" % idx, lx, ly, g + 6.0, 220.0, 1400.0)
        box_claim(clear, x, y, 60.0, 60.0, g, g + 700.0)
        stat("palms")
        return True
    if not box_clear(clear, x, y, 60.0, 60.0, g + 1.0, g + 40.0, "tree grate at %.0f,%.0f" % (x, y), margin=5.0):
        return False
    if not plant_tree(B, M, G, clear, x, y, g + 0.8, rng, "street", "street tree at %.0f,%.0f" % (x, y)):
        return False
    B.box("grate", M["grate"], x - 60.0, x + 60.0, y - 60.0, y + 60.0, g - 2.0, g + 0.8)
    return True


def bus_stop(B, M, clear, W, r, s, name, idx):
    """Job 44's glass shelter without its holographic panel: 4 m long on the kerb side, back to the buildings, a
    bench, a lit route panel and a totem with the invented stop name."""
    yaw = run_yaw(r) + 180.0
    x, y = run_pt(r, s, STOP_IN)
    g = surface(x, y, W["walk_z"])
    if g is None:
        return False
    hx, hy = (80.0, 215.0) if r["axis"] == "y" else (215.0, 80.0)
    if not box_clear(clear, x, y, hx, hy, g + 1.0, g + 300.0, "bus stop %s" % name):
        return False
    if not footing(x, y, hx - 5.0, hy - 5.0, g, "bus stop %s" % name):
        return False
    tx, ty = to_world(x, y, yaw, 30.0, -270.0)
    if not box_clear(clear, tx, ty, 10.0, 10.0, g + 1.0, g + 300.0, "bus stop totem %s" % name, 8.0):
        return False
    f = Frame(B, x, y, g, yaw)            # lx toward the road, ly along the kerb
    for ly in (-195.0, 195.0):
        for lx in (-60.0, 55.0):
            f.box("stop_post", M["darkmetal"], lx, ly, 125.0, 6.0, 6.0, 250.0)
    f.box("stop_roof", M["white"], 0.0, 0.0, 256.0, 150.0, 410.0, 12.0)
    f.box("stop_roof_glow", M["lampglow"], 0.0, 0.0, 249.2, 100.0, 360.0, 1.6, shadow=False)
    f.box("stop_roof_edge", M["lightmetal"], 75.6, 0.0, 256.0, 1.2, 410.0, 12.0)
    f.box("stop_glass", M["shelter_glass"], -60.0, 0.0, 135.0, 1.2, 384.0, 210.0, shadow=False)
    f.box("stop_glass", M["shelter_glass"], -8.0, -195.0, 135.0, 98.0, 1.2, 210.0, shadow=False)
    f.box("stop_rail", M["darkmetal"], -60.0, 0.0, 30.0, 4.0, 386.0, 4.0)
    f.box("stop_rail", M["darkmetal"], -60.0, 0.0, 241.0, 4.0, 386.0, 4.0)
    for ly in (-120.0, 0.0, 120.0):
        f.box("stop_bench_leg", M["darkmetal"], -38.0, ly, 22.0, 30.0, 4.0, 44.0)
    f.box("stop_bench", M["slat"], -36.0, 0.0, 46.0, 36.0, 300.0, 4.0)
    # the route panel: a dark case, and a lit white sheet 1 mm proud of each of its faces
    f.box("stop_panel_case", M["darkmetal"], -2.5, 195.0, 135.0, 122.0, 10.0, 200.0)
    for side in (-1.0, 1.0):
        f.box("stop_panel", M["lampglow"], -2.5, 195.0 + side * 5.6, 140.0, 104.0, 1.0, 168.0, shadow=False)
    B.cyl("stop_totem", M["darkmetal"], tx, ty, g, g + 290.0, 5.0)
    tf = Frame(B, tx, ty, g, yaw)
    tf.box("stop_totem_sign", M["white"], 0.0, 0.0, 262.0, 4.0, 52.0, 52.0)
    tf.box("stop_totem_glow", M["lampglow"], 0.0, 0.0, 262.0, 5.2, 46.0, 6.0, shadow=False)
    for sgn in (-1.0, 1.0):
        nx, ny = tf.pt(sgn * 2.6, 0.0)
        text("stop%d_%s" % (idx, "a" if sgn > 0 else "b"), name, nx, ny, g + 245.0, yaw if sgn > 0 else yaw + 180.0,
             6.5, color=(20, 40, 70))
    box_claim(clear, x, y, hx, hy, g, g + 300.0)
    box_claim(clear, tx, ty, 10.0, 10.0, g, g + 300.0)
    stat("bus_stops")
    return True


def furnish_streets(B, M, G, clear, W, rs, rng):
    """Trees or palms between the lamps, a bench beside each, a bin beside each lamp, and a bus stop on up to four
    sidewalks in place of a tree. Returns the bus stops' kerb zones (street name, sgn, s0, s1)."""
    ok = [r for r in rs if r["width"] >= MIN_WALK]
    slots = {r["name"]: [(seg, s) for seg in r["segs"] for s in furniture_slots(seg, r["lamps"])] for r in ok}
    taken = {r["name"]: set() for r in ok}
    stop_zones, used_streets = [], set()
    order = sorted(ok, key=lambda r: (-sum(b - a for a, b in r["segs"]), r["name"]))
    for r in order:
        if len(stop_zones) >= len(STOP_NAMES):
            break
        if r["street"]["name"] in used_streets or not slots[r["name"]] or r["width"] < 400.0:
            continue
        seg = max(r["segs"], key=lambda sg: sg[1] - sg[0])
        mid = (seg[0] + seg[1]) / 2.0
        pool = sorted((s for sg, s in slots[r["name"]] if sg == seg), key=lambda v: abs(v - mid))
        for s in pool:
            name = STOP_NAMES[len(stop_zones)]
            if bus_stop(B, M, clear, W, r, s, name, len(stop_zones)):
                stop_zones.append((r["street"]["name"], r["sgn"], s - 1300.0, s + 1300.0))
                taken[r["name"]].add(s)
                used_streets.add(r["street"]["name"])
                log("  bus stop %s on %s at %.0f" % (name, r["name"], s))
                break
    idx = 0
    for r in ok:
        lamps = r["lamps"]
        for j, (seg, s) in enumerate(slots[r["name"]]):
            idx += 1
            if s in taken[r["name"]]:
                continue
            street_tree(B, M, G, clear, W, r, s, idx, rng)
            for d in ((650.0, -650.0) if j % 2 == 0 else (-650.0, 650.0)):
                sb = s + d
                if seg[0] + 120.0 <= sb <= seg[1] - 120.0 and all(abs(sb - la) >= 300.0 for la in lamps):
                    bx, by = run_pt(r, sb, BENCH_IN)
                    g = surface(bx, by, W["walk_z"])
                    if g is not None:
                        bench(B, M, clear, bx, by, g, run_yaw(r), "%s %d" % (r["name"], j))
                    break
        for k, s in enumerate(lamps):
            if not any(seg[0] - 300.0 <= s <= seg[1] + 300.0 for seg in r["segs"]):
                continue
            side = 1.0 if k % 2 == 0 else -1.0
            bx, by = run_pt(r, s + side * 115.0, LAMP_IN)
            litter_bin(B, M, clear, bx, by, surface(bx, by, W["walk_z"]), "%s %d" % (r["name"], k))
    log("street furniture: %d palms, %d street trees, %d benches, %d bins, %d bus stops" % (
        STATS.get("palms", 0), STATS.get("trees_street", 0), STATS.get("benches", 0), STATS.get("bins", 0),
        STATS.get("bus_stops", 0)))
    return stop_zones


# ------------------------------------------------------------------ the waterfront walk: string lights and railings
def wet_at(x, y, ref):
    """Open water, nothing, or ground more than BANK_DROP below ref at x, y."""
    z, wet = trace_hit(x, y, ref + 300.0, ref - 3000.0)
    return z is None or wet or z < ref - BANK_DROP


def waterfront_edges(W):
    """Job 48's waterfront walks (a walk whose kind says water, front or quay): the long side with water or a drop
    beyond it (traced 3 m out at five points, three or more wet) is the water edge."""
    out = []
    for i, w in enumerate(W["walks"]):
        k = w["kind"].lower()
        if not ("water" in k or "front" in k or "quay" in k):
            continue
        r = w["rect"]
        if r[1] <= RW_X:
            continue
        r = (max(r[0], RW_X), r[1], r[2], r[3])
        ax = "y" if (r[3] - r[2]) >= (r[1] - r[0]) else "x"
        best = None
        for fn in (("W", "E") if ax == "y" else ("S", "N")):
            f = Face(fn, r)
            n_wet = sum(wet_at(*f.pt(f.a0 + (f.a1 - f.a0) * (0.1 + 0.2 * j), 300.0), W["walk_z"]) for j in range(5))
            if n_wet >= 3 and (best is None or n_wet > best[1]):
                best = (fn, n_wet)
        if best is None:
            log("  walk %d (%s): no water found beyond either long side; no railing or string lights" % (i, w["kind"]))
            continue
        f = Face(best[0], r)
        out.append({"name": "walk%d_%s" % (i, best[0]), "axis": f.ax, "F": f.F,
                    "out": float(f.n[0] if f.ax == "y" else f.n[1]), "a0": f.a0 + 300.0, "a1": f.a1 - 300.0,
                    "z": W["walk_z"], "rect": r, "width": (r[1] - r[0]) if ax == "y" else (r[3] - r[2])})
    return out


def edge_pt(e, s, d):
    """World (x, y) on edge e at along s, d in from the water edge (onto the walk)."""
    if e["axis"] == "y":
        return e["F"] - e["out"] * d, s
    return s, e["F"] - e["out"] * d


def rail_runs(W, clear, e):
    """Stretches of edge e with water or a drop beyond it (traced 1.5 m and 4 m out), the walk on top, and no rail
    over the edge already (an obstacle within 60 cm, 20-100 cm up). Sampled every 1 m."""
    runs_, cur = [], None
    s = e["a0"] + 50.0
    while s < e["a1"]:
        ox, oy = edge_pt(e, s, -150.0)
        fx, fy = edge_pt(e, s, -400.0)
        ix, iy = edge_pt(e, s, 30.0)
        walk = surface(ix, iy, e["z"], 15.0, 15.0)
        wet = walk is not None and wet_at(ox, oy, walk) and wet_at(fx, fy, walk)
        a, b = edge_pt(e, s - 50.0, -60.0), edge_pt(e, s + 50.0, 60.0)
        q = _rect(a, b)
        rail = walk is not None and clear.blocked_by(q[0], q[1], q[2], q[3], walk + 20.0, walk + 100.0,
                                                     margin=0.0) is not None
        ok = wet and not rail
        if ok and cur is not None and abs(walk - cur[2]) <= 3.0:
            cur[1] = s + 50.0
        else:
            if cur is not None:
                runs_.append(cur)
            cur = [s - 50.0, s + 50.0, walk] if ok else None
        s += 100.0
    if cur is not None:
        runs_.append(cur)
    return [(a + 50.0, b - 50.0, z) for a, b, z in runs_ if b - a >= 400.0]


def railing(B, M, clear, e, a0, a1, z):
    """A brushed-steel railing 15 cm in from the water edge: posts on plates every 1.5 m or less, a handrail and two
    mid rails, checked and claimed as one strip."""
    d = 15.0
    c0, c1 = edge_pt(e, a0, d - 8.0), edge_pt(e, a1, d + 8.0)
    q = _rect(c0, c1)
    if not clear_ok(clear, q[0], q[1], q[2], q[3], z + 1.0, z + RAIL_H + 6.0, margin=3.0,
                    what="railing %s %.0f..%.0f" % (e["name"], a0, a1)):
        return
    n = max(1, int(math.ceil((a1 - a0) / 150.0)))
    for i in range(n + 1):
        x, y = edge_pt(e, a0 + (a1 - a0) * i / n, d)
        B.cyl("rail_plate", M["steel"], x, y, z, z + 1.2, 6.5)
        B.cyl("rail_post", M["steel"], x, y, z + 1.2, z + RAIL_H - 3.0, 2.4)
    for h, t, key in ((RAIL_H, 5.0, "rail_hand"), (72.0, 2.2, "rail_mid"), (38.0, 2.2, "rail_mid")):
        zc = z + h - t / 2.0 if key == "rail_hand" else z + h
        p0, p1 = edge_pt(e, a0 - t / 2.0, d), edge_pt(e, a1 + t / 2.0, d)
        B.seg3(key, M["steel"], (p0[0], p0[1], zc), (p1[0], p1[1], zc), t)
    clear.claim(q[0], q[1], q[2], q[3], z, z + RAIL_H + 6.0)
    stat("railing_m", int((a1 - a0) / 100.0))


def festoon(B, M, clear, W, e, kidx):
    """String lights down the walk: slim black posts 80 cm in from the water edge every 10 m (slid off the lamps),
    warm and amber bulbs every 55 cm on a sagging wire between them."""
    d_in = 80.0
    lamps = []
    for x, y, _k in W["lamps"]:
        d = (e["F"] - x) * e["out"] if e["axis"] == "y" else (e["F"] - y) * e["out"]
        if -50.0 <= d <= e["width"] + 50.0:
            lamps.append(y if e["axis"] == "y" else x)
    n = max(1, int(round((e["a1"] - e["a0"] - 200.0) / FESTOON_STEP)))
    posts = []
    for i in range(n + 1):
        s = e["a0"] + 100.0 + (e["a1"] - e["a0"] - 200.0) * i / n
        for _ in range(4):
            hit = [k for k in lamps if k - 120.0 < s < k + 120.0]
            if not hit:
                break
            s = hit[0] + 121.0 if s > hit[0] else hit[0] - 121.0
        if not (e["a0"] + 30.0 <= s <= e["a1"] - 30.0):
            continue
        x, y = edge_pt(e, s, d_in)
        g = surface(x, y, e["z"], 25.0, 25.0)
        if g is None or not box_clear(clear, x, y, 8.0, 8.0, g + 1.0, g + 430.0,
                                      "string-light post on %s at %.0f" % (e["name"], s), margin=5.0):
            continue
        B.cyl("festoon_plate", M["black"], x, y, g, g + 1.5, 9.0)
        B.cyl("festoon_post", M["black"], x, y, g + 1.5, g + 420.0, 4.0)
        B.cyl("festoon_cap", M["black"], x, y, g + 420.0, g + 426.0, 5.5)
        B.sphere("festoon_finial", M["capglow"], x, y, g + 429.0, 3.5, shadow=False)
        box_claim(clear, x, y, 8.0, 8.0, g, g + 430.0)
        posts.append((s, x, y, g + 404.0))
        stat("festoon_posts")
    for (s0, x0, y0, z0), (s1, x1, y1, z1) in zip(posts, posts[1:]):
        if s1 - s0 > FESTOON_STEP * 1.6:
            continue
        ln = math.hypot(x1 - x0, y1 - y0)
        nb = max(4, int(math.ceil(ln / 55.0)))
        pts = [(x0 + (x1 - x0) * i / nb, y0 + (y1 - y0) * i / nb, z0 + (z1 - z0) * i / nb - 55.0 * 4.0 * (i / nb) *
                (1.0 - i / nb)) for i in range(nb + 1)]
        for a, b in zip(pts, pts[1:]):
            B.seg3("festoon_wire", M["wire"], a, b, 0.9, ext=0.2, shadow=False)
        for p in pts[1:-1]:
            kidx[0] += 1
            warm = kidx[0] % 3
            B.cyl("festoon_holder", M["black"], p[0], p[1], p[2] - 4.5, p[2] - 0.4, 1.4, shadow=False)
            B.sphere("festoon_bulb_a" if warm else "festoon_bulb_b", M["bulb_a"] if warm else M["bulb_b"],
                     p[0], p[1], p[2] - 8.0, 3.6, shadow=False)
            stat("festoon_bulbs")


# ------------------------------------------------------------------ cars (job 44's assembly of street_traffic.py's parts)
def put(B, key, mesh, mat, car, lx, ly, lz, L_=100.0, W_=100.0, H_=100.0, pitch=0.0, roll=0.0, shadow=True):
    x, y = to_world(car["x"], car["y"], car["yaw"], lx, ly)
    B.add(key, mesh, mat, xform(x, y, car["z"] + lz, car["yaw"], L_ / 100.0, W_ / 100.0, H_ / 100.0, pitch=pitch,
                                roll=roll), shadow)


def build_car(B, M, G, car):
    kind = car["kind"]
    k = KINDS[kind]
    half, bw, ax, tw, wr = k["len"] / 2.0, k["bw"], k["ax"], k["tw"], k["wr"]
    put(B, "car_body_%s_%s" % (kind, car["paint"]), G["car_body_" + kind], M["paint_" + car["paint"]], car, 0, 0, 0)
    put(B, "car_glass_" + kind, G["car_glass_" + kind], M["car_glass"], car, 0, 0, 0)
    put(B, "car_trim_" + kind, G["car_trim_" + kind], M["car_trim"], car, 0, 0, 0)
    w = k["wheel"]
    for s in (-1.0, 1.0):
        ly = s * (bw + 1.0 - tw / 2.0)
        for lx in (-ax, ax):
            put(B, "car_tyre_" + w, G["car_tyre_" + w], M["car_tyre"], car, lx, ly, wr, 2 * wr, tw, 2 * wr)
            put(B, "car_rim_" + w, G["car_rim_" + w], M["car_rim_" + w], car, lx, ly, wr, 2 * wr, tw, 2 * wr,
                shadow=False)
    hx, hz, hh = k["head"]
    tx, tz, th = k["tail"]
    for ly in (-k["hy"], k["hy"]):
        put(B, "car_head", CUBE, M["car_head"], car, hx, ly, hz, 6.0, k["lw"], hh, shadow=False)
        put(B, "car_tail", CUBE, M["car_tail"], car, tx, ly, tz, 4.0, k["lw"], th, shadow=False)
    zf, zr = k["plate"]
    if zf is not None:
        put(B, "car_plate", CUBE, M["car_plate"], car, half + 0.6, 0.0, zf, 1.2, 52.0, 11.0, shadow=False)
    put(B, "car_plate", CUBE, M["car_plate"], car, -half - 0.6, 0.0, zr, 1.2, 52.0, 11.0, shadow=False)
    bf, br = k["badge"]
    for lx, lz in ((half + 0.8, bf), (-half - 0.8, br)):
        shape = car["badge"]
        if shape in ("disc", "oval"):
            put(B, "car_badge_disc", CYL, M["car_chrome"], car, lx, 0.0, lz, 8.0 if shape == "disc" else 12.0,
                8.0 if shape == "disc" else 7.0, 1.2, pitch=90.0, shadow=False)
        elif shape == "diamond":
            put(B, "car_badge", CUBE, M["car_chrome"], car, lx, 0.0, lz, 1.2, 9.0, 9.0, roll=45.0, shadow=False)
        elif shape == "twin":
            for ly in (-3.5, 3.5):
                put(B, "car_badge", CUBE, M["car_chrome"], car, lx, ly, lz, 1.2, 2.4, 9.0, shadow=False)
        elif shape == "bar":
            put(B, "car_badge", CUBE, M["car_chrome"], car, lx, 0.0, lz, 1.2, 20.0, 3.0, shadow=False)
        else:
            put(B, "car_badge", CUBE, M["car_chrome"], car, lx, 0.0, lz, 1.2, 8.0, 8.0, shadow=False)
    if k["wm"] is not None:
        put(B, "car_badge", CUBE, M["car_chrome"], car, -half - 0.7, 0.0, k["wm"], 1.0, 4.2 * WORDMARK[kind], 2.2,
            shadow=False)


def pick_car(rng, x, y, yaw, moving):
    lux = rng.random() < LUX_SHARE
    kinds = LUX_KINDS if lux else STD_KINDS
    if moving:
        kinds = [kw for kw in kinds if kw[0] != "bigsuv"] or [("gt", 1.0)]   # the widest stays at the kerb
    kind = wchoice(rng, kinds)
    paint = wchoice(rng, PAINT_LUX if lux else PAINT_STD)
    badge = rng.choice(BADGES[kind] if kind in BADGES else BADGES["std"])
    return {"x": x, "y": y, "yaw": yaw, "kind": kind, "paint": paint, "badge": badge, "lux": lux}


def place_car(B, M, G, clear, W, car, what, margin=10.0):
    k = KINDS[car["kind"]]
    g = surface(car["x"], car["y"], W["road_z"], 20.0, 20.0)
    if g is None:
        return False
    car["z"] = g
    c, s = abs(math.cos(math.radians(car["yaw"]))), abs(math.sin(math.radians(car["yaw"])))
    hl, hw = k["len"] / 2.0 + 5.0, k["bw"] + 3.0
    hx, hy = c * hl + s * hw, s * hl + c * hw
    if not box_clear(clear, car["x"], car["y"], hx, hy, g + 4.0, g + 200.0, what, margin=margin):
        return False
    build_car(B, M, G, car)
    box_claim(clear, car["x"], car["y"], hx, hy, g, g + 200.0)
    return True


PARK_LANE = 230.0         # the kerb lane kept for parked cars on a street the json marks as having parking
PARK_CW_MIN = 1800.0      # a carriageway this wide has parking when the json does not say (job 48's 20 m section)
LANE_W = 375.0            # a moving lane (city_grid.LANE; job 48 paints its lane lines on it)


def lanes(W):
    """Both lanes of every street with a carriageway 6 m or wider: name, street, axis, centre line, kerb line, dir,
    yaw, side, the moving cars' offset from the centre, the parked cars' offset (or None), lo..hi and the cuts on it.
    Driving on the right (street_traffic.py's DRIVE_RIGHT; +y is to the right of +x): northbound keeps the west
    half, eastbound the north half."""
    out = []
    for s in W["streets"]:
        cw = s["cw"]
        if cw is None:
            continue
        ax = s["axis"]
        half = ((cw[1] - cw[0]) if ax == "y" else (cw[3] - cw[2])) / 2.0
        if half < 300.0:
            log("  street %s: carriageway %.1f m, too narrow for two lanes of cars" % (s["name"], 2 * half / 100.0))
            continue
        lo, hi = along_of(ax, cw)
        if ax == "y" and (cw[0] + cw[1]) / 2.0 < RW_X:
            continue
        if ax == "x":
            lo = max(lo, RW_X + 300.0)
        if hi - lo < 1500.0:
            continue
        cuts = [along_of(ax, j) + ("junction",) for j in W["junctions"] if overlaps(j, cw)]
        cuts += [along_of(ax, c) + ("crossing",) for c in W["crossings"] if overlaps(c, cw)]
        cuts += [along_of(ax, q) + ("band",) for q in W["bridges"] + W["water"] + W["banks"] if overlaps(q, cw, -1.0)]
        cuts += [along_of(ax, o["cw"]) + ("street",) for o in W["streets"]
                 if o is not s and o["cw"] is not None and overlaps(o["cw"], cw)]
        a0, a1 = along_of(ax, cw)      # a raised end (bollards at a bank, a hill or the west walk) and its ramp
        if s["ends"][0] in ("E", "edge"):
            cuts.append((a0 - 1.0, a0 + RAISED_END, "end"))
        if s["ends"][1] in ("E", "edge"):
            cuts.append((a1 - RAISED_END, a1 + 1.0, "end"))
        cuts = merge_cuts(cuts)
        parking = s["parking"] and half - PARK_LANE >= 280.0
        if s["parking"] and not parking:
            log("  street %s: marked for parking, but its %.1f m carriageway leaves no moving lane beside a parking "
                "lane; no parked cars" % (s["name"], 2 * half / 100.0))
        room = half - PARK_LANE if parking else half
        # job 48 paints two 3.75 m lanes each way (dashed at 3.75 m, the parking edge at 7.5 m): moving cars keep to
        # the middle of the outer lane, never on a lane line; a narrower carriageway gets the middle of what is left
        mv = 1.5 * LANE_W if room >= 2.0 * LANE_W - 20.0 else room / 2.0
        if ax == "y":
            c = (cw[0] + cw[1]) / 2.0
            sides = [("NB", cw[0], 1.0, 90.0, -1.0), ("SB", cw[1], -1.0, 270.0, 1.0)]
        else:
            c = (cw[2] + cw[3]) / 2.0
            sides = [("EB", cw[3], 1.0, 0.0, 1.0), ("WB", cw[2], -1.0, 180.0, -1.0)]
        for tag, kerb, d, yaw, side in sides:
            out.append({"name": "%s %s" % (s["name"], tag), "street": s["name"], "axis": ax, "centre": c,
                        "kerb": kerb, "dir": d, "yaw": yaw, "side": side, "mv": mv,
                        "park": (half - PARK_IN) if parking else None, "lo": lo, "hi": hi, "cuts": cuts})
    return out


def merge_cuts(cuts):
    """Overlapping cuts as one; the merged cut takes the strongest kind."""
    rank = {"junction": 3, "band": 2, "end": 2, "street": 1, "crossing": 0}
    out = []
    for c0, c1, k in sorted(cuts):
        if out and c0 <= out[-1][1] + 1.0:
            p0, p1, pk = out[-1]
            out[-1] = (p0, max(p1, c1), pk if rank[pk] >= rank[k] else k)
        else:
            out.append((c0, c1, k))
    return out


def lane_at(ln, s, off):
    return (off, s) if ln["axis"] == "y" else (s, off)


def in_free(ln, a, b):
    if a < ln["lo"] + CAR_END_PAD * 0.5 or b > ln["hi"] - CAR_END_PAD * 0.5:
        return False
    return not any(c0 < b and a < c1 for c0, c1, _k in ln["cuts"])


def queues(B, M, G, clear, W, ls, rng):
    """Cars waiting at the junctions and crossings: the first car's front short of the stop line, one or two behind."""
    n = 0
    for ln in ls:
        d = ln["dir"]
        for c0, c1, kind in ln["cuts"]:
            if kind not in ("junction", "crossing"):
                continue
            front = (c0 if d > 0 else c1) - d * (STOP_GAP_JUNCTION if kind == "junction" else STOP_GAP_CROSSING)
            for k in range(3):
                if k and rng.random() > (0.65 if k == 1 else 0.35):
                    break
                off = ln["centre"] + ln["side"] * ln["mv"]
                car = pick_car(rng, 0.0, 0.0, ln["yaw"], True)
                half = KINDS[car["kind"]]["len"] / 2.0
                s = front - d * half
                if not in_free(ln, s - half, s + half):
                    break
                car["x"], car["y"] = lane_at(ln, s, off)
                if not place_car(B, M, G, clear, W, car, "car at the stop line on %s" % ln["name"], margin=4.0):
                    break
                n += 1
                front = s - d * (half + rng.uniform(*QUEUE_GAP))
    stat("cars_queued", n)
    return n


def moving(B, M, G, clear, W, ls, rng):
    """Moving cars in every lane between the junctions, crossings, bridges and other streets."""
    n = 0
    pads = {"junction": CAR_JUNCTION_PAD, "crossing": CAR_CROSS_PAD, "band": CAR_CROSS_PAD, "street": CAR_CROSS_PAD,
            "end": CAR_RAMP_PAD}
    for ln in ls:
        cuts = [(c0, c1, pads[k]) for c0, c1, k in ln["cuts"]]
        for f0, f1 in cut_out(ln["lo"] + CAR_END_PAD, ln["hi"] - CAR_END_PAD, cuts):
            s = f0 + rng.uniform(300.0, 1200.0)
            while s < f1 - 300.0:
                if rng.random() < 0.7:
                    off = ln["centre"] + ln["side"] * (ln["mv"] + rng.uniform(-8.0, 8.0))
                    x, y = lane_at(ln, s, off)
                    car = pick_car(rng, x, y, ln["yaw"] + rng.uniform(-0.8, 0.8), True)
                    if place_car(B, M, G, clear, W, car, "moving car %s %.0f" % (ln["name"], s), margin=4.0):
                        n += 1
                s += rng.uniform(1300.0, 2800.0)
    stat("cars_moving", n)
    return n


def parked(B, M, G, clear, W, ls, stop_zones, rng):
    """Cars parked at the kerb, nose to tail, on streets the json marks as having parking: off the junctions,
    crossings, driveways and bus stops."""
    n = 0
    pads = {"junction": CAR_JUNCTION_PAD, "crossing": CAR_CROSS_PAD, "band": CAR_CROSS_PAD, "street": CAR_CROSS_PAD,
            "end": CAR_RAMP_PAD}
    for ln in ls:
        if ln["park"] is None:
            continue
        cuts = [(c0, c1, pads[k]) for c0, c1, k in ln["cuts"]]
        cuts += [(z0, z1, 0.0) for st, sg, z0, z1 in stop_zones if st == ln["street"] and sg == ln["side"]]
        off = ln["centre"] + ln["side"] * ln["park"]
        for f0, f1 in cut_out(ln["lo"] + CAR_END_PAD, ln["hi"] - CAR_END_PAD, cuts):
            s = f0 + rng.uniform(50.0, 300.0)
            while True:
                car = pick_car(rng, 0.0, 0.0, ln["yaw"], False)
                half = KINDS[car["kind"]]["len"] / 2.0
                if s + 2 * half > f1:
                    break
                if rng.random() < 0.72:
                    car["x"], car["y"] = lane_at(ln, s + half, off)
                    if place_car(B, M, G, clear, W, car, "parked car %s %.0f" % (ln["name"], s), margin=4.0):
                        n += 1
                s += 2 * half + rng.uniform(100.0, 250.0)
    stat("cars_parked", n)
    return n


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in EAS.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        EAS.destroy_actor(a)
    log("destroyed %d old %s* actors (only my own)" % (len(gone), P))
    W = read_json()
    keep_off(W)
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    _IGNORE[:] = hidden_actors()
    log("traces skip %d actors (own and hidden)" % len(_IGNORE))
    inlet = inlet_actors()
    M, G = load_assets()
    rng = random.Random(SEED)
    B = Batch()
    log("people: none placed (no person mesh on main, and no toy figures)")

    blocks = plan_blocks(W)
    # 1. the park
    park_blk = None
    for cand in park_candidates(W, blocks):
        ref = cand["z"] if cand["z"] is not None else W["lot_z"]
        gz, lo, why = park_ground(W, cand["rect"], ref, inlet)
        if gz is None:
            log("  park on %s not possible: %s" % (cand["name"], why))
            continue
        park(B, M, G, clear, W, cand, gz, lo, rng)
        park_blk = cand
        break
    if park_blk is None:
        log("no park built: no block's ground takes it")
    # 2. the residential blocks, then cafe seating in front of their cafes
    names, counters, cafes = [BUILDING_NAMES, 0], {"shop": 0}, []
    for blk in blocks:
        if blk is park_blk:
            continue
        build_block(B, M, G, clear, W, blk, rng, names, inlet, counters, cafes)
    for c in cafes:
        shop_cafe(B, M, clear, c, rng)
    log("buildings: %d built, %d skipped; %d shops, %d cafes with seating, %d courtyard gardens" % (
        STATS.get("buildings", 0), STATS.get("buildings_skipped", 0), STATS.get("shops", 0), STATS.get("cafes", 0),
        STATS.get("gardens", 0)))
    # 3. street life on job 48's streets
    rs = sidewalk_runs(W)
    stop_zones = furnish_streets(B, M, G, clear, W, rs, rng)
    kidx = [0]
    for e in waterfront_edges(W):
        for a0, a1, z in rail_runs(W, clear, e):
            railing(B, M, clear, e, a0, a1, z)
        festoon(B, M, clear, W, e, kidx)
    log("waterfront: %d m of railing, %d string-light posts, %d bulbs" % (
        STATS.get("railing_m", 0), STATS.get("festoon_posts", 0), STATS.get("festoon_bulbs", 0)))
    ls = lanes(W)
    queues(B, M, G, clear, W, ls, rng)
    moving(B, M, G, clear, W, ls, rng)
    parked(B, M, G, clear, W, ls, stop_zones, rng)
    log("cars: %d queued at stop lines, %d moving, %d parked" % (
        STATS.get("cars_queued", 0), STATS.get("cars_moving", 0), STATS.get("cars_parked", 0)))

    B.flush()
    log("built: %s; %d glass bodies; %d lights (no shadows)" % (
        ", ".join("%s %d" % kv for kv in sorted(STATS.items())) or "nothing", MADE["skins"], LIGHTS[0]))
    log("skipped %d spots that were not clear" % clear.skipped)


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
