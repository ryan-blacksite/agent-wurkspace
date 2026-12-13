"""Job 232, cl_rw_edge: Cleanup: River Walk: clean kerbed paving edge, no grass on the ring walk.

Ryan's cleanup walk (unreal/Jobs/CLEANUP_NOTES.md, "River Walk: Outer paving edge is jagged and grass
cuts across the ring"):
    Where: south and east edge of the paving, x 10000..20000, y -40000..-24000. Shots
    04_harbor_south_top.jpg, 23_riverwalk_east_edge.jpg.
    What's wrong: The paving ends in a sawtooth edge with no kerb. Grass covers part of the ring
    walkway on the south-east side.
    Done looks like: The paving has a clean edge with a kerb, and the whole ring walkway is clear
    of grass.

SWARM.md row 232: "River Walk: Outer paving edge is jagged and grass cuts across the ring",
prefix cl232x_, folder City/Cleanup/RiverWalk.

The ring walk this cleans is rw_streets.py's (job 59) street-level ring round the outer bank: the
promenade on the outer wall, the bank behind it, and the 6 m street out to RING["outer_bank"] + 6 m
(offset ST1 = 3700). Its paving is laid cell by cell and a cell is skipped whenever the ground under
it is not bare, near street level, even, or clear, so the outer edge comes out sawtoothed and the
grass (the bay_ground / landscape surface) shows through the holes.

What this script builds, all under cl232x_, inside the walk's area (x 10000..20000,
y -40000..-24000) and inside RW_SITE:
- A repair course under the whole ring walk band (offset PROM0 = 1574.5 out to the kerb's inner face,
  ST1 - 30), cell by cell (1 degree by 190 cm): a paving mesh whose top is 1.4 cm over the traced
  bare ground, 0.6 cm BELOW rw_streets' paving top (2 cm over the same ground), so where that paving
  exists this is hidden under it and where it is missing (the grass) this covers the grass. Every
  cell's top follows the ground vertex by vertex, so nothing pokes through the paving above and no
  two surfaces sit at the same height. Trees, lamps, benches, planters, stairs, bridges and
  buildings are skipped (the clearance check), so nothing stands on or in this. The mesh is split
  into short height bands, one actor each, so no actor's box is tall enough to read as an obstacle
  (city_clear's SURFACE_H is 40 cm): later jobs can build over it.
- A granite kerb along the outer edge (offset ST1 - 30 .. ST1), top 15 cm over the ground, bottom
  40 cm under it, in short ring segments (one mesh per 4 degrees, so its obstacle box stays a short
  arc): a clean continuous edge over the sawtooth, with the ring walk paving held behind it. Skipped
  where it would stand in a stair, bridge, tree or lamp (the clearance check), and clipped to the
  walk's area and RW_SITE (at theta 0 the ring is outside x 20000, so the kerb stops at the site
  line there and the log says so).

Additions only: at the start it destroys only its own cl232x_ actors. It hides, moves and deletes
nothing else and creates no new textures. Its two materials already exist on main:
/Game/Bay/PromenadeDetail/MI_Prom_PavingField (the bay promenade's pale stone paving, world-mapped,
so it lines up with the paving round the River Walk) and /Game/City/Grid/MI_Grid_Granite (the dark
granite the city's kerbs use). Like the River Walk's own scripts it builds generated static meshes
at run time (SM_CL232_* in /Game/City/Cleanup/RiverWalk, rebuilt in place on a re-run, never
deleted), because the repair top follows the ground vertex by vertex. Its actors have collision off
(the ground under them keeps its own), so later jobs' ground traces still see the real ground
instead of reading this repair layer as another job's surface.

Every spot is checked first with city_clear (own_prefix cl232x_, allow_water=True: city_clear
treats x > 6500 as bay water and the River Walk's east half is dry ground there, as rw_streets.py
does). The ground under a cell is traced the way rw_streets.py traces it (from just above street
level, G + 60, down to G - 120, ignoring the River Walk jobs' own pieces and HLOD stand-ins), so a
cell only goes where the bare ground or a low planting surface is at street level; anything else
(a carved bank, another job's surface, a roof) is skipped and logged.

Run in the live editor (PC session only):
    py "Scripts/cl_rw_edge.py"
Log: cl_rw_edge.txt next to this script.
"""
import math
import os
import sys
import traceback

import unreal

try:
    _HERE = os.path.abspath(__file__)
except NameError:      # editor console exec without __file__: Scripts/ sits in the project dir
    _HERE = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "cl_rw_edge.py")
HERE = os.path.dirname(_HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "cl232x_"
FOLDER = "City/Cleanup/RiverWalk"
ASSETS = "/Game/City/Cleanup/RiverWalk"
LOG_PATH = os.path.splitext(_HERE)[0] + ".txt"

# ------------------------------------------------------------------ the ring and the walk's area
G = DP.G                                    # street level, -3800
W_OFF = DP.RING["outer_walk"]                # 1500: the outer wall line
BANK = DP.RING["outer_bank"]                 # 3100: back of job 56's buildings
PROM0 = W_OFF + 74.5                         # promenade starts behind job 55's coping (rw_streets)
ST1 = BANK + 600.0                          # outer edge of the street round the outside (6 m)
AREA = (10000.0, 20000.0, -40000.0, -24000.0)    # the walk's heading: x, y where

# ------------------------------------------------------------------ sizes (cm)
TH_STEP = 1.0                               # degrees per cell column
O_STEP = 190.0                              # ring offset per cell row
FILL_UP = 1.4                               # repair course top over the bare ground (rw_streets: 2.0)
FILL_DOWN = 8.0                             # and its underside
KERB_W = 30.0                               # kerb band at the outer edge
KERB_UP = 15.0                              # kerb top over the ground (13 cm reveal over the paving)
KERB_DOWN = 40.0                            # kerb footing
Z_LO, Z_HI = G - 100.0, G + 80.0             # accepted bare-ground window round street level
MAX_SPREAD = 20.0                           # reject a cell bridging a step taller than this
STAIR_HALF = 800.0                           # the ring walk keeps clear of a stair head ...
STAIR_BACK = 560.0                          # ... this far out from the wall line (job 55's notch)
IGN_PREFIXES = ("rwb_", "rwl_", "rwi_", "rwx_", "rws_", "rwf_", P)   # ground traces look past these
FLIP = True                                 # triangle winding of generated meshes, as rw_streets.py

L = []
CNT = {}
MATS = {}
_world = [None]
_IGN = [None]
_GZ = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


# ------------------------------------------------------------------ ring maths (as rw_streets.py)
def rp(th, off):
    x, y, _ = DP.at(th, off)
    return x, y


def nrm(th, off=0.0):
    yaw = math.radians(DP.at(th, off)[2])
    return math.cos(yaw), math.sin(yaw)


def cm_per_deg(th, off):
    a, b = rp(th, off), rp(th + 0.01, off)
    return math.hypot(b[0] - a[0], b[1] - a[1]) / 0.01


def in_area(x, y):
    return AREA[0] <= x <= AREA[1] and AREA[2] <= y <= AREA[3]


def near_stair(tm, om):
    """The stair angle this cell sits in the head of, or None (job 55's notch: 4 m wide, BACK1 out)."""
    for th in DP.STAIRS_OUTER:
        d = abs(((tm - th + 180.0) % 360.0) - 180.0)
        if d * cm_per_deg(tm, om) < STAIR_HALF and om < W_OFF + STAIR_BACK:
            return th
    return None


# ------------------------------------------------------------------ ground traces
def world():
    if _world[0] is None:
        _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    return _world[0]


def ign_actors():
    """Actors a ground trace looks past: the River Walk jobs' own pieces and HLOD stand-ins (rw_streets.py)."""
    if _IGN[0] is None:
        _IGN[0] = [a for a in ea.get_all_level_actors()
                   if a.get_actor_label().startswith(IGN_PREFIXES) or "HLOD" in a.get_actor_label()]
    return _IGN[0]


def is_bare(a):
    """True when a trace hit is bare ground: the landscape, the ground planes (bay_ground, job 54's rwr_ re-lay),
    or any mesh 200 m+ across both ways (terrain to city_clear). Anything else is another job's surface."""
    if a is None:
        return True
    cls = a.get_class().get_name()
    label = a.get_actor_label()
    if cls.startswith(("Landscape", "WorldPartitionHLOD")) or label.startswith(("rwr_", "bay_ground")):
        return True
    try:
        e = a.get_actor_bounds(False)[1]
        return 2.0 * e.x > CC.TERRAIN_SPAN and 2.0 * e.y > CC.TERRAIN_SPAN
    except Exception:  # noqa: BLE001
        return False


def ground(x, y):
    """(z, actor) of what is under x, y near street level, traced from just above it (never the sky) down, past
    the River Walk's own pieces. Cached per point."""
    k = (round(x, 1), round(y, 1))
    if k in _GZ:
        return _GZ[k]
    ign = list(ign_actors())
    res = (None, None)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(
            world(), unreal.Vector(x, y, G + 60.0), unreal.Vector(x, y, G - 120.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ign, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            break
        t = h.to_tuple()
        if not t[0]:
            break
        a = t[9] if len(t) > 9 else None
        if a is not None and ("HLOD" in a.get_class().get_name() or "HLOD" in a.get_actor_label()):
            ign.append(a)
            continue
        res = (t[5].z, a)
        break
    _GZ[k] = res
    return res


def usable(z, a):
    """None when (z, actor) is ground this repair course may cover, else a short reason it may not."""
    if z is None:
        return "no ground"
    if not (Z_LO <= z <= Z_HI):
        lo = int(math.floor((z - G) / 100.0)) * 100
        return f"ground {lo:+d}..{lo + 100:+d} from street level"
    label = a.get_actor_label() if a is not None else ""
    if "water" in label.lower():
        return f"water surface ({label})"
    if is_bare(a):
        return None
    if a is not None and CC.is_vegetation(label):
        return None          # low planting at ground level: covered, not touched
    return f"another job's surface ({label})"


# ------------------------------------------------------------------ plan polygons
def area2(poly):
    return sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
               for i in range(len(poly))) / 2.0


def ccw(poly):
    return list(poly) if area2(poly) >= 0.0 else list(reversed(poly))


def bbox(pts):
    return (min(p[0] for p in pts), max(p[0] for p in pts),
            min(p[1] for p in pts), max(p[1] for p in pts))


def key2(p):
    return round(p[0], 1), round(p[1], 1)


# ------------------------------------------------------------------ generated mesh
def _sub(a, b):
    return a[0] - b[0], a[1] - b[1], a[2] - b[2]


def _cross(a, b):
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


class MeshB:
    """Triangle soup by material section; every face gets its own vertices with the normals given."""

    def __init__(self):
        self.secs = {}
        self.order = []

    def _sec(self, sec):
        if sec not in self.secs:
            self.secs[sec] = ([], [], [], [])
            self.order.append(sec)
        return self.secs[sec]

    def poly(self, sec, pts, want):
        """A convex polygon (3D points in order), fanned from its first point, wound to face `want`."""
        if len(pts) < 3:
            return
        cr = (0.0, 0.0, 0.0)
        for i in range(1, len(pts) - 1):
            c = _cross(_sub(pts[i], pts[0]), _sub(pts[i + 1], pts[0]))
            cr = (cr[0] + c[0], cr[1] + c[1], cr[2] + c[2])
        ln = math.sqrt(_dot(cr, cr))
        if ln < 1e-4:
            return
        f = 1.0 if _dot(cr, want) >= 0.0 else -1.0
        n = (f * cr[0] / ln, f * cr[1] / ln, f * cr[2] / ln)
        V, Nn, U, T = self._sec(sec)
        b = len(V)
        for p in pts:
            V.append(p)
            Nn.append(n)
            U.append(((p[0] + p[1]) / 100.0, p[2] / 100.0) if abs(n[2]) < 0.7 else (p[0] / 100.0, p[1] / 100.0))
        for i in range(1, len(pts) - 1):
            T.append((b, b + i, b + i + 1) if f > 0 else (b, b + i + 1, b + i))

    def empty(self):
        return not self.order


class EdgeMesh:
    """The repair course: top quads with a z per corner, and side faces only on edges no other cell shares.
    bands() splits it into short height bands, so no actor's bounding box is tall enough for city_clear to read
    as an obstacle (its SURFACE_H is 40 cm): each band is a surface later jobs can build over."""

    BAND_H = 8.0

    def __init__(self):
        self.polys = []          # (section, [(x, y, z), ...])

    def add(self, sec, pts):
        self.polys.append((sec, ccw(pts)))

    def bands(self):
        edges = {}
        for _, pc in self.polys:
            for i in range(len(pc)):
                k = (key2(pc[i]), key2(pc[(i + 1) % len(pc)]))
                edges[k] = edges.get(k, 0) + 1
        up = (0.0, 0.0, 1.0)
        out = {}
        for sec, pc in self.polys:
            mb = out.setdefault(int(math.floor((min(p[2] for p in pc) - G) / self.BAND_H)), MeshB())
            mb.poly(sec, pc, up)
            n = len(pc)
            for i in range(n):
                j = (i + 1) % n
                if (key2(pc[j]), key2(pc[i])) in edges:
                    continue          # an inside edge: the next cell carries on
                a, b = pc[i], pc[j]
                out_ = (b[1] - a[1], -(b[0] - a[0]), 0.0)
                mb.poly(sec, [(a[0], a[1], a[2] - FILL_DOWN), (b[0], b[1], b[2] - FILL_DOWN),
                              (b[0], b[1], b[2]), (a[0], a[1], a[2])], out_)
        return out


def build_mesh(name, mb):
    """A static mesh asset in ASSETS from a MeshB (world-space vertices; the actor stands at the origin)."""
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError(f"could not create {path}")
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    nv = sum(len(mb.secs[s][0]) for s in mb.order)
    d.reserve_new_vertices(nv)
    d.reserve_new_vertex_instances(nv)
    d.reserve_new_triangles(sum(len(mb.secs[s][3]) for s in mb.order))
    for sec in mb.order:
        V, Nn, U, T = mb.secs[sec]
        vi = []
        for p, n, uv in zip(V, Nn, U):
            vid = d.create_vertex()
            d.set_vertex_position(vid, unreal.Vector(p[0], p[1], p[2]))
            ins = d.create_vertex_instance(vid)
            d.set_vertex_instance_uv(ins, unreal.Vector2D(uv[0], uv[1]), 0)
            try:
                d.set_vertex_instance_normal(ins, unreal.Vector(n[0], n[1], n[2]))
            except Exception:  # noqa: BLE001
                pass
            vi.append(ins)
        pg = d.create_polygon_group()
        d.set_polygon_group_material_slot_name(pg, sec)
        for a, b, c in T:
            d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    want = [MATS[s] for s in mb.order]
    for i in range(len(sm.static_materials), len(want)):
        sm.add_material(want[i])
    return sm


def mesh_actor(label, mb):
    """Build the mesh asset and one static actor for it."""
    sm = build_mesh("SM_CL232_" + label, mb)
    a = ea.spawn_actor_from_object(sm, unreal.Vector(0.0, 0.0, 0.0),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.STATIC)
    # No collision: the ground under it keeps its own, and later jobs' ground traces (rw_streets' gz,
    # city_clear.ground) must pass through this repair layer and still see the real ground, not read it as
    # another job's surface. city_clear's box scan still sees the kerb (bounds, not collision).
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    for i, sec in enumerate(mb.order):
        c.set_material(i, MATS[sec])
    return a


# ------------------------------------------------------------------ materials (all on main already)
def load_materials():
    paths = (
        ("paving", "/Game/Bay/PromenadeDetail/MI_Prom_PavingField"),
        ("granite", "/Game/City/Grid/MI_Grid_Granite"),
    )
    out, missing = {}, []
    for k, p in paths:
        a = unreal.load_asset(p)
        if a is None:
            missing.append(p)
        out[k] = a
    if missing:
        raise RuntimeError("missing materials on main: " + ", ".join(missing))
    log("materials: " + ", ".join(f"{k} {p}" for k, p in paths))
    return out


# ------------------------------------------------------------------ run
KERB_CHUNK = 4          # degrees of kerb per actor: its bounding box stays a short arc, an honest local obstacle


def plan_cells(clear, em, kerb):
    """Every ring-walk cell and kerb segment that is clear: fill cells into `em`, kerb faces into `kerb`
    (chunk index -> MeshB)."""
    band = []
    o = PROM0
    while o < ST1 - KERB_W - 0.01:
        o1 = min(o + O_STEP, ST1 - KERB_W)
        band.append((o, o1))
        o = o1
    n_th = int(round(360.0 / TH_STEP))

    # ---- the repair course under the whole ring walk band
    for i in range(n_th):
        t0, t1 = i * TH_STEP, (i + 1) * TH_STEP
        for o0, o1 in band:
            corners = [rp(t0, o0), rp(t1, o0), rp(t1, o1), rp(t0, o1)]
            if not all(in_area(x, y) for x, y in corners):
                bump("fill: outside the walk's area")
                continue
            tm, om = (t0 + t1) / 2.0, (o0 + o1) / 2.0
            st = near_stair(tm, om)
            if st is not None:
                bump(f"fill: stair head at {st:.0f} deg")
                continue
            cx = sum(p[0] for p in corners) / 4.0
            cy = sum(p[1] for p in corners) / 4.0
            pts = corners + [(cx, cy)]
            zs, why = [], None
            for x, y in pts:
                z, a = ground(x, y)
                w = usable(z, a)
                if w:
                    why = w
                    break
                zs.append(z)
            if why:
                bump("fill: " + why)
                continue
            if max(zs) - min(zs) > MAX_SPREAD:
                bump("fill: ground too uneven")
                continue
            bb = bbox(corners)
            z0, z1 = min(zs) - FILL_DOWN, max(zs) + 2.0
            why = clear.blocked_by(bb[0], bb[1], bb[2], bb[3], z0, z1, margin=0.0)
            if why is not None or not clear.is_clear(bb[0], bb[1], bb[2], bb[3], z0, z1, margin=0.0, what=""):
                bump("fill: blocked by " + (why or "clearance"))
                continue
            em.add("paving", [(corners[k][0], corners[k][1], zs[k] + FILL_UP) for k in range(4)])
            bump("fill cells")

    # ---- the kerb along the outer edge
    segs = {}
    for i in range(n_th):
        t0, t1 = i * TH_STEP, (i + 1) * TH_STEP
        corners = [rp(t0, ST1 - KERB_W), rp(t0, ST1), rp(t1, ST1), rp(t1, ST1 - KERB_W)]
        if not all(in_area(x, y) for x, y in corners):
            bump("kerb: outside the walk's area")
            continue
        zs, why = [], None
        for x, y in corners:
            z, a = ground(x, y)
            w = usable(z, a)
            if w:
                why = w
                break
            zs.append(z)
        if why:
            bump("kerb: " + why)
            continue
        if max(zs) - min(zs) > MAX_SPREAD:
            bump("kerb: ground too uneven")
            continue
        bb = bbox(corners)
        z0, z1 = min(zs) - KERB_DOWN, max(zs) + KERB_UP
        why = clear.blocked_by(bb[0], bb[1], bb[2], bb[3], z0, z1, margin=0.0)
        if why is not None or not clear.is_clear(bb[0], bb[1], bb[2], bb[3], z0, z1, margin=0.0, what=""):
            bump("kerb: blocked by " + (why or "clearance"))
            continue
        segs[i] = (corners, zs)
        bump("kerb segments")

    # ---- kerb faces: top, both sides, and an end cap only where the run ends; one short mesh per chunk
    if segs:
        for i, (corners, zs) in segs.items():
            (x0, y0), (x1, y1), (x2, y2), (x3, y3) = corners
            t0, t1, t2, t3 = (z + KERB_UP for z in zs)          # tops
            b0, b1, b2, b3 = (z - KERB_DOWN for z in zs)          # feet
            tm = (i + 0.5) * TH_STEP
            mb = kerb.setdefault(i // int(KERB_CHUNK / TH_STEP), MeshB())
            mb.poly("granite", [(x0, y0, t0), (x1, y1, t1), (x2, y2, t2), (x3, y3, t3)], (0.0, 0.0, 1.0))
            nx, ny = nrm(tm, ST1)
            mb.poly("granite", [(x1, y1, b1), (x2, y2, b2), (x2, y2, t2), (x1, y1, t1)], (nx, ny, 0.0))
            nx, ny = nrm(tm, ST1 - KERB_W)
            mb.poly("granite", [(x3, y3, b3), (x0, y0, b0), (x0, y0, t0), (x3, y3, t3)], (-nx, -ny, 0.0))
            tx, ty = -ny, nx
            if (i - 1) % n_th not in segs:
                mb.poly("granite", [(x0, y0, b0), (x1, y1, b1), (x1, y1, t1), (x0, y0, t0)], (-tx, -ty, 0.0))
            if (i + 1) % n_th not in segs:
                mb.poly("granite", [(x3, y3, b3), (x2, y2, b2), (x2, y2, t2), (x3, y3, t3)], (tx, ty, 0.0))
    else:
        log("kerb: no segment was clear, nothing built")


def run():
    global MATS
    MATS = load_materials()

    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (only my own)")

    rws = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith("rws_")]
    if rws:
        log(f"rw_streets (job 59) is in the level: {len(rws)} rws_ actors; the repair course lies 0.6 cm under its paving")
    else:
        log("WARNING: no rws_ actors: rw_streets (job 59) has not run; the repair course is the only street-level paving")

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    em, kerb = EdgeMesh(), {}
    plan_cells(clear, em, kerb)
    n_actors = 0
    for k, mb in sorted(em.bands().items()):
        if mb.empty():
            continue
        a = mesh_actor(f"fill_{n_actors:02d}", mb)
        log(f"built {a.get_actor_label()}: section(s) {mb.order}, band z {G + k * EdgeMesh.BAND_H:.0f}")
        n_actors += 1
    for k, mb in sorted(kerb.items()):
        a = mesh_actor(f"kerb_{k:03d}", mb)
        log(f"built {a.get_actor_label()}: section(s) {mb.order}")
        n_actors += 1
    if n_actors == 0:
        log("nothing built (every cell was skipped; see the counts above)")

    ranked = sorted(CNT.items(), key=lambda kv: -kv[1])
    for k, v in ranked[:20]:
        log(f"  {k}: {v}")
    if len(ranked) > 20:
        log(f"  ({len(ranked) - 20} more skip reasons, {sum(v for _, v in ranked[20:])} skips; the first are above)")
    log(f"area x {AREA[0]:.0f}..{AREA[1]:.0f}, y {AREA[2]:.0f}..{AREA[3]:.0f}; ring offsets {PROM0:.1f}..{ST1:.1f}, "
        f"kerb {ST1 - KERB_W:.1f}..{ST1:.1f}")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
