"""Bug-pass checker: re-import every glb in catalog.json and check scale, origin, facing, slots, UVs, normals.
usage: bpyenv/bin/python check_kit.py <kit_dir>"""
import json, os, sys
import bpy, bmesh
from mathutils import Vector

ALLOWED = {"oak", "oak_fluted", "oak_dark", "concrete", "plaster_white", "moss", "fern", "glass", "black_metal",
           "stone", "soil", "led"}
kit = sys.argv[1]
cat = json.load(open(os.path.join(kit, "catalog.json")))
bad = 0
for rec in cat:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(kit, rec["file"]))
    objs = list(bpy.context.scene.objects)
    meshes = [o for o in objs if o.type == "MESH"]
    probs = []
    if len(objs) != 1 or len(meshes) != 1:
        probs.append(f"objects={[o.name + ':' + o.type for o in objs]}")
    o = meshes[0]
    if any(abs(s - 1) > 1e-6 for s in o.scale) or o.rotation_euler.to_quaternion().angle > 1e-5 and \
            o.rotation_quaternion.angle > 1e-5:
        probs.append(f"transform scale={tuple(o.scale)}")
    ws = [o.matrix_world @ v.co for v in o.data.vertices]
    lo = Vector([min(p[i] for p in ws) for i in range(3)]); hi = Vector([max(p[i] for p in ws) for i in range(3)])
    size = [round(hi[i] - lo[i], 4) for i in range(3)]
    if any(abs(size[i] - rec["size_m"][i]) > 0.002 for i in range(3)):
        probs.append(f"size {size} != catalog {rec['size_m']}")
    if abs(lo.z) > 1e-4:
        probs.append(f"bottom z={lo.z:.4f}")
    if hi.y > 0.0001 and rec.get("section") in ("straight", "door_single", "door_double", "wall_jamb"):
        if rec.get("section") not in ("door_single", "door_double"):
            probs.append(f"back face y={hi.y:.4f} > 0")
    slots = [m.name for m in o.data.materials]
    if set(slots) - ALLOWED or slots != rec["material_slots"]:
        probs.append(f"slots {slots} vs {rec['material_slots']}")
    if not o.data.uv_layers:
        probs.append("no UVs")
    else:
        uv = o.data.uv_layers[0].data
        import math
        if any(math.isnan(d.uv.x) or math.isnan(d.uv.y) for d in uv):
            probs.append("NaN UV")
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)  # glTF splits verts at seams; weld for shell checks
    bm.verts.index_update()
    zero = sum(1 for f in bm.faces if f.calc_area() < 1e-10)
    nonman = sum(1 for e in bm.edges if not e.is_manifold)
    # facing check: shells should be closed and outward; a closed shell with inward normals has negative volume
    vol = bm.calc_volume(signed=True)
    # per-shell signed volume (each closed part must be outward-facing)
    parent = list(range(len(bm.verts)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for e in bm.edges:
        a, b = find(e.verts[0].index), find(e.verts[1].index)
        if a != b: parent[a] = b
    shell = {}
    for f in bm.faces:
        r = find(f.verts[0].index); c = f.verts[0].co
        for k in range(1, len(f.verts) - 1):
            shell[r] = shell.get(r, 0.0) + c.dot(f.verts[k].co.cross(f.verts[k + 1].co)) / 6.0
    inward = sum(1 for v in shell.values() if v < -1e-12)
    bm.free()
    if inward:
        probs.append(f"{inward}/{len(shell)} shells inward-facing")
    if zero:
        probs.append(f"{zero} zero-area faces")
    if vol < 0:
        probs.append(f"negative signed volume {vol:.5f} (inward normals)")
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    print(("OK  " if not probs else "BAD ") + rec["id"], "size", size, "tris", tris, "nonmanifold_edges", nonman,
          "shells", len(shell), "; ".join(probs))
    bad += bool(probs)
print("BAD COUNT", bad)
