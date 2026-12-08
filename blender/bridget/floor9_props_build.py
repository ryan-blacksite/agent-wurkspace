"""Floor 9 props (Ryan, Dec 8: a startup floor with an open desk area, offices, a little code shop and restrooms; whites,
greys, glass, metal, dark greys and blacks, no browns, real-looking props).

The project has desks, chairs, monitors, sofas and planters already; these are the pieces it lacked:
- SM_f9_toilet     one-piece floor toilet, back against the wall at x 0, facing +X. Slots: porcelain, chrome.
- SM_f9_basin      round vessel basin with a tall faucet behind it, sitting on a counter at z 0, facing +X.
                   Slots: porcelain, chrome.
- SM_f9_espresso   a two-group commercial espresso machine, facing +X (the barista stands at -X). Slots: steel, black,
                   chrome.
- SM_f9_grinder    a coffee grinder with a smoked hopper, facing +X. Slots: black, steel, glass.
- SM_f9_stool      a bar stool, seat at 75 cm. Slots: black, chrome.
- SM_f9_pendant    a black dome pendant hung 90 cm from the ceiling; pivot at the ceiling. Slots: black, glow, chrome.
Proportions are from common catalogue sizes (toilet 38 x 68 x 78 cm, vessel basin 42 cm across, two-group machine
75 x 55 x 45 cm, bar stool 75 cm seat). Ryan's own reference photos were not on this PC when these were made.

Units: metres, Unreal axes (+X forward; Blender -Y is Unreal +Y, and every prop here is symmetric in Y). Pivot at the
base centre unless noted.

    blender --background --factory-startup --python blender/bridget/floor9_props_build.py -- <outdir>
Writes <outdir>/SM_f9_*.fbx and <outdir>/floor9_props_preview.png (a side-by-side render to compare against).
"""
import math
import sys

import bpy
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1].rstrip("/\\") + "/"

MATS = {}


def mat(name, rgb, rough=0.5, metal=0.0, emit=0.0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    MATS[name] = m
    return m


def finish(o, m, bevel=0.0, segs=3):
    o.data.materials.clear()
    o.data.materials.append(m)
    if bevel:
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments, mod.limit_method = bevel, segs, "ANGLE"
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def cube(loc, size, m, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, m, bevel)


def cyl(loc, r, depth, m, verts=48, scale=(1, 1, 1), rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True, rotation=True)
    return finish(o, m, bevel)


def cone(loc, r1, r2, depth, m, verts=48, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc)
    o = bpy.context.object
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, m)


def torus(loc, R, r, m, scale=(1, 1, 1), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot,
                                     major_segments=64, minor_segments=16)
    o = bpy.context.object
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True, rotation=True)
    return finish(o, m)


def sphere(loc, r, m, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=48, ring_count=24)
    o = bpy.context.object
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, m)


def bowl(loc, r_top, r_bot, h, wall, m, scale=(1, 1, 1)):
    """An open bowl: a tapered cylinder hollowed with a solidify modifier."""
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=r_bot, radius2=r_top, depth=h, location=loc, end_fill_type="NOTHING")
    o = bpy.context.object
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bottom = [v for v in bm.verts if v.co.z < -h / 2 + 1e-4]
    bmesh.ops.contextual_create(bm, geom=bottom)
    bm.to_mesh(o.data)
    bm.free()
    s = o.modifiers.new("solid", "SOLIDIFY")
    s.thickness, s.offset = wall, -1
    return finish(o, m)


def export(name, parts):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.convert(target="MESH")          # applies the modifiers
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = o.data.name = name
    uv = o.data.uv_layers.get("UVMap") or o.data.uv_layers.new(name="UVMap")
    for poly in o.data.polygons:                    # box-projected UVs in metres
        n = poly.normal
        for li in poly.loop_indices:
            co = o.data.vertices[o.data.loops[li].vertex_index].co
            uv.data[li].uv = (co.x, co.y) if abs(n.z) > 0.6 else ((co.x, co.z) if abs(n.y) > 0.6 else (co.y, co.z))
    bpy.ops.export_scene.fbx(filepath=OUT + name + ".fbx", use_selection=True, apply_unit_scale=True,
                             mesh_smooth_type="FACE", use_tspace=True, add_leaf_bones=False, bake_anim=False)
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    print(f"PROP {name}: {len(o.data.polygons)} faces, slots {[m.name for m in o.data.materials]}, "
          f"x {min(v.x for v in bb):.2f}..{max(v.x for v in bb):.2f} y {min(v.y for v in bb):.2f}..{max(v.y for v in bb):.2f} "
          f"z {min(v.z for v in bb):.2f}..{max(v.z for v in bb):.2f}")
    return o


bpy.ops.wm.read_factory_settings(use_empty=True)
porcelain = mat("porcelain", (0.92, 0.92, 0.91), 0.12)
chrome = mat("chrome", (0.9, 0.9, 0.92), 0.08, 1.0)
steel = mat("steel", (0.62, 0.63, 0.65), 0.3, 1.0)
black = mat("black", (0.025, 0.025, 0.028), 0.45)
glass = mat("glass", (0.12, 0.12, 0.13), 0.05)
glow = mat("glow", (1.0, 0.95, 0.86), 0.5, 0.0, 6.0)
made = []

# ---- toilet: tank against the wall (x 0..0.18), bowl out to x 0.68
p = [cube((0.09, 0, 0.58), (0.18, 0.38, 0.40), porcelain, 0.03),                  # tank
     cube((0.09, 0, 0.785), (0.20, 0.40, 0.03), porcelain, 0.01),                 # lid
     cyl((0.09, 0, 0.805), 0.025, 0.012, chrome),                                 # flush button
     cone((0.40, 0, 0.17), 0.15, 0.17, 0.34, porcelain, scale=(1.35, 1, 1)),      # pedestal
     bowl((0.42, 0, 0.36), 0.20, 0.17, 0.06, 0.03, porcelain, scale=(1.32, 1, 1)),  # bowl rim
     torus((0.42, 0, 0.405), 0.175, 0.022, porcelain, scale=(1.33, 1, 1)),        # seat
     cube((0.12, 0, 0.40), (0.14, 0.30, 0.08), porcelain, 0.02)]                  # neck to the tank
made.append(export("SM_f9_toilet", p))
for o in list(bpy.context.scene.objects):
    o.hide_set(True)

# ---- vessel basin with a tall faucet behind it
p = [bowl((0, 0, 0.065), 0.21, 0.15, 0.13, 0.012, porcelain),
     cyl((-0.25, 0, 0.17), 0.018, 0.34, chrome),                                   # faucet column
     cyl((-0.17, 0, 0.33), 0.014, 0.17, chrome, rot=(0, math.pi / 2, 0)),         # spout
     cyl((-0.25, 0, 0.36), 0.022, 0.04, chrome),                                   # cap
     cyl((-0.25, 0.05, 0.30), 0.008, 0.07, chrome, rot=(math.pi / 2, 0, 0)),      # lever
     cyl((0, 0, 0.012), 0.025, 0.006, chrome)]                                     # drain
made.append(export("SM_f9_basin", p))
for o in list(bpy.context.scene.objects):
    o.hide_set(True)

# ---- espresso machine: body 0.55 deep (x -0.275..0.275), 0.75 wide, 0.45 tall; front at +X
p = [cube((0, 0, 0.27), (0.55, 0.75, 0.36), steel, 0.015),
     cube((0.02, 0, 0.47), (0.50, 0.72, 0.04), chrome, 0.005),                    # cup warmer
     cube((0.0, 0, 0.05), (0.55, 0.75, 0.10), black, 0.01),                       # base
     cube((0.30, 0, 0.11), (0.14, 0.62, 0.025), chrome, 0.004),                   # drip tray grate
     cube((0.276, 0, 0.36), (0.004, 0.40, 0.08), black)]                          # control strip
for y in (-0.17, 0.17):
    p += [cyl((0.30, y, 0.26), 0.05, 0.08, chrome),                               # group head
          cyl((0.31, y, 0.215), 0.045, 0.02, chrome),                             # portafilter basket
          cyl((0.42, y, 0.215), 0.016, 0.18, black, rot=(0, math.pi / 2, 0)),     # handle
          cyl((0.33, y, 0.38), 0.012, 0.03, black, rot=(0, math.pi / 2, 0))]      # button
for y in (-0.34, 0.34):
    p += [cyl((0.30, y, 0.25), 0.006, 0.20, chrome)]                              # steam wands
made.append(export("SM_f9_espresso", p))
for o in list(bpy.context.scene.objects):
    o.hide_set(True)

# ---- grinder
p = [cube((0, 0, 0.17), (0.22, 0.18, 0.34), black, 0.02),
     cube((0, 0, 0.015), (0.24, 0.20, 0.03), steel, 0.005),
     cube((0.12, 0, 0.13), (0.03, 0.08, 0.05), steel, 0.005),                     # spout
     cyl((0, 0, 0.36), 0.05, 0.04, steel),
     cone((0, 0, 0.45), 0.05, 0.09, 0.14, glass)]                                 # hopper
made.append(export("SM_f9_grinder", p))
for o in list(bpy.context.scene.objects):
    o.hide_set(True)

# ---- bar stool
p = [cyl((0, 0, 0.005), 0.22, 0.01, chrome, bevel=0.003),
     cyl((0, 0, 0.36), 0.025, 0.70, chrome),
     torus((0, 0, 0.30), 0.19, 0.01, chrome),
     cyl((0, 0, 0.73), 0.17, 0.04, black, bevel=0.012),                            # seat pan
     cyl((0, 0, 0.71), 0.10, 0.02, chrome)]
for a in range(4):
    t = a * math.pi / 2 + math.pi / 4
    p.append(cyl((0.095 * math.cos(t), 0.095 * math.sin(t), 0.30), 0.006, 0.19, chrome,
                 rot=(0, math.pi / 2, t)))                                         # footring spokes
made.append(export("SM_f9_stool", p))
for o in list(bpy.context.scene.objects):
    o.hide_set(True)

# ---- dome pendant: pivot at the ceiling (z 0), shade rim at z -0.90
p = [cyl((0, 0, -0.01), 0.06, 0.02, black),                                        # canopy
     cyl((0, 0, -0.38), 0.003, 0.74, chrome),                                      # cord
     sphere((0, 0, -0.90), 0.16, black, scale=(1, 1, 0.75)),                       # shade
     cyl((0, 0, -0.905), 0.14, 0.01, glow)]                                        # diffuser
# cut the lower half of the shade off so it reads as a dome
shade = p[2]
import bmesh
bm = bmesh.new()
bm.from_mesh(shade.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.905], context="VERTS")
bm.to_mesh(shade.data)
bm.free()
s = shade.modifiers.new("solid", "SOLIDIFY")
s.thickness = 0.004
made.append(export("SM_f9_pendant", p))

# ---- a preview sheet: the props side by side
for o in bpy.context.scene.objects:
    o.hide_set(True)
    o.hide_render = True
for i, o in enumerate(made):
    o.hide_set(False)
    o.hide_render = False
    o.location = (0, i * 1.1 - 2.75, 1.9 if o.name == "SM_f9_pendant" else 0)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
bpy.context.scene.collection.objects.link(cam)
cam.data.type = "ORTHO"
cam.data.ortho_scale = 7.6
cam.location = (6.0, 0.0, 2.0)
cam.rotation_euler = (math.radians(80), 0, math.radians(90))
bpy.context.scene.camera = cam
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.rotation_euler = (math.radians(50), 0, math.radians(60))
bpy.context.scene.collection.objects.link(sun)
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "MATERIAL"
sc.render.resolution_x, sc.render.resolution_y = 1600, 700
sc.render.filepath = OUT + "floor9_props_preview.png"
bpy.ops.render.render(write_still=True)
print("PREVIEW written")
