"""Cove bug pass: chain pairs of sections by their catalog anchors and measure the gap between the
end ring of one and the start ring of the next (re-imported from the glbs)."""
import sys, json, math, itertools, bpy
import numpy as np
d = sys.argv[1]
cat = {c["id"]: c for c in json.load(open(d + "/catalog.json"))}
def load(i):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f"{d}/{i}.glb")
    o = [o for o in bpy.context.scene.objects if o.type == "MESH"][0]
    return np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices])
def ring(V, anchor, yaw):
    t = np.array([math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0])
    a = np.array(anchor)
    dist = (V - a) @ t
    return V[np.abs(dist) < 2e-5]
worst = 0
ids = list(cat)
verts = {i: load(i) for i in ids}
for A, B in itertools.product(ids, ids):
    ca, cb = cat[A], cat[B]
    ea, eb = ca["end_anchor"], cb["start_anchor"]
    ra = ring(verts[A], ea["xyz_m"], ea["yaw_deg"])
    rb = ring(verts[B], eb["xyz_m"], eb["yaw_deg"])
    th = math.radians(ea["yaw_deg"] - eb["yaw_deg"])
    R = np.array([[math.cos(th), -math.sin(th), 0], [math.sin(th), math.cos(th), 0], [0, 0, 1]])
    rbt = (rb - np.array(eb["xyz_m"])) @ R.T + np.array(ea["xyz_m"])
    gap = max(np.min(np.linalg.norm(ra - p, axis=1)) for p in rbt)
    worst = max(worst, gap)
    if len(ra) != len(rb): print("ring count differs", A, B, len(ra), len(rb))
print("pairs", len(ids) ** 2, "ring verts", len(ra), "worst gap (m)", f"{worst:.2e}")
