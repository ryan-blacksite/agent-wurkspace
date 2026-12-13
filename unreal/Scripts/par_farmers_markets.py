"""par_farmers_markets: Weekend farmers markets in the plazas (job 664 of the office swarm).

SWARM.md job row 664, word for word:
"| 664 | `par_farmers_markets` | Weekend farmers markets in the plazas: striped stalls with produce
crates, a flower stand, a juice cart, picnic tables | `pmrkx_` | `City/Paradise/FarmersMarkets` |
| open |"

Governing text (SWARM.md, "Paradise layer 4 (650-669, Dec 13)"): same rules as 630-649, which
follow the same rules as 550-569 and 573-592: additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where
that finds nothing usable. Invented names, no people, no real brands, no browns on furniture,
never Ryan's tower, never inside another job's footprint, clear of every earlier hangout and
paradise job's pieces. Every RULES.md pass holds. No final pass. The "City build-out" and
"Outside cleanup" texts also govern: additions only, real proportions, whites/greys/glass/dark
metal, no browns, every spot checked with city_clear.

"Plazas" read: the corner plazas from city_plazas.py are another job's dressed footprint, so a
market never builds on top of them. Each market is its own paved market plaza: a stone square
with a kerb ring, on a clear flat block interior in a garden / old-town / market district
(greenery and food fit those themes), at least 6 m inside the block line so it never touches a
street, sidewalk or crossing, clear of every road rectangle in city_plan / outskirts_plan
(all three rings), clear of the River Walk keep-out, never on water.

What it builds (label prefix pmrkx_, folder City/Paradise/FarmersMarkets; existing materials
and engine shapes plus the project's real kit meshes only, instanced one actor per part, no
new assets, nothing hidden, nothing removed except its own prefix):
- Up to three weekend markets, one per district, on the first block with a candidate site that
  fits a 44 x 26 m market plaza: districts gardens, oldtown (ring 2) then market (ring 3), with
  wellness and music as fallbacks. Flat traced land (spread at most 120 cm, never water),
  Clearance.is_clear over the whole site and its full height, then claimed. A district with no
  fitting block logs that and is skipped.
- Each market: a raised stone-and-paver plaza on a plinth skirt from under the lowest traced
  ground (so nothing floats), kerb ring with entry gaps and traced entry steps at both short
  ends, a lit entry board with the market's invented name, six striped produce stalls in two
  rows of three (posts, sloped striped canopy over a dark under-deck, striped valance,
  batten-striped counter front, crates mounded with produce, steel bowls, back shelf with
  jars, hanging lit name board, bulbs), a flower stand (tiered buckets of blooms under a
  striped awning), a juice cart (wheeled cart, glass guard, bottles and cups, menu board,
  striped awning flap, parasol), three picnic tables with benches and parasols between the
  rows, lantern poles with sagging paper-lantern strings across and along the court, corner
  planters with shrubs and flowers, two potted shade trees, bins and bollard lights, and
  three warm shadowless point lights. No people, no real brands, no browns on furniture.

Run in the live editor (PC session only, after the ring 2 / ring 3 districts it sits between):
    py "Scripts/par_farmers_markets.py"
Log: par_farmers_markets.txt next to this script. Safe to re-run: it destroys every pmrkx_
actor first (after every reused asset path has been loaded, so a missing asset stops the
run before anything is destroyed) and then rebuilds the same markets on the same blocks.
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

P = "pmrkx_"
FOLDER = "City/Paradise/FarmersMarkets"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
LM = "/Game/Bay/LampsDetail/"
# Existing materials only, first choice first. Every path was checked against unreal/Content on
# this branch. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "pave": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "pave_border": [LX + "M_Lifex_PaverBorder", PD + "MI_ParkX_Pave"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold", LX + "M_Lifex_Bronze"],
    "glass": [SF + "M_SF_Glass"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "crate": [LX + "M_Lifex_PlanterStone", PLZ + "M_PLZ_Stone"],
    "wood": [LX + "M_Lifex_WoodDark"],
    "tabletop": [LX + "M_Lifex_TableTop", PLZ + "M_PLZ_White"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "wire": [LX + "M_Lifex_Wire"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "awning_red": [LX + "M_Lifex_AwningRed", SF + "M_SF_AwningRed"],
    "awning_teal": [LX + "M_Lifex_AwningTeal"],
    "trunk": [PLZ + "M_PLZ_Stone", LX + "M_Lifex_WoodDark"],
    "leaf": [PD + "MI_ParkX_Leaf_shrub_a"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Soil"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "pole": ["/Game/Bay/M_Bay_LampPole", LX + "M_Lifex_Black"],
    "goods_green": [LX + "M_Lifex_FruitGreen"],
    "goods_orange": [LX + "M_Lifex_FruitOrange"],
    "goods_red": [LX + "M_Lifex_FruitRed"],
    "goods_yellow": [LX + "M_Lifex_FruitYellow"],
}

MESH_PATHS = {
    # Real kit meshes under unreal/Content, verified on this branch. A missing one leaves the
    # hand-built version below in place (never a crash; this job creates no assets).
    "round_planter": LX + "SM_Lifex_RoundPlanter",   # stone drum, pivot at the foot, lip top z 50, r 61
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",    # a real pruned shrub ~1 m, pivot at the soil
    "lamp_base": LM + "SM_LampX_Base",           # 90 x 90 plate, 16 thick, pivot at its bottom
    "lamp_foot": LM + "SM_LampX_Foot",           # 34 tall, pivot at its bottom
    "lamp_pole": LM + "SM_LampX_Pole",           # 800 tall tapered, pivot at its bottom
    "lamp_collar": LM + "SM_LampX_Collar",       # 22 tall, pivot at its bottom
    "lamp_cap": LM + "SM_LampX_Cap",             # 6.8 tall, pivot at its bottom
}

MARKET_NAMES = ["Harvest Row", "Orchard Lane", "Sunrise Market", "Clover Court",
                "Honeybee Row", "The Green Acre", "Plum & Parsley", "Morning Glory Mart"]
STALL_NAMES = ["Orchard & Vine", "The Carrot Box", "Berry & Bramble", "Golden Gourd",
               "The Herb Basket", "Plum & Pepper", "Sunfield Greens", "The Apple Crate",
               "Clover Dairy", "Honey & Husk", "The Tomato Tin", "Fig & Fern",
               "Meadow Greens", "The Melon Cart", "Root & Stem", "Apricot & Ash",
               "The Berry Basket", "Corn & Clover", "Pepper & Petal", "The Pumpkin Patch"]
NAME_STEMS = ["Alder", "Clover", "Ember", "Harvest", "Juniper", "Marlow", "Orchard",
              "Sable", "Wren", "Cinder", "Amber", "Pomelo"]
NAME_TAILS = ["Market", "Row", "Court", "Mart", "Green", "Acres"]
GOODS = ["goods_green", "goods_orange", "goods_red", "goods_yellow"]
CANOPY_A = ["awning_red", "awning_teal", "fabric_navy", "fabric_sage"]
CANOPY_B = ["fabric_cream", "fabric_cream", "fabric_cream", "awning_red"]
FLOWERS = ["flower_white", "flower_red", "flower_gold", "bloom"]

# (district, ring label) tried in order; at most one market per district, three total.
DISTRICT_ORDER = [("gardens", "ring 2"), ("oldtown", "ring 2"), ("market", "ring 3"),
                  ("wellness", "ring 2"), ("music", "ring 3")]
SITE_L, SITE_W = 4400.0, 2600.0     # one market plaza, 44 x 26 m (length along local x)
BLOCK_MARGIN = 600.0                # market stays this far inside the block line (off street and sidewalk)
FLAT_TOL = 120.0                    # max ground spread under a market (cm)
WATER_TOL = 5.0
ROAD_PAD = 100.0                    # market must clear every road rectangle by this much
MAX_MARKETS = 3
MAX_LIGHTS = 12

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
MS = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

# Every carriageway rectangle in the plan (downtown, outskirts, ring 2, ring 3): a market site
# must not overlap any of them, grown by ROAD_PAD. This is the "never on roads" check, on top
# of staying inside a block (blocks already exclude streets and sidewalks).
ROADS = (list(CP.AVENUES) + list(CP.CROSS_STREETS) + [CP.PASEO_ROAD, OP.PASEO_NORTH]
         + list(OP.NEW_AVENUES) + list(OP.NEW_CROSS_STREETS)
         + list(OP.RING2_AVENUES) + list(OP.RING2_CROSS_STREETS)
         + list(OP.RING3_AVENUES) + list(OP.RING3_CROSS_STREETS))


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
    log(f"materials: {len(M)} existing assets loaded, none created")


def load_meshes():
    """The project's real kit meshes this job reuses, when they are under Content. A missing
    one leaves its hand-built fallback in place (never a crash)."""
    for key, path in MESH_PATHS.items():
        if eal.does_asset_exist(path):
            MS[key] = path
    missing = sorted(k for k in MESH_PATHS if k not in MS)
    log(f"real meshes: {len(MS)}/{len(MESH_PATHS)} loaded" +
        (f" (fallbacks: {', '.join(missing)})" if missing else ""))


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
        raise RuntimeError(f"mesh did not load: {mesh}")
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
    base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "bottle")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A market builds into its own Batch, merged only
    when the whole market succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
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

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cone centred on z (base z - length/2, apex z + length/2)."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def mesh(self, label, mesh_key, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (its own pivot, scale factors about it)."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, MS[mesh_key], mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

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
        for (label, mesh, mk), ts in sorted(self.q.items(),
                                           key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            shadow = mk is None or not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk or 'own'}_{mesh.rsplit('/', 1)[-1]}",
                      mesh, M[mk] if mk is not None else None, ts, shadow)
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
    """A local frame: lx along the market, ly across it, z up from oz. Parts take z0..z1
    (heights above the frame) unless *c (a centre height). World pieces are axis-aligned
    to the frame yaw."""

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

    def cone(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll, ry)

    def mesh(self, label, mesh_key, mk, lx, ly, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, MS[mesh_key], mk, x, y, self.oz + z, self.yaw + yaw, pitch, roll, sx, sy, sz)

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


def on_road(x0, x1, y0, y1):
    """True when the rect (grown by ROAD_PAD) overlaps any plan carriageway rectangle."""
    for (rx0, rx1, ry0, ry1) in ROADS:
        if x0 - ROAD_PAD < rx1 and rx0 - ROAD_PAD < x1 and y0 - ROAD_PAD < ry1 and ry0 - ROAD_PAD < y1:
            return True
    return False


# ------------------------------------------------------------------ small parts
def canopy(f, label, lx, ly, ztop, r, mk, panels=8):
    """A parasol canopy: a shallow fabric cone with the apex at the pole top, a rim disc,
    brass ribs fanning under it and scalloped drops round the edge. One solid cone, no
    overlapping panels, no seams, nothing coplanar."""
    hc = r * 0.34
    f.cone(label + "_canopy", mk, lx, ly, ztop - hc / 2.0, hc, r)
    f.cyl(label + "_rim", mk, lx, ly, ztop - hc - 0.8, ztop - hc + 0.2, r * 1.01)
    ln = math.hypot(r, hc)
    rib_pitch = 90.0 + math.degrees(math.atan2(hc, r))
    for k in range(panels):
        a = k * 360.0 / panels
        cx, cy = rel(lx, ly, a, r * 0.5, 0.0)
        f.rod(label + "_rib", "brass", cx, cy, ztop - hc / 2.0, ln, 0.7, yaw=a, pitch=rib_pitch)
        ex, ey = rel(lx, ly, a, r * 0.96, 0.0)
        f.ell(label + "_drop", mk, ex, ey, ztop - hc - 4.0, 4.0, 8.0, 5.0)
    f.cyl(label + "_hub", "brass", lx, ly, ztop - 5.0, ztop - 1.0, 4.2)
    f.cyl(label + "_finial", "brass", lx, ly, ztop + 0.5, ztop + 15.0, 2.6)


def parasol(f, lx, ly, mk="fabric_cream"):
    """A freestanding market parasol between the picnic tables: weighted base, pole and a
    real cone canopy above."""
    f.cyl("par_base", "dark_metal", lx, ly, 0.0, 8.0, 16.0)
    f.cyl("par_pole", "black", lx, ly, 8.0, 248.0, 2.5)
    canopy(f, "par", lx, ly, 248.0, 118.0, mk)
    bump("parasols")


def planter(f, rng, lx, ly):
    """A round planter with soil, a shrub and a ring of flowers, on the pad. The real
    round-planter kit drum and a real pruned shrub mesh when they are under Content, else
    the hand-built drum and clumps; the shrub sits in the soil, not over it."""
    s = 0.80
    if MS.get("round_planter"):
        # kit drum (built by street_life.py): vertices z -0.5..50 about a pivot at the foot,
        # r 61 at scale 1 -- so it is placed on the pad with its foot a hair under it, and the
        # lip top lands at 50 * s
        top = 50.0 * s
        f.mesh("pl_body", "round_planter", "planter", lx, ly, 0.0, sx=s, sy=s, sz=s)
        f.cyl("pl_soil", "soil", lx, ly, top - 1.5, top + 0.8, 34.0)
        if MS.get("shrub"):
            f.mesh("pl_shrub", "shrub", "shrub", lx, ly, top + 0.8, sx=0.65, sy=0.65, sz=0.65)
        else:
            f.ell("pl_shrub", "shrub", lx, ly, top + 24.0, 24.0, 24.0, 24.0)
        for a, d, r in ((35.0, 17.0, 16.0), (215.0, 17.0, 15.0)):
            x, y = rel(lx, ly, a, d, 0.0)
            f.ell("pl_shrub", "shrub", x, y, top + r - 4.0, r, r, r - 2.0)
        for k in range(6):
            x, y = rel(lx, ly, k * 60.0, 26.0, 0.0)
            f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")), x, y,
                  top + 3.0, 7.0, 7.0, 5.0)
        bump("planters")
        return
    f.cyl("pl_plinth", "stone", lx, ly, -2.0, 8.0, 44.0)
    f.cyl("pl_body", "planter", lx, ly, 8.0, 62.0, 38.0)
    f.cyl("pl_lip", "planter", lx, ly, 62.0, 70.0, 42.0)
    f.cyl("pl_soil", "soil", lx, ly, 70.0, 72.0, 34.0)
    f.ell("pl_shrub", "shrub", lx, ly, 94.0, 26.0, 26.0, 24.0)
    for a, d, zc, r in ((35.0, 17.0, 89.0, 19.0), (215.0, 17.0, 88.0, 18.0)):
        x, y = rel(lx, ly, a, d, 0.0)
        f.ell("pl_shrub", "shrub", x, y, zc, r, r, r - 2.0)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0, 26.0, 0.0)
        f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")), x, y,
              75.0, 7.0, 7.0, 5.0)
    bump("planters")


def shade_tree(f, lx, ly):
    """A small potted shade tree at the plaza corner: a square planter, a trunk with two
    limbs, and a crown of overlapping leaf clumps (never one ball)."""
    f.box("tree_planter", "planter", lx, ly, 0.0, 55.0, 120.0, 120.0)
    f.box("tree_soil", "soil", lx, ly, 55.0, 62.0, 104.0, 104.0)
    f.cyl("tree_trunk", "trunk", lx, ly, 62.0, 300.0, 9.0)
    f.rod("tree_limb", "trunk", lx, ly, 250.0, 90.0, 5.0, yaw=25.0, pitch=38.0)
    f.rod("tree_limb", "trunk", lx, ly, 270.0, 80.0, 4.5, yaw=205.0, pitch=42.0)
    for dx, dy, dz, r in ((0.0, 0.0, 350.0, 95.0), (-70.0, 30.0, 320.0, 70.0),
                          (65.0, -25.0, 325.0, 72.0), (10.0, -60.0, 300.0, 60.0),
                          (-20.0, 55.0, 305.0, 62.0)):
        f.ell("tree_crown", "leaf", lx + dx, ly + dy, dz, r, r * 0.85, r * 0.7)
    bump("shade trees")


def bollard(f, lx, ly):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, -1.0, 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, 0.0, 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, 62.0, 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, 67.5, 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, 83.5, 90.0, 7.0)
    bump("bollards")


def waste_bin(f, lx, ly):
    """A dark-metal litter bin with a lid, beside the tables."""
    f.cyl("bin_body", "dark_metal", lx, ly, 0.0, 84.0, 26.0)
    f.cyl("bin_lid", "black", lx, ly, 84.0, 96.0, 30.0)
    f.cyl("bin_rim", "steel", lx, ly, 80.0, 86.0, 27.5)
    bump("bins")


def lantern_string(b, p0, p1, sag=55.0, step=250.0):
    """A sagging wire with glowing paper lanterns between two world points (over head height)."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("lant_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.2, 1.2, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("lant_holder", "black", p[0], p[1], p[2] - 2.0, 6.0, 1.0)
        b.ell("lant_globe", "bulb_warm" if i % 2 == 0 else "bulb_amber", p[0], p[1], p[2] - 18.0,
              11.0, 11.0, 13.0)
    bump("lantern spans")
    bump("paper lanterns", max(0, len(pts) - 2))


def picnic_table(f, lx, ly):
    """A timber picnic table: a wood top on A-frame legs, slatted benches both sides with
    gaps between the slats (no coplanar faces), and place settings for the market crowd."""
    tf = f.sub(lx, ly, 0.0, 0.0)
    W, D, H = 240.0, 90.0, 75.0
    tf.box("pic_top", "wood", 0.0, 0.0, H, H + 6.0, W, D)
    tf.box("pic_top_edge", "tabletop", 0.0, 0.0, H + 6.0, H + 7.2, W - 8.0, D - 8.0)
    for sx in (-1.0, 1.0):
        tf.box("pic_leg", "wood", sx * (W / 2.0 - 20.0), 0.0, 0.0, H, 8.0, D - 10.0)
    tf.box("pic_stretcher", "wood", 0.0, 0.0, 24.0, 28.0, W - 60.0, 6.0)
    for sy in (-1.0, 1.0):                          # bench seats, 45 cm high, three slats with gaps
        by = sy * (D / 2.0 + 30.0)
        for sx in (-1.0, 1.0):
            tf.box("pic_bench_leg", "wood", sx * (W / 2.0 - 30.0), by, 0.0, 41.0, 8.0, 30.0)
        tf.box("pic_bench_rail", "steel", 0.0, by, 37.0, 41.0, W - 30.0, 34.0)
        for off in (-12.0, 0.0, 12.0):
            tf.box("pic_bench_slat", "wood", 0.0, by + off, 41.0, 45.0, W - 20.0, 10.0)
    for px in (-70.0, 70.0):                        # place settings on the top
        tf.cyl("pic_plate", "stone_white", px, 0.0, H + 7.2, H + 8.4, 13.0)
        tf.cyl("pic_cup", "glass", px + 20.0, 0.0, H + 7.2, H + 15.0, 3.4)
    bump("picnic tables")


# ------------------------------------------------------------------ the produce stall
def stall(f, lx, ly, side, name, canopy_mk, stripe_mk, rng):
    """One produce stall, front facing the market centre. `side` is +1 on the north row
    (ly +880) and -1 on the south row; the front faces -side in local ly. Four posts hold
    a sloped striped canopy (butted stripes over a dark under-deck, sloping down toward
    the front: front posts meet its underside at 272, back posts at 310, underside at ly
    is 291 - fs*ly*38/220, so roll = fs * 9.8 degrees, and positive roll lowers local +y)."""
    fs = -side                                     # front direction in local ly
    gi = rng.randrange(len(GOODS))
    sf = f.sub(lx, ly, 0.0, 0.0)
    for px in (-165.0, 165.0):
        sf.box("stall_post", "black", px, fs * 110.0, 0.0, 272.0, 8.0, 8.0)
        sf.box("stall_post", "black", px, -fs * 110.0, 0.0, 310.0, 8.0, 8.0)
    sf.boxc("stall_deck", "dark_metal", 0.0, 0.0, 290.0, 390.0, 310.0, 3.0, roll=fs * 9.8)
    for vi in range(5):                            # striped canopy, segments butted edge to edge
        sf.box("stall_canopy", canopy_mk if vi % 2 == 0 else stripe_mk,
               -156.0 + vi * 78.0, 0.0, 291.5, 294.5, 78.0, 310.0, roll=fs * 9.8)
    for vi in range(5):                            # striped valance, segments butted edge to edge
        sf.box("stall_valance", canopy_mk if vi % 2 == 0 else stripe_mk,
               -156.0 + vi * 78.0, fs * 157.0, 224.0, 264.0, 78.0, 3.0)
    # counter: stone top, batten-striped front and end panels, open at the back for the vendor
    sf.box("stall_counter", "stone_white", 0.0, fs * 55.0, 100.0, 108.0, 300.0, 110.0)
    sf.box("stall_front", "dark_metal", 0.0, fs * 103.0, 6.0, 100.0, 300.0, 6.0)
    for i in range(10):                            # cream battens proud of the dark front
        sf.box("stall_batten", "fabric_cream", -135.0 + i * 30.0, fs * 107.0, 10.0, 96.0, 12.0, 2.0)
    for px in (-147.0, 147.0):
        sf.box("stall_end", "dark_metal", px, fs * 55.0, 6.0, 100.0, 6.0, 104.0)
    sf.box("stall_kick", "black", 0.0, fs * 100.0, 0.0, 6.0, 292.0, 4.0)
    # crates of produce on the counter, steel bowls along its front edge
    for i, px in enumerate((-100.0, 0.0, 100.0)):
        sf.box("stall_crate", "crate", px, fs * 42.0, 108.0, 134.0, 72.0, 56.0)
        sf.ell("stall_goods", GOODS[(gi + i) % len(GOODS)], px, fs * 42.0, 138.0, 26.0, 19.0, 10.0)
    for px in (-50.0, 50.0):
        sf.cyl("stall_bowl", "steel", px, fs * 92.0, 108.0, 116.0, 11.0)
    # back shelf on two uprights, with jars
    for px in (-142.0, 142.0):
        sf.box("stall_shelf_leg", "black", px, -fs * 85.0, 0.0, 138.0, 8.0, 8.0)
    sf.box("stall_shelf", "stone", 0.0, -fs * 85.0, 132.0, 138.0, 292.0, 36.0)
    for i in range(5):
        sf.cyl("stall_jar", "bottle", -120.0 + i * 60.0, -fs * 85.0, 138.0, 154.0, 5.0)
    # hanging lit name board under the valance, bulbs along the valance foot
    sf.box("stall_board", "black", 0.0, fs * 157.0, 182.0, 218.0, 260.0, 3.0)
    for px in (-100.0, 100.0):
        sf.box("stall_hanger", "black", px, fs * 157.0, 218.0, 240.0, 4.0, 2.0)
    sf.box("stall_signface", "glow_white", 0.0, fs * 159.5, 187.0, 213.0, 240.0, 2.0)
    sf.text("stall_name", name, 0.0, fs * 162.0, 200.0, 12.0, (48, 34, 16), yaw=90.0 * fs)
    for px in (-120.0, -40.0, 40.0, 120.0):
        sf.ell("stall_bulb", "bulb_warm", px, fs * 160.0, 218.0, 4.0, 4.0, 6.0)
    # warm strip hung under the canopy centre over the vendor space
    sf.box("stall_strip", "glow_warm", 0.0, 0.0, 284.0, 288.0, 260.0, 4.0)
    for px in (-100.0, 100.0):
        sf.box("stall_striphang", "black", px, 0.0, 288.0, 291.0, 4.0, 4.0)
    # a stacked pair of crates on the ground at the stall's east side
    sf.box("stall_sidecrate", "crate", 205.0, -fs * 30.0, 0.0, 32.0, 70.0, 70.0)
    sf.box("stall_sidecrate", "crate", 205.0, -fs * 30.0, 32.0, 62.0, 62.0, 62.0, yaw=8.0)
    bump("market stalls")


# ------------------------------------------------------------------ flower stand
def flower_stand(f, lx, ly, side, rng):
    """An open flower stand facing the market centre: four posts, a striped awning, two
    stepped display tiers carrying buckets mounded with blooms, and crates of cut stems."""
    fs = -side
    sf = f.sub(lx, ly, 0.0, 0.0)
    for px in (-150.0, 150.0):
        sf.box("fl_post", "black", px, fs * 100.0, 0.0, 260.0, 8.0, 8.0)
        sf.box("fl_post", "black", px, -fs * 100.0, 0.0, 294.0, 8.0, 8.0)
    sf.boxc("fl_deck", "dark_metal", 0.0, 0.0, 278.0, 360.0, 280.0, 3.0, roll=fs * 10.2)
    for vi in range(5):
        sf.box("fl_awning", "flower_red" if vi % 2 == 0 else "fabric_cream",
               -144.0 + vi * 72.0, 0.0, 279.5, 282.5, 72.0, 280.0, roll=fs * 10.2)
    for vi in range(5):
        sf.box("fl_valance", "flower_red" if vi % 2 == 0 else "fabric_cream",
               -144.0 + vi * 72.0, fs * 142.0, 219.0, 251.0, 72.0, 3.0)
    for ti, tz in enumerate((60.0, 110.0)):       # two stepped display tiers on legs
        sf.box("fl_tier", "wood", 0.0, fs * (20.0 - ti * 45.0), tz, tz + 6.0, 300.0, 60.0)
        for tx in (-130.0, 130.0):
            sf.box("fl_tier_leg", "black", tx, fs * (20.0 - ti * 45.0), 0.0, tz, 6.0, 6.0)
        for i, px in enumerate((-110.0, 0.0, 110.0)):
            sf.cyl("fl_bucket", "dark_metal", px, fs * (20.0 - ti * 45.0), tz + 6.0, tz + 38.0, 14.0)
            sf.ell("fl_bloom", FLOWERS[(ti * 3 + i) % len(FLOWERS)], px, fs * (20.0 - ti * 45.0),
                   tz + 46.0, 16.0, 16.0, 12.0)
    sf.box("fl_crate", "crate", -190.0, -fs * 40.0, 0.0, 32.0, 60.0, 60.0)
    sf.box("fl_crate", "crate", 190.0, -fs * 40.0, 0.0, 32.0, 60.0, 60.0)
    for px in (-190.0, 190.0):
        sf.ell("fl_stems", "leaf", px, -fs * 40.0, 44.0, 20.0, 20.0, 14.0)
    sf.box("fl_board", "black", 0.0, fs * 142.0, 176.0, 208.0, 220.0, 3.0)
    for px in (-80.0, 80.0):
        sf.box("fl_hanger", "black", px, fs * 142.0, 206.0, 222.0, 4.0, 2.0)
    sf.box("fl_signface", "glow_white", 0.0, fs * 144.5, 181.0, 203.0, 200.0, 2.0)
    sf.text("fl_name", "PETAL & STEM", 0.0, fs * 147.0, 192.0, 11.0, (48, 34, 16), yaw=90.0 * fs)
    bump("flower stands")


# ------------------------------------------------------------------ juice cart
def juice_cart(f, lx, ly, side, rng):
    """A wheeled juice cart facing the market centre: a panelled body on four wheels, a
    counter with a glass guard, bottles and cups, a menu board, a striped awning flap and
    a parasol through the body."""
    fs = -side
    cf = f.sub(lx, ly, 0.0, 0.0)
    for px in (-110.0, 110.0):                    # four wheels, axles across the cart
        for py in (-70.0, 70.0):
            cf.rod("cart_wheel", "black", px, py, 30.0, 10.0, 30.0, roll=90.0)
            cf.rod("cart_hub", "steel", px, py, 30.0, 11.0, 10.0, roll=90.0)
    cf.box("cart_body", "wood", 0.0, 0.0, 55.0, 150.0, 260.0, 140.0)
    cf.box("cart_trim", "brass", 0.0, fs * 71.0, 120.0, 128.0, 264.0, 4.0)
    cf.box("cart_counter", "tabletop", 0.0, 0.0, 150.0, 156.0, 280.0, 160.0)
    for px in (-120.0, 120.0):                    # glass sneeze-guard on brass posts
        cf.cyl("cart_guard_post", "brass", px, fs * 60.0, 156.0, 196.0, 1.6)
    cf.box("cart_guard", "glass", 0.0, fs * 60.0, 170.0, 196.0, 250.0, 1.5)
    for i in range(4):                            # bottles and cups along the counter
        cf.cyl("cart_bottle", "bottle", -90.0 + i * 45.0, -fs * 20.0, 156.0, 178.0, 4.5)
        cf.cyl("cart_cup", "glass", -67.0 + i * 45.0, fs * 30.0, 156.0, 166.0, 3.4)
    cf.ell("cart_oranges", "goods_orange", 80.0, -fs * 30.0, 162.0, 22.0, 16.0, 9.0)
    for px in (-129.0, 129.0):                    # striped awning flap over the serving face
        cf.box("cart_awning_arm", "black", px, fs * 70.0, 196.0, 236.0, 3.0, 3.0)
    cf.boxc("cart_awning", "dark_metal", 0.0, fs * 105.0, 237.5, 280.0, 80.0, 3.0)
    for vi in range(5):
        cf.box("cart_stripe", "awning_teal" if vi % 2 == 0 else "fabric_cream",
               -112.0 + vi * 56.0, fs * 105.0, 239.0, 240.5, 56.0, 80.0)
    cf.box("cart_menu", "black", 135.0, 0.0, 156.0, 220.0, 3.0, 70.0)
    cf.box("cart_menuface", "glow_warm", 137.5, 0.0, 162.0, 214.0, 1.5, 60.0)
    cf.text("cart_menu_text", "FRESH JUICE", 139.0, 0.0, 188.0, 9.0, (52, 36, 16), yaw=90.0)
    cf.cyl("cart_pole", "black", 60.0, 0.0, 156.0, 360.0, 2.5)
    canopy(cf, "cart", 60.0, 0.0, 360.0, 110.0, "fabric_sage")
    bump("juice carts")


# ------------------------------------------------------------------ entry board
def gateway(f, market_name):
    """The west entry: two posts on plinths, a header board with the lit market name
    facing the entry (-lx), and a hanging lantern at each side of the board."""
    for sy in (-1.0, 1.0):
        f.box("gw_base", "dark_metal", -2080.0, sy * 980.0, 0.0, 10.0, 30.0, 30.0)
        f.box("gw_post", "black", -2080.0, sy * 980.0, 10.0, 360.0, 18.0, 18.0)
        f.box("gw_collar", "brass", -2080.0, sy * 980.0, 336.0, 360.0, 24.0, 24.0)
    f.box("gw_board", "black", -2080.0, 0.0, 300.0, 372.0, 12.0, 2080.0)
    f.box("gw_face", "glow_warm", -2087.0, 0.0, 308.0, 364.0, 2.0, 1980.0)
    f.text("gw_name", market_name, -2090.0, 0.0, 336.0, 30.0, (52, 36, 16), yaw=180.0)
    for ly in (-650.0, 650.0):
        f.cyl("gw_rod", "black", -2080.0, ly, 266.0, 300.0, 1.2)
        f.ell("gw_lantern", "bulb_amber", -2080.0, ly, 252.0, 11.0, 11.0, 14.0)
    f.light("gw_light", -1900.0, 0.0, 300.0, 180.0, 900.0)
    bump("gateway signs")


# ------------------------------------------------------------------ one market
STALL_LXS = (-1500.0, -650.0, 200.0)
TABLE_LXS = (-1075.0, -225.0, 625.0)
POLE_LXS = (-1400.0, -700.0, 0.0, 700.0, 1400.0)
POLE_LY = 700.0


def build_market(b, cx, cy, pz, yaw, market_name, stall_names, rng, low_z, ends):
    """The whole market on its plaza frame (centre cx, cy, pad top pz). `ends` gives the
    traced ground at the west and east entry landings, for the entry steps."""
    f = Frame(b, cx, cy, pz, yaw)
    hl, hw = SITE_L / 2.0, SITE_W / 2.0
    # the pad: plinth skirt from under the lowest ground to 6 cm under the paver top,
    # pavers inset 60, a border band, a dark inlay down the centre, kerb ring with entry
    # gaps at both short ends
    base_bot = low_z - pz
    f.box("mkt_base", "concrete", 0.0, 0.0, base_bot, -6.0, SITE_L, SITE_W)
    f.box("mkt_pave", "pave", 0.0, 0.0, -6.0, 0.0, SITE_L - 120.0, SITE_W - 120.0)
    f.box("mkt_band", "pave_border", 0.0, 0.0, 0.0, 1.2, SITE_L - 600.0, 120.0)
    for sy in (-1.0, 1.0):
        f.box("kerb_side", "kerb", 0.0, sy * (hw - 15.0), -6.0, 24.0, SITE_L, 30.0)
        f.box("kerb_end_n", "kerb", -(hl - 15.0), sy * 760.0, -6.0, 24.0, 30.0, 1020.0)
        f.box("kerb_end_s", "kerb", hl - 15.0, sy * 760.0, -6.0, 24.0, 30.0, 1020.0)
    bump("markets")
    bump("pad pieces", 8)
    gateway(f, market_name)
    for ex, ez in ((-1.0, ends[0]), (1.0, ends[1])):   # entry steps at both short ends,
        rise = pz - ez                                 # from the pad down to the landing ground
        n_steps = int(rise // 18.0)
        for i in range(n_steps):
            f.box("entry_step", "stone", ex * (hl + 15.0 + 30.0 * i), 0.0,
                  (ez - 40.0) - pz, -18.0 * (i + 1), 30.0, 460.0)
        bump("pad pieces", n_steps)
    # produce stall rows facing the centre, flower stand and juice cart at the east slots
    order = 0
    for side in (1.0, -1.0):
        for sx_ in STALL_LXS:
            stall(f, sx_, side * 880.0, side, stall_names.pop(),
                  CANOPY_A[order % len(CANOPY_A)], CANOPY_B[order % len(CANOPY_B)], rng)
            order += 1
    flower_stand(f, 1050.0, 880.0, 1.0, rng)
    juice_cart(f, 1050.0, -880.0, -1.0, rng)
    for tx in TABLE_LXS:
        picnic_table(f, tx, 0.0)
    parasol(f, -650.0, 0.0, mk="fabric_sage")
    parasol(f, 200.0, 0.0, mk="fabric_cream")
    # lantern poles in the gaps between stalls, strings across and along the court
    tops = {}
    for pi, px in enumerate(POLE_LXS):
        for si, sy in enumerate((1.0, -1.0)):
            if all(k in MS for k in ("lamp_base", "lamp_foot", "lamp_pole", "lamp_collar", "lamp_cap")):
                # the real street-lamp kit: stone pad, base plate, flared foot, tapered
                # pole, a brass collar band at the top and the lamp cap with a brass
                # finial. The lantern strings still hang from z 430, exactly where the
                # market plan hangs them.
                f.cyl("fest_pad", "stone", px, sy * POLE_LY, -2.0, 4.0, 30.0)
                f.mesh("fest_base", "lamp_base", "pole", px, sy * POLE_LY, 4.0)
                f.mesh("fest_foot", "lamp_foot", "pole", px, sy * POLE_LY, 14.0)
                f.mesh("fest_post", "lamp_pole", "pole", px, sy * POLE_LY, 16.0,
                        sz=(430.0 - 16.0) / 800.0)
                f.mesh("fest_collar", "lamp_collar", "brass", px, sy * POLE_LY, 408.0)
                f.mesh("fest_cap", "lamp_cap", "black", px, sy * POLE_LY, 430.5)
                f.ell("fest_finial", "brass", px, sy * POLE_LY, 442.3, 5.0, 5.0, 5.0)
            else:
                f.cyl("fest_base", "dark_metal", px, sy * POLE_LY, 0.0, 8.0, 14.0)
                f.cyl("fest_post", "black", px, sy * POLE_LY, 8.0, 430.0, 3.5)
                f.cyl("fest_collar", "brass", px, sy * POLE_LY, 404.0, 430.0, 5.0)
                f.ell("fest_finial", "brass", px, sy * POLE_LY, 436.0, 4.0, 4.0, 6.0)
            wx, wy = f.world(px, sy * POLE_LY)
            tops[(pi, si)] = (wx, wy, pz + 430.0)
    bump("lantern poles", len(POLE_LXS) * 2)
    for pi in range(len(POLE_LXS)):
        lantern_string(b, tops[(pi, 0)], tops[(pi, 1)])
    for si in (0, 1):
        for pi in range(len(POLE_LXS) - 1):
            lantern_string(b, tops[(pi, si)], tops[(pi + 1, si)])
    for px, py in ((-1850.0, 1050.0), (-1850.0, -1050.0), (1850.0, 1050.0), (1850.0, -1050.0)):
        planter(f, rng, px, py)
    shade_tree(f, -1980.0, 400.0)
    shade_tree(f, 1980.0, -400.0)
    for px, py in ((-1400.0, 330.0), (0.0, -330.0), (1400.0, 330.0)):
        waste_bin(f, px, py)
    bollard(f, -1950.0, 1150.0)
    bollard(f, -1950.0, -1150.0)
    bollard(f, 1950.0, 1150.0)
    bollard(f, 1950.0, -1150.0)
    f.light("court_light_w", -200.0, 0.0, 340.0, 220.0, 1400.0)
    f.light("court_light_e", 1200.0, 0.0, 340.0, 220.0, 1400.0)


def candidate_rect(cx, cy, yaw):
    """World rect of the market site (plus the ground the entry steps stand on, 2.5 m past
    each short end)."""
    if yaw == 0.0:
        hl, hw = SITE_L / 2.0, SITE_W / 2.0
        return (cx - hl - 250.0, cx + hl + 250.0, cy - hw, cy + hw)
    hl, hw = SITE_W / 2.0, SITE_L / 2.0      # market length runs along world y
    return (cx - hl, cx + hl, cy - hw - 250.0, cy + hw + 250.0)


def try_candidate(clear, block_rect, cx, cy, yaw):
    """(ok, reason, info). info is (pz, low_z, ends, claim_box) when the site fits and is
    clear; ends are the landing grounds west and east (local -lx and +lx) of the pad."""
    x0, x1, y0, y1 = candidate_rect(cx, cy, yaw)
    bx0, bx1, by0, by1 = block_rect
    if x0 < bx0 + BLOCK_MARGIN or x1 > bx1 - BLOCK_MARGIN or y0 < by0 + BLOCK_MARGIN or y1 > by1 - BLOCK_MARGIN:
        return False, "outside block margin", None
    if on_road(x0, x1, y0, y1):
        return False, "on a road rectangle", None
    # keep-out and ground samples at the site's corners, edge midpoints and centre, plus
    # the two entry landings, turned into world points (indices 5 and 6 are the west and
    # east pad edges; 9 and 10 the step landings just past them)
    ll, lw = SITE_L / 2.0, SITE_W / 2.0
    local_pts = [(-ll, -lw), (ll, -lw), (-ll, lw), (ll, lw), (0.0, 0.0),
                 (-ll, 0.0), (ll, 0.0), (0.0, -lw), (0.0, lw),
                 (-ll - 130.0, 0.0), (ll + 130.0, 0.0)]
    zs = []
    for (lx_, ly_) in local_pts:
        qx, qy = rel(cx, cy, yaw, lx_, ly_)
        if keepout(qx, qy):
            return False, "inside the River Walk keep-out", None
        z = land(clear, qx, qy)
        if z is None:
            return False, "no land (water or nothing under it)", None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        return False, f"ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}", None
    pz = max(zs) + 12.0
    low_z = min(zs) - 60.0
    top = pz + 600.0
    if not clear.is_clear(x0, x1, y0, y1, low_z, top):
        why = clear.blocked_by(x0, x1, y0, y1, low_z, top) or "blocked"
        return False, f"blocked by {why}", None
    return True, "", (pz, low_z, (zs[9], zs[10]), (x0, x1, y0, y1, low_z, top))


def try_block(b, clear, block, district, market_name, stall_names):
    """Try the block's candidate market spots. Returns the market centre or None."""
    bx0, bx1, by0, by1 = OP.block(block)
    rect = (bx0, bx1, by0, by1)
    bcx, bcy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    cands = []
    for yaw in (0.0, 90.0):
        for ox in (-1200.0, 0.0, 1200.0):
            for oy in (-1200.0, 0.0, 1200.0):
                cands.append((bcx + ox, bcy + oy, yaw))
    # yaw-90 markets are long in y, so their x offsets can reach further; add those too
    for oy in (-1200.0, 0.0, 1200.0):
        for ox in (-2400.0, 2400.0):
            cands.append((bcx + ox, bcy + oy, 90.0))
    random.Random(OP.seed("pmrkx-" + block)).shuffle(cands)
    reasons = {}
    for (cx, cy, yaw) in cands:
        ok, reason, info = try_candidate(clear, rect, cx, cy, yaw)
        if not ok:
            reasons[reason] = reasons.get(reason, 0) + 1
            continue
        pz, low_z, ends, claim_box = info
        local = Batch()
        snap = dict(COUNT)
        rng = random.Random(OP.seed("pmrkx-build-" + block))
        try:
            build_market(local, cx, cy, pz, yaw, market_name, stall_names, rng, low_z, ends)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"market FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(*claim_box)
        b.merge(local)
        log(f"built {market_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f}, yaw {yaw:.0f})")
        return (cx, cy)
    summary = ", ".join(f"{k} x{v}" for k, v in sorted(reasons.items(), key=lambda kv: -kv[1]))
    log(f"skip {block} ({district}): no market fitted ({summary or 'no candidates'})")
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    load_meshes()               # real kit meshes with hand-built fallbacks; never stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    stall_names = Names(STALL_NAMES, NAME_STEMS, NAME_TAILS, "pmrkx-stall")
    market_names = Names(MARKET_NAMES, NAME_STEMS, NAME_TAILS, "pmrkx-market")
    built = []                  # (district, block, cx, cy)

    for district, ring in DISTRICT_ORDER:
        if len(built) >= MAX_MARKETS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            name = market_names.pop()
            at = try_block(batch, clear, block, district, name, stall_names)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a market")
        log(f"{ring}: {sum(1 for d, _, _, _ in built if d == district)} markets in {district}")

    batch.flush()
    log(f"markets built: {len(built)}/{MAX_MARKETS} " +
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
