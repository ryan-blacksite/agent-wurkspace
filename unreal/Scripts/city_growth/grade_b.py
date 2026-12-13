import os
"""grade_b (offline, numpy): heights.bin + boxes.json -> graded.bin, graded.png (RG-encoded RGBA8), preview.png, grade_b.txt.

The design (job 21, Ryan Dec 13: "Go ahead with grading the land (job 21) so the ring 2 roads and empty lots can build"):
- Region: ring 1 outskirts + ring 2 (outskirts_plan.OUTER_RING2), minus the downtown core, clipped to the landscape.
- A lattice node at every street crossing (12 m pitch... 120 m). Each node starts at the mean ground within 40 m, then the
  lattice is slope-limited so no street between two nodes is steeper than 5 % (10 % in Hillside, which is meant to
  terrace up the hill). Nodes with anything built within 20 m, and nodes on the downtown edge, are locked to today's ground.
- The graded surface is the bilinear surface through the nodes (so streets run straight at an even grade and blocks are
  gently tilted planes, not boxes).
- Anything built (every visible mesh footprint, roads and paving included, except the terrain scrub terrx_) is fixed:
  the ground under it and 3 m round it doesn't move; the grade blends into it over 15 m, and into the untouched hills at
  the region's edge over 40 m (smoothstep).
"""
import json, math, struct, sys, zlib
import numpy as np

G = os.environ.get("GRADE_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Saved", "Grade") + "/"
N, X0, STEP = 2017, -100800.0, 100.0
log = []
H16 = np.fromfile(G + "heights.bin", "<u2").reshape(N, N)          # [iy, ix]
H = -3700.0 + (H16.astype(np.float64) - 32768.0) / 128.0 * 100.0
xs = X0 + STEP * np.arange(N)
XX, YY = np.meshgrid(xs, xs)                                        # XX[iy, ix] = x


def rect(x0, x1, y0, y1):
    return (XX >= x0) & (XX <= x1) & (YY >= y0) & (YY <= y1)


CORE = (-55330.0, -7330.0, -37500.0, 25500.0)
M = rect(-115330, -7330, -97500, 85500) & ~((XX > CORE[0]) & (XX < CORE[1]) & (YY > CORE[2]) & (YY < CORE[3]))

# ---- fixed cells: everything built (+3 m), except the terrain scrub and the pieces of jobs that are re-run after the
# grading (they trace the new ground and rebuild on it)
MOVABLE = ("terrx_", "onorx_", "osoux_", "owesx_", "onwx_", "hdix_", "nwix_", "artix_", "upix_", "stix_", "gdnx_",
           "sptx_", "tchx_", "wlnx_", "hilx_", "oldx_", "r2rdx_")
B = json.load(open(G + "boxes.json"))
F = np.zeros((N, N), bool)
CAPr = np.full((N, N), np.inf)
nb = ncap = 0
for b in B:
    if b[6].startswith(MOVABLE) or b[6].startswith("gridx_"):   # gridx_: downtown's own edge strips (the core rule covers them)
        continue
    x0, x1, y0, y1 = b[0] - 300, b[1] + 300, b[2] - 300, b[3] + 300
    i0, i1 = int(math.floor((x0 - X0) / STEP)), int(math.ceil((x1 - X0) / STEP))
    j0, j1 = int(math.floor((y0 - X0) / STEP)), int(math.ceil((y1 - X0) / STEP))
    i0, j0 = max(i0, 0), max(j0, 0)
    i1, j1 = min(i1, N - 1), min(j1, N - 1)
    if i0 > i1 or j0 > j1:
        continue
    if b[4] < H[j0:j1 + 1, i0:i1 + 1].max() - 100.0:
        # the landscape pokes up through it (it stands on a mesh, or is sunk): it doesn't hold the hill up; it caps
        # the ground at 20 cm under its bottom instead (see CAP below)
        CAPr[j0:j1 + 1, i0:i1 + 1] = np.minimum(CAPr[j0:j1 + 1, i0:i1 + 1], b[4] - 20.0)
        ncap += 1
        continue
    F[j0:j1 + 1, i0:i1 + 1] = True
    nb += 1
log.append("capping boxes (landscape pokes through them) %d" % ncap)
log.append("fixed boxes %d; fixed cells in region %.1f %%" % (nb, 100.0 * (F & M).sum() / M.sum()))

# ---- lattice
LX = [-113830.0 + 12000.0 * k for k in range(9)] + [-7330.0]        # -113830 .. -17830, then the Paseo edge
LY = [-96000.0 + 12000.0 * k for k in range(16)]                    # -96000 .. 84000


def idx(v):
    return int(round((v - X0) / STEP))


def inland(x, y):
    return X0 <= x <= -X0 and X0 <= y <= -X0


J = np.full((len(LY), len(LX)), np.nan)
lock = np.zeros_like(J, bool)
hill = np.zeros_like(J, bool)
for a, y in enumerate(LY):
    for c, x in enumerate(LX):
        if not inland(x, y):
            continue
        i, j = idx(x), idx(y)
        r = 40
        sl = (slice(max(j - r, 0), j + r + 1), slice(max(i - r, 0), i + r + 1))
        J[a, c] = H[sl].mean()
        on_core = CORE[0] - 1600 <= x <= CORE[1] and CORE[2] - 1600 <= y <= CORE[3] + 1600
        built = F[max(j - 20, 0):j + 21, max(i - 20, 0):i + 21].any()
        paseo_edge = x == LX[-1] and CORE[2] - 1600 <= y <= CORE[3] + 1600
        bay_edge = x == LX[-1] and abs(y) <= 60000 and not paseo_edge     # beside the bay / River Walk: keep today's ground
        if bay_edge:
            J[a, c] = H[j, i]
            lock[a, c] = True
        elif on_core or paseo_edge:
            J[a, c] = -3800.0          # downtown's street level (downtown stands on its own ground meshes, not the landscape)
            lock[a, c] = True
        elif built:
            J[a, c] = H[j, i]
            lock[a, c] = True
        hill[a, c] = x <= -53830 and 60000 <= y <= 84000
log.append("nodes %d, locked %d, off the landscape %d" % (np.isfinite(J).sum(), lock.sum(), np.isnan(J).sum()))
J0 = J.copy()
edges = []
for a in range(len(LY)):
    for c in range(len(LX)):
        for da, dc in ((0, 1), (1, 0)):
            b, d = a + da, c + dc
            if b < len(LY) and d < len(LX) and np.isfinite(J[a, c]) and np.isfinite(J[b, d]):
                L = abs(LX[d] - LX[c]) + abs(LY[b] - LY[a])
                s = 0.10 if (hill[a, c] and hill[b, d]) else 0.05
                edges.append((a, c, b, d, s * L))
for it in range(4000):
    worst = 0.0
    for a, c, b, d, lim in edges:
        diff = J[b, d] - J[a, c]
        over = abs(diff) - lim
        if over <= 1e-3:
            continue
        worst = max(worst, over)
        sgn = 1.0 if diff > 0 else -1.0
        la, lb = lock[a, c], lock[b, d]
        if la and lb:
            continue
        if la:
            J[b, d] -= sgn * over
        elif lb:
            J[a, c] += sgn * over
        else:
            J[a, c] += sgn * over / 2
            J[b, d] -= sgn * over / 2
    if worst < 1.0:
        break
viol = [(LX[c], LY[a], LX[d], LY[b], round(abs(J[b, d] - J[a, c]) - lim)) for a, c, b, d, lim in edges if abs(J[b, d] - J[a, c]) - lim > 5]
log.append("slope limit: %d iterations; edges still too steep (both ends locked): %d %s" % (it + 1, len(viol), viol[:12]))
# fill nodes off the landscape from their east neighbour
for a in range(len(LY)):
    for c in range(len(LX) - 2, -1, -1):
        if np.isnan(J[a, c]):
            J[a, c] = J[a, c + 1]
mv = np.abs(J - J0)[np.isfinite(J0)]
log.append("node moves: mean %.0f cm, max %.0f cm" % (mv.mean(), mv.max()))

# ---- bilinear design surface
LXa, LYa = np.array(LX), np.array(LY)
ci = np.clip(np.searchsorted(LXa, XX, side="right") - 1, 0, len(LX) - 2)
ai = np.clip(np.searchsorted(LYa, YY, side="right") - 1, 0, len(LY) - 2)
tx = np.clip((XX - LXa[ci]) / (LXa[ci + 1] - LXa[ci]), 0, 1)
ty = np.clip((YY - LYa[ai]) / (LYa[ai + 1] - LYa[ai]), 0, 1)
D = (J[ai, ci] * (1 - tx) * (1 - ty) + J[ai, ci + 1] * tx * (1 - ty) + J[ai + 1, ci] * (1 - tx) * ty + J[ai + 1, ci + 1] * tx * ty)
D = np.maximum(D, -3800.0)


# ---- blend weights (Chebyshev distance by repeated 3x3 dilation)
def dist_from(mask, cap):
    d = np.full((N, N), float(cap))
    cur = mask.copy()
    d[cur] = 0
    for k in range(1, cap + 1):
        nxt = cur.copy()
        nxt[1:, :] |= cur[:-1, :]; nxt[:-1, :] |= cur[1:, :]
        nxt[:, 1:] |= cur[:, :-1]; nxt[:, :-1] |= cur[:, 1:]
        newly = nxt & ~cur
        d[newly] = k
        cur = nxt
    return d


# Inside the city footprint M the grade is full strength, except within 15 m of anything fixed. Outside it (west,
# north and south only: never toward the core, the Paseo or the bay) it fades back into the untouched hills over
# 250 m +- 75 m, a wavy edge so the cut reads as a hillside, not a straight cliff.
EDGE = 250
CORE_PAD = (XX > CORE[0] - 100) & (XX < -7330 + 100) & (YY > CORE[2] - 100) & (YY < CORE[3] + 100)
OUTSIDE_OK = (XX <= -7330) & ~CORE_PAD
dOut = dist_from(M, EDGE + 60)                        # distance from the footprint, for cells outside it
rng = np.random.default_rng(21)
coarse = rng.uniform(-1, 1, (24, 24))
cx = np.linspace(0, 23, N)
nz = np.array([np.interp(cx, np.arange(24), coarse[k]) for k in range(24)])            # 24 x N
nz = np.array([np.interp(cx, np.arange(24), nz[:, i]) for i in range(N)]).T             # N x N
width = EDGE * (1.0 + 0.3 * nz)
tO = np.clip(1.0 - dOut / width, 0, 1)
wOut = tO * tO * (3 - 2 * tO)
dF = dist_from(F | (~M & ~OUTSIDE_OK & ~CORE_PAD & ~((XX > -7330) & (np.abs(YY) > 45000))), 15)
tF = np.clip(dF / 15.0, 0, 1)
wF = tF * tF * (3 - 2 * tF)
# East of x -7330 the edge may fade only on the bare hills well north and south of downtown (|y| > 45 m, full from
# 60 m), never near the Paseo, the River Walk or the bay.
fy = np.clip((np.abs(YY) - 45000.0) / 15000.0, 0, 1)
fy = fy * fy * (3 - 2 * fy)
EAST_OK = (XX > -7330) & (fy > 0)
w = np.where(M, wF, np.where(OUTSIDE_OK, np.minimum(wOut, wF), np.where(EAST_OK, np.minimum(wOut, wF) * fy, 0.0)))
Gz = H + w * (D - H)
# Downtown (the core): it stands on its own ground meshes at street level (z -3800), but in places the landscape
# pokes up through it (the south-west blocks reach z +500). Cut any landscape there to just under the street base
# course (-3820); never fill. Anything downtown that stands on those hills (its bottom above z -3700) stays fixed.
CORE_M = (XX > CORE[0]) & (XX < CORE[1]) & (YY > CORE[2]) & (YY < CORE[3])
FC = np.zeros((N, N), bool)
for b in B:
    if b[4] <= -3700 or b[1] < CORE[0] or b[0] > CORE[1] or b[3] < CORE[2] or b[2] > CORE[3]:
        continue
    i0, i1 = max(int((b[0] - 300 - X0) // STEP), 0), min(int((b[1] + 300 - X0) // STEP) + 1, N - 1)
    j0, j1 = max(int((b[2] - 300 - X0) // STEP), 0), min(int((b[3] + 300 - X0) // STEP) + 1, N - 1)
    FC[j0:j1 + 1, i0:i1 + 1] = True
tC = np.clip(dist_from(FC | ((XX >= -7330) & (np.abs(YY) < 45000)), 15) / 15.0, 0, 1)
wC = tC * tC * (3 - 2 * tC)
GC = H + wC * (np.minimum(H, -3820.0) - H)
Gz[CORE_M] = GC[CORE_M]
log.append("downtown: %d cells cut (max %.0f cm); %d cells kept under things standing on the hills" % (
    ((H - GC)[CORE_M] > 5).sum(), (H - GC)[CORE_M].max(), (FC & CORE_M).sum()))
WRITE = M | CORE_M | (OUTSIDE_OK & (wOut > 0)) | (EAST_OK & (wOut > 0))
# Never bury anything: under every capping box the ground stays 20 cm below its bottom, and round it the ground may
# rise no steeper than 1 in 2 (out to 40 m), so nothing is buried and no pinnacle is left beside it.
CAP = CAPr.copy()
for k in range(40):
    for dj, di, c in ((1, 0, 50.0), (-1, 0, 50.0), (0, 1, 50.0), (0, -1, 50.0), (1, 1, 70.7), (1, -1, 70.7), (-1, 1, 70.7), (-1, -1, 70.7)):
        sh = np.full((N, N), np.inf)
        sh[max(dj, 0):N + min(dj, 0), max(di, 0):N + min(di, 0)] = CAP[max(-dj, 0):N + min(-dj, 0), max(-di, 0):N + min(-di, 0)] + c
        np.minimum(CAP, sh, out=CAP)
capped = WRITE & (CAP < Gz)
Gz = np.where(WRITE, np.minimum(Gz, CAP), Gz)
log.append("cells lowered by the no-burying cap: %d" % capped.sum())
chg = np.abs(Gz - H)
log.append("changed cells (>5 cm): %d (%.0f ha); max change %.0f cm; cut %.0f, fill %.0f (m3 x1000)" % (
    (chg > 5).sum(), (chg > 5).sum() / 100.0, chg.max(), np.clip(H - Gz, 0, None).sum() / 1000.0, np.clip(Gz - H, 0, None).sum() / 1000.0))

# ---- per-block check: ground variation over the free part of each block (what the lot jobs test, roughly)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import outskirts_plan as OP
rows = []
for dname, d in OP.DISTRICTS.items():
    good = tot = 0
    for c in d["cols"]:
        for r in d["rows"]:
            x0, x1, y0, y1 = OP.block("%s-%s" % (c, r))
            m = rect(x0 + 1500, x1 - 1500, y0 + 1500, y1 - 1500)
            if not m.any():
                continue
            free = m & ~F
            tot += 1
            if free.sum() < 100:
                good += 1
                continue
            before = np.ptp(H[free]); after = np.ptp(Gz[free])
            good += after <= (1200 if dname == "hillside" else 600)
    rows.append("%s: %d of %d blocks under 6 m on their free ground" % (dname, good, tot))
log += rows

out16 = np.clip(np.round((Gz + 3700.0) / 100.0 * 128.0 + 32768.0), 0, 65535).astype("<u2")
out16[~WRITE] = H16[~WRITE]
out16.tofile(G + "graded.bin")
log.append("unchanged outside the graded area: %s; Paseo, River Walk and bay side untouched: %s" % (bool((out16[~WRITE] == H16[~WRITE]).all()), bool((out16[(XX > -7330) & (np.abs(YY) < 45000)] == H16[(XX > -7330) & (np.abs(YY) < 45000)]).all())))


def png(path, rgba):
    h, wd = rgba.shape[:2]
    raw = b"".join(b"\x00" + rgba[y].tobytes() for y in range(h))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", wd, h, 8, 6, 0, 0, 0))
                           + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


rgba = np.zeros((N, N, 4), np.uint8)
rgba[..., 0] = out16 >> 8
rgba[..., 1] = out16 & 255
rgba[..., 3] = 255
png(G + "graded.png", rgba)
rgba0 = rgba.copy(); rgba0[..., 0] = H16 >> 8; rgba0[..., 1] = H16 & 255
png(G + "original.png", rgba0)


# preview: before | after | change (downsampled 4x), north up = +y up
def shade(z):
    v = np.clip((z + 4000) / 14000.0, 0, 1)
    return (v * 255).astype(np.uint8)


s = slice(None, None, 4)
a = shade(H[s, s])[::-1]; b2 = shade(Gz[s, s])[::-1]
dd = (Gz - H)[s, s][::-1]
pv = np.zeros((a.shape[0], a.shape[1] * 3 + 20, 4), np.uint8); pv[..., 3] = 255
for k, im in enumerate((a, b2)):
    pv[:, k * (a.shape[1] + 10):k * (a.shape[1] + 10) + a.shape[1], :3] = im[..., None]
o = 2 * (a.shape[1] + 10)
pv[:, o:o + a.shape[1], 0] = np.clip(-dd / 20, 0, 255).astype(np.uint8)    # red = cut
pv[:, o:o + a.shape[1], 2] = np.clip(dd / 20, 0, 255).astype(np.uint8)     # blue = fill
pv[:, o:o + a.shape[1], 1] = (F[s, s][::-1] * 90).astype(np.uint8)         # green = fixed (built)
png(G + "preview.png", pv)
open(G + "grade_b.txt", "w").write("\n".join(log) + "\n")
print("\n".join(log))
