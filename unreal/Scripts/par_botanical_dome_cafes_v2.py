"""par_botanical_dome_cafes_v2: botanical dome cafes (requeued) (job 1065 of the swarm).

Ryan's request, word for word (SWARM.md row 1065):
"| 1065 | `par_botanical_dome_cafes_v2` | Botanical dome cafes (requeued): glass domes full of
palms and ferns with cafe tables and a coffee bar inside | `pbdc2x_` |
`City/Paradise/BotanicalDomes2` | | open |"

What it builds (label prefix pbdc2x_, folder City/Paradise/BotanicalDomes2, up to TWO sites,
each site carrying TWO glass dome cafes side by side):
- A raised stone terrace (foundations sunk past the lowest traced ground, concrete slab,
  pale paver field with stone coping, entrance steps and a path slab on the west side,
  corner shrub planters, a planted spine and festoon wire between the domes, bollard path
  lights and a stone pylon sign with the site's invented name, e.g. PALM HOUSE CAFE).
- Two glass domes (10.5 m radius, squashed hemispheres) on stone plinths: faceted glass
  panels bay by bay with closed joints, dark-steel meridian ribs and ring beams framing
  every bay, a capped oculus with a brass collar and finial, and a framed glass entrance
  door in the bay facing the terrace path (that bay's bottom panel is skipped; the ribs
  either side of it stay as the door frame).
- Inside each dome: a pale paver floor, planted beds full of ferns (arched fronds with
  leaf masses) round the front and sides, two leaning palms in stone planters with
  radiating fronds, three round cafe tables (each with two chairs facing it, cups and a
  small flower vase on top), and a COFFEE BAR built in along the back: dark counter with
  a brass rail and three stools, an espresso machine with cups on top, a grinder, a glass
  pastry case with cakes, coffee jars, a back shelf with lit jars and a lit COFFEE BAR
  sign. One warm shadowless point light per dome, one at the terrace entrance.
- Sites are found at run time: outskirts/garden-district blocks first (gardens, wellness,
  campus, lakeside, oldtown, techpark, sports, then uptown/northwest/neighborhoods/arts),
  then bayfront-park lawn spots. Every candidate must have dry, flat traced ground over
  the whole 55 m square, sit outside the River Walk keep-out, and pass
  city_clear.Clearance.is_clear; anything failing is skipped and logged. Built sites keep
  12 km apart. Re-running destroys only pbdc2x_ actors first, so it gives the same result.

Own materials only: every material is created (or refreshed) under
/Game/City/Paradise/BotanicalDomes2 by this script; no shared material is edited and no
other asset is created. Engine shapes only (Cube/Cylinder/Sphere). No people, no real
brands, invented names only, no browns on furniture.

Rules kept: additions only; spawn/change only pbdc2x_ actors; nothing in /Game/Tower,
/Game/Lobby or the office folders; no save/delete/shell calls in the script (destroying
my own prefix at the start of the run is the RULES.md rebuild step, as in every job).

Run in the live editor (PC session only):
    py "Scripts/par_botanical_dome_cafes_v2.py"
Log: par_botanical_dome_cafes_v2.txt next to this script.
Model: Muse Ember 1.1 Free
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

P = "pbdc2x_"
FOLDER = "City/Paradise/BotanicalDomes2"
ASSETS = "/Game/City/Paradise/BotanicalDomes2"

# Dome geometry (cm). Two domes per terrace, centres along world y.
R_DOME = 1050.0
H_DOME = 950.0
N_MER = 16
N_TIER = 4
DOME_CENTRES_Y = (1250.0, -1250.0)
TERR_X = 1450.0            # terrace half-depth (x)
TERR_Y = 2600.0            # terrace half-length (y)
HS = 2750.0                # checked half-side of a site square
FLAT_TOL = 250.0
MAX_SITES = 2
MIN_SEP = 12000.0
MAX_LIGHTS = 10
BAY_LAWN = (-3000.0, 5440.0, -12400.0, -3900.0)

SITE_NAMES = [
    ("PALM HOUSE CAFE", "PALM DOME", "FERN DOME"),
    ("BOTANICA CAFE", "ORCHID DOME", "JUNGLE DOME"),
    ("THE VERDANT CAFE", "CANOPY DOME", "GLASSHOUSE CAFE"),
]

DISTRICT_ORDER = [
    ("gardens", "gardens"), ("wellness", "wellness"), ("campus", "campus"),
    ("lakeside", "lakeside"), ("oldtown", "oldtown"), ("techpark", "techpark"),
    ("sports", "sports"), ("uptown", "north"), ("northwest", "northwest"),
    ("neighborhoods", "southwest"), ("arts", "west"),
]

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_lit_cap = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
MP = unreal.MaterialProperty

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ own materials
def _new_material(name):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    return m


def _const(m, prop, val, y):
    k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, y)
    k.set_editor_property("r", float(val))
    mel.connect_material_property(k, "", prop)


def make_mat(name, rgb, rough=0.6, metal=0.0, emit=None, two_sided=False):
    m = _new_material(name)
    if two_sided:
        m.set_editor_property("two_sided", True)
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    _const(m, MP.MP_ROUGHNESS, rough, 150)
    _const(m, MP.MP_METALLIC, metal, 250)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def make_glass(name, rgb, opacity):
    """Own translucent dome glass: two-sided, a little more solid at grazing angles."""
    m = _new_material(name)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    try:
        m.set_editor_property("translucency_lighting_mode",
                              unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: translucency lighting mode not set ({e})")
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    a = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    a.set_editor_property("r", float(opacity))
    b = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    b.set_editor_property("r", float(min(0.85, opacity * 3.0)))
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    mel.connect_material_expressions(a, "", lerp, "A")
    mel.connect_material_expressions(b, "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", MP.MP_OPACITY)
    _const(m, MP.MP_ROUGHNESS, 0.06, 200)
    mel.recompile_material(m)
    return m


MAT_SPECS = {
    "stone_pale": ("M_Pbdc2_StonePale", (0.62, 0.60, 0.55), 0.70, 0.0, None),
    "stone_mid": ("M_Pbdc2_StoneMid", (0.42, 0.42, 0.40), 0.75, 0.0, None),
    "dark_stone": ("M_Pbdc2_DarkStone", (0.08, 0.08, 0.085), 0.40, 0.10, None),
    "pave": ("M_Pbdc2_Pave", (0.72, 0.70, 0.64), 0.80, 0.0, None),
    "concrete": ("M_Pbdc2_Concrete", (0.55, 0.55, 0.53), 0.85, 0.0, None),
    "soil": ("M_Pbdc2_Soil", (0.05, 0.045, 0.035), 0.95, 0.0, None),
    "leaf_deep": ("M_Pbdc2_LeafDeep", (0.03, 0.16, 0.05), 0.80, 0.0, None),
    "leaf_lime": ("M_Pbdc2_LeafLime", (0.13, 0.32, 0.08), 0.80, 0.0, None),
    "fern": ("M_Pbdc2_Fern", (0.06, 0.24, 0.09), 0.85, 0.0, None),
    "shrub": ("M_Pbdc2_Shrub", (0.05, 0.20, 0.06), 0.90, 0.0, None),
    "trunk": ("M_Pbdc2_Bark", (0.16, 0.11, 0.07), 0.90, 0.0, None),
    "black_metal": ("M_Pbdc2_BlackMetal", (0.03, 0.03, 0.035), 0.42, 0.85, None),
    "steel": ("M_Pbdc2_Steel", (0.56, 0.57, 0.58), 0.30, 1.0, None),
    "brass": ("M_Pbdc2_Brass", (0.52, 0.40, 0.18), 0.35, 1.0, None),
    "cream": ("M_Pbdc2_Cream", (0.80, 0.76, 0.66), 0.90, 0.0, None),
    "white": ("M_Pbdc2_CeramicWhite", (0.85, 0.85, 0.83), 0.50, 0.0, None),
    "coffee": ("M_Pbdc2_CoffeeStone", (0.05, 0.035, 0.03), 0.35, 0.0, None),
    "amber": ("M_Pbdc2_Amber", (0.45, 0.22, 0.05), 0.25, 0.0, 0.3),
    "cake_pink": ("M_Pbdc2_CakePink", (0.85, 0.45, 0.50), 0.60, 0.0, None),
    "cake_cream": ("M_Pbdc2_CakeCream", (0.90, 0.82, 0.62), 0.60, 0.0, None),
    "bloom": ("M_Pbdc2_Bloom", (0.85, 0.55, 0.65), 0.70, 0.0, None),
    "glow": ("M_Pbdc2_GlowWarm", (1.00, 0.62, 0.28), 0.40, 0.0, 3.0),
    "bulb": ("M_Pbdc2_BulbWarm", (1.00, 0.75, 0.45), 0.40, 0.0, 2.0),
}


def build_materials():
    for key, (name, rgb, rough, metal, emit) in MAT_SPECS.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    M["glass"] = make_glass("M_Pbdc2_DomeGlass", (0.55, 0.75, 0.78), 0.16)
    log(f"materials: {len(M)} own materials ready under {ASSETS} (none shared touched)")


# ------------------------------------------------------------------ transforms / instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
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
    if mat is not None:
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


NO_SHADOW = ("glow", "bulb", "glass")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MAT_SPECS and mk != "glass":
            raise KeyError(f"material key {mk!r} is not one of ours")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def bar(self, label, mk, p0, p1, w, h):
        """A straight bar of section w (local y) x h (local z) from world point p0 to p1."""
        cx, cy, cz, yaw, pitch, ln = aim(p0, p1)
        if ln < 0.5 or min(w, h) < 0.4:
            return
        self._put(label, CUBE, mk, xform(cx, cy, cz, yaw, pitch, 0.0, ln / 100.0, w / 100.0, h / 100.0))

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
        if not _lit_cap[0]:
            _lit_cap[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest are emissive only")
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


def aim(p0, p1):
    """Centre, yaw, pitch and length for a bar whose local +x runs from world point p0 to p1.
    Positive pitch raises the +x end (UE forward vector tilts up with positive pitch)."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    hl = math.hypot(dx, dy)
    if hl > 1e-6:
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, hl))
    else:
        yaw = 0.0
        pitch = 90.0 if dz >= 0.0 else -90.0
    return ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
            yaw, pitch, math.sqrt(hl * hl + dz * dz))


class Frame:
    """A local frame: lx forward, ly left, z absolute. Parts take absolute z0..z1."""

    def __init__(self, b, ox, oy, yaw=0.0):
        self.b, self.ox, self.oy, self.yaw = b, ox, oy, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def pt(self, lx, ly, z):
        x, y = self.world(lx, ly)
        return (x, y, z)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, zc, rx, ry, rz, self.yaw + yaw)

    def bar(self, label, mk, p0, p1, w, h):
        """A bar between local points p0, p1, each (lx, ly, z absolute)."""
        self.b.bar(label, mk, self.pt(*p0), self.pt(*p1), w, h)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= 5.0:
        return None
    return z


# ------------------------------------------------------------------ planting
def fern(f, tag, lx, ly, z0, scale, rng):
    """A fern cluster: arched two-segment fronds with leaf masses at the tips."""
    for k in range(7):
        a = math.radians(k * 51.4 + rng.uniform(-12.0, 12.0))
        ca, sa = math.cos(a), math.sin(a)
        mid = (lx + ca * scale * 0.42, ly + sa * scale * 0.42, z0 + scale * 0.52)
        end = (lx + ca * scale * 0.82, ly + sa * scale * 0.82, z0 + scale * 0.30)
        f.bar(f"{tag}_frond", "fern", (lx, ly, z0 + scale * 0.12), mid, 5.0, 2.5)
        f.bar(f"{tag}_frond", "fern", mid, end, 4.0, 2.0)
        f.ell(f"{tag}_leaf", rng.choice(("leaf_deep", "leaf_lime")), end[0], end[1], end[2] + 4.0,
              scale * 0.24, scale * 0.15, scale * 0.07, yaw=math.degrees(a))
    f.ell(f"{tag}_heart", "leaf_deep", lx, ly, z0 + scale * 0.22, scale * 0.30, scale * 0.30, scale * 0.16)
    bump("ferns")


def fern_planter(f, tag, lx, ly, z0, sx, sy, yaw=0.0, scale=110.0, rng=None):
    """A stone-edged soil bed with one fern cluster on top (z0 is the bed's base)."""
    pf = f.sub(lx, ly, yaw)
    pf.box(f"{tag}_bed", "soil", 0.0, 0.0, z0, z0 + 26.0, sx, sy)
    for q in (-1.0, 1.0):
        pf.box(f"{tag}_edge", "stone_pale", 0.0, q * (sy / 2.0 - 7.0), z0, z0 + 32.0, sx + 6.0, 14.0)
        pf.box(f"{tag}_edge", "stone_pale", q * (sx / 2.0 - 7.0), 0.0, z0, z0 + 32.0, 14.0, sy - 28.0)
    fern(pf, tag, 0.0, 0.0, z0 + 26.0, scale, rng)
    bump("fern beds")


def palm_tree(f, tag, lx, ly, z0, h, rng):
    """A leaning palm: segmented trunk bars, a crown of radiating fronds, coconuts."""
    lean = rng.uniform(30.0, 110.0)
    dx, dy = rel(0.0, 0.0, lean, h * 0.16, 0.0)
    mid = (lx + dx * 0.45, ly + dy * 0.45, z0 + h * 0.52)
    top = (lx + dx, ly + dy, z0 + h)
    f.bar(f"{tag}_trunk", "trunk", (lx, ly, z0 - 6.0), mid, 17.0, 17.0)
    f.bar(f"{tag}_trunk", "trunk", mid, top, 12.0, 12.0)
    f.cyl(f"{tag}_root", "soil", lx, ly, z0 - 4.0, z0 + 8.0, 42.0)
    for k in range(3):
        a = math.radians(rng.uniform(0.0, 360.0))
        f.ell(f"{tag}_nut", "trunk", top[0] + 14.0 * math.cos(a), top[1] + 14.0 * math.sin(a),
              top[2] - 12.0, 11.0, 11.0, 11.0)
    for k in range(8):
        a = math.radians(k * 45.0 + rng.uniform(-14.0, 14.0))
        ca, sa = math.cos(a), math.sin(a)
        m = (top[0] + ca * h * 0.17, top[1] + sa * h * 0.17, top[2] + h * 0.10)
        e = (top[0] + ca * h * 0.36, top[1] + sa * h * 0.36, top[2] - h * 0.06)
        f.bar(f"{tag}_frond", "leaf_deep", top, m, 6.0, 3.0)
        f.bar(f"{tag}_frond", "leaf_deep", m, e, 5.0, 2.5)
        f.ell(f"{tag}_frondleaf", rng.choice(("leaf_deep", "leaf_lime")), m[0], m[1], m[2] + 3.0,
              h * 0.13, h * 0.055, h * 0.035, yaw=math.degrees(a))
    bump("palms")


def palm_planter(f, tag, lx, ly, z0, rng, h=330.0):
    """A square stone planter with soil, a palm and two shrub mounds at its corners."""
    s, t = 210.0, 22.0
    for q in (-1.0, 1.0):
        f.box(f"{tag}_wall", "stone_mid", lx, q * (s / 2.0 - t / 2.0), z0, z0 + 46.0, s - 2.0 * t, t)
        f.box(f"{tag}_wall", "stone_mid", q * (s / 2.0 - t / 2.0), ly, z0, z0 + 46.0, t, s)
        f.box(f"{tag}_cap", "stone_pale", lx, q * (s / 2.0 - t / 2.0), z0 + 46.0, z0 + 53.0, s - 2.0 * t - 6.0, t + 8.0)
        f.box(f"{tag}_cap", "stone_pale", q * (s / 2.0 - t / 2.0), ly, z0 + 46.0, z0 + 53.0, t + 8.0, s + 6.0)
    f.box(f"{tag}_soil", "soil", lx, ly, z0 + 34.0, z0 + 42.0, s - 2.0 * t, s - 2.0 * t)
    palm_tree(f, tag, lx, ly, z0 + 42.0, h, rng)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.ell(f"{tag}_shrub", "shrub", lx + sx * (s / 2.0 - 34.0), ly + sy * (s / 2.0 - 34.0),
                  z0 + 66.0, 26.0, 26.0, 20.0)
    bump("palm planters")


def bollard(f, tag, lx, ly, z0):
    """A slim black path bollard with a warm glowing head under a cap."""
    f.box(f"{tag}_base", "black_metal", lx, ly, z0 - 2.0, z0 + 2.0, 18.0, 18.0)
    f.cyl(f"{tag}_pole", "black_metal", lx, ly, z0, z0 + 62.0, 5.5)
    f.cyl(f"{tag}_band", "brass", lx, ly, z0 + 58.0, z0 + 64.0, 6.5)
    f.cyl(f"{tag}_glass", "bulb", lx, ly, z0 + 63.5, z0 + 80.0, 5.0)
    f.cyl(f"{tag}_cap", "black_metal", lx, ly, z0 + 79.5, z0 + 86.0, 7.0)
    bump("bollards")


def festoon(f, tag, p0, p1, deck):
    """A sagging wire with warm bulbs between two local terrace points (lx, ly)."""
    a = f.pt(p0[0], p0[1], deck + 330.0)
    b = f.pt(p1[0], p1[1], deck + 330.0)
    n = max(4, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 220.0))
    prev = None
    for i in range(n + 1):
        t = i / n
        p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t,
             a[2] + (b[2] - a[2]) * t - 55.0 * 4.0 * t * (1.0 - t))
        if prev is not None:
            f.b.bar(f"{tag}_wire", "black_metal", prev, p, 1.6, 1.6)
        if 0 < i < n and i % 2 == 0:
            f.b.ell(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 8.0, 4.5, 4.5, 5.5)
            f.b.cyl(f"{tag}_holder", "black_metal", p[0], p[1], p[2] - 4.0, p[2], 1.4)
        prev = p
    bump("festoon spans")


# ------------------------------------------------------------------ cafe furniture
def chair(f, tag, lx, ly, face_yaw, floor_z):
    """One cafe chair facing face_yaw (its +lx points at what it faces)."""
    cf = f.sub(lx, ly, face_yaw)
    cf.box(f"{tag}_seat", "dark_stone", 0.0, 0.0, floor_z + 42.0, floor_z + 47.0, 46.0, 46.0)
    cf.box(f"{tag}_cushion", "cream", 0.0, 0.0, floor_z + 47.0, floor_z + 51.0, 42.0, 42.0)
    cf.box(f"{tag}_back", "black_metal", -21.0, 0.0, floor_z + 47.0, floor_z + 92.0, 5.0, 46.0)
    cf.box(f"{tag}_backpad", "cream", -17.0, 0.0, floor_z + 58.0, floor_z + 88.0, 4.0, 36.0)
    for dx in (-18.0, 18.0):
        for dy in (-18.0, 18.0):
            cf.box(f"{tag}_leg", "black_metal", dx, dy, floor_z, floor_z + 42.0, 4.0, 4.0)
    bump("chairs")


def cafe_table(f, tag, lx, ly, floor_z, rng):
    """A round cafe table with two chairs facing it, two cups and a flower vase."""
    tf = f.sub(lx, ly)
    tf.cyl(f"{tag}_base", "black_metal", 0.0, 0.0, floor_z, floor_z + 6.0, 30.0)
    tf.cyl(f"{tag}_post", "steel", 0.0, 0.0, floor_z + 6.0, floor_z + 70.0, 3.5)
    tf.cyl(f"{tag}_top", "stone_pale", 0.0, 0.0, floor_z + 70.0, floor_z + 76.0, 56.0)
    tf.cyl(f"{tag}_cup", "white", 24.0, -18.0, floor_z + 76.0, floor_z + 84.0, 5.5)
    tf.cyl(f"{tag}_cup", "white", -20.0, 22.0, floor_z + 76.0, floor_z + 84.0, 5.5)
    tf.cyl(f"{tag}_saucer", "white", 24.0, -18.0, floor_z + 76.0, floor_z + 78.0, 9.0)
    tf.ell(f"{tag}_vase", "fern", 0.0, 0.0, floor_z + 88.0, 7.0, 7.0, 12.0)
    tf.ell(f"{tag}_bloom", rng.choice(("bloom", "cake_cream")), 0.0, 0.0, floor_z + 101.0, 9.0, 9.0, 8.0)
    # chairs north and south of the table, each facing the table centre
    chair(f, f"{tag}_ch_n", lx, ly + 108.0, -90.0, floor_z)
    chair(f, f"{tag}_ch_s", lx, ly - 108.0, 90.0, floor_z)
    bump("cafe tables")


def coffee_bar(g, tag, floor_z, rng):
    """The coffee bar along the back (+lx) of a dome: counter, stools, espresso
    machine, grinder, glass pastry case, jars, back shelf and a lit COFFEE BAR sign."""
    F = floor_z
    # counter: dark front, pale top, brass rail, black toe kick
    g.box(f"{tag}_bar_kick", "black_metal", 600.0, 0.0, F, F + 10.0, 90.0, 980.0)
    g.box(f"{tag}_bar_front", "coffee", 600.0, 0.0, F + 10.0, F + 100.0, 120.0, 1000.0)
    g.box(f"{tag}_bar_top", "stone_pale", 595.0, 0.0, F + 100.0, F + 108.0, 150.0, 1040.0)
    g.box(f"{tag}_bar_rail", "brass", 532.0, 0.0, F + 76.0, F + 82.0, 6.0, 960.0)
    g.box(f"{tag}_bar_strip", "glow", 536.0, 0.0, F + 92.0, F + 96.0, 3.0, 960.0)
    # stools facing the bar
    for i, sy in enumerate((-320.0, 0.0, 320.0)):
        g.cyl(f"{tag}_stool_seat", "cream", 468.0, sy, F + 62.0, F + 71.0, 22.0)
        g.cyl(f"{tag}_stool_post", "steel", 468.0, sy, F + 3.0, F + 62.0, 3.0)
        g.cyl(f"{tag}_stool_foot", "black_metal", 468.0, sy, F, F + 4.0, 12.0)
        g.cyl(f"{tag}_stool_ring", "steel", 468.0, sy, F + 18.0, F + 21.0, 16.0)
    # espresso machine on the counter, cups stacked on top
    g.box(f"{tag}_esp_body", "steel", 630.0, 150.0, F + 108.0, F + 150.0, 70.0, 180.0)
    g.box(f"{tag}_esp_top", "black_metal", 630.0, 150.0, F + 150.0, F + 158.0, 76.0, 190.0)
    g.box(f"{tag}_esp_face", "black_metal", 592.0, 150.0, F + 108.0, F + 150.0, 6.0, 170.0)
    for gy in (105.0, 195.0):
        g.bar(f"{tag}_esp_head", "steel", (592.0, gy, F + 132.0), (572.0, gy, F + 132.0), 11.0, 11.0)
        g.cyl(f"{tag}_esp_cup", "white", 578.0, gy, F + 108.0, F + 118.0, 7.0)
    for cy in (95.0, 150.0, 205.0):
        g.cyl(f"{tag}_cup_top", "white", 642.0, cy, F + 158.0, F + 166.0, 6.0)
    # grinder beside the machine
    g.box(f"{tag}_grind_body", "black_metal", 638.0, -140.0, F + 108.0, F + 146.0, 44.0, 44.0)
    g.cyl(f"{tag}_grind_hopper", "coffee", 638.0, -140.0, F + 146.0, F + 172.0, 17.0)
    # glass pastry case on the counter (front and top glass, framed, cakes inside)
    g.box(f"{tag}_case_base", "steel", 600.0, -320.0, F + 108.0, F + 116.0, 110.0, 230.0)
    g.box(f"{tag}_case_front", "glass", 549.0, -320.0, F + 116.0, F + 146.0, 4.0, 220.0)
    g.box(f"{tag}_case_top", "glass", 600.0, -320.0, F + 143.0, F + 147.0, 104.0, 220.0)
    for sy in (-425.0, -215.0):
        g.box(f"{tag}_case_side", "glass", 600.0, sy, F + 116.0, F + 144.0, 100.0, 4.0)
        g.box(f"{tag}_case_post", "black_metal", 552.0, sy, F + 116.0, F + 147.0, 6.0, 6.0)
    for i, cy in enumerate((-380.0, -320.0, -260.0)):
        mk = "cake_pink" if i % 2 == 0 else "cake_cream"
        g.ell(f"{tag}_cake", mk, 600.0, cy, F + 124.0, 20.0, 20.0, 9.0)
        g.ell(f"{tag}_cake_top", "white", 600.0, cy, F + 132.0, 11.0, 11.0, 5.0)
    # coffee jars in a row on the counter's back edge
    for i, jy in enumerate((300.0, 345.0, 390.0, 435.0)):
        g.cyl(f"{tag}_jar", "amber" if i % 2 else "glass", 652.0, jy, F + 108.0, F + 132.0, 10.0)
        g.cyl(f"{tag}_jar_lid", "black_metal", 652.0, jy, F + 132.0, F + 136.0, 10.5)
    # back shelf unit with jars and the lit bar name
    for sy in (-280.0, 280.0):
        g.box(f"{tag}_shelf_post", "black_metal", 830.0, sy, F, F + 242.0, 12.0, 12.0)
    for z in (F + 128.0, F + 180.0):
        g.box(f"{tag}_shelf", "stone_pale", 828.0, 0.0, z, z + 6.0, 46.0, 580.0)
        for j in range(6):
            jy = -225.0 + j * 90.0
            mk = ("amber", "glass", "cream")[j % 3]
            g.cyl(f"{tag}_shelfjar", mk, 828.0, jy, z + 6.0, z + 30.0, 9.0)
            g.cyl(f"{tag}_shelfjar_lid", "black_metal", 828.0, jy, z + 30.0, z + 34.0, 9.5)
    g.box(f"{tag}_sign_panel", "black_metal", 856.0, 0.0, F + 212.0, F + 276.0, 10.0, 600.0)
    g.text(f"{tag}_sign", "COFFEE BAR", 848.0, 0.0, F + 244.0, 30.0, (255, 236, 205), yaw=180.0)
    bump("coffee bars")


# ------------------------------------------------------------------ one dome cafe
def ring_point(az_deg, phi_deg, radius, base_z, roff=0.0):
    """Local (lx, ly, z) on a squashed dome: azimuth az, elevation phi from the base ring."""
    az = math.radians(az_deg)
    ph = math.radians(phi_deg)
    r = (radius + roff) * math.cos(ph)
    return (r * math.cos(az), r * math.sin(az), base_z + H_DOME * math.sin(ph))


def build_dome_shell(g, tag, base_z):
    """Glass hemisphere: base ring, meridian ribs in 4 tiers, ring beams per tier,
    faceted glass panels bay by bay (bottom panel of the door bay skipped), oculus cap."""
    phis = [90.0 * k / N_TIER for k in range(N_TIER + 1)]
    # base ring beam on the plinth
    nseg = 32
    for k in range(nseg):
        a0, a1 = k * 360.0 / nseg, (k + 1) * 360.0 / nseg
        g.bar(f"{tag}_basering", "dark_stone", ring_point(a0, 0.0, R_DOME, base_z, 18.0),
              ring_point(a1, 0.0, R_DOME, base_z, 18.0), 30.0, 22.0)
    # ribs (offset half a bay from the panel centres) and tier ring beams
    for m in range(N_MER):
        az = m * 360.0 / N_MER + 180.0 / N_MER
        for t in range(1, N_TIER + 1):
            p0 = ring_point(az, phis[t - 1], R_DOME, base_z, 16.0)
            p1 = ring_point(az, phis[t], R_DOME, base_z, 16.0) if t < N_TIER else (0.0, 0.0, base_z + H_DOME)
            g.bar(f"{tag}_rib", "black_metal", p0, p1, 18.0, 14.0)
    for t in range(1, N_TIER):
        n = 24
        for k in range(n):
            a0, a1 = k * 360.0 / n, (k + 1) * 360.0 / n
            g.bar(f"{tag}_ringbeam", "black_metal", ring_point(a0, phis[t], R_DOME, base_z, 16.0),
                  ring_point(a1, phis[t], R_DOME, base_z, 16.0), 22.0, 16.0)
    bump("dome ribs", N_MER * N_TIER)
    # glass panels, one per tier per bay; the bottom panel of the bay centred on
    # azimuth 180 (the door bay, facing -lx) is left out for the entrance door
    for t in range(1, N_TIER + 1):
        r_lo = R_DOME * math.cos(math.radians(phis[t - 1])) + 6.0
        r_hi = R_DOME * math.cos(math.radians(phis[t])) + 6.0
        width = 2.0 * ((r_lo + r_hi) / 2.0) * math.sin(math.pi / N_MER) + 4.0
        for m in range(N_MER):
            az = m * 360.0 / N_MER
            if t == 1 and az == 180.0:
                continue
            p0 = ring_point(az, phis[t - 1], R_DOME, base_z, 6.0)
            p1 = ring_point(az, phis[t], R_DOME, base_z, 6.0) if t < N_TIER else (0.0, 0.0, base_z + H_DOME)
            g.bar(f"{tag}_glass", "glass", p0, p1, width, 3.0)
    bump("glass panels", N_MER * N_TIER - 1)
    # oculus cap, brass collar, finial
    g.cyl(f"{tag}_cap", "black_metal", 0.0, 0.0, base_z + H_DOME - 8.0, base_z + H_DOME + 22.0, 165.0)
    g.cyl(f"{tag}_collar", "brass", 0.0, 0.0, base_z + H_DOME + 20.0, base_z + H_DOME + 34.0, 115.0)
    g.ell(f"{tag}_finial", "brass", 0.0, 0.0, base_z + H_DOME + 72.0, 52.0, 52.0, 52.0)
    g.cyl(f"{tag}_spire", "black_metal", 0.0, 0.0, base_z + H_DOME + 62.0, base_z + H_DOME + 150.0, 11.0)
    bump("oculus caps")


def build_dome(b, f, tag, cy, deck_top, paver_top, rng):
    """One dome cafe: plinth, paver floor, shell, entrance door, ferns, palms,
    cafe tables and the coffee bar. (cy) is the dome centre's site-frame ly; the
    door faces -lx (west, toward the terrace path)."""
    g = f.sub(0.0, cy)
    # stone plinth and paver floor disc (floor top F is 6 cm over the plinth top)
    g.cyl(f"{tag}_plinth", "stone_mid", 0.0, 0.0, paver_top - 4.0, paver_top + 16.0, R_DOME + 75.0)
    g.cyl(f"{tag}_floor", "pave", 0.0, 0.0, paver_top + 16.0, paver_top + 22.0, R_DOME - 8.0)
    F = paver_top + 22.0
    base_z = paver_top + 16.0
    build_dome_shell(g, tag, base_z)
    # entrance door in the skipped bay: framed glass leaves just inside the ring
    dx = -(R_DOME - 90.0)
    for sy in (-1.0, 1.0):
        g.box(f"{tag}_door_post", "black_metal", dx, sy * 176.0, F, F + 238.0, 14.0, 14.0)
        g.box(f"{tag}_door_leaf", "glass", dx, sy * 86.0, F + 6.0, F + 230.0, 5.0, 164.0)
        g.box(f"{tag}_door_pull", "brass", dx - 14.0, sy * 16.0, F + 92.0, F + 152.0, 4.0, 4.0)
    g.box(f"{tag}_door_stile", "black_metal", dx, 0.0, F + 6.0, F + 230.0, 8.0, 10.0)
    g.box(f"{tag}_door_head", "black_metal", dx, 0.0, F + 230.0, F + 248.0, 14.0, 366.0)
    g.box(f"{tag}_door_rail", "black_metal", dx, 0.0, F + 108.0, F + 118.0, 8.0, 340.0)
    g.box(f"{tag}_threshold", "stone_pale", -(R_DOME + 20.0), 0.0, F - 6.0, F + 2.0, 250.0, 370.0)
    g.box(f"{tag}_doorstep", "stone_mid", -(R_DOME + 190.0), 0.0, paver_top - 2.0, paver_top + 7.0, 90.0, 390.0)
    bollard(g, f"{tag}_doorboll_l", -(R_DOME + 240.0), -280.0, paver_top)
    bollard(g, f"{tag}_doorboll_r", -(R_DOME + 240.0), 280.0, paver_top)
    # planting: fern beds front and sides, two palms clear of tables and bar
    fern_planter(g, f"{tag}_fb_l", -620.0, -620.0, F, 240.0, 130.0, scale=105.0, rng=rng)
    fern_planter(g, f"{tag}_fb_r", -620.0, 620.0, F, 240.0, 130.0, scale=105.0, rng=rng)
    fern_planter(g, f"{tag}_fs_l", -80.0, -880.0, F, 220.0, 115.0, scale=95.0, rng=rng)
    fern_planter(g, f"{tag}_fs_r", -80.0, 880.0, F, 220.0, 115.0, scale=95.0, rng=rng)
    fern_planter(g, f"{tag}_fbk_l", 680.0, -600.0, F, 200.0, 110.0, scale=90.0, rng=rng)
    fern_planter(g, f"{tag}_fbk_r", 680.0, 600.0, F, 200.0, 110.0, scale=90.0, rng=rng)
    palm_planter(g, f"{tag}_palm_l", 260.0, -700.0, F, rng, h=rng.uniform(320.0, 380.0))
    palm_planter(g, f"{tag}_palm_r", 260.0, 700.0, F, rng, h=rng.uniform(320.0, 380.0))
    # cafe tables, coffee bar, lights
    cafe_table(g, f"{tag}_tab_a", -320.0, -480.0, F, rng)
    cafe_table(g, f"{tag}_tab_b", -320.0, 480.0, F, rng)
    cafe_table(g, f"{tag}_tab_c", 60.0, 0.0, F, rng)
    coffee_bar(g, tag, F, rng)
    # pendant globe hanging from the oculus over the middle table
    g.cyl(f"{tag}_pend_cord", "black_metal", 0.0, 0.0, F + 620.0, base_z + H_DOME - 20.0, 1.4)
    g.ell(f"{tag}_pend_globe", "bulb", 0.0, 0.0, F + 612.0, 13.0, 13.0, 13.0)
    g.light(f"{tag}_light", 0.0, 0.0, F + 612.0, 520.0, 1400.0)
    bump("domes")
    return g


# ------------------------------------------------------------------ terrace + site
def build_terrace(f, tag, foot, deck_top, name):
    """Stone terrace carrying the two domes: foundations, slab, paver field with
    coping, west entrance steps and path, spine planters, festoon, corner
    planters, bollards and the pylon sign. Returns the paver top z."""
    paver_top = deck_top + 5.0
    f.box(f"{tag}_found", "stone_mid", 0.0, 0.0, foot, deck_top - 24.0, TERR_X * 2.0, TERR_Y * 2.0)
    f.box(f"{tag}_slab", "concrete", 0.0, 0.0, deck_top - 16.0, deck_top, TERR_X * 2.0 + 60.0, TERR_Y * 2.0 + 60.0)
    f.box(f"{tag}_paver", "pave", 0.0, 0.0, deck_top - 2.0, paver_top, TERR_X * 2.0 - 140.0, TERR_Y * 2.0 - 140.0)
    # stone coping butted round the paver field (long strips run full length)
    for q in (-1.0, 1.0):
        f.box(f"{tag}_cope_long", "stone_pale", 0.0, q * (TERR_Y - 35.0), deck_top - 2.0, deck_top + 6.0,
              TERR_X * 2.0 + 60.0, 70.0)
        f.box(f"{tag}_cope_short", "stone_pale", q * (TERR_X - 35.0), 0.0, deck_top - 2.0, deck_top + 6.0,
              70.0, TERR_Y * 2.0 - 140.0)
    # entrance steps down the west side to a path slab grounded below the lowest sample
    f.box(f"{tag}_step_a", "stone_mid", -(TERR_X + 80.0), 0.0, deck_top - 40.0, deck_top - 8.0, 160.0, 900.0)
    f.box(f"{tag}_step_b", "stone_mid", -(TERR_X + 230.0), 0.0, deck_top - 60.0, deck_top - 24.0, 140.0, 900.0)
    f.box(f"{tag}_path", "concrete", -(TERR_X + 650.0), 0.0, foot, deck_top - 30.0, 700.0, 1000.0)
    for bx in (-(TERR_X + 350.0), -(TERR_X + 750.0)):
        for by in (-420.0, 420.0):
            bollard(f, f"{tag}_pathboll", bx, by, deck_top - 30.0)
    # planted spine between the domes (outside both footprints) with a festoon over it
    for sx in (-900.0, 900.0):
        f.box(f"{tag}_spine_soil", "soil", sx, 0.0, paver_top, paver_top + 24.0, 520.0, 170.0)
        f.box(f"{tag}_spine_edge", "stone_pale", sx, -78.0, paver_top, paver_top + 30.0, 526.0, 14.0)
        f.box(f"{tag}_spine_edge", "stone_pale", sx, 78.0, paver_top, paver_top + 30.0, 526.0, 14.0)
    for px in (-1250.0, 1250.0):
        f.cyl(f"{tag}_fest_pole", "black_metal", px, 0.0, paver_top, paver_top + 330.0, 4.5)
        f.cyl(f"{tag}_fest_cap", "brass", px, 0.0, paver_top + 330.0, paver_top + 337.0, 6.0)
    festoon(f, f"{tag}_fest", (-1250.0, 0.0), (1250.0, 0.0), paver_top)
    # corner shrub planters (the south-west one leaves room for the pylon sign)
    for (px, py) in ((1250.0, 2350.0), (1250.0, -2350.0), (-1250.0, 2350.0)):
        s = 240.0
        f.box(f"{tag}_corner_pot", "stone_mid", px, py, paver_top, paver_top + 48.0, s, s)
        f.box(f"{tag}_corner_soil", "soil", px, py, paver_top + 42.0, paver_top + 50.0, s - 36.0, s - 36.0)
        f.ell(f"{tag}_corner_shrub", "shrub", px, py, paver_top + 96.0, 82.0, 82.0, 58.0)
        f.ell(f"{tag}_corner_shrub2", "leaf_deep", px + 26.0, py - 20.0, paver_top + 78.0, 52.0, 52.0, 38.0)
    # pylon sign facing the west path
    f.box(f"{tag}_pylon_base", "stone_mid", -1300.0, -1950.0, paver_top, paver_top + 60.0, 110.0, 680.0)
    f.box(f"{tag}_pylon_panel", "black_metal", -1300.0, -1950.0, paver_top + 60.0, paver_top + 205.0, 18.0, 640.0)
    f.box(f"{tag}_pylon_glow", "glow", -1312.0, -1950.0, paver_top + 196.0, paver_top + 205.0, 6.0, 640.0)
    f.text(f"{tag}_pylon_name", name, -1314.0, -1950.0, paver_top + 132.0, 34.0, (255, 244, 224), yaw=180.0)
    f.light(f"{tag}_entry_light", -(TERR_X + 300.0), 0.0, deck_top + 180.0, 350.0, 1200.0)
    bump("terraces")
    return paver_top


def build_site(local, cx, cy, gz, foot, rng, names, tag):
    """One full cafe terrace (two domes) on its own Batch; raises on any bad key."""
    f = Frame(local, cx, cy, 0.0)
    snap = dict(COUNT)
    try:
        deck_top = gz + 30.0
        paver_top = build_terrace(f, tag, foot, deck_top, names[0])
        # ferns on the spine beds between the domes
        fern(f, f"{tag}spine_a", -900.0, 0.0, paver_top + 24.0, 120.0, rng)
        fern(f, f"{tag}spine_b", 900.0, 0.0, paver_top + 24.0, 120.0, rng)
        build_dome(local, f, f"{tag}d0_", DOME_CENTRES_Y[0], deck_top, paver_top, rng)
        build_dome(local, f, f"{tag}d1_", DOME_CENTRES_Y[1], deck_top, paver_top, rng)
    except Exception:
        COUNT.clear()
        COUNT.update(snap)
        raise
    return paver_top


# ------------------------------------------------------------------ site search
def try_site(clear, cx, cy, label):
    """(gz, foot) if a flat, dry, clear square fits at (cx, cy), else None (logged)."""
    pts = [(cx - HS, cy - HS), (cx + HS, cy - HS), (cx - HS, cy + HS), (cx + HS, cy + HS),
           (cx, cy), (cx - HS, cy), (cx + HS, cy), (cx, cy - HS), (cx, cy + HS)]
    for (qx, qy) in pts:
        if keepout(qx, qy):
            log(f"skip {label}: inside the River Walk keep-out")
            return None
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {label}: no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {label}: ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz, foot = max(zs), min(zs) - 100.0
    if not clear.is_clear(cx - HS, cx + HS, cy - HS, cy + HS, foot, gz + H_DOME + 450.0,
                          what=f"dome cafe {label}"):
        return None
    return (gz, foot)


def run():
    build_materials()          # before anything is destroyed: a bad material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    rng = random.Random(OP.seed("pbdc2-search"))
    built = []                 # (cx, cy) of finished sites

    def attempt(cx, cy, label):
        if any(math.hypot(cx - px, cy - py) < MIN_SEP for (px, py) in built):
            log(f"skip {label}: within {MIN_SEP / 1000.0:.0f} km of a built cafe")
            return False
        site = try_site(clear, cx, cy, label)
        if site is None:
            return False
        gz, foot = site
        local = Batch()
        tag = f"s{len(built)}_"
        names = SITE_NAMES[len(built) % len(SITE_NAMES)]
        try:
            build_site(local, cx, cy, gz, foot, rng, names, tag)
        except Exception as e:  # noqa: BLE001
            log(f"site {label} FAILED at ({cx:.0f}, {cy:.0f}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            return False
        clear.claim(cx - HS, cx + HS, cy - HS, cy + HS, foot, gz + H_DOME + 450.0)
        batch.merge(local)
        built.append((cx, cy))
        log(f"built {names[0]} ({names[1]} + {names[2]}) at ({cx:.0f}, {cy:.0f}, ground {gz:.0f})")
        return True

    for district, opkey in DISTRICT_ORDER:
        if len(built) >= MAX_SITES:
            break
        try:
            blocks = OP.district_blocks(opkey)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        for block in sorted(blocks, key=OP.seed):
            if len(built) >= MAX_SITES:
                break
            x0, x1, y0, y1 = OP.block(block)
            attempt((x0 + x1) / 2.0, (y0 + y1) / 2.0, f"{block} ({district})")
        if not built:
            SKIPPED.append(f"{district} (nothing fitted)")

    if not built:
        x0, x1, y0, y1 = BAY_LAWN
        for gx in (x0 + HS, (x0 + x1) / 2.0, x1 - HS):
            for gy in (y0 + HS, (y0 + y1) / 2.0, y1 - HS):
                if attempt(gx, gy, f"bayfront lawn ({gx:.0f}, {gy:.0f})"):
                    break
            if built:
                break

    batch.flush()
    log(f"built {len(built)} cafe site(s), {len(built) * 2} domes: {built}")
    if not built:
        log("WARNING: no clear 55 m site found this run; nothing was built")
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + ("; ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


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
