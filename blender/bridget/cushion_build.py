"""Throw cushion, built the way a real one is made: two square fabric panels sewn at the edge, filled, then
dropped where it will sit so it takes its own weight.

Reference (kept out of the repo): a classic knife-edge square throw pillow, 50 x 50 cm cover on a feather insert
(https://commons.wikimedia.org/wiki/File:Cushion.jpg, CC BY-SA 3.0; and Cushion_1.JPG / Cushion_4.JPG for one
leaning on a sofa back).
Measurements written down before building:
- cover 50 x 50 cm, one seam round the edge;
- filled, about 13-15 cm thick at the centre, the corners thin (1-2 cm) and pointed ("dog ears");
- the sides pull in between the corners by about 2-3 cm;
- wrinkles fan out from each corner, the faces are otherwise smooth and full;
- resting on a sofa it sits on the seat and leans on the back cushion (about 15 degrees off vertical on our
  sofa), the bottom edge flattens on the seat and the top bows forward a little.

Method: the two panels share their boundary vertices (the seam). A cloth sim with internal pressure fills it with
gravity off, then gravity comes on and it settles against colliders (a floor for the "flat" comparison pose, or a
sofa seat and back for the poses we ship). The settled shape is exported as an OBJ (cm, Z up, front -Y, UVs 0..1
on each face) and a preview is rendered in Cycles to compare with the reference.

Run:  blender --background --factory-startup --python cushion_build.py -- <pose> <size_cm> <out_dir> [seed]
      pose: flat | lean | slump
"""

import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
POSE = argv[0] if argv else "flat"
SIZE = float(argv[1]) / 100.0 if len(argv) > 1 else 0.5
OUT = argv[2] if len(argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
SEED = int(argv[3]) if len(argv) > 3 else 1
N = 56                    # quads along each side of a panel
BACK_TILT = 15.0          # our sofa's back cushion, degrees off vertical
FRAMES = 110

os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.frame_start, scene.frame_end = 1, FRAMES


def pillow_mesh():
    """Two N x N panels, front at -Y and back at +Y, sharing the boundary ring (the seam)."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    h = SIZE / 2
    grid = {}
    ring = {}

    def vert(i, j, side):
        on_edge = i in (0, N) or j in (0, N)
        key = (i, j)
        if on_edge:
            if key not in ring:
                ring[key] = bm.verts.new((-h + SIZE * i / N, 0.0, -h + SIZE * j / N))
            return ring[key]
        k = (i, j, side)
        if k not in grid:
            # a few mm apart so the faces don't start coincident; the pressure does the rest
            grid[k] = bm.verts.new((-h + SIZE * i / N, -0.004 if side == 0 else 0.004, -h + SIZE * j / N))
        return grid[k]

    for side in (0, 1):
        for i in range(N):
            for j in range(N):
                vs = [vert(i, j, side), vert(i + 1, j, side), vert(i + 1, j + 1, side), vert(i, j + 1, side)]
                if side == 1:
                    vs.reverse()
                f = bm.faces.new(vs)
                for loop in f.loops:
                    p = loop.vert.co
                    u = (p.x + h) / SIZE
                    v = (p.z + h) / SIZE
                    loop[uv].uv = (u if side == 0 else 1 - u, v)
    bm.normal_update()
    me = bpy.data.meshes.new("cushion")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("cushion", me)
    scene.collection.objects.link(ob)
    vg = ob.vertex_groups.new(name="seam")
    vg.add([v.index for v in me.vertices if abs(v.co.y) < 1e-6], 1.0, "REPLACE")
    return ob


def collider(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    ob.modifiers.new("Collision", "COLLISION")
    ob.collision.thickness_outer = 0.003
    ob.collision.cloth_friction = 12.0
    return ob


def setup_cloth(ob):
    m = ob.modifiers.new("Cloth", "CLOTH")
    s = m.settings
    s.quality = 10
    s.mass = 0.0025                    # kg per vertex: a filled cushion is light for its size
    s.air_damping = 2.0
    s.tension_stiffness = 30.0
    s.compression_stiffness = 30.0
    s.shear_stiffness = 12.0
    s.bending_stiffness = 0.4          # soft cotton-linen: creases at the corners, smooth faces
    s.use_pressure = True
    s.uniform_pressure_force = 9.0
    s.pressure_factor = 1.0
    s.shrink_min = 0.04                # the cover is cut a touch smaller than the insert: taut faces
    s.vertex_group_shrink = "seam"
    s.effector_weights.gravity = 0.0
    s.effector_weights.keyframe_insert("gravity", frame=24)
    s.effector_weights.gravity = 1.0
    s.effector_weights.keyframe_insert("gravity", frame=34)
    c = m.collision_settings
    c.distance_min = 0.004
    c.use_self_collision = True
    c.self_distance_min = 0.003
    m.point_cache.frame_start, m.point_cache.frame_end = 1, FRAMES
    return m


ob = pillow_mesh()
rnd = (SEED * 9301 + 49297) % 233280 / 233280.0
if POSE == "flat":
    # lying on a table, the way the reference photo shows it
    ob.matrix_world = Matrix.Translation((0, 0, 0.12)) @ Matrix.Rotation(math.radians(90), 4, "X")
    collider("floor", [(-2, -2, 0), (2, -2, 0), (2, 2, 0), (-2, 2, 0)], [(0, 1, 2, 3)])
else:
    # sofa: seat at z 0, back cushion face through y 0 at the seat, leaning back BACK_TILT
    t = math.tan(math.radians(BACK_TILT))
    collider("seat", [(-2, -0.9, 0), (2, -0.9, 0), (2, 0.3, 0), (-2, 0.3, 0)], [(0, 1, 2, 3)])
    collider("back", [(-2, 0.0, 0), (2, 0.0, 0), (2, 0.9 * t, 0.9), (-2, 0.9 * t, 0.9)], [(0, 1, 2, 3)])
    lean = BACK_TILT + (6.0 if POSE == "slump" else 1.0)
    twist = (rnd - 0.5) * (14.0 if POSE == "slump" else 6.0)
    # stand it on the seat a few cm out from the back, tipped back so it falls onto the back cushion
    ob.matrix_world = (Matrix.Translation((0, -0.10, SIZE / 2 + 0.04))
                       @ Matrix.Rotation(math.radians(twist), 4, "Y")
                       @ Matrix.Rotation(math.radians(-lean), 4, "X"))
setup_cloth(ob)

for f in range(1, FRAMES + 1):
    scene.frame_set(f)

dg = bpy.context.evaluated_depsgraph_get()
ev = ob.evaluated_get(dg)
me = bpy.data.meshes.new_from_object(ev)
final = bpy.data.objects.new("cushion_" + POSE, me)
scene.collection.objects.link(final)
final.matrix_world = Matrix.Identity(4)          # new_from_object gives object-space coords
for v in me.vertices:
    v.co = ob.matrix_world @ v.co
ob.hide_render = True
ob.hide_viewport = True
sm = final.modifiers.new("Smooth", "CORRECTIVE_SMOOTH")
sm.iterations, sm.factor = 4, 0.5
sub = final.modifiers.new("Sub", "SUBSURF")
sub.levels, sub.render_levels = 0, 1      # export light (viewport level), render smooth
for p in me.polygons:
    p.use_smooth = True

# the bottom of the cushion sits on the seat (z 0); keep x centred and y measured from the back at the seat
lo = min((final.matrix_world @ v.co).z for v in me.vertices)
xs = [v.co.x for v in me.vertices]
cx = (min(xs) + max(xs)) / 2
for v in me.vertices:
    v.co.x -= cx
    v.co.z -= lo

# export the settled shape (modifiers applied), cm, Z up, front -Y
bpy.ops.object.select_all(action="DESELECT")
final.select_set(True)
bpy.context.view_layer.objects.active = final
obj_path = os.path.join(OUT, f"cushion_{POSE}_{int(round(SIZE * 100))}.obj")
bpy.ops.wm.obj_export(filepath=obj_path, export_selected_objects=True, apply_modifiers=True, global_scale=100.0,
                      forward_axis="Y", up_axis="Z", export_materials=False, export_normals=True,
                      export_uv=True)

# ---- preview render (Cycles) to compare with the reference
fab = bpy.data.materials.new("fabric")
fab.use_nodes = True
nt = fab.node_tree
bsdf = nt.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.42, 0.10, 0.08, 1) if POSE == "flat" else (0.55, 0.16, 0.05, 1)
bsdf.inputs["Roughness"].default_value = 0.9
bsdf.inputs["Sheen Weight"].default_value = 0.2
final.data.materials.append(fab)
for o in scene.objects:
    if o.name in ("floor", "seat", "back"):
        g = bpy.data.materials.new("grey_" + o.name)
        g.use_nodes = True
        g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.08, 0.08, 0.085, 1)
        g.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.6
        o.data.materials.append(g)

world = bpy.data.worlds.new("w")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.5, 0.5, 0.52, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
scene.world = world
ld = bpy.data.lights.new("key", "AREA")
ld.energy, ld.size = 220.0, 1.2
lo_ = bpy.data.objects.new("key", ld)
scene.collection.objects.link(lo_)
lo_.location = (-1.0, -1.2, 1.6)
lo_.rotation_euler = (math.radians(50), 0, math.radians(-40))

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
cam.data.lens = 50
if POSE == "flat":
    cam.location = (0.15, -0.7, 1.05)
else:
    cam.location = (0.25, -1.25, 0.55)
target = Vector((0, 0.0 if POSE == "flat" else 0.05, 0.08 if POSE == "flat" else 0.22))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.render.resolution_x = scene.render.resolution_y = 800
scene.render.filepath = os.path.join(OUT, f"cushion_{POSE}_{int(round(SIZE * 100))}.png")
bpy.ops.render.render(write_still=True)
print("CUSHION_DONE", obj_path, scene.render.filepath)
