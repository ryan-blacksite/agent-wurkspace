"""Same-light studio render of any .glb, so every prop is judged the same way.
usage: bpyenv/bin/python judge_render.py in.glb out.png [front|iso]"""
import sys, math, bpy
from mathutils import Vector
src, dst = sys.argv[1], sys.argv[2]
view = sys.argv[3] if len(sys.argv) > 3 else "iso"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
lo = Vector((1e9,)*3); hi = Vector((-1e9,)*3)
for o in objs:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
if view == "head":
    hl = Vector((1e9,)*3); hh = Vector((-1e9,)*3)
    for o in objs:
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            if w.z > hi.z - 0.9:
                hl = Vector(map(min, hl, w)); hh = Vector(map(max, hh, w))
    floor_z = lo.z; lo, hi = hl, hh
ctr = (lo + hi) / 2; size = max((hi - lo).length, 1e-3)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 48
sc.render.resolution_x, sc.render.resolution_y = 900, 900
sc.view_settings.view_transform = "AgX"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.64, 0.67, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
bpy.ops.mesh.primitive_plane_add(size=size * 20, location=(ctr.x, ctr.y, floor_z if view == "head" else lo.z))
fl = bpy.context.object; m = bpy.data.materials.new("floor"); m.use_nodes = True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.5, 0.5, 0.52, 1)
m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8; fl.data.materials.append(m)
def light(loc, e, s):
    d = bpy.data.lights.new("L", "AREA"); d.energy = e * size * size; d.size = s * size
    o = bpy.data.objects.new("L", d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (ctr - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
light(ctr + Vector((-1.2, -1.5, 1.6)) * size, 260, 0.8)
light(ctr + Vector((1.6, -0.6, 0.8)) * size, 90, 1.0)
light(ctr + Vector((0.4, 1.8, 1.2)) * size, 120, 0.6)
cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 70
d = {"iso": Vector((0.9, -1.6, 0.75)), "head": Vector((1.3, -1.0, -0.55))}.get(view, Vector((0, -1, 0.12)))
cam.location = ctr + d.normalized() * size * 2.4
cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = dst; bpy.ops.render.render(write_still=True)
print("rendered", dst, "tris", sum(len(o.data.polygons) for o in objs))
