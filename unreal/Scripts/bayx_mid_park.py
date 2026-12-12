"""bayx_mid_park (SWARM.md job 50): carry the bayfront park on across the bare strip south of it.

Job 50, word for word: "The bare strip south of the bayfront park (`bay_ground_mid` south of `bay_lawn`:
x -3290..6500, y -40000..-12400): carry the bayfront park on (same grass, paths, tree mix and benches as
`parkx_`), with a paved plaza and a water feature where it meets the promenade. Stay out of x > 6500 (job 48's
lot) and of the inlet's route once job 41 has set it."

What it builds (label prefix bxmp_, folder Bay/MidPark, every part one instanced actor):
- Grass: the whole strip x -3290..6500, y -40000..-12400 at z -3798.4, the same MI_ParkX_Grass as the park,
  in 13 panels that butt edge to edge. The north panel butts `parkx_grass` at y -12400 at the same height, so
  the seam is flush. Each panel is traced for landscape first: if the landscape rises above the grass plane
  there, the panel is skipped and logged (the strip sits on the flat `bay_ground_mid` slab, top z -3799.3).
- Paths: the park's spine walk (x 900..1540) runs on the full length of the strip, and the park's cross-walk
  rhythm (a 440 cm walk, 2150 cm period, 24 cm sett borders) continues south in 12 cross walks. Paving is the
  same MI_ParkX_Pave / MI_ParkX_Border as the park at z -3797.7, kerbs MI_ParkX_Kerb (tops -3792.0 along x,
  -3792.6 along y, bottom -3799.2), a granite threshold across every walk where it meets the strip edge.
- Plaza and water feature at the north-east corner, where the strip turns towards the promenade: a 2000 x 2000
  paved square (x 4500..6500, y -14400..-12400) with a long shallow reflecting pool (1400 x 600, granite rim
  44 cm over the paving, water at M_PLZ_Water from /Game/City/Plazas, three emissive jets at M_PLZ_Jet and a
  black-metal jet base). Six benches face the pool.
- Trees, the same mix and builders as `parkx_` (loaded from /Game/Bay/ParkDetail, nothing rebuilt): a plane-tree
  allee down both sides of the spine at 650 cm spacing, a lime allee along the first cross walk, and 24 groups
  of three to five mixed trees (one tall, some medium, one small ornamental, some flowering) in the beds, each
  with a root flare, forked leaning trunk, scaffold limbs and leaf clusters, and a mulch ring at the foot.
- Clipped hedges (leaf clumps over a dark core, as in the park) run along the inside of the spine kerbs for
  the first four sections, then the open lawns carry on. Benches are the park's (black steel frame, timber
  slats): 24 along the spine, 4 on the first cross walk, 6 round the pool. Note: job 50 asks for a modern
  Dubai look with no browns, and also for "the same benches as parkx_"; the same benches win (they are timber
  slats on black steel), the tension is logged here.

It destroys only bxmp_* actors at the start, then rebuilds (safe to re-run). It hides nothing. It loads the
saved ParkDetail materials and meshes and the two plaza water materials; it creates and saves no assets.

Run in the live editor:
    py "Scripts/bayx_mid_park.py"
"""
import math
import os
import random
import traceback

import unreal

import city_clear as CC

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "bxmp_"
FOLDER = "Bay/MidPark"
PARK_ASSETS = "/Game/Bay/ParkDetail"
PLAZA_ASSETS = "/Game/City/Plazas"
CUBE, CYL, PLANE = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder", "/Engine/BasicShapes/Plane"

L = []
touched = []


def log(msg):
    L.append(str(msg))


# ------------------------------------------------------------------ heights (cm). Same as the park, so the seam
# at y -12400 is flush. The strip's base is the bay_ground_mid slab, top z -3799.3.
GZ = -3799.3             # bay_ground_mid slab top (what clear.ground() returns on the strip)
Z_GRASS = -3798.4        # grass plane: 0.9 over the slab, same as parkx_grass
Z_PATH = -3797.7         # paving and borders: 0.7 over the grass
Z_KERB_H = -3792.0       # kerbs along x
Z_KERB_V = -3792.6       # kerbs along y (different top so crossing corners never share a height)
Z_KERB_BOT = -3799.2

# ------------------------------------------------------------------ layout
SX0, SX1 = -3290.0, 6500.0       # the strip (job area)
SY0, SY1 = -40000.0, -12400.0    # south edge, north edge (butts the park)
SP0, SP1 = 900.0, 1540.0         # the park's spine walk, carried on
BD = 24.0                        # sett border width
KW = 16.0                        # kerb width
BAND_W = 440.0                   # cross walk width
BAND_STEP = 2150.0               # cross walk period (the park's own rhythm)
N_BANDS = 12
BAND_Y0 = -14840.0               # south end of the first cross walk
PLAZA = (4500.0, 6500.0, -14400.0, -12400.0)     # x0, x1, y0, y1: north-east corner
POOL = (4800.0, 6200.0, -13700.0, -13100.0)      # x0, x1, y0, y1: the reflecting pool in the plaza
RIM = 32.0                       # pool rim width

BANDS = [(BAND_Y0 - BAND_STEP * k, BAND_Y0 - BAND_STEP * k + BAND_W) for k in range(N_BANDS)]
# sections between (and north of) the cross walks: SECS[0] is the north strip next to the park
SECS = [(BANDS[0][1], SY1)] + [(BANDS[k][1], BANDS[k - 1][0]) for k in range(1, N_BANDS)] \
    + [(SY0, BANDS[N_BANDS - 1][0])]          # 13 sections: north of band 0, between bands, south of band 11


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        path = sm
        sm = unreal.load_asset(path)
        if sm is None:
            raise RuntimeError("missing asset %s" % path)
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(),
                                                                  unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER)
    touched.append(a)
    return a


class Batch:
    """Queues instances by part key and turns each queue into one ISM actor labelled <prefix><key>."""

    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat_list, t, shadow=True):
        self.q.setdefault(key, (sm, mat_list, [], shadow))[2].append(t)

    def box(self, key, x0, x1, y0, y1, z0, z1, mat, yaw=0.0, shadow=True):
        self.add(key, CUBE, [mat], xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, yaw,
                                         abs(x1 - x0) / 100, abs(y1 - y0) / 100, abs(z1 - z0) / 100), shadow)

    def rect(self, key, x0, x1, y0, y1, z, mat):
        self.add(key, PLANE, [mat], xform((x0 + x1) / 2, (y0 + y1) / 2, z, 0.0, abs(x1 - x0) / 100,
                                          abs(y1 - y0) / 100, 1.0), False)

    def disc(self, key, x, y, ztop, thick, r, mat, shadow=False):
        self.add(key, CYL, [mat], xform(x, y, ztop - thick / 2.0, 0.0, r / 50.0, r / 50.0, thick / 100.0), shadow)

    def seg(self, key, p0, p1, r, sm, mat):
        """A z-up, 100 cm tall, 50 cm radius mesh stretched from p0 (its bottom) to p1 (its top)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.add(key, sm, [mat], xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2,
                                       yaw, r / 50, r / 50, ln / 100, pitch=pitch))

    def flush(self):
        n = 0
        counts = []
        for key in sorted(self.q):
            sm, mat_list, ts, shadow = self.q[key]
            ism_actor(P + key, sm, mat_list, ts, shadow)
            counts.append("%s%s=%d" % (P, key, len(ts)))
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n, counts

# ------------------------------------------------------------------ assets (loaded, never saved or rebuilt)
def load_assets():
    """The park's saved materials and meshes plus the plaza water materials. Fail loudly on a miss."""
    mats = {}
    for key, name in (("grass", "MI_ParkX_Grass"), ("pave", "MI_ParkX_Pave"), ("border", "MI_ParkX_Border"),
                      ("kerb", "MI_ParkX_Kerb"), ("mulch", "MI_ParkX_Mulch"), ("wood", "MI_ParkX_BenchWood"),
                      ("metal", "M_ParkX_BlackMetal"), ("hedge_core", "M_ParkX_HedgeCore"),
                      ("bark", "MI_ParkX_Bark"), ("bark_dark", "MI_ParkX_BarkDark"), ("bark_plane", "MI_ParkX_BarkPlane"),
                      ("leaf_plane", "MI_ParkX_Leaf_plane"), ("leaf_lime", "MI_ParkX_Leaf_lime"),
                      ("leaf_oak", "MI_ParkX_Leaf_oak"), ("leaf_orn", "MI_ParkX_Leaf_orn"),
                      ("leaf_bloomp", "MI_ParkX_Leaf_bloomp"), ("leaf_bloomw", "MI_ParkX_Leaf_bloomw"),
                      ("leaf_shrub_a", "MI_ParkX_Leaf_shrub_a"), ("leaf_shrub_c", "MI_ParkX_Leaf_shrub_c"),
                      ("water", "M_PLZ_Water"), ("jet", "M_PLZ_Jet")):
        folder = PLAZA_ASSETS if name.startswith("M_PLZ_") else PARK_ASSETS
        m_ = unreal.load_asset(folder + "/" + name)
        if m_ is None:
            raise RuntimeError("missing asset %s/%s" % (folder, name))
        mats[key] = m_
    # the pool floor wants a dark matte bottom: the park's hedge-core material is exactly that
    mats["pool_floor"] = mats["hedge_core"]
    mats["pool_rim"] = mats["kerb"]
    meshes = {"rho_trunk": 0.80, "rho_limb": 0.62}   # the taper ratios out_park.py baked into the meshes
    for key, name in (("flare", "SM_ParkX_Flare"), ("trunk", "SM_ParkX_Trunk"), ("limb", "SM_ParkX_Limb"),
                      ("leafA", "SM_ParkX_LeafA"), ("leafB", "SM_ParkX_LeafB")):
        sm = unreal.load_asset(PARK_ASSETS + "/" + name)
        if sm is None:
            raise RuntimeError("missing mesh %s/%s" % (PARK_ASSETS, name))
        meshes[key] = sm
    log("loaded %d materials and %d meshes from %s and %s" % (len(mats), len(meshes) - 2, PARK_ASSETS, PLAZA_ASSETS))
    return mats, meshes


def landscape_top(world, x, y):
    """Top z of the Landscape at (x, y), or None when there is no landscape there. Traces down, restarting
    under whatever is hit first (the slab, a walk), so it finds the ground under the strip's own surfaces."""
    z0, res = 60000.0, None
    for _ in range(16):
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, z0), unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            break
        t = h.to_tuple()
        if not t[0] or len(t) <= 9:
            break
        act, pt = t[9], t[5]
        if isinstance(act, unreal.LandscapeProxy):
            res = pt.z
            break
        z0 = pt.z - 1.0
    return res


# ------------------------------------------------------------------ layout (grid cells, as the park's)
def cell_grid():
    xs = [SX0, SP0, SP0 + BD, SP1 - BD, SP1, PLAZA[0], SX1]
    ys = [SY0]
    for c0, c1 in BANDS:
        ys.extend((c0, c0 + BD, c1 - BD, c1))
    ys.append(SY1)
    ys = sorted(ys)
    kinds = {}
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2.0, (ys[j] + ys[j + 1]) / 2.0
            in_plaza = PLAZA[0] < cx < PLAZA[1] and PLAZA[2] < cy < PLAZA[3]
            in_spine = SP0 < cx < SP1
            cr = [c for c in BANDS if c[0] < cy < c[1]]
            if in_plaza:
                k = "plaza"
            elif in_spine and cr:
                k = "pave"
            elif in_spine:
                k = "border" if (cx < SP0 + BD or cx > SP1 - BD) else "pave"
            elif cr:
                k = "border" if (cy < cr[0][0] + BD or cy > cr[0][1] - BD) else "pave"
            else:
                k = "bed"
            kinds[(i, j)] = k
    return xs, ys, kinds


def on_walk(x, y, m):
    """True when (x, y) is within m of the spine, a cross walk or the plaza."""
    if SP0 - m < x < SP1 + m:
        return True
    for c0, c1 in BANDS:
        if c0 - m < y < c1 + m:
            return True
    return PLAZA[0] - m < x < PLAZA[1] + m and PLAZA[2] - m < y < PLAZA[3] + m


def build_paving(bt, mats, clear, xs, ys, kinds):
    """One paving cell per grid cell that is not a bed. Cells are checked but never claimed: city_clear drops
    claims thinner than SURFACE_H (40 cm), and a thicker claim on the ground would block every tree above it."""
    n = {"pave": 0, "border": 0, "plaza": 0}
    for (i, j), k in sorted(kinds.items()):
        if k == "bed":
            continue
        x0, x1, y0, y1 = xs[i], xs[i + 1], ys[j], ys[j + 1]
        if not clear.is_clear(x0, x1, y0, y1, Z_PATH - 1.0, Z_PATH + 1.0, what="paving cell (%d,%d)" % (i, j)):
            continue
        mat = mats["border"] if k == "border" else mats["pave"]
        bt.rect("pave" if k != "border" else "border", x0, x1, y0, y1, Z_PATH, mat)
        n[k] += 1
    return n


def build_kerbs(bt, mats, xs, ys, kinds):
    """A kerb along every side of a bed cell that borders a walk, the plaza or the outside of the strip."""
    def kind(i, j):
        return kinds.get((i, j), "out")
    horiz, vert = {}, {}
    for (i, j), k in kinds.items():
        if k != "bed":
            continue
        if kind(i, j - 1) != "bed":
            horiz.setdefault((ys[j], 1), []).append((xs[i], xs[i + 1]))
        if kind(i, j + 1) != "bed":
            horiz.setdefault((ys[j + 1], -1), []).append((xs[i], xs[i + 1]))
        if kind(i - 1, j) != "bed":
            vert.setdefault((xs[i], 1), []).append((ys[j], ys[j + 1]))
        if kind(i + 1, j) != "bed":
            vert.setdefault((xs[i + 1], -1), []).append((ys[j], ys[j + 1]))

    def merged(iv):
        iv = sorted(iv)
        out = [list(iv[0])]
        for a, b in iv[1:]:
            if a <= out[-1][1] + 0.01:
                out[-1][1] = max(out[-1][1], b)
            else:
                out.append([a, b])
        return out

    runs = []
    for (yl, side), iv in horiz.items():
        for a, b in merged(iv):
            ya, yb = sorted((yl, yl + side * KW))
            runs.append(("kerb_x", a, b, ya, yb, Z_KERB_BOT, Z_KERB_H))
    for (xl, side), iv in vert.items():
        for a, b in merged(iv):
            xa, xb = sorted((xl, xl + side * KW))
            runs.append(("kerb_y", xa, xb, a, b, Z_KERB_BOT, Z_KERB_H - 0.6))
    return runs


def build_walk_ends(bt, mats, xs, ys, kinds):
    """A granite threshold across every walk where it meets the strip edge, as in the park. Corner cells get
    one threshold only (trimmed so the two would-be boxes never fill the same space)."""
    nx, ny = len(xs) - 1, len(ys) - 1
    runs = []
    zt = Z_PATH + 0.6
    for (i, j), k in kinds.items():
        if k == "bed":
            continue
        at_w, at_e, at_s, at_n = i == 0, i == nx - 1, j == 0, j == ny - 1
        if at_s or at_n:                    # across the walk, full cell width
            ya, yb = (ys[0], ys[0] + KW) if at_s else (ys[-1] - KW, ys[-1])
            runs.append(("walk_end", xs[i], xs[i + 1], ya, yb, Z_KERB_BOT, zt))
        if at_w or at_e:                    # along the edge, trimmed at a corner so the two never overlap
            xa, xb = (xs[0], xs[0] + KW) if at_w else (xs[-1] - KW, xs[-1])
            ya, yb = ys[j], ys[j + 1]
            if at_n:
                yb -= KW
            if at_s:
                ya += KW
            runs.append(("walk_end", xa, xb, ya, yb, Z_KERB_BOT, zt))
    return runs


# ------------------------------------------------------------------ benches (the park's, unchanged)
def bench(bt, mats, cx, cy, face_yaw):
    """A modern bench: black steel frame, five timber slats on the seat, two on the back. cx, cy is its centre on
    the ground, face_yaw the direction the sitter looks (degrees). Local x forward, y left."""
    c, s = math.cos(math.radians(face_yaw)), math.sin(math.radians(face_yaw))

    def put(key, lx, ly, z0, z1, sx, sy, mat):
        bt.add(key, CUBE, [mat], xform(cx + c * lx - s * ly, cy + s * lx + c * ly, (z0 + z1) / 2.0, face_yaw,
                                       sx / 100.0, sy / 100.0, (z1 - z0) / 100.0))
    z = Z_PATH
    for k in range(5):                                       # seat slats, 9 cm wide, 1.5 cm gaps
        put("bench_slat", -20.0 + k * 10.5, 0.0, z + 44.0, z + 48.0, 9.0, 180.0, mats["wood"])
    for k in range(2):                                       # back slats
        put("bench_slat", -26.0, 0.0, z + 60.0 + k * 11.0, z + 68.0 + k * 11.0, 3.0, 180.0, mats["wood"])
    for sg in (-1, 1):
        ly = sg * 80.0
        put("bench_frame", 22.0, ly, z, z + 44.0, 4.0, 5.0, mats["metal"])        # front leg
        put("bench_frame", -26.0, ly, z, z + 78.0, 4.0, 5.0, mats["metal"])       # rear leg runs up as back post
        put("bench_frame", -2.0, ly, z + 40.0, z + 44.0, 52.0, 4.0, mats["metal"])  # seat rail
    put("bench_frame", -26.0, 0.0, z + 74.0, z + 78.0, 3.5, 168.0, mats["metal"])    # back rail


# ------------------------------------------------------------------ trees (the park's species and builder)
SPECIES = {
    # H range (cm), crown half-width / H, crown half-height / H, fork height / H, scaffold limbs, leaf clusters,
    # leaf material, bark material, optional second leaf material (alt) used on a share of the clusters
    "plane": dict(H=(1200, 1500), crown=0.43, rz=0.30, fork=(0.28, 0.34), scaf=(5, 6), n=300, leaf="plane", bark="bark_plane"),
    "lime": dict(H=(950, 1150), crown=0.37, rz=0.36, fork=(0.26, 0.32), scaf=(5, 6), n=210, leaf="lime", bark="bark"),
    "oak": dict(H=(1100, 1400), crown=0.46, rz=0.27, fork=(0.27, 0.34), scaf=(5, 6), n=320, leaf="oak", bark="bark_dark"),
    "orn": dict(H=(420, 560), crown=0.46, rz=0.30, fork=(0.30, 0.40), scaf=(4, 5), n=90, leaf="orn", bark="bark"),
    "bloomp": dict(H=(430, 560), crown=0.46, rz=0.30, fork=(0.30, 0.40), scaf=(4, 5), n=110, leaf="bloomp", bark="bark_dark",
                   alt="orn", alt_share=0.30),
    "bloomw": dict(H=(430, 560), crown=0.46, rz=0.30, fork=(0.30, 0.40), scaf=(4, 5), n=110, leaf="bloomw", bark="bark_dark",
                   alt="orn", alt_share=0.30),
}


def _add(p, v, k=1.0):
    return (p[0] + v[0] * k, p[1] + v[1] * k, p[2] + v[2] * k)


def _lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t)


def chain(bt, key, mesh, pts, r0, rho, mat):
    """Limb pieces through pts, radius shrinking by rho per piece (the mesh tapers by the same ratio), each
    piece run 3 % past its end so the joints close."""
    r = r0
    for i in range(len(pts) - 1):
        p0, p1 = pts[i], pts[i + 1]
        bt.seg(key, p0, _lerp(p0, p1, 1.03), r, mesh, mat)
        r *= rho


def build_tree(bt, mats, meshes, x, y, g, rng, sp, H, pit=True):
    """One tree with its foot at (x, y, g): root flare, forked leaning trunk, scaffold limbs with sub-limbs and
    twigs, and leaf clusters on the twigs and through the crown. Returns the number of leaf clusters."""
    R = H * sp["crown"] * rng.uniform(0.92, 1.08)
    Rz = H * sp["rz"]
    zc = g + H - Rz
    az = rng.uniform(0.0, 2.0 * math.pi)
    fork_h = H * rng.uniform(*sp["fork"])
    lean = fork_h * math.tan(math.radians(rng.uniform(0.8, 3.2)))
    F = (x + math.cos(az) * lean, y + math.sin(az) * lean, g + fork_h)
    cx, cy = F[0], F[1]
    rb = H * 0.0215 * rng.uniform(0.86, 1.14)
    bark = mats[sp["bark"]]
    kb = sp["bark"]
    bt.seg("flare_" + kb, (x, y, g - 10.0), (x, y, g + 60.0), rb * 0.98, meshes["flare"], bark)
    mid = (x + (F[0] - x) * 0.5 + rng.uniform(-1, 1) * H * 0.008, y + (F[1] - y) * 0.5 + rng.uniform(-1, 1) * H * 0.008,
           g + fork_h * 0.5)
    chain(bt, "trunk_" + kb, meshes["trunk"], [(x, y, g + 55.0), mid, F], rb, meshes["rho_trunk"], bark)
    r_fork = rb * meshes["rho_trunk"] ** 2

    clusters = []           # (x, y, z, scale)

    def clamp_in(p):
        q = ((p[0] - cx) / R, (p[1] - cy) / R, (p[2] - zc) / Rz)
        d = math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2])
        if d <= 0.95:
            return p
        f = 0.95 / d
        return (cx + q[0] * f * R, cy + q[1] * f * R, zc + q[2] * f * Rz)

    ns = rng.randint(*sp["scaf"])
    a0 = rng.uniform(0.0, 2.0 * math.pi)
    for i in range(ns):
        a = a0 + 2.0 * math.pi * i / ns + rng.uniform(-0.4, 0.4)
        h = rng.uniform(0.55, 0.9)
        tz = zc + Rz * rng.uniform(0.0, 0.85) * math.sqrt(max(0.05, 1.0 - h * h))
        tip = (cx + math.cos(a) * R * h, cy + math.sin(a) * R * h, tz)
        ln = math.sqrt((tip[0] - F[0]) ** 2 + (tip[1] - F[1]) ** 2 + (tip[2] - F[2]) ** 2)
        p1 = _add(_lerp(F, tip, 0.38), (rng.uniform(-1, 1) * ln * 0.07, rng.uniform(-1, 1) * ln * 0.07, ln * 0.06))
        p2 = _add(_lerp(F, tip, 0.72), (rng.uniform(-1, 1) * ln * 0.06, rng.uniform(-1, 1) * ln * 0.06, ln * 0.02))
        pts = [F, p1, p2, tip]
        rs = max(r_fork * rng.uniform(0.62, 0.78), 3.0)
        chain(bt, "limb_" + kb, meshes["limb"], pts, rs, meshes["rho_limb"], bark)
        clusters.append((tip[0], tip[1], tip[2] + 10.0, rng.uniform(1.0, 1.3)))
        for _s in range(rng.randint(2, 4)):                    # sub-limbs
            t = rng.uniform(0.45, 0.85)
            seg_i = min(2, int(t * 3.0))
            st = _lerp(pts[seg_i], pts[seg_i + 1], t * 3.0 - seg_i)
            out = (st[0] - cx, st[1] - cy, 0.0)
            ol = math.hypot(out[0], out[1]) or 1.0
            rd = (rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.7)
            rl = math.sqrt(rd[0] ** 2 + rd[1] ** 2 + rd[2] ** 2) or 1.0
            ln2 = rng.uniform(0.22, 0.4) * R
            d = (out[0] / ol * 0.6 + rd[0] / rl * 0.8, out[1] / ol * 0.6 + rd[1] / rl * 0.8, rd[2] / rl * 0.8 + 0.1)
            dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) or 1.0
            end = clamp_in(_add(st, d, ln2 / dl))
            m1 = _add(_lerp(st, end, 0.5), (rng.uniform(-1, 1) * ln2 * 0.1, rng.uniform(-1, 1) * ln2 * 0.1, ln2 * 0.05))
            rr = max(rs * (meshes["rho_limb"] ** (seg_i + 1)) * 0.6, 2.4)
            chain(bt, "limb_" + kb, meshes["limb"], [st, m1, end], rr, meshes["rho_limb"], bark)
            for _k in range(rng.randint(1, 2)):               # twigs carrying the clusters
                tl = rng.uniform(45.0, 90.0)
                td = (rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.5)
                tdl = math.sqrt(td[0] ** 2 + td[1] ** 2 + td[2] ** 2) or 1.0
                te = clamp_in(_add(end, td, tl / tdl))
                chain(bt, "limb_" + kb, meshes["limb"], [end, te], max(rr * 0.5, 1.8), meshes["rho_limb"], bark)
                clusters.append((te[0], te[1], te[2] + 8.0, rng.uniform(0.85, 1.2)))
    # fill the crown: clusters scattered through the shell of the ellipsoid, fewer underneath
    guard = 0
    while len(clusters) < sp["n"] and guard < 4000:
        guard += 1
        d = (rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))
        dl = math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
        if dl < 1e-3:
            continue
        rf = rng.uniform(0.62, 1.0) ** 0.35
        p = (cx + d[0] / dl * R * rf, cy + d[1] / dl * R * rf, zc + d[2] / dl * Rz * rf)
        if p[2] < zc - Rz * 0.55 and rng.random() < 0.8:
            continue
        clusters.append((p[0], p[1], p[2], rng.uniform(1.0, 1.5)))
    sz = math.sqrt(H / 900.0)
    for (px, py, pz, s) in clusters:
        s = s * sz
        mesh = meshes["leafA"] if rng.random() < 0.5 else meshes["leafB"]
        tag = "A" if mesh is meshes["leafA"] else "B"
        lk = sp["leaf"]
        if "alt" in sp and rng.random() < sp["alt_share"]:
            lk = sp["alt"]
        bt.add("leaf_%s_%s" % (lk, tag), mesh, [mats["leaf_" + lk]],
               xform(px, py, pz, rng.uniform(0.0, 360.0), s, s * rng.uniform(0.9, 1.1), s * rng.uniform(0.62, 0.86),
                     pitch=rng.uniform(-22.0, 22.0), roll=rng.uniform(-22.0, 22.0)))
    if pit:
        r_ = rng.uniform(70.0, 95.0) * math.sqrt(H / 900.0)
        bt.disc("mulch", x, y, Z_GRASS + 1.0, 1.2, r_, mats["mulch"])
    return len(clusters)


# ------------------------------------------------------------------ hedges (the park's shrub_row)
def shrub_row(bt, mats, meshes, rng, clear, runs):
    """Continuous low clipped hedges along the inside of both spine kerbs, one run per section, broken at the
    cross walks. Each run wanders a little in height (about 50 to 62 cm) and depth (about 46 to 58 cm) along its
    length. A dark core, built in 1 m pieces that follow those sizes, sits well inside; leaf clumps cover its top,
    both long faces (two tiers) and both ends, so no smooth core face shows. Returns the number of leaf clumps."""
    n = [0]
    z0 = Z_GRASS

    def clump(x, y, z, s_, sz_, tilt_axis=None):
        mesh = meshes["leafA"] if rng.random() < 0.5 else meshes["leafB"]
        tag = "A" if mesh is meshes["leafA"] else "B"
        lk = "shrub_a" if rng.random() < 0.82 else "shrub_c"
        if tilt_axis == "x":         # small clumps on a long face, tumbled so their cards face every way
            t = xform(x, y, z, rng.uniform(0, 360), s_, s_, sz_, pitch=rng.uniform(-30, 30), roll=rng.uniform(-30, 30))
        else:
            t = xform(x, y, z, rng.uniform(0, 360), s_, s_ * rng.uniform(0.9, 1.1), sz_,
                      pitch=rng.uniform(-8, 8), roll=rng.uniform(-8, 8))
        bt.add("leaf_%s_%s" % (lk, tag), mesh, [mats["leaf_" + lk]], t)
        n[0] += 1

    for side in (-1, 1):
        edge = SP0 - KW if side < 0 else SP1 + KW          # kerb face; the hedge grows into the bed from here
        for yh, yl in runs:
            yh, yl = yh - 10.0, yl + 10.0
            hx0, hx1 = sorted((edge - side * 10.0, edge + side * 70.0))
            if not clear.is_clear(hx0, hx1, yl, yh, z0 - 2.0, z0 + 80.0, what="hedge run y %d..%d side %d" % (yl, yh, side)):
                continue
            clear.claim(hx0, hx1, yl, yh, z0 - 2.0, z0 + 80.0)
            ph, pw = rng.uniform(0, 1), rng.uniform(0, 1)
            wl_h, wl_w = rng.uniform(380, 620), rng.uniform(450, 800)

            def size_at(y):
                hh = 56.0 + 4.0 * math.sin(2 * math.pi * (y / wl_h + ph)) + 2.5 * math.sin(2 * math.pi * (y / 173.0 + pw))
                ww = 52.0 + 4.0 * math.sin(2 * math.pi * (y / wl_w + pw)) + 2.0 * math.sin(2 * math.pi * (y / 131.0 + ph))
                return hh, ww

            def x_at(d):               # d = 0 at the kerb face, ww at the back of the hedge
                return edge + side * (4.0 + d)

            # core pieces, 1 m long, inset 9 cm from the faces and 10 cm under the top
            y = yh
            while y > yl + 1.0:
                y2 = max(yl, y - 100.0)
                hh, ww = size_at((y + y2) / 2.0)
                xa, xb = sorted((x_at(9.0), x_at(ww - 9.0)))
                bt.box("hedge_core", xa, xb, y2, y, z0 - 1.0, z0 + hh - 10.0, mats["hedge_core"])
                y = y2
            # clumps every ~22 cm: two across the top, two tiers on each long face
            y = yh - 12.0
            while y > yl + 10.0:
                hh, ww = size_at(y)
                for f in (0.28, 0.72):                                  # top
                    s_ = rng.uniform(0.36, 0.44)
                    clump(x_at(ww * f + rng.uniform(-4, 4)), y + rng.uniform(-6, 6),
                          z0 + hh - 12.0 + rng.uniform(-2.0, 2.0), s_, s_ * rng.uniform(0.42, 0.52))
                for d in (8.0, ww - 8.0):                               # both long faces
                    for zt in (0.3, 0.66):
                        s_ = rng.uniform(0.40, 0.50)
                        clump(x_at(d + rng.uniform(-2, 2)), y + rng.uniform(-7, 7), z0 + hh * zt + rng.uniform(-3, 3),
                              s_ * 0.5, s_ * 0.62, "x")
                y -= rng.uniform(19.0, 25.0)
            # rounded ends
            for ye, sg in ((yh, -1.0), (yl, 1.0)):
                hh, ww = size_at(ye)
                for f in (0.25, 0.5, 0.75):
                    for zt in (0.3, 0.68):
                        s_ = rng.uniform(0.38, 0.46)
                        clump(x_at(ww * f), ye + sg * rng.uniform(2.0, 6.0), z0 + hh * zt + rng.uniform(-2.0, 2.0),
                              s_ * 0.55, s_ * 0.6, "x")
    return n[0]


# ------------------------------------------------------------------ the planting plan (the park's)
def plan_trees(rng, grass_ok):
    """The planting plan: [(x, y, species, H)] and the log of what each part is. grass_ok: the (y0, y1) ranges
    where a grass panel was actually built; nothing is planted where the landscape rose above the grass plane."""
    trees = []

    def free(x, y, d):
        return all((x - t[0]) ** 2 + (y - t[1]) ** 2 > d * d for t in trees)

    def on_grass(x, y):
        return any(y0 - 1.0 <= y <= y1 + 1.0 for y0, y1 in grass_ok)

    def ok(x, y, mind=330.0):
        return (SX0 + 220 < x < SX1 - 220 and SY0 + 220 < y < SY1 - 160 and on_grass(x, y)
                and not on_walk(x, y, 240.0) and free(x, y, mind))

    # allee along the spine: planes, 6.5 m apart, 2.5 m outside the kerb on both sides (the park's own numbers)
    yy = SY1 - 250.0
    while yy > SY0 + 250.0:
        for x in (SP0 - KW - 250.0, SP1 + KW + 250.0):
            if ok(x, yy, 400.0):
                trees.append((x + rng.uniform(-18, 18), yy + rng.uniform(-18, 18), "plane", rng.uniform(*SPECIES["plane"]["H"])))
        yy -= 650.0
    n_spine = len(trees)
    # allee along the first cross walk: limes, on both sides, the park's pattern for its main cross walk
    c0, c1 = BANDS[0]
    for y in (c1 + KW + 250.0, c0 - KW - 250.0):
        xx = SX0 + 250.0
        while xx < SX1 - 250.0:
            if ok(xx, y, 400.0):
                trees.append((xx + rng.uniform(-18, 18), y + rng.uniform(-18, 18), "lime", rng.uniform(*SPECIES["lime"]["H"])))
            xx += 650.0
    n_cross = len(trees) - n_spine
    # groups in the beds of the sections south of the first cross walk: one tall, some medium, one small
    # ornamental, a few flowering - the park's group recipe, one group per bed per section
    groups = 0
    for ya, yb in SECS[1:]:
        for xa, xb in ((SX0, SP0), (SP1, SX1)):
            best = None
            for _t in range(40):
                gx = rng.uniform(xa + 800, xb - 800)
                gy = rng.uniform(ya + 520, yb - 520)
                d = min([math.hypot(gx - t[0], gy - t[1]) for t in trees] or [9999.0])
                if best is None or d > best[0]:
                    best = (d, gx, gy)
            _, gx, gy = best
            kind = rng.choice(["oak", "plane", "lime"])
            n = rng.randint(3, 5)
            members = [(kind, rng.uniform(*SPECIES[kind]["H"]) * 1.05)]
            for k in range(1, n - 1):
                kk = rng.choice(["oak", "plane", "lime", kind])
                members.append((kk, rng.uniform(0.62, 0.86) * rng.uniform(*SPECIES[kk]["H"])))
            members.append((rng.choice(["orn", "bloomp", "bloomw"]), rng.uniform(420, 540)))
            for _b in range(rng.randint(1, 3)):
                kb_ = rng.choice(["bloomp", "bloomw", "bloomp"])
                members.append((kb_, rng.uniform(*SPECIES[kb_]["H"])))
            placed = 0
            for kk, H in members:
                for _t in range(40):
                    ang = rng.uniform(0, 2 * math.pi)
                    rad = rng.uniform(120.0, 620.0) if placed else 0.0
                    px, py = gx + math.cos(ang) * rad, gy + math.sin(ang) * rad
                    if ok(px, py, 330.0):
                        trees.append((px, py, kk, H))
                        placed += 1
                        break
            groups += 1
    n_group = len(trees) - n_spine - n_cross
    return trees, (n_spine, n_cross, n_group, groups)


# ------------------------------------------------------------------ plaza water feature (the city plazas' pool)
def build_pool(bt, mats, clear):
    """A long shallow reflecting pool in the plaza: dark floor, granite rim 44 cm over the paving, water 4 cm
    thick with its top 30 cm over the paving, three jets over a black-metal base. True when built."""
    x0, x1, y0, y1 = POOL
    if not clear.is_clear(x0, x1, y0, y1, Z_PATH, Z_PATH + 44.0, what="pool"):
        return False
    bt.box("poolfloor", x0, x1, y0, y1, Z_PATH, Z_PATH + 8.0, mats["pool_floor"])
    bt.box("poolrim_s", x0, x1, y0, y0 + RIM, Z_PATH, Z_PATH + 44.0, mats["pool_rim"])
    bt.box("poolrim_n", x0, x1, y1 - RIM, y1, Z_PATH, Z_PATH + 44.0, mats["pool_rim"])
    bt.box("poolrim_w", x0, x0 + RIM, y0 + RIM, y1 - RIM, Z_PATH, Z_PATH + 44.0, mats["pool_rim"])
    bt.box("poolrim_e", x1 - RIM, x1, y0 + RIM, y1 - RIM, Z_PATH, Z_PATH + 44.0, mats["pool_rim"])
    bt.box("poolwater", x0 + RIM, x1 - RIM, y0 + RIM, y1 - RIM, Z_PATH + 26.0, Z_PATH + 30.0, mats["water"], shadow=False)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    bt.box("jetbase", cx - 130.0, cx + 130.0, cy - 25.0, cy + 25.0, Z_PATH + 30.0, Z_PATH + 36.0, mats["metal"])
    for k in range(3):
        h = 110.0 if k == 1 else 70.0
        bt.disc("jet", cx + (k - 1) * 95.0, cy, Z_PATH + 30.0 + h, h, 4.0, mats["jet"])
    clear.claim(x0, x1, y0, y1, Z_PATH, Z_PATH + 44.0)
    return True


# ------------------------------------------------------------------ bench placement
def place_benches(bt, mats, clear):
    """24 along the spine (one each side, every section south of the first cross walk, set back from the kerbs so
    they clear the hedges), 4 on the first cross walk facing the lawns south of it, 6 round the pool. Each is
    checked and claimed by its own footprint, so a bench never blocks the pool or a hedge, and vice versa."""
    n = [0]

    def put(cx, cy, yaw):
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        hx, hy = 30.0 * abs(c) + 95.0 * abs(s), 30.0 * abs(s) + 95.0 * abs(c)
        if not clear.is_clear(cx - hx, cx + hx, cy - hy, cy + hy, Z_PATH, Z_PATH + 80.0, what="bench"):
            return
        bench(bt, mats, cx, cy, yaw)
        clear.claim(cx - hx, cx + hx, cy - hy, cy + hy, Z_PATH, Z_PATH + 80.0)
        n[0] += 1

    for ya, yb in SECS[1:]:
        ym = (ya + yb) / 2.0
        put(SP0 + 140.0, ym, 0.0)         # west side of the spine, looking east across the walk
        put(SP1 - 134.0, ym, 180.0)       # east side, looking west
    for x in (2450.0, 3350.0, 5000.0, 5900.0):
        put(x, BANDS[0][1] - 140.0, 270.0)   # on the first cross walk, looking south across it
    px0, px1, py0, py1 = POOL
    pcx, pcy = (px0 + px1) / 2.0, (py0 + py1) / 2.0
    put(px0 - 100.0, pcy - 150.0, 0.0)       # west of the pool, looking east at it
    put(px0 - 100.0, pcy + 150.0, 0.0)
    put(px1 + 150.0, pcy - 150.0, 180.0)     # east of the pool, looking west
    put(px1 + 150.0, pcy + 150.0, 180.0)
    put(pcx - 300.0, py0 - 150.0, 90.0)      # south of the pool, looking north at it
    put(pcx + 300.0, py0 - 150.0, 90.0)
    return n[0]


# ------------------------------------------------------------------ grass (one panel per section, probed first)
def grass_panels(bt, mats, clear, world):
    """One grass panel per section at the park's Z_GRASS, butting edge to edge; the north panel butts parkx_grass
    at y -12400 at the same height, so the seam is flush. The park laid a single plane; the strip gets panels so
    a section whose landscape rises above the grass plane can be skipped and logged instead of buried (clear.ground
    ignores the landscape and would not see it). Nine trace points per panel. Returns the built (y0, y1) ranges."""
    ok_ranges = []
    for k, (ya, yb) in enumerate(SECS):
        top = None
        for px in (SX0 + 30.0, (SX0 + SX1) / 2.0, SX1 - 30.0):
            for py in (ya + 30.0, (ya + yb) / 2.0, yb - 30.0):
                z = landscape_top(world, px, py)
                if z is not None and (top is None or z > top):
                    top = z
        if top is not None and top > Z_GRASS - 0.5:
            log("skip grass section %d (y %.0f..%.0f): landscape top %.1f rises above the grass plane %.1f"
                % (k, ya, yb, top, Z_GRASS))
            continue
        if not clear.is_clear(SX0, SX1, ya, yb, Z_GRASS - 2.0, Z_GRASS + 2.0, what="grass section %d" % k):
            continue
        bt.rect("grass", SX0, SX1, ya, yb, Z_GRASS, mats["grass"])
        ok_ranges.append((ya, yb))
    log("grass: %d of %d sections built; ranges %s" % (len(ok_ranges), len(SECS),
                                                       ", ".join("%.0f..%.0f" % r for r in ok_ranges)))
    return ok_ranges


# ------------------------------------------------------------------ run
def run():
    rng = random.Random(5050)
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    own = sorted(lab for lab in acts if lab.startswith(P))
    for lab in own:
        eas.destroy_actor(acts[lab])
    L.append("destroyed %d bxmp_ actors (re-run safe; nothing else touched, nothing hidden)" % len(own))

    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    mats, meshes = load_assets()
    clear = CC.Clearance(own_prefix=P, log=log)

    bt = Batch()
    grass_ok = grass_panels(bt, mats, clear, world)
    xs, ys, kinds = cell_grid()
    n = build_paving(bt, mats, clear, xs, ys, kinds)
    n_kerb = n_end = 0
    for key, x0, x1, y0, y1, z0, z1 in build_kerbs(bt, mats, xs, ys, kinds):
        if clear.is_clear(x0, x1, y0, y1, z0, z1, what=key):
            bt.box(key, x0, x1, y0, y1, z0, z1, mats["kerb"])
            n_kerb += 1
    for key, x0, x1, y0, y1, z0, z1 in build_walk_ends(bt, mats, xs, ys, kinds):
        if clear.is_clear(x0, x1, y0, y1, z0, z1, what=key):
            bt.box(key, x0, x1, y0, y1, z0, z1, mats["kerb"])
            n_end += 1
    L.append("paving: %d pave, %d border, %d plaza cells; %d kerb pieces; %d walk-end thresholds; grid %d x %d"
             % (n["pave"], n["border"], n["plaza"], n_kerb, n_end, len(xs) - 1, len(ys) - 1))

    pool_ok = build_pool(bt, mats, clear)
    nb = place_benches(bt, mats, clear)
    hedge_sections = [(0, SY1 - KW, BANDS[0][1] + KW)] \
        + [(k, BANDS[k - 1][0] - KW, BANDS[k][1] + KW) for k in range(1, 4)]
    hedge_sections = [(k, yh, yl) for k, yh, yl in hedge_sections if SECS[k] in grass_ok]
    hedge_runs = [(yh, yl) for _k, yh, yl in hedge_sections]
    ncl = shrub_row(bt, mats, meshes, rng, clear, hedge_runs)
    L.append("hedges: %d leaf clumps over %d runs, sections %s - the first four sections only (logged choice: past "
             "them the strip carries on as open lawn, as the park's own beds do; a section with no grass panel gets "
             "no hedge)" % (ncl, 2 * len(hedge_runs), " ".join("S%d" % k for k, _a, _b in hedge_sections)))

    trees, (n_spine, n_cross, n_group, groups) = plan_trees(rng, grass_ok)
    nt = nclust = 0
    for (x, y, sp, H) in trees:
        g = Z_GRASS
        if not clear.is_clear(x - 80.0, x + 80.0, y - 80.0, y + 80.0, g, g + H + 200.0,
                             what="%s tree at %.0f,%.0f" % (sp, x, y)):
            continue
        nclust += build_tree(bt, mats, meshes, x, y, g, rng, SPECIES[sp], H)
        clear.claim(x - 80.0, x + 80.0, y - 80.0, y + 80.0, g, g + H + 200.0)
        nt += 1
    L.append("trees: %d planted of %d planned (%d spine allee planes, %d cross-walk allee limes, %d in %d groups); "
             "%d leaf clusters" % (nt, len(trees), n_spine, n_cross, n_group, groups, nclust))
    L.append("pool: %s; benches: %d" % ("built" if pool_ok else "SKIPPED (not clear)", nb))

    k, n_inst, counts = bt.flush()
    L.append("flushed %d ISM actors in %s, %d instances: %s" % (k, FOLDER, n_inst, ", ".join(counts)))
    L.append("skipped %d spots that were not clear" % clear.skipped)
    bad = sorted(a.get_actor_label() for a in touched if not a.get_actor_label().startswith(P))
    L.append("safety: %d actors created this run, %s" % (len(touched), "all bxmp_" if not bad else "NOT bxmp_: %s" % bad))


try:
    run()
except Exception as e:  # noqa: BLE001
    L.append("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
