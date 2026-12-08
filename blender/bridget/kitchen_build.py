"""Kitchen pieces for Floor 1: fridge, sink with faucet, round nook table and its chairs.

References (kept out of the repo), all on Wikimedia Commons:
- Fridge: File:Samsung Refrigerator RF24FSEDBSR.jpg, a stainless four-door French-door fridge. Real size about
  91 cm wide, 178 cm tall, 75 cm deep to the door fronts; two tall doors over a flex drawer and a freezer drawer,
  long round bar handles standing off the doors, a dark ice/water recess on the left door.
- Sink and faucet: File:Custom Stainless Steel Sink by Havens.jpg (brushed stainless, tight corners, a pull-down
  gooseneck faucet about 40 cm tall with a side lever). Our sink is a single undermount bowl, 76 x 45 cm, 23 cm deep,
  sitting under the stone counter's cutout.
- Table: File:Round table in a bright room (Unsplash).jpg, a pedestal nook table: round top about 100 cm across,
  74-75 cm high, one flared stem on a wide low disc foot. Ours has a walnut top on a matte black stem and foot.
- Chairs: File:Leather Wishbone Chair.jpg, a walnut dining chair with a cognac leather seat: round tapered legs,
  a steam-bent top rail that wraps round to the arms at about 70 cm, seat at 45 cm, 55 cm wide, 51 cm deep, low
  stretchers. Ours keeps those proportions and materials with a plain flat back splat.

Usage:
  blender --background --factory-startup --python kitchen_build.py -- <work folder>
Writes fridge.fbx, sink.fbx, table.fbx, chair.fbx and Cycles renders (r_fridge, r_sink, r_set) to the folder.
Units are metres; the FBX export turns them into centimetres for Unreal. Every piece's front faces -Y and its
origin sits on the floor at the middle of its footprint (the sink's origin is the counter top at the bowl's middle).
"""
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix

OUT = sys.argv[sys.argv.index("--") + 1].rstrip("/\\") + "/"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


# ---------------------------------------------------------------- materials (Blender preview only; Unreal sets its own)
def mat(name, rgb, rough, metal=0.0, wood=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if wood:   # grain along U, the way the parts are unwrapped below
        nt = m.node_tree
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 40.0, 1.0)
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 8
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (rgb[0] * 0.55, rgb[1] * 0.55, rgb[2] * 0.55, 1)
        ramp.color_ramp.elements[1].color = (rgb[0] * 1.35, rgb[1] * 1.3, rgb[2] * 1.25, 1)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
        nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    return m


STEEL = mat("steel", (0.62, 0.63, 0.64), 0.32, 1.0)
BLACK = mat("black", (0.02, 0.02, 0.022), 0.45)
WOOD = mat("wood", (0.16, 0.085, 0.045), 0.45, wood=True)
LEATHER = mat("leather", (0.32, 0.15, 0.065), 0.5)


# ---------------------------------------------------------------- mesh helpers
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
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=3, affect="EDGES", profile=0.5)
    return new_obj(name, bm, material)


def lathe(name, profile, material, segs=64):
    """Spin an (r, z) profile round Z."""
    bm = bmesh.new()
    rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in profile])
    for i in range(segs):
        A, B = rings[i], rings[(i + 1) % segs]
        for j in range(len(profile) - 1):
            bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
    # caps where the profile ends off the axis
    for ring_index in (0, len(profile) - 1):
        if profile[ring_index][0] > 1e-5:
            f = bm.faces.new([rings[i][ring_index] for i in range(segs)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = new_obj(name, bm, material)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def tube(name, points, radius, material, ends=(1.0, 1.0), segs=20, rect=None):
    """Sweep a circle (or a w x h rectangle, rect=(w, h)) along a polyline; ends scale the radius at each end."""
    bm = bmesh.new()
    n = len(points)
    rings = []
    up = Vector((0, 0, 1))
    for i, p in enumerate(points):
        t = (points[min(i + 1, n - 1)] - points[max(i - 1, 0)]).normalized()
        side = t.cross(up)
        if side.length < 1e-4:
            side = t.cross(Vector((0, 1, 0)))
        side.normalize()
        nrm = side.cross(t).normalized()
        k = ends[0] + (ends[1] - ends[0]) * i / (n - 1)
        if rect:
            w, h = rect[0] / 2 * k, rect[1] / 2 * k
            ring = [p + side * sx * w + nrm * sy * h for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        else:
            ring = [p + (side * math.cos(2 * math.pi * s / segs) + nrm * math.sin(2 * math.pi * s / segs)) * radius * k
                    for s in range(segs)]
        rings.append([bm.verts.new(c) for c in ring])
    m = len(rings[0])
    for i in range(n - 1):
        for s in range(m):
            bm.faces.new((rings[i][s], rings[i][(s + 1) % m], rings[i + 1][(s + 1) % m], rings[i + 1][s]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = new_obj(name, bm, material)
    if not rect:
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def arc(center, radius, a0, a1, steps, z=None, plane="xy"):
    pts = []
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        if plane == "xy":
            pts.append(Vector((center.x + radius * math.cos(a), center.y + radius * math.sin(a), center.z)))
        else:   # yz plane
            pts.append(Vector((center.x, center.y + radius * math.cos(a), center.z + radius * math.sin(a))))
    return pts


def grain_uv(o, axis):
    """Unwrap so U runs along the wood's grain (the part's long axis), in metres, box-projected per face."""
    me = o.data
    uvl = me.uv_layers.new(name="UVMap")
    A = Vector(axis).normalized()
    for poly in me.polygons:
        n = poly.normal
        if abs(n.dot(A)) > 0.7:     # end grain: use the two other axes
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
        n = poly.normal
        a = max(range(3), key=lambda i: abs(n[i]))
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


# ---------------------------------------------------------------- fridge: 90.8 W x 177.5 H, 66 cabinet + 5 cm doors
def fridge():
    W, H, D = 0.908, 1.775, 0.66
    hw = W / 2
    yf = -D / 2                       # cabinet front
    parts = [box("cab", -hw, hw, yf + 0.005, D / 2, 0.06, H - 0.004, STEEL, 0.004),
             box("face", -hw + 0.004, hw - 0.004, yf - 0.002, yf + 0.006, 0.065, H - 0.01, BLACK),   # shows in the gaps
             box("kick", -hw + 0.03, hw - 0.03, yf + 0.04, D / 2 - 0.02, 0.0, 0.065, BLACK)]
    g = 0.003                          # half gap between doors
    T = 0.05                           # door thickness
    doors = [(-hw, -g, 0.805, H), (g, hw, 0.805, H), (-hw, hw, 0.53, 0.805 - 2 * g), (-hw, hw, 0.07, 0.53 - 2 * g)]
    for i, (x0, x1, z0, z1) in enumerate(doors):
        parts.append(box(f"door{i}", x0, x1, yf - T, yf - 0.002, z0, z1, STEEL, 0.008))
    yd = yf - T
    # dispenser recess on the left door
    parts.append(box("disp", -0.33, -0.13, yd - 0.001, yd + 0.012, 1.12, 1.44, BLACK, 0.006))
    parts.append(box("disp_lip", -0.32, -0.14, yd - 0.035, yd, 1.125, 1.14, STEEL, 0.004))
    # vertical bar handles on the French doors, 2.4 cm round, standing 4 cm off the door
    R, off = 0.012, 0.045
    for s in (-1, 1):
        x = s * 0.055
        z0, z1 = 0.88, 1.62
        parts.append(tube(f"hv{s}", [Vector((x, yd - off, z0)), Vector((x, yd - off, z1))], R, STEEL))
        for z in (z0 + 0.04, z1 - 0.04):
            parts.append(tube(f"hvs{s}{z}", [Vector((x, yd, z)), Vector((x, yd - off, z))], 0.008, STEEL))
    # horizontal bar handles on the drawers
    for z in (0.76, 0.48):
        parts.append(tube(f"hh{z}", [Vector((-0.36, yd - off, z)), Vector((0.36, yd - off, z))], R, STEEL))
        for x in (-0.32, 0.32):
            parts.append(tube(f"hhs{z}{x}", [Vector((x, yd, z)), Vector((x, yd - off, z))], 0.008, STEEL))
    return join("fridge", parts)


# ---------------------------------------------------------------- sink: 76 x 45 x 23 cm undermount bowl + gooseneck faucet
def sink():
    L, Wd, Dp, t = 0.76, 0.45, 0.23, 0.0015
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * L, v.co.y * Wd, -Dp / 2 + v.co.z * Dp))
    top = [f for f in bm.faces if f.normal.z > 0.9]
    bmesh.ops.delete(bm, geom=top, context="FACES_ONLY")
    vertical = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.1]
    bmesh.ops.bevel(bm, geom=vertical, offset=0.025, segments=5, affect="EDGES", profile=0.5)
    bottom = [e for e in bm.edges if e.verts[0].co.z < -Dp + 0.001 and e.verts[1].co.z < -Dp + 0.001 and len(e.link_faces) == 2]
    bmesh.ops.bevel(bm, geom=bottom, offset=0.012, segments=3, affect="EDGES", profile=0.5)
    for f in bm.faces:   # face inward: the bowl is seen from inside
        f.normal_flip()
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=t)
    bowl = new_obj("bowl", bm, STEEL)
    for p in bowl.data.polygons:
        p.use_smooth = True
    # flange lip under the stone so the cut edge shows steel
    parts = [bowl]
    drain = lathe("drain", [(0.0, -Dp + 0.002), (0.045, -Dp + 0.002), (0.045, -Dp + 0.004), (0.0, -Dp + 0.004)], BLACK, 32)
    ring = lathe("ring", [(0.045, -Dp + 0.004), (0.058, -Dp + 0.003), (0.058, -Dp + 0.0015), (0.045, -Dp + 0.0015)], STEEL, 32)
    parts += [drain, ring]
    # faucet behind the bowl, spout reaching forward (-Y) over the drain
    fy = Wd / 2 + 0.05
    base = lathe("fbase", [(0.0, 0.0), (0.03, 0.0), (0.03, 0.012), (0.026, 0.05), (0.019, 0.06), (0.0, 0.06)], STEEL, 32)
    base.location = (0, fy, 0)
    column = tube("fcol", [Vector((0, fy, 0.05)), Vector((0, fy, 0.30))], 0.017, STEEL)
    r = 0.115
    neck = arc(Vector((0, fy - r, 0.30)), r, 0.0, math.pi, 16, plane="yz")
    goose = tube("fgoose", neck, 0.0145, STEEL)
    head = tube("fhead", [Vector((0, fy - 2 * r, 0.30)), Vector((0, fy - 2 * r, 0.225))], 0.019, STEEL, ends=(0.8, 1.0))
    spray = lathe("fspray", [(0.0, 0.0), (0.016, 0.0), (0.016, 0.002), (0.0, 0.002)], BLACK, 24)
    spray.location = (0, fy - 2 * r, 0.2235)
    lever_hub = tube("fhub", [Vector((0.017, fy, 0.16)), Vector((0.05, fy, 0.16))], 0.012, STEEL)
    lever = tube("flever", [Vector((0.05, fy, 0.16)), Vector((0.06, fy + 0.01, 0.23))], 0.006, STEEL, ends=(1.0, 0.8))
    parts += [base, column, goose, head, spray, lever_hub, lever]
    for o in parts:
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        o.select_set(False)
    return join("sink", parts)


# ---------------------------------------------------------------- table: 100 cm walnut top on a black tulip stem, 74.5 cm high
def table():
    top = lathe("top", [(0.0, 0.717), (0.494, 0.717), (0.5, 0.722), (0.5, 0.739), (0.494, 0.745), (0.0, 0.745)], WOOD, 96)
    grain_uv(top, (1, 0, 0))
    stem = lathe("stem", [(0.0, 0.0), (0.275, 0.0), (0.278, 0.006), (0.27, 0.014), (0.22, 0.03), (0.14, 0.055),
                          (0.075, 0.1), (0.048, 0.18), (0.04, 0.3), (0.04, 0.48), (0.046, 0.6), (0.07, 0.665),
                          (0.13, 0.7), (0.17, 0.712), (0.17, 0.717), (0.0, 0.717)], BLACK, 64)
    return join("table", [top, stem])


# ---------------------------------------------------------------- chair: walnut frame, cognac leather seat
def chair():
    parts = []
    SEAT = 0.44
    # front legs: 3.6 cm tapering to 2.8 cm at the floor
    for s in (-1, 1):
        p = tube(f"lf{s}", [Vector((s * 0.235, -0.205, 0.0)), Vector((s * 0.24, -0.21, SEAT))], 0.018, WOOD, ends=(0.78, 1.0))
        grain_uv(p, (0, 0, 1)); parts.append(p)
    # back legs rise past the seat, lean back and bow in to meet the top rail
    for s in (-1, 1):
        pts = [Vector((s * 0.215, 0.215, 0.0)), Vector((s * 0.221, 0.19, 0.25)), Vector((s * 0.224, 0.17, SEAT)),
               Vector((s * 0.217, 0.152, 0.57)), Vector((s * 0.205, 0.136, 0.675))]   # ends inside the top rail
        p = tube(f"lb{s}", pts, 0.018, WOOD, ends=(0.78, 0.95))
        grain_uv(p, (0, 0, 1)); parts.append(p)
    # steam-bent top rail: a U in plan from arm end to arm end, flat 4.5 x 2.4 cm, rising slightly at the back
    rail = []
    R = 0.24
    for i in range(25):
        a = math.radians(-20 + 220 * i / 24)          # from the right arm end round the back to the left
        x = R * math.cos(a)
        y = 0.02 + 0.2 * math.sin(a) if math.sin(a) > 0 else 0.02 + 0.10 * math.sin(a)
        z = 0.685 + 0.02 * max(0.0, math.sin(a))
        rail.append(Vector((x, y, z)))
    p = tube("rail", rail, 0.0, WOOD, rect=(0.026, 0.045))
    grain_uv(p, (1, 0, 0)); parts.append(p)
    for s in (-1, 1):   # rounded arm ends
        e = rail[0] if s > 0 else rail[-1]
        k = lathe(f"knob{s}", [(0.0, -0.023), (0.016, -0.02), (0.02, 0.0), (0.016, 0.02), (0.0, 0.023)], WOOD, 20)
        k.location = e
        parts.append(k)
    # arm posts from the seat to the arm ends
    for s, e in ((1, rail[0]), (-1, rail[-1])):
        p = tube(f"post{s}", [Vector((e.x * 0.98, e.y - 0.01, SEAT)), Vector((e.x, e.y, e.z - 0.02))], 0.012, WOOD, ends=(1.0, 0.85))
        grain_uv(p, (0, 0, 1)); parts.append(p)
    # flat back splat, 6 cm wide, bowed slightly to the back
    sp = tube("splat", [Vector((0, 0.165, SEAT + 0.01)), Vector((0, 0.19, 0.55)), Vector((0, 0.215, 0.69))], 0.0, WOOD,
              rect=(0.06, 0.018))
    grain_uv(sp, (0, 0, 1)); parts.append(sp)
    # seat rails and low stretchers
    for (a, b, z) in ((Vector((-0.24, -0.21, 0)), Vector((0.24, -0.21, 0)), SEAT - 0.03),
                      (Vector((-0.225, 0.17, 0)), Vector((0.225, 0.17, 0)), SEAT - 0.03),
                      (Vector((-0.24, -0.21, 0)), Vector((-0.225, 0.17, 0)), SEAT - 0.03),
                      (Vector((0.24, -0.21, 0)), Vector((0.225, 0.17, 0)), SEAT - 0.03)):
        p = tube("seatrail", [a + Vector((0, 0, z)), b + Vector((0, 0, z))], 0.0, WOOD, rect=(0.022, 0.04))
        grain_uv(p, (b - a)); parts.append(p)
    for (a, b, z) in ((Vector((-0.237, -0.207, 0)), Vector((0.237, -0.207, 0)), 0.17),
                      (Vector((-0.235, -0.2, 0)), Vector((-0.22, 0.2, 0)), 0.22),
                      (Vector((0.235, -0.2, 0)), Vector((0.22, 0.2, 0)), 0.22)):
        p = tube("stretch", [a + Vector((0, 0, z)), b + Vector((0, 0, z))], 0.011, WOOD)
        grain_uv(p, (b - a)); parts.append(p)
    # leather seat: a 3 cm pad, slightly dished, front edge rolled
    bm = bmesh.new()
    nx, ny = 16, 14
    grid = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            x = (-0.245 + 0.49 * u) * (1.0 - 0.06 * v)        # a touch narrower at the back
            y = -0.225 + 0.4 * v
            dish = -0.012 * math.sin(math.pi * u) * math.sin(math.pi * min(1.0, v * 1.1))
            row.append((x, y, SEAT + 0.022 + dish))
        grid.append(row)
    top = [[bm.verts.new(c) for c in row] for row in grid]
    bot = [[bm.verts.new((c[0] * 0.985, c[1] * 0.98 + 0.003, SEAT - 0.008)) for c in row] for row in grid]
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((top[j][i], top[j][i + 1], top[j + 1][i + 1], top[j + 1][i]))
            bm.faces.new((bot[j][i], bot[j + 1][i], bot[j + 1][i + 1], bot[j][i + 1]))
    edge = [(0, i) for i in range(nx)] + [(j, nx) for j in range(ny)] + [(ny, i) for i in range(nx, 0, -1)] + [(j, 0) for j in range(ny, 0, -1)]
    for k in range(len(edge)):
        (a, b), (c, d) = edge[k], edge[(k + 1) % len(edge)]
        bm.faces.new((top[a][b], bot[a][b], bot[c][d], top[c][d]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    seat = new_obj("seat", bm, LEATHER)
    mod = seat.modifiers.new("sub", "SUBSURF"); mod.levels = 2
    bpy.context.view_layer.objects.active = seat
    bpy.ops.object.modifier_apply(modifier="sub")
    for p in seat.data.polygons:
        p.use_smooth = True
    parts.append(seat)
    return join("chair", parts)


pieces = {"fridge": fridge(), "sink": sink(), "table": table(), "chair": chair()}


def export(o, name):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    saved = o.location.copy()
    o.location = (0, 0, 0)
    bpy.ops.export_scene.fbx(filepath=OUT + name + ".fbx", use_selection=True, apply_unit_scale=True,
                             mesh_smooth_type="FACE", use_tspace=True, add_leaf_bones=False, bake_anim=False)
    o.location = saved
    print(f"KITCHEN {name}: {len(o.data.polygons)} faces, dims {tuple(round(d, 3) for d in o.dimensions)}, "
          f"materials {[m.name for m in o.data.materials]}")


for name, o in pieces.items():
    export(o, name)

# ---------------------------------------------------------------- preview renders (Cycles)
scene.render.engine = "CYCLES"
scene.cycles.samples = 96
scene.cycles.device = "CPU"
scene.render.resolution_x, scene.render.resolution_y = 900, 900
scene.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
world = bpy.data.worlds.new("w"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.85, 0.86, 0.88, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
bpy.ops.mesh.primitive_plane_add(size=20)
floor = bpy.context.active_object
floor.data.materials.append(mat("floor", (0.55, 0.55, 0.56), 0.6))
bpy.ops.object.light_add(type="AREA", location=(2.0, -3.0, 3.5))
key = bpy.context.active_object; key.data.energy = 900; key.data.size = 2.5
key.rotation_euler = (math.radians(45), 0, math.radians(35))
bpy.ops.object.light_add(type="SUN", location=(0, 0, 5))
sun = bpy.context.active_object; sun.data.energy = 2.0; sun.rotation_euler = (math.radians(40), 0, math.radians(-60))
cam_data = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam); scene.camera = cam


def look(target, dist, yaw, pitch, lens=50):
    cam_data.lens = lens
    d = Vector((math.sin(math.radians(yaw)) * math.cos(math.radians(pitch)),
                -math.cos(math.radians(yaw)) * math.cos(math.radians(pitch)),
                math.sin(math.radians(pitch))))
    cam.location = Vector(target) + d * dist
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()


def render(name, show, target, dist, yaw, pitch, lens=50):
    for o in pieces.values():
        o.hide_render = True
    for o in show:
        o.hide_render = False
    look(target, dist, yaw, pitch, lens)
    scene.render.filepath = OUT + name + ".png"
    bpy.ops.render.render(write_still=True)


f = pieces["fridge"]; f.location = (0, 0, 0)
render("r_fridge", [f], (0, 0, 0.9), 3.6, 25, 8)
s = pieces["sink"]; s.location = (0, 0, 0.92)
bpy.ops.mesh.primitive_cube_add()       # a stone counter round the sink for the preview
ctr = bpy.context.active_object
ctr.scale = (0.7, 0.35, 0.46); ctr.location = (0, 0.02, 0.46)
bool_ = ctr.modifiers.new("cut", "BOOLEAN")
bpy.ops.mesh.primitive_cube_add(); cutter = bpy.context.active_object
cutter.scale = (0.3815, 0.2265, 0.2); cutter.location = (0, 0, 0.92); cutter.hide_render = True
bool_.object = cutter; bool_.operation = "DIFFERENCE"
ctr.data.materials.append(mat("stone", (0.12, 0.12, 0.125), 0.4))
render("r_sink", [s], (0, 0.05, 0.95), 1.9, 20, 35)
ctr.hide_render = True
t = pieces["table"]; t.location = (0, 0, 0)
c = pieces["chair"]
chairs = [c]
c.location = (0, -0.62, 0); c.rotation_euler = (0, 0, math.pi)
for i, ang in enumerate((90, 180, 270)):
    d = c.copy(); d.data = c.data; scene.collection.objects.link(d)
    a = math.radians(ang)
    d.location = (0.62 * math.sin(a), -0.62 * math.cos(a), 0)
    d.rotation_euler = (0, 0, a + math.pi)
    chairs.append(d)
render("r_set", [t] + chairs, (0, 0, 0.45), 3.6, 30, 22)
for d in chairs[1:]:
    d.hide_render = True
c.location = (0, 0, 0); c.rotation_euler = (0, 0, 0)
render("r_chair", [c], (0, 0, 0.42), 2.2, 25, 12)
print("KITCHEN renders done")
