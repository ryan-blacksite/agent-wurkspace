"""par_shave_ice_stands_beach_v2 (SWARM.md job 1092, label prefix psisb2x_, folder City/Paradise/ShaveIceStandsBeach2).

Ryan's request, word for word (SWARM.md row 1092): "Beach shave ice stands (requeued): bright
Hawaiian stands with picnic tables and shade sails".

What it builds (found at run time, nothing guessed in advance): up to four bright Hawaiian
shave-ice stands on the bayfront beach decks (the west deck land/water bands and the south deck
from beach_bayfront.py / hang_beach_club.py), wherever the ground is dry, flat deck and clear.
Each stand is a sand-tint paver pad with a stone skirt, carrying:
  - a shave-ice kiosk: teal booth with a coral-and-white striped canopy on navy posts, a pale
    stone counter with a brass foot rail and a warm LED strip, syrup bottle rows (five island
    flavours), stacked cups, a menu board and a lit invented-name fascia sign facing the water;
  - two picnic tables with benches (sun-yellow tops, coral benches);
  - a shade sail on four dark poles over the tables (cream sail with a coral trim band);
  - four tiki torches round the pad (two carrying a real warm light each stand: one at the
    kiosk, one under the sail), festoon poles with string lights and emissive bulbs;
  - two planters with shrubs, a waste bin, and one palm where the kit mesh exists.
Repeated parts are instanced (one ISM actor per part+material, the Batch pattern); signs are
lit TextRender actors; lights are shadowless point lights (one per stand). No people.

Where: only on traced dry deck ground (z above the bay water level, flat within tolerance),
never on another job's pieces. Every site is checked with city_clear.Clearance (is_clear) and
claimed after building; a blocked site is skipped and logged. The south-deck candidates sit
inside city_clear's coarse WATER rectangle, so the water rule is waived for the known dry deck
strip only (the beach_bayfront.py recipe): every site must still trace solid ground above the
water level or it is rejected.

Safety: the only actors ever destroyed are psisb2x_* from a previous run of this script
(destroyed after every reused asset has loaded and every new material is made, so a missing
asset leaves the old build intact). Nothing existing is moved, hidden, re-materialled or
deleted. New materials live only in /Game/City/Paradise/ShaveIceStandsBeach2.

Run in the live editor (PC session only):
    py "Scripts/par_shave_ice_stands_beach_v2.py"
Log: par_shave_ice_stands_beach_v2.txt next to this script. Safe to re-run (destroys only psisb2x_* first).
Model: Muse Spark 1.3
"""

import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

P = "psisb2x_"
FOLDER = "City/Paradise/ShaveIceStandsBeach2"
GAME = "/Game/City/Paradise/ShaveIceStandsBeach2"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary

# Site numbers ---------------------------------------------------------------
PAD_W, PAD_D = 1500.0, 1100.0   # paver pad (15 x 11 m)
RIM = 60.0                      # stone skirt runs this far past the pad
PAD_OVER = 6.0                  # pad top sits this far over the highest traced ground
SKIRT_BELOW = 80.0              # skirt starts this far under the lowest ground
GRID = 200.0                    # ground-scan pitch under a pad
MARGIN = 100.0                  # clearance margin round the skirt
SITE_H = 800.0                  # build height claimed over the ground (sail tops it)
MAX_RANGE = 40.0                # max traced-ground spread under one pad (decks are flat)
MIN_DRY_Z = -3742.0             # bay water is z -3750; every trace under a pad must clear this
MAX_STANDS = 4

# Candidate centres (x, y, yaw, note). West-deck bands face east (+x, yaw 0);
# south-deck band faces north (-y, yaw -90). Spots that are taken are skipped.
CANDIDATES = [
    (6150.0, -7500.0, 0.0, "west deck north"),
    (6350.0, -4500.0, 0.0, "west deck mid-north"),
    (6150.0, -1500.0, 0.0, "west deck mid"),
    (6350.0, 1500.0, 0.0, "west deck mid-south"),
    (6150.0, 4500.0, 0.0, "west deck south"),
    (9000.0, -9450.0, -90.0, "south deck west"),
    (12000.0, -9450.0, -90.0, "south deck mid-west"),
    (15000.0, -9450.0, -90.0, "south deck mid"),
    (18000.0, -9450.0, -90.0, "south deck mid-east"),
    (21000.0, -9450.0, -90.0, "south deck east"),
]

# Invented names only (never a real business).
NAMES = ["HONU SHAVE ICE", "NALU ICE", "KAI KAI FROST", "MAUNA SNOW"]

LOG = []
COUNT = {}
SKIPPED = []
M = {}
TEXTS = []    # (label, text, x, y, z, yaw, size, rgb) spawned after the flush
LIGHTS = []   # (label, x, y, z, intensity, radius, rgb) spawned after the flush
_used = set()


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def uniq(base):
    n = base
    k = 2
    while n in _used:
        n = f"{base}_{k}"
        k += 1
    _used.add(n)
    return n


def tf(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def loc_xy(x, y, yaw, lx, ly):
    """Local (lx forward, ly left) on an object at (x, y, yaw)."""
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(label if label.startswith(P) else P + label)  # first: still cleaned up
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m_ in enumerate(mat_list or []):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns
        if _m is not None:
            base = _m.get_base_material()
            if base is not None:
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by (material key, mesh, shadow) in world space and flushes to ISM actors."""

    def __init__(self):
        self.q = {}

    def add(self, mk, mesh, t, shadow=True):
        self.q.setdefault((mk, mesh, shadow), []).append(t)

    def box(self, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        """A box centred at (x, y, z), sizes in cm, never a zero-size piece."""
        if min(sx, sy, sz) < 0.5:
            return
        self.add(mk, CUBE, tf(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0), shadow)

    def cyl(self, mk, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.3:
            return
        self.add(mk, CYL, tf(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def sph(self, mk, x, y, z, rx, ry, rz, yaw=0.0, shadow=False):
        if min(rx, ry, rz) < 0.3:
            return
        self.add(mk, SPHERE, tf(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def mesh(self, path, x, y, z, yaw=0.0, s=1.0, shadow=True):
        """An existing kit mesh with its own materials (mk None): palms and shrubs."""
        self.add(None, path, tf(x, y, z, yaw, 0.0, 0.0, s, s, s), shadow)

    def bar(self, mk, x0, y0, z0, x1, y1, z1, thick, shadow=True):
        """A square-section bar from one world point to another (rails, braces, wires)."""
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        horiz = math.hypot(dx, dy)
        ln = math.hypot(horiz, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx)) if horiz > 0.01 else 0.0
        pitch = -math.degrees(math.atan2(dz, horiz)) if horiz > 0.01 else (90.0 if dz < 0 else -90.0)
        self.box(mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                 ln, thick, thick, yaw=yaw, pitch=pitch, shadow=shadow)

    def flush(self):
        n = 0
        for (mk, mesh, shadow) in sorted(self.q, key=lambda k: (str(k[0]), k[1], str(k[2]))):
            ts = self.q[(mk, mesh, shadow)]
            if not ts:
                continue
            short = mesh.split("/")[-1].replace("SM_", "")
            label = f"{mk or 'own'}_{short}" + ("" if shadow else "_ns")
            ism_actor(P + uniq(label), mesh, [M[mk]] if mk else [], ts, shadow)
            n += len(ts)
        k = len([1 for v in self.q.values() if v])
        self.q = {}
        log(f"flushed {n} instances into {k} ISM actors")
        return k, n


B = Batch()


# ------------------------------------------------------------------ materials
# key: (asset name, rgb linear, roughness, metallic, emissive gain). All new, all in GAME.
NEW_MATS = {
    "deck": ("M_Psisb2x_Deck", (0.55, 0.47, 0.34), 0.90, 0.0, 0.0),
    "skirt": ("M_Psisb2x_Skirt", (0.80, 0.78, 0.72), 0.85, 0.0, 0.0),
    "kiosk_teal": ("M_Psisb2x_Teal", (0.01, 0.32, 0.33), 0.60, 0.0, 0.0),
    "kiosk_coral": ("M_Psisb2x_Coral", (0.65, 0.16, 0.11), 0.60, 0.0, 0.0),
    "canopy_white": ("M_Psisb2x_CanopyWhite", (0.85, 0.83, 0.78), 0.90, 0.0, 0.0),
    "trim_navy": ("M_Psisb2x_Navy", (0.015, 0.05, 0.14), 0.55, 0.1, 0.0),
    "counter_top": ("M_Psisb2x_CounterTop", (0.78, 0.76, 0.70), 0.35, 0.0, 0.0),
    "led_warm": ("M_Psisb2x_LedWarm", (1.0, 0.62, 0.30), 0.40, 0.0, 6.0),
    "bulb_warm": ("M_Psisb2x_BulbWarm", (1.0, 0.72, 0.42), 0.40, 0.0, 5.0),
    "flame": ("M_Psisb2x_Flame", (1.0, 0.42, 0.08), 0.50, 0.0, 7.0),
    "table_sun": ("M_Psisb2x_TableSun", (0.72, 0.48, 0.04), 0.60, 0.0, 0.0),
    "bench_coral": ("M_Psisb2x_BenchCoral", (0.60, 0.15, 0.10), 0.65, 0.0, 0.0),
    "sail_cream": ("M_Psisb2x_SailCream", (0.84, 0.80, 0.70), 0.92, 0.0, 0.0),
    "sail_coral": ("M_Psisb2x_SailCoral", (0.62, 0.16, 0.11), 0.92, 0.0, 0.0),
    "pole_dark": ("M_Psisb2x_PoleDark", (0.03, 0.03, 0.035), 0.50, 0.4, 0.0),
    "bamboo": ("M_Psisb2x_Bamboo", (0.45, 0.32, 0.16), 0.80, 0.0, 0.0),
    "menu_dark": ("M_Psisb2x_MenuDark", (0.05, 0.08, 0.09), 0.70, 0.0, 0.0),
    "chalk": ("M_Psisb2x_Chalk", (0.88, 0.90, 0.88), 0.85, 0.0, 0.4),
    "syrup_red": ("M_Psisb2x_SyrupRed", (0.55, 0.02, 0.03), 0.25, 0.0, 0.2),
    "syrup_blue": ("M_Psisb2x_SyrupBlue", (0.01, 0.10, 0.45), 0.25, 0.0, 0.2),
    "syrup_green": ("M_Psisb2x_SyrupGreen", (0.02, 0.35, 0.08), 0.25, 0.0, 0.2),
    "syrup_yellow": ("M_Psisb2x_SyrupYellow", (0.65, 0.45, 0.01), 0.25, 0.0, 0.2),
    "syrup_grape": ("M_Psisb2x_SyrupGrape", (0.20, 0.03, 0.35), 0.25, 0.0, 0.2),
    "cup_white": ("M_Psisb2x_CupWhite", (0.86, 0.85, 0.82), 0.80, 0.0, 0.0),
    "planter_white": ("M_Psisb2x_PlanterWhite", (0.80, 0.79, 0.75), 0.70, 0.0, 0.0),
    "soil": ("M_Psisb2x_Soil", (0.10, 0.07, 0.045), 0.95, 0.0, 0.0),
    "bin_teal": ("M_Psisb2x_BinTeal", (0.01, 0.25, 0.26), 0.60, 0.1, 0.0),
}


def make_mat(name, rgb, rough, metal, emit):
    path = f"{GAME}/{name}"
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: material {name}: used_with_instanced_static_meshes not set ({e})")
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def load_materials():
    """Make every material new in GAME. Runs before anything is destroyed."""
    for key, (name, rgb, rough, metal, emit) in NEW_MATS.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required asset missing: {TEXT_MAT}")
    log(f"materials: {len(NEW_MATS)} made in {GAME}; text material present")


HAS_PALM = [False]
HAS_SHRUB = [False]


def load_kit_meshes():
    for flag, path, what in ((HAS_PALM, PALM, "palm"), (HAS_SHRUB, SHRUB, "shrub")):
        if eal.does_asset_exist(path) and unreal.load_asset(path) is not None:
            flag[0] = True
        else:
            log(f"  note: kit mesh {what} missing ({path}): that piece is skipped")


# ------------------------------------------------------------------ text and lights
def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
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
        log(f"  text alignment not set for {label}: {e}")
    try:
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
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


# ------------------------------------------------------------------ builders
SYRUPS = ("syrup_red", "syrup_blue", "syrup_green", "syrup_yellow", "syrup_grape")


def picnic_table(B, x, y, yaw, zt):
    """One sun-yellow picnic table with two coral benches, standing on the pad top zt."""
    B.box("table_sun", x, y, zt + 75.0, 180.0, 90.0, 8.0, yaw=yaw)
    for s in (-1.0, 1.0):
        bx, by = loc_xy(x, y, yaw, 0.0, s * 85.0)
        B.box("bench_coral", bx, by, zt + 45.0, 180.0, 32.0, 8.0, yaw=yaw)
        for e in (-70.0, 70.0):
            lx, ly = loc_xy(x, y, yaw, e, s * 85.0)
            B.box("pole_dark", lx, ly, zt + 21.5, 8.0, 8.0, 43.0, yaw=yaw)
    for e in (-70.0, 70.0):
        for s in (-30.0, 30.0):
            lx, ly = loc_xy(x, y, yaw, e, s)
            B.box("pole_dark", lx, ly, zt + 35.5, 8.0, 8.0, 71.0, yaw=yaw)
    bump("tables")


def shade_sail(B, x, y, yaw, zt, idx):
    """Four dark poles and a cream sail with a coral accent band over the tables."""
    corners = [(-260.0, -480.0, 400.0), (-260.0, 480.0, 400.0),
               (260.0, -480.0, 330.0), (260.0, 480.0, 330.0)]
    tops = []
    for (lx, ly, h) in corners:
        wx, wy = loc_xy(x, y, yaw, lx, ly)
        B.cyl("pole_dark", wx, wy, zt, zt + h, 7.0)
        tops.append((wx, wy, zt + h))
    B.box("sail_cream", x, y, zt + 352.0, 560.0, 1000.0, 6.0, yaw=yaw)
    ax, ay = loc_xy(x, y, yaw, -120.0, 0.0)
    B.box("sail_coral", ax, ay, zt + 360.5, 120.0, 1000.0, 6.0, yaw=yaw)
    for (x0, y0, z0) in tops:
        B.bar("pole_dark", x0, y0, z0 - 6.0, x, y, zt + 349.0, 3.0)
    bump("sails")


def tiki_torch(B, x, y, yaw, zt):
    wx, wy = loc_xy(x, y, yaw, 0.0, 0.0)
    B.cyl("bamboo", wx, wy, zt, zt + 210.0, 5.0)
    B.cyl("pole_dark", wx, wy, zt + 210.0, zt + 224.0, 7.0)
    B.sph("flame", wx, wy, zt + 236.0, 9.0, 9.0, 12.0, shadow=False)
    bump("torches")


def build_stand(B, cx, cy, yaw, zt, zbot, name, idx):
    """One full shave-ice stand on pad top zt (skirt runs down to zbot)."""
    B.box("skirt", cx, cy, (zt - 0.5 + zbot) / 2.0, PAD_W + 2 * RIM, PAD_D + 2 * RIM,
          (zt - 0.5) - zbot, yaw=yaw)
    B.box("deck", cx, cy, zt - PAD_OVER + 3.0, PAD_W, PAD_D, 12.0, yaw=yaw)
    bump("pads")

    # -- kiosk (landward half, front faces the water at -lx)
    kx, ky = loc_xy(cx, cy, yaw, 400.0, 0.0)
    B.box("kiosk_teal", kx, ky, zt + 125.0, 260.0, 420.0, 250.0, yaw=yaw)
    B.box("kiosk_coral", kx, ky, zt + 258.0, 280.0, 440.0, 16.0, yaw=yaw)
    for i, (dx, dy) in enumerate(((-120.0, -200.0), (-120.0, 200.0), (120.0, -200.0), (120.0, 200.0))):
        px, py = loc_xy(kx, ky, yaw, dx, dy)
        B.cyl("trim_navy", px, py, zt, zt + 340.0, 6.0)
    # striped canopy: seven bands across ly, alternating coral and white
    for i in range(7):
        sx, sy = loc_xy(kx, ky, yaw, 0.0, -210.0 + i * 70.0)
        B.box("kiosk_coral" if i % 2 == 0 else "canopy_white", sx, sy, zt + 352.0,
              520.0, 68.0, 8.0, yaw=yaw)
    fx, fy = loc_xy(kx, ky, yaw, -265.0, 0.0)
    B.box("kiosk_coral", fx, fy, zt + 300.0, 10.0, 440.0, 44.0, yaw=yaw)
    bump("kiosks")

    # counter with stone top, LED strip and brass-style foot rail
    tx, ty = loc_xy(kx, ky, yaw, -175.0, 0.0)
    B.box("kiosk_teal", tx, ty, zt + 55.0, 70.0, 380.0, 110.0, yaw=yaw)
    B.box("counter_top", tx, ty, zt + 114.0, 84.0, 400.0, 8.0, yaw=yaw)
    lx, ly = loc_xy(kx, ky, yaw, -212.0, 0.0)
    B.box("led_warm", lx, ly, zt + 96.0, 4.0, 360.0, 6.0, yaw=yaw, shadow=False)
    rx0, ry0 = loc_xy(kx, ky, yaw, -230.0, -170.0)
    rx1, ry1 = loc_xy(kx, ky, yaw, -230.0, 170.0)
    B.bar("trim_navy", rx0, ry0, zt + 25.0, rx1, ry1, zt + 25.0, 5.0)
    # syrup bottles and cup stacks on the counter
    for i, mk in enumerate(SYRUPS):
        bx, by = loc_xy(kx, ky, yaw, -175.0, -140.0 + i * 70.0)
        B.cyl(mk, bx, by, zt + 118.0, zt + 150.0, 9.0, shadow=False)
        B.sph("cup_white", bx, by, zt + 154.0, 7.0, 7.0, 7.0, shadow=False)
    for i in range(3):
        ux, uy = loc_xy(kx, ky, yaw, -160.0, 120.0 + i * 26.0)
        B.cyl("cup_white", ux, uy, zt + 118.0 + i * 14.0, zt + 130.0 + i * 14.0, 8.0, shadow=False)
    bump("counter_dressing")

    # menu board on a post beside the kiosk
    mx, my = loc_xy(kx, ky, yaw, -60.0, 300.0)
    B.cyl("pole_dark", mx, my, zt, zt + 200.0, 6.0)
    B.box("menu_dark", mx, my, zt + 230.0, 8.0, 150.0, 90.0, yaw=yaw)
    for i in range(4):
        gx, gy = loc_xy(mx, my, yaw, -5.5, -45.0 + i * 30.0)
        B.box("chalk", gx, gy, zt + 205.0 + i * 16.0, 2.0, 90.0 - i * 12.0, 5.0, yaw=yaw, shadow=False)

    # -- picnic tables under the sail (water half of the pad)
    for (tlx, tly) in ((-180.0, -260.0), (-180.0, 260.0)):
        wx, wy = loc_xy(cx, cy, yaw, tlx, tly)
        picnic_table(B, wx, wy, yaw, zt)
    wx, wy = loc_xy(cx, cy, yaw, -180.0, 0.0)
    shade_sail(B, wx, wy, yaw, zt, idx)

    # -- festoon poles at the pad corners, wires with bulbs
    hw, hd = PAD_W / 2.0 - 60.0, PAD_D / 2.0 - 60.0
    tops = []
    for (clx, cly) in ((-hw, -hd), (-hw, hd), (hw, -hd), (hw, hd)):
        px, py = loc_xy(cx, cy, yaw, clx, cly)
        B.cyl("bamboo", px, py, zt, zt + 300.0, 5.0)
        tops.append((px, py))
    for (a, b) in ((0, 1), (2, 3), (0, 2), (1, 3)):
        (x0, y0), (x1, y1) = tops[a], tops[b]
        B.bar("pole_dark", x0, y0, zt + 298.0, x1, y1, zt + 298.0, 2.5, shadow=False)
        for f in (0.25, 0.5, 0.75):
            B.sph("bulb_warm", x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, zt + 288.0,
                  5.0, 5.0, 6.0, shadow=False)
    bump("festoons")

    # -- tiki torches just inside the pad corners
    for (clx, cly) in ((-hw + 130.0, -hd + 130.0), (-hw + 130.0, hd - 130.0),
                       (hw - 130.0, -hd + 130.0), (hw - 130.0, hd - 130.0)):
        wx, wy = loc_xy(cx, cy, yaw, clx, cly)
        tiki_torch(B, wx, wy, yaw, zt)

    # -- planters, bin, palm
    for (plx, ply) in ((520.0, -420.0), (520.0, 420.0)):
        wx, wy = loc_xy(cx, cy, yaw, plx, ply)
        B.box("planter_white", wx, wy, zt + 30.0, 90.0, 90.0, 60.0, yaw=yaw)
        B.box("soil", wx, wy, zt + 58.0, 78.0, 78.0, 6.0, yaw=yaw)
        if HAS_SHRUB[0]:
            B.mesh(SHRUB, wx, wy, zt + 61.0, yaw, s=1.2)
    nx, ny = loc_xy(cx, cy, yaw, 250.0, 330.0)
    B.cyl("bin_teal", nx, ny, zt, zt + 85.0, 28.0)
    if HAS_PALM[0]:
        ex, ey = loc_xy(cx, cy, yaw, 600.0, -480.0)
        B.mesh(PALM, ex, ey, zt, yaw + 20.0, s=0.8)

    # -- sign, menu text and lights (spawned after the flush)
    TEXTS.append((f"fascia_{idx}", name, fx, fy, zt + 300.0, yaw + 180.0, 34.0, (255, 240, 210)))
    TEXTS.append((f"menu_{idx}", "SHAVE ICE", mx, my, zt + 262.0, yaw + 180.0, 16.0, (255, 240, 210)))
    LIGHTS.append((f"kiosk_{idx}", tx, ty, zt + 220.0, 900.0, 1300.0, (255, 205, 150)))
    LIGHTS.append((f"sail_{idx}", wx, wy, zt + 330.0, 700.0, 1500.0, (255, 215, 170)))
    log(f"stand {idx} ({name}): pad, kiosk, 2 tables, sail, torches, festoons at "
        f"({cx:.0f}, {cy:.0f}) yaw {yaw:.0f}")


# ------------------------------------------------------------------ sites and run
def site_ground(clear, cx, cy, yaw):
    """Trace the deck under a pad. Returns (zt, zbot) or None with the reason logged."""
    hw, hd = PAD_W / 2.0 + RIM, PAD_D / 2.0 + RIM
    corners = [loc_xy(cx, cy, yaw, lx, ly)
               for (lx, ly) in ((-hw, -hd), (-hw, hd), (hw, -hd), (hw, hd))]
    xs = [c[0] for c in corners]
    ys = [c[1] for c in corners]
    zs = []
    nx = max(2, int((max(xs) - min(xs)) / GRID) + 1)
    ny = max(2, int((max(ys) - min(ys)) / GRID) + 1)
    for i in range(nx):
        for j in range(ny):
            gx = min(xs) + (max(xs) - min(xs)) * (i / (nx - 1) if nx > 1 else 0.5)
            gy = min(ys) + (max(ys) - min(ys)) * (j / (ny - 1) if ny > 1 else 0.5)
            z = clear.ground(gx, gy)
            if z is None:
                return None, "no ground"
            zs.append(z)
    if min(zs) < MIN_DRY_Z:
        return None, f"wet or low ground ({min(zs):.0f})"
    if max(zs) - min(zs) > MAX_RANGE:
        return None, f"ground varies {max(zs) - min(zs):.0f} cm"
    return (max(zs) + PAD_OVER, min(zs) - SKIRT_BELOW), ""


def run():
    load_materials()
    load_kit_meshes()

    # Destroy only our own previous run (assets are all loaded/made by now).
    gone = 0
    for a in list(ea.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
                gone += 1
        except Exception:  # noqa: BLE001
            continue
    log(f"removed {gone} previous {P}* actors")

    # allow_water: the south-deck strip sits inside city_clear's coarse WATER rectangle,
    # but every site must still trace solid dry deck above MIN_DRY_Z (beach_bayfront.py recipe).
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    built = 0
    for (cx, cy, yaw, note) in CANDIDATES:
        if built >= MAX_STANDS:
            break
        (res, why) = site_ground(clear, cx, cy, yaw)
        if res is None:
            SKIPPED.append(f"{note}: {why}")
            log(f"skip {note} at ({cx:.0f}, {cy:.0f}): {why}")
            continue
        zt, zbot = res
        hw, hd = PAD_W / 2.0 + RIM + MARGIN, PAD_D / 2.0 + RIM + MARGIN
        corners = [loc_xy(cx, cy, yaw, lx, ly)
                   for (lx, ly) in ((-hw, -hd), (-hw, hd), (hw, -hd), (hw, hd))]
        xs = [c[0] for c in corners]
        ys = [c[1] for c in corners]
        q = (min(xs), max(xs), min(ys), max(ys), zbot - 50.0, zt + SITE_H)
        if not clear.is_clear(q[0], q[1], q[2], q[3], q[4], q[5], what=f"{note} stand"):
            SKIPPED.append(f"{note}: blocked")
            continue
        build_stand(B, cx, cy, yaw, zt, zbot, NAMES[built % len(NAMES)], built)
        clear.claim(q[0], q[1], q[2], q[3], q[4], q[5])
        built += 1

    B.flush()
    for (label, text, x, y, z, yaw, size, rgb) in TEXTS:
        text_now(label, text, x, y, z, yaw, size, rgb)
    for (label, x, y, z, intensity, radius, rgb) in LIGHTS:
        light_now(label, x, y, z, intensity, radius, rgb)

    log(f"stands built: {built} of {MAX_STANDS} tried ({len(CANDIDATES)} candidates)")
    for key in sorted(COUNT):
        log(f"  {key}: {COUNT[key]}")
    if SKIPPED:
        log(f"skipped {len(SKIPPED)}:")
        for s in SKIPPED:
            log(f"  - {s}")


try:
    run()
except Exception:
    log("ERROR:\n" + traceback.format_exc())
finally:
    try:
        with open(os.path.splitext(__file__)[0] + ".txt", "w", encoding="utf-8") as fh:
            fh.write("\n".join(LOG) + "\n")
    except Exception:
        pass


