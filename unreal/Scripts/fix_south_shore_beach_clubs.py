"""fix_south_shore_beach_clubs (SWARM.md job 1153, label prefix fssbx_, folder City/Fix/SouthShore/Beach).

Job row, word for word: "South shore (high). Where: the south shore sand strip, y -103500..-99500,
x -95000..-15000. Wrong: a kilometre of bare sand with nothing on it but two gateway arches; no beach
job covers this shore. Do: build five beach clubs spaced along it: a beachside pool with a swim-up
bar, cabanas, daybeds, umbrellas, a gazebo, fire pits and a boardwalk bar each, plus umbrella rows
and a timber walk joining them; keep 5 m back from the water line and off the road. Done: from
(-75000, -99500, 1500) looking +x at least two clubs are in view and five are logged. Add-only, own
prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each
spot with `city_clear` and stand pieces on `clear.ground()`."

What it builds (five clubs, centres x -87500, -71250, -55000, -38750, -22500, each 110 m long along
the shore and 28 m deep on the sand, facing the water to the south): a stone plinth and pale deck; a
raised pool (floor, walls, open water top below the coping, coping ring) with a swim-up bar counter
standing in the water, stools in the water, a back-bar with lit bottles and a slatted canopy; two
curtained cabanas; a gazebo with a daybed; daybeds, loungers and umbrellas along the front; a
fire-pit lounge (rug, sofas, armchairs, festoon poles); a boardwalk bar kiosk at the north-east
corner facing the timber walk; palms, planter beds, a lamp post, bollards, tiki torches flanking a
lit invented-name sign at the west entrance (facing the approaching visitor from the west), and
front steps down to the sand. Between the clubs, umbrella rows (umbrella, two loungers and a sand
pad each) line the sand, and a continuous timber walk joins all five clubs along their landward
edge.

Where the lines are: the ocean lies south of y -104000 (job 1159's south shore line), so the strip's
south edge (-103500) is already 5 m back from the water; every club keeps its plinth south edge at
y -103100 (9 m back from that water line) and its deck north edge, and the timber walk, at or south
of y -99700, inside the strip and off the road along its north edge (-99500). Nothing is built
outside x -95000..-15000 / y -103500..-99500.

Checks, per RULES.md: additions only (the only actors cleared at the start are fssbx_* from a
previous run of this script, after the materials load); every club spot is ground-sampled with
clear.ground() on a 15-point grid, rejected when the sand varies by more than 400 cm under it,
checked with Clearance.is_clear over the whole footprint and claimed after it is built; candidate
centres step along the shore when a spot is blocked (the two gateway arches and any other job's
pieces block through city_clear). Timber-walk segments (5 m each) and every umbrella-row cluster
are ground-traced and clearance-checked one by one before anything is queued there; a blocked
segment is skipped and tallied. All pieces are queued in one Batch and spawned once at the end, so
every ground trace sees the level as it was, and a club whose builder fails is rolled back whole.
New materials are made only in /Game/City/Fix/SouthShore/Beach; engine shapes only; no other job's
materials or actors are touched. No people, no real brands, invented club names only. Lights are a
few shadowless points per club; the rest of the glow is emissive material.

Run in the live editor (PC session only):
    py "Scripts/fix_south_shore_beach_clubs.py"
Log: fix_south_shore_beach_clubs.txt next to this script. Safe to re-run (clears only fssbx_* first).
Model: Muse Ember 1.1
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary

P = "fssbx_"
FOLDER = "City/Fix/SouthShore/Beach"
ASSETS = "/Game/City/Fix/SouthShore/Beach"      # this job's own materials live here, nowhere else

CUBE = "/Engine/BasicShapes/Cube"               # 100 cm across, centred
CYL = "/Engine/BasicShapes/Cylinder"            # 100 cm tall and across, centred, axis +Z
SPHERE = "/Engine/BasicShapes/Sphere"           # 100 cm across, centred
CONE = "/Engine/BasicShapes/Cone"               # 100 cm tall and across, centred

# The south shore sand strip (job row): x -95000..-15000, y -103500..-99500. The ocean is south of
# y -104000, so y -103500 is the 5 m-back line; the road runs along the strip's north edge.
STRIP_X0, STRIP_X1 = -95000.0, -15000.0
STRIP_Y0, STRIP_Y1 = -103500.0, -99500.0
WATER_Y = -104000.0

CLUB_Y = -101500.0          # club centre line: deck spans y -102900..-100100, plinth to -103100
DECK_W, DECK_D = 11000.0, 2800.0            # along-shore length, cross-shore depth (cm)
PLINTH_W, PLINTH_D = 11400.0, 3000.0        # plinth rim: 200 cm on the south/east/west faces
PLINTH_CY = -101600.0                       # plinth centre y (north face flush with the deck)
CLUB_H = 980.0                              # clearance height allowed over a club (palms included)
MAX_RANGE = 400.0                           # widest ground variation allowed under one club (cm)
WALK_Y = -99900.0                           # timber walk centre line (400 cm wide, y -100100..-99700)
ROW_Y = -102500.0                           # umbrella-row line on the sand between the clubs
CENTRES = (-87500.0, -71250.0, -55000.0, -38750.0, -22500.0)   # preferred club centres, x
OFFSETS = (0.0, -600.0, 600.0, -1200.0, 1200.0, -1800.0, 1800.0, -2400.0, 2400.0)

NAMES = ["HALCYON STRAND", "CORAL MILE", "TIDEGLASS CLUB", "SUNDOWN STRAND", "MARLIN TIDE"]

# This job's own materials (flat colours, made in ASSETS on first run, reused after):
# key -> (asset name, (r, g, b), roughness, metallic, emissive strength)
NEW_MATS = {
    "deck_pale": ("M_Fssbx_DeckPale", (0.78, 0.73, 0.64), 0.90, 0.0, 0.0),
    "plinth_stone": ("M_Fssbx_PlinthStone", (0.60, 0.58, 0.53), 0.92, 0.0, 0.0),
    "stone_dark": ("M_Fssbx_StoneDark", (0.34, 0.33, 0.30), 0.92, 0.0, 0.0),
    "timber": ("M_Fssbx_Timber", (0.52, 0.38, 0.22), 0.85, 0.0, 0.0),
    "timber_dark": ("M_Fssbx_TimberDark", (0.34, 0.23, 0.13), 0.88, 0.0, 0.0),
    "white_render": ("M_Fssbx_WhiteRender", (0.88, 0.87, 0.82), 0.80, 0.0, 0.0),
    "sign_dark": ("M_Fssbx_SignDark", (0.08, 0.10, 0.13), 0.60, 0.2, 0.0),
    "cream_fabric": ("M_Fssbx_FabricCream", (0.85, 0.79, 0.66), 0.95, 0.0, 0.0),
    "teal_fabric": ("M_Fssbx_FabricTeal", (0.06, 0.42, 0.45), 0.95, 0.0, 0.0),
    "coral_fabric": ("M_Fssbx_FabricCoral", (0.78, 0.34, 0.25), 0.95, 0.0, 0.0),
    "black_metal": ("M_Fssbx_BlackMetal", (0.05, 0.05, 0.06), 0.45, 0.8, 0.0),
    "steel": ("M_Fssbx_Steel", (0.56, 0.58, 0.61), 0.35, 0.9, 0.0),
    "brass": ("M_Fssbx_Brass", (0.72, 0.53, 0.22), 0.32, 0.9, 0.0),
    "pool_water": ("M_Fssbx_PoolWater", (0.04, 0.42, 0.52), 0.10, 0.0, 0.35),
    "pool_floor": ("M_Fssbx_PoolFloor", (0.68, 0.84, 0.84), 0.60, 0.0, 0.0),
    "sand_pale": ("M_Fssbx_SandPale", (0.80, 0.70, 0.48), 0.95, 0.0, 0.0),
    "leaf": ("M_Fssbx_Leaf", (0.15, 0.37, 0.17), 0.92, 0.0, 0.0),
    "bark": ("M_Fssbx_Bark", (0.36, 0.25, 0.16), 0.92, 0.0, 0.0),
    "fire_glow": ("M_Fssbx_FireGlow", (1.00, 0.45, 0.10), 0.50, 0.0, 5.0),
    "bulb_warm": ("M_Fssbx_BulbWarm", (1.00, 0.80, 0.55), 0.40, 0.0, 6.0),
    "bottle_teal": ("M_Fssbx_BottleTeal", (0.05, 0.45, 0.48), 0.15, 0.0, 0.9),
    "bottle_green": ("M_Fssbx_BottleGreen", (0.08, 0.38, 0.16), 0.15, 0.0, 0.9),
    "bottle_clear": ("M_Fssbx_BottleClear", (0.75, 0.82, 0.80), 0.15, 0.0, 0.5),
}

LOG = []
CNT = {}
M = {}
MESH = {}


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


# ------------------------------------------------------------------ materials (own folder only)
def make_mat(name, rgb, rough, metal, emit):
    """One flat own material in ASSETS. An existing one from an earlier run is reused as-is."""
    path = f"{ASSETS}/{name}"
    if eal.does_asset_exist(path):
        m = unreal.load_asset(path)
        if m is not None:
            return m
    m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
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
    log(f"material created: {path}")
    return m


def load_materials():
    """Own materials plus the engine shapes. Runs before anything is cleared, so a failure here
    leaves any previous fssbx_ build intact."""
    for key, (name, rgb, rough, metal, emit) in NEW_MATS.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    for key, path in (("cube", CUBE), ("cyl", CYL), ("sphere", SPHERE), ("cone", CONE)):
        sm = unreal.load_asset(path)
        if sm is None:
            raise RuntimeError(f"engine mesh missing: {path}")
        MESH[key] = sm
    log(f"materials: {len(M)} own materials ready in {ASSETS}; engine shapes loaded")


# ------------------------------------------------------------------ instancing
def tf(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


_sds = [None]


def ism_actor(label, mesh_path, mat, transforms, shadow=True):
    """One actor carrying every instance of one part and material (an InstancedStaticMeshComponent)."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves an fssbx_ actor to clear next run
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
    comp.set_static_mesh(unreal.load_asset(mesh_path))
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW_MATS = ("glow", "bulb", "water", "fire", "bottle")


class Batch:
    """Queues instances by (part label, mesh, material key, shadow), plus signs and lights.
    flush() makes one ISM actor per queue. snapshot()/rollback() let a failed club leave nothing."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t, shadow):
        if mk not in NEW_MATS:
            raise KeyError(f"material key {mk!r} is not in NEW_MATS")
        self.q.setdefault((label, mesh, mk, shadow), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        """A box centred on (x, y, z); sx along local x, sy along local y, all cm."""
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, tf(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0), shadow)

    def boxb(self, label, mk, x, y, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        """A box from z0 (bottom) to z1 (top)."""
        self.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, yaw, pitch, roll, shadow)

    def cyl(self, label, mk, x, y, z0, z1, r, ry=None, shadow=True):
        """A vertical cylinder from z0 to z1 with radius r (ry for an elliptical section)."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or z1 - z0 < 0.3:
            return
        self._put(label, CYL, mk, tf(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0,
                                     r / 50.0, ry / 50.0, (z1 - z0) / 100.0), shadow)

    def cone(self, label, mk, x, y, z0, z1, r, shadow=True):
        if r < 0.3 or z1 - z0 < 0.3:
            return
        self._put(label, CONE, mk, tf(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0,
                                      r / 50.0, r / 50.0, (z1 - z0) / 100.0), shadow)

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, tf(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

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

    def flush(self):
        n = 0
        for (label, mesh, mk, shadow), ts in sorted(self.q.items()):
            sh = shadow and not any(w in mk for w in NO_SHADOW_MATS)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}" + ("" if sh else "_ns"), mesh, M[mk], ts, sh)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_USED = set()


def uniq(label):
    """A label unique in this run (a re-run clears all fssbx_ actors first, so per-run is enough)."""
    n, k = label, 2
    while n in _USED:
        n, k = f"{label}_{k}", k + 1
    _USED.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its outward normal)."""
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
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows."""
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


# ------------------------------------------------------------------ pieces (world axes: +x along the
# shore to the east, +y inland/north, so a club fronts the water at -y. z0 is the surface stood on.)
def umbrella(b, x, y, z0, mk="cream_fabric"):
    """A beach umbrella: steel pole, four sloping fabric panels, a finial."""
    b.cyl("umb_pole", "steel", x, y, z0, z0 + 250.0, 2.5)
    for k in range(4):
        a = math.radians(k * 90.0)
        b.box("umb_panel", mk, x + 62.0 * math.cos(a), y + 62.0 * math.sin(a), z0 + 232.0,
              130.0, 100.0, 2.0, yaw=k * 90.0, pitch=-16.0)
    b.cyl("umb_finial", "steel", x, y, z0 + 248.0, z0 + 262.0, 4.0)
    bump("umbrellas")


def lounger(b, x, y, z0):
    """A lounger facing the water (-y): cushioned pad, backrest raised at the north end, dark legs."""
    b.box("lounger_pad", "cream_fabric", x, y, z0 + 42.0, 60.0, 170.0, 8.0)
    b.box("lounger_back", "cream_fabric", x, y + 92.0, z0 + 66.0, 60.0, 72.0, 8.0, roll=28.0)
    for dx, dy in ((-26.0, -70.0), (26.0, -70.0), (-26.0, 70.0), (26.0, 70.0)):
        b.boxb("lounger_leg", "black_metal", x + dx, y + dy, z0, z0 + 38.0, 5.0, 5.0)
    bump("loungers")


def daybed(b, x, y, z0):
    """A daybed facing the water: white base, thick pad, a teal bolster at the north end, a towel."""
    b.boxb("daybed_base", "white_render", x, y, z0, z0 + 30.0, 190.0, 220.0)
    b.boxb("daybed_pad", "cream_fabric", x, y, z0 + 30.0, z0 + 52.0, 182.0, 212.0)
    b.boxb("daybed_bolster", "teal_fabric", x, y + 82.0, z0 + 52.0, z0 + 76.0, 170.0, 24.0)
    b.boxb("daybed_towel", "coral_fabric", x + 30.0, y - 40.0, z0 + 52.0, z0 + 56.0, 60.0, 90.0)
    bump("daybeds")


def stool(b, x, y, z_base, z_seat):
    """A bar stool: foot disc, stem and a round teal seat (z_base is the pool floor for swim-up stools)."""
    b.cyl("stool_base", "steel", x, y, z_base, z_base + 4.0, 13.0 if z_base else 16.0)
    b.cyl("stool_stem", "steel", x, y, z_base + 4.0, z_seat, 4.0)
    b.cyl("stool_seat", "teal_fabric", x, y, z_seat, z_seat + 8.0, 22.0)
    bump("stools")


def cabana(b, x, y, z0, mk="cream_fabric"):
    """A curtained cabana, 3 x 3 m, opening to the water (-y): four posts, fabric roof and valance,
    a drawn back curtain (north), tied-back front curtains and a cushioned daybed inside."""
    for dx in (-140.0, 140.0):
        for dy in (-140.0, 140.0):
            b.boxb("cabana_post", "white_render", x + dx, y + dy, z0, z0 + 262.0, 10.0, 10.0)
    b.boxb("cabana_roof", mk, x, y, z0 + 260.0, z0 + 270.0, 300.0, 300.0)
    for sgn in (-1.0, 1.0):
        b.boxb("cabana_valance", mk, x + sgn * 150.0, y, z0 + 238.0, z0 + 262.0, 2.0, 300.0)
        b.boxb("cabana_valance", mk, x, y + sgn * 150.0, z0 + 238.0, z0 + 262.0, 296.0, 2.0)
    b.boxb("cabana_curtain", "cream_fabric", x, y + 146.0, z0 + 6.0, z0 + 236.0, 270.0, 2.0)
    for dx in (-120.0, 120.0):
        b.boxb("cabana_curtain", "cream_fabric", x + dx, y - 146.0, z0 + 6.0, z0 + 236.0, 30.0, 6.0)
    daybed(b, x, y - 10.0, z0)
    b.boxb("cabana_glow", "bulb_warm", x, y, z0 + 256.0, z0 + 258.0, 260.0, 260.0, shadow=False)
    bump("cabanas")


def gazebo(b, x, y, z0):
    """A gazebo pavilion, 4 x 4 m: six white posts, a cream canopy roof with valances, four hanging
    lanterns and a daybed inside."""
    for dx in (-190.0, 190.0):
        for dy in (-190.0, 0.0, 190.0):
            b.boxb("gazebo_post", "white_render", x + dx, y + dy, z0, z0 + 282.0, 12.0, 12.0)
    b.boxb("gazebo_roof", "cream_fabric", x, y, z0 + 280.0, z0 + 292.0, 420.0, 420.0)
    for sgn in (-1.0, 1.0):
        b.boxb("gazebo_valance", "cream_fabric", x, y + sgn * 208.0, z0 + 252.0, z0 + 278.0, 416.0, 2.0)
        b.boxb("gazebo_valance", "cream_fabric", x + sgn * 208.0, y, z0 + 252.0, z0 + 278.0, 2.0, 416.0)
    for dx, dy in ((-140.0, -140.0), (140.0, -140.0), (-140.0, 140.0), (140.0, 140.0)):
        b.cyl("gazebo_chain", "black_metal", x + dx, y + dy, z0 + 268.0, z0 + 280.0, 1.5)
        b.cyl("gazebo_lantern", "bulb_warm", x + dx, y + dy, z0 + 240.0, z0 + 268.0, 10.0, shadow=False)
    daybed(b, x, y, z0)
    bump("gazebos")


def fire_pit(b, x, y, z0):
    """A stone-ringed fire pit: ten stones round a black bowl with coals, logs and two flames."""
    for k in range(10):
        a = math.radians(k * 36.0)
        b.boxb("fire_stone", "stone_dark", x + 85.0 * math.cos(a), y + 85.0 * math.sin(a), z0, z0 + 30.0,
               26.0, 44.0, yaw=k * 36.0 + 90.0)
    b.cyl("fire_bowl", "black_metal", x, y, z0, z0 + 36.0, 52.0)
    b.cyl("fire_bowl", "black_metal", x, y, z0 + 36.0, z0 + 42.0, 56.0)
    b.cyl("fire_coal", "black_metal", x, y, z0 + 42.0, z0 + 48.0, 44.0)
    for yaw, zz in ((0.0, 48.0), (60.0, 53.0), (120.0, 58.0)):
        b.boxb("fire_log", "bark", x, y, z0 + zz, z0 + zz + 10.0, 90.0, 12.0, yaw=yaw)
    b.cone("fire_flame", "fire_glow", x, y, z0 + 80.0, z0 + 138.0, 17.0, shadow=False)
    b.cone("fire_flame", "bulb_warm", x + 6.0, y - 4.0, z0 + 79.0, z0 + 119.0, 10.0, shadow=False)
    b.light("fire_light", x, y, z0 + 150.0, 500.0, 800.0, (255, 170, 90))
    bump("fire pits")


def sofa(b, x, y, z0, facing_south=True):
    """An outdoor sofa, 2.2 m along the shore. facing_south puts its back on the north side (+y)."""
    sgn = 1.0 if facing_south else -1.0
    b.boxb("sofa_base", "black_metal", x, y, z0 + 18.0, z0 + 40.0, 220.0, 90.0)
    b.boxb("sofa_seat", "cream_fabric", x, y, z0 + 40.0, z0 + 56.0, 210.0, 84.0)
    b.boxb("sofa_back", "cream_fabric", x, y + sgn * 48.0, z0 + 40.0, z0 + 100.0, 220.0, 16.0)
    for dx in (-100.0, 100.0):
        b.boxb("sofa_arm", "cream_fabric", x + dx, y, z0 + 40.0, z0 + 72.0, 16.0, 90.0)
    for dx in (-55.0, 55.0):
        b.boxb("sofa_pillow", "teal_fabric", x + dx, y + sgn * 38.0, z0 + 56.0, z0 + 92.0, 14.0, 40.0)
    bump("sofas")


def armchair(b, x, y, z0, facing_west=True):
    """A lounge armchair facing the fire (west if it stands east of the pit, east if west of it)."""
    sgn = 1.0 if facing_west else -1.0
    b.boxb("arm_base", "black_metal", x, y, z0 + 18.0, z0 + 40.0, 90.0, 90.0)
    b.boxb("arm_seat", "cream_fabric", x, y, z0 + 40.0, z0 + 56.0, 84.0, 84.0)
    b.boxb("arm_back", "cream_fabric", x + sgn * 36.0, y, z0 + 40.0, z0 + 100.0, 16.0, 88.0)
    for dy in (-38.0, 38.0):
        b.boxb("arm_side", "cream_fabric", x, y + dy, z0 + 40.0, z0 + 72.0, 88.0, 12.0)
    bump("armchairs")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=60.0, step=240.0):
    """A sagging wire with warm bulbs between two world points."""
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
        b.box("festoon_wire", "black_metal", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, yaw=math.degrees(math.atan2(dy, dx)),
              pitch=-math.degrees(math.atan2(dz, hl)), shadow=False)
    for i, p in enumerate(pts[1:-1]):
        b.ell("festoon_bulb", "bulb_warm" if i % 3 else "fire_glow", p[0], p[1], p[2] - 9.0,
              4.0, 4.0, 5.5, shadow=False)
    bump("festoon spans")


def planter(b, x, y, z0, length):
    """A long low stone planter along the shore with clipped shrubs and a coral flower edge."""
    b.boxb("bed_wall", "stone_dark", x, y, z0 - 2.0, z0 + 45.0, length, 130.0)
    b.boxb("bed_soil", "black_metal", x, y, z0 + 40.0, z0 + 44.0, length - 16.0, 114.0)
    n = max(3, int(length / 180.0))
    for i in range(n):
        sx = x - length / 2.0 + 90.0 + (length - 180.0) * i / max(1, n - 1)
        b.ell("bed_shrub", "leaf", sx, y, z0 + 72.0, 52.0, 46.0, 34.0)
        b.ell("bed_flower", "coral_fabric", sx + 40.0, y - 42.0, z0 + 52.0, 14.0, 12.0, 8.0, shadow=False)
    bump("planter beds")


def lamp_post(b, x, y, z0, with_light=False):
    """A slim path lamp: dark pole, an arm to the north, a lit head with a glowing underside."""
    b.cyl("lamp_base", "black_metal", x, y, z0 - 2.0, z0 + 14.0, 16.0)
    b.cyl("lamp_pole", "black_metal", x, y, z0 + 12.0, z0 + 380.0, 5.5)
    b.boxb("lamp_arm", "black_metal", x, y + 18.0, z0 + 376.0, z0 + 384.0, 10.0, 46.0)
    b.boxb("lamp_head", "black_metal", x, y + 36.0, z0 + 374.0, z0 + 386.0, 16.0, 34.0)
    b.boxb("lamp_glow", "bulb_warm", x, y + 36.0, z0 + 372.0, z0 + 374.0, 12.0, 30.0, shadow=False)
    if with_light:
        b.light("path_light", x, y + 36.0, z0 + 360.0, 420.0, 700.0, (255, 210, 160))
    bump("lamps")


def bollard(b, x, y, z0):
    """A path bollard with a glowing band."""
    b.cyl("bollard", "black_metal", x, y, z0 - 1.0, z0 + 70.0, 9.0)
    b.cyl("bollard_glow", "bulb_warm", x, y, z0 + 70.0, z0 + 84.0, 9.0, shadow=False)
    b.cyl("bollard_cap", "black_metal", x, y, z0 + 84.0, z0 + 90.0, 10.0)
    bump("bollards")


def tiki_torch(b, x, y, z0):
    """A torch pole with a lit cup and a flame (emissive only, no light actor)."""
    b.cyl("tiki_pole", "bark", x, y, z0, z0 + 185.0, 3.5)
    b.cyl("tiki_cup", "black_metal", x, y, z0 + 185.0, z0 + 200.0, 9.0)
    b.cone("tiki_flame", "fire_glow", x, y, z0 + 215.0, z0 + 245.0, 8.0, shadow=False)
    b.cone("tiki_flame", "bulb_warm", x + 3.0, y - 2.0, z0 + 211.0, z0 + 233.0, 5.0, shadow=False)
    bump("tiki torches")


def palm(b, rng, x, y, z0, h):
    """A palm: a slim ringed trunk with a slight lean, a crown of drooping fronds and an uplight disc."""
    lean = rng.uniform(-4.0, 4.0)
    la = math.radians(rng.uniform(0.0, 360.0))
    segs = 7
    sh = (h - 60.0) / segs
    cx, cy = x, y
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx = math.cos(la) * math.sin(math.radians(lean)) * sh / 2.0
        dy = math.sin(la) * math.sin(math.radians(lean)) * sh / 2.0
        b.cyl("palm_trunk", "bark", cx + dx, cy + dy, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        b.cyl("palm_ring", "bark", cx + 2 * dx, cy + 2 * dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh, r + 2.5)
        cx, cy = cx + 2 * dx, cy + 2 * dy
    top = z0 + h - 60.0
    b.ell("palm_head", "bark", cx, cy, top + 20.0, 34.0, 34.0, 55.0)
    n = 12
    for k in range(n):
        a = math.radians(k * 360.0 / n + rng.uniform(-8.0, 8.0))
        ln = rng.uniform(320.0, 400.0) * 0.52
        p1 = math.radians(rng.uniform(-5.0, 30.0) if k % 3 == 0 else -rng.uniform(5.0, 30.0))
        p2 = p1 - math.radians(rng.uniform(25.0, 40.0))
        yaw = math.degrees(a)
        mx, my = cx + math.cos(a) * math.cos(p1) * ln / 2.0, cy + math.sin(a) * math.cos(p1) * ln / 2.0
        mz = top + 40.0 + math.sin(p1) * ln / 2.0
        b.box("palm_frond", "leaf", mx, my, mz, ln, 56.0, 4.0, yaw=yaw, pitch=math.degrees(p1))
        ex = math.cos(a) * math.cos(p1) * ln
        ez = top + 40.0 + math.sin(p1) * ln
        ox, oy = cx + ex + math.cos(a) * math.cos(p2) * ln / 2.0, cy + math.sin(a) * math.cos(p1) * ln + math.sin(a) * math.cos(p2) * ln / 2.0
        oz = ez + math.sin(p2) * ln / 2.0
        b.box("palm_frond", "leaf", ox, oy, oz, ln, 38.0, 4.0, yaw=yaw, pitch=math.degrees(p2))
    b.cyl("palm_uplight", "bulb_warm", x, y, z0 - 1.0, z0 + 4.0, 18.0, shadow=False)
    bump("palms")


def back_bar(b, x, y, z0, length):
    """A back-bar facing the water (-y): cabinet, stone top, back panel on the north side, two
    bottle shelves with lit bottles under an LED strip and a brass trim. The aisle is south of it."""
    b.boxb("back_cabinet", "white_render", x, y, z0, z0 + 96.0, length, 58.0)
    b.boxb("back_top", "white_render", x, y, z0 + 96.0, z0 + 103.0, length + 16.0, 78.0)
    b.boxb("back_panel", "sign_dark", x, y + 36.0, z0, z0 + 232.0, length, 8.0)
    b.boxb("back_trim", "brass", x, y + 36.0, z0 + 232.0, z0 + 238.0, length, 10.0)
    b.boxb("back_led", "bulb_warm", x, y + 30.0, z0 + 186.0, z0 + 190.0, length - 90.0, 3.0, shadow=False)
    b.boxb("bar_flute", "black_metal", x, y - 31.0, z0 + 16.0, z0 + 92.0, length - 10.0, 6.0)
    mks = ("bottle_teal", "bottle_green", "bottle_clear")
    for zi, shelf_z in enumerate((135.0, 190.0)):
        b.boxb("back_shelf", "steel", x, y + 18.0, z0 + shelf_z, z0 + shelf_z + 3.0, length - 70.0, 34.0)
        sx = x - length / 2.0 + 55.0
        k = zi
        while sx <= x + length / 2.0 - 55.0:
            b.cyl("back_bottle", mks[k % 3], sx, y + 18.0, z0 + shelf_z + 3.0, z0 + shelf_z + 26.0, 3.4, shadow=False)
            bump("bottles")
            sx += 55.0
            k += 1
    sx = x - length / 2.0 + 60.0
    k = 0
    while sx <= x + length / 2.0 - 60.0:                    # a third row standing on the cabinet top
        b.cyl("back_bottle", mks[k % 3], sx, y - 12.0, z0 + 103.0, z0 + 126.0, 3.4, shadow=False)
        bump("bottles")
        sx += 60.0
        k += 1
    bump("back bars")


def swim_pool_bar(b, x, y, z0):
    """The west-end pool: a raised open-water basin (floor, walls, water below the coping) with the
    swim-up counter standing in the water, stools in the water at its front, and the back-bar with a
    slatted canopy on the deck to the north. Pool centre (x, y) is the basin centre."""
    pw, pd = 3400.0, 1300.0                     # along-shore length, cross-shore depth
    b.boxb("pool_floor", "pool_floor", x, y, z0, z0 + 8.0, pw, pd)
    for sgn in (-1.0, 1.0):
        b.boxb("pool_wall", "plinth_stone", x + sgn * (pw / 2.0 - 10.0), y, z0, z0 + 62.0, 20.0, pd)
        b.boxb("pool_wall", "plinth_stone", x, y + sgn * (pd / 2.0 - 10.0), z0, z0 + 62.0, pw - 40.0, 20.0)
    b.boxb("pool_water", "pool_water", x, y, z0 + 8.0, z0 + 54.0, pw - 40.0, pd - 40.0, shadow=False)
    for sgn in (-1.0, 1.0):
        b.boxb("pool_coping", "white_render", x + sgn * (pw / 2.0 - 10.0), y, z0 + 62.0, z0 + 69.0, 60.0, pd + 80.0)
        b.boxb("pool_coping", "white_render", x, y + sgn * (pd / 2.0 - 10.0), z0 + 62.0, z0 + 69.0, pw - 40.0, 60.0)
    for k in range(8):                          # underwater lights along both long walls
        ux = x - pw / 2.0 + 250.0 + k * 420.0
        b.cyl("pool_light", "bulb_warm", ux, y - pd / 2.0 + 8.0, z0 + 6.0, z0 + 7.4, 8.0, shadow=False)
        b.cyl("pool_light", "bulb_warm", ux, y + pd / 2.0 - 8.0, z0 + 6.0, z0 + 7.4, 8.0, shadow=False)
    # entry steps on the deck at the pool's east end, up to the coping
    b.boxb("pool_step", "white_render", x + pw / 2.0 + 130.0, y, z0, z0 + 35.0, 200.0, 600.0)
    b.boxb("pool_step", "white_render", x + pw / 2.0 + 15.0, y, z0, z0 + 62.0, 30.0, 600.0)
    # swim-up counter in the water along the pool's north wall, stools in the water south of it
    cy = y + 270.0
    b.boxb("swim_counter", "white_render", x, cy, z0 + 8.0, z0 + 96.0, 2400.0, 80.0)
    b.boxb("swim_top", "white_render", x, cy, z0 + 96.0, z0 + 103.0, 2480.0, 124.0)
    b.boxb("swim_flute", "black_metal", x, cy - 43.0, z0 + 16.0, z0 + 88.0, 2360.0, 6.0)
    b.boxb("swim_led", "bulb_warm", x, cy - 46.0, z0 + 88.0, z0 + 92.0, 2360.0, 4.0, shadow=False)
    sx = x - 1000.0
    while sx <= x + 1000.0:
        stool(b, sx, y + 185.0, z0 + 8.0, z0 + 68.0)
        sx += 500.0
    # back-bar on the deck north of the pool, with a slatted canopy over it
    by = y + pd / 2.0 + 420.0
    back_bar(b, x, by, z0, 2600.0)
    for dx in (-1400.0, 1400.0):
        for dy in (-250.0, 400.0):
            b.cyl("canopy_post", "white_render", x + dx, by + dy, z0, z0 + 294.0, 6.0)
    for dy in (-250.0, 400.0):
        b.boxb("canopy_beam", "timber", x, by + dy, z0 + 292.0, z0 + 304.0, 2900.0, 14.0)
    for k in range(9):
        b.boxb("canopy_slat", "timber", x - 1400.0 + k * 350.0, by + 75.0, z0 + 304.0, z0 + 311.0, 16.0, 700.0)
    festoon(b, x - 1400.0, by - 250.0, z0 + 284.0, x + 1400.0, by - 250.0, z0 + 284.0, sag=45.0)
    b.light("bar_light", x, by, z0 + 320.0, 600.0, 1100.0, (255, 214, 170))
    bump("pools")
    bump("swim-up bars")


def boardwalk_bar(b, x, y, z0):
    """The boardwalk bar kiosk at a club's north-east corner, facing the timber walk (+y): posts, a
    teal roof, counter with stools on the walk side, lit bottles, a lit blade sign."""
    for dx in (-150.0, 150.0):
        for dy in (-130.0, 130.0):
            b.boxb("kiosk_post", "white_render", x + dx, y + dy, z0, z0 + 302.0, 12.0, 12.0)
    b.boxb("kiosk_roof", "teal_fabric", x, y, z0 + 300.0, z0 + 312.0, 360.0, 320.0)
    b.boxb("kiosk_valance", "teal_fabric", x, y + 158.0, z0 + 272.0, z0 + 298.0, 356.0, 2.0)
    b.boxb("kiosk_valance", "teal_fabric", x, y - 158.0, z0 + 272.0, z0 + 298.0, 356.0, 2.0)
    b.boxb("kiosk_back", "sign_dark", x, y - 110.0, z0 + 8.0, z0 + 150.0, 300.0, 10.0)
    b.boxb("kiosk_counter", "white_render", x, y + 80.0, z0 + 8.0, z0 + 70.0, 260.0, 90.0)
    b.boxb("kiosk_top", "white_render", x, y + 80.0, z0 + 78.0, z0 + 85.0, 304.0, 134.0)
    b.boxb("kiosk_led", "bulb_warm", x, y + 128.0, z0 + 70.0, z0 + 74.0, 280.0, 4.0, shadow=False)
    for dx in (-80.0, 0.0, 80.0):
        stool(b, x + dx, y + 175.0, z0, z0 + 68.0)
    mks = ("bottle_teal", "bottle_green", "bottle_clear")
    for i, dx in enumerate((-90.0, -30.0, 30.0, 90.0)):
        b.cyl("kiosk_bottle", mks[i % 3], x + dx, y + 55.0, z0 + 85.0, z0 + 108.0, 3.4, shadow=False)
        bump("bottles")
    b.boxb("kiosk_shelf", "steel", x, y - 103.0, z0 + 120.0, z0 + 123.0, 260.0, 20.0)
    for i, dx in enumerate((-80.0, 0.0, 80.0)):
        b.cyl("kiosk_bottle", mks[(i + 1) % 3], x + dx, y - 103.0, z0 + 123.0, z0 + 146.0, 3.4, shadow=False)
        bump("bottles")
    tag = "sign_shore_bar"
    b.text(tag, "SHORE BAR", x, y + 166.0, z0 + 285.0, 90.0, 26.0, (255, 226, 180))
    b.light("kiosk_light", x, y + 60.0, z0 + 330.0, 500.0, 900.0, (255, 214, 170))
    bump("boardwalk bars")


def club_sign(b, x, y, z0, name):
    """The club's lit name sign at its west entrance, blade across the shore (along y), text facing
    west (yaw 180, toward anyone approaching along the walk or the Done viewpoint) and east."""
    plen = min(760.0, max(330.0, len(name) * 30.0 * 0.72 + 90.0))
    for dy in (-1.0, 1.0):
        b.boxb("sign_post", "black_metal", x + 6.0, y + dy * (plen / 2.0 - 20.0), z0, z0 + 300.0, 10.0, 10.0)
    b.boxb("sign_blade", "sign_dark", x, y, z0 + 208.0, z0 + 292.0, 8.0, plen)
    b.boxb("sign_led", "bulb_warm", x - 5.0, y, z0 + 202.0, z0 + 206.0, 2.0, plen - 24.0, shadow=False)
    tag = "sign_" + name[:12].replace(" ", "_").lower()
    b.text(tag, name, x - 8.0, y, z0 + 250.0, 180.0, 30.0, (255, 226, 180))
    b.text(tag + "_b", name, x + 8.0, y, z0 + 250.0, 0.0, 30.0, (255, 226, 180))


def front_steps(b, clear, cx, deck_z, gz_south):
    """Steps from the deck's south edge down to the sand at the club centre, when the deck stands
    above the sand there. Returns the tread count (0 when none were built)."""
    if gz_south is None:
        return 0
    drop = deck_z - gz_south
    if drop < 25.0:
        return 0
    n = min(10, int(math.ceil(drop / 17.0)))
    if drop / n > 17.5:
        return 0
    edge_y = CLUB_Y - DECK_D / 2.0                    # deck south edge, y -102900
    run = 34.0 * n
    x0, x1 = cx - 350.0, cx + 350.0
    y1 = edge_y - 2.0
    y0 = edge_y - run - 4.0
    if y0 < STRIP_Y0 + 200.0:                         # keep the steps off the 5 m water line
        return 0
    if not clear.is_clear(x0, x1, y0, y1, gz_south - 30.0, deck_z, margin=0.0, what=""):
        return 0
    for k in range(n):                                # tread k stands (k+1) risers below the deck
        top = deck_z - 17.0 * (k + 1)
        b.boxb("front_step", "plinth_stone", cx, edge_y - 17.0 - 34.0 * k, top - 120.0, top, 700.0, 34.0)
    clear.claim(x0, x1, y0, y1, gz_south - 30.0, deck_z)
    bump("front steps")
    return n


def build_club(b, rng, name, cx, deck_z, mn, clear, gz_south):
    """One full beach club on its plinth (deck top is deck_z; the club fronts the water at -y)."""
    # plinth (solid, buried below the lowest sand), deck slab and a darker inlay border
    b.boxb("plinth", "plinth_stone", cx, PLINTH_CY, mn - 100.0, deck_z - 8.0, PLINTH_W, PLINTH_D)
    b.boxb("deck", "deck_pale", cx, CLUB_Y, deck_z - 8.0, deck_z, DECK_W, DECK_D)
    b.boxb("deck_inlay", "stone_dark", cx, CLUB_Y + DECK_D / 2.0 - 330.0, deck_z, deck_z + 2.0, DECK_W - 600.0, 60.0)
    b.boxb("deck_inlay", "stone_dark", cx, CLUB_Y - DECK_D / 2.0 + 330.0, deck_z, deck_z + 2.0, DECK_W - 600.0, 60.0)
    b.boxb("deck_inlay", "stone_dark", cx - DECK_W / 2.0 + 330.0, CLUB_Y, deck_z, deck_z + 2.0, 60.0, DECK_D - 720.0)
    b.boxb("deck_inlay", "stone_dark", cx + DECK_W / 2.0 - 330.0, CLUB_Y, deck_z, deck_z + 2.0, 60.0, DECK_D - 720.0)
    bump("plinth decks")
    # west end: pool with swim-up bar (pool basin centre x cx-3500, y CLUB_Y-650)
    swim_pool_bar(b, cx - 3500.0, CLUB_Y - 650.0, deck_z)
    # two curtained cabanas along the landward side, opening to the water
    cabana(b, cx + 1800.0, CLUB_Y + 950.0, deck_z, "cream_fabric")
    cabana(b, cx + 3300.0, CLUB_Y + 950.0, deck_z, "teal_fabric")
    # gazebo on the front, east of centre
    gazebo(b, cx + 1400.0, CLUB_Y - 750.0, deck_z)
    # daybeds along the front, umbrellas beside them, a lounger pair east of the gazebo
    daybed(b, cx - 900.0, CLUB_Y - 1050.0, deck_z)
    umbrella(b, cx - 1250.0, CLUB_Y - 1050.0, deck_z, "teal_fabric")
    daybed(b, cx + 600.0, CLUB_Y - 1050.0, deck_z)
    umbrella(b, cx + 950.0, CLUB_Y - 1050.0, deck_z, "cream_fabric")
    lounger(b, cx + 2350.0, CLUB_Y - 1080.0, deck_z)
    lounger(b, cx + 2850.0, CLUB_Y - 1080.0, deck_z)
    umbrella(b, cx + 2600.0, CLUB_Y - 1080.0, deck_z, "coral_fabric")
    daybed(b, cx + 4300.0, CLUB_Y - 1050.0, deck_z)
    lounger(b, cx + 3750.0, CLUB_Y - 1080.0, deck_z)
    # fire-pit lounge, centre-north, with festoon poles round it
    fx, fy = cx + 600.0, CLUB_Y + 650.0
    b.boxb("lounge_rug", "stone_dark", fx, fy, deck_z + 0.5, deck_z + 3.5, 700.0, 700.0)
    fire_pit(b, fx, fy, deck_z + 4.0)
    sofa(b, fx, fy + 260.0, deck_z + 4.0, facing_south=True)
    sofa(b, fx, fy - 260.0, deck_z + 4.0, facing_south=False)
    armchair(b, fx + 260.0, fy, deck_z + 4.0, facing_west=True)
    armchair(b, fx - 260.0, fy, deck_z + 4.0, facing_west=False)
    corners = [(fx - 420.0, fy - 420.0), (fx + 420.0, fy - 420.0), (fx + 420.0, fy + 420.0), (fx - 420.0, fy + 420.0)]
    tops = []
    for px, py in corners:
        b.cyl("festoon_pole", "black_metal", px, py, deck_z, deck_z + 320.0, 5.0)
        b.cyl("festoon_cap", "bulb_warm", px, py, deck_z + 320.0, deck_z + 328.0, 5.0, shadow=False)
        tops.append((px, py, deck_z + 312.0))
    for a, c in zip(tops, tops[1:] + tops[:1]):
        festoon(b, a[0], a[1], a[2], c[0], c[1], c[2], sag=55.0)
    bump("festoon poles", 4)
    # boardwalk bar at the north-east corner, facing the timber walk
    boardwalk_bar(b, cx + 4800.0, CLUB_Y + 1000.0, deck_z)
    # planting, lamps, bollards along the walk edge, palms at the corners, torches by the sign
    planter(b, cx - 1200.0, CLUB_Y + 1250.0, deck_z, 900.0)
    planter(b, cx + 900.0, CLUB_Y + 1250.0, deck_z, 900.0)
    lamp_post(b, cx - 100.0, CLUB_Y + 1250.0, deck_z, with_light=True)
    lamp_post(b, cx + 4200.0, CLUB_Y + 300.0, deck_z)
    for bx in (-4500.0, -3000.0, -1500.0, 1500.0, 3000.0, 4500.0):
        bollard(b, cx + bx, CLUB_Y + 1325.0, deck_z)
    for i, (dx, dy) in enumerate(((-5200.0, 1200.0), (5250.0, 1250.0), (5200.0, -1200.0), (-5250.0, -1200.0))):
        palm(b, rng, cx + dx, CLUB_Y + dy, deck_z, rng.uniform(700.0, 900.0))
    club_sign(b, cx - 5350.0, CLUB_Y, deck_z, name)
    for dy in (-450.0, 450.0):
        tiki_torch(b, cx - 5100.0, CLUB_Y + dy, deck_z)
    b.light("club_light", cx + 1400.0, CLUB_Y - 750.0, deck_z + 340.0, 450.0, 1500.0, (190, 225, 255))
    front_steps(b, clear, cx, deck_z, gz_south)
    bump("clubs")


# ------------------------------------------------------------------ run
def club_spot(clear, cx):
    """Ground and clearance for one candidate club centre, or (None, reason).
    Samples clear.ground() on a 15-point grid, then checks the whole footprint box."""
    if cx - PLINTH_W / 2.0 < STRIP_X0 + 100.0 or cx + PLINTH_W / 2.0 > STRIP_X1 - 100.0:
        return None, "outside the strip"
    zs = []
    for du in (-5200.0, -2600.0, 0.0, 2600.0, 5200.0):
        for dv in (-1250.0, 0.0, 1250.0):
            gz = clear.ground(cx + du, CLUB_Y + dv)
            if gz is None:
                return None, "no ground under the club"
            zs.append(gz)
    mn, mx = min(zs), max(zs)
    if mx - mn > MAX_RANGE:
        return None, f"sand varies {mx - mn:.0f} cm under the club"
    x0, x1 = cx - PLINTH_W / 2.0, cx + PLINTH_W / 2.0
    y0, y1 = PLINTH_CY - PLINTH_D / 2.0, PLINTH_CY + PLINTH_D / 2.0
    # hard lines: plinth south face 9 m back from the water line, north face inside the strip
    if y0 < WATER_Y + 500.0 or y1 > STRIP_Y1:
        return None, "too close to the water line or the road"
    why = clear.blocked_by(x0, x1, y0, y1, mn - 120.0, mx + CLUB_H, margin=50.0)
    if why is not None:
        return None, f"blocked by {why}"
    gz_south = clear.ground(cx, STRIP_Y0 + 300.0)
    return (mn, mx, gz_south, (x0, x1, y0, y1)), None


def umbrella_rows(b, clear, built):
    """Umbrella clusters on the sand in the gaps between clubs (and past the end clubs):
    a sand pad, an umbrella, two loungers facing the water. Each cluster is ground-traced and
    clearance-checked on its own; blocked ones are skipped and tallied."""
    spans = []
    if built:
        spans.append((STRIP_X0 + 1000.0, built[0][1] - 5800.0))
        for a, c in zip(built, built[1:]):
            spans.append((a[1] + 5800.0, c[1] - 5800.0))
        spans.append((built[-1][1] + 5800.0, STRIP_X1 - 1000.0))
    n_ok = n_skip = 0
    for x0, x1 in spans:
        gx = x0 + 450.0
        while gx <= x1 - 450.0:
            gz = clear.ground(gx, ROW_Y)
            if gz is None:
                n_skip += 1
                gx += 900.0
                continue
            if not clear.is_clear(gx - 300.0, gx + 300.0, ROW_Y - 250.0, ROW_Y + 250.0,
                                  gz - 10.0, gz + 300.0, margin=20.0, what=""):
                n_skip += 1
                gx += 900.0
                continue
            b.boxb("row_pad", "sand_pale", gx, ROW_Y, gz - 2.0, gz + 4.0, 650.0, 450.0, shadow=False)
            umbrella(b, gx, ROW_Y, gz + 4.0, "teal_fabric" if n_ok % 2 else "cream_fabric")
            lounger(b, gx - 220.0, ROW_Y - 40.0, gz + 4.0)
            lounger(b, gx + 220.0, ROW_Y - 40.0, gz + 4.0)
            clear.claim(gx - 300.0, gx + 300.0, ROW_Y - 250.0, ROW_Y + 250.0, gz - 10.0, gz + 300.0)
            n_ok += 1
            gx += 900.0
    bump("umbrella row clusters", n_ok)
    log(f"umbrella rows: {n_ok} clusters built, {n_skip} skipped (blocked or no ground)")
    return n_ok


def timber_walk(b, clear):
    """The timber walk joining the clubs along their landward edge: 5 m plank segments at
    y -100100..-99700 (abutting the club plinths, inside the strip, off the road), each segment
    ground-traced and clearance-checked with margin 0 so it can butt the claimed club boxes.
    Blocked segments (the gateway arches stand on this line) are skipped and tallied."""
    seg = 500.0
    n_ok = n_skip = 0
    first_skip = []
    x = STRIP_X0 + 500.0
    x_end = STRIP_X1 - 500.0
    while x < x_end:
        cx = x + seg / 2.0
        gz = clear.ground(cx, WALK_Y)
        if gz is None:
            n_skip += 1
            if len(first_skip) < 3:
                first_skip.append(f"x {cx:.0f}: no ground")
            x += seg
            continue
        if not clear.is_clear(x, x + seg, WALK_Y - 200.0, WALK_Y + 200.0, gz - 20.0, gz + 120.0,
                              margin=0.0, what=""):
            why = clear.blocked_by(x, x + seg, WALK_Y - 200.0, WALK_Y + 200.0, gz - 20.0, gz + 120.0, margin=0.0)
            n_skip += 1
            if len(first_skip) < 3:
                first_skip.append(f"x {cx:.0f}: blocked by {why}")
            x += seg
            continue
        b.boxb("walk_plank", "timber", cx, WALK_Y, gz + 8.0, gz + 16.0, seg - 4.0, 400.0)
        for dy in (-188.0, 188.0):
            b.boxb("walk_stringer", "timber_dark", cx, WALK_Y + dy, gz + 2.0, gz + 9.0, seg - 4.0, 12.0)
        if n_ok % 4 == 0:                           # a support post pair every 20 m
            for dy in (-170.0, 170.0):
                b.boxb("walk_post", "timber_dark", x + 40.0, WALK_Y + dy, gz - 30.0, gz + 8.0, 14.0, 14.0)
        clear.claim(x, x + seg, WALK_Y - 200.0, WALK_Y + 200.0, gz - 20.0, gz + 120.0)
        n_ok += 1
        bump("walk planks")
        x += seg
    log(f"timber walk: {n_ok} of {n_ok + n_skip} segments built"
        + (f"; first skips: {'; '.join(first_skip)}" if first_skip else ""))
    return n_ok


def run():
    load_materials()            # before anything is cleared: a missing asset stops the run intact
    n_old = 0
    for a in list(ea.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            n_old += 1
    log(f"cleared {n_old} previous {P}* actors (this job only)")
    clear = CC.Clearance(own_prefix=P, log=log)
    log(f"strip x {STRIP_X0:.0f}..{STRIP_X1:.0f}, y {STRIP_Y0:.0f}..{STRIP_Y1:.0f}; "
        f"water line y {WATER_Y:.0f} (clubs keep 9 m back, walk and decks stay in the strip)")

    b = Batch()
    built = []                  # (name, cx, deck_z)
    for idx, name in enumerate(NAMES):
        rng = random.Random(20261214 + idx)
        tally = {}
        found = None
        for dx in OFFSETS:
            cx = CENTRES[idx] + dx
            got, reason = club_spot(clear, cx)
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            found = (cx,) + got
            break
        if found is None:
            detail = "; ".join(f"{k} ({v})" for k, v in sorted(tally.items())) or "no spot"
            log(f"skip club {idx + 1} {name}: {detail}")
            continue
        cx, mn, mx, gz_south, (x0, x1, y0, y1) = found
        deck_z = mx + 26.0
        snap = b.snapshot()
        try:
            build_club(b, rng, name, cx, deck_z, mn, clear, gz_south)
        except Exception:  # noqa: BLE001
            b.rollback(snap)
            log(f"club {name} builder failed at ({cx:.0f}, {CLUB_Y:.0f}); nothing queued for it\n"
                + traceback.format_exc())
            continue
        clear.claim(x0, x1, y0, y1, mn - 120.0, mx + CLUB_H)
        built.append((name, cx, deck_z))
        log(f"built beach club {len(built)} of 5: {name} at x {cx:.0f}, pool centre x {cx - 3500.0:.0f}, "
            f"deck top z {deck_z:.0f} (sand {mn:.0f}..{mx:.0f}); from (-75000, -99500, 1500) looking +x "
            f"this club is {'ahead, in view' if cx > -75000.0 else 'behind the viewpoint'}")

    umbrella_rows(b, clear, built)
    timber_walk(b, clear)
    b.flush()

    log(f"beach clubs built: {len(built)} of 5 ({', '.join(n for n, _, _ in built) or 'none'})")
    for key in ("clubs", "plinth decks", "pools", "swim-up bars", "back bars", "cabanas", "gazebos",
                "daybeds", "loungers", "umbrellas", "umbrella row clusters", "sofas", "armchairs",
                "fire pits", "boardwalk bars", "palms", "planter beds", "lamps", "bollards",
                "tiki torches", "festoon spans", "festoon poles", "stools", "bottles",
                "front steps", "walk planks", "signs", "lights"):
        if CNT.get(key):
            log(f"  {key}: {CNT[key]}")
    if len(built) < 5:
        log("WARNING: fewer than five clubs fit; the skips above say why (arches, other jobs' pieces, "
            "or sand level). Re-running after the obstructing job moves will fill the gaps.")


LOG_PATH = os.path.splitext(__file__)[0] + ".txt"
try:
    run()
except Exception:
    LOG.append("FATAL\n" + traceback.format_exc())
    print("FATAL\n" + traceback.format_exc())
with open(LOG_PATH, "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print(f"wrote {LOG_PATH}")
