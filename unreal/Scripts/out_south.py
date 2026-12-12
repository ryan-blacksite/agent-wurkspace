"""out_south: the South district, new blocks south of the downtown grid (job 36 of the office swarm).

SWARM.md job 36, the district brief (35-39):
"Each fills its own blocks (outskirts_plan.district_blocks("<district>")) with a mix close to outskirts_plan.MIX:
mid-rise, housing, shops, at least one park, at least one 4-6 deck garage. Keep buildings EDGE_KEEP inside the block
line. Pick each block's use with outskirts_plan.seed(block). Leave a block empty (logged) rather than force a building
onto steep or blocked ground."

Ryan (Dec 11): "Get all those agents working on shit in the city. I want to blast the fuck out of it to make it grow.
Don't tear anything down. Just add new shit where needed. Outskirts of the city to expand the city."

What it builds (prefix osoux_, folder City/Outskirts/South, new materials in /Game/City/Outskirts/South,
named M_OutS_*):
- The nine blocks of outskirts_plan.DISTRICTS["south"] (A-D x S4-S6): three mid-rise towers (6-14 floors, one with a
  setback), three housing blocks (a courtyard block of 4-8 floors, or a row of six townhouses with gardens), one shop
  block (a strip with a car park and a cafe, or a glass market hall), one park (lawns, paths, trees, benches, a
  playground and a fountain) and one 4-6 deck parking garage.
- Nothing is graded. Each footprint is traced 5 x 5 and skipped when the ground under it varies by more than
  SLOPE_BUILD or there is no ground. A building sits on a stone plinth from the lowest ground under its footprint, up to
  Z_STEP above the highest, so nothing floats or sinks.
- Every spot is checked with city_clear.Clearance before anything is placed, and claimed after. Anything blocked is
  skipped and logged. A block that fails is left empty and logged.
- Additions only. The only actors it destroys are its own osoux_ actors, on a re-run. Removes: nothing.
- Instanced: one actor per part per material across the district, so the actor count stays low.

Run in the live editor (PC session only, after job 34 out_roads):
    py "Scripts/out_south.py"
Log: out_south.txt next to this script.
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

P = "osoux_"
DISTRICT = "south"
FOLDER = "City/Outskirts/South"
ASSETS = "/Game/City/Outskirts/South"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

LOT = 4500.0           # mid-rise, housing and garage footprint (45 m square)
LOT_SHOP = 4200.0      # shops footprint (42 m square)
PLINTH_RIM = 150.0     # the plinth runs this far past the footprint on every side
PLINTH_DEPTH = 100.0   # the plinth starts this far under the lowest ground
Z_STEP = 20.0          # the plinth top sits this far above the highest ground under the footprint
TOP_CLAIM = 6200.0     # height claimed above the plinth top (14 storeys and roof plant fit)
FH = 380.0             # mid-rise floor to floor
HFH = 350.0            # housing floor to floor
GROUND_MAX = 50000.0   # a ground hit above this is the sky or a stray hit, not land

L = []
placed = {}
skipped = {}
MATS = {}

# key: (rgb, roughness, metallic, emissive strength or None). Whites, greys, glass, metal, dark greys and blacks.
# Greens are for planting only; there are no browns anywhere.
MAT_SPECS = {
    "stone": ((0.46, 0.47, 0.48), 0.85, 0.0, None),
    "concrete": ((0.62, 0.63, 0.63), 0.80, 0.0, None),
    "white": ((0.80, 0.80, 0.79), 0.50, 0.0, None),
    "grey": ((0.52, 0.54, 0.56), 0.55, 0.05, None),
    "panel": ((0.68, 0.69, 0.70), 0.50, 0.10, None),
    "glass": ((0.05, 0.09, 0.11), 0.06, 0.40, None),
    "lobby": ((0.85, 0.87, 0.88), 0.30, 0.0, 0.9),
    "lit": ((0.95, 0.95, 0.93), 0.40, 0.0, 2.2),
    "dark": ((0.05, 0.05, 0.055), 0.40, 0.80, None),
    "black": ((0.012, 0.012, 0.014), 0.50, 0.30, None),
    "metal": ((0.60, 0.61, 0.63), 0.30, 1.00, None),
    "green": ((0.06, 0.13, 0.06), 0.75, 0.0, None),
    "lawn": ((0.10, 0.18, 0.08), 0.85, 0.0, None),
    "water": ((0.03, 0.08, 0.11), 0.05, 0.10, None),
}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def skip(what, category, detail):
    skipped[category] = skipped.get(category, 0) + 1
    log(f"skip {what}: {detail}")


# ------------------------------------------------------------------ materials
def make_mat(key, rgb, rough, metal, emit):
    name = "M_OutS_" + key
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
    return {k: make_mat(k, *spec) for k, spec in MAT_SPECS.items()}


# ------------------------------------------------------------------ instancing
def xform(x, y, z, yaw, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def ism_actor(label, mesh, mat, transforms):
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Pieces grouped by (part label, mesh, material name); flush() makes one instanced actor per group."""

    def __init__(self):
        self.q = {}

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)

    def _add(self, label, mesh, mat, t):
        self.q.setdefault((label, mesh, mat), []).append(t)

    def box(self, label, mat, x, y, z, sx, sy, sz, yaw=0.0):
        self._add(label, CUBE, mat, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mat, x, y, z0, z1, r):
        h = z1 - z0
        if h < 1.0 or r < 1.0:
            return
        self._add(label, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, label, mat, x, y, z, rx, ry, rz, yaw=0.0):
        self._add(label, SPHERE, mat, xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0))

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n_act = 0
        for i, ((label, mesh, mat), ts) in enumerate(sorted(self.q.items())):
            try:
                ism_actor(f"{label}_{i:03d}", mesh, MATS[mat], ts)
                n_act += 1
            except Exception as e:  # noqa: BLE001
                log(f"FAILED to place {label} ({len(ts)} pieces): {e}")
        log(f"instanced {self.count()} pieces in {n_act} actors")
        self.q = {}


def rot2(yaw, dx, dy):
    r = math.radians(yaw)
    return math.cos(r) * dx - math.sin(r) * dy, math.sin(r) * dx + math.cos(r) * dy


class Frame:
    """A local frame on (ox, oy, oz): lx forward (+x), ly left (+y), lz up, all in cm, turned by yaw."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        x, y = rot2(self.yaw, lx, ly)
        return self.ox + x, self.oy + y

    def box(self, label, mat, lx, ly, lz, sx, sy, sz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw)

    def cyl(self, label, mat, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mat, x, y, self.oz + z0, self.oz + z1, r)


# ------------------------------------------------------------------ ground
def ground_z(clear, x, y):
    z = clear.ground(x, y)
    if z is None or z > GROUND_MAX or z < -GROUND_MAX:
        return None
    return z


def ground_grid(clear, cx, cy, span, n=5):
    """(lowest, highest) ground over an n x n grid across a square of side span centred at cx, cy; None if any miss."""
    lo = hi = None
    for i in range(n):
        for j in range(n):
            z = ground_z(clear, cx + (i / (n - 1.0) - 0.5) * span, cy + (j / (n - 1.0) - 0.5) * span)
            if z is None:
                return None
            lo = z if lo is None else min(lo, z)
            hi = z if hi is None else max(hi, z)
    return lo, hi


def pad(b, label, mat, x, y, sx, sy, lo, hi, top):
    """A solid slab from under the lowest ground up to `top` above the highest, so it never floats or sinks."""
    z0, z1 = lo - PLINTH_DEPTH, hi + top
    b.box(label, mat, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0)


# ------------------------------------------------------------------ small parts
def car(f, lx, ly, z0, yaw, paint):
    """A car on wheels resting at z0 (local): 4.4 m long, 1.85 m wide, 1.6 m tall."""
    for dx, dy in ((-150.0, -78.0), (-150.0, 78.0), (150.0, -78.0), (150.0, 78.0)):
        px, py = rot2(yaw, dx, dy)
        f.box("car_wheel", "black", lx + px, ly + py, z0 + 35.0, 70.0, 26.0, 70.0, yaw)
    f.box("car_body", paint, lx, ly, z0 + 70.0, 440.0, 185.0, 60.0, yaw)
    px, py = rot2(yaw, -20.0, 0.0)
    f.box("car_cabin", "glass", lx + px, ly + py, z0 + 130.0, 240.0, 160.0, 60.0, yaw)


def bench(b, x, y, z0, yaw):
    """A park bench, seat 1.8 m long. Its backrest is on its local -y side, so yaw 180 faces it to +y."""
    def at(dx, dy, z, sx, sy, sz, mat, label):
        px, py = rot2(yaw, dx, dy)
        b.box(label, mat, x + px, y + py, z, sx, sy, sz, yaw)

    at(0.0, 0.0, z0 + 42.0, 180.0, 42.0, 6.0, "grey", "bench_seat")
    at(0.0, -22.0, z0 + 74.0, 180.0, 6.0, 52.0, "grey", "bench_back")
    for dx in (-75.0, 75.0):
        at(dx, 0.0, z0 + 20.0, 8.0, 42.0, 40.0, "dark", "bench_leg")


def tree(b, rng, x, y, z, h):
    """A tree on ground z: a dark trunk and a crown of loose leaf clusters (not one ball)."""
    b.cyl("tree_trunk", "dark", x, y, z - 30.0, z + 0.55 * h, rng.uniform(10.0, 14.0))
    for _ in range(rng.randint(5, 7)):
        a = rng.uniform(0.0, 2.0 * math.pi)
        r = rng.uniform(0.0, 110.0)
        b.ell("tree_crown", "green", x + math.cos(a) * r, y + math.sin(a) * r, z + h * rng.uniform(0.6, 0.9),
              rng.uniform(70.0, 110.0), rng.uniform(70.0, 110.0), rng.uniform(55.0, 85.0))


def plinth(f, fw, mn, base):
    z_low = mn - PLINTH_DEPTH - base           # negative: the plinth bottom, under the lowest ground
    f.box("plinth", "stone", 0.0, 0.0, z_low / 2.0, fw, fw, -z_low)


# ------------------------------------------------------------------ mid-rise
def facade(f, s, z0, n, lobby):
    """n floors of an s x s tier from z0: glass floors between white bands, dark fins, a glass lobby at the bottom."""
    for k in range(n):
        z = z0 + k * FH
        if k == 0 and lobby:
            f.box("mr_lobby", "lobby", 0.0, 0.0, z + (FH - 30.0) / 2.0, s + 16.0, s + 16.0, FH - 30.0)
            continue
        gz, gh = z + FH / 2.0, FH - 70.0
        for sgn in (-1.0, 1.0):
            f.box("mr_glass", "glass", sgn * (s / 2.0 + 8.0), 0.0, gz, 12.0, s - 240.0, gh)
            f.box("mr_glass", "glass", 0.0, sgn * (s / 2.0 + 8.0), gz, s - 240.0, 12.0, gh)
    for k in range(1, n + 1):
        f.box("mr_band", "white", 0.0, 0.0, z0 + k * FH, s + 12.0, s + 12.0, 30.0)
    top = z0 + n * FH
    nf = int((s - 600.0) / 400.0) + 1
    step = (s - 600.0) / (nf - 1)
    # fins stand on the plinth (or the tier below) and stop 30 cm under the floor band
    fin_z, fin_h = (z0 + top - 30.0) / 2.0, top - z0 - 30.0
    for i in range(nf):
        t = -(s - 600.0) / 2.0 + i * step
        for sgn in (-1.0, 1.0):
            f.box("mr_fin", "dark", sgn * (s / 2.0 + 19.0), t, fin_z, 10.0, 16.0, fin_h)
            f.box("mr_fin", "dark", t, sgn * (s / 2.0 + 19.0), fin_z, 16.0, 10.0, fin_h)


def b_midrise(f, rng, s, n):
    tiers = [(s, 0, n)]
    if n >= 10 and rng.random() < 0.5:
        # a setback: the lower floors on the full plan, the top three floors on two thirds of it
        tiers = [(s, 0, n - 3), (s * 0.66, n - 3, 3)]
    top_s, top_z = s, 0.0
    for i, (ts, k0, nf) in enumerate(tiers):
        z0 = k0 * FH
        f.box("mr_body", "panel", 0.0, 0.0, z0 + nf * FH / 2.0, ts, ts, nf * FH)
        facade(f, ts, z0, nf, lobby=(i == 0))
        top_s, top_z = ts, z0 + nf * FH
    f.box("mr_parapet", "dark", 0.0, 0.0, top_z + 60.0, top_s + 40.0, top_s + 40.0, 120.0)
    f.box("mr_plant", "metal", top_s * 0.18, top_s * 0.15, top_z + 180.0, 520.0, 420.0, 120.0)
    f.box("mr_duct", "grey", -top_s * 0.20, -top_s * 0.16, top_z + 180.0, 360.0, 300.0, 120.0)
    f.cyl("mr_tank", "white", -top_s * 0.22, top_s * 0.24, top_z + 120.0, top_z + 420.0, 150.0)


# ------------------------------------------------------------------ housing
def b_housing_court(f, rng, s, n):
    """A ring of four wings round a planted courtyard, n floors high."""
    wing = 1200.0
    h = n * HFH
    inner = s / 2.0 - wing
    wings = [(0.0, s / 2.0 - wing / 2.0, s, wing), (0.0, -s / 2.0 + wing / 2.0, s, wing),
             (s / 2.0 - wing / 2.0, 0.0, wing, s - 2 * wing), (-s / 2.0 + wing / 2.0, 0.0, wing, s - 2 * wing)]
    for i, (cx, cy, sx, sy) in enumerate(wings):
        f.box("hs_body", "white" if i % 2 == 0 else "grey", cx, cy, h / 2.0, sx, sy, h)
        for k in range(1, n + 1):
            f.box("hs_band", "panel", cx, cy, k * HFH, sx + 12.0, sy + 12.0, 30.0)
        for k in range(n):
            gz, gh = k * HFH + HFH / 2.0, HFH - 70.0
            for sgn in (-1.0, 1.0):
                if sx >= sy:
                    # long along x: the courtyard face stops short of the east and west wings
                    outer = sgn * cy > 0
                    length = sx - 300.0 if outer else sx - 2 * wing - 300.0
                    f.box("hs_glass", "glass", cx, cy + sgn * (sy / 2.0 + 8.0), gz, length, 12.0, gh)
                else:
                    f.box("hs_glass", "glass", cx + sgn * (sx / 2.0 + 8.0), cy, gz, 12.0, sy - 300.0, gh)
    f.box("hs_lawn", "lawn", 0.0, 0.0, 3.0, 2 * (inner - 100.0), 2 * (inner - 100.0), 6.0)
    for _ in range(3):
        lx, ly = rng.uniform(-600.0, 600.0), rng.uniform(-600.0, 600.0)
        x, y = f.world(lx, ly)
        tree(f.b, rng, x, y, f.oz + 6.0, rng.uniform(600.0, 850.0))
    f.box("hs_plant", "metal", 0.0, s / 2.0 - wing / 2.0, h + 45.0, 300.0, 240.0, 90.0)


def b_townhouses(f, rng, s):
    """Six 3-storey townhouses in a row, each with a front and a back garden."""
    n, uw, ud, fl, fh = 6, s / 6.0, 1200.0, 3, 330.0
    h = fl * fh
    for i in range(n):
        cx = -s / 2.0 + uw * (i + 0.5)
        f.box("th_body", "white" if i % 2 == 0 else "grey", cx, 0.0, h / 2.0, uw - 40.0, ud, h)
        for k in range(fl):
            for sgn in (-1.0, 1.0):
                if k == 0 and sgn < 0:
                    continue                      # the front door takes the ground floor front
                f.box("th_glass", "glass", cx, sgn * (ud / 2.0 + 8.0), k * fh + fh / 2.0, uw - 240.0, 12.0, fh - 70.0)
        f.box("th_door", "glass", cx, -ud / 2.0 - 8.0, 115.0, 120.0, 12.0, 230.0)
        f.box("th_roof", "dark", cx, 0.0, h + 25.0, uw - 20.0, ud + 20.0, 50.0)
        gl = (s / 2.0 - ud / 2.0 - 30.0)          # garden depth each side of the house
        for sgn in (-1.0, 1.0):
            f.box("th_garden", "lawn", cx, sgn * (ud / 2.0 + 30.0 + gl / 2.0), 3.0, uw - 80.0, gl, 6.0)
        f.box("th_hedge", "green", cx, -s / 2.0 + 60.0, 60.0, uw - 120.0, 120.0, 120.0)


def b_housing(f, rng, s):
    if rng.random() < 0.5:
        b_housing_court(f, rng, s, rng.randint(4, 8))
    else:
        b_townhouses(f, rng, s)


# ------------------------------------------------------------------ shops
def b_shops(f, rng, s):
    """A two-storey retail strip along the back, a car park in front, a glass cafe on the corner."""
    H, bd = 860.0, 1400.0
    yb = s / 2.0 - bd / 2.0          # strip centre
    yf = s / 2.0 - bd                # front line of the strip (faces -y, to the car park)
    f.box("sh_body", "white", 0.0, yb, H / 2.0, s, bd, H)
    f.box("sh_glass", "glass", 0.0, yf - 8.0, 210.0, s - 400.0, 12.0, 380.0)
    f.box("sh_canopy", "dark", 0.0, yf - 55.0, 440.0, s - 400.0, 110.0, 20.0)
    f.box("sh_sign", "lit", -s * 0.2, yf - 6.0, 640.0, 1400.0, 12.0, 80.0)
    f.box("sh_roof", "dark", 0.0, yb, H + 40.0, s + 40.0, bd + 40.0, 80.0)
    f.box("sh_park", "concrete", 0.0, (yf - s / 2.0) / 2.0, 3.0, s - 300.0, yf + s / 2.0, 6.0)
    for i, x in enumerate((-1500.0, -1000.0, -500.0, 0.0, 500.0, 1000.0, 1500.0)):
        car(f, x, -700.0, 6.0, 90.0, rng.choice(("white", "grey", "dark")))
    f.box("sh_cafe", "glass", s / 2.0 - 600.0, -s / 2.0 + 600.0, 136.0, 800.0, 800.0, 260.0)
    f.box("sh_cafe_roof", "dark", s / 2.0 - 600.0, -s / 2.0 + 600.0, 281.0, 880.0, 880.0, 30.0)


def b_market(f, rng, s):
    """A glass-walled market hall on a steel frame, stalls with produce."""
    w = s - 700.0
    f.box("mk_floor", "concrete", 0.0, 0.0, 6.0, w, w, 12.0)
    f.box("mk_roof", "glass", 0.0, 0.0, 640.0, w + 300.0, w + 300.0, 30.0)
    for sgn in (-1.0, 1.0):
        f.box("mk_wall", "glass", sgn * w / 2.0, 0.0, 318.0, 12.0, w, 613.0)
        f.box("mk_wall", "glass", 0.0, sgn * w / 2.0, 318.0, w, 12.0, 613.0)
    for ox in (-w / 2.0 + 100.0, w / 2.0 - 100.0):
        for oy in (-w / 2.0 + 100.0, w / 2.0 - 100.0):
            f.box("mk_col", "metal", ox, oy, 318.0, 60.0, 60.0, 613.0)
    f.box("mk_light", "lit", 0.0, 0.0, 600.0, w - 300.0, w - 300.0, 6.0)
    for i in range(4):
        cx = -w * 0.3 + i * w * 0.2
        f.box("mk_stall", "white", cx, 0.0, 45.0, 500.0, 900.0, 90.0)
        f.box("mk_goods", "green", cx, 0.0, 130.0, 380.0, 720.0, 80.0)


# ------------------------------------------------------------------ parking
def b_parking(f, rng, s, levels):
    """A garage of `levels` parked decks and an open roof, on columns with guard screens."""
    LH = 330.0
    xs = (-s / 2.0 + 150.0, -s / 6.0, s / 6.0, s / 2.0 - 150.0)
    ys = (-s / 2.0 + 150.0, s / 2.0 - 150.0)
    top = levels * LH + 40.0
    for k in range(levels + 1):
        f.box("pk_slab", "concrete", 0.0, 0.0, k * LH + 20.0, s, s, 40.0)
    for k in range(levels):
        zb, zt = k * LH + 40.0, (k + 1) * LH
        for x in xs:
            for y in ys:
                f.box("pk_col", "grey", x, y, (zb + zt) / 2.0, 70.0, 70.0, zt - zb)
        for sgn in (-1.0, 1.0):
            f.box("pk_screen", "dark", 0.0, sgn * (s / 2.0 - 20.0), zb + 55.0, s - 120.0, 40.0, 110.0)
    for sgn in (-1.0, 1.0):
        f.box("pk_parapet", "dark", 0.0, sgn * (s / 2.0 - 20.0), top + 55.0, s - 120.0, 40.0, 110.0)
        f.box("pk_parapet", "dark", sgn * (s / 2.0 - 20.0), 0.0, top + 55.0, 40.0, s - 120.0, 110.0)
    for k in range(levels):
        z0 = k * LH + 40.0
        for x, y in ((-1500.0, -1000.0), (0.0, -1000.0), (1500.0, -1000.0),
                     (-1500.0, 1000.0), (0.0, 1000.0), (1500.0, 1000.0)):
            if rng.random() < 0.8:
                car(f, x, y, z0, 0.0, rng.choice(("white", "grey", "dark")))


# ------------------------------------------------------------------ park
def path_slab(clear, b, px, py, step, horiz):
    z = ground_z(clear, px, py)
    if z is None:
        return
    top, bot = z + 8.0, z - PLINTH_DEPTH
    sx, sy = (step + 20.0, 260.0) if horiz else (260.0, step + 20.0)
    if not clear.is_clear(px - sx / 2.0, px + sx / 2.0, py - sy / 2.0, py + sy / 2.0, bot, top, margin=0.0):
        return
    b.box("pa_path", "concrete", px, py, (top + bot) / 2.0, sx, sy, top - bot)
    clear.claim(px - sx / 2.0, px + sx / 2.0, py - sy / 2.0, py + sy / 2.0, bot, top)


def playground(b, pcx, pcy, pz):
    f = Frame(b, pcx, pcy, pz)
    for sx_ in (-250.0, 250.0):
        for sy_ in (-200.0, 200.0):
            f.cyl("pg_post", "metal", sx_, sy_, 0.0, 325.0, 5.0)     # up to the roof, so it is held
    f.box("pg_deck", "metal", 0.0, 0.0, 275.0, 600.0, 500.0, 30.0)
    f.box("pg_roof", "dark", 0.0, 0.0, 340.0, 660.0, 560.0, 30.0)


def build_park(clear, b, block, rng):
    x0, x1, y0, y1 = OP.block(block)
    ix0, ix1 = x0 + OP.EDGE_KEEP, x1 - OP.EDGE_KEEP
    iy0, iy1 = y0 + OP.EDGE_KEEP, y1 - OP.EDGE_KEEP
    cx, cy = (ix0 + ix1) / 2.0, (iy0 + iy1) / 2.0
    span = ix1 - ix0
    if ground_z(clear, cx, cy) is None:
        skip(f"park {block}", "no ground", "no ground at the park centre")
        return False

    # Paths: a cross through the park, stopping at the fountain.
    step = span / 12.0
    for i in range(12):
        px = ix0 + step * (i + 0.5)
        if abs(px - cx) > 500.0:
            path_slab(clear, b, px, cy, step, True)
        py = iy0 + step * (i + 0.5)
        if abs(py - cy) > 500.0:
            path_slab(clear, b, cx, py, step, False)

    # Fountain in the middle, on a flat patch only.
    fg = ground_grid(clear, cx, cy, 800.0, 3)
    if fg is None or fg[1] - fg[0] > 150.0:
        skip(f"fountain {block}", "uneven ground", "ground missing or varies more than 150 cm")
    elif clear.is_clear(cx - 450.0, cx + 450.0, cy - 450.0, cy + 450.0, fg[0] - PLINTH_DEPTH, fg[1] + 260.0):
        mn, mx = fg
        b.cyl("ft_rim", "stone", cx, cy, mn - PLINTH_DEPTH, mx + 90.0, 420.0)
        b.cyl("ft_water", "water", cx, cy, mx + 70.0, mx + 78.0, 390.0)
        b.cyl("ft_jet", "water", cx, cy, mx + 78.0, mx + 260.0, 40.0)
        clear.claim(cx - 450.0, cx + 450.0, cy - 450.0, cy + 450.0, mn - PLINTH_DEPTH, mx + 260.0)
    elif fg is not None:
        skip(f"fountain {block}", "blocked", "something is in the way")

    # Playground in the south-west quarter, on a flat pad.
    pcx, pcy = cx - 1600.0, cy - 1600.0
    pg = ground_grid(clear, pcx, pcy, 1600.0, 5)
    if pg is None or pg[1] - pg[0] > 120.0:
        skip(f"playground {block}", "uneven ground", "ground missing or varies more than 120 cm")
    elif clear.is_clear(pcx - 800.0, pcx + 800.0, pcy - 700.0, pcy + 700.0, pg[0] - PLINTH_DEPTH, pg[1] + 340.0):
        pad(b, "pg_floor", "concrete", pcx, pcy, 1600.0, 1400.0, pg[0], pg[1], 6.0)
        playground(b, pcx, pcy, pg[1] + 6.0)
        clear.claim(pcx - 800.0, pcx + 800.0, pcy - 700.0, pcy + 700.0, pg[0] - PLINTH_DEPTH, pg[1] + 340.0)
    elif pg is not None:
        skip(f"playground {block}", "blocked", "something is in the way")

    # Lawns in the other three quarters, each on a flat pad.
    for sx_, sy_ in ((1.0, 1.0), (1.0, -1.0), (-1.0, 1.0)):
        lx, ly = cx + sx_ * 1600.0, cy + sy_ * 1600.0
        g = ground_grid(clear, lx, ly, 2400.0, 5)
        if g is None or g[1] - g[0] > 60.0:
            skip(f"lawn {block}", "uneven ground", "ground missing or varies more than 60 cm")
            continue
        if not clear.is_clear(lx - 1200.0, lx + 1200.0, ly - 1200.0, ly + 1200.0, g[0] - PLINTH_DEPTH, g[1] + 6.0):
            skip(f"lawn {block}", "blocked", "something is in the way")
            continue
        pad(b, "pa_lawn", "lawn", lx, ly, 2400.0, 2400.0, g[0], g[1], 6.0)

    # Four benches beside the paths, backs to the grass.
    for bx, by, yaw in ((cx + 1000.0, cy + 300.0, 180.0), (cx - 1000.0, cy - 300.0, 0.0),
                        (cx - 300.0, cy + 1000.0, 270.0), (cx + 300.0, cy - 1000.0, 90.0)):
        z = ground_z(clear, bx, by)
        if z is None or not clear.is_clear(bx - 110.0, bx + 110.0, by - 110.0, by + 110.0, z - 30.0, z + 110.0,
                                           margin=10.0):
            continue
        clear.claim(bx - 110.0, bx + 110.0, by - 110.0, by + 110.0, z - 30.0, z + 110.0)
        bench(b, bx, by, z, yaw)

    # Trees on the open ground, never on a path.
    n_tree = 0
    for _ in range(60):
        if n_tree >= 18:
            break
        x = cx + rng.uniform(-span / 2.0 + 300.0, span / 2.0 - 300.0)
        y = cy + rng.uniform(-span / 2.0 + 300.0, span / 2.0 - 300.0)
        if abs(x - cx) < 400.0 or abs(y - cy) < 400.0:
            continue
        z = ground_z(clear, x, y)
        if z is None:
            continue
        h = rng.uniform(650.0, 1000.0)
        if not clear.is_clear(x - 180.0, x + 180.0, y - 180.0, y + 180.0, z - 30.0, z + h, margin=20.0):
            continue
        clear.claim(x - 180.0, x + 180.0, y - 180.0, y + 180.0, z - 30.0, z + h)
        tree(b, rng, x, y, z, h)
        n_tree += 1
    log(f"park {block}: {n_tree} trees, paths, lawns, benches, fountain and playground checked")
    return True


# ------------------------------------------------------------------ block assignment and lot search
def assign_uses(blocks):
    order = sorted(blocks, key=OP.seed)
    n = len(order)
    counts = {k: int(round(n * v)) for k, v in OP.MIX.items()}
    counts["park"] = max(1, counts["park"])
    counts["parking"] = max(1, counts["parking"])
    while sum(counts.values()) > n:
        for k in ("midrise", "housing", "shops"):
            if counts[k] > 0 and sum(counts.values()) > n:
                counts[k] -= 1
    while sum(counts.values()) < n:
        counts["housing"] += 1
    uses = []
    for k in ("midrise", "housing", "shops", "park", "parking"):
        uses += [k] * counts[k]
    random.Random(OP.seed(DISTRICT + "-uses")).shuffle(uses)
    return {b: u for b, u in zip(order, uses)}


LOT_OFFSETS = ((0.0, 0.0), (-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0),
               (0.0, -1.0), (0.0, 1.0), (-1.0, 0.0), (1.0, 0.0))


def find_lot(clear, block, s):
    """A square footprint of side s inside the block's edge-keep line, with its plinth, on flat clear ground."""
    x0, x1, y0, y1 = OP.block(block)
    fw = s + 2 * PLINTH_RIM
    ix0, ix1 = x0 + OP.EDGE_KEEP, x1 - OP.EDGE_KEEP
    iy0, iy1 = y0 + OP.EDGE_KEEP, y1 - OP.EDGE_KEEP
    mx, my = (ix1 - ix0 - fw) / 2.0, (iy1 - iy0 - fw) / 2.0
    cx0, cy0 = (ix0 + ix1) / 2.0, (iy0 + iy1) / 2.0
    reasons = []
    for ox, oy in LOT_OFFSETS:
        cx, cy = cx0 + ox * mx, cy0 + oy * my
        g = ground_grid(clear, cx, cy, s, 5)
        if g is None:
            reasons.append("no ground")
            continue
        mn, hi = g
        if hi - mn > OP.SLOPE_BUILD:
            reasons.append(f"ground varies {hi - mn:.0f} cm")
            continue
        base = hi + Z_STEP
        if clear.is_clear(cx - fw / 2.0, cx + fw / 2.0, cy - fw / 2.0, cy + fw / 2.0,
                          mn - PLINTH_DEPTH, base + TOP_CLAIM):
            return (cx, cy, mn, hi, base), reasons
        reasons.append("blocked")
    return None, reasons


def build_block(block, use, clear, b, rng):
    if use == "park":
        ok = build_park(clear, b, block, rng)
        if ok:
            placed["park"] = placed.get("park", 0) + 1
        return ok
    s = LOT_SHOP if use == "shops" else LOT
    lot, reasons = find_lot(clear, block, s)
    if lot is None:
        why = ", ".join(sorted(set(reasons))) or "no candidate spot"
        skip(f"{use} {block}", "no flat, clear footprint", f"no spot in the block: {why}")
        return False
    cx, cy, mn, hi, base = lot
    fw = s + 2 * PLINTH_RIM
    f = Frame(b, cx, cy, base)
    plinth(f, fw, mn, base)
    if use == "midrise":
        b_midrise(f, rng, s, rng.randint(6, 14))
    elif use == "housing":
        b_housing(f, rng, s)
    elif use == "shops":
        if rng.random() < 0.5:
            b_shops(f, rng, s)
        else:
            b_market(f, rng, s)
    elif use == "parking":
        b_parking(f, rng, s, rng.randint(4, 6))
    clear.claim(cx - fw / 2.0 - 200.0, cx + fw / 2.0 + 200.0, cy - fw / 2.0 - 200.0, cy + fw / 2.0 + 200.0,
                mn - PLINTH_DEPTH, base + TOP_CLAIM)
    placed[use] = placed.get(use, 0) + 1
    log(f"{use} on {block} at ({cx:.0f},{cy:.0f}), ground {mn:.0f}..{hi:.0f}, base {base:.0f}")
    return True


# ------------------------------------------------------------------ run
def run():
    global MATS
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    blocks = OP.district_blocks(DISTRICT)
    uses = assign_uses(blocks)
    log("uses: " + ", ".join(f"{k}={uses[k]}" for k in blocks))
    clear = CC.Clearance(own_prefix=P, log=log)
    MATS = build_materials()
    batch = Batch()
    for block in blocks:
        rng = random.Random(OP.seed(block))
        local = Batch()
        try:
            if build_block(block, uses[block], clear, local, rng):
                batch.merge(local)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block} ({uses[block]}): {e}\n{traceback.format_exc()[-1200:]}")
    batch.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing")
        + f" (total {sum(placed.values())})")
    log("skipped: " + (", ".join(f"{k} {v}" for k, v in sorted(skipped.items())) or "none")
        + f"; spots not clear: {clear.skipped}")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
