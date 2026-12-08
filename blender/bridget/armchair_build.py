"""Single-seat leather armchair made from the lounge sofa (kt_furn_sofa_lounge).

Keeps the sofa's middle seat and back cushions whole and slides the arms and legs in to meet them. The base and
back frame have long faces running end to end, so their ends slide in too and their UVs shift by the same amount
(the leather grain keeps its size); nothing is cut. Drops the outer cushions and the leather throw pillow. Keeps the
sofa's UVs and its single material.

Usage: export the sofa mesh from Unreal as FBX (sofa.fbx) into a work folder, then
  blender --background --factory-startup --python armchair_build.py -- <work folder>
Writes armchair.fbx and three Cycles renders (r3_front, r3_chair, r3_back) next to the sofa for comparison.
"""
import bpy, bmesh, math, sys
from mathutils import Vector

D = sys.argv[sys.argv.index("--") + 1].rstrip("/") + "/"   # folder holding sofa.fbx; armchair.fbx and renders go here too
ARM_IN, CUSHION_HALF, TUCK = 0.867, 0.292, 0.012     # sofa arm inner face, middle seat cushion half width, cushion under arm
DX = ARM_IN - (CUSHION_HALF - TUCK)                   # how far each arm moves in

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=D + "sofa.fbx")
sofa = [o for o in bpy.context.scene.objects if o.type == "MESH"][0]
bpy.context.view_layer.objects.active = sofa; sofa.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
chair = sofa.copy(); chair.data = sofa.data.copy(); chair.name = "armchair"
bpy.context.scene.collection.objects.link(chair)

bm = bmesh.new(); bm.from_mesh(chair.data)


def parts(bm):
    seen, out = set(), []
    for f in bm.faces:
        if f in seen:
            continue
        stack, comp = [f], []
        seen.add(f)
        while stack:
            g = stack.pop(); comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen:
                        seen.add(h); stack.append(h)
        out.append(comp)
    return out


def box(comp):
    vs = {v for g in comp for v in g.verts}
    xs = [v.co.x for v in vs]
    return min(xs), max(xs), vs


drop, long_parts, move = [], [], []
for comp in parts(bm):
    x0, x1, vs = box(comp)
    w = x1 - x0
    if w > 1.5:                                   # base and back frame: run the full length
        long_parts.append(vs)
    elif x1 < -0.8 or x0 > 0.8:                   # arms and legs
        move.append((vs, DX if x1 < 0 else -DX))
    elif abs((x0 + x1) / 2) < 0.05 and w < 0.7:   # middle seat and back cushions: keep as they are
        pass
    else:                                         # outer cushions, throw pillow
        drop.extend(comp)
bmesh.ops.delete(bm, geom=list(set(drop)), context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
for vs, d in move:
    for v in vs:
        v.co.x += d

# shorten the base and back frame: their long faces run end to end, so slide each end in and shift its UVs by the
# same amount (keeps the leather grain the same size); nothing is cut
uv = bm.loops.layers.uv.active
grads = []
long_faces = {f for vs in long_parts for v in vs for f in v.link_faces}
for vs in long_parts:
    gs = []
    for f in {f for v in vs for f in v.link_faces}:
        ls = sorted(f.loops, key=lambda l: l.vert.co.x)
        a, b = ls[0], ls[-1]
        dx = b.vert.co.x - a.vert.co.x
        if dx > 1.0:
            gs.append(((b[uv].uv - a[uv].uv) / dx, dx))
    g = sum((gg * w for gg, w in gs), Vector((0, 0))) / max(sum(w for _, w in gs), 1e-9)
    grads.append(g)
    X1 = 0.85   # ends start beyond this; inside it only stray points on flat faces that run along x
    if any(0.6 < abs(v.co.x) < X1 for v in vs):
        raise SystemExit("long part has a vertex between 0.6 and 0.85 m; stopping")
    for v in vs:
        ax = abs(v.co.x)
        nx = ax - DX if ax >= X1 else ax * (X1 - DX) / X1
        d = (nx - ax) * (1.0 if v.co.x > 0 else -1.0)
        v.co.x += d
        for l in v.link_loops:
            l[uv].uv += g * d
merged = 0
joined = []
open_join = [e for e in bm.edges if e.is_boundary]
bm.to_mesh(chair.data); bm.free()
chair.data.update()

xs = [v.co.x for v in chair.data.vertices]; ys = [v.co.y for v in chair.data.vertices]; zs = [v.co.z for v in chair.data.vertices]
report = (f"arms in {DX:.3f} m; uv grads {[tuple(round(c, 3) for c in g) for g in grads]}; {len(open_join)} open edges anywhere; "
          f"chair {max(xs)-min(xs):.3f} x {max(ys)-min(ys):.3f} x {max(zs)-min(zs):.3f} m; "
          f"verts {len(chair.data.vertices)} faces {len(chair.data.polygons)}")
print("ARMCHAIR", report)
open(D + "build3.txt", "w").write(report + "\n")

bpy.ops.object.select_all(action="DESELECT")
chair.select_set(True); bpy.context.view_layer.objects.active = chair
bpy.ops.export_scene.fbx(filepath=D + "armchair.fbx", use_selection=True, apply_scale_options="FBX_SCALE_UNITS",
                         mesh_smooth_type="FACE", use_tspace=False, bake_space_transform=False)

# render: sofa and chair side by side, plus a close look at the chair
sofa.location.x = -1.3; chair.location.x = 0.95
mat = bpy.data.materials.new("leather"); mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.06, 0.06, 0.065, 1); bsdf.inputs["Roughness"].default_value = 0.45
for o in (sofa, chair):
    o.data.materials.clear(); o.data.materials.append(mat)
bpy.ops.mesh.primitive_plane_add(size=20)
fm = bpy.data.materials.new("floor"); fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.6, 0.6, 0.6, 1)
bpy.context.active_object.data.materials.append(fm)
for name, loc, rot in (("front", (0.0, -4.2, 1.7), (math.radians(72), 0, 0)),
                       ("chair", (2.0, -1.7, 1.35), (math.radians(65), 0, math.radians(30))),
                       ("back", (1.9, 1.9, 1.3), (math.radians(65), 0, math.radians(150)))):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name)); bpy.context.scene.collection.objects.link(cam)
    cam.location = loc; cam.rotation_euler = rot
light = bpy.data.objects.new("key", bpy.data.lights.new("key", "AREA")); bpy.context.scene.collection.objects.link(light)
light.data.energy = 400; light.data.size = 3; light.location = (1.5, -3, 4); light.rotation_euler = (math.radians(40), 0, math.radians(20))
w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.device = "CPU"
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 1200, 700
for n in ("front", "chair", "back"):
    sc.camera = bpy.data.objects[n]
    sc.render.filepath = D + f"r3_{n}.png"
    bpy.ops.render.render(write_still=True)
