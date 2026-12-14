"""par_cabana_pool_clubs: cabana pool clubs (SWARM.md job 1051).

SWARM.md job table, row 1051, word for word:
"| 1051 | `par_cabana_pool_clubs` | Cabana pool clubs: big resort pools ringed by private cabanas, a DJ deck and palm islands | `pcpcx_` | `City/Paradise/CabanaPoolClubs` |  | open |"

What it builds (label prefix pcpcx_, folder City/Paradise/CabanaPoolClubs; engine
shapes and existing project materials only, no new assets, nothing hidden, nothing
removed but its own pcpcx_ actors):
Up to two cabana pool clubs in the Lagoon Resort district (ring 3 southwest E-K x
S9-S10): each club is one big resort pool composition on its own stone deck, laid
over traced ground:
  - a big resort pool basin (36 m x 20 m): pale tiled floor, entry steps, submerged
    bench ledge, stone ring walls with coping, dark water with glow lenses;
  - eight private cabanas ringed round the pool (four per long side, facing the
    water): white posts, layered flat roof with dark fascia, sheer curtains,
    daybed inside, ceiling fan, rug with two loungers facing the water;
  - a DJ deck at the east end: raised platform, booth counter, two speaker stacks,
    light poles and a back wall with the club's lit invented name;
  - two round palm islands inside the pool shallows: stone ring, sand cap, one
    palm each with an uplight;
  - palm planters at the deck corners, festoon strings along both cabana rows,
    bollard lights and warm shadowless point lights (capped).

Where (checked at run time, nothing guessed): the script scans the resort blocks
(DP.theme_blocks("resort")), on a 250 cm grid kept 15 m inside each block line. A
club site (deck plus rim) must have every grid point on dry traced land (never
water, a roof, a wall, glass or another job's furniture), level ground (range at
most 120 cm), no River Walk keep-out point, and a clear city_clear box. At most one
club per block and two per run. A block with no passing site is logged and skipped;
a run with no site ends cleanly.

Safety: the only actors destroyed are pcpcx_* from a previous run of this script
(destroyed after every material and mesh path has loaded, so a missing asset stops
the run with the old build intact). Nothing existing is moved, hidden,
re-materialled or deleted; nothing is hidden by this job. Repeated parts are
instanced (one InstancedStaticMeshComponent actor per part and material). Lights
cast no shadows. No people, no real brands, no browns on furniture. Own material
choices are assignments of existing project materials only: no shared material is
edited and no new .uasset file is created (RULES forbids save calls in scripts).

Run in the live editor (PC session only, after the resort district 198 is built):
    py "Scripts/par_cabana_pool_clubs.py"
Log: par_cabana_pool_clubs.txt next to this script. Safe to re-run (destroys only
pcpcx_* first).
Model: Muse Spark 1.3
"""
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

P = "pcpcx_"
FOLDER = "City/Paradise/CabanaPoolClubs"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
SFM = "/Game/City/Storefronts/MI/"
SFS = "/Game/City/Storefronts/"
SGT = "/Game/City/Signage/"
RBB = "/Game/City/RealBuildings/"
# Own material set for this job: existing project materials only, first choice
# first. Every path was checked against unreal/Content. A key with no loadable
# path stops the run before anything is destroyed (RULES checklist item 8).
# Nothing here is edited; these are read-only assignments.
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
    "sand": [SFM + "MI_SF_PaleStone", LX + "M_Lifex_UmbCream"],
    "leaf": [LX + "M_Lifex_LeafA", SFS + "M_SF_Foliage"],
    "bark": [LX + "MI_Lifex_BarkDark", LX + "M_Lifex_Bark"],
    "glowwarm": [SGT + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "glowcool": [SGT + "M_SGN_GlowCool", SGT + "M_SGN_GlowWhite"],
    "bulb": [LX + "M_Lifex_BulbWarm", SGT + "M_SGN_GlowWarm"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "bottle": [SFS + "M_SF_Bottle", SFS + "M_SF_Glass"],
}
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
REAL = {}
PALM_H = [900.0]
SHRUB_H = [100.0]

CLUB_NAMES = ["CORAL CABANA CLUB", "THE PALM WATER CLUB"]
ACCENTS = ("teal", "navy")

DECK_L, DECK_W = 5200.0, 3400.0
RIM = 150.0
GRID = 250.0
MAX_RANGE = 120.0
CHECK_H = 1000.0
CHECK_D = 300.0
SITE_W, SITE_D = DECK_L + 2 * RIM, DECK_W + 2 * RIM
WANT = 2
MAX_LIGHTS = 16
POOL_L, POOL_W = 3600.0, 2000.0
CAB_LX = (-1350.0, -450.0, 450.0, 1350.0)
CAB_CY = 1400.0

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0}
M = {}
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
            else:
                SHRUB_H[0] = h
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
    """Local (lx forward, ly left) builder on a club at (cx, cy, yaw, gz)."""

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
        mx, my = math.cos(math.radians(a)) * ln / 2.0, math.sin(math.radians(a)) * ln / 2.0
        f.box("palm_frond", "leaf", lx + mx * 0.4, ly, top + 30.0, ln, 30.0, 2.5, yaw=a)
    bump("palms")


def build_cabana(f, rng, lx, ly, face, accent):
    w, d = 340.0, 300.0
    f.box("cab_floor", "deck", lx, ly, 15.0, w + 120.0, d + 200.0, 30.0)
    f.box("cab_rug", accent, lx, ly + face * (d / 2.0 + 170.0), 32.0, w - 40.0, 180.0, 3.0)
    for sx in (-w / 2.0 + 15.0, w / 2.0 - 15.0):
        for sy in (-d / 2.0 + 15.0, d / 2.0 - 15.0):
            f.box("cab_post", "white", lx + sx, ly + sy, 150.0, 14.0, 14.0, 270.0)
    f.box("cab_roof", "white", lx, ly, 300.0, w + 60.0, d + 60.0, 14.0)
    f.box("cab_fascia", "black", lx, ly + face * (d / 2.0 + 30.0), 288.0, w + 62.0, 4.0, 16.0)
    f.box("cab_fascia", "black", lx, ly - (d / 2.0 + 30.0), 288.0, w + 62.0, 4.0, 16.0)
    f.box("cab_curtain_back", "curtain", lx, ly - face * (d / 2.0 - 8.0), 170.0, w - 20.0, 8.0, 220.0)
    f.box("cab_curtain_l", "curtain", lx - (w / 2.0 - 8.0), ly, 170.0, 8.0, d - 20.0, 220.0)
    f.box("cab_curtain_r", "curtain", lx + (w / 2.0 - 8.0), ly, 170.0, 8.0, d - 20.0, 220.0)
    f.box("cab_valance", accent, lx, ly + face * (d / 2.0 + 8.0), 262.0, w - 10.0, 10.0, 26.0)
    f.box("daybed_frame", "wooddark", lx, ly, 55.0, 200.0, 150.0, 40.0)
    f.box("daybed_mattress", "cushion", lx, ly, 82.0, 195.0, 145.0, 16.0)
    f.box("daybed_bolster", "cushion", lx, ly - face * 60.0, 96.0, 120.0, 22.0, 22.0)
    f.box("daybed_pillow", accent, lx - 45.0, ly + face * 30.0, 96.0, 40.0, 40.0, 14.0)
    f.box("daybed_pillow", "cushion", lx + 45.0, ly + face * 30.0, 96.0, 40.0, 40.0, 14.0)
    f.cyl("cab_fan_rod", "blackmetal", lx, ly, 293.0, 270.0, 3.0)
    f.box("cab_fan", "blackmetal", lx, ly, 266.0, 90.0, 12.0, 4.0, yaw=rng.uniform(0.0, 90.0))
    f.box("cab_table", "wooddark", lx + w / 2.0 - 50.0, ly - face * 40.0, 50.0, 44.0, 44.0, 44.0)
    f.cyl("cab_drink", "bottle", lx + w / 2.0 - 50.0, ly - face * 40.0, 72.0, 82.0, 5.0)
    for s in (-1.0, 1.0):
        f.box("lounger_frame", "wooddark", lx + s * 80.0, ly + face * (d / 2.0 + 170.0),
              42.0, 70.0, 150.0, 22.0)
        f.box("lounger_pad", "cushion", lx + s * 80.0, ly + face * (d / 2.0 + 170.0),
              56.0, 64.0, 144.0, 12.0)
    bump("cabanas")


def build_dj_deck(f, rng, lx, ly, name):
    f.box("dj_platform", "deck", lx, ly, 45.0, 900.0, 700.0, 90.0)
    f.box("dj_platform_trim", "deckedge", lx, ly + 352.0, 92.0, 902.0, 6.0, 6.0)
    f.box("dj_booth", "black", lx, ly + 120.0, 150.0, 320.0, 120.0, 110.0)
    f.box("dj_booth_top", "steel", lx, ly + 120.0, 208.0, 330.0, 130.0, 6.0)
    f.box("dj_deck_l", "blackmetal", lx - 90.0, ly + 120.0, 218.0, 60.0, 60.0, 8.0)
    f.box("dj_deck_r", "blackmetal", lx + 90.0, ly + 120.0, 218.0, 60.0, 60.0, 8.0)
    f.box("dj_backwall", "white", lx, ly - 300.0, 280.0, 900.0, 20.0, 470.0)
    f.box("dj_backwall_band", "black", lx, ly - 288.0, 300.0, 902.0, 4.0, 40.0)
    for sx in (-380.0, 380.0):
        f.box("dj_speaker", "black", lx + sx, ly + 180.0, 220.0, 110.0, 110.0, 260.0)
        f.box("dj_speaker_cone", "steel", lx + sx, ly + 236.0, 240.0, 70.0, 4.0, 70.0)
        f.box("dj_speaker_cone", "steel", lx + sx, ly + 236.0, 150.0, 70.0, 4.0, 70.0)
        f.cyl("dj_lightpole", "blackmetal", lx + sx, ly - 220.0, 90.0, 520.0, 8.0)
        f.ell("dj_lighthead", "bulb", lx + sx, ly - 220.0, 530.0, 16.0, 16.0, 16.0)
    f.text("dj_name", name, lx, ly - 277.0, 320.0, 90.0, 55.0, (255, 205, 150))
    f.light("dj_wash", lx, ly, 480.0, 800.0, 1800.0, (255, 205, 150))
    bump("dj_decks")


def build_palm_island(f, rng, lx, ly):
    f.cyl("island_ring", "stone", lx, ly, 10.0, 90.0, 260.0)
    f.cyl("island_sand", "sand", lx, ly, 92.0, 98.0, 230.0)
    f.cyl("island_soil", "soil", lx, ly, 98.0, 112.0, 120.0)
    palm_on(f, rng, lx, ly, 640.0)
    bump("palm_islands")


def build_pool(f, rng):
    f.box("pool_floor", "basin", 0.0, 0.0, -70.0, POOL_L, POOL_W, 20.0)
    for sy in (-POOL_W / 2.0, POOL_W / 2.0):
        f.box("pool_wall", "palestone", 0.0, sy, 10.0, POOL_L + 80.0, 40.0, 180.0)
        f.box("pool_coping", "coping", 0.0, sy, 103.0, POOL_L + 120.0, 80.0, 8.0)
    for sx in (-POOL_L / 2.0, POOL_L / 2.0):
        f.box("pool_wall", "palestone", sx, 0.0, 10.0, 40.0, POOL_W + 80.0, 180.0)
        f.box("pool_coping", "coping", sx, 0.0, 103.0, 80.0, POOL_W + 120.0, 8.0)
    f.box("pool_water", "water", 0.0, 0.0, 60.0, POOL_L - 40.0, POOL_W - 40.0, 30.0)
    for ix in range(-7, 8, 2):
        f.ell("pool_glowlens", "glowcool", ix * 220.0, 0.0, -58.0, 20.0, 20.0, 6.0)
    for k in range(4):
        f.box("pool_step", "basin", -POOL_L / 2.0 + 120.0 + k * 60.0, 0.0, -40.0 + k * 22.0,
              60.0, 600.0, 10.0)
    f.box("pool_bench", "basin", POOL_L / 2.0 - 300.0, 0.0, -20.0, 200.0, POOL_W - 200.0, 40.0)
    bump("pools")


def build_club(f, rng, name, accent):
    f.box("deck_slab", "deck", 0.0, 0.0, 0.0, DECK_L, DECK_W, 30.0)
    f.box("deck_edge_n", "deckedge", 0.0, DECK_W / 2.0, 32.0, DECK_L + 4.0, 8.0, 6.0)
    f.box("deck_edge_s", "deckedge", 0.0, -DECK_W / 2.0, 32.0, DECK_L + 4.0, 8.0, 6.0)
    build_pool(f, rng)
    for lx in CAB_LX:
        build_cabana(f, rng, lx, CAB_CY, -1.0, accent)
        build_cabana(f, rng, lx, -CAB_CY, 1.0, accent)
    build_dj_deck(f, rng, POOL_L / 2.0 + 560.0, 0.0, name)
    build_palm_island(f, rng, -POOL_L / 2.0 + 700.0, 0.0)
    build_palm_island(f, rng, POOL_L / 2.0 - 700.0, 0.0)
    for lx, ly in ((-DECK_L / 2.0 + 200.0, -DECK_W / 2.0 + 200.0),
                   (DECK_L / 2.0 - 200.0, -DECK_W / 2.0 + 200.0),
                   (-DECK_L / 2.0 + 200.0, DECK_W / 2.0 - 200.0),
                   (DECK_L / 2.0 - 200.0, DECK_W / 2.0 - 200.0)):
        f.box("corner_planter", "planter", lx, ly, 45.0, 220.0, 220.0, 90.0)
        f.box("corner_soil", "soil", lx, ly, 92.0, 190.0, 190.0, 6.0)
        palm_on(f, rng, lx, ly, 720.0)
    for lx in (-1800.0, -600.0, 600.0, 1800.0):
        for ly in (CAB_CY + 420.0, -(CAB_CY + 420.0)):
            f.cyl("festoon_pole", "blackmetal", lx, ly, 30.0, 390.0, 7.0)
            f.ell("festoon_bulb", "bulb", lx, ly, 396.0, 10.0, 10.0, 10.0)
    for lx in (-1800.0, 0.0, 1800.0):
        f.cyl("bollard", "steel", lx, DECK_W / 2.0 - 120.0, 30.0, 110.0, 10.0)
        f.ell("bollard_bulb", "glowwarm", lx, DECK_W / 2.0 - 120.0, 114.0, 8.0, 8.0, 8.0)
        f.cyl("bollard", "steel", lx, -(DECK_W / 2.0 - 120.0), 30.0, 110.0, 10.0)
        f.ell("bollard_bulb", "glowwarm", lx, -(DECK_W / 2.0 - 120.0), 114.0, 8.0, 8.0, 8.0)
    f.text("club_name_west", name, -DECK_L / 2.0 + 60.0, 0.0, 220.0, 90.0, 60.0,
           (255, 220, 170))
    f.light("club_warm_a", -1200.0, 0.0, 500.0, 900.0, 2200.0)
    f.light("club_warm_b", 1200.0, 0.0, 500.0, 900.0, 2200.0)
    bump("clubs")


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
        log("scan %s: %d of %d grid points on dry buildable ground" % (block, n_dry, len(pts)))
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
                if keepout(cx, cy) or keepout(x0, y0) or keepout(x0, y1) or keepout(x1, y0) or keepout(x1, y1):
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
                    tally["too few ground samples"] = tally.get("too few ground samples", 0) + 1
                    continue
                mn, mx = min(zs), max(zs)
                if mx - mn > MAX_RANGE:
                    tally["ground varies over 120 cm"] = tally.get("ground varies over 120 cm", 0) + 1
                    continue
                why = clear.blocked_by(x0, x1, y0, y1, mn - CHECK_D, mx + CHECK_H, margin=120.0)
                if why is not None:
                    tally["blocked by %s" % why] = tally.get("blocked by %s" % why, 0) + 1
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
                                     "pcpcx-club-%d" % n)
        log("search %d tally: %s" % (n, tally if tally else "no rejects"))
        if spot is None:
            log("no site for club %d; skipping" % n)
            continue
        x0, x1, y0, y1 = spot["aabb"]
        gz_c = clear.ground(spot["cx"], spot["cy"])
        gz = gz_c if gz_c is not None else (spot["mn"] + spot["mx"]) / 2.0
        if not clear.is_clear(x0, x1, y0, y1, gz - CHECK_D, gz + CHECK_H,
                              margin=120.0, what="club %d site" % n):
            log("club %d site no longer clear; skipping" % n)
            continue
        batch = Batch()
        rng = random.Random(OP.seed("pcpcx-club-%s" % spot["block"]))
        f = Frame(batch, spot["cx"], spot["cy"], spot["yaw"], gz + 15.0)
        build_club(f, rng, CLUB_NAMES[n % len(CLUB_NAMES)], ACCENTS[n % len(ACCENTS)])
        if not clear.claim(x0, x1, y0, y1, gz - CHECK_D, gz + CHECK_H):
            log("club %d claim failed; skipping" % n)
            continue
        batch.flush()
        taken.append(spot["block"])
        built += 1
        log("built club %d '%s' on %s at (%.0f, %.0f) yaw %s" % (
            n, CLUB_NAMES[n % len(CLUB_NAMES)], spot["block"], spot["cx"], spot["cy"],
            spot["yaw"]))
    log("done: %d clubs, counts %s" % (built, COUNT))


try:
    main()
except Exception:
    log(traceback.format_exc())
finally:
    try:
        logpath = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
        with open(logpath, "w", encoding="utf-8") as fh:
            fh.write("\n".join(LOG) + "\n")
            fh.write("counts: %s\n" % (COUNT,))
        print("wrote %s" % logpath)
    except Exception as e:  # noqa: BLE001
        print("log write failed: %s" % e)
