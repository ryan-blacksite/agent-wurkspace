"""Job 77 kit89_reception, piece 3: the Wurkit sign for the fern wall (our logo, never the one in the picture).

Built from unreal/SourceArt/Branding/wurkit_lockup_dark.png via trace_logo.py -> logo_trace.json:
- "urkit": the traced cream outlines as 25 mm deep face-lit channel letters: glowing face (slot led, warm cream
  zone of the led texture), 2 mm rounded trim and returns in dark metal (slot black_metal).
- The W mark: true 3D domes for the four balls (stand 2 cm proud of the letters) and round 21 mm rods for the
  strokes and stem, in the led slot's Wurkit-amber zone (UV V in [0.5, 1)), dark metal on the back halves.
- 6 mm black stand-off pins (100 mm) behind every letter and ball; pin tips are the mount plane at Y=0.
Wall piece rules: mount plane (pin tips) at Y=0, bottom of the lockup at Z=0, centred on X, faces -Y.

Run:  python3 trace_logo.py <repo>/unreal/SourceArt/Branding/wurkit_lockup_dark.png logo_trace.json   (once)
      <bpyenv>/bin/python build_sign.py  ->  f89.decor.sign_wurkit.fernwall_170.glb
"""
import json
import math
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import f89lib as L  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402

OUT = os.path.join(L.HERE, 'f89.decor.sign_wurkit.fernwall_170.glb')
TRACE = json.load(open(os.path.join(L.HERE, 'logo_trace.json')))
SIGN_W = 1.70
PIN = 0.10          # stand-off from the moss (mount plane) to the letters' back
DEPTH = 0.025       # letter depth
BEV = 0.002
YC = -(PIN + DEPTH / 2)

W_ = TRACE['W']
outl = [np.array(o['points']) for o in TRACE['urkit_outlines']]
balls = W_['balls']
left_px = min(b['cx'] - b['r'] for b in balls)
right_px = max(o[:, 0].max() for o in outl)
S = SIGN_W / (right_px - left_px)
CX = (left_px + right_px) / 2
R_TUBE = np.mean([v['width_px'] for v in W_['legs'].values()]) / 2 * S
TL = next(b for b in balls if b['cx'] < 300); TR = next(b for b in balls if b['cx'] > 380)
BIG = max(balls, key=lambda b: b['r']); SMALL = min(balls, key=lambda b: b['r'])
VL, VR = W_['vertex_left'], W_['vertex_right']
# bottom of the lockup: lowest of letter outlines and the stroke tips (tip extends beyond the centreline vertex)
tip_extra = R_TUBE / S / math.sin(math.radians(36))
BOTTOM_PX = max(max(o[:, 1].max() for o in outl), VL[1] + tip_extra, VR[1] + tip_extra)


def X(px):
    return (px - CX) * S


def Z(py):
    return (BOTTOM_PX - py) * S


def letters():
    cu = bpy.data.curves.new('urkit', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude = DEPTH / 2 - BEV; cu.bevel_depth = BEV; cu.bevel_resolution = 2; cu.offset = -BEV
    for o in outl:
        sp = cu.splines.new('POLY'); sp.points.add(len(o) - 1)
        for p, (px, py) in zip(sp.points, o):
            p.co = (X(px), Z(py), 0, 1)
        sp.use_cyclic_u = True
    ob = bpy.data.objects.new('urkit', cu); bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler = (math.radians(90), 0, 0); ob.location = (0, YC, 0)
    return to_mesh(ob)


def to_mesh(ob):
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return bpy.context.view_layer.objects.active


def refill_caps(ob):
    """Blender's curve fill leaves two overlapping cap triangles at sharp serif corners; rebuild the flat front and
    back caps with a clean scanfill of their boundary loops."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    ys = [v.co.y for v in bm.verts]; yf, yb = min(ys), max(ys)
    caps = [f for f in bm.faces if abs(f.normal.y) > 0.999 and
            (all(abs(v.co.y - yf) < 1e-5 for v in f.verts) or all(abs(v.co.y - yb) < 1e-5 for v in f.verts))]
    bmesh.ops.delete(bm, geom=caps, context='FACES_ONLY')
    for yy in (yf, yb):
        edges = [e for e in bm.edges if len(e.link_faces) == 1 and all(abs(v.co.y - yy) < 1e-5 for v in e.verts)]
        bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free()


def strokes():
    cu = bpy.data.curves.new('Wrods', 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = R_TUBE; cu.bevel_resolution = 4; cu.use_fill_caps = True
    paths = [[(TL['cx'], TL['cy']), VL, (BIG['cx'], BIG['cy'])],
             [(BIG['cx'], BIG['cy']), VR, (TR['cx'], TR['cy'])],
             [(SMALL['cx'], SMALL['cy']), (BIG['cx'], BIG['cy'])]]
    for pth in paths:
        sp = cu.splines.new('POLY'); sp.points.add(len(pth) - 1)
        for p, (px, py) in zip(sp.points, pth):
            p.co = (X(px), YC, Z(py), 1)
    ob = bpy.data.objects.new('Wrods', cu); bpy.context.scene.collection.objects.link(ob)
    return to_mesh(ob)


def domes():
    obs = []
    for b in balls:
        r = b['r'] * S
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=1.0,
                                             location=(X(b['cx']), YC, Z(b['cy'])))
        o = bpy.context.object
        o.scale = (r, min(r, 0.032), r)
        bpy.ops.object.transform_apply(location=True, rotation=False, scale=True)   # UVs use world z
        obs.append(o)
    return obs


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]; xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi:
            inside = not inside
        j = i
    return inside


def seg_dist(px, py, poly):
    a = poly; b = np.roll(poly, -1, axis=0)
    ab = b - a; ap = np.array([px, py]) - a
    t = np.clip((ap * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-12), 0, 1)
    d = ap - ab * t[:, None]
    return np.sqrt((d * d).sum(1)).min()


def pin_points():
    """Stand-off pin positions (px): the most interior points of each letter, 1-3 per outline, plus each ball."""
    pts = []
    for o in outl:
        x0, y0 = o.min(0); x1, y1 = o.max(0)
        cand = []
        for gx in np.linspace(x0, x1, 28):
            for gy in np.linspace(y0, y1, 28):
                if point_in_poly(gx, gy, o):
                    cand.append((seg_dist(gx, gy, o), gx, gy))
        cand.sort(reverse=True)
        npins = 1 if (x1 - x0) * (y1 - y0) < 2500 else (3 if (x1 - x0) > 120 else 2)
        chosen = []
        span = max(x1 - x0, y1 - y0)
        for d, gx, gy in cand:
            if d < 4:
                break
            if all(math.hypot(gx - a, gy - b) > span * 0.45 for a, b in chosen):
                chosen.append((gx, gy))
            if len(chosen) == npins:
                break
        pts += chosen
    pts += [(b['cx'], b['cy']) for b in balls]
    return pts


def pins():
    mb = L.MeshBuilder()
    rp = 0.003; n = 12
    for px, py in pin_points():
        x, z = X(px), Z(py)
        y1 = YC + 0.004   # into the letter / ball body
        V = [(x + rp * math.cos(2 * math.pi * k / n), y, z + rp * math.sin(2 * math.pi * k / n))
             for y in (0.0, y1) for k in range(n)]
        F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + \
            [((k + 1) % n, k, n + k, n + (k + 1) % n) for k in range(n)]
        U = [[(V[i][0], V[i][2]) for i in F[0]], [(V[i][0], V[i][2]) for i in F[1]]]
        for k in range(n):
            a0 = 2 * math.pi * rp * k / n; a1 = 2 * math.pi * rp * (k + 1) / n
            U.append([(a1, 0.0), (a0, 0.0), (a0, -y1), (a1, -y1)])
        mb.add(V, F, 'black_metal', U)
    return mb.build('pins'), len(pin_points())


def assign(ob, part):
    """Slots by facing: front (-Y) faces glow (slot led), everything else dark metal. UVs: led faces planar (x, z),
    shifted to V+0.02 (cream) for the letters or V+0.52 (amber) for the W; metal faces box-mapped."""
    me = ob.data
    me.materials.clear()
    me.materials.append(L.get_mat('led')); me.materials.append(L.get_mat('black_metal'))
    while me.uv_layers:                 # one clean UV map per part, same name on every part before joining
        me.uv_layers.remove(me.uv_layers[0])
    uvl = me.uv_layers.new(name='UVMap')
    thr = -0.95 if part == 'letters' else 0.05
    voff = 0.02 if part == 'letters' else 0.52
    for p in me.polygons:
        front = p.normal.y < thr
        p.material_index = 0 if front else 1
        if front and part != 'letters':
            # curved W faces: exact-scale planar projection along each face's own normal, centred in the amber zone
            n = p.normal; tu = n.cross((0, 0, 1)) if abs(n.z) < 0.9 else n.cross((1, 0, 0))
            tu.normalize(); tv = n.cross(tu); tv.normalize()
            c = p.center
            for li in p.loop_indices:
                d = me.vertices[me.loops[li].vertex_index].co - c
                uvl.data[li].uv = (c.x + d.dot(tu), 0.75 + d.dot(tv))
            continue
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if front:
                uvl.data[li].uv = (co.x, voff + co.z)
            else:
                uvl.data[li].uv = L.box_uv(np.array(co), np.array(p.normal))
    me.update()


def build():
    L.reset()
    let = letters()
    refill_caps(let)
    assign(let, 'letters')
    for p in let.data.polygons:
        p.use_smooth = False
    rods = strokes(); L.clean(rods); L.recalc_normals(rods); assign(rods, 'W')
    for p in rods.data.polygons:
        p.use_smooth = True
    ds = domes()
    for d in ds:
        assign(d, 'W')
        for p in d.data.polygons:
            p.use_smooth = True
    pn, npins = pins()
    L.recalc_normals(pn)
    for part in [let, rods] + ds + [pn]:
        assert [u.name for u in part.data.uv_layers] == ['UVMap'], (part.name, [u.name for u in part.data.uv_layers])
    ob = L.join([let, rods] + ds + [pn], 'f89.decor.sign_wurkit.fernwall_170')
    L.merge_slots(ob)
    L.sharp_by_angle(ob, 50)
    lo, hi = L.bounds(ob)
    for v in ob.data.vertices:          # exact: bottom of the lockup at Z=0
        v.co.z -= lo[2]
    lo, hi = L.bounds(ob)
    print('scale m/px %.5f' % S, 'tube r %.4f' % R_TUBE, 'pins', npins, 'size', (hi - lo).round(4), 'lo', lo.round(4))
    L.export_glb(ob, OUT)
    return ob


if __name__ == '__main__':
    build()
