"""Photoreal refinement of five of Katrina's pieces, Cycles, headless bpy.

Keeps each piece's footprint, height, pivot (floor at Z=0, centre of
footprint) and -Y front from piece_specs.py, and upgrades geometry detail,
bevels, procedural materials and lighting.

usage: python hq_pieces.py OUTDIR RES SAMPLES [piece ...]
"""
import sys, os, math, random
import bpy, bmesh
from mathutils import Vector, Euler

OUT, RES, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
ONLY = sys.argv[4:]
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = SPP
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.015
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 10
    sc.cycles.glossy_bounces = 6
    sc.cycles.transmission_bounces = 8
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.render.resolution_x = sc.render.resolution_y = RES
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    return sc

def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob

# --------------------------------------------------------------- materials
MATS = {}
def _new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes, nt.links, nt.nodes["Principled BSDF"]

def node(nodes, kind, **inputs):
    n = nodes.new(kind)
    for k, v in inputs.items():
        n.inputs[k].default_value = v
    return n

def ramp(nodes, stops):
    r = nodes.new("ShaderNodeValToRGB")
    els = r.color_ramp.elements
    els[0].position, els[0].color = stops[0][0], (*stops[0][1], 1)
    els[1].position, els[1].color = stops[-1][0], (*stops[-1][1], 1)
    for pos, col in stops[1:-1]:
        e = els.new(pos); e.color = (*col, 1)
    return r

def coords(nodes, links, scale, rot=(0, 0, 0)):
    tc = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    mp.inputs["Rotation"].default_value = rot
    links.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp.outputs["Vector"]

def bump_into(nodes, links, bsdf, height_socket, strength, dist):
    b = node(nodes, "ShaderNodeBump", Strength=strength, Distance=dist)
    links.new(height_socket, b.inputs["Height"])
    links.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    return b

def wood(name, axis="X", dark=(0.055, 0.024, 0.011), light=(0.20, 0.098, 0.045), coat=0.35):
    key = (name, axis)
    if key in MATS: return MATS[key]
    m, nt, n, l, b = _new(f"{name}_{axis}")
    sc = {"X": (0.3, 16, 16), "Y": (16, 0.3, 16), "Z": (16, 16, 0.3)}[axis]
    v = coords(n, l, sc)
    grain = node(n, "ShaderNodeTexNoise", Scale=2.2, Detail=12.0, Roughness=0.62, Distortion=0.6)
    l.new(v, grain.inputs["Vector"])
    figure = node(n, "ShaderNodeTexNoise", Scale=0.6, Detail=3.0)
    l.new(v, figure.inputs["Vector"])
    mix = node(n, "ShaderNodeMath"); mix.operation = "MULTIPLY_ADD"
    l.new(grain.outputs["Fac"], mix.inputs[0]); mix.inputs[1].default_value = 1.0
    l.new(figure.outputs["Fac"], mix.inputs[2])
    mix2 = node(n, "ShaderNodeMath"); mix2.operation = "MULTIPLY"; mix2.inputs[1].default_value = 0.5
    l.new(mix.outputs[0], mix2.inputs[0])
    mid = tuple((a + c) / 2 for a, c in zip(dark, light))
    r = ramp(n, [(0.38, dark), (0.5, mid), (0.62, light)])
    l.new(mix2.outputs[0], r.inputs["Fac"])
    l.new(r.outputs["Color"], b.inputs["Base Color"])
    psc = {"X": (2, 160, 160), "Y": (160, 2, 160), "Z": (160, 160, 2)}[axis]
    pores = node(n, "ShaderNodeTexNoise", Scale=1.0, Detail=2.0)
    l.new(coords(n, l, psc), pores.inputs["Vector"])
    bump_into(n, l, b, pores.outputs["Fac"], 0.12, 0.0006)
    b.inputs["Roughness"].default_value = 0.38
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.12
    MATS[key] = m
    return m

def leather(name, color, rough=0.42, coat=0.12):
    if name in MATS: return MATS[name]
    m, nt, n, l, b = _new(name)
    v = coords(n, l, (1, 1, 1))
    var = node(n, "ShaderNodeTexNoise", Scale=7.0, Detail=6.0)
    l.new(v, var.inputs["Vector"])
    c = color
    r = ramp(n, [(0.3, tuple(x * 0.72 for x in c)), (0.7, tuple(min(1, x * 1.18) for x in c))])
    l.new(var.outputs["Fac"], r.inputs["Fac"])
    l.new(r.outputs["Color"], b.inputs["Base Color"])
    grain = n.new("ShaderNodeTexVoronoi"); grain.inputs["Scale"].default_value = 420.0
    l.new(v, grain.inputs["Vector"])
    wr = node(n, "ShaderNodeTexNoise", Scale=9.0, Detail=8.0, Roughness=0.7)
    l.new(v, wr.inputs["Vector"])
    add = node(n, "ShaderNodeMath"); add.operation = "MULTIPLY_ADD"
    l.new(wr.outputs["Fac"], add.inputs[0]); add.inputs[1].default_value = 0.6
    l.new(grain.outputs["Distance"], add.inputs[2])
    bump_into(n, l, b, add.outputs[0], 0.35, 0.0007)
    rr = ramp(n, [(0.3, (rough - 0.08,) * 3), (0.7, (rough + 0.1,) * 3)])
    l.new(var.outputs["Fac"], rr.inputs["Fac"])
    l.new(rr.outputs["Color"], b.inputs["Roughness"])
    b.inputs["Sheen Weight"].default_value = 0.15
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.3
    MATS[name] = m
    return m

def simple(name, color, metallic=0.0, rough=0.5, aniso=0.0, coat=0.0, emit=None, estr=0.0,
           sheen=0.0, transmission=0.0, ior=1.45, subsurface=0.0):
    if name in MATS: return MATS[name]
    m, nt, n, l, b = _new(name)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    b.inputs["Anisotropic"].default_value = aniso
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Transmission Weight"].default_value = transmission
    b.inputs["IOR"].default_value = ior
    b.inputs["Subsurface Weight"].default_value = subsurface
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = estr
    MATS[name] = m
    return m

def brushed(name, color, rough=0.22, axis="Z"):
    if name in MATS: return MATS[name]
    m, nt, n, l, b = _new(name)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Anisotropic"].default_value = 0.65
    sc = {"X": (1, 900, 900), "Y": (900, 1, 900), "Z": (900, 900, 1)}[axis]
    s = node(n, "ShaderNodeTexNoise", Scale=1.0, Detail=4.0)
    l.new(coords(n, l, sc), s.inputs["Vector"])
    rr = ramp(n, [(0.3, (rough - 0.06,) * 3), (0.7, (rough + 0.06,) * 3)])
    l.new(s.outputs["Fac"], rr.inputs["Fac"])
    l.new(rr.outputs["Color"], b.inputs["Roughness"])
    MATS[name] = m
    return m

def marble(name):
    if name in MATS: return MATS[name]
    m, nt, n, l, b = _new(name)
    v = coords(n, l, (1, 1, 1))
    w = n.new("ShaderNodeTexWave")
    w.inputs["Scale"].default_value = 2.2
    w.inputs["Distortion"].default_value = 14.0
    w.inputs["Detail"].default_value = 12.0
    w.inputs["Detail Roughness"].default_value = 0.6
    l.new(v, w.inputs["Vector"])
    r = ramp(n, [(0.0, (0.82, 0.81, 0.79)), (0.46, (0.80, 0.79, 0.77)),
                 (0.5, (0.42, 0.41, 0.40)), (0.54, (0.80, 0.79, 0.77)), (1.0, (0.86, 0.85, 0.83))])
    l.new(w.outputs["Fac"], r.inputs["Fac"])
    l.new(r.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.12
    b.inputs["Subsurface Weight"].default_value = 0.15
    b.inputs["Coat Weight"].default_value = 0.2
    MATS[name] = m
    return m

def linen_shade(name, color=(0.85, 0.80, 0.70)):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Sheen Weight"].default_value = 0.4
    weave = n.new("ShaderNodeTexWave"); weave.inputs["Scale"].default_value = 260
    weave.bands_direction = "Z"
    l.new(coords(n, l, (1, 1, 1)), weave.inputs["Vector"])
    bump_into(n, l, b, weave.outputs["Fac"], 0.15, 0.0003)
    tr = n.new("ShaderNodeBsdfTranslucent"); tr.inputs["Color"].default_value = (1.0, 0.82, 0.58, 1)
    mix = n.new("ShaderNodeMixShader"); mix.inputs["Fac"].default_value = 0.45
    out = n["Material Output"]
    l.new(b.outputs[0], mix.inputs[1]); l.new(tr.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], out.inputs["Surface"])
    MATS[name] = m
    return m

def plaster():
    if "plaster" in MATS: return MATS["plaster"]
    m, nt, n, l, b = _new("plaster")
    v = coords(n, l, (1, 1, 1))
    ns = node(n, "ShaderNodeTexNoise", Scale=40.0, Detail=10.0, Roughness=0.7)
    l.new(v, ns.inputs["Vector"])
    big = node(n, "ShaderNodeTexNoise", Scale=1.2, Detail=3.0)
    l.new(v, big.inputs["Vector"])
    r = ramp(n, [(0.35, (0.66, 0.63, 0.59)), (0.65, (0.74, 0.71, 0.67))])
    l.new(big.outputs["Fac"], r.inputs["Fac"])
    l.new(r.outputs["Color"], b.inputs["Base Color"])
    bump_into(n, l, b, ns.outputs["Fac"], 0.05, 0.002)
    b.inputs["Roughness"].default_value = 0.85
    MATS["plaster"] = m
    return m

def floor_mat():
    """Wide white-oak planks with a satin finish."""
    if "floor" in MATS: return MATS["floor"]
    m, nt, n, l, b = _new("floor")
    tc = n.new("ShaderNodeTexCoord")
    brick = n.new("ShaderNodeTexBrick")
    brick.offset = 0.5; brick.offset_frequency = 1; brick.squash = 1.0
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Brick Width"].default_value = 1.8
    brick.inputs["Row Height"].default_value = 0.2
    brick.inputs["Mortar Size"].default_value = 0.0015
    brick.inputs["Color1"].default_value = (1, 1, 1, 1)
    brick.inputs["Color2"].default_value = (0.75, 0.75, 0.75, 1)
    brick.inputs["Mortar"].default_value = (0, 0, 0, 1)
    l.new(tc.outputs["Object"], brick.inputs["Vector"])
    v = coords(n, l, (0.4, 7, 7))
    g = node(n, "ShaderNodeTexNoise", Scale=2.5, Detail=10.0, Roughness=0.6, Distortion=0.5)
    l.new(v, g.inputs["Vector"])
    r = ramp(n, [(0.38, (0.36, 0.26, 0.16)), (0.62, (0.52, 0.39, 0.25))])
    l.new(g.outputs["Fac"], r.inputs["Fac"])
    mul = n.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = 1.0
    l.new(r.outputs["Color"], mul.inputs[6]); l.new(brick.outputs["Color"], mul.inputs[7])
    l.new(mul.outputs[2], b.inputs["Base Color"])
    bump_into(n, l, b, brick.outputs["Fac"], 0.4, 0.002)
    b.inputs["Roughness"].default_value = 0.32
    b.inputs["Coat Weight"].default_value = 0.2
    MATS["floor"] = m
    return m

# --------------------------------------------------------------- geometry
def _obj(name, bm, mat, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me))
    me.materials.append(mat)
    if smooth: me.shade_smooth()
    return ob

def _finish(ob, bevel, seg=3, wn=True):
    if bevel > 0:
        md = ob.modifiers.new("Bevel", "BEVEL")
        md.width = bevel; md.segments = seg; md.limit_method = "ANGLE"
    if wn:
        w = ob.modifiers.new("WN", "WEIGHTED_NORMAL"); w.keep_sharp = True
    return ob

def box(name, size, loc, mat, bevel=0.003, seg=3, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    ob = _obj(name, bm, mat)
    ob.location = loc; ob.rotation_euler = [math.radians(a) for a in rot]
    return _finish(ob, bevel, seg)

def tapered(name, bottom, top, height, loc, mat, bevel=0.002):
    """Box from a bottom (x,y) to a top (x,y) footprint; loc is the bottom centre."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        s = top if v.co.z > 0 else bottom
        v.co.x *= s[0]; v.co.y *= s[1]; v.co.z = (v.co.z + 0.5) * height
    ob = _obj(name, bm, mat); ob.location = loc
    return _finish(ob, bevel)

def cyl(name, r, depth, loc, mat, segs=64, r2=None, rot=(0, 0, 0), bevel=0.0015, caps=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=segs,
                          radius1=r, radius2=r if r2 is None else r2, depth=depth)
    ob = _obj(name, bm, mat); ob.location = loc
    ob.rotation_euler = [math.radians(a) for a in rot]
    return _finish(ob, bevel, 2)

def sphere(name, r, loc, mat, scale=(1, 1, 1)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=r)
    ob = _obj(name, bm, mat); ob.location = loc; ob.scale = scale
    return ob

def cushion(name, size, loc, mat, bulge=0.02, cuts=10, rot=(0, 0, 0), seed=0, sag=0.0):
    """Upholstered block: dense cube, bulged on its two largest faces, subdivided."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    thin = min(range(3), key=lambda i: size[i])
    rnd = random.Random(seed)
    for v in bm.verts:
        nrm = [v.co[i] * 2 for i in range(3)]
        for i in range(3): v.co[i] *= size[i]
        if abs(nrm[thin]) > 0.999:
            a, c = [nrm[i] for i in range(3) if i != thin]
            f = (1 - a * a) * (1 - c * c)
            v.co[thin] += math.copysign(1, nrm[thin]) * bulge * f
            if sag and nrm[thin] > 0:
                v.co[thin] -= sag * f * f
        v.co += Vector([rnd.uniform(-1, 1) * 0.0008 for _ in range(3)])
    ob = _obj(name, bm, mat)
    ob.location = loc; ob.rotation_euler = [math.radians(a) for a in rot]
    s = ob.modifiers.new("Sub", "SUBSURF"); s.levels = 1; s.render_levels = 2
    return ob

def tube(name, pts, r, mat, cyclic=False, poly=False):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = r; cu.bevel_resolution = 6; cu.use_fill_caps = True
    if poly:
        sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for p, c in zip(sp.points, pts): p.co = (*c, 1)
    else:
        sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
        for p, c in zip(sp.bezier_points, pts):
            p.co = c; p.handle_left_type = p.handle_right_type = "AUTO"
    sp.use_cyclic_u = cyclic; sp.use_smooth = True
    ob = link(bpy.data.objects.new(name, cu)); cu.materials.append(mat)
    return ob

def ring(name, r, thick, z, mat, segs=96):
    pts = [(r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z) for i in range(segs)]
    return tube(name, pts, thick, mat, cyclic=True, poly=True)

# ------------------------------------------------------------------ pieces
def desk():
    """Refined from kt.furn.desk.standard (same parts, sizes and pivot)."""
    W = wood("walnut", "X"); WZ = wood("walnut", "Z")
    WL = wood("walnut_light", "X", dark=(0.09, 0.045, 0.02), light=(0.30, 0.16, 0.075))
    brass = brushed("brass", (0.80, 0.58, 0.28), 0.25, "X")
    steel = simple("black_steel", (0.025, 0.025, 0.028), metallic=0.8, rough=0.4)
    pad = leather("leather_pad", (0.012, 0.011, 0.010), rough=0.75, coat=0.0)
    box("top", (1.60, 0.80, 0.045), (0, 0, 0.745), W, bevel=0.006, seg=4)
    box("leg_panel", (0.045, 0.72, 0.72), (-0.74, 0, 0.36), WZ, bevel=0.004)
    box("pedestal", (0.42, 0.72, 0.62), (0.55, 0.0, 0.41), WZ, bevel=0.003)
    box("toe_kick", (0.40, 0.66, 0.10), (0.55, 0.02, 0.05), steel, bevel=0.002)
    for i, z in enumerate((0.60, 0.40, 0.20)):
        zz = 0.40 + (z - 0.40) * 0.97
        box(f"drawer_{i}", (0.404, 0.02, 0.188), (0.55, -0.37, zz + 0.02), WL, bevel=0.003)
        bar_z = zz + 0.06
        cyl(f"pull_{i}", 0.006, 0.18, (0.55, -0.398, bar_z), brass, rot=(0, 90, 0), segs=32)
        for dx in (-0.075, 0.075):
            cyl(f"post_{i}_{dx}", 0.004, 0.022, (0.55 + dx, -0.387, bar_z), brass, rot=(90, 0, 0), segs=24)
    box("modesty", (1.45, 0.025, 0.38), (-0.02, 0.35, 0.52), W, bevel=0.003)
    for x in (-0.70, 0.70):
        for y in (-0.33, 0.33):
            if x < 0:
                cyl(f"glide_{x}_{y}", 0.012, 0.006, (-0.74, y, 0.003), steel, segs=24)
    box("pad", (0.70, 0.42, 0.004), (-0.12, -0.08, 0.7695), pad, bevel=0.0015)

def chair():
    """Rebuilt kt.furn.chair.task in its own footprint: the 5-sided slab base
    and block seat were too crude to refine. Seat height, back position and
    overall size kept."""
    alu = brushed("polished_alu", (0.91, 0.91, 0.92), 0.12, "X")
    chrome = simple("chrome", (0.95, 0.95, 0.96), metallic=1.0, rough=0.06)
    plast = simple("black_plastic", (0.015, 0.015, 0.016), rough=0.35, coat=0.2)
    lea = leather("leather_black", (0.035, 0.032, 0.03))
    cyl("hub", 0.055, 0.06, (0, 0, 0.10), alu, segs=48)
    for k in range(5):
        a = math.radians(90 + 72 * k)
        arm = tapered(f"arm{k}", (0.30, 0.055), (0.30, 0.03), 0.04, (0, 0, 0.07), alu, bevel=0.008)
        for v in arm.data.vertices:
            v.co.x += 0.15; v.co.z -= 0.012 * (v.co.x / 0.30)
            if v.co.x > 0.2: v.co.y *= 0.8
        arm.rotation_euler = (0, 0, a)
        cx, cy = 0.30 * math.cos(a), 0.30 * math.sin(a)
        cyl(f"wheel{k}a", 0.028, 0.016, (cx + 0.012 * math.sin(a), cy - 0.012 * math.cos(a), 0.028),
            plast, rot=(90, 0, math.degrees(a)), segs=32)
        cyl(f"wheel{k}b", 0.028, 0.016, (cx - 0.012 * math.sin(a), cy + 0.012 * math.cos(a), 0.028),
            plast, rot=(90, 0, math.degrees(a)), segs=32)
        sphere(f"hood{k}", 0.026, (cx, cy, 0.045), plast, scale=(1.2, 0.8, 0.9))
    cyl("lift", 0.014, 0.28, (0, 0, 0.27), chrome, segs=32)
    cyl("lift_cover", 0.032, 0.17, (0, 0, 0.19), plast, r2=0.026, segs=48)
    box("mech", (0.24, 0.26, 0.05), (0, 0.02, 0.405), plast, bevel=0.008)
    box("seat_shell", (0.50, 0.48, 0.02), (0, 0, 0.435), alu, bevel=0.006)
    for i in range(4):
        y = -0.18 + i * 0.12
        cushion(f"seat_roll{i}", (0.47, 0.115, 0.065), (0, y, 0.475), lea, bulge=0.012, cuts=8, seed=i)
    tilt = -9
    for i in range(5):
        z = 0.60 + i * 0.105
        y = 0.215 + (z - 0.60) * math.tan(math.radians(9))
        cushion(f"back_roll{i}", (0.44, 0.07, 0.098), (0, y, z), lea, bulge=0.010, cuts=8,
                rot=(tilt, 0, 0), seed=10 + i)
    for s in (-1, 1):
        x = s * 0.245
        tube(f"rail{s}", [(x, -0.22, 0.448), (x, 0.17, 0.448), (x, 0.235, 0.52),
                          (x, 0.30, 0.90), (x, 0.32, 1.06)], 0.011, alu)
        tube(f"armpost{s}", [(s * 0.27, 0.12, 0.44), (s * 0.285, 0.10, 0.56), (s * 0.29, 0.04, 0.63)], 0.013, alu)
        cushion(f"armpad{s}", (0.055, 0.30, 0.035), (s * 0.29, 0.02, 0.645), lea, bulge=0.006, cuts=6)

def sofa():
    """New piece (no sofa in the first set): kt.furn.sofa.lounge, 2.1 x 0.92 x 0.80."""
    cog = leather("leather_cognac", (0.30, 0.12, 0.045), rough=0.38)
    W = wood("walnut", "Z")
    brass = brushed("brass", (0.80, 0.58, 0.28), 0.25, "Z")
    linen = simple("linen_pillow", (0.16, 0.15, 0.13), rough=0.95, sheen=0.3)
    for x in (-0.96, 0.96):
        for y in (-0.36, 0.36):
            tapered(f"leg{x}{y}", (0.035, 0.035), (0.05, 0.05), 0.13, (x, y, 0.02), W)
            cyl(f"ferrule{x}{y}", 0.019, 0.02, (x, y, 0.01), brass, segs=32)
    cushion("base", (2.10, 0.90, 0.17), (0, 0, 0.235), cog, bulge=0.006, cuts=12)
    for s in (-1, 1):
        cushion(f"arm{s}", (0.17, 0.90, 0.30), (s * 0.965, 0, 0.47), cog, bulge=0.012, cuts=10, seed=3 + s)
    cushion("backframe", (1.94, 0.16, 0.42), (0, 0.37, 0.53), cog, bulge=0.01, cuts=12)
    for i, x in enumerate((-0.587, 0, 0.587)):
        cushion(f"seat{i}", (0.58, 0.66, 0.13), (x, -0.07, 0.385), cog, bulge=0.028, sag=0.012,
                cuts=12, rot=(0, 0, random.Random(i).uniform(-0.6, 0.6)), seed=20 + i)
        cushion(f"back{i}", (0.57, 0.17, 0.40), (x, 0.21, 0.63), cog, bulge=0.035, cuts=12,
                rot=(-11, 0, random.Random(9 + i).uniform(-0.8, 0.8)), seed=30 + i)
    cushion("pillow", (0.44, 0.13, 0.42), (-0.70, 0.07, 0.64), linen, bulge=0.06, cuts=12,
            rot=(-18, 0, 14), seed=40)

def shelf():
    """Refined from kt.furn.shelf.builtin: same panels and shelf heights, plus
    books, LED strips and a few objects."""
    W = wood("walnut", "Z"); WX = wood("walnut", "X")
    back = wood("walnut_back", "Z", dark=(0.03, 0.014, 0.008), light=(0.11, 0.055, 0.028), coat=0.1)
    led = simple("led", (1, 0.8, 0.55), emit=(1.0, 0.72, 0.42), estr=14.0)
    paper = simple("pages", (0.78, 0.74, 0.64), rough=0.85)
    gold = simple("gold_foil", (0.85, 0.62, 0.30), metallic=1.0, rough=0.3)
    ceramic = simple("ceramic", (0.80, 0.78, 0.73), rough=0.18, coat=0.4)
    stone = simple("stone_dark", (0.06, 0.06, 0.065), rough=0.5)
    brass = brushed("brass", (0.80, 0.58, 0.28), 0.25, "Z")
    box("back", (1.20, 0.03, 2.00), (0, 0.16, 1.00), back, bevel=0.002)
    box("side_l", (0.04, 0.34, 2.00), (-0.58, 0, 1.00), W, bevel=0.003)
    box("side_r", (0.04, 0.34, 2.00), (0.58, 0, 1.00), W, bevel=0.003)
    box("top", (1.12, 0.34, 0.04), (0, 0, 1.98), WX, bevel=0.003)
    box("bottom", (1.12, 0.34, 0.04), (0, 0, 0.02), WX, bevel=0.003)
    shelves = [0.42, 0.82, 1.22, 1.62]
    for i, z in enumerate(shelves):
        box(f"shelf{i}", (1.12, 0.32, 0.03), (0, 0, z), WX, bevel=0.0025)
    for i, z in enumerate(shelves + [1.96]):
        box(f"led{i}", (1.08, 0.008, 0.004), (0, -0.13, z - 0.017), led, bevel=0)
    palette = [(0.06, 0.08, 0.16), (0.30, 0.05, 0.04), (0.06, 0.14, 0.08), (0.62, 0.55, 0.42),
               (0.03, 0.03, 0.03), (0.38, 0.24, 0.12), (0.22, 0.25, 0.28), (0.55, 0.50, 0.44),
               (0.12, 0.10, 0.09)]
    cover_mats = [simple(f"cover{i}", c, rough=0.6, coat=0.1) for i, c in enumerate(palette)]
    rnd = random.Random(7)
    bays = [(0.04, 0.405), (0.435, 0.805), (0.835, 1.205), (1.235, 1.605), (1.635, 1.96)]
    for bi, (z0, z1) in enumerate(bays):
        x = -0.54
        layout = ["books", "decor", "books", "stack", "books"][bi]
        end = 0.54
        if layout == "decor":
            sphere("vase", 0.075, (0.30, 0.01, z0 + 0.12), ceramic, scale=(1, 1, 1.5))
            cyl("vase_neck", 0.03, 0.08, (0.30, 0.01, z0 + 0.27), ceramic, r2=0.04)
            end = 0.10
        if layout == "stack":
            yz = z0
            for k in range(5):
                th = rnd.uniform(0.025, 0.045); w = rnd.uniform(0.24, 0.30); d = rnd.uniform(0.18, 0.22)
                box(f"st{k}", (w, d, th), (0.32 + rnd.uniform(-0.01, 0.01), 0.0, yz + th / 2), rnd.choice(cover_mats),
                    bevel=0.0015, rot=(0, 0, rnd.uniform(-4, 4)))
                yz += th
            sphere("orb", 0.06, (0.32, 0.0, yz + 0.06), brass)
            cyl("bookend", 0.05, 0.12, (-0.05, 0.02, z0 + 0.06), stone, segs=6)
            end = -0.10
        n = 0
        while x < end and layout != "decor" or (layout == "decor" and x < -0.05):
            h = min(rnd.uniform(0.21, 0.31), z1 - z0 - 0.02)
            t = rnd.uniform(0.022, 0.05); d = rnd.uniform(0.15, 0.22)
            lean = 0
            if rnd.random() < 0.06 and n > 3:
                x += 0.03
            cm = rnd.choice(cover_mats)
            cx, cy, cz = x + t / 2, -0.13 + d / 2 + 0.02, z0 + h / 2
            box(f"b{bi}_{n}_pages", (t - 0.004, d - 0.004, h - 0.008), (cx, cy + 0.002, cz), paper, bevel=0.001)
            for s in (-1, 1):
                box(f"b{bi}_{n}_board{s}", (0.002, d, h), (cx + s * (t / 2 - 0.001), cy, cz), cm, bevel=0.0006)
            box(f"b{bi}_{n}_spine", (t, 0.003, h), (cx, cy - d / 2 + 0.0015, cz), cm, bevel=0.001)
            if rnd.random() < 0.45:
                for zz in (0.03, h - 0.04):
                    box(f"b{bi}_{n}_foil{zz}", (t * 0.7, 0.001, 0.006), (cx, cy - d / 2, z0 + zz), gold, bevel=0)
            x += t + rnd.uniform(0.0, 0.003); n += 1

def floor_lamp():
    """Refined from kt.furn.lamp.floor: same base disc, pole and drum shade sizes."""
    brass = brushed("brass", (0.80, 0.58, 0.28), 0.22, "Z")
    shade = linen_shade("linen_shade")
    bulb = simple("bulb", (1, 0.9, 0.7), emit=(1.0, 0.78, 0.5), estr=30.0)
    cyl("base", 0.16, 0.03, (0, 0, 0.015), marble("marble"), bevel=0.004, segs=96)
    cyl("base_collar", 0.035, 0.02, (0, 0, 0.04), brass, segs=48)
    cyl("pole", 0.0115, 1.55, (0, 0, 0.80), brass, segs=32)
    cyl("switch", 0.016, 0.03, (0, 0, 1.05), brass, segs=32)
    cyl("socket", 0.02, 0.06, (0, 0, 1.56), brass, segs=32)
    sphere("bulb", 0.035, (0, 0, 1.62), bulb)
    sh = cyl("shade", 0.18, 0.30, (0, 0, 1.62), shade, segs=128, caps=False, bevel=0)
    so = sh.modifiers.new("Solid", "SOLIDIFY"); so.thickness = 0.002
    for z in (1.47, 1.77):
        ring(f"ring{z}", 0.181, 0.003, z, brass)
    for k in range(3):
        a = 2 * math.pi * k / 3
        tube(f"spider{k}", [(0, 0, 1.585), (0.18 * math.cos(a), 0.18 * math.sin(a), 1.76)], 0.0018, brass, poly=True)
    L = bpy.data.lights.new("lamp_light", "POINT"); L.energy = 120; L.shadow_soft_size = 0.03
    L.color = (1.0, 0.8, 0.55)
    o = link(bpy.data.objects.new("lamp_light", L)); o.location = (0, 0, 1.62)

PIECES = {
    "kt.furn.desk.standard": (desk, "against", 0.45),
    "kt.furn.chair.task": (chair, "free", 0.7),
    "kt.furn.sofa.lounge": (sofa, "against", 0.12),
    "kt.furn.shelf.builtin": (shelf, "against", 0.0),
    "kt.furn.lamp.floor": (floor_lamp, "free", 0.6),
}

# ------------------------------------------------------------- room + cam
def bounds():
    bpy.context.view_layer.update()
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in bpy.context.scene.objects:
        if ob.type not in {"MESH", "CURVE"}: continue
        ev = ob.evaluated_get(dg)
        if ob.type == "CURVE":
            me = ev.to_mesh(); pts = [ob.matrix_world @ v.co for v in me.vertices]; ev.to_mesh_clear()
        else:
            pts = [ob.matrix_world @ Vector(c) for c in ev.bound_box]
        for p in pts:
            lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
    return lo, hi

def stage(gap):
    lo, hi = bounds()
    c = (lo + hi) / 2; size = hi - lo
    wall_y = hi.y + gap
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=6)
    fl = _obj("floor", bm, floor_mat(), smooth=False); fl.location = (c.x, wall_y - 6, 0)
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=6)
    wl = _obj("wall", bm, plaster(), smooth=False)
    wl.location = (c.x, wall_y, 3); wl.rotation_euler = (math.radians(90), 0, 0)
    box("baseboard", (12, 0.015, 0.09), (c.x, wall_y - 0.0075, 0.045), simple("trim", (0.7, 0.68, 0.64), rough=0.4), bevel=0.002)
    w = bpy.data.worlds.new("w"); w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.55, 0.62, 0.72, 1); bg.inputs[1].default_value = 0.12
    bpy.context.scene.world = w
    r = max(size.length / 2, 0.3)
    def area(name, off, energy, sz, col):
        L = bpy.data.lights.new(name, "AREA"); L.energy = energy; L.size = sz; L.color = col
        L.shape = "RECTANGLE"; L.size_y = sz * 0.6
        o = link(bpy.data.objects.new(name, L)); o.location = c + Vector(off)
        o.rotation_euler = (c - o.location).to_track_quat("-Z", "Y").to_euler()
    k = max(r, 0.6)
    area("window", (2.6 * k, -2.0 * k, 1.6 * k), 330 * k * k, 2.4 * k, (1.0, 0.95, 0.88))
    area("fill", (-2.4 * k, -2.2 * k, 1.0 * k), 55 * k * k, 2.0 * k, (0.85, 0.9, 1.0))
    area("top", (0.3 * k, -0.3 * k, 2.6 * k), 45 * k * k, 1.5 * k, (1.0, 0.97, 0.92))
    cam = bpy.data.cameras.new("cam"); cam.lens = 45
    co = link(bpy.data.objects.new("cam", cam)); bpy.context.scene.camera = co
    d = Vector((-0.62, -1.25, 0.42)).normalized()
    fov = 2 * math.atan(18 / cam.lens)
    dist = r / math.sin(fov / 2) * 1.12
    co.location = c + d * dist
    co.rotation_euler = (c - co.location).to_track_quat("-Z", "Y").to_euler()
    cam.dof.use_dof = True; cam.dof.focus_distance = dist; cam.dof.aperture_fstop = 8.0

def main():
  for pid, (fn, mode, gap) in PIECES.items():
    if ONLY and pid not in ONLY: continue
    MATS.clear(); sc = reset()
    fn(); stage(gap)
    sc.render.filepath = os.path.join(OUT, pid + ".png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, pid + ".blend"))
    print("rendered", pid, flush=True)

if __name__ == "__main__":
    main()
