"""par_piano_lounges_waterfront_v2: Waterfront piano lounges (job 1083, requeued).

SWARM.md job table, row 1083, word for word:
"| 1083 | `par_piano_lounges_waterfront_v2` | Waterfront piano lounges (requeued): glass-walled lounges with a grand piano, low sofas and water views | `ppwl2x_` | `City/Paradise/PianoLounges2` |  | open |"

Governing text (SWARM.md and RULES.md, word for word where they bind):
- "Additions only. Never replace, move, hide or delete anything already built... The only actors
  you destroy are your own prefix's, at the start of your run."
- "Import `unreal/Scripts/city_clear.py`, make one `Clearance(own_prefix=P, log=log)` at the
  start, and call `is_clear(...)` before you place each piece (or each group)... After you place
  something big, `claim(...)` its box. Stand things on `clear.ground(x, y)`, never on a guessed
  height." "Stay in your job's places."
- Paradise layer: "your own prefix and folder, `city_clear.Clearance` before every piece, stand on
  `clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no real
  brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces."
- Utopia rule (SWARM.md top): places to hang out and talk, added on top of what is built.

What it builds (label prefix ppwl2x_, folder City/Paradise/PianoLounges2; engine shapes only,
this job's own materials made in its own folder, nothing hidden, nothing removed except its
own prefix):
- Up to three glass-walled piano lounges in a row on the land side of the old west harbour
  quay (tower_city_bay's west bank: boardwalk deck x 5600..6500, water east of x 6500), each
  facing east over the water. Candidate centres run along the quay at x 3600 (hall west wall
  x 2650, east glass x 4150, terrace edge x 4750 -- clear of the promenade palms near x 5300
  and the boardwalk), tried south to north with two x fallbacks; each site must trace dry
  land varying at most 250 cm, stay clear of the River Walk keep-out and of the protected
  tower plaza and bay water, and pass `Clearance.is_clear` whole before anything is built
  (then `claim`ed), so the boardwalk, railings, palms, Ryan's tower and every earlier job's
  pieces are never touched. A site that fails while building is skipped whole.
- Each lounge: a soil plinth and stone pad; a low glass hall (cream west wall with three
  window slits, full-height glass east/north/south walls with slim black mullions, corner
  posts, a central double glass door onto an east water-view terrace, a deep roof slab with
  a black fascia, lit invented-name bands east and west, skylights, roof plant and a vent);
  inside, one black grand piano on a low riser (raised lid, keys, bench) angled toward the
  glass, a mic stand, two low sofas facing the piano with coffee and side tables (books,
  glasses, lanterns), two west armchairs facing the water, brass pendants, a drinks
  credenza with bottles and glasses against the west wall, a teal rug and round planters;
  on the terrace, two armchairs facing the bay, side tables, planters, a glass rail with a
  centre path gap, festoon strands between corner posts, bollard lanterns and a host stand
  by the door. Two capped warm point lights per lounge, no shadows. Repeated parts are
  instanced (one ISM actor per part). No people, no real brands, no browns on furniture.

Run in the live editor (PC session only, after tower_city_bay and the quay detail):
    py "Scripts/par_piano_lounges_waterfront_v2.py"
Log: par_piano_lounges_waterfront_v2.txt next to this script. Safe to re-run: every material
is loaded or made in this job's own folder first (a failure stops the run before anything is
destroyed), then every ppwl2x_ actor is destroyed and the same lounges are rebuilt.
Model: Muse Ember 1.1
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
import city_clear as CC  # noqa: E402 -- import-safe (no Unreal calls at import)
import city_plan as CP  # noqa: E402 -- import-safe (plain layout numbers)
try:
    import rw_keepout as RWK  # noqa: E402 -- import-safe; only defines the keep-out helper
except Exception:  # noqa: BLE001
    RWK = None

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "ppwl2x_"
FOLDER = "City/Paradise/PianoLounges2"
ASSETS = "/Game/City/Paradise/PianoLounges2"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WATER_Z = CP.WATER_Z        # bay water surface, -3750 (city_plan)
WATER_TOL = 5.0
MARGIN = 50.0
FLAT_TOL = 250.0            # max traced ground spread under one site (cm)
MAX_LOUNGES = 3
MAX_LIGHTS = 9

# Site footprint in the lounge frame: lx east (toward the water), ly north (along the quay).
SITE_LX0, SITE_LX1, SITE_LY = -1050.0, 1150.0, 1500.0
# Hall: lx -950..+550, ly -1200..+1200, glass z 24..386, roof slab z 420..448 (frame z: pad top = 0).
HALL_H = 420.0
GLASS_BOT, GLASS_TOP = 24.0, 386.0

LOUNGE_NAMES = ["THE GLASS KEYS", "PIANO ON THE QUAY", "NOCTURNE LOUNGE",
                "OVERTURE ON THE BAY", "THE IVORY LOUNGE", "WATERLIGHT KEYS"]

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ own materials
# key: (name, rgb, roughness, metallic, emissive, opacity or None). Every material is made
# in this job's own folder and never edited in place once created; shared materials are
# never touched. The glass is the one translucent material (opacity 0.28).
MAT_SPEC = {
    "soil_grey": ("M_Ppwl2_SoilGrey", (0.16, 0.17, 0.16), 0.95, 0.0, 0.0, None),
    "pad_stone": ("M_Ppwl2_PadStone", (0.55, 0.56, 0.55), 0.70, 0.0, 0.0, None),
    "terrace_stone": ("M_Ppwl2_TerraceStone", (0.48, 0.50, 0.50), 0.65, 0.0, 0.0, None),
    "floor_pale": ("M_Ppwl2_FloorPale", (0.66, 0.65, 0.60), 0.50, 0.0, 0.0, None),
    "rug_teal": ("M_Ppwl2_RugTeal", (0.05, 0.18, 0.20), 0.95, 0.0, 0.0, None),
    "cream_wall": ("M_Ppwl2_CreamWall", (0.82, 0.78, 0.68), 0.80, 0.0, 0.0, None),
    "dark_roof": ("M_Ppwl2_DarkRoof", (0.22, 0.23, 0.24), 0.80, 0.0, 0.0, None),
    "fascia_black": ("M_Ppwl2_FasciaBlack", (0.03, 0.03, 0.04), 0.40, 0.30, 0.0, None),
    "darkmetal": ("M_Ppwl2_DarkMetal", (0.10, 0.11, 0.12), 0.45, 0.80, 0.0, None),
    "steel": ("M_Ppwl2_Steel", (0.55, 0.57, 0.58), 0.35, 0.90, 0.0, None),
    "brass": ("M_Ppwl2_Brass", (0.62, 0.45, 0.18), 0.30, 0.90, 0.0, None),
    "piano_black": ("M_Ppwl2_PianoBlack", (0.015, 0.015, 0.018), 0.25, 0.10, 0.0, None),
    "keys_white": ("M_Ppwl2_KeysWhite", (0.90, 0.90, 0.88), 0.40, 0.0, 0.0, None),
    "glass": ("M_Ppwl2_Glass", (0.35, 0.52, 0.55), 0.08, 0.0, 0.0, 0.28),
    "cushion_cream": ("M_Ppwl2_CushionCream", (0.78, 0.74, 0.66), 0.95, 0.0, 0.0, None),
    "cushion_teal": ("M_Ppwl2_CushionTeal", (0.08, 0.32, 0.36), 0.95, 0.0, 0.0, None),
    "cushion_navy": ("M_Ppwl2_CushionNavy", (0.07, 0.11, 0.26), 0.95, 0.0, 0.0, None),
    "cushion_sage": ("M_Ppwl2_CushionSage", (0.45, 0.55, 0.44), 0.95, 0.0, 0.0, None),
    "pillow_plum": ("M_Ppwl2_PillowPlum", (0.30, 0.12, 0.28), 0.95, 0.0, 0.0, None),
    "marble_white": ("M_Ppwl2_MarbleWhite", (0.88, 0.87, 0.84), 0.25, 0.0, 0.0, None),
    "granite_dark": ("M_Ppwl2_GraniteDark", (0.09, 0.09, 0.10), 0.30, 0.0, 0.0, None),
    "bulb_warm": ("M_Ppwl2_BulbWarm", (1.0, 0.78, 0.50), 0.40, 0.0, 6.0, None),
    "led_warm": ("M_Ppwl2_LedWarm", (1.0, 0.62, 0.30), 0.50, 0.0, 5.0, None),
    "wire_black": ("M_Ppwl2_WireBlack", (0.02, 0.02, 0.02), 0.50, 0.0, 0.0, None),
    "flame": ("M_Ppwl2_Flame", (0.90, 0.45, 0.08), 0.40, 0.0, 4.0, None),
    "leaf": ("M_Ppwl2_Leaf", (0.06, 0.22, 0.08), 0.70, 0.0, 0.0, None),
    "planter_stone": ("M_Ppwl2_PlanterStone", (0.42, 0.43, 0.42), 0.80, 0.0, 0.0, None),
    "soil_dark": ("M_Ppwl2_SoilDark", (0.05, 0.05, 0.045), 0.95, 0.0, 0.0, None),
    "bottle_green": ("M_Ppwl2_BottleGreen", (0.05, 0.20, 0.12), 0.15, 0.0, 0.0, None),
    "bottle_teal": ("M_Ppwl2_BottleTeal", (0.08, 0.30, 0.32), 0.15, 0.0, 0.0, None),
    "flower_white": ("M_Ppwl2_FlowerWhite", (0.90, 0.88, 0.82), 0.60, 0.0, 0.0, None),
    "flower_gold": ("M_Ppwl2_FlowerGold", (0.85, 0.62, 0.15), 0.60, 0.0, 0.0, None),
}


def make_mat(name, rgb, rough, metal, emit, opacity):
    path = "%s/%s" % (ASSETS, name)
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception:  # noqa: BLE001
        pass
    try:
        m.set_editor_property("two_sided", True)
    except Exception:  # noqa: BLE001
        pass
    if opacity is not None:
        try:
            m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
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
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant",
                              unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    if opacity is not None:
        o = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 450)
        o.set_editor_property("r", float(opacity))
        mel.connect_material_property(o, "", MP.MP_OPACITY)
    mel.recompile_material(m)
    return m


def build_materials():
    """This job's own materials only, made in its own folder. Runs before anything is
    destroyed, so a failure stops the run with the old build intact."""
    for key, (name, rgb, rough, metal, emit, opacity) in MAT_SPEC.items():
        mat = make_mat(name, rgb, rough, metal, emit, opacity)
        if mat is None:
            raise RuntimeError("material %s did not load" % key)
        M[key] = mat
    for mesh in (CUBE, CYL, SPHERE):
        if unreal.load_asset(mesh) is None:
            raise RuntimeError("required engine mesh missing: " + mesh)
    log("materials: %d own materials in %s, none shared edited" % (len(M), ASSETS))


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM component)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError("mesh for %s did not load: %s" % (label, mesh))
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a ppwl2x_ actor to clean up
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:  # Map Check: ISM use
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    return a


NO_SHADOW = ("bulb", "led", "glass", "flame", "flower", "wire")


class Batch:
    """Queues instances by (part label, mesh, material key); flush() makes one ISM
    actor per queue, then the queued signs and lights."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []
        self.warned = 0

    def _put(self, label, mesh, mk, t):
        if mk not in MAT_SPEC:
            raise KeyError("material key %r is not in MAT_SPEC" % mk)
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            if self.warned < 20:
                log("WARNING: degenerate box %s at (%.0f,%.0f,%.0f) %.1fx%.1fx%.1f, skipped"
                    % (label, x, y, z, sx, sy, sz))
                self.warned += 1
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

    def text(self, label, words, x, y, z, yaw, size, rgb):
        self.texts.append((label, words, x, y, z, yaw, size, rgb))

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
            ism_actor("%s_%s_%s" % (label, mk, mesh.rsplit("/", 1)[-1]), mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights"
            % (n, len(self.q), len(self.texts), len(self.lights)))
        bump("instances", n)
        bump("ism_actors", len(self.q))
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, words, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw 0 faces +x (east, the water)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", words)
    except Exception:  # noqa: BLE001
        c.set_text(words)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log("  text alignment not set for %s: %s" % (label, e))
    try:
        if eal.does_asset_exist(TEXT_MAT):
            c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log("  text material not set for %s: %s" % (label, e))
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + "%s_%d" % (label, SEQ["text"]))
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + "%s_%d" % (label, SEQ["light"]))
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


WARM_TEXT = (255, 228, 190)


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: +lx forward (east, toward the water), +ly left (north, along the
    quay), lz up from oz (the pad top). Box z ranges are relative to oz."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0,
                   self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, label, mk, lx0, lx1, ly0, ly1, z0, z1):
        self.box(label, mk, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, z0, z1,
                 abs(lx1 - lx0), abs(ly1 - ly0))

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.w(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r,
                   self.yaw, 0.0, 0.0, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def rod(self, label, mk, a, b, w, h=None):
        """A straight bar of square section w (x h) from local point a to b (each (lx, ly, lz))."""
        h = w if h is None else h
        x0, y0 = self.w(a[0], a[1])
        x1, y1 = self.w(b[0], b[1])
        dx, dy, dz = x1 - x0, y1 - y0, b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        hl = math.hypot(dx, dy)
        pitch = math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz > 0 else -90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0,
                   self.oz + (a[2] + b[2]) / 2.0, ln, w, h, yaw, pitch)

    def text(self, label, words, lx, ly, zc, size, rgb=WARM_TEXT, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.text(label, words, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.w(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)


def world_rod(b, label, mk, p, q, w):
    Frame(b, 0.0, 0.0, 0.0).rod(label, mk, p, q, w)


def strand(f, a, b, top):
    """A sagging festoon strand between two local points a and b at height top (lz of f)."""
    ax, ay = f.w(a[0], a[1])
    bx, by = f.w(b[0], b[1])
    span = math.hypot(bx - ax, by - ay)
    sag = min(0.05 * span, 36.0)
    n = max(4, int(span // 180))
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t,
                    f.oz + top - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        world_rod(f.b, "wire", "wire_black", pts[j], pts[j + 1], 0.7)
        if 0 < j < n:
            xx, yy, zz = pts[j]
            f.b.ell("bulb", "bulb_warm", xx, yy, zz - 6.0, 3.2, 3.2, 4.4)
            f.b.cyl("bulb_socket", "fascia_black", xx, yy, zz - 0.9, 3.3, 1.3)
            bump("string_bulbs")


# ------------------------------------------------------------------ furniture (facing +lx in their own frame)
def sofa_low(f, lx, ly, face, length=280.0, cushion="cushion_cream", pillow="cushion_teal"):
    """A low three-seat sofa: dark base, seat and back cushions, low arms, two pillows."""
    g = f.sub(lx, ly, face)
    hl = length / 2.0
    for sx in (-38.0, 38.0):
        for sy in (-hl + 14.0, hl - 14.0):
            g.box("sofa_leg", "darkmetal", sx, sy, 0.0, 10.0, 5.0, 5.0)
    g.slab("sofa_base", "darkmetal", -47.0, 47.0, -hl, hl, 10.0, 28.0)
    n = 3 if length > 200.0 else 1
    seg = length / n
    for i in range(n):
        cy = -hl + seg * (i + 0.5)
        g.box("sofa_seat", cushion, 1.0, cy, 28.0, 46.0, 80.0, seg - 5.0)
        g.box("sofa_backcushion", cushion, -23.0, cy, 46.0, 84.0, 16.0, seg - 5.0)
    g.slab("sofa_back", "darkmetal", -47.0, -31.0, -hl, hl, 28.0, 88.0)
    for sgn in (-1.0, 1.0):
        g.box("sofa_arm", "darkmetal", 0.0, sgn * (hl - 8.0), 28.0, 60.0, 94.0, 16.0)
        g.boxc("sofa_armpad", cushion, 0.0, sgn * (hl - 8.0), 64.0, 88.0, 15.0, 8.0)
    for i, py in enumerate((-hl + 52.0, hl - 52.0)):
        g.boxc("sofa_pillow", pillow if i == 0 else "pillow_plum", -16.0, py, 62.0,
               14.0, 32.0, 32.0, yaw=(-12.0 if i == 0 else 12.0))
    bump("low_sofas")


def armchair(f, lx, ly, face, cushion="cushion_navy", pillow="cushion_teal"):
    g = f.sub(lx, ly, face)
    for sx in (-36.0, 36.0):
        for sy in (-32.0, 32.0):
            g.box("chair_leg", "darkmetal", sx, sy, 0.0, 10.0, 5.0, 5.0)
    g.slab("chair_base", "darkmetal", -44.0, 44.0, -44.0, 44.0, 10.0, 28.0)
    g.box("chair_seat", cushion, 1.0, 0.0, 28.0, 46.0, 76.0, 70.0)
    g.slab("chair_back", "darkmetal", -44.0, -28.0, -44.0, 44.0, 28.0, 86.0)
    g.box("chair_backcushion", cushion, -20.0, 0.0, 46.0, 82.0, 16.0, 68.0)
    for sgn in (-1.0, 1.0):
        g.box("chair_arm", "darkmetal", 0.0, sgn * 36.0, 28.0, 58.0, 88.0, 16.0)
    g.boxc("chair_pillow", pillow, -14.0, 0.0, 60.0, 14.0, 30.0, 30.0, yaw=8.0)
    bump("armchairs")


def coffee_table(f, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("ctable_top", "marble_white", 0.0, 0.0, 40.0, 44.0, 54.0)
    g.cyl("ctable_stem", "darkmetal", 0.0, 0.0, 3.0, 40.0, 4.0)
    g.cyl("ctable_base", "darkmetal", 0.0, 0.0, 0.0, 3.0, 26.0)
    g.boxc("book", "cushion_navy", -14.0, 8.0, 47.0, 30.0, 22.0, 5.0, yaw=18.0)
    g.boxc("book", "cushion_teal", -12.0, 10.0, 52.0, 26.0, 19.0, 5.0, yaw=-8.0)
    g.cyl("ctable_glass", "glass", 20.0, -14.0, 44.0, 55.0, 3.6)
    bump("coffee_tables")


def side_table(f, lx, ly, z=0.0):
    g = f.sub(lx, ly, 0.0, z)
    g.cyl("stable_top", "marble_white", 0.0, 0.0, 50.0, 53.0, 27.0)
    g.cyl("stable_stem", "darkmetal", 0.0, 0.0, 2.0, 50.0, 3.0)
    g.cyl("stable_base", "darkmetal", 0.0, 0.0, 0.0, 2.5, 16.0)
    return g.oz


def lantern(f, lx, ly, z):
    g = f.sub(lx, ly)
    g.cyl("lantern_base", "fascia_black", 0.0, 0.0, z, z + 1.5, 6.5)
    g.cyl("lantern_glass", "glass", 0.0, 0.0, z + 1.5, z + 17.0, 5.5)
    g.cyl("lantern_flame", "flame", 0.0, 0.0, z + 2.0, z + 8.0, 2.0)
    g.cyl("lantern_cap", "fascia_black", 0.0, 0.0, z + 17.0, z + 18.5, 5.0)


def grand_piano(f, lx, ly, yaw=0.0):
    """A black grand piano on a low riser: body, raised lid, keys, legs, bench. No people."""
    pf = f.sub(lx, ly, yaw)
    pf.box("piano_riser", "darkmetal", 0.0, 0.0, -2.0, 12.0, 420.0, 360.0)
    pf.box("piano_riser_top", "piano_black", 0.0, 0.0, 12.0, 15.0, 412.0, 352.0)
    H = 15.0  # heights below are relative to the riser top
    pf.box("piano_body", "piano_black", -20.0, 0.0, H + 47.0, H + 77.0, 220.0, 150.0)
    pf.ell("piano_bout", "piano_black", -120.0, 0.0, H + 62.0, 60.0, 75.0, 15.0)
    # raised lid: a thin slab tilted open over the body, held by a prop stick
    pf.box("piano_lid", "piano_black", -30.0, 0.0, H + 105.0, H + 110.0, 230.0, 150.0, pitch=24.0)
    pf.rod("piano_stick", "brass", (-60.0, 40.0, H + 67.0), (-60.0, 40.0, H + 113.0), 3.2)
    pf.box("piano_keys", "keys_white", 105.0, 0.0, H + 47.0, H + 53.0, 30.0, 120.0)
    for i in range(8):
        pf.box("piano_key_b", "piano_black", 112.0, -52.0 + i * 15.0, H + 53.0, H + 57.0, 14.0, 6.0)
    for sx, sy in ((-90.0, -60.0), (-90.0, 60.0), (80.0, 0.0)):
        pf.cyl("piano_leg", "piano_black", sx, sy, H, H + 47.0, 4.5)
        pf.cyl("piano_cup", "brass", sx, sy, H - 3.0, H + 1.0, 7.0)
    pf.box("piano_bench", "cushion_navy", 170.0, 0.0, H + 25.0, H + 33.0, 70.0, 34.0)
    for sx in (-26.0, 26.0):
        pf.box("piano_bench_leg", "piano_black", 170.0 + sx, 0.0, H, H + 25.0, 4.0, 30.0)
    bump("grand_pianos")


def mic_stand(f, lx, ly, z0):
    """A mic stand beside the piano: weighted base, slim pole, angled boom, mic head."""
    f.cyl("mic_base", "piano_black", lx, ly, z0 - 2.0, z0 + 4.0, 20.0)
    f.cyl("mic_pole", "steel", lx, ly, z0 + 4.0, z0 + 150.0, 1.8)
    f.rod("mic_boom", "steel", (lx, ly, z0 + 115.0),
          (rel(lx, ly, 35.0, 29.0, 0.0)[0], rel(lx, ly, 35.0, 29.0, 0.0)[1], z0 + 185.0), 3.0)
    bx, by = rel(lx, ly, 35.0, 29.0, 0.0)
    f.ell("mic_head", "piano_black", bx, by, z0 + 190.0, 5.0, 5.0, 8.0)
    f.cyl("mic_band", "brass", bx, by, z0 + 182.0, z0 + 188.0, 5.5)
    bump("mic_stands")


def pendant(f, lx, ly):
    """A brass pendant hanging from the roof-edge underside (z 394) over a table."""
    f.cyl("pend_cord", "wire_black", lx, ly, 322.0, HALL_H - 26.0, 1.2)
    f.cyl("pend_shade", "brass", lx, ly, 294.0, 322.0, 23.0)
    f.ell("pend_bulb", "bulb_warm", lx, ly, 290.0, 4.5, 4.5, 6.5)


def planter_round(f, lx, ly, z0=0.0):
    """A round stone planter with soil, a clipped shrub and a few flowers."""
    g = f.sub(lx, ly, 0.0, z0)
    g.cyl("pl_plinth", "planter_stone", 0.0, 0.0, -2.0, 8.0, 46.0)
    g.cyl("pl_body", "planter_stone", 0.0, 0.0, 8.0, 60.0, 40.0)
    g.cyl("pl_lip", "planter_stone", 0.0, 0.0, 60.0, 68.0, 44.0)
    g.cyl("pl_soil", "soil_dark", 0.0, 0.0, 68.0, 70.0, 36.0)
    g.ell("pl_shrub", "leaf", 0.0, 0.0, 98.0, 36.0, 36.0, 30.0)
    for k in range(5):
        x, y = rel(0.0, 0.0, k * 72.0, 28.0, 0.0)
        g.ell("pl_flower", "flower_white" if k % 2 else "flower_gold", x, y, 74.0, 7.0, 7.0, 5.0)
    bump("planters")


def planter_long(f, lx, ly, length):
    """A low stone planter with soil, coping and three clipped shrubs; length runs along ly."""
    hw = length / 2.0
    f.box("planter_wall", "planter_stone", lx - 18.0, ly, 0.0, 52.0, 4.0, length)
    f.box("planter_wall", "planter_stone", lx + 18.0, ly, 0.0, 52.0, 4.0, length)
    f.box("planter_wall", "planter_stone", lx, ly - hw + 2.0, 0.0, 52.0, 40.0, 4.0)
    f.box("planter_wall", "planter_stone", lx, ly + hw - 2.0, 0.0, 52.0, 40.0, 4.0)
    f.slab("planter_soil", "soil_dark", lx - 16.0, lx + 16.0, ly - hw + 4.0, ly + hw - 4.0, 40.0, 46.0)
    f.box("planter_coping", "pad_stone", lx - 18.0, ly, 52.0, 56.0, 7.0, length + 4.0)
    f.box("planter_coping", "pad_stone", lx + 18.0, ly, 52.0, 56.0, 7.0, length + 4.0)
    for i, dy in enumerate((-hw / 3.0, 0.0, hw / 3.0)):
        f.ell("leaf_shrub", "leaf", lx, ly + dy, 70.0, 21.0, 21.0, 25.0, yaw=(i * 120.0) % 360.0)
    bump("planters")


def bollard(f, lx, ly, z0=0.0):
    """A slim path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "fascia_black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "fascia_black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "fascia_black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollards")


def host_stand(f, lx, ly, yaw=0.0):
    """A small host stand by the terrace door: a lectern and a lamp."""
    hf = f.sub(lx, ly, yaw)
    hf.box("host_body", "fascia_black", 0.0, 0.0, -2.0, 112.0, 60.0, 50.0)
    hf.box("host_top", "marble_white", 0.0, 0.0, 112.0, 117.0, 66.0, 56.0)
    hf.cyl("host_lamp", "brass", 0.0, 0.0, 117.0, 150.0, 1.8)
    hf.ell("host_glow", "bulb_warm", 0.0, 0.0, 153.0, 4.0, 4.0, 5.0)
    bump("host_stands")


# ------------------------------------------------------------------ the lounge
def build_hall_shell(f, name):
    """Glass walls, west wall, roof and name bands. Hall lx -950..550, ly -1200..1200."""
    # interior pale floor and teal rug (furniture legs stand from z 0 through them)
    f.slab("hall_floor", "floor_pale", -940.0, 540.0, -1190.0, 1190.0, -2.0, 3.0)
    f.slab("rug", "rug_teal", -720.0, 360.0, -920.0, 920.0, 3.0, 4.5)
    # corner posts, sills and headers
    for cx_ in (-950.0, 550.0):
        for cy_ in (-1200.0, 1200.0):
            f.box("hall_post", "darkmetal", cx_, cy_, 6.0, HALL_H - 26.0, 12.0, 12.0)
    for (lx, ly, sx, sy) in ((550.0, 0.0, 10.0, 2400.0), (-950.0, 0.0, 10.0, 2400.0),
                             (-200.0, 1200.0, 1500.0, 10.0), (-200.0, -1200.0, 1500.0, 10.0)):
        f.box("hall_sill", "fascia_black", lx, ly, 6.0, GLASS_BOT, sx, sy)
        f.box("hall_header", "fascia_black", lx, ly, GLASS_TOP, HALL_H - 26.0, sx, sy)
    # east glass in two runs, door gap ly -95..95
    for (ly0, ly1) in ((-1200.0, -95.0), (95.0, 1200.0)):
        f.box("hall_glass_e", "glass", 550.0, (ly0 + ly1) / 2.0, GLASS_BOT, GLASS_TOP, 3.0, ly1 - ly0)
    # north and south glass, full width
    for sgn in (-1.0, 1.0):
        f.box("hall_glass_side", "glass", -200.0, sgn * 1200.0, GLASS_BOT, GLASS_TOP, 1500.0, 3.0)
    # mullions: east face skipping the door gap, side faces every ~215
    ly = -1200.0 + 110.0
    while ly < 1200.0 - 40.0:
        if not (-140.0 < ly < 140.0):
            f.box("hall_mull_e", "fascia_black", 550.0, ly, GLASS_BOT, GLASS_TOP, 9.0, 8.0)
        ly += 230.0
    lx = -950.0 + 115.0
    while lx < 550.0 - 40.0:
        for sgn in (-1.0, 1.0):
            f.box("hall_mull_side", "fascia_black", lx, sgn * 1200.0, GLASS_BOT, GLASS_TOP, 8.0, 9.0)
        lx += 215.0
    # central double doors to the terrace: glass leaves, brass frame and pulls
    for s in (-1.0, 1.0):
        f.box("hall_door", "glass", 550.0, s * 47.5, 6.0, 300.0, 3.0, 85.0)
        f.box("hall_pull", "brass", 558.0, s * 14.0, 120.0, 220.0, 4.0, 4.0)
    f.box("hall_door_frame", "brass", 550.0, 0.0, 6.0, 306.0, 8.0, 8.0)
    f.box("hall_door_head", "brass", 550.0, 0.0, 300.0, 308.0, 8.0, 190.0)
    # cream west wall with a brass cap and three tall window slits on its west face
    f.box("hall_west", "cream_wall", -950.0, 0.0, 6.0, HALL_H - 26.0, 50.0, 2400.0)
    f.box("hall_west_cap", "brass", -950.0, 0.0, HALL_H - 40.0, HALL_H - 26.0, 56.0, 2404.0)
    f.box("hall_west_base", "dark_roof", -950.0, 0.0, 6.0, 30.0, 56.0, 2404.0)
    for wy in (-700.0, 0.0, 700.0):
        f.box("west_window", "glass", -977.0, wy, 80.0, 320.0, 3.0, 180.0)
        f.box("west_window_sill", "darkmetal", -977.0, wy, 72.0, 80.0, 7.0, 196.0)
    # roof slab with black fascia band, plant, vent and two skylights
    f.slab("roof", "dark_roof", -1010.0, 610.0, -1260.0, 1260.0, HALL_H, HALL_H + 28.0)
    for (lx, ly, sx, sy) in ((605.0, 0.0, 10.0, 2520.0), (-1005.0, 0.0, 10.0, 2520.0),
                             (-200.0, 1255.0, 1620.0, 10.0), (-200.0, -1255.0, 1620.0, 10.0)):
        f.box("roof_fascia", "fascia_black", lx, ly, HALL_H - 26.0, HALL_H, sx, sy)
    f.box("roof_plant", "darkmetal", -650.0, 850.0, HALL_H + 28.0, HALL_H + 96.0, 300.0, 240.0)
    f.box("roof_plant_lid", "steel", -650.0, 850.0, HALL_H + 96.0, HALL_H + 102.0, 316.0, 256.0)
    f.cyl("roof_vent", "steel", -780.0, -950.0, HALL_H + 28.0, HALL_H + 88.0, 26.0)
    f.cyl("roof_vent_cap", "darkmetal", -780.0, -950.0, HALL_H + 88.0, HALL_H + 96.0, 34.0)
    for (sx_, sy_) in ((-150.0, -550.0), (250.0, 550.0)):
        f.box("skylight", "glass", sx_, sy_, HALL_H + 28.0, HALL_H + 40.0, 200.0, 260.0)
        f.box("skylight_rim", "darkmetal", sx_, sy_ - 134.0, HALL_H + 40.0, HALL_H + 44.0, 212.0, 8.0)
        f.box("skylight_rim", "darkmetal", sx_, sy_ + 134.0, HALL_H + 40.0, HALL_H + 44.0, 212.0, 8.0)
        f.box("skylight_rim", "darkmetal", sx_ - 104.0, sy_, HALL_H + 40.0, HALL_H + 44.0, 8.0, 260.0)
        f.box("skylight_rim", "darkmetal", sx_ + 104.0, sy_, HALL_H + 40.0, HALL_H + 44.0, 8.0, 260.0)
    # lit name bands: east fascia faces the water/promenade, west panel faces the land
    f.box("sign_led_e", "led_warm", 611.0, 0.0, HALL_H - 22.0, HALL_H - 19.0, 2.0, 2100.0)
    f.text("sign_east", name, 620.0, 0.0, HALL_H - 13.0, 40.0, WARM_TEXT, yaw=0.0)
    f.box("sign_panel_w", "fascia_black", -1012.0, 0.0, HALL_H - 68.0, HALL_H - 6.0, 4.0, 1900.0)
    f.text("sign_west", name, -1020.0, 0.0, HALL_H - 37.0, 36.0, WARM_TEXT, yaw=180.0)
    f.box("sign_led_w", "led_warm", -1015.0, 0.0, HALL_H - 64.0, HALL_H - 61.0, 2.0, 1800.0)
    bump("glass_halls")


def build_interior(f, rng):
    """The piano, low sofas, tables, credenza and pendants inside the glass hall."""
    # grand piano west-centre, angled a little, bench toward the east glass
    grand_piano(f, -280.0, 0.0, yaw=12.0)
    mic_stand(f, -30.0, 330.0, 3.0)
    # two low sofas east of the piano facing west (toward the keys), coffee tables between
    sofa_low(f, 260.0, -620.0, 180.0, length=280.0, cushion="cushion_cream", pillow="cushion_teal")
    sofa_low(f, 260.0, 620.0, 180.0, length=280.0, cushion="cushion_sage", pillow="pillow_plum")
    coffee_table(f, 110.0, -620.0)
    coffee_table(f, 110.0, 620.0)
    # armchairs against the west corners facing east over the piano to the water
    armchair(f, -660.0, -780.0, 0.0, cushion="cushion_navy", pillow="cushion_teal")
    armchair(f, -660.0, 780.0, 0.0, cushion="cushion_teal", pillow="cushion_cream")
    # side tables with lanterns at the sofa ends
    for sy in (-880.0, 880.0):
        top_z = side_table(f, 260.0, sy)
        lantern(f, 260.0, sy, top_z - f.oz + 53.0)
    # drinks credenza against the west wall, behind the piano
    f.box("credenza", "granite_dark", -880.0, 0.0, 3.0, 80.0, 44.0, 560.0)
    f.box("credenza_top", "marble_white", -880.0, 0.0, 80.0, 84.0, 52.0, 572.0)
    for i in range(7):
        by = -220.0 + i * 74.0
        mk = "bottle_green" if i % 2 else "bottle_teal"
        f.cyl("credenza_bottle", mk, -888.0, by, 84.0, 104.0 + (i % 3) * 4.0, 5.0)
    for gy in (-150.0, -40.0, 90.0, 190.0):
        f.cyl("credenza_glass", "glass", -872.0, gy, 84.0, 96.0, 4.2)
    # round planters in the east corners, pendants over the coffee tables
    planter_round(f, 400.0, -1010.0)
    planter_round(f, 400.0, 1010.0)
    pendant(f, 110.0, -620.0)
    pendant(f, 110.0, 620.0)
    pendant(f, -280.0, 0.0)
    bump("lounge_interiors")


def build_terrace(f, rng):
    """The east water-view terrace: stone inlay, bay-facing chairs, planters, glass rail,
    festoon posts and strands, bollards and a host stand by the door."""
    f.slab("terrace", "terrace_stone", 560.0, 1140.0, -1400.0, 1400.0, 0.0, 4.0)
    f.box("door_plate", "steel", 575.0, 0.0, 4.0, 7.0, 40.0, 200.0)
    # two armchairs facing the bay (east), a side table and lantern between their pairs
    armchair(f, 880.0, -520.0, 0.0, cushion="cushion_cream", pillow="cushion_teal")
    armchair(f, 880.0, 520.0, 0.0, cushion="cushion_teal", pillow="cushion_navy")
    for sy in (-520.0, 520.0):
        top_z = side_table(f, 880.0, sy + (190.0 if sy < 0 else -190.0))
        lantern(f, 880.0, sy + (190.0 if sy < 0 else -190.0), top_z - f.oz + 53.0)
    planter_long(f, 1050.0, -950.0, 500.0)
    planter_long(f, 1050.0, 950.0, 500.0)
    # glass rail on the east edge with a centre path gap (ly -200..200)
    for (ly0, ly1) in ((-1350.0, -200.0), (200.0, 1350.0)):
        f.box("terrace_glass", "glass", 1120.0, (ly0 + ly1) / 2.0, 18.0, 92.0, 3.0, ly1 - ly0)
        f.box("terrace_toprail", "steel", 1120.0, (ly0 + ly1) / 2.0, 92.0, 99.0, 9.0, (ly1 - ly0) + 20.0)
    py = -1350.0
    while py <= 1351.0:
        if not (-200.0 < py < 200.0):
            f.box("terrace_post", "steel", 1120.0, py, 0.0, 99.0, 6.0, 6.0)
        py += 270.0
    # festoon posts at the terrace corners and strands along the east edge and diagonals
    for (px, py) in ((1080.0, -1350.0), (1080.0, 1350.0)):
        f.cyl("fest_post", "fascia_black", px, py, 0.0, 430.0, 3.5)
        f.cyl("fest_cap", "brass", px, py, 426.0, 432.0, 5.0)
    strand(f, (1080.0, -1350.0), (1080.0, 1350.0), 430.0)
    strand(f, (600.0, -1180.0), (1080.0, -1350.0), 412.0)
    strand(f, (600.0, 1180.0), (1080.0, 1350.0), 412.0)
    # bollard lanterns down the terrace path edges and a host stand clear of the door lane
    for by in (-1000.0, -350.0, 350.0, 1000.0):
        bollard(f, 620.0, by)
    host_stand(f, 730.0, -300.0, yaw=-90.0)
    bump("terraces")


def pad(b, cx, cy, gz, foot):
    """The lounge ground: a soil plinth and a stone pad on the traced land. Returns pad top pz."""
    cxm = cx + 50.0   # site centre in lx: (SITE_LX0+SITE_LX1)/2 = 50
    sx = SITE_LX1 - SITE_LX0
    sy = 2 * SITE_LY
    b.box("pad_soil", "soil_grey", cxm, cy, (foot + gz + 6.0) / 2.0, sx, sy, gz + 6.0 - foot)
    b.box("pad_top", "pad_stone", cxm, cy, gz + 9.0, sx, sy, 6.0)
    # dark steel edge strip on the east and west pad faces
    b.box("pad_edge_e", "darkmetal", cx + SITE_LX1 - 8.0, cy, gz + 12.0, 16.0, sy, 6.0)
    b.box("pad_edge_w", "darkmetal", cx + SITE_LX0 + 8.0, cy, gz + 12.0, 16.0, sy, 6.0)
    return gz + 12.0


def try_site(b, clear, cx, cy, name, rng):
    """Try one quay site. Returns (cx, cy) if built, else None (logged)."""
    pts = [(cx - 950.0, cy - 1400.0), (cx - 950.0, cy + 1400.0),
           (cx + 1050.0, cy - 1400.0), (cx + 1050.0, cy + 1400.0),
           (cx + 50.0, cy), (cx + 1050.0, cy)]
    zs = []
    for (qx, qy) in pts:
        if RWK is not None:
            try:
                if RWK.rw_keepout(qx, qy):
                    log("skip %s at (%d,%d): inside the River Walk keep-out" % (name, cx, cy))
                    return None
            except Exception:  # noqa: BLE001
                pass
        z = clear.ground(qx, qy)
        if z is None or abs(z - WATER_Z) <= WATER_TOL:
            log("skip %s at (%d,%d): no dry land at (%d,%d)" % (name, cx, cy, qx, qy))
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log("skip %s at (%d,%d): ground spread %.0f cm over the site" % (name, cx, cy, max(zs) - min(zs)))
        return None
    gz = max(zs)
    foot = min(zs) - 150.0
    x0, x1 = cx + SITE_LX0 - 150.0, cx + SITE_LX1 + 150.0
    y0, y1 = cy - SITE_LY - 150.0, cy + SITE_LY + 150.0
    if not clear.is_clear(x0, x1, y0, y1, foot, gz + 900.0,
                          what="piano lounge %s at (%d,%d)" % (name, cx, cy)):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, foot)
        f = Frame(local, cx, cy, pz, 0.0)
        build_hall_shell(f, name)
        build_interior(f, rng)
        build_terrace(f, rng)
        # two real lights per lounge (the rest is emissive)
        hx, hy = f.w(-100.0, 0.0)
        local.light("hall_light", hx, hy, pz + 300.0, 500.0, 1200.0, (255, 205, 150))
        tx, ty = f.w(850.0, 0.0)
        local.light("terrace_light", tx, ty, pz + 310.0, 350.0, 1000.0, (255, 200, 170))
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log("piano lounge %s FAILED at (%d,%d), nothing from it kept: %s\n%s"
            % (name, cx, cy, e, traceback.format_exc()[-1200:]))
        return None
    clear.claim(x0, x1, y0, y1, foot, gz + 900.0)
    b.merge(local)
    bump("lounges")
    log("built %s at (%d,%d), pad top %.0f" % (name, cx, cy, pz))
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    build_materials()            # before anything is destroyed: a failure stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log("removed %d old %s* actors (no other actor touched)" % (len(gone), P))

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                   # (name, cx, cy)

    # candidate centres along the west quay land side, south to north; three x fallbacks.
    # cy range keeps the whole site clear of the River Walk ground to the south
    # (y below about -12400) and of bay water B to the north (y from 6500 for this x range).
    cys = [-10200.0, -7000.0, -3800.0, -600.0, 2600.0, 4600.0]
    for cx in (3600.0, 3200.0, 4000.0):
        if len(built) >= MAX_LOUNGES:
            break
        for cy in cys:
            if len(built) >= MAX_LOUNGES:
                break
            rng = random.Random(CP.seed(P + str(int(cx)) + "-" + str(int(cy))))
            name = LOUNGE_NAMES[len(built) % len(LOUNGE_NAMES)]
            at = try_site(batch, clear, cx, cy, name, rng)
            if at is not None:
                built.append((name, at[0], at[1]))

    batch.flush()
    names = ", ".join(nm + " (%d,%d)" % (x, y) for nm, x, y in built)
    log("piano lounges built: %d/%d %s" % (len(built), MAX_LOUNGES, names or "none"))
    log("placed: " + ", ".join(k + " " + str(v) for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + "; spots not clear: " + str(clear.skipped))
    if not built:
        SKIPPED.append("west quay land side (nothing fitted)")
        log("west quay: no spot had room for a piano lounge (see the skip lines above)")


def write_log():
    with open(LOG_PATH, "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-2000:]))
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
