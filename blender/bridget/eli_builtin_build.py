"""Eli's feature wall, Floor 1 (2026-12-08). Ryan: "Make a solid wall behind Elis desk with something like this behind
his wall." His photo (described by the relaying session): a full-height built-in of dark walnut and matte black;
the upper half open shelving with warm LED strips under every shelf holding books, ceramic vases, a small plant, a
bronze horse sculpture and a bowl; the lower third closed cabinets, mostly matte black doors with a couple of walnut
ones and slim black pulls; on one side a tall dark marble panel edged by a vertical warm LED strip.

Sizes follow a standard built-in wall unit: 45 cm deep base cabinets to 95 cm with a walnut top, 32 cm deep open
shelves above at about 45 cm spacing, 3 cm walnut shelves with a LED strip under the front edge, three bays.
The horse is a stylised bronze horse-head bust on a black block, the usual decor-shop form (about 30 cm).

Pieces (front -Y, origin on the floor at the back-left corner for the built-in, base centre for decor):
  eli_builtin  318 x 45 x 318 cm      vase_tall, vase_round, horse
Usage:  blender --background --factory-startup --python eli_builtin_build.py -- <work folder>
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


WALNUT = mat("walnut", (0.16, 0.085, 0.045), 0.5)
BLACK = mat("black", (0.02, 0.02, 0.022), 0.6)
LED = mat("led", (1.0, 0.72, 0.42), 0.5, emit=10)
CERAMIC = mat("ceramic", (0.75, 0.72, 0.66), 0.35)
CERAMIC2 = mat("ceramic_dark", (0.06, 0.06, 0.065), 0.4)
BRONZE = mat("bronze", (0.45, 0.28, 0.12), 0.35, 1.0)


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


def lathe(name, profile, material, segs=40, at=(0, 0, 0)):
    bm = bmesh.new()
    rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        rings.append([bm.verts.new((at[0] + r * math.cos(a), at[1] + r * math.sin(a), at[2] + z)) for r, z in profile])
    for i in range(segs):
        A, B = rings[i], rings[(i + 1) % segs]
        for j in range(len(profile) - 1):
            bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
    for idx in (0, len(profile) - 1):
        if profile[idx][0] > 1e-5:
            bm.faces.new([rings[i][idx] for i in range(segs)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = new_obj(name, bm, material)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def blob(name, center, radii, rot_x, material, segs=24):
    """An ellipsoid (radii x, y, z) tilted about X."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=segs // 2, radius=1.0)
    c, s = math.cos(rot_x), math.sin(rot_x)
    for v in bm.verts:
        x, y, z = v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2]
        y, z = y * c - z * s, y * s + z * c
        v.co = Vector((center[0] + x, center[1] + y, center[2] + z))
    o = new_obj(name, bm, material)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def loft(name, keys, material, segs=28, sub=6):
    """Elliptical sections along a Catmull-Rom path in the YZ plane; keys = (y, z, half-width x, half-depth)."""
    def cr(a, b, c, d, t):
        return tuple(0.5 * (2 * b[i] + (-a[i] + c[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t
                            + (-a[i] + 3 * b[i] - 3 * c[i] + d[i]) * t ** 3) for i in range(4))
    k = [keys[0]] + list(keys) + [keys[-1]]
    pts = []
    for i in range(1, len(k) - 2):
        for s in range(sub):
            pts.append(cr(k[i - 1], k[i], k[i + 1], k[i + 2], s / sub))
    pts.append(keys[-1])
    bm = bmesh.new()
    rings = []
    for i, (y, z, rx, ry) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        ty, tz = b[0] - a[0], b[1] - a[1]
        L = math.hypot(ty, tz) or 1
        ny, nz = -tz / L, ty / L
        rings.append([bm.verts.new((rx * math.cos(2 * math.pi * j / segs),
                                    y + ry * math.sin(2 * math.pi * j / segs) * ny,
                                    z + ry * math.sin(2 * math.pi * j / segs) * nz)) for j in range(segs)])
    for i in range(len(rings) - 1):
        for j in range(segs):
            bm.faces.new((rings[i][j], rings[i][(j + 1) % segs], rings[i + 1][(j + 1) % segs], rings[i + 1][j]))
    bm.faces.new(rings[0][::-1])
    tip = bm.verts.new((0, pts[-1][0] - 0.006, pts[-1][1] - 0.004))
    for j in range(segs):
        bm.faces.new((rings[-1][j], rings[-1][(j + 1) % segs], tip))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = new_obj(name, bm, material)
    for poly in o.data.polygons:
        poly.use_smooth = True
    return o


def plain_uv(o):
    me = o.data
    if me.uv_layers:
        return
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        a = max(range(3), key=lambda i: abs(poly.normal[i]))
        u, v = [(1, 2), (0, 2), (0, 1)][a]
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = (co[u], co[v])


def join(name, objs):
    for o in objs:
        plain_uv(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    return o


# ---------------------------------------------------------------- the built-in, 3.18 wide, back on the wall at y = 0
W, H = 3.18, 3.18
BASE_D, BASE_H, SHELF_D = 0.45, 0.95, 0.32
SHELVES = (1.42, 1.88, 2.34, 2.80)
BAYS = 3


def builtin():
    p = [box("back", 0, W, -0.02, 0, 0, H, BLACK),
         box("plinth", 0.01, W - 0.01, -BASE_D + 0.05, -0.02, 0, 0.08, BLACK),
         box("carcass", 0, W, -BASE_D + 0.02, -0.02, 0.08, BASE_H - 0.03, BLACK),
         box("top", -0.005, W + 0.005, -BASE_D - 0.005, -0.02, BASE_H - 0.03, BASE_H, WALNUT, 0.003),
         box("crown", 0, W, -SHELF_D, -0.02, H - 0.04, H, WALNUT, 0.002)]
    # six doors: black, walnut, black | black, walnut, black
    n = 6
    dw = W / n
    for i in range(n):
        x0 = i * dw + 0.002
        m = WALNUT if i in (1, 4) else BLACK
        p.append(box(f"door{i}", x0, x0 + dw - 0.004, -BASE_D - 0.002, -BASE_D + 0.02, 0.085, BASE_H - 0.035, m, 0.002))
        px = x0 + (dw - 0.03 if i % 2 == 0 else 0.03)       # slim vertical pulls at the meeting edges
        p.append(box(f"pull{i}", px - 0.006, px + 0.006, -BASE_D - 0.02, -BASE_D - 0.002, 0.55, 0.85, BLACK))
    # bay sides (walnut) from the counter to the crown
    for i in range(BAYS + 1):
        x = i * (W - 0.03) / BAYS
        p.append(box(f"side{i}", x, x + 0.03, -SHELF_D, -0.02, BASE_H, H - 0.04, WALNUT, 0.002))
    for z in SHELVES:
        if z > H - 0.1:
            continue
        p.append(box(f"shelf{z}", 0.03, W - 0.03, -SHELF_D, -0.02, z - 0.03, z, WALNUT, 0.002))
        p.append(box(f"led{z}", 0.04, W - 0.04, -SHELF_D + 0.015, -SHELF_D + 0.03, z - 0.033, z - 0.03, LED))
    # a strip under the crown too, to light the top shelf
    p.append(box("led_top", 0.04, W - 0.04, -SHELF_D + 0.015, -SHELF_D + 0.03, H - 0.043, H - 0.04, LED))
    return join("eli_builtin", p)


def vase_tall():
    prof = [(0, 0), (0.05, 0), (0.07, 0.08), (0.075, 0.16), (0.05, 0.26), (0.03, 0.31), (0.035, 0.34), (0.028, 0.34),
            (0.024, 0.31), (0, 0.30)]
    return join("vase_tall", [lathe("v", prof, CERAMIC)])


def vase_round():
    prof = [(0, 0), (0.05, 0), (0.09, 0.05), (0.1, 0.1), (0.08, 0.16), (0.04, 0.19), (0.04, 0.2), (0.033, 0.2), (0, 0.17)]
    return join("vase_round", [lathe("v", prof, CERAMIC2)])


def horse():
    """Stylised bronze horse-head bust: arched neck, long head tipped down, small ears, a mane ridge, on a block."""
    p = [box("block", -0.06, 0.06, -0.06, 0.06, 0.0, 0.08, BLACK, 0.003)]
    # one smooth loft along the neck-and-head line (y, z, half-width, half-depth); -Y is the front
    keys = [(0.018, 0.07, 0.034, 0.055), (0.014, 0.13, 0.030, 0.050), (0.002, 0.18, 0.026, 0.046),
            (-0.018, 0.222, 0.024, 0.044), (-0.042, 0.250, 0.024, 0.046), (-0.072, 0.246, 0.022, 0.040),
            (-0.100, 0.222, 0.020, 0.032), (-0.124, 0.195, 0.018, 0.026), (-0.140, 0.176, 0.017, 0.023),
            (-0.150, 0.163, 0.010, 0.013)]
    p.append(loft("neckhead", keys, BRONZE))
    # mane: a thin fin along the back of the neck
    mane = [(0.05, 0.08, 0.006, 0.012), (0.046, 0.14, 0.007, 0.016), (0.03, 0.2, 0.007, 0.016),
            (0.012, 0.238, 0.005, 0.012)]
    p.append(loft("mane", mane, BRONZE))
    for s in (-1, 1):
        p.append(blob(f"ear{s}", (0.013 * s, -0.03, 0.285), (0.007, 0.01, 0.024), -0.25, BRONZE, 12))
    return join("horse", p)


pieces = {"eli_builtin": builtin(), "vase_tall": vase_tall(), "vase_round": vase_round(), "horse": horse()}


def export(o, name):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=OUT + name + ".fbx", use_selection=True, apply_unit_scale=True,
                             mesh_smooth_type="FACE", use_tspace=True, add_leaf_bones=False, bake_anim=False)
    print(f"ELIBI {name}: {len(o.data.polygons)} faces, dims {tuple(round(d, 3) for d in o.dimensions)}, "
          f"materials {[m.name for m in o.data.materials]}")


for name, o in pieces.items():
    export(o, name)

# ---------------------------------------------------------------- preview
scene.render.engine = "CYCLES"
scene.cycles.samples = 64
scene.render.resolution_x, scene.render.resolution_y = 1000, 900
world = bpy.data.worlds.new("w"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.15
bpy.ops.mesh.primitive_plane_add(size=20)
bpy.context.active_object.data.materials.append(mat("floor", (0.3, 0.25, 0.2), 0.6))
bpy.ops.object.light_add(type="AREA", location=(1.6, -3.0, 2.0))
key = bpy.context.active_object; key.data.energy = 250; key.data.size = 3
key.rotation_euler = (math.radians(70), 0, 0)
b = pieces["eli_builtin"]
for k, (x, z) in {"vase_tall": (0.4, 1.42), "vase_round": (1.4, 1.88), "horse": (2.5, 1.42)}.items():
    pieces[k].location = (x, -0.16, z)
cam_data = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam); scene.camera = cam
cam_data.lens = 28
cam.location = (2.2, -4.2, 1.6)
cam.rotation_euler = (Vector((1.59, 0, 1.55)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.render.filepath = OUT + "r_builtin.png"
bpy.ops.render.render(write_still=True)
pieces["horse"].location = (0, 0, 0)
for k in ("eli_builtin", "vase_tall", "vase_round"):
    pieces[k].hide_render = True
cam.location = (0.6, -0.3, 0.25)
cam.rotation_euler = (Vector((0, -0.04, 0.17)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam_data.lens = 50
scene.render.filepath = OUT + "r_horse.png"
bpy.ops.render.render(write_still=True)
print("ELIBI renders done")
