"""Shared helpers for the floor 8/9 reception pieces (job 77): preview materials, mesh building, UVs, bevels, export.

Run the build scripts with Blender-as-a-module (bpy 5.0):  <bpyenv>/bin/python build_<kind>.py
"""
import math
import os
import bpy  # noqa: F401  (must come before bmesh)
import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SLOTS = ('oak', 'oak_fluted', 'oak_dark', 'concrete', 'plaster_white', 'moss', 'fern', 'glass', 'black_metal',
         'stone', 'soil', 'led')


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


# ---------------------------------------------------------------- noise / textures (numpy, tileable)
def value_noise(n, cells, rng):
    """Tileable bilinear value noise, n x n, `cells` lattice cells across."""
    g = rng.random((cells, cells))
    t = np.arange(n) * cells / n
    i0 = np.floor(t).astype(int)
    f = t - i0
    f = f * f * (3 - 2 * f)
    i1 = (i0 + 1) % cells
    a = g[i0][:, i0]; b = g[i0][:, i1]; c = g[i1][:, i0]; d = g[i1][:, i1]
    fy = f[:, None]; fx = f[None, :]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(n, base_cells, octaves, rng, gain=0.5):
    out = np.zeros((n, n)); amp = 1.0; tot = 0.0; cells = base_cells
    for _ in range(octaves):
        out += amp * value_noise(n, cells, rng); tot += amp; amp *= gain; cells *= 2
    return out / tot


def stretched(n, cx, cy, rng):
    """Anisotropic tileable noise: cx cells across, cy cells along v (grain runs along v when cy << cx)."""
    g = rng.random((cy, cx))
    def axis(m, cells):
        t = np.arange(m) * cells / m; i0 = np.floor(t).astype(int); f = t - i0; f = f * f * (3 - 2 * f)
        return i0, (i0 + 1) % cells, f
    y0, y1, fy = axis(n, cy); x0, x1, fx = axis(n, cx)
    a = g[y0][:, x0]; b = g[y0][:, x1]; c = g[y1][:, x0]; d = g[y1][:, x1]
    fy = fy[:, None]; fx = fx[None, :]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def srgb_to_lin(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def make_image(name, rgb):
    """rgb: (h, w, 3) float in display (sRGB) space, row 0 = bottom. Packed into the .blend so the glb embeds it."""
    h, w, _ = rgb.shape
    img = bpy.data.images.new(name, w, h, alpha=False)
    px = np.concatenate([np.clip(rgb, 0, 1), np.ones((h, w, 1))], axis=2).astype(np.float32)
    img.pixels.foreach_set(px.ravel())
    img.file_format = 'JPEG'
    img.pack()
    return img


def wood_rgb(n, seed, light, dark, rings=70, warp=0.22):
    """Plain-sawn/quarter-sawn oak look: grain lines run along v (texture rows), n px covers 1 m."""
    rng = np.random.default_rng(seed)
    x = np.linspace(0, 1, n, endpoint=False)[None, :]
    w = stretched(n, 48, 3, rng) * warp + stretched(n, 12, 2, rng) * warp * 2
    lines = 0.5 + 0.5 * np.sin(2 * np.pi * (x * rings + w * 3))
    lines = lines ** 3
    fine = stretched(n, 300, 6, rng)
    pores = (stretched(n, 420, 40, rng) > 0.82).astype(float) * 0.5
    t = np.clip(0.30 * lines + 0.30 * fine + 0.22 * pores + 0.25 * fbm(n, 4, 3, rng), 0, 1)
    light = np.array(light); dark = np.array(dark)
    return light[None, None, :] * (1 - t[..., None]) + dark[None, None, :] * t[..., None]


def make_material(slot):
    """Believable preview material per slot (swapped for scanned materials in Unreal)."""
    m = bpy.data.materials.new(slot)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    # single-sided everywhere except the thin leaf sheets, so an inside-out face shows up as a hole in renders
    # (and in Unreal) instead of being hidden by a two-sided material
    m.use_backface_culling = slot != 'fern'

    def tex(img, link_to=('Base Color',)):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img
        for s in link_to:
            nt.links.new(t.outputs['Color'], bsdf.inputs[s])
        return t
    rng = np.random.default_rng(abs(hash(slot)) % 2 ** 31)
    if slot in ('oak', 'oak_fluted'):
        tex(make_image(slot + '_col', wood_rgb(512, 11 if slot == 'oak' else 12,
                                               (0.78, 0.66, 0.46), (0.62, 0.50, 0.32))))
        bsdf.inputs['Roughness'].default_value = 0.55
    elif slot == 'oak_dark':
        tex(make_image(slot + '_col', wood_rgb(512, 13, (0.30, 0.20, 0.13), (0.15, 0.09, 0.06))))
        bsdf.inputs['Roughness'].default_value = 0.42
    elif slot == 'stone':
        n = 256
        t = fbm(n, 6, 5, rng)
        speck = (fbm(n, 64, 2, rng) > 0.70) * 0.025
        base = 0.075 + 0.018 * (t - 0.5) + speck
        rgb = np.stack([base * 1.0, base * 1.0, base * 1.04], -1)
        tex(make_image('stone_col', rgb))
        bsdf.inputs['Roughness'].default_value = 0.38
    elif slot == 'plaster_white':
        n = 256
        t = fbm(n, 8, 5, rng)
        base = 0.90 + 0.025 * (t - 0.5)
        rgb = np.stack([base, base * 0.985, base * 0.96], -1)
        tex(make_image('plaster_col', rgb))
        bsdf.inputs['Roughness'].default_value = 0.88
    elif slot == 'black_metal':
        n = 256
        br = stretched(n, 256, 4, rng)
        base = 0.045 + 0.02 * br
        tex(make_image('black_metal_col', np.stack([base, base * 0.97, base * 0.93], -1)))
        bsdf.inputs['Metallic'].default_value = 0.85
        bsdf.inputs['Roughness'].default_value = 0.38
    elif slot == 'moss':
        n = 512  # covers 1 m
        a = fbm(n, 10, 6, rng); b = fbm(n, 60, 3, rng); c = fbm(n, 3, 3, rng)
        g1 = np.array([0.22, 0.33, 0.10]); g2 = np.array([0.12, 0.22, 0.07]); g3 = np.array([0.33, 0.40, 0.14])
        brown = np.array([0.20, 0.18, 0.09])
        t = np.clip(a * 1.2 - 0.1, 0, 1)[..., None]
        rgb = g2 * (1 - t) + g1 * t
        rgb = rgb * (0.75 + 0.5 * b[..., None])
        hi = np.clip((c - 0.55) * 4, 0, 1)[..., None]
        rgb = rgb * (1 - hi) + g3 * hi
        dry = np.clip((b - 0.72) * 6, 0, 1)[..., None] * 0.6
        rgb = rgb * (1 - dry) + brown * dry
        tex(make_image('moss_col', rgb))
        bsdf.inputs['Roughness'].default_value = 0.92
    elif slot == 'fern':
        # 1 m x 1 m texture (512 px): four 0.25 m wide bands of green families along U. Each plant offsets its leaf
        # UVs (real-world scale, leaf width < 0.12 m) into one band, so kinds and individuals vary in green.
        n = 512
        a = fbm(n, 6, 4, rng); f = fbm(n, 90, 2, rng)
        fams = [((0.15, 0.31, 0.08), (0.37, 0.51, 0.14)),   # band 0: fresh green (Boston fern)
                ((0.29, 0.47, 0.12), (0.44, 0.60, 0.18)),   # band 1: bright apple green (bird's nest fern)
                ((0.06, 0.19, 0.07), (0.13, 0.29, 0.10)),   # band 2: deep green (heart-leaf vine)
                ((0.11, 0.26, 0.10), (0.22, 0.38, 0.14))]   # band 3: mid/dark blue-green (creeping fig, some ferns)
        rgb = np.zeros((n, n, 3))
        for k, (lo, hi) in enumerate(fams):
            cols = slice(k * n // 4, (k + 1) * n // 4)
            t = a[:, cols][..., None]
            rgb[:, cols] = np.array(lo) * (1 - t) + np.array(hi) * t
        rgb *= (0.88 + 0.24 * f[..., None])
        tex(make_image('fern_col', rgb))
        bsdf.inputs['Roughness'].default_value = 0.62
        bsdf.inputs['Specular IOR Level'].default_value = 0.3
    elif slot == 'led':
        # V in [0,0.5) warm cream (letters "urkit"), V in [0.5,1) Wurkit amber (the W mark); uniform along U
        h, w = 64, 8
        rgb = np.zeros((h, w, 3))
        rgb[:h // 2] = np.array([0.953, 0.914, 0.855])
        rgb[h // 2:] = np.array([0.92, 0.47, 0.16])
        t = tex(make_image('led_col', rgb), ('Base Color', 'Emission Color'))
        t.interpolation = 'Closest'
        bsdf.inputs["Emission Strength"].default_value = 1.3
        bsdf.inputs['Roughness'].default_value = 0.6
    else:
        bsdf.inputs['Base Color'].default_value = (0.5, 0.5, 0.5, 1)
    return m


# ---------------------------------------------------------------- mesh building
class MeshBuilder:
    """Accumulates verts/faces/uvs/material slot per face, then makes one object."""

    def __init__(self):
        self.v = []; self.f = []; self.uv = []; self.mat = []; self.smooth = []

    def add(self, verts, faces, slot, uvs=None, smooth=False):
        """verts: (N,3); faces: list of index tuples (local); uvs: per-face-corner list matching faces, or None
        (box projection later)."""
        base = len(self.v)
        self.v.extend([tuple(map(float, p)) for p in verts])
        for k, fc in enumerate(faces):
            self.f.append(tuple(base + i for i in fc))
            self.mat.append(slot)
            self.smooth.append(smooth)
            self.uv.append(None if uvs is None else uvs[k])
        return base

    def build(self, name, box_uv_scale=1.0):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        me.update()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        slots = []
        for s in self.mat:
            if s not in slots:
                slots.append(s)
        for s in slots:
            me.materials.append(get_mat(s))
        idx = {s: i for i, s in enumerate(slots)}
        me.polygons.foreach_set('material_index', [idx[s] for s in self.mat])
        me.polygons.foreach_set('use_smooth', self.smooth)
        uvl = me.uv_layers.new(name='UVMap')
        verts = np.array(self.v)
        for p, fuv in zip(me.polygons, self.uv):
            if fuv is not None:
                for li, uv in zip(p.loop_indices, fuv):
                    uvl.data[li].uv = uv
            else:
                for li in p.loop_indices:
                    uvl.data[li].uv = box_uv(verts[me.loops[li].vertex_index], p.normal, box_uv_scale)
        me.update()
        return ob


_MATS = {}


def get_mat(slot):
    assert slot in SLOTS, slot
    if slot not in _MATS or _MATS[slot].name not in bpy.data.materials:
        _MATS[slot] = make_material(slot)
    return _MATS[slot]


def box_uv(p, n, s=1.0):
    ax = int(np.argmax(np.abs(n)))
    if ax == 0:
        return (p[1] * s * (1 if n[0] > 0 else -1) * -1, p[2] * s)
    if ax == 1:
        return (p[0] * s * (1 if n[1] < 0 else -1), p[2] * s)
    return (p[0] * s, p[1] * s * (1 if n[2] > 0 else -1))


def box_uv_object(ob, scale=1.0, only_slots=None):
    """Re-project UVs for faces (optionally of given slots) with per-face planar box mapping in metres."""
    me = ob.data
    uvl = me.uv_layers.active or me.uv_layers.new(name='UVMap')
    names = [m.name.split('.')[0] for m in me.materials]
    for p in me.polygons:
        if only_slots and names[p.material_index] not in only_slots:
            continue
        n = np.array(p.normal)
        for li in p.loop_indices:
            co = np.array(me.vertices[me.loops[li].vertex_index].co)
            uvl.data[li].uv = box_uv(co, n, scale)


def box(mb, x0, x1, y0, y1, z0, z1, slot, xform=None):
    """Axis-aligned box (optionally transformed by a function p->p) into the builder, box-mapped UVs."""
    P = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
                  [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], float)
    if xform is not None:
        P = np.array([xform(p) for p in P])
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    if signed_volume(P, F) < 0:          # mirrored input range or xform: keep the normals pointing out
        F = [f[::-1] for f in F]
    return mb.add(P, F, slot)


def signed_volume(P, F):
    P = np.asarray(P, float); c = P.mean(0); v = 0.0
    for f in F:
        for k in range(1, len(f) - 1):
            v += np.dot(P[f[0]] - c, np.cross(P[f[k]] - c, P[f[k + 1]] - c)) / 6.0
    return v


def bevel(ob, width, segments=2, angle_deg=30, clamp=True, harden=True):
    mod = ob.modifiers.new('bev', 'BEVEL')
    mod.width = width; mod.segments = segments; mod.limit_method = 'ANGLE'
    mod.angle_limit = math.radians(angle_deg); mod.use_clamp_overlap = clamp
    mod.harden_normals = harden
    mod.miter_outer = 'MITER_ARC'
    apply_mods(ob)
    clean(ob)


def clean(ob, dist=1e-6):
    """Merge coincident vertices and dissolve zero-area faces / zero-length edges."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bmesh.ops.dissolve_degenerate(bm, dist=dist, edges=bm.edges)
    bad = [f for f in bm.faces if f.calc_area() < 1e-10]
    if bad:
        bmesh.ops.delete(bm, geom=bad, context='FACES')
    bm.to_mesh(ob.data); bm.free()


def apply_mods(ob):
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    for m in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def sharp_by_angle(ob, deg=35):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    lim = math.radians(deg)
    for e in bm.edges:
        if len(e.link_faces) == 2:
            e.smooth = e.calc_face_angle(0) < lim
        else:
            e.smooth = True
    bm.to_mesh(ob.data); bm.free()


def weld(ob, dist=1e-5):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bm.to_mesh(ob.data); bm.free()


def recalc_normals(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free()


def join(objs, name):
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name; ob.data.name = name
    return ob


def merge_slots(ob):
    """After joining, objects may carry duplicate material entries; collapse to one slot per name."""
    me = ob.data
    names = [m.name for m in me.materials]
    uniq = []
    for n in names:
        if n not in uniq:
            uniq.append(n)
    if len(uniq) == len(names):
        return
    remap = [uniq.index(n) for n in names]
    mi = np.zeros(len(me.polygons), int); me.polygons.foreach_get('material_index', mi)
    mi = np.array(remap)[mi]
    mats = [bpy.data.materials[n] for n in uniq]
    me.materials.clear()
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set('material_index', mi.tolist())
    me.update()


def export_glb(ob, path):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True,
                              export_yup=True, export_image_format='JPEG', export_jpeg_quality=88,
                              export_materials='EXPORT', export_normals=True, export_texcoords=True,
                              export_attributes=False)
    print('exported', path, os.path.getsize(path) // 1024, 'KB', 'tris',
          sum(len(p.vertices) - 2 for p in ob.data.polygons))


def bounds(ob):
    co = np.zeros(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    return co.min(0), co.max(0)
