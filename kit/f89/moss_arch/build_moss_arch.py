"""Build f89.arch.moss_arch.fernwall_420: white plaster wall with an elliptical-topped arch, a deep reveal,
and a living fern wall (lumpy cushion-moss base + seeded procedural ferns and leafy plants) set inside.

Run: bpyenv/bin/python build_moss_arch.py   (writes the .glb next to this script)

Conventions: metres, Z-up in Blender (glTF exporter converts to Y-up). Back face at Y=0, bottom Z=0, centred on X,
faces -Y. Slots: plaster_white (wall + reveal), moss (base), fern (all leaves and stems; per-vertex COLOR_0 carries
per-frond green variation and should multiply the base colour in the engine material).
"""
import bpy, bmesh, math, os, sys, json
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
PID = "f89.arch.moss_arch.fernwall_410"
SEED = 8974
rng = np.random.default_rng(SEED)

# ---------------------------------------------------------------- dimensions (from floor8-stairs-view.png)
W_TOT, H_TOT, DEPTH = 4.10, 4.00, 0.60      # wall section
A = 1.80                                    # opening half width  (3.60 m clear)
ZS = 2.23                                   # spring line of the elliptical head
RISE = 1.47                                 # head rise -> apex 3.70 m
APEX = ZS + RISE
NICHE_Y = -0.08                             # back of the niche (moss substrate sits on it)
FRONT_Y = -DEPTH

# ---------------------------------------------------------------- helpers
def nrm(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.maximum(n, 1e-9)

def srgb2lin(c):
    c = np.asarray(c, float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def jitter(c, rr, hv=0.06, vv=0.18):
    """c: sRGB 0-255 tuple -> jittered linear rgb (per element variation)."""
    c = np.array(c, float)
    lum = c.mean()
    c = c + (c - lum) * rr.uniform(-hv, hv) * 3          # saturation wobble
    c = c * np.array([1 + rr.uniform(-hv, hv), 1, 1 + rr.uniform(-hv, hv)])  # warm/cool shift
    c = c * rr.uniform(1 - vv, 1 + vv)
    return srgb2lin(np.clip(c, 0, 255))

def inside_open(x, z, m=0.0):
    x = np.asarray(x); z = np.asarray(z)
    a = A - m; r = RISE - m
    body = (np.abs(x) <= a) & (z <= ZS)
    head = (z > ZS) & ((x / a) ** 2 + ((z - ZS) / r) ** 2 <= 1.0)
    return (body | head) & (z >= -1)

def edge_dist(x, z):
    """approx distance (m) from point to the reveal outline, positive inside."""
    x = np.asarray(x, float); z = np.asarray(z, float)
    side = A - np.abs(x)
    q = np.sqrt((x / A) ** 2 + (np.maximum(z - ZS, 0) / RISE) ** 2)
    head = (1 - q) * min(A, RISE) * 1.15
    return np.where(z > ZS, np.minimum(side, head), side)

def outline(n_head=96):
    pts = [(-A, -0.2), (-A, ZS)]
    for i in range(1, n_head):
        t = math.pi - math.pi * i / n_head
        pts.append((A * math.cos(t), ZS + RISE * math.sin(t)))
    pts += [(A, ZS), (A, -0.2)]
    return pts

# ---------------------------------------------------------------- tileable noise textures
def band_noise(n, lo, hi, r):
    w = r.standard_normal((n, n))
    f = np.fft.fftfreq(n) * n
    fx, fy = np.meshgrid(f, f)
    k = np.sqrt(fx ** 2 + fy ** 2)
    filt = np.exp(-((np.log(np.maximum(k, 1e-3)) - np.log((lo * hi) ** 0.5)) ** 2) / (2 * (np.log(hi / lo) / 2.5) ** 2))
    filt[0, 0] = 0
    out = np.real(np.fft.ifft2(np.fft.fft2(w) * filt))
    return (out - out.mean()) / (out.std() + 1e-9)

def save_img(name, arr):
    h, w = arr.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=True)
    rgba = np.ones((h, w, 4), np.float32); rgba[..., :arr.shape[2]] = arr
    img.pixels.foreach_set(rgba.ravel())
    img.file_format = 'PNG'
    img.pack()
    return img

def normal_from_height(hgt, strength):
    gx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * strength
    gy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * strength
    n = nrm(np.dstack([-gx, -gy, np.ones_like(hgt)]))
    return n * 0.5 + 0.5

def make_textures():
    r = np.random.default_rng(SEED + 1)
    N = 512  # 1 m tile -> ~2 mm/px
    h = band_noise(N, 45, 110, r) * 0.55 + band_noise(N, 120, 250, r) * 0.45   # cauliflower-like cushion lumps
    h = np.tanh(h * 0.9)
    moss_n = save_img("T_moss_normal", normal_from_height(h, 2.6))
    moss_n.colorspace_settings.name = 'Non-Color'
    k = np.clip((h + 1) / 2, 0, 1)
    lum = 0.5 + 0.55 * k ** 1.3                                  # dark crevices, light lump tops
    tips = (band_noise(N, 200, 256, r) > 1.6) * 0.18              # sparse sunlit tips
    alb = np.dstack([lum + tips * 1.1, lum + tips, lum + tips * 0.4]).clip(0, 1)
    moss_c = save_img("T_moss_albedo", alb)
    P = 512
    hp = band_noise(P, 10, 40, r) * 0.4 + band_noise(P, 80, 220, r) * 0.3
    pl_n = save_img("T_plaster_normal", normal_from_height(hp, 0.12))
    pl_n.colorspace_settings.name = 'Non-Color'
    return moss_n, pl_n, moss_c

# ---------------------------------------------------------------- materials
def make_materials(moss_n, pl_n, moss_c):
    mats = {}
    def base(name):
        m = bpy.data.materials.new(name); m.use_nodes = True
        m.use_backface_culling = False
        nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
        return m, nt, bs
    # plaster
    m, nt, bs = base("plaster_white")
    bs.inputs["Base Color"].default_value = (0.80, 0.775, 0.735, 1)
    bs.inputs["Roughness"].default_value = 0.88
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = pl_n
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.35
    nt.links.new(tx.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bs.inputs["Normal"])
    m.use_backface_culling = True
    mats["plaster_white"] = m
    # moss
    m, nt, bs = base("moss")
    ca = nt.nodes.new("ShaderNodeVertexColor"); ca.layer_name = "Color"
    tc = nt.nodes.new("ShaderNodeTexImage"); tc.image = moss_c
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    nt.links.new(tc.outputs["Color"], mx.inputs[6]); nt.links.new(ca.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.93
    bs.inputs["Specular IOR Level"].default_value = 0.25
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = moss_n
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.8
    nt.links.new(tx.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bs.inputs["Normal"])
    mats["moss"] = m
    # fern
    m, nt, bs = base("fern")
    ca = nt.nodes.new("ShaderNodeVertexColor"); ca.layer_name = "Color"
    nt.links.new(ca.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.52
    bs.inputs["Specular IOR Level"].default_value = 0.45
    mats["fern"] = m
    return mats

# ---------------------------------------------------------------- wall (boolean + selective bevels)
def build_wall(mats):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= W_TOT; v.co.y = (v.co.y + 0.5) * -DEPTH; v.co.z = (v.co.z + 0.5) * H_TOT
    me = bpy.data.meshes.new("wall"); bm.to_mesh(me); bm.free()
    wall = bpy.data.objects.new("wall", me); bpy.context.collection.objects.link(wall)
    # cutter: arch prism from in front of the wall back to the niche face
    bm = bmesh.new()
    pts = outline()
    front = [bm.verts.new((x, FRONT_Y - 0.1, z)) for x, z in pts]
    back = [bm.verts.new((x, NICHE_Y, z)) for x, z in pts]
    bm.faces.new(front[::-1]); bm.faces.new(back)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((front[i], front[j], back[j], back[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    cme = bpy.data.meshes.new("cut"); bm.to_mesh(cme); bm.free()
    cut = bpy.data.objects.new("cut", cme); bpy.context.collection.objects.link(cut)
    mod = wall.modifiers.new("b", "BOOLEAN"); mod.operation = "DIFFERENCE"; mod.object = cut; mod.solver = "EXACT"
    bpy.context.view_layer.objects.active = wall
    bpy.ops.object.modifier_apply(modifier="b")
    bpy.data.objects.remove(cut)

    bm = bmesh.new(); bm.from_mesh(wall.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.5), verts=bm.verts, edges=bm.edges)
    bm.edges.ensure_lookup_table()
    def on_outline(v, tol=0.01):
        x, z = v.co.x, v.co.z
        if z < -0.001: return False
        if z <= ZS + 1e-4: return abs(abs(x) - A) < tol
        return abs((x / A) ** 2 + ((z - ZS) / RISE) ** 2 - 1) < 0.02
    lip, nback, outer = [], [], []
    for e in bm.edges:
        if len(e.link_faces) != 2: continue
        n0, n1 = e.link_faces[0].normal, e.link_faces[1].normal
        if n0.dot(n1) > 0.5: continue
        v0, v1 = e.verts
        if all(on_outline(v) for v in (v0, v1)):
            ys = (v0.co.y, v1.co.y)
            if all(abs(y - FRONT_Y) < 1e-4 for y in ys): lip.append(e); continue
            if all(abs(y - NICHE_Y) < 1e-4 for y in ys): nback.append(e); continue
        if all(v.co.z > 1e-4 for v in (v0, v1)) or abs(v0.co.y - v1.co.y) > 1e-4:
            # outer box edges except the ones lying on the floor plane (keep the base crisp for floor contact)
            if not (abs(v0.co.z) < 1e-4 and abs(v1.co.z) < 1e-4):
                outer.append(e)
    bmesh.ops.bevel(bm, geom=lip, offset=0.022, segments=5, profile=0.5, affect='EDGES', clamp_overlap=True)
    bm.edges.ensure_lookup_table()
    nback = [e for e in nback if e.is_valid]
    if nback: bmesh.ops.bevel(bm, geom=nback, offset=0.006, segments=2, profile=0.5, affect='EDGES', clamp_overlap=True)
    outer = [e for e in outer if e.is_valid]
    if outer: bmesh.ops.bevel(bm, geom=outer, offset=0.004, segments=2, profile=0.5, affect='EDGES', clamp_overlap=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    # UVs: reveal = (arc length along outline, depth); others = dominant-axis world projection (1 UV = 1 m)
    pts = np.array(outline(400))
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        nx, ny, nz = f.normal
        reveal = abs(ny) < 0.5 and all(inside_open(l.vert.co.x, l.vert.co.z, -0.03) for l in f.loops) \
            and all(NICHE_Y + 0.001 > l.vert.co.y > FRONT_Y - 0.001 for l in f.loops) and \
            all(l.vert.co.z < APEX + 0.03 for l in f.loops) and max(abs(l.vert.co.x) for l in f.loops) < A + 0.03
        for l in f.loops:
            co = l.vert.co
            if reveal:
                d = (pts[:, 0] - co.x) ** 2 + (pts[:, 1] - co.z) ** 2
                l[uv].uv = (cum[int(np.argmin(d))], co.y)
            elif abs(ny) >= max(abs(nx), abs(nz)):
                l[uv].uv = (co.x, co.z)
            elif abs(nx) >= abs(nz):
                l[uv].uv = (co.y, co.z)
            else:
                l[uv].uv = (co.x, co.y)
    bm.to_mesh(wall.data); bm.free()
    wall.data.materials.append(mats["plaster_white"])
    wall.data.materials.append(mats["moss"])
    wall.data.materials.append(mats["fern"])
    bpy.context.view_layer.objects.active = wall; wall.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    ca = wall.data.color_attributes.new("Color", 'BYTE_COLOR', 'POINT')
    ca.data.foreach_set("color", np.ones(len(wall.data.vertices) * 4, np.float32))
    return wall

# ---------------------------------------------------------------- moss height field (1 cm raster)
RX0, RX1, RZ0, RZ1, RES = -A - 0.06, A + 0.06, -0.02, APEX + 0.06, 0.01
GX = np.arange(RX0, RX1 + 1e-9, RES); GZ = np.arange(RZ0, RZ1 + 1e-9, RES)
MOSS_COLS = [(124, 138, 46), (102, 122, 42), (82, 104, 36), (62, 86, 32), (114, 130, 62), (110, 118, 48),
             (72, 98, 42), (140, 146, 54)]
MOSS_W = np.array([0.22, 0.2, 0.18, 0.12, 0.06, 0.1, 0.08, 0.04])

def moss_field():
    """Cushion-moss relief: low lumpy base everywhere, plus bright bun-moss cushions 8-25 cm across standing
    4-12 cm proud, mostly clumped into larger masses (like the picture) with some singles."""
    global MN, MASS
    r = np.random.default_rng(SEED + 2)
    nz_, nx_ = len(GZ), len(GX)
    H = np.full((nz_, nx_), 0.015); T = np.full((nz_, nx_), 3); FR = np.zeros((nz_, nx_))
    MASS = np.zeros((nz_, nx_))
    H += 0.008 * band_noise(512, 2, 6, r)[:nz_, :nx_]
    def stamp(x0, z0, R, hh, ty, frs, expo):
        i0 = max(0, int((x0 - R - RX0) / RES)); i1 = min(nx_, int((x0 + R - RX0) / RES) + 2)
        j0 = max(0, int((z0 - R - RZ0) / RES)); j1 = min(nz_, int((z0 + R - RZ0) / RES) + 2)
        if i0 >= i1 or j0 >= j1: return
        gx, gz = np.meshgrid(GX[i0:i1], GZ[j0:j1])
        d = np.sqrt((gx - x0) ** 2 + (gz - z0) ** 2) / R
        dome = 0.015 + hh * np.clip(1 - d ** 2, 0, 1) ** expo
        sub = H[j0:j1, i0:i1]; msk = dome > sub
        sub[msk] = dome[msk]
        T[j0:j1, i0:i1][msk] = ty
        FR[j0:j1, i0:i1][msk] = np.clip(1 - d[msk], 0, 1) * frs
    # 1) low lumpy base (sheet / short moss): never a flat sheet
    for k in range(2600):
        R = r.uniform(0.02, 0.045)
        stamp(r.uniform(RX0, RX1), r.uniform(RZ0, RZ1), R, R * r.uniform(0.3, 0.6), int(r.choice([2, 3, 6])), 0.45, 0.6)
    # 2) cushion masses
    cush = []
    for m in range(52):
        cx, cz = r.uniform(-A, A), r.uniform(0.1, APEX - 0.2)
        Rm = r.uniform(0.12, 0.34)
        lift = r.uniform(0.0, 0.025)
        gx, gz = np.meshgrid(GX, GZ)
        MASS = np.maximum(MASS, np.clip(1 - np.sqrt((gx - cx) ** 2 + (gz - cz) ** 2) / (Rm + 0.06), 0, 1) ** 0.5)
        for k in range(int((Rm / 0.065) ** 2 * 1.7) + 2):
            ang = r.uniform(0, 2 * np.pi); rr_ = Rm * math.sqrt(r.uniform(0, 1))
            R = float(np.clip(r.lognormal(np.log(0.065), 0.35), 0.04, 0.125))
            cush.append((cx + rr_ * math.cos(ang), cz + rr_ * math.sin(ang), R, R * r.uniform(0.7, 1.05) + lift * (1 - rr_ / Rm)))
    # 3) scattered single cushions
    for k in range(340):
        R = float(np.clip(r.lognormal(np.log(0.055), 0.35), 0.035, 0.11))
        cush.append((r.uniform(RX0, RX1), r.uniform(RZ0, RZ1), R, R * r.uniform(0.6, 1.0)))
    cush.sort(key=lambda c: -c[2])
    bright = [0, 1, 4, 5, 7]
    for (x0, z0, R, hh) in cush:
        stamp(x0, z0, R, hh, bright[r.integers(len(bright))], 1.0, 0.35)
    # bun-moss lumpiness on every cushion
    H += 0.006 * band_noise(512, 25, 60, r)[:nz_, :nx_] * (0.4 + FR)
    H += 0.008 * band_noise(512, 64, 128, r)[:nz_, :nx_] * (0.3 + FR)
    MN = band_noise(512, 40, 140, r)[:nz_, :nx_]
    return H, T, FR

def sample(R, x, z):
    fx = np.clip((np.asarray(x) - RX0) / RES, 0, len(GX) - 1.001)
    fz = np.clip((np.asarray(z) - RZ0) / RES, 0, len(GZ) - 1.001)
    i = fx.astype(int); j = fz.astype(int); u = fx - i; v = fz - j
    return (R[j, i] * (1 - u) * (1 - v) + R[j, i + 1] * u * (1 - v) + R[j + 1, i] * (1 - u) * v + R[j + 1, i + 1] * u * v)

def moss_y(x, z):
    return NICHE_Y - sample(MH, x, z)

def build_moss(acc):
    step = 0.016
    xs = np.arange(-A - 0.03, A + 0.03 + 1e-9, step); zs = np.arange(0.0, APEX + 0.03 + 1e-9, step)
    gx, gz = np.meshgrid(xs, zs)
    ins = inside_open(gx, gz, -0.03)
    nz_, nx_ = gx.shape
    idx = -np.ones(gx.shape, int); idx[ins] = np.arange(ins.sum())
    x = gx[ins]; z = gz[ins]
    jx = (np.random.default_rng(SEED + 3).uniform(-0.3, 0.3, (2, len(x))) * step)
    inner = inside_open(x, z, 0.01) & (z > 0.01)
    x = x + jx[0] * inner; z = z + jx[1] * inner             # break the grid regularity
    h = sample(MH, x, z); y = NICHE_Y - h
    t = np.rint(sample(MT.astype(float), x, z)).astype(int) % len(MOSS_COLS)
    t = MT[np.clip(((z - RZ0) / RES).astype(int), 0, len(GZ) - 1), np.clip(((x - RX0) / RES).astype(int), 0, len(GX) - 1)]
    fr = sample(MF, x, z)
    pal = srgb2lin(np.array(MOSS_COLS, float))
    sm = np.clip(fr / 0.35, 0, 1); sm = sm * sm * (3 - 2 * sm)
    col = pal[t] * 1.12 * (0.22 + 0.78 * sm)[:, None]          # bright cushion tops, dark rims
    col *= (0.85 + 0.3 * np.random.default_rng(SEED + 4).random(len(x)))[:, None]
    col *= np.clip(0.82 + 0.22 * sample(MN, x, z), 0.5, 1.3)[:, None]      # mid-scale mottling
    q = (idx[:-1, :-1] >= 0) & (idx[1:, :-1] >= 0) & (idx[:-1, 1:] >= 0) & (idx[1:, 1:] >= 0)
    a = idx[:-1, :-1][q]; b = idx[:-1, 1:][q]; c = idx[1:, 1:][q]; d = idx[1:, :-1][q]
    tris = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    V = np.stack([x, y, z], 1)
    acc.add(V, tris, col, np.stack([x, z], 1), 1, None)

# ---------------------------------------------------------------- geometry accumulator
class Acc:
    def __init__(s):
        s.V, s.T, s.C, s.UV, s.M, s.N = [], [], [], [], [], []; s.nv = 0
    def add(s, V, T, C, UV, mat, Nd):
        V = np.asarray(V, float); T = np.asarray(T, int)
        if len(T) == 0: return
        C = np.asarray(C, float)
        if C.ndim == 1: C = np.tile(C, (len(V), 1))
        if Nd is None: Nd = np.zeros_like(V)
        Nd = np.asarray(Nd, float)
        if Nd.ndim == 1: Nd = np.tile(Nd, (len(V), 1))
        s.V.append(V); s.T.append(T + s.nv); s.C.append(C); s.UV.append(np.asarray(UV, float))
        s.M.append(np.full(len(T), mat)); s.N.append(Nd); s.nv += len(V)
        STATS['v_' + CUR[0]] = STATS.get('v_' + CUR[0], 0) + len(V)

ACC = Acc()
CUR = ['moss']

def tagged(fn):
    def w(*a, **k):
        CUR[0] = fn.__name__; return fn(*a, **k)
    return w
STATS = {}

def stat(k, n=1): STATS[k] = STATS.get(k, 0) + n

# ---------------------------------------------------------------- curves and frames
G = np.array([0, 0, -1.0])

def curve(p0, d0, L, n, droop, wob=0.0, rr=None, pw=1.4):
    t = np.linspace(0, 1, n + 1)
    dirs = nrm(d0[None, :] + droop * (t[:, None] ** pw) * G[None, :])
    if wob and rr is not None:
        ph = rr.uniform(0, 6.28, 3)
        dirs = nrm(dirs + wob * np.stack([np.sin(t * 7 + ph[0]), np.sin(t * 5 + ph[1]) * 0.3, np.sin(t * 6 + ph[2])], 1))
    ds = L / n
    pts = p0 + np.concatenate([[np.zeros(3)], np.cumsum(dirs[:-1] * ds, axis=0)])
    return pts, dirs

def frames(T, ref, twist=0.0):
    S = np.zeros_like(T)
    s = np.cross(T[0], ref)
    if np.linalg.norm(s) < 1e-3: s = np.cross(T[0], [1, 0, 0])
    s = s / np.linalg.norm(s)
    for i in range(len(T)):
        s = s - np.dot(s, T[i]) * T[i]; s /= max(np.linalg.norm(s), 1e-9)
        if twist:
            ang = twist / len(T)
            s = s * math.cos(ang) + np.cross(T[i], s) * math.sin(ang)
        S[i] = s
    U = np.cross(S, T)
    return S, U

def ribbon(pts, S, width, col, mat=2):
    n = len(pts)
    w = np.broadcast_to(np.asarray(width, float), (n,))
    V = np.concatenate([pts + S * w[:, None] * 0.5, pts - S * w[:, None] * 0.5])
    i = np.arange(n - 1)
    T = np.concatenate([np.stack([i, i + 1, n + i + 1], 1), np.stack([i, n + i + 1, n + i], 1)])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    UV = np.concatenate([np.stack([w * 0.5, s], 1), np.stack([-w * 0.5, s], 1)])
    ACC.add(V, T, col, UV, mat, None)

def tube(pts, radius, col, sides=4, ref=(0, -1, 0)):
    n = len(pts)
    Tn = nrm(np.gradient(pts, axis=0))
    S, U = frames(Tn, np.array(ref, float))
    r = np.broadcast_to(np.asarray(radius, float), (n,))
    ang = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    V = (pts[:, None, :] + r[:, None, None] * (np.cos(ang)[None, :, None] * S[:, None, :] +
                                                np.sin(ang)[None, :, None] * U[:, None, :])).reshape(-1, 3)
    tris = []
    for i in range(n - 1):
        for k in range(sides):
            a = i * sides + k; b = i * sides + (k + 1) % sides; c = (i + 1) * sides + (k + 1) % sides; d = (i + 1) * sides + k
            tris += [(a, b, c), (a, c, d)]
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    UV = np.stack([np.tile(ang / (2 * np.pi), n) * 2 * np.pi * r.repeat(sides), s.repeat(sides)], 1)
    ACC.add(V, tris, col, UV, 2, None)

# ---------------------------------------------------------------- leaf builders
def broad_leaf(base, D, N, L, W, rr, col, kind="heart", stations=7, fold=0.12, curl=0.5, wave=0.0,
               mid_col=None, varieg=0.0):
    """Leaf with a midrib and two columns per side. D: along leaf, N: upper-surface normal."""
    D = nrm(D); N = nrm(N - np.dot(N, D) * D); S = np.cross(N, D)
    t = np.linspace(0, 1, stations)
    if kind == "heart":
        w = (1 - t) ** 0.85 * (t + 0.10) ** 0.5; back = -0.12 * L * (1 - t) ** 5
    elif kind == "strap":
        w = np.sin(np.pi * np.clip(t, 0, 1) ** 0.75) ** 0.6 * (1 - t ** 4) * 0.8 + 0.08 * (1 - t); back = 0 * t
    elif kind == "lance":
        w = np.sin(np.pi * t ** 0.8) ** 0.9; back = 0 * t
    elif kind == "clover":
        w = np.clip(t, 0, 1) ** 0.55 * np.clip(1 - t, 0, 1) ** 0.2 + 0.02; back = 0 * t
    else:  # oval
        w = np.sin(np.pi * np.clip(t * 0.95 + 0.03, 0, 1)) ** 0.7; back = 0 * t
    w = w / w.max() * W * 0.5
    # longitudinal arch: along-direction rotates toward -N
    ang = curl * t ** 1.3
    along = np.cumsum(np.concatenate([[0], np.diff(t)]) [:, None] * (np.cos(ang)[:, None] * D - np.sin(ang)[:, None] * N) * L, axis=0)
    mid = base + along
    tang = nrm(np.cos(ang)[:, None] * D - np.sin(ang)[:, None] * N)
    nloc = nrm(np.cross(tang, S))
    if np.dot(nloc[0], N) < 0: nloc = -nloc
    rows, cols_ = [], []
    fr = np.array([-1, -0.5, 0, 0.5, 1])
    for k in range(stations - 1):
        ph = rr.uniform(0, 6.28)
        pts = []
        for f in fr:
            off = S * (f * w[k]) + D * (back[k] * abs(f))
            dn = -fold * w[k] * (abs(f) ** 1.6)
            if wave and abs(f) == 1:
                dn += wave * W * math.sin(t[k] * 18 + ph * f)
            pts.append(mid[k] + off + nloc[k] * dn)
        rows.append(pts)
    tip = mid[-1] - (D * 0.28 * L if kind == "clover" else 0)   # clover leaflets are notched at the tip
    V = [p for r in rows for p in r] + [tip]
    nt = len(V) - 1
    tris = []
    for k in range(stations - 2):
        for j in range(4):
            a = k * 5 + j; b = a + 1; c = (k + 1) * 5 + j + 1; d = (k + 1) * 5 + j
            tris += [(a, b, c), (a, c, d)]
    k = stations - 2
    for j in range(4):
        tris.append((k * 5 + j, k * 5 + j + 1, nt))
    V = np.array(V)
    C = np.tile(col, (len(V), 1))
    lat = np.array([abs(fv) for _ in range(stations - 1) for fv in fr] + [0])
    tt = np.array([t[k] for k in range(stations - 1) for _ in fr] + [1.0])
    C = C * (0.86 + 0.22 * tt[:, None]) * (1.0 - 0.06 * lat[:, None])
    if mid_col is not None:
        m = lat == 0; C[m] = mid_col
    if varieg:
        vn = rr.random(len(V)) < varieg
        C[vn] = C[vn] * 0.65 + srgb2lin((170, 172, 96)) * 0.35
    Nd = np.tile(N, (len(V), 1))
    UV = np.stack([(V - base) @ S, (V - base) @ D], 1)
    ACC.add(V, tris, C, UV, 2, Nd)

# ---------------------------------------------------------------- plants
def root_point(x, z, sink=0.012):
    return np.array([x, float(moss_y(x, z)) + sink, z])

def inward(x, z):
    d = np.array([-x, 0.0, (1.7 - z) * 0.8]); d = d / max(np.linalg.norm(d), 1e-6)
    w = float(np.clip(1 - edge_dist(x, z) / 0.4, 0, 1))
    return d, w

@tagged
def boston(x, z, rr, scale=1.0, nfr=None):
    p0 = root_point(x, z)
    vin, wi = inward(x, z)
    base_col = [(88, 122, 44), (72, 108, 40), (102, 134, 48), (62, 96, 40), (80, 116, 52), (58, 92, 58)][rr.integers(6)]
    nfr = nfr or int(rr.integers(7, 11) * (0.6 + 0.4 * scale))
    for f in range(nfr):
        el = rr.uniform(0.15, 1.35)                 # angle away from clump axis
        az = rr.uniform(0, 2 * np.pi)
        axis = nrm(np.array([0, -1, 0.45]))
        e1 = np.array([1.0, 0, 0]); e2 = nrm(np.cross(axis, e1))
        d0 = nrm(axis * math.cos(el) + math.sin(el) * (e1 * math.cos(az) + e2 * math.sin(az)))
        d0 = nrm(d0 + vin * wi * 0.9)
        if d0[1] > -0.25: d0[1] = -0.25; d0 = nrm(d0)
        L = rr.uniform(0.3, 0.62) * scale
        n = max(12, int(28 * (L / 0.5) ** 0.75))
        pts, T = curve(p0, d0, L, n, rr.uniform(0.9, 2.4), wob=0.05, rr=rr)
        S, U = frames(T, np.array([0, -0.4, 1.0]), twist=rr.uniform(-0.6, 0.6))
        col = jitter(base_col, rr)
        ribbon(pts, S, np.linspace(0.0035, 0.0012, len(pts)) * scale ** 0.5, col * 0.7)
        t = np.linspace(0, 1, len(pts))
        lmax = rr.uniform(0.045, 0.066) * (0.65 + 0.35 * scale)
        sel = np.where(t > 0.12)[0][:-1]
        Vs, Ts, Cs, UVs, Ns = [], [], [], [], []
        brown = rr.random() < 0.08
        for i in sel:
            tt = t[i]
            l = lmax * (math.sin(math.pi * min(1, (tt - 0.08) / 0.95)) ** 0.7) * (1.06 - 0.25 * tt)
            if l < 0.006: continue
            for side in (1, -1):
                a = math.radians(28 + 22 * tt + rr.uniform(-6, 6))
                Dl = nrm(side * S[i] * math.cos(a) + T[i] * math.sin(a) - U[i] * rr.uniform(0.05, 0.35))
                Nl = nrm(U[i] + side * S[i] * 0.25)
                Wl = nrm(np.cross(Nl, Dl))
                w = 0.32 * l
                b = pts[i] + side * S[i] * 0.0015
                tip = b + Dl * l - Nl * l * 0.12
                mid = b + Dl * l * 0.45
                left = mid + Wl * w * 0.5 - Nl * w * 0.25
                right = mid - Wl * w * 0.5 - Nl * w * 0.25
                k = len(Vs) * 0
                vv = np.array([b, left, tip, right])
                c = col * rr.uniform(0.88, 1.12) * np.array([[0.85], [1.0], [1.15], [1.0]])
                if brown and tt < 0.35:
                    c = c * 0.4 + srgb2lin((130, 110, 50)) * 0.6
                Vs.append(vv); Cs.append(c); Ns.append(np.tile(Nl, (4, 1)))
                UVs.append(np.stack([(vv - b) @ Wl, (vv - b) @ Dl], 1))
        if not Vs: continue
        nl = len(Vs)
        V = np.concatenate(Vs); C = np.concatenate(Cs); Nd = np.concatenate(Ns); UV = np.concatenate(UVs)
        o = np.arange(nl)[:, None] * 4
        tris = np.concatenate([o + np.array([[0, 1, 2]]), o + np.array([[0, 2, 3]])])
        ACC.add(V, tris, C, UV, 2, Nd)
        stat("boston_fronds")

@tagged
def maidenhair(x, z, rr, scale=1.0):
    p0 = root_point(x, z)
    vin, wi = inward(x, z)
    base_col = [(120, 150, 62), (104, 142, 56), (130, 156, 66)][rr.integers(3)]
    stem_col = srgb2lin((38, 28, 22))
    for f in range(int(rr.integers(6, 11) * (0.5 + 0.5 * scale))):
        az = rr.uniform(0, 2 * np.pi); el = rr.uniform(0.1, 1.0)
        axis = nrm(np.array([0, -1, 0.7]))
        e1 = np.array([1.0, 0, 0]); e2 = nrm(np.cross(axis, e1))
        d0 = nrm(axis * math.cos(el) + math.sin(el) * (e1 * math.cos(az) + e2 * math.sin(az)) + vin * wi * 0.8)
        if d0[1] > -0.3: d0[1] = -0.3; d0 = nrm(d0)
        L = rr.uniform(0.14, 0.28) * scale
        pts, T = curve(p0, d0, L, 8, rr.uniform(0.6, 1.6))
        S, U = frames(T, np.array([0, -0.3, 1.0]))
        ribbon(pts, S, 0.0014, stem_col)
        col = jitter(base_col, rr, vv=0.12)
        npin = int(rr.integers(3, 6))
        Vs, Cs, Ns, UVs = [], [], [], []
        for pi_ in range(npin):
            i = int(len(pts) * (0.45 + 0.5 * pi_ / npin))
            i = min(i, len(pts) - 1)
            side = 1 if pi_ % 2 else -1
            dp = nrm(side * S[i] * 0.8 + T[i] * 0.6 - U[i] * 0.2)
            lp = rr.uniform(0.05, 0.11) * scale
            pp, Tp = curve(pts[i], dp, lp, 5, rr.uniform(0.4, 1.0))
            Sp, Up = frames(Tp, U[i] + np.array([0, -0.3, 0.5]))
            ribbon(pp, Sp, 0.0009, stem_col)
            for k in range(1, len(pp)):
                for sd in (1, -1):
                    if rr.random() < 0.35: continue
                    r = rr.uniform(0.006, 0.011) * scale ** 0.4 * (1.1 - 0.4 * k / len(pp))
                    Dp = nrm(sd * Sp[min(k, len(Sp) - 1)] + Tp[min(k, len(Tp) - 1)] * 0.5 - Up[min(k, len(Up) - 1)] * 0.5)
                    Np = nrm(Up[min(k, len(Up) - 1)] * 0.8 - Dp * 0.3 + rr.normal(0, 0.25, 3))
                    Wp = nrm(np.cross(Np, Dp))
                    c0 = pp[k] + Dp * 0.004
                    angs = np.linspace(-1.2, 1.2, 4)
                    rim = [c0 + r * (math.cos(a) * Dp + math.sin(a) * Wp) * (0.85 + 0.15 * rr.random()) - Np * r * 0.25 for a in angs]
                    vv = np.array([c0] + rim)
                    Vs.append(vv); Ns.append(np.tile(Np, (5, 1)))
                    Cs.append(np.tile(col * rr.uniform(0.9, 1.1), (5, 1)) * np.array([[0.85]] + [[1.05]] * 4))
                    UVs.append(np.stack([(vv - c0) @ Wp, (vv - c0) @ Dp], 1))
        if Vs:
            nl = len(Vs); o = np.arange(nl)[:, None] * 5
            tris = np.concatenate([o + np.array([[0, k, k + 1]]) for k in range(1, 4)])
            ACC.add(np.concatenate(Vs), tris, np.concatenate(Cs), np.concatenate(UVs), 2, np.concatenate(Ns))
        stat("maidenhair_fronds")

@tagged
def asparagus(x, z, rr, scale=1.0):
    p0 = root_point(x, z)
    vin, wi = inward(x, z)
    base_col = [(96, 136, 44), (84, 124, 40), (104, 140, 50)][rr.integers(3)]
    for f in range(int(rr.integers(4, 8) * (0.5 + 0.5 * scale))):
        az = rr.uniform(0, 2 * np.pi); el = rr.uniform(0.2, 1.3)
        axis = nrm(np.array([0, -1, 0.5]))
        e1 = np.array([1.0, 0, 0]); e2 = nrm(np.cross(axis, e1))
        d0 = nrm(axis * math.cos(el) + math.sin(el) * (e1 * math.cos(az) + e2 * math.sin(az)) + vin * wi)
        if d0[1] > -0.2: d0[1] = -0.2; d0 = nrm(d0)
        L = rr.uniform(0.25, 0.5) * scale
        n = 16
        pts, T = curve(p0, d0, L, n, rr.uniform(1.0, 2.6), wob=0.08, rr=rr)
        S, U = frames(T, np.array([0, -0.4, 1.0]))
        col = jitter(base_col, rr, vv=0.12)
        ribbon(pts, S, np.linspace(0.003, 0.0012, len(pts)), col * 0.8)
        # needles: whorls along the stem
        s_all = np.linspace(0.12, 0.98, int(L / 0.017))
        Vs, Cs, Ns, UVs = [], [], [], []
        for s in s_all:
            i = min(int(s * n), n - 1); fr_ = s * n - i
            p = pts[i] * (1 - fr_) + pts[i + 1] * fr_
            for k in range(3):
                th = rr.uniform(0, 2 * np.pi)
                rad = math.cos(th) * S[i] + math.sin(th) * U[i]
                dn = nrm(rad + T[i] * rr.uniform(0.4, 0.9) - U[i] * 0.2)
                ln = rr.uniform(0.012, 0.022) * (1.1 - 0.4 * s)
                wn = nrm(np.cross(dn, U[i] + 1e-3)) * 0.0011
                vv = np.array([p + wn, p - wn, p + dn * ln])
                Vs.append(vv); Ns.append(np.tile(nrm(np.cross(wn, dn)), (3, 1)))
                Cs.append(np.tile(col * rr.uniform(0.85, 1.15), (3, 1)) * np.array([[0.9], [0.9], [1.12]]))
                UVs.append(np.array([[0.0011, 0], [-0.0011, 0], [0, ln]]))
        nl = len(Vs); o = np.arange(nl)[:, None] * 3
        ACC.add(np.concatenate(Vs), o + np.array([[0, 1, 2]]), np.concatenate(Cs), np.concatenate(UVs), 2, np.concatenate(Ns))
        stat("asparagus_stems")

@tagged
def pothos(x, z, rr, scale=1.0):
    golden = rr.random() < 0.55
    base_col = (118, 140, 52) if golden else (52, 92, 42)
    stem_col = srgb2lin((88, 120, 50))
    for v in range(int(rr.integers(2, 5))):
        L = rr.uniform(0.25, 0.95) * scale
        n = max(8, int(L / 0.03))
        xs = x + np.cumsum(np.concatenate([[0], rr.normal(0, 0.012, n)])) + np.sin(np.linspace(0, rr.uniform(2, 6), n + 1)) * 0.03
        zs = z - np.linspace(0, L, n + 1) * rr.uniform(0.85, 1.0)
        zs = np.maximum(zs, 0.05)
        off = 0.015 + 0.03 * np.sin(np.linspace(0, 3, n + 1)) ** 2
        ys = moss_y(xs, zs) - off
        pts = np.stack([xs, ys, zs], 1)
        Tn = nrm(np.gradient(pts, axis=0))
        S, U = frames(Tn, np.array([0, -1, 0.0]))
        ribbon(pts, S, 0.0035, stem_col)
        col = jitter(base_col, rr, vv=0.15)
        node = 0.0; side = 1
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        while True:
            node += rr.uniform(0.05, 0.085)
            if node > s[-1]: break
            i = int(np.searchsorted(s, node)) - 1; i = max(0, min(i, n - 1))
            p = pts[i]
            frac = node / s[-1]
            pet = nrm(np.array([side * 0.5, -0.9, rr.uniform(-0.1, 0.4)]))
            pl = rr.uniform(0.02, 0.045)
            pb = p + pet * pl
            ribbon(np.array([p, p + pet * pl * 0.5, pb]), np.tile(nrm(np.cross(pet, [0, 0, 1])), (3, 1)), 0.0025, stem_col)
            D = nrm(np.array([side * rr.uniform(0.1, 0.6), rr.uniform(-0.4, -0.1), -rr.uniform(0.5, 1.0)]))
            N = nrm(np.array([rr.normal(0, 0.3), -1.0, rr.uniform(0.1, 0.6)]))
            Ll = rr.uniform(0.055, 0.11) * (1.15 - 0.45 * frac) * scale ** 0.5
            broad_leaf(pb, D, N, Ll, Ll * rr.uniform(0.62, 0.75), rr, col * rr.uniform(0.9, 1.1), "heart", 6,
                       fold=-0.1, curl=rr.uniform(0.2, 0.6), varieg=0.18 if golden else 0.0)
            side = -side
            stat("pothos_leaves")

@tagged
def philodendron(x, z, rr, scale=1.0):
    p0 = root_point(x, z)
    vin, wi = inward(x, z)
    base_col = [(40, 76, 34), (50, 88, 40), (36, 66, 32), (58, 96, 54)][rr.integers(4)]
    for k in range(int(rr.integers(4, 8))):
        az = rr.uniform(0, 2 * np.pi); el = rr.uniform(0.1, 0.9)
        axis = nrm(np.array([0, -1, 0.6]))
        e1 = np.array([1.0, 0, 0]); e2 = nrm(np.cross(axis, e1))
        d0 = nrm(axis * math.cos(el) + math.sin(el) * (e1 * math.cos(az) + e2 * math.sin(az)) + vin * wi * 0.8)
        if d0[1] > -0.35: d0[1] = -0.35; d0 = nrm(d0)
        Lp = rr.uniform(0.07, 0.17) * scale
        pts, T = curve(p0, d0, Lp, 6, rr.uniform(0.2, 0.8))
        S, U = frames(T, np.array([0, -0.3, 1.0]))
        col = jitter(base_col, rr, vv=0.14)
        ribbon(pts, S, 0.005, col * 0.9)
        D = nrm(T[-1] * 0.6 + np.array([0, -0.2, -0.5]) + rr.normal(0, 0.2, 3))
        N = nrm(np.array([0, -0.7, 0.7]) + rr.normal(0, 0.25, 3))
        Ll = rr.uniform(0.12, 0.22) * scale
        broad_leaf(pts[-1], D, N, Ll, Ll * rr.uniform(0.55, 0.7), rr, col, "heart", 9, fold=0.08,
                   curl=rr.uniform(0.3, 0.8), mid_col=col * 1.25)
        stat("philodendron_leaves")

@tagged
def strap_rosette(x, z, rr, scale=1.0, kind="birdnest"):
    p0 = root_point(x, z, 0.02)
    vin, wi = inward(x, z)
    if kind == "birdnest":
        base_col = [(104, 142, 50), (92, 132, 46), (114, 148, 54)][rr.integers(3)]
        nlv, Lr, Wr, mid = rr.integers(9, 15), (0.18, 0.38), (0.13, 0.18), srgb2lin((46, 40, 26))
    else:  # bromeliad
        base_col = [(116, 132, 56), (128, 136, 62), (104, 124, 52)][rr.integers(3)]
        nlv, Lr, Wr, mid = rr.integers(10, 16), (0.13, 0.26), (0.12, 0.16), None
    axis = nrm(np.array([0, -1, 0.55]) + vin * wi * 0.5)
    e1 = nrm(np.cross(axis, [0, 0, 1.0])); e2 = np.cross(e1, axis)
    for k in range(int(nlv)):
        az = 2 * np.pi * k / nlv + rr.uniform(-0.3, 0.3); el = rr.uniform(0.25, 1.15)
        D = nrm(axis * math.cos(el) + math.sin(el) * (e1 * math.cos(az) + e2 * math.sin(az)))
        if D[1] > -0.1: D[1] = -0.1; D = nrm(D)
        N = nrm(axis - D * np.dot(axis, D) + np.array([0, 0, 0.3]))
        L = rr.uniform(*Lr) * scale
        col = jitter(base_col, rr, vv=0.12)
        if kind == "bromeliad" and rr.random() < 0.6:
            col = col * 0.6 + srgb2lin((150, 62, 52)) * 0.4
        broad_leaf(p0, D, N, L, L * rr.uniform(*Wr), rr, col, "strap", 11, fold=0.18, curl=rr.uniform(0.4, 1.2),
                   wave=0.06 if kind == "birdnest" else 0.0, mid_col=mid)
        stat(kind + "_leaves")

@tagged
def leafy(x, z, rr, scale=1.0):
    """Mounded leafy plant (peperomia / fittonia / small philodendron style): oval leaves on short petioles."""
    p0 = root_point(x, z)
    vin, wi = inward(x, z)
    base_col = [(58, 96, 52), (46, 82, 44), (72, 108, 50), (88, 120, 54), (52, 94, 62), (100, 128, 58)][rr.integers(6)]
    vein = rr.random() < 0.35
    axis = nrm(np.array([0, -1, 0.45]) + vin * wi * 0.6)
    e1 = nrm(np.cross(axis, [0, 0, 1.0])); e2 = np.cross(e1, axis)
    nlv = int(rr.integers(14, 28) * (0.6 + 0.4 * scale))
    for k in range(nlv):
        az = rr.uniform(0, 2 * np.pi); el = rr.uniform(0.0, 1.25)
        d0 = nrm(axis * math.cos(el) + math.sin(el) * (e1 * math.cos(az) + e2 * math.sin(az)))
        if d0[1] > -0.2: d0[1] = -0.2; d0 = nrm(d0)
        Lp = rr.uniform(0.03, 0.11) * scale
        pts, T = curve(p0, d0, Lp, 3, rr.uniform(0.2, 0.7))
        S, U = frames(T, np.array([0, -0.3, 1.0]))
        col = jitter(base_col, rr, vv=0.14)
        ribbon(pts, S, 0.0028, col * 0.85)
        D = nrm(T[-1] + np.array([0, 0, -0.25]) + rr.normal(0, 0.2, 3))
        N = nrm(axis * 0.6 + np.array([0, -0.2, 0.5]) + rr.normal(0, 0.3, 3))
        Ll = rr.uniform(0.045, 0.09) * (0.7 + 0.3 * scale)
        broad_leaf(pts[-1], D, N, Ll, Ll * rr.uniform(0.55, 0.75), rr, col, "oval", 6, fold=0.14,
                   curl=rr.uniform(0.1, 0.5), mid_col=col * (1.6 if vein else 1.15))
        stat("leafy_leaves")

@tagged
def tassel(x, z, rr, scale=1.0):
    """Hanging tassel-fern cascade: ropes densely clad in small scale leaves, hanging close together."""
    p0 = root_point(x, z)
    base_col = [(128, 146, 84), (116, 138, 76), (138, 152, 90), (104, 128, 70)][rr.integers(4)]
    for k in range(int(rr.integers(7, 11) * scale)):
        d0 = nrm(np.array([rr.normal(0, 0.3), -1.0, rr.uniform(0.1, 0.7)]))
        L = rr.uniform(0.18, 0.55) * scale
        n = 12
        pts, T = curve(p0 + np.array([rr.normal(0, 0.018), 0, rr.normal(0, 0.012)]), d0, L, n, rr.uniform(3.0, 6.0),
                       pw=0.6, wob=0.04, rr=rr)
        col = jitter(base_col, rr, vv=0.12)
        r = np.linspace(0.0045, 0.002, len(pts))
        tube(pts, r, col * 0.7, sides=4)
        S, U = frames(T, np.array([0, -1, 0.0]))
        s_all = np.arange(0.05, 0.99, 0.021 / L)
        Vs, Cs, Ns, UVs = [], [], [], []
        for j, s in enumerate(s_all):
            i = min(int(s * n), n - 1); fr_ = s * n - i
            p = pts[i] * (1 - fr_) + pts[i + 1] * fr_
            for q in range(4):
                th = 2 * np.pi * q / 4 + j * 0.8 + rr.uniform(-0.3, 0.3)
                rad = math.cos(th) * S[i] + math.sin(th) * U[i]
                dn = nrm(rad * rr.uniform(0.6, 1.0) + T[i])
                ln = rr.uniform(0.024, 0.038) * (1.08 - 0.35 * s)
                wv = nrm(np.cross(dn, rad)) * 0.0042
                b = p + rad * r[i]
                vv = np.array([b + wv, b - wv, b + dn * ln])
                Vs.append(vv); Ns.append(np.tile(nrm(rad - dn * 0.5), (3, 1)))
                Cs.append(np.tile(col * rr.uniform(0.88, 1.14), (3, 1)) * np.array([[0.8], [0.8], [1.15]]))
                UVs.append(np.array([[0.0042, 0], [-0.0042, 0], [0, ln]]))
        nl = len(Vs); o = np.arange(nl)[:, None] * 3
        ACC.add(np.concatenate(Vs), o + np.array([[0, 1, 2]]), np.concatenate(Cs), np.concatenate(UVs), 2, np.concatenate(Ns))
        stat("tassel_strands")

@tagged
def groundcover(x, z, rr):
    """Small clover / oxalis tuft: a few stems, each with three notched (obcordate) leaflets. Replaces the old
    speck-like ground cover."""
    base_col = [(92, 130, 44), (80, 120, 46), (104, 138, 50)][rr.integers(3)]
    for k in range(int(rr.integers(4, 8))):
        px = x + rr.normal(0, 0.025); pz = z + rr.normal(0, 0.025)
        if not inside_open(px, pz, 0.03) or pz < 0.04: continue
        p0 = np.array([px, float(moss_y(px, pz)) + 0.004, pz])
        d0 = nrm(np.array([rr.normal(0, 0.35), -1.0, rr.uniform(0.0, 0.7)]))
        pts, T = curve(p0, d0, rr.uniform(0.025, 0.055), 3, 0.3)
        S, U = frames(T, np.array([0, -0.3, 1.0]))
        col = jitter(base_col, rr, vv=0.12)
        ribbon(pts, S, 0.0014, col * 0.8)
        N = nrm(T[-1] * 0.8 + np.array([0, 0, 0.4]) + rr.normal(0, 0.15, 3))
        a1 = nrm(np.cross(N, [0, 0, 1.0]) + 1e-4); a2 = np.cross(N, a1)
        ph = rr.uniform(0, 2 * np.pi); Ll = rr.uniform(0.011, 0.018)
        for q in range(3):
            th = ph + q * 2 * np.pi / 3
            D = nrm(math.cos(th) * a1 + math.sin(th) * a2 - N * 0.15)
            broad_leaf(pts[-1], D, N, Ll, Ll * 1.15, rr, col * rr.uniform(0.92, 1.08), "clover", 5, fold=0.12, curl=0.15)
        stat("clover_stems")

# ---------------------------------------------------------------- placement
def poisson(r, margin, rr, k=24, existing=()):
    """Bridson-ish dart throwing inside the opening."""
    pts = list(existing)
    cand = rr.uniform([-A, 0], [A, APEX], (int((2 * A * APEX) / (r * r) * 30), 2))
    cell = r / math.sqrt(2)
    grid = {}
    def key(p): return (int((p[0] + A) / cell), int(p[1] / cell))
    for p in pts: grid.setdefault(key(p), []).append(p)
    out = []
    for p in cand:
        if not inside_open(p[0], p[1], margin) or p[1] < margin * 0.6: continue
        kx, kz = key(p); ok = True
        for i in range(kx - 2, kx + 3):
            for j in range(kz - 2, kz + 3):
                for q in grid.get((i, j), ()):
                    if (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 < r * r: ok = False; break
                if not ok: break
            if not ok: break
        if ok:
            grid.setdefault((kx, kz), []).append(p); out.append(p)
    return out

def pick(rr, opts):
    names = [o[0] for o in opts]; w = np.array([max(o[1], 0) for o in opts], float)
    return names[rr.choice(len(names), p=w / w.sum())]

def density(x, z):
    """low-frequency plant density in [0,1]; edges and the upper head are kept dense like the picture."""
    v = sample(DENS, x, z)
    e = float(np.clip(1 - edge_dist(x, z) / 0.55, 0, 1))
    m = float(sample(MASS, x, z))
    return float(np.clip(0.5 + 0.45 * v + 0.4 * e - 0.55 * m, 0, 1))

def place_plants():
    global DENS
    rr = np.random.default_rng(SEED + 10)
    DENS = band_noise(512, 3, 7, np.random.default_rng(SEED + 11))[:len(GZ), :len(GX)]
    big = poisson(0.23, 0.06, rr)
    for (x, z) in big:
        e = float(np.clip(1 - edge_dist(x, z) / 0.7, 0, 1))
        top = z > 2.5; low = z < 0.8
        centre = abs(x) < 0.9 and 0.8 < z < 2.6
        k = pick(rr, [("boston", 0.20 + 0.08 * e), ("leafy", 0.18), ("birdnest", 0.04 + 0.05 * (e + low)), ("philo", 0.07 + 0.05 * low),
                      ("pothos", 0.10 + 0.06 * top), ("tassel", 0.24 if z > 1.3 else 0.02), ("asparagus", 0.09),
                      ("bromeliad", 0.08 if z < 1.1 else 0.0), ("maiden", 0.09),
                      ("gap", 0.9 * max(0.0, 0.55 - density(x, z)) + (0.04 if centre else 0.0))])
        sc = rr.uniform(0.85, 1.25)
        if k == "boston": boston(x, z, rr, sc)
        elif k == "leafy": leafy(x, z, rr, sc)
        elif k == "birdnest": strap_rosette(x, z, rr, sc, "birdnest")
        elif k == "philo": philodendron(x, z, rr, sc)
        elif k == "pothos": pothos(x, z, rr, sc)
        elif k == "tassel": tassel(x, z, rr, sc)
        elif k == "asparagus": asparagus(x, z, rr, sc)
        elif k == "bromeliad": strap_rosette(x, z, rr, sc, "bromeliad")
        elif k == "maiden": maidenhair(x, z, rr, sc * 1.1)
        stat("big_" + k)
    small = poisson(0.165, 0.04, rr, existing=[tuple(p) for p in big])
    for (x, z) in small:
        if rr.random() > 0.35 + density(x, z):
            stat("small_gap"); continue
        k = pick(rr, [("maiden", 0.06), ("boston", 0.28), ("leafy", 0.26), ("asparagus", 0.08), ("pothos", 0.12), ("ground", 0.15), ("strap", 0.03)])
        sc = rr.uniform(0.5, 0.75)
        if k == "maiden": maidenhair(x, z, rr, sc + 0.1)
        elif k == "leafy": leafy(x, z, rr, sc + 0.15)
        elif k == "boston": boston(x, z, rr, sc, nfr=int(rr.integers(4, 7)))
        elif k == "asparagus": asparagus(x, z, rr, sc)
        elif k == "pothos": pothos(x, z, rr, sc)
        elif k == "strap": strap_rosette(x, z, rr, sc + 0.1, "birdnest")
        else: groundcover(x, z, rr)
        stat("small_" + k)

# ---------------------------------------------------------------- gap filling: no bare moss patch bigger than a hand
def _cov_raster(start):
    """mark 1 cm cells (moss raster grid) covered by fern geometry added since element index `start`."""
    for k in range(start, len(ACC.V)):
        if ACC.M[k][0] != 2: continue
        V = ACC.V[k]; T = ACC.T[k] - (ACC.T[k].min() if len(ACC.T[k]) else 0)
        if len(T) == 0: continue
        if len(V) < 4 * len(T) // 3 + 4 and len(T) < 3 * len(V):  # thin ribbons/tubes cover almost nothing: skip stems
            pass
        tri = V[T]
        area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) * 0.5
        tri = tri[area > 4e-6]                                   # ignore needle-thin slivers and stem ribbons
        if len(tri) == 0: continue
        P = np.concatenate([tri.mean(1), (tri[:, 0] + tri[:, 1]) / 2, (tri[:, 1] + tri[:, 2]) / 2, (tri[:, 2] + tri[:, 0]) / 2, tri.reshape(-1, 3)])
        i = np.clip(((P[:, 0] - RX0) / RES).astype(int), 0, len(GX) - 1)
        j = np.clip(((P[:, 2] - RZ0) / RES).astype(int), 0, len(GZ) - 1)
        COV[j, i] = True
    return len(ACC.V)

def _grow(m, n):
    for _ in range(n):
        g = m.copy()
        g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
        m = g
    return m

def _erode(m):
    e = m.copy()
    e[1:] &= m[:-1]; e[:-1] &= m[1:]; e[:, 1:] &= m[:, :-1]; e[:, :-1] &= m[:, 1:]
    e[1:, 1:] &= m[:-1, :-1]; e[:-1, :-1] &= m[1:, 1:]; e[1:, :-1] &= m[:-1, 1:]; e[:-1, 1:] &= m[1:, :-1]
    e[0] = e[-1] = False; e[:, 0] = e[:, -1] = False
    return e

def fill_gaps(rr, max_cm=7):
    global COV
    COV = np.zeros((len(GZ), len(GX)), bool)
    gx, gz = np.meshgrid(GX, GZ)
    valid = inside_open(gx, gz, 0.03) & (gz > 0.06)
    done = _cov_raster(0)
    for it in range(900):
        bare = valid & ~COV & (MASS < 0.15) & (MH < 0.045)       # only flat base gaps; cushions stay exposed
        m = bare; r = 0; last = m
        while m.any():
            last = m; m = _erode(m); r += 1
        size_cm = 2 * r - 1
        if size_cm < max_cm: break
        js, is_ = np.nonzero(last)
        q = rr.integers(len(js)); x = float(GX[is_[q]]); z = float(GZ[js[q]])
        roll = rr.random()
        if size_cm >= 22 and roll < 0.5: leafy(x, z, rr, rr.uniform(0.45, 0.65)); stat("fill_leafy")
        elif size_cm >= 22: boston(x, z, rr, rr.uniform(0.45, 0.6), nfr=int(rr.integers(4, 6))); stat("fill_boston")
        elif roll < 0.5: groundcover(x, z, rr); stat("fill_clover")
        else: leafy(x, z, rr, rr.uniform(0.3, 0.45)); stat("fill_leafy")
        done = _cov_raster(done)
    STATS["fill_final_bare_cm"] = int(size_cm)

# ---------------------------------------------------------------- assemble
def finalize_plants_and_moss(mats):
    V = np.concatenate(ACC.V); T = np.concatenate(ACC.T); C = np.concatenate(ACC.C)
    UV = np.concatenate(ACC.UV); M = np.concatenate(ACC.M); Nd = np.concatenate(ACC.N)
    # orient leaf triangles so their winding normal agrees with the intended upper-surface normal
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    fn = np.cross(b - a, c - a)
    want = Nd[T[:, 0]] + Nd[T[:, 1]] + Nd[T[:, 2]]
    flip = (np.einsum('ij,ij->i', fn, want) < 0) & (np.linalg.norm(want, axis=1) > 0)
    T[flip] = T[flip][:, [0, 2, 1]]
    moss_mask = M == 1
    T[moss_mask] = T[moss_mask][:, [0, 2, 1]] if np.einsum('ij,ij->i', fn[moss_mask][:50], np.tile([0, -1, 0], (min(50, moss_mask.sum()), 1))).mean() < 0 else T[moss_mask]
    # cull triangles that are entirely hidden: inside the plaster, under the moss, below the floor, degenerate
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    def hidden(P):
        inplaster = (~inside_open(P[:, 0], P[:, 2], -0.004)) & (P[:, 1] > FRONT_Y + 0.002)
        undermoss = (P[:, 1] > moss_y(P[:, 0], P[:, 2]) + 0.004) & inside_open(P[:, 0], P[:, 2], -0.03)
        below = P[:, 2] < 0.0
        behind = P[:, 1] > NICHE_Y
        return inplaster | undermoss | below | behind
    plant = M == 2
    drop = plant & ((hidden(a) & hidden(b) & hidden(c)) | (area < 1e-9))
    STATS["culled_tris"] = int(drop.sum())
    T = T[~drop]; M = M[~drop]
    # keep the greenery inside the reveal: soft-compress anything that reaches past 12 cm behind the wall face
    Y0 = FRONT_Y + 0.12
    pm = np.zeros(len(V), bool); pm[T[M == 2].ravel()] = True
    over = pm & (V[:, 1] < Y0)
    V[over, 1] = Y0 - (Y0 - V[over, 1]) * 0.3
    STATS["compressed_verts"] = int(over.sum())
    # clamp the few leaf verts that dip below the floor
    V[:, 2] = np.maximum(V[:, 2], 0.0005)
    used = np.unique(T); remap = -np.ones(len(V), int); remap[used] = np.arange(len(used))
    V, C, UV = V[used], C[used], UV[used]; T = remap[T]
    me = bpy.data.meshes.new("greens")
    me.from_pydata(V.tolist(), [], T.tolist())
    uvl = me.uv_layers.new(name="UVMap")
    uvl.data.foreach_set("uv", UV[T.ravel()].astype(np.float32).ravel())
    ca = me.color_attributes.new("Color", 'BYTE_COLOR', 'POINT')
    rgba = np.concatenate([np.clip(C, 0, 1), np.ones((len(C), 1))], 1).astype(np.float32)
    ca.data.foreach_set("color", rgba.ravel())
    me.polygons.foreach_set("material_index", M.astype(np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(T), bool))
    for m in ("plaster_white", "moss", "fern"): me.materials.append(mats[m])
    me.validate(); me.update()
    ob = bpy.data.objects.new("greens", me); bpy.context.collection.objects.link(ob)
    return ob

def main():
    global MH, MT, MF
    bpy.ops.wm.read_factory_settings(use_empty=True)
    moss_n, pl_n, moss_c = make_textures()
    mats = make_materials(moss_n, pl_n, moss_c)
    wall = build_wall(mats)
    MH, MT, MF = moss_field()
    build_moss(ACC)
    place_plants()
    fill_gaps(np.random.default_rng(SEED + 20))
    greens = finalize_plants_and_moss(mats)
    for o in bpy.context.scene.objects: o.select_set(False)
    wall.select_set(True); greens.select_set(True); bpy.context.view_layer.objects.active = wall
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = PID; ob.data.name = PID
    # make sure the colour attribute is the active/render one
    ob.data.color_attributes.active_color = ob.data.color_attributes["Color"]
    ob.data.color_attributes.render_color_index = ob.data.color_attributes.find("Color")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    out = os.path.join(HERE, PID + ".glb")
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_apply=True,
                              export_vertex_color='MATERIAL', export_yup=True, export_image_format='JPEG')
    me = ob.data
    lo = np.min([v.co for v in me.vertices], axis=0) if False else None
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi)
    info = dict(id=PID, verts=len(me.vertices), tris=sum(len(p.vertices) - 2 for p in me.polygons),
                tris_per_slot={s: int((mi == k).sum()) for k, s in enumerate(("plaster_white", "moss", "fern"))},
                bbox_min=co.min(0).round(4).tolist(), bbox_max=co.max(0).round(4).tolist(),
                mb=round(os.path.getsize(out) / 1e6, 2), stats=STATS)
    print("BUILD_INFO", json.dumps(info))
    with open(os.path.join(HERE, "build_info.json"), "w") as f: json.dump(info, f, indent=1)

if __name__ == "__main__":
    main()
