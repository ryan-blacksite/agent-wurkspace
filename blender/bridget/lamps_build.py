"""Smooth replacements for Katrina's floor lamp and desk lamp (2026-12-08).

Eli relayed Ryan: round props must not show flat faces ("Check the other round props too (bowls, bottles,
glasses, lamp shades, planters) and fix any that look faceted"). Up close the floor lamp's drum shade had a jagged rim
and visible facets and the desk lamp's cone was low-segment.

Reference: blender/katrina/assets_hq/kt.furn.lamp.floor.glb / kt.furn.lamp.desk.glb, measured in Blender. The new
pieces keep their footprint and pivot so they drop onto every placed copy:
- floor lamp: centred on the origin, +-18.4 cm, 177.3 cm tall; drum shade r 18.3 cm from 147 to 177 cm, bulb, spider.
- desk lamp: base centred on the origin (r 11 cm), upright rod, knuckle at 43.9 cm, arm along +X to a cone shade
  centred at x 33.9 cm (r 4.6 cm at the rim, 34.5 cm up, to 2.7 cm at 45.5 cm).
Profiles are traced round each solid's cross-section in separate strips, so rims stay crisp while curved faces get
smooth normals; 192 segments around.

    blender --background --factory-startup --python blender/bridget/lamps_build.py -- <outdir>
"""
import math
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

OUT = sys.argv[sys.argv.index("--") + 1].rstrip("/\\") + "/"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
SEGS = 192


def mat(name, rgb, rough, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = (*rgb, 1)
        p.inputs["Emission Strength"].default_value = emit
    return m


METAL = mat("metal", (0.02, 0.02, 0.022), 0.45, 0.8)
LINEN = mat("linen", (0.86, 0.84, 0.80), 0.9, emit=0.4)
INNER = mat("inner", (0.85, 0.84, 0.82), 0.6)
BULB = mat("bulb", (1.0, 0.8, 0.55), 0.3, emit=12.0)


def solid(name, strips, material, segs=SEGS, axis="Z", at=(0, 0, 0)):
    """Lathe each (r, h) strip round an axis. Strips are traced so the solid's outside is on the left of travel
    (outer wall upwards, top inwards, inner wall downwards); each strip has its own vertices, so strip ends are hard
    edges and everything within a strip is smooth."""
    bm = bmesh.new()
    for strip in strips:
        rings = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            c, s = math.cos(a), math.sin(a)
            rings.append([bm.verts.new((r * c, r * s, h)) for r, h in strip])
        for i in range(segs):
            A, B = rings[i], rings[(i + 1) % segs]
            for j in range(len(strip) - 1):
                if strip[j][0] > 1e-6 or strip[j + 1][0] > 1e-6:
                    bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
        # the copies of an on-axis point collapse to one, turning those quads into a triangle fan
        bmesh.ops.remove_doubles(bm, verts=[v for ring in rings for v in ring if v.co.xy.length < 1e-6], dist=1e-6)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    me.materials.append(material)
    for p in me.polygons:
        p.use_smooth = True
    rot = {"Z": Matrix.Identity(4), "X": Matrix.Rotation(math.radians(90), 4, "Y"),
           "Y": Matrix.Rotation(math.radians(-90), 4, "X")}[axis]
    me.transform(rot)
    o.location = at
    return o


def sphere(name, r, material, at):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=r, location=at)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return o


def rod(name, a, b, r, material, segs=32):
    """A thin straight cylinder from point a to point b."""
    a, b = Vector(a), Vector(b)
    o = solid(name, [[(r, 0.0), (r, (b - a).length)]], material, segs)
    q = Vector((0, 0, 1)).rotation_difference((b - a).normalized())
    o.data.transform(q.to_matrix().to_4x4())
    o.location = a
    return o


def join(name, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    return o


def disc_base(name, r, h):
    """A flat disc base with a soft quarter-round top edge (4 mm) and a 2 mm chamfer underneath."""
    e = 0.004
    edge = [(r - e + e * math.cos(math.radians(d)), h - e + e * math.sin(math.radians(d))) for d in range(0, 91, 15)]
    return solid(name, [[(r - e, h), (0.0, h)],          # top, inwards
                        edge,                             # soft edge, up and over
                        [(r, 0.002), (r, h - e)],         # side, upwards
                        [(0.0, 0.0), (r - 0.002, 0.0), (r, 0.002)]], METAL)   # underside, outwards


# ------------------------------------------------------------------ floor lamp
def floor_lamp():
    parts = [disc_base("fl_base", 0.16, 0.024)]
    parts.append(solid("fl_stem", [[(0.0125, 0.024), (0.0125, 1.565)]], METAL, 64))
    parts.append(solid("fl_collar", [[(0.017, 1.01), (0.017, 1.05)], [(0.017, 1.05), (0.0125, 1.05)],
                                     [(0.0125, 1.01), (0.017, 1.01)]], METAL, 64))
    parts.append(solid("fl_socket", [[(0.028, 1.565), (0.028, 1.62)], [(0.028, 1.62), (0.012, 1.625)],
                                     [(0.0125, 1.565), (0.028, 1.565)]], METAL, 96))
    parts.append(sphere("fl_bulb", 0.030, BULB, (0, 0, 1.652)))
    # drum shade: 3 mm linen wall from 147 to 177 cm, thin black rims top and bottom
    R, T, Z0, Z1 = 0.183, 0.003, 1.47, 1.773
    parts.append(solid("fl_shade", [[(R, Z0 + 0.004), (R, Z1 - 0.004)],
                                    [(R - T, Z1 - 0.004), (R - T, Z0 + 0.004)]], LINEN))
    for z in (Z0 + 0.002, Z1 - 0.002):
        parts.append(solid("fl_rim", [[(R + 0.001, z - 0.002), (R + 0.001, z + 0.002)], [(R + 0.001, z + 0.002), (R - T - 0.001, z + 0.002)],
                                      [(R - T - 0.001, z + 0.002), (R - T - 0.001, z - 0.002)],
                                      [(R - T - 0.001, z - 0.002), (R + 0.001, z - 0.002)]], METAL))
    # three-arm spider from the socket to the top rim
    for k in range(3):
        a = 2 * math.pi * k / 3
        parts.append(rod("fl_spider", (0.026 * math.cos(a), 0.026 * math.sin(a), 1.62),
                         ((R - T - 0.002) * math.cos(a), (R - T - 0.002) * math.sin(a), Z1 - 0.003), 0.0018, METAL, 16))
    return join("lamp_floor", [p for p in parts if p])


# ------------------------------------------------------------------ desk lamp
def desk_lamp():
    parts = [disc_base("dl_base", 0.11, 0.02)]
    parts.append(solid("dl_collar", [[(0.02, 0.02), (0.02, 0.06)], [(0.02, 0.06), (0.009, 0.06)]], METAL, 96))
    parts.append(solid("dl_rod", [[(0.009, 0.06), (0.009, 0.43)]], METAL, 64))
    # knuckle: a short horizontal cylinder across the arm (along Y) at the top of the rod
    k = solid("dl_knuckle", [[(0.017, -0.02), (0.017, 0.02)], [(0.017, 0.02), (0.0, 0.02)], [(0.0, -0.02), (0.017, -0.02)]],
              METAL, 96, axis="Y")
    k.location = (0, 0, 0.439)
    parts.append(k)
    a = solid("dl_arm", [[(0.007, 0.0), (0.007, 0.3)]], METAL, 48, axis="X")
    a.location = (0.012, 0, 0.439)
    parts.append(a)
    # cone shade, 1.2 mm metal, white inside
    cx, zb, zt, rb, rt, t = 0.3394, 0.3445, 0.455, 0.0456, 0.027, 0.0012
    outer = solid("dl_shade", [[(rb, zb), (rt, zt)], [(rt, zt), (0.0, zt)]], METAL)
    inner = solid("dl_shade_in", [[(0.0, zt - t), (rt - t, zt - t)], [(rt - t, zt - t), (rb - t, zb)],
                                  [(rb - t, zb), (rb, zb)]], INNER)
    for o in (outer, inner):
        o.location = (cx, 0, 0)
        parts.append(o)
    parts.append(sphere("dl_bulb", 0.0186, BULB, (cx, 0, 0.375)))
    return join("lamp_desk", parts)


def export(o, name):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=OUT + name + ".fbx", use_selection=True, apply_unit_scale=True,
                             mesh_smooth_type="OFF", use_tspace=True, add_leaf_bones=False, bake_anim=False)
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    print(f"LAMPS {name}: {len(o.data.polygons)} faces, x {min(v.x for v in bb):.3f}..{max(v.x for v in bb):.3f} "
          f"y {min(v.y for v in bb):.3f}..{max(v.y for v in bb):.3f} z {min(v.z for v in bb):.3f}..{max(v.z for v in bb):.3f}, "
          f"materials {[m.name for m in o.data.materials]}")


fl = floor_lamp()
export(fl, "lamp_floor")
fl.hide_render = True
dl = desk_lamp()
export(dl, "lamp_desk")

# ------------------------------------------------------------------ preview renders to compare with the reference
scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.cycles.device = "CPU"
scene.render.resolution_x, scene.render.resolution_y = 900, 900
scene.world = bpy.data.worlds.new("w")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.55, 0.57, 1)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
for o, name, target, dist in ((fl, "lamp_floor", Vector((0, 0, 1.0)), 2.6), (dl, "lamp_desk", Vector((0.15, 0, 0.24)), 0.95)):
    fl.hide_render, dl.hide_render = o is not fl, o is not dl
    for i, el in enumerate((12, 50)):
        az = math.radians(35)
        e = math.radians(el)
        cam.location = target + Vector((dist * math.cos(e) * math.cos(az), -dist * math.cos(e) * math.sin(az), dist * math.sin(e)))
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = f"{OUT}{name}_{i}.png"
        bpy.ops.render.render(write_still=True)
