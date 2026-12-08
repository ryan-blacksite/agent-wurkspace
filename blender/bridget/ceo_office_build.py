"""Ryan's CEO office rebuild, Floor 1 (2026-12-08). References: office-reference/concept1.png + concept2.png (CEO office),
concept3.png (balcony), concept4.png (black-frame glass partition) in ryan-blacksite/blacksite-comms.

Ryan: "the desk can go where the 2 chairs and sofa are located now, with it's back to the FLY fireplace. And that fly
fireplace can go over to where the bookshelf is right next to it. Actually, that whole wall should clear out so we can
build it to look like the images I gave." Outer walls stay full clear glass; no grey wainscoting.

The west wall (x 608, y 475..1332) becomes one built-in, 8.57 m long, from north to south:
  - 0.00-1.60  walnut panelling with two warm LED reveals,
  - 1.60-5.00  the fireplace bay: a floating grey-marble hearth with an LED kick, lit display niches each side and
               a walnut panel with the linear fireplace (the existing kt_furn_ceo_fireplace sits in the opening),
  - 5.00-8.57  the desk wall from concept1: a tall black-and-gold marble slab, set back, edged in LED, between two
               lit walnut shelf columns over closed base cabinets,
  - a walnut fascia along the top with an LED line washing the fronts.
Furniture and decor after the concepts: an executive desk (walnut, LED under the top, leather pad), a high-back black
leather chair, two chrome-frame leather guest chairs, a charcoal velvet sofa, a chrome and glass coffee table, the
black-frame glass partition, a chrome dome desk lamp, an armillary sphere, bronze vases, a gold pen stand and a laptop.
The tray ceiling (soffit, recess, LED cove, downlights) is built in world space and faces down only, so it shows from
inside the office but not in the top-down view of the floor.

Local pieces: front -Y, origin on the floor (the built-in at its back-left corner, everything else at its base centre).
Usage:  blender --background --factory-startup --python ceo_office_build.py -- <work folder>
"""
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix, Quaternion

OUT = sys.argv[sys.argv.index("--") + 1].rstrip("/\\") + "/"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def mat(name, rgb, rough, metal=0.0, emit=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if alpha < 1.0:
        p.inputs["Alpha"].default_value = alpha
    if emit:
        p.inputs["Emission Color"].default_value = (*rgb, 1)
        p.inputs["Emission Strength"].default_value = emit
    return m


WALNUT = mat("walnut", (0.09, 0.05, 0.03), 0.45)
BLACK = mat("black", (0.02, 0.02, 0.022), 0.6)
LED = mat("led", (1.0, 0.72, 0.42), 0.5, emit=10)
MARBLE = mat("marble", (0.03, 0.03, 0.032), 0.1)          # black slab, gold veins in Unreal
STONE = mat("stone", (0.35, 0.34, 0.33), 0.12)            # grey marble hearth
LEATHER = mat("leather", (0.02, 0.02, 0.022), 0.4)
CHROME = mat("chrome", (0.95, 0.95, 0.95), 0.05, 1.0)
VELVET = mat("velvet", (0.03, 0.03, 0.033), 0.9)
GOLDF = mat("pillow_gold", (0.45, 0.33, 0.14), 0.6)
GLASS = mat("glass", (0.9, 0.95, 0.95), 0.02, alpha=0.2)
GOLD = mat("gold", (0.85, 0.62, 0.3), 0.3, 1.0)
BRONZE = mat("bronze", (0.35, 0.2, 0.1), 0.35, 1.0)
ALU = mat("aluminium", (0.7, 0.7, 0.72), 0.3, 1.0)
CERAMIC = mat("ceramic_dark", (0.02, 0.02, 0.022), 0.2)
SOFFIT = mat("soffit", (0.5, 0.49, 0.47), 0.9)
RECESS = mat("recess", (0.04, 0.04, 0.045), 0.25)
DOWN = mat("downlight", (1.0, 0.85, 0.65), 0.5, emit=10)


# ---------------------------------------------------------------- helpers
def new_obj(name, bm, material, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    o.data.materials.append(material)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def box(name, x0, x1, y0, y1, z0, z1, material, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect="EDGES", profile=0.5)
    return new_obj(name, bm, material)


def apply_mods(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def cushion(name, x0, x1, y0, y1, z0, z1, material, r=0.03, levels=2):
    """An upholstered block: a box with a small chamfer to hold its shape, then subdivided, so the edges roll over
    softly like a real cushion while the faces stay flat."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=1, affect="EDGES", profile=0.5)
    o = new_obj(name, bm, material, smooth=True)
    sub = o.modifiers.new("sub", "SUBSURF")
    sub.levels = levels
    sub.render_levels = levels
    apply_mods(o)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def rotate(o, axis, deg, pivot):
    R = Matrix.Rotation(math.radians(deg), 4, axis)
    pv = Vector(pivot)
    for v in o.data.vertices:
        v.co = (R @ (v.co - pv)) + pv
    return o


def refine(profile, sub=4):
    """Subdivide an (r, z) outline with Catmull-Rom so curved silhouettes come out smooth, not faceted."""
    if len(profile) < 3:
        return profile
    k = [profile[0]] + list(profile) + [profile[-1]]
    out = []
    for i in range(1, len(k) - 2):
        a, b, c, d = k[i - 1], k[i], k[i + 1], k[i + 2]
        for s in range(sub):
            t = s / sub
            pt = [0.5 * (2 * b[j] + (-a[j] + c[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                         + (-a[j] + 3 * b[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(2)]
            pt[0] = max(0.0, pt[0])
            out.append(tuple(pt))
    out.append(profile[-1])
    return out


def lathe(name, profile, material, segs=96, at=(0, 0, 0), smooth_profile=True):
    if smooth_profile:
        profile = refine(profile)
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
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return new_obj(name, bm, material, smooth=True)


def fillet(pts, rad, steps, closed):
    """Round the corners of a polyline with quadratic Bezier arcs."""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    out = []
    rng = range(n) if closed else range(n)
    for i in rng:
        if not closed and (i == 0 or i == n - 1):
            out.append(pts[i])
            continue
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        d1, d2 = (b - a), (c - b)
        t = min(rad, d1.length / 2.01, d2.length / 2.01)
        p1, p2 = b - d1.normalized() * t, b + d2.normalized() * t
        for s in range(steps + 1):
            u = s / steps
            out.append(p1 * (1 - u) ** 2 + b * 2 * u * (1 - u) + p2 * u * u)
    return out


def tube(name, pts, r, material, segs=20, closed=False, rad=0.04, steps=8):
    """Sweep a round tube along a polyline with rounded corners (parallel-transport frames, so no twist)."""
    path = fillet(pts, rad, steps, closed)
    path = [p for i, p in enumerate(path) if i == 0 or (p - path[i - 1]).length > 1e-6]
    n = len(path)
    tans = []
    for i in range(n):
        if closed:
            t = path[(i + 1) % n] - path[i - 1]
        else:
            t = path[min(i + 1, n - 1)] - path[max(i - 1, 0)]
        tans.append(t.normalized())
    up = Vector((0, 0, 1)) if abs(tans[0].z) < 0.9 else Vector((1, 0, 0))
    nrm = tans[0].cross(up).normalized()
    bm = bmesh.new()
    rings = []
    for i in range(n):
        if i:
            nrm = tans[i - 1].rotation_difference(tans[i]) @ nrm
        bnm = tans[i].cross(nrm)
        rings.append([bm.verts.new(path[i] + (nrm * math.cos(2 * math.pi * j / segs) + bnm * math.sin(2 * math.pi * j / segs)) * r)
                      for j in range(segs)])
    last = n if closed else n - 1
    for i in range(last):
        A, B = rings[i], rings[(i + 1) % n]
        for j in range(segs):
            bm.faces.new((A[j], A[(j + 1) % segs], B[(j + 1) % segs], B[j]))
    if not closed:
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return new_obj(name, bm, material, smooth=True)


def torus(name, R, r, material, segs=96, rsegs=20):
    bm = bmesh.new()
    rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        c = Vector((math.cos(a), math.sin(a), 0))
        rings.append([bm.verts.new(c * (R + r * math.cos(2 * math.pi * j / rsegs)) + Vector((0, 0, r * math.sin(2 * math.pi * j / rsegs))))
                      for j in range(rsegs)])
    for i in range(segs):
        A, B = rings[i], rings[(i + 1) % segs]
        for j in range(rsegs):
            bm.faces.new((A[j], B[j], B[(j + 1) % rsegs], A[(j + 1) % rsegs]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return new_obj(name, bm, material, smooth=True)


def sphere(name, c, rad, material, segs=48):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=segs // 2, radius=rad)
    for v in bm.verts:
        v.co += Vector(c)
    return new_obj(name, bm, material, smooth=True)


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


# ---------------------------------------------------------------- the west wall built-in (back on y = 0, front -y)
W, H = 8.57, 3.18
TOP = 2.80              # niche tops; walnut fascia above
D = 0.40                # built-in depth
T = 0.03                # walnut side / shelf thickness
FIRE = (2.50, 4.10, 0.62, 1.14)   # fireplace opening x0, x1, z0, z1
HEARTH = 0.40


def shelf_column(tag, x0, x1, base_top, shelves, p):
    p.append(box(f"{tag}_back", x0, x1, -0.03, -0.01, 0, TOP, WALNUT))
    p.append(box(f"{tag}_sl", x0, x0 + T, -D, 0, base_top, TOP, WALNUT, 0.002))
    p.append(box(f"{tag}_sr", x1 - T, x1, -D, 0, base_top, TOP, WALNUT, 0.002))
    if base_top > HEARTH + 0.01:      # closed base cabinet with walnut doors and slim black pulls
        p.append(box(f"{tag}_plinth", x0 + 0.01, x1 - 0.01, -D + 0.05, 0, 0, 0.08, BLACK))
        p.append(box(f"{tag}_carc", x0, x1, -D + 0.02, -0.01, 0.08, base_top - 0.03, BLACK))
        p.append(box(f"{tag}_ctop", x0, x1, -D - 0.01, -0.01, base_top - 0.03, base_top, WALNUT, 0.002))
        n = 2
        dw = (x1 - x0) / n
        for i in range(n):
            a = x0 + i * dw + 0.002
            p.append(box(f"{tag}_door{i}", a, a + dw - 0.004, -D - 0.002, -D + 0.02, 0.085, base_top - 0.035, WALNUT, 0.002))
            px = a + (dw - 0.035 if i == 0 else 0.035)
            p.append(box(f"{tag}_pull{i}", px - 0.005, px + 0.005, -D - 0.018, -D - 0.002, base_top - 0.32, base_top - 0.08, BLACK))
    for z in shelves:
        p.append(box(f"{tag}_sh{z}", x0 + T, x1 - T, -D + 0.01, -0.03, z - 0.035, z, WALNUT, 0.002))
        p.append(box(f"{tag}_led{z}", x0 + T + 0.01, x1 - T - 0.01, -D + 0.025, -D + 0.04, z - 0.038, z - 0.035, LED))
    p.append(box(f"{tag}_ledtop", x0 + T + 0.01, x1 - T - 0.01, -D + 0.025, -D + 0.04, TOP - 0.003, TOP, LED))


def builtin():
    p = [box("back", 0, W, -0.01, 0, 0, H, BLACK)]
    # 0.00-1.60 walnut panelling with LED reveals
    for i, (a, b) in enumerate(((0.0, 0.545), (0.555, 1.095), (1.105, 1.60))):
        p.append(box(f"panel{i}", a, b, -0.06, -0.01, 0, TOP, WALNUT, 0.002))
    for i, x in enumerate((0.55, 1.10)):
        p.append(box(f"reveal{i}", x - 0.005, x + 0.005, -0.045, -0.01, 0.0, TOP, BLACK))
        p.append(box(f"reveal_led{i}", x - 0.003, x + 0.003, -0.047, -0.044, 0.02, TOP - 0.02, LED))
    # 1.60-5.00 fireplace bay: floating hearth, niches, walnut fireplace panel
    p.append(box("hearth", 1.60, 5.00, -0.60, -0.01, 0.05, HEARTH, STONE, 0.004))
    p.append(box("hearth_plinth", 1.62, 4.98, -0.52, -0.01, 0.0, 0.05, BLACK))
    p.append(box("hearth_led", 1.63, 4.97, -0.525, -0.515, 0.012, 0.045, LED))
    shelf_column("nl", 1.60, 2.30, HEARTH, (0.90, 1.35, 1.80, 2.25), p)
    shelf_column("nr", 4.30, 5.00, HEARTH, (0.90, 1.35, 1.80, 2.25), p)
    fx0, fx1, fz0, fz1 = FIRE
    p.append(box("fp_below", 2.30, 4.30, -D, -0.01, HEARTH, fz0, WALNUT))
    p.append(box("fp_above", 2.30, 4.30, -D, -0.01, fz1, TOP, WALNUT))
    p.append(box("fp_left", 2.30, fx0, -D, -0.01, fz0, fz1, WALNUT))
    p.append(box("fp_right", fx1, 4.30, -D, -0.01, fz0, fz1, WALNUT))
    p.append(box("firebox", fx0, fx1, -0.20, -0.01, fz0, fz1, BLACK))
    for i, x in enumerate((2.80, 3.30, 3.80)):          # vertical panel seams above the fire
        p.append(box(f"seam{i}", x - 0.002, x + 0.002, -D - 0.0015, -D + 0.002, fz1 + 0.12, TOP - 0.02, BLACK))
    # 5.00-8.57 desk wall: shelf columns either side of a set-back marble slab, LED on the slab edges
    shelf_column("dl", 5.00, 5.90, 0.75, (1.15, 1.55, 1.95, 2.35), p)
    shelf_column("dr", 7.70, W, 0.75, (1.15, 1.55, 1.95, 2.35), p)
    p.append(box("slab_back", 5.90, 7.70, -0.09, -0.01, 0, TOP, BLACK))
    p.append(box("slab_cheek_l", 5.90, 5.93, -D, -0.09, 0, TOP, WALNUT))
    p.append(box("slab_cheek_r", 7.67, 7.70, -D, -0.09, 0, TOP, WALNUT))
    p.append(box("slab_led_l", 5.93, 5.938, -D + 0.005, -0.10, 0.0, TOP, LED))
    p.append(box("slab_led_r", 7.662, 7.67, -D + 0.005, -0.10, 0.0, TOP, LED))
    # walnut fascia across the top, LED line under its front edge
    p.append(box("fascia", 0, W, -D - 0.02, -0.01, TOP, H, WALNUT))
    p.append(box("fascia_led", 0.02, W - 0.02, -D - 0.005, -D + 0.01, TOP - 0.004, TOP, LED))
    o = join("ceo_wall", p)
    # Mirror along the wall: in Unreal the piece is turned to face east (yaw -90), which runs local +x from south to
    # north, so the north-to-south layout above is flipped here to come out the right way round.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for v in bm.verts:
        v.co.x = W - v.co.x
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(o.data)
    bm.free()
    return o


def slab():
    """The marble panel for the desk wall, its own mesh so the marble material maps over the whole face."""
    return join("ceo_slab", [box("slab", 0, 1.74, -0.025, 0, 0, TOP, MARBLE)])


# ---------------------------------------------------------------- furniture
def desk():
    W2, D2 = 1.10, 0.475
    p = [box("top", -W2, W2, -D2, D2, 0.71, 0.76, WALNUT, 0.004),
         box("side_l", -W2 + 0.02, -W2 + 0.10, -D2 + 0.02, D2 - 0.02, 0.0, 0.71, WALNUT, 0.003),
         box("side_r", W2 - 0.10, W2 - 0.02, -D2 + 0.02, D2 - 0.02, 0.0, 0.71, WALNUT, 0.003),
         box("modesty", -W2 + 0.10, W2 - 0.10, -D2 + 0.08, -D2 + 0.11, 0.08, 0.71, WALNUT),
         box("led_front", -W2 + 0.10, W2 - 0.10, -D2 + 0.04, -D2 + 0.055, 0.703, 0.71, LED),
         box("pedestal", W2 - 0.55, W2 - 0.10, -D2 + 0.11, D2 - 0.04, 0.06, 0.71, BLACK),
         box("pad", -0.42, 0.42, -0.05, 0.38, 0.76, 0.766, LEATHER, 0.002)]
    for i, (z0, z1) in enumerate(((0.07, 0.30), (0.305, 0.50), (0.505, 0.70))):   # drawer fronts on the sitter side
        p.append(box(f"drawer{i}", W2 - 0.545, W2 - 0.105, D2 - 0.04, D2 - 0.02, z0, z1, WALNUT, 0.002))
        p.append(box(f"dpull{i}", W2 - 0.40, W2 - 0.25, D2 - 0.02, D2 - 0.005, z1 - 0.04, z1 - 0.03, CHROME))
    return join("desk", p)


def exec_chair():
    p = []
    for k in range(5):
        a = 2 * math.pi * k / 5 + math.pi / 2
        end = Vector((0.32 * math.cos(a), 0.32 * math.sin(a), 0.075))
        p.append(tube(f"leg{k}", [(0, 0, 0.10), (end.x * 0.9, end.y * 0.9, 0.085), (end.x, end.y, 0.075)], 0.016, CHROME,
                      segs=16, rad=0.05))
        p.append(lathe(f"caster{k}", [(0, 0.0), (0.022, 0.004), (0.03, 0.03), (0.022, 0.058), (0, 0.062)], BLACK,
                       segs=32, at=(end.x, end.y, 0.0)))
        p.append(lathe(f"stem{k}", [(0.006, 0.055), (0.006, 0.08)], CHROME, segs=16, at=(end.x, end.y, 0.0), smooth_profile=False))
    p.append(lathe("hub", [(0, 0.08), (0.06, 0.08), (0.06, 0.12), (0.03, 0.13), (0, 0.13)], CHROME))
    p.append(lathe("gas", [(0.028, 0.12), (0.028, 0.40)], CHROME, smooth_profile=False))
    p.append(lathe("boot", [(0.034, 0.12), (0.034, 0.26)], BLACK, smooth_profile=False))
    p.append(box("mech", -0.13, 0.13, -0.15, 0.13, 0.39, 0.43, BLACK, 0.01))
    p.append(cushion("seat", -0.27, 0.27, -0.30, 0.25, 0.42, 0.53, LEATHER, 0.035))
    back = cushion("back", -0.265, 0.265, 0.19, 0.30, 0.50, 1.24, LEATHER, 0.035)
    p.append(rotate(back, "X", -10, (0, 0.25, 0.50)))
    lumbar = cushion("lumbar", -0.22, 0.22, 0.15, 0.20, 0.60, 0.90, LEATHER, 0.03)
    p.append(rotate(lumbar, "X", -10, (0, 0.25, 0.50)))
    head = cushion("head", -0.20, 0.20, 0.13, 0.20, 1.00, 1.18, LEATHER, 0.03)
    p.append(rotate(head, "X", -10, (0, 0.25, 0.50)))
    for s in (-1, 1):
        x = 0.295 * s
        p.append(tube(f"arm{s}", [(x * 0.85, 0.12, 0.43), (x, 0.10, 0.50), (x, 0.02, 0.645)], 0.012, CHROME, segs=16, rad=0.05))
        p.append(cushion(f"armpad{s}", x - 0.035, x + 0.035, -0.20, 0.12, 0.645, 0.68, LEATHER, 0.012))
    return join("exec_chair", p)


def guest_chair():
    p = []
    for s in (-1, 1):
        x = 0.295 * s
        p.append(tube(f"frame{s}", [(x, -0.31, 0.011), (x, 0.31, 0.011), (x, 0.31, 0.63), (x, -0.31, 0.63)], 0.011, CHROME,
                      closed=True, rad=0.05))
        p.append(cushion(f"armpad{s}", x - 0.025, x + 0.025, -0.30, 0.30, 0.637, 0.665, LEATHER, 0.01))
    for y in (-0.22, 0.22):
        p.append(tube(f"cross{y}", [(-0.295, y, 0.38), (0.295, y, 0.38)], 0.009, CHROME, segs=16))
    p.append(cushion("seat", -0.28, 0.28, -0.29, 0.26, 0.38, 0.48, LEATHER, 0.03))
    back = cushion("back", -0.28, 0.28, 0.20, 0.30, 0.46, 0.86, LEATHER, 0.03)
    p.append(rotate(back, "X", -8, (0, 0.30, 0.46)))
    return join("guest_chair", p)


def sofa():
    p = [box("plinth", -1.08, 1.08, -0.40, 0.40, 0.0, 0.06, BLACK),
         cushion("base", -1.15, 1.15, -0.47, 0.47, 0.06, 0.32, VELVET, 0.03),
         cushion("arm_l", -1.16, -0.96, -0.47, 0.47, 0.06, 0.62, VELVET, 0.04),
         cushion("arm_r", 0.96, 1.16, -0.47, 0.47, 0.06, 0.62, VELVET, 0.04),
         cushion("backframe", -1.15, 1.15, 0.27, 0.47, 0.06, 0.76, VELVET, 0.04)]
    for i, (a, b) in enumerate(((-0.955, -0.003), (0.003, 0.955))):
        p.append(cushion(f"seat{i}", a, b, -0.46, 0.27, 0.32, 0.46, VELVET, 0.04))
        bc = cushion(f"backc{i}", a + 0.01, b - 0.01, 0.10, 0.28, 0.46, 0.88, VELVET, 0.06)
        p.append(rotate(bc, "X", -8, (0, 0.28, 0.46)))
    pl = cushion("pillow_l", -0.90, -0.46, 0.02, 0.14, 0.47, 0.90, VELVET, 0.07)
    p.append(rotate(rotate(pl, "X", -14, (0, 0.14, 0.47)), "Z", 8, (-0.68, 0.08, 0.6)))
    pr = cushion("pillow_r", 0.46, 0.90, 0.02, 0.14, 0.47, 0.90, GOLDF, 0.07)
    p.append(rotate(rotate(pr, "X", -14, (0, 0.14, 0.47)), "Z", -8, (0.68, 0.08, 0.6)))
    pm = cushion("pillow_m", 0.30, 0.68, -0.02, 0.10, 0.47, 0.84, VELVET, 0.07)
    p.append(rotate(rotate(pm, "X", -18, (0, 0.10, 0.47)), "Z", -5, (0.49, 0.04, 0.6)))
    return join("sofa", p)


def coffee_table():
    w, d, h, r = 0.60, 0.33, 0.40, 0.011
    p = []
    for z in (r, h - 0.02):
        p.append(tube(f"ring{z}", [(-w, -d, z), (w, -d, z), (w, d, z), (-w, d, z)], r, CHROME, closed=True, rad=0.012))
    p.append(tube("shelf", [(-w, -d, 0.13), (w, -d, 0.13), (w, d, 0.13), (-w, d, 0.13)], r * 0.8, CHROME, closed=True, rad=0.012))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(tube(f"post{sx}{sy}", [(w * sx, d * sy, r), (w * sx, d * sy, h - 0.02)], r, CHROME, segs=16))
    p.append(box("glass_top", -w - 0.005, w + 0.005, -d - 0.005, d + 0.005, h - 0.02 + r, h - 0.02 + r + 0.012, GLASS, 0.002))
    p.append(box("glass_low", -w + 0.01, w - 0.01, -d + 0.01, d - 0.01, 0.13 + r * 0.8, 0.13 + r * 0.8 + 0.01, GLASS, 0.002))
    return join("coffee_table", p)


def partition():
    """concept4's black-frame glass screen: 2.40 m long, floor to the soffit, four lights. Along +X from the origin."""
    L, Hh, f = 2.40, 2.95, 0.05
    p = [box("bottom", 0, L, -f / 2, f / 2, 0, 0.08, BLACK), box("top", 0, L, -f / 2, f / 2, Hh - f, Hh, BLACK)]
    for i, x in enumerate((0.0, 0.60, 1.20, 1.80, L)):
        a = min(max(x - f / 2, 0.0), L - f)
        p.append(box(f"post{i}", a, a + f, -f / 2, f / 2, 0, Hh, BLACK))
    p.append(box("pane", f, L - f, -0.006, 0.006, 0.08, Hh - f, GLASS))
    return join("partition", p)


# ---------------------------------------------------------------- decor
def dome_lamp():
    p = [lathe("base", [(0, 0), (0.09, 0), (0.095, 0.006), (0.09, 0.016), (0.03, 0.022), (0, 0.022)], CHROME),
         lathe("stem", [(0.011, 0.02), (0.011, 0.32)], CHROME, segs=48, smooth_profile=False),
         lathe("dome", [(0, 0.425), (0.06, 0.42), (0.10, 0.395), (0.125, 0.35), (0.132, 0.31), (0.128, 0.307),
                        (0.12, 0.345), (0.096, 0.388), (0.056, 0.41), (0, 0.415)], CHROME),
         sphere("bulb", (0, 0, 0.345), 0.025, LED, 32)]
    return join("dome_lamp", p)


def armillary():
    p = [lathe("foot", [(0, 0), (0.05, 0), (0.05, 0.01), (0.012, 0.016), (0.008, 0.05), (0, 0.05)], BLACK)]
    for k, (ax, deg) in enumerate((("X", 90), ("Y", 90), ("X", 30))):
        t = torus(f"ring{k}", 0.075, 0.0055, CHROME)
        if k == 2:
            rotate(t, "Y", 60, (0, 0, 0))
        rotate(t, ax, deg, (0, 0, 0))
        for v in t.data.vertices:
            v.co.z += 0.13
        p.append(t)
    p.append(sphere("core", (0, 0, 0.13), 0.022, GOLD, 32))
    return join("armillary", p)


def vase_bronze():
    prof = [(0, 0), (0.05, 0), (0.08, 0.03), (0.105, 0.09), (0.10, 0.15), (0.07, 0.21), (0.045, 0.25), (0.05, 0.27),
            (0.042, 0.27), (0.038, 0.25), (0, 0.235)]
    return join("vase_bronze", [lathe("v", prof, BRONZE)])


def vase_black():
    prof = [(0, 0), (0.04, 0), (0.06, 0.04), (0.085, 0.12), (0.08, 0.2), (0.05, 0.28), (0.03, 0.34), (0.028, 0.40),
            (0.034, 0.42), (0.028, 0.42), (0.022, 0.40), (0, 0.39)]
    return join("vase_black", [lathe("v", prof, CERAMIC)])


def orb():
    p = [lathe("ring", [(0.03, 0), (0.045, 0.0), (0.045, 0.012), (0.03, 0.012)], BLACK, smooth_profile=False),
         sphere("orb", (0, 0, 0.075), 0.07, GOLD, 64)]
    return join("orb", p)


def pen_stand():
    p = [box("base", -0.06, 0.06, -0.03, 0.03, 0, 0.014, GOLD, 0.002)]
    for s in (-1, 1):
        t = tube(f"pen{s}", [(0.025 * s, 0, 0.012), (0.025 * s, 0, 0.15)], 0.0045, GOLD, segs=20)
        rotate(t, "Y", 12 * s, (0.025 * s, 0, 0.012))
        p.append(t)
        p.append(lathe(f"holder{s}", [(0, 0.012), (0.008, 0.012), (0.008, 0.03), (0, 0.03)], GOLD, segs=32,
                       at=(0.025 * s, 0, 0), smooth_profile=False))
    return join("pen_stand", p)


def laptop():
    return join("laptop", [cushion("body", -0.155, 0.155, -0.108, 0.108, 0.0, 0.016, ALU, 0.004, 1)])


def dish():
    return join("dish", [lathe("d", [(0, 0.004), (0.04, 0.0), (0.045, 0.006), (0.045, 0.03), (0.04, 0.03), (0.04, 0.008),
                                    (0, 0.008)], GOLD, smooth_profile=False)])


# ---------------------------------------------------------------- tray ceiling, world space (Blender y = -Unreal y)
SOFFIT_Z, RECESS_Z = 2.95, 3.15
OUTER = [(608, 475), (1046, 475), (1046, 557), (1267, 798), (1482, 798), (1482, 1332), (608, 1332)]
INNER = [(720, 535), (986, 535), (986, 580.4), (1240.7, 858), (1422, 858), (1422, 1272), (720, 1272)]   # wider on the
# west so the soffit shows past the built-in's 42 cm fascia


def _area(poly):
    return sum(poly[k][0] * -poly[(k + 1) % len(poly)][1] - poly[(k + 1) % len(poly)][0] * -poly[k][1] for k in range(len(poly))) / 2


CCW = 1.0 if _area(INNER) > 0 else -1.0     # in Blender coords (y flipped); the inward side of an edge is its left on a CCW loop


def w(p, z):
    return Vector((p[0] / 100.0, -p[1] / 100.0, z))


def ceiling():
    bm = bmesh.new()
    n = len(OUTER)
    o = [bm.verts.new(w(p, SOFFIT_Z)) for p in OUTER]
    i_lo = [bm.verts.new(w(p, SOFFIT_Z)) for p in INNER]
    for k in range(n):
        bm.faces.new((o[k], o[(k + 1) % n], i_lo[(k + 1) % n], i_lo[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        if f.normal.z > 0:
            f.normal_flip()
    soffit = new_obj("soffit", bm, SOFFIT)
    # the drop face up into the recess, facing into the recess
    bm = bmesh.new()
    lo = [bm.verts.new(w(p, SOFFIT_Z)) for p in INNER]
    hi = [bm.verts.new(w(p, RECESS_Z)) for p in INNER]
    c = sum((w(p, 0) for p in INNER), Vector()) / n
    for k in range(n):
        f = bm.faces.new((lo[k], lo[(k + 1) % n], hi[(k + 1) % n], hi[k]))
        f.normal_update()
        mid = (lo[k].co + lo[(k + 1) % n].co) / 2
        inward = Vector((c.x - mid.x, c.y - mid.y, 0))
        # concave corner: test against the direction to the polygon's inside instead of the centroid
        edge = (lo[(k + 1) % n].co - lo[k].co).normalized()
        left = Vector((-edge.y, edge.x, 0)) * CCW
        if f.normal.dot(left) < 0:
            f.normal_flip()
    fascia = new_obj("fascia", bm, SOFFIT)
    # recess ceiling
    bm = bmesh.new()
    vs = [bm.verts.new(w(p, RECESS_Z)) for p in INNER]
    f = bm.faces.new(vs)
    f.normal_update()
    if f.normal.z > 0:
        f.normal_flip()
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="EAR_CLIP")
    recess = new_obj("recess", bm, RECESS)
    # LED cove: a slim glowing band right under the recess, all the way round
    bm = bmesh.new()
    lo = [bm.verts.new(w(p, RECESS_Z - 0.035)) for p in INNER]
    hi = [bm.verts.new(w(p, RECESS_Z - 0.005)) for p in INNER]
    for k in range(n):
        f = bm.faces.new((lo[k], lo[(k + 1) % n], hi[(k + 1) % n], hi[k]))
        f.normal_update()
        edge = (lo[(k + 1) % n].co - lo[k].co).normalized()
        left = Vector((-edge.y, edge.x, 0)) * CCW
        if f.normal.dot(left) < 0:
            f.normal_flip()
    cove = new_obj("cove", bm, DOWN)
    return soffit, fascia, recess, cove


def downlights():
    """Small recessed downlight discs in the soffit band, every ~1.2 m round the room (shown from below only)."""
    spots = [(685, y) for y in (580, 805, 1010, 1153, 1296)] + [(x, 505) for x in (750, 900)] + \
            [(x, 1302) for x in (800, 1000, 1200, 1400)] + [(1452, y) for y in (900, 1100)]
    p = []
    for k, (x, y) in enumerate(spots):
        bm = bmesh.new()
        ring = [bm.verts.new(w((x + 4.0 * math.cos(a), y + 4.0 * math.sin(a)), SOFFIT_Z - 0.002))
                for a in (2 * math.pi * j / 32 for j in range(32))]
        f = bm.faces.new(ring)
        f.normal_update()
        if f.normal.z > 0:
            f.normal_flip()
        p.append(new_obj(f"dl{k}", bm, DOWN))
    return join("downlights", p), spots


pieces = {"ceo_wall": builtin(), "ceo_slab": slab(), "desk": desk(), "exec_chair": exec_chair(),
          "guest_chair": guest_chair(), "sofa": sofa(), "coffee_table": coffee_table(), "partition": partition(),
          "dome_lamp": dome_lamp(), "armillary": armillary(), "vase_bronze": vase_bronze(), "vase_black": vase_black(),
          "orb": orb(), "pen_stand": pen_stand(), "laptop": laptop(), "dish": dish()}
s, f, r, c = ceiling()
pieces["ceiling"] = join("ceiling", [s, f, r, c])
dl, SPOTS = downlights()
pieces["downlights"] = dl


def export(o, name):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=OUT + name + ".fbx", use_selection=True, apply_unit_scale=True,
                             mesh_smooth_type="FACE", use_tspace=True, add_leaf_bones=False, bake_anim=False)
    print(f"CEOOFF {name}: {len(o.data.polygons)} faces, dims {tuple(round(d, 3) for d in o.dimensions)}, "
          f"materials {[m.name for m in o.data.materials]}")


for name, o in pieces.items():
    export(o, name)
print("CEOOFF downlight spots", SPOTS)

# ---------------------------------------------------------------- previews
scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.render.resolution_x, scene.render.resolution_y = 1400, 800
world = bpy.data.worlds.new("w"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25
for k in ("ceiling", "downlights"):
    pieces[k].hide_render = True
bpy.ops.mesh.primitive_plane_add(size=30)
bpy.context.active_object.data.materials.append(mat("floor", (0.3, 0.3, 0.3), 0.3))
bpy.ops.object.light_add(type="AREA", location=(4.3, -5.0, 2.6))
key = bpy.context.active_object; key.data.energy = 900; key.data.size = 5
key.rotation_euler = (math.radians(65), 0, 0)
lay = {"desk": (6.8, -1.6, 0), "exec_chair": (6.8, -0.85, 0), "guest_chair": (6.4, -2.6, 0), "sofa": (3.3, -2.8, 0),
       "coffee_table": (3.3, -1.7, 0), "partition": (5.0, -0.7, 0), "dome_lamp": (7.5, -1.7, 0.766),
       "armillary": (5.45, -0.2, 1.55), "vase_bronze": (8.1, -0.2, 1.95), "vase_black": (1.95, -0.2, 1.35),
       "orb": (4.65, -0.2, 0.90), "pen_stand": (6.8, -1.6, 0.766), "laptop": (6.3, -1.6, 0.766), "dish": (7.2, -1.4, 0.766),
       "ceo_slab": (5.93, -0.09, 0)}
for k, loc in lay.items():
    pieces[k].location = loc
pieces["exec_chair"].rotation_euler = (0, 0, math.pi)
pieces["sofa"].rotation_euler = (0, 0, math.pi)
pieces["partition"].rotation_euler = (0, 0, -math.pi / 2)
cam_data = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam); scene.camera = cam
cam_data.lens = 22
cam.location = (5.4, -7.2, 1.7)
cam.rotation_euler = (Vector((5.0, 0, 1.3)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.render.filepath = OUT + "r_office.png"
bpy.ops.render.render(write_still=True)
# close-up of the chairs and decor
for k in pieces:
    pieces[k].hide_render = k not in ("exec_chair", "guest_chair", "sofa", "dome_lamp", "armillary", "vase_bronze",
                                      "vase_black", "orb", "pen_stand", "laptop", "dish", "coffee_table")
for k, loc in {"exec_chair": (0, 0, 0), "guest_chair": (0.8, 0, 0), "sofa": (2.6, 0.3, 0), "coffee_table": (2.6, -1.0, 0),
               "dome_lamp": (-0.9, -0.6, 0), "armillary": (-0.6, -0.6, 0), "vase_bronze": (-0.3, -0.6, 0),
               "vase_black": (-1.2, -0.6, 0), "orb": (-1.5, -0.6, 0), "pen_stand": (-0.9, -1.0, 0),
               "laptop": (-0.4, -1.0, 0), "dish": (-1.3, -1.0, 0)}.items():
    pieces[k].location = loc
    pieces[k].rotation_euler = (0, 0, 0)
cam_data.lens = 30
cam.location = (0.6, -4.2, 1.5)
cam.rotation_euler = (Vector((0.6, 0, 0.45)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.render.filepath = OUT + "r_furniture.png"
bpy.ops.render.render(write_still=True)
print("CEOOFF renders done")
