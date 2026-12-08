"""The elevator front wall with its door opening, so the car behind it can be ridden (Ryan, Dec 8: "Yes. And make the
back wall glass to see out as you go up!!!").

The "elevator" actor in Unreal is the engine cube scaled to 335 x 25 x 320 cm (x -1060..-725, y -1147.5..-1122.5,
z 0..320): a solid slab of stone with the steel landing doors standing in front of it. It is a contract actor (the app
finds it by its "elevator" tag), so it keeps its label, tag, place and bounds. Only its mesh changes, to this wall with
an opening behind the doors: 145 cm wide (Unreal x -965..-820, the two door leaves) and 238 cm tall (the doors' height).

Axes: the FBX export keeps Blender +X as Unreal +X, and Blender -Y becomes Unreal +Y (the wall is symmetric in y). The
pivot is the wall's centre, like the engine cube, so the actor's location (-892.5, -1135, 160) stays put; its scale
becomes 1.

    blender --background --factory-startup --python blender/bridget/elevator_front_build.py -- <outdir>
Writes <outdir>/SM_elevator_front.fbx (one material slot, "stone").
"""
import sys

import bmesh
import bpy
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1].rstrip("/\\") + "/"

W, D, H = 3.35, 0.25, 3.20            # metres: x, y, z
OPEN_W, OPEN_H = 1.45, 2.38           # door opening, centred in x, from the floor

bpy.ops.wm.read_factory_settings(use_empty=True)

xs = [-W / 2, -OPEN_W / 2, OPEN_W / 2, W / 2]
zs = [-H / 2, -H / 2 + OPEN_H, H / 2]

bm = bmesh.new()
grid = {(i, j): bm.verts.new((x, -D / 2, z)) for i, x in enumerate(xs) for j, z in enumerate(zs)}
for i in range(3):
    for j in range(2):
        if i == 1 and j == 0:
            continue                                            # the doorway
        bm.faces.new((grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]))
ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
bmesh.ops.translate(bm, vec=Vector((0, D, 0)), verts=[g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)])
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-5)
MANIFOLD = all(len(e.link_faces) == 2 for e in bm.edges)

me = bpy.data.meshes.new("SM_elevator_front")
bm.to_mesh(me)
bm.free()
mat = bpy.data.materials.new("stone")
me.materials.append(mat)
uv = me.uv_layers.new(name="UVMap")
for poly in me.polygons:                                        # box-projected UVs in metres
    n = poly.normal
    for li in poly.loop_indices:
        co = me.vertices[me.loops[li].vertex_index].co
        uv.data[li].uv = (co.x, co.z) if abs(n.y) > 0.5 else ((co.x, co.y) if abs(n.z) > 0.5 else (co.y, co.z))
o = bpy.data.objects.new("SM_elevator_front", me)
bpy.context.scene.collection.objects.link(o)
for ob in bpy.context.scene.objects:
    ob.select_set(ob == o)
bpy.context.view_layer.objects.active = o
bpy.ops.export_scene.fbx(filepath=OUT + "SM_elevator_front.fbx", use_selection=True, apply_unit_scale=True,
                         mesh_smooth_type="OFF", use_tspace=True, add_leaf_bones=False, bake_anim=False)
bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
print(f"FRONT: {len(me.polygons)} faces, {len(me.vertices)} verts, x {min(v.x for v in bb):.3f}..{max(v.x for v in bb):.3f} "
      f"y {min(v.y for v in bb):.3f}..{max(v.y for v in bb):.3f} z {min(v.z for v in bb):.3f}..{max(v.z for v in bb):.3f}, "
      f"closed: {MANIFOLD}")
