"""Job 77 kit89_reception, piece 1: the curved reception counter from floor8-elevator-entry.png.

A shallow arc counter with rounded ends. Visitor side (-Y): real convex vertical reeds (slot oak_fluted) on a
recessed black toe kick with a shadow gap, a dark stone cap band (slot stone) that wraps both rounded ends.
Staff side (+Y): a lower dark-oak work surface (slot oak_dark) with two cable grommets, two drawer pedestals
(slot oak, black finger pulls) and a centre gable splitting it into two seated stations.
Floor piece: sits on Z=0, centred on its footprint, visitor side faces -Y.

Run:  <bpyenv>/bin/python build_counter.py   ->  f89.furn.reception_counter.arc_470.glb
"""
import math
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import f89lib as L  # noqa: E402

OUT = os.path.join(L.HERE, 'f89.furn.reception_counter.arc_470.glb')

# ---- plan geometry (metres). Arcs are centred on C = (0, YC); u(phi) = (sin phi, -cos phi) points to the visitor.
R_V = 4.30            # valley line of the reeds (front face of the carcass)
REED = 0.034          # reed crest height above the valley line
R_WI = 3.58           # staff-side face of the structure (pedestal fronts)
R_MID = (R_V + R_WI) / 2
RC = (R_V - R_WI) / 2  # end-cap radius at the valley line (0.36)
ALPHA = math.radians(29.5)
STONE_OUT = 0.05      # stone cap overhang beyond the valley line (15 mm past the reed crests)
STONE_DEPTH = 0.30
R_SI = R_V + STONE_OUT - STONE_DEPTH
WS_IN = R_WI - 0.03   # work surface overhang on the staff side
SHELL_T = 0.09        # carcass depth behind the reed valleys (the toe kick tucks under it)
# heights
Z_TK = 0.09           # toe kick height
TK_IN = 0.05          # toe kick recess behind the reed valleys (~85 mm behind the crests)
Z_SHELL = 0.74
Z_WS0, Z_WS1 = 0.71, 0.74
Z_ST1 = 0.78
YC = 0.0              # set after build: the piece is re-centred on its footprint


def u(phi):
    return np.array([math.sin(phi), -math.cos(phi)])


def t(phi):
    return np.array([math.cos(phi), math.sin(phi)])


C = np.array([0.0, 0.0])
QL = C + R_MID * u(-ALPHA)
QR = C + R_MID * u(ALPHA)


def front_path(delta, n_cap=48, n_arc=160):
    """Open path at offset delta from the valley line: left cap (inner->outer), front arc, right cap (outer->inner).
    Returns points (N,2) and outward normals (N,2)."""
    P, N = [], []
    for k in range(n_cap):
        g = math.pi * k / n_cap
        d = -u(-ALPHA) * math.cos(g) - t(-ALPHA) * math.sin(g)
        P.append(QL + (RC + delta) * d); N.append(d)
    for k in range(n_arc + 1):
        ph = -ALPHA + 2 * ALPHA * k / n_arc
        P.append(C + (R_V + delta) * u(ph)); N.append(u(ph))
    for k in range(1, n_cap + 1):
        g = math.pi * k / n_cap
        d = u(ALPHA) * math.cos(g) + t(ALPHA) * math.sin(g)
        P.append(QR + (RC + delta) * d); N.append(d)
    return np.array(P), np.array(N)


def resample(P, N, s_new):
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    Px = np.interp(s_new, s, P[:, 0]); Py = np.interp(s_new, s, P[:, 1])
    Nx = np.interp(s_new, s, N[:, 0]); Ny = np.interp(s_new, s, N[:, 1])
    Nn = np.c_[Nx, Ny]; Nn /= np.linalg.norm(Nn, axis=1)[:, None]
    return np.c_[Px, Py], Nn, s[-1]


def reeds(mb):
    """Visitor-side shell: convex reeds between the toe kick and the stone cap, closed at both ends."""
    P0, N0 = front_path(0.0, 96, 400)
    seg = np.linalg.norm(np.diff(P0, axis=0), axis=1); Ltot = seg.sum()
    n_reeds = int(round(Ltot / 0.095)); pitch = Ltot / n_reeds
    g = 0.07; K = 12
    fr = [0.0] + [g + (1 - 2 * g) * (1 - math.cos(math.pi * k / K)) / 2 for k in range(K + 1)]
    s_list, prof, rid = [], [], []
    for r in range(n_reeds):
        for j, f in enumerate(fr):
            s_list.append((r + f) * pitch); rid.append(r)
            tt = (f - g) / (1 - 2 * g)
            prof.append(0.0 if j == 0 else REED * math.sqrt(max(0.0, 1 - (2 * tt - 1) ** 2)))
    s_list.append(Ltot); prof.append(0.0); rid.append(n_reeds - 1)
    rng = np.random.default_rng(77)
    ru = rng.uniform(0, 1, n_reeds); rv = rng.uniform(0, 1, n_reeds)   # each stave cut from a different board
    s_arr = np.array(s_list); prof = np.array(prof)
    P, N, _ = resample(P0, N0, s_arr)
    rows = [(Z_TK, 0.80, -0.002), (Z_TK + 0.005, 1.0, 0.0), (Z_SHELL - 0.005, 1.0, 0.0), (Z_SHELL, 0.80, -0.002)]
    ncol = len(s_arr)
    verts = []; uvs_rows = []
    for z, sc, d in rows:
        Q = P + N * (prof * sc + d)[:, None]
        verts.extend([(q[0], q[1], z) for q in Q])
        uu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
        uvs_rows.append(uu)
    faces, fuv = [], []
    for j in range(len(rows) - 1):
        for i in range(ncol - 1):
            a = j * ncol + i
            faces.append((a, a + 1, a + ncol + 1, a + ncol))
            du, dv = ru[rid[i]], rv[rid[i]]
            fuv.append([(uvs_rows[j][i] + du, rows[j][0] + dv), (uvs_rows[j][i + 1] + du, rows[j][0] + dv),
                        (uvs_rows[j + 1][i + 1] + du, rows[j + 1][0] + dv), (uvs_rows[j + 1][i] + du, rows[j + 1][0] + dv)])
    base = mb.add(verts, faces, 'oak_fluted', fuv, smooth=True)
    # back face of the shell (modesty panel seen from the staff side), bottom and top closing strips, end caps
    Pb, Nb, _ = resample(*front_path(-SHELL_T, 96, 400), s_arr * (front_len(-SHELL_T) / Ltot))
    zb0, zb1 = Z_TK, Z_SHELL
    bv = [(p[0], p[1], zb0) for p in Pb] + [(p[0], p[1], zb1) for p in Pb]
    off = len(mb.v)
    mb.v.extend([tuple(map(float, v)) for v in bv])
    sb = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pb, axis=0), axis=1))]
    for i in range(ncol - 1):
        a, b_ = off + i, off + i + 1
        mb.f.append((b_, a, a + ncol, b_ + ncol)); mb.mat.append('oak'); mb.smooth.append(False)
        mb.uv.append([(-sb[i + 1], zb0), (-sb[i], zb0), (-sb[i], zb1), (-sb[i + 1], zb1)])
        # bottom strip: front row 0 to back bottom
        fa, fb = base + i, base + i + 1
        mb.f.append((fb, fa, a, b_)); mb.mat.append('oak'); mb.smooth.append(False); mb.uv.append(None)
        # top strip
        ta, tb = base + 3 * ncol + i, base + 3 * ncol + i + 1
        mb.f.append((ta, tb, b_ + ncol, a + ncol)); mb.mat.append('oak'); mb.smooth.append(False); mb.uv.append(None)
    # end caps of the shell (at both inner tangent points): polygon over the 4 front rows + 2 back rows
    for i_front, i_back, rev in ((0, off, False), (ncol - 1, off + ncol - 1, True)):
        loop = [base + i_front, base + ncol + i_front, base + 2 * ncol + i_front, base + 3 * ncol + i_front,
                i_back + ncol, i_back]
        if rev:
            loop = loop[::-1]
        mb.f.append(tuple(loop)); mb.mat.append('oak'); mb.smooth.append(False); mb.uv.append(None)
    return Ltot


def front_len(delta):
    P, _ = front_path(delta, 96, 400)
    return np.linalg.norm(np.diff(P, axis=0), axis=1).sum()


def cap_fill(mb):
    """Bottom plate inside each rounded end (closes the cap interior seen from floor level)."""
    for Q, sgn in ((QL, -1), (QR, 1)):
        pts = []
        for k in range(33):
            gg = math.pi * k / 32
            if sgn < 0:
                d = -u(-ALPHA) * math.cos(gg) - t(-ALPHA) * math.sin(gg)
            else:
                d = u(ALPHA) * math.cos(gg) + t(ALPHA) * math.sin(gg)
            pts.append(Q + (RC - SHELL_T) * d)
        V = [(p[0], p[1], Z_TK) for p in pts]
        pp = np.array(pts)
        area = 0.5 * np.sum(pp[:, 0] * np.roll(pp[:, 1], -1) - np.roll(pp[:, 0], -1) * pp[:, 1])
        F = [tuple(range(len(V)))[::-1] if area > 0 else tuple(range(len(V)))]   # face down
        mb.add(V, F, 'oak')


def prism(mb, poly, z0, z1, slot):
    """Extruded plan polygon (CCW) with planar top/bottom UVs and perimeter-length side UVs."""
    poly = np.asarray(poly)
    area = 0.5 * np.sum(poly[:, 0] * np.roll(poly[:, 1], -1) - np.roll(poly[:, 0], -1) * poly[:, 1])
    if area < 0:
        poly = poly[::-1]
    n = len(poly)
    V = [(p[0], p[1], z0) for p in poly] + [(p[0], p[1], z1) for p in poly]
    F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    U = [[(V[i][0], -V[i][1]) for i in F[0]], [(V[i][0], V[i][1]) for i in F[1]]]
    sd = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([poly, poly[:1]]), axis=0), axis=1))]
    for i in range(n):
        j = (i + 1) % n
        F.append((i, j, j + n, i + n))
        U.append([(sd[i], z0), (sd[i + 1], z0), (sd[i + 1], z1), (sd[i], z1)])
    return mb.add(V, F, slot, U)


def stone_poly():
    pts = []
    for k in range(64):
        gg = math.pi * k / 64
        pts.append(QL + (RC + STONE_OUT) * (-u(-ALPHA) * math.cos(gg) - t(-ALPHA) * math.sin(gg)))
    for k in range(241):
        ph = -ALPHA + 2 * ALPHA * k / 240
        pts.append(C + (R_V + STONE_OUT) * u(ph))
    for k in range(1, 65):
        gg = math.pi * k / 64
        pts.append(QR + (RC + STONE_OUT) * (u(ALPHA) * math.cos(gg) + t(ALPHA) * math.sin(gg)))
    pts.append(C + R_SI * u(ALPHA))
    for k in range(1, 240):
        ph = ALPHA - 2 * ALPHA * k / 240
        pts.append(C + R_SI * u(ph))
    pts.append(C + R_SI * u(-ALPHA))
    return np.array(pts)


def ws_poly():
    pts = [C + (R_V - SHELL_T - 0.002) * u(-ALPHA + 2 * ALPHA * k / 240) for k in range(241)]
    pts += [C + WS_IN * u(ALPHA - 2 * ALPHA * k / 240) for k in range(241)]
    return np.array(pts)


def toe_kick(mb):
    Po, No = front_path(-TK_IN, 96, 400)
    Pi = Po - No * 0.03
    n = len(Po)
    V = [(p[0], p[1], 0.0) for p in Po] + [(p[0], p[1], Z_TK) for p in Po] + \
        [(p[0], p[1], 0.0) for p in Pi] + [(p[0], p[1], Z_TK) for p in Pi]
    F = []
    for i in range(n - 1):
        F.append((i, i + 1, n + i + 1, n + i))                    # outer face
        F.append((2 * n + i + 1, 2 * n + i, 3 * n + i, 3 * n + i + 1))  # inner face
        F.append((n + i, n + i + 1, 3 * n + i + 1, 3 * n + i))    # top
    F.append((0, n, 3 * n, 2 * n))
    F.append((n - 1, 3 * n - 1, 4 * n - 1, 2 * n - 1))
    mb.add(V, F, 'black_metal')


def obox(mb, a0, a1, b0, b1, z0, z1, phi, slot):
    """Box in the local frame of angle phi: a along the tangent, b = radius from C (outward), z up.
    UVs come from local coordinates (real-world metres, no projection skew)."""
    uu, tt = u(phi), t(phi)
    def W(a, b, z):
        p = C + b * uu + a * tt
        return (p[0], p[1], z)
    Lc = [(a0, b0, z0), (a1, b0, z0), (a1, b1, z0), (a0, b1, z0), (a0, b0, z1), (a1, b0, z1), (a1, b1, z1), (a0, b1, z1)]
    V = [W(*c) for c in Lc]
    # outward normals in local: bottom, top, b0 side (-b), a1 side, b1 side (+b), a0 side
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    def uvf(face, ax):
        out = []
        for i in face:
            a, b, z = Lc[i]
            out.append({'z': (a, b), 'b': (a, z), 'a': (b, z)}[ax])
        return out
    U = [uvf(F[0], 'z'), uvf(F[1], 'z'), uvf(F[2], 'b'), uvf(F[3], 'a'), uvf(F[4], 'b'), uvf(F[5], 'a')]
    # (a, b) -> world goes through (t(phi), u(phi)), whose determinant is -1 (a mirror), so the local winding
    # above would come out inside out. Reverse each face, and its UV corners with it, when the frame is mirrored.
    if tt[0] * uu[1] - tt[1] * uu[0] < 0:
        F = [f[::-1] for f in F]
        U = [uv[::-1] for uv in U]
    return mb.add(V, F, slot, U)


def cylinder(mb, cx, cy, r, z0, z1, slot, n=32):
    V = [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n), z) for z in (z0, z1)
         for k in range(n)]
    F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    U = [[(V[i][0], V[i][1]) for i in F[0]], [(V[i][0], V[i][1]) for i in F[1]]]
    for k in range(n):
        a0 = 2 * math.pi * r * k / n; a1 = 2 * math.pi * r * (k + 1) / n
        U.append([(a0, z0), (a1, z0), (a1, z1), (a0, z1)])
    mb.add(V, F, slot, U)


def staff_side(mb):
    r_back = R_V - SHELL_T
    # closure panels at the cap junctions (close the rounded ends toward the knee space)
    obox(mb, -0.02, 0.0, R_WI, r_back, Z_TK, Z_WS0, ALPHA, 'oak')
    obox(mb, 0.0, 0.02, R_WI, r_back, Z_TK, Z_WS0, -ALPHA, 'oak')
    # centre gable
    obox(mb, -0.0125, 0.0125, R_WI + 0.01, r_back, 0.0, Z_WS0, 0.0, 'oak')
    # two drawer pedestals next to the rounded ends
    for sgn in (-1, 1):
        phc = sgn * (ALPHA - (0.02 + 0.229) / R_WI)
        obox(mb, -0.225, 0.225, R_WI + 0.019, r_back - 0.002, Z_TK, Z_WS0, phc, 'oak')          # carcass
        obox(mb, -0.205, 0.205, R_WI + 0.06, r_back - 0.03, 0.0, Z_TK, phc, 'black_metal')       # recessed plinth
        z = Z_TK + 0.003
        for hgt in (0.25, 0.20, Z_WS0 - 0.003 - (Z_TK + 0.003 + 0.25 + 0.003 + 0.20 + 0.003)):
            obox(mb, -0.2235, 0.2235, R_WI, R_WI + 0.019, z, z + hgt, phc, 'oak')                  # drawer front
            # black finger-pull rail along the top edge of each front
            obox(mb, -0.15, 0.15, R_WI - 0.014, R_WI + 0.001, z + hgt - 0.016, z + hgt - 0.004, phc, 'black_metal')
            z += hgt + 0.003


def build():
    L.reset()
    parts = []
    mb = L.MeshBuilder(); Lf = reeds(mb); cap_fill(mb)
    shell = mb.build('shell'); L.weld(shell, 1e-6); L.sharp_by_angle(shell, 40)
    L.bevel(shell, 0.0015, 1, 60, harden=False); parts.append(shell)
    mb = L.MeshBuilder(); prism(mb, stone_poly(), Z_WS1, Z_ST1, 'stone')
    stone = mb.build('stone'); L.bevel(stone, 0.004, 3, 30, harden=False); parts.append(stone)
    mb = L.MeshBuilder(); prism(mb, ws_poly(), Z_WS0, Z_WS1, 'oak_dark')
    ws = mb.build('ws'); L.bevel(ws, 0.003, 2, 30, harden=False); parts.append(ws)
    mb = L.MeshBuilder(); toe_kick(mb)
    tk = mb.build('toekick'); L.bevel(tk, 0.002, 1, 30, harden=False); parts.append(tk)
    mb = L.MeshBuilder(); staff_side(mb)
    st = mb.build('staff'); L.bevel(st, 0.002, 2, 30, harden=False); parts.append(st)
    mb = L.MeshBuilder()
    for sgn in (-1, 1):
        p = C + 3.92 * u(sgn * ALPHA * 0.45)
        cylinder(mb, p[0], p[1], 0.032, Z_WS1 - 0.004, Z_WS1 + 0.0025, 'black_metal')
        cylinder(mb, p[0], p[1], 0.024, Z_WS1 + 0.0025, Z_WS1 + 0.0032, 'black_metal', 24)
    gr = mb.build('grommets'); L.bevel(gr, 0.0008, 1, 30, harden=False); parts.append(gr)
    ob = L.join(parts, 'f89.furn.reception_counter.arc_470')
    L.merge_slots(ob)
    # centre on footprint
    lo, hi = L.bounds(ob)
    ctr = (lo + hi) / 2
    for v in ob.data.vertices:
        v.co.x -= ctr[0]; v.co.y -= ctr[1]; v.co.z -= lo[2]
    lo, hi = L.bounds(ob)
    print('reeds', Lf, 'size', (hi - lo).round(4), 'lo', lo.round(4))
    L.export_glb(ob, OUT)
    return ob, (hi - lo)


if __name__ == '__main__':
    build()
