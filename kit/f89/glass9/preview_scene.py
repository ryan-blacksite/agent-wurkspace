"""Assemble kit sections by their catalog ports into a small office and render it from the picture's viewpoint.
usage: bpyenv/bin/python preview_scene.py layout.json out.png
layout.json: {"kit_dir": ".", "start": [x, y], "heading_deg": a, "run": ["<id>" | "<id>:rev", ...],
              "camera": [x, y, z], "target": [x, y, z], "lens": mm, "office_floor": "oak"|"concrete",
              "corridor": "carpet"|"concrete", "wall_back": bool, "samples": n, "res": [w, h], "ring_light": bool}
The renders use preview-only floor/wall/light props; only the kit glbs are deliverables."""
import json, math, os, sys
import bpy
from mathutils import Vector, Matrix

spec = json.load(open(sys.argv[1])); out = sys.argv[2]
kit = spec["kit_dir"]
cat = {r["id"]: r for r in json.load(open(os.path.join(kit, "catalog.json")))}
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def rotz(a):
    return Matrix.Rotation(a, 4, "Z")

cur = Vector((spec["start"][0], spec["start"][1], 0)); head = math.radians(spec["heading_deg"])
poly = [cur.copy()]
for item in spec["run"]:
    pid, _, flag = item.partition(":")
    rec = cat[pid]
    a = rec["ports"]["a"]; apos = Vector(a["pos"]); adir = Vector(a["dir"])
    h = head + (math.pi if flag == "rev" else 0.0)
    rot = h - math.atan2(adir.y, adir.x)
    R = rotz(rot); T = cur - (R @ apos)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(kit, rec["file"]))
    for o in set(bpy.data.objects) - before:
        if o.parent is None:
            o.matrix_world = Matrix.Translation(T) @ R @ o.matrix_world
    if "b" in rec["ports"]:
        b = rec["ports"]["b"]; bpos = R @ Vector(b["pos"]) + T; bdir = R @ Vector(b["dir"])
        if rec.get("corner_radius_m") or rec.get("curve_radius_m"):
            rr = rec.get("curve_radius_m") or rec.get("corner_radius_m")
            # sample the arc between the ports for the floor outline
            n = 16
            p0 = cur.copy(); d0 = Vector((math.cos(head), math.sin(head), 0))
            ang = math.atan2(bdir.y, bdir.x) - head
            while ang > math.pi: ang -= 2 * math.pi
            while ang < -math.pi: ang += 2 * math.pi
            left = Vector((-d0.y, d0.x, 0)) * (1 if ang > 0 else -1)
            c = p0 + left * rr
            for k in range(1, n + 1):
                poly.append(c + rotz(ang * k / n) @ (p0 - c))
        cur = bpos; head = math.atan2(bdir.y, bdir.x)
        poly.append(cur.copy())
H = max(r["height_m"] for r in cat.values())

def mat(name, col, rough, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough
    if emit:
        p.inputs["Emission Color"].default_value = (*col, 1); p.inputs["Emission Strength"].default_value = emit
    return m

def poly_mesh(name, pts, z, m):
    me = bpy.data.meshes.new(name); me.from_pydata([(p.x, p.y, z) for p in pts], [], [list(range(len(pts)))])
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.data.materials.append(m); return o

def plane(name, loc, size, rot, m):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = (*size, 1); o.data.materials.append(m); return o

corr = {"carpet": lambda: mat("corr", (0.16, 0.16, 0.17), 0.95), "wood": lambda: mat("wood", (0.42, 0.29, 0.17), 0.4)}.get(spec.get("corridor", "carpet"), lambda: mat("conc", (0.27, 0.265, 0.26), 0.35))()
plane("corr", (0, 0, -0.002), (60, 60), (0, 0, 0), corr)
# office floor: the run outline closed back to the wall line
start = poly[0]; end = poly[-1]
outline = poly + [Vector((p[0], p[1], 0)) for p in spec.get("outline_extra", [])]
office = mat("ofl", (0.55, 0.36, 0.20), 0.45) if spec.get("office_floor", "oak") == "oak" else mat("ofl", (0.42, 0.41, 0.4), 0.4)
fl = poly_mesh("office_floor", outline, 0.001, office)
poly_mesh("office_ceiling", outline, H - 0.06, mat("ceil", (0.85, 0.85, 0.84), 0.9))
wall = mat("wall", (0.78, 0.77, 0.74), 0.9)
if spec.get("wall_back", True):
    # wall through the first and last port (closing the office)
    a, b = start, end
    d = (b - a); L = d.length; mid = (a + b) / 2
    plane("backwall", (mid.x, mid.y, 2.0), (L + 6, 4.0), (math.pi / 2, 0, math.atan2(d.y, d.x)), wall)
for i, wl in enumerate(spec.get("walls", [])):
    plane(f"wall{i}", wl["loc"], wl["size"], [math.radians(v) for v in wl["rot"]], wall)
plane("corr_ceiling", (0, 0, spec.get("corridor_ceiling", 3.8)), (60, 60), (math.pi, 0, 0), mat("cc", (0.75, 0.75, 0.75), 0.9))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.56, 0.58, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = spec.get("world", 0.35)
cx = sum(p.x for p in poly) / len(poly); cy = sum(p.y for p in poly) / len(poly)
def area(loc, e, s, col=(1, 1, 1), rot=(0, 0, 0)):
    d = bpy.data.lights.new("L", "AREA"); d.energy = e; d.size = s; d.color = col
    o = bpy.data.objects.new("L", d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    o.visible_camera = False; o.visible_transmission = False
for k, (px, py) in enumerate(spec.get("office_points", [(cx, cy)])):
    d = bpy.data.lights.new(f"P{k}", "POINT"); d.energy = spec.get("office_light", 260); d.shadow_soft_size = 0.4
    d.color = (1.0, 0.84, 0.62)
    po = bpy.data.objects.new(f"P{k}", d); sc.collection.objects.link(po); po.location = (px, py, H - 0.45)
    po.visible_camera = False; po.visible_transmission = False
for lx, ly in spec.get("corridor_lights", [(cx - 2, cy - 3), (cx + 2, cy - 3)]):
    area((lx, ly, spec.get("corridor_ceiling", 3.8) - 0.1), spec.get("corridor_light", 380), 1.2, (1.0, 0.93, 0.84))
if spec.get("ring_light"):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.45, minor_radius=0.012, location=(cx, cy, H - 0.55))
    bpy.context.object.data.materials.append(mat("ring", (1.0, 0.9, 0.75), 0.3, emit=25))
cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(cam); sc.camera = cam
cam.location = spec["camera"]; cam.data.lens = spec.get("lens", 24)
cam.rotation_euler = (Vector(spec["target"]) - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = spec.get("samples", 64)
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = spec.get("res", [1200, 800])
sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = spec.get("exposure", 0.0)
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
print("rendered", out)
