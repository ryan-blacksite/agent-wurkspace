"""Render one framed preview PNG per piece (Cycles CPU, works headless).

build_in_blender.py lights the middle of its 21 m layout grid, so most
pieces came out dark. This script imports each .glb on its own, moves the
lights and camera to it, and writes renders/blender/<id>.png.

Run from the bpy wheel or Blender:
    python render_previews.py build_in_blender.py
    blender --background --python render_previews.py -- build_in_blender.py
"""
import sys, os, glob, math, importlib.util, bpy
from mathutils import Vector
arg = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else sys.argv[1]
spec = importlib.util.spec_from_file_location("kb", os.path.join(os.path.dirname(os.path.abspath(__file__)), os.path.basename(arg)))
kb = importlib.util.module_from_spec(spec); spec.loader.exec_module(kb)
scene = kb.reset_scene(); kb.world_and_render(scene)
scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"
scene.cycles.samples = 64; scene.cycles.use_denoising = True
scene.render.resolution_x = scene.render.resolution_y = 720
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.16, 0.17, 0.19, 1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
kb.add_lights(scene)
lights = {o.name: o for o in scene.objects if o.type == "LIGHT"}
base = {n: Vector(o.location) for n, o in lights.items()}
# floor so pieces sit on something
bpy.ops.mesh.primitive_plane_add(size=1)
floor = bpy.context.active_object
mat = bpy.data.materials.new("Floor"); mat.use_nodes = True
mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.55, 0.56, 1)
floor.data.materials.append(mat)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); cam.data.lens = 50
scene.collection.objects.link(cam); scene.camera = cam
paths = sorted(glob.glob(os.path.join(kb.ASSETS, "*.glb")))
out = os.path.join(kb.HERE, "renders", "blender"); os.makedirs(out, exist_ok=True)
for p in paths:
    pid = os.path.basename(p)[:-4]
    objs = kb.import_glb(p)
    low, high = kb.bounds(objs)
    c = (low + high) / 2; size = high - low
    r = max(size.length / 2, 0.08)
    floor.location = (c.x, c.y, low.z - 0.001); floor.scale = (r * 12, r * 12, 1)
    for n, o in lights.items():
        o.location = c + base[n] * (r / 1.2)
        o.data.energy = {"Key": 900, "Fill": 350, "Rim": 500}[n] * (r / 1.2) ** 2
        o.data.size = 0.9 * r
        d = c - o.location; o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    v = Vector((0.9, -1.25, 0.7)).normalized()
    cam.location = c + v * (r / math.sin(math.radians(17)))
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(out, pid + ".png")
    bpy.ops.render.render(write_still=True)
    for o in objs: bpy.data.objects.remove(o, do_unlink=True)
    print("rendered", pid, flush=True)
# PNGs are saved at 720px; the committed set was downsized to 512px for the repo.
