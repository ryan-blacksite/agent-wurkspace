"""93. city_buses_r (prefix busx_, folder City/Buses).

SWARM.md job 93, word for word: "Bus routes across every district: stops with glass shelters, buses
at stops and on the road". Needs 34 (out_roads), 35-39 (the outskirts districts).

What it builds and where: bus service for the five ring-1 outskirts districts (Uptown/north, the
Strip/south, the Arts/west, Northwest, the neighborhoods/southwest). Downtown keeps the shelters job 27
built (furnx_) and the buses job 28 brings (vehx_): this script stays off the downtown grid entirely so
it never doubles those stops. One L-shaped route per district, on job 34's streets: an avenue stretch
plus a cross-street stretch through the district's middle, buses running both directions (driving on the
right as street_traffic.py does: +y is to the right of +x):

    N1 UPTOWN    avenue x -19330..-16330, y 25500..58500 + cross y 34500..37500, x -55330..-7330
    S1 STRIP     avenue x -19330..-16330, y -70500..-37500 + cross y -49500..-46500, x -55330..-7330
    W1 ARTS      avenue x -67330..-64330, y -34500..22500 + cross y 10500..13500, x -91330..-55330
    NW1 TERRACE  avenue x -67330..-64330, y 25500..58500 + cross y 46500..49500, x -91330..-55330
    SW1 GROVE    avenue x -67330..-64330, y -70500..-37500 + cross y -61500..-58500, x -91330..-55330

At each stop (about every 260 m, staggered per side, mid-block): a glass shelter on the sidewalk (black
steel posts, clear glass back and end panels, white roof with a lit LED line, a bench, a BUS STOP blade
sign and a route board), and a 12 m city bus pulled in at the kerb with its front door at the shelter.
Moving buses run the kerb lane of every stretch in both directions. The bus is job 28's photoreal 12 m
low-floor bus (same raw-triangle lofted mesh, white/silver paint, glazed doors on the kerb side, lit
destination box, roof pod), rebuilt here as SM_Busx_Bus_* in /Game/City/Buses so this script needs no
other job to have run; wheels are street_traffic.py's SM_Traf_Tyre_std / SM_Traf_Rim_std.

Rules kept: additions only (destroys only busx_* on start); every shelter and bus is checked with
city_clear.Clearance and claimed; nothing on crossings, junctions, kerbs or buildings; outskirts roads
follow the terrain, so every stop and bus stands on clear.ground() at its own wheels/posts, pitches to
the grade, and is skipped past a 5 % stop grade; steep or missing ground is skipped and logged.

Run in the live editor:
    py "Scripts/city_buses_r.py"
Log: city_buses_r.txt next to this script.
"""

import math
import os
import random
import sys
import traceback

import unreal

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import city_clear
import city_plan as CP
import outskirts_plan as OP

PREFIX = "busx_"
FOLDER = "City/Buses"
ASSETS = "/Game/City/Buses"
TRAF = "/Game/City/Traffic/"
FURNP = "/Game/City/Furniture/"
CUBE = "/Engine/BasicShapes/Cube"

LOG_LINES = []


def log(msg):
    print(msg)
    LOG_LINES.append(str(msg))


rng = random.Random(93013)

PARTS = {}            # ISM key -> [Transform]
TQ = []               # queued TextRender actors: (label, text, x, y, z, yaw, size, color)
COUNTS = {"shelter": 0, "stop_bus": 0, "moving": 0, "skipped": 0, "grade": 0, "noground": 0}
CLEAR = None

# ------------------------------------------------------------------ street section (out_roads.py builds the same
# 30 m section as city_grid.py: kerb faces +-1000 off the axis, 5 m sidewalks outside them)
HALF = 1000.0             # axis to kerb face
LANE = 562.5              # moving buses run in the kerb-side lane
STOP_C = HALF - 150.0     # a bus at a stop: 1.5 m off the kerb face
SHELTER_C = 1180.0        # shelter centre off the axis (sidewalk runs 1000..1500)
SHELTER_LEN = 480.0       # shelter length along the street
SHELTER_DEP = 200.0       # shelter depth across the street
SHELTER_H = 285.0         # shelter top (roof + LED)
STOP_STEP = 2600.0        # stop spacing along a stretch
MOVE_STEP = 7500.0        # moving-bus spacing along a stretch
JPAD_STOP = 1000.0        # stop/bus ends keep this clear of a junction rect
JPAD_MOVE = 820.0         # moving bus ends keep this clear of a junction rect
GRADE_STOP = 0.05         # stops are skipped past this grade
GRADE_MOVE = 0.08         # moving buses are skipped past this grade

ROUTES = [
    {"name": "N1", "label": "N1 - UPTOWN",
     "ave": (-19330.0, -16330.0, 25500.0, 58500.0), "cross": (-55330.0, -7330.0, 34500.0, 37500.0)},
    {"name": "S1", "label": "S1 - STRIP",
     "ave": (-19330.0, -16330.0, -70500.0, -37500.0), "cross": (-55330.0, -7330.0, -49500.0, -46500.0)},
    {"name": "W1", "label": "W1 - ARTS",
     "ave": (-67330.0, -64330.0, -34500.0, 22500.0), "cross": (-91330.0, -55330.0, 10500.0, 13500.0)},
    {"name": "NW1", "label": "NW1 - TERRACE",
     "ave": (-67330.0, -64330.0, 25500.0, 58500.0), "cross": (-91330.0, -55330.0, 46500.0, 49500.0)},
    {"name": "SW1", "label": "SW1 - GROVE",
     "ave": (-67330.0, -64330.0, -70500.0, -37500.0), "cross": (-91330.0, -55330.0, -61500.0, -58500.0)},
]

BUS_PAINT = [("white", 4.0), ("silver", 1.0)]


def wchoice(r, table):
    tot = sum(w for _, w in table)
    t = r.random() * tot
    for name, w in table:
        t -= w
        if t <= 0.0:
            return name
    return table[-1][0]


# ------------------------------------------------------------------ small helpers
def xform(x, y, z, yaw=0.0, sx=1.0, sy=1.0, sz=1.0, pitch=0.0, roll=0.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def put(key, v, lx, ly, lz, sx=1.0, sy=1.0, sz=1.0, pitch=0.0, roll=0.0, yaw=0.0):
    c, s = math.cos(math.radians(v["yaw"])), math.sin(math.radians(v["yaw"]))
    gp = v.get("grade", 0.0)        # the road grade along the bus: parts shear so the nose follows it
    PARTS.setdefault(key, []).append(
        unreal.Transform(unreal.Vector(v["x"] + c * lx - s * ly, v["y"] + s * lx + c * ly,
                                       v["z"] + lz + lx * gp),
                         unreal.Rotator(roll=roll, pitch=pitch + v.get("pitch", 0.0), yaw=v["yaw"] + yaw),
                         unreal.Vector(sx, sy, sz)))


def put_box(key, v, lx, ly, lz, L_, W_, H_, pitch=0.0, roll=0.0):
    put(key, v, lx, ly, lz, L_ / 100.0, W_ / 100.0, H_ / 100.0, pitch=pitch, roll=roll)


def queue_text(label, s, x, y, z, yaw, size, color):
    TQ.append((label, s, x, y, z, yaw, size, color))


# ------------------------------------------------------------------ raw-triangle meshes (the bus builder of
# city_vehicles.py, copied: same photoreal 12 m bus, new SM_Busx_* assets)
def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(u, v):
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def _dot(u, v):
    return u[0] * v[0] + u[1] * v[1] + u[2] * v[2]


def _norm(u):
    ln = math.sqrt(_dot(u, u))
    return (u[0] / ln, u[1] / ln, u[2] / ln)


class Mesh:
    """Triangles in vehicle-local cm (x forward, y right, z up from the ground), each tagged with the material
    it takes and wound so that its right-handed normal points out of the solid."""

    def __init__(self):
        self.v = []
        self.t = []

    def vert(self, p):
        self.v.append((float(p[0]), float(p[1]), float(p[2])))
        return len(self.v) - 1

    def tri(self, a, b, c, tag, inside):
        pa, pb, pc = self.v[a], self.v[b], self.v[c]
        n = _cross(_sub(pb, pa), _sub(pc, pa))
        if _dot(n, n) < 1e-10:
            return
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        if _dot(n, _sub(cen, inside)) < 0.0:
            b, c = c, b
        self.t.append((a, b, c, tag))

    def split(self):
        out = {}
        for a, b, c, tag in self.t:
            vs, ts, remap = out.setdefault(tag, ([], [], {}))
            ids = []
            for i in (a, b, c):
                if i not in remap:
                    remap[i] = len(vs)
                    vs.append(self.v[i])
                ids.append(remap[i])
            ts.append(tuple(ids))
        return {tag: (vs, ts) for tag, (vs, ts, _) in out.items()}


def ring(hw, zb, zt, rb, rt, flank, topy, n):
    rb, rt = max(rb, 0.5), max(rt, 0.5)
    lo, hi = zb + rb, zt - rt
    m = len(flank)
    right, lab = [], []
    for i in range(n + 1):
        a = -math.pi / 2.0 + (math.pi / 2.0) * i / n
        right.append((hw - rb + rb * math.cos(a), zb + rb + rb * math.sin(a)))
        lab.append(("b", i))
    for k, z in enumerate(sorted(flank)):
        right.append((hw, min(max(z, lo + 0.3 * (k + 1)), hi - 0.3 * (m - k))))
        lab.append(("f", k))
    for i in range(n + 1):
        a = (math.pi / 2.0) * i / n
        right.append((hw - rt + rt * math.cos(a), zt - rt + rt * math.sin(a)))
        lab.append(("t", i))
    for k, t in enumerate(sorted(topy, reverse=True)):
        right.append((max(min(t, hw - rt - 0.3 * (k + 1)), 0.3 * (len(topy) - k)), zt))
        lab.append(("y", k))
    left = [(-y, z) for (y, z) in reversed(right)]
    return right + left, lab + list(reversed(lab))


def _edge_kind(p, q, pz, qz, fz):
    if p[0] == "b" and q[0] == "b":
        return ("bflat" if p == q == ("b", 0) else "barc"), -1
    if p[0] == "t" and q[0] == "t":
        return ("tflat" if p == q else "tarc"), -1
    if p[0] in "ty" and q[0] in "ty":
        return "tflat", -1
    zlo = min(pz, qz)
    return "flank", sum(1 for z in fz if z <= zlo + 1e-6)


def _zipper(mesh, A, B, tag_of, inside):
    common = set(round(y, 4) for y, _ in A[1:-1]) & set(round(y, 4) for y, _ in B[1:-1])
    ca = [0] + [i for i, (y, _) in enumerate(A) if 0 < i < len(A) - 1 and round(y, 4) in common] + [len(A) - 1]
    cb = [0] + [i for i, (y, _) in enumerate(B) if 0 < i < len(B) - 1 and round(y, 4) in common] + [len(B) - 1]
    for (a0, a1), (b0, b1) in zip(zip(ca, ca[1:]), zip(cb, cb[1:])):
        a, b = A[a0:a1 + 1], B[b0:b1 + 1]

        def par(row):
            w = row[-1][0] - row[0][0]
            return [((y - row[0][0]) / w if abs(w) > 1e-9 else i / max(1, len(row) - 1)) for i, (y, _) in
                    enumerate(row)]
        ta, tb = par(a), par(b)
        i = j = 0
        while i < len(a) - 1 or j < len(b) - 1:
            if j >= len(b) - 1 or (i < len(a) - 1 and ta[i + 1] <= tb[j + 1]):
                tri = (a[i][1], a[i + 1][1], b[j][1])
                i += 1
            else:
                tri = (a[i][1], b[j + 1][1], b[j][1])
                j += 1
            pts = [mesh.v[v] for v in tri]
            mesh.tri(tri[0], tri[1], tri[2], tag_of(sum(p[1] for p in pts) / 3.0, sum(p[2] for p in pts) / 3.0),
                     inside)


def loft(mesh, st, tagf, n=4, flank=(), topy=(), cap0=None, cap1=None, capy=(), crease=(), yc=0.0):
    fz = sorted(flank)
    rings = [ring(s[1], s[2], s[3], s[4], s[5], fz, topy, n) for s in st]
    npt = len(rings[0][0])
    lab = rings[0][1]
    ids = []
    for i, s in enumerate(st):
        a = [mesh.vert((s[0], yc + y, z)) for (y, z) in rings[i][0]]
        b = [mesh.vert((s[0], yc + y, z)) for (y, z) in rings[i][0]] if i in crease else a
        ids.append((a, b))
    for i in range(len(st) - 1):
        A, B = ids[i][1], ids[i + 1][0]
        zc = (st[i][2] + st[i][3] + st[i + 1][2] + st[i + 1][3]) / 4.0
        for j in range(npt):
            j2 = (j + 1) % npt
            pa, pb = rings[i][0][j], rings[i][0][j2]
            kind, band = _edge_kind(lab[j], lab[j2], pa[1], pb[1], fz)
            q = [mesh.v[A[j]], mesh.v[A[j2]], mesh.v[B[j2]], mesh.v[B[j]]]
            xm, ym, zm = (sum(p[0] for p in q) / 4.0, sum(p[1] for p in q) / 4.0, sum(p[2] for p in q) / 4.0)
            tag = tagf(kind, band, xm, ym - yc, zm)
            inside = (xm, yc, zc)
            mesh.tri(A[j], A[j2], B[j2], tag, inside)
            mesh.tri(A[j], B[j2], B[j], tag, inside)
    for end, cap in ((0, cap0), (len(st) - 1, cap1)):
        if cap is None:
            continue
        s = st[end]
        sgn = -1.0 if end == 0 else 1.0
        pts = rings[end][0]
        half = len(pts) // 2
        rows = [i for i in range(half) if lab[i][0] != "y"]
        tops = sorted(set(round(abs(pts[i][0]), 4) for i in range(half) if lab[i][0] == "y"))
        cut = sorted(set(round(c, 4) for c in capy))
        inside = (s[0] - sgn * 5.0, yc, (s[2] + s[3]) / 2.0)
        tag_of = cap if callable(cap) else (lambda y, z, c=cap: c)
        prev = None
        for r_i, i in enumerate(rows):
            y, z = pts[i]
            if r_i == 0:
                ys = []
            elif r_i == len(rows) - 1:
                ys = [t for t in tops if t < y - 0.05]
            else:
                ys = [c for c in cut if c < y - 0.5]
            row = [(-y, mesh.vert((s[0], yc - y, z)))]
            row += [(-c, mesh.vert((s[0], yc - c, z))) for c in reversed(ys)]
            row += [(c, mesh.vert((s[0], yc + c, z))) for c in ys]
            row.append((y, mesh.vert((s[0], yc + y, z))))
            if prev is not None:
                _zipper(mesh, prev, row, lambda yy, zz: tag_of(yy - yc, zz), inside)
            prev = row
    return mesh


def rbox(mesh, x0, x1, y0, y1, z0, z1, r, tag, n=2):
    r = min(r, (y1 - y0) / 2.0 - 0.1, (z1 - z0) / 2.0 - 0.1)
    hw = (y1 - y0) / 2.0
    st = [(x0, hw, z0, z1, r, r), (x1, hw, z0, z1, r, r)]
    return loft(mesh, st, lambda *a: tag, n=n, cap0=tag, cap1=tag, yc=(y0 + y1) / 2.0)


def tube(mesh, pts, r, tag, n=10, ru=None, ref=(0.0, 1.0, 0.0), caps=True):
    rs = r if isinstance(r, (list, tuple)) else [r] * len(pts)
    m = len(pts)
    tans = []
    for i in range(m):
        a, b = pts[max(0, i - 1)], pts[min(m - 1, i + 1)]
        tans.append(_norm(_sub(b, a)))
    u = _cross(tans[0], _cross(ref, tans[0]))
    if _dot(u, u) < 1e-8:
        u = _cross(tans[0], _cross((0.0, 0.0, 1.0), tans[0]))
    u = _norm(u)
    rings_ = []
    for i in range(m):
        t = tans[i]
        u = _norm(_sub(u, tuple(_dot(u, t) * c for c in t)))
        v = _cross(t, u)
        ra, rv = (ru if ru is not None else rs[i]), rs[i]
        rings_.append([mesh.vert((pts[i][0] + ra * math.cos(2 * math.pi * k / n) * u[0] + rv * math.sin(
            2 * math.pi * k / n) * v[0], pts[i][1] + ra * math.cos(2 * math.pi * k / n) * u[1] + rv * math.sin(
            2 * math.pi * k / n) * v[1], pts[i][2] + ra * math.cos(2 * math.pi * k / n) * u[2] + rv * math.sin(
            2 * math.pi * k / n) * v[2])) for k in range(n)])
    for i in range(m - 1):
        mid = tuple((pts[i][c] + pts[i + 1][c]) / 2.0 for c in range(3))
        for k in range(n):
            k2 = (k + 1) % n
            a, b, c_, d = rings_[i][k], rings_[i][k2], rings_[i + 1][k2], rings_[i + 1][k]
            mesh.tri(a, b, c_, tag, mid)
            mesh.tri(a, c_, d, tag, mid)
    if caps:
        for i, sgn in ((0, 1.0), (m - 1, -1.0)):
            ctr = mesh.vert(pts[i])
            ins = tuple(pts[i][c] + sgn * tans[i][c] for c in range(3))
            ring_ = [mesh.vert(mesh.v[v]) for v in rings_[i]]
            for k in range(n):
                mesh.tri(ctr, ring_[k], ring_[(k + 1) % n], tag, ins)
    return mesh


def _area2(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2.0


def earclip(poly):
    def cr(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def inside(p, a, b, c):
        return cr(a, b, p) > 1e-9 and cr(b, c, p) > 1e-9 and cr(c, a, p) > 1e-9
    idx = list(range(len(poly)))
    out = []
    while len(idx) > 3:
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = poly[i0], poly[i1], poly[i2]
            if cr(a, b, c) <= 1e-9:
                continue
            if any(inside(poly[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            out.append((i0, i1, i2))
            idx.pop(k)
            break
        else:
            raise RuntimeError("ear clipping found no ear")
    out.append(tuple(idx))
    return out


def skirt_poly(x0, x1, z0, z1, arches, n=14):
    pts = [(x0, z0)]
    for (ax, az, ra) in sorted(arches):
        dx = math.sqrt(ra * ra - (z0 - az) ** 2)
        a0 = math.degrees(math.atan2(z0 - az, -dx))
        a1 = math.degrees(math.atan2(z0 - az, dx))
        a0 = a0 + 360.0 if a0 < 0 else a0
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            pts.append((ax + ra * math.cos(a), az + ra * math.sin(a)))
    pts += [(x1, z0), (x1, z1), (x0, z1)]
    if _area2(pts) < 0.0:
        pts.reverse()
    return pts


def prism(mesh, poly, y0, y1, tag_y1, tag_y0, tag_wall):
    tris = earclip(poly)
    ym = (y0 + y1) / 2.0
    for yy, tag in ((y1, tag_y1), (y0, tag_y0)):
        vid = [mesh.vert((x, yy, z)) for (x, z) in poly]
        for a, b, c in tris:
            p = [poly[a], poly[b], poly[c]]
            mesh.tri(vid[a], vid[b], vid[c], tag, (sum(q[0] for q in p) / 3.0, ym, sum(q[1] for q in p) / 3.0))
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        dx, dz = q[0] - p[0], q[1] - p[1]
        ln = math.hypot(dx, dz)
        ins = ((p[0] + q[0]) / 2.0 - dz / ln * 0.5, ym, (p[1] + q[1]) / 2.0 + dx / ln * 0.5)
        a, b = mesh.vert((p[0], y0, p[1])), mesh.vert((q[0], y0, q[1]))
        c, d = mesh.vert((q[0], y1, q[1])), mesh.vert((p[0], y1, p[1]))
        tag = tag_wall(p, q)
        mesh.tri(a, b, c, tag, ins)
        mesh.tri(a, c, d, tag, ins)
    return mesh


def _in(v, lo, hi):
    return lo < v < hi


def two_tone(z_split):
    def tag(kind, band, x, y, z):
        if kind in ("bflat", "barc") or (kind == "flank" and band == 0):
            return "trim"
        return "paint"
    return tag


# ------------------------------------------------------------------ the 12 m low-floor city bus (job 28's bus)
BUS = {"hw": 127.5, "axf": 320.0, "axr": -265.0, "wr": 48.0, "tw": 32.0, "arch": 56.0, "zs": 28.0, "zb": 108.0}
BUS_DOORS = ((452.0, 572.0), (-40.0, 80.0))       # glazed double doors on the kerb side (+y)
FRONT_DOOR_C = (BUS_DOORS[0][0] + BUS_DOORS[0][1]) / 2.0


def bus_mesh():
    m = Mesh()
    hw, zb = BUS["hw"], BUS["zb"]
    xs = {-600.0: 116.0, -598.0: 121.0, -594.0: 125.0, -586.0: 127.3, -576.0: hw, 576.0: hw, 586.0: 127.3,
          592.0: 125.0, 597.0: 120.5, 600.0: 112.0}
    for d0, d1 in BUS_DOORS:
        for x in (d0 - 3.0, d0, (d0 + d1) / 2.0 - 1.0, (d0 + d1) / 2.0 + 1.0, d1, d1 + 3.0):
            xs.setdefault(x, hw)
    st = [(x, xs[x], zb, 300.0, 3.0, 22.0 if abs(x) > 590.0 else 20.0) for x in sorted(xs)]
    flank = (120.0, 262.0, 265.0)

    def door(x, y):
        if y <= 0.0:
            return None
        for d0, d1 in BUS_DOORS:
            mid = (d0 + d1) / 2.0
            if _in(x, d0 - 3.0, d0) or _in(x, d1, d1 + 3.0) or _in(x, mid - 1.0, mid + 1.0):
                return "trim"
            if _in(x, d0, d1):
                return "glass"
        return None

    def side(kind, band, x, y, z):
        if kind in ("bflat", "barc"):
            return "trim"
        if kind == "flank":
            if band <= 1:
                d = door(x, y)
                if d is not None:
                    return d
            if band == 1 and _in(x, -560.0, 601.0):
                return "glass"
            if band == 2 and _in(x, -560.0, 601.0):
                return "trim"
        return "paint"

    def front(y, z):
        return "glass" if _in(z, 120.0, 262.0) else ("trim" if _in(z, 262.0, 265.0) else "paint")
    loft(m, st, side, n=4, flank=flank, cap0="paint", cap1=front, crease={0, len(st) - 1})
    cuts = sorted({-586.0, 586.0} | {x for d0, d1 in BUS_DOORS for x in (d0 - 3.0, d0, (d0 + d1) / 2.0 - 1.0,
                                                                          (d0 + d1) / 2.0 + 1.0, d1, d1 + 3.0)})
    arches = [(BUS["axf"], BUS["wr"], BUS["arch"]), (BUS["axr"], BUS["wr"], BUS["arch"])]
    for s in (-1.0, 1.0):
        for x0, x1 in zip(cuts, cuts[1:]):
            arc = [a for a in arches if x0 < a[0] - a[2] and a[0] + a[2] < x1]
            poly = skirt_poly(x0, x1, BUS["zs"], zb, arc)
            out = door((x0 + x1) / 2.0, s) or "paint"
            prism(m, poly, s * 106.0, s * (hw - 1.0), out, "trim", lambda p, q: "trim")
    rbox(m, -592.0, 592.0, -106.0, 106.0, BUS["zs"], zb, 1.0, "trim")
    for s in (-1.0, 1.0):
        stops = [(-586.0, BUS["axr"] - BUS["arch"] - 6.0), (BUS["axr"] + BUS["arch"] + 6.0, BUS["axf"] - BUS["arch"] - 6.0),
                 (BUS["axf"] + BUS["arch"] + 6.0, 584.0)]
        if s > 0:
            for d0, d1 in BUS_DOORS:
                stops = [p for a, b in stops for p in ((a, min(b, d0 - 6.0)), (max(a, d1 + 6.0), b)) if p[1] - p[0] > 20.0]
        for a, b in stops:
            rbox(m, a, b, min(s * (hw - 1.5), s * (hw + 0.8)), max(s * (hw - 1.5), s * (hw + 0.8)), 40.0, 54.0, 1.0,
                 "skirt")
    loft(m, [(584.0, 127.5, 24.0, 110.0, 6.0, 6.0), (600.0, 124.0, 24.0, 110.0, 6.0, 6.0),
             (604.0, 119.0, 25.0, 109.0, 6.0, 6.0), (606.0, 112.0, 26.0, 108.0, 6.0, 6.0)], two_tone(62.0), n=2,
         flank=(62.0,), cap0="trim", cap1=lambda y, z: "trim" if z < 62.0 else "paint")
    loft(m, [(-606.0, 112.0, 26.0, 108.0, 6.0, 6.0), (-604.0, 119.0, 25.0, 109.0, 6.0, 6.0),
             (-600.0, 124.0, 24.0, 110.0, 6.0, 6.0), (-584.0, 127.5, 24.0, 110.0, 6.0, 6.0)], two_tone(60.0), n=2,
         flank=(60.0,), cap0=lambda y, z: "trim" if z < 60.0 else "paint", cap1="trim")
    rbox(m, 599.0, 601.0, -76.0, 76.0, 266.0, 294.0, 3.0, "trim")
    rbox(m, 599.0, 601.8, -70.0, 70.0, 270.0, 290.0, 2.0, "lens")
    rbox(m, -601.0, -599.5, -92.0, 92.0, 205.0, 262.0, 8.0, "glass")
    rbox(m, -601.0, -599.6, -80.0, 80.0, 122.0, 190.0, 4.0, "trim")
    for s in (-1.0, 1.0):
        rbox(m, 605.0, 607.5, min(s * 78.0, s * 104.0), max(s * 78.0, s * 104.0), 84.0, 100.0, 5.0, "head")
        rbox(m, -601.5, -599.4, min(s * 96.0, s * 111.0), max(s * 96.0, s * 111.0), 116.0, 186.0, 3.0, "tail")
        tube(m, [(596.0, s * 100.0, 270.0), (612.0, s * 122.0, 268.0), (618.0, s * 132.0, 254.0)], 1.8, "trim", n=8)
        rbox(m, 612.0, 624.0, min(s * 124.0, s * 140.0), max(s * 124.0, s * 140.0), 206.0, 252.0, 4.0, "trim")
    loft(m, [(-122.0, 70.0, 299.0, 324.0, 4.0, 10.0), (-112.0, 80.0, 299.0, 327.0, 4.0, 12.0),
             (252.0, 80.0, 299.0, 327.0, 4.0, 12.0), (262.0, 70.0, 299.0, 324.0, 4.0, 10.0)], lambda *a: "paint",
         n=3, cap0="paint", cap1="paint")
    return m


# ------------------------------------------------------------------ Unreal assets
def save_mesh(name, verts, tris):
    path = "%s/SM_Busx_%s" % (ASSETS, name)
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        sm = tools.create_asset("SM_Busx_" + name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError("could not create mesh " + path)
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
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in tris:
        d.create_triangle(pg, [vi[a], vi[c], vi[b]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    for _ in range(max(sm.get_num_sections(0), 1) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


MESHES = {}          # ISM key -> (mesh asset, material, casts shadow)
MATS = {}


def load_assets():
    missing = []

    def need(path):
        a = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if a is None:
            missing.append(path)
        return a

    for n in ("white", "silver", "graphite"):
        MATS["paint_" + n] = need(TRAF + "M_Traf_Paint_" + n)
    for key, name in (("glass", "Glass"), ("trim", "Trim"), ("head", "Head"), ("tail", "Tail"),
                      ("lens", "Lens"), ("tyre", "Tyre"), ("rim_std", "Rim_std"), ("chrome", "Chrome"),
                      ("plate", "Plate")):
        MATS[key] = need(TRAF + "M_Traf_" + name)
    for key, name in (("sglass", "Glass"), ("sblack", "Black"), ("swhite", "White"), ("bench", "Bench"),
                      ("metal", "Metal"), ("conc", "Concrete")):
        MATS[key] = need(FURNP + "M_Furn_" + name)
    MESHES["tyre"] = (need(TRAF + "SM_Traf_Tyre_std"), MATS["tyre"], True)
    MESHES["rim"] = (need(TRAF + "SM_Traf_Rim_std"), MATS["rim_std"], False)
    MESHES["cube"] = (need(CUBE), None, True)   # placeholder material, set per key below
    if missing:
        raise RuntimeError("reused Traffic/Furniture assets are missing from unreal/Content: "
                           + ", ".join(missing[:12]))
    # the bus body: one mesh per material tag
    tag_mat = {"paint": None, "skirt": "paint_graphite", "glass": "glass", "trim": "trim", "head": "head",
               "tail": "tail", "lens": "lens"}
    made = []
    for tag, (vs, ts) in sorted(bus_mesh().split().items()):
        sm = save_mesh("Bus_" + tag, vs, ts)
        made.append("SM_Busx_Bus_%s (%d tris)" % (tag, len(ts)))
        if tag == "paint":
            for n in ("white", "silver"):
                MESHES["bus_paint_" + n] = (sm, MATS["paint_" + n], True)
        else:
            MESHES["bus_" + tag] = (sm, MATS[tag_mat[tag]], tag not in ("head", "tail", "lens"))
    mats = {"posts": "sblack", "roof": "swhite", "beam": "sblack", "glass": "sglass", "led": "lens",
            "bench": "bench", "sign": "swhite", "post": "metal"}
    for key, mat in mats.items():
        mesh, _, shadow = MESHES["cube"]
        MESHES["sh_" + key] = (mesh, MATS[mat], shadow if key in ("posts", "beam", "bench", "post") else False)
    MESHES["sh_plate"] = (MESHES["cube"][0], MATS["plate"], False)
    log("meshes made in %s: %s" % (ASSETS, ", ".join(made)))


def spawn_isms():
    so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for key in sorted(PARTS):
        mesh, mat, shadow = MESHES[key]
        a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
        a.set_actor_label(PREFIX + key)
        a.set_folder_path(FOLDER)
        root = so.k2_gather_subobject_data_for_instance(a)[0]
        res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                   new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
        handle = res[0] if isinstance(res, tuple) else res
        comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
        comp.set_static_mesh(mesh)
        comp.set_material(0, mat)
        if not shadow:
            comp.set_editor_property("cast_shadow", False)
        a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
        comp.set_mobility(unreal.ComponentMobility.STATIC)
        comp.add_instances(list(PARTS[key]), False, True)


# ------------------------------------------------------------------ assembling a bus (job 28's assembly)
def wheel(v, lx, ly, wr, tw):
    put_box("tyre", v, lx, ly, wr, 2.0 * wr, tw, 2.0 * wr)
    put_box("rim", v, lx, ly, wr, 2.0 * wr, tw, 2.0 * wr)


def build_bus(v):
    put("bus_paint_" + v["paint"], v, 0.0, 0.0, 0.0)
    for tag in ("skirt", "glass", "trim", "head", "tail", "lens"):
        put("bus_" + tag, v, 0.0, 0.0, 0.0)
    for lx in (BUS["axf"], BUS["axr"]):
        for s in (-1.0, 1.0):
            wheel(v, lx, s * (BUS["hw"] + 1.0 - BUS["tw"] / 2.0), BUS["wr"], BUS["tw"])
    put_box("sh_plate", v, 606.6, 0.0, 50.0, 1.2, 52.0, 11.0)
    put_box("sh_plate", v, -606.6, 0.0, 52.0, 1.2, 52.0, 11.0)


# ------------------------------------------------------------------ the route geometry (all streets are axis-aligned)
def stretches(route):
    """Carriageway stretches for a route: its avenue (axis y) and its cross street (axis x), each clipped by
    the junctions at its ends, with the junction rects along it."""
    aves = list(CP.AVENUES) + OP.NEW_AVENUES
    crs = list(CP.CROSS_STREETS) + OP.NEW_CROSS_STREETS
    out = []
    for axis, rect in (("y", route["ave"]), ("x", route["cross"])):
        x0, x1, y0, y1 = rect
        c = (x0 + x1) / 2.0 if axis == "y" else (y0 + y1) / 2.0
        s0, s1 = (y0, y1) if axis == "y" else (x0, x1)
        juncs = []
        for r in (crs if axis == "y" else aves):
            q0, q1, q2, q3 = r
            if axis == "y":
                if q0 <= x0 and q1 >= x1 and q3 > s0 and q2 < s1:
                    juncs.append((max(q2, s0), min(q3, s1)))
            else:
                if q2 <= y0 and q3 >= y1 and q1 > s0 and q0 < s1:
                    juncs.append((max(q0, s0), min(q1, s1)))
        # the carried avenues coincide with the downtown ones in plan: one entry per junction
        seen = set()
        uniq = []
        for j in sorted(juncs):
            k = (round(j[0]), round(j[1]))
            if k not in seen:
                seen.add(k)
                uniq.append(j)
        out.append({"route": route, "axis": axis, "c": c, "s0": s0, "s1": s1, "juncs": uniq})
    return out


def heading(seg, d):
    """yaw and the side (sign of the off-axis offset) of traffic going d (+1 up s, -1 down) on seg, driving on
    the right: eastbound keeps the +y half, northbound the -x half."""
    if seg["axis"] == "x":
        return (0.0 if d > 0 else 180.0), (1.0 if d > 0 else -1.0)
    return (90.0 if d > 0 else 270.0), (-1.0 if d > 0 else 1.0)


def at(seg, s, off):
    return (s, seg["c"] + off) if seg["axis"] == "x" else (seg["c"] + off, s)


def clear_of_juncs(seg, a, b, pad):
    lo, hi = min(a, b), max(a, b)
    for j0, j1 in seg["juncs"]:
        if lo < j1 + pad and j0 - pad < hi:
            return False
    return True


def rect_of(x, y, hx, hy):
    return (x - hx, x + hx, y - hy, y + hy)


# ------------------------------------------------------------------ ground and grade on the outskirts streets
def bus_spot(x, y, yaw, what, grade_max):
    """Road height, pitch and grade for a bus centred at x, y: reads the ground at both axles and the centre
    (the outskirts roads follow the terrain). None when the ground is missing, split, or too steep."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    pts = [(x + c * lx, y + s * lx) for lx in (BUS["axf"], 0.0, BUS["axr"])]
    zs = [CLEAR.ground(px, py) for px, py in pts]
    if any(z is None for z in zs):
        COUNTS["noground"] += 1
        log("skip %s: no road under it" % what)
        return None
    if max(zs) - min(zs) > 60.0:
        COUNTS["grade"] += 1
        log("skip %s: ground split (%.0f..%.0f)" % (what, min(zs), max(zs)))
        return None
    run = BUS["axf"] - BUS["axr"]
    grade = (zs[0] - zs[2]) / run
    if abs(grade) > grade_max:
        COUNTS["grade"] += 1
        log("skip %s: grade %.1f %% too steep" % (what, grade * 100.0))
        return None
    return (sum(zs) / len(zs), math.degrees(math.atan(grade)), grade)


# ------------------------------------------------------------------ shelters and buses
def build_shelter(seg, s, off, d, route_label):
    """A glass shelter on the sidewalk at along-street s, off-axis off, serving travel direction d.
    Local frame: a runs along the street, b across it (toward the road on the kerb side). One ISM box per
    part, all heights de-overlapped so no two faces are coplanar. Returns its centre s, or None."""
    x, y = at(seg, s, off)
    along_y = seg["axis"] == "y"
    hx, hy = (SHELTER_DEP / 2.0, SHELTER_LEN / 2.0) if along_y else (SHELTER_LEN / 2.0, SHELTER_DEP / 2.0)
    corners = [(x - hx, y - hy), (x + hx, y - hy), (x - hx, y + hy), (x + hx, y + hy)]
    zs = [CLEAR.ground(px, py) for px, py in corners]
    if any(z is None for z in zs):
        COUNTS["noground"] += 1
        log("skip shelter %s at (%.0f, %.0f): no sidewalk under it" % (route_label, x, y))
        return None
    if max(zs) - min(zs) > 20.0:
        COUNTS["grade"] += 1
        log("skip shelter %s at (%.0f, %.0f): sidewalk split (%.0f..%.0f)"
            % (route_label, x, y, min(zs), max(zs)))
        return None
    z = min(zs)
    x0, x1, y0, y1 = rect_of(x, y, hx + 30.0, hy + 30.0)
    what = "shelter %s at (%.0f, %.0f)" % (route_label, x, y)
    if not CLEAR.is_clear(x0, x1, y0, y1, z, z + SHELTER_H, what=what):
        COUNTS["skipped"] += 1
        return None

    def w(a, b):
        """local (along, across) to world."""
        return (x + b, y + a) if along_y else (x + a, y + b)

    def dims(la, lb):
        """a part la long (along) by lb wide (across): world sx, sy."""
        return (lb, la) if along_y else (la, lb)

    v = {"x": x, "y": y, "z": z, "yaw": 0.0}
    la = SHELTER_LEN / 2.0 - 30.0
    lb = SHELTER_DEP / 2.0 - 12.0
    # posts stand 10 cm into the ground so none floats on a camber
    for a in (-la, la):
        for b in (-lb, lb):
            px, py = w(a, b)
            put_box("sh_posts", {"x": px, "y": py, "z": z, "yaw": 0.0}, 0.0, 0.0, 130.0, 8.0, 8.0, 280.0)
    # back glass on the back side only (the road side stays open for boarding), wind glass
    # on the upstream end
    b_back = lb if off > 0 else -lb
    px, py = w(0.0, b_back)
    sx, sy = dims(SHELTER_LEN - 40.0, 1.2)
    put_box("sh_glass", {"x": px, "y": py, "z": z, "yaw": 0.0}, 0.0, 0.0, 140.0, sx, sy, 230.0)
    px, py = w(-d * la, 0.0)
    sx, sy = dims(1.2, SHELTER_DEP - 24.0)
    put_box("sh_glass", {"x": px, "y": py, "z": z, "yaw": 0.0}, 0.0, 0.0, 140.0, sx, sy, 230.0)
    # roof, beam and LED line hang under it with gaps, never coplanar
    sx, sy = dims(SHELTER_LEN + 20.0, SHELTER_DEP + 20.0)
    put_box("sh_roof", v, 0.0, 0.0, 279.0, sx, sy, 10.0)
    sx, sy = dims(SHELTER_LEN - 20.0, 10.0)
    put_box("sh_beam", v, 0.0, 0.0, 269.0, sx, sy, 8.0)
    sx, sy = dims(SHELTER_LEN - 20.0, 2.0)
    put_box("sh_led", v, 0.0, 0.0, 264.0, sx, sy, 1.6)
    # bench on the back side: three seat slats on two shared steel legs, a back slat on uprights
    kb = (lb - 28.0) if off > 0 else (-lb + 28.0)   # back side, away from the road
    for i in range(3):
        o = -18.0 + i * 18.0
        px, py = w(o, kb)
        sx, sy = dims(120.0, 12.0)
        put_box("sh_bench", {"x": px, "y": py, "z": z, "yaw": 0.0}, 0.0, 0.0, 46.0, sx, sy, 4.0)
    for e in (-50.0, 50.0):
        px, py = w(e, kb)
        put_box("sh_posts", {"x": px, "y": py, "z": z, "yaw": 0.0}, 0.0, 0.0, 23.0, 5.0, 5.0, 46.0)
        bx, by = w(e, kb + (20.0 if off > 0 else -20.0))
        put_box("sh_posts", {"x": bx, "y": by, "z": z, "yaw": 0.0}, 0.0, 0.0, 60.0, 4.0, 4.0, 36.0)
    px, py = w(0.0, kb + (24.0 if off > 0 else -24.0))
    sx, sy = dims(120.0, 4.0)
    put_box("sh_bench", {"x": px, "y": py, "z": z, "yaw": 0.0}, 0.0, 0.0, 78.0, sx, sy, 22.0)
    # sign post at the kerb-side downstream corner: BUS STOP blade on top, a white route board
    # on the post facing the road
    sb = (lb - 6.0) if off < 0 else -(lb - 6.0)
    px, py = w(la + 40.0, sb)
    put_box("sh_post", {"x": px, "y": py, "z": z, "yaw": 0.0}, 0.0, 0.0, 145.0, 6.0, 6.0, 310.0)
    sx, sy = dims(90.0, 4.0)
    put_box("sh_sign", {"x": px, "y": py, "z": z, "yaw": 0.0}, 0.0, 0.0, 283.0, sx, sy, 30.0)
    sx, sy = dims(96.0, 1.2)
    put_box("sh_sign", {"x": px, "y": py, "z": z, "yaw": 0.0}, 0.0, 0.0, 232.0, sx, sy, 26.0)
    ink = unreal.LinearColor(0.02, 0.022, 0.025, 1.0)
    tag = COUNTS["shelter"]
    if along_y:
        # the blade is 90 long but only 4 thick: its broad faces look across the street
        # (+-x), so the text stands 1 cm in front of each face (blade half-thickness 2.0)
        queue_text("stop_a_%d" % tag, "BUS STOP", px + 3.0, py, z + 283.0, 0.0, 16.0, ink)
        queue_text("stop_b_%d" % tag, "BUS STOP", px - 3.0, py, z + 283.0, 180.0, 16.0, ink)
        queue_text("route_a_%d" % tag, route_label, px - 1.6, py, z + 232.0, 180.0, 10.0, ink)
        queue_text("route_b_%d" % tag, route_label, px + 1.6, py, z + 232.0, 0.0, 10.0, ink)
    else:
        # cross-street blade: 90 long in x, 4 thick in y; broad faces look +-y
        queue_text("stop_a_%d" % tag, "BUS STOP", px, py + 3.0, z + 283.0, 90.0, 16.0, ink)
        queue_text("stop_b_%d" % tag, "BUS STOP", px, py - 3.0, z + 283.0, -90.0, 16.0, ink)
        queue_text("route_a_%d" % tag, route_label, px, py - 1.6, z + 232.0, -90.0, 10.0, ink)
        queue_text("route_b_%d" % tag, route_label, px, py + 1.6, z + 232.0, 90.0, 10.0, ink)
    CLEAR.claim(x0, x1, y0, y1, z, z + SHELTER_H)
    COUNTS["shelter"] += 1
    return s


def place_bus(x, y, yaw, pitch, grade, z, role, what, margin=20.0, quiet=False):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    fx, rx, hw = 625.0, 607.0, 141.0
    corners = [(x + c * lx - s * ly, y + s * lx + c * ly) for lx, ly in ((fx, hw), (fx, -hw), (-rx, -hw), (-rx, hw))]
    x0 = min(p[0] for p in corners)
    x1 = max(p[0] for p in corners)
    y0 = min(p[1] for p in corners)
    y1 = max(p[1] for p in corners)
    if not CLEAR.is_clear(x0, x1, y0, y1, z + 4.0, z + 370.0, margin=margin, what="" if quiet else what):
        if not quiet:
            COUNTS["skipped"] += 1
        return False
    v = {"x": x, "y": y, "z": z, "yaw": yaw, "pitch": pitch, "grade": grade,
         "paint": wchoice(rng, BUS_PAINT)}
    build_bus(v)
    CLEAR.claim(x0, x1, y0, y1, z, z + 370.0)
    COUNTS[role] += 1
    return True


SLIDES = (0.0, 150.0, -150.0, 300.0, -300.0, 450.0, -450.0, 600.0, -600.0)


def build_stops(seg):
    route = seg["route"]
    for d in (1.0, -1.0):
        yaw, side = heading(seg, d)
        off_bus = side * STOP_C
        off_sh = side * SHELTER_C
        stagger = 1300.0 if d < 0 else 0.0
        s = seg["s0"] + JPAD_STOP + 700.0 + stagger + rng.uniform(0.0, 400.0)
        while s < seg["s1"] - JPAD_STOP - 700.0:
            s_hold = s
            s += STOP_STEP + rng.uniform(-300.0, 300.0)
            # the stopped bus (front door at the shelter) must fit clear of the junctions
            if not clear_of_juncs(seg, s_hold - d * (FRONT_DOOR_C + 607.0), s_hold - d * (FRONT_DOOR_C - 625.0),
                                  JPAD_STOP):
                continue
            if not clear_of_juncs(seg, s_hold - SHELTER_LEN / 2.0, s_hold + SHELTER_LEN / 2.0, 200.0):
                continue
            got = None
            for slide in SLIDES:
                ss = s_hold + d * slide
                if not clear_of_juncs(seg, ss - SHELTER_LEN / 2.0, ss + SHELTER_LEN / 2.0, 200.0):
                    continue
                got = build_shelter(seg, ss, off_sh, d, route["label"])
                if got is not None:
                    break
            if got is None:
                continue
            # the bus: front door at the shelter, sliding along when a parked car holds the kerb.
            # Every slide is rechecked with clear_of_juncs: the shelter above may have slid up to
            # 600 cm from the pre-checked s_hold, so the bus footprint is tested at its final spot.
            xb, yb = at(seg, got - d * FRONT_DOOR_C, off_bus)
            what = "bus at %s stop (%.0f, %.0f)" % (route["name"], xb, yb)
            placed = False
            for k, slide in enumerate(SLIDES):
                sc = got - d * FRONT_DOOR_C + d * slide
                if not clear_of_juncs(seg, sc - d * 607.0, sc + d * 625.0, JPAD_STOP):
                    continue
                xc, yc = at(seg, sc, off_bus)
                spot = bus_spot(xc, yc, yaw, what, GRADE_STOP)
                if spot is None:
                    continue
                z, pitch, grade = spot
                if place_bus(xc, yc, yaw, pitch, grade, z, "stop_bus", what, quiet=k < len(SLIDES) - 1):
                    placed = True
                    break
            if not placed:
                COUNTS["skipped"] += 1
                log("skip %s: no room at the kerb" % what)


def build_movers(seg):
    route = seg["route"]
    for d in (1.0, -1.0):
        yaw, side = heading(seg, d)
        off = side * LANE
        s = seg["s0"] + JPAD_MOVE + 625.0 + rng.uniform(0.0, 900.0)
        while s < seg["s1"] - JPAD_MOVE - 625.0:
            s_hold = s
            s += MOVE_STEP + rng.uniform(-900.0, 900.0)
            if not clear_of_juncs(seg, s_hold - 625.0, s_hold + 607.0, JPAD_MOVE):
                continue
            x, y = at(seg, s_hold + rng.uniform(-15.0, 15.0), off + rng.uniform(-15.0, 15.0))
            what = "moving bus %s at (%.0f, %.0f)" % (route["name"], x, y)
            spot = bus_spot(x, y, yaw, what, GRADE_MOVE)
            if spot is None:
                continue
            z, pitch, grade = spot
            place_bus(x, y, yaw, pitch, grade, z, "moving", what, quiet=True)


def spawn_texts():
    ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    n = 0
    for label, s, x, y, z, yaw, size, color in TQ:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        a.set_actor_label(PREFIX + label)
        a.set_folder_path(FOLDER)
        c = a.text_render
        for prop, val in (("text", s), ("world_size", float(size)), ("text_render_color", color),
                          ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                          ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)):
            try:
                c.set_editor_property(prop, val)
            except Exception:
                if prop == "text":
                    try:
                        c.set_text(s)
                    except Exception:
                        log("  note: %s: text not set" % label)
        n += 1
    log("spawned %d text actors (BUS STOP blades and route boards)" % n)


def main():
    log("city_buses_r: start (prefix %s, folder %s)" % (PREFIX, FOLDER))
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    removed = 0
    for a in list(eas.get_all_level_actors()):
        if a.get_actor_label().startswith(PREFIX):
            try:
                eas.destroy_actor(a)
                removed += 1
            except Exception as ex:
                log("destroy failed for %s: %s" % (a.get_actor_label(), ex))
    log("city_buses_r: removed %d actors with prefix %s" % (removed, PREFIX))

    global CLEAR
    CLEAR = city_clear.Clearance(own_prefix=PREFIX, log=log)

    load_assets()
    for route in ROUTES:
        for seg in stretches(route):
            log("route %s %s stretch: centre %.0f, s %.0f..%.0f, %d junctions"
                % (route["name"], seg["axis"], seg["c"], seg["s0"], seg["s1"], len(seg["juncs"])))
            build_stops(seg)
    for route in ROUTES:
        for seg in stretches(route):
            build_movers(seg)
    spawn_isms()
    spawn_texts()
    n_inst = sum(len(v) for v in PARTS.values())
    log("city_buses_r: done: %d part actors, %d instances, counts %s"
        % (len(PARTS), n_inst, dict(COUNTS)))


try:
    main()
except Exception:
    log("city_buses_r ERROR:\n" + traceback.format_exc())
finally:
    txt = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
    with open(txt, "w") as fh:
        fh.write("\n".join(LOG_LINES) + "\n")
    print("city_buses_r: log wrote %s" % txt)
