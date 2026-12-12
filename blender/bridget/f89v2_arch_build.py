"""Floors 8 and 9, round 2: the built pieces Ryan's Dec 12 pictures need (blacksite-comms references/floor8-9/v2).

Furniture, plants and lamps come from Fab. These are the joinery and architecture pieces no store sells at our
sizes, modelled here with real profiles, bevels and world-scaled UVs so wood grain, concrete and fabric read right:

- f9_pod          floor 9 glass office: rounded front corners (r 0.55 m), thin black frame top and bottom, posts,
                  a glass door with a black frame and a 1.2 m bar pull. Picture: floor9-wall-offices.png.
- f8_arch_bay     floor 8 arched glass room front, one bay: concrete infill above a round-headed arch, black frame
                  tube round the arch, transom, double glass doors with bar pulls. Picture: floor8-offices.png.
- f8_moss_wall    floor 8 lift lobby: white panel wall with a half-round moss niche (moss on its own slot).
                  Picture: floor8-elevator-entry.png.
- f8_recp_counter curved reception counter: fluted oak front (half-round flutes, 80 mm pitch), dark stone top.
- f8_tree_bench   round bench round a tree: fluted oak base, dark upholstered ring seat, soil bed in the middle.
- ceil_slats      wood slat ceiling module, 4.0 x 1.2 m: 50 x 120 mm oak slats at 120 mm pitch on black felt.
- ceil_slat_led   a linear light channel the length of the module (emissive slot; Unreal adds the light).
- ceil_beams_<n>  wood beam grids (120 x 300 mm glulam beams at 1.2 m both ways) for the lobby.
- planter_wood    desk-pod planter box 1.4 x 0.4 x 0.75 m, oak with a soil bed (plants come from Fab).
- planter_conc    concrete planter trough 2.0 x 0.6 x 0.55 m with a soil bed.
- planter_conc_sq concrete planter cube 0.7 x 0.7 x 0.6 m.
- column_conc     board-formed concrete column 0.6 x 0.6 m with 20 mm chamfers, 3.45 m.
- coffee_counter  coffee bar counter 3.0 x 0.7 x 1.05 m: fluted oak front, stone top, upstand.
- rug_round       round rug 2.6 m, 12 mm thick with a rounded edge.

Units are metres. Pieces are modelled in Unreal axes (x forward, y right, z up) and flipped on export, so a
piece's local frame in Unreal matches the numbers here. Every face gets UVs in metres (1 UV = 1 m), so a material
tiles at its real size.

    blender --background --factory-startup --python blender/bridget/f89v2_arch_build.py -- <outdir>
"""
import bmesh
import bpy
import math
import sys
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1].rstrip("/\\") + "/"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

MATS = {}


def mat(name):
    if name not in MATS:
        MATS[name] = bpy.data.materials.new(name)
    return MATS[name]


# ----------------------------------------------------------------------------- mesh helpers (Unreal axes, metres)
class Mesh:
    """Collects faces per material slot, in Unreal axes; written out as one object."""

    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.slots = []
        self.uv = self.bm.loops.layers.uv.new("UVMap")

    def slot(self, m):
        if m not in self.slots:
            self.slots.append(m)
        return self.slots.index(m)

    def v(self, p):
        # Unreal (x, y, z) -> Blender (x, -y, z); the export maps it back
        return self.bm.verts.new((p[0], -p[1], p[2]))

    def quad(self, pts, m, flip=False):
        vs = [self.v(p) for p in pts]
        if flip:
            vs.reverse()
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = self.slot(m)
        return f

    def box(self, x0, x1, y0, y1, z0, z1, m, bevel=0.0):
        sub = bmesh.new()
        bmesh.ops.create_cube(sub, size=1.0)
        for vv in sub.verts:
            vv.co = Vector(((x0 + x1) / 2 + vv.co.x * (x1 - x0), -((y0 + y1) / 2 + vv.co.y * (y1 - y0)),
                            (z0 + z1) / 2 + vv.co.z * (z1 - z0)))
        if bevel:
            bmesh.ops.bevel(sub, geom=sub.edges[:], offset=bevel, segments=2, affect="EDGES", profile=0.5)
        self.merge(sub, m)

    def merge(self, sub, m):
        idx = self.slot(m)
        me = bpy.data.meshes.new("tmp")
        sub.to_mesh(me)
        sub.free()
        n0 = len(self.bm.faces)
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        self.bm.faces.ensure_lookup_table()
        for f in self.bm.faces[n0:]:
            f.material_index = idx

    def prism(self, outline, z0, z1, m, cap=True):
        """Extrude a closed outline (list of (x, y), counter-clockwise in Unreal) from z0 to z1."""
        n = len(outline)
        for i in range(n):
            a, b = outline[i], outline[(i + 1) % n]
            self.quad([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], m)
        if cap:
            self.quad([(x, y, z1) for x, y in outline], m)
            self.quad([(x, y, z0) for x, y in reversed(outline)], m)

    def finish(self, smooth_angle=35.0):
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0005)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        # box-projected UVs in metres, by the face's dominant axis
        for f in bm.faces:
            n = f.normal
            ax = max(range(3), key=lambda i: abs(n[i]))
            for lp in f.loops:
                c = lp.vert.co
                if ax == 2:
                    u, w = c.x, c.y
                elif ax == 0:
                    u, w = c.y, c.z
                else:
                    u, w = c.x, c.z
                lp[self.uv].uv = (u, w)
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(self.name, me)
        scene.collection.objects.link(o)
        for m in self.slots:
            me.materials.append(mat(m))
        for p in me.polygons:
            p.use_smooth = False
        mod = o.modifiers.new("ws", "WEIGHTED_NORMAL") if False else None
        if smooth_angle:
            for p in me.polygons:
                p.use_smooth = True
            try:
                me.set_sharp_from_angle(angle=math.radians(smooth_angle))
            except Exception:
                pass
        return o


def arc(cx, cy, r, a0, a1, n):
    """Points on a circle, angles in degrees, Unreal axes (0 = +x, 90 = +y)."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def offset_path(path, d):
    """Offset an open polyline sideways by d (left of travel is +)."""
    out = []
    for i, p in enumerate(path):
        if i == 0:
            t = Vector((path[1][0] - p[0], path[1][1] - p[1]))
        elif i == len(path) - 1:
            t = Vector((p[0] - path[i - 1][0], p[1] - path[i - 1][1]))
        else:
            t1 = Vector((p[0] - path[i - 1][0], p[1] - path[i - 1][1])).normalized()
            t2 = Vector((path[i + 1][0] - p[0], path[i + 1][1] - p[1])).normalized()
            t = t1 + t2
        t.normalize()
        nrm = Vector((-t.y, t.x))
        k = 1.0
        if 0 < i < len(path) - 1:
            t1 = Vector((p[0] - path[i - 1][0], p[1] - path[i - 1][1])).normalized()
            k = 1.0 / max(0.3, nrm.dot(Vector((-t1.y, t1.x))))
        out.append((p[0] + nrm.x * d * k, p[1] + nrm.y * d * k))
    return out


def wall_along(M, path, thick, z0, z1, m):
    """A wall of thickness `thick` centred on an open polyline, closed at its ends."""
    a = offset_path(path, thick / 2)
    b = offset_path(path, -thick / 2)
    outline = a + list(reversed(b))
    for i in range(len(path) - 1):
        for side in (a, b):
            p, q = side[i], side[i + 1]
            M.quad([(p[0], p[1], z0), (q[0], q[1], z0), (q[0], q[1], z1), (p[0], p[1], z1)], m)
        for z, flip in ((z1, False), (z0, True)):
            M.quad([(a[i][0], a[i][1], z), (a[i + 1][0], a[i + 1][1], z), (b[i + 1][0], b[i + 1][1], z),
                    (b[i][0], b[i][1], z)], m, flip)
    for i in (0, len(path) - 1):
        M.quad([(a[i][0], a[i][1], z0), (b[i][0], b[i][1], z0), (b[i][0], b[i][1], z1), (a[i][0], a[i][1], z1)], m)
    return outline


def export(o, name):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=OUT + name + ".fbx", use_selection=True, apply_unit_scale=True,
                             mesh_smooth_type="FACE", use_tspace=True, add_leaf_bones=False, bake_anim=False)
    print(f"F89V2 {name}: {len(o.data.polygons)} faces, dims {tuple(round(d, 3) for d in o.dimensions)}, "
          f"slots {[m.name for m in o.data.materials]}")
    bpy.data.objects.remove(o)


# ----------------------------------------------------------------------------- floor 9 glass office pod
def f9_pod(w=3.35, d=4.20, h=2.70, r=0.55):
    """Back (facade side) on y = 0, front at y = d, centred on x. Door in the front, right of centre."""
    M = Mesh("f9_pod")
    path = [(-w / 2, 0.0), (-w / 2, d - r)]
    path += arc(-w / 2 + r, d - r, r, 180, 90, 10)[1:]
    path += [(w / 2 - r, d)]
    path += arc(w / 2 - r, d - r, r, 90, 0, 10)[1:]
    path += [(w / 2, 0.0)]
    # glass skin, 10 mm, between the rails
    wall_along(M, path, 0.010, 0.045, h - 0.06, "glass")
    # black rails: base channel 45 mm tall, head 60 mm, both 50 mm deep
    wall_along(M, path, 0.050, 0.0, 0.045, "frame")
    wall_along(M, path, 0.050, h - 0.06, h, "frame")
    # posts: at the back ends, at each arc's ends, and two on each straight side
    posts = [path[0], path[-1], (-w / 2, d - r), (w / 2, d - r), (-w / 2 + r, d), (w / 2 - r, d),
             (-w / 2, (d - r) * 0.5), (w / 2, (d - r) * 0.5)]
    for x, y in posts:
        M.box(x - 0.022, x + 0.022, y - 0.022, y + 0.022, 0.045, h - 0.06, "frame")
    # door: 0.95 m leaf right of centre, framed in 40 mm black, bar pull inside and out
    dx0, dx1 = w / 2 - r - 1.05, w / 2 - r - 0.10
    for x in (dx0, dx1):
        M.box(x - 0.02, x + 0.02, d - 0.025, d + 0.025, 0.045, 2.20, "frame")
    M.box(dx0 - 0.02, dx1 + 0.02, d - 0.025, d + 0.025, 2.16, 2.20, "frame")
    for s in (1, -1):
        y = d + s * 0.055
        M.box(dx0 + 0.07, dx0 + 0.095, y - 0.012, y + 0.012, 0.75, 1.95, "metal", bevel=0.006)
        for zz in (0.80, 1.90):
            M.box(dx0 + 0.075, dx0 + 0.09, min(d, y), max(d, y), zz - 0.008, zz + 0.008, "metal")
    return M.finish()


# ----------------------------------------------------------------------------- floor 8 arched room bay
def f8_arch_bay(w=3.00, h=3.45, pier=0.15, t=0.20, spring=2.05):
    """One bay of the arched front. Front face on y = 0, room behind (-y). Bay centred on x, piers at both edges."""
    M = Mesh("f8_arch_bay")
    ow = w - 2 * pier            # arch opening
    r = ow / 2
    top = spring + r
    # concrete: two half-piers and the infill above the arch
    M.box(-w / 2, -w / 2 + pier, -t, 0.0, 0.0, h, "concrete", bevel=0.004)
    M.box(w / 2 - pier, w / 2, -t, 0.0, 0.0, h, "concrete", bevel=0.004)
    arc_pts = arc(0.0, spring, r, 0, 180, 24)          # (x, z) on the arch line, right to left
    outline = [(-r, spring), (-r, h), (r, h), (r, spring)] + [(p[0], p[1]) for p in arc_pts[1:-1]]
    # infill above the arch: front and back faces as strips from each arch segment up to the head, plus the soffit
    for i in range(len(arc_pts) - 1):
        (xa, za), (xb, zb) = arc_pts[i], arc_pts[i + 1]
        M.quad([(xa, 0.0, za), (xb, 0.0, zb), (xb, 0.0, h), (xa, 0.0, h)], "concrete")
        M.quad([(xa, -t, za), (xa, -t, h), (xb, -t, h), (xb, -t, zb)], "concrete")
    M.quad([(-r, 0.0, h), (r, 0.0, h), (r, -t, h), (-r, -t, h)], "concrete")
    for i in range(len(arc_pts) - 1):
        (xa, za), (xb, zb) = arc_pts[i], arc_pts[i + 1]
        M.quad([(xa, 0.0, za), (xb, 0.0, zb), (xb, -t, zb), (xa, -t, za)], "concrete")
    # glass in the arch, set 60 mm back from the face
    gy = -0.06
    gl = [(-r, 0.0), (r, 0.0)] + [(p[0], p[1]) for p in arc_pts]
    bm = bmesh.new()
    for yy in (gy + 0.005, gy - 0.005):
        vs = [bm.verts.new((x, -yy, z)) for x, z in [(r, 0.0)] + arc_pts[1:] + [(-r, 0.0)]]
        f = bm.faces.new(vs)
        bmesh.ops.triangulate(bm, faces=[f], quad_method="BEAUTY", ngon_method="EAR_CLIP")
    M.merge(bm, "glass")
    # black frame tube, 60 x 80 mm, round the arch and down the jambs, on the glass line
    fw, fd = 0.06, 0.08
    line = [(r - fw / 2, 0.0)] + [(p[0] * (r - fw / 2) / r, spring + (p[1] - spring) * (r - fw / 2) / r) for p in arc_pts] + [(-r + fw / 2, 0.0)]
    line[1] = (r - fw / 2, spring)
    line[-2] = (-r + fw / 2, spring)
    for i in range(len(line) - 1):
        (xa, za), (xb, zb) = line[i], line[i + 1]
        tx, tz = xb - xa, zb - za
        ln = math.hypot(tx, tz) or 1.0
        nx, nz = -tz / ln * fw / 2, tx / ln * fw / 2
        quad_pts = [(xa + nx, za + nz), (xb + nx, zb + nz), (xb - nx, zb - nz), (xa - nx, za - nz)]
        for y0, y1 in ((gy - fd / 2, gy + fd / 2),):
            ring = [(p[0], y1, p[1]) for p in quad_pts] + [(p[0], y0, p[1]) for p in quad_pts]
            bm2 = bmesh.new()
            vs = [bm2.verts.new((p[0], -p[1], p[2])) for p in ring]
            bmesh.ops.convex_hull(bm2, input=vs)
            M.merge(bm2, "frame")
    # transom bar and the double door frame
    dw, dh = 1.40, 2.35
    M.box(-r, r, gy - fd / 2, gy + fd / 2, dh, dh + 0.06, "frame")
    for x in (-dw / 2, 0.0, dw / 2):
        M.box(x - 0.03, x + 0.03, gy - fd / 2, gy + fd / 2, 0.0, dh, "frame")
    M.box(-dw / 2, dw / 2, gy - fd / 2, gy + fd / 2, 0.0, 0.06, "frame")
    # side mullions between door and jamb
    for x in (-(dw / 2 + r) / 2, (dw / 2 + r) / 2):
        M.box(x - 0.02, x + 0.02, gy - 0.03, gy + 0.03, 0.0, spring, "frame")
    # bar pulls each side of the meeting stile
    for x in (-0.10, 0.10):
        for s in (1, -1):
            y = gy + s * 0.075
            M.box(x - 0.012, x + 0.012, y - 0.012, y + 0.012, 0.85, 1.85, "metal", bevel=0.005)
    return M.finish()


# ----------------------------------------------------------------------------- floor 8 lobby: moss wall
def f8_moss_wall(w=7.20, h=3.45, depth=0.30, r=2.20, spring=1.10):
    """White panel wall, front face on y = 0 facing -y (the lift). Half-round niche, moss 150 mm back."""
    M = Mesh("f8_moss_wall")
    arc_pts = arc(0.0, spring, r, 0, 180, 40)
    # front face round the half-round cut-out: the two side panels, then strips from the arch up to the top
    M.quad([(-w / 2, 0.0, 0.0), (-r, 0.0, 0.0), (-r, 0.0, h), (-w / 2, 0.0, h)], "panel", flip=True)
    M.quad([(r, 0.0, 0.0), (w / 2, 0.0, 0.0), (w / 2, 0.0, h), (r, 0.0, h)], "panel", flip=True)
    for i in range(len(arc_pts) - 1):
        (xa, za), (xb, zb) = arc_pts[i], arc_pts[i + 1]
        M.quad([(xa, 0.0, za), (xb, 0.0, zb), (xb, 0.0, h), (xa, 0.0, h)], "panel")
    # the part below the spring line, under the niche: a plinth face flush with the panel
    M.quad([(-r, 0.0, 0.0), (r, 0.0, 0.0), (r, 0.0, spring), (-r, 0.0, spring)], "panel", flip=True)
    # back and sides of the panel
    M.quad([(-w / 2, depth, 0.0), (-w / 2, depth, h), (w / 2, depth, h), (w / 2, depth, 0.0)], "panel", flip=True)
    for x in (-w / 2, w / 2):
        M.quad([(x, 0.0, 0.0), (x, depth, 0.0), (x, depth, h), (x, 0.0, h)], "panel", flip=(x > 0))
    M.quad([(-w / 2, 0.0, h), (w / 2, 0.0, h), (w / 2, depth, h), (-w / 2, depth, h)], "panel")
    # niche: reveal round the arch (150 mm deep, white) and the moss back
    back = 0.15
    for i in range(len(arc_pts) - 1):
        (xa, za), (xb, zb) = arc_pts[i], arc_pts[i + 1]
        M.quad([(xa, 0.0, za), (xa, back, za), (xb, back, zb), (xb, 0.0, zb)], "panel")
    M.quad([(-r, 0.0, spring), (r, 0.0, spring), (r, back, spring), (-r, back, spring)], "panel")
    bm = bmesh.new()
    vs = [bm.verts.new((x, -back, z)) for x, z in arc_pts]
    f = bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=[f], quad_method="BEAUTY", ngon_method="EAR_CLIP")
    M.merge(bm, "moss")
    return M.finish(smooth_angle=0)


# ----------------------------------------------------------------------------- curved counter, fluted front
def fluted_arc(M, cx, cy, r, a0, a1, z0, z1, m, pitch=0.08, fr=0.032):
    """Half-round vertical flutes standing on a circle of radius r (outward), from angle a0 to a1."""
    n = max(2, int(abs(math.radians(a1 - a0)) * r / pitch))
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + 0.5) / n)
        px, py = cx + r * math.cos(a), cy + r * math.sin(a)
        nx, ny = math.cos(a), math.sin(a)
        tx, ty = -ny, nx
        segs = 8
        prof = [(math.cos(math.pi * k / segs), math.sin(math.pi * k / segs)) for k in range(segs + 1)]
        ring = [(px + tx * c * fr + nx * s * fr, py + ty * c * fr + ny * s * fr) for c, s in prof]
        for k in range(segs):
            (ax_, ay_), (bx_, by_) = ring[k], ring[k + 1]
            M.quad([(ax_, ay_, z0), (bx_, by_, z0), (bx_, by_, z1), (ax_, ay_, z1)], m, flip=True)


def ring_solid(M, cx, cy, r0, r1, a0, a1, z0, z1, m, n=48):
    outer = arc(cx, cy, r1, a0, a1, n)
    inner = arc(cx, cy, r0, a1, a0, n)
    M.prism(outer + inner, z0, z1, m)


def f8_recp_counter(r=2.60, depth=0.65, a0=200.0, a1=340.0, h=1.05):
    """Counter on an arc round (0, 0), front (outer face) toward -y; the staff side is the inside."""
    M = Mesh("f8_recp_counter")
    ring_solid(M, 0.0, 0.0, r - depth, r - 0.02, a0, a1, 0.0, h - 0.04, "oak", n=64)
    fluted_arc(M, 0.0, 0.0, r - 0.02, a0, a1, 0.06, h - 0.05, "oak")
    ring_solid(M, 0.0, 0.0, r - depth - 0.02, r + 0.04, a0 - 0.8, a1 + 0.8, h - 0.04, h, "stone", n=64)
    ring_solid(M, 0.0, 0.0, r - 0.05, r + 0.02, a0, a1, 0.0, 0.06, "frame", n=64)       # dark plinth
    # staff desk inside, at 0.74 m
    ring_solid(M, 0.0, 0.0, r - depth - 0.35, r - depth, a0 + 4, a1 - 4, 0.70, 0.74, "stone", n=48)
    return M.finish()


def f8_tree_bench(r_out=1.15, r_in=0.72, h=0.46):
    M = Mesh("f8_tree_bench")
    ring_solid(M, 0.0, 0.0, r_in, r_out - 0.03, 0.0, 360.0, 0.05, h - 0.12, "oak", n=72)
    fluted_arc(M, 0.0, 0.0, r_out - 0.03, 0.0, 360.0, 0.06, h - 0.13, "oak", pitch=0.075, fr=0.028)
    ring_solid(M, 0.0, 0.0, r_in, r_out - 0.05, 0.0, 360.0, 0.0, 0.05, "frame", n=72)
    # seat cushion: rounded ring, 120 mm
    n, segs = 72, 6
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        for k in range(segs):
            t0, t1 = math.pi * k / segs, math.pi * (k + 1) / segs
            rc, rr = (r_in + r_out) / 2, (r_out - r_in) / 2
            def P(ang, t):
                rad = rc + rr * math.cos(t) * 1.0
                z = h - 0.06 + 0.06 * math.sin(t)
                return (rad * math.cos(ang), rad * math.sin(ang), z)
            M.quad([P(a, t0), P(b, t0), P(b, t1), P(a, t1)], "fabric", flip=True)
        M.quad([(r_out * math.cos(a), r_out * math.sin(a), h - 0.06), (r_in * math.cos(a), r_in * math.sin(a), h - 0.06),
                (r_in * math.cos(b), r_in * math.sin(b), h - 0.06), (r_out * math.cos(b), r_out * math.sin(b), h - 0.06)],
               "fabric", flip=True)
    disc = arc(0.0, 0.0, r_in, 0, 360, 48)[:-1]
    M.prism(disc, h - 0.16, h - 0.14, "soil")
    return M.finish(smooth_angle=50)


# ----------------------------------------------------------------------------- ceilings
def ceil_slats(L=4.0, W=1.2, sw=0.05, sd=0.12, pitch=0.12):
    """Slats run along x; the module hangs from z = 0 down to -sd - felt."""
    M = Mesh("ceil_slats")
    n = int(W / pitch)
    for i in range(n):
        y = -W / 2 + pitch * (i + 0.5)
        M.box(-L / 2, L / 2, y - sw / 2, y + sw / 2, -sd, 0.0, "oak", bevel=0.002)
    M.box(-L / 2, L / 2, -W / 2, W / 2, 0.0, 0.012, "felt")
    return M.finish(smooth_angle=0)


def ceil_slat_led(L=4.0):
    M = Mesh("ceil_slat_led")
    M.box(-L / 2, L / 2, -0.02, 0.02, -0.125, -0.115, "led")
    M.box(-L / 2, L / 2, -0.024, 0.024, -0.115, 0.0, "frame")
    return M.finish(smooth_angle=0)


def ceil_beams(name, W, D, pitch=1.2, bw=0.12, bd=0.30):
    """Beam grid over W (x) by D (y), centred, hanging from z = 0. Beams one way run under the other way."""
    M = Mesh(name)
    nx, ny = int(W / pitch), int(D / pitch)
    for i in range(nx + 1):
        x = -W / 2 + W * i / nx
        M.box(x - bw / 2, x + bw / 2, -D / 2, D / 2, -bd, 0.0, "oak", bevel=0.006)
    for j in range(ny + 1):
        y = -D / 2 + D * j / ny
        M.box(-W / 2, W / 2, y - bw / 2, y + bw / 2, -bd + 0.04, -0.04, "oak", bevel=0.006)
    return M.finish(smooth_angle=0)


# ----------------------------------------------------------------------------- planters, column, counter, rug
def planter_wood():
    M = Mesh("planter_wood")
    M.box(-0.70, 0.70, -0.20, 0.20, 0.0, 0.75, "oak", bevel=0.008)
    M.box(-0.66, 0.66, -0.16, 0.16, 0.70, 0.752, "soil")
    return M.finish(smooth_angle=0)


def planter_conc():
    M = Mesh("planter_conc")
    t = 0.05
    M.box(-1.0, 1.0, -0.30, -0.30 + t, 0.0, 0.55, "concrete", bevel=0.008)
    M.box(-1.0, 1.0, 0.30 - t, 0.30, 0.0, 0.55, "concrete", bevel=0.008)
    M.box(-1.0, -1.0 + t, -0.30, 0.30, 0.0, 0.55, "concrete", bevel=0.008)
    M.box(1.0 - t, 1.0, -0.30, 0.30, 0.0, 0.55, "concrete", bevel=0.008)
    M.box(-1.0 + t, 1.0 - t, -0.30 + t, 0.30 - t, 0.0, 0.50, "soil")
    return M.finish(smooth_angle=0)


def planter_conc_sq():
    M = Mesh("planter_conc_sq")
    t = 0.05
    M.box(-0.35, 0.35, -0.35, -0.35 + t, 0.0, 0.60, "concrete", bevel=0.008)
    M.box(-0.35, 0.35, 0.35 - t, 0.35, 0.0, 0.60, "concrete", bevel=0.008)
    M.box(-0.35, -0.35 + t, -0.35, 0.35, 0.0, 0.60, "concrete", bevel=0.008)
    M.box(0.35 - t, 0.35, -0.35, 0.35, 0.0, 0.60, "concrete", bevel=0.008)
    M.box(-0.35 + t, 0.35 - t, -0.35 + t, 0.35 - t, 0.0, 0.54, "soil")
    return M.finish(smooth_angle=0)


def column_conc(h=3.45):
    M = Mesh("column_conc")
    M.box(-0.30, 0.30, -0.30, 0.30, 0.0, h, "concrete", bevel=0.02)
    return M.finish(smooth_angle=0)


def coffee_counter(L=3.0, d=0.70, h=1.05):
    """Counter along x, front (customer side) toward -y."""
    M = Mesh("coffee_counter")
    M.box(-L / 2, L / 2, -d / 2 + 0.03, d / 2, 0.06, h - 0.04, "oak")
    n = int(L / 0.08)
    for i in range(n):
        x = -L / 2 + 0.08 * (i + 0.5)
        segs = 8
        ring = [(x + math.cos(math.pi * k / segs) * 0.032, -d / 2 + 0.03 - math.sin(math.pi * k / segs) * 0.032)
                for k in range(segs + 1)]
        for k in range(segs):
            (ax_, ay_), (bx_, by_) = ring[k], ring[k + 1]
            M.quad([(ax_, ay_, 0.07), (bx_, by_, 0.07), (bx_, by_, h - 0.05), (ax_, ay_, h - 0.05)], "oak")
    M.box(-L / 2 - 0.02, L / 2 + 0.02, -d / 2 - 0.03, d / 2 + 0.02, h - 0.04, h, "stone", bevel=0.004)
    M.box(-L / 2, L / 2, -d / 2 + 0.02, d / 2, 0.0, 0.06, "frame")
    return M.finish()


def rug_round(r=1.30, t=0.012):
    M = Mesh("rug_round")
    pts = arc(0.0, 0.0, r, 0, 360, 96)[:-1]
    M.prism(pts, 0.0, t, "rug")
    return M.finish(smooth_angle=60)


# ----------------------------------------------------------------------------- lathe pieces: lamps and stools
def lathe(M, prof, m, n=48, cx=0.0, cy=0.0):
    """Revolve a profile [(r, z), ...] (bottom to top) round the z axis."""
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        for k in range(len(prof) - 1):
            (r0, z0), (r1, z1) = prof[k], prof[k + 1]
            M.quad([(cx + r0 * math.cos(a), cy + r0 * math.sin(a), z0), (cx + r0 * math.cos(b), cy + r0 * math.sin(b), z0),
                    (cx + r1 * math.cos(b), cy + r1 * math.sin(b), z1), (cx + r1 * math.cos(a), cy + r1 * math.sin(a), z1)],
                   m, flip=True)


def globe_pendant(d=0.60, drop=1.20):
    """Paper lantern (Akari-style): a paper ball on a rib every 35 mm that puffs out between ribs, wire rings at
    top and bottom, a cord up to the ceiling (z = 0 at the ceiling; the ball hangs `drop` below it)."""
    M = Mesh("globe_pendant")
    R = d / 2
    zc = -drop - R
    ribs = int(d / 0.035)
    prof = []
    steps = ribs * 4
    for k in range(steps + 1):
        t = -math.pi / 2 + math.pi * k / steps                  # latitude
        puff = 1.0 + 0.012 * abs(math.sin(math.pi * k / 4))     # paper bulges between ribs
        r = max(0.04, R * math.cos(t) * puff)
        prof.append((r, zc + R * math.sin(t)))
    prof[0] = (0.07, prof[0][1] + 0.01)
    prof[-1] = (0.05, prof[-1][1] - 0.01)
    lathe(M, prof, "paper", n=40)
    lathe(M, [(0.07, prof[0][1] - 0.004), (0.075, prof[0][1] + 0.004)], "wire", n=24)
    lathe(M, [(0.05, prof[-1][1] - 0.004), (0.055, prof[-1][1] + 0.004)], "wire", n=24)
    M.box(-0.003, 0.003, -0.003, 0.003, prof[-1][1], 0.0, "wire")
    lathe(M, [(0.045, -0.02), (0.045, 0.0)], "wire", n=24)       # canopy
    return M.finish(smooth_angle=80)


def ring_light(R=0.60, drop=0.80):
    """Halo pendant: a 40 mm black ring with an opal LED strip underneath, on three wires."""
    M = Mesh("ring_light")
    z = -drop
    prof = [(R - 0.02, z), (R + 0.02, z), (R + 0.02, z + 0.035), (R - 0.02, z + 0.035), (R - 0.02, z)]
    lathe(M, prof, "frame", n=96)
    lathe(M, [(R - 0.016, z - 0.004), (R + 0.016, z - 0.004)], "led", n=96)
    lathe(M, [(R + 0.016, z - 0.004), (R + 0.016, z)], "led", n=96)
    lathe(M, [(R - 0.016, z), (R - 0.016, z - 0.004)], "led", n=96)
    for k in range(3):
        a = 2 * math.pi * k / 3
        x, y = R * math.cos(a), R * math.sin(a)
        M.box(x - 0.0015, x + 0.0015, y - 0.0015, y + 0.0015, z + 0.035, 0.0, "wire")
    lathe(M, [(0.05, -0.02), (0.05, 0.0)], "frame", n=24)
    return M.finish(smooth_angle=60)


def stool_hourglass(h=0.45):
    """Stone stool, waisted like the ones in Ryan's lobby picture."""
    M = Mesh("stool_hourglass")
    prof = [(0.0, 0.0), (0.16, 0.0), (0.165, 0.01)]
    for k in range(1, 12):
        t = k / 12
        prof.append((0.165 - 0.065 * math.sin(math.pi * t), h * t))
    prof += [(0.17, h - 0.01), (0.165, h), (0.0, h)]
    lathe(M, prof, "stone_white", n=48)
    return M.finish(smooth_angle=50)


def stool_drum(h=0.45, r=0.19):
    """White drum stool / side seat (the office picture)."""
    M = Mesh("stool_drum")
    prof = [(0.0, 0.0), (r - 0.015, 0.0), (r, 0.015), (r, h - 0.02), (r - 0.02, h), (0.0, h)]
    lathe(M, prof, "stone_white", n=56)
    return M.finish(smooth_angle=50)


for fn, name in ((globe_pendant, "globe_pendant"), (ring_light, "ring_light"),
                 (stool_hourglass, "stool_hourglass"), (stool_drum, "stool_drum")):
    export(fn(), name)

for fn, name in ((f9_pod, "f9_pod"), (f8_arch_bay, "f8_arch_bay"), (f8_moss_wall, "f8_moss_wall"),
                 (f8_recp_counter, "f8_recp_counter"), (f8_tree_bench, "f8_tree_bench"),
                 (ceil_slats, "ceil_slats"), (ceil_slat_led, "ceil_slat_led"),
                 (planter_wood, "planter_wood"), (planter_conc, "planter_conc"),
                 (planter_conc_sq, "planter_conc_sq"), (column_conc, "column_conc"),
                 (coffee_counter, "coffee_counter"), (rug_round, "rug_round")):
    export(fn(), name)
export(ceil_beams("ceil_beams_lobby", 8.4, 10.8), "ceil_beams_lobby")
print("F89V2 done")
