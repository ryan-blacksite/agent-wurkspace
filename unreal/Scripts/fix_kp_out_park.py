"""fix_kp_out_park (SWARM.md job 346 of the office swarm): keep-out fix for out_park.py (job 9, base: main).

Ryan's request, word for word (SWARM.md row 346): "Outside park trees: skip every
spot inside the River Walk keep-out (hand in `fix_out_park.py`)".

SWARM.md section 342-347, word for word: "Workers can only add their own files, so
339 handed in the helper as `unreal/Scripts/rw_keepout.py` (`RWK.rw_keepout(x, y)`,
import-safe) and these six jobs apply it. Each hands in `fix_<script>.py`: a copy
of that script from main whose only change is, at every point where it places a
tree, palm, shrub or planting, `import rw_keepout as RWK` and skip the spot when
`RWK.rw_keepout(x, y)` is True, counting the skips and logging the total. Keep the
original's prefix, folder, seeds and everything else the same. Bridget moves each
over its original on merge."

This file is that copy of out_park.py from main (this branch's name is
`swarm/fix_kp_out_park`, so the file keeps the job id; Bridget moves it over
out_park.py on merge). The ONLY changes from out_park.py on main are:
(a) `import rw_keepout as RWK` (import-safe: the audit in rw_keepout.py only runs
as `__main__`);
(b) every tree placement (the `plan_trees` loop and the plaza specimen oak),
every hedge-core piece and every hedge leaf clump in `shrub_row`, and the mulch
disc that goes with a skipped tree (it is inside `build_tree`, which is not
called for a skipped tree), is skipped when `RWK.rw_keepout(x, y)` is True at
its planting point, counted in KEEP, and logged as a total;
(c) this docstring and the keep-out log lines.
Prefix `parkx_`, folder `Bay/ParkDetail`, seeds (`random.Random(9)` for the plan,
per-part seeds for the textures and meshes) and every position, size, top and
material are exactly as in out_park.py on main. Why: the PC found park and
street trees standing where the River Walk digs (SWARM.md 339); the keep-out
(row 339, `RW_SITE` x -3290..20000, y -40000..-12400 plus the road-bridge box)
does not touch the park at all (verified against the real `rw_keepout.py`: none
of the 80 planned trees, the plaza specimen, the hedge lines, nor any of 29,583
50 cm park-grid samples is inside it), so the expected skip count is zero, and
the check is there so a re-run never plants into the dig.

Base history (unchanged from out_park.py on main): job 9 built the designed city
park; the Dec 12 photoreal pass (job 103 `pass_out_park`) made benches generated
meshes (SM_ParkX_SlatSeat / SM_ParkX_SlatBack / SM_ParkX_Bar), 5 cm paving slabs,
cool-grey bark and one even kerb-ring top; the Dec 13 fix (job 125 `fix_out_park`)
gave the bench back slats their own batch key (`bench_slat_back`) and sized the
26 plaza kerb-ring segments to the inner-edge butt length so neighbours meet edge
to edge. Nothing here moves any of that.

What it builds (label prefix parkx_, folder Bay/ParkDetail, every part one instanced actor):
- Grass: one plane over the whole old lawn at z -3798.4 with M_ParkX_Grass: a generated blade texture (two
  rotated, differently scaled samples) in muted mid greens with some blue-green and straw tips, two large-scale
  colour-patch samples (subtle), faint mowing stripes and a soft, partly neutral sheen at grazing angles.
- Layout (x -3000..5440, y -12400..-3900): a main walk (spine) running north-south through the middle, three
  cross walks, and a square plaza where the spine meets the main cross walk. Paving is pale stone paver slabs 5 cm thick (tops still at z -3797.7), with a darker granite sett border along both edges of every
  walk. Grid cells decide it all, so nothing overlaps: cell edges butt, nothing shares a height.
- Every lawn bed is edged by a stone kerb 16 cm wide, tops at -3792.0 (kerbs along x) and -3792.6 (kerbs along y,
  so where two kerbs cross their tops never share a height).
- Trees, built from many leaf clusters: allees of plane trees along the spine and of limes along the main cross
  walk, eight groups of three to five mixed trees (one tall, some medium, one small ornamental) in the beds, and
  a specimen oak in a round kerbed pit in the plaza. Each tree has a root flare, a leaning forked trunk, 4-6
  scaffold limbs, sub-limbs and twigs, and 45-130 leaf clusters. A leaf cluster is a mesh of about 18 crossed cards
  carrying a generated leaf-sprig texture (masked, two-sided, per-instance colour variation). Trunks lean 0.8 to
  3.2 degrees. Bark is cool grey (lime, ornamentals), darker grey (oak, flowering trees) or plane bark, mottled grey
  and cream where the old bark has flaked.
- Clipped hedges along the inside of the spine kerbs: leaf clumps over the top, both long faces and the ends, on a
  dark core set well inside, with height and depth wandering a little along each run. A dark mulch ring at each
  tree foot, modern benches (black steel bar frames, pale-grey composite slats with an eased edge) on the walks and round the plaza pit, and a granite
  threshold across each walk where it meets the park edge.

Hides / removes (also written to the log):
- HIDES `bay_lawn` (hidden in game, hidden in the editor, component invisible). It is not destroyed.
- REMOVES the instances of the `treex_*` actors (job 5, street trees) whose tree stands inside the lawn rect
  x -3000..5600, y -12400..-3900: the instances of trunk, branch, crown clumps and grate that belong to
  those trees (each part is given to its nearest trunk). Street trees outside the rect are not touched. The
  `treex_*` actors are kept and edited in place; if you re-run bay_trees_detail.py it will put those trees back,
  so run this script after it.
- Palms (`bay_shore_palms` at x 5300) stay where they are.

New assets (not saved here) go in /Game/Bay/ParkDetail: textures T_ParkX_*, materials M_ParkX_* and MI_ParkX_*,
meshes SM_ParkX_*. The generated PNG sources go in <project>/Saved/ParkDetail. Existing /Game/Bay assets are only
loaded (M_Bay_Surface is the parent of the paving, kerb and mulch instances).

Run in the live editor (no save step here: whoever reviews the result saves it):
    py "Scripts/fix_kp_out_park.py"
(Bridget moves this file over `Scripts/out_park.py` on merge; after that the run
line is `py "Scripts/out_park.py"` again.)
Safe to re-run: it destroys every parkx_ actor first, then rebuilds.
Env dev aid: PARKX_REGEN=1 regenerates the PNG textures; otherwise PNGs already on disk are reused.
"""
import math
import os
import random
import struct
import sys
import traceback
import zlib

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import rw_keepout as RWK  # noqa: E402 -- import-safe: the level audit only runs as __main__

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "parkx_"
FOLDER = "Bay/ParkDetail"
ASSETS = "/Game/Bay/ParkDetail"
SURFACE_PARENT = "/Game/Bay/M_Bay_Surface"
CUBE, CYL, PLANE = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder", "/Engine/BasicShapes/Plane"
FLIP = True     # triangle winding of generated meshes, same convention as tower_city_bay.py
REGEN = bool(os.environ.get("PARKX_REGEN"))
PNG_DIR = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "ParkDetail")

# ------------------------------------------------------------------ heights (cm). Old lawn top is -3799.0.
Z_LAWN_OLD = -3799.0
Z_GRASS = -3798.4        # new grass plane: 0.6 over the old lawn, 0.9 over the ground planes
Z_PATH = -3797.7         # paving and borders: 0.7 over the grass
Z_PIT = -3797.0          # plaza tree pit grass top: 0.7 over the paving
Z_KERB_H = -3792.0       # kerbs along x
Z_KERB_V = -3792.6       # kerbs along y (different top so the crossing corners never share a height)
Z_KERB_BOT = -3799.2

# ------------------------------------------------------------------ layout
X0, X1 = -3000.0, 5440.0          # park beds and walks; the lawn plane runs on to 5600 under the stair blocks
GX1 = 5600.0
Y0, Y1 = -12400.0, -3900.0
SP0, SP1 = 900.0, 1540.0          # spine walk (north-south)
CROSS = [(-6220.0, -5780.0), (-8430.0, -7870.0), (-10520.0, -10080.0)]   # cross walks (east-west)
PLAZA = (570.0, 1870.0, -8800.0, -7500.0)                                 # x0, x1, y0, y1
PC = (1220.0, -8150.0)                                                    # plaza centre
BD = 24.0                          # sett border width
KW = 16.0                          # kerb width
PIT_R = 260.0

L = []
touched = []

# River Walk keep-out skips (job 346): planting points inside RWK.rw_keepout are
# not built. The check itself draws no random numbers; the tree plan
# (`random.Random(9)`) is untouched, so with zero overlaps the run is
# bit-identical to out_park.py on main.
KEEP = {"tree": 0, "shrub": 0}


def keep_clear(x, y, kind):
    """True when (x, y) may be planted: outside the River Walk keep-out. Counts skips."""
    if RWK.rw_keepout(x, y):
        KEEP[kind] += 1
        return False
    return True


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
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
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))     # negative pitch leans +z towards yaw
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


# ------------------------------------------------------------------ PNG generation (pure python)
def _png(path, w, h, buf):
    raw = b"".join(b"\x00" + bytes(buf[y * w * 4:(y + 1) * w * 4]) for y in range(h))

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


class Img:
    """w x h RGBA8 image, wraps at the edges (so every texture tiles)."""
    def __init__(self, w, h, fill=(0, 0, 0)):
        self.w, self.h = w, h
        self.b = bytearray(w * h * 4)
        n = w * h
        self.b[0::4] = bytes([fill[0]]) * n
        self.b[1::4] = bytes([fill[1]]) * n
        self.b[2::4] = bytes([fill[2]]) * n
        self.b[3::4] = b"\xff" * n

    def put(self, x, y, r, g, b):
        i = ((y % self.h) * self.w + (x % self.w)) * 4
        bb = self.b
        bb[i] = 0 if r < 0 else (255 if r > 255 else int(r))
        bb[i + 1] = 0 if g < 0 else (255 if g > 255 else int(g))
        bb[i + 2] = 0 if b < 0 else (255 if b > 255 else int(b))

    def blend(self, x, y, r, g, b, a):
        i = ((y % self.h) * self.w + (x % self.w)) * 4
        bb = self.b
        bb[i] = int(bb[i] * (1 - a) + r * a)
        bb[i + 1] = int(bb[i + 1] * (1 - a) + g * a)
        bb[i + 2] = int(bb[i + 2] * (1 - a) + b * a)

    def get(self, x, y):
        i = ((y % self.h) * self.w + (x % self.w)) * 4
        return self.b[i], self.b[i + 1], self.b[i + 2]

    def save(self, path):
        _png(path, self.w, self.h, self.b)


class TNoise:
    """Tileable value noise: cx x cy random cells over the unit square."""
    def __init__(self, rng, cx, cy):
        self.cx, self.cy = cx, cy
        self.g = [[rng.random() for _ in range(cx)] for _ in range(cy)]

    def at(self, u, v):
        fx, fy = (u % 1.0) * self.cx, (v % 1.0) * self.cy
        x0, y0 = int(fx), int(fy)
        tx, ty = fx - x0, fy - y0
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        x1, y1 = (x0 + 1) % self.cx, (y0 + 1) % self.cy
        g = self.g
        return (g[y0][x0] * (1 - tx) + g[y0][x1] * tx) * (1 - ty) + (g[y1][x0] * (1 - tx) + g[y1][x1] * tx) * ty


def _enc(f):
    """Linear 0..1 to an sRGB byte."""
    return int(255.0 * max(0.0, min(1.0, f)) ** (1.0 / 2.2) + 0.5)


def _need(path):
    return REGEN or not os.path.exists(path)


def gen_grass_fine(path, seed=71, S=1024):
    """Top-down turf, 1024 px for 250 cm: dark undergrowth, then thousands of blade strokes (dark root to a bright or
    dry tip), some two px wide, curved a little. Wraps."""
    if not _need(path):
        return
    rng = random.Random(seed)
    n1, n2 = TNoise(rng, 6, 6), TNoise(rng, 26, 26)
    im = Img(S, S)
    b = im.b
    for y in range(S):
        v = y / float(S)
        for x in range(S):
            u = x / float(S)
            k = 0.74 + 0.5 * (0.55 * n1.at(u, v) + 0.45 * n2.at(u, v))
            k *= 0.88 + 0.24 * rng.random()
            i = (y * S + x) * 4
            b[i], b[i + 1], b[i + 2] = min(255, int(58 * k)), min(255, int(78 * k)), min(255, int(36 * k))
    root = (40, 54, 26)
    # muted mid greens, a few blue-green and a few straw tips: natural turf, not lime
    tips = [((84, 112, 50), 0.26), ((100, 128, 58), 0.24), ((116, 140, 68), 0.14), ((76, 104, 56), 0.14),
            ((132, 136, 82), 0.08), ((150, 146, 98), 0.04), ((66, 92, 44), 0.10)]
    for _ in range(46000):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        ang = rng.uniform(0, 2 * math.pi)
        ln = rng.uniform(16, 36)
        curl = rng.uniform(-0.035, 0.035)
        r_ = rng.random()
        acc = 0.0
        tip = tips[0][0]
        for c, wgt in tips:
            acc += wgt
            if r_ <= acc:
                tip = c
                break
        wide = rng.random() < 0.4
        a_ = rng.uniform(0.65, 0.95)
        px, py = x, y
        steps = int(ln)
        for t in range(steps):
            f = t / float(steps)
            ang += curl
            px += math.cos(ang)
            py += math.sin(ang)
            cr = root[0] + (tip[0] - root[0]) * f
            cg = root[1] + (tip[1] - root[1]) * f
            cb = root[2] + (tip[2] - root[2]) * f
            ix, iy = int(px), int(py)
            im.blend(ix, iy, cr, cg, cb, a_)
            if wide and f < 0.7:
                im.blend(ix + 1, iy, cr, cg, cb, a_ * 0.8)
    im.save(path)


def gen_grass_macro(path, seed=72, S=256):
    """Large colour patches, stored as sRGB bytes of f/2 so that f = 1 is mid grey: lush, dry and shaded areas."""
    if not _need(path):
        return
    rng = random.Random(seed)
    a, b2, c = TNoise(rng, 4, 4), TNoise(rng, 9, 9), TNoise(rng, 3, 3)
    im = Img(S, S)
    for y in range(S):
        for x in range(S):
            u, v = x / float(S), y / float(S)
            n = 0.6 * a.at(u, v) + 0.4 * b2.at(u, v)
            f = 0.74 + 0.52 * n                        # subtle: two samples multiply, so keep each one gentle
            s = c.at(u, v) - 0.5                       # warm (dry) to cool (lush)
            r = f * (1.0 + 0.24 * s)
            g = f * (1.0 - 0.02 * s)
            bl = f * (1.0 - 0.22 * s)
            im.put(x, y, _enc(r / 2.0), _enc(g / 2.0), _enc(bl / 2.0))
    im.save(path)


def gen_pave(path, seed=73, S=1024):
    """Pale stone pavers, 120 x 60 cm in running bond, 1024 px for 240 cm: per-paver tone, cloud, speckle, a dark
    1.2 cm joint of sand, a faint chamfer. Wraps."""
    if not _need(path):
        return
    rng = random.Random(seed)
    nz, nz2 = TNoise(rng, 8, 8), TNoise(rng, 40, 40)
    tone = {}
    im = Img(S, S)
    JW = 5
    for y in range(S):
        row = y // 256
        off = 256 if row % 2 else 0
        fy = y % 256
        for x in range(S):
            xx = (x + off) % S
            col = xx // 512
            fx = xx % 512
            key = (row, col)
            if key not in tone:
                tone[key] = (rng.uniform(0.93, 1.07), rng.uniform(-5, 5))
            k, warm = tone[key]
            u, v = x / float(S), y / float(S)
            cloud = 0.5 * nz.at(u, v) + 0.5 * nz2.at(u, v)
            sp = rng.random()
            e = min(fx, 511 - fx, fy, 255 - fy)
            if e < JW:
                m = 0.58 + 0.25 * rng.random() + 0.1 * cloud
                im.put(x, y, 150 * m + 8, 142 * m + 6, 128 * m)
                continue
            v_ = k * (0.92 + 0.16 * cloud) * (0.95 + 0.1 * sp)
            if e < JW + 3:
                v_ *= 0.94
            elif fx < JW + 5 or fy < JW + 5:
                v_ *= 1.03
            base = (198 * v_ + warm, 190 * v_ + warm * 0.6, 176 * v_)
            if sp > 0.985:
                base = (base[0] * 0.8, base[1] * 0.8, base[2] * 0.8)
            im.put(x, y, base[0], base[1], base[2])
    im.save(path)


def gen_border(path, seed=74, W=480):
    """Granite setts 20 x 10 cm in running bond, 480 px for 120 cm: grey with salt and pepper flecks, dark joints."""
    if not _need(path):
        return
    rng = random.Random(seed)
    nz = TNoise(rng, 10, 10)
    tone = {}
    im = Img(W, W)
    for y in range(W):
        row = y // 40
        off = 40 if row % 2 else 0
        fy = y % 40
        for x in range(W):
            xx = (x + off) % W
            col = xx // 80
            fx = xx % 80
            if (row, col) not in tone:
                tone[(row, col)] = rng.uniform(0.82, 1.15)
            k = tone[(row, col)]
            e = min(fx, 79 - fx, fy, 39 - fy)
            if e < 3:
                m = 0.45 + 0.2 * rng.random()
                im.put(x, y, 112 * m, 112 * m, 116 * m)
                continue
            fl = rng.random()
            c = k * (0.9 + 0.2 * nz.at(x / float(W), y / float(W)))
            if fl > 0.94:
                c *= 1.35
            elif fl < 0.05:
                c *= 0.62
            if e < 6:
                c *= 0.9
            im.put(x, y, 118 * c, 120 * c, 126 * c)
    im.save(path)


def gen_kerb(path, seed=75, W=400):
    """Pale granite kerbstone, 400 px for 100 cm, joints along the tile edge (one per metre)."""
    if not _need(path):
        return
    rng = random.Random(seed)
    nz = TNoise(rng, 6, 6)
    im = Img(W, W)
    for y in range(W):
        for x in range(W):
            c = 0.9 + 0.2 * nz.at(x / float(W), y / float(W))
            fl = rng.random()
            if fl > 0.95:
                c *= 1.25
            elif fl < 0.05:
                c *= 0.7
            if x < 3 or y < 3:
                c *= 0.5
            im.put(x, y, 172 * c, 172 * c, 168 * c)
    im.save(path)


def gen_bark(path, seed=76, S=256):
    """Cool-grey bark with long vertical furrows, tiles; the trunk meshes carry the UVs. Ridges are a cool grey,
    furrows a darker neutral grey, with a little pale lichen-grey on some ridges."""
    if not _need(path):
        return
    rng = random.Random(seed)
    fur = TNoise(rng, 22, 3)
    det = TNoise(rng, 70, 9)
    pl = TNoise(rng, 7, 2)
    im = Img(S, S)
    for y in range(S):
        for x in range(S):
            u, v = x / float(S), y / float(S)
            r = 1.0 - abs(2.0 * fur.at(u, v) - 1.0)
            val = 0.30 + 0.70 * r ** 1.6
            d = 0.8 + 0.4 * det.at(u, v)
            p = 0.9 + 0.2 * pl.at(u, v)
            k = val * d * p * (0.92 + 0.16 * rng.random())
            w = r ** 2                                  # 1 on the ridges, 0 in the furrows
            li = max(0.0, pl.at(u + 0.31, v + 0.17) - 0.6) * 2.0 * w
            im.put(x, y, (52 + 44 * w + 18 * li) * k, (53 + 44 * w + 20 * li) * k, (55 + 44 * w + 16 * li) * k)
    im.save(path)


def gen_bark_plane(path, seed=78, S=256):
    """London plane bark: older grey bark flaking off in irregular patches (wobbly Voronoi cells) to show fresh
    cream, pale olive and fawn underneath. Cells blend softly into each other; only the freshly exposed patches
    get a faint darker rim. Large soft mottling over it all. Tiles."""
    if not _need(path):
        return
    rng = random.Random(seed)
    wob_u, wob_v, fine, mot = TNoise(rng, 6, 6), TNoise(rng, 6, 6), TNoise(rng, 60, 40), TNoise(rng, 5, 4)
    old = [(128, 125, 116), (116, 112, 104), (138, 134, 124), (106, 103, 96)]
    fresh = [(184, 176, 150), (170, 166, 132), (176, 162, 136)]
    pts = []
    for _ in range(40):
        nw = rng.random() < 0.38
        c = (fresh if nw else old)[rng.randrange(3)]
        pts.append((rng.random(), rng.random(), c, rng.uniform(0.94, 1.06), nw))
    im = Img(S, S)
    for y in range(S):
        for x in range(S):
            u, v = x / float(S), y / float(S)
            su = u + 0.08 * (wob_u.at(u, v) - 0.5)
            sv = v + 0.08 * (wob_v.at(u, v) - 0.5)
            d1 = d2 = 9.0
            p1 = p2 = None
            for pt in pts:
                du = abs(su - pt[0]) % 1.0
                dv = abs(sv - pt[1]) % 1.0
                du, dv = min(du, 1.0 - du), min(dv, 1.0 - dv) * 0.7     # cells a little taller than wide
                dd = du * du + dv * dv
                if dd < d1:
                    d2, p2, d1, p1 = d1, p1, dd, pt
                elif dd < d2:
                    d2, p2 = dd, pt
            edge = math.sqrt(d2) - math.sqrt(d1)
            w = min(1.0, edge / 0.03)
            w = 0.5 + 0.5 * w * w * (3 - 2 * w)
            c = [p1[2][i] * p1[3] * w + p2[2][i] * p2[3] * (1.0 - w) for i in range(3)]
            k = (0.92 + 0.16 * mot.at(u, v)) * (0.96 + 0.06 * fine.at(u, v) + 0.03 * rng.random())
            if (p1[4] or p2[4]) and p1[4] != p2[4] and edge < 0.007:
                k *= 0.82
            im.put(x, y, c[0] * k, c[1] * k, c[2] * k)
    im.save(path)


def gen_leaf(path_col, path_mask, seed=77, S=512):
    """One leaf sprig on a card: a curved main stem with leaf pairs, two side stems, a few extra leaves. Colour has
    per-leaf variation and a lighter midrib; the mask is white on leaves and stems, soft at the edges. Background
    colour is the mean leaf green so mip levels do not get dark fringes."""
    if not (_need(path_col) or _need(path_mask)):
        return
    rng = random.Random(seed)
    col = Img(S, S, (54, 84, 30))
    msk = Img(S, S, (0, 0, 0))

    def leaf(cx, cy, ang, ln, shade):
        wd = ln * rng.uniform(0.42, 0.5)
        ca, sa = math.cos(ang), math.sin(ang)
        base = (rng.uniform(40, 62), rng.uniform(70, 104), rng.uniform(22, 38))
        rad = int(ln * 0.62) + 3
        for py in range(int(cy) - rad, int(cy) + rad + 1):
            for px in range(int(cx) - rad, int(cx) + rad + 1):
                dx, dy = px - cx, py - cy
                u = dx * ca + dy * sa              # along the leaf, 0 at the stem end
                v = -dx * sa + dy * ca
                if u < -1.0 or u > ln + 1.0:
                    continue
                t = max(0.0, min(1.0, u / ln))
                hw = 0.5 * wd * math.sin(math.pi * t) ** 0.8
                cov = max(0.0, min(1.0, (hw - abs(v)) / 1.4 + 0.5))
                if cov <= 0.0:
                    continue
                side = 0.9 + 0.2 * (v / (hw + 1.0)) * 0.5
                k = shade * side * (1.0 + 0.5 * (1.0 if abs(v) < 1.4 else 0.0) * 0.5)
                rr, gg, bb = base[0] * k, base[1] * k, base[2] * k
                if abs(v) < 1.4:
                    rr, gg, bb = rr * 1.5 + 14, gg * 1.35 + 14, bb * 1.3 + 8
                i = ((py % S) * S + (px % S)) * 4
                old = msk.b[i]
                a = cov
                col.blend(px, py, rr, gg, bb, a)
                if cov * 255 > old:
                    msk.b[i] = msk.b[i + 1] = msk.b[i + 2] = int(cov * 255)

    def stem(x0, y0, x1, y1, w):
        n = int(math.hypot(x1 - x0, y1 - y0))
        for s in range(n + 1):
            t = s / float(max(1, n))
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            for ox in range(-w, w + 1):
                for oy in range(-w, w + 1):
                    if ox * ox + oy * oy <= w * w:
                        col.put(int(x) + ox, int(y) + oy, 62, 64, 60)
                        i = (((int(y) + oy) % S) * S + ((int(x) + ox) % S)) * 4
                        msk.b[i] = msk.b[i + 1] = msk.b[i + 2] = 255

    def sprig(x0, y0, ang0, length, pairs, bend):
        x, y, a = x0, y0, ang0
        step = length / float(pairs)
        for k in range(pairs):
            nx, ny = x + math.cos(a) * step, y + math.sin(a) * step
            stem(x, y, nx, ny, 1)
            sz = 66 * (1.0 - 0.28 * k / float(pairs)) * rng.uniform(0.9, 1.15)
            for sgn in (-1, 1):
                leaf(nx, ny, a + sgn * rng.uniform(0.75, 1.1), sz, rng.uniform(0.85, 1.15))
            x, y, a = nx, ny, a + bend
        leaf(x, y, a, 70, rng.uniform(0.9, 1.15))

    sprig(S * 0.5, S * 0.96, -math.pi / 2 + 0.05, S * 0.80, 9, 0.035)
    sprig(S * 0.5 + 6, S * 0.60, -math.pi / 2 - 0.65, S * 0.36, 5, 0.06)
    sprig(S * 0.5 - 4, S * 0.44, -math.pi / 2 + 0.7, S * 0.34, 5, -0.06)
    for _ in range(14):
        leaf(rng.uniform(S * 0.12, S * 0.88), rng.uniform(S * 0.12, S * 0.9), rng.uniform(0, 2 * math.pi),
             rng.uniform(46, 66), rng.uniform(0.75, 1.05))
    col.save(path_col)
    msk.save(path_mask)


# ------------------------------------------------------------------ textures and materials
def import_tex(png, name):
    t = unreal.AssetImportTask()
    t.filename = os.path.join(PNG_DIR, png)
    t.destination_path, t.destination_name = ASSETS, name
    t.automated, t.replace_existing, t.save = True, True, False
    tools.import_asset_tasks([t])
    tex = unreal.load_asset("%s/%s" % (ASSETS, name))
    if tex is None:
        raise RuntimeError("texture import failed: %s" % png)
    tex.set_editor_property("srgb", True)
    return tex


_pos = [0]


def node(m, cls, props=None, **ins):
    _pos[0] += 1
    e = mel.create_material_expression(m, cls, -1400 + (_pos[0] % 12) * 130, (_pos[0] // 12) * 130)
    for k, v in (props or {}).items():
        e.set_editor_property(k, v)
    for pin, v in ins.items():
        p_ = "" if pin in ("Input", "VectorInput") else pin
        if isinstance(v, (int, float)):
            c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
            c.set_editor_property("r", float(v))
            mel.connect_material_expressions(c, "", e, p_)
        elif isinstance(v, tuple):
            mel.connect_material_expressions(v[0], v[1], e, p_)
        else:
            mel.connect_material_expressions(v, "", e, p_)
    return e


def mask(m, src, ch):
    return node(m, unreal.MaterialExpressionComponentMask, {k: (k == ch) for k in "rgba"}, Input=src)


def vparam(m, name, r, g, b):
    e = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -1500, _pos[0] * 20)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", unreal.LinearColor(r, g, b, 1.0))
    _pos[0] += 1
    return e


def sparam(m, name, v):
    e = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -1500, _pos[0] * 20)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", float(v))
    _pos[0] += 1
    return e


def new_material(name):
    m = unreal.load_asset("%s/%s" % (ASSETS, name)) or tools.create_asset(name, ASSETS, unreal.Material,
                                                                          unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s/%s" % (ASSETS, name))
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        L.append("%s: used_with_instanced_static_meshes not set (%s)" % (name, e))
    return m


def new_mic(name, parent, scalars=None, vectors=None, textures=None):
    mi = unreal.load_asset("%s/%s" % (ASSETS, name)) or tools.create_asset(
        name, ASSETS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    if mi is None:
        raise RuntimeError("could not create material instance %s" % name)
    mi.set_editor_property("parent", parent)
    for k, v in (scalars or {}).items():
        mel.set_material_instance_scalar_parameter_value(mi, k, v)
    for k, v in (vectors or {}).items():
        mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(v[0], v[1], v[2], 1.0))
    for k, v in (textures or {}).items():
        mel.set_material_instance_texture_parameter_value(mi, k, v)
    mel.update_material_instance(mi)
    return mi


def plain_material(name, rgb, rough, metal=0.0):
    m = new_material(name)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    mel.recompile_material(m)
    return m


def _const(m, v):
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 300 + _pos[0] * 10)
    _pos[0] += 1
    c.set_editor_property("r", float(v))
    return c


def build_grass_material(fine, macro):
    m = new_material("M_ParkX_Grass")
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    wx, wy = mask(m, wp, "r"), mask(m, wp, "g")
    uv = node(m, unreal.MaterialExpressionAppendVector, A=wx, B=wy)
    rx = node(m, unreal.MaterialExpressionAdd, A=node(m, unreal.MaterialExpressionMultiply, A=wx, B=0.8),
              B=node(m, unreal.MaterialExpressionMultiply, A=wy, B=0.6))
    ry = node(m, unreal.MaterialExpressionAdd, A=node(m, unreal.MaterialExpressionMultiply, A=wx, B=-0.6),
              B=node(m, unreal.MaterialExpressionMultiply, A=wy, B=0.8))
    ruv = node(m, unreal.MaterialExpressionAppendVector, A=rx, B=ry)
    uv_a = node(m, unreal.MaterialExpressionDivide, A=uv, B=250.0)
    uv_b = node(m, unreal.MaterialExpressionAdd, A=node(m, unreal.MaterialExpressionDivide, A=ruv, B=677.0), B=0.37)
    uv_m1 = node(m, unreal.MaterialExpressionDivide, A=uv, B=3700.0)
    uv_m2 = node(m, unreal.MaterialExpressionAdd, A=node(m, unreal.MaterialExpressionDivide, A=ruv, B=1310.0), B=0.5)
    ta = node(m, unreal.MaterialExpressionTextureSample, {"texture": fine}, UVs=uv_a)
    tb = node(m, unreal.MaterialExpressionTextureSample, {"texture": fine}, UVs=uv_b)
    detail = node(m, unreal.MaterialExpressionLinearInterpolate, A=(ta, "RGB"), B=(tb, "RGB"), Alpha=0.5)
    ma = node(m, unreal.MaterialExpressionTextureSample, {"texture": macro}, UVs=uv_m1)
    mb = node(m, unreal.MaterialExpressionTextureSample, {"texture": macro}, UVs=uv_m2)
    macro_f = node(m, unreal.MaterialExpressionMultiply,
                   A=node(m, unreal.MaterialExpressionMultiply, A=(ma, "RGB"), B=2.0),
                   B=node(m, unreal.MaterialExpressionMultiply, A=(mb, "RGB"), B=2.0))
    # faint mowing stripes: Sine's period is 1 (input in turns), so one stripe pair every 520 cm along x
    sine = node(m, unreal.MaterialExpressionSine, Input=node(m, unreal.MaterialExpressionDivide, A=wx, B=520.0))
    stripe = node(m, unreal.MaterialExpressionAdd, A=1.0, B=node(m, unreal.MaterialExpressionMultiply, A=sine, B=0.045))
    col = node(m, unreal.MaterialExpressionMultiply,
               A=node(m, unreal.MaterialExpressionMultiply,
                      A=node(m, unreal.MaterialExpressionMultiply, A=detail, B=macro_f), B=stripe),
               B=vparam(m, "Tint", 1.0, 1.0, 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    try:    # blade sheen at grazing angles: some of the grass colour plus a pale grey-green, so it lifts, not limes
        fr = node(m, unreal.MaterialExpressionFresnel, {"exponent": 3.5})
        sheen = node(m, unreal.MaterialExpressionAdd, A=node(m, unreal.MaterialExpressionMultiply, A=col, B=0.22),
                     B=vparam(m, "Sheen", 0.012, 0.014, 0.010))
        mel.connect_material_property(node(m, unreal.MaterialExpressionMultiply, A=sheen, B=fr), "",
                                      MP.MP_EMISSIVE_COLOR)
    except Exception as e:  # noqa: BLE001
        L.append("grass sheen not built (%s)" % e)
    mel.connect_material_property(sparam(m, "Rough", 0.88), "", MP.MP_ROUGHNESS)
    try:
        mel.connect_material_property(_const(m, 0.4), "", MP.MP_SPECULAR)
    except Exception as e:  # noqa: BLE001
        L.append("grass specular not set (%s)" % e)
    mel.recompile_material(m)
    return m


def build_bark_material(tex, name="M_ParkX_Bark"):
    m = new_material(name)
    props = {}
    try:
        props = {"u_tiling": 2.0, "v_tiling": 1.0}
        uvs = node(m, unreal.MaterialExpressionTextureCoordinate, props)
    except Exception as e:  # noqa: BLE001
        L.append("bark tiling not set (%s)" % e)
        uvs = node(m, unreal.MaterialExpressionTextureCoordinate)
    t = node(m, unreal.MaterialExpressionTextureSample, {"texture": tex}, UVs=uvs)
    mel.connect_material_property(node(m, unreal.MaterialExpressionMultiply, A=(t, "RGB"),
                                       B=vparam(m, "Tint", 1.0, 1.0, 1.0)), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(sparam(m, "Rough", 0.92), "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    return m


def build_leaf_material(tcol, tmask, name="M_ParkX_Leaf", flat=False):
    m = new_material(name)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property("two_sided", True)
    uvs = node(m, unreal.MaterialExpressionTextureCoordinate)
    tc = node(m, unreal.MaterialExpressionTextureSample, {"texture": tcol}, UVs=uvs)
    tm = node(m, unreal.MaterialExpressionTextureSample, {"texture": tmask}, UVs=uvs)
    tint = None
    bright = None
    try:
        rnd = node(m, unreal.MaterialExpressionPerInstanceRandom)
        tint = node(m, unreal.MaterialExpressionLinearInterpolate, A=vparam(m, "TintA", 1.0, 1.0, 1.0),
                    B=vparam(m, "TintB", 1.1, 1.1, 0.8), Alpha=rnd)
        fr = node(m, unreal.MaterialExpressionFrac, Input=node(m, unreal.MaterialExpressionMultiply, A=rnd, B=13.7))
        bright = node(m, unreal.MaterialExpressionAdd, A=0.80, B=node(m, unreal.MaterialExpressionMultiply, A=fr, B=0.42))
    except Exception as e:  # noqa: BLE001
        L.append("leaf per-instance variation not built (%s)" % e)
        tint = vparam(m, "TintA", 1.0, 1.0, 1.0)
    if flat:    # blossom: the tint is the colour, the sprig texture only shades it
        shade = node(m, unreal.MaterialExpressionAdd, A=0.55, B=node(m, unreal.MaterialExpressionMultiply, A=(tc, "G"), B=3.0))
        base = node(m, unreal.MaterialExpressionMultiply, A=shade, B=tint)
    else:
        base = node(m, unreal.MaterialExpressionMultiply, A=(tc, "RGB"), B=tint)
    if bright is not None:
        base = node(m, unreal.MaterialExpressionMultiply, A=base, B=bright)
    mel.connect_material_property(base, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(tm, "R", MP.MP_OPACITY_MASK)
    mel.connect_material_property(_const(m, 0.72), "", MP.MP_ROUGHNESS)
    try:
        m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
        mel.connect_material_property(node(m, unreal.MaterialExpressionMultiply, A=base, B=0.6), "",
                                      MP.MP_SUBSURFACE_COLOR)
    except Exception as e:  # noqa: BLE001
        L.append("two-sided foliage shading not set, default lit used (%s)" % e)
    mel.recompile_material(m)
    return m


# ------------------------------------------------------------------ meshes
def build_mesh(name, verts, uvs, tris, centre_of):
    """A static mesh asset ASSETS/name from raw triangles (recipe of build_mesh in bay_trees_detail.py, plus UVs).
    Every triangle is turned to face away from centre_of(its centroid), so the caller need not care about winding."""
    sm = unreal.load_asset("%s/%s" % (ASSETS, name)) or tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError("could not create mesh %s/%s" % (ASSETS, name))
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(verts))
    d.reserve_new_vertex_instances(len(verts))
    d.reserve_new_triangles(len(tris))
    vi = []
    for (x, y, z), (u, v) in zip(verts, uvs):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in tris:
        pa, pb, pc = verts[a], verts[b], verts[c]
        u = (pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2])
        v = (pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2])
        nrm = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        o = centre_of(cen)
        if nrm[0] * (cen[0] - o[0]) + nrm[1] * (cen[1] - o[1]) + nrm[2] * (cen[2] - o[2]) < 0.0:
            b, c = c, b
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    # one material slot per section/group (stand-in material: the components carry the real ones as
    # overrides). Without slots Map Check warns 'More overridden materials' on every actor using the mesh.
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def taper_data(rings, sides, vrep=1.0):
    """A z-up round bar; rings [(z, radius)] bottom to top, smooth sides, seam vertices doubled for UVs
    (u round the bar 0..1, v along 0..vrep), flat top cap."""
    verts, uvs, tris = [], [], []
    n = len(rings)
    zlo, zhi = rings[0][0], rings[-1][0]
    for (z, r) in rings:
        for j in range(sides + 1):
            a = 2.0 * math.pi * (j % sides) / sides
            verts.append((r * math.cos(a), r * math.sin(a), z))
            uvs.append((j / float(sides), vrep * (z - zlo) / (zhi - zlo)))
    w = sides + 1
    for i in range(n - 1):
        for j in range(sides):
            a, b = i * w + j, i * w + j + 1
            c, e = a + w, b + w
            tris.append((a, b, e))
            tris.append((a, e, c))
    zt, rt = rings[-1]
    base = len(verts)
    verts.append((0.0, 0.0, zt + 0.02 * rt))
    uvs.append((0.5, vrep))
    for j in range(sides):
        a = 2.0 * math.pi * j / sides
        verts.append((rt * math.cos(a), rt * math.sin(a), zt))
        uvs.append((0.5 + 0.5 * math.cos(a), vrep))
    for j in range(sides):
        tris.append((base, base + 1 + j, base + 1 + (j + 1) % sides))
    return verts, uvs, tris


def leaf_cluster_data(seed, cards=18):
    """A ball of crossed leaf cards about 100 cm across: each card 42 cm, random facing, centres in a shell."""
    r_ = random.Random(seed)
    verts, uvs, tris = [], [], []
    for k in range(cards):
        for _ in range(20):
            d = (r_.gauss(0, 1), r_.gauss(0, 1), r_.gauss(0, 1) * 0.85)
            ln = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
            if ln > 1e-3:
                break
        rad = 31.0 * r_.uniform(0.18, 1.0) ** 0.7
        c = (d[0] / ln * rad, d[1] / ln * rad, d[2] / ln * rad)
        n = (r_.gauss(0, 1), r_.gauss(0, 1), r_.gauss(0, 1))
        nl = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2) or 1.0
        n = (n[0] / nl, n[1] / nl, n[2] / nl)
        up = (0.0, 0.0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0)
        t1 = (n[1] * up[2] - n[2] * up[1], n[2] * up[0] - n[0] * up[2], n[0] * up[1] - n[1] * up[0])
        tl = math.sqrt(t1[0] ** 2 + t1[1] ** 2 + t1[2] ** 2) or 1.0
        t1 = (t1[0] / tl, t1[1] / tl, t1[2] / tl)
        t2 = (n[1] * t1[2] - n[2] * t1[1], n[2] * t1[0] - n[0] * t1[2], n[0] * t1[1] - n[1] * t1[0])
        h = 21.0 * r_.uniform(0.92, 1.1)
        corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        quv = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        rot = r_.randrange(4)
        flip = r_.random() < 0.5
        b0 = len(verts)
        for q, (sx, sy) in enumerate(corners):
            verts.append((c[0] + (t1[0] * sx + t2[0] * sy) * h, c[1] + (t1[1] * sx + t2[1] * sy) * h,
                          c[2] + (t1[2] * sx + t2[2] * sy) * h))
            u, v = quv[(q + rot) % 4]
            uvs.append((1.0 - u if flip else u, v))
        tris.append((b0, b0 + 1, b0 + 2))
        tris.append((b0, b0 + 2, b0 + 3))
    return verts, uvs, tris


def slat_data(length, depth, thick, cham):
    """A bench slat: a chamfered rectangle (depth x thick) extruded along y for length, centred on the
    origin. Long edges are eased by cham so close-ups read as a real composite slat, not a sharp box."""
    hd, ht = depth / 2.0, thick / 2.0
    prof = [(-hd + cham, -ht), (hd - cham, -ht), (hd, -ht + cham), (hd, ht - cham),
            (hd - cham, ht), (-hd + cham, ht), (-hd, ht - cham), (-hd, -ht + cham)]
    n = len(prof)
    verts, uvs, tris = [], [], []
    yl = length / 2.0
    for i, (px, pz) in enumerate(prof):
        verts.append((px, -yl, pz))
        uvs.append((0.0, i / float(n)))
        verts.append((px, yl, pz))
        uvs.append((1.0, i / float(n)))
    for i in range(n):
        j = (i + 1) % n
        a, b, c, d = 2 * i, 2 * i + 1, 2 * j, 2 * j + 1
        tris.append((a, c, d))
        tris.append((a, d, b))
    for end in (0, 1):
        base = len(verts)
        verts.append((0.0, -yl if end == 0 else yl, 0.0))
        uvs.append((0.5, 0.5))
        ring = [2 * i + end for i in range(n)]
        for i in range(n):
            j = (i + 1) % n
            if end == 0:
                tris.append((base, ring[j], ring[i]))
            else:
                tris.append((base, ring[i], ring[j]))
    return verts, uvs, tris


def bar_data():
    """A chamfered square steel bar, 100 x 100 cm section, 100 cm tall, centred: bench frames scale it
    down, so the small chamfer reads as an eased steel edge, not a sharp cube corner."""
    c = 8.0
    prof = [(-50 + c, -50), (50 - c, -50), (50, -50 + c), (50, 50 - c),
            (50 - c, 50), (-50 + c, 50), (-50, 50 - c), (-50, -50 + c)]
    n = len(prof)
    verts, uvs, tris = [], [], []
    for i, (px, py) in enumerate(prof):
        verts.append((px, py, -50.0))
        uvs.append((0.0, i / float(n)))
        verts.append((px, py, 50.0))
        uvs.append((1.0, i / float(n)))
    for i in range(n):
        j = (i + 1) % n
        a, b, c2, d = 2 * i, 2 * i + 1, 2 * j, 2 * j + 1
        tris.append((a, b, d))
        tris.append((a, d, c2))
    for end in (0, 1):
        base = len(verts)
        verts.append((0.0, 0.0, -50.0 if end == 0 else 50.0))
        uvs.append((0.5, 0.5))
        ring = [2 * i + end for i in range(n)]
        for i in range(n):
            j = (i + 1) % n
            if end == 0:
                tris.append((base, ring[i], ring[j]))
            else:
                tris.append((base, ring[j], ring[i]))
    return verts, uvs, tris


def make_meshes():
    out = {}
    z_axis = lambda c: (0.0, 0.0, c[2])         # noqa: E731
    origin = lambda c: (0.0, 0.0, 0.0)          # noqa: E731
    rho_trunk, rho_limb = 0.80, 0.62
    specs = (
        ("flare", "SM_ParkX_Flare", lambda: taper_data([(-50.0, 86.0), (-34.0, 62.0), (-8.0, 52.0), (50.0, 50.0)],
                                                         12, 1.0), z_axis),
        ("trunk", "SM_ParkX_Trunk", lambda: taper_data([(-50.0, 50.0), (0.0, 50.0 * (1 + rho_trunk) / 2 * 0.99),
                                                         (50.0, 50.0 * rho_trunk)], 12, 2.0), z_axis),
        ("limb", "SM_ParkX_Limb", lambda: taper_data([(-50.0, 50.0), (0.0, 50.0 * (1 + rho_limb) / 2 * 0.98),
                                                       (50.0, 50.0 * rho_limb)], 8, 1.0), z_axis),
        ("leafA", "SM_ParkX_LeafA", lambda: leaf_cluster_data(11), origin),
        ("leafB", "SM_ParkX_LeafB", lambda: leaf_cluster_data(29), origin),
        ("slat_seat", "SM_ParkX_SlatSeat", lambda: slat_data(180.0, 9.0, 4.0, 0.8), origin),
        ("slat_back", "SM_ParkX_SlatBack", lambda: slat_data(180.0, 3.0, 8.0, 0.7), origin),
        ("bar", "SM_ParkX_Bar", bar_data, origin),
    )
    for key, name, data, centre_of in specs:
        verts, uvs, tris = data()
        out[key] = build_mesh(name, verts, uvs, tris, centre_of)
        L.append("mesh %s: %d triangles" % (name, len(tris)))
    out["rho_trunk"], out["rho_limb"] = rho_trunk, rho_limb
    try:
        sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        sub.add_simple_collisions(out["trunk"], unreal.ScriptingCollisionShapeType.NDOP10_Z)
    except Exception as e:  # noqa: BLE001
        L.append("trunk has no collision (%s)" % e)
    return out


# ------------------------------------------------------------------ layout (grid cells)
def cell_grid():
    xs = sorted(set([X0, X1, SP0, SP1, SP0 + BD, SP1 - BD, PLAZA[0], PLAZA[1]]))
    ys = {Y0, Y1, PLAZA[2], PLAZA[3]}
    for c0, c1 in CROSS:
        ys.update((c0, c1, c0 + BD, c1 - BD))
    ys = sorted(ys)
    kinds = {}
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2.0, (ys[j] + ys[j + 1]) / 2.0
            in_plaza = PLAZA[0] < cx < PLAZA[1] and PLAZA[2] < cy < PLAZA[3]
            in_spine = SP0 < cx < SP1
            cr = [c for c in CROSS if c[0] < cy < c[1]]
            if in_plaza or (in_spine and cr):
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
    """True when (x, y) is within m of a walk or the plaza."""
    if SP0 - m < x < SP1 + m:
        return True
    for c0, c1 in CROSS:
        if c0 - m < y < c1 + m:
            return True
    return PLAZA[0] - m < x < PLAZA[1] + m and PLAZA[2] - m < y < PLAZA[3] + m


def build_paving(bt, mats, xs, ys, kinds):
    # Stone slabs with real thickness: tops exactly at Z_PATH (nothing moves), 5 cm deep, butted edge to edge.
    n = {"pave": 0, "border": 0}
    for (i, j), k in kinds.items():
        if k == "bed":
            continue
        bt.box("pave" if k == "pave" else "border", xs[i], xs[i + 1], ys[j], ys[j + 1], Z_PATH - 5.0, Z_PATH, mats[k])
        n[k] += 1
    return n


def build_kerbs(bt, mats, xs, ys, kinds):
    """Kerb along every side of a bed cell that borders a walk, the plaza or the outside of the park."""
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
    n = 0
    for (yl, side), iv in horiz.items():
        for a, b in merged(iv):
            ya, yb = sorted((yl, yl + side * KW))
            bt.box("kerb_x", a, b, ya, yb, Z_KERB_BOT, Z_KERB_H, mats["kerb"])
            n += 1
    for (xl, side), iv in vert.items():
        for a, b in merged(iv):
            xa, xb = sorted((xl, xl + side * KW))
            bt.box("kerb_y", xa, xb, a, b, Z_KERB_BOT, Z_KERB_H - 0.6, mats["kerb"])
            n += 1
    return n


def build_walk_ends(bt, mats, xs, ys, kinds):
    """A granite threshold across every walk where it meets the park edge. Without it the paving ends in a bare
    edge and a sliver of the grass plane shows under it from outside the park. Top 0.6 cm over the paving."""
    nx, ny = len(xs) - 1, len(ys) - 1
    n = 0
    zt = Z_PATH + 0.6
    for (i, j), k in kinds.items():
        if k == "bed":
            continue
        if j == 0:
            bt.box("walk_end", xs[i], xs[i + 1], ys[0], ys[0] + KW, Z_KERB_BOT, zt, mats["kerb"])
            n += 1
        if j == ny - 1:
            bt.box("walk_end", xs[i], xs[i + 1], ys[-1] - KW, ys[-1], Z_KERB_BOT, zt, mats["kerb"])
            n += 1
        if i == 0:
            bt.box("walk_end", xs[0], xs[0] + KW, ys[j], ys[j + 1], Z_KERB_BOT, zt, mats["kerb"])
            n += 1
        if i == nx - 1:
            bt.box("walk_end", xs[-1] - KW, xs[-1], ys[j], ys[j + 1], Z_KERB_BOT, zt, mats["kerb"])
            n += 1
    return n


# ------------------------------------------------------------------ benches
def bench(bt, mats, meshes, cx, cy, face_yaw):
    """A modern bench: pale-grey composite slats with an eased edge on black steel bar frames, at the same
    centre, facing and sizes as before (seat 44-48 cm, back to 78-79 cm). cx, cy is its centre on the
    ground, face_yaw the direction the sitter looks (degrees). Local x forward, y left."""
    c, s = math.cos(math.radians(face_yaw)), math.sin(math.radians(face_yaw))
    seat, back, bar = meshes["slat_seat"], meshes["slat_back"], meshes["bar"]

    def at(lx, ly, z):
        return (cx + c * lx - s * ly, cy + s * lx + c * ly, z)

    z = Z_PATH
    for k in range(5):                                       # seat slats, 9 cm wide, 1.5 cm gaps
        bt.add("bench_slat", seat, [mats["slat"]],
               xform(*at(-20.0 + k * 10.5, 0.0, z + 46.0), face_yaw))
    for k in range(2):  # back slats (fix 125a: own batch key so they use the back mesh)
        bt.add("bench_slat_back", back, [mats["slat"]],
               xform(*at(-26.0, 0.0, z + 64.0 + k * 11.0), face_yaw))
    for sg in (-1, 1):
        bt.add("bench_frame", bar, [mats["metal"]],
               xform(*at(22.0, sg * 80.0, z + 22.0), face_yaw, 0.04, 0.05, 0.44))      # front leg
        bt.add("bench_frame", bar, [mats["metal"]],
               xform(*at(-26.0, sg * 80.0, z + 39.0), face_yaw, 0.04, 0.05, 0.78))     # rear leg up as back post
        bt.add("bench_frame", bar, [mats["metal"]],
               xform(*at(-2.0, sg * 80.0, z + 42.0), face_yaw, 0.52, 0.04, 0.04))      # seat rail
    bt.add("bench_frame", bar, [mats["metal"]],
           xform(*at(-26.0, 0.0, z + 76.0), face_yaw, 0.035, 1.68, 0.04))              # back rail


# ------------------------------------------------------------------ trees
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
    # root flare and trunk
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
        dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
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


def plan_trees(rng):
    """The planting plan: [(x, y, species, H)] and the log of what each part is."""
    trees = []

    def free(x, y, d):
        return all((x - t[0]) ** 2 + (y - t[1]) ** 2 > d * d for t in trees)

    def ok(x, y, mind=330.0):
        return (X0 + 220 < x < 5150.0 and Y0 + 220 < y < Y1 - 160 and not on_walk(x, y, 240.0) and free(x, y, mind))

    # allee along the spine: planes, 6.5 m apart, 2.5 m outside the kerb on both sides
    yy = Y1 - 250.0
    while yy > Y0 + 250.0:
        for x in (SP0 - KW - 250.0, SP1 + KW + 250.0):
            if ok(x, yy, 400.0):
                trees.append((x + rng.uniform(-18, 18), yy + rng.uniform(-18, 18), "plane", rng.uniform(*SPECIES["plane"]["H"])))
        yy -= 650.0
    n_spine = len(trees)
    # allee along the main cross walk: limes
    c0, c1 = CROSS[1]
    for y in (c1 + KW + 250.0, c0 - KW - 250.0):
        xx = X0 + 250.0
        while xx < X1 - 250.0:
            if ok(xx, y, 400.0):
                trees.append((xx + rng.uniform(-18, 18), y + rng.uniform(-18, 18), "lime", rng.uniform(*SPECIES["lime"]["H"])))
            xx += 650.0
    n_cross = len(trees) - n_spine
    # groups in the eight beds: one tall, some medium, one small ornamental
    ycuts = [(Y1, CROSS[0][1]), (CROSS[0][0], CROSS[1][1]), (CROSS[1][0], CROSS[2][1]), (CROSS[2][0], Y0)]
    xcuts = [(X0, SP0), (SP1, X1)]
    groups = 0
    for xa, xb in xcuts:
        for ya, yb in ycuts:
            best = None
            for _t in range(40):
                gx = rng.uniform(xa + 800, xb - 800)
                gy = rng.uniform(min(ya, yb) + 520, max(ya, yb) - 520)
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
                    if ok(px, py, 330.0) and (X0 + 300 < px < 5100):
                        trees.append((px, py, kk, H))
                        placed += 1
                        break
            groups += 1
    n_group = len(trees) - n_spine - n_cross
    return trees, (n_spine, n_cross, n_group, groups)


def shrub_row(bt, mats, meshes, rng, trees):
    """Continuous low clipped hedges along the inside of both spine kerbs, broken at the cross walks and the plaza.
    Each run wanders a little in height (about 50 to 62 cm) and depth (about 46 to 58 cm) along its length. A dark
    core, built in 1 m pieces that follow those sizes, sits well inside; leaf clumps cover its top, both long faces
    (two tiers) and both ends, so no smooth core face shows. Returns the number of leaf clumps."""
    runs = [(Y1 - KW, CROSS[0][1] + KW), (CROSS[0][0] - KW, PLAZA[3] + KW), (PLAZA[2] - KW, CROSS[2][1] + KW),
            (CROSS[2][0] - KW, Y0 + KW)]
    n = [0]
    z0 = Z_GRASS

    def clump(x, y, z, s_, sz_, tilt_axis=None):
        if not keep_clear(x, y, "shrub"):   # fix_kp_out_park: never plant into the River Walk dig
            return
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
                if keep_clear((xa + xb) / 2.0, (y + y2) / 2.0, "shrub"):   # fix_kp_out_park: keep-out skip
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
                        s_ = rng.uniform(0.40, 0.50)
                        clump(x_at(ww * f), ye + sg * 10.0, z0 + hh * zt, s_ * 0.9, s_ * 0.6)
    return n[0]


# ------------------------------------------------------------------ the existing actors this job changes
def hide_lawn(acts):
    a = acts.get("bay_lawn")
    if a is None:
        L.append("bay_lawn: not found (already gone?)")
        return
    done = []
    for name, fn in (("hidden in game", lambda: a.set_actor_hidden_in_game(True)),
                     ("hidden in editor", lambda: a.set_is_temporarily_hidden_in_editor(True)),
                     ("component invisible", lambda: a.static_mesh_component.set_visibility(False))):
        try:
            fn()
            done.append(name)
        except Exception as e:  # noqa: BLE001
            L.append("bay_lawn: %s failed (%s)" % (name, e))
    L.append("HID bay_lawn (not destroyed): " + ", ".join(done))


def prune_street_trees():
    """Take the instances of the treex_* parts that belong to trees standing inside the old lawn rect out of those
    actors (in place). Every part is given to the trunk nearest to it in plan."""
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    tr = acts.get("treex_trunk")
    if tr is None:
        L.append("treex_trunk not found: no street trees to take out of the lawn (job 5 not run, or already gone)")
        return
    rect = (-3000.0, 5600.0, -12400.0, -3900.0)

    def comp_of(a):
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            return c
        return None
    tcomp = comp_of(tr)
    trunks = []
    for i in range(tcomp.get_instance_count()):
        t = tcomp.get_instance_transform(i, True)
        trunks.append((t.translation.x, t.translation.y))
    gone = [(x, y) for (x, y) in trunks if rect[0] <= x <= rect[1] and rect[2] <= y <= rect[3]]
    if not gone:
        L.append("treex: no street trees inside the lawn rect (already pruned)")
        return
    gone_set = set(gone)
    total_removed = 0
    per = []
    for lab in sorted(acts):
        if not lab.startswith("treex_"):
            continue
        a = acts[lab]
        c = comp_of(a)
        if c is None:
            continue
        n = c.get_instance_count()
        keep = []
        removed = 0
        for i in range(n):
            t = c.get_instance_transform(i, True)
            px, py = t.translation.x, t.translation.y
            nearest = min(trunks, key=lambda q: (q[0] - px) ** 2 + (q[1] - py) ** 2)
            if nearest in gone_set:
                removed += 1
            else:
                keep.append(t)
        if removed:
            c.clear_instances()
            if keep:
                c.add_instances(keep, False, True)
            per.append("%s -%d (kept %d)" % (lab, removed, len(keep)))
            total_removed += removed
    L.append("REMOVED %d street trees (%d instances) from treex_* parts, inside x %d..%d y %d..%d: %s"
             % (len(gone), total_removed, rect[0], rect[1], rect[2], rect[3], "; ".join(per)))


# ------------------------------------------------------------------ run
def run():
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    own = sorted(lab for lab in acts if lab.startswith(P))
    for lab in own:
        eas.destroy_actor(acts[lab])
    L.append("destroyed %d own parkx_ actors" % len(own))

    parent = unreal.load_asset(SURFACE_PARENT)
    if parent is None:
        raise RuntimeError("missing %s (run tower_city_bay.py first)" % SURFACE_PARENT)

    # textures
    gen_grass_fine(os.path.join(PNG_DIR, "grass_fine_v3.png"))
    gen_grass_macro(os.path.join(PNG_DIR, "grass_macro_v3.png"))
    gen_pave(os.path.join(PNG_DIR, "pave_v1.png"))
    gen_border(os.path.join(PNG_DIR, "border_v1.png"))
    gen_kerb(os.path.join(PNG_DIR, "kerb_v1.png"))
    gen_bark(os.path.join(PNG_DIR, "bark_v2.png"))
    gen_bark_plane(os.path.join(PNG_DIR, "bark_plane_v1.png"))
    gen_leaf(os.path.join(PNG_DIR, "leaf_col_v1.png"), os.path.join(PNG_DIR, "leaf_mask_v1.png"))
    tex = {k: import_tex(f, n) for k, f, n in (
        ("grass", "grass_fine_v3.png", "T_ParkX_GrassFine"), ("macro", "grass_macro_v3.png", "T_ParkX_GrassMacro"),
        ("pave", "pave_v1.png", "T_ParkX_Pave"), ("border", "border_v1.png", "T_ParkX_Border"),
        ("kerb", "kerb_v1.png", "T_ParkX_Kerb"), ("bark", "bark_v2.png", "T_ParkX_Bark"),
        ("bark_plane", "bark_plane_v1.png", "T_ParkX_BarkPlane"),
        ("leaf", "leaf_col_v1.png", "T_ParkX_LeafColour"), ("mask", "leaf_mask_v1.png", "T_ParkX_LeafMask"))}
    L.append("textures: " + ",".join(sorted(tex)))

    # materials
    mats = {}
    grass_master = build_grass_material(tex["grass"], tex["macro"])
    # albedo averages about sRGB (64, 84, 39): a natural mid green that lights to roughly (85, 120, 50)
    mats["grass"] = new_mic("MI_ParkX_Grass", grass_master, {"Rough": 0.9}, {"Tint": (1.0, 1.04, 0.97),
                                                                             "Sheen": (0.012, 0.014, 0.010)})
    mats["pave"] = new_mic("MI_ParkX_Pave", parent, {"TileSize": 240.0, "Rough": 0.55}, {"Tint": (1.0, 1.0, 1.0)}, {"Tex": tex["pave"]})
    mats["border"] = new_mic("MI_ParkX_Border", parent, {"TileSize": 120.0, "Rough": 0.6}, {"Tint": (1.0, 1.0, 1.0)}, {"Tex": tex["border"]})
    mats["kerb"] = new_mic("MI_ParkX_Kerb", parent, {"TileSize": 100.0, "Rough": 0.6}, {"Tint": (1.0, 1.0, 1.0)}, {"Tex": tex["kerb"]})
    gravel = unreal.load_asset("/Game/Bay/Textures/T_Bay_Gravel")
    mats["mulch"] = new_mic("MI_ParkX_Mulch", parent, {"TileSize": 90.0, "Rough": 0.95}, {"Tint": (0.20, 0.21, 0.23)},
                            {"Tex": gravel if gravel is not None else tex["kerb"]})
    # photoreal pass: pale-grey composite slats (no brown timber). MI_ParkX_BenchWood stays unused in Content.
    mats["slat"] = plain_material("M_ParkX_BenchSlat", (0.52, 0.53, 0.55), 0.55, 0.05)
    mats["metal"] = plain_material("M_ParkX_BlackMetal", (0.012, 0.012, 0.013), 0.42, 0.8)
    bark_master = build_bark_material(tex["bark"])
    # cool-grey bark (lime, ornamentals), darker grey for oak and the flowering trees, mottled grey-cream for plane
    mats["bark"] = new_mic("MI_ParkX_Bark", bark_master, {"Rough": 0.92}, {"Tint": (1.02, 0.99, 0.96)})
    mats["bark_dark"] = new_mic("MI_ParkX_BarkDark", bark_master, {"Rough": 0.95}, {"Tint": (0.78, 0.76, 0.74)})
    plane_master = build_bark_material(tex["bark_plane"], "M_ParkX_BarkPlane")
    mats["bark_plane"] = new_mic("MI_ParkX_BarkPlane", plane_master, {"Rough": 0.85}, {"Tint": (0.95, 0.95, 0.95)})
    leaf_master = build_leaf_material(tex["leaf"], tex["mask"])
    bloom_master = build_leaf_material(tex["leaf"], tex["mask"], "M_ParkX_Bloom", True)
    for key, ta, tb in (("plane", (0.95, 1.05, 0.85), (1.15, 1.2, 0.8)), ("lime", (1.12, 1.18, 0.7), (1.35, 1.35, 0.78)),
                        ("oak", (0.72, 0.86, 0.72), (0.92, 1.0, 0.78)), ("orn", (1.05, 1.0, 0.8), (1.5, 1.15, 0.7)),
                        ("shrub_a", (0.7, 0.88, 0.68), (0.88, 1.02, 0.76)), ("shrub_c", (0.82, 0.98, 0.72), (0.98, 1.1, 0.8))):
        mats["leaf_" + key] = new_mic("MI_ParkX_Leaf_" + key, leaf_master, None, {"TintA": ta, "TintB": tb})
    for key, ta, tb in (("bloomp", (0.80, 0.42, 0.52), (0.95, 0.60, 0.68)), ("bloomw", (0.86, 0.84, 0.80), (0.98, 0.96, 0.92))):
        mats["leaf_" + key] = new_mic("MI_ParkX_Leaf_" + key, bloom_master, None, {"TintA": ta, "TintB": tb})
    mats["hedge_core"] = plain_material("M_ParkX_HedgeCore", (0.012, 0.026, 0.008), 0.95)   # deep shadow inside
    L.append("photoreal pass: benches from SM_ParkX_SlatSeat/SlatBack/Bar (no engine cubes) in M_ParkX_BenchSlat "
             "pale grey; paving/borders 5 cm slabs; bark/stem/mulch browns removed; kerb ring evened")
    L.append("materials in %s: M_ParkX_Grass/Bark/BarkPlane/Leaf/Bloom/BlackMetal/HedgeCore/BenchSlat and the MI_ParkX_* instances"
             % ASSETS)
    meshes = make_meshes()

    # the two existing things this job changes
    hide_lawn(acts)
    prune_street_trees()

    bt = Batch()
    # grass
    bt.rect("grass", X0, GX1, Y0, Y1, Z_GRASS, mats["grass"])
    L.append("grass plane x %d..%d y %d..%d at z %.1f" % (X0, GX1, Y0, Y1, Z_GRASS))
    # walks, plaza, borders, kerbs
    xs, ys, kinds = cell_grid()
    n = build_paving(bt, mats, xs, ys, kinds)
    nk = build_kerbs(bt, mats, xs, ys, kinds)
    nk += build_walk_ends(bt, mats, xs, ys, kinds)
    L.append("paving cells: %d pave, %d border; %d kerb pieces; %d x %d grid" % (n["pave"], n["border"], nk, len(xs) - 1, len(ys) - 1))
    # plaza tree pit
    pit_n = 26
    rr = PIT_R + 9.0
    # Butt joints with no overlap: flat-ended boxes on a curve overlap at the inner edge when they are a full
    # chord long, so each segment is sized to the inner-edge butt length 2*(rr-halfwidth)*tan(pi/n) (width is
    # 18 cm, halfwidth 9). Neighbours meet edge to edge; no two share a face.
    chord = 2.0 * (rr - 9.0) * math.tan(math.pi / pit_n)
    ztop = Z_KERB_H + 1.5     # photoreal pass: one even top (the old ring alternated +/-0.5, a castellation)
    for i in range(pit_n):
        a = 2.0 * math.pi * i / pit_n
        bt.add("kerb_ring", CUBE, [mats["kerb"]],
               xform(PC[0] + math.cos(a) * rr, PC[1] + math.sin(a) * rr, (Z_KERB_BOT + ztop) / 2.0,
                     math.degrees(a) + 90.0, chord / 100.0, 0.18, (ztop - Z_KERB_BOT) / 100.0))
    L.append("kerb ring: uniform top z %.1f; 26 segments at inner-edge butt length %.2f cm (fix 125b: no overlap)" % (ztop, chord))
    bt.disc("pit_grass", PC[0], PC[1], Z_PIT, 1.2, PIT_R - 8.0, mats["grass"])
    # benches
    nb = 0
    ymid = [(Y1 + CROSS[0][1]) / 2.0, (CROSS[0][0] + CROSS[1][1]) / 2.0, (CROSS[1][0] + CROSS[2][1]) / 2.0, (CROSS[2][0] + Y0) / 2.0]
    for y in ymid:
        bench(bt, mats, meshes, SP0 + BD + 35.0, y, 0.0)
        bench(bt, mats, meshes, SP1 - BD - 35.0, y, 180.0)
        nb += 2
    for xb in (-1500.0, 3600.0):
        c0, c1 = CROSS[1]
        bench(bt, mats, meshes, xb, c1 - BD - 35.0, -90.0)
        bench(bt, mats, meshes, xb, c0 + BD + 35.0, 90.0)
        nb += 2
    for k, (c0, c1) in ((0, CROSS[0]), (2, CROSS[2])):
        xb = -1600.0 if k == 0 else 3900.0
        bench(bt, mats, meshes, xb, c1 - BD - 35.0, -90.0)
        bench(bt, mats, meshes, xb + 300.0 if k == 0 else xb - 300.0, c0 + BD + 35.0, 90.0)
        nb += 2
    for a in (0, 90, 180, 270):
        bench(bt, mats, meshes, PC[0] + math.cos(math.radians(a)) * 430.0, PC[1] + math.sin(math.radians(a)) * 430.0, a + 180.0)
        nb += 1
    L.append("benches: %d" % nb)

    # trees (fix_kp_out_park: skip every planting point inside the River Walk keep-out)
    rng = random.Random(9)
    plan, (n_spine, n_cross, n_group, ng) = plan_trees(rng)
    ncl = 0
    kinds_n = {}
    built = [0, 0, 0]   # spine allee, cross-walk allee, groups: actually built (plan counts stay in n_spine etc.)
    for idx, (x, y, kk, H) in enumerate(plan):
        if not keep_clear(x, y, "tree"):
            continue
        ncl += build_tree(bt, mats, meshes, x, y, Z_GRASS, rng, SPECIES[kk], H)
        kinds_n[kk] = kinds_n.get(kk, 0) + 1
        built[0 if idx < n_spine else (1 if idx < n_spine + n_cross else 2)] += 1
    pit_built = 0
    if keep_clear(PC[0], PC[1], "tree"):
        ncl += build_tree(bt, mats, meshes, PC[0], PC[1], Z_PIT, rng, SPECIES["oak"], 1500.0, pit=False)
        pit_built = 1
    L.append("trees: built %d spine + %d cross + %d groups + %d plaza specimen (plan %d/%d/%d in %d groups); %s; %d leaf clusters"
             % (built[0], built[1], built[2], pit_built, n_spine, n_cross, n_group, ng, kinds_n, ncl))
    ns = shrub_row(bt, mats, meshes, rng, plan)
    L.append("hedge leaf clumps along the spine kerbs: %d" % ns)
    L.append("River Walk keep-out (RWK.rw_keepout): skipped %d trees and %d hedge/shrub pieces inside the dig"
             % (KEEP["tree"], KEEP["shrub"]))

    ka, ni, counts = bt.flush()
    L.append("%d instances in %d actors: %s" % (ni, ka, ", ".join(counts)))
    bad = sorted(a.get_actor_label() for a in touched if not a.get_actor_label().startswith(P))
    if bad:
        raise RuntimeError("labels without the %s prefix: %s" % (P, ",".join(bad)))
    L.append("made %d actors" % len(touched))


try:
    run()
except Exception as e:  # noqa: BLE001
    L.append("FAILED: %s %s" % (e, traceback.format_exc()[-1800:]))
unreal.log("MCPOUTPARK " + " | ".join(L))
try:
    with open(os.path.splitext(__file__)[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
