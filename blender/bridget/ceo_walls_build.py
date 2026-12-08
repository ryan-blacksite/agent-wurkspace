"""Ryan's office walls on Floor 1: oak slat panels on Taylor's side, grey wainscoting inside, a solid walnut door.

Ryan (2026-12-08): the wall between his office and Taylor's goes solid, "light wood panels on that wall on Taylors
side to spice up the entry to the CEO's office", and "grey Wainsboard on the bottom 3 feet of the solid walls" inside.

Measurements:
- Slat panels follow the common 600 x 2400 mm acoustic slat panel: 27 mm oak slats, 12 mm thick, 13 mm apart
  (40 mm pitch) on 9 mm black felt, 21 mm deep overall. Wikimedia Commons had no usable photo of one; the
  closest search hit (File:Wooden slat wall.jpg) is a weathered barn wall, so the sizes are the maker's standard.
  Two warm LED channels stand in for a slat each side of the door, as in Ryan's inspiration photo 1.
- Wainscoting: flat frame-and-panel (shaker) to 914 mm (3 ft): 140 mm baseboard, 90 mm stiles, a top rail and a
  rounded cap rail standing 32 mm off the wall. Frame-and-panel layout checked against
  File:Winchester College New Hall panelling window.jpg (stiles and rails framing recessed fields), kept out of the repo.
- Door: a flush 45 mm walnut leaf, 1080 x 2350 mm to fit the doorway, with a 600 mm matte black bar pull each side.

Each wall piece is built to its own length (in metres, measured from the level): it runs along +X from its origin,
its back is on the wall at y = 0 and its front faces -Y (Unreal local +Y after export).

Usage:  blender --background --factory-startup --python ceo_walls_build.py -- <work folder>
"""
import bpy, bmesh, math, sys
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1].rstrip("/\\") + "/"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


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


OAK = mat("oak", (0.62, 0.45, 0.28), 0.55)
FELT = mat("felt", (0.015, 0.015, 0.016), 0.95)
LED = mat("led", (1.0, 0.72, 0.42), 0.5, emit=12.0)
PAINT = mat("paint", (0.21, 0.21, 0.205), 0.45)
WALNUT = mat("walnut", (0.16, 0.085, 0.045), 0.5)
BLACK = mat("black", (0.02, 0.02, 0.022), 0.4, 0.6)


def new_obj(name, bm, material):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    o.data.materials.append(material)
    return o


def box(name, x0, x1, y0, y1, z0, z1, material, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect="EDGES", profile=0.5)
    return new_obj(name, bm, material)


def grain_uv(o, axis):
    me = o.data
    uvl = me.uv_layers.new(name="UVMap")
    A = Vector(axis).normalized()
    for poly in me.polygons:
        n = poly.normal
        if abs(n.dot(A)) > 0.7:
            B = A.cross(n).normalized() if A.cross(n).length > 1e-4 else Vector((0, 0, 1)).cross(A).normalized()
            C = n.cross(B).normalized()
        else:
            B, C = A, n.cross(A).normalized()
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = (co.dot(B), co.dot(C))


def plain_uv(o):
    me = o.data
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        a = max(range(3), key=lambda i: abs(poly.normal[i]))
        u, v = [(1, 2), (0, 2), (0, 1)][a]
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = (co[u], co[v])


def join(name, objs):
    for o in objs:
        if not o.data.uv_layers:
            plain_uv(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    return o


# ---------------------------------------------------------------- oak slat panel
PITCH, SLAT_W, FELT_D, SLAT_D = 0.040, 0.027, 0.009, 0.012


def slats(name, length, height, led_ends=()):
    """Felt backing the full length with slats centred on it; led_ends ('start'/'end') swaps the end slat for an
    LED channel."""
    parts = [box(name + "_felt", 0, length, -FELT_D, 0, 0, height, FELT)]
    n = int((length - 0.006) // PITCH)
    margin = (length - (n - 1) * PITCH - SLAT_W) / 2
    for i in range(n):
        x0 = margin + i * PITCH
        lit = (i == 0 and "start" in led_ends) or (i == n - 1 and "end" in led_ends)
        if lit:   # black aluminium channel with a warm diffuser strip
            parts.append(box(f"{name}_ch{i}", x0, x0 + SLAT_W, -FELT_D - 0.008, -FELT_D, 0, height, BLACK))
            parts.append(box(f"{name}_led{i}", x0 + 0.007, x0 + SLAT_W - 0.007, -FELT_D - 0.010, -FELT_D - 0.008,
                             0.01, height - 0.01, LED))
        else:
            s = box(f"{name}_s{i}", x0, x0 + SLAT_W, -FELT_D - SLAT_D, -FELT_D, 0, height, OAK, 0.0015)
            grain_uv(s, (0, 0, 1))
            parts.append(s)
    return join(name, parts)


# ---------------------------------------------------------------- grey shaker wainscoting, 3 ft
H = 0.9144
STILE, BACK, FRAME = 0.09, 0.012, 0.019


def wainscot(name, length):
    yb = -BACK
    yf = yb - FRAME
    parts = [box(name + "_back", 0, length, yb, 0, 0.0, H - 0.04, PAINT),
             box(name + "_base", 0, length, yb - 0.022, yb, 0.0, 0.14, PAINT, 0.003),
             box(name + "_rail_lo", 0, length, yf, yb, 0.14, 0.21, PAINT, 0.002),
             box(name + "_rail_hi", 0, length, yf, yb, 0.75, H - 0.04, PAINT, 0.002),
             box(name + "_cap", 0, length, yb - 0.032, 0, H - 0.04, H, PAINT, 0.008)]
    n = max(1, round((length - STILE) / (0.55 + STILE)))
    field = (length - (n + 1) * STILE) / n
    for i in range(n + 1):
        x0 = i * (field + STILE)
        parts.append(box(f"{name}_stile{i}", x0, x0 + STILE, yf, yb, 0.21, 0.75, PAINT, 0.002))
    return join(name, parts)


# ---------------------------------------------------------------- flush walnut door, origin bottom centre
def door():
    W, Hd, T = 1.08, 2.35, 0.045
    parts = [box("leaf", -W / 2, W / 2, -T / 2, T / 2, 0.0, Hd, WALNUT, 0.002)]
    grain_uv(parts[0], (0, 0, 1))
    x = W / 2 - 0.09
    for s in (-1, 1):          # bar pull on both faces, 60 cm long, 2.5 cm square, 4.5 cm off the leaf
        y_face = s * T / 2
        parts.append(box(f"bar{s}", x - 0.0125, x + 0.0125, y_face + s * 0.045 - 0.0125, y_face + s * 0.045 + 0.0125,
                         0.75, 1.35, BLACK, 0.002))
        for z in (0.80, 1.30):
            a, b = sorted((y_face, y_face + s * 0.04))
            parts.append(box(f"post{s}{z}", x - 0.007, x + 0.007, a, b, z - 0.007, z + 0.007, BLACK))
    return join("door", parts)


# lengths measured on the level (see unreal/Scripts/floor1_ceo_walls.py)
PANELS = {"slats_d14a": (0.92, 3.18, ("start",)), "slats_d14b": (0.955, 3.18, ("end",)),
          "slats_w15": (2.055, 3.18, ()), "slats_head": (1.14, 0.75, ()),
          "slats_eli": (6.40, 3.18, ("start", "end"))}     # Eli's west wall, stained walnut in Unreal
WAINSCOT = {"wains_w14": 8.59, "wains_w10": 4.35, "wains_w16": 0.80, "wains_d14a": 0.965,
            "wains_d14b": 1.025, "wains_w15": 2.135}

pieces = {}
for k, (l, h, leds) in PANELS.items():
    pieces[k] = slats(k, l, h, leds)
for k, l in WAINSCOT.items():
    pieces[k] = wainscot(k, l)
pieces["door"] = door()


def export(o, name):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    saved = o.location.copy()
    o.location = (0, 0, 0)
    bpy.ops.export_scene.fbx(filepath=OUT + name + ".fbx", use_selection=True, apply_unit_scale=True,
                             mesh_smooth_type="FACE", use_tspace=True, add_leaf_bones=False, bake_anim=False)
    o.location = saved
    print(f"CEOWALLS {name}: {len(o.data.polygons)} faces, dims {tuple(round(d, 3) for d in o.dimensions)}, "
          f"materials {[m.name for m in o.data.materials]}")


for name, o in pieces.items():
    export(o, name)

# ---------------------------------------------------------------- preview renders (Cycles)
scene.render.engine = "CYCLES"
scene.cycles.samples = 64
scene.cycles.device = "CPU"
scene.render.resolution_x, scene.render.resolution_y = 1000, 800
world = bpy.data.worlds.new("w"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.85, 0.86, 0.88, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.5
bpy.ops.mesh.primitive_plane_add(size=20)
bpy.context.active_object.data.materials.append(mat("floor", (0.3, 0.25, 0.2), 0.6))
wall_mat = mat("wall", (0.75, 0.74, 0.72), 0.8)
bpy.ops.object.light_add(type="AREA", location=(1.0, -3.0, 2.5))
key = bpy.context.active_object; key.data.energy = 500; key.data.size = 2.5
key.rotation_euler = (math.radians(60), 0, math.radians(20))
cam_data = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam); scene.camera = cam


def look(target, dist, yaw, pitch, lens=35):
    cam_data.lens = lens
    d = Vector((math.sin(math.radians(yaw)) * math.cos(math.radians(pitch)),
                -math.cos(math.radians(yaw)) * math.cos(math.radians(pitch)),
                math.sin(math.radians(pitch))))
    cam.location = Vector(target) + d * dist
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()


def render(name, show, target, dist, yaw, pitch, lens=35):
    for o in pieces.values():
        o.hide_render = True
    for o in show:
        o.hide_render = False
    look(target, dist, yaw, pitch, lens)
    scene.render.filepath = OUT + name + ".png"
    bpy.ops.render.render(write_still=True)


# entry wall mock-up: panel | open doorway with header panel | panel, on a plain wall
bpy.ops.mesh.primitive_cube_add(); wall = bpy.context.active_object
wall.scale = (1.6, 0.075, 1.6); wall.location = (0.95, 0.075, 1.6); wall.data.materials.append(wall_mat)
a, h, b = pieces["slats_d14a"], pieces["slats_head"], pieces["slats_d14b"]
a.location = (0, 0, 0); h.location = (0.98, 0, 2.43); b.location = (2.18, 0, 0)
d = pieces["door"]; d.location = (1.55, 0.3, 0); d.rotation_euler = (0, 0, math.radians(90))
render("r_entry", [a, h, b, d], (1.5, 0, 1.4), 4.6, 15, 8)
wall.hide_render = True
w = pieces["wains_w15"]; w.location = (0, 0, 0)
bpy.ops.mesh.primitive_cube_add(); wall2 = bpy.context.active_object
wall2.scale = (1.2, 0.05, 1.2); wall2.location = (1.07, 0.05, 1.2); wall2.data.materials.append(mat("wall2", (0.8, 0.8, 0.78), 0.8))
render("r_wainscot", [w], (1.07, 0, 0.55), 2.4, 25, 15)
print("CEOWALLS renders done")
