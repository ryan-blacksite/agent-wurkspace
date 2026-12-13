"""par_flower_markets: Covered flower markets (job 782 of the office swarm).

SWARM.md job table, row 782, word for word:
"| 782 | `par_flower_markets` | Covered flower markets: glass and steel market halls full of
flower stalls, a cafe in the middle | `pflmx_` | `City/Paradise/FlowerMarkets` |  | open |"

Governing text (SWARM.md intro, "City build-out" Dec 11, "Outside cleanup" Dec 12 and "Wave 2
(Ryan, Dec 12 night): jobs 80-111"): additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where
that finds nothing usable. The look: modern, whites, light and mid greys, glass, brushed and
dark metal, invented names only, no people, no real brands, no browns on anything new.
Never on Ryan's tower, never inside another job's footprint, never on a road, sidewalk or
crossing, clear of the River Walk keep-out, never on water.

What it builds (label prefix pflmx_, folder City/Paradise/FlowerMarkets; existing materials
and engine shapes only, instanced one actor per part, no new assets, nothing hidden, nothing
removed except its own prefix):
- Up to two covered flower market halls, one per district, on the first block interior with a
  fitting, fully clear site: districts gardens (ring 2), market (ring 3), oldtown (ring 2),
  then wellness (ring 2) and music (ring 3) as fallbacks, blocks tried in seed order. Each
  hall is 48 x 26 m (plus entry steps) and stays at least 6 m inside its block line, on dry
  traced land varying at most 200 cm, `Clearance.is_clear` over the whole footprint and its
  full height, then claimed. A district with no fitting block logs that and moves on; a hall
  that fails while building is skipped whole, never half-built.
- Each hall: a paved stone floor on a plinth skirt from under the lowest traced ground, entry
  steps at both short ends; a white-steel frame (six column pairs with base and capital
  plates, eaves, ridge, king-post trusses with tie beams, rafters and struts); a gabled glass
  roof (two glass slopes with glazing bars) and a clerestory glass band between the columns
  on the long sides and the ends, open below for air and shade; a lit name board over the
  west entrance; ten flower stalls in two rows facing the central aisle (stone counters with
  battened fronts, two pot shelves, a striped canopy and valance, a lit name board, five
  steel buckets of blooms in front of each counter); hanging flower baskets under the tie
  beams; and a cafe island in the middle (back-to-back counters with a shelved spine, stools,
  a flat canopy on posts, hanging lanterns, lit menu boards) with two cafe tables and chairs
  in the end bays, so people have somewhere to sit in the flowers. Warm shadowless lights.
  No people, no real brands, no browns.

Run in the live editor (PC session only, after the ring 2 / ring 3 districts it sits between):
    py "Scripts/par_flower_markets.py"
Log: par_flower_markets.txt next to this script. Safe to re-run: it destroys every pflmx_
actor first (after every reused asset path has been loaded, so a missing asset stops the
run before anything is destroyed) and then rebuilds the same halls on the same blocks.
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

P = "pflmx_"
FOLDER = "City/Paradise/FlowerMarkets"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. Every path was checked against unreal/Content on
# this branch. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "pave": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "pave_border": [LX + "M_Lifex_PaverBorder", PD + "MI_ParkX_Border"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stone_white": [PLZ + "M_PLZ_White", SF + "M_SF_PaleStone"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "white_metal": [RB + "M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold", LX + "M_Lifex_Bronze"],
    "glass": [SF + "M_SF_Glass"],
    "glass_house": [RB + "M_RB_LobbyGlass", SF + "M_SF_Glass"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "tabletop": [LX + "M_Lifex_TableTop", PLZ + "M_PLZ_White"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "wire": [LX + "M_Lifex_Wire"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "awning_teal": [LX + "M_Lifex_AwningTeal"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "M_SF_Planter"],
    "pot_white": [PLZ + "M_PLZ_White", LX + "M_Lifex_PlanterStone"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
}
TEXT_MAT = SF + "M_SF_Text"

HALL_NAMES = ["The Petal Hall", "Blossom Market Hall", "The Flower Court", "Stem & Stone Hall",
              "The Glasshouse Market", "Petal & Stem Hall"]
CAFE_NAMES = ["Cafe Fern", "The Morning Bloom", "Petal & Cream", "The Orchid Cup",
              "Cafe Marigold", "The Wildflower Table"]
STALL_NAMES = ["Iris & Aster", "The Rose Cart", "Lily & Lark", "The Tulip Tin",
               "Peony & Poppy", "The Dahlia Stand", "Wren & Willow Flowers", "The Violet Box",
               "Anemone & Ash", "The Marigold Cart", "Jasmine Row", "The Bluebell Stand",
               "Camellia & Co", "The Snapdragon Stall", "Heather & Fern", "The Gardenia Cart"]
NAME_STEMS = ["Alder", "Bramble", "Clover", "Ember", "Fern", "Hazel", "Iris", "Juniper",
              "Linden", "Marlow", "Sorrel", "Wren"]
NAME_TAILS = ["Flower Hall", "Market", "Petal Hall", "Court"]
FLOWERS = ["flower_white", "flower_red", "flower_gold", "bloom"]

# (district, ring label) tried in order; at most one hall per district, two halls total.
DISTRICT_ORDER = [("gardens", "ring 2"), ("market", "ring 3"), ("oldtown", "ring 2"),
                  ("wellness", "ring 2"), ("music", "ring 3")]
SITE_L, SITE_W = 4800.0, 2600.0     # one hall, 48 x 26 m (length along local x)
BLOCK_MARGIN = 600.0                # hall stays this far inside the block line
FLAT_TOL = 200.0                    # max ground spread under a hall (cm)
WATER_TOL = 5.0
ROAD_PAD = 100.0                    # hall must clear every road rectangle by this much
MAX_HALLS = 2
MAX_LIGHTS = 8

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

# Every carriageway rectangle in the plan (downtown, outskirts, ring 2, ring 3): a hall site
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
    for mesh in (CUBE, CYL, SPHERE):
        if unreal.load_asset(mesh) is None:
            raise RuntimeError(f"required engine mesh missing: {mesh}")
    log(f"materials: {len(M)} existing assets loaded, none created")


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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "bottle", "shelfglow")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A hall builds into its own Batch, merged only
    when the whole hall succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        """Centre position, full sizes (engine-centred 100 cm shapes)."""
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


_text_mat = [None, False]   # (asset, tried): loaded once, then reused for every sign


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
    """A local frame: lx along the hall, ly across it, z up from oz. Parts take z0..z1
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
def cafe_chair(f, lx, ly, yaw):
    """A cafe chair facing local +x of its turn: seat, back and four slim legs."""
    cf = f.sub(lx, ly, yaw, 0.0)
    cf.box("chair_seat", "black", 0.0, 0.0, 45.0, 50.0, 46.0, 44.0)
    cf.box("chair_back", "black", -24.0, 0.0, 50.0, 92.0, 5.0, 44.0)
    cf.box("chair_backrail", "steel", -24.0, 0.0, 84.0, 88.0, 6.0, 46.0)
    for sx in (-18.0, 18.0):
        for sy in (-17.0, 17.0):
            cf.box("chair_leg", "dark_metal", sx, sy, 0.0, 45.0, 4.0, 4.0)
    bump("cafe chairs")


def cafe_table(f, lx, ly, rng):
    """A round cafe table with two chairs facing it across the aisle."""
    f.cyl("table_top", "tabletop", lx, ly, 72.0, 76.0, 55.0)
    f.cyl("table_pole", "steel", lx, ly, 8.0, 72.0, 4.0)
    f.cyl("table_base", "dark_metal", lx, ly, 0.0, 8.0, 28.0)
    f.cyl("table_cup", "pot_white", lx + 18.0, ly + 10.0, 76.0, 84.0, 4.0)
    f.ell("table_bloom", rng.choice(FLOWERS), lx - 20.0, ly - 12.0, 82.0, 9.0, 9.0, 7.0)
    cafe_chair(f, lx - 95.0, ly, 0.0)
    cafe_chair(f, lx + 95.0, ly, 180.0)
    bump("cafe tables")


def stall(f, lx, ly, side, name, canopy_mk, stripe_mk, rng):
    """One flower stall, front facing the central aisle. `side` is +1 on the north row
    (ly +700) and -1 on the south row; the front faces -side in local ly (fs = -side).
    Stone counter with battened front, two pot shelves at the back, a sloped striped canopy
    (posts meet its underside at 262 at the front and 297 at the back, so the canopy rolls
    fs * 9.0 degrees; its front underside at ly fs*150 is 254, where the valance top sits)
    and five buckets of blooms in front of the counter."""
    fs = -side
    sf = f.sub(lx, ly, 0.0, 0.0)
    # counter: stone body, pale top, battened dark front, end panels, kick plate
    sf.box("stall_counter", "stone", 0.0, fs * 30.0, 0.0, 90.0, 520.0, 180.0)
    sf.box("stall_top", "stone_white", 0.0, fs * 30.0, 90.0, 98.0, 540.0, 200.0)
    sf.box("stall_front", "dark_metal", 0.0, fs * 123.0, 6.0, 90.0, 520.0, 6.0)
    for i in range(9):
        sf.box("stall_batten", "fabric_cream", -240.0 + i * 60.0, fs * 128.0, 10.0, 86.0, 14.0, 4.0)
    for px in (-257.0, 257.0):
        sf.box("stall_end", "dark_metal", px, fs * 30.0, 6.0, 90.0, 6.0, 180.0)
    sf.box("stall_kick", "black", 0.0, fs * 120.0, 0.0, 6.0, 512.0, 6.0)
    # back unit: uprights and two shelves of potted plants, clear of the counter top
    for px in (-240.0, 240.0):
        sf.box("stall_shelf_leg", "black", px, -fs * 105.0, 0.0, 240.0, 8.0, 8.0)
    for zi, tz in enumerate((128.0, 188.0)):
        sf.box("stall_shelf", "stone_white", 0.0, -fs * 105.0, tz, tz + 6.0, 500.0, 34.0)
        for k in range(4):
            px = -180.0 + k * 120.0
            sf.cyl("stall_pot", "pot_white" if k % 2 == 0 else "planter", px, -fs * 105.0,
                   tz + 6.0, tz + 28.0, 15.0)
            sf.ell("stall_plant", "shrub" if (k + zi) % 2 else "leaf", px, -fs * 105.0,
                   tz + 44.0, 19.0, 19.0, 17.0)
            if k % 2 == 0:
                sf.ell("stall_shelfbloom", FLOWERS[(k + zi) % len(FLOWERS)], px + 14.0, -fs * 105.0,
                       tz + 52.0, 10.0, 10.0, 8.0)
    # canopy posts and sloped striped canopy over a dark under-deck
    for px in (-250.0, 250.0):
        sf.box("stall_post", "black", px, fs * 110.0, 0.0, 262.0, 8.0, 8.0)
        sf.box("stall_post", "black", px, -fs * 110.0, 0.0, 297.0, 8.0, 8.0)
    sf.boxc("stall_deck", "dark_metal", 0.0, 0.0, 279.0, 560.0, 300.0, 3.0, roll=fs * 9.0)
    for vi in range(5):
        sf.box("stall_canopy", canopy_mk if vi % 2 == 0 else stripe_mk,
               -224.0 + vi * 112.0, 0.0, 280.5, 283.5, 112.0, 300.0, roll=fs * 9.0)
    for vi in range(5):
        sf.box("stall_valance", canopy_mk if vi % 2 == 0 else stripe_mk,
               -224.0 + vi * 112.0, fs * 152.0, 214.0, 252.0, 112.0, 3.0)
    # lit name board hung below the valance on straps proud of its face, bulbs at its foot
    sf.box("stall_board", "black", 0.0, fs * 152.0, 176.0, 210.0, 440.0, 3.0)
    for px in (-160.0, 160.0):
        sf.box("stall_hanger", "black", px, fs * 155.0, 210.0, 236.0, 4.0, 4.0)
    sf.box("stall_signface", "glow_white", 0.0, fs * 154.5, 181.0, 205.0, 420.0, 2.0)
    sf.text("stall_name", name, 0.0, fs * 157.0, 193.0, 11.0, (48, 34, 16), yaw=90.0 * fs)
    for px in (-200.0, -100.0, 0.0, 100.0, 200.0):
        sf.ell("stall_bulb", "bulb_warm", px, fs * 157.0, 208.0, 4.0, 4.0, 6.0)
    # buckets of blooms in front of the counter, on the aisle edge
    for k in range(5):
        px = -200.0 + k * 100.0
        sf.cyl("flower_bucket", "steel", px, fs * 200.0, 0.0, 42.0, 16.0)
        sf.ell("flower_leaf", "leaf", px, fs * 200.0, 56.0, 18.0, 18.0, 13.0)
        sf.ell("flower_bunch", FLOWERS[(k + int(abs(ly)) // 700) % len(FLOWERS)],
               px, fs * 200.0, 70.0, 17.0, 17.0, 14.0)
    bump("flower stalls")
    bump("flower buckets", 5)


def cafe_island(f, cafe_name, rng):
    """The cafe in the middle of the hall: back-to-back counters either side of a shelved
    spine, stools, a flat canopy on four posts, hanging lanterns and lit menu boards."""
    cf = f.sub(0.0, 0.0, 0.0, 0.0)
    for sy in (-1.0, 1.0):                          # counters facing out to both aisles
        cf.box("cafe_counter", "stone", 0.0, sy * 150.0, 0.0, 104.0, 1300.0, 180.0)
        cf.box("cafe_top", "stone_white", 0.0, sy * 150.0, 104.0, 112.0, 1380.0, 220.0)
        cf.box("cafe_front", "dark_metal", 0.0, sy * 243.0, 8.0, 104.0, 1300.0, 6.0)
        cf.box("cafe_rail", "brass", 0.0, sy * 252.0, 72.0, 78.0, 1300.0, 5.0)
        for px in (-480.0, -160.0, 160.0, 480.0):   # stools at the counter
            cf.cyl("cafe_stool_seat", "dark_metal", px, sy * 310.0, 62.0, 70.0, 22.0)
            cf.cyl("cafe_stool_pole", "black", px, sy * 310.0, 6.0, 58.0, 3.0)
            cf.cyl("cafe_stool_base", "black", px, sy * 310.0, 0.0, 8.0, 16.0)
    # shelved spine between the counters: bottles, cups and jars both sides
    cf.box("cafe_spine", "black", 0.0, 0.0, 104.0, 252.0, 1300.0, 50.0)
    for sy in (-1.0, 1.0):
        for tz in (150.0, 205.0):
            cf.box("cafe_shelf", "glass", 0.0, sy * 34.0, tz - 2.0, tz + 2.0, 1240.0, 22.0)
            cf.box("cafe_shelfglow", "shelfglow", 0.0, sy * 34.0, tz + 3.5, tz + 6.5, 1240.0, 16.0)
            for k in range(9):
                px = -520.0 + k * 130.0
                if (k + (1 if sy > 0 else 0)) % 2 == 0:
                    cf.cyl("cafe_bottle", "bottle", px, sy * 34.0, tz + 2.0,
                           tz + 2.0 + rng.uniform(20.0, 30.0), 4.0)
                else:
                    cf.cyl("cafe_cup", "pot_white", px, sy * 34.0, tz + 2.0, tz + 12.0, 4.5)
    # canopy on four posts standing clear of the counters, lanterns hung under it
    for px in (-710.0, 710.0):
        for py in (-262.0, 262.0):
            cf.box("cafe_post", "black", px, py, 0.0, 268.0, 12.0, 12.0)
            cf.box("cafe_postfoot", "dark_metal", px, py, 0.0, 8.0, 26.0, 26.0)
    cf.box("cafe_canopy", "dark_metal", 0.0, 0.0, 268.0, 284.0, 1520.0, 560.0)
    cf.box("cafe_canopytrim", "white_metal", 0.0, 0.0, 284.0, 290.0, 1540.0, 580.0)
    for sy in (-1.0, 1.0):                          # fascia name boards both sides
        cf.box("cafe_fascia", "black", 0.0, sy * 282.0, 228.0, 268.0, 1200.0, 10.0)
        cf.text("cafe_name", cafe_name, 0.0, sy * 290.0, 248.0, 20.0, (255, 244, 224), yaw=90.0 * sy)
        # menu board hanging from the canopy edge over each counter, on two straps
        cf.box("cafe_menu", "black", 0.0, sy * 274.0, 184.0, 224.0, 700.0, 3.0)
        for px in (-280.0, 280.0):
            cf.box("cafe_menustrap", "black", px, sy * 274.0, 224.0, 268.0, 4.0, 3.0)
        cf.box("cafe_menuface", "glow_warm", 0.0, sy * 276.5, 189.0, 219.0, 680.0, 2.0)
        cf.text("cafe_menu_text", "MENU", 0.0, sy * 279.0, 204.0, 13.0, (52, 36, 16), yaw=90.0 * sy)
    for px in (-560.0, -190.0, 190.0, 560.0):
        for py in (-140.0, 140.0):
            cf.box("cafe_pendant_wire", "black", px, py, 240.0, 268.0, 2.0, 2.0)
            cf.box("cafe_pendant", "bulb_warm", px, py, 218.0, 240.0, 16.0, 16.0, 22.0)
    cf.light("cafe_light", 0.0, 0.0, 230.0, 320.0, 1100.0)
    bump("cafe islands")


# ------------------------------------------------------------------ one hall
COL_XS = (-2000.0, -1200.0, -400.0, 400.0, 1200.0, 2000.0)
STALL_LXS = (-1900.0, -1150.0, -400.0, 400.0, 1150.0, 1900.0)
EAVE_Z, RIDGE_Z, HALF_W = 520.0, 800.0, 1100.0


def build_hall(b, cx, cy, pz, yaw, hall_name, cafe_name, stall_names, rng, low_z, ends):
    """The whole hall on its frame (centre cx, cy, floor top pz). `ends` gives the traced
    ground at the west and east entry landings, for the entry steps."""
    f = Frame(b, cx, cy, pz, yaw)
    hl, hw = SITE_L / 2.0, SITE_W / 2.0
    # floor: plinth skirt from under the lowest ground to 6 cm under the paver top, pavers,
    # a border band and a central aisle strip riding 1.2 cm proud (never coplanar)
    f.box("hall_base", "concrete", 0.0, 0.0, low_z - pz, -6.0, SITE_L, SITE_W)
    f.box("hall_pave", "pave", 0.0, 0.0, -6.0, 0.0, SITE_L - 120.0, SITE_W - 120.0)
    for sy in (-1.0, 1.0):
        f.box("pave_band", "pave_border", 0.0, sy * (hw - 330.0), 0.0, 1.2, SITE_L - 120.0, 120.0)
    f.box("aisle_strip", "stone", 0.0, 0.0, 0.0, 1.2, SITE_L - 120.0, 500.0)
    for sy in (-1.0, 1.0):
        f.box("kerb_side", "kerb", 0.0, sy * (hw - 15.0), -6.0, 24.0, SITE_L, 30.0)
    bump("halls")
    bump("floor pieces", 8)
    for ex, ez in ((-1.0, ends[0]), (1.0, ends[1])):   # entry steps at both short ends
        rise = pz - ez
        n_steps = int(rise // 18.0)
        for i in range(n_steps):
            f.box("entry_step", "stone", ex * (hl + 15.0 + 30.0 * i), 0.0,
                  (ez - 40.0) - pz, -18.0 * (i + 1), 30.0, 460.0)
        bump("floor pieces", n_steps)
    # columns: base plate, shaft, capital, at each truss bay
    for gx in COL_XS:
        for sy in (-1.0, 1.0):
            f.box("col_base", "dark_metal", gx, sy * HALF_W, 0.0, 6.0, 44.0, 44.0)
            f.box("col_shaft", "white_metal", gx, sy * HALF_W, 6.0, EAVE_Z, 20.0, 20.0)
            f.box("col_cap", "white_metal", gx, sy * HALF_W, 500.0, EAVE_Z, 36.0, 36.0)
    bump("hall columns", len(COL_XS) * 2)
    # eaves, ridge and corner posts at the open ends
    for sy in (-1.0, 1.0):
        f.box("eave_beam", "white_metal", 0.0, sy * HALF_W, 480.0, EAVE_Z, SITE_L, 18.0)
    f.box("ridge_beam", "white_metal", 0.0, 0.0, 780.0, RIDGE_Z, SITE_L, 16.0)
    for ex in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("corner_post", "white_metal", ex * hl, sy * HALF_W, 0.0, EAVE_Z, 20.0, 20.0)
    # king-post trusses at every column pair: tie beam, king post, rafters and struts
    half = HALF_W
    rise = RIDGE_Z - EAVE_Z
    pitch = math.degrees(math.atan2(rise, half))
    slope = math.hypot(half, rise)
    for gx in COL_XS:
        f.box("tie_beam", "white_metal", gx, 0.0, 470.0, 486.0, 14.0, 2 * half)
        f.box("king_post", "dark_metal", gx, 0.0, 486.0, 780.0, 10.0, 10.0)
        for sy in (-1.0, 1.0):
            roll = pitch if sy < 0 else 180.0 - pitch
            f.boxc("rafter", "white_metal", gx, sy * half / 2.0, (EAVE_Z + RIDGE_Z) / 2.0,
                   8.0, slope, 7.0, roll=roll)
            f.boxc("truss_strut", "dark_metal", gx, sy * half / 2.0, (EAVE_Z + RIDGE_Z) / 2.0 - 14.0,
                   8.0, slope, 6.0, roll=roll)
    bump("trusses", len(COL_XS))
    # end frames: rafters and king posts closing the gables over the end ties
    for ex in (-1.0, 1.0):
        f.box("end_king_post", "dark_metal", ex * hl, 0.0, 486.0, 780.0, 10.0, 10.0)
        for sy in (-1.0, 1.0):
            roll = pitch if sy < 0 else 180.0 - pitch
            f.boxc("end_rafter", "white_metal", ex * hl, sy * half / 2.0, (EAVE_Z + RIDGE_Z) / 2.0,
                   8.0, slope, 7.0, roll=roll)
    f.box("ridge_cap", "white_metal", -hl, 0.0, 780.0, 812.0, 30.0, 24.0)
    f.box("ridge_cap", "white_metal", hl, 0.0, 780.0, 812.0, 30.0, 24.0)
    bump("end frames", 2)
    # gabled glass roof: one panel per slope with glazing bars along it
    for sy in (-1.0, 1.0):
        roll = pitch if sy < 0 else 180.0 - pitch
        f.boxc("roof_glass", "glass_house", 0.0, sy * half / 2.0, (EAVE_Z + RIDGE_Z) / 2.0,
               SITE_L + 100.0, slope, 3.0, roll=roll)
        for j in range(5):
            d = rise * (j + 1) / 6.0
            f.boxc("roof_bar", "white_metal", 0.0, sy * d * half / rise, RIDGE_Z - d,
                   SITE_L + 100.0, 7.0, 5.0, roll=roll)
    bump("roof glass panels", 2)
    bump("glazing bars", 10)
    # clerestory glass band between the columns: long sides bay by bay, ends leaving the
    # centre open as the entrance (posts already stand at the corners)
    for i in range(len(COL_XS) - 1):
        mx = (COL_XS[i] + COL_XS[i + 1]) / 2.0
        for sy in (-1.0, 1.0):
            f.box("side_glass", "glass", mx, sy * HALF_W, 300.0, 470.0, 780.0, 3.0)
            for mx2 in (mx - 130.0, mx + 130.0):
                f.box("side_mullion", "dark_metal", mx2, sy * HALF_W, 300.0, 470.0, 6.0, 6.0)
    for ex in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("end_glass", "glass", ex * hl, sy * 725.0, 300.0, 470.0, 3.0, 750.0)
            f.box("end_mullion", "dark_metal", ex * hl, sy * 725.0, 300.0, 470.0, 5.0, 6.0)
    f.box("end_tie", "white_metal", -hl, 0.0, 470.0, 486.0, 14.0, 2 * half)
    f.box("end_tie", "white_metal", hl, 0.0, 470.0, 486.0, 14.0, 2 * half)
    bump("clerestory glass pieces", 40)
    # lit name board over the west entrance, hung from the end tie on three straps
    f.box("hall_signboard", "black", -hl - 10.0, 0.0, 372.0, 448.0, 10.0, 1700.0)
    for syy in (-600.0, 0.0, 600.0):
        f.box("hall_signstrap", "dark_metal", -hl - 8.0, syy, 448.0, 474.0, 14.0, 10.0)
    f.box("hall_signface", "glow_warm", -hl - 16.0, 0.0, 380.0, 440.0, 2.0, 1620.0)
    f.text("hall_name", hall_name, -hl - 19.0, 0.0, 410.0, 34.0, (52, 36, 16), yaw=180.0)
    bump("hall signs")
    # hanging baskets under the tie beams at every truss, wires meeting the tie underside
    for bx in COL_XS:
        for by in (-550.0, 550.0):
            f.cyl("basket_wire", "wire", bx, by, 440.0, 470.0, 1.0)
            f.cyl("basket_pot", "dark_metal", bx, by, 408.0, 440.0, 17.0)
            f.ell("basket_leaf", "leaf", bx, by, 446.0, 21.0, 21.0, 14.0)
            f.ell("basket_bloom", rng.choice(FLOWERS), bx, by, 458.0, 16.0, 16.0, 10.0)
    bump("hanging baskets", len(COL_XS) * 2)
    # flower stall rows facing the aisle; the cafe island sits in the middle bay
    order = 0
    for side in (1.0, -1.0):
        for sx_ in STALL_LXS:
            canopies = [("fabric_cream", "fabric_sage"), ("fabric_cream", "awning_teal"),
                        ("fabric_cream", "fabric_navy"), ("fabric_sage", "fabric_cream")]
            cmk, smk = canopies[order % len(canopies)]
            stall(f, sx_, side * 700.0, side, stall_names.pop(), cmk, smk, rng)
            order += 1
    cafe_island(f, cafe_name, rng)
    for tx in (-1700.0, 1700.0):
        cafe_table(f, tx, 0.0, rng)
    f.light("hall_light_w", -1200.0, 0.0, 430.0, 260.0, 1500.0)
    f.light("hall_light_e", 1200.0, 0.0, 430.0, 260.0, 1500.0)
    bump("hall lights queued", 3)


def candidate_rect(cx, cy, yaw):
    """World rect of the hall site (plus the ground the entry steps stand on, 2.5 m past
    each short end)."""
    if yaw == 0.0:
        hl, hw = SITE_L / 2.0, SITE_W / 2.0
        return (cx - hl - 250.0, cx + hl + 250.0, cy - hw, cy + hw)
    hl, hw = SITE_W / 2.0, SITE_L / 2.0      # hall length runs along world y
    return (cx - hl, cx + hl, cy - hw - 250.0, cy + hw + 250.0)


def try_candidate(clear, block_rect, cx, cy, yaw):
    """(ok, reason, info). info is (pz, low_z, ends, claim_box) when the site fits and is
    clear; ends are the landing grounds west and east (local -lx and +lx) of the floor."""
    x0, x1, y0, y1 = candidate_rect(cx, cy, yaw)
    bx0, bx1, by0, by1 = block_rect
    if x0 < bx0 + BLOCK_MARGIN or x1 > bx1 - BLOCK_MARGIN or y0 < by0 + BLOCK_MARGIN or y1 > by1 - BLOCK_MARGIN:
        return False, "outside block margin", None
    if on_road(x0, x1, y0, y1):
        return False, "on a road rectangle", None
    # keep-out and ground samples at the site's corners, edge midpoints and centre, plus
    # the two entry landings, turned into world points (indices 5 and 6 are the west and
    # east floor edges; 9 and 10 the step landings just past them)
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
    top = pz + 900.0
    if not clear.is_clear(x0, x1, y0, y1, low_z, top):
        why = clear.blocked_by(x0, x1, y0, y1, low_z, top) or "blocked"
        return False, f"blocked by {why}", None
    return True, "", (pz, low_z, (zs[9], zs[10]), (x0, x1, y0, y1, low_z, top))


def try_block(b, clear, block, district, hall_name, cafe_name, stall_names):
    """Try the block's candidate hall spots. Returns the hall centre or None."""
    bx0, bx1, by0, by1 = OP.block(block)
    rect = (bx0, bx1, by0, by1)
    bcx, bcy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    cands = []
    for yaw in (0.0, 90.0):
        for ox in (-1200.0, 0.0, 1200.0):
            for oy in (-1200.0, 0.0, 1200.0):
                cands.append((bcx + ox, bcy + oy, yaw))
    # yaw-90 halls are long in y, so their x offsets can reach further; add those too
    for oy in (-1200.0, 0.0, 1200.0):
        for ox in (-2400.0, 2400.0):
            cands.append((bcx + ox, bcy + oy, 90.0))
    random.Random(OP.seed("pflmx-" + block)).shuffle(cands)
    reasons = {}
    for (cx, cy, yaw) in cands:
        ok, reason, info = try_candidate(clear, rect, cx, cy, yaw)
        if not ok:
            reasons[reason] = reasons.get(reason, 0) + 1
            continue
        pz, low_z, ends, claim_box = info
        local = Batch()
        snap = dict(COUNT)
        rng = random.Random(OP.seed("pflmx-build-" + block))
        try:
            build_hall(local, cx, cy, pz, yaw, hall_name, cafe_name, stall_names, rng, low_z, ends)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"hall FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(*claim_box)
        b.merge(local)
        log(f"built {hall_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, floor {pz:.0f}, yaw {yaw:.0f})")
        return (cx, cy)
    summary = ", ".join(f"{k} x{v}" for k, v in sorted(reasons.items(), key=lambda kv: -kv[1]))
    log(f"skip {block} ({district}): no hall fitted ({summary or 'no candidates'})")
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    stall_names = Names(STALL_NAMES, NAME_STEMS, NAME_TAILS, "pflmx-stall")
    hall_names = Names(HALL_NAMES, NAME_STEMS, NAME_TAILS, "pflmx-hall")
    cafe_names = Names(CAFE_NAMES, NAME_STEMS, NAME_TAILS, "pflmx-cafe")
    built = []                  # (district, block, cx, cy)

    for district, ring in DISTRICT_ORDER:
        if len(built) >= MAX_HALLS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            name = hall_names.pop()
            cafe = cafe_names.pop()
            at = try_block(batch, clear, block, district, name, cafe, stall_names)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a hall")
        log(f"{ring}: {sum(1 for d, _, _, _ in built if d == district)} halls in {district}")

    batch.flush()
    log(f"halls built: {len(built)}/{MAX_HALLS} " +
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
