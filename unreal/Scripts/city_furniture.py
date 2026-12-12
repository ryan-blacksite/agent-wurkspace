"""city_furniture: street furniture on the grid sidewalks (job 27 of the office swarm), Dec 12 photoreal pass.

SWARM.md job 27, word for word:
"Benches, litter bins, bike racks with bikes, bus shelters with glass and a lit ad panel (invented ads), bollards,
planters, newspaper boxes, a few kiosks. **Where:** the 5 m sidewalks of the grid streets and the AXIS
(`city_plan.SIDEWALK`), in the gaps between the lamps and trees `trafx_` already placed; keep a 2 m walking lane clear
along the building side. Not on the Paseo promenade (job 19) and not on corners (job 32 owns the crossing corners)."

Ryan's bar for the Dec 12 pass: photoreal, in his whites, greys, black metal and glass; nothing that reads as a block,
no people, no real brands (our own Wurkit logo is the one real mark), no browns.

What it builds (label prefix furnx_, folder City/Furniture, new assets only in /Game/City/Furniture):
- Every piece is made of real meshes this script builds once in /Game/City/Furniture (SM_Furn_*): chamfered panels
  and slats, turned (lathed) bodies, bent steel tubes and tori. No engine cubes, cylinders or spheres.
  - Benches: graphite composite slats (seat and raked back) on bent black steel frames with armrests and foot plates.
  - Litter bins: a brushed stainless drum on a recessed black foot, a black lid with a dark throat.
  - Bollards, in rows of three: brushed stainless with a domed head, a reflective band and a black base flange.
  - Bike racks: two brushed steel Sheffield stands with foot flanges, and one or two bikes locked to them (tyres,
    rims, spokes, a tube frame with stays and fork, saddle, bars, cranks and pedals) in white, black, graphite or
    silver.
  - Planters: a turned precast planter (concrete from street_life) with a recessed top, a charcoal stone
    top-dressing below the lip, clipped shrubs and a few white flowering clumps (street_life's leaf clusters and leaf
    materials).
  - Newspaper boxes: pairs of chamfered dispensers (white and graphite) on steel legs with a glazed front.
  - Kiosks (a few): a glazed news-and-coffee kiosk on a plinth, white panels, a steel counter, lit shelves behind the
    glass, a white roof with a warm LED line under its edge, and an invented name on the fascia.
  - Bus shelters (avenues): black steel posts, clear glass back and end panels, a white roof with an LED line under
    its front edge, a slatted bench, a route flag on its own post, and a double-sided lit ad panel: an invented city
    ad on one face, the Wurkit logo on the other.
- Where: both 5 m sidewalks of every grid street (the 4 avenues and the 6 cross streets incl. the AXIS), 15 m clear of
  every junction (job 32 owns the crossing corners and the zebras), 60 m clear of the tram stations
  (district_plan.TRAM_STATIONS), and never on the Paseo. Small pieces stand 2.0-3.3 m out from the building line,
  kiosks reach 4.1 m and shelters 4.5 m, so the 2 m walking lane along the buildings stays clear, and every piece
  keeps at least 1.2 m along the sidewalk from trafx_'s lamp poles and tree trunks (the kerb line at 4.4-4.5 m).
- Bus shelters sit beside where city_vehicles pulls its buses in (mid-block, every other block on each side of every
  avenue), moved 6.25 m along to the bus's front door, which puts them half way between trafx_'s mid-block lamp and
  the next tree.
- Checks every spot with city_clear.Clearance before it builds and claims it after; stands every piece on
  clear.ground. Additions only: at the start it destroys only its own furnx_ actors and never saves.
- Everything is instanced: one actor per part (one mesh and one material) across the whole city. Kiosk names and
  shelter ad words are TextRender actors.
- Collision, as city_crossings does it: benches, racks, planters, bike frames and tyres and the solid panels (kiosk
  and newsbox bodies, roofs, the shelter's roof, beam, bench and ad wall) collide with their own triangles; bollards,
  bins and posts get a simple upright 10-sided shape. Glass, leaves, lit parts and small trim are visual only. Old
  collision is removed first, so a rerun never stacks a second shape.

Run in the live editor (PC session only, after Bridget's batch):
    py "Scripts/city_furniture.py"
Log: city_furniture.txt next to this script.
"""
import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_plan as CP  # noqa: E402
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "furnx_"
FOLDER = "City/Furniture"
ASSETS = "/Game/City/Furniture"
LIFE = "/Game/City/StreetLife"
PLANE = "/Engine/BasicShapes/Plane"          # only for the logo image card
LOGO_MAT = "/Game/Branding/M_Logo_Wurkit"    # our own logo: the only real mark
LOGO_ASPECT = 636.0 / 1041.0                 # unreal/SourceArt/Branding/wurkit_lockup_dark.png, height / width
FLIP = True                                  # triangle winding of the generated meshes (street_life's, PC-tested)

PAD = 1500.0          # keep 15 m clear of every junction rectangle (job 32 owns the corners and the zebras)
TRAM_KEEP = 6000.0    # keep 60 m clear of every tram station centre (platform, stairs, lifts, bus panels)
LANE = 275.0          # centre of the furniture band from the building line (the 2 m walking lane ends at 200)
LINE_GAP = 120.0      # clear along the sidewalk between a piece and trafx_'s lamp poles and tree trunks (its 76 cm
                      # lamp bases are 23 cm tall, so Clearance counts them as ground: the gap still clears them)
SHELTER_OFF = 362.0   # shelter centre from the building line: its roof edge 52 cm short of the kerb
SHELTER_SHIFT = 625.0  # shelters move this far from mid-block towards the bus's front door (between lamp and tree)
KIOSK_OFF = 305.0     # kiosk centre: its back 2.0 m from the building line, its counter 4.1 m
KIOSK_MAX = 12        # "a few kiosks"
KIOSK_SPACING = 20000.0   # and none within 200 m of another
STEP = 1500.0         # mean spacing of the furniture groups along a sidewalk
SEED = 2727
STREET_RISE = 150.0   # highest ground above street level (CP.G) a piece may stand on, cm

# footprint per kind in its local frame: half depth across the sidewalk hx, half length along it hy, height
FOOT = {"bench": (38.0, 98.0, 92.0), "bin": (26.0, 26.0, 94.0), "rack": (32.0, 165.0, 104.0),
        "bollard": (15.0, 155.0, 92.0), "planter": (66.0, 66.0, 125.0), "newsbox": (32.0, 52.0, 112.0),
        "kiosk": (105.0, 124.0, 244.0), "shelter": (86.0, 256.0, 282.0)}
CYCLE = [("bench", 3), ("bin", 3), ("rack", 2), ("bollard", 3), ("planter", 2), ("newsbox", 1)]

L = []
placed = {}
TQ = []               # queued TextRender actors: (label, text, x, y, z, yaw, size, color)


def log(msg):
    L.append(str(msg))
    print(str(msg))


def ground_at(clear, x, y):
    """Top z under (x, y), from city_clear's downward trace (it ignores this job's own prefix)."""
    z = clear.ground(x, y)
    # west of x ~-43000 the coast terrain can cover the grid's edge, up to 24 m above the street: street pieces
    # belong at street level, so no ground up there
    if z is not None and z > CP.G + STREET_RISE:
        return None
    return z


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def to_world(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


# ------------------------------------------------------------------ mesh data (right-handed, outward normals)
def _vsub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _norm(a):
    ln = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]) or 1.0
    return (a[0] / ln, a[1] / ln, a[2] / ln)


class Part:
    """One closed surface: verts, uvs (world-scaled, 1 tile per metre), triangles."""

    def __init__(self):
        self.v, self.uv, self.t = [], [], []

    def outward(self):
        """Turn every triangle round if the closed surface's signed volume is negative, so all normals face out."""
        vol = 0.0
        for a, b, c in self.t:
            pa, pb, pc = self.v[a], self.v[b], self.v[c]
            vol += (pa[0] * (pb[1] * pc[2] - pb[2] * pc[1]) - pa[1] * (pb[0] * pc[2] - pb[2] * pc[0])
                    + pa[2] * (pb[0] * pc[1] - pb[1] * pc[0]))
        if vol < 0.0:
            self.t = [(a, c, b) for a, b, c in self.t]
        return self



def cb_part(sx, sy, sz, e, cx=0.0, cy=0.0, cz=0.0):
    """A box sx x sy x sz centred on (cx, cy, cz), every edge chamfered by e (street_life's chamfer box): hard edges
    that catch a thin line of light."""
    p = Part()
    a, b, c = sx / 2.0, sy / 2.0, sz / 2.0
    A, B, C = a - e, b - e, c - e

    def poly(ps):
        i = len(p.v)
        n = _norm(_cross(_vsub(ps[1], ps[0]), _vsub(ps[2], ps[0])))
        for q in ps:
            p.v.append((q[0] + cx, q[1] + cy, q[2] + cz))
            ax = max(range(3), key=lambda k: abs(n[k]))
            u, w = [q[k] for k in range(3) if k != ax]
            p.uv.append((u / 100.0, w / 100.0))
        for k in range(1, len(ps) - 1):
            p.t.append((i, i + k, i + k + 1))

    for s in (-1.0, 1.0):
        poly([(s * a, -B, -C), (s * a, B, -C), (s * a, B, C), (s * a, -B, C)])
        poly([(-A, s * b, -C), (A, s * b, -C), (A, s * b, C), (-A, s * b, C)])
        poly([(-A, -B, s * c), (A, -B, s * c), (A, B, s * c), (-A, B, s * c)])
    for s1 in (-1.0, 1.0):
        for s2 in (-1.0, 1.0):
            poly([(s1 * a, s2 * B, -C), (s1 * A, s2 * b, -C), (s1 * A, s2 * b, C), (s1 * a, s2 * B, C)])
            poly([(s1 * a, -B, s2 * C), (s1 * A, -B, s2 * c), (s1 * A, B, s2 * c), (s1 * a, B, s2 * C)])
            poly([(-A, s1 * b, s2 * C), (-A, s1 * B, s2 * c), (A, s1 * B, s2 * c), (A, s1 * b, s2 * C)])
    for s1 in (-1.0, 1.0):
        for s2 in (-1.0, 1.0):
            for s3 in (-1.0, 1.0):
                poly([(s1 * a, s2 * B, s3 * C), (s1 * A, s2 * b, s3 * C), (s1 * A, s2 * B, s3 * c)])
    return _fix_each_face(p, (cx, cy, cz))


def _fix_each_face(p, centre):
    """Chamfer-box faces are built in mixed order: turn each triangle to face away from the (convex) box centre."""
    t2 = []
    for a, b, c in p.t:
        pa, pb, pc = p.v[a], p.v[b], p.v[c]
        n = _cross(_vsub(pb, pa), _vsub(pc, pa))
        m = ((pa[0] + pb[0] + pc[0]) / 3.0 - centre[0], (pa[1] + pb[1] + pc[1]) / 3.0 - centre[1],
             (pa[2] + pb[2] + pc[2]) / 3.0 - centre[2])
        t2.append((a, b, c) if n[0] * m[0] + n[1] * m[1] + n[2] * m[2] >= 0.0 else (a, c, b))
    p.t = t2
    return p


def lathe_part(rings, sides=24, cx=0.0, cy=0.0, cz=0.0):
    """A turned body round the z axis through (cx, cy): rings [(z, r)] bottom to top (r > 0), flat caps at both
    ends. The profile may turn back in and down (a throat, a hollow lip); the winding stays consistent."""
    p = Part()
    s_acc = [0.0]
    for i in range(1, len(rings)):
        s_acc.append(s_acc[-1] + math.hypot(rings[i][0] - rings[i - 1][0], rings[i][1] - rings[i - 1][1]))
    for i, (z, r) in enumerate(rings):
        for j in range(sides + 1):
            a = 2.0 * math.pi * (j % sides) / sides
            p.v.append((cx + r * math.cos(a), cy + r * math.sin(a), cz + z))
            p.uv.append((j / float(sides) * 2.0 * math.pi * r / 100.0, s_acc[i] / 100.0))
    w = sides + 1
    for i in range(len(rings) - 1):
        for j in range(sides):
            a, b = i * w + j, i * w + j + 1
            p.t.append((a, b, b + w))
            p.t.append((a, b + w, a + w))
    for end, (z, r) in ((0, rings[0]), (1, rings[-1])):
        c = len(p.v)
        p.v.append((cx, cy, cz + z))
        p.uv.append((0.0, 0.0))
        ring0 = 0 if end == 0 else (len(rings) - 1) * w
        for j in range(sides):
            a, b = ring0 + j, ring0 + j + 1
            p.t.append((c, b, a) if end == 0 else (c, a, b))
    return p.outward()


def tube_part(pts, r, sides=12):
    """A round tube of radius r along the polyline pts (bend it by passing many points), capped at both ends.
    Frames are carried along by parallel transport, so the tube never twists."""
    p = Part()
    n = len(pts)
    tans = []
    for i in range(n):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, n - 1)]
        tans.append(_norm(_vsub(b, a)))
    up = (0.0, 0.0, 1.0) if abs(tans[0][2]) < 0.9 else (1.0, 0.0, 0.0)
    nrm = _norm(_cross(up, tans[0]))
    s_acc = 0.0
    for i in range(n):
        t = tans[i]
        if i > 0:
            s_acc += math.dist(pts[i], pts[i - 1])
            d = nrm[0] * t[0] + nrm[1] * t[1] + nrm[2] * t[2]      # take out the component along the new tangent
            nrm = _norm((nrm[0] - d * t[0], nrm[1] - d * t[1], nrm[2] - d * t[2]))
        bi = _cross(t, nrm)
        for j in range(sides + 1):
            a = 2.0 * math.pi * (j % sides) / sides
            ca, sa = math.cos(a), math.sin(a)
            p.v.append((pts[i][0] + r * (ca * nrm[0] + sa * bi[0]), pts[i][1] + r * (ca * nrm[1] + sa * bi[1]),
                        pts[i][2] + r * (ca * nrm[2] + sa * bi[2])))
            p.uv.append((j / float(sides) * 2.0 * math.pi * r / 100.0, s_acc / 100.0))
    w = sides + 1
    for i in range(n - 1):
        for j in range(sides):
            a, b = i * w + j, i * w + j + 1
            p.t.append((a, b, b + w))
            p.t.append((a, b + w, a + w))
    for end in (0, 1):
        c = len(p.v)
        p.v.append(pts[0] if end == 0 else pts[-1])
        p.uv.append((0.0, 0.0))
        ring0 = 0 if end == 0 else (n - 1) * w
        for j in range(sides):
            a, b = ring0 + j, ring0 + j + 1
            p.t.append((c, b, a) if end == 0 else (c, a, b))
    return p.outward()


def torus_part(R, r, n=40, m=10, cy=0.0, cz=0.0):
    """A torus in the y-z plane (a wheel seen from the side, axle along x), centred on (0, cy, cz)."""
    p = Part()
    for i in range(n + 1):
        u = 2.0 * math.pi * (i % n) / n
        for j in range(m + 1):
            v = 2.0 * math.pi * (j % m) / m
            rr = R + r * math.cos(v)
            p.v.append((r * math.sin(v), cy + rr * math.cos(u), cz + rr * math.sin(u)))
            p.uv.append((i / float(n) * 2.0 * math.pi * R / 100.0, j / float(m) * 2.0 * math.pi * r / 100.0))
    w = m + 1
    for i in range(n):
        for j in range(m):
            a, b = i * w + j, i * w + j + 1
            p.t.append((a, b, b + w))
            p.t.append((a, b + w, a + w))
    return p.outward()


def ellipsoid_part(rx, ry, rz, cx=0.0, cy=0.0, cz=0.0, n=16, m=10, flat_bottom=0.0):
    """An ellipsoid; flat_bottom (0..1) squashes the lower half to that fraction (a saddle's flat underside)."""
    p = Part()
    for i in range(m + 1):
        th = math.pi * i / m - math.pi / 2.0
        for j in range(n + 1):
            ph = 2.0 * math.pi * (j % n) / n
            z = rz * math.sin(th)
            if z < 0.0 and flat_bottom:
                z *= flat_bottom
            p.v.append((cx + rx * math.cos(th) * math.cos(ph), cy + ry * math.cos(th) * math.sin(ph), cz + z))
            p.uv.append((j / float(n), i / float(m)))
    w = n + 1
    for i in range(m):
        for j in range(n):
            a, b = i * w + j, i * w + j + 1
            if i > 0:
                p.t.append((a, b, b + w))
            if i < m - 1:
                p.t.append((a, b + w, a + w))
    return p.outward()


def arc_pts(c, r, a0, a1, plane="yz", steps=8):
    """Points on a circular arc of radius r round c, from angle a0 to a1 (degrees), in the given plane."""
    out = []
    for k in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * k / steps)
        u, w = r * math.cos(a), r * math.sin(a)
        if plane == "yz":
            out.append((c[0], c[1] + u, c[2] + w))
        else:
            out.append((c[0] + u, c[1], c[2] + w))
    return out


# ------------------------------------------------------------------ mesh assets
MESH = {}


def build_mesh(name, parts, collision=None):
    """The static mesh asset ASSETS/name from closed parts (street_life's recipe): one section, one material slot.
    collision (city_crossings' kinds): None (visual only: glass, trim, leaves, lit parts), "complex" (collides with
    its own triangles: benches, panels, planters, racks) or "upright" (a simple 10-sided k-DOP round the vertical
    axis: bollards, bins, posts)."""
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError(f"could not create mesh {path}")
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    nv = sum(len(q.v) for q in parts)
    d.reserve_new_vertices(nv)
    d.reserve_new_vertex_instances(nv)
    d.reserve_new_triangles(sum(len(q.t) for q in parts))
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    ntri = 0
    for q in parts:
        vi = []
        for (x, y, z), (u, v) in zip(q.v, q.uv):
            vid = d.create_vertex()
            d.set_vertex_position(vid, unreal.Vector(x, y, z))
            ins = d.create_vertex_instance(vid)
            d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
            vi.append(ins)
        for a, b, c in q.t:
            d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
            ntri += 1
    sm.build_from_static_mesh_descriptions([d], False, False)
    # one material slot (a stand-in: the components carry the real material as an override), or Map Check warns
    # 'More overridden materials' on every actor using the mesh
    for _ in range(max(sm.get_num_sections(0), 1) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    if collision:
        set_collision(sm, name, collision)
    MESH_INFO[name] = ntri
    COLLISION[collision or "none"] = COLLISION.get(collision or "none", 0) + 1
    return sm


MESH_INFO = {}
COLLISION = {}


def set_collision(sm, name, kind):
    """Collision for a generated mesh, as city_crossings does it (best effort, logged when the editor refuses it)."""
    try:
        sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        sub.remove_collisions(sm)          # a rerun would stack a second k-DOP on the first
        if kind == "upright":
            sub.add_simple_collisions(sm, unreal.ScriptingCollisionShapeType.NDOP10_Z)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: simple collision not set ({e})")
    try:
        bs = sm.get_editor_property("body_setup")
        flag = unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE if kind == "complex" else \
            unreal.CollisionTraceFlag.CTF_USE_DEFAULT
        if bs is not None:
            bs.set_editor_property("collision_trace_flag", flag)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: collision trace flag not set ({e})")


# collision of the chamfered panels by part name (anything not listed is visual only: glass, trim, lit parts)
PANEL_COLLISION = {"bench_slat": "complex", "bench_back": "complex", "news_body": "complex", "news_top": "complex",
                   "kiosk_plinth": "complex", "kiosk_body": "complex", "kiosk_counter": "complex",
                   "kiosk_roof": "complex", "kiosk_post": "upright", "shelter_post": "upright",
                   "shelter_roof": "complex", "shelter_beam": "complex", "shelter_slat": "complex",
                   "shelter_adframe": "complex", "shelter_signpost": "upright"}


def cbm(sx, sy, sz, e, collision=None):
    """(key, mesh) of a chamfered box at its real size, built once per size and collision kind (a solid panel and a
    visual-only one of the same size are two meshes, so glass never collides)."""
    key = "cb_%d_%d_%d_%d" % tuple(int(round(v * 10)) for v in (sx, sy, sz, e))
    key += {"complex": "_c", "upright": "_u"}.get(collision, "")
    if key not in MESH:
        MESH[key] = build_mesh("SM_Furn_" + key, [cb_part(sx, sy, sz, e)], collision)
    return key, MESH[key]


BACK0, BACK1 = (-18.5, 0.0, 36.5), (-31.5, 0.0, 84.0)   # the raked back post, bottom and top (x, y, z)


def rail_z(lx):
    """Centre height of the bench's seat rail at local x (front 38.5, back 36.8)."""
    return 36.8 + (lx + 17.0) * (1.7 / 33.0)


def bench_frame_parts(arm):
    """One bench end frame in the x-z plane (x toward the road): front leg, seat rail, rear leg, raked back post,
    and on the end frames an armrest; foot plates under the legs. Black steel flat-bar read as 2.2 cm tube."""
    r = 2.2
    # front leg, seat rail (3 degrees down to the back), back leg; the legs stand 1 cm into their foot plates
    leg = [(23.0, 0.0, 1.0), (22.5, 0.0, 32.0)] + arc_pts((16.0, 0.0, 32.0), 6.5, 0.0, 90.0, "xz", 5)[1:] + \
          [(-17.0, 0.0, 36.8)] + arc_pts((-17.0, 0.0, 30.3), 6.5, 90.0, 160.0, "xz", 4)[1:] + [(-25.5, 0.0, 1.0)]
    back = [BACK0, BACK1]
    parts = [tube_part(leg, r, 10), tube_part(back, r, 10),
             cb_part(12.0, 6.0, 1.6, 0.4, 23.2, 0.0, 0.8), cb_part(12.0, 6.0, 1.6, 0.4, -25.5, 0.0, 0.8)]
    if arm:
        parts.append(tube_part([(17.0, 0.0, 39.0), (18.0, 0.0, 56.0)] +
                               arc_pts((12.0, 0.0, 56.0), 6.0, 0.0, 90.0, "xz", 5)[1:] +
                               [(-20.0, 0.0, 62.0), (-26.0, 0.0, 61.5)], 1.8, 10))
    return parts


def make_meshes():
    """Every furniture mesh, built once (SM_Furn_*)."""
    b = build_mesh
    MESH["bench_end"] = b("SM_Furn_BenchEnd", bench_frame_parts(True), "complex")
    MESH["bench_mid"] = b("SM_Furn_BenchMid", bench_frame_parts(False), "complex")
    MESH["bin_body"] = b("SM_Furn_BinBody", [lathe_part([(2.4, 21.0), (3.2, 22.4), (77.0, 23.4), (78.0, 24.0),
                                                       (79.2, 24.0), (79.6, 23.2)], 32)], "upright")
    MESH["bin_foot"] = b("SM_Furn_BinFoot", [lathe_part([(0.0, 18.5), (2.6, 18.5), (3.0, 18.0)], 24)])
    MESH["bin_lid"] = b("SM_Furn_BinLid", [lathe_part([(79.4, 24.7), (82.5, 24.7), (86.0, 23.0), (89.0, 20.5),
                                                     (90.0, 17.0), (89.6, 13.5), (84.0, 13.0), (80.6, 12.5)], 32)])
    MESH["bollard"] = b("SM_Furn_Bollard", [lathe_part([(1.6, 10.2), (80.0, 10.2), (84.0, 9.9), (87.5, 8.2),
                                                       (90.0, 5.5), (91.2, 2.0)], 28)], "upright")
    MESH["bollard_band"] = b("SM_Furn_BollardBand", [lathe_part([(69.0, 10.45), (69.3, 10.6), (73.7, 10.6),
                                                                (74.0, 10.45)], 28)])
    MESH["bollard_base"] = b("SM_Furn_BollardBase", [lathe_part([(0.0, 14.5), (1.2, 14.5), (2.2, 12.6)], 28)])
    # a Sheffield stand: the U in the y-z plane, 70 cm long, 82 cm tall, 48 mm tube, foot flanges
    u = [(0.0, -35.0, 1.0), (0.0, -35.0, 68.0)] + arc_pts((0.0, -21.0, 68.0), 14.0, 180.0, 90.0, "yz", 6)[1:] + \
        [(0.0, 21.0, 82.0)] + arc_pts((0.0, 21.0, 68.0), 14.0, 90.0, 0.0, "yz", 6)[1:] + [(0.0, 35.0, 1.0)]
    MESH["stand"] = b("SM_Furn_Sheffield", [tube_part(u, 2.4, 14)], "complex")
    MESH["stand_foot"] = b("SM_Furn_SheffieldFoot", [lathe_part([(0.0, 6.0), (0.9, 6.0), (1.6, 4.2)], 16)])
    # a bike, length along y, wheels in the y-z plane at x 0: wheelbase 104 cm, 68 cm wheels
    rear, front = (0.0, -42.0, 34.3), (0.0, 62.0, 34.3)       # tyres just touch the ground
    MESH["tyre"] = b("SM_Furn_BikeTyre", [torus_part(32.6, 1.7, 48, 10, rear[1], rear[2]),
                                         torus_part(32.6, 1.7, 48, 10, front[1], front[2])], "complex")
    wheel = []
    for c in (rear, front):
        wheel.append(torus_part(30.4, 0.9, 48, 8, c[1], c[2]))
        hub = lathe_part([(-5.0, 2.0), (5.0, 2.0)], 12)
        hub.v = [(z, c[1] + x, c[2] + y) for x, y, z in hub.v]           # turn the hub to lie along x
        wheel.append(hub.outward())
        for k in range(18):
            a = 2.0 * math.pi * k / 18.0
            side = 3.5 if k % 2 == 0 else -3.5
            wheel.append(tube_part([(side, c[1] + 1.8 * math.cos(a), c[2] + 1.8 * math.sin(a)),
                                    (0.0, c[1] + 29.8 * math.cos(a + 0.12), c[2] + 29.8 * math.sin(a + 0.12))],
                                   0.12, 4))
    MESH["wheel"] = b("SM_Furn_BikeWheel", wheel)
    bb, st, ht, hb = (0.0, 0.0, 28.0), (0.0, -14.0, 82.0), (0.0, 47.0, 80.0), (0.0, 51.0, 64.0)
    frame = [tube_part([bb, st], 1.6, 10), tube_part([(0.0, -12.5, 78.0), ht], 1.5, 10),
             tube_part([bb, hb], 1.8, 10), tube_part([(0.0, 46.4, 84.0), (0.0, 51.6, 61.0)], 1.9, 12)]
    for sx in (-5.5, 5.5):
        frame.append(tube_part([(sx * 0.4, 0.0, 28.0), (sx, -41.0, 34.0)], 0.95, 8))
        frame.append(tube_part([(sx * 0.3, -13.0, 77.0), (sx, -41.0, 35.0)], 0.85, 8))
        frame.append(tube_part([(sx * 0.4, 51.4, 62.0), (sx, 58.0, 45.0), (sx, 61.5, 34.0)], 1.1, 8))
    MESH["bike_frame"] = b("SM_Furn_BikeFrame", frame, "complex")
    parts = [tube_part([(0.0, -14.4, 82.0), (0.0, -16.8, 93.0)], 1.35, 10),                  # seat post
             ellipsoid_part(7.5, 14.0, 3.2, 0.0, -18.0, 95.5, 16, 10, 0.55),                # saddle
             tube_part([(0.0, 46.2, 85.0), (0.0, 51.0, 92.0)], 1.3, 10)]                    # stem
    bar = [(-22.0, 49.0, 92.0)] + [(x, 51.5, 92.5) for x in (-15.0, 0.0, 15.0)] + [(22.0, 49.0, 92.0)]
    parts.append(tube_part(bar, 1.2, 10))
    for sx in (-1.0, 1.0):
        parts.append(tube_part([(sx * 22.0, 49.0, 92.0), (sx * 22.4, 45.0, 92.0)], 1.6, 10))    # grips
    ring = lathe_part([(-0.35, 10.5), (0.35, 10.5)], 32)
    ring.v = [(z + 5.2, x, 28.0 + y) for x, y, z in ring.v]                                      # chainring
    parts.append(ring.outward())
    for sx, dy, dz in ((6.5, 0.0, -16.5), (-6.5, 0.0, 16.5)):
        parts.append(tube_part([(sx * 0.8, 0.0, 28.0), (sx, dy, 28.0 + dz)], 1.0, 8))           # cranks
        parts.append(cb_part(9.0, 4.0, 1.8, 0.5, sx + (4.5 if sx > 0 else -4.5), dy, 28.0 + dz))   # pedals
    parts.append(tube_part([(-2.0, -6.0, 27.0), (-6.0, -12.0, 14.0), (-9.5, -17.0, 1.0)], 0.9, 8))   # kickstand
    parts.append(cb_part(3.0, 4.0, 1.0, 0.3, -9.6, -17.2, 0.5))                                     # its foot
    MESH["bike_parts"] = b("SM_Furn_BikeParts", parts)
    # a hollow turned precast planter, 1.28 m across: soil sits 9 cm below the lip
    MESH["planter"] = b("SM_Furn_Planter", [lathe_part([(0.0, 60.0), (1.5, 61.5), (50.0, 63.0), (54.5, 64.0),
                                                       (56.0, 63.0), (56.0, 57.5), (54.5, 56.8), (46.5, 56.0)],
                                                      48)], "complex")
    MESH["soil"] = b("SM_Furn_PlanterSoil", [lathe_part([(44.0, 55.6), (47.0, 55.9), (47.5, 55.6)], 40)])


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None, opacity=None):
    """Makes (or rebuilds) ASSETS/<name>; emit is an emissive multiplier, opacity makes it translucent."""
    path = f"{ASSETS}/{name}"
    # check first: load_asset on a missing path logs "Failed to find object" on every first run
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    if opacity is not None:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        m.set_editor_property("two_sided", True)
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    if opacity is not None:
        o = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 450)
        o.set_editor_property("r", float(opacity))
        mel.connect_material_property(o, "", MP.MP_OPACITY)
    mel.recompile_material(m)
    return m


def reuse(path, fallback, what):
    """An asset already on main, or the fallback when it is missing (logged)."""
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        a = unreal.load_asset(path)
        if a is not None:
            return a
    log(f"  note: {path} is missing: {what}")
    return fallback() if fallback else None


def build_materials():
    M = {
        "steel": make_mat("M_Furn_Metal", (0.60, 0.61, 0.62), 0.26, 1.0),             # brushed stainless
        "dark": make_mat("M_Furn_DarkMetal", (0.05, 0.052, 0.055), 0.48, 0.25),       # graphite powder coat
        "black": make_mat("M_Furn_Black", (0.012, 0.012, 0.014), 0.45, 0.2),           # black powder coat
        "white": make_mat("M_Furn_White", (0.80, 0.80, 0.79), 0.42, 0.0),              # white powder coat
        "slat": make_mat("M_Furn_Bench", (0.30, 0.31, 0.32), 0.62, 0.0),               # graphite composite slats
        "glass": make_mat("M_Furn_Glass", (0.82, 0.88, 0.90), 0.04, 0.0, opacity=0.16),
        "rubber": make_mat("M_Furn_Rubber", (0.018, 0.018, 0.019), 0.88, 0.0),
        "silver": make_mat("M_Furn_Silver", (0.50, 0.51, 0.53), 0.34, 0.9),            # bike frame paint
        "reflect": make_mat("M_Furn_Reflect", (0.86, 0.86, 0.84), 0.30, 0.0, emit=0.35),
        "led": make_mat("M_Furn_LED", (1.0, 0.93, 0.80), 0.4, 0.0, emit=8.0),
        "shelf": make_mat("M_Furn_ShelfGlow", (0.98, 0.93, 0.84), 0.5, 0.0, emit=1.6),
        "ad": make_mat("M_Furn_Ad", (0.95, 0.95, 0.93), 0.40, 0.0, emit=2.2),          # white backlit poster
        "ad_navy": make_mat("M_Furn_AdNavy", (0.03, 0.06, 0.16), 0.40, 0.0, emit=2.5),
        "ad_teal": make_mat("M_Furn_AdTeal", (0.02, 0.17, 0.19), 0.40, 0.0, emit=2.5),
        "ad_ink": make_mat("M_Furn_AdInk", (0.02, 0.02, 0.03), 0.40, 0.0, emit=1.0),
        "paper": make_mat("M_Furn_Paper", (0.74, 0.74, 0.72), 0.80, 0.0),
        "goods_a": make_mat("M_Furn_GoodsA", (0.70, 0.71, 0.72), 0.6, 0.0),
        "goods_b": make_mat("M_Furn_GoodsB", (0.10, 0.18, 0.30), 0.6, 0.0),
        "goods_c": make_mat("M_Furn_GoodsC", (0.55, 0.62, 0.58), 0.6, 0.0),
    }
    M["concrete"] = reuse(f"{LIFE}/M_Lifex_PlanterConcrete",
                          lambda: make_mat("M_Furn_Concrete", (0.60, 0.60, 0.59), 0.85, 0.0),
                          "planters use a plain concrete")
    M["soil"] = make_mat("M_Furn_Soil", (0.026, 0.026, 0.028), 0.92, 0.0)    # charcoal stone chips (no browns)
    M["leaf_a"] = reuse(f"{LIFE}/MI_Lifex_Leaf_shrub_a", None, "no shrubs in the planters")
    M["leaf_c"] = reuse(f"{LIFE}/MI_Lifex_Leaf_shrub_c", None, "no second shrub tone")
    M["bloom"] = reuse(f"{LIFE}/MI_Lifex_Leaf_bloomw", None, "no white flowers in the planters")
    M["logo"] = reuse(LOGO_MAT, None, "the shelter panels show the ad words on both faces")
    for k, name in (("leafA", "SM_Lifex_LeafA"), ("leafB", "SM_Lifex_LeafB")):
        MESH[k] = reuse(f"{LIFE}/{name}", None, "no shrubs in the planters")
    return M


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms):
    """One actor carrying every instance of one mesh with one material (an InstancedStaticMeshComponent)."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)            # first, so a later failure still leaves a furnx_ actor to clean up
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    try:  # flag ISM use on the base material, or Map Check warns it is missing
        unreal.MaterialEditingLibrary.set_base_material_usage(mat.get_base_material(),
                                                              unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    except Exception:  # noqa: BLE001
        pass
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by part key; each key is one mesh and one material, and becomes one ISM actor."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t):
        if mesh is None or mat is None:
            return
        e = self.q.setdefault(key, (mesh, mat, []))
        if e[0] is not mesh or e[1] is not mat:
            raise RuntimeError(f"part {key} mixes meshes or materials")
        e[2].append(t)

    def flush(self):
        n = 0
        for key in sorted(self.q):
            mesh, mat, ts = self.q[key]
            ism_actor(key, mesh, mat, ts)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        k = len(self.q)
        self.q = {}
        return n, k


class Frame:
    """Local frame: +x faces the road, +y runs along the sidewalk, z is up from the ground under the piece."""

    def __init__(self, b, ox, oy, oz, yaw):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def put(self, key, mesh, mat, lx=0.0, ly=0.0, lz=0.0, yaw=0.0, pitch=0.0, roll=0.0, s=(1.0, 1.0, 1.0)):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        self.b.add(key, mesh, mat, xform(x, y, self.oz + lz, self.yaw + yaw, pitch, roll, *s))

    def cb(self, key, mat, lx, ly, lz, sx, sy, sz, e=0.6, pitch=0.0):
        """A chamfered panel sx x sy x sz centred at (lx, ly, lz). Its part key carries its size, so two sizes under
        one name (the shelter's back and front posts) are two parts, never one part with two meshes."""
        col = PANEL_COLLISION.get(key) or PANEL_COLLISION.get(key.rsplit("_", 1)[0])
        k, m = cbm(sx, sy, sz, min(e, sx / 3.0, sy / 3.0, sz / 3.0), col)
        self.put(f"{key}_{k[3:]}", m, mat, lx, ly, lz, 0.0, pitch)

    def text(self, label, s, lx, ly, lz, size, color, face=1.0, turn=0.0):
        """A TextRender facing +x (face 1, towards the road) or -x; turn swings it further (-90 faces -y)."""
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        TQ.append((label, s, x, y, self.oz + lz, self.yaw + turn + (0.0 if face > 0 else 180.0), size, color))

    def plane(self, key, mat, lx, ly, lz, w, h, face=1.0, turn=0.0):
        """An image card w x h facing +x (face 1) or -x, turned further by turn, upright and unmirrored (city_ads'
        rule for the engine plane: it faces +Z with the image's U along +X)."""
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        yaw = self.yaw + turn + (0.0 if face > 0 else 180.0)
        self.b.add(key, MESH["plane"], mat, xform(x, y, self.oz + lz, yaw - 90.0, 0.0, 90.0, w / 100.0, h / 100.0,
                                                  1.0))


# ------------------------------------------------------------------ piece builders (local frame, z 0 = ground)
BACK_RAKE = math.degrees(math.atan2(BACK0[0] - BACK1[0], BACK1[2] - BACK0[2]))   # about 15 degrees


def b_bench(f, rng, M):
    """A 1.86 m bench facing the road: three black frames (arms on the end ones), five seat slats resting on the
    rails, three back slats on the raked posts, clear of the armrests."""
    for ly in (-82.0, 82.0):
        f.put("bench_end", MESH["bench_end"], M["black"], 0.0, ly)
    f.put("bench_mid", MESH["bench_mid"], M["black"], 0.0, 0.0)
    for i in range(5):                                    # seat slats 6.6 cm wide, 6 mm gaps, 1 mm into the rail
        lx = -15.0 + i * 7.2
        f.cb("bench_slat", M["slat"], lx, 0.0, rail_z(lx) + 2.2 + 1.8 - 0.1, 6.6, 186.0, 3.6, 0.8, pitch=3.0)
    nx, nz = math.cos(math.radians(BACK_RAKE)), math.sin(math.radians(BACK_RAKE))   # the posts' front normal
    for t in (0.30, 0.68, 0.90):                          # back slats; the armrests meet the posts between 1 and 2
        bx = BACK0[0] + (BACK1[0] - BACK0[0]) * t
        bz = BACK0[2] + (BACK1[2] - BACK0[2]) * t
        # 6 mm into the post tube, so the slat's back never lies on one of the tube's flat facets
        f.cb("bench_back", M["slat"], bx + 2.9 * nx, 0.0, bz + 2.9 * nz, 2.6, 186.0, 9.0, 0.7, pitch=BACK_RAKE)


def b_bin(f, rng, M):
    f.put("bin_foot", MESH["bin_foot"], M["black"])
    f.put("bin_body", MESH["bin_body"], M["steel"])
    f.put("bin_lid", MESH["bin_lid"], M["black"])


def b_bollard(f, rng, M):
    """A row of three bollards along the sidewalk, 1.4 m apart."""
    for ly in (-140.0, 0.0, 140.0):
        f.put("bollard_base", MESH["bollard_base"], M["black"], 0.0, ly)
        f.put("bollard", MESH["bollard"], M["steel"], 0.0, ly)
        f.put("bollard_band", MESH["bollard_band"], M["reflect"], 0.0, ly)


BIKE_PAINT = ("white", "black", "dark", "silver")


def b_rack(f, rng, M):
    """Two Sheffield stands end to end along the sidewalk, and one or two bikes parked against them."""
    for ly in (-75.0, 75.0):
        f.put("stand", MESH["stand"], M["steel"], 0.0, ly)
        for dy in (-35.0, 35.0):
            f.put("stand_foot", MESH["stand_foot"], M["steel"], 0.0, ly + dy)
    nb = 1 if rng.random() < 0.45 else 2
    first = rng.choice((-75.0, 75.0))
    for k in range(nb):
        ly = first if k == 0 else -first                  # one bike per stand, on its kickstand beside it
        lx = 6.0 if k == 0 else -6.0                      # the second on the other side, so the bars never meet
        yaw = rng.choice((0.0, 180.0))
        dy = -10.0 if yaw == 0.0 else 10.0                 # centre the bike on its stand
        paint = rng.choice(BIKE_PAINT)
        for key, mat in (("bike_tyre", M["rubber"]), ("bike_wheel", M["steel"]),
                         ("bike_frame_" + paint, M[paint]), ("bike_parts", M["black"])):
            mesh = MESH[{"bike_tyre": "tyre", "bike_wheel": "wheel", "bike_parts": "bike_parts"}.get(key,
                                                                                                   "bike_frame")]
            f.put(key, mesh, mat, lx, ly + dy, 0.0, yaw)


def b_planter(f, rng, M):
    f.put("planter", MESH["planter"], M["concrete"])
    f.put("planter_soil", MESH["soil"], M["soil"])
    if M["leaf_a"] is None or MESH.get("leafA") is None:
        return
    top = 47.5                                            # the stone top-dressing
    n = rng.randint(5, 7)
    for k in range(n):                                    # a clipped shrub mound of leaf clusters (100 cm * s)
        a = 2.0 * math.pi * (k + rng.uniform(-0.2, 0.2)) / n
        rr = rng.uniform(18.0, 28.0)
        s = rng.uniform(0.46, 0.58)
        mat = M["leaf_a"] if (k % 3 or M["leaf_c"] is None) else M["leaf_c"]
        mesh = MESH["leafA"] if k % 2 == 0 else MESH["leafB"]
        f.put("planter_leaf_" + ("a" if mat is M["leaf_a"] else "c") + ("A" if k % 2 == 0 else "B"), mesh, mat,
              rr * math.cos(a), rr * math.sin(a), top + rng.uniform(8.0, 16.0), rng.uniform(0.0, 360.0), 0.0, 0.0,
              (s, s, s * rng.uniform(0.72, 0.86)))
    f.put("planter_leaf_aA", MESH["leafA"], M["leaf_a"], 0.0, 0.0, top + 26.0, rng.uniform(0.0, 360.0), 0.0, 0.0,
          (0.62, 0.62, 0.5))
    if M["bloom"] is not None:
        for k in range(3):                                # white flowering clumps tucked into the mound
            a = 2.0 * math.pi * k / 3.0 + rng.uniform(0.0, 1.0)
            s = rng.uniform(0.30, 0.38)
            f.put("planter_bloom", MESH["leafB"], M["bloom"], 30.0 * math.cos(a), 30.0 * math.sin(a),
                  top + rng.uniform(28.0, 34.0), rng.uniform(0.0, 360.0), 0.0, 0.0, (s, s, s * 0.8))


def b_newsbox(f, rng, M):
    """Two dispensers side by side (one white, one graphite) on steel legs, glazed fronts with the papers behind."""
    # body face at x 22; the window (y +-17, z 55..93) is a black frame 21.5..23.5 holding the glass, the front
    # page sits just behind the glass; every part runs a few millimetres into the one it meets
    for ly, body in ((-24.0, "white"), (24.0, "dark")):
        for dy in (-15.0, 15.0):
            f.cb("news_leg", M["steel"], -4.0, ly + dy, 11.25, 4.0, 4.0, 22.5, 0.6)
        f.cb("news_body_" + body, M[body], 0.0, ly, 62.0, 44.0, 42.0, 80.0, 1.2)           # 22..102
        f.cb("news_top_" + body, M[body], -1.0, ly, 103.75, 48.0, 45.0, 4.5, 1.2)
        f.cb("news_paper", M["paper"], 22.1, ly, 74.0, 0.6, 34.4, 38.4, 0.2)
        f.cb("news_glass", M["glass"], 22.9, ly, 74.0, 0.6, 34.4, 38.4, 0.2)
        for dz in (-20.0, 20.0):                          # rails between the stiles, ends 2 mm into them
            f.cb("news_frame", M["black"], 22.5, ly, 74.0 + dz, 2.0, 34.4, 2.0, 0.4)
        for dy in (-18.0, 18.0):                          # stiles a little proud of the rails all round
            f.cb("news_frame", M["black"], 22.5, ly + dy, 74.0, 2.2, 2.0, 42.4, 0.4)
        f.cb("news_handle", M["steel"], 23.0, ly, 48.0, 2.4, 18.0, 2.0, 0.6)
        f.cb("news_coin", M["black"], 22.45, ly + 14.0, 45.0, 1.5, 8.0, 10.0, 0.5)


KIOSK_NAMES = ["CORNER PRESS", "FIRST EDITION", "MORNING PAPERS", "THE NEWSSTAND", "PAPERS & POUR", "DAILY EDITION",
               "STREET PRESS", "NEWS & ESPRESSO", "THE PAPER STAND", "EARLY EDITION", "PRESS & PASTRY",
               "CITY PAPERS"]


def b_kiosk(f, rng, M, name):
    """A glazed news-and-coffee kiosk, 2.2 m along the sidewalk, 1.7 m deep, serving hatch on the road side."""
    # every joint below runs a few millimetres into the part it meets: no touching faces, nothing floating
    f.cb("kiosk_plinth", M["dark"], 0.0, 0.0, 6.0, 176.0, 226.0, 12.0, 1.5)
    f.cb("kiosk_body", M["white"], 0.0, 0.0, 60.75, 166.0, 216.0, 98.5, 1.5)            # 11.5..110
    f.cb("kiosk_counter", M["steel"], 94.0, 0.0, 111.5, 21.0, 196.0, 3.0, 0.8)          # past the body's face
    for ly in (-60.0, 60.0):                              # counter brackets, out of the body's face
        f.cb("kiosk_bracket", M["steel"], 86.75, ly, 103.25, 8.5, 2.0, 14.5, 0.4)
    for lx, ly in ((80.0, 105.0), (80.0, -105.0), (-80.0, 105.0), (-80.0, -105.0)):
        f.cb("kiosk_post", M["black"], lx, ly, 169.5, 6.0, 6.0, 120.0, 0.8)             # 109.5..229.5
    for sg in (-1.0, 1.0):                                # glass held 1 cm into the posts
        f.cb("kiosk_glass", M["glass"], sg * 81.5, 0.0, 169.5, 1.0, 206.0, 120.0, 0.3)
        f.cb("kiosk_glass_end", M["glass"], 0.0, sg * 106.5, 169.5, 156.0, 1.0, 120.0, 0.3)
    for ly in (-99.0, 99.0):                              # shelf uprights
        f.cb("kiosk_upright", M["steel"], -66.0, ly, 169.5, 3.0, 3.0, 120.0, 0.5)
    for z in (128.0, 160.0, 192.0):                       # lit shelves of papers and magazines inside
        f.cb("kiosk_shelf", M["shelf"], -66.0, 0.0, z, 18.0, 196.0, 1.6, 0.4)
        for k in range(9):
            ly = -88.0 + k * 22.0 + rng.uniform(-2.0, 2.0)
            mat = ("goods_a", "goods_b", "goods_c", "paper")[(k + int(z)) % 4]
            f.cb("kiosk_goods_" + mat, M[mat], -64.0, ly, z + 0.8 + 12.0 - 0.3, 3.0, 18.0, 24.0, 0.3, pitch=8.0)
    f.cb("kiosk_ceiling", M["shelf"], 0.0, 0.0, 228.6, 150.0, 200.0, 1.0, 0.3)
    f.cb("kiosk_roof", M["white"], 0.0, 0.0, 236.0, 196.0, 246.0, 14.0, 2.0)             # 229..243
    for sg in (-1.0, 1.0):                                # warm LED line under the roof's long edges
        f.cb("kiosk_led", M["led"], sg * 92.0, 0.0, 228.7, 3.0, 230.0, 0.8, 0.2)
    f.cb("kiosk_fascia", M["dark"], 98.6, 0.0, 236.0, 1.4, 180.0, 10.0, 0.3)
    f.text(f"kiosk_name_{name.lower().replace(' ', '_').replace('&', 'and')}", name, 99.6, 0.0, 236.0, 8.0,
           unreal.Color(r=250, g=248, b=242, a=255))


def fit(s, max_w, size):
    """A TextRender world size that keeps the line within max_w (city_ads' rough 0.62 em per character)."""
    return min(size, max_w / (0.62 * max(len(s), 1)))


SHELTER_ADS = [("RIVER WALK", "DOWN BY THE WATER", "ad_navy"), ("THE MARINA", "YACHTS ON THE WATER", "ad_teal"),
               ("TRAM LINE", "RIDE THE LOOP", "ad_navy"), ("SUMMIT HALL", "CONFERENCE CENTER", "ad_ink"),
               ("ARTS DISTRICT", "GALLERIES AND SHOWROOMS", "ad_teal"),
               ("THE NEIGHBORHOODS", "LIVE BEAUTIFULLY", "ad_navy")]


def b_shelter(f, rng, M, ad, tag):
    """A bus shelter 4.8 m long: black steel posts, clear glass back and ends, a white roof with an LED line, a
    slatted bench, a route flag, and a double-sided lit ad panel at the downstream end."""
    # the posts and the beam run 1 cm up into the roof (256..268), the glass and the ad panel 1 cm into the posts
    for ly in (-226.0, 0.0, 226.0):
        f.cb("shelter_post", M["black"], -62.0, ly, 128.5, 10.0, 8.0, 257.0, 1.0)
    for ly in (-226.0, 226.0):
        f.cb("shelter_post", M["black"], 56.0, ly, 128.5, 8.0, 8.0, 257.0, 1.0)
    for ly in (-113.0, 113.0):                            # back glass in two bays, held 1 cm into the posts
        f.cb("shelter_glass", M["glass"], -62.0, ly, 124.0, 1.2, 220.0, 196.0, 0.3)
    f.cb("shelter_glass_end", M["glass"], -2.5, -226.0, 124.0, 111.0, 1.2, 196.0, 0.3)   # upstream end glass
    f.cb("shelter_roof", M["white"], 2.0, 0.0, 262.0, 166.0, 476.0, 12.0, 2.0)
    f.cb("shelter_led", M["led"], 72.0, 0.0, 255.7, 3.0, 440.0, 0.8, 0.2)
    f.cb("shelter_beam", M["black"], -62.0, 0.0, 251.5, 12.0, 462.0, 10.0, 1.0)
    # the bench: three slats on a bracket off the middle post (1 cm into it) and two on their own legs
    f.cb("shelter_bracket", M["black"], -39.0, 0.0, 40.3, 38.0, 4.0, 6.0, 0.6)
    for ly in (-120.0, 120.0):
        f.cb("shelter_bracket", M["black"], -40.0, ly, 40.3, 40.0, 4.0, 6.0, 0.6)
        f.cb("shelter_leg", M["black"], -40.0, ly, 19.0, 4.0, 4.0, 38.0, 0.6)             # 0..38, into the bracket
    for i in range(3):                                    # 1 mm into the brackets (top 43.3)
        f.cb("shelter_slat", M["slat"], -50.0 + i * 11.0, 0.0, 45.0, 9.6, 300.0, 3.6, 0.8)
    # the lit ad panel is the downstream end wall, between the posts, read along the sidewalk: the city ad faces
    # out (+y), the Wurkit logo faces into the shelter
    f.cb("shelter_adframe", M["black"], -2.5, 226.0, 128.0, 111.0, 16.0, 196.0, 1.2)       # faces at y 218 / 234
    f.cb("shelter_adface_" + ad[2], M[ad[2]], -2.5, 234.3, 128.0, 96.0, 0.8, 184.0, 0.2)   # 1 mm into the frame
    f.cb("shelter_adface_white", M["ad"], -2.5, 217.7, 128.0, 96.0, 0.8, 184.0, 0.2)
    white = unreal.Color(r=250, g=250, b=248, a=255)
    ink = unreal.Color(r=14, g=14, b=16, a=255)
    f.text(f"shelter_ad_{tag}_a", ad[0], -2.5, 235.5, 150.0, fit(ad[0], 84.0, 13.0), white, turn=90.0)
    f.text(f"shelter_ad_{tag}_b", ad[1], -2.5, 235.5, 122.0, fit(ad[1], 84.0, 6.5), white, turn=90.0)
    if M["logo"] is not None:
        w = 80.0
        f.plane("shelter_logo", M["logo"], -2.5, 216.7, 128.0, w, w * LOGO_ASPECT, turn=-90.0)
    else:
        f.text(f"shelter_ad_{tag}_c", "WURKIT", -2.5, 216.5, 128.0, 16.0, ink, turn=-90.0)
    # the route flag on its own post past the upstream end of the roof, read along the sidewalk from both ways
    f.cb("shelter_signpost", M["black"], 64.0, -252.0, 140.0, 6.0, 6.0, 280.0, 0.8)
    f.cb("shelter_sign", M["white"], 41.0, -252.0, 262.0, 42.0, 4.0, 30.0, 0.8)          # 1 cm into the post
    for turn, ly in ((-90.0, -254.4), (90.0, -249.6)):
        f.text(f"shelter_route_{tag}_{'a' if turn < 0 else 'b'}", "CITY BUS", 41.0, ly, 262.0, 6.0, ink, turn=turn)


BUILD = {"bench": b_bench, "bin": b_bin, "rack": b_rack, "bollard": b_bollard, "planter": b_planter,
         "newsbox": b_newsbox}


# ------------------------------------------------------------------ the street grid
def street_sidewalks():
    sides = []
    for (x0, x1, y0, y1) in CP.AVENUES:
        sides.append(dict(axis="v", a0=y0, a1=y1, bld=x0, sign=+1, yaw=0.0, kind="avenue"))
        sides.append(dict(axis="v", a0=y0, a1=y1, bld=x1, sign=-1, yaw=180.0, kind="avenue"))
    for (x0, x1, y0, y1) in CP.CROSS_STREETS:   # already includes CP.AXIS
        sides.append(dict(axis="h", a0=x0, a1=x1, bld=y0, sign=+1, yaw=90.0, kind="cross"))
        sides.append(dict(axis="h", a0=x0, a1=x1, bld=y1, sign=-1, yaw=270.0, kind="cross"))
    return sides


def intersections():
    out = []
    for (ax0, ax1, ay0, ay1) in CP.AVENUES:
        for (cx0, cx1, cy0, cy1) in CP.CROSS_STREETS:
            x0, x1 = max(ax0, cx0), min(ax1, cx1)
            y0, y1 = max(ay0, cy0), min(ay1, cy1)
            if x1 > x0 and y1 > y0:
                out.append((x0, x1, y0, y1))
    return out


INTERS = []


def near_intersection(x0, x1, y0, y1):
    for a0, a1, b0, b1 in INTERS:
        if x0 < a1 + PAD and a0 - PAD < x1 and y0 < b1 + PAD and b0 - PAD < y1:
            return True
    return False


def near_tram(x, y):
    return any(math.hypot(x - sx, y - sy) < TRAM_KEEP for sx, sy in DP.TRAM_STATIONS.values())


def on_paseo(x0, x1, y0, y1):
    px0, px1, py0, py1 = CP.PASEO_WALK
    return x1 > px0 and x0 < CP.PASEO_ROAD[1] and y1 > py0 and y0 < py1


def point(side, along, off):
    if side["axis"] == "v":
        return side["bld"] + side["sign"] * off, along
    return along, side["bld"] + side["sign"] * off


def side_seed(side):
    s = int(abs(side["bld"])) + (0 if side["sign"] > 0 else 7)
    return (s + (0 if side["axis"] == "v" else 100003)) * 131 + SEED


def weighted(rng, table):
    total = sum(w for _, w in table)
    r = rng.uniform(0.0, total)
    acc = 0.0
    for item, w in table:
        acc += w
        if r <= acc:
            return item
    return table[-1][0]


def footprint(side, along, off, kind):
    """World box (x0, x1, y0, y1) of a piece of this kind centred at (along, off) on the side."""
    hx, hy, _h = FOOT[kind]
    x, y = point(side, along, off)
    if side["axis"] == "v":
        return x - hx, x + hx, y - hy, y + hy
    return x - hy, x + hy, y - hx, y + hx


def line_piece_near(clear, box, z):
    """The label of a trafx_ lamp pole or tree trunk (or anything else of trafx_'s lamps and trees low down)
    within LINE_GAP of the box along the ground, or None."""
    q = (box[0] - LINE_GAP, box[1] + LINE_GAP, box[2] - LINE_GAP, box[3] + LINE_GAP, z - 50.0, z + 120.0)
    for i in clear._hits(q, 0.0):
        who = clear.boxes[i][1]
        if who.startswith(("trafx_lamp", "trafx_tree")):
            return who
    return None


def try_place(side, along, kind, rng, clear, batch, off=LANE, extra=None):
    x, y = point(side, along, off)
    box = footprint(side, along, off, kind)
    where = f"{kind} at ({x:.0f},{y:.0f})"
    if near_intersection(*box) or near_tram(x, y) or on_paseo(*box):
        return False
    z = ground_at(clear, x, y)
    if z is None:
        log(f"skip {where}: no ground")
        return False
    why = line_piece_near(clear, box, z)
    if why:
        SKIP[why.split("_")[1]] = SKIP.get(why.split("_")[1], 0) + 1
        return False
    h = FOOT[kind][2]
    if not clear.is_clear(box[0], box[1], box[2], box[3], z, z + h, margin=10.0, what=where):
        return False
    f = Frame(batch, x, y, z, side["yaw"])
    if kind == "kiosk":
        b_kiosk(f, rng, MATS, extra)
    elif kind == "shelter":
        b_shelter(f, rng, MATS, *extra)
    else:
        BUILD[kind](f, rng, MATS)
    clear.claim(box[0], box[1], box[2], box[3], z, z + h)
    placed[kind] = placed.get(kind, 0) + 1
    SPOTS.append((kind, x, y, z, side["yaw"]))
    return True


SKIP = {}
SPOTS = []


def shelter_pass(side, clear, batch):
    """Bus shelters on the avenues beside city_vehicles' bus stops: mid-block on every other block face, staggered
    between the two sidewalks, moved SHELTER_SHIFT towards the stopped bus's front door."""
    if side["kind"] != "avenue":
        return
    rng = random.Random(side_seed(side) ^ 0x5E1F)
    cuts = sorted((c[2], c[3]) for c in CP.CROSS_STREETS)
    mids = [(cuts[i][1] + cuts[i + 1][0]) / 2.0 for i in range(len(cuts) - 1)]
    first = 0 if side["sign"] > 0 else 1
    ahead = SHELTER_SHIFT if side["sign"] > 0 else -SHELTER_SHIFT   # west side buses head +y, east side -y
    for k, a in enumerate(mids):
        if k % 2 != first or not (side["a0"] < a < side["a1"]):
            continue
        ad = SHELTER_ADS[len(SHELTERS) % len(SHELTER_ADS)]
        if try_place(side, a + ahead, "shelter", rng, clear, batch, SHELTER_OFF, (ad, f"{len(SHELTERS):02d}")):
            SHELTERS.append((a + ahead, side["bld"]))


SHELTERS = []
KIOSKS = []


def kiosk_ok(x, y):
    return len(KIOSKS) < KIOSK_MAX and all(math.hypot(x - kx, y - ky) > KIOSK_SPACING for kx, ky in KIOSKS)


def fill_side(side, clear, batch):
    rng = random.Random(side_seed(side))
    a = side["a0"] + PAD + rng.uniform(0.0, 900.0)
    end = side["a1"] - PAD
    while a < end:
        x, y = point(side, a, KIOSK_OFF)
        if kiosk_ok(x, y) and rng.random() < 0.08:
            name = KIOSK_NAMES[len(KIOSKS) % len(KIOSK_NAMES)]
            if try_place(side, a, "kiosk", rng, clear, batch, KIOSK_OFF, name):
                KIOSKS.append((x, y))
                a += STEP + rng.uniform(-250.0, 500.0)
                continue
        try_place(side, a, weighted(rng, CYCLE), rng, clear, batch)
        a += STEP + rng.uniform(-250.0, 500.0)


def spawn_texts():
    n = 0
    for label, s, x, y, z, yaw, size, color in TQ:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        a.set_actor_label(P + label)        # first, so a later failure still leaves a furnx_ actor to clean up
        a.set_folder_path(FOLDER)
        c = a.text_render
        for prop, val in (("text", s), ("world_size", float(size)), ("text_render_color", color),
                          ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                          ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)):
            try:
                c.set_editor_property(prop, val)
            except Exception:  # noqa: BLE001
                if prop == "text":
                    try:
                        c.set_text(s)
                    except Exception:  # noqa: BLE001
                        log(f"  note: {label}: text not set")
        n += 1
    log(f"spawned {n} text actors (kiosk names, shelter ads and route signs)")


# ------------------------------------------------------------------ run
MATS = {}


def run():
    global INTERS, MATS
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    INTERS = intersections()
    clear = CC.Clearance(own_prefix=P, log=log)
    MATS = build_materials()
    MESH["plane"] = unreal.load_asset(PLANE)
    make_meshes()
    batch = Batch()

    sides = street_sidewalks()
    log(f"sidewalks: {len(sides)}; junctions kept clear: {len(INTERS)}; tram stations kept clear: "
        f"{len(DP.TRAM_STATIONS)}")
    for side in sides:
        shelter_pass(side, clear, batch)
    for side in sides:
        fill_side(side, clear, batch)
    log(f"built {len(MESH_INFO)} meshes in {ASSETS} ({sum(MESH_INFO.values())} triangles; the chamfered panels "
        f"one per size); collision: " + ", ".join(f"{k} {v}" for k, v in sorted(COLLISION.items())))
    batch.flush()
    spawn_texts()
    total = sum(placed.values())
    log("placed: " + (", ".join(f"{k_} {v}" for k_, v in sorted(placed.items())) or "nothing") + f" (total {total})")
    log(f"shelters at (along, building line): {', '.join('%.0f/%.0f' % s for s in SHELTERS) or 'none'}")
    log(f"kept {LINE_GAP:.0f} cm from trafx_'s lamp and tree line: skipped " +
        (", ".join(f"{v} near a {k_}" for k_, v in sorted(SKIP.items())) or "nothing"))
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
