"""61. port_entry (prefix portx_, folder Bay/Port). Job section in unreal/Jobs/SWARM.md, job 61.

Ryan's request, word for word: "The only way in is by boat. The port of entry is Ellis Island: you arrive, fill out your
information, then enter the world."

What it builds:
- An island in open bay water. The spot is found by a clear-spot search inside district_plan.PORT_SEARCH: water all
  round, and at least 80 m from any shore, pad or pier. The search logs the spot it picked and why each other was refused.
  Footprint district_plan.PORT_ISLAND (70 m across x, 90 m along y). A stone seawall edge (ashlar, 1.2 m thick, 10 cm
  proud of the plaza) runs down to the sea bed, and a pale paved landing plaza with palms in planters and benches sits
  inside it.
- The arrivals hall, 44 m x 26 m and 19 m to the roof. White stone and silver glass: six tall arched windows on each long
  front (stone piers and a stone band between them), glass side walls with stone fins, a flat roof with an overhang, a
  glass-and-steel canopy over the plaza side, and a clock tower on the roof with a clock facing each way. Inside: five
  welcome counters with black tops down the middle (where people fill out their information), benches either side,
  two palms and warm light.
- Two ferry piers (36 m long, on piles, bollards at the corners) off the island's south side, each with a sleek white
  passenger ferry (about 30 m: white hull, grey waterline stripe, glass saloon and wheelhouse, stainless rails) moored
  beside it.
- On the mainland, a matching ferry pier (30 m) off the bank of the tower's waterfront plaza at
  district_plan.PORT_FERRY_MAINLAND, with one ferry moored beside it.

Run in the live editor:  py "Scripts/port_entry.py"
Log: port_entry.txt next to this script.
Safe to re-run: it destroys every portx_* actor first, then rebuilds. It removes nothing else, hides nothing, and never saves.
"""

import math
import os
import sys
import traceback

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import unreal

import city_clear
import city_plan
import district_plan as DP

PREFIX = "portx_"
FOLDER = "Bay/Port"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
SHAPE_MESH = {"cube": CUBE, "cyl": CYL, "sph": SPHERE}

# Existing materials only (checked against unreal/Content/ before this script was written).
MATS = {
    "stone": "/Game/Bay/MI_Bay_StoneWhite",
    "concrete": "/Game/Bay/MI_Bay_ConcreteWhite",
    "pave": "/Game/Bay/MI_Bay_PaveLight",
    "glass": "/Game/Bay/MI_Bay_GlassSilver",
    "ashlar": "/Game/Bay/SeawallDetail/M_Wallx_Ashlar",
    "steel": "/Game/Bay/M_Bay_Steel",
    "black": "/Game/Bay/ParkDetail/M_ParkX_BlackMetal",
    "leaf": "/Game/Bay/M_Bay_Leaf2",
    "fer_white": "/Game/Bay/BoatsDetail/M_Boatd_GelWhite",
    "fer_glass": "/Game/Bay/BoatsDetail/M_Boatd_Glass",
    "fer_grey": "/Game/Bay/BoatsDetail/M_Boatd_GelGrey",
    "fer_steel": "/Game/Bay/BoatsDetail/M_Boatd_Stainless",
}

WATER_Z = city_plan.WATER_Z          # -3750: bay water surface
FLOOR_Z = -3700.0                    # landing plaza top, level with the boardwalk
PIER_BOT = -3740.0                   # pier deck underside, 10 cm above the water
SEA_FALLBACK = -4550.0               # sea floor from city_ocean.py (ZT); used only where a trace finds nothing
SEARCH_STEP = 500.0                  # grid step for the island search, cm
BUF = 8000.0                         # 80 m of open water all round the island footprint
TERRAIN_SPAN = city_clear.TERRAIN_SPAN
SKIP_CLASSES = ("Landscape", "LandscapeProxy", "LandscapeStreamingProxy", "WorldPartitionHLOD")

ISL_W, ISL_L = DP.PORT_ISLAND        # 7000 x 9000 cm: 70 m across x, 90 m along y
ISL_HX, ISL_HY = ISL_W / 2.0, ISL_L / 2.0
ISL_WALL = 120.0                     # seawall thickness
RIM_TOP = FLOOR_Z + 10.0             # seawall edge stands 10 cm proud of the plaza

# Arrivals hall, as offsets from the island centre (cm).
HX0, HX1 = -2200.0, 2200.0          # 44 m across
HY0, HY1 = 1200.0, 3800.0           # 26 m deep; front (south) toward the plaza
FT = FLOOR_Z + 10.0                 # hall floor top
WALL_H = 1900.0                     # floor to roof underside: 19 m
W_TOP = FT + WALL_H
ZT = FT + 1200.0                    # top of the glass in each window (12 m)
ARCH_R = 250.0                      # arch radius: windows are 5 m wide
ARCH_TOP = ZT + ARCH_R              # the stone band starts here
ROOF_TOP = W_TOP + 80.0
N_WIN, WIN_W, PIER_W = 6, 500.0, 200.0   # 6 windows, 5 m wide, 2 m piers: 6*5 + 7*2 = 44 m
SIDE_T = 80.0                       # hall wall thickness
DOOR_H = 420.0                      # the front doorways: open to 4.2 m, glass above

# Mainland pier and ferry (absolute cm, from district_plan.PORT_FERRY_MAINLAND).
# Dec 12: moved off PORT_FERRY_MAINLAND's y 2000, which sits on the bay's pier1 (y 1500..1900, piles to y 1890) and its
# moored boats; the open water between pier1 and pier2 is clear.
MAIN_PIER = (6500.0, 9500.0, 200.0, 800.0)       # x0, x1, y0, y1: starts on the bank's edge at x 6500
MAIN_FERRY = (8000.0, -320.0, 0.0)               # origin x, y, yaw: alongside the pier's south edge

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

LOG_LINES = []
PARTS = {}          # (material key, shape key) -> list of Transforms, one instanced component per key
LIGHTS = []         # (x, y, z, (r, g, b), intensity, radius)
COUNTS = {}
CLEAR = None
WORLD = None
WATER_IGNORE = []


def log(msg):
    print(msg)
    LOG_LINES.append(str(msg))


def count(key, n=1):
    COUNTS[key] = COUNTS.get(key, 0) + n


def frange(a, b, step):
    out = []
    v = a
    while v < b:
        out.append(v)
        v += step
    return out


# ------------------------------------------------------------------ piece builders
def tf(x, y, z, yaw=0.0, roll=0.0, pitch=0.0, sx=100.0, sy=100.0, sz=100.0):
    """Transform from a centre and sizes in cm (engine shapes are 100 cm across at scale 1, centred)."""
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(sx / 100.0, sy / 100.0, sz / 100.0))


def add(mat, shape, t):
    PARTS.setdefault((mat, shape), []).append(t)


def box(mat, x0, x1, y0, y1, z0, z1):
    if x1 - x0 <= 0 or y1 - y0 <= 0 or z1 - z0 <= 0:
        count("degenerate_skipped")
        return
    add(mat, "cube", tf((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, 0, 0, 0, x1 - x0, y1 - y0, z1 - z0))


def wp(ox, oy, yaw, lx, ly):
    """Local (forward lx, left ly) on an object at (ox, oy) facing yaw, in world x, y."""
    c = math.cos(math.radians(yaw))
    s = math.sin(math.radians(yaw))
    return ox + c * lx - s * ly, oy + s * lx + c * ly


def rbox(mat, ox, oy, yaw, lx0, lx1, ly0, ly1, z0, z1):
    if lx1 - lx0 <= 0 or ly1 - ly0 <= 0 or z1 - z0 <= 0:
        count("degenerate_skipped")
        return
    x, y = wp(ox, oy, yaw, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
    add(mat, "cube", tf(x, y, (z0 + z1) / 2.0, yaw, 0, 0, lx1 - lx0, ly1 - ly0, z1 - z0))


def cyl(mat, x, y, z0, z1, d):
    if z1 - z0 <= 0:
        count("degenerate_skipped")
        return
    add(mat, "cyl", tf(x, y, (z0 + z1) / 2.0, 0, 0, 0, d, d, z1 - z0))


def disc_y(mat, x, y, z, d, t):
    """A round disc standing in an x-z plane (its axis along y), d across and t thick."""
    add(mat, "cyl", tf(x, y, z, 0, 90.0, 0, d, d, t))


def sph(mat, x, y, z, yaw, pitch, sx, sy, sz):
    add(mat, "sph", tf(x, y, z, yaw, 0, pitch, sx, sy, sz))


def palm(x, y, base, frond=280.0, seed=0):
    """A palm in a stone planter: 9 m trunk, seven drooping fronds."""
    top = base + 60.0 + 900.0
    cyl("stone", x, y, base, base + 60.0, 260.0)
    cyl("concrete", x, y, base + 60.0, top, 60.0)                  # pale trunk: no bark browns
    for k in range(7):
        th = (360.0 / 7.0) * k + seed * 23.0
        fx = x + math.cos(math.radians(th)) * frond * 0.4
        fy = y + math.sin(math.radians(th)) * frond * 0.4
        sph("leaf", fx, fy, top + 20.0, th, -18.0, frond, 45.0, 12.0)


def bench(x, y, base):
    box("stone", x - 120.0, x + 120.0, y - 30.0, y + 30.0, base + 40.0, base + 45.0)
    box("black", x - 110.0, x - 100.0, y - 25.0, y + 25.0, base, base + 40.0)
    box("black", x + 100.0, x + 110.0, y - 25.0, y + 25.0, base, base + 40.0)


def counter(x, y, base):
    """A welcome counter: white stone body, black top."""
    box("stone", x - 160.0, x + 160.0, y - 45.0, y + 45.0, base, base + 110.0)
    box("black", x - 170.0, x + 170.0, y - 55.0, y + 55.0, base + 110.0, base + 120.0)


def ferry(ox, oy, yaw):
    """A sleek white passenger ferry, about 30 m, on the water (hull bottom 40 cm under the surface)."""
    rbox("fer_white", ox, oy, yaw, -1400, 1400, -400, 400, -3790, -3700)        # hull
    rbox("fer_white", ox, oy, yaw, 1400, 1550, -260, 260, -3790, -3700)         # bow
    rbox("fer_grey", ox, oy, yaw, -1400, 1400, 398, 412, -3735, -3715)          # waterline stripe, both sides
    rbox("fer_grey", ox, oy, yaw, -1400, 1400, -412, -398, -3735, -3715)
    rbox("fer_white", ox, oy, yaw, -1200, 1100, -340, 340, -3700, -3300)        # saloon
    rbox("fer_glass", ox, oy, yaw, -1160, 1060, 340, 352, -3560, -3400)         # saloon windows
    rbox("fer_glass", ox, oy, yaw, -1160, 1060, -352, -340, -3560, -3400)
    rbox("fer_glass", ox, oy, yaw, 1100, 1112, -310, 310, -3560, -3400)
    rbox("fer_white", ox, oy, yaw, -900, 800, -300, 300, -3300, -3000)         # upper deck
    rbox("fer_glass", ox, oy, yaw, -860, 760, 300, 312, -3190, -3060)
    rbox("fer_glass", ox, oy, yaw, -860, 760, -312, -300, -3190, -3060)
    rbox("fer_steel", ox, oy, yaw, -880, 780, 296, 306, -3000, -2940)          # rails on the upper deck
    rbox("fer_steel", ox, oy, yaw, -880, 780, -306, -296, -3000, -2940)
    rbox("fer_white", ox, oy, yaw, 450, 850, -240, 240, -3000, -2700)          # wheelhouse
    rbox("fer_glass", ox, oy, yaw, 850, 862, -210, 210, -2900, -2760)
    ax, ay = wp(ox, oy, yaw, 600, 0)
    cyl("fer_steel", ax, ay, -2700, -2350, 15)                                 # antenna
    count("ferries")


def ferry_box(ox, oy, yaw):
    pts = [wp(ox, oy, yaw, lx, ly) for lx in (-1400, 1550) for ly in (-412, 412)]
    return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))


def pier(px0, px1, py0, py1, along_y):
    """A concrete deck on piles, at the water's edge height. Piles run down to the sea bed along both long edges."""
    box("concrete", px0, px1, py0, py1, PIER_BOT, FLOOR_Z)
    if along_y:
        pts = [(e, y) for e in (px0 + 150.0, px1 - 150.0) for y in frange(py0 + 300.0, py1 - 200.0, 600.0)]
    else:
        pts = [(x, e) for e in (py0 + 150.0, py1 - 150.0) for x in frange(px0 + 300.0, px1 - 200.0, 600.0)]
    for x, y in pts:
        cyl("steel", x, y, seabed_at(x, y) - 100.0, PIER_BOT, 80.0)
        count("piles")
    for x, y in ((px0 + 120.0, py0 + 120.0), (px1 - 120.0, py0 + 120.0),
                 (px0 + 120.0, py1 - 120.0), (px1 - 120.0, py1 - 120.0)):
        cyl("black", x, y, FLOOR_Z, FLOOR_Z + 40.0, 36.0)                       # mooring bollards
    count("piers")


def clock(cx, yf, s, zc):
    """A round clock on a tower face at y = yf. s = -1 for the south face (outward -y), +1 for the north face."""
    disc_y("black", cx, yf, zc, 440.0, 12.0)                     # black rim
    disc_y("concrete", cx, yf + s * 10.0, zc, 400.0, 8.0)        # white dial, proud of the rim
    ys, ye = sorted((yf + s * 14.0, yf + s * 17.0))
    box("black", cx - 6.0, cx + 6.0, ys, ye, zc - 6.0, zc + 110.0)     # hour hand
    box("black", cx - 6.0, cx + 160.0, ys, ye, zc - 6.0, zc + 6.0)     # minute hand


# ------------------------------------------------------------------ the island
def island_core(cx, cy):
    """Paved plaza columns from the sea bed up to the plaza top, one per 10 m cell, inside the seawall."""
    iw = (ISL_W - 2 * ISL_WALL) / 7.0
    il = (ISL_L - 2 * ISL_WALL) / 9.0
    for i in range(7):
        for j in range(9):
            xa = cx - ISL_HX + ISL_WALL + i * iw
            ya = cy - ISL_HY + ISL_WALL + j * il
            zb = seabed_at(xa + iw / 2.0, ya + il / 2.0) - 100.0
            box("pave", xa, xa + iw, ya, ya + il, zb, FLOOR_Z)


def wall_seg(xa, xb, ya, yb):
    z0 = seabed_at((xa + xb) / 2.0, (ya + yb) / 2.0) - 150.0
    box("ashlar", xa, xb, ya, yb, z0, RIM_TOP)
    count("wall_segments")


def island_ring(cx, cy):
    """The seawall edge: ashlar segments from the sea bed to the rim, all the way round."""
    x0, x1 = cx - ISL_HX, cx + ISL_HX
    y0, y1 = cy - ISL_HY, cy + ISL_HY
    sw = ISL_W / 7.0
    for i in range(7):
        xa = x0 + i * sw
        wall_seg(xa, xa + sw, y0, y0 + ISL_WALL)
        wall_seg(xa, xa + sw, y1 - ISL_WALL, y1)
    sl = (ISL_L - 2 * ISL_WALL) / 9.0
    for j in range(9):
        ya = y0 + ISL_WALL + j * sl
        wall_seg(x0, x0 + ISL_WALL, ya, ya + sl)
        wall_seg(x1 - ISL_WALL, x1, ya, ya + sl)


def facade(x0, x1, y0w, y1w, doors=()):
    """One long front of the hall: stone piers, a stone band on top, and six arched glass windows. The windows
    numbered in `doors` are open doorways below DOOR_H, glazed above a steel transom."""
    yc = (y0w + y1w) / 2.0
    starts = [x0 + PIER_W + i * (WIN_W + PIER_W) for i in range(N_WIN)]
    edges = []
    prev = x0
    for s in starts:
        edges.append((prev, s))
        prev = s + WIN_W
    edges.append((prev, x1))
    for a, b in edges:
        box("stone", a, b, y0w, y1w, FT, ARCH_TOP)
    box("stone", x0, x1, y0w, y1w, ARCH_TOP, W_TOP)
    for i, s in enumerate(starts):
        xc = s + WIN_W / 2.0
        if i in doors:                                                       # a walk-in doorway
            box("steel", s, s + WIN_W, yc - 12.0, yc + 12.0, FT + DOOR_H, FT + DOOR_H + 25.0)
            box("glass", s, s + WIN_W, yc - 8.0, yc + 8.0, FT + DOOR_H + 25.0, ZT)
        else:
            box("glass", s, s + WIN_W, yc - 8.0, yc + 8.0, FT + 1.0, ZT)     # glass to 12 m
        disc_y("glass", xc, yc, ZT, WIN_W, 20.0)                            # the arch top
        for k in range(8):                                                   # stone filling the corners of the arch
            za = ZT + k * ARCH_R / 8.0
            zb = za + ARCH_R / 8.0
            hw = math.sqrt(max(0.0, ARCH_R ** 2 - ((za + zb) / 2.0 - ZT) ** 2))
            box("stone", s, xc - hw, y0w, y1w, za, zb)
            box("stone", xc + hw, s + WIN_W, y0w, y1w, za, zb)
    count("windows", N_WIN - len(doors))
    count("doorways", len(doors))


def side_walls(x0, x1, y0, y1):
    """The short walls: silver glass with stone fins, full height."""
    ys0, ys1 = y0 + SIDE_T, y1 - SIDE_T
    box("glass", x0 + 32.0, x0 + 48.0, ys0, ys1, FT + 1.0, W_TOP - 10.0)
    box("glass", x1 - 48.0, x1 - 32.0, ys0, ys1, FT + 1.0, W_TOP - 10.0)
    for k in range(6):
        yf = ys0 + 40.0 + k * (ys1 - ys0 - 80.0) / 5.0
        box("stone", x0, x0 + SIDE_T, yf - 40.0, yf + 40.0, FT, W_TOP)
        box("stone", x1 - SIDE_T, x1, yf - 40.0, yf + 40.0, FT, W_TOP)


def build_hall(cx, cy):
    x0, x1 = cx + HX0, cx + HX1
    y0, y1 = cy + HY0, cy + HY1
    box("stone", x0, x1, y0, y1, FLOOR_Z, FT)                            # floor
    facade(x0, x1, y0, y0 + SIDE_T, doors=(2, 3))                        # front, facing the plaza: two doorways
    facade(x0, x1, y1 - SIDE_T, y1)                                      # back
    side_walls(x0, x1, y0, y1)
    box("stone", x0 - 600.0, x1 + 600.0, y0 - 600.0, y1 + 600.0, W_TOP, ROOF_TOP)   # roof, 6 m overhang
    # Canopy over the plaza side, on two slim steel posts.
    box("concrete", cx - 2400.0, cx + 2400.0, cy + 500.0, y0, FT + 600.0, FT + 660.0)
    for dx in (-2000.0, 2000.0):
        cyl("steel", cx + dx, cy + 850.0, FT, FT + 600.0, 60.0)
    # Clock tower on the roof, with a clock on the front and back faces.
    box("stone", cx - 400.0, cx + 400.0, cy + 2100.0, cy + 2900.0, ROOF_TOP, ROOF_TOP + 1800.0)
    clock(cx, cy + 2100.0, -1.0, ROOF_TOP + 1200.0)
    clock(cx, cy + 2900.0, 1.0, ROOF_TOP + 1200.0)
    # Welcome counters down the middle, benches either side, two palms.
    for dx in (-1200.0, -600.0, 0.0, 600.0, 1200.0):
        counter(cx + dx, cy + 2500.0, FT)
    for yb in (cy + 1900.0, cy + 3100.0):
        for dx in (-1600.0, -900.0, 900.0, 1600.0):
            bench(cx + dx, yb, FT)
    palm(cx - 1700.0, cy + 3300.0, FT, 200.0, seed=1)
    palm(cx + 1700.0, cy + 3300.0, FT, 200.0, seed=2)
    # Warm light inside (no shadows: they're not needed in here).
    for dx, dy in ((-1200.0, 2000.0), (1200.0, 2000.0), (-1200.0, 3400.0), (1200.0, 3400.0), (0.0, 2700.0)):
        LIGHTS.append((cx + dx, cy + dy, FT + 1500.0, (1.0, 0.97, 0.92), 4000.0, 2500.0))


def build_plaza(cx, cy):
    for dx, dy in ((-2800.0, -3400.0), (-2800.0, -2000.0), (-2800.0, -600.0),
                   (2800.0, -3400.0), (2800.0, -2000.0), (2800.0, -600.0),
                   (-1000.0, -3900.0), (1000.0, -3900.0)):
        palm(cx + dx, cy + dy, FLOOR_Z, 280.0, seed=int(dx + dy) % 5)
        LIGHTS.append((cx + dx + 150.0, cy + dy, FLOOR_Z + 350.0, (1.0, 0.9, 0.75), 900.0, 1400.0))
    for dx in (-1400.0, 1400.0):
        bench(cx + dx, cy - 2700.0, FLOOR_Z)
        bench(cx + dx, cy - 1200.0, FLOOR_Z)


def build_piers_and_ferries(cx, cy):
    # Two piers off the south face, each with a ferry moored on its outer side.
    py0, py1 = cy - 8100.0, cy - ISL_HY
    pier(cx - 3000.0, cx - 2400.0, py0, py1, True)
    pier(cx + 2400.0, cx + 3000.0, py0, py1, True)
    ferry(cx - 3500.0, cy - 6400.0, 90.0)
    ferry(cx + 3500.0, cy - 6400.0, 90.0)


def build_island(cx, cy):
    island_core(cx, cy)
    island_ring(cx, cy)
    build_plaza(cx, cy)
    build_hall(cx, cy)
    build_piers_and_ferries(cx, cy)


def build_mainland():
    x0, x1, y0, y1 = MAIN_PIER
    if not CLEAR.is_clear(x0, x1, y0, y1, -3800.0, -3600.0, margin=0.0, what="mainland pier"):
        count("mainland_skipped")
        return
    if not CLEAR.commit():
        count("mainland_skipped")
        return
    pier(x0, x1, y0, y1, False)
    fx, fy, fyaw = MAIN_FERRY
    fb = ferry_box(fx, fy, fyaw)
    if CLEAR.is_clear(fb[0], fb[1], fb[2], fb[3], -3800.0, -2300.0, margin=50.0, what="mainland ferry") and CLEAR.commit():
        ferry(fx, fy, fyaw)
    else:
        count("mainland_skipped")


# ------------------------------------------------------------------ the search
def surface_boxes():
    """Plan boxes of every mesh above the water that is too thin to count as an obstacle (piers, decks, slabs, pads).
    city_clear skips anything under 40 cm thick, so a thin pier deck would otherwise pass. Terrain is left out, as in
    city_clear. Instanced meshes are left to city_clear, whose boxes already cover them."""
    out = []
    for a in eas.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(PREFIX):
            continue
        if a.get_class().get_name().startswith(SKIP_CLASSES) or "HLOD" in label:
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible() or isinstance(c, unreal.InstancedStaticMeshComponent):
                continue
            o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
            if 2 * e.x > TERRAIN_SPAN and 2 * e.y > TERRAIN_SPAN:
                continue
            if o.z + e.z <= WATER_Z + 5.0:
                continue
            out.append((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, label))
    log("port_entry: %d above-water surfaces noted for the ring check" % len(out))
    return out


def plan_hit(q, surfaces):
    for x0, x1, y0, y1, label in surfaces:
        if q[0] < x1 and x0 < q[1] and q[2] < y1 and y0 < q[3]:
            return label
    return None


def in_water(x, y):
    return any(r[0] <= x <= r[1] and r[2] <= y <= r[3] for r in city_clear.WATER)


def water_all_round(bx0, bx1, by0, by1, step=2000.0):
    nx = int((bx1 - bx0) // step)
    ny = int((by1 - by0) // step)
    xs = [bx0 + i * step for i in range(nx + 1)] + [bx1]
    ys = [by0 + j * step for j in range(ny + 1)] + [by1]
    pts = [(x, by0) for x in xs] + [(x, by1) for x in xs] + [(bx0, y) for y in ys] + [(bx1, y) for y in ys]
    return all(in_water(x, y) for x, y in pts)


def find_site(surfaces):
    x0, x1, y0, y1 = DP.PORT_SEARCH
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    cands = [(x0 + i * SEARCH_STEP, y0 + j * SEARCH_STEP)
             for i in range(int((x1 - x0) // SEARCH_STEP) + 1)
             for j in range(int((y1 - y0) // SEARCH_STEP) + 1)]
    cands.sort(key=lambda p: math.hypot(p[0] - mx, p[1] - my))
    why = {}
    checked = 0
    for cx, cy in cands:
        checked += 1
        bx0, bx1 = cx - ISL_HX - BUF, cx + ISL_HX + BUF
        by0, by1 = cy - ISL_HY - BUF, cy + ISL_HY + BUF
        if not water_all_round(bx0, bx1, by0, by1):
            why["not open water all round"] = why.get("not open water all round", 0) + 1
            continue
        hit = plan_hit((bx0, bx1, by0, by1), surfaces)
        if hit:
            key = "shore, pad or pier: " + hit
            why[key] = why.get(key, 0) + 1
            continue
        hit = CLEAR.blocked_by(bx0, bx1, by0, by1, -5000.0, 20000.0, margin=0.0)
        if hit:
            key = "in the way: " + str(hit)
            why[key] = why.get(key, 0) + 1
            continue
        log("port_entry: site found at island centre (%.0f, %.0f) after %d of %d spots; refusals before it: %s"
            % (cx, cy, checked, len(cands), why or "none"))
        return cx, cy
    log("port_entry: no clear site in PORT_SEARCH after %d spots; refusals: %s" % (checked, why))
    return None


# ------------------------------------------------------------------ the sea bed and the build
def _trace_floor(x, y):
    r = unreal.SystemLibrary.line_trace_single(WORLD, unreal.Vector(x, y, -3000.0), unreal.Vector(x, y, -20000.0),
                                               unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, WATER_IGNORE,
                                               unreal.DrawDebugTrace.NONE, True)
    h = city_clear.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


def seabed_at(x, y):
    """Sea bed height under x, y, found by a trace that ignores the water surface. Falls back to SEA_FALLBACK."""
    z = _trace_floor(x, y)
    if z is None:
        count("seabed_fallback")
        return SEA_FALLBACK
    return z


def spawn_isms():
    so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    total = 0
    for mat, shape in sorted(PARTS):
        parts = PARTS[(mat, shape)]
        a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
        a.set_actor_label(PREFIX + mat + "_" + shape)
        a.set_folder_path(FOLDER)
        root = so.k2_gather_subobject_data_for_instance(a)[0]
        res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                   new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
        handle = res[0] if isinstance(res, tuple) else res
        comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
        comp.set_static_mesh(unreal.load_asset(SHAPE_MESH[shape]))
        comp.set_material(0, unreal.load_asset(MATS[mat]))
        a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the ISM or PIE aborts
        comp.set_mobility(unreal.ComponentMobility.STATIC)
        comp.add_instances(list(parts), False, True)
        total += len(parts)
    log("port_entry: %d instanced parts, %d instances" % (len(PARTS), total))


def spawn_lights():
    for k, (x, y, z, rgb, inten, rad) in enumerate(LIGHTS):
        try:
            a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z),
                                           unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
            a.set_actor_label(PREFIX + "light_%02d" % k)
            a.set_folder_path(FOLDER)
            pc = a.point_light_component
            pc.set_editor_property("intensity", inten)
            pc.set_editor_property("attenuation_radius", rad)
            pc.set_editor_property("cast_shadows", False)
            pc.set_editor_property("light_color", unreal.Color(r=int(rgb[0] * 255), g=int(rgb[1] * 255),
                                                               b=int(rgb[2] * 255), a=255))
            count("lights")
        except Exception as ex:
            log("light %d failed: %s" % (k, ex))


def main():
    global CLEAR, WORLD, WATER_IGNORE
    log("port_entry: start (prefix %s, folder %s)" % (PREFIX, FOLDER))
    removed = 0
    for a in list(eas.get_all_level_actors()):
        if a.get_actor_label().startswith(PREFIX):
            try:
                eas.destroy_actor(a)
                removed += 1
            except Exception as ex:
                log("destroy failed: %s" % ex)
    log("port_entry: removed %d old actors with prefix %s" % (removed, PREFIX))

    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    WATER_IGNORE = [a for a in eas.get_all_level_actors() if "water" in a.get_actor_label().lower()]
    CLEAR = city_clear.Clearance(own_prefix=PREFIX, log=log, allow_water=True, clear_vegetation=True)

    surfaces = surface_boxes()
    site = find_site(surfaces)
    if site is None:
        raise RuntimeError("no clear open-water spot inside PORT_SEARCH; nothing built")
    cx, cy = site
    centre_z = _trace_floor(cx, cy)
    log("port_entry: sea bed under the island centre: %s" % ("none (fallback %.0f)" % SEA_FALLBACK
                                                            if centre_z is None else "%.0f" % centre_z))

    build_island(cx, cy)
    CLEAR.claim(cx - ISL_HX, cx + ISL_HX, cy - ISL_HY, cy + ISL_HY, -5000.0, 20000.0)
    build_mainland()
    spawn_isms()
    spawn_lights()
    log("port_entry: done. island at (%.0f, %.0f). counts: %s; trees/shrubs cleared: %d"
        % (cx, cy, dict(sorted(COUNTS.items())), CLEAR.cleared))


try:
    main()
except Exception:
    log("port_entry ERROR:\n" + traceback.format_exc())
finally:
    txt = os.path.splitext(__file__)[0] + ".txt"
    with open(txt, "w") as fh:
        fh.write("\n".join(LOG_LINES) + "\n")
    print("port_entry: log wrote %s" % txt)
