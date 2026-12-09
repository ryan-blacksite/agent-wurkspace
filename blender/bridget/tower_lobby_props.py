"""Lobby props for Kori's lobby concept (references/tower/kori-lobby.png).

- SM_lobby_ring       the big thin ring pendant hung in front of the slat wall: 3.2 m across, a 6 x 4 cm brass band with
                      a lit strip on its underside. Pivot at the centre. Slots: brass, glow.
- SM_lobby_sign       WURKSPACE in brass letters (Copperplate Gothic Bold), 30 cm caps, 2.5 cm deep, standing up in
                      the x-z plane, faces -y. Pivot at the bottom centre. Slots: brass.
- SM_lobby_orchid     white phalaenopsis orchids in a round brass bowl for the desk, ~75 cm tall. Pivot at the base.
                      Slots: brass, leaf, stem, bloom.
- SM_lobby_sculpture  the brass figure-of-eight ribbon on the black plinth, 80 cm tall. Pivot at the base. Slots: brass.

Units: metres, Unreal axes. Run:
    blender --background --factory-startup --python blender/bridget/tower_lobby_props.py -- <outdir>
Writes <outdir>/SM_lobby_*.fbx and <outdir>/tower_lobby_props_preview.png.
"""
import math
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

OUT = sys.argv[sys.argv.index("--") + 1].rstrip("/\\") + "/"
FONT = "C:/Windows/Fonts/COPRGTB.TTF"
random.seed(12)
bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, rgb, rough=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*rgb, 1)
    return m


BRASS = mat("brass", (0.78, 0.58, 0.30), 0.3)
GLOW = mat("glow", (1.0, 0.85, 0.6), 0.5)
LEAF = mat("leaf", (0.10, 0.22, 0.08), 0.5)
STEM = mat("stem", (0.18, 0.22, 0.12), 0.6)
BLOOM = mat("bloom", (0.96, 0.95, 0.92), 0.6)
made = []


def obj(name, bm, mats):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    for m in mats:
        o.data.materials.append(m)
    return o


def export(name, objs, smooth=True):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.object
    o.name = o.data.name = name
    for p in o.data.polygons:
        p.use_smooth = smooth
    uv = o.data.uv_layers.get("UVMap") or o.data.uv_layers.new(name="UVMap")
    for poly in o.data.polygons:
        for li in poly.loop_indices:
            co = o.data.vertices[o.data.loops[li].vertex_index].co
            uv.data[li].uv = (co.x + co.y, co.z)
    bpy.ops.export_scene.fbx(filepath=OUT + name + ".fbx", use_selection=True, apply_unit_scale=True,
                             mesh_smooth_type="FACE", use_tspace=True, add_leaf_bones=False, bake_anim=False)
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    print(f"PROP {name}: {len(o.data.polygons)} faces, slots {[m.name for m in o.data.materials]}, "
          f"x {min(v.x for v in bb):.2f}..{max(v.x for v in bb):.2f} y {min(v.y for v in bb):.2f}..{max(v.y for v in bb):.2f} "
          f"z {min(v.z for v in bb):.2f}..{max(v.z for v in bb):.2f}")
    made.append(o)
    return o


# ---- ring pendant: a rectangular-section hoop; the underside is the lit strip
bm = bmesh.new()
R, W, H, N = 1.6, 0.06, 0.04, 160
sec = [(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)]   # (radial, z) corners
rings = []
for i in range(N):
    a = 2 * math.pi * i / N
    c, s = math.cos(a), math.sin(a)
    rings.append([bm.verts.new(((R + dr) * c, (R + dr) * s, dz)) for dr, dz in sec])
for i in range(N):
    p, q = rings[i], rings[(i + 1) % N]
    for k in range(4):
        f = bm.faces.new((p[k], q[k], q[(k + 1) % 4], p[(k + 1) % 4]))
        f.material_index = 1 if k == 0 else 0           # k 0 is the bottom face
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
export("SM_lobby_ring", [obj("ring", bm, [BRASS, GLOW])], smooth=False)

# ---- sign: extruded text standing up, facing -y
bpy.ops.object.text_add(location=(0, 0, 0))
t = bpy.context.object
t.data.body = "WURKSPACE"
t.data.font = bpy.data.fonts.load(FONT)
t.data.size = 0.42                  # caps ~30 cm in this face
t.data.extrude = 0.0125
t.data.space_character = 1.18
t.data.align_x = "CENTER"
t.data.resolution_u = 6
bpy.ops.object.convert(target="MESH")
t = bpy.context.object
t.rotation_euler = (math.radians(90), 0, 0)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
bb = [Vector(c) for c in t.bound_box]
zmin = min(v.z for v in bb)
ymin = min(v.y for v in bb)
t.data.transform(Matrix.Translation((0, -ymin, -zmin)))   # back face at y 0, bottom at z 0
t.data.materials.clear()
t.data.materials.append(BRASS)
export("SM_lobby_sign", [t], smooth=False)

# ---- orchid: brass bowl, strap leaves, arching stems with white blooms
parts = []
bm = bmesh.new()
n = 24
prof = [(0.0, 0.0), (0.09, 0.0), (0.13, 0.04), (0.15, 0.10), (0.14, 0.16), (0.12, 0.17), (0.0, 0.165)]
rr = [[bm.verts.new((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z)) for k in range(n)]
      for r, z in prof]
for a, b in zip(rr, rr[1:]):
    for k in range(n):
        bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
parts.append(obj("bowl", bm, [BRASS]))
bm = bmesh.new()
for k in range(6):                   # broad leaves lolling over the rim
    yaw = 2 * math.pi * k / 6 + random.uniform(-0.2, 0.2)
    d = Vector((math.cos(yaw), math.sin(yaw), 0))
    side = Vector((-d.y, d.x, 0))
    prev = None
    for i in range(8):
        s = i / 7
        p = Vector((0, 0, 0.17)) + d * 0.26 * s + Vector((0, 0, 0.05 * s - 0.09 * s * s))
        w = 0.045 * math.sin(math.pi * min(0.97, 0.1 + 0.9 * s))
        pair = (bm.verts.new(p - side * w), bm.verts.new(p + side * w))
        if prev:
            bm.faces.new((prev[0], pair[0], pair[1], prev[1]))
        prev = pair
parts.append(obj("leaves", bm, [LEAF]))
stems, blooms = bmesh.new(), bmesh.new()
for k in range(7):                   # stems rise, then arch out and down: a wide spray, as in the concept
    yaw = 2 * math.pi * k / 7 + random.uniform(-0.25, 0.25)
    d = Vector((math.cos(yaw), math.sin(yaw), 0))
    h = random.uniform(0.42, 0.56)
    reach = random.uniform(0.18, 0.28)
    pts = [Vector((0, 0, 0.16)) + d * (reach * t ** 1.8) + Vector((0, 0, h * math.sin(t * math.pi * 0.62)))
           for t in (i / 12 for i in range(13))]
    for p, q in zip(pts, pts[1:]):
        side = (q - p).cross(Vector((0, 0, 1))).normalized() * 0.004 if (q - p).cross(Vector((0, 0, 1))).length > 1e-6 else Vector((0.004, 0, 0))
        stems.faces.new([stems.verts.new(p - side), stems.verts.new(q - side), stems.verts.new(q + side), stems.verts.new(p + side)])
    for j in range(5, 13):           # blooms along the arch: five rounded petals each
        c = pts[j] + Vector((0, 0, -0.01))
        fwd = (d + Vector((0, 0, 0.15))).normalized()
        up = Vector((0, 0, 1))
        right = fwd.cross(up).normalized()
        up2 = right.cross(fwd).normalized()
        cv = blooms.verts.new(c + fwd * 0.004)
        ring = []
        for q in range(15):
            a = 2 * math.pi * q / 15
            r = 0.045 * (0.75 + 0.25 * math.cos(5 * a))
            ring.append(blooms.verts.new(c + (right * math.cos(a) + up2 * math.sin(a)) * r - fwd * 0.006 * math.cos(5 * a)))
        for q in range(15):
            blooms.faces.new((cv, ring[q], ring[(q + 1) % 15]))
parts.append(obj("stems", stems, [STEM]))
parts.append(obj("blooms", blooms, [BLOOM]))
export("SM_lobby_orchid", parts)

# ---- sculpture: a brass ribbon along a figure of eight (lemniscate of Gerono), standing up
bm = bmesh.new()
N, Wd, T = 220, 0.09, 0.012
prev = None
first = None
for i in range(N + 1):
    a = 2 * math.pi * i / N
    p = Vector((0.20 * math.sin(a) * math.cos(a) * 2, 0.0, 0.40 * (1 - math.cos(a))))
    p += Vector((0, 0.05 * math.sin(a), 0))                       # a slight twist out of plane
    a2 = 2 * math.pi * (i + 1) / N
    p2 = Vector((0.20 * math.sin(a2) * math.cos(a2) * 2, 0.05 * math.sin(a2), 0.40 * (1 - math.cos(a2))))
    tang = (p2 - p).normalized()
    twist = 0.6 * math.sin(a)
    width = Vector((math.sin(twist) * 0.3, math.cos(twist), 0)).normalized() * (Wd / 2)
    nrm = tang.cross(width).normalized() * (T / 2)
    quad = [bm.verts.new(p + width + nrm), bm.verts.new(p - width + nrm), bm.verts.new(p - width - nrm), bm.verts.new(p + width - nrm)]
    if prev:
        for k in range(4):
            bm.faces.new((prev[k], prev[(k + 1) % 4], quad[(k + 1) % 4], quad[k]))
    else:
        first = quad
    prev = quad
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
s = obj("sculpture", bm, [BRASS])
s.data.transform(Matrix.Translation((0, 0, Wd / 2)))
export("SM_lobby_sculpture", [s])

# ---- preview
xs = [-2.0, 0.0, 2.2, 3.4]
for o, x in zip(made, xs):
    o.location = (x, 0, 0.3 if o.name != "SM_lobby_ring" else 1.0)
made[0].scale = (0.4, 0.4, 0.4)
made[1].scale = (0.5, 0.5, 0.5)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
bpy.context.scene.collection.objects.link(cam)
cam.data.type = "ORTHO"
cam.data.ortho_scale = 6.5
cam.location = (0.8, -8.0, 1.6)
cam.rotation_euler = (math.radians(82), 0, 0)
bpy.context.scene.camera = cam
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "MATERIAL"
sc.render.resolution_x, sc.render.resolution_y = 1400, 700
sc.render.filepath = OUT + "tower_lobby_props_preview.png"
bpy.ops.render.render(write_still=True)
print("PREVIEW written")
