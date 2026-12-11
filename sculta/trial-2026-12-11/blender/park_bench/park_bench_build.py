"""Modern plaza bench - Blender headless build. Run: bpyenv/bin/python park_bench_build.py
Units metres, origin on ground at footprint centre, front faces -Y, length along X."""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix

OUT = os.path.dirname(os.path.abspath(__file__))
RENDER = "--no-render" not in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------------- dimensions ----------------
L = 1.80                 # overall length
SEAT_H = 0.45
SL_W, SL_T, SL_GAP, N_SEAT = 0.075, 0.035, 0.015, 5
BS_W, BS_T, N_BACK = 0.085, 0.030, 3
CAP = 0.003              # plastic end cap thickness
BAR_T, BAR_W = 0.014, 0.080   # flat steel bar: thickness in profile plane, width along X
FRAME_X = (-0.74, 0.0, 0.74)
Y_FRONT = -0.24          # seat front edge
LOOP_Y0, LOOP_Y1 = -0.236, 0.200
TILT = math.radians(12)

# ---------------- helpers ----------------
def rounded_path(pts, r, closed, seg=10):
    out = []
    n = len(pts)
    for i in range(n):
        p = Vector(pts[i])
        if not closed and i in (0, n - 1):
            out.append(p); continue
        a = (Vector(pts[i - 1]) - p).normalized()
        b = (Vector(pts[(i + 1) % n]) - p).normalized()
        ang = a.angle(b)
        d = r / math.tan(ang / 2)
        p0, p1 = p + a * d, p + b * d
        c = p + (a + b).normalized() * (r / math.sin(ang / 2))
        v0, v1 = p0 - c, p1 - c
        sweep = v0.angle(v1)
        sign = 1 if v0.x * v1.y - v0.y * v1.x > 0 else -1
        for k in range(seg + 1):
            t = sign * sweep * k / seg
            cs, sn = math.cos(t), math.sin(t)
            out.append(c + Vector((v0.x * cs - v0.y * sn, v0.x * sn + v0.y * cs)))
    return out

def flat_bar(bm, path, closed, xc):
    """Sweep a BAR_T x BAR_W rectangle along a (y,z) path."""
    n = len(path); rings = []
    for i in range(n):
        if closed:
            t = (path[(i + 1) % n] - path[i - 1]).normalized()
        else:
            t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        nr = Vector((-t.y, t.x))
        a, b = path[i] - nr * BAR_T / 2, path[i] + nr * BAR_T / 2
        x0, x1 = xc - BAR_W / 2, xc + BAR_W / 2
        rings.append([bm.verts.new((x, q.x, q.y)) for x, q in ((x0, a), (x0, b), (x1, b), (x1, a))])
    for i in range(n if closed else n - 1):
        r0, r1 = rings[i], rings[(i + 1) % n]
        for k in range(4):
            bm.faces.new((r0[k], r0[(k + 1) % 4], r1[(k + 1) % 4], r1[k]))
    if not closed:
        bm.faces.new(rings[0]); bm.faces.new(rings[-1])

def rr_profile(w, t, r, seg=8):
    pts = []
    for cx, cy, a0 in ((w/2-r, t/2-r, 0), (-w/2+r, t/2-r, 90), (-w/2+r, -t/2+r, 180), (w/2-r, -t/2+r, 270)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90 * k / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def extrude_profile(bm, prof, centre, u, stations):
    """prof in (u,v); centre,(u) in (y,z); stations = [(x, scale_inset)] list."""
    u = Vector(u).normalized(); v = Vector((-u.y, u.x)); c = Vector(centre)
    rings = []
    for x, inset in stations:
        ring = []
        for pu, pv in prof:
            # inset: shrink toward centre by a fixed distance (approx. chamfer)
            lu = pu - math.copysign(min(inset, abs(pu)), pu)
            lv = pv - math.copysign(min(inset, abs(pv)), pv)
            q = c + u * lu + v * lv
            ring.append(bm.verts.new((x, q.x, q.y)))
        rings.append(ring)
    m = len(prof)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(m):
            bm.faces.new((r0[k], r0[(k + 1) % m], r1[(k + 1) % m], r1[k]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1])

def lathe(bm, prof, pos, axis, seg=24):
    """prof = [(radius, height)] revolved about local Z, placed at pos with Z -> axis."""
    rot = Vector((0, 0, 1)).rotation_difference(Vector(axis).normalized()).to_matrix()
    pos = Vector(pos); rings = []
    for r, h in prof:
        rings.append([bm.verts.new(pos + rot @ Vector((r * math.cos(2*math.pi*k/seg), r * math.sin(2*math.pi*k/seg), h)))
                      for k in range(seg)])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((r0[k], r0[(k + 1) % seg], r1[(k + 1) % seg], r1[k]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1])

def button_head(bm, pos, axis, r=0.0065):
    # washer, domed head, socket recess
    prof = [(r*1.45, 0), (r*1.45, 0.0012), (r*1.02, 0.0012)]
    hh = 0.0036
    for k in range(1, 7):
        a = math.radians(90 * k / 6 * 0.8)
        prof.append((r * math.cos(a) , 0.0012 + hh * math.sin(a) / math.sin(math.radians(72))))
    prof += [(r*0.42, 0.0012 + hh), (r*0.40, 0.0012 + hh - 0.0022), (0.0004, 0.0012 + hh - 0.0022)]
    lathe(bm, prof, pos, axis, 24)

def hex_anchor(bm, pos):
    lathe(bm, [(0.017, 0), (0.017, 0.0025), (0.0105, 0.0025)], pos, (0, 0, 1), 28)          # washer
    p = Vector(pos) + Vector((0, 0, 0.0025))
    lathe(bm, [(0.0105, 0), (0.0105, 0.0072), (0.0092, 0.0085), (0.0004, 0.0085)], p, (0, 0, 1), 6)  # hex head
    lathe(bm, [(0.005, 0.008), (0.005, 0.0125), (0.0042, 0.0135), (0.0004, 0.0135)], p, (0, 0, 1), 16)  # stud end

def finish(bm, name, mat, bevel=0.0, bev_angle=50, sharp=40):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel:
        es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle() > math.radians(bev_angle)]
        bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=3, profile=0.5, affect='EDGES')
    for f in bm.faces: f.smooth = True
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle() > math.radians(sharp))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    md = ob.modifiers.new("WN", 'WEIGHTED_NORMAL'); md.keep_sharp = True; md.weight = 60
    return ob

def material(name, col, metal, rough, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    return m

M_FRAME = material("Frame_CharcoalPowderCoat", (0.022, 0.024, 0.027), 0.0, 0.5)
M_SLAT  = material("Slat_SatinAnodisedAluminium", (0.78, 0.79, 0.80), 1.0, 0.42)
M_CAP   = material("EndCap_DarkGreyPolymer", (0.03, 0.031, 0.033), 0.0, 0.6)
M_BOLT  = material("Fixing_StainlessSteel", (0.62, 0.62, 0.61), 1.0, 0.3)

# ---------------- frames ----------------
h = BAR_T / 2
rail_top = SEAT_H - SL_T                     # top of loop = underside of slats
loop = rounded_path([(LOOP_Y0 + h, h), (LOOP_Y1 - h, h), (LOOP_Y1 - h, rail_top - h), (LOOP_Y0 + h, rail_top - h)], 0.022, True)
B = Vector((LOOP_Y1 + h, 0.40))              # bend point of back bar
d = Vector((math.sin(TILT), math.cos(TILT)))
nf = Vector((-d.y, d.x))                     # normal of back plane, towards the sitter
BACK_LEN = 0.425
back = rounded_path([(B.x, 0.10), tuple(B), tuple(B + d * BACK_LEN)], 0.09, False, 12)

bm = bmesh.new()
for x in FRAME_X:
    flat_bar(bm, loop, True, x)
    flat_bar(bm, back, False, x)
frame = finish(bm, "Frame", M_FRAME, bevel=0.0022)

# ---------------- slats + end caps + fixings ----------------
bm_s, bm_c, bm_f = bmesh.new(), bmesh.new(), bmesh.new()
half = L / 2 - CAP
def slat(prof, centre, u):
    extrude_profile(bm_s, prof, centre, u, [(-half, 0), (half, 0)])
    for s in (-1, 1):
        st = [(s * half, 0), (s * (half + CAP * 0.6), 0), (s * (half + CAP), 0.0012)]
        extrude_profile(bm_c, prof, centre, u, st)

seat_prof = rr_profile(SL_W, SL_T, 0.008)
for i in range(N_SEAT):
    y = Y_FRONT + SL_W / 2 + i * (SL_W + SL_GAP)
    slat(seat_prof, (y, SEAT_H - SL_T / 2), (1, 0))
    for x in FRAME_X:
        button_head(bm_f, (x, y, SEAT_H), (0, 0, 1))

back_prof = rr_profile(BS_W, BS_T, 0.008)
for i in range(N_BACK):
    s = 0.17 + i * 0.10
    c = B + d * s + nf * (h + BS_T / 2)
    slat(back_prof, c, d)
    for x in FRAME_X:
        p = c + nf * (BS_T / 2)
        button_head(bm_f, (x, p.x, p.y), (0, nf.x, nf.y))

for x in FRAME_X:
    for z in (0.16, 0.34):                    # lap joint back bar -> leg loop
        button_head(bm_f, (x, B.x + h, z), (0, 1, 0), r=0.0075)

bm_a = bmesh.new()
for x in FRAME_X:
    for y in (-0.15, 0.115):                  # ground anchors through base rail
        hex_anchor(bm_a, (x, y, BAR_T))

seat = finish(bm_s, "Slats", M_SLAT)
caps = finish(bm_c, "SlatEndCaps", M_CAP)
fix = finish(bm_f, "Fixings", M_BOLT)
anch = finish(bm_a, "GroundAnchors", M_BOLT, sharp=30)

# ---------------- centre footprint on origin ----------------
objs = [frame, seat, caps, fix, anch]
ys = [v.co.y for o in objs for v in o.data.vertices]
zs = [v.co.z for o in objs for v in o.data.vertices]
xs = [v.co.x for o in objs for v in o.data.vertices]
shift = Matrix.Translation((0, -(min(ys) + max(ys)) / 2, -min(zs)))
for o in objs: o.data.transform(shift)
print("BBOX x %.3f..%.3f  y %.3f  z %.3f" % (min(xs), max(xs), max(ys) - min(ys), max(zs) - min(zs)))

root = bpy.data.objects.new("park_bench", None); bpy.context.scene.collection.objects.link(root)
for o in objs: o.parent = root

bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "park_bench.glb"), export_format='GLB',
                          use_selection=True, export_apply=True, export_yup=True)

# ---------------- preview render ----------------
if RENDER:
    sc = bpy.context.scene
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=30)
    g = finish(bm, "Ground", material("Ground", (0.42, 0.42, 0.43), 0, 0.8)); g.modifiers.clear()
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.85, 0.87, 0.9, 1); bg.inputs[1].default_value = 0.38
    def area(loc, size, power):
        l = bpy.data.lights.new("A", 'AREA'); l.size = size; l.energy = power
        o = bpy.data.objects.new("A", l); sc.collection.objects.link(o); o.location = loc
        o.rotation_euler = (Vector((0, 0, 0.4)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    area((-3.0, -3.5, 4.5), 2.5, 1500)
    area((3.5, -1.5, 2.5), 4.0, 250)
    cam = bpy.data.cameras.new("C"); cam.lens = 55
    co = bpy.data.objects.new("C", cam); sc.collection.objects.link(co); sc.camera = co
    co.location = (-1.9, -2.6, 1.35)
    co.rotation_euler = (Vector((0.0, 0, 0.38)) - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 64
    try: sc.cycles.use_denoising = True
    except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y = 900, 700
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -0.9
    sc.render.filepath = os.path.join(OUT, "park_bench.png")
    if "--closeup" in sys.argv:
        co.location = (-1.45, -0.9, 0.95); cam.lens = 70
        co.rotation_euler = (Vector((-0.74, 0.0, 0.42)) - co.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = sys.argv[sys.argv.index("--closeup") + 1]
    try:
        bpy.ops.render.render(write_still=True)
    except Exception as e:
        print("render retry without denoise", e); sc.cycles.use_denoising = False
        bpy.ops.render.render(write_still=True)
