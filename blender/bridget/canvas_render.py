"""Render a generated canvas (unreal/Saved/ArtGen/<name>.obj + _bc.png + _n.png) hanging on a wall, lit from the
side, so it can be checked against reference photos of real acrylic on canvas before it goes into Unreal.

References (kept out of the repo), all on Wikimedia Commons:
- "Oeuvre pour salon" by Basile Morin (2003): a framed acrylic hanging on a white wall (how it reads in a room).
- Fons Heijnsbroek, "Abstract landscape with sun" (1990) and "no. 4.106" (2006), CC0: large acrylics on canvas
  (how the paint goes on: short flat-brush strokes in layers, colour moving within a block, ground showing).
Measurements: 150 x 100 cm on a 4 cm gallery stretcher; flat brush 4-8 cm wide; strokes 12-35 cm long.

Run:  blender --background --factory-startup --python canvas_render.py -- <name> <out_dir>
"""

import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
NAME = argv[0] if argv else "canvas_field"
OUT = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
GEN = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "unreal", "Saved", "ArtGen"))
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.wm.obj_import(filepath=os.path.join(GEN, NAME + ".obj"), global_scale=0.01, forward_axis="NEGATIVE_Y",
                      up_axis="Z")
art = bpy.context.selected_objects[0]
art.rotation_euler = (0, 0, 0)                       # keep the file's own axes: front at -Y, wall side at y 0
bpy.context.view_layer.objects.active = art
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for p in art.data.polygons:
    p.use_smooth = False


def mat(name, build):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    build(m.node_tree, m.node_tree.nodes["Principled BSDF"])
    return m


def paint(nt, b):
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(GEN, NAME + "_bc.png"))
    nrm = nt.nodes.new("ShaderNodeTexImage")
    nrm.image = bpy.data.images.load(os.path.join(GEN, NAME + "_n.png"))
    nrm.image.colorspace_settings.name = "Non-Color"
    # the maps are DirectX (for Unreal): flip green for Blender's OpenGL convention
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    comb = nt.nodes.new("ShaderNodeCombineColor")
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nrm.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[0], comb.inputs[0])
    nt.links.new(sep.outputs[1], inv.inputs[1])
    nt.links.new(inv.outputs[0], comb.inputs[1])
    nt.links.new(sep.outputs[2], comb.inputs[2])
    nt.links.new(comb.outputs[0], nm.inputs["Color"])
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.62


def solid(c, r):
    def f(nt, b):
        b.inputs["Base Color"].default_value = c
        b.inputs["Roughness"].default_value = r
    return f


slots = {"Art": mat("Art", paint), "Back": mat("Back", solid((0.55, 0.5, 0.42, 1), 0.9)),
         "Frame": mat("Frame", solid((0.012, 0.012, 0.012, 1), 0.42))}
for i, s in enumerate(art.material_slots):
    key = next((k for k in slots if s.name.startswith(k)), None)
    if key:
        art.material_slots[i].material = slots[key]

# wall behind (the canvas back sits at y 0 in OBJ space, i.e. the front faces -Y)
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0.002, 0.5), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(mat("Wall", solid((0.78, 0.77, 0.75, 1), 0.85)))

world = bpy.data.worlds.new("w")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.6, 0.6, 0.62, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25
scene.world = world
key = bpy.data.objects.new("key", bpy.data.lights.new("key", "AREA"))
key.data.energy, key.data.size = 160.0, 0.6
scene.collection.objects.link(key)
key.location = (-2.2, -1.0, 1.6)                     # raking from the left and above, like window light
key.rotation_euler = (Vector((0, 0, 0.5)) - key.location).to_track_quat("-Z", "Y").to_euler()

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.engine = "CYCLES"
scene.cycles.samples = 64
scene.cycles.use_denoising = True
scene.view_settings.view_transform = "Standard"     # show the paint colours as they are
xs = [v.co.x for v in art.data.vertices]
zs = [v.co.z for v in art.data.vertices]
cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2
for tag, loc, lens, res in (("full", (0.55, -2.6, cz + 0.05), 40, (1200, 800)),
                            ("detail", (cx - 0.25, -0.75, cz + 0.12), 50, (1000, 700))):
    cam.location = loc
    cam.data.lens = lens
    tgt = Vector((cx, 0, cz)) if tag == "full" else Vector((cx - 0.3, 0, cz + 0.15))
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.filepath = os.path.join(OUT, f"{NAME}_{tag}.png")
    bpy.ops.render.render(write_still=True)
print("CANVAS_DONE", OUT)
