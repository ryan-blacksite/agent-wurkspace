"""par_dessert_bars_promenade_v2: Dessert bars on the promenade (job 1075 of the office swarm).

SWARM.md job row 1075, word for word:
"| 1075 | `par_dessert_bars_promenade_v2` | Dessert bars (requeued): glass-front patisserie bars
with counter stools and promenade tables | `pdbp2x_` | `City/Paradise/DessertBarsPromenade2` |  | open |"

Governing text (unreal/Jobs/RULES.md + SWARM.md, the parts that bind this job): additions only,
never replace/move/hide/delete anything already built; the only actors destroyed are this job's own
`pdbp2x_` prefix at the start of the run, then build again (re-running gives the same result); every
spot checked with Scripts/city_clear.py (`Clearance.is_clear` before building, `claim` after) and
stood on `clear.ground(x, y)`, skipped and logged when blocked, steep or off street level; actors in
this job's folder `City/Paradise/DessertBarsPromenade2`; own materials made in that folder, shared
materials never edited; no save, delete-directory or shell calls; keep out of the tower and the
office (`/Game/Tower`, `/Game/Lobby`, ...); invented names only, no people, no real brands.

Where: the Paseo promenade (`city_plan.PASEO_WALK`, x -7330..-5330, the 20 m pedestrian walk
between the carriageway and the storefront podium whose building line is x -7330). Each bar sits
against that building line, glass front facing east (+x) across the walk, counter stools on the
walk side of the counter, and small promenade tables further east. Candidate centres are scanned
from the Axis crossing (y 0) outward, inside the promenade-side block rows of `city_plan.ROWS`
(S1, N1, S2, N2, S3), so no bar lands in a cross street; `city_clear` still has the final say on
every spot, so anything the street-life and storefront jobs already built there wins and the bar
is skipped and logged.

What it builds (label prefix pdbp2x_, folder City/Paradise/DessertBarsPromenade2, engine shapes
only, instanced one ISM actor per part across all bars, own flat materials, nothing hidden,
nothing removed except its own prefix) - up to six dessert bars, each:
  - a stepped stone pad on the walk (base course + paver field, top 8 cm over the highest
    traced ground sample, skirted below the lowest);
  - a shallow patisserie frontage: cream back wall and side piers, a dark-green fascia board
    with the bar's invented name lit on it and a brass trim line, a flat roof slab with a cream
    cornice;
  - a glass front (warm translucent glass in black mullions with a brass display rail): a
    marble-topped display counter below it with two rows of little cakes (pink, cream, mint,
    chocolate) on plates behind the glass, and a lit interior behind - back counter, a shelf
    of jars and bottles, three pendant bulbs;
  - a striped awning (cream with pink, teal or gold stripes, cycling per bar) on two posts over
    the counter stools, brass hem bar and a festoon row under its east edge;
  - five counter stools along the counter on the walk side, facing the glass (velvet seats,
    alternating deep green and burgundy, brass-foot pedestals, low backrests);
  - three round marble promenade tables east of the stools, each with two bistro chairs pulled
    up on its north and south sides facing the table, cups and a tiny vase on top;
  - stone planters with shrubs and flowers at the pad's east corners, an A-frame menu stand
    facing the promenade, brass-topped bollards, and one warm shadowless point light under
    the awning.
Lights cast no shadows (Map Check). Repeated parts are instanced.

Run in the live editor (PC session only, after city_grid / street_storefronts / street_life):
    py "Scripts/par_dessert_bars_promenade_v2.py"
Log: par_dessert_bars_promenade_v2.txt next to this script. Safe to re-run: it destroys every
pdbp2x_ actor first (after its own materials are made, so a material failure leaves the old
build intact) and then rebuilds the same bars.
Model: Muse Ember 1.1
"""
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402

P = "pdbp2x_"
FOLDER = "City/Paradise/DessertBarsPromenade2"
GAME = "/Game/City/Paradise/DessertBarsPromenade2"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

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

BAR_NAMES = ["OPAL PATISSERIE", "THE VELVET CRUMB", "SUCRE PROMENADE", "MIEL & MUSE",
             "THE SUGAR ALCOVE", "PINK GALETTE", "MAISON PRALINE", "THE GILDED FIG"]
AWN_PARTS = ["awn_pink", "awn_teal", "awn_gold"]   # cream + this colour, cycling per bar
CAKE_PARTS = ["cake_pink", "cake_cream", "cake_mint", "cake_choc"]

MAX_BARS = 6
MAX_LIGHTS = 6
MIN_SPACING = 2700.0        # centre-to-centre along the promenade (pad is 1100 long)
ROW_ORDER = ["S1", "N1", "S2", "N2", "S3"]   # promenade-side block rows, axis rows first
SCAN_STEP = 900.0
ROW_INSET = 800.0           # keep the whole 1100 pad inside its block row
BAR_X = -7000.0             # bar reference x: counter line; pad runs BAR_X-280 .. BAR_X+720
PAD_TOP = 8.0               # pad field top, cm over the highest traced ground sample
MAX_SPREAD = 50.0           # ground samples under one pad must agree within this
STREET_Z0, STREET_Z1 = -4100.0, -3400.0   # promenade is at street level (-3800 + slab)
CLEAR_H = 360.0             # clearance/claim height above the datum (roof top is 338)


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
    """This job's own materials. Runs before anything is destroyed, so a failure here stops the
    run with the old pdbp2x_ build intact."""
    defs = {
        "cream": ((0.92, 0.88, 0.80), 0.80, 0.0, 0.0, None),
        "cream_awning": ((0.94, 0.91, 0.84), 0.85, 0.0, 0.0, None),
        "stone": ((0.76, 0.73, 0.68), 0.85, 0.0, 0.0, None),
        "pave": ((0.68, 0.66, 0.61), 0.90, 0.0, 0.0, None),
        "marble": ((0.95, 0.94, 0.91), 0.35, 0.0, 0.0, None),
        "deepgreen": ((0.07, 0.23, 0.19), 0.55, 0.05, 0.0, None),
        "velvet_green": ((0.10, 0.30, 0.24), 0.95, 0.0, 0.0, None),
        "velvet_wine": ((0.40, 0.11, 0.17), 0.95, 0.0, 0.0, None),
        "blush": ((0.90, 0.66, 0.64), 0.80, 0.0, 0.0, None),
        "awning_pink": ((0.82, 0.38, 0.46), 0.85, 0.0, 0.0, None),
        "awning_teal": ((0.12, 0.38, 0.40), 0.85, 0.0, 0.0, None),
        "awning_gold": ((0.78, 0.56, 0.22), 0.85, 0.0, 0.0, None),
        "blackmetal": ((0.08, 0.08, 0.09), 0.45, 0.80, 0.0, None),
        "brass": ((0.72, 0.53, 0.25), 0.35, 0.90, 0.0, None),
        "glass": ((0.92, 0.78, 0.58), 0.15, 0.0, 0.35, 0.22),
        "bulb": ((1.00, 0.72, 0.42), 0.40, 0.0, 2.2, None),
        "cake_pink": ((0.93, 0.62, 0.68), 0.60, 0.0, 0.0, None),
        "cake_cream": ((0.96, 0.90, 0.78), 0.60, 0.0, 0.0, None),
        "cake_mint": ((0.62, 0.85, 0.72), 0.60, 0.0, 0.0, None),
        "cake_choc": ((0.30, 0.19, 0.13), 0.55, 0.0, 0.0, None),
        "cherry": ((0.62, 0.08, 0.12), 0.35, 0.0, 0.0, None),
        "timber": ((0.76, 0.62, 0.42), 0.80, 0.0, 0.0, None),
        "leaf": ((0.16, 0.34, 0.16), 0.90, 0.0, 0.0, None),
        "soil": ((0.24, 0.20, 0.16), 0.95, 0.0, 0.0, None),
        "flower_w": ((0.95, 0.93, 0.86), 0.70, 0.0, 0.0, None),
        "flower_y": ((0.92, 0.76, 0.30), 0.70, 0.0, 0.0, None),
        "cane": ((0.86, 0.80, 0.68), 0.85, 0.0, 0.0, None),
    }
    for key, (rgb, rough, metal, emit, opacity) in defs.items():
        M[key] = make_mat("M_Pdbp2x_" + key.title().replace("_", ""), rgb, rough, metal, emit, opacity)
    PARTS.update({
        "pad_base": (CUBE, "stone"),
        "pad_field": (CUBE, "pave"),
        "back_wall": (CUBE, "cream"),
        "side_pier": (CUBE, "cream"),
        "pier_cap": (CUBE, "stone"),
        "roof_slab": (CUBE, "deepgreen"),
        "cornice": (CUBE, "cream"),
        "fascia": (CUBE, "deepgreen"),
        "fascia_trim": (CUBE, "brass"),
        "glass_front": (CUBE, "glass"),
        "mullion": (CUBE, "blackmetal"),
        "display_rail": (CUBE, "brass"),
        "counter_body": (CUBE, "cream"),
        "counter_panel": (CUBE, "blush"),
        "counter_top": (CUBE, "marble"),
        "foot_rail": (CYL, "brass"),
        "plate": (CYL, "marble"),
        "cake_pink": (CYL, "cake_pink"),
        "cake_cream": (CYL, "cake_cream"),
        "cake_mint": (CYL, "cake_mint"),
        "cake_choc": (CYL, "cake_choc"),
        "cherry": (SPHERE, "cherry"),
        "back_counter": (CUBE, "cream"),
        "back_top": (CUBE, "timber"),
        "shelf": (CUBE, "timber"),
        "jar_pink": (CYL, "cake_pink"),
        "jar_cream": (CYL, "cake_cream"),
        "jar_mint": (CYL, "cake_mint"),
        "bottle": (CYL, "glass"),
        "pendant_rod": (CYL, "blackmetal"),
        "pendant_bulb": (SPHERE, "bulb"),
        "awn_cream": (CUBE, "cream_awning"),
        "awn_pink": (CUBE, "awning_pink"),
        "awn_teal": (CUBE, "awning_teal"),
        "awn_gold": (CUBE, "awning_gold"),
        "awn_post": (CYL, "blackmetal"),
        "awn_hem": (CYL, "brass"),
        "stool_base": (CYL, "blackmetal"),
        "stool_pole": (CYL, "brass"),
        "stool_seat_g": (CYL, "velvet_green"),
        "stool_seat_w": (CYL, "velvet_wine"),
        "stool_back_g": (CUBE, "velvet_green"),
        "stool_back_w": (CUBE, "velvet_wine"),
        "stool_post": (CYL, "blackmetal"),
        "table_foot": (CYL, "blackmetal"),
        "table_stem": (CYL, "blackmetal"),
        "table_top": (CYL, "marble"),
        "table_rim": (CYL, "brass"),
        "cup": (CYL, "cake_cream"),
        "saucer": (CYL, "marble"),
        "vase": (CYL, "awning_teal"),
        "chair_leg": (CYL, "blackmetal"),
        "chair_seat": (CYL, "cane"),
        "chair_post": (CYL, "blackmetal"),
        "chair_slat": (CUBE, "cane"),
        "chair_toprail": (CUBE, "cane"),
        "planter_box": (CUBE, "stone"),
        "planter_soil": (CUBE, "soil"),
        "shrub": (SPHERE, "leaf"),
        "flower_w": (SPHERE, "flower_w"),
        "flower_y": (SPHERE, "flower_y"),
        "menu_board": (CUBE, "deepgreen"),
        "menu_panel": (CUBE, "cream"),
        "menu_line": (CUBE, "blackmetal"),
        "menu_leg": (CUBE, "blackmetal"),
        "bollard": (CYL, "blackmetal"),
        "bollard_top": (SPHERE, "brass"),
    })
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
        _sds[0] = unreal.get_editor_subsystem(unreal.SubobjectDataSubsystem)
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


NO_SHADOW_WORDS = ("glass", "bulb", "bottle")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and point lights.
    flush() makes one ISM actor per part across all bars."""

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
        return n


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
    """A local offset (lx forward/east, ly left/north) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx east (toward the carriageway), ly north along the promenade, z up from
    oz (the highest traced promenade sample under the pad; the pad top is PAD_TOP over it)."""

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
        """A cylinder of a given length centred at zc (roll 90 = along local y)."""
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


# ------------------------------------------------------------------ pieces (all in a Frame, z from the frame)
def counter_stool(f, lx, ly, wine):
    """One backless-with-low-back counter stool on the pad, facing west (-lx) to the counter."""
    sf = f.sub(lx, ly, dz=PAD_TOP)
    seat = "stool_seat_w" if wine else "stool_seat_g"
    back = "stool_back_w" if wine else "stool_back_g"
    sf.cyl("stool_base", 0.0, 0.0, 0.0, 3.0, 17.0)
    sf.cyl("stool_pole", 0.0, 0.0, 3.0, 58.0, 2.6)
    sf.cyl(seat, 0.0, 0.0, 58.0, 66.0, 20.0)
    sf.cyl(seat, 0.0, 0.0, 66.0, 69.0, 18.0)
    for dy in (-14.0, 14.0):
        sf.cyl("stool_post", 18.0, dy, 62.0, 94.0, 1.4)
    sf.box(back, 18.0, 0.0, 84.0, 98.0, 3.5, 36.0)
    bump("counter stools")


def bistro_chair(f, lx, ly, yaw):
    """One bistro chair in subframe (lx, ly, yaw): faces local +lx, stands on the pad top."""
    cf = f.sub(lx, ly, yaw=yaw, dz=PAD_TOP)
    for dx in (-16.0, 16.0):
        for dy in (-16.0, 16.0):
            cf.cyl("chair_leg", dx, dy, 0.0, 44.0, 1.5)
    cf.cyl("chair_seat", 0.0, 0.0, 44.0, 48.0, 21.0, ry=19.0)
    for dy in (-17.0, 17.0):
        cf.cyl("chair_post", -19.0, dy, 46.0, 88.0, 1.7)
    for z0 in (58.0, 70.0, 82.0):
        cf.box("chair_slat", -19.0, 0.0, z0, z0 + 7.0, 3.4, 40.0)
    cf.box("chair_toprail", -19.0, 0.0, 86.0, 91.0, 4.0, 44.0)
    bump("promenade chairs")


def bistro_table(f, lx, ly):
    """One small round marble promenade table with two cups and chairs north and south of it."""
    tf = f.sub(lx, ly, dz=PAD_TOP)
    tf.cyl("table_foot", 0.0, 0.0, 0.0, 3.0, 21.0)
    tf.cyl("table_stem", 0.0, 0.0, 3.0, 66.0, 3.0)
    tf.cyl("table_rim", 0.0, 0.0, 66.0, 68.0, 36.5)
    tf.cyl("table_top", 0.0, 0.0, 68.0, 72.0, 36.0)
    for dy in (-13.0, 15.0):
        tf.cyl("saucer", -8.0, dy, 72.0, 72.8, 6.5)
        tf.cyl("cup", -8.0, dy, 72.8, 77.8, 3.8)
    tf.cyl("vase", 13.0, 5.0, 72.0, 79.0, 2.2)
    tf.ell("flower_y", 13.0, 5.0, 81.0, 3.6, 3.6, 3.6)
    bump("promenade tables")
    bistro_chair(f, lx, ly - 64.0, 90.0)    # south chair faces north to the table
    bistro_chair(f, lx, ly + 64.0, -90.0)   # north chair faces south to the table


def planter(f, lx, ly):
    """A stone planter on the pad top: soil bed, clipped shrubs, white and gold flowers."""
    pf = f.sub(lx, ly, dz=PAD_TOP)
    pf.box("planter_box", 0.0, 0.0, 0.0, 40.0, 38.0, 178.0)
    pf.box("planter_soil", 0.0, 0.0, 36.0, 42.0, 28.0, 164.0)
    for dy in (-54.0, 0.0, 54.0):
        pf.ell("shrub", 0.0, dy, 50.0, 15.0, 26.0, 14.0)
    for i, dy in enumerate((-68.0, -27.0, 27.0, 68.0)):
        pf.ell("flower_w" if i % 2 == 0 else "flower_y", -7.0 if i % 2 == 0 else 7.0, dy, 45.0, 5.5, 5.5, 3.6)
    bump("planters")


def menu_stand(f, lx, ly):
    """An A-frame menu stand facing the promenade (+lx): dark board, cream panel, menu lines."""
    mf = f.sub(lx, ly, dz=PAD_TOP)
    mf.boxc("menu_board", 10.0, 0.0, 42.0, 3.0, 58.0, 84.0, pitch=12.0)
    mf.boxc("menu_board", -14.0, 0.0, 42.0, 3.0, 58.0, 84.0, pitch=-14.0)
    mf.boxc("menu_leg", 0.0, -24.0, 2.0, 3.0, 3.0, 5.0)
    mf.boxc("menu_leg", 0.0, 24.0, 2.0, 3.0, 3.0, 5.0)
    pcx, pcz = 10.0 + 2.4 * math.cos(math.radians(12.0)), 42.0 + 2.4 * math.sin(math.radians(12.0))
    mf.boxc("menu_panel", pcx, 0.0, pcz, 1.2, 48.0, 68.0, pitch=12.0)
    for h in (-21.0, -7.0, 7.0, 21.0):
        lx2 = pcx + 1.2 * math.cos(math.radians(12.0)) - h * math.sin(math.radians(12.0))
        lz2 = pcz + 1.2 * math.sin(math.radians(12.0)) + h * math.cos(math.radians(12.0))
        mf.boxc("menu_line", lx2, 0.0, lz2, 0.8, 36.0, 2.0, pitch=12.0)
    bump("menu stands")


def dessert_bar(f, name, awn_part, skirt):
    """One glass-front patisserie bar in frame f (lx east across the walk, ly north along it,
    z from the highest promenade sample). skirt is how far the pad reaches below that datum."""
    # stepped stone pad: base course + paver field, field top at PAD_TOP
    f.box("pad_base", 220.0, 0.0, skirt, 4.0, 1000.0, 1100.0)
    f.box("pad_field", 220.0, 0.0, 2.0, PAD_TOP, 980.0, 1080.0)
    # shell: back wall, side piers with stone caps, roof slab + cornice, fascia with the name
    f.box("back_wall", -130.0, 0.0, PAD_TOP, 312.0, 18.0, 920.0)
    for ly in (-460.0, 460.0):
        f.box("side_pier", -10.0, ly, PAD_TOP, 312.0, 260.0, 18.0)
        f.box("pier_cap", -10.0, ly, 300.0, 314.0, 272.0, 26.0)
    f.box("roof_slab", -10.0, 0.0, 306.0, 330.0, 340.0, 980.0)
    f.box("cornice", -10.0, 0.0, 300.0, 308.0, 356.0, 996.0)
    f.box("fascia", 152.0, 0.0, 258.0, 304.0, 12.0, 940.0)
    f.box("fascia_trim", 152.0, 0.0, 252.0, 258.0, 14.0, 956.0)
    f.text("bar_sign", name, 162.0, 0.0, 281.0, 34.0, (255, 214, 160))
    # glass front: warm translucent panes in black mullions, brass rail over the display counter
    f.box("glass_front", 120.0, 0.0, 116.0, 252.0, 4.0, 884.0)
    for ly in (-442.0, -294.0, -147.0, 0.0, 147.0, 294.0, 442.0):
        f.box("mullion", 120.0, ly, 116.0, 252.0, 7.0, 7.0)
    f.box("mullion", 120.0, 0.0, 246.0, 252.0, 7.0, 888.0)
    f.boxc("display_rail", 120.0, 0.0, 168.0, 9.0, 890.0, 5.0)
    # display counter: cream body, blush panel inset on its east face, marble top, brass foot rail
    f.box("counter_body", 68.0, 0.0, PAD_TOP, 108.0, 104.0, 900.0)
    f.box("counter_panel", 118.0, 0.0, 26.0, 96.0, 5.0, 860.0)
    f.box("counter_top", 68.0, 0.0, 108.0, 116.0, 118.0, 930.0)
    f.rod("foot_rail", 142.0, 0.0, 30.0, 880.0, 2.2, roll=90.0)
    for ly in (-300.0, 0.0, 300.0):
        f.boxc("display_rail", 131.0, ly, 30.0, 26.0, 3.5, 3.5)
    # cakes behind the glass: two rows on plates on the marble top, cherries on some
    for row, lx in enumerate((52.0, 92.0)):
        for i, ly in enumerate((-380.0, -285.0, -190.0, -95.0, 0.0, 95.0, 190.0, 285.0, 380.0)):
            part = CAKE_PARTS[(i + row) % len(CAKE_PARTS)]
            tf = f.sub(lx, ly + (18.0 if row else -18.0), dz=116.0)
            tf.cyl("plate", 0.0, 0.0, 0.0, 1.6, 12.5)
            tf.cyl(part, 0.0, 0.0, 1.6, 11.6, 9.5)
            if (i + row) % 3 == 0:
                tf.ell("cherry", 0.0, 0.0, 13.0, 3.2, 3.2, 3.0)
    bump("display cakes", 18)
    # lit interior: back counter with timber top, jar shelf on the back wall, pendant bulbs
    f.box("back_counter", -88.0, 0.0, PAD_TOP, 96.0, 64.0, 880.0)
    f.box("back_top", -88.0, 0.0, 96.0, 103.0, 74.0, 900.0)
    f.box("shelf", -96.0, 0.0, 158.0, 164.0, 34.0, 840.0)
    jar_parts = ["jar_pink", "jar_cream", "jar_mint", "bottle"]
    for i, ly in enumerate((-360.0, -240.0, -120.0, 0.0, 120.0, 240.0, 360.0)):
        f.cyl(jar_parts[i % len(jar_parts)], -96.0, ly, 164.0, 192.0, 9.0)
    for ly in (-210.0, 0.0, 210.0):
        f.cyl("bottle", -88.0, ly, 103.0, 131.0, 6.0)
    for ly in (-300.0, 0.0, 300.0):
        f.cyl("pendant_rod", 30.0, ly, 252.0, 304.0, 0.9)
        f.ell("pendant_bulb", 30.0, ly, 246.0, 6.0, 6.0, 8.0)
    bump("pendant bulbs", 3)
    # striped awning over the stools: cream + colour stripes sloping down east, posts, hem, festoons
    for i in range(9):
        part = "awn_cream" if i % 2 == 0 else awn_part
        f.boxc(part, 228.0, -410.0 + 102.5 * i, 248.0, 168.0, 102.5, 2.6, pitch=-11.0)
    for ly in (-430.0, 430.0):
        f.cyl("awn_post", 292.0, ly, PAD_TOP, 234.0, 2.0)
        f.cyl("awn_post", 292.0, ly, PAD_TOP, PAD_TOP + 4.0, 5.0)
    f.rod("awn_hem", 306.0, 0.0, 233.0, 910.0, 1.1, roll=90.0)
    for i in range(9):
        ly = -410.0 + 102.5 * i
        f.cyl("pendant_rod", 300.0, ly, 214.0, 231.0, 0.5)
        f.ell("pendant_bulb", 300.0, ly, 209.0, 3.4, 3.4, 4.5)
    bump("festoon bulbs", 9)
    # five counter stools along the counter, facing the glass
    for i, ly in enumerate((-340.0, -170.0, 0.0, 170.0, 340.0)):
        counter_stool(f, 185.0, ly, wine=(i % 2 == 1))
    # three promenade tables with chairs, planters, menu stand, bollards
    for ly in (-300.0, 0.0, 300.0):
        bistro_table(f, 470.0, ly)
    planter(f, 640.0, -430.0)
    planter(f, 640.0, 430.0)
    menu_stand(f, 690.0, 0.0)
    for ly in (-520.0, 520.0):
        f.cyl("bollard", 700.0, ly, PAD_TOP, PAD_TOP + 62.0, 7.0)
        f.ell("bollard_top", 700.0, ly, PAD_TOP + 65.0, 5.0, 5.0, 4.0)
    f.light("bar", 180.0, 0.0, 215.0, 260.0, 650.0)
    bump("dessert bars")
    bump("awnings")


def build_module(B, fn, what):
    """Build one bar into a sub-batch and merge it only if it queued cleanly; a builder error
    loses that bar (logged), never the run. Returns True when merged."""
    sub = Batch()
    snap = dict(COUNT)
    try:
        fn(sub)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log("FAILED %s: %s\n%s" % (what, e, traceback.format_exc()[-1200:]))
        return False
    B.merge(sub)
    return True


# ------------------------------------------------------------------ run
def candidate_centres():
    """Promenade centre ys to try: inside each block row, nearest the Axis crossing first."""
    out = []
    for row in ROW_ORDER:
        lo, hi = CP.ROWS[row]
        y = lo + ROW_INSET
        while y <= hi - ROW_INSET:
            out.append(y)
            y += SCAN_STEP
    out.sort(key=lambda v: (abs(v), v))
    return out


def run():
    make_materials()  # before anything is destroyed: a material failure stops the run
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed %d old %s* actors (no other actor touched)" % (len(gone), P))

    clear = CC.Clearance(own_prefix=P, log=log)
    B = Batch()
    placed = []     # (oy, name)
    skipped_ground = 0
    for oy in candidate_centres():
        if len(placed) >= MAX_BARS:
            break
        if any(abs(oy - py) < MIN_SPACING for py, _ in placed):
            continue
        pts = [(BAR_X + lx, oy + ly) for lx in (-260.0, 100.0, 650.0) for ly in (-480.0, 0.0, 480.0)]
        zs = []
        ok = True
        for (x, y) in pts:
            g = clear.ground(x, y)
            if g is None or not (STREET_Z0 < g < STREET_Z1):
                ok = False
                break
            zs.append(g)
        if not ok or max(zs) - min(zs) > MAX_SPREAD:
            skipped_ground += 1
            continue
        oz = max(zs)
        skirt = (min(zs) - oz) - 12.0
        x0, x1 = BAR_X - 280.0, BAR_X + 720.0
        y0, y1 = oy - 560.0, oy + 560.0
        name = BAR_NAMES[len(placed) % len(BAR_NAMES)]
        awn_part = AWN_PARTS[len(placed) % len(AWN_PARTS)]
        what = "dessert bar %s (centre y %.0f)" % (name, oy)
        if not clear.is_clear(x0, x1, y0, y1, oz + 2.0, oz + CLEAR_H, margin=30.0, what=what):
            continue
        if build_module(B, lambda sub, ozv=oz, oyv=oy, nm=name, aw=awn_part, sk=skirt:
                        dessert_bar(Frame(sub, BAR_X, oyv, ozv), nm, aw, sk), what):
            clear.claim(x0, x1, y0, y1, oz + 2.0, oz + CLEAR_H)
            placed.append((oy, name))
            log("dessert bar %s at (%.0f, %.0f), ground datum %.1f" % (name, BAR_X, oy, oz))
    log("skipped %d candidate centres with no flat promenade-level ground under them" % skipped_ground)
    log("clearance rejected %d candidate spot(s)" % clear.skipped)
    B.flush()
    log("placed %d dessert bar(s): %s" % (len(placed), ", ".join(n for _, n in placed) or "none"))
    log("placed pieces: " + (", ".join("%s %d" % (k, v) for k, v in sorted(COUNT.items())) or "nothing"))


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG))
except Exception:  # noqa: BLE001
    pass
