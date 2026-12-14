"""par_waffle_crepe_street: Waffle and crepe street (job 1131 of the office swarm).

SWARM.md job row 1131, word for word:
"| 1131 | `par_waffle_crepe_street` | Waffle and crepe street: a pedestrian lane of dessert stands,
fairy lights and bistro tables | `pwcsx_` | `City/Paradise/CrepeStreet` |  | open |"

Governing text (unreal/Jobs/RULES.md + SWARM.md, the parts that bind this job): additions only, never
replace, move, hide or delete anything already built; the only actors destroyed are this job's own
`pwcsx_` prefix at the start of the run, then build again (re-running gives the same result); every
spot checked with Scripts/city_clear.py (`Clearance.is_clear` before building, `claim` after) and
stood on `clear.ground(x, y)`, skipped and logged when blocked, steep, wet or inside the River Walk
keep-out; actors in this job's folder `City/Paradise/CrepeStreet`; own materials made in that folder,
shared materials never edited; engine shapes only; no save, delete-directory or shell calls; keep out
of the tower and the office (`/Game/Tower`, `/Game/Lobby`, ...); invented names only, no people, no
real brands; the Dec 13 utopia rule ("tons of places to hang out ... just add that stuff in
everywhere") and the look rule (whites, greys, glass, brushed and dark metal; no browns on the
architecture).

Where: this row gives no fixed coordinates, so the street takes the first clear block interior in
the Paradise districts it can fit (ring 3 market, music, lakeside, campus, resort, then ring 2
oldtown, gardens, wellness), the way the other Paradise hangout jobs do. Every site is at least
5 m inside its block line (so never on a street or sidewalk), clear of every avenue and cross-street
rectangle in city_plan / outskirts_plan, flat, dry and outside the River Walk keep-out.

What it builds (label prefix pwcsx_, folder City/Paradise/CrepeStreet, own flat materials in that
folder, engine shapes only, instanced one ISM actor per part, nothing hidden, nothing removed except
its own prefix):
- One pedestrian dessert lane, 52 x 15 m: a raised stone-and-paver pad with a kerb ring, a centre
  inlay band, an entry gap and traced entry steps at its west end, skirted down from the lowest
  ground so nothing floats.
- A lit gateway board at the west entry carrying the lane's invented name.
- Eight dessert stands, four a side facing the lane centre: a cream-and-marble counter with a blush
  front panel, four posts, a striped canopy with alternating valances, a hanging lit name board, a
  menu board on the back wall, and on the counter two stacks of waffles, two crepe plates with
  whipped cream and berries, a waffle iron, a crepe griddle, bowls of toppings, syrup bottles and a
  cup. Each stand has its own invented name.
- Four bistro tables down the centre, each with two cane-seated chairs facing it, cups, saucers and
  a flower vase.
- Five fairy-light poles a side with sagging strings of warm and pink bulbs across and along the
  lane.
- A pergola photo spot at the east end: four posts, stacked beams, festoon bulbs, a hanging swing
  bench.
- Stone planters with shrubs and flowers, litter bins, and three warm shadowless point lights; all
  other glow is emissive.
Lights cast no shadows (Map Check). Repeated parts are instanced.

Run in the live editor (PC session only, in its wave):
    py "Scripts/par_waffle_crepe_street.py"
Log: par_waffle_crepe_street.txt next to this script. Safe to re-run: it destroys every pwcsx_
actor first (after its own materials are made, so a material failure leaves the old build intact).
Model: SubQ Savant 1.4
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

P = "pwcsx_"
FOLDER = "City/Paradise/CrepeStreet"
GAME = "/Game/City/Paradise/CrepeStreet"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

PAD_TOP = 10.0             # pad walking surface, over the highest traced ground sample
SITE_L, SITE_W = 5200.0, 1500.0
BLOCK_MARGIN = 500.0       # the lane stays this far inside the block line
FLAT_TOL = 80.0            # max ground spread under one lane (cm)
WATER_TOL = 5.0
ROAD_PAD = 100.0
CLEAR_H = 520.0           # clearance/claim height above the datum (gateway top is 400)
STAND_LY = 470.0
POLE_LY = 690.0
STAND_LX = (-1900.0, -950.0, 0.0, 950.0)
TABLE_LX = (-1425.0, -475.0, 475.0, 1425.0)
POLE_LX = (-2200.0, -1100.0, 0.0, 1100.0, 2200.0)
DISTRICT_ORDER = ["market", "music", "lakeside", "campus", "resort", "oldtown", "gardens", "wellness"]
MAX_BLOCKS_PER_DISTRICT = 8
CANDIDATES_PER_BLOCK = 12
MAX_LIGHTS = 8

LANE_NAME = "Sweetfold Lane"
STAND_NAMES = ["The Waffle Wagon", "Crepe & Co.", "Golden Griddle", "The Folded Spoon",
               "Batter & Bloom", "Sugar Press", "Butter & Pearl", "Maple & Crisp"]

LOG = []
COUNT = {}
M = {}
PARTS = {}
SEQ = {"text": 0, "light": 0}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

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
def _node(mat, cls):
    return mel.create_material_expression(mat, cls, -400, -200)


def _const3(mat, rgb):
    e = _node(mat, unreal.MaterialExpressionConstant3Vector)
    e.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    return e


def _const(mat, value):
    e = _node(mat, unreal.MaterialExpressionConstant)
    e.set_editor_property("r", float(value))
    return e


def make_mat(name, rgb, rough=0.7, metal=0.0, emit=0.0, opacity=None):
    """A flat material in this job's folder, loaded when a previous run already made it."""
    path = "%s/%s" % (GAME, name)
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log("material %s: ISM flag not set (%s)" % (name, ex))
    if opacity is not None:
        try:
            m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        except Exception as ex:  # noqa: BLE001
            log("material %s: translucent blend not set (%s); opaque fallback" % (name, ex))
            opacity = None
    mel.connect_material_property(_const3(m, rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if opacity is not None:
        mel.connect_material_property(_const(m, opacity), "", MP.MP_OPACITY)
    if emit:
        mel.connect_material_property(
            _const3(m, (rgb[0] * emit, rgb[1] * emit, rgb[2] * emit)), "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def make_materials():
    """This job's own materials, before anything is destroyed: a failure here stops the run
    with the old pwcsx_ build intact."""
    defs = {
        "stone": ((0.78, 0.76, 0.71), 0.80, 0.0, 0.0, None),
        "pave": ((0.72, 0.69, 0.63), 0.90, 0.0, 0.0, None),
        "pave_dark": ((0.45, 0.43, 0.40), 0.90, 0.0, 0.0, None),
        "kerb": ((0.66, 0.63, 0.58), 0.85, 0.0, 0.0, None),
        "concrete": ((0.60, 0.59, 0.56), 0.90, 0.0, 0.0, None),
        "cream": ((0.93, 0.88, 0.78), 0.80, 0.0, 0.0, None),
        "blush": ((0.90, 0.67, 0.64), 0.80, 0.0, 0.0, None),
        "mint": ((0.63, 0.84, 0.71), 0.80, 0.0, 0.0, None),
        "pink": ((0.93, 0.62, 0.68), 0.75, 0.0, 0.0, None),
        "gold": ((0.82, 0.62, 0.28), 0.45, 0.60, 0.0, None),
        "brass": ((0.72, 0.53, 0.25), 0.35, 0.90, 0.0, None),
        "blackmetal": ((0.08, 0.08, 0.09), 0.45, 0.80, 0.0, None),
        "steel": ((0.66, 0.68, 0.70), 0.40, 0.80, 0.0, None),
        "glass": ((0.92, 0.80, 0.62), 0.15, 0.0, 0.35, 0.25),
        "bulb_warm": ((1.00, 0.72, 0.42), 0.40, 0.0, 2.2, None),
        "bulb_pink": ((1.00, 0.55, 0.62), 0.40, 0.0, 2.0, None),
        "glow_warm": ((1.00, 0.80, 0.55), 0.50, 0.0, 1.6, None),
        "glow_white": ((1.00, 0.97, 0.90), 0.50, 0.0, 1.4, None),
        "wire": ((0.15, 0.15, 0.16), 0.60, 0.0, 0.0, None),
        "waffle": ((0.78, 0.55, 0.24), 0.70, 0.0, 0.0, None),
        "crepe": ((0.83, 0.66, 0.40), 0.75, 0.0, 0.0, None),
        "choc": ((0.30, 0.19, 0.13), 0.55, 0.0, 0.0, None),
        "berry": ((0.62, 0.08, 0.12), 0.40, 0.0, 0.0, None),
        "whip": ((0.97, 0.94, 0.86), 0.60, 0.0, 0.0, None),
        "leaf": ((0.16, 0.34, 0.16), 0.90, 0.0, 0.0, None),
        "soil": ((0.24, 0.20, 0.16), 0.95, 0.0, 0.0, None),
        "flower_white": ((0.95, 0.93, 0.86), 0.70, 0.0, 0.0, None),
        "flower_gold": ((0.92, 0.76, 0.30), 0.70, 0.0, 0.0, None),
        "planter": ((0.70, 0.68, 0.63), 0.85, 0.0, 0.0, None),
        "marble": ((0.95, 0.94, 0.91), 0.35, 0.0, 0.0, None),
        "stone_white": ((0.93, 0.92, 0.89), 0.70, 0.0, 0.0, None),
        "cane": ((0.86, 0.80, 0.68), 0.85, 0.0, 0.0, None),
        "awning_cream": ((0.94, 0.91, 0.84), 0.85, 0.0, 0.0, None),
        "awning_pink": ((0.82, 0.38, 0.46), 0.85, 0.0, 0.0, None),
        "awning_mint": ((0.33, 0.62, 0.50), 0.85, 0.0, 0.0, None),
    }
    for key, (rgb, rough, metal, emit, opacity) in defs.items():
        M[key] = make_mat("M_Pwcsx_" + key.title().replace("_", ""), rgb, rough, metal, emit, opacity)
    PARTS.update({
        "pad_base": (CUBE, "stone"),
        "pad_field": (CUBE, "pave"),
        "pad_inlay": (CUBE, "pave_dark"),
        "kerb": (CUBE, "kerb"),
        "step": (CUBE, "stone"),
        "gw_base": (CUBE, "concrete"),
        "gw_post": (CUBE, "blackmetal"),
        "gw_collar": (CUBE, "brass"),
        "gw_board": (CUBE, "blackmetal"),
        "gw_face": (CUBE, "glow_warm"),
        "gw_finial": (SPHERE, "brass"),
        "gw_rod": (CYL, "blackmetal"),
        "gw_lantern": (SPHERE, "bulb_warm"),
        "stand_counter": (CUBE, "cream"),
        "stand_top": (CUBE, "marble"),
        "stand_panel": (CUBE, "blush"),
        "stand_kick": (CUBE, "blackmetal"),
        "stand_post": (CUBE, "blackmetal"),
        "stand_canopy": (CUBE, "awning_cream"),
        "stand_val_a": (CUBE, "awning_pink"),
        "stand_val_b": (CUBE, "awning_mint"),
        "stand_back": (CUBE, "cream"),
        "stand_signboard": (CUBE, "blackmetal"),
        "stand_signface": (CUBE, "glow_white"),
        "stand_hanger": (CYL, "blackmetal"),
        "stand_bulb": (SPHERE, "bulb_warm"),
        "stand_bulbholder": (CYL, "blackmetal"),
        "menu_board": (CUBE, "blackmetal"),
        "menu_panel": (CUBE, "cream"),
        "menu_line": (CUBE, "blackmetal"),
        "waffle": (CYL, "waffle"),
        "butter": (CUBE, "whip"),
        "berry": (SPHERE, "berry"),
        "plate": (CYL, "stone_white"),
        "crepe": (CYL, "crepe"),
        "crepe_fold": (SPHERE, "crepe"),
        "whip": (SPHERE, "whip"),
        "choc_sauce": (CYL, "choc"),
        "iron": (CUBE, "blackmetal"),
        "iron_lid": (CUBE, "steel"),
        "iron_handle": (CUBE, "blackmetal"),
        "griddle": (CYL, "steel"),
        "bowl": (CYL, "stone_white"),
        "topping_pink": (SPHERE, "pink"),
        "topping_mint": (SPHERE, "mint"),
        "topping_choc": (SPHERE, "choc"),
        "bottle": (CYL, "glass"),
        "bottle_cap": (CYL, "gold"),
        "cup": (CYL, "cream"),
        "saucer": (CYL, "marble"),
        "table_foot": (CYL, "blackmetal"),
        "table_stem": (CYL, "blackmetal"),
        "table_rim": (CYL, "brass"),
        "table_top": (CYL, "marble"),
        "chair_leg": (CYL, "blackmetal"),
        "chair_seat": (CYL, "cane"),
        "chair_post": (CYL, "blackmetal"),
        "chair_slat": (CUBE, "cane"),
        "chair_top": (CUBE, "cane"),
        "pole_base": (CYL, "concrete"),
        "pole": (CYL, "blackmetal"),
        "pole_band": (CYL, "brass"),
        "pole_cap": (SPHERE, "brass"),
        "lant_wire": (CUBE, "wire"),
        "lant_holder": (CYL, "blackmetal"),
        "lant_warm": (SPHERE, "bulb_warm"),
        "lant_pink": (SPHERE, "bulb_pink"),
        "planter": (CYL, "planter"),
        "planter_lip": (CYL, "planter"),
        "soil": (CYL, "soil"),
        "shrub": (SPHERE, "leaf"),
        "flower_w": (SPHERE, "flower_white"),
        "flower_g": (SPHERE, "flower_gold"),
        "bin": (CYL, "blackmetal"),
        "bin_rim": (CYL, "steel"),
        "bin_lid": (CYL, "blackmetal"),
        "bench_leg": (CUBE, "blackmetal"),
        "bench_seat": (CUBE, "cane"),
        "bench_back": (CUBE, "cane"),
        "perg_post": (CUBE, "blackmetal"),
        "perg_beam": (CUBE, "blackmetal"),
        "perg_bulb": (SPHERE, "bulb_warm"),
        "swing_rope": (CYL, "wire"),
        "swing_seat": (CUBE, "cane"),
        "swing_back": (CUBE, "cane"),
    })
    missing = sorted({mk for _, mk in PARTS.values() if mk not in M})
    if missing:
        raise RuntimeError("parts use materials that were not made: %s" % ", ".join(missing))
    log("materials: %d own assets in %s" % (len(M), GAME))


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh_path, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material."""
    sm = unreal.load_asset(mesh_path)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW_WORDS = ("glass", "bulb", "glow", "wire", "lant", "jet")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and point lights.
    flush() makes one ISM actor per part."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, part, x, y, z, yaw, pitch, roll, sx, sy, sz):
        if part not in PARTS:
            raise KeyError("part %r is not defined" % (part,))
        if min(sx, sy, sz) <= 0.001:
            return
        sm, mk = PARTS[part]
        self.q.setdefault((part, sm, mk), []).append(xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def box(self, part, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        self._put(part, x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0)

    def cyl(self, part, x, y, z, length, r, ry=None, yaw=0.0, pitch=0.0, roll=0.0):
        ry = r if ry is None else ry
        self._put(part, x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0)

    def ell(self, part, x, y, z, rx, ry, rz, yaw=0.0):
        self._put(part, x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0)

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
        for (part, sm, mk), ts in sorted(self.q.items()):
            shadow = not any(w in part or w in mk for w in NO_SHADOW_WORDS)
            ism_actor("%s_%s" % (part, mk), sm, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d point lights"
            % (n, len(self.q), len(self.texts), len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (front is +x)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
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
        log("  text alignment not set for %s: %s" % (label, e))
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
    if COUNT.get("point lights", 0) >= MAX_LIGHTS:
        log("  point light cap reached (%d): %s is emissive only" % (MAX_LIGHTS, label))
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + "%s_%d" % (label, SEQ["light"]))
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("point lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx along the lane, ly across it, z up from oz."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, part, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(part, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, part, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(part, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, part, lx, ly, z0, z1, r, ry=None, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(part, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, ry, self.yaw, pitch, roll)

    def rod(self, part, lx, ly, zc, length, r, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(part, x, y, self.oz + zc, length, r, r, self.yaw, pitch, roll)

    def ell(self, part, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(part, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)


# ------------------------------------------------------------------ small parts
def pad(f, skirt_bottom, west_rel):
    """The lane pad: base course skirted down from the lowest ground, paver field, centre inlay,
    kerb ring with a west entry gap, and traced entry steps down to the west ground."""
    hl, hw = SITE_L / 2.0, SITE_W / 2.0
    f.box("pad_base", 0.0, 0.0, skirt_bottom, 2.0, SITE_L, SITE_W)
    f.box("pad_field", 0.0, 0.0, 2.0, PAD_TOP, SITE_L - 100.0, SITE_W - 100.0)
    f.box("pad_inlay", 0.0, 0.0, PAD_TOP, PAD_TOP + 1.4, SITE_L - 500.0, 120.0)
    for sy in (-1.0, 1.0):
        f.box("kerb", 0.0, sy * (hw - 12.0), 2.0, 16.0, SITE_L, 24.0)
    f.box("kerb", hl - 12.0, 0.0, 2.0, 16.0, 24.0, SITE_W - 48.0)
    gap = 350.0
    seg = hw - 24.0 - gap
    for sy in (-1.0, 1.0):
        f.box("kerb", -(hl - 12.0), sy * (gap + seg / 2.0), 2.0, 16.0, 24.0, seg)
    rise = PAD_TOP - west_rel
    n = int(max(0.0, rise) // 18.0)
    step_bot = west_rel - 50.0
    for i in range(n):
        f.box("step", -(hl + 15.0 + 30.0 * i), 0.0, step_bot, PAD_TOP - 18.0 * (i + 1), 30.0, 700.0)
    bump("pad pieces", 8 + n)


def gateway(f, name):
    """The west entry: two posts on plinths, a header board with the lit lane name facing the
    entry (-lx), and a hanging lantern at each side of the board."""
    gx = -SITE_L / 2.0 + 50.0
    for sy in (-1.0, 1.0):
        f.box("gw_base", gx, sy * 520.0, 0.0, 10.0, 34.0, 34.0)
        f.box("gw_post", gx, sy * 520.0, 10.0, 316.0, 16.0, 16.0)
        f.box("gw_collar", gx, sy * 520.0, 316.0, 340.0, 22.0, 22.0)
        f.ell("gw_finial", gx, sy * 520.0, 346.0, 5.0, 5.0, 6.0)
    f.box("gw_board", gx, 0.0, 340.0, 400.0, 12.0, 1104.0)
    f.box("gw_face", gx - 7.0, 0.0, 348.0, 392.0, 2.0, 1060.0)
    f.text("gw_name", name, gx - 10.0, 0.0, 370.0, 26.0, (255, 220, 170), yaw=180.0)
    for sy in (-1.0, 1.0):
        f.cyl("gw_rod", gx, sy * 430.0, 300.0, 340.0, 1.2)
        f.ell("gw_lantern", gx, sy * 430.0, 287.0, 10.0, 10.0, 13.0)
    f.light("gateway", gx + 100.0, 0.0, 330.0, 160.0, 800.0)
    bump("gateway signs")


def waffle_stack(f, lx, ly):
    z = 107.0
    for r in (26.0, 23.0, 20.0):
        f.cyl("waffle", lx, ly, z, z + 9.0, r)
        z += 9.0
    f.box("butter", lx, ly, z, z + 5.0, 14.0, 14.0)
    f.ell("berry", lx, ly, z + 9.0, 5.0, 5.0, 4.0)
    bump("waffle stacks")


def crepe_plate(f, lx, ly):
    f.cyl("plate", lx, ly, 107.0, 109.0, 30.0)
    f.ell("crepe_fold", lx, ly, 113.0, 28.0, 18.0, 4.0)
    f.cyl("choc_sauce", lx, ly + 10.0, 116.0, 117.0, 6.0)
    f.ell("whip", lx, ly, 123.0, 12.0, 9.0, 6.0)
    f.ell("berry", lx + 8.0, ly, 132.5, 4.0, 4.0, 3.5)
    bump("crepe plates")


def waffle_iron(f, lx, ly):
    f.box("iron", lx, ly, 107.0, 117.0, 80.0, 46.0)
    f.box("iron_lid", lx, ly, 117.0, 121.0, 70.0, 40.0)
    f.box("iron_handle", lx + 50.0, ly, 117.0, 121.0, 30.0, 6.0)
    bump("waffle irons")


def crepe_griddle(f, lx, ly):
    f.cyl("griddle", lx, ly, 107.0, 111.0, 26.0)
    f.box("iron_handle", lx + 46.0, ly, 107.5, 110.5, 40.0, 6.0)
    bump("crepe griddles")


def stand(f, lx, side, name, val_part):
    """One dessert stand facing the lane centre. side +1 is the north row, -1 the south row.
    The subframe's front is local -ly, so the south row turns 180 degrees."""
    sf = f.sub(lx, side * STAND_LY, yaw=0.0 if side > 0 else 180.0)
    # counter: cream body, blush front panel, black kick, marble top
    sf.box("stand_counter", 0.0, -20.0, 6.0, 100.0, 600.0, 160.0)
    sf.box("stand_panel", 0.0, -104.0, 6.0, 100.0, 600.0, 8.0)
    sf.box("stand_kick", 0.0, -102.0, 0.0, 6.0, 596.0, 4.0)
    sf.box("stand_top", 0.0, -25.0, 100.0, 107.0, 640.0, 210.0)
    # posts and canopy
    for sx in (-290.0, 290.0):
        for sy in (-140.0, 140.0):
            sf.box("stand_post", sx, sy, 0.0, 238.0, 9.0, 9.0)
    sf.box("stand_canopy", 0.0, 0.0, 238.0, 244.0, 700.0, 310.0)
    # valances: five front segments alternating, plus both side edges
    for i in range(5):
        sf.box(val_part if i % 2 == 0 else "stand_canopy", -280.0 + i * 140.0, -157.0,
               198.0, 238.0, 140.0, 4.0)
    for sx in (-352.0, 352.0):
        sf.box(val_part, sx, 0.0, 198.0, 238.0, 4.0, 310.0)
    # back wall and menu board
    sf.box("stand_back", 0.0, 125.0, 0.0, 238.0, 640.0, 10.0)
    sf.box("menu_board", 0.0, 117.0, 140.0, 204.0, 520.0, 6.0)
    sf.box("menu_panel", 0.0, 113.0, 146.0, 198.0, 500.0, 2.0)
    for z in (158.0, 172.0, 186.0):
        sf.box("menu_line", 0.0, 111.5, z, z + 3.0, 420.0, 1.0)
    # hanging lit name board
    sf.box("stand_signboard", 0.0, -129.0, 168.0, 196.0, 280.0, 6.0)
    sf.box("stand_signface", 0.0, -132.0, 170.0, 194.0, 260.0, 2.0)
    sf.text("stand_name", name, 0.0, -136.0, 182.0, 10.0, (58, 38, 16), yaw=-90.0)
    for sx in (-110.0, 110.0):
        sf.cyl("stand_hanger", sx, -129.0, 196.0, 238.0, 1.0)
    for sx in (-140.0, -70.0, 0.0, 70.0, 140.0):
        sf.cyl("stand_bulbholder", sx, -157.0, 194.0, 198.0, 0.8)
        sf.ell("stand_bulb", sx, -157.0, 189.0, 4.0, 4.0, 5.0)
    bump("dessert stands")
    # counter goods
    waffle_stack(sf, -210.0, -40.0)
    waffle_stack(sf, -210.0, 30.0)
    crepe_plate(sf, 40.0, -40.0)
    crepe_plate(sf, 40.0, 30.0)
    waffle_iron(sf, -60.0, 45.0)
    crepe_griddle(sf, 160.0, 45.0)
    for i, (ly, top) in enumerate(((-50.0, "topping_pink"), (0.0, "topping_mint"), (-30.0, "topping_choc"))):
        tx = 160.0 if i < 2 else 220.0
        sf.cyl("bowl", tx, ly, 107.0, 113.0, 13.0)
        sf.ell(top, tx, ly, 114.0, 8.0, 8.0, 5.0)
    for ly in (50.0, 20.0):
        sf.cyl("bottle", 260.0, ly, 107.0, 137.0, 5.0)
        sf.cyl("bottle_cap", 260.0, ly, 137.0, 141.0, 3.0)
    sf.cyl("saucer", 270.0, -60.0, 107.0, 107.8, 7.0)
    sf.cyl("cup", 270.0, -60.0, 107.8, 113.0, 4.0)


def chair(f, lx, ly, yaw):
    """One bistro chair facing local +lx, standing on the pad."""
    cf = f.sub(lx, ly, yaw=yaw)
    for dx in (-16.0, 16.0):
        for dy in (-16.0, 16.0):
            cf.cyl("chair_leg", dx, dy, 0.0, 44.0, 1.5)
    cf.cyl("chair_seat", 0.0, 0.0, 44.0, 48.0, 21.0, ry=19.0)
    for dy in (-17.0, 17.0):
        cf.cyl("chair_post", -19.0, dy, 48.0, 88.0, 1.7)
    for z0 in (58.0, 70.0, 82.0):
        cf.box("chair_slat", -19.0, 0.0, z0, z0 + 7.0, 3.4, 40.0)
    cf.box("chair_top", -19.0, 0.0, 86.0, 91.0, 4.0, 44.0)
    bump("bistro chairs")


def bistro_table(f, lx, ly):
    """A round marble bistro table with two cups, a flower vase and a chair north and south."""
    tf = f.sub(lx, ly)
    tf.cyl("table_foot", 0.0, 0.0, 0.0, 3.0, 20.0)
    tf.cyl("table_stem", 0.0, 0.0, 3.0, 66.0, 3.0)
    tf.cyl("table_rim", 0.0, 0.0, 66.0, 68.0, 36.0)
    tf.cyl("table_top", 0.0, 0.0, 68.0, 72.0, 34.0)
    for dy in (-12.0, 14.0):
        tf.cyl("saucer", -6.0, dy, 72.0, 72.8, 6.5)
        tf.cyl("cup", -6.0, dy, 72.8, 78.0, 3.6)
    tf.cyl("vase", 12.0, 0.0, 72.0, 78.0, 2.0)
    tf.ell("flower_g", 12.0, 0.0, 81.5, 3.5, 3.5, 3.5)
    bump("bistro tables")
    chair(f, lx, ly - 64.0, 90.0)
    chair(f, lx, ly + 64.0, -90.0)


def planter(f, lx, ly):
    """A round stone planter with soil, a clipped shrub and a ring of white and gold flowers."""
    f.cyl("planter", lx, ly, 0.0, 46.0, 44.0)
    f.cyl("planter_lip", lx, ly, 46.0, 50.0, 48.0)
    f.cyl("soil", lx, ly, 50.0, 52.0, 38.0)
    f.ell("shrub", lx, ly, 76.0, 26.0, 26.0, 24.0)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0, 30.0, 0.0)
        f.ell("flower_w" if k % 2 == 0 else "flower_g", x, y, 56.0, 6.0, 6.0, 4.0)
    bump("planters")


def waste_bin(f, lx, ly):
    f.cyl("bin", lx, ly, 0.0, 80.0, 26.0)
    f.cyl("bin_rim", lx, ly, 80.0, 86.0, 27.5)
    f.cyl("bin_lid", lx, ly, 86.0, 96.0, 30.0)
    bump("bins")


def light_pole(f, lx, ly):
    """A fairy-light pole; returns the world point at its top for the string spans."""
    f.cyl("pole_base", lx, ly, -2.0, 6.0, 28.0)
    f.cyl("pole", lx, ly, 6.0, 380.0, 5.0)
    f.cyl("pole_band", lx, ly, 380.0, 392.0, 6.5)
    f.cyl("pole", lx, ly, 392.0, 420.0, 5.0)
    f.ell("pole_cap", lx, ly, 427.0, 7.0, 7.0, 7.0)
    bump("fairy poles")
    x, y = f.world(lx, ly)
    return (x, y, f.oz + 420.0)


def fairy_string(b, p0, p1, sag=50.0, step=240.0):
    """A sagging wire with warm and pink bulbs between two world points (over head height)."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(5, int(math.ceil(ln / step)))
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
        b.box("lant_wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.2, 1.2, yaw=math.degrees(math.atan2(dy, dx)),
              pitch=-math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("lant_holder", p[0], p[1], p[2] - 2.0, 6.0, 1.0)
        b.ell("lant_warm" if i % 2 == 0 else "lant_pink", p[0], p[1], p[2] - 18.0, 9.0, 9.0, 11.0)
    bump("fairy spans")
    bump("fairy bulbs", max(0, len(pts) - 2))


def pergola(f, lx, ly):
    """The east-end photo spot: four posts, stacked beams and slats, festoon bulbs and a
    hanging swing bench facing back down the lane."""
    r = 160.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("perg_post", lx + sx * r, ly + sy * r, 0.0, 256.0, 14.0, 14.0)
            f.box("perg_post", lx + sx * r, ly + sy * r, 256.0, 270.0, 20.0, 20.0)
    for sy in (-1.0, 1.0):
        f.box("perg_beam", lx, ly + sy * r, 270.0, 282.0, 2.0 * r + 60.0, 12.0)
    for sx in (-1.0, 1.0):
        f.box("perg_beam", lx + sx * r, ly, 282.0, 294.0, 12.0, 2.0 * r + 60.0)
    for dx in (-80.0, 0.0, 80.0):
        f.box("perg_beam", lx + dx, ly, 294.0, 300.0, 8.0, 2.0 * r + 40.0)
    for dx in (-80.0, 0.0, 80.0):
        for dy in (-120.0, -40.0, 40.0, 120.0):
            f.cyl("stand_hanger", lx + dx, ly + dy, 284.0, 294.0, 0.8)
            f.ell("perg_bulb", lx + dx, ly + dy, 278.0, 5.0, 5.0, 6.0)
    # swing beam along y, its ropes and the bench facing west (-lx)
    f.box("perg_beam", lx + 20.0, ly, 282.0, 290.0, 10.0, 2.0 * r + 40.0)
    for dy in (-60.0, 60.0):
        f.cyl("swing_rope", lx + 20.0, ly + dy, 90.0, 282.0, 0.8)
    f.box("swing_seat", lx + 10.0, ly, 80.0, 90.0, 60.0, 150.0)
    f.box("swing_back", lx + 36.0, ly, 90.0, 150.0, 6.0, 150.0)
    bump("pergola")


# ------------------------------------------------------------------ one street
def build_street(b, cx, cy, datum, foot_z, yaw, west_z, lane_name):
    """The whole lane in its frame: pad at the datum, everything else on the pad top."""
    f = Frame(b, cx, cy, datum, yaw)
    pad(f, foot_z - datum, west_z - datum)
    g = Frame(b, cx, cy, datum + PAD_TOP, yaw)
    gateway(g, lane_name)
    for i, sy in enumerate((1.0, -1.0)):
        for j, lx in enumerate(STAND_LX):
            stand(g, lx, sy, STAND_NAMES[(i * len(STAND_LX) + j) % len(STAND_NAMES)],
                  "stand_val_a" if (i + j) % 2 == 0 else "stand_val_b")
    for lx in TABLE_LX:
        bistro_table(g, lx, 0.0)
    tops = {}
    for pi, px in enumerate(POLE_LX):
        for si, sy in enumerate((1.0, -1.0)):
            tops[(pi, si)] = light_pole(g, px, sy * POLE_LY)
    for pi in range(len(POLE_LX)):
        fairy_string(b, tops[(pi, 0)], tops[(pi, 1)], sag=50.0)
    for si in (0, 1):
        for pi in range(len(POLE_LX) - 1):
            fairy_string(b, tops[(pi, si)], tops[(pi + 1, si)], sag=45.0)
    pergola(g, 1950.0, 0.0)
    for py in (-620.0, 620.0):
        planter(g, -2400.0, py)
        planter(g, 2350.0, py)
    waste_bin(g, 2350.0, 330.0)
    waste_bin(g, 2350.0, -330.0)
    g.light("lane_mid", 0.0, 0.0, 330.0, 160.0, 1000.0)
    g.light("lane_east", 1900.0, 0.0, 240.0, 120.0, 700.0)
    bump("streets")


# ------------------------------------------------------------------ site
def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


def keepout(x, y):
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def on_road(x0, x1, y0, y1):
    for (rx0, rx1, ry0, ry1) in ROADS:
        if x0 - ROAD_PAD < rx1 and rx0 - ROAD_PAD < x1 and y0 - ROAD_PAD < ry1 and ry0 - ROAD_PAD < y1:
            return True
    return False


def site_rect(cx, cy, yaw):
    """World rect of the lane pad plus the 4 m west of it the entry steps can stand on."""
    hl, hw = SITE_L / 2.0, SITE_W / 2.0
    if yaw == 0.0:
        return (cx - hl - 400.0, cx + hl, cy - hw, cy + hw)
    return (cx - hw, cx + hw, cy - hl - 400.0, cy + hl)


def try_candidate(clear, block_rect, cx, cy, yaw):
    """(ok, reason, info). info is (datum, foot_z, west_z) when the site fits and is clear."""
    x0, x1, y0, y1 = site_rect(cx, cy, yaw)
    bx0, bx1, by0, by1 = block_rect
    if x0 < bx0 + BLOCK_MARGIN or x1 > bx1 - BLOCK_MARGIN or y0 < by0 + BLOCK_MARGIN or y1 > by1 - BLOCK_MARGIN:
        return False, "outside block margin", None
    if on_road(x0, x1, y0, y1):
        return False, "on a road rectangle", None
    ll, lw = SITE_L / 2.0, SITE_W / 2.0
    local_pts = [(-ll, -lw), (ll, -lw), (-ll, lw), (ll, lw), (0.0, 0.0),
                 (-ll, 0.0), (ll, 0.0), (0.0, -lw), (0.0, lw)]
    zs = []
    west = []
    for li, (lx, ly) in enumerate(local_pts):
        qx, qy = rel(cx, cy, yaw, lx, ly)
        if keepout(qx, qy):
            return False, "inside the River Walk keep-out", None
        z = land(clear, qx, qy)
        if z is None:
            return False, "no land (water or nothing under it)", None
        zs.append(z)
        if li in (0, 2, 5):
            west.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        return False, "ground varies %.0f cm over limit %.0f" % (max(zs) - min(zs), FLAT_TOL), None
    datum = max(zs)
    foot_z = min(zs) - 60.0
    if not clear.is_clear(x0, x1, y0, y1, foot_z, datum + CLEAR_H):
        why = clear.blocked_by(x0, x1, y0, y1, foot_z, datum + CLEAR_H) or "blocked"
        return False, "blocked by %s" % why, None
    west_z = sum(west) / len(west) if west else min(zs)
    return True, "", (datum, foot_z, west_z)


def try_block(b, clear, block, district, lane_name):
    """Try one block's candidate spots. Returns (cx, cy) of a built lane or None."""
    block_rect = OP.block(block)
    bx0, bx1, by0, by1 = block_rect
    bcx, bcy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    cands = []
    for yaw in (0.0, 90.0):
        for ox in (-1600.0, -800.0, 0.0, 800.0, 1600.0):
            for oy in (-2600.0, -1300.0, 0.0, 1300.0, 2600.0):
                cands.append((bcx + ox, bcy + oy, yaw))
    random.Random(OP.seed("pwcsx-" + block)).shuffle(cands)
    reasons = {}
    for (cx, cy, yaw) in cands[:CANDIDATES_PER_BLOCK]:
        ok, reason, info = try_candidate(clear, block_rect, cx, cy, yaw)
        if not ok:
            reasons[reason] = reasons.get(reason, 0) + 1
            continue
        datum, foot_z, west_z = info
        local = Batch()
        snap = dict(COUNT)
        try:
            build_street(local, cx, cy, datum, foot_z, yaw, west_z, lane_name)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log("street FAILED on %s (%s), nothing from it kept: %s\n%s"
                % (block, district, e, traceback.format_exc()[-1200:]))
            return None
        clear.claim(*site_rect(cx, cy, yaw), foot_z, datum + CLEAR_H)
        b.merge(local)
        log("built %s on %s (%s) at (%.0f, %.0f, pad %.0f, yaw %.0f)"
            % (lane_name, block, district, cx, cy, datum + PAD_TOP, yaw))
        return (cx, cy)
    summary = ", ".join("%s x%d" % (k, v) for k, v in sorted(reasons.items(), key=lambda kv: -kv[1]))
    log("skip %s (%s): no lane fitted (%s)" % (block, district, summary or "no candidates"))
    return None


# ------------------------------------------------------------------ run
def run():
    make_materials()  # before anything is destroyed: a material failure stops the run
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed %d old %s* actors (no other actor touched)" % (len(gone), P))

    clear = CC.Clearance(own_prefix=P, log=log)
    b = Batch()
    built = None
    for district in DISTRICT_ORDER:
        if built is not None:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log("skip district %s: %s" % (district, e))
            continue
        for n, block in enumerate(sorted(blocks, key=OP.seed)):
            if n >= MAX_BLOCKS_PER_DISTRICT:
                break
            at = try_block(b, clear, block, district, LANE_NAME)
            if at is not None:
                built = (district, block, at)
                break
        log("%s: %s" % (district, "built on %s" % built[1] if built and built[0] == district else "nothing fitted"))
    b.flush()
    if built is None:
        log("no lane built: every district scanned was full, wet, steep or kept out")
    else:
        log("lane built in %s on %s at (%.0f, %.0f)" % (built[0], built[1], built[2][0], built[2][1]))
    log("placed: " + (", ".join("%s %d" % (k, v) for k, v in sorted(COUNT.items())) or "nothing"))
    log("spots not clear: %d" % clear.skipped)


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG))
except Exception:  # noqa: BLE001
    pass
