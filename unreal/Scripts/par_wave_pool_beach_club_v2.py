"""par_wave_pool_beach_club_v2: Wave pool beach club (rideable) (requeued) (SWARM.md job 1096).

SWARM.md job table, row 1096, word for word:
"| 1096 | `par_wave_pool_beach_club_v2` | Wave pool beach club (rideable) (requeued): a big wave
pool with sand beach, cabanas and a swim-up bar the user can swim in | `pwpb2x_` |
`City/Paradise/WavePoolBeachClub2` |  | open |"

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo Drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"
Ryan's apartment rule (top of SWARM.md): "Apartments can't be normal apartments... they have to be
fucking awesome to explore and have absurd amenities like lagunas/wave pools with beaches and water
parks (that the user can actually go on)... And everything beautiful! LFG"

What it builds (label prefix pwpb2x_, folder City/Paradise/WavePoolBeachClub2; engine shapes and
this job's own flat materials created at run time in /Game/City/Paradise/WavePoolBeachClub2, no
other assets, nothing hidden, nothing removed but its own pwpb2x_ actors):
Up to two wave pool beach clubs in the Lagoon Resort district (ring 3, DP.theme_blocks("resort")),
one per block, each a 56 m x 38 m deck composition laid over traced ground:
  - a big wave pool basin (34 m x 20 m): tiled floor, stone walls, open water sunk below the
    coping ring (never a slab over the water), an underwater bench ledge along the north wall,
    corner entry steps at the deep end, lane ropes with alternating buoys, foam strips on the
    surface and a churned foam patch under the wave jets;
  - a sloped sand beach at the west end running down into the water: terraced sand steps up
    from the west deck to a crest in a gap in the west wall, then down through the waterline
    (dry sand, a darker wet-sand band, a foam strip at the waterline, stone side curbs), so
    swimmers walk straight down the sand into the pool;
  - a wave machine house on the deep (east) deck behind the pool: render housing with a dark
    cap, three louvred grille mouths with steel bars and water jets arcing into the pool,
    cooling fins on both flanks, roof vents, a service door, a warning beacon and the house's
    lit invented name facing the water;
  - a swim-up bar along the south wall inside the pool: counter rising out of the water with a
    stone top, submerged stools in the shallows facing it, a steel footrail, a bottle shelf on
    the pool wall behind it, a post canopy with hanging lanterns, and the bar's lit name;
  - four private cabanas on the north deck facing the water (white posts, layered flat roof
    with dark fascia, sheer curtains, a daybed inside, ceiling fan, rug with two loungers);
  - two glazed lifeguard towers (one watching the beach corner, one the deep end): braced
    legs, stepped access, glass cabin with a seat, roof and a rescue board;
  - daybeds and umbrellas flanking the beach, loungers with umbrellas along the south deck,
    an entry arch over the beach path with the club's lit name, palm planters at the corners,
    festoon strings on poles along both long edges, bollards, and warm/cool shadowless
    point lights (capped).

Where (checked at run time, nothing guessed): the script scans the resort blocks on a 250 cm
grid kept 15 m inside each block line. A club site (deck plus a 150 cm rim) must have every
grid point on dry traced land (never water, a pool, a roof, a wall, glass or another job's
furniture), level ground (range at most 120 cm), no River Walk keep-out point, and a clear
city_clear box, cross-checked with clear.ground() at the centre and inset corners. At most
one club per block and two per run. A block with no passing site is logged and skipped; a run
with no site ends cleanly.

Safety: the only actors destroyed are pwpb2x_* from a previous run of this script (destroyed
after every material and engine mesh has loaded, so a failure stops the run with the old build
intact). Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by
this job. Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and
material). Lights cast no shadows. No people, no real brands, no browns on furniture (soil
only inside planters). Every new material lives only in this job's folder and is created at
run time, never a shared material edited.

Run in the live editor (PC session only, after the resort district 198 is built):
    py "Scripts/par_wave_pool_beach_club_v2.py"
Log: par_wave_pool_beach_club_v2.txt next to this script. Safe to re-run (destroys only
pwpb2x_* first).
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
import district_plan as DP  # noqa: E402 -- import-safe, no Unreal calls
import outskirts_plan as OP  # noqa: E402 -- import-safe, no Unreal calls

try:
    import rw_keepout as RWK  # noqa: E402 -- import-safe
except Exception:  # noqa: BLE001
    RWK = None

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pwpb2x_"
FOLDER = "City/Paradise/WavePoolBeachClub2"
ASSETS = "/Game/City/Paradise/WavePoolBeachClub2"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0}
M = {}
_world = [None]
MAX_LIGHTS = 14

CLUB_NAMES = ["BREAKER BAY", "SURGE SANDS CLUB"]
BAR_NAMES = ["TIDELINE SWIM-UP BAR", "CORAL SURGE BAR"]
ACCENTS = ("teal", "coral")

DECK_L, DECK_W = 5600.0, 3800.0        # deck outer: lx +-2800, ly +-1900
RIM = 150.0
GRID = 250.0
MAX_RANGE = 120.0
CHECK_H = 1100.0                       # clearance over the ground (arch, palms, house)
CHECK_D = 300.0                        # and under it (deck skirt and foundation bases)
SITE_W, SITE_D = DECK_L + 2 * RIM, DECK_W + 2 * RIM
WANT = 2                               # at most two clubs per run, one per block
POOL_L, POOL_W = 3400.0, 2000.0
POOL_CX = 200.0                        # basin centre lx: px0 -1500, px1 1900
WALL_T = 40.0
WATER_TOP = 106.0
CAB_LX = (-1800.0, -600.0, 600.0, 1800.0)
CAB_CY = 1400.0                        # cabana centre |ly|, north deck

GROUND_WORDS = ("deck", "paving", "pave", "paver", "sand", "beach", "lawn", "court",
                "plinth", "pad", "lot", "ground", "landscape", "terrain", "walk",
                "plaza", "floor", "slab", "boardwalk", "stone", "marble", "inlay",
                "coping", "green", "fairway", "grass")
BLOCK_WORDS = ("water", "pool_water", "lagoon_water", "roof", "podium", "glass",
               "umb", "cabana", "canopy", "pergola", "pavilion", "gazebo", "wall",
               "rail", "sign", "house", "mansion", "villa", "clubhouse", "gar_slab",
               "rt_deck", "htl_", "villa_body", "villa_core", "bc_house", "sofa",
               "chair", "lounger", "daybed", "table", "bench", "fire", "fountain",
               "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower",
               "topiary", "planter", "bar_counter", "bar_top", "bar_back",
               "counter", "tub", "slide", "flume", "river", "green_", "bunker")

# This job's own materials (name, rgb, roughness, metallic, emissive strength or None).
NEW_MATS = {
    "paver": ("M_Pwpb2_Paver", (0.62, 0.60, 0.55), 0.90, 0.0, None),
    "paveredge": ("M_Pwpb2_PaverEdge", (0.42, 0.42, 0.44), 0.85, 0.0, None),
    "stone": ("M_Pwpb2_Stone", (0.78, 0.75, 0.68), 0.85, 0.0, None),
    "render": ("M_Pwpb2_Render", (0.74, 0.72, 0.66), 0.80, 0.0, None),
    "white": ("M_Pwpb2_White", (0.93, 0.92, 0.89), 0.80, 0.0, None),
    "basin": ("M_Pwpb2_Basin", (0.52, 0.76, 0.76), 0.55, 0.0, None),
    "water": ("M_Pwpb2_Water", (0.04, 0.36, 0.48), 0.18, 0.0, 0.6),
    "foam": ("M_Pwpb2_Foam", (0.94, 0.96, 0.96), 0.35, 0.0, 0.35),
    "sand": ("M_Pwpb2_Sand", (0.78, 0.72, 0.58), 0.95, 0.0, None),
    "sandwet": ("M_Pwpb2_SandWet", (0.52, 0.47, 0.36), 0.55, 0.0, None),
    "black": ("M_Pwpb2_Black", (0.06, 0.06, 0.07), 0.60, 0.0, None),
    "blackmetal": ("M_Pwpb2_BlackMetal", (0.16, 0.17, 0.19), 0.40, 0.85, None),
    "steel": ("M_Pwpb2_Steel", (0.45, 0.47, 0.50), 0.35, 0.90, None),
    "glass": ("M_Pwpb2_Glass", (0.62, 0.80, 0.84), 0.10, 0.0, 0.25),
    "curtain": ("M_Pwpb2_Curtain", (0.92, 0.90, 0.83), 0.95, 0.0, None),
    "cream": ("M_Pwpb2_Cream", (0.90, 0.86, 0.76), 0.95, 0.0, None),
    "teal": ("M_Pwpb2_Teal", (0.05, 0.42, 0.44), 0.95, 0.0, None),
    "coral": ("M_Pwpb2_Coral", (0.94, 0.38, 0.27), 0.95, 0.0, None),
    "cushion": ("M_Pwpb2_Cushion", (0.90, 0.88, 0.82), 0.95, 0.0, None),
    "planter": ("M_Pwpb2_Planter", (0.70, 0.68, 0.64), 0.90, 0.0, None),
    "soil": ("M_Pwpb2_Soil", (0.24, 0.22, 0.19), 0.95, 0.0, None),
    "leaf": ("M_Pwpb2_Leaf", (0.13, 0.38, 0.13), 0.95, 0.0, None),
    "bark": ("M_Pwpb2_Bark", (0.34, 0.32, 0.28), 0.90, 0.0, None),
    "glowwarm": ("M_Pwpb2_GlowWarm", (1.0, 0.78, 0.52), 0.40, 0.0, 6.0),
    "glowcool": ("M_Pwpb2_GlowCool", (0.62, 0.86, 1.0), 0.40, 0.0, 6.0),
    "neon": ("M_Pwpb2_Neon", (0.0, 0.92, 0.82), 0.40, 0.0, 8.0),
    "bulb": ("M_Pwpb2_Bulb", (1.0, 0.80, 0.58), 0.40, 0.0, 5.0),
    "wire": ("M_Pwpb2_Wire", (0.08, 0.08, 0.09), 0.70, 0.0, None),
    "bottle": ("M_Pwpb2_Bottle", (0.10, 0.45, 0.42), 0.20, 0.0, 0.4),
    "jet": ("M_Pwpb2_Jet", (0.55, 0.82, 0.90), 0.15, 0.0, 0.7),
}


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ own materials + meshes
def make_mat(name, rgb, rough, metal, emit):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log("  note: %s: used_with_instanced_static_meshes not set (%s)" % (name, e))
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
    return m


def load_materials():
    for key, (name, rgb, rough, metal, emit) in NEW_MATS.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    for path in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(path) is None:
            raise RuntimeError("missing engine mesh: %s" % path)
    log("materials: %d own materials in %s, none shared edited" % (len(M), ASSETS))


# ------------------------------------------------------------------ transforms and instancing
def tf(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below is still cleaned up on the next run
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
        blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
        so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    try:
        slot_mats = comp.get_materials()
    except Exception:  # noqa: BLE001
        slot_mats = [mat] if mat is not None else []
    for slot_mat in slot_mats:
        base = None
        try:
            base = slot_mat.get_base_material() if slot_mat is not None else None
        except Exception:  # noqa: BLE001
            base = None
        if base is None or base.get_path_name() in _flagged:
            continue
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "neon", "glass", "wire", "bottle", "water", "jet", "foam")


class Batch:
    """Queues instances by (part label, mesh, material key), plus signs and lights."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in M:
            raise KeyError("material key %r is not in NEW_MATS" % mk)
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk,
                  tf(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk,
                  tf(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk,
                  tf(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk,
                  tf(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor("%s_%s_%s" % (label, mk, mesh.rsplit("/", 1)[-1]), mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights"
            % (n, len(self.q), len(self.texts), len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color",
                          unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    except Exception:  # noqa: BLE001
        pass
    try:
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception:  # noqa: BLE001
        pass
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + "%s_%d" % (label, SEQ["text"]))
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        log("  light budget spent: skip %s" % label)
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color",
                          unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + "%s_%d" % (label, SEQ["light"]))
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


class Frame:
    """Local frame (lx toward the wave house, ly across the pool); deck top is local 30."""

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

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def at3(self, lx, ly, lz):
        x, y = self.world(lx, ly)
        return x, y, self.oz + lz

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more (for the lifeguard towers)."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ ground scan
def trace_point(x, y, ignore):
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(
            _world[0], unreal.Vector(x, y, 60000.0), unreal.Vector(x, y, -20000.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
            unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label()
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        if actor is not None and actor.get_class().get_name().startswith("Landscape"):
            return t[5].z, "landscape"
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def is_dry(label):
    if label == "landscape":
        return True
    low = label.lower()
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in GROUND_WORDS)


def keepout(x, y):
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def block_center(block):
    x0, x1, y0, y1 = OP.block(block)
    return ((x0 + x1) / 2.0, (y0 + y1) / 2.0)


def aabb_half(w, d, yaw):
    if int(round(yaw)) % 180 == 90:
        return d / 2.0, w / 2.0
    return w / 2.0, d / 2.0


def scan_blocks(blocks, ignore):
    cache = {}
    offs = [i * GRID for i in range(-17, 18)]
    for block in blocks:
        cx, cy = block_center(block)
        pts = []
        n_dry = 0
        for ix in offs:
            for iy in offs:
                z, label = trace_point(cx + ix, cy + iy, list(ignore))
                dry = z is not None and is_dry(label)
                pts.append((ix, iy, z, dry))
                if dry:
                    n_dry += 1
        cache[block] = pts
        log("scan %s: %d of %d grid points on dry buildable ground" % (block, n_dry, len(pts)))
    return cache


def find_best_spot(clear, cache, blocks, seed_tag):
    tally = {}
    tx, ty = DP.DISTRICTS["resort"]["centre"]
    best = None
    best_key = None
    rng = random.Random(OP.seed(seed_tag))
    for block in blocks:
        cxb, cyb = block_center(block)
        pts = cache.get(block, [])
        for (ix, iy) in [(p[0], p[1]) for p in pts]:
            cx, cy = cxb + ix, cyb + iy
            for yaw in (0.0, 90.0):
                ahw, ahd = aabb_half(SITE_W, SITE_D, yaw)
                if abs(ix) + ahw > 4500.0 - 1500.0 or abs(iy) + ahd > 4500.0 - 1500.0:
                    tally["footprint outside the buildable square"] = tally.get(
                        "footprint outside the buildable square", 0) + 1
                    continue
                x0, x1, y0, y1 = cx - ahw, cx + ahw, cy - ahd, cy + ahd
                if keepout(cx, cy) or keepout(x0, y0) or keepout(x0, y1) or keepout(x1, y0) or keepout(x1, y1):
                    tally["River Walk keep-out"] = tally.get("River Walk keep-out", 0) + 1
                    continue
                zs, bad = [], None
                for (jx, jy, z, dry) in pts:
                    if abs(jx - ix) <= ahw and abs(jy - iy) <= ahd:
                        if z is None:
                            bad = "no ground under the site"
                            break
                        if not dry:
                            bad = "water, roof or furniture under the site"
                            break
                        zs.append(z)
                if bad:
                    tally[bad] = tally.get(bad, 0) + 1
                    continue
                if len(zs) < 8:
                    tally["too few ground samples"] = tally.get("too few ground samples", 0) + 1
                    continue
                mn, mx = min(zs), max(zs)
                if mx - mn > MAX_RANGE:
                    tally["ground varies over 120 cm"] = tally.get("ground varies over 120 cm", 0) + 1
                    continue
                why = clear.blocked_by(x0, x1, y0, y1, mn - CHECK_D, mx + CHECK_H, margin=120.0)
                if why is not None:
                    key = "blocked by %s" % why
                    tally[key] = tally.get(key, 0) + 1
                    continue
                ok = True
                for dx, dy in ((0.0, 0.0), (ahw - 250.0, ahd - 250.0),
                               (-(ahw - 250.0), ahd - 250.0),
                               (ahw - 250.0, -(ahd - 250.0)),
                               (-(ahw - 250.0), -(ahd - 250.0))):
                    gz = clear.ground(cx + dx, cy + dy)
                    if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
                        ok = False
                        break
                if not ok:
                    tally["city_clear ground disagrees with the scan"] = tally.get(
                        "city_clear ground disagrees with the scan", 0) + 1
                    continue
                score = (mx - mn, math.hypot(cx - tx, cy - ty), rng.random())
                if best_key is None or score < best_key:
                    best_key = score
                    best = {"block": block, "cx": cx, "cy": cy, "yaw": yaw,
                            "mn": mn, "mx": mx, "aabb": (x0, x1, y0, y1)}
    return best, tally


# ------------------------------------------------------------------ small parts
def palm(f, rng, lx, ly, z0, h):
    la = rng.uniform(0.0, 360.0)
    lean = rng.uniform(-4.0, 4.0)
    segs, sh = 6, (h - 50.0) / 6.0
    x, y = lx, ly
    for k in range(segs):
        r = 20.0 - k * 1.2
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        f.cyl("palm_ring", "bark", x + dx, y + dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh, r + 2.5)
        x, y = x + dx, y + dy
    top = z0 + h - 50.0
    f.ell("palm_head", "bark", x, y, top + 18.0, 32.0, 32.0, 50.0)
    for k in range(9):
        a = k * 40.0 + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(320.0, 390.0)
        p = rng.uniform(-5.0, 25.0) if k % 3 == 0 else -rng.uniform(5.0, 25.0)
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * ln / 2.0, 0.0)
        f.boxc("palm_frond", "leaf", cx, cy, top + 36.0 + math.sin(math.radians(p)) * ln / 2.0,
               ln, 32.0, 2.5, yaw=a, pitch=p, roll=rng.uniform(-10.0, 10.0))
    f.cyl("palm_uplight", "glowwarm", lx, ly, z0 - 1.0, z0 + 4.0, 16.0)
    bump("palms")


def palm_planter(f, rng, lx, ly):
    f.box("planter_body", "planter", lx, ly, 30.0, 92.0, 80.0, 80.0)
    f.box("planter_rim", "paveredge", lx, ly, 92.0, 100.0, 88.0, 88.0)
    f.box("planter_soil", "soil", lx, ly, 98.0, 104.0, 68.0, 68.0)
    palm(f, rng, lx, ly, 102.0, 660.0)
    bump("palm planters")


def shrub_planter(f, lx, ly):
    f.box("planter_body", "planter", lx, ly, 30.0, 78.0, 170.0, 70.0)
    f.box("planter_soil", "soil", lx, ly, 78.0, 84.0, 156.0, 56.0)
    for dx in (-50.0, 0.0, 50.0):
        f.ell("planter_shrub", "leaf", lx + dx, ly, 112.0, 34.0, 30.0, 32.0)
    bump("shrub planters")


def lounger(f, lx, ly, sgn, cushion):
    """Sun lounger, feet toward the pool (-sgn ly), reclined back at +sgn ly."""
    for u in (-68.0, 68.0):
        f.box("lounger_leg", "black", lx + u, ly, 30.0, 56.0, 6.0, 56.0)
    f.box("lounger_frame", "black", lx, ly, 56.0, 64.0, 64.0, 176.0)
    f.box("lounger_pad", cushion, lx, ly - sgn * 6.0, 64.0, 74.0, 58.0, 164.0)
    f.box("lounger_back", cushion, lx, ly + sgn * 80.0, 64.0, 94.0, 58.0, 16.0)
    f.box("lounger_back", cushion, lx, ly + sgn * 94.0, 88.0, 120.0, 58.0, 14.0)
    f.box("lounger_towel", "cream", lx, ly - sgn * 34.0, 74.0, 77.0, 40.0, 100.0)
    bump("loungers")


def umbrella(f, lx, ly, accent):
    f.cyl("umb_base", "black", lx, ly, 30.0, 38.0, 22.0)
    f.cyl("umb_pole", "steel", lx, ly, 38.0, 255.0, 3.0)
    f.cone("umb_canopy", accent, lx, ly, 228.0, 282.0, 145.0)
    f.ell("umb_finial", "bulb", lx, ly, 288.0, 8.0, 8.0, 10.0)
    bump("umbrellas")


def daybed(f, lx, ly, accent, facing=1.0):
    """Daybed with head at -facing lx, sun side +facing; for the west beach flanks."""
    for px in (lx - 85.0, lx + 85.0):
        for py in (ly - 60.0, ly + 60.0):
            f.box("daybed_leg", "black", px, py, 38.0, 54.0, 8.0, 8.0)
    f.box("daybed_frame", "blackmetal", lx, ly, 54.0, 72.0, 210.0, 150.0)
    f.box("daybed_mattress", "cushion", lx, ly, 72.0, 90.0, 198.0, 140.0)
    f.box("daybed_throw", accent, lx + facing * 55.0, ly, 90.0, 96.0, 50.0, 140.0)
    f.rod("daybed_bolster", "cushion", lx - facing * 70.0, ly, 102.0, 130.0, 12.0, roll=90.0)
    for s2 in (-1.0, 1.0):
        f.boxc("daybed_pillow", accent, lx - facing * 82.0, ly + s2 * 36.0, 100.0, 20.0, 58.0, 16.0)
    f.cyl("daybed_table", "blackmetal", lx + facing * 130.0, ly, 38.0, 80.0, 20.0)
    f.cyl("daybed_drink", "bottle", lx + facing * 130.0, ly, 80.0, 90.0, 5.0)
    bump("daybeds")


def festoon(f, p0, p1, sag=42.0):
    b = f.b
    w0, w1 = f.at3(*p0), f.at3(*p1)
    ln = math.hypot(w1[0] - w0[0], w1[1] - w0[1])
    n = max(4, int(math.ceil(ln / 260.0)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((w0[0] + (w1[0] - w0[0]) * t, w0[1] + (w1[1] - w0[1]) * t,
                    w0[2] + (w1[2] - w0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        hl = math.hypot(c[0] - a[0], c[1] - a[1])
        if hl < 0.5:
            continue
        b.box("festoon_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, c[2] - a[2]), 1.4, 1.4,
              math.degrees(math.atan2(c[1] - a[1], c[0] - a[0])),
              -math.degrees(math.atan2(c[2] - a[2], hl)), 0.0)
    for p in pts[1:-1]:
        b.cyl("festoon_drop", "wire", p[0], p[1], p[2] - 6.0, 6.0, 1.6)
        b.ell("festoon_bulb", "bulb", p[0], p[1], p[2] - 11.0, 4.2, 4.2, 5.8, yaw=0.0)
    bump("festoon spans")


def festoon_pole(f, lx, ly):
    f.cyl("festoon_base", "black", lx, ly, 30.0, 38.0, 14.0)
    f.cyl("festoon_pole", "black", lx, ly, 38.0, 322.0, 3.0)
    f.ell("festoon_cap", "bulb", lx, ly, 330.0, 8.0, 8.0, 9.0)
    bump("festoon poles")


def bollard(f, lx, ly):
    f.cyl("bollard_post", "blackmetal", lx, ly, 30.0, 108.0, 9.0)
    f.ell("bollard_cap", "glowwarm", lx, ly, 114.0, 9.0, 9.0, 9.0)
    bump("bollards")


# ------------------------------------------------------------------ cabana
def cabana(f, rng, cx, sgn, accent):
    cy = sgn * CAB_CY
    front = cy - sgn * 160.0
    rear = cy + sgn * 160.0
    for px in (cx - 164.0, cx + 164.0):
        for py in (front, rear):
            f.boxc("cab_foot", "black", px, py, 32.0, 22.0, 22.0, 4.0)
            f.box("cab_post", "white", px, py, 30.0, 292.0, 12.0, 12.0)
    f.box("cab_beam", "white", cx, front, 276.0, 292.0, 352.0, 14.0)
    f.box("cab_beam", "white", cx, rear, 276.0, 292.0, 352.0, 14.0)
    f.box("cab_back_curtain", "curtain", cx, rear + sgn * 2.0, 38.0, 276.0, 324.0, 4.0)
    for k in range(8):
        f.box("cab_back_fold", "curtain", cx - 140.0 + k * 40.0, rear - sgn * 6.0, 42.0, 272.0, 12.0, 6.0)
    for s2 in (-1.0, 1.0):
        f.box("cab_side_curtain", "curtain", cx + s2 * 166.0, cy, 38.0, 276.0, 3.0, 280.0)
        f.box("cab_front_curtain", "curtain", cx + s2 * 140.0, front, 38.0, 276.0, 36.0, 44.0)
        f.box("cab_tieback", accent, cx + s2 * 140.0, front, 138.0, 156.0, 40.0, 48.0)
    f.box("cab_valance", accent, cx, front - sgn * 6.0, 244.0, 280.0, 332.0, 3.0)
    f.box("cab_ceiling", "cream", cx, cy, 282.0, 290.0, 330.0, 340.0)
    f.box("cab_roof", "white", cx, cy, 292.0, 306.0, 392.0, 394.0)
    f.box("cab_fascia", "black", cx - 194.0, cy, 284.0, 306.0, 8.0, 394.0)
    f.box("cab_fascia", "black", cx + 194.0, cy, 284.0, 306.0, 8.0, 394.0)
    f.box("cab_fascia", "black", cx, cy - 195.0, 284.0, 306.0, 392.0, 8.0)
    f.box("cab_fascia", "black", cx, cy + 195.0, 284.0, 306.0, 392.0, 8.0)
    f.box("cab_roofcap", "white", cx, cy, 306.0, 314.0, 260.0, 270.0)
    # ceiling fan over the daybed
    fan0 = rng.uniform(0.0, 90.0)
    f.cyl("fan_rod", "black", cx, cy, 258.0, 284.0, 2.5)
    f.cyl("fan_hub", "blackmetal", cx, cy, 248.0, 262.0, 9.0)
    for k in range(4):
        bx, by = rel(0.0, 0.0, fan0 + k * 90.0, 52.0, 0.0)
        f.boxc("fan_blade", "white", cx + bx, cy + by, 256.0, 84.0, 17.0, 2.5,
               yaw=fan0 + k * 90.0, pitch=8.0)
    # daybed inside
    for px in (cx - 85.0, cx + 85.0):
        for py in (cy - 60.0, cy + 60.0):
            f.box("bed_leg", "black", px, py, 30.0, 44.0, 8.0, 8.0)
    f.box("bed_frame", "white", cx, cy + sgn * 30.0, 44.0, 62.0, 210.0, 150.0)
    f.box("bed_mattress", "cushion", cx, cy + sgn * 30.0, 62.0, 80.0, 198.0, 140.0)
    f.box("bed_throw", accent, cx + 70.0, cy + sgn * 30.0, 80.0, 86.0, 54.0, 140.0)
    f.rod("bed_bolster", "cushion", cx - 70.0, cy + sgn * 30.0, 92.0, 130.0, 12.0, roll=90.0)
    for s2 in (-1.0, 1.0):
        f.boxc("bed_pillow", accent, cx - 95.0, cy + sgn * 30.0 + s2 * 36.0, 90.0, 18.0, 60.0, 16.0)
    tx, ty = cx + 125.0, front + sgn * 60.0
    f.cyl("cab_table_foot", "black", tx, ty, 30.0, 36.0, 14.0)
    f.cyl("cab_table_stem", "black", tx, ty, 36.0, 80.0, 3.0)
    f.cyl("cab_table_top", "stone", tx, ty, 80.0, 86.0, 24.0)
    f.cyl("cab_glass", "bottle", tx + 8.0, ty - 6.0, 86.0, 98.0, 3.5)
    # rug + loungers facing the pool
    rug_cy = cy - sgn * 305.0
    f.box("cab_rug", "cream", cx, rug_cy, 30.0, 33.0, 260.0, 190.0)
    lounger(f, cx - 70.0, rug_cy, sgn, "cushion")
    lounger(f, cx + 70.0, rug_cy, sgn, "cream")
    bump("cabanas")


# ------------------------------------------------------------------ lifeguard tower
def lifeguard(f, lx, ly, yaw, accent):
    """Glazed lifeguard tower in its own frame: +lx is the way it faces (the water)."""
    g = f.sub(lx, ly, yaw=yaw)
    # legs and cross braces
    for px in (-55.0, 55.0):
        for py in (-55.0, 55.0):
            g.box("guard_leg", "white", px, py, 28.0, 252.0, 11.0, 11.0)
    for py in (-55.0, 55.0):
        g.boxc("guard_brace", "steel", 0.0, py, 130.0, 150.0, 5.0, 5.0, pitch=38.0)
        g.boxc("guard_brace", "steel", 0.0, py, 130.0, 150.0, 5.0, 5.0, pitch=-38.0)
    for px in (-55.0, 55.0):
        g.boxc("guard_brace", "steel", px, 0.0, 130.0, 5.0, 150.0, 5.0, roll=38.0)
    # stepped access down the back (-lx)
    for k in range(6):
        top = 252.0 - k * 42.0
        g.box("guard_step", "paveredge", -95.0 - k * 34.0, 0.0, top - 14.0, top, 36.0, 90.0)
    # platform
    g.box("guard_platform", "white", 0.0, 0.0, 252.0, 266.0, 170.0, 170.0)
    # cabin: glass front (+lx), solid back, side panels, seat inside
    g.box("guard_back", "white", -62.0, 0.0, 266.0, 400.0, 10.0, 140.0)
    for py in (-65.0, 65.0):
        g.box("guard_side", "white", 0.0, py, 266.0, 400.0, 130.0, 10.0)
        g.box("guard_glass_side", "glass", 10.0, py + (6.0 if py > 0 else -6.0), 310.0, 385.0, 90.0, 3.0)
    g.box("guard_glass_front", "glass", 68.0, 0.0, 300.0, 392.0, 4.0, 130.0)
    g.box("guard_front_low", "white", 68.0, 0.0, 266.0, 300.0, 8.0, 140.0)
    g.box("guard_seat", "blackmetal", -25.0, 0.0, 300.0, 312.0, 50.0, 100.0)
    g.box("guard_seatback", accent, -48.0, 0.0, 312.0, 380.0, 8.0, 100.0)
    # roof on four posts, rescue board leaning at the front leg
    for px in (-70.0, 70.0):
        for py in (-70.0, 70.0):
            g.box("guard_roofpost", "white", px, py, 266.0, 430.0, 9.0, 9.0)
    g.box("guard_roof", accent, 0.0, 0.0, 430.0, 444.0, 210.0, 210.0)
    g.box("guard_rooftrim", "black", 0.0, 0.0, 422.0, 432.0, 214.0, 214.0)
    g.boxc("guard_board", "coral", 92.0, -78.0, 130.0, 42.0, 10.0, 250.0, pitch=-14.0)
    g.boxc("guard_board_stripe", "white", 100.0, -78.0, 190.0, 44.0, 11.0, 40.0, pitch=-14.0)
    g.cyl("guard_flagpole", "steel", -70.0, -70.0, 444.0, 540.0, 2.5)
    g.boxc("guard_flag", accent, -70.0, -58.0, 522.0, 4.0, 30.0, 22.0)
    bump("lifeguard towers")


# ------------------------------------------------------------------ wave house, swim-up bar, beach
def wave_house(f, rng, name):
    """Wave machine house on the east deck: grilles, jets, fins, door, beacon."""
    hx = 2375.0                       # centre lx (2050..2700)
    f.box("wave_body", "render", hx, 0.0, 30.0, 360.0, 650.0, 1700.0)
    f.box("wave_cap", "black", hx, 0.0, 360.0, 388.0, 720.0, 1800.0)
    f.box("wave_plinth", "stone", hx, 0.0, 20.0, 52.0, 700.0, 1760.0)
    # three grille mouths on the pool face (-lx at 2050), jets arcing west into the water
    for gy in (-500.0, 0.0, 500.0):
        f.box("wave_grille", "black", 2044.0, gy, 120.0, 262.0, 24.0, 320.0)
        for k in range(7):
            f.box("wave_bar", "steel", 2028.0, gy - 132.0 + k * 44.0, 120.0, 262.0, 6.0, 9.0)
        f.box("wave_mouth", "blackmetal", 2032.0, gy, 96.0, 122.0, 36.0, 300.0)
        f.boxc("wave_jet", "jet", 1800.0, gy, 118.0, 520.0, 20.0, 16.0, pitch=16.0)
        f.boxc("wave_jet", "jet", 1620.0, gy, 100.0, 340.0, 14.0, 12.0, pitch=-6.0)
    # name plate over the grilles, facing the water
    f.box("wave_namepanel", "black", 2042.0, 0.0, 282.0, 338.0, 16.0, 980.0)
    f.text("wave_name", name, 2030.0, 0.0, 310.0, 46.0, (255, 220, 170), yaw=180.0)
    # cooling fins on both flanks
    for sgn in (-1.0, 1.0):
        for k in range(6):
            f.box("wave_fin", "steel", 2180.0 + k * 80.0, sgn * 856.0, 80.0, 300.0, 14.0, 10.0)
        f.box("wave_fintrim", "blackmetal", 2375.0, sgn * 852.0, 296.0, 308.0, 560.0, 8.0)
    # roof vents, service door on the south flank, warning beacon
    for vx in (2220.0, 2375.0, 2530.0):
        f.cyl("wave_vent", "steel", vx, 450.0, 388.0, 448.0, 16.0)
        f.cyl("wave_ventcap", "blackmetal", vx, 450.0, 448.0, 460.0, 24.0)
    f.box("wave_door", "blackmetal", 2375.0, -856.0, 30.0, 215.0, 100.0, 10.0)
    f.ell("wave_handle", "steel", 2335.0, -866.0, 125.0, 6.0, 6.0, 6.0)
    f.cyl("wave_beacon_post", "steel", 2620.0, -760.0, 388.0, 440.0, 3.0)
    f.ell("wave_beacon", "glowcool", 2620.0, -760.0, 452.0, 11.0, 11.0, 13.0)
    f.light("wave_cool", 1900.0, 0.0, 420.0, 1500.0, 2600.0, (190, 220, 255))
    bump("wave houses")


def swim_up_bar(f, rng, name, accent):
    """Swim-up bar along the south pool wall: counter in the water, stools facing it."""
    cx, cy = POOL_CX + 100.0, -760.0          # counter centre, just inside the south wall
    f.box("swim_counter", "blackmetal", cx, cy, 40.0, 168.0, 2000.0, 90.0)
    f.box("swim_top", "stone", cx, cy, 168.0, 180.0, 2100.0, 120.0)
    f.box("swim_frontglow", "neon", cx, cy + 52.0, 118.0, 150.0, 4.0, 1904.0)
    f.rod("swim_footrail", "steel", cx, cy + 82.0, 98.0, 1700.0, 2.5, pitch=90.0)
    for lx in range(-800, 801, 400):
        f.box("swim_rail_bracket", "steel", cx + lx, cy + 66.0, 96.0, 101.0, 30.0, 5.0)
    # submerged stools on the pool side (north of the counter)
    for lx in range(-800, 801, 200):
        f.cyl("swim_stool_stem", "steel", cx + lx, cy + 170.0, 40.0, 100.0, 3.0)
        f.cyl("swim_stool_seat", "black", cx + lx, cy + 170.0, 100.0, 111.0, 21.0)
    # back shelf on the pool wall with bottles, behind the counter
    wall_y = -1000.0
    f.box("swim_shelf", "steel", cx, wall_y + 38.0, 176.0, 182.0, 30.0, 1800.0)
    f.box("swim_backglow", "glowwarm", cx, wall_y + 16.0, 196.0, 204.0, 24.0, 8.0)
    for i in range(13):
        by = cx - 820.0 + i * 137.0 + rng.uniform(-5.0, 5.0)
        bh = rng.uniform(26.0, 34.0)
        f.cyl("swim_bottle", "bottle", by, wall_y + 38.0, 182.0, 182.0 + bh, 3.4)
        f.cyl("swim_bottle_neck", "bottle", by, wall_y + 38.0, 182.0 + bh, 196.0 + bh, 1.8)
    for lx in (-600.0, 0.0, 600.0):
        f.cyl("swim_glass", "bottle", cx + lx, cy - 10.0, 180.0, 191.0, 3.2)
    # canopy over the bar on four posts rising out of the water, lanterns under it
    for px in (cx - 950.0, cx + 950.0):
        for py in (cy - 70.0, cy + 70.0):
            f.cyl("swim_post", "steel", px, py, 40.0, 332.0, 4.0)
    f.box("swim_canopy", accent, cx, cy, 332.0, 344.0, 2150.0, 340.0)
    f.box("swim_canopy_trim", "black", cx, cy + 168.0, 316.0, 334.0, 2150.0, 6.0)
    f.box("swim_signpanel", "black", cx, cy + 166.0, 268.0, 314.0, 900.0, 6.0)
    for lx in (-700.0, -350.0, 0.0, 350.0, 700.0):
        f.cyl("swim_lantern_drop", "wire", cx + lx, cy + 120.0, 300.0, 332.0, 1.6)
        f.ell("swim_lantern", "bulb", cx + lx, cy + 120.0, 292.0, 10.0, 10.0, 13.0)
    f.text("swim_name", name, cx, cy + 172.0, 291.0, 40.0, (255, 220, 170), yaw=90.0)
    f.light("swim_warm", cx, cy + 220.0, 390.0, 1000.0, 1900.0, (255, 205, 150))
    bump("swim-up bars")


def beach_slope(f):
    """Terraced sand beach: up the west deck, over the crest in the west-wall gap, down to the water."""
    # flat sand apron on the west deck the terraces sit on
    f.box("beach_apron", "sand", -2200.0, 0.0, 30.0, 38.0, 1100.0, 3000.0)
    terraces = [   # (lx centre, sx, top z, material)
        (-2565.0, 370.0, 62.0, "sand"),
        (-2200.0, 360.0, 92.0, "sand"),
        (-1830.0, 380.0, 120.0, "sandwet"),
        (-1480.0, 320.0, 122.0, "sandwet"),     # crest through the west-wall gap
        (-1140.0, 360.0, 112.0, "sandwet"),     # last tread above the waterline
    ]
    for (lx, sx, top, mk) in terraces:
        f.box("beach_step", mk, lx, 0.0, 30.0, top, sx, 1440.0)
        # stone side curbs following each tread
        for sgn in (-1.0, 1.0):
            f.box("beach_curb", "stone", lx, sgn * 745.0, top - 16.0, top + 6.0, sx, 50.0)
    # wet band on the crest tread and a foam strip where the slope meets the water
    f.box("beach_wetband", "sandwet", -1480.0, 0.0, 122.0, 125.0, 300.0, 1444.0)
    f.box("beach_foam", "foam", -980.0, 0.0, WATER_TOP, WATER_TOP + 4.0, 90.0, 1500.0)
    f.box("beach_foam2", "foam", -860.0, 0.0, WATER_TOP, WATER_TOP + 3.0, 60.0, 1200.0)
    bump("beach terraces", len(terraces))


# ------------------------------------------------------------------ one club
def build_club(f, rng, name, bar_name, accent):
    # deck slab with edge trim and a skirt closing the low side
    f.box("deck_slab", "paver", 0.0, 0.0, -40.0, 30.0, DECK_L, DECK_W)
    f.box("deck_edge_n", "paveredge", 0.0, DECK_W / 2.0 - 6.0, 30.0, 38.0, DECK_L, 12.0)
    f.box("deck_edge_s", "paveredge", 0.0, -(DECK_W / 2.0 - 6.0), 30.0, 38.0, DECK_L, 12.0)
    f.box("deck_edge_e", "paveredge", DECK_L / 2.0 - 6.0, 0.0, 30.0, 38.0, 12.0, DECK_W)
    f.box("deck_edge_w", "paveredge", -(DECK_L / 2.0 - 6.0), 0.0, 30.0, 38.0, 12.0, DECK_W)
    f.box("deck_skirt", "stone", 0.0, DECK_W / 2.0 + 10.0, -140.0, 30.0, DECK_L + 20.0, 20.0)
    f.box("deck_skirt", "stone", 0.0, -(DECK_W / 2.0 + 10.0), -140.0, 30.0, DECK_L + 20.0, 20.0)
    f.box("deck_skirt", "stone", DECK_L / 2.0 + 10.0, 0.0, -140.0, 30.0, 20.0, DECK_W + 20.0)
    f.box("deck_skirt", "stone", -(DECK_L / 2.0 + 10.0), 0.0, -140.0, 30.0, 20.0, DECK_W + 20.0)
    bump("deck strips", 9)

    px0, px1 = POOL_CX - POOL_L / 2.0, POOL_CX + POOL_L / 2.0   # -1500, 1900
    py0, py1 = -POOL_W / 2.0, POOL_W / 2.0                      # -1000, 1000
    # basin: floor, walls (west wall split for the beach gap), open water, coping
    f.box("pool_floor", "basin", POOL_CX, 0.0, 30.0, 42.0, POOL_L, POOL_W)
    f.box("pool_wall", "basin", POOL_CX, py0 - WALL_T / 2.0, 42.0, 140.0, POOL_L + 80.0, WALL_T)
    f.box("pool_wall", "basin", POOL_CX, py1 + WALL_T / 2.0, 42.0, 140.0, POOL_L + 80.0, WALL_T)
    f.box("pool_wall", "basin", px1 + WALL_T / 2.0, 0.0, 42.0, 140.0, WALL_T, POOL_W + 80.0)
    for sgn in (-1.0, 1.0):   # west wall segments, gap ly -720..720 for the beach
        f.box("pool_wall_w", "basin", px0 - WALL_T / 2.0, sgn * 880.0, 42.0, 140.0, WALL_T, 320.0)
    f.box("pool_water", "water", POOL_CX + 20.0, 0.0, 48.0, WATER_TOP, POOL_L - 60.0, POOL_W - 60.0)
    f.box("pool_coping", "white", POOL_CX, py0 - 20.0, 140.0, 152.0, POOL_L + 160.0, 80.0)
    f.box("pool_coping", "white", POOL_CX, py1 + 20.0, 140.0, 152.0, POOL_L + 160.0, 80.0)
    f.box("pool_coping", "white", px1 + 20.0, 0.0, 140.0, 152.0, 80.0, POOL_W + 160.0)
    for sgn in (-1.0, 1.0):
        f.box("pool_coping_w", "white", px0 - 20.0, sgn * 880.0, 140.0, 152.0, 80.0, 360.0)
    # underwater bench ledge along the north wall + corner entry steps at the deep end
    f.box("pool_bench", "basin", POOL_CX - 100.0, py1 - 90.0, 42.0, 109.0, 2600.0, 140.0)
    for k in range(3):
        f.box("pool_step", "basin", px1 - 90.0 - k * 70.0, 800.0, 42.0, 132.0 - k * 28.0, 70.0, 320.0)
    # depth markers on the coping
    for lx in (-1200.0, -400.0, 400.0, 1200.0):
        f.box("pool_marker", "black", lx, py1 + 20.0, 152.0, 155.0, 90.0, 40.0)
    # foam strips riding the wave across the pool + churn under the jets
    for lx, ln in ((-600.0, 1700.0), (150.0, 1850.0), (900.0, 1600.0)):
        f.box("wave_foamstrip", "foam", lx, 0.0, WATER_TOP, WATER_TOP + 3.0, 70.0, ln)
    f.ell("wave_churn", "foam", 1620.0, 0.0, WATER_TOP + 2.0, 280.0, 820.0, 9.0)
    f.ell("wave_churn2", "foam", 1450.0, -300.0, WATER_TOP + 2.0, 170.0, 380.0, 7.0)
    f.ell("wave_churn3", "foam", 1450.0, 320.0, WATER_TOP + 2.0, 170.0, 380.0, 7.0)
    # lane ropes with alternating buoys
    for ly in (-480.0, 480.0):
        f.rod("lane_rope", "white", POOL_CX - 300.0, ly, WATER_TOP, 2400.0, 3.0, pitch=90.0)
        for k in range(9):
            f.ell("lane_buoy", "coral" if k % 2 else "white",
                  POOL_CX - 1400.0 + k * 275.0, ly, WATER_TOP, 11.0, 11.0, 11.0)
    bump("pool parts", 40)

    beach_slope(f)
    wave_house(f, rng, "SURGE HOUSE")
    swim_up_bar(f, rng, bar_name, accent)

    # cabanas on the north deck facing the water
    for cx in CAB_LX:
        cabana(f, rng, cx, 1.0, accent)
    # south deck: lounger pairs with umbrellas facing the water
    for gx in (-1400.0, -200.0, 1000.0, 2000.0):
        lounger(f, gx - 70.0, -1400.0, -1.0, "cushion")
        lounger(f, gx + 70.0, -1400.0, -1.0, "cream")
        umbrella(f, gx, -1620.0, accent)
    # west beach flanks: daybeds with umbrellas on the sand apron
    for sgn in (1.0, -1.0):
        daybed(f, -2250.0, sgn * 1100.0, accent)
        umbrella(f, -2420.0, sgn * 1100.0, accent)
        shrub_planter(f, -2580.0, sgn * 1500.0)
    # lifeguard towers: beach corner facing east, deep end facing south over the wave house
    lifeguard(f, -2250.0, 1350.0, 0.0, accent)
    lifeguard(f, 2350.0, 1400.0, -90.0, accent)
    # festoon rows and lights along both long edges
    for sgn in (1.0, -1.0):
        for px in (-2400.0, -1200.0, 0.0, 1200.0, 2400.0):
            festoon_pole(f, px, sgn * 1780.0)
        for a, c in zip((-2400.0, -1200.0, 0.0, 1200.0), (-1200.0, 0.0, 1200.0, 2400.0)):
            festoon(f, (a, sgn * 1780.0, 322.0), (c, sgn * 1780.0, 322.0))
        f.light("deck_warm", -800.0, sgn * 1200.0, 380.0, 1100.0, 2000.0)
    # palm planters at the deck corners, shrub planters by the cabana row ends
    palm_planter(f, rng, -2580.0, 1620.0)
    palm_planter(f, rng, -2580.0, -1620.0)
    palm_planter(f, rng, 2580.0, 1620.0)
    palm_planter(f, rng, 2580.0, -1620.0)
    shrub_planter(f, -2400.0, -1400.0)
    shrub_planter(f, 2400.0, -1400.0)
    # entry arch over the beach path at the west edge, name facing out
    for sy in (-820.0, 820.0):
        f.box("entry_post", "white", -2620.0, sy, 30.0, 330.0, 26.0, 26.0)
        f.box("entry_cap", "black", -2620.0, sy, 330.0, 344.0, 36.0, 36.0)
    f.box("entry_beam", "white", -2620.0, 0.0, 330.0, 362.0, 42.0, 1760.0)
    f.box("entry_neon", "neon", -2644.0, 0.0, 322.0, 332.0, 5.0, 1700.0)
    f.text("entry_name", name, -2648.0, 0.0, 292.0, 54.0, (255, 220, 170), yaw=180.0)
    for ly in (-1200.0, -400.0, 400.0, 1200.0):
        bollard(f, -2700.0, ly)
        bollard(f, 2700.0, ly)
    f.light("pool_cool", POOL_CX - 900.0, 0.0, 420.0, 1400.0, 2400.0, (190, 220, 255))
    f.light("entry_warm", -2500.0, 0.0, 340.0, 900.0, 1700.0)
    bump("clubs")


def main():
    _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    load_materials()
    for a in list(ea.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
        except Exception:  # noqa: BLE001
            continue
    log("cleared previous %s actors" % P)
    clear = CC.Clearance(own_prefix=P, log=log)
    try:
        blocks = DP.theme_blocks("resort")
    except Exception as e:  # noqa: BLE001
        raise RuntimeError("resort theme blocks not available: %s" % e)
    log("resort blocks: %d" % len(blocks))
    cache = scan_blocks(blocks, [])
    taken = []
    built = 0
    for n in range(WANT):
        spot, tally = find_best_spot(clear, cache, [b for b in blocks if b not in taken],
                                     "pwpb2x-club-%d" % n)
        log("search %d tally: %s" % (n, tally if tally else "no rejects"))
        if spot is None:
            log("no site for club %d; skipping" % n)
            continue
        x0, x1, y0, y1 = spot["aabb"]
        gz_c = clear.ground(spot["cx"], spot["cy"])
        gz = spot["mx"] if gz_c is None else max(gz_c, spot["mn"])
        if not clear.is_clear(x0, x1, y0, y1, gz - CHECK_D, gz + CHECK_H,
                              margin=120.0, what="club %d site" % n):
            log("club %d site no longer clear; skipping" % n)
            continue
        batch = Batch()
        rng = random.Random(OP.seed("pwpb2x-club-%s" % spot["block"]))
        f = Frame(batch, spot["cx"], spot["cy"], spot["mx"], yaw=spot["yaw"])
        build_club(f, rng, CLUB_NAMES[n % len(CLUB_NAMES)], BAR_NAMES[n % len(BAR_NAMES)],
                   ACCENTS[n % len(ACCENTS)])
        if not clear.claim(x0, x1, y0, y1, gz - CHECK_D, gz + CHECK_H):
            log("club %d claim failed; skipping" % n)
            continue
        batch.flush()
        taken.append(spot["block"])
        built += 1
        log("built club %d '%s' on %s at (%.0f, %.0f) yaw %s" % (
            n, CLUB_NAMES[n % len(CLUB_NAMES)], spot["block"], spot["cx"], spot["cy"],
            spot["yaw"]))
    log("done: %d clubs, counts %s" % (built, COUNT))


try:
    main()
except Exception:
    log(traceback.format_exc())
finally:
    try:
        logpath = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
        with open(logpath, "w", encoding="utf-8") as fh:
            fh.write("\n".join(LOG) + "\n")
            fh.write("counts: %s\n" % (COUNT,))
        print("wrote %s" % logpath)
    except Exception as e:  # noqa: BLE001
        print("log write failed: %s" % e)
