"""par_bowling_lounges: Upscale bowling halls with lounge seating, a cocktail bar and big street windows (job 1035).

SWARM.md job row 1035, word for word:
"| 1035 | `par_bowling_lounges` | Bowling lounges: upscale bowling halls with lounge seating, a cocktail bar and big street windows | `pblx2_` | `City/Paradise/BowlingLounges` |  | open |"

What it builds (label prefix pblx2_, folder City/Paradise/BowlingLounges; engine shapes and this
job's own flat materials made in its folder at run time, plus an optional exterior palm/shrub kit
mesh when it loads, instanced one actor per part, nothing hidden, nothing removed except its own
prefix):
- Up to two street-front bowling lounges, one each in the first two ring 2 districts that fit
  (tried in order: sports, techpark, gardens, wellness, oldtown, hillside). Each hall sits along
  the south street edge of an outskirts_plan block (6 candidates per block: 3 across the block by
  south-edge and centre rows, every candidate inside the block with a 500 cm keep), facade facing
  south onto the cross street, with a forecourt between the facade and the street line.
- Each lounge: a stone-and-charcoal pad with a kerb ring; a glass-front hall (28 m wide along the
  street, 34 m deep) whose whole south wall is big street windows between stone piers, with glass
  entry doors, a canopy, a lit name band and a blade sign; six lanes running back from the windows
  (approach, pale lanes with gutters, arrows and dots, ten-pin triangles, masking units with glow
  strips, hooded ball returns, scoring consoles); velvet lounge sofas, armchairs and coffee tables
  in the window strip; a cocktail bar along the west wall (marble counter, brass foot rail, lit
  back-bar with glass shelves, bottles and a mirror, stools, pendants); a games corner (pool
  table, two arcade cabinets, a dartboard); a ball rack; a forecourt with dining sets, planters,
  bollards, a bike rack and a lit pylon sign; and a back patio with a fire pit, lounge sets under
  festoon lights and palm planters. Warm shadowless lights, invented names, no people, no brands.

Siting is found at run time and never guessed: every candidate is checked with
city_clear.Clearance (flat traced land over a 9-point sample, never water, clear of the River Walk
keep-out and of every earlier job's pieces) before anything is queued for it, and the box is
claimed afterwards. A candidate or district that does not fit is skipped and logged.

Rules this script keeps (RULES.md + swarm task): additions only; it destroys only pblx2_ actors at
the start of a run; it spawns only pblx2_ actors; new materials go only in
/Game/City/Paradise/BowlingLounges; no file deletes, no saves, no shell calls. Kept out of the
tower and office folders. Safe to re-run.

Run in the live editor (PC session only):
    py "Scripts/par_bowling_lounges.py"
Log: par_bowling_lounges.txt next to this script. Model: Muse Ember 1.1 (Meta free model).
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

P = "pblx2_"
FOLDER = "City/Paradise/BowlingLounges"
GAME = "/Game/City/Paradise/BowlingLounges"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"
PALM_PATH = "/Game/Exterior/Props/SM_ext_palm"
TEXT_CANDIDATES = ("/Game/City/Storefronts/M_SF_TextNeon", "/Game/City/Storefronts/M_SF_Text")

# Own materials: (asset name, rgb, roughness, metallic, emissive multiplier or 0).
MAT_SPECS = {
    "grass": ("M_Pblx2_Grass", (0.15, 0.29, 0.11), 0.95, 0.0, 0.0),
    "soil": ("M_Pblx2_Soil", (0.045, 0.042, 0.038), 0.95, 0.0, 0.0),
    "pave": ("M_Pblx2_Pave", (0.60, 0.58, 0.55), 0.80, 0.0, 0.0),
    "pave_inlay": ("M_Pblx2_PaveInlay", (0.28, 0.28, 0.30), 0.75, 0.0, 0.0),
    "stone": ("M_Pblx2_Stone", (0.70, 0.68, 0.64), 0.55, 0.0, 0.0),
    "stone_dark": ("M_Pblx2_StoneDark", (0.17, 0.17, 0.19), 0.60, 0.0, 0.0),
    "charcoal": ("M_Pblx2_Charcoal", (0.065, 0.065, 0.085), 0.50, 0.20, 0.0),
    "concrete": ("M_Pblx2_Concrete", (0.53, 0.53, 0.52), 0.70, 0.0, 0.0),
    "marble": ("M_Pblx2_Marble", (0.87, 0.86, 0.83), 0.25, 0.0, 0.0),
    "brass": ("M_Pblx2_Brass", (0.72, 0.52, 0.21), 0.32, 1.0, 0.0),
    "steel": ("M_Pblx2_Steel", (0.57, 0.58, 0.61), 0.30, 1.0, 0.0),
    "black_metal": ("M_Pblx2_BlackMetal", (0.030, 0.030, 0.035), 0.45, 0.80, 0.0),
    "lane_pale": ("M_Pblx2_LanePale", (0.80, 0.75, 0.62), 0.35, 0.0, 0.0),
    "pin_white": ("M_Pblx2_PinWhite", (0.92, 0.91, 0.88), 0.30, 0.0, 0.0),
    "pin_red": ("M_Pblx2_PinRed", (0.62, 0.08, 0.08), 0.40, 0.0, 0.0),
    "velvet_navy": ("M_Pblx2_VelvetNavy", (0.050, 0.080, 0.220), 0.95, 0.0, 0.0),
    "velvet_plum": ("M_Pblx2_VelvetPlum", (0.280, 0.060, 0.160), 0.95, 0.0, 0.0),
    "fabric_cream": ("M_Pblx2_FabricCream", (0.84, 0.79, 0.69), 0.90, 0.0, 0.0),
    "fabric_teal": ("M_Pblx2_FabricTeal", (0.075, 0.320, 0.320), 0.90, 0.0, 0.0),
    "felt_teal": ("M_Pblx2_FeltTeal", (0.040, 0.300, 0.280), 0.95, 0.0, 0.0),
    "ball_a": ("M_Pblx2_BallBlue", (0.050, 0.100, 0.450), 0.12, 0.0, 0.0),
    "ball_b": ("M_Pblx2_BallRed", (0.480, 0.050, 0.070), 0.12, 0.0, 0.0),
    "ball_c": ("M_Pblx2_BallTeal", (0.030, 0.340, 0.360), 0.12, 0.0, 0.0),
    "ball_d": ("M_Pblx2_BallPlum", (0.300, 0.070, 0.280), 0.12, 0.0, 0.0),
    "mirror": ("M_Pblx2_Mirror", (0.72, 0.78, 0.80), 0.06, 1.0, 0.0),
    "planter": ("M_Pblx2_PlanterStone", (0.48, 0.47, 0.45), 0.70, 0.0, 0.0),
    "leaf": ("M_Pblx2_Leaf", (0.095, 0.275, 0.095), 0.90, 0.0, 0.0),
    "leaf_dark": ("M_Pblx2_LeafDark", (0.055, 0.195, 0.075), 0.90, 0.0, 0.0),
    "trunk": ("M_Pblx2_Trunk", (0.160, 0.130, 0.100), 0.90, 0.0, 0.0),
    "art_a": ("M_Pblx2_ArtA", (0.120, 0.220, 0.380), 0.60, 0.0, 0.0),
    "art_b": ("M_Pblx2_ArtB", (0.360, 0.140, 0.300), 0.60, 0.0, 0.0),
    "bottle_green": ("M_Pblx2_BottleGreen", (0.050, 0.200, 0.080), 0.15, 0.0, 0.35),
    "bottle_amber": ("M_Pblx2_BottleAmber", (0.420, 0.210, 0.040), 0.15, 0.0, 0.35),
    "bottle_clear": ("M_Pblx2_BottleClear", (0.550, 0.580, 0.580), 0.10, 0.0, 0.25),
    "glow_warm": ("M_Pblx2_GlowWarm", (1.00, 0.62, 0.30), 0.40, 0.0, 3.0),
    "glow_white": ("M_Pblx2_GlowWhite", (1.00, 0.95, 0.88), 0.40, 0.0, 2.4),
    "bulb_warm": ("M_Pblx2_BulbWarm", (1.00, 0.74, 0.44), 0.40, 0.0, 2.2),
    "neon_amber": ("M_Pblx2_NeonAmber", (1.00, 0.55, 0.15), 0.40, 0.0, 3.4),
    "screen_cyan": ("M_Pblx2_ScreenCyan", (0.100, 0.700, 0.800), 0.30, 0.0, 1.8),
}

CLUB_NAMES = ["THE GILDED SPARE", "VELVET ALLEY", "LANTERN LANES", "MIDNIGHT STRIKE", "THE AMBER PIN"]
DISTRICT_ORDER = ["sports", "techpark", "gardens", "wellness", "oldtown", "hillside"]
SITE_W, SITE_D = 4600.0, 6200.0
FLAT_TOL = 250.0
WATER_TOL = 5.0
MAX_LOUNGES = 2
MAX_LIGHTS = 16

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0, "ism": 0}
M = {}
PALM_INFO = [None]
TEXT_MAT = [None]
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def _mat_asset(name):
    path = f"{GAME}/{name}"
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    return m


def _const3(m, rgb, y=0):
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, y)
    e.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    return e


def _const(m, value, y=150):
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, y)
    e.set_editor_property("r", float(value))
    return e


def make_mat(name, rgb, rough=0.6, metal=0.0, emit=0.0):
    m = _mat_asset(name)
    mel.connect_material_property(_const3(m, rgb, 0), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough, 150), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal, 250), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(_const3(m, (rgb[0] * emit, rgb[1] * emit, rgb[2] * emit), 350),
                                      "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def make_glass(name, rgb, lo=0.08, hi=0.55):
    """Two-sided translucent glass, Fresnel-weighted opacity (the house recipe)."""
    m = _mat_asset(name)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    for prop, val in (("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                      ("screen_space_reflections", False), ("allow_front_layer_translucency", False)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {name}: {prop} not set ({e})")
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    a = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    a.set_editor_property("r", float(lo))
    b = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    b.set_editor_property("r", float(hi))
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    mel.connect_material_expressions(a, "", lerp, "A")
    mel.connect_material_expressions(b, "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", MP.MP_OPACITY)
    for val, prop, y in ((0.05, MP.MP_ROUGHNESS, 200), (0.0, MP.MP_METALLIC, 300), (0.9, MP.MP_SPECULAR, 100)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, y)
        k.set_editor_property("r", float(val))
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def build_materials():
    for key, (name, rgb, rough, metal, emit) in sorted(MAT_SPECS.items()):
        if key not in MATS_DEFINED:
            raise KeyError(f"material spec {key} is not registered below")
        M[key] = make_mat(name, rgb, rough, metal, emit)
    M["glass"] = make_glass("M_Pblx2_Glass", (0.55, 0.70, 0.72))
    log(f"materials: {len(M)} made in {GAME} (own folder only, none shared edited)")


MATS_DEFINED = set(MAT_SPECS) | {"glass"}


def load_optional():
    for path in TEXT_CANDIDATES:
        if eal.does_asset_exist(path):
            TEXT_MAT[0] = unreal.load_asset(path)
            if TEXT_MAT[0] is not None:
                break
    if TEXT_MAT[0] is None:
        log("  note: no text material found; signs use the default text material")
    if eal.does_asset_exist(PALM_PATH):
        sm = unreal.load_asset(PALM_PATH)
        if sm is not None:
            try:
                bb = sm.get_bounding_box()
                PALM_INFO[0] = {"path": PALM_PATH,
                                "size": (bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z),
                                "centre": ((bb.max.x + bb.min.x) / 2.0, (bb.max.y + bb.min.y) / 2.0,
                                           (bb.max.z + bb.min.z) / 2.0)}
                log("palm kit mesh loaded (optional)")
            except Exception as e:  # noqa: BLE001
                log(f"  note: palm bounds unread ({e}); engine-shape planting instead")
    else:
        log("  note: palm kit mesh absent; engine-shape planting instead")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mats, transforms, shadow=True):
    """One actor carrying every instance of one mesh. Label first, so a failure below still
    leaves a pblx2_ actor the next run cleans up."""
    sm = mesh if not isinstance(mesh, str) else unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)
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
    for i, mat in enumerate(mats):
        if mat is not None:
            try:
                comp.set_material(i, mat)
            except Exception as e:  # noqa: BLE001
                log(f"  note: {label}: material slot {i} not set ({e})")
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    try:
        comp_mats = comp.get_materials()
    except Exception:  # noqa: BLE001
        comp_mats = []
    for _m in comp_mats:
        if _m is not None:
            try:
                base = _m.get_base_material() if hasattr(_m, "get_base_material") else None
            except Exception:  # noqa: BLE001
                base = None
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glass_", "glow_", "bulb_", "neon_", "screen_", "wire_", "bottle_", "mirror_")


class Batch:
    """Queues instances by (part label, mesh, material key, shadow); flush makes one ISM actor
    per queue. A lounge builds into its own Batch, merged only when the whole lounge succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t, shadow):
        if mk is not None and mk not in MATS_DEFINED:
            raise KeyError(f"material key {mk!r} is not defined")
        self.q.setdefault((label, mesh, mk, shadow), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0),
                  shadow and not label.startswith(NO_SHADOW))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None, shadow=True):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0),
                  shadow and not label.startswith(NO_SHADOW))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0),
                  shadow and not label.startswith(NO_SHADOW))

    def cone(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, shadow=True):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, 0.0, 0.0, sx / 100.0, sy / 100.0, sz / 100.0),
                  shadow and not label.startswith(NO_SHADOW))

    def mesh(self, label, mk, path, x, y, z, yaw, sx, sy, sz):
        self._put(label, path, mk, xform(x, y, z, yaw, 0.0, 0.0, sx, sy, sz), True)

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
        for (label, mesh, mk, shadow), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][1])):
            tag = f"{SEQ['ism']:03d}"
            SEQ["ism"] += 1
            mats = [M[mk]] if mk else []
            ism_actor(f"{label}_{mesh.rsplit('/', 1)[-1]}_{tag}", mesh, mats, ts, shadow)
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
    if TEXT_MAT[0] is not None:
        try:
            c.set_editor_property("text_material", TEXT_MAT[0])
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
            log(f"  light cap reached ({MAX_LIGHTS}): the rest is emissive only")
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
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 heights above the
    frame unless *c (a centre height)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll, shadow)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll, shadow)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None, shadow=True):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry, shadow)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll, shadow=shadow)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, shadow)

    def cone(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, shadow)

    def kit(self, label, info, lx, ly, z0, height, yaw=0.0):
        """A kit mesh (info from load_optional) scaled to height cm, its bounds-bottom on z0
        and its bounds centre on lx, ly. Returns False when there is no kit mesh."""
        if info is None or info["size"][2] < 1.0:
            return False
        s = height / info["size"][2]
        x, y = self.world(lx, ly)
        cx, cy = info["centre"][0] * s, info["centre"][1] * s
        ox, oy = rel(0.0, 0.0, self.yaw + yaw, cx, cy)
        zz = self.oz + z0 - (info["centre"][2] - info["size"][2] / 2.0) * s
        self.b.mesh(label, None, info["path"], x - ox, y - oy, zz, self.yaw + yaw, s, s, s)
        return True

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)
# ------------------------------------------------------------------ small parts
def shrub_ball(f, lx, ly, z0, r=34.0):
    """A clipped shrub from three leaf ellipsoids on the soil."""
    f.ell("shrub_a", "leaf", lx, ly, z0 + r * 0.75, r, r, r * 0.72)
    f.ell("shrub_b", "leaf_dark", lx - r * 0.55, ly + r * 0.3, z0 + r * 0.55, r * 0.72, r * 0.72, r * 0.55)
    f.ell("shrub_c", "leaf_dark", lx + r * 0.5, ly - r * 0.35, z0 + r * 0.5, r * 0.65, r * 0.65, r * 0.5)


def planter(f, lx, ly, z0, palm_h=None, size=130.0):
    """A stone planter box (soil proud of the top face it butts) with a palm when the kit
    loaded and palm_h is given, else a shrub ball."""
    f.box("pl_box", "planter", lx, ly, z0, z0 + 48.0, size, size)
    f.box("pl_rim", "stone_dark", lx, ly, z0 + 46.0, z0 + 52.0, size + 10.0, size + 10.0)
    f.box("pl_soil", "soil", lx, ly, z0 + 50.0, z0 + 54.0, size - 22.0, size - 22.0)
    if palm_h and f.kit("pl_palm", PALM_INFO[0], lx, ly, z0 + 52.0, palm_h, yaw=25.0):
        pass
    else:
        shrub_ball(f, lx, ly, z0 + 52.0, size * 0.30)
    bump("planters")


def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black_metal", lx, ly, z0, z0 + 4.0, 18.0, 18.0)
    f.cyl("boll_pole", "black_metal", lx, ly, z0 + 2.0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 60.0, z0 + 67.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 66.5, z0 + 83.0, 5.0)
    f.cyl("boll_cap", "black_metal", lx, ly, z0 + 82.5, z0 + 89.0, 7.0)
    bump("bollards")


def bike_rack(f, lx, ly, z0):
    """A bike rack: a rail, three hoops (two posts and a rolled top) on it."""
    f.box("rack_rail", "steel", lx, ly, z0, z0 + 4.0, 280.0, 10.0)
    for i in (-1, 0, 1):
        x = lx + i * 90.0
        for sy in (-30.0, 30.0):
            f.cyl("rack_post", "steel", x, ly + sy, z0 + 2.0, z0 + 80.0, 2.5)
        f.rod("rack_top", "steel", x, ly, 80.0, 60.0, 2.5, roll=90.0)
    bump("bike racks")


def heater(f, lx, ly, z0):
    """A patio heater: weighted base, steel pole, lit mushroom head and brass cap."""
    f.cyl("heat_base", "black_metal", lx, ly, z0, z0 + 8.0, 26.0)
    f.cyl("heat_pole", "steel", lx, ly, z0 + 6.0, z0 + 210.0, 2.6)
    f.cyl("heat_head", "black_metal", lx, ly, z0 + 196.0, z0 + 214.0, 18.0)
    f.ell("heat_glow", "bulb_warm", lx, ly, z0 + 195.0, 13.0, 13.0, 4.0)
    f.cyl("heat_cap", "brass", lx, ly, z0 + 213.0, z0 + 220.0, 20.0)
    bump("heaters")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=60.0, step=260.0):
    """A sagging wire with warm bulbs between two world points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "black_metal", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.2, 1.2, math.degrees(math.atan2(dy, dx)),
              math.degrees(math.atan2(dz, hl)))
    for p in pts[1:-1]:
        b.cyl("fest_socket", "black_metal", p[0], p[1], p[2] - 2.0, p[2] + 4.0, 1.6)
        b.ell("fest_bulb", "bulb_warm", p[0], p[1], p[2] - 6.0, 3.2, 3.2, 4.2)
    bump("festoon spans")


def sofa(f, lx, ly, z0, yaw, fabric="velvet_navy"):
    """A 210 cm lounge sofa from turned parts (body, cream cushions, arms, pillows, legs),
    facing local +lx of its sub-frame. No people."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", fabric, 0.0, 0.0, 20.0, 44.0, 88.0, 210.0)
    for k in range(3):
        yy = (k - 1) * 66.0
        sf.box("sofa_seat", "fabric_cream", 8.0, yy, 44.0, 58.0, 72.0, 60.0)
        sf.box("sofa_backcush", "fabric_cream", -28.0, yy, 56.0, 96.0, 22.0, 60.0)
    sf.box("sofa_back", fabric, -40.0, 0.0, 44.0, 104.0, 16.0, 210.0)
    for sy in (-97.0, 97.0):
        sf.box("sofa_arm", fabric, 0.0, sy, 44.0, 74.0, 88.0, 16.0)
    sf.ell("sofa_pillow", "velvet_plum", -16.0, -62.0, 66.0, 16.0, 24.0, 11.0)
    sf.ell("sofa_pillow", "fabric_teal", -16.0, 62.0, 66.0, 16.0, 24.0, 11.0)
    for sx in (-34.0, 34.0):
        for sy in (-92.0, 92.0):
            sf.cyl("sofa_leg", "black_metal", sx, sy, 0.0, 22.0, 3.0)
    bump("sofas")


def armchair(f, lx, ly, z0, yaw, fabric="velvet_plum"):
    """A 104 cm lounge armchair facing local +lx of its sub-frame."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("arm_base", fabric, 0.0, 0.0, 20.0, 44.0, 88.0, 104.0)
    sf.box("arm_seat", "fabric_cream", 8.0, 0.0, 44.0, 58.0, 72.0, 80.0)
    sf.box("arm_backcush", "fabric_cream", -28.0, 0.0, 56.0, 96.0, 22.0, 80.0)
    sf.box("arm_back", fabric, -40.0, 0.0, 44.0, 104.0, 16.0, 104.0)
    for sy in (-44.0, 44.0):
        sf.box("arm_arm", fabric, 0.0, sy, 44.0, 74.0, 88.0, 16.0)
    sf.ell("arm_pillow", "velvet_navy", -16.0, 0.0, 64.0, 15.0, 22.0, 10.0)
    for sx in (-34.0, 34.0):
        for sy in (-40.0, 40.0):
            sf.cyl("arm_leg", "black_metal", sx, sy, 0.0, 22.0, 3.0)
    bump("armchairs")


def coffee_table(f, lx, ly, z0, yaw=0.0):
    """A low marble coffee table with a candle and a glass on top."""
    tf = f.sub(lx, ly, yaw, z0)
    tf.box("cof_top", "marble", 0.0, 0.0, 42.0, 48.0, 60.0, 120.0)
    tf.box("cof_shelf", "black_metal", 0.0, 0.0, 10.0, 14.0, 50.0, 104.0)
    for sx in (-22.0, 22.0):
        for sy in (-50.0, 50.0):
            tf.cyl("cof_leg", "black_metal", sx, sy, 0.0, 44.0, 2.6)
    tf.cyl("cof_dish", "brass", 0.0, -18.0, 48.0, 51.0, 7.0)
    tf.cyl("cof_candle", "bulb_warm", 0.0, -18.0, 51.0, 60.0, 3.0)
    tf.cyl("cof_glass", "glass", -6.0, 24.0, 48.0, 58.0, 3.4)
    bump("coffee tables")


def side_table(f, lx, ly, z0):
    """A small round lane-side table with a candle and a glass."""
    f.cyl("side_top", "marble", lx, ly, z0 + 56.0, z0 + 62.0, 30.0)
    f.cyl("side_pole", "black_metal", lx, ly, z0 + 4.0, z0 + 58.0, 3.0)
    f.cyl("side_foot", "black_metal", lx, ly, z0, z0 + 5.0, 20.0)
    f.cyl("side_dish", "brass", lx + 8.0, ly - 6.0, z0 + 62.0, z0 + 65.0, 6.0)
    f.cyl("side_candle", "bulb_warm", lx + 8.0, ly - 6.0, z0 + 65.0, z0 + 73.0, 2.6)
    f.cyl("side_glass", "glass", lx - 10.0, ly + 10.0, z0 + 62.0, z0 + 71.0, 3.2)
    bump("side tables")


def chair(f, lx, ly, z0, yaw):
    """A bistro chair facing local +lx of its sub-frame."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("chair_seat", "fabric_teal", 0.0, 0.0, 44.0, 50.0, 46.0, 46.0)
    cf.box("chair_back", "black_metal", -21.0, 0.0, 50.0, 92.0, 5.0, 44.0)
    cf.box("chair_backpad", "fabric_teal", -18.0, 0.0, 62.0, 88.0, 3.0, 38.0)
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            cf.cyl("chair_leg", "black_metal", sx, sy, 0.0, 46.0, 2.2)
    bump("chairs")


def dining_set(f, lx, ly, z0, umbrella=None):
    """A round marble dining table with three chairs round it and an optional cone umbrella."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.cyl("dine_top", "marble", 0.0, 0.0, 70.0, 76.0, 58.0)
    tf.cyl("dine_pole", "black_metal", 0.0, 0.0, 4.0, 72.0, 4.0)
    tf.cyl("dine_foot", "black_metal", 0.0, 0.0, 0.0, 6.0, 26.0)
    for k in range(3):
        a = k * 120.0 + 18.0
        cx, cy = rel(0.0, 0.0, a, 104.0, 0.0)
        chair(tf, cx, cy, 0.0, a + 180.0)
    if umbrella:
        tf.cyl("umb_pole", "black_metal", 0.0, 0.0, 0.0, 235.0, 2.4)
        tf.cone("umb_canopy", umbrella, 0.0, 0.0, 246.0, 320.0, 320.0, 70.0)
        tf.cyl("umb_cap", "brass", 0.0, 0.0, 278.0, 288.0, 3.0)
    tf.cyl("dine_dish", "brass", 12.0, -10.0, 76.0, 79.0, 6.0)
    tf.cyl("dine_candle", "bulb_warm", 12.0, -10.0, 79.0, 87.0, 2.6)
    bump("dining sets")


def floor_lamp(f, lx, ly, z0):
    """A reading floor lamp: foot, pole, warm globe and cap."""
    f.cyl("lamp_foot", "black_metal", lx, ly, z0, z0 + 5.0, 16.0)
    f.cyl("lamp_pole", "black_metal", lx, ly, z0 + 3.0, z0 + 158.0, 2.4)
    f.ell("lamp_globe", "bulb_warm", lx, ly, z0 + 166.0, 11.0, 11.0, 13.0)
    f.cyl("lamp_cap", "brass", lx, ly, z0 + 176.0, z0 + 182.0, 5.0)
    bump("floor lamps")


def lane_pin(f, lx, ly, z0):
    """One standing pin: a turned white body with two red neck stripes, on the pin deck."""
    f.cyl("pin_foot", "pin_white", lx, ly, z0, z0 + 3.0, 6.2)
    f.cyl("pin_belly", "pin_white", lx, ly, z0 + 3.0, z0 + 10.0, 7.2)
    f.ell("pin_hip", "pin_white", lx, ly, z0 + 14.0, 7.2, 7.2, 6.0)
    f.cyl("pin_waist", "pin_white", lx, ly, z0 + 14.0, z0 + 23.0, 4.4)
    f.cyl("pin_neck", "pin_white", lx, ly, z0 + 23.0, z0 + 30.0, 4.0)
    f.ell("pin_head", "pin_white", lx, ly, z0 + 32.5, 4.6, 4.6, 4.2)
    f.cyl("pin_stripe", "pin_red", lx, ly, z0 + 24.6, z0 + 26.2, 4.15)
    f.cyl("pin_stripe2", "pin_red", lx, ly, z0 + 27.6, z0 + 28.7, 4.05)


def bowling_ball(f, lx, ly, zc, mk):
    """One glossy bowling ball with three finger holes on top."""
    f.ell("ball", mk, lx, ly, zc, 11.0, 11.0, 11.0)
    for k in range(3):
        hx, hy = rel(lx, ly, k * 120.0, 7.8, 0.0)
        f.ell("ball_hole", "black_metal", hx, hy, zc + 7.8, 1.7, 1.7, 1.4)


def pool_table(f, lx, ly, z0, yaw=0.0):
    """A billiard table: dark apron and rails, teal felt, cushions, six pockets, brass feet,
    rail sights, balls, a triangle and a wall cue rack."""
    pf = f.sub(lx, ly, yaw, z0)
    L, W = 254.0, 140.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pf.box("pool_leg", "black_metal", sx * (L / 2.0 - 24.0), sy * (W / 2.0 - 20.0), -2.0, 62.0, 14.0, 14.0)
            pf.cyl("pool_foot", "brass", sx * (L / 2.0 - 24.0), sy * (W / 2.0 - 20.0), -2.0, 2.0, 8.0)
    pf.box("pool_apron", "charcoal", 0.0, 0.0, 58.0, 72.0, L, W)
    for sy in (-1.0, 1.0):
        pf.box("pool_rail", "black_metal", 0.0, sy * (W / 2.0 - 7.0), 72.0, 84.0, L, 14.0)
    for sx in (-1.0, 1.0):
        pf.box("pool_rail", "black_metal", sx * (L / 2.0 - 7.0), 0.0, 72.0, 84.0, 14.0, W - 28.0)
    pf.box("pool_felt", "felt_teal", 0.0, 0.0, 72.0, 76.0, L - 26.0, W - 26.0)
    for sy in (-1.0, 1.0):
        pf.box("pool_cush", "fabric_teal", 0.0, sy * (W / 2.0 - 17.0), 76.0, 82.0, L - 30.0, 8.0)
    for sx in (-1.0, 1.0):
        pf.box("pool_cush", "fabric_teal", sx * (L / 2.0 - 17.0), 0.0, 76.0, 82.0, 8.0, W - 30.0)
    for sx in (-1.0, 0.0, 1.0):
        for sy in (-1.0, 1.0):
            pf.cyl("pool_pocket", "black_metal", sx * (L / 2.0 - 7.0), sy * (W / 2.0 - 7.0), 74.0, 86.0, 9.0)
    for k in range(-4, 5):
        if k == 0:
            continue
        for sy in (-1.0, 1.0):
            pf.box("pool_sight", "pin_white", k * 26.0, sy * (W / 2.0 - 3.0), 84.0, 85.2, 4.0, 4.0)
    for i in range(6):
        pf.ell("pool_ball", ("pin_white", "pin_red", "fabric_teal", "black_metal", "brass", "velvet_navy")[i],
               -40.0 + i * 18.0, 12.0 + (i % 2) * 10.0, 80.0, 4.0, 4.0, 4.0)
    pf.box("pool_rack", "black_metal", L / 2.0 + 130.0, 0.0, -2.0, 150.0, 30.0, 60.0)
    pf.cyl("pool_cue", "steel", L / 2.0 + 152.0, 12.0, 8.0, 153.0, 1.6)
    pf.cyl("pool_cue2", "steel", L / 2.0 + 152.0, -12.0, 8.0, 153.0, 1.6)
    bump("pool tables")


def arcade_cabinet(f, lx, ly, z0, yaw, marquee_mk):
    """A stand-up arcade cabinet facing local +lx: black body, glowing screen and marquee,
    control deck with stick and buttons, coin door and kick plate."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("arc_plinth", "black_metal", 0.0, 0.0, 0.0, 12.0, 80.0, 88.0)
    cf.box("arc_body", "black_metal", -2.0, 0.0, 12.0, 150.0, 76.0, 84.0)
    cf.box("arc_back", "charcoal", -40.0, 0.0, 12.0, 180.0, 4.0, 84.0)
    cf.box("arc_top", "black_metal", -2.0, 0.0, 150.0, 160.0, 80.0, 88.0)
    cf.box("arc_marquee_frame", "black_metal", 38.0, 0.0, 160.0, 196.0, 4.0, 78.0)
    cf.box("arc_marquee_lit", marquee_mk, 40.5, 0.0, 166.0, 190.0, 1.2, 68.0)
    cf.box("arc_screen_bezel", "black_metal", 37.0, 0.0, 100.0, 150.0, 2.0, 70.0)
    cf.box("arc_screen", "screen_cyan", 38.5, 0.0, 106.0, 144.0, 1.0, 58.0)
    cf.box("arc_deck", "charcoal", 50.0, 0.0, 90.0, 100.0, 28.0, 76.0)
    cf.box("arc_deck_edge", "brass", 64.0, 0.0, 90.0, 92.0, 2.0, 76.0)
    cf.cyl("arc_stick", "steel", 54.0, -18.0, 100.0, 110.0, 1.2)
    cf.ell("arc_stick_top", "pin_red", 54.0, -18.0, 112.0, 3.0, 3.0, 3.0)
    for by in (-2.0, 12.0):
        cf.cyl("arc_button", "pin_red", 54.0, by, 100.0, 103.0, 2.5)
    cf.box("arc_coin", "brass", 36.8, 0.0, 40.0, 56.0, 1.5, 14.0)
    cf.box("arc_kick", "steel", 36.5, 0.0, 12.0, 24.0, 1.0, 72.0)
    bump("arcade cabinets")


def dartboard(f, lx, ly, z0, yaw=0.0):
    """A dartboard on the wall facing local +lx: framed backboard, ringed board, red bull,
    a brass oche strip on the floor and a chalk scoreboard beside it."""
    df = f.sub(lx, ly, yaw, z0)
    df.box("dart_back", "charcoal", 0.0, 0.0, 90.0, 220.0, 4.0, 96.0)
    df.box("dart_frame", "brass", 2.5, 0.0, 92.0, 98.0, 1.5, 100.0)
    df.ell("dart_board", "black_metal", 3.5, 0.0, 162.0, 2.5, 36.0, 36.0)
    df.ell("dart_ring", "pin_white", 4.6, 0.0, 162.0, 2.9, 24.0, 24.0)
    df.ell("dart_inner", "black_metal", 5.2, 0.0, 162.0, 3.1, 14.0, 14.0)
    df.ell("dart_bull", "pin_red", 5.8, 0.0, 162.0, 3.3, 7.0, 7.0)
    df.box("dart_oche", "brass", 300.0, 0.0, 0.0, 1.6, 6.0, 120.0)
    df.box("dart_score", "charcoal", 0.0, 140.0, 120.0, 200.0, 4.0, 70.0)
    df.box("dart_score_face", "black_metal", 2.5, 140.0, 124.0, 196.0, 1.0, 62.0)
    for k in range(4):
        df.boxc("dart_score_line", "glow_white", 3.2, 140.0, 132.0 + k * 16.0, 0.6, 54.0, 1.0)
    bump("dartboards")


def fire_pit(f, lx, ly, z0):
    """A stone fire pit: ring, ash disc, glowing coals, crossed logs and flames."""
    f.cyl("fire_ring", "stone_dark", lx, ly, z0, z0 + 48.0, 78.0)
    f.cyl("fire_rim", "stone", lx, ly, z0 + 44.0, z0 + 54.0, 84.0)
    f.cyl("fire_ash", "black_metal", lx, ly, z0 + 50.0, z0 + 55.0, 58.0)
    for k in range(6):
        fx, fy = rel(lx, ly, k * 60.0, 26.0, 0.0)
        f.ell("fire_coal", "neon_amber", fx, fy, z0 + 58.0, 9.0, 9.0, 5.0)
    for a in (0.0, 60.0, 120.0):
        f.box("fire_log", "black_metal", lx, ly, z0 + 54.0, z0 + 62.0, 95.0, 9.0, yaw=a)
    for k in range(5):
        fx, fy = rel(lx, ly, k * 72.0 + 20.0, 16.0, 0.0)
        f.ell("fire_flame", "neon_amber", fx, fy, z0 + 78.0 + (k % 2) * 8.0, 5.0, 5.0, 14.0)
    bump("fire pits")
# ------------------------------------------------------------------ the hall
HALL_W, HALL_D, HALL_H = 2800.0, 3400.0, 720.0
HALL_CY = 200.0                      # hall centre ly in the site frame: front wall -1500, back 1900
FLR = 6.0
CEIL = 670.0
LANES = 6
LANE_W = 150.0
LANE_CX0 = 200.0                     # lane-block centre lx
LANE_LEN = 1850.0
LANE_START = -500.0                  # ly of the foul line; lanes run to +ly (north, the back wall)


def lane_centre(i):
    return LANE_CX0 + (i - (LANES - 1) / 2.0) * LANE_W


def hall_shell(f, club_name):
    """Floor build-up, side and back walls, the big-window street facade (south), roof and
    ceiling. All coordinates are site-frame (lx along the street, ly toward the back)."""
    W, D, H = HALL_W, HALL_D, HALL_H
    yf, yb = HALL_CY - D / 2.0, HALL_CY + D / 2.0     # front -1500, back 1900
    # floor: stone slab edge, concrete bed, paver field (tops step up, never coplanar)
    f.box("hall_slab", "stone_dark", 0.0, HALL_CY, 0.0, 0.5, W + 120.0, D + 120.0)
    f.box("hall_bed", "concrete", 0.0, HALL_CY, 0.5, 3.5, W, D)
    f.box("hall_floor", "pave", 0.0, HALL_CY, 3.5, FLR, W - 40.0, D - 40.0)
    f.box("hall_band_n", "pave_inlay", 0.0, yb - 70.0, FLR, FLR + 0.6, W - 200.0, 50.0)
    f.box("hall_band_s", "pave_inlay", 0.0, yf + 490.0, FLR, FLR + 0.6, W - 200.0, 40.0)
    # side walls (east/west): charcoal panels, stone plinth, ribs, brass strip, high glass band
    for sx in (-1.0, 1.0):
        wx = sx * (W / 2.0 - 10.0)
        f.box("wall_side", "charcoal", wx, HALL_CY, FLR, H - 26.0, 20.0, D)
        f.box("wall_side_plinth", "stone_dark", sx * (W / 2.0 - 23.0), HALL_CY, FLR, 92.0, 5.0, D - 40.0)
        f.box("wall_glass_band", "glass", sx * (W / 2.0 - 22.0), HALL_CY, 390.0, 510.0, 4.0, D - 300.0)
        f.box("wall_brass_strip", "brass", sx * (W / 2.0 - 23.0), HALL_CY, 518.0, 526.0, 5.0, D - 40.0)
        for k in range(9):
            ry = yf + 220.0 + k * 370.0
            f.box("wall_rib", "stone_dark", sx * (W / 2.0 - 24.0), ry, 92.0, 518.0, 6.0, 20.0)
    # back wall (north): charcoal with stone wainscot, slats, art, sconces, glass patio door
    f.box("wall_back_w", "charcoal", -1190.0, yb - 10.0, FLR, H - 26.0, 400.0, 20.0)
    f.box("wall_back_e", "charcoal", 490.0, yb - 10.0, FLR, H - 26.0, 1800.0, 20.0)
    f.box("wall_back_door_head", "charcoal", -900.0, yb - 10.0, 322.0, H - 26.0, 200.0, 20.0)
    f.box("wall_back_base", "stone_dark", 0.0, yb - 23.0, FLR, 96.0, W - 120.0, 5.0)
    f.box("wall_back_cap", "brass", 0.0, yb - 24.0, 96.0, 100.0, W - 120.0, 6.0)
    for k in range(24):
        f.box("back_slat", "stone_dark", -1290.0 + k * 112.0, yb - 23.0, 140.0, 400.0, 10.0, 6.0)
    for ax, mk in ((-500.0, "art_a"), (150.0, "art_b"), (800.0, "art_a")):
        f.box("back_art_frame", "brass", ax, yb - 22.0, 176.0, 364.0, 272.0, 4.0)
        f.box("back_art", mk, ax, yb - 24.5, 182.0, 358.0, 258.0, 1.5)
    f.box("patio_door_glass", "glass", -900.0, yb - 10.0, FLR, 320.0, 190.0, 3.0)
    f.box("patio_door_top", "brass", -900.0, yb - 14.0, 320.0, 328.0, 200.0, 5.0)
    for dx in (-948.0, -852.0):
        f.cyl("patio_door_pull", "brass", dx, yb - 20.0, 110.0, 210.0, 2.2)
    for ax in (-250.0, 500.0):
        f.box("back_sconce_arm", "black_metal", ax, yb - 30.0, 378.0, 384.0, 6.0, 22.0)
        f.ell("back_sconce_globe", "bulb_warm", ax, yb - 44.0, 380.0, 8.0, 8.0, 10.0)
    # ---- the street facade (south, ly = yf): stone piers, big windows, doors, fascia ----
    piers = [(-1400.0, -1320.0), (-1058.0, -1008.0), (-692.0, -642.0),
             (642.0, 692.0), (1008.0, 1058.0), (1320.0, 1400.0)]
    bays = [(-1320.0, -1058.0), (-1008.0, -692.0), (-642.0, -175.0),
            (175.0, 642.0), (692.0, 1008.0), (1058.0, 1320.0)]
    for x0, x1 in piers:
        f.box("facade_pier", "stone_dark", (x0 + x1) / 2.0, yf, FLR, 520.0, x1 - x0, 20.0)
        f.box("facade_pier_cap", "brass", (x0 + x1) / 2.0, yf - 2.0, 514.0, 520.0, x1 - x0 + 6.0, 24.0)
    for x0, x1 in ((-175.0, -150.0), (150.0, 175.0)):
        f.box("facade_door_jamb", "brass", (x0 + x1) / 2.0, yf, FLR, 520.0, x1 - x0, 22.0)
    # fascia header over the windows and doors, with a brass band and the lit name band
    f.box("facade_header", "charcoal", 0.0, yf, 520.0, H - 26.0, W, 20.0)
    f.box("facade_band", "brass", 0.0, yf - 2.0, 520.0, 530.0, W + 8.0, 24.0)
    f.box("door_threshold", "concrete", 0.0, yf, FLR, FLR + 2.0, 350.0, 20.0)
    for x0, x1 in bays:
        f.box("facade_plinth", "stone", (x0 + x1) / 2.0, yf, FLR, 36.0, x1 - x0, 20.0)
    f.box("facade_name_band", "glow_warm", 0.0, yf - 11.0, 562.0, 662.0, 2400.0, 6.0)
    f.text("facade_name", club_name, 0.0, yf - 18.0, 612.0, 96.0, (58, 36, 12), yaw=-90.0)
    # big street windows: glass between piers, black mullions proud outside, a transom bar
    for x0, x1 in bays:
        cxm = (x0 + x1) / 2.0
        f.box("facade_sill", "stone", cxm, yf - 2.0, 36.0, 44.0, x1 - x0 + 6.0, 26.0)
        f.box("win_glass", "glass", cxm, yf, 44.0, 520.0, x1 - x0 - 2.0, 3.0, shadow=False)
        for t in (0.33, 0.66):
            f.box("win_mullion", "black_metal", x0 + (x1 - x0) * t, yf - 4.0, 44.0, 520.0, 7.0, 4.0)
        f.box("win_transom", "black_metal", cxm, yf - 4.0, 376.0, 386.0, x1 - x0, 4.0)
        f.box("win_glow_sill", "glow_warm", cxm, yf - 13.0, 44.0, 48.0, x1 - x0 - 10.0, 3.0, shadow=False)
    # transom glass over the doors
    f.box("door_transom_glass", "glass", 0.0, yf, 322.0, 514.0, 300.0, 3.0, shadow=False)
    f.box("door_transom_bar", "black_metal", 0.0, yf - 4.0, 376.0, 386.0, 300.0, 4.0)
    # glass entry doors on the outside face (never coplanar with the curtain wall)
    for lx in (-75.0, 75.0):
        f.box("door_leaf", "glass", lx, yf - 6.0, FLR, 320.0, 146.0, 4.0, shadow=False)
        f.box("door_frame_top", "brass", lx, yf - 8.0, 312.0, 320.0, 146.0, 6.0)
        f.box("door_frame_bot", "brass", lx, yf - 8.0, FLR, FLR + 8.0, 146.0, 6.0)
        f.cyl("door_pull", "brass", lx - 55.0 if lx > 0 else lx + 55.0, yf - 16.0, 110.0, 215.0, 2.2)
    # entry canopy: slab, brass edge, warm strip underneath, tie rods up to the fascia
    f.box("canopy", "charcoal", 0.0, yf - 220.0, 536.0, 556.0, W + 100.0, 440.0)
    f.box("canopy_edge", "brass", 0.0, yf - 442.0, 536.0, 556.0, W + 100.0, 6.0)
    f.box("canopy_glow", "glow_warm", 0.0, yf - 420.0, 530.0, 536.0, W - 100.0, 3.0, shadow=False)
    for rx in (-1150.0, 1150.0):
        f.box("canopy_arm", "steel", rx, yf - 220.0, 518.0, 536.0, 6.0, 430.0)
        f.box("canopy_plate", "black_metal", rx, yf - 12.0, 512.0, 570.0, 18.0, 5.0)
    # toe strip along the facade foot, proud of the plinth face
    f.box("facade_toe", "glow_warm", 0.0, yf - 12.0, 8.0, 14.0, W - 160.0, 4.0, shadow=False)
    # roof: black edge band under a concrete slab, a parapet ring, plant boxes and vents
    f.box("roof_edge", "black_metal", 0.0, HALL_CY, H - 26.0, H, W + 4.0, D + 4.0)
    f.box("roof_slab", "concrete", 0.0, HALL_CY, H, H + 34.0, W + 160.0, D + 160.0)
    f.box("roof_parapet_f", "stone_dark", 0.0, HALL_CY - D / 2.0 - 60.0, H + 34.0, H + 88.0, W + 160.0, 24.0)
    f.box("roof_parapet_b", "stone_dark", 0.0, HALL_CY + D / 2.0 + 60.0, H + 34.0, H + 88.0, W + 160.0, 24.0)
    for sx in (-1.0, 1.0):
        f.box("roof_parapet_s", "stone_dark", sx * (W / 2.0 + 68.0), HALL_CY, H + 34.0, H + 88.0, 24.0, D + 160.0)
    for k in range(3):
        f.box("roof_plant", "steel", -900.0 + k * 900.0, HALL_CY + 300.0, H + 34.0, H + 94.0, 300.0, 220.0)
        f.cyl("roof_vent", "black_metal", -900.0 + k * 900.0, HALL_CY + 300.0, H + 94.0, H + 124.0, 42.0)
    # ceiling: dark panel, beams across, warm cove strips, downlight discs
    f.box("ceil_panel", "charcoal", 0.0, HALL_CY, 660.0, 680.0, W - 40.0, D - 40.0)
    for k in range(4):
        f.box("ceil_beam", "stone_dark", -1035.0 + k * 690.0, HALL_CY, 618.0, 660.0, 60.0, D - 60.0)
    for sx in (-1.0, 1.0):
        f.box("ceil_cove", "glow_warm", sx * (W / 2.0 - 22.0), HALL_CY, 640.0, 646.0, 4.0, D - 120.0, shadow=False)
    for lx in (-1000.0, -500.0, 0.0, 500.0, 1000.0):
        for ly in (-1000.0, -200.0, 600.0, 1400.0):
            f.cyl("ceil_down", "bulb_warm", lx, ly, 652.0, 660.0, 7.0, shadow=False)
    bump("hall shells")


def lanes_block(f):
    """Six lanes running +ly (north) from the approach near the windows: pale surfaces with
    dark gutters, arrows and dots where bowlers read them, pin decks with ten pins each,
    masking units with glow strips, hooded ball returns and scoring consoles."""
    total_w = LANES * LANE_W
    pin_end = LANE_START + LANE_LEN                       # 1350
    pin_deck_end = pin_end + 340.0                        # 1690
    # approach floor with brass edge bands (south strip, in front of the lane heads)
    f.box("appr_floor", "stone", LANE_CX0, -740.0, FLR, FLR + 2.5, total_w + 600.0, 480.0)
    for by in (-968.0, -512.0):
        f.box("appr_band", "brass", LANE_CX0, by, FLR + 2.5, FLR + 3.1, total_w + 600.0, 6.0)
    f.box("lane_foul", "brass", LANE_CX0, LANE_START - 6.0, FLR + 2.5, FLR + 3.2, total_w, 6.0)
    f.box("lane_bed", "black_metal", LANE_CX0, LANE_START + LANE_LEN / 2.0, FLR, FLR + 0.5, total_w, LANE_LEN)
    for i in range(LANES):
        yc = lane_centre(i)
        f.box("lane_surf", "lane_pale", yc, LANE_START + LANE_LEN / 2.0, FLR + 0.5, FLR + 2.5, 106.0, LANE_LEN)
        for sx in (-1.0, 1.0):
            f.box("lane_gut", "black_metal", yc + sx * 64.0, LANE_START + LANE_LEN / 2.0, FLR, FLR + 1.0, 22.0, LANE_LEN)
            f.box("lane_gut_edge", "steel", yc + sx * 53.0, LANE_START + LANE_LEN / 2.0, FLR + 1.0, FLR + 2.2, 3.0, LANE_LEN)
        for k in range(7):                                # range arrows, 4.7 m in
            f.box("lane_arrow", "black_metal", yc + (k - 3) * 13.0, LANE_START + 470.0 + abs(k - 3) * 22.0,
                  FLR + 2.5, FLR + 3.1, 5.0, 46.0 - abs(k - 3) * 4.0)
        for k in range(5):                                # lane dots, 2.1 m in
            f.box("lane_dot", "black_metal", yc + (k - 2) * 22.0, LANE_START + 210.0, FLR + 2.5, FLR + 3.1, 7.0, 7.0)
        for k in range(5):                                # approach dots
            f.box("appr_dot", "black_metal", yc + (k - 2) * 20.0, LANE_START - 140.0, FLR + 2.5, FLR + 2.9, 7.0, 7.0)
        # pin deck level with the lane (butted), back cushion, ten-pin triangle (apex to bowler)
        f.box("pin_deck", "lane_pale", yc, pin_end + 170.0, FLR, FLR + 2.5, 106.0, 340.0)
        f.box("pin_back", "black_metal", yc, pin_deck_end - 14.0, FLR + 2.5, 150.0, 106.0, 24.0)
        rows = ((1, 0.0, 210.0), (2, 15.0, 236.0), (3, 30.0, 262.0), (4, 45.0, 288.0))
        for count, spread0, dy in rows:
            for j in range(count):
                off = (j - (count - 1) / 2.0) * 30.5
                lane_pin(f, yc + off, pin_end + dy, FLR + 2.5)
        # masking unit over the pins: dark box on two posts, warm glow strip and name panel
        f.box("mask_unit", "charcoal", yc, pin_end + 170.0, 150.0, 260.0, LANE_W - 20.0, 370.0)
        for sx in (-1.0, 1.0):
            f.box("mask_post", "black_metal", yc + sx * (LANE_W / 2.0 - 25.0), pin_end + 10.0, FLR + 2.5, 150.0, 12.0, 30.0)
        f.box("mask_glow", "glow_warm", yc, pin_end - 16.0, 170.0, 200.0, LANE_W - 60.0, 1.5, shadow=False)
        f.box("mask_name", "neon_amber", yc, pin_end - 16.0, 205.0, 235.0, 120.0, 1.5, shadow=False)
        f.box("mask_num", "glow_white", yc, pin_end - 16.0, 240.0, 254.0, 30.0, 1.5, shadow=False)
    f.box("mask_beam", "charcoal", LANE_CX0, pin_end + 170.0, 260.0, 290.0, total_w, 370.0)
    f.box("mask_beam_glow", "glow_warm", LANE_CX0, pin_end - 16.0, 262.0, 266.0, total_w - 60.0, 1.5, shadow=False)
    # hooded ball returns between lane pairs, glossy balls on top
    for bnd in (LANE_CX0 - 300.0, LANE_CX0, LANE_CX0 + 300.0):
        f.box("ret_body", "charcoal", bnd, -755.0, FLR, FLR + 52.0, 40.0, 390.0)
        f.box("ret_top", "black_metal", bnd, -755.0, FLR + 52.0, FLR + 60.0, 44.0, 390.0)
        f.box("ret_glow", "glow_warm", bnd + 20.6, -755.0, FLR + 30.0, FLR + 34.0, 1.2, 350.0, shadow=False)
        for yy in (-920.0, -590.0):
            f.box("ret_leg", "black_metal", bnd, yy, FLR, FLR + 30.0, 8.0, 8.0)
        for k, mk in enumerate(("ball_a", "ball_b", "ball_c", "ball_d")):
            bowling_ball(f, bnd, -880.0 + k * 90.0, FLR + 71.0, mk)
    # scoring consoles at the lane heads, one per pair, screens facing the seating (-ly)
    for bnd in (LANE_CX0 - 300.0, LANE_CX0, LANE_CX0 + 300.0):
        f.cyl("score_base", "charcoal", bnd, -620.0, FLR + 2.5, FLR + 12.0, 17.0)
        f.box("score_ped", "black_metal", bnd, -620.0, FLR + 2.5, 96.0, 26.0, 26.0)
        f.box("score_frame", "black_metal", bnd, -620.0, 96.0, 128.0, 42.0, 30.0)
        f.box("score_screen", "screen_cyan", bnd, -636.0, 100.0, 124.0, 24.0, 1.5, shadow=False)
    # ball rack along the east wall: uprights, two steel shelves, two rows of balls
    f.box("rack_up_a", "black_metal", 1200.0, -450.0, FLR, 150.0, 50.0, 40.0)
    f.box("rack_up_b", "black_metal", 1200.0, 550.0, FLR, 150.0, 50.0, 40.0)
    for zz, zc in ((58.0, 69.0), (108.0, 119.0)):
        f.box("rack_shelf", "steel", 1200.0, 50.0, zz, zz + 6.0, 70.0, 1040.0)
        for k in range(10):
            bowling_ball(f, 1200.0, -380.0 + k * 95.0, FLR + zc, ("ball_a", "ball_b", "ball_c", "ball_d")[(k + int(zz)) % 4])
    bump("lanes", LANES)


def seating(f):
    """The lounge strip in the street windows (south): rug, sofas facing the lanes, coffee
    tables, armchairs and side tables; plus a quiet southwest corner by the bar."""
    f.box("lounge_rug", "velvet_plum", 0.0, -1230.0, FLR, FLR + 1.2, 2100.0, 460.0)
    z0 = FLR + 1.2
    sofa(f, -350.0, -1280.0, z0, 90.0)
    sofa(f, 450.0, -1280.0, z0, 90.0)
    armchair(f, -850.0, -1280.0, z0, 90.0)
    armchair(f, 950.0, -1280.0, z0, 90.0)
    coffee_table(f, -350.0, -1085.0, z0, yaw=90.0)
    coffee_table(f, 450.0, -1085.0, z0, yaw=90.0)
    side_table(f, 50.0, -1260.0, z0)
    side_table(f, -600.0, -1260.0, z0)
    # southwest reading corner: two armchairs at an angle, coffee table, floor lamp
    armchair(f, -1180.0, -1280.0, FLR, 90.0, fabric="velvet_navy")
    armchair(f, -1020.0, -1040.0, FLR, 180.0, fabric="velvet_navy")
    coffee_table(f, -1100.0, -1160.0, FLR, yaw=45.0)
    floor_lamp(f, -1320.0, -1380.0, FLR)
    bump("lounge seating")


def bar_block(f):
    """The cocktail bar along the west wall: marble counter with a brass foot rail, a lit
    back-bar (glass shelves, bottles, mirror), stools, glassware and globe pendants."""
    # counter: stone body along ly, marble top proud all round, brass rail on arms
    f.box("bar_body", "stone_dark", -1150.0, 150.0, FLR, 108.0, 190.0, 1500.0)
    f.box("bar_top", "marble", -1140.0, 150.0, 108.0, 115.0, 230.0, 1560.0)
    f.box("bar_front_trim", "brass", -1053.0, 150.0, 88.0, 96.0, 4.0, 1500.0)
    f.box("bar_under_glow", "glow_warm", -1053.5, 150.0, 96.0, 101.0, 3.0, 1400.0, shadow=False)
    f.rod("bar_rail", "brass", -1005.0, 150.0, 32.0, 1500.0, 3.0, roll=90.0)
    for ry in (-400.0, 150.0, 700.0):
        f.box("bar_rail_arm", "brass", -1030.0, ry, 28.0, 34.0, 55.0, 5.0)
    # back-bar against the west wall: dark panel, glass shelves, bottles, mirror, pelmet
    f.box("backbar_panel", "charcoal", -1365.0, 150.0, FLR, 310.0, 40.0, 1500.0)
    for zz in (130.0, 175.0, 220.0, 265.0):
        f.box("backbar_shelf", "glass", -1320.0, 150.0, zz, zz + 4.0, 52.0, 1400.0, shadow=False)
        f.box("backbar_glow", "glow_warm", -1344.0, 150.0, zz - 7.0, zz - 3.0, 2.0, 1400.0, shadow=False)
        for k in range(10):
            yy = -480.0 + k * 140.0 + (zz % 90.0) * 0.4
            mk = ("bottle_green", "bottle_amber", "bottle_clear")[(k + int(zz)) % 3]
            f.cyl("bar_bot_body", mk, -1320.0, yy, zz + 4.0, zz + 20.0, 4.6, shadow=False)
            f.cyl("bar_bot_neck", mk, -1320.0, yy, zz + 20.0, zz + 28.0, 1.8, shadow=False)
    f.box("backbar_shelf_top", "glass", -1320.0, 150.0, 310.0, 314.0, 52.0, 1400.0, shadow=False)
    f.box("bar_mirror_frame", "brass", -1343.5, 150.0, 318.0, 474.0, 3.0, 1420.0)
    f.box("bar_mirror", "mirror", -1341.5, 150.0, 324.0, 468.0, 2.0, 1400.0, shadow=False)
    f.box("bar_pelmet", "charcoal", -1350.0, 150.0, 474.0, 504.0, 60.0, 1500.0)
    f.text("bar_name", "COCKTAIL BAR", -1315.0, 150.0, 489.0, 44.0, (255, 214, 160), yaw=0.0)
    # stools facing the counter, glassware on top, pendants over it
    for k in range(5):
        yy = -350.0 + k * 250.0
        f.cyl("stool_seat", "velvet_navy", -960.0, yy, FLR + 62.0, FLR + 74.0, 26.0)
        f.cyl("stool_pipe", "black_metal", -960.0, yy, FLR + 5.0, FLR + 64.0, 3.5)
        f.cyl("stool_foot", "black_metal", -960.0, yy, FLR, FLR + 5.0, 19.0)
        f.cyl("stool_ring", "brass", -960.0, yy, FLR + 26.0, FLR + 30.0, 15.0)
    for k in range(6):
        f.cyl("bar_glass", "glass", -1120.0, -420.0 + k * 230.0, 115.0, 124.0, 3.4, shadow=False)
    for py in (-300.0, 150.0, 600.0):
        f.cyl("bar_cord", "black_metal", -1150.0, py, 305.0, CEIL, 1.0)
        f.ell("bar_globe", "bulb_warm", -1150.0, py, 292.0, 10.0, 10.0, 12.0)
    bump("cocktail bars")


def games_corner(f):
    """The southeast games corner: pool table, two arcade cabinets on the east wall and a
    dartboard facing into the room."""
    pool_table(f, 1075.0, -1180.0, FLR, yaw=90.0)
    arcade_cabinet(f, 1332.0, -520.0, FLR, 180.0, "neon_amber")
    arcade_cabinet(f, 1332.0, -390.0, FLR, 180.0, "glow_warm")
    dartboard(f, 1380.0, 900.0, FLR, yaw=180.0)
    f.box("games_sign_band", "glow_warm", 1200.0, -1486.0, 300.0, 340.0, 380.0, 4.0, shadow=False)
    f.text("games_sign", "GAMES", 1200.0, -1480.0, 320.0, 30.0, (70, 40, 14), yaw=90.0)
    bump("games corners")
def forecourt(f, club_name):
    """The street forecourt south of the facade: walkway to the street line, dining sets,
    door planters with palms, bollards, a bike rack, path lanterns, a blade sign under the
    canopy and a lit pylon sign at the street corner."""
    f.box("fore_walk", "pave_inlay", 0.0, -2300.0, 0.0, 0.6, 380.0, 1600.0)
    f.box("fore_walk_band", "pave", 0.0, -2300.0, 0.6, 1.2, 300.0, 1600.0)
    dining_set(f, -1050.0, -2050.0, 0.0, umbrella="fabric_cream")
    dining_set(f, 1050.0, -2050.0, 0.0, umbrella="fabric_teal")
    planter(f, -450.0, -1720.0, 0.0, palm_h=270.0, size=150.0)
    planter(f, 450.0, -1720.0, 0.0, palm_h=270.0, size=150.0)
    for bx in (-1800.0, -1200.0, -800.0, 800.0, 1200.0, 1800.0):
        bollard(f, bx, -2850.0, 0.0)
    bike_rack(f, -1950.0, -2600.0, 0.0)
    floor_lamp(f, -300.0, -2400.0, 0.0)
    floor_lamp(f, 300.0, -2400.0, 0.0)
    # blade sign hanging perpendicular under the canopy, readable along the street
    f.cyl("blade_hanger", "black_metal", -900.0, -1850.0, 500.0, 536.0, 2.0)
    f.box("blade_board", "charcoal", -900.0, -1800.0, 410.0, 500.0, 8.0, 300.0)
    f.box("blade_edge", "brass", -900.0, -1800.0, 404.0, 410.0, 10.0, 304.0)
    f.text("blade_name_w", club_name, -908.0, -1800.0, 455.0, 22.0, (255, 230, 190), yaw=180.0)
    f.text("blade_name_e", club_name, -892.0, -1800.0, 455.0, 22.0, (255, 230, 190), yaw=0.0)
    f.light("fore_light", 0.0, -2200.0, 300.0, 200.0, 1000.0)
    bump("forecourts")


def pylon_sign(f, lx, ly, z0, club_name):
    """A lit pylon sign at the street corner: stone plinth, two posts, and a brass-trimmed
    glow-faced board carrying the club's invented name on both faces."""
    f.box("py_base", "stone", lx, ly, z0, z0 + 12.0, 340.0, 340.0)
    for dx in (-140.0, 140.0):
        f.box("py_post", "black_metal", lx + dx, ly, z0 + 8.0, z0 + 300.0, 12.0, 12.0)
        f.box("py_post_cap", "brass", lx + dx, ly, z0 + 296.0, z0 + 304.0, 16.0, 16.0)
    f.box("py_frame", "charcoal", lx, ly, z0 + 296.0, z0 + 394.0, 320.0, 10.0)
    f.box("py_frame_top", "brass", lx, ly, z0 + 394.0, z0 + 400.0, 324.0, 14.0)
    for dy, yaw in ((-6.0, -90.0), (6.0, 90.0)):
        f.box("py_face", "glow_warm", lx, ly + dy, z0 + 306.0, z0 + 390.0, 300.0, 2.0, shadow=False)
        f.text("py_name", club_name, lx, ly + dy * 1.8, z0 + 348.0, 26.0, (58, 36, 12), yaw=yaw)
    bump("pylon signs")


def patio(b, f, cx, cy, pz):
    """The back patio north of the hall: paved terrace, fire pit with lounge sets facing it,
    dining sets under umbrellas, palm planters, heaters and festoon lights."""
    f.box("pat_slab", "stone", 0.0, 2500.0, 0.0, 4.0, 3600.0, 1200.0)
    f.box("pat_field", "pave", 0.0, 2500.0, 4.0, 6.0, 3520.0, 1120.0)
    f.box("pat_band_n", "pave_inlay", 0.0, 2500.0 + 520.0, 6.0, 6.6, 3520.0, 50.0)
    f.box("pat_band_s", "pave_inlay", 0.0, 2500.0 - 520.0, 6.0, 6.6, 3520.0, 50.0)
    z0 = 6.0
    fire_pit(f, 0.0, 2500.0, z0)
    sofa(f, -440.0, 2500.0, z0, 0.0)
    sofa(f, 440.0, 2500.0, z0, 180.0)
    coffee_table(f, -225.0, 2500.0, z0, yaw=90.0)
    coffee_table(f, 225.0, 2500.0, z0, yaw=90.0)
    dining_set(f, -1250.0, 2550.0, z0, umbrella="fabric_cream")
    dining_set(f, 1250.0, 2550.0, z0, umbrella="fabric_teal")
    for px, py in ((-1650.0, 2050.0), (1650.0, 2050.0), (-1650.0, 2980.0), (1650.0, 2980.0)):
        planter(f, px, py, z0, palm_h=300.0, size=150.0)
    heater(f, -800.0, 2920.0, z0)
    heater(f, 800.0, 2920.0, z0)
    posts = []
    for px, py in ((-1750.0, 2020.0), (1750.0, 2020.0), (-1750.0, 2980.0), (1750.0, 2980.0)):
        f.cyl("pat_post_base", "black_metal", px, py, z0, z0 + 12.0, 14.0)
        f.cyl("pat_post", "black_metal", px, py, z0 + 8.0, z0 + 382.0, 3.0)
        f.ell("pat_post_finial", "bulb_warm", px, py, z0 + 390.0, 5.0, 5.0, 6.0)
        posts.append((cx + px, cy + py, pz + z0 + 378.0))
    festoon(b, posts[0], posts[1], sag=60.0)
    festoon(b, posts[2], posts[3], sag=60.0)
    festoon(b, posts[0], posts[2], sag=50.0)
    festoon(b, posts[1], posts[3], sag=50.0)
    festoon(b, posts[0], posts[3], sag=80.0)
    f.light("pat_light", 0.0, 2500.0, 320.0, 200.0, 1000.0)
    bump("patios")


def build_lounge(b, cx, cy, pz, club_name):
    """The whole lounge on its pad frame (axis-aligned, centre cx, cy, pad top pz)."""
    f = Frame(b, cx, cy, pz, 0.0)
    hall_shell(f, club_name)
    lanes_block(f)
    seating(f)
    bar_block(f)
    games_corner(f)
    forecourt(f, club_name)
    pylon_sign(f, 1950.0, -2650.0, 0.0, club_name)
    patio(b, f, cx, cy, pz)
    f.light("hall_light", 200.0, 200.0, 600.0, 240.0, 1100.0)
    f.light("bar_light", -1050.0, 150.0, 340.0, 240.0, 900.0)
    f.light("seat_light", 0.0, -1200.0, 330.0, 200.0, 950.0)
    f.light("games_light", 1050.0, -1100.0, 360.0, 150.0, 750.0, rgb=(200, 220, 255))


def pad(b, cx, cy, gz, foot):
    """The lounge's ground: a grass apron, a paved pad, paver bands and a low kerb ring, its
    body taken down to `foot` so a sloped lot never leaves it floating. Returns pad top pz."""
    f = Frame(b, cx, cy, gz, 0.0)
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    zb = foot - gz
    f.box("grass_soil", "soil", 0.0, 0.0, zb, 2.0, 2 * gx, 2 * gd)
    f.box("grass_top", "grass", 0.0, 0.0, 2.0, 6.0, 2 * gx, 2 * gd)
    f.box("pad_body", "soil", 0.0, 0.0, zb, 12.0, 2 * hw, 2 * hd)
    f.box("pad_top", "pave", 0.0, 0.0, 12.0, 18.0, 2 * hw, 2 * hd)
    f.box("pad_band_s", "pave_inlay", 0.0, -hd + 60.0, 18.0, 18.6, 2 * hw - 160.0, 60.0)
    f.box("pad_band_w", "pave_inlay", -hw + 60.0, 0.0, 18.0, 18.6, 60.0, 2 * hd - 160.0)
    f.box("pad_band_e", "pave_inlay", hw - 60.0, 0.0, 18.0, 18.6, 60.0, 2 * hd - 160.0)
    f.box("kerb_n", "stone_dark", 0.0, hd - 15.0, zb, 24.0, 2 * hw - 60.0, 30.0)
    f.box("kerb_s", "stone_dark", 0.0, -hd + 15.0, zb, 24.0, 2 * hw - 60.0, 30.0)
    f.box("kerb_e", "stone_dark", hw - 15.0, 0.0, zb, 24.0, 30.0, 2 * hd)
    f.box("kerb_w", "stone_dark", -hw + 15.0, 0.0, zb, 24.0, 30.0, 2 * hd)
    return gz + 18.0


# ------------------------------------------------------------------ siting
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


def try_candidate(b, clear, block, cx, cy, club_name):
    """Try one candidate centre on a block. Returns True when the lounge was built there."""
    x0, x1, y0, y1 = OP.block(block)
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    if (cx - hw < x0 + 500.0 or cx + hw > x1 - 500.0 or cy - hd < y0 + 500.0 or cy + hd > y1 - 500.0):
        return False
    for qx, qy in ((cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block} ({cx:.0f},{cy:.0f}): inside the River Walk keep-out")
            return False
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
    zs = []
    for qx, qy in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} ({cx:.0f},{cy:.0f}): no land (water or nothing under it)")
            return False
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} ({cx:.0f},{cy:.0f}): ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return False
    gz = max(zs)
    foot = min(zs) - 40.0
    if not clear.is_clear(cx - hw - 60.0, cx + hw + 60.0, cy - hd - 60.0, cy + hd + 60.0,
                          foot, gz + 1100.0, what=f"lounge {block} ({club_name})"):
        return False
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, foot)
        build_lounge(local, cx, cy, pz, club_name)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"lounge FAILED on {block} ({club_name}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return False
    clear.claim(cx - hw - 60.0, cx + hw + 60.0, cy - hd - 60.0, cy + hd + 60.0, foot, gz + 1100.0)
    b.merge(local)
    log(f"built {club_name} on {block} at ({cx:.0f},{cy:.0f}, pad {pz:.0f})")
    return True


class Names:
    """Invented lounge names that never run dry and never repeat (seeded, so a re-run matches)."""

    def __init__(self):
        self.pool = list(CLUB_NAMES)
        random.Random(OP.seed("pblx2-names")).shuffle(self.pool)
        self.rng = random.Random(OP.seed("pblx2-more"))
        self.stems = ["GILDED", "VELVET", "AMBER", "MIDNIGHT", "LANTERN", "MARBLE", "COPPER", "IVORY"]
        self.used = set()

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        for _ in range(1000):
            n = f"THE {self.rng.choice(self.stems)} SPARE"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free name")


# ------------------------------------------------------------------ run
def run():
    build_materials()             # before anything is destroyed: a failed material stops the run
    load_optional()
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    names = Names()
    built = []                    # (district, block, cx, cy)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_LOUNGES:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            if len(built) >= MAX_LOUNGES or placed_here:
                break
            x0, x1, y0, y1 = OP.block(block)
            bcx, bcy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            south_cy = y0 + 500.0 + SITE_D / 2.0
            cands = [(bcx, south_cy), (bcx - 1600.0, south_cy), (bcx + 1600.0, south_cy),
                     (bcx, bcy), (bcx - 1600.0, bcy), (bcx + 1600.0, bcy)]
            club_name = names.pop()
            for cx, cy in cands:
                if try_candidate(batch, clear, block, cx, cy, club_name):
                    built.append((district, block, cx, cy))
                    placed_here = True
                    break
        if not placed_here:
            log(f"{district}: no block had room for a bowling lounge")

    batch.flush()
    log(f"lounges built: {len(built)}/{MAX_LOUNGES} " +
        (", ".join(f"{b} ({d})" for d, b, _, _ in built) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log(f"spots not clear: {clear.skipped}")


def write_log():
    with open(LOG_PATH, "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
