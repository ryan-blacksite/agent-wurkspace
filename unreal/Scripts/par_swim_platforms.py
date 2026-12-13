"""par_swim_platforms (SWARM.md job 397, label prefix pspfx_, folder City/Paradise/SwimPlatforms):
Floating swim platforms moored off the beaches: sun decks, a slide into the water, a diving board, buoy lines.

Ryan's request (SWARM.md job table row 397, word for word): "Floating swim platforms moored off the beaches: sun
decks, a slide into the water, a diving board, buoy lines".

Governing section (SWARM.md, "Water and Vegas touches (396-405, Dec 13): add-only"), where it binds this job:
additions only, own prefix and folder, city_clear.Clearance before every piece, stand on clear.ground (the water's
surface here), and where that finds nothing usable skip the spot and log it. Invented names, no people, no real
brands, no browns on furniture. Never build on Ryan's tower or inside another job's footprint. Stay off the River
Walk keep-out (rw_keepout.py), the shipping lanes, the port piers and the marina berths, and never cut a beach built
by 318-323 or a pier from 392. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check).

What it builds and where (found at run time, nothing guessed in advance): up to six floating swim platforms in the
bay water just off the bayfront beaches (a blocked spot is skipped and logged), three planned off the west shore
(the water east of the x 6500 boardwalk, y -8800..5200) and three off the south shore (the water north of the
y -9000 boardwalk, x 7200..23500). Each platform is a
floating white composite sun deck on a dark pontoon hull, with two loungers, an umbrella table, a curved slide from a
small steel tower into the water, a spring diving board on a stand, a swim ladder, mooring piles with fenders and
lines, a dive flag, two warm bollard lights, and a buoy line enclosing the swim area. All pieces are instanced (one
ISM actor per part and material).

Photoreal pass (pass_par_swim_platforms, job 445, Dec 13, by Muse Ember 1.1 Free; the original
397 script was by SubQ Savant 1.4 Free): same six planned spots, same platform footprint and
clearance box. Plainly-wrong placements moved (also logged at run time): fenders in against the
hull (they hung 20 cm off it), the side table and umbrella from empty deck at ly -70/-150 to
between / over the two loungers, the diving-board ladder from under the board to its +lx side
where a climber can step onto the board, and a long towel centred on each lounger. Everything
else keeps its spot and gains the structure a real platform needs: cushions seated on their
frames (they floated 1.5 cm), a table at dining height (it was 12 cm high) on a pedestal base,
two trestles carrying the previously cantilevered flume plus a pale wet slide bed, X-braces on
the slide tower with its ladder-side rail opened, beams under the board fulcrum wedge (it
floated), a grip pad on the board, shore-side mooring piles to match the water-side pair,
umbrella ribs / hub / finial, bollard lights at real bollard diameter with a cap over the warm
bulb, a white diagonal on the dive flag, alternating deck-plank shades, a deck storage box and
a wet foot pad at the swim ladder. No browns, no people, lit warm bulbs only.

Helpers read and reused: city_clear.py (Clearance: allow_water=True because this job floats, like jobs 29 and 372;
ground() for the water surface; is_clear()/claim() for every platform) and rw_keepout.py (rw_keepout() is called on
every candidate spot). The pontoon/deck look follows city_marina.py and par_party_barges.py; the water-level habits
follow par_island_clubs.py (a floor trace below the water surface so a platform never grounds).

Safety: the only actors ever destroyed are pspfx_* from a previous run of this script. Nothing existing is moved,
hidden, re-materialled or deleted; nothing is hidden by this job. Every material/mesh path reused is checked to
exist at run time and every one was verified under unreal/Content/ on this branch. New flat materials and generated
meshes go in /Game/City/Paradise/SwimPlatforms.

Run in the live editor (PC session only):  py "Scripts/par_swim_platforms.py"
Log: par_swim_platforms.txt next to this script. Never saves. Safe to re-run (destroys only pspfx_* first).
Units are cm, z is up. Water surface z -3750 (tower_city_bay.WZ).
Model: Muse Ember 1.1 Free (photoreal pass on the SubQ Savant 1.4 Free original)
"""

import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402 -- import-safe (no Unreal calls at import)
import rw_keepout as RWK  # noqa: E402 -- import-safe; only defines the keep-out helper

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pspfx_"
FOLDER = "City/Paradise/SwimPlatforms"
GAME = "/Game/City/Paradise/SwimPlatforms"
LOG = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

WZ = -3750.0             # bay water surface (tower_city_bay.WZ)
DECK = 40.0              # platform deck top over the water
MARGIN = 50.0            # clearance margin

# The bay as tower_city_bay.py lays it out: A = x >= 6500, y >= -9000; B = -2500 <= x <= 6500, y >= 6500.
WATER_RECTS = ((6500.0, 60000.0, -9000.0, 60000.0), (-2500.0, 6500.0, 6500.0, 60000.0))

# Keep-outs other jobs own (rect x0, x1, y0, y1, cm).
MARINA_EXCL = (6500.0, 17600.0, 5600.0, 12100.0)   # city_marina (job 29): landing, walk, fingers, quay
PORT_EXCL = (9000.0, 25000.0, 11000.0, 33000.0)    # port_entry island search (job 61) + 3 m each side

# city_ocean.py's ship channel (cited, not imported: that script builds on import).
HC, HW, HF, R0 = 40.0, 12.0, 10.0, 40000.0         # heading deg, half width deg, falloff deg, ramp start cm

# Shore stretches to moor off: name, ax, ay, bx, by, water normal (nx, ny), platform yaw
# (local +ly faces the water, so the long side runs along the shore).
SHORE = (
    ("west", 6500.0, -8800.0, 6500.0, 5200.0, 1.0, 0.0, -90.0),
    ("south", 7200.0, -9000.0, 23500.0, -9000.0, 0.0, 1.0, 0.0),
)
FRACS = (0.15, 0.45, 0.75)                 # where along each stretch each platform is wanted
OFFSHORE = (1400.0, 1900.0, 2400.0, 3000.0)  # distances from the shore, nearest first (14..30 m)
ALONG = (0.0, 400.0, -400.0, 800.0, -800.0, 1200.0, -1200.0)  # shifts along the shore to find a hole

# Checked/claimed box in the platform frame (covers deck, piles, slide, board and buoy line).
CHECK = (-800.0, 800.0, -400.0, 750.0)

L = []
CNT = {}
MESH = {}
M = {}
LIGHTS = []              # (label, x, y, z, candela, radius)
WORLD = None


def log(msg):
    L.append(str(msg))


def count(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def on_water(x, y):
    return any(r[0] <= x <= r[1] and r[2] <= y <= r[3] for r in WATER_RECTS)


def in_shipping_lane(x, y):
    if math.hypot(x, y) < R0:
        return False
    d = abs((math.degrees(math.atan2(y, x)) - HC + 180.0) % 360.0 - 180.0)
    return d <= HW + HF


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m_ in enumerate(mat_list or []):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(),
                                       unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by part key (one mesh + one material per key) and flushes to ISM actors."""

    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat, t, shadow=True):
        e = self.q.setdefault(key, [sm, mat, [], shadow])
        if e[0] is not sm:
            raise ValueError(f"part {key} mixes meshes")
        if e[1] is not mat:
            raise ValueError(f"part {key} mixes materials")
        e[2].append(t)

    def flush(self):
        parts = inst = 0
        for key in sorted(self.q):
            sm, mat, ts, shadow = self.q[key]
            if not ts:
                continue
            ism_actor(P + key, sm, [mat] if mat is not None else [], ts, shadow)
            parts += 1
            inst += len(ts)
        self.q = {}
        return parts, inst


# ------------------------------------------------------------------ raw geometry
def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _norm(a):
    n = math.sqrt(_dot(a, a)) or 1.0
    return (a[0] / n, a[1] / n, a[2] / n)


def hull(planes):
    """Convex solid bounded by planes [(unit normal, d)] (n . p <= d); each face gets its own vertices."""
    pts = []
    m = len(planes)
    for i in range(m):
        for j in range(i + 1, m):
            for k in range(j + 1, m):
                n1, d1 = planes[i]
                n2, d2 = planes[j]
                n3, d3 = planes[k]
                c23 = _cross(n2, n3)
                det = _dot(n1, c23)
                if abs(det) < 1e-6:
                    continue
                c31, c12 = _cross(n3, n1), _cross(n1, n2)
                p = tuple((d1 * c23[q] + d2 * c31[q] + d3 * c12[q]) / det for q in range(3))
                if all(_dot(planes[t][0], p) <= planes[t][1] + 1e-5 for t in range(m)):
                    pts.append(p)
    verts, tris = [], []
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
        if _dot(_cross(_sub(face[1], face[0]), _sub(face[2], face[0])), c) < 0:
            face.reverse()
        base = len(verts)
        verts.extend(face)
        for j in range(1, len(face) - 1):
            tris.append((base, base + j, base + j + 1))
    return verts, tris


def chamfer_box(hx, hy, hz, c):
    """A box 2*hx x 2*hy x 2*hz centred on the origin, every edge chamfered by c."""
    planes = [((1, 0, 0), hx), ((-1, 0, 0), hx), ((0, 1, 0), hy), ((0, -1, 0), hy),
              ((0, 0, 1), hz), ((0, 0, -1), hz)]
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
    planes = [(tuple(float(q) for q in n), float(d)) for n, d in planes]
    return hull(planes)


def extrude_y(profile, y_half=50.0):
    """Extrude a closed profile [(x, z), ...] along y from -y_half to +y_half, centred. End caps are fans."""
    verts, tris = [], []
    n = len(profile)
    for (x, z) in profile:
        verts.append((x, -y_half, z))
        verts.append((x, y_half, z))
    for i in range(n):
        j = (i + 1) % n
        a, b, cc, d = 2 * i, 2 * i + 1, 2 * j, 2 * j + 1
        tris.append((a, cc, d))
        tris.append((a, d, b))
    for end, yv in ((0, -y_half), (1, y_half)):
        base = len(verts)
        verts.append((sum(p[0] for p in profile) / n, yv, sum(p[1] for p in profile) / n))
        ring = [2 * i + end for i in range(n)]
        for i in range(n):
            j = (i + 1) % n
            tris.append((base, ring[j], ring[i]) if end == 0 else (base, ring[i], ring[j]))
    return verts, tris


def lathe(profile, sides=16):
    """Solid of revolution about z from profile [(r, z), ...] bottom to top; both ends capped (r > 0)."""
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


def sweep(profile, path, caps=True):
    """Sweep a closed profile [(u, v), ...] along a path [(x, z), ...] in the x-z plane.
    u runs across (y), v along the path normal. Rings are joined; both ends capped when caps."""
    verts, tris, rings = [], [], []
    n = len(profile)
    for i, (px, pz) in enumerate(path):
        if i == 0:
            tx, tz = path[1][0] - px, path[1][1] - pz
        elif i == len(path) - 1:
            tx, tz = px - path[i - 1][0], pz - path[i - 1][1]
        else:
            tx, tz = path[i + 1][0] - path[i - 1][0], path[i + 1][1] - path[i - 1][1]
        ln = math.hypot(tx, tz) or 1.0
        nx, nz = -tz / ln, tx / ln
        ring = []
        for (u, v) in profile:
            ring.append(len(verts))
            verts.append((px + v * nx, u, pz + v * nz))
        rings.append(ring)
    for k in range(len(rings) - 1):
        lo, hi = rings[k], rings[k + 1]
        for i in range(n):
            j = (i + 1) % n
            tris.append((lo[i], hi[i], hi[j]))
            tris.append((lo[i], hi[j], lo[j]))
    if caps:
        for ring, rev in ((rings[0], False), (rings[-1], True)):
            c = len(verts)
            verts.append((sum(verts[i][0] for i in ring) / n, sum(verts[i][1] for i in ring) / n,
                          sum(verts[i][2] for i in ring) / n))
            for i in range(n):
                j = (i + 1) % n
                tris.append((c, ring[j], ring[i]) if rev else (c, ring[i], ring[j]))
    return verts, tris


FLIP = True             # triangle winding of generated meshes (the out_park/beach convention)


def build_mesh(name, verts, tris, centre_of):
    """A static mesh asset GAME/name from raw triangles, wound away from centre_of(centroid)."""
    path = f"{GAME}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, GAME, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError(f"could not create mesh {path}")
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(verts))
    d.reserve_new_vertex_instances(len(verts))
    d.reserve_new_triangles(len(tris))
    vi = []
    for (x, y, z) in verts:
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(float(x), float(y), float(z)))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(0.0, 0.0), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in tris:
        pa, pb, pc = verts[a], verts[b], verts[c]
        nrm = _cross(_sub(pb, pa), _sub(pc, pa))
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        if _dot(nrm, _sub(cen, centre_of(cen))) < 0.0:
            b, c = c, b
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def flume_path(n=14, length=520.0, drop=260.0):
    pts = []
    for i in range(n + 1):
        t = i / n
        s = t * t * (3.0 - 2.0 * t)
        pts.append((length * t, -drop * s))
    return pts


FLUME_PATH = flume_path()
# A U-channel: 4 cm floor and walls, 88 cm across the inside, 22 cm walls.
FLUME_PROFILE = [(-44.0, 0.0), (44.0, 0.0), (44.0, 22.0), (40.0, 22.0),
                 (40.0, 4.0), (-40.0, 4.0), (-40.0, 22.0), (-44.0, 22.0)]
# Pale wet bed strip sitting 0.7 cm over the flume floor (photoreal pass): a glossy sheet the
# water runs on, narrower than the channel so the teal walls still read round it.
FLUME_BED_PROFILE = [(-38.0, 4.7), (38.0, 4.7), (38.0, 5.4), (-38.0, 5.4)]


def build_meshes():
    origin = lambda c: (0.0, 0.0, 0.0)        # noqa: E731
    zaxis = lambda c: (0.0, 0.0, c[2])        # noqa: E731
    wedge_c = lambda c: (0.0, 0.0, 14.0)      # noqa: E731
    flume_c = lambda c: (c[0], 0.0, c[2] - 40.0)  # noqa: E731
    specs = [
        ("SM_Pspfx_Plank", lambda: chamfer_box(440.0, 12.25, 1.5, 0.6), origin),
        ("SM_Pspfx_Hull", lambda: chamfer_box(440.0, 240.0, 31.5, 8.0), origin),
        ("SM_Pspfx_Rub", lambda: chamfer_box(445.0, 4.5, 4.0, 1.4), origin),
        ("SM_Pspfx_RubEnd", lambda: chamfer_box(245.0, 4.5, 4.0, 1.4), origin),
        ("SM_Pspfx_TowerDeck", lambda: chamfer_box(55.0, 55.0, 3.0, 1.0), origin),
        ("SM_Pspfx_LoungeBase", lambda: chamfer_box(30.0, 85.0, 6.0, 2.0), origin),
        ("SM_Pspfx_LoungeCush", lambda: chamfer_box(28.0, 80.0, 5.0, 2.4), origin),
        ("SM_Pspfx_LoungeBack", lambda: chamfer_box(28.0, 27.0, 4.0, 1.8), origin),
        ("SM_Pspfx_CushSq", lambda: chamfer_box(20.0, 20.0, 5.0, 2.0), origin),
        ("SM_Pspfx_Board", lambda: chamfer_box(150.0, 25.0, 2.5, 1.2), origin),
        ("SM_Pspfx_Wedge", lambda: extrude_y([(-30.0, 0.0), (30.0, 0.0), (0.0, 38.0)], 25.0), wedge_c),
        ("SM_Pspfx_Flag", lambda: chamfer_box(22.0, 0.8, 15.0, 0.4), origin),
        ("SM_Pspfx_FlagStripe", lambda: chamfer_box(19.0, 1.05, 4.0, 0.8), origin),
        ("SM_Pspfx_DeckBox", lambda: chamfer_box(45.0, 30.0, 22.0, 3.0), origin),
        ("SM_Pspfx_DeckBoxLid", lambda: chamfer_box(47.0, 32.0, 3.5, 1.5), origin),
        ("SM_Pspfx_Post", lambda: lathe([(2.6, 0.0), (2.6, 97.0), (1.8, 100.0)], 12), zaxis),
        ("SM_Pspfx_Pile", lambda: lathe([(10.0, 0.0), (10.0, 96.0), (13.0, 98.0), (13.0, 100.0)], 14), zaxis),
        ("SM_Pspfx_Disc", lambda: lathe([(0.5, 0.0), (50.0, 0.0), (50.0, 5.0), (0.5, 5.0)], 20), zaxis),
        ("SM_Pspfx_Bulb", lambda: lathe([(0.8, 0.0), (4.0, 2.0), (4.5, 7.0), (2.5, 11.0), (0.8, 12.0)], 12), zaxis),
        ("SM_Pspfx_Buoy", lambda: lathe([(0.8, 0.0), (6.0, 2.0), (9.0, 8.0), (9.0, 14.0), (6.0, 19.0),
                                        (0.8, 20.0)], 14), zaxis),
        ("SM_Pspfx_Fender", lambda: lathe([(1.0, 0.0), (8.0, 3.0), (10.0, 10.0), (10.0, 32.0),
                                          (8.0, 40.0), (1.0, 42.0)], 14), zaxis),
        ("SM_Pspfx_Canopy", lambda: lathe([(4.0, 0.0), (30.0, 7.0), (70.0, 18.0), (110.0, 30.0),
                                          (118.0, 33.0), (4.0, 36.0)], 16), zaxis),
        ("SM_Pspfx_TableTop", lambda: lathe([(0.5, 0.0), (34.0, 0.0), (36.0, 2.0), (36.0, 4.0),
                                            (0.5, 4.0)], 20), zaxis),
        ("SM_Pspfx_Flume", lambda: sweep(FLUME_PROFILE, FLUME_PATH, caps=False), flume_c),
        ("SM_Pspfx_FlumeBed", lambda: sweep(FLUME_BED_PROFILE, FLUME_PATH, caps=False), flume_c),
    ]
    for name, data, centre_of in specs:
        verts, tris = data()
        if not verts or not tris:
            raise RuntimeError(f"mesh {name} generated no triangles")
        key = name.replace("SM_Pspfx_", "").lower()
        MESH[key] = build_mesh(name, verts, tris, centre_of)
        log(f"mesh {name}: {len(verts)} verts, {len(tris)} tris")
    count("meshes", len(MESH))


# ------------------------------------------------------------------ materials
# key: (existing asset on main or None, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "deck": ("/Game/Bay/MI_Bay_ConcreteWhite", "M_Pspfx_Deck", (0.80, 0.80, 0.77), 0.55, 0.0, 0.0),
    "steel": ("/Game/Bay/M_Bay_Steel", "M_Pspfx_Steel", (0.55, 0.56, 0.57), 0.32, 0.9, 0.0),
    "black": ("/Game/Materials/Exterior/M_Ext_Black", "M_Pspfx_Black", (0.012, 0.012, 0.013), 0.35, 0.4, 0.0),
    "bulb": ("/Game/City/StreetLife/M_Lifex_BulbWarm", "M_Pspfx_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 10.0),
    "hull": (None, "M_Pspfx_Hull", (0.16, 0.17, 0.18), 0.45, 0.3, 0.0),
    "white": (None, "M_Pspfx_White", (0.83, 0.83, 0.80), 0.35, 0.0, 0.0),
    "cushion": (None, "M_Pspfx_Cushion", (0.82, 0.81, 0.77), 0.92, 0.0, 0.0),
    "teal": (None, "M_Pspfx_Teal", (0.015, 0.19, 0.21), 0.85, 0.0, 0.0),
    "orange": (None, "M_Pspfx_Buoy", (0.78, 0.16, 0.02), 0.50, 0.0, 0.0),
    "buoyw": (None, "M_Pspfx_BuoyWhite", (0.85, 0.85, 0.82), 0.50, 0.0, 0.0),
    "slide": (None, "M_Pspfx_Slide", (0.03, 0.32, 0.34), 0.25, 0.0, 0.0),
    "deckb": (None, "M_Pspfx_DeckB", (0.71, 0.72, 0.69), 0.62, 0.0, 0.0),
    "slidebed": (None, "M_Pspfx_SlideBed", (0.45, 0.68, 0.72), 0.18, 0.0, 0.0),
}


def make_mat(name, rgb, rough, metal, emit):
    path = f"{GAME}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"material {name}: used_with_instanced_static_meshes not set ({e})")
    try:
        m.set_editor_property("two_sided", True)
    except Exception as e:  # noqa: BLE001
        log(f"material {name}: two_sided not set ({e})")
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
    mel.recompile_material(m)
    return m


def build_materials():
    made = reused = 0
    for key, (path, fallback, rgb, rough, metal, emit) in MAT_SPEC.items():
        if path and unreal.EditorAssetLibrary.does_asset_exist(path):
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                reused += 1
                continue
        log(f"material {key}: {path or 'none'} missing, making {fallback}")
        M[key] = make_mat(fallback, rgb, rough, metal, emit)
        made += 1
    count("materials_made", made)
    count("materials_reused", reused)
    log(f"materials: {made} made in {GAME}, {reused} reused from main")


# ------------------------------------------------------------------ platform frame
class Frame:
    """Local frame at (ox, oy, oz) turned by yaw: +lx along the platform, +ly toward the water, lz up."""

    def __init__(self, ox, oy, oz, yaw):
        self.ox, self.oy, self.oz, self.yaw = ox, oy, oz, yaw
        self.c = math.cos(math.radians(yaw))
        self.s = math.sin(math.radians(yaw))

    def at(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def at3(self, lx, ly, lz):
        x, y = self.at(lx, ly)
        return (x, y, self.oz + lz)

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.at(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return (min(p[0] for p in pts), max(p[0] for p in pts),
                min(p[1] for p in pts), max(p[1] for p in pts))

    def put(self, b, key, mesh, mat, lx, ly, lz, dyaw=0.0, sx=1.0, sy=None, sz=None,
            pitch=0.0, roll=0.0, shadow=True):
        x, y = self.at(lx, ly)
        b.add(key, mesh, mat, xform(x, y, self.oz + lz, yaw=self.yaw + dyaw, pitch=pitch, roll=roll,
                                   sx=sx, sy=sy, sz=sz), shadow)
        count(key)

    def rod(self, b, key, mesh, mat, p, q, r_scale, shadow=True):
        """A round rod of the 'post' kind from local p to q (both (lx, ly, lz))."""
        a = self.at3(*p)
        c = self.at3(*q)
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        b.add(key, mesh, mat, xform(a[0], a[1], a[2], yaw=yaw, pitch=pitch,
                                   sx=r_scale, sy=r_scale, sz=ln / 100.0), shadow)
        count(key)


# ------------------------------------------------------------------ pieces
def lounge(f, b, lx, ly, cushion, ckey):
    """A 60 x 170 sun lounger facing the water (+ly): frame, cushion, raised back, legs, towel.
    ckey names the cushion colour so each material gets its own instanced part.
    Stack heights (photoreal pass): 10 cm square legs embedded 0.5 cm in the deck, frame
    bottom at 49, cushion seated 0.5 cm into the frame (top 70.5, a 30 cm seat), back raised
    with it, and a long 88 cm towel lying on the cushion instead of a 36 cm square pad."""
    for ax in (-22.0, 22.0):
        for ay in (-70.0, 70.0):
            f.put(b, "lounge_leg", MESH["cushsq"], M["steel"], lx + ax, ly + ay, 44.5,
                  sx=0.16, sy=0.16, sz=1.0)
    f.put(b, "lounge_base", MESH["loungebase"], M["white"], lx, ly, 55.0)
    f.put(b, f"lounge_cush_{ckey}", MESH["loungecush"], cushion, lx, ly + 8.0, 65.5)
    f.put(b, f"lounge_back_{ckey}", MESH["loungeback"], cushion, lx, ly - 72.0, 83.0, roll=-55.0)
    # towel in the opposite fabric to the cushion, or it vanishes on the matching lounger
    towel_mat, towel_key = (M["cushion"], "cream") if cushion is M["teal"] else (M["teal"], "teal")
    f.put(b, f"lounge_towel_{towel_key}", MESH["cushsq"], towel_mat, lx, ly + 20.0, 71.2,
          sx=0.85, sy=2.2, sz=0.18)


def umbrella(f, b, lx, ly, canopy_mat, ckey):
    f.put(b, "umb_base", MESH["disc"], M["hull"], lx, ly, DECK - 0.5, sx=0.55, sy=0.55)
    f.rod(b, "umb_pole", MESH["post"], M["white"], (lx, ly, DECK - 1.0), (lx, ly, 238.0), 1.0)
    f.put(b, f"umb_canopy_{ckey}", MESH["canopy"], canopy_mat, lx, ly, 236.0)
    # ribs tucked just under the canopy cone (two segments each, following its slope
    # stations r55 z~250 / r104 z~265 at 236+profile), a hub at the pole, finial on top
    for i in range(8):
        a = 2.0 * math.pi * i / 8.0
        ca, sa = math.cos(a), math.sin(a)
        p0 = (lx + 6.0 * ca, ly + 6.0 * sa, 239.0)
        p1 = (lx + 55.0 * ca, ly + 55.0 * sa, 247.0)
        p2 = (lx + 104.0 * ca, ly + 104.0 * sa, 263.0)
        f.rod(b, "umb_rib", MESH["post"], M["steel"], p0, p1, 0.5, shadow=False)
        f.rod(b, "umb_rib", MESH["post"], M["steel"], p1, p2, 0.5, shadow=False)
    f.put(b, "umb_hub", MESH["disc"], M["steel"], lx, ly, 238.0, sx=0.14, sy=0.14, sz=0.8)
    f.put(b, "umb_finial", MESH["bulb"], M["steel"], lx, ly, 271.0, sx=0.8, sy=0.8, sz=0.8)


def build_platform(b, clear, cx, cy, yaw, tag, variant):
    """One swim platform at (cx, cy). Returns True when it was clear and built."""
    f = Frame(cx, cy, WZ, yaw)
    x0, x1, y0, y1 = f.aabb(*CHECK)
    what = f"swim platform {tag} at ({cx:.0f},{cy:.0f})"
    for px, py in ((cx, cy), (x0, y0), (x0, y1), (x1, y0), (x1, y1)):
        if not on_water(px, py):
            log(f"skip {what}: reaches out of the bay water at ({px:.0f},{py:.0f})")
            return False
        if RWK.rw_keepout(px, py):
            log(f"skip {what}: inside the River Walk keep-out at ({px:.0f},{py:.0f})")
            return False
    if in_shipping_lane(cx, cy):
        log(f"skip {what}: inside a shipping lane")
        return False
    if rects_overlap((x0, x1, y0, y1), MARINA_EXCL):
        log(f"skip {what}: overlaps the marina berths (job 29)")
        return False
    if rects_overlap((x0, x1, y0, y1), PORT_EXCL):
        log(f"skip {what}: overlaps the port island search (job 61)")
        return False
    gz = clear.ground(cx, cy)
    if gz is not None and gz > WZ + 30.0:
        log(f"skip {what}: dry ground at z {gz:.0f} (water {WZ:.0f})")
        return False
    fz = floor_z(cx, cy)
    if fz is not None and fz > WZ - 60.0:
        log(f"skip {what}: water too shallow (floor {fz:.0f}, water {WZ:.0f})")
        return False
    if not clear.is_clear(x0, x1, y0, y1, WZ - 200.0, WZ + 430.0, margin=MARGIN, what=what):
        return False

    cushion_a, key_a = (M["teal"], "teal") if variant % 2 else (M["cushion"], "cream")
    cushion_b, key_b = (M["cushion"], "cream") if variant % 2 else (M["teal"], "teal")
    canopy, ckey = (M["white"], "white") if variant % 2 else (M["teal"], "teal")

    # ---- pontoon hull, rub rail, deck planks, fascia
    f.put(b, "hull", MESH["hull"], M["hull"], 0.0, 0.0, 5.0, shadow=False)
    for ly in (-245.0, 245.0):
        f.put(b, "rub", MESH["rub"], M["black"], 0.0, ly, 0.0, shadow=False)
    for lx in (-445.0, 445.0):
        f.put(b, "rub_end", MESH["rubend"], M["black"], lx, 0.0, 0.0, dyaw=90.0, shadow=False)
    for ly in (-245.0, 245.0):
        f.put(b, "fascia", MESH["rub"], M["white"], 0.0, ly, 32.0)
    for lx in (-445.0, 445.0):
        f.put(b, "fascia_end", MESH["rubend"], M["white"], lx, 0.0, 32.0, dyaw=90.0)
    for i in range(19):
        # two close composite shades alternating plank by plank, so the deck does not
        # read as one cast white slab; the 1 cm gaps still show the dark hull beneath
        if i % 2:
            f.put(b, "plank_b", MESH["plank"], M["deckb"], 0.0, -229.5 + i * 25.5, DECK - 1.5)
        else:
            f.put(b, "plank", MESH["plank"], M["deck"], 0.0, -229.5 + i * 25.5, DECK - 1.5)

    # ---- cleats
    for lx, ly in ((-390.0, 220.0), (390.0, 220.0), (-390.0, -220.0), (390.0, -220.0)):
        f.put(b, "cleat_base", MESH["cushsq"], M["steel"], lx, ly, DECK + 1.0, sx=0.5, sy=0.22, sz=0.4)
        f.rod(b, "cleat_horn", MESH["post"], M["steel"], (lx - 15.0, ly, DECK + 5.0),
              (lx + 15.0, ly, DECK + 5.0), 0.9, shadow=False)

    # ---- mooring piles, lines and fenders (photoreal pass: a matched shore-side pair,
    # so the platform is held at four corners, not two; fenders tight to the hull/rub
    # rail instead of hanging 20 cm off it in free water)
    for lx in (-420.0, 420.0):
        for side in (300.0, -300.0):
            f.put(b, "pile", MESH["pile"], M["steel"], lx, side, -200.0, sz=4.7)
            f.put(b, "pile_cap", MESH["disc"], M["white"], lx, side, 269.0, sx=0.34, sy=0.34)
            edge = 245.0 if side > 0 else -245.0
            f.rod(b, "moor_line", MESH["post"], M["white"], (lx, edge, 38.0), (lx, side, 250.0),
                  0.7, shadow=False)
    for lx in (-200.0, 0.0, 200.0):
        f.put(b, "fender", MESH["fender"], M["white"], lx, 253.0, 2.0)
        f.rod(b, "fender_line", MESH["post"], M["white"], (lx, 238.0, DECK + 2.0), (lx, 253.0, 41.0),
              0.5, shadow=False)

    # ---- swim ladder into the water
    for lx in (100.0, 140.0):
        f.rod(b, "ladder_rail", MESH["post"], M["steel"], (lx, 250.0, DECK + 2.0), (lx, 250.0, -80.0), 0.9)
    for z in (20.0, -10.0, -40.0, -70.0):
        f.rod(b, "ladder_rung", MESH["post"], M["steel"], (100.0, 250.0, z), (140.0, 250.0, z),
              0.7, shadow=False)
    # dark wet foot pad where a swimmer steps from the ladder onto the deck
    f.put(b, "ladder_pad", MESH["cushsq"], M["black"], 120.0, 222.0, DECK + 0.3,
          sx=1.2, sy=0.7, sz=0.12)

    # ---- slide tower and curved flume into the water
    tx, ty = -320.0, -150.0
    for ax in (-45.0, 45.0):
        for ay in (-45.0, 45.0):
            f.rod(b, "tower_post", MESH["post"], M["steel"], (tx + ax, ty + ay, DECK - 1.0),
                  (tx + ax, ty + ay, 250.0), 2.0)
    # X-braces on the east/west faces, so the 2.1 m tower reads as a welded frame
    for ax in (-45.0, 45.0):
        f.rod(b, "tower_brace", MESH["post"], M["steel"], (tx + ax, ty - 45.0, DECK + 12.0),
              (tx + ax, ty + 45.0, 240.0), 0.7, shadow=False)
        f.rod(b, "tower_brace", MESH["post"], M["steel"], (tx + ax, ty + 45.0, DECK + 12.0),
              (tx + ax, ty - 45.0, 240.0), 0.7, shadow=False)
    for z in (245.0,):
        for ay in (-45.0, 45.0):
            f.rod(b, "tower_beam", MESH["post"], M["steel"], (tx - 45.0, ty + ay, z),
                  (tx + 45.0, ty + ay, z), 1.1, shadow=False)
        for ax in (-45.0, 45.0):
            f.rod(b, "tower_beam", MESH["post"], M["steel"], (tx + ax, ty - 45.0, z),
                  (tx + ax, ty + 45.0, z), 1.1, shadow=False)
    f.put(b, "tower_deck", MESH["towerdeck"], M["white"], tx, ty, 248.0)
    for ax, ay in ((-45.0, -45.0), (45.0, -45.0), (-45.0, 45.0), (45.0, 45.0)):
        f.rod(b, "tower_rail_post", MESH["post"], M["steel"], (tx + ax, ty + ay, 251.0),
              (tx + ax, ty + ay, 340.0), 0.7, shadow=False)
    # no rail on the ladder (shore, -ly) side: that is the entry the ladder climber steps
    # through onto the tower deck (photoreal pass; the water side stays open for the slide)
    for z in (300.0, 336.0):
        f.rod(b, "tower_rail", MESH["post"], M["steel"], (tx - 45.0, ty - 45.0, z),
              (tx - 45.0, ty + 45.0, z), 0.6, shadow=False)
        f.rod(b, "tower_rail", MESH["post"], M["steel"], (tx + 45.0, ty - 45.0, z),
              (tx + 45.0, ty + 45.0, z), 0.6, shadow=False)
    for ax in (-30.0, 30.0):
        f.rod(b, "tower_ladder", MESH["post"], M["steel"], (tx + ax, ty - 62.0, DECK - 1.0),
              (tx + ax, ty - 62.0, 300.0), 0.8)
    for z in range(70, 291, 40):
        f.rod(b, "tower_rung", MESH["post"], M["steel"], (tx - 30.0, ty - 62.0, float(z)),
              (tx + 30.0, ty - 62.0, float(z)), 0.6, shadow=False)
    f.put(b, "flume", MESH["flume"], M["slide"], tx, ty + 45.0, 250.0, dyaw=90.0)
    f.put(b, "flume_bed", MESH["flumebed"], M["slidebed"], tx, ty + 45.0, 250.0, dyaw=90.0)
    # trestles under the flume (photoreal pass: it used to cantilever 5.2 m from the tower).
    # Station t=0.50 of flume_path: ly 155 over the deck, path z 120. Station t~0.68:
    # ly 249 just off the deck edge, path z ~53, on piles driven into the water.
    for ax in (-48.0, 48.0):
        f.rod(b, "slide_support_post", MESH["post"], M["steel"], (tx + ax, 155.0, DECK - 1.0),
              (tx + ax, 155.0, 116.0), 1.4)
        f.rod(b, "slide_brace", MESH["post"], M["steel"], (tx + ax, 155.0, 100.0),
              (tx + ax, 192.0, DECK - 1.0), 0.7, shadow=False)
        f.rod(b, "slide_support_post", MESH["post"], M["steel"], (tx + ax, 249.0, -120.0),
              (tx + ax, 249.0, 50.0), 1.6)
    f.rod(b, "slide_support_beam", MESH["post"], M["steel"], (tx - 52.0, 155.0, 116.0),
          (tx + 52.0, 155.0, 116.0), 1.4)
    f.rod(b, "slide_support_beam", MESH["post"], M["steel"], (tx - 52.0, 249.0, 50.0),
          (tx + 52.0, 249.0, 50.0), 1.4)

    # ---- spring diving board on a stand
    bx, by = 330.0, 120.0
    for ay in (by, by + 70.0):
        for ax in (bx - 35.0, bx + 35.0):
            f.rod(b, "board_leg", MESH["post"], M["steel"], (ax, ay, DECK - 1.0), (ax, ay, 150.0), 1.8)
    f.rod(b, "board_beam", MESH["post"], M["steel"], (bx - 35.0, by + 35.0, 145.0),
          (bx + 35.0, by + 35.0, 145.0), 1.3)
    # longitudinal beams the fulcrum wedge stands on (it floated before), wedge raised
    # 1.5 cm so its peak meets the board underside at 149.5
    for ax in (bx - 35.0, bx + 35.0):
        f.rod(b, "board_beam", MESH["post"], M["steel"], (ax, by, 108.0), (ax, by + 70.0, 108.0), 1.2)
    f.put(b, "board_fulcrum", MESH["wedge"], M["white"], bx, by + 60.0, 111.5, dyaw=90.0)
    f.put(b, "board", MESH["board"], M["white"], bx, by + 180.0, 152.0, dyaw=90.0)
    # teal grip pad on the board top, nose left bare (photoreal pass)
    f.put(b, "board_pad", MESH["board"], M["teal"], bx, by + 205.0, 154.9, dyaw=90.0,
          sx=0.62, sy=0.72, sz=0.22)
    # ladder on the +lx side of the stand (photoreal pass: it was under the board, where
    # the top rung met the board underside); rails rise above board level as grabs, and
    # the climber steps sideways onto the board
    for ly_ in (by + 55.0, by + 95.0):
        f.rod(b, "board_ladder", MESH["post"], M["steel"], (bx + 54.0, ly_, DECK - 1.0),
              (bx + 54.0, ly_, 164.0), 0.7)
    for z in (70.0, 100.0, 130.0, 158.0):
        f.rod(b, "board_rung", MESH["post"], M["steel"], (bx + 54.0, by + 55.0, z),
              (bx + 54.0, by + 95.0, z), 0.5, shadow=False)

    # ---- sun deck: two loungers sharing an umbrella between them and a side table
    # (photoreal pass: table raised from a 12 cm deck stub to a 74 cm pedestal table and
    # moved with the umbrella from empty deck at ly -70/-150 to serve the loungers)
    lounge(f, b, -40.0, 60.0, cushion_a, key_a)
    lounge(f, b, 100.0, 60.0, cushion_b, key_b)
    f.put(b, "table_base", MESH["disc"], M["black"], 30.0, 110.0, DECK - 0.5, sx=0.45, sy=0.45)
    f.rod(b, "table_post", MESH["post"], M["steel"], (30.0, 110.0, DECK - 1.0), (30.0, 110.0, 112.0), 1.6)
    f.put(b, "table_top", MESH["tabletop"], M["white"], 30.0, 110.0, 110.0, sx=0.8, sy=0.8)
    umbrella(f, b, 30.0, 15.0, canopy, ckey)
    # white storage / seat box on the shore side of the deck, with lid, handle and latch
    f.put(b, "deckbox", MESH["deckbox"], M["white"], -210.0, -175.0, DECK + 21.0)
    f.put(b, "deckbox_lid", MESH["deckboxlid"], M["white"], -210.0, -175.0, DECK + 44.5)
    f.rod(b, "deckbox_handle", MESH["post"], M["steel"], (-225.0, -175.0, DECK + 49.5),
          (-195.0, -175.0, DECK + 49.5), 0.6, shadow=False)
    f.put(b, "deckbox_latch", MESH["cushsq"], M["steel"], -210.0, -144.0, DECK + 38.0,
          sx=0.25, sy=0.12, sz=0.5)

    # ---- dive flag
    f.rod(b, "flag_pole", MESH["post"], M["steel"], (440.0, -230.0, DECK - 1.0), (440.0, -230.0, 260.0), 0.8)
    f.put(b, "flag", MESH["flag"], M["orange"], 462.0, -230.0, 245.0)
    # dive-flag white diagonal, protruding 0.25 cm on both faces (photoreal pass)
    f.put(b, "flag_stripe", MESH["flagstripe"], M["white"], 462.0, -230.0, 245.0,
          pitch=-34.0, shadow=False)

    # ---- buoy line round the swim area
    poly = [(-430.0, 260.0), (-430.0, 650.0), (430.0, 650.0), (430.0, 260.0)]
    pts = points_along(poly, 85.0)
    for i, (px, py) in enumerate(pts):
        mat = M["orange"] if i % 2 == 0 else M["buoyw"]
        key = "buoy_orange" if i % 2 == 0 else "buoy_white"
        f.put(b, key, MESH["buoy"], mat, px, py, -6.0, shadow=False)
        if i:
            qx, qy = pts[i - 1]
            f.rod(b, "buoy_rope", MESH["post"], M["white"], (qx, qy, 2.0), (px, py, 2.0),
                  0.45, shadow=False)

    # ---- warm bollard lights: 15 cm bollards (photoreal pass; they were 5 cm posts)
    # with the warm bulb under a black cap, point light at bulb height
    for lx in (-400.0, 400.0):
        f.put(b, "bollard", MESH["post"], M["steel"], lx, -210.0, DECK - 1.0, sx=3.0, sy=3.0, sz=0.57)
        f.put(b, "bollard_bulb", MESH["bulb"], M["bulb"], lx, -210.0, 95.0, sx=1.6, sy=1.6, shadow=False)
        f.put(b, "bollard_cap", MESH["disc"], M["black"], lx, -210.0, 106.0, sx=0.28, sy=0.28)
        wx, wy = f.at(lx, -210.0)
        LIGHTS.append((f"{tag}_bollard_{'w' if lx < 0 else 'e'}", wx, wy, WZ + 102.0, 180.0, 550.0))

    clear.claim(x0, x1, y0, y1, WZ - 200.0, WZ + 430.0)
    count("platforms")
    log(f"{tag}: built at ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}, water z {WZ:.0f}, traced ground "
        f"{'none' if gz is None else '%.0f' % gz}, floor {'none' if fz is None else '%.0f' % fz}")
    return True


def points_along(poly, step):
    """Points every `step` along a polyline [(x, y), ...], starting at its first point and ending at its last."""
    out = [poly[0]]
    acc = 0.0
    for (x0, y0), (x1, y1) in zip(poly, poly[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        while acc + step <= seg:
            acc += step
            t = acc / seg
            out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
        acc = 0.0
    if out[-1] != poly[-1]:
        out.append(poly[-1])
    return out


# ------------------------------------------------------------------ level work
def floor_z(x, y):
    """Traced floor just below the water surface (starts under the water so the water plane is not the hit)."""
    r = unreal.SystemLibrary.line_trace_single(
        WORLD, unreal.Vector(x, y, WZ - 5.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


def try_site(b, clear, tag, seg, frac, variant):
    name, ax, ay, bx, by, nx, ny, yaw = seg
    dx, dy = bx - ax, by - ay
    ln = math.hypot(dx, dy) or 1.0
    ux, uy = dx / ln, dy / ln
    px, py = ax + dx * frac, ay + dy * frac
    for along in ALONG:
        for off in OFFSHORE:
            x = px + ux * along + nx * off
            y = py + uy * along + ny * off
            if build_platform(b, clear, x, y, yaw, tag, variant):
                return True
    log(f"no clear spot for platform {tag} off the {name} shore")
    return False


def spawn_lights():
    n = 0
    for label, x, y, z, inten, rad in LIGHTS:
        try:
            a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            c = a.point_light_component
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            c.set_editor_property("intensity", float(inten))
            c.set_editor_property("attenuation_radius", float(rad))
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("temperature", 2900.0)
            c.set_editor_property("cast_shadows", False)
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Lights")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"light {label} not made: {e}")
    count("lights", n)


def clear_old():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def run():
    global WORLD
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    log(f"par_swim_platforms: start (prefix {P}, folder {FOLDER})")
    log("photoreal pass (job 445): same spots/footprint; moved: fenders in to the hull, "
        "table+umbrella to the loungers, board ladder to the stand's +lx side, long towel "
        "centred on each lounger; added: flume trestles + wet bed, tower X-braces, fulcrum "
        "beams, board grip pad, shore mooring piles, umbrella ribs/hub/finial, bollard caps, "
        "flag diagonal, storage box, ladder foot pad; raised: table to dining height, "
        "lounger seat stack, wedge onto its beams")
    build_materials()
    build_meshes()
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors from an earlier run (nothing else is ever destroyed)")
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    made = planned = 0
    for seg in SHORE:
        for frac in FRACS:
            planned += 1
            tag = f"{seg[0]}{planned}"
            if try_site(b, clear, tag, seg, frac, planned):
                made += 1
    parts, inst = b.flush()
    spawn_lights()
    log(f"built {made} of {planned} planned swim platforms in {parts} ISM actors, {inst} instances")
    log(f"skipped spots: {clear.skipped}")
    for key in sorted(CNT):
        log(f"count {key}: {CNT[key]}")
    log("nothing hidden, no existing actor moved or removed; only pspfx_* actors from the previous run destroyed")


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2600:])
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
