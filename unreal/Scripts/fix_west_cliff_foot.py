"""fix_west_cliff_foot (SWARM.md job 1152): screen and use the cliff foot on the northwest edge.

SWARM.md row 1152, word for word:
"| 1152 | `fix_west_cliff_foot` | Northwest edge (medium). Where: the foot of the cliff behind the western
blocks, x -104000..-100000, y -5000..80000. Wrong: a bare vertical cliff wall rises straight behind the
blocks, and the blocks themselves stand on bare brown dirt. Do: screen and use the cliff foot add-only:
a dense belt of tall trees and climbers on trellis along the foot, lawn and paving over the dirt between
the blocks, and three cliff-side lounge terraces with fire pits and uplights on the rock. Done: from
(-93000, 30000, 9000) looking yaw 180 trees cover the lower third of the wall and no dirt shows between
the blocks. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or
materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fwcfx_` |
`City/Fix/WestEdge/CliffFoot` |  | open |"

What it builds (label prefix fwcfx_, folder City/Fix/WestEdge/CliffFoot, everything inside
x -104000..-100000, y -5000..80000, all add-only):
1. Three cliff-side lounge terraces (wood-free stone decks stepped to the rock foot, glass rails on the
   open edges, a fire pit with ember bed, logs, flame glow and a warm shadowless point light, lounge
   sofas facing the fire, view loungers, a pergola bar counter with stools, planters, festoon lights,
   a lit invented-name sign, and uplight fixtures at the west edge washing the rock face). Terrace sites
   are found at run time from traced ground at the foot; a site that fails its checks is retried at
   offset positions and otherwise skipped and logged.
2. Lawn and paving over the dirt: 10 m tiles butted edge to edge over every flat cell of the strip
   (paving along the east edge between the blocks and the belt, lawns west of it, paving cross-tiles
   every 100 m), each tile stood on traced corner ground so no dirt line shows between tiles.
3. A trellis screen along the cliff foot: steel posts and rails following the traced toe of the rise,
   climber foliage masses and leaf cards against it, and uplight fixtures with warm point lights every
   100 m.
4. A dense belt of tall trees in two staggered rows (the west row 17.5-24.5 m, the east row 12.5-18.5 m)
   in front of the trellis, crowns overlapping into a continuous screen that covers the lower third of
   the wall from (-93000, 30000, 9000) looking yaw 180, with shrub underplanting between the rows and
   rocks seeded into the foot of the rise.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with fwcfx_, and nothing else.
  It never moves, hides, re-materials or deletes anything it did not make. Materials are its own, made
  in City/Fix/WestEdge/CliffFoot (leaf-card materials and the life-tree meshes are loaded existing).
- Every piece is checked with city_clear.Clearance.is_clear before it is placed and claimed afterwards.
  Repeated parts are instanced (one ISM actor per part and material). Groundcover tiles claim a box
  thinner than city_clear's SURFACE_H, so a flat tile never blocks a tree trunk standing through it.
- Units are centimetres, z is up. Every height comes from clear.ground(x, y), never a guess. Point
  lights cast no shadows. No people, no real brands, invented names only.

Run in the live editor (the PC session only, as RULES.md says):
    py "Scripts/fix_west_cliff_foot.py"
Log: fix_west_cliff_foot.txt next to this script. Safe to re-run.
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

P = "fwcfx_"
FOLDER = "City/Fix/WestEdge/CliffFoot"
ASSETS = "/Game/" + FOLDER
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

X0, X1 = -104000.0, -100000.0          # the strip: 40 m wide
Y0, Y1 = -5000.0, 80000.0              # 850 m along the foot
STATION = 800.0                        # foot stations along y
TILE = 1000.0                          # groundcover tile size
TERRACE_TARGETS = (11000.0, 37500.0, 64000.0)
TERRACE_OFFSETS = (0.0, 5000.0, -5000.0, 10000.0, -10000.0, 15000.0, -15000.0, 20000.0, -20000.0)
TERRACE_NAMES = ("PETRA LIGHT", "KREMA CLIFF", "THALASSA EDGE")

rng = random.Random(1152)
L = []
COUNT = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

MESH_PATHS = {
    "trunk": "/Game/City/StreetLife/SM_Lifex_Trunk",
    "limb": "/Game/City/StreetLife/SM_Lifex_Limb",
    "leafA": "/Game/City/StreetLife/SM_Lifex_LeafA",
    "leafB": "/Game/City/StreetLife/SM_Lifex_LeafB",
}
CARD_MAT_PATHS = ("/Game/City/StreetLife/MI_Lifex_Leaf_s0", "/Game/City/StreetLife/MI_Lifex_Leaf_s1",
                  "/Game/City/StreetLife/MI_Lifex_Leaf_s2", "/Game/City/StreetLife/MI_Lifex_Leaf_s3")
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

SM = {}
M = {}


# ------------------------------------------------------------------ own materials
def make_mat(name, rgb, rough=0.85, metal=0.0, glow=0.0, opacity=1.0):
    """One flat own material in this job's folder; rebuilt identically on a re-run."""
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception:  # noqa: BLE001
        pass
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if glow > 0.0:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * glow, rgb[1] * glow, rgb[2] * glow, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    if opacity < 1.0:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 450)
        e.set_editor_property("r", float(opacity))
        mel.connect_material_property(e, "", MP.MP_OPACITY)
    else:
        try:
            m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)
        except Exception:  # noqa: BLE001
            pass
    mel.recompile_material(m)
    return m


MAT_SPECS = {
    "lawn": ("M_Fwcfx_Lawn", (0.15, 0.33, 0.10), 0.95, 0.0, 0.0, 1.0),
    "lawn2": ("M_Fwcfx_Lawn2", (0.11, 0.27, 0.085), 0.95, 0.0, 0.0, 1.0),
    "paving": ("M_Fwcfx_Paving", (0.56, 0.54, 0.49), 0.90, 0.0, 0.0, 1.0),
    "stone": ("M_Fwcfx_Stone", (0.63, 0.61, 0.56), 0.85, 0.0, 0.0, 1.0),
    "stone_dark": ("M_Fwcfx_StoneDark", (0.24, 0.24, 0.25), 0.80, 0.0, 0.0, 1.0),
    "concrete": ("M_Fwcfx_Concrete", (0.47, 0.47, 0.46), 0.90, 0.0, 0.0, 1.0),
    "rock": ("M_Fwcfx_Rock", (0.38, 0.36, 0.33), 0.95, 0.0, 0.0, 1.0),
    "steel": ("M_Fwcfx_Steel", (0.55, 0.57, 0.60), 0.35, 0.85, 0.0, 1.0),
    "blackmetal": ("M_Fwcfx_BlackMetal", (0.05, 0.05, 0.06), 0.50, 0.60, 0.0, 1.0),
    "cream": ("M_Fwcfx_Cream", (0.82, 0.77, 0.68), 0.95, 0.0, 0.0, 1.0),
    "navy": ("M_Fwcfx_Navy", (0.08, 0.12, 0.28), 0.95, 0.0, 0.0, 1.0),
    "bark": ("M_Fwcfx_Bark", (0.24, 0.18, 0.13), 0.95, 0.0, 0.0, 1.0),
    "leaf": ("M_Fwcfx_Leaf", (0.11, 0.30, 0.10), 0.90, 0.0, 0.0, 1.0),
    "leaf2": ("M_Fwcfx_Leaf2", (0.16, 0.36, 0.12), 0.90, 0.0, 0.0, 1.0),
    "leaf3": ("M_Fwcfx_Leaf3", (0.08, 0.24, 0.09), 0.90, 0.0, 0.0, 1.0),
    "soil": ("M_Fwcfx_Soil", (0.16, 0.12, 0.09), 0.95, 0.0, 0.0, 1.0),
    "glow": ("M_Fwcfx_GlowWarm", (1.00, 0.62, 0.28), 0.50, 0.0, 5.0, 1.0),
    "flame": ("M_Fwcfx_Flame", (1.00, 0.42, 0.10), 0.60, 0.0, 6.0, 1.0),
    "ember": ("M_Fwcfx_Ember", (0.90, 0.32, 0.09), 0.70, 0.0, 3.0, 1.0),
    "glass": ("M_Fwcfx_Glass", (0.65, 0.80, 0.85), 0.10, 0.0, 0.0, 0.35),
}


def load_assets():
    for key, (name, rgb, rough, metal, glow, opacity) in MAT_SPECS.items():
        M[key] = make_mat(name, rgb, rough, metal, glow, opacity)
    log("materials: %d own materials in %s" % (len(M), ASSETS))
    # Existing leaf-card materials (textured); fall back to the own leaf greens.
    for i, path in enumerate(CARD_MAT_PATHS):
        m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
        if m is None:
            m = M[("leaf", "leaf2", "leaf3", "leaf")[i]]
            log("leaf-card material %s missing; using own %s" % (path, m.get_name()))
        M["leafcard%d" % i] = m
    # Tree meshes from street life; fall back to engine shapes so nothing stops the run.
    fallbacks = {"trunk": CYL, "limb": CYL, "leafA": SPHERE, "leafB": SPHERE}
    for key, path in MESH_PATHS.items():
        m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
        if m is None:
            log("mesh %s missing; using %s" % (path, fallbacks[key]))
            m = unreal.load_asset(fallbacks[key])
        if m is None:
            raise RuntimeError("no mesh for %s (swarm key %s)" % (path, key))
        SM[key] = m
    SM["cube"] = unreal.load_asset(CUBE)
    SM["cyl"] = unreal.load_asset(CYL)
    SM["sph"] = unreal.load_asset(SPHERE)
    for k in ("cube", "cyl", "sph"):
        if SM[k] is None:
            raise RuntimeError("engine shape missing: %s" % k)


# ------------------------------------------------------------------ instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z),
                            unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh_key, mat_key, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a fwcfx_ actor to clean up next run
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
    comp.set_static_mesh(SM[mesh_key])
    if mat_key is not None:
        comp.set_material(0, M[mat_key])
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception:  # noqa: BLE001
                    log("  note: ISM usage not flagged on %s" % base.get_name())
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW_WORDS = ("glow", "flame", "ember", "glass", "leafcard")


class Batch:
    """Queues instances by (label, mesh, material); flush() makes one ISM actor per queue, plus signs/lights."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh_key, mat_key, t, shadow=True):
        self.q.setdefault((label, mesh_key, mat_key), (shadow, []))[1].append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, "cube", mk, xform(x, y, zc, yaw, sx / 100.0, sy / 100.0, sz / 100.0, pitch, roll), shadow)

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None, shadow=True):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, "cyl", mk, xform(x, y, zc, yaw, r / 50.0, ry / 50.0, length / 100.0, pitch, roll), shadow)

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, "sph", mk, xform(x, y, zc, yaw, rx / 50.0, ry / 50.0, rz / 50.0, pitch, roll), shadow)

    def addk(self, label, mesh_key, mk, t, shadow=True):
        self._put(label, mesh_key, mk, t, shadow)

    def seg(self, label, mesh_key, mk, p0, p1, r, shadow=True):
        """A z-up, 100 cm tall, 50 cm radius mesh stretched from p0 (bottom) to p1 (top)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.addk(label, mesh_key, mk,
                  xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2,
                        yaw, r / 50.0, r / 50.0, ln / 100.0, pitch=pitch), shadow)

    def text(self, label, txt, x, y, z, yaw, size, rgb):
        self.texts.append((label, txt, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh_key, mk), (shadow, ts) in sorted(self.q.items()):
            sh = shadow and not any(w in (mk or "") for w in NO_SHADOW_WORDS)
            ism_actor("%s_%s_%s" % (label, mesh_key, mk or "own"), mesh_key, mk, ts, sh)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights" % (n, len(self.q), len(self.texts), len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []
        return n


def text_now(label, txt, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", txt)
    except Exception:  # noqa: BLE001
        c.set_text(txt)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log("  text alignment not set for %s: %s" % (label, e))
    try:
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log("  text material not set for %s: %s" % (label, e))
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """Local offset (lx forward, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Fr:
    """A local frame: lx forward, ly left, z absolute. Parts take z0..z1."""

    def __init__(self, b, ox, oy, yaw=0.0):
        self.b, self.ox, self.oy, self.yaw = b, ox, oy, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll, shadow)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, zc, sx, sy, sz, self.yaw + yaw, pitch, roll, shadow)

    def cyl(self, label, mk, lx, ly, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, (z0 + z1) / 2.0, z1 - z0, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Fr(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ ground helpers
class Grounds:
    """Cached clear.ground() lookups (rounded to 25 cm so stations, tiles and rows share traces)."""

    def __init__(self, clear):
        self.clear = clear
        self.cache = {}

    def g(self, x, y):
        key = (round(x / 25.0) * 25.0, round(y / 25.0) * 25.0)
        if key not in self.cache:
            self.cache[key] = self.clear.ground(key[0], key[1])
        return self.cache[key]

    def steep(self, x, y, gz, limit=0.35, span=250.0):
        gx = self.g(x + span, y)
        gy = self.g(x, y + span)
        if gx is None or gy is None or gz is None:
            return True
        return abs(gx - gz) > span * limit or abs(gy - gz) > span * limit


def foot_raw(gr, y):
    """Last flat sample walking west from the strip's east edge before the ground rises: the cliff-foot toe.

    Rise = more than 300 cm over the east baseline, or more than 180 cm over one 500 cm step. When the
    ground never rises inside the strip the toe is taken near the west edge."""
    xs = [X1 - 500.0 * i for i in range(9)]           # -100000 .. -104000
    baseline = None
    prev_x = prev_g = None
    for x in xs:
        gz = gr.g(x, y)
        if gz is None:
            continue
        if baseline is None:
            baseline = gz
        elif (gz - baseline > 300.0) or (prev_g is not None and gz - prev_g > 180.0):
            return prev_x if prev_x is not None else x, baseline
        prev_x, prev_g = x, gz
    return X0 + 600.0, baseline


def foot_near(gr, y):
    """Median toe x over five stations around y (a smooth foot line for one site)."""
    vals = sorted(foot_raw(gr, yy)[0] for yy in (y - 1600.0, y - 800.0, y, y + 800.0, y + 1600.0))
    return vals[2]


# ------------------------------------------------------------------ terraces
DECK_HX, DECK_HY = 950.0, 1200.0     # deck half sizes (x east-west, y along the foot)


def sofa(f, tag, lx, ly, ztop, yaw=0.0):
    """A two-seat lounge sofa with cream cushions and a navy pillow, facing local +x turned yaw."""
    g = f.sub(lx, ly, yaw)
    g.box(tag + "_base", "blackmetal", 0.0, 0.0, ztop, ztop + 38.0, 85.0, 205.0)
    g.box(tag + "_back", "blackmetal", -38.0, 0.0, ztop + 38.0, ztop + 90.0, 14.0, 205.0)
    g.box(tag + "_arm_l", "blackmetal", 0.0, 99.0, ztop + 38.0, ztop + 64.0, 85.0, 12.0)
    g.box(tag + "_arm_r", "blackmetal", 0.0, -99.0, ztop + 38.0, ztop + 64.0, 85.0, 12.0)
    g.box(tag + "_seat", "cream", 3.0, 0.0, ztop + 38.0, ztop + 55.0, 72.0, 196.0)
    g.box(tag + "_cush_l", "cream", -28.0, 48.0, ztop + 50.0, ztop + 84.0, 12.0, 90.0, pitch=-10.0)
    g.box(tag + "_cush_r", "cream", -28.0, -48.0, ztop + 50.0, ztop + 84.0, 12.0, 90.0, pitch=-10.0)
    g.box(tag + "_pillow", "navy", -18.0, 58.0, ztop + 55.0, ztop + 88.0, 16.0, 36.0, yaw=18.0)


def lounger(f, tag, lx, ly, ztop, yaw=0.0):
    """A sun lounger facing local +x: cream bed on a black frame, raised backrest at -lx."""
    g = f.sub(lx, ly, yaw)
    g.box(tag + "_bed", "cream", 0.0, 0.0, ztop + 28.0, ztop + 42.0, 185.0, 72.0)
    g.box(tag + "_frame", "blackmetal", 0.0, 0.0, ztop + 18.0, ztop + 28.0, 178.0, 64.0)
    for sx in (-80.0, 80.0):
        for sy in (-26.0, 26.0):
            g.box(tag + "_leg", "blackmetal", sx, sy, ztop, ztop + 18.0, 6.0, 6.0)
    g.box(tag + "_rest", "cream", -70.0, 0.0, ztop + 42.0, ztop + 80.0, 62.0, 72.0, pitch=-26.0)


def planter(f, tag, lx, ly, ztop, big=False):
    r = 78.0 if big else 58.0
    f.cyl(tag + "_pot", "stone", lx, ly, ztop, ztop + 55.0, r)
    f.cyl(tag + "_soil", "soil", lx, ly, ztop + 48.0, ztop + 56.0, r - 8.0)
    f.ell(tag + "_bush_a", "leaf", lx, ly, ztop + 105.0, r * 0.75, r * 0.75, 48.0)
    f.ell(tag + "_bush_b", "leaf2", lx + r * 0.4, ly - r * 0.3, ztop + 86.0, r * 0.48, r * 0.48, 34.0)
    f.ell(tag + "_bush_c", "leaf3", lx - r * 0.38, ly + r * 0.34, ztop + 90.0, r * 0.44, r * 0.44, 32.0)


def glass_rail_x(f, tag, lx0, lx1, ly, ztop):
    """Frameless glass balustrade along local x at ly: steel posts, shoe and glass panel."""
    n = max(1, int(round((lx1 - lx0) / 400.0)))
    for i in range(n + 1):
        f.box(tag + "_post", "steel", lx0 + (lx1 - lx0) * i / n, ly, ztop, ztop + 108.0, 8.0, 8.0)
    f.box(tag + "_shoe", "steel", (lx0 + lx1) / 2.0, ly, ztop, ztop + 12.0, abs(lx1 - lx0), 10.0, shadow=False)
    f.box(tag + "_glass", "glass", (lx0 + lx1) / 2.0, ly, ztop + 12.0, ztop + 105.0, abs(lx1 - lx0), 4.0, shadow=False)


def glass_rail_y(f, tag, lx, ly0, ly1, ztop):
    """Frameless glass balustrade along local y at lx."""
    n = max(1, int(round((ly1 - ly0) / 400.0)))
    for i in range(n + 1):
        f.box(tag + "_post", "steel", lx, ly0 + (ly1 - ly0) * i / n, ztop, ztop + 108.0, 8.0, 8.0)
    f.box(tag + "_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0), shadow=False)
    f.box(tag + "_glass", "glass", lx, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 105.0, 4.0, abs(ly1 - ly0), shadow=False)


def festoon(f, tag, ztop):
    """Dark poles at the four deck corners with sagging lit wires between consecutive pairs (closed loop)."""
    corners = [(-800.0, -1050.0), (800.0, -1050.0), (800.0, 1050.0), (-800.0, 1050.0)]
    for (lx, ly) in corners:
        f.cyl(tag + "_pole", "blackmetal", lx, ly, ztop, ztop + 300.0, 5.0)
        f.box(tag + "_cap", "glow", lx, ly, ztop + 298.0, ztop + 308.0, 10.0, 10.0, shadow=False)
    b = f.b
    for k in range(len(corners)):
        p0, p1 = corners[k], corners[(k + 1) % len(corners)]
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(4, int(span / 110.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 55.0 * 4.0 * t * (1.0 - t)
            wx, wy = f.world(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)
            wz = ztop + 300.0 - sag
            if prev is not None:
                mx, my, mz = (prev[0] + wx) / 2.0, (prev[1] + wy) / 2.0, (prev[2] + wz) / 2.0
                ln = math.hypot(wx - prev[0], wy - prev[1]) + 4.0
                ang = math.degrees(math.atan2(wy - prev[1], wx - prev[0]))
                b.box(tag + "_wire", "blackmetal", mx, my, mz, ln, 2.0, 3.0, yaw=ang, shadow=False)
            if 0 < i < n and i % 2 == 0:
                b.box(tag + "_bulb", "glow", wx, wy, wz - 11.0, wz - 4.0, 7.0, 7.0, shadow=False)
            prev = (wx, wy, wz)


def build_terrace(b, clear, gr, tag, cy, name):
    """Queue one cliff-side lounge terrace at centre y cy. False (nothing queued) when the site fails."""
    foot = foot_near(gr, cy)
    cx = max(min(foot + 500.0, X1 - 1000.0), X0 + DECK_HX + 50.0)
    samples = []
    for lx in (-750.0, -350.0, 100.0, 550.0, 850.0):
        for ly in (-950.0, 0.0, 950.0):
            gz = gr.g(cx + lx, cy + ly)
            if gz is None:
                log("skip terrace %s at y %.0f: no ground at (%.0f, %.0f)" % (tag, cy, cx + lx, cy + ly))
                return False
            samples.append(gz)
    gmin, gmax = min(samples), max(samples)
    deck = gmax + 140.0
    if deck - gmin > 700.0:
        log("skip terrace %s at y %.0f: ground drops %.0f cm across the deck, too steep to terrace"
            % (tag, cy, deck - gmin))
        return False
    found = gmin - 380.0
    x0, x1 = cx - DECK_HX - 60.0, cx + DECK_HX + 60.0
    y0, y1 = cy - DECK_HY - 60.0, cy + DECK_HY + 60.0
    if not clear.is_clear(x0, x1, y0, y1, found, deck + 700.0, margin=50.0,
                          what="terrace %s (y %.0f)" % (tag, cy)):
        return False

    f = Fr(b, cx, cy, 0.0)
    pz = deck + 5.0                       # paver top: everything furniture stands here
    # Foundations: front/back walls full width, side walls butted between them (no corner overlaps).
    f.box(tag + "_found_w", "stone_dark", -DECK_HX + 60.0, 0.0, found, deck - 40.0, 120.0, 2 * DECK_HY + 120.0)
    f.box(tag + "_found_e", "stone_dark", DECK_HX - 60.0, 0.0, found, deck - 40.0, 120.0, 2 * DECK_HY + 120.0)
    for s in (1.0, -1.0):
        f.box(tag + "_found_s", "stone_dark", 0.0, s * (DECK_HY - 60.0), found, deck - 40.0,
              2 * DECK_HX - 240.0, 120.0)
    # Slab and paver field (pavers 5 cm thick with joints showing the slab).
    f.box(tag + "_slab", "concrete", 0.0, 0.0, deck - 45.0, deck, 2 * DECK_HX, 2 * DECK_HY)
    nx, ny = 4, 6
    for i in range(nx):
        for j in range(ny):
            f.boxc(tag + "_paver", "stone", -DECK_HX + (i + 0.5) * 2 * DECK_HX / nx,
                   -DECK_HY + (j + 0.5) * 2 * DECK_HY / ny, deck + 2.5,
                   2 * DECK_HX / nx - 3.0, 2 * DECK_HY / ny - 3.0, 5.0, shadow=False)
    # Low stone parapet against the rock (west edge) with a pale cap.
    f.box(tag + "_par_w", "stone", -DECK_HX + 70.0, 0.0, pz, pz + 115.0, 140.0, 2 * DECK_HY - 40.0)
    f.box(tag + "_parcap_w", "concrete", -DECK_HX + 70.0, 0.0, pz + 115.0, pz + 133.0, 160.0, 2 * DECK_HY - 40.0)
    # Glass rails: east edge in two runs leaving the centre stair gap, and both side edges.
    glass_rail_y(f, tag + "_rail_e_s", DECK_HX - 12.0, -DECK_HY + 16.0, -340.0, pz)
    glass_rail_y(f, tag + "_rail_e_n", DECK_HX - 12.0, 340.0, DECK_HY - 16.0, pz)
    for s in (1.0, -1.0):
        glass_rail_x(f, tag + "_rail_side", -DECK_HX + 150.0, DECK_HX - 16.0, s * (DECK_HY - 12.0), pz)
    # Solid stone stair down the east gap to the paving.
    for i in range(4):
        top = pz - (i + 1) * 28.0
        f.box(tag + "_step", "stone", DECK_HX + 30.0 + i * 56.0, 0.0, gmin - 200.0, top, 56.0, 660.0)
    # Lit sign pier beside the stair landing, name facing out over the blocks (+x).
    f.box(tag + "_signpier", "stone_dark", DECK_HX + 120.0, 560.0, gmin - 100.0, pz + 235.0, 95.0, 95.0)
    f.box(tag + "_signcap", "glow", DECK_HX + 120.0, 560.0, pz + 235.0, pz + 245.0, 104.0, 104.0, shadow=False)
    sx, sy = f.world(DECK_HX + 172.0, 560.0)
    b.text(tag + "_sign", name, sx, sy, pz + 140.0, 0.0, 36.0, (255, 214, 160))

    # Fire pit: stone drum, steel rim, ember bed, logs across it, a flame glow, sofas facing it.
    fx, fy = -300.0, -250.0
    f.cyl(tag + "_fire_base", "stone_dark", fx, fy, pz, pz + 55.0, 118.0)
    f.cyl(tag + "_fire_rim", "steel", fx, fy, pz + 52.0, pz + 64.0, 128.0)
    f.cyl(tag + "_fire_ember", "ember", fx, fy, pz + 56.0, pz + 68.0, 96.0)
    for off in (-30.0, 0.0, 30.0):
        wx0, wy0 = f.world(fx + off, fy - 58.0)
        wx1, wy1 = f.world(fx + off, fy + 58.0)
        b.seg(tag + "_fire_log", "cyl", "stone_dark", (wx0, wy0, pz + 72.0), (wx1, wy1, pz + 72.0), 7.0)
    f.ell(tag + "_fire_flame", "flame", fx, fy, pz + 125.0, 40.0, 40.0, 68.0, shadow=False)
    sofa(f, tag + "_sofa_w", fx - 380.0, fy, pz, yaw=0.0)
    sofa(f, tag + "_sofa_e", fx + 380.0, fy, pz, yaw=180.0)
    sofa(f, tag + "_sofa_n", fx, fy + 400.0, pz, yaw=-90.0)
    f.cyl(tag + "_sidetab", "stone", fx + 380.0, fy + 260.0, pz, pz + 52.0, 26.0)
    f.cyl(tag + "_sidetab_top", "concrete", fx + 380.0, fy + 260.0, pz + 52.0, pz + 58.0, 30.0)
    # View loungers along the east rail and a cafe table on the open south half.
    lounger(f, tag + "_lounge_a", 480.0, 520.0, pz, yaw=0.0)
    lounger(f, tag + "_lounge_b", 480.0, 830.0, pz, yaw=0.0)
    f.cyl(tag + "_ctab_top", "stone", 420.0, -820.0, pz + 70.0, pz + 76.0, 62.0)
    f.cyl(tag + "_ctab_ped", "blackmetal", 420.0, -820.0, pz, pz + 70.0, 7.0)
    f.cyl(tag + "_ctab_foot", "blackmetal", 420.0, -820.0, pz, pz + 6.0, 30.0)
    for (clx, cly, cyaw) in ((285.0, -820.0, 0.0), (555.0, -820.0, 180.0)):
        g = f.sub(clx, cly, cyaw)
        g.box(tag + "_chair_seat", "cream", 0.0, 0.0, pz + 42.0, pz + 50.0, 46.0, 46.0)
        g.box(tag + "_chair_back", "blackmetal", -23.0, 0.0, pz + 50.0, pz + 96.0, 6.0, 46.0)
        for sx_ in (-18.0, 18.0):
            for sy_ in (-18.0, 18.0):
                g.box(tag + "_chair_leg", "blackmetal", sx_, sy_, pz, pz + 42.0, 4.0, 4.0)
    # Pergola over the north-west corner with a drinks counter and stools under it.
    pcx, pcy = -320.0, 760.0
    for sx_ in (-1.0, 1.0):
        for sy_ in (-1.0, 1.0):
            f.box(tag + "_perg_post", "blackmetal", pcx + sx_ * 560.0, pcy + sy_ * 360.0, pz, pz + 275.0, 14.0, 14.0)
    f.box(tag + "_perg_beam_w", "blackmetal", pcx - 560.0, pcy, pz + 275.0, pz + 291.0, 12.0, 760.0)
    f.box(tag + "_perg_beam_e", "blackmetal", pcx + 560.0, pcy, pz + 275.0, pz + 291.0, 12.0, 760.0)
    f.box(tag + "_perg_beam_n", "blackmetal", pcx, pcy + 360.0, pz + 275.0, pz + 291.0, 1108.0, 12.0)
    f.box(tag + "_perg_beam_s", "blackmetal", pcx, pcy - 360.0, pz + 275.0, pz + 291.0, 1108.0, 12.0)
    sx_ = pcx - 560.0
    while sx_ <= pcx + 560.0:
        f.box(tag + "_perg_slat", "blackmetal", sx_ + 4.5, pcy, pz + 291.0, pz + 299.0, 9.0, 760.0, shadow=False)
        sx_ += 56.0
    f.box(tag + "_counter", "blackmetal", pcx - 430.0, pcy, pz, pz + 104.0, 90.0, 560.0)
    f.box(tag + "_counter_top", "stone", pcx - 430.0, pcy, pz + 104.0, pz + 112.0, 106.0, 576.0)
    f.box(tag + "_counter_strip", "glow", pcx - 382.0, pcy, pz + 20.0, pz + 26.0, 6.0, 470.0, shadow=False)
    for sly in (-170.0, 0.0, 170.0):
        f.cyl(tag + "_stool_seat", "cream", pcx - 300.0, pcy + sly, pz + 72.0, pz + 80.0, 21.0)
        f.cyl(tag + "_stool_post", "blackmetal", pcx - 300.0, pcy + sly, pz + 8.0, pz + 72.0, 3.5)
        f.cyl(tag + "_stool_foot", "blackmetal", pcx - 300.0, pcy + sly, pz, pz + 8.0, 20.0)
    # Planters at the open corners.
    planter(f, tag + "_plant_sw", -720.0, -980.0, pz, big=True)
    planter(f, tag + "_plant_se", 720.0, -980.0, pz)
    planter(f, tag + "_plant_ne", 720.0, 980.0, pz)
    # Uplights on the rock: fixtures at the west edge tilted up the face, one wash light per terrace.
    for uy in (-850.0, 0.0, 850.0):
        f.cyl(tag + "_uplight_base", "blackmetal", -DECK_HX + 190.0, uy, pz, pz + 26.0, 16.0)
        wx0, wy0 = f.world(-DECK_HX + 190.0, uy)
        wx1, wy1 = f.world(-DECK_HX + 150.0, uy)
        b.seg(tag + "_uplight_stem", "cyl", "blackmetal", (wx0, wy0, pz + 22.0), (wx1, wy1, pz + 58.0), 5.0)
        f.ell(tag + "_uplight_head", "glow", -DECK_HX + 145.0, uy, pz + 62.0, 17.0, 17.0, 11.0,
              pitch=40.0, shadow=False)
    festoon(f, tag + "_fest", pz)
    # Warm shadowless lights: fire, pergola bar, and the rock wash.
    lx_, ly_ = f.world(fx, fy)
    b.light(tag + "_fire_light", lx_, ly_, pz + 210.0, 1300.0, 2400.0, (255, 170, 90))
    lx_, ly_ = f.world(pcx, pcy)
    b.light(tag + "_bar_light", lx_, ly_, pz + 250.0, 1000.0, 2400.0)
    lx_, ly_ = f.world(-DECK_HX + 260.0, 0.0)
    b.light(tag + "_rock_wash", lx_, ly_, pz + 340.0, 1700.0, 4000.0, (255, 190, 120))

    clear.claim(x0, x1, y0, y1, found, deck + 700.0)
    bump("terraces")
    log("built terrace %s (%s) at (%.0f, %.0f) deck %.0f, %.0f cm over its lowest ground, toe x %.0f"
        % (tag, name, cx, cy, deck, deck - gmin, foot))
    return True


# ------------------------------------------------------------------ groundcover tiles
def build_groundcover(b, clear, gr):
    """Lawn (two greens, checker) and paving tiles over every flat cell of the strip."""
    ys = []
    y = Y0
    while y < Y1:
        ys.append(y)
        y += TILE
    ys.append(Y1)
    built = paved = 0
    for ix in range(4):
        x0 = X0 + ix * TILE
        x1 = x0 + TILE
        for iy in range(len(ys) - 1):
            ty0, ty1 = ys[iy], ys[iy + 1]
            cx, cy = (x0 + x1) / 2.0, (ty0 + ty1) / 2.0
            corners = [gr.g(x, yy) for x in (x0, x1) for yy in (ty0, ty1)]
            corners.append(gr.g(cx, cy))
            if any(v is None for v in corners):
                continue
            if max(corners) - min(corners) > 500.0:
                continue                      # slope/cliff cell: trellis, trees and rocks cover it
            top = max(corners) + 10.0
            bot = min(corners) - 70.0
            what = "ground tile x %.0f y %.0f" % (cx, cy)
            if not clear.is_clear(x0, x1, ty0, ty1, bot, top + 2.0, margin=0.0, what=what):
                continue
            if ix == 3 or (ix == 2 and iy % 10 == 5):
                mk = "paving"
                paved += 1
            else:
                mk = "lawn" if (ix + iy) % 2 == 0 else "lawn2"
            b.box("tile_" + mk, mk, cx, cy, (bot + top) / 2.0, TILE, TILE, top - bot, shadow=False)
            # Deliberately sub-SURFACE_H claim: the tile reads as ground, so a tree trunk can stand
            # through it and the next tile can butt against it. Tall things were already checked above.
            clear.claim(x0, x1, ty0, ty1, top - 34.0, top)
            built += 1
    bump("tiles", built)
    bump("paving_tiles", paved)
    log("groundcover: %d tiles over the dirt (%d paving, %d lawn)" % (built, paved, built - paved))
    return built


# ------------------------------------------------------------------ trellis screen
def build_trellis(b, clear, gr, stations):
    """Steel trellis with climbers along the traced cliff-foot toe, segment by segment."""
    built = posts = clusters = 0
    for i in range(len(stations) - 1):
        y0s, y1s = stations[i][0], stations[i + 1][0]
        foot = (stations[i][1] + stations[i + 1][1]) / 2.0
        xt = min(max(foot - 350.0, X0 + 150.0), X1 - 150.0)
        g0 = gr.g(xt, y0s)
        g1 = gr.g(xt, y1s)
        if g0 is None or g1 is None:
            log("skip trellis segment y %.0f..%.0f: no ground at the toe" % (y0s, y1s))
            continue
        zbot = min(g0, g1) - 40.0
        ztop = max(g0, g1) + 920.0
        # Exact segment bounds with margin 0: the neighbouring segment's claim touches at the shared
        # station line but (strict overlap test) does not block, and posts are drawn only at the
        # segment start and middle so no post instance is duplicated at a joint.
        if not clear.is_clear(xt - 90.0, xt + 90.0, y0s, y1s, zbot, ztop, margin=0.0,
                              what="trellis y %.0f..%.0f" % (y0s, y1s)):
            continue
        # Posts at the segment start and middle, each stood on its own traced ground.
        for py in (y0s, (y0s + y1s) / 2.0):
            pg = gr.g(xt, py)
            if pg is None:
                continue
            b.cyl("trellis_post", "blackmetal", xt, py, (pg - 40.0 + pg + 880.0) / 2.0, 920.0, 9.0)
            posts += 1
        # Horizontal rails following the grade between segment ends (interpolated heights).
        for hh in (300.0, 600.0, 880.0):
            b.seg("trellis_rail", "cyl", "steel", (xt, y0s, g0 + hh), (xt, y1s, g1 + hh), 6.0, shadow=False)
        # Climber foliage masses against the frame, plus leaf cards sprinkled through.
        for frac in (0.25, 0.75):
            py = y0s + (y1s - y0s) * frac
            pg = g0 + (g1 - g0) * frac
            for hh, mk in ((330.0, "leaf2"), (640.0, "leaf"), (850.0, "leaf3")):
                b.ell("climber", mk, xt + rng.uniform(-25.0, 25.0), py + rng.uniform(-90.0, 90.0),
                      pg + hh, 95.0, rng.uniform(300.0, 380.0), rng.uniform(240.0, 310.0),
                      yaw=rng.uniform(0.0, 180.0))
                clusters += 1
            for _ in range(2):
                mesh = "leafA" if rng.random() < 0.5 else "leafB"
                mk = "leafcard%d" % rng.randint(0, 3)
                s = rng.uniform(1.8, 2.6)
                b.addk("climber_card", mesh, mk,
                       xform(xt + rng.uniform(-60.0, 60.0), py + rng.uniform(-160.0, 160.0),
                             pg + rng.uniform(200.0, 860.0), rng.uniform(0.0, 360.0),
                             s, s * rng.uniform(0.9, 1.1), rng.uniform(1.6, 2.2),
                             pitch=rng.uniform(-14.0, 14.0), roll=rng.uniform(-14.0, 14.0)), shadow=False)
        # Foot uplights: a fixture every segment-group, a real warm light every other one.
        if i % 6 == 0:
            py = (y0s + y1s) / 2.0
            pg = gr.g(xt + 180.0, py)
            if pg is not None:
                b.cyl("foot_uplight", "blackmetal", xt + 180.0, py, (pg + pg + 30.0) / 2.0, 30.0, 14.0)
                b.cyl("foot_uplight_glow", "glow", xt + 160.0, py, (pg + 34.0 + pg + 44.0) / 2.0, 10.0, 10.0,
                      shadow=False)
                if (i // 6) % 2 == 0:
                    b.light("foot_uplight_light_%d" % i, xt + 260.0, py, pg + 260.0, 750.0, 3400.0,
                            (255, 195, 130))
        clear.claim(xt - 90.0, xt + 90.0, y0s, y1s, zbot, ztop)
        built += 1
    bump("trellis_segments", built)
    bump("trellis_posts", posts)
    bump("climber_clusters", clusters)
    log("trellis: %d segments, %d posts, %d climber clusters along the foot" % (built, posts, clusters))
    return built


# ------------------------------------------------------------------ trees, shrubs, rocks
LEAF_KEYS = ("leaf", "leaf2", "leaf3")


def build_tree(b, clear, gr, x, y, row, hmin, hmax, crown_r, tag):
    """One tall leafy tree stood on traced ground. Trunk-scale clearance so crowns can merge into a belt."""
    for shift in (0.0, 450.0, 900.0, 1350.0, 1800.0):
        tx = x + shift
        if tx > X1 - 300.0:
            break
        gz = gr.g(tx, y)
        if gz is None or gr.steep(tx, y, gz, limit=0.35, span=250.0):
            continue
        if not clear.is_clear(tx - 140.0, tx + 140.0, y - 140.0, y + 140.0, gz - 40.0, gz + 2700.0,
                              margin=30.0, what="tree %s y %.0f" % (tag, y)):
            return False
        h = rng.uniform(hmin, hmax)
        lean_x = tx + rng.uniform(-110.0, 110.0)
        lean_y = y + rng.uniform(-110.0, 110.0)
        top = (lean_x, lean_y, gz + h * 0.62)
        b.seg(tag + "_trunk", "trunk", "bark", (tx, y, gz - 50.0), top, rng.uniform(36.0, 50.0))
        centres = [(lean_x, lean_y, gz + h * 0.62 + 90.0)]
        for _ in range(rng.randint(3, 4)):
            lh = gz + h * rng.uniform(0.40, 0.60)
            a = math.radians(rng.uniform(0.0, 360.0))
            ll = crown_r * rng.uniform(0.55, 0.85)
            ex, ey = lean_x + math.cos(a) * ll, lean_y + math.sin(a) * ll
            ez = min(lh + rng.uniform(300.0, 620.0), gz + h - 60.0)
            b.seg(tag + "_limb", "limb", "bark", (lean_x, lean_y, lh), (ex, ey, ez), rng.uniform(11.0, 16.0))
            centres.append((ex, ey, ez))
        for (cx_, cy_, cz_) in centres:
            mk = rng.choice(LEAF_KEYS)
            b.ell(tag + "_crown", mk, cx_ + rng.uniform(-70.0, 70.0), cy_ + rng.uniform(-70.0, 70.0),
                  cz_ + rng.uniform(-40.0, 90.0), crown_r * rng.uniform(0.52, 0.68),
                  crown_r * rng.uniform(0.52, 0.68), crown_r * rng.uniform(0.38, 0.50),
                  yaw=rng.uniform(0.0, 180.0))
            for _ in range(rng.randint(1, 2)):
                mesh = "leafA" if rng.random() < 0.5 else "leafB"
                card_mk = "leafcard%d" % rng.randint(0, 3)
                s = rng.uniform(3.0, 4.4)
                b.addk(tag + "_leafcard", mesh, card_mk,
                       xform(cx_ + rng.uniform(-130.0, 130.0), cy_ + rng.uniform(-130.0, 130.0),
                             cz_ + rng.uniform(-90.0, 160.0), rng.uniform(0.0, 360.0),
                             s, s * rng.uniform(0.9, 1.1), rng.uniform(2.6, 3.8),
                             pitch=rng.uniform(-16.0, 16.0), roll=rng.uniform(-16.0, 16.0)), shadow=False)
        b.ell(tag + "_soil", "soil", tx, y, gz + 6.0, 190.0, 190.0, 36.0, yaw=rng.uniform(0.0, 180.0))
        clear.claim(tx - 140.0, tx + 140.0, y - 140.0, y + 140.0, gz - 40.0, gz + h + 500.0)
        bump("trees_" + row)
        return True
    return False


def build_shrub(b, clear, gr, x, y, tag):
    gz = gr.g(x, y)
    if gz is None or gr.steep(x, y, gz, limit=0.55, span=220.0):
        return False
    r = 135.0
    if not clear.is_clear(x - r, x + r, y - r, y + r, gz - 20.0, gz + 320.0, margin=20.0,
                          what="shrub %s y %.0f" % (tag, y)):
        return False
    b.ell(tag + "_soil", "soil", x, y, gz + 2.0, rng.uniform(110.0, 150.0), rng.uniform(110.0, 150.0), 30.0)
    for _ in range(3):
        b.ell(tag + "_bush", rng.choice(LEAF_KEYS), x + rng.uniform(-70.0, 70.0), y + rng.uniform(-70.0, 70.0),
              gz + rng.uniform(95.0, 165.0), rng.uniform(130.0, 185.0), rng.uniform(130.0, 185.0),
              rng.uniform(95.0, 140.0), yaw=rng.uniform(0.0, 180.0))
    clear.claim(x - r, x + r, y - r, y + r, gz - 20.0, gz + 320.0)
    bump("shrubs")
    return True


def build_rock(b, clear, gr, x, y, tag):
    gz = gr.g(x, y)
    if gz is None:
        return False
    r = 170.0
    if not clear.is_clear(x - r, x + r, y - r, y + r, gz - 70.0, gz + 240.0, margin=20.0,
                          what="rock %s y %.0f" % (tag, y)):
        return False
    b.ell(tag + "_rock", "rock", x, y, gz + 15.0, rng.uniform(120.0, 205.0), rng.uniform(100.0, 170.0),
          rng.uniform(70.0, 125.0), yaw=rng.uniform(0.0, 180.0),
          pitch=rng.uniform(-10.0, 10.0), roll=rng.uniform(-10.0, 10.0))
    clear.claim(x - r, x + r, y - r, y + r, gz - 70.0, gz + 240.0)
    bump("rocks")
    return True


def station_foot(stations, y):
    """Smoothed toe x at the station nearest y."""
    idx = int(round((y - stations[0][0]) / STATION))
    idx = max(0, min(len(stations) - 1, idx))
    return stations[idx][1]


def build_belt(b, clear, gr, stations):
    rows = (("west", 800.0, 340.0, 1750.0, 2450.0, 540.0),
            ("east", 2100.0, 430.0, 1250.0, 1850.0, 450.0))
    for (row, offset, spacing, hmin, hmax, crown_r) in rows:
        y = Y0 + 350.0 + (200.0 if row == "east" else 0.0)
        skipped = 0
        while y < Y1 - 300.0:
            jy = y + rng.uniform(-70.0, 70.0)
            x = station_foot(stations, jy) + offset + rng.uniform(-150.0, 150.0)
            x = min(max(x, X0 + 300.0), X1 - 600.0)
            if not build_tree(b, clear, gr, x, jy, row, hmin, hmax, crown_r, "tree_" + row):
                skipped += 1
            y += spacing
        log("tree row %s: %d built this run (%d skipped/blocked; see city_clear lines above)"
            % (row, COUNT.get("trees_" + row, 0), skipped))
    # Shrub underplanting between trellis and rows, alternating the two gaps.
    shrubs = 0
    y = Y0 + 250.0
    k = 0
    while y < Y1 - 200.0:
        jy = y + rng.uniform(-90.0, 90.0)
        off = 1250.0 if k % 2 == 0 else 1750.0
        x = min(max(station_foot(stations, jy) + off, X0 + 250.0), X1 - 400.0)
        if build_shrub(b, clear, gr, x, jy, "beltshrub"):
            shrubs += 1
        k += 1
        y += 650.0
    log("belt shrubs: %d built (of %d attempts)" % (shrubs, k))
    # Rocks seeded into the foot of the rise, west of the trellis line.
    rocks = 0
    y = Y0 + 600.0
    attempts = 0
    while y < Y1 - 400.0:
        jy = y + rng.uniform(-160.0, 160.0)
        x = min(max(station_foot(stations, jy) - 150.0, X0 + 250.0), X1 - 300.0)
        attempts += 1
        if build_rock(b, clear, gr, x, jy, "footrock"):
            rocks += 1
        y += 1700.0
    log("foot rocks: %d built (of %d attempts)" % (rocks, attempts))


# ------------------------------------------------------------------ run
def run():
    load_assets()
    prior = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        ea.destroy_actor(a)
    log("destroyed %d old %s actors" % (len(prior), P))

    clear = CC.Clearance(own_prefix=P, log=log)
    gr = Grounds(clear)
    b = Batch()

    # Foot stations every 8 m along the strip, median-smoothed so the belt line runs clean.
    stations = []
    y = Y0 + 400.0
    while y <= Y1 - 300.0:
        stations.append([y, foot_raw(gr, y)[0]])
        y += STATION
    for i in range(len(stations)):
        vals = sorted(stations[j][1] for j in range(max(0, i - 2), min(len(stations), i + 3)))
        stations[i][1] = vals[len(vals) // 2]
    log("foot stations: %d (toe x %.0f..%.0f)" % (len(stations), min(s[1] for s in stations),
                                                  max(s[1] for s in stations)))

    # 1. The three terraces first, so their claims keep tiles, trellis and trees off the decks.
    built_centres = []
    for ti, target in enumerate(TERRACE_TARGETS):
        for off in TERRACE_OFFSETS:
            cy = target + off
            if cy < Y0 + 1800.0 or cy > Y1 - 1800.0:
                continue
            if any(abs(cy - c) < 13000.0 for c in built_centres):
                continue
            tag = "terr%d_" % ti
            if build_terrace(b, clear, gr, tag, cy, TERRACE_NAMES[ti]):
                built_centres.append(cy)
                break
        else:
            log("WARNING: no terrace site passed for target y %.0f; that terrace is skipped" % target)
    log("terraces built: %d of 3 at y %s" % (len(built_centres),
                                             ", ".join("%.0f" % c for c in built_centres) or "none"))

    # 2. Lawn and paving over the dirt (flat cells only; the slope cells get planting instead).
    build_groundcover(b, clear, gr)

    # 3. Trellis screen with climbers along the foot.
    build_trellis(b, clear, gr, stations)

    # 4. The tall tree belt, shrubs and foot rocks.
    build_belt(b, clear, gr, stations)

    b.flush()
    log("done: %s" % ", ".join("%s=%d" % (k, COUNT[k]) for k in sorted(COUNT)) or "done: nothing built")
    log("skipped spots logged by city_clear above (blocked or no ground); hides: none")


try:
    run()
except Exception:
    L.append("ERROR:\n" + traceback.format_exc())
finally:
    try:
        with open(LOG_PATH, "w") as fh:
            fh.write("\n".join(L) + "\n")
    except Exception:
        pass
