"""beach_channel (SWARM.md job 322, label prefix bchcx_, folder City/Beaches/Channel):
Beach clubs (add-only) on the coves where the hills run down into the north-east sea channel
(city_ocean.py): sand beaches, beachside pools with swim-up bars, cabanas, gazebos, daybeds,
fire pits, boardwalk bars.

Ryan (Dec 13, beaches, word for word): "Get some nice beaches with all kinds of nice beach side
pools with bars in the pools and seating area's and gazebos and cabanas and that nice shit on
the beaches."
Job row 322, word for word: "Beach clubs (add-only) on the coves where the hills run down into
the north-east sea channel (city_ocean.py): sand beaches, beachside pools with swim-up bars,
cabanas, gazebos, daybeds, fire pits, boardwalk bars | bchcx_ | City/Beaches/Channel | 324
(PC order) | open"

Governing rules (SWARM.md "Beaches (318-323)", the hangout layer 265-289 and RULES.md city
build-out): 3 to 6 beach clubs along this stretch of shore, never on top of another job's beach
(use Clearance); additions only, destroy only your own prefix first; every spot checked with
city_clear.Clearance before building and claimed after, skip and log anything not clear; no
people, no real brands, invented names, no browns on facades (grey composite boardwalk, cream /
teal / navy canvas, pale stone, black metal). Pools follow the apartment-amenity water rules:
the city's water material, stone pool edges and coping, entry steps and a submerged ledge,
sand that slopes into the water, wet-sand darkening at the waterline, never water hidden inside
a solid deck and never sand floating over open water.

Where (found at run time, nothing guessed in advance): the channel city_ocean.py cut through
the coast hills - heading HC 40 degrees, half width HW 12 degrees plus falloff HF 10 degrees,
radial ramp R0 40000 to R1 47000, sea floor -4550 under water at -3750. The coves are the
falloff slopes on both banks, where the coast terrain runs down through the waterline at
roughly 15-18 degrees off the centreline. Six clubs are planned, alternating banks, centred at
48000, 52000, 58000, 62000, 68000 and 72000 cm along the channel (u in channel coordinates,
v across it), each searched over nearby (u, offset) candidates nearest-first. A candidate is
accepted only when every traced ground sample under its terrace is dry land at least 60 cm
over the water line, the ground range under the terrace is at most 320 cm (so the stone
terrace plinth is a retaining wall, not a tower), the terrace top is at most 1400 cm over the
water, a waterline crossing (ground at or below the water surface) is found in every beach
lane within 3000 cm past the terrace front at a slope of at most 0.45, and both the terrace
and the sand-apron boxes pass Clearance.is_clear. The whole channel shore lies inside
city_clear's coarse bay-water rectangle (x >= 6500), so the Clearance is built with
allow_water=True as coast_houses.py does on the far coast; the traced dry-land and waterline
checks above are what keep every piece out of the water, and the apron stops at the waterline.

Each club (one level stone terrace, deck top = highest traced ground + 8 cm, plinth walls
down past the lowest traced ground):
  * a beachside pool (795 x 1040 cm of open water in stone walls with a coping ring, tiled
    floor, a submerged ledge and dry entry steps) with the bar counter standing at its back
    edge and four stools in the water at the counter - the swim-up bar - plus a back-bar with
    shelves and lit bottles on the grey boardwalk deck behind, under a slatted pergola with
    the club's lit invented-name sign;
  * a wide sand beach: a sand strip on the terrace front, then a sand apron of pitched slabs
    following the traced ground in four lanes down to the waterline, the last stretch wet
    sand, with stone steps from the terrace to the apron at the centre;
  * one curtained cabana with a daybed inside, one gazebo with sofa and armchair, three
    daybeds and three umbrellas in a row on the sand in front of the pool, side tables,
    lanterns, palm and shrub planters, festoon string lights, and a stone fire-pit lounge
    (fire pit, sofa, armchair) at the front corner;
  * a flat stepping-stone path behind the terrace following the traced ground uphill.
Furniture is generated chamfered / lathed meshes (the hang_beach_club.py builders, reused
under this job's prefix) instanced one actor per part and material; terrace walls, pool walls
and steps are stone boxes with coping. New materials and meshes go in
/Game/City/Beaches/Channel; the pool water, warm bulbs, palm mesh and leaf clusters are reused
from main after an existence check. Nothing existing is moved, hidden or re-materialled;
nothing is hidden by this job; the only actors ever destroyed are bchcx_* from a previous run
of this script (destroyed after the reused assets are loaded and the new ones built, so a
failed load leaves the last build standing).

Photoreal pass (job 542, Dec 13): the same six clubs on the same coves, held to the photo bar.
No engine cube is left: every structural box is the generated chamfered block, so edges catch
light instead of reading razor sharp; the pool coping is a bullnosed profile with a drip underside
that overhangs the water; the boardwalk is real 17 cm planks with 1 cm gaps over a dark sub-deck
instead of one box with painted grooves; paving, terrace stone and coping use a procedural
world-space stone grain (flat grey was the biggest giveaway up close); the back-bar glass is lit
from behind with warm LED strips; the stairs have stone nosings. Fixed: the back-path stepping
slabs were 60 cm thick blocks (now 6 cm, 3 cm proud); the
pool's entry steps stood beside the pool instead of inside it; its four stools stood 1.7 m off
the swim-up counter; the fire-pit side table sat in the armchair and the stone ring; two ground
lanterns were buried in the terrace side wall; the
cabana curtains hung on the post line; the pergola slats floated 1.6 cm over their beams; the dry
and wet sand strips overlapped. Nothing else moved; every move is logged at run time.

Run in the live editor (PC session only, after job 324 channel_mansions):
    py "Scripts/beach_channel.py"
Log: beach_channel.txt next to this script. Safe to re-run (destroys only bchcx_* first).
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

P = "bchcx_"
FOLDER = "City/Beaches/Channel"
GAME = "/Game/City/Beaches/Channel"
LOG = os.path.splitext(__file__)[0] + ".txt"
FLIP = True             # triangle winding of generated meshes (same convention as hang_beach_club)

WZ = -3750.0            # bay / channel water surface (city_ocean.py WATER, tower_city_bay WZ)
HC = 40.0               # channel heading, degrees (city_ocean.py)
_DIR = (math.cos(math.radians(HC)), math.sin(math.radians(HC)))       # along the channel
_PERP = (-math.sin(math.radians(HC)), math.cos(math.radians(HC)))     # across it, heading 130

TER_LX0, TER_LX1, TER_LY = -950.0, 800.0, 1400.0   # terrace: lx back..front, ly half-length
MAX_RANGE = 320.0       # max ground range under a terrace (cm)
MAX_OVER_WATER = 1400.0  # terrace top at most this far over the water line
MAX_APRON_SLOPE = 0.45

# reused assets (files checked under unreal/Content/ on this branch before anything is destroyed)
WATER_MAT = "/Game/City/Plazas/M_PLZ_Water"
BULB_WARM = "/Game/City/StreetLife/M_Lifex_BulbWarm"
BLACK_METAL = "/Game/Materials/Exterior/M_Ext_Black"
STEEL = "/Game/City/StreetLife/M_Lifex_BrushedSteel"
LEAF_A_MAT = "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"
LEAF_B_MAT = "/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime"
LEAF_A = "/Game/Bay/ParkDetail/SM_ParkX_LeafA"
LEAF_B = "/Game/Bay/ParkDetail/SM_ParkX_LeafB"
PALM = "/Game/Exterior/Props/SM_ext_palm"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

L = []
CNT = {}
TEXTS = []              # (label, text, x, y, z, yaw, size) spawned after the batch flush
LIGHTS = []             # (label, x, y, z, candela, radius, (r, g, b))
MESH = {}
MAT = {}


def log(msg):
    L.append(str(msg))


def note(msg):
    """A pass fix or move, logged once even though it happens in every club."""
    if msg not in NOTES:
        NOTES.add(msg)
        log(msg)


NOTES = set()


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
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
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(label if label.startswith(P) else P + label)   # first: a failure below still leaves a bchcx_ actor to clean up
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by part key (one mesh + one material per key) and flushes to ISM actors."""

    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat, t, shadow=True):
        e = self.q.setdefault(key, [sm, mat, [], shadow])
        if e[0] is not sm and e[0] != sm:
            raise ValueError(f"bchcx part {key} mixes meshes")
        if e[1] is not mat:
            raise ValueError(f"bchcx part {key} mixes materials")
        e[2].append(t)

    def snapshot(self):
        return {k: len(v[2]) for k, v in self.q.items()}

    def rollback(self, snap):
        for k in list(self.q):
            if k not in snap:
                del self.q[k]
            else:
                del self.q[k][2][snap[k]:]

    def flush(self):
        n = 0
        for key in sorted(self.q):
            sm, mat, ts, shadow = self.q[key]
            if not ts:
                continue
            ism_actor(P + key, sm, [mat] if mat is not None else [], ts, shadow)
            n += len(ts)
        k = len([1 for v in self.q.values() if v[2]])
        self.q = {}
        return k, n


# ------------------------------------------------------------------ generated meshes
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
        if _dot(_cross(_sub(face[1], face[0]), _sub(face[2], face[0])), _sub(c, (0.0, 0.0, 0.0))) < 0:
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


def chamfer_rect(hw, hh, c):
    """Chamfered rectangle profile [(x, z), ...] half-width hw, half-height hh, chamfer c."""
    return [(-hw + c, -hh), (hw - c, -hh), (hw, -hh + c), (hw, hh - c),
            (hw - c, hh), (-hw + c, hh), (-hw, hh - c), (-hw, -hh + c)]


def extrude_y(profile, y_half=50.0):
    """Extrude a profile [(x, z), ...] along y from -y_half to +y_half, centred. End caps are fans."""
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
        verts.append((0.0, yv, 0.0))
        ring = [2 * i + end for i in range(n)]
        for i in range(n):
            j = (i + 1) % n
            tris.append((base, ring[j], ring[i]) if end == 0 else (base, ring[i], ring[j]))
    return verts, tris


def coping_profile():
    """Pool-coping cross-section in the x-z plane, centred on the origin: x -23 (water side)
    to +20 (deck side), z -3.5 .. +3.5. Flat top, bullnosed deck-side edge, eased water-side
    edge and a drip-eased underside so the lip reads from below as well as above."""
    return [(-23.0, -3.5), (20.0, -3.5), (20.0, 0.0), (18.5, 2.2), (16.0, 3.5),
            (-18.0, 3.5), (-21.0, 2.0), (-23.0, -0.5)]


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


def tube_geometry(r=2.5, length=100.0, sides=16):
    """Capped round tube along y, centred (foot rails, wires)."""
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


def build_mesh(name, verts, tris, centre_of):
    """A static mesh asset GAME/name from raw triangles, wound away from centre_of(centroid)."""
    path = f"{GAME}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, GAME, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError(f"could not create mesh {path}")
    uvs = [(0.0, 0.0)] * len(verts)
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(verts))
    d.reserve_new_vertex_instances(len(verts))
    d.reserve_new_triangles(len(tris))
    vi = []
    for (x, y, z), (u, v) in zip(verts, uvs):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(float(x), float(y), float(z)))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(float(u), float(v)), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in tris:
        pa, pb, pc = verts[a], verts[b], verts[c]
        u = _sub(pb, pa)
        v = _sub(pc, pa)
        nrm = _cross(u, v)
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        o = centre_of(cen)
        if _dot(nrm, _sub(cen, o)) < 0.0:
            b, c = c, b
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def build_meshes():
    origin = lambda c: (0.0, 0.0, 0.0)       # noqa: E731
    zaxis = lambda c: (0.0, 0.0, c[2])       # noqa: E731
    specs = [
        ("SM_Bchcx_Block", lambda: chamfer_box(50.0, 50.0, 50.0, 1.0), origin),
        ("SM_Bchcx_Plank", lambda: chamfer_box(195.0, 8.5, 1.25, 0.2), origin),
        ("SM_Bchcx_Coping", lambda: extrude_y(coping_profile(), 50.0), origin),
        ("SM_Bchcx_Slab", lambda: chamfer_box(50.0, 50.0, 3.0, 1.2), origin),
        ("SM_Bchcx_Cushion", lambda: chamfer_box(90.0, 42.0, 11.0, 5.0), origin),
        ("SM_Bchcx_CushionSq", lambda: chamfer_box(30.0, 30.0, 10.0, 4.0), origin),
        ("SM_Bchcx_BackCush", lambda: chamfer_box(11.0, 90.0, 30.0, 5.0), origin),
        ("SM_Bchcx_Headboard", lambda: chamfer_box(10.0, 55.0, 55.0, 4.0), origin),
        ("SM_Bchcx_Fin", lambda: chamfer_box(3.0, 7.0, 55.0, 2.0), origin),
        ("SM_Bchcx_Stone", lambda: chamfer_box(42.0, 28.0, 16.0, 7.0), origin),
        ("SM_Bchcx_Curtain", lambda: chamfer_box(2.0, 140.0, 75.0, 1.5), origin),
        ("SM_Bchcx_GlassPanel", lambda: chamfer_box(1.5, 50.0, 40.0, 0.5), origin),
        ("SM_Bchcx_SignPanel", lambda: chamfer_box(4.0, 500.0, 35.0, 2.0), origin),
        ("SM_Bchcx_Arm", lambda: chamfer_box(45.0, 4.0, 27.0, 3.0), origin),
        ("SM_Bchcx_Beam", lambda: extrude_y(chamfer_rect(10.0, 6.0, 2.0), 50.0), origin),
        ("SM_Bchcx_Slat", lambda: extrude_y(chamfer_rect(9.0, 1.5, 0.7), 50.0), origin),
        ("SM_Bchcx_BarBase", lambda: extrude_y(chamfer_rect(30.0, 55.0, 3.0), 50.0), origin),
        ("SM_Bchcx_Cabinet", lambda: extrude_y(chamfer_rect(20.0, 45.0, 2.0), 50.0), origin),
        ("SM_Bchcx_SofaBase", lambda: extrude_y(chamfer_rect(47.5, 19.0, 4.0), 50.0), origin),
        ("SM_Bchcx_BedBase", lambda: extrude_y(chamfer_rect(50.0, 7.0, 2.0), 105.0), origin),
        ("SM_Bchcx_PWall", lambda: extrude_y(chamfer_rect(4.0, 22.5, 1.5), 50.0), origin),
        ("SM_Bchcx_SofaBack", lambda: chamfer_box(9.0, 110.0, 42.0, 4.0), origin),
        ("SM_Bchcx_Tube", lambda: tube_geometry(2.5, 100.0, 16), origin),
        ("SM_Bchcx_Post", lambda: lathe([(5.0, 0.0), (5.0, 3.0), (3.8, 5.0), (3.4, 12.0),
                                         (3.0, 90.0), (3.6, 95.0), (2.2, 100.0)], 14), zaxis),
        ("SM_Bchcx_Disc", lambda: lathe([(1.0, 0.0), (40.0, 0.0), (46.0, 2.0), (46.0, 5.0),
                                         (40.0, 7.0), (1.0, 7.0)], 20), zaxis),
        ("SM_Bchcx_Bowl", lambda: lathe([(4.0, 0.0), (22.0, 1.0), (36.0, 8.0), (43.0, 18.0),
                                         (44.0, 24.0), (8.0, 26.0)], 20), zaxis),
        ("SM_Bchcx_Flame", lambda: lathe([(4.0, 0.0), (9.0, 8.0), (10.0, 24.0), (6.0, 44.0),
                                          (2.0, 60.0), (1.0, 64.0)], 14), zaxis),
        ("SM_Bchcx_Bulb", lambda: lathe([(1.2, -6.0), (3.2, -3.0), (3.6, 1.0), (2.4, 4.0),
                                         (1.2, 6.0)], 12), origin),
        ("SM_Bchcx_Bottle", lambda: lathe([(3.2, 0.0), (3.2, 15.0), (2.8, 19.0), (1.5, 24.0),
                                           (1.5, 29.0), (2.1, 30.0), (2.1, 32.0)], 12), zaxis),
        ("SM_Bchcx_Canopy", lambda: lathe([(110.0, 0.0), (98.0, 5.0), (68.0, 19.0), (32.0, 31.0),
                                           (7.0, 37.0), (2.5, 40.0)], 24), zaxis),
    ]
    for name, data, centre_of in specs:
        verts, tris = data()
        if not verts or not tris:
            raise RuntimeError(f"mesh {name} generated no triangles")
        key = name.replace("SM_Bchcx_", "").lower()
        MESH[key] = build_mesh(name, verts, tris, centre_of)
        log(f"mesh {name}: {len(verts)} verts, {len(tris)} tris")
    bump("meshes", len(MESH))


# ------------------------------------------------------------------ materials
_pos = [0]


def _node(m, cls, props=None, **ins):
    _pos[0] += 1
    e = mel.create_material_expression(m, cls, -1400 + (_pos[0] % 12) * 130, (_pos[0] // 12) * 130)
    for k, v in (props or {}).items():
        e.set_editor_property(k, v)
    for pin, v in ins.items():
        pn = "" if pin in ("Input", "VectorInput") else pin
        if isinstance(v, (int, float)):
            c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
            c.set_editor_property("r", float(v))
            mel.connect_material_expressions(c, "", e, pn)
        elif isinstance(v, tuple):
            mel.connect_material_expressions(v[0], v[1], e, pn)
        else:
            mel.connect_material_expressions(v, "", e, pn)
    return e


def _const3(m, r, g, b):
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -1500, _pos[0] * 20)
    e.set_editor_property("constant", unreal.LinearColor(float(r), float(g), float(b), 1.0))
    return e


def _const(m, v):
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
    e.set_editor_property("r", float(v))
    return e


def _custom(m, code, out_n, **ins):
    e = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -700, _pos[0] * 20)
    _pos[0] += 1
    e.set_editor_property("code", code)
    e.set_editor_property("output_type", {1: unreal.CustomMaterialOutputType.CMOT_FLOAT1,
                                          3: unreal.CustomMaterialOutputType.CMOT_FLOAT3,
                                          4: unreal.CustomMaterialOutputType.CMOT_FLOAT4}[out_n])
    lst = []
    for k in ins:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", k)
        lst.append(ci)
    e.set_editor_property("inputs", lst)
    for k, v in ins.items():
        ok = mel.connect_material_expressions(v[0], v[1], e, k) if isinstance(v, tuple) \
            else mel.connect_material_expressions(v, "", e, k)
        if not ok:
            log(f"custom material: input {k} did not connect")
    return e


def make_mat(name, rgb, rough=0.8, metal=0.0, emit=0.0):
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
    mel.connect_material_property(_const3(m, rgb[0], rgb[1], rgb[2]), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(
            _const3(m, rgb[0] * emit, rgb[1] * emit, rgb[2] * emit), "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


SAND_NOISE = """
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

SAND_CODE = SAND_NOISE.replace("SCALE", "0.045") + """
float3 pg = WP * 0.6;
float grain = frac(sin(dot(floor(pg), float3(12.9898, 78.233, 37.719))) * 43758.5453);
float3 col = float3(0.50, 0.42, 0.28) * (0.84 + 0.32 * n) * (0.93 + 0.14 * grain);
float fleck = frac(sin(dot(floor(WP * 1.4), float3(31.7, 11.3, 57.1))) * 24634.63);
col = lerp(col, col * 0.55, step(0.965, fleck));
col = lerp(col, col * 1.18, step(fleck, 0.03));
return float4(saturate(col), 0.96);
"""


def make_sand():
    name = "M_Bchcx_Sand"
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
        log(f"sand material: used_with_instanced_static_meshes not set ({e})")
    wp = _node(m, unreal.MaterialExpressionWorldPosition)
    c = _custom(m, SAND_CODE, 4, WP=wp)
    rgb = _node(m, unreal.MaterialExpressionComponentMask,
                {"r": True, "g": True, "b": True, "a": False}, Input=c)
    rough = _node(m, unreal.MaterialExpressionComponentMask,
                  {"r": False, "g": False, "b": False, "a": True}, Input=c)
    mel.connect_material_property(rgb, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(rough, "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, 0.0), "", MP.MP_METALLIC)
    mel.recompile_material(m)
    return m


STONE_TAIL = """
float3 col = BASE * (0.86 + 0.28 * n);
float speck = frac(sin(dot(floor(WP * 2.4), float3(12.9898, 78.233, 37.719))) * 43758.5453);
col = lerp(col, col * 1.22, step(speck, 0.02));
col = lerp(col, col * 0.82, step(0.985, speck));
return float4(saturate(col), ROUGH);
"""


def make_stone(name, rgb, rough, scale=0.03):
    """A stone / paving material with a world-space grain and fine speckle, so a big flat
    surface reads as stone up close instead of one shade of grey."""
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
    wp = _node(m, unreal.MaterialExpressionWorldPosition)
    c = _custom(m, SAND_NOISE.replace("SCALE", f"{scale:.4f}") + STONE_TAIL, 4,
                WP=wp, BASE=_const3(m, rgb[0], rgb[1], rgb[2]), ROUGH=_const(m, rough))
    col = _node(m, unreal.MaterialExpressionComponentMask,
                {"r": True, "g": True, "b": True, "a": False}, Input=c)
    rgh = _node(m, unreal.MaterialExpressionComponentMask,
                {"r": False, "g": False, "b": False, "a": True}, Input=c)
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(rgh, "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, 0.0), "", MP.MP_METALLIC)
    mel.recompile_material(m)
    return m


def reuse_or_make(key, path, fallback_name, rgb, rough, metal=0.0, emit=0.0):
    if path and unreal.EditorAssetLibrary.does_asset_exist(path):
        mat = unreal.load_asset(path)
        if mat is not None:
            MAT[key] = mat
            bump("materials_reused")
            return mat
    log(f"material {key}: {path} missing or unreadable, making {fallback_name}")
    MAT[key] = make_mat(fallback_name, rgb, rough, metal, emit)
    bump("materials_made")
    return MAT[key]


def build_materials():
    """Reuse first, make the rest in GAME. Runs before anything is destroyed: a missing reused
    asset stops the run with the previous build intact (RULES checklist item 8)."""
    for path, what in ((WATER_MAT, "pool water material"), (PALM, "palm mesh"),
                       (LEAF_A, "leaf cluster A"), (LEAF_B, "leaf cluster B")):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing {what}: {path}")
    MAT["water"] = unreal.load_asset(WATER_MAT)
    if MAT["water"] is None:
        raise RuntimeError(f"pool water material would not load: {WATER_MAT}")
    bump("materials_reused")
    MAT["sand"] = make_sand()
    bump("materials_made")
    specs = {   # key: (fallback name, rgb linear, rough, metal, emit)
        "sand_wet": ("M_Bchcx_SandWet", (0.21, 0.17, 0.11), 0.35, 0.0, 0.0),
        "pool_tile": ("M_Bchcx_PoolTile", (0.35, 0.55, 0.55), 0.35, 0.0, 0.0),
        "deck_grey": ("M_Bchcx_DeckGrey", (0.25, 0.26, 0.27), 0.80, 0.0, 0.0),
        "canvas_white": ("M_Bchcx_CanvasWhite", (0.80, 0.79, 0.74), 0.90, 0.0, 0.0),
        "canvas_teal": ("M_Bchcx_CanvasTeal", (0.02, 0.23, 0.26), 0.88, 0.0, 0.0),
        "canvas_navy": ("M_Bchcx_CanvasNavy", (0.015, 0.035, 0.10), 0.88, 0.0, 0.0),
        "cushion_white": ("M_Bchcx_CushionWhite", (0.83, 0.82, 0.79), 0.92, 0.0, 0.0),
        "cushion_teal": ("M_Bchcx_CushionTeal", (0.02, 0.19, 0.21), 0.92, 0.0, 0.0),
        "cushion_navy": ("M_Bchcx_CushionNavy", (0.02, 0.04, 0.10), 0.92, 0.0, 0.0),
        "pillow_coral": ("M_Bchcx_PillowCoral", (0.58, 0.17, 0.11), 0.90, 0.0, 0.0),
        "towel_white": ("M_Bchcx_TowelWhite", (0.86, 0.85, 0.82), 0.95, 0.0, 0.0),
        "grey_base": ("M_Bchcx_GreyBase", (0.30, 0.30, 0.31), 0.80, 0.0, 0.0),
        "dark_panel": ("M_Bchcx_DarkPanel", (0.018, 0.022, 0.028), 0.45, 0.25, 0.0),
        "white_paint": ("M_Bchcx_WhitePaint", (0.76, 0.76, 0.75), 0.55, 0.0, 0.0),
        "soil": ("M_Bchcx_Soil", (0.028, 0.026, 0.024), 0.98, 0.0, 0.0),
        "coal": ("M_Bchcx_Coal", (0.014, 0.014, 0.015), 0.90, 0.0, 0.0),
        "flame_o": ("M_Bchcx_FlameOrange", (1.0, 0.36, 0.05), 0.40, 0.0, 3.0),
        "flame_y": ("M_Bchcx_FlameYellow", (1.0, 0.72, 0.25), 0.40, 0.0, 4.0),
        "bottle_teal": ("M_Bchcx_BottleTeal", (0.02, 0.13, 0.10), 0.15, 0.0, 0.7),
        "bottle_amber": ("M_Bchcx_BottleAmber", (0.30, 0.12, 0.02), 0.15, 0.0, 0.7),
        "bottle_white": ("M_Bchcx_BottleWhite", (0.55, 0.54, 0.50), 0.20, 0.0, 0.4),
        "led_warm": ("M_Bchcx_LedWarm", (1.0, 0.62, 0.30), 0.40, 0.0, 6.0),
        "glass": ("M_Bchcx_Glass", (0.03, 0.10, 0.12), 0.08, 0.4, 0.0),
        "glass_lit": ("M_Bchcx_GlassLit", (1.0, 0.55, 0.22), 0.55, 0.0, 1.1),
    }
    for key, (nm, rgb, rough, metal, emit) in specs.items():
        MAT[key] = make_mat(nm, rgb, rough, metal, emit)
        bump("materials_made")
    # the big stone surfaces get a procedural grain: flat grey is the up-close giveaway
    MAT["paving"] = make_stone("M_Bchcx_Paving", (0.62, 0.62, 0.60), 0.85, scale=0.035)
    MAT["stone_grey"] = make_stone("M_Bchcx_StoneGrey", (0.45, 0.46, 0.47), 0.70, scale=0.03)
    MAT["coping"] = make_stone("M_Bchcx_Coping", (0.74, 0.73, 0.70), 0.55, scale=0.05)
    bump("materials_made", 3)
    reuse_or_make("black", BLACK_METAL, "M_Bchcx_Black", (0.012, 0.012, 0.013), 0.35, 0.4)
    reuse_or_make("steel", STEEL, "M_Bchcx_Steel", (0.56, 0.56, 0.57), 0.32, 1.0)
    reuse_or_make("bulb", BULB_WARM, "M_Bchcx_BulbWarm", (1.0, 0.78, 0.5), 0.4, 0.0, 10.0)
    reuse_or_make("leaf_a", LEAF_A_MAT, "M_Bchcx_LeafA", (0.05, 0.11, 0.04), 0.75)
    reuse_or_make("leaf_b", LEAF_B_MAT, "M_Bchcx_LeafB", (0.06, 0.12, 0.04), 0.75)
    log("materials: %d made in %s, %d reused from main" % (CNT.get("materials_made", 0), GAME,
                                                          CNT.get("materials_reused", 0)))


# ------------------------------------------------------------------ local frame
class Frame:
    """Local frame: lx forward (toward the channel water), ly left along the shore,
    lz up from the terrace deck top (oz, set to the traced deck height)."""

    def __init__(self, bt, ox, oy, oz, yaw, rng):
        self.b, self.ox, self.oy, self.oz, self.yaw, self.rng = bt, ox, oy, oz, yaw, rng
        self.key = ""
        self.place_name = ""
        self.glo = oz          # lowest ground under the terrace (world z)
        self.apron = {}        # ly lane -> [(lx, ground z), ...] down to the waterline
        self.back_path = []    # [(lx, ground z), ...] behind the terrace

    def at(self, lx, ly):
        r = math.radians(self.yaw)
        return (self.ox + math.cos(r) * lx - math.sin(r) * ly,
                self.oy + math.sin(r) * lx + math.cos(r) * ly)

    def at3(self, lx, ly, lz):
        x, y = self.at(lx, ly)
        return (x, y, self.oz + lz)

    def put(self, key, mesh, mat, lx, ly, lz, dyaw=0.0, sx=1.0, sy=None, sz=None,
            pitch=0.0, roll=0.0, shadow=True):
        """lz is the mesh centre height for centred meshes, the base height for base-origin meshes
        (post, disc, bowl, flame, bottle). Positive pitch raises local +x."""
        x, y = self.at(lx, ly)
        self.b.add(key, mesh, mat,
                   xform(x, y, self.oz + lz, yaw=self.yaw + dyaw, sx=sx, sy=sy, sz=sz,
                         pitch=pitch, roll=roll), shadow)


def cube(f, mat_key, lx, ly, z0, sx, sy, sz, dyaw=0.0, shadow=True):
    """A stone / structural box from local z0 up sz, centred at (lx, ly). The mesh is the
    chamfered unit block, so every edge takes light like real stone (no engine cube)."""
    if min(sx, sy, sz) < 0.5:
        return
    f.b.add(f"cube_{mat_key}", MESH["block"], MAT[mat_key],
            xform(*f.at3(lx, ly, z0 + sz / 2.0), yaw=f.yaw + dyaw,
                  sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0), shadow)


def seg_post(f, key, mat, p0, p1, r_scale):
    """A post-mesh segment from local p0 to p1 (both (lx, ly, lz)); the post base sits at p0."""
    a = f.at3(*p0)
    b = f.at3(*p1)
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1.0:
        return
    pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
    yaw = math.degrees(math.atan2(dy, dx))
    f.b.add(key, MESH["post"], mat,
            xform(a[0], a[1], a[2], yaw=yaw, sx=r_scale, sy=r_scale, sz=ln / 100.0, pitch=pitch))


def rot2(facing_deg, u, v):
    """Rotate a sofa-local offset (u forward, v left) by facing_deg in the frame plane."""
    r = math.radians(facing_deg)
    return u * math.cos(r) - v * math.sin(r), u * math.sin(r) + v * math.cos(r)


def add_text(f, label, text, lx, ly, lz, size):
    x, y = f.at(lx, ly)
    TEXTS.append((label, text, x, y, f.oz + lz, f.yaw, size))
    bump("signs")


def add_light(f, label, lx, ly, lz, cd, radius, color=(255, 190, 130)):
    x, y = f.at(lx, ly)
    LIGHTS.append((label, x, y, f.oz + lz, cd, radius, color))
    bump("lights")


# ------------------------------------------------------------------ shared pieces
def planter(f, lx, ly, dyaw, kind):
    """A grey planter box 160 (v) x 60 (u) x 45 high with soil; kind 'shrub' or 'palm'."""
    def at(u, v):
        a, b = rot2(dyaw, u, v)
        return lx + a, ly + b
    for sgn in (-1.0, 1.0):
        x, y = at(sgn * 26.0, 0.0)
        f.put("planter_wall", MESH["pwall"], MAT["grey_base"], x, y, 21.5, dyaw=dyaw, sx=1.0, sy=1.6, sz=1.0)
        x, y = at(0.0, sgn * 76.0)
        f.put("planter_wall", MESH["pwall"], MAT["grey_base"], x, y, 21.5, dyaw=dyaw + 90.0, sx=1.0, sy=0.44, sz=1.0)
    f.put("planter_soil", MESH["slab"], MAT["soil"], lx, ly, 40.0, dyaw=dyaw, sx=0.44, sy=1.52, sz=0.25, shadow=False)
    bump("planters")
    if kind == "palm":
        s = f.rng.uniform(0.82, 0.98)
        x, y = f.at(lx, ly)
        f.b.add("palm", PALM, None, xform(x, y, f.oz + 38.0, yaw=f.rng.uniform(0.0, 360.0), sx=s, sy=s, sz=s))
        bump("palms")
        x, y = at(0.0, 52.0)
        f.b.add("shrub_b", LEAF_B, MAT["leaf_b"], xform(x, y, f.oz + 78.0, yaw=f.rng.uniform(0.0, 360.0),
                                                        sx=1.25, sy=1.25, sz=1.05))
        bump("shrubs")
    else:
        for v, mesh, mat, key in ((-38.0, LEAF_A, MAT["leaf_a"], "shrub_a"), (0.0, LEAF_B, MAT["leaf_b"], "shrub_b"),
                                  (38.0, LEAF_A, MAT["leaf_a"], "shrub_a")):
            x, y = at(0.0, v)
            s = f.rng.uniform(1.35, 1.7)
            f.b.add(key, mesh, mat, xform(x, y, f.oz + 72.0, yaw=f.rng.uniform(0.0, 360.0), sx=s, sy=s, sz=s * 0.82))
            bump("shrubs")


def lantern_ground(f, lx, ly):
    f.put("lantern_base", MESH["disc"], MAT["black"], lx, ly, -1.0, sx=0.7, sy=0.7, sz=1.0)
    f.put("lantern_bulb", MESH["bulb"], MAT["bulb"], lx, ly, 14.0, sx=1.5, sy=1.5, sz=1.5, shadow=False)
    f.put("lantern_cap", MESH["disc"], MAT["black"], lx, ly, 24.0, sx=0.7, sy=0.7, sz=1.0)
    bump("lanterns")


def side_table(f, lx, ly, with_bottle=True):
    f.put("table_base", MESH["disc"], MAT["black"], lx, ly, -1.0, sx=0.85, sy=0.85, sz=1.0)
    f.put("table_post", MESH["post"], MAT["black"], lx, ly, 4.0, sx=0.9, sy=0.9, sz=0.5)
    f.put("table_top", MESH["disc"], MAT["coping"], lx, ly, 54.0, sx=0.85, sy=0.85, sz=1.0)
    bump("side_tables")
    if with_bottle:
        f.put("bottle_counter", MESH["bottle"], MAT["bottle_teal"], lx + 8.0, ly - 6.0, 61.5,
              dyaw=f.rng.uniform(0.0, 360.0), sx=0.9, sy=0.9, sz=0.9, shadow=False)
        bump("bottles")


def umbrella(f, lx, ly, canopy_mat, canopy_key):
    f.put("umbrella_base", MESH["disc"], MAT["grey_base"], lx, ly, -1.0, sx=1.6, sy=1.6, sz=1.4)
    f.put("umbrella_pole", MESH["post"], MAT["white_paint"], lx, ly, -2.0, sx=1.3, sy=1.3, sz=2.35)
    f.put(canopy_key, MESH["canopy"], canopy_mat, lx, ly, 228.0, sx=1.15, sy=1.15, sz=1.0)
    f.put("umbrella_finial", MESH["bulb"], MAT["white_paint"], lx, ly, 272.0, sx=0.7, sy=0.7, sz=0.7, shadow=False)
    bump("umbrellas")


def daybed(f, lx, ly, cushion_mat, cushion_key, pillow_mat, pillow_key):
    """Daybed centred at (lx, ly): head at -lx, feet at +lx."""
    for a in (-80.0, 80.0):
        for b in (-42.0, 42.0):
            f.put("bed_leg", MESH["fin"], MAT["black"], lx + a, ly + b, 13.0, sx=1.2, sy=1.2, sz=30.0 / 110.0)
    f.put("bed_base", MESH["bedbase"], MAT["grey_base"], lx, ly, 35.5, dyaw=90.0, sx=1.1, sy=1.0, sz=1.0)
    for a in (-80.0, -40.0, 0.0, 40.0, 80.0):
        f.put("bed_slat", MESH["slat"], MAT["white_paint"], lx + a, ly, 44.5, sx=1.0, sy=1.05, sz=1.0)
    f.put(cushion_key, MESH["cushion"], cushion_mat, lx, ly, 57.5, dyaw=90.0, sx=0.95, sy=1.0, sz=1.0)
    f.put(pillow_key, MESH["cushionsq"], pillow_mat, lx - 58.0, ly, 79.0, dyaw=90.0, sx=0.9, sy=0.9, sz=0.9)
    for b in (-45.0, 45.0):
        f.put("bed_headpost", MESH["fin"], MAT["black"], lx - 108.0, ly + b, 48.0, sx=1.2, sy=1.2, sz=100.0 / 110.0)
    f.put("bed_headboard", MESH["headboard"], MAT["grey_base"], lx - 100.0, ly, 75.0, sx=1.0, sy=1.0, sz=1.0)
    f.put("bed_towel", MESH["slab"], MAT["towel_white"], lx + 42.0, ly, 69.5, sx=0.55, sy=0.8, sz=0.3, shadow=False)
    bump("daybeds")


def cabana(f, cx, cy, roof_mat, roof_key, curtain_mat, curtain_key, cushion_mat, cushion_key,
           pillow_mat, pillow_key):
    for a in (-105.0, 105.0):
        for b in (-125.0, 125.0):
            f.put("cabana_post", MESH["post"], MAT["white_paint"], cx + a, cy + b, -2.0,
                  sx=1.8, sy=1.8, sz=2.55)
    for a in (-105.0, 105.0):
        f.put("cabana_beam_y", MESH["beam"], MAT["white_paint"], cx + a, cy, 258.0, sx=1.4, sy=2.9, sz=1.4)
    for b in (-125.0, 125.0):
        f.put("cabana_beam_x", MESH["beam"], MAT["white_paint"], cx, cy + b, 254.0, dyaw=90.0, sx=1.4, sy=1.82, sz=1.4)
    f.put(roof_key, MESH["slab"], roof_mat, cx, cy, 265.0, sx=2.5, sy=3.1, sz=1.0)
    for a in (-125.0, 125.0):              # fabric valance hanging under the roof edge
        f.put("cabana_valance", MESH["slab"], roof_mat, cx + a, cy, 257.0, sx=0.04, sy=3.1, sz=1.7, shadow=False)
    for b in (-155.0, 155.0):              # 0.5 lower, so the corner overlaps are not coplanar
        f.put("cabana_valance", MESH["slab"], roof_mat, cx, cy + b, 256.5, sx=2.5, sy=0.04, sz=1.7, shadow=False)
    bump("cabana_valances")
    note("cabana curtains moved 10 cm inside the posts (they hung on the post line)")
    f.put(curtain_key, MESH["curtain"], curtain_mat, cx - 95.0, cy, 141.0, sx=1.0, sy=0.86, sz=1.47)
    for b in (-115.0, 115.0):
        f.put(curtain_key, MESH["curtain"], curtain_mat, cx, cy + b, 141.0, dyaw=90.0, sx=1.0, sy=0.75, sz=1.47)
    f.put("cabana_lantern_wire", MESH["fin"], MAT["black"], cx + 105.0, cy, 234.0, sx=0.4, sy=0.4, sz=0.3, shadow=False)
    f.put("cabana_lantern", MESH["bulb"], MAT["bulb"], cx + 105.0, cy, 212.0, sx=1.3, sy=1.3, sz=1.3, shadow=False)
    daybed(f, cx + 15.0, cy, cushion_mat, cushion_key, pillow_mat, pillow_key)
    bump("cabanas")


def sofa(f, lx, ly, facing):
    """220 cm sofa at (lx, ly) facing `facing` degrees in the frame plane (0 = +lx, toward the water)."""
    def at(u, v):
        a, b = rot2(facing, u, v)
        return lx + a, ly + b
    for a in (-35.0, 35.0):
        for b in (-85.0, 85.0):
            x, y = at(a, b)
            f.put("sofa_leg", MESH["fin"], MAT["black"], x, y, 13.0, dyaw=facing, sx=1.2, sy=1.2, sz=30.0 / 110.0)
    x, y = at(-50.0, 0.0)
    f.put("sofa_backpanel", MESH["sofaback"], MAT["grey_base"], x, y, 70.0, dyaw=facing, sx=1.0, sy=1.0, sz=1.0)
    x, y = at(0.0, 0.0)
    f.put("sofa_base", MESH["sofabase"], MAT["grey_base"], x, y, 47.5, dyaw=facing, sx=1.0, sy=2.2, sz=1.0)
    x, y = at(5.0, 0.0)
    f.put("cushion_white", MESH["cushion"], MAT["cushion_white"], x, y, 78.0, dyaw=facing + 90.0, sx=1.22, sy=1.05, sz=1.0)
    for b in (-55.0, 55.0):
        x, y = at(-28.0, b)
        f.put("backcush_white", MESH["backcush"], MAT["cushion_white"], x, y, 117.0, dyaw=facing, sx=1.0, sy=0.58, sz=1.0)
    for b in (-106.0, 106.0):
        x, y = at(0.0, b)
        f.put("sofa_arm", MESH["arm"], MAT["grey_base"], x, y, 55.0, dyaw=facing, sx=1.0, sy=1.0, sz=1.0)
    x, y = at(-12.0, 68.0)
    f.put("pillow_coral", MESH["cushionsq"], MAT["pillow_coral"], x, y, 99.0, dyaw=facing + 90.0, sx=0.95, sy=0.95, sz=0.95)
    x, y = at(-12.0, -68.0)
    f.put("pillow_teal", MESH["cushionsq"], MAT["cushion_teal"], x, y, 99.0, dyaw=facing + 90.0, sx=0.95, sy=0.95, sz=0.95)
    bump("sofas")


def armchair(f, lx, ly, facing):
    """105 cm armchair at (lx, ly) facing `facing`; footprint 84 deep x 105 wide."""
    def at(u, v):
        a, b = rot2(facing, u, v)
        return lx + a, ly + b
    for a in (-28.0, 28.0):
        for b in (-38.0, 38.0):
            x, y = at(a, b)
            f.put("chair_leg", MESH["fin"], MAT["black"], x, y, 13.0, dyaw=facing, sx=1.2, sy=1.2, sz=30.0 / 110.0)
    x, y = at(-42.0, 0.0)
    f.put("chair_backpanel", MESH["sofaback"], MAT["grey_base"], x, y, 70.0, dyaw=facing, sx=1.0, sy=0.48, sz=1.0)
    x, y = at(0.0, 0.0)
    f.put("chair_base", MESH["sofabase"], MAT["grey_base"], x, y, 47.5, dyaw=facing, sx=0.85, sy=1.05, sz=1.0)
    x, y = at(4.0, 0.0)
    f.put("cushion_white", MESH["cushion"], MAT["cushion_white"], x, y, 78.0, dyaw=facing + 90.0, sx=0.52, sy=0.95, sz=1.0)
    x, y = at(-24.0, 0.0)
    f.put("backcush_white", MESH["backcush"], MAT["cushion_white"], x, y, 117.0, dyaw=facing, sx=1.0, sy=0.5, sz=1.0)
    for b in (-48.0, 48.0):
        x, y = at(0.0, b)
        f.put("chair_arm", MESH["arm"], MAT["grey_base"], x, y, 55.0, dyaw=facing, sx=0.85, sy=1.0, sz=1.0)
    x, y = at(-10.0, 0.0)
    f.put("pillow_teal", MESH["cushionsq"], MAT["cushion_teal"], x, y, 99.0, dyaw=facing + 90.0, sx=0.85, sy=0.85, sz=0.85)
    bump("armchairs")


def string_lights(f, corners, pole_h=320.0):
    """String-light poles at the (lx, ly) corners, sagging wires looped corner to corner, warm bulbs."""
    tops = []
    for (lx, ly) in corners:
        f.put("string_pole", MESH["post"], MAT["black"], lx, ly, -2.0, sx=1.4, sy=1.4, sz=pole_h / 100.0)
        f.put("string_base", MESH["disc"], MAT["black"], lx, ly, -1.0, sx=0.7, sy=0.7, sz=1.0)
        tops.append((lx, ly, pole_h - 5.0))
        bump("string_poles")
    for i in range(len(tops)):
        ax, ay, az = tops[i]
        bx, by, bz = tops[(i + 1) % len(tops)]
        span = math.hypot(bx - ax, by - ay)
        sag = min(38.0, span * 0.045)
        pts = []
        for k in range(5):
            t = k / 4.0
            pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, az - sag * math.sin(math.pi * t)))
        for k in range(4):
            seg_post(f, "string_wire", MAT["black"], pts[k], pts[k + 1], 0.35)
            bump("string_wires")
        for t in (0.16, 0.34, 0.5, 0.66, 0.84):
            wx, wy = ax + (bx - ax) * t, ay + (by - ay) * t
            wz = az - sag * math.sin(math.pi * t)
            f.put("string_bulb", MESH["bulb"], MAT["bulb"], wx, wy, wz - 6.0, sx=0.85, sy=0.85, sz=0.85, shadow=False)
            bump("string_bulbs")


def fire_pit_at(f, cx, cy):
    """A stone-ringed fire pit centred at frame (cx, cy)."""
    for i in range(9):
        phi = 2.0 * math.pi * i / 9.0
        lx, ly = cx + 85.0 * math.cos(phi), cy + 85.0 * math.sin(phi)
        s = f.rng.uniform(0.9, 1.2)
        f.put("fire_stone", MESH["stone"], MAT["coping"], lx, ly, 14.0,
              dyaw=math.degrees(phi) + 90.0, sx=s, sy=s, sz=s * f.rng.uniform(0.85, 1.1))
        bump("fire_stones")
    f.put("fire_bowl", MESH["bowl"], MAT["black"], cx, cy, 6.0, sx=1.15, sy=1.15, sz=1.1)
    f.put("fire_coal", MESH["disc"], MAT["coal"], cx, cy, 24.0, sx=0.85, sy=0.85, sz=1.0, shadow=False)
    for ang in (20.0, 80.0, 140.0):
        r = math.radians(ang)
        seg_post(f, "fire_log", MAT["coal"],
                 (cx - 34.0 * math.cos(r), cy - 34.0 * math.sin(r), 34.0),
                 (cx + 34.0 * math.cos(r), cy + 34.0 * math.sin(r), 34.0), 2.0)
        bump("fire_logs")
    f.put("flame_o", MESH["flame"], MAT["flame_o"], cx, cy, 30.0, sx=1.0, sy=1.0, sz=1.0, shadow=False)
    f.put("flame_y", MESH["flame"], MAT["flame_y"], cx + 4.0, cy - 3.0, 32.0, sx=0.55, sy=0.55, sz=0.62, shadow=False)
    f.put("flame_o2", MESH["flame"], MAT["flame_o"], cx - 14.0, cy + 10.0, 29.0, dyaw=70.0, sx=0.65, sy=0.65, sz=0.72, shadow=False)
    bump("fire_pits")
    add_light(f, f"light_{f.key}_fire", cx, cy, 150.0, 45.0, 750.0, color=(255, 150, 80))


def bar_counter(f, lx, length, with_stools):
    """Counter run along ly at lx: plinth, fluted front, top, LED strip, foot rail, stools."""
    f.put("bar_plinth", MESH["beam"], MAT["deck_grey"], lx, 0.0, 5.0, sx=3.0, sy=length / 100.0, sz=1.0)
    f.put("bar_base", MESH["barbase"], MAT["dark_panel"], lx, 0.0, 66.5, sx=1.0, sy=length / 100.0, sz=1.0)
    f.put("bar_top", MESH["slab"], MAT["coping"], lx, 0.0, 123.6, sx=0.85, sy=(length + 20.0) / 100.0, sz=0.7)
    nfin = int((length - 60.0) / 20.0) + 1
    for i in range(nfin):
        ly = -length / 2 + 30.0 + i * 20.0
        f.put("bar_fin", MESH["fin"], MAT["black"], lx + 33.0, ly, 66.5, sx=1.0, sy=1.0, sz=1.0)
        bump("bar_fins")
    f.put("bar_led", MESH["slab"], MAT["led_warm"], lx + 38.0, 0.0, 117.0,
          sx=0.06, sy=length / 100.0, sz=0.4, shadow=False)
    f.put("bar_rail", MESH["tube"], MAT["steel"], lx + 58.0, 0.0, 28.0, sx=0.8, sy=length / 100.0, sz=0.8)
    for ly in range(int(-length / 2 + 60.0), int(length / 2 - 40.0), 180):
        seg_post(f, "bar_rail_bracket", MAT["steel"], (lx + 34.0, float(ly), 28.0), (lx + 58.0, float(ly), 28.0), 0.55)
        bump("bar_rail_brackets")
    bump("bars")
    if with_stools:
        nst = max(3, int(length / 200.0))
        for i in range(nst):
            ly = -length / 2 + 110.0 + i * (length - 220.0) / max(1, nst - 1)
            f.put("stool_base", MESH["disc"], MAT["black"], lx + 88.0, ly, -1.0, sx=1.05, sy=1.05, sz=1.0)
            f.put("stool_post", MESH["post"], MAT["steel"], lx + 88.0, ly, 4.0, sx=1.2, sy=1.2, sz=0.66)
            f.put("stool_seat", MESH["disc"], MAT["cushion_teal"], lx + 88.0, ly, 70.0, sx=1.0, sy=1.0, sz=1.0)
            bump("bar_stools")


def back_bar(f, lx, length, shelves=3):
    """Back-bar cabinet, glass backing, lit bottle shelves, uprights."""
    f.put("backbar_cabinet", MESH["cabinet"], MAT["dark_panel"], lx, 0.0, 44.0, sx=1.0, sy=length / 100.0, sz=1.0)
    f.put("backbar_top", MESH["slab"], MAT["grey_base"], lx, 0.0, 92.0, sx=0.5, sy=length / 100.0, sz=0.5)
    f.put("backbar_glass", MESH["glasspanel"], MAT["glass"], lx - 17.0, 0.0, 195.0, sx=1.0, sy=length / 100.0, sz=1.3)
    # lit glass: a warm glow panel in front of the glass, behind the bottles, with LED strips
    f.put("backbar_glow", MESH["glasspanel"], MAT["glass_lit"], lx - 11.0, 0.0, 195.0,
          sx=0.4, sy=length / 100.0, sz=1.15, shadow=False)
    f.put("backbar_led_top", MESH["slab"], MAT["led_warm"], lx - 10.0, 0.0, 238.0,
          sx=0.03, sy=length / 100.0, sz=0.25, shadow=False)
    f.put("backbar_led_bot", MESH["slab"], MAT["led_warm"], lx - 10.0, 0.0, 152.0,
          sx=0.03, sy=length / 100.0, sz=0.25, shadow=False)
    for sgn in (-1.0, 1.0):
        f.put("backbar_upright", MESH["fin"], MAT["black"], lx - 8.0, sgn * (length / 2 - 20.0), 160.0,
              sx=1.4, sy=1.4, sz=290.0 / 110.0)
    mats = [(MAT["bottle_teal"], "bottle_teal"), (MAT["bottle_amber"], "bottle_amber"),
            (MAT["bottle_white"], "bottle_white")]
    for si in range(shelves):
        sz_ = 150.0 + si * 45.0
        f.put("backbar_shelf", MESH["slab"], MAT["steel"], lx - 3.0, 0.0, sz_, sx=0.3, sy=length / 100.0, sz=0.4)
        for i, ly in enumerate(range(int(-length / 2 + 45.0), int(length / 2 - 40.0), 52)):
            bm, bk = mats[(i + si) % 3]
            f.put(bk, MESH["bottle"], bm, lx - 3.0, float(ly) + (si % 2) * 17.0, sz_ + 1.2,
                  dyaw=f.rng.uniform(0.0, 360.0), sx=0.95, sy=0.95, sz=f.rng.uniform(0.9, 1.12), shadow=False)
            bump("bottles")


# ------------------------------------------------------------------ one beach club
def terrace(f):
    """Stone plinth walls from below the lowest ground to the paving, the paving slab on top,
    and a coping lip round the front and sides."""
    base = (f.glo - f.oz) - 250.0
    h = -8.0 - base
    cube(f, "stone_grey", 780.0, 0.0, base, 40.0, 2800.0, h)          # front wall
    cube(f, "stone_grey", -930.0, 0.0, base, 40.0, 2800.0, h)         # back wall
    for sgn in (-1.0, 1.0):
        cube(f, "stone_grey", -75.0, sgn * 1380.0, base, 1670.0, 40.0, h)
    f.put("deck_pave", MESH["slab"], MAT["paving"], -75.0, 0.0, -4.0, sx=17.5, sy=28.0, sz=8.0 / 6.0, shadow=False)
    for ly in range(-1260, 1261, 280):     # paving joints (hidden where the pool, boardwalk and sand cover them)
        cube(f, "deck_grey", -75.0, float(ly), 0.0, 1750.0, 3.0, 0.7, shadow=False)
    for lx in range(-930, 791, 280):       # cross joints, half height so no top is coplanar at a crossing
        cube(f, "deck_grey", float(lx), 0.0, 0.0, 3.0, 2780.0, 0.35, shadow=False)
    cube(f, "coping", 802.0, 0.0, -8.0, 26.0, 2798.0, 12.0)           # front coping lip (overhangs 15)
    for sgn in (-1.0, 1.0):
        cube(f, "coping", -80.5, sgn * 1412.0, -8.0, 1739.0, 26.0, 12.0)
    bump("terraces")


def boardwalk_back(f):
    """Grey composite boardwalk across the back strip: a dark sub-deck and real 17 cm planks
    with 1 cm shadow gaps (two greys alternating), not one box with painted grooves."""
    cube(f, "dark_panel", -755.0, 0.0, -2.0, 390.0, 2780.0, 2.3)   # top 0.3, clear of the paving top 0
    n = int((2780.0 + 1.0) // 18.0)          # 17 cm planks, 1 cm shadow gaps
    for i in range(n):
        ly = -((n * 18.0 - 1.0) / 2.0) + 8.5 + i * 18.0
        f.put("plank_a" if i % 2 == 0 else "plank_b", MESH["plank"],
              MAT["deck_grey" if i % 2 == 0 else "grey_base"], -755.0, ly, 1.55, shadow=False)
    bump("boardwalk_planks", n)
    bump("boardwalk_decks")


def bar_area(f):
    """Back-bar and pergola on the boardwalk, the club sign over the back-bar, and the
    swim-up counter at the pool's back edge (its stools stand in the water, see pool())."""
    back_bar(f, -780.0, 1100.0, shelves=3)
    for b in (-520.0, 520.0):
        f.put("pergola_post", MESH["fin"], MAT["black"], -480.0, b, 128.0, sx=1.4, sy=1.4, sz=260.0 / 110.0)
        f.put("pergola_post", MESH["fin"], MAT["black"], -850.0, b, 128.0, sx=1.4, sy=1.4, sz=260.0 / 110.0)
    for lx_ in (-480.0, -850.0):
        f.put("pergola_beam_front", MESH["beam"], MAT["black"], lx_, 0.0, 258.0, sx=1.2, sy=10.8, sz=1.2)
    for ly in range(-450, 451, 90):
        f.put("pergola_slat", MESH["beam"], MAT["deck_grey"], -665.0, float(ly), 266.2, dyaw=90.0,
              sx=0.8, sy=3.9, sz=0.8)
        bump("pergola_slats")
    for ly in range(-460, 461, 115):
        f.put("pergola_bulb", MESH["bulb"], MAT["bulb"], -478.0, float(ly), 246.0, sx=0.8, sy=0.8, sz=0.8, shadow=False)
        bump("pergola_bulbs")
    f.put("main_sign_panel", MESH["signpanel"], MAT["dark_panel"], -790.0, 0.0, 335.0, sx=1.0, sy=1.1, sz=1.0)
    f.put("sign_under_glow", MESH["slab"], MAT["led_warm"], -790.0, 0.0, 299.5, sx=0.06, sy=1.06, sz=0.2, shadow=False)
    add_text(f, f"sign_{f.key}", f.place_name, -781.0, 0.0, 335.0, 52.0)
    bar_counter(f, -380.0, 1100.0, False)
    for ly in (-220.0, 0.0, 220.0):
        f.put("bottle_amber", MESH["bottle"], MAT["bottle_amber"], -368.0, ly, 125.7, sx=0.85, sy=0.85, sz=0.85, shadow=False)
        bump("bottles")
    add_light(f, f"light_{f.key}_bar", -560.0, 0.0, 240.0, 110.0, 1050.0)


def pool(f):
    """Open pool water in stone walls behind the swim-up counter: tiled floor, walls, water
    (the city's water material, its bottom embedded in the floor so no faces coincide), a
    bullnosed coping ring that overhangs the water, a waterline tile band, a submerged ledge
    along the front wall, dry entry steps inside the south end, and four stools standing on
    the pool floor in the water at the counter."""
    cube(f, "pool_tile", 50.0, 0.0, -2.0, 810.0, 1080.0, 8.0)           # floor, top at +6
    for sgn in (-1.0, 1.0):                                            # side walls, top at +58
        cube(f, "stone_grey", 52.5, sgn * 532.5, -2.0, 785.0, 25.0, 60.0)
    cube(f, "stone_grey", 457.5, 0.0, -2.0, 25.0, 1090.0, 60.0)        # front wall
    cube(f, "water", 47.5, 0.0, 4.0, 795.0, 1040.0, 44.0, shadow=False)  # water, top at +48, back edge at the counter
    # coping: one bullnosed profile, water side overhanging the water edge by 3 cm
    f.put("pool_coping", MESH["coping"], MAT["coping"], 465.0, 0.0, 61.5, sy=10.9)
    for sgn in (-1.0, 1.0):
        f.put("pool_coping", MESH["coping"], MAT["coping"], 46.0, sgn * 540.0, 61.5,
              dyaw=sgn * 90.0, sy=7.92)     # from the counter face to the front coping
    # waterline tile band on the inner faces (8 cm shows over the water)
    for sgn in (-1.0, 1.0):
        cube(f, "dark_panel", 47.5, sgn * 519.0, 46.0, 795.0, 2.0, 10.0, shadow=False)
    cube(f, "dark_panel", 444.0, 0.0, 46.0, 2.0, 1036.0, 10.0, shadow=False)   # butts the side bands
    cube(f, "pool_tile", 402.5, 0.0, 4.0, 85.0, 900.0, 26.0)           # submerged ledge, top +30
    for (ly, top) in ((480.0, 52.0), (400.0, 36.0), (320.0, 20.0)):     # entry steps inside the south end
        cube(f, "stone_grey", 150.0, ly, -2.0, 240.0, 80.0, top + 2.0)
        bump("pool_steps")
    note("pool stools moved from lx -180 to -295: they stood 1.7 m off the swim-up counter")
    for ly in (-330.0, -110.0, 110.0, 330.0):                          # stools in the water at the counter
        f.put("stool_base", MESH["disc"], MAT["black"], -295.0, ly, 4.0, sx=1.05, sy=1.05, sz=1.0)
        f.put("stool_post", MESH["post"], MAT["steel"], -295.0, ly, 10.0, sx=1.2, sy=1.2, sz=0.44)
        f.put("stool_seat", MESH["disc"], MAT["cushion_teal"], -295.0, ly, 54.0, sx=1.0, sy=1.0, sz=1.0)
        bump("pool_stools")
    bump("pools")
    add_light(f, f"light_{f.key}_pool", 120.0, 0.0, 200.0, 70.0, 1000.0, color=(190, 225, 255))


def front_sand(f):
    """Sand strip on the terrace front, a darker wet band butting its front edge (they used
    to overlap by 1.5 m with only 1 cm between their tops)."""
    f.put("sand_dry", MESH["slab"], MAT["sand"], 590.0, 0.0, 3.0, sx=2.2, sy=27.6, sz=1.0, shadow=False)
    f.put("sand_wet", MESH["slab"], MAT["sand_wet"], 744.5, 0.0, 4.0, sx=0.89, sy=27.6, sz=1.0, shadow=False)
    bump("sand_strips")


def sand_apron(f):
    """Pitched sand slabs following the traced ground in four lanes from the terrace front
    down to the waterline (the last stretch wet sand, top 4 cm over the traced ground
    everywhere, 90 cm thick so every edge is buried). The centre 260 cm is left to the
    stone steps."""
    lanes = [(-1007.5, 585.0), (-422.5, 585.0), (422.5, 585.0), (1007.5, 585.0)]
    for lane_ly, width in lanes:
        prof = f.apron.get(round(lane_ly))
        if not prof:
            continue
        for i in range(len(prof) - 1):
            (xa, za), (xb, zb) = prof[i], prof[i + 1]
            ta = (za - f.oz) + 4.0
            tb = (zb - f.oz) + 4.0
            if tb < (WZ - f.oz) + 1.0:
                continue
            wet = tb < (WZ - f.oz) + 130.0
            dx = xb - xa
            ln = math.hypot(dx, tb - ta)
            pitch = math.degrees(math.atan2(tb - ta, dx))
            key = "apron_wet" if wet else "apron_dry"
            mat = MAT["sand_wet"] if wet else MAT["sand"]
            f.put(key, MESH["slab"], mat, (xa + xb) / 2.0, lane_ly,
                  (ta + tb) / 2.0 - 45.0 + (0.5 if i % 2 else 0.0),
                  sx=ln / 100.0, sy=width / 100.0, sz=90.0 / 6.0, pitch=pitch, shadow=False)
            bump("apron_" + ("wet" if wet else "dry"))
    bump("sand_aprons")


def front_stairs(f):
    """Solid stone steps at the centre from the terrace deck down to the ground at lx 1300
    (each step is a block from a common base 300 cm under the bottom tread to its tread, so
    nothing floats on the slope)."""
    prof = f.apron.get(0)
    if not prof:
        return
    gz_end = prof[-1][1]
    for (lx_, gz_) in prof:
        if lx_ >= TER_LX1 + 500.0:
            gz_end = gz_
            break
    bottom_top = (gz_end - f.oz) + 8.0
    drop = -bottom_top
    if drop <= 25.0:
        return
    run_total = min(500.0, prof[-1][0] - TER_LX1)
    if run_total < 150.0:
        return
    n = max(3, min(7, int(drop / 35.0) + 1))
    run = run_total / n
    base = bottom_top - 300.0
    for i in range(n):
        top = bottom_top * (i + 1) / n
        cube(f, "stone_grey", TER_LX1 + run / 2.0 + i * run, 0.0, base, run, 260.0, top - base)
        # a lighter nosing overhanging the tread edge (3 cm proud, 2 cm over each side,
        # top 0.5 above the tread so no two surfaces are at the same height)
        cube(f, "coping", TER_LX1 + (i + 1) * run, 0.0, top - 2.5, 6.0, 264.0, 3.0, shadow=False)
        bump("stair_steps")
        bump("stair_nosings")
    bump("front_stairs")


def back_path(f):
    """Flat stepping slabs behind the terrace, each following its traced ground. They were
    60 cm thick blocks (sz 10 on a 6 cm slab); now 6 cm, 3 cm proud of the ground."""
    for (lx, gz) in f.back_path:
        f.put("path_slab", MESH["slab"], MAT["paving"], lx, 0.0, (gz - f.oz) + 3.0,
              sx=3.5, sy=3.0, sz=1.0, shadow=False)
        bump("path_slabs")


def gazebo(f, cx, cy, roof_mat, roof_key):
    """An open gazebo: four posts, beams, a domed canopy roof, sofa and armchair inside."""
    for a in (-160.0, 160.0):
        for b in (-160.0, 160.0):
            f.put("gazebo_post", MESH["post"], MAT["white_paint"], cx + a, cy + b, -2.0, sx=1.6, sy=1.6, sz=2.7)
    for a in (-160.0, 160.0):
        f.put("gazebo_beam", MESH["beam"], MAT["white_paint"], cx + a, cy, 266.0, sx=1.2, sy=3.4, sz=1.2)
    for b in (-160.0, 160.0):
        f.put("gazebo_beam", MESH["beam"], MAT["white_paint"], cx, cy + b, 273.0, dyaw=90.0, sx=1.2, sy=3.4, sz=1.2)
    f.put(roof_key, MESH["canopy"], roof_mat, cx, cy, 260.0, sx=1.8, sy=1.8, sz=1.8)
    f.put("gazebo_finial", MESH["bulb"], MAT["white_paint"], cx, cy, 334.0, sx=0.8, sy=0.8, sz=0.8, shadow=False)
    f.put("gazebo_wire", MESH["fin"], MAT["black"], cx, cy, 238.0, sx=0.4, sy=0.4, sz=0.3, shadow=False)
    f.put("gazebo_lantern", MESH["bulb"], MAT["bulb"], cx, cy, 214.0, sx=1.3, sy=1.3, sz=1.3, shadow=False)
    f.put("gazebo_rug", MESH["slab"], MAT["cushion_navy"], cx, cy, 2.5, sx=3.0, sy=2.6, sz=0.85, shadow=False)
    sofa(f, cx - 40.0, cy, 0.0)
    armchair(f, cx + 105.0, cy, 180.0)
    side_table(f, cx + 85.0, cy + 125.0, with_bottle=False)
    bump("gazebos")


def build_club(f, variant):
    terrace(f)
    boardwalk_back(f)
    bar_area(f)
    pool(f)
    front_sand(f)
    sand_apron(f)
    front_stairs(f)
    back_path(f)
    colourways = [
        (MAT["canvas_white"], "cabana_roof_white", MAT["canvas_teal"], "curtain_teal",
         MAT["canvas_teal"], "gazebo_roof_teal"),
        (MAT["canvas_teal"], "cabana_roof_teal", MAT["canvas_white"], "curtain_white",
         MAT["canvas_navy"], "gazebo_roof_navy"),
        (MAT["canvas_navy"], "cabana_roof_navy", MAT["canvas_white"], "curtain_white",
         MAT["canvas_white"], "gazebo_roof_white"),
    ]
    roof_m, roof_k, curt_m, curt_k, gaz_m, gaz_k = colourways[variant % 3]
    cabana(f, -250.0, -1020.0, roof_m, roof_k, curt_m, curt_k,
           MAT["cushion_white"], "cushion_white", MAT["pillow_coral"], "pillow_coral")
    gazebo(f, -250.0, 1020.0, gaz_m, gaz_k)
    cushions = [(MAT["cushion_white"], "cushion_white", MAT["pillow_coral"], "pillow_coral"),
                (MAT["cushion_teal"], "cushion_teal", MAT["towel_white"], "pillow_white"),
                (MAT["cushion_white"], "cushion_white", MAT["cushion_navy"], "pillow_navy")]
    for i, ly in enumerate((-1050.0, -350.0, 350.0)):
        cm, ck, pm, pk = cushions[i % 3]
        daybed(f, 620.0, ly, cm, ck, pm, pk)
    umbrella(f, 620.0, -700.0, MAT["canvas_teal"], "umbrella_teal")
    umbrella(f, 620.0, 700.0, MAT["canvas_white"], "umbrella_white")
    umbrella(f, 620.0, 0.0, MAT["canvas_navy"], "umbrella_navy")
    side_table(f, 480.0, -700.0)
    side_table(f, 480.0, 700.0)
    # fire-pit lounge at the front corner, where a fourth daybed would stand
    fire_pit_at(f, 600.0, 1020.0)
    sofa(f, 600.0, 1245.0, 270.0)
    armchair(f, 600.0, 810.0, 90.0)
    note("fire-pit side table moved from (600, 885) to (470, 900): it sat in the armchair and the stone ring")
    side_table(f, 470.0, 900.0)
    note("ground lanterns moved off the terrace side wall and the fire-pit stone ring")
    lantern_ground(f, 445.0, 1020.0)
    lantern_ground(f, 680.0, -1320.0)
    lantern_ground(f, 680.0, 1320.0)
    planter(f, -750.0, -1200.0, 0.0, "palm")
    planter(f, -750.0, 1200.0, 0.0, "palm")
    planter(f, 200.0, -1250.0, 0.0, "shrub")
    planter(f, 200.0, 1250.0, 0.0, "shrub")
    string_lights(f, [(480.0, -1320.0), (480.0, 1320.0), (760.0, 1320.0), (760.0, -1320.0)])
    add_light(f, f"light_{f.key}_beach", 620.0, 0.0, 220.0, 65.0, 950.0)


# ------------------------------------------------------------------ cove search
PLANS = [   # (key, side (-1 SE bank / +1 NW bank), u along the channel, invented name, colour variant)
    ("cove_se1", -1, 48000.0, "AURORA COVE CLUB", 0),
    ("cove_nw1", 1, 52000.0, "KEA BEACH CLUB", 1),
    ("cove_se2", -1, 58000.0, "SOLACE BEACH CLUB", 2),
    ("cove_nw2", 1, 62000.0, "LUMINA COVE", 0),
    ("cove_se3", -1, 68000.0, "MARISOL BEACH CLUB", 1),
    ("cove_nw3", 1, 72000.0, "AZURA COVE CLUB", 2),
]
LANES = (-1007.5, -422.5, 0.0, 422.5, 1007.5)   # apron sample lanes (0 = stairs / waterline)


def frame_xy(cx, cy, yaw, lx, ly):
    r = math.radians(yaw)
    return (cx + math.cos(r) * lx - math.sin(r) * ly,
            cy + math.sin(r) * lx + math.cos(r) * ly)


def rect_aabb(cx, cy, yaw, lx0, lx1, ly0, ly1):
    pts = [frame_xy(cx, cy, yaw, lx, ly) for lx in (lx0, lx1) for ly in (ly0, ly1)]
    return (min(p[0] for p in pts), max(p[0] for p in pts),
            min(p[1] for p in pts), max(p[1] for p in pts))


def candidate_centres(side, u0):
    """(u, offset degrees, x, y) candidates nearest the plan target, in channel coordinates."""
    v_tgt = side * u0 * math.tan(math.radians(18.0))
    out = []
    for du in (0.0, -5000.0, 5000.0, -10000.0, 10000.0, -15000.0, 15000.0, -20000.0, 20000.0):
        u = u0 + du
        if u < 44000.0 or u > 98000.0:
            continue
        for off in (18.0, 20.0, 16.0, 21.0, 15.0, 22.0):
            v = side * u * math.tan(math.radians(off))
            x = u * _DIR[0] + v * _PERP[0]
            y = u * _DIR[1] + v * _PERP[1]
            out.append((math.hypot(u - u0, v - v_tgt), u, off, x, y))
    out.sort()
    return [(u, off, x, y) for _, u, off, x, y in out]


def grid_ground(clear, cx, cy, yaw, lxs, lys):
    zs = []
    for lx in lxs:
        for ly in lys:
            x, y = frame_xy(cx, cy, yaw, lx, ly)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    return zs


def eval_candidate(clear, key, side, yaw, cx, cy):
    """(evidence dict, "") when the spot works, else (None, why). Every rejection is logged
    by the caller; the is_clear calls here log their own blocked-by line."""
    coarse = grid_ground(clear, cx, cy, yaw, (-900.0, -100.0, 700.0), (-1300.0, 0.0, 1300.0))
    if coarse is None:
        return None, "no ground traced under the terrace (coarse grid)"
    if any(abs(z - WZ) < 3.0 for z in coarse):
        return None, "the water surface under part of the terrace"
    if min(coarse) < WZ + 40.0:
        return None, f"lowest ground {min(coarse):.0f} is at the water line {WZ:.0f}"
    if max(coarse) - min(coarse) > 420.0:
        return None, f"ground range {max(coarse) - min(coarse):.0f} cm over the terrace (coarse grid)"
    zs = grid_ground(clear, cx, cy, yaw,
                     (TER_LX0, -475.0, 0.0, 475.0, TER_LX1),
                     (-TER_LY, -700.0, 0.0, 700.0, TER_LY))
    if zs is None:
        return None, "no ground traced under the terrace (full grid)"
    if any(abs(z - WZ) < 3.0 for z in zs):
        return None, "the water surface under part of the terrace (full grid)"
    glo, ghi = min(zs), max(zs)
    if glo < WZ + 60.0:
        return None, f"lowest ground {glo:.0f} is less than 60 cm over the water line {WZ:.0f}"
    if ghi - glo > MAX_RANGE:
        return None, f"ground range {ghi - glo:.0f} cm under the terrace (limit {MAX_RANGE:.0f})"
    deck = ghi + 8.0
    if deck > WZ + MAX_OVER_WATER:
        return None, f"terrace would stand {deck - WZ:.0f} cm over the water (limit {MAX_OVER_WATER:.0f})"
    # sand-apron lanes: from the terrace front toward the channel until the waterline
    apron = {}
    for lane in LANES:
        prof = [(TER_LX1, None)]
        x, y = frame_xy(cx, cy, yaw, TER_LX1, lane)
        z0 = clear.ground(x, y)
        if z0 is None:
            return None, f"no ground at the terrace front (lane ly {lane:.0f})"
        if z0 < WZ + 30.0:
            return None, f"ground at the terrace front in lane ly {lane:.0f} is {z0:.0f}, at the water line"
        prof[0] = (TER_LX1, z0)
        crossed = None
        lx = TER_LX1 + 250.0
        while lx <= TER_LX1 + 3000.0:
            x, y = frame_xy(cx, cy, yaw, lx, lane)
            z = clear.ground(x, y)
            if z is None:
                return None, f"no ground in the sand apron (lane ly {lane:.0f}, lx {lx:.0f})"
            prof.append((lx, z))
            if z <= WZ + 15.0:
                crossed = lx
                break
            lx += 250.0
        if crossed is None:
            return None, f"no waterline in lane ly {lane:.0f} within 3000 cm past the terrace front"
        drop = prof[0][1] - prof[-1][1]
        slope = drop / max(1.0, crossed - TER_LX1)
        if slope > MAX_APRON_SLOPE:
            return None, f"sand slope {slope:.2f} in lane ly {lane:.0f} (limit {MAX_APRON_SLOPE})"
        apron[round(lane)] = prof
    # stepping-stone path behind the terrace (optional; dropped whole if it stops climbing gently)
    back = []
    prev_z = deck
    for lx in (-1125.0, -1475.0, -1825.0, -2175.0):
        x, y = frame_xy(cx, cy, yaw, lx, 0.0)
        z = clear.ground(x, y)
        if z is None or abs(z - WZ) < 3.0 or abs(z - prev_z) > 150.0:
            break
        back.append((lx, z))
        prev_z = z
    what = f"{key} candidate x {cx:.0f} y {cy:.0f}"
    box = rect_aabb(cx, cy, yaw, TER_LX0, TER_LX1, -TER_LY, TER_LY)
    if not clear.is_clear(box[0], box[1], box[2], box[3], glo - 60.0, deck + 430.0, what=what + " terrace"):
        return None, "terrace blocked (see above)"
    apron_end = max(p[-1][0] for p in apron.values())
    abox = rect_aabb(cx, cy, yaw, TER_LX1 - 5.0, apron_end, -1300.0, 1300.0)
    amin = min(z for p in apron.values() for _, z in p)
    if not clear.is_clear(abox[0], abox[1], abox[2], abox[3], amin - 60.0, deck + 80.0, what=what + " sand apron"):
        return None, "sand apron blocked (see above)"
    if back:
        pbox = rect_aabb(cx, cy, yaw, -2350.0, TER_LX0, -200.0, 200.0)
        pz = [z for _, z in back]
        if not clear.is_clear(pbox[0], pbox[1], pbox[2], pbox[3], min(pz) - 60.0, max(pz) + 80.0,
                              what=what + " back path"):
            log(f"back path for {what}: blocked (see above); the path is dropped, the club still builds")
            back = []
    return {"deck": deck, "glo": glo, "ghi": ghi, "apron": apron, "back_path": back,
            "terrace_box": box, "apron_box": abox, "apron_end": apron_end, "apron_min": amin}, ""


def try_place(bt, clear, plan):
    key, side, u0, disp_name, variant = plan
    yaw = 130.0 if side < 0 else -50.0     # straight across the channel to its centreline
    for (u, off, cx, cy) in candidate_centres(side, u0):
        ev, why = eval_candidate(clear, key, side, yaw, cx, cy)
        if ev is None:
            log(f"skip {key} candidate u {u:.0f} off {off:.0f} x {cx:.0f} y {cy:.0f}: {why}")
            continue
        rng = random.Random(322000 + int(abs(cx)) % 100000 * 7 + int(abs(cy)) % 100000 * 13 + variant * 131)
        f = Frame(bt, cx, cy, ev["deck"], yaw, rng)
        f.key = key
        f.place_name = disp_name
        f.glo = ev["glo"]
        f.apron = ev["apron"]
        f.back_path = ev["back_path"]
        snap = bt.snapshot()
        n_texts, n_lights = len(TEXTS), len(LIGHTS)
        cnt_before = dict(CNT)
        try:
            build_club(f, variant)
        except Exception:  # noqa: BLE001
            bt.rollback(snap)
            del TEXTS[n_texts:]
            del LIGHTS[n_lights:]
            CNT.clear()
            CNT.update(cnt_before)
            log(f"skip {key} at u {u:.0f} off {off:.0f} x {cx:.0f} y {cy:.0f}: builder failed, its pieces were dropped:\n"
                + traceback.format_exc()[-1200:])
            continue
        clear.claim(*ev["terrace_box"], ev["glo"] - 60.0, ev["deck"] + 430.0)
        clear.claim(*ev["apron_box"], ev["apron_min"] - 60.0, ev["deck"] + 80.0)
        bump("clubs")
        log(f"built {key} ({disp_name}) on the {'SE' if side < 0 else 'NW'} bank of the channel, "
            f"u {u:.0f} off {off:.0f} deg, centre x {cx:.0f} y {cy:.0f}, facing yaw {yaw:.0f}, "
            f"ground {ev['glo']:.0f}..{ev['ghi']:.0f}, terrace top {ev['deck']:.0f} "
            f"({ev['deck'] - WZ:.0f} cm over the water), sand apron to lx {ev['apron_end']:.0f}")
        return True
    log(f"no clear cove for {key} ({disp_name}) on the {'SE' if side < 0 else 'NW'} bank; that club is skipped this run")
    bump("clubs_skipped")
    return False


# ------------------------------------------------------------------ lights and text
def spawn_lights():
    n = 0
    for (label, x, y, z, cd, radius, color) in LIGHTS:
        lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(float(x), float(y), float(z)))
        lamp.set_actor_label(P + label)
        lamp.set_folder_path(FOLDER + "/Lights")
        c = lamp.point_light_component
        try:
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        except Exception:  # noqa: BLE001
            pass
        c.set_editor_property("intensity", float(cd))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("light_color", unreal.Color(r=int(color[0]), g=int(color[1]), b=int(color[2]), a=255))
        c.set_editor_property("cast_shadows", False)
        n += 1
    log(f"lights: {n} warm point lights (no shadows)")


def spawn_texts():
    text_mat = None
    if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
        text_mat = unreal.load_asset(TEXT_MAT)
    else:
        log(f"text material {TEXT_MAT} missing: signs use the default text material")
    n = 0
    for (label, text, x, y, z, yaw, size) in TEXTS:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(float(x), float(y), float(z)),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)))
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Signs")
        c = a.text_render
        try:
            c.set_editor_property("text", text)
        except Exception:  # noqa: BLE001
            c.set_text(text)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=236, b=205, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log(f"text {label}: alignment not set ({e})")
        if text_mat is not None:
            c.set_editor_property("text_material", text_mat)
        try:
            c.set_editor_property("cast_shadow", False)
        except Exception:  # noqa: BLE001
            pass
        n += 1
    log(f"signs: {n} lit invented-name text signs")


# ------------------------------------------------------------------ run
def run():
    build_materials()
    build_meshes()

    # allow_water: the channel shore is dry land inside city_clear's coarse bay-water rectangle
    # (x >= 6500); eval_candidate's traced ground / waterline checks keep every piece out of the water.
    # The scan goes before the destroy (it leaves bchcx_ out anyway), so a failed scan leaves the last build standing.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    prior = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        ea.destroy_actor(a)
    log(f"destroyed {len(prior)} old bchcx_ actors (only bchcx_ actors are ever destroyed; nothing is hidden)")
    bt = Batch()
    built = []
    for plan in PLANS:
        if try_place(bt, clear, plan):
            built.append(plan[0])
    if not built:
        log("ERROR: no beach club found a clear cove on the channel this run; nothing was built")
    ka, ni = bt.flush()
    bump("instances", ni)
    bump("actors", ka)
    log(f"instanced {ni} pieces in {ka} ISM actors")
    spawn_texts()
    spawn_lights()
    log(f"clubs built ({len(built)}): {', '.join(built) or 'none'}")
    log(f"counts: {dict(sorted(CNT.items()))}")
    log("nothing hidden; nothing removed except bchcx_* actors from the previous run; "
        "the pass moves are the note() lines above")


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
try:
    unreal.log("BCHCX " + " | ".join(L))
except Exception:  # noqa: BLE001
    pass
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
