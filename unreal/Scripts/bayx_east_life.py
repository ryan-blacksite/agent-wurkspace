"""bayx_east_life: job 44 of the office swarm, the Neon District on the east pad: street life on job 42's streets,
quays and canal promenades, beside job 43's towers and clubs: holographic signs, sports cars, lit palms, string
lights, benches, bus stops, cafe seating at the lounges, wet-look paving, and small lit boats on the canal.

SWARM.md job 44, word for word:
    "**Picture to match:** blacksite-comms `references/city/neon-district.png`. Falling short of it gets the hand-in
    sent back.
    Holographic-looking signs over the streets and plazas (glowing glass panels with invented abstract graphics, no
    brands), sports cars on the curving roads and at the club doors, palms with uplit trunks in planters, people, small
    lit boats on the canal, light pooled on the wet-look paving. Then, on the east pad's streets and sidewalks: parked
    and moving cars in the lanes, palms and street trees in grates between the lamps, benches, bins, bus stops, cafe
    seating outside the lit shops, string lights along the waterfront walk, railings at the water edge. Never on
    crossings or junctions; keep a 2 m walking lane clear."
SWARM.md table row: "The Neon District: invented holographic signs, sports cars, lit palms, people, boats".
SWARM.md, the Neon District theme, word for word:
    "Ryan: "a little bit sci-fi, but also still realistic ... neon lights everywhere ... the badass catwalk that runs
    over the city ... globe in the middle with multiple layers of like clubs where you hang out and hear different
    kinds of music ... the little river that runs through it ... apartments on the left ... and on the right." Picture:
    `references/city/neon-district.png`. Clubs (each a different look, glowing signs and light strips on the facades),
    a hotel with a rooftop pool club, a late-night spa, lounges. It should glow the most of any district after the
    Strip. Upscale, never seedy: no strip clubs, no red light. Reached across the bay by boat for now."
"The Neon District: where the night ends. Clubs, rooftop pool club, late spa, signs glowing. Not a red light district,
no strip clubs."

Where (read at run time from job 42's bayx_east_blocks.json, never copied): the east pad, x 24000..40000,
y -10000..12000: Lumen Avenue (north-south), South Quay Street, Harbour Light Drive, their sidewalks, the waterfront
walks inside out_seawall's coping, and the two canal promenades either side of job 71's water band (y -1000..1000).
Job 42's lamps come from the same file. Job 43's club, lounge and lobby signs (TextRender actors bxet_sign_*) are read
from the level; job 69's globe and job 70's catwalk are never read, only cleared round.

What it builds (label prefix bxel_, folder Bay/East/Life, new assets only in /Game/Bay/East/Life):
- Holographic signs, all on the street side of the plots (on sidewalks, promenades or over the carriageway, never
  past a block line): two gantries over Lumen Avenue, one each side of the canal (slim dark posts on the kerb strips,
  a beam 7 m up, three floating glass panels with invented abstract graphics and a coloured light washing the wet
  road under them); blade signs on posts at the kerb of the avenue and the two cross streets, a glowing glass blade
  from 3 m to 5.6 m up; and freestanding holo totems on the canal promenades (a glass slab floating over a lit
  projector plinth). Graphics are rings, chevrons, level bars, orbits, waves and dot grids in teal, pink, violet,
  ice and gold on tinted glass: no words, names or logos.
- Palms with uplit trunks: in steel grates between job 42's street lamps on every sidewalk (midway between two lamps,
  or between a lamp and the end of a stretch, 9 m short of every junction), each with an in-ground lens and a
  shadowless warm uplight, moved along the sidewalk where its crown would meet another job's palm (job 69's plaza
  palms); and in stone planters with a teal light lip on the canal promenades, every 7 m but at least 4.5 m along
  from job 42's lanterns (a slot nearer one moves off it), so no crown hangs over a lantern head, each with a cool
  white uplight. Every palm keeps its crown (at least 4 m from the trunk) clear of job 70's catwalk columns: it
  moves along, or is left out where it cannot. Street trees are left out: the Neon theme's tree is the palm, and
  street_traffic.py's broadleaf builder is a long routine this job would have to fork.
- Benches (pale composite slats, black frames) beside the palms and facing the water on the promenades and the
  waterfront walks, a steel bin beside every street lamp (behind it where its side is a dropped kerb), and four bus
  stops (glass shelter, lit panel with an abstract graphic, a route totem with an invented stop name), one on each
  side of Lumen Avenue and one on each cross street.
- Cars from street_traffic.py's meshes and paints, mostly sports cars (coupes and grand tourers) and big SUVs, the
  rest saloons and hatchbacks: moving in both lanes of every street (driving on the right, as street_traffic.py:
  +y is to the right of +x, so eastbound keeps the north half and northbound the west half), queued at job 42's
  stop bars on the approaching lanes, and pulled in at the kerb outside the clubs and the hotel and landmark lobbies
  that face a street, hazard lights on. There is no general kerb parking: the 10 m carriageways have 1.1 m
  shoulders, so a parked car would stand 70 cm over job 42's edge line into the lane; the drop-offs at the doors
  are the parked cars. No car on a junction or a crossing (8 m clear of a junction moving, 3 m of a mid-block
  crossing), on the canal band (job 71's bridge), on the raised street ends or across job 42's driveway.
- Cafe seating outside the lounges (job 43's warm-lit graphite bars): two bistro tables with chairs, candles and navy
  parasols on the walk in front of each, never in job 43's forecourt: in the sidewalk's furniture strip on a street,
  past the planters on a canal promenade, by the benches on a waterfront walk.
- String lights along the waterfront walks (west, east and the north walk on Harbour Light Drive): slim black posts
  every 10 m near the coping, warm and amber bulbs every 55 cm on a sagging wire.
- Railings at the water edge only where none stands yet, on job 42's coping (out_seawall's edge stone, at
  levels.coping_top): out_seawall's rail already guards the pad's west, north and east edges, so a stainless railing
  goes in only on a stretch with open water traced beyond the coping and no rail found over it (logged either way).
  A trace hit more than 1 cm over the water level is dry: tower_city_bay's rock apron (top -3746) round the slab's
  dry south corners is not open water, so no lone railing goes on that dry coping. The canal's banks and railings are
  job 71's.
- Wet-look paving: dark, glossy puddles in the gutters along the kerbs, on the sidewalks outside the club doors and
  on the promenades, each traced onto the surface under it, so the neon and the lamps reflect in them.
- Small lit boats on the canal (water taxis and day cruisers, bay_boats_detail.py's hull meshes and gel coats, a
  warm cabin light line and a white anchor light), only once job 71 has cut the canal: the boats go where open water
  is traced across the hull's whole footprint, between the bridges.
Left out on purpose: people (left for proper character assets later); rope lines at
the club doors (they would stand in job 43's forecourts); and any lamp, lantern, bollard, drain or manhole (job 42's
77 lamps and lanterns, bollards, drains and manholes are already down).

Rules kept:
- Additions only: it destroys only its own bxel_* actors at the start and touches nothing else.
- Kept off, before any Clearance check: every block (job 43's 3 m forecourts lie inside the block lines, and block NE
  is job 69's globe plaza), job 42's driveways (the json's driveways), junctions, crossings and the bridge decks.
- Every piece or group is checked with one city_clear.Clearance (own prefix bxel_) before it is placed and claimed
  after, so it settles round whatever jobs 43, 69, 70 and 71 put down first. The pad stands in city_clear's bay
  rectangle, so the Clearance is made with allow_water=True, as jobs 42, 43 and 69 do; every piece also stands on a
  traced surface, so nothing lands on open water (the boats float at the water level). Checks for a footprint on
  the slab (inside the coping) leave out out_seawall's riprap (wallx_stones*, wallx_core): its stones and core
  panels lie in the water outside the wall face, but their tilted bounding boxes reach up to 1.4 m in over the slab
  top, past the coping, and would block the string-light posts on the waterfront walks.
- Ground-following: every piece stands on a traced surface (sidewalk, promenade, coping or asphalt), found by a
  short trace from 20-60 cm above the level job 42 wrote; a spot with no surface there is skipped and logged. The
  traces skip hidden actors, because job 42 hides the old pad towers but leaves their collision on.
- 2 m walking lane: sidewalk furniture stays within 1.85 m of the kerb on the 5 m sidewalks (palm grates 1.7 m,
  benches 1.6 m, bus shelters 1.85 m, cafe tables 1.6 m; the blade signs' glass and the parasols are overhead),
  promenade planters and benches within 4.1 m and cafe tables within 6.1 m of the water band on the 10 m promenades,
  waterfront benches and cafe tables within 2.9 m of the coping on the 5.6 m walks, the string-light posts within
  0.55 m of the coping; so every walk keeps at least 2 m clear.
- Needs job 42 (its json next to this script; stops with an error if it is missing). Job 43's signs are optional:
  without them the drop-offs and cafe seating are skipped and logged. Job 71's water is optional: without
  it the boats are skipped and logged.

No save step: whoever reviews the result saves it.
Run in the live editor (the PC session only, as RULES.md says), after jobs 42, 71, 43, 69 and 70:
    py "Scripts/bayx_east_life.py"
Log: bayx_east_life.txt next to this script.
"""
import json
import math
import os
import random
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

# ------------------------------------------------------------------ names and paths
P = "bxel_"
FOLDER = "Bay/East/Life"
ASSETS = "/Game/Bay/East/Life"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")
SEED = 4444

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PALM = "/Game/Exterior/Props/SM_ext_palm"           # ~9.5 m palm, pivot at the base (tower_exterior_props.py)

SL = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
BD = "/Game/Bay/BoatsDetail/"
EXISTING = {
    "steel": SL + "M_Lifex_BrushedSteel", "black": SL + "M_Lifex_Black", "wire": SL + "M_Lifex_Wire",
    "bulb_a": SL + "M_Lifex_BulbWarm", "bulb_b": SL + "M_Lifex_BulbAmber", "lens": SL + "M_Lifex_UplightLens",
    "tabletop": SL + "M_Lifex_TableTop", "candle": SL + "M_Lifex_Candle", "lampglow": SL + "M_Lifex_LampGlow",
    "capglow": SL + "M_Lifex_BollardCap", "umb_navy": SL + "M_Lifex_UmbNavy",
    "planter": SL + "M_Lifex_PlanterStone", "soil": SL + "M_Lifex_Soil",
    "grate": TR + "M_Traf_Grate", "white": "/Game/Materials/CEO/M_Break_White",
    "shelter_glass": "/Game/City/Furniture/M_Furn_Glass", "darkmetal": "/Game/City/Furniture/M_Furn_DarkMetal",
    # cars (street_traffic.py)
    "car_glass": TR + "M_Traf_Glass", "car_trim": TR + "M_Traf_Trim", "car_plate": TR + "M_Traf_Plate",
    "car_chrome": TR + "M_Traf_Chrome", "car_head": TR + "M_Traf_Head", "car_tail": TR + "M_Traf_Tail",
    "car_tyre": TR + "M_Traf_Tyre", "car_rim_std": TR + "M_Traf_Rim_std", "car_rim_lux": TR + "M_Traf_Rim_lux",
    # boats (bay_boats_detail.py)
    "gel_white": BD + "M_Boatd_GelWhite", "gel_grey": BD + "M_Boatd_GelGrey", "gel_navy": BD + "M_Boatd_GelNavy",
    "boat_glass": BD + "M_Boatd_Glass", "stainless": BD + "M_Boatd_Stainless", "antifoul": BD + "M_Boatd_Antifoul",
}
BOAT_MESH = {"bottom": BD + "SM_Boatd_HullBottom", "stripe": BD + "SM_Boatd_HullStripe",
             "top": BD + "SM_Boatd_HullTopsides", "deck": BD + "SM_Boatd_HullDeck", "cabin": BD + "SM_Boatd_Cabin",
             "cabglass": BD + "SM_Boatd_CabinGlass"}

# ------------------------------------------------------------------ sizes (cm)
LAMP_IN = 70.0            # job 42's street lamps stand 70 cm in from the kerb face
PALM_IN = 110.0           # palm grate centre from the kerb (the grate spans 50..170)
BENCH_IN = 122.0          # bench centre from the kerb (it spans about 87..157)
BLADE_IN = 90.0           # blade sign post from the kerb; its glass runs 30..150 from the kerb, 3 m up
GANTRY_IN = 90.0          # gantry posts from the kerb, on both sidewalks
STOP_IN = 105.0           # bus shelter centre from the kerb (it spans 25..185)
POST_IN = 45.0            # string-light posts from the coping's inner edge on the waterfront walks
PROM_PLANTER_IN = 330.0   # promenade palm planters and benches from the water band's edge (job 42's lanterns: 150)
PROM_STEP = 700.0         # promenade palm planters this far apart
PROM_SHIFTS = (0.0, -300.0, 300.0)   # how far along a promenade palm may move off a catwalk column
WALK_BENCH_IN = 240.0     # waterfront walk benches from the coping (job 42's lanterns: 110)
RAIL_H = 107.0
FESTOON_STEP = 1000.0
WATER_Z = -3750.0         # bay water surface (district_plan.WATER_Z); job 71's canal water is at bay height
WET_TOL = 6.0             # a trace hit down to this under the water level (or no hit) is open water
DRY_OVER = 1.0            # ... and a hit more than this over it is dry (tower_city_bay's rock apron, top -3746)
PROM_LANTERN_CLEAR = 450.0   # promenade palm planters at least this far along from job 42's lanterns (crowns ~4.2 m)
PALM_CROWN = 475.0        # SM_ext_palm's crown radius at scale 1 (its bounds: about 9.5 m across)
COLUMN_CLEAR = 400.0      # a palm's centre at least this far (and never nearer than its own crown radius) from any
                          # part of job 70's catwalk columns (ncwx_col_*), so no frond reaches into a column
# out_seawall's riprap on the slab's water faces: tilted stones and sloped core panels whose bounding boxes reach up to
# about 1.4 m in over the slab top, though the stones themselves lie in the water outside the wall face
RIPRAP = ("wallx_stones", "wallx_core")
INNER = [None]            # job 42's pad.inner (inside out_seawall's coping), set in run()
JUNCTION_PAD = 900.0      # sidewalk furniture this far off a junction (its zebras, dropped kerbs and corners)
CROSS_PAD = 300.0         # ... and off a mid-block crossing, a street end, the canal corridor or another street
STOP_NAMES = ["LUMEN CANAL", "ORBIT GARDENS", "SOUTH QUAY", "HARBOUR LIGHT"]
LOUNGE_WORDS = re.compile(r"\b(LOUNGE|BAR|ROOM|HOUR|TIDEWATCH|ANTHRACITE|GLOW|LIGHT)\b|&|\bAND\b")
# job 43's invented club and lounge names (as merged in #264); other signs are classed by LOUNGE_WORDS
CLUBS_43 = {"VELVET ORBIT", "KALEIDOSCOPE HALL", "NOCTAVIA", "CRYSTALLINE", "MOONWAKE", "PARHELION", "GLOWTIDE",
            "ECHO CHAMBER", "THE LAMPWICK", "CHROMAWAVE"}
LOUNGES_43 = {"VITRINE BAR", "BLUE HOUR", "MOTH & MOON", "TIDEWATCH", "LOWLIGHT BAR", "SALT AND NEON", "THE ANTHRACITE",
              "VELOUR ROOM", "WISTERIA ROOM", "HARBOUR GLOW", "LATE LIGHT", "DUSK LOUNGE"}
VALET_LOBBIES = {"ORVANE", "HELIX ONE"}         # the hotel and the landmark: cars pull in at their doors too

# cars: street_traffic.py's types (car-local cm, x forward), only the fields the assembly needs
KINDS = {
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
LUX_KINDS = [("coupe", 40.0), ("gt", 40.0), ("bigsuv", 20.0)]
PAINT_STD = [("white", 3.0), ("black", 3.5), ("silver", 3.0), ("graphite", 3.0), ("grey", 2.0), ("navy", 1.5),
             ("blue", 1.0)]
PAINT_LUX = [("perla", 3.0), ("nero", 3.5), ("grigio", 2.5), ("argento", 2.0), ("notte", 2.0), ("arancio", 0.6),
             ("verde", 0.4)]
BADGES = {"std": ["disc", "bar", "square"], "coupe": ["disc", "oval"], "gt": ["diamond", "twin"],
          "bigsuv": ["bar", "square"]}
WORDMARK = {"coupe": 6, "gt": 7, "bigsuv": 9}      # letters in the invented word mark (a chrome bar this long)
LUX_SHARE = 0.7           # the Neon District at night: mostly sports cars and big SUVs
LANE_C = 182.0            # moving car centre line from the carriageway's centre (job 42's lanes: 30..435)
DROP_IN = 112.0           # pulled-in car centre line from the kerb face (a 2.04 m big SUV keeps 10 cm off it)
CAR_JUNCTION_PAD = 800.0  # moving cars this far off a junction (its zebra and stop bar lie inside 140 cm)
CAR_CROSS_PAD = 300.0
CAR_END_PAD = 500.0       # ... and off the raised street ends
STOP_GAP_JUNCTION = 150.0  # queued car's front bumper beyond a junction's edge (job 42's stop bar: 100..140)
STOP_GAP_CROSSING = 200.0  # ... beyond a mid-block crossing's edge (its stop bar: 150..190)
QUEUE_GAP = (160.0, 260.0)

# boats on the canal: water taxis and day cruisers
BOATS = [(860.0, "white"), (1000.0, "navy"), (780.0, "white"), (940.0, "grey")]

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MEL = unreal.MaterialEditingLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
L = []
STATS = {}
LIGHTS = [0]


def log(msg):
    L.append(str(msg))
    print("BXEL", msg)


def stat(k, n=1):
    STATS[k] = STATS.get(k, 0) + n


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def to_world(x, y, yaw, lx, ly):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return x + c * lx - s * ly, y + s * lx + c * ly


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh + material."""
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
    """Instances queued by (part key, mesh, material); each becomes one ISM actor labelled bxel_<key>."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        # the material is part of the key: one part key often carries several (a neon ring and its dark mask disc,
        # one sign's glass in each palette), and keying on (key, mesh) alone painted them all the first one's colour
        self.q.setdefault((key, mesh, mat_id(mat)), (mat, [], shadow))[1].append(t)

    def box(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05:
            return
        self.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0,
                                      (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0), shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        z0, z1 = sorted((z0, z1))
        if z1 - z0 < 0.05 or r < 0.05:
            return
        self.add(key, CYL, mat, xform(x, y, (z0 + z1) / 2, 0.0, r / 50.0, r / 50.0, (z1 - z0) / 100.0), shadow)

    def ell(self, key, mat, x, y, z0, z1, rx, ry, yaw, shadow=True):
        """A flat elliptical disc (a puddle): rx along yaw, ry across it."""
        self.add(key, CYL, mat, xform(x, y, (z0 + z1) / 2, yaw, rx / 50.0, ry / 50.0, (z1 - z0) / 100.0), shadow)

    def sphere(self, key, mat, x, y, z, r, shadow=True):
        self.add(key, SPHERE, mat, xform(x, y, z, 0.0, r / 50.0), shadow)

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

    def mesh(self, key, mesh, x, y, z, yaw, s, shadow=True):
        self.add(key, mesh, None, xform(x, y, z, yaw, s), shadow)

    def flush(self):
        n = 0
        groups = {}
        for k in self.q:
            groups.setdefault(k[0], []).append(k)
        for key in sorted(groups):
            ks = sorted(groups[key], key=lambda k: (str(k[1]), k[2]))
            for i, k in enumerate(ks):
                mat, ts, shadow = self.q[k]
                # a key with one mesh and material keeps its plain label; a shared key gets one actor per pair,
                # told apart by the material's name (and a number if two meshes share that material)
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

    def disc(self, key, mat, lx, ly, lz, r, t, shadow=False):
        """A disc of radius r and thickness t facing forward (its axis along lx)."""
        wx, wy = self.pt(lx, ly)
        self.B.add(key, CYL, mat, xform(wx, wy, self.z + lz, self.yaw, r / 50.0, r / 50.0, t / 100.0, pitch=90.0),
                   shadow)


def spot_up(label, x, y, z, cd, radius, cone=16.0, color=(255, 196, 130)):
    """A shadowless uplight (street_life.py's palm uplight)."""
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


def point_light(label, x, y, z, cd, radius, color=(255, 178, 110)):
    lamp = EAS.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = lamp.point_light_component
    for k, v in (("intensity", cd), ("attenuation_radius", radius), ("cast_shadows", False),
                 ("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))):
        c.set_editor_property(k, v)
    lamp.set_actor_label(P + label)
    lamp.set_folder_path(FOLDER + "/Lights")
    LIGHTS[0] += 1


def text(label, words, x, y, z, yaw, size, color=(240, 244, 248)):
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


# ------------------------------------------------------------------ materials
def _new_material(name):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path)
    if m is None:
        m = TOOLS.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create %s" % path)
    MEL.delete_all_material_expressions(m)
    return m


def _const(m, prop, val, y):
    k = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -250, y)
    k.set_editor_property("r", float(val))
    MEL.connect_material_property(k, "", prop)


def make_flat(name, rgb, rough, metal=0.0, glow=0.0, two_sided=False, spec=None):
    m = _new_material(name)
    if two_sided:
        m.set_editor_property("two_sided", True)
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


def make_holo(name, rgb, glow, opacity):
    """Holographic glass: two-sided translucent, tinted and glowing from within, a little more solid at grazing
    angles (city_shops' glass recipe with an emissive term)."""
    m = _new_material(name)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    for prop, val in (("used_with_instanced_static_meshes", True),
                      ("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log("  note: %s: %s not set (%s)" % (name, prop, e))
    c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    MEL.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    e = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 150)
    e.set_editor_property("constant", unreal.LinearColor(rgb[0] * glow, rgb[1] * glow, rgb[2] * glow, 1.0))
    MEL.connect_material_property(e, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    fr = MEL.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    a = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    a.set_editor_property("r", float(opacity))
    b = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    b.set_editor_property("r", float(min(0.9, opacity * 2.2)))
    lerp = MEL.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    MEL.connect_material_expressions(a, "", lerp, "A")
    MEL.connect_material_expressions(b, "", lerp, "B")
    MEL.connect_material_expressions(fr, "", lerp, "Alpha")
    MEL.connect_material_property(lerp, "", unreal.MaterialProperty.MP_OPACITY)
    _const(m, unreal.MaterialProperty.MP_ROUGHNESS, 0.05, 200)
    MEL.recompile_material(m)
    return m


NEON = {"teal": (0.0, 0.85, 0.78), "pink": (1.0, 0.16, 0.56), "violet": (0.56, 0.22, 1.0), "ice": (0.72, 0.88, 1.0),
        "gold": (1.0, 0.70, 0.30)}
NEON_LIGHT = {"teal": (60, 230, 210), "pink": (255, 70, 160), "violet": (150, 80, 255), "ice": (190, 225, 255),
              "gold": (255, 190, 100)}
PALETTES = [("teal", "pink", "ice"), ("pink", "violet", "ice"), ("violet", "teal", "gold"), ("ice", "teal", "pink"),
            ("teal", "gold", "violet"), ("pink", "ice", "teal")]       # (glass, ink a, ink b)


def load_materials():
    M, missing = {}, []
    for key, path in EXISTING.items():
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        M[key] = a
    meshes = {"palm": PALM}
    meshes.update(BOAT_MESH)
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
    G = {}
    for key, path in meshes.items():
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        G[key] = a
    if missing:
        raise RuntimeError("missing assets (should be on main): " + ", ".join(missing))
    made = 0
    M["slat"] = make_flat("M_Bxel_Slat", (0.40, 0.41, 0.42), 0.55)            # pale grey composite, no wood
    M["ink"] = make_flat("M_Bxel_HoloInk", (0.02, 0.04, 0.10), 0.3, glow=0.8)
    M["wet_road"] = make_flat("M_Bxel_WetAsphalt", (0.020, 0.021, 0.024), 0.05, spec=0.9)
    M["wet_pave"] = make_flat("M_Bxel_WetPaver", (0.055, 0.056, 0.060), 0.07, spec=0.9)
    M["hazard"] = make_flat("M_Bxel_Hazard", (1.0, 0.55, 0.12), 0.4, glow=6.0)
    made += 5
    for k, rgb in NEON.items():
        M["neon_" + k] = make_flat("M_Bxel_Neon_" + k.capitalize(), rgb, 0.4, glow=8.0)
        M["holo_" + k] = make_holo("M_Bxel_Holo_" + k.capitalize(), rgb, 1.6, 0.22)
        made += 2
    log("materials: %d existing loaded, %d made in %s; %d meshes found" % (len(EXISTING), made, ASSETS, len(G)))
    return M, G


# ------------------------------------------------------------------ the world: json, traces, job 43's signs
def _rect4(r):
    return tuple(float(v) for v in r)


def read_json():
    if not os.path.exists(BLOCKS_JSON):
        raise RuntimeError("bayx_east_blocks.json not found next to this script: job 42 (bayx_east_streets) must "
                           "run first and write it")
    with open(BLOCKS_JSON, "r", encoding="utf-8") as f:
        d = json.load(f)
    pad = d.get("pad") or {}
    lv = d.get("levels") or {}
    if not pad or not d.get("streets"):
        raise RuntimeError("bayx_east_blocks.json holds no pad or streets")
    top = float(pad.get("top", -3740.0))
    canal = d.get("canal") or {}
    W = {"pad": (float(pad["x0"]), float(pad["x1"]), float(pad["y0"]), float(pad["y1"])),
         "inner": _rect4(pad.get("inner") or (pad["x0"], pad["x1"], pad["y0"], pad["y1"])),
         "walk_z": float(lv.get("sidewalk_top", top + 20.5)), "road_z": float(lv.get("asphalt_top", top + 5.5)),
         "lot_z": float(lv.get("lot_top", top + 20.0)), "slab_z": top,
         "coping_z": float(lv.get("coping_top", top + 21.0)),
         "driveways": [dict(dw) for dw in d.get("driveways") or []],
         "streets": [{"name": s.get("name", "?"), "kind": s.get("kind", ""), "rect": _rect4(s["rect"]),
                      "cw": _rect4(s["carriageway"])} for s in d["streets"]],
         "blocks": [{"name": str(b.get("name")), "rect": (float(b["x0"]), float(b["x1"]), float(b["y0"]),
                                                          float(b["y1"])), "faces": b.get("faces") or {}}
                    for b in d.get("blocks") or []],
         "walks": [{"kind": w.get("kind", ""), "rect": _rect4(w["rect"])} for w in d.get("walks") or []],
         "junctions": [_rect4(j) for j in d.get("junctions") or []],
         "crossings": [_rect4(c) for c in d.get("crossings") or []],
         "corridor": _rect4(canal.get("corridor") or (0, 0, 0, 0)),
         "band": _rect4(canal.get("water_band") or (0, 0, 0, 0)),
         "promenades": [_rect4(p) for p in canal.get("promenades") or []],
         "bridges": [(b.get("kind", ""), float(b["x0"]), float(b["x1"])) for b in canal.get("bridges") or []],
         "lamps": [(float(a[0]), float(a[1]), str(a[2])) for a in d.get("lamps") or []]}
    log("json (%s): pad %s; %d streets, %d blocks, %d walks, %d junctions, %d crossings, %d promenades, %d lamps, "
        "%d driveways; sidewalk z %.1f, asphalt z %.1f, lot z %.1f, coping z %.1f"
        % (d.get("written_by", "?"), W["pad"], len(W["streets"]), len(W["blocks"]), len(W["walks"]),
           len(W["junctions"]), len(W["crossings"]), len(W["promenades"]), len(W["lamps"]), len(W["driveways"]),
           W["walk_z"], W["road_z"], W["lot_z"], W["coping_z"]))
    return W


_IGNORE = []


def hidden_actors():
    """Our own actors, and every actor whose meshes are all hidden (job 42's hidden old towers keep collision)."""
    out = []
    for a in EAS.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            out.append(a)
            continue
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def trace_z(x, y, z_from, z_to):
    """Top of the first visible thing between z_from and z_to at x, y (skipping our own, hidden, HLOD and landscape
    proxies); None on no hit."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ignore = list(_IGNORE)
    for _ in range(12):
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, z_from), unreal.Vector(x, y, z_to),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        a = t[9] if len(t) > 9 else None
        if a is not None and ("HLOD" in a.get_actor_label() or a.get_class().get_name().startswith("Landscape")):
            ignore.append(a)
            continue
        return t[5].z
    return None


def surface(x, y, ref, up=40.0, down=40.0):
    """The paved surface at x, y near the expected level ref (a short trace, so a canopy or a roof is never taken)."""
    return trace_z(x, y, ref + up, ref - down)


def is_water(x, y):
    """Open water at x, y: nothing to stand on between 3 m over and 3 m under the water level, or a hit at it. A hit
    more than DRY_OVER over the water level is dry ground, such as tower_city_bay's rock apron (top -3746) round the
    slab's dry south corners."""
    h = trace_z(x, y, WATER_Z + 300.0, WATER_Z - 300.0)
    return h is None or WATER_Z - WET_TOL <= h <= WATER_Z + DRY_OVER


def read_signs():
    """Job 43's lit signs (TextRender actors bxet_sign_*): dicts with use (club, lounge, lobby), words, x, y, z and
    yaw (the outward normal of the face the sign is on)."""
    out = []
    for a in EAS.get_all_level_actors():
        lb = a.get_actor_label()
        if not lb.startswith("bxet_sign_") or lb in ("bxet_sign_spa", "bxet_sign_parking"):
            continue
        try:
            words = str(a.text_render.get_editor_property("text")).strip()
        except Exception:  # noqa: BLE001
            continue
        loc, rot = a.get_actor_location(), a.get_actor_rotation()
        up = words.upper()
        if lb.startswith("bxet_sign_lobby_"):
            use = "lobby" if up in VALET_LOBBIES else None
        elif up in CLUBS_43:
            use = "club"
        elif up in LOUNGES_43 or LOUNGE_WORDS.search(up):
            use = "lounge"
        else:
            use = None
            log("  sign %s (%s): not a club or lounge name this job knows; nothing placed at it" % (lb, words))
        if use:
            out.append({"label": lb, "use": use, "words": words, "x": loc.x, "y": loc.y, "z": loc.z,
                        "yaw": round(rot.yaw / 90.0) * 90.0 % 360.0})
    return sorted(out, key=lambda s: s["label"])


def ism_instances(label):
    """World positions of every instance of the level's ISM actors whose label is `label` (job 47's reader)."""
    out = []
    for a in EAS.get_all_level_actors():
        if a.get_actor_label() != label:
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                out.append((t.translation.x, t.translation.y))
    return out


IRONWORK = []    # job 42's drain grates and manhole covers (x, y): puddles keep off them


# ------------------------------------------------------------------ the street model
def overlaps(a, b, tol=1.0):
    """Rectangles a and b (x0, x1, y0, y1) overlap or touch within tol."""
    return a[0] < b[1] + tol and b[0] < a[1] + tol and a[2] < b[3] + tol and b[2] < a[3] + tol


def along_of(axis, r):
    return (r[2], r[3]) if axis == "y" else (r[0], r[1])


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


def street_axis(s):
    cw = s["cw"]
    return "y" if (cw[3] - cw[2]) > (cw[1] - cw[0]) else "x"


def car_streets(W):
    return [s for s in W["streets"] if s["kind"] in ("avenue", "edge_street", "waterfront_drive")]


def sidewalk_runs(W, lamps):
    """Every sidewalk run of the avenue and the two cross streets: name, axis (the direction it runs), K (kerb line),
    sgn (+1/-1: the sidewalk lies on that side of K), strip (its rectangle), segs (usable along stretches: 9 m off a
    junction, 3 m off a crossing, the canal corridor, another street or the street's end), lamps (job 42's street
    lamps on it, along coordinates, sorted) and the street it belongs to."""
    inner = W["inner"]
    out = []
    for s in car_streets(W):
        ax, r, cw = street_axis(s), s["rect"], s["cw"]
        if ax == "y":
            sides = [("W", cw[0], -1.0, (r[0], cw[0], r[2], r[3])), ("E", cw[1], 1.0, (cw[1], r[1], r[2], r[3]))]
            lo, hi = r[2], r[3]
        else:
            sides = [("S", cw[2], -1.0, (r[0], r[1], max(r[2], inner[2]), cw[2])),
                     ("N", cw[3], 1.0, (r[0], r[1], cw[3], min(r[3], inner[3])))]
            lo, hi = cw[0] + 300.0, cw[1] - 300.0         # past the raised flush street ends
        for tag, K, sgn, strip in sides:
            cuts = [along_of(ax, j) + (JUNCTION_PAD,) for j in W["junctions"] if overlaps(j, strip)]
            cuts += [along_of(ax, c) + (CROSS_PAD,) for c in W["crossings"] if overlaps(c, strip)]
            if overlaps(W["corridor"], strip, -1.0):
                cuts.append(along_of(ax, W["corridor"]) + (CROSS_PAD,))
            cuts += [along_of(ax, o["rect"]) + (CROSS_PAD,) for o in W["streets"]
                     if o is not s and overlaps(o["rect"], strip, -1.0)]
            cuts += [along_of(ax, dr) + (150.0,) for dr, _st, _a, _k in driveway_rects(W) if overlaps(dr, strip, -1.0)]
            segs = [(a + (0.0 if a > lo + 1.0 else 300.0), b - (0.0 if b < hi - 1.0 else 300.0))
                    for a, b in cut_out(lo, hi, cuts)]
            segs = [(a, b) for a, b in segs if b - a >= 1000.0]
            line = K + sgn * LAMP_IN
            lm = sorted((y if ax == "y" else x) for x, y in lamps
                        if abs((x if ax == "y" else y) - line) < 25.0 and lo - 1.0 <= (y if ax == "y" else x) <= hi + 1.0)
            out.append({"name": "%s_%s" % (s["name"].replace(" ", ""), tag), "street": s, "axis": ax, "K": K,
                        "sgn": sgn, "strip": strip, "segs": segs, "lamps": lm})
    for r in out:
        log("  sidewalk %s: kerb %.0f, stretches %s, %d lamps" % (r["name"], r["K"], ", ".join(
            "%.0f..%.0f" % sg for sg in r["segs"]) or "none", len(r["lamps"])))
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


def is_clear_box(clear, cx, cy, hx, hy, z0, z1, what, margin=15.0):
    return clear_ok(clear, cx - hx, cx + hx, cy - hy, cy + hy, z0, z1, margin=margin, what=what)


def claim_box(clear, cx, cy, hx, hy, z0, z1):
    clear.claim(cx - hx, cx + hx, cy - hy, cy + hy, z0, z1)


def _rect(p, q):
    return min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1])


KEEP = []        # (what, rect): ground this job never builds on, filled by keep_off()


def driveway_rects(W):
    """Job 42's vehicle crossovers (the json's driveways, PR #228): the kerb span x0..x1 (or y0..y1) on the named
    street, as a rectangle from the kerb across that sidewalk to the street's edge, and the street they are on."""
    out = []
    for dw in W["driveways"]:
        st = next((s for s in W["streets"] if s["name"] == dw.get("street")), None)
        if st is None:
            log("  driveway %s: street %r not in the json; kept off its span anyway" % (dw, dw.get("street")))
        r = st["rect"] if st else W["pad"]
        if "kerb_y" in dw:
            k = float(dw["kerb_y"])
            y0, y1 = (r[2], k) if abs(k - r[2]) < abs(k - r[3]) else (k, r[3])
            out.append(((float(dw["x0"]), float(dw["x1"]), y0, y1), st, "x", k))
        elif "kerb_x" in dw:
            k = float(dw["kerb_x"])
            x0, x1 = (r[0], k) if abs(k - r[0]) < abs(k - r[1]) else (k, r[1])
            out.append(((x0, x1, float(dw["y0"]), float(dw["y1"])), st, "y", k))
        else:
            log("  driveway %s: no kerb line; ignored" % dw)
    return out


def keep_off(W):
    """Every block (job 43's 3 m forecourts lie inside the block lines, and block NE is job 69's globe plaza), job
    42's driveways, junctions, crossings and the bridge decks over the canal band."""
    KEEP[:] = [("block %s" % b["name"], b["rect"]) for b in W["blocks"]]
    KEEP.extend(("driveway on %s" % (st["name"] if st else "?"), r) for r, st, _ax, _k in driveway_rects(W))
    KEEP.extend(("junction", j) for j in W["junctions"])
    KEEP.extend(("crossing", c) for c in W["crossings"])
    band = W["band"]
    KEEP.extend(("%s bridge" % k, (x0, x1, band[2], band[3])) for k, x0, x1 in W["bridges"])
    log("keep off: %d blocks, %d driveways, %d junctions, %d crossings, %d bridge decks"
        % (len(W["blocks"]), len(W["driveways"]), len(W["junctions"]), len(W["crossings"]), len(W["bridges"])))


def kept(x0, x1, y0, y1):
    """The name of the keep-off ground this footprint enters, or None."""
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
    x0, x1, y0, y1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)
    inner = INNER[0]
    if inner is None or not (inner[0] - 0.5 <= x0 and x1 <= inner[1] + 0.5 and
                             inner[2] - 0.5 <= y0 and y1 <= inner[3] + 0.5):
        return clear.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what=what)
    # on the slab, inside the coping: out_seawall's riprap lies in the water outside the wall face, and only its
    # tilted bounding boxes reach in over the slab, so it is left out here (anything else still blocks)
    q = (x0, x1, y0, y1, min(z0, z1), max(z0, z1))
    why = clear.blocked_by(*q, margin=margin)
    if why is not None and str(why).startswith(RIPRAP):
        why = next((clear.boxes[i][1] for i in clear._hits(q, margin)
                    if not str(clear.boxes[i][1]).startswith(RIPRAP)), None)
    if why is None:
        return True
    clear.skipped += 1
    if what:
        log("skip %s: blocked by %s" % (what, why))
    return False


def crown_clash(clear, x, y, r, z0, z1):
    """Another job's palm (any obstacle box labelled *palm*) reaching z0..z1 whose crown, taken as a circle as wide as
    its bounds, meets a crown of radius r at x, y: its label, or None."""
    q = (x - r - 600.0, x + r + 600.0, y - r - 600.0, y + r + 600.0, z0, z1)
    for i in clear._hits(q, 0.0):
        b, who = clear.boxes[i]
        if "palm" not in str(who):
            continue
        ro = min(b[1] - b[0], b[3] - b[2]) / 2.0
        if math.hypot((b[0] + b[1]) / 2.0 - x, (b[2] + b[3]) / 2.0 - y) < r + ro:
            return who
    return None


def column_clash(clear, x, y, r, z0, z1):
    """A piece of job 70's catwalk columns (any obstacle box labelled ncwx_col*) reaching z0..z1 that comes within r
    of x, y in plan (measured to the nearest point of its box): its label, or None. Used with a palm's crown radius
    (at least COLUMN_CLEAR), so the crown, not just the trunk, keeps clear of the column."""
    q = (x - r, x + r, y - r, y + r, z0, z1)
    for i in clear._hits(q, 0.0):
        b, who = clear.boxes[i]
        if not str(who).startswith("ncwx_col"):
            continue
        dx = max(b[0] - x, 0.0, x - b[1])
        dy = max(b[2] - y, 0.0, y - b[3])
        if math.hypot(dx, dy) < r:
            return who
    return None


def palm_crown_clash(clear, x, y, r, z):
    """Another job's palm crown or a catwalk column in the way of a palm crown of radius r at x, y on ground z."""
    return (crown_clash(clear, x, y, r, z + 350.0, z + 800.0) or
            column_clash(clear, x, y, max(COLUMN_CLEAR, r), z + 1.0, z + 900.0))


# ------------------------------------------------------------------ holographic graphics
def graphic(f, M, lx, w, h, zc, motif, ink_a, ink_b, rng, key):
    """An invented abstract graphic on a panel face: f's lx is the panel's normal, lx the face offset (signed),
    w x h the face (ly across, lz up) centred at height zc. Each layer stands 0.15 cm further out than the last."""
    sg = 1.0 if lx >= 0.0 else -1.0
    A, Bm, D = M["neon_" + ink_a], M["neon_" + ink_b], M["ink"]
    t = 0.4
    mn = min(w, h)
    k = [0]

    def lay():
        k[0] += 1
        return lx + sg * 0.15 * k[0]

    if motif == "rings":
        r0 = 0.36 * mn
        zc2 = zc + 0.04 * h
        for r, mat in ((r0, A), (r0 * 0.8, D), (r0 * 0.6, Bm), (r0 * 0.42, D), (r0 * 0.16, A)):
            f.disc(key + "_disc", mat, lay(), 0.0, zc2, r, t)
    elif motif == "chevrons":
        ln, th = 0.40 * w, 0.06 * h
        for i in range(3):
            za = zc - 0.26 * h + i * 0.22 * h
            mat = A if i % 2 == 0 else Bm
            for side in (-1.0, 1.0):
                cy = side * math.cos(math.radians(38.0)) * ln / 2.0
                cz = za + math.sin(math.radians(38.0)) * ln / 2.0
                f.box(key + "_bar", mat, lay() if side < 0 else lx + sg * 0.15 * k[0], cy, cz, t, ln, th,
                      roll=side * -38.0, shadow=False)
    elif motif == "bars":
        n = 6
        bw = 0.09 * w
        z0 = zc - 0.36 * h
        lxb = lay()
        lxc = lay()
        for i in range(n):
            cy = -0.4 * w + (0.8 * w) * (i + 0.5) / n
            hh = h * rng.uniform(0.15, 0.72)
            f.box(key + "_bar", A, lxb, cy, z0 + hh / 2.0, t, bw, hh, shadow=False)
            f.box(key + "_cap", Bm, lxc, cy, z0 + hh + 0.05 * h, t, bw, 0.035 * h, shadow=False)
    elif motif == "orbit":
        f.disc(key + "_disc", A, lay(), 0.0, zc, 0.17 * mn, t)
        lxo = lay()
        f.box(key + "_bar", Bm, lxo, 0.0, zc, t, 0.86 * w, 0.025 * h, roll=18.0, shadow=False)
        f.box(key + "_bar", D, lay(), 0.0, zc, t, 0.70 * w, 0.015 * h, roll=-12.0, shadow=False)
        ex = 0.43 * w * math.cos(math.radians(18.0))
        f.disc(key + "_disc", Bm, lay(), ex, zc - 0.43 * w * math.sin(math.radians(18.0)), 0.045 * mn, t)
    elif motif == "wave":
        for j, (mat, dz) in enumerate(((A, 0.08 * h), (Bm, -0.16 * h))):
            lxw = lay()
            n = 9
            for i in range(n):
                y0 = -0.42 * w + 0.84 * w * i / n
                y1 = -0.42 * w + 0.84 * w * (i + 1) / n
                z0 = zc + dz + 0.14 * h * math.sin(2.0 * math.pi * (i / n + 0.25 * j))
                z1 = zc + dz + 0.14 * h * math.sin(2.0 * math.pi * ((i + 1) / n + 0.25 * j))
                ln = math.hypot(y1 - y0, z1 - z0)
                ang = math.degrees(math.atan2(z1 - z0, y1 - y0))
                f.box(key + "_bar", mat, lxw, (y0 + y1) / 2.0, (z0 + z1) / 2.0, t, ln + 1.0, 0.03 * h,
                      roll=-ang, shadow=False)
    else:   # dot grid
        lxd = lay()
        cols, rows = 5, 6
        for i in range(cols):
            for j in range(rows):
                if rng.random() < 0.2:
                    continue
                cy = -0.38 * w + 0.76 * w * i / (cols - 1)
                cz = zc - 0.38 * h + 0.76 * h * j / (rows - 1)
                f.disc(key + "_dot", Bm if rng.random() < 0.3 else A, lxd, cy, cz, 0.035 * mn, t)


MOTIFS = ["rings", "chevrons", "bars", "orbit", "wave", "grid"]


def holo_panel(B, M, x, y, z0, yaw, w, h, pal, motif, rng, key, frame_mat=None, t=3.0, sides=(-1.0, 1.0)):
    """A glowing glass panel w wide, h tall and t thick, its bottom at z0, facing yaw, with a thin neon edge on top
    and bottom. sides says which faces carry the graphic (-1 and/or +1 along yaw); a panel laid against a solid case
    gets its graphic on the outer face only."""
    glass, ink_a, ink_b = pal
    f = Frame(B, x, y, 0.0, yaw)
    f.box(key + "_glass", M["holo_" + glass], 0.0, 0.0, z0 + h / 2.0, t, w, h, shadow=False)
    edge = frame_mat or M["neon_" + glass]
    for zz in (z0 + 0.8, z0 + h - 0.8):
        f.box(key + "_edge", edge, 0.0, 0.0, zz, t + 0.6, w + 1.0, 1.6, shadow=False)
    for side in sides:
        graphic(f, M, side * (t / 2.0 + 0.3), w * 0.9, h * 0.88, z0 + h / 2.0, motif, ink_a, ink_b, rng, key)


def blade_sign(B, clear, W, r, s, idx, rng):
    """A blade sign at the kerb: a slim dark post and a glowing glass blade from 3 m to 5.6 m, its face across the
    street so it reads to the traffic, reaching 30..150 cm from the kerb (over the furniture strip, never the plot)."""
    x, y = run_pt(r, s, BLADE_IN)
    g = surface(x, y, W["walk_z"])
    if g is None:
        return False
    if not is_clear_box(clear, x, y, 10.0, 10.0, g + 1.0, g + 300.0, "blade sign post at %.0f,%.0f" % (x, y), 8.0):
        return False
    c0, c1 = run_pt(r, s - 6.0, 28.0), run_pt(r, s + 6.0, 152.0)
    rc = _rect(c0, c1)
    if not clear_ok(clear, rc[0], rc[1], rc[2], rc[3], g + 295.0, g + 600.0, margin=10.0,
                          what="blade sign glass at %.0f,%.0f" % (x, y)):
        return False
    M = W["M"]
    B.box("blade_plate", M["darkmetal"], x - 14.0, x + 14.0, y - 14.0, y + 14.0, g, g + 2.0)
    B.box("blade_post", M["darkmetal"], x - 6.0, x + 6.0, y - 6.0, y + 6.0, g + 2.0, g + 600.0)
    ax = 0.0 if r["axis"] == "x" else 90.0          # the blade's face looks along the street
    cx, cy = run_pt(r, s, 90.0)
    pal = PALETTES[idx % len(PALETTES)]
    holo_panel(B, M, cx, cy, g + 300.0, ax, 116.0, 260.0, pal, MOTIFS[(idx * 5 + 1) % len(MOTIFS)], rng, "blade")
    for zz in (g + 296.0, g + 566.0):                                  # two arms from the post
        a0, a1 = run_pt(r, s, 30.0), run_pt(r, s, 150.0)
        B.seg3("blade_arm", M["darkmetal"], (a0[0], a0[1], zz), (a1[0], a1[1], zz), 3.0)
    claim_box(clear, x, y, 10.0, 10.0, g, g + 600.0)
    clear.claim(rc[0], rc[1], rc[2], rc[3], g + 295.0, g + 600.0)
    stat("blade_signs")
    return True


def gantry(B, clear, W, rw, re_, s, idx, rng):
    """A holo gantry over the avenue at along s: posts on both sidewalks' kerb strips, a beam 7 m up, three
    floating glass panels facing along the street, and a coloured light washing the road under them."""
    M = W["M"]
    pts = [run_pt(rw, s, GANTRY_IN), run_pt(re_, s, GANTRY_IN)]
    gs = [surface(px, py, W["walk_z"]) for px, py in pts]
    if any(g is None for g in gs):
        log("  gantry at %.0f skipped: a sidewalk is missing under a post" % s)
        return False
    top = max(gs) + 760.0
    for (px, py), g in zip(pts, gs):
        if not is_clear_box(clear, px, py, 18.0, 18.0, g + 1.0, top, "gantry post at %.0f,%.0f" % (px, py), 10.0):
            return False
    span = _rect(pts[0], pts[1])
    pad = 30.0
    if rw["axis"] == "y":
        span = (span[0], span[1], s - pad, s + pad)
    else:
        span = (s - pad, s + pad, span[2], span[3])
    if not clear_ok(clear, span[0], span[1], span[2], span[3], max(gs) + 520.0, top + 10.0, margin=20.0,
                          what="gantry beam at %.0f" % s):
        return False
    pal = PALETTES[(idx * 2 + 1) % len(PALETTES)]
    for (px, py), g in zip(pts, gs):
        B.box("gantry_plate", M["darkmetal"], px - 26.0, px + 26.0, py - 26.0, py + 26.0, g, g + 3.0)
        B.box("gantry_post", M["darkmetal"], px - 15.0, px + 15.0, py - 15.0, py + 15.0, g + 3.0, top)
        # a light line up the face of each post that looks along the street
        for side in (-1.0, 1.0):
            if rw["axis"] == "y":
                B.box("gantry_post_neon", M["neon_" + pal[0]], px - 4.0, px + 4.0, py + side * 15.0,
                      py + side * 16.6, g + 60.0, top - 40.0, shadow=False)
            else:
                B.box("gantry_post_neon", M["neon_" + pal[0]], px + side * 15.0, px + side * 16.6, py - 4.0,
                      py + 4.0, g + 60.0, top - 40.0, shadow=False)
    (x0, y0), (x1, y1) = pts
    B.seg3("gantry_beam", M["darkmetal"], (x0, y0, top - 25.0), (x1, y1, top - 25.0), 40.0, ext=15.0)
    B.seg3("gantry_beam_neon", M["neon_" + pal[1]], (x0, y0, top - 46.0), (x1, y1, top - 46.0), 2.0)
    face = 90.0 if rw["axis"] == "y" else 0.0
    zp = max(gs) + 545.0
    for k, t in enumerate((0.22, 0.5, 0.78)):
        cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        w = 230.0 if k != 1 else 260.0
        holo_panel(B, M, cx, cy, zp, face, w, 150.0, (pal[k % 3], pal[(k + 1) % 3], pal[(k + 2) % 3]),
                   MOTIFS[(idx * 3 + k) % len(MOTIFS)], rng, "gantry")
        for dy in (-w * 0.4, w * 0.4):                                     # hangers from the beam
            hx, hy = to_world(cx, cy, face, 0.0, dy)
            B.cyl("gantry_hanger", M["steel"], hx, hy, zp + 150.0, top - 45.0, 0.8, shadow=False)
    for k, t in enumerate((0.3, 0.7)):
        point_light("gantry%d_%d" % (idx, k), x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, zp - 30.0, 420.0, 1600.0,
                    NEON_LIGHT[pal[k]])
    for (px, py), g in zip(pts, gs):
        claim_box(clear, px, py, 18.0, 18.0, g, top)
    clear.claim(span[0], span[1], span[2], span[3], max(gs) + 520.0, top + 10.0)
    stat("gantries")
    log("  holo gantry over %s at %.0f, panels %s" % (rw["street"]["name"], s, "/".join(pal)))
    return True


def holo_totem(B, clear, W, x, y, g, yaw, idx, rng, what):
    """A freestanding hologram: a dark plinth with a glowing slot, and a glass slab floating 20 cm over it."""
    M = W["M"]
    hx, hy = (20.0, 60.0) if abs(math.cos(math.radians(yaw))) > 0.5 else (60.0, 20.0)
    if not is_clear_box(clear, x, y, hx, hy, g + 1.0, g + 300.0, what, 12.0):
        return False
    f = Frame(B, x, y, g, yaw)
    f.box("totem_plinth", M["darkmetal"], 0.0, 0.0, 20.0, 28.0, 112.0, 40.0)
    f.box("totem_slot", M["neon_ice"], 0.0, 0.0, 40.4, 6.0, 100.0, 0.8, shadow=False)
    pal = PALETTES[(idx + 3) % len(PALETTES)]
    wx, wy = f.pt(0.0, 0.0)
    holo_panel(B, M, wx, wy, g + 60.0, yaw, 104.0, 220.0, pal, MOTIFS[(idx * 7 + 2) % len(MOTIFS)], rng, "totem")
    claim_box(clear, x, y, hx, hy, g, g + 300.0)
    stat("holo_totems")
    return True


# ------------------------------------------------------------------ street furniture
PALM_SHIFTS = (0.0, -350.0, 350.0, -700.0, 700.0)


def palm_grate(B, clear, W, r, s, idx, seg=None):
    """A palm in a 1.2 m steel grate with an in-ground lens and a shadowless warm uplight on the trunk. Where its
    crown would meet another job's palm (job 69's plaza palms) or come within COLUMN_CLEAR of a catwalk column (job
    70), it moves along the stretch (up to 7 m, and never within 3 m of a lamp). Returns the along position it went
    in at, or None."""
    sc = 0.72 + 0.06 * (idx % 3)
    last = None
    for d in PALM_SHIFTS:
        s2 = s + d
        if d and (seg is not None and not seg[0] + 120.0 <= s2 <= seg[1] - 120.0
                  or any(abs(s2 - la) < 300.0 for la in r["lamps"])):
            continue
        who = palm_crown_clash(clear, *run_pt(r, s2, PALM_IN), PALM_CROWN * sc, W["walk_z"])
        if who is None:
            if d:
                log("  palm on %s moved %.0f cm along, its crown clear of %s" % (r["name"], d, last))
            s = s2
            break
        last = who
    else:
        x, y = run_pt(r, s, PALM_IN)
        log("  palm at %.0f,%.0f skipped: its crown meets %s" % (x, y, last))
        return None
    x, y = run_pt(r, s, PALM_IN)
    g = surface(x, y, W["walk_z"])
    if g is None:
        log("  palm at %.0f,%.0f skipped: no sidewalk traced" % (x, y))
        return None
    if not is_clear_box(clear, x, y, 60.0, 60.0, g + 1.0, g + 700.0, "palm at %.0f,%.0f" % (x, y)):
        return None
    M = W["M"]
    B.box("grate", M["grate"], x - 60.0, x + 60.0, y - 60.0, y + 60.0, g - 2.0, g + 0.8)
    B.mesh("palm", W["G"]["palm"], x, y, g + 0.8, (s * 0.61 + idx * 47.0) % 360.0, sc)
    lx, ly = run_pt(r, s + 38.0, PALM_IN + 28.0)          # the lens sits in the grate, aimed up the trunk
    B.cyl("grade_uplight_ring", M["steel"], lx, ly, g + 0.8, g + 1.6, 9.0)
    B.cyl("grade_uplight_lens", M["lens"], lx, ly, g + 1.6, g + 2.1, 6.5, shadow=False)
    spot_up("palmup_%d" % idx, lx, ly, g + 6.0, 220.0, 1400.0)
    claim_box(clear, x, y, 60.0, 60.0, g, g + 700.0)
    stat("palms_grate")
    return s


def planter_scale(idx):
    return 0.78 + 0.05 * (idx % 3)


def palm_planter(B, clear, W, x, y, g, idx):
    """A palm in a 1.5 m stone planter with a teal light lip and a cool white uplight in the soil."""
    who = palm_crown_clash(clear, x, y, PALM_CROWN * planter_scale(idx), g)
    if who is not None:
        log("  palm planter at %.0f,%.0f skipped: its crown meets %s" % (x, y, who))
        return False
    if not is_clear_box(clear, x, y, 75.0, 75.0, g + 1.0, g + 750.0, "palm planter at %.0f,%.0f" % (x, y)):
        return False
    M = W["M"]
    h = 55.0
    B.box("planter_body", M["planter"], x - 75.0, x + 75.0, y - 75.0, y + 75.0, g, g + h - 6.0)
    for (a0, a1, b0, b1) in ((-75, 75, -75, -67), (-75, 75, 67, 75), (-75, -67, -67, 67), (67, 75, -67, 67)):
        B.box("planter_rim", M["planter"], x + a0, x + a1, y + b0, y + b1, g + h - 6.0, g + h)
    for (a0, a1, b0, b1) in ((-67, 67, -67, -66), (-67, 67, 66, 67), (-67, -66, -66, 66), (66, 67, -66, 66)):
        B.box("planter_lip_neon", M["neon_teal"], x + a0, x + a1, y + b0, y + b1, g + h - 5.0, g + h - 1.5,
              shadow=False)
    B.box("planter_soil", M["soil"], x - 66.0, x + 66.0, y - 66.0, y + 66.0, g + h - 6.0, g + h - 3.0)
    B.mesh("palm", W["G"]["palm"], x, y, g + h - 3.0, (idx * 71.0) % 360.0, planter_scale(idx))
    B.cyl("planter_uplight", M["lens"], x + 36.0, y, g + h - 3.0, g + h - 1.0, 5.5, shadow=False)
    spot_up("planterup_%d" % idx, x + 36.0, y, g + h + 4.0, 200.0, 1400.0, color=(200, 228, 255))
    claim_box(clear, x, y, 75.0, 75.0, g, g + 750.0)
    stat("palms_planter")
    return True


def bench(B, clear, W, x, y, g, yaw, tag):
    """A bench facing yaw: pale composite slats on a black sled frame."""
    hx, hy = (35.0, 100.0) if abs(math.cos(math.radians(yaw))) > 0.5 else (100.0, 35.0)
    if not is_clear_box(clear, x, y, hx, hy, g + 1.0, g + 90.0, "bench %s" % tag):
        return False
    M = W["M"]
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
    claim_box(clear, x, y, hx, hy, g, g + 90.0)
    stat("benches")
    return True


DROP_FLARE = 150.0        # job 42's dropped kerbs reach this far either side of a crossing along the kerb ...
DROP_DEPTH = 500.0        # ... and this far back from the kerb into the sidewalk (its SM_Grid_DropRamp: 445 cm)


def on_dropped_kerb(W, x, y, r):
    """True if a round footprint of radius r at x, y enters one of job 42's dropped kerbs, the ramps at either end of
    each crossing (a crossing's short side is its width along the kerb, its long side spans the carriageway)."""
    for c in W["crossings"]:
        if c[1] - c[0] >= c[3] - c[2]:      # spans the carriageway in x: the ramps are past its x ends
            zones = ((c[0] - DROP_DEPTH, c[0], c[2] - DROP_FLARE, c[3] + DROP_FLARE),
                     (c[1], c[1] + DROP_DEPTH, c[2] - DROP_FLARE, c[3] + DROP_FLARE))
        else:
            zones = ((c[0] - DROP_FLARE, c[1] + DROP_FLARE, c[2] - DROP_DEPTH, c[2]),
                     (c[0] - DROP_FLARE, c[1] + DROP_FLARE, c[3], c[3] + DROP_DEPTH))
        if any(x - r < z[1] and z[0] < x + r and y - r < z[3] and z[2] < y + r for z in zones):
            return True
    return False


def litter_bin(B, clear, W, x, y, tag):
    """A steel bin; never on a dropped kerb (its flat base would stand on the ramp)."""
    if on_dropped_kerb(W, x, y, 26.0):
        return False
    g = surface(x, y, W["walk_z"])
    if g is None or not is_clear_box(clear, x, y, 26.0, 26.0, g + 1.0, g + 100.0, "bin %s" % tag):
        return False
    M = W["M"]
    B.cyl("bin_base", M["black"], x, y, g, g + 4.0, 24.0)
    B.cyl("bin_body", M["steel"], x, y, g + 4.0, g + 88.0, 23.0)
    B.cyl("bin_band", M["black"], x, y, g + 70.0, g + 74.0, 23.6)
    B.cyl("bin_lid", M["black"], x, y, g + 88.0, g + 94.0, 24.5)
    B.cyl("bin_mouth", M["darkmetal"], x, y, g + 94.0, g + 95.0, 12.0)
    claim_box(clear, x, y, 26.0, 26.0, g, g + 100.0)
    stat("bins")
    return True


def bus_stop(B, clear, W, r, s, name, idx, rng):
    """A glass shelter 4 m long on the kerb side of the sidewalk, back to the buildings, open to the road: bench, a
    lit panel with an invented abstract graphic, a route totem with the stop's invented name."""
    yaw = run_yaw(r) + 180.0                      # the shelter faces the road
    x, y = run_pt(r, s, STOP_IN)
    g = surface(x, y, W["walk_z"])
    if g is None:
        return False
    hx, hy = (80.0, 215.0) if r["axis"] == "y" else (215.0, 80.0)
    if not is_clear_box(clear, x, y, hx, hy, g + 1.0, g + 300.0, "bus stop %s" % name):
        return False
    tx, ty = to_world(x, y, yaw, 30.0, -270.0)
    if not is_clear_box(clear, tx, ty, 10.0, 10.0, g + 1.0, g + 300.0, "bus stop totem %s" % name, 8.0):
        return False
    M = W["M"]
    f = Frame(B, x, y, g, yaw)            # lx toward the road, ly along the kerb
    for ly in (-195.0, 195.0):
        for lx in (-60.0, 55.0):
            f.box("stop_post", M["darkmetal"], lx, ly, 125.0, 6.0, 6.0, 250.0)
    f.box("stop_roof", M["white"], 0.0, 0.0, 256.0, 150.0, 410.0, 12.0)
    f.box("stop_roof_glow", M["lampglow"], 0.0, 0.0, 249.2, 100.0, 360.0, 1.6, shadow=False)
    f.box("stop_roof_neon", M["neon_teal"], 75.6, 0.0, 256.0, 1.2, 410.0, 2.0, shadow=False)
    f.box("stop_glass", M["shelter_glass"], -60.0, 0.0, 135.0, 1.2, 384.0, 210.0, shadow=False)        # back pane
    f.box("stop_glass", M["shelter_glass"], -8.0, -195.0, 135.0, 98.0, 1.2, 210.0, shadow=False)       # end pane
    f.box("stop_rail", M["darkmetal"], -60.0, 0.0, 30.0, 4.0, 386.0, 4.0)
    f.box("stop_rail", M["darkmetal"], -60.0, 0.0, 241.0, 4.0, 386.0, 4.0)
    for ly in (-120.0, 0.0, 120.0):
        f.box("stop_bench_leg", M["darkmetal"], -38.0, ly, 22.0, 30.0, 4.0, 44.0)
    f.box("stop_bench", M["slat"], -36.0, 0.0, 46.0, 36.0, 300.0, 4.0)
    # the lit panel at the other end: a dark case 10 cm thick, and on each of its faces a 1 cm glowing glass sheet
    # standing 1 mm proud of the case with its graphic on the outer side, so both faces read lit (a glass sheet at
    # the case's centre sat wholly inside it)
    f.box("stop_panel_case", M["darkmetal"], -2.5, 195.0, 135.0, 122.0, 10.0, 200.0)
    for side in (-1.0, 1.0):
        px, py = f.pt(-2.5, 195.0 + side * 5.6)
        holo_panel(B, M, px, py, g + 52.0, yaw + 90.0, 104.0, 168.0, PALETTES[idx % len(PALETTES)],
                   MOTIFS[(idx + 4) % len(MOTIFS)], rng, "stop_panel", t=1.0, sides=(side,))
    B.cyl("stop_totem", M["darkmetal"], tx, ty, g, g + 290.0, 5.0)
    tf = Frame(B, tx, ty, g, yaw)
    tf.box("stop_totem_sign", M["white"], 0.0, 0.0, 262.0, 4.0, 52.0, 52.0)
    tf.box("stop_totem_glow", M["neon_teal"], 0.0, 0.0, 262.0, 5.2, 46.0, 6.0, shadow=False)
    for sgn in (-1.0, 1.0):
        nx, ny = tf.pt(sgn * 2.6, 0.0)
        text("stop%d_%s" % (idx, "a" if sgn > 0 else "b"), name, nx, ny, g + 245.0, yaw if sgn > 0 else yaw + 180.0,
             6.5, color=(20, 40, 70))
    claim_box(clear, x, y, hx, hy, g, g + 300.0)
    claim_box(clear, tx, ty, 10.0, 10.0, g, g + 300.0)
    stat("bus_stops")
    return True


def furniture_slots(seg, lamps):
    """Palm slots on one sidewalk stretch: midway between two lamps 20-30 m apart, and midway between the stretch end
    and its last lamp (or across a lamp-free stretch) when that leaves 11 m or more."""
    u0, u1 = seg
    ls = [s for s in lamps if u0 < s < u1]
    anchors = [(u0, False)] + [(s, True) for s in ls] + [(u1, False)]
    out = []
    for (a, la), (b, lb) in zip(anchors, anchors[1:]):
        if la and lb:
            if 2000.0 <= b - a <= 3000.0:
                out.append((a + b) / 2.0)
        elif b - a >= 1100.0:
            out.append((a + b) / 2.0)
    return out


def furnish_streets(B, clear, W, rs, rng):
    """Palms between the lamps, a bench beside each palm, a bin beside each lamp, a blade sign beside every other
    lamp; two holo gantries over the avenue and a bus stop on each side of it and on each cross street, each in
    place of a palm. Returns the bus stop kerb zones (run name, s0, s1) the pulled-in cars keep clear of."""
    stop_zones = []
    slots = {r["name"]: [(seg, s) for seg in r["segs"] for s in furniture_slots(seg, r["lamps"])] for r in rs}
    taken = {r["name"]: set() for r in rs}
    # the gantries: over the avenue, at the slot nearest the middle of each stretch both sidewalks share
    ave = [r for r in rs if r["axis"] == "y"]
    gi = 0
    if len(ave) == 2:
        rw, re_ = sorted(ave, key=lambda r: r["K"])
        for seg in rw["segs"]:
            common = [s for _sg, s in slots[rw["name"]] if seg[0] <= s <= seg[1]
                      and any(abs(s - t) < 1.0 for _sg2, t in slots[re_["name"]])]
            if not common:
                continue
            s = min(common, key=lambda v: abs(v - (seg[0] + seg[1]) / 2.0))
            if gantry(B, clear, W, rw, re_, s, gi, rng):
                taken[rw["name"]].add(s)
                taken[re_["name"]].add(s)
                gi += 1
    # bus stops: one on each sidewalk of the avenue (the west one south of the canal, the east one north of it) and
    # one on the block side of each cross street
    want = []
    for r in rs:
        free = [s for _sg, s in slots[r["name"]] if s not in taken[r["name"]]]
        if not free:
            continue
        if r["axis"] == "y":
            pool = [s for s in free if (s < 0.0) == (r["sgn"] < 0)] or free
            want.append((r, max(pool) if r["sgn"] < 0 else min(pool)))
        else:
            on_block_side = any(overlaps(b["rect"], r["strip"]) for b in W["blocks"])
            if on_block_side:
                mid = sum(r["strip"][:2]) / 2.0
                want.append((r, min(free, key=lambda v: abs(v - mid) + (0.0 if v > mid else 1.0))))
    for r, s in want:
        name = STOP_NAMES[len(stop_zones) % len(STOP_NAMES)]
        if bus_stop(B, clear, W, r, s, name, len(stop_zones), rng):
            stop_zones.append((r["name"], s - 1300.0, s + 1300.0))
            taken[r["name"]].add(s)
            log("  bus stop %s on %s at %.0f" % (name, r["name"], s))
    idx = bi = 0
    for r in rs:
        lamps = r["lamps"]
        for j, (seg, s) in enumerate(slots[r["name"]]):
            idx += 1
            if s in taken[r["name"]]:
                continue
            got = palm_grate(B, clear, W, r, s, idx, seg)
            s = s if got is None else got
            # the bench 6.5 m from the palm, on whichever side stays on the stretch and 3 m off every lamp
            for d in ((650.0, -650.0) if j % 2 == 0 else (-650.0, 650.0)):
                sb = s + d
                if seg[0] + 120.0 <= sb <= seg[1] - 120.0 and all(abs(sb - la) >= 300.0 for la in lamps):
                    bx, by = run_pt(r, sb, BENCH_IN)
                    g = surface(bx, by, W["walk_z"])
                    if g is not None:
                        bench(B, clear, W, bx, by, g, run_yaw(r), "%s %d" % (r["name"], j))
                    break
        for k, s in enumerate(lamps):
            if not any(seg[0] - 300.0 <= s <= seg[1] + 300.0 for seg in r["segs"]):
                continue
            side = 1.0 if k % 2 == 0 else -1.0
            bx, by = run_pt(r, s + side * 115.0, LAMP_IN)
            # behind the lamp when its side spot is on a dropped kerb, 75 cm back so it clears the lamp's 38 cm base
            # (too low for the Clearance to count as an obstacle)
            if on_dropped_kerb(W, bx, by, 26.0):
                bx, by = run_pt(r, s, LAMP_IN + 75.0)
                log("  bin by the lamp at %.0f on %s: behind the lamp, off the dropped kerb" % (s, r["name"]))
            litter_bin(B, clear, W, bx, by, "%s %d" % (r["name"], k))
            if k % 2 == 0:
                sb = s - side * 380.0
                if any(seg[0] <= sb <= seg[1] for seg in r["segs"]):
                    bi += 1
                    blade_sign(B, clear, W, r, sb, bi, rng)
    log("street furniture: %d palms, %d benches, %d bins, %d blade signs, %d gantries, %d bus stops"
        % (STATS.get("palms_grate", 0), STATS.get("benches", 0), STATS.get("bins", 0), STATS.get("blade_signs", 0),
           STATS.get("gantries", 0), STATS.get("bus_stops", 0)))
    return stop_zones


# ------------------------------------------------------------------ promenades and waterfront walks
def lantern_slots(lo, hi, lanterns, min_gap=1800.0):
    """Slots midway between neighbouring lanterns (or a lantern and the stretch end) on lo..hi."""
    ls = sorted(v for v in lanterns if lo < v < hi)
    anchors = [lo] + ls + [hi]
    return [(a + b) / 2.0 for a, b in zip(anchors, anchors[1:]) if b - a >= min_gap]


def promenade_edges(W):
    """The canal promenades as walk edges: dicts with name, axis 'x', F (the water band's edge), out (+1/-1 toward
    the water), a0..a1 (usable along: off the waterfront walk corner, the avenue and the bridges), z_ref."""
    band = W["band"]
    out = []
    for i, p in enumerate(W["promenades"]):
        if abs(p[3] - band[2]) < 1.0:
            F, sgn = p[3], 1.0
        elif abs(p[2] - band[3]) < 1.0:
            F, sgn = p[2], -1.0
        else:
            continue
        cuts = [(b[1], b[2], 300.0) for b in W["bridges"]]
        cuts += [(s["rect"][0], s["rect"][1], 300.0) for s in car_streets(W) if street_axis(s) == "y"]
        lo, hi = p[0] + 600.0, p[1] - 600.0
        for a, b in cut_out(lo, hi, cuts):
            if b - a >= 600.0:
                out.append({"name": "promenade%d" % i, "axis": "x", "F": F, "out": sgn, "a0": a, "a1": b,
                            "z": W["walk_z"]})
    return out


def waterfront_edges(W):
    """The waterfront walks along the pad's west, east and north edges: walk edges whose F is the coping's inner
    edge, out pointing to the water."""
    inner, pad = W["inner"], W["pad"]
    cope = (inner[0] - pad[0], pad[1] - inner[1], pad[3] - inner[3])    # the coping's width on the W, E and N faces
    out = []
    for w in W["walks"]:
        if w["kind"] != "waterfront_walk":
            continue
        r = w["rect"]
        if abs(r[0] - inner[0]) < 1.0 and r[1] - r[0] < 1000.0:
            out.append({"name": "west walk", "cope": cope[0], "axis": "y", "F": r[0], "out": -1.0, "a0": r[2] + 300.0,
                        "a1": r[3] - 300.0, "z": W["walk_z"], "rect": r})
        elif abs(r[1] - inner[1]) < 1.0 and r[1] - r[0] < 1000.0:
            out.append({"name": "east walk", "cope": cope[1], "axis": "y", "F": r[1], "out": 1.0, "a0": r[2] + 300.0,
                        "a1": r[3] - 300.0, "z": W["walk_z"], "rect": r})
        elif abs(r[3] - inner[3]) < 1.0:
            out.append({"name": "north walk", "cope": cope[2], "axis": "x", "F": r[3], "out": 1.0, "a0": r[0] + 300.0,
                        "a1": r[1] - 300.0, "z": W["walk_z"], "rect": r})
    return out


def edge_pt(e, s, d):
    """World (x, y) on edge e at along s, d in from the water edge (onto the walk)."""
    if e["axis"] == "y":
        return e["F"] - e["out"] * d, s
    return s, e["F"] - e["out"] * d


def edge_lanterns(W, e, d_lo, d_hi):
    """Job 42's promenade lanterns standing d_lo..d_hi in from edge e (along coordinates)."""
    out = []
    for x, y, kind in W["lamps"]:
        if kind != "promenade":
            continue
        d = (e["F"] - x) * e["out"] if e["axis"] == "y" else (e["F"] - y) * e["out"]
        if d_lo <= d <= d_hi:
            out.append(y if e["axis"] == "y" else x)
    return sorted(out)


def prom_slots(a0, a1, lanterns):
    """Promenade palm slots on a0..a1: in every stretch at least PROM_LANTERN_CLEAR along from job 42's lanterns,
    spread evenly about PROM_STEP or more apart (one in the middle of a stretch shorter than that), so no crown hangs
    over a lantern head."""
    out = []
    for a, b in cut_out(a0, a1, [(v, v, PROM_LANTERN_CLEAR) for v in lanterns]):
        n = int((b - a) // PROM_STEP) + 1
        out.extend([(a + b) / 2.0] if n == 1 else [a + (b - a) * k / (n - 1) for k in range(n)])
    return out


def furnish_promenades(B, clear, W, proms, rng):
    """Palms in lit planters along the canal promenades, on a line behind job 42's lanterns and between them (at
    least 4.5 m along from each, about 7 m or more apart), so no crown hangs over a lantern head; a bench facing the
    water beside each, and a holo totem on every third slot."""
    idx = 0
    for e in proms:
        face = 90.0 if e["out"] > 0 else 270.0        # toward the water
        lanterns = edge_lanterns(W, e, 60.0, 260.0)
        slots = prom_slots(e["a0"] + 200.0, e["a1"] - 200.0, lanterns)
        for j, s in enumerate(slots):
            idx += 1
            # a slot whose crown would reach a catwalk column (job 70) moves up to 3 m along, staying on the stretch
            # and PROM_LANTERN_CLEAR off the lanterns; failing that, palm_planter skips the palm and logs it
            for d in PROM_SHIFTS:
                s2 = s + d
                if d and (not e["a0"] + 200.0 <= s2 <= e["a1"] - 200.0 or
                          any(abs(s2 - v) < PROM_LANTERN_CLEAR for v in lanterns)):
                    continue
                x2, y2 = edge_pt(e, s2, PROM_PLANTER_IN)
                if palm_crown_clash(clear, x2, y2, PALM_CROWN * planter_scale(idx), e["z"]) is None:
                    if d:
                        log("  promenade palm on %s moved %.0f cm along, its crown clear of the catwalk columns"
                            % (e["name"], d))
                    s = s2
                    break
            x, y = edge_pt(e, s, PROM_PLANTER_IN)
            g = surface(x, y, e["z"])
            if g is None:
                log("  promenade planter at %.0f,%.0f skipped: no paving traced" % (x, y))
                continue
            palm_planter(B, clear, W, x, y, g, idx)
            side = 1.0                                 # the bench on the same side of every palm, the totem opposite
            bx, by = edge_pt(e, s + side * 260.0, PROM_PLANTER_IN)
            gb = surface(bx, by, e["z"])
            if gb is None:
                continue
            if j % 3 == 1:
                tx, ty = edge_pt(e, s - side * 230.0, PROM_PLANTER_IN)
                gt = surface(tx, ty, e["z"])
                if gt is not None:
                    holo_totem(B, clear, W, tx, ty, gt, 0.0, idx, rng, "holo totem on %s at %.0f" % (e["name"], s))
            bench(B, clear, W, bx, by, gb, face, "%s %d" % (e["name"], j))
    log("promenades: %d palm planters, %d holo totems" % (STATS.get("palms_planter", 0), STATS.get("holo_totems", 0)))


def furnish_walks(B, clear, W, walks):
    """Benches facing the water on the west and east waterfront walks, on every other gap between the lanterns (the
    north walk is Harbour Light Drive's sidewalk and gets the street furniture)."""
    for e in walks:
        if e["axis"] != "y":
            continue
        lant = edge_lanterns(W, e, 60.0, 160.0)
        face = 180.0 if e["out"] < 0 else 0.0
        for j, s in enumerate(lantern_slots(e["a0"], e["a1"], lant, 1500.0)):
            if j % 2:
                continue
            x, y = edge_pt(e, s, WALK_BENCH_IN)
            g = surface(x, y, e["z"])
            if g is not None:
                bench(B, clear, W, x, y, g, face, "%s %d" % (e["name"], j))


def festoon(B, clear, W, e, d_in, kidx, keep_off):
    """String lights on edge e: slim black posts d_in from the water edge every 10 m (slid past job 42's lanterns
    and anything in keep_off), warm and amber bulbs every 55 cm on a sagging wire between them."""
    M = W["M"]
    n = max(1, int(round((e["a1"] - e["a0"] - 200.0) / FESTOON_STEP)))
    cand = [e["a0"] + 100.0 + (e["a1"] - e["a0"] - 200.0) * i / n for i in range(n + 1)]
    posts = []
    for s in cand:
        for _ in range(4):
            hit = [k for k in keep_off if k - 80.0 < s < k + 80.0]
            if not hit:
                break
            s = hit[0] + 81.0 if s > hit[0] else hit[0] - 81.0
        if not (e["a0"] + 30.0 <= s <= e["a1"] - 30.0):
            continue
        x, y = edge_pt(e, s, d_in)
        g = surface(x, y, e["z"], 25.0, 25.0)
        if g is None or not is_clear_box(clear, x, y, 8.0, 8.0, g + 1.0, g + 430.0,
                                         "string-light post on %s at %.0f" % (e["name"], s), margin=5.0):
            continue
        B.cyl("festoon_plate", M["black"], x, y, g, g + 1.5, 9.0)
        B.cyl("festoon_post", M["black"], x, y, g + 1.5, g + 420.0, 4.0)
        B.cyl("festoon_cap", M["black"], x, y, g + 420.0, g + 426.0, 5.5)
        B.sphere("festoon_finial", M["capglow"], x, y, g + 429.0, 3.5, shadow=False)
        claim_box(clear, x, y, 8.0, 8.0, g, g + 430.0)
        posts.append((s, x, y, g + 404.0))
        stat("festoon_posts")
    for (s0, x0, y0, z0), (s1, x1, y1, z1) in zip(posts, posts[1:]):
        if s1 - s0 > FESTOON_STEP * 1.6:
            continue
        ln = math.hypot(x1 - x0, y1 - y0)
        nb = max(4, int(math.ceil(ln / 55.0)))
        sag = 55.0
        pts = [(x0 + (x1 - x0) * i / nb, y0 + (y1 - y0) * i / nb, z0 + (z1 - z0) * i / nb - sag * 4.0 * (i / nb) *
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


# ------------------------------------------------------------------ railings where none stands
def rail_runs(W, clear, e):
    """Stretches of edge e with open water beyond (traced 1.5 m and 4 m out), a walk on top, and no rail found over
    the edge (an obstacle within 60 cm either side of it, 20-100 cm up). Sampled every 1 m."""
    runs_, cur, guarded, dry = [], None, 0, 0
    s = e["a0"] + 50.0
    while s < e["a1"]:
        ox, oy = edge_pt(e, s, -150.0)
        fx, fy = edge_pt(e, s, -400.0)
        ix, iy = edge_pt(e, s, 30.0)
        walk = surface(ix, iy, e["z"], 15.0, 15.0)
        wet = is_water(ox, oy) and is_water(fx, fy)
        a, b = edge_pt(e, s - 50.0, -60.0), edge_pt(e, s + 50.0, 60.0)
        r = _rect(a, b)
        rail = walk is not None and clear.blocked_by(r[0], r[1], r[2], r[3], walk + 20.0, walk + 100.0,
                                                     margin=0.0) is not None
        guarded += bool(wet and rail)
        dry += not wet
        ok = wet and walk is not None and not rail
        if ok and cur is not None and abs(walk - cur[2]) <= 3.0:
            cur[1] = s + 50.0
        else:
            if cur is not None:
                runs_.append(cur)
            cur = [s - 50.0, s + 50.0, walk] if ok else None
        s += 100.0
    if cur is not None:
        runs_.append(cur)
    out = [(a + 100.0, b - 100.0, z) for a, b, z in runs_ if b - a >= 500.0]
    log("  water edge %s: %d m with a rail already, %d m not over open water, %d unguarded stretches"
        % (e["name"], guarded, dry, len(out)))
    return out


def railing(B, clear, W, e, a0, a1):
    """A stainless railing on job 42's coping (out_seawall's edge stone, levels.coping_top), down its centre line:
    posts on base plates every 1.5 m or less, a handrail and two mid rails, checked as one strip. Skipped where the
    coping is not traced at its level."""
    M = W["M"]
    d = -e["cope"] / 2.0                       # the coping's centre line, outside the walk's edge
    zs = [surface(*edge_pt(e, a, d), W["coping_z"], 10.0, 10.0) for a in (a0, (a0 + a1) / 2.0, a1)]
    if any(z is None for z in zs) or max(zs) - min(zs) > 2.0:
        log("  railing %s %.0f..%.0f skipped: the coping is not traced at %.1f" % (e["name"], a0, a1, W["coping_z"]))
        return
    z = max(zs)
    c0, c1 = edge_pt(e, a0 + 12.0, d), edge_pt(e, a1 - 12.0, d)
    r = _rect(c0, c1)
    if not clear_ok(clear, r[0] - 4, r[1] + 4, r[2] - 4, r[3] + 4, z + 1.0, z + RAIL_H + 6.0, margin=3.0,
                    what="railing %s %.0f..%.0f" % (e["name"], a0, a1)):
        return
    n = max(1, int(math.ceil((a1 - a0) / 150.0)))
    for i in range(n + 1):
        x, y = edge_pt(e, a0 + (a1 - a0) * i / n, d)
        B.cyl("rail_plate", M["stainless"], x, y, z, z + 1.2, 6.5)
        B.cyl("rail_post", M["stainless"], x, y, z + 1.2, z + RAIL_H - 3.0, 2.4)
    for h, t, key in ((RAIL_H, 5.0, "rail_hand"), (72.0, 2.2, "rail_mid"), (38.0, 2.2, "rail_mid")):
        zc = z + h - t / 2.0 if key == "rail_hand" else z + h
        q0, q1 = edge_pt(e, a0 - t / 2.0, d), edge_pt(e, a1 + t / 2.0, d)
        B.seg3(key, M["stainless"], (q0[0], q0[1], zc), (q1[0], q1[1], zc), t)
    p0, p1 = edge_pt(e, a0, d), edge_pt(e, a1, d)
    r = _rect(p0, p1)
    clear.claim(r[0] - 4, r[1] + 4, r[2] - 4, r[3] + 4, z, z + RAIL_H + 6.0)
    stat("railing_m", int((a1 - a0) / 100.0))


# ------------------------------------------------------------------ wet-look paving
def puddle(B, W, x, y, ref, yaw, length, width, rng, key, mat):
    """A dark glossy puddle: two or three overlapping flat ellipses along yaw, each on the surface traced under it
    (skipped where the surface steps more than 1.5 cm, as at a kerb)."""
    parts = []
    n = 2 if length < 140.0 else 3
    for i in range(n):
        t = (i + 0.5) / n - 0.5
        px, py = to_world(x, y, yaw, t * length * 0.7, rng.uniform(-0.15, 0.15) * width)
        rx = length / n * rng.uniform(0.75, 1.0)
        ry = width / 2.0 * rng.uniform(0.7, 1.0)
        parts.append((px, py, rx, ry, yaw + rng.uniform(-12.0, 12.0)))
    zs = []
    for px, py, rx, ry, _yw in parts:
        for dx, dy in ((0.0, 0.0), (rx * 0.8, 0.0), (-rx * 0.8, 0.0)):
            qx, qy = to_world(px, py, yaw, dx, dy)
            z = surface(qx, qy, ref, 20.0, 20.0)
            if z is None:
                return False
            zs.append(z)
    if max(zs) - min(zs) > 1.5:
        return False
    for px, py, rx, ry, _yw in parts:              # never on a crossing, a junction or in a block's forecourt
        rr = max(rx, ry)
        if kept(px - rr, px + rr, py - rr, py + rr) is not None:
            return False
        if any(abs(px - ix) < rr + 70.0 and abs(py - iy) < rr + 70.0 for ix, iy in IRONWORK):
            return False                           # nor over job 42's drain grates and manhole covers
    z = max(zs)
    for px, py, rx, ry, yw in parts:
        B.ell(key, mat, px, py, z + 0.3, z + 0.55, rx, ry, yw, shadow=False)
    stat("puddles")
    return True


def wet_paving(B, W, rng, signs):
    """Puddles in the gutters along both kerbs of every street stretch (off the junctions and crossings), outside the
    club doors and on the promenades by the lanterns; never over job 42's drains and manholes."""
    M = W["M"]
    IRONWORK[:] = ism_instances("bxes_drain") + ism_instances("bxes_manhole")
    log("wet-look paving keeps 70 cm off %d drain grates and manhole covers" % len(IRONWORK))
    for s in car_streets(W):
        ax, cw = street_axis(s), s["cw"]
        lo, hi = along_of(ax, cw)
        if ax == "x":
            lo, hi = lo + 300.0, hi - 300.0
        cuts = [along_of(ax, j) + (300.0,) for j in W["junctions"] if overlaps(j, cw, -1.0)]
        cuts += [along_of(ax, c) + (150.0,) for c in W["crossings"] if overlaps(c, cw, -1.0)]
        if ax == "y":
            cuts.append(along_of(ax, W["band"]) + (200.0,))
        for kerb, sgn in (((cw[0], 1.0), (cw[1], -1.0)) if ax == "y" else ((cw[2], 1.0), (cw[3], -1.0))):
            for a, b in cut_out(lo, hi, cuts):
                t = a + rng.uniform(150.0, 600.0)
                while t < b - 150.0:
                    ln = rng.uniform(90.0, 260.0)
                    wd = rng.uniform(26.0, 50.0)
                    d = 22.0 + wd / 2.0 + rng.uniform(0.0, 12.0)          # from the kerb face into the road
                    if ax == "y":
                        x, y, yaw = kerb + sgn * d, t, 90.0
                    else:
                        x, y, yaw = t, kerb + sgn * d, 0.0
                    puddle(B, W, x, y, W["road_z"], yaw, ln, wd, rng, "wet_gutter", M["wet_road"])
                    t += rng.uniform(450.0, 1100.0)
    for sg in signs:
        if sg["use"] != "club":
            continue
        nx, ny = math.cos(math.radians(sg["yaw"])), math.sin(math.radians(sg["yaw"]))
        for k in range(2):
            d = 420.0 + 160.0 * k + rng.uniform(-40.0, 40.0)               # on the sidewalk, past the forecourt
            off = rng.uniform(-260.0, 260.0)
            x, y = sg["x"] + nx * d - ny * off, sg["y"] + ny * d + nx * off
            puddle(B, W, x, y, W["walk_z"], sg["yaw"] + 90.0, rng.uniform(110.0, 220.0), rng.uniform(45.0, 90.0),
                   rng, "wet_paving", M["wet_pave"])
    for e in promenade_edges(W):
        for s in edge_lanterns(W, e, 100.0, 200.0):
            if not (e["a0"] <= s <= e["a1"]) or rng.random() < 0.4:
                continue
            x, y = edge_pt(e, s + rng.uniform(-150.0, 150.0), rng.uniform(200.0, 260.0))
            puddle(B, W, x, y, e["z"], rng.uniform(0.0, 180.0), rng.uniform(120.0, 240.0), rng.uniform(55.0, 100.0),
                   rng, "wet_paving", M["wet_pave"])
    log("wet-look paving: %d puddles" % STATS.get("puddles", 0))


# ------------------------------------------------------------------ job 43's lounges: cafe seating on the walk in front
def sign_face(W, sg):
    """The block a sign is on, the face's outward normal (nx, ny), the block line coordinate and what the face
    fronts (a street name, or a walk or promenade)."""
    nx, ny = round(math.cos(math.radians(sg["yaw"]))), round(math.sin(math.radians(sg["yaw"])))
    for b in W["blocks"]:
        r = b["rect"]
        if r[0] - 50.0 <= sg["x"] <= r[1] + 50.0 and r[2] - 50.0 <= sg["y"] <= r[3] + 50.0:
            face = {(1, 0): "E", (-1, 0): "W", (0, 1): "N", (0, -1): "S"}.get((nx, ny))
            line = {"E": r[1], "W": r[0], "N": r[3], "S": r[2]}.get(face)
            return b, face, (nx, ny), line, b["faces"].get(face, "")
    return None, None, (nx, ny), None, ""


def cafe_table(B, M, cx, cy, g, along, rng):
    """A bistro table with a chair at each end along the walk, a candle and a 1.8 m navy parasol: on the ground it
    takes 2.0 m along by 0.8 m across, so it stays in the furniture strip."""
    # the base and the chair feet stand on the traced walk top g (job 42's sidewalk), not 5 mm over it
    B.cyl("cafe_table_base", M["darkmetal"], cx, cy, g, g + 2.5, 23.0)
    B.cyl("cafe_table_stem", M["darkmetal"], cx, cy, g + 2.5, g + 72.0, 3.0)
    B.cyl("cafe_table_top", M["tabletop"], cx, cy, g + 72.0, g + 75.0, 37.0)
    kx, ky = to_world(cx, cy, along, 0.0, 16.0)                # the candle beside the parasol pole
    B.cyl("cafe_candle_cup", M["shelter_glass"], kx, ky, g + 75.0, g + 81.0, 3.2, shadow=False)
    B.sphere("cafe_candle", M["candle"], kx, ky, g + 78.5, 1.8, shadow=False)
    ends = (0.0, 180.0) if rng.random() < 0.8 else (rng.choice((0.0, 180.0)),)
    for a in ends:
        a = along + a + rng.uniform(-6.0, 6.0)
        px, py = cx + 60.0 * math.cos(math.radians(a)), cy + 60.0 * math.sin(math.radians(a))
        cf = Frame(B, px, py, g, a + 180.0)                    # chair front (+x) faces the table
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
        B.add("parasol_panel", CUBE, M["umb_navy"], xform(px, py, g + 246.0 - 44.0 * math.sin(math.radians(16.0)),
                                                           ay, 0.92, 0.48, 0.02, pitch=-16.0), True)
    B.sphere("parasol_finial", M["darkmetal"], cx, cy, g + 254.0, 3.5)
    stat("cafe_tables")


def cafe(B, clear, W, sg, rs, proms, walks, rng):
    """Two bistro tables outside a lounge, on the walk in front of it and never in job 43's forecourt: in the
    furniture strip 1.2 m from the kerb on a street, 5.6 m from the water band's edge on a canal promenade (between
    job 42's lanterns and planters and the block line), or 2.4 m from the coping on a waterfront walk."""
    M = W["M"]
    b, face, (nx, ny), line, fronts = sign_face(W, sg)
    if b is None:
        log("  cafe at %s skipped: the sign is on no block in the json" % sg["words"])
        return False
    s_door = sg["y"] if nx else sg["x"]
    r = next((r for r in rs if r["street"]["name"] == fronts and overlaps(r["strip"], b["rect"])), None)
    if r is not None:
        spot = lambda s: run_pt(r, s, 120.0)  # noqa: E731
        axis, ref = r["axis"], W["walk_z"]
    else:
        pool = proms if fronts == "canal_promenade" else walks if "waterfront" in fronts else []
        e = next((e for e in pool if (e["axis"] == "y") == bool(nx) and e["a0"] <= s_door <= e["a1"]
                  and abs(abs(e["F"] - line) - (1000.0 if pool is proms else abs(e["F"] - line))) < 60.0
                  and (e["F"] - line) * (nx + ny) > 0), None)
        if e is None:
            log("  cafe at %s skipped: no walk in front of it (%s)" % (sg["words"], fronts or "nothing"))
            return False
        d_in = 560.0 if pool is proms else WALK_BENCH_IN
        spot = lambda s: edge_pt(e, s, d_in)  # noqa: E731
        axis, ref = e["axis"], e["z"]
    along = 90.0 if axis == "y" else 0.0
    placed = 0
    for ds in (-170.0, 170.0, -420.0, 420.0):           # two tables either side of the door, a step out past a lamp
        if placed == 2:
            break
        cx, cy = spot(s_door + ds)
        g = surface(cx, cy, ref)
        if g is None:
            continue
        hx, hy = (92.0, 100.0) if axis == "y" else (100.0, 92.0)     # the parasol's reach across
        if not is_clear_box(clear, cx, cy, hx, hy, g + 3.0, g + 258.0, "cafe table at %s %+.0f" % (sg["words"], ds),
                            8.0):
            continue
        cafe_table(B, M, cx, cy, g, along, rng)
        claim_box(clear, cx, cy, hx, hy, g, g + 258.0)
        placed += 1
    if placed:
        stat("cafes")
    log("  cafe at %s (%s): %d tables" % (sg["words"], fronts, placed))
    return placed > 0


# ------------------------------------------------------------------ boats (bay_boats_detail.py's builder, on main)
Z_WL, SHEER, SHEER_FROM, HW_UNIT, TAPER_AT = 20.0, 30.0, 0.30, 16.5, 70.0
CAB_ROOF_X1 = 80.0
STRIPE = {"white": "navy", "grey": "white", "navy": "white"}


def outline_half(x):
    if x <= TAPER_AT:
        return HW_UNIT
    return HW_UNIT * math.cos(math.asin(min(1.0, (x - TAPER_AT) / (100.0 - TAPER_AT))))


def boat_dims(length):
    return length / 3.0, max(80.0, 0.11 * length)


def build_boat(B, M, G, x, y, yaw, length, colour, rng):
    """A small open-backed cruiser: bay_boats_detail.build_boat's hull and cabin, a grey cockpit, a warm light line
    under the roof and a white anchor light on the mast."""
    beam, hh = boat_dims(length)
    z_keel = WATER_Z - hh * Z_WL / 100.0
    sheer = lambda t: max(0.0, (t - SHEER_FROM) / (1.0 - SHEER_FROM)) ** 2  # noqa: E731
    deck_z = lambda t: z_keel + hh * (100.0 + SHEER * sheer(t)) / 100.0  # noqa: E731
    lx_at = lambda t: -length / 2 + t * length  # noqa: E731
    half_beam = lambda t: 0.5 * beam * outline_half(100.0 * t) / HW_UNIT  # noqa: E731
    zd = deck_z(0.0)
    white, glass, steel = M["gel_white"], M["boat_glass"], M["stainless"]

    def lbox(key, mat, lx0, lx1, ly0, ly1, z0, z1, shadow=True):
        cx, cy = to_world(x, y, yaw, (lx0 + lx1) / 2, (ly0 + ly1) / 2)
        B.add("boat_" + key, CUBE, mat, xform(cx, cy, (z0 + z1) / 2, yaw, abs(lx1 - lx0) / 100, abs(ly1 - ly0) / 100,
                                              abs(z1 - z0) / 100), shadow)

    def lcyl(key, mat, lx, ly, z0, z1, r):
        wx, wy = to_world(x, y, yaw, lx, ly)
        B.cyl("boat_" + key, mat, wx, wy, z0, z1, r)

    hx, hy = to_world(x, y, yaw, -length / 2, 0.0)
    ht = xform(hx, hy, z_keel, yaw, length / 100, beam / 33, hh / 100)
    B.add("boat_hull_bottom", G["bottom"], M["antifoul"], ht)
    B.add("boat_hull_stripe_" + STRIPE[colour], G["stripe"], M["gel_" + STRIPE[colour]], ht)
    B.add("boat_hull_topsides_" + colour, G["top"], M["gel_" + colour], ht)
    B.add("boat_hull_deck", G["deck"], white, ht)
    lbox("cockpit", M["gel_grey"], lx_at(0.015), lx_at(0.30), -0.45 * beam, 0.45 * beam, zd - 1, zd + 0.6)
    ch = max(105.0, 0.12 * length)
    cx1 = length / 2 - 0.33 * length
    cab_len = length * (0.34 + rng.uniform(-0.03, 0.03))
    cx0 = cx1 - cab_len
    chw = 0.32 * beam
    zc = deck_z((cx0 + length / 2) / length) - 2.0
    roof_front = cx0 + (CAB_ROOF_X1 + 4.0) / 100.0 * cab_len
    wx, wy = to_world(x, y, yaw, cx0, 0.0)
    ct = xform(wx, wy, zc, yaw, cab_len / 100, 2 * chw / 100, ch / 100)
    B.add("boat_cabin", G["cabin"], white, ct)
    B.add("boat_cabin_glass", G["cabglass"], glass, ct)
    roof_back = cx0 - 0.25 * cab_len
    z_roof0, z_roof1 = zc + 0.965 * ch, zc + 1.03 * ch
    lbox("roof", white, roof_back, roof_front, -1.04 * chw, 1.04 * chw, z_roof0, z_roof1)
    lbox("roof_glow", M["lampglow"], roof_back + 6.0, roof_front - 20.0, -0.08 * chw, 0.08 * chw, z_roof0 - 1.5,
         z_roof0, shadow=False)
    for sgn in (-1, 1):
        lcyl("roof_post", steel, roof_back + 0.04 * cab_len, sgn * 0.95 * chw, zd - 1, z_roof0 + 1, 2.0)
    mast_x = (roof_back + roof_front) / 2
    mz = z_roof1 + max(55.0, 0.5 * ch)
    lcyl("mast", steel, mast_x, 0.0, z_roof1 - 1, mz, 1.5)
    ax, ay = to_world(x, y, yaw, mast_x, 0.0)
    B.sphere("boat_anchor_light", M["bulb_a"], ax, ay, mz + 3.0, 3.2, shadow=False)
    rail_h = 55.0
    for sgn in (-1, 1):
        feet = [(lx_at(t), sgn * 0.90 * half_beam(t), deck_z(t)) for t in (0.62, 0.74, 0.85, 0.93)]
        for lx, ly, z in feet:
            lcyl("rail_post", steel, lx, ly, z - 1, z + rail_h, 1.3)
        feet.append((lx_at(0.985), 0.0, deck_z(0.985)))
        for (lx0, ly0, z0), (lx1, ly1, z1) in zip(feet, feet[1:]):
            wa, wb = to_world(x, y, yaw, lx0, ly0), to_world(x, y, yaw, lx1, ly1)
            B.seg3("boat_rail", steel, (wa[0], wa[1], z0 + rail_h), (wb[0], wb[1], z1 + rail_h), 2.2, ext=0.5)
    lx, ly = to_world(x, y, yaw, (roof_back + roof_front) / 2, 0.0)
    point_light("boat_%d" % int(abs(x + y)), lx, ly, z_roof0 - 30.0, 90.0, 700.0)
    return z_keel, z_roof1 + max(55.0, 0.5 * ch) + 10.0


def canal_boats(B, clear, W, rng):
    """Small lit boats on the canal, only where open water is traced under the whole hull, between the bridges."""
    band = W["band"]
    if band[1] <= band[0]:
        return
    if not any(is_water(x, 0.0) for x in (band[0] + 2000.0, (band[0] + band[1]) / 2.0, band[1] - 2000.0)):
        log("canal: no open water traced in the band (job 71 has not cut it yet): no boats")
        return
    cuts = [(b[1], b[2], 600.0) for b in W["bridges"]]
    stretches = [(a, b) for a, b in cut_out(band[0] + 800.0, band[1] - 800.0, cuts) if b - a >= 1400.0]
    n = 0
    for i, (a, b) in enumerate(stretches):
        if n >= len(BOATS):
            break
        length, colour = BOATS[n]
        if b - a < length + 400.0:
            continue
        cx = a + (b - a) * rng.uniform(0.35, 0.65)
        beam, hh = boat_dims(length)
        # the open water across the band at the bow, the middle and the stern: the boat sits in the middle of what
        # all three share
        spans = []
        for x in (cx - length / 2.0, cx, cx + length / 2.0):
            wet = [y for y in range(int(band[2]) + 50, int(band[3]) - 49, 50) if is_water(x, float(y))]
            if not wet:
                spans = None
                break
            spans.append((min(wet), max(wet)))
        if not spans:
            log("  boat in the canal at x %.0f skipped: no open water across the band there" % cx)
            continue
        y0, y1 = max(s[0] for s in spans), min(s[1] for s in spans)
        if y1 - y0 < beam + 200.0:
            log("  boat in the canal at x %.0f skipped: open water only %.0f cm wide" % (cx, y1 - y0))
            continue
        cy = (y0 + y1) / 2.0 + (1.0 if i % 2 else -1.0) * min(150.0, (y1 - y0 - beam - 200.0) / 2.0)
        yaw = 0.0 if i % 2 == 0 else 180.0           # driving on the right on the water too: eastbound north half
        if (yaw == 0.0) != (cy >= (y0 + y1) / 2.0):
            cy = (y0 + y1) - cy
        r = (cx - length / 2.0 - 60.0, cx + length / 2.0 + 60.0, cy - beam / 2.0 - 40.0, cy + beam / 2.0 + 40.0)
        if not clear_ok(clear, r[0], r[1], r[2], r[3], WATER_Z - hh, WATER_Z + 400.0, margin=10.0,
                              what="boat in the canal at x %.0f" % cx):
            continue
        z0, z1 = build_boat(B, W["M"], W["G"], cx, cy, yaw, length, colour, rng)
        clear.claim(r[0], r[1], r[2], r[3], z0, z1)
        n += 1
        stat("boats")
        log("  boat %d: %.1f m %s at %.0f,%.0f heading %s" % (n, length / 100.0, colour, cx, cy,
                                                              "east" if yaw == 0.0 else "west"))
    log("canal: %d boats" % n)


# ------------------------------------------------------------------ cars (street_traffic.py's meshes and paints)
def wchoice(rng, table):
    tot = sum(w for _n, w in table)
    t = rng.uniform(0.0, tot)
    for n, w in table:
        t -= w
        if t <= 0.0:
            return n
    return table[-1][0]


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
        if car.get("hazard"):                    # pulled in at a door: amber hazard lamps at the four corners
            put(B, "car_hazard", CUBE, M["hazard"], car, hx - 2.0, ly + (k["lw"] / 2.0 + 3.0) * (1 if ly > 0 else -1),
                hz, 4.0, 5.0, 4.0, shadow=False)
            put(B, "car_hazard", CUBE, M["hazard"], car, tx + 1.0, ly + (k["lw"] / 2.0 + 3.0) * (1 if ly > 0 else -1),
                tz, 3.0, 5.0, 4.0, shadow=False)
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


def pick_car(rng, x, y, yaw, moving, sports=False):
    lux = sports or rng.random() < LUX_SHARE
    kinds = LUX_KINDS if lux else STD_KINDS
    if sports:
        kinds = [("coupe", 50.0), ("gt", 50.0)]
    if moving:
        kinds = [kw for kw in kinds if kw[0] != "bigsuv"] or [("gt", 1.0)]   # the widest stays at the kerb
    kind = wchoice(rng, kinds)
    paint = wchoice(rng, PAINT_LUX if lux else PAINT_STD)
    badge = rng.choice(BADGES[kind] if kind in BADGES else BADGES["std"])
    return {"x": x, "y": y, "yaw": yaw, "kind": kind, "paint": paint, "badge": badge, "lux": lux}


def place_car(B, clear, W, car, what, margin=10.0):
    k = KINDS[car["kind"]]
    g = surface(car["x"], car["y"], W["road_z"], 20.0, 20.0)
    if g is None:
        return False
    car["z"] = g
    c, s = abs(math.cos(math.radians(car["yaw"]))), abs(math.sin(math.radians(car["yaw"])))
    hl, hw = k["len"] / 2.0 + 5.0, k["bw"] + 3.0
    hx, hy = c * hl + s * hw, s * hl + c * hw
    if not is_clear_box(clear, car["x"], car["y"], hx, hy, g + 4.0, g + 200.0, what, margin=margin):
        return False
    build_car(B, W["M"], W["G"], car)
    claim_box(clear, car["x"], car["y"], hx, hy, g, g + 200.0)
    return True


def lanes(W):
    """Both lanes of every street: dicts with name, axis, centre line, kerb line, dir (+1/-1 along the axis), yaw,
    side (+1/-1: the lane's side of the centre), lo..hi and the cuts (c0, c1, kind) on it. Driving on the right
    (street_traffic.py's DRIVE_RIGHT; +y is to the right of +x): northbound keeps the west half, eastbound the north
    half."""
    out = []
    for s in car_streets(W):
        ax, cw = street_axis(s), s["cw"]
        lo, hi = along_of(ax, cw)
        if ax == "x":
            lo, hi = lo + 300.0, hi - 300.0           # the raised flush street ends
        cuts = [along_of(ax, j) + ("junction",) for j in W["junctions"] if overlaps(j, cw)]
        cuts += [along_of(ax, c) + ("crossing",) for c in W["crossings"] if overlaps(c, cw)]
        if overlaps(W["band"], cw, -1.0):
            cuts.append(along_of(ax, W["band"]) + ("band",))
        cuts += [along_of(ax, o["cw"]) + ("street",) for o in W["streets"] if o is not s and overlaps(o["cw"], cw)]
        cuts = merge_cuts(cuts)
        if ax == "y":
            c = (cw[0] + cw[1]) / 2.0
            sides = [("NB", c, cw[0], 1.0, 90.0, -1.0), ("SB", c, cw[1], -1.0, 270.0, 1.0)]
        else:
            c = (cw[2] + cw[3]) / 2.0
            sides = [("EB", c, cw[3], 1.0, 0.0, 1.0), ("WB", c, cw[2], -1.0, 180.0, -1.0)]
        for tag, centre, kerb, d, yaw, side in sides:
            out.append({"name": "%s %s" % (s["name"], tag), "axis": ax, "centre": centre, "kerb": kerb, "dir": d,
                        "yaw": yaw, "side": side, "lo": lo, "hi": hi, "cuts": cuts})
    return out


def merge_cuts(cuts):
    """Overlapping cuts as one (job 42's zebras lie inside its junction rectangles, so a lane approaching a junction
    meets one stop line, not two); the merged cut takes the strongest kind."""
    rank = {"junction": 3, "band": 2, "street": 1, "crossing": 0}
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
    """True when a..b on lane ln is road: inside lo..hi and on no cut."""
    if a < ln["lo"] + CAR_END_PAD * 0.5 or b > ln["hi"] - CAR_END_PAD * 0.5:
        return False
    return not any(c0 < b and a < c1 for c0, c1, _k in ln["cuts"])


def dropoffs(B, clear, W, signs, ls, stop_zones, rng):
    """Sports cars pulled in at the kerb outside every club, and the hotel and landmark lobbies, that face a street:
    on the lane whose kerb fronts the door, hazards on; a second car behind at half of them. Never across job 42's
    driveway or at a bus stop."""
    n = 0
    for sg in signs:
        if sg["use"] not in ("club", "lobby"):
            continue
        b, face, (nx, ny), line, fronts = sign_face(W, sg)
        if b is None:
            continue
        street = next((s for s in car_streets(W) if s["name"] == fronts), None)
        if street is None:
            log("  %s faces %s: no street, no drop-off" % (sg["words"], fronts or "nothing"))
            continue
        cw = street["cw"]
        # the kerb on the block's side of the street, and that sidewalk's tag in sidewalk_runs
        kerb, tag = {(1, 0): (cw[0], "W"), (-1, 0): (cw[1], "E"), (0, 1): (cw[2], "S"), (0, -1): (cw[3], "N")}[(nx, ny)]
        ln = next((x for x in ls if x["name"].startswith(street["name"]) and abs(x["kerb"] - kerb) < 1.0), None)
        if ln is None:
            continue
        s_door = sg["y"] if ln["axis"] == "y" else sg["x"]
        run_name = "%s_%s" % (street["name"].replace(" ", ""), tag)
        if any(z[0] == run_name and z[1] < s_door < z[2] for z in stop_zones):
            log("  %s: a bus stop is at the kerb there, no drop-off" % sg["words"])
            continue
        off = ln["kerb"] - ln["side"] * DROP_IN
        k = 0
        for j, ds in enumerate((0.0, -ln["dir"] * 620.0)):
            if j == 1 and rng.random() < 0.5:
                break
            s = s_door + ds
            car = pick_car(rng, 0.0, 0.0, ln["yaw"], False, sports=sg["use"] == "club" or j == 0)
            half = KINDS[car["kind"]]["len"] / 2.0
            if not in_free(ln, s - half - CAR_CROSS_PAD, s + half + CAR_CROSS_PAD):
                continue
            if any(st is street and abs(kl - kerb) < 1.0 and along_of(ax, dr)[0] - 200.0 < s + half
                   and s - half < along_of(ax, dr)[1] + 200.0 for dr, st, ax, kl in driveway_rects(W)):
                log("  drop-off at %s skipped: job 42's driveway is at the kerb there" % sg["words"])
                continue
            car["x"], car["y"] = lane_at(ln, s, off)
            car["hazard"] = True
            if place_car(B, clear, W, car, "drop-off at %s" % sg["words"]):
                k += 1
        n += k
        if k:
            log("  %d car%s pulled in at %s (%s)" % (k, "s" if k > 1 else "", sg["words"], ln["name"]))
    stat("cars_dropoff", n)
    return n


def queues(B, clear, W, ls, rng):
    """Cars waiting at job 42's stop bars: on every lane that approaches a junction or a mid-block crossing, the
    first car's front 10 cm short of the bar, one or two more behind it."""
    n = 0
    for ln in ls:
        d = ln["dir"]
        for c0, c1, kind in ln["cuts"]:
            if kind not in ("junction", "crossing"):
                continue
            near = c0 if d > 0 else c1
            gap = STOP_GAP_JUNCTION if kind == "junction" else STOP_GAP_CROSSING
            front = near - d * gap
            for k in range(3):
                if k and rng.random() > (0.65 if k == 1 else 0.35):
                    break
                off = ln["centre"] + ln["side"] * LANE_C
                car = pick_car(rng, 0.0, 0.0, ln["yaw"], True)
                half = KINDS[car["kind"]]["len"] / 2.0
                s = front - d * half
                if not in_free(ln, s - half, s + half):
                    break
                car["x"], car["y"] = lane_at(ln, s, off)
                if not place_car(B, clear, W, car, "car at the stop bar on %s" % ln["name"], margin=4.0):
                    break
                n += 1
                front = s - d * (half + rng.uniform(*QUEUE_GAP))
    stat("cars_queued", n)
    return n


def moving(B, clear, W, ls, rng):
    """Moving cars in every lane between the junctions, crossings and the canal band."""
    n = 0
    pads = {"junction": CAR_JUNCTION_PAD, "crossing": CAR_CROSS_PAD, "band": CAR_CROSS_PAD, "street": CAR_CROSS_PAD}
    for ln in ls:
        cuts = [(c0, c1, pads[k]) for c0, c1, k in ln["cuts"]]
        for f0, f1 in cut_out(ln["lo"] + CAR_END_PAD, ln["hi"] - CAR_END_PAD, cuts):
            s = f0 + rng.uniform(300.0, 1200.0)
            while s < f1 - 300.0:
                if rng.random() < 0.75:
                    off = ln["centre"] + ln["side"] * (LANE_C + rng.uniform(-8.0, 8.0))   # not on a rail
                    x, y = lane_at(ln, s, off)
                    car = pick_car(rng, x, y, ln["yaw"] + rng.uniform(-0.8, 0.8), True)
                    if place_car(B, clear, W, car, "moving car %s %.0f" % (ln["name"], s), margin=4.0):
                        n += 1
                s += rng.uniform(1300.0, 2800.0)
    stat("cars_moving", n)
    return n


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in EAS.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        EAS.destroy_actor(a)
    log("destroyed %d old %s* actors (only my own)" % (len(gone), P))
    W = read_json()
    INNER[0] = W["inner"]
    keep_off(W)
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    _IGNORE[:] = hidden_actors()
    log("traces skip %d actors (own and hidden)" % len(_IGNORE))
    W["M"], W["G"] = load_materials()
    rng = random.Random(SEED)
    B = Batch()
    log("people: left for character assets")

    street_lamps = [(x, y) for x, y, k in W["lamps"] if k == "street"]
    rs = sidewalk_runs(W, street_lamps)
    signs = read_signs()
    if signs:
        log("job 43 signs: %s" % ", ".join("%s (%s)" % (s["words"], s["use"]) for s in signs))
    else:
        log("job 43's signs (bxet_sign_*) not found in the level: no drop-offs or cafe seating")

    # 1. the pad's water edges: railings on the coping only where none stands, then string lights on the walks
    #    (the canal's banks and railings are job 71's)
    walks = waterfront_edges(W)
    proms = promenade_edges(W)
    for e in walks:
        for a0, a1, _z in rail_runs(W, clear, e):
            railing(B, clear, W, e, a0, a1)
    log("canal banks: no railings (job 71 builds the canal's banks and railings)")
    kidx = [0]
    for e in walks:
        festoon(B, clear, W, e, POST_IN, kidx, edge_lanterns(W, e, 60.0, 160.0))
    log("string lights: %d posts, %d bulbs" % (STATS.get("festoon_posts", 0), STATS.get("festoon_bulbs", 0)))
    # 2. the street furniture, holo signs and bus stops, then the promenades and walks
    stop_zones = furnish_streets(B, clear, W, rs, rng)
    # 3. job 43's lounges: cafe seating on the walk in front (never in the forecourt), before the promenade and
    #    waterfront benches so those settle round it
    for sg in signs:
        if sg["use"] == "lounge":
            cafe(B, clear, W, sg, rs, proms, walks, rng)
    furnish_promenades(B, clear, W, proms, rng)
    furnish_walks(B, clear, W, walks)
    # 4. cars: drop-offs at the doors, queues at the stop bars, then the moving traffic
    ls = lanes(W)
    dropoffs(B, clear, W, signs, ls, stop_zones, rng)
    queues(B, clear, W, ls, rng)
    moving(B, clear, W, ls, rng)
    log("cars: %d pulled in at doors, %d queued at stop bars, %d moving" % (
        STATS.get("cars_dropoff", 0), STATS.get("cars_queued", 0), STATS.get("cars_moving", 0)))
    # 5. boats on the canal, and the wet-look paving last (it claims nothing)
    canal_boats(B, clear, W, rng)
    wet_paving(B, W, rng, signs)

    B.flush()
    log("built: %s; %d lights (no shadows)" % (", ".join("%s %d" % kv for kv in sorted(STATS.items())) or "nothing",
                                               LIGHTS[0]))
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
