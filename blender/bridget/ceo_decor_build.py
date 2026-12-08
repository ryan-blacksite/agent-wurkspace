"""Ryan's office decor, Floor 1 (2026-12-08): a wet bar with bottles and glasses, an entry hall tree, a linear
electric fireplace with blue LED ember lighting, and a zen wall waterfall.

Ryan: "Maybe a wet bar with some glasses and fancy beverages in the CEO's? Maybe a nice waffletree [hall tree] ...
Maybe one of those electric fireplaces with the blue lighting strips in the CEO's?" and "a little zen like waterfall
... Nice lights on it with plants on each side of it." Keep the modern look; real-looking items.

Wikimedia Commons had no usable photos of these (searches for home bars, hall trees and wall waterfalls came back
empty; File:Electric fire (4300730067).jpg is an old bar heater). Sizes follow standard products instead:
- Back bar: 36 in (92 cm) counter height, 50 cm deep, 200 cm wide; walnut doors, black quartz top, a 38 x 33 cm bar
  sink with a 30 cm gooseneck faucet, LED strip under the top's front edge.
- Bottles: 750 ml wine and champagne (30 cm, 7.6 / 9 cm across), square whisky decanter (24 cm with a ball stopper),
  gin (green glass, 27 cm). Glasses: rocks (9 cm), wine (22 cm), coupe (15 cm). A steel ice bucket, a black tray.
- Hall tree: 185 cm tall, 90 cm wide, 38 cm deep; black steel frame, walnut bench at 46 cm and top shelf, five
  hooks on a rail at 160 cm.
- Linear recessed electric fireplace (60 in class): 152 x 46 cm black glass face, 14 cm deep; a flame plane over a
  crystal ember bed, and blue LED strips along the bottom and both sides of the firebox.
- Wall waterfall: 90 x 190 cm dark slate face in a black steel frame; water runs down the face into a 14 cm trough
  of river stones; a light bar at the top washes the water.

Every piece faces -Y (Unreal +Y after export); origin on the floor (or the wall for the fireplace) at the middle.
Usage:  blender --background --factory-startup --python ceo_decor_build.py -- <work folder>
"""
import bpy, bmesh, math, sys
from mathutils import Vector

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
    if emit:
        p.inputs["Emission Color"].default_value = (*rgb, 1)
        p.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        p.inputs["Transmission Weight"].default_value = 1.0
    return m


WALNUT = mat("walnut", (0.16, 0.085, 0.045), 0.5)
BLACK = mat("black", (0.02, 0.02, 0.022), 0.4, 0.6)
STONE = mat("stone", (0.025, 0.025, 0.028), 0.15)
STEEL = mat("steel", (0.75, 0.75, 0.74), 0.3, 1.0)
GLASS = mat("glass", (0.9, 0.95, 0.95), 0.02, alpha=0.1)
AMBER = mat("liq_amber", (0.45, 0.16, 0.03), 0.05)
RED = mat("liq_red", (0.12, 0.0, 0.02), 0.05)
GREEN = mat("glass_green", (0.03, 0.12, 0.06), 0.05)
GOLD = mat("gold", (0.85, 0.65, 0.3), 0.3, 1.0)
LABEL = mat("label", (0.85, 0.82, 0.74), 0.6)
FLAME = mat("flame", (1.0, 0.45, 0.1), 0.5, emit=8)
BLUE = mat("blue", (0.1, 0.35, 1.0), 0.5, emit=10)
LED = mat("led", (1.0, 0.72, 0.42), 0.5, emit=10)
SLATE = mat("slate", (0.035, 0.037, 0.04), 0.7)
WATER = mat("water", (0.04, 0.05, 0.06), 0.03)
PEBBLE = mat("pebble", (0.35, 0.34, 0.32), 0.6)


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
            out.append(tuple(max(0.0, 0.5 * (2 * b[j] + (-a[j] + c[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                             + (-a[j] + 3 * b[j] - 3 * c[j] + d[j]) * t ** 3)) if j == 0 else
                             0.5 * (2 * b[j] + (-a[j] + c[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                    + (-a[j] + 3 * b[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(2)))
    out.append(profile[-1])
    return out

def lathe(name, profile, material, segs=96, at=(0, 0, 0), square=False):
    """Spin an (r, z) profile round Z; square=True makes a rounded-square section instead (decanters)."""
    profile = refine(profile)
    bm = bmesh.new()
    rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        c, s = math.cos(a), math.sin(a)
        if square:   # superellipse: flat sides, soft corners
            k = 8.0
            d = (abs(c) ** k + abs(s) ** k) ** (-1.0 / k)
            c, s = c * d, s * d
        rings.append([bm.verts.new((at[0] + r * c, at[1] + r * s, at[2] + z)) for r, z in profile])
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


def tube(name, points, radius, material, segs=32):
    bm = bmesh.new()
    rings = []
    n = len(points)
    for i, p in enumerate(points):
        t = (points[min(i + 1, n - 1)] - points[max(i - 1, 0)]).normalized()
        side = t.cross(Vector((0, 0, 1)))
        if side.length < 1e-4:
            side = t.cross(Vector((0, 1, 0)))
        side.normalize()
        nrm = side.cross(t).normalized()
        rings.append([bm.verts.new(p + (side * math.cos(2 * math.pi * s / segs) + nrm * math.sin(2 * math.pi * s / segs)) * radius)
                      for s in range(segs)])
    for i in range(n - 1):
        for s in range(segs):
            bm.faces.new((rings[i][s], rings[i][(s + 1) % segs], rings[i + 1][(s + 1) % segs], rings[i + 1][s]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = new_obj(name, bm, material)
    for p in o.data.polygons:
        p.use_smooth = True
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


def plane_uv(o, w, h):
    """0..1 UVs across the X/Z face (flame and water planes)."""
    me = o.data
    uvl = me.uv_layers.new(name="UVMap")
    xs = [v.co.x for v in me.vertices]; zs = [v.co.z for v in me.vertices]
    x0, z0 = min(xs), min(zs)
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = ((co.x - x0) / w, (co.z - z0) / h)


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


# ---------------------------------------------------------------- back bar 200 x 50 x 92
def wetbar():
    W, D, H = 2.0, 0.5, 0.92
    hw, yf = W / 2, -D / 2
    p = [box("carcass", -hw, hw, yf + 0.02, D / 2, 0.08, H - 0.03, BLACK),
         box("plinth", -hw + 0.02, hw - 0.02, yf + 0.06, D / 2, 0.0, 0.08, BLACK)]
    top = box("top", -hw - 0.01, hw + 0.01, yf - 0.02, D / 2, H - 0.03, H, STONE, 0.003)
    p.append(top)
    # four walnut doors with a thin reveal and a black edge pull at the top
    n = 4
    dw = W / n
    for i in range(n):
        x0 = -hw + i * dw + 0.003
        p.append(box(f"door{i}", x0, x0 + dw - 0.006, yf - 0.002, yf + 0.02, 0.09, H - 0.045, WALNUT, 0.002))
        p.append(box(f"pull{i}", x0 + 0.06, x0 + dw - 0.06, yf - 0.012, yf - 0.002, H - 0.06, H - 0.047, BLACK))
    # LED strip under the top's front edge
    p.append(box("led", -hw + 0.02, hw - 0.02, yf - 0.012, yf - 0.004, H - 0.034, H - 0.031, LED))
    # bar sink (recess drawn as a steel liner sitting in the top) and gooseneck faucet, at the right
    sx = 0.55
    p.append(box("sink_rim", sx - 0.19, sx + 0.19, -0.165, 0.165, H - 0.0005, H + 0.0015, STEEL))
    p.append(box("sink_well", sx - 0.175, sx + 0.175, -0.15, 0.15, H + 0.0015, H + 0.0025, BLACK))
    base = Vector((sx, 0.2, H))
    pts = [base, base + Vector((0, 0, 0.22))]
    for k in range(1, 9):
        a = math.pi * k / 8
        pts.append(base + Vector((0, -0.08 + 0.08 * math.cos(a), 0.22 + 0.08 * math.sin(a))))
    pts.append(pts[-1] + Vector((0, 0, -0.05)))
    p.append(tube("faucet", pts, 0.011, STEEL))
    p.append(lathe("faucet_base", [(0.0, 0.0), (0.026, 0.0), (0.026, 0.02), (0.0, 0.02)], STEEL, at=(sx, 0.2, H)))
    return join("wetbar", p)


# ---------------------------------------------------------------- bottles and glasses (origin at the base)
def bottle_wine():
    prof = [(0, 0), (0.038, 0.002), (0.038, 0.2), (0.03, 0.235), (0.015, 0.255), (0.014, 0.3), (0, 0.3)]
    liquid = [(0, 0.004), (0.034, 0.006), (0.034, 0.19), (0, 0.19)]
    return join("bottle_wine", [lathe("g", prof, GREEN), lathe("l", liquid, RED),
                                lathe("cap", [(0, 0.27), (0.0155, 0.27), (0.0155, 0.302), (0, 0.302)], GOLD),
                                lathe("lab", [(0.0385, 0.07), (0.0385, 0.15)], LABEL)])


def bottle_champagne():
    prof = [(0, 0), (0.045, 0.002), (0.045, 0.18), (0.036, 0.22), (0.017, 0.26), (0.016, 0.30), (0, 0.30)]
    return join("bottle_champagne", [lathe("g", prof, BLACK),
                                     lathe("foil", [(0, 0.245), (0.0175, 0.245), (0.0175, 0.305), (0, 0.305)], GOLD),
                                     lathe("lab", [(0.0455, 0.08), (0.0455, 0.14)], LABEL)])


def decanter():
    shell = [(0, 0), (0.05, 0.002), (0.05, 0.17), (0.035, 0.19), (0.016, 0.2), (0.016, 0.215), (0, 0.215)]
    liq = [(0, 0.006), (0.044, 0.008), (0.044, 0.12), (0, 0.12)]
    stopper = [(0, 0.21), (0.012, 0.21), (0.012, 0.22), (0.022, 0.225), (0.026, 0.24), (0.02, 0.255), (0, 0.258)]
    return join("decanter", [lathe("g", shell, GLASS, square=True), lathe("l", liq, AMBER, square=True),
                             lathe("s", stopper, GLASS)])


def bottle_gin():
    prof = [(0, 0), (0.042, 0.002), (0.044, 0.19), (0.03, 0.22), (0.016, 0.235), (0.015, 0.255), (0, 0.255)]
    liq = [(0, 0.005), (0.038, 0.006), (0.04, 0.17), (0, 0.17)]
    return join("bottle_gin", [lathe("g", prof, GLASS, square=True), lathe("l", liq, GREEN, square=True),
                               lathe("cap", [(0, 0.25), (0.018, 0.25), (0.018, 0.272), (0, 0.272)], BLACK),
                               box("lab", -0.03, 0.03, -0.0445, -0.043, 0.07, 0.13, LABEL)])


def glass_rocks():
    return join("glass_rocks", [lathe("g", [(0, 0), (0.04, 0), (0.042, 0.09), (0.039, 0.09), (0.037, 0.015), (0, 0.015)], GLASS)])


def glass_wine():
    prof = [(0, 0), (0.038, 0), (0.038, 0.004), (0.004, 0.008), (0.004, 0.10), (0.03, 0.12), (0.043, 0.16),
            (0.037, 0.22), (0.035, 0.22), (0.04, 0.16), (0.0, 0.105)]
    return join("glass_wine", [lathe("g", prof, GLASS)])


def ice_bucket():
    return join("ice_bucket", [lathe("b", [(0, 0), (0.08, 0), (0.095, 0.2), (0.09, 0.2), (0.075, 0.01), (0, 0.01)], STEEL),
                               tube("h0", [Vector((-0.098, 0, 0.17)), Vector((-0.11, 0, 0.17))], 0.006, STEEL),
                               tube("h1", [Vector((0.098, 0, 0.17)), Vector((0.11, 0, 0.17))], 0.006, STEEL)])


def tray():
    return join("tray", [box("t", -0.25, 0.25, -0.15, 0.15, 0.0, 0.006, BLACK, 0.002),
                         box("r0", -0.25, 0.25, -0.15, -0.144, 0.0, 0.03, BLACK), box("r1", -0.25, 0.25, 0.144, 0.15, 0.0, 0.03, BLACK),
                         box("r2", -0.25, -0.244, -0.15, 0.15, 0.0, 0.03, BLACK), box("r3", 0.244, 0.25, -0.15, 0.15, 0.0, 0.03, BLACK)])


# ---------------------------------------------------------------- hall tree 90 x 38 x 185
def hall_tree():
    W, D, H = 0.9, 0.38, 1.85
    hw = W / 2
    s = 0.02     # square steel tube
    p = []
    for x in (-hw, hw - s):
        p.append(box(f"post_b{x}", x, x + s, D / 2 - s, D / 2, 0, H, BLACK))        # back uprights to the top shelf
        p.append(box(f"post_f{x}", x, x + s, -D / 2, -D / 2 + s, 0, 0.46, BLACK))  # front legs to the bench
        p.append(box(f"rail_s{x}", x, x + s, -D / 2, D / 2, 0.44, 0.46, BLACK))
        p.append(box(f"rail_l{x}", x, x + s, -D / 2, D / 2, 0.08, 0.10, BLACK))
        p.append(box(f"arm{x}", x, x + s, 0.0, D / 2, H - 0.05, H - 0.03, BLACK))
    p.append(box("bench", -hw - 0.01, hw + 0.01, -D / 2 - 0.01, D / 2, 0.46, 0.495, WALNUT, 0.004))
    p.append(box("shelf_lo", -hw + s, hw - s, -D / 2 + 0.03, D / 2 - s, 0.10, 0.12, WALNUT, 0.002))
    p.append(box("top", -hw - 0.01, hw + 0.01, -0.01, D / 2, H - 0.03, H, WALNUT, 0.003))
    p.append(box("back", -hw + s, hw - s, D / 2 - 0.012, D / 2 - 0.002, 0.70, H - 0.03, WALNUT, 0.002))
    p.append(box("hook_rail", -hw + s, hw - s, D / 2 - 0.03, D / 2 - 0.012, 1.56, 1.62, BLACK))
    for i in range(5):
        x = -0.32 + i * 0.16
        y0 = D / 2 - 0.03
        p.append(tube(f"hook{i}", [Vector((x, y0, 1.59)), Vector((x, y0 - 0.06, 1.59)), Vector((x, y0 - 0.085, 1.62)),
                                   Vector((x, y0 - 0.09, 1.65))], 0.006, BLACK, 10))
    return join("hall_tree", p)


# ---------------------------------------------------------------- linear electric fireplace 152 x 46 x 14
def fireplace():
    W, H, D = 1.52, 0.46, 0.14
    hw = W / 2
    t = 0.03     # face trim round the opening, standing 12 mm proud of the wall
    p = [box("trim_t", -hw - t, hw + t, -0.012, 0.0, H, H + t, BLACK), box("trim_b", -hw - t, hw + t, -0.012, 0.0, -t, 0.0, BLACK),
         box("trim_l", -hw - t, -hw, -0.012, 0.0, 0.0, H, BLACK), box("trim_r", hw, hw + t, -0.012, 0.0, 0.0, H, BLACK),
         box("floor", -hw, hw, 0.0, D, 0.0, 0.02, BLACK), box("ceil", -hw, hw, 0.0, D, H - 0.02, H, BLACK)]
    # firebox back and floor read dark; the LED strips sit inside the face, bottom and both sides
    p.append(box("back", -hw + 0.02, hw - 0.02, D - 0.02, D - 0.01, 0.02, H - 0.02, SLATE))
    p.append(box("led_b", -hw + 0.03, hw - 0.03, -0.008, 0.0, 0.03, 0.045, BLUE))
    for x in (-hw + 0.03, hw - 0.045):
        p.append(box(f"led_s{x}", x, x + 0.015, -0.008, 0.0, 0.045, H - 0.04, BLUE))
    # crystal ember bed
    for i in range(46):
        x = -hw + 0.06 + i * (W - 0.12) / 45
        y = 0.04 + 0.05 * ((i * 7) % 5) / 4
        r = 0.012 + 0.006 * ((i * 3) % 4) / 3
        p.append(lathe(f"c{i}", [(0, 0), (r, 0.002), (r * 0.6, r * 1.4), (0, r * 1.6)], BLUE, 6, at=(x, y, 0.05)))
    flame = box("flame", -hw + 0.06, hw - 0.06, 0.07, 0.072, 0.06, H - 0.06, FLAME)
    plane_uv(flame, W - 0.12, H - 0.12)
    p.append(flame)
    p.append(box("glass", -hw + 0.01, hw - 0.01, -0.006, -0.002, 0.01, H - 0.01, GLASS))
    return join("fireplace", p)


# ---------------------------------------------------------------- zen wall waterfall 90 x 190
def waterfall():
    W, H = 0.9, 1.9
    hw = W / 2
    p = [box("frame_l", -hw, -hw + 0.03, -0.08, 0.0, 0.0, H, BLACK),
         box("frame_r", hw - 0.03, hw, -0.08, 0.0, 0.0, H, BLACK),
         box("hood", -hw, hw, -0.10, 0.0, H - 0.09, H, BLACK, 0.003),
         box("slate", -hw + 0.03, hw - 0.03, -0.03, 0.0, 0.14, H - 0.09, SLATE),
         box("trough_front", -hw, hw, -0.16, -0.15, 0.0, 0.14, BLACK, 0.002),
         box("trough_l", -hw, -hw + 0.01, -0.16, 0.0, 0.0, 0.14, BLACK), box("trough_r", hw - 0.01, hw, -0.16, 0.0, 0.0, 0.14, BLACK),
         box("trough_floor", -hw, hw, -0.16, 0.0, 0.0, 0.09, BLACK),
         box("light", -hw + 0.06, hw - 0.06, -0.085, -0.07, H - 0.092, H - 0.09, LED)]
    water = box("water", -hw + 0.05, hw - 0.05, -0.034, -0.03, 0.12, H - 0.095, WATER)
    plane_uv(water, W - 0.1, H - 0.215)
    p.append(water)
    p.append(box("pool", -hw + 0.03, hw - 0.03, -0.15, -0.01, 0.10, 0.125, WATER))
    k = 0
    for row in range(3):
        for i in range(11):
            x = -hw + 0.07 + i * 0.075 + (0.035 if row % 2 else 0)
            if x > hw - 0.05:
                continue
            y = -0.13 + row * 0.045
            r = 0.026 + 0.008 * ((i * 5 + row) % 3) / 2
            p.append(lathe(f"p{k}", [(0, 0), (r, 0.004), (r * 1.05, r * 0.4), (r * 0.7, r * 0.75), (0, r * 0.85)],
                           PEBBLE, 12, at=(x, y, 0.115)))
            k += 1
    return join("waterfall", p)


pieces = {"wetbar": wetbar(), "bottle_wine": bottle_wine(), "bottle_champagne": bottle_champagne(),
          "decanter": decanter(), "bottle_gin": bottle_gin(), "glass_rocks": glass_rocks(), "glass_wine": glass_wine(),
          "ice_bucket": ice_bucket(), "tray": tray(), "hall_tree": hall_tree(), "fireplace": fireplace(),
          "waterfall": waterfall()}


def export(o, name):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    saved = o.location.copy()
    o.location = (0, 0, 0)
    bpy.ops.export_scene.fbx(filepath=OUT + name + ".fbx", use_selection=True, apply_unit_scale=True,
                             mesh_smooth_type="FACE", use_tspace=True, add_leaf_bones=False, bake_anim=False)
    o.location = saved
    print(f"CEODECOR {name}: {len(o.data.polygons)} faces, dims {tuple(round(d, 3) for d in o.dimensions)}, "
          f"materials {[m.name for m in o.data.materials]}")


for name, o in pieces.items():
    export(o, name)

# ---------------------------------------------------------------- preview renders
scene.render.engine = "CYCLES"
scene.cycles.samples = 64
scene.render.resolution_x, scene.render.resolution_y = 1000, 800
world = bpy.data.worlds.new("w"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.85, 0.86, 0.88, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.4
bpy.ops.mesh.primitive_plane_add(size=20)
bpy.context.active_object.data.materials.append(mat("floor", (0.3, 0.25, 0.2), 0.6))
bpy.ops.mesh.primitive_cube_add(); wall = bpy.context.active_object
wall.scale = (5, 0.05, 2); wall.location = (0, 0.3, 2); wall.data.materials.append(mat("wall", (0.7, 0.7, 0.68), 0.8))
bpy.ops.object.light_add(type="AREA", location=(1.0, -3.0, 2.5))
key = bpy.context.active_object; key.data.energy = 400; key.data.size = 2.5
key.rotation_euler = (math.radians(60), 0, math.radians(20))
cam_data = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam); scene.camera = cam


def render(name, show, target, dist, yaw, pitch, lens=35):
    for o in pieces.values():
        o.hide_render = o not in show
    cam_data.lens = lens
    d = Vector((math.sin(math.radians(yaw)) * math.cos(math.radians(pitch)),
                -math.cos(math.radians(yaw)) * math.cos(math.radians(pitch)), math.sin(math.radians(pitch))))
    cam.location = Vector(target) + d * dist
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + name + ".png"
    bpy.ops.render.render(write_still=True)


bar = pieces["wetbar"]; bar.location = (0, 0.05, 0)
H = 0.92
spots = {"tray": (-0.45, 0.1), "decanter": (-0.55, 0.12), "bottle_wine": (-0.62, 0.17), "bottle_gin": (-0.38, 0.14),
         "bottle_champagne": (-0.1, 0.17), "ice_bucket": (0.15, 0.1), "glass_rocks": (-0.38, -0.05), "glass_wine": (0.0, -0.05)}
for k, (x, y) in spots.items():
    pieces[k].location = (x, y, H + (0.006 if k not in ("tray", "ice_bucket", "bottle_champagne", "glass_wine") else 0))
render("r_bar", [bar] + [pieces[k] for k in spots], (0, 0, 0.9), 3.0, 20, 15)
wall.location = (0, 0.25, 2)
render("r_hall", [pieces["hall_tree"]], (0, 0, 0.95), 3.2, 25, 10)
f = pieces["fireplace"]; f.location = (0, 0.25 - 0.14, 0.5)
w = pieces["waterfall"]; w.location = (1.6, 0.2, 0)
render("r_fire_water", [f, w], (0.8, 0, 0.9), 4.5, 15, 8)
print("CEODECOR renders done")
