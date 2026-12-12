"""neon_catwalk: job 70 of the office swarm. The Neon District's elevated glass catwalk, a loop over the east pad.

SWARM.md job 70, word for word:
    "**Picture to match:** blacksite-comms `references/city/neon-district.png`. Falling short of it gets the hand-in
    sent back. An elevated glass skywalk that loops over the district at about 15 m: an enclosed glass tube with a
    white structure, teal light strips along both edges, landing on the podium terraces job 43 logged and passing
    beside the globe. Slim curved columns down to the streets where it has to; never on a crossing, junction or the
    canal's water. People on it, benches at the bends."
SWARM.md job 43, the part this job lands on:
    "Leave a podium terrace on each tower at catwalk height (`district_plan.NEON_SLAB_Z` + 1500) for job 70 to land on,
    and log where ... Keep 3 m inside each block line."
SWARM.md job 69, the globe it passes: "On the pad block nearest `district_plan.DISTRICTS["neon"]["centre"]` (log
    which): a glass globe about `NEON_GLOBE_D` (50 m) across, on a lit plinth in a round palm plaza beside the canal."
Bridget's brief and seam check (Dec 12): route the loop over job 42's streets, not through tower plots; columns on
    sidewalks and medians; everything through city_clear.Clearance with our own prefix; land on job 43's six terraces
    (all at z -2240: NW (28200, 2340) facing S, NW (30460, 5750) E, SE (33140, -5756) W, SE (36100, -2340) N,
    SW (29850, -2340) N, SW (30460, -6950) E); keep more than 25.3 m plus a margin from the globe (36100, 5300) at deck
    height; no columns on the globe block, its footbridge or the road bridge; no diagonal crossing over the water.

The route (cm; +x toward the open bay, +y north; job 42's plan in bayx_east_blocks.json, read at run time). The loop
follows the district's two spines, Lumen Avenue and the canal, as the outline of a plus sign round their crossing:
    Lumen Avenue, twin legs over its two sidewalks     x 31050 and x 32550, from the canal promenades south to
                                                        y -8000 and north to y 6800, each pair joined over the
                                                        carriageway by a 7.5 m-radius U-turn
    the canal, legs over both promenades               y -1500 and y 1500, west to x 24700 and east to x 39500,
                                                        each pair joined over the water by a 15 m-radius U-turn
                                                        (the loop's only two canal crossings, straight across)
    four 7.5 m-radius inside bends where the avenue legs meet the promenade legs (they keep outside the 3 m tower
    setback at each block corner). About 540 m round, floor at district_plan.NEON_SLAB_Z + 1500.5 (0.5 cm over job 43's
    terrace tops, so the two never share a height), about 14.8 m over the sidewalks. Every terrace is a short stub
    off the leg beside it (5.5 m from the avenue legs, 8 m from the promenade legs), and the north-east avenue leg and
    the north promenade leg pass the globe at about 33 m or more from its centre (7.6 m outside its widest ribs).

What it builds (label prefix ncwx_, folder Bay/East/Catwalk, new materials only in /Game/Bay/East/Catwalk):
1. The tube: a white box girder with a narrower soffit, a pale terrazzo floor, white upstands, full-height clear glass
   walls, a three-facet glass vault with a white spine, white portal ribs every 2-3 m (closer on the bends), a brushed
   steel handrail with a warm LED line under it, a warm downlight line under the spine, and a teal light strip along
   both edges top and bottom (on the girder faces and the eave beams). Curves are short chords; arc pieces alternate
   by 0.5 cm so no two overlapping faces share a height.
2. Slim curved columns: a tapered white shaft that bows gently sideways, forking near the top into two curved arms
   under the deck edges, on a round white plinth with a shadowless uplight. Only on sidewalks, waterfront walks and
   canal promenades (job 42's paving, so never on a block or a bridge), never on a junction, a crossing (with its
   dropped kerbs), the canal's water band, the promenade within 6 m of the water at a bridge (job 42's footbridges and
   the road bridge) or within 2.5 m of a lamp; each footing is traced and must sit on the paving. Every stretch where
   no column may stand (the two canal U-turns, the south U-turn over the Lumen/South Quay junction) is a clear span
   between the nearest spots either side, about 29-31 m; elsewhere columns stand about 28 m apart.
3. Landing stubs (each in its own folder Bay/East/Catwalk/Stubs/<name>, its parts labelled ncwx_stub_<name>_*), one
   per job 43 landing, centred on its 6 m terrace gap. The landings come from job 43's log (bayx_east_towers.txt, its
   "catwalk landings for job 70" line) when it is next to this script, else from the six above. A stub whose terrace
   is there (a bxet_ surface at terrace height at the landing) gets an open end: its structure stops 2 cm short of
   job 43's terrace fascia (23 cm proud of the terrace line) and its floor runs on over the fascia, 30 cm onto the
   terrace. Otherwise it stops at the same place behind a glass end screen (ncwx_stub_<name>_screen*, delete it once
   lined up). One more
   stub points at the globe's entrance from the north promenade leg and stops at the globe block's setback, 30 m from
   the globe's centre (never nearer than 28.3 m): the PC's tie-in spot. Every stub's end point is logged.
4. Benches on every bend (white, backless, on the outer side, facing the inside of the curve), people walking and
   sitting (built from primitives; NCWX_PEOPLE=0 leaves them out), and a few shadowless lights.

Clearance: one city_clear.Clearance(own_prefix="ncwx_", allow_water=True) (the pad stands in the bay). Every tube
piece, stub and column is checked before it is placed; a blocked tube piece is left out behind end screens and logged,
a blocked stub is left out (and its wall stays closed), a blocked column spot moves along the loop.

Re-run: destroys only its own ncwx_* actors first, then builds again (same result every time).
No save step: whoever reviews the result saves it.
Run in the live editor (the PC session only, as RULES.md says), after jobs 42, 71, 43 and 69:
    py "Scripts/neon_catwalk.py"
Log: neon_catwalk.txt next to this script.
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
import district_plan as DP  # noqa: E402

# ------------------------------------------------------------------ names and paths
P = "ncwx_"
FOLDER = "Bay/East/Catwalk"
ASSETS = "/Game/Bay/East/Catwalk"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")
TOWERS_LOG = os.path.join(HERE, "bayx_east_towers.txt")   # job 43's log
SEED = 7070
PEOPLE = os.environ.get("NCWX_PEOPLE", "1") != "0"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
SL = "/Game/City/StreetLife/"
EXISTING = {
    "glass": "/Game/City/Furniture/M_Furn_Glass",          # clear shelter glass (city_furniture.py)
    "concrete": "/Game/Bay/MI_Bay_ConcreteWhite",         # plinths
    "steel": SL + "M_Lifex_BrushedSteel",                 # handrails
    "darkmetal": "/Game/City/Furniture/M_Furn_DarkMetal",  # bench pedestals, uplight housings
    "lens": SL + "M_Lifex_UplightLens",
}

# ------------------------------------------------------------------ the loop
TERRACE_Z = DP.NEON_SLAB_Z + 1500.0     # job 43's podium terraces (-2240)
F = TERRACE_Z + 0.5                     # our floor top: 0.5 cm over the terraces
LUMEN_W, LUMEN_E = 31050.0, 32550.0     # the avenue legs, over Lumen Avenue's two sidewalks
CANAL_S, CANAL_N = -1500.0, 1500.0      # the promenade legs, mid-promenade either side of the water
# the loop's corners in order, counter-clockwise (the loop's inside on the left): x, y, bend radius
ROUTE = [(LUMEN_E, -8000.0, 750.0), (LUMEN_E, CANAL_S, 750.0), (39500.0, CANAL_S, 1500.0),
         (39500.0, CANAL_N, 1500.0), (LUMEN_E, CANAL_N, 750.0), (LUMEN_E, 6800.0, 750.0),
         (LUMEN_W, 6800.0, 750.0), (LUMEN_W, CANAL_N, 750.0), (24700.0, CANAL_N, 1500.0),
         (24700.0, CANAL_S, 1500.0), (LUMEN_W, CANAL_S, 750.0), (LUMEN_W, -8000.0, 750.0)]
SEG_MAX = 300.0                         # straight pieces at most this long
ARC_N = 15                              # pieces per quarter bend (6 degrees; odd, so both end pieces are odd)

# cross-section: v across (+ to the left of travel, the loop's inside), z up from the floor top F
GIRDER_V, GIRDER_Z = 260.0, (-110.0, -15.0)
SOFFIT_V, SOFFIT_Z = 200.0, (-130.0, -110.0)
STRIP_Z = (-62.0, -55.0)                # teal strip on each girder face
FLOOR_V, FLOOR_Z = 228.0, (-16.0, 0.0)
UP_V, UP_Z = (228.0, 252.0), (-15.0, 15.0)
GLASS_V, GLASS_T, GLASS_Z = 240.2, 2.4, (14.0, 262.0)
EAVE_V, EAVE_Z = (234.0, 252.0), (255.0, 272.0)
EAVE_STRIP_Z = (259.0, 266.0)           # teal strip on each eave beam's outer face
ROOF_LO, ROOF_HI = (246.0, 272.0), (120.0, 340.0)   # each roof facet runs from LO to HI (v, z)
TOP_Z = (339.4, 341.8)
SPINE_Z, SPINE_LED_Z = (326.0, 339.0), (323.5, 326.0)
RAIL_V, RAIL_Z, RAIL_LED_Z = 215.0, (98.0, 102.0), (96.5, 98.0)
POST_V = (236.0, 250.0)
RIB_EVERY = 200.0
OPEN_HW = 240.0                         # half width of a stub between its wall glass (its corner posts' centres)
CUT_WALL = OPEN_HW + 6.0                # the loop's walls stop inside the stub's corner posts
CUT_STRIP = GIRDER_V + 3.0              # the loop's girder strip stops where the stub's girder strips run on
CUT_EAVE = EAVE_V[1] + 3.0              # and its eave strip where the stub's eave strips run on
POST_W = 26.0                           # corner posts (wider than the 24 cm upstands, so no faces line up)
TUBE_HALF = 263.0                       # widest part (girder face strips)
TUBE_TOP = 342.0
BOTTOM = SOFFIT_Z[0]

# landing stubs
SETBACK = 300.0                         # job 43: towers keep 3 m inside each block line
TERRACE_TOL = 40.0
FASCIA_OUT = 23.0                       # job 43's terrace deck edge (pod_deckedge 20 cm, its teal line to 23) stands out
JOINT = 2.0                             # the stub's structure stops this short of that fascia
# job 43's landings as merged (#226): block, tower, gap side, x, y, z. Used only when its log is not here.
LANDINGS_MERGED = [("NW", "landing 1", "S", 28200.0, 2340.0, -2240.0),
                   ("NW", "landing 2", "E", 30460.0, 5750.0, -2240.0),
                   ("SE", "landing 1", "W", 33140.0, -5756.0, -2240.0),
                   ("SE", "landing 2", "N", 36100.0, -2340.0, -2240.0),
                   ("SW", "landing 1", "N", 29850.0, -2340.0, -2240.0),
                   ("SW", "landing 2", "E", 30460.0, -6950.0, -2240.0)]
GLOBE_PLAN = (36100.0, 5300.0)          # job 69's globe centre, when it is not in the level
GLOBE_R = 2530.0                        # its widest radius with the ribs
GLOBE_KEEP = GLOBE_R + 300.0            # nothing of ours nearer its centre than this

# columns
COL_TARGET, COL_HARD, COL_MIN = 2800.0, 4500.0, 1200.0
RUN_ANCHOR = 1500.0                     # a no-column stretch this long is spanned clear
PLINTH_R, PLINTH_H = 62.0, 30.0
FOOT_HALF = 70.0                        # the plinth's square, for the footing tests
LAMP_KEEP = 250.0
JUNCTION_PAD, CROSS_EXT, CROSS_PAD, WATER_PAD = 50.0, 200.0, 100.0, 150.0
BRIDGE_LAND = 600.0                     # no column on the promenade within this of the water at a bridge
SHAFT_R = (34.0, 25.0)
BOW = 60.0
FORK_DROP = 280.0
ARM_V = 165.0
ARM_R = (21.0, 16.0)
WALK_TOL = 25.0

# people
SKIN = [(0.80, 0.62, 0.52), (0.66, 0.47, 0.36), (0.47, 0.32, 0.23), (0.30, 0.20, 0.14), (0.88, 0.72, 0.62)]
TOPS = [(0.025, 0.025, 0.028), (0.09, 0.09, 0.10), (0.82, 0.82, 0.80), (0.70, 0.70, 0.67), (0.03, 0.05, 0.12),
        (0.02, 0.22, 0.24), (0.28, 0.03, 0.07)]
BOTTOMS = [(0.025, 0.025, 0.028), (0.05, 0.08, 0.15), (0.10, 0.10, 0.11), (0.42, 0.42, 0.43), (0.78, 0.78, 0.76)]
HAIR = [(0.02, 0.02, 0.02), (0.05, 0.04, 0.035), (0.45, 0.45, 0.46), (0.62, 0.53, 0.36)]
SEAT_Z = 45.0

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MEL = unreal.MaterialEditingLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
L = []
STATS = {}
LIGHTS = [0]


def log(msg):
    L.append(str(msg))
    print("NCWX", msg)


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


def folder_of(key):
    if key.startswith("stub_"):
        return FOLDER + "/Stubs/" + key.split("_")[1]
    for pre, sub in (("col_", "Columns"), ("bench_", "Benches"), ("people_", "People")):
        if key.startswith(pre):
            return FOLDER + "/" + sub
    return FOLDER + "/Tube"


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True, folder=FOLDER):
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
    a.set_folder_path(folder)
    return a


class Batch:
    """Instances queued by (part key, mesh); each becomes one ISM actor labelled ncwx_<key>."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        ent = self.q.setdefault((key, mesh), (mat, [], shadow))
        if ent[0] is not mat:
            raise RuntimeError("part %s on %s queued with two materials" % (key, mesh))
        ent[1].append(t)

    def flush(self):
        n = 0
        for (key, mesh), (mat, ts, shadow) in sorted(self.q.items(), key=lambda kv: kv[0][0]):
            ism_actor(key, mesh, mat, ts, shadow, folder_of(key))
            n += len(ts)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        self.q = {}
        return n


def bar(B, key, mat, ox, oy, yaw, u0, u1, vc, zc, w, h, roll=0.0, dz=0.0, shadow=True):
    """A box on a run that starts at (ox, oy) heading yaw: from u0 to u1 along it, centred vc across (+ left) and zc
    over the floor top F, w across and h tall; roll tilts it about the run (positive turns its top to the left)."""
    if u1 - u0 < 0.05 or w < 0.05 or h < 0.05:
        return
    x, y = to_world(ox, oy, yaw, (u0 + u1) / 2.0, vc)
    B.add(key, CUBE, mat, xform(x, y, F + zc + dz, yaw, (u1 - u0) / 100.0, w / 100.0, h / 100.0, roll=roll), shadow)


def rod(B, key, mat, p0, p1, r, shadow=True):
    """A round bar of radius r from p0 to p1 (world x, y, z)."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    h = math.hypot(dx, dy)
    ln = math.sqrt(h * h + dz * dz)
    if ln < 0.05 or r < 0.05:
        return
    yaw = math.degrees(math.atan2(dy, dx)) - 90.0 if h > 1e-6 else 0.0
    roll = math.degrees(math.atan2(h, dz)) if h > 1e-6 else 0.0
    B.add(key, CYL, mat, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2, yaw, r / 50.0, r / 50.0,
                               ln / 100.0, roll=roll), shadow)


def blob(B, key, mat, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
    B.add(key, SPHERE, mat, xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0), shadow)


def facet_roll(side, lo, hi):
    """Roll that lays a box's width along the facet from lo to hi (v, z) on the given side."""
    dv, dz = side * (hi[0] - lo[0]), hi[1] - lo[1]
    return -math.degrees(math.atan2(dz, dv))


def spot_up(label, x, y, z, cd, radius, cone=14.0, color=(190, 255, 245)):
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


def point_light(label, x, y, z, cd, radius, color=(255, 214, 170)):
    lamp = EAS.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = lamp.point_light_component
    for k, v in (("intensity", cd), ("attenuation_radius", radius), ("cast_shadows", False),
                 ("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))):
        c.set_editor_property(k, v)
    lamp.set_actor_label(P + label)
    lamp.set_folder_path(FOLDER + "/Lights")
    LIGHTS[0] += 1


# ------------------------------------------------------------------ materials
def make_flat(name, rgb, rough, metal=0.0, glow=0.0):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path)
    if m is None:
        m = TOOLS.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create %s" % path)
    MEL.delete_all_material_expressions(m)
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
    if missing:
        raise RuntimeError("missing assets (should be on main): " + ", ".join(missing))
    M["white"] = make_flat("M_Ncwx_White", (0.86, 0.87, 0.88), 0.22)           # gloss white enamel structure
    M["floor"] = make_flat("M_Ncwx_Terrazzo", (0.60, 0.61, 0.62), 0.32)        # pale honed terrazzo
    # the edge strips: job 43's neon teal hue, glowing like job 69's rib strips (20), under the towers' edges (26)
    M["teal"] = make_flat("M_Ncwx_Teal", (0.0, 0.95, 0.85), 0.4, glow=20.0)
    M["warm"] = make_flat("M_Ncwx_WarmLed", (1.0, 0.86, 0.68), 0.4, glow=6.0)  # handrail and spine lines
    M["seat"] = make_flat("M_Ncwx_SeatWhite", (0.80, 0.81, 0.82), 0.30)       # solid-surface bench tops
    made = 5
    if PEOPLE:
        for name, table in (("Skin", SKIN), ("Top", TOPS), ("Bottom", BOTTOMS), ("Hair", HAIR)):
            for i, rgb in enumerate(table):
                M["%s%d" % (name.lower(), i)] = make_flat("M_Ncwx_%s%d" % (name, i), rgb,
                                                          0.55 if name == "Skin" else (0.45 if name == "Hair" else 0.8))
                made += 1
        M["shoe"] = make_flat("M_Ncwx_Shoe", (0.03, 0.03, 0.035), 0.35)
        made += 1
    log("materials: %d existing loaded, %d made in %s" % (len(EXISTING), made, ASSETS))
    return M


# ------------------------------------------------------------------ job 42's plan
def read_plan():
    if not os.path.exists(BLOCKS_JSON):
        raise RuntimeError("bayx_east_blocks.json not found next to this script: job 42 (bayx_east_streets) must "
                           "run first and write it")
    with open(BLOCKS_JSON, "r", encoding="utf-8") as f:
        d = json.load(f)
    lv = d.get("levels") or {}
    streets = d.get("streets") or []
    if not streets or not d.get("blocks"):
        raise RuntimeError("bayx_east_blocks.json holds no streets or blocks")
    paving = []
    for s in streets:
        if s.get("kind") not in ("avenue", "edge_street", "waterfront_drive"):
            continue
        r, c = [float(v) for v in s["rect"]], [float(v) for v in s["carriageway"]]
        if r[1] - r[0] < r[3] - r[2]:        # north-south: sidewalks west and east of the carriageway
            paving += [(r[0], c[0], r[2], r[3], s["name"] + " sidewalk"), (c[1], r[1], r[2], r[3], s["name"] + " sidewalk")]
        else:
            paving += [(r[0], r[1], r[2], c[2], s["name"] + " sidewalk"), (r[0], r[1], c[3], r[3], s["name"] + " sidewalk")]
    for w in d.get("walks") or []:
        r = [float(v) for v in w["rect"]]
        paving.append((r[0], r[1], r[2], r[3], w.get("kind", "walk")))
    canal = d.get("canal") or {}
    band = [float(v) for v in canal.get("water_band", (24000.0, 40000.0, -1000.0, 1000.0))]
    landings = []
    for b in canal.get("bridges") or []:
        landings.append((float(b["x0"]) - CROSS_PAD, float(b["x1"]) + CROSS_PAD,
                         band[2] - BRIDGE_LAND, band[3] + BRIDGE_LAND))
    crossings = []
    for c in d.get("crossings") or []:
        x0, x1, y0, y1 = [float(v) for v in c]
        if x1 - x0 > y1 - y0:                # runs east-west across a north-south carriageway
            crossings.append((x0 - CROSS_EXT, x1 + CROSS_EXT, y0 - CROSS_PAD, y1 + CROSS_PAD))
        else:
            crossings.append((x0 - CROSS_PAD, x1 + CROSS_PAD, y0 - CROSS_EXT, y1 + CROSS_EXT))
    W = {"walk_z": float(lv.get("sidewalk_top", DP.NEON_SLAB_Z + 20.5)),
         "paving": paving,
         "junctions": [tuple(float(v) for v in j) for j in d.get("junctions") or []],
         "crossings": crossings,
         "water": (band[0], band[1], band[2] - WATER_PAD, band[3] + WATER_PAD),
         "landings": landings,
         "lamps": [(float(a[0]), float(a[1])) for a in d.get("lamps") or []],
         "blocks": {str(b["name"]): (float(b["x0"]), float(b["x1"]), float(b["y0"]), float(b["y1"]))
                    for b in d["blocks"]},
         "globe_block": str(d.get("globe_block", "NE"))}
    for need in ("SE", "NE", "SW", "NW"):
        if need not in W["blocks"]:
            raise RuntimeError("bayx_east_blocks.json has no block %s" % need)
    log("plan: %d paving strips, %d junctions, %d crossings, %d lamps, canal water band y %.0f..%.0f, globe block %s"
        % (len(paving), len(W["junctions"]), len(crossings), len(W["lamps"]), band[2], band[3], W["globe_block"]))
    return W


def _overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def footing_why(W, x, y):
    """None when a column may stand at x, y (on job 42's paving, off junctions, crossings, water, bridge landings and
    lamps), else why not."""
    h = FOOT_HALF
    sq = (x - h, x + h, y - h, y + h)
    if not any(r[0] + h <= x <= r[1] - h and r[2] + h <= y <= r[3] - h for r in W["paving"]):
        return "not on a sidewalk or walk"
    for j in W["junctions"]:
        if _overlap(sq, (j[0] - JUNCTION_PAD, j[1] + JUNCTION_PAD, j[2] - JUNCTION_PAD, j[3] + JUNCTION_PAD)):
            return "junction"
    if any(_overlap(sq, c) for c in W["crossings"]):
        return "crossing"
    if _overlap(sq, W["water"]):
        return "canal water"
    if any(_overlap(sq, b) for b in W["landings"]):
        return "bridge landing"
    if any(math.hypot(x - lx, y - ly) < LAMP_KEEP for lx, ly in W["lamps"]):
        return "lamp"
    return None


# ------------------------------------------------------------------ the path
def loop_path():
    """The loop's centre line from ROUTE, filleted at each corner, as short chords. A piece on a bend carries
    (centre x, centre y, start angle, end angle, radius, turn), turn +1 for a left (counter-clockwise) bend."""
    n = len(ROUTE)
    prims = []
    for i in range(n):
        p0, p1, p2 = ROUTE[i - 1], ROUTE[i], ROUTE[(i + 1) % n]
        d1 = (p1[0] - p0[0], p1[1] - p0[1])
        d2 = (p2[0] - p1[0], p2[1] - p1[1])
        l1, l2 = math.hypot(*d1), math.hypot(*d2)
        d1, d2 = (d1[0] / l1, d1[1] / l1), (d2[0] / l2, d2[1] / l2)
        cross = d1[0] * d2[1] - d1[1] * d2[0]
        turn = 1 if cross > 0 else -1
        delta = math.acos(max(-1.0, min(1.0, d1[0] * d2[0] + d1[1] * d2[1])))
        r = p1[2]
        t = r * math.tan(delta / 2.0)
        a = (p1[0] - d1[0] * t, p1[1] - d1[1] * t)
        b = (p1[0] + d2[0] * t, p1[1] + d2[1] * t)
        c = (a[0] - d1[1] * r * turn, a[1] + d1[0] * r * turn)
        a0 = math.degrees(math.atan2(a[1] - c[1], a[0] - c[0]))
        prims.append(("arc%d" % i, a, b, (c[0], c[1], a0, a0 + turn * math.degrees(delta), r, turn)))
    segs, s, lines = [], 0.0, []
    for i in range(n):
        name, _a, b, arc = prims[i]
        nxt = prims[(i + 1) % n]
        # the arc at corner i, then the straight from its end to the next corner's arc
        cx, cy, a0, a1, r, turn = arc
        chord = 2.0 * r * math.sin(math.radians(abs(a1 - a0) / ARC_N) / 2.0)
        for k in range(ARC_N):
            t0 = a0 + (a1 - a0) * k / ARC_N
            t1 = a0 + (a1 - a0) * (k + 1) / ARC_N
            q0 = (cx + r * math.cos(math.radians(t0)), cy + r * math.sin(math.radians(t0)))
            q1 = (cx + r * math.cos(math.radians(t1)), cy + r * math.sin(math.radians(t1)))
            segs.append({"leg": name, "p0": q0, "p1": q1, "s0": s, "s1": s + chord, "len": chord,
                         "yaw": (t0 + t1) / 2.0 + 90.0 * turn, "arc": (cx, cy, t0, t1, r, turn),
                         "odd": k % 2 == 0, "k": k})
            s += chord
        x0, y0 = b
        x1, y1 = nxt[1]
        ln = math.hypot(x1 - x0, y1 - y0)
        if ln < 1.0:
            continue
        m = max(1, int(math.ceil(ln / SEG_MAX - 1e-9)))
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        lname = "line%d" % i
        lines.append({"name": lname, "p0": (x0, y0), "p1": (x1, y1), "s0": s, "len": ln, "yaw": yaw})
        for k in range(m):
            f0, f1 = k / float(m), (k + 1) / float(m)
            q0 = (x0 + (x1 - x0) * f0, y0 + (y1 - y0) * f0)
            q1 = (x0 + (x1 - x0) * f1, y0 + (y1 - y0) * f1)
            segs.append({"leg": lname, "p0": q0, "p1": q1, "s0": s, "s1": s + ln / m, "len": ln / m, "yaw": yaw,
                         "arc": None, "odd": False, "k": k})
            s += ln / m
    for i, sg in enumerate(segs):
        sg["i"] = i
    return segs, s, lines


def point_at(segs, total, s):
    """(x, y, yaw, seg) on the centre line at path distance s (wrapping)."""
    s %= total
    for sg in segs:
        if sg["s0"] <= s < sg["s1"] or sg is segs[-1]:
            t = min(1.0, max(0.0, (s - sg["s0"]) / sg["len"]))
            if sg["arc"] is None:
                return (sg["p0"][0] + (sg["p1"][0] - sg["p0"][0]) * t, sg["p0"][1] + (sg["p1"][1] - sg["p0"][1]) * t,
                        sg["yaw"], sg)
            cx, cy, t0, t1, r, turn = sg["arc"]
            a = math.radians(t0 + (t1 - t0) * t)
            return cx + r * math.cos(a), cy + r * math.sin(a), math.degrees(a) + 90.0 * turn, sg
    raise RuntimeError("path distance %.1f is off the loop" % s)


def line_s(ln, x, y):
    """Path distance of the point on a straight leg nearest x, y."""
    c, s = math.cos(math.radians(ln["yaw"])), math.sin(math.radians(ln["yaw"]))
    return ln["s0"] + (x - ln["p0"][0]) * c + (y - ln["p0"][1]) * s


def seg_piece(B, key, mat, seg, vc, zc, w, h, roll=0.0, vext=None, u0=None, u1=None, shadow=True):
    """A box on one piece of the path, centred vc across and zc up, w across and h tall. On a straight piece it runs
    u0..u1 along (default: the whole piece); on a bend it is the chord at the outermost radius of its across extent
    vext (default vc -/+ w/2), and odd bend pieces sit 0.5 cm higher so the small wedges where neighbours overlap
    never share a height."""
    if seg["arc"] is None:
        a = 0.0 if u0 is None else u0
        b = seg["len"] if u1 is None else u1
        bar(B, key, mat, seg["p0"][0], seg["p0"][1], seg["yaw"], a, b, vc, zc, w, h, roll, 0.0, shadow)
        return
    cx, cy, t0, t1, r, turn = seg["arc"]
    half = math.radians(abs(t1 - t0)) / 2.0
    lo, hi = (vc - w / 2.0, vc + w / 2.0) if vext is None else vext
    r_out = max(r - turn * lo, r - turn * hi)          # radius at an across offset v is r - turn * v
    ln = 2.0 * r_out * math.sin(half) + 1.0
    rc = (r - turn * vc) * math.cos(half)
    tm = math.radians((t0 + t1) / 2.0)
    bar(B, key, mat, cx + rc * math.cos(tm), cy + rc * math.sin(tm), seg["yaw"], -ln / 2.0, ln / 2.0, 0.0, zc, w, h,
        roll, 0.5 if seg["odd"] else 0.0, shadow)


def seg_slab(B, key, mat, seg, v0, v1, z0, z1, shadow=True):
    """A flat piece from v0 to v1 across; on a bend it is split into strips no wider than 130 cm."""
    n = 1 if seg["arc"] is None else max(1, int(math.ceil((v1 - v0) / 130.0)))
    for k in range(n):
        a = v0 + (v1 - v0) * k / n
        b = v0 + (v1 - v0) * (k + 1) / n
        seg_piece(B, key, mat, seg, (a + b) / 2.0, (z0 + z1) / 2.0, b - a, z1 - z0, 0.0, (a, b), shadow=shadow)


def wall_spans(seg, side, openings, hw=CUT_WALL):
    """The parts of a piece's side (u ranges along it) left after the stub openings on that side, each hw either side
    of the stub's centre line."""
    if seg["arc"] is None:
        spans = [(0.0, seg["len"])]
        for o_side, s_c in openings:
            if o_side != side:
                continue
            a, b = s_c - hw - seg["s0"], s_c + hw - seg["s0"]
            out = []
            for u0, u1 in spans:
                if b <= u0 or a >= u1:
                    out.append((u0, u1))
                    continue
                if a > u0:
                    out.append((u0, a))
                if b < u1:
                    out.append((b, u1))
            spans = out
        return [(u0, u1) for u0, u1 in spans if u1 - u0 > 0.5]
    return [(None, None)]


# ------------------------------------------------------------------ the tube
def tube_piece(B, M, seg, openings):
    seg_slab(B, "tube_girder", M["white"], seg, -GIRDER_V, GIRDER_V, *GIRDER_Z)
    seg_slab(B, "tube_soffit", M["white"], seg, -SOFFIT_V, SOFFIT_V, *SOFFIT_Z)
    seg_slab(B, "tube_floor", M["floor"], seg, -FLOOR_V, FLOOR_V, *FLOOR_Z)
    seg_slab(B, "tube_roof_glass", M["glass"], seg, -ROOF_HI[0] - 1.0, ROOF_HI[0] + 1.0, *TOP_Z, shadow=False)
    seg_piece(B, "tube_spine", M["white"], seg, 0.0, sum(SPINE_Z) / 2, 20.0, SPINE_Z[1] - SPINE_Z[0])
    seg_piece(B, "tube_spine_led", M["warm"], seg, 0.0, sum(SPINE_LED_Z) / 2, 10.0, SPINE_LED_Z[1] - SPINE_LED_Z[0],
              shadow=False)
    flen = math.hypot(ROOF_HI[0] - ROOF_LO[0], ROOF_HI[1] - ROOF_LO[1]) + 2.0
    for side in (1, -1):
        for u0, u1 in wall_spans(seg, side, openings, CUT_STRIP):
            seg_piece(B, "tube_strip", M["teal"], seg, side * (GIRDER_V + 1.5), sum(STRIP_Z) / 2, 3.0,
                      STRIP_Z[1] - STRIP_Z[0], u0=u0, u1=u1, shadow=False)
        seg_piece(B, "tube_eave", M["white"], seg, side * sum(EAVE_V) / 2, sum(EAVE_Z) / 2, EAVE_V[1] - EAVE_V[0],
                  EAVE_Z[1] - EAVE_Z[0], vext=sorted((side * EAVE_V[0], side * EAVE_V[1])))
        seg_piece(B, "tube_roof_glass", M["glass"], seg, side * (ROOF_LO[0] + ROOF_HI[0]) / 2,
                  (ROOF_LO[1] + ROOF_HI[1]) / 2, flen, GLASS_T, facet_roll(side, ROOF_LO, ROOF_HI),
                  vext=sorted((side * ROOF_LO[0], side * ROOF_HI[0])), shadow=False)
        for u0, u1 in wall_spans(seg, side, openings):
            for key, mat, va, vb, z0, z1, sh in (
                    ("tube_upstand", M["white"], UP_V[0], UP_V[1], UP_Z[0], UP_Z[1], True),
                    ("tube_glass", M["glass"], GLASS_V - GLASS_T / 2, GLASS_V + GLASS_T / 2, GLASS_Z[0], GLASS_Z[1],
                     False),
                    ("tube_rail", M["steel"], RAIL_V - 2.0, RAIL_V + 2.0, RAIL_Z[0], RAIL_Z[1], True),
                    ("tube_rail_led", M["warm"], RAIL_V - 1.25, RAIL_V + 1.25, RAIL_LED_Z[0], RAIL_LED_Z[1], False)
                    ):
                seg_piece(B, key, mat, seg, side * (va + vb) / 2, (z0 + z1) / 2, vb - va, z1 - z0,
                          vext=sorted((side * va, side * vb)), u0=u0, u1=u1, shadow=sh)
        for u0, u1 in wall_spans(seg, side, openings, CUT_EAVE):
            seg_piece(B, "tube_eave_strip", M["teal"], seg, side * (EAVE_V[1] + 1.5), sum(EAVE_STRIP_Z) / 2, 3.0,
                      EAVE_STRIP_Z[1] - EAVE_STRIP_Z[0], vext=sorted((side * EAVE_V[1], side * (EAVE_V[1] + 3.0))),
                      u0=u0, u1=u1, shadow=False)


def rib(B, M, key, x, y, yaw, sides=(1, -1), dz=0.0, thick=10.0):
    """A white portal frame across the run at x, y: wall posts on the given sides, roof bars on both."""
    for side in sides:
        bar(B, key + "_post", M["white"], x, y, yaw, -thick / 2, thick / 2, side * sum(POST_V) / 2,
            (13.0 + EAVE_Z[0] + 1.0) / 2 + dz, POST_V[1] - POST_V[0], EAVE_Z[0] + 1.0 - 13.0)
    lo, hi = (GLASS_V, 266.0), (ROOF_HI[0] + 1.0, ROOF_HI[1] - 7.0)
    ln = math.hypot(hi[0] - lo[0], hi[1] - lo[1])
    for side in (1, -1):
        bar(B, key + "_roof", M["white"], x, y, yaw, -thick * 0.4, thick * 0.4, side * (lo[0] + hi[0]) / 2,
            (lo[1] + hi[1]) / 2 + dz, ln, 9.0, facet_roll(side, lo, hi))
    bar(B, key + "_roof", M["white"], x, y, yaw, -thick * 0.4, thick * 0.4, 0.0, 334.0 + dz, 2 * hi[0], 8.0)


def end_screen(B, M, pre, ox, oy, yaw, u_end, glass=True, dz=0.0):
    """Close (or frame) the end of a run that occupies u <= u_end: corner posts, an end upstand, a head beam with its
    teal strip, roof bars and, with glass, a clear end pane and a glazed gable."""
    for side in (1, -1):
        bar(B, pre + "_post", M["white"], ox, oy, yaw, u_end - 24.0, u_end, side * GLASS_V,
            (UP_Z[0] + 1.0 + EAVE_Z[0]) / 2 + dz, POST_W, EAVE_Z[0] - UP_Z[0] - 1.0)
    if glass:                       # an open end (onto a terrace) gets no kerb across it
        bar(B, pre + "_upstand", M["white"], ox, oy, yaw, u_end - 22.5, u_end - 1.5, 0.0, sum(UP_Z) / 2 + dz,
            2 * UP_V[0] - 2.0, UP_Z[1] - UP_Z[0])
    bar(B, pre + "_head", M["white"], ox, oy, yaw, u_end - 18.0, u_end, 0.0, sum(EAVE_Z) / 2 + dz, 2 * (EAVE_V[1] + 3.0),
        EAVE_Z[1] - EAVE_Z[0])
    bar(B, pre + "_strip", M["teal"], ox, oy, yaw, u_end, u_end + 3.0, 0.0, sum(EAVE_STRIP_Z) / 2 + dz,
        2 * (EAVE_V[1] + 3.0), EAVE_STRIP_Z[1] - EAVE_STRIP_Z[0], shadow=False)
    rib(B, M, pre + "_rib", *to_world(ox, oy, yaw, u_end - 9.0, 0.0), yaw, sides=(), dz=dz, thick=12.0)
    if not glass:
        return
    bar(B, pre + "_glass", M["glass"], ox, oy, yaw, u_end - 3.4, u_end - 1.0, 0.0, sum(GLASS_Z) / 2 + dz, 2 * GLASS_V,
        GLASS_Z[1] - GLASS_Z[0], shadow=False)
    bar(B, pre + "_glass", M["glass"], ox, oy, yaw, u_end - 3.4, u_end - 1.0, 0.0, (GLASS_Z[1] + ROOF_HI[1]) / 2 + dz,
        2 * ROOF_HI[0], ROOF_HI[1] - GLASS_Z[1], shadow=False)
    # the two triangles under the roof facets: a pane along each facet, 60 cm deep toward the inside
    flen = math.hypot(ROOF_HI[0] - ROOF_LO[0], ROOF_HI[1] - ROOF_LO[1])
    nv, nz = (ROOF_HI[1] - ROOF_LO[1]) / flen, (ROOF_HI[0] - ROOF_LO[0]) / flen   # inward normal (toward the centre, down)
    for side in (1, -1):
        cv = side * ((ROOF_LO[0] + ROOF_HI[0]) / 2 - nv * 30.0)
        cz = (ROOF_LO[1] + ROOF_HI[1]) / 2 - abs(nz) * 30.0
        bar(B, pre + "_glass", M["glass"], ox, oy, yaw, u_end - 9.0, u_end - 6.6, cv, cz + dz, flen, 60.0,
            facet_roll(side, ROOF_LO, ROOF_HI), shadow=False)


# ------------------------------------------------------------------ the world
def own_and_hidden():
    out = []
    for a in EAS.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            out.append(a)
            continue
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


_IGNORE = []


def trace(p0, p1, want=None):
    """First visible hit from p0 to p1 (skipping our own, hidden, HLOD and landscape proxies; with want, only actors
    whose label starts with it count). Returns (point, label) or None."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ignore = list(_IGNORE)
    for _ in range(16):
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(*p0), unreal.Vector(*p1),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        a = t[9] if len(t) > 9 else None
        label = a.get_actor_label() if a is not None else ""
        if a is not None and ("HLOD" in label or a.get_class().get_name().startswith("Landscape")
                              or (want and not label.startswith(want))):
            ignore.append(a)
            continue
        return t[5], label
    return None


def globe_centre():
    """Job 69's globe: the centre of the nglx_ actor(s) about NEON_GLOBE_D across; None when it is not in the level."""
    found = []
    for a in EAS.get_all_level_actors():
        if not a.get_actor_label().startswith("nglx_"):
            continue
        try:
            o, e = a.get_actor_bounds(False)
        except Exception:  # noqa: BLE001
            continue
        lo, hi = DP.NEON_GLOBE_D * 0.35, DP.NEON_GLOBE_D * 0.65
        if lo <= e.x <= hi and lo <= e.y <= hi and e.z >= DP.NEON_GLOBE_D * 0.3:
            found.append((o.x, o.y, o.z, a.get_actor_label()))
    if not found:
        return None
    x = sum(f[0] for f in found) / len(found)
    y = sum(f[1] for f in found) / len(found)
    log("globe: job 69's %s, centre about (%.0f, %.0f)" % (", ".join(f[3] for f in found[:4]), x, y))
    return x, y


def box_of(ox, oy, yaw, u0, u1, v0, v1):
    """World x/y bounds of a rectangle on a run."""
    pts = [to_world(ox, oy, yaw, u, v) for u in (u0, u1) for v in (v0, v1)]
    return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


# ------------------------------------------------------------------ stubs
def read_landings():
    """Job 43's catwalk landings [(block, tower, side, x, y, z)]: from its log next to this script when it is there,
    else the six it gave when it was merged. side is the podium face the gap is on (its outward normal)."""
    if os.path.exists(TOWERS_LOG):
        with open(TOWERS_LOG, "r", encoding="utf-8", errors="replace") as f:
            lines = [ln for ln in f.read().splitlines() if "catwalk landings for job 70" in ln]
        if lines:
            body = lines[-1].split(":", 2)[-1]
            got = []
            for item in body.split(";"):
                m = re.match(r"^\s*(\S+) (.+) ([NSEW]) (-?\d+) (-?\d+) (-?\d+)\s*$", item)
                if m:
                    got.append((m.group(1), m.group(2), m.group(3), float(m.group(4)), float(m.group(5)),
                                float(m.group(6))))
            if got:
                log("landings: %d from job 43's log (%s)" % (len(got), os.path.basename(TOWERS_LOG)))
                return got
        log("landings: job 43's log holds no landings line")
    log("landings: job 43's log not found next to this script: using the six job 43 logged when it was merged")
    return list(LANDINGS_MERGED)


NORMAL = {"N": (0.0, 1.0), "S": (0.0, -1.0), "E": (1.0, 0.0), "W": (-1.0, 0.0)}


def stub_from(lines, x, y, nx, ny, u_min=300.0, u_max=1500.0):
    """The straight leg a stub to x, y can leave at right angles, heading against the normal (nx, ny): (line, s, side,
    distance from the leg's centre line to x, y), the nearest such, or None."""
    best = None
    for ln in lines:
        c, s = math.cos(math.radians(ln["yaw"])), math.sin(math.radians(ln["yaw"]))
        if abs(c * nx + s * ny) > 0.02:
            continue                                   # not at right angles to the stub
        along = (x - ln["p0"][0]) * c + (y - ln["p0"][1]) * s
        if not OPEN_HW + 40.0 <= along <= ln["len"] - OPEN_HW - 40.0:
            continue                                   # the opening must sit on the straight, clear of the bends
        fx, fy = ln["p0"][0] + c * along, ln["p0"][1] + s * along
        d = (x - fx) * -nx + (y - fy) * -ny            # how far the stub runs (against the normal)
        if not u_min <= d <= u_max or math.hypot(x - fx + nx * d, y - fy + ny * d) > 1.0:
            continue
        side = 1 if (-s * -nx + c * -ny) > 0 else -1   # the stub leaves on the leg's left (+1) or right (-1)
        if best is None or d < best[3]:
            best = (ln, ln["s0"] + along, side, d)
    return best


def plan_stubs(W, segs, lines, CL, globe):
    """One stub per job 43 landing, centred on its terrace gap, and the globe's tie-in stub."""
    want = []
    for blk, tower, side, x, y, z in read_landings():
        nx, ny = NORMAL[side]
        if abs(z - TERRACE_Z) > 1.0:
            log("landing %s %s: logged at z %.0f, not the terrace height %.0f" % (blk, tower, z, TERRACE_Z))
        # job 43 logs the landing 40 cm inside the terrace edge: the edge is the setback line
        name = "%s%s" % (blk, side)
        if any(w[0] == name for w in want):
            name += str(sum(1 for w in want if w[0].startswith(name)) + 1)
        want.append((name, "tower", x, y, nx, ny, 40.0, "%s %s" % (blk, tower)))
    gb = W["blocks"].get(W["globe_block"], W["blocks"]["NE"])
    gx, gy = globe if globe else GLOBE_PLAN
    # the globe's tie-in: off the canal leg along the globe block's south side, straight at the globe, stopping at
    # the block's setback and at least GLOBE_KEEP from its centre
    want.append(("globe", "globe", gx, gb[2] + SETBACK, 0.0, -1.0, 0.0, "job 69's globe"))
    stubs = []
    for name, kind, x, y, nx, ny, inset, what in want:
        got = stub_from(lines, x, y, nx, ny)
        if got is None:
            log("PC: stub %s (%s at %.0f, %.0f): no straight leg of the loop to leave from at right angles; left out"
                % (name, what, x, y))
            continue
        ln, s, side, d = got
        u_edge = d - inset
        if kind == "globe":
            fx, fy = point_at(segs, segs[-1]["s1"], s)[:2]
            # pull the end back until it keeps GLOBE_KEEP from the globe's centre
            while u_edge > OPEN_HW + 300.0 and math.hypot(fx - nx * u_edge - gx, fy - ny * u_edge - gy) < GLOBE_KEEP:
                u_edge -= 25.0
        if any(abs(s - o["s"]) < 2 * OPEN_HW + 200.0 and o["side"] == side for o in stubs):
            log("PC: stub %s too close to another stub on the same side of the loop; left out" % name)
            continue
        px, py, yaw, sg = point_at(segs, segs[-1]["s1"], s)
        st = {"name": name, "kind": kind, "what": what, "s": s, "x": px, "y": py, "yaw": yaw + 90.0 * side,
              "side": side, "u_edge": u_edge, "u_end": u_edge - FASCIA_OUT - JOINT, "floor_end": u_edge - FASCIA_OUT - JOINT - 1.0, "screen": True,
              "note": "", "land": (x, y)}
        if not stub_clear(CL, st):
            continue
        if kind == "tower":
            hit = trace((x, y, TERRACE_Z + 120.0), (x, y, TERRACE_Z - 120.0))
            if hit is not None and hit[1].startswith("bxet_") and abs(hit[0].z - TERRACE_Z) <= TERRACE_TOL:
                st["floor_end"], st["screen"] = u_edge + 30.0, False
                st["note"] = "lands on job 43's terrace (%s, top %.1f): open end %.0f cm off the terrace line, its " \
                             "floor over the deck edge and 30 cm onto the terrace" % (hit[1], hit[0].z,
                                                                                     FASCIA_OUT + JOINT)
            else:
                st["note"] = "no job 43 terrace found at the landing (%s): glass end screen at the terrace line" \
                             % ("nothing there" if hit is None else "%s at z %.0f" % (hit[1], hit[0].z))
        else:
            ex, ey = to_world(px, py, st["yaw"], st["u_end"], 0.0)
            gd = math.hypot(ex - gx, ey - gy)
            st["note"] = "the globe's tie-in, its end %.1f m from the globe's centre (%.1f m outside its widest ribs): " \
                         "glass end screen" % (gd / 100.0, (gd - GLOBE_R) / 100.0)
        stubs.append(st)
    return stubs


def stub_clear(CL, st):
    """The stub out to its end frame must be clear. The end frame stops JOINT short of job 43's terrace fascia, which
    stands FASCIA_OUT proud of the terrace line, so the check (10 cm margin) stays clear of the podium; only the
    floor runs on over the fascia onto the terrace, once the trace has found it."""
    b = box_of(st["x"], st["y"], st["yaw"], OPEN_HW + 30.0, st["u_end"] - 12.0, -TUBE_HALF, TUBE_HALF)
    why = CL.blocked_by(b[0], b[1], b[2], b[3], F + BOTTOM - 1.0, F + TUBE_TOP + 10.0, margin=10.0)
    if why:
        log("PC: stub %s blocked by %s, left out (the loop's wall stays closed there)" % (st["name"], why))
        return False
    return True


# ------------------------------------------------------------------ columns
def column_spot(W, CL, x, y, yaw):
    """(x, y, yaw, ground z) when a column may stand here, else None."""
    if footing_why(W, x, y):
        return None
    g = CL.ground(x, y, W["walk_z"] + 150.0)
    if g is None or abs(g - W["walk_z"]) > WALK_TOL:
        return None
    b = box_of(x, y, yaw, -50.0, 50.0, -(BOW + 50.0), BOW + 50.0)
    sb = box_of(x, y, yaw, -40.0, 40.0, -(ARM_V + 40.0), ARM_V + 40.0)
    if CL.blocked_by(b[0], b[1], b[2], b[3], g + PLINTH_H + 1.0, F + BOTTOM - FORK_DROP, margin=30.0) or \
            CL.blocked_by(sb[0], sb[1], sb[2], sb[3], F + BOTTOM - FORK_DROP, F + BOTTOM - 40.0, margin=20.0):
        return None
    return x, y, yaw, g


def plan_columns(W, CL, segs, total, blocked):
    """Column spots along the loop. Every stretch where no column may stand (the canal, a junction, a U-turn over the
    carriageway, a footbridge's landing) is spanned clear from the nearest spots either side of it; the rest gets
    columns about COL_TARGET apart."""
    step = 50.0
    n = int(total // step)
    spots = []
    for k in range(n):
        x, y, yaw, sg = point_at(segs, total, k * step)
        c = None if sg["i"] in blocked else column_spot(W, CL, x, y, yaw)
        spots.append(c + (k * step,) if c else None)
    if not any(spots):
        log("PC: no column spot anywhere on the loop")
        return []
    # the no-column stretches, round the loop from the first spot
    k0 = next(k for k in range(n) if spots[k])
    runs, k = [], 0
    while k < n:
        i = (k0 + k) % n
        if spots[i] is None:
            j = k
            while j < n and spots[(k0 + j) % n] is None:
                j += 1
            if (j - k) * step >= RUN_ANCHOR:
                runs.append(((k0 + k - 1) % n, (k0 + j) % n))
            k = j
        else:
            k += 1
    cols = {}
    pairs = []
    for a, b in runs:
        cols[a], cols[b] = spots[a], spots[b]
        pairs.append((a, b))
        x, y = point_at(segs, total, ((a + ((b - a) % n) / 2.0) * step) % total)[:2]
        if W["water"][0] <= x <= W["water"][1] and W["water"][2] <= y <= W["water"][3]:
            what = "canal crossing"
        elif any(j[0] <= x <= j[1] and j[2] <= y <= j[3] for j in W["junctions"]):
            what = "clear span over the junction"
        else:
            what = "clear span over a stretch with no column spot (%s)" % (footing_why(W, x, y) or "not clear")
        log("%s at (%.0f, %.0f): %.1f m between columns" % (what, x, y, ((b - a) % n) * step / 100.0))
    if not cols:
        cols[k0] = spots[k0]
    # fill between the anchors
    keys = sorted(cols)
    for idx, a in enumerate(keys):
        b = keys[(idx + 1) % len(keys)]
        if (a, b) in pairs:
            continue
        at = a
        while True:
            left = ((b - at) % n or n) * step
            m = int(math.ceil(left / COL_TARGET - 0.2))      # spans up to 1.2 x COL_TARGET stay single
            if m <= 1:
                break
            share = left / m
            want = at * step + share
            q0 = int(round(want / step))
            got = None                    # short of the share first (a shorter span), then a little past it
            for q in list(range(q0, q0 - int(0.35 * share / step) - 1, -1)) + \
                    list(range(q0 + 1, q0 + int(0.2 * share / step) + 1)):
                if spots[q % n]:
                    got = q % n
                    break
            if got is None:
                back = [q for q in range(int(round(want / step)), int(at + COL_MIN / step), -1) if spots[q % n]]
                fwd = [q for q in range(int(round(want / step)), int(at + COL_HARD / step)) if spots[q % n]]
                got = (back[0] if back else (fwd[0] if fwd else None))
                got = None if got is None else got % n
            if got is None or ((got - at) % n) * step >= left - COL_MIN:
                break
            cols[got] = spots[got]
            at = got
    keys = sorted(cols)
    spans = []
    for idx, a in enumerate(keys):
        b = keys[(idx + 1) % len(keys)]
        gap = ((b - a) % n or n) * step
        spans.append(gap)
        if gap > COL_HARD:
            log("PC: a %.1f m span between s %.0f and %.0f" % (gap / 100.0, a * step, b * step))
    log("columns: %d; spans %.1f..%.1f m" % (len(keys), min(spans) / 100.0, max(spans) / 100.0))
    return [cols[k] for k in keys]


def column(B, M, c, tag, deck_v=ARM_V):
    """A slim white column: a tapered shaft bowing gently sideways from a round plinth, forking into two curved arms
    under the deck edges."""
    x, y, yaw, g = c[0], c[1], c[2], c[3]
    z_top = F + BOTTOM
    z_fork = z_top - FORK_DROP
    zb = g + PLINTH_H
    B.add("col_plinth", CYL, M["concrete"], xform(x, y, (g - 1.0 + zb) / 2, 0.0, PLINTH_R / 50.0, PLINTH_R / 50.0,
                                                  (zb - g + 1.0) / 100.0))

    def at(v, z):
        px, py = to_world(x, y, yaw, 0.0, v)
        return px, py, z

    n = 10
    pts, rs = [], []
    for k in range(n + 1):
        t = k / float(n)
        pts.append(at(BOW * math.sin(math.pi * t), zb - 1.0 + (z_fork - zb + 1.0) * t))
        rs.append(SHAFT_R[0] + (SHAFT_R[1] - SHAFT_R[0]) * t)
    for k in range(n):
        rod(B, "col_shaft", M["white"], pts[k], pts[k + 1], (rs[k] + rs[k + 1]) / 2)
        if 0 < k:
            blob(B, "col_joint", M["white"], pts[k][0], pts[k][1], pts[k][2], rs[k], rs[k], rs[k])
    blob(B, "col_joint", M["white"], pts[n][0], pts[n][1], pts[n][2], rs[n] + 2.0, rs[n] + 2.0, rs[n] + 2.0)
    for side in (1, -1):
        p0, p1, p2, p3 = (0.0, z_fork), (0.0, z_fork + 140.0), (side * deck_v, z_top - 150.0), (side * deck_v,
                                                                                               z_top - 6.0)
        prev = None
        for k in range(7):
            t = k / 6.0
            v = (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t * t * p2[0] + t ** 3 * p3[0]
            z = (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t * t * p2[1] + t ** 3 * p3[1]
            cur = at(v, z)
            r = ARM_R[0] + (ARM_R[1] - ARM_R[0]) * t
            if prev is not None:
                rod(B, "col_arm", M["white"], prev, cur, r)
                if k < 6:
                    blob(B, "col_joint", M["white"], cur[0], cur[1], cur[2], r, r, r)
            prev = cur
        sx, sy = to_world(x, y, yaw, 0.0, side * deck_v)
        B.add("col_saddle", CUBE, M["white"], xform(sx, sy, z_top - 6.0, yaw, 0.56, 0.56, 0.12))
    # the uplight on the plinth, on the side away from the bow
    ux, uy = to_world(x, y, yaw, 0.0, -48.0)
    B.add("col_uplight", CYL, M["darkmetal"], xform(ux, uy, zb + 1.5, 0.0, 0.18, 0.18, 0.03))
    B.add("col_uplight_lens", CYL, M["lens"], xform(ux, uy, zb + 3.3, 0.0, 0.12, 0.12, 0.006), False)
    spot_up("colup_%s" % tag, ux, uy, zb + 4.0, 400.0, 1800.0)
    stat("columns")


# ------------------------------------------------------------------ stubs, built
def build_stub(B, M, st):
    pre = "stub_%s" % st["name"]
    ox, oy, yaw, ue = st["x"], st["y"], st["yaw"], st["u_end"]
    bar(B, pre + "_floor", M["floor"], ox, oy, yaw, FLOOR_V, st["floor_end"], 0.0, sum(FLOOR_Z) / 2, 2 * FLOOR_V,
        FLOOR_Z[1] - FLOOR_Z[0])
    bar(B, pre + "_girder", M["white"], ox, oy, yaw, GIRDER_V, ue, 0.0, sum(GIRDER_Z) / 2, 2 * GIRDER_V,
        GIRDER_Z[1] - GIRDER_Z[0])
    bar(B, pre + "_soffit", M["white"], ox, oy, yaw, GIRDER_V, ue, 0.0, sum(SOFFIT_Z) / 2, 2 * SOFFIT_V,
        SOFFIT_Z[1] - SOFFIT_Z[0])
    roof0 = ROOF_HI[0] - 2.0           # the stub's roof starts over the loop's top glass, so the two vaults meet
    flen = math.hypot(ROOF_HI[0] - ROOF_LO[0], ROOF_HI[1] - ROOF_LO[1]) + 2.0
    bar(B, pre + "_glass", M["glass"], ox, oy, yaw, roof0, ue, 0.0, sum(TOP_Z) / 2 + 0.5, 2 * ROOF_HI[0] + 2.0,
        TOP_Z[1] - TOP_Z[0], shadow=False)        # 0.5 cm over the loop's top glass where the two overlap
    bar(B, pre + "_spine", M["white"], ox, oy, yaw, roof0, ue, 0.0, sum(SPINE_Z) / 2, 20.0, SPINE_Z[1] - SPINE_Z[0])
    bar(B, pre + "_led", M["warm"], ox, oy, yaw, roof0, ue, 0.0, sum(SPINE_LED_Z) / 2, 10.0,
        SPINE_LED_Z[1] - SPINE_LED_Z[0], shadow=False)
    wall_end = ue - 12.0                 # into the end's corner posts
    for side in (1, -1):
        bar(B, pre + "_strip", M["teal"], ox, oy, yaw, GIRDER_V, ue, side * (GIRDER_V + 1.5), sum(STRIP_Z) / 2, 3.0,
            STRIP_Z[1] - STRIP_Z[0], shadow=False)     # runs on from the loop's strip, cut back to CUT_STRIP
        bar(B, pre + "_glass", M["glass"], ox, oy, yaw, roof0, ue, side * (ROOF_LO[0] + ROOF_HI[0]) / 2,
            (ROOF_LO[1] + ROOF_HI[1]) / 2, flen, GLASS_T, facet_roll(side, ROOF_LO, ROOF_HI), shadow=False)
        bar(B, pre + "_upstand", M["white"], ox, oy, yaw, UP_V[1], ue - 13.0, side * sum(UP_V) / 2, sum(UP_Z) / 2,
            UP_V[1] - UP_V[0], UP_Z[1] - UP_Z[0])
        bar(B, pre + "_glass", M["glass"], ox, oy, yaw, UP_V[1] + 1.0, wall_end, side * GLASS_V, sum(GLASS_Z) / 2, GLASS_T,
            GLASS_Z[1] - GLASS_Z[0], shadow=False)
        bar(B, pre + "_rail", M["steel"], ox, oy, yaw, UP_V[1] + 1.0, wall_end, side * RAIL_V, sum(RAIL_Z) / 2, 4.0,
            RAIL_Z[1] - RAIL_Z[0])
        bar(B, pre + "_led", M["warm"], ox, oy, yaw, UP_V[1] + 1.0, wall_end, side * RAIL_V, sum(RAIL_LED_Z) / 2, 2.5,
            RAIL_LED_Z[1] - RAIL_LED_Z[0], shadow=False)
        bar(B, pre + "_eave", M["white"], ox, oy, yaw, UP_V[1], ue - 18.0, side * sum(EAVE_V) / 2, sum(EAVE_Z) / 2,
            EAVE_V[1] - EAVE_V[0], EAVE_Z[1] - EAVE_Z[0])
        bar(B, pre + "_strip", M["teal"], ox, oy, yaw, EAVE_V[1] + 3.0, ue - 18.0, side * (EAVE_V[1] + 1.5),
            sum(EAVE_STRIP_Z) / 2, 3.0, EAVE_STRIP_Z[1] - EAVE_STRIP_Z[0], shadow=False)
    # corner posts where the stub's walls meet the loop's
    for sgn in (1, -1):
        cx, cy = to_world(ox, oy, yaw, GLASS_V, sgn * OPEN_HW)
        bar(B, pre + "_post", M["white"], cx, cy, yaw, -POST_W / 2, POST_W / 2, 0.0, (UP_Z[0] + 1.0 + EAVE_Z[0]) / 2,
            POST_W, EAVE_Z[0] - UP_Z[0] - 1.0)
    n = max(1, int(math.ceil((ue - 12.0 - UP_V[1]) / SEG_MAX)))
    for k in range(1, n):
        u = UP_V[1] + (ue - 12.0 - UP_V[1]) * k / n
        rib(B, M, pre + "_rib", *to_world(ox, oy, yaw, u, 0.0), yaw)
    end_screen(B, M, pre + ("_screen" if st["screen"] else "_end"), ox, oy, yaw, ue, glass=st["screen"])
    stat("stubs")


# ------------------------------------------------------------------ benches and people
def benches(B, M, segs, blocked, rng, people_on):
    """A curved backless bench along the outside of each bend, in two runs, facing into the curve."""
    lights = []
    legs = []
    for sg in segs:
        if sg["arc"] is not None and sg["leg"] not in legs:
            legs.append(sg["leg"])
    for leg in legs:
        arc = [sg for sg in segs if sg["leg"] == leg]
        turn = arc[0]["arc"][5]
        v = -turn * 175.0                   # the outer side of the bend
        for run in (range(3, 7), range(8, 12)):
            if any(arc[k]["i"] in blocked for k in run):
                continue
            for k in run:
                sg = arc[k]
                seg_piece(B, "bench_seat", M["seat"], sg, v, SEAT_Z - 3.5, 54.0, 7.0)
                seg_piece(B, "bench_base", M["darkmetal"], sg, v + turn * 2.0, (SEAT_Z - 7.0) / 2, 40.0, SEAT_Z - 7.0)
                seg_piece(B, "bench_led", M["warm"], sg, v - turn * 20.0, SEAT_Z - 8.0, 2.0, 2.0, shadow=False)
                if people_on and rng.random() < 0.32:
                    x, y, yaw, _ = point_at(segs, segs[-1]["s1"], (sg["s0"] + sg["s1"]) / 2.0)
                    px, py = to_world(x, y, yaw, 0.0, v - turn * 8.0)
                    person(B, M, px, py, F + (0.5 if sg["odd"] else 0.0), yaw + 90.0 * turn, "sit", rng)
            stat("benches")
        mid = arc[ARC_N // 2]
        if mid["i"] not in blocked:
            x, y, yaw, _ = point_at(segs, segs[-1]["s1"], (mid["s0"] + mid["s1"]) / 2.0)
            lights.append((leg, to_world(x, y, yaw, 0.0, -turn * 60.0)))
    for leg, (x, y) in lights:
        point_light("bend_%s" % leg, x, y, F + 250.0, 150.0, 700.0)


def person(B, M, x, y, z0, yaw, pose, rng):
    """A figure in evening clothes from smooth primitives, z0 the floor under its feet, facing yaw."""
    k = rng.uniform(0.92, 1.06)
    ids = {"skin": rng.randrange(len(SKIN)), "top": rng.randrange(len(TOPS)), "bottom": rng.randrange(len(BOTTOMS)),
           "hair": rng.randrange(len(HAIR))}
    skin, top, bottom, hair = (M["%s%d" % (n, ids[n])] for n in ("skin", "top", "bottom", "hair"))
    long_hair = rng.random() < 0.4

    def w(lx, ly, lz):
        px, py = to_world(x, y, yaw, lx * k, ly * k)
        return px, py, z0 + lz

    def sk(part):
        """One ISM per material: the part's colour family and shade name the key."""
        fam = {"leg": "bottom", "pelvis": "bottom", "arm": "top", "torso": "top", "hand": "skin", "neck": "skin",
               "head": "skin", "hair": "hair"}.get(part)
        return "people_shoe" if fam is None else "people_%s%d" % (fam, ids[fam])

    if pose == "sit":
        base = SEAT_Z + 0.2
        for side in (1, -1):
            hip, knee, ankle = w(-2.0, side * 9.5, base + 8.0), w(40.0, side * 10.5, base + 8.0), w(44.0, side * 11.0,
                                                                                                   7.5)
            rod(B, sk("leg"), bottom, hip, knee, 7.4 * k)
            rod(B, sk("leg"), bottom, knee, ankle, 5.3 * k)
            fx, fy, _ = w(48.0, side * 11.0, 0.0)
            B.add(sk("shoe"), CUBE, M["shoe"], xform(fx, fy, z0 + 4.2, yaw, 0.25 * k, 0.095 * k, 0.08))
            sh, el, ha = w(-3.0, side * 19.0, base + 55.0), w(6.0, side * 22.0, base + 33.0), w(24.0, side * 15.0,
                                                                                               base + 19.0)
            rod(B, sk("arm"), top, sh, el, 4.6 * k)
            rod(B, sk("arm"), top, el, ha, 3.9 * k)
            blob(B, sk("hand"), skin, ha[0], ha[1], ha[2], 4.3 * k, 4.3 * k, 4.3 * k)
        p = w(-4.0, 0.0, base + 10.0)
        blob(B, sk("pelvis"), bottom, p[0], p[1], p[2], 12.0 * k, 17.0 * k, 11.0 * k, yaw)
        t = w(-3.0, 0.0, base + 10.0 + 30.0 * k)
        blob(B, sk("torso"), top, t[0], t[1], t[2], 11.5 * k, 18.5 * k, 28.0 * k, yaw)
        neck_lo, head_z = base + 10.0 + 54.0 * k, base + 10.0 + 72.0 * k
        hx = -2.0
    else:
        stride = rng.uniform(-13.0, 13.0) if pose == "walk" else rng.uniform(-3.0, 3.0)
        for side in (1, -1):
            fx = side * stride
            hip, ankle = w(0.0, side * 9.0, 88.0 * k), w(fx, side * 10.0, 7.5)
            knee = ((hip[0] + ankle[0]) / 2, (hip[1] + ankle[1]) / 2, z0 + 48.0 * k)
            kx, ky = to_world(knee[0], knee[1], yaw, 2.0, 0.0)
            knee = (kx, ky, knee[2])
            rod(B, sk("leg"), bottom, hip, knee, 7.2 * k)
            rod(B, sk("leg"), bottom, knee, ankle, 5.2 * k)
            sx, sy, _ = w(fx + 5.0, side * 10.0, 0.0)
            B.add(sk("shoe"), CUBE, M["shoe"], xform(sx, sy, z0 + 4.2, yaw, 0.25 * k, 0.095 * k, 0.08))
            swing = -fx * 0.8
            sh, el, ha = w(0.0, side * 19.0, 139.0 * k), w(swing * 0.5, side * 21.0, 112.0 * k), w(swing, side * 21.5,
                                                                                                  86.0 * k)
            rod(B, sk("arm"), top, sh, el, 4.6 * k)
            rod(B, sk("arm"), top, el, ha, 3.9 * k)
            blob(B, sk("hand"), skin, ha[0], ha[1], ha[2], 4.3 * k, 4.3 * k, 4.3 * k)
        p = w(0.0, 0.0, 92.0 * k)
        blob(B, sk("pelvis"), bottom, p[0], p[1], p[2], 11.0 * k, 17.0 * k, 11.0 * k, yaw)
        t = w(0.0, 0.0, 118.0 * k)
        blob(B, sk("torso"), top, t[0], t[1], t[2], 11.5 * k, 18.5 * k, 29.0 * k, yaw)
        neck_lo, head_z = 144.0 * k, 163.0 * k
        hx = 0.0
    n0, n1 = w(hx, 0.0, neck_lo), w(hx, 0.0, neck_lo + 9.0 * k)
    rod(B, sk("neck"), skin, n0, n1, 5.0 * k)
    h = w(hx + 1.0, 0.0, head_z)
    blob(B, sk("head"), skin, h[0], h[1], h[2], 10.0 * k, 8.6 * k, 11.5 * k, yaw)
    hh = w(hx - 1.2, 0.0, head_z + 5.0 * k)
    blob(B, sk("hair"), hair, hh[0], hh[1], hh[2], 10.4 * k, 9.2 * k, 7.6 * k, yaw)
    if long_hair:
        hb = w(hx - 6.0, 0.0, head_z - 7.0 * k)
        blob(B, sk("hair"), hair, hb[0], hb[1], hb[2], 5.5 * k, 9.0 * k, 11.0 * k, yaw)
    stat("people")


def walkers(B, M, segs, lines, blocked, openings, stubs, rng):
    """People strolling the straight legs, a few in pairs, and one or two at the stubs' ends looking out."""
    total = segs[-1]["s1"]
    for ln in lines:
        if ln["len"] < 900.0:
            continue
        s, s_end = ln["s0"] + 300.0, ln["s0"] + ln["len"] - 300.0
        while s < s_end:
            x, y, yaw, sg = point_at(segs, total, s)
            near_open = any(abs(s - s_c) < OPEN_HW + 150.0 for _side, s_c in openings)
            if sg["i"] not in blocked and not near_open and rng.random() < 0.6:
                facing = yaw if rng.random() < 0.5 else yaw + 180.0
                v = rng.uniform(-120.0, 120.0)
                pose = "walk" if rng.random() < 0.75 else "stand"
                if rng.random() < 0.3 and abs(v) < 85.0:
                    for dv in (-34.0, 34.0):
                        px, py = to_world(x, y, yaw, 0.0, v + dv)
                        person(B, M, px, py, F, facing, pose, rng)
                else:
                    px, py = to_world(x, y, yaw, 0.0, v)
                    person(B, M, px, py, F, facing, pose, rng)
            s += rng.uniform(550.0, 1000.0)
    for st in stubs:
        if rng.random() < 0.6 and st["u_end"] - FLOOR_V > 260.0:
            px, py = to_world(st["x"], st["y"], st["yaw"], st["u_end"] - 110.0, rng.uniform(-80.0, 80.0))
            person(B, M, px, py, F, st["yaw"], "stand", rng)


# ------------------------------------------------------------------ run
def run():
    gone = [a for a in EAS.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        EAS.destroy_actor(a)
    log("removed %d ncwx_ actors from an earlier run" % len(gone))
    W = read_plan()
    M = load_materials()
    CL = CC.Clearance(P, log=log, allow_water=True)
    _IGNORE[:] = own_and_hidden()
    rng = random.Random(SEED)
    B = Batch()

    segs, total, lines = loop_path()
    log("loop: %d pieces, %.1f m round; floor top z %.1f (job 43 terraces %.1f); avenue legs x %.0f / %.0f, canal "
        "legs y %.0f / %.0f; corners %s" % (len(segs), total / 100.0, F, TERRACE_Z, LUMEN_W, LUMEN_E, CANAL_S, CANAL_N,
                                            ", ".join("(%.0f, %.0f) r %.1f m" % (x, y, r / 100.0) for x, y, r in ROUTE)))
    ref = CL.ground(LUMEN_E, -5000.0, W["walk_z"] + 150.0)
    if ref is not None:
        log("sidewalk under the east avenue leg measured at z %.1f (plan %.1f): deck %.1f m over it"
            % (ref, W["walk_z"], (F - ref) / 100.0))

    # 1. which tube pieces are clear
    blocked = set()
    for sg in segs:
        x0, x1, y0, y1 = box_of(sg["p0"][0], sg["p0"][1], sg["yaw"], 0.0, sg["len"], -TUBE_HALF, TUBE_HALF)
        why = CL.blocked_by(x0, x1, y0, y1, F + BOTTOM - 1.0, F + TUBE_TOP + 10.0, margin=15.0)
        if why:
            blocked.add(sg["i"])
            log("PC: tube piece %d (%s leg, s %.0f) blocked by %s: left out behind end screens"
                % (sg["i"], sg["leg"], sg["s0"], why))
    stat("tube_pieces", len(segs) - len(blocked))

    # 2. the stubs (decided first, so the loop's walls open for them)
    globe = globe_centre()
    if globe is None:
        log("globe: no nglx_ actor about %.0f m across in the level (job 69 not run?): the globe stub aims at the "
            "globe block's planned plaza" % (DP.NEON_GLOBE_D / 100.0))
    gx, gy = globe if globe else GLOBE_PLAN
    near = min(math.hypot(x - gx, y - gy) for sg in segs for x, y in (sg["p0"], sg["p1"])) - TUBE_HALF
    log("globe: the loop passes %.1f m from its centre at the nearest (%.1f m outside its widest ribs)"
        % (near / 100.0, (near - GLOBE_R) / 100.0))
    if near < GLOBE_KEEP:
        log("PC: the loop comes nearer job 69's globe than %.1f m" % (GLOBE_KEEP / 100.0))
    stubs = [st for st in plan_stubs(W, segs, lines, CL, globe)
             if not any(sg["i"] in blocked for sg in segs
                        if sg["s0"] - CUT_STRIP - 12.0 <= st["s"] <= sg["s1"] + CUT_STRIP + 12.0)]
    openings = [(st["side"], st["s"]) for st in stubs]

    # 3. the tube, its ribs and any end screens
    for sg in segs:
        if sg["i"] not in blocked:
            tube_piece(B, M, sg, openings)
    last = -1e9
    for sg in segs:
        if sg["i"] in blocked or sg["s0"] - last < RIB_EVERY - 1.0:
            continue
        prev = segs[sg["i"] - 1]
        if prev["i"] in blocked:
            continue
        dy = (sg["yaw"] - prev["yaw"] + 180.0) % 360.0 - 180.0
        yaw = prev["yaw"] + dy / 2.0
        if any(abs(sg["s0"] - o[1]) <= CUT_WALL + 12.0 for o in openings):
            continue                    # the stub's corner posts frame the loop there
        last = sg["s0"]
        rib(B, M, "tube_rib", sg["p0"][0], sg["p0"][1], yaw, dz=0.5 if (sg["odd"] and prev["odd"]) else 0.0)
        stat("ribs")
    for sg in segs:
        if sg["i"] in blocked:
            continue
        nxt, prev = segs[(sg["i"] + 1) % len(segs)], segs[sg["i"] - 1]
        if nxt["i"] in blocked:
            end_screen(B, M, "tube_end", sg["p0"][0], sg["p0"][1], sg["yaw"], sg["len"])
        if prev["i"] in blocked:
            end_screen(B, M, "tube_end", sg["p1"][0], sg["p1"][1], sg["yaw"] + 180.0, sg["len"])
    for st in stubs:
        build_stub(B, M, st)
        ex, ey = to_world(st["x"], st["y"], st["yaw"], st["u_end"], 0.0)
        log("STUB %s (%s): leaves the loop at (%.0f, %.0f) heading %.0f deg; ends at (%.0f, %.0f) (landing %.0f, %.0f), "
            "floor top z %.1f; %s%s" % (st["name"], st["what"], st["x"], st["y"], st["yaw"] % 360.0, ex, ey,
                                        st["land"][0], st["land"][1], F, st["note"],
                                        "; PC: line the terrace (or the globe's bridge) up with this end, then delete "
                                        "ncwx_stub_%s_screen*" % st["name"] if st["screen"] else ""))

    # 4. columns
    cols = plan_columns(W, CL, segs, total, blocked)
    for i, c in enumerate(cols):
        column(B, M, c, "loop%02d" % i)
        CL.claim(c[0] - BOW - 50.0, c[0] + BOW + 50.0, c[1] - BOW - 50.0, c[1] + BOW + 50.0, c[3], F + BOTTOM)

    # 5. benches, people, lights
    benches(B, M, segs, blocked, rng, PEOPLE)
    if PEOPLE:
        walkers(B, M, segs, lines, blocked, openings, stubs, rng)
    else:
        log("people left out (NCWX_PEOPLE=0)")

    # claim what we built, so a later piece in this run never lands in it
    for sg in segs:
        if sg["i"] not in blocked:
            x0, x1, y0, y1 = box_of(sg["p0"][0], sg["p0"][1], sg["yaw"], 0.0, sg["len"], -TUBE_HALF, TUBE_HALF)
            CL.claim(x0, x1, y0, y1, F + BOTTOM, F + TUBE_TOP)
    for st in stubs:
        b = box_of(st["x"], st["y"], st["yaw"], OPEN_HW, st["u_end"], -TUBE_HALF, TUBE_HALF)
        CL.claim(b[0], b[1], b[2], b[3], F + BOTTOM, F + TUBE_TOP)

    B.flush()
    log("built: %s; %d shadowless lights; %d spots skipped by the clearance scan"
        % (", ".join("%s %d" % kv for kv in sorted(STATS.items())), LIGHTS[0], CL.skipped))


def main():
    try:
        run()
    except Exception:  # noqa: BLE001
        log("ERROR\n" + traceback.format_exc())
    finally:
        with open(LOG_PATH, "w", encoding="utf-8") as f:
            f.write("\n".join(L) + "\n")


main()
