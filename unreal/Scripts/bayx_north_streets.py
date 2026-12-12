"""bayx_north_streets: job 45 of the office swarm, the north pad in the bay: hide the old blocky towers, lay a real
street grid on the pad, and hand its blocks to jobs 46-47.

SWARM.md job 45, word for word:
    "As job 42, on the north pad: hide `bay_b1023`-`bay_b1040` (including the 315 m spike, `bay_b1032`), lay the grid,
    tie an avenue into the downtown ground at the pad's west edge (x about -4000), and write
    `unreal/Scripts/bayx_north_blocks.json`."
SWARM.md job 42, the job this one copies, word for word:
    "Hide `bay_b1000`-`bay_b1022` (log each label; stop with an error if none are found on the first run). Then lay a
    street grid on the east pad: blocks about 60-90 m, streets 20-30 m with asphalt, lane markings, kerbs, 5 m
    sidewalks, zebra crossings at every junction, street lamps every 25 m, and a waterfront road or promenade round
    the pad's edge. Tie one avenue into `bay_ground_south` where the pad meets it (x 24000..30000, y about -10000),
    butting the asphalt edge to edge at the same height. Write the block rectangles you made to
    `unreal/Scripts/bayx_east_blocks.json` (x0, x1, y0, y1, ground z) so jobs 43 and 44 build to them."

Ryan (Dec 12): "Be careful they don't destroy any of the city that's already built that we like."

Where: the north pad, `bay_slab_n` from tower_city_bay.py: x -4000..9000, y 24000..40000, slab top z -3740
(SWARM.md's Outside cleanup note). The old towers on it are bay_b1023-bay_b1040 (the 315 m spike is bay_b1032).

What this script does (label prefix bxns_, folder Bay/North/Streets, no new assets):
1. HIDES, never deletes or moves, the old pad towers: every static mesh component's visibility off, every component
   hidden in game, the actor hidden in game and in the editor. One log line per label. On a re-run they are already
   hidden; that is logged and is fine. On the first run, finding none is an error (they must be there).
2. Destroys only its own bxns_* actors from an earlier run, then rebuilds (running twice gives the same result).
3. Lays the grid on the pad: 20 m streets (5 m sidewalks, 10 m carriageway) with asphalt, granite kerbs, concrete
   sidewalks, double-yellow centre lines, white edge lines, a zebra crossing and a stop bar on every junction leg,
   dropped kerbs with tactile paving at every crossing, a manhole at every junction and street stretch, street lamps
   every 25 m, and a 6.5 m waterfront avenue along the pad's west edge.
4. Two 74 x 50 m blocks are left between the streets for jobs 46 (towers) and 47 (street life); their rectangles and
   ground z go to bayx_north_blocks.json (with the pad, the levels and the street rectangles).
5. Ties the waterfront avenue into the ground at the pad's west edge (x -4000) with a short sloped ramp when the
   measured ground there allows it; logs a skip when it does not.

Heights: everything is set off the pad's measured top: asphalt +2 cm, sidewalk and kerb top +17 cm (15 cm kerb
reveal), block pad +16.5 cm, paint +2.5 cm, dropped kerb +3 cm. Nothing is placed from a guessed absolute height.

Water: the pad stands in the bay, so the Clearance is built with allow_water=True. The bay water rectangle in
city_clear is a plan-area guard for open water; this pad is a built seawall slab (top -3740, dry), and every piece
also has to stand at the pad top, so no piece can land on open water. The marina (job 29) stays the only job that
builds on open water.

Clearance: one city_clear.Clearance(own_prefix="bxns_") for the run; every piece (or group) is checked with
is_clear before it is placed, and anything not clear is skipped and logged.

No save step: whoever reviews the result saves it.
Run in the live editor (the PC session only, as RULES.md says):
    py "Scripts/bayx_north_streets.py"
Log: bayx_north_streets.txt next to this script.
"""
import json
import math
import os
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402

# ------------------------------------------------------------------ names and paths
P = "bxns_"
FOLDER = "Bay/North/Streets"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
JSON_PATH = os.path.join(HERE, "bayx_north_blocks.json")

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"

# existing materials only (all on main under /Game/City): the downtown grid's own surfaces, then street-life metal
M_ASPH = "/Game/City/Grid/MI_Grid_Asphalt_Junction"       # plain asphalt (the lane-track ones are tuned for downtown)
M_WALK_X = "/Game/City/Grid/MI_Grid_WalkX"
M_WALK_Y = "/Game/City/Grid/MI_Grid_WalkY"
M_GRANITE = "/Game/City/Grid/MI_Grid_Granite"
M_PAINT_W = "/Game/City/Grid/MI_Grid_PaintWhite"
M_PAINT_Y = "/Game/City/Grid/MI_Grid_PaintYellow"
M_LOT = "/Game/City/Grid/MI_Grid_LotPad"
M_MANHOLE = "/Game/City/Grid/MI_Grid_Manhole"
M_LAMP_STEEL = "/Game/City/StreetLife/M_Lifex_BrushedSteel"
M_LAMP_BLACK = "/Game/City/StreetLife/M_Lifex_Black"
M_LAMP_GLOW = "/Game/City/StreetLife/M_Lifex_LampGlow"

# ------------------------------------------------------------------ the pad
PAD = (-4000.0, 9000.0, 24000.0, 40000.0)     # x0, x1, y0, y1 of bay_slab_n
PAD_TOP = -3740.0                             # SWARM.md: slab top z -3740; measured at run time and checked
PAD_TOL = 8.0
WATER_Z = -3750.0

# ------------------------------------------------------------------ the grid (cm)
GRID_X0, GRID_X1 = -3350.0, 9000.0            # street area; west of GRID_X0 is the waterfront avenue
GRID_Y0, GRID_Y1 = 24000.0, 40000.0
WALK_X0 = -2400.0                            # west edge of the sidewalk grid (east of it: the promenade column)
STREET = 2000.0                              # 20 m street
WALK = CP.SIDEWALK                           # 5 m sidewalks (city_plan.SIDEWALK)
ROAD_HALF = (STREET - 2 * WALK) / 2.0         # 10 m carriageway, 5 m each side
AVE_X = [(-2400.0, -400.0), (7000.0, 9000.0)]                 # north-south streets (x ranges)
CRS_Y = [(24000.0, 26000.0), (31000.0, 33000.0), (38000.0, 40000.0)]   # east-west streets (y ranges)
BLOCKS = [("N1", -400.0, 7000.0, 26000.0, 31000.0),           # (name, x0, x1, y0, y1): 74 x 50 m for jobs 46-47
          ("N2", -400.0, 7000.0, 33000.0, 38000.0)]
WEST_AVE = (-4000.0, -3350.0, 25600.0, 40000.0)               # waterfront avenue x0, x1, y0, y1
BOARDWALK = (-3290.0, -2500.0, 6500.0, 30000.0)               # tower_city_bay.py's old raised boardwalk (never touched)

# ------------------------------------------------------------------ heights over the pad top
ASPH = 2.0            # asphalt top
PAINT_BOT, PAINT_TOP = ASPH - 0.2, ASPH + 0.5
REVEAL = 15.0
SW = ASPH + REVEAL    # sidewalk / kerb top (15 cm kerb reveal)
LOT = SW - 0.5        # block pad, 0.5 cm under the sidewalk so no two tops are level
KERB_W = 25.0
DROP_TOP = ASPH + 1.0  # dropped kerb stone, 1 cm over the asphalt
LAMP_H = 800.0

TOWER_MIN, TOWER_MAX = 1023, 1040
TOWER_RX = re.compile(r"^bay_b(\d+)(?:_|$)")

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
L = []


def log(msg):
    L.append(str(msg))
    print("BXNS", msg)


# ------------------------------------------------------------------ small helpers
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def local(x, y, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (x, y, yaw), per RULES.md."""
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


def spans(a0, a1, cuts):
    """Pieces of a0..a1 outside every (c0, c1) in cuts."""
    out, s = [], a0
    for c0, c1 in sorted(cuts):
        if c1 <= s or c0 >= a1:
            continue
        if c0 > s:
            out.append((s, min(c0, a1)))
        s = max(s, c1)
    if s < a1:
        out.append((s, a1))
    return out


def subtract(r, cut):
    """The rectangle r=(x0, x1, y0, y1) minus cut, as up to four rectangles."""
    x0, x1, y0, y1 = r
    cx0, cx1, cy0, cy1 = cut
    if cx1 <= x0 or cx0 >= x1 or cy1 <= y0 or cy0 >= y1:
        return [r]
    out = []
    if y0 < cy0:
        out.append((x0, x1, y0, min(y1, cy0)))
    if cy1 < y1:
        out.append((x0, x1, max(y0, cy1), y1))
    my0, my1 = max(y0, cy0), min(y1, cy1)
    if x0 < cx0:
        out.append((x0, min(x1, cx0), my0, my1))
    if cx1 < x1:
        out.append((max(x0, cx1), x1, my0, my1))
    return [(a, b, c, d) for a, b, c, d in out if b - a > 0.5 and d - c > 0.5]


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh + material (an InstancedStaticMeshComponent)."""
    a = EAS.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(unreal.load_asset(sm) if isinstance(sm, str) else sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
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
    """Instances queued by (part key, mesh); each pair becomes one ISM actor, labelled bxns_<key>."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        self.q.setdefault((key, mesh), (mat, [], shadow))[1].append(t)

    def box(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.01 or y1 - y0 < 0.01 or z1 - z0 < 0.01:
            return
        self.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0,
                                      (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0), shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        z0, z1 = sorted((z0, z1))
        if z1 - z0 < 0.01:
            return
        self.add(key, CYL, mat, xform(x, y, (z0 + z1) / 2, 0.0, r / 50.0, r / 50.0, (z1 - z0) / 100.0), shadow)

    def wedge(self, key, mat, ax, ay, az, bx, by, bz, width, thick, shadow=True):
        """A sloped slab whose TOP face runs from (ax, ay, az) to (bx, by, bz), `width` across, `thick` deep."""
        dx, dy, dz = bx - ax, by - ay, bz - az
        run = math.hypot(dx, dy)
        if run < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, run))
        sz = thick / 100.0
        sx = math.hypot(run, dz) / 100.0
        th, ps = math.radians(pitch), math.radians(yaw)
        # the cube centre sits half a thickness under the top face's centre, along the rotated local -z
        ox = -50.0 * sz * math.sin(th) * math.cos(ps)
        oy = -50.0 * sz * math.sin(th) * math.sin(ps)
        oz = -50.0 * sz * math.cos(th)
        self.add(key, CUBE, mat, xform((ax + bx) / 2 + ox, (ay + by) / 2 + oy, (az + bz) / 2 + oz,
                                      yaw, sx, width / 100.0, sz, pitch=pitch), shadow)

    def flush(self):
        n = 0
        for (key, mesh), (mat, ts, shadow) in self.q.items():
            ism_actor(key, mesh, mat, ts, shadow)
            n += len(ts)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        self.q = {}


# ------------------------------------------------------------------ materials
def load_materials():
    paths = {"asph": M_ASPH, "walk_x": M_WALK_X, "walk_y": M_WALK_Y, "granite": M_GRANITE,
             "paint_w": M_PAINT_W, "paint_y": M_PAINT_Y, "lot": M_LOT, "manhole": M_MANHOLE,
             "lamp_steel": M_LAMP_STEEL, "lamp_black": M_LAMP_BLACK, "lamp_glow": M_LAMP_GLOW}
    out, missing = {}, []
    for key, path in paths.items():
        m = unreal.load_asset(path)
        if m is None:
            missing.append(path)
        else:
            out[key] = m
    if missing:
        raise RuntimeError("missing materials (should be on main under /Game/City): " + ", ".join(missing))
    log("materials: %d existing ones loaded, none created" % len(out))
    return out


# ------------------------------------------------------------------ the old pad towers: hide, never delete
def hide_components(a):
    n = 0
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        c.set_visibility(False)
        c.set_hidden_in_game(True)
        n += 1
    return n


def hide_old_towers(first_run):
    found = []
    for a in EAS.get_all_level_actors():
        m = TOWER_RX.match(a.get_actor_label())
        if m and TOWER_MIN <= int(m.group(1)) <= TOWER_MAX:
            found.append(a)
    if first_run and not found:
        raise RuntimeError("first run but no bay_b%d-bay_b%d actors found: the old north pad towers are missing, "
                           "nothing was hidden" % (TOWER_MIN, TOWER_MAX))
    numbers = sorted({int(TOWER_RX.match(a.get_actor_label()).group(1)) for a in found})
    log("old north pad towers bay_b%d-bay_b%d: %d actors, building numbers %s"
        % (TOWER_MIN, TOWER_MAX, len(found), ",".join(str(n) for n in numbers) if numbers else "none"))
    missing = [n for n in range(TOWER_MIN, TOWER_MAX + 1) if n not in numbers]
    if missing:
        log("building numbers not found (%s): %s"
            % ("first run" if first_run else "already gone on a re-run", ",".join(str(n) for n in missing)))
    for a in found:
        label = a.get_actor_label()
        done = []
        for name, fn in (("components invisible", lambda a=a: hide_components(a)),
                         ("hidden in game", lambda a=a: a.set_actor_hidden_in_game(True)),
                         ("hidden in editor", lambda a=a: a.set_is_temporarily_hidden_in_editor(True))):
            try:
                r = fn()
                done.append(name + (" (%d)" % r if isinstance(r, int) else ""))
            except Exception as e:  # noqa: BLE001
                log("%s: %s failed (%s)" % (label, name, e))
        log("HID %s (not destroyed): %s" % (label, ", ".join(done) or "nothing"))
    return len(found)


# ------------------------------------------------------------------ the pad
def measure_pad(clear):
    """The pad top: the lowest surface above the water over the pad, i.e. the slab where no old tower covers it."""
    xs = [PAD[0] + (i + 0.5) * (PAD[1] - PAD[0]) / 8.0 for i in range(8)]
    ys = [PAD[2] + (j + 0.5) * (PAD[3] - PAD[2]) / 10.0 for j in range(10)]
    samples = [clear.ground(x, y) for x in xs for y in ys]
    cands = [z for z in samples if z is not None and z > WATER_Z + 1.0]
    if not cands:
        raise RuntimeError("no ground above the water over the north pad (%d traces): is bay_slab_n there?"
                           % len(samples))
    pad = min(cands)
    if abs(pad - PAD_TOP) > PAD_TOL:
        raise RuntimeError("north pad top measured %.1f, expected about %.1f (SWARM.md): stopping before building "
                           "at the wrong height" % (pad, PAD_TOP))
    log("pad top z %.1f measured (%d traces, lowest above the water)" % (pad, len(samples)))
    return pad


def road_rects():
    """(x0, x1, y0, y1) of every asphalt carriageway: avenues, cross streets and the waterfront avenue."""
    out = []
    for a0, a1 in AVE_X:
        out.append((a0 + WALK, a1 - WALK, GRID_Y0, GRID_Y1))
    for c0, c1 in CRS_Y:
        out.append((GRID_X0, GRID_X1, c0 + WALK, c1 - WALK))
    out.append((WEST_AVE[0], WEST_AVE[1], WEST_AVE[2], WEST_AVE[3]))
    return out


def junction_rects():
    return [(a0 + WALK, a1 - WALK, c0 + WALK, c1 - WALK) for a0, a1 in AVE_X for c0, c1 in CRS_Y]


def street_rects():
    """(kind, x0, x1, y0, y1) of every street area this job lays (carriageway plus its sidewalks)."""
    out = [("waterfront_avenue", WEST_AVE[0], WEST_AVE[1], WEST_AVE[2], WEST_AVE[3])]
    for a0, a1 in AVE_X:
        out.append(("avenue", a0, a1, GRID_Y0, GRID_Y1))
    for c0, c1 in CRS_Y:
        out.append(("cross_street", GRID_X0, GRID_X1, c0, c1))
    return out


def is_road(x, y):
    return any(r[0] < x < r[1] and r[2] < y < r[3] for r in road_rects())


def edges_to_road(x0, x1, y0, y1):
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    return {"W": is_road(x0 - 1.0, my), "E": is_road(x1 + 1.0, my),
            "S": is_road(mx, y0 - 1.0), "N": is_road(mx, y1 + 1.0)}


def paving_cells():
    """The sidewalk cells of the grid: every cell of the street cuts that is neither a carriageway nor a block."""
    xs = sorted({WALK_X0, GRID_X1} | {v for a in AVE_X for v in (a[0], a[0] + WALK, a[1] - WALK, a[1])})
    ys = sorted({GRID_Y0, GRID_Y1} | {v for c in CRS_Y for v in (c[0], c[0] + WALK, c[1] - WALK, c[1])})
    roads = road_rects()
    out = []
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            if any(r[0] <= cx <= r[1] and r[2] <= cy <= r[3] for r in roads):
                continue
            if any(b[1] <= cx <= b[2] and b[3] <= cy <= b[4] for b in BLOCKS):
                continue
            out.append((x0, x1, y0, y1))
    return out


PROMENADE = [(GRID_X0, WALK_X0, 30100.0, 31500.0),     # west waterfront walk, north of the old boardwalk's end
             (GRID_X0, WALK_X0, 32500.0, 38500.0),
             (GRID_X0, WALK_X0, 39500.0, 40000.0)]


# ------------------------------------------------------------------ crossings
def crossing_data():
    """Zebra bars, stop bars and kerb drops of every junction leg, 400 long bars repeating across the road
    (the city_grid.py convention: 50 wide, 100 pitch, a 400 band 100..500 off the carriageway edge)."""
    bars, stops, drops = [], [], []
    roads = road_rects()

    def on_road(r):
        return any(x0 <= r[0] and r[1] <= x1 and y0 <= r[2] and r[3] <= y1 for x0, x1, y0, y1 in roads)

    def stop(r):
        if on_road(r):               # at the pad's edge street there is no road left for a stop bar: leave it out
            stops.append(r)

    for jx0, jx1, jy0, jy1 in junction_rects():
        cx, cy = (jx0 + jx1) / 2.0, (jy0 + jy1) / 2.0
        half_w, half_h = (jx1 - jx0) / 2.0, (jy1 - jy0) / 2.0
        if jx0 - 500 >= GRID_X0:      # W leg: crossing the cross street, in line with the avenue's west sidewalk
            for k in range(-4, 5):
                bars.append((jx0 - 500, jx0 - 100, cy + 100 * k - 25, cy + 100 * k + 25))
            stop((jx0 - 640, jx0 - 600, cy - half_h + 30, cy - 30))
            drops += [("h", jy0, jx0 - 300, -1), ("h", jy1, jx0 - 300, 1)]
        if jx1 + 500 <= GRID_X1:      # E leg
            for k in range(-4, 5):
                bars.append((jx1 + 100, jx1 + 500, cy + 100 * k - 25, cy + 100 * k + 25))
            stop((jx1 + 600, jx1 + 640, cy + 30, cy + half_h - 30))
            drops += [("h", jy0, jx1 + 300, -1), ("h", jy1, jx1 + 300, 1)]
        if jy0 - 500 >= GRID_Y0:      # S leg
            for k in range(-4, 5):
                bars.append((cx + 100 * k - 25, cx + 100 * k + 25, jy0 - 500, jy0 - 100))
            stop((cx + 30, cx + half_w - 30, jy0 - 640, jy0 - 600))
            drops += [("v", jx0, jy0 - 300, -1), ("v", jx1, jy0 - 300, 1)]
        if jy1 + 500 <= GRID_Y1:      # N leg
            for k in range(-4, 5):
                bars.append((cx + 100 * k - 25, cx + 100 * k + 25, jy1 + 100, jy1 + 500))
            stop((cx - half_w + 30, cx - 30, jy1 + 600, jy1 + 640))
            drops += [("v", jx0, jy1 + 300, -1), ("v", jx1, jy1 + 300, 1)]
    return bars, stops, drops


# ------------------------------------------------------------------ asphalt
def build_asphalt(B, clear, mats, pad):
    z0, z1 = pad, pad + ASPH
    n = 0

    def lay(kind, x0, x1, y0, y1):
        nonlocal n
        # the old boardwalk crosses the pad's west side: cut around it before asking (it is never touched)
        for r in subtract((x0, x1, y0, y1), (BOARDWALK[0] - 60, BOARDWALK[1] + 60, BOARDWALK[2], BOARDWALK[3])):
            what = "asphalt %s %.0f..%.0f x %.0f..%.0f" % (kind, r[0], r[1], r[2], r[3])
            if clear.is_clear(r[0], r[1], r[2], r[3], z0, z1, what=what):
                B.box("asph", mats["asph"], r[0], r[1], r[2], r[3], z0, z1)
                n += 1

    for j in junction_rects():
        lay("junction", *j)
    for a0, a1 in AVE_X:
        rx0, rx1 = a0 + WALK, a1 - WALK
        cuts = sorted((c[0] + WALK, c[1] - WALK) for c in CRS_Y)
        ys = [GRID_Y0] + [v for c in cuts for v in c] + [GRID_Y1]
        for y0, y1 in zip(ys[0::2], ys[1::2]):
            lay("avenue", rx0, rx1, y0, y1)
    for c0, c1 in CRS_Y:
        ry0, ry1 = c0 + WALK, c1 - WALK
        cuts = sorted((a[0] + WALK, a[1] - WALK) for a in AVE_X)
        xs = [GRID_X0] + [v for c in cuts for v in c] + [GRID_X1]
        for x0, x1 in zip(xs[0::2], xs[1::2]):
            lay("cross", x0, x1, ry0, ry1)
    lay("waterfront", WEST_AVE[0], WEST_AVE[1], WEST_AVE[2], WEST_AVE[3])
    log("asphalt: %d pieces on the pad" % n)


# ------------------------------------------------------------------ paving, blocks and kerbs
def pave_rect(B, clear, mats, pad, x0, x1, y0, y1, key, what):
    """One paved rectangle: inset by the kerb width on every road-facing edge, then placed if the spot is clear."""
    e = edges_to_road(x0, x1, y0, y1)
    ix0 = x0 + (KERB_W if e["W"] else 0.0)
    ix1 = x1 - (KERB_W if e["E"] else 0.0)
    iy0 = y0 + (KERB_W if e["S"] else 0.0)
    iy1 = y1 - (KERB_W if e["N"] else 0.0)
    if ix1 - ix0 < 0.5 or iy1 - iy0 < 0.5:
        return False
    if not clear.is_clear(x0, x1, y0, y1, pad, pad + SW, what=what):
        return False
    B.box(key, mats[key], ix0, ix1, iy0, iy1, pad, pad + SW)
    return True


def build_paving(B, clear, mats, pad):
    cells = paving_cells()
    n = 0
    for x0, x1, y0, y1 in cells:
        key = "walk_x" if (x1 - x0) >= (y1 - y0) else "walk_y"
        n += pave_rect(B, clear, mats, pad, x0, x1, y0, y1, key, "sidewalk %.0f..%.0f x %.0f..%.0f" % (x0, x1, y0, y1))
    m = 0
    for x0, x1, y0, y1 in PROMENADE:
        m += pave_rect(B, clear, mats, pad, x0, x1, y0, y1, "walk_x" if (x1 - x0) >= (y1 - y0) else "walk_y",
                       "promenade %.0f..%.0f x %.0f..%.0f" % (x0, x1, y0, y1))
    log("paving: %d of %d sidewalk cells, %d of %d promenade pieces" % (n, len(cells), m, len(PROMENADE)))


def build_blocks(B, clear, mats, pad):
    n = 0
    for name, x0, x1, y0, y1 in BLOCKS:
        if clear.is_clear(x0, x1, y0, y1, pad, pad + LOT, what="block %s" % name):
            B.box("lot", mats["lot"], x0, x1, y0, y1, pad, pad + LOT)
            n += 1
    log("blocks: %d of %d pads laid" % (n, len(BLOCKS)))


def kerb_line(B, clear, mats, pad, orient, F, a0, a1, side, drops, stats):
    """One straight kerb run on the sidewalk side of a carriageway edge. orient 'h': along x at y=F;
    'v': along y at x=F. side +1/-1: the sidewalk is on the + / - side of F."""
    cuts = [(c - 200.0, c + 200.0) for (o, fd, c, sd) in drops if o == orient and sd == side and abs(fd - F) < 1.0]
    for s0, s1 in spans(a0, a1, cuts):
        if s1 - s0 < 1.0:
            continue
        if orient == "h":
            r = (s0, s1, min(F, F + side * KERB_W), max(F, F + side * KERB_W))
        else:
            r = (min(F, F + side * KERB_W), max(F, F + side * KERB_W), s0, s1)
        if clear.is_clear(r[0], r[1], r[2], r[3], pad, pad + SW, what="kerb %s %.0f..%.0f at %.0f" % (orient, s0, s1, F)):
            # 0.2 cm over the sidewalk top so no two tops are level
            B.box("kerb", mats["granite"], r[0], r[1], r[2], r[3], pad, pad + SW + 0.2)
            stats["kerb"] = stats.get("kerb", 0) + 1


def drop_rects(o, F, c, side):
    """(dropped kerb stone rect, tactile paving rect) of one crossing end."""
    if o == "h":
        stone = (c - 200.0, c + 200.0, min(F, F + side * KERB_W), max(F, F + side * KERB_W))
        tact = (c - 200.0, c + 200.0, min(F + side * KERB_W, F + side * 105.0), max(F + side * KERB_W, F + side * 105.0))
    else:
        stone = (min(F, F + side * KERB_W), max(F, F + side * KERB_W), c - 200.0, c + 200.0)
        tact = (min(F + side * KERB_W, F + side * 105.0), max(F + side * KERB_W, F + side * 105.0), c - 200.0, c + 200.0)
    return stone, tact


def build_kerbs(B, clear, mats, pad, drops):
    stats = {}
    # only the crossing ends whose dropped kerb is clear get a kerb cut: a cut without its stone would be a hole
    ok = []
    for o, F, c, side in drops:
        r = drop_rects(o, F, c, side)[0]
        if clear.is_clear(r[0], r[1], r[2], r[3], pad, pad + DROP_TOP, what="dropped kerb %s %.0f @ %.0f" % (o, F, c)):
            ok.append((o, F, c, side))
    rects = list(paving_cells()) + list(PROMENADE)
    for x0, x1, y0, y1 in rects:
        e = edges_to_road(x0, x1, y0, y1)
        # the runs along y go first and keep the corner; the runs along x stop a kerb short so the
        # 25 x 25 cm corner square is never laid twice (two tops at the same height would flicker)
        if e["W"]:
            kerb_line(B, clear, mats, pad, "v", x0, y0, y1, 1, ok, stats)
        if e["E"]:
            kerb_line(B, clear, mats, pad, "v", x1, y0, y1, -1, ok, stats)
        hx0 = x0 + (KERB_W if e["W"] else 0.0)
        hx1 = x1 - (KERB_W if e["E"] else 0.0)
        if e["S"]:
            kerb_line(B, clear, mats, pad, "h", y0, hx0, hx1, 1, ok, stats)
        if e["N"]:
            kerb_line(B, clear, mats, pad, "h", y1, hx0, hx1, -1, ok, stats)
    placed = []
    for o, F, c, side in ok:
        stone, tact = drop_rects(o, F, c, side)
        B.box("drop_kerb", mats["granite"], stone[0], stone[1], stone[2], stone[3], pad, pad + DROP_TOP)
        # the tactile strip lies inside the sidewalk cell checked above, at walk level: no separate clearance needed.
        # Two pads can meet at a corner, so cut each one against the ones already laid (same top, no overlap).
        pieces = [tact]
        for q in placed:
            pieces = [p for piece in pieces for p in subtract(piece, q)]
        for q in pieces:
            B.box("tactile", mats["paint_y"], q[0], q[1], q[2], q[3], pad + SW - 2.0, pad + SW + 0.2)
        placed.append(tact)
    log("kerbs: %d granite runs, %d dropped kerbs with tactile paving (of %d crossing ends)"
        % (stats.get("kerb", 0), len(ok), len(drops)))


# ------------------------------------------------------------------ markings and manholes
def marking_spans(start, end, cuts):
    """Street stretches between junctions, with a pad at junction ends and at pad ends."""
    ys = [start] + [v for c in cuts for v in c] + [end]
    out = []
    for i in range(0, len(ys), 2):
        s = ys[i] + (300.0 if i == 0 else 900.0)
        e = ys[i + 1] - (300.0 if i + 1 == len(ys) - 1 else 900.0)
        if e - s > 100.0:
            out.append((s, e))
    return out


def build_markings(B, clear, pad, mats, crossings):
    bars, stops, _ = crossings
    z0, z1 = pad + PAINT_BOT, pad + PAINT_TOP
    lw = 12.0
    np_ = 0

    def paint(key, mat, x0, x1, y0, y1):
        nonlocal np_
        if clear.is_clear(x0, x1, y0, y1, z0, z1, what="paint %.0f..%.0f x %.0f..%.0f" % (x0, x1, y0, y1)):
            B.box(key, mat, x0, x1, y0, y1, z0, z1, shadow=False)
            np_ += 1

    for a0, a1 in AVE_X:                      # centre double yellow and white edge lines
        cx = (a0 + a1) / 2.0
        for y0, y1 in marking_spans(GRID_Y0, GRID_Y1, sorted((c[0] + WALK, c[1] - WALK) for c in CRS_Y)):
            for dx in (-20.0, 20.0):
                paint("paint_y", mats["paint_y"], cx + dx - lw / 2, cx + dx + lw / 2, y0, y1)
            for dx in (-(ROAD_HALF - 30), ROAD_HALF - 30):
                paint("paint_w", mats["paint_w"], cx + dx - 7.5, cx + dx + 7.5, y0, y1)
    for c0, c1 in CRS_Y:
        cy = (c0 + c1) / 2.0
        for x0, x1 in marking_spans(GRID_X0, GRID_X1, sorted((a[0] + WALK, a[1] - WALK) for a in AVE_X)):
            for dy in (-20.0, 20.0):
                paint("paint_y", mats["paint_y"], x0, x1, cy + dy - lw / 2, cy + dy + lw / 2)
            for dy in (-(ROAD_HALF - 30), ROAD_HALF - 30):
                paint("paint_w", mats["paint_w"], x0, x1, cy + dy - 7.5, cy + dy + 7.5)
    wx = (WEST_AVE[0] + WEST_AVE[1]) / 2.0    # the waterfront avenue
    for dx in (-15.0, 15.0):
        paint("paint_y", mats["paint_y"], wx + dx - 6, wx + dx + 6, WEST_AVE[2] + 300, WEST_AVE[3] - 300)
    for x0, x1, y0, y1 in bars:
        paint("paint_w", mats["paint_w"], x0, x1, y0, y1)
    for x0, x1, y0, y1 in stops:
        paint("paint_w", mats["paint_w"], x0, x1, y0, y1)
    # manholes: one per junction and one per street stretch (inside the asphalt already checked above)
    nm = 0
    for x0, x1, y0, y1 in junction_rects():
        B.cyl("manhole", mats["manhole"], (x0 + x1) / 2.0 + 150, (y0 + y1) / 2.0 - 150, pad + ASPH,
              pad + ASPH + 0.35, 35.0)
        nm += 1
    for a0, a1 in AVE_X:
        cx = (a0 + a1) / 2.0
        for y0, y1 in marking_spans(GRID_Y0, GRID_Y1, sorted((c[0] + WALK, c[1] - WALK) for c in CRS_Y)):
            B.cyl("manhole", mats["manhole"], cx, (y0 + y1) / 2.0, pad + ASPH, pad + ASPH + 0.35, 35.0)
            nm += 1
    for c0, c1 in CRS_Y:
        cy = (c0 + c1) / 2.0
        for x0, x1 in marking_spans(GRID_X0, GRID_X1, sorted((a[0] + WALK, a[1] - WALK) for a in AVE_X)):
            B.cyl("manhole", mats["manhole"], (x0 + x1) / 2.0, cy, pad + ASPH, pad + ASPH + 0.35, 35.0)
            nm += 1
    B.cyl("manhole", mats["manhole"], wx, (WEST_AVE[2] + WEST_AVE[3]) / 2.0, pad + ASPH, pad + ASPH + 0.35, 35.0)
    nm += 1
    log("markings: %d paint pieces of %d zebra bars and %d stop bars, %d manholes"
        % (np_, len(bars), len(stops), nm))


# ------------------------------------------------------------------ lamps
def build_lamps(B, clear, mats, pad):
    """Street lamps every 25 m on both sidewalks (60 cm in from the kerb, arm over the road) and a row along the
    waterfront avenue. Junctions stay free."""
    base = pad + SW
    n = 0

    def lamp(x, y, yaw, bz):
        nonlocal n
        if not clear.is_clear(x - 30, x + 30, y - 30, y + 30, bz, bz + LAMP_H, what="lamp at %.0f,%.0f" % (x, y)):
            return
        B.cyl("lamp_plinth", mats["lamp_steel"], x, y, bz, bz + 45, 20)
        B.cyl("lamp_pole", mats["lamp_steel"], x, y, bz + 45, bz + 800, 7)
        ax, ay = local(x, y, yaw, 95, 0)
        B.add("lamp_arm", CUBE, mats["lamp_black"], xform(ax, ay, bz + 764, yaw, 1.9, 0.08, 0.08))
        hx, hy = local(x, y, yaw, 205, 0)
        B.add("lamp_head", CUBE, mats["lamp_black"], xform(hx, hy, bz + 764, yaw, 0.6, 0.24, 0.12))
        B.add("lamp_glow", CUBE, mats["lamp_glow"], xform(hx, hy, bz + 757, yaw, 0.5, 0.16, 0.015), shadow=False)
        n += 1

    def near_y(y):
        return any(c[0] + WALK - 900 < y < c[1] - WALK + 900 for c in CRS_Y)

    def near_x(x):
        return any(a[0] + WALK - 900 < x < a[1] - WALK + 900 for a in AVE_X)

    for a0, a1 in AVE_X:
        for x, yaw in ((a0 + WALK - 60, 0.0), (a1 - WALK + 60, 180.0)):
            y = GRID_Y0 + 1100.0
            while y < GRID_Y1 - 500.0:
                if not near_y(y):
                    lamp(x, y, yaw, base)
                y += 2500.0
    for c0, c1 in CRS_Y:
        for y, yaw in ((c0 + WALK - 60, 90.0), (c1 - WALK + 60, 270.0)):
            x = WALK_X0 + 1100.0
            while x < GRID_X1 - 500.0:
                if not near_x(x):
                    lamp(x, y, yaw, base)
                x += 2500.0
    y = WEST_AVE[2] + 500.0
    while y < WEST_AVE[3] - 500.0:
        lamp(WEST_AVE[0] + 100.0, y, 0.0, pad + ASPH)     # on the waterfront avenue's road edge
        y += 2500.0
    log("lamps: %d placed" % n)


# ------------------------------------------------------------------ the tie into the downtown ground
def build_tie(B, clear, mats, pad):
    """A sloped ramp from the ground west of the pad up to the waterfront avenue at the pad's west edge
    (x -4000), built only when the measured ground allows it."""
    x0, x1 = -5200.0, -4000.0
    y0, y1 = 25700.0, 26700.0
    ym = (y0 + y1) / 2.0
    gs = [g for g in (clear.ground(x, ym) for x in (x0 + 100.0, (x0 + x1) / 2.0, x1 - 100.0)) if g is not None]
    if not gs:
        log("tie: skipped, no ground west of the pad at y %.0f" % ym)
        return
    g = max(gs)
    top = pad + ASPH
    diff = top - g
    if diff < 20.0 or diff > 150.0:
        log("tie: skipped, ground at x %.0f is z %.1f (%.0f cm %s the pad): the ramp would be flat or too steep"
            % (x0, g, abs(diff), "above" if diff < 0 else "below"))
        return
    # margin 0: the ramp's top end deliberately butts the pad's own west edge, and the slab is no obstacle there
    if not clear.is_clear(x0, x1, y0, y1, g, top, margin=0.0, what="tie ramp %.0f..%.0f x %.0f..%.0f" % (x0, x1, y0, y1)):
        return
    B.wedge("tie_ramp", mats["asph"], x0, ym, g + 1.0, x1, ym, top, y1 - y0, 80.0)
    log("tie: ramp from the ground z %.1f at x %.0f up to the pad at x %.0f (%.1f%% grade)"
        % (g, x0, x1, 100.0 * diff / (x1 - x0)))


# ------------------------------------------------------------------ blocks json
def write_blocks_json(pad):
    data = {
        "job": "bayx_north_streets",
        "pad": {"x0": PAD[0], "x1": PAD[1], "y0": PAD[2], "y1": PAD[3], "top": round(pad, 2)},
        "levels": {"asphalt_top": round(pad + ASPH, 2), "sidewalk_top": round(pad + SW, 2),
                   "lot_top": round(pad + LOT, 2)},
        "streets": [{"kind": k, "x0": x0, "x1": x1, "y0": y0, "y1": y1} for k, x0, x1, y0, y1 in street_rects()],
        "blocks": [{"name": n, "x0": x0, "x1": x1, "y0": y0, "y1": y1, "z": round(pad + LOT, 2)}
                   for n, x0, x1, y0, y1 in BLOCKS],
    }
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    log("blocks json: %s (%d blocks, %d street rectangles)" % (JSON_PATH, len(BLOCKS), len(data["streets"])))


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    first_run = not any(a.get_actor_label().startswith(P) for a in EAS.get_all_level_actors())
    gone = [a for a in EAS.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        EAS.destroy_actor(a)
    log("first run: %s; destroyed %d old %s* actors (only my own)" % (first_run, len(gone), P))

    hide_old_towers(first_run)

    # the pad stands in the bay: the water guard is for open water, this is a dry seawall slab (see the docstring)
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    pad = measure_pad(clear)
    mats = load_materials()
    B = Batch()
    crossings = crossing_data()
    build_asphalt(B, clear, mats, pad)
    build_paving(B, clear, mats, pad)
    build_blocks(B, clear, mats, pad)
    build_kerbs(B, clear, mats, pad, crossings[2])
    build_markings(B, clear, pad, mats, crossings)
    build_lamps(B, clear, mats, pad)
    build_tie(B, clear, mats, pad)
    B.flush()
    write_blocks_json(pad)
    log("skipped %d spots that were not clear" % clear.skipped)


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
