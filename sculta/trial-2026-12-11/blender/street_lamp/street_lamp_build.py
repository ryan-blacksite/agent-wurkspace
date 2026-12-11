"""Modern 8 m LED street light. Run: bpyenv/bin/python street_lamp_build.py
Writes street_lamp.glb and street_lamp.png next to this script."""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Matrix, Vector

OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = scene.collection

# ---------------- materials ----------------
def mat(name, color, metallic, rough, emit=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m

M_POLE  = mat("PowderCoat_DarkGrey", (0.045, 0.048, 0.052), 0.35, 0.42)
M_HEAD  = mat("PowderCoat_Graphite", (0.030, 0.032, 0.035), 0.40, 0.38)
M_GALV  = mat("Galvanised_Steel",    (0.52, 0.53, 0.54),    0.90, 0.48)
M_BOLT  = mat("Stainless_Bolt",      (0.70, 0.70, 0.71),    1.00, 0.30)
M_BLACK = mat("Bezel_Black",         (0.012, 0.012, 0.013), 0.10, 0.50)
M_LENS  = mat("LED_Lens_Emissive",   (0.95, 0.95, 0.93),    0.00, 0.15, (1.0, 0.95, 0.86), 12.0)
M_SENS  = mat("Photocell_SmokedCap", (0.06, 0.065, 0.075),  0.00, 0.12)

# ---------------- helpers ----------------
def finish(bm, name, material, xf=None, sharp=35, bevel=0.0, bevel_seg=3):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if xf is not None:
        bmesh.ops.transform(bm, matrix=xf, verts=bm.verts)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    me.materials.append(material)
    if bevel:
        md = ob.modifiers.new("Bevel", 'BEVEL')
        md.width = bevel; md.segments = bevel_seg
        md.limit_method = 'ANGLE'; md.angle_limit = math.radians(30)
        md.harden_normals = True
        dg = bpy.context.evaluated_depsgraph_get()
        new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        ob.modifiers.clear(); ob.data = new; bpy.data.meshes.remove(me); me = new
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(sharp))
    return ob

def revolve(profile, name, material, segs=64, xf=None, sharp=35):
    """profile: list of (radius, z). r==0 ends are closed with a fan."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r <= 1e-9:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs),
                                        r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            if len(a) == 1 and len(b) == 1: continue
            if len(a) == 1:   bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1: bm.faces.new((a[i], a[j], b[0]))
            else:             bm.faces.new((a[i], a[j], b[j], b[i]))
    return finish(bm, name, material, xf, sharp)

def rrect_pts(w, d, r, n=10):
    pts = []
    for cx, cy, a0 in ((w/2-r, d/2-r, 0), (-w/2+r, d/2-r, 90), (-w/2+r, -d/2+r, 180), (w/2-r, -d/2+r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def slab(outline_bot, outline_top, z0, z1, name, material, xf=None, bevel=0.0, bevel_seg=3):
    """extruded (optionally tapered) outline with ngon caps."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y, z0)) for x, y in outline_bot]
    b = [bm.verts.new((x, y, z1)) for x, y in outline_top]
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(a[::-1]); bm.faces.new(b)
    return finish(bm, name, material, xf, 35, bevel, bevel_seg)

def sweep(path, radii, name, material, segs=40):
    """tube along a path lying in the YZ plane."""
    bm = bmesh.new()
    rings = []
    for k, (p, r) in enumerate(zip(path, radii)):
        t = (Vector(path[min(k + 1, len(path) - 1)]) - Vector(path[max(k - 1, 0)])).normalized()
        n1 = Vector((1, 0, 0)); n2 = t.cross(n1)
        rings.append([bm.verts.new(Vector(p) + r * (math.cos(2*math.pi*i/segs) * n1 + math.sin(2*math.pi*i/segs) * n2))
                      for i in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1][::-1])
    return finish(bm, name, material)

# ---------------- dimensions ----------------
PLATE = 0.42; PLATE_T = 0.025
POLE_Z0 = 0.20; POLE_TOP = 7.69
R_BOT = 0.095; R_TOP = 0.055
def pole_r(z): return R_BOT + (R_TOP - R_BOT) * (z - POLE_Z0) / (POLE_TOP - POLE_Z0)

# ---------------- base plate + anchors ----------------
o = rrect_pts(PLATE, PLATE, 0.035)
slab(o, o, 0.0, PLATE_T, "BasePlate", M_GALV, bevel=0.003, bevel_seg=2)
for sx in (-1, 1):
    for sy in (-1, 1):
        T = Matrix.Translation((sx * 0.155, sy * 0.155, PLATE_T))
        revolve([(0, 0), (0.026, 0), (0.026, 0.004), (0, 0.004)], "Washer", M_BOLT, 32, T)
        rot = Matrix.Rotation(math.radians(17 * sx + 9 * sy), 4, 'Z')
        hexo = [(0.019 * math.cos(math.radians(60 * i)), 0.019 * math.sin(math.radians(60 * i))) for i in range(6)]
        slab(hexo, hexo, 0.004, 0.022, "AnchorNut", M_BOLT, T @ rot, bevel=0.0015, bevel_seg=2)
        revolve([(0, 0.022), (0.011, 0.022), (0.011, 0.036), (0.009, 0.039), (0, 0.039)], "AnchorStud", M_BOLT, 24, T)

# ---------------- bolt cover / collar (two-piece shroud) ----------------
revolve([(0.150, PLATE_T), (0.152, PLATE_T + 0.004), (0.152, 0.070), (0.149, 0.078),
         (0.112, 0.168), (0.106, 0.180), (0.104, 0.200), (0.0975, 0.204), (0.0965, 0.204)],
        "BoltCover", M_POLE, 72)
# split seam + set screws on the cover
for s in (-1, 1):
    T = Matrix.Translation((s * 0.1525, 0, 0.048)) @ Matrix.Rotation(math.radians(90 * s), 4, 'Y')
    revolve([(0, 0), (0.007, 0), (0.007, 0.003), (0.0055, 0.0045), (0, 0.0045)], "CoverScrew", M_BOLT, 20, T)

# ---------------- tapered pole ----------------
revolve([(pole_r(POLE_Z0), POLE_Z0 - 0.02), (pole_r(POLE_Z0), POLE_Z0), (R_TOP, POLE_TOP)], "Pole", M_POLE, 72)

# access (hand-hole) door on the front (-Y), flush-proud curved panel
def door(z0, z1, half_deg, proud, name, material, n=14):
    bm = bmesh.new()
    zs = [z0, z1]
    def ring(z, off):
        r = pole_r(z) + off
        return [bm.verts.new((r * math.sin(math.radians(a)), -r * math.cos(math.radians(a)), z))
                for a in np.linspace(-half_deg, half_deg, n)]
    ob_, ot_ = ring(z0, proud), ring(z1, proud)
    ib_, it_ = ring(z0, -0.002), ring(z1, -0.002)
    for i in range(n - 1):
        bm.faces.new((ob_[i], ob_[i+1], ot_[i+1], ot_[i]))
        bm.faces.new((ib_[i], ib_[i+1], ob_[i+1], ob_[i]))
        bm.faces.new((ot_[i], ot_[i+1], it_[i+1], it_[i]))
    bm.faces.new((ib_[0], ob_[0], ot_[0], it_[0]))
    bm.faces.new((ob_[-1], ib_[-1], it_[-1], ot_[-1]))
    return finish(bm, name, material, bevel=0.0012, bevel_seg=2)
door(0.55, 0.95, 30, 0.0035, "AccessDoor", M_POLE)
for z in (0.585, 0.915):   # tamper-proof door screws
    T = Matrix.Translation((0, -(pole_r(z) + 0.0035), z)) @ Matrix.Rotation(math.radians(90), 4, 'X')
    revolve([(0, 0), (0.006, 0), (0.006, 0.002), (0.0045, 0.0032), (0, 0.0032)], "DoorScrew", M_BOLT, 20, T)

# ---------------- top sleeve + cap ----------------
SL0 = POLE_TOP - 0.44
revolve([(pole_r(SL0) + 0.001, SL0), (0.066, SL0 + 0.012), (0.066, POLE_TOP + 0.030),
         (0.064, POLE_TOP + 0.040), (0.050, POLE_TOP + 0.052), (0.020, POLE_TOP + 0.060), (0, POLE_TOP + 0.061)],
        "PoleCap", M_POLE, 64)
for z in (SL0 + 0.05, POLE_TOP - 0.03):   # grub screws clamping the arm spigot
    T = Matrix.Translation((0.066, 0, z)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    revolve([(0, 0), (0.006, 0), (0.006, 0.002), (0.0045, 0.003), (0, 0.003)], "CapScrew", M_BOLT, 20, T)

# ---------------- slim curved arm (toward -Y) ----------------
TILT = math.radians(10)            # arm/head up-tilt
R_ARM = 0.036
ARC_R = 0.55
z_c = POLE_TOP - 0.30              # arm springs from the sleeve side, sweeping up and out
y_s = -0.060                       # start just inside sleeve wall
path = [(0, y_s + 0.03, z_c - 0.02), (0, y_s, z_c)]
# start: heading mostly outward/upward at 35 deg above horizontal... build as arc from angle a0 to 90-TILT
a0 = math.radians(20)              # tangent direction measured from vertical: starts 20deg off vertical? no:
# param: centre C=(y_s - ARC_R*cos(a0), z_c - ARC_R*sin(a0)); point(a) = C + ARC_R*(cos a, sin a), tangent = (-sin a, cos a)
Cy = y_s - ARC_R * math.cos(a0); Cz = z_c - ARC_R * math.sin(a0)
a1 = math.pi / 2 - TILT
N = 28
path = [(0, Cy + ARC_R * math.cos(a0) + 0.05 * math.sin(a0), Cz + ARC_R * math.sin(a0) - 0.05 * math.cos(a0))]
for i in range(N + 1):
    a = a0 + (a1 - a0) * i / N
    path.append((0, Cy + ARC_R * math.cos(a), Cz + ARC_R * math.sin(a)))
D = Vector((0, -math.cos(TILT), math.sin(TILT)))       # arm direction at the tip
tip_arc = Vector(path[-1])
STRAIGHT = 0.62
for i in range(1, 5):
    path.append(tuple(tip_arc + D * STRAIGHT * i / 4))
ARM_END = Vector(path[-1])
sweep(path, [R_ARM] * len(path), "Arm", M_POLE, 40)
# saddle bracket where the arm leaves the pole
Tb = Matrix.Translation(path[1]) @ Matrix.Rotation(-(math.pi / 2 - a0) + math.pi, 4, 'X')
p0 = Vector(path[1]); d0 = (Vector(path[2]) - Vector(path[1])).normalized()
Rb = Matrix.Translation(p0) @ d0.to_track_quat('Z', 'X').to_matrix().to_4x4()
revolve([(0.050, -0.015), (0.050, 0.045), (0.046, 0.055), (R_ARM + 0.001, 0.060)], "ArmSocket", M_POLE, 48, Rb)

# ---------------- LED head ----------------
HL, HW, HT = 0.70, 0.30, 0.055     # length (along arm), width, thickness
NECK = 0.10
# head local frame: origin at arm end, local -Y along arm direction, local Z "up" of head
H = Matrix.Translation(ARM_END) @ Matrix.Rotation(-TILT, 4, 'X')
# neck clamp sleeve around the arm end
revolve([(R_ARM + 0.001, -0.14), (0.047, -0.13), (0.047, 0.02)], "HeadNeck", M_HEAD, 48,
        H @ Matrix.Rotation(math.radians(90), 4, 'X'))
for y in (0.105, 0.045):
    T = H @ Matrix.Translation((0, y, 0.047))
    revolve([(0, 0), (0.006, 0), (0.006, 0.0025), (0.0045, 0.0035), (0, 0.0035)], "NeckScrew", M_BOLT, 20, T)
yc = -(HL / 2 - 0.01)
C = Matrix.Translation((0, yc, 0))
# main body: slightly tapered slab (top smaller than bottom), big corner radii
bot = rrect_pts(HW, HL, 0.070, 12); top = rrect_pts(HW - 0.03, HL - 0.03, 0.058, 12)
slab(bot, top, -HT / 2, HT / 2, "HeadBody", M_HEAD, H @ C, bevel=0.007, bevel_seg=4)
# raised driver/gear housing at the rear of the head
bot = rrect_pts(0.19, 0.26, 0.045, 10); top = rrect_pts(0.165, 0.235, 0.036, 10)
slab(bot, top, HT / 2 - 0.002, HT / 2 + 0.026, "DriverHousing", M_HEAD,
     H @ Matrix.Translation((0, -0.165, 0)), bevel=0.006, bevel_seg=4)
# heat-sink fins on the front half of the top
for i in range(9):
    x = -0.10 + 0.025 * i
    f = rrect_pts(0.006, 0.30, 0.0025, 4)
    slab(f, f, HT / 2 - 0.002, HT / 2 + 0.012, "CoolingFin", M_HEAD,
         H @ Matrix.Translation((x, -0.475, 0)), bevel=0.0)
# photocell (twist-lock) on the driver housing
revolve([(0.030, 0), (0.030, 0.006), (0.036, 0.008), (0.036, 0.034), (0.032, 0.042), (0, 0.044)],
        "Photocell", M_SENS, 40, H @ Matrix.Translation((0, -0.165, HT / 2 + 0.026)))
# underside: black bezel frame, emissive lens, lens retaining screws
LZ = -HT / 2
bz = rrect_pts(0.250, 0.500, 0.030, 10)
slab(bz, bz, LZ - 0.004, LZ + 0.002, "LensBezel", M_BLACK, H @ Matrix.Translation((0, -0.400, 0)), bevel=0.0015, bevel_seg=2)
lz = rrect_pts(0.218, 0.468, 0.018, 10)
slab(lz, lz, LZ - 0.0065, LZ, "Lens", M_LENS, H @ Matrix.Translation((0, -0.400, 0)), bevel=0.0015, bevel_seg=2)
for sx in (-1, 1):
    for y in (-0.165, -0.400, -0.635):
        T = H @ Matrix.Translation((sx * 0.1175, y, LZ - 0.004)) @ Matrix.Rotation(math.pi, 4, 'X')
        revolve([(0, 0), (0.004, 0), (0.004, 0.0012), (0.003, 0.002), (0, 0.002)], "LensScrew", M_BOLT, 16, T)

# ---------------- join same-named parts, parent to a root ----------------
groups = {}
for ob in list(col.objects):
    groups.setdefault(ob.name.split('.')[0], []).append(ob)
root = bpy.data.objects.new("street_lamp", None); col.objects.link(root)
for name, obs in groups.items():
    if len(obs) > 1:
        bpy.ops.object.select_all(action='DESELECT')
        for o_ in obs: o_.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        bpy.ops.object.join()
    obs[0].name = name; obs[0].data.name = name
    obs[0].parent = root

bpy.context.view_layer.update()
zs = [(o_.matrix_world @ Vector(c)).z for o_ in col.objects if o_.type == 'MESH' for c in o_.bound_box]
ys = [(o_.matrix_world @ Vector(c)).y for o_ in col.objects if o_.type == 'MESH' for c in o_.bound_box]
tris = sum(len(p.vertices) - 2 for o_ in col.objects if o_.type == 'MESH' for p in o_.data.polygons)
print("HEIGHT %.3f  Y %.3f..%.3f  TRIS %d  ARM_END %s" % (max(zs), min(ys), max(ys), tris, tuple(ARM_END)))

bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "street_lamp.glb"), export_format='GLB',
                          use_selection=True, export_apply=True, export_yup=True)

# ---------------- preview render (not exported) ----------------
if os.environ.get("NO_RENDER"): raise SystemExit
g = bpy.data.meshes.new("ground"); bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=60); bm.to_mesh(g); bm.free()
gob = bpy.data.objects.new("ground", g); col.objects.link(gob)
g.materials.append(mat("ground", (0.36, 0.36, 0.37), 0.0, 0.85))
w = bpy.data.worlds.new("w"); scene.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.62, 0.64, 0.67, 1); bg.inputs[1].default_value = 0.9
sun = bpy.data.lights.new("sun", 'SUN'); sun.energy = 3.0; sun.angle = math.radians(6)
so = bpy.data.objects.new("sun", sun); col.objects.link(so)
so.rotation_euler = (math.radians(52), 0, math.radians(-35))
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.view_settings.view_transform = 'Filmic' if 'Filmic' in [i.identifier for i in bpy.types.ColorManagedViewSettings.bl_rna.properties['view_transform'].enum_items] else 'AgX'
cam = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", cam); col.objects.link(co); scene.camera = co

def shot(pos, target, lens, w_, h_, fn):
    co.location = pos; cam.lens = lens
    co.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    scene.render.resolution_x = w_; scene.render.resolution_y = h_
    scene.render.filepath = os.path.join(OUT, fn); bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(scene.render.filepath)
    a = np.empty(w_ * h_ * 4, dtype=np.float32); im.pixels.foreach_get(a)
    return a.reshape(h_, w_, 4)

A = shot((13.5, -9.0, 2.2), (0, -0.45, 4.35), 50, 380, 700, "_full.png")
hc = ARM_END + Vector((0, -0.25, -0.05))
B = shot(hc + Vector((1.9, -1.5, -0.95)), hc, 50, 520, 350, "_head.png")
Cc = shot((0.95, -1.35, 0.75), (0, 0, 0.36), 40, 520, 350, "_base.png")
sheet = np.concatenate([A, np.concatenate([Cc, B], axis=0)], axis=1)   # rows are bottom-up
img = bpy.data.images.new("sheet", 900, 700); img.pixels.foreach_set(sheet.ravel())
img.filepath_raw = os.path.join(OUT, "street_lamp.png"); img.file_format = 'PNG'; img.save()
for f in ("_full.png", "_head.png", "_base.png"): os.remove(os.path.join(OUT, f))
