"""cl_ep_dirt_hill (SWARM.md job 228): cleanup on the Neon District's back edge.

Ryan's request (CLEANUP_NOTES.md, word for word):
    "East pad: A bare dirt hill stands right behind the pad"
    Where: east side of the neon pad, x above 40800, y -10600..12900.
    What's wrong: The canal and the streets end at a wall of brown dirt.
    The hill has no plants, rocks or retaining wall.
    Done looks like: The pad has a finished back edge, and the hill behind
    it has planting and rock.

What it builds (label prefix cl228x_, folder City/Cleanup/EastPad), all
placed off run-time ground traces and Clearance checks, inside x 40800..46200,
y -10600..12900:
1. A finished back edge: an ashlar-block retaining wall following the hill toe
   (one block column every 100 cm, courses stacked from 80 cm under the local
   ground to 135 cm over it), stone coping blocks on top, and a gravel
   maintenance strip along its west (pad) side.
2. Planting on the hill: leafy trees (trunk, limbs, textured leaf-card
   crowns), shrubs in soil mounds, and quarry rocks scattered up the slope.
Skips (and logs) any spot with no land, water, or another actor in the way.

Additions only: destroys only its own cl228x_ actors. Hides nothing.

Run in the live editor (the PC session only, as RULES.md says):
    py "Scripts/cl_ep_dirt_hill.py"
Log: cl_ep_dirt_hill.txt next to this script. Safe to re-run.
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

P = "cl228x_"
FOLDER = "City/Cleanup/EastPad"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
SPHERE = "/Engine/BasicShapes/Sphere"

# Every mesh / material below was checked to exist under unreal/Content/.
MESH = {
    "coping": "/Game/Bay/SeawallDetail/SM_Wallx_Coping",
    "stone0": "/Game/Bay/SeawallDetail/SM_Wallx_Stone0",
    "stone1": "/Game/Bay/SeawallDetail/SM_Wallx_Stone1",
    "stone2": "/Game/Bay/SeawallDetail/SM_Wallx_Stone2",
    "stone3": "/Game/Bay/SeawallDetail/SM_Wallx_Stone3",
    "stone4": "/Game/Bay/SeawallDetail/SM_Wallx_Stone4",
    "stone5": "/Game/Bay/SeawallDetail/SM_Wallx_Stone5",
    "stone6": "/Game/Bay/SeawallDetail/SM_Wallx_Stone6",
    "stone7": "/Game/Bay/SeawallDetail/SM_Wallx_Stone7",
    "trunk": "/Game/City/StreetLife/SM_Lifex_Trunk",
    "limb": "/Game/City/StreetLife/SM_Lifex_Limb",
    "leafA": "/Game/City/StreetLife/SM_Lifex_LeafA",
    "leafB": "/Game/City/StreetLife/SM_Lifex_LeafB",
}
MAT = {
    "ashlar": "/Game/Bay/SeawallDetail/M_Wallx_Ashlar",
    "coping": "/Game/Bay/MI_Bay_StoneWhite",
    "gravel": "/Game/Bay/MI_Bay_Gravel",
    "soil": "/Game/City/Grid/MI_Grid_Soil",
    "bark": "/Game/City/StreetLife/MI_Lifex_BarkDark",
    "riprap": "/Game/Bay/SeawallDetail/M_Wallx_Riprap",
    "leaf0": "/Game/City/StreetLife/MI_Lifex_Leaf_s0",
    "leaf1": "/Game/City/StreetLife/MI_Lifex_Leaf_s1",
    "leaf2": "/Game/City/StreetLife/MI_Lifex_Leaf_s2",
    "leaf3": "/Game/City/StreetLife/MI_Lifex_Leaf_s3",
    "backing": "/Game/Materials/Exterior/M_Ext_Black",
}

# ------------------------------------------------------------------ area
Y_START, Y_END = -10600.0, 12900.0
X_MIN, X_MAX = 40800.0, 46200.0
STATION = 1000.0            # wall stations along y
SCAN_X0 = 40900.0           # toe scan starts here (800 cm east of the pad edge)
LAND_MIN = -3746.0          # above this counts as land (the water is at -3750)
WALL_OVER = 135.0           # wall top over the local toe ground
WALL_SINK = 80.0            # wall base under the local ground
BLOCK_LEN = 100.0           # ashlar block length along the wall
COURSE_H = 55.0             # ashlar course height

rng = random.Random(228)

L = []
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(msg):
    L.append(msg)


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z),
                            unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (mesh, material); each queue becomes one ISM actor."""

    def __init__(self, name):
        self.name, self.q = name, {}

    def _key_add(self, key, sm, mat_list, t, shadow=True):
        self.q.setdefault(key, (sm, mat_list, [], shadow))[2].append(t)

    def box(self, mat, x, y, z, sx, sy, sz, yaw=0.0, shadow=True):
        """Cube centred at (x, y, z), full size sx by sy by sz (cm)."""
        self._key_add(("cube", mat.get_name()), CUBE, [mat],
                      xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0), shadow)

    def ell(self, mat, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        self._key_add(("sph", mat.get_name()), SPHERE, [mat],
                      xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def addk(self, key, sm, mat_list, t, shadow=True):
        self._key_add(("raw", key), sm, mat_list, t, shadow)

    def seg(self, key, sm, mat, p0, p1, r):
        """A z-up, 100 cm tall, 50 cm radius mesh stretched from p0 (bottom) to p1 (top)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.addk(key, sm, [mat],
                  xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2,
                        yaw, r / 50.0, r / 50.0, ln / 100.0, pitch=pitch))

    def flush(self):
        n = 0
        for key, (sm, mat, ts, shadow) in self.q.items():
            ml = mat if isinstance(mat, list) else [mat]
            ism_actor("%s_%s_%s" % (self.name, key[0], key[1]), sm, ml, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log("%s: %d instances in %d actors" % (self.name, n, k))
        return n


M = {}
SM = {}


def load_assets():
    for k, path in MAT.items():
        m = unreal.load_asset(path)
        if m is None:
            raise RuntimeError("missing material (stopping): %s" % path)
        M[k] = m
    for k, path in MESH.items():
        m = unreal.load_asset(path)
        if m is None:
            raise RuntimeError("missing mesh (stopping): %s" % path)
        SM[k] = m


def is_land(g):
    return g is not None and g > LAND_MIN


def find_toe(clear, y):
    """First land x east of the pad on this row: the hill toe. None when open water."""
    x = SCAN_X0
    while x <= X_MAX:
        g = clear.ground(x, y)
        if is_land(g):
            return x, g
        x += 250.0
    return None


def ground_or(clear, x, y, default):
    g = clear.ground(x, y)
    return default if g is None else g


def build_wall(clear, bt, cop, grv, y0, y1, toe0, toe1):
    """One retaining-wall run between two toe points; coping; gravel strip west of it."""
    (x0, g0), (x1, g1) = toe0, toe1
    dx, dy = x1 - x0, y1 - y0
    run = math.hypot(dx, dy)
    if run < 1.0:
        return 0
    yaw = math.degrees(math.atan2(dy, dx))
    # West-pointing normal (toward the pad): the gravel strip goes there.
    nx, ny = -dy / run, dx / run
    if nx > 0:
        nx, ny = -nx, -ny
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    top = max(g0, g1) + WALL_OVER
    base = min(g0, g1) - WALL_SINK
    ux, uy = dx / run, dy / run
    # Axis-aligned bounds of the rotated wall (wall half-thickness 30, coping
    # half-width 70, plus margin) for the clearance check.
    hx = (abs(dx) + 160.0) / 2.0
    hy = (abs(dy) + 160.0) / 2.0
    x0b, x1b = mx - hx, mx + hx
    y0b, y1b = my - hy, my + hy
    gx, gy = mx + nx * 230.0, my + ny * 230.0
    # Axis-aligned bounds of the rotated gravel strip (220 wide, run long).
    ghx = (abs(nx) * 220.0 + abs(ux) * run) / 2.0 + 60.0
    ghy = (abs(ny) * 220.0 + abs(uy) * run) / 2.0 + 60.0
    gg0 = ground_or(clear, gx - ux * run / 2.0 * 0.9, gy - uy * run / 2.0 * 0.9, g0)
    gg1 = ground_or(clear, gx + ux * run / 2.0 * 0.9, gy + uy * run / 2.0 * 0.9, g1)
    gtop = max(gg0, gg1) + 12.0
    gbase = min(gg0, gg1) - 50.0
    what = "wall y %.0f..%.0f" % (y0, y1)
    if not clear.is_clear(x0b, x1b, y0b, y1b, base, top + 40.0, what=what):
        return 0
    if not clear.is_clear(gx - ghx, gx + ghx, gy - ghy, gy + ghy,
                           gbase, gtop + 2.0, what="gravel y %.0f..%.0f" % (y0, y1)):
        clear.rollback()
        return 0
    # Ashlar courses: one 100 cm block column after another along the run
    # (sx runs along the wall under this yaw, sy across it). A dark backing
    # box sits 35 cm behind the block faces so the 3 cm joints read as
    # recessed mortar instead of see-through slits.
    n = max(1, int(round(run / BLOCK_LEN)))
    step = run / n
    courses = max(1, int(math.ceil((top - base) / COURSE_H)))
    for i in range(n):
        d = (i + 0.5) * step
        cx, cy = x0 + ux * d, y0 + uy * d
        cg = ground_or(clear, cx, cy, (g0 + g1) / 2.0)
        cbase = cg - WALL_SINK
        for c in range(courses):
            z0 = cbase + c * COURSE_H
            if z0 >= top:
                break
            z1 = min(z0 + COURSE_H, top)
            bt.box(M["ashlar"], cx, cy, (z0 + z1) / 2.0, step - 3.0, 60.0, z1 - z0, yaw)
    bt.box(M["backing"], mx - nx * 18.0, my - ny * 18.0, (base + top) / 2.0,
           run, 30.0, top - base, yaw)
    # Coping (SM_Wallx_Coping: 40 wide in x, 100 long in y, 22 tall, centred):
    # turned so its length lies along the run, in ~2 m pieces (longer runs
    # would stretch the end chamfers), sunk half a cm into the top course.
    cyaw = yaw + 90.0
    m2 = max(1, int(round(run / 200.0)))
    cs = run / m2
    for j in range(m2):
        dd = (j + 0.5) * cs - run / 2.0
        cop.addk("coping", SM["coping"], [M["coping"]],
                 xform(mx + ux * dd, my + uy * dd, top + 10.5, cyaw, 3.5, cs / 100.0, 1.0))
    # Gravel strip: 220 cm wide sub-pieces, each top 12 cm over its own ground
    # and sunk 50 cm in, so the strip follows the grade instead of floating.
    glen = 250.0
    m = max(1, int(round(run / glen)))
    gs = run / m
    gyaw = math.degrees(math.atan2(ny, nx))
    for j in range(m):
        dd = (j + 0.5) * gs - run / 2.0
        px, py = gx + ux * dd, gy + uy * dd
        pg = ground_or(clear, px, py, (gg0 + gg1) / 2.0)
        grv.box(M["gravel"], px, py, pg - 19.0, 220.0, gs, 62.0, gyaw)
    clear.claim(x0b, x1b, y0b, y1b, base, top + 40.0)
    clear.claim(gx - ghx, gx + ghx, gy - ghy, gy + ghy, gbase, gtop + 2.0)
    log("built %s (top %.0f)" % (what, top))
    return 1


LEAF_MATS = ("leaf0", "leaf1", "leaf2", "leaf3")


def steep(clear, x, y, g, limit=0.3):
    """True when the ground tilts more than limit (rise over 200 cm): trees and
    shrubs would float on the downhill side, so only rocks go there."""
    gx = clear.ground(x + 200.0, y)
    gy = clear.ground(x, y + 200.0)
    if gx is None or gy is None:
        return True
    return abs(gx - g) > 200.0 * limit or abs(gy - g) > 200.0 * limit


def build_tree(clear, bt, x, y, n):
    g = clear.ground(x, y)
    if not is_land(g):
        log("skip tree %d: no land at (%.0f, %.0f)" % (n, x, y))
        return False
    if steep(clear, x, y, g):
        return False
    r = 350.0
    what = "tree %d (%.0f, %.0f)" % (n, x, y)
    if not clear.is_clear(x - r, x + r, y - r, y + r, g - 30.0, g + 1050.0, what=what):
        return False
    h = rng.uniform(380.0, 520.0)
    lean = rng.uniform(-4.0, 4.0)
    tx, ty = x + lean * h / 100.0, y + rng.uniform(-3.0, 3.0) * h / 100.0
    bt.seg("trunk", SM["trunk"], M["bark"], (x, y, g - 30.0), (tx, ty, g + h), rng.uniform(26.0, 34.0))
    nlimb = rng.randint(3, 4)
    tops = []
    for i in range(nlimb):
        a = rng.uniform(0.0, 360.0)
        lh = g + h * rng.uniform(0.55, 0.85)
        ll = rng.uniform(130.0, 190.0)
        ex = tx + math.cos(math.radians(a)) * ll
        ey = ty + math.sin(math.radians(a)) * ll
        ez = lh + rng.uniform(60.0, 130.0)
        bt.seg("limb", SM["limb"], M["bark"], (tx, ty, lh), (ex, ey, ez), rng.uniform(10.0, 14.0))
        tops.append((ex, ey, ez))
    tops.append((tx, ty, g + h + 40.0))
    for (cx, cy, cz) in tops:
        for _ in range(rng.randint(2, 3)):
            mesh = SM["leafA"] if rng.random() < 0.5 else SM["leafB"]
            tag = "A" if mesh is SM["leafA"] else "B"
            lm = M[rng.choice(LEAF_MATS)]
            s = rng.uniform(1.4, 2.0)
            bt.addk("leaf_%s" % tag, mesh, [lm],
                    xform(cx + rng.uniform(-50.0, 50.0), cy + rng.uniform(-50.0, 50.0),
                          cz + rng.uniform(-60.0, 60.0), rng.uniform(0.0, 360.0),
                          s, s * rng.uniform(0.9, 1.1), rng.uniform(1.2, 1.8),
                          pitch=rng.uniform(-14.0, 14.0), roll=rng.uniform(-14.0, 14.0)))
    bt.ell(M["soil"], x, y, g - 10.0, rng.uniform(120.0, 170.0),
           rng.uniform(120.0, 170.0), 42.0, rng.uniform(0.0, 180.0))
    clear.claim(x - r, x + r, y - r, y + r, g - 30.0, g + 1050.0)
    return True


def build_shrub(clear, bt, x, y, n):
    g = clear.ground(x, y)
    if not is_land(g):
        return False
    if steep(clear, x, y, g):
        return False
    r = 140.0
    what = "shrub %d (%.0f, %.0f)" % (n, x, y)
    if not clear.is_clear(x - r, x + r, y - r, y + r, g - 20.0, g + 260.0, what=what):
        return False
    bt.ell(M["soil"], x, y, g - 8.0, rng.uniform(90.0, 130.0),
           rng.uniform(90.0, 130.0), 30.0, rng.uniform(0.0, 180.0))
    for _ in range(rng.randint(3, 4)):
        mesh = SM["leafA"] if rng.random() < 0.5 else SM["leafB"]
        tag = "A" if mesh is SM["leafA"] else "B"
        lm = M[rng.choice(LEAF_MATS)]
        s = rng.uniform(0.7, 1.2)
        bt.addk("leaf_%s" % tag, mesh, [lm],
                xform(x + rng.uniform(-70.0, 70.0), y + rng.uniform(-70.0, 70.0),
                      g + rng.uniform(50.0, 130.0), rng.uniform(0.0, 360.0),
                      s, s * rng.uniform(0.9, 1.1), rng.uniform(0.7, 1.0),
                      pitch=rng.uniform(-14.0, 14.0), roll=rng.uniform(-14.0, 14.0)))
    clear.claim(x - r, x + r, y - r, y + r, g - 20.0, g + 260.0)
    return True


def build_rock(clear, bt, x, y, n):
    g = clear.ground(x, y)
    if not is_land(g):
        return False
    s = rng.uniform(0.8, 2.0)
    r = 70.0 * s
    what = "rock %d (%.0f, %.0f)" % (n, x, y)
    if not clear.is_clear(x - r, x + r, y - r, y + r, g - 60.0, g + 140.0 * s, what=what):
        return False
    key = "stone%d" % rng.randint(0, 7)
    bt.addk(key, SM[key], [M["riprap"]],
            xform(x, y, g + 8.0 * s, rng.uniform(0.0, 360.0), s, s * rng.uniform(0.85, 1.1),
                  s * rng.uniform(0.7, 0.9), pitch=rng.uniform(-12.0, 12.0),
                  roll=rng.uniform(-12.0, 12.0)))
    clear.claim(x - r, x + r, y - r, y + r, g - 60.0, g + 140.0 * s)
    return True


def run():
    prior = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        eas.destroy_actor(a)
    log("destroyed %d old %s actors" % (len(prior), P))

    load_assets()
    # The whole pad sits inside city_clear's bay WATER rectangle, and so does
    # the hill behind it: allow_water, and keep off water with LAND_MIN checks.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    bt = Batch("wall")
    cop = Batch("cope")
    grv = Batch("path")
    veg = Batch("veg")
    rok = Batch("rock")

    # --- 1. the hill toe, one station per 10 m
    ys = []
    y = Y_START
    while y < Y_END:
        ys.append(y)
        y += STATION
    ys.append(Y_END)
    toes = []
    for yy in ys:
        t = find_toe(clear, yy)
        if t is None:
            log("skip station y %.0f: open water east of the pad" % yy)
            toes.append(None)
        else:
            toes.append(t)
    walls = 0
    for i in range(len(ys) - 1):
        if toes[i] is None or toes[i + 1] is None:
            continue
        walls += build_wall(clear, bt, cop, grv, ys[i], ys[i + 1], toes[i], toes[i + 1])
    log("retaining wall: %d runs" % walls)

    # --- 2. planting up the slope, in bands east of each toe
    trees = shrubs = rocks = 0
    n = 0
    for i, yy in enumerate(ys[:-1]):
        if toes[i] is None:
            continue
        tx = toes[i][0]
        for k in range(8):
            n += 1
            x = tx + rng.uniform(500.0, 4200.0)
            if x < X_MIN or x > X_MAX:
                continue
            y = yy + rng.uniform(0.0, STATION)
            if y < Y_START or y > Y_END:
                continue
            kind = rng.random()
            if trees < 110 and kind < 0.30:
                if build_tree(clear, veg, x, y, n):
                    trees += 1
            elif shrubs < 220 and kind < 0.72:
                if build_shrub(clear, veg, x, y, n):
                    shrubs += 1
            elif rocks < 90:
                if build_rock(clear, rok, x, y, n):
                    rocks += 1
    # --- 3. shrubs along the wall toe where the gravel meets the hill
    for i, yy in enumerate(ys[:-1]):
        if toes[i] is None:
            continue
        tx = toes[i][0]
        for k in range(4):
            n += 1
            x = tx + rng.uniform(150.0, 420.0)
            y = yy + rng.uniform(0.0, STATION)
            if x < X_MIN or x > X_MAX or y < Y_START or y > Y_END:
                continue
            if shrubs < 260 and build_shrub(clear, veg, x, y, n):
                shrubs += 1
    log("planting: %d trees, %d shrubs, %d rocks" % (trees, shrubs, rocks))

    bt.flush()
    cop.flush()
    grv.flush()
    veg.flush()
    rok.flush()
    log("done: %d wall runs, %d trees, %d shrubs, %d rocks" % (walls, trees, shrubs, rocks))


try:
    run()
except Exception:
    L.append("ERROR:\n" + traceback.format_exc())
finally:
    try:
        with open(LOG_PATH, "w") as f:
            f.write("\n".join(L) + "\n")
    except Exception:
        pass
