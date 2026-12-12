"""bayx_north_life: job 47 of the office swarm, the Marina pad in the bay: street life on job 45's streets and job 46's
towers: cars, palms, benches, a bus stop, cafe seating at the lit shops, and yacht berths on the harbour walk.

SWARM.md job 47, word for word:
    "As job 44, on the north pad."
SWARM.md job 44, the job this one copies, word for word (its Neon theme is replaced by the Marina theme below):
    "Holographic-looking signs over the streets and plazas (glowing glass panels with invented abstract graphics, no
    brands), sports cars on the curving roads and at the club doors, palms with uplit trunks in planters, people, small
    lit boats on the canal, light pooled on the wet-look paving. Then, on the east pad's streets and sidewalks: parked
    and moving cars in the lanes, palms and street trees in grates between the lamps, benches, bins, bus stops, cafe
    seating outside the lit shops, string lights along the waterfront walk, railings at the water edge. Never on
    crossings or junctions; keep a 2 m walking lane clear."
SWARM.md table row: "The Marina pad: cars, palms, lamps, lit shops, yacht berths on the waterfront walk".
SWARM.md, "Themes for 35, 37, 38 and 39, the Neon District, and the Marina", word for word:
    "The Marina (45-47, 29): job 46 builds waterfront condo towers and mid-rises (balconies, glass, white) instead of
    office towers; job 47 adds yacht berths and a harbour walk with cafes along its water edge, matched to job 29's
    marina."
"The Marina: yachts, waterfront condos, Sunday afternoon. The north pad (45-47) and the harbour walk (29)."
Ryan (Dec 12): "the city should look better at night".

What it builds (label prefix bxnl_, folder Bay/North/Life, new assets only in /Game/Bay/North/Life), all read at run
time from job 45's bayx_north_blocks.json and from what jobs 45 and 46 put in the level:
- The harbour walk: on every stretch of the pad's edge with the bay beyond it (city_clear.WATER, 1.5 m out: the
  slab's west part meets dry land, and out_seawall's rock apron stands over the water off its water faces, so a
  trace can't tell) and a sidewalk on top, festoon string lights on slim black posts every 10 m, 50 cm in, warm and
  amber bulbs every 55 cm on a sagging wire. out_seawall already rails the slab's water faces (black posts 8 cm in);
  only where its railing isn't found does this job add its own stainless one 20 cm in (posts every 1.5 m, a
  handrail and two mid rails), so the walk never gets two.
- Yacht berths on the east harbour walk (the open-bay side): out_seawall's rock apron fills the first 4-5 m of water
  off the wall, so each motor yacht of 11-26 m lies on fenders alongside the head of a fixed T-pier (composite deck
  on a dark steel frame and steel piles, 45 cm over the water, stainless handrails) whose stem runs out past the
  apron from a landing on the coping between two of out_seawall's railing posts, with bow and stern lines to cleats
  on the head, boarding steps and a power pedestal with a lit cap on the head. out_seawall's rails still cross each
  landing: the PC opens a gate there (each one logged), as for job 29's gangway. The yachts are job 29's look: the
  boat meshes and gel-coat materials of bay_boats_detail.py (on main), a grey composite cockpit (no teak: no
  browns), flybridges from 18 m, swim platforms on the smaller ones, and a warm light line under each roof overhang
  for the evening.
- Palms in steel grates between job 45's lamps on every sidewalk run (midway between two lamps, or between the last
  lamp and the end of the stretch, 9 m short of every junction), each with an
  in-ground lens and a shadowless uplight on its trunk; a bench (pale composite slats, black frame) beside every palm
  and a stainless bin beside every lamp. One bus stop each way on the west avenue (glass shelter with a bench, a lit
  panel with an invented abstract graphic, a route totem with an invented stop name) in place of a palm.
- Cafe seating outside job 46's lit food and drink shops (found by their invented names): a navy awning with a white
  valance over the shop glass, two bistro tables with chairs, candles and white or sage parasols on the forecourt, and
  one warm shadowless light under the awning. Where job 46's forecourt palm stands in front of the shop, the awning
  is left out and the tables sit either side of its planter under the fronds, with no parasols.
- Cars: parked along both kerbs and moving in both lanes (driving on the right, as street_traffic.py: +y is right of
  +x) on the avenues and cross streets between the junctions, half of them luxury models (coupes, grand tourers, big
  SUVs) for the Marina; built from street_traffic.py's car meshes and paints on main. No car within 8 m (moving) or
  10 m (parked) of a junction, so the zebra crossings and junctions stay clear.
Left out on purpose: people (no person mesh on main, and the house rule is no toy figures), holographic signs (the
Neon theme's, not the Marina's).

Rules kept:
- Additions only: it destroys only its own bxnl_* actors at the start and touches nothing else.
- Every piece or group is checked with one city_clear.Clearance (own prefix bxnl_) before it is placed and claimed
  after. The yachts float at the quay edge, so the Clearance is built with allow_water=True, as jobs 45 and 46 do for
  the pad; each yacht must also have open water traced under it and lies on its fenders 35 cm off its pier head, which
  stands 40 cm beyond out_seawall's rock apron (read from the apron's boxes at each berth), so a yacht lies within
  about 14 m of the pad edge (job 29 builds the open-water marina; these are the quay-side berths the job 47 row asks
  for). On the slab, out_seawall's riprap is left out of the checks: its stones lie in the water outside the wall
  face, but their tilted bounding boxes reach up to 1.4 m in over the slab. The piers' piles go down through the
  apron, so the piers leave it out too; the yachts and the landings on the walk keep it.
- Ground-following: every piece stands on a traced surface (sidewalk, forecourt paving or asphalt), found by a short
  trace from 40-60 cm above the level job 45 wrote; a spot with no surface there is skipped and logged. The traces
  skip hidden actors, because job 45 hides the old pad towers but leaves their collision on.
- 2 m walking lane: furniture stays within 1.7 m of the kerb (palm grates; benches 1.5 m, bus shelters 1.85 m), the
  railing and festoon posts within 0.6 m of the water edge, and the pier landings put nothing on the walk, so every
  5 m sidewalk keeps at least 2 m clear; nothing on a junction or a zebra crossing (the street ends at the pad edge
  carry crossings, so they get no railing or posts, and the railing stops 1 m short of them).
- Needs job 45 (its json next to this script; stops with an error if it is missing) and job 46 (cafe seating is
  skipped, and logged, when job 46's shop names are not in the level).

No save step: whoever reviews the result saves it.
Run in the live editor (the PC session only, as RULES.md says), after jobs 45 and 46:
    py "Scripts/bayx_north_life.py"
Log: bayx_north_life.txt next to this script.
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
P = "bxnl_"
FOLDER = "Bay/North/Life"
ASSETS = "/Game/Bay/North/Life"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
BLOCKS_JSON = os.path.join(HERE, "bayx_north_blocks.json")
SEED = 4747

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
    "umb_sage": SL + "M_Lifex_UmbSage",
    "grate": TR + "M_Traf_Grate", "white": "/Game/Materials/CEO/M_Break_White",
    "shelter_glass": "/Game/City/Furniture/M_Furn_Glass", "darkmetal": "/Game/City/Furniture/M_Furn_DarkMetal",
    # cars (street_traffic.py)
    "car_glass": TR + "M_Traf_Glass", "car_trim": TR + "M_Traf_Trim", "car_plate": TR + "M_Traf_Plate",
    "car_chrome": TR + "M_Traf_Chrome", "car_head": TR + "M_Traf_Head", "car_tail": TR + "M_Traf_Tail",
    "car_tyre": TR + "M_Traf_Tyre", "car_rim_std": TR + "M_Traf_Rim_std", "car_rim_lux": TR + "M_Traf_Rim_lux",
    # yachts (bay_boats_detail.py)
    "gel_white": BD + "M_Boatd_GelWhite", "gel_grey": BD + "M_Boatd_GelGrey", "gel_navy": BD + "M_Boatd_GelNavy",
    "boat_glass": BD + "M_Boatd_Glass", "stainless": BD + "M_Boatd_Stainless", "antifoul": BD + "M_Boatd_Antifoul",
}
BOAT_MESH = {"bottom": BD + "SM_Boatd_HullBottom", "stripe": BD + "SM_Boatd_HullStripe",
             "top": BD + "SM_Boatd_HullTopsides", "deck": BD + "SM_Boatd_HullDeck", "cabin": BD + "SM_Boatd_Cabin",
             "cabglass": BD + "SM_Boatd_CabinGlass"}

# ------------------------------------------------------------------ sizes (cm)
WALK = 500.0              # job 45's sidewalks
LAMP_IN = 60.0            # job 45's lamps stand 60 cm in from the kerb
PALM_IN = 110.0           # palm grate centre from the kerb
BENCH_IN = 122.0          # bench centre from the kerb (it spans about 92..152)
RAIL_IN = 20.0            # railing line from the water edge (only where out_seawall's railing doesn't stand)
POST_IN = 50.0            # festoon post line from the water edge (its 9 cm plate clears the coping's inner face)
COPING = 38.0             # out_seawall's coping: from the slab edge to 38 cm in, top z -3719
WALL_POST_IN = 8.0        # out_seawall's railing posts: 8 cm in from the slab edge, every 2 m or less
RIPRAP = ("wallx_stones", "wallx_core")   # out_seawall's rock apron in the water off the slab's water faces
EDGE_OUT = 150.0          # the harbour walk test point beyond the edge (must lie in the bay water)
FESTOON_STEP = 1000.0
RAIL_H = 107.0
WATER_Z = -3750.0         # bay water surface (tower_city_bay.WZ)
BERTH_OFF = 35.0          # yacht deck edge to the pier head's outer face
PIER_W = 150.0            # pier stem width, between two of out_seawall's railing posts
HEAD_W = 200.0            # pier head width (out from the stem's end); the yacht lies alongside its outer face
DECK_T = 14.0             # pier deck thickness
PIER_Z = WATER_Z + 45.0   # pier deck top, as job 29's walkways: the rock apron's stones reach about -3717 under it
RAMP_L = 160.0            # the stem's first 1.6 m ramps from the coping top (-3719) up to PIER_Z (under 9 %)
YACHTS = [1500.0, 2200.0, 1300.0, 2600.0, 1800.0, 1100.0, 2000.0]
BERTH_GAP = 650.0
PED_IN = 40.0             # berth power pedestal centre from the pier head's outer face
CAFE_WORDS = re.compile(r"\b(BAR|GELATO|BAKERY|WINE|CAFE|COFFEE|KITCHEN|BISTRO|TRATTORIA)\b")   # food and drink only
STOP_NAMES = ["MARINA NORTH", "HALYARD QUAY"]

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
STD_KINDS = [("sedan", 45.0), ("hatch", 20.0), ("suv", 35.0)]
LUX_KINDS = [("coupe", 35.0), ("gt", 35.0), ("bigsuv", 30.0)]
PAINT_STD = [("white", 3.0), ("black", 3.0), ("silver", 3.0), ("graphite", 2.5), ("grey", 2.0), ("navy", 2.0),
             ("blue", 1.0), ("red", 0.8)]
PAINT_LUX = [("perla", 3.0), ("nero", 3.0), ("grigio", 2.5), ("argento", 2.0), ("notte", 2.0), ("rosso", 1.0)]
BADGES = {"std": ["disc", "bar", "square"], "coupe": ["disc", "oval"], "gt": ["diamond", "twin"],
          "bigsuv": ["bar", "square"]}
WORDMARK = {"coupe": 6, "gt": 7, "bigsuv": 9}      # letters in the invented word mark (a chrome bar this long)
LUX_SHARE = 0.5
PARK_IN = 115.0           # parked car centre line from the kerb (a 2.04 m big SUV keeps 13 cm off the kerb face)
LANE_OFF = 150.0          # moving car centre line from the carriageway's centre line (2.5 m lanes between the rows)
SLOT = 650.0
FILL = 0.62
JUNCTION_CAR_PAD = 800.0
JUNCTION_PARK_PAD = 1000.0

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MEL = unreal.MaterialEditingLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
L = []
STATS = {}
LIGHTS = [0]


def log(msg):
    L.append(str(msg))
    print("BXNL", msg)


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


class Batch:
    """Instances queued by (part key, mesh, material); each becomes one ISM actor labelled bxnl_<key>."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        self.q.setdefault((key, mesh), (mat, [], shadow))[1].append(t)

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
        for (key, mesh), (mat, ts, shadow) in sorted(self.q.items(), key=lambda kv: kv[0][0]):
            ism_actor(key, mesh, mat, ts, shadow)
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
def make_flat(name, rgb, rough, metal=0.0, glow=0.0, two_sided=False):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path)
    if m is None:
        m = TOOLS.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create %s" % path)
    MEL.delete_all_material_expressions(m)
    if two_sided:
        m.set_editor_property("two_sided", True)
    c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    MEL.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    if glow:
        e = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 200)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * glow, rgb[1] * glow, rgb[2] * glow, 1.0))
        MEL.connect_material_property(e, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    for val, prop, y in ((rough, unreal.MaterialProperty.MP_ROUGHNESS, 400),
                         (metal, unreal.MaterialProperty.MP_METALLIC, 500)):
        k = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -250, y)
        k.set_editor_property("r", float(val))
        MEL.connect_material_property(k, "", prop)
    MEL.recompile_material(m)
    return m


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
    M["rope"] = make_flat("M_Bxnl_Rope", (0.72, 0.71, 0.66), 0.85)
    M["slat"] = make_flat("M_Bxnl_Slat", (0.40, 0.41, 0.42), 0.55)            # pale grey composite, no wood
    M["fender"] = make_flat("M_Bxnl_Fender", (0.78, 0.79, 0.80), 0.45)
    M["ad"] = make_flat("M_Bxnl_AdGlow", (0.62, 0.78, 0.92), 0.5, glow=2.5)
    M["ad_ink"] = make_flat("M_Bxnl_AdInk", (0.02, 0.06, 0.14), 0.4, glow=0.6)
    M["ad_sun"] = make_flat("M_Bxnl_AdSun", (1.0, 0.70, 0.36), 0.4, glow=3.0)
    M["pedglow"] = make_flat("M_Bxnl_PedestalGlow", (0.45, 1.0, 0.65), 0.4, glow=5.0)
    M["canvas"] = make_flat("M_Bxnl_Canvas", (0.78, 0.78, 0.76), 0.8)       # white parasol and valance canvas
    log("materials: %d existing loaded, 8 made in %s; %d meshes found" % (len(EXISTING), ASSETS, len(G)))
    return M, G


# ------------------------------------------------------------------ the world: json, traces, jobs 45 and 46
def read_json():
    if not os.path.exists(BLOCKS_JSON):
        raise RuntimeError("bayx_north_blocks.json not found next to this script: job 45 (bayx_north_streets) must "
                           "run first and write it")
    with open(BLOCKS_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)
    pad = data.get("pad") or {}
    lv = data.get("levels") or {}
    streets = data.get("streets") or []
    blocks = data.get("blocks") or []
    if not streets or not pad:
        raise RuntimeError("bayx_north_blocks.json holds no pad or streets")
    top = float(pad.get("top", -3740.0))
    W = {"pad": (float(pad["x0"]), float(pad["x1"]), float(pad["y0"]), float(pad["y1"])),
         "walk_z": float(lv.get("sidewalk_top", top + 17.0)), "road_z": float(lv.get("asphalt_top", top + 2.0)),
         "lot_z": float(lv.get("lot_top", top + 16.5)),
         "aves": [(float(s["x0"]), float(s["x1"]), float(s["y0"]), float(s["y1"])) for s in streets
                  if s.get("kind") == "avenue"],
         "crosses": [(float(s["x0"]), float(s["x1"]), float(s["y0"]), float(s["y1"])) for s in streets
                     if s.get("kind") == "cross_street"],
         "blocks": [(str(b.get("name")), float(b["x0"]), float(b["x1"]), float(b["y0"]), float(b["y1"]))
                    for b in blocks]}
    log("json: pad %s; %d avenues, %d cross streets, %d blocks; sidewalk z %.1f, asphalt z %.1f"
        % (W["pad"], len(W["aves"]), len(W["crosses"]), len(W["blocks"]), W["walk_z"], W["road_z"]))
    return W


_IGNORE = []


def hidden_actors():
    """Our own actors, and every actor whose meshes are all hidden (job 45's hidden old towers keep collision)."""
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


def ism_instances(label):
    """World positions of every instance of the level's ISM actors whose label is `label`."""
    out = []
    for a in EAS.get_all_level_actors():
        if a.get_actor_label() != label:
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                out.append((t.translation.x, t.translation.y))
    return out


def computed_lamps(W):
    """Job 45's lamp rule, for when its lamps cannot be read from the level: every 25 m, 60 cm in from the kerb, none
    within 9 m of a junction."""
    aves, crs = W["aves"], W["crosses"]
    out = []
    wx0 = min(a[0] for a in aves) if aves else W["pad"][0]
    gx1 = W["pad"][1]
    gy0, gy1 = W["pad"][2], W["pad"][3]
    for a0, a1, _y0, _y1 in aves:
        for x in (a0 + WALK - LAMP_IN, a1 - WALK + LAMP_IN):
            y = gy0 + 1100.0
            while y < gy1 - 500.0:
                if not any(c[2] + WALK - 900 < y < c[3] - WALK + 900 for c in crs):
                    out.append((x, y))
                y += 2500.0
    for _x0, _x1, c0, c1 in crs:
        for y in (c0 + WALK - LAMP_IN, c1 - WALK + LAMP_IN):
            x = wx0 + 1100.0
            while x < gx1 - 500.0:
                if not any(a[0] + WALK - 900 < x < a[1] - WALK + 900 for a in aves):
                    out.append((x, y))
                x += 2500.0
    return out


def read_shops():
    """Job 46's shop names (TextRender actors bxnt_<block>_shopNN): (label, words, x, y, z, yaw)."""
    out = []
    for a in EAS.get_all_level_actors():
        lb = a.get_actor_label()
        if not (lb.startswith("bxnt_") and "_shop" in lb):
            continue
        try:
            words = str(a.text_render.get_editor_property("text"))
        except Exception:  # noqa: BLE001
            words = ""
        loc, rot = a.get_actor_location(), a.get_actor_rotation()
        out.append((lb, words, loc.x, loc.y, loc.z, rot.yaw))
    return sorted(out)


# ------------------------------------------------------------------ the street model
def junctions(W):
    """Carriageway rectangles of every junction of an avenue and a cross street."""
    return [(a[0] + WALK, a[1] - WALK, c[2] + WALK, c[3] - WALK) for a in W["aves"] for c in W["crosses"]]


def runs(W, lamps):
    """Every sidewalk run: axis ('x' or 'y': the direction it runs), K (kerb line), sgn (+1/-1: the sidewalk lies on
    that side of K), the along range, and the job 45 lamps standing on it (along coordinates, sorted)."""
    out = []
    for i, (x0, x1, y0, y1) in enumerate(W["aves"]):
        out.append({"name": "ave%d_W" % i, "axis": "y", "K": x0 + WALK, "sgn": -1.0, "s0": y0, "s1": y1, "ave": i})
        out.append({"name": "ave%d_E" % i, "axis": "y", "K": x1 - WALK, "sgn": 1.0, "s0": y0, "s1": y1, "ave": i})
    for i, (x0, x1, y0, y1) in enumerate(W["crosses"]):
        out.append({"name": "crs%d_S" % i, "axis": "x", "K": y0 + WALK, "sgn": -1.0, "s0": x0, "s1": x1, "ave": None})
        out.append({"name": "crs%d_N" % i, "axis": "x", "K": y1 - WALK, "sgn": 1.0, "s0": x0, "s1": x1, "ave": None})
    for r in out:
        line = r["K"] + r["sgn"] * LAMP_IN
        r["lamps"] = sorted((y if r["axis"] == "y" else x) for x, y in lamps
                            if abs((x if r["axis"] == "y" else y) - line) < 20.0
                            and r["s0"] <= (y if r["axis"] == "y" else x) <= r["s1"])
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


def on_slab(W, x0, x1, y0, y1, margin):
    """The box (grown by margin) lies over the slab, inside its edges."""
    px0, px1, py0, py1 = W["pad"]
    return (min(x0, x1) - margin >= px0 and max(x0, x1) + margin <= px1 and
            min(y0, y1) - margin >= py0 and max(y0, y1) + margin <= py1)


def clear_ok(clear, W, x0, x1, y0, y1, z0, z1, margin=15.0, what="", skip=None):
    """clear.is_clear, except that a box over the slab leaves out out_seawall's riprap: its stones and core panels lie
    in the water outside the wall face, but their tilted bounding boxes reach up to about 1.4 m in
    over the slab, so the Clearance would read the harbour walk as full of rock. skip names other labels to leave out
    (the piers pass RIPRAP themselves: their piles go down through the rock apron)."""
    if skip is None:
        skip = RIPRAP if on_slab(W, x0, x1, y0, y1, margin) else ()
    why = clear.blocked_by(x0, x1, y0, y1, z0, z1, margin=margin)
    if why is not None and skip and str(why).startswith(skip):
        q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))
        why = next((clear.boxes[i][1] for i in clear._hits(q, margin)
                    if not str(clear.boxes[i][1]).startswith(skip)), None)
    if why is not None:
        clear.skipped += 1
        if what:
            log("skip %s: blocked by %s" % (what, why))
        return False
    return True


def is_clear_box(clear, W, cx, cy, hx, hy, z0, z1, what, margin=15.0):
    return clear_ok(clear, W, cx - hx, cx + hx, cy - hy, cy + hy, z0, z1, margin=margin, what=what)


def claim_box(clear, cx, cy, hx, hy, z0, z1):
    clear.claim(cx - hx, cx + hx, cy - hy, cy + hy, z0, z1)


# ------------------------------------------------------------------ street furniture
def palm_slot(B, clear, W, r, s, idx):
    """A palm in a 1.2 m steel grate with an in-ground lens and a shadowless uplight on the trunk."""
    x, y = run_pt(r, s, PALM_IN)
    g = surface(x, y, W["walk_z"])
    if g is None:
        log("  palm at %.0f,%.0f skipped: no sidewalk traced" % (x, y))
        return False
    if not is_clear_box(clear, W, x, y, 60.0, 60.0, g + 1.0, g + 700.0, "palm at %.0f,%.0f" % (x, y)):
        return False
    B.box("grate", W["M"]["grate"], x - 60.0, x + 60.0, y - 60.0, y + 60.0, g - 2.0, g + 0.8)
    yaw = (s * 0.61 + idx * 47.0) % 360.0
    B.mesh("palm", W["G"]["palm"], x, y, g + 0.8, yaw, 0.72 + 0.06 * (idx % 3))
    lx, ly = run_pt(r, s + 38.0, PALM_IN + 28.0)          # the lens sits in the grate, aimed up the trunk
    B.cyl("palm_lens_ring", W["M"]["steel"], lx, ly, g + 0.8, g + 1.6, 9.0)
    B.cyl("palm_lens", W["M"]["lens"], lx, ly, g + 1.6, g + 2.1, 6.5, shadow=False)
    spot_up("palmup_%d" % idx, lx, ly, g + 6.0, 220.0, 1400.0)
    claim_box(clear, x, y, 60.0, 60.0, g, g + 700.0)
    stat("palms")
    return True


def bench(B, clear, W, r, s, tag):
    """A bench with its back to the kerb, seat facing the sidewalk: pale composite slats on a black sled frame."""
    x, y = run_pt(r, s, BENCH_IN)
    g = surface(x, y, W["walk_z"])
    if g is None:
        return False
    yaw = run_yaw(r)
    hx, hy = (35.0, 100.0) if r["axis"] == "y" else (100.0, 35.0)
    if not is_clear_box(clear, W, x, y, hx, hy, g + 1.0, g + 90.0, "bench %s" % tag):
        return False
    M = W["M"]
    f = Frame(B, x, y, g, yaw)
    for dx in (-18.0, -9.0, 0.0, 9.0, 18.0):                        # five seat slats
        f.box("bench_slat", M["slat"], dx, 0.0, 45.0, 7.5, 186.0, 2.4)
    for z in (60.0, 70.0, 80.0):                                    # three back slats, leaning back
        f.box("bench_slat", M["slat"], -25.4 - 0.176 * (z - 62.0), 0.0, z, 2.2, 186.0, 7.0, pitch=10.0)  # on the posts
    for sy in (-84.0, 84.0):                                        # sled frames
        f.box("bench_frame", M["black"], 20.0, sy, 21.5, 3.0, 4.0, 43.0)         # legs end inside the seat rail
        f.box("bench_frame", M["black"], -20.0, sy, 21.5, 3.0, 4.0, 43.0)
        f.box("bench_frame", M["black"], -28.0, sy, 62.0, 3.0, 3.5, 36.0, pitch=10.0)
        f.box("bench_frame", M["black"], -3.0, sy, 42.3, 56.0, 3.0, 3.0)        # seat rail, back post to front leg
        f.box("bench_frame", M["black"], -2.0, sy, 63.0, 52.0, 3.0, 2.5)        # armrest, back post to front
        f.box("bench_frame", M["black"], 23.5, sy, 53.6, 2.5, 4.0, 19.6)        # arm support, rail to armrest
    f.box("bench_frame", M["black"], -20.0, 0.0, 8.0, 2.0, 166.0, 2.0)      # stretcher between the rear legs
    claim_box(clear, x, y, hx, hy, g, g + 90.0)
    stat("benches")
    return True


def litter_bin(B, clear, W, r, s, tag):
    x, y = run_pt(r, s, LAMP_IN)
    g = surface(x, y, W["walk_z"])
    if g is None or not is_clear_box(clear, W, x, y, 26.0, 26.0, g + 1.0, g + 100.0, "bin %s" % tag):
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


def bus_stop(B, clear, W, r, s, name, idx):
    """A glass shelter 4 m long on the kerb side of the sidewalk, back to the building, open to the road: bench, a lit
    panel with an invented abstract graphic at the downstream end, a route totem with the stop's invented name."""
    yaw = run_yaw(r) + 180.0                      # the shelter faces the road
    x, y = run_pt(r, s, 105.0)
    g = surface(x, y, W["walk_z"])
    if g is None:
        return False
    hx, hy = (80.0, 215.0) if r["axis"] == "y" else (215.0, 80.0)
    if not is_clear_box(clear, W, x, y, hx, hy, g + 1.0, g + 300.0, "bus stop %s" % name):
        return False
    M = W["M"]
    f = Frame(B, x, y, g, yaw)            # lx toward the road, ly along the kerb
    for ly in (-195.0, 195.0):
        for lx in (-60.0, 55.0):
            f.box("stop_post", M["darkmetal"], lx, ly, 125.0, 6.0, 6.0, 250.0)
    f.box("stop_roof", M["white"], 0.0, 0.0, 256.0, 150.0, 410.0, 12.0)
    f.box("stop_roof_glow", M["lampglow"], 0.0, 0.0, 249.2, 100.0, 360.0, 1.6, shadow=False)
    f.box("stop_glass", M["shelter_glass"], -60.0, 0.0, 135.0, 1.2, 384.0, 210.0, shadow=False)        # back pane
    f.box("stop_glass", M["shelter_glass"], -8.0, -195.0, 135.0, 98.0, 1.2, 210.0, shadow=False)       # end pane
    f.box("stop_rail", M["darkmetal"], -60.0, 0.0, 30.0, 4.0, 386.0, 4.0)
    f.box("stop_rail", M["darkmetal"], -60.0, 0.0, 241.0, 4.0, 386.0, 4.0)
    for ly in (-120.0, 0.0, 120.0):                                    # bench: slats on three brackets
        f.box("stop_bench_leg", M["darkmetal"], -38.0, ly, 22.0, 30.0, 4.0, 44.0)
    f.box("stop_bench", M["slat"], -36.0, 0.0, 46.0, 36.0, 300.0, 4.0)
    # lit panel at the other end: a glowing case with an invented graphic (a sun over three waves)
    f.box("stop_panel_case", M["darkmetal"], -2.5, 195.0, 135.0, 122.0, 10.0, 200.0)     # post to post
    for side in (-1.0, 1.0):
        pf = Frame(B, *f.pt(-2.5, 195.0 + side * 5.3), g, yaw)
        pf.box("stop_panel", M["ad"], 0.0, 0.0, 140.0, 100.0, 0.6, 170.0, shadow=False)
        pf.box("stop_panel_sun", M["ad_sun"], 0.0, side * 0.6, 175.0, 30.0, 0.6, 30.0, shadow=False)
        for k in range(3):
            pf.box("stop_panel_ink", M["ad_ink"], 0.0, side * 0.6, 100.0 + 22.0 * k, 80.0 - 14.0 * k, 0.6, 7.0,
                   shadow=False)
    # route totem at the upstream end, 60 cm past the shelter, with the stop's name on both faces
    tx, ty = f.pt(30.0, -270.0)
    B.cyl("stop_totem", M["darkmetal"], tx, ty, g, g + 290.0, 5.0)
    tf = Frame(B, tx, ty, g, yaw)
    tf.box("stop_totem_sign", M["white"], 0.0, 0.0, 262.0, 4.0, 52.0, 52.0)
    tf.box("stop_totem_glow", M["ad"], 0.0, 0.0, 262.0, 5.2, 46.0, 10.0, shadow=False)
    for sgn in (-1.0, 1.0):
        nx, ny = tf.pt(sgn * 2.6, 0.0)
        text("stop%d_%s" % (idx, "a" if sgn > 0 else "b"), name, nx, ny, g + 245.0, yaw if sgn > 0 else yaw + 180.0,
             6.5, color=(20, 40, 70))
    claim_box(clear, x, y, hx, hy, g, g + 300.0)
    claim_box(clear, tx, ty, 10.0, 10.0, g, g + 300.0)
    stat("bus_stops")
    return True


def walk_segments(W, r):
    """The usable stretches of run r's sidewalk (along ranges): the run minus the street carriageways crossing it, kept
    9 m off every junction carriageway (job 45's crossings, dropped kerbs and lamp-free corners) and 3 m off the pad's
    edge. Cross-street runs start at the west avenue's outer edge (the old boardwalk lies west of it)."""
    if r["axis"] == "y":
        cuts = [(c[2] + WALK, c[3] - WALK) for c in W["crosses"]]
        lo, hi = r["s0"], r["s1"]
    else:
        cuts = [(a[0] + WALK, a[1] - WALK) for a in W["aves"]]
        lo, hi = max(r["s0"], min(a[0] for a in W["aves"])), r["s1"]
    out, a = [], lo
    for c0, c1 in sorted(cuts):
        if c1 <= lo or c0 >= hi:
            continue
        if c0 > a:
            out.append((a, c0))
        a = max(a, c1)
    if a < hi:
        out.append((a, hi))
    res = []
    for s0, s1 in out:
        u0 = s0 + (900.0 if any(abs(s0 - c[1]) < 1.0 for c in cuts) else 300.0)
        u1 = s1 - (900.0 if any(abs(s1 - c[0]) < 1.0 for c in cuts) else 300.0)
        if u1 - u0 >= 1000.0:
            res.append((u0, u1))
    return res


def furniture_slots(seg, lamps):
    """Palm slots on one sidewalk stretch: midway between two lamps 20-30 m apart, and midway between the stretch end
    and its last lamp when that leaves 11 m or more."""
    u0, u1 = seg
    ls = [s for s in lamps if u0 < s < u1]
    anchors = [(u0, False)] + [(s, True) for s in ls] + [(u1, False)]
    out = []
    for (a, la), (b, lb) in zip(anchors, anchors[1:]):
        if la and lb and 2000.0 <= b - a <= 3000.0:
            out.append((a + b) / 2.0)
        elif (la or lb) and not (la and lb) and b - a >= 1100.0:
            out.append((a + b) / 2.0)
        elif not (la or lb) and b - a >= 1100.0:
            out.append((a + b) / 2.0)
    return out


def furnish(B, clear, W, rs):
    """Palms between the lamps, a bench beside each palm, a bin beside each lamp; a bus stop each way on the west
    avenue in place of a palm. Returns the bus stop kerb zones (run name, s0, s1) the parked cars keep clear of."""
    blocks = W["blocks"]
    stop_zones = []
    west = min(range(len(W["aves"])), key=lambda i: W["aves"][i][0]) if W["aves"] else None
    stops_wanted = {}
    if west is not None and blocks:
        cy = sorted((b[3] + b[4]) / 2.0 for b in blocks)
        stops_wanted["ave%d_W" % west] = cy[0]             # northbound stop on the west kerb, by the first block
        stops_wanted["ave%d_E" % west] = cy[-1]            # southbound stop on the east kerb, by the last block
    idx = 0
    for r in rs:
        segs = walk_segments(W, r)
        lamps = r["lamps"]
        slots = [(seg, s) for seg in segs for s in furniture_slots(seg, lamps)]
        stop_s = None
        if r["name"] in stops_wanted and slots:
            stop_s = min((s for _seg, s in slots), key=lambda s: abs(s - stops_wanted[r["name"]]))
        for j, (seg, s) in enumerate(slots):
            idx += 1
            if s == stop_s:
                name = STOP_NAMES[len(stop_zones) % len(STOP_NAMES)]
                if bus_stop(B, clear, W, r, s, name, len(stop_zones)):
                    stop_zones.append((r["name"], s - 1300.0, s + 1300.0))
                    log("  bus stop %s on %s at %.0f" % (name, r["name"], s))
                    continue
            palm_slot(B, clear, W, r, s, idx)
            # the bench 6.5 m from the palm, on whichever side stays on the stretch and 3 m off every lamp
            for d in ((650.0, -650.0) if j % 2 == 0 else (-650.0, 650.0)):
                sb = s + d
                if seg[0] + 120.0 <= sb <= seg[1] - 120.0 and all(abs(sb - la) >= 300.0 for la in lamps):
                    bench(B, clear, W, r, sb, "%s %d" % (r["name"], j))
                    break
        for k, s in enumerate(lamps):
            if not any(seg[0] - 300.0 <= s <= seg[1] + 300.0 for seg in segs):
                continue
            litter_bin(B, clear, W, r, s + (115.0 if k % 2 == 0 else -115.0), "%s %d" % (r["name"], k))
    log("furniture: %d palms, %d benches, %d bins, %d bus stops"
        % (STATS.get("palms", 0), STATS.get("benches", 0), STATS.get("bins", 0), STATS.get("bus_stops", 0)))
    return stop_zones


# ------------------------------------------------------------------ the harbour walk: water edges
def in_bay(x, y):
    """In the bay's water (city_clear.WATER: water A and B of tower_city_bay)."""
    return any(r[0] < x < r[1] and r[2] < y < r[3] for r in CC.WATER)


def water_edges(W):
    """Stretches of the pad's edge with the bay beyond and a sidewalk on top: dicts with name, axis (the direction
    the edge runs), F (the edge line), out (+1/-1, the side the water is on), a0..a1 (along) and z (the walk top).
    Sampled every 25 cm. The water side is read from the bay's water rectangles (city_clear.WATER), not traced:
    out_seawall's rock apron stands about 20 cm over the water for 4-5 m off the wall face, so a trace there finds
    rock, and the slab's west part (x < -2500) meets dry land below the slab top, which a trace would read as water.
    An end that meets a street end (asphalt, with job 45's crossing and dropped kerb) is pulled back 1 m, an end at a
    pad corner stops 20 cm short of the corner, where the other edge's railing turns."""
    x0, x1, y0, y1 = W["pad"]
    cands = [("east", "y", x1, 1.0, y0, y1), ("north", "x", y1, 1.0, x0, x1),
             ("south", "x", y0, -1.0, x0, x1), ("west", "y", x0, -1.0, y0, y1)]
    step = 25.0
    edges = []
    for name, axis, F, sgn, lo, hi in cands:
        runs_, cur = [], None
        s = lo + step / 2.0
        while s < hi:
            ox, oy = (F + sgn * EDGE_OUT, s) if axis == "y" else (s, F + sgn * EDGE_OUT)
            ix, iy = (F - sgn * 30.0, s) if axis == "y" else (s, F - sgn * 30.0)
            walk = surface(ix, iy, W["walk_z"], 6.0, 6.0)        # sidewalk level only (asphalt ends carry crossings)
            ok = in_bay(ox, oy) and walk is not None
            if ok and cur is not None and abs(walk - cur[2]) <= 3.0:
                cur[1] = s + step / 2.0
            else:
                if cur is not None:
                    runs_.append(cur)
                cur = [s - step / 2.0, s + step / 2.0, walk] if ok else None
            s += step
        if cur is not None:
            runs_.append(cur)
        for a, b, z in runs_:
            a = lo + RAIL_IN if a - lo < 30.0 else a + 100.0
            b = hi - RAIL_IN if hi - b < 30.0 else b - 100.0
            if b - a >= 300.0:
                edges.append({"name": name, "axis": axis, "F": F, "out": sgn, "a0": a, "a1": b, "z": z,
                              "corner0": abs(a - lo - RAIL_IN) < 0.1, "corner1": abs(hi - RAIL_IN - b) < 0.1})
    for e in edges:
        log("  harbour walk edge %s: %.0f..%.0f at z %.1f" % (e["name"], e["a0"], e["a1"], e["z"]))
    return edges


def edge_pt(e, s, d):
    """World (x, y) on edge e at along s, d in from the water edge (onto the walk)."""
    if e["axis"] == "y":
        return e["F"] - e["out"] * d, s
    return s, e["F"] - e["out"] * d


def wall_posts_on(W, e):
    """out_seawall's railing posts (wallx_rail_posts) on edge e: their along positions, sorted."""
    out = []
    for x, y in W["wall_posts"]:
        d = (e["F"] - x) * e["out"] if e["axis"] == "y" else (e["F"] - y) * e["out"]
        s = y if e["axis"] == "y" else x
        if abs(d - WALL_POST_IN) <= 6.0 and e["a0"] - 250.0 <= s <= e["a1"] + 250.0:
            out.append(s)
    return sorted(out)


def railing(B, clear, W, e, gates, posts):
    """Stainless railing 20 cm in from the edge, split at the berth gates: posts on base plates every 1.5 m or less, a
    handrail and two mid rails. Left out where out_seawall's black railing (posts 8 cm in, every 2 m or less) already
    stands along the edge, so the walk never gets two railings side by side. Each run is clear-checked as one strip
    (its ends 12 cm short, so two railings may meet at a pad corner, where the second one shares the first one's
    corner post). The rails of the east-west edges sit 0.5 cm higher than those of the north-south ones, so the two
    never share a top at a corner."""
    M = W["M"]
    wp = wall_posts_on(W, e)
    if len(wp) >= 2 and len(wp) >= (e["a1"] - e["a0"]) / 250.0:
        log("  railing %s %.0f..%.0f: left out, out_seawall's railing stands there (%d posts)"
            % (e["name"], e["a0"], e["a1"], len(wp)))
        return
    dz = 0.5 if e["axis"] == "x" else 0.0
    z = e["z"]
    cuts = sorted(gates)
    spans, a = [], e["a0"]
    for g0, g1 in cuts:
        if g0 > a:
            spans.append((a, g0))
        a = max(a, g1)
    if a < e["a1"]:
        spans.append((a, e["a1"]))
    for a0, a1 in spans:
        if a1 - a0 < 60.0:
            continue
        p0, p1 = edge_pt(e, a0, RAIL_IN), edge_pt(e, a1, RAIL_IN)
        hx0, hx1 = sorted((p0[0], p1[0]))
        hy0, hy1 = sorted((p0[1], p1[1]))
        c0, c1 = edge_pt(e, a0 + 12.0, RAIL_IN), edge_pt(e, a1 - 12.0, RAIL_IN)
        if not clear_ok(clear, W, min(c0[0], c1[0]) - 4, max(c0[0], c1[0]) + 4, min(c0[1], c1[1]) - 4,
                        max(c0[1], c1[1]) + 4, z + 1.0, z + RAIL_H + 6.0, margin=3.0,
                        what="railing %s %.0f..%.0f" % (e["name"], a0, a1)):
            continue
        n = max(1, int(math.ceil((a1 - a0) / 150.0)))
        for i in range(n + 1):
            s = a0 + (a1 - a0) * i / n
            x, y = edge_pt(e, s, RAIL_IN)
            if any(abs(x - px) < 3.0 and abs(y - py) < 3.0 for px, py in posts):
                continue
            posts.append((x, y))
            B.cyl("rail_plate", M["stainless"], x, y, z, z + 1.2, 6.5)
            B.cyl("rail_post", M["stainless"], x, y, z + 1.2, z + RAIL_H - 3.0, 2.4)
        for h, t, key in ((RAIL_H, 5.0, "rail_hand"), (72.0, 2.2, "rail_mid"), (38.0, 2.2, "rail_mid")):
            zc = (z + h - t / 2.0 if key == "rail_hand" else z + h) + dz
            # past the end posts by half the rail; at a pad corner 0.6 cm less, so the two corner rails cross
            # inside each other and no end face lies in the other rail's side face
            e0 = t / 2.0 - (0.6 if (e["corner0"] and abs(a0 - e["a0"]) < 0.1) else 0.0)
            e1 = t / 2.0 - (0.6 if (e["corner1"] and abs(a1 - e["a1"]) < 0.1) else 0.0)
            q0, q1 = edge_pt(e, a0 - e0, RAIL_IN), edge_pt(e, a1 + e1, RAIL_IN)
            B.seg3(key, M["stainless"], (q0[0], q0[1], zc), (q1[0], q1[1], zc), t)
        clear.claim(hx0 - 4, hx1 + 4, hy0 - 4, hy1 + 4, z, z + RAIL_H + 6.0)
        stat("railing_m", int((a1 - a0) / 100.0))


def festoon(B, clear, W, e, keep_off, kidx):
    """Festoon string lights along the walk: slim black posts every 10 m on the water side, a sagging wire between
    them with warm and amber bulbs every 55 cm."""
    M = W["M"]
    z = e["z"]
    n = max(1, int(round((e["a1"] - e["a0"] - 200.0) / FESTOON_STEP)))
    cand = [e["a0"] + 100.0 + (e["a1"] - e["a0"] - 200.0) * i / n for i in range(n + 1)]
    posts = []
    for s in cand:
        for _ in range(4):                               # slide past a gate, a pedestal or a bollard
            hit = [k for k in keep_off if k[0] - 60.0 < s < k[1] + 60.0]
            if not hit:
                break
            s = hit[0][1] + 61.0 if s > (hit[0][0] + hit[0][1]) / 2.0 else hit[0][0] - 61.0
        if not (e["a0"] + 30.0 <= s <= e["a1"] - 30.0):
            continue
        x, y = edge_pt(e, s, POST_IN)
        g = surface(x, y, z, 6.0, 6.0)
        if g is None or not is_clear_box(clear, W, x, y, 8.0, 8.0, g + 1.0, g + 430.0, "festoon post", margin=5.0):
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
            B.cyl("festoon_holder", M["black"], p[0], p[1], p[2] - 4.5, p[2] - 0.4, 1.4, shadow=False)
            B.sphere("festoon_bulb_a" if kidx[0] % 3 else "festoon_bulb_b", M["bulb_a"] if kidx[0] % 3 else M["bulb_b"],
                     p[0], p[1], p[2] - 8.0, 3.6, shadow=False)
            stat("festoon_bulbs")


# ------------------------------------------------------------------ yachts (bay_boats_detail.py's builder, on main)
Z_WL, SHEER, SHEER_FROM, HW_UNIT, TAPER_AT = 20.0, 30.0, 0.30, 16.5, 70.0
CAB_ROOF_X1 = 80.0
STRIPE = {"white": "navy", "grey": "white", "navy": "white"}


def outline_half(x):
    if x <= TAPER_AT:
        return HW_UNIT
    return HW_UNIT * math.cos(math.asin(min(1.0, (x - TAPER_AT) / (100.0 - TAPER_AT))))


def yacht_dims(length):
    beam = length / (3.0 + 1.2 * max(0.0, min(1.0, (length - 1200.0) / 1400.0)))
    hh = min(260.0, max(90.0, 0.11 * length))
    return beam, hh


def build_yacht(B, M, G, x, y, yaw, length, colour, swim, rng):
    """One motor yacht: bay_boats_detail.build_boat with a grey composite cockpit and a light line under the roof.
    Returns the deck height function and the beam."""
    beam, hh = yacht_dims(length)
    z_keel = WATER_Z - hh * Z_WL / 100.0
    sheer = lambda t: max(0.0, (t - SHEER_FROM) / (1.0 - SHEER_FROM)) ** 2  # noqa: E731
    deck_z = lambda t: z_keel + hh * (100.0 + SHEER * sheer(t)) / 100.0  # noqa: E731
    lx_at = lambda t: -length / 2 + t * length  # noqa: E731
    half_beam = lambda t: 0.5 * beam * outline_half(100.0 * t) / HW_UNIT  # noqa: E731
    zd = deck_z(0.0)
    fly = length >= 1800.0
    white, glass, steel = M["gel_white"], M["boat_glass"], M["stainless"]

    def lbox(key, mat, lx0, lx1, ly0, ly1, z0, z1):
        cx, cy = to_world(x, y, yaw, (lx0 + lx1) / 2, (ly0 + ly1) / 2)
        B.add("yacht_" + key, CUBE, mat, xform(cx, cy, (z0 + z1) / 2, yaw, abs(lx1 - lx0) / 100, abs(ly1 - ly0) / 100,
                                               abs(z1 - z0) / 100))

    def lcyl(key, mat, lx, ly, z0, z1, r):
        wx, wy = to_world(x, y, yaw, lx, ly)
        B.cyl("yacht_" + key, mat, wx, wy, z0, z1, r)

    def panel(key, mat, foot_x, foot_z, thick, width, ln, rake):
        rr = math.radians(rake)
        cx = foot_x - 0.5 * ln * math.sin(rr)
        wx, wy = to_world(x, y, yaw, cx, 0.0)
        B.add("yacht_" + key, CUBE, mat, xform(wx, wy, foot_z + 0.5 * ln * math.cos(rr), yaw, thick / 100,
                                               width / 100, ln / 100, pitch=rake))

    def rail(a, b, thick):
        wa, wb = to_world(x, y, yaw, a[0], a[1]), to_world(x, y, yaw, b[0], b[1])
        B.seg3("yacht_rail", steel, (wa[0], wa[1], a[2]), (wb[0], wb[1], b[2]), thick, ext=0.5)

    hx, hy = to_world(x, y, yaw, -length / 2, 0.0)
    ht = xform(hx, hy, z_keel, yaw, length / 100, beam / 33, hh / 100)
    B.add("yacht_hull_bottom", G["bottom"], M["antifoul"], ht)
    B.add("yacht_hull_stripe_" + STRIPE[colour], G["stripe"], M["gel_" + STRIPE[colour]], ht)
    B.add("yacht_hull_topsides_" + colour, G["top"], M["gel_" + colour], ht)
    B.add("yacht_hull_deck", G["deck"], white, ht)
    lbox("cockpit", M["gel_grey"], lx_at(0.015), lx_at(0.25), -0.45 * beam, 0.45 * beam, zd - 1, zd + 0.6)
    ch = max(110.0, 0.11 * length)
    cx1 = length / 2 - 0.35 * length
    cab_len = length * (0.30 + rng.uniform(-0.03, 0.03))
    cx0 = cx1 - cab_len
    chw = 0.30 * beam
    zc = deck_z((cx0 + length / 2) / length) - 2.0
    roof_front = cx0 + (CAB_ROOF_X1 + 4.0) / 100.0 * cab_len
    wx, wy = to_world(x, y, yaw, cx0, 0.0)
    ct = xform(wx, wy, zc, yaw, cab_len / 100, 2 * chw / 100, ch / 100)
    B.add("yacht_cabin", G["cabin"], white, ct)
    B.add("yacht_cabin_glass", G["cabglass"], glass, ct)
    roof_back = cx0 - (0.30 if fly else 0.10) * cab_len
    z_roof0, z_roof1 = zc + 0.965 * ch, zc + 1.03 * ch
    lbox("roof", white, roof_back, roof_front, -1.04 * chw, 1.04 * chw, z_roof0, z_roof1)
    # evening: a warm light line under the roof overhang, over the cockpit
    lbox("roof_glow", M["lampglow"], roof_back + 6.0, roof_back + 14.0, -0.9 * chw, 0.9 * chw, z_roof0 - 1.5, z_roof0)
    for sgn in (-1, 1):
        lcyl("roof_post", steel, roof_back + 0.04 * cab_len, sgn * 0.95 * chw, zd - 1, z_roof0 + 1, 2.5 if fly else 1.5)
    mast_x, mast_z = (roof_back + roof_front) / 2, z_roof1
    if fly:
        panel("fly_screen", glass, cx0 + 0.74 * cab_len, z_roof1 - 1.0, 1.5, 1.7 * chw, 0.30 * ch, 35.0)
        lbox("fly_console", white, cx0 + 0.56 * cab_len, cx0 + 0.66 * cab_len, -0.55 * chw, 0.55 * chw,
             z_roof1 - 0.5, z_roof1 + 0.30 * ch)
        lbox("fly_seat", white, cx0 + 0.30 * cab_len, cx0 + 0.42 * cab_len, -0.60 * chw, 0.60 * chw,
             z_roof1 - 0.5, z_roof1 + 0.20 * ch)
        zt0, zt1 = z_roof1 + 0.72 * ch, z_roof1 + 0.78 * ch
        lbox("hardtop", white, cx0 - 0.02 * cab_len, cx0 + 0.74 * cab_len, -1.0 * chw, 1.0 * chw, zt0, zt1)
        lbox("roof_glow", M["lampglow"], cx0 + 0.05 * cab_len, cx0 + 0.65 * cab_len, -0.06 * chw, 0.06 * chw,
             zt0 - 1.5, zt0)
        for fx in (0.06, 0.60):
            for sgn in (-1, 1):
                lcyl("hardtop_post", steel, cx0 + fx * cab_len, sgn * 0.88 * chw, z_roof1 - 0.5, zt0 + 1, 3.0)
        mast_x, mast_z = cx0 + 0.36 * cab_len, zt1
    lcyl("mast", steel, mast_x, 0.0, mast_z - 1, mast_z + max(60.0, 0.6 * ch), 1.5)
    rail_h = min(100.0, max(45.0, 0.05 * length))
    for sgn in (-1, 1):
        feet = [(lx_at(t), sgn * 0.90 * half_beam(t), deck_z(t)) for t in (0.40, 0.49, 0.58, 0.67, 0.76, 0.85, 0.93)]
        for lx, ly, z in feet:
            lcyl("rail_post", steel, lx, ly, z - 1, z + rail_h, 1.5)
        feet.append((lx_at(0.985), 0.0, deck_z(0.985)))
        for (lx0, ly0, z0), (lx1, ly1, z1) in zip(feet, feet[1:]):
            for h in (rail_h, 0.5 * rail_h):
                rail((lx0, ly0, z0 + h), (lx1, ly1, z1 + h), 2.5)
    lcyl("rail_post", steel, lx_at(0.985), 0.0, deck_z(0.985) - 1, deck_z(0.985) + rail_h, 1.5)
    if swim:
        lbox("swim", white, -length / 2 - 45, -length / 2 + 30, -0.25 * beam, 0.25 * beam,
             WATER_Z - 0.1 * hh, WATER_Z + 0.12 * hh)
        lbox("swim_deck", M["gel_grey"], -length / 2 - 44, -length / 2 + 29, -0.15 * beam, 0.15 * beam,
             WATER_Z + 0.12 * hh - 1, WATER_Z + 0.12 * hh + 0.8)
    return deck_z, half_beam, beam


def apron_out(clear, e, s0, s1):
    """How far out from the wall face out_seawall's rock apron reaches along s0..s1 (the outer side of its stones' and
    core panels' boxes), or 0 where there is none."""
    far = 900.0
    p0, p1 = edge_pt(e, s0, 0.0), edge_pt(e, s1, -far)
    q = (min(p0[0], p1[0]), max(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[1], p1[1]), WATER_Z - 400.0, WATER_Z + 300.0)
    out = 0.0
    for i in clear._hits(q, 0.0):
        box, who = clear.boxes[i][0], str(clear.boxes[i][1])
        if box is None or not who.startswith(RIPRAP):
            continue
        if e["axis"] == "y":
            d = (box[1] - e["F"]) if e["out"] > 0 else (e["F"] - box[0])
        else:
            d = (box[3] - e["F"]) if e["out"] > 0 else (e["F"] - box[2])
        out = max(out, d)
    return out


def stem_slot(wp, s_want, lo, hi):
    """The along centre of a pier stem between two neighbouring posts of out_seawall's railing (at least PIER_W + 20 cm
    apart), nearest s_want and within lo..hi; s_want itself where that railing doesn't stand."""
    if len(wp) < 2:
        return s_want
    best = None
    for a, b in zip(wp, wp[1:]):
        c = (a + b) / 2.0
        if b - a >= PIER_W + 20.0 and lo <= c <= hi and (best is None or abs(c - s_want) < abs(best - s_want)):
            best = c
    return best


def pier_rails(B, M, e, s0, s1, d0, d1, z):
    """A stainless handrail with one mid rail along a line from (s0, d0) to (s1, d1) on the pier (posts every 1.5 m)."""
    p0, p1 = edge_pt(e, s0, d0), edge_pt(e, s1, d1)
    n = max(1, int(math.ceil(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 150.0)))
    for i in range(n + 1):
        x, y = p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n
        B.cyl("pier_rail_plate", M["stainless"], x, y, z, z + 1.2, 6.0)
        B.cyl("pier_rail_post", M["stainless"], x, y, z + 1.2, z + RAIL_H - 3.0, 2.4)
    for h, t in ((RAIL_H - 2.5, 5.0), (55.0, 2.2)):
        B.seg3("pier_rail", M["stainless"], (p0[0], p0[1], z + h), (p1[0], p1[1], z + h), t, ext=t / 2.0)


def berths(B, clear, W, e, rng, counter):
    """Yachts moored on fixed T-piers off the east harbour walk. out_seawall's rock apron lies in the water 4-5 m off
    the wall face, so a yacht alongside the quay would sit on the rock: each berth gets a pier stem (PIER_W wide, on
    steel piles down through the apron) straight out past the apron to a head HEAD_W wide, and the yacht lies on
    fenders alongside the head's outer face, in open water, abreast of its cockpit, with bow and stern lines to cleats
    at the head's ends. The deck stands at PIER_Z, 14 cm over the coping, so the apron's highest stones stay under it;
    the stem's first RAMP_L ramps up to it from the coping. Handrails along the stem and the head's inner side;
    boarding steps, a power pedestal and the cleats on the head's open outer side. The stem lands on the coping
    between two posts of out_seawall's railing, whose rails still cross the landing: the PC opens a gate there
    (logged), as for job 29's gangway. Returns (gates, keep_off) along the edge for the railing (only built where
    out_seawall's isn't) and the festoon. counter carries the yacht number across the edge's stretches, so the
    lengths and colours keep cycling."""
    M, G = W["M"], W["G"]
    gates, keep_off = [], []
    wp = wall_posts_on(W, e)
    z = e["z"]
    pos = e["a0"] + 500.0
    tries = 0
    while tries < 40:
        tries += 1
        length = YACHTS[counter[0] % len(YACHTS)]
        if pos + length > e["a1"] - 500.0:
            break
        counter[0] += 1
        k = counter[0]
        beam, hh = yacht_dims(length)
        sc = pos + length / 2.0
        pos += length + BERTH_GAP
        bow = 1.0 if k % 2 else -1.0
        if e["axis"] == "y":
            yaw = 90.0 if bow > 0 else 270.0
        else:
            yaw = 0.0 if bow > 0 else 180.0
        # the pier: stem abreast of the cockpit, out past the rock apron; head along the yacht
        s_st = stem_slot(wp, sc - bow * 0.30 * length, sc - 0.45 * length, sc + 0.45 * length)
        if s_st is None:
            log("  berth at %.0f skipped: no gap in out_seawall's railing for a pier stem" % sc)
            continue
        apron = apron_out(clear, e, sc - length / 2.0 - 100.0, sc + length / 2.0 + 100.0)
        d_head = -max(300.0, apron + 40.0)                         # the head's inner face (d < 0 is over the water)
        d_out = d_head - HEAD_W                                    # its outer face, the berth side
        head_l = max(600.0, 0.5 * length)
        h0, h1 = s_st - head_l / 2.0, s_st + head_l / 2.0
        bx, by = edge_pt(e, sc, d_out - (BERTH_OFF + beam / 2.0))
        qx, qy = to_world(0.0, 0.0, yaw, 0.0, 1.0)                     # boat-local +y in world
        q = 1.0 if (qx * (-e["out"]) if e["axis"] == "y" else qy * (-e["out"])) > 0 else -1.0
        wet = trace_z(bx, by, WATER_Z + 400.0, WATER_Z - 300.0)
        if wet is not None and wet > WATER_Z + 5.0:
            log("  berth at %.0f skipped: something stands in the water there (z %.0f)" % (sc, wet))
            continue
        top = WATER_Z + hh * 0.8 + 2.2 * max(110.0, 0.11 * length) + 120.0
        x0, y0 = edge_pt(e, sc - length / 2.0 - 60.0, d_out - 5.0)
        x1, y1 = edge_pt(e, sc + length / 2.0 + 60.0, d_out - (BERTH_OFF + beam + 30.0))
        if not clear_ok(clear, W, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z_keel_of(hh) - 10.0, top,
                        margin=5.0, what="yacht berth at %.0f" % sc, skip=()):
            continue
        # the pier's deck, piles and rails: its piles go down through the rock apron, so that is left out
        pz0 = WATER_Z - 120.0
        stem = _rect(edge_pt(e, s_st - PIER_W / 2.0, -2.5), edge_pt(e, s_st + PIER_W / 2.0, d_head))
        head = _rect(edge_pt(e, h0, d_head), edge_pt(e, h1, d_out))
        if not all(clear_ok(clear, W, *r, pz0, PIER_Z + RAIL_H + 6.0, margin=2.0, what="pier at %.0f" % sc,
                            skip=RIPRAP) for r in (stem, head)):
            continue
        # the landing on the quay: the walk behind the stem must be free (the coping and 1.2 m of sidewalk)
        land = _rect(edge_pt(e, s_st - PIER_W / 2.0 - 10.0, 12.0), edge_pt(e, s_st + PIER_W / 2.0 + 10.0, 160.0))
        if not clear_ok(clear, W, *land, z + 1.0, z + 220.0, margin=3.0, what="pier landing at %.0f" % s_st):
            continue
        colour = ("white", "white", "navy", "white", "grey", "white", "navy")[k % 7]
        deck_z, half_beam, _b = build_yacht(B, M, G, bx, by, yaw, length, colour, length <= 1600.0, rng)
        clear.claim(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z_keel_of(hh), top)
        for r in (stem, head):
            clear.claim(*r, pz0, PIER_Z + RAIL_H + 6.0)
        clear.claim(*land, z, z + 220.0)
        stat("yachts")
        stat("yacht_m", int(length / 100.0))
        # deck: composite slats on a dark steel frame; the stem ramps up from the coping, then runs level at PIER_Z;
        # piles every 2.5 m or less
        rise = PIER_Z - z
        ramp_far = -2.5 - RAMP_L
        cx, cy = edge_pt(e, s_st, -2.5 - RAMP_L / 2.0)
        yaw_out = (0.0 if e["out"] > 0 else 180.0) if e["axis"] == "y" else (90.0 if e["out"] > 0 else 270.0)
        pitch = math.degrees(math.atan2(rise, RAMP_L))
        B.add("pier_ramp", CUBE, M["slat"], xform(cx, cy, z + rise / 2.0 - DECK_T / 2.0, yaw_out,
                                                    math.hypot(RAMP_L, rise) / 100.0, PIER_W / 100.0, DECK_T / 100.0,
                                                    pitch=pitch))
        level = _rect(edge_pt(e, s_st - PIER_W / 2.0, ramp_far), edge_pt(e, s_st + PIER_W / 2.0, d_head))
        B.box("pier_deck", M["slat"], *level, PIER_Z - DECK_T, PIER_Z)
        B.box("pier_deck", M["slat"], *head, PIER_Z - DECK_T, PIER_Z)
        for a0, a1, b0, b1 in (level, head):
            B.box("pier_frame", M["darkmetal"], a0 + 3.0, a1 - 3.0, b0 + 3.0, b1 - 3.0, PIER_Z - DECK_T - 22.0,
                  PIER_Z - DECK_T)
        piles = []
        n = max(1, int(math.ceil((-d_head + ramp_far) / 250.0)))
        for i in range(n + 1):
            d = ramp_far + (d_head - ramp_far) * i / n
            for sa in (-1.0, 1.0):
                piles.append(edge_pt(e, s_st + sa * (PIER_W / 2.0 - 16.0), d))
        n = max(1, int(math.ceil((head_l - 32.0) / 250.0)))
        for i in range(n + 1):
            s_ = h0 + 16.0 + (head_l - 32.0) * i / n
            for d in (d_head - 16.0, d_out + 16.0):
                piles.append(edge_pt(e, s_, d))
        for px, py in piles:
            B.cyl("pier_pile", M["darkmetal"], px, py, pz0, PIER_Z - DECK_T - 22.0, 14.0)
        stat("pier_piles", len(piles))
        # handrails: both sides of the stem's level part, the head's inner side either side of the stem, its two ends
        for sa in (-1.0, 1.0):
            pier_rails(B, M, e, s_st + sa * (PIER_W / 2.0 - 6.0), s_st + sa * (PIER_W / 2.0 - 6.0), ramp_far - 6.0,
                       d_head - 6.0, PIER_Z)
        pier_rails(B, M, e, h0 + 6.0, s_st - PIER_W / 2.0 - 6.0, d_head - 6.0, d_head - 6.0, PIER_Z)
        pier_rails(B, M, e, s_st + PIER_W / 2.0 + 6.0, h1 - 6.0, d_head - 6.0, d_head - 6.0, PIER_Z)
        for s_ in (h0 + 6.0, h1 - 6.0):
            pier_rails(B, M, e, s_, s_, d_head - 6.0, d_out + 40.0, PIER_Z)
        stat("piers")
        gates.append((s_st - PIER_W / 2.0 - 10.0, s_st + PIER_W / 2.0 + 10.0))
        keep_off.append((s_st - PIER_W / 2.0 - 60.0, s_st + PIER_W / 2.0 + 60.0))
        log("  pier at %.0f: stem %.0f cm out (rock apron %.0f cm), head %.0f..%.0f; out_seawall's railing crosses "
            "the landing at %.0f..%.0f: the PC opens a gate there" % (s_st, -d_head, apron, h0, h1,
                                                                      s_st - PIER_W / 2.0, s_st + PIER_W / 2.0))
        # boarding steps on the head's outer side abreast of the cockpit, the power pedestal beside them
        s_gate = min(max(sc - bow * 0.30 * length, h0 + 60.0), h1 - 60.0)
        for i0, i1, h in ((95.0, 125.0, 20.0), (65.0, 95.0, 40.0), (8.0, 65.0, 60.0)):
            sx0, sy0 = edge_pt(e, s_gate - 40.0, d_out + i0)
            sx1, sy1 = edge_pt(e, s_gate + 40.0, d_out + i1)
            B.box("berth_step", M["gel_grey"], sx0, sx1, sy0, sy1, PIER_Z + h - 4.0, PIER_Z + h)
        for sa in (-41.0, 41.0):                                        # the steps' side frames
            fx0, fy0 = edge_pt(e, s_gate + sa - 1.5, d_out + 8.0)
            fx1, fy1 = edge_pt(e, s_gate + sa + 1.5, d_out + 124.0)
            B.box("berth_step_frame", M["stainless"], fx0, fx1, fy0, fy1, PIER_Z, PIER_Z + 56.0)
        ps = s_gate + (-bow) * 115.0
        if not h0 + 25.0 <= ps <= h1 - 25.0:
            ps = s_gate + bow * 115.0
        px, py = edge_pt(e, ps, d_out + PED_IN)
        B.box("berth_pedestal", M["gel_white"], px - 14.0, px + 14.0, py - 14.0, py + 14.0, PIER_Z, PIER_Z + 92.0)
        B.box("berth_pedestal_cap", M["darkmetal"], px - 15.5, px + 15.5, py - 15.5, py + 15.5, PIER_Z + 92.0,
              PIER_Z + 98.0)
        B.box("berth_pedestal_glow", M["pedglow"], px - 14.6, px + 14.6, py - 14.6, py + 14.6, PIER_Z + 82.0,
              PIER_Z + 85.0, shadow=False)
        sox, soy = edge_pt(e, ps, d_out + PED_IN - 14.6)        # the socket faces the boat
        B.box("berth_socket", M["darkmetal"], sox - 5.0, sox + 5.0, soy - 5.0, soy + 5.0, PIER_Z + 52.0, PIER_Z + 64.0)
        stat("pedestals")
        # mooring cleats at the head's two outer corners, bow and stern lines from the yacht's quay-side cleats
        for t_cleat, s_c in ((0.88, h1 - 30.0 if bow > 0 else h0 + 30.0), (0.06, h0 + 30.0 if bow > 0 else h1 - 30.0)):
            ox, oy = edge_pt(e, s_c, d_out + 14.0)
            B.box("pier_cleat_base", M["black"], ox - 7.0, ox + 7.0, oy - 7.0, oy + 7.0, PIER_Z, PIER_Z + 6.0)
            B.seg3("pier_cleat_horn", M["black"], (*edge_pt(e, s_c - 14.0, d_out + 14.0), PIER_Z + 9.0),
                   (*edge_pt(e, s_c + 14.0, d_out + 14.0), PIER_Z + 9.0), 4.5, ext=1.5)
            stat("cleats")
            lx = -length / 2 + t_cleat * length
            ly = q * 0.80 * half_beam(t_cleat)
            cxw, cyw = to_world(bx, by, yaw, lx, ly)
            czw = deck_z(t_cleat) + 4.6                 # on the deck: its foot sits in the cockpit sole or the deck
            B.box("yacht_cleat", M["stainless"], cxw - 4.0, cxw + 4.0, cyw - 4.0, cyw + 4.0, czw - 5.0, czw)
            pa, pb = (cxw, cyw, czw), (ox, oy, PIER_Z + 9.0)
            mid = ((pa[0] + pb[0]) / 2.0, (pa[1] + pb[1]) / 2.0,
                   max(WATER_Z + 25.0, (pa[2] + pb[2]) / 2.0 - 0.06 * math.dist(pa, pb)))
            B.seg3("mooring_line", M["rope"], pa, mid, 2.4, ext=0.6)
            B.seg3("mooring_line", M["rope"], mid, pb, 2.4, ext=0.6)
        # three fenders hanging between the hull and the head's outer face, each on a line from the deck rail
        for t in (0.25, 0.48, 0.70):
            lx = -length / 2 + t * length
            fx, fy = to_world(bx, by, yaw, lx, q * (half_beam(t) + BERTH_OFF * 0.5))
            B.cyl("fender", M["fender"], fx, fy, WATER_Z + 22.0, WATER_Z + 92.0, 11.0)
            B.cyl("fender_cap", M["gel_navy"], fx, fy, WATER_Z + 92.0, WATER_Z + 96.0, 7.0)
            rx, ry = to_world(bx, by, yaw, lx, q * 0.90 * half_beam(t))
            B.seg3("fender_line", M["rope"], (fx, fy, WATER_Z + 96.0), (rx, ry, deck_z(t) + 0.5 * min(
                100.0, max(45.0, 0.05 * length))), 1.2)
        log("  berth %d: %.0f m %s yacht at %.0f,%.0f, bow %s" % (k, length / 100.0, colour, bx, by,
                                                                 "ahead" if bow > 0 else "astern"))
    return gates, keep_off


def z_keel_of(hh):
    return WATER_Z - hh * Z_WL / 100.0


def _rect(p, q):
    return min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1])


# ------------------------------------------------------------------ cafe seating at job 46's lit shops
def cafe(B, clear, W, shop, rng, idx):
    """A navy awning over the shop glass, two bistro tables with chairs, candles and parasols on the forecourt, and one
    warm shadowless light under the awning."""
    M = W["M"]
    label, words, tx, ty, tz, yaw = shop
    nx, ny = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    gx, gy = tx - 30.6 * nx, ty - 30.6 * ny                    # the shop glass line under the name
    f0 = Frame(B, gx, gy, 0.0, yaw)                            # lx out from the glass, ly along it
    probe = f0.pt(250.0, 0.0)
    g = surface(probe[0], probe[1], W["lot_z"], 30.0, 30.0)
    if g is None:
        log("  cafe at %s skipped: no forecourt traced" % words)
        return False
    gz = g - 2.0                                               # job 46's forecourt pavers are 2 cm on the lot
    # awning: as wide as fits between the shop's piers, out 8..165 cm, falling from 340 to 300 over the forecourt
    half = None
    for h in (250.0, 215.0, 180.0, 145.0, 110.0):          # down to one bay where a forecourt palm stands close
        r = _rect(f0.pt(8.0, -h), f0.pt(172.0, h))
        if clear.is_clear(r[0], r[1], r[2], r[3], gz + 290.0, gz + 350.0, margin=1.0, what="awning %s" % words):
            half = h
            break
    f = Frame(B, gx, gy, gz, yaw)
    if half is not None:
        run = 158.0
        drop = 40.0
        ang = math.degrees(math.atan2(drop, run))
        f.box("awning", M["umb_navy"], 8.0 + run / 2.0, 0.0, 320.0, math.hypot(run, drop), 2.0 * half, 2.5, pitch=-ang)
        f.box("awning_valance", M["canvas"], 8.0 + run + 1.0, 0.0, 288.0, 1.5, 2.0 * half, 26.0)
        f.box("awning_bar", M["darkmetal"], 8.0 + run - 1.0, 0.0, 298.0, 4.0, 2.0 * half + 2.0, 4.0)
        for sgn in (-1.0, 1.0):
            a = (8.0, sgn * (half - 25.0), 250.0)
            b = (8.0 + run - 4.0, sgn * (half - 25.0), 297.0)
            wa, wb = f.pt(a[0], a[1]), f.pt(b[0], b[1])
            B.seg3("awning_arm", M["darkmetal"], (wa[0], wa[1], gz + a[2]), (wb[0], wb[1], gz + b[2]), 3.5)
            B.add("awning_bracket", CUBE, M["darkmetal"], xform(wa[0], wa[1], gz + 250.0, yaw, 0.08, 0.10, 0.14))
        r = _rect(f0.pt(8.0, -half), f0.pt(172.0, half))           # the canopy and valance (the tables pass under)
        clear.claim(r[0], r[1], r[2], r[3], gz + 274.0, gz + 350.0)
        r = _rect(f0.pt(0.0, -half), f0.pt(40.0, half))            # the brackets and arm roots on the glass
        clear.claim(r[0], r[1], r[2], r[3], gz + 245.0, gz + 274.0)
        lxw, lyw = f0.pt(110.0, 0.0)
        point_light("cafelight_%d" % idx, lxw, lyw, gz + 282.0, 220.0, 900.0)
        stat("awnings")
    # two tables 3 m apart along the glass, 2.35 m out, each with its chairs facing it and a parasol. Where job 46's
    # palm planter stands in front of the shop, a table moves along the glass, or sits just past the planter under
    # the palm's fronds with no parasol (the palm shades it): the palm's bounding box fills its whole 5 m crown down
    # to the soil, so that one check leaves the palm out and keeps its planter and shrubs.
    placed = 0
    used = []
    for side in (-1.0, 1.0):
        spot = None
        for ly, shaded in ((side * 150.0, False), (side * 260.0, False), (side * 360.0, False),
                           (side * 190.0, True)):
            if any(abs(ly - u) < 170.0 for u in used):          # a table and its chairs need 1.7 m
                continue
            cx, cy = f0.pt(235.0, ly)
            hx, top = (95.0, gz + 100.0) if shaded else (112.0, gz + 258.0)
            skip = None
            if shaded:
                skip = ("bxnt_plant_palm",) + (RIPRAP if on_slab(W, cx - hx, cx + hx, cy - hx, cy + hx, 10.0) else ())
            if clear_ok(clear, W, cx - hx, cx + hx, cy - hx, cy + hx, gz + 3.0, top, margin=10.0,
                        what="cafe table at %s" % words, skip=skip):
                spot = (ly, shaded, hx, top)
                break
        if spot is None:
            continue
        ly, shaded, hx, top = spot
        used.append(ly)
        cx, cy = f0.pt(235.0, ly)
        # a shaded table draws its chairs from its own seed, so the cafes and cars after it come out as before
        trng = random.Random(SEED * 1000 + idx * 2 + int(side > 0)) if shaded else rng
        B.cyl("cafe_table_base", M["darkmetal"], cx, cy, gz + 2.0, gz + 4.0, 23.0)
        B.cyl("cafe_table_stem", M["darkmetal"], cx, cy, gz + 4.0, gz + 72.0, 3.0)
        B.cyl("cafe_table_top", M["tabletop"], cx, cy, gz + 72.0, gz + 75.0, 37.0)
        kx, ky = to_world(cx, cy, yaw, 0.0, 16.0)                # the candle beside the parasol pole
        B.cyl("cafe_candle_cup", M["shelter_glass"], kx, ky, gz + 75.0, gz + 81.0, 3.2, shadow=False)
        B.sphere("cafe_candle", M["candle"], kx, ky, gz + 78.5, 1.8, shadow=False)
        a0 = trng.uniform(0.0, 90.0)
        for j in range(trng.choice((2, 3, 3, 4))):
            a = a0 + j * 90.0 + trng.uniform(-10.0, 10.0)
            px = cx + 60.0 * math.cos(math.radians(a))
            py = cy + 60.0 * math.sin(math.radians(a))
            cf = Frame(B, px, py, gz + 2.0, a + 180.0)          # chair front (+x) faces the table
            cf.box("cafe_chair_seat", M["slat"], 0.0, 0.0, 45.0, 40.0, 40.0, 3.0)
            cf.box("cafe_chair_back", M["slat"], -19.5, 0.0, 66.0, 2.5, 40.0, 30.0, pitch=8.0)
            for sx in (-17.0, 17.0):
                for sy in (-17.0, 17.0):
                    cf.box("cafe_chair_leg", M["black"], sx, sy, 21.75, 2.4, 2.4, 43.5)
            for sy in (-18.5, 18.5):
                cf.box("cafe_chair_back_post", M["black"], -19.0, sy, 66.0, 2.4, 2.4, 40.0, pitch=8.0)
            stat("cafe_chairs")
        if shaded:
            claim_box(clear, cx, cy, hx, hx, gz, top)
            stat("cafe_tables")
            placed += 1
            continue
        # parasol: a pole and twelve pitched panels round it, a finial on top
        B.cyl("parasol_base", M["darkmetal"], cx + 0.0, cy, gz + 75.0, gz + 77.0, 6.0)
        B.cyl("parasol_pole", M["darkmetal"], cx, cy, gz + 77.0, gz + 252.0, 2.2)
        um = M["canvas"] if (idx + int(side > 0)) % 2 else M["umb_sage"]
        for p in range(12):
            ay = p * 30.0
            px, py = to_world(cx, cy, ay, 54.0, 0.0)
            B.add("parasol_panel", CUBE, um, xform(px, py, gz + 246.0 - 54.0 * math.sin(math.radians(16.0)), ay,
                                                     1.12, 0.58, 0.02, pitch=-16.0), True)
        B.sphere("parasol_finial", M["darkmetal"], cx, cy, gz + 254.0, 3.5)
        claim_box(clear, cx, cy, 112.0, 112.0, gz, gz + 258.0)
        stat("cafe_tables")
        placed += 1
    if half is not None or placed:
        stat("cafes")
    log("  cafe at %s (%s): %s awning, %d tables" % (words, label, "an" if half else "no", placed))
    return half is not None or placed > 0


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
        kinds = [kw for kw in kinds if kw[0] != "bigsuv"]          # the widest stays parked: lanes are 2.9 m
    kind = wchoice(rng, kinds)
    paint = wchoice(rng, PAINT_LUX if lux else PAINT_STD)
    badge = rng.choice(BADGES[kind] if kind in BADGES else BADGES["std"])
    return {"x": x, "y": y, "yaw": yaw, "kind": kind, "paint": paint, "badge": badge, "lux": lux}


def stretches(lo, hi, cuts, pad):
    """The parts of lo..hi between the cut intervals, each shrunk by pad at a cut (not at lo or hi, the pad edge)."""
    out = []
    a = lo
    for c0, c1 in sorted(cuts):
        if c1 <= lo or c0 >= hi:
            continue
        if c0 > a:
            out.append((a, c0))
        a = max(a, c1)
    if a < hi:
        out.append((a, hi))
    res = []
    for s0, s1 in out:
        t0 = s0 + pad if any(abs(s0 - c[1]) < 1.0 for c in cuts) else s0
        t1 = s1 - pad if any(abs(s1 - c[0]) < 1.0 for c in cuts) else s1
        # a stretch that ends at the pad edge is a stub with a crossing on it: no cars there
        if s0 == lo or s1 == hi:
            continue
        if t1 - t0 >= 700.0:
            res.append((t0, t1))
    return res


def place_car(B, clear, W, car, what):
    k = KINDS[car["kind"]]
    g = surface(car["x"], car["y"], W["road_z"], 20.0, 20.0)
    if g is None:
        return False
    car["z"] = g
    c, s = abs(math.cos(math.radians(car["yaw"]))), abs(math.sin(math.radians(car["yaw"])))
    hl, hw = k["len"] / 2.0 + 5.0, k["bw"] + 3.0
    hx, hy = c * hl + s * hw, s * hl + c * hw
    if not is_clear_box(clear, W, car["x"], car["y"], hx, hy, g + 4.0, g + 200.0, what, margin=10.0):
        return False
    build_car(B, W["M"], W["G"], car)
    claim_box(clear, car["x"], car["y"], hx, hy, g, g + 200.0)
    return True


def cars(B, clear, W, stop_zones, rng):
    """Parked cars along both kerbs and moving cars in both lanes, on every avenue and cross street between two
    junctions; driving on the right: northbound on the west half, southbound on the east half, eastbound on the north
    half, westbound on the south half."""
    J = junctions(W)
    n_park = n_move = 0
    lanes = []     # (axis, centre line, kerb line, kerb side of the centre, yaw, along stretches, run name of the kerb)
    for i, (x0, x1, y0, y1) in enumerate(W["aves"]):
        cuts = [(j[2], j[3]) for j in J if j[0] >= x0 - 1 and j[1] <= x1 + 1]
        cx = (x0 + x1) / 2.0
        lanes.append(("y", cx, x0 + WALK, -1.0, 90.0, cuts, (y0, y1), "ave%d_W" % i))
        lanes.append(("y", cx, x1 - WALK, 1.0, 270.0, cuts, (y0, y1), "ave%d_E" % i))
    for i, (x0, x1, y0, y1) in enumerate(W["crosses"]):
        cuts = [(j[0], j[1]) for j in J if j[2] >= y0 - 1 and j[3] <= y1 + 1]
        cy = (y0 + y1) / 2.0
        lanes.append(("x", cy, y1 - WALK, 1.0, 0.0, cuts, (x0, x1), "crs%d_N" % i))
        lanes.append(("x", cy, y0 + WALK, -1.0, 180.0, cuts, (x0, x1), "crs%d_S" % i))
    for axis, centre, kerb, side, yaw, cuts, (lo, hi), rname in lanes:
        def at(s, off):
            return (off, s) if axis == "y" else (s, off)
        # parked row
        for f0, f1 in stretches(lo, hi, cuts, JUNCTION_PARK_PAD):
            n = int((f1 - f0) / SLOT)
            first = f0 + (f1 - f0 - n * SLOT) / 2.0 + SLOT / 2.0
            for i in range(n):
                s = first + i * SLOT
                if rng.random() > FILL:
                    continue
                if any(z[0] == rname and z[1] < s < z[2] for z in stop_zones):
                    continue
                x, y = at(s, kerb - side * PARK_IN)
                car = pick_car(rng, x, y, yaw, False)
                if place_car(B, clear, W, car, "parked car %s %.0f" % (rname, s)):
                    n_park += 1
        # moving lane
        for f0, f1 in stretches(lo, hi, cuts, JUNCTION_CAR_PAD):
            s = f0 + rng.uniform(300.0, 1400.0)
            while s < f1 - 300.0:
                if rng.random() < 0.72:
                    x, y = at(s, centre + side * (LANE_OFF + rng.uniform(-12.0, 12.0)))   # not on a rail
                    car = pick_car(rng, x, y, yaw + rng.uniform(-0.8, 0.8), True)
                    if place_car(B, clear, W, car, "moving car %s %.0f" % (rname, s)):
                        n_move += 1
                s += rng.uniform(1500.0, 3200.0)
    stat("cars_parked", n_park)
    stat("cars_moving", n_move)
    log("cars: %d parked, %d moving" % (n_park, n_move))


# ------------------------------------------------------------------ run
def run():
    gone = [a for a in EAS.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        EAS.destroy_actor(a)
    log("destroyed %d old %s* actors (only my own)" % (len(gone), P))
    W = read_json()
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    _IGNORE[:] = hidden_actors()
    log("traces skip %d actors (own and hidden)" % len(_IGNORE))
    W["M"], W["G"] = load_materials()
    rng = random.Random(SEED)
    B = Batch()

    lamps = ism_instances("bxns_lamp_pole")
    if lamps:
        log("job 45 lamps read from the level: %d" % len(lamps))
    else:
        lamps = computed_lamps(W)
        log("job 45 lamps not found in the level (bxns_lamp_pole): using its rule, %d spots" % len(lamps))
    rs = runs(W, lamps)

    # 1. the harbour walk: berths on the east edge first (they set the railing gates), then railings and festoons
    edges = water_edges(W)
    W["wall_posts"] = ism_instances("wallx_rail_posts")
    log("out_seawall's railing posts read from the level: %d" % len(W["wall_posts"]))
    kidx, yacht_n, rail_posts = [0], [0], []
    for e in edges:
        gates, keep = ([], [])
        if e["name"] == "east":
            gates, keep = berths(B, clear, W, e, rng, yacht_n)
        railing(B, clear, W, e, gates, rail_posts)
        festoon(B, clear, W, e, keep + gates, kidx)
    if not edges:
        log("no harbour walk edge found (no open water traced beyond a sidewalk at the pad edge)")
    # 2. sidewalk furniture and bus stops
    stop_zones = furnish(B, clear, W, rs)
    # 3. cafe seating at job 46's food and drink shops
    shops = read_shops()
    cafes = [s for s in shops if CAFE_WORDS.search(s[1].upper())]
    if not shops:
        log("job 46's shop names (bxnt_*_shop*) not found in the level: no cafe seating")
    else:
        log("job 46 shops: %d, of them food and drink: %s" % (len(shops), ", ".join(s[1] for s in cafes) or "none"))
    for i, s in enumerate(cafes):
        cafe(B, clear, W, s, rng, i)
    # 4. cars
    cars(B, clear, W, stop_zones, rng)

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
