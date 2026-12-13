"""702. par_reef_snorkel (label prefix prfrx_, folder City/Paradise/ReefSnorkel).

Ryan (Dec 13, SWARM.md job table row 702), word for word: "Snorkel reefs off the resort
beaches (swimmable): a shallow lagoon with coral shapes, a floating platform, a gear hut,
marker buoys".

Governing section (SWARM.md "Passes on 630-661 and paradise layer 5 (670-716, Dec 13)"),
word for word in substance: add-only hangouts with the same rules as 650-669: your own
prefix and folder, city_clear.Clearance before every piece, stand on clear.ground(x, y),
skip and log where that finds nothing, invented names, no people, no real brands, no
browns on furniture, never Ryan's tower, clear of every earlier job's pieces. The
rideable ones (702 snorkel reef, 707 lagoon slides) must be usable: water the user can
swim in, a slide with a walkable launch. Anything in the bay stays clear of every boat
lane. Every RULES.md pass holds. No final pass.

What it builds and where (found at run time, nothing guessed): up to three snorkel reef
lagoons on the Lagoon Resort's blocks (district_plan.theme_blocks("resort"): E-K x
S9-S10, fourteen 90 m blocks), each on flat dry ground traced at run time, 15 m inside
its block so streets stay clear. Each reef is one checked and claimed site (about
56 x 38 m) with:
  - a stone plinth and paved deck;
  - a shallow open-water lagoon (stone floor you can see under the surface, sand reef
    shelves stepping down into 130 cm of swimmable water, coping ring, entry steps and
    a swim ladder): never water hidden inside a solid deck;
  - coral shapes on the lagoon floor below the water top: branching staghorn corals,
    table corals, sea fans, rock bommies with coral heads, anemone tufts, sea grass,
    shells and starfish on the shelves (engine shapes + flat job-folder materials in
    coral orange/pink/purple/teal/lime, grey rock, sand; no browns);
  - a floating platform moored in the lagoon: dark pontoon hulls, pale deck, swim
    ladder, bench, umbrella and a dive flag;
  - a gear hut: timber posts, slatted roof, counter, mask/snorkel/fin racks, a menu
    board and a lit invented-name sign;
  - marker buoys ringing the swim area with sagging rope lines;
  - palms, planter beds, tiki torches, an entry sign, a fire-pit lounge, festoon
    lights and a few shadowless warm point lights (the rest of the glow is emissive).
Invented names only, no people, no real brands. Every spot passes Clearance.is_clear
first and is claimed after; a site that fits nowhere is logged and skipped. The resort
is far from the ship channel, but every site is still tested clear of the boat lane,
the River Walk keep-out and the bay water rects.

Run in the live editor (PC session only):
    py "Scripts/par_reef_snorkel.py"
Log: par_reef_snorkel.txt next to this script. Safe to re-run (destroys only prfrx_* first).
Units are centimetres, z is up.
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
import rw_keepout as RWK  # noqa: E402

P = "prfrx_"
FOLDER = "City/Paradise/ReefSnorkel"
GAME = "/Game/City/Paradise/ReefSnorkel"

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

NAMES = ["REEF & FIN", "CORAL LOCKER", "SNORKEL COVE"]

SITE_W, SITE_D = 5600.0, 3800.0   # one reef site, axis aligned (lx east, ly north)
EDGE_KEEP = 1500.0                 # 15 m inside the block, like the district jobs
MAX_RANGE = 150.0                  # max ground height range under a site (cm)
GRID = 800.0                       # ground-sample pitch (cm)
MAX_SITES = 3

# Lagoon basin, local to the site frame (deck top is lz 0).
LAG_LX, LAG_LY = -600.0, 0.0       # lagoon centre
LAG_W, LAG_D = 3000.0, 2200.0      # lagoon outer size
WALL_H = 150.0                     # wall top over the deck
FLOOR_T = 8.0                      # lagoon floor slab top over the deck
WATER_T = 138.0                    # open-water top (130 cm of swimmable water)
PLAT_W, PLAT_D = 720.0, 520.0      # floating platform size
PLAT_LX, PLAT_LY = -600.0, 350.0   # platform centre inside the lagoon

# city_ocean.py's ship channel (cited, not imported): heading HC deg, half width HW + falloff HF.
HC, HW, HF, R0 = 40.0, 12.0, 10.0, 40000.0

LOG = []
COUNT = {}
M = {}

REUSED = {
    "white": "/Game/City/Plazas/M_PLZ_White",
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "pavers": "/Game/City/StreetLife/M_Lifex_PaverField",
    "pavers_dark": "/Game/City/RealBuildings/M_RB_Pavers",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "darkmetal": "/Game/City/Furniture/M_Furn_DarkMetal",
    "black": "/Game/City/StreetLife/M_Lifex_Black",
    "ext_black": "/Game/Materials/Exterior/M_Ext_Black",
    "timber": "/Game/City/StreetLife/M_Lifex_Teak",
    "bark": "/Game/City/StreetLife/M_Lifex_Bark",
    "brass": "/Game/City/Storefronts/M_SF_BrassGold",
    "glass": "/Game/City/Storefronts/M_SF_Glass",
    "glass_teal": "/Game/Bay/MI_Bay_GlassTeal",
    "gelwhite": "/Game/Bay/BoatsDetail/M_Boatd_GelWhite",
    "umbrella": "/Game/City/StreetLife/M_Lifex_UmbCream",
    "awning": "/Game/City/StreetLife/M_Lifex_AwningTeal",
    "soil": "/Game/City/Furniture/M_Furn_Soil",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "glow_warm": "/Game/City/Signage/M_SGN_GlowWarm",
    "bulb_warm": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "bulb_amber": "/Game/City/StreetLife/M_Lifex_BulbAmber",
    "menu": "/Game/City/Signage/M_SGN_PanelWhite",
    "water": "/Game/City/Plazas/M_PLZ_Water",
}
SHRUB_MESH = "/Game/Exterior/Props/SM_ext_shrub"

MADE = {
    "sand": ("M_Prfrx_Sand", (0.76, 0.71, 0.60), 0.95, 0.0, 0.0),
    "sandwet": ("M_Prfrx_SandWet", (0.45, 0.40, 0.32), 0.9, 0.0, 0.0),
    "rock": ("M_Prfrx_Rock", (0.45, 0.45, 0.44), 0.95, 0.0, 0.0),
    "rockdark": ("M_Prfrx_RockDark", (0.20, 0.21, 0.21), 0.9, 0.0, 0.0),
    "coral_orange": ("M_Prfrx_CoralOrange", (0.90, 0.38, 0.16), 0.7, 0.0, 0.0),
    "coral_pink": ("M_Prfrx_CoralPink", (0.93, 0.45, 0.55), 0.7, 0.0, 0.0),
    "coral_purple": ("M_Prfrx_CoralPurple", (0.55, 0.30, 0.70), 0.7, 0.0, 0.0),
    "coral_teal": ("M_Prfrx_CoralTeal", (0.15, 0.65, 0.60), 0.7, 0.0, 0.0),
    "coral_lime": ("M_Prfrx_CoralLime", (0.55, 0.80, 0.25), 0.7, 0.0, 0.0),
    "seagrass": ("M_Prfrx_SeaGrass", (0.25, 0.50, 0.28), 0.85, 0.0, 0.0),
    "buoy": ("M_Prfrx_Buoy", (0.90, 0.30, 0.08), 0.55, 0.0, 0.0),
    "flag_red": ("M_Prfrx_FlagRed", (0.75, 0.08, 0.08), 0.7, 0.0, 0.0),
}


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM component)."""
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    return a


NO_SHADOW = ("glow", "bulb", "water", "glass", "uplight", "foam")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in M:
            raise KeyError("material key %r was not loaded" % mk)
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh_path, mat, x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        sm = unreal.load_asset(mesh_path)
        if sm is None:
            raise RuntimeError("mesh did not load: %s" % mesh_path)
        a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
        a.set_actor_label(P + uniq(label))
        a.set_folder_path(FOLDER)
        if _sds[0] is None:
            _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        so = _sds[0]
        root = so.k2_gather_subobject_data_for_instance(a)[0]
        res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                               new_class=unreal.InstancedStaticMeshComponent,
                                                               blueprint_context=None))
        handle = res[0] if isinstance(res, tuple) else res
        comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
            so.k2_find_subobject_data_from_handle(handle))
        comp.set_static_mesh(sm)
        if mat is not None:
            comp.set_material(0, mat)
        comp.set_editor_property("cast_shadow", True)
        a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
        comp.set_mobility(unreal.ComponentMobility.STATIC)
        comp.add_instances([xform(x, y, z, yaw, 0.0, 0.0, sx, sy, sz)], False, True)
        bump("shrub actors")
        return a

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def snapshot(self):
        return ({k: len(v) for k, v in self.q.items()}, len(self.texts), len(self.lights))

    def rollback(self, snap):
        counts, nt, nl = snap
        for k in [k for k in self.q if k not in counts]:
            del self.q[k]
        for k, n in counts.items():
            del self.q[k][n:]
        del self.texts[nt:]
        del self.lights[nl:]

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor("%s_%s_%s" % (label, mk, mesh.rsplit("/", 1)[-1]), mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights"
            % (n, len(self.q), len(self.texts), len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []


_USED_LABELS = set()


def uniq(label):
    n, k = label, 2
    while n in _USED_LABELS:
        n = "%s_%d" % (label, k)
        k += 1
    _USED_LABELS.add(n)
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
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log("  text alignment not set for %s: %s" % (label, e))
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx east, ly north, lz up from oz."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def bar(self, label, mk, lx0, ly0, z0, lx1, ly1, z1, thick):
        x0, y0 = self.world(lx0, ly0)
        x1, y1 = self.world(lx1, ly1)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz < 0 else -90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, self.oz + (z0 + z1) / 2.0,
                   ln, thick, thick, yaw, pitch)

    def cone(self, label, mk, lx, ly, z0, z1, r, pitch=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, pitch)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


_pos = [0]


def _node(mat, cls):
    _pos[0] += 1
    return mel.create_material_expression(mat, cls, -1200 + (_pos[0] % 10) * 140, (_pos[0] // 10) * 120)


def _const3(mat, rgb):
    e = _node(mat, unreal.MaterialExpressionConstant3Vector)
    e.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    return e


def _const(mat, value):
    e = _node(mat, unreal.MaterialExpressionConstant)
    e.set_editor_property("r", float(value))
    return e


def make_mat(name, rgb, rough=0.8, metal=0.0, emit=0.0):
    path = "%s/%s" % (GAME, name)
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log("material %s: used_with_instanced_static_meshes not set (%s)" % (name, ex))
    mel.connect_material_property(_const3(m, rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(_const3(m, (rgb[0] * emit, rgb[1] * emit, rgb[2] * emit)), "",
                                      MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    for key, path in REUSED.items():
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError("reused material did not load: %s" % path)
        M[key] = mat
        bump("materials_reused")
    for key, (name, rgb, rough, metal, emit) in MADE.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
        bump("materials_made")
    log("materials: %d reused from main, %d made in %s"
        % (COUNT.get("materials_reused", 0), COUNT.get("materials_made", 0), GAME))


# ------------------------------------------------------------------ site search
def in_shipping_lane(x, y):
    if math.hypot(x, y) < R0:
        return False
    d = abs((math.degrees(math.atan2(y, x)) - HC + 180.0) % 360.0 - 180.0)
    return d <= HW + HF


def on_bay_water(x, y):
    return ((6500.0 <= x <= 60000.0 and -60000.0 <= y <= 60000.0)
            or (-2500.0 <= x <= 6500.0 and 6500.0 <= y <= 60000.0))


def site_samples(cx, cy):
    pts = []
    x = cx - SITE_W / 2.0
    while x <= cx + SITE_W / 2.0 + 1.0:
        y = cy - SITE_D / 2.0
        while y <= cy + SITE_D / 2.0 + 1.0:
            pts.append((x, y))
            y += GRID
        x += GRID
    return pts


def check_candidate(clear, cx, cy):
    """(True, glo, ghi, deckz) when a reef site centred at cx, cy fits, else (False, reason)."""
    for (x, y) in site_samples(cx, cy):
        if RWK.rw_keepout(x, y):
            return False, "inside the River Walk keep-out at (%.0f, %.0f)" % (x, y)
        if in_shipping_lane(x, y):
            return False, "inside the ship channel lane at (%.0f, %.0f)" % (x, y)
        if on_bay_water(x, y):
            return False, "over bay water at (%.0f, %.0f)" % (x, y)
    zs = []
    for (x, y) in site_samples(cx, cy):
        z = clear.ground(x, y)
        if z is None:
            return False, "no ground traced at (%.0f, %.0f)" % (x, y)
        zs.append(z)
    glo, ghi = min(zs), max(zs)
    if ghi - glo > MAX_RANGE:
        return False, "ground range %.0f over %.0f x %.0f is too steep" % (ghi - glo, SITE_W, SITE_D)
    return True, glo, ghi, ghi


# ------------------------------------------------------------------ builders (site frame: deck top is lz 0)
def build_plinth(f, w, d, mn, mx):
    f.b.box("plinth", "stone", f.ox, f.oy, (mn - 100.0 + mx + 20.0) / 2.0,
            w + 300.0, d + 300.0, mx + 20.0 - (mn - 100.0), f.yaw)
    f.b.box("plinth_cap", "pavers_dark", f.ox, f.oy, mx + 22.0, w + 308.0, d + 308.0, 6.0, f.yaw)
    f.b.box("deck", "pavers", f.ox, f.oy, mx + 27.0, w, d, 8.0, f.yaw)
    # a darker paver border inset from the deck edge (N/S and E/W runs butt at the corners)
    f.box("deck_inlay", "pavers_dark", 0.0, d / 2.0 - 330.0, 0.0, 1.5, w - 720.0, 60.0)
    f.box("deck_inlay", "pavers_dark", 0.0, -(d / 2.0 - 330.0), 0.0, 1.5, w - 720.0, 60.0)
    f.box("deck_inlay", "pavers_dark", w / 2.0 - 330.0, 0.0, 0.0, 1.5, 60.0, d - 720.0)
    f.box("deck_inlay", "pavers_dark", -(w / 2.0 - 330.0), 0.0, 0.0, 1.5, 60.0, d - 720.0)
    bump("plinths")
    return mx + 31.0


def build_lagoon(f, rng):
    """The shallow open-water lagoon: floor you can see, reef shelves, coping, entries."""
    f.box("lagoon_floor", "sand", LAG_LX, LAG_LY, 0.0, FLOOR_T, LAG_W, LAG_D)
    # scattered darker sand patches for a natural bed
    for _ in range(10):
        px = LAG_LX + rng.uniform(-LAG_W / 2.0 + 300.0, LAG_W / 2.0 - 300.0)
        py = LAG_LY + rng.uniform(-LAG_D / 2.0 + 300.0, LAG_D / 2.0 - 300.0)
        if abs(px - PLAT_LX) < PLAT_W / 2.0 + 250.0 and abs(py - PLAT_LY) < PLAT_D / 2.0 + 250.0:
            continue
        f.ell("lagoon_patch", "sandwet", px, py, FLOOR_T + 1.0,
              rng.uniform(60.0, 150.0), rng.uniform(50.0, 110.0), 3.0, yaw=rng.uniform(0.0, 180.0))
    # stone walls on all four sides, open water between them below the coping
    f.box("lagoon_wall", "stone", LAG_LX - LAG_W / 2.0 + 10.0, LAG_LY, 0.0, WALL_H, 20.0, LAG_D)
    f.box("lagoon_wall", "stone", LAG_LX + LAG_W / 2.0 - 10.0, LAG_LY, 0.0, WALL_H, 20.0, LAG_D)
    f.box("lagoon_wall", "stone", LAG_LX, LAG_LY - LAG_D / 2.0 + 10.0, 0.0, WALL_H, LAG_W - 40.0, 20.0)
    f.box("lagoon_wall", "stone", LAG_LX, LAG_LY + LAG_D / 2.0 - 10.0, 0.0, WALL_H, LAG_W - 40.0, 20.0)
    # wet dark band inside the walls at the waterline
    f.box("lagoon_wet", "sandwet", LAG_LX - LAG_W / 2.0 + 22.0, LAG_LY, WATER_T - 12.0, WATER_T + 2.0,
          4.0, LAG_D - 40.0)
    f.box("lagoon_wet", "sandwet", LAG_LX + LAG_W / 2.0 - 22.0, LAG_LY, WATER_T - 12.0, WATER_T + 2.0,
          4.0, LAG_D - 40.0)
    f.box("lagoon_wet", "sandwet", LAG_LX, LAG_LY + LAG_D / 2.0 - 22.0, WATER_T - 12.0, WATER_T + 2.0,
          LAG_W - 40.0, 4.0)
    # the water: one open slab, top below the coping
    f.box("lagoon_water", "water", LAG_LX, LAG_LY, FLOOR_T, WATER_T, LAG_W - 40.0, LAG_D - 40.0)
    # coping ring proud of the walls
    f.box("lagoon_coping", "white", LAG_LX - LAG_W / 2.0 - 10.0, LAG_LY, WALL_H, WALL_H + 7.0, 60.0, LAG_D + 80.0)
    f.box("lagoon_coping", "white", LAG_LX + LAG_W / 2.0 + 10.0, LAG_LY, WALL_H, WALL_H + 7.0, 60.0, LAG_D + 80.0)
    f.box("lagoon_coping", "white", LAG_LX, LAG_LY - LAG_D / 2.0 - 10.0, WALL_H, WALL_H + 7.0,
          LAG_W - 40.0, 60.0)
    f.box("lagoon_coping", "white", LAG_LX, LAG_LY + LAG_D / 2.0 + 10.0, WALL_H, WALL_H + 7.0,
          LAG_W - 40.0, 60.0)
    # reef shelves: three sand steps down the south edge into the deep flat
    for k in range(3):
        z0 = FLOOR_T + k * 30.0
        f.box("lagoon_shelf", "sand", LAG_LX, LAG_LY - LAG_D / 2.0 + 260.0 + k * 150.0,
              z0, z0 + 12.0, LAG_W - 200.0, 170.0)
    f.box("lagoon_shelf_wet", "sandwet", LAG_LX, LAG_LY - LAG_D / 2.0 + 260.0 + 2 * 150.0,
          FLOOR_T + 60.0, FLOOR_T + 64.0, LAG_W - 200.0, 170.0)
    # underwater glow discs on the walls (emissive only, no lights in the water)
    for ux in (-900.0, 0.0, 900.0):
        f.cyl("lagoon_uwlight", "glow_warm", LAG_LX + ux, LAG_LY - LAG_D / 2.0 + 24.0,
              FLOOR_T + 10.0, FLOOR_T + 12.0, 9.0)
        f.cyl("lagoon_uwlight", "glow_warm", LAG_LX + ux, LAG_LY + LAG_D / 2.0 - 24.0,
              FLOOR_T + 10.0, FLOOR_T + 12.0, 9.0)
    # entry steps over the south wall from the deck
    for k in range(3):
        f.box("lagoon_step", "white", LAG_LX - 700.0, LAG_LY - LAG_D / 2.0 - 95.0 - k * 55.0,
              k * 50.0, k * 50.0 + 16.0, 220.0, 60.0)
    # swim ladder down the inside of the south wall
    for sx in (-60.0, 60.0):
        f.cyl("lagoon_ladder", "steel", LAG_LX - 700.0 + sx, LAG_LY - LAG_D / 2.0 + 30.0,
              FLOOR_T, WALL_H + 60.0, 4.0)
    for z in (40.0, 80.0, 120.0):
        f.rod("lagoon_rung", "steel", LAG_LX - 700.0, LAG_LY - LAG_D / 2.0 + 30.0, z, 120.0, 3.0,
              yaw=0.0, pitch=90.0)
    bump("lagoons")


def staghorn(f, rng, lx, ly, z0, h, mk):
    """A branching staghorn coral: grey rock foot, branches splitting upward with pale tips."""
    f.ell("coral_foot", "rockdark", lx, ly, z0 + 8.0, 34.0, 30.0, 12.0)
    n = 6
    for k in range(n):
        a = k * 360.0 / n + rng.uniform(-14.0, 14.0)
        lean = rng.uniform(12.0, 30.0)
        l1 = h * rng.uniform(0.45, 0.6)
        bx, by = rel(lx, ly, a, math.sin(math.radians(lean)) * l1, 0.0)
        f.bar("coral_branch", mk, lx, ly, z0 + 10.0, bx, by, z0 + 10.0 + l1, 13.0)
        l2 = h - l1
        lean2 = lean + rng.uniform(8.0, 22.0)
        cx, cy = rel(bx, by, a, math.sin(math.radians(lean2)) * l2, 0.0)
        f.bar("coral_twig", mk, bx, by, z0 + 10.0 + l1, cx, cy, z0 + 10.0 + l1 + l2, 8.0)
        f.ell("coral_tip", "gelwhite", cx, cy, z0 + 10.0 + l1 + l2 + 4.0, 10.0, 10.0, 9.0)
    bump("staghorn corals")


def table_coral(f, rng, lx, ly, z0, r, mk):
    """A table coral: stem, flat disc top and rim knobs."""
    f.cyl("coral_stem", "rockdark", lx, ly, z0, z0 + 55.0, 16.0)
    f.cyl("coral_table", mk, lx, ly, z0 + 55.0, z0 + 68.0, r)
    for k in range(8):
        a = k * 45.0 + rng.uniform(-8.0, 8.0)
        kx, ky = rel(lx, ly, a, r - 6.0, 0.0)
        f.ell("coral_knob", mk, kx, ky, z0 + 72.0, 12.0, 12.0, 10.0)
    bump("table corals")


def sea_fan(f, rng, lx, ly, z0, r, mk):
    """A sea fan: two thin crossing vertical fans on a rock foot."""
    f.ell("coral_foot", "rockdark", lx, ly, z0 + 6.0, 22.0, 20.0, 9.0)
    f.cyl("coral_stem", mk, lx, ly, z0 + 8.0, z0 + 30.0, 7.0)
    f.ell("coral_fan", mk, lx, ly, z0 + 30.0 + r * 0.7, r, 10.0, r * 0.75, yaw=rng.uniform(0.0, 180.0))
    f.ell("coral_fan", mk, lx, ly, z0 + 30.0 + r * 0.55, r * 0.7, 9.0, r * 0.6,
          yaw=rng.uniform(0.0, 180.0))
    bump("sea fans")


def bommie(f, rng, lx, ly, z0, r, mk):
    """A rock bommie with coral heads growing on top."""
    f.ell("coral_rock", "rock", lx, ly, z0 + r * 0.35, r, r * 0.85, r * 0.5)
    f.ell("coral_rock", "rockdark", lx + r * 0.3, ly - r * 0.2, z0 + r * 0.7, r * 0.55, r * 0.5, r * 0.35)
    for k in range(6):
        a = rng.uniform(0.0, 360.0)
        d = rng.uniform(0.0, r * 0.6)
        kx, ky = rel(lx, ly, a, d, 0.0)
        f.ell("coral_head", mk, kx, ky, z0 + r * 0.75 + rng.uniform(0.0, 18.0),
              rng.uniform(10.0, 20.0), rng.uniform(10.0, 20.0), rng.uniform(9.0, 16.0))
    bump("bommies")


def anemone(f, rng, lx, ly, z0, mk):
    """An anemone tuft: tentacle cones round a pale mouth on a small rock."""
    f.ell("coral_foot", "rockdark", lx, ly, z0 + 5.0, 20.0, 18.0, 8.0)
    for k in range(10):
        a = k * 36.0 + rng.uniform(-10.0, 10.0)
        d = rng.uniform(4.0, 16.0)
        kx, ky = rel(lx, ly, a, d, 0.0)
        f.cone("coral_tentacle", mk, kx, ky, z0 + 8.0, z0 + rng.uniform(26.0, 40.0), 5.5)
    f.ell("coral_mouth", "gelwhite", lx, ly, z0 + 14.0, 9.0, 9.0, 6.0)
    bump("anemones")


def seagrass(f, rng, lx, ly, z0):
    """A sea-grass tuft: five thin leaning blades."""
    for k in range(5):
        a = rng.uniform(0.0, 360.0)
        h = rng.uniform(45.0, 95.0)
        lean = rng.uniform(6.0, 18.0)
        ex, ey = rel(lx, ly, a, math.sin(math.radians(lean)) * h, 0.0)
        f.bar("grass_blade", "seagrass", lx, ly, z0, ex, ey, z0 + h, 4.5)
    bump("seagrass tufts")


def build_corals(f, rng):
    """Coral shapes across the lagoon floor, kept below the water top and off the platform."""
    makers = ["staghorn", "table", "fan", "bommie", "anemone", "grass"]
    mats = ["coral_orange", "coral_pink", "coral_purple", "coral_teal", "coral_lime"]
    spots = []
    gx = LAG_LX - LAG_W / 2.0 + 350.0
    while gx <= LAG_LX + LAG_W / 2.0 - 350.0:
        gy = LAG_LY - LAG_D / 2.0 + 750.0
        while gy <= LAG_LY + LAG_D / 2.0 - 350.0:
            if not (abs(gx - PLAT_LX) < PLAT_W / 2.0 + 300.0 and abs(gy - PLAT_LY) < PLAT_D / 2.0 + 300.0):
                spots.append((gx + rng.uniform(-90.0, 90.0), gy + rng.uniform(-90.0, 90.0)))
            gy += 430.0
        gx += 460.0
    for i, (lx, ly) in enumerate(spots):
        kind = makers[(i + rng.randint(0, 2)) % len(makers)]
        mk = mats[(i * 2 + rng.randint(0, 1)) % len(mats)]
        if kind == "staghorn":
            staghorn(f, rng, lx, ly, FLOOR_T, rng.uniform(80.0, 110.0), mk)
        elif kind == "table":
            table_coral(f, rng, lx, ly, FLOOR_T, rng.uniform(55.0, 85.0), mk)
        elif kind == "fan":
            sea_fan(f, rng, lx, ly, FLOOR_T, rng.uniform(55.0, 80.0), mk)
        elif kind == "bommie":
            bommie(f, rng, lx, ly, FLOOR_T, rng.uniform(45.0, 70.0), mk)
        elif kind == "anemone":
            anemone(f, rng, lx, ly, FLOOR_T, mk)
        else:
            seagrass(f, rng, lx, ly, FLOOR_T)
    # shells and starfish on the top reef shelf (its top is at FLOOR_T + 72)
    for k in range(6):
        sx = LAG_LX + rng.uniform(-LAG_W / 2.0 + 300.0, LAG_W / 2.0 - 300.0)
        sy = LAG_LY - LAG_D / 2.0 + 440.0 + rng.uniform(0.0, 160.0)
        f.ell("shell", "gelwhite", sx, sy, FLOOR_T + 77.0, 12.0, 9.0, 7.0, yaw=rng.uniform(0.0, 180.0))
    for k in range(3):
        sx = LAG_LX + rng.uniform(-LAG_W / 2.0 + 400.0, LAG_W / 2.0 - 400.0)
        sy = LAG_LY - LAG_D / 2.0 + 440.0 + rng.uniform(0.0, 160.0)
        a0 = rng.uniform(0.0, 72.0)
        f.ell("starfish", "buoy", sx, sy, FLOOR_T + 75.0, 14.0, 14.0, 6.0)
        for a in range(5):
            ax, ay = rel(sx, sy, a0 + a * 72.0, 26.0, 0.0)
            f.boxc("starfish", "buoy", ax, ay, FLOOR_T + 74.0, 30.0, 11.0, 7.0, yaw=a0 + a * 72.0)


def build_platform(f):
    """The floating platform moored in the lagoon: pontoons, deck, ladder, bench, umbrella, dive flag."""
    for sy in (-1.0, 1.0):
        f.box("plat_pontoon", "ext_black", PLAT_LX, PLAT_LY + sy * (PLAT_D / 2.0 - 40.0),
              WATER_T - 55.0, WATER_T - 5.0, PLAT_W, 80.0)
        f.box("plat_bow", "ext_black", PLAT_LX + PLAT_W / 2.0 + 25.0, PLAT_LY + sy * (PLAT_D / 2.0 - 40.0),
              WATER_T - 55.0, WATER_T - 5.0, 90.0, 80.0, yaw=30.0)
    n = max(3, int(PLAT_W / 32.0))
    pw = PLAT_W / n
    for i in range(n):
        shade = "pavers" if i % 2 else "white"
        f.box("plat_plank", shade, PLAT_LX - PLAT_W / 2.0 + pw * (i + 0.5), PLAT_LY,
              WATER_T - 5.0, WATER_T + 3.0, pw + 1.5, PLAT_D)
    for sx in (-1.0, 1.0):
        f.box("plat_cleat", "steel", PLAT_LX + sx * (PLAT_W / 2.0 - 30.0), PLAT_LY - PLAT_D / 2.0 + 20.0,
              WATER_T + 3.0, WATER_T + 15.0, 24.0, 10.0)
    # swim ladder down the east side into the water
    for sz in (-1.0, 1.0):
        f.cyl("plat_ladder", "steel", PLAT_LX + PLAT_W / 2.0 + 18.0, PLAT_LY + sz * 45.0,
              WATER_T - 90.0, WATER_T + 55.0, 4.0)
    for z in (WATER_T - 70.0, WATER_T - 30.0, WATER_T + 10.0):
        f.rod("plat_rung", "steel", PLAT_LX + PLAT_W / 2.0 + 18.0, PLAT_LY, z, 90.0, 3.0,
              yaw=0.0, pitch=0.0, roll=90.0)
    # bench, umbrella and dive flag on deck
    bf = f.sub(PLAT_LX - 120.0, PLAT_LY + 60.0, 90.0, WATER_T + 3.0)
    bf.box("plat_bench", "timber", 0.0, 0.0, 40.0, 48.0, 180.0, 50.0)
    for dx, dy in ((-80.0, -20.0), (-80.0, 20.0), (80.0, -20.0), (80.0, 20.0)):
        bf.box("plat_leg", "darkmetal", dx, dy, 0.0, 40.0, 5.0, 5.0)
    uf = f.sub(PLAT_LX + 140.0, PLAT_LY - 60.0, 0.0, WATER_T + 3.0)
    uf.cyl("plat_umb_pole", "steel", 0.0, 0.0, 0.0, 250.0, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(0.0, 0.0, a, 62.0, 0.0)
        uf.boxc("plat_umb_panel", "umbrella", cx, cy, 232.0, 130.0, 100.0, 2.0, yaw=a, pitch=-16.0)
    uf.cyl("plat_umb_finial", "steel", 0.0, 0.0, 248.0, 262.0, 4.0)
    ff = f.sub(PLAT_LX - PLAT_W / 2.0 + 40.0, PLAT_LY - PLAT_D / 2.0 + 40.0, 0.0, WATER_T + 3.0)
    ff.cyl("plat_flag_pole", "steel", 0.0, 0.0, 0.0, 190.0, 3.0)
    ff.box("plat_flag", "flag_red", 55.0, 0.0, 140.0, 190.0, 100.0, 2.0, 60.0)
    ff.box("plat_flag_cross", "white", 55.0, 0.0, 140.0, 190.0, 104.0, 2.2, yaw=35.0)
    # mooring lines from the platform corners to bollards on the lagoon coping
    for sx in (-1.0, 1.0):
        x0, y0 = f.world(PLAT_LX + sx * PLAT_W / 2.0, PLAT_LY - PLAT_D / 2.0)
        x1, y1 = f.world(LAG_LX + sx * (LAG_W / 2.0 - 60.0), LAG_LY - LAG_D / 2.0 + 60.0)
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy)
        if ln > 10.0:
            yaw = math.degrees(math.atan2(dy, dx))
            f.b.box("plat_mooring", "ext_black", (x0 + x1) / 2.0, (y0 + y1) / 2.0,
                    f.oz + WATER_T - 18.0, ln, 3.0, 3.0, yaw, -8.0)
    bump("floating platforms")


def build_buoys(f):
    """Marker buoys ringing the swim area with sagging rope lines, floating on the water."""
    n = 8
    pts = []
    for k in range(n):
        a = math.radians(k * 360.0 / n)
        lx = LAG_LX + math.cos(a) * (LAG_W / 2.0 - 260.0)
        ly = LAG_LY + math.sin(a) * (LAG_D / 2.0 - 260.0)
        pts.append((lx, ly))
        f.ell("buoy_float", "buoy", lx, ly, WATER_T - 6.0, 28.0, 28.0, 24.0)
        f.cyl("buoy_band", "white", lx, ly, WATER_T + 2.0, WATER_T + 14.0, 20.0)
        f.cyl("buoy_pole", "darkmetal", lx, ly, WATER_T + 14.0, WATER_T + 90.0, 3.0)
        f.boxc("buoy_flag", "flag_red", lx + 22.0, ly, WATER_T + 74.0, 40.0, 2.0, 26.0)
        f.cyl("buoy_light", "bulb_amber", lx, ly, WATER_T + 90.0, WATER_T + 100.0, 6.0)
    for k in range(n):
        (x0, y0), (x1, y1) = pts[k], pts[(k + 1) % n]
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        for (ax, ay, bx, by) in (((x0, y0), (mx, my)), ((mx, my), (x1, y1))):
            wx0, wy0 = f.world(ax, ay)
            wx1, wy1 = f.world(bx, by)
            dx, dy = wx1 - wx0, wy1 - wy0
            ln = math.hypot(dx, dy)
            if ln < 1.0:
                continue
            yaw = math.degrees(math.atan2(dy, dx))
            sag = -6.0 if (ax, ay) == (mx, my) or (bx, by) == (mx, my) else 0.0
            f.b.box("buoy_rope", "ext_black", (wx0 + wx1) / 2.0, (wy0 + wy1) / 2.0,
                    f.oz + WATER_T - 22.0 + sag / 2.0, ln, 2.5, 2.5, yaw, 2.0)
    bump("buoy rings")


def sign_panel(f, name, sub, lx, ly, zc, yaw=0.0, size=30.0):
    plen = min(760.0, max(330.0, len(name) * size * 0.72 + 90.0))
    for sgn in (-1.0, 1.0):
        f.box("sign_post", "darkmetal", lx - 6.0, ly + sgn * (plen / 2.0 - 20.0), 0.0, zc + 100.0, 10.0, 10.0)
    f.box("sign_blade", "timber", lx, ly, zc - 42.0, zc + 42.0, 8.0, plen)
    f.box("sign_led", "glow_warm", lx + 5.0, ly, zc - 46.0, zc - 42.0, 2.0, plen - 24.0)
    tag = "sign_" + name[:12].replace(" ", "_").lower()
    f.text(tag, name, lx + 8.0, ly, zc, size, (255, 226, 180), yaw=yaw)
    f.text(tag + "_b", name, lx - 13.0, ly, zc, size, (255, 226, 180), yaw=yaw + 180.0)
    f.text(tag + "_sub", sub, lx + 8.0, ly, zc - 62.0, size - 12.0, (255, 226, 180), yaw=yaw)


def build_hut(f, rng, name):
    """The gear hut: timber posts, slatted roof, counter, mask/snorkel/fin racks, lit sign."""
    hx, hy = 1900.0, -900.0
    hf = f.sub(hx, hy, 0.0, 0.0)
    hf.box("hut_floor", "timber", 0.0, 0.0, 0.0, 10.0, 900.0, 700.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            hf.box("hut_post", "timber", sx * 420.0, sy * 320.0, 10.0, 300.0, 12.0, 12.0)
    hf.box("hut_back", "timber", -430.0, 0.0, 10.0, 300.0, 10.0, 660.0)
    for k in range(9):  # slatted roof sloping down to the back
        hf.box("hut_slat", "timber", -40.0 + k * 10.0, 0.0, 336.0 - k * 4.0, 342.0 - k * 4.0, 60.0, 760.0,
               pitch=0.0, roll=0.0)
    hf.box("hut_beam", "timber", 420.0, 0.0, 292.0, 304.0, 14.0, 700.0)
    # counter with a stone top, foot rail and stools
    hf.box("hut_counter", "timber", 250.0, 0.0, 10.0, 102.0, 74.0, 480.0)
    hf.box("hut_top", "white", 250.0, 0.0, 102.0, 109.0, 104.0, 508.0)
    hf.box("hut_rail", "brass", 296.0, 0.0, 26.0, 31.0, 5.0, 440.0)
    for sy in (-160.0, 0.0, 160.0):
        ly = sy
        hf.cyl("hut_stool_base", "steel", 360.0, ly, 0.0, 4.0, 16.0)
        hf.cyl("hut_stool_stem", "steel", 360.0, ly, 4.0, 68.0, 4.0)
        hf.cyl("hut_stool_seat", "umbrella", 360.0, ly, 68.0, 76.0, 22.0)
    # back-wall shelves with masks (dark frames, glass fronts) and snorkel tubes
    for zi in (140.0, 195.0):
        hf.box("hut_shelf", "steel", -400.0, 0.0, zi, zi + 3.0, 40.0, 560.0)
        ly = -240.0
        k = 0
        while ly <= 240.0:
            hf.box("hut_mask", "ext_black", -400.0, ly, zi + 3.0, zi + 22.0, 30.0, 24.0)
            hf.box("hut_lens", "glass", -384.0, ly, zi + 5.0, zi + 20.0, 3.0, 20.0)
            hf.cyl("hut_snorkel", ("buoy", "coral_teal", "coral_lime")[k % 3], -414.0, ly + 20.0,
                   zi + 3.0, zi + 42.0, 3.0)
            bump("masks")
            ly += 80.0
            k += 1
    # fin pairs leaning on the side wall
    for k in range(4):
        fy = -240.0 + k * 160.0
        for off in (-14.0, 14.0):
            hf.box("hut_fin", ("awning", "darkmetal", "buoy", "coral_teal")[k % 4],
                   430.0, fy + off, 10.0, 110.0, 8.0, 90.0, yaw=0.0, pitch=-12.0)
        bump("fin pairs")
    # menu board and lantern glow under the roof, one warm light
    hf.box("hut_menu", "menu", -424.0, 200.0, 220.0, 280.0, 2.0, 200.0)
    hf.box("hut_menu_line", "ext_black", -422.0, 200.0, 250.0, 254.0, 1.0, 160.0)
    hf.box("hut_menu_line", "ext_black", -422.0, 200.0, 236.0, 240.0, 1.0, 160.0)
    hf.box("hut_glow", "glow_warm", 0.0, 0.0, 300.0, 302.0, 300.0, 300.0)
    hf.light("hut_light", 0.0, 0.0, 280.0, 600.0, 1100.0, (255, 214, 170))
    sign_panel(hf, name, "SNORKEL RENTALS", 0.0, 0.0, 380.0, yaw=90.0, size=30.0)
    bump("gear huts")


def palm(f, rng, lx, ly, z0, h):
    segs = 7
    sh = (h - 60.0) / segs
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        f.cyl("palm_ring", "bark", x + dx, y + dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh, r + 2.5)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    f.ell("palm_head", "bark", x, y, top + 20.0, 34.0, 34.0, 55.0)
    n = 14
    for k in range(n):
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(320.0, 400.0)
        p = rng.uniform(-5.0, 30.0) if k % 3 == 0 else -rng.uniform(5.0, 30.0)
        p2 = p - rng.uniform(25.0, 40.0)
        l1, l2 = ln * 0.52, ln * 0.52
        rl = rng.uniform(-12.0, 12.0)
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
        f.boxc("palm_frond", "seagrass", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0,
               l1, 64.0, 4.0, yaw=a, pitch=p, roll=rl)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 40.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "seagrass", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0,
               l2, 40.0, 4.0, yaw=a, pitch=p2, roll=rl)
    f.cyl("palm_uplight", "glow_warm", lx, ly, -1.0, 4.0, 18.0)
    bump("palms")


def planter_bed(f, rng, lx, ly, z0, length, width):
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "rock", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", "coral_pink", x + 18.0, ly - width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def lamp_post(f, lx, ly, z0, h=420.0, light=False):
    f.cyl("lamp_base", "ext_black", lx, ly, z0 - 2.0, z0 + 14.0, 16.0)
    f.cyl("lamp_pole", "ext_black", lx, ly, z0 + 12.0, z0 + h - 40.0, 5.5)
    f.box("lamp_head", "darkmetal", lx + 36.0, ly, z0 + h - 46.0, z0 + h - 34.0, 34.0, 16.0)
    f.box("lamp_glow", "glow_warm", lx + 36.0, ly, z0 + h - 47.4, z0 + h - 46.0, 30.0, 12.0)
    if light:
        f.light("path_light", lx, ly, z0 + h - 60.0, 420.0, 700.0, (255, 210, 160))
    bump("lamps")


def tiki_torch(f, lx, ly, z0):
    f.cyl("tiki_pole", "bark", lx, ly, z0, z0 + 185.0, 3.5)
    f.cyl("tiki_cup", "ext_black", lx, ly, z0 + 185.0, z0 + 200.0, 9.0)
    f.cone("tiki_flame", "bulb_amber", lx, ly, z0 + 215.0, z0 + 245.0, 8.0)
    f.cone("tiki_flame", "bulb_warm", lx + 3.0, ly - 2.0, z0 + 211.0, z0 + 233.0, 5.0)
    bump("tiki torches")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("festoon_wire", "ext_black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("festoon_holder", "ext_black", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


def build_dressing(f, rng):
    """Palms, beds, torches, lamps, entry sign, fire-pit lounge and festoon lights on the deck."""
    for (lx, ly) in ((-2400.0, -1500.0), (2400.0, -1500.0), (-2400.0, 1500.0), (2400.0, 1500.0),
                     (600.0, 1500.0), (-1900.0, 1500.0)):
        palm(f, rng, lx + rng.uniform(-60.0, 60.0), ly + rng.uniform(-60.0, 60.0), 0.0,
             rng.uniform(560.0, 680.0))
    planter_bed(f, rng, 600.0, -1500.0, 0.0, 700.0, 160.0)
    planter_bed(f, rng, -1900.0, -1500.0, 0.0, 700.0, 160.0)
    for (lx, ly) in ((-1400.0, -1620.0), (-200.0, -1620.0), (1000.0, -1620.0),
                     (-1400.0, 1620.0), (1200.0, 1620.0)):
        tiki_torch(f, lx, ly, 0.0)
    lamp_post(f, -2620.0, 0.0, 0.0, light=True)
    lamp_post(f, 2620.0, 0.0, 0.0, light=False)
    # entry sign at the south deck edge
    sign_panel(f, "CORAL REEF LAGOON", "SWIM AT YOUR LEISURE", 300.0, -1720.0, 250.0, yaw=0.0, size=26.0)
    # fire-pit lounge on the north-east deck
    lf = f.sub(1900.0, 900.0, 0.0, 0.0)
    for k in range(10):
        a = math.radians(k * 36.0)
        lf.box("fire_stone", "stone", 85.0 * math.cos(a), 85.0 * math.sin(a), 0.0, 30.0,
               26.0, 44.0, yaw=math.degrees(a) + 90.0)
    lf.cyl("fire_bowl", "ext_black", 0.0, 0.0, 0.0, 36.0, 52.0)
    lf.cyl("fire_coal", "ext_black", 0.0, 0.0, 36.0, 42.0, 44.0)
    lf.cone("fire_flame", "bulb_amber", 0.0, 0.0, 60.0, 118.0, 17.0)
    lf.cone("fire_flame", "bulb_warm", 6.0, -4.0, 59.0, 99.0, 10.0)
    lf.light("fire_light", 0.0, 0.0, 150.0, 500.0, 800.0, (255, 170, 90))
    for k, (sx, sy) in enumerate(((-190.0, 0.0), (190.0, 0.0), (0.0, -190.0))):
        sf = lf.sub(sx, sy, (90.0 if k < 2 else 0.0) + (180.0 if sx < 0 else 0.0), 0.0)
        sf.box("sofa_base", "darkmetal", 0.0, 0.0, 18.0, 40.0, 200.0, 90.0)
        sf.box("sofa_seat", "umbrella", 0.0, 0.0, 40.0, 56.0, 190.0, 84.0)
        sf.box("sofa_back", "umbrella", -48.0, 0.0, 40.0, 100.0, 20.0, 90.0)
    # lifeguard chair by the lagoon steps
    gf = f.sub(LAG_LX - 1050.0, LAG_LY - LAG_D / 2.0 - 420.0, 0.0, 0.0)
    for u, v in ((-70.0, -60.0), (70.0, -60.0), (-70.0, 60.0), (70.0, 60.0)):
        gf.bar("guard_leg", "white", u * 1.35, v * 1.35, 0.0, u, v, 265.0, 9.0)
    for z in (70.0, 130.0, 190.0):
        gf.bar("guard_rung", "white", 0.0, -81.0, z, 0.0, 81.0, z, 4.0)
    gf.box("guard_seat", "white", 0.0, 0.0, 265.0, 275.0, 170.0, 150.0)
    gf.box("guard_pad", "awning", 0.0, 0.0, 275.0, 287.0, 150.0, 130.0)
    gf.box("guard_back", "white", -80.0, 0.0, 287.0, 357.0, 10.0, 150.0)
    # festoon poles round the lounge, wires with bulbs between the tops
    tops = []
    for lx, ly in ((1300.0, 400.0), (2500.0, 400.0), (1300.0, 1400.0), (2500.0, 1400.0)):
        f.cyl("festoon_pole", "darkmetal", lx, ly, 0.0, 320.0, 5.0)
        f.boxc("festoon_cap", "bulb_warm", lx, ly, 324.0, 10.0, 10.0, 8.0)
        x, y = f.world(lx, ly)
        tops.append((x, y, f.oz + 310.0))
    for a, c in zip(tops, tops[1:] + tops[:1]):
        festoon(f.b, a[0], a[1], a[2], c[0], c[1], c[2])
    bump("dressing")


def build_site(master, clear, cx, cy, name, seed):
    """Queue one reef site centred at (cx, cy) into master. Returns (True, deckz) or (False, reason)."""
    tmp = Batch()
    rng = random.Random(seed)
    f = Frame(tmp, cx, cy, 0.0, 0.0)
    # find the deck height from the ground under the site
    glo, ghi = None, None
    x = cx - SITE_W / 2.0
    while x <= cx + SITE_W / 2.0 + 1.0:
        y = cy - SITE_D / 2.0
        while y <= cy + SITE_D / 2.0 + 1.0:
            z = clear.ground(x, y)
            if z is None:
                return False, "ground vanished at (%.0f, %.0f)" % (x, y)
            glo = z if glo is None else min(glo, z)
            ghi = z if ghi is None else max(ghi, z)
            y += GRID
        x += GRID
    deckz = build_plinth(f, SITE_W, SITE_D, glo, ghi)
    f.oz = deckz
    build_lagoon(f, rng)
    build_corals(f, rng)
    build_platform(f)
    build_buoys(f)
    build_hut(f, rng, name)
    build_dressing(f, rng)
    # shrubs tucked in the planter beds (real shrub mesh, scaled to bed size)
    for (lx, ly) in ((400.0, -1500.0), (800.0, -1500.0), (-2100.0, -1500.0), (-1700.0, -1500.0)):
        x, y = f.world(lx, ly)
        tmp.mesh("shrub_a", SHRUB_MESH, M["seagrass"], x, y, f.oz + 40.0, yaw=rng.uniform(0.0, 360.0),
                 sx=0.9, sy=0.9, sz=0.9)
    master.merge(tmp)
    return True, deckz


def run():
    build_materials()
    # destroy only this job's own actors, after materials load
    doomed = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in doomed:
        ea.destroy_actor(a)
    log("removed %d old %s actors" % (len(doomed), P))
    clear = CC.Clearance(own_prefix=P, log=log)
    try:
        blocks = DP.theme_blocks("resort")
    except Exception as e:  # noqa: BLE001
        log("theme_blocks(resort) failed: %s" % e)
        return
    log("resort blocks: %d (%s)" % (len(blocks), ", ".join(blocks)))
    master = Batch()
    made = 0
    for bi, name in enumerate(blocks):
        if made >= MAX_SITES:
            break
        try:
            x0, x1, y0, y1 = OP.block(name)
        except Exception as e:  # noqa: BLE001
            log("block %s: no rect (%s), skipped" % (name, e))
            continue
        cx0, cy0 = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        hx = (x1 - x0) / 2.0 - EDGE_KEEP - SITE_W / 2.0
        hy = (y1 - y0) / 2.0 - EDGE_KEEP - SITE_D / 2.0
        if hx < 0 or hy < 0:
            log("block %s: buildable square too small, skipped" % name)
            continue
        placed = False
        for (cx, cy) in ((cx0, cy0), (cx0 - min(hx, 1000.0), cy0), (cx0 + min(hx, 1000.0), cy0),
                         (cx0, cy0 - min(hy, 1000.0)), (cx0, cy0 + min(hy, 1000.0))):
            ok = check_candidate(clear, cx, cy)
            if ok[0] is True:
                _, glo, ghi, _ = ok
                deckz = ghi + 31.0
                if not clear.is_clear(cx - SITE_W / 2.0 - 150.0, cx + SITE_W / 2.0 + 150.0,
                                      cy - SITE_D / 2.0 - 150.0, cy + SITE_D / 2.0 + 150.0,
                                      glo - 150.0, deckz + 900.0, margin=50.0,
                                      what="reef site on %s" % name):
                    continue
                snap = master.snapshot()
                done, info = build_site(master, clear, cx, cy, NAMES[made % len(NAMES)],
                                        702000 + bi * 977 + made * 131)
                if done is True:
                    if not clear.claim(cx - SITE_W / 2.0 - 150.0, cx + SITE_W / 2.0 + 150.0,
                                       cy - SITE_D / 2.0 - 150.0, cy + SITE_D / 2.0 + 150.0,
                                       glo - 150.0, info + 900.0):
                        master.rollback(snap)
                        log("block %s: claim failed after build, rolled back" % name)
                        continue
                    made += 1
                    placed = True
                    log("reef %d on block %s at (%.0f, %.0f), deck %.0f"
                        % (made, name, cx, cy, info))
                    break
                log("block %s at (%.0f, %.0f): %s" % (name, cx, cy, info))
            else:
                log("block %s at (%.0f, %.0f): %s" % (name, cx, cy, ok[1]))
        if not placed:
            log("block %s: no candidate fit, skipped" % name)
    master.flush()
    log("reefs built: %d; instances: %s" % (made, COUNT))
    for k in sorted(COUNT):
        log("  %s: %s" % (k, COUNT[k]))


LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

try:
    run()
except Exception:
    LOG.append(traceback.format_exc())
    print(traceback.format_exc())

try:
    with open(LOG_PATH, "w") as fh:
        fh.write("\n".join(LOG) + "\n")
except Exception as e:  # noqa: BLE001
    print("could not write log: %s" % e)
