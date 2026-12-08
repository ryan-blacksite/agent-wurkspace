"""Generates Floor 1's original wall art and sofa cushions: images, normal maps and OBJ meshes.

Ryan, 2026-12-07: build the art ourselves rather than buy it, and make it read as real gallery work in a modern
office: large abstract canvases, minimalist line work and photography-style prints, with real colour against the
greys. Same for the sofa cushions. Nothing here is a toy or a cartoon: every piece is painted, printed or sewn the
way the real thing is, and has the surface (paint ridges, canvas weave, paper, linen) that catches the light.

Run with desktop Python 3 and numpy + Pillow (not in the editor):
    python -I unreal/Scripts/art_generate.py
It writes to unreal/Saved/ArtGen/ (not committed: it is deterministic, every piece has a fixed seed). Then run
floor1_art.py in the editor, which imports what is there.

Pieces (physical size in cm, the image without frame or mat):
- canvas_field      150 x 100  colour-field painting: a deep orange-red field over an ultramarine band, scumbled
- canvas_gesture    120 x  90  gestural abstract: broad bristle-brush strokes of teal, ink and white, a red accent
- canvas_forms      100 x 100  soft geometric forms in coral, sage, navy and ochre on warm white, hand-painted edges
- line_contour       60 x  80  fine-line topographic contour print, navy ink, one coral band
- line_arcs          50 x  70  minimalist line work: thin black arcs, horizon and a screen-printed ochre sun
- photo_sea_dawn    100 x  67  long-exposure seascape at dawn, film grain
- photo_ridges       90 x  60  misty mountain ridges, atmospheric layers
- photo_sea_dusk     60 x  60  long-exposure seascape at blue hour
Each gets <name>_bc.png (colour) and <name>_n.png (DirectX normal map), and a framed mesh <name>.obj in cm.
Cushion linen: linen_bc.png / linen_n.png (tileable plain weave). The cushion shapes are cloth-simulated in
Blender: blender/bridget/cushion_build.py.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Saved", "ArtGen"))
PX_PER_CM = 13.6        # ~2040 px across a 150 cm canvas


# ---------------------------------------------------------------- noise and helpers

def fbm(h, w, cells, octaves, seed, aspect=(1.0, 1.0), gain=0.5):
    """Smooth value noise in 0..1. cells: feature count across the width. aspect (y, x) > 1 adds detail that way:
    (4, 1) gives horizontal streaks."""
    r = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        gw = max(2, int(cells * aspect[1] * 2 ** o))
        gh = max(2, int(cells * aspect[0] * (h / w) * 2 ** o))
        g = r.random((gh, gw)).astype(np.float32)
        out += amp * np.asarray(Image.fromarray(g, "F").resize((w, h), Image.BICUBIC))
        tot += amp
        amp *= gain
    return np.clip(out / tot, 0.0, 1.0)


def tile_noise(n, freq, seed, aspect=(1.0, 1.0)):
    """Tileable noise (n x n) by filtering white noise in frequency space; zero mean, unit-ish range."""
    r = np.random.default_rng(seed)
    f = np.fft.fft2(r.standard_normal((n, n)))
    ky = np.fft.fftfreq(n)[:, None] * n / aspect[0]
    kx = np.fft.fftfreq(n)[None, :] * n / aspect[1]
    k = np.sqrt(kx ** 2 + ky ** 2)
    out = np.real(np.fft.ifft2(f * np.exp(-(k / freq) ** 2)))
    return out / (np.abs(out).max() + 1e-6)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = t[..., None] if np.ndim(t) == 2 else t
    return a * (1 - t) + b * t


def rgb(*c):
    return np.array(c, np.float32) / 255.0


def grid(h, w):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return x, y


def save_rgb(a, name):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").save(os.path.join(OUT, name), optimize=True)


def save_normal(height, strength, name):
    gy, gx = np.gradient(height.astype(np.float32))
    nx, ny, nz = -gx * strength, -gy * strength, np.ones_like(height)   # y down the image: DirectX green
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    save_rgb(np.stack([nx / l, ny / l, nz / l], -1) * 0.5 + 0.5, name)


def canvas_weave(h, w, seed):
    """Height of primed linen canvas: a fine plain weave with uneven threads."""
    x, y = grid(h, w)
    p = 5.0
    warp = np.cos(np.pi * (x % p) / p - np.pi / 2) ** 2
    weft = np.cos(np.pi * (y % p) / p - np.pi / 2) ** 2
    over = ((np.floor(x / p) + np.floor(y / p)) % 2).astype(np.float32)
    weave = over * warp + (1 - over) * weft
    return 0.6 * weave + 0.4 * fbm(h, w, 300, 2, seed)


def grain(h, w, amount, seed):
    r = np.random.default_rng(seed)
    g = r.normal(0.0, 1.0, (h, w)).astype(np.float32)
    g = np.asarray(Image.fromarray(g, "F").resize((w // 2, h // 2), Image.BILINEAR).resize((w, h), Image.BICUBIC))
    return g * amount


# ---------------------------------------------------------------- brush strokes

def bezier(p0, p1, p2, p3, n):
    t = np.linspace(0, 1, n)[:, None]
    return ((1 - t) ** 3) * p0 + 3 * ((1 - t) ** 2) * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3


def stroke(cov_shape, pts, width, rng, dryness=0.6):
    """One bristle-brush stroke along pts (N x 2, px). Returns coverage (0..1), bristle streaks (0..1), both full
    size. Each bristle keeps its place across the brush, so its trail streaks along the stroke; bristles run dry
    towards the end (dryness), which breaks the stroke up the way a real loaded brush does."""
    h, w = cov_shape
    nb = max(8, int(width / 2.2))
    load = rng.uniform(0.35, 1.0, nb)
    load = np.convolve(load, np.ones(3) / 3, "same")
    shade = rng.uniform(-1, 1, nb)
    cov = np.zeros((h, w), np.float32)
    streak = np.zeros((h, w), np.float32)
    seg = np.diff(pts, axis=0)
    seglen = np.hypot(seg[:, 0], seg[:, 1])
    total = seglen.sum() + 1e-6
    s_acc = 0.0
    r = width / 2.0 + 3
    for i in range(len(pts) - 1):
        d = seg[i] / (seglen[i] + 1e-6)
        nvec = np.array([-d[1], d[0]])
        cx, cy = pts[i]
        x0, x1 = int(max(0, cx - r)), int(min(w, cx + r + 1))
        y0, y1 = int(max(0, cy - r)), int(min(h, cy + r + 1))
        if x0 >= x1 or y0 >= y1:
            s_acc += seglen[i]
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        px, py = xx - cx, yy - cy
        across = px * nvec[0] + py * nvec[1]
        along = px * d[0] + py * d[1]
        t = s_acc / total
        k = np.clip(((across / width) + 0.5) * nb, 0, nb - 1).astype(np.int32)
        paint = 1.0 - dryness * t ** 1.5
        # the brush touches down: narrow, rounded start, widening to full pressure over the first tenth
        hw = width / 2 * (0.55 + 0.45 * float(smoothstep(0.0, 0.10, np.float32(t))))
        inside = np.abs(across) < hw
        if i == 0:
            inside &= np.hypot(px, py) < hw
        else:
            inside &= np.abs(along) <= seglen[i] + 2.0
        a = smoothstep(0.0, 0.25, load[k] * 1.25 - (1 - paint)) * inside
        sub = cov[y0:y1, x0:x1]
        np.maximum(sub, a, out=sub)
        st = streak[y0:y1, x0:x1]
        np.copyto(st, shade[k], where=a > 0.05)
        s_acc += seglen[i]
    return cov, streak


# ---------------------------------------------------------------- paintings

def soften(a, r):
    """Box blur, twice (close to a gaussian), radius r px, along both axes."""
    if r < 1:
        return a
    k = 2 * r + 1
    for _ in range(2):
        for ax in (0, 1):
            pad = [(0, 0), (0, 0)]
            pad[ax] = (r + 1, r)
            c = np.cumsum(np.pad(a, pad, mode="edge"), axis=ax, dtype=np.float64)
            a = ((np.take(c, range(k, c.shape[ax]), axis=ax) - np.take(c, range(0, c.shape[ax] - k), axis=ax)) / k
                 ).astype(np.float32)
    return a


def paint_stroke(col, height, pts, width, colour, rng, dryness=0.5, opacity=0.9, mask=None, body=1.0):
    """Lay one bristle stroke onto col/height in place, working only inside the stroke's own window. Wet paint
    has soft edges and its bristle marks are low, rounded ridges, so both are softened before they go down."""
    h, w = height.shape
    r = width / 2 + 8
    x0, y0 = int(max(0, pts[:, 0].min() - r)), int(max(0, pts[:, 1].min() - r))
    x1, y1 = int(min(w, pts[:, 0].max() + r + 1)), int(min(h, pts[:, 1].max() + r + 1))
    if x0 >= x1 or y0 >= y1:
        return
    cov, streak = stroke((y1 - y0, x1 - x0), pts - np.array([x0, y0]), width, rng, dryness)
    cov = soften(cov, 2)
    streak = soften(streak, 1)
    if mask is not None:
        cov = cov * mask[y0:y1, x0:x1]
    a = (cov * opacity)[..., None]
    tone = np.clip(1.0 + 0.06 * streak, 0.9, 1.1)[..., None]
    win = col[y0:y1, x0:x1]
    win[:] = win * (1 - a) + np.clip(colour * tone, 0, 1) * a
    hw = height[y0:y1, x0:x1]
    ridge = soften(cov * body * (1.0 + 0.3 * streak), 2)
    hw[:] = hw * (1 - 0.7 * cov) + ridge


def short_strokes(col, height, rng, mask, box, palette, n, length, width, angle_sd, cross=0.1, opacity=(0.6, 0.95),
                  jitter=0.04, dryness=(0.3, 0.8), body=1.0):
    """Fill an area the way it is really painted: many short flat-brush strokes, mostly in one direction with some
    crossing it, each loaded a little differently."""
    h, w = height.shape
    bx0, by0, bx1, by1 = box
    for _ in range(n):
        cx, cy = rng.uniform(bx0, bx1) * w, rng.uniform(by0, by1) * h
        ang = rng.normal(0.0, angle_sd) if rng.random() > cross else rng.uniform(-np.pi / 2, np.pi / 2)
        ln = rng.uniform(*length)
        d = np.array([np.cos(ang), np.sin(ang)]) * ln / 2
        bend = np.array([-d[1], d[0]]) * rng.normal(0, 0.12)
        p0, p3 = np.array([cx, cy]) - d, np.array([cx, cy]) + d
        pts = bezier(p0, p0 + (p3 - p0) / 3 + bend, p0 + 2 * (p3 - p0) / 3 + bend, p3, int(ln / 3) + 8)
        if rng.random() < 0.5:
            pts = pts[::-1]
        c = palette[rng.integers(len(palette))] * (1.0 + rng.normal(0, jitter))
        paint_stroke(col, height, pts, rng.uniform(*width), c, rng, rng.uniform(*dryness), rng.uniform(*opacity),
                     mask, body)


def canvas_field():
    """Colour field (150 x 100 cm): a warm orange block over a deep blue band on a dark ground. Painted from short
    flat-brush strokes (4-8 cm wide, 12-35 cm long, 13.6 px/cm) in a few layers, so the colour moves within each
    block, the ground breathes through thin spots, and the edges are brushed rather than drawn."""
    w, h = 2040, 1360
    rng = np.random.default_rng(1101)
    x, y = grid(h, w)
    u, v = x / w, y / h
    col = np.ones((h, w, 3), np.float32) * rgb(30, 29, 34)
    height = canvas_weave(h, w, 61) * 0.35
    full = np.ones((h, w), np.float32)
    # ground: loose dark strokes in every direction
    short_strokes(col, height, rng, full, (0, 0, 1, 1), [rgb(34, 31, 38), rgb(26, 28, 34), rgb(44, 36, 42)],
                  220, (200, 520), (90, 160), 1.0, cross=0.3, opacity=(0.4, 0.8), body=0.4)

    def block(x0, y0, x1, y1, seed, soft):
        edge_n = (fbm(h, w, 14, 5, seed) - 0.5) * 0.018
        dx = np.minimum(u - x0, x1 - u) + edge_n
        dy = np.minimum(v - y0, y1 - v) + edge_n
        return smoothstep(-soft, soft, np.minimum(dx * (w / h), dy))

    top = block(0.07, 0.08, 0.93, 0.62, 21, 0.016)
    bot = block(0.07, 0.70, 0.93, 0.92, 22, 0.014)
    # underpainting, then the body colour, then a few broken lighter passes on top
    short_strokes(col, height, rng, top, (0.04, 0.05, 0.96, 0.65), [rgb(176, 46, 30), rgb(150, 38, 34)],
                  260, (160, 420), (70, 120), 0.25, opacity=(0.5, 0.85))
    short_strokes(col, height, rng, top, (0.04, 0.05, 0.96, 0.65),
                  [rgb(214, 76, 34), rgb(222, 88, 38), rgb(206, 68, 32), rgb(226, 98, 44)],
                  560, (250, 600), (60, 110), 0.18, opacity=(0.6, 0.95))
    short_strokes(col, height, rng, top, (0.06, 0.07, 0.94, 0.63), [rgb(230, 106, 48), rgb(218, 84, 36)],
                  60, (200, 420), (40, 80), 0.25, opacity=(0.2, 0.4), dryness=(0.6, 0.9))
    short_strokes(col, height, rng, bot, (0.04, 0.67, 0.96, 0.95), [rgb(22, 30, 86), rgb(30, 40, 100)],
                  140, (160, 420), (60, 100), 0.25, opacity=(0.5, 0.85))
    short_strokes(col, height, rng, bot, (0.04, 0.67, 0.96, 0.95),
                  [rgb(30, 48, 128), rgb(36, 56, 140), rgb(28, 44, 120), rgb(42, 64, 148)],
                  320, (250, 600), (55, 100), 0.15, opacity=(0.6, 0.95))
    short_strokes(col, height, rng, bot, (0.06, 0.69, 0.94, 0.93), [rgb(50, 74, 158)],
                  40, (200, 400), (40, 70), 0.2, opacity=(0.2, 0.4), dryness=(0.6, 0.9))
    col *= (0.97 + 0.05 * fbm(h, w, 6, 4, 73))[..., None]
    return col, height, 1.1


def canvas_gesture():
    w, h = 2040, 1530
    rng = np.random.default_rng(7)
    x, y = grid(h, w)
    canvas = rgb(232, 226, 214)
    col = np.ones((h, w, 3), np.float32) * canvas
    col *= (0.97 + 0.05 * fbm(h, w, 30, 3, 71))[..., None]
    height = canvas_weave(h, w, 72) * 0.8
    strokes = [
        # colour, width, control points (fractions), dryness
        (rgb(18, 22, 30), 240, [(0.05, 0.62), (0.30, 0.40), (0.55, 0.78), (0.95, 0.55)], 0.5),
        (rgb(20, 104, 112), 300, [(0.02, 0.30), (0.35, 0.18), (0.60, 0.42), (0.98, 0.24)], 0.7),
        (rgb(34, 128, 134), 170, [(0.10, 0.85), (0.40, 0.92), (0.70, 0.70), (0.92, 0.88)], 0.8),
        (rgb(244, 242, 236), 210, [(0.20, 0.52), (0.45, 0.30), (0.62, 0.60), (0.88, 0.42)], 0.75),
        (rgb(22, 28, 40), 90, [(0.62, 0.12), (0.70, 0.40), (0.66, 0.70), (0.78, 0.95)], 0.6),
        (rgb(198, 38, 34), 120, [(0.70, 0.30), (0.76, 0.33), (0.82, 0.30), (0.88, 0.36)], 0.5),
        (rgb(200, 180, 120), 60, [(0.12, 0.20), (0.22, 0.26), (0.30, 0.18), (0.40, 0.22)], 0.9),
    ]
    for c, wd, cps, dry in strokes:
        p = [np.array([a * w, b * h]) for a, b in cps]
        n = int(np.hypot(*(p[3] - p[0])) / 2.5) + 40
        pts = bezier(p[0], p[1], p[2], p[3], n)
        cov, streak = stroke((h, w), pts, wd, rng, dry)
        tone = np.clip(1.0 + 0.18 * streak, 0.75, 1.25)[..., None]
        col = mix(col, np.clip(c * tone, 0, 1), cov)
        height = height + cov * (1.6 + 0.8 * streak)
    col *= (0.97 + 0.06 * fbm(h, w, 80, 3, 73))[..., None]
    return col, height, 2.4


def canvas_forms():
    w = h = 1700
    x, y = grid(h, w)
    u, v = x / w, y / h
    col = np.ones((h, w, 3), np.float32) * rgb(238, 230, 216)
    col *= (0.97 + 0.04 * fbm(h, w, 20, 4, 81))[..., None]
    height = canvas_weave(h, w, 82) * 0.8
    jitter = (fbm(h, w, 120, 3, 83) - 0.5) * 0.006

    def paint(mask_sd, c, seed, layer):
        nonlocal col, height
        m = smoothstep(0.002, -0.002, mask_sd + jitter)
        marks = fbm(h, w, 14, 5, seed, aspect=(1, 4) if seed % 2 else (4, 1))
        cc = np.clip(c * (0.93 + 0.12 * marks)[..., None], 0, 1)
        col = mix(col, cc, m)
        rim = smoothstep(0.010, 0.0, np.abs(mask_sd + jitter)) * m
        height = height + m * (0.6 + 0.5 * marks) + rim * 0.5 + layer * 0.05 * m

    circle = lambda cx, cy, r: np.hypot(u - cx, v - cy) - r
    box = lambda x0, y0, x1, y1: np.maximum(np.maximum(x0 - u, u - x1), np.maximum(y0 - v, v - y1))
    # an arch: half-disc on a block
    arch = lambda cx, base, r, depth: np.minimum(
        np.maximum(circle(cx, base, r), v - base - 0.02), box(cx - r, base, cx + r, base + depth))
    paint(box(0.0, 0.70, 1.0, 1.0), rgb(206, 194, 176), 91, 0)
    paint(arch(0.36, 0.48, 0.22, 0.40), rgb(222, 120, 92), 92, 1)
    paint(circle(0.68, 0.34, 0.15), rgb(214, 162, 56), 93, 2)
    paint(arch(0.70, 0.66, 0.16, 0.30), rgb(126, 150, 126), 94, 3)
    paint(box(0.12, 0.62, 0.30, 0.94), rgb(34, 46, 74), 95, 4)
    paint(circle(0.36, 0.48, 0.06), rgb(238, 230, 216), 96, 5)
    return col, height, 2.0


# ---------------------------------------------------------------- line work (ink on paper)

def paper(h, w, seed, base=(241, 238, 230)):
    col = np.ones((h, w, 3), np.float32) * rgb(*base)
    fib = fbm(h, w, 220, 3, seed)
    col *= (0.985 + 0.03 * fib)[..., None]
    return col, fib * 0.6


def ink_line(dist, width):
    return smoothstep(width / 2 + 0.8, width / 2 - 0.8, dist)


def line_contour():
    w, h = 1530, 2040
    col, height = paper(h, w, 101)
    field = fbm(h, w, 2.2, 5, 102, gain=0.45)
    x, y = grid(h, w)
    k = 26.0
    val = field * k
    gy, gx = np.gradient(val)
    g = np.hypot(gx, gy) + 1e-4
    frac = val - np.floor(val)
    dist = np.minimum(frac, 1 - frac) / g
    margin = smoothstep(0.0, 0.002, np.minimum(np.minimum(x, w - x) / w, np.minimum(y, h - y) / h) - 0.06)
    band = ((np.floor(val) == math.floor(k * 0.62)).astype(np.float32)) * margin
    col = mix(col, np.ones_like(col) * rgb(214, 126, 104), band * 0.85)
    major = (np.floor(val + 0.5) % 5 == 0).astype(np.float32)
    ink = ink_line(dist, 2.2 + 1.4 * major) * margin
    col = mix(col, np.ones_like(col) * rgb(26, 36, 62), ink * 0.95)
    return col, height + ink * 0.3, 1.0


def line_arcs():
    w, h = 1460, 2040
    col, height = paper(h, w, 111, base=(238, 234, 224))
    x, y = grid(h, w)
    cx, cy = 0.5 * w, 0.60 * h
    sun = np.hypot(x - 0.62 * w, y - 0.36 * h) - 0.16 * w
    tex = fbm(h, w, 90, 3, 112)
    sun_m = smoothstep(1.2, -1.2, sun) * (0.90 + 0.10 * tex)
    col = mix(col, np.ones_like(col) * rgb(208, 142, 52), sun_m)
    ink = np.zeros((h, w), np.float32)
    r = np.hypot(x - cx, y - cy)
    upper = (y <= cy).astype(np.float32)
    for i, rr in enumerate((0.22, 0.27, 0.32, 0.37)):
        ink = np.maximum(ink, ink_line(np.abs(r - rr * w), 3.0) * upper)
    horizon = (np.abs(y - cy) < 40).astype(np.float32)
    ink = np.maximum(ink, ink_line(np.abs(y - cy), 3.0) * (np.abs(x - cx) < 0.40 * w))
    ink = np.maximum(ink, ink_line(np.abs(y - (cy + 0.10 * h)), 2.0) * (np.abs(x - cx) < 0.24 * w))
    ink = np.maximum(ink, ink_line(np.abs(y - (cy + 0.16 * h)), 2.0) * (np.abs(x - cx) < 0.12 * w))
    col = mix(col, np.ones_like(col) * rgb(22, 22, 24), ink * 0.92)
    return col, height + sun_m * 0.5 + ink * 0.2, 1.0


# ---------------------------------------------------------------- photographs

def finish_photo(col, seed, vignette=0.22, grain_amt=0.018):
    h, w = col.shape[:2]
    x, y = grid(h, w)
    r = np.hypot((x / w - 0.5) * 1.2, (y / h - 0.5) * 1.2)
    col = col * (1 - vignette * smoothstep(0.35, 0.95, r))[..., None]
    g = grain(h, w, grain_amt, seed)
    col = col + g[..., None] * np.array([1.0, 0.95, 1.05])
    # gentle film curve
    col = np.clip(col, 0, 1)
    col = col * col * (3 - 2 * col) * 0.35 + col * 0.65
    return col


def photo_sea(w, h, horizon, sky_top, sky_low, glow, sea_far, sea_near, seed):
    x, y = grid(h, w)
    v = y / h
    t = np.clip(v / horizon, 0, 1)[..., None]
    sky = sky_top * (1 - t ** 1.6) + sky_low * t ** 1.6
    cloud = fbm(h, w, 2.5, 5, seed, aspect=(0.6, 1)) - 0.5
    sky = sky + cloud[..., None] * 0.05 * (1 - t)
    sky = sky + glow * np.exp(-((v - horizon) / 0.05) ** 2)[..., None] * np.exp(-((x / w - 0.55) / 0.5) ** 2)[..., None]
    s = np.clip((v - horizon) / (1 - horizon), 0, 1)[..., None]
    streak = fbm(h, w, 3, 5, seed + 1, aspect=(8, 0.5)) - 0.5
    sea = sea_far * (1 - s) + sea_near * s + streak[..., None] * 0.025
    sea = sea + glow * 0.5 * np.exp(-((v - horizon) / 0.03) ** 2)[..., None]
    m = smoothstep(horizon - 0.0012, horizon + 0.0012, v)[..., None]
    col = sky * (1 - m) + sea * m
    return finish_photo(col, seed + 2), np.zeros((h, w), np.float32), 0.0


def photo_sea_dawn():
    return photo_sea(2040, 1368, 0.53, rgb(150, 172, 196), rgb(240, 200, 176), rgb(40, 22, 6),
                     rgb(150, 160, 176), rgb(96, 110, 128), 121)


def photo_sea_dusk():
    return photo_sea(1700, 1700, 0.60, rgb(26, 44, 92), rgb(176, 150, 186), rgb(36, 18, 30),
                     rgb(70, 84, 120), rgb(30, 40, 66), 131)


def photo_ridges():
    w, h = 2040, 1360
    x, y = grid(h, w)
    v = y / h
    sky = mix(np.ones((h, w, 3)) * rgb(176, 190, 204), np.ones((h, w, 3)) * rgb(236, 214, 196), smoothstep(0.0, 0.5, v))
    sky = sky + np.exp(-(((x / w) - 0.70) ** 2 + (v - 0.30) ** 2) / 0.02)[..., None] * rgb(30, 22, 10)
    col = sky
    haze = rgb(206, 208, 212)
    layers = [(0.42, rgb(150, 162, 176)), (0.50, rgb(118, 134, 150)), (0.58, rgb(86, 104, 120)),
              (0.67, rgb(58, 76, 88)), (0.78, rgb(34, 48, 56)), (0.90, rgb(18, 28, 32))]
    r = np.random.default_rng(141)
    xs = np.arange(w, dtype=np.float32) / w
    for i, (base, c) in enumerate(layers):
        prof = np.zeros(w, np.float32)
        amp = 0.045 + 0.012 * i
        for o in range(4):
            fr = (1.2 + r.random() * 1.3) * 2.2 ** o
            prof += (amp / 2.8 ** o) * np.sin(2 * np.pi * (xs * fr + r.random()))
        prof = np.convolve(prof, np.ones(9) / 9, "same")
        prof[:5], prof[-5:] = prof[5], prof[-6]
        ridge = base + prof - amp * 0.6
        below = v - ridge[None, :]
        m = smoothstep(-0.0015, 0.0015, below)
        fog = smoothstep(0.0, 0.10 + 0.02 * i, below) * (0.55 - 0.07 * i)
        tree = (fbm(h, w, 200, 2, 150 + i) - 0.5) * 0.04 * (i >= 3)
        layer = mix(np.ones((h, w, 3)) * c, np.ones((h, w, 3)) * haze, np.clip(fog, 0, 1)) + tree[..., None]
        col = mix(col, layer, m)
    return finish_photo(col, 149, vignette=0.25, grain_amt=0.02), np.zeros((h, w), np.float32), 0.0


# ---------------------------------------------------------------- linen for cushions

def linen():
    n, p = 1024, 8
    x, y = grid(n, n)
    i, j = np.floor(x / p), np.floor(y / p)
    over = ((i + j) % 2).astype(np.float32)
    slub_w = tile_noise(n, 6, 161, aspect=(1, 40)) * 0.5 + 0.5      # thickness changes along the weft
    slub_v = tile_noise(n, 6, 162, aspect=(40, 1)) * 0.5 + 0.5      # and along the warp
    warp = np.clip(np.cos(np.pi * ((x % p) / p - 0.5)), 0, 1) ** (1.0 + 1.5 * slub_v)
    weft = np.clip(np.cos(np.pi * ((y % p) / p - 0.5)), 0, 1) ** (1.0 + 1.5 * slub_w)
    hgt = over * warp + (1 - over) * weft
    thread = np.where(over > 0.5, tile_noise(n, 30, 163, aspect=(30, 1)), tile_noise(n, 30, 164, aspect=(1, 30)))
    tone = 0.80 + 0.08 * thread + 0.06 * (hgt - 0.5) + 0.03 * tile_noise(n, 4, 165)
    col = np.stack([tone, tone * 0.99, tone * 0.97], -1)
    return col, hgt


# ---------------------------------------------------------------- meshes (OBJ, cm; X width, Z up, -Y out of the wall)

class Obj:
    def __init__(self):
        self.v, self.vt, self.vn, self.groups = [], [], [], {}

    def quad(self, mat, p, uv, n=None):
        """p: 4 corners counter-clockwise seen from the front; uv: 4 uvs."""
        p = [np.asarray(q, np.float64) for q in p]
        if n is None:
            n = np.cross(p[1] - p[0], p[2] - p[0])
            n = n / (np.linalg.norm(n) + 1e-9)
        base = len(self.v)
        self.v += p
        self.vt += [tuple(q) for q in uv]
        self.vn.append(n)
        ni = len(self.vn)
        f = [(base + k + 1, base + k + 1, ni) for k in range(4)]
        self.groups.setdefault(mat, []).append(f)

    def box(self, mat, x0, x1, y0, y1, z0, z1, uv_front=None, skip_back=True):
        c = lambda x, y, z: (x, y, z)
        full = [(0, 1), (1, 1), (1, 0), (0, 0)]
        # front (-Y)
        self.quad(mat, [c(x0, y0, z0), c(x1, y0, z0), c(x1, y0, z1), c(x0, y0, z1)], uv_front or full)
        if not skip_back:
            self.quad(mat, [c(x1, y1, z0), c(x0, y1, z0), c(x0, y1, z1), c(x1, y1, z1)], full)
        self.quad(mat, [c(x1, y0, z0), c(x1, y1, z0), c(x1, y1, z1), c(x1, y0, z1)], full)   # right
        self.quad(mat, [c(x0, y1, z0), c(x0, y0, z0), c(x0, y0, z1), c(x0, y1, z1)], full)   # left
        self.quad(mat, [c(x0, y0, z1), c(x1, y0, z1), c(x1, y1, z1), c(x0, y1, z1)], full)   # top
        self.quad(mat, [c(x0, y1, z0), c(x1, y1, z0), c(x1, y0, z0), c(x0, y0, z0)], full)   # bottom

    def write(self, path):
        with open(path, "w") as fh:
            # Unreal reads this as cm, Z up, and mirrors Y: the front ends up facing +Y in the editor.
            fh.write("# Floor 1 art, generated by art_generate.py. Units: cm. Z up, front faces -Y.\n")
            for q in self.v:
                fh.write("v %.4f %.4f %.4f\n" % tuple(q))
            for q in self.vt:
                fh.write("vt %.5f %.5f\n" % (q[0], 1.0 - q[1]))   # our uvs are top-down; OBJ's v runs bottom-up
            for q in self.vn:
                fh.write("vn %.5f %.5f %.5f\n" % tuple(q))
            for mat, faces in self.groups.items():
                fh.write("usemtl %s\n" % mat)     # no "g": Unreal would split each group into its own mesh
                for f in faces:
                    fh.write("f " + " ".join("%d/%d/%d" % t for t in f) + "\n")


def canvas_mesh(w, h, depth, float_frame):
    """Gallery-wrapped stretched canvas: the paint carries round the sides (their UVs take the outer strip of the
    image), the back is open. Optional float frame: a thin black L-profile with a 1 cm shadow gap."""
    o = Obj()
    x0, x1, z0, z1 = -w / 2, w / 2, 0.0, h
    y0, y1 = -depth, 0.0
    e = 0.015
    o.quad("Art", [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], [(0, 1), (1, 1), (1, 0), (0, 0)])
    o.quad("Art", [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], [(1 - e, 1), (1, 1), (1, 0), (1 - e, 0)])
    o.quad("Art", [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], [(0, 1), (e, 1), (e, 0), (0, 0)])
    o.quad("Art", [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [(0, e), (1, e), (1, 0), (0, 0)])
    o.quad("Art", [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], [(0, 1), (1, 1), (1, 1 - e), (0, 1 - e)])
    # canvas back (raw linen + stretcher) facing the wall, so the edge reads solid from an angle
    o.quad("Back", [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], [(0, 1), (1, 1), (1, 0), (0, 0)])
    if float_frame:
        g, t, fd = 1.0, 0.8, depth + 0.6        # gap, wall thickness of the profile, frame depth
        X0, X1, Z0, Z1 = x0 - g - t, x1 + g + t, z0 - g - t, z1 + g + t
        yf = -fd
        o.box("Frame", X0, X1, yf, 0.0, Z0, Z0 + t)                   # bottom rail
        o.box("Frame", X0, X1, yf, 0.0, Z1 - t, Z1)                   # top rail
        o.box("Frame", X0, X0 + t, yf, 0.0, Z0 + t, Z1 - t)           # left
        o.box("Frame", X1 - t, X1, yf, 0.0, Z0 + t, Z1 - t)           # right
        o.box("Frame", X0 + t, X1 - t, -0.6, 0.0, Z0 + t, Z1 - t)     # the tray the canvas floats on
    return o


def framed_mesh(w, h, mat_w, face=2.2, depth=3.2):
    """Print in a slim matte-black aluminium frame with a white mat: 45-degree bevelled window into the mat, the
    print 0.3 cm behind it, and a glazing plane in front."""
    o = Obj()
    W, H = w + 2 * mat_w, h + 2 * mat_w
    X0, X1, Z0, Z1 = -W / 2 - face, W / 2 + face, 0.0, H + 2 * face
    yf, ym, yp = -depth, -depth + 0.9, -depth + 1.25     # frame front, mat front, print
    # frame rails, square profile
    o.box("Frame", X0, X1, yf, 0.0, Z0, Z0 + face)
    o.box("Frame", X0, X1, yf, 0.0, Z1 - face, Z1)
    o.box("Frame", X0, X0 + face, yf, 0.0, Z0 + face, Z1 - face)
    o.box("Frame", X1 - face, X1, yf, 0.0, Z0 + face, Z1 - face)
    # mat board with a bevelled window
    mx0, mx1, mz0, mz1 = -W / 2, W / 2, face, face + H
    wx0, wx1, wz0, wz1 = -w / 2, w / 2, face + mat_w, face + mat_w + h
    b = 0.3
    mm = [(0, 0)] * 4
    o.quad("Mat", [(mx0, ym, mz0), (mx1, ym, mz0), (mx1, ym, wz0 - b), (mx0, ym, wz0 - b)], mm)
    o.quad("Mat", [(mx0, ym, wz1 + b), (mx1, ym, wz1 + b), (mx1, ym, mz1), (mx0, ym, mz1)], mm)
    o.quad("Mat", [(mx0, ym, wz0 - b), (wx0 - b, ym, wz0 - b), (wx0 - b, ym, wz1 + b), (mx0, ym, wz1 + b)], mm)
    o.quad("Mat", [(wx1 + b, ym, wz0 - b), (mx1, ym, wz0 - b), (mx1, ym, wz1 + b), (wx1 + b, ym, wz1 + b)], mm)
    yb = ym + b
    o.quad("Mat", [(wx0 - b, ym, wz0 - b), (wx1 + b, ym, wz0 - b), (wx1, yb, wz0), (wx0, yb, wz0)], mm)       # bevels
    o.quad("Mat", [(wx0, yb, wz1), (wx1, yb, wz1), (wx1 + b, ym, wz1 + b), (wx0 - b, ym, wz1 + b)], mm)
    o.quad("Mat", [(wx0 - b, ym, wz1 + b), (wx0 - b, ym, wz0 - b), (wx0, yb, wz0), (wx0, yb, wz1)], mm)
    o.quad("Mat", [(wx1, yb, wz1), (wx1, yb, wz0), (wx1 + b, ym, wz0 - b), (wx1 + b, ym, wz1 + b)], mm)
    o.quad("Art", [(wx0, yp, wz0), (wx1, yp, wz0), (wx1, yp, wz1), (wx0, yp, wz1)], [(0, 1), (1, 1), (1, 0), (0, 0)])
    o.quad("Back", [(X1, 0.0, Z0), (X0, 0.0, Z0), (X0, 0.0, Z1), (X1, 0.0, Z1)], mm)
    o.quad("Glass", [(mx0, yf + 0.3, mz0), (mx1, yf + 0.3, mz0), (mx1, yf + 0.3, mz1), (mx0, yf + 0.3, mz1)], mm)
    return o


PIECES = {
    # name: (generator, width cm, height cm, kind, extra)
    "canvas_field": (canvas_field, 150, 100, "canvas", {"depth": 4.0, "float": True}),
    "canvas_gesture": (canvas_gesture, 120, 90, "canvas", {"depth": 4.0, "float": False}),
    "canvas_forms": (canvas_forms, 100, 100, "canvas", {"depth": 3.8, "float": True}),
    "line_contour": (line_contour, 60, 80, "print", {"mat": 9.0}),
    "line_arcs": (line_arcs, 50, 70, "print", {"mat": 8.0}),
    "photo_sea_dawn": (photo_sea_dawn, 100, 67, "print", {"mat": 10.0}),
    "photo_ridges": (photo_ridges, 90, 60, "print", {"mat": 10.0}),
    "photo_sea_dusk": (photo_sea_dusk, 60, 60, "print", {"mat": 9.0}),
}


def main(only=()):
    """Writes every piece, or only the ones named on the command line (python art_generate.py canvas_field)."""
    os.makedirs(OUT, exist_ok=True)
    for name, (gen, w, h, kind, ex) in PIECES.items():
        if only and name not in only:
            continue
        col, height, strength = gen()
        save_rgb(col, name + "_bc.png")
        save_normal(height, strength, name + "_n.png")
        mesh = canvas_mesh(w, h, ex["depth"], ex["float"]) if kind == "canvas" else framed_mesh(w, h, ex["mat"])
        mesh.write(os.path.join(OUT, name + ".obj"))
        print(name, col.shape)
    if not only:
        # the cushion shapes themselves are cloth-simulated in Blender: blender/bridget/cushion_build.py
        col, hgt = linen()
        save_rgb(col, "linen_bc.png")
        save_normal(hgt, 1.2, "linen_n.png")
    print("done", OUT)


if __name__ == "__main__":
    main(tuple(sys.argv[1:]))
