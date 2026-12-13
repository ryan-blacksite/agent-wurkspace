"""Offline (numpy): new z for every coast-mesh vertex so SM_Bay_CoastTerrain follows the graded landscape.
Reads heights_original_merged.bin, heights.bin (re-export after the grade), coastdist.bin, boxes.json,
coast_orig_verts.json; writes coast_newz.json for coast_grade2.py.
Inside the graded area the mesh sinks to 2 m under the new ground; a 400 m smoothstep fade outside; tapers
off toward the east (bay). Pieces that stand on the mesh itself (not downtown, which has its own ground
planes) keep the mesh under them for 40 m, full sink again by 100 m."""
import numpy as np, json, math, os
G = os.environ.get("GRADE_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Saved", "Grade") + "/"
N, X0, STEP = 2017, -100800.0, 100.0
H0 = -3700 + (np.fromfile(G + 'heights_original_merged.bin', '<u2').reshape(N, N).astype(float) - 32768) / 128 * 100
Gn = -3700 + (np.fromfile(G + 'heights.bin', '<u2').reshape(N, N).astype(float) - 32768) / 128 * 100
dist = np.fromfile(G + 'coastdist.bin', '<u2').reshape(N, N).astype(float)
MOV = ("terrx_", "onorx_", "osoux_", "owesx_", "onwx_", "hdix_", "nwix_", "artix_", "upix_", "stix_", "gdnx_", "sptx_",
       "tchx_", "wlnx_", "hilx_", "oldx_", "r2rdx_", "gridx_")
P = []
for b in json.load(open(G + 'boxes.json')):
    if b[6].startswith(MOV):
        continue
    if b[0] > -56330 and b[1] < -6330 and b[2] > -38500 and b[3] < 26500:
        continue  # downtown stands on its own ground planes
    i0, i1 = max(int((b[0] - X0) // STEP), 0), min(int((b[1] - X0) // STEP) + 1, N - 1)
    j0, j1 = max(int((b[2] - X0) // STEP), 0), min(int((b[3] - X0) // STEP) + 1, N - 1)
    if i0 > i1 or j0 > j1 or b[4] < H0[j0:j1 + 1, i0:i1 + 1].max() - 100:
        continue
    P.append((b[0], b[1], b[2], b[3]))
M, px0, ps = 501, -250000.0, 1000.0
prot = np.zeros((M, M), bool)
for (x0, x1, y0, y1) in P:
    a0, a1 = int((x0 - px0) // ps), int((x1 - px0) // ps)
    c0, c1 = int((y0 - px0) // ps), int((y1 - px0) // ps)
    prot[max(c0, 0):min(c1, M - 1) + 1, max(a0, 0):min(a1, M - 1) + 1] = True
pd = np.full((M, M), 99.0); pd[prot] = 0; cur = prot.copy()
for k in range(1, 11):
    n = cur.copy(); n[1:] |= cur[:-1]; n[:-1] |= cur[1:]; n[:, 1:] |= cur[:, :-1]; n[:, :-1] |= cur[:, 1:]
    pd[n & ~cur] = k; cur = n

def bil(A, x, y):
    fx, fy = (x - X0) / STEP, (y - X0) / STEP
    i, j = min(max(int(math.floor(fx)), 0), N - 2), min(max(int(math.floor(fy)), 0), N - 2)
    tx, ty = min(max(fx - i, 0), 1), min(max(fy - j, 0), 1)
    return A[j, i] * (1 - tx) * (1 - ty) + A[j, i + 1] * tx * (1 - ty) + A[j + 1, i] * (1 - tx) * ty + A[j + 1, i + 1] * tx * ty

def ss(t):
    t = min(max(t, 0), 1); return t * t * (3 - 2 * t)

newz, changed = [], 0
for (x, y, z) in json.load(open(G + 'coast_orig_verts.json')):
    cx, cy = min(max(x, X0), -X0), min(max(y, X0), -X0)
    over = math.hypot(x - cx, y - cy) / 100.0
    dm = dist[int(round((cy - X0) / STEP)), int(round((cx - X0) / STEP))]
    inside = over > 0 and dm == 0 and -115330 <= x <= -7330 and -97500 <= y <= 85500
    dd = 0.0 if inside else (dm if dm < 65535 else 9999) + over
    w = (1.0 if dd <= 0 else ss(1 - dd / 400.0)) * ss((20000.0 - x) / 27330.0)
    w *= ss((pd[int(min(max((y - px0) // ps, 0), M - 1)), int(min(max((x - px0) // ps, 0), M - 1))] - 4) / 6.0)
    zn = min(z, z + (bil(Gn, cx, cy) - 200.0 - z) * w)
    changed += zn < z - 1
    newz.append(round(zn, 1))
json.dump(newz, open(G + 'coast_newz.json', 'w'))
print('lowered', changed)
