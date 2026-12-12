"""Shared helpers for the floor 8/9 glass office front kits (Blender 5.0, run as a Python module).

Everything is built as real geometry: frame members are swept bevelled profiles (with glass slots, shadow-line
grooves and gasket beads), glass is 10-12 mm thick slabs, hardware is swept or bevelled solids. Model is Z-up in
metres; the glTF exporter converts to Y-up. UVs are real-world scale (1 UV unit = 1 m): sweeps get u = length along
the path, v = length around the profile; boxes get box projection.
"""
import math
import bpy
import bmesh
import numpy as np
from mathutils import Vector

# --------------------------------------------------------------------------------------------- scene / materials

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()
    for m in list(bpy.data.materials):
        bpy.data.materials.remove(m)


def _oak_image(name="oak_preview", n=1024, seed=7):
    """1 m x 1 m rift-cut white-oak veneer preview (grain runs along V): 6 leaves of ~167 mm, fine straight grain
    lines with a slow drift, elongated pore streaks, faint ray flecks and leaf-to-leaf tone variation."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n          # x across grain, y along grain (V)
    leaves = 6
    leaf = np.floor(x * leaves).astype(np.int32)
    light = np.array([0.76, 0.60, 0.38], np.float32)          # sRGB, warm golden white oak
    dark = np.array([0.58, 0.43, 0.25], np.float32)
    img = np.zeros((n, n, 3), np.float32)
    for i in range(leaves):
        m = leaf == i
        ph = rng.uniform(0, 100)
        lx = x * leaves - i
        drift = (0.010 * np.sin(2 * math.pi * int(rng.integers(1, 3)) * y + ph)    # periodic in V: tiles cleanly
                 + 0.003 * np.sin(2 * math.pi * int(rng.integers(4, 7)) * y + ph))
        u = (lx + drift) * rng.uniform(38, 52)
        lines = 0.5 + 0.5 * np.sin(u * 2 * math.pi)
        lines = lines ** 3                                     # thin late-wood lines
        fine = 0.5 + 0.5 * np.sin((lx + drift) * rng.uniform(260, 320) * 2 * math.pi + ph)
        t = np.clip(0.55 * lines + 0.12 * fine + rng.uniform(-0.06, 0.06), 0, 1)
        col = light[None, None] * (1 - t[..., None]) + dark[None, None] * t[..., None]
        col *= 1 + rng.uniform(-0.04, 0.04)
        img[m] = col[m]
    # pores: short dark streaks along the grain
    seeds = (rng.random((n, n)) > 0.992).astype(np.float32)
    k = 28
    streak = np.zeros_like(seeds)
    for j in range(k):
        streak = np.maximum(streak, np.roll(seeds, j, axis=0))
    img *= (1 - 0.16 * streak)[..., None]
    # faint ray flecks (lighter short horizontal-ish dashes typical of rift oak)
    fl = (rng.random((n, n)) > 0.9985).astype(np.float32)
    fl = np.clip(fl + np.roll(fl, 1, 1) + np.roll(fl, 2, 1) + np.roll(fl, 3, 1), 0, 1)
    img = img * (1 - 0.10 * fl[..., None]) + 0.10 * fl[..., None] * 0.85
    seam = np.abs((x * leaves) - np.round(x * leaves)) < 0.0012
    img[seam] *= 0.88
    img = np.clip(img, 0, 1)
    im = bpy.data.images.new(name, n, n, alpha=False)
    rgba = np.concatenate([img, np.ones((n, n, 1), np.float32)], axis=2)
    im.pixels.foreach_set(rgba.ravel())
    im.file_format = "PNG"
    im.pack()
    return im


def _principled(name, color, metallic=0.0, rough=0.5, transmission=0.0, ior=1.5, image=None, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = rough
    p.inputs["IOR"].default_value = ior
    p.inputs["Transmission Weight"].default_value = transmission
    if image is not None:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = image
        nt.links.new(t.outputs["Color"], p.inputs["Base Color"])
    return m


_MATS = {}


def mat(slot):
    """Preview material per kit slot (they are swapped for scanned materials in Unreal)."""
    if slot in _MATS:
        return _MATS[slot]
    if slot == "glass":
        m = _principled("glass", (0.93, 0.97, 0.955), rough=0.02, transmission=1.0, ior=1.52)
    elif slot == "black_metal":
        m = _principled("black_metal", (0.018, 0.018, 0.019), metallic=0.35, rough=0.42)
    elif slot == "oak":
        m = _principled("oak", (0.6, 0.42, 0.25), rough=0.55, image=_oak_image())
    else:
        raise ValueError(slot)
    _MATS[slot] = m
    return m


# --------------------------------------------------------------------------------------------- 2D profiles

def fillet_poly(pts, radii, seg=3):
    """Round each corner of a closed 2D polygon. radii: float or list (0 = keep sharp)."""
    n = len(pts)
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * n
    out = []
    for i in range(n):
        p = Vector(pts[i]); a = Vector(pts[i - 1]); b = Vector(pts[(i + 1) % n])
        r = radii[i]
        if r <= 0:
            out.append((p.x, p.y)); continue
        da = (a - p); db = (b - p)
        la, lb = da.length, db.length
        da.normalize(); db.normalize()
        cosang = max(-1.0, min(1.0, da.dot(db)))
        ang = math.acos(cosang)
        if ang < 1e-4 or abs(ang - math.pi) < 1e-4:
            out.append((p.x, p.y)); continue
        t = r / math.tan(ang / 2)
        t = min(t, la * 0.49, lb * 0.49)
        r = t * math.tan(ang / 2)
        p1 = p + da * t; p2 = p + db * t
        bis = (da + db).normalized()
        c = p + bis * (r / math.sin(ang / 2))
        a1 = math.atan2(p1.y - c.y, p1.x - c.x); a2 = math.atan2(p2.y - c.y, p2.x - c.x)
        d = a2 - a1
        while d > math.pi: d -= 2 * math.pi
        while d < -math.pi: d += 2 * math.pi
        for k in range(seg + 1):
            aa = a1 + d * k / seg
            out.append((c.x + r * math.cos(aa), c.y + r * math.sin(aa)))
    return out


def rrect(w, h, r, seg=3, cx=0.0, cy=0.0):
    pts = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
    return fillet_poly(pts, r, seg)


# --------------------------------------------------------------------------------------------- sweeps

def _new_obj(name, bm, slot):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat(slot))
    return ob


def sweep(name, profile, path, slot, up=None, side=None, closed=False, caps=True, end_sides=None, plane_n=None):
    """Sweep a closed 2D profile along a 3D polyline with mitred joints.

    Profile (a, b): a is measured along the frame's `side` axis, b along its `up` axis.
    Frames: if plane_n is given (planar path), side = plane_n x tangent and up = plane_n, i.e. the profile's b axis
    is the plane normal. Otherwise up is a fixed vector (default Z) and side = up x tangent.
    end_sides: optional (side_start, side_end) to force the cut plane at the open ends (e.g. radial cuts); the given
    vector is the direction the profile's a-axis maps to (it is scaled so the profile keeps its true width).
    """
    P = [Vector(p) for p in path]
    n = len(P)
    upv = Vector(up) if up is not None else Vector((0, 0, 1))
    tans = []
    for i in range(n):
        if closed:
            t_in = (P[i] - P[i - 1]).normalized(); t_out = (P[(i + 1) % n] - P[i]).normalized()
        else:
            t_in = (P[i] - P[i - 1]).normalized() if i > 0 else (P[1] - P[0]).normalized()
            t_out = (P[i + 1] - P[i]).normalized() if i < n - 1 else (P[-1] - P[-2]).normalized()
        tans.append((t_in, t_out))
    frames = []
    for i, (t_in, t_out) in enumerate(tans):
        t = (t_in + t_out).normalized()
        if plane_n is not None:
            N = Vector(plane_n)
            s_dir = N.cross(t).normalized()
            s_seg = N.cross(t_in).normalized()
            u_vec = N.copy()
        else:
            s_dir = upv.cross(t).normalized()
            s_seg = upv.cross(t_in).normalized()
            u_vec = upv.copy()
        if end_sides is not None and not closed and (i == 0 or i == n - 1):
            forced = Vector(end_sides[0] if i == 0 else end_sides[1]).normalized()
            s_dir = forced
        sc = 1.0 / max(0.2, abs(s_dir.dot(s_seg)))
        frames.append((s_dir * sc, u_vec))
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    rings = []
    for i in range(n):
        s, u = frames[i]
        rings.append([bm.verts.new(P[i] + s * a + u * b) for (a, b) in profile])
    # path length per vertex (centreline) and perimeter length per profile vertex
    L = [0.0]
    for i in range(1, n):
        L.append(L[-1] + (P[i] - P[i - 1]).length)
    if closed:
        L.append(L[-1] + (P[0] - P[-1]).length)
    m = len(profile)
    V = [0.0]
    for j in range(1, m + 1):
        a0, b0 = profile[j - 1]; a1, b1 = profile[j % m]
        V.append(V[-1] + math.hypot(a1 - a0, b1 - b0))
    segs = n if closed else n - 1
    for i in range(segs):
        r0 = rings[i]; r1 = rings[(i + 1) % n]
        for j in range(m):
            f = bm.faces.new((r0[j], r0[(j + 1) % m], r1[(j + 1) % m], r1[j]))
            uvs = [(L[i], V[j]), (L[i], V[j + 1]), (L[i + 1], V[j + 1]), (L[i + 1], V[j])]
            for lp, uv in zip(f.loops, uvs):
                lp[uvl].uv = uv
    if caps and not closed:
        for ring in (rings[0], rings[-1]):
            f = bm.faces.new(ring)
            _box_uv_face(f, uvl)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _new_obj(name, bm, slot)


def _box_uv_face(f, uvl):
    nrm = f.normal if f.normal.length > 0.5 else Vector((0, 0, 1))
    if nrm.length < 0.5:
        nrm = Vector((0, 0, 1))
    ax = max(range(3), key=lambda k: abs(nrm[k]))
    for lp in f.loops:
        co = lp.vert.co
        if ax == 0:
            lp[uvl].uv = (co.y, co.z)
        elif ax == 1:
            lp[uvl].uv = (co.x, co.z)
        else:
            lp[uvl].uv = (co.x, co.y)


def box(name, lo, hi, slot, bevel=0.002, seg=2):
    """Axis-aligned box from lo to hi (world), all edges bevelled."""
    lo = Vector(lo); hi = Vector(hi)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((lo.x + (v.co.x + 0.5) * (hi.x - lo.x), lo.y + (v.co.y + 0.5) * (hi.y - lo.y),
                       lo.z + (v.co.z + 0.5) * (hi.z - lo.z)))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=bevel, segments=seg, affect="EDGES",
                        profile=0.5, clamp_overlap=True)
    uvl = bm.loops.layers.uv.new("UVMap")
    bm.normal_update()
    for f in bm.faces:
        _box_uv_face(f, uvl)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _new_obj(name, bm, slot)


def cylinder(name, center, radius, depth, axis, slot, seg=24, bevel=0.0008):
    """Cylinder along axis 'x'|'y'|'z' centred at center."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=radius, radius2=radius,
                          depth=depth)
    if bevel > 0:
        cap_edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6]
        bmesh.ops.bevel(bm, geom=cap_edges, offset=bevel, segments=2, affect="EDGES", profile=0.5,
                        clamp_overlap=True)
    c = Vector(center)
    for v in bm.verts:
        x, y, z = v.co
        if axis == "x":
            v.co = Vector((z, x, y))
        elif axis == "y":
            v.co = Vector((x, z, y))
        v.co += c
    uvl = bm.loops.layers.uv.new("UVMap")
    bm.normal_update()
    for f in bm.faces:
        _box_uv_face(f, uvl)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _new_obj(name, bm, slot)


# --------------------------------------------------------------------------------------------- frame pieces

def channel_profile(depth, height, slot_w, web, groove=True, open_down=True, r_out=0.0025):
    """Cross-section (a = across the glass line, b = vertical, b=0 at the channel's closed face) of a U head/base
    channel with a glass slot, two shadow-line grooves and bevelled corners. Returns points (a, b) with b in
    [0, height] measured from the closed face towards the open side; caller maps b to z."""
    D = depth / 2; G = slot_w / 2
    gd, g1, g2 = 0.0018, height * 0.45, height * 0.45 + 0.004
    pts = [(-D, 0), (D, 0)]
    r = [r_out, r_out]
    if groove:
        pts += [(D, g1), (D - gd, g1), (D - gd, g2), (D, g2)]
        r += [0.0004, 0.0004, 0.0004, 0.0004]
    pts += [(D, height), (G, height), (G, web), (-G, web), (-G, height), (-D, height)]
    r += [r_out, 0.0008, 0.0006, 0.0006, 0.0008, r_out]
    if groove:
        pts += [(-D, g2), (-D + gd, g2), (-D + gd, g1), (-D, g1)]
        r += [0.0004, 0.0004, 0.0004, 0.0004]
    return fillet_poly(pts, r, 2)


def half_mullion_plan(hw, depth, slot_w, web=0.003, seam_chamfer=0.0012, r=0.0018):
    """Plan section of half a slim mullion: s from 0 (seam) to hw (towards the pane), n across the glass line."""
    D = depth / 2; G = slot_w / 2
    pts = [(0, -D), (hw, -D), (hw, -G), (web, -G), (web, G), (hw, G), (hw, D), (0, D)]
    rr = [seam_chamfer, r, 0.0006, 0.0005, 0.0005, 0.0006, r, seam_chamfer]
    return fillet_poly(pts, rr, 2)


def extrude_plan(name, plan_pts, origin, s_dir, n_dir, z0, z1, slot):
    """Vertical prism: plan point (s, n) -> origin + s*s_dir + n*n_dir, from z0 to z1. UV u = perimeter, v = z."""
    O = Vector((origin[0], origin[1], 0)); S = Vector((s_dir[0], s_dir[1], 0)); N = Vector((n_dir[0], n_dir[1], 0))
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    bot = []; top = []
    for (s, n) in plan_pts:
        p = O + S * s + N * n
        bot.append(bm.verts.new((p.x, p.y, z0))); top.append(bm.verts.new((p.x, p.y, z1)))
    m = len(plan_pts)
    per = [0.0]
    for j in range(1, m + 1):
        per.append(per[-1] + (bot[j % m].co - bot[j - 1].co).length)
    for j in range(m):
        f = bm.faces.new((bot[j], bot[(j + 1) % m], top[(j + 1) % m], top[j]))
        for lp, uv in zip(f.loops, [(per[j], z0), (per[j + 1], z0), (per[j + 1], z1), (per[j], z1)]):
            lp[uvl].uv = uv
    for ring in (bot, top):
        f = bm.faces.new(ring); _box_uv_face(f, uvl)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _new_obj(name, bm, slot)


def glass_pane(name, p0, p1, z0, z1, thick, edge=0.0008):
    """Flat glass slab whose centre plane runs from plan point p0 to p1, z0..z1, with arrised (1 mm) edges."""
    p0 = Vector((p0[0], p0[1], 0)); p1 = Vector((p1[0], p1[1], 0))
    t = (p1 - p0); L = t.length; t.normalize()
    nrm = Vector((0, 0, 1)).cross(t)
    prof = rrect(thick, z1 - z0, edge, 1, 0, (z0 + z1) / 2)
    return sweep(name, prof, [p0, p1], "glass")


def arc_points(center, radius, a0, a1, n):
    c = Vector(center)
    return [c + Vector((radius * math.sin(a0 + (a1 - a0) * i / n), -radius * math.cos(a0 + (a1 - a0) * i / n), 0))
            for i in range(n + 1)]


# --------------------------------------------------------------------------------------------- hardware

def d_pull(name, x, y_face, z_mid, length, standoff, bar=0.022, bend=0.018, side=-1):
    """D-shaped pull handle on a glass/door face. Lies in the plane x = const; y_face is the face it mounts to and
    side (-1 / +1) the direction it stands out. Rounded-square bar profile with bent corners, plus rosettes."""
    s = side
    z0, z1 = z_mid - length / 2, z_mid + length / 2
    yo = y_face + s * standoff
    raw = [(y_face, z0), (yo, z0), (yo, z1), (y_face, z1)]
    # fillet the two outer corners of the path
    pts2 = [raw[0]]
    for i in (1, 2):
        p = Vector(raw[i]); a = Vector(raw[i - 1]); b = Vector(raw[i + 1])
        da = (a - p).normalized(); db = (b - p).normalized()
        c = p + da * bend + db * bend
        p1 = p + da * bend; p2 = p + db * bend
        for k in range(7):
            ang = (math.pi / 2) * k / 6
            q = c + (p1 - c) * math.cos(ang) + (p2 - c) * math.sin(ang)
            pts2.append((q.x, q.y))
    pts2.append(raw[3])
    path = [Vector((x, py, pz)) for (py, pz) in pts2]
    prof = rrect(bar, bar, bar * 0.32, 3)
    objs = [sweep(name, prof, path, "black_metal", plane_n=(1, 0, 0))]
    for i, zz in enumerate((z0, z1)):
        objs.append(cylinder(name + f"_ros{i}", (x, y_face + s * 0.003, zz), bar * 0.75, 0.006, "y", "black_metal"))
    return objs


# --------------------------------------------------------------------------------------------- finishing

def finish(objs, name, out_path):
    """Join, shade smooth by angle, apply transforms, export glb. Returns (dims, tris)."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name; ob.data.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    # merge duplicate material slots
    slots = {}
    me = ob.data
    remap = {}
    for i, m in enumerate(me.materials):
        if m.name not in slots:
            slots[m.name] = len(slots)
        remap[i] = slots[m.name]
    order = sorted(slots, key=lambda k: slots[k])
    idx = np.zeros(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", idx)
    idx = np.vectorize(lambda i: remap[int(i)])(idx) if len(idx) else idx
    me.materials.clear()
    for k in order:
        me.materials.append(bpy.data.materials[k])
    me.polygons.foreach_set("material_index", idx.astype(np.int32))
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32))
    me.validate()
    bpy.ops.export_scene.gltf(filepath=out_path, export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_materials="EXPORT", export_image_format="AUTO")
    dims = tuple(round(v, 4) for v in ob.dimensions)
    me.calc_loop_triangles()
    return dims, len(me.loop_triangles), order, ob
