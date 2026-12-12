"""Shared helpers for the floors 8/9 custom kit pieces (stage, planter, cove).
Blender 5 as a Python module. Model Z-up in metres; the glTF exporter converts to Y-up.
Everything here builds meshes from explicit data so UVs are exact (1 UV unit = 1 m)."""
import math, os, random
import numpy as np
import bpy, bmesh
from mathutils import Vector

# ---------------------------------------------------------------- scene / export
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images):
        for x in list(coll):
            coll.remove(x)


def export_glb(obj, path):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True,
                              export_yup=True, export_image_format="AUTO", export_materials="EXPORT",
                              export_texcoords=True, export_normals=True, export_extras=False)
    return os.path.getsize(path)


# ---------------------------------------------------------------- mesh builder
class MeshData:
    """Accumulates polygons with per-corner UVs and a material index."""
    def __init__(self):
        self.verts, self.faces, self.uvs, self.mats, self.nrms = [], [], [], [], []

    def add_vert(self, co):
        self.verts.append(tuple(co)); return len(self.verts) - 1

    def add_face(self, idx, uv, mat, nrm=None):
        if len(set(idx)) < 3:
            return
        self.faces.append(list(idx)); self.uvs.append([tuple(u) for u in uv]); self.mats.append(mat)
        self.nrms.append([tuple(n) for n in nrm] if nrm is not None else None)

    def extend(self, other):
        off = len(self.verts)
        self.verts += other.verts
        self.faces += [[i + off for i in f] for f in other.faces]
        self.uvs += other.uvs; self.mats += other.mats; self.nrms += other.nrms

    def transformed(self, fn):
        o = MeshData(); o.verts = [tuple(fn(Vector(v))) for v in self.verts]
        o.faces, o.uvs, o.mats, o.nrms = self.faces, self.uvs, self.mats, [None] * len(self.faces)
        return o


def build_object(name, md, materials, sharp_deg=40.0, merge=0.0, recalc=False, smooth=True, degen=0.0):
    """materials: list of bpy materials, md.mats indexes into it."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bv = [bm.verts.new(v) for v in md.verts]
    bm.verts.ensure_lookup_table()
    uvl = bm.loops.layers.uv.new("UVMap")
    use_cn = any(n is not None for n in md.nrms)
    cnl = bm.loops.layers.float_vector.new("cn") if use_cn else None
    for f, uv, m, nr in zip(md.faces, md.uvs, md.mats, md.nrms):
        try:
            face = bm.faces.new([bv[i] for i in f])
        except ValueError:
            continue
        face.material_index = m
        for k, (loop, u) in enumerate(zip(face.loops, uv)):
            loop[uvl].uv = u
            if use_cn:
                loop[cnl] = nr[k] if nr is not None else (0.0, 0.0, 0.0)
    if merge > 0:
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=merge)
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if degen > 0:   # collapse sub-millimetre slivers left by clipping
        bmesh.ops.dissolve_degenerate(bm, dist=degen, edges=bm.edges[:])
    # triangulate ngons (concave caps) robustly
    ngons = [f for f in bm.faces if len(f.verts) > 4]
    if ngons:
        bmesh.ops.triangulate(bm, faces=ngons, quad_method="BEAUTY", ngon_method="EAR_CLIP")
    for f in bm.faces:
        f.smooth = smooth
    lim = math.radians(sharp_deg)
    for e in bm.edges:
        if len(e.link_faces) == 2:
            a, b = e.link_faces
            if a.normal.angle(b.normal, 0) > lim or a.material_index != b.material_index:
                e.smooth = False
        else:
            e.smooth = False
    bm.to_mesh(me); bm.free()
    if use_cn:
        att = me.attributes["cn"]
        cn = [tuple(d.vector) for d in att.data]
        me.normals_split_custom_set(cn)
        me.attributes.remove(me.attributes["cn"])
    for m in materials:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


# ---------------------------------------------------------------- 2D geometry
def fillet(points, radii, closed=True, seg_len=0.004, min_seg=3, max_seg=24):
    """Round the corners of a 2D polyline. radii: per-vertex radius (0 = keep sharp)."""
    n = len(points); out = []
    P = [np.array(p, float) for p in points]
    for i in range(n):
        r = radii[i]
        if not closed and (i == 0 or i == n - 1) or r <= 0:
            out.append(tuple(P[i])); continue
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        u = a - b; v = c - b
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        u /= lu; v /= lv
        ang = math.acos(max(-1, min(1, float(u @ v))))
        if ang > math.pi - 1e-4:
            out.append(tuple(b)); continue
        t = r / math.tan(ang / 2)
        t = min(t, lu * 0.49, lv * 0.49); r = t * math.tan(ang / 2)
        p1 = b + u * t; p2 = b + v * t
        bis = (u + v); bis /= np.linalg.norm(bis)
        ctr = b + bis * (r / math.sin(ang / 2))
        a1 = math.atan2(*(p1 - ctr)[::-1]); a2 = math.atan2(*(p2 - ctr)[::-1])
        da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        segs = int(max(min_seg, min(max_seg, abs(da) * r / seg_len)))
        for k in range(segs + 1):
            aa = a1 + da * k / segs
            out.append((ctr[0] + r * math.cos(aa), ctr[1] + r * math.sin(aa)))
    return out


def path_frames(pts, closed):
    """For a 2D polyline return (points, miter vectors, cumulative length). Miter m satisfies
    p + n*m = point offset by n along the outward normal (outward = right of travel for CCW)."""
    P = np.array(pts, float); n = len(P)
    T = []
    for i in range(n - 1 + (1 if closed else 0)):
        d = P[(i + 1) % n] - P[i]; T.append(d / np.linalg.norm(d))
    M = []
    for i in range(n):
        if closed:
            t0, t1 = T[i - 1], T[i % len(T)]
        else:
            t0 = T[max(0, i - 1)]; t1 = T[min(i, len(T) - 1)]
        n0 = np.array([t0[1], -t0[0]]); n1 = np.array([t1[1], -t1[0]])
        m = n0 + n1; m = m / (1 + float(n0 @ n1))
        M.append(m)
    L = [0.0]
    for i in range(1, n):
        L.append(L[-1] + float(np.linalg.norm(P[i] - P[i - 1])))
    return P, np.array(M), L


def sweep(md, path, closed_path, profile, mat, closed_profile=True, caps=False, u0=0.0, v0=0.0, miters=None):
    """Sweep a 2D profile [(n, z), ...] along a 2D path. n = offset along the path's outward normal.
    UV: u = length along each profile point's own offset line, v = length around the profile."""
    P, M, _ = path_frames(path, closed_path)
    if miters is not None:  # exact normals (arcs): keeps end planes exactly radial
        M = np.array(miters, float)
    prof = list(profile)
    if closed_profile:
        prof_loop = prof + [prof[0]]
    else:
        prof_loop = prof
    np_ = len(prof_loop); npth = len(P)
    # profile lengths
    V = [v0]
    for j in range(1, np_):
        V.append(V[-1] + math.dist(prof_loop[j], prof_loop[j - 1]))
    idx = [[None] * np_ for _ in range(npth)]
    U = [[0.0] * np_ for _ in range(npth)]
    for j, (nn, z) in enumerate(prof_loop):
        acc = u0; prev = None
        for i in range(npth):
            p = P[i] + nn * M[i]
            if prev is not None:
                acc += float(np.linalg.norm(p - prev))
            prev = p; U[i][j] = acc
            if closed_profile and j == np_ - 1:
                idx[i][j] = idx[i][0]
            else:
                idx[i][j] = md.add_vert((p[0], p[1], z))
    # analytic per-corner normals: profile normal rotated into the path frame; split at sharp profile corners
    segn = []
    for j in range(np_ - 1):
        dn = prof_loop[j + 1][0] - prof_loop[j][0]; dz = prof_loop[j + 1][1] - prof_loop[j][1]
        l = math.hypot(dn, dz) or 1.0
        segn.append((dz / l, -dn / l))   # outward for a CCW profile
    def cnorm(j, seg):
        a = segn[seg]
        prev = seg - 1 if seg == j else seg + 1   # the other segment touching profile point j
        if closed_profile:
            prev %= (np_ - 1)
        if 0 <= prev < len(segn):
            b = segn[prev]
            if a[0] * b[0] + a[1] * b[1] > math.cos(math.radians(40)):
                v = (a[0] + b[0], a[1] + b[1]); l = math.hypot(*v); return (v[0] / l, v[1] / l)
        return a
    Mu = [m / (np.linalg.norm(m) or 1.0) for m in M]
    def n3(i, nn):
        return (nn[0] * Mu[i][0], nn[0] * Mu[i][1], nn[1])
    rng = range(npth) if closed_path else range(npth - 1)
    for i in rng:
        i2 = (i + 1) % npth
        last_u = None
        for j in range(np_ - 1):
            ua, ub = U[i][j], U[i][j + 1]
            ua2, ub2 = U[i2][j], U[i2][j + 1]
            if closed_path and i2 == 0:  # wrap: continue u past the end
                seglen_a = float(np.linalg.norm((P[0] + prof_loop[j][0] * M[0]) - (P[i] + prof_loop[j][0] * M[i])))
                seglen_b = float(np.linalg.norm((P[0] + prof_loop[j + 1][0] * M[0]) - (P[i] + prof_loop[j + 1][0] * M[i])))
                ua2, ub2 = ua + seglen_a, ub + seglen_b
            na, nb = cnorm(j, j), cnorm(j + 1, j)
            md.add_face([idx[i][j], idx[i2][j], idx[i2][j + 1], idx[i][j + 1]],
                        [(ua, V[j]), (ua2, V[j]), (ub2, V[j + 1]), (ub, V[j + 1])], mat,
                        [n3(i, na), n3(i2, na), n3(i2, nb), n3(i, nb)])
    if caps and not closed_path and closed_profile:
        for i, flip in ((0, False), (npth - 1, True)):
            ring = [idx[i][j] for j in range(np_ - 1)]
            p2 = [(prof_loop[j][0], prof_loop[j][1]) for j in range(np_ - 1)]
            Pn = P[(i + 1) % npth] - P[i] if i < npth - 1 else P[i] - P[i - 1]
            tdir = Pn / np.linalg.norm(Pn); cn = tuple(-tdir) + (0.0,) if not flip else tuple(tdir) + (0.0,)
            cn = (cn[0], cn[1], 0.0)
            for t in ear_clip(p2):
                t = t[::-1] if flip else t
                md.add_face([ring[q] for q in t], [p2[q] for q in t], mat, [cn, cn, cn])
    return idx


def sub_path(pts, s0, s1):
    """Part of an open/closed polyline between arc lengths s0 < s1 (s may run past the end of a closed
    loop: pass pts with the first point appended)."""
    P = np.array(pts, float); L = [0.0]
    for i in range(1, len(P)):
        L.append(L[-1] + float(np.linalg.norm(P[i] - P[i - 1])))
    def at(s):
        for i in range(1, len(P)):
            if L[i] >= s:
                t = (s - L[i - 1]) / max(L[i] - L[i - 1], 1e-12); return tuple(P[i - 1] + (P[i] - P[i - 1]) * t), i
        return tuple(P[-1]), len(P)
    a, ia = at(s0); b, ib = at(s1)
    out = [a] + [tuple(P[i]) for i in range(ia, ib) if L[i] > s0 + 1e-6 and L[i] < s1 - 1e-6] + [b]
    return out, L[-1]


def ear_clip(poly):
    """Triangulate a simple 2D polygon (either winding). Returns index triples in the polygon's winding."""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    sgn = 1.0 if area > 0 else -1.0
    idx = list(range(n)); tris = []
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    guard = 0
    while len(idx) > 3 and guard < 10 * n * n:
        guard += 1
        m = len(idx); found = False
        for k in range(m):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % m]
            a, b, c = poly[i0], poly[i1], poly[i2]
            if cross(a, b, c) * sgn <= 1e-12:
                continue
            ok = True
            for j in idx:
                if j in (i0, i1, i2): continue
                p = poly[j]
                if (cross(a, b, p) * sgn >= 0 and cross(b, c, p) * sgn >= 0 and cross(c, a, p) * sgn >= 0):
                    ok = False; break
            if ok:
                tris.append((i0, i1, i2)); idx.pop(k); found = True; break
        if not found:   # degenerate remainder: drop a collinear vertex
            idx.pop(0)
    if len(idx) == 3:
        tris.append(tuple(idx))
    return tris


def arc_pts(cx, cy, r, a0, a1, step=0.01, min_n=4):
    n = max(min_n, int(abs(a1 - a0) * r / step))
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def poly_offset_convex(poly, d):
    """Inset (d>0) a convex CCW polygon by d using miters."""
    P, M, _ = path_frames(poly, True)
    out = []
    for i in range(len(P)):
        m = M[i]; l = float(np.linalg.norm(m))
        if l > 2.5:  # clamp very acute tips (scribed wedge ends)
            m = m * (2.5 / l)
        out.append(tuple(P[i] - d * m))
    return out


def clip_convex(poly, a, b, c):
    """Sutherland-Hodgman: keep points with a*x + b*y <= c."""
    out = []; n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        fp = a * p[0] + b * p[1] - c; fq = a * q[0] + b * q[1] - c
        if fp <= 0:
            out.append(p)
        if fp * fq < 0:
            t = fp / (fp - fq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def soft_prism(md, poly, z0, z1, mat, bev=0.0015, uv_off=(0, 0), uv_rot=0.0, bottom=False):
    """Extrude a convex CCW polygon from z0 to z1 with a small rounded top edge (2 steps).
    Top UV: planar x,y rotated by uv_rot and offset; side UV: perimeter length, z."""
    rings = [(poly_offset_convex(poly, bev), z1),
             (poly_offset_convex(poly, bev * 0.29), z1 - bev * 0.29),
             (list(poly), z1 - bev),
             (list(poly), z0)]
    cr, sr = math.cos(uv_rot), math.sin(uv_rot)
    def tuv(x, y):
        return (x * cr + y * sr + uv_off[0], -x * sr + y * cr + uv_off[1])
    ids = [[md.add_vert((x, y, z)) for (x, y) in r] for r, z in rings]
    n = len(poly)
    md.add_face(ids[0], [tuv(*rings[0][0][k]) for k in range(n)], mat)
    per = [0.0]
    for k in range(1, n + 1):
        per.append(per[-1] + math.dist(poly[k % n], poly[k - 1]))
    zs = [z for _, z in rings]
    for r in range(3):
        for k in range(n):
            k2 = (k + 1) % n
            va, vb = zs[r] + uv_off[1], zs[r + 1] + uv_off[1]
            ua, ub = per[k] + uv_off[0], per[k + 1] + uv_off[0]
            md.add_face([ids[r][k], ids[r + 1][k], ids[r + 1][k2], ids[r][k2]],
                        [(ua, -va), (ua, -vb), (ub, -vb), (ub, -va)], mat)
    if bottom:
        md.add_face(ids[3][::-1], [tuv(*poly[k]) for k in range(n)][::-1], mat)


# ---------------------------------------------------------------- textures
def periodic_noise(h, w, fu, fv, seed, power=2.0):
    """Seamless anisotropic noise via spectral filtering. fu/fv: feature frequency (cycles per tile)
    along u (width) and v (height). Returns array (h, w) normalised to 0..1."""
    rng = np.random.default_rng(seed)
    wn = rng.standard_normal((h, w))
    F = np.fft.fft2(wn)
    ky = np.fft.fftfreq(h)[:, None] * h; kx = np.fft.fftfreq(w)[None, :] * w
    r = np.sqrt((kx / max(fu, 1e-3)) ** 2 + (ky / max(fv, 1e-3)) ** 2)
    filt = 1.0 / (1.0 + r ** power)
    filt[0, 0] = 0
    out = np.real(np.fft.ifft2(F * filt))
    out -= out.min(); out /= max(out.max(), 1e-9)
    return out


def to_image(name, arr, colorspace="sRGB"):
    """arr: (h, w, 3|4) float 0..1, row 0 = bottom (Blender convention)."""
    h, w = arr.shape[:2]
    if arr.shape[2] == 3:
        arr = np.concatenate([arr, np.ones((h, w, 1))], axis=2)
    img = bpy.data.images.new(name, w, h, alpha=False)
    img.colorspace_settings.name = colorspace
    img.pixels.foreach_set(np.clip(arr, 0, 1).astype(np.float32).ravel())
    img.file_format = "PNG"
    img.pack()
    return img


def height_to_normal(hgt, strength):
    gy, gx = np.gradient(hgt)
    # wrap-aware gradient
    gx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * 0.5
    gy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * 0.5
    nx = -gx * strength; ny = -gy * strength; nz = np.ones_like(hgt)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / l * 0.5 + 0.5, ny / l * 0.5 + 0.5, nz / l * 0.5 + 0.5], axis=2)


def oak_maps(size=1024, seed=7, tone=(0.79, 0.60, 0.40)):
    """Light white-oak boards, grain along U, 1 m tile: long gently drifting grain lines, soft late-wood
    bands, fine elongated pores, faint ray flecks, slow tone drift."""
    h = w = size
    warp = periodic_noise(h, w, 0.8, 3.0, seed) - 0.5          # slow drift of the lines
    warp2 = periodic_noise(h, w, 2.5, 14.0, seed + 1) - 0.5    # small wiggle
    vv = np.linspace(0, 1, h, endpoint=False)[:, None] * np.ones((1, w))
    phase = vv * 30 + warp * 1.6 + warp2 * 0.2
    s = 0.5 + 0.5 * np.sin(2 * np.pi * phase)
    band = s ** 3.0                                            # soft late-wood band
    line = s ** 22                                             # crisp grain line at the band edge
    streak = periodic_noise(h, w, 1.5, 70.0, seed + 2)         # long thin colour streaks along u
    pores = periodic_noise(h, w, 120.0, 520.0, seed + 3, power=3)
    pores = np.clip((pores - 0.66) / 0.16, 0, 1)
    rays = periodic_noise(h, w, 50.0, 300.0, seed + 4, power=3)
    rays = np.clip((rays - 0.74) / 0.12, 0, 1)
    tonev = periodic_noise(h, w, 0.7, 1.6, seed + 5)
    base = np.array(tone)[None, None, :]
    lum = (1.0 - 0.04 * band - 0.04 * line - 0.12 * (streak - 0.5) - 0.07 * pores + 0.05 * rays
           + 0.14 * (tonev - 0.5))
    col = base * lum[..., None]
    warm = np.array([0.98, 0.94, 0.86])[None, None, :]       # late wood a touch browner
    col = col * (1 - 0.3 * band[..., None]) + col * warm * 0.3 * band[..., None]
    rough = 0.50 + 0.08 * band + 0.10 * pores - 0.04 * rays
    hgt = -0.5 * pores - 0.15 * line + 0.05 * streak
    nrm = height_to_normal(hgt, 1.4)
    return col, np.repeat(rough[..., None], 3, 2), nrm


def soil_maps(size=512, seed=11):
    h = w = size
    a = periodic_noise(h, w, 4, 4, seed)
    b = periodic_noise(h, w, 40, 40, seed + 1, power=3)
    c = periodic_noise(h, w, 120, 120, seed + 2, power=3)
    bits = np.clip((c - 0.72) / 0.1, 0, 1)            # light grit / perlite bits
    bark = np.clip((b - 0.66) / 0.12, 0, 1)           # bark fines (reddish)
    base = np.array([0.135, 0.09, 0.057])
    col = base[None, None, :] * (0.75 + 0.5 * a[..., None]) * (0.8 + 0.4 * b[..., None])
    col = col * (1 - bark[..., None] * 0.4) + np.array([0.33, 0.19, 0.10]) * bark[..., None] * 0.4
    col = col * (1 - bits[..., None]) + np.array([0.55, 0.50, 0.44]) * bits[..., None]
    rough = 0.85 + 0.1 * (1 - a) - 0.2 * bits
    hgt = 0.6 * b + 0.4 * c + 0.5 * bits
    return col, np.repeat(rough[..., None], 3, 2), height_to_normal(hgt, 3.0)


def leaf_maps(size=512, seed=21):
    """Four bands across U (each 0.25 m): deep green, fresh green, yellow-green, blue-green.
    Leaves map their width across U inside one band and their length along V."""
    h = w = size
    n1 = periodic_noise(h, w, 8, 8, seed)
    n2 = periodic_noise(h, w, 60, 60, seed + 1, power=3)
    bands = [np.array(c) for c in ((0.085, 0.185, 0.055), (0.165, 0.305, 0.080),
                                   (0.255, 0.355, 0.100), (0.105, 0.215, 0.125))]
    col = np.zeros((h, w, 3))
    u = np.arange(w) / w
    for k, c in enumerate(bands):
        m = (u >= k * 0.25) & (u < (k + 1) * 0.25)
        col[:, m, :] = c
    col *= (0.75 + 0.5 * n1[..., None]) * (0.92 + 0.16 * n2[..., None])
    rough = 0.58 + 0.15 * n1
    return col, np.repeat(rough[..., None], 3, 2), height_to_normal(n2 * 0.5, 1.0)


def plaster_maps(size=512, seed=31):
    h = w = size
    a = periodic_noise(h, w, 3, 3, seed); b = periodic_noise(h, w, 80, 80, seed + 1, power=3)
    col = np.array([0.88, 0.865, 0.835])[None, None, :] * (0.975 + 0.04 * a[..., None] + 0.015 * b[..., None])
    rough = 0.82 + 0.08 * b
    return col, np.repeat(rough[..., None], 3, 2), height_to_normal(b * 0.4 + a * 0.2, 0.8)


# ---------------------------------------------------------------- materials
def _pbr(name, col_img=None, rough_img=None, nrm_img=None, base=(0.8, 0.8, 0.8), rough=0.5, metal=0.0,
         normal_strength=1.0, double=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*base, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if col_img:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = col_img
        nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
    if rough_img:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = rough_img
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(t.outputs["Color"], sep.inputs[0])
        nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"])
    if nrm_img:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = nrm_img
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = normal_strength
        nt.links.new(t.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    m.use_backface_culling = not double
    return m


def mat_oak(seed=7, size=1024):
    c, r, n = oak_maps(size, seed)
    return _pbr("oak", to_image("oak_basecolor", c), to_image("oak_rough", r, "Non-Color"),
                to_image("oak_normal", n, "Non-Color"), normal_strength=0.6)


def mat_soil():
    c, r, n = soil_maps()
    return _pbr("soil", to_image("soil_basecolor", c), to_image("soil_rough", r, "Non-Color"),
                to_image("soil_normal", n, "Non-Color"))


def mat_fern():
    c, r, n = leaf_maps()
    return _pbr("fern", to_image("fern_basecolor", c), to_image("fern_rough", r, "Non-Color"),
                to_image("fern_normal", n, "Non-Color"), double=True, normal_strength=0.4)


def mat_plaster():
    c, r, n = plaster_maps()
    return _pbr("plaster_white", to_image("plaster_basecolor", c), to_image("plaster_rough", r, "Non-Color"),
                to_image("plaster_normal", n, "Non-Color"), normal_strength=0.3)


def mat_black_metal():
    h = w = 256
    s = periodic_noise(h, w, 1.0, 120.0, 41, power=3)  # brushed along u
    rough = 0.38 + 0.18 * s
    return _pbr("black_metal", None, to_image("black_metal_rough", np.repeat(rough[..., None], 3, 2), "Non-Color"),
                None, base=(0.025, 0.025, 0.027), metal=0.85)


def mat_led(strength=6.0, color=(1.0, 0.72, 0.42)):
    m = bpy.data.materials.new("led"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (1.0, 0.93, 0.82, 1)
    b.inputs["Roughness"].default_value = 0.3
    b.inputs["Emission Color"].default_value = (*color, 1)
    b.inputs["Emission Strength"].default_value = strength
    m.use_backface_culling = True
    return m
