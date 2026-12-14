"""1054. par_martini_bars_strip (label prefix pmbsx_, folder City/Paradise/MartiniBars).

SWARM.md job row 1054, Ryan's request word for word:
    "Martini bars on The Strip: chrome-and-velvet bars with big windows onto the boulevard"

Governing text (SWARM.md "City build-out rules" and the utopia rule at the top of
SWARM.md): additions only, own prefix and own folder, `city_clear.Clearance` before
every piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing,
invented names, no people, no real brands, no browns on furniture, never Ryan's tower
or the office, clear of every earlier job's pieces.  Every RULES.md pass holds.  No
final pass.

What it builds and where (nothing guessed in advance; every spot is checked at run
time): up to two martini bars on The Strip (outskirts_plan "south" district, rows S4
and S5 first, so the frontage faces the boulevard; other south blocks only as a logged
fallback), each on a flat clear 36 x 30 m pad inside a Strip block, clear of the
buildings, streets, palms and every earlier job's pieces, and never in bay water.

Each bar (label prefix pmbsx_, folder City/Paradise/MartiniBars):
- a grass apron with a paved pad and a kerb ring, on a soil plinth from the lowest
  traced ground so no edge floats on a slope;
- a low martini hall: velvet end walls (plum west, emerald east) with chrome ribs and
  caps, a chrome-edged roof slab with roof plant, and BIG chrome-framed windows on the
  boulevard front and the back, with double glass doors in chrome frames, brass-free
  chrome pulls and tied-back velvet curtains inside;
- inside: a long chrome-and-velvet bar (tufted plum front with chrome buttons, marble
  top, chrome foot rail, velvet stools), a back bar with a mirror panel, three lit
  shelves of bottles and an inverted martini-glass rack, chrome cone pendants;
- velvet booths (plum and emerald) with marble tables and martini glasses, chrome-
  pedestal cocktail tables with velvet tub chairs, a velvet lounge rug;
- on the roof: a giant martini glass (chrome stem and rim, glass bowl, olive and pick);
- a boulevard terrace: paved band, cafe sets with martini glasses and parasols,
  planters, bollards, festoon strings, a host stand and a lit blade sign with the
  bar's invented name; a neon name band on the front fascia.
Repeated parts are instanced (one ISM actor per part); lights cast no shadows.  No
people, no real brands.

Materials: existing city materials where they fit, plus this job's own flat materials
made in /Game/City/Paradise/MartiniBars (velvet plum, velvet emerald, chrome, marble,
neon rose) -- never an edit to a shared material.

Run in the live editor (PC session only, after the Strip district is built):
    py "Scripts/par_martini_bars_strip.py"
Log: par_martini_bars_strip.txt next to this script.  Never saves.  Safe to re-run:
it destroys every pmbsx_ actor first.  Units are cm, z is up.
Model: SubQ Savant 1.4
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
    import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__
except Exception:  # noqa: BLE001
    RWK = None

P = "pmbsx_"
FOLDER = "City/Paradise/MartiniBars"
GAME = "/Game/City/Paradise/MartiniBars"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first.  Every path was checked against
# unreal/Content on this branch; a key with nothing loadable stops the run before
# anything is destroyed (RULES.md checklist item 8).
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "field": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "mirror": [SF + "M_SF_Glass", LX + "M_Lifex_BrushedSteel"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SF + "M_SF_DrumGlow"],
    "neon_pink": [SF + "MI/MI_SF_NeonPink", SF + "M_SF_NeonPink", SG + "M_SGN_GlowWarm"],
    "neon_cyan": [SF + "MI/MI_SF_NeonCyan", SF + "M_SF_NeonCyan", SG + "M_SGN_GlowCool"],
    "wire": [LX + "M_Lifex_Black", LX + "M_Lifex_Wire"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "olive": [LX + "M_Lifex_FruitGreen", LX + "M_Lifex_LeafA"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "candle": [LX + "M_Lifex_Candle"],
    "counter_glow": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
    "shelf_glow": [LX + "M_Lifex_ShelfGlow", LX + "M_Lifex_CounterGlow"],
}

# This job's own flat materials, made at run time in GAME (never a shared material).
OWN_MATS = {
    "velvet_plum": dict(rgb=(0.16, 0.03, 0.10), rough=0.92, metal=0.0),
    "velvet_emerald": dict(rgb=(0.02, 0.12, 0.08), rough=0.92, metal=0.0),
    "chrome": dict(rgb=(0.80, 0.81, 0.84), rough=0.14, metal=1.0),
    "marble": dict(rgb=(0.93, 0.92, 0.90), rough=0.26, metal=0.0),
    "neon_rose": dict(rgb=(1.00, 0.18, 0.45), rough=0.40, metal=0.0, emit=1.0),
}

BAR_NAMES = ["THE SILVER OLIVE", "VELVET VESPER", "THE CHROME DOVE", "PLUM & PEEL",
             "THE GIBSON ROOM", "MIRROR MARTINI", "THE COLD GLASS", "EMERALD OLIVE",
             "THE LAST SHAKE", "BRINE & BLOOM"]
BAR_STEMS = ["Silver", "Velvet", "Chrome", "Frost", "Plum", "Emerald",
             "Gilded", "Cold", "Quiet", "Night"]
BAR_TAILS = ["Olive", "Martini Room", "Vesper Club", "Cocktail Salon", "Glass", "Bar"]

SITE_HALF = 2100.0                   # apron half size used to check a candidate (x)
PAD_HW, PAD_HD = 1800.0, 1500.0      # paved pad half sizes, cm
APRON = 300.0                       # grass apron past the kerb, each side
FLAT_TOL = OP.SLOPE_BUILD
WATER_TOL = 5.0
MAX_BARS = 2
MAX_LIGHTS = 12

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials first, first choice first; a missing key stops the run before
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
    for path in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh: {path}")
    log(f"materials: {len(M)} existing assets loaded")


def _node(mat, cls):
    return mel.create_material_expression(mat, cls, -400, -200)


def _const3(mat, rgb):
    e = _node(mat, unreal.MaterialExpressionConstant3Vector)
    e.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    return e


def _const(mat, value):
    e = _node(mat, unreal.MaterialExpressionConstant)
    e.set_editor_property("r", float(value))
    return e


def make_mat(name, rgb, rough=0.65, metal=0.0, emit=0.0):
    """A flat material in this job's folder, loaded if a previous run made it."""
    path = f"{GAME}/{name}"
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log(f"material {name}: used_with_instanced_static_meshes not set ({ex})")
    mel.connect_material_property(_const3(m, rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(_const3(m, (rgb[0] * emit, rgb[1] * emit, rgb[2] * emit)), "",
                                      MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    """This job's own materials in GAME (the folder is made if it doesn't exist)."""
    try:
        eal.make_directory(GAME)
    except Exception as ex:  # noqa: BLE001
        log(f"note: could not make {GAME} ({ex}); create_asset may still place the material")
    for name, spec in OWN_MATS.items():
        M[name] = make_mat("M_Martini_" + name.title().replace("_", ""), **spec)
    log(f"own materials made in {GAME}: {', '.join(sorted(OWN_MATS))}")


class Names:
    """Invented names that never run dry and never repeat (seeded, so a re-run matches)."""

    def __init__(self, pool, stems, tails, tag):
        self.pool = list(pool)
        random.Random(OP.seed(tag + "-names")).shuffle(self.pool)
        self.stems = list(stems)
        self.tails = list(tails)
        self.rng = random.Random(OP.seed(tag + "-more"))
        self.used = set()

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        for _ in range(1000):
            n = f"The {self.rng.choice(self.stems)} {self.rng.choice(self.tails)}"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free name")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh did not load for {label}: {mesh}")
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pmbsx_ actor to clean up next run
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
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "candle", "counter", "neon", "shelf")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue.  A bar builds into its own Batch, merged only
    when the whole bar succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in M:
            raise KeyError(f"material key {mk!r} is not loaded")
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

    def cone(self, label, mk, x, y, z, r, h, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or h < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, h / 100.0))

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
    """A lit TextRender sign (its own actor).  yaw is the way the sign faces (front is local +x)."""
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
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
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
    """A local frame: lx forward, ly left, z up from oz.  Parts take z0..z1 (heights above
    the frame) unless *c (a centre height).  World pieces are turned by the frame yaw."""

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

    def cone(self, label, mk, lx, ly, zc, r, h, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + zc, r, h, self.yaw + yaw, pitch, roll, ry)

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


# ------------------------------------------------------------------ small parts
def planter(f, rng, lx, ly, z0):
    """A round stone planter with soil, a clipped shrub and a ring of flowers."""
    f.cyl("pl_plinth", "stone", lx, ly, z0 - 2.0, z0 + 8.0, 44.0)
    f.cyl("pl_body", "planter", lx, ly, z0 + 8.0, z0 + 62.0, 38.0)
    f.cyl("pl_lip", "planter", lx, ly, z0 + 62.0, z0 + 70.0, 42.0)
    f.cyl("pl_soil", "soil", lx, ly, z0 + 70.0, z0 + 72.0, 34.0)
    f.ell("pl_shrub", "shrub", lx, ly, z0 + 100.0, 34.0, 34.0, 28.0)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0, 26.0, 0.0)
        f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")), x, y,
              z0 + 75.0, 7.0, 7.0, 5.0)
    bump("planters")


def bollard(f, lx, ly, z0):
    """A slim black path bollard with a chrome band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "chrome", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollards")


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


def parasol(f, lx, ly, z0, h=240.0, mk="fabric_cream"):
    """A dining parasol: a chrome pole, four sloped fabric panels and a chrome finial."""
    f.cyl("par_pole", "chrome", lx, ly, z0, z0 + h, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 70.0, 0.0)
        # each panel a hair above the last: four coplanar panels flicker at the centre
        f.boxc("par_panel", mk, cx, cy, h - 8.0 + k * 0.12, 150.0, 200.0, 2.0, yaw=a, pitch=-12.0)
    f.cyl("par_finial", "chrome", lx, ly, z0 + h, z0 + h + 14.0, 3.0)
    bump("parasols")


def martini_glass(f, lx, ly, z0, s=1.0):
    """A martini glass: glass base, stem and V bowl, an olive on a chrome pick."""
    f.cyl("mg_base", "glass", lx, ly, z0, z0 + 2.0 * s, 18.0 * s)
    f.cyl("mg_stem", "glass", lx, ly, z0 + 2.0 * s, z0 + 44.0 * s, 1.4 * s)
    f.cone("mg_bowl", "glass", lx, ly, z0 + 58.0 * s, 26.0 * s, 28.0 * s, pitch=180.0)
    f.ell("mg_olive", "olive", lx + 6.0 * s, ly, z0 + 60.0 * s, 4.0 * s, 4.0 * s, 4.0 * s)
    f.ell("mg_pimento", "flower_red", lx + 6.0 * s, ly, z0 + 60.0 * s, 1.6 * s, 1.6 * s, 1.6 * s)
    f.rod("mg_pick", "chrome", lx + 6.0 * s, ly, z0 + 60.0 * s, 24.0 * s, 0.8 * s, pitch=35.0)
    bump("martini glasses")


def cafe_set(f, lx, ly, z0, rng, yaw=0.0):
    """A small round terrace table for three with velvet tub chairs, martini glasses and a candle."""
    tf = f.sub(lx, ly, yaw, z0)
    tf.cyl("cafe_base", "chrome", 0.0, 0.0, -2.0, 68.0, 5.0)
    tf.cyl("cafe_foot", "chrome", 0.0, 0.0, -2.0, 2.0, 30.0)
    tf.cyl("cafe_top", "marble", 0.0, 0.0, 68.0, 72.0, 48.0)
    tf.cyl("cafe_rim", "chrome", 0.0, 0.0, 66.0, 69.0, 49.0)
    for k in range(3):
        a = k * 120.0 + 30.0
        px, py = rel(0.0, 0.0, a, 92.0, 0.0)
        velvet = "velvet_plum" if k % 2 == 0 else "velvet_emerald"
        tf.boxc("cafe_seat", velvet, px, py, 45.0, 42.0, 42.0, 5.0, yaw=a)
        bx, by = rel(0.0, 0.0, a, 112.0, 0.0)
        tf.boxc("cafe_back", velvet, bx, by, 78.0, 5.0, 42.0, 46.0, yaw=a)
        for sx in (-15.0, 15.0):
            ex, ey = rel(px, py, a, 0.0, sx)
            tf.box("cafe_leg", "chrome", ex, ey, -2.0, 45.0, 4.0, 4.0)
    martini_glass(tf, 12.0, 6.0, 72.0, s=0.7)
    martini_glass(tf, -16.0, -6.0, 72.0, s=0.7)
    tf.cyl("cafe_candle", "candle", 0.0, 16.0, 72.0, 84.0, 3.0)
    tf.ell("cafe_flame", "bulb_warm", 0.0, 16.0, 87.0, 2.0, 2.0, 3.0)
    bump("cafe sets")


def velvet_booth(f, lx, ly, z0, yaw, velvet):
    """A velvet booth: a banquette U round a marble table with a martini glass and a pendant."""
    bf = f.sub(lx, ly, yaw, z0)
    W, D = 260.0, 150.0
    bf.box("booth_back", velvet, 0.0, -D / 2.0, -2.0, 110.0, W, 24.0)
    for i in (-1.0, 0.0, 1.0):
        bf.box("booth_cushion", velvet, i * (W / 3.0), -D / 2.0 + 14.0, 30.0, 96.0, W / 3.0 - 12.0, 6.0)
    bf.box("booth_back_top", "chrome", 0.0, -D / 2.0, 110.0, 118.0, W, 28.0)
    for sx in (-1.0, 1.0):
        bf.box("booth_side", velvet, sx * (W / 2.0 - 12.0), 20.0, -2.0, 100.0, 24.0, D - 24.0)
    bf.box("booth_seat", velvet, 0.0, -10.0, 40.0, 52.0, W - 48.0, D - 60.0)
    bf.box("booth_table", "marble", 0.0, 45.0, 70.0, 75.0, 150.0, 70.0)
    bf.box("booth_ped", "chrome", 0.0, 45.0, -2.0, 70.0, 10.0, 10.0)
    martini_glass(bf, -30.0, 45.0, 75.0, s=0.7)
    bf.cyl("booth_candle", "candle", 30.0, 40.0, 75.0, 88.0, 3.0)
    bf.ell("booth_flame", "bulb_warm", 30.0, 40.0, 91.0, 2.0, 2.0, 3.0)
    bf.cyl("booth_cord", "black", 0.0, 30.0, 296.0, 454.0, 1.2)
    bf.cyl("booth_shade", "chrome", 0.0, 30.0, 272.0, 300.0, 22.0)
    bf.ell("booth_bulb", "bulb_warm", 0.0, 30.0, 268.0, 4.0, 4.0, 6.0)
    bump("booths")


def tub_chair(f, lx, ly, z0, yaw, velvet):
    """One velvet tub chair on chrome legs, facing the sub-frame's +ly."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("tc_seat", velvet, 0.0, 0.0, 42.0, 48.0, 46.0, 46.0)
    cf.box("tc_back", velvet, 0.0, -21.0, 48.0, 84.0, 48.0, 6.0)
    for sx in (-1.0, 1.0):
        cf.box("tc_arm", velvet, sx * 22.0, 0.0, 48.0, 66.0, 5.0, 44.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cf.cyl("tc_leg", "chrome", sx * 18.0, sy * 18.0, -2.0, 42.0, 1.8)
    bump("tub chairs")


def martini_table(f, lx, ly, z0, rng):
    """A cocktail table: chrome pedestal, marble top, two facing tub chairs, glasses, candle."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.cyl("mt_foot", "chrome", 0.0, 0.0, -2.0, 2.0, 26.0)
    tf.cyl("mt_stem", "chrome", 0.0, 0.0, 2.0, 66.0, 3.0)
    tf.cyl("mt_top", "marble", 0.0, 0.0, 66.0, 71.0, 46.0)
    tf.cyl("mt_rim", "chrome", 0.0, 0.0, 63.5, 67.0, 47.5)
    tub_chair(tf, 0.0, -92.0, 0.0, yaw=0.0, velvet="velvet_plum")
    tub_chair(tf, 0.0, 92.0, 0.0, yaw=180.0, velvet="velvet_emerald")
    martini_glass(tf, 10.0, 4.0, 71.0, s=0.8)
    tf.cyl("mt_candle", "candle", -14.0, -8.0, 71.0, 84.0, 3.0)
    tf.ell("mt_flame", "bulb_warm", -14.0, -8.0, 87.0, 2.0, 2.0, 3.0)
    bump("cocktail tables")


def host_stand(f, lx, ly, z0, yaw=0.0):
    """A small host stand at the terrace entry: a lectern, a lamp and a rope line."""
    hf = f.sub(lx, ly, yaw, z0)
    hf.box("host_body", "black", 0.0, 0.0, -2.0, 112.0, 60.0, 50.0)
    hf.box("host_top", "marble", 0.0, 0.0, 112.0, 117.0, 66.0, 56.0)
    hf.cyl("host_lamp", "chrome", 0.0, 0.0, 117.0, 150.0, 1.8)
    hf.ell("host_glow", "bulb_warm", 0.0, 0.0, 153.0, 4.0, 4.0, 5.0)
    for sx in (-120.0, 120.0):
        hf.cyl("host_post", "chrome", sx, 90.0, -2.0, 96.0, 3.0)
        hf.ell("host_knob", "chrome", sx, 90.0, 98.0, 4.5, 4.5, 4.5)
    hf.rod("host_rope", "velvet_plum", 0.0, 90.0, 88.0, 240.0, 2.5, pitch=87.0)
    bump("host stands")


def blade_sign(f, bar_name):
    """A lit blade sign at the terrace corner: a chrome post, a black board running back
    toward the hall, neon edge strips and the bar name on both faces."""
    f.box("blade_post", "chrome", 1330.0, -1380.0, -2.0, 400.0, 14.0, 14.0)
    f.box("blade_cap", "chrome", 1330.0, -1380.0, 400.0, 410.0, 20.0, 20.0)
    f.box("blade_board", "black", 1330.0, -1260.0, 248.0, 352.0, 12.0, 240.0)
    f.box("blade_neon_top", "neon_rose", 1330.0, -1260.0, 352.0, 360.0, 14.0, 240.0)
    f.box("blade_neon_bot", "neon_rose", 1330.0, -1260.0, 240.0, 248.0, 14.0, 240.0)
    f.text("blade_name", bar_name, 1339.0, -1260.0, 300.0, 13.0, (255, 225, 230), yaw=0.0)
    f.text("blade_name_b", bar_name, 1321.0, -1260.0, 300.0, 13.0, (255, 225, 230), yaw=180.0)
    bump("blade signs")


# ------------------------------------------------------------------ the hall
def glass_front(f, sy, W, D, H, doors):
    """One long window wall (sy -1 front, +1 back): chrome sill and head, big glass panes,
    slim chrome mullions, and on the front the double doors and their velvet curtains."""
    gy = sy * (D / 2.0 - 4.0)
    f.box("win_sill", "chrome", 0.0, gy, 4.0, 22.0, W - 120.0, 8.0)
    f.box("win_head", "chrome", 0.0, gy, H - 44.0, H - 26.0, W - 120.0, 8.0)
    if doors:
        segs = [(-1080.0, -545.0), (-355.0, 355.0), (545.0, 1080.0)]
    else:
        segs = [(-1080.0, 1080.0)]
    for (gx0, gx1) in segs:
        gcx, gw = (gx0 + gx1) / 2.0, gx1 - gx0
        f.box("win_glass", "glass", gcx, gy, 40.0, H - 44.0, gw, 3.0)
        f.box("win_kick", "velvet_plum", gcx, gy - sy * 3.0, 22.0, 40.0, gw, 3.0)
    n_mull = 10
    for i in range(n_mull + 1):
        mx = -1080.0 + i * (2160.0 / n_mull)
        if doors and any(abs(mx - dx) < 130.0 for dx in (-450.0, 450.0)):
            continue
        f.box("win_mull", "chrome", mx, gy, 22.0, H - 44.0, 9.0, 8.0)
    if not doors:
        return
    for dx in (-450.0, 450.0):
        for s in (-1.0, 1.0):
            f.box("hall_door", "glass", dx + s * 47.5, gy, 4.0, 300.0, 85.0, 3.0)
            f.box("hall_door_rail", "chrome", dx + s * 47.5, gy - sy * 1.5, 96.0, 112.0, 85.0, 4.0)
            f.cyl("hall_door_pull", "chrome", dx + s * 14.0, gy - sy * 6.0, 120.0, 220.0, 1.8)
        f.box("hall_door_frame", "chrome", dx, gy, 4.0, 306.0, 8.0, 8.0)
        f.box("hall_door_head", "chrome", dx, gy, 300.0, 308.0, 190.0, 8.0)
        # tied-back velvet curtains inside, either side of each door pair
        for s in (-1.0, 1.0):
            for k in range(4):
                f.cyl("curt_fold", "velvet_plum", dx + s * (150.0 + k * 9.0), gy - sy * 26.0,
                      4.5, H - 30.0, 6.0)
            f.box("curt_tie", "chrome", dx + s * 163.0, gy - sy * 29.0, 130.0, 136.0, 42.0, 9.0)
    f.rod("curt_rod", "chrome", 0.0, gy - sy * 26.0, H - 34.0, 2200.0, 2.2, pitch=90.0)
    bump("velvet curtains")


def back_bar(f, rng):
    """The back bar on the north wall: mirror panel in a chrome frame, three lit bottle
    shelves, and an inverted martini-glass rack under a chrome shelf."""
    f.box("bb_mirror", "mirror", 0.0, 700.0, 4.0, 330.0, 1500.0, 2.0)
    f.box("bb_frame_bottom", "chrome", 0.0, 696.0, 4.0, 16.0, 1540.0, 7.0)
    f.box("bb_frame_top", "chrome", 0.0, 696.0, 330.0, 342.0, 1540.0, 7.0)
    for sx in (-1.0, 1.0):
        f.box("bb_frame_side", "chrome", sx * 768.0, 696.0, 16.0, 330.0, 7.0, 7.0)
    for sz in (150.0, 220.0, 290.0):
        f.box("bb_shelf", "chrome", 0.0, 690.0, sz, sz + 3.0, 1400.0, 16.0)
        f.box("bb_shelf_light", "shelf_glow", 0.0, 682.0, sz - 2.0, sz, 1380.0, 2.0)
        for i in range(14):
            bx = -650.0 + i * 100.0
            h = 22.0 + rng.choice((0.0, 4.0, 8.0))
            mk = rng.choice(("bottle", "bottle", "glass"))
            f.cyl("bb_bottle", mk, bx, 690.0, sz + 3.0, sz + 3.0 + h, 4.0)
            f.cyl("bb_neck", mk, bx, 690.0, sz + 3.0 + h, sz + 6.0 + h, 1.5)
    f.box("bb_rack", "chrome", 0.0, 640.0, 360.0, 363.0, 1300.0, 40.0)
    for i in range(12):
        gx = -600.0 + i * 109.0
        f.cyl("bb_glass_stem", "glass", gx, 640.0, 330.0, 360.0, 1.2)
        f.cone("bb_glass_bowl", "glass", gx, 640.0, 315.0, 26.0, 30.0)
    bump("back bars")


def chrome_counter(f, rng):
    """The long bar: a tufted plum-velvet front with chrome buttons and bands, a marble
    top, a chrome foot rail, and velvet stools with chrome stems."""
    W = 1600.0
    f.box("bar_body", "velvet_plum", 0.0, 380.0, 4.0, 104.0, W, 92.0)
    f.box("bar_kick", "chrome", 0.0, 330.0, 4.0, 14.0, W, 6.0)
    f.box("bar_top_edge", "chrome", 0.0, 320.0, 100.0, 104.0, W + 40.0, 8.0)
    f.box("bar_top", "marble", 0.0, 375.0, 104.0, 112.0, W + 40.0, 110.0)
    f.box("bar_rail", "chrome", 0.0, 300.0, 20.0, 25.0, W - 100.0, 5.0)
    for bx in range(-700, 701, 140):
        f.box("bar_rail_br", "chrome", float(bx), 312.0, 21.0, 25.0, 6.0, 26.0)
    for ix in range(-6, 7):
        for iz in (34.0, 64.0, 94.0):
            f.ell("bar_button", "chrome", ix * 115.0, 332.0, iz, 2.5, 2.5, 2.5)
    for sx in (-1.0, 1.0):
        f.box("bar_end_band", "chrome", sx * (W / 2.0 - 2.0), 380.0, 4.0, 104.0, 8.0, 92.0)
    # stools
    fx = -640.0
    while fx <= 641.0:
        velvet = "velvet_plum" if int((fx + 640.0) / 160.0) % 2 == 0 else "velvet_emerald"
        f.cyl("bar_stool_seat", velvet, fx, 240.0, 58.0, 64.0, 17.0)
        f.cyl("bar_stool_rim", "chrome", fx, 240.0, 55.0, 58.0, 17.5)
        f.cyl("bar_stool_stem", "chrome", fx, 240.0, -2.0, 55.0, 2.6)
        f.cyl("bar_stool_foot", "chrome", fx, 240.0, 10.0, 14.0, 14.0)
        fx += 160.0
    bump("bar stools", 9)
    # pendants over the bar
    for px in (-500.0, 0.0, 500.0):
        f.cyl("bar_cord", "black", px, 380.0, 380.0, 454.0, 1.2)
        f.cone("bar_shade", "chrome", px, 380.0, 350.0, 26.0, 60.0)
        f.ell("bar_bulb", "bulb_warm", px, 380.0, 320.0, 4.0, 4.0, 6.0)
    bump("bar pendants", 3)


def roof_martini(f):
    """The giant martini glass on the roof: chrome base, stem and rim, a glass V bowl,
    an olive with a pimento and a chrome pick."""
    z0 = 516.0                      # hall roof top
    cx = 800.0
    f.cyl("rm_base", "chrome", cx, 0.0, z0, z0 + 10.0, 55.0)
    f.cyl("rm_stem", "chrome", cx, 0.0, z0 + 10.0, z0 + 160.0, 4.0)
    f.cone("rm_bowl", "glass", cx, 0.0, z0 + 270.0, 190.0, 220.0, pitch=180.0)
    for i in range(24):
        a = i * 15.0
        px, py = rel(cx, 0.0, a, 190.0, 0.0)
        f.box("rm_rim", "chrome", px, py, z0 + 378.0, z0 + 381.0, 4.0, 51.0, yaw=a)
    f.ell("rm_olive", "olive", cx + 10.0, 0.0, z0 + 210.0, 16.0, 16.0, 16.0)
    f.ell("rm_pimento", "flower_red", cx + 10.0, 0.0, z0 + 210.0, 6.0, 6.0, 6.0)
    f.rod("rm_pick", "chrome", cx + 10.0, 0.0, z0 + 210.0, 220.0, 2.0, pitch=50.0)
    bump("roof martini glasses")


def hall(b, hf, bar_name, rng):
    """The martini hall in its own frame hf (oz at the pad top)."""
    f = hf
    W, D, H = 2400.0, 1500.0, 480.0
    f.box("hall_floor", "stone", 0.0, 0.0, -6.0, 0.5, W + 120.0, D + 120.0)
    f.box("hall_floor_in", "concrete", 0.0, 0.0, 0.5, 4.5, W, D)
    f.box("hall_rug", "velvet_plum", 0.0, -260.0, 4.5, 6.0, 1200.0, 560.0)
    f.box("hall_rug_trim", "chrome", 0.0, 30.0, 4.5, 6.5, 1220.0, 14.0)
    # roof slab, black edge, chrome cap line, roof plant
    f.box("hall_roof", "concrete", 0.0, 0.0, H, H + 36.0, W + 160.0, D + 160.0)
    f.box("hall_roof_edge", "black", 0.0, 0.0, H - 26.0, H, W + 164.0, D + 164.0)
    f.box("hall_roof_cap", "chrome", 0.0, 0.0, H - 30.0, H - 26.0, W + 168.0, D + 168.0)
    f.box("roof_plant", "dark_metal", -800.0, 300.0, H + 36.0, H + 116.0, 320.0, 210.0)
    f.box("roof_plant_lid", "steel", -800.0, 300.0, H + 116.0, H + 122.0, 336.0, 226.0)
    f.cyl("roof_vent", "steel", -400.0, -350.0, H + 36.0, H + 96.0, 26.0)
    f.cyl("roof_vent_cap", "dark_metal", -400.0, -350.0, H + 96.0, H + 104.0, 34.0)
    # velvet end walls with chrome ribs and caps
    for sx in (-1.0, 1.0):
        vel = "velvet_plum" if sx < 0 else "velvet_emerald"
        f.box("hall_end", vel, sx * (W / 2.0 - 30.0), 0.0, 4.0, H - 26.0, 60.0, D)
        f.box("hall_end_cap", "chrome", sx * (W / 2.0 - 30.0), 0.0, H - 40.0, H - 26.0, 64.0, D + 4.0)
        for i in range(-2, 3):
            f.box("hall_end_rib", "chrome", sx * (W / 2.0 + 2.0), i * 260.0, 4.0, H - 40.0, 4.0, 6.0)
    # the big windows front (boulevard) and back
    glass_front(f, -1.0, W, D, H, doors=True)
    glass_front(f, 1.0, W, D, H, doors=False)
    # neon name band on the boulevard fascia
    f.box("hall_fascia", "black", 0.0, -(D / 2.0 + 79.0), H - 78.0, H - 26.0, W - 200.0, 6.0)
    f.box("hall_neon_top", "chrome", 0.0, -(D / 2.0 + 83.0), H - 34.0, H - 30.0, W - 280.0, 3.0)
    f.box("hall_neon", "neon_rose", 0.0, -(D / 2.0 + 83.0), H - 70.0, H - 34.0, W - 280.0, 2.0)
    f.text("hall_name", bar_name, 0.0, -(D / 2.0 + 92.0), H - 52.0, 30.0, (255, 150, 200), yaw=-90.0)
    # inside
    back_bar(f, rng)
    chrome_counter(f, rng)
    velvet_booth(f, -1010.0, -140.0, 4.0, yaw=-90.0, velvet="velvet_plum")
    velvet_booth(f, 1010.0, -140.0, 4.0, yaw=90.0, velvet="velvet_emerald")
    martini_table(f, -620.0, -430.0, 4.0, rng)
    martini_table(f, 620.0, -430.0, 4.0, rng)
    roof_martini(f)
    f.light("hall_light_bar", 0.0, 300.0, 400.0, 260.0, 1000.0, (255, 205, 150))
    f.light("hall_light_lounge", 0.0, -420.0, 380.0, 220.0, 1000.0, (255, 190, 200))
    bump("halls")


# ------------------------------------------------------------------ terrace and one bar
def terrace(b, cx, cy, pz, yaw, rng):
    """The boulevard terrace in front of the hall: pavement, cafe sets, parasols, planters,
    festoon posts, a host stand and the blade sign."""
    f = Frame(b, cx, cy, pz, yaw)
    f.box("ter_stone", "stone", 0.0, -1050.0, -2.0, 4.0, 2600.0, 700.0)
    f.box("ter_band", "field", 0.0, -1325.0, 4.0, 7.0, 2600.0, 100.0)
    cafe_set(f, -800.0, -1050.0, 4.0, rng, yaw=8.0)
    cafe_set(f, 0.0, -1100.0, 4.0, rng, yaw=-6.0)
    cafe_set(f, 800.0, -1050.0, 4.0, rng, yaw=5.0)
    parasol(f, 1180.0, -850.0, 4.0, mk="fabric_navy")
    for px in (-1180.0, 1180.0):
        planter(f, rng, px, -1325.0, 7.0)
    host_stand(f, -760.0, -640.0, 0.0, yaw=-90.0)
    posts = []
    for px, py in ((-1270.0, -1370.0), (1270.0, -1370.0), (-1270.0, -730.0), (1270.0, -730.0)):
        f.cyl("ter_post", "black", px, py, 4.0, 465.0, 3.5)
        f.cyl("ter_cap", "chrome", px, py, 461.0, 467.0, 5.0)
        wx, wy = f.world(px, py)
        posts.append((wx, wy, pz + 465.0))
    bump("terrace posts", 4)
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[1][0], posts[1][1], posts[1][2])
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[2][0], posts[2][1], posts[2][2])
    festoon(b, posts[1][0], posts[1][1], posts[1][2], posts[3][0], posts[3][1], posts[3][2])
    f.light("ter_light", 0.0, -1050.0, 320.0, 200.0, 1100.0, (255, 205, 150))
    bump("terraces")


def build_bar(b, cx, cy, pz, yaw, bar_name, rng):
    """The whole martini bar on its pad (centre cx, cy, pad top pz, frame yaw: the front
    faces the boulevard)."""
    f = Frame(b, cx, cy, pz, yaw)
    hx, hy = f.world(0.0, 250.0)
    hall(b, Frame(b, hx, hy, pz, yaw), bar_name, rng)
    terrace(b, cx, cy, pz, yaw, rng)
    blade_sign(f, bar_name)
    for px, py in ((-1650.0, 1350.0), (1650.0, 1350.0), (-1650.0, -1350.0), (1650.0, -1350.0)):
        planter(f, rng, px, py, 0.0)
    for px in (-900.0, -300.0, 300.0, 900.0):
        bollard(f, px, -1450.0, 0.0)
    b.light("bar_light", hx, hy, pz + 520.0, 220.0, 1300.0, (255, 200, 210))


def pad(b, cx, cy, gz, foot):
    """The bar's ground: a grass apron with a paved pad and a kerb ring, on a soil
    plinth from the lowest traced ground, so no edge floats on a slope.  Returns pz."""
    hw, hd = PAD_HW, PAD_HD
    x0, x1, y0, y1 = cx - hw, cx + hw, cy - hd, cy + hd
    gx, gd = hw + APRON, hd + APRON
    b.box("grass_soil", "soil", cx, cy, foot, gz + 6.0, 2 * gx, 2 * gd)
    b.box("grass_top", "grass", cx, cy, gz + 6.0, gz + 12.0, 2 * gx, 2 * gd)
    b.box("pad_body", "soil", cx, cy, foot, gz + 10.0, 2 * hw, 2 * hd)
    b.box("pad_top", "pave", cx, cy, gz + 10.0, gz + 16.0, 2 * hw, 2 * hd)
    b.box("kerb_n", "kerb", cx, y1 - 15.0, foot, gz + 41.0, 2 * hw, 30.0)
    b.box("kerb_s", "kerb", cx, y0 + 15.0, foot, gz + 41.0, 2 * hw, 30.0)
    b.box("kerb_e", "kerb", x1 - 15.0, cy, foot, gz + 41.0, 30.0, 2 * hd)
    b.box("kerb_w", "kerb", x0 + 15.0, cy, foot, gz + 41.0, 30.0, 2 * hd)
    return gz + 16.0


CANDIDATE_OFFSETS = ((0.0, 0.0), (-600.0, 0.0), (600.0, 0.0), (0.0, -600.0), (0.0, 600.0),
                     (-600.0, -600.0), (600.0, -600.0), (-600.0, 600.0), (600.0, 600.0))


def front_yaw(block):
    """The bar front faces the boulevard: S4 blocks face south, S5 (and the S6 fallback) north."""
    row = block.split("-")[1]
    return 0.0 if row == "S4" else 180.0


def try_block(b, clear, block, bar_name, rng):
    """Try candidate sites inside the block.  Returns the bar centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    bx, by = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = PAD_HW, PAD_HD
    gx, gd = hw + APRON, hd + APRON
    for dx, dy in CANDIDATE_OFFSETS:
        cx, cy = bx + dx, by + dy
        if (cx - gx < x0 + OP.EDGE_KEEP or cx + gx > x1 - OP.EDGE_KEEP
                or cy - gd < y0 + OP.EDGE_KEEP or cy + gd > y1 - OP.EDGE_KEEP):
            continue
        if keepout(cx, cy):
            continue
        pts = [(cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd), (cx + gx, cy + gd),
               (cx - gx, cy), (cx + gx, cy), (cx, cy - gd), (cx, cy + gd), (cx, cy)]
        zs = []
        ok = True
        for (qx, qy) in pts:
            z = land(clear, qx, qy)
            if z is None:
                ok = False
                break
            zs.append(z)
        if not ok:
            continue
        if max(zs) - min(zs) > FLAT_TOL:
            continue
        gz = max(zs)
        foot = min(zs) - 40.0
        if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1100.0,
                              what=f"martini bar {block} (the Strip)"):
            continue
        local = Batch()
        snap = dict(COUNT)
        yaw = front_yaw(block)
        try:
            pz = pad(local, cx, cy, gz, foot)
            build_bar(local, cx, cy, pz, yaw, bar_name, rng)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"martini bar FAILED on {block} (the Strip), nothing from it kept: {e}\n"
                f"{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1100.0)
        b.merge(local)
        log(f"built {bar_name} on {block} (the Strip) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f}, "
            f"front yaw {front_yaw(block):.0f})")
        return (cx, cy)
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    build_materials()           # this job's own materials, in its own folder
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    bar_names = Names(BAR_NAMES, BAR_STEMS, BAR_TAILS, "pmbsx-bar")
    built = []                  # (block, cx, cy)

    try:
        blocks = OP.district_blocks("south")
    except Exception as e:  # noqa: BLE001
        log(f"skip the Strip: {e}")
        SKIPPED.append("strip (no blocks)")
        blocks = []
    strip_rows = ("S4", "S5")
    first = [bl for bl in blocks if bl.split("-")[1] in strip_rows]
    rest = [bl for bl in blocks if bl.split("-")[1] not in strip_rows]
    for block in sorted(first, key=OP.seed) + sorted(rest, key=OP.seed):
        if len(built) >= MAX_BARS:
            break
        rng = random.Random(OP.seed("pmbsx-" + block))
        name = bar_names.pop()
        at = try_block(batch, clear, block, name, rng)
        if at is not None:
            built.append((block, at[0], at[1]))

    batch.flush()
    log(f"martini bars built: {len(built)}/{MAX_BARS} " +
        (", ".join(f"{b}" for b, _, _ in built) or "none"))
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
