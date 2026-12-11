"""out_northwest: the Northwest district, new blocks past the north edge (job 38 of the office swarm).

SWARM.md job 38, word for word:
"Northwest district"

SWARM.md 35-39, the shared brief:
"Each fills its own blocks (outskirts_plan.district_blocks("<district>")) with a mix close to outskirts_plan.MIX:
- Mid-rise: 6-14 storey office and apartment buildings, glass and white or grey panel facades, lit lobbies, rooftop
  plant, one to three per block. Exteriors only.
- Housing: 4-8 storey apartment blocks round a courtyard with trees, or rows of modern townhouses with small
  front gardens.
- Shops: a low retail strip or a small market hall with lit glass fronts, a cafe, a grocery, parking in front.
- Park: at least one per district: lawns, paths, trees, a playground, benches, a pond or fountain.
- Parking: at least one 4-6 deck garage per district (same look as job 24, own prefix).
Keep buildings EDGE_KEEP (15 m) inside the block line so sidewalks and job 34's lamps stay clear. Pick each block's use
with outskirts_plan.seed(block), so a re-run gives the same district. Leave a block empty (logged) rather than force a
building onto steep or blocked ground."

Ryan (Dec 11): "Get all those agents working on shit in the city. I want to blast the fuck out of it to make it grow.
Don't tear anything down. Just add new shit where needed. Outskirts of the city to expand the city."

What it does (prefix onwx_, folder City/Outskirts/Northwest, new assets only in /Game/City/Outskirts/Northwest):
- Additions only. At the start it destroys only its own onwx_ actors; it never moves, replaces or deletes anything else.
  Its "Removes" is nothing.
- Fills the nine blocks of outskirts_plan.DISTRICTS["northwest"] (E/F/G x N3/N4/N5). Each block's use is picked from
  outskirts_plan.seed(block), with at least one park and one parking garage in the district; the rest are mid-rise,
  housing and shops close to outskirts_plan.MIX.
- The land is ungraded. Every footprint is traced 5x5 and skipped if it has no ground or varies by more than
  SLOPE_BUILD; a surviving footprint sits on a stone plinth from the lowest ground under it up to the highest, so
  nothing floats or sinks. Every footprint is checked with city_clear.Clearance and claimed after; a blocked or steep
  block is left empty and logged.
- Everything is instanced: one actor carries every instance of one part across the district.

Run in the live editor (PC session only, after job 34 out_roads):
    py "Scripts/out_northwest.py"
Log: out_northwest.txt next to this script.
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
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "onwx_"
DISTRICT = "northwest"
FOLDER = "City/Outskirts/Northwest"
ASSETS = "/Game/City/Outskirts/Northwest"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

SEED = 3838
LOT = 4500.0            # normal building footprint (45 m)
LOT_SHOP = 4200.0
Z_STEP = 20.0           # base sits this far above the highest ground under the footprint
LAWN_FLAT = 30.0        # a 13.5 m park lawn only where its corners are within this (cm), so it never floats
PLINTH_RIM = 150.0      # the plinth runs this far past the footprint on every side
TOP = 6500.0            # claimed height above the base (14 storeys + roof plant)

L = []
placed = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


# ------------------------------------------------------------------ ground
def ground_at(clear, x, y):
    return clear.ground(x, y)


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat_list, transforms):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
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
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    def __init__(self):
        self.q = {}

    def _add(self, key, mesh, mat, t):
        self.q.setdefault((key, mesh), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0):
        self._add(key, CUBE, mat, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, key, mat, x, y, z0, z1, r):
        h = abs(z1 - z0)
        if h < 0.01:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0))

    def flush(self):
        n = 0
        for (key, mesh), (mat, ts) in self.q.items():
            ism_actor(key, mesh, [mat], ts)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


def to_world(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """Local frame at the block; +x east, +y north, z up from the plinth top."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw)

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw)


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path)
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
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


def build_materials():
    return {
        "stone": make_mat("M_OutNW_Stone", (0.52, 0.52, 0.51), 0.85, 0.0),
        "concrete": make_mat("M_OutNW_Concrete", (0.66, 0.66, 0.65), 0.80, 0.0),
        "white": make_mat("M_OutNW_White", (0.78, 0.78, 0.77), 0.55, 0.0),
        "grey": make_mat("M_OutNW_Grey", (0.58, 0.59, 0.60), 0.60, 0.10),
        "panel": make_mat("M_OutNW_Panel", (0.70, 0.71, 0.72), 0.55, 0.15),
        "glass": make_mat("M_OutNW_Glass", (0.05, 0.09, 0.10), 0.08, 0.40),
        "dark": make_mat("M_OutNW_Dark", (0.045, 0.047, 0.050), 0.42, 0.85),
        "black": make_mat("M_OutNW_Black", (0.012, 0.012, 0.014), 0.50, 0.30),
        "metal": make_mat("M_OutNW_Metal", (0.56, 0.57, 0.59), 0.32, 1.0),
        "green": make_mat("M_OutNW_Green", (0.045, 0.13, 0.05), 0.72, 0.0),
        "lawn": make_mat("M_OutNW_Lawn", (0.10, 0.19, 0.075), 0.85, 0.0),
        "soil": make_mat("M_OutNW_Soil", (0.025, 0.025, 0.026), 0.95, 0.0),
        "water": make_mat("M_OutNW_Water", (0.03, 0.09, 0.12), 0.05, 0.10),
        "lit": make_mat("M_OutNW_Lit", (0.95, 0.90, 0.78), 0.40, 0.0, emit=2.8),
        "rock": make_mat("M_OutNW_Rock", (0.35, 0.35, 0.34), 0.90, 0.0),
    }


# ------------------------------------------------------------------ small parts
def car(f, M, lx, ly, yaw, paint="white"):
    f.box("car_body", M[paint], lx, ly, 42.0, 175.0, 78.0, 44.0, yaw)
    f.box("car_cabin", M["glass"], lx - 4.0, ly, 78.0, 92.0, 68.0, 34.0, yaw)
    for dx, dy in ((-62.0, -36.0), (-62.0, 36.0), (62.0, -36.0), (62.0, 36.0)):
        f.box("car_wheel", M["black"], lx + dx, ly + dy, 22.0, 28.0, 14.0, 34.0, yaw)


def tree(f, M, rng, lx, ly, h=None):
    h = h or rng.uniform(700.0, 1150.0)
    f.cyl("tree_trunk", M["dark"], lx, ly, 0.0, h * 0.62, rng.uniform(10.0, 16.0))
    for i in range(3):
        f.ell("tree_crown", M["green"], lx + rng.uniform(-70.0, 70.0), ly + rng.uniform(-70.0, 70.0),
              h * (0.62 + 0.14 * i), rng.uniform(85.0, 140.0), rng.uniform(85.0, 140.0),
              rng.uniform(70.0, 120.0))
    f.cyl("tree_grate", M["dark"], lx, ly, 0.0, 4.0, 52.0)


def bench(f, M, lx, ly, yaw):
    f.box("bench_seat", M["grey"], lx, ly, 44.0, 170.0, 42.0, 8.0, yaw)
    f.box("bench_back", M["grey"], lx, ly - 22.0, 70.0, 170.0, 6.0, 40.0, yaw)
    for dx in (-70.0, 70.0):
        f.box("bench_leg", M["dark"], lx + dx, ly, 22.0, 8.0, 34.0, 44.0, yaw)


def railing(f, M, x0, x1, y, key="rail"):
    f.box(key, M["dark"], (x0 + x1) / 2.0, y, 55.0, abs(x1 - x0), 3.0, 3.0)
    f.box(key + "_low", M["dark"], (x0 + x1) / 2.0, y, 30.0, abs(x1 - x0), 3.0, 3.0)
    n = max(2, int(abs(x1 - x0) / 90.0))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        f.box(key + "_post", M["dark"], x, y, 30.0, 3.0, 3.0, 60.0)


# ------------------------------------------------------------------ builders
def b_midrise(f, rng, M, w, d, floors):
    fh = 380.0
    h = floors * fh
    f.box("mr_body", M["panel"], 0.0, 0.0, h / 2.0, w, d, h)
    for k in range(1, floors):
        z = k * fh
        f.box("mr_band", M["white"], 0.0, 0.0, z, w + 12.0, d + 12.0, 34.0)
        for sx, sy, ox, oy in ((w - 220.0, 18.0, 0.0, d / 2.0 + 8.0), (w - 220.0, 18.0, 0.0, -d / 2.0 - 8.0),
                               (18.0, d - 220.0, w / 2.0 + 8.0, 0.0), (18.0, d - 220.0, -w / 2.0 - 8.0, 0.0)):
            f.box("mr_glass", M["glass"], ox, oy, z + fh / 2.0, sx, sy, fh - 130.0)
    f.box("mr_lobby", M["glass"], 0.0, 0.0, fh / 2.0, w + 16.0, d + 16.0, fh - 30.0)
    f.box("mr_lit", M["lit"], 0.0, 0.0, fh - 40.0, w + 60.0, d + 60.0, 10.0)
    for ox, oy in ((w / 2.0 + 14.0, d / 2.0 + 14.0), (w / 2.0 + 14.0, -d / 2.0 - 14.0),
                   (-w / 2.0 - 14.0, d / 2.0 + 14.0), (-w / 2.0 - 14.0, -d / 2.0 - 14.0)):
        f.box("mr_fin", M["dark"], ox, oy, h / 2.0, 30.0, 30.0, h)
    f.box("mr_parapet", M["dark"], 0.0, 0.0, h + 60.0, w + 40.0, d + 40.0, 120.0)
    f.box("mr_plant", M["metal"], w * 0.18, d * 0.15, h + 150.0, 520.0, 420.0, 120.0)
    f.box("mr_duct", M["grey"], -w * 0.20, -d * 0.16, h + 135.0, 360.0, 300.0, 90.0)
    f.cyl("mr_tank", M["white"], -w * 0.22, d * 0.24, h + 120.0, h + 420.0, 150.0)


def b_housing_court(f, rng, M, w, d, floors):
    fh = 350.0
    h = floors * fh
    cw, cd = w * 0.44, d * 0.36       # courtyard opening
    wing = 1350.0
    for ox, oy, sx, sy in ((0.0, d / 2.0 - wing / 2.0, w, wing), (0.0, -d / 2.0 + wing / 2.0, w, wing),
                           (w / 2.0 - wing / 2.0, 0.0, wing, d - 2 * wing), (-w / 2.0 + wing / 2.0, 0.0, wing, d - 2 * wing)):
        f.box("hs_body", M["white" if rng.random() < 0.5 else "grey"], ox, oy, h / 2.0, sx, sy, h)
        for k in range(1, floors):
            z = k * fh
            f.box("hs_band", M["panel"], ox, oy, z, sx + 8.0, sy + 8.0, 30.0)
        for k in range(floors):
            z = (k + 0.5) * fh
            for bx, by, bsx, bsy in ((ox, oy + sy / 2.0 + 40.0, sx * 0.7, 80.0), (ox, oy - sy / 2.0 - 40.0, sx * 0.7, 80.0),
                                     (ox + sx / 2.0 + 40.0, oy, 80.0, sy * 0.7), (ox - sx / 2.0 - 40.0, oy, 80.0, sy * 0.7)):
                f.box("hs_balcony", M["grey"], bx, by, z - 70.0, bsx, bsy, 12.0)
                f.box("hs_rail", M["glass"], bx, by, z - 30.0, bsx, bsy, 70.0)
    f.box("hs_lawn", M["lawn"], 0.0, 0.0, 4.0, cw, cd, 8.0)
    for i in range(3):
        tree(f, M, rng, rng.uniform(-cw * 0.3, cw * 0.3), rng.uniform(-cd * 0.3, cd * 0.3), 650.0)
    f.box("hs_roofplant", M["metal"], 0.0, d / 2.0 - wing / 2.0, h + 90.0, 300.0, 240.0, 80.0)


def b_housing_row(f, rng, M, w, d):
    units = 5
    uw = w / units
    fh = 330.0
    floors = rng.randint(3, 4)
    for i in range(units):
        cx = -w / 2.0 + uw * (i + 0.5)
        f.box("hr_body", M["white" if i % 2 == 0 else "grey"], cx, 300.0, floors * fh / 2.0, uw - 30.0, d * 0.62,
              floors * fh)
        for k in range(floors):
            f.box("hr_win", M["glass"], cx, 300.0 + d * 0.62 / 2.0 + 6.0, (k + 0.55) * fh,
                  uw - 260.0, 14.0, fh - 140.0)
        f.box("hr_door", M["glass"], cx, 300.0 - d * 0.62 / 2.0 - 6.0, 130.0, 110.0, 14.0, 260.0)
        f.box("hr_path", M["concrete"], cx, 0.0, 3.0, 170.0, d * 0.62, 6.0)
        f.box("hr_garden", M["lawn"], cx, -d * 0.24, 3.0, uw - 60.0, d * 0.34, 6.0)
        f.box("hr_hedge", M["green"], cx - uw / 2.0 + 40.0, -d * 0.37, 55.0, 50.0, d * 0.24, 110.0)
        f.box("hr_hedge", M["green"], cx + uw / 2.0 - 40.0, -d * 0.37, 55.0, 50.0, d * 0.24, 110.0)
    f.box("hr_roof", M["dark"], 0.0, 300.0, floors * fh + 30.0, w, d * 0.62 + 30.0, 60.0)


def b_shops(f, rng, M, w, d):
    """Strip along the back (north) of the lot, car park and cafe in front, all inside the w x d plinth."""
    fh = 430.0
    bd = d * 0.42                      # building depth
    by = d / 2.0 - bd / 2.0            # building centre
    fy = d / 2.0 - bd                  # shop front line (faces -y)
    f.box("sh_body", M["white"], 0.0, by, fh, w, bd, fh * 2.0)
    f.box("sh_glass", M["glass"], 0.0, fy - 10.0, fh * 0.75, w - 180.0, 20.0, fh * 1.3)
    f.box("sh_lit", M["lit"], 0.0, fy - 6.0, fh * 0.55, w - 300.0, 6.0, 10.0)
    f.box("sh_band", M["dark"], 0.0, fy - 18.0, fh * 1.62, w, 18.0, 120.0)
    f.box("sh_sign", M["lit"], -w * 0.22, fy - 28.0, fh * 1.62, 1300.0, 8.0, 70.0)
    f.box("sh_roof", M["dark"], 0.0, by, fh * 2.0 + 40.0, w + 40.0, bd + 40.0, 80.0)
    for i in range(3):
        f.box("sh_awning", M["grey"], -w * 0.28 + i * w * 0.22, fy - 90.0, fh * 1.15, 600.0, 160.0, 8.0)
    py = (fy - 250.0 - d / 2.0) / 2.0   # car park between the awnings and the lot edge
    f.box("sh_park", M["concrete"], -500.0, py, 3.0, w - 1000.0, fy - 250.0 + d / 2.0, 6.0)
    for i in range(4):
        car(f, M, -w * 0.38 + i * w * 0.17, py, 90.0, "white" if i % 2 else "grey")
    f.box("sh_cafe", M["glass"], w / 2.0 - 300.0, -d / 2.0 + 300.0, 130.0, 400.0, 400.0, 260.0)
    f.box("sh_cafe_roof", M["dark"], w / 2.0 - 300.0, -d / 2.0 + 300.0, 275.0, 470.0, 470.0, 30.0)


def b_market(f, rng, M, w, d):
    f.box("mk_floor", M["concrete"], 0.0, 0.0, 6.0, w, d, 12.0)
    f.box("mk_roof", M["glass"], 0.0, 0.0, 620.0, w + 300.0, d + 300.0, 30.0)
    for ox in (-w / 2.0 - 250.0, w / 2.0 + 250.0):
        for oy in (-d / 2.0 - 250.0, d / 2.0 + 250.0):
            f.box("mk_col", M["metal"], ox, oy, 310.0, 60.0, 60.0, 620.0)
    for ox in (-w / 2.0, 0.0, w / 2.0):
        f.box("mk_col", M["metal"], ox, 0.0, 310.0, 50.0, 50.0, 620.0)
    for i in range(4):
        cx = -w * 0.3 + i * w * 0.2
        f.box("mk_stall", M["white"], cx, 0.0, 45.0, 500.0, 900.0, 90.0)
        f.box("mk_goods", M["green"], cx, 0.0, 120.0, 380.0, 720.0, 70.0)
    f.box("mk_lit", M["lit"], 0.0, -d / 2.0 - 6.0, 380.0, w - 300.0, 8.0, 30.0)


def b_parking(f, rng, M, w, d, decks):
    lh = 330.0
    for k in range(decks):
        f.box("pk_slab", M["concrete"], 0.0, 0.0, k * lh, w, d, 40.0)
    for k in range(decks):
        for ox in (-w / 2.0 + 100.0, -w / 6.0, w / 6.0, w / 2.0 - 100.0):
            for oy in (-d / 2.0 + 100.0, d / 2.0 - 100.0):
                f.box("pk_col", M["grey"], ox, oy, k * lh + lh / 2.0, 70.0, 70.0, lh)
    for k in range(decks):
        f.box("pk_screen", M["dark"], 0.0, -d / 2.0, k * lh + 75.0, w, 40.0, 110.0)
        f.box("pk_screen", M["dark"], 0.0, d / 2.0, k * lh + 75.0, w, 40.0, 110.0)
        f.box("pk_screen", M["dark"], -w / 2.0, 0.0, k * lh + 75.0, 40.0, d, 110.0)
        f.box("pk_screen", M["dark"], w / 2.0, 0.0, k * lh + 75.0, 40.0, d, 110.0)
        for i in range(5):
            f.box("pk_stripe", M["white"], -w / 2.0 + 500.0 + i * (w - 1000.0) / 4.0, 0.0, k * lh + 22.0,
                  8.0, d - 300.0, 4.0)
    f.box("pk_slab", M["concrete"], 0.0, 0.0, decks * lh, w, d, 40.0)
    for ox, oy in ((0.0, -d / 2.0), (0.0, d / 2.0)):
        f.box("pk_screen", M["dark"], ox, oy, decks * lh + 75.0, w, 40.0, 110.0)
    for ox in (-w / 2.0, w / 2.0):
        f.box("pk_screen", M["dark"], ox, 0.0, decks * lh + 75.0, 40.0, d, 110.0)
    f.box("pk_ramp", M["concrete"], -w / 2.0 + 700.0, d / 2.0 - 500.0, decks * lh / 2.0, 260.0, d * 0.8, decks * lh)
    for i in range(3):
        car(f, M, -w / 2.0 + 700.0 + i * 1000.0, -300.0, 0.0, "white" if i % 2 else "grey")


def build_park(clear, batch, M, block, rng):
    x0, x1, y0, y1 = OP.block(block)      # block is a name like "E-N3"
    ix0, ix1, iy0, iy1 = x0 + OP.EDGE_KEEP, x1 - OP.EDGE_KEEP, y0 + OP.EDGE_KEEP, y1 - OP.EDGE_KEEP
    cx, cy = (ix0 + ix1) / 2.0, (iy0 + iy1) / 2.0
    z = ground_at(clear, cx, cy)
    if z is None:
        log(f"skip park {block}: no ground")
        return False
    # a path across the park, one slab per 5 m so it follows gentle ground
    for i in range(9):
        px = ix0 + (ix1 - ix0) * (i + 0.5) / 9.0
        pz = ground_at(clear, px, cy)
        if pz is None:
            continue
        batch.box("pa_path", M["concrete"], px, cy, pz - 4.0, (ix1 - ix0) / 9.0 + 20.0, 260.0, 30.0)
    # lawn patches where the four corners are close enough
    for gx in range(3):
        for gy in range(3):
            lx = ix0 + (ix1 - ix0) * (gx + 0.5) / 3.0
            ly = iy0 + (iy1 - iy0) * (gy + 0.5) / 3.0
            hs = [ground_at(clear, lx + dx, ly + dy) for dx in (-700.0, 700.0) for dy in (-700.0, 700.0)]
            if any(h is None for h in hs):
                continue
            if max(hs) - min(hs) > LAWN_FLAT:
                continue
            batch.box("pa_lawn", M["lawn"], lx, ly, (max(hs) + min(hs)) / 2.0 + 3.0, 1350.0, 1350.0, 6.0)
    # trees and benches on clear ground
    for i in range(22):
        tx = rng.uniform(ix0 + 300.0, ix1 - 300.0)
        ty = rng.uniform(iy0 + 300.0, iy1 - 300.0)
        tz = ground_at(clear, tx, ty)
        if tz is None or not clear.is_clear(tx - 120.0, tx + 120.0, ty - 120.0, ty + 120.0, tz, tz + 1100.0, what="park tree"):
            continue
        tf = Frame(batch, tx, ty, tz)
        tree(tf, M, rng, 0.0, 0.0)
        clear.claim(tx - 120.0, tx + 120.0, ty - 120.0, ty + 120.0, tz, tz + 1100.0)
    for i in range(8):
        bx = ix0 + (ix1 - ix0) * (i + 0.5) / 8.0
        by = cy + (180.0 if i % 2 else -180.0)
        bz = ground_at(clear, bx, by)
        if bz is None or not clear.is_clear(bx - 100.0, bx + 100.0, by - 40.0, by + 40.0, bz, bz + 100.0,
                                            what="park bench"):
            continue
        clear.claim(bx - 100.0, bx + 100.0, by - 40.0, by + 40.0, bz, bz + 100.0)
        bf = Frame(batch, bx, by, bz)
        bench(bf, M, 0.0, 0.0, 90.0)
    # playground in one corner
    px, py = ix0 + 900.0, iy0 + 900.0
    pz = ground_at(clear, px, py)
    if pz is not None and clear.is_clear(px - 800.0, px + 800.0, py - 700.0, py + 700.0, pz, pz + 350.0,
                                         what="playground"):
        clear.claim(px - 800.0, px + 800.0, py - 700.0, py + 700.0, pz, pz + 350.0)
        pf = Frame(batch, px, py, pz)
        pf.box("pg_floor", M["concrete"], 0.0, 0.0, 3.0, 1600.0, 1400.0, 6.0)
        for ox, oy, sx, sy, sz in ((-450.0, -350.0, 60.0, 60.0, 300.0), (-150.0, -350.0, 60.0, 60.0, 300.0),
                                   (150.0, -350.0, 60.0, 60.0, 300.0), (-450.0, 350.0, 60.0, 60.0, 300.0),
                                   (150.0, 350.0, 60.0, 60.0, 300.0)):
            pf.box("pg_post", M["metal"], ox, oy, sz / 2.0, sx, sy, sz)
        pf.box("pg_top", M["metal"], -150.0, 0.0, 300.0, 660.0, 760.0, 40.0)
        pf.box("pg_slide", M["glass"], 380.0, 0.0, 150.0, 40.0, 700.0, 300.0, 22.0)
        pf.box("pg_swing", M["dark"], -150.0, 350.0, 240.0, 400.0, 40.0, 20.0)
    # fountain if the centre is flat
    hs = [ground_at(clear, cx + dx, cy + dy) for dx in (-400.0, 400.0) for dy in (-400.0, 400.0)]
    fz = sum(hs) / len(hs) if all(h is not None for h in hs) else None
    if fz is not None and max(hs) - min(hs) <= 80.0 and clear.is_clear(cx - 430.0, cx + 430.0, cy - 430.0,
                                                                       cy + 430.0, fz, fz + 260.0, what="fountain"):
        clear.claim(cx - 430.0, cx + 430.0, cy - 430.0, cy + 430.0, fz, fz + 260.0)
        f0 = Frame(batch, cx, cy, fz)
        f0.cyl("ft_rim", M["stone"], 0.0, 0.0, 0.0, 90.0, 420.0)
        f0.cyl("ft_water", M["water"], 0.0, 0.0, 70.0, 78.0, 390.0)
        f0.cyl("ft_jet", M["water"], 0.0, 0.0, 78.0, 260.0, 40.0)
    placed["park"] = placed.get("park", 0) + 1
    return True


# ------------------------------------------------------------------ block assignment and lot search
def assign_uses(blocks):
    order = sorted(blocks, key=lambda b: OP.seed(b))
    n = len(order)
    counts = {k: int(round(n * v)) for k, v in OP.MIX.items()}
    counts["park"] = max(1, counts["park"])
    counts["parking"] = max(1, counts["parking"])
    total = sum(counts.values())
    while total > n:
        for k in ("midrise", "housing", "shops"):
            if counts[k] > 0 and total > n:
                counts[k] -= 1
                total -= 1
    while total < n:
        counts["housing"] += 1
        total += 1
    uses = []
    for k in ("midrise", "housing", "shops", "park", "parking"):
        uses += [k] * counts[k]
    random.Random(OP.seed(DISTRICT + "-uses")).shuffle(uses)
    return {b: u for b, u in zip(order, uses)}


def lot_candidates(block, w, d):
    x0, x1, y0, y1 = block
    ix0, ix1, iy0, iy1 = x0 + OP.EDGE_KEEP, x1 - OP.EDGE_KEEP, y0 + OP.EDGE_KEEP, y1 - OP.EDGE_KEEP
    cx, cy = (ix0 + ix1) / 2.0, (iy0 + iy1) / 2.0
    mx, my = (ix1 - ix0 - w) / 2.0, (iy1 - iy0 - d) / 2.0
    offs = [(0.0, 0.0)]
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            offs.append((sx * mx, sy * my))
    offs += [(0.0, my), (0.0, -my), (mx, 0.0), (-mx, 0.0)]
    return [(cx + dx, cy + dy) for dx, dy in offs]


def sample_ground(clear, cx, cy, w, d):
    hs = []
    for i in range(5):
        for j in range(5):
            x = cx + (i / 4.0 - 0.5) * w
            y = cy + (j / 4.0 - 0.5) * d
            z = ground_at(clear, x, y)
            if z is None:
                return None
            hs.append(z)
    return min(hs), max(hs)


def try_lot(clear, block, w, d):
    for cx, cy in lot_candidates(OP.block(block), w, d):
        gs = sample_ground(clear, cx, cy, w, d)
        if gs is None:
            continue
        mn, mx = gs
        if mx - mn > OP.SLOPE_BUILD:
            log(f"skip lot in {block}: ground varies {mx - mn:.0f} cm (> {OP.SLOPE_BUILD:.0f})")
            continue
        base = mx + Z_STEP
        hw, hd = w / 2.0 + PLINTH_RIM, d / 2.0 + PLINTH_RIM
        if clear.is_clear(cx - hw, cx + hw, cy - hd, cy + hd, mn - 100.0, base + 300.0, what=f"lot in {block}"):
            return cx, cy, mn, mx, base
    return None


def plinth(f, M, w, d, mn, base):
    h = max(0.0, base - mn) + 100.0          # 1 m below the lowest sample, for the rim past the 5x5 samples
    f.box("plinth", M["stone"], 0.0, 0.0, -h / 2.0, w + 2 * PLINTH_RIM, d + 2 * PLINTH_RIM, h)


def build_block(block, use, clear, batch, M, rng):
    if use == "park":
        return build_park(clear, batch, M, block, rng)
    w = LOT_SHOP if use == "shops" else LOT
    d = LOT_SHOP if use == "shops" else LOT
    if use == "parking":
        w = d = LOT
    lot = try_lot(clear, block, w, d)
    if lot is None:
        log(f"skip {use} {block}: no clear, flat footprint")
        return False
    cx, cy, mn, mx, base = lot
    f = Frame(batch, cx, cy, base)
    plinth(f, M, w, d, mn, base)
    if use == "midrise":
        floors = rng.randint(6, 14)
        if rng.random() < 0.5:
            b_midrise(f, rng, M, w, d, floors)
        else:
            b_midrise(Frame(batch, cx, cy + 500.0, base), rng, M, w, d - 1000.0, floors)
            f.box("mr_podium", M["glass"], 0.0, -d / 2.0 + 480.0, 190.0, w - 300.0, 960.0, 380.0)

    elif use == "housing":
        if rng.random() < 0.5:
            b_housing_court(f, rng, M, w, d, rng.randint(4, 8))
        else:
            b_housing_row(f, rng, M, w, d)
    elif use == "shops":
        if rng.random() < 0.5:
            b_shops(f, rng, M, w, d)
        else:
            b_market(f, rng, M, w - 700.0, d - 700.0)
    elif use == "parking":
        b_parking(f, rng, M, w, d, rng.randint(4, 6))
    clear.claim(cx - w / 2.0 - 300.0, cx + w / 2.0 + 300.0, cy - d / 2.0 - 300.0, cy + d / 2.0 + 300.0,
                mn - 100.0, base + TOP)
    placed[use] = placed.get(use, 0) + 1
    log(f"{use} on {block} at ({cx:.0f},{cy:.0f}), ground {mn:.0f}..{mx:.0f}, base {base:.0f}")
    return True


# ------------------------------------------------------------------ run
MATS = {}


def run():
    global MATS
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    blocks = OP.district_blocks(DISTRICT)
    uses = assign_uses(blocks)
    log("uses: " + ", ".join(f"{b}={uses[b]}" for b in blocks))
    clear = CC.Clearance(own_prefix=P, log=log)
    MATS = build_materials()
    batch = Batch()
    for block in blocks:
        rng = random.Random(OP.seed(block))
        try:
            build_block(block, uses[block], clear, batch, MATS, rng)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block} ({uses[block]}): {e}\n{traceback.format_exc()[-1200:]}")
    batch.flush()
    total = sum(placed.values())
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing") + f" (total {total})")
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
