"""Job 77 kit89_reception, piece 2: the white wall panel with the half-round living fern wall set into it
(floor8-elevator-entry.png).

- Panel (slot plaster_white): 4.70 x 0.30 x 3.10 m freestanding wall panel with a half-round niche (radius 2.0 m,
  springline 0.75 m, 0.20 m deep), all edges eased (8 mm plaster round-over).
- Moss base (slot moss): lumpy cushion-moss surface filling the niche, 6-60 mm proud of the niche back.
- Living fern wall (slot fern), real leaf geometry from a seeded procedural scatter, four plant kinds:
    A. Boston fern (Nephrolepis) clumps: arching/hanging pinnate fronds, 22-28 leaflet pairs, two sizes
    B. Bird's nest fern (Asplenium) rosettes: broad wavy strap leaves
    C. Heart-leaf vine (philodendron/pothos): trailing stems of cupped heart-shaped leaves
    D. Creeping fig groundcover: thousands of small ovate leaves hugging the moss, so no bare patch shows
  Plants stick out 10-30 cm from the moss at different depths. A clearing in front of the moss is left where the
  Wurkit sign mounts (see SIGN_ZONE), so the sign's letters stand clear of the foliage.
Wall piece: back face at Y=0, bottom at Z=0, centred on X, faces -Y.

Run:  <bpyenv>/bin/python build_backdrop.py  ->  f89.arch.reception_backdrop.fernwall_470.glb
"""
import math
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import f89lib as L  # noqa: E402
import bpy  # noqa: E402

OUT = os.path.join(L.HERE, 'f89.arch.reception_backdrop.fernwall_470.glb')
SEED = 7712

W, H, T = 4.70, 3.10, 0.30
ZS, RA = 0.75, 2.0           # springline height, arch radius
Y_NICHE = -0.10              # niche back plane (panel front face is at Y=-T)
# Wurkit sign mount (wall-local): sign centre x, bottom z, mount plane y (pin tips), letters' back plane
SIGN_X, SIGN_Z0, SIGN_W, SIGN_H = 0.55, 1.05, 1.70, 0.40
SIGN_MOUNT_Y = -0.118
SIGN_BACK_Y = SIGN_MOUNT_Y - 0.10
SIGN_ZONE = (SIGN_X - SIGN_W / 2 - 0.05, SIGN_X + SIGN_W / 2 + 0.05, SIGN_Z0 - 0.05, SIGN_Z0 + SIGN_H + 0.05)


# ------------------------------------------------------------------ noise on arbitrary points
def _hash(i, j, s):
    v = np.sin(i * 127.1 + j * 311.7 + s * 74.7) * 43758.5453
    return v - np.floor(v)


def noise2(x, z, f, s):
    x = np.asarray(x) * f; z = np.asarray(z) * f
    i = np.floor(x); j = np.floor(z); fx = x - i; fz = z - j
    fx = fx * fx * (3 - 2 * fx); fz = fz * fz * (3 - 2 * fz)
    a = _hash(i, j, s); b = _hash(i + 1, j, s); c = _hash(i, j + 1, s); d = _hash(i + 1, j + 1, s)
    return (a * (1 - fx) + b * fx) * (1 - fz) + (c * (1 - fx) + d * fx) * fz


def fbm2(x, z, f, s, oct=4):
    tot = 0; amp = 1; out = 0
    for k in range(oct):
        out = out + amp * noise2(x, z, f * 2 ** k, s + 13 * k); tot += amp; amp *= 0.5
    return out / tot


def boundary_dist(x, z):
    r = np.hypot(x, z - ZS)
    return np.minimum(RA - r, z - ZS)


def ybase(x, z):
    d = np.clip(boundary_dist(x, z), 0, None)
    fade = np.clip(d / 0.07, 0, 1); fade = fade * fade * (3 - 2 * fade)
    cush = np.clip(fbm2(x, z, 2.6, 3) * 1.6 - 0.45, 0, None)
    lump = 0.030 * cush + 0.016 * fbm2(x, z, 9, 5) + 0.007 * fbm2(x, z, 30, 9, 2)
    return Y_NICHE - 0.006 - fade * lump


def inside(x, z, margin=0.0):
    return boundary_dist(x, z) > margin


# ------------------------------------------------------------------ panel
def build_panel():
    mb = L.MeshBuilder()
    L.box(mb, -W / 2, W / 2, -T, 0.0, 0.0, H, 'plaster_white')
    panel = mb.build('panel')
    n = 160
    pts = [(RA * math.cos(math.pi * k / n), ZS + RA * math.sin(math.pi * k / n)) for k in range(n + 1)]
    cm = L.MeshBuilder()
    y0, y1 = -T - 0.05, Y_NICHE
    V = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
    m = len(pts)
    F = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))]
    F += [(k + 1, k, m + k, m + k + 1) for k in range(m - 1)]
    F += [(0, m - 1, 2 * m - 1, m)]
    cm.add(V, F, 'plaster_white')
    cutter = cm.build('cutter')
    L.recalc_normals(cutter)
    mod = panel.modifiers.new('cut', 'BOOLEAN'); mod.operation = 'DIFFERENCE'; mod.object = cutter
    mod.solver = 'EXACT'
    L.apply_mods(panel)
    bpy.data.objects.remove(cutter)
    L.bevel(panel, 0.008, 3, 30, harden=False)
    L.box_uv_object(panel)
    for p in panel.data.polygons:
        p.use_smooth = False
    return panel


# ------------------------------------------------------------------ moss base
def build_moss():
    step = 0.025
    xs = np.arange(-RA, RA + step, step); zs = np.arange(ZS, ZS + RA + step, step)
    X, Z = np.meshgrid(xs, zs)
    nx, nz = len(xs), len(zs)
    # snap outside vertices onto the boundary (arch rim / sill)
    Xc, Zc = X.copy(), Z.copy()
    r = np.hypot(Xc, Zc - ZS)
    lim = RA - 0.002
    over = r > lim
    Xc[over] *= lim / r[over]; Zc[over] = ZS + (Zc[over] - ZS) * lim / r[over]
    Zc = np.maximum(Zc, ZS + 0.002)
    ins = (np.hypot(X, Z - ZS) < RA) & (Z >= ZS)
    Y = ybase(Xc, Zc)
    V = np.stack([Xc, Y, Zc], -1).reshape(-1, 3)
    faces = []
    for j in range(nz - 1):
        for i in range(nx - 1):
            if ins[j, i] or ins[j, i + 1] or ins[j + 1, i] or ins[j + 1, i + 1]:
                a = j * nx + i
                faces.append((a, a + 1, a + nx + 1, a + nx))   # +X then +Z: normal toward -Y, away from the wall
    used = sorted(set(k for f in faces for k in f))
    remap = {k: n for n, k in enumerate(used)}
    V = V[used]
    faces = [tuple(remap[k] for k in f) for f in faces]
    uvs = [[(V[k][0], V[k][2]) for k in f] for f in faces]
    mb = L.MeshBuilder(); mb.add(V, faces, 'moss', uvs, smooth=True)
    ob = mb.build('moss')
    L.weld(ob, 0.0008)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.dissolve_degenerate(bm, dist=0.0005, edges=bm.edges)
    bm.to_mesh(ob.data); bm.free()
    L.clean(ob)
    return ob


# ------------------------------------------------------------------ plants
def nrm(v):
    v = np.asarray(v, float); n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v


class Plants:
    def __init__(self, rng):
        self.mb = L.MeshBuilder(); self.rng = rng
        self.stats = {'A': 0, 'B': 0, 'C': 0, 'D': 0}; self.rejected = 0; self.protr = {'A': [], 'B': [], 'C': []}

    def ok(self, P):
        """Reject geometry that would cut into the plaster or stand in front of the sign."""
        P = np.asarray(P)
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        behind_face = y > -T - 0.005
        r = np.hypot(x, z - ZS)
        if np.any(behind_face & ((r > RA - 0.006) | (z < ZS + 0.006))):
            return False
        if np.any(y > Y_NICHE - 0.004):
            return False
        if np.any(y < -T - 0.13):   # nothing more than 13 cm in front of the panel face (<= ~31 cm from moss)
            return False
        if np.any(z < ZS - 0.12):
            return False
        x0, x1, z0, z1 = SIGN_ZONE
        if np.any((x > x0) & (x < x1) & (z > z0) & (z < z1) & (y < SIGN_BACK_Y + 0.02)):
            return False
        return True

    def commit(self, V, F, U):
        self.mb.add(V, F, 'fern', U, smooth=True)

    # ---- A: Boston fern frond
    def frond(self, P0, d0, Lr, droop, pairs, lp, band_u):
        rng = self.rng
        n = 14
        pts = [np.array(P0)]; T = []
        d = nrm(d0)
        side0 = np.cross(d, [0, 0, 1.0])
        if np.linalg.norm(side0) < 0.2:
            side0 = np.cross(d, [0, -1.0, 0])
        side0 = nrm(side0)
        twist = rng.normal(0, 0.25)
        for k in range(1, n + 1):
            tt = k / n
            dk = nrm(d + np.array([0, 0, -droop * tt ** 1.5]) + side0 * twist * tt * 0.3)
            pts.append(pts[-1] + dk * Lr / n); T.append(dk)
        T.append(T[-1]); pts = np.array(pts); T = np.array(T)
        V, F, U = [], [], []
        u0 = band_u + rng.uniform(0.03, 0.20); v0 = rng.uniform(0, 1)
        # rachis ribbon
        frames = []
        for k in range(n + 1):
            S = nrm(side0 - np.dot(side0, T[k]) * T[k]); N = nrm(np.cross(S, T[k]))
            if N[2] < -0.2 and N[1] > 0:
                N = -N
            frames.append((S, N))
        for k in range(n + 1):
            S, N = frames[k]
            V += [pts[k] - S * 0.0016, pts[k] + S * 0.0016]
        for k in range(n):
            a = 2 * k
            F += [(a, a + 2, a + 3, a + 1)]
            U += [[(u0, v0 + k * Lr / n), (u0, v0 + (k + 1) * Lr / n), (u0 + 0.003, v0 + (k + 1) * Lr / n),
                   (u0 + 0.003, v0 + k * Lr / n)]]
        # leaflets
        for i in range(pairs):
            tt = 0.07 + 0.92 * i / (pairs - 1)
            fk = tt * n; k = min(int(fk), n - 1); fr = fk - k
            p = pts[k] * (1 - fr) + pts[k + 1] * fr
            Tk = nrm(T[k] * (1 - fr) + T[k + 1] * fr)
            S, N = frames[k]
            shape = min(1.0, tt / 0.16) * (1 - 0.82 * tt ** 2)
            ll = lp * shape * rng.uniform(0.88, 1.08)
            if ll < 0.006:
                continue
            w = ll * 0.34
            for sg in (-1, 1):
                beta = math.radians(rng.uniform(22, 34))
                D = nrm(sg * S * math.cos(beta) + Tk * math.sin(beta) + N * 0.22)
                Wd = nrm(np.cross(N, D))
                B = p + sg * S * 0.0012
                fold = -N * w * 0.18
                sag = np.array([0, 0, -0.18 * ll])
                q = lambda a, c: B + D * a * ll + Wd * c * w * 0.5 + (fold if c != 0 else 0) + sag * a ** 2
                pts4 = [B, q(0.45, 1.0), q(1.0, 0), q(0.45, -1.0)]
                base = len(V)
                V += pts4
                F += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
                uv4 = [(0, 0), (w / 2, 0.45 * ll), (0, ll), (-w / 2, 0.45 * ll)]
                uv4 = [(u0 + a, v0 + tt * Lr + b) for a, b in uv4]
                U += [[uv4[0], uv4[1], uv4[2]], [uv4[0], uv4[2], uv4[3]]]
        return np.array(V), F, U

    def boston_clump(self, root, big, kind='normal'):
        rng = self.rng
        yb = root[1]
        nfr = rng.integers(5, 8) if big else rng.integers(4, 7)
        placed = 0; maxp = 0.0
        r = math.hypot(root[0], root[2] - ZS)
        inward = nrm([-root[0], 0, -(root[2] - ZS)]) if r > 0.01 else np.zeros(3)
        rim_bias = np.clip((r - (RA - 0.55)) / 0.55, 0, 1)
        for f in range(nfr * 3):
            if placed >= nfr:
                break
            ang = rng.uniform(0, 2 * math.pi)
            planar = np.array([math.cos(ang), 0, math.sin(ang)])
            planar[2] -= 0.35                     # fronds tend to fall
            planar = nrm(planar + inward * rim_bias * 1.4)
            out = rng.uniform(0.55, 1.1)
            d0 = nrm(np.array([0, -out, 0]) + planar)
            Lr = rng.uniform(0.30, 0.50) if big else rng.uniform(0.18, 0.30)
            droop = rng.uniform(0.6, 1.8)
            pairs = int(rng.integers(24, 29) if big else rng.integers(19, 24))
            lp = rng.uniform(0.040, 0.052) if big else rng.uniform(0.028, 0.038)
            if kind == 'hanging':
                Lr = rng.uniform(0.45, 0.70); droop = rng.uniform(2.5, 4.5); pairs = int(rng.integers(28, 34))
                out = rng.uniform(0.35, 0.7); d0 = nrm(np.array([0, -out, 0]) + planar)
            elif kind == 'short':
                Lr = rng.uniform(0.10, 0.17); droop = rng.uniform(1.5, 3.0); pairs = int(rng.integers(14, 18))
                lp = rng.uniform(0.022, 0.03); out = rng.uniform(0.15, 0.4); d0 = nrm(np.array([0, -out, 0]) + planar)
            band = 0.0 if rng.random() < 0.55 else 0.75
            P0 = root + rng.normal(0, 0.012, 3) * np.array([1, 0, 1])
            P0[1] = ybase(P0[0], P0[2]) - 0.004
            V, F, U = self.frond(P0, d0, Lr, droop, pairs, lp, band)
            if not self.ok(V):
                self.rejected += 1
                continue
            self.commit(V, F, U); placed += 1
            maxp = max(maxp, yb - V[:, 1].min())
        if placed:
            self.stats['A'] += placed; self.protr['A'].append(maxp)

    # ---- B: bird's nest fern rosette
    def strap_leaf(self, P0, d0, Lr, wmax, droop, band_u):
        rng = self.rng
        n = 10
        d = nrm(d0)
        side0 = nrm(np.cross(d, [0, 0, 1.0])) if abs(d[2]) < 0.95 else np.array([1.0, 0, 0])
        pts = [np.array(P0)]; T = []
        for k in range(1, n + 1):
            tt = k / n
            dk = nrm(d + np.array([0, 0, -droop * tt ** 2]))
            pts.append(pts[-1] + dk * Lr / n); T.append(dk)
        T = [T[0]] + T
        V, F, U = [], [], []
        u0 = band_u + rng.uniform(0.05, 0.18); v0 = rng.uniform(0, 1)
        waves = rng.uniform(5, 8); ph = rng.uniform(0, 6.28)
        for k in range(n + 1):
            tt = k / n
            S = nrm(side0 - np.dot(side0, T[k]) * T[k]); N = nrm(np.cross(S, T[k]))
            if N[2] < 0:
                N = -N; S = -S
            w = wmax * (math.sin(math.pi * min(1, tt / 0.97) ** 0.75) ** 0.9) * (0.25 if tt < 0.05 else 1)
            if k == n:
                w = 0.0
            wav = 0.22 * w * math.sin(waves * math.pi * tt + ph)
            mid = pts[k] + N * 0.12 * w
            V += [pts[k] - S * w / 2 + N * wav, mid, pts[k] + S * w / 2 - N * wav]
        for k in range(n):
            a = 3 * k
            F += [(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]
        for k in range(n):
            tt0, tt1 = k / n, (k + 1) / n
            w0 = np.linalg.norm(V[3 * k + 2] - V[3 * k]) / 2; w1 = np.linalg.norm(V[3 * k + 5] - V[3 * k + 3]) / 2
            va, vb = v0 + tt0 * Lr, v0 + tt1 * Lr
            U += [[(u0 - w0, va), (u0 - w1, vb), (u0, vb), (u0, va)], [(u0, va), (u0, vb), (u0 + w1, vb), (u0 + w0, va)]]
        return np.array(V), F, U

    def birdsnest(self, root):
        rng = self.rng
        nl = rng.integers(5, 9); placed = 0; maxp = 0
        for k in range(nl * 3):
            if placed >= nl:
                break
            ang = rng.uniform(0, 2 * math.pi)
            planar = np.array([math.cos(ang), 0, math.sin(ang) + 0.25])
            d0 = nrm(np.array([0, -rng.uniform(0.7, 1.4), 0]) + nrm(planar))
            Lr = rng.uniform(0.20, 0.36); wmax = rng.uniform(0.04, 0.065)
            V, F, U = self.strap_leaf(root + np.array([0, -0.003, 0]), d0, Lr, wmax, rng.uniform(0.2, 0.9), 0.25)
            if not self.ok(V):
                self.rejected += 1; continue
            self.commit(V, F, U); placed += 1; maxp = max(maxp, root[1] - V[:, 1].min())
        if placed:
            self.stats['B'] += placed; self.protr['B'].append(maxp)

    # ---- C: heart-leaf vine
    HEART = [(0, 0.0), (-0.30, -0.06), (-0.46, 0.08), (-0.50, 0.30), (-0.42, 0.55), (-0.24, 0.80), (0, 1.0),
             (0.24, 0.80), (0.42, 0.55), (0.50, 0.30), (0.46, 0.08), (0.30, -0.06)]

    def heart_leaf(self, A, Vdir, Nrm, s, band_u, out):
        rng = self.rng
        Ud = nrm(np.cross(Nrm, Vdir))
        u0 = band_u + rng.uniform(0.07, 0.18); v0 = rng.uniform(0, 1)
        Vt = [A + Vdir * 0.35 * s + Nrm * 0.03 * s]
        Uv = [(u0, v0 + 0.35 * s)]
        for a, b in self.HEART:
            cup = -Nrm * 0.14 * s * (abs(a) / 0.5) ** 1.5
            Vt.append(A + Ud * a * s + Vdir * b * s + cup)
            Uv.append((u0 + a * s, v0 + b * s))
        m = len(self.HEART)
        F = [(0, 1 + k, 1 + (k + 1) % m) for k in range(m)]
        U = [[Uv[0], Uv[1 + k], Uv[1 + (k + 1) % m]] for k in range(m)]
        out[0].extend(Vt); base = out[3]
        out[1].extend([tuple(base + i for i in f) for f in F]); out[2].extend(U); out[3] += len(Vt)

    def vine(self, root):
        rng = self.rng
        nleaf = int(min(rng.integers(5, 12), (root[2] - ZS - 0.05) / 0.07))
        if nleaf < 2:
            return
        p = np.array(root, float); sx = rng.normal(0, 0.35)
        V, F, U = [], [], []
        acc = [V, F, U, 0]
        stem = [p.copy()]
        for k in range(nleaf):
            step = rng.uniform(0.05, 0.08)
            dirv = nrm([sx + rng.normal(0, 0.25), 0, -1.0])
            p = p + dirv * step
            p[1] = ybase(p[0], p[2]) - rng.uniform(0.015, 0.05)
            stem.append(p.copy())
            sg = 1 if k % 2 else -1
            s = rng.uniform(0.06, 0.13)
            Vd = nrm(np.array([sg * rng.uniform(0.3, 0.8), -rng.uniform(0.2, 0.7), -1.0]))
            Nn = nrm(np.array([rng.normal(0, 0.3), -1.0, rng.uniform(0.0, 0.6)]))
            Nn = nrm(Nn - np.dot(Nn, Vd) * Vd)
            A = p + np.array([sg * 0.01, -rng.uniform(0.01, 0.04), 0])
            self.heart_leaf(A, Vd, Nn, s, 0.5, acc)
        # stem ribbon
        base = acc[3]
        u0 = 0.5 + rng.uniform(0.05, 0.2)
        for q in stem:
            V += [q + np.array([-0.002, 0, 0]), q + np.array([0.002, 0, 0])]
        for k in range(len(stem) - 1):
            a = base + 2 * k
            F.append((a, a + 1, a + 3, a + 2)); U.append([(u0, k * 0.07), (u0 + 0.004, k * 0.07),
                                                          (u0 + 0.004, (k + 1) * 0.07), (u0, (k + 1) * 0.07)])
        acc[3] += 2 * len(stem)
        V = np.array(V)
        if not self.ok(V):
            self.rejected += 1; return
        self.commit(V, F, U); self.stats['C'] += 1; self.protr['C'].append(root[1] - V[:, 1].min())

    # ---- D: creeping fig groundcover leaves
    def fig_leaf(self, x, z, acc):
        rng = self.rng
        if not inside(x, z, 0.012):
            return False
        s = rng.uniform(0.025, 0.048)
        yb = float(ybase(x, z))
        c = np.array([x, yb - rng.uniform(0.003, 0.03), z])
        ang = rng.uniform(0, 2 * math.pi)
        Vd = nrm([math.cos(ang), rng.uniform(-0.7, 0.1), math.sin(ang) - 0.35])
        Nn = nrm(np.array([rng.normal(0, 0.35), -1.0, rng.normal(0.25, 0.3)]))
        Nn = nrm(Nn - np.dot(Nn, Vd) * Vd); Ud = nrm(np.cross(Nn, Vd))
        pts = [(0, 0), (-0.40, 0.42), (0, 1.0), (0.40, 0.42)]
        u0 = (0.75 if rng.random() < 0.7 else 0.5) + rng.uniform(0.04, 0.21); v0 = rng.uniform(0, 1)
        P = np.array([c + Ud * a * s + Vd * b * s - Nn * 0.15 * s * abs(a) / 0.4 for a, b in pts])
        if not self.ok(P):
            return False
        V, F, U = acc
        base = len(V)
        V.extend(P)
        F += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
        uv = [(u0 + a * s, v0 + b * s) for a, b in pts]
        U += [[uv[0], uv[1], uv[2]], [uv[0], uv[2], uv[3]]]
        self.stats['D'] += 1
        return True

    def fig_fill(self, n_random, cell=0.04, per_bare=3):
        """Groundcover: some random patches, then fill every 4 cm cell the other plants left bare."""
        rng = self.rng
        acc = ([], [], [])
        k = 0
        while k < n_random:
            x = rng.uniform(-RA, RA); z = rng.uniform(ZS, ZS + RA)
            if fbm2(x, z, 4, 21) < 0.5:      # patchy
                continue
            k += self.fig_leaf(x, z, acc)
        # the sign clearing keeps only low cover: give it a denser carpet of groundcover leaves
        x0, x1, z0, z1 = SIGN_ZONE
        k = 0
        while k < 1400:
            k += self.fig_leaf(rng.uniform(x0, x1), rng.uniform(z0, z1), acc)
        # coverage of everything placed so far, projected on the wall plane
        Vall = np.array(self.mb.v + list(acc[0])) if acc[0] else np.array(self.mb.v)
        nx = int(2 * RA / cell) + 1; nz = int(RA / cell) + 1
        cov = np.zeros((nz, nx))
        if len(Vall):
            ix = ((Vall[:, 0] + RA) / cell).astype(int); iz = ((Vall[:, 2] - ZS) / cell).astype(int)
            ok = (ix >= 0) & (ix < nx) & (iz >= 0) & (iz < nz)
            np.add.at(cov, (iz[ok], ix[ok]), 1)
        bare = 0
        for j in range(nz):
            for i in range(nx):
                x = -RA + (i + 0.5) * cell; z = ZS + (j + 0.5) * cell
                if not inside(x, z, 0.0) or cov[j, i] >= 10:
                    continue
                bare += 1
                for _ in range(per_bare if cov[j, i] < 2 else 1):
                    self.fig_leaf(x + rng.uniform(-cell / 2, cell / 2), z + rng.uniform(-cell / 2, cell / 2), acc)
        self.commit(np.array(acc[0]), acc[1], acc[2])
        return bare


def poisson(rng, n_try, dmin, others=(), avoid=None):
    pts = []
    for _ in range(n_try):
        x = rng.uniform(-RA, RA); z = rng.uniform(ZS, ZS + RA)
        if not inside(x, z, 0.05):
            continue
        if avoid is not None and avoid(x, z):
            continue
        if any((x - a) ** 2 + (z - b) ** 2 < dmin ** 2 for a, b in pts):
            continue
        if any((x - a) ** 2 + (z - b) ** 2 < dd ** 2 for (a, b), dd in others):
            continue
        pts.append((x, z))
    return pts


def in_sign_zone(x, z, pad=0.0):
    x0, x1, z0, z1 = SIGN_ZONE
    return x0 - pad < x < x1 + pad and z0 - pad < z < z1 + pad


def build_plants():
    rng = np.random.default_rng(SEED)
    pl = Plants(rng)
    zone_pad = lambda x, z: in_sign_zone(x, z, 0.03)
    bn = poisson(rng, 8000, 0.30, avoid=zone_pad)
    bos = poisson(rng, 40000, 0.125, others=[(p, 0.15) for p in bn], avoid=zone_pad)
    short = poisson(rng, 6000, 0.075, avoid=lambda x, z: not in_sign_zone(x, z, 0.02))
    vines = poisson(rng, 8000, 0.13, others=[(p, 0.10) for p in bn])
    for x, z in bn:
        pl.birdsnest(np.array([x, float(ybase(x, z)), z]))
    for x, z in bos:
        upper = z > ZS + 0.9
        kind = 'hanging' if (upper and rng.random() < 0.35) else 'normal'
        pl.boston_clump(np.array([x, float(ybase(x, z)), z]), big=(rng.random() < 0.55), kind=kind)
    for x, z in short:
        pl.boston_clump(np.array([x, float(ybase(x, z)), z]), big=False, kind='short')
    for x, z in vines:
        pl.vine(np.array([x, float(ybase(x, z)) - 0.01, z]))
    bare = pl.fig_fill(2500)
    ob = pl.mb.build('fern')
    L.clean(ob, 1e-7)
    print('plants', pl.stats, 'rejected', pl.rejected, 'roots bn/bos/short/vine', len(bn), len(bos), len(short),
          len(vines), 'bare cells filled', bare)
    for k, v in pl.protr.items():
        if v:
            print(' protrusion', k, 'min %.3f median %.3f max %.3f' % (min(v), float(np.median(v)), max(v)))
    return ob, pl


def build():
    L.reset()
    panel = build_panel()
    moss = build_moss()
    fern, pl = build_plants()
    ob = L.join([panel, moss, fern], 'f89.arch.reception_backdrop.fernwall_470')
    L.merge_slots(ob)
    lo, hi = L.bounds(ob)
    print('size', (hi - lo).round(4), 'lo', lo.round(4), 'hi', hi.round(4))
    L.export_glb(ob, OUT)
    return ob, pl


if __name__ == '__main__':
    build()
