"""Floor 1's floor slab with the stair opening for the lower floor and the elevator shaft.

floor_1 in Unreal is the engine cube scaled to 3060 x 2760 x 35 cm (x -1530..1530, y -1380..1380, z -35..0). It is a
contract actor (the app finds it by its "floor_1" tag), so it keeps its label, tag, place and bounds. Only its mesh
changes, to this slab with a hole over the stairwell where the down flights go (Unreal x -1475..-1170, y 142..322) and
one over the elevator shaft so the car can come up from the floors below (x -1060..-725, y -1344..-1147).

Axes: the FBX export keeps Blender +X as Unreal +X, and Blender -Y becomes Unreal +Y. The pivot is the slab's centre,
like the engine cube, so the actor's location (0, 0, -17.5) stays put; the actor's scale becomes 1.

    blender --background --factory-startup --python blender/bridget/floor1_slab_build.py -- <outdir>
Writes <outdir>/SM_floor_1_slab.fbx (one material slot, "floor").
"""
import sys

import bmesh
import bpy
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1].rstrip("/\\") + "/"

X0, X1, Y0, Y1, T = -15.30, 15.30, -13.80, 13.80, 0.35        # metres, Unreal axes
HOLES = [(-14.75, -11.70, 1.42, 3.22),                         # stairwell: x0, x1, y0, y1 in Unreal metres
         (-10.60, -7.25, -13.44, -11.47)]                      # elevator shaft

bpy.ops.wm.read_factory_settings(use_empty=True)

xs = sorted({X0, X1} | {v for h in HOLES for v in h[:2]})
ys = sorted({-Y0, -Y1} | {-v for h in HOLES for v in h[2:]})   # Unreal y -> Blender -y


def in_hole(cx, cy):
    return any(h[0] < cx < h[1] and min(-h[2], -h[3]) < cy < max(-h[2], -h[3]) for h in HOLES)


bm = bmesh.new()
grid = {}
for i, x in enumerate(xs):
    for j, y in enumerate(ys):
        grid[i, j] = bm.verts.new((x, y, T / 2))
for i in range(len(xs) - 1):
    for j in range(len(ys) - 1):
        if in_hole((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2):
            continue                                            # an opening
        bm.faces.new((grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]))
ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
bmesh.ops.translate(bm, vec=Vector((0, 0, -T)), verts=[g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)])
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-5)
MANIFOLD = all(len(e.link_faces) == 2 for e in bm.edges)

me = bpy.data.meshes.new("SM_floor_1_slab")
bm.to_mesh(me)
bm.free()
mat = bpy.data.materials.new("floor")
me.materials.append(mat)
uv = me.uv_layers.new(name="UVMap")
for poly in me.polygons:                                        # box-projected UVs in metres; the floor material is world-space
    n = poly.normal
    for li in poly.loop_indices:
        co = me.vertices[me.loops[li].vertex_index].co
        uv.data[li].uv = (co.x, co.y) if abs(n.z) > 0.5 else ((co.x, co.z) if abs(n.y) > 0.5 else (co.y, co.z))
o = bpy.data.objects.new("SM_floor_1_slab", me)
bpy.context.scene.collection.objects.link(o)
for ob in bpy.context.scene.objects:
    ob.select_set(ob == o)
bpy.context.view_layer.objects.active = o
bpy.ops.export_scene.fbx(filepath=OUT + "SM_floor_1_slab.fbx", use_selection=True, apply_unit_scale=True,
                         mesh_smooth_type="OFF", use_tspace=True, add_leaf_bones=False, bake_anim=False)
bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
print(f"SLAB: {len(me.polygons)} faces, {len(me.vertices)} verts, x {min(v.x for v in bb):.2f}..{max(v.x for v in bb):.2f} "
      f"y(blender) {min(v.y for v in bb):.2f}..{max(v.y for v in bb):.2f} z {min(v.z for v in bb):.3f}..{max(v.z for v in bb):.3f}, "
      f"closed: {MANIFOLD}")
