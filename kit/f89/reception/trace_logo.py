"""Trace the Wurkit lockup PNG into vector data for build_sign.py.

Runs with any Python that has numpy + Pillow (system python3 here):
    python3 trace_logo.py <repo>/unreal/SourceArt/Branding/wurkit_lockup_dark.png logo_trace.json

- "urkit": the cream letterforms are traced as closed outlines with marching squares on a 6x supersampled
  cream-coverage field (sub-pixel accurate), then lightly simplified (Douglas-Peucker, 0.12 source px).
- The "W" mark: orange ball centres/radii are fitted from the orange mask (circle fit on each blob's outer edge), and
  the stroke polyline vertices are measured from the mask, so the 3D build can make true spheres and round tubes
  instead of a flat trace of a glowing raster.
All coordinates are source-image pixels (x right, y down).
"""
import json, sys
import numpy as np
from PIL import Image

SS = 6  # supersample factor


def marching_squares(f, iso):
    """Closed iso-contours of 2D array f (rows=y). Returns list of (N,2) arrays in (x, y) array coords."""
    h, w = f.shape
    b = f > iso
    segs = {}

    def interp(p0, p1, v0, v1):
        t = (iso - v0) / (v1 - v0) if v1 != v0 else 0.5
        return (p0[0] + t * (p1[0] - p0[0]), p0[1] + t * (p1[1] - p0[1]))

    # edge ids: ('h', y, x) top edge of cell between (x,y)-(x+1,y); ('v', y, x) left edge (x,y)-(x,y+1)
    pts = {}
    nxt = {}
    for y in range(h - 1):
        row0, row1 = b[y], b[y + 1]
        for x in range(w - 1):
            c = (row0[x] << 3) | (row0[x + 1] << 2) | (row1[x + 1] << 1) | row1[x]
            if c == 0 or c == 15:
                continue
            e = {'T': ('h', y, x), 'R': ('v', y, x + 1), 'B': ('h', y + 1, x), 'L': ('v', y, x)}
            for k, (pa, pb) in {'T': ((x, y), (x + 1, y)), 'R': ((x + 1, y), (x + 1, y + 1)),
                                'B': ((x, y + 1), (x + 1, y + 1)), 'L': ((x, y), (x, y + 1))}.items():
                if e[k] not in pts:
                    pts[e[k]] = interp(pa, pb, f[pa[1], pa[0]], f[pb[1], pb[0]])
            # oriented so that "inside" (above iso) is on the left when walking
            table = {1: [('L', 'B')], 2: [('B', 'R')], 3: [('L', 'R')], 4: [('R', 'T')], 5: [('L', 'T'), ('R', 'B')],
                     6: [('B', 'T')], 7: [('L', 'T')], 8: [('T', 'L')], 9: [('T', 'B')], 10: [('T', 'R'), ('B', 'L')],
                     11: [('T', 'R')], 12: [('R', 'L')], 13: [('R', 'B')], 14: [('B', 'L')]}
            for s, t in table[c]:
                nxt[e[s]] = e[t]
    loops = []
    seen = set()
    for start in list(nxt.keys()):
        if start in seen:
            continue
        loop = []
        cur = start
        while cur not in seen and cur in nxt:
            seen.add(cur)
            loop.append(pts[cur])
            cur = nxt[cur]
        if len(loop) > 8:
            loops.append(np.array(loop))
    return loops


def dp(points, eps):
    """Douglas-Peucker on a closed polyline."""
    def rec(p):
        if len(p) < 3:
            return p
        a, b = p[0], p[-1]
        ab = b - a
        n = np.hypot(*ab)
        if n < 1e-9:
            d = np.hypot(*(p - a).T)
        else:
            d = np.abs(ab[0] * (p[:, 1] - a[1]) - ab[1] * (p[:, 0] - a[0])) / n
        i = int(np.argmax(d))
        if d[i] > eps:
            return np.vstack([rec(p[:i + 1])[:-1], rec(p[i:])])
        return np.array([a, b])
    # split at farthest pair to handle closure
    i0 = 0
    i1 = int(np.argmax(np.hypot(*(points - points[0]).T)))
    a = rec(points[i0:i1 + 1])
    b = rec(np.vstack([points[i1:], points[:1]]))
    return np.vstack([a[:-1], b[:-1]])


def signed_area(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def label(mask):
    """4-connected components, returns label array and count."""
    h, w = mask.shape
    lab = np.zeros((h, w), int)
    n = 0
    for y in range(h):
        for x in range(w):
            if mask[y, x] and not lab[y, x]:
                n += 1
                st = [(y, x)]
                lab[y, x] = n
                while st:
                    cy, cx = st.pop()
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        yy, xx = cy + dy, cx + dx
                        if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not lab[yy, xx]:
                            lab[yy, xx] = n
                            st.append((yy, xx))
    return lab, n


def fit_circle(xs, ys):
    A = np.c_[2 * xs, 2 * ys, np.ones_like(xs)]
    bb = xs ** 2 + ys ** 2
    (cx, cy, c), *_ = np.linalg.lstsq(A, bb, rcond=None)
    return float(cx), float(cy), float(np.sqrt(c + cx * cx + cy * cy))


def main(src, dst):
    img = Image.open(src).convert('RGB')
    a = np.asarray(img).astype(float)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]

    # ---- cream letters "urkit": coverage = closeness to the cream colour (243,233,218), not to the orange
    cream_rgb = np.array([243.0, 233.0, 218.0])
    bg = np.array([10.0, 7.0, 5.0])
    t = ((a - bg) @ (cream_rgb - bg)) / np.dot(cream_rgb - bg, cream_rgb - bg)
    chroma = (R - B)  # orange has R-B ~130, cream ~25
    cov = np.clip(t, 0, 1) * np.clip((90 - chroma) / 40.0, 0, 1)
    cov[:286, :440] = 0        # ball highlights of the W mark (the letters start at y~291)
    cov[:, :395] = 0
    x0, x1, y0, y1 = 395, 840, 230, 395
    sub = cov[y0:y1, x0:x1]
    big = np.asarray(Image.fromarray((sub * 255).astype(np.uint8)).resize(
        ((x1 - x0) * SS, (y1 - y0) * SS), Image.BICUBIC)).astype(float) / 255.0
    big = np.pad(big, 2)
    loops = marching_squares(big, 0.5)
    outlines = []
    for L in loops:
        L = (L - 2) / SS + np.array([x0 - 0.5 + 0.5 / SS, y0 - 0.5 + 0.5 / SS])
        L = dp(L, 0.12)
        ar = signed_area(L)
        if abs(ar) < 20:
            continue
        outlines.append({'points': L.round(3).tolist(), 'area_px': round(float(ar), 2)})
    # ---- orange W mark: measured from the flat-shaded raster (strokes are flat colour, balls have a hard rim)
    m = R > 150
    def run(y, x0, x1):
        xs = np.nonzero(m[y, x0:x1])[0] + x0
        return xs.min(), xs.max()
    def legfit(rows, x0, x1):
        P = np.array([(y, (lambda l, r: ((l + r) / 2, r - l + 1))(*run(y, x0, x1))) for y in rows], dtype=object)
        ys = np.array([p[0] for p in P], float); cx = np.array([p[1][0] for p in P]); wd = np.array([p[1][1] for p in P])
        k, b = np.linalg.lstsq(np.c_[ys, np.ones_like(ys)], cx, rcond=None)[0]
        return float(k), float(b), float(np.mean(wd) * np.cos(np.arctan(k)))
    legs = {'L_outer': legfit(range(290, 350), 262, 300), 'R_outer': legfit(range(290, 350), 378, 420),
            'L_inner': legfit(range(358, 368), 300, 330), 'R_inner': legfit(range(358, 368), 350, 382)}
    def meet(a, b):
        y = (b[1] - a[1]) / (a[0] - b[0]); return [a[0] * y + a[1], y]
    vl = meet(legs['L_outer'], legs['L_inner']); vr = meet(legs['R_inner'], legs['R_outer'])
    # balls: half-max edge transitions on rows/columns through each centre
    def edge_span(line, lo, hi):
        seg = line[lo:hi].astype(float); hm = (seg.max() + 10) / 2
        idx = np.nonzero(seg > hm)[0]
        return lo + idx.min() - 0.5, lo + idx.max() + 0.5
    def ball(cx, cy, rguess, edge):
        x0, x1 = edge_span(R[int(round(cy))], int(cx - rguess - 6), int(cx + rguess + 6))
        r = (x1 - x0) / 2
        if edge == 'top':   # free top rim (bottom joins a stroke)
            y0, _ = edge_span(R[:, int(round(cx))], int(cy - rguess - 6), int(cy + 2)); ccy = y0 + r
        else:               # free bottom rim (top joins the stem)
            _, y1 = edge_span(R[:, int(round(cx))], int(cy - 2), int(cy + rguess + 6)); ccy = y1 - r
        return {'cx': round(float((x0 + x1) / 2), 2), 'cy': round(float(ccy), 2), 'r': round(float(r), 2)}
    balls = [ball(263, 264, 18, 'top'), ball(417, 264, 18, 'top'), ball(340, 334, 25, 'bottom'),
             ball(340, 281, 13, 'top')]
    strokes = {k: {'x_of_y': [round(v[0], 4), round(v[1], 3)], 'width_px': round(v[2], 2)} for k, v in legs.items()}
    stem_l, stem_r = run(300, 320, 362)
    out = {
        'source': src.split('/')[-1], 'size_px': [img.width, img.height],
        'urkit_outlines': outlines,
        'W': {'balls': balls, 'legs': strokes, 'vertex_left': [round(c, 2) for c in vl],
              'vertex_right': [round(c, 2) for c in vr], 'stem_x': [int(stem_l), int(stem_r)]},
    }
    json.dump(out, open(dst, 'w'), indent=1)
    print('outlines', len(outlines), [round(o['area_px']) for o in outlines])
    print('balls', balls)
    print('W', out['W']['vertex_left'], out['W']['vertex_right'], strokes, out['W']['stem_x'])


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
