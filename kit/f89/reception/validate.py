"""Bug pass for the job 77 glbs: re-import each file fresh and check it against catalog.json and the kit rules.

usage: <bpyenv>/bin/python validate.py
Checks: one mesh object, transforms identity, size matches catalog (1 mm), placement rule (floor: Z=0 + centred;
wall: back/mount at Y=0, Z=0, centred X), material slots exactly as catalogued and from the allowed list, a UV map
on every face with real-world scale (median UV/world area ratio ~1), no zero-area faces, consistent winding on
manifold edges (no flipped neighbours), outward-facing normals (see check_outward), only the leaf material
double-sided, file under 20 MB.
"""
import json
import math
import os
import sys
import numpy as np
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
ALLOWED = {'oak', 'oak_fluted', 'oak_dark', 'concrete', 'plaster_white', 'moss', 'fern', 'glass', 'black_metal',
           'stone', 'soil', 'led'}
def parts(co, polys, tol=1e-5):
    """Weld positions (the glTF importer splits vertices at UV seams and hard edges), then group the polygons
    into parts joined across manifold edges only (exactly two faces, opposite directions), so two solids that
    merely touch at an edge, like the W rods meeting at a vertex, count as separate parts.
    Returns welded vertex ids and a list of polygon-index lists."""
    key = np.round(co / tol).astype(np.int64)
    _, wid = np.unique(key, axis=0, return_inverse=True)
    wid = wid.ravel()
    parent = list(range(len(polys)))

    def find(a):
        r = a
        while parent[r] != r:
            r = parent[r]
        while parent[a] != r:
            parent[a], a = r, parent[a]
        return r
    by_edge = {}
    for i, pv in enumerate(polys):
        w = [wid[v] for v in pv]
        for k in range(len(w)):
            a, b = w[k], w[(k + 1) % len(w)]
            by_edge.setdefault((min(a, b), max(a, b)), []).append((i, a < b))
    for lst in by_edge.values():
        if len(lst) == 2 and lst[0][1] != lst[1][1]:
            ra, rb = find(lst[0][0]), find(lst[1][0])
            if ra != rb:
                parent[rb] = ra
    groups = {}
    for i in range(len(polys)):
        groups.setdefault(find(i), []).append(i)
    return wid, list(groups.values())


def check_outward(me, slots, wall):
    """Faces must point out of the solid they bound (single-sided materials cull the rest in Unreal).
    - closed part (every edge shared by exactly two faces, opposite directions): signed volume must be > 0.
    - open part that is not leaf sheets: cast a ray from each face centre along -normal, into the material.
      The first face of the same part it meets must be seen from behind (its normal along the ray); seeing it
      from the front means the face points into the solid. Fails above 2 % of the faces that hit anything.
    - wall pieces: an open single-sided part's area-weighted normal must point away from the wall (-Y).
    Returns (messages, summary)."""
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    polys = [tuple(p.vertices) for p in me.polygons]
    wid, groups = parts(co, polys)
    msgs = []
    n_closed = n_open = n_leaf = 0
    worst_open = 0.0
    for fl in groups:
        names = {slots[me.polygons[i].material_index] for i in fl}
        if names == {'fern'}:
            n_leaf += 1; continue                       # thin double-sided leaf sheets: no inside
        edges = {}
        vol = 0.0
        c0 = co[polys[fl[0]][0]]
        for i in fl:
            w = [wid[v] for v in polys[i]]
            for k in range(len(w)):
                e = (w[k], w[(k + 1) % len(w)]); edges[e] = edges.get(e, 0) + 1
            p = co[list(polys[i])] - c0
            for k in range(1, len(p) - 1):
                vol += float(np.dot(p[0], np.cross(p[k], p[k + 1]))) / 6.0
        closed = all(n == 1 and edges.get((b, a), 0) == 1 for (a, b), n in edges.items())
        label = '+'.join(sorted(names))
        if closed:
            n_closed += 1
            if vol <= 0:
                msgs.append('closed %s part (%d faces) is inside out: signed volume %.6f m3' % (label, len(fl), vol))
            continue
        n_open += 1
        loc = sorted({v for i in fl for v in polys[i]})
        remap = {v: k for k, v in enumerate(loc)}
        bvh = BVHTree.FromPolygons([tuple(co[v]) for v in loc], [[remap[v] for v in polys[i]] for i in fl])
        fronts = hits = 0
        nsum = np.zeros(3)
        for i in fl:
            p = me.polygons[i]
            n = Vector(p.normal)
            nsum += np.array(n) * p.area
            loc_hit, nrm, idx, dist = bvh.ray_cast(Vector(p.center) - n * 1e-5, -n)
            if idx is None:
                continue
            hits += 1
            if nrm.dot(-n) < 0:
                fronts += 1
        frac = fronts / hits if hits else 0.0
        worst_open = max(worst_open, frac)
        if frac > 0.02:
            msgs.append('open %s part (%d faces): %.1f%% of faces point into the solid' % (label, len(fl), 100 * frac))
        if wall and nsum[1] >= 0:
            msgs.append('open %s part faces into the wall (mean normal y %.3f)' % (label, nsum[1] / np.linalg.norm(nsum)))
    summary = '%d closed parts (all positive volume: %s), %d open parts (worst inward share %.1f%%), %d leaf sheets' % (
        n_closed, 'yes' if not any('inside out' in m for m in msgs) else 'NO', n_open, 100 * worst_open, n_leaf)
    return msgs, summary



cat = json.load(open(os.path.join(HERE, 'catalog.json')))
bad = 0
for item in cat:
    path = os.path.join(HERE, item['file'])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    objs = [o for o in bpy.context.scene.objects]
    meshes = [o for o in objs if o.type == 'MESH']
    msgs = []
    if len(objs) != 1 or len(meshes) != 1:
        msgs.append('expected exactly one mesh object, got %s' % [o.name for o in objs])
    ob = meshes[0]
    if (ob.matrix_world - ob.matrix_world.Identity(4)).to_scale().length > 1e-6 and \
            any(abs(ob.matrix_world[i][j] - (1 if i == j else 0)) > 1e-6 for i in range(4) for j in range(4)):
        msgs.append('object transform is not identity: %s' % ob.matrix_world)
    me = ob.data
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    lo, hi = co.min(0), co.max(0); size = hi - lo
    if np.abs(size - np.array(item['size_m'])).max() > 0.001:
        msgs.append('size %s != catalog %s' % (size.round(4), item['size_m']))
    rule = item['placement']
    if rule == 'floor':
        if abs(lo[2]) > 1e-4 or abs(lo[0] + hi[0]) > 1e-3 or abs(lo[1] + hi[1]) > 1e-3:
            msgs.append('floor rule broken: lo %s hi %s' % (lo.round(4), hi.round(4)))
    else:
        if abs(hi[1]) > 1e-4 or abs(lo[2]) > 1e-4 or abs(lo[0] + hi[0]) > 1e-3:
            msgs.append('wall rule broken: lo %s hi %s' % (lo.round(4), hi.round(4)))
    slots = [m.name for m in me.materials]
    if sorted(slots) != sorted(item['material_slots']) or not set(slots) <= ALLOWED:
        msgs.append('slots %s vs catalog %s' % (slots, item['material_slots']))
    for m in me.materials:
        if (m.name == 'fern') == m.use_backface_culling:
            msgs.append('%s should be %s' % (m.name, 'double-sided' if m.name == 'fern' else 'single-sided'))
    omsgs, osum = check_outward(me, slots, rule != 'floor')
    msgs += omsgs
    print('   orientation: ' + osum)
    if not me.uv_layers:
        msgs.append('no UV map')
    else:
        uv = me.uv_layers[0].data
        ratios = {s: [] for s in slots}
        wsum = {s: [0.0, 0.0] for s in slots}
        zero = 0
        for p in me.polygons:
            if p.area < 1e-10:
                zero += 1; continue
            pts = [uv[li].uv for li in p.loop_indices]
            a = 0.0
            for k in range(1, len(pts) - 1):
                a += abs((pts[k][0] - pts[0][0]) * (pts[k + 1][1] - pts[0][1]) -
                         (pts[k + 1][0] - pts[0][0]) * (pts[k][1] - pts[0][1])) / 2
            ratios[slots[p.material_index]].append(a / p.area)
            wsum[slots[p.material_index]][0] += a; wsum[slots[p.material_index]][1] += p.area
        if zero:
            msgs.append('%d zero-area faces' % zero)
        for s, r in ratios.items():
            if r:
                med = float(np.median(r)); aw = wsum[s][0] / wsum[s][1]
                tag = '' if 0.85 < aw < 1.18 else '   <-- UV scale off'
                if tag:
                    msgs.append('UV scale %s area-weighted %.3f' % (s, aw))
                print('   %-14s faces %6d  UV/world area: area-weighted %.3f, per-face median %.3f (bevel strips'
                      ' pull the median)%s' % (s, len(r), aw, med, tag))
    bm = bmesh.new(); bm.from_mesh(me)
    flipped = 0
    for e in bm.edges:
        if len(e.link_faces) == 2:
            f1, f2 = e.link_faces
            v0, v1 = e.verts
            def dir_in(f):
                vs = list(f.verts)
                i = vs.index(v0)
                return vs[(i + 1) % len(vs)] is v1
            if dir_in(f1) == dir_in(f2):
                flipped += 1
    bm.free()
    if flipped:
        msgs.append('%d manifold edges with inconsistent winding' % flipped)
    mb = os.path.getsize(path) / 1e6
    if mb > 20:
        msgs.append('file %.1f MB > 20 MB' % mb)
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    print('%s: size %s  lo %s  tris %d  %.1f MB  slots %s' % (item['id'], size.round(4), lo.round(4), tris, mb, slots))
    for m in msgs:
        print('   FAIL', m); bad += 1
    if not msgs:
        print('   ok')
sys.exit(1 if bad else 0)
