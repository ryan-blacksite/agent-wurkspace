"""CEO wet bar bottles, rebuilt with real bottle shapes (2026-12-09).

Ryan, after the refinement pass: "give the bottles real bottle shapes". The first set (ceo_decor_build.py) were
straight lathes with a block of liquid inside a square shell, so on the shelf they read as green and orange boxes.

References (Wikimedia Commons, kept out of the repo):
- Wine: File:Château Recougne Bordeaux Supérieur red wine.jpg. A Bordeaux bottle: straight sides, high rounded
  shoulders, a straight neck with a lip ring, a capsule over the top eighth, a paper label on the front only.
- Champagne: File:J. L. Vergnon Murmure Champagne - November 2023 - Sarah Stierch.jpg. Dark green glass, wider than
  wine, long sloping shoulders, a large front label.
- Back bar mix: File:Two shelves full of liquor bottles (Portland, Oregon - 2014).jpg. Round spirit bottles with
  short necks and screw caps; gin in green glass.
- Decanter: Commons had no usable photo (searches for whisky and crystal decanters returned museum flasks), so it
  follows the standard square cut-glass decanter: a heavy base, straight sides, a short neck with a flange, and a
  faceted ball stopper.

Measurements, metres (750 ml bottles):
- Wine: 30.0 tall, 7.5 across; sides straight to 19.5; shoulder to a 2.9 neck by 22.5; lip ring 3.1 at 28.6-30.0;
  capsule from 25.8 up; label 8.5 tall from 7.0, a third of the way round.
- Champagne: 30.5 tall, 8.8 across; sides straight to 14.5; shoulder slopes to a 3.0 neck by 23.5; foil from 21.0
  up over the cork bulge (3.6 across); label 8.0 tall from 5.5.
- Gin: 25.5 tall, 8.2 across; slight taper in to the base; round shoulder at 15.5-18.5 to a 3.2 neck; steel screw
  cap 3.4 across from 22.6; label 6.5 tall from 5.0.
- Labels carry two thin printed rules (gold on the wines, red on the gin) so they don't read as blank stickers.
- Decanter: 9.6 square, body 15.5 tall with a 1.4 base, neck 3.4 across with a 4.4 flange at 19.0; stopper to 25.5;
  whisky to 9.5.

Every piece has its label facing -Y (Unreal +Y after export), origin at the middle of the base.
Usage:  blender --background --factory-startup --python ceo_bottles_build.py -- <work folder>
Writes bottle_wine.fbx, bottle_champagne.fbx, bottle_gin.fbx, decanter.fbx and r_bottles.png there.
"""
import bpy, bmesh, math, sys
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1].rstrip("/\\") + "/"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
SEGS = 48


def mat(name, rgb, rough, metal=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if alpha < 1:
        p.inputs["Transmission Weight"].default_value = 1.0
    return m


# slot names are what floor1_ceo_refine.py maps to Unreal materials
GLASS_DARK = mat("glass_green", (0.004, 0.014, 0.008), 0.06)     # wine and champagne: near-black green
GLASS_GIN = mat("glass_gin", (0.008, 0.05, 0.028), 0.06)         # gin: emerald
CRYSTAL = mat("crystal", (0.95, 0.97, 0.97), 0.02, alpha=0.1)
AMBER = mat("liq_amber", (0.30, 0.10, 0.015), 0.05)
CAPSULE = mat("liq_red", (0.10, 0.004, 0.012), 0.35)             # the wine's burgundy capsule
GOLD = mat("gold", (0.85, 0.65, 0.3), 0.3, 1.0)
STEEL = mat("steel", (0.75, 0.75, 0.74), 0.3, 1.0)
LABEL = mat("label", (0.85, 0.82, 0.74), 0.6)


def new_obj(name, bm, material):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def refine(profile, sub=4):
    """Subdivide an (r, z) outline with Catmull-Rom so curved silhouettes come out smooth, not faceted.
    A point repeated in the outline makes a hard corner there."""
    k = [profile[0]] + list(profile) + [profile[-1]]
    out = []
    for i in range(1, len(k) - 2):
        a, b, c, d = k[i - 1], k[i], k[i + 1], k[i + 2]
        if b == c:
            continue
        for s in range(sub):
            t = s / sub
            pt = [0.5 * (2 * b[j] + (-a[j] + c[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                         + (-a[j] + 3 * b[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(2)]
            out.append((max(0.0, pt[0]), pt[1]))
    out.append(profile[-1])
    return out


def section(angle, square):
    c, s = math.cos(angle), math.sin(angle)
    if square:   # superellipse: flat sides, soft corners
        d = (abs(c) ** 8.0 + abs(s) ** 8.0) ** (-1.0 / 8.0)
        c, s = c * d, s * d
    return c, s


def lathe(name, profile, material, square=False, arc=None, smooth=True):
    """Spin an (r, z) profile round Z. square=True gives a rounded-square section. arc=(a0, a1) in degrees spins
    only part of the way round (a label)."""
    profile = refine(profile) if smooth else profile
    bm = bmesh.new()
    if arc:
        n = max(2, int(SEGS * (arc[1] - arc[0]) / 360.0))
        angles = [math.radians(arc[0] + (arc[1] - arc[0]) * i / n) for i in range(n + 1)]
    else:
        angles = [2 * math.pi * i / SEGS for i in range(SEGS)]
    rings = []
    for a in angles:
        c, s = section(a, square)
        rings.append([bm.verts.new((r * c, r * s, z)) for r, z in profile])
    for i in range(len(rings) - (1 if arc else 0)):
        A, B = rings[i], rings[(i + 1) % len(rings)]
        for j in range(len(profile) - 1):
            bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
    if not arc:
        for idx in (0, len(profile) - 1):
            if profile[idx][0] > 1e-5:
                bm.faces.new([r[idx] for r in rings])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return new_obj(name, bm, material)


def label(name, r, z0, z1, half_angle, square=False):
    """A paper label lying on the glass, centred on the front (-Y)."""
    return lathe(name, [(r + 0.0004, z0), (r + 0.0004, z1)], LABEL, square, arc=(-90 - half_angle, -90 + half_angle),
                 smooth=False)


def trim(name, r, z0, z1, half_angle, material):
    """Two thin printed rules across a label, a little in from its top and bottom edges."""
    out = []
    for i, z in enumerate((z0 + 0.008, z1 - 0.011)):
        out.append(lathe(f"{name}{i}", [(r + 0.0007, z), (r + 0.0007, z + 0.003)], material,
                         arc=(-90 - half_angle + 5, -90 + half_angle - 5), smooth=False))
    return out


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
        plain_uv(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    return o


def bottle_wine():
    R, N = 0.0375, 0.0145
    glass = [(0, 0.012), (0.02, 0.004), (0.034, 0.0), (R, 0.004), (R, 0.004), (R, 0.195), (R, 0.195),
             (0.0355, 0.208), (0.026, 0.220), (0.0165, 0.2265), (N, 0.234), (N, 0.234), (N, 0.286), (N, 0.286),
             (0.0155, 0.287), (0.0155, 0.287), (0.0155, 0.2985), (0.0145, 0.300), (0, 0.300)]
    capsule = [(N + 0.0005, 0.258), (N + 0.0005, 0.258), (N + 0.0005, 0.2858), (0.0161, 0.2868), (0.0161, 0.2868),
               (0.0161, 0.2992), (0.015, 0.3008), (0, 0.3008)]
    return join("bottle_wine", [lathe("g", glass, GLASS_DARK), lathe("cap", capsule, CAPSULE),
                                label("lab", R, 0.070, 0.155, 62), *trim("t", R, 0.070, 0.155, 62, GOLD)])


def bottle_champagne():
    R, N = 0.044, 0.015
    glass = [(0, 0.016), (0.022, 0.006), (0.039, 0.0), (R, 0.005), (R, 0.005), (R, 0.145), (R, 0.145),
             (0.0425, 0.165), (0.036, 0.190), (0.026, 0.213), (0.018, 0.228), (N, 0.240), (N, 0.240), (N, 0.280),
             (N, 0.280), (0, 0.280)]
    # the foil lies on the glass from the top of the shoulder up, then over the cork and its wire cage
    foil = [(0.0308, 0.203), (0.0308, 0.203), (0.0268, 0.213), (0.0188, 0.228), (N + 0.0008, 0.2405),
            (N + 0.0008, 0.2405), (N + 0.0008, 0.270), (N + 0.0008, 0.270), (0.0165, 0.276), (0.018, 0.287), (0.0175, 0.298), (0.013, 0.3045), (0, 0.305)]
    return join("bottle_champagne", [lathe("g", glass, GLASS_DARK), lathe("foil", foil, GOLD),
                                     label("lab", R, 0.055, 0.135, 58), *trim("t", R, 0.055, 0.135, 58, GOLD)])


def bottle_gin():
    N = 0.016
    glass = [(0, 0.008), (0.02, 0.003), (0.035, 0.0), (0.039, 0.004), (0.039, 0.004), (0.041, 0.155), (0.041, 0.155),
             (0.039, 0.170), (0.030, 0.181), (0.020, 0.186), (N, 0.192), (N, 0.192), (N, 0.226), (N, 0.226),
             (0.0172, 0.227), (0.0172, 0.232), (0, 0.232)]
    cap = [(0.017, 0.226), (0.017, 0.226), (0.017, 0.2535), (0.016, 0.255), (0, 0.255)]
    ring = [(0.0176, 0.2225), (0.0176, 0.2225), (0.0176, 0.2262), (0.0176, 0.2262)]
    return join("bottle_gin", [lathe("g", glass, GLASS_GIN), lathe("cap", cap, STEEL), lathe("ring", ring, STEEL),
                               label("lab", 0.0405, 0.050, 0.115, 68), *trim("t", 0.0405, 0.050, 0.115, 68, CAPSULE)])


def decanter():
    S = 0.048
    shell = [(0, 0.0), (S - 0.004, 0.0), (S, 0.004), (S, 0.004), (S, 0.140), (S, 0.140), (S - 0.004, 0.150),
             (0.030, 0.160), (0.019, 0.166), (0.017, 0.172), (0.017, 0.172), (0.017, 0.186), (0.017, 0.186),
             (0.022, 0.188), (0.022, 0.188), (0.022, 0.192), (0.022, 0.192),
             # back down the inside: thick glass, heavy base
             (0.0135, 0.192), (0.0135, 0.192), (0.0135, 0.170), (0.027, 0.156), (S - 0.008, 0.147), (S - 0.005, 0.138),
             (S - 0.005, 0.138), (S - 0.005, 0.016), (S - 0.008, 0.014), (0, 0.014)]
    whisky = [(0, 0.0145), (S - 0.0085, 0.0145), (S - 0.0056, 0.017), (S - 0.0056, 0.017), (S - 0.0056, 0.095),
              (S - 0.0056, 0.095), (0, 0.095)]
    stem = [(0, 0.176), (0.0128, 0.176), (0.0128, 0.176), (0.0128, 0.194), (0.0128, 0.194), (0.0185, 0.196),
            (0.0185, 0.196), (0.0185, 0.200), (0.010, 0.204), (0.010, 0.204)]
    # faceted ball stopper: an eight-sided cut-glass knob
    knob = lathe("k", [(0.010, 0.204), (0.022, 0.216), (0.026, 0.230), (0.022, 0.244), (0.012, 0.253), (0, 0.255)],
                 CRYSTAL, smooth=False)
    bm = bmesh.new(); bm.from_mesh(knob.data)
    for v in bm.verts:    # snap the ring to eight facets
        a = math.atan2(v.co.y, v.co.x); r = math.hypot(v.co.x, v.co.y)
        q = round(a / (math.pi / 4)) * (math.pi / 4)
        v.co.x, v.co.y = r * math.cos(q), r * math.sin(q)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    bm.to_mesh(knob.data); bm.free()
    for p in knob.data.polygons:
        p.use_smooth = False
    return join("decanter", [lathe("g", shell, CRYSTAL, square=True), lathe("l", whisky, AMBER, square=True),
                             lathe("s", stem, CRYSTAL), knob])


pieces = {f.__name__: f() for f in (bottle_wine, bottle_champagne, bottle_gin, decanter)}
for name, o in pieces.items():
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=OUT + name + ".fbx", use_selection=True, apply_unit_scale=True,
                             mesh_smooth_type="FACE", use_tspace=True, add_leaf_bones=False, bake_anim=False)
    print(f"CEOBOTTLES {name}: {len(o.data.polygons)} faces, dims {tuple(round(d, 3) for d in o.dimensions)}, "
          f"materials {[m.name for m in o.data.materials]}")

# ---------------------------------------------------------------- preview render: the four on a walnut shelf
scene.render.engine = "CYCLES"
scene.cycles.samples = 96
scene.render.resolution_x, scene.render.resolution_y = 1400, 800
world = bpy.data.worlds.new("w"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.85, 0.86, 0.88, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
bpy.ops.mesh.primitive_cube_add(); shelf = bpy.context.active_object
shelf.scale = (0.6, 0.14, 0.02); shelf.location = (0, 0, -0.02); shelf.data.materials.append(mat("walnut", (0.16, 0.085, 0.045), 0.5))
bpy.ops.mesh.primitive_cube_add(); wall = bpy.context.active_object
wall.scale = (2, 0.02, 1); wall.location = (0, 0.16, 0.5); wall.data.materials.append(mat("wall", (0.10, 0.06, 0.035), 0.6))
bpy.ops.object.light_add(type="AREA", location=(0.5, -1.4, 0.9))
key = bpy.context.active_object; key.data.energy = 60; key.data.size = 1.0
key.rotation_euler = (math.radians(62), 0, math.radians(18))
bpy.ops.object.light_add(type="AREA", location=(0, -0.02, 0.42))
strip = bpy.context.active_object; strip.data.energy = 8; strip.data.shape = "RECTANGLE"
strip.data.size, strip.data.size_y = 1.1, 0.02
for i, k in enumerate(("bottle_wine", "bottle_champagne", "bottle_gin", "decanter")):
    pieces[k].location = (-0.33 + 0.22 * i, 0, 0)
cam_data = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam); scene.camera = cam
cam_data.lens = 60
cam.location = (0.2, -1.7, 0.30)
cam.rotation_euler = (Vector((0, 0, 0.14)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.render.filepath = OUT + "r_bottles.png"
bpy.ops.render.render(write_still=True)
print("CEOBOTTLES render done")
