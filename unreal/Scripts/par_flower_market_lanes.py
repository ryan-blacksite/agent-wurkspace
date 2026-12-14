"""par_flower_market_lanes: Flower market lanes (job 1053 of the office swarm).

SWARM.md job table, row 1053, word for word:
"| 1053 | `par_flower_market_lanes` | Flower market lanes: lanes of flower stalls under pergolas
with cafes and benches | `pfmlx_` | `City/Paradise/FlowerLanes` |  | open |"

Governing text (RULES.md, "City build-out rules"): additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing usable. Never on Ryan's tower, never inside another job's footprint, never on a road,
sidewalk or crossing, clear of the River Walk keep-out, never on water. No people, no real brands.

What it builds (label prefix pfmlx_, folder City/Paradise/FlowerLanes; its own materials in
/Game/City/Paradise/FlowerLanes, engine shapes only, instanced one actor per part, nothing hidden,
nothing removed except its own prefix):
- Up to two flower market lane complexes, one per district, on the first block interior with a
  fitting, fully clear site: districts gardens (ring 2), market (ring 3), oldtown (ring 2), then
  wellness (ring 2) and music (ring 3) as fallbacks, blocks tried in seed order. Each complex is
  50 x 34 m (plus entry steps) and stays at least 6 m inside its block line, on dry traced land
  varying at most 220 cm, `Clearance.is_clear` over the whole footprint and its full height, then
  claimed. A district with no fitting block logs that and moves on; a complex that fails while
  building is skipped whole, never half-built.
- Each complex: a paved stone floor on a plinth skirt from under the lowest traced ground, kerb
  ring with entry gaps and entry steps at both short ends, a lit gateway name board at each end,
  and three lanes running the length of the site between four rows of flower stalls. Each row
  stands under its own pergola: white-metal posts and longitudinal beams, cross rafters and
  purlins overhead, vine garlands along the front beam and hanging flower baskets over the lane.
  22 flower stalls (stone counters with battened fronts, two pot shelves, a lit name board hung
  from the pergola beam, five steel buckets of blooms in front of each counter), two of the
  inner-row stalls given over to cafes (counter, shelved back spine with bottles and cups, a lit
  menu board, stools, cafe tables with chairs and parasols in the lane beside them), benches in
  the lanes facing the stalls, corner planters with shrubs and flowers, and string lights across
  the lanes. Warm shadowless lights. No people, no real brands, no browns.

Run in the live editor (PC session only, after the ring 2 / ring 3 districts it sits between):
    py "Scripts/par_flower_market_lanes.py"
Log: par_flower_market_lanes.txt next to this script. Safe to re-run: it builds its own materials
first (reused when already present, so a failure there stops the run before anything is touched),
then destroys every pfmlx_ actor and rebuilds the same complexes on the same blocks.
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

P = "pfmlx_"
FOLDER = "City/Paradise/FlowerLanes"
ASSETS = "/Game/City/Paradise/FlowerLanes"

# Own materials, created once in this job's folder (flat PBR, city_rooftops.py's recipe via
# par_sky_pools.py). A material that already exists is reused as it stands.
# key -> (asset name, linear rgb, roughness, metallic, emissive factor or None)
MAT_SPECS = {
    "pave": ("M_Pfmlx_Paver", (0.58, 0.56, 0.52), 0.82, 0.0, None),
    "inlay": ("M_Pfmlx_Inlay", (0.27, 0.28, 0.27), 0.72, 0.0, None),
    "concrete": ("M_Pfmlx_Concrete", (0.42, 0.42, 0.41), 0.88, 0.0, None),
    "kerb": ("M_Pfmlx_Kerb", (0.52, 0.52, 0.51), 0.80, 0.0, None),
    "stone_white": ("M_Pfmlx_WhiteStone", (0.80, 0.79, 0.76), 0.38, 0.0, None),
    "stone_mid": ("M_Pfmlx_MidStone", (0.55, 0.54, 0.51), 0.62, 0.0, None),
    "pergola": ("M_Pfmlx_PergolaMetal", (0.76, 0.77, 0.78), 0.35, 0.85, None),
    "dark_metal": ("M_Pfmlx_DarkMetal", (0.055, 0.055, 0.06), 0.45, 0.80, None),
    "black": ("M_Pfmlx_Black", (0.018, 0.018, 0.02), 0.60, 0.20, None),
    "brass": ("M_Pfmlx_Brass", (0.52, 0.36, 0.11), 0.30, 1.0, None),
    "steel": ("M_Pfmlx_Steel", (0.58, 0.59, 0.60), 0.28, 1.0, None),
    "fabric_cream": ("M_Pfmlx_FabricCream", (0.83, 0.78, 0.66), 0.92, 0.0, None),
    "fabric_sage": ("M_Pfmlx_FabricSage", (0.42, 0.52, 0.40), 0.92, 0.0, None),
    "leaf": ("M_Pfmlx_Leaf", (0.09, 0.30, 0.08), 0.92, 0.0, None),
    "shrub": ("M_Pfmlx_Shrub", (0.06, 0.23, 0.07), 0.96, 0.0, None),
    "soil": ("M_Pfmlx_Soil", (0.045, 0.05, 0.04), 1.0, 0.0, None),
    "flower_white": ("M_Pfmlx_FlowerWhite", (0.90, 0.88, 0.82), 0.70, 0.0, 0.15),
    "flower_red": ("M_Pfmlx_FlowerRed", (0.72, 0.07, 0.09), 0.70, 0.0, 0.20),
    "flower_pink": ("M_Pfmlx_FlowerPink", (0.90, 0.42, 0.58), 0.70, 0.0, 0.20),
    "flower_gold": ("M_Pfmlx_FlowerGold", (0.93, 0.60, 0.07), 0.70, 0.0, 0.25),
    "flower_purple": ("M_Pfmlx_FlowerPurple", (0.40, 0.24, 0.68), 0.70, 0.0, 0.20),
    "glow_warm": ("M_Pfmlx_GlowWarm", (1.0, 0.60, 0.28), 0.40, 0.0, 3.2),
    "glow_white": ("M_Pfmlx_GlowWhite", (1.0, 0.94, 0.84), 0.40, 0.0, 2.2),
    "bulb": ("M_Pfmlx_BulbWarm", (1.0, 0.74, 0.40), 0.40, 0.0, 3.5),
    "glass_pale": ("M_Pfmlx_PaleGlass", (0.52, 0.62, 0.62), 0.12, 0.10, None),
    "bottle": ("M_Pfmlx_Bottle", (0.05, 0.19, 0.08), 0.20, 0.0, 0.30),
    "tabletop": ("M_Pfmlx_TableTop", (0.83, 0.83, 0.82), 0.32, 0.0, None),
}
FLOWERS = ["flower_white", "flower_red", "flower_pink", "flower_gold", "flower_purple"]

LANE_NAMES = ["The Flower Lanes", "Petal Lane Market", "The Blossom Rows", "Iris Walk Market",
              "The Marigold Lanes", "The Garden Rows"]
CAFE_NAMES = ["Cafe Marigold", "The Orchid Cup", "Petal & Cream", "Cafe Fern",
              "The Wildflower Table", "Morning Bloom Cafe"]
STALL_NAMES = ["Iris & Aster", "The Rose Cart", "Lily & Lark", "The Tulip Tin",
               "Peony & Poppy", "The Dahlia Stand", "Wren & Willow Flowers", "The Violet Box",
               "Anemone & Ash", "The Marigold Cart", "Jasmine Row", "The Bluebell Stand",
               "Camellia & Co", "The Snapdragon Stall", "Heather & Fern", "The Gardenia Cart",
               "Poppy & Pine", "The Lilac Cart", "Aster & Alder", "The Peony Basket",
               "Fern & Floret", "The Zinnia Stand", "Rowan & Rose", "The Crocus Box"]
NAME_STEMS = ["Alder", "Bramble", "Clover", "Ember", "Fern", "Hazel", "Iris", "Juniper",
              "Linden", "Marlow", "Sorrel", "Wren"]
NAME_TAILS = ["Flower Lanes", "Petal Lanes", "Blossom Rows", "Market Lanes"]

# (district, ring label) tried in order; at most one complex per district, two complexes total.
DISTRICT_ORDER = [("gardens", "ring 2"), ("market", "ring 3"), ("oldtown", "ring 2"),
                  ("wellness", "ring 2"), ("music", "ring 3")]
SITE_L, SITE_W = 5000.0, 3400.0       # one complex, 50 x 34 m (length along local x)
BLOCK_MARGIN = 600.0                  # complex stays this far inside the block line
FLAT_TOL = 220.0                      # max ground spread under a complex (cm)
WATER_TOL = 5.0
ROAD_PAD = 100.0                      # complex must clear every road rectangle by this much
MAX_COMPLEXES = 2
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
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

# Every carriageway rectangle in the plan (downtown, outskirts, ring 2, ring 3): a complex site
# must not overlap any of them, grown by ROAD_PAD. This is the "never on roads" check, on top of
# staying inside a block (blocks already exclude streets and sidewalks).
ROADS = (list(CP.AVENUES) + list(CP.CROSS_STREETS) + [CP.PASEO_ROAD, OP.PASEO_NORTH]
         + list(OP.NEW_AVENUES) + list(OP.NEW_CROSS_STREETS)
         + list(OP.RING2_AVENUES) + list(OP.RING2_CROSS_STREETS)
         + list(OP.RING3_AVENUES) + list(OP.RING3_CROSS_STREETS))


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ own materials
def _mat_asset(name):
    """(material, fresh): load this job's material if it is already there, else create it in
    this job's folder (fresh graph built by build_materials)."""
    path = ASSETS + "/" + name
    if eal.does_asset_exist(path):
        m = unreal.load_asset(path)
        if m is not None:
            return m, False
    m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    return m, True


def build_materials():
    """This job's own flat PBR materials in /Game/City/Paradise/FlowerLanes (par_sky_pools'
    recipe). Runs before anything is touched, so a failure stops the run clean."""
    for mesh in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(mesh) is None:
            raise RuntimeError(f"required engine mesh missing: {mesh}")
    for key, (name, rgb, rough, metal, emit) in MAT_SPECS.items():
        m, fresh = _mat_asset(name)
        if fresh:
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
                e.set_editor_property("constant",
                                      unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
                mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
            mel.recompile_material(m)
        M[key] = m
    log(f"materials: {len(M)} own materials in {ASSETS} loaded/created, none shared touched")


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
    try:
        mat_name = mat.get_name() if mat is not None else None
    except Exception:  # noqa: BLE001
        mat_name = None
    if mat_name is not None and mat_name not in _flagged:
        _flagged.add(mat_name)
        try:
            mat.set_editor_property("used_with_instanced_static_meshes", True)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {mat_name}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "flower", "glass")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A complex builds into its own Batch, merged only
    when the whole complex succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MAT_SPECS:
            raise KeyError(f"material key {mk!r} is not in MAT_SPECS")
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

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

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
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * ly + math.cos(r) * ly


class Frame:
    """A local frame: lx along the complex, ly across it, z up from oz. Parts take z0..z1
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


def parasol(f, lx, ly, mk):
    """A freestanding parasol: weighted base, pole and a fabric cone canopy on top."""
    f.cyl("par_base", "dark_metal", lx, ly, 0.0, 8.0, 16.0)
    f.cyl("par_pole", "black", lx, ly, 8.0, 238.0, 2.5)
    f.cone("par_canopy", mk, lx, ly, 244.0, 52.0, 115.0)
    f.cyl("par_rim", mk, lx, ly, 217.0, 219.0, 115.0)
    f.cyl("par_finial", "brass", lx, ly, 268.0, 282.0, 2.6)
    bump("parasols")


def cafe_table(f, lx, ly, rng, mk):
    """A round cafe table with a parasol and two chairs facing it across the lane."""
    f.cyl("ctable_top", "tabletop", lx, ly, 72.0, 78.0, 48.0)
    f.cyl("ctable_pole", "steel", lx, ly, 8.0, 72.0, 4.0)
    f.cyl("ctable_base", "dark_metal", lx, ly, 0.0, 8.0, 26.0)
    f.cyl("ctable_cup", "stone_white", lx + 16.0, ly + 9.0, 78.0, 86.0, 4.0)
    f.ell("ctable_bloom", rng.choice(FLOWERS), lx - 18.0, ly - 11.0, 84.0, 9.0, 9.0, 7.0)
    parasol(f, lx, ly, mk)
    cafe_chair(f, lx - 92.0, ly, 0.0)
    cafe_chair(f, lx + 92.0, ly, 180.0)
    bump("cafe tables")


def bench(f, lx, ly, yaw):
    """A lane bench facing local +ly: stone cheeks, three seat slats, a slatted back on
    dark-metal posts. Length runs along local x."""
    bf = f.sub(lx, ly, yaw, 0.0)
    for px in (-82.0, 82.0):
        bf.box("bench_cheek", "stone_mid", px, 0.0, 0.0, 44.0, 10.0, 56.0)
        bf.box("bench_post", "dark_metal", px, -30.0, 44.0, 92.0, 6.0, 6.0)
    for off in (-17.0, 0.0, 17.0):
        bf.box("bench_seat", "stone_white", 0.0, off, 44.0, 50.0, 200.0, 13.0)
    bf.box("bench_rail", "dark_metal", 0.0, -30.0, 52.0, 56.0, 176.0, 5.0)
    bf.box("bench_back1", "stone_white", 0.0, -32.0, 64.0, 74.0, 200.0, 5.0)
    bf.box("bench_back2", "stone_white", 0.0, -32.0, 80.0, 90.0, 200.0, 5.0)
    bump("benches")


def planter(f, rng, lx, ly):
    """A round planter with soil, three shrubs and a ring of flowers, on the pad."""
    f.cyl("plinth", "stone_mid", lx, ly, -2.0, 8.0, 58.0)
    f.cyl("pl_body", "pergola", lx, ly, 8.0, 54.0, 50.0)
    f.cyl("pl_lip", "stone_white", lx, ly, 54.0, 62.0, 55.0)
    f.cyl("pl_soil", "soil", lx, ly, 62.0, 64.0, 46.0)
    f.ell("pl_shrub", "shrub", lx, ly, 92.0, 30.0, 30.0, 28.0)
    for a, d in ((40.0, 24.0), (220.0, 24.0)):
        x, y = rel(lx, ly, a, d, 0.0)
        f.ell("pl_shrub", "shrub", x, y, 84.0, 20.0, 20.0, 18.0)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0 + 20.0, 38.0, 0.0)
        f.ell("pl_flower", rng.choice(FLOWERS), x, y, 70.0, 7.0, 7.0, 5.0)
    bump("planters")


def lantern_string(b, p0, p1, sag=42.0, step=210.0):
    """A sagging wire with warm bulbs between two world points, well over head height."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(3, int(math.ceil(ln / step)))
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
        b.box("string_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.2, 1.2, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for p in pts[1:-1]:
        b.cyl("string_drop", "black", p[0], p[1], p[2] - 7.0, p[2], 0.9)
        b.ell("string_bulb", "bulb", p[0], p[1], p[2] - 13.0, 4.5, 4.5, 6.0)
    bump("string light spans")
    bump("string bulbs", max(0, len(pts) - 2))


# ------------------------------------------------------------------ pergola, stall, cafe
def pergola_row(f, row_ly, fs, rng):
    """One long pergola over a stall row: posts at every bay, beams along the row, cross
    rafters and purlins overhead, vine garlands along the front beam and hanging baskets
    over the lane in front of each stall bay."""
    front_ly = row_ly + fs * 175.0
    back_ly = row_ly - fs * 175.0
    post_lxs = [-2400.0 + i * 800.0 for i in range(7)]
    for px in post_lxs:
        for py in (front_ly, back_ly):
            f.box("perg_base", "dark_metal", px, py, 0.0, 8.0, 30.0, 30.0)
            f.box("perg_post", "pergola", px, py, 0.0, 330.0, 14.0, 14.0)
            f.box("perg_cap", "dark_metal", px, py, 314.0, 330.0, 22.0, 22.0)
    for py in (front_ly, back_ly):
        f.box("perg_beam", "pergola", 0.0, py, 330.0, 346.0, 4920.0, 16.0)
    for rx in range(-2400, 2401, 120):
        f.box("perg_rafter", "pergola", float(rx), row_ly, 346.0, 356.0, 10.0, 470.0)
    for py in (row_ly - 115.0, row_ly + 115.0):
        f.box("perg_purlin", "dark_metal", 0.0, py, 356.0, 364.0, 4920.0, 10.0)
    bump("pergola rows")
    bump("pergola posts", len(post_lxs) * 2)
    bump("pergola rafters", 41)
    # vine garland along the front beam, flowers every other tuft
    for i, gx in enumerate(range(-2320, 2321, 160)):
        f.ell("vine_leaf", "leaf", float(gx), front_ly + fs * 12.0, 322.0, 30.0, 18.0, 15.0)
        if i % 2 == 0:
            f.ell("vine_flower", rng.choice(FLOWERS), float(gx) + 40.0, front_ly + fs * 16.0,
                  308.0, 11.0, 11.0, 9.0)
    bump("vine tufts", 30)
    # hanging baskets under the front beam over each stall bay
    for bx in STALL_LXS:
        by = front_ly
        f.cyl("basket_wire", "black", bx, by, 272.0, 330.0, 1.1)
        f.cyl("basket_pot", "dark_metal", bx, by, 240.0, 272.0, 16.0)
        f.ell("basket_leaf", "leaf", bx, by, 280.0, 20.0, 20.0, 13.0)
        f.ell("basket_bloom", rng.choice(FLOWERS), bx, by, 291.0, 15.0, 15.0, 10.0)
    bump("hanging baskets", len(STALL_LXS))


def hung_board(f, lx, ly, fs, name, z0, z1, sx, text_size):
    """A lit name board hung from the pergola front beam (beam underside z 330) on two straps,
    its face proud of the board toward the lane (fs)."""
    sf = f.sub(lx, ly, 0.0, 0.0)
    sf.box("board", "black", 0.0, 0.0, z0, z1, sx, 4.0)
    for px in (-sx / 2.0 + 40.0, sx / 2.0 - 40.0):
        sf.box("board_strap", "black", px, 0.0, z1, 330.0, 4.0, 4.0)
    sf.box("board_face", "glow_white", 0.0, fs * 3.0, z0 + 5.0, z1 - 5.0, sx - 20.0, 2.0)
    sf.text("board_name", name, 0.0, fs * 5.0, (z0 + z1) / 2.0, text_size, (48, 34, 16), yaw=90.0 * fs)
    bump("hung name boards")


def stall(f, lx, ly, side, name, rng):
    """One flower stall under the pergola, front facing the lane (fs = -side in local ly):
    stone counter with battened front, two pot shelves at the back, a crate under the shelf
    and five buckets of blooms in front of the counter."""
    fs = -side
    sf = f.sub(lx, ly, 0.0, 0.0)
    sf.box("stall_counter", "stone_mid", 0.0, fs * 20.0, 0.0, 88.0, 520.0, 180.0)
    sf.box("stall_top", "stone_white", 0.0, fs * 20.0, 88.0, 96.0, 540.0, 200.0)
    sf.box("stall_front", "dark_metal", 0.0, fs * 113.0, 6.0, 88.0, 520.0, 6.0)
    for i in range(9):
        sf.box("stall_batten", "fabric_cream", -240.0 + i * 60.0, fs * 118.0, 10.0, 84.0, 14.0, 3.0)
    for px in (-257.0, 257.0):
        sf.box("stall_end", "dark_metal", px, fs * 20.0, 6.0, 88.0, 6.0, 180.0)
    sf.box("stall_kick", "black", 0.0, fs * 108.0, 0.0, 6.0, 512.0, 4.0)
    # back unit: uprights and two shelves of potted plants, clear of the counter top
    for px in (-240.0, 240.0):
        sf.box("stall_shelf_leg", "black", px, -fs * 105.0, 0.0, 190.0, 8.0, 8.0)
    for zi, tz in enumerate((120.0, 180.0)):
        sf.box("stall_shelf", "stone_white", 0.0, -fs * 105.0, tz, tz + 6.0, 500.0, 36.0)
        for k in range(4):
            px = -180.0 + k * 120.0
            sf.cyl("stall_pot", "stone_white" if k % 2 == 0 else "stone_mid", px, -fs * 105.0,
                   tz + 6.0, tz + 28.0, 15.0)
            sf.ell("stall_plant", "shrub" if (k + zi) % 2 else "leaf", px, -fs * 105.0,
                   tz + 44.0, 19.0, 19.0, 17.0)
            if k % 2 == 0:
                sf.ell("stall_shelfbloom", FLOWERS[(k + zi) % len(FLOWERS)], px + 14.0, -fs * 105.0,
                       tz + 52.0, 10.0, 10.0, 8.0)
    sf.box("stall_crate", "stone_mid", -150.0, -fs * 80.0, 0.0, 30.0, 90.0, 60.0)
    sf.ell("stall_crateleaf", "leaf", -150.0, -fs * 80.0, 40.0, 26.0, 20.0, 12.0)
    hung_board(sf, 0.0, fs * 175.0, fs, name, 236.0, 272.0, 440.0, 11.0)
    for k in range(5):
        px = -200.0 + k * 100.0
        sf.cyl("bucket", "steel", px, fs * 185.0, 0.0, 42.0, 16.0)
        sf.ell("bucket_leaf", "leaf", px, fs * 185.0, 56.0, 18.0, 18.0, 13.0)
        sf.ell("bucket_bloom", FLOWERS[(k + int(abs(lx)) // 800) % len(FLOWERS)],
               px, fs * 185.0, 70.0, 17.0, 17.0, 14.0)
    bump("flower stalls")
    bump("flower buckets", 5)


def cafe(f, lx, ly, side, name, rng):
    """A cafe kiosk in place of one inner-row stall, facing the central lane: stone counter
    with a brass rail, a shelved spine with bottles and cups, stools at the counter, a lit
    menu/name board hung from the pergola beam, and two cafe tables with parasols beside it
    in the lane."""
    fs = -side
    cf = f.sub(lx, ly, 0.0, 0.0)
    cf.box("cafe_counter", "stone_mid", 0.0, fs * 20.0, 0.0, 96.0, 520.0, 180.0)
    cf.box("cafe_top", "stone_white", 0.0, fs * 20.0, 96.0, 104.0, 540.0, 200.0)
    cf.box("cafe_front", "dark_metal", 0.0, fs * 113.0, 8.0, 96.0, 520.0, 6.0)
    cf.box("cafe_rail", "brass", 0.0, fs * 120.0, 70.0, 76.0, 520.0, 4.0)
    for px in (-257.0, 257.0):
        cf.box("cafe_end", "dark_metal", px, fs * 20.0, 6.0, 96.0, 6.0, 180.0)
    # shelved spine at the back, shelves facing the lane, bottles and cups along them
    cf.box("cafe_spine", "black", 0.0, -fs * 112.0, 104.0, 216.0, 520.0, 36.0)
    for tz in (140.0, 186.0):
        cf.box("cafe_shelf", "glass_pale", 0.0, -fs * 88.0, tz, tz + 4.0, 480.0, 22.0)
        for k in range(7):
            px = -180.0 + k * 60.0
            if k % 2 == 0:
                cf.cyl("cafe_bottle", "bottle", px, -fs * 88.0, tz + 4.0, tz + 4.0 + rng.uniform(20.0, 30.0), 4.5)
            else:
                cf.cyl("cafe_cup", "stone_white", px, -fs * 88.0, tz + 4.0, tz + 15.0, 4.5)
    cf.box("cafe_shelfglow", "glow_warm", 0.0, -fs * 75.0, 182.0, 186.0, 480.0, 4.0)
    hung_board(cf, 0.0, fs * 175.0, fs, name, 226.0, 286.0, 460.0, 16.0)
    # stools along the counter in the lane
    for px in (-180.0, 0.0, 180.0):
        cf.cyl("cafe_stool_seat", "dark_metal", px, fs * 215.0, 62.0, 70.0, 22.0)
        cf.cyl("cafe_stool_pole", "black", px, fs * 215.0, 6.0, 58.0, 3.0)
        cf.cyl("cafe_stool_base", "black", px, fs * 215.0, 0.0, 8.0, 16.0)
    for i, off in enumerate((-335.0, 335.0)):
        cafe_table(cf, off, fs * 250.0, rng, "fabric_cream" if i == 0 else "fabric_sage")
    cf.light("cafe_light", 0.0, fs * 120.0, 250.0, 200.0, 1000.0)
    bump("cafes")
    bump("cafe lights queued")


# ------------------------------------------------------------------ gateways and one complex
def gateway(f, ex, lane_name):
    """An entry gateway across the central lane at one short end: two posts, a header board
    with the lit lane name facing the entry, and a hanging lantern at each post."""
    gx = ex * 2450.0
    face_yaw = 180.0 if ex < 0 else 0.0
    for sy in (-260.0, 260.0):
        f.box("gw_base", "dark_metal", gx, sy, 0.0, 10.0, 34.0, 34.0)
        f.box("gw_post", "pergola", gx, sy, 10.0, 372.0, 16.0, 16.0)
        f.box("gw_collar", "brass", gx, sy, 344.0, 360.0, 22.0, 22.0)
        f.cyl("gw_rod", "black", gx - ex * 20.0, sy, 238.0, 300.0, 1.2)
        f.ell("gw_lantern", "bulb", gx - ex * 20.0, sy, 224.0, 11.0, 11.0, 14.0)
    f.box("gw_board", "black", gx, 0.0, 300.0, 372.0, 10.0, 560.0)
    f.box("gw_face", "glow_warm", gx + ex * 6.0, 0.0, 308.0, 364.0, 2.0, 520.0)
    f.text("gw_name", lane_name, gx + ex * 9.0, 0.0, 336.0, 27.0, (52, 36, 16), yaw=face_yaw)
    bump("gateway signs")


ROW_LYS = (-1250.0, -450.0, 450.0, 1250.0)
STALL_LXS = (-2000.0, -1200.0, -400.0, 400.0, 1200.0, 2000.0)
CAFE_SLOTS = {(450.0, 400.0), (-450.0, -400.0)}     # (row ly, stall lx) given over to cafes


def build_complex(b, cx, cy, pz, yaw, lane_name, stall_names, cafe_names, rng, low_z, ends):
    """The whole lane complex on its frame (centre cx, cy, floor top pz). `ends` gives the
    traced ground at the west and east entry landings, for the entry steps."""
    f = Frame(b, cx, cy, pz, yaw)
    hl, hw = SITE_L / 2.0, SITE_W / 2.0
    # floor: plinth skirt from under the lowest ground to 6 cm under the paver top, pavers,
    # dark inlay strips down the three lanes riding 1.2 cm proud (never coplanar), kerb ring
    # with entry gaps at both short ends
    f.box("base", "concrete", 0.0, 0.0, low_z - pz, -6.0, SITE_L, SITE_W)
    f.box("pave", "pave", 0.0, 0.0, -6.0, 0.0, SITE_L - 120.0, SITE_W - 120.0)
    for ly in (-850.0, 0.0, 850.0):
        f.box("lane_inlay", "inlay", 0.0, ly, 0.0, 1.2, SITE_L - 120.0, 320.0)
    for sy in (-1.0, 1.0):
        f.box("kerb_side", "kerb", 0.0, sy * (hw - 15.0), -6.0, 24.0, SITE_L, 30.0)
        f.box("kerb_end_w", "kerb", -(hl - 15.0), sy * 980.0, -6.0, 24.0, 30.0, 1440.0)
        f.box("kerb_end_e", "kerb", (hl - 15.0), sy * 980.0, -6.0, 24.0, 30.0, 1440.0)
    bump("complexes")
    bump("floor pieces", 11)
    gateway(f, -1.0, lane_name)
    gateway(f, 1.0, lane_name)
    for ex, ez in ((-1.0, ends[0]), (1.0, ends[1])):   # entry steps at both short ends
        rise = pz - ez
        n_steps = int(rise // 18.0)
        for i in range(n_steps):
            f.box("entry_step", "stone_mid", ex * (hl + 15.0 + 30.0 * i), 0.0,
                  (ez - 40.0) - pz, -18.0 * (i + 1), 30.0, 460.0)
        bump("floor pieces", n_steps)
    # stall rows under their pergolas; two inner stalls become cafes
    for row_ly in ROW_LYS:
        side = 1.0 if row_ly > 0 else -1.0
        fs = -side
        pergola_row(f, row_ly, fs, rng)
        for sx_ in STALL_LXS:
            if (row_ly, sx_) in CAFE_SLOTS:
                cafe(f, sx_, row_ly, side, cafe_names.pop(), rng)
            else:
                stall(f, sx_, row_ly, side, stall_names.pop(), rng)
    # benches in the lanes, facing the stalls
    for lx, ly, byaw in ((-1600.0, 850.0, 0.0), (-800.0, 850.0, 0.0), (0.0, 850.0, 0.0),
                         (800.0, 850.0, 0.0), (1600.0, 850.0, 0.0),
                         (-1600.0, -850.0, 180.0), (-800.0, -850.0, 180.0), (0.0, -850.0, 180.0),
                         (800.0, -850.0, 180.0), (1600.0, -850.0, 180.0),
                         (-1600.0, 0.0, 0.0), (-800.0, 0.0, 180.0),
                         (800.0, 0.0, 0.0), (1600.0, 0.0, 180.0)):
        bench(f, lx, ly, byaw)
    # string lights across each lane between the pergola beams, over head height
    spans = []
    for lx in (-2400.0, -1600.0, -800.0, 0.0, 800.0, 1600.0, 2400.0):
        spans.append((lx, 275.0, lx, -275.0))
        spans.append((lx, 625.0, lx, 1075.0))
        spans.append((lx, -625.0, lx, -1075.0))
    for (lx0, ly0, lx1, ly1) in spans:
        wx0, wy0 = f.world(lx0, ly0)
        wx1, wy1 = f.world(lx1, ly1)
        lantern_string(b, (wx0, wy0, pz + 330.0), (wx1, wy1, pz + 330.0))
    # corner and back-strip planters
    for px, py in ((-2300.0, 1450.0), (2300.0, 1450.0), (-2300.0, -1450.0), (2300.0, -1450.0),
                   (-400.0, 1450.0), (400.0, -1450.0)):
        planter(f, rng, px, py)
    f.light("lane_light_1", -800.0, 0.0, 290.0, 230.0, 1400.0)
    bump("complex lights queued")


def candidate_rect(cx, cy, yaw):
    """World rect of the complex site (plus the ground the entry steps stand on, 2.5 m past
    each short end)."""
    if yaw == 0.0:
        hl, hw = SITE_L / 2.0, SITE_W / 2.0
        return (cx - hl - 250.0, cx + hl + 250.0, cy - hw, cy + hw)
    hl, hw = SITE_W / 2.0, SITE_L / 2.0      # complex length runs along world y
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
    top = pz + 600.0
    if not clear.is_clear(x0, x1, y0, y1, low_z, top):
        why = clear.blocked_by(x0, x1, y0, y1, low_z, top) or "blocked"
        return False, f"blocked by {why}", None
    return True, "", (pz, low_z, (zs[9], zs[10]), (x0, x1, y0, y1, low_z, top))


def try_block(b, clear, block, district, lane_name, stall_names, cafe_names):
    """Try the block's candidate complex spots. Returns the complex centre or None."""
    bx0, bx1, by0, by1 = OP.block(block)
    rect = (bx0, bx1, by0, by1)
    bcx, bcy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    cands = []
    for yaw in (0.0, 90.0):
        for ox in (-1200.0, 0.0, 1200.0):
            for oy in (-1200.0, 0.0, 1200.0):
                cands.append((bcx + ox, bcy + oy, yaw))
    # yaw-90 complexes are long in y, so their x offsets can reach further; add those too
    for oy in (-1200.0, 0.0, 1200.0):
        for ox in (-2400.0, 2400.0):
            cands.append((bcx + ox, bcy + oy, 90.0))
    random.Random(OP.seed("pfmlx-" + block)).shuffle(cands)
    reasons = {}
    for (cx, cy, yaw) in cands:
        ok, reason, info = try_candidate(clear, rect, cx, cy, yaw)
        if not ok:
            reasons[reason] = reasons.get(reason, 0) + 1
            continue
        pz, low_z, ends, claim_box = info
        local = Batch()
        snap = dict(COUNT)
        rng = random.Random(OP.seed("pfmlx-build-" + block))
        try:
            build_complex(local, cx, cy, pz, yaw, lane_name, stall_names, cafe_names, rng, low_z, ends)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"complex FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(*claim_box)
        b.merge(local)
        log(f"built {lane_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, floor {pz:.0f}, yaw {yaw:.0f})")
        return (cx, cy)
    summary = ", ".join(f"{k} x{v}" for k, v in sorted(reasons.items(), key=lambda kv: -kv[1]))
    log(f"skip {block} ({district}): no complex fitted ({summary or 'no candidates'})")
    return None


# ------------------------------------------------------------------ run
def run():
    build_materials()           # own materials first: a failure stops the run before anything is touched
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    stall_names = Names(STALL_NAMES, NAME_STEMS, NAME_TAILS, "pfmlx-stall")
    lane_names = Names(LANE_NAMES, NAME_STEMS, NAME_TAILS, "pfmlx-lane")
    cafe_names = Names(CAFE_NAMES, NAME_STEMS, NAME_TAILS, "pfmlx-cafe")
    built = []                  # (district, block, cx, cy)

    for district, ring in DISTRICT_ORDER:
        if len(built) >= MAX_COMPLEXES:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            name = lane_names.pop()
            at = try_block(batch, clear, block, district, name, stall_names, cafe_names)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a complex")
        log(f"{ring}: {sum(1 for d, _, _, _ in built if d == district)} complexes in {district}")

    batch.flush()
    log(f"complexes built: {len(built)}/{MAX_COMPLEXES} " +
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
