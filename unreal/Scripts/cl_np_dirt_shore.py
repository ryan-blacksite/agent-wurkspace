"""cl_np_dirt_shore: job 226 of the office swarm. A finished rock shore and pebble beach where the bare dirt round the
north pad meets the bay water.

SWARM.md job 226, word for word:
    "Cleanup: North pad: seawall, rocks or beach where bare dirt meets the water"
CLEANUP_NOTES.md, heading "North pad: Raw dirt shore next to the pad":
    Where: north and west of the north pad, y above 40000, x -6500..10000.
    What's wrong: A bare dirt slope drops straight into the water beside the pad. There is no seawall, beach or rocks.
    Done looks like: The shore has a seawall, rocks or a beach, and no bare dirt touches the water.

Where: x -6500..10000, y 40000..56000, the shore strip north and west of the north pad (bay_slab_n: x -4000..9000,
y 24000..40000, slab top z -3740). Water surface z -3750. The pad's own water edges already have out_seawall's coping,
black railing and riprap; this job keeps 3 m clear of the pad and dresses the natural shore beyond it.

What it builds (label prefix cl226x_, folder City/Cleanup/NorthPad):
1. Finds the real waterline at run time: a 2.5 m grid of ground traces over the area. A cell is water when it is
   inside the bay's water rectangles (city_clear.WATER) and its ground is at or below the water surface; a hill
   poking through the water plane is land. Every cell next to a cell of the other kind is a shore point, with its
   outward (toward the water) normal and the inland slope read from the grid.
2. At each shore point, after one clearance check for the whole group: a band of riprap stones 0.55-1.7 m across,
   from about 3 m up the bank to 2 m into the water. Stones on land are sat on the traced ground (never floating:
   the centre is a third of the half height over it, so the lower part is buried); stones standing in the water are
   set with their centre just under the surface, so they emerge from it, and are skipped when nothing would show
   above it. Pale limestone boulders every so often, and a gravel pebble beach 3-5 m up the bank where the slope is
   gentle. Wet stones at the waterline use a darker, glossier material.
3. Nothing is hidden, moved or destroyed except this job's own cl226x_ actors at the start, so a re-run gives the
   same shore.

Materials, all on main: /Game/Bay/MI_Bay_Rock (riprap), /Game/Bay/TerrainDetail/M_Terrx_Limestone (boulders),
/Game/Bay/MI_Bay_Gravel (beach), /Game/City/Plazas/M_PLZ_StoneDark (the wet band at the waterline). Meshes: six chunky
quarry stones generated at run time by out_seawall's stone builder into /Game/City/Cleanup/NorthPad (SM_Cl226_Stone0-5;
no new material, and nothing else is written there).

Clearance: one city_clear.Clearance(own_prefix="cl226x_", allow_water=True), as out_seawall and the Marina street jobs
use (the shore is the water's edge). Each shore group is checked before it is placed; blocked groups are skipped and
logged. Nothing is claimed: every check is against the level as it was before this run, so neighbouring groups never
block each other.

No save step: whoever reviews the result saves it.
Run in the live editor:
    py "Scripts/cl_np_dirt_shore.py"
Log: cl_np_dirt_shore.txt next to this script.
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "cl226x_"
FOLDER = "City/Cleanup/NorthPad"
LOG = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

WZ = -3750.0                     # bay water surface
AREA = (-6500.0, 10000.0, 40000.0, 56000.0)   # x0, x1, y0, y1: this job's place (SWARM.md: y above 40000, x -6500..10000)
PAD = (-4000.0, 9000.0, 24000.0, 40000.0)      # bay_slab_n: its own edges are out_seawall's
PAD_KEEP = 300.0                 # stay this far off the pad (its coping, railing and riprap)
STEP = 250.0                     # shore scan grid
WATER_TOP = WZ + 5.0             # a cell this low (or lower), inside the bay water, is water
DEEP = 1200.0                    # no stones where the bed is more than this below the water (they would never show)

MAT_PATHS = {
    "rock": "/Game/Bay/MI_Bay_Rock",
    "lime": "/Game/Bay/TerrainDetail/M_Terrx_Limestone",
    "gravel": "/Game/Bay/MI_Bay_Gravel",
    "wet": "/Game/City/Plazas/M_PLZ_StoneDark",
}
GAME = "/Game/City/Cleanup/NorthPad"     # this job's generated stone meshes (no new material)
STONE_VARIANTS = 6
MATERIALS = {}                  # loaded: key -> MaterialInterface
STONE_MESHES = []               # the generated riprap stones, filled in run()

L = []
counts = {}
clear = None
rng = random.Random(226)


def log(msg):
    L.append(str(msg))
    print("CL226", msg)


def bump(key, n=1):
    counts[key] = counts.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if isinstance(mat, str):
        mat = unreal.load_asset(mat)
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for m_ in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if m_ is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(m_.get_base_material(),
                                                                  unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by key and turns each queue into one ISM actor."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        self.q.setdefault(key, (mesh, mat, [], shadow))[2].append(t)

    def flush(self):
        n = 0
        for key, (mesh, mat, ts, shadow) in self.q.items():
            ism_actor(P + key, mesh, mat, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n


# ------------------------------------------------------------------ cleanup
def clear_previous():
    """Destroy only this job's own actors, so a re-run rebuilds the same shore."""
    n = 0
    for a in ea.get_all_level_actors():
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
                n += 1
        except Exception as e:  # noqa: BLE001
            log("could not destroy an actor: %s" % e)
    return n


# ------------------------------------------------------------------ ground
def in_water(x, y):
    return any(r[0] <= x <= r[1] and r[2] <= y <= r[3] for r in CC.WATER)


_ign = [None]


def _ignore():
    if _ign[0] is None:
        _ign[0] = [a for a in ea.get_all_level_actors()
                   if a.get_actor_label().startswith((P, "bay_water")) or "HLOD" in a.get_class().get_name()]
    return _ign[0]


def ground(x, y):
    """Top of what you would stand on at x, y. Over the bay the first hit is the water plane, so
    there it traces again under the surface for the bed."""
    z = clear.ground(x, y)
    if z is None:
        return None
    if in_water(x, y) and z <= WATER_TOP:
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, WZ - 5.0),
                                                  unreal.Vector(x, y, -20000.0),
                                                  unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, _ignore(),
                                                  unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return z                        # no bed under the surface: keep the hit
        t = h.to_tuple()
        return t[5].z if t[0] else z
    return z


def inside(x, y, margin=0.0):
    return AREA[0] - margin <= x <= AREA[1] + margin and AREA[2] - margin <= y <= AREA[3] + margin


# ------------------------------------------------------------------ the waterline
def scan():
    """Ground height on a grid over the job's area: {(i, j): z or None}."""
    x0, _, y0, _ = AREA
    nx = int((AREA[1] - x0) / STEP) + 1
    ny = int((AREA[3] - y0) / STEP) + 1
    z = {}
    for i in range(nx):
        for j in range(ny):
            z[(i, j)] = ground(x0 + i * STEP, y0 + j * STEP)
    log("shore scan: %d x %d = %d ground traces over x %.0f..%.0f, y %.0f..%.0f"
        % (nx, ny, nx * ny, AREA[0], AREA[1], AREA[2], AREA[3]))
    return z, nx, ny


def cell_is_water(x, y, z):
    return in_water(x, y) and (z is None or z <= WATER_TOP)


def shore_points(z, nx, ny):
    """Every grid edge between a land cell and a water cell, as (px, py, nx, ny, slope): the point, the outward
    (toward the water) normal, and how steeply the land rises inland (for the beach)."""
    x0, y0 = AREA[0], AREA[2]
    pts = []
    for i in range(nx):
        for j in range(ny):
            for di, dj in ((1, 0), (0, 1)):
                ii, jj = i + di, j + dj
                if ii >= nx or jj >= ny:
                    continue
                ax, ay = x0 + i * STEP, y0 + j * STEP
                bx, by = x0 + ii * STEP, y0 + jj * STEP
                aw = cell_is_water(ax, ay, z[(i, j)])
                bw = cell_is_water(bx, by, z[(ii, jj)])
                if aw == bw:
                    continue
                if aw:
                    li, lj, wi, wj = ii, jj, i, j
                else:
                    li, lj, wi, wj = i, j, ii, jj
                lx, ly = x0 + li * STEP, y0 + lj * STEP
                # the pad's own edges are out_seawall's: no second riprap on them
                if PAD[0] - PAD_KEEP <= lx <= PAD[1] + PAD_KEEP and PAD[2] - PAD_KEEP <= ly <= PAD[3] + PAD_KEEP:
                    continue
                wx, wy = x0 + wi * STEP, y0 + wj * STEP
                nx_, ny_ = wx - lx, wy - ly
                ln = math.hypot(nx_, ny_) or 1.0
                zi = z.get((li - 2 * int(round(nx_ / STEP)), lj - 2 * int(round(ny_ / STEP))))
                zl = z[(li, lj)]
                slope = 1.0 if zi is None or zl is None else abs(zi - zl) / (2.0 * STEP)
                pts.append(((lx + wx) / 2.0, (ly + wy) / 2.0, nx_ / ln, ny_ / ln, slope))
    log("shore points: %d waterline edges (%d with a gentle bank)" % (len(pts), sum(1 for p in pts if p[4] < 0.12)))
    return pts


# ------------------------------------------------------------------ stone meshes
# The quarry-stone builder from out_seawall.py, reused under this job's own prefix and asset folder: a chunky stone is
# the convex hull of six tilted box faces with its corners knocked off, so it has real flat facets and hard edges.
FLIP = True


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _norm(a):
    n = math.sqrt(_dot(a, a)) or 1.0
    return (a[0] / n, a[1] / n, a[2] / n)


def hull(planes, scale=(1.0, 1.0, 1.0)):
    """Convex solid bounded by planes [(unit normal, d)] (n . p <= d), then scaled per axis. Every face gets its own
    vertices, so the edges shade hard. Returns (verts, tris, normals of the scaled faces)."""
    pts = []                         # (point, set of plane indices)
    m = len(planes)
    for i in range(m):
        for j in range(i + 1, m):
            for k in range(j + 1, m):
                n1, d1 = planes[i]
                n2, d2 = planes[j]
                n3, d3 = planes[k]
                c23 = _cross(n2, n3)
                det = _dot(n1, c23)
                if abs(det) < 1e-6:
                    continue
                c31, c12 = _cross(n3, n1), _cross(n1, n2)
                p = tuple((d1 * c23[q] + d2 * c31[q] + d3 * c12[q]) / det for q in range(3))
                if all(_dot(planes[t][0], p) <= planes[t][1] + 1e-5 for t in range(m)):
                    pts.append(p)
    sx, sy, sz = scale
    verts, tris, normals = [], [], []
    for n, d in planes:
        face = []
        for p in pts:
            if abs(_dot(n, p) - d) < 1e-4 and not any(math.dist(p, q) < 1e-4 for q in face):
                face.append(p)
        if len(face) < 3:
            continue
        c = tuple(sum(f[q] for f in face) / len(face) for q in range(3))
        ref = _norm(_sub(face[0], c))
        side = _cross(n, ref)
        face.sort(key=lambda f: math.atan2(_dot(_sub(f, c), side), _dot(_sub(f, c), ref)))
        sc = [(f[0] * sx, f[1] * sy, f[2] * sz) for f in face]
        nn = _cross(_sub(sc[1], sc[0]), _sub(sc[2], sc[0]))
        cc = tuple(sum(f[q] for f in sc) / len(sc) for q in range(3))
        if _dot(nn, _sub(cc, (0.0, 0.0, 0.0))) < 0:    # wind outward (the solid holds the origin)
            sc.reverse()
            nn = (-nn[0], -nn[1], -nn[2])
        base = len(verts)
        verts.extend(sc)
        normals.append(_norm(nn))
        for j in range(1, len(sc) - 1):
            tris.append((base, base + j, base + j + 1))
    return verts, tris, normals


def _fib_dirs(k=160):
    out = []
    ga = math.pi * (3.0 - math.sqrt(5.0))
    for i in range(k):
        z = 1.0 - (i + 0.5) / k                          # a hemisphere is enough for widths
        r = math.sqrt(max(0.0, 1.0 - z * z))
        out.append((r * math.cos(ga * i), r * math.sin(ga * i), z))
    return out


_DIRS = _fib_dirs()


def aspect(verts, normals):
    """Longest extent over thinnest width of a convex solid (diameter / minimum width). A cube is 1.73."""
    uniq = []
    for v in verts:
        if not any(math.dist(v, u) < 1e-3 for u in uniq):
            uniq.append(v)
    diam = max(math.dist(a, b) for a in uniq for b in uniq)
    wmin = min(max(_dot(v, n) for v in uniq) - min(_dot(v, n) for v in uniq) for n in list(normals) + _DIRS)
    return diam / max(wmin, 1e-6)


STONE_ASPECT = 2.05     # per mesh; instances add at most x1.2 more (scale 0.92..1.1 per axis), so <= 2.46 in the level


def stone_geometry(rng_, slab=False):
    """A chunky, blocky quarry stone: a squashed box with tilted faces and its corners knocked off (the hull of 6 tilted
    faces and 4-7 corner cuts). Rejects any shape longer than STONE_ASPECT times its thinnest width, so no slivers.
    Returns (verts, tris, aspect), about 100 cm long."""
    best = None
    for attempt in range(120):
        relax = attempt / 120.0                        # later tries squash less, so the loop always ends chunky
        planes = []
        for ax in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            n = _norm((ax[0] + rng_.uniform(-0.28, 0.28), ax[1] + rng_.uniform(-0.28, 0.28), ax[2] + rng_.uniform(-0.28, 0.28)))
            planes.append((n, rng_.uniform(0.74, 0.95)))
        for _ in range(rng_.randint(4, 7)):             # knock the corners off: blunt, not pointed
            corner = (rng_.choice((-1, 1)), rng_.choice((-1, 1)), rng_.choice((-1, 1)))
            n = _norm((corner[0] + rng_.gauss(0, 0.3), corner[1] + rng_.gauss(0, 0.3), corner[2] + rng_.gauss(0, 0.3)))
            planes.append((n, rng_.uniform(0.98, 1.22)))
        if slab:
            sq = (rng_.uniform(1.3, 1.45), rng_.uniform(0.95, 1.1), rng_.uniform(0.62, 0.72))
        else:
            sq = (rng_.uniform(1.0, 1.18), rng_.uniform(0.86, 1.0), rng_.uniform(0.7, 0.86))
        sq = tuple(s + (1.0 - s) * relax for s in sq)
        S = 52.0
        verts, tris, normals = hull(planes, (sq[0] * S, sq[1] * S, sq[2] * S))
        if len(tris) < 8:
            continue
        a = aspect(verts, normals)
        if best is None or a < best[2]:
            best = (verts, tris, a)
        if a <= STONE_ASPECT:
            return verts, tris, a
    return best


def build_mesh(name, verts, tris):
    """A static mesh asset in GAME from raw triangles (out_seawall's builder): faces wound outward, one material slot."""
    tools_ = unreal.AssetToolsHelpers.get_asset_tools()
    sm = unreal.load_asset("%s/%s" % (GAME, name)) or tools_.create_asset(name, GAME, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError("could not create mesh %s/%s" % (GAME, name))
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(verts))
    d.reserve_new_vertex_instances(len(verts))
    d.reserve_new_triangles(len(tris))
    vi = []
    for (x, y, z) in verts:
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(0.0, 0.0), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "stone")
    for a, b, c in tris:
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    for _ in range(max(sm.get_num_sections(0), 1) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def build_stones():
    """STONE_VARIANTS chunky riprap stones (the last two slabby, like beach shingle)."""
    out = []
    for i in range(STONE_VARIANTS):
        v, t, asp = stone_geometry(random.Random(226 + i), slab=i >= STONE_VARIANTS - 2)
        out.append(build_mesh("SM_Cl226_Stone%d" % i, v, t))
        log("stone %d: %d verts, %d tris, aspect %.2f" % (i, len(v), len(t), asp))
    return out


# ------------------------------------------------------------------ the shore
ROWS = ((-270.0, 55.0, 95.0), (-180.0, 65.0, 110.0), (-90.0, 75.0, 125.0),
        (0.0, 85.0, 140.0), (90.0, 95.0, 155.0), (180.0, 105.0, 170.0))   # (offset from the waterline, size lo, hi)
PEBBLES = ((-500.0, 30.0, 52.0), (-440.0, 34.0, 58.0), (-380.0, 38.0, 64.0), (-320.0, 42.0, 68.0))


def put_stone(B, x, y, size, pebble=False, boulder=False):
    """One stone on the ground at x, y. Returns 1 when it was placed, else 0."""
    if not inside(x, y):
        return 0
    g = ground(x, y)
    if g is None or g < WZ - DEEP:
        return 0
    wet_foot = in_water(x, y) and g < WZ - 2.0    # the ground here is under the water surface
    if wet_foot:
        if pebble:
            return 0
        size = max(size, 110.0)              # big enough to show above the water
    sx = size / 100.0 * rng.uniform(0.85, 1.15)
    sy = size / 100.0 * rng.uniform(0.85, 1.15)
    sz = size / 100.0 * (0.6 if pebble else 0.68) * rng.uniform(0.85, 1.15)
    if wet_foot:
        # the base is hidden by the opaque water anyway: set the centre just under the surface (a little jitter so the
        # tops are not one level), so the top shows above it and the lowest point is always under it (no stone floats)
        zc = WZ - 15.0 + rng.uniform(-12.0, 12.0)
        if zc + 55.0 * sz <= WZ + 8.0:
            return 0                        # fully under the opaque water: nothing would show
    else:
        if g > WZ + 350.0:
            return 0                        # up a steep bank, not part of the shore
        zc = g + 22.5 * sz                   # a third of the half height over the ground: the rest is buried
    top = zc + 55.0 * sz
    if pebble:
        mi = rng.randrange(len(STONE_MESHES) - 2, len(STONE_MESHES))     # the slabby stones
    else:
        mi = rng.randrange(len(STONE_MESHES))
    mesh = STONE_MESHES[mi]
    if pebble:
        mat = "gravel"
    elif boulder:
        mat = "lime"
    elif top <= WZ + 35.0:
        mat = "wet"
    else:
        mat = "rock"
    kind = "pebbles" if pebble else ("boulders" if boulder else "riprap")
    B.add("%s_%d_%s" % (kind, mi, mat), mesh, MATERIALS[mat],
          xform(x, y, zc, rng.uniform(0.0, 360.0), sx, sy, sz,
                pitch=rng.uniform(-12.0, 12.0), roll=rng.uniform(-12.0, 12.0)), shadow=not pebble)
    bump(kind)
    return 1


def dress_point(B, px, py, nx, ny, slope):
    """Rocks and beach at one shore point. Returns (stones placed, 1 if the group was skipped)."""
    tx, ty = -ny, nx
    dn, dmid = 480.0, -110.0                 # the group: 5.9 m up the bank to 3.7 m into the water, +-3 m along
    cx, cy = px + nx * dmid, py + ny * dmid
    hx = abs(nx) * dn + abs(tx) * 300.0
    hy = abs(ny) * dn + abs(ty) * 300.0
    if not clear.is_clear(cx - hx, cx + hx, cy - hy, cy + hy, WZ - 700.0, WZ + 500.0, margin=0.0,
                          what="shore at %.0f, %.0f" % (px, py)):
        return 0, 1
    n = 0
    for d, lo, hi in ROWS:
        for off in (-110.0, 110.0):
            n += put_stone(B, px + nx * (d + rng.uniform(-50.0, 50.0)) + tx * (off + rng.uniform(-60.0, 60.0)),
                           py + ny * (d + rng.uniform(-50.0, 50.0)) + ty * (off + rng.uniform(-60.0, 60.0)),
                           rng.uniform(lo, hi))
    if slope < 0.12:                        # gentle bank: a pebble beach above the rocks
        for d, lo, hi in PEBBLES:
            for off in (-90.0, 90.0):
                n += put_stone(B, px + nx * (d + rng.uniform(-40.0, 40.0)) + tx * (off + rng.uniform(-40.0, 40.0)),
                               py + ny * (d + rng.uniform(-40.0, 40.0)) + ty * (off + rng.uniform(-40.0, 40.0)),
                               rng.uniform(lo, hi), pebble=True)
    if rng.random() < 0.10:                  # a pale limestone outcrop now and then
        n += put_stone(B, px + nx * rng.uniform(-260.0, -80.0) + tx * rng.uniform(-100.0, 100.0),
                       py + ny * rng.uniform(-260.0, -80.0) + ty * rng.uniform(-100.0, 100.0),
                       rng.uniform(140.0, 250.0), boulder=True)
    return n, 0


# ------------------------------------------------------------------ run
def load_required(path):
    a = unreal.load_asset(path)
    if a is None:
        raise RuntimeError("missing asset %s: is it on main?" % path)
    return a


def write_log():
    try:
        with open(LOG, "w", encoding="utf-8") as f:
            f.write("\n".join(L))
    except Exception:  # noqa: BLE001
        pass


def run():
    global clear
    log("destroyed %d old %s actors" % (clear_previous(), P))
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    for k, p in MAT_PATHS.items():
        MATERIALS[k] = load_required(p)
    STONE_MESHES[:] = build_stones()
    log("assets: %d stone meshes, %d materials" % (len(STONE_MESHES), len(MATERIALS)))

    z, nx, ny = scan()
    pts = shore_points(z, nx, ny)

    B = Batch()
    built = skipped = dressed = 0
    for px, py, nx_, ny_, slope in pts:
        n, sk = dress_point(B, px, py, nx_, ny_, slope)
        built += n
        skipped += sk
        dressed += 1 if n else 0
    ka, ni = B.flush()
    log("shore: %d points, %d dressed, %d skipped (blocked); %d stones in %d instanced actors"
        % (len(pts), dressed, skipped, ni, ka))
    log("stones placed: %d (%s)" % (built, ", ".join("%s %d" % (k, counts[k]) for k in sorted(counts))))
    log("hidden or moved: nothing (only old %s actors were destroyed)" % P)


try:
    run()
except Exception as e:  # noqa: BLE001
    L.append("FAILED: %s %s" % (e, traceback.format_exc()[-1500:]))
unreal.log("MCPCL226 " + " | ".join(L))
write_log()
