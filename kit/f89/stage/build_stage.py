"""Job 75 kit89_stage: the low curved oak stage under the floor 8 moss arch (floor8-stairs-view.png).
Run: bpyenv/bin/python build_stage.py <out_dir>
Plan: straight back against the arch wall, gently bowed front (shallow arc), rounded front corners.
Build-up (outside in): recessed black kick (shadow gap) / bent oak fascia / bent solid-oak nosing with a
rounded lip proud of the fascia / field boards running along X with real gaps and staggered end joints."""
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import f89kit as K

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))

H = 0.24          # top of deck
KICK_H = 0.022    # shadow gap height
KICK_IN = 0.025   # shadow gap depth
FASCIA_T = 0.018
NOSE_W = 0.070    # nosing width (plan), proud of the fascia by NOSE_OUT
NOSE_OUT = 0.012
NOSE_T = 0.030
BOARD_T = 0.022
BOARD_W = 0.140
GAP = 0.0016


def outline(W, D, sag, rc, o=0.0, step=0.012):
    """CCW plan outline offset by o. Back edge straight at y=+D/2; front a shallow arc of sagitta `sag`
    (front-most point y=-D/2); front corners filleted with radius rc. Returns points and the arc-length
    marks of the joints: front centre (0), end of right corner, start of left corner."""
    a = W / 2 + o; bf = D / 2 + o; yb = D / 2 + o; r = rc + o
    half_chord = W / 2 - rc
    Rb0 = (half_chord ** 2 + sag ** 2) / (2 * sag)          # big arc radius at o=0 (approx: chord to corner)
    Rb = Rb0 + o
    cy = -D / 2 + Rb0                                         # big arc centre (fixed under offset)
    fx = a - r                                                # fillet centre x
    fy = cy - math.sqrt((Rb - r) ** 2 - fx ** 2)              # fillet centre y
    ang_t = math.atan2(fy - cy, fx)                           # direction big centre -> fillet centre
    pts = []
    # big arc: from front centre (angle -90deg) to the right tangent point
    pts += K.arc_pts(0, cy, Rb, -math.pi / 2, ang_t, step * 2)[:-1]
    # right fillet: from ang_t to 0 (pointing +x)
    pts += K.arc_pts(fx, fy, r, ang_t, 0.0, step)[:-1]
    i_right = len(pts)
    pts += [(a, fy), (a, yb), (-a, yb), (-a, fy)]
    i_left = len(pts) - 1
    pts += K.arc_pts(-fx, fy, r, math.pi, math.pi - ang_t, step)[1:-1]
    pts += K.arc_pts(0, cy, Rb, math.pi - ang_t, 1.5 * math.pi, step * 2)[:-1]
    P = np.array(pts); L = [0.0]
    for i in range(1, len(P) + 1):
        L.append(L[-1] + float(np.linalg.norm(P[i % len(P)] - P[i - 1])))
    return pts, [0.0, L[i_right], L[i_left], L[-1]]


def blunt(q, min_deg=25.0, cut=0.010):
    """Scribed wedge ends: cut very acute tips square so the edge rounding has room (no folded faces)."""
    out = []; n = len(q)
    for i in range(n):
        a, b, c = np.array(q[i - 1]), np.array(q[i]), np.array(q[(i + 1) % n])
        u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        ang = math.degrees(math.acos(max(-1, min(1, float(u @ v) / (lu * lv)))))
        if ang < min_deg and lu > 2 * cut and lv > 2 * cut:
            out += [tuple(b + u / lu * cut), tuple(b + v / lv * cut)]
        else:
            out.append(q[i])
    return out


def build(W, D, sag, rc, seed, name):
    K.reset()
    random.seed(seed)
    oak = K.mat_oak(seed=seed); metal = K.mat_black_metal()
    mats = [oak, metal]; OAK, MET = 0, 1
    md = K.MeshData()
    base, marks = outline(W, D, sag, rc)
    loop = base + [base[0]]
    total = marks[-1]
    # 1) recessed black kick: one closed sweep
    kick = [(-0.065, 0.0), (-KICK_IN, 0.0), (-KICK_IN, KICK_H), (-0.065, KICK_H)]
    K.sweep(md, base, True, K.fillet(kick, [0, 0.0015, 0.0015, 0]), MET)
    # 2) fascia panels with 1.5 mm joints at the marks
    fas = K.fillet([(-FASCIA_T, KICK_H), (0.0, KICK_H), (0.0, H - NOSE_T), (-FASCIA_T, H - NOSE_T)],
                   [0.001, 0.0025, 0.0015, 0.001])
    nose = K.fillet([(-NOSE_W + NOSE_OUT, H - NOSE_T), (NOSE_OUT, H - NOSE_T), (NOSE_OUT, H), (-NOSE_W + NOSE_OUT, H)],
                    [0.0012, 0.006, 0.013, 0.0015], seg_len=0.002)
    j = [marks[0], marks[1], marks[2], total]
    for k in range(3):
        s0, s1 = j[k] + 0.0008, j[k + 1] - 0.0008
        seg, _ = K.sub_path(loop, s0, s1)
        K.sweep(md, seg, False, fas, OAK, caps=True, u0=s0 + random.random() * 3)
        K.sweep(md, seg, False, nose, OAK, caps=True, u0=s0 + random.random() * 3, v0=random.random())
    # 3) subfloor under the boards (only seen through the board gaps)
    inner, _ = outline(W, D, sag, rc, o=-NOSE_W + NOSE_OUT - 0.001)
    ids = [md.add_vert((x, y, H - BOARD_T)) for x, y in inner]
    md.add_face(ids, [(x, y) for x, y in inner], OAK)
    # 4) field boards along X, rows from the back (full board at the wall) to the front
    field, _ = outline(W, D, sag, rc, o=-NOSE_W + NOSE_OUT - GAP)
    ys = [p[1] for p in field]; ymin, ymax = min(ys), max(ys)
    xs = [p[0] for p in field]; xmin, xmax = min(xs), max(xs)
    # rows run from the front-most point (full board at the centre of the bow) to the wall; the board
    # width is tuned so the back row is a full board too. Boards are scribed to the curved nosing.
    nrows = max(1, round((ymax - ymin) / BOARD_W)); bw = (ymax - ymin) / nrows
    row = 0; nboards = 0
    for row in range(nrows):
        y0 = ymin + row * bw; y1 = y0 + bw
        strip = K.clip_convex(field, 0, -1, -(y0 + (GAP / 2 if row else 0)))   # y >= y0
        strip = K.clip_convex(strip, 0, 1, y1 - (GAP / 2 if row < nrows - 1 else 0))
        if len(strip) < 3:
            continue
        sx = [p[0] for p in strip]; ra, rb = min(sx), max(sx)
        # staggered end joints, 1.1 - 2.3 m boards; never leave an offcut shorter than 0.35 m at a row end
        breaks = []; x = ra - random.uniform(0.2, 1.6)
        while True:
            x += random.uniform(1.1, 2.3)
            if x > rb - 0.35: break
            if x > ra + 0.35: breaks.append(x)
        edges = [ra - 0.01] + breaks + [rb + 0.01]
        for xa, xb in zip(edges[:-1], edges[1:]):
            p = K.clip_convex(strip, -1, 0, -(xa + (GAP / 2 if xa > ra else 0)))
            p = K.clip_convex(p, 1, 0, xb - (GAP / 2 if xb < rb else 0))
            q = []
            for pt in p:
                if not q or math.dist(pt, q[-1]) > 2e-4: q.append(pt)
            if len(q) > 1 and math.dist(q[0], q[-1]) < 2e-4: q.pop()
            if len(q) < 3: continue
            area = 0.5 * abs(sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q))))
            if area < 2e-4: continue          # a scribed sliver this small is filled by the nosing's shadow
            q = blunt(q)
            dz = random.uniform(-0.0003, 0.0003)
            K.soft_prism(md, q, H - BOARD_T, H + dz, OAK, bev=0.0012,
                         uv_off=(random.uniform(0, 1), random.uniform(0, 1)))
            nboards += 1
    row = nrows
    ob = K.build_object(name, md, mats, sharp_deg=40, degen=0.0006)
    path = os.path.join(OUT, name + ".glb")
    size = K.export_glb(ob, path)
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    print(name, "rows", row, "boards", nboards, "tris", tris, "bytes", size)
    return {"id": name, "file": name + ".glb", "size_m": [round(W + 2 * NOSE_OUT, 3), round(D + NOSE_OUT * 2, 3), H],
            "material_slots": ["oak", "black_metal"], "picture": "floor8-stairs-view.png",
            "height_m": H, "plan": {"width_m": W, "depth_m": D, "front_bow_sagitta_m": sag,
                                    "front_corner_radius_m": rc, "nosing_overhang_m": NOSE_OUT,
                                    "shadow_gap_m": [KICK_IN, KICK_H], "board_width_m": BOARD_W},
            "placement": "Floor piece: sits on Z=0, centred on its footprint, faces -Y. The straight back edge "
                         "(+Y) goes against the arch wall; the bowed front faces the room.",
            "tris": tris}


if __name__ == "__main__":
    cat = [build(4.40, 1.50, 0.10, 0.35, 75, "f89.arch.stage.curved_440"),
           build(3.60, 1.30, 0.08, 0.32, 76, "f89.arch.stage.curved_360")]
    json.dump(cat, open(os.path.join(OUT, "catalog.json"), "w"), indent=2)
