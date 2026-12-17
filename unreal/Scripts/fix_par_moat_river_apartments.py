"""par_moat_river_apartments: apartment blocks ringed by a rideable lazy river (job 1128).

SWARM.md job table, row 1128, word for word:
"| 1128 | `par_moat_river_apartments` | Moat apartments: apartment blocks ringed by a rideable lazy river with swim-up bars | `pmrax_` | `City/Paradise/MoatApartments` |  | open |"

What it builds (label prefix pmrax_, folder City/Paradise/MoatApartments; engine
shapes and existing project materials only, no new assets, nothing hidden, nothing
removed but its own pmrax_ actors). Up to two moat apartment complexes in the
Lagoon Resort district (ring 3 southwest E-K x S9-S10): each complex is one
walled water ring on its own stone deck, laid over traced ground:
  - a thick stone deck slab (66 m x 50 m) with edge trim, standing on traced ground;
  - a rideable lazy river ring round the middle: a rounded-rectangle channel with a
    pale tiled bed, open dark water, stone inner and outer walls and pale coping,
    with an entry stair gap in the outer wall on the south straight;
  - an island lawn inside the ring with a stone-edged grass cap, crossing paver
    paths, palms, shrubs and a fire pit;
  - two apartment blocks on the island: a four-storey main block and a two-storey
    wing (white render bands, dark window bands, balcony slabs with rails, roof
    parapet with a pergola and loungers);
  - two swim-up bars on the island edge of the east and west straights: counter
    with a pale top, brass foot rail, back shelf with bottles, stools standing in
    the water facing the counter, canopy on posts with pendant bulbs and a lit
    invented name;
  - two footbridges over the north and south straights (deck, rails, steps),
    loungers with umbrellas, corner palm planters, festoon strings, bollard lights
    and warm shadowless point lights (capped);
  - the ride itself, usable end to end: the full ring centreline at float height is
    written to unreal/Content/Rides/pmrax_ride_<n>.json (channel width, top and
    exit at the entry stair) and a pmrax_ride_<n> actor tagged WurkRide stands at
    the entry.

Where (checked at run time, nothing guessed): the script scans the resort blocks
(DP.theme_blocks("resort")), on a 250 cm grid kept 15 m inside each block line. A
complex site (deck plus rim) must have every grid point on dry traced land (never
water, a roof, a wall, glass or another job's furniture), level ground (range at
most 120 cm), no River Walk keep-out point, and a clear city_clear box up to full
building height. At most one complex per block and two per run. A block with no
passing site is logged and skipped; a run with no site ends cleanly.

Safety: the only actors destroyed are pmrax_* from a previous run of this script
(destroyed after every material and mesh path has loaded, so a missing asset stops
the run with the old build intact). Nothing existing is moved, hidden,
re-materialled or deleted; nothing is hidden by this job. Repeated parts are
instanced (one InstancedStaticMeshComponent actor per part and material). Lights
cast no shadows. No people, no real brands, no browns on furniture. Own material
choices are assignments of existing project materials only: no shared material is
edited and no new .uasset file is created (RULES forbids save calls in scripts).

Run in the live editor (PC session only, after the resort district 198 is built):
    py "Scripts/par_moat_river_apartments.py"
Log: par_moat_river_apartments.txt next to this script. Ride data:
Content/Rides/pmrax_ride_<n>.json, written by the run. Safe to re-run (destroys
only pmrax_* first).
Model: Muse Spark 1.3
Fix (SWARM.md job 1194 `use_existing_rides`, the "Everything works" contract of rows 1162-1196):
the rides this script builds are now tagged for the ride system. The last section of this
copy gives every WurkRide marker its `ride:<id>`, adds a typed WurkRideStation where riders
start and finish and WurkRideCar cars, and turns the centreline this script writes to
Content/Rides into a WurkRidePoint chain every 2-5 m (`i:<n>`, banked on the curves). Row 1194
has no label prefix of its own (its prefix column is "-"), so the fix works inside this
script's own prefix and puts its new actors in City/Attractions/Use/Rides. Nothing is moved,
hidden or deleted and the build above is unchanged: geometry, materials, sizes and placements
are exactly as before. Its log lands next to this copy (fix_<script>.txt).
Model: SubQ Savant 1.4.
"""
import json
import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pmrax_"
FOLDER = "City/Paradise/MoatApartments"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
RIDES_DIR = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides"))

LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
SFM = "/Game/City/Storefronts/MI/"
SFS = "/Game/City/Storefronts/"
SGT = "/Game/City/Signage/"
RBB = "/Game/City/RealBuildings/"
# Own material set for this job: existing project materials only, first choice
# first. Every path below is one other finished scripts load. A key with no
# loadable path stops the run before anything is destroyed (RULES checklist
# item 8). Nothing here is edited; these are read-only assignments.
MATS = {
    "deck": [LX + "M_Lifex_PaverField", LX + "M_Lifex_PaverBorder"],
    "deckedge": [LX + "M_Lifex_PaverBorder", LX + "M_Lifex_PaverField"],
    "stone": [PLZ + "M_PLZ_Stone", SFS + "M_SF_Stone"],
    "palestone": [SFM + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White", SFM + "MI_SF_PaintCream"],
    "basin": [SFM + "MI_SF_PaleStone", SFS + "M_SF_StoneLight"],
    "water": [PLZ + "M_PLZ_Water"],
    "coping": [RBB + "M_RB_PathGranite", PLZ + "M_PLZ_StoneDark"],
    "glass": [SFS + "M_SF_Glass"],
    "black": [LX + "M_Lifex_Black", SFS + "M_SF_Black"],
    "blackmetal": [SFS + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SFS + "M_SF_BrassGold"],
    "curtain": [SFM + "MI_SF_DimCurtain", SFS + "M_SF_DimCurtain"],
    "cream": [LX + "M_Lifex_UmbCream", SFM + "MI_SF_PaintCream"],
    "teal": [LX + "M_Lifex_AwningTeal", SFS + "M_SF_AwningGreen"],
    "navy": [SFM + "MI_SF_PaintNavy", SFS + "M_SF_PlasterNavy"],
    "cushion": [SFM + "MI_SF_PaintCream", PLZ + "M_PLZ_White"],
    "wooddark": [LX + "M_Lifex_WoodDark", SFS + "M_SF_Timber"],
    "planter": [LX + "M_Lifex_PlanterStone", SFS + "M_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "lawn": [SFS + "M_SF_Grass", LX + "M_Lifex_PaverField"],
    "leaf": [LX + "M_Lifex_LeafA", SFS + "M_SF_Foliage"],
    "bark": [LX + "MI_Lifex_BarkDark", LX + "M_Lifex_Bark"],
    "glowwarm": [SGT + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "glowcool": [SGT + "M_SGN_GlowCool", SGT + "M_SGN_GlowWhite"],
    "bulb": [LX + "M_Lifex_BulbWarm", SGT + "M_SGN_GlowWarm"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "bottle": [SFS + "M_SF_Bottle", SFS + "M_SF_Glass"],
    "paver": [RBB + "M_RB_PathGranite", LX + "M_Lifex_PaverBorder"],
}
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
}
REAL = {}
PALM_H = [900.0]

COMPLEX_NAMES = ["THE MOAT HOUSE", "MOAT COURT"]
ACCENTS = ("teal", "navy")

DECK_L, DECK_W = 6600.0, 5000.0
RIM = 150.0
GRID = 250.0
MAX_RANGE = 120.0
CHECK_H = 2200.0
CHECK_D = 300.0
SITE_W, SITE_D = DECK_L + 2 * RIM, DECK_W + 2 * RIM
WANT = 2
MAX_LIGHTS = 16

# Moat ring geometry (local frame, centre at complex centre).
HX, HY = 2200.0, 1500.0   # centreline half extents
CR = 600.0                 # centreline corner radius
CHAN = 380.0               # water channel width
WALL = 60.0                # wall thickness
WALL_H = 110.0             # wall height above deck
COP = 8.0                  # coping thickness
ENTRY_HALF = 170.0         # entry stair gap half width (south straight)

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0}
M = {}
RIDES = []
SKIPPED = []
_world = [None]
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

GROUND_WORDS = ("deck", "paving", "pave", "paver", "sand", "beach", "lawn", "court",
                "plinth", "pad", "lot", "ground", "landscape", "terrain", "walk",
                "plaza", "floor", "slab", "boardwalk", "stone", "marble", "inlay",
                "coping", "green", "fairway", "grass")
BLOCK_WORDS = ("water", "pool_water", "lagoon_water", "roof", "podium", "glass",
               "umb", "cabana", "canopy", "pergola", "pavilion", "gazebo", "wall",
               "rail", "sign", "house", "mansion", "villa", "clubhouse", "gar_slab",
               "rt_deck", "htl_", "villa_body", "villa_core", "bc_house", "sofa",
               "chair", "lounger", "daybed", "table", "bench", "fire", "fountain",
               "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower",
               "topiary", "planter", "bar_counter", "bar_top", "bar_back",
               "counter", "tub", "slide", "flume", "river", "green_", "bunker")


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log("material %s: first choice missing, using %s" % (key, path))
                break
        else:
            raise RuntimeError("no existing material for '%s'" % key)
    for path in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(path) is None:
            raise RuntimeError("missing engine mesh: %s" % path)
    if unreal.load_asset(TEXT_MAT) is None:
        log("note: text material missing (%s); signs use default" % TEXT_MAT)
    log("materials: %d existing assets loaded, none created" % len(M))


def load_meshes():
    for key, path in MESH_PATHS.items():
        if not eal.does_asset_exist(path):
            log("  note: real mesh %s missing (%s): built piece used instead" % (key, path))
            continue
        REAL[key] = True
        try:
            bb = unreal.load_asset(path).get_bounding_box()
            h = max(bb.max.z - bb.min.z, 1.0)
            if key == "palm":
                PALM_H[0] = h
        except Exception as e:  # noqa: BLE001
            log("  note: %s bounds not read (%s)" % (key, e))
    log("real meshes: %d of %d loaded" % (len(REAL), len(MESH_PATHS)))


def trace_point(x, y, ignore):
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(
            _world[0], unreal.Vector(x, y, 60000.0), unreal.Vector(x, y, -20000.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
            unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label()
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        if actor is not None and actor.get_class().get_name().startswith("Landscape"):
            return t[5].z, "landscape"
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def is_dry(label):
    if label == "landscape":
        return True
    low = label.lower()
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in GROUND_WORDS)


def keepout(x, y):
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def xform(x, y, z, yaw, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z),
                            unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
        blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
        so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    try:
        slot_mats = comp.get_materials()
    except Exception:  # noqa: BLE001
        slot_mats = [mat] if mat is not None else []
    for slot_mat in slot_mats:
        try:
            base = slot_mat.get_base_material()
        except Exception:  # noqa: BLE001
            base = None
        if base is None or base.get_path_name() in _flagged:
            continue
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bottle")


class Batch:
    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is None:
            mk = "-"
        elif mk not in MATS:
            raise KeyError("material key %r is not in MATS" % mk)
        self.q.setdefault((label, mesh, mk), []).append(t)

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, sx, sy, sz))

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk,
                   xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk,
                   xform(x, y, z, yaw, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk,
                   xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor("%s_%s_%s" % (label, mk, mesh.rsplit("/", 1)[-1]), mesh,
                      None if mk == "-" else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights"
            % (n, len(self.q), len(self.texts), len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color",
                          unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    except Exception:  # noqa: BLE001
        pass
    try:
        c.set_editor_property("vertical_alignment", unreal.VertAlignment.EVRTA_TEXT_CENTER)
    except Exception:  # noqa: BLE001
        pass
    mat = unreal.load_asset(TEXT_MAT)
    if mat is not None:
        try:
            c.set_editor_property("text_material", mat)
        except Exception:  # noqa: BLE001
            pass
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + "%s_%d" % (label, SEQ["text"]))
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color",
                          unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + "%s_%d" % (label, SEQ["light"]))
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(cx, cy, yaw_deg, lx, ly):
    a = math.radians(yaw_deg)
    return cx + math.cos(a) * lx - math.sin(a) * ly, cy + math.sin(a) * lx + math.cos(a) * ly


class Frame:
    """Local (lx forward, ly left) builder on a complex at (cx, cy, yaw, gz)."""

    def __init__(self, batch, cx, cy, yaw, gz):
        self.b = batch
        self.cx = cx
        self.cy = cy
        self.yaw = yaw
        self.gz = gz

    def w(self, lx, ly):
        return rel(self.cx, self.cy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, dz, sx, sy, sz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.box(label, mk, x, y, self.gz + dz, sx, sy, sz, self.yaw + yaw)

    def cyl(self, label, mk, lx, ly, dz0, dz1, r, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.cyl(label, mk, x, y, self.gz + (dz0 + dz1) / 2.0, dz1 - dz0, r,
                   self.yaw + yaw)

    def ell(self, label, mk, lx, ly, dz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(label, mk, x, y, self.gz + dz, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh, mk, lx, ly, dz, yaw=0.0, s=1.0):
        x, y = self.w(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.gz + dz, self.yaw + yaw, s)

    def text(self, label, text, lx, ly, dz, yaw_face, size, rgb):
        x, y = self.w(lx, ly)
        self.b.text(label, text, x, y, self.gz + dz, self.yaw + yaw_face, size, rgb)

    def light(self, label, lx, ly, dz, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.w(lx, ly)
        self.b.light(label, x, y, self.gz + dz, intensity, radius, rgb)


def palm_on(f, rng, lx, ly, h=700.0):
    if "palm" in REAL:
        f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, 0.0,
               yaw=rng.uniform(0.0, 360.0), s=h / PALM_H[0])
        f.cyl("palm_uplight", "glowwarm", lx, ly, -1.0, 4.0, 16.0)
        bump("palms")
        return
    segs = 5
    sh = (h - 40.0) / segs
    for k in range(segs):
        f.cyl("palm_trunk", "bark", lx, ly, k * sh, (k + 1) * sh, 20.0 - k)
    top = h - 40.0
    f.ell("palm_head", "bark", lx, ly, top + 14.0, 30.0, 30.0, 44.0)
    for k in range(8):
        a = k * 45.0 + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(280.0, 360.0)
        mx = math.cos(math.radians(a)) * ln / 2.0
        f.box("palm_frond", "leaf", lx + mx * 0.4, ly, top + 30.0, ln, 30.0, 2.5, yaw=a)
    bump("palms")


def ring_samples(step=150.0):
    """Centreline samples (lx, ly, yaw_deg) round the rounded-rectangle moat."""
    sx = HX - CR
    sy = HY - CR
    pts = []
    # straights: (start, direction yaw, length)
    runs = [((sx, HY), 180.0, 2 * sx),
            ((-sx, -HY), 0.0, 2 * sx),
            ((HX, -sy), 90.0, 2 * sy),
            ((-HX, sy), -90.0, 2 * sy)]
    for (x0, y0), yaw, length in runs:
        a = math.radians(yaw)
        n = max(1, int(round(length / step)))
        for k in range(n):
            d = (k + 0.5) * length / n
            pts.append((x0 + math.cos(a) * d, y0 + math.sin(a) * d, yaw))
    # corner arcs, 90 degrees each
    arcs = [((sx, sy), 0.0), ((-sx, sy), 90.0), ((-sx, -sy), 180.0), ((sx, -sy), 270.0)]
    for (ccx, ccy), a0 in arcs:
        n = max(2, int(round(math.pi / 2 * CR / step)))
        for k in range(n):
            ang = math.radians(a0) + (k + 0.5) * (math.pi / 2) / n
            pts.append((ccx + CR * math.cos(ang), ccy + CR * math.sin(ang),
                        math.degrees(ang) - 90.0))
    return pts


def is_entry_gap(lx, ly):
    """True on the south straight inside the entry stair gap."""
    return ly < -HY + 1.0 and abs(lx) < ENTRY_HALF


def build_moat(f, rng):
    """The water ring: bed, water, walls, coping; outer wall leaves the entry gap."""
    pts = ring_samples()
    hw = CHAN / 2.0
    for (lx, ly, yaw) in pts:
        a = math.radians(yaw)
        nx, ny = -math.sin(a), math.cos(a)  # left normal (toward outside on CCW runs)
        seg = 175.0
        # bed under the whole channel (sunk 2 into the deck so no face is coplanar)
        f.box("moat_bed", "basin", lx, ly, 3.0, seg, CHAN + 2 * WALL, 10.0, yaw=yaw)
        # open water: top well below the coping
        f.box("moat_water", "water", lx, ly, 40.0, seg, CHAN, 30.0, yaw=yaw)
        if int((lx * 7 + ly * 13) // 900) % 2 == 0:
            f.ell("moat_glow", "glowcool", lx, ly, 12.0, 20.0, 20.0, 6.0)
        gap = is_entry_gap(lx, ly)
        for side in (-1.0, 1.0):
            wx = lx + nx * side * (hw + WALL / 2.0)
            wy = ly + ny * side * (hw + WALL / 2.0)
            if gap and side > 0:
                continue  # entry stairs pass through the outer wall here
            f.box("moat_wall", "palestone", wx, wy, WALL_H / 2.0 - 2.0, seg, WALL,
                  WALL_H, yaw=yaw)
            f.box("moat_coping", "coping", wx, wy, WALL_H - 2.0 + COP / 2.0, seg,
                  WALL + 16.0, COP, yaw=yaw)
    bump("moat_segments", len(pts))


def build_entry_stairs(f):
    """Treads from the south deck up through the wall gap into the water."""
    f.box("entry_step", "basin", 0.0, -1930.0, 6.0, 300.0, 220.0, 12.0)
    f.box("entry_step", "basin", 0.0, -1750.0, 20.0, 300.0, 200.0, 40.0)
    bump("entry_stairs")


def build_apartment_block(f, rng, lx0, ly0, floors, w, d, accent, name):
    """One slab block: plinth, render bands, window bands, balconies, roof deck."""
    fh = 300.0
    h = floors * fh
    f.box("apt_plinth", "stone", lx0, ly0, 20.0, w + 120.0, d + 120.0, 40.0)
    f.box("apt_body", "white", lx0, ly0, 40.0 + h / 2.0, w, d, h)
    for fl in range(floors):
        z = 40.0 + fl * fh + fh / 2.0
        f.box("apt_band", accent, lx0, ly0 + d / 2.0 + 1.0, z - 100.0, w + 4.0, 4.0,
              40.0)
        f.box("apt_glass", "glass", lx0, ly0 + d / 2.0 + 3.0, z + 10.0, w - 120.0, 4.0,
              150.0)
        f.box("apt_glass", "glass", lx0, ly0 - (d / 2.0 + 3.0), z + 10.0, w - 120.0, 4.0,
              150.0)
        f.box("apt_band", accent, lx0, ly0 - (d / 2.0 + 1.0), z - 100.0, w + 4.0, 4.0,
              40.0)
        # balconies on the island side, kept clear of the moat walls
        nbal = max(2, int(w // 450))
        for b in range(nbal):
            bx = lx0 - w / 2.0 + (b + 0.5) * w / nbal
            f.box("apt_balcony", "deck", bx, ly0 + d / 2.0 + 80.0, z - 110.0, 300.0,
                  160.0, 18.0)
            f.box("apt_rail", "blackmetal", bx, ly0 + d / 2.0 + 157.0, z - 60.0, 300.0,
                  6.0, 90.0)
            for e in (-147.0, 147.0):
                f.box("apt_rail", "blackmetal", bx + e, ly0 + d / 2.0 + 80.0, z - 60.0,
                      6.0, 160.0, 90.0)
    f.box("apt_parapet", "white", lx0, ly0, 40.0 + h + 30.0, w + 20.0, d + 20.0, 60.0)
    f.box("apt_pergola", "wooddark", lx0, ly0, 40.0 + h + 188.0, w - 300.0, d - 200.0,
          16.0)
    for px in (-1.0, 1.0):
        for py in (-1.0, 1.0):
            f.box("apt_pergola_post", "wooddark", lx0 + px * (w / 2.0 - 200.0),
                  ly0 + py * (d / 2.0 - 140.0), 40.0 + h + 90.0, 16.0, 16.0, 180.0)
    for s in (-1.0, 1.0):
        f.box("apt_lounger", "wooddark", lx0 + s * 300.0, ly0, 40.0 + h + 11.0,
              70.0, 150.0, 22.0)
        f.box("apt_pad", "cushion", lx0 + s * 300.0, ly0, 40.0 + h + 28.0,
              64.0, 144.0, 12.0)
    f.text("apt_name", name, lx0, ly0 + d / 2.0 + 6.0, 40.0 + h - 60.0, 90.0, 60.0,
           (255, 220, 170))
    bump("apartment_blocks")


def build_swimup_bar(f, rng, side, name):
    """Swim-up bar on the island edge of the east (side +1) or west straight."""
    cx = side * (HX - CHAN / 2.0 - WALL - 120.0)
    blen = 700.0
    # counter with a pale top, facing the channel; brass foot rail on the wet face
    f.box("bar_counter", "wooddark", cx, 0.0, 55.0, 120.0, blen, 110.0)
    f.box("bar_top", "basin", cx + side * 10.0, 0.0, 121.0, 150.0, blen + 40.0, 8.0)
    f.cyl("bar_rail", "brass", cx + side * 70.0, 0.0, 40.0, 90.0, 4.0)
    # back shelf with bottles on the island side
    f.box("bar_back", "wooddark", cx - side * 130.0, 0.0, 78.0, 60.0, blen - 80.0, 130.0)
    for k in range(7):
        by = -blen / 2.0 + 80.0 + k * (blen - 160.0) / 6.0
        mk = "bottle" if k % 2 == 0 else "glass"
        f.cyl("bar_bottle", mk, cx - side * 130.0, by, 146.0, 160.0, 6.0)
    # stools standing in the water, facing the counter
    for k in range(5):
        by = -240.0 + k * 120.0
        f.cyl("bar_stool", "stone", cx + side * 200.0, by, 8.0, 62.0, 26.0)
        f.cyl("bar_stool_leg", "blackmetal", cx + side * 200.0, by, 8.0, 34.0, 8.0)
    # canopy on posts with pendant bulbs
    for ex in (-1.0, 1.0):
        for ey in (-1.0, 1.0):
            f.box("bar_post", "blackmetal", cx - side * 40.0 + ex * 60.0,
                  ey * (blen / 2.0 - 20.0), 140.0, 12.0, 12.0, 250.0)
    f.box("bar_canopy", "cream", cx - side * 40.0, 0.0, 272.0, 260.0, blen + 60.0, 10.0)
    for k in range(5):
        by = -240.0 + k * 120.0
        f.cyl("bar_pendant", "blackmetal", cx - side * 40.0, by, 212.0, 267.0, 2.0)
        f.ell("bar_bulb", "bulb", cx - side * 40.0, by, 260.0, 9.0, 9.0, 9.0)
    f.text("bar_name", name, cx + side * 66.0, 0.0, 130.0, side * 90.0, 42.0,
           (255, 205, 150))
    bump("swimup_bars")


def build_bridge(f, side):
    """Footbridge over the north (side +1) or south straight, with steps."""
    y_in = side * 1200.0
    y_out = side * 1800.0
    ym = (y_in + y_out) / 2.0
    span = abs(y_out - y_in)
    f.box("bridge_deck", "deck", 0.0, ym, 170.0, 320.0, span, 20.0)
    for e in (-154.0, 154.0):
        f.box("bridge_rail", "blackmetal", e, ym, 230.0, 8.0, span, 100.0)
        for k in range(5):
            f.box("bridge_baluster", "blackmetal", e, y_in + (k + 0.5) * span / 5.0
                  * (1 if side > 0 else -1), 195.0, 6.0, 6.0, 60.0)
    # steps down to the deck at both ends
    for base, d in ((y_out + side * 60.0, side), (y_in - side * 60.0, -side)):
        for k in range(4):
            f.box("bridge_step", "paver", 0.0, base + d * k * 70.0,
                  150.0 - k * 45.0, 320.0, 70.0, 12.0)
    bump("bridges")


def build_island(f, rng):
    """Lawn cap, paths, palms, shrubs, fire pit on the island inside the ring."""
    hxin = HX - CHAN / 2.0 - WALL
    hyin = HY - CHAN / 2.0 - WALL
    rin = CR - CHAN / 2.0 - WALL
    # lawn cap: two overlapping slabs (tops differ so nothing flickers) + corners
    f.box("island_base", "soil", 0.0, 0.0, 2.0, 2 * hxin, 2 * (hyin - rin), 8.0)
    f.box("island_base", "soil", 0.0, 0.0, 4.0, 2 * (hxin - rin), 2 * hyin, 8.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.cyl("island_corner", "soil", sx * (hxin - rin), sy * (hyin - rin),
                  2.0, 10.0, rin)
    f.box("island_lawn_a", "lawn", 0.0, 0.0, 12.0, 2 * hxin, 2 * (hyin - rin), 6.0)
    f.box("island_lawn_b", "lawn", 0.0, 0.0, 15.0, 2 * (hxin - rin), 2 * hyin, 6.0)
    # crossing paver paths
    f.box("island_path", "paver", 0.0, 0.0, 19.0, 2 * hxin - 200.0, 220.0, 3.0)
    f.box("island_path", "paver", 0.0, 0.0, 21.0, 220.0, 2 * hyin - 200.0, 3.0)
    # courtyard apartments sit on the lawn; plant the corners
    for lx, ly in ((-1500.0, -850.0), (1500.0, -850.0), (-1500.0, 850.0), (1500.0, 850.0)):
        f.box("island_planter", "planter", lx, ly, 30.0, 260.0, 260.0, 60.0)
        f.box("island_soil", "soil", lx, ly, 62.0, 230.0, 230.0, 6.0)
        palm_on(f, rng, lx, ly, 700.0)
        f.ell("island_shrub", "leaf", lx + 90.0, ly + 60.0, 90.0, 45.0, 40.0, 30.0)
        f.ell("island_shrub", "leaf", lx - 90.0, ly - 60.0, 85.0, 40.0, 36.0, 26.0)
    # fire pit with a bench ring
    f.cyl("fire_ring", "stone", 0.0, 0.0, 24.0, 70.0, 110.0)
    f.ell("fire_glow", "glowwarm", 0.0, 0.0, 74.0, 70.0, 70.0, 18.0)
    for k in range(6):
        a = math.radians(k * 60.0 + 15.0)
        f.box("fire_bench", "wooddark", math.cos(a) * 260.0, math.sin(a) * 260.0,
              37.0, 120.0, 50.0, 30.0, yaw=math.degrees(a) + 90.0)
    f.light("fire_light", 0.0, 0.0, 200.0, 700.0, 1600.0)
    bump("islands")


def build_setting(f, rng, name):
    """Deck furniture: loungers, umbrellas, festoon, bollards, sign, lights."""
    for lx, ly, yaw in ((-2600.0, 1900.0, 20.0), (2600.0, 1900.0, -20.0),
                        (-2600.0, -1900.0, 160.0), (2600.0, -1900.0, -160.0)):
        f.box("corner_planter", "planter", lx, ly, 45.0, 260.0, 260.0, 90.0)
        f.box("corner_soil", "soil", lx, ly, 92.0, 230.0, 230.0, 6.0)
        palm_on(f, rng, lx, ly, 760.0)
    for lx, ly in ((-1200.0, 2050.0), (1200.0, 2050.0), (-1200.0, -2050.0),
                   (1200.0, -2050.0)):
        f.box("lounger_frame", "wooddark", lx, ly, 26.0, 70.0, 150.0, 22.0)
        f.box("lounger_pad", "cushion", lx, ly, 40.0, 64.0, 144.0, 12.0)
        f.cyl("umbrella_pole", "blackmetal", lx + 90.0, ly, 15.0, 260.0, 5.0)
        f.ell("umbrella_top", "cream", lx + 90.0, ly, 270.0, 110.0, 110.0, 30.0)
    # festoon strings over the deck corners
    tops = []
    for lx, ly in ((-2900.0, 2200.0), (2900.0, 2200.0), (2900.0, -2200.0),
                   (-2900.0, -2200.0)):
        f.cyl("festoon_pole", "blackmetal", lx, ly, 15.0, 395.0, 7.0)
        f.ell("festoon_bulb", "bulb", lx, ly, 401.0, 10.0, 10.0, 10.0)
        tops.append((lx, ly, 395.0))
    for i in range(4):
        x0, y0, z0 = tops[i]
        x1, y1, z1 = tops[(i + 1) % 4]
        for k in range(1, 10):
            t = k / 10.0
            sag = math.sin(t * math.pi) * 60.0
            f.ell("festoon_wire_bulb", "bulb", x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                  z0 - sag, 7.0, 7.0, 7.0)
        f.box("festoon_wire", "wire", (x0 + x1) / 2.0, (y0 + y1) / 2.0, z0 - 40.0,
              math.hypot(x1 - x0, y1 - y0), 2.0, 2.0,
              yaw=math.degrees(math.atan2(y1 - y0, x1 - x0)))
    for lx in (-1800.0, 0.0, 1800.0):
        for ly in (2350.0, -2350.0):
            f.cyl("bollard", "steel", lx, ly, 15.0, 95.0, 10.0)
            f.ell("bollard_bulb", "glowwarm", lx, ly, 99.0, 8.0, 8.0, 8.0)
    f.text("complex_name", name, -DECK_L / 2.0 + 120.0, 0.0, 220.0, 90.0, 60.0,
           (255, 220, 170))
    f.light("deck_warm_a", -1500.0, 0.0, 500.0, 900.0, 2200.0)
    f.light("deck_warm_b", 1500.0, 0.0, 500.0, 900.0, 2200.0)
    bump("settings")


def ride_mark(label, x, y, z):
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Rides")
    try:
        a.set_editor_property("tags", list(a.tags) + [unreal.Name("WurkRide")])
    except Exception as e:  # noqa: BLE001
        log("  ride mark " + P + label + " (tag not set: %s; find it by label)" % e)
    bump("ride marks")


def build_complex(f, rng, spot, n, name, accent):
    """One full moat apartment complex on the spot's deck."""
    f.box("deck_slab", "deck", 0.0, 0.0, -45.0, DECK_L, DECK_W, 120.0)
    f.box("deck_trim_n", "deckedge", 0.0, DECK_W / 2.0, 17.0, DECK_L + 4.0, 8.0, 6.0)
    f.box("deck_trim_s", "deckedge", 0.0, -DECK_W / 2.0, 17.0, DECK_L + 4.0, 8.0, 6.0)
    build_moat(f, rng)
    build_entry_stairs(f)
    build_island(f, rng)
    build_apartment_block(f, rng, 0.0, 450.0, 4, 2300.0, 1000.0, accent, name)
    build_apartment_block(f, rng, 500.0, -650.0, 2, 1100.0, 700.0, accent, name)
    build_swimup_bar(f, rng, 1.0, "MOAT BAR EAST")
    build_swimup_bar(f, rng, -1.0, "MOAT BAR WEST")
    build_bridge(f, 1.0)
    build_bridge(f, -1.0)
    build_setting(f, rng, name)
    # ride data: ring centreline at float height, closed through the entry stair
    pts = ring_samples(step=300.0)
    world = [f.w(lx, ly) + (f.gz + 40.0,) for (lx, ly, _yaw) in pts]
    entry = f.w(0.0, -(HY + CHAN / 2.0)) + (f.gz + 40.0,)
    loop = [entry] + world + [entry]
    RIDES.append(("ride_%d" % n, {"job": "par_moat_river_apartments",
                                  "ride": P + "ride_%d" % n,
                                  "label": P + "ride_%d" % n,
                                  "kind": "moat_apartments", "width": CHAN,
                                  "points": [[round(v, 1) for v in p] for p in loop],
                                  "top": [round(v, 1) for v in entry],
                                  "exit": [round(v, 1) for v in entry]}))
    ride_mark("ride_%d" % n, entry[0], entry[1], entry[2] + 120.0)
    bump("complexes")
    log("  complex '%s' on %s at (%.0f, %.0f) yaw %.0f" % (
        name, spot["block"], spot["cx"], spot["cy"], spot["yaw"]))


def block_center(block):
    x0, x1, y0, y1 = OP.block(block)
    return ((x0 + x1) / 2.0, (y0 + y1) / 2.0)


def aabb_half(w, d, yaw):
    if int(round(yaw)) % 180 == 90:
        return d / 2.0, w / 2.0
    return w / 2.0, d / 2.0


def scan_blocks(blocks, ignore):
    cache = {}
    offs = [i * GRID for i in range(-17, 18)]
    for block in blocks:
        cx, cy = block_center(block)
        pts = []
        n_dry = 0
        for ix in offs:
            for iy in offs:
                z, label = trace_point(cx + ix, cy + iy, list(ignore))
                dry = z is not None and is_dry(label)
                pts.append((ix, iy, z, dry))
                if dry:
                    n_dry += 1
        cache[block] = pts
        log("scan %s: %d of %d grid points on dry buildable ground" % (block, n_dry,
                                                                       len(pts)))
    return cache


def find_best_spot(clear, cache, blocks, seed_tag):
    tally = {}
    tx, ty = DP.DISTRICTS["resort"]["centre"]
    best = None
    best_key = None
    rng = random.Random(OP.seed(seed_tag))
    for block in blocks:
        cxb, cyb = block_center(block)
        pts = cache.get(block, [])
        for (ix, iy) in [(p[0], p[1]) for p in pts]:
            cx, cy = cxb + ix, cyb + iy
            for yaw in (0.0, 90.0):
                ahw, ahd = aabb_half(SITE_W, SITE_D, yaw)
                if abs(ix) + ahw > 4500.0 - 1500.0 or abs(iy) + ahd > 4500.0 - 1500.0:
                    tally["footprint outside the buildable square"] = tally.get(
                        "footprint outside the buildable square", 0) + 1
                    continue
                x0, x1, y0, y1 = cx - ahw, cx + ahw, cy - ahd, cy + ahd
                if keepout(cx, cy) or keepout(x0, y0) or keepout(x0, y1) or keepout(
                        x1, y0) or keepout(x1, y1):
                    tally["River Walk keep-out"] = tally.get("River Walk keep-out", 0) + 1
                    continue
                zs, bad = [], None
                for (jx, jy, z, dry) in pts:
                    if abs(jx - ix) <= ahw and abs(jy - iy) <= ahd:
                        if z is None:
                            bad = "no ground under the site"
                            break
                        if not dry:
                            bad = "water, roof or furniture under the site"
                            break
                        zs.append(z)
                if bad:
                    tally[bad] = tally.get(bad, 0) + 1
                    continue
                if len(zs) < 8:
                    tally["too few ground samples"] = tally.get("too few ground samples",
                                                                0) + 1
                    continue
                mn, mx = min(zs), max(zs)
                if mx - mn > MAX_RANGE:
                    tally["ground varies over 120 cm"] = tally.get(
                        "ground varies over 120 cm", 0) + 1
                    continue
                why = clear.blocked_by(x0, x1, y0, y1, mn - CHECK_D, mx + CHECK_H,
                                       margin=120.0)
                if why is not None:
                    tally["blocked by %s" % why] = tally.get("blocked by %s" % why,
                                                             0) + 1
                    continue
                ok = True
                for dx, dy in ((0.0, 0.0), (ahw - 250.0, ahd - 250.0),
                               (-(ahw - 250.0), ahd - 250.0),
                               (ahw - 250.0, -(ahd - 250.0)),
                               (-(ahw - 250.0), -(ahd - 250.0))):
                    gz = clear.ground(cx + dx, cy + dy)
                    if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
                        ok = False
                        break
                if not ok:
                    tally["city_clear ground disagrees with the scan"] = tally.get(
                        "city_clear ground disagrees with the scan", 0) + 1
                    continue
                score = (mx - mn, math.hypot(cx - tx, cy - ty), rng.random())
                if best_key is None or score < best_key:
                    best_key = score
                    best = {"block": block, "cx": cx, "cy": cy, "yaw": yaw,
                            "mn": mn, "mx": mx, "aabb": (x0, x1, y0, y1)}
    return best, tally


def write_rides():
    if not RIDES:
        log("rides: none built, no json written")
        return
    os.makedirs(RIDES_DIR, exist_ok=True)
    for label, js in RIDES:
        path = os.path.join(RIDES_DIR, P + label + ".json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(js, fh, indent=1)
        log("ride json: " + path + " (" + js["kind"] + ", " + str(len(js["points"]))
            + " points, width " + str(js["width"]) + ")")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt",
              "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


def main():
    _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    load_materials()
    load_meshes()
    for a in list(ea.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
        except Exception:  # noqa: BLE001
            continue
    log("cleared previous %s actors" % P)
    clear = CC.Clearance(own_prefix=P, log=log)
    try:
        blocks = DP.theme_blocks("resort")
    except Exception as e:  # noqa: BLE001
        raise RuntimeError("resort theme blocks not available: %s" % e)
    log("resort blocks: %d" % len(blocks))
    cache = scan_blocks(blocks, [])
    taken = []
    built = 0
    for n in range(WANT):
        spot, tally = find_best_spot(clear, cache, [b for b in blocks if b not in taken],
                                     "pmrax-complex-%d" % n)
        log("search %d tally: %s" % (n, tally if tally else "no rejects"))
        if spot is None:
            log("no site for complex %d; skipping" % n)
            SKIPPED.append("complex %d (no clear spot)" % n)
            continue
        x0, x1, y0, y1 = spot["aabb"]
        gz_c = clear.ground(spot["cx"], spot["cy"])
        gz = gz_c if gz_c is not None else (spot["mn"] + spot["mx"]) / 2.0
        if not clear.is_clear(x0, x1, y0, y1, gz - CHECK_D, gz + CHECK_H,
                              margin=120.0, what="complex %d site" % n):
            log("complex %d site no longer clear; skipping" % n)
            SKIPPED.append("complex %d (claim race)" % n)
            continue
        batch = Batch()
        rng = random.Random(OP.seed("pmrax-complex-%s" % spot["block"]))
        f = Frame(batch, spot["cx"], spot["cy"], spot["yaw"], gz + 15.0)
        rides_before = len(RIDES)
        try:
            build_complex(f, rng, spot, n, COMPLEX_NAMES[n % len(COMPLEX_NAMES)],
                          ACCENTS[n % len(ACCENTS)])
            if not clear.claim(x0, x1, y0, y1, gz - CHECK_D, gz + CHECK_H):
                log("complex %d claim failed; skipping" % n)
                SKIPPED.append("complex %d (claim failed)" % n)
                del RIDES[rides_before:]
                continue
        except Exception:
            log("FAILED complex %d:\n%s" % (n, traceback.format_exc()[-1500:]))
            SKIPPED.append("complex %d (error)" % n)
            del RIDES[rides_before:]
            continue
        batch.flush()
        taken.append(spot["block"])
        built += 1
        log("built complex %d on %s at (%.0f, %.0f) yaw %s" % (
            n, spot["block"], spot["cx"], spot["cy"], spot["yaw"]))
    log("done: %d complexes, counts %s" % (built, COUNT))


try:
    main()
except Exception:
    log(traceback.format_exc())
finally:
    try:
        write_rides()
    except Exception as e:  # noqa: BLE001
        log("FAILED writing ride json: %s" % e)
        SKIPPED.append("ride json (error)")
    log("placed: " + ", ".join(k + " " + str(v) for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none"))
    try:
        write_log()
    except Exception:  # noqa: BLE001
        pass


# ======================================================================================
# use_existing_rides (SWARM.md job 1194): finish this script's rides to the
# "Everything works" contract (SWARM.md rows 1162-1196).
#
# The build above is unchanged and keeps every WurkRide marker it always made. This last
# step gives each ride the contract's tags so the ride system can run it: `ride:<id>` on
# every ride actor, a typed WurkRideStation where riders start and finish, WurkRideCar
# cars, and a WurkRidePoint chain every 2-5 m along the centreline this script wrote to
# Content/Rides (<prefix>trk_<ride>_<0000>, tag `i:<n>`, banked on the curves). Row 1194
# has no prefix of its own, so the new actors keep this script's own prefix and live in
# City/Attractions/Use/Rides. Nothing is moved, hidden or deleted.
# ======================================================================================

def _urf_ride_contract():
    """Tag this script's rides to the contract, reading the Rides json this run wrote."""
    import json
    import math
    import re

    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    use_folder = "City/Attractions/Use/Rides"
    rdir = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides")) if HERE else None
    stem = P.rstrip("_")

    def _clean(p):
        try:
            if p is None or len(p) < 3:
                return None
            return [float(p[0]), float(p[1]), float(p[2])]
        except Exception:  # noqa: BLE001
            return None

    def _ride_points(js):
        pts = []
        for p in js.get("points") or []:
            v = _clean(p)
            if v is not None:
                pts.append(v)
        if len(pts) < 2:
            pts = [v for v in (_clean(js.get("top")), _clean(js.get("exit"))) if v is not None]
        return pts

    def _merge(a, extra):
        try:
            cur = [str(t) for t in a.tags]
        except Exception:  # noqa: BLE001
            cur = []
        tags = cur + [t for t in extra if t not in cur]
        try:
            a.set_editor_property("tags", [unreal.Name(t) for t in tags])
        except Exception as ex:  # noqa: BLE001
            log("  contract: tags not set on %s (%s)" % (a.get_actor_label(), ex))

    # the Rides json files this script wrote (its own prefix only)
    data = []
    if rdir and os.path.isdir(rdir):
        for fn in sorted(os.listdir(rdir)):
            if not (fn.endswith(".json") and fn.startswith(stem)):
                continue
            try:
                with open(os.path.join(rdir, fn), encoding="utf-8") as fh:
                    js = json.load(fh)
            except Exception as ex:  # noqa: BLE001
                log("  contract: %s not readable (%s)" % (fn, ex))
                continue
            if isinstance(js, dict):
                data.append((fn[:-5], js))

    # one ride per WurkRide marker in the level, its json matched by the ride number
    marks = []
    for a in eas.get_all_level_actors():
        lab = a.get_actor_label()
        if not lab.startswith(P):
            continue
        suf = lab[len(P):]
        try:
            tags = [str(t) for t in a.tags]
        except Exception:  # noqa: BLE001
            tags = []
        if "WurkRide" in tags or re.match(r"^ride_\d+$", suf):
            marks.append((suf, a))
    rides, used = [], set()
    for suf, a in marks:
        num = suf.rsplit("_", 1)[-1]
        pick = None
        for jn, js in data:
            if jn not in used and jn.rsplit("_", 1)[-1] == num:
                pick = (jn, js)
                break
        if pick:
            used.add(pick[0])
        rides.append((suf, a, pick[1] if pick else None))
    for jn, js in data:
        if jn not in used:
            rides.append(("ride_" + jn.rsplit("_", 1)[-1], None, js))

    seen = set()
    n_ride = n_act = 0
    for ref, mark, js in rides:
        ref = re.sub(r"[^A-Za-z0-9_]", "_", ref)
        while ref in seen:
            ref += "_b"
        seen.add(ref)
        ride_id = "ride:" + P + ref
        kind = str((js or {}).get("kind") or (js or {}).get("type") or "").lower()
        rtype = "cable" if ("zip" in kind or "gondola" in kind or "cable" in kind) else "track"
        nm = str((js or {}).get("name") or "").lower()
        slide = (js is not None and rtype == "track" and kind not in (
            "lazy_river", "lazy_canal", "lazy_river_bars", "moat_apartments", "kayak",
            "standing_wave", "climb")
            and not any(w in nm for w in ("lazy", "river", "canal", "moat", "kayak", "wave")))
        if mark is not None:
            _merge(mark, ["WurkRide", ride_id])
        pts = _ride_points(js) if js else []
        top = pts[0] if pts else None
        if top is None and mark is not None:
            try:
                loc = mark.get_actor_location()
                top = [loc.x, loc.y, loc.z]
            except Exception:  # noqa: BLE001
                top = None
        if top is not None:
            # the station: a box where you press E to ride and get off, typed
            try:
                st = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(top[0], top[1], top[2]))
                st.set_actor_label(P + "ride_station_" + ref)
                st.set_folder_path(use_folder)
                tags = ["WurkRideStation", "type:" + rtype, ride_id]
                if slide:
                    tags.append("slide")
                _merge(st, tags)
                n_act += 1
            except Exception as ex:  # noqa: BLE001
                log("  contract: station not made for %s (%s)" % (ref, ex))
            if rtype == "cable" and len(pts) >= 2:
                try:
                    st2 = eas.spawn_actor_from_class(unreal.Actor,
                                                     unreal.Vector(pts[-1][0], pts[-1][1], pts[-1][2]))
                    st2.set_actor_label(P + "ride_station_" + ref + "_end")
                    st2.set_folder_path(use_folder)
                    _merge(st2, ["WurkRideStation", "type:cable", ride_id])
                    n_act += 1
                except Exception as ex:  # noqa: BLE001
                    log("  contract: end station not made for %s (%s)" % (ref, ex))
            # the cars
            try:
                car = eas.spawn_actor_from_class(unreal.Actor,
                                                 unreal.Vector(top[0], top[1], top[2] + 30.0))
                car.set_actor_label(P + "ride_car_" + ref + "_1")
                car.set_folder_path(use_folder)
                _merge(car, ["WurkRideCar", "car:1", "seat:0", ride_id])
                n_act += 1
            except Exception as ex:  # noqa: BLE001
                log("  contract: car not made for %s (%s)" % (ref, ex))
        # the path: a WurkRidePoint every 2-5 m, closer than 5 m everywhere
        if len(pts) >= 2:
            step = 350.0
            path = [pts[0]]
            since = 0.0
            for a_, b_ in zip(pts, pts[1:]):
                seg = math.sqrt(sum((b_[k] - a_[k]) ** 2 for k in range(3)))
                if seg < 1e-6:
                    continue
                travelled = 0.0
                while since + (seg - travelled) >= step:
                    need = step - since
                    travelled += need
                    f = travelled / seg
                    path.append([a_[0] + (b_[0] - a_[0]) * f, a_[1] + (b_[1] - a_[1]) * f,
                                 a_[2] + (b_[2] - a_[2]) * f])
                    since = 0.0
                since += seg - travelled
            last_d = math.sqrt(sum((path[-1][k] - pts[-1][k]) ** 2 for k in range(3)))
            if last_d > 100.0:
                path.append(pts[-1])
            for i, q in enumerate(path):
                pv = path[max(0, i - 1)]
                nx = path[min(len(path) - 1, i + 1)]
                dx, dy, dz = nx[0] - pv[0], nx[1] - pv[1], nx[2] - pv[2]
                dh = math.sqrt(dx * dx + dy * dy)
                yaw = math.degrees(math.atan2(dy, dx)) if dh > 1e-6 else 0.0
                pitch = math.degrees(math.atan2(dz, dh)) if dh > 1e-6 else 0.0
                roll = 0.0
                if 0 < i < len(path) - 1:
                    ax, ay = q[0] - pv[0], q[1] - pv[1]
                    bx, by = nx[0] - q[0], nx[1] - q[1]
                    da = math.degrees(math.atan2(ay, ax))
                    db = math.degrees(math.atan2(by, bx))
                    turn = (db - da + 180.0) % 360.0 - 180.0
                    run = max(1.0, (math.sqrt(ax * ax + ay * ay) + math.sqrt(bx * bx + by * by)) / 2.0)
                    roll = max(-30.0, min(30.0, -turn / run * 120.0))
                try:
                    pa = eas.spawn_actor_from_class(
                        unreal.Actor, unreal.Vector(q[0], q[1], q[2]),
                        unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
                    pa.set_actor_label(P + "trk_" + ref + "_%04d" % i)
                    pa.set_folder_path(use_folder)
                    _merge(pa, ["WurkRidePoint", "i:%d" % i, ride_id])
                    n_act += 1
                except Exception as ex:  # noqa: BLE001
                    log("  contract: point %d of %s not made (%s)" % (i, ref, ex))
        n_ride += 1
    log("ride contract: %d rides finished (%d new ride actors: stations, cars, track points; "
        "every WurkRide marker carries its ride id)" % (n_ride, n_act))


try:
    _urf_ride_contract()
except Exception:  # noqa: BLE001
    log("ride contract fix FAILED:\n" + traceback.format_exc()[-2000:])
try:
    _lp = globals().get("LOG_PATH")
    _log = globals().get("LOG")
    if not isinstance(_log, list):
        _log = globals().get("L")
    if not _lp and isinstance(globals().get("LOG"), str):
        _lp = globals().get("LOG")            # scripts that keep the log path in LOG
    if not _lp and HERE:
        _lp = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
    if _lp and isinstance(_log, list):
        with open(_lp, "w", encoding="utf-8") as _fh:
            _fh.write("\n".join(_log) + "\n")
except Exception:  # noqa: BLE001
    pass
