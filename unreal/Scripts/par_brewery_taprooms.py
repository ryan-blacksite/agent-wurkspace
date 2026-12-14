"""par_brewery_taprooms: Brewery taprooms with copper tanks, long tables, lawn games (job 1117).

SWARM.md job row 1117, word for word:
"| 1117 | `par_brewery_taprooms` | Brewery taprooms: big copper-tank taprooms with long tables and outdoor
lawn games | `pbt2x_` | `City/Paradise/BreweryTaprooms` |  | open |"

Governing text (SWARM.md utopia rule, Dec 13): the city is a utopia loaded with places to hang out, so
every city job adds places where people gather and talk on top of what is built. Add-only: never move,
replace, hide or delete anything already built. Your job's "Removes" is nothing. Stay in your job's places,
use city_clear.Clearance before every piece, stand things on clear.ground(x, y), skip and log where that
finds nothing usable. Invented names, no people, no real brands. Every RULES.md pass holds (two rules,
city build-out rules, Map Check clean, photoreal bar). No final passes until Ryan says.

What it builds (label prefix pbt2x_, folder City/Paradise/BreweryTaprooms; existing materials and engine
shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three brewery taprooms: one each in the sports, techpark and market districts, each on the first
  block centre that fits a clear flat 48 x 34 m site (plus a 3 m grass apron, at least 5 m inside the block
  line, traced dry land with at most 300 cm of spread, clear of every existing building with
  `city_clear.Clearance`, clear of the River Walk keep-out, never in bay water). A district with no fitting
  block is logged and the next is tried; a taproom that cannot be built is skipped whole, never half.
- Each taproom: a grass apron, gravel yard and kerb ring; an open-front tap hall (render walls, dark metal
  roof, serving counter with brass rail and taps, back bar with lit bottles, stools, invented-name fascia);
  a tank gallery of four big copper brew tanks under a canopy; three long timber tables with benches, mugs
  and candles; an outdoor lawn-games patch (turf lawn, a bocce strip, two cornhole boards with bags);
  shade trees, festoon lights over the tables, planters, bins and bollard path lights. Repeated parts are
  instanced (one ISM actor per part); point lights cast no shadows and are capped, the rest of the night
  glow is emissive. No people, no real brands.

Run in the live editor (PC session only):
    py "Scripts/par_brewery_taprooms.py"
Log: par_brewery_taprooms.txt next to this script. Safe to re-run: it destroys every pbt2x_ actor first
(after every reused asset path has loaded, so a missing asset stops the run before anything is destroyed).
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
import city_plan as CP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pbt2x_"
FOLDER = "City/Paradise/BreweryTaprooms"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths match sibling par_* scripts on main.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "turf": [RB + "M_RBT_Lawn", PD + "MI_ParkX_Grass"],
    "gravel": [BAY + "MI_Bay_Gravel", LX + "M_Lifex_PaverField"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "white": [PLZ + "M_PLZ_White"],
    "render": [PLZ + "M_PLZ_White"],
    "timber": [LX + "M_Lifex_WoodLight"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "copper": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "line": [SG + "M_SGN_ReflWhite", PLZ + "M_PLZ_White"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "bark": [LX + "M_Lifex_Bark"],
    "leaf": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "candle": [LX + "M_Lifex_Candle"],
    "canvas": [LX + "M_Lifex_UmbCream"],
    "canvas_red": [LX + "M_Lifex_FlowerRed"],
    "canvas_teal": [LX + "M_Lifex_AwningTeal"],
    "counterglow": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
}

TAPROOM_NAMES = ["The Copper Kettle", "Barley & Oak", "The Hop Yard",
                 "Mash Tun Hall", "Copperline Brewing", "The Ferment House"]
NAME_STEMS = ["Copper", "Barley", "Hop", "Malt", "Kettle", "Oak", "Amber", "Cinder"]
NAME_TAILS = ["Taproom", "Brew Hall", "Beer Garden", "Ale House", "Fermentory", "Hop Yard"]

WANT_DISTRICTS = ["sports", "techpark", "market"]
SITE_W, SITE_D = 4800.0, 3400.0
FLAT_TOL = 300.0
WATER_TOL = 5.0
MAX_LIGHTS = 24

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before
    anything is destroyed (RULES.md checklist item 8)."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log(f"material {key}: first choice missing, using {path}")
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    log(f"materials: {len(M)} existing materials loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM component)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "candle", "counter", "canvas")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def put(self, label, mesh, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) <= 0.0:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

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
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (heights above
    the frame) unless *c (a centre height). World pieces are axis-aligned to the frame yaw."""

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


def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


class Names:
    """Invented taproom names that never run dry and never repeat (seeded, so a re-run matches)."""

    def __init__(self, pool, stems, tag):
        self.pool = list(pool)
        random.Random(OP.seed(tag + "-names")).shuffle(self.pool)
        self.stems = list(stems)
        self.rng = random.Random(OP.seed(tag + "-more"))
        self.used = set()

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        for _ in range(1000):
            n = f"The {self.rng.choice(self.stems)} {self.rng.choice(NAME_TAILS)}"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free name")


# ------------------------------------------------------------------ small parts
def shade_tree(f, rng, lx, ly, z0, s=1.0):
    """A shade tree: root flare, a leaning trunk, three scaffold limbs and a crown of
    small leaf-card clusters (never one ball). Foot at (lx, ly, z0)."""
    tf = f.sub(lx, ly, 0.0, z0)
    la = rng.uniform(0.0, 360.0)
    tf.cyl("tree_flare", "bark", 0.0, 0.0, -2.0, 60.0 * s, 58.0 * s)
    tf.cyl("tree_trunk", "bark", 0.0, 0.0, 40.0 * s, 430.0 * s, 28.0 * s)
    tops = []
    for k in range(3):
        a = la + k * 120.0 + rng.uniform(-14.0, 14.0)
        r = math.radians(a)
        bx, by = math.cos(r) * 175.0 * s, math.sin(r) * 175.0 * s
        tf.box("tree_limb", "bark", bx / 2.0, by / 2.0, 380.0 * s, 530.0 * s, 380.0 * s, 20.0 * s,
               yaw=a, pitch=38.0)
        tops.append((bx, by, 545.0 * s, a))
    spots = list(tops)
    for (bx, by, bz, _a) in tops:
        for j in range(2):
            spots.append((bx * rng.uniform(0.45, 0.8), by * rng.uniform(0.45, 0.8),
                          bz * rng.uniform(0.72, 0.9) + j * 55.0 * s, rng.uniform(0.0, 360.0)))
    for j in range(3):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(20.0, 190.0) * s
        spots.append((math.cos(math.radians(a)) * rr, math.sin(math.radians(a)) * rr,
                      rng.uniform(520.0, 700.0) * s, a))
    for (sx, sy, sz, _a) in spots:
        sc = rng.uniform(90.0, 150.0) * s
        tf.box("tree_leaf", rng.choice(("leaf", "leaf")), sx, sy, sz - sc / 2.0, sz + sc / 2.0,
               sc, sc * 0.7)
    tf.cyl("tree_mulch", "soil", 0.0, 0.0, 0.5, 7.0, 140.0 * s)
    bump("shade trees")


def long_table(f, rng, lx, ly, z0, yaw=0.0, number=1):
    """A long timber table for twelve: a pale timber top on three dark steel trestles,
    timber benches both sides, mugs and a candle on top."""
    tf = f.sub(lx, ly, yaw, z0)
    L, W = 560.0, 95.0
    tf.box("tab_top", "timber", 0.0, 0.0, 72.0, 80.0, L, W)
    tf.box("tab_edge", "black", 0.0, 0.0, 68.0, 72.0, L + 4.0, W + 4.0)
    for sx in (-190.0, 0.0, 190.0):
        tf.box("tab_leg_a", "darkmetal", sx, -30.0, 0.0, 68.0, 8.0, 8.0)
        tf.box("tab_leg_b", "darkmetal", sx, 30.0, 0.0, 68.0, 8.0, 8.0)
        tf.box("tab_foot", "darkmetal", sx, 0.0, 0.0, 8.0, 10.0, 90.0)
        tf.box("tab_cross", "darkmetal", sx, 0.0, 30.0, 38.0, 8.0, 68.0)
    tf.box("tab_stretcher", "darkmetal", 0.0, 0.0, 24.0, 30.0, 380.0, 8.0)
    for sy in (-1.0, 1.0):
        tf.box("bench_seat", "timber", 0.0, sy * 105.0, 44.0, 50.0, L - 20.0, 32.0)
        for sx in (-190.0, 0.0, 190.0):
            tf.box("bench_leg", "darkmetal", sx, sy * 105.0, 0.0, 44.0, 8.0, 28.0)
    tf.box("tab_number", "white", -L / 2.0 + 30.0, 0.0, 80.0, 108.0, 4.0, 26.0)
    tf.text("tab_num", str(number), -L / 2.0 + 30.0, 14.0, 94.0, 9.0, (40, 30, 20), yaw=90.0)
    for i in range(6):
        mx = -200.0 + i * 80.0 + rng.uniform(-8.0, 8.0)
        tf.cyl("tab_mug", "canvas", mx, rng.choice((-22.0, 22.0)), 80.0, 94.0, 5.5)
        tf.cyl("tab_mug_band", "copper", mx, rng.choice((-22.0, 22.0)), 86.0, 90.0, 6.0)
    tf.cyl("tab_candle", "candle", 120.0, 0.0, 80.0, 93.0, 3.0)
    tf.ell("tab_flame", "bulb_warm", 120.0, 0.0, 96.0, 2.0, 2.0, 3.0)
    bump("long tables")


def copper_tank(f, lx, ly, z0, s=1.0):
    """A big copper brew tank on a stone plinth: steel legs, copper body and lid,
    dark bands, a brass-look valve wheel and a sample tap. Foot at (lx, ly, z0)."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.box("tnk_plinth", "stone", 0.0, 0.0, 0.0, 26.0, 360.0 * s, 360.0 * s)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tf.box("tnk_leg", "steel", sx * 120.0 * s, sy * 120.0 * s, 26.0, 110.0 * s, 14.0, 14.0)
    tf.cyl("tnk_body", "copper", 0.0, 0.0, 110.0 * s, 560.0 * s, 140.0 * s)
    tf.ell("tnk_lid", "copper", 0.0, 0.0, 585.0 * s, 140.0 * s, 140.0 * s, 55.0 * s)
    tf.cyl("tnk_cap", "darkmetal", 0.0, 0.0, 630.0 * s, 650.0 * s, 22.0 * s)
    for bz in (200.0 * s, 330.0 * s, 460.0 * s):
        tf.cyl("tnk_band", "darkmetal", 0.0, 0.0, bz - 8.0 * s, bz + 8.0 * s, 143.0 * s)
    tf.cyl("tnk_pipe", "steel", 0.0, 150.0 * s, 26.0, 150.0 * s, 9.0 * s)
    tf.cyl("tnk_tap", "copper", 0.0, 162.0 * s, 120.0 * s, 150.0 * s, 4.0 * s)
    tf.box("tnk_gauge", "glass", 60.0 * s, 138.0 * s, 300.0 * s, 340.0 * s, 18.0, 3.0)
    bump("copper tanks")


def tap_hall(b, cx, cy, pz, name, rng):
    """The open-front tap hall on the yard's west side: render walls, dark metal roof on
    steel posts, serving counter with brass rail and taps, lit back bar, stools, fascia sign."""
    f = Frame(b, cx, cy, pz, 0.0)
    W, D, H = 2000.0, 2600.0, 560.0
    f.box("hall_slab", "stone", 0.0, 0.0, 0.0, 26.0, W, D)
    f.box("hall_deck", "timber", 0.0, 0.0, 26.0, 32.0, W - 40.0, D - 40.0)
    f.box("hall_back", "render", -W / 2.0 + 15.0, 0.0, 32.0, 32.0 + H, 30.0, D)
    for sy in (-1.0, 1.0):
        f.box("hall_side", "render", 0.0, sy * (D / 2.0 - 15.0), 32.0, 32.0 + H, W, 30.0)
        f.box("hall_cap", "darkmetal", 0.0, sy * (D / 2.0 - 15.0), 32.0 + H, 42.0 + H, W + 4.0, 34.0)
    f.box("hall_back_cap", "darkmetal", -W / 2.0 + 15.0, 0.0, 32.0 + H, 42.0 + H, 34.0, D + 4.0)
    for sy in (-1.0, 1.0):
        f.cyl("hall_post", "steel", W / 2.0 + 60.0, sy * (D / 2.0 + 60.0), 0.0, 42.0 + H + 80.0, 10.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.cyl("hall_post_back", "steel", sx * (W / 2.0 - 60.0), sy * (D / 2.0 - 60.0),
                  32.0, 32.0 + H, 8.0)
    f.box("hall_roof", "darkmetal", 0.0, 0.0, 42.0 + H, 66.0 + H, W + 260.0, D + 260.0)
    f.box("hall_roof_glow", "glow_warm", W / 2.0 + 130.5, 0.0, 46.0 + H, 58.0 + H, 2.0, D - 200.0)
    f.box("hall_sign", "black", W / 2.0 + 124.0, 0.0, 66.0 + H, 166.0 + H, 8.0, D - 700.0)
    f.box("hall_sign_face", "glow_warm", W / 2.0 + 128.5, 0.0, 76.0 + H, 156.0 + H, 1.0, D - 740.0)
    f.text("hall_name", name, W / 2.0 + 130.5, 0.0, 116.0 + H, 14.0, (60, 38, 14), yaw=0.0)
    # serving counter near the open front, back bar against the west wall
    fx = W / 2.0 - 300.0
    f.box("hall_counter", "render", fx, 0.0, 32.0, 140.0, 60.0, D - 700.0)
    f.box("hall_counter_top", "timber", fx, 0.0, 140.0, 147.0, 100.0, D - 660.0)
    f.box("hall_rail", "copper", fx + 52.0, 0.0, 62.0, 68.0, 4.0, D - 760.0)
    f.box("hall_backbar", "black", -W / 2.0 + 80.0, 0.0, 72.0, 32.0 + H - 60.0, 26.0, D - 400.0)
    f.box("hall_backbar_glow", "counterglow", -W / 2.0 + 94.0, 0.0, 92.0, 32.0 + H - 80.0, 1.5, D - 440.0)
    for sz in (200.0, 300.0):
        f.box("hall_shelf", "glass", -W / 2.0 + 108.0, 0.0, sz, sz + 3.0, 22.0, D - 480.0)
    for i in range(10):
        by = -D / 2.0 + 320.0 + i * ((D - 640.0) / 9.0)
        f.cyl("hall_bottle", "bottle", -W / 2.0 + 108.0, by, 203.0 if i % 2 else 303.0,
              (217.0 if i % 2 else 317.0) + rng.choice((0.0, 4.0, 8.0)), 4.5)
    for i in range(3):
        tx = fx + 10.0
        ty = -300.0 + i * 300.0
        f.cyl("hall_tap", "copper", tx, ty, 147.0, 187.0, 2.5)
        f.box("hall_tap_handle", "black", tx, ty, 182.0, 194.0, 4.0, 10.0)
    for i in range(5):
        sy = -D / 2.0 + 480.0 + i * ((D - 960.0) / 4.0)
        f.cyl("hall_stool", "timber", fx + 150.0, sy, 90.0, 96.0, 17.0)
        f.cyl("hall_stool_stem", "black", fx + 150.0, sy, 32.0, 90.0, 2.6)
        f.cyl("hall_stool_foot", "steel", fx + 150.0, sy, 44.0, 47.0, 14.0)
    b.light("hall_light", cx, cy, pz + 32.0 + H - 40.0, 220.0, 1400.0, (255, 205, 150))
    bump("tap halls")


def tank_gallery(b, cx, cy, pz, rng):
    """Four copper tanks in a row on stone plinths under a dark metal canopy, north side."""
    f = Frame(b, cx, cy, pz, 0.0)
    for i, tx in enumerate((-900.0, -250.0, 400.0, 1050.0)):
        copper_tank(f, tx, 0.0, 0.0, s=1.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.cyl("tnk_post", "steel", sx * 1150.0, sy * 250.0, 0.0, 780.0, 10.0)
    f.box("tnk_roof", "darkmetal", 0.0, 0.0, 780.0, 804.0, 2500.0, 560.0)
    f.box("tnk_roof_glow", "glow_warm", 0.0, 278.0, 784.0, 796.0, 2300.0, 2.0)
    f.box("tnk_curb", "kerb", 0.0, 242.0, 0.0, 30.0, 2500.0, 24.0)
    b.light("tnk_light", cx, cy, pz + 700.0, 200.0, 1300.0, (255, 205, 150))
    bump("tank galleries")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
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
        b.box("fest_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 2.0, p[2] + 1.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def festoon_posts(b, cx, cy, pz):
    """Six black posts flanking the tables with festoon spans over them."""
    posts = []
    for (px, py) in ((-100.0, -1250.0), (-100.0, -100.0), (-100.0, 950.0),
                     (1100.0, -1250.0), (1100.0, -100.0), (1100.0, 950.0)):
        b.cyl("fest_post", "black", cx + px, cy + py, pz, pz + 460.0, 4.5)
        b.cyl("fest_cap", "copper", cx + px, cy + py, pz + 456.0, pz + 464.0, 6.0)
        posts.append((cx + px, cy + py, pz + 458.0))
    bump("festoon posts", 6)
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[3][0], posts[3][1], posts[3][2])
    festoon(b, posts[1][0], posts[1][1], posts[1][2], posts[4][0], posts[4][1], posts[4][2])
    festoon(b, posts[2][0], posts[2][1], posts[2][2], posts[5][0], posts[5][1], posts[5][2])
    festoon(b, posts[3][0], posts[3][1], posts[3][2], posts[4][0], posts[4][1], posts[4][2])
    festoon(b, posts[4][0], posts[4][1], posts[4][2], posts[5][0], posts[5][1], posts[5][2])


def cornhole(f, rng, lx, ly, yaw=0.0):
    """A tilted cornhole board with a dark hole, bean bags on it and beside it."""
    tf = f.sub(lx, ly, yaw, 0.0)
    tf.box("ch_frame", "darkmetal", 0.0, 0.0, 8.0, 16.0, 130.0, 70.0)
    tf.box("ch_board", "timber", 0.0, 0.0, 16.0, 22.0, 120.0, 60.0, pitch=-14.0)
    tf.cyl("ch_hole", "black", 28.0, 0.0, 27.0, 29.5, 9.0)
    for sx in (-1.0, 1.0):
        tf.box("ch_leg", "darkmetal", -45.0, sx * 22.0, 0.0, 8.0, 6.0, 6.0)
        tf.box("ch_leg", "darkmetal", 45.0, sx * 22.0, 0.0, 30.0, 6.0, 6.0)
    tf.box("ch_bag", rng.choice(("canvas", "canvas_red", "canvas_teal")),
           -20.0, 0.0, 17.0, 23.0, 16.0, 16.0, yaw=rng.uniform(0.0, 90.0))
    tf.box("ch_bag", rng.choice(("canvas", "canvas_red")), 80.0, 40.0, 0.0, 6.0, 16.0, 16.0,
           yaw=rng.uniform(0.0, 90.0))
    tf.box("ch_bag", rng.choice(("canvas_teal", "canvas")), 95.0, -35.0, 0.0, 6.0, 16.0, 16.0,
           yaw=rng.uniform(0.0, 90.0))
    bump("cornhole boards")


def bocce_strip(f, rng, lx, ly):
    """A bocce strip: kerb border, pale gravel, foul lines, balls and the jack."""
    tf = f.sub(lx, ly, 0.0, 0.0)
    L, W = 900.0, 260.0
    tf.box("bo_gravel", "gravel", 0.0, 0.0, 0.0, 10.0, L, W)
    tf.box("bo_n", "kerb", 0.0, W / 2.0 - 12.0, 0.0, 34.0, L + 48.0, 24.0)
    tf.box("bo_s", "kerb", 0.0, -W / 2.0 + 12.0, 0.0, 34.0, L + 48.0, 24.0)
    tf.box("bo_w", "kerb", -L / 2.0 + 12.0, 0.0, 0.0, 34.6, 24.0, W)
    tf.box("bo_e", "kerb", L / 2.0 - 12.0, 0.0, 0.0, 34.6, 24.0, W)
    for fx in (-L / 2.0 + 150.0, L / 2.0 - 150.0):
        tf.box("bo_line", "line", fx, 0.0, 10.0, 11.5, 6.0, W - 60.0)
    tf.ell("bo_jack", "white", 60.0, 20.0, 13.5, 5.0, 5.0, 5.0)
    for i, mk in enumerate(("canvas_red", "canvas_red", "canvas_teal", "canvas_teal")):
        tf.ell("bo_ball", mk, -140.0 + i * 70.0 + rng.uniform(-6.0, 6.0),
               rng.uniform(-60.0, 60.0), 15.0, 11.0, 11.0, 11.0)
    bump("bocce strips")


def planter(f, rng, lx, ly, z0):
    """A round stone planter with soil, a clipped shrub and a ring of flowers."""
    f.cyl("pl_body", "planter", lx, ly, z0, z0 + 54.0, 38.0)
    f.cyl("pl_lip", "planter", lx, ly, z0 + 54.0, z0 + 62.0, 42.0)
    f.cyl("pl_soil", "soil", lx, ly, z0 + 62.0, z0 + 64.0, 34.0)
    f.ell("pl_shrub", "shrub", lx, ly, z0 + 92.0, 34.0, 34.0, 28.0)
    for k in range(5):
        x, y = rel(lx, ly, k * 72.0, 26.0, 0.0)
        f.ell("pl_flower", "canvas_red", x, y, z0 + 67.0, 7.0, 7.0, 5.0)
    bump("planters")


def bollard(f, lx, ly, z0):
    """A slim black path bollard with a copper band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "copper", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollards")


def waste_bin(f, lx, ly, z0):
    """A dark-metal litter bin with a lid, beside the yard."""
    f.cyl("bin_body", "darkmetal", lx, ly, z0, z0 + 84.0, 26.0)
    f.cyl("bin_lid", "black", lx, ly, z0 + 84.0, z0 + 96.0, 30.0)
    f.cyl("bin_rim", "steel", lx, ly, z0 + 80.0, z0 + 86.0, 27.5)
    bump("bins")


# ------------------------------------------------------------------ one taproom
def yard(b, cx, cy, gz, hw, hd):
    """The taproom's ground: a grass apron, a pale gravel yard, and a stone kerb ring.
    Returns the yard top the taproom stands on."""
    x0, x1, y0, y1 = cx - hw, cx + hw, cy - hd, cy + hd
    gx, gd = hw + 300.0, hd + 300.0
    b.box("grass_soil", "soil", cx, cy, gz - 40.0, gz + 4.0, 2 * gx, 2 * gd)
    b.box("grass_top", "grass", cx, cy, gz + 4.0, gz + 10.0, 2 * gx, 2 * gd)
    b.box("yard_body", "soil", cx, cy, gz - 40.0, gz + 10.0, 2 * hw, 2 * hd)
    b.box("yard_gravel", "gravel", cx, cy, gz + 10.0, gz + 16.0, 2 * hw, 2 * hd)
    b.box("kerb_n", "kerb", cx, y1 - 15.0, gz - 40.0, gz + 41.0, 2 * hw, 30.0)
    b.box("kerb_s", "kerb", cx, y0 + 15.0, gz - 40.0, gz + 41.0, 2 * hw, 30.0)
    b.box("kerb_e", "kerb", x1 - 15.0, cy, gz - 40.0, gz + 41.6, 30.0, 2 * hd)
    b.box("kerb_w", "kerb", x0 + 15.0, cy, gz - 40.0, gz + 41.6, 30.0, 2 * hd)
    return gz + 16.0


def lawn_patch(b, cx, cy, pz, rng):
    """The outdoor lawn-games patch south-east of the tables: turf, white edge lines,
    a bocce strip and two cornhole boards. Frame base is the surrounding yard top."""
    f = Frame(b, cx, cy, pz, 0.0)
    f.box("lawn_soil", "soil", 0.0, 0.0, -1.0, 4.0, 1000.0, 1100.0)
    f.box("lawn_turf", "turf", 0.0, 0.0, 3.5, 10.0, 1000.0, 1100.0)
    for sx in (-1.0, 1.0):
        f.box("lawn_line", "line", sx * 470.0, 0.0, 10.0, 11.5, 6.0, 1040.0)
    for sy in (-1.0, 1.0):
        f.box("lawn_line", "line", 0.0, sy * 520.0, 10.0, 11.5, 940.0, 6.0)
    g = f.sub(0.0, 350.0, 0.0, 10.0)
    bocce_strip(g, rng, 0.0, 0.0)
    c = f.sub(0.0, -250.0, 0.0, 10.0)
    cornhole(c, rng, -200.0, 0.0, yaw=0.0)
    cornhole(c, rng, 150.0, -50.0, yaw=0.0)
    bump("lawn patches")


def build_taproom(b, cx, cy, pz, name, rng):
    """The whole taproom on its yard frame (axis-aligned, centre cx, cy, yard top pz).
    Hall west with its counter facing the yard, tank gallery north-east under a canopy,
    long tables in the middle under festoons, lawn games south-east, trees round them."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    f = Frame(b, cx, cy, pz, 0.0)
    tap_hall(b, cx - 1300.0, cy, pz, name, rng)
    tank_gallery(b, cx + 1050.0, cy + 1400.0, pz, rng)
    for i, ry in enumerate((-900.0, -100.0, 700.0)):
        long_table(f, rng, 600.0, ry, 0.0, yaw=0.0, number=i + 1)
    festoon_posts(b, cx, cy, pz)
    lawn_patch(b, cx + 1700.0, cy - 1050.0, pz, rng)
    trees = [(-100.0, -1400.0, 0.0, 1.0), (600.0, -1400.0, 0.0, 1.05),
             (100.0, 900.0, 0.0, 0.95), (1500.0, 300.0, 0.0, 1.0),
             (2080.0, -1400.0, 10.0, 0.9), (2080.0, 0.0, 0.0, 1.1)]
    for (tx, ty, tz, s) in trees:
        shade_tree(f, rng, tx, ty, tz, s)
    for (px, py) in ((-hw + 250.0, -hd + 250.0), (-hw + 250.0, hd - 250.0),
                     (2260.0, -1450.0), (2260.0, 1450.0)):
        planter(f, rng, px, py, 0.0)
    waste_bin(f, 1150.0, -350.0, 0.0)
    waste_bin(f, -200.0, -1550.0, 0.0)
    for px in (-1200.0, -400.0, 400.0, 1000.0):
        bollard(f, px, -hd + 150.0, 0.0)
    # freestanding entrance sign on the south walk, facing the street
    f.box("gate_post_a", "darkmetal", -120.0, -hd + 150.0, 0.0, 260.0, 10.0, 10.0)
    f.box("gate_post_b", "darkmetal", 120.0, -hd + 150.0, 0.0, 260.0, 10.0, 10.0)
    f.box("gate_board", "black", 0.0, -hd + 150.0, 150.0, 250.0, 260.0, 8.0)
    f.box("gate_face", "glow_warm", 0.0, -hd + 145.5, 160.0, 240.0, 1.5, 240.0)
    f.text("gate_name", name, 0.0, -hd + 143.5, 200.0, 11.0, (60, 38, 14), yaw=270.0)
    b.light("yard_light", cx + 600.0, cy - 100.0, pz + 420.0, 200.0, 1300.0, (255, 205, 150))
    bump("taprooms")


def try_block(b, clear, block, district, name, rng):
    """Try the block's centre as a taproom site. Returns the centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    if (cx - hw < x0 + 500.0 or cx + hw > x1 - 500.0
            or cy - hd < y0 + 500.0 or cy + hd > y1 - 500.0):
        return None
    for qx, qy in ((cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd),
                   (cx + hw, cy + hd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} ({district}): no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} ({district}): ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz = max(zs)
    foot = min(zs) - 40.0
    gx, gd = hw + 300.0, hd + 300.0
    # the box covers the tank-canopy top (about 8.2 m) so nothing lands in it
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1200.0,
                           what=f"taproom {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = yard(local, cx, cy, gz, hw, hd)
        build_taproom(local, cx, cy, pz, name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"taproom FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1200.0)
    b.merge(local)
    log(f"built {name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, yard {pz:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    names = Names(TAPROOM_NAMES, NAME_STEMS, "pbt2x-taproom")
    built = []                  # (district, block, cx, cy)

    for district in WANT_DISTRICTS:
        made = 0
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        for block in sorted(blocks, key=OP.seed):
            if made >= 1:
                break
            rng = random.Random(OP.seed("pbt2x-" + block))
            name = names.pop()
            at = try_block(batch, clear, block, district, name, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                made += 1
        if made < 1:
            SKIPPED.append(f"{district} (0/1 fitted)")
            log(f"{district}: no fitting block, taproom skipped")

    batch.flush()
    log(f"taprooms built: {len(built)}/3 " +
        (", ".join(f"{b} ({d})" for d, b, _, _ in built) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
