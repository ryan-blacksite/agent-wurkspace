"""Tower exterior props for Kori's exterior concept (references/tower/kori-exterior.png): the tall palms that line the
plaza and the leafy plants in its black planters.

- SM_ext_palm   a 9 m royal-style palm: a slightly leaning ringed trunk swelling at the base, a green crown shaft and
                16 arching fronds with leaflets. Pivot at the base. Slots: bark, leaf.
- SM_ext_shrub  a 1 m clump of strap leaves (bird-of-paradise/cordyline style) for the planters. Pivot at the base.
                Slots: leaf.
The leaf slot needs a two-sided material in Unreal (tower_exterior.py makes one).

Units: metres, Unreal axes. Run:
    blender --background --factory-startup --python blender/bridget/tower_exterior_props.py -- <outdir>
Writes <outdir>/SM_ext_*.fbx and <outdir>/tower_exterior_props_preview.png.
"""
import math
import random
import sys

import bmesh
import bpy
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1].rstrip("/\\") + "/"
random.seed(7)


def mat(name, rgb, rough=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*rgb, 1)
    return m


def mesh_obj(name, bm, m):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def trunk(bm, height, r0, r1, lean):
    """A ringed trunk: rings of 16 verts every 12 cm, a base flare, a ridge every other ring."""
    n, seg = 16, int(height / 0.12)
    rings = []
    for i in range(seg + 1):
        t = i / seg
        z = height * t
        r = r1 + (r0 - r1) * (1 - t) ** 1.5 + 0.12 * max(0.0, 0.25 - t) ** 2 * 16
        r *= 1.06 if i % 2 else 1.0
        cx = lean * t * t
        rings.append([bm.verts.new((cx + r * math.cos(a), r * math.sin(a), z))
                      for a in (2 * math.pi * k / n for k in range(n))])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return Vector((lean, 0, height))


def frond(bm, base, yaw, rise, length, droop, width):
    """One arching frond: a spine curving up then down, with leaflets either side angled down and forward."""
    d = Vector((math.cos(yaw), math.sin(yaw), 0))
    side = Vector((-d.y, d.x, 0))
    steps = 22
    pts = []
    for i in range(steps + 1):
        t = i / steps
        pts.append(base + d * length * t + Vector((0, 0, rise * t - droop * t * t)))
    for i in range(steps):          # the rachis as a thin ribbon
        p, q = pts[i], pts[i + 1]
        w = 0.025 * (1 - i / steps) + 0.006
        bm.faces.new([bm.verts.new(p - side * w), bm.verts.new(q - side * w * 0.9),
                      bm.verts.new(q + side * w * 0.9), bm.verts.new(p + side * w)])
    for i in range(2, steps):
        t = i / steps
        p, q = pts[i], pts[i + 1]
        tang = (q - p).normalized()
        ll = width * math.sin(math.pi * min(1.0, t * 1.1)) + 0.08
        for s in (-1, 1):
            out = (side * s * 0.85 + tang * 0.35 + Vector((0, 0, -0.35))).normalized()
            tip = p + out * ll
            v0, v1 = bm.verts.new(p), bm.verts.new(p + tang * 0.07)
            v2 = bm.verts.new(tip + tang * 0.02)
            v3 = bm.verts.new(p + out * ll * 0.5 + tang * 0.06 + Vector((0, 0, 0.015)))
            bm.faces.new((v0, v3, v2))
            bm.faces.new((v3, v1, v2))


bpy.ops.wm.read_factory_settings(use_empty=True)
bark = mat("bark", (0.42, 0.40, 0.36), 0.9)
leaf = mat("leaf", (0.06, 0.16, 0.05), 0.55)
made = []


def export(name, objs):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = o.data.name = name
    uv = o.data.uv_layers.get("UVMap") or o.data.uv_layers.new(name="UVMap")
    for poly in o.data.polygons:
        for li in poly.loop_indices:
            co = o.data.vertices[o.data.loops[li].vertex_index].co
            uv.data[li].uv = (math.atan2(co.y, co.x) / math.pi, co.z)
    bpy.ops.export_scene.fbx(filepath=OUT + name + ".fbx", use_selection=True, apply_unit_scale=True,
                             mesh_smooth_type="FACE", use_tspace=True, add_leaf_bones=False, bake_anim=False)
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    print(f"PROP {name}: {len(o.data.polygons)} faces, slots {[m.name for m in o.data.materials]}, "
          f"x {min(v.x for v in bb):.2f}..{max(v.x for v in bb):.2f} y {min(v.y for v in bb):.2f}..{max(v.y for v in bb):.2f} "
          f"z {min(v.z for v in bb):.2f}..{max(v.z for v in bb):.2f}")
    made.append(o)
    return o


# ---- palm
bm = bmesh.new()
top = trunk(bm, 8.0, 0.26, 0.17, 0.35)
t = mesh_obj("trunk", bm, bark)
bm = bmesh.new()
# crown shaft: a smooth green column above the trunk
n = 16
rings = []
for i, (dz, r) in enumerate([(0.0, 0.19), (0.5, 0.2), (0.85, 0.15), (1.05, 0.06)]):
    rings.append([bm.verts.new(top + Vector((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), dz)))
                  for k in range(n)])
for a, b in zip(rings, rings[1:]):
    for k in range(n):
        bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
head = top + Vector((0, 0, 0.95))
for k in range(18):
    yaw = 2 * math.pi * k / 18 + random.uniform(-0.12, 0.12)
    up = k % 3 == 0
    frond(bm, head, yaw, rise=1.7 if up else 1.1, length=3.6 + random.uniform(-0.3, 0.3),
          droop=1.5 if up else 2.7, width=0.8)
c = mesh_obj("crown", bm, leaf)
export("SM_ext_palm", [t, c])

# ---- shrub: strap leaves fanning out of the soil
bm = bmesh.new()
for k in range(34):
    yaw = random.uniform(0, 2 * math.pi)
    tilt = random.uniform(0.15, 1.05)
    length = random.uniform(0.55, 1.0)
    d = Vector((math.cos(yaw) * math.sin(tilt), math.sin(yaw) * math.sin(tilt), math.cos(tilt)))
    side = Vector((-math.sin(yaw), math.cos(yaw), 0))
    prev = None
    for i in range(7):
        s = i / 6
        p = d * length * s + Vector((0, 0, -0.25 * length * s * s * math.sin(tilt)))
        w = 0.055 * math.sin(math.pi * min(0.98, s * 0.9 + 0.08))
        pair = (bm.verts.new(p - side * w), bm.verts.new(p + side * w))
        if prev:
            bm.faces.new((prev[0], pair[0], pair[1], prev[1]))
        prev = pair
export("SM_ext_shrub", [mesh_obj("shrub", bm, leaf)])

# ---- preview
for i, o in enumerate(made):
    o.location = (0, i * 5.0 - 2.5, 0)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
bpy.context.scene.collection.objects.link(cam)
cam.data.type = "ORTHO"
cam.data.ortho_scale = 12.0
cam.location = (14.0, 0.0, 5.0)
cam.rotation_euler = (math.radians(88), 0, math.radians(90))
bpy.context.scene.camera = cam
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "MATERIAL"
sc.render.resolution_x, sc.render.resolution_y = 1200, 1000
sc.render.filepath = OUT + "tower_exterior_props_preview.png"
bpy.ops.render.render(write_still=True)
print("PREVIEW written")
