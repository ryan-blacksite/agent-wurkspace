"""Job 76 kit89_planter: the round oak planter with its tree bed (floor8-stairs-view.png).
Run: bpyenv/bin/python build_planter.py <out_dir>
Round tub of bent-oak panels with V joints, a wide segmented oak cap with a rounded nosing, a recessed
shadow-gap plinth, soil with clods and bark bits, and a ground-cover bed of real-leaf plants (ferns,
spiky rosettes, small round-leaf plants, mounded creeping cover, strands trailing over the rim).
The tree is left out: the centre is kept clear for a library tree's trunk."""
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import f89kit as K
from mathutils import Vector, Matrix, Quaternion

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))

RO = 1.30            # outer face radius of the wall panels
H = 0.45             # top of cap
CAP_T = 0.035
CAP_W = 0.26         # cap width inward from the wall face
CAP_OUT = 0.012      # cap nosing proud of the wall face
RI = RO - CAP_W      # opening radius (cap inner edge)
PANEL_T = 0.020
KICK_H, KICK_IN = 0.025, 0.028
N_PANELS = 12
SOIL_Z = H - 0.068
TRUNK_CLEAR = 0.26   # radius kept free of plant crowns
TRUNK_HARD = 0.13    # radius no leaf enters below 0.65 m above the soil
OAK, SOIL, FERN = 0, 1, 2
BAND = [0.125, 0.375, 0.625, 0.875]   # u centre of each green band in the fern preview texture


def circle(r, a0=0.0, a1=2 * math.pi, step=0.03):
    return K.arc_pts(0, 0, r, a0, a1, step)


def tub(md):
    # recessed kick ring (shadow gap at the floor)
    K.sweep(md, circle(RO, step=0.05)[:-1], True,
            K.fillet([(-0.07, 0), (-KICK_IN, 0), (-KICK_IN, KICK_H), (-0.07, KICK_H)], [0, 0, .0015, 0]), OAK)
    # bent panels with V joints
    gap = 0.0022 / RO
    prof = K.fillet([(-PANEL_T, KICK_H), (0, KICK_H), (0, H - CAP_T), (-PANEL_T, H - CAP_T)],
                    [0.0, 0.0025, 0.0015, 0.0], min_seg=2)
    for k in range(N_PANELS):
        a0 = 2 * math.pi * k / N_PANELS + gap / 2; a1 = 2 * math.pi * (k + 1) / N_PANELS - gap / 2
        K.sweep(md, circle(RO, a0, a1), False, prof, OAK, caps=True, u0=random.uniform(0, 5), v0=random.random())
    # cap segments, joints offset half a panel from the wall joints
    capp = K.fillet([(-CAP_W, H - CAP_T), (CAP_OUT, H - CAP_T), (CAP_OUT, H), (-CAP_W, H)],
                    [0.006, 0.006, 0.014, 0.012], seg_len=0.003, max_seg=8)
    gap = 0.0016 / RO
    for k in range(N_PANELS):
        a0 = 2 * math.pi * (k + 0.5) / N_PANELS + gap / 2; a1 = 2 * math.pi * (k + 1.5) / N_PANELS - gap / 2
        K.sweep(md, circle(RO, a0, a1, 0.025), False, capp, OAK, caps=True, u0=random.uniform(0, 5), v0=random.random())
    # inner liner face, visible between the cap and the soil
    liner = [(-CAP_W + 0.008, SOIL_Z - 0.10), (-CAP_W + 0.028, SOIL_Z - 0.10), (-CAP_W + 0.028, H - CAP_T),
             (-CAP_W + 0.008, H - CAP_T)]
    K.sweep(md, circle(RO, step=0.05)[:-1], True, liner, OAK)


def soil_height(x, y, rng_field):
    r = math.hypot(x, y)
    h = SOIL_Z
    h += 0.022 * max(0.0, 1 - (r / 0.45) ** 2)          # low mound where the tree goes
    h -= 0.010 * max(0.0, (r - 0.85) / 0.2)               # settles a little at the rim
    h += rng_field(x, y)
    return h


def make_field(seed):
    rs = np.random.default_rng(seed)
    waves = [(rs.uniform(4, 22), rs.uniform(0, 2 * math.pi), rs.uniform(0, 2 * math.pi), rs.uniform(0.001, 0.004))
             for _ in range(18)]
    def f(x, y):
        v = 0.0
        for fr, ang, ph, amp in waves:
            v += amp * math.sin(fr * (x * math.cos(ang) + y * math.sin(ang)) + ph)
        return v
    return f


def soil(md, field):
    rmax = RO - CAP_W + 0.018
    nr, na = 28, 128
    ids = {}
    ctr = md.add_vert((0, 0, soil_height(0, 0, field)))
    for i in range(1, nr + 1):
        r = rmax * (i / nr) ** 0.9
        for j in range(na):
            a = 2 * math.pi * j / na + (0.5 * j / na if i % 2 else 0) * 0
            x, y = r * math.cos(a), r * math.sin(a)
            ids[i, j] = md.add_vert((x, y, soil_height(x, y, field)))
    V = md.verts
    for j in range(na):
        j2 = (j + 1) % na
        md.add_face([ctr, ids[1, j], ids[1, j2]], [V[ctr][:2], V[ids[1, j]][:2], V[ids[1, j2]][:2]], SOIL)
    for i in range(1, nr):
        for j in range(na):
            j2 = (j + 1) % na
            q = [ids[i, j], ids[i + 1, j], ids[i + 1, j2], ids[i, j2]]
            md.add_face(q, [V[k][:2] for k in q], SOIL)


def clod(md, c, s, rnd):
    """Small irregular clod / bark bit on the soil."""
    t = (1 + 5 ** 0.5) / 2
    ico = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
           (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    fcs = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
           (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10),
           (8, 6, 7), (9, 8, 1)]
    flat = rnd.uniform(0.35, 0.6); rot = rnd.uniform(0, 6.3)
    sx, sy = rnd.uniform(0.8, 1.6), rnd.uniform(0.7, 1.1)
    vs = []
    for v in ico:
        v = Vector(v).normalized() * rnd.uniform(0.75, 1.25)
        v = Vector((v.x * sx, v.y * sy, v.z * flat)) * s
        v.rotate(Matrix.Rotation(rot, 3, "Z"))
        vs.append(md.add_vert(c + v))
    for f in fcs:
        md.add_face([vs[i] for i in f], [tuple(Vector(md.verts[vs[i]][:2]) * 1.0) for i in f], SOIL)


# ---------------------------------------------------------------- leaves
class Leafer:
    def __init__(self, md):
        self.md = md; self.count = 0

    def ok(self, pts):
        for p in pts:
            r = math.hypot(p.x, p.y)
            if r < TRUNK_HARD and p.z < SOIL_Z + 0.65:
                return False
            if RI - 0.012 < r < RO + 0.02 and p.z < H + 0.004:
                return False      # would cut through the cap
            if RO - 0.03 < r < RO + 0.02 and p.z < H:
                return False
        return True

    def blade(self, p0, d0, side, L, Wd, nseg, droop, fold=0.0, shape="lance", band=1, twist=0.0,
              check=True, curl=0.0):
        """Generic leaf blade: midrib stepped from p0 along d0, bending downward by `droop` radians in total.
        side: vector across the blade. Returns False if rejected."""
        d = Vector(d0).normalized()
        s = Vector(side); s = (s - d * s.dot(d)).normalized()
        axis = d.cross(Vector((0, 0, 1)))
        if axis.length < 1e-3:
            axis = s.copy()
        axis.normalize()
        mid = [Vector(p0)]; sides = [s.copy()]; dirs = [d.copy()]
        for k in range(nseg):
            mid.append(mid[-1] + d * (L / nseg))
            rot = Matrix.Rotation(-droop / nseg, 3, axis)
            rot2 = Matrix.Rotation(twist / nseg, 3, d)
            d = (rot @ d).normalized(); s = (rot2 @ (rot @ s)).normalized()
            if curl:
                d = (Matrix.Rotation(curl / nseg, 3, s) @ d).normalized()
            sides.append(s.copy()); dirs.append(d.copy())
        rings = []
        for k in range(nseg + 1):
            t = k / nseg
            if shape == "lance":
                w = Wd * (min(1.0, t / 0.18) ** 0.6) * (1 - t) ** 0.85
            elif shape == "ovate":
                w = Wd * math.sin(math.pi * min(t, 0.999) ** 0.85) ** 0.8
            else:  # pinna
                w = Wd * (0.65 + 0.35 * min(1, t / 0.3)) * (1 - t) ** 0.7
            if k == 0:
                w = max(w, Wd * 0.12)
            w = max(w, 0.0) / 2
            n = dirs[k].cross(sides[k]).normalized()
            up = n if n.z >= 0 else -n
            rings.append((mid[k] - sides[k] * w + up * fold * w, mid[k], mid[k] + sides[k] * w + up * fold * w, w))
        if check and not self.ok([r[0] for r in rings] + [r[2] for r in rings] + mid):
            return False
        md = self.md; uc = BAND[band] + random.uniform(-0.08, 0.08); v0 = random.uniform(0, 1)
        prev = None
        for k, (a, m, b, w) in enumerate(rings):
            v = v0 + L * k / nseg
            if k == nseg:
                tip = md.add_vert(m)
                pa, pm, pb = prev
                md.add_face([pa[0], pm[0], tip], [pa[1], pm[1], (uc, v)], FERN)
                md.add_face([pm[0], pb[0], tip], [pm[1], pb[1], (uc, v)], FERN)
                break
            cur = ((md.add_vert(a), (uc - w, v)), (md.add_vert(m), (uc, v)), (md.add_vert(b), (uc + w, v)))
            if prev:
                pa, pm, pb = prev; ca, cm, cb = cur
                md.add_face([pa[0], ca[0], cm[0], pm[0]], [pa[1], ca[1], cm[1], pm[1]], FERN)
                md.add_face([pm[0], cm[0], cb[0], pb[0]], [pm[1], cm[1], cb[1], pb[1]], FERN)
            prev = cur
        self.count += 1
        return True

    def tiny(self, c, normal, L, Wd, band, az):
        """Small rounded leaf (6 vertices, creased along the midrib) for dense cover and trailing strands."""
        n = Vector(normal).normalized()
        ref = Vector((math.cos(az), math.sin(az), 0))
        d = ref - n * ref.dot(n)
        if d.length < 1e-4: d = n.orthogonal()
        d.normalize(); s = n.cross(d)
        base = c - d * L * 0.2
        cup = Wd * 0.14
        pts = [base,
               base + d * L * 0.30 - s * Wd * 0.46 - n * cup,
               base + d * L * 0.72 - s * Wd * 0.40 - n * cup * 0.8,
               base + d * L + n * L * 0.06,
               base + d * L * 0.72 + s * Wd * 0.40 - n * cup * 0.8,
               base + d * L * 0.30 + s * Wd * 0.46 - n * cup]
        md = self.md
        ids = [md.add_vert(p) for p in pts]
        uc = BAND[band] + random.uniform(-0.1, 0.1); v = random.uniform(0, 1)
        uv = [(uc, v), (uc - Wd * .46, v + L * .3), (uc - Wd * .4, v + L * .72), (uc, v + L),
              (uc + Wd * .4, v + L * .72), (uc + Wd * .46, v + L * .3)]
        for tri in ((0, 1, 5), (1, 2, 5), (2, 4, 5), (2, 3, 4)):
            md.add_face([ids[i] for i in tri], [uv[i] for i in tri], FERN)
        self.count += 1

    def stem(self, pts, w=0.0025, band=0):
        """Thin ribbon stem along points."""
        md = self.md; uc = BAND[band]; prev = None; v = 0.0
        for k, p in enumerate(pts):
            d = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
            s = d.cross(Vector((0, 0, 1)))
            if s.length < 1e-3: s = Vector((1, 0, 0))
            s = s.normalized() * w / 2
            if k: v += (p - pts[k - 1]).length
            cur = (md.add_vert(p - s), md.add_vert(p + s))
            if prev:
                md.add_face([prev[0], cur[0], cur[1], prev[1]], [(uc - w / 2, v - (p - pts[k - 1]).length),
                            (uc - w / 2, v), (uc + w / 2, v), (uc + w / 2, v - (p - pts[k - 1]).length)], FERN)
            prev = cur


def fern(lf, c, size, band, rnd):
    """Boston-fern-like clump: arching fronds of paired pinnae."""
    n = rnd.randint(14, 20)
    az0 = rnd.uniform(0, 6.3)
    for f in range(n):
        az = az0 + 2 * math.pi * f / n + rnd.uniform(-0.25, 0.25)
        elev = math.radians(rnd.uniform(38, 78))
        L = size * rnd.uniform(0.7, 1.0) * (1.0 if elev < 1.2 else 0.85)
        d = Vector((math.cos(az) * math.cos(elev), math.sin(az) * math.cos(elev), math.sin(elev)))
        side = Vector((-math.sin(az), math.cos(az), 0))
        nseg = 9; droop = rnd.uniform(1.1, 1.9)
        axis = d.cross(Vector((0, 0, 1))).normalized()
        pts = [c.copy()]; dirs = [d.copy()]; dd = d.copy()
        for k in range(nseg):
            pts.append(pts[-1] + dd * (L / nseg))
            dd = (Matrix.Rotation(-droop / nseg, 3, axis) @ dd).normalized(); dirs.append(dd.copy())
        if not lf.ok(pts):
            continue
        lf.stem(pts, 0.003, 0)
        npair = rnd.randint(15, 19)
        for k in range(npair):
            t = 0.1 + 0.88 * k / (npair - 1)
            fi = t * nseg; i0 = min(int(fi), nseg - 1); fr = fi - i0
            p = pts[i0].lerp(pts[i0 + 1], fr); dk = dirs[i0].lerp(dirs[i0 + 1], fr).normalized()
            sk = (side - dk * side.dot(dk)).normalized()
            Lp = size * 0.19 * (math.sin(math.pi * (0.12 + 0.86 * t)) ** 0.6) * (1.05 - 0.55 * t)
            for sgn in (-1, 1):
                pd = (dk * 0.45 + sk * sgn * 0.9).normalized()
                lf.blade(p, pd, dk, Lp, Lp * 0.30, 2, rnd.uniform(0.15, 0.45), fold=0.15, shape="pinna",
                         band=band, check=False)


def rosette(lf, c, size, band, rnd, narrow=True):
    """Spiky rosette (bromeliad / dracaena-like) of channelled strap leaves."""
    n = rnd.randint(13, 19)
    gold = 2.39996
    for k in range(n):
        t = k / n
        az = k * gold + rnd.uniform(-0.1, 0.1)
        elev = math.radians(82 - 50 * (1 - t) + rnd.uniform(-6, 6))
        L = size * (0.55 + 0.45 * (1 - t) ** 0.5) * rnd.uniform(0.85, 1.1)
        d = Vector((math.cos(az) * math.cos(elev), math.sin(az) * math.cos(elev), math.sin(elev)))
        side = Vector((-math.sin(az), math.cos(az), 0))
        lf.blade(c + Vector((0, 0, 0.01)), d, side, L, L * (0.10 if narrow else 0.16), 7,
                 rnd.uniform(0.5, 1.3) * (1 - t * 0.6), fold=0.55, shape="lance", band=band, twist=rnd.uniform(-0.4, 0.4))


def leafy(lf, c, size, band, rnd):
    """Small round-leaf plant (peperomia / pilea-like): short stems, ovate leaves facing up and out."""
    nst = rnd.randint(6, 10)
    for k in range(nst):
        az = rnd.uniform(0, 6.3); elev = math.radians(rnd.uniform(45, 85))
        hl = size * rnd.uniform(0.4, 1.0)
        d = Vector((math.cos(az) * math.cos(elev), math.sin(az) * math.cos(elev), math.sin(elev)))
        tip = c + d * hl
        if not lf.ok([tip]):
            continue
        lf.stem([c, c.lerp(tip, 0.5) + Vector((0, 0, 0.01)), tip], 0.0028, 0)
        for j in range(rnd.randint(2, 4)):
            p = c.lerp(tip, 0.55 + 0.45 * j / 3)
            laz = az + rnd.uniform(-1.6, 1.6)
            ld = Vector((math.cos(laz), math.sin(laz), rnd.uniform(0.1, 0.6))).normalized()
            Ll = size * rnd.uniform(0.32, 0.45)
            lf.blade(p, ld, Vector((-math.sin(laz), math.cos(laz), 0)), Ll, Ll * 0.68, 4, rnd.uniform(0.2, 0.6),
                     fold=0.2, shape="ovate", band=band)


def cushion(lf, c, rad, hgt, band, rnd, field, density=1700):
    """Mounded creeping ground cover (baby's tears / creeping jenny), built from many small leaves."""
    n = int(density * math.pi * rad * rad)
    for _ in range(n):
        rr = rad * math.sqrt(rnd.random()); a = rnd.uniform(0, 6.3)
        x, y = c.x + rr * math.cos(a), c.y + rr * math.sin(a)
        if math.hypot(x, y) > RI - 0.02 or math.hypot(x, y) < TRUNK_HARD + 0.05:
            continue
        q = rr / rad
        dome = hgt * (1 - q * q) ** 0.7
        z = soil_height(x, y, field) + dome * rnd.uniform(0.55, 1.0) + 0.003
        nrm = Vector((x - c.x, y - c.y, 0)) * (2 * hgt / (rad * rad) * 0.8) + Vector((0, 0, 1))
        nrm = (nrm + Vector((rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), rnd.uniform(0, .3)))).normalized()
        L = rnd.uniform(0.026, 0.038)
        lf.tiny(Vector((x, y, z)), nrm, L, L * rnd.uniform(0.7, 0.9), band, rnd.uniform(0, 6.3))


def trailer(lf, a, rnd, band=1):
    """A strand from the soil near the rim, over the cap and down the outside face."""
    x0 = (RI - 0.06) * math.cos(a); y0 = (RI - 0.06) * math.sin(a)
    out = Vector((math.cos(a), math.sin(a), 0)); tan = Vector((-math.sin(a), math.cos(a), 0))
    drop = rnd.uniform(0.10, 0.32)
    sway = rnd.uniform(-0.08, 0.08)
    ctrl = []
    for k in range(25):
        t = k / 24
        if t < 0.35:   # rise across the bed to the cap
            u = t / 0.35
            r = RI - 0.06 + (RO + 0.03 - (RI - 0.06)) * u
            z = SOIL_Z + 0.02 + (H + 0.018 - SOIL_Z - 0.02) * math.sin(u * math.pi / 2)
            if r > RO - 0.01: z = H + 0.018
        else:          # down the outside face
            u = (t - 0.35) / 0.65
            r = RO + 0.03 + 0.012 * math.sin(u * 3) + 0.01 * u
            z = H + 0.018 - (drop + H * 0.0) * u - 0.03 * u * u
        ctrl.append(Vector((0, 0, z)) + out * r + tan * sway * t)
    lf.stem(ctrl, 0.0022, 0)
    for k in range(2, len(ctrl) - 1):
        p = ctrl[k]; d = (ctrl[k + 1] - ctrl[k - 1]).normalized()
        for sgn in (-1, 1):
            if rnd.random() < 0.15: continue
            r = math.hypot(p.x, p.y)
            if r > RO:  # hanging part: leaves face outward
                nrm = (out * 1.0 + Vector((0, 0, 0.3))).normalized()
            else:
                nrm = Vector((0, 0, 1))
            sd = d.cross(nrm).normalized() * sgn
            c = p + sd * 0.008 + nrm * 0.004
            L = rnd.uniform(0.02, 0.034)
            nrm = (nrm + Vector((rnd.uniform(-.35, .35), rnd.uniform(-.35, .35), rnd.uniform(-.2, .2)))).normalized()
            lf.tiny(c, nrm, L, L * rnd.uniform(0.8, 1.0), band, math.atan2((sd + d * 0.3).y, (sd + d * 0.3).x) + rnd.uniform(-0.6, 0.6))


def spill(lf, a, width, rnd, band=2, density=1900):
    """Creeping cover that has grown over the cap and hangs a little down the outside face."""
    out = Vector((math.cos(a), math.sin(a), 0)); tan = Vector((-math.sin(a), math.cos(a), 0))
    # draped path in (radial, z): over the cap from the bed edge to past the nosing, then down
    prof = [(RI - 0.10, SOIL_Z + 0.03), (RI - 0.02, H + 0.012), (RO - 0.05, H + 0.022), (RO + 0.02, H + 0.012),
            (RO + 0.032, H - 0.04), (RO + 0.03, H - 0.13)]
    seglen = [math.dist(prof[i], prof[i + 1]) for i in range(len(prof) - 1)]; tot = sum(seglen)
    n = int(density * tot * width)
    for _ in range(n):
        s_ = rnd.random() * tot; t = rnd.uniform(-0.5, 0.5)
        # hanging part narrower and ragged
        hang = max(0.0, (s_ - sum(seglen[:3])) / (tot - sum(seglen[:3])))
        if abs(t) > 0.5 * (1 - 0.55 * hang) * (0.8 + 0.2 * math.sin(t * 17 + a * 5)):
            continue
        k = 0
        while k < len(seglen) - 1 and s_ > seglen[k]:
            s_ -= seglen[k]; k += 1
        f = s_ / seglen[k]
        r = prof[k][0] + (prof[k + 1][0] - prof[k][0]) * f
        z = prof[k][1] + (prof[k + 1][1] - prof[k][1]) * f
        dr = prof[k + 1][0] - prof[k][0]; dz = prof[k + 1][1] - prof[k][1]
        nrm2 = Vector((dz, -dr)).normalized()   # outward/up in (r, z)
        if nrm2.y < 0: nrm2 = -nrm2 if nrm2.x < 0 else nrm2
        lift = rnd.uniform(0.004, 0.022) * (1 - 0.5 * hang)
        c = out * (r + nrm2.x * lift) + tan * (t * width) + Vector((0, 0, z + nrm2.y * lift))
        nrm = (out * nrm2.x + Vector((0, 0, nrm2.y)) + Vector((rnd.uniform(-.4, .4), rnd.uniform(-.4, .4), rnd.uniform(-.2, .3)))).normalized()
        L = rnd.uniform(0.022, 0.034)
        lf.tiny(c, nrm, L, L * 0.85, band, rnd.uniform(0, 6.3))


def build(seed=76, name="f89.decor.planter.round_260"):
    K.reset(); random.seed(seed); rnd = random.Random(seed)
    mats = [K.mat_oak(seed=seed), K.mat_soil(), K.mat_fern()]
    md = K.MeshData()
    tub(md)
    field = make_field(seed)
    soil(md, field)
    for _ in range(260):   # clods and bark bits
        r = math.sqrt(rnd.uniform(0.02, (RI - 0.04) ** 2)); a = rnd.uniform(0, 6.3)
        x, y = r * math.cos(a), r * math.sin(a)
        s = rnd.uniform(0.004, 0.012)
        clod(md, Vector((x, y, soil_height(x, y, field) + s * 0.1)), s, rnd)
    lf = Leafer(md)
    def at(r, a):
        x, y = r * math.cos(a), r * math.sin(a)
        return Vector((x, y, soil_height(x, y, field)))
    # layout: ferns and taller rosettes spaced around, small plants between, cushions filling gaps
    tau = 2 * math.pi
    ferns = [(0.70, 0.35), (0.62, 1.55), (0.76, 2.6), (0.66, 3.75), (0.72, 4.75), (0.60, 5.7)]
    for r, a in ferns:
        fern(lf, at(r, a + rnd.uniform(-.1, .1)), rnd.uniform(0.52, 0.68), rnd.choice([1, 1, 0]), rnd)
    ros = [(0.42, 0.9), (0.80, 1.05), (0.45, 2.1), (0.84, 3.2), (0.40, 4.2), (0.82, 5.25), (0.44, 6.0), (0.50, 3.0)]
    for i, (r, a) in enumerate(ros):
        rosette(lf, at(r, a + rnd.uniform(-.1, .1)), rnd.uniform(0.22, 0.34), rnd.choice([3, 0, 2]), rnd,
                narrow=i % 2 == 0)
    small = [(0.55, 0.0), (0.88, 0.65), (0.36, 1.35), (0.58, 2.3), (0.88, 2.15), (0.34, 3.4), (0.60, 4.2),
             (0.88, 4.3), (0.36, 5.05), (0.90, 5.95)]
    for r, a in small:
        leafy(lf, at(r, a + rnd.uniform(-.1, .1)), rnd.uniform(0.10, 0.16), rnd.choice([2, 1, 3]), rnd)
    crowns = [at(r, a) for r, a in ferns + ros + small]
    cands = []
    for k in range(900):
        r = math.sqrt(rnd.uniform(0.30 ** 2, 0.97 ** 2)); a = rnd.uniform(0, tau)
        p = at(r, a)
        if any((p - c).length < 0.13 for c in cands):
            continue
        # leave bare soil showing in a few places (the picture shows soil between plants, most at the front)
        bare = 0.72 if math.sin(a) < -0.3 and math.cos(a) < 0.2 else 0.15
        if rnd.random() < bare:
            cands.append(p)   # reserve the spot, but leave it bare
            continue
        cands.append(p)
        cushion(lf, p, rnd.uniform(0.11, 0.19), rnd.uniform(0.03, 0.065), rnd.choice([2, 1, 2, 0]), rnd, field)
    spill(lf, -0.35, 0.42, rnd, band=2)
    spill(lf, 2.5, 0.26, rnd, band=1)
    # trailing strands spill over the rim on two sides (the picture's right-hand spill faces -Y +X)
    for a0, n in ((-0.35, 18), (2.5, 9)):
        for k in range(n):
            trailer(lf, a0 + (k - n / 2) * 0.03 + rnd.uniform(-0.015, 0.015), rnd, band=rnd.choice([1, 2]))
    ob = K.build_object(name, md, mats, sharp_deg=40)
    path = os.path.join(OUT, name + ".glb")
    size = K.export_glb(ob, path)
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    print(name, "leaves", lf.count, "tris", tris, "bytes", size)
    D = 2 * (RO + CAP_OUT)
    vs = np.array([v.co[:] for v in ob.data.vertices])
    return [{"id": name, "file": name + ".glb", "size_m": [round(D, 3), round(D, 3), round(float(vs[:, 2].max()), 3)],
             "size_note": "x, y = the tub's footprint; z = to the top of the tallest fronds. Trailing strands hang "
                          "up to 4.5 cm outside the footprint on the -Y/+X side.",
             "material_slots": ["oak", "soil", "fern"], "picture": "floor8-stairs-view.png",
             "outer_diameter_m": round(D, 3), "wall_height_m": H, "opening_diameter_m": round(2 * RI, 3),
             "soil_top_z_m": round(SOIL_Z, 3),
             "tree_spot": {"centre_xy_m": [0, 0], "soil_z_m": round(SOIL_Z + 0.022, 3),
                           "clear_radius_m": TRUNK_CLEAR,
                           "note": "No plant crowns inside clear_radius; no leaf inside 0.13 m below 0.65 m "
                                   "above the soil. Set the library tree's trunk base at the centre."},
             "placement": "Floor piece: sits on Z=0, centred on its footprint. Round, so facing only sets which "
                          "side the main trailing spill faces (-Y, a little to +X, as in the picture).",
             "tris": tris}]


if __name__ == "__main__":
    cat = build()
    json.dump(cat, open(os.path.join(OUT, "catalog.json"), "w"), indent=2)
