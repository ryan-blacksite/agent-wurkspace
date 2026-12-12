"""Job 65, strip_theater: Ryan's Greek theater mid-Strip (label prefix thtx_, folder City/Strip/Theater, new
assets in /Game/City/Strip/Theater).

SWARM.md job 65, word for word:
"On STRIP_THEATER_BLOCK: Ryan's Greek theater, a rentable stage for lectures and performances. A modern open-air
amphitheatre: a semicircle of pale stone tiers (real seat height and depth, aisles and handrails), a stage with a slim
white canopy and a back wall, lighting towers, and a garden round it with olive trees. Seats about 2,000."

SWARM.md's Strip theme (job 36, which also covers 64 and 65):
"The boulevard is the cross street between rows S4 and S5 (y -49500..-46500), from the Paseo west to the west edge
avenue. ... The towers are tall, curved or stepped glass in white, silver and pale grey (no gold, no brown), lit at
night. STRIP_ARENA_BLOCKS and STRIP_THEATER_BLOCK are kept for 64 and 65."

What it builds and where:
- On district_plan.STRIP_THEATER_BLOCK ("B-S5": x -28330..-19330, y -58500..-49500), additions only, inside
  block B-S5, on a stone terrace set on the measured ground (the ground is sampled 5x5 first; the terrace deck sits
  25 cm above the highest sample and its podium reaches below the lowest):
  - the amphitheatre: 19 tiers of pale stone (84 cm tread, 33 cm riser, 42 cm marble seat block), a half circle
    seating about 2,000, three radial aisles with stepped handrails, a top walkway and parapet;
  - the orchestra: a dark polished disc with concentric pale inlays and a centre medallion, a marble rim;
  - the stage house: a marble proskenion with a lit frieze and steps up from the orchestra, a skene wall (the back
    wall) with three recessed doorways, a slim white cantilevered canopy with a warm LED edge and downlights, and
    polished columns;
  - a backstage wing behind the skene with the Strip-side entrance portal (a real recessed doorway, lit, steel
    framed, with its own canopy), dark metal fins;
  - four lighting towers (two at the top of the cavea, two at the stage sides) with warm heads;
  - the forecourt on the Strip side: paving bands, a round fountain with jets, olive trees in stone planters,
    benches, bollard lights, two sign monoliths, and grand steps down to the block edge on the measured ground;
  - a garden round the south and sides with olive trees, a gravel walk, hedges, benches and uplights.
- Look: pale limestone, white marble, dark metal, brushed steel; no browns. Every repeated piece is instanced
  (one InstancedStaticMeshComponent actor per part and material).
- Every spot is checked with city_clear.Clearance before it is built and the site box is claimed after; the garden
  is checked piece by piece. Heights come from downward ground traces, never a guess. A blocked or far too steep
  site is logged and left empty.
- Removes: only trees and shrubs inside its own site (city_clear clear_vegetation=True, each one logged). At the
  start it destroys its own thtx_ actors, so a re-run gives the same result.
- Scripts only: it never opens, runs or saves the Unreal editor or level, never edits the landscape, and adds no
  big assets (the materials it makes are small, in /Game/City/Strip/Theater).

Run in the live editor (PC session only):
    py "Scripts/strip_theater.py"
Log: strip_theater.txt next to this script.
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
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "thtx_"
FOLDER = "City/Strip/Theater"
ASSETS = "/Game/City/Strip/Theater"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

BLOCK = DP.STRIP_THEATER_BLOCK          # "B-S5"
G = CP.G

# ------------------------------------------------------------------ the design (cm, local: origin = orchestra centre, +y = north, toward the Strip)
PLINTH = (-3200.0, 3200.0, -3200.0, 4300.0)   # the stone terrace (x0, x1, y0, y1) in local coords
MAX_SLOPE = 1500.0      # ground range under the terrace it can bridge with retaining walls; more: skip
Z_STEP = 25.0          # terrace deck above the highest ground under it
FOUND = 200.0          # the podium reaches this far below the lowest ground

# orchestra
ORCH_R = 1000.0
ORCH_TOP = 8.0
RIM_W = 20.0
RIM_TOP = 30.0

# cavea (the seating bowl, the south half circle)
ROWS = 19
TREAD = 84.0
RISER = 33.0
R_START = 1080.0
Z_ROW0 = 32.0
BENCH_D = 40.0
BENCH_H = 42.0
SEAT_W = 52.0
AISLES = (210.0, 270.0, 330.0)
AISLE_W = 140.0
SEG_LEN = 150.0        # target length of one curved piece
Z_JIT = 0.6            # neighbouring curved pieces alternate by this much, so no two tops flicker

# top of the cavea
TOP_WALK = 224.0       # walkway width behind the last row
PARAPET_H = 120.0

# stage house
STAGE_Y = 950.0
STAGE_W = 1250.0
STAGE_TOP = 100.0
SKENE_Y = 1700.0
SKENE_W = 1350.0
SKENE_H = 980.0
CANOPY_Z = 860.0
CANOPY_Y0 = 850.0
CANOPY_Y1 = 1900.0
CANOPY_W = 1450.0

# backstage wing
BACK_Y0 = 1960.0
BACK_Y1 = 2760.0
BACK_W = 1500.0
BACK_H = 720.0

L = []
MATS = {}
SEATS = [0]


def log(msg):
    L.append(str(msg))
    print(str(msg))


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z),
                            unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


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
            unreal.MaterialEditingLibrary.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        cur = self.q.setdefault((key, mesh), (mat, []))
        if cur[0] is not mat:
            log(f"WARNING: part {key} used with two materials; the first one wins")
        cur[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0):
        if sx < 0.05 or sy < 0.05 or sz < 0.05:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) "
                    f"{sx:.2f}x{sy:.2f}x{sz:.2f}, skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0))

    def slab(self, key, mat, x0, x1, y0, y1, z0, z1):
        self.box(key, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                 abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))

    def cyl(self, key, mat, x, y, z0, z1, r, pitch=0.0, yaw=0.0):
        h = abs(z1 - z0)
        if h < 0.05 or r < 0.05:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, yaw, pitch, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.05 or ry < 0.05 or rz < 0.05:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def flush(self):
        n = 0
        for (key, mesh), (mat, ts) in self.q.items():
            ism_actor(key, mesh, [mat], ts)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


class Frame:
    """Local frame on the terrace: lx east, ly north, lz up from the terrace deck."""

    def __init__(self, b, ox, oy, oz):
        self.b, self.ox, self.oy, self.oz = b, ox, oy, oz

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0):
        self.b.box(key, mat, self.ox + lx, self.oy + ly, self.oz + lz, sx, sy, sz, yaw, pitch)

    def slab(self, key, mat, x0, x1, y0, y1, z0, z1):
        self.b.slab(key, mat, self.ox + x0, self.ox + x1, self.oy + y0, self.oy + y1, self.oz + z0, self.oz + z1)

    def cyl(self, key, mat, lx, ly, z0, z1, r, pitch=0.0, yaw=0.0):
        self.b.cyl(key, mat, self.ox + lx, self.oy + ly, self.oz + z0, self.oz + z1, r, pitch, yaw)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        self.b.ell(key, mat, self.ox + lx, self.oy + ly, self.oz + lz, rx, ry, rz, yaw)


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
        "stone": make_mat("M_THT_Stone", (0.740, 0.735, 0.720), 0.72),
        "stone2": make_mat("M_THT_StoneDark", (0.420, 0.430, 0.440), 0.65),
        "polished": make_mat("M_THT_Polished", (0.085, 0.088, 0.095), 0.16, metal=0.40),
        "marble": make_mat("M_THT_Marble", (0.860, 0.860, 0.840), 0.38),
        "white": make_mat("M_THT_White", (0.900, 0.900, 0.880), 0.50),
        "concrete": make_mat("M_THT_Concrete", (0.550, 0.550, 0.540), 0.82),
        "gravel": make_mat("M_THT_Gravel", (0.600, 0.590, 0.560), 0.92),
        "dark": make_mat("M_THT_DarkMetal", (0.040, 0.042, 0.045), 0.42, metal=0.85),
        "black": make_mat("M_THT_Black", (0.012, 0.012, 0.014), 0.50, metal=0.30),
        "steel": make_mat("M_THT_Steel", (0.580, 0.590, 0.610), 0.28, metal=1.00),
        "chrome": make_mat("M_THT_Chrome", (0.800, 0.810, 0.830), 0.12, metal=1.00),
        "glass": make_mat("M_THT_Glass", (0.020, 0.035, 0.045), 0.06, metal=0.50),
        "warm": make_mat("M_THT_WarmGlow", (1.000, 0.850, 0.600), 0.40, emit=2.4),
        "cool": make_mat("M_THT_CoolGlow", (0.850, 0.920, 1.000), 0.35, emit=1.8),
        "leaf1": make_mat("M_THT_OliveA", (0.070, 0.100, 0.055), 0.78),
        "leaf2": make_mat("M_THT_OliveB", (0.095, 0.130, 0.070), 0.78),
        "leaf3": make_mat("M_THT_OliveC", (0.052, 0.078, 0.045), 0.82),
        "hedge": make_mat("M_THT_Hedge", (0.030, 0.085, 0.038), 0.80),
        "trunk": make_mat("M_THT_Trunk", (0.105, 0.100, 0.092), 0.90),
        "soil": make_mat("M_THT_Soil", (0.024, 0.024, 0.025), 0.95),
        "water": make_mat("M_THT_Water", (0.020, 0.070, 0.090), 0.05, metal=0.20),
    }


# ------------------------------------------------------------------ curved arcs
def arc_steps(a0, a1, r_mid, seg_len=SEG_LEN):
    """(mid angle in degrees, chord length, index) for short straight pieces covering the arc a0..a1."""
    span = math.radians(a1 - a0)
    n = max(1, int(math.ceil(span * r_mid / seg_len)))
    if span >= 2.0 * math.pi - 1e-3 and n % 2:
        n += 1                      # a closed ring: an even count, so the first and last pieces never share a top
    dth = span / n
    out = []
    for k in range(n):
        th = math.radians(a0) + dth * (k + 0.5)
        out.append((math.degrees(th), 2.0 * r_mid * math.sin(dth / 2.0), k))
    return out


def arc_ring(f, key, mat, r_mid, a0, a1, depth, z0, z1, jitter=Z_JIT):
    """A curved band of short boxes: one ring at radius r_mid, depth thick, z0 to z1 (the top alternates by jitter
    between neighbours so no two tops are coplanar)."""
    n = 0
    for th, chord, k in arc_steps(a0, a1, r_mid):
        dz = jitter if k % 2 else 0.0
        t = math.radians(th)
        f.box(key, mat, r_mid * math.cos(t), r_mid * math.sin(t), (z0 + z1 + dz) / 2.0,
              chord, depth, (z1 - z0) + dz, yaw=th + 90.0)
        n += 1
    return n


def in_aisle(theta_deg, r_mid, extra=0.0):
    for a in AISLES:
        hw = math.degrees((AISLE_W / 2.0 + extra) / max(r_mid, 1.0))
        d = abs((theta_deg - a + 180.0) % 360.0 - 180.0)
        if d < hw:
            return True
    return False


# ------------------------------------------------------------------ trees and small parts
def olive(f, M, rng, lx, ly, z0, scale=1.0):
    """A gnarled olive: a short trunk, two leaning limbs and a loose silver-green crown."""
    h = rng.uniform(150.0, 220.0) * scale
    f.cyl("olive_trunk", M["trunk"], lx, ly, z0, z0 + h * 0.62, rng.uniform(9.0, 13.0) * scale)
    for s in (-1.0, 1.0):
        f.cyl("olive_limb", M["trunk"], lx + s * 8.0, ly, z0 + h * 0.45, z0 + h * 0.45 + 70.0 * scale,
              5.5 * scale, pitch=s * 24.0, yaw=rng.uniform(0.0, 360.0))
    for i in range(6):
        ang = rng.uniform(0.0, 2.0 * math.pi)
        rr = rng.uniform(15.0, 75.0) * scale
        rad = rng.uniform(45.0, 80.0) * scale
        f.ell(("olive_crown1", "olive_crown2", "olive_crown3")[i % 3], M[("leaf1", "leaf2", "leaf3")[i % 3]],
              lx + math.cos(ang) * rr, ly + math.sin(ang) * rr, z0 + h * (0.72 + 0.11 * i),
              rad, rad * rng.uniform(0.8, 1.05), rad * rng.uniform(0.55, 0.75))


def bench(f, M, lx, ly, yaw=0.0):
    f.box("bench_seat", M["stone"], lx, ly, 44.0, 180.0, 50.0, 8.0, yaw)
    for dx in (-70.0, 70.0):
        f.box("bench_leg", M["stone2"], lx + math.cos(math.radians(yaw)) * dx,
              ly + math.sin(math.radians(yaw)) * dx, 20.0, 10.0, 44.0, 40.0, yaw)


def bollard(f, M, lx, ly, z0):
    f.cyl("bollard", M["dark"], lx, ly, z0, z0 + 88.0, 7.0)
    f.cyl("bollard_head", M["warm"], lx, ly, z0 + 88.0, z0 + 96.0, 6.0)


def light_mast(f, M, lx, ly, z0, h):
    f.cyl("mast_base", M["dark"], lx, ly, z0, z0 + 34.0, 17.0)
    f.cyl("mast", M["dark"], lx, ly, z0, z0 + h, 8.0)
    f.box("mast_head", M["dark"], lx, ly, z0 + h + 36.0, 70.0, 44.0, 52.0)
    for k in (-1, 0, 1):
        f.ell("lamp_warm", M["warm"], lx + k * 22.0, ly, z0 + h + 8.0, 9.0, 7.0, 5.0)
    f.ell("lamp_cool", M["cool"], lx, ly, z0 + h + 70.0, 6.0, 6.0, 4.0)


def planter(f, M, rng, lx, ly, z0, size=440.0, with_tree=True):
    s = size / 2.0
    f.box("planter_front", M["stone2"], lx, ly - s + 10.0, z0 + 22.0, size, 20.0, 44.0)
    f.box("planter_back", M["stone2"], lx, ly + s - 10.0, z0 + 22.0, size, 20.0, 44.0)
    f.box("planter_side", M["stone2"], lx - s + 10.0, ly, z0 + 22.0, 20.0, size - 40.0, 44.0)
    f.box("planter_side", M["stone2"], lx + s - 10.0, ly, z0 + 22.0, 20.0, size - 40.0, 44.0)
    f.box("planter_soil", M["soil"], lx, ly, z0 + 36.0, size - 40.0, size - 40.0, 8.0)
    if with_tree:
        olive(f, M, rng, lx, ly, z0 + 36.0, scale=1.05)


# ------------------------------------------------------------------ the cavea (seating bowl)
def build_cavea(f, M):
    z_top = Z_ROW0 + ROWS * RISER
    for i in range(ROWS):
        r0 = R_START + i * TREAD
        rm = r0 + TREAD / 2.0
        zt = Z_ROW0 + i * RISER
        for th, chord, k in arc_steps(180.0, 360.0, rm):
            dz = Z_JIT if k % 2 else 0.0
            t = math.radians(th)
            yaw = th + 90.0
            f.box("tier_step", M["stone"], rm * math.cos(t), rm * math.sin(t), (zt + dz) / 2.0,
                  chord, TREAD, zt + dz, yaw)
            if in_aisle(th, rm, extra=chord / 2.0):
                continue
            rb = r0 + 40.0
            bx, by = rb * math.cos(t), rb * math.sin(t)
            f.box("seat_block", M["marble"], bx, by, zt + dz + BENCH_H / 2.0, chord, BENCH_D,
                  BENCH_H, yaw)
            n = max(1, int(round(chord / SEAT_W)))
            for q in range(1, n):
                off = -chord / 2.0 + chord * q / n
                f.box("seat_div", M["stone2"], bx - math.sin(t) * off, by + math.cos(t) * off,
                      zt + dz + BENCH_H + 1.5, 2.0, BENCH_D - 4.0, 3.0, yaw)
            SEATS[0] += n
    # aisles: edge trims, then stepped handrails down each side
    for a in AISLES:
        for s in (-1.0, 1.0):
            edge = AISLE_W / 2.0 - 4.0
            for i in range(ROWS):
                r0 = R_START + i * TREAD
                rm = r0 + TREAD / 2.0
                zt = Z_ROW0 + i * RISER
                th = a + s * math.degrees(edge / rm)
                t = math.radians(th)
                f.box("aisle_trim", M["stone2"], rm * math.cos(t), rm * math.sin(t), zt + 0.7,
                      5.0, TREAD, 1.4, yaw=th + 90.0)
            for i in range(0, ROWS, 2):
                r0 = R_START + i * TREAD
                zt = Z_ROW0 + i * RISER
                th = a + s * math.degrees(edge / (r0 + 6.0))
                t = math.radians(th)
                f.cyl("rail_post", M["dark"], (r0 + 6.0) * math.cos(t), (r0 + 6.0) * math.sin(t),
                      zt, zt + 96.0, 2.4)
                if i + 2 <= ROWS - 1:
                    r_a = r0 + 6.0
                    r_b = R_START + (i + 2) * TREAD + 6.0
                    z_a = zt + 96.0
                    z_b = Z_ROW0 + (i + 2) * RISER + 96.0
                    dr, dz = r_b - r_a, z_b - z_a
                    ln = math.hypot(dr, dz)
                    pit = math.degrees(math.atan2(dz, dr))
                    th1 = a + s * math.degrees(edge / (r_a + dr / 2.0))
                    t1 = math.radians(th1)
                    rr = r_a + dr / 2.0
                    f.box("rail", M["dark"], rr * math.cos(t1), rr * math.sin(t1), z_a + dz / 2.0,
                          ln, 4.0, 4.0, yaw=th1, pitch=pit)
    # the top walkway, hedge, parapet and its rail
    rw = R_START + ROWS * TREAD + TOP_WALK / 2.0
    arc_ring(f, "top_walk", M["stone"], rw, 180.0, 360.0, TOP_WALK, z_top - RISER, z_top)
    arc_ring(f, "top_hedge", M["hedge"], rw + 70.0, 182.0, 358.0, 60.0, z_top, z_top + 62.0)
    arc_ring(f, "parapet", M["stone"], rw + TOP_WALK / 2.0 + 20.0, 180.0, 360.0, 40.0, z_top, z_top + PARAPET_H)
    arc_ring(f, "parapet_cap", M["stone2"], rw + TOP_WALK / 2.0 + 20.0, 180.0, 360.0, 48.0,
             z_top + PARAPET_H, z_top + PARAPET_H + 10.0)
    arc_ring(f, "parapet_rail", M["dark"], rw + TOP_WALK / 2.0 + 20.0, 180.0, 360.0, 8.0,
             z_top + PARAPET_H + 10.0, z_top + PARAPET_H + 18.0)
    return z_top


# ------------------------------------------------------------------ orchestra
def build_orchestra(f, M):
    f.cyl("orch_floor", M["polished"], 0.0, 0.0, 0.0, ORCH_TOP, ORCH_R)
    f.cyl("orch_inlay", M["marble"], 0.0, 0.0, ORCH_TOP, ORCH_TOP + 1.0, 700.0)
    f.cyl("orch_inlay2", M["polished"], 0.0, 0.0, ORCH_TOP + 1.0, ORCH_TOP + 1.5, 640.0)
    f.cyl("orch_medal_ring", M["stone2"], 0.0, 0.0, ORCH_TOP + 1.5, ORCH_TOP + 3.0, 190.0)
    f.cyl("orch_medal", M["marble"], 0.0, 0.0, ORCH_TOP + 3.0, ORCH_TOP + 5.0, 140.0)
    for k in range(16):
        a = 2.0 * math.pi * k / 16.0
        f.box("orch_star", M["marble"], 850.0 * math.cos(a), 850.0 * math.sin(a), ORCH_TOP + 0.6,
              40.0, 8.0, 1.2, yaw=math.degrees(a))
    arc_ring(f, "orch_rim", M["marble"], ORCH_R + RIM_W / 2.0, 0.0, 360.0, RIM_W, 0.0, RIM_TOP, jitter=0.4)
    arc_ring(f, "orch_glow", M["warm"], ORCH_R + RIM_W + 1.5, 0.0, 360.0, 3.0, 0.0, 8.0, jitter=0.2)


# ------------------------------------------------------------------ stage house
def build_stage(f, M):
    sw = STAGE_W
    f.box("stage_mass", M["marble"], 0.0, (STAGE_Y + SKENE_Y) / 2.0, (STAGE_TOP - 12.0) / 2.0, 2 * sw,
          SKENE_Y - STAGE_Y, STAGE_TOP - 12.0)
    f.box("stage_floor", M["stone"], 0.0, (STAGE_Y + SKENE_Y) / 2.0, STAGE_TOP - 6.0, 2 * sw - 20.0,
          SKENE_Y - STAGE_Y - 20.0, 12.0)
    f.box("stage_base", M["stone2"], 0.0, STAGE_Y - 6.0, 15.0, 2 * sw + 24.0, 24.0, 30.0)
    # the front face: pilasters, a frieze and its lit line
    for q in range(5):
        px = -sw + 240.0 + q * (2 * sw - 480.0) / 4.0
        f.box("stage_pilaster", M["marble"], px, STAGE_Y - 8.0, 55.0, 44.0, 16.0, 110.0)
        f.box("stage_pil_cap", M["stone2"], px, STAGE_Y - 9.0, 114.0, 54.0, 18.0, 8.0)
    f.box("stage_frieze", M["stone2"], 0.0, STAGE_Y - 7.0, 82.0, 2 * sw - 120.0, 14.0, 22.0)
    f.box("stage_litline", M["warm"], 0.0, STAGE_Y - 15.0, 82.0, 2 * sw - 240.0, 4.0, 3.0)
    # steps up from the orchestra
    for k in range(3):
        top = ORCH_TOP + (STAGE_TOP - ORCH_TOP) * (k + 1) / 3.0
        f.box("stage_step", M["marble"], 0.0, STAGE_Y - 40.0 * (3 - k) + 20.0, (ORCH_TOP + top) / 2.0,
              320.0, 40.0, top - ORCH_TOP)

    # skene: back layer (y 1880..1960), front piers (y 1700..1880), lintels over the doorways
    f.box("skene_back", M["marble"], 0.0, 1920.0, SKENE_H / 2.0, 2 * SKENE_W, 80.0, SKENE_H)
    for x0, x1 in ((-SKENE_W, -800.0), (-560.0, -180.0), (180.0, 560.0), (800.0, SKENE_W)):
        f.box("skene_pier", M["marble"], (x0 + x1) / 2.0, 1790.0, SKENE_H / 2.0, x1 - x0, 180.0, SKENE_H)
    f.box("skene_lintel", M["marble"], 0.0, 1790.0, (560.0 + SKENE_H) / 2.0, 360.0, 180.0, SKENE_H - 560.0)
    for x0, x1 in ((-800.0, -560.0), (560.0, 800.0)):
        f.box("skene_lintel2", M["marble"], (x0 + x1) / 2.0, 1790.0, (440.0 + SKENE_H) / 2.0,
              x1 - x0, 180.0, SKENE_H - 440.0)
    # the doorways: dark glass recesses with steel frames
    for x0, x1, zt in ((-180.0, 180.0, 560.0), (-800.0, -560.0, 440.0), (560.0, 800.0, 440.0)):
        f.box("skene_door", M["glass"], (x0 + x1) / 2.0, 1876.0, (STAGE_TOP + zt) / 2.0,
              x1 - x0 - 8.0, 8.0, zt - STAGE_TOP)
        f.box("skene_sill", M["stone2"], (x0 + x1) / 2.0, 1788.0, STAGE_TOP - 6.0, x1 - x0, 186.0, 12.0)
        for zz in (STAGE_TOP + 8.0, zt - 6.0):
            f.box("skene_frame", M["dark"], (x0 + x1) / 2.0, 1694.0, zz, x1 - x0 + 16.0, 14.0, 12.0)
        for xx in (x0 - 2.0, x1 + 2.0):
            f.box("skene_frame_v", M["dark"], xx, 1694.0, (STAGE_TOP + zt) / 2.0, 12.0, 14.0, zt - STAGE_TOP)
    f.box("skene_cornice", M["marble"], 0.0, 1698.0, SKENE_H - 24.0, 2 * SKENE_W + 20.0, 30.0, 48.0)
    f.box("skene_frieze", M["stone2"], 0.0, 1696.0, 720.0, 2 * SKENE_W, 10.0, 18.0)

    # the canopy: a slim white blade on the skene, polished columns at the front
    f.box("canopy", M["white"], 0.0, (CANOPY_Y0 + CANOPY_Y1) / 2.0, CANOPY_Z + 12.0, 2 * CANOPY_W,
          CANOPY_Y1 - CANOPY_Y0, 24.0)
    f.box("canopy_edge", M["dark"], 0.0, CANOPY_Y0 + 5.0, CANOPY_Z + 12.0, 2 * CANOPY_W + 10.0, 10.0, 26.0)
    f.box("canopy_lit", M["warm"], 0.0, CANOPY_Y0 + 14.0, CANOPY_Z - 1.0, 2 * CANOPY_W - 120.0, 4.0, 2.0)
    for q in range(8):
        px = -CANOPY_W + 200.0 + q * (2 * CANOPY_W - 400.0) / 7.0
        for py in (1050.0, 1500.0):
            f.cyl("canopy_down", M["warm"], px, py, CANOPY_Z - 2.0, CANOPY_Z, 6.0)
    for px in (-CANOPY_W + 80.0, CANOPY_W - 80.0):
        for py in (CANOPY_Y0 + 120.0, 1500.0):
            f.cyl("canopy_col", M["chrome"], px, py, 0.0, CANOPY_Z, 9.0)
            f.cyl("canopy_col_base", M["dark"], px, py, 0.0, 12.0, 16.0)
            f.cyl("canopy_col_cap", M["dark"], px, py, CANOPY_Z - 10.0, CANOPY_Z, 14.0)


# ------------------------------------------------------------------ backstage wing and the Strip entrance
def build_backstage(f, M):
    y0, y1, w, h = BACK_Y0, BACK_Y1, BACK_W, BACK_H
    yf = y1 - 100.0                       # the entrance facade line; the doorway recess goes back to the body
    f.box("back_body", M["marble"], 0.0, (y0 + yf) / 2.0, h / 2.0, 2 * w, yf - y0, h)
    # the facade: piers left and right, a lintel over the 600 x 430 opening
    for s in (-1.0, 1.0):
        f.box("back_facade", M["marble"], s * (300.0 + (w - 300.0) / 2.0), (yf + y1) / 2.0, h / 2.0,
              w - 300.0, y1 - yf, h)
    f.box("back_lintel", M["marble"], 0.0, (yf + y1) / 2.0, (430.0 + h) / 2.0, 600.0, y1 - yf, h - 430.0)
    # inside the recess: a lit back wall, glass doors, a floor
    f.box("portal_glow", M["warm"], 0.0, yf + 8.0, 215.0, 580.0, 8.0, 420.0)
    f.box("portal_door", M["glass"], 0.0, yf + 24.0, 200.0, 500.0, 10.0, 400.0)
    for s in (-1.0, 1.0):
        f.box("portal_stile", M["steel"], s * 130.0, yf + 20.0, 200.0, 12.0, 16.0, 400.0)
    f.box("portal_head", M["steel"], 0.0, yf + 20.0, 408.0, 520.0, 16.0, 12.0)
    f.box("portal_floor", M["stone"], 0.0, (y1 + yf) / 2.0, 3.0, 600.0, y1 - yf + 40.0, 6.0)
    f.box("portal_canopy", M["dark"], 0.0, y1 + 80.0, 470.0, 900.0, 180.0, 14.0)
    f.box("portal_canopy_lit", M["warm"], 0.0, y1 + 20.0, 462.0, 820.0, 4.0, 2.0)
    # roof and plant
    f.box("back_roofband", M["dark"], 0.0, (y0 + y1) / 2.0, h + 8.0, 2 * w + 16.0, y1 - y0 + 16.0, 16.0)
    f.box("back_roof", M["concrete"], 0.0, (y0 + y1) / 2.0, h + 18.0, 2 * w - 60.0, y1 - y0 - 60.0, 8.0)
    f.box("back_plant", M["steel"], -600.0, (y0 + y1) / 2.0 + 100.0, h + 55.0, 420.0, 340.0, 70.0)
    # fins on the Strip face, a name band, sconces
    for q in range(6):
        for s in (-1.0, 1.0):
            f.box("back_fin", M["dark"], s * (480.0 + q * 170.0), y1 + 6.0, 360.0, 18.0, 12.0, 720.0)
    f.box("back_band", M["stone2"], 0.0, y1 + 5.0, 640.0, 2 * w - 60.0, 10.0, 40.0)
    f.box("back_band_lit", M["warm"], -420.0, y1 + 11.0, 640.0, 460.0, 2.0, 8.0)
    for s in (-1.0, 1.0):
        f.cyl("sconce", M["warm"], s * 340.0, y1 + 12.0, 330.0, 370.0, 9.0)
        # side entrance on the parodos path
        f.box("back_side_frame", M["dark"], s * (w + 1.0), 2360.0, 190.0, 6.0, 260.0, 380.0)
        f.box("back_side_door", M["glass"], s * (w + 5.0), 2360.0, 170.0, 6.0, 220.0, 340.0)


# ------------------------------------------------------------------ forecourt on the Strip side
def build_forecourt(f, M, rng):
    y0 = BACK_Y1 + 60.0
    f.slab("court_paving", M["stone"], -3130.0, 3130.0, y0, PLINTH[3] - 80.0, 0.0, 4.0)
    yy = y0 + 300.0
    while yy < PLINTH[3] - 200.0:
        f.slab("court_band", M["stone2"], -3130.0, 3130.0, yy, yy + 60.0, 0.0, 6.0)
        yy += 500.0
    # the fountain on the axis
    fy = 3520.0
    f.cyl("fount_basin", M["stone"], 0.0, fy, 0.0, 18.0, 280.0)
    f.cyl("fount_water", M["water"], 0.0, fy, 18.0, 20.0, 250.0)
    f.cyl("fount_pedestal", M["marble"], 0.0, fy, 20.0, 70.0, 55.0)
    for k in range(5):
        a = 2.0 * math.pi * k / 5.0
        f.cyl("fount_jet", M["water"], 60.0 * math.cos(a), fy + 60.0 * math.sin(a), 20.0, 118.0, 7.0)
    f.cyl("fount_jet_c", M["water"], 0.0, fy, 70.0, 165.0, 8.0)
    # olive planters, benches, bollards, masts
    for sx in (-1.0, 1.0):
        for py in (3120.0, 3900.0):
            planter(f, M, rng, sx * 2450.0, py, 0.0)
        bench(f, M, sx * 2900.0, 3520.0, yaw=90.0)
        bench(f, M, sx * 1600.0, 3000.0)
        bench(f, M, sx * 1600.0, 4040.0)
        f.cyl("court_mast", M["dark"], sx * 2900.0, 4160.0, 0.0, 640.0, 6.0)
        f.ell("court_mast_head", M["warm"], sx * 2900.0, 4160.0, 660.0, 12.0, 12.0, 10.0)
    for q in range(-3, 4):
        bollard(f, M, q * 700.0, PLINTH[3] - 180.0, 4.0)
    # two sign monoliths flanking the way to the steps
    for sx in (-1.0, 1.0):
        f.box("sign_body", M["stone"], sx * 2200.0, 4180.0, 110.0, 420.0, 60.0, 220.0)
        f.box("sign_band", M["dark"], sx * 2200.0, 4146.0, 160.0, 380.0, 6.0, 50.0)
        f.box("sign_band_lit", M["warm"], sx * 2200.0, 4142.0, 160.0, 320.0, 2.0, 6.0)
    # garden strips inside the terrace edges
    for sx in (-1.0, 1.0):
        for py in (-1500.0, 400.0, 2300.0):
            planter(f, M, rng, sx * 2900.0, py, 0.0, size=380.0)


MAX_FRONT_STEPS = 6     # the 200 cm from the terrace front to the block edge holds six 30 cm treads
MAX_RISE = 18.0


def front_step_count(drop):
    """Risers needed to get from the terrace down a drop of this many cm (none under 21 cm)."""
    return 0 if drop < 21.0 else int(math.ceil(drop / MAX_RISE))


def build_front_steps(f, M, g_edge, g_low, base_z):
    """Grand steps from the terrace front down to the block edge, on the measured ground (local z here).
    The risers split the whole drop evenly, so the last tread lands on the ground."""
    drop = base_z - g_edge
    n = front_step_count(drop)
    if n <= 0:
        log(f"front steps: ground at the front edge is {drop:.0f} cm below the terrace, no step needed")
        return 0
    rise = drop / n
    bot = g_low - base_z - 80.0        # local z of the steps' foot, below the lowest ground they span
    for k in range(n):
        top = -rise * (k + 1)
        f.box("front_step", M["stone"], 0.0, PLINTH[3] + 15.0 + 30.0 * k, (top + bot) / 2.0,
              3000.0, 30.0, top - bot)
    log(f"front steps: {n} steps of {rise:.0f} cm down {drop:.0f} cm to the ground at the block edge")
    return n


# ------------------------------------------------------------------ garden round it
def garden_spot(clear, x, y, hx, hy, h, what):
    """Ground height at a garden spot, checked and claimed; None when there is no ground or it is not clear."""
    gz = clear.ground(x, y)
    if gz is None:
        log(f"garden: skip {what} at ({x:.0f},{y:.0f}): no ground")
        return None
    if not clear.is_clear(x - hx, x + hx, y - hy, y + hy, gz, gz + h, what=what):
        return None
    if not clear.claim(x - hx, x + hx, y - hy, y + hy, gz, gz + h):
        return None
    return gz


def build_garden(clear, batch, M, rng, ox, oy):
    """Olive trees, a gravel walk, hedges, benches and uplights on the natural ground round the terrace."""
    trees = 0
    spots = [(ox - 3900.0 + q * 1300.0, oy - 3800.0) for q in range(7)]
    spots += [(ox + sx * 3750.0, oy - 2600.0 + q * 1300.0) for q in range(6) for sx in (-1.0, 1.0)]
    for tx, ty in spots:
        gz = garden_spot(clear, tx, ty, 130.0, 130.0, 500.0, "olive tree")
        if gz is None:
            continue
        olive(Frame(batch, tx, ty, gz), M, rng, 0.0, 0.0, 0.0)
        trees += 1
    n_path = 0
    for q in range(13):
        px, py = ox + (q - 6) * 620.0, oy - 4300.0
        gz = garden_spot(clear, px, py, 280.0, 120.0, 6.0, "garden path")
        if gz is None:
            continue
        batch.slab("garden_path", M["gravel"], px - 280.0, px + 280.0, py - 120.0, py + 120.0, gz - 3.0, gz + 3.0)
        n_path += 1
    hedges = 0
    for q in range(6):
        hx, hy = ox - 3300.0 + q * 1320.0, oy - 3350.0
        gz = garden_spot(clear, hx, hy, 600.0, 30.0, 56.0, "garden hedge")
        if gz is None:
            continue
        batch.box("garden_hedge", M["hedge"], hx, hy, gz + 28.0, 1200.0, 60.0, 56.0)
        hedges += 1
    for q in range(5):
        for sx in (-1.0, 1.0):
            hx, hy = ox + sx * 3400.0, oy - 2400.0 + q * 1400.0
            gz = garden_spot(clear, hx, hy, 30.0, 600.0, 56.0, "garden hedge")
            if gz is None:
                continue
            batch.box("garden_hedge", M["hedge"], hx, hy, gz + 28.0, 60.0, 1200.0, 56.0)
            hedges += 1
    benches = 0
    for q in range(4):
        bx, by = ox - 3000.0 + q * 2000.0, oy - 3600.0
        gz = garden_spot(clear, bx, by, 100.0, 40.0, 60.0, "garden bench")
        if gz is None:
            continue
        bench(Frame(batch, bx, by, gz), M, 0.0, 0.0)
        benches += 1
    lights = 0
    for q in range(6):
        ux, uy = ox - 3300.0 + q * 1320.0, oy - 3260.0
        gz = garden_spot(clear, ux, uy, 8.0, 8.0, 14.0, "garden uplight")
        if gz is None:
            continue
        batch.cyl("up_light", M["warm"], ux, uy, gz, gz + 14.0, 5.0)
        lights += 1
    log(f"garden: {trees} olive trees, {n_path} gravel slabs, {hedges} hedges, {benches} benches, {lights} uplights")


# ------------------------------------------------------------------ run
def run():
    global MATS
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    bx0, bx1, by0, by1 = OP.block(BLOCK)
    ox, oy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    log(f"job 65 strip_theater on {BLOCK} ({bx0:.0f}..{bx1:.0f}, {by0:.0f}..{by1:.0f}); "
        f"theater origin ({ox:.0f}, {oy:.0f}), +y toward the Strip")

    clear = CC.Clearance(own_prefix=P, log=log, clear_vegetation=True)

    # ----- the ground under the terrace
    w = PLINTH[1] - PLINTH[0]
    d = PLINTH[3] - PLINTH[2]
    cx = ox + (PLINTH[0] + PLINTH[1]) / 2.0
    cy = oy + (PLINTH[2] + PLINTH[3]) / 2.0
    hs = [clear.ground(cx + (i / 4.0 - 0.5) * w, cy + (j / 4.0 - 0.5) * d) for i in range(5) for j in range(5)]
    known = [h for h in hs if h is not None]
    if not known:
        log(f"WARNING: no ground under the terrace (all traces empty); using the plan ground {G:.0f}")
        known = [G]
    g_min, g_max = min(known), max(known)
    if g_max - g_min > MAX_SLOPE:
        log(f"skip: ground under the terrace varies {g_max - g_min:.0f} cm (> {MAX_SLOPE:.0f}), too steep")
        return
    if g_max - g_min > OP.SLOPE_BUILD:
        log(f"note: ground varies {g_max - g_min:.0f} cm (> {OP.SLOPE_BUILD:.0f}): the terrace becomes a "
            f"retaining podium; its foundation handles the walls")
    base = g_max + Z_STEP
    bot = g_min - FOUND
    log(f"ground under the terrace {g_min:.0f}..{g_max:.0f} (plan ground {G:.0f}); terrace deck z {base:.0f}")

    # ----- can the front steps reach the ground at the Strip edge?
    edge_samples = [clear.ground(ox + dx, oy + PLINTH[3] + 150.0) for dx in (-1400.0, 0.0, 1400.0)]
    known_edge = [g for g in edge_samples if g is not None]
    if known_edge and front_step_count(base - min(known_edge)) > MAX_FRONT_STEPS:
        log(f"skip: the Strip edge is {base - min(known_edge):.0f} cm below the terrace, more than "
            f"{MAX_FRONT_STEPS} steps can climb in the room to the block edge; nothing built")
        return

    # ----- is the site clear?
    if not clear.is_clear(ox + PLINTH[0], ox + PLINTH[1], oy + PLINTH[2], oy + PLINTH[3], bot,
                          base + 1900.0, what="theater terrace"):
        log("skip: the theater site is not clear; nothing built")
        return
    if not clear.claim(ox + PLINTH[0], ox + PLINTH[1], oy + PLINTH[2], oy + PLINTH[3], bot, base + 1900.0):
        log("skip: trees on the theater site couldn't be removed; nothing built")
        return

    MATS = build_materials()
    batch = Batch()
    f = Frame(batch, ox, oy, base)
    rng = random.Random(CP.seed(BLOCK))

    # the terrace: a podium from below the lowest ground up to the deck, with a granite curb
    f.box("terrace", MATS["stone"], 0.0, (PLINTH[2] + PLINTH[3]) / 2.0, (bot - base) / 2.0,
          PLINTH[1] - PLINTH[0], PLINTH[3] - PLINTH[2], base - bot)
    for x0, x1, y0, y1 in ((PLINTH[0], PLINTH[1], PLINTH[2], PLINTH[2] + 40.0),
                          (PLINTH[0], PLINTH[1], PLINTH[3] - 40.0, PLINTH[3]),
                          (PLINTH[0], PLINTH[0] + 40.0, PLINTH[2], PLINTH[3]),
                          (PLINTH[1] - 40.0, PLINTH[1], PLINTH[2], PLINTH[3])):
        f.slab("terrace_curb", MATS["stone2"], x0, x1, y0, y1, 0.0, 12.0)

    # parodos paving either side of the stage house, from the forecourt round to the orchestra
    for sx in (-1.0, 1.0):
        f.slab("parodos", MATS["stone"], sx * 1360.0, sx * 2600.0, 20.0, BACK_Y1, 0.0, 6.0)

    z_top = build_cavea(f, MATS)
    build_orchestra(f, MATS)
    build_stage(f, MATS)
    build_backstage(f, MATS)
    build_forecourt(f, MATS, rng)

    # lighting towers: two at the top of the cavea, two at the stage sides
    for a in (195.0, 345.0):
        t = math.radians(a)
        rr = R_START + ROWS * TREAD + TOP_WALK * 0.5
        light_mast(f, MATS, rr * math.cos(t), rr * math.sin(t), z_top, 1000.0)
    for sx in (-1.0, 1.0):
        light_mast(f, MATS, sx * 1750.0, 700.0, 6.0, 950.0)

    # grand steps at the Strip edge, on the ground measured before the build
    if not known_edge:
        log("front steps: no ground at the block edge; none built")
    else:
        build_front_steps(f, MATS, min(known_edge), min(known_edge), base)

    batch.flush()

    # the garden on the natural ground round it, checked piece by piece
    garden_batch = Batch()
    build_garden(clear, garden_batch, MATS, rng, ox, oy)
    garden_batch.flush()

    log(f"cavea: {ROWS} tiers, about {SEATS[0]} seats; top of the seating z {base + z_top:.0f}")
    log(f"skipped {clear.skipped} spots that were not clear; cleared {clear.cleared} tree/shrub pieces in the way")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
unreal.log("STRIPTHEATER " + " | ".join(L)[-1500:])
