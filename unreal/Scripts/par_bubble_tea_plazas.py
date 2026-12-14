"""par_bubble_tea_plazas: Bubble tea plazas in ring 2 and ring 3 (job 984 of the office swarm).

SWARM.md job row 984, word for word:
"| 984 | `par_bubble_tea_plazas` | Bubble tea plazas: kiosks round a plaza with shade trees,
benches and swings | `pbtpx_` | `City/Paradise/BubbleTeaPlazas` |  | open |"

Governing text (SWARM.md): the City build-out rules in RULES.md (additions only, every spot
checked with city_clear.Clearance, scripts only, never save), the Dec 13 utopia rule ("Tons of
places to hang out ... just add that stuff in everywhere") and the look rule (whites, light and
mid greys, glass, brushed and dark metal; no browns; real proportions; invented names only,
no real brands; no people). Your job area is your own folder and prefix; this job's row gives
no fixed coordinates, so it takes clear block interiors (ring 2 and ring 3) the way the other
Paradise plaza jobs do, skips and logs any block that is built, steep, wet or kept out, and
stays inside its own claimed site.

What it builds (label prefix pbtpx_, folder City/Paradise/BubbleTeaPlazas; existing materials,
engine shapes and the two exterior prop meshes only, no new assets, nothing hidden, nothing
removed except its own prefix):
- Up to three bubble tea plazas, one per district at most, on the first clear block interiors in
  ring 3 market, music, campus, lakeside and ring 2 gardens, wellness (a district with no
  fitting block is logged and the next is tried). Each site is a flat, dry, clear 56 x 40 m pad
  plus a 3 m grass apron, at least 5 m inside the block line and clear of the River Walk
  keep-out. A plaza that cannot be built is skipped whole, never half.
- Each plaza: a stone-flag pad with a kerb ring, grass apron and a gated south entrance with a
  lit name sign; a round central medallion with a boba-cup fountain (stone basin, water, a
  glass cup with milk tea and pearls, domed lid and a fat straw); three bubble tea kiosks round
  it (stone plinth, open front, fluted counter with stools, back bar with boba jars, urns and
  cup stacks, a hanging menu board, striped awning, lit invented-name fascia); two swing sets;
  benches facing the fountain; cafe tables under an umbrella; shade trees, planter beds with
  shrubs and flowers, bollard path lights, lantern posts and festoon lights overhead.
  Repeated parts are instanced (one ISM actor per part); point lights cast no shadows and are
  capped, the rest of the night glow is emissive.

Run in the live editor (PC session only, in its wave):
    py "Scripts/par_bubble_tea_plazas.py"
Log: par_bubble_tea_plazas.txt next to this script. Safe to re-run: it destroys every pbtpx_
actor first (after every reused asset path has been loaded, so a missing asset stops the run
before anything is destroyed) and rebuilds the same plazas on the same blocks.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pbtpx_"
FOLDER = "City/Paradise/BubbleTeaPlazas"

PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "field": [LX + "M_Lifex_PaverField"],
    "paver_band": [LX + "M_Lifex_PaverBand"],
    "paver_border": [LX + "M_Lifex_PaverBorder"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stonedark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Stone"],
    "stonewhite": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "water": [PLZ + "M_PLZ_Water"],
    "line": [SG + "M_SGN_ReflWhite", PLZ + "M_PLZ_White"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_teal": [LX + "M_Lifex_AwningTeal"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "trunk": [PD + "MI_ParkX_Bark", PLZ + "M_PLZ_Trunk"],
    "candle": [LX + "M_Lifex_Candle", LX + "M_Lifex_BulbWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "counterglow": [LX + "M_Lifex_CounterGlow", LX + "M_Lifex_BulbWarm"],
    "bollardcap": [LX + "M_Lifex_BollardCap", PLZ + "M_PLZ_Steel"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "tea_cream": [LX + "M_Lifex_UmbCream", PLZ + "M_PLZ_White"],
    "tea_matcha": [LX + "M_Lifex_FruitGreen"],
    "tea_fruit": [LX + "M_Lifex_FruitOrange"],
    "tea_berry": [LX + "M_Lifex_FruitRed"],
    "pearl": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "straw": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_UmbSage"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

PLAZA_NAMES = ["PEARL GARDEN", "TAPIOCA TERRACE", "BOBA BLOOM SQUARE"]
KIOSK_NAMES = ["PEARL & POUR", "JASMINE JUNCTION", "TARO & TEA",
               "MILK & MOON", "BOBA BLOOM", "BROWN SUGAR BAY",
               "MATCHA MEWS", "SUGAR CANE", "PEARL LANE"]
DISTRICT_ORDER = ["market", "music", "campus", "lakeside", "gardens", "wellness"]

SITE_W, SITE_D = 5600.0, 4000.0   # one plaza's pad, 56 x 40 m
FLAT_TOL = 250.0                  # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_PLAZAS = 3
MAX_LIGHTS = 18

LOG = []
COUNT = {}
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
    """Existing materials and meshes only. A key with nothing loadable stops the run before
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
    for key, path in MESHES.items():
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError(f"required mesh missing: {key} {path}")
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing materials and {len(MESHES)} existing meshes loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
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
    for _m in comp.get_materials():
        if _m is not None:
            try:
                base = _m.get_base_material()
            except Exception:  # noqa: BLE001
                continue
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


NO_SHADOW = ("glow", "bulb", "glass", "line", "bloom", "flower", "field", "paver",
             "grass", "soil", "wire", "water", "tea_", "pearl", "candle")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A plaza builds into its own Batch, merged only
    when the whole plaza succeeds.

    NOTE: box/cyl/ell take centre positions and full sizes (engine-centred 100 cm shapes),
    while Frame.box/boxc take bottom/top heights above the frame. They must not be mixed up:
    passing z0/z1 to Batch.box silently drops the piece (negative size guard).
    """

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, x, y, z, yaw, scale):
        self._put(label, MESHES[key], None,
                  xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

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
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][2] or "", kv[0][1])):
            shadow = not (any(w in (mk or "") for w in NO_SHADOW) or any(w in label for w in NO_SHADOW))
            ism_actor(f"{label}_{mk or 'mesh'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_text_mat = [None, False]   # (asset, tried): loaded once, then reused for every sign


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, 90 faces +y)."""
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
    if not _text_mat[1]:
        _text_mat[1] = True
        if eal.does_asset_exist(TEXT_MAT):
            _text_mat[0] = unreal.load_asset(TEXT_MAT)
    if _text_mat[0] is not None:
        try:
            c.set_editor_property("text_material", _text_mat[0])
        except Exception:  # noqa: BLE001
            pass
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
    """A local frame: lx forward (+x at yaw 0), ly left (+y at yaw 0), z up from oz.
    box() takes bottom/top heights above the frame; boxc() takes a centre height."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0,
                   self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def mesh(self, label, key, lx, ly, z, yaw, scale):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale)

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
    """True when x, y is inside the River Walk keep-out (never build there). A failed check
    counts as kept out, so the plaza is skipped rather than built blind."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception as e:  # noqa: BLE001
        log(f"River Walk keep-out check failed at ({x:.0f}, {y:.0f}): {e}")
        return True


def keepout_rect(x0, x1, y0, y1, step=750.0):
    """True when any sampled point of the rectangle is inside the River Walk keep-out. Its
    edges are curved, so the four corners and the centre are not enough."""
    if RWK is None:
        return False
    nx = max(2, int(math.ceil((x1 - x0) / step)) + 1)
    ny = max(2, int(math.ceil((y1 - y0) / step)) + 1)
    for i in range(nx):
        x = x0 + (x1 - x0) * i / (nx - 1)
        for j in range(ny):
            y = y0 + (y1 - y0) * j / (ny - 1)
            if keepout(x, y):
                return True
    return False


# ------------------------------------------------------------------ small parts
def bollard(f, lx, ly, z0):
    """A slim black path bollard: stone foot, black base, brass collar, warm glowing
    head under a domed cap."""
    f.cyl("boll_foot", "stone", lx, ly, z0 - 2.0, z0 + 0.8, 13.0)
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_collar", "bollardcap", lx, ly, z0 + 83.0, z0 + 85.5, 7.4)
    f.cyl("boll_cap", "black", lx, ly, z0 + 85.0, z0 + 90.0, 7.0)
    f.ell("boll_dome", "black", lx, ly, z0 + 90.0, 7.0, 7.0, 3.0)
    bump("bollard lights")


def lamp_post(f, lx, ly, z0):
    """A tall lantern post: stone foot, black post, brass collar, warm glowing lantern
    under a black cap and a brass finial."""
    f.box("lamp_foot", "stone", lx, ly, z0 - 2.0, z0 + 30.0, 46.0, 46.0)
    f.box("lamp_foot_cap", "stonewhite", lx, ly, z0 + 30.0, z0 + 33.0, 40.0, 40.0)
    f.box("lamp_post", "black", lx, ly, z0 + 33.0, z0 + 400.0, 12.0, 12.0)
    f.box("lamp_collar", "brass", lx, ly, z0 + 396.0, z0 + 404.0, 20.0, 20.0)
    f.box("lamp_glass", "bulb_warm", lx, ly, z0 + 404.0, z0 + 448.0, 26.0, 26.0)
    f.box("lamp_glass_trim", "darkmetal", lx, ly, z0 + 404.0, z0 + 408.0, 30.0, 30.0)
    f.box("lamp_cap", "black", lx, ly, z0 + 448.0, z0 + 462.0, 36.0, 36.0)
    f.cyl("lamp_finial", "brass", lx, ly, z0 + 462.0, z0 + 476.0, 3.0)
    bump("lamp posts")


def leaf_tree(f, rng, lx, ly, z0, scale=None):
    """A shade tree in a round stone grate: a flared, tapered trunk, limbs, a crown of leaf
    clusters and two real shrub-mesh clumps so the silhouette is foliage."""
    s = scale or rng.uniform(0.9, 1.25)
    f.cyl("tree_grate", "darkmetal", lx, ly, z0, z0 + 8.0, 78.0)
    f.cyl("tree_grate_rim", "black", lx, ly, z0 + 8.0, z0 + 10.0, 80.0)
    f.cyl("tree_soil", "soil", lx, ly, z0 + 8.0, z0 + 12.0, 66.0)
    f.cyl("tree_rootflare", "trunk", lx, ly, z0 + 8.0, z0 + 34.0, 19.0 * s)
    f.cyl("tree_trunk_lo", "trunk", lx, ly, z0 + 30.0, z0 + 130.0 * s, 13.0 * s)
    f.cyl("tree_trunk_hi", "trunk", lx, ly, z0 + 125.0 * s, z0 + 195.0 * s, 9.0 * s)
    for a in (30.0, 150.0, 270.0):
        bx, by = rel(lx, ly, a, 55.0 * s, 0.0)
        f.b.box("tree_limb", "trunk", f.ox + bx, f.oy + by,
                f.oz + z0 + 150.0 * s, 7.0 * s, 7.0 * s, 90.0 * s, yaw=a, pitch=28.0)
    for k in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(25.0, 105.0) * s
        cx, cy = rel(lx, ly, a, rr, rng.uniform(-35.0, 35.0))
        mk = "leaf" if k % 2 == 0 else "leaf2"
        f.b.ell("tree_crown", mk, f.ox + cx, f.oy + cy,
                f.oz + z0 + rng.uniform(205.0, 320.0) * s,
                rng.uniform(48.0, 82.0) * s, rng.uniform(44.0, 72.0) * s,
                rng.uniform(40.0, 62.0) * s, yaw=rng.uniform(0.0, 180.0))
    for zz in (120.0, 175.0):                    # real foliage mesh inside the crown
        a = rng.uniform(0.0, 360.0)
        ox, oy = rel(0.0, 0.0, a, rng.uniform(20.0, 55.0) * s, 0.0)
        f.mesh("tree_canopy", "shrub", lx + ox, ly + oy, z0 + zz * s,
               rng.uniform(0.0, 360.0), rng.uniform(1.25, 1.7) * s)
    bump("trees")


def palm_at(f, rng, lx, ly, z0, scale=None):
    """A palm in a low round stone planter ring, with a shrub at its foot."""
    s = scale or rng.uniform(0.95, 1.25)
    f.cyl("palm_ring", "planter", lx, ly, z0, z0 + 16.0, 78.0)
    f.cyl("palm_ring_cap", "stonewhite", lx, ly, z0 + 16.0, z0 + 19.0, 80.0)
    f.cyl("palm_soil", "soil", lx, ly, z0 + 16.0, z0 + 20.0, 66.0)
    f.mesh("palm", "palm", lx, ly, z0 + 19.0, rng.uniform(0.0, 360.0), s)
    f.mesh("shrub", "shrub", lx + 105.0, ly + 40.0, z0, rng.uniform(0.0, 360.0),
           rng.uniform(0.55, 0.75))
    bump("palms")


def shrub_at(f, rng, lx, ly, z0, scale=0.8):
    f.mesh("shrub", "shrub", lx, ly, z0, rng.uniform(0.0, 360.0), scale * rng.uniform(0.9, 1.15))
    bump("shrubs")


def flower_dot(f, rng, lx, ly, z0):
    mk = rng.choice(("bloom", "flower_white", "flower_red", "flower_gold"))
    f.ell("flower", mk, lx, ly, z0 + 7.0, 9.0, 9.0, 7.0)
    bump("flower dots")


def planter_bed(f, rng, lx, ly, z0, sx, sy):
    """A low stone planter with soil, shrubs and flower dots (no two surfaces coplanar).
    Shrubs run along the longer side."""
    f.box("plant_wall", "planter", lx, ly, z0, z0 + 42.0, sx, sy)
    for (cx, cy, csx, csy) in ((lx, ly + sy / 2.0 - 6.0, sx, 12.0),
                               (lx, ly - sy / 2.0 + 6.0, sx, 12.0),
                               (lx + sx / 2.0 - 6.0, ly, 12.0, sy - 24.0),
                               (lx - sx / 2.0 + 6.0, ly, 12.0, sy - 24.0)):
        f.box("plant_cap", "stonewhite", cx, cy, z0 + 42.0, z0 + 47.0, csx, csy)
    f.box("plant_soil", "soil", lx, ly, z0 + 42.0, z0 + 48.0, sx - 24.0, sy - 24.0)
    if sx >= sy:
        n = max(1, int(sx / 220.0))
        for i in range(n):
            px = lx - sx / 2.0 + (i + 0.5) * (sx / n)
            shrub_at(f, rng, px, ly, z0 + 48.0, scale=rng.uniform(0.7, 0.95))
            if (i + int(abs(ly))) % 2 == 0:
                flower_dot(f, rng, px + 70.0, ly + 20.0, z0 + 48.0)
    else:
        n = max(1, int(sy / 220.0))
        for i in range(n):
            py = ly - sy / 2.0 + (i + 0.5) * (sy / n)
            shrub_at(f, rng, lx, py, z0 + 48.0, scale=rng.uniform(0.7, 0.95))
            if (i + int(abs(lx))) % 2 == 0:
                flower_dot(f, rng, lx + 20.0, py + 70.0, z0 + 48.0)
    bump("planter beds")


def bench(f, lx, ly, z0, yaw=0.0):
    """A stone bench: pale slats on steel end frames, backrest on the -ly side,
    armrests, so it faces local +ly of its own frame."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-24.0, 0.0, 24.0):
        bf.box("bench_seat", "concrete", 0.0, sy, 44.0, 49.0, 220.0, 18.0)
    for z0b, z1b in ((68.0, 76.0), (92.0, 100.0)):
        bf.box("bench_back", "concrete", 0.0, -36.0, z0b, z1b, 220.0, 6.0)
    bf.rod("bench_back_cap", "darkmetal", 0.0, -36.0, 101.5, 224.0, 3.0, pitch=90.0)
    for sx in (-98.0, 98.0):
        bf.box("bench_leg", "darkmetal", sx, 0.0, -2.0, 44.0, 8.0, 62.0)
        bf.box("bench_backpost", "darkmetal", sx, -36.0, 44.0, 100.0, 6.0, 6.0)
        bf.box("bench_arm", "darkmetal", sx, 0.0, 66.0, 72.0, 7.0, 72.0)
        bf.box("bench_arm_post", "darkmetal", sx, 26.0, 49.0, 66.0, 7.0, 7.0)
    bump("benches")


def chair(f, lx, ly, z0, yaw, fabric="fabric_cream"):
    """A dining chair facing local +x of its own frame."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("chair_seat", fabric, 0.0, 0.0, 45.0, 50.0, 46.0, 44.0)
    cf.box("chair_back", fabric, -21.0, 0.0, 50.0, 92.0, 5.0, 44.0)
    cf.box("chair_back_cap", "darkmetal", -21.0, 0.0, 92.0, 95.0, 7.0, 46.0)
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            cf.cyl("chair_leg", "darkmetal", sx, sy, -2.0, 45.0, 2.2)
    bump("chairs")


def stool(f, lx, ly, z0):
    """A counter stool: steel post and foot, padded navy seat with a cream cushion."""
    f.cyl("stool_foot", "steel", lx, ly, z0, z0 + 6.0, 16.0)
    f.cyl("stool_post", "steel", lx, ly, z0, z0 + 68.0, 3.5)
    f.cyl("stool_ring", "brass", lx, ly, z0 + 24.0, z0 + 27.0, 10.0)
    f.cyl("stool_seat", "fabric_navy", lx, ly, z0 + 68.0, z0 + 76.0, 22.0)
    f.ell("stool_cushion", "fabric_cream", lx, ly, z0 + 79.0, 20.0, 20.0, 4.0)
    bump("stools")


def side_table(f, lx, ly, z0):
    """A small round drinks table: stone top, steel post and foot, a boba cup on it."""
    f.cyl("side_top", "stonewhite", lx, ly, z0 + 42.0, z0 + 46.0, 26.0)
    f.cyl("side_post", "darkmetal", lx, ly, z0, z0 + 42.0, 3.0)
    f.cyl("side_foot", "darkmetal", lx, ly, z0, z0 + 4.0, 16.0)
    f.cyl("side_cup", "glass", lx + 8.0, ly + 6.0, z0 + 46.0, z0 + 62.0, 4.0)
    f.cyl("side_tea", "tea_cream", lx + 8.0, ly + 6.0, z0 + 48.0, z0 + 57.0, 3.2)
    f.ell("side_pearl", "pearl", lx + 8.0, ly + 6.0, z0 + 49.0, 1.6, 1.6, 1.6)
    bump("side tables")


def cafe_set(f, rng, lx, ly, z0, fabric, umbrella=False):
    """A round cafe table with four chairs, candles and a cup, optionally under an umbrella."""
    f.cyl("cafe_top", "stonewhite", lx, ly, z0 + 72.0, z0 + 78.0, 60.0)
    f.cyl("cafe_edge", "darkmetal", lx, ly, z0 + 68.0, z0 + 72.0, 62.0)
    f.cyl("cafe_post", "darkmetal", lx, ly, z0 + 4.0, z0 + 70.0, 5.0)
    f.cyl("cafe_foot", "darkmetal", lx, ly, z0, z0 + 6.0, 26.0)
    for a in (0.0, 90.0, 180.0, 270.0):
        cx, cy = rel(lx, ly, a, 100.0, 0.0)
        chair(f, cx, cy, z0, a + 180.0, fabric)
    for a in (45.0, 225.0):
        cx, cy = rel(lx, ly, a, 30.0, 0.0)
        f.cyl("cafe_candle", "candle", cx, cy, z0 + 78.0, z0 + 92.0, 3.0)
    f.cyl("cafe_cup", "glass", lx, ly, z0 + 78.0, z0 + 94.0, 4.0)
    f.cyl("cafe_tea", "tea_cream", lx, ly, z0 + 80.0, z0 + 90.0, 3.2)
    if umbrella:
        f.cyl("umb_pole", "steel", lx, ly, z0 + 78.0, z0 + 330.0, 2.5)
        f.cyl("umb_canopy", fabric, lx, ly, z0 + 300.0, z0 + 318.0, 210.0, ry=210.0)
        f.cyl("umb_rim", "fabric_cream", lx, ly, z0 + 296.0, z0 + 300.0, 212.0)
        f.cyl("umb_finial", "brass", lx, ly, z0 + 318.0, z0 + 328.0, 4.0)
    bump("cafe sets")


def festoon_post(f, lx, ly):
    """A festoon pole with a glowing finial. Returns the wire attach height above the pad."""
    f.cyl("fest_base", "darkmetal", lx, ly, 0.0, 12.0, 22.0)
    f.cyl("fest_post", "black", lx, ly, 12.0, 380.0, 5.0)
    f.cyl("fest_cap", "brass", lx, ly, 380.0, 386.0, 7.0)
    f.ell("fest_finial", "bulb_warm", lx, ly, 392.0, 6.0, 6.0, 8.0)
    bump("festoon posts")
    return 378.0


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=200.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


# ------------------------------------------------------------------ boba cup fountain
def boba_cup(f, lx, ly, z0):
    """The plaza landmark: a glass boba cup with milk tea, pearls, a domed lid and a fat
    straw, standing on the fountain plinth."""
    cf = f.sub(lx, ly, 0.0, z0)
    # glass body: three stacked drums, wider toward the top (a tapered cup silhouette)
    cf.cyl("cup_glass_lo", "glass", 0.0, 0.0, 0.0, 46.0, 74.0)
    cf.cyl("cup_glass_mid", "glass", 0.0, 0.0, 44.0, 92.0, 89.0)
    cf.cyl("cup_glass_hi", "glass", 0.0, 0.0, 90.0, 136.0, 103.0)
    # tea inside, 3 cm inside the glass at every band
    cf.cyl("cup_tea_lo", "tea_cream", 0.0, 0.0, 8.0, 44.0, 70.0)
    cf.cyl("cup_tea_mid", "tea_cream", 0.0, 0.0, 44.0, 90.0, 85.0)
    cf.cyl("cup_tea_hi", "tea_cream", 0.0, 0.0, 90.0, 118.0, 99.0)
    cf.cyl("cup_foam", "stonewhite", 0.0, 0.0, 118.0, 124.0, 98.0)
    # pearls heaped on the bottom
    for k in range(9):
        a = 360.0 * k / 9.0
        px, py = rel(0.0, 0.0, a, 20.0 + 22.0 * (k % 3), 0.0)
        cf.ell("cup_pearl", "pearl", px, py, 10.0 + 6.0 * (k % 2), 7.0, 7.0, 7.0)
    # domed lid and rim
    cf.cyl("cup_rim", "glass", 0.0, 0.0, 134.0, 140.0, 105.0)
    cf.ell("cup_dome", "glass", 0.0, 0.0, 140.0, 104.0, 104.0, 26.0)
    # fat straw, set a little off centre
    cf.cyl("cup_straw", "straw", 22.0, 12.0, 120.0, 300.0, 11.0)
    cf.cyl("cup_straw_band", "stonewhite", 22.0, 12.0, 232.0, 244.0, 11.6)
    bump("boba cups")


def boba_fountain(f, rng, lx, ly, z0):
    """A round fountain: a stone basin drum with a water surface and a raised coping
    ring, a plinth and the boba cup on it, six warm jets and rim lights around the cup."""
    bf = f.sub(lx, ly, 0.0, z0)
    bf.cyl("fnt_basin", "stone", 0.0, 0.0, 0.0, 26.0, 230.0)
    bf.cyl("fnt_water", "water", 0.0, 0.0, 26.0, 29.0, 218.0)
    for k in range(20):
        a = 18.0 * k
        rx, ry = rel(0.0, 0.0, a, 233.0, 0.0)
        bf.boxc("fnt_coping", "stonewhite", rx, ry, 30.0, 70.0, 26.0, 8.0, yaw=a + 90.0)
    bf.cyl("fnt_plinth", "stone", 0.0, 0.0, 29.0, 56.0, 104.0)
    bf.cyl("fnt_plinth_cap", "stonewhite", 0.0, 0.0, 56.0, 62.0, 110.0)
    boba_cup(bf, 0.0, 0.0, 62.0)
    for k in range(6):
        a = 60.0 * k + 30.0
        jx, jy = rel(0.0, 0.0, a, 160.0, 0.0)
        bf.cyl("fnt_jet", "bulb_warm", jx, jy, 29.0, 56.0, 2.2)
        bf.ell("fnt_jet_top", "bulb_amber", jx, jy, 58.0, 4.0, 4.0, 5.0)
    for k in range(12):
        a = 30.0 * k
        rx, ry = rel(0.0, 0.0, a, 233.0, 0.0)
        bf.ell("fnt_rim_light", "bulb_warm", rx, ry, 36.0, 3.2, 3.2, 2.2)
    bf.light("fnt_light", 0.0, 0.0, 180.0, 55.0, 1000.0, (255, 210, 160))
    bump("boba fountains")


# ------------------------------------------------------------------ bubble tea kiosk
def boba_jar(f, lx, ly, z0, tea="tea_cream"):
    """A glass boba jar: glass drum, tea inside, a heap of pearls at the bottom, a lid."""
    f.cyl("jar_glass", "glass", lx, ly, z0, z0 + 24.0, 9.0)
    f.cyl("jar_tea", tea, lx, ly, z0 + 7.0, z0 + 21.0, 7.2)
    for k in range(4):
        px, py = rel(lx, ly, 90.0 * k, 4.0, 0.0)
        f.ell("jar_pearl", "pearl", px, py, z0 + 4.0 + 2.0 * (k % 2), 2.6, 2.6, 2.6)
    f.cyl("jar_lid", "brass", lx, ly, z0 + 24.0, z0 + 27.0, 9.4)
    bump("boba jars")


def tea_urn(f, lx, ly, z0, tea="tea_cream"):
    """A steel brewing urn with a brass lid, sight glass and tap."""
    f.cyl("urn_body", "steel", lx, ly, z0, z0 + 44.0, 15.0)
    f.cyl("urn_band", "brass", lx, ly, z0 + 20.0, z0 + 24.0, 15.6)
    f.cyl("urn_lid", "darkmetal", lx, ly, z0 + 44.0, z0 + 49.0, 12.0)
    f.ell("urn_knob", "brass", lx, ly, z0 + 52.0, 4.0, 4.0, 4.0)
    f.cyl("urn_glass", "glass", lx + 12.0, ly, z0 + 10.0, z0 + 32.0, 3.0)
    f.cyl("urn_tea", tea, lx + 12.0, ly, z0 + 12.0, z0 + 30.0, 2.2)
    f.rod("urn_tap", "brass", lx + 18.0, ly, z0 + 8.0, 14.0, 1.6, pitch=90.0)
    bump("tea urns")


def cup_stack(f, lx, ly, z0):
    """A stack of sealed cups on the counter: four rims, a domed lid on top."""
    for k in range(4):
        f.cyl("cupstack_rim", "glass", lx, ly, z0 + 2.0 * k, z0 + 2.0 * k + 6.0, 7.0 - k * 0.5)
    f.ell("cupstack_lid", "glass", lx, ly, z0 + 10.0, 5.5, 5.5, 3.0)
    bump("cup stacks")


def menu_board(f, lx, ly, z0):
    """A hanging menu board: black panel, lit trim, rows of pale menu lines and price ticks,
    hung from the roof by two rods."""
    for sy in (-95.0, 95.0):
        f.cyl("menu_hang", "black", lx, sy, z0 + 70.0, z0 + 98.0, 1.2)
    f.box("menu_panel", "black", lx, ly, z0, z0 + 70.0, 6.0, 220.0)
    f.box("menu_trim_t", "brass", lx + 3.5, ly, z0 + 66.0, z0 + 70.0, 2.0, 224.0)
    f.box("menu_trim_b", "brass", lx + 3.5, ly, z0, z0 + 4.0, 2.0, 224.0)
    f.box("menu_glow", "glow_warm", lx + 3.0, ly, z0 + 4.0, z0 + 8.0, 1.5, 210.0)
    for r in range(5):
        zz = z0 + 12.0 + r * 11.0
        f.box("menu_line", "line", lx + 3.5, ly - 20.0, zz, zz + 3.0, 1.2, 120.0 - 12.0 * (r % 3))
        f.box("menu_price", "stonewhite", lx + 3.5, ly + 78.0, zz, zz + 3.0, 1.2, 20.0)
    bump("menu boards")


def kiosk(f, rng, lx, ly, yaw, name):
    """A bubble tea kiosk: stone plinth, open front, fluted counter with stools, back bar
    with boba jars, urns and cup stacks, a hanging menu board, a striped awning and a lit
    invented-name fascia. Faces local +x of its own frame."""
    kf = f.sub(lx, ly, yaw, 0.0)
    # plinth and deck
    kf.box("kio_plinth", "stone", 0.0, 0.0, -2.0, 8.0, 400.0, 340.0)
    kf.box("kio_deck", "darkmetal", 0.0, 0.0, 8.0, 12.0, 384.0, 324.0)
    # shell: back and side walls, roof, roof cap
    kf.box("kio_back", "concrete", -165.0, 0.0, 12.0, 267.0, 20.0, 280.0)
    kf.box("kio_side_l", "concrete", -67.5, 135.0, 12.0, 268.0, 215.0, 20.0)
    kf.box("kio_side_r", "concrete", -67.5, -135.0, 12.0, 268.0, 215.0, 20.0)
    kf.box("kio_roof", "black", 0.0, 0.0, 268.0, 284.0, 420.0, 360.0)
    kf.box("kio_roof_cap", "stonewhite", 0.0, 0.0, 284.0, 288.0, 400.0, 340.0)
    # fascia and name sign
    kf.box("kio_fascia", "black", 194.0, 0.0, 230.0, 268.0, 20.0, 340.0)
    kf.box("kio_fascia_trim", "brass", 194.0, 0.0, 226.0, 230.0, 22.0, 344.0)
    kf.text("kio_name", name, 207.0, 0.0, 249.0, 20.0, (255, 236, 205), yaw=0.0)
    # counter: fluted front panel, stone top, under-glow and a brass foot rail
    kf.box("kio_counter_front", "darkmetal", 70.0, 0.0, 12.0, 94.0, 20.0, 250.0)
    for i in range(10):
        kf.box("kio_flute", "black", 80.5, -112.5 + i * 25.0, 14.0, 92.0, 3.0, 12.0)
    kf.box("kio_counter_top", "stonewhite", 75.0, 0.0, 94.0, 102.0, 50.0, 270.0)
    kf.box("kio_counter_glow", "counterglow", 81.0, 0.0, 86.0, 90.0, 2.0, 240.0)
    kf.rod("kio_foot_rail", "brass", 96.0, 0.0, 58.0, 240.0, 2.0, roll=90.0)
    for sy in (-100.0, 0.0, 100.0):
        kf.cyl("kio_rail_post", "brass", 96.0, sy, 12.0, 58.0, 1.4)
    # back bar: cabinet, top, glow panel, two stocked shelves
    kf.box("kio_back_cab", "darkmetal", -115.0, 0.0, 12.0, 86.0, 80.0, 250.0)
    kf.box("kio_back_top", "stonewhite", -115.0, 0.0, 86.0, 92.0, 90.0, 260.0)
    kf.box("kio_back_glow", "shelfglow", -154.0, 0.0, 100.0, 205.0, 6.0, 230.0)
    for zi in (140.0, 175.0):
        kf.box("kio_shelf", "darkmetal", -136.0, 0.0, zi, zi + 5.0, 30.0, 230.0)
        for j in range(7):
            boba_jar(kf, -136.0, -90.0 + j * 30.0, zi + 5.0,
                     tea=("tea_cream", "tea_matcha", "tea_fruit", "tea_berry")[j % 4])
    tea_urn(kf, -100.0, -70.0, 92.0)
    tea_urn(kf, -100.0, -35.0, 92.0, tea="tea_matcha")
    for j in range(3):
        cup_stack(kf, -95.0, 20.0 + j * 22.0, 92.0)
    kf.box("kio_register", "black", -95.0, 90.0, 92.0, 112.0, 30.0, 24.0)
    kf.box("kio_register_screen", "glow_white", -79.5, 90.0, 96.0, 108.0, 1.0, 18.0)
    menu_board(kf, 40.0, 0.0, 170.0)
    # pendants under the roof
    for sy in (-60.0, 60.0):
        kf.cyl("kio_pendant_rod", "black", -10.0, sy, 236.0, 268.0, 1.5)
        kf.ell("kio_pendant", "bulb_warm", -10.0, sy, 232.0, 8.0, 8.0, 10.0)
    kf.light("kio_light", 20.0, 0.0, 210.0, 42.0, 800.0)
    # stepped striped awning attached to the fascia
    for i in range(4):
        mk = "fabric_teal" if i % 2 == 0 else "fabric_cream"
        kf.box("kio_awning", mk, 220.0 + 28.0 * i, 0.0, 220.0 - 6.0 * i, 228.0 - 6.0 * i,
               32.0, 360.0)
    kf.box("kio_valance", "fabric_teal", 320.0, 0.0, 194.0, 202.0, 6.0, 360.0)
    for j in range(6):
        kf.box("kio_valance_scallop", "fabric_cream", 320.0, -150.0 + j * 60.0, 190.0, 194.0, 5.0, 30.0)
    # stools at the counter
    for sy in (-80.0, 0.0, 80.0):
        stool(kf, 130.0, sy, 0.0)
    # planters at the kiosk front corners
    for sy in (-150.0, 150.0):
        kf.box("kio_planter", "planter", 150.0, sy, 0.0, 40.0, 60.0, 50.0)
        kf.box("kio_planter_soil", "soil", 150.0, sy, 40.0, 44.0, 48.0, 38.0)
        shrub_at(kf, rng, 150.0, sy, 44.0, scale=0.5)
    bump("kiosks")


# ------------------------------------------------------------------ swing set
def swing_set(f, rng, lx, ly, yaw=0.0):
    """A double swing: steel frame, top beam, braced ends, two seats on chains over a
    soft black safety surface."""
    sf = f.sub(lx, ly, yaw, 0.0)
    sf.box("swing_surf", "black", 0.0, 0.0, 0.0, 2.0, 560.0, 330.0)
    for sx in (-120.0, 120.0):
        for sy in (-250.0, 250.0):
            sf.box("swing_foot", "steel", sx, sy, 0.0, 4.0, 30.0, 30.0)
            sf.box("swing_post", "steel", sx, sy, 4.0, 244.0, 8.0, 8.0)
    sf.box("swing_beam", "steel", 0.0, 0.0, 236.0, 244.0, 16.0, 540.0)
    for sy in (-250.0, 250.0):
        sf.boxc("swing_brace", "steel", 60.0, sy, 120.0, 268.0, 6.0, 6.0,
                pitch=math.degrees(math.atan2(240.0, -120.0)))
        sf.ell("swing_beam_cap", "brass", 0.0, sy * 1.08, 240.0, 6.0, 6.0, 6.0)
    for sy in (-130.0, 130.0):
        for dx in (-45.0, 45.0):
            sf.cyl("swing_chain", "steel", 0.0, sy + dx, 68.0, 236.0, 1.2)
            for k in range(7):
                sf.ell("swing_link", "steel", 0.0, sy + dx, 82.0 + k * 22.0, 2.2, 1.4, 2.8)
        sf.box("swing_seat", "fabric_cream", 0.0, sy, 62.0, 68.0, 24.0, 110.0)
        sf.box("swing_seat_rail", "darkmetal", 0.0, sy, 68.0, 70.0, 26.0, 112.0)
        sf.box("swing_seat_edge", "darkmetal", 0.0, sy, 58.0, 62.0, 26.0, 112.0)
    bump("swing sets")


# ------------------------------------------------------------------ pad and plaza
def build_pad(b, cx, cy, gz, foot, hw, hd):
    """The plaza ground: soil and grass apron with a stone edge strip, a concrete base, a
    field of 1 m stone flags with 2 cm joints, a 1 m border course 1 cm proud, and a kerb
    ring with a centred south entrance gap. Built through a Frame so z0/z1 stay honest
    (Batch.box takes centre z, never z0/z1). Returns the field top z."""
    tmp = Batch()
    apron = Frame(tmp, cx, cy, 0.0, 0.0)
    gx, gd = hw + 300.0, hd + 300.0
    apron.box("apron_soil", "soil", 0.0, 0.0, foot, gz + 5.0, 2 * gx, 2 * gd)
    apron.box("apron_grass", "grass", 0.0, 0.0, gz + 5.0, gz + 11.0, 2 * gx, 2 * gd)
    for (lx, ly, sx, sy) in ((0.0, gd - 30.0, 2 * gx, 60.0), (0.0, -gd + 30.0, 2 * gx, 60.0),
                            (-gx + 30.0, 0.0, 60.0, 2 * gd - 120.0),
                            (gx - 30.0, 0.0, 60.0, 2 * gd - 120.0)):
        apron.box("apron_edge", "kerb", lx, ly, gz + 11.0, gz + 13.0, sx, sy)
    apron.box("pad_body", "concrete", 0.0, 0.0, foot, gz + 12.0, 2 * hw, 2 * hd)
    nx, ny = int((2 * hw - 200.0) // 100.0), int((2 * hd - 200.0) // 100.0)
    for i in range(nx):
        for j in range(ny):
            apron.box("pad_flag", "field", -hw + 150.0 + i * 100.0, -hd + 150.0 + j * 100.0,
                      gz + 12.0, gz + 13.5, 98.0, 98.0)
    apron.box("pad_border_n", "paver_border", 0.0, hd - 50.0, gz + 12.0, gz + 14.5, 2 * hw, 100.0)
    apron.box("pad_border_s", "paver_border", 0.0, -hd + 50.0, gz + 12.0, gz + 14.5, 2 * hw, 100.0)
    apron.box("pad_border_w", "paver_border", -hw + 50.0, 0.0, gz + 12.0, gz + 14.5, 100.0,
              2 * hd - 200.0)
    apron.box("pad_border_e", "paver_border", hw - 50.0, 0.0, gz + 12.0, gz + 14.5, 100.0,
              2 * hd - 200.0)
    # kerb ring outside the pad (its inner face is 1 cm off the pad's side, so no face is coplanar)
    kv = gz + 30.0
    for (lx, ly, sx, sy) in ((0.0, hd + 17.0, 2 * hw + 64.0, 32.0),
                            (-hw - 17.0, 0.0, 32.0, 2 * hd),
                            (hw + 17.0, 0.0, 32.0, 2 * hd)):
        apron.box("kerb", "kerb", lx, ly, gz + 11.0, kv, sx, sy)
    gap = 390.0
    seg_w = hw + 32.0 - gap
    apron.box("kerb_s_w", "kerb", -(gap + seg_w / 2.0), -hd - 17.0, gz + 11.0, kv,
              seg_w, 32.0)
    apron.box("kerb_s_e", "kerb", gap + seg_w / 2.0, -hd - 17.0, gz + 11.0, kv,
              seg_w, 32.0)
    b.merge(tmp)
    bump("plaza pads")
    return gz + 13.5


def entrance_gate(f, rng, name, hd):
    """The south gate: stone pylons with plinths and caps, a steel beam, a lit name sign
    facing south, entrance palms."""
    for gx in (-330.0, 330.0):
        f.box("gate_plinth", "stone", gx, -hd + 60.0, -2.0, 18.0, 84.0, 84.0)
        f.box("gate_pylon", "stone", gx, -hd + 60.0, 18.0, 260.0, 56.0, 56.0)
        f.box("gate_shaft", "paver_border", gx, -hd + 60.0, 120.0, 132.0, 62.0, 62.0)
        f.box("gate_cap", "black", gx, -hd + 60.0, 260.0, 274.0, 76.0, 76.0)
        f.box("gate_lamp_frame", "brass", gx, -hd + 30.0, 214.0, 254.0, 30.0, 18.0)
        f.box("gate_lamp", "bulb_warm", gx, -hd + 29.0, 220.0, 248.0, 22.0, 4.0)
    f.box("gate_beam", "darkmetal", 0.0, -hd + 60.0, 274.0, 286.0, 720.0, 20.0)
    f.box("gate_sign", "black", 0.0, -hd + 48.0, 286.0, 344.0, 600.0, 10.0)
    f.box("gate_sign_trim", "brass", 0.0, -hd + 47.0, 286.0, 290.0, 604.0, 12.0)
    f.text("gate_name", name, 0.0, -hd + 41.0, 315.0, 32.0, (255, 236, 205), yaw=270.0)
    f.light("gate_light", 0.0, -hd + 60.0, 300.0, 40.0, 900.0)
    palm_at(f, rng, -800.0, -1700.0, 0.0, scale=1.05)
    palm_at(f, rng, 800.0, -1700.0, 0.0, scale=0.95)
    bump("entrance gates")


def build_plaza(b, cx, cy, gz, foot, idx, rng):
    """The whole bubble tea plaza on its pad: the boba fountain, three kiosks, two swing
    sets, benches, cafe sets, trees, planters, lamps, bollards and festoon lights."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    pz = build_pad(b, cx, cy, gz, foot, hw, hd)
    f = Frame(b, cx, cy, pz, 0.0)
    name = PLAZA_NAMES[idx]
    kiosk_names = KIOSK_NAMES[3 * idx:3 * idx + 3]

    # central medallion and the boba-cup fountain on it
    f.cyl("plaza_medallion", "paver_band", 0.0, 150.0, 0.0, 0.8, 520.0)
    f.cyl("plaza_medallion_in", "paver_border", 0.0, 150.0, 0.8, 1.6, 500.0)
    boba_fountain(f, rng, 0.0, 150.0, 1.6)

    # three kiosks round the plaza, each facing the fountain
    kiosk(f, rng, 0.0, 1450.0, 270.0, kiosk_names[0])
    kiosk(f, rng, -1900.0, 200.0, 0.0, kiosk_names[1])
    kiosk(f, rng, 1900.0, 200.0, 180.0, kiosk_names[2])

    # two swing sets on the south lawn
    swing_set(f, rng, -1500.0, -1250.0, 0.0)
    swing_set(f, rng, 1500.0, -1250.0, 0.0)

    # benches facing the fountain (off the entrance walk)
    bench(f, 500.0, -600.0, 0.0, yaw=0.0)
    bench(f, -500.0, -600.0, 0.0, yaw=0.0)
    bench(f, 0.0, 850.0, 0.0, yaw=180.0)
    bench(f, -700.0, 200.0, 0.0, yaw=270.0)
    bench(f, 700.0, 200.0, 0.0, yaw=90.0)
    side_table(f, 720.0, -600.0, 0.0)
    side_table(f, -250.0, 850.0, 0.0)

    # cafe sets flanking the entrance walk
    cafe_set(f, rng, -900.0, -800.0, 0.0, "fabric_cream", umbrella=True)
    cafe_set(f, rng, 900.0, -800.0, 0.0, "fabric_navy")

    # shade trees and planting
    leaf_tree(f, rng, -2450.0, 1650.0, 0.0)
    leaf_tree(f, rng, 2450.0, 1650.0, 0.0)
    leaf_tree(f, rng, -2450.0, -1750.0, 0.0)
    leaf_tree(f, rng, 2450.0, -1750.0, 0.0)
    leaf_tree(f, rng, -2450.0, -300.0, 0.0)
    leaf_tree(f, rng, 2450.0, -300.0, 0.0)
    planter_bed(f, rng, 0.0, 1900.0, 0.0, 900.0, 120.0)
    planter_bed(f, rng, -2600.0, 900.0, 0.0, 120.0, 700.0)
    planter_bed(f, rng, 2600.0, 900.0, 0.0, 120.0, 700.0)
    planter_bed(f, rng, -2600.0, -900.0, 0.0, 120.0, 500.0)
    planter_bed(f, rng, 2600.0, -900.0, 0.0, 120.0, 500.0)

    # entrance walk, gate and bollards
    f.box("walk_in", "paver_band", 0.0, -1125.0, 0.0, 0.6, 600.0, 1550.0)
    f.box("walk_in_band_w", "paver_border", -310.0, -1125.0, 0.0, 1.2, 20.0, 1550.0)
    f.box("walk_in_band_e", "paver_border", 310.0, -1125.0, 0.0, 1.2, 20.0, 1550.0)
    entrance_gate(f, rng, name, hd)
    for by in (-1650.0, -1250.0, -850.0):
        bollard(f, -350.0, by, 0.0)
        bollard(f, 350.0, by, 0.0)

    # lantern posts and festoon lights
    lamp_post(f, -520.0, -1750.0, 0.0)
    lamp_post(f, 520.0, -1750.0, 0.0)
    lamp_post(f, -2600.0, -1400.0, 0.0)
    lamp_post(f, 2600.0, -1400.0, 0.0)
    posts = {}
    for (px, py) in ((-1100.0, 900.0), (1100.0, 900.0), (-1100.0, -600.0), (1100.0, -600.0)):
        posts[(px, py)] = festoon_post(f, px, py)
    for (ax, ay, bx, by) in ((-1100.0, 900.0, 1100.0, 900.0), (-1100.0, -600.0, 1100.0, -600.0),
                            (-1100.0, 900.0, -1100.0, -600.0), (1100.0, 900.0, 1100.0, -600.0)):
        wx0, wy0 = f.world(ax, ay)
        wx1, wy1 = f.world(bx, by)
        festoon(b, wx0, wy0, pz + posts[(ax, ay)], wx1, wy1, pz + posts[(bx, by)])
    f.light("plaza_fest_light", 0.0, 150.0, 340.0, 30.0, 900.0)
    return f


def try_block(b, clear, district, block, idx, rng):
    """Try the block's centre as a plaza site. Returns the plaza centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        log(f"skip {block} ({district}): the {SITE_W / 100:.0f} x {SITE_D / 100:.0f} m site "
            f"and its apron do not fit inside the block")
        return None
    if keepout_rect(cx - gx, cx + gx, cy - gd, cy + gd):
        log(f"skip {block} ({district}): inside the River Walk keep-out")
        return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
    apron_pts = [(cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd), (cx + gx, cy + gd)]
    zs = []
    for (qx, qy) in pts + apron_pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} ({district}): no land (water or nothing under it)")
            return None
        zs.append(z)
    pad_zs = zs[:len(pts)]
    if max(pad_zs) - min(pad_zs) > FLAT_TOL:
        log(f"skip {block} ({district}): ground varies {max(pad_zs) - min(pad_zs):.0f} cm "
            f"over limit {FLAT_TOL:.0f}")
        return None
    gz = max(pad_zs)
    foot = min(zs) - 100.0
    # Block interiors only: streets (asphalt) sit outside OP.block rects, so the site stays off them.
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1700.0,
                          what=f"bubble tea plaza {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    snap_seq = dict(SEQ)
    try:
        build_plaza(local, cx, cy, gz, foot, idx, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        SEQ.clear()
        SEQ.update(snap_seq)
        log(f"plaza FAILED on {block} ({district}), nothing from it kept: {e}\n"
            f"{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1700.0)
    b.merge(local)
    log(f"built {PLAZA_NAMES[idx]} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, "
        f"pad {gz + 13.5:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (district, block, cx, cy)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_PLAZAS:
            break
        try:
            centre = DP.DISTRICTS[district]["centre"]
        except Exception:  # noqa: BLE001
            centre = (0.0, 0.0)
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip {district}: {e}")
            continue

        def _dist(block, _centre=centre):
            x0, x1, y0, y1 = OP.block(block)
            return math.hypot((x0 + x1) / 2.0 - _centre[0], (y0 + y1) / 2.0 - _centre[1])

        for block in sorted(blocks, key=_dist):
            if len(built) >= MAX_PLAZAS:
                break
            rng = random.Random(OP.seed("pbtpx-" + block))
            idx = len(built)
            at = try_block(batch, clear, district, block, idx, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                log(f"{district}: plaza placed on {block} ({len(built)}/{MAX_PLAZAS})")
                break           # one plaza per district: spread them across the city

    batch.flush()
    log(f"plazas built: {len(built)}/{MAX_PLAZAS} " +
        (", ".join(f"{PLAZA_NAMES[i]} ({d} {blk})" for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + f"spots not clear: {clear.skipped}")
    if not built:
        log("ERROR: no plaza built at all (every tried block was blocked, steep or water)")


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
