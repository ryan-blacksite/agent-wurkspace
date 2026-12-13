"""Seawall and riprap: stone and a real wall edge wherever the bay's water meets land (job out_seawall, label prefix wallx_,
folder Bay/SeawallDetail). Part of the outdoor quality pass (unreal/Jobs/SWARM.md, job 10).

Ryan (Dec 9): "there's still a lot of work to be done ... details are good in some places and absolute dog shit in other
places. All you gotta do is look around."

Dec 13 photoreal pass (job 104 `pass_out_seawall_r`, same prefix `wallx_`, same folder `Bay/SeawallDetail`, edits this
script in place): every engine cube that read as a plain box is now a generated mesh with real thickness - the ashlar
face blocks are chamfered quarry-faced stones (SM_Wallx_Block), the joints are a chamfered bar with their own dark lime
mortar (M_Wallx_Mortar), the railing is a round tube (5 cm top, 2.8 cm mid and bottom) on turned posts with a collar, a
chamfered base plate and two bolt heads, and the riprap core panels are chamfered slabs. The riprap and ashlar
materials were reworked for close-ups: cool grey granite, no browns, a sharper wet band and green algae at the
waterline. Nothing moves: every edge, stone, coping piece, post, rail and joint stays at the spot it had. The only
profile change is the post's turned neck, which now finishes inside the top rail (logged). There is no glass on
a seawall, so there is nothing to light. Only wallx_* actors are destroyed; bay_shore_rocks is left alone (it is the
old rock beach, already removed by job 10's run) and the far-shore aprons bay_apron_* are hidden, not deleted.

Run in the live editor (no save step here; Bridget saves):
    py "Scripts/out_seawall.py"
Log: out_seawall.txt next to this script.

Safe to re-run: it destroys every wallx_* actor first, then rebuilds. The far-shore aprons (bay_apron_*) are hidden, not
deleted. Nothing else is touched. Never saves.

Where water meets land (all from tower_city_bay.py; water A = x >= 6500, y >= -9000, water B = x -2500..6500, y >= 6500,
both at z -3750; boardwalk deck top z -3700; slab top z -3740):
  Edges that had NO wall (new wall, coping, riprap, black railing):
    far-shore slab E (x 24000..40000, y -10000..12000): west face x=24000, east face x=40000 (y -9000..12000), north
        face y=12000. Its south part (y -10000..-9000) is dry land: coping only.
    far-shore slab N (x -4000..9000, y 24000..40000): south face y=24000 (x -2500..9000), east face x=9000, north face
        y=40000 (x -2500..9000). Its west part (x -4000..-2500) is dry land: coping only.
    Their aprons (bay_apron_e, bay_apron_n: a flat dark rock strip 4 cm under the water) are hidden.
  Edges that already have a boardwalk bank, coping and rail (kept as they are; this job only adds coursed stone to the
  wall face, a waterline stain, and for the west bank a riprap toe in place of the old rock strip):
    west bank x=6500, y -9000..6500 (riprap toe on y -9000..-6200, where bay_shore_rocks stood)
    north bank y=6500, x -2500..6500
    south bank y=-9000, x 6500..24000
    nw bank x=-2500, y 6500..24000 (from y=24000 on, slab N covers the water's edge)
  The plaza edges (plaza_east, plaza_north) end at x 5600 / y 5600 behind those banks, so they never touch the water.
  Water A / B are bounded on the rest of their sides by the two slabs, so no other land/water edge exists in this level.

Parts:
- Riprap: generated chunky quarry stones (convex hulls: a tilted, squashed box with its corners knocked off; 8 shapes,
  each at most 2.05 times as long as its thinnest width, and placed with at most 1.2x uneven scale, so no stone is over
  2.5:1) as instanced actors, laid in a sloped band (two layers near the wall) down to the sea bed, with a core panel
  under them. One material, height driven so it follows the real water line: weathered grey granite (sRGB about 110-140
  dry, fine speckle), a darker wet band up to about 40 cm above the water, green algae right at the waterline.
- Wall face: courses of dark ashlar blocks 3 cm proud of the wall (matches bay_wall_* grey), a dark wet band at the water.
- Coping: pale stone blocks (MI_Bay_StoneWhite, as the bay_coping_* pieces), 40 cm wide, 22 cm tall, a 1.5 cm chamfer on
  the top edges, cut every 1.5-2 m with a 1.2 cm joint and a dark mortar strip sunk in it. Runs around the whole slab,
  also along an edge skipped for the landscape.
- Railing (new edges only): satin black turned posts (chamfered round base plate with two bolt heads, 0.5 cm into the
  coping) max 2 m apart and three round rails (5 cm top, 2.8 cm mid and bottom), the tower's own black metal
  (M_Ext_Black). Rails meet closed at the slab corners, one post per corner.
New materials in /Game/Bay/SeawallDetail: M_Wallx_Riprap, M_Wallx_Ashlar, M_Wallx_Mortar (M_Wallx_Rail only if
M_Ext_Black is missing).
Fix 176 (job `fix_out_seawall`, same prefix `wallx_`, same folder, edits this script in place): the wall-course
clearance check ran once over a whole bank edge, so one boat hull touching it skipped all of that edge's ashlar.
Each ashlar block is now clearance-checked on its own span and only blocked blocks are skipped.
Meshes in the same folder: SM_Wallx_Stone0-7, SM_Wallx_Coping, SM_Wallx_Block, SM_Wallx_Mortar, SM_Wallx_Core,
SM_Wallx_Post, SM_Wallx_Plate, SM_Wallx_Bolt, SM_Wallx_Tube.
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
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "wallx_"
FOLDER = "Bay/SeawallDetail"
GAME = "/Game/Bay/SeawallDetail"
LOG = os.path.splitext(__file__)[0] + ".txt"
L = []
touched = []

WZ = -3750.0        # water surface
DECK = -3700.0      # boardwalk top
SLABZ = -3740.0     # far-shore slab top
SEABED = -3790.0
FLIP = True         # triangle winding of the generated meshes (same as tower_city_bay.py; check by looking at a stone)

WHITE_STONE = "/Game/Bay/MI_Bay_StoneWhite"
BLACK_METAL = "/Game/Materials/Exterior/M_Ext_Black"
FAR_E = (24000.0, 40000.0, -10000.0, 12000.0)
FAR_N = (-4000.0, 9000.0, 24000.0, 40000.0)


# ------------------------------------------------------------------ small helpers
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw), unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                                             blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(f"{FOLDER}")
    touched.append(a)
    return a


class Batch:
    """Queues instances by key and turns each queue into one ISM actor."""
    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat, t, shadow=True):
        self.q.setdefault(key, (sm, mat, [], shadow))[2].append(t)

    def flush(self):
        n = 0
        for key, (sm, mat, ts, shadow) in self.q.items():
            ism_actor(key, sm, [mat], ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n


# ------------------------------------------------------------------ generated angular stones
def build_mesh(name, verts, uvs, tris):
    """A static mesh asset in GAME from raw data: verts [(x, y, z)], tris [(a, b, c)], a triangle faces the way
    (b - a) x (c - a) points. No material slots: the material is set on the component (as in tower_city_bay.py)."""
    sm = unreal.load_asset(f"{GAME}/{name}") or tools.create_asset(name, GAME, unreal.StaticMesh, None)
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(verts))
    d.reserve_new_vertex_instances(len(verts))
    d.reserve_new_triangles(len(tris))
    vi = []
    for (x, y, z), (u, v) in zip(verts, uvs):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "stone")
    for a, b, c in tris:
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    # one material slot per section/group (stand-in material: the components carry the real ones as
    # overrides). Without slots Map Check warns 'More overridden materials' on every actor using the mesh.
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _norm(a):
    n = math.sqrt(_dot(a, a)) or 1.0
    return (a[0] / n, a[1] / n, a[2] / n)


def hull(planes, scale=(1.0, 1.0, 1.0)):
    """Convex solid bounded by planes [(unit normal, d)] (n . p <= d), then scaled per axis. Every face gets its own
    vertices, so the edges shade hard. Returns (verts, tris, normals of the scaled faces)."""
    pts = []                         # (point, set of plane indices)
    m = len(planes)
    for i in range(m):
        for j in range(i + 1, m):
            for k in range(j + 1, m):
                n1, d1 = planes[i]; n2, d2 = planes[j]; n3, d3 = planes[k]
                c23 = _cross(n2, n3)
                det = _dot(n1, c23)
                if abs(det) < 1e-6:
                    continue
                c31, c12 = _cross(n3, n1), _cross(n1, n2)
                p = tuple((d1 * c23[q] + d2 * c31[q] + d3 * c12[q]) / det for q in range(3))
                if all(_dot(planes[t][0], p) <= planes[t][1] + 1e-5 for t in range(m)):
                    pts.append(p)
    sx, sy, sz = scale
    verts, tris, normals = [], [], []
    for n, d in planes:
        face = []
        for p in pts:
            if abs(_dot(n, p) - d) < 1e-4 and not any(math.dist(p, q) < 1e-4 for q in face):
                face.append(p)
        if len(face) < 3:
            continue
        c = tuple(sum(f[q] for f in face) / len(face) for q in range(3))
        ref = _norm(_sub(face[0], c))
        side = _cross(n, ref)
        face.sort(key=lambda f: math.atan2(_dot(_sub(f, c), side), _dot(_sub(f, c), ref)))
        sc = [(f[0] * sx, f[1] * sy, f[2] * sz) for f in face]
        nn = _cross(_sub(sc[1], sc[0]), _sub(sc[2], sc[0]))
        cc = tuple(sum(f[q] for f in sc) / len(sc) for q in range(3))
        if _dot(nn, _sub(cc, (0.0, 0.0, 0.0))) < 0:    # wind outward (the solid holds the origin)
            sc.reverse()
            nn = (-nn[0], -nn[1], -nn[2])
        base = len(verts)
        verts.extend(sc)
        normals.append(_norm(nn))
        for j in range(1, len(sc) - 1):
            tris.append((base, base + j, base + j + 1))
    return verts, tris, normals


def _fib_dirs(k=160):
    out = []
    ga = math.pi * (3.0 - math.sqrt(5.0))
    for i in range(k):
        z = 1.0 - (i + 0.5) / k                          # a hemisphere is enough for widths
        r = math.sqrt(max(0.0, 1.0 - z * z))
        out.append((r * math.cos(ga * i), r * math.sin(ga * i), z))
    return out


_DIRS = _fib_dirs()


def aspect(verts, normals):
    """Longest extent over thinnest width of a convex solid (diameter / minimum width). A cube is 1.73."""
    uniq = []
    for v in verts:
        if not any(math.dist(v, u) < 1e-3 for u in uniq):
            uniq.append(v)
    diam = max(math.dist(a, b) for a in uniq for b in uniq)
    wmin = min(max(_dot(v, n) for v in uniq) - min(_dot(v, n) for v in uniq) for n in list(normals) + _DIRS)
    return diam / max(wmin, 1e-6)


STONE_ASPECT = 2.05     # per mesh; instances add at most x1.2 more (scale 0.92..1.1 per axis), so <= 2.46 in the level


def stone_geometry(rng, slab=False):
    """A chunky, blocky quarry stone: a squashed box with tilted faces and its corners knocked off (the hull of 6 tilted
    faces and 4-7 corner cuts). Rejects any shape longer than STONE_ASPECT times its thinnest width, so no slivers.
    Returns (verts, tris, aspect), about 100 cm long."""
    best = None
    for attempt in range(120):
        relax = attempt / 120.0                        # later tries squash less, so the loop always ends chunky
        planes = []
        for ax in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            n = _norm((ax[0] + rng.uniform(-0.28, 0.28), ax[1] + rng.uniform(-0.28, 0.28), ax[2] + rng.uniform(-0.28, 0.28)))
            planes.append((n, rng.uniform(0.74, 0.95)))
        for _ in range(rng.randint(4, 7)):              # knock the corners off: blunt, not pointed
            corner = (rng.choice((-1, 1)), rng.choice((-1, 1)), rng.choice((-1, 1)))
            n = _norm((corner[0] + rng.gauss(0, 0.3), corner[1] + rng.gauss(0, 0.3), corner[2] + rng.gauss(0, 0.3)))
            planes.append((n, rng.uniform(0.98, 1.22)))
        if slab:
            sq = (rng.uniform(1.3, 1.45), rng.uniform(0.95, 1.1), rng.uniform(0.62, 0.72))
        else:
            sq = (rng.uniform(1.0, 1.18), rng.uniform(0.86, 1.0), rng.uniform(0.7, 0.86))
        sq = tuple(s + (1.0 - s) * relax for s in sq)
        S = 52.0
        verts, tris, normals = hull(planes, (sq[0] * S, sq[1] * S, sq[2] * S))
        if len(tris) < 8:
            continue
        a = aspect(verts, normals)
        if best is None or a < best[2]:
            best = (verts, tris, a)
        if a <= STONE_ASPECT:
            return verts, tris, a
    return best


COPING_W, COPING_H = 40.0, 22.0
COPING_GAP = 1.2         # joint between coping pieces (a recessed mortar strip fills it)


def coping_geometry():
    """A coping block 40 cm wide (x), 100 cm long (y, scaled to the piece length), 22 cm tall (z), centred, with a 1.5 cm
    chamfer on its four top edges. The end chamfers are 0.85 cm in y so they come out about 1.5 cm on 150-200 cm pieces."""
    hw, hl, hh = COPING_W / 2, 50.0, COPING_H / 2
    c, cy = 1.5, 0.85
    planes = [((1, 0, 0), hw), ((-1, 0, 0), hw), ((0, 1, 0), hl), ((0, -1, 0), hl), ((0, 0, 1), hh), ((0, 0, -1), hh)]
    for sx_ in (1, -1):
        n = _norm((sx_ * 1.0, 0.0, 1.0))
        planes.append((n, _dot(n, (sx_ * (hw - c), 0.0, hh))))
    for sy_ in (1, -1):
        n = _norm((0.0, sy_ * c, cy))
        planes.append((n, _dot(n, (0.0, sy_ * (hl - cy), hh))))
    planes = [(tuple(float(q) for q in n), float(d)) for n, d in planes]
    verts, tris, _ = hull(planes)
    return verts, tris


def lathe(profile, sides=28):
    """A solid of revolution around z: profile [(r, z)] bottom to top, shaded smooth around and across the profile
    (a turned metal look); both ends are capped (keep r > 0 at the ends so no cap ring is degenerate)."""
    verts, tris, rings = [], [], []
    for r, z in profile:
        ring = []
        for i in range(sides):
            a = 2.0 * math.pi * i / sides
            ring.append(len(verts))
            verts.append((r * math.cos(a), r * math.sin(a), z))
        rings.append(ring)
    for k in range(len(rings) - 1):
        lo, hi = rings[k], rings[k + 1]
        for i in range(sides):
            j = (i + 1) % sides
            tris.append((lo[i], lo[j], hi[j]))
            tris.append((lo[i], hi[j], hi[i]))
    for k, up in ((0, False), (len(rings) - 1, True)):
        ring = rings[k]
        c = len(verts)
        verts.append((0.0, 0.0, profile[k][1]))
        for i in range(sides):
            j = (i + 1) % sides
            tris.append((c, ring[i], ring[j]) if up else (c, ring[j], ring[i]))
    return verts, tris


def tube_geometry(r=2.5, length=100.0, sides=20):
    """A capped round tube along y, centred: the railing rails. Scale y for length, x and z together for thickness."""
    verts, tris = [], []
    hy = length / 2.0
    for i in range(sides):
        a = 2.0 * math.pi * i / sides
        x, z = r * math.cos(a), r * math.sin(a)
        verts += [(x, -hy, z), (x, hy, z)]
    for i in range(sides):
        j = (i + 1) % sides
        tris.append((i * 2, j * 2 + 1, j * 2))
        tris.append((i * 2, i * 2 + 1, j * 2 + 1))
    c = len(verts)
    verts.append((0.0, -hy, 0.0))
    for i in range(sides):
        j = (i + 1) % sides
        tris.append((c, i * 2, j * 2))
    c = len(verts)
    verts.append((0.0, hy, 0.0))
    for i in range(sides):
        j = (i + 1) % sides
        tris.append((c, j * 2 + 1, i * 2 + 1))
    return verts, tris


def chamfer_box(hx, hy, hz, c):
    """A box 2*hx x 2*hy x 2*hz with every edge chamfered by c (the stone, mortar and core slabs)."""
    planes = [((1, 0, 0), hx), ((-1, 0, 0), hx), ((0, 1, 0), hy), ((0, -1, 0), hy), ((0, 0, 1), hz), ((0, 0, -1), hz)]
    for ax in (1, -1):
        for ay in (1, -1):
            n = _norm((ax * 1.0, ay * 1.0, 0.0))
            planes.append((n, _dot(n, (ax * (hx - c), ay * (hy - c), 0.0))))
    for ax in (1, -1):
        for az in (1, -1):
            n = _norm((ax * 1.0, 0.0, az * 1.0))
            planes.append((n, _dot(n, (ax * (hx - c), 0.0, az * (hz - c)))))
    for ay in (1, -1):
        for az in (1, -1):
            n = _norm((0.0, ay * 1.0, az * 1.0))
            planes.append((n, _dot(n, (0.0, ay * (hy - c), az * (hz - c)))))
    verts, tris, _ = hull(planes)
    return verts, tris


def block_geometry():
    """A quarry-faced ashlar block: 3 cm thick, 100 cm long, 24 cm tall, every edge chamfered 0.5 cm. Scaled in y only."""
    return chamfer_box(1.5, 50.0, 12.0, 0.5)


def mortar_geometry():
    """A joint strip: 39 cm wide, 100 cm long, 20.2 cm tall, soft edges (the coping joint filler)."""
    return chamfer_box(19.5, 50.0, 10.1, 0.8)


def core_geometry():
    """A riprap core panel: a 100 x 100 x 30 cm slab with soft edges (hidden under the stones)."""
    return chamfer_box(50.0, 50.0, 15.0, 2.0)


def post_geometry():
    """A turned railing post, about 100 cm tall: base collar, gently tapered shaft, a collar and a neck under the top
    rail. Its narrow top ring sits inside the 5 cm top tube at 101 cm (no coplanar faces)."""
    return lathe([(4.0, 0.0), (4.0, 2.2), (3.4, 2.6), (2.7, 3.0), (2.5, 40.0), (2.6, 82.0), (3.1, 84.0), (3.1, 87.0),
                  (2.5, 88.5), (2.4, 96.0), (2.0, 97.5), (1.8, 100.5)])


def plate_geometry():
    """A chamfered round base plate, r 6.5 cm, 1.2 cm tall."""
    return lathe([(0.6, 0.0), (6.0, 0.0), (6.5, 0.35), (6.5, 0.85), (6.0, 1.2), (0.6, 1.2)])


def bolt_geometry():
    """A bolt head: a small chamfered disc, 1.2 cm tall."""
    return lathe([(0.2, 0.0), (0.9, 0.0), (0.9, 0.7), (0.7, 1.2), (0.2, 1.2)], sides=12)


# ------------------------------------------------------------------ materials
_pos = [0]


def node(m, cls, props=None, **ins):
    _pos[0] += 1
    e = mel.create_material_expression(m, cls, -1400 + (_pos[0] % 12) * 130, (_pos[0] // 12) * 130)
    for k, v in (props or {}).items():
        e.set_editor_property(k, v)
    for pin, v in ins.items():
        # single-input nodes (ComponentMask, OneMinus...) have an unnamed pin: "Input" never connects, silently
        pn = "" if pin in ("Input", "VectorInput") else pin
        if isinstance(v, (int, float)):
            c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
            c.set_editor_property("r", float(v))
            ok = mel.connect_material_expressions(c, "", e, pn)
        elif isinstance(v, tuple):
            ok = mel.connect_material_expressions(v[0], v[1], e, pn)
        else:
            ok = mel.connect_material_expressions(v, "", e, pn)
        if not ok:
            L.append(f"node {cls.__name__}: input {pin} did not connect")
    return e


def const(m, v):
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
    e.set_editor_property("r", float(v))
    _pos[0] += 1
    return e


def const3(m, r, g, b):
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -1500, _pos[0] * 20)
    e.set_editor_property("constant", unreal.LinearColor(r, g, b, 1.0))
    _pos[0] += 1
    return e


def custom(m, code, out_n, **ins):
    e = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -700, _pos[0] * 20)
    _pos[0] += 1
    e.set_editor_property("code", code)
    e.set_editor_property("output_type", {1: unreal.CustomMaterialOutputType.CMOT_FLOAT1, 3: unreal.CustomMaterialOutputType.CMOT_FLOAT3,
                                          4: unreal.CustomMaterialOutputType.CMOT_FLOAT4}[out_n])
    lst = []
    for k in ins:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", k)
        lst.append(ci)
    e.set_editor_property("inputs", lst)
    for k, v in ins.items():
        ok = mel.connect_material_expressions(v[0], v[1], e, k) if isinstance(v, tuple) else mel.connect_material_expressions(v, "", e, k)
        if not ok:
            L.append(f"custom node: input {k} did not connect")
    return e


def new_material(name):
    m = unreal.load_asset(f"{GAME}/{name}") or tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


NOISE = """
float3 p = WP * SCALE;
float amp = 0.5;
float n = 0.0;
for (int o = 0; o < 4; o++)
{
    float3 i0 = floor(p);
    float3 f = frac(p);
    f = f * f * (3.0 - 2.0 * f);
    float c[8];
    for (int k = 0; k < 8; k++)
    {
        float kf = k;
        float3 q = i0 + float3(fmod(kf, 2.0), fmod(floor(kf / 2.0), 2.0), floor(kf / 4.0));
        q = frac(q * 0.3183099 + 0.1) * 17.0;
        c[k] = frac(q.x * q.y * q.z * (q.x + q.y + q.z));
    }
    n += amp * lerp(lerp(lerp(c[0], c[1], f.x), lerp(c[2], c[3], f.x), f.y), lerp(lerp(c[4], c[5], f.x), lerp(c[6], c[7], f.x), f.y), f.z);
    p *= 2.03;
    amp *= 0.5;
}
n = saturate(n * 1.07);
"""

RIPRAP_CODE = NOISE.replace("SCALE", "0.032") + """
// weathered granite: mid grey (sRGB about 110-140 dry), fine speckle, a dark wet band up to about 40 cm above the
// water, green algae right at the waterline, darker again under water
float3 pg = WP * 0.45;
float grain = frac(sin(dot(floor(pg), float3(12.9898, 78.233, 37.719))) * 43758.5453);
float z = WP.z;
float tone = lerp(0.80, 1.22, frac(R * 3.7 + 0.13));
float warm = step(0.82, frac(R * 7.31));
float3 g = float3(0.205, 0.203, 0.197) * tone;
g = lerp(g, float3(0.228, 0.226, 0.219) * tone, warm * 0.7);
g *= (0.88 + 0.24 * n) * (0.94 + 0.12 * grain);
float fleck = frac(sin(dot(floor(WP * 1.1), float3(31.7, 11.3, 57.1))) * 24634.63);
g = lerp(g, g * 0.45, step(0.94, fleck));
g = lerp(g, float3(0.34, 0.335, 0.32), step(fleck, 0.04));
float zj = z + (n - 0.5) * 12.0;
float wet = 1.0 - smoothstep(-3732.0, -3710.0, zj);
float sub = 1.0 - smoothstep(-3758.0, -3748.0, zj);
float alg = (1.0 - smoothstep(-3744.0, -3732.0, zj)) * (1.0 - 0.6 * sub) * smoothstep(0.3, 0.6, n + 0.15 * grain);
float salt = smoothstep(-3714.0, -3706.0, zj) * (1.0 - smoothstep(-3700.0, -3690.0, zj)) * smoothstep(0.55, 0.8, n);
float3 col = g * lerp(1.0, 0.55, wet) * lerp(1.0, 0.75, sub);
col = lerp(col, float3(0.055, 0.085, 0.050), alg * 0.8);
col += salt * 0.05;
float rough = lerp(0.86, 0.32, wet);
rough = lerp(rough, 0.45, alg * 0.6);
return float4(saturate(col), rough);
"""

ASHLAR_CODE = NOISE.replace("SCALE", "0.05") + """
float z = WP.z;
float tone = lerp(0.72, 1.28, R);
float3 g = float3(0.205, 0.205, 0.212) * tone;
g *= (0.7 + 0.6 * n);
float wet = 1.0 - smoothstep(-3752.0, -3738.0, z + (n - 0.5) * 8.0);
float3 wetc = g * float3(0.42, 0.46, 0.46);
float alg = 1.0 - smoothstep(-3768.0, -3748.0, z);
wetc *= lerp(float3(1.0, 1.0, 1.0), float3(0.75, 1.0, 0.68), alg * 0.8);
float stain = smoothstep(-3740.0, -3728.0, z) * (1.0 - smoothstep(-3724.0, -3708.0, z)) * smoothstep(0.45, 0.75, n);
float3 col = lerp(g, wetc, wet) + stain * 0.06;
float rough = lerp(0.78, 0.24, wet);
return float4(saturate(col), rough);
"""


def build_materials():
    mats = {}
    for name, code in (("M_Wallx_Riprap", RIPRAP_CODE), ("M_Wallx_Ashlar", ASHLAR_CODE)):
        m = new_material(name)
        wp = node(m, unreal.MaterialExpressionWorldPosition)
        rnd = node(m, unreal.MaterialExpressionPerInstanceRandom)
        c = custom(m, code, 4, WP=wp, R=rnd)
        rgb = node(m, unreal.MaterialExpressionComponentMask, {"r": True, "g": True, "b": True, "a": False}, Input=c)
        rough = node(m, unreal.MaterialExpressionComponentMask, {"r": False, "g": False, "b": False, "a": True}, Input=c)
        mel.connect_material_property(rgb, "", MP.MP_BASE_COLOR)
        mel.connect_material_property(rough, "", MP.MP_ROUGHNESS)
        mel.connect_material_property(const(m, 0.0), "", MP.MP_METALLIC)
        mel.recompile_material(m)
        mats[name] = m
    # dark lime mortar for the coping joints (recessed, matte, not stone)
    m = new_material("M_Wallx_Mortar")
    mel.connect_material_property(const3(m, 0.055, 0.055, 0.058), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(m, 0.92), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(m, 0.0), "", MP.MP_METALLIC)
    mel.recompile_material(m)
    mats["M_Wallx_Mortar"] = m
    # railing: the tower's own black metal (satin black, M_Ext_Black from tower_exterior.py); if that is not in the
    # project, a copy of it here (same colour 0.012 linear, roughness 0.35, dielectric powder coat)
    m = unreal.load_asset(BLACK_METAL)
    if m is None:
        L.append("M_Ext_Black missing: made M_Wallx_Rail with the same satin black")
        m = new_material("M_Wallx_Rail")
        mel.connect_material_property(const3(m, 0.012, 0.012, 0.013), "", MP.MP_BASE_COLOR)
        mel.connect_material_property(const(m, 0.35), "", MP.MP_ROUGHNESS)
        mel.connect_material_property(const(m, 0.0), "", MP.MP_METALLIC)
        mel.recompile_material(m)
    mats["M_Wallx_Rail"] = m
    mats["white"] = unreal.load_asset(WHITE_STONE)
    if mats["white"] is None:
        raise RuntimeError("MI_Bay_StoneWhite missing: run tower_city_bay.py first")
    return mats


# ------------------------------------------------------------------ edges
class Edge:
    """A straight land/water edge. A -> B along the edge, theta = yaw of the outward (toward the water) normal."""
    def __init__(self, name, a, b, theta, wall="face", ext0=False, ext1=False, zc=-3732.0, zm=-3764.0, riprap=None,
                 coping=None, rail=False, off=0.0, top=None, rows=2, near=False, partner0=None, partner1=None):
        self.name, self.A, self.B, self.theta = name, a, b, theta
        self.partner0, self.partner1 = partner0, partner1     # the edge that meets this one at A / B (slab corners)
        self.ext0, self.ext1 = ext0, ext1
        self.zc, self.zm = zc, zm
        self.riprap = riprap          # (s0, s1) along the edge, or None
        self.coping, self.rail = coping, rail
        self.off, self.top, self.rows, self.near = off, top, rows, near
        dx, dy = b[0] - a[0], b[1] - a[1]
        self.len = math.hypot(dx, dy)
        self.t = (dx / self.len, dy / self.len)
        self.n = (math.cos(math.radians(theta)), math.sin(math.radians(theta)))

    def p(self, s, d):
        return (self.A[0] + self.t[0] * s + self.n[0] * d, self.A[1] + self.t[1] * s + self.n[1] * d)


def build_edges():
    E = []
    # --- existing boardwalk banks: coursed stone on the face (their coping and rail stay), riprap toe on the west bank
    E.append(Edge("west bank", (6500.0, -9000.0), (6500.0, 6500.0), 0.0, top=DECK - 0.5, rows=3, off=0.5,
                  riprap=(0.0, 2800.0), zc=-3712.0, zm=-3746.0, near=True))
    E.append(Edge("north bank", (-2500.0, 6500.0), (6500.0, 6500.0), 90.0, top=DECK - 0.5, rows=3, off=0.5))
    E.append(Edge("south bank", (6500.0, -9000.0), (24000.0, -9000.0), 90.0, top=DECK - 0.5, rows=3, off=0.5))
    E.append(Edge("nw bank", (-2500.0, 6500.0), (-2500.0, 24000.0), 0.0, top=DECK - 0.5, rows=3, off=0.5))
    # --- far-shore slab E: x 24000..40000, y -10000..12000 (water side: y >= -9000)
    x0, x1, y0, y1 = FAR_E
    E.append(Edge("slab E west", (x0, -9000.0), (x0, y1), 180.0, ext1=True, top=SLABZ - 1.5, off=0.5, riprap=(0.0, 21000.0), rail=True, coping=True,
                  partner1="slab E north"))
    E.append(Edge("slab E east", (x1, -9000.0), (x1, y1), 0.0, ext1=True, top=SLABZ - 1.5, off=0.5, riprap=(0.0, 21000.0), rail=True, coping=True,
                  partner1="slab E north"))
    E.append(Edge("slab E north", (x0, y1), (x1, y1), 90.0, ext0=True, ext1=True, top=SLABZ - 1.5, off=0.5, riprap=(0.0, 16000.0), rail=True,
                  coping=True, partner0="slab E west", partner1="slab E east"))
    # --- far-shore slab N: x -4000..9000, y 24000..40000 (water side: x >= -2500)
    x0, x1, y0, y1 = FAR_N
    E.append(Edge("slab N south", (-2500.0, y0), (x1, y0), 270.0, ext1=True, top=SLABZ - 1.5, off=0.5, riprap=(0.0, 11500.0), rail=True,
                  coping=True, partner1="slab N east"))
    E.append(Edge("slab N east", (x1, y0), (x1, y1), 0.0, ext0=True, ext1=True, top=SLABZ - 1.5, off=0.5, riprap=(0.0, 16000.0), rail=True,
                  coping=True, partner0="slab N south", partner1="slab N north"))
    E.append(Edge("slab N north", (-2500.0, y1), (x1, y1), 90.0, ext1=True, top=SLABZ - 1.5, off=0.5, riprap=(0.0, 11500.0), rail=True,
                  coping=True, partner1="slab N east"))
    return E


# ------------------------------------------------------------------ builders
def courses(bt, e, rng, ms, clear=None):
    """Rows of dark ashlar blocks, 3 cm proud of the wall face, running bond, 2 cm joints. Each block is
    clearance-checked on its own span (fix 176): one boat hull touching the edge skips only the blocks it
    touches, never the whole bank. Returns (built, skipped)."""
    rowh, thick = 24.0, 3.0
    built = skipped = 0
    for r in range(e.rows):
        z1 = e.top - r * (rowh + 1.0)
        pos = -(110.0 if r % 2 else 0.0) * rng.uniform(0.5, 1.0)
        while pos < e.len - 1:
            w = rng.uniform(150.0, 300.0)
            s0, s1 = max(pos, 0.0), min(pos + w, e.len)
            pos += w
            if s1 - s0 < 35.0:
                continue
            if e.riprap and r > 0 and e.riprap[0] - 60 < (s0 + s1) / 2 < e.riprap[1] + 60:
                continue                       # the riprap hides the lower rows
            if clear is not None:
                x0, x1, y0, y1 = band_rect(e, e.off, e.off + 3.0, s0, s1)
                if not clear.is_clear(x0, x1, y0, y1, z1 - rowh, z1, margin=0.0,
                                      what=f"{e.name} wall course s {s0:.0f}..{s1:.0f} row {r}"):
                    skipped += 1
                    continue
            sm_ = (s0 + s1) / 2
            px, py = e.p(sm_, e.off + thick / 2)
            bt.add("blocks", ms["block"], "M_Wallx_Ashlar",
                   xform(px, py, z1 - rowh / 2, e.theta, 1.0, (s1 - s0 - 2.0) / 100, 1.0))
            built += 1
    return built, skipped


def coping_line(bt, p0, t, length, yaw, z0, ms, open0=False, open1=False):
    """Chamfered coping blocks along a straight run (p0 = start of the run's centre line, t = unit direction), cut into
    equal pieces of 150-195 cm with a 1.2 cm joint, and a dark mortar strip sunk 0.8 cm in each joint. Each run leaves
    half a joint (0.6 cm) at an end that butts another run (in line or at a corner), so that meeting also shows one
    joint. An open end (an outer slab corner) has no gap and no mortar: the block's chamfered end is the finish."""
    if length < 5.0:
        return
    hg = COPING_GAP / 2
    g0, g1 = (0.0 if open0 else hg), (0.0 if open1 else hg)
    n = max(1, int(math.ceil(length / 195.0)))
    pl = (length - g0 - g1 + COPING_GAP) / n          # piece + one joint
    zc = z0 + COPING_H / 2
    hm = COPING_H - 0.8 - 1.0                          # mortar from 1 cm over the coping bottom to 0.8 cm under its top
    strips = [(g0 + pl * i - hg, 1.0) for i in range(1, n)]   # inner joints: 1 cm strip in the 1.2 cm gap
    if not open0:
        strips.append((0.3, 0.5))                      # butting ends: 0.5 cm strip in the 0.6 cm half gap
    if not open1:
        strips.append((length - 0.3, 0.5))
    for i in range(n):
        s = g0 + pl * i + (pl - COPING_GAP) / 2
        x, y = p0[0] + t[0] * s, p0[1] + t[1] * s
        bt.add("coping", "COPING", "white", xform(x, y, zc, yaw, 1.0, (pl - COPING_GAP) / 100, 1.0))
    for s, th in strips:
        x, y = p0[0] + t[0] * s, p0[1] + t[1] * s
        bt.add("mortar", ms["mortar"], "M_Wallx_Mortar",
               xform(x, y, z0 + 1.0 + hm / 2, yaw, 1.0, th / 100, hm / 20.2))


def coping(bt, e, ms):
    """Pale stone coping 40 cm wide, 22 cm tall, on the slab's top edge (inner face 38 cm in, outer 2 cm proud)."""
    w = COPING_W
    z0 = SLABZ - 1.0
    # corner squares (s -2..38 at a corner) belong to the north / south pieces; east and west pieces stop at their inner
    # face (s 38), so the two never overlap
    ew = e.theta in (0.0, 180.0)
    pos = (38.0 if ew else -2.0) if e.ext0 else 0.0
    end = (e.len - 38.0 if ew else e.len + 2.0) if e.ext1 else e.len
    coping_line(bt, e.p(pos, -(w / 2) + 2.0), e.t, end - pos, e.theta, z0, ms, open0=e.ext0 and not ew, open1=e.ext1 and not ew)


def land_coping(bt, ms, clear):
    """Coping on the dry sides of the two slabs (the water sides come from the edges). Runs are given by their outer
    rectangle; the block's 40 cm width is across the run. Each run is clearance-checked first (above the slab top)."""
    z0 = SLABZ - 1.0

    def run(x0, x1, y0, y1, along_x, open0=False, open1=False):
        if not clear.is_clear(x0, x1, y0, y1, SLABZ, SLABZ - 1.0 + COPING_H, margin=0.0,
                              what=f"land coping x {x0:.0f}..{x1:.0f}, y {y0:.0f}..{y1:.0f}"):
            return
        if along_x:
            coping_line(bt, (x0, (y0 + y1) / 2), (1.0, 0.0), x1 - x0, 90.0, z0, ms, open0, open1)
        else:
            coping_line(bt, ((x0 + x1) / 2, y0), (0.0, 1.0), y1 - y0, 0.0, z0, ms, open0, open1)
    x0, x1, y0, y1 = FAR_E
    run(x0 - 2, x1 + 2, y0 - 2, y0 + 38, True, True, True)         # south face (dry), both ends outer corners
    run(x0 - 2, x0 + 38, y0 + 38, -9000.0, False)              # west face, dry part
    run(x1 - 38, x1 + 2, y0 + 38, -9000.0, False)              # east face, dry part
    x0, x1, y0, y1 = FAR_N
    run(x0 - 2, x0 + 38, y0 + 38, y1 - 38, False)          # west face (dry)
    run(x0 - 2, -2500.0, y0 - 2, y0 + 38, True, True)              # south face west of the bank (west end: corner)
    run(x0 - 2, -2500.0, y1 - 38, y1 + 2, True, True)              # north face west of x -2500 (west end: corner)


RAIL_IN = 8.0            # rail centre line, cm in from the coping's water edge line (the slab face)


def railing(bt, e, built, ms):
    """Satin black turned posts (max 2 m apart) and three round rails on the coping, 8 cm in from the slab face. Posts go
    0.5 cm into the coping and stand on a chamfered round base plate with two bolt heads, so they never float. At a slab
    corner the east / west rail runs through the corner and the north / south rail butts into it, so the corner is closed
    and there is one corner post."""
    zb = SLABZ - 1.0 + COPING_H                       # coping top
    c = RAIL_IN
    through = e.theta in (0.0, 180.0)
    corner0 = e.ext0 and e.partner0 in built
    corner1 = e.ext1 and e.partner1 in built
    p0 = c if e.ext0 else 20.0                         # first / last post along the edge
    p1 = e.len - c if e.ext1 else e.len - 20.0
    n = max(1, int(math.ceil((p1 - p0) / 200.0)))
    for i in range(n + 1):
        if not through and ((i == 0 and corner0) or (i == n and corner1)):
            continue                                   # the through edge owns the corner post
        px, py = e.p(p0 + (p1 - p0) * i / n, -c)
        bt.add("rail_posts", ms["post"], "M_Wallx_Rail", xform(px, py, zb - 0.5, e.theta))          # zb-0.5 .. zb+98.5, top under the rail
        bt.add("rail_plates", ms["plate"], "M_Wallx_Rail", xform(px, py, zb - 0.2, e.theta))        # zb-0.2 .. zb+1.0
        for dy in (-5.0, 5.0):
            bt.add("rail_bolts", ms["bolt"], "M_Wallx_Rail",
                   xform(px + e.t[0] * dy, py + e.t[1] * dy, zb + 1.0, e.theta))                   # heads on the plate
    for hz, r in ((101.0, 2.5), (62.0, 1.4), (24.0, 1.4)):   # top rail 98.5..103.5 covers the post tops (post top at 100)
        half = r
        a = p0 + ((-half if through else half) if corner0 else 0.0)
        b = p1 + ((half if through else -half) if corner1 else 0.0)
        px, py = e.p((a + b) / 2, -c)
        bt.add("rails", ms["tube"], "M_Wallx_Rail", xform(px, py, zb + hz, e.theta, r / 2.5, (b - a) / 100, r / 2.5))


def profile(e, W, W1):
    zb = SEABED + 6.0

    def h(d):
        if d <= W1:
            return e.zc + (e.zm - e.zc) * d / W1
        return e.zm + (zb - e.zm) * min(1.0, (d - W1) / max(1.0, W - W1))
    return h


def riprap(bt, e, stones, rng, ms):
    s0, s1 = e.riprap
    if e.near:
        W, grid, size = 430.0, 44.0, (30.0, 130.0)
        W1 = 250.0                      # the stones stay above the water for 2.5 m, then dive
    else:
        W, grid, size = 400.0, 92.0, (60.0, 180.0)
        W1 = 2.1 * (e.zc - e.zm)
    h = profile(e, W, W1)
    # no stone tops out above the edge it sits against: 6 cm under the coping top (slabs) or the boardwalk deck (banks)
    crest = (SLABZ - 1.0 + COPING_H - 6.0) if e.coping else (DECK - 6.0)
    ea_, eb_ = (W * 0.7 if e.ext0 else 0.0), (W * 0.7 if e.ext1 else 0.0)
    # core panels: dark sloped slabs under the stones so no gap shows the wall or the sea bed
    cnt = 0
    for (d0, d1) in ((0.0, W1), (W1, W)):
        h0, h1 = h(d0), h(d1)
        al = math.atan2(h0 - h1, d1 - d0)
        ln = math.hypot(d1 - d0, h0 - h1) + 12.0
        step = 300.0
        s = s0 - ea_
        while s < s1 + eb_:
            sn = min(s + step, s1 + eb_)
            sc = (s + sn) / 2
            dc, hc = (d0 + d1) / 2, (h0 + h1) / 2
            ux, uz = math.sin(al), math.cos(al)       # up-normal of the slope (outward component, z)
            px, py = e.p(sc, dc - ux * 22.0)
            bt.add("core", ms["core"], "M_Wallx_Riprap",
                   xform(px, py, hc - uz * 22.0, e.theta, ln / 100, (sn - s + 4.0) / 100, 1.0, pitch=-math.degrees(al)))
            cnt += 1
            s = sn
    n = 0
    s = s0 - ea_
    while s < s1 + eb_:
        d = grid * 0.4
        while d < W:
            over = max(0.0, s0 - s, s - s1)
            if over > 0.0 and d > (W * 0.7 - over) * 1.0:
                d += grid * 0.9
                continue
            layers = (3 if e.near else 2) if d < W1 + grid else 1
            for ly in range(layers):
                dd = d + rng.uniform(-0.3, 0.3) * grid + grid * 0.33 * ly
                ss = s + rng.uniform(-0.35, 0.35) * grid + grid * 0.33 * ly
                if dd < 14.0 or dd > W + 20.0:
                    continue
                sz = (size[0] + (size[1] - size[0]) * rng.random() ** 2.2) * (1.0 - 0.12 * ly)
                px, py = e.p(ss, dd)
                z = min(h(dd) + sz * (0.12 + 0.26 * ly), crest - 0.58 * sz)  # half height <= about 0.55 x size, scaled and tilted
                sx_ = sz / 100.0
                # per-axis scale within 0.92..1.1 (at most x1.2 on the mesh's own aspect, so every stone stays under 2.5:1);
                # gentle tilt so the stones sit on a face instead of standing on a point
                tf = xform(px, py, z, rng.uniform(0, 360), sx_ * rng.uniform(0.92, 1.1), sx_ * rng.uniform(0.92, 1.1), sx_ * rng.uniform(0.92, 1.1),
                           pitch=rng.uniform(-14, 14), roll=rng.uniform(-14, 14))
                kind = rng.choice((6, 7)) if rng.random() < 0.1 else rng.randint(0, 5)
                bt.add(f"stones{kind}", None, "M_Wallx_Riprap", tf)
                n += 1
            d += grid * 0.9
        s += grid
    return n, cnt


def landscape_blocks(e, ign):
    """Line-trace the level's landscape along the water side of an edge (every 1000 cm, 150 / 400 / 800 cm out). True when
    more than 15 percent of the samples are land above the water: the hills cover that edge. Returns (blocked, hits, total)."""
    world = unreal.EditorLevelLibrary.get_editor_world()
    tt = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
    hits = total = 0
    s = 0.0
    while s <= e.len + 1.0:
        for d in (150.0, 400.0, 800.0):
            x, y = e.p(min(s, e.len), d)
            res = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 60000.0), unreal.Vector(x, y, -20000.0), tt, False,
                                                          ign, unreal.DrawDebugTrace.NONE, True)
            hit = res[1] if isinstance(res, tuple) else res
            total += 1
            if hit is None:
                continue
            t = hit.to_tuple()
            if t[10] is not None and "Landscape" in t[10].get_class().get_name() and t[4].z > WZ - 25.0:
                hits += 1
        s += 1000.0
    return hits > 0.15 * total, hits, total


def band_rect(e, d0, d1, s0=None, s1=None):
    """Plan rect (x0, x1, y0, y1) of the strip d0..d1 out from an edge, over the span s0..s1 (default the whole edge;
    all edges are axis-aligned)."""
    s0 = 0.0 if s0 is None else s0
    s1 = e.len if s1 is None else s1
    pts = (e.p(s0, d0), e.p(s1, d0), e.p(s0, d1), e.p(s1, d1))
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys)


# ------------------------------------------------------------------ run
def run():
    prior = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        ea.destroy_actor(a)
    L.append(f"destroyed {len(prior)} old wallx_ actors")

    # --- hides: the far-shore aprons (hide-not-delete, as job 10's brief lists). bay_shore_rocks is the old rock beach;
    # this pass destroys only wallx_* actors, so it is left alone (job 10's run already removed it from the level).
    rocks = [a for a in ea.get_all_level_actors() if a.get_actor_label() == "bay_shore_rocks"]
    L.append(f"bay_shore_rocks: {len(rocks)} actor(s) left in place (only wallx_ may be destroyed)" if rocks
             else "bay_shore_rocks already gone")
    aprons = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith("bay_apron_")]
    for a in aprons:
        a.set_actor_hidden_in_game(True)
        a.set_is_temporarily_hidden_in_editor(True)
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            c.set_visibility(False, True)          # also invisible to city_clear's scan, so the new wall can check its water
    L.append("hid " + ",".join(sorted(a.get_actor_label() for a in aprons)))
    if not aprons:
        L.append("WARNING: no bay_apron_* actors found")

    mats = build_materials()
    L.append("materials: " + ",".join(k for k in mats if k.startswith("M_")))
    stones = []
    for i in range(8):
        v, t, asp = stone_geometry(random.Random(100 + i), slab=i >= 6)
        stones.append(build_mesh(f"SM_Wallx_Stone{i}", v, [(0.0, 0.0)] * len(v), t))
        L.append(f"stone {i}: {len(v)} verts, {len(t)} tris, aspect {asp:.2f}")
    v, t = coping_geometry()
    coping_sm = build_mesh("SM_Wallx_Coping", v, [(0.0, 0.0)] * len(v), t)
    L.append(f"coping block: {len(v)} verts, {len(t)} tris")
    ms = {}
    for name, data in (("block", block_geometry()), ("mortar", mortar_geometry()), ("core", core_geometry()),
                       ("post", post_geometry()), ("plate", plate_geometry()), ("bolt", bolt_geometry()),
                       ("tube", tube_geometry())):
        v, t = data
        ms[name] = build_mesh(f"SM_Wallx_{name.capitalize()}", v, [(0.0, 0.0)] * len(v), t)
        L.append(f"{name}: {len(v)} verts, {len(t)} tris")

    rng = random.Random(77)
    bt = Batch()
    edges = build_edges()
    total_stones = 0
    ign = [a for a in ea.get_all_level_actors() if "HLOD" in a.get_class().get_name() or a.get_actor_label().startswith(("bay_", P))]
    skipped = []
    for e in edges:                                  # decide first, so a rail knows whether the edge at its corner exists
        if e.name.startswith("slab"):
            blocked, hits, total = landscape_blocks(e, ign)
            L.append(f"landscape check {e.name}: {hits}/{total} samples are land above the water")
            if blocked:
                skipped.append(e.name)
    built = {e.name for e in edges if e.name not in skipped}
    # Clearance: every group is checked before it is built (margin 0; the checks sit above the slab / outside the wall
    # they stand against, so the host geometry is not an obstacle). The bay water is this job's place: allow_water.
    clear = CC.Clearance(own_prefix=P, log=L.append, allow_water=True)
    for e in edges:
        coping_ok = rail_ok = rip_ok = True
        course_built = course_skipped = 0
        if e.coping:
            x0, x1, y0, y1 = band_rect(e, -COPING_W + 2.0, 2.0)
            coping_ok = clear.is_clear(x0, x1, y0, y1, SLABZ, SLABZ - 1.0 + COPING_H, margin=0.0,
                                       what=f"{e.name} coping")
            if coping_ok and e.rail:
                x0, x1, y0, y1 = band_rect(e, -RAIL_IN - 3.0, -RAIL_IN + 3.0)
                rail_ok = clear.is_clear(x0, x1, y0, y1, SLABZ - 1.0 + COPING_H, SLABZ - 1.0 + COPING_H + 104.0,
                                        margin=0.0, what=f"{e.name} railing")
        if e.riprap:
            W = 430.0 if e.near else 400.0
            crest = (SLABZ - 1.0 + COPING_H - 6.0) if e.coping else (DECK - 6.0)
            # the inner metre leans on the wall by design: check the open water, over the riprap's own span
            x0, x1, y0, y1 = band_rect(e, 105.0, W, e.riprap[0], e.riprap[1])
            rip_ok = clear.is_clear(x0, x1, y0, y1, SEABED, crest, margin=0.0, what=f"{e.name} riprap")
        if e.name in skipped:
            if e.coping and coping_ok:
                coping(bt, e, ms)                    # keep the slab's coping ring closed; no wall, rail or riprap
            L.append(f"edge {e.name}: SKIPPED (coping only), its water side is under the landscape")
            continue
        if e.rows:
            course_built, course_skipped = courses(bt, e, rng, ms, clear)
        if e.coping and coping_ok:
            coping(bt, e, ms)
        if e.rail and coping_ok and rail_ok:
            railing(bt, e, built, ms)
        n = c = 0
        if e.riprap and rip_ok:
            n, c = riprap(bt, e, stones, rng, ms)
            total_stones += n
        if e.riprap:
            L.append(f"edge {e.name}: {e.len:.0f} cm, wall courses {course_built} built + {course_skipped} skipped, riprap {n} stones + {c} core panels, "
                     f"coping={bool(e.coping and coping_ok)}, rail={bool(e.rail and coping_ok and rail_ok)}")
        else:
            L.append(f"edge {e.name}: {e.len:.0f} cm, wall courses {course_built} built + {course_skipped} skipped")
        for ok, what in ((coping_ok, "coping"), (rail_ok, "rail"), (rip_ok, "riprap")):
            if not ok:
                L.append(f"edge {e.name}: {what} skipped (blocked; see the city_clear line above)")
        if course_skipped and not course_built:
            L.append(f"edge {e.name}: wall courses skipped (blocked; see the city_clear lines above)")
        elif course_skipped:
            L.append(f"edge {e.name}: wall courses partially skipped ({course_skipped} blocks; rest built)")
    land_coping(bt, ms, clear)
    L.append("skipped edges: " + (", ".join(skipped) or "none"))

    # turn the queue into actors: stones and coping use their generated meshes, the rest were queued with theirs
    mat_of = {"M_Wallx_Riprap": mats["M_Wallx_Riprap"], "M_Wallx_Ashlar": mats["M_Wallx_Ashlar"], "M_Wallx_Rail": mats["M_Wallx_Rail"],
              "M_Wallx_Mortar": mats["M_Wallx_Mortar"], "white": mats["white"]}
    for key, (sm, mat, ts, shadow) in list(bt.q.items()):
        if key.startswith("stones"):
            sm = stones[int(key[6:])]
        elif sm == "COPING":
            sm = coping_sm
        bt.q[key] = (sm, mat_of[mat], ts, shadow)
    ka, ni = bt.flush()
    L.append(f"made {ni} instances ({total_stones} riprap stones) in {ka} instanced actors")
    L.append("moves: none (every piece keeps its edge, span and height); profile change: round turned posts and tube "
             "rails, the post top finishing inside the top rail")


try:
    run()
except Exception as e:   # noqa: BLE001
    L.append(f"FAILED: {e} {traceback.format_exc()[-1500:]}")
unreal.log("MCPSEAWALL " + " | ".join(L))
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write(chr(10).join(L))
except Exception:  # noqa: BLE001
    pass
