"""Job 64, strip_arena: the arena at the west end of the Strip, with bars round it.

SWARM.md job 64, word for word:
"On `STRIP_ARENA_BLOCKS` at the west end of the Strip: an arena for game nights and concerts. An oval glass and white
panel bowl with a lit LED band round the top (showing a generic event graphic), a big forecourt plaza facing the
boulevard, and a row of sports bars and pubs with patios along the forecourt. Exterior only, plus the main entrance
hall."

SWARM.md 36 (the Strip theme it belongs to):
"The boulevard is the cross street between rows S4 and S5 (y -49500..-46500), from the Paseo west to the west edge
avenue. Hotels on the S4 and S5 blocks face it ... `STRIP_ARENA_BLOCKS` and `STRIP_THEATER_BLOCK` are kept for 64 and 65."

Where (district_plan.STRIP_ARENA_BLOCKS = D-S4, D-S5, the far west end of the Strip):
- D-S5 (south of the boulevard): the arena, its entrance hall and the forecourt plaza, facing the Strip.
- D-S4 (north of the boulevard): the row of sports bars and pubs with their patios, facing the arena across the Strip.

What it builds (label prefix arenx_, actor folder City/Strip/Arena, materials in /Game/City/Strip/Arena):
- The arena: an oval glass and white panel bowl (glass curtain wall, white piers, stone podium), a lit LED band round
  the top showing a generic event graphic (an equaliser), a shallow ribbed roof with a crown drum and spire.
- The main entrance hall on the forecourt side: glass front, doors, a deep canopy with the arena's name, and a lit
  interior (ticket desks, queue posts, a back-wall logo).
- A grand stair from the forecourt up to the entrance when the ground slopes.
- The forecourt plaza: terraced pale paving following the ground, a dark border, palms, planters, trees, benches,
  lit lamp posts, bollards.
- Sports bars and pubs with patios (tables, chairs, umbrellas, heaters, planters), invented names: four along the
  forecourt, four along the Strip frontage on the other block.

Method, as the city rules ask:
- Additions only: at the start it destroys only its own arenx_ actors and never touches anything else. Removes: nothing.
- Every spot is measured with city_clear.Clearance.ground() and checked with is_clear() before it is placed; blocked or
  too steep spots are skipped and logged. Big pieces are claimed after they are placed.
- Everything is instanced: one actor per part per material, so the whole job is a few dozen actors.
- No browns: whites, light and mid greys, glass, brushed and dark metal, blacks, and green planting.

Run in the live editor (PC session only):
    py "Scripts/strip_arena.py"
Log: strip_arena.txt next to this script.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "arenx_"
FOLDER = "City/Strip/Arena"
ASSETS = "/Game/City/Strip/Arena"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PALM = "/Game/Exterior/Props/SM_ext_palm"

G = CP.G                    # street level, -3800
SEED = 6464
N = 96                      # segments round one ring of the bowl (3.75 degrees each)

# ------------------------------------------------------------------ the site
BLOCKS = list(DP.STRIP_ARENA_BLOCKS)
ARENA_BLOCK = BLOCKS[-1] if BLOCKS else "D-S5"          # south of the Strip: arena + forecourt
BAR_BLOCK = BLOCKS[0] if len(BLOCKS) > 1 else ARENA_BLOCK  # north of the Strip: the bar row
AX0, AX1, AY0, AY1 = OP.block(ARENA_BLOCK)               # D-S5: x -52330..-43330, y -58500..-49500
BX0, BX1, BY0, BY1 = OP.block(BAR_BLOCK)                 # D-S4: x -52330..-43330, y -46500..-37500

ARENA_CX = (AX0 + AX1) / 2.0
ARENA_CY = AY0 + 3500.0
ARENA_A = min(3200.0, (AX1 - AX0) / 2.0 - 1300.0)        # bowl semi-axes: 32 m along x, 26 m along y
ARENA_B = min(2600.0, (ARENA_CY - AY0) - 800.0)
ARENA_NORTH = ARENA_CY + ARENA_B                          # the entrance side

HALL_W = 1500.0
HALL_D = 900.0
HALL_H = 800.0
HALL_X0, HALL_X1 = ARENA_CX - HALL_W / 2.0, ARENA_CX + HALL_W / 2.0
HALL_FRONT = ARENA_NORTH + 550.0
HALL_BACK = HALL_FRONT - HALL_D
ENTR_HALF_DEG = 12.0                                     # the bowl's opening behind the hall

PLZ_X0, PLZ_X1 = AX0 + 800.0, AX1 - 800.0
PLZ_Y0, PLZ_Y1 = ARENA_NORTH + 160.0, AY1 - 350.0
PLZ_CELL = 1180.0                                       # paving terrace cell
PLZ_MAX_SLOPE = 260.0                                    # a cell is skipped if its corners differ by more than this

BAR_W, BAR_D = 1150.0, 1200.0                            # a bar's frontage and building depth
PATIO_D = 800.0
BAR_SLOPE = 500.0
STAR_SLOPE = 1200.0                                      # arena footprint: skip the bowl past this

L = []
placed = {}
made = []


def log(msg):
    L.append(str(msg))
    print(str(msg))


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat_list, transforms):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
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
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(),
                                                                  unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    made.append(a)
    return a


class Batch:
    """Queues instances by (key, mesh, material) and turns each queue into one ISM actor at the end."""

    def __init__(self):
        self.q = {}

    def _add(self, key, mesh, mat, t):
        self.q.setdefault((key, mesh, mat.get_name() if mat else "-"), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0))

    def slab(self, key, mat, x0, x1, y0, y1, z0, z1):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        self.box(key, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, x1 - x0, y1 - y0, z1 - z0)

    def cyl(self, key, mat, x, y, z0, z1, r):
        h = abs(z1 - z0)
        if h < 0.01 or r < 0.1:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.1 or ry < 0.1 or rz < 0.1:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, key, path, mat, t):
        self._add(key, path, mat, t)

    def flush(self):
        n = 0
        for (key, mesh, _mn), (mat, ts) in self.q.items():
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
    """A local frame on the ground: +x out of the front face, +y to the left of it, z up from oz."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw)

    def block(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        """An axis-aligned (in the frame) box from its extents."""
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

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
        "stone": make_mat("M_Arenx_Stone", (0.70, 0.70, 0.68), 0.72, 0.0),
        "stone_dark": make_mat("M_Arenx_StoneDark", (0.38, 0.39, 0.40), 0.64, 0.0),
        "paving": make_mat("M_Arenx_Paving", (0.60, 0.60, 0.58), 0.70, 0.0),
        "paving_dark": make_mat("M_Arenx_PavingDark", (0.26, 0.27, 0.28), 0.60, 0.0),
        "concrete": make_mat("M_Arenx_Concrete", (0.54, 0.54, 0.53), 0.85, 0.0),
        "white": make_mat("M_Arenx_White", (0.85, 0.86, 0.86), 0.40, 0.0),
        "white_warm": make_mat("M_Arenx_WhiteWarm", (0.88, 0.86, 0.80), 0.45, 0.0),
        "grey": make_mat("M_Arenx_Grey", (0.55, 0.56, 0.58), 0.52, 0.20),
        "glass": make_mat("M_Arenx_Glass", (0.040, 0.070, 0.090), 0.05, 0.60),
        "glass_lit": make_mat("M_Arenx_GlassLit", (0.10, 0.13, 0.15), 0.07, 0.40, emit=0.5),
        "dark": make_mat("M_Arenx_DarkMetal", (0.042, 0.044, 0.048), 0.36, 0.90),
        "black": make_mat("M_Arenx_Black", (0.012, 0.012, 0.014), 0.50, 0.30),
        "metal": make_mat("M_Arenx_Metal", (0.58, 0.60, 0.62), 0.28, 1.0),
        "roof": make_mat("M_Arenx_Roof", (0.74, 0.75, 0.76), 0.36, 0.25),
        "led_a": make_mat("M_Arenx_LED_A", (1.00, 0.98, 0.94), 0.40, 0.0, emit=5.0),
        "led_b": make_mat("M_Arenx_LED_B", (0.36, 0.74, 1.00), 0.40, 0.0, emit=3.0),
        "led_c": make_mat("M_Arenx_LED_C", (0.06, 0.16, 0.36), 0.50, 0.0, emit=0.7),
        "warm": make_mat("M_Arenx_Warm", (1.00, 0.82, 0.55), 0.50, 0.0, emit=2.6),
        "sign": make_mat("M_Arenx_Sign", (1.00, 0.94, 0.82), 0.40, 0.0, emit=3.0),
        "green": make_mat("M_Arenx_Green", (0.050, 0.140, 0.055), 0.75, 0.0),
        "green2": make_mat("M_Arenx_Green2", (0.080, 0.210, 0.090), 0.75, 0.0),
        "lawn": make_mat("M_Arenx_Lawn", (0.090, 0.170, 0.070), 0.85, 0.0),
        "soil": make_mat("M_Arenx_Soil", (0.030, 0.030, 0.031), 0.95, 0.0),
        "trunk": make_mat("M_Arenx_Trunk", (0.060, 0.060, 0.058), 0.90, 0.0),
    }


# ------------------------------------------------------------------ ground
def ground_at(clear, x, y):
    """Top of what stands at x, y (a downward trace that ignores this job's own actors)."""
    return clear.ground(x, y)


def sample_rect(clear, cx, cy, w, d, n=5):
    """(min, max) ground under a w x d footprint on an n x n grid, or None when any point has no ground."""
    hs = []
    for i in range(n):
        for j in range(n):
            x = cx + (i / (n - 1.0) - 0.5) * w
            y = cy + (j / (n - 1.0) - 0.5) * d
            z = ground_at(clear, x, y)
            if z is None:
                return None
            hs.append(z)
    return min(hs), max(hs)


def sample_ellipse(clear, cx, cy, a, b, n=9):
    """(min, max, count) ground under an ellipse on an n x n grid of its bounding box (outside points skipped)."""
    hs = []
    for i in range(n):
        for j in range(n):
            u = (i / (n - 1.0) - 0.5) * 2.0
            v = (j / (n - 1.0) - 0.5) * 2.0
            if u * u + v * v > 1.0:
                continue
            z = ground_at(clear, cx + u * a, cy + v * b)
            if z is None:
                return None
            hs.append(z)
    if not hs:
        return None
    return min(hs), max(hs), len(hs)


def candidates(rect, w, d):
    """Centres to try for a w x d footprint in a block: the middle first, then toward each side and corner."""
    x0, x1, y0, y1 = rect
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    mx, my = max(0.0, (x1 - x0 - w) / 2.0 - 300.0), max(0.0, (y1 - y0 - d) / 2.0 - 300.0)
    offs = [(0.0, 0.0), (-mx, 0.0), (mx, 0.0), (0.0, -my), (0.0, my),
            (-mx, -my), (-mx, my), (mx, -my), (mx, my),
            (-mx / 2.0, 0.0), (mx / 2.0, 0.0), (0.0, -my / 2.0), (0.0, my / 2.0)]
    return [(cx + dx, cy + dy) for dx, dy in offs]


def find_spot(clear, rect, w, d, n=5):
    """The flattest clear centre for a w x d footprint: (cx, cy, mn, mx, spread) or None."""
    best = None
    for cx, cy in candidates(rect, w, d):
        gs = sample_rect(clear, cx, cy, w, d, n)
        if gs is None:
            continue
        spread = gs[1] - gs[0]
        if best is None or spread < best[4]:
            best = (cx, cy, gs[0], gs[1], spread)
    return best


# ------------------------------------------------------------------ ellipse rings
def ell_seg(cx, cy, a, b, i, n=N):
    """Centre, yaw and length of segment i of the ellipse: a point on it, the tangent's yaw, the arc step."""
    t = 2.0 * math.pi * (i + 0.5) / n
    x = cx + a * math.cos(t)
    y = cy + b * math.sin(t)
    dx, dy = -a * math.sin(t), b * math.cos(t)
    return x, y, math.degrees(math.atan2(dy, dx)), math.hypot(dx, dy) * 2.0 * math.pi / n


def angle_of(i, n=N):
    return math.degrees(2.0 * math.pi * (i + 0.5) / n) % 360.0


def angle_dist(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def ring(batch, key, mat, cx, cy, a, b, z0, z1, thick, n=N, skip=None, overlap=8.0):
    """One continuous ring of short straight boxes round the ellipse (joints overlapped so none is open)."""
    for i in range(n):
        if skip is not None and skip(i):
            continue
        x, y, yaw, seg = ell_seg(cx, cy, a, b, i, n)
        batch.box(key, mat, x, y, (z0 + z1) / 2.0, seg + overlap, thick, z1 - z0, yaw)


# ------------------------------------------------------------------ small parts
def tree(b, M, rng, x, y, gz, scale=1.0, palm=False):
    """A real-enough street tree: trunk, forked limbs, 3-4 leaf crowns (a palm when a palm mesh is there)."""
    h = rng.uniform(650.0, 950.0) * scale
    b.cyl("trunk", M["trunk"], x, y, gz, gz + h * 0.7, rng.uniform(11.0, 16.0) * scale)
    for i in range(3):
        ang = rng.uniform(0.0, 2.0 * math.pi)
        rr = rng.uniform(30.0, 80.0) * scale
        b.ell(("crown1", "crown2", "crown3")[i], (M["green"], M["green2"], M["green"])[i],
              x + math.cos(ang) * rr, y + math.sin(ang) * rr, gz + h * (0.72 + 0.12 * i),
              rng.uniform(90.0, 135.0) * scale, rng.uniform(85.0, 125.0) * scale, rng.uniform(75.0, 110.0) * scale)
    b.cyl("grate", M["dark"], x, y, gz, gz + 4.0, 55.0)


def bench(b, M, x, y, gz, yaw):
    """A modern bench: a stone seat slab on two dark blocks, facing yaw."""
    f = Frame(b, x, y, gz, yaw)
    f.block("bench_seat", M["white"], -22.0, 22.0, -95.0, 95.0, 0.0, 42.0)
    f.block("bench_leg", M["dark"], -14.0, 14.0, -70.0, -40.0, 0.0, 40.0)
    f.block("bench_leg", M["dark"], -14.0, 14.0, 40.0, 70.0, 0.0, 40.0)


def planter(b, M, x, y, gz, w, d, h=50.0, rng=None, shrub=True):
    """A stone planter box with dark soil and clipped shrubs."""
    b.slab("planter", M["stone"], x - w / 2.0, x + w / 2.0, y - d / 2.0, y + d / 2.0, gz, gz + h)
    b.slab("soil", M["soil"], x - w / 2.0 + 10.0, x + w / 2.0 - 10.0, y - d / 2.0 + 10.0, y + d / 2.0 - 10.0,
           gz + h, gz + h + 2.0)
    if shrub and rng is not None:
        for _ in range(max(2, int(w * d / 90000.0))):
            sx = x + rng.uniform(-w * 0.30, w * 0.30)
            sy = y + rng.uniform(-d * 0.30, d * 0.30)
            r = rng.uniform(26.0, 40.0)
            b.ell("shrub", M["green2"] if rng.random() < 0.5 else M["green"], sx, sy, gz + h + r * 0.5,
                  r, r * 0.9, r * 0.65)


def lamp(b, M, x, y, gz, yaw):
    """A slim plaza light mast: pole, lit collar, short arm and a warm head."""
    b.cyl("lamp_base", M["dark"], x, y, gz, gz + 22.0, 20.0)
    b.cyl("lamp_pole", M["metal"], x, y, gz + 22.0, gz + 780.0, 7.0)
    b.cyl("lamp_glow", M["warm"], x, y, gz + 640.0, gz + 652.0, 7.6)
    hx, hy = to_world(x, y, yaw, 60.0, 0.0)
    b.box("lamp_arm", M["dark"], (x + hx) / 2.0, (y + hy) / 2.0, gz + 776.0, 120.0, 10.0, 8.0, yaw)
    b.box("lamp_head", M["dark"], hx, hy, gz + 764.0, 46.0, 22.0, 12.0, yaw)
    b.box("lamp_lens", M["warm"], hx, hy, gz + 757.0, 38.0, 16.0, 3.0, yaw)


def bollard(b, M, x, y, gz):
    b.cyl("bollard", M["dark"], x, y, gz, gz + 88.0, 9.0)
    b.cyl("bollard_glow", M["warm"], x, y, gz + 76.0, gz + 82.0, 9.6)


def table_set(b, M, f, lx, ly, rng, umbrella=False):
    """A café table with three chairs, and sometimes an umbrella."""
    f.cyl("tbl_base", M["dark"], lx, ly, 0.0, 6.0, 24.0)
    f.cyl("tbl_col", M["metal"], lx, ly, 6.0, 70.0, 4.0)
    f.cyl("tbl_top", M["white"], lx, ly, 70.0, 74.0, 36.0)
    for k in range(3):
        ang = math.radians(k * 120.0 + rng.uniform(-18.0, 18.0))
        cxp, cyp = lx + math.cos(ang) * 66.0, ly + math.sin(ang) * 66.0
        cyaw = math.degrees(math.atan2(ly - cyp, lx - cxp))
        f.box("chair_seat", M["grey"], cxp, cyp, 42.0, 38.0, 38.0, 5.0, cyaw)
        f.box("chair_back", M["grey"], *to_world(cxp, cyp, cyaw, -16.0, 0.0), 64.0, 36.0, 5.0, 34.0, cyaw)
        f.cyl("chair_leg", M["dark"], cxp, cyp, 0.0, 42.0, 2.5)
    if umbrella:
        f.cyl("umb_pole", M["metal"], lx, ly, 74.0, 252.0, 2.5)
        f.cyl("umb_canopy", M["white_warm"], lx, ly, 252.0, 260.0, 118.0)
        f.cyl("umb_cap", M["dark"], lx, ly, 260.0, 266.0, 6.0)


def heater(b, M, f, lx, ly):
    f.cyl("heat_base", M["dark"], lx, ly, 0.0, 6.0, 20.0)
    f.cyl("heat_pole", M["metal"], lx, ly, 6.0, 196.0, 4.0)
    f.cyl("heat_head", M["dark"], lx, ly, 196.0, 214.0, 22.0)
    f.cyl("heat_glow", M["warm"], lx, ly, 198.0, 212.0, 18.0)


# ------------------------------------------------------------------ the arena bowl
def build_bowl(clear, batch, M, rng):
    """The oval bowl on its podium, with the entrance opening on the north side. Returns the arena's base z or None."""
    best = find_spot(clear, (AX0 + 300.0, AX1 - 300.0, AY0 + 300.0, AY1 - 300.0), 2 * ARENA_A, 2 * ARENA_B, n=9)
    if best is None:
        log("skip arena: no ground under the bowl footprint")
        return None
    cx, cy, mn, mx, spread = best
    if spread > STAR_SLOPE:
        log(f"skip arena: ground under the bowl varies {spread:.0f} cm (> {STAR_SLOPE:.0f}) at its flattest spot")
        return None
    ent_g = ground_at(clear, cx, cy + ARENA_B + 300.0)
    if ent_g is None:
        ent_g = mx
    base = min(mx + 20.0, ent_g + 480.0)      # keep the entrance stair to a sensible run
    if mx > base + 5.0:
        log(f"note: the hill is {mx - base:.0f} cm above the bowl's base at the back; the bowl is set into it there")
    top_clear = base + 3600.0
    why = clear.blocked_by(cx - ARENA_A - 150.0, cx + ARENA_A + 150.0, cy - ARENA_B - 150.0,
                           cy + ARENA_B + 150.0, mn - 150.0, top_clear, margin=30.0)
    if why is not None:
        log(f"skip arena: its footprint is blocked by {why}")
        return None
    log(f"arena bowl at ({cx:.0f},{cy:.0f}), ground {mn:.0f}..{mx:.0f} (spread {spread:.0f}), base {base:.0f}, "
        f"top {top_clear:.0f}")
    clear.claim(cx - ARENA_A - 150.0, cx + ARENA_A + 150.0, cy - ARENA_B - 150.0, cy + ARENA_B + 150.0,
                mn - 150.0, top_clear)
    a, b = ARENA_A, ARENA_B

    def ent(i):
        return angle_dist(angle_of(i), 90.0) < ENTR_HALF_DEG

    # stone podium with a warm light line, and a shadow gap over it
    ring(batch, "pod", M["stone"], cx, cy, a, b, mn - 150.0, base, 260.0)
    ring(batch, "pod_line", M["warm"], cx, cy, a + 132.0, b + 132.0, base - 10.0, base - 3.0, 8.0)
    ring(batch, "gap", M["black"], cx, cy, a - 40.0, b - 40.0, base, base + 14.0, 40.0)
    # glass, in two rows round a transom; the entrance bay is open behind the hall
    ring(batch, "glass", M["glass_lit"], cx, cy, a - 30.0, b - 30.0, base + 12.0, base + 1155.0, 26.0, skip=ent)
    ring(batch, "glass", M["glass"], cx, cy, a - 30.0, b - 30.0, base + 1205.0, base + 2305.0, 26.0)
    ring(batch, "transom", M["white"], cx, cy, a - 8.0, b - 8.0, base + 1150.0, base + 1215.0, 44.0)
    # dark concourse wall behind the glass (so the bowl reads solid from outside)
    ring(batch, "back", M["dark"], cx, cy, a - 72.0, b - 72.0, base + 14.0, base + 835.0, 46.0, skip=ent)
    ring(batch, "back", M["dark"], cx, cy, a - 72.0, b - 72.0, base + 825.0, base + 2300.0, 46.0)
    # mullions at every joint, white piers every sixth segment
    for i in range(N):
        if ent(i):
            continue
        x, y, yaw, _seg = ell_seg(cx, cy, a - 22.0, b - 22.0, i)
        batch.box("mullion", M["dark"], x, y, base + 1158.0, 9.0, 14.0, 2286.0, yaw)
    for i in range(0, N, 6):
        if ent(i):
            continue
        x, y, yaw, _seg = ell_seg(cx, cy, a + 8.0, b + 8.0, i)
        batch.box("pier", M["white"], x, y, base + 1245.0, 92.0, 130.0, 2470.0, yaw)
    # roof fascia, the LED band (backing, an equaliser graphic, edge lines), the rim and the dome
    ring(batch, "fascia", M["white"], cx, cy, a + 6.0, b + 6.0, base + 2300.0, base + 2460.0, 84.0)
    ring(batch, "led_back", M["black"], cx, cy, a - 34.0, b - 34.0, base + 2455.0, base + 2725.0, 24.0)
    for i in range(N):
        x, y, yaw, seg = ell_seg(cx, cy, a - 16.0, b - 16.0, i)
        hgt = 80.0 + 170.0 * (0.5 + 0.5 * math.sin(i * 0.80) * math.sin(i * 0.27 + 1.7))
        mat = M["led_a"] if hgt > 190.0 else (M["led_b"] if hgt > 130.0 else M["led_c"])
        key = "led_a" if hgt > 190.0 else ("led_b" if hgt > 130.0 else "led_c")
        batch.box(key, mat, x, y, base + 2475.0 + hgt / 2.0, seg - 2.0, 7.0, hgt, yaw)
    ring(batch, "led_line", M["led_a"], cx, cy, a - 10.0, b - 10.0, base + 2466.0, base + 2476.0, 9.0)
    ring(batch, "led_line", M["led_a"], cx, cy, a - 10.0, b - 10.0, base + 2704.0, base + 2714.0, 9.0)
    ring(batch, "rim", M["dark"], cx, cy, a + 20.0, b + 20.0, base + 2718.0, base + 2832.0, 280.0)
    batch.ell("dome", M["roof"], cx, cy, base + 2832.0, a - 100.0, b - 100.0, 620.0)
    ring(batch, "dome_ring", M["grey"], cx, cy, a * 0.62, b * 0.62, base + 3195.0, base + 3205.0, 26.0)
    batch.cyl("crown", M["white"], cx, cy, base + 3380.0, base + 3560.0, 200.0)
    batch.cyl("spire", M["dark"], cx, cy, base + 3560.0, base + 3960.0, 8.0)
    batch.ell("spire_tip", M["warm"], cx, cy, base + 3968.0, 16.0, 16.0, 16.0)
    count("arena_bowl", 1)
    return base


# ------------------------------------------------------------------ the entrance hall
def build_hall(clear, batch, M, base):
    """The main entrance hall and the stair up to it. base: the arena's floor level."""
    if base is None:
        return
    x0, x1 = HALL_X0, HALL_X1
    y1, y0 = HALL_FRONT, HALL_BACK
    fz = base + 4.0
    g = ground_at(clear, (x0 + x1) / 2.0, y1 + 120.0)
    if g is None:
        log("skip entrance hall: no ground in front of it")
        return
    gs = sample_rect(clear, (x0 + x1) / 2.0, (y0 + y1) / 2.0, x1 - x0, y1 - y0)
    mn = gs[0] if gs else g
    why = clear.blocked_by(x0 - 100.0, x1 + 100.0, y0 - 100.0, y1 + 320.0, g, base + HALL_H + 80.0, margin=30.0)
    if why is not None:
        log(f"skip entrance hall: blocked by {why}")
        return
    clear.claim(x0, x1, y0, y1, mn - 100.0, base + HALL_H + 80.0)

    # the floor (a podium down to the ground) and the roof
    batch.slab("hall_floor", M["stone"], x0, x1, y0, y1, mn - 100.0, fz)
    batch.slab("hall_walk", M["stone_dark"], x0 + 50.0, x1 - 50.0, y0 + 50.0, y1 - 10.0, fz - 2.0, fz + 1.0)
    batch.slab("hall_roof", M["white"], x0, x1, y0, y1, base + HALL_H + 4.0, base + HALL_H + 40.0)
    # side and back walls, the back with a wide concourse opening
    for sx0, sx1 in ((x0, x0 + 50.0), (x1 - 50.0, x1)):
        batch.slab("hall_wall", M["white"], sx0, sx1, y0, y1, fz, base + HALL_H + 4.0)
    ox0, ox1 = ARENA_CX - 260.0, ARENA_CX + 260.0
    batch.slab("hall_wall", M["white"], x0 + 50.0, ox0, y0, y0 + 50.0, fz, base + HALL_H + 4.0)
    batch.slab("hall_wall", M["white"], ox1, x1 - 50.0, y0, y0 + 50.0, fz, base + HALL_H + 4.0)
    batch.slab("hall_wall", M["white"], ox0, ox1, y0, y0 + 50.0, base + 620.0, base + HALL_H + 4.0)
    # front: clear glass between mullions, doors in the middle
    gy0, gy1 = y1 - 32.0, y1 - 12.0
    batch.slab("hall_glass", M["glass"], x0 + 50.0, x1 - 50.0, gy0, gy1, fz, base + 560.0)
    for i in range(7):
        mx = x0 + 50.0 + (x1 - x0 - 100.0) * i / 6.0
        batch.slab("hall_mullion", M["dark"], mx - 6.0, mx + 6.0, gy0 - 4.0, gy1 + 4.0, fz, base + 566.0)
    batch.slab("hall_transom", M["dark"], x0 + 50.0, x1 - 50.0, gy0 - 4.0, gy1 + 4.0, base + 418.0, base + 434.0)
    for k in range(4):
        dx = ARENA_CX - 400.0 + k * 200.0
        batch.slab("hall_door", M["glass"], dx + 8.0, dx + 192.0, gy1 - 2.0, gy1 + 6.0, fz, base + 418.0)
        batch.slab("hall_door_frame", M["metal"], dx, dx + 8.0, gy1 - 3.0, gy1 + 8.0, fz, base + 418.0)
    batch.slab("hall_door_frame", M["metal"], ARENA_CX + 392.0, ARENA_CX + 400.0, gy1 - 3.0, gy1 + 8.0, fz, base + 418.0)
    # fascia with the name, the canopy over the doors
    batch.slab("hall_fascia", M["white"], x0 - 60.0, x1 + 60.0, y1 - 40.0, y1 + 14.0, base + 566.0, base + 760.0)
    batch.slab("hall_canopy", M["white"], x0 - 110.0, x1 + 110.0, y1, y1 + 260.0, base + 470.0, base + 502.0)
    batch.slab("hall_canopy_lit", M["warm"], x0 - 90.0, x1 + 90.0, y1 + 10.0, y1 + 240.0, base + 467.0, base + 470.0)
    batch.slab("hall_band", M["dark"], x0 - 60.0, x1 + 60.0, y1 - 20.0, y1 + 18.0, base + 760.0, base + 790.0)
    # interior: lit ceiling panels, two ticket desks, queue posts, the back-wall mark
    for i in range(4):
        for j in range(2):
            px = x0 + 200.0 + i * 340.0
            py = y0 + 220.0 + j * 320.0
            batch.slab("hall_ceil_lit", M["sign"], px, px + 180.0, py, py + 120.0, base + HALL_H - 1.0, base + HALL_H + 3.0)
    for dx in (-320.0, 320.0):
        bx = ARENA_CX + dx
        by = y0 + 240.0
        batch.slab("hall_desk", M["white"], bx - 210.0, bx + 210.0, by - 60.0, by + 60.0, fz, fz + 108.0)
        batch.slab("hall_desk_top", M["dark"], bx - 220.0, bx + 220.0, by - 68.0, by + 68.0, fz + 108.0, fz + 116.0)
        batch.slab("hall_desk_lit", M["warm"], bx - 200.0, bx + 200.0, by + 60.0, by + 64.0, fz + 30.0, fz + 36.0)
    for k in range(5):
        px = ARENA_CX - 300.0 + k * 150.0
        for py in (y0 + 420.0, y0 + 470.0):
            batch.cyl("hall_post", M["metal"], px, py, fz, fz + 96.0, 3.5)
    for k in range(4):
        px = ARENA_CX - 225.0 + k * 150.0
        batch.slab("hall_belt", M["dark"], px, px + 150.0, y0 + 468.0, y0 + 472.0, fz + 86.0, fz + 90.0)
    batch.cyl("hall_mark_ring", M["sign"], ARENA_CX, y0 + 52.0 + 1.0, base + 380.0, base + 500.0, 70.0)
    batch.slab("hall_mark_bar", M["dark"], ARENA_CX - 40.0, ARENA_CX + 40.0, y0 + 52.0, y0 + 54.0,
               base + 380.0, base + 500.0)
    count("entrance_hall", 1)

    # the grand stair up from the forecourt (each step a solid block, so no underside shows)
    d = base - (g + 8.0)
    if d > 16.0:
        n = int(round(d / 15.0))
        run, rise = 32.0, d / n
        for i in range(n):
            sy0 = y1 + run * i
            top = base - rise * i
            bottom = min(g, top - 40.0) - 10.0
            batch.slab("stair", M["stone"], ARENA_CX - 800.0, ARENA_CX + 800.0, sy0, sy0 + run, bottom, top)
        for sxp in (ARENA_CX - 850.0, ARENA_CX + 810.0):
            batch.slab("stair_cheek", M["stone_dark"], sxp, sxp + 40.0, y1, y1 + run * n, g - 20.0, base + 30.0)
        log(f"grand stair: {n} steps, rise {rise:.1f}, run {run:.0f}, from z {g:.0f} to {base:.0f}")


# ------------------------------------------------------------------ the forecourt plaza
def build_plaza(clear, batch, M, rng, base, stair_run):
    """Terraced paving across the forecourt, then furniture on the cells that got paved."""
    tops = {}
    nx = max(1, int(round((PLZ_X1 - PLZ_X0) / PLZ_CELL)))
    ny = max(1, int(round((PLZ_Y1 - PLZ_Y0) / PLZ_CELL)))
    cw, ch = (PLZ_X1 - PLZ_X0) / nx, (PLZ_Y1 - PLZ_Y0) / ny
    stair_y1 = HALL_FRONT + stair_run
    band = M["paving_dark"]
    for i in range(nx):
        for j in range(ny):
            x0, x1 = PLZ_X0 + i * cw, PLZ_X0 + (i + 1) * cw
            y0, y1 = PLZ_Y0 + j * ch, PLZ_Y0 + (j + 1) * ch
            if x0 < ARENA_CX + 850.0 and x1 > ARENA_CX - 850.0 and y0 < stair_y1 and y1 > HALL_FRONT:
                continue                                        # the entrance hall and the stair
            hs = [ground_at(clear, x, y) for x in (x0 + 20.0, (x0 + x1) / 2.0, x1 - 20.0)
                  for y in (y0 + 20.0, (y0 + y1) / 2.0, y1 - 20.0)]
            if any(h is None for h in hs):
                log(f"skip paving cell ({x0:.0f},{y0:.0f}): no ground")
                continue
            mn, mx = min(hs), max(hs)
            if mx - mn > PLZ_MAX_SLOPE:
                log(f"skip paving cell ({x0:.0f},{y0:.0f}): ground varies {mx - mn:.0f} cm")
                continue
            if not clear.is_clear(x0, x1, y0, y1, mn - 10.0, mx + 36.0, margin=20.0, what="paving cell"):
                continue
            top = mx + 6.0
            batch.slab("pave", M["paving"], x0 + 2.0, x1 - 2.0, y0 + 2.0, y1 - 2.0, mn - 160.0, top)
            batch.slab("pave_band", band, x0 + 2.0, x1 - 2.0, y0 + 2.0, y1 - 2.0, top, top + 2.0)
            tops[(i, j)] = top
            count("paving_cell")

    def paved(x, y):
        i = int((x - PLZ_X0) / cw)
        j = int((y - PLZ_Y0) / ch)
        return tops.get((i, j))

    occ = []

    def take(x0, x1, y0, y1):
        for r in occ:
            if x0 < r[1] and r[0] < x1 and y0 < r[3] and r[2] < y1:
                return False
        occ.append((x0, x1, y0, y1))
        return True

    def spot(x, y, w, d, what, h=260.0):
        """Check a furniture footprint at x, y: paved, clear, unclaimed. Claims it when it passes."""
        top = paved(x, y)
        if top is None:
            return None
        if not take(x - w / 2.0, x + w / 2.0, y - d / 2.0, y + d / 2.0):
            return None
        if not clear.is_clear(x - w / 2.0, x + w / 2.0, y - d / 2.0, y + d / 2.0, top, top + h,
                              margin=10.0, what=what):
            return None
        clear.claim(x - w / 2.0, x + w / 2.0, y - d / 2.0, y + d / 2.0, top, top + h)
        return top

    palm_sm = None
    try:
        palm_sm = unreal.load_asset(PALM)
    except Exception:  # noqa: BLE001
        palm_sm = None

    # lamp posts on two lines across the forecourt
    for yy in (PLZ_Y0 + 450.0, PLZ_Y1 - 400.0):
        for k in range(-1, 2):
            x = ARENA_CX + k * 1700.0
            z = spot(x, yy, 60.0, 60.0, "lamp post", h=800.0)
            if z is not None:
                lamp(batch, M, x, yy, z, 0.0 if k <= 0 else 180.0)
                count("lamp_post")
    # palms and trees in pairs off the entrance axis
    for k in (-1, 1):
        x = ARENA_CX + k * 1180.0
        y = PLZ_Y0 + 900.0
        z = spot(x, y, 130.0, 130.0, "palm", h=900.0)
        if z is not None and palm_sm is not None:
            batch.mesh("palm", palm_sm, None, xform(x, y, z, rng.uniform(0.0, 360.0), 1.15, 1.15, 1.15))
            count("palm")
    # planters with trees along the outer edges of the central walk
    for k in (-1, 1):
        for yy in (PLZ_Y0 + 1250.0, PLZ_Y0 + 1900.0, PLZ_Y0 + 2550.0):
            x = ARENA_CX + k * 1450.0
            z = spot(x, yy, 300.0, 300.0, "planter", h=900.0)
            if z is not None:
                planter(batch, M, x, yy, z, 300.0, 300.0, 52.0, rng)
                tree(batch, M, rng, x, yy, z + 52.0, 0.85)
                count("planter")
    # benches facing the walk
    for k in (-1, 1):
        for yy in (PLZ_Y0 + 1550.0, PLZ_Y0 + 2200.0):
            x = ARENA_CX + k * 1000.0
            z = spot(x, yy, 200.0, 60.0, "bench", h=60.0)
            if z is not None:
                bench(batch, M, x, yy, z, 0.0 if k < 0 else 180.0)
                count("bench")
    # bollards along the Strip frontage
    x = PLZ_X0 + 300.0
    while x < PLZ_X1 - 300.0:
        z = paved(x, PLZ_Y1 - 120.0)
        if z is not None and clear.is_clear(x - 20.0, x + 20.0, PLZ_Y1 - 140.0, PLZ_Y1 - 100.0, z, z + 92.0,
                                           margin=5.0):
            bollard(batch, M, x, PLZ_Y1 - 120.0, z)
            count("bollard")
        x += 700.0
    log(f"forecourt: {len(tops)} of {nx * ny} paving cells laid (x {PLZ_X0:.0f}..{PLZ_X1:.0f}, "
        f"y {PLZ_Y0:.0f}..{PLZ_Y1:.0f})")


# ------------------------------------------------------------------ a bar
BAR_NAMES = ["POWER PLAY", "OVERTIME HOUSE", "BLUE LINE TAP", "FULL COURT", "SLAPSHOT",
             "THE FACEOFF", "GRANDSTAND", "THE BULLPEN"]


def build_bar(clear, batch, M, rng, fx, fy, yaw, name, style):
    """One sports bar: the building behind the front line (lx 0), the patio in front of it (+lx).
    fx, fy: the patio's back-centre, at the front face of the building."""
    w, d = BAR_W, BAR_D
    hw = w / 2.0
    r = bar_rect(fx, fy, yaw)
    gs = sample_rect(clear, (r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0, r[1] - r[0], r[3] - r[2])
    if gs is None:
        log(f"skip bar {name}: no ground")
        return False
    if gs[1] - gs[0] > BAR_SLOPE:
        log(f"skip bar {name}: ground varies {gs[1] - gs[0]:.0f} cm (> {BAR_SLOPE:.0f})")
        return False
    base = gs[1] + 15.0
    why = clear.blocked_by(r[0], r[1], r[2], r[3], gs[0] - 50.0, base + 1050.0, margin=30.0)
    if why is not None:
        log(f"skip bar {name}: blocked by {why}")
        return False
    f = Frame(batch, fx, fy, base, yaw)
    clear.claim(r[0], r[1], r[2], r[3], gs[0] - 100.0, base + 1050.0)

    h1, h2 = 400.0, 340.0
    top = h1 + h2
    patio = PATIO_D
    # plinth under building + patio, a terrace slab
    f.block("bar_terrace", M["paving"], -d - 80.0, patio, -hw - 90.0, hw + 90.0, -160.0, 8.0)
    # building
    f.block("bar_body", M["white"] if style % 2 == 0 else M["grey"], -d, 0.0, -hw, hw, 0.0, top)
    f.block("bar_band", M["dark"], -d - 6.0, 4.0, -hw - 6.0, hw + 6.0, h1 - 30.0, h1 + 110.0)
    # ground storey glass front, mullions and doors
    f.block("bar_glass", M["glass_lit"], 1.0, 7.0, -hw + 70.0, hw - 70.0, 10.0, h1 - 34.0)
    for k in range(1, 5):
        mx = -hw + 70.0 + (w - 140.0) * k / 5.0
        f.block("bar_mullion", M["dark"], 6.0, 10.0, mx - 5.0, mx + 5.0, 10.0, h1 - 30.0)
    f.block("bar_door", M["glass"], 5.0, 9.0, -95.0, 95.0, 0.0, 265.0)
    f.block("bar_door_frame", M["metal"], 8.0, 11.0, -100.0, -90.0, 0.0, 270.0)
    f.block("bar_door_frame", M["metal"], 8.0, 11.0, 90.0, 100.0, 0.0, 270.0)
    # sign band and the lit name plate
    f.block("bar_signband", M["black"], 0.0, 12.0, -hw + 60.0, hw - 60.0, h1 - 26.0, h1 + 86.0)
    f.block("bar_sign", M["sign"], 12.0, 16.0, -hw + 110.0, hw - 110.0, h1 - 8.0, h1 + 68.0)
    try:
        ta = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(*to_world(fx, fy, yaw, 20.0, 0.0),
                                                                             base + h1 + 30.0),
                                       unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        tc = ta.text_render
        tc.set_editor_property("text", name)
        tc.set_editor_property("world_size", 34.0)
        tc.set_editor_property("text_render_color", unreal.Color(r=20, g=20, b=24, a=255))
        ta.set_actor_label(P + "bar_name")
        ta.set_folder_path(FOLDER)
        made.append(ta)
    except Exception as e:  # noqa: BLE001
        log(f"bar {name}: name text not made ({e})")
    # awning over the patio edge of the front
    f.block("bar_awning", M["white_warm"], 0.0, 130.0, -hw + 50.0, hw - 50.0, h1 - 44.0, h1 - 30.0)
    f.block("bar_awning_edge", M["dark"], 124.0, 130.0, -hw + 50.0, hw - 50.0, h1 - 50.0, h1 - 30.0)
    # upper storey: white piers and a window band
    f.block("bar_glass", M["glass"], 1.0, 5.0, -hw + 120.0, hw - 120.0, h1 + 160.0, top - 50.0)
    for k in range(5):
        mx = -hw + 60.0 + (w - 120.0) * k / 4.0
        f.block("bar_pier", M["white"], 0.0, 8.0, mx - 7.0, mx + 7.0, h1 + 110.0, top)
    f.block("bar_parapet", M["dark"], -6.0, 8.0, -hw - 10.0, hw + 10.0, top, top + 70.0)
    f.block("bar_roofplant", M["metal"], -d * 0.55, -d * 0.15, -hw * 0.4, hw * 0.4, top + 70.0, top + 170.0)
    f.block("bar_rooflit", M["warm"], -4.0, 6.0, -hw + 40.0, hw - 40.0, top + 70.0, top + 76.0)
    # patio: planter at each end, tables, umbrellas, heaters
    for s in (-1.0, 1.0):
        f.block("patio_planter", M["stone"], 40.0, 140.0, s * (hw + 30.0) - 40.0, s * (hw + 30.0) + 40.0,
                8.0, 56.0)
        f.block("patio_soil", M["soil"], 50.0, 130.0, s * (hw + 30.0) - 30.0, s * (hw + 30.0) + 30.0,
                56.0, 58.0)
        for k in range(2):
            f.ell("shrub", M["green"], 90.0, s * (hw + 30.0) + (k - 0.5) * 26.0, 74.0, 34.0, 28.0, 20.0)
    for k in range(3):
        lx = 240.0 + k * 190.0
        ly = -hw + 230.0 + k * 320.0
        if ly > hw - 230.0:
            break
        table_set(batch, M, f, lx, ly, rng, umbrella=(k % 2 == 0))
    heater(batch, M, f, 120.0, -hw + 120.0)
    heater(batch, M, f, 120.0, hw - 120.0)
    count("bar")
    log(f"bar {name}: at ({fx:.0f},{fy:.0f}) facing {yaw:.0f}, ground {gs[0]:.0f}..{gs[1]:.0f}, base {base:.0f}")
    return True


def bar_rect(fx, fy, yaw):
    """World rectangle of a bar (building + patio) from its frame origin and yaw."""
    hw = BAR_W / 2.0
    pts = [(lx, ly) for lx in (-BAR_D - 80.0, PATIO_D) for ly in (-hw - 90.0, hw + 90.0)]
    wpts = [to_world(fx, fy, yaw, lx, ly) for lx, ly in pts]
    return (min(p[0] for p in wpts), max(p[0] for p in wpts),
            min(p[1] for p in wpts), max(p[1] for p in wpts))


def build_bars(clear, batch, M, rng):
    """Four bars along the forecourt's west and east sides, four along the Strip frontage on D-S4."""
    names = list(BAR_NAMES)
    # --- forecourt sides, facing the plaza (west bars face +x, east bars face -x)
    side_y = [PLZ_Y0 + 900.0, PLZ_Y0 + 2050.0]
    for k, y in enumerate(side_y):
        build_bar(clear, batch, M, rng, PLZ_X0 + 1000.0, y, 0.0, names.pop(0), k)
        build_bar(clear, batch, M, rng, PLZ_X1 - 1000.0, y, 180.0, names.pop(0), k + 1)
    # --- the row along the Strip frontage on D-S4, facing south to the boulevard
    pitch = (BX1 - BX0 - 1600.0) / 4.0
    for k in range(4):
        x = BX0 + 800.0 + pitch * (k + 0.5)
        build_bar(clear, batch, M, rng, x, BY0 + PATIO_D, 270.0, names.pop(0), k)


# ------------------------------------------------------------------ lights
def add_lights(M):
    """A few warm lights where they count: the entrance canopy and the forecourt. No shadows."""
    spots = [("canopy_l", ARENA_CX - 400.0, HALL_FRONT + 140.0, 0, 900.0),
             ("canopy_r", ARENA_CX + 400.0, HALL_FRONT + 140.0, 0, 900.0)]
    n = 0
    for label, x, y, _z, cd in spots:
        z = ground_at(_CLEAR[0], x, y) if _CLEAR[0] is not None else None
        if z is None:
            continue
        try:
            a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z + 560.0))
            c = a.point_light_component
            c.set_editor_property("intensity", cd)
            c.set_editor_property("attenuation_radius", 1800.0)
            c.set_editor_property("light_color", unreal.Color(r=255, g=214, b=160, a=255))
            c.set_editor_property("cast_shadows", False)
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER)
            made.append(a)
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"light {label} not made ({e})")
    log(f"lights: {n} warm point lights, no shadows")


_CLEAR = [None]


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    if sorted(BLOCKS) != sorted(["D-S4", "D-S5"]):
        log(f"note: district_plan.STRIP_ARENA_BLOCKS is {BLOCKS}; the layout is built round {ARENA_BLOCK} "
            f"(arena) and {BAR_BLOCK} (bars)")
    log(f"arena block {ARENA_BLOCK} {AX0:.0f}..{AX1:.0f} x {AY0:.0f}..{AY1:.0f}; "
        f"bar block {BAR_BLOCK} {BX0:.0f}..{BX1:.0f} x {BY0:.0f}..{BY1:.0f}; Strip y -49500..-46500")

    clear = CC.Clearance(own_prefix=P, log=log)
    _CLEAR[0] = clear
    M = build_materials()
    batch = Batch()
    rng = random.Random(SEED)

    base = None
    try:
        base = build_bowl(clear, batch, M, rng)
    except Exception as e:  # noqa: BLE001
        log(f"FAILED on the arena bowl: {e}\n{traceback.format_exc()[-1200:]}")
    stair_run = 0.0
    try:
        g = ground_at(clear, ARENA_CX, HALL_FRONT + 120.0)
        if base is not None and g is not None and base - (g + 8.0) > 16.0:
            stair_run = int(round((base - (g + 8.0)) / 15.0)) * 32.0
        build_hall(clear, batch, M, base)
    except Exception as e:  # noqa: BLE001
        log(f"FAILED on the entrance hall: {e}\n{traceback.format_exc()[-1200:]}")
    try:
        build_plaza(clear, batch, M, rng, base, stair_run)
    except Exception as e:  # noqa: BLE001
        log(f"FAILED on the forecourt: {e}\n{traceback.format_exc()[-1200:]}")
    try:
        build_bars(clear, batch, M, rng)
    except Exception as e:  # noqa: BLE001
        log(f"FAILED on the bars: {e}\n{traceback.format_exc()[-1200:]}")
    try:
        add_lights(M)
    except Exception as e:  # noqa: BLE001
        log(f"FAILED on the lights: {e}\n{traceback.format_exc()[-1200:]}")

    batch.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing")
        + f" ({len(made)} actors)")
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
