"""par_roman_baths: Open-air Roman-style baths in the wellness areas (job 578 of the office swarm).

SWARM.md job table, row 578, word for word:
"| 578 | `par_roman_baths` | Open-air Roman-style baths in the wellness areas: colonnades round warm pools,
mosaic floors, marble loungers, steam rising, a juice bar | `prbx_` | `City/Paradise/RomanBaths` |  | open |"

Governing text (SWARM.md, "### More utopia (573-592, Dec 13): add-only", word for word):
'Ryan (Dec 13): "Apartments can't be normal apartments... absurd amenities like lagunas/wave pools with
beaches and water parks (that the user can actually go on)... And everything beautiful!" Same rules as
550-569: additions only, your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing usable. Invented names, no people, no real
brands, no browns on furniture, never Ryan's tower, never inside another job's footprint, clear of every
earlier hangout and paradise job's pieces.'

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to
hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix prbx_, folder City/Paradise/RomanBaths; engine shapes and existing
materials only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to two open-air Roman bath complexes on the first clear flat sites in the Wellness Quarter
  (district_plan "wellness": ring 2 north, blocks A-D x N6-N7). Each complex is a travertine terrace
  (~56 x 44 m) carrying:
  - a large warm pool (tepidarium, ~14 x 8 m open basin: stone floor and inner walls, coping rim,
    water set below the coping, submerged entry steps and bench, warm underwater glow, steam wisps);
  - a smaller cold plunge pool (~5 x 5 m, same open-basin build);
  - colonnades along the north and east edges (square bases, round shafts, capitals, a stone
    architrave and a roof slab with an edge course);
  - a mosaic checker apron round the pools (alternating white and dark stone tiles with joints);
  - six marble loungers with cream cushions facing the water;
  - a juice bar pavilion (stone counter, back-bar shelf with bottles, sloped awning, stools,
    pendant bulbs, lit invented name);
  - cypress cones and clipped shrubs in square stone planters, lantern posts, a festoon-lit
    lounger corner, and a stone entrance blade with the baths' lit invented name.
- Repeated parts are instanced (one ISM actor per part and material). Point lights cast no shadows.
  No people, no real brands, invented names only, no browns anywhere.

Where (found at run time, nothing guessed): one site per Wellness Quarter block at most, each a flat
traced-land rectangle clear of buildings, water, the River Walk keep-out and every other job's pieces
(`city_clear.Clearance`, claimed before building). Blocked or sloped spots are skipped and logged.

Run in the live editor (PC session only, after the ring 2 districts it sits between):
    py "Scripts/par_roman_baths.py"
Log: par_roman_baths.txt next to this script. Safe to re-run: it destroys every prbx_ actor first.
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
import city_plan as CP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "prbx_"
FOLDER = "City/Paradise/RomanBaths"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
SH = "/Game/City/Shops/"
# Existing materials only, first choice first. Every path below was checked under
# unreal/Content on this branch. A key with no loadable path stops the run before
# anything is destroyed (RULES.md checklist item 8).
MATS = {
    "stone": [PLZ + "M_PLZ_Stone"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", RB + "M_RB_DarkStone"],
    "white": [PLZ + "M_PLZ_White"],
    "cream": [LX + "M_Lifex_UmbCream"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "granite": [RB + "M_RB_PathGranite", PLZ + "M_PLZ_Stone"],
    "limestone": [RB + "M_RBT_Limestone", SF + "M_SF_PaleStone"],
    "render": [RB + "M_RBT_Render"],
    "glass": [SF + "M_SF_Glass"],
    "warm": [SH + "M_SHOP_WarmGlass", SF + "M_SF_DrumGlow"],
    "black": [LX + "M_Lifex_Black"],
    "blackmetal": [SF + "M_SF_BlackMetal", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "glow": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "water": [PLZ + "M_PLZ_Water"],
    "steam": [PLZ + "M_PLZ_Jet"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "flower": [LX + "M_Lifex_FlowerWhite", PD + "M_ParkX_Bloom"],
}
TEXT_MAT = SF + "M_SF_Text"

BATH_NAMES = ["Thermae Aurelia", "Balneum Serenae", "The Laurel Baths", "Casa Vaporosa"]
BAR_NAMES = ["Citrus & Laurel", "The Marble Press", "Aurelia Juice Bar", "Verde Baths Bar"]

SITE_W, SITE_D = 5600.0, 4400.0     # terrace footprint, cm
FLAT_TOL = 300.0                    # max ground range across a site, cm
WATER_TOL = 5.0                     # |z - WATER_Z| under this counts as water
CHECK_TOP = 1300.0                  # colonnade roof, festoon poles and signs all fit
MAX_SITES = 2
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
CONE = "/Engine/BasicShapes/Cone"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A missing key stops the run before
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
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing assets loaded, none created; text material present")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)      # first: a failure below still leaves a prbx_ actor to clean up next run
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


NO_SHADOW = ("glow", "bulb", "glass", "warm", "steam", "water", "flower")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue."""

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

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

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
    try:
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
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
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top)
    unless *c (a centre height)."""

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

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0)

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
def lantern(f, lx, ly, z0):
    """A slim stone lantern post: stepped foot, dark pole, warm glass lamp, cap."""
    f.cyl("lant_foot", "stone", lx, ly, z0 - 2.0, z0 + 10.0, 14.0)
    f.cyl("lant_pole", "blackmetal", lx, ly, z0 + 8.0, z0 + 210.0, 5.0)
    f.box("lant_box", "glass", lx, ly, z0 + 210.0, z0 + 252.0, 22.0, 22.0)
    f.box("lant_core", "bulb", lx, ly, z0 + 214.0, z0 + 248.0, 12.0, 12.0)
    f.cyl("lant_cap", "blackmetal", lx, ly, z0 + 252.0, z0 + 262.0, 15.0)
    bump("lanterns")


def cypress(f, lx, ly, z0):
    """A clipped cypress cone in a square stone planter with visible soil."""
    f.box("cyp_base", "stone", lx, ly, z0 - 2.0, z0 + 12.0, 130.0, 130.0)
    f.box("cyp_body", "planter", lx, ly, z0 + 12.0, z0 + 78.0, 110.0, 110.0)
    f.box("cyp_lip", "planter", lx, ly, z0 + 78.0, z0 + 88.0, 122.0, 122.0)
    f.box("cyp_soil", "soil", lx, ly, z0 + 82.0, z0 + 86.0, 100.0, 100.0)
    f.cyl("cyp_trunk", "stone_dark", lx, ly, z0 + 86.0, z0 + 120.0, 6.0)
    f.cone("cyp_crown", "leaf", lx, ly, z0 + 100.0, z0 + 380.0, 62.0)
    f.cone("cyp_tip", "shrub", lx, ly, z0 + 340.0, z0 + 420.0, 30.0)
    bump("cypress planters")


def shrub_ball(f, lx, ly, z0, r=42.0):
    """A clipped shrub ball in a low round stone bed with a flower ring."""
    f.cyl("sh_bed", "stone", lx, ly, z0 - 2.0, z0 + 22.0, r + 26.0)
    f.cyl("sh_soil", "soil", lx, ly, z0 + 22.0, z0 + 25.0, r + 18.0)
    f.ell("sh_ball", "shrub", lx, ly, z0 + 25.0 + r * 0.9, r, r, r * 0.95)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0, r + 8.0, 0.0)
        f.ell("sh_bloom", "flower", x, y, z0 + 28.0, 7.0, 7.0, 5.0)
    bump("shrub beds")


def lounger(f, tag, lx, ly, z0, yaw=0.0):
    """A marble lounger: solid stone base, cream cushion, raised backrest, bolster."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_base", "limestone", 0.0, 0.0, z0, z0 + 34.0, 190.0, 72.0)
    g.box(f"{tag}_plinth", "stone", 0.0, 0.0, z0 - 2.0, z0 + 8.0, 200.0, 82.0)
    g.box(f"{tag}_cush", "cream", 4.0, 0.0, z0 + 34.0, z0 + 48.0, 178.0, 64.0)
    g.box(f"{tag}_rest", "cream", -70.0, 0.0, z0 + 44.0, z0 + 92.0, 56.0, 64.0, pitch=-24.0)
    g.rod(f"{tag}_bolster", "cream", -38.0, 0.0, z0 + 56.0, 56.0, 11.0, roll=90.0)
    bump("loungers")


def steam(f, tag, lx, ly, ztop, rng, n=5, spread=300.0):
    """Soft layered steam over warm water: flattened unlit puffs rising over the pool."""
    for k in range(n):
        z = ztop + 22.0 + k * rng.uniform(26.0, 36.0)
        r = rng.uniform(80.0, 130.0) * (1.0 - 0.08 * k)
        f.ell(f"{tag}_steam", "steam", lx + rng.uniform(-spread, spread),
              ly + rng.uniform(-spread * 0.6, spread * 0.6),
              z, r, r * rng.uniform(0.7, 1.0), rng.uniform(7.0, 13.0),
              yaw=rng.uniform(0.0, 360.0))
    bump("steam puffs", n)


def open_pool(f, tag, lx, ly, w, d, rng, glow=True, steam_on=True):
    """An open Roman basin: stone floor and inner walls (never water inside a solid deck),
    coping rim, water set below the coping, submerged steps and bench, steam and glow."""
    f.box(f"{tag}_floor", "limestone", lx, ly, 0.0, 8.0, w + 60.0, d + 60.0)
    f.box(f"{tag}_wall_n", "limestone", lx, ly - d / 2.0 - 15.0, 8.0, 92.0, w + 120.0, 30.0)
    f.box(f"{tag}_wall_s", "limestone", lx, ly + d / 2.0 + 15.0, 8.0, 92.0, w + 120.0, 30.0)
    f.box(f"{tag}_wall_w", "limestone", lx - w / 2.0 - 15.0, ly, 8.0, 92.0, 30.0, d)
    f.box(f"{tag}_wall_e", "limestone", lx + w / 2.0 + 15.0, ly, 8.0, 92.0, 30.0, d)
    f.box(f"{tag}_water", "water", lx, ly, 56.0, 64.0, w + 2.0, d + 2.0)
    if glow:
        f.box(f"{tag}_glow", "glow", lx, ly, 8.2, 10.0, w * 0.5, d * 0.5)
    # submerged entry steps at the west end, tucked 12 cm under the wall face
    for k in range(2):
        f.box(f"{tag}_sub", "limestone", lx - w / 2.0 + 40.0 + k * 55.0, ly,
              8.0 + k * 22.0, 30.0 + k * 22.0, 55.0, d - 120.0)
    # submerged bench along the south wall, starting past the entry steps
    f.box(f"{tag}_bench", "limestone", lx + 50.0, ly + d / 2.0 - 80.0, 8.0, 40.0, w - 260.0, 60.0)
    # coping rim as four butt-jointed strips so the water shows in the middle
    for sgn in (-1.0, 1.0):
        f.box(f"{tag}_cope_ns", "white", lx, ly + sgn * (d / 2.0 + 15.0), 92.0, 100.0, w + 160.0, 50.0)
        f.box(f"{tag}_cope_ew", "white", lx + sgn * (w / 2.0 + 15.0), ly, 92.0, 100.0, 50.0, d + 60.0)
    # stone ladder on the east rim: rails stand on the deck, rungs reach into the water
    for s in (-1.0, 1.0):
        f.cyl(f"{tag}_rail", "steel", lx + w / 2.0 + 55.0, ly + s * 30.0, 0.0, 130.0, 3.5)
    for k in range(3):
        f.rod(f"{tag}_rung", "steel", lx + w / 2.0 + 55.0, ly, 44.0 + k * 26.0, 60.0, 2.5, roll=90.0)
    if steam_on:
        steam(f, tag, lx, ly, 64.0, rng, 5, spread=w * 0.22)
    if glow:
        f.light(f"{tag}_pool", lx, ly, 170.0, 1100.0, 2000.0, (255, 214, 170))
    bump("pools")


def colonnade(f, tag, x0, x1, ly, z0=0.0, step=520.0):
    """A Roman colonnade run along local x at ly: square bases, round shafts, capitals,
    a stone architrave and a roof slab with an edge course. Base at z0."""
    n = max(2, int(round((x1 - x0) / step)) + 1)
    for i in range(n):
        lx = x0 + (x1 - x0) * i / (n - 1)
        f.box(f"{tag}_base", "stone", lx, ly, z0, z0 + 60.0, 110.0, 110.0)
        f.cyl(f"{tag}_shaft", "limestone", lx, ly, z0 + 60.0, z0 + 560.0, 34.0)
        f.box(f"{tag}_cap", "stone", lx, ly, z0 + 560.0, z0 + 610.0, 104.0, 104.0)
    f.box(f"{tag}_arch", "limestone", (x0 + x1) / 2.0, ly, z0 + 610.0, z0 + 680.0, x1 - x0 + 140.0, 90.0)
    f.box(f"{tag}_roof", "render", (x0 + x1) / 2.0, ly, z0 + 680.0, z0 + 706.0, x1 - x0 + 320.0, 420.0)
    f.box(f"{tag}_edge", "stone_dark", (x0 + x1) / 2.0, ly + 195.0, z0 + 686.0, z0 + 712.0, x1 - x0 + 320.0, 14.0)
    f.box(f"{tag}_edge", "stone_dark", (x0 + x1) / 2.0, ly - 195.0, z0 + 686.0, z0 + 712.0, x1 - x0 + 320.0, 14.0)
    for i in range(n):  # uplight at every other column foot
        if i % 2:
            continue
        lx = x0 + (x1 - x0) * i / (n - 1)
        f.cyl(f"{tag}_up", "bulb", lx + 90.0, ly, z0 + 2.0, z0 + 14.0, 9.0)
    bump("colonnades")


def mosaic_field(f, tag, lx0, lx1, ly0, ly1, tile=100.0, gap=2.0, skip=()):
    """A mosaic checker apron: alternating white and dark stone tiles with joints, plus a
    dark border course. Top at z 2.5, over the terrace slab cap. Tiles whose centre falls
    inside a skip rect (x0, x1, y0, y1) are left out (pools stand on the cap instead)."""
    nx = max(1, int(round((lx1 - lx0) / tile)))
    ny = max(1, int(round((ly1 - ly0) / tile)))
    tx, ty = (lx1 - lx0) / nx, (ly1 - ly0) / ny
    n = 0
    for i in range(nx):
        for j in range(ny):
            cx, cy = lx0 + (i + 0.5) * tx, ly0 + (j + 0.5) * ty
            if any(sx0 <= cx <= sx1 and sy0 <= cy <= sy1 for (sx0, sx1, sy0, sy1) in skip):
                continue
            border = (i == 0 or j == 0 or i == nx - 1 or j == ny - 1)
            mk = "stone_dark" if border or (i + j) % 2 else "white"
            f.boxc(f"{tag}_tile", mk, cx, cy, 1.5, tx - gap, ty - gap, 2.0)
            n += 1
    bump("mosaic tiles", n)


def festoon_span(b, rng, x0, y0, z0, x1, y1, z1, sag=70.0):
    """A sagging wire with warm bulbs between two world points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / 260.0)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "blackmetal", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.2, 1.2, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        if i % 2:
            continue
        b.ell("fest_bulb", "bulb", p[0], p[1], p[2] - 8.0, 4.0, 4.0, 6.0)
    bump("festoon spans")


def juice_bar(f, tag, lx, ly, z0, rng, name):
    """A juice bar pavilion: corner posts, stone counter with brass foot rail, back-bar shelf
    with bottles, sloped awning, stools, pendant bulbs and a lit fascia name."""
    w, d, h = 800.0, 480.0, 340.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_post", "blackmetal", lx + sx * (w / 2.0 - 20.0), ly + sy * (d / 2.0 - 20.0),
                  z0, z0 + h, 16.0, 16.0)
    f.box(f"{tag}_counter", "stone", lx, ly + d / 2.0 - 70.0, z0, z0 + 104.0, w - 120.0, 90.0)
    f.box(f"{tag}_counter_top", "white", lx, ly + d / 2.0 - 70.0, z0 + 104.0, z0 + 112.0, w - 100.0, 110.0)
    f.rod(f"{tag}_footrail", "brass", lx, ly + d / 2.0 - 8.0, z0 + 30.0, w - 160.0, 3.0, roll=90.0)
    # back bar: stone back panel, three timber-free stone shelves, bottle rows with necks
    f.box(f"{tag}_back", "stone_dark", lx, ly - d / 2.0 + 30.0, z0, z0 + 260.0, w - 120.0, 14.0)
    for zi in (z0 + 90.0, z0 + 150.0, z0 + 210.0):
        f.box(f"{tag}_shelf", "limestone", lx, ly - d / 2.0 + 60.0, zi, zi + 6.0, w - 160.0, 40.0)
        for j in range(8):
            bx = lx - (w - 220.0) / 2.0 + j * (w - 220.0) / 7.0
            mk = ("bottle", "warm", "glass")[j % 3]
            f.cyl(f"{tag}_bottle", mk, bx, ly - d / 2.0 + 60.0, zi + 6.0, zi + 36.0, 5.5)
            f.cyl(f"{tag}_neck", mk, bx, ly - d / 2.0 + 60.0, zi + 36.0, zi + 46.0, 2.2)
    f.box(f"{tag}_shelf_glow", "glow", lx, ly - d / 2.0 + 42.0, z0 + 246.0, z0 + 252.0, w - 180.0, 4.0)
    # awning: a dark edge slab, one inset cream canvas 2 cm above it (no coplanar faces),
    # and a vertical valance round the front and sides
    f.box(f"{tag}_awning_slab", "blackmetal", lx, ly, z0 + h, z0 + h + 10.0, w, d)
    f.box(f"{tag}_awning", "cream", lx, ly, z0 + h + 12.0, z0 + h + 15.0, w - 80.0, d - 80.0)
    f.box(f"{tag}_valance_f", "cream", lx, ly + d / 2.0 - 6.0, z0 + h - 38.0, z0 + h, w - 60.0, 4.0)
    for sx in (-1.0, 1.0):
        f.box(f"{tag}_valance_s", "cream", lx + sx * (w / 2.0 - 6.0), ly, z0 + h - 38.0, z0 + h, 4.0, d - 60.0)
    f.cyl(f"{tag}_finial", "brass", lx, ly, z0 + h + 15.0, z0 + h + 30.0, 4.0)
    for j in range(4):  # stools along the counter
        sx = lx - 270.0 + j * 180.0
        f.cyl(f"{tag}_seat", "cream", sx, ly + d / 2.0 + 60.0, z0 + 72.0, z0 + 80.0, 21.0)
        f.cyl(f"{tag}_stem", "blackmetal", sx, ly + d / 2.0 + 60.0, z0 + 8.0, z0 + 72.0, 3.5)
        f.cyl(f"{tag}_foot", "blackmetal", sx, ly + d / 2.0 + 60.0, z0, z0 + 8.0, 18.0)
    for j in range(3):  # pendant bulbs under the awning
        px = lx - 220.0 + j * 220.0
        f.cyl(f"{tag}_cord", "blackmetal", px, ly, z0 + h - 40.0, z0 + h, 1.5)
        f.ell(f"{tag}_pend", "bulb", px, ly, z0 + h - 52.0, 6.0, 6.0, 9.0)
    f.box(f"{tag}_fascia", "stone_dark", lx, ly + d / 2.0 + 40.0, z0 + h - 60.0, z0 + h - 8.0, w - 80.0, 10.0)
    f.text(f"{tag}_sign", name, lx, ly + d / 2.0 + 48.0, z0 + h - 34.0, 44, (255, 224, 178))
    f.light(f"{tag}_bar", lx, ly, z0 + h - 20.0, 900.0, 1500.0)
    bump("juice bars")


# ------------------------------------------------------------------ the complex
def build_complex(b, cx, cy, deck, tag, bath_name, bar_name, rng):
    """Queue one whole bath complex on its terrace frame (oz = deck top)."""
    f = Frame(b, cx, cy, deck)
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    # mosaic apron round the pools (tiles skipped where the basins stand)
    warm_rect = (-620.0 - 760.0, -620.0 + 760.0, -150.0 - 460.0, -150.0 + 460.0)
    cold_rect = (1050.0 - 310.0, 1050.0 + 310.0, -150.0 - 310.0, -150.0 + 310.0)
    mosaic_field(f, f"{tag}mos", -1500.0, 1500.0, -1050.0, 750.0, skip=(warm_rect, cold_rect))
    # the warm pool and the plunge pool, side by side on the mosaic
    open_pool(f, f"{tag}warm", -620.0, -150.0, 1400.0, 800.0, rng, glow=True, steam_on=True)
    open_pool(f, f"{tag}cold", 1050.0, -150.0, 500.0, 500.0, rng, glow=False, steam_on=False)
    # colonnades along the north edge and the east edge (the east run is built on a
    # sub-frame turned 90 degrees, so its local x runs along the site's y)
    colonnade(f, f"{tag}col_n", -2400.0, 2400.0, hd - 300.0)
    fe = f.sub(hw - 420.0, 0.0, 90.0)
    colonnade(fe, f"{tag}col_e", -1600.0, 1600.0, 0.0)
    # loungers facing the warm pool from the south apron (front toward -y)
    for i in range(3):
        lounger(f, f"{tag}lg{i}", -1050.0 + i * 430.0, 1150.0, 2.5, yaw=-90.0)
        lounger(f, f"{tag}lg{i + 3}", -1050.0 + i * 430.0, 1500.0, 2.5, yaw=-90.0)
    # juice bar at the south-west corner, facing the pools (base on the cap top)
    jb = f.sub(-1900.0, -1500.0, 90.0)
    juice_bar(jb, f"{tag}bar", 0.0, 0.0, 0.5, rng, bar_name)
    # cypress cones along the west edge, clear of the bar and the mosaic
    for i in range(5):
        cypress(f, -hw + 400.0, -800.0 + i * 600.0, 2.5)
    # shrubs along the south edge, clear of the bar, blade and lanterns
    for i in range(4):
        shrub_ball(f, -1200.0 + i * 800.0, -hd + 420.0, 2.5)
    # lanterns at the terrace corners and flanking the entrance
    for (lx, ly) in ((-hw + 200.0, -hd + 200.0), (hw - 200.0, -hd + 200.0),
                     (-hw + 200.0, hd - 200.0), (hw - 200.0, hd - 200.0),
                     (-600.0, -hd + 200.0), (600.0, -hd + 200.0)):
        lantern(f, lx, ly, 0.5)
    # festoon wires over the lounger rows, hung between tall posts clear of the
    # columns (bases start at ly 1845) and the loungers (rows end at ly 1536)
    for lx in (-1600.0, -550.0, 500.0):
        for ly in (950.0, 1700.0):
            f.cyl(f"{tag}_fpost", "blackmetal", lx, ly, 0.0, 342.0, 4.5)
    for lx in (-1600.0, -550.0, 500.0):
        p0 = f.world(lx, 950.0)
        p1 = f.world(lx, 1700.0)
        festoon_span(b, rng, p0[0], p0[1], deck + 338.0, p1[0], p1[1], deck + 338.0)
    f.light(f"{tag}_fest", -550.0, 1325.0, 320.0, 800.0, 1400.0)
    # entrance blade with the baths' lit name, south edge facing the street
    f.box(f"{tag}_blade", "stone", 0.0, -hd + 120.0, 0.5, 250.0, 560.0, 36.0)
    f.box(f"{tag}_blade_cap", "white", 0.0, -hd + 120.0, 250.0, 262.0, 580.0, 48.0)
    f.text(f"{tag}_name", bath_name, 0.0, -hd + 100.0, 150.0, 64, (255, 224, 178), yaw=-90.0)
    f.light(f"{tag}_entry", 0.0, -hd + 300.0, 300.0, 800.0, 1200.0)
    f.light(f"{tag}_warm", -620.0, -150.0, 420.0, 1200.0, 2400.0, (255, 214, 170))
    log(f"  complex '{bath_name}' / '{bar_name}' at ({cx:.0f}, {cy:.0f}) deck {deck:.0f}")
    bump("complexes")


def find_sites(clear):
    """Up to MAX_SITES flat clear rectangles in the Wellness Quarter, one per block."""
    blocks = OP.district_blocks("wellness")
    rng = random.Random(OP.seed("par_roman_baths"))
    names = BATH_NAMES[:]
    bars = BAR_NAMES[:]
    rng.shuffle(names)
    rng.shuffle(bars)
    sites = []
    for block in blocks:
        if len(sites) >= MAX_SITES:
            break
        try:
            x0, x1, y0, y1 = OP.block(block)
        except Exception as e:  # noqa: BLE001
            log(f"skip block {block}: no rect ({e})")
            continue
        ix0, ix1 = x0 + OP.EDGE_KEEP, x1 - OP.EDGE_KEEP
        iy0, iy1 = y0 + OP.EDGE_KEEP, y1 - OP.EDGE_KEEP
        if ix1 - ix0 < SITE_W + 400.0 or iy1 - iy0 < SITE_D + 400.0:
            log(f"skip block {block}: inner rect too small for a baths terrace")
            SKIPPED.append(block)
            continue
        cands = []
        for gx in (-1.0, 0.0, 1.0):
            for gy in (-1.0, 0.0, 1.0):
                cands.append(((ix0 + SITE_W / 2.0 + 200.0 + ix1 - SITE_W / 2.0 - 200.0) / 2.0
                              + gx * (ix1 - ix0 - SITE_W - 400.0) / 2.5,
                              (iy0 + SITE_D / 2.0 + 200.0 + iy1 - SITE_D / 2.0 - 200.0) / 2.0
                              + gy * (iy1 - iy0 - SITE_D - 400.0) / 2.5))
        rng.shuffle(cands)
        placed = False
        for (cx, cy) in cands:
            if keepout(cx, cy):
                continue
            zs = []
            ok = True
            for i in range(9):
                for j in range(7):
                    sx = cx - SITE_W / 2.0 + SITE_W * i / 8.0
                    sy = cy - SITE_D / 2.0 + SITE_D * j / 6.0
                    if keepout(sx, sy):
                        ok = False
                        break
                    z = land(clear, sx, sy)
                    if z is None:
                        ok = False
                        break
                    zs.append(z)
                if not ok:
                    break
            if not ok or not zs:
                continue
            if max(zs) - min(zs) > FLAT_TOL:
                continue
            mn, mx = min(zs), max(zs)
            # the plinth runs 150 cm past the terrace on every side: check and claim
            # that wider box too, so the rim never lands on another job's piece
            hx, hy = SITE_W / 2.0 + 200.0, SITE_D / 2.0 + 200.0
            if not clear.is_clear(cx - hx, cx + hx, cy - hy, cy + hy,
                                  mn - 200.0, mx + CHECK_TOP, 50.0,
                                  what=f"baths terrace {block}"):
                continue
            deck = mx + 15.0
            clear.claim(cx - hx, cx + hx, cy - hy, cy + hy, mn - 200.0, mx + CHECK_TOP)
            # plinth foot sits below the lowest ground so nothing floats
            sites.append({"cx": cx, "cy": cy, "mn": mn, "mx": mx, "deck": deck,
                          "block": block, "name": names[len(sites) % len(names)],
                          "bar": bars[len(sites) % len(bars)]})
            placed = True
            log(f"site {len(sites)}: block {block} centre ({cx:.0f}, {cy:.0f}) "
                f"ground {mn:.0f}..{mx:.0f} deck {deck:.0f}")
            break
        if not placed:
            SKIPPED.append(block)
            log(f"skip block {block}: no flat clear {SITE_W:.0f}x{SITE_D:.0f} m site")
    return sites


# ------------------------------------------------------------------ run
def main():
    load_materials()
    clear = CC.Clearance(own_prefix=P, log=log)
    removed = 0
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            eas.destroy_actor(a)
            removed += 1
    log(f"removed {removed} old {P} actors (idempotent cleanup, own prefix only)")

    sites = find_sites(clear)
    if not sites:
        log("no clear flat site in the Wellness Quarter: built nothing")
    rng = random.Random(OP.seed("par_roman_baths-build"))
    b = Batch()
    for i, s in enumerate(sites):
        tag = f"s{i}_"
        # plinth from below the lowest ground to the deck, with a proud cap course
        f0 = Frame(b, s["cx"], s["cy"], s["deck"])
        f0.box(f"{tag}plinth", "stone", 0.0, 0.0, s["mn"] - 100.0 - s["deck"], -6.0,
               SITE_W + 300.0, SITE_D + 300.0)
        f0.box(f"{tag}plinth_cap", "granite", 0.0, 0.0, -6.0, 0.5, SITE_W + 308.0, SITE_D + 308.0)
        build_complex(b, s["cx"], s["cy"], s["deck"], tag, s["name"], s["bar"], rng)
    b.flush()
    log(f"sites built: {len(sites)}; skipped blocks: {', '.join(SKIPPED) or 'none'}; "
        f"spots not clear: {clear.skipped}")
    log(f"counts: {COUNT}")


try:
    main()
except Exception:
    log("PAR_ROMAN_BATHS FAILED:")
    log(traceback.format_exc())
    raise
finally:
    try:
        with open(os.path.splitext(__file__)[0] + ".txt", "w") as fh:
            fh.write("\n".join(LOG) + "\n")
    except Exception as e:  # noqa: BLE001
        print(f"could not write log file: {e}")
