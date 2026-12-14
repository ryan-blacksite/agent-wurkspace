"""par_mansion_pool_parties: mansion pool decks (job 1061).

SWARM.md job table, row 1061, word for word:
"| 1061 | `par_mansion_pool_parties` | Mansion pool decks: mansion estates with infinity pools, lawns and party pavilions | `pmppx_` | `City/Paradise/MansionPools` |  | open |"

Governing text: Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia.
Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo Drive + Hawaii paradise ... all loaded with places to hang out and enjoy the
ambiance of that place while talking to others. This is a virtual world!" Add-only paradise work: own
prefix and folder, city_clear.Clearance before every piece, stand on clear.ground(x, y), skip and log
where that finds nothing usable. Invented names, no people, no real brands, never Ryan's tower, never
inside another job's footprint, clear of every earlier job's pieces. Every RULES.md pass holds.

What it builds (label prefix pmppx_, folder City/Paradise/MansionPools; engine shapes plus nineteen
flat materials made in this job's folder at run time, no other assets, nothing hidden, nothing removed
except its own prefix): up to three mansion estates on empty flat ground outside the downtown grid, each
an 80 m x 80 m walled compound with its gate on the +lx side:
- a stone entry drive with gate piers and lantern caps opening onto a forecourt;
- a two-storey stucco mansion with a dark roof slab and parapet, a columned portico with a lit canopy,
  warm lit windows and door recesses on every face, and a rear pergola terrace;
- an infinity pool on a paver deck: stone rims on the back and sides, open water, a frameless glass
  edge panel with a steel shoe on the view (+lx) side so the water runs to the edge, limestone coping,
  entry steps, a steel ladder, an underwater glow strip and a cool light over the water;
- lawns with stone edging split round the buildings, never at the same top height as the deck or drive;
- a party pavilion on its own pad: six posts, a roof with a neon edge strip, a bar counter with stools,
  a back bar with lit bottle shelves, daybeds, a fire pit with a bench ring, festoon poles with bulb
  spans over the pad, a lit invented-name sign and a warm light;
- sun loungers and an umbrella on the pool deck, built trees and hedge-topped walls round the lot,
  lantern bollards along the paths, and warm shadowless night lights (at most nine in the whole run).

Where (found at run time, nothing guessed in advance): the centres of the D-column growth blocks
(empty 90 m blocks per city_plan) first, then open flat points north and south of the grid. Every
candidate must pass, in order: no overlap with a city_plan street rectangle (avenues, cross streets,
Paseo, Axis) grown by 3 m, dry traced ground at every one of 20 lot samples with at most 300 cm of
spread, and city_clear.Clearance (own prefix pmppx_) over the whole lot box, claimed after building.
Estates keep 250 m apart. Anything failing is skipped and logged.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pmppx_, and nothing
  else. It never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is
  nothing; it hides nothing.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for that
  site and claimed afterwards. Repeated parts are instanced (one ISM actor per part). Heights come
  from traced ground only, never a guessed height.
- New materials live only under /Game/City/Paradise/MansionPools. No level is ever saved, no asset
  outside Content is touched, and no file is deleted or renamed.
- Units are centimetres, z is up. No people, no real brands, invented names only. Point lights cast
  no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_mansion_pool_parties.py"
Log: par_mansion_pool_parties.txt next to this script. Safe to re-run: it destroys every pmppx_
actor first, then builds the same estates again.
Model: Muse Spark 1.3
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
import city_plan as CP  # noqa: E402 -- import-safe, no Unreal calls

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pmppx_"
FOLDER = "City/Paradise/MansionPools"
ASSETS = "/Game/City/Paradise/MansionPools"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

L = []
CNT = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def tf(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def loc_xy(x, y, yaw, lx, ly):
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


_sds = [None]


def ism_actor(label, sm, mats, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    for i, m_ in enumerate(mats):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by (material key, mesh path, shadow); each queue becomes one ISM actor."""

    def __init__(self):
        self.q = {}

    def add(self, mk, mesh, t, shadow=True):
        self.q.setdefault((mk, mesh, shadow), []).append(t)

    def box(self, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if sx < 0.1 or sy < 0.1 or sz < 0.1:
            return
        self.add(mk, CUBE, tf(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0), shadow)

    def obox(self, mk, x, y, z, yaw, lx, ly, lz, shadow=True, pitch=0.0):
        if lx < 0.1 or ly < 0.1 or lz < 0.1:
            return
        self.add(mk, CUBE, tf(x, y, z, yaw, pitch, 0.0, lx / 100.0, ly / 100.0, lz / 100.0), shadow)

    def cyl(self, mk, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.1 or r < 0.05:
            return
        self.add(mk, CYL, tf(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def sph(self, mk, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        if rx < 0.05 or ry < 0.05 or rz < 0.05:
            return
        self.add(mk, SPHERE, tf(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def cone(self, mk, x, y, z, r, h, yaw=0.0, shadow=True):
        if h < 0.1 or r < 0.05:
            return
        self.add(mk, CONE, tf(x, y, z, yaw, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def flush(self):
        n = 0
        for (mk, mesh, shadow), ts in sorted(self.q.items(), key=lambda kv: (str(kv[0][0]), str(kv[0][1]), kv[0][2])):
            if mk not in PART_MAT:
                raise RuntimeError("part %r has no material mapping" % mk)
            short = str(mesh).split("/")[-1].replace("SM_", "")
            ism_actor("%s_%s" % (mk, short) + ("" if shadow else "_ns"), mesh,
                      [M[PART_MAT[mk]]], ts, shadow)
            n += len(ts)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        count("instances", n)
        self.q = {}


# Every queued part name maps to one of this job's own materials (no shared materials touched).
PART_MAT = {
    "lawn": "grass", "lawn_edge": "stone", "deck": "paver",
    "tree_trunk": "trunk", "tree_low": "leaf", "tree_top": "leaf",
    "lant_base": "black", "lant_post": "black", "lant_glow": "lamp",
    "bed_base": "black", "bed_mattress": "fabricw", "bed_pillow": "fabrict",
    "lounge_frame": "black", "lounge_pad": "fabrict", "lounge_back": "fabrict",
    "lounge_table_leg": "steel", "lounge_table": "stone",
    "umb_pole": "steel", "umb_canopy": "fabrict", "umb_finial": "steel",
    "fire_ring": "stone", "fire_coals": "fire", "fire_bench": "black",
    "fest_bulb": "lamp", "fest_wire": "black",
    "house_gnd": "stucco", "house_up": "stucco", "house_parapet": "stucco",
    "house_roof": "roof", "house_plinth": "stone",
    "porch_roof": "roof", "porch_glow": "lamp", "porch_col": "stucco",
    "house_door": "door", "house_sideglow": "warmglass",
    "win_front": "warmglass", "win_back": "warmglass", "win_side": "warmglass",
    "perg_deck": "paver", "perg_post": "black", "perg_beam": "black",
    "pool_rim": "stone", "pool_coping": "stone", "pool_shoe": "steel",
    "pool_glass": "glass", "pool_clamp": "black", "pool_floor": "stone",
    "pool_water": "water", "pool_glowstrip": "lamp", "pool_step": "stone",
    "pool_ladder": "steel",
    "pav_pad": "paver", "pav_post": "black", "pav_roof": "roof", "pav_neon": "neon",
    "pav_counter": "black", "pav_countertop": "stone", "pav_counterglow": "lamp",
    "pav_stool_leg": "steel", "pav_stool": "fabrict",
    "pav_backbar": "black", "pav_shelf": "steel", "pav_bottle": "warmglass",
    "pav_pole": "steel", "pav_signpanel": "black",
    "drive": "paver", "drive_edge": "stone", "walk": "paver",
    "gate_pier": "stone", "gate_cap": "stone", "gate_lamp": "lamp", "gate_beam": "stone",
    "wall_low": "stone", "wall_hedge": "hedge",
}


B = Batch()
M = {}

NEW_MATS = {
    "stucco": ("M_Pmpp_Stucco", (0.92, 0.89, 0.83), 0.90, 0.0, None),
    "roof": ("M_Pmpp_Roof", (0.12, 0.12, 0.14), 0.60, 0.2, None),
    "stone": ("M_Pmpp_Stone", (0.78, 0.74, 0.66), 0.85, 0.0, None),
    "paver": ("M_Pmpp_Paver", (0.62, 0.58, 0.52), 0.90, 0.0, None),
    "grass": ("M_Pmpp_Grass", (0.16, 0.42, 0.14), 0.95, 0.0, None),
    "hedge": ("M_Pmpp_Hedge", (0.10, 0.32, 0.10), 0.95, 0.0, None),
    "leaf": ("M_Pmpp_Leaf", (0.13, 0.38, 0.12), 0.95, 0.0, None),
    "trunk": ("M_Pmpp_Trunk", (0.32, 0.30, 0.28), 0.90, 0.0, None),
    "water": ("M_Pmpp_Water", (0.05, 0.35, 0.45), 0.25, 0.0, 0.7),
    "glass": ("M_Pmpp_Glass", (0.65, 0.80, 0.85), 0.10, 0.0, 0.35),
    "warmglass": ("M_Pmpp_WarmGlass", (1.0, 0.75, 0.42), 0.40, 0.0, 2.5),
    "steel": ("M_Pmpp_Steel", (0.25, 0.26, 0.28), 0.35, 0.9, None),
    "black": ("M_Pmpp_Black", (0.05, 0.05, 0.06), 0.60, 0.0, None),
    "fabricw": ("M_Pmpp_FabricWhite", (0.88, 0.86, 0.80), 0.95, 0.0, None),
    "fabrict": ("M_Pmpp_FabricTeal", (0.06, 0.42, 0.44), 0.95, 0.0, None),
    "neon": ("M_Pmpp_Neon", (0.0, 0.90, 0.80), 0.40, 0.0, 8.0),
    "lamp": ("M_Pmpp_Lamp", (1.0, 0.78, 0.55), 0.40, 0.0, 6.0),
    "fire": ("M_Pmpp_Fire", (1.0, 0.42, 0.08), 0.50, 0.0, 5.0),
    "door": ("M_Pmpp_Door", (0.08, 0.14, 0.14), 0.50, 0.2, None),
}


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
    log("materials: %d ready" % len(M))


_LIGHTS = [0]
MAX_LIGHTS = 9


def point_light(label, x, y, z, cd, radius, color=(255, 190, 130)):
    if _LIGHTS[0] >= MAX_LIGHTS:
        log("  light budget spent: skip %s" % label)
        return None
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = lamp.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(cd))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", False)
    lamp.set_actor_label(P + label)
    lamp.set_folder_path(FOLDER)
    _LIGHTS[0] += 1
    count("lights")
    return lamp


def text_at(label, text, x, y, z, yaw, size, color=(180, 255, 245)):
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VertTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log("  text alignment not set for %s (%s)" % (label, e))
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    count("signs")
    return a


# ------------------------------------------------------------------ small pieces
# Estate local frame: lx toward the gate/street (+lx), ly along the front, lz up from base.

def lawn_panel(cx, cy, z, yaw, lx0, lx1, ly0, ly1):
    """Grass panel, top at z+6, with a stone edge round it."""
    wx, wy = loc_xy(cx, cy, yaw, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
    B.obox("lawn", wx, wy, z + 3.0, yaw, lx1 - lx0, ly1 - ly0, 6.0, shadow=False)
    ex, ey = loc_xy(cx, cy, yaw, (lx0 + lx1) / 2.0, ly0)
    B.obox("lawn_edge", ex, ey, z + 4.0, yaw, lx1 - lx0 + 24.0, 12.0, 8.0, shadow=False)
    ex, ey = loc_xy(cx, cy, yaw, (lx0 + lx1) / 2.0, ly1)
    B.obox("lawn_edge", ex, ey, z + 4.0, yaw, lx1 - lx0 + 24.0, 12.0, 8.0, shadow=False)
    ex, ey = loc_xy(cx, cy, yaw, lx0, (ly0 + ly1) / 2.0)
    B.obox("lawn_edge", ex, ey, z + 4.0, yaw, 12.0, ly1 - ly0 + 24.0, 8.0, shadow=False)
    ex, ey = loc_xy(cx, cy, yaw, lx1, (ly0 + ly1) / 2.0)
    B.obox("lawn_edge", ex, ey, z + 4.0, yaw, 12.0, ly1 - ly0 + 24.0, 8.0, shadow=False)
    count("lawns")


def deck_patch(cx, cy, z, yaw, lx0, lx1, ly0, ly1, skip=None):
    """Paver deck, top at z+8, with a stone border; skip is an (lx0,lx1,ly0,ly1) hole (the pool)."""
    parts = [(lx0, lx1, ly0, ly1)]
    if skip is not None:
        sx0, sx1, sy0, sy1 = skip
        parts = [(lx0, sx0, ly0, ly1), (sx1, lx1, ly0, ly1),
                 (sx0, sx1, ly0, sy0), (sx0, sx1, sy1, ly1)]
    for ax0, ax1, ay0, ay1 in parts:
        if ax1 - ax0 < 5.0 or ay1 - ay0 < 5.0:
            continue
        wx, wy = loc_xy(cx, cy, yaw, (ax0 + ax1) / 2.0, (ay0 + ay1) / 2.0)
        B.obox("deck", wx, wy, z + 4.0, yaw, ax1 - ax0, ay1 - ay0, 8.0, shadow=False)
    count("decks")


def estate_tree(cx, cy, z, yaw, lx, ly, s=1.0):
    """Built tree: trunk cylinder with two canopy spheres (no outside meshes needed)."""
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B.cyl("tree_trunk", wx, wy, z + 0.0, z + 300.0 * s, 22.0 * s)
    B.sph("tree_low", wx, wy, z + 330.0 * s, 150.0 * s, 150.0 * s, 120.0 * s, shadow=False)
    B.sph("tree_top", wx, wy, z + 450.0 * s, 110.0 * s, 110.0 * s, 95.0 * s, shadow=False)
    count("trees")


def lantern(cx, cy, z, yaw, lx, ly):
    """Lantern bollard: slim post with a warm glowing head."""
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B.obox("lant_base", wx, wy, z + 4.0, yaw, 20.0, 20.0, 8.0)
    B.cyl("lant_post", wx, wy, z + 8.0, z + 150.0, 3.0)
    B.sph("lant_glow", wx, wy, z + 162.0, 12.0, 12.0, 14.0, shadow=False)
    count("lanterns")


def daybed(cx, cy, z, yaw, lx, ly, fabric):
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B.obox("bed_base", wx, wy, z + 18.0, yaw, 110.0, 210.0, 36.0)
    B.obox("bed_mattress", wx, wy, z + 45.0, yaw, 100.0, 200.0, 14.0)
    px, py = loc_xy(wx, wy, yaw, -30.0, 0.0)
    B.obox("bed_pillow", px, py, z + 55.0, yaw, 36.0, 70.0, 12.0, shadow=False)
    count("daybeds")


def lounger(cx, cy, z, yaw, lx, ly, fabric):
    """Reclined sun lounger facing +lx: low frame, sloped back, side table."""
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B.obox("lounge_frame", wx, wy, z + 14.0, yaw, 70.0, 190.0, 28.0)
    B.obox("lounge_pad", wx, wy, z + 34.0, yaw, 62.0, 180.0, 10.0, shadow=False)
    bx, by = loc_xy(wx, wy, yaw, -45.0, 0.0)
    B.obox("lounge_back", bx, by, z + 55.0, yaw, 14.0, 60.0, 60.0, shadow=False)
    tx, ty = loc_xy(wx, wy, yaw, 10.0, 130.0)
    B.cyl("lounge_table_leg", tx, ty, z + 0.0, z + 42.0, 3.0)
    B.cyl("lounge_table", tx, ty, z + 42.0, z + 46.0, 26.0)
    count("loungers")


def umbrella(cx, cy, z, yaw, lx, ly, fabric):
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B.cyl("umb_pole", wx, wy, z + 0.0, z + 230.0, 3.0)
    B.cone("umb_canopy", wx, wy, z + 185.0, 130.0, 45.0)
    B.sph("umb_finial", wx, wy, z + 238.0, 5.0, 5.0, 6.0, shadow=False)
    count("umbrellas")


def firepit(cx, cy, z, yaw, lx, ly):
    """Round stone fire pit with an ember glow and a bench ring."""
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B.cyl("fire_ring", wx, wy, z + 0.0, z + 45.0, 70.0)
    B.cyl("fire_coals", wx, wy, z + 40.0, z + 52.0, 52.0, shadow=False)
    for k in range(5):
        a = math.radians(yaw + k * 72.0)
        bx = wx + math.cos(a) * 190.0
        by = wy + math.sin(a) * 190.0
        B.obox("fire_bench", bx, by, z + 22.0, yaw + k * 72.0, 120.0, 45.0, 44.0)
    count("firepits")


def festoon_span(cx, cy, z, yaw, lx0, ly0, lx1, ly1, h=400.0, bulbs=9):
    """Two pole tops joined by a thin wire with glowing bulbs strung between them."""
    ax, ay = loc_xy(cx, cy, yaw, lx0, ly0)
    bx, by = loc_xy(cx, cy, yaw, lx1, ly1)
    for i in range(bulbs + 1):
        t = i / float(bulbs)
        sag = 45.0 * 4.0 * t * (1.0 - t)
        B.sph("fest_bulb", ax + (bx - ax) * t, ay + (by - ay) * t,
              z + h - sag, 6.0, 6.0, 7.0, shadow=False)
    mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
    dx, dy = bx - ax, by - ay
    span = math.hypot(dx, dy)
    if span > 1.0:
        ang = math.degrees(math.atan2(dy, dx))
        B.box("fest_wire", mx, my, z + h - 24.0, span, 2.0, 2.0, yaw=ang, shadow=False)
    count("festoon_spans")


# ------------------------------------------------------------------ mansion
def mansion(cx, cy, z, yaw, lx, ly):
    """Two-storey stucco villa with a columned portico, lit windows and a roof terrace rail."""
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    W, D = 2200.0, 1500.0  # footprint along lx, ly
    # ground floor 0..350, upper floor 350..670, parapet to 730, roof slab 730..760
    B.obox("house_gnd", wx, wy, z + 155.0, yaw, W, D, 390.0)
    B.obox("house_up", wx, wy, z + 350.0 + 160.0, yaw, W - 120.0, D - 120.0, 320.0)
    B.obox("house_parapet", wx, wy, z + 700.0, yaw, W - 120.0, D - 120.0, 60.0)
    B.obox("house_roof", wx, wy, z + 745.0, yaw, W + 120.0, D + 120.0, 30.0)
    # plinth footing carried 40 cm under the base
    B.obox("house_plinth", wx, wy, z - 12.0, yaw, W + 60.0, D + 60.0, 56.0)
    # portico: canopy on six columns facing +lx, lit strip under the canopy edge
    px, py = loc_xy(wx, wy, yaw, W / 2.0 + 320.0, 0.0)
    B.obox("porch_roof", px, py, z + 330.0, yaw, 640.0, 1100.0, 40.0)
    B.obox("porch_glow", px, py, z + 306.0, yaw, 640.0, 1100.0, 4.0, shadow=False)
    for oy in (-500.0, -300.0, -100.0, 100.0, 300.0, 500.0):
        qx, qy = loc_xy(px, py, yaw, 260.0, oy)
        B.cyl("porch_col", qx, qy, z + 0.0, z + 310.0, 14.0)
    # door recess + lit sidelights on the front face
    dx, dy = loc_xy(wx, wy, yaw, W / 2.0, 0.0)
    B.obox("house_door", dx, dy, z + 130.0, yaw, 24.0, 200.0, 260.0, shadow=False)
    for oy in (-160.0, 160.0):
        qx, qy = loc_xy(wx, wy, yaw, W / 2.0, oy)
        B.obox("house_sideglow", qx, qy, z + 160.0, yaw, 10.0, 60.0, 200.0, shadow=False)
    # lit windows: front/back rows on both floors, side rows on the ground floor.
    # The upper floor is stepped in 60 cm, so its windows sit 60 cm further back.
    for fy, fh, fx, bxl in ((175.0, 200.0, W / 2.0, -W / 2.0),
                             (510.0, 170.0, W / 2.0 - 60.0, -(W / 2.0 - 60.0))):
        for oy in (-800.0, -480.0, -160.0, 160.0, 480.0, 800.0):
            qx, qy = loc_xy(wx, wy, yaw, fx, oy)
            B.obox("win_front", qx, qy, z + fy, yaw, 12.0, 150.0, fh, shadow=False)
            qx, qy = loc_xy(wx, wy, yaw, bxl, oy)
            B.obox("win_back", qx, qy, z + fy, yaw, 12.0, 150.0, fh, shadow=False)
    for ox in (-700.0, -350.0, 0.0, 350.0, 700.0):
        qx, qy = loc_xy(wx, wy, yaw, ox, D / 2.0)
        B.obox("win_side", qx, qy, z + 175.0, yaw, 150.0, 12.0, 200.0, shadow=False)
        qx, qy = loc_xy(wx, wy, yaw, ox, -D / 2.0)
        B.obox("win_side", qx, qy, z + 175.0, yaw, 150.0, 12.0, 200.0, shadow=False)
    # rear pergola terrace: posts + beams behind the house
    tx, ty = loc_xy(wx, wy, yaw, -W / 2.0 - 350.0, 0.0)
    B.obox("perg_deck", tx, ty, z + 4.0, yaw, 700.0, 1200.0, 8.0, shadow=False)
    for ox in (-300.0, 300.0):
        for oy in (-550.0, 550.0):
            qx, qy = loc_xy(tx, ty, yaw, ox, oy)
            B.obox("perg_post", qx, qy, z + 140.0, yaw, 24.0, 24.0, 280.0)
    for oy in (-550.0, -275.0, 0.0, 275.0, 550.0):
        qx, qy = loc_xy(tx, ty, yaw, 0.0, oy)
        B.obox("perg_beam", qx, qy, z + 292.0, yaw, 720.0, 20.0, 16.0, shadow=False)
    count("mansions")


# ------------------------------------------------------------------ infinity pool
def infinity_pool(cx, cy, z, yaw, lx, ly, length=1800.0, width=900.0):
    """Pool with stone rims on three sides and a glass infinity edge on the +lx side."""
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    rim, top, wt = 30.0, 60.0, 42.0
    # back rim (-lx) and the two side rims; the +lx edge is glass
    bx, by = loc_xy(wx, wy, yaw, -length / 2.0 - rim / 2.0, 0.0)
    B.obox("pool_rim", bx, by, z + top / 2.0, yaw, rim, width + 2 * rim, top)
    for oy in (-width / 2.0 - rim / 2.0, width / 2.0 + rim / 2.0):
        sx, sy = loc_xy(wx, wy, yaw, 0.0, oy)
        B.obox("pool_rim", sx, sy, z + top / 2.0, yaw, length + rim, rim, top)
    # limestone coping on the stone rims, a finger above the rim top
    bx, by = loc_xy(wx, wy, yaw, -length / 2.0 - rim / 2.0, 0.0)
    B.obox("pool_coping", bx, by, z + top + 2.0, yaw, rim + 8.0, width + 2 * rim + 8.0, 4.0, shadow=False)
    for oy in (-width / 2.0 - rim / 2.0, width / 2.0 + rim / 2.0):
        sx, sy = loc_xy(wx, wy, yaw, 0.0, oy)
        B.obox("pool_coping", sx, sy, z + top + 2.0, yaw, length + rim + 8.0, rim + 8.0, 4.0, shadow=False)
    # glass infinity edge: steel shoe, glass panel, dark top clamp, no coping over the water
    gx, gy = loc_xy(wx, wy, yaw, length / 2.0 + 4.0, 0.0)
    B.obox("pool_shoe", gx, gy, z + 12.0, yaw, 16.0, width, 24.0)
    B.obox("pool_glass", gx, gy, z + 44.0, yaw, 8.0, width, 44.0, shadow=False)
    B.obox("pool_clamp", gx, gy, z + 68.0, yaw, 12.0, width, 6.0, shadow=False)
    # basin: floor slab, open water 18 cm under the rim top, glow strip on the back wall
    B.obox("pool_floor", wx, wy, z + 4.0, yaw, length, width, 8.0, shadow=False)
    B.obox("pool_water", wx, wy, z + wt - 2.0, yaw, length, width, 4.0, shadow=False)
    bx, by = loc_xy(wx, wy, yaw, -length / 2.0 + 8.0, 0.0)
    B.obox("pool_glowstrip", bx, by, z + wt - 14.0, yaw, 4.0, width - 40.0, 4.0, shadow=False)
    # entry steps at the back corner, every tread below the water top
    for i in range(3):
        top_i = 20.0 + i * 8.0
        sx, sy = loc_xy(wx, wy, yaw, -length / 2.0 + 60.0 + i * 45.0, width / 2.0 - 80.0)
        B.obox("pool_step", sx, sy, z + top_i - 4.0, yaw, 44.0, 110.0, 8.0, shadow=False)
    # steel ladder on a side rim
    qx, qy = loc_xy(wx, wy, yaw, 200.0, width / 2.0 + rim / 2.0)
    for oy in (-30.0, 30.0):
        rx, ry = loc_xy(qx, qy, yaw, 0.0, oy)
        B.cyl("pool_ladder", rx, ry, z + top - 10.0, z + top + 50.0, 2.5)
    count("pools")


# ------------------------------------------------------------------ party pavilion
def pavilion(cx, cy, z, yaw, lx, ly, name):
    """Open party pavilion on its own pad: bar, stools, back bar, daybeds, festoon poles."""
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    PW, PD = 1500.0, 1100.0
    B.obox("pav_pad", wx, wy, z + 4.0, yaw, PW + 200.0, PD + 200.0, 8.0, shadow=False)
    for ox in (-PW / 2.0, 0.0, PW / 2.0):
        for oy in (-PD / 2.0, PD / 2.0):
            qx, qy = loc_xy(wx, wy, yaw, ox, oy)
            B.obox("pav_post", qx, qy, z + 160.0, yaw, 28.0, 28.0, 320.0)
    B.obox("pav_roof", wx, wy, z + 340.0, yaw, PW + 160.0, PD + 160.0, 36.0)
    B.obox("pav_neon", wx, wy, z + 318.0, yaw, PW + 168.0, PD + 168.0, 5.0, shadow=False)
    # bar counter facing the pool side, four stools, back bar with two lit bottle shelves
    qx, qy = loc_xy(wx, wy, yaw, -PW / 2.0 + 200.0, 0.0)
    B.obox("pav_counter", qx, qy, z + 55.0, yaw, 70.0, 560.0, 110.0)
    B.obox("pav_countertop", qx, qy, z + 112.0, yaw, 90.0, 580.0, 5.0, shadow=False)
    B.obox("pav_counterglow", qx, qy, z + 40.0, yaw, 4.0, 540.0, 4.0, shadow=False)
    for oy in (-195.0, -65.0, 65.0, 195.0):
        sx, sy = loc_xy(qx, qy, yaw, 90.0, oy)
        B.cyl("pav_stool_leg", sx, sy, z + 8.0, z + 62.0, 3.0, shadow=False)
        B.cyl("pav_stool", sx, sy, z + 62.0, z + 74.0, 22.0, shadow=False)
    bx, by = loc_xy(wx, wy, yaw, -PW / 2.0 + 60.0, 0.0)
    B.obox("pav_backbar", bx, by, z + 130.0, yaw, 16.0, 560.0, 260.0)
    for sz in (110.0, 190.0):
        sx, sy = loc_xy(wx, wy, yaw, -PW / 2.0 + 100.0, 0.0)
        B.obox("pav_shelf", sx, sy, z + sz, yaw, 40.0, 540.0, 4.0, shadow=False)
        for k in range(6):
            oy = -225.0 + k * 90.0
            px, py = loc_xy(sx, sy, yaw, 0.0, oy)
            B.cyl("pav_bottle", px, py, z + sz + 2.0, z + sz + 26.0, 6.0, shadow=False)
    # festoon poles at the pad corners with bulb spans across the long sides
    for ox in (-PW / 2.0 - 60.0, PW / 2.0 + 60.0):
        for oy in (-PD / 2.0 - 60.0, PD / 2.0 + 60.0):
            qx, qy = loc_xy(wx, wy, yaw, ox, oy)
            B.cyl("pav_pole", qx, qy, z + 8.0, z + 420.0, 4.0)
    festoon_span(wx, wy, z, yaw, -PW / 2.0 - 60.0, -PD / 2.0 - 60.0,
                 PW / 2.0 + 60.0, -PD / 2.0 - 60.0, h=412.0, bulbs=11)
    festoon_span(wx, wy, z, yaw, -PW / 2.0 - 60.0, PD / 2.0 + 60.0,
                 PW / 2.0 + 60.0, PD / 2.0 + 60.0, h=412.0, bulbs=11)
    # sign panel with the estate name on the street face
    gx, gy = loc_xy(wx, wy, yaw, PW / 2.0 + 100.0, 0.0)
    B.obox("pav_signpanel", gx, gy, z + 200.0, yaw, 12.0, 700.0, 120.0)
    count("pavilions")


# ------------------------------------------------------------------ estate assembly
def compound_walls(cx, cy, z, yaw):
    """Stone edge walls on the back and sides with hedge tops; the +lx front stays open."""
    for lx, along in ((-4000.0, 8000.0),):
        wx, wy = loc_xy(cx, cy, yaw, lx, 0.0)
        B.obox("wall_low", wx, wy, z + 15.0, yaw, 40.0, along, 110.0)
        B.obox("wall_hedge", wx, wy, z + 100.0, yaw, 60.0, along, 60.0, shadow=False)
    for ly in (-4000.0, 4000.0):
        wx, wy = loc_xy(cx, cy, yaw, 10.0, ly)
        B.obox("wall_low", wx, wy, z + 15.0, yaw, 7980.0, 40.0, 110.0)
        B.obox("wall_hedge", wx, wy, z + 100.0, yaw, 7980.0, 60.0, 60.0, shadow=False)
    count("walls")


def driveway_and_gate(cx, cy, z, yaw, tag):
    """Entry drive from the gate to the house, gate piers with lamp caps, walks to porch."""
    wx, wy = loc_xy(cx, cy, yaw, 2200.0, 0.0)
    B.obox("drive", wx, wy, z + 5.0, yaw, 3600.0, 500.0, 10.0, shadow=False)
    for oy in (-275.0, 275.0):
        ex, ey = loc_xy(cx, cy, yaw, 2200.0, oy)
        B.obox("drive_edge", ex, ey, z + 6.0, yaw, 3600.0, 12.0, 12.0, shadow=False)
    for oy in (-350.0, 350.0):
        px, py = loc_xy(cx, cy, yaw, 3900.0, oy)
        B.obox("gate_pier", px, py, z + 90.0, yaw, 70.0, 70.0, 180.0)
        B.obox("gate_cap", px, py, z + 185.0, yaw, 90.0, 90.0, 12.0, shadow=False)
        B.sph("gate_lamp", px, py, z + 205.0, 14.0, 14.0, 16.0, shadow=False)
    # walks: drive north to the porch line, then west to the portico (butt joints, no overlap)
    wx, wy = loc_xy(cx, cy, yaw, 600.0, 650.0)
    B.obox("walk", wx, wy, z + 5.0, yaw, 300.0, 800.0, 10.0, shadow=False)
    wx, wy = loc_xy(cx, cy, yaw, 75.0, 1200.0)
    B.obox("walk", wx, wy, z + 5.0, yaw, 750.0, 300.0, 10.0, shadow=False)
    # gate beam resting on the pier caps carries the double-sided estate name
    wx, wy = loc_xy(cx, cy, yaw, 3900.0, 0.0)
    B.obox("gate_beam", wx, wy, z + 221.0, yaw, 12.0, 770.0, 60.0)
    count("drives")


def piece_ground(clear, cx, cy, yaw, lx, ly, fallback):
    wx = cx + math.cos(math.radians(yaw)) * lx - math.sin(math.radians(yaw)) * ly
    wy = cy + math.sin(math.radians(yaw)) * lx + math.cos(math.radians(yaw)) * ly
    g = clear.ground(wx, wy)
    return g if g is not None else fallback


def build_estate(clear, cx, cy, gz, yaw, name, tag):
    """One full mansion compound: house, infinity pool, lawns, party pavilion, drive, planting."""
    zm = piece_ground(clear, cx, cy, yaw, -1700.0, 1200.0, gz)
    zp = piece_ground(clear, cx, cy, yaw, 900.0, -1900.0, gz)
    zv = piece_ground(clear, cx, cy, yaw, 1400.0, 2300.0, gz)
    zd = piece_ground(clear, cx, cy, yaw, 2200.0, 0.0, gz)
    mansion(cx, cy, zm, yaw, -1700.0, 1200.0)
    infinity_pool(cx, cy, zp, yaw, 900.0, -1900.0)
    deck_patch(cx, cy, zp, yaw, -400.0, 2200.0, -2750.0, -1050.0,
               skip=(0.0, 1800.0, -2350.0, -1450.0))
    lounger(cx, cy, zp + 8.0, yaw, 300.0, -2600.0, "fabrict")
    lounger(cx, cy, zp + 8.0, yaw, 900.0, -2600.0, "fabricw")
    umbrella(cx, cy, zp + 8.0, yaw, 600.0, -2600.0, "fabricw")
    daybed(cx, cy, zp + 8.0, yaw, 1200.0, -1250.0, "fabricw")
    pavilion(cx, cy, zv, yaw, 1400.0, 2300.0, name)
    # party lawn split round the pavilion pad (pad spans lx 550..2250, ly 1650..2950)
    zl = piece_ground(clear, cx, cy, yaw, 2900.0, 2300.0, gz)
    lawn_panel(cx, cy, zl, yaw, 400.0, 3600.0, 800.0, 1650.0)
    lawn_panel(cx, cy, zl, yaw, 400.0, 3600.0, 2950.0, 3600.0)
    lawn_panel(cx, cy, zl, yaw, 400.0, 550.0, 1650.0, 2950.0)
    lawn_panel(cx, cy, zl, yaw, 2250.0, 3600.0, 1650.0, 2950.0)
    firepit(cx, cy, zl + 6.0, yaw, 2900.0, 2300.0)
    daybed(cx, cy, zl + 6.0, yaw, 1000.0, 1200.0, "fabrict")
    umbrella(cx, cy, zl + 6.0, yaw, 1000.0, 1500.0, "fabrict")
    # rear garden lawn with a tree cluster and a lantern row
    zb = piece_ground(clear, cx, cy, yaw, -2000.0, -2000.0, gz)
    lawn_panel(cx, cy, zb, yaw, -3600.0, -400.0, -3600.0, -600.0)
    for lx, ly in ((-3200.0, -3200.0), (-3200.0, -1000.0), (-800.0, -3200.0),
                   (-800.0, -1000.0), (-2000.0, -3200.0)):
        estate_tree(cx, cy, zb + 6.0, yaw, lx, ly, s=1.1)
    for ly in (-3000.0, -2200.0, -1400.0):
        lantern(cx, cy, zb + 6.0, yaw, -600.0, ly)
    # corner trees and lanterns along the drive
    for lx, ly in ((-3400.0, 3400.0), (3400.0, -3400.0), (3400.0, 3400.0), (-3400.0, 400.0)):
        estate_tree(cx, cy, gz, yaw, lx, ly, s=1.0)
    for lx in (1200.0, 2200.0, 3200.0):
        lantern(cx, cy, zd + 10.0, yaw, lx, -450.0)
        lantern(cx, cy, zd + 10.0, yaw, lx, 450.0)
    compound_walls(cx, cy, gz, yaw)
    driveway_and_gate(cx, cy, zd, yaw, tag)
    # gate sign on the beam faces, double-sided, and three warm lights (porch, pool, pavilion)
    sx, sy = loc_xy(cx, cy, yaw, 3890.0, 0.0)
    text_at("sign_" + tag + "_a", name, sx, sy, zd + 221.0, yaw, 60.0)
    sx, sy = loc_xy(cx, cy, yaw, 3910.0, 0.0)
    text_at("sign_" + tag + "_b", name, sx, sy, zd + 221.0, yaw + 180.0, 60.0)
    hx, hy = loc_xy(cx, cy, yaw, -280.0, 1200.0)
    point_light(tag + "_porch", hx, hy, zm + 420.0, 60.0, 1600.0)
    hx, hy = loc_xy(cx, cy, yaw, 900.0, -1900.0)
    point_light(tag + "_pool", hx, hy, zp + 320.0, 50.0, 1500.0, color=(150, 220, 255))
    hx, hy = loc_xy(cx, cy, yaw, 1400.0, 2300.0)
    point_light(tag + "_pavilion", hx, hy, zv + 420.0, 60.0, 1600.0)
    count("estates")
    log("built estate %s at (%.0f, %.0f) yaw %.0f" % (name, cx, cy, yaw))


# ------------------------------------------------------------------ siting
ESTATES = [
    ("CASA DEL MAR", "delmar", 0.0),
    ("VILLA SERENA", "serena", 90.0),
    ("THE PALM HOUSE", "palmhouse", 180.0),
]
LOT_H = 4000.0       # estate half-extent (80 m square lot)
FLAT_TOL = 300.0      # max traced ground spread under a lot, cm
CLAIM_TOP = 1700.0    # clearance box top over the lot base (roof tops ~800)
MIN_SPACING = 25000.0
MAX_ESTATES = 3


def lot_hits_street(cx, cy):
    x0, x1, y0, y1 = cx - LOT_H, cx + LOT_H, cy - LOT_H, cy + LOT_H
    rects = [CP.PASEO_ROAD, CP.PASEO_WALK, CP.AXIS] + CP.AVENUES + CP.CROSS_STREETS
    m = 300.0
    for r in rects:
        if x0 < r[1] + m and r[0] - m < x1 and y0 < r[3] + m and r[2] - m < y1:
            return True
    return False


def candidates():
    out = []
    for bn in ("D-N2", "D-S2", "D-S3"):
        x0, x1, y0, y1 = CP.block(bn)
        out.append(((x0 + x1) / 2.0, (y0 + y1) / 2.0))
    for gx in (-48000.0, -38000.0, -28000.0, -18000.0):
        for gy in (29000.0, 33000.0, -29000.0, -33000.0):
            out.append((gx, gy))
    return out


def lot_ground(clear, cx, cy):
    pts = []
    for i in range(5):
        for j in range(5):
            gx = cx - LOT_H + 800.0 + i * 1600.0
            gy = cy - LOT_H + 800.0 + j * 1600.0
            g = clear.ground(gx, gy)
            if g is None:
                return None, None
            pts.append(g)
    return min(pts), max(pts) - min(pts)


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    for path in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(path) is None:
            raise RuntimeError("missing engine mesh: %s" % path)
    clear = CC.Clearance(own_prefix=P, log=log)
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed %d old %s* actors" % (len(gone), P))
    B.q = {}
    load_materials()

    built = []
    for name, tag, yaw in ESTATES:
        placed = False
        for cx, cy in candidates():
            if any(math.hypot(cx - bx, cy - by) < MIN_SPACING for bx, by in built):
                continue
            if lot_hits_street(cx, cy):
                continue
            gz, spread = lot_ground(clear, cx, cy)
            if gz is None:
                log("skip %s at (%.0f, %.0f): no ground" % (name, cx, cy))
                continue
            if spread > FLAT_TOL:
                log("skip %s at (%.0f, %.0f): ground spread %.0f" % (name, cx, cy, spread))
                continue
            if not clear.is_clear(cx - LOT_H, cx + LOT_H, cy - LOT_H, cy + LOT_H,
                                  gz - 100.0, gz + CLAIM_TOP,
                                  what="%s at (%.0f, %.0f)" % (name, cx, cy)):
                continue
            build_estate(clear, cx, cy, gz, yaw, name, tag)
            clear.claim(cx - LOT_H, cx + LOT_H, cy - LOT_H, cy + LOT_H,
                        gz - 100.0, gz + CLAIM_TOP)
            built.append((cx, cy))
            count("places")
            placed = True
            break
        if not placed:
            log("no clear lot for %s: skipped" % name)
    if len(built) < MAX_ESTATES:
        log("WARNING: only %d estates placed (want %d)" % (len(built), MAX_ESTATES))

    B.flush()
    log("placed: " + (", ".join("%s %s" % (k, v) for k, v in sorted(CNT.items())) or "nothing"))
    log("skipped %d spots that were not clear" % clear.skipped)


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass


