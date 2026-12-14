"""fix_meadow_coast_beach (SWARM.md job 1155, label prefix fmcbx_, folder City/Fix/Meadow/Beach).

Job row, word for word: "West meadow (medium). Where: the ocean shore of the meadow, y -108000..-103000,
x -5000..40000. Wrong: the best ocean frontage near downtown is bare grass down to the water. Do: build
three beach clubs with sand aprons laid over the grass: pools with swim-up bars, cabanas, gazebos,
daybeds, a pier bar and a sunset stage, joined by a boardwalk. Done: from (-6000, -70000, 8000) looking
+x the shore shows sand and three clubs. Add-only, own prefix (RULES.md): never delete, move, hide or
edit another job's actors or materials; check each spot with `city_clear` and stand pieces on
`clear.ground()`."

What it builds (three clubs, preferred centres x 3500, 17500, 31500, each 90 m long along the shore and
27 m deep on its deck, facing the water to the south): a stone plinth and pale deck; a raised pool
(floor, walls, open water top below the coping, coping ring) with a swim-up bar counter standing in the
water, stools in the water, a back-bar with lit bottles and a slatted canopy; two curtained cabanas; a
gazebo with a daybed; daybeds, loungers and umbrellas along the front; a fire-pit lounge (sofas,
armchairs, festoon poles); a boardwalk bar kiosk at the north-east corner of the first two clubs facing
the boardwalk; palms, planter beds, lamps, bollards, tiki torches flanking a lit invented-name sign at
the west entrance (facing the approaching visitor from the west), and front steps down to the sand.
Each club stands in a sand apron: 5 m sand cells laid over the grass round and in front of the plinth,
each cell traced to the ground first (wet-looking darker sand on the southern rows), with a daybed and
umbrella on the apron in front of every club. The middle club also gets a pier bar: a timber pier on
posts running south from its deck to a platform with a bar kiosk, stools, lit bottles and a lit sign.
The east club also gets a sunset stage: a raised timber stage with a slatted backdrop, speaker stacks,
benches for the audience on the deck in front of it (facing the water) and a lit SUNSET STAGE sign.
A timber boardwalk joins all three clubs along their landward (north) edge, with a connector slab from
each deck to the walk, and runs a little way past the end clubs.

Where the lines are: everything stays inside x -5000..40000 / y -108000..-103000 (the job's shore
strip). The strip straddles the waterline, so no centre line is guessed: each club tries several
centre y values (preferred -105700, then stepping south and north) and, at each, several centre x
values. A candidate is taken only when every ground sample under the plinth is dry land (above the
water surface z -3750), the ground varies by at most 500 cm under it, and Clearance.blocked_by says the
whole footprint is clear; the footprint is then claimed. Sand-apron cells, the pier, the boardwalk
segments and the apron daybeds are each ground-traced and clearance-checked on their own before
anything is queued there; blocked or wet spots are skipped and tallied. All pieces are queued in one
Batch and spawned once at the end, so every ground trace sees the level as it was, and a club whose
builder fails is rolled back whole.

Checks, per RULES.md: additions only (the only actors cleared at the start are fmcbx_* from a previous
run of this script, after the materials load); every spot checked with city_clear as above; new
materials only in /Game/City/Fix/Meadow/Beach (M_Fmcbx_*); engine shapes only; no other job's materials
or actors are touched. No people, no real brands, invented club names only. Lights are a few
shadowless points per club; the rest of the glow is emissive material.

Run in the live editor (PC session only):
    py "Scripts/fix_meadow_coast_beach.py"
Log: fix_meadow_coast_beach.txt next to this script. Safe to re-run (clears only fmcbx_* first).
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

P = "fmcbx_"
FOLDER = "City/Fix/Meadow/Beach"
ASSETS = "/Game/City/Fix/Meadow/Beach"      # this job's own materials live here, nowhere else

CUBE = "/Engine/BasicShapes/Cube"               # 100 cm across, centred
CYL = "/Engine/BasicShapes/Cylinder"            # 100 cm tall and across, centred, axis +Z
SPHERE = "/Engine/BasicShapes/Sphere"           # 100 cm across, centred
CONE = "/Engine/BasicShapes/Cone"               # 100 cm tall and across, centred

# The meadow ocean shore (job row): x -5000..40000, y -108000..-103000. Water surface z -3750
# (RULES.md heights); a ground sample at or under it (plus a small dry margin) is not dry land.
STRIP_X0, STRIP_X1 = -5000.0, 40000.0
STRIP_Y0, STRIP_Y1 = -108000.0, -103000.0
WATER_Z = -3750.0
DRY_Z = WATER_Z + 25.0

DECK_W, DECK_D = 9000.0, 2700.0             # along-shore length, cross-shore depth (cm)
PLINTH_W, PLINTH_D = 9400.0, 2900.0         # plinth rim: 200 cm on the east/west faces, 100 cm north/south
CLUB_H = 1000.0                             # clearance height allowed over a club (palms included)
MAX_RANGE = 500.0                           # widest ground variation allowed under one club (cm)
CENTRES = (3500.0, 17500.0, 31500.0)        # preferred club centres, x
CY_CANDIDATES = (-105700.0, -106100.0, -105300.0, -106450.0, -104900.0, -105900.0, -106300.0, -105000.0)
# The middle club carries the pier bar south from its deck, so it tries the northerly centre lines
# first: there the deck sits far enough north of the strip's south edge for a real pier run.
PIER_CY_CANDIDATES = (-104900.0, -105000.0, -105300.0, -105700.0, -106100.0, -105900.0, -106300.0, -106450.0)
X_OFFSETS = (0.0, -800.0, 800.0, -1600.0, 1600.0, -2400.0, 2400.0, -3200.0, 3200.0)
MIN_SPACING = 10200.0                       # centres stay this far apart (plinth 9400 + breathing room)
WALK_OFF = 1700.0                           # boardwalk centre line offset north of a club centre
APRON_CELL = 500.0

NAMES = ["MEADOW TIDE CLUB", "CORAL COAST CLUB", "SUNDOWN MEADOW CLUB"]

# This job's own materials (flat colours, made in ASSETS on first run, reused after):
# key -> (asset name, (r, g, b), roughness, metallic, emissive strength)
NEW_MATS = {
    "deck_pale": ("M_Fmcbx_DeckPale", (0.78, 0.73, 0.64), 0.90, 0.0, 0.0),
    "plinth_stone": ("M_Fmcbx_PlinthStone", (0.60, 0.58, 0.53), 0.92, 0.0, 0.0),
    "stone_dark": ("M_Fmcbx_StoneDark", (0.34, 0.33, 0.30), 0.92, 0.0, 0.0),
    "timber": ("M_Fmcbx_Timber", (0.52, 0.38, 0.22), 0.85, 0.0, 0.0),
    "timber_dark": ("M_Fmcbx_TimberDark", (0.34, 0.23, 0.13), 0.88, 0.0, 0.0),
    "white_render": ("M_Fmcbx_WhiteRender", (0.88, 0.87, 0.82), 0.80, 0.0, 0.0),
    "sign_dark": ("M_Fmcbx_SignDark", (0.08, 0.10, 0.13), 0.60, 0.2, 0.0),
    "cream_fabric": ("M_Fmcbx_FabricCream", (0.85, 0.79, 0.66), 0.95, 0.0, 0.0),
    "teal_fabric": ("M_Fmcbx_FabricTeal", (0.06, 0.42, 0.45), 0.95, 0.0, 0.0),
    "coral_fabric": ("M_Fmcbx_FabricCoral", (0.78, 0.34, 0.25), 0.95, 0.0, 0.0),
    "black_metal": ("M_Fmcbx_BlackMetal", (0.05, 0.05, 0.06), 0.45, 0.8, 0.0),
    "steel": ("M_Fmcbx_Steel", (0.56, 0.58, 0.61), 0.35, 0.9, 0.0),
    "brass": ("M_Fmcbx_Brass", (0.72, 0.53, 0.22), 0.32, 0.9, 0.0),
    "pool_water": ("M_Fmcbx_PoolWater", (0.04, 0.42, 0.52), 0.10, 0.0, 0.35),
    "pool_floor": ("M_Fmcbx_PoolFloor", (0.68, 0.84, 0.84), 0.60, 0.0, 0.0),
    "sand_pale": ("M_Fmcbx_SandPale", (0.80, 0.70, 0.48), 0.95, 0.0, 0.0),
    "sand_wet": ("M_Fmcbx_SandWet", (0.55, 0.45, 0.30), 0.70, 0.0, 0.0),
    "leaf": ("M_Fmcbx_Leaf", (0.15, 0.37, 0.17), 0.92, 0.0, 0.0),
    "bark": ("M_Fmcbx_Bark", (0.36, 0.25, 0.16), 0.92, 0.0, 0.0),
    "fire_glow": ("M_Fmcbx_FireGlow", (1.00, 0.45, 0.10), 0.50, 0.0, 5.0),
    "bulb_warm": ("M_Fmcbx_BulbWarm", (1.00, 0.80, 0.55), 0.40, 0.0, 6.0),
    "bottle_teal": ("M_Fmcbx_BottleTeal", (0.05, 0.45, 0.48), 0.15, 0.0, 0.9),
    "bottle_green": ("M_Fmcbx_BottleGreen", (0.08, 0.38, 0.16), 0.15, 0.0, 0.9),
    "bottle_clear": ("M_Fmcbx_BottleClear", (0.75, 0.82, 0.80), 0.15, 0.0, 0.5),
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
    leaves any previous fmcbx_ build intact."""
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
    a.set_actor_label(P + label)   # first: a failure below still leaves an fmcbx_ actor to clear next run
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_editor_subsystem(unreal.SubobjectDataSubsystem)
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
    """A label unique in this run (a re-run clears all fmcbx_ actors first, so per-run is enough)."""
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
    pw, pd = 3000.0, 1200.0                     # along-shore length, cross-shore depth
    b.boxb("pool_floor", "pool_floor", x, y, z0, z0 + 8.0, pw, pd)
    for sgn in (-1.0, 1.0):
        b.boxb("pool_wall", "plinth_stone", x + sgn * (pw / 2.0 - 10.0), y, z0, z0 + 62.0, 20.0, pd)
        b.boxb("pool_wall", "plinth_stone", x, y + sgn * (pd / 2.0 - 10.0), z0, z0 + 62.0, pw - 40.0, 20.0)
    b.boxb("pool_water", "pool_water", x, y, z0 + 8.0, z0 + 54.0, pw - 40.0, pd - 40.0, shadow=False)
    for sgn in (-1.0, 1.0):
        b.boxb("pool_coping", "white_render", x + sgn * (pw / 2.0 - 10.0), y, z0 + 62.0, z0 + 69.0, 60.0, pd + 80.0)
        b.boxb("pool_coping", "white_render", x, y + sgn * (pd / 2.0 - 10.0), z0 + 62.0, z0 + 69.0, pw - 40.0, 60.0)
    for k in range(6):                          # underwater lights along both long walls
        ux = x - pw / 2.0 + 250.0 + k * 500.0
        b.cyl("pool_light", "bulb_warm", ux, y - pd / 2.0 + 8.0, z0 + 6.0, z0 + 7.4, 8.0, shadow=False)
        b.cyl("pool_light", "bulb_warm", ux, y + pd / 2.0 - 8.0, z0 + 6.0, z0 + 7.4, 8.0, shadow=False)
    # entry steps on the deck at the pool's east end, up to the coping
    b.boxb("pool_step", "white_render", x + pw / 2.0 + 130.0, y, z0, z0 + 35.0, 200.0, 600.0)
    b.boxb("pool_step", "white_render", x + pw / 2.0 + 15.0, y, z0, z0 + 62.0, 30.0, 600.0)
    # swim-up counter in the water along the pool's north wall, stools in the water south of it
    cy = y + 250.0
    b.boxb("swim_counter", "white_render", x, cy, z0 + 8.0, z0 + 96.0, 2000.0, 80.0)
    b.boxb("swim_top", "white_render", x, cy, z0 + 96.0, z0 + 103.0, 2080.0, 124.0)
    b.boxb("swim_flute", "black_metal", x, cy - 43.0, z0 + 16.0, z0 + 88.0, 1960.0, 6.0)
    b.boxb("swim_led", "bulb_warm", x, cy - 46.0, z0 + 88.0, z0 + 92.0, 1960.0, 4.0, shadow=False)
    sx = x - 850.0
    while sx <= x + 850.0:
        stool(b, sx, y + 165.0, z0 + 8.0, z0 + 68.0)
        sx += 425.0
    # back-bar on the deck north of the pool, with a slatted canopy over it
    by = y + pd / 2.0 + 430.0
    back_bar(b, x, by, z0, 2200.0)
    for dx in (-1150.0, 1150.0):
        for dy in (-250.0, 400.0):
            b.cyl("canopy_post", "white_render", x + dx, by + dy, z0, z0 + 294.0, 6.0)
    for dy in (-250.0, 400.0):
        b.boxb("canopy_beam", "timber", x, by + dy, z0 + 292.0, z0 + 304.0, 2400.0, 14.0)
    for k in range(7):
        b.boxb("canopy_slat", "timber", x - 1150.0 + k * 383.0, by + 75.0, z0 + 304.0, z0 + 311.0, 16.0, 700.0)
    festoon(b, x - 1150.0, by - 250.0, z0 + 284.0, x + 1150.0, by - 250.0, z0 + 284.0, sag=45.0)
    b.light("bar_light", x, by, z0 + 320.0, 600.0, 1100.0, (255, 214, 170))
    bump("pools")
    bump("swim-up bars")


def boardwalk_bar(b, x, y, z0):
    """The boardwalk bar kiosk at a club's north-east corner, facing the boardwalk (+y): posts, a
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
    b.text("sign_boardwalk_bar", "BOARDWALK BAR", x, y + 166.0, z0 + 285.0, 90.0, 24.0, (255, 226, 180))
    b.light("kiosk_light", x, y + 60.0, z0 + 330.0, 500.0, 900.0, (255, 214, 170))
    bump("boardwalk bars")


def sunset_stage(b, x, y, z0):
    """The sunset stage on a club deck, centre (x, y): a raised timber platform with a slatted
    backdrop on its south (water) edge, speaker stacks at the front corners, steps up the back,
    audience benches on the deck to the north of it facing the water, and lit signs both ways."""
    sw, sd, top = 1700.0, 900.0, 90.0
    for dx in (-750.0, -250.0, 250.0, 750.0):
        for dy in (-350.0, 0.0, 350.0):
            b.boxb("stage_block", "plinth_stone", x + dx, y + dy, z0, z0 + 72.0, 28.0, 28.0)
    b.boxb("stage_deck", "timber", x, y, z0 + 72.0, z0 + top, sw, sd)
    b.boxb("stage_fascia", "sign_dark", x, y - sd / 2.0 - 2.0, z0 + 40.0, z0 + 86.0, sw, 4.0)
    for dx in (-780.0, -390.0, 0.0, 390.0, 780.0):       # backdrop posts on the south edge
        b.boxb("stage_post", "timber_dark", x + dx, y - 400.0, z0 + top, z0 + top + 360.0, 12.0, 12.0)
    for zz in (150.0, 230.0, 310.0):                      # backdrop slats
        b.boxb("stage_slat", "timber", x, y - 400.0, z0 + top + zz, z0 + top + zz + 55.0, 1700.0, 6.0)
    b.boxb("stage_beam", "timber_dark", x, y - 400.0, z0 + top + 360.0, z0 + top + 372.0, 1760.0, 16.0)
    for dx in (-700.0, 700.0):                            # speaker stacks at the stage front corners
        b.cyl("speaker_stand", "black_metal", x + dx, y - 300.0, z0 + top, z0 + top + 55.0, 10.0)
        b.boxb("speaker_box", "black_metal", x + dx, y - 300.0, z0 + top + 55.0, z0 + top + 235.0, 70.0, 70.0)
        b.boxb("speaker_grille", "steel", x + dx, y - 262.0, z0 + top + 80.0, z0 + top + 210.0, 56.0, 4.0)
    for k in range(3):                                    # steps up the back (north side)
        b.boxb("stage_step", "timber", x, y + sd / 2.0 + 17.0 + 34.0 * k, z0 + top - 30.0 * (k + 1), z0 + top - 30.0 * k, 500.0, 34.0)
    festoon(b, x - 780.0, y - 400.0, z0 + top + 350.0, x + 780.0, y - 400.0, z0 + top + 350.0, sag=40.0)
    b.boxb("stage_sign_blade", "sign_dark", x, y - 400.0, z0 + top + 378.0, z0 + top + 452.0, 1040.0, 6.0)
    b.text("sign_sunset_stage", "SUNSET STAGE", x, y - 392.0, z0 + top + 415.0, 90.0, 34.0, (255, 226, 180))
    b.text("sign_sunset_stage_s", "SUNSET STAGE", x, y - 408.0, z0 + top + 415.0, 270.0, 34.0, (255, 226, 180))
    b.light("stage_light", x, y - 100.0, z0 + 420.0, 700.0, 1400.0, (255, 190, 120))
    for by in (y + 750.0, y + 1100.0):                    # audience benches north of the stage, facing south
        for dx in (-450.0, 450.0):
            b.boxb("bench_leg", "stone_dark", x + dx, by, z0, z0 + 42.0, 14.0, 50.0)
        b.boxb("bench_seat", "timber", x, by, z0 + 42.0, z0 + 50.0, 1400.0, 55.0)
        b.boxb("bench_back", "timber", x, by + 30.0, z0 + 50.0, z0 + 105.0, 1400.0, 8.0)
        bump("stage benches")
    bump("sunset stages")


def pier_bar(b, clear, cx, cy, deck_z):
    """The pier bar: a timber pier on posts running south from the middle club's deck centre to a
    platform over the apron/water edge with a bar kiosk. Returns 1 when built, 0 when skipped."""
    deck_south = cy - DECK_D / 2.0
    end_y = max(STRIP_Y0 + 300.0, deck_south - 2400.0)
    length = deck_south - end_y
    if length < 700.0:
        log(f"pier bar skipped at x {cx:.0f}: only {length:.0f} cm of strip south of the deck")
        return 0
    samples = []
    yy = end_y
    while yy <= deck_south + 50.0:
        gz = clear.ground(cx, yy)
        if gz is not None:
            samples.append(gz)
        yy += 400.0
    if not samples:
        log(f"pier bar skipped at x {cx:.0f}: no ground under the pier line")
        return 0
    gz_min = min(samples)
    if not clear.is_clear(cx - 600.0, cx + 600.0, end_y, deck_south + 100.0,
                          gz_min - 150.0, deck_z + 380.0, margin=0.0, what=f"pier bar at x {cx:.0f}"):
        return 0
    plat_w, plat_d = 1100.0, 1100.0
    plat_cy = end_y + plat_d / 2.0
    walk_top = deck_south
    walk_bot = plat_cy + plat_d / 2.0                     # walkway abuts the platform's north edge
    walk_len = walk_top - walk_bot
    if walk_len > 50.0:
        b.boxb("pier_walk", "timber", cx, (walk_top + walk_bot) / 2.0, deck_z - 16.0, deck_z, 500.0, walk_len)
        for sgn in (-1.0, 1.0):
            b.boxb("pier_edge", "timber_dark", cx + sgn * 238.0, (walk_top + walk_bot) / 2.0,
                   deck_z - 24.0, deck_z - 8.0, 14.0, walk_len)
            b.boxb("pier_rail", "timber_dark", cx + sgn * 238.0, (walk_top + walk_bot) / 2.0,
                   deck_z + 96.0, deck_z + 104.0, 8.0, walk_len)
    py = walk_top
    while py >= walk_bot - 50.0:                          # post pairs down to the traced ground (walkway only)
        for sgn in (-1.0, 1.0):
            gz = clear.ground(cx + sgn * 200.0, py)
            bot = (gz - 120.0) if gz is not None else min(gz_min, deck_z - 400.0)
            b.cyl("pier_post", "timber_dark", cx + sgn * 200.0, py, bot, deck_z - 16.0, 9.0)
            b.cyl("pier_railpost", "timber_dark", cx + sgn * 238.0, py, deck_z, deck_z + 98.0, 4.0)
        py -= 600.0
    b.boxb("pier_platform", "timber", cx, plat_cy, deck_z - 18.0, deck_z + 6.0, plat_w, plat_d)
    for dx in (-450.0, 450.0):
        for dy in (end_y + 120.0, plat_cy, end_y + plat_d - 120.0):
            gz = clear.ground(cx + dx, dy)
            bot = (gz - 120.0) if gz is not None else min(gz_min, deck_z - 400.0)
            b.cyl("pier_post", "timber_dark", cx + dx, dy, bot, deck_z - 18.0, 10.0)
    pz = deck_z + 6.0                                     # bar kiosk on the platform, counter facing north
    kx, ky = cx, plat_cy - 80.0
    for dx in (-330.0, 330.0):
        for dy in (-260.0, 260.0):
            b.boxb("pier_kiosk_post", "white_render", kx + dx, ky + dy, pz, pz + 300.0, 12.0, 12.0)
    b.boxb("pier_kiosk_roof", "coral_fabric", kx, ky, pz + 298.0, pz + 310.0, 820.0, 700.0)
    b.boxb("pier_kiosk_valance", "coral_fabric", kx, ky + 345.0, pz + 270.0, pz + 296.0, 816.0, 2.0)
    b.boxb("pier_kiosk_valance", "coral_fabric", kx, ky - 345.0, pz + 270.0, pz + 296.0, 816.0, 2.0)
    b.boxb("pier_counter", "white_render", kx, ky + 120.0, pz + 8.0, pz + 78.0, 640.0, 90.0)
    b.boxb("pier_top", "white_render", kx, ky + 120.0, pz + 78.0, pz + 85.0, 700.0, 134.0)
    b.boxb("pier_led", "bulb_warm", kx, ky + 172.0, pz + 70.0, pz + 74.0, 640.0, 4.0, shadow=False)
    b.boxb("pier_back", "sign_dark", kx, ky - 240.0, pz + 8.0, pz + 150.0, 640.0, 10.0)
    b.boxb("pier_shelf", "steel", kx, ky - 230.0, pz + 120.0, pz + 123.0, 600.0, 20.0)
    mks = ("bottle_teal", "bottle_green", "bottle_clear")
    for i, dx in enumerate((-200.0, -70.0, 70.0, 200.0)):
        b.cyl("pier_bottle", mks[i % 3], kx + dx, ky + 120.0, pz + 85.0, pz + 108.0, 3.4, shadow=False)
        b.cyl("pier_bottle", mks[(i + 1) % 3], kx + dx, ky - 230.0, pz + 123.0, pz + 146.0, 3.4, shadow=False)
        bump("bottles")
    for dx in (-200.0, 0.0, 200.0):
        stool(b, kx + dx, ky + 270.0, pz, pz + 68.0)
    b.text("sign_pier_bar", "PIER BAR", kx, ky + 352.0, pz + 283.0, 90.0, 28.0, (255, 226, 180))
    b.text("sign_pier_bar_s", "PIER BAR", kx, ky - 352.0, pz + 283.0, 270.0, 28.0, (255, 226, 180))
    b.light("pier_light", kx, ky, pz + 330.0, 550.0, 1000.0, (255, 214, 170))
    clear.claim(cx - 600.0, cx + 600.0, end_y, deck_south + 100.0, gz_min - 150.0, deck_z + 380.0)
    bump("pier bars")
    bump("piers")
    log(f"pier bar built at x {cx:.0f}: south from deck y {deck_south:.0f} to platform y {end_y:.0f}")
    return 1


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


def sand_apron(b, clear, cx, cy):
    """Sand laid over the grass round one club: 5 m cells over the apron rectangle (plinth footprint
    left out), each cell traced to the ground and clearance-checked first; wet cells are skipped.
    Returns the apron rectangle (x0, x1, y0, y1) actually laid over."""
    x0 = max(STRIP_X0 + 150.0, cx - 5700.0)
    x1 = min(STRIP_X1 - 150.0, cx + 5700.0)
    y0 = max(STRIP_Y0 + 150.0, cy - 3200.0)
    y1 = min(STRIP_Y1 - 150.0, cy + 1850.0)
    px0, px1 = cx - PLINTH_W / 2.0 - 250.0, cx + PLINTH_W / 2.0 + 250.0
    py0, py1 = cy - PLINTH_D / 2.0 - 250.0, cy + PLINTH_D / 2.0 + 250.0
    n_ok = n_skip = 0
    gx = x0 + APRON_CELL / 2.0
    while gx < x1:
        gy = y0 + APRON_CELL / 2.0
        while gy < y1:
            if px0 <= gx <= px1 and py0 <= gy <= py1:
                gy += APRON_CELL                       # under the plinth: no sand cell needed
                continue
            gz = clear.ground(gx, gy)
            if gz is None or gz <= DRY_Z:
                n_skip += 1
                gy += APRON_CELL
                continue
            if not clear.is_clear(gx - 300.0, gx + 300.0, gy - 300.0, gy + 300.0,
                                  gz - 20.0, gz + 60.0, margin=20.0, what=""):
                n_skip += 1
                gy += APRON_CELL
                continue
            mk = "sand_wet" if gy < cy - 2400.0 else "sand_pale"
            b.boxb("apron_cell", mk, gx, gy, gz - 18.0, gz + 10.0, APRON_CELL - 4.0, APRON_CELL - 4.0,
                   shadow=False)
            n_ok += 1
            bump("apron cells")
            gy += APRON_CELL
        gx += APRON_CELL
    bump("sand aprons")
    log(f"sand apron at x {cx:.0f}: {n_ok} cells laid over the grass, {n_skip} skipped (wet, blocked or no ground)")
    return x0, x1, y0, y1


def apron_furniture(b, clear, cx, cy, apron):
    """A daybed and umbrella on the sand apron in front of each club (west and east of centre),
    each traced to the grass under its sand cell and clearance-checked on its own."""
    ax0, ax1, ay0, ay1 = apron
    for dx in (-2600.0, 2600.0):
        x, y = cx + dx, cy - 2150.0
        if not (ax0 + 350.0 <= x <= ax1 - 350.0 and ay0 + 350.0 <= y <= ay1 - 350.0):
            continue
        gz = clear.ground(x, y)
        if gz is None or gz <= DRY_Z:
            continue
        if not clear.is_clear(x - 350.0, x + 750.0, y - 300.0, y + 300.0, gz - 10.0, gz + 320.0,
                              margin=20.0, what=""):
            continue
        daybed(b, x, y, gz + 10.0)
        umbrella(b, x + 380.0, y, gz + 10.0, "teal_fabric")
        clear.claim(x - 350.0, x + 750.0, y - 300.0, y + 300.0, gz - 10.0, gz + 320.0)
        bump("apron daybeds")


def front_steps(b, clear, step_x, cy, deck_z):
    """Steps from the deck's south edge down to the sand at step_x, when the deck stands above the
    ground there. Returns the tread count (0 when none were built)."""
    gz_south = clear.ground(step_x, cy - DECK_D / 2.0 - 350.0)
    if gz_south is None:
        return 0
    drop = deck_z - gz_south
    if drop < 25.0:
        return 0
    n = min(10, int(math.ceil(drop / 17.0)))
    if drop / n > 17.5:
        return 0
    edge_y = cy - DECK_D / 2.0                    # deck south edge
    run = 34.0 * n
    x0, x1 = step_x - 350.0, step_x + 350.0
    y1 = edge_y - 2.0
    y0 = edge_y - run - 4.0
    if y0 < STRIP_Y0 + 200.0:                     # keep the steps inside the strip
        return 0
    if not clear.is_clear(x0, x1, y0, y1, gz_south - 30.0, deck_z, margin=0.0, what=""):
        return 0
    for k in range(n):                            # tread k stands (k+1) risers below the deck
        top = deck_z - 17.0 * (k + 1)
        b.boxb("front_step", "plinth_stone", step_x, edge_y - 17.0 - 34.0 * k, top - 120.0, top, 700.0, 34.0)
    clear.claim(x0, x1, y0, y1, gz_south - 30.0, deck_z)
    bump("front steps")
    return n


def build_club(b, rng, idx, name, cx, cy, deck_z, mn, clear):
    """One full beach club on its plinth (deck top is deck_z; the club fronts the water at -y).
    idx 1 (middle) also gets the pier bar; idx 2 (east) gets the sunset stage instead of a kiosk."""
    # plinth (solid, buried below the lowest ground), deck slab and a darker inlay border
    b.boxb("plinth", "plinth_stone", cx, cy, mn - 100.0, deck_z - 8.0, PLINTH_W, PLINTH_D)
    b.boxb("deck", "deck_pale", cx, cy, deck_z - 8.0, deck_z, DECK_W, DECK_D)
    b.boxb("deck_inlay", "stone_dark", cx, cy + DECK_D / 2.0 - 330.0, deck_z, deck_z + 2.0, DECK_W - 600.0, 60.0)
    b.boxb("deck_inlay", "stone_dark", cx, cy - DECK_D / 2.0 + 330.0, deck_z, deck_z + 2.0, DECK_W - 600.0, 60.0)
    b.boxb("deck_inlay", "stone_dark", cx - DECK_W / 2.0 + 330.0, cy, deck_z, deck_z + 2.0, 60.0, DECK_D - 720.0)
    b.boxb("deck_inlay", "stone_dark", cx + DECK_W / 2.0 - 330.0, cy, deck_z, deck_z + 2.0, 60.0, DECK_D - 720.0)
    bump("plinth decks")
    # connector slab from the deck's north edge to the boardwalk line
    b.boxb("walk_link", "timber", cx, cy + DECK_D / 2.0 + 175.0, deck_z - 8.0, deck_z, 700.0, 350.0)
    # west end: pool with swim-up bar (pool basin centre x cx-2600, y cy-300)
    swim_pool_bar(b, cx - 2600.0, cy - 300.0, deck_z)
    # two curtained cabanas along the landward side, opening to the water
    cabana(b, cx + 900.0, cy + 850.0, deck_z, "cream_fabric")
    cabana(b, cx + 2600.0, cy + 850.0, deck_z, "teal_fabric")
    is_stage = idx == 2
    if is_stage:
        gazebo(b, cx + 1900.0, cy - 850.0, deck_z)
        daybed(b, cx - 700.0, cy - 1050.0, deck_z)
        umbrella(b, cx - 1050.0, cy - 1050.0, deck_z, "teal_fabric")
        daybed(b, cx + 700.0, cy - 1050.0, deck_z)
        umbrella(b, cx + 1050.0, cy - 1050.0, deck_z, "cream_fabric")
        sunset_stage(b, cx + 3300.0, cy - 750.0, deck_z)
    else:
        # gazebo on the front, east of centre; daybeds and loungers along the front
        gazebo(b, cx + 2400.0, cy - 700.0, deck_z)
        daybed(b, cx - 700.0, cy - 1050.0, deck_z)
        umbrella(b, cx - 1050.0, cy - 1050.0, deck_z, "teal_fabric")
        daybed(b, cx + 1200.0, cy - 1050.0, deck_z)
        umbrella(b, cx + 1550.0, cy - 1050.0, deck_z, "cream_fabric")
        lounger(b, cx + 3300.0, cy - 1050.0, deck_z)
        lounger(b, cx + 3800.0, cy - 1050.0, deck_z)
        umbrella(b, cx + 3550.0, cy - 1050.0, deck_z, "coral_fabric")
        # boardwalk bar at the north-east corner, facing the boardwalk
        boardwalk_bar(b, cx + 3800.0, cy + 950.0, deck_z)
    # fire-pit lounge, centre-north, with festoon poles round it
    fx, fy = cx + 200.0, cy - 500.0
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
    # planting, lamps, bollards along the walk edge, palms at the corners, torches by the sign
    planter(b, cx - 1200.0, cy + 1220.0, deck_z, 900.0)
    planter(b, cx + 1500.0, cy + 1220.0, deck_z, 900.0)
    lamp_post(b, cx - 100.0, cy + 1220.0, deck_z, with_light=True)
    lamp_post(b, cx + 4200.0, cy + 300.0, deck_z)
    for bx in (-4500.0, -3000.0, -1500.0, 1500.0, 3000.0, 4500.0):
        bollard(b, cx + bx, cy + 1325.0, deck_z)
    for dx, dy in ((-4200.0, 1150.0), (4250.0, 1150.0), (4200.0, -1150.0), (-4250.0, -1150.0)):
        palm(b, rng, cx + dx, cy + dy, deck_z, rng.uniform(700.0, 900.0))
    club_sign(b, cx - 4350.0, cy, deck_z, name)
    for dy in (-450.0, 450.0):
        tiki_torch(b, cx - 4150.0, cy + dy, deck_z)
    b.light("club_light", cx + 1400.0, cy - 750.0, deck_z + 340.0, 450.0, 1500.0, (190, 225, 255))
    front_steps(b, clear, cx - 1800.0, cy, deck_z)
    apron = sand_apron(b, clear, cx, cy)
    apron_furniture(b, clear, cx, cy, apron)
    if idx == 1:
        pier_bar(b, clear, cx, cy, deck_z)
    bump("clubs")


# ------------------------------------------------------------------ run
def club_spot(clear, cx, cy):
    """Ground and clearance for one candidate club centre, or (None, reason).
    Samples clear.ground() on a 15-point grid (every sample must be dry land), then checks the
    whole plinth footprint box."""
    if cx - PLINTH_W / 2.0 < STRIP_X0 + 100.0 or cx + PLINTH_W / 2.0 > STRIP_X1 - 100.0:
        return None, "outside the strip"
    if cy - PLINTH_D / 2.0 < STRIP_Y0 + 100.0 or cy + PLINTH_D / 2.0 > STRIP_Y1 - 100.0:
        return None, "outside the strip"
    zs = []
    for du in (-4200.0, -2100.0, 0.0, 2100.0, 4200.0):
        for dv in (-1200.0, 0.0, 1200.0):
            gz = clear.ground(cx + du, cy + dv)
            if gz is None:
                return None, "no ground under the club"
            if gz <= DRY_Z:
                return None, f"not dry land under the club (ground {gz:.0f} at water level)"
            zs.append(gz)
    mn, mx = min(zs), max(zs)
    if mx - mn > MAX_RANGE:
        return None, f"ground varies {mx - mn:.0f} cm under the club"
    x0, x1 = cx - PLINTH_W / 2.0, cx + PLINTH_W / 2.0
    y0, y1 = cy - PLINTH_D / 2.0, cy + PLINTH_D / 2.0
    why = clear.blocked_by(x0, x1, y0, y1, mn - 120.0, mx + CLUB_H, margin=50.0)
    if why is not None:
        return None, f"blocked by {why}"
    return (mn, mx), None


def boardwalk(b, clear, built):
    """The timber boardwalk joining the clubs along their landward edge, plus a run past each end
    club: 5 m plank segments along the polyline through every built club's walk line, each segment
    ground-traced (dry land only) and clearance-checked before it is queued."""
    if not built:
        return 0
    pts = [(built[0][1] - 6500.0, built[0][2] + WALK_OFF)]
    for _name, cx, cy, _dz in built:
        pts.append((cx, cy + WALK_OFF))
    pts.append((built[-1][1] + 6500.0, built[-1][2] + WALK_OFF))
    seg = 500.0
    n_ok = n_skip = 0
    first_skip = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        leg_len = math.hypot(bx - ax, by - ay)
        if leg_len < 1.0:
            continue
        yaw = math.degrees(math.atan2(by - ay, bx - ax))
        ux, uy = (bx - ax) / leg_len, (by - ay) / leg_len
        px_, py_ = -uy, ux                                # left-hand perpendicular
        n_seg = max(1, int(math.ceil(leg_len / seg)))
        for i in range(n_seg):
            t0, t1 = i / n_seg, (i + 1) / n_seg
            mx_, my_ = ax + (bx - ax) * (t0 + t1) / 2.0, ay + (by - ay) * (t0 + t1) / 2.0
            if not (STRIP_X0 + 200.0 <= mx_ <= STRIP_X1 - 200.0 and STRIP_Y0 + 200.0 <= my_ <= STRIP_Y1 - 200.0):
                n_skip += 1
                continue
            gz = clear.ground(mx_, my_)
            if gz is None or gz <= DRY_Z:
                n_skip += 1
                if len(first_skip) < 3:
                    first_skip.append(f"at ({mx_:.0f},{my_:.0f}): no dry ground")
                continue
            hx = abs(ux) * seg / 2.0 + abs(px_) * 200.0
            hy = abs(uy) * seg / 2.0 + abs(py_) * 200.0
            if not clear.is_clear(mx_ - hx, mx_ + hx, my_ - hy, my_ + hy, gz - 20.0, gz + 120.0,
                                  margin=10.0, what=""):
                why = clear.blocked_by(mx_ - hx, mx_ + hx, my_ - hy, my_ + hy, gz - 20.0, gz + 120.0, margin=10.0)
                n_skip += 1
                if len(first_skip) < 3:
                    first_skip.append(f"at ({mx_:.0f},{my_:.0f}): blocked by {why}")
                continue
            seg_len = leg_len / n_seg
            b.box("walk_plank", "timber", mx_, my_, gz + 12.0, seg_len - 6.0, 400.0, 8.0, yaw=yaw)
            for sgn in (-1.0, 1.0):
                ox, oy = mx_ + sgn * 170.0 * px_, my_ + sgn * 170.0 * py_
                b.box("walk_stringer", "timber_dark", ox, oy, gz + 5.0, seg_len - 6.0, 12.0, 6.0, yaw=yaw)
            if n_ok % 4 == 0:                             # a support post pair every 20 m
                sx_, sy_ = ax + (bx - ax) * t0, ay + (by - ay) * t0
                for sgn in (-1.0, 1.0):
                    b.boxb("walk_post", "timber_dark", sx_ + sgn * 170.0 * px_, sy_ + sgn * 170.0 * py_,
                           gz - 60.0, gz + 8.0, 14.0, 14.0)
            clear.claim(mx_ - hx, mx_ + hx, my_ - hy, my_ + hy, gz - 20.0, gz + 120.0)
            n_ok += 1
            bump("walk planks")
    log(f"boardwalk: {n_ok} of {n_ok + n_skip} segments built"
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
    log(f"shore strip x {STRIP_X0:.0f}..{STRIP_X1:.0f}, y {STRIP_Y0:.0f}..{STRIP_Y1:.0f}; "
        f"clubs need dry ground above z {DRY_Z:.0f} (water surface {WATER_Z:.0f}), level to {MAX_RANGE:.0f} cm")

    b = Batch()
    built = []                  # (name, cx, cy, deck_z)
    for idx, name in enumerate(NAMES):
        rng = random.Random(20261215 + idx)
        tally = {}
        found = None
        cy_candidates = PIER_CY_CANDIDATES if idx == 1 else CY_CANDIDATES
        for cy in cy_candidates:
            for dx in X_OFFSETS:
                cx = CENTRES[idx] + dx
                if any(abs(cx - bcx) < MIN_SPACING for _n, bcx, _cy, _dz in built):
                    continue
                got, reason = club_spot(clear, cx, cy)
                if got is None:
                    tally[reason] = tally.get(reason, 0) + 1
                    continue
                found = (cx, cy) + got
                break
            if found is not None:
                break
        if found is None:
            detail = "; ".join(f"{k} ({v})" for k, v in sorted(tally.items())) or "no spot"
            log(f"skip club {idx + 1} {name}: {detail}")
            continue
        cx, cy, mn, mx = found
        deck_z = mx + 26.0
        snap = b.snapshot()
        try:
            build_club(b, rng, idx, name, cx, cy, deck_z, mn, clear)
        except Exception:  # noqa: BLE001
            b.rollback(snap)
            log(f"club {name} builder failed at ({cx:.0f}, {cy:.0f}); nothing queued for it\n"
                + traceback.format_exc())
            continue
        clear.claim(cx - PLINTH_W / 2.0, cx + PLINTH_W / 2.0, cy - PLINTH_D / 2.0, cy + PLINTH_D / 2.0,
                    mn - 120.0, mx + CLUB_H)
        built.append((name, cx, cy, deck_z))
        log(f"built beach club {len(built)} of 3: {name} at x {cx:.0f}, y {cy:.0f}, pool centre "
            f"x {cx - 2600.0:.0f}, deck top z {deck_z:.0f} (ground {mn:.0f}..{mx:.0f}); from "
            f"(-6000, -70000, 8000) looking +x this club is "
            f"{'ahead, in view' if cx > -6000.0 else 'behind the viewpoint'}")

    boardwalk(b, clear, built)
    b.flush()

    log(f"beach clubs built: {len(built)} of 3 ({', '.join(n for n, _x, _y, _z in built) or 'none'})")
    for key in ("clubs", "plinth decks", "pools", "swim-up bars", "back bars", "cabanas", "gazebos",
                "daybeds", "loungers", "umbrellas", "sofas", "armchairs", "fire pits", "boardwalk bars",
                "pier bars", "piers", "sunset stages", "stage benches", "sand aprons", "apron cells",
                "apron daybeds", "palms", "planter beds", "lamps", "bollards", "tiki torches",
                "festoon spans", "festoon poles", "stools", "bottles", "front steps", "walk planks",
                "signs", "lights"):
        if CNT.get(key):
            log(f"  {key}: {CNT[key]}")
    if len(built) < 3:
        log("WARNING: fewer than three clubs fit; the skips above say why (wet or sloping ground, "
            "or another job's pieces in the way). Re-running after the obstructing job moves will "
            "fill the gaps.")


LOG_PATH = os.path.splitext(__file__)[0] + ".txt"
try:
    run()
except Exception:
    LOG.append("FATAL\n" + traceback.format_exc())
    print("FATAL\n" + traceback.format_exc())
with open(LOG_PATH, "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print(f"wrote {LOG_PATH}")
