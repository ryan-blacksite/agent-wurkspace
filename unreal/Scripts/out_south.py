"""out_south: the Strip, the South district's night out (job 36 of the office swarm, theme of district_plan).

SWARM.md, "## 36. The Strip": the boulevard is the cross street between rows S4 and S5. Hotels on the S4 and S5
blocks face it, set back behind fountain lakes (a long pool between the hotel and the sidewalk, fountain heads in rows),
with lit porte-cocheres and marquee signs. A few low lit malls and clubs sit on the row behind. Towers are tall, stepped
glass in white, silver and pale grey, lit at night. The arena and theatre blocks are kept for jobs 64 and 65.

Ryan (Dec 11): "Get all those agents working on shit in the city. I want to blast the fuck out of it to make it grow.
Don't tear anything down. Just add new shit where needed. Outskirts of the city to expand the city."

Places come from district_plan.theme_blocks("strip") and district_plan.THEMES["strip"]. The boulevard's edges come from
outskirts_plan.ROWS_OUT (the gap between S5 and S4). Building sizes are local constants (district_plan has none).
Materials are existing /Game assets only (MATERIALS below). Nothing new is created.

What it builds (prefix osoux_, folder City/Outskirts/South):
- Allocation: largest remainder over THEMES["strip"], each use at least one block. Boulevard blocks take hotels
  first, then a mall; the rest of the row behind gets clubs, the second mall, a park and a garage.
- Hotels (boulevard): a three-floor white podium, then two glass tiers, stepped, 14-20 floors, a lit lobby and crown.
  Each has a fountain lake between it and the sidewalk (a stone basin, water, a row of jet heads), a lit porte-cochere
  over the entrance and a lit marquee pylon.
- Malls (boulevard and behind): a low two-storey lit strip with car park.
- Clubs: three dark, lit-edged halls with entrance glass and signs.
- Park: lawns, paths, trees, benches, a playground and a fountain.
- Garage: 4-6 parked levels.

Safety: destroys only osoux_ actors on a re-run. Removes: nothing. Every spot is checked with city_clear.Clearance
before it is placed and claimed after. Plinths start from the lowest ground under the footprint and top out at
Z_STEP above the highest; footprints over SLOPE_BUILD or with no ground are skipped. Everything is logged.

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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "osoux_"
DISTRICT = "strip"
FOLDER = "City/Outskirts/South"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# Existing /Game materials only (verified present under unreal/Content on main).
MATERIALS = {
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
    "white": "/Game/City/Plazas/M_PLZ_White",
    "panel": "/Game/Bay/ReskinDetail/MI_Reskx_PanelWhite",
    "grey": "/Game/Bay/ReskinDetail/MI_Reskx_PanelGrey",
    "glass": "/Game/Bay/MI_Bay_GlassSilver",
    "glass_dark": "/Game/Bay/MI_Bay_DarkGlass",
    "silver": "/Game/Bay/ReskinDetail/MI_Reskx_Silver_Flat",
    "dark": "/Game/City/Plazas/M_PLZ_DarkMetal",
    "black": "/Game/City/Plazas/M_PLZ_Black",
    "metal": "/Game/City/Plazas/M_PLZ_Steel",
    "lit": "/Game/City/Signage/M_SGN_GlowWhite",
    "lawn": "/Game/Bay/MI_Bay_Lawn",
    "water": "/Game/City/Plazas/M_PLZ_Water",
    "green": "/Game/Bay/TreesDetail/M_TreeX_LeafLight",
}
MATS = {}

# Building sizes (cm). district_plan carries places only, so the sizes live here.
HOTEL = 4200.0          # hotel footprint side (42 m)
LOT = 4500.0            # garage and club footprint (45 m)
LOT_SHOP = 4200.0       # mall footprint (42 m)
PLINTH_RIM = 150.0
PLINTH_DEPTH = 100.0    # the plinth starts this far under the lowest ground
Z_STEP = 20.0           # the plinth top sits this far above the highest ground under the footprint
TOP_CLAIM = 8600.0      # claimed height above the plinth top (20 floors and the crown fit)
FH = 380.0              # hotel and mid-rise floor to floor
GROUND_MAX = 50000.0    # a ground hit above this is the sky or a stray hit, not land
LAKE_DEPTH = 2000.0     # a fountain lake runs from the sidewalk line this far in (cm)
LAKE_EDGE = 200.0       # the lake starts this far in from the sidewalk line
LAKE_GAP = 150.0        # the hotel plinth keeps this far back from the lake's far end

L = []
placed = {}
skipped = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def skip(what, category, detail):
    skipped[category] = skipped.get(category, 0) + 1
    log(f"skip {what}: {detail}")


def load_materials():
    missing = []
    for key, path in MATERIALS.items():
        m = unreal.load_asset(path)
        if m is None:
            missing.append(path)
        else:
            MATS[key] = m
    if missing:
        raise RuntimeError("missing materials (not on main): " + ", ".join(missing))
    log(f"materials: {len(MATS)} existing /Game assets loaded, none created")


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
    """Pieces grouped by (part label, mesh, material key); flush() makes one instanced actor per group."""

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
    """(lowest, highest) ground over an n x n grid across a square of side span; None if any sample misses."""
    lo = hi = None
    for i in range(n):
        for j in range(n):
            z = ground_z(clear, cx + (i / (n - 1.0) - 0.5) * span, cy + (j / (n - 1.0) - 0.5) * span)
            if z is None:
                return None
            lo = z if lo is None else min(lo, z)
            hi = z if hi is None else max(hi, z)
    return lo, hi


def ground_rect(clear, xa, xb, ya, yb, nx=7, ny=3):
    lo = hi = None
    for i in range(nx):
        for j in range(ny):
            z = ground_z(clear, xa + (xb - xa) * i / (nx - 1.0), ya + (yb - ya) * j / (ny - 1.0))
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
    f.box("car_cabin", "glass_dark", lx + px, ly + py, z0 + 130.0, 240.0, 160.0, 60.0, yaw)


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


# ------------------------------------------------------------------ hotels
def facade(f, s, z0, n, lobby):
    """n floors of an s x s tier from z0: glass floors between white bands, silver fins, a lit lobby at the bottom."""
    for k in range(n):
        z = z0 + k * FH
        if k == 0 and lobby:
            f.box("ht_lobby", "lit", 0.0, 0.0, z + (FH - 30.0) / 2.0, s + 16.0, s + 16.0, FH - 30.0)
            continue
        gz, gh = z + FH / 2.0, FH - 70.0
        for sgn in (-1.0, 1.0):
            f.box("ht_glass", "glass", sgn * (s / 2.0 + 8.0), 0.0, gz, 12.0, s - 240.0, gh)
            f.box("ht_glass", "glass", 0.0, sgn * (s / 2.0 + 8.0), gz, s - 240.0, 12.0, gh)
    for k in range(1, n + 1):
        f.box("ht_band", "white", 0.0, 0.0, z0 + k * FH, s + 12.0, s + 12.0, 30.0)
    top = z0 + n * FH
    nf = int((s - 600.0) / 400.0) + 1
    step = (s - 600.0) / (nf - 1)
    fin_z, fin_h = (z0 + top - 30.0) / 2.0, top - z0 - 30.0
    for i in range(nf):
        t = -(s - 600.0) / 2.0 + i * step
        for sgn in (-1.0, 1.0):
            f.box("ht_fin", "silver", sgn * (s / 2.0 + 19.0), t, fin_z, 10.0, 16.0, fin_h)
            f.box("ht_fin", "silver", t, sgn * (s / 2.0 + 19.0), fin_z, 16.0, 10.0, fin_h)


def b_hotel(f, rng, s, front):
    """A stepped tower: white podium of three floors, two glass tiers above, lit crown. front = -1 or +1 (the side of
    the boulevard, where the lake, porte-cochere and entrance are)."""
    n = rng.randint(14, 20)
    podium = 3
    a = (n - podium) // 2
    b_ = n - podium - a
    tiers = [(s, 0, podium, "white"), (s * 0.8, podium, a, "panel"), (s * 0.6, podium + a, b_, "panel")]
    top_s, top_z = s, 0.0
    for i, (ts, k0, nf, body) in enumerate(tiers):
        z0 = k0 * FH
        f.box("ht_body", body, 0.0, 0.0, z0 + nf * FH / 2.0, ts, ts, nf * FH)
        facade(f, ts, z0, nf, lobby=(i == 0))
        top_s, top_z = ts, z0 + nf * FH
    f.box("ht_parapet", "white", 0.0, 0.0, top_z + 60.0, top_s + 40.0, top_s + 40.0, 120.0)
    f.box("ht_crown", "lit", 0.0, 0.0, top_z + 140.0, top_s + 20.0, top_s + 20.0, 40.0)
    f.box("ht_plant", "metal", top_s * 0.18, top_s * 0.15, top_z + 220.0, 520.0, 420.0, 160.0)
    # porte-cochere on the boulevard side: a cantilevered canopy over the entrance, with a lit soffit
    f.box("ht_canopy", "dark", 0.0, front * (s / 2.0 + 500.0), 600.0, 2400.0, 1000.0, 50.0)
    f.box("ht_soffit", "lit", 0.0, front * (s / 2.0 + 500.0), 572.0, 2300.0, 900.0, 4.0)
    f.box("ht_door", "glass_dark", 0.0, front * (s / 2.0 + 8.0), 190.0, 1400.0, 12.0, 380.0)
    # marquee pylon at the front corner, its pole down to the ground
    px, py = s / 2.0 + 700.0, front * (s / 2.0 + 300.0)
    f.cyl("ht_pole", "metal", px, py, -PLINTH_DEPTH - 1000.0, 1800.0, 20.0)
    f.box("ht_sign", "lit", px, py, 1500.0, 420.0, 40.0, 900.0)
    return top_z


def build_lake(clear, b, x0, x1, ya, yb):
    """A fountain lake: stone basin, stone rim, water, and two rows of jet heads. Returns True if it was built."""
    xa, xb = x0 + 300.0, x1 - 300.0
    g = ground_rect(clear, xa, xb, ya, yb)
    if g is None or g[1] - g[0] > 60.0:
        skip(f"lake y {ya:.0f}..{yb:.0f}", "uneven ground", "ground missing or varies more than 60 cm")
        return False
    lo, hi = g
    if not clear.is_clear(xa - 60.0, xb + 60.0, ya - 60.0, yb + 60.0, lo - PLINTH_DEPTH, hi + 200.0, margin=0.0):
        skip(f"lake y {ya:.0f}..{yb:.0f}", "blocked", "something is in the way")
        return False
    cx, cy = (xa + xb) / 2.0, (ya + yb) / 2.0
    wall_lo, wall_hi = lo - PLINTH_DEPTH, hi + 80.0
    h_wall = wall_hi - wall_lo
    zc = (wall_lo + wall_hi) / 2.0
    b.box("lk_basin", "stone", cx, cy, (wall_lo + hi + 10.0) / 2.0, xb - xa, yb - ya, hi + 10.0 - wall_lo)
    b.box("lk_wall", "stone", cx, ya - 30.0, zc, xb - xa + 120.0, 60.0, h_wall)
    b.box("lk_wall", "stone", cx, yb + 30.0, zc, xb - xa + 120.0, 60.0, h_wall)
    b.box("lk_wall", "stone", xa - 30.0, cy, zc, 60.0, yb - ya, h_wall)
    b.box("lk_wall", "stone", xb + 30.0, cy, zc, 60.0, yb - ya, h_wall)
    b.box("lk_water", "water", cx, cy, hi + 35.0, xb - xa, yb - ya, 50.0)
    for row in (-1.0, 1.0):
        y = cy + row * (yb - ya) / 4.0
        x = xa + 900.0
        while x < xb - 600.0:
            b.cyl("lk_jet", "water", x, y, hi + 60.0, hi + 190.0, 22.0)
            x += 1500.0
    clear.claim(xa - 60.0, xb + 60.0, ya - 60.0, yb + 60.0, wall_lo, hi + 200.0)
    return True


def hotel_offsets(pref):
    """Lot offsets with the preferred side first (the side away from the boulevard)."""
    first = [o for o in LOT_OFFSETS if o[1] == pref]
    return first + [o for o in LOT_OFFSETS if o not in first]


# ------------------------------------------------------------------ malls, clubs, garages, park
def b_mall(f, rng, s):
    """A low two-storey lit strip along the back of the lot, a car park in front, a glass cafe on the corner."""
    H, bd = 860.0, 1400.0
    yb = s / 2.0 - bd / 2.0
    yf = s / 2.0 - bd
    f.box("ml_body", "white", 0.0, yb, H / 2.0, s, bd, H)
    f.box("ml_glass", "glass", 0.0, yf - 8.0, 210.0, s - 400.0, 12.0, 380.0)
    f.box("ml_canopy", "dark", 0.0, yf - 55.0, 440.0, s - 400.0, 110.0, 20.0)
    f.box("ml_sign", "lit", -s * 0.2, yf - 6.0, 640.0, 1400.0, 12.0, 80.0)
    f.box("ml_roof", "dark", 0.0, yb, H + 40.0, s + 40.0, bd + 40.0, 80.0)
    f.box("ml_park", "concrete", 0.0, (yf - s / 2.0) / 2.0, 3.0, s - 300.0, yf + s / 2.0, 6.0)
    for x in (-1500.0, -1000.0, -500.0, 0.0, 500.0, 1000.0, 1500.0):
        car(f, x, -700.0, 6.0, 90.0, rng.choice(("white", "grey", "dark")))
    f.box("ml_cafe", "glass", s / 2.0 - 600.0, -s / 2.0 + 600.0, 136.0, 800.0, 800.0, 260.0)
    f.box("ml_cafe_roof", "dark", s / 2.0 - 600.0, -s / 2.0 + 600.0, 281.0, 880.0, 880.0, 30.0)


def b_clubs(f, rng, s):
    """Three low clubs in a row, each a different dark look with lit edges and an entrance glass, on a plaza."""
    uw, ud, h = s / 3.0, 2400.0, 900.0
    f.box("cl_plaza", "concrete", 0.0, 0.0, 3.0, s - 200.0, s - 200.0, 6.0)
    looks = ("black", "dark", "concrete")
    for i in range(3):
        cx = -s / 3.0 + i * s / 3.0
        body = looks[i]
        f.box("cl_body", body, cx, 0.0, h / 2.0, uw - 100.0, ud, h)
        f.box("cl_edge", "lit", cx, -ud / 2.0 - 6.0, h - 60.0, uw - 160.0, 12.0, 16.0)
        f.box("cl_edge", "lit", cx - (uw - 100.0) / 2.0 - 6.0, 0.0, h / 2.0, 12.0, ud - 200.0, 12.0)
        f.box("cl_edge", "lit", cx + (uw - 100.0) / 2.0 + 6.0, 0.0, h / 2.0, 12.0, ud - 200.0, 12.0)
        f.box("cl_door", "glass_dark", cx, -ud / 2.0 - 8.0, 200.0, 600.0, 12.0, 300.0)
        f.box("cl_sign", "lit", cx, -ud / 2.0 - 14.0, h + 40.0, 700.0, 12.0, 80.0)
        f.box("cl_roof", "dark", cx, 0.0, h + 20.0, uw - 80.0, ud + 20.0, 40.0)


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
            f.cyl("pg_post", "metal", sx_, sy_, 0.0, 325.0, 5.0)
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

    step = span / 12.0
    for i in range(12):
        px = ix0 + step * (i + 0.5)
        if abs(px - cx) > 500.0:
            path_slab(clear, b, px, cy, step, True)
        py = iy0 + step * (i + 0.5)
        if abs(py - cy) > 500.0:
            path_slab(clear, b, cx, py, step, False)

    fg = ground_grid(clear, cx, cy, 800.0, 3)
    if fg is None or fg[1] - fg[0] > 150.0:
        skip(f"fountain {block}", "uneven ground", "ground missing or varies more than 150 cm")
    elif clear.is_clear(cx - 450.0, cx + 450.0, cy - 450.0, cy + 450.0, fg[0] - PLINTH_DEPTH, fg[1] + 260.0):
        mn, mx = fg
        b.cyl("ft_rim", "stone", cx, cy, mn - PLINTH_DEPTH, mx + 90.0, 420.0)
        b.cyl("ft_water", "water", cx, cy, mx + 70.0, mx + 78.0, 390.0)
        b.cyl("ft_jet", "water", cx, cy, mx + 78.0, mx + 260.0, 40.0)
        clear.claim(cx - 450.0, cx + 450.0, cy - 450.0, cy + 450.0, mn - PLINTH_DEPTH, mx + 260.0)
    else:
        skip(f"fountain {block}", "blocked", "something is in the way")

    pcx, pcy = cx - 1600.0, cy - 1600.0
    pg = ground_grid(clear, pcx, pcy, 1600.0, 5)
    if pg is None or pg[1] - pg[0] > 120.0:
        skip(f"playground {block}", "uneven ground", "ground missing or varies more than 120 cm")
    elif clear.is_clear(pcx - 800.0, pcx + 800.0, pcy - 700.0, pcy + 700.0, pg[0] - PLINTH_DEPTH, pg[1] + 340.0):
        pad(b, "pg_floor", "concrete", pcx, pcy, 1600.0, 1400.0, pg[0], pg[1], 6.0)
        playground(b, pcx, pcy, pg[1] + 6.0)
        clear.claim(pcx - 800.0, pcx + 800.0, pcy - 700.0, pcy + 700.0, pg[0] - PLINTH_DEPTH, pg[1] + 340.0)
    else:
        skip(f"playground {block}", "blocked", "something is in the way")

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

    for bx, by, yaw in ((cx + 1000.0, cy + 300.0, 180.0), (cx - 1000.0, cy - 300.0, 0.0),
                        (cx - 300.0, cy + 1000.0, 270.0), (cx + 300.0, cy - 1000.0, 90.0)):
        z = ground_z(clear, bx, by)
        if z is None or not clear.is_clear(bx - 110.0, bx + 110.0, by - 110.0, by + 110.0, z - 30.0, z + 110.0,
                                           margin=10.0):
            continue
        clear.claim(bx - 110.0, bx + 110.0, by - 110.0, by + 110.0, z - 30.0, z + 110.0)
        bench(b, bx, by, z, yaw)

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


# ------------------------------------------------------------------ allocation and lot search
def allocate(n, fractions):
    """Whole blocks per use: each positive fraction gets at least one, the rest by largest remainder, total n."""
    raw = {k: n * v for k, v in fractions.items() if v > 0}
    counts = {k: max(1, int(math.floor(r))) for k, r in raw.items()}
    while sum(counts.values()) > n:
        over = [k for k in counts if counts[k] > 1]
        if not over:
            raise RuntimeError(f"{len(counts)} uses cannot fit in {n} blocks")
        k = max(over, key=lambda k: counts[k] - raw[k])
        counts[k] -= 1
    while sum(counts.values()) < n:
        k = max(counts, key=lambda k: raw[k] - counts[k])
        counts[k] += 1
    return counts


def assign_uses(blocks):
    """Hotels and the first mall take the boulevard blocks (S4 and S5), the rest take the row behind (S6)."""
    counts = allocate(len(blocks), DP.THEMES[DISTRICT])
    priority = ["hotel_fountain", "marquee_mall", "club", "park", "parking"]
    flat = []
    for u in priority:
        flat += [u] * counts.get(u, 0)
    boulevard = sorted([b for b in blocks if b.split("-")[1] in ("S4", "S5")], key=OP.seed)
    behind = sorted([b for b in blocks if b not in boulevard], key=OP.seed)
    uses = {}
    for b, u in zip(boulevard, flat[:len(boulevard)]):
        uses[b] = u
    for b, u in zip(behind, flat[len(boulevard):]):
        uses[b] = u
    log("theme counts: " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    return uses


LOT_OFFSETS = ((0.0, 0.0), (-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0),
               (0.0, -1.0), (0.0, 1.0), (-1.0, 0.0), (1.0, 0.0))


def find_lot(clear, block, s, order=LOT_OFFSETS, ok=None):
    """A square footprint of side s inside the block's edge-keep line, with its plinth, on flat clear ground."""
    x0, x1, y0, y1 = OP.block(block)
    fw = s + 2 * PLINTH_RIM
    ix0, ix1 = x0 + OP.EDGE_KEEP, x1 - OP.EDGE_KEEP
    iy0, iy1 = y0 + OP.EDGE_KEEP, y1 - OP.EDGE_KEEP
    mx, my = (ix1 - ix0 - fw) / 2.0, (iy1 - iy0 - fw) / 2.0
    cx0, cy0 = (ix0 + ix1) / 2.0, (iy0 + iy1) / 2.0
    reasons = []
    for ox, oy in order:
        cx, cy = cx0 + ox * mx, cy0 + oy * my
        if ok is not None and not ok(cx, cy, fw):
            reasons.append("too close to the lake")
            continue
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

    x0, x1, y0, y1 = OP.block(block)
    row = block.split("-")[1]
    if use == "hotel_fountain":
        s = HOTEL
        if row == "S4":            # boulevard to the south: lake at the south edge, hotel to the north
            lake = (y0 + LAKE_EDGE, y0 + LAKE_DEPTH, -1.0)
        else:                      # S5: boulevard to the north
            lake = (y1 - LAKE_DEPTH, y1 - LAKE_EDGE, 1.0)
        lake_built = build_lake(clear, b, x0, x1, lake[0], lake[1])
        front = lake[2]
        pref = -front               # the lot's side away from the boulevard
        fw = s + 2 * PLINTH_RIM

        def clear_of_lake(cx, cy, fw_):
            if front < 0:
                return cy - fw_ / 2.0 >= lake[1] + LAKE_GAP
            return cy + fw_ / 2.0 <= lake[0] - LAKE_GAP

        lot, reasons = find_lot(clear, block, s, hotel_offsets(pref), clear_of_lake)
        if lot is None:
            why = ", ".join(sorted(set(reasons)))
            skip(f"hotel {block}", "no flat, clear footprint", f"no spot clear of the lake: {why}")
            return False
        cx, cy, mn, hi, base = lot
        f = Frame(b, cx, cy, base)
        plinth(f, fw, mn, base)
        top_z = b_hotel(f, rng, s, front)
        clear.claim(cx - fw / 2.0 - 300.0, cx + fw / 2.0 + 300.0, cy - fw / 2.0 - 300.0, cy + fw / 2.0 + 300.0,
                    mn - PLINTH_DEPTH, base + TOP_CLAIM)
        placed["hotel_fountain"] = placed.get("hotel_fountain", 0) + 1
        log(f"hotel on {block} at ({cx:.0f},{cy:.0f}), ground {mn:.0f}..{hi:.0f}, base {base:.0f}, "
            f"top {top_z:.0f}, lake {'built' if lake_built else 'not built'}")
        return True

    s = LOT_SHOP if use == "marquee_mall" else LOT
    lot, reasons = find_lot(clear, block, s)
    if lot is None:
        skip(f"{use} {block}", "no flat, clear footprint", "no spot in the block: " + ", ".join(sorted(set(reasons))))
        return False
    cx, cy, mn, hi, base = lot
    fw = s + 2 * PLINTH_RIM
    f = Frame(b, cx, cy, base)
    plinth(f, fw, mn, base)
    if use == "marquee_mall":
        b_mall(f, rng, s)
    elif use == "club":
        b_clubs(f, rng, s)
    elif use == "parking":
        b_parking(f, rng, s, rng.randint(4, 6))
    clear.claim(cx - fw / 2.0 - 200.0, cx + fw / 2.0 + 200.0, cy - fw / 2.0 - 200.0, cy + fw / 2.0 + 200.0,
                mn - PLINTH_DEPTH, base + TOP_CLAIM)
    placed[use] = placed.get(use, 0) + 1
    log(f"{use} on {block} at ({cx:.0f},{cy:.0f}), ground {mn:.0f}..{hi:.0f}, base {base:.0f}")
    return True



# ------------------------------------------------------------------ run
def run():
    load_materials()        # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    blocks = DP.theme_blocks(DISTRICT)
    for bad in DP.STRIP_ARENA_BLOCKS + [DP.STRIP_THEATER_BLOCK]:
        if bad in blocks:
            raise RuntimeError(f"{bad} is kept for jobs 64/65 and must not be built here")
    blvd = (OP.ROWS_OUT["S5"][1], OP.ROWS_OUT["S4"][0])
    log(f"the Strip: {DP.DISTRICTS[DISTRICT]['name']}, centre {DP.DISTRICTS[DISTRICT]['centre']}, "
        f"boulevard y {blvd[0]:.0f}..{blvd[1]:.0f}")
    uses = assign_uses(blocks)
    log("uses: " + ", ".join(f"{k}={uses[k]}" for k in blocks))

    clear = CC.Clearance(own_prefix=P, log=log)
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
