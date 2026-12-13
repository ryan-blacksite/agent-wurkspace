"""par_zen_gardens: Zen gardens in the estates and the wellness district (SWARM.md job 668).

SWARM.md job table, row 668, word for word:
"| 668 | `par_zen_gardens` | Zen gardens in the estates and the wellness district: raked gravel,
stones, a koi pond with a bridge, a tea house, maples and bamboo | `pzenx_` |
`City/Paradise/ZenGardens` |  | open |"

SWARM.md, "Paradise layer 4 (650-669, Dec 13): add-only", the intro that governs this job, word
for word: "Same rules as 630-649: your own prefix and folder, `city_clear.Clearance` before
every piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing, invented
names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every
earlier job's pieces. ... Every RULES.md pass holds. No final pass."

What it builds (label prefix pzenx_, folder City/Paradise/ZenGardens; existing materials and
engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to four zen (karesansui) gardens, up to two per district, tried in order: the Wellness
  Quarter (ring 2 north, `outskirts_plan` district "wellness") then the Estates (ring 3 north-west,
  district "estates"). A site is a 64 x 44 m walled garden at a block centre, at least 5 m inside
  the block line (so never on asphalt), on dry traced land varying at most 280 cm, fully clear of
  every existing actor (so clear of the tea gardens of job 410 and every district building wherever
  they stand) and clear of the River Walk keep-out. A block that does not fit is skipped whole and
  logged; a district with no fitting block is logged as an error and the next district is tried.
  Only block interiors from `outskirts_plan.py` are tried.
- Each garden turns inward (this is a quiet place to hang out and talk, not a bar): a pale stone
  perimeter wall with a gate and lit entry sign; a dry gravel ocean with concentric raked rings
  round three asymmetric stone islands and straight rake lines between them; moss, ferns and
  cloud-pruned pines; an elliptical koi pond (two-course stone rim, dark floor, still water, koi
  riding just under the surface, lily pads on the surface, a small cascade, a lit stone lantern)
  with a small moss island and an arched stone-slab bridge with stone rails crossing it; a glass
  tea house (stone platform, black posts, lit glass and shoji-paper walls built from perimeter
  bars only, low pitched roof, low tea table with floor cushions, tokonoma scroll alcove, tea
  shelf, a stone water basin with a bamboo spout outside); red and gold maples, bamboo clumps and
  a bamboo screen, stone benches facing the gravel and the pond, and a stepping-stone path from
  the gate over the bridge to the tea house. Repeated parts are instanced (one ISM actor per
  part); point lights cast no shadows and are capped at three per garden, the rest of the night
  glow is emissive. No people, no real brands, no browns on furniture.

Run in the live editor (PC session only, after the ring 2 / ring 3 districts 118 and 193):
    py "Scripts/par_zen_gardens.py"
Log: par_zen_gardens.txt next to this script. Safe to re-run: it loads every material first (so a
missing asset stops the run before anything is destroyed), then destroys every pzenx_ actor and
rebuilds the same gardens on the same blocks.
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

P = "pzenx_"
FOLDER = "City/Paradise/ZenGardens"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. Every path verified under unreal/Content/ on this branch.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "gravel": [BAY + "M_Bay_Sand"],
    "rakeline": [SF + "M_SF_Concrete"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stonedark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Black"],
    "palestone": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White"],
    "paper": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", RB + "M_RB_Glass"],
    "water": [PLZ + "M_PLZ_Water", BAY + "M_Bay_Water"],
    "jet": [PLZ + "M_PLZ_Jet", PLZ + "M_PLZ_Glow"],
    "foam": [PLZ + "M_PLZ_White"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "glow": [SG + "M_SGN_GlowWarm"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "moss": [PD + "MI_ParkX_Grass"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "pine": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_b", PD + "MI_ParkX_Leaf_shrub_c"],
    "maple": [LX + "M_Lifex_FlowerRed", PD + "M_ParkX_Bloom"],
    "maplegold": [LX + "M_Lifex_FlowerGold", LX + "M_Lifex_Bloom"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flowerwhite": [LX + "M_Lifex_FlowerWhite"],
    "bark": [PD + "M_ParkX_Bark", PLZ + "M_PLZ_Trunk"],
    "bamboo": [PD + "MI_ParkX_Leaf_lime", PD + "MI_ParkX_Leaf_plane"],
    "tatami": [LX + "M_Lifex_UmbCream"],
    "cushion_sage": [LX + "M_Lifex_UmbSage"],
    "cushion_navy": [LX + "M_Lifex_UmbNavy"],
    "cushion_cream": [LX + "M_Lifex_UmbCream"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

GARDEN_NAMES = ["STONE SEA GARDEN", "QUIET MAPLE GARDEN", "MOON PONDS GARDEN", "PINE SHADE GARDEN"]
TEA_NAMES = ["STILL WATER TEA HOUSE", "MAPLE SHADE TEA HOUSE", "RIVER STONE TEA HOUSE",
             "CEDAR SHADE TEA HOUSE"]
# (district, gardens wanted): wellness is ring 2 (job 118), estates is ring 3 (job 193).
PLAN = [("wellness", 2), ("estates", 2)]
SITE_W, SITE_D = 6400.0, 4400.0     # one garden's walled site, 64 x 44 m
FLAT_TOL = 280.0                    # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_LIGHTS = 12                     # three shadowless point lights per garden, four gardens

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
    """Existing materials only. A key with nothing loadable stops the run before anything is
    destroyed (RULES.md checklist item 8)."""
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
    log(f"materials: {len(M)} existing materials loaded, none created")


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


NO_SHADOW = ("glow", "bulb", "glass", "jet", "foam", "line", "bloom", "flower", "maple", "paper")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A garden builds into its own Batch, merged only
    when the whole garden succeeds.

    NOTE: box/cyl/ell take centre positions and full sizes (engine-centred 100 cm shapes),
    while Frame.box/boxc take bottom/top heights above the frame. They must not be mixed up.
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
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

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


# ------------------------------------------------------------------ garden layout (local cm, site 6400 x 4400)
# Dry gravel ocean, west-north; koi pond, south-west; tea house, north-east; path gate -> bridge -> tea house.
OCEAN_X0, OCEAN_X1, OCEAN_Y0, OCEAN_Y1 = -2800.0, 600.0, -650.0, 1550.0
# (centre x, centre y, ring ellipse rx, ring ellipse ry) for the three stone islands
ISLANDS = [(-1900.0, 850.0, 620.0, 420.0), (-350.0, 950.0, 470.0, 330.0), (-600.0, -150.0, 560.0, 380.0)]
POND_CX, POND_CY, POND_RX, POND_RY = -1750.0, -1450.0, 950.0, 500.0
ISLE_CX, ISLE_CY = -2250.0, -1450.0
BRIDGE_X = -1250.0
BRIDGE_Y0, BRIDGE_Y1 = -1980.0, -800.0
TEA_CX, TEA_CY = 1750.0, 1050.0
TEA_W, TEA_D = 950.0, 620.0


# ------------------------------------------------------------------ small parts
def boulder(f, rng, lx, ly, z0, s):
    """A half-buried irregular rock."""
    f.ell("boulder", rng.choice(("stone", "stonedark", "stone")), lx, ly, z0 + s * 0.28,
          s * rng.uniform(0.85, 1.2), s * rng.uniform(0.7, 1.05), s * rng.uniform(0.42, 0.62),
          yaw=rng.uniform(0.0, 360.0))
    bump("boulders")


def stone_lantern(f, rng, lx, ly, z0, s=1.0, lit=True):
    """A Japanese stone lantern (toro): base, stem, firebox with warm panes, cap and jewel."""
    f.cyl("toro_base", "stone", lx, ly, z0, z0 + 22.0 * s, 30.0 * s)
    f.cyl("toro_stem", "stone", lx, ly, z0 + 20.0 * s, z0 + 92.0 * s, 12.0 * s)
    f.box("toro_box", "stone", lx, ly, z0 + 92.0 * s, z0 + 132.0 * s, 44.0 * s, 44.0 * s)
    if lit:
        for dx, dy in ((22.5 * s, 0.0), (-22.5 * s, 0.0), (0.0, 22.5 * s), (0.0, -22.5 * s)):
            if dx:
                f.box("toro_pane", "lantern", lx + dx, ly + dy, z0 + 100.0 * s, z0 + 124.0 * s,
                      3.0, 20.0 * s)
            else:
                f.box("toro_pane", "lantern", lx + dx, ly + dy, z0 + 100.0 * s, z0 + 124.0 * s,
                      20.0 * s, 3.0)
        # panes sit just proud of the firebox faces (box is 44 wide, panes at +-22.5)
        f.ell("toro_glow", "bulb", lx, ly, z0 + 112.0 * s, 8.0 * s, 8.0 * s, 8.0 * s)
    f.box("toro_cap", "stonedark", lx, ly, z0 + 132.0 * s, z0 + 150.0 * s, 64.0 * s, 64.0 * s)
    f.ell("toro_jewel", "stone", lx, ly, z0 + 158.0 * s, 8.0 * s, 8.0 * s, 10.0 * s)
    bump("stone lanterns")


def niwaki(f, rng, lx, ly, z0, s=1.0):
    """A cloud-pruned pine: a main trunk, one side trunk and layered foliage pads."""
    a = rng.uniform(0.0, 360.0)
    f.cyl("pine_trunk", "bark", lx, ly, z0 - 6.0, z0 + 165.0 * s, 15.0 * s)
    ox, oy = rel(0.0, 0.0, a, 38.0 * s, 0.0)
    f.cyl("pine_side", "bark", lx + ox, ly + oy, z0 + 60.0 * s, z0 + 195.0 * s, 8.0 * s)
    pads = [(0.0, 0.0, 225.0, 95.0, 80.0), (80.0, 30.0, 200.0, 68.0, 56.0),
            (-62.0, -28.0, 185.0, 60.0, 50.0), (20.0, -58.0, 160.0, 52.0, 44.0)]
    for dx, dy, hz, rx, ry in pads:
        px, py = rel(0.0, 0.0, a, dx * s, dy * s)
        yaw = rng.uniform(0.0, 360.0)
        f.ell("pine_pad", "pine", lx + px, ly + py, z0 + hz * s, rx * s, ry * s, 15.0 * s, yaw=yaw)
        f.ell("pine_pad_top", "leaf2", lx + px, ly + py, z0 + (hz + 11.0) * s,
              rx * 0.68 * s, ry * 0.68 * s, 9.0 * s, yaw=yaw)
    bump("pines")


def maple(f, rng, lx, ly, z0, s=1.0, autumn="maple"):
    """A Japanese maple: slim dark trunks and layered red, gold and green foliage."""
    a = rng.uniform(0.0, 360.0)
    f.cyl("maple_trunk", "bark", lx, ly, z0 - 4.0, z0 + 200.0 * s, 10.0 * s)
    for (dx, dy) in ((28.0, 12.0), (-24.0, -16.0)):
        px, py = rel(0.0, 0.0, a, dx * s, dy * s)
        f.cyl("maple_limb", "bark", lx + px, ly + py, z0 + 130.0 * s, z0 + 235.0 * s, 5.5 * s)
    blobs = [(0.0, 0.0, 275.0, 115.0), (75.0, 40.0, 232.0, 72.0),
             (-70.0, -32.0, 238.0, 68.0), (8.0, -66.0, 212.0, 56.0)]
    for dx, dy, hz, r in blobs:
        px, py = rel(0.0, 0.0, a, dx * s, dy * s)
        f.ell("maple_leaf", rng.choice((autumn, autumn, "maplegold", "leaf2")),
              lx + px, ly + py, z0 + hz * s, r * s, r * 0.85 * s, r * 0.5 * s,
              yaw=rng.uniform(0.0, 360.0))
    for _ in range(10):      # fallen leaves on the moss or gravel below
        ang = rng.uniform(0.0, 360.0)
        rr = rng.uniform(60.0, 190.0) * s
        f.ell("fallen_leaf", rng.choice(("maple", "maplegold")),
              lx + math.cos(math.radians(ang)) * rr, ly + math.sin(math.radians(ang)) * rr, z0 + 3.0,
              rng.uniform(5.0, 9.0), rng.uniform(5.0, 9.0), 1.6)
    bump("maples")


def bamboo_clump(f, rng, lx, ly, z0, s=1.0, n=7):
    """A bamboo clump: thin green canes with small leaf tops."""
    for _ in range(n):
        a = rng.uniform(0.0, 360.0)
        dx, dy = rel(0.0, 0.0, a, rng.uniform(0.0, 42.0) * s, 0.0)
        h = rng.uniform(230.0, 390.0) * s
        f.cyl("bamboo_cane", "bamboo", lx + dx, ly + dy, z0 - 3.0, z0 + h, rng.uniform(2.2, 3.4))
        f.ell("bamboo_top", "bamboo", lx + dx, ly + dy, z0 + h - 12.0, rng.uniform(18.0, 28.0),
              rng.uniform(18.0, 28.0), rng.uniform(12.0, 18.0), yaw=a)
    bump("bamboo clumps")


def shrub_cluster(f, rng, lx, ly, z0, s=1.0):
    """A clipped shrub as three overlapping flattened masses, never one smooth ball."""
    for (dx, dy, r) in ((0.0, 0.0, 46.0), (38.0, 14.0, 34.0), (-34.0, -10.0, 30.0)):
        px, py = rel(0.0, 0.0, rng.uniform(0.0, 360.0), dx * s, dy * s)
        f.ell("shrub", rng.choice(("shrub", "pine", "leaf2")), lx + px, ly + py,
              z0 + r * 0.45 * s, r * s, r * 0.85 * s, r * 0.55 * s, yaw=rng.uniform(0.0, 360.0))
    bump("shrubs")


def moss_mound(f, rng, lx, ly, z0, s=1.0):
    f.ell("moss", "moss", lx, ly, z0 + 2.0, rng.uniform(42.0, 85.0) * s,
          rng.uniform(36.0, 72.0) * s, rng.uniform(7.0, 13.0) * s, yaw=rng.uniform(0.0, 360.0))
    bump("moss mounds")


def fern_clump(f, rng, lx, ly, z0, s=1.0):
    for _ in range(4):
        a = rng.uniform(0.0, 360.0)
        dx, dy = rel(0.0, 0.0, a, rng.uniform(0.0, 22.0) * s, 0.0)
        f.ell("fern", rng.choice(("leaf", "leaf2", "pine")), lx + dx, ly + dy,
              z0 + rng.uniform(10.0, 22.0) * s, rng.uniform(16.0, 27.0) * s,
              rng.uniform(16.0, 27.0) * s, rng.uniform(8.0, 13.0) * s, yaw=a)
    bump("ferns")


def stone_bench(f, lx, ly, z0, yaw):
    """A stone garden bench facing local +x of its turn: two supports and a slab seat."""
    bf = f.sub(lx, ly, yaw, z=z0)
    for sy in (-70.0, 70.0):
        bf.box("bench_leg", "stonedark", 0.0, sy, 0.0, 42.0, 40.0, 30.0)
    bf.box("bench_seat", "palestone", 0.0, 0.0, 42.0, 54.0, 60.0, 190.0)
    bump("benches")


def in_ellipse(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1.0


# ------------------------------------------------------------------ garden pieces
def build_platform(f, cx, cy, pz, foot, hw, hd):
    """The garden's stone-edged terrace: a body from below grade, grass skin on top.
    pz is the finished walking surface; the body top butts the grass underside at pz-2."""
    f.b.box("terrace_body", "stone", cx, cy, (foot + pz - 2.0) / 2.0, 2 * hw, 2 * hd, pz - 2.0 - foot)
    f.b.box("terrace_grass", "grass", cx, cy, pz - 1.0, 2 * hw, 2 * hd, 2.0)
    # stone kerb ring on the terrace edge (the south run leaves the gate gap x -250..250)
    for (lx, ly, sx, sy) in ((0.0, hd - 15.0, 2 * hw, 30.0),
                             (-hw + 15.0, 0.0, 30.0, 2 * hd - 60.0),
                             (hw - 15.0, 0.0, 30.0, 2 * hd - 60.0)):
        f.b.box("kerb", "kerb", cx + lx, cy + ly, pz + 11.0, sx, sy, 22.0)
    f.b.box("kerb_s_w", "kerb", cx + (-hw - 250.0) / 2.0, cy - hd + 15.0, pz + 11.0,
            hw - 250.0, 30.0, 22.0)
    f.b.box("kerb_s_e", "kerb", cx + (250.0 + hw) / 2.0, cy - hd + 15.0, pz + 11.0,
            hw - 250.0, 30.0, 22.0)
    return pz


def build_wall_gate(f, rng, cx, cy, pz, hw, hd, name):
    """The pale stone garden wall with a dark cap, corner pillars, and the entry gate."""
    wx0, wx1, wy0, wy1 = cx - hw + 60.0, cx + hw - 60.0, cy - hd + 60.0, cy + hd - 60.0
    for (x0, y0, x1, y1) in ((wx0, wy1 - 40.0, wx1, wy1), (wx0, wy0, wx0 + 40.0, wy1),
                             (wx1 - 40.0, wy0, wx1, wy1)):
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        if y1 - y0 < x1 - x0:
            capx, capy = (x1 - x0) + 8.0, y1 - y0
        else:
            capx, capy = x1 - x0, (y1 - y0) + 8.0
        f.b.box("wall", "palestone", mx, my, pz + 60.0, x1 - x0, y1 - y0, 120.0)
        f.b.box("wall_cap", "stonedark", mx, my, pz + 127.0, capx, capy, 14.0)
    # south wall in two runs, leaving the gate gap x -250..250
    my = wy0 + 20.0
    for gx0, gx1 in ((wx0, cx - 250.0), (cx + 250.0, wx1)):
        gx = (gx0 + gx1) / 2.0
        f.b.box("wall", "palestone", gx, my, pz + 60.0, gx1 - gx0, 40.0, 120.0)
        f.b.box("wall_cap", "stonedark", gx, my, pz + 127.0, gx1 - gx0 + 8.0, 52.0, 14.0)
    for (pxx, pyy) in ((wx0 + 20.0, wy0 + 20.0), (wx1 - 20.0, wy0 + 20.0),
                       (wx0 + 20.0, wy1 - 20.0), (wx1 - 20.0, wy1 - 20.0)):
        f.b.box("wall_pillar", "stone", pxx, pyy, pz + 75.0, 72.0, 72.0, 150.0)
        f.b.box("wall_pillar_cap", "stonedark", pxx, pyy, pz + 158.0, 90.0, 90.0, 16.0)
    # gate pillars and beam over the gap, sign facing the arriving visitor (south)
    for gx in (cx - 250.0, cx + 250.0):
        f.b.box("gate_pillar", "stone", gx, wy0 + 20.0, pz + 130.0, 56.0, 56.0, 260.0)
        f.b.box("gate_cap", "stonedark", gx, wy0 + 20.0, pz + 269.0, 76.0, 76.0, 18.0)
        stone_lantern(f, rng, gx, wy0 + 130.0, pz, 0.8)
    f.b.box("gate_beam", "darkmetal", cx, wy0 + 20.0, pz + 268.0, 560.0, 20.0, 20.0)
    f.b.box("gate_sign", "black", cx, wy0 + 20.0, pz + 201.0, 340.0, 10.0, 52.0)
    f.b.text("gate_name", name, cx, wy0 + 12.0, pz + 201.0, -90.0, 27.0, (255, 244, 224))
    f.b.box("gate_step", "stone", cx, wy0 + 20.0, pz + 2.5, 520.0, 140.0, 5.0)
    bump("gates")


def rock_island(f, rng, cx, cy, pz, rocks):
    """One gravel-island rock group: tall standing stones with smaller leaning stones."""
    for (dx, dy, rx, ry, rz) in rocks:
        yaw = rng.uniform(0.0, 360.0)
        f.b.ell("island_rock", rng.choice(("stone", "stonedark", "stone")), cx + dx, cy + dy,
                pz + 8.0 + rz * 0.42, rx, ry, rz, yaw=yaw)
        bump("island rocks")


def build_gravel(f, rng, cx, cy, pz):
    """The dry gravel ocean: concentric raked rings round three stone islands, straight
    rake lines between them, a dark stone edging round the panel."""
    gx, gy = (OCEAN_X0 + OCEAN_X1) / 2.0, (OCEAN_Y0 + OCEAN_Y1) / 2.0
    gw, gd = OCEAN_X1 - OCEAN_X0, OCEAN_Y1 - OCEAN_Y0
    f.b.box("gravel_bed", "gravel", cx + gx, cy + gy, pz + 4.0, gw, gd, 8.0)
    gt = pz + 8.0
    # dark edging strips; north/south run full width, east/west butt between them
    f.b.box("ocean_edge_n", "stonedark", cx + gx, cy + OCEAN_Y1 - 14.0, gt + 6.0, gw, 28.0, 12.0)
    f.b.box("ocean_edge_s", "stonedark", cx + gx, cy + OCEAN_Y0 + 14.0, gt + 6.0, gw, 28.0, 12.0)
    f.b.box("ocean_edge_w", "stonedark", cx + OCEAN_X0 + 14.0, cy + gy, gt + 6.0, 28.0, gd - 56.0, 12.0)
    f.b.box("ocean_edge_e", "stonedark", cx + OCEAN_X1 - 14.0, cy + gy, gt + 6.0, 28.0, gd - 56.0, 12.0)
    factors = (0.30, 0.42, 0.54, 0.66, 0.78, 0.90, 1.00)
    for (ix, iy, irx, iry) in ISLANDS:
        for fac in factors:
            rx, ry = irx * fac, iry * fac
            n = max(14, int(2.0 * math.pi * (rx + ry) / 2.0 / 30.0))
            for k in range(n):
                a0 = 2.0 * math.pi * k / n
                a1 = 2.0 * math.pi * (k + 1) / n
                x0, y0 = ix + rx * math.cos(a0), iy + ry * math.sin(a0)
                x1, y1 = ix + rx * math.cos(a1), iy + ry * math.sin(a1)
                x, y = (x0 + x1) / 2.0, (y0 + y1) / 2.0
                if not (OCEAN_X0 + 45.0 < x < OCEAN_X1 - 45.0 and OCEAN_Y0 + 45.0 < y < OCEAN_Y1 - 45.0):
                    continue
                yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
                seg = math.hypot(x1 - x0, y1 - y0) + 2.0
                f.b.box("rake_ring", "rakeline", cx + x, cy + y, gt + 0.6, seg, 5.0, 1.2, yaw=yaw)
                bump("rake rings")
    # straight rake lines along x every 60 cm, broken where they would meet an island's rings
    y = OCEAN_Y0 + 70.0
    while y <= OCEAN_Y1 - 60.0:
        run0 = None
        x = OCEAN_X0 + 50.0
        while x <= OCEAN_X1 - 50.0:
            inside = any(in_ellipse(x, y, ix, iy, irx + 95.0, iry + 95.0) for (ix, iy, irx, iry) in ISLANDS)
            if inside:
                if run0 is not None and x - run0 >= 70.0:
                    f.b.box("rake_line", "rakeline", cx + (run0 + x) / 2.0, cy + y, gt + 0.6,
                            x - run0, 4.0, 1.2)
                    bump("rake lines")
                run0 = None
            elif run0 is None:
                run0 = x
            x += 20.0
        if run0 is not None and OCEAN_X1 - 50.0 - run0 >= 70.0:
            run1 = OCEAN_X1 - 50.0
            f.b.box("rake_line", "rakeline", cx + (run0 + run1) / 2.0, cy + y, gt + 0.6,
                    run1 - run0, 4.0, 1.2)
            bump("rake lines")
        y += 60.0
    rock_island(f, rng, cx - 1900.0, cy + 850.0, pz,
                [(0.0, 0.0, 95.0, 70.0, 150.0), (-120.0, -60.0, 62.0, 48.0, 92.0), (105.0, 55.0, 55.0, 42.0, 78.0)])
    rock_island(f, rng, cx - 350.0, cy + 950.0, pz,
                [(0.0, 0.0, 70.0, 52.0, 105.0), (85.0, -45.0, 48.0, 38.0, 66.0)])
    rock_island(f, rng, cx - 600.0, cy - 150.0, pz,
                [(0.0, 0.0, 82.0, 60.0, 120.0), (-95.0, 40.0, 52.0, 40.0, 72.0)])
    for (bx, by, s) in ((-1900.0, 850.0), (-350.0, 950.0), (-600.0, -150.0)):
        moss_mound(f, rng, cx + bx + 150.0, cy + by - 120.0, gt, 0.9)
    bump("gravel oceans")


def build_pond(f, rng, cx, cy, pz):
    """The koi pond: two-course elliptical stone rim, dark floor, still water, koi just under
    the surface, lily pads on it, a moss island, a small cascade and a lit stone lantern."""
    px, py = cx + POND_CX, cy + POND_CY
    pf = Frame(f.b, px, py, pz, 0.0)
    n = 30
    ring = [(math.cos(2.0 * math.pi * k / n) * POND_RX,
             math.sin(2.0 * math.pi * k / n) * POND_RY) for k in range(n)]
    for k in range(n):
        x0, y0 = ring[k]
        x1, y1 = ring[(k + 1) % n]
        x, y = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        seg = math.hypot(x1 - x0, y1 - y0) + 2.0
        lift = (k % 3) * 0.5        # cap courses staggered 0.5 cm so neighbouring stones never z-fight
        pf.boxc("pond_rim", "stone", x, y, 4.0 + lift, seg, 62.0, 34.0, yaw=yaw)
    for k in range(n):
        x0, y0 = ring[k]
        x1, y1 = ring[(k + 1) % n]
        x, y = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        seg = math.hypot(x1 - x0, y1 - y0) + 2.0
        lift = ((k + 1) % 3) * 0.5
        pf.boxc("pond_cap", "palestone", x, y, 24.0 + lift, seg, 74.0, 12.0, yaw=yaw)
    pf.ell("pond_floor", "stonedark", 0.0, 0.0, 2.0, POND_RX - 30.0, POND_RY - 30.0, 4.0)
    pf.ell("pond_water", "water", 0.0, 0.0, 14.0, POND_RX - 40.0, POND_RY - 40.0, 2.5)   # top z +16.5
    # moss island in the west lobe, its top clear of the water
    pf.ell("pond_island", "moss", ISLE_CX - POND_CX, ISLE_CY - POND_CY, 10.0, 260.0, 150.0, 18.0)
    niwaki(pf, rng, ISLE_CX - POND_CX, ISLE_CY - POND_CY, 24.0, 0.55)
    for _ in range(10):     # koi riding just under the surface, tails astern
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.62)
        kx = math.cos(math.radians(a)) * (POND_RX - 140.0) * rr
        ky = math.sin(math.radians(a)) * (POND_RY - 110.0) * rr
        if in_ellipse(kx, ky, ISLE_CX - POND_CX, ISLE_CY - POND_CY, 300.0, 190.0):
            continue
        mk = rng.choice(("flowerwhite", "maple", "maplegold"))
        pf.ell("koi", mk, kx, ky, 14.8, rng.uniform(11.0, 15.0), rng.uniform(4.0, 5.5), 1.8, yaw=a)
        tx, ty = rel(kx, ky, a + 180.0, 11.0, 0.0)
        pf.ell("koi_tail", mk, tx, ty, 14.8, 6.0, 3.0, 1.5, yaw=a)
    for _ in range(7):      # lily pads standing on the water surface (top z +16.5)
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.25, 0.7)
        lx = math.cos(math.radians(a)) * (POND_RX - 130.0) * rr
        ly = math.sin(math.radians(a)) * (POND_RY - 100.0) * rr
        if in_ellipse(lx, ly, ISLE_CX - POND_CX, ISLE_CY - POND_CY, 300.0, 190.0):
            continue
        pf.cyl("lily", "leaf2", lx, ly, 16.7, 17.9, rng.uniform(10.0, 20.0))
        if rng.random() < 0.4:
            pf.ell("lotus", "flowerwhite", lx + 4.0, ly + 2.0, 21.0, 5.0, 5.0, 4.0)
    # cascade at the west shore: stacked stones, a falling sheet and foam on the water
    for (bx, by, bz, s) in ((-POND_RX - 40.0, -60.0, 0.0, 70.0), (-POND_RX - 70.0, 40.0, 30.0, 60.0),
                            (-POND_RX - 50.0, 0.0, 70.0, 55.0)):
        boulder(pf, rng, bx, by, bz, s)
    pf.box("fall_sheet", "water", -POND_RX + 30.0, 0.0, 16.0, 96.0, 3.0, 46.0)
    pf.box("fall_streak", "jet", -POND_RX + 33.0, 0.0, 24.0, 88.0, 2.0, 14.0)
    for _ in range(6):
        pf.ell("foam", "foam", -POND_RX + rng.uniform(25.0, 60.0), rng.uniform(-28.0, 28.0),
               18.5 + rng.uniform(0.0, 3.0), rng.uniform(6.0, 13.0), rng.uniform(6.0, 11.0), 2.8)
    stone_lantern(pf, rng, POND_RX + 95.0, -180.0, 0.0, 1.0)   # on the pond's east bank
    pf.light("pond_glow", 0.0, 0.0, 70.0, 240.0, 900.0, (190, 225, 255))
    bump("koi ponds")


def build_bridge(f, rng, cx, cy, pz):
    """The arched stone-slab bridge over the pond's east lobe: nine slabs on an arc,
    under-beams, stone rail posts and sloped rails, stone abutments on both banks."""
    bx = cx + BRIDGE_X
    span = BRIDGE_Y1 - BRIDGE_Y0
    rise_max = 48.0

    def rise(t):
        return rise_max * math.sin(math.pi * t)

    slabs = 9
    nodes = [(BRIDGE_Y0 + span * k / (slabs - 1), rise(k / (slabs - 1))) for k in range(slabs)]
    for k in range(slabs):
        py, rz = nodes[k]
        if 0 < k < slabs - 1:
            seg = math.hypot(nodes[k + 1][0] - nodes[k][0], nodes[k + 1][1] - nodes[k][1])
            slope = math.degrees(math.atan2(nodes[k + 1][1] - nodes[k - 1][1],
                                            nodes[k + 1][0] - nodes[k - 1][0]))
        elif k == 0:
            seg = math.hypot(nodes[1][0] - nodes[0][0], nodes[1][1] - nodes[0][1])
            slope = math.degrees(math.atan2(nodes[1][1] - nodes[0][1], nodes[1][0] - nodes[0][0]))
        else:
            seg = math.hypot(nodes[k][0] - nodes[k - 1][0], nodes[k][1] - nodes[k - 1][1])
            slope = math.degrees(math.atan2(nodes[k][1] - nodes[k - 1][1], nodes[k][0] - nodes[k - 1][0]))
        # slabs run along y and rise along y: that tilt is a roll (about x), never a yaw
        f.b.box("bridge_slab", "palestone", bx, cy + py, pz + 14.0 + rz, 180.0, seg + 1.0, 10.0,
                yaw=0.0, pitch=0.0, roll=slope)
        for sx in (-60.0, 60.0):    # under-beams follow the arc just below the slabs
            f.b.box("bridge_beam", "stonedark", bx + sx, cy + py, pz + 4.0 + rz, 14.0, seg + 1.0, 8.0,
                    yaw=0.0, pitch=0.0, roll=slope)
    for sy in (-1.0, 1.0):
        ry = bx + sy * 80.0         # rails stand on the slab edges, never in the water
        posts = [0.0, 0.25, 0.5, 0.75, 1.0]
        for t in posts:
            py = BRIDGE_Y0 + span * t
            f.b.box("bridge_post", "stonedark", ry, cy + py, pz + 49.0 + rise(t), 11.0, 11.0, 62.0)
            f.b.box("bridge_post_cap", "palestone", ry, cy + py, pz + 83.0 + rise(t), 17.0, 17.0, 6.0)
        for k in range(len(posts) - 1):
            ta, tb = posts[k], posts[k + 1]
            ay, byy = BRIDGE_Y0 + span * ta, BRIDGE_Y0 + span * tb
            az, bz = pz + 72.0 + rise(ta), pz + 72.0 + rise(tb)
            seg = math.hypot(byy - ay, bz - az) or 1.0
            rail_roll = math.degrees(math.atan2(bz - az, byy - ay))
            f.b.box("bridge_rail", "stonedark", ry, cy + (ay + byy) / 2.0, (az + bz) / 2.0, 8.0, seg,
                    8.0, yaw=0.0, pitch=0.0, roll=rail_roll)
    # abutments stay inside the garden: the south one on the bank between wall and water,
    # the north one raised to meet the underside of the descending last slab
    f.b.box("bridge_abut_s", "stone", bx, cy + BRIDGE_Y0 - 60.0, pz + 8.0, 230.0, 100.0, 16.0)
    f.b.box("bridge_abut_n", "stone", bx, cy + BRIDGE_Y1 + 40.0, pz + 22.0, 230.0, 100.0, 44.0)
    bump("bridges")


def build_tea_house(f, rng, cx, cy, pz, tea_name):
    """The glass tea house: stone platform, black posts, glass and shoji-paper walls of
    perimeter bars only, a low pitched roof, floor-cushion tea setting, tokonoma alcove,
    and a bamboo-spouted stone basin outside the south deck."""
    px, py = cx + TEA_CX, cy + TEA_CY
    hw, hd = TEA_W / 2.0, TEA_D / 2.0
    pf = Frame(f.b, px, py, pz, 0.0)
    pf.box("tea_platform", "stone", 0.0, 0.0, -20.0, 6.0, TEA_W + 240.0, TEA_D + 240.0)
    pf.box("tea_floor", "tatami", 0.0, 0.0, 6.0, 10.0, TEA_W + 40.0, TEA_D + 40.0)
    ft = 10.0
    # engawa deck to the south, laid 3 cm proud of the platform so no two tops share a height
    pf.box("tea_deck", "pave", 0.0, -(hd + 120.0), -2.0, 9.0, TEA_W - 60.0, 200.0)
    for sx in (-170.0, 170.0):
        pf.box("tea_deck_stool", "stonedark", sx, -(hd + 120.0), 9.0, 53.0, 46.0, 44.0)
    # corner and mid-span posts; glass and paper sit between perimeter bars, never behind solid panels
    post_xs = (-hw, -hw / 2.0, 0.0, hw / 2.0, hw)
    for gx in post_xs:
        for gy in (-hd, hd):
            pf.box("tea_post", "black", gx, gy, ft, ft + 252.0, 16.0, 16.0)
    for gy in (-hd, hd):
        pf.box("tea_sill", "darkmetal", 0.0, gy, ft, ft + 10.0, TEA_W, 8.0)
        pf.box("tea_head", "darkmetal", 0.0, gy, ft + 242.0, ft + 252.0, TEA_W, 8.0)
        pf.box("tea_rail_low", "darkmetal", 0.0, gy, ft + 85.0, ft + 91.0, TEA_W, 6.0)
        x = -hw + 60.0
        while x < hw - 30.0:
            if not (gy < 0 and abs(x) < 110.0):   # never bar the open south entry bay
                pf.box("tea_mullion", "darkmetal", x, gy, ft + 91.0, ft + 242.0, 6.0, 6.0)
            x += 119.0
        if gy < 0:
            # south face: glass in two runs either side of the open entry bay
            for gx0, gx1 in ((-hw + 4.0, -85.0), (85.0, hw - 4.0)):
                pf.box("tea_glass_s", "glass", (gx0 + gx1) / 2.0, gy + 2.0, ft + 91.0, ft + 242.0,
                       gx1 - gx0, 2.0)
                pf.box("tea_glass_s_low", "glass", (gx0 + gx1) / 2.0, gy + 2.0, ft + 10.0, ft + 85.0,
                       gx1 - gx0, 2.0)
            pf.box("tea_glass_transom", "glass", 0.0, gy + 2.0, ft + 200.0, ft + 242.0, 170.0, 2.0)
        else:
            pf.box("tea_glass_n", "glass", 0.0, gy - 2.0, ft + 91.0, ft + 242.0, TEA_W - 8.0, 2.0)
            pf.box("tea_glass_n_low", "glass", 0.0, gy - 2.0, ft + 10.0, ft + 85.0, TEA_W - 8.0, 2.0)
    for gx in (-hw, hw):
        pf.box("tea_sill_e", "darkmetal", gx, 0.0, ft + 85.0, ft + 91.0, 8.0, TEA_D)
        pf.box("tea_head_e", "darkmetal", gx, 0.0, ft + 242.0, ft + 252.0, 8.0, TEA_D)
        pf.box("tea_mid_e", "darkmetal", gx, 0.0, ft + 160.0, ft + 166.0, 8.0, TEA_D)
        pf.box("tea_post_e", "black", gx, 0.0, ft, ft + 252.0, 16.0, 16.0)
        if gx < 0:
            # west face looks over the garden: full glass
            pf.box("tea_glass_w", "glass", gx + 2.0, 0.0, ft + 91.0, ft + 242.0, 2.0, TEA_D - 8.0)
            pf.box("tea_glass_w_low", "glass", gx + 2.0, 0.0, ft + 10.0, ft + 85.0, 2.0, TEA_D - 8.0)
        else:
            # east face: shoji paper panels in a slim dark grid
            for gy0, gy1 in ((-hd + 4.0, -8.0), (8.0, hd - 4.0)):
                pf.box("tea_shoji_e", "paper", gx - 2.0, (gy0 + gy1) / 2.0, ft + 91.0, ft + 242.0,
                       2.0, gy1 - gy0)
            pf.box("tea_shoji_e_low", "paper", gx - 2.0, 0.0, ft + 10.0, ft + 85.0, 2.0, TEA_D - 8.0)
    # low pitched roof: two slabs meeting at an east-west ridge, stepped gable infills, ridge beam
    eave_z, ridge_z = ft + 252.0, ft + 337.0
    roof_run = hd + 150.0
    slope_len = math.hypot(roof_run, ridge_z - eave_z)
    tilt = math.degrees(math.atan2(ridge_z - eave_z, roof_run))
    for side in (-1.0, 1.0):
        # south slab rises toward +y (roll +tilt), north slab rises toward -y (roll -tilt):
        # roll = -side * tilt gives exactly that for side -1 (south) and +1 (north)
        pf.boxc("tea_roof", "concrete", 0.0, side * roof_run / 2.0, (eave_z + ridge_z) / 2.0,
                TEA_W + 300.0, slope_len + 30.0, 10.0, roll=-side * tilt)
        pf.box("tea_fascia", "black", 0.0, side * (roof_run - 4.0), eave_z - 26.0, eave_z + 2.0,
               TEA_W + 280.0, 10.0)
    pf.box("tea_ridge", "black", 0.0, 0.0, ridge_z - 4.0, ridge_z + 12.0, TEA_W + 310.0, 36.0)
    for gx in (-hw, hw):    # stepped gable infill under the ridge, set back behind the eaves
        pf.box("tea_gable", "white", gx, 0.0, ft + 252.0, ft + 284.0, 10.0, 616.0)
        pf.box("tea_gable", "white", gx, 0.0, ft + 284.0, ft + 309.0, 10.0, 380.0)
        pf.box("tea_gable", "white", gx, 0.0, ft + 309.0, ft + 331.0, 10.0, 190.0)
    f.b.box("tea_glowstrip", "glow", px, py - hd + 4.0, pz + ft + 238.0, TEA_W - 80.0, 3.0, 4.0)
    # low tea table with floor cushions, pot and cups
    pf.box("tea_table_leg", "black", -40.0, -30.0, ft, ft + 32.0, 120.0, 12.0)
    pf.box("tea_table_leg", "black", 40.0, -30.0, ft, ft + 32.0, 120.0, 12.0)
    pf.box("tea_table_top", "stonedark", 0.0, -30.0, ft + 32.0, ft + 38.0, 210.0, 105.0)
    pf.cyl("tea_pot", "black", -35.0, -30.0, ft + 38.0, ft + 54.0, 8.0)
    pf.cyl("tea_cup_a", "white", 30.0, -48.0, ft + 38.0, ft + 45.0, 4.5)
    pf.cyl("tea_cup_b", "white", 30.0, -12.0, ft + 38.0, ft + 45.0, 4.5)
    for i, (ox, oy) in enumerate(((-130.0, -30.0), (130.0, -30.0), (0.0, -105.0), (0.0, 58.0))):
        pf.box("cushion", ("cushion_sage", "cushion_navy", "cushion_cream")[i % 3],
               ox, oy, ft, ft + 12.0, 55.0, 55.0)
    # tokonoma alcove in the north-east corner: dark back, hanging scroll, vase
    pf.box("toko_back", "black", hw - 96.0, hd - 30.0, ft, ft + 170.0, 150.0, 10.0)
    pf.box("toko_scroll", "paper", hw - 96.0, hd - 38.0, ft + 40.0, ft + 160.0, 62.0, 3.0)
    pf.box("toko_roller", "darkmetal", hw - 96.0, hd - 38.0, ft + 34.0, ft + 40.0, 68.0, 4.0)
    pf.box("toko_shelf", "darkmetal", hw - 96.0, hd - 70.0, ft, ft + 10.0, 170.0, 70.0)
    pf.ell("toko_vase", "stonedark", hw - 110.0, hd - 70.0, ft + 22.0, 12.0, 12.0, 13.0)
    pf.cyl("toko_branch", "bark", hw - 110.0, hd - 70.0, ft + 30.0, ft + 78.0, 2.0)
    pf.ell("toko_branch_leaf", "maple", hw - 96.0, hd - 70.0, ft + 82.0, 16.0, 10.0, 8.0)
    # low tea shelf along the north wall with bowls and a kettle
    pf.box("tea_shelf_body", "black", -180.0, hd - 60.0, ft, ft + 62.0, 330.0, 44.0)
    pf.box("tea_shelf_top", "stonedark", -180.0, hd - 60.0, ft + 62.0, ft + 68.0, 344.0, 52.0)
    for k in range(3):
        pf.cyl("tea_bowl", "white", -270.0 + k * 55.0, hd - 60.0, ft + 68.0, ft + 76.0, 7.0)
    pf.cyl("tea_kettle", "black", -60.0, hd - 60.0, ft + 68.0, ft + 86.0, 13.0)
    pf.cyl("tea_kettle_spout", "black", -80.0, hd - 60.0, ft + 76.0, ft + 84.0, 3.0)
    # hanging paper lanterns and the lit name over the open entry
    for lx in (-220.0, 0.0, 220.0):
        pf.cyl("paper_cord", "black", lx, 0.0, ft + 205.0, ft + 262.0, 1.0)
        pf.cyl("paper_cap", "black", lx, 0.0, ft + 196.0, ft + 205.0, 9.0)
        pf.ell("paper_lantern", "lantern", lx, 0.0, ft + 182.0, 12.0, 12.0, 15.0)
        pf.cyl("paper_base", "black", lx, 0.0, ft + 164.0, ft + 168.0, 7.0)
    pf.box("tea_sign_panel", "black", 0.0, -hd - 6.0, ft + 198.0, ft + 246.0, 460.0, 8.0)
    pf.text("tea_name", tea_name, 0.0, -hd - 12.0, ft + 222.0, 25.0, (255, 244, 224), yaw=-90.0)
    # entry step down to the path, standing on the grass
    pf.box("tea_step_a", "stone", 0.0, -hd - 260.0, 0.0, 7.0, 190.0, 60.0)
    pf.light("tea_light", -60.0, -20.0, ft + 185.0, 380.0, 950.0, (255, 205, 150))
    bump("tea houses")
    # tsukubai stone basin with a bamboo spout, west of the deck (frame origin at ground pz)
    bf = f.sub(cx + TEA_CX - 780.0, cy + TEA_CY - 420.0, 0.0, z=pz)
    bf.cyl("basin_body", "stone", 0.0, 0.0, 0.0, 48.0, 30.0)
    bf.cyl("basin_rim", "palestone", 0.0, 0.0, 44.0, 52.0, 32.0)
    bf.cyl("basin_water", "water", 0.0, 0.0, 48.5, 50.5, 24.0)
    bf.cyl("basin_pipe", "bamboo", -52.0, 0.0, 0.0, 86.0, 3.2)
    bf.box("basin_spout", "bamboo", -34.0, 0.0, 78.0, 83.0, 40.0, 5.0, pitch=-14.0)
    bf.box("basin_stone", "stone", 20.0, 34.0, 0.0, 16.0, 56.0, 40.0)
    bump("stone basins")


def build_planting_paths(f, rng, cx, cy, pz):
    """Pines, maples, bamboo, shrubs, moss, ferns, benches and the stepping-stone path."""
    niwaki(f, rng, cx - 2850.0, cy + 1850.0, pz, 1.05)
    niwaki(f, rng, cx + 2650.0, cy + 1720.0, pz, 0.9)    # clear of the bamboo screen behind it
    maple(f, rng, cx + 2750.0, cy - 1650.0, pz, 1.05, "maple")
    maple(f, rng, cx + 2620.0, cy + 420.0, pz, 0.8, "maplegold")
    maple(f, rng, cx - 3050.0, cy - 1750.0, pz, 0.85, "maple")
    for i in range(9):        # bamboo clumps along the north wall, clear of tea house and screen
        bx = cx - 2600.0 + i * 650.0 + rng.uniform(-50.0, 50.0)
        if abs(bx - (cx + TEA_CX)) < 800.0 or bx > cx + 2350.0:
            continue
        bamboo_clump(f, rng, bx, cy + 1980.0, pz, 0.95)
    for i in range(4):        # bamboo along the west wall behind the gravel ocean
        bamboo_clump(f, rng, cx - 2980.0, cy - 350.0 + i * 650.0, pz, 0.85)
    # bamboo screen behind the tea house: vertical canes bound by two dark rails
    sx0, sx1, sy = cx + 2450.0, cx + 3050.0, cy + 1950.0
    x = sx0
    while x <= sx1:
        f.b.cyl("screen_cane", "bamboo", x, sy, pz + 122.0, 245.0, 3.0)   # feet on the grass
        x += 19.0
    for zz in (pz + 70.0, pz + 190.0):
        f.b.box("screen_rail", "black", (sx0 + sx1) / 2.0, sy - 6.0, zz, sx1 - sx0 + 20.0, 5.0, 7.0)
    bump("bamboo screens")
    for (sx, sy) in ((-2900.0, -2050.0), (300.0, 2050.0), (1050.0, 2050.0), (2900.0, -300.0),
                     (700.0, -1950.0), (-2900.0, 300.0)):
        shrub_cluster(f, rng, cx + sx, cy + sy, pz, rng.uniform(0.85, 1.2))
    for _ in range(10):       # moss mounds, kept off the gravel, the pond, the tea house and the bridge
        mx, my = cx + rng.uniform(-3000.0, 3000.0), cy + rng.uniform(-1950.0, 1950.0)
        lx, ly = mx - cx, my - cy
        if OCEAN_X0 - 60.0 < lx < OCEAN_X1 + 60.0 and OCEAN_Y0 - 60.0 < ly < OCEAN_Y1 + 60.0:
            continue
        if in_ellipse(lx, ly, POND_CX, POND_CY, POND_RX + 110.0, POND_RY + 110.0):
            continue
        if abs(lx - TEA_CX) < TEA_W / 2.0 + 220.0 and abs(ly - TEA_CY) < TEA_D / 2.0 + 220.0:
            continue
        if abs(lx - BRIDGE_X) < 180.0 and BRIDGE_Y0 - 160.0 < ly < BRIDGE_Y1 + 160.0:
            continue
        moss_mound(f, rng, mx, my, pz, rng.uniform(0.7, 1.25))
    for (fx, fy) in ((-750.0, -2050.0), (-2700.0, -1150.0), (1080.0, 580.0), (2500.0, 350.0),
                     (-2900.0, -800.0), (350.0, -1850.0)):
        fern_clump(f, rng, cx + fx, cy + fy, pz, rng.uniform(0.8, 1.2))
    stone_bench(f, cx - 900.0, cy - 850.0, pz, 90.0)       # facing the gravel ocean (north)
    stone_bench(f, cx - 250.0, cy - 1820.0, pz, 165.0)      # facing the pond bridge (west-north-west)
    stone_lantern(f, rng, cx + 350.0, cy - 300.0, pz, 0.9)
    stone_lantern(f, rng, cx - 2450.0, cy + 1750.0, pz, 1.0)
    f.light("garden_glow", cx + 200.0, cy - 900.0, pz + 130.0, 190.0, 850.0, (255, 210, 160))

    def stepping_run(pts):
        for i in range(len(pts) - 1):
            ax, ay = pts[i]
            bx, by = pts[i + 1]
            seg = math.hypot(bx - ax, by - ay)
            steps = max(1, int(seg / 72.0))
            for k in range(steps):
                t = (k + 0.5) / steps
                sx = ax + (bx - ax) * t + rng.uniform(-8.0, 8.0)
                sy = ay + (by - ay) * t + rng.uniform(-8.0, 8.0)
                if abs(sx - BRIDGE_X) < 140.0 and BRIDGE_Y0 - 60.0 < sy < BRIDGE_Y1 + 60.0:
                    continue      # the bridge deck covers this stretch
                if in_ellipse(sx, sy, POND_CX, POND_CY, POND_RX + 30.0, POND_RY + 30.0):
                    continue      # open pond water
                if OCEAN_X0 < sx < OCEAN_X1 and OCEAN_Y0 < sy < OCEAN_Y1:
                    continue      # the raked gravel stays unstepped
                f.b.cyl("stepping", "palestone", cx + sx, cy + sy, pz + 4.0, 8.0,
                        rng.uniform(34.0, 46.0), yaw=rng.uniform(0.0, 360.0))
                bump("stepping stones")

    # gate -> along the pond's south bank -> bridge; bridge -> bench spur; bridge -> tea house.
    # The main path keeps south of, then east of, the gravel ocean so no stone lands on the raking.
    stepping_run([(0.0, -1900.0), (-600.0, -1990.0), (BRIDGE_X, -2020.0)])
    stepping_run([(BRIDGE_X, -700.0), (-1100.0, -800.0), (-900.0, -980.0)])
    stepping_run([(BRIDGE_X, -700.0), (-400.0, -850.0), (500.0, -700.0), (1050.0, -200.0),
                  (1300.0, 300.0), (1500.0, 470.0), (1740.0, 470.0)])


# ------------------------------------------------------------------ one garden on one block
def try_block(b, clear, block, district, garden_name, tea_name, rng):
    """Try the block's centre as a zen garden site. Returns the centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        return None
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy)):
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
    foot = min(zs) - 100.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0,
                          what=f"zen garden {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        f = Frame(local, 0.0, 0.0, 0.0)
        pz = build_platform(f, cx, cy, gz + 2.0, foot, hw, hd)
        build_wall_gate(f, rng, cx, cy, pz, hw, hd, garden_name)
        build_gravel(f, rng, cx, cy, pz)
        build_pond(f, rng, cx, cy, pz)
        build_bridge(f, rng, cx, cy, pz)
        build_tea_house(f, rng, cx, cy, pz, tea_name)
        build_planting_paths(f, rng, cx, cy, pz)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"garden FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0)
    b.merge(local)
    log(f"built {garden_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, terrace {pz:.0f})")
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
    per_district = {}

    for district, want in PLAN:
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = 0
        for block in sorted(blocks, key=OP.seed):
            if placed_here >= want:
                break
            rng = random.Random(OP.seed("pzenx-" + block))
            idx = len(built)
            at = try_block(batch, clear, block, district,
                           GARDEN_NAMES[idx % len(GARDEN_NAMES)],
                           TEA_NAMES[idx % len(TEA_NAMES)], rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here += 1
        per_district[district] = placed_here
        if placed_here:
            log(f"{district}: {placed_here} garden(s) placed ({len(built)} so far)")
        else:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"ERROR: {district}: no block had room for a zen garden "
                "(every block was tried; see the skip lines above)")

    batch.flush()
    log(f"gardens built: {len(built)} " +
        (", ".join(f"{GARDEN_NAMES[i % len(GARDEN_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none") +
        f"; per district: {per_district}")
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log(f"ERROR: only {len(built)} garden(s) built; job 668 asks for zen gardens in both the "
            "estates and the wellness district (see the skip lines above)")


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
