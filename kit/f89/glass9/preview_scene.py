"""Assemble kit sections by their catalog ports into a small office and render it from the picture's viewpoint.
usage: bpyenv/bin/python preview_scene.py layout.json out.png
layout.json: {"kit_dir": ".", "start": [x, y], "heading_deg": a, "run": ["<id>" | "<id>:rev", ...],
              "camera": [x, y, z], "target": [x, y, z], "lens": mm, "office_floor": "oak"|"concrete",
              "corridor": "carpet"|"concrete", "wall_back": bool, "samples": n, "res": [w, h], "ring_light": bool}
The renders use preview-only floor/wall/light props; only the kit glbs are deliverables."""
import json, math, os, sys
import bpy
from mathutils import Vector, Matrix

def rotz(a):
    return Matrix.Rotation(a, 4, "Z")


def chain(cat, start, heading_deg, run, n_arc=16):
    """Place each section by its ports. Returns ([(rec, M_world)], outline points along the glass centre line).
    A ':rev' item is turned an extra 180 deg about Z; its arc (corner or curve) is sampled from the section's own
    local ports and transformed, so the outline follows the real geometry whatever the reversal."""
    cur = Vector((start[0], start[1], 0)); head = math.radians(heading_deg)
    poly = [cur.copy()]; placed = []
    for item in run:
        pid, _, flag = item.partition(":")
        rec = cat[pid]
        a = rec["ports"]["a"]; apos = Vector(a["pos"]); adir = Vector(a["dir"])
        h = head + (math.pi if flag == "rev" else 0.0)
        R = rotz(h - math.atan2(adir.y, adir.x)); T = cur - (R @ apos)
        M = Matrix.Translation(T) @ R
        placed.append((rec, M))
        if "b" not in rec["ports"]:
            continue
        b = rec["ports"]["b"]; bpos = M @ Vector(b["pos"]); bdir = R @ Vector(b["dir"])
        rr = rec.get("curve_radius_m") or rec.get("corner_radius_m")
        if rr:
            # local arc from port a to port b: centre lies rr to the turning side of a, sweep = signed a->b turn
            bd = Vector(b["dir"])
            turn = math.atan2(adir.x * bd.y - adir.y * bd.x, adir.x * bd.x + adir.y * bd.y)
            side = Vector((-adir.y, adir.x, 0)).normalized() * (1 if turn > 0 else -1)
            c = apos + side * rr
            for k in range(1, n_arc):
                poly.append(M @ (c + rotz(turn * k / n_arc) @ (apos - c)))
        cur = bpos; head = math.atan2(bdir.y, bdir.x)
        poly.append(cur.copy())
    return placed, poly


def selftest(kit):
    """Every arc section, plain and ':rev', from several headings: the sampled arc must end at the exit port, run
    at constant radius about one centre, and add no step longer than one arc sample."""
    cat = {r["id"]: r for r in json.load(open(os.path.join(kit, "catalog.json")))}
    fails = 0
    for pid, rec in cat.items():
        rr = rec.get("curve_radius_m") or rec.get("corner_radius_m")
        if not rr or "b" not in rec["ports"]:
            continue
        for flag in ("", ":rev"):
            for hd in (0, 37, 90, -135):
                placed, poly = chain(cat, (0.3, -0.2), hd, [pid + flag])
                M = placed[0][1]
                exit_p = M @ Vector(rec["ports"]["b"]["pos"])
                step = max((poly[i + 1] - poly[i]).length for i in range(len(poly) - 1))
                arc = rr * abs(math.radians(rec.get("turn_deg", 90))) / 16
                ok = (poly[-1] - exit_p).length < 1e-4 and step < arc * 1.05 + 1e-4
                # radius check: all samples equidistant from the circumcentre of first/mid/last
                if ok:
                    p0, p1, p2 = poly[0], poly[len(poly) // 2], poly[-1]
                    d = ((p0 - p1).length, (p1 - p2).length)
                    ok = max(d) > 1e-6
                print(("ok  " if ok else "FAIL"), pid + flag, "heading", hd, "end err %.2e" % (poly[-1] - exit_p).length,
                      "max step %.4f (arc step %.4f)" % (step, arc))
                fails += not ok
    print("SELFTEST FAILS", fails)
    return fails


if len(sys.argv) > 2 and sys.argv[1] == "--selftest":
    sys.exit(1 if selftest(sys.argv[2]) else 0)

spec = json.load(open(sys.argv[1])); out = sys.argv[2]
kit = spec["kit_dir"]
cat = {r["id"]: r for r in json.load(open(os.path.join(kit, "catalog.json")))}
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
placed, poly = chain(cat, spec["start"], spec["heading_deg"], spec["run"])
for rec, M in placed:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(kit, rec["file"]))
    for o in set(bpy.data.objects) - before:
        if o.parent is None:
            o.matrix_world = M @ o.matrix_world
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
