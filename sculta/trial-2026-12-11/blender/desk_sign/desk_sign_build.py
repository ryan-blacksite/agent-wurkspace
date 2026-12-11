"""desk_sign: executive desk nameplate, 'BLACKSITE LABS'. Blender 5.x headless.
Run: python desk_sign_build.py  -> desk_sign.glb + desk_sign.png next to this file."""
import bpy, bmesh, math, os
from mathutils import Matrix, Vector

OUT = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
TEXT = "BLACKSITE LABS"

# ---- dimensions (metres) ----
W, D = 0.250, 0.070            # base footprint
FOOT_H, BASE_H = 0.0012, 0.016
BASE_TOP = FOOT_H + BASE_H
PL_W, PL_T, PL_H, PL_SINK = 0.236, 0.008, 0.058, 0.009   # plate; visible height 58 mm
TILT = math.radians(-10)       # lean back
PIVOT = Vector((0, -0.004, BASE_TOP))
TXT_W, TXT_RAISE = 0.186, 0.0014

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def mat(name, col, metal, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    return m

M_BASE = mat("base_satin_black_anodised", (0.022, 0.023, 0.025), 1.0, 0.42)
M_PLATE = mat("plate_frosted_white_acrylic", (0.90, 0.91, 0.92), 0.0, 0.32)
M_TEXT = mat("letters_satin_graphite_metal", (0.045, 0.047, 0.05), 1.0, 0.36)
M_FOOT = mat("feet_black_rubber", (0.02, 0.02, 0.02), 0.0, 0.9)

def box(name, sx, sy, z0, z1, bevel=0.0, seg=4):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, z1 - z0), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, (z0 + z1) / 2), verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=seg,
                        profile=0.5, affect='EDGES', clamp_overlap=True)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    return ob

def finish(ob, m, angle=35):
    ob.data.materials.clear(); ob.data.materials.append(m)
    for p in ob.data.polygons: p.use_smooth = True
    ob.data.set_sharp_from_angle(angle=math.radians(angle))
    ob.data.update()

# transform from plate-local (upright, z=0 at base top, y=0 plate mid) to world
PLATE_M = Matrix.Translation(PIVOT) @ Matrix.Rotation(TILT, 4, 'X')

# ---- base with a real slot ----
base = box("base", W, D, FOOT_H, BASE_TOP, bevel=0.0022, seg=5)
cut = box("cutter", PL_W + 0.0006, PL_T + 0.0006, -PL_SINK - 0.0003, 0.03)
cut.data.transform(PLATE_M)
bpy.context.view_layer.objects.active = base
mod = base.modifiers.new("slot", 'BOOLEAN'); mod.object = cut; mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'
bpy.ops.object.modifier_apply(modifier="slot")
bpy.data.objects.remove(cut)
finish(base, M_BASE)

# ---- plate ----
plate = box("plate", PL_W, PL_T, -PL_SINK, PL_H, bevel=0.0009, seg=3)
plate.data.transform(PLATE_M)
finish(plate, M_PLATE)

# ---- raised 3D lettering ----
cu = bpy.data.curves.new("txt", 'FONT'); cu.body = TEXT
cu.font = bpy.data.fonts.load(FONT)
cu.align_x = 'CENTER'; cu.space_character = 1.14; cu.size = 1.0
tob = bpy.data.objects.new("lettering", cu); scene.collection.objects.link(tob)
bpy.context.view_layer.update()
cu.size = TXT_W / tob.dimensions.x
BV = 0.00013
cu.extrude = TXT_RAISE / 2 - BV; cu.bevel_depth = BV; cu.bevel_resolution = 2; cu.offset = -BV
cu.resolution_u = 16
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
me = bpy.data.meshes.new_from_object(tob.evaluated_get(dg))
bpy.data.objects.remove(tob)
letters = bpy.data.objects.new("lettering", me); scene.collection.objects.link(letters)
xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
cap_h = max(ys) - min(ys)
# centre, stand upright facing -Y, sit on plate front face (0.1 mm embedded)
me.transform(Matrix.Translation((-cx, -cy, -min(zs))))
me.transform(Matrix.Rotation(math.radians(90), 4, 'X'))
me.transform(Matrix.Translation((0, -PL_T / 2 + 0.0001, PL_H * 0.5)))
me.transform(PLATE_M)
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(me); bm.free()
finish(letters, M_TEXT, angle=40)

# ---- rubber feet ----
feet_me = bpy.data.meshes.new("feet"); bm = bmesh.new()
for sx in (-1, 1):
    for sy in (-1, 1):
        r = bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=0.006, radius2=0.006, depth=FOOT_H + 0.0004)
        bmesh.ops.translate(bm, vec=(sx * (W / 2 - 0.016), sy * (D / 2 - 0.014), (FOOT_H + 0.0004) / 2), verts=r["verts"])
bm.to_mesh(feet_me); bm.free()
feet = bpy.data.objects.new("feet", feet_me); scene.collection.objects.link(feet)
finish(feet, M_FOOT)

parts = [base, plate, letters, feet]
print("cap height mm:", cap_h * 1000, "tris:", sum(len(p.vertices) - 2 for o in parts for p in o.data.polygons))
for o in parts:
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    print(o.name, [round(min(v[i] for v in bb), 4) for i in range(3)], [round(max(v[i] for v in bb), 4) for i in range(3)])

# ---- export ----
bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = base
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "desk_sign.glb"), export_format='GLB',
                          use_selection=True, export_apply=True)

# ---- preview render (not exported) ----
desk = box("desk", 3, 3, -0.02, 0.0)
finish(desk, mat("desk_preview", (0.42, 0.43, 0.45), 0.0, 0.35))
w = bpy.data.worlds.new("w"); scene.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.56, 0.58, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.35

def area(name, loc, size, power, target=(0, 0, 0.03)):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = power
    o = bpy.data.objects.new(name, l); scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
area("key", (-0.45, -0.55, 0.60), 0.5, 45)
area("fill", (0.60, -0.35, 0.25), 0.6, 12)
area("rim", (0.15, 0.55, 0.45), 0.4, 25)

cam = bpy.data.cameras.new("cam"); cam.lens = 75; cam.sensor_width = 36
cam.dof.use_dof = False
co = bpy.data.objects.new("cam", cam); scene.collection.objects.link(co)
co.location = (0.20, -0.52, 0.20)
co.rotation_euler = (Vector((0, 0, 0.032)) - co.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = co
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 64
try: scene.cycles.use_denoising = True
except Exception: pass
scene.render.resolution_x, scene.render.resolution_y = 900, 700
scene.view_settings.view_transform = 'AgX'
scene.render.filepath = os.path.join(OUT, "desk_sign.png")
try:
    bpy.ops.render.render(write_still=True)
except Exception as e:
    scene.cycles.use_denoising = False
    bpy.ops.render.render(write_still=True)
