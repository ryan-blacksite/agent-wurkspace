"""beach_bayfront (SWARM.md job 318, label prefix bchbx_, folder City/Beaches/Bayfront):
Beach clubs (add-only) on the bay's west and south shore by the bayfront park and promenade:
sand beaches, beachside pools with swim-up bars, cabanas, gazebos, daybeds, fire pits,
boardwalk bars.

Ryan (Dec 13, beaches, word for word): "Get some nice beaches with all kinds of nice beach side
pools with bars in the pools and seating area's and gazebos and cabanas and that nice shit on
the beaches."
Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"
Job row, word for word: "Beach clubs (add-only) on the bay's west and south shore by the bayfront
park and promenade: sand beaches, beachside pools with swim-up bars, cabanas, gazebos, daybeds,
fire pits, boardwalk bars | bchbx_ | City/Beaches/Bayfront | 10, 13, 271 (PC order)"

Governing rules (SWARM.md "Beaches (318-323)" and "Hangout layer (265-289)"): 3 to 6 beach clubs
along the shore, never on top of another job's beach (job 271 included; use Clearance); every
hangout rule holds (additions only, destroy only your own prefix, keep at least 3 m of clear
walking width on the promenade walkway, seating clusters, a bar with back-bar and lit bottles,
warm light, shade, planting, palms, a lit invented-name sign per club; generated meshes, no
engine cubes, no people, no real brands, no browns on furniture/facades -- sand and wet sand are
the beach surface itself, as in job 271). Pools follow the apartment-amenities water rules
(290-299): open basins (floor, walls, water slab, coping, visible entry steps), never water
hidden inside a solid deck; here the pools are raised stone basins on the deck paving (the
hang_resort / amen_estates pattern), with a swim-up counter standing in the water, stools in
the water, a back shelf with lit bottles behind the counter on the deck, and a slatted canopy.

Where (runtime-checked, nothing guessed in advance): the land-side strip of the west and south
boardwalk decks (deck paving top about z -3698.6, from tower_city_bay.py / out_promenade.py),
the same strip job 271 (hang_beach_club.py, prefix hbcx_) built on:
  - west deck: x 5600..6500, y -9900..6500, facing east over water A. Club strip x 5650..6100;
    the paved walkway east of it (x 6100..6440, railing at x 6485) stays completely clear.
  - south deck: y -9900..-9000, x 6500..24000, facing north over water A. Club strip
    y -9850..-9400; the walkway north of it (y -9400..-9000, lamps at y -9250) stays clear.
    These slots sit inside city_clear's coarse WATER rectangle (x >= 6500), so the water rule
    is waived for the known dry south-deck strip only, after re-checking every real obstacle
    box and tracing the deck height (the bay_lamps_detail.py / hang_beach_club.py recipe);
    every module is still a hard rectangle inside the deck.
Each club is a row of modules along the shore, each module a 4.5 m (cross-shore) x 9.0 m tray
with 0.8 m gaps (module centres 9.8 m apart, the lamp-gap rhythm of job 271). Every module is
checked on its own before anything is built (deck ground traced at its corners, whole-module
Clearance box, and a hard exclusion of job 271's tray rectangles expanded 60 cm, because 271's
thin sand trays are under city_clear's 40 cm surface threshold and would not block on their
own); a module that fails is skipped and logged, and a club is only built at a centre where its
pool module and at least two other modules pass. Claimed boxes then keep later clubs off
earlier ones. Candidate centres are tried nearest the preferred centre first (250 cm steps).

The bay itself sits behind the coping, seawall and railing at the deck edge. Sand is therefore
never floated over bay water and never covers the seawall (wallx_) or riprap: each sand module
is a sand surface on the deck paving that steps down in two lips toward the water edge of the
club strip, ends in a darker wet-sand band at that edge (job 271's pattern), and the pool has
its own beach-entry steps descending into its water. If Ryan wants sand carried over the
seawall into the bay itself, that is a seawall change and needs his say-so first.

Clubs (4 planned; each is logged with its modules, centres and ground when built, or why not):
  1 AZURE PALMS      south deck by the park's south-east corner: pool + swim-up bar, two
                     curtained cabanas, sand daybeds with umbrellas.
  2 CORAL BAY CLUB   west deck promenade: hexagonal gazebo lounge, pool + swim-up bar,
                     sand daybeds, fire-pit lounge with string lights.
  3 TIDEWATER CLUB   south deck east stretch: lifeguard stand, sand daybeds, pool + swim-up
                     bar, boardwalk (dry) bar with canopy.
  4 SEA GRAPE CLUB   west deck promenade north stretch: pool + swim-up bar, hexagonal
                     gazebo lounge with daybeds, sand daybeds.
The one park-side west gap left by job 271 (y -8590..-6710, between its lifeguard and daybed
trays) is 18.8 m long: with the 60 cm safety margins around 271's trays it cannot hold even a
two-module club, so no club is forced in there; the west clubs sit on the free promenade
stretch north of 271's fire-pit tray instead (clearance-checked at run time).

Parts are generated meshes (chamfered boxes, extruded profiles, lathed posts/discs/bowls/
bottles/canopy, tubes) instanced one actor per part+material (Batch, after hang_beach_club.py),
plus the promenade palm mesh and the park leaf clusters for planting. New materials/meshes go
in /Game/City/Beaches/Bayfront; proven materials are reused from main after an existence check
(black metal, brushed steel, pale stone, warm bulbs, leaf materials, teal glass, pool water).
Safety: the only actors ever destroyed are bchbx_* from a previous run of this script (checked
after the reused meshes are verified to exist, so a missing mesh leaves the old build intact).
Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Photoreal pass (SWARM.md job 541, Dec 13): floor traces start just above the boardwalk instead of
from the sky; the daybed mattress lay across the bed (35 cm over the base on both sides, 126 cm
short along it) and now lies along it, with the pillow resting on it; cabana curtains hang from
the beams to the sand and stay inside the posts (they floated 31 cm and ran through them); cabana
side beams, tiki side beams and bar-rail brackets now reach what they join; fire-ring blocks are
46-59 cm instead of 84-100 cm (they filled each other's space) and clear the armchairs; the
lifeguard's cushion stack stands clear of its legs and its steps reach the platform; the
umbrella and side-table bases are real cast sizes; back-bar and pool-shelf bottles rest in
their shelves instead of exactly on them, and warm LED strips behind them make the backing
glass read lit; the amber bottle is a rose glass
(no browns) and the wet sand is a paler beach tone. Only bchbx_* actors are destroyed, nothing is
hidden, nothing else is touched.

Run in the live editor (PC session only, after jobs 10, 13 and 271):
    py "Scripts/beach_bayfront.py"
Log: beach_bayfront.txt next to this script. Safe to re-run (destroys only bchbx_* first).
Model: SubQ Savant 1.4 Free (photoreal pass; the original script was Muse Ember 1.1 Free)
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

P = "bchbx_"
FOLDER = "City/Beaches/Bayfront"
GAME = "/Game/City/Beaches/Bayfront"
LOG = os.path.splitext(__file__)[0] + ".txt"
FLIP = True             # triangle winding of generated meshes (same convention as out_park.py)

L = []
CNT = {}
TEXTS = []              # (label, text, x, y, z, yaw, size) spawned after the batch flush
LIGHTS = []             # (label, x, y, z, candela, radius, (r, g, b))
MESH = {}
MAT = {}

# reused assets (checked with does_asset_exist at run time; a fallback is made if one is missing.
# every path below was verified under unreal/Content/ on this branch)
BLACK_METAL = "/Game/Materials/Exterior/M_Ext_Black"
STEEL = "/Game/City/StreetLife/M_Lifex_BrushedSteel"
STONE_WHITE = "/Game/Bay/MI_Bay_StoneWhite"
GLASS_TEAL = "/Game/Bay/MI_Bay_GlassTeal"
BULB_WARM = "/Game/City/StreetLife/M_Lifex_BulbWarm"
LEAF_A_MAT = "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"
LEAF_B_MAT = "/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime"
LEAF_A = "/Game/Bay/ParkDetail/SM_ParkX_LeafA"
LEAF_B = "/Game/Bay/ParkDetail/SM_ParkX_LeafB"
PALM = "/Game/Exterior/Props/SM_ext_palm"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
POOL_WATER = "/Game/City/Plazas/M_PLZ_Water"

SAND_UP = 6.5           # sand top this far above the traced deck paving (tray bottom is 0.5 over it)
DECK_TRACE_TOP = -3600.0  # ground traces start ~1 m above the boardwalk paving (about -3698.6), never from the sky:
                         # a trace from z 60000 hits whatever hangs above the deck (umbrellas, string lights,
                         # canopies from job 271) instead of the deck


def log(msg):
    L.append(str(msg))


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
    a.set_actor_label(label if label.startswith(P) else P + label)   # first: a failure below still leaves a bchbx_ actor to clean up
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
        base = _m.get_base_material() if _m is not None and hasattr(_m, "get_base_material") else None
        if base is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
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
            raise ValueError(f"bchbx part {key} mixes meshes")
        if e[1] is not mat:
            raise ValueError(f"bchbx part {key} mixes materials")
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
    """A static mesh asset GAME/name from raw triangles, wound away from centre_of(centroid) (out_park recipe)."""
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
        ("SM_Bchbx_Slab", lambda: chamfer_box(50.0, 50.0, 3.0, 1.2), origin),
        ("SM_Bchbx_Cushion", lambda: chamfer_box(90.0, 42.0, 11.0, 5.0), origin),
        ("SM_Bchbx_CushionSq", lambda: chamfer_box(30.0, 30.0, 10.0, 4.0), origin),
        ("SM_Bchbx_BackCush", lambda: chamfer_box(11.0, 90.0, 30.0, 5.0), origin),
        ("SM_Bchbx_Headboard", lambda: chamfer_box(10.0, 55.0, 55.0, 4.0), origin),
        ("SM_Bchbx_Fin", lambda: chamfer_box(3.0, 7.0, 55.0, 2.0), origin),
        ("SM_Bchbx_Stone", lambda: chamfer_box(42.0, 28.0, 16.0, 7.0), origin),
        ("SM_Bchbx_Curtain", lambda: chamfer_box(2.0, 140.0, 75.0, 1.5), origin),
        ("SM_Bchbx_GlassPanel", lambda: chamfer_box(1.5, 50.0, 40.0, 0.5), origin),
        ("SM_Bchbx_SignPanel", lambda: chamfer_box(4.0, 500.0, 35.0, 2.0), origin),
        ("SM_Bchbx_Board", lambda: chamfer_box(4.0, 28.0, 150.0, 3.0), origin),
        ("SM_Bchbx_Arm", lambda: chamfer_box(45.0, 4.0, 27.0, 3.0), origin),
        ("SM_Bchbx_Beam", lambda: extrude_y(chamfer_rect(10.0, 6.0, 2.0), 50.0), origin),
        ("SM_Bchbx_Slat", lambda: extrude_y(chamfer_rect(9.0, 1.5, 0.7), 50.0), origin),
        ("SM_Bchbx_BarBase", lambda: extrude_y(chamfer_rect(30.0, 55.0, 3.0), 50.0), origin),
        ("SM_Bchbx_Cabinet", lambda: extrude_y(chamfer_rect(20.0, 45.0, 2.0), 50.0), origin),
        ("SM_Bchbx_SofaBase", lambda: extrude_y(chamfer_rect(47.5, 19.0, 4.0), 50.0), origin),
        ("SM_Bchbx_BedBase", lambda: extrude_y(chamfer_rect(50.0, 7.0, 2.0), 105.0), origin),
        ("SM_Bchbx_PWall", lambda: extrude_y(chamfer_rect(4.0, 22.5, 1.5), 50.0), origin),
        ("SM_Bchbx_SofaBack", lambda: chamfer_box(9.0, 110.0, 42.0, 4.0), origin),
        ("SM_Bchbx_Tube", lambda: tube_geometry(2.5, 100.0, 16), origin),
        ("SM_Bchbx_Post", lambda: lathe([(5.0, 0.0), (5.0, 3.0), (3.8, 5.0), (3.4, 12.0),
                                         (3.0, 90.0), (3.6, 95.0), (2.2, 100.0)], 14), zaxis),
        ("SM_Bchbx_Disc", lambda: lathe([(1.0, 0.0), (40.0, 0.0), (46.0, 2.0), (46.0, 5.0),
                                         (40.0, 7.0), (1.0, 7.0)], 20), zaxis),
        ("SM_Bchbx_Bowl", lambda: lathe([(4.0, 0.0), (22.0, 1.0), (36.0, 8.0), (43.0, 18.0),
                                         (44.0, 24.0), (8.0, 26.0)], 20), zaxis),
        ("SM_Bchbx_Flame", lambda: lathe([(4.0, 0.0), (9.0, 8.0), (10.0, 24.0), (6.0, 44.0),
                                          (2.0, 60.0), (1.0, 64.0)], 14), zaxis),
        ("SM_Bchbx_Bulb", lambda: lathe([(1.2, -6.0), (3.2, -3.0), (3.6, 1.0), (2.4, 4.0),
                                         (1.2, 6.0)], 12), origin),
        ("SM_Bchbx_Bottle", lambda: lathe([(3.2, 0.0), (3.2, 15.0), (2.8, 19.0), (1.5, 24.0),
                                           (1.5, 29.0), (2.1, 30.0), (2.1, 32.0)], 12), zaxis),
        ("SM_Bchbx_Canopy", lambda: lathe([(110.0, 0.0), (98.0, 5.0), (68.0, 19.0), (32.0, 31.0),
                                           (7.0, 37.0), (2.5, 40.0)], 12), zaxis),
    ]
    for name, data, centre_of in specs:
        verts, tris = data()
        if not verts or not tris:
            raise RuntimeError(f"mesh {name} generated no triangles")
        key = name.replace("SM_Bchbx_", "").lower()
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
            log(f"sand material: custom input {k} did not connect")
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
    name = "M_Bchbx_Sand"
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
    MAT["sand"] = make_sand()
    bump("materials_made")
    specs = {   # key: (fallback name, rgb linear, rough, metal, emit)
        "sand_wet": ("M_Bchbx_SandWet", (0.25, 0.22, 0.17), 0.45, 0.0, 0.0),
        "canvas_white": ("M_Bchbx_CanvasWhite", (0.80, 0.79, 0.74), 0.9, 0.0, 0.0),
        "canvas_teal": ("M_Bchbx_CanvasTeal", (0.02, 0.23, 0.26), 0.88, 0.0, 0.0),
        "canvas_navy": ("M_Bchbx_CanvasNavy", (0.015, 0.035, 0.10), 0.88, 0.0, 0.0),
        "cushion_white": ("M_Bchbx_CushionWhite", (0.83, 0.82, 0.79), 0.92, 0.0, 0.0),
        "cushion_teal": ("M_Bchbx_CushionTeal", (0.02, 0.19, 0.21), 0.92, 0.0, 0.0),
        "cushion_navy": ("M_Bchbx_CushionNavy", (0.02, 0.04, 0.10), 0.92, 0.0, 0.0),
        "pillow_coral": ("M_Bchbx_PillowCoral", (0.58, 0.17, 0.11), 0.9, 0.0, 0.0),
        "towel_white": ("M_Bchbx_TowelWhite", (0.86, 0.85, 0.82), 0.95, 0.0, 0.0),
        "grey_base": ("M_Bchbx_GreyBase", (0.30, 0.30, 0.31), 0.8, 0.0, 0.0),
        "deck_edge": ("M_Bchbx_DeckEdge", (0.15, 0.16, 0.17), 0.65, 0.25, 0.0),
        "dark_panel": ("M_Bchbx_DarkPanel", (0.018, 0.022, 0.028), 0.45, 0.25, 0.0),
        "white_paint": ("M_Bchbx_WhitePaint", (0.76, 0.76, 0.75), 0.55, 0.0, 0.0),
        "soil": ("M_Bchbx_Soil", (0.028, 0.026, 0.024), 0.98, 0.0, 0.0),
        "coal": ("M_Bchbx_Coal", (0.014, 0.014, 0.015), 0.9, 0.0, 0.0),
        "flame_o": ("M_Bchbx_FlameOrange", (1.0, 0.36, 0.05), 0.4, 0.0, 3.0),
        "flame_y": ("M_Bchbx_FlameYellow", (1.0, 0.72, 0.25), 0.4, 0.0, 4.0),
        "bottle_teal": ("M_Bchbx_BottleTeal", (0.02, 0.13, 0.10), 0.15, 0.0, 0.7),
        "bottle_rose": ("M_Bchbx_BottleRose", (0.30, 0.09, 0.12), 0.15, 0.0, 0.7),
        "bottle_white": ("M_Bchbx_BottleWhite", (0.55, 0.54, 0.50), 0.2, 0.0, 0.4),
        "led_warm": ("M_Bchbx_LedWarm", (1.0, 0.62, 0.30), 0.5, 0.0, 6.0),
        "pool_floor": ("M_Bchbx_PoolFloor", (0.30, 0.52, 0.52), 0.3, 0.0, 0.0),
    }
    for key, (nm, rgb, rough, metal, emit) in specs.items():
        MAT[key] = make_mat(nm, rgb, rough, metal, emit)
        bump("materials_made")
    reuse_or_make("black", BLACK_METAL, "M_Bchbx_Black", (0.012, 0.012, 0.013), 0.35, 0.4)
    reuse_or_make("steel", STEEL, "M_Bchbx_Steel", (0.56, 0.56, 0.57), 0.32, 1.0)
    reuse_or_make("stone_white", STONE_WHITE, "M_Bchbx_StoneWhite", (0.72, 0.71, 0.68), 0.6)
    reuse_or_make("glass", GLASS_TEAL, "M_Bchbx_Glass", (0.03, 0.10, 0.12), 0.08, 0.4)
    reuse_or_make("bulb", BULB_WARM, "M_Bchbx_BulbWarm", (1.0, 0.78, 0.5), 0.4, 0.0, 10.0)
    reuse_or_make("leaf_a", LEAF_A_MAT, "M_Bchbx_LeafA", (0.05, 0.11, 0.04), 0.75)
    reuse_or_make("leaf_b", LEAF_B_MAT, "M_Bchbx_LeafB", (0.06, 0.12, 0.04), 0.75)
    reuse_or_make("pool_water", POOL_WATER, "M_Bchbx_PoolWater", (0.10, 0.35, 0.38), 0.08)
    log("materials: %d made in %s, %d reused from main" % (CNT.get("materials_made", 0), GAME,
                                                           CNT.get("materials_reused", 0)))


# ------------------------------------------------------------------ local frame
class Frame:
    """Local frame: lx forward (toward the water), ly left along the shore, lz up from the sand top
    (the traced deck paving + SAND_UP; the deck paving itself is at local lz -6.5)."""

    def __init__(self, bt, ox, oy, oz, yaw, rng):
        self.b, self.ox, self.oy, self.oz, self.yaw, self.rng = bt, ox, oy, oz, yaw, rng
        self.place_name = ""   # set by try_club; the pool builder signs its club with it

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
        (post, disc, bowl, flame, bottle). Mesh long axes are built along local y unless noted."""
        x, y = self.at(lx, ly)
        self.b.add(key, mesh, mat,
                   xform(x, y, self.oz + lz, yaw=self.yaw + dyaw, sx=sx, sy=sy, sz=sz,
                         pitch=pitch, roll=roll), shadow)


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


def slug_of(name):
    s = "".join(c if c.isalnum() else "_" for c in name.lower()).strip("_")
    return s[:16] or "club"


def add_text(f, label, text, lx, ly, lz, size):
    x, y = f.at(lx, ly)
    TEXTS.append((label, text, x, y, f.oz + lz, f.yaw, size))
    bump("signs")


def add_light(f, label, lx, ly, lz, cd, radius, color=(255, 190, 130)):
    x, y = f.at(lx, ly)
    LIGHTS.append((slug_of(f.place_name) + "_" + label, x, y, f.oz + lz, cd, radius, color))
    bump("lights")


# ------------------------------------------------------------------ shared pieces
def sand_tray9(f):
    """Sand tray lx -185..225, ly -450..450 (9 m module): flat dry sand, a wet band at the water
    (+lx) edge, two stepped sand lips descending toward the water edge of the club strip, and
    grey composite edge beams on the landward and end sides (the water side is open, lips only)."""
    f.put("sand", MESH["slab"], MAT["sand"], -30.0, 0.0, -3.0, sx=3.1, sy=9.0, sz=1.0, shadow=False)
    f.put("sand_wet", MESH["slab"], MAT["sand_wet"], 155.0, 0.0, -3.8, sx=0.6, sy=9.0, sz=1.0, shadow=False)
    # stepped lips from the sand top (lz 0) down toward the deck paving (lz -6.5), edge to edge
    f.put("sand_lip", MESH["slab"], MAT["sand"], 195.0, 0.0, -4.0, sx=0.2, sy=9.0, sz=4.0 / 6.0, shadow=False)
    f.put("sand_lip_wet", MESH["slab"], MAT["sand_wet"], 215.0, 0.0, -5.0, sx=0.2, sy=9.0, sz=2.0 / 6.0, shadow=False)
    f.put("tray_edge", MESH["beam"], MAT["deck_edge"], -195.0, 0.0, -0.5, sx=1.0, sy=9.4, sz=1.0)
    for ly in (-460.0, 460.0):
        f.put("tray_edge", MESH["beam"], MAT["deck_edge"], 0.0, ly, -0.5, dyaw=90.0, sx=1.0, sy=3.7, sz=1.0)
    bump("sand_trays")


def corner_sign(f, name, z_panel=205.0, size=24.0, lx=-160.0, ly_c=-285.0):
    """Lit name sign on two posts at the land-side corner of a place, facing the water (+lx)."""
    plen = min(760.0, max(330.0, len(name) * size * 0.72 + 90.0))
    for sgn in (-1.0, 1.0):
        # post foot buried 3 cm in the sand/plinth, top at the panel centre so the panel is carried by the posts
        f.put("sign_post", MESH["fin"], MAT["black"], lx - 6.0, ly_c + sgn * (plen / 2 - 18.0),
              (z_panel - 3.0) / 2.0, sx=1.4, sy=1.4, sz=(z_panel + 3.0) / 110.0)
    f.put("sign_panel", MESH["signpanel"], MAT["dark_panel"], lx, ly_c, z_panel, sx=1.0, sy=plen / 1000.0, sz=1.0)
    f.put("sign_trim", MESH["slab"], MAT["led_warm"], lx + 6.0, ly_c, z_panel - 30.0,
          sx=0.08, sy=plen / 100.0, sz=0.5, shadow=False)
    add_text(f, "sign_" + str(len(TEXTS)), name, lx + 9.0, ly_c, z_panel, size)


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
    f.put("lantern_base", MESH["disc"], MAT["black"], lx, ly, -1.0, sx=0.4, sy=0.4, sz=1.0)
    f.put("lantern_bulb", MESH["bulb"], MAT["bulb"], lx, ly, 14.0, sx=1.5, sy=1.5, sz=1.5, shadow=False)
    f.put("lantern_cap", MESH["disc"], MAT["black"], lx, ly, 24.0, sx=0.4, sy=0.4, sz=1.0)
    bump("lanterns")


def side_table(f, lx, ly, with_bottle=True):
    f.put("table_base", MESH["disc"], MAT["black"], lx, ly, -1.0, sx=0.85, sy=0.85, sz=1.0)
    f.put("table_post", MESH["post"], MAT["black"], lx, ly, 4.0, sx=0.9, sy=0.9, sz=0.5)
    f.put("table_top", MESH["disc"], MAT["stone_white"], lx, ly, 54.0, sx=0.85, sy=0.85, sz=1.0)
    bump("side_tables")
    if with_bottle:
        f.put("bottle_counter", MESH["bottle"], MAT["bottle_teal"], lx + 8.0, ly - 6.0, 60.9,
              dyaw=f.rng.uniform(0.0, 360.0), sx=0.9, sy=0.9, sz=0.9, shadow=False)
        bump("bottles")


def umbrella(f, lx, ly, canopy_mat, canopy_key):
    # 92 cm cast base: it is 90 cm from the side-table base, clear of it (a 55 cm base read as a toy)
    f.put("umbrella_base", MESH["disc"], MAT["grey_base"], lx, ly, -1.0, sx=1.0, sy=1.0, sz=1.4)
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
    f.put(cushion_key, MESH["cushion"], cushion_mat, lx, ly, 57.5, sx=0.95, sy=1.0, sz=1.0)
    # the mattress lies along the bed (long axis x, like the base and slats): a 90-degree turn made it
    # 35 cm wider than the base on both sides and 126 cm short of it; the pillow rests on it now
    f.put(pillow_key, MESH["cushionsq"], pillow_mat, lx - 58.0, ly, 77.6, dyaw=90.0, sx=0.9, sy=0.9, sz=0.9)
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
        f.put("cabana_beam_x", MESH["beam"], MAT["white_paint"], cx, cy + b, 258.0, dyaw=90.0, sx=1.4, sy=2.1, sz=1.4)
    f.put(roof_key, MESH["slab"], roof_mat, cx, cy, 270.0, sx=2.5, sy=3.1, sz=1.0)
    # back curtain (land side) and side curtains; the water side stays open. They hang from the beams
    # to the sand (a 1.47 curtain stopped 31 cm above the sand and read as floating) and stay inside
    # the posts (a 0.86/0.75 curtain ran through them).
    f.put(curtain_key, MESH["curtain"], curtain_mat, cx - 105.0, cy, 125.0, sx=1.0, sy=0.82, sz=1.68)
    for b in (-125.0, 125.0):
        f.put(curtain_key, MESH["curtain"], curtain_mat, cx, cy + b, 125.0, dyaw=90.0, sx=1.0, sy=0.68, sz=1.68)
    # hanging lantern from the front beam
    f.put("cabana_lantern_wire", MESH["fin"], MAT["black"], cx + 105.0, cy, 233.0, sx=0.4, sy=0.4, sz=0.3, shadow=False)
    f.put("cabana_lantern", MESH["bulb"], MAT["bulb"], cx + 105.0, cy, 212.0, sx=1.3, sy=1.3, sz=1.3, shadow=False)
    daybed(f, cx + 15.0, cy, cushion_mat, cushion_key, pillow_mat, pillow_key)
    bump("cabanas")


def sofa(f, lx, ly, facing):
    """220 cm sofa at (lx, ly) facing `facing` degrees in the frame plane (0 = +lx, toward the water).
    Grey base and back panel, white seat and back cushions, coral and teal accent pillows."""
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


def festoon_line(f, p0, p1, sag=40.0):
    """One sagging festoon wire from local p0 to p1 (both (lx, ly, lz)): wire segments and warm bulbs."""
    span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    sag = min(sag, span * 0.08)
    pts = []
    for k in range(5):
        t = k / 4.0
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * math.sin(math.pi * t)))
    for k in range(4):
        seg_post(f, "festoon_wire", MAT["black"], pts[k], pts[k + 1], 0.35)
        bump("festoon_wires")
    for t in (0.16, 0.34, 0.5, 0.66, 0.84):
        wx = p0[0] + (p1[0] - p0[0]) * t
        wy = p0[1] + (p1[1] - p0[1]) * t
        wz = p0[2] + (p1[2] - p0[2]) * t - sag * math.sin(math.pi * t)
        f.put("festoon_bulb", MESH["bulb"], MAT["bulb"], wx, wy, wz - 6.0, sx=0.85, sy=0.85, sz=0.85, shadow=False)
        bump("festoon_bulbs")


def string_lights(f, corners, pole_h=320.0):
    """String-light poles at the (lx, ly) corners, sagging wires looped corner to corner, warm bulbs."""
    tops = []
    for (lx, ly) in corners:
        f.put("string_pole", MESH["post"], MAT["black"], lx, ly, -2.0, sx=1.4, sy=1.4, sz=pole_h / 100.0)
        f.put("string_base", MESH["disc"], MAT["black"], lx, ly, -1.0, sx=0.5, sy=0.5, sz=1.0)
        tops.append((lx, ly, pole_h - 5.0))
        bump("string_poles")
    for i in range(len(tops)):
        festoon_line(f, tops[i], tops[(i + 1) % len(tops)])


# ------------------------------------------------------------------ the modules
def build_sand(f):
    sand_tray9(f)
    cushions = [(MAT["cushion_white"], "cushion_white", MAT["pillow_coral"], "pillow_coral"),
                (MAT["cushion_teal"], "cushion_teal", MAT["towel_white"], "pillow_white"),
                (MAT["cushion_white"], "cushion_white", MAT["cushion_navy"], "pillow_navy")]
    for i, ly in enumerate((-280.0, 0.0, 280.0)):
        cm, ck, pm, pk = cushions[i]
        daybed(f, -30.0, ly, cm, ck, pm, pk)
    umbrella(f, -30.0, -140.0, MAT["canvas_teal"], "umbrella_teal")
    umbrella(f, -30.0, 140.0, MAT["canvas_white"], "umbrella_white")
    side_table(f, 60.0, -140.0)
    side_table(f, 60.0, 140.0)
    lantern_ground(f, 140.0, -140.0)
    lantern_ground(f, 140.0, 140.0)
    planter(f, 150.0, -360.0, 0.0, "palm")
    planter(f, 150.0, 360.0, 0.0, "shrub")
    add_light(f, "light_sand", 20.0, 0.0, 210.0, 60.0, 900.0)


def build_cabanas(f):
    sand_tray9(f)
    cabana(f, -20.0, -240.0, MAT["canvas_white"], "cabana_roof_white", MAT["canvas_teal"], "curtain_teal",
           MAT["cushion_white"], "cushion_white", MAT["pillow_coral"], "pillow_coral")
    cabana(f, -20.0, 240.0, MAT["canvas_teal"], "cabana_roof_teal", MAT["canvas_white"], "curtain_white",
           MAT["cushion_teal"], "cushion_teal", MAT["towel_white"], "pillow_white")
    planter(f, 145.0, 0.0, 0.0, "shrub")
    lantern_ground(f, 150.0, -400.0)
    lantern_ground(f, 150.0, 400.0)
    add_light(f, "light_cabanas", 40.0, 0.0, 230.0, 70.0, 950.0)


def fire_pit(f):
    for i in range(9):
        phi = 2.0 * math.pi * i / 9.0
        lx, ly = 80.0 * math.cos(phi), 80.0 * math.sin(phi)
        # 46-59 cm ring blocks (was 84-100 cm: they filled each other's space), each set 2 cm
        # into the sand so the smaller blocks do not float
        s = f.rng.uniform(0.55, 0.7)
        sv = s * f.rng.uniform(0.85, 1.1)
        f.put("fire_stone", MESH["stone"], MAT["stone_white"], lx, ly, 16.0 * sv - 2.0,
              dyaw=math.degrees(phi) + 90.0, sx=s, sy=s, sz=sv)
        bump("fire_stones")
    f.put("fire_bowl", MESH["bowl"], MAT["black"], 0.0, 0.0, 6.0, sx=1.05, sy=1.05, sz=1.1)
    f.put("fire_coal", MESH["disc"], MAT["coal"], 0.0, 0.0, 24.0, sx=0.85, sy=0.85, sz=1.0, shadow=False)
    for ang in (20.0, 80.0, 140.0):
        r = math.radians(ang)
        seg_post(f, "fire_log", MAT["coal"],
                 (-34.0 * math.cos(r), -34.0 * math.sin(r), 34.0),
                 (34.0 * math.cos(r), 34.0 * math.sin(r), 34.0), 2.0)
        bump("fire_logs")
    f.put("flame_o", MESH["flame"], MAT["flame_o"], 0.0, 0.0, 30.0, sx=1.0, sy=1.0, sz=1.0, shadow=False)
    f.put("flame_y", MESH["flame"], MAT["flame_y"], 4.0, -3.0, 32.0, sx=0.55, sy=0.55, sz=0.62, shadow=False)
    f.put("flame_o2", MESH["flame"], MAT["flame_o"], -14.0, 10.0, 29.0, dyaw=70.0, sx=0.65, sy=0.65, sz=0.72, shadow=False)
    bump("fire_pits")
    add_light(f, "light_fire", 0.0, 0.0, 150.0, 45.0, 750.0, color=(255, 150, 80))


def build_firepit(f):
    sand_tray9(f)
    fire_pit(f)
    # two sofas along the shore facing each other across the fire, armchairs at the land/water ends;
    # every footprint stays inside the sand tray (lx -185..225, ly -450..450)
    sofa(f, 0.0, -190.0, 90.0)
    sofa(f, 0.0, 190.0, 270.0)
    armchair(f, -145.0, 0.0, 0.0)
    armchair(f, 145.0, 0.0, 180.0)
    string_lights(f, [(-130.0, -390.0), (130.0, -390.0), (130.0, 390.0), (-130.0, 390.0)])
    add_light(f, "light_firepit", 0.0, 0.0, 240.0, 60.0, 950.0)


def build_lifeguard(f):
    sand_tray9(f)
    for a in (-55.0, 55.0):
        for b in (-55.0, 55.0):
            seg_post(f, "guard_leg", MAT["white_paint"], (a, b, -2.0), (a * 0.72, b * 0.72, 179.0), 1.7)
            bump("guard_legs")
    for a in (-50.0, 50.0):
        seg_post(f, "guard_brace", MAT["white_paint"], (a, -52.0, 62.0), (a, 52.0, 62.0), 0.9)
    f.put("guard_platform", MESH["slab"], MAT["white_paint"], 0.0, 0.0, 182.0, sx=1.15, sy=1.15, sz=1.2)
    for (lx, top) in ((-78.0, 178.0), (-101.0, 140.0), (-124.0, 102.0), (-147.0, 64.0), (-170.0, 26.0)):
        # solid stone steps from the sand up to the platform edge (top at `top`, bottom buried in the
        # sand); five steps now, so the last one lands at the platform instead of 38 cm below it
        f.put("guard_step", MESH["slab"], MAT["deck_edge"], lx, 0.0, (top - 2.0) / 2.0,
              sx=0.3, sy=0.9, sz=(top + 2.0) / 6.0)
        bump("guard_steps")
    f.put("guard_seat", MESH["cushionsq"], MAT["pillow_coral"], -12.0, 0.0, 195.5, sx=1.0, sy=1.0, sz=1.0)
    f.put("guard_back", MESH["backcush"], MAT["pillow_coral"], -42.0, 0.0, 222.0, sx=1.0, sy=0.55, sz=1.0)
    for a in (-42.0, 42.0):
        for b in (-42.0, 42.0):
            f.put("guard_roofpost", MESH["fin"], MAT["white_paint"], a, b, 248.0, sx=1.1, sy=1.1, sz=124.0 / 110.0)
    f.put("guard_roof", MESH["slab"], MAT["canvas_white"], 0.0, 0.0, 313.0, sx=1.3, sy=1.3, sz=1.0)
    f.put("guard_board", MESH["board"], MAT["white_paint"], 72.0, 128.0, 148.0, sx=1.0, sy=1.0, sz=1.0)
    f.put("guard_board_stripe", MESH["slab"], MAT["pillow_coral"], 77.0, 128.0, 190.0, sx=0.05, sy=0.5, sz=2.2, shadow=False)
    for i in range(3):
        if i % 2:
            f.put("stack_teal", MESH["cushion"], MAT["cushion_teal"], -115.0, 155.0, 11.0 + i * 21.5,
                  dyaw=90.0 + i * 7.0, sx=0.95, sy=1.0, sz=1.0)
        else:
            f.put("stack_white", MESH["cushion"], MAT["cushion_white"], -115.0, 155.0, 11.0 + i * 21.5,
                  dyaw=90.0 + i * 7.0, sx=0.95, sy=1.0, sz=1.0)
        bump("guard_stacked_cushions")
    # the stand's own name board, facing the water
    f.put("guard_sign", MESH["signpanel"], MAT["dark_panel"], 60.0, 0.0, 205.0, sx=1.0, sy=0.22, sz=0.8)
    add_text(f, "guard_sign_text", "LIFEGUARD", 66.0, 0.0, 205.0, 24.0)
    bump("lifeguards")
    add_light(f, "light_lifeguard", 0.0, 0.0, 260.0, 50.0, 800.0)


def bar_counter(f, lx, length, with_stools):
    """Dry bar counter run along ly at lx: plinth, fluted front, top, LED strip, foot rail, stools."""
    f.put("bar_plinth", MESH["beam"], MAT["deck_edge"], lx, 0.0, 5.0, sx=3.0, sy=length / 100.0, sz=1.0)
    f.put("bar_base", MESH["barbase"], MAT["dark_panel"], lx, 0.0, 66.5, sx=1.0, sy=length / 100.0, sz=1.0)
    f.put("bar_top", MESH["slab"], MAT["stone_white"], lx, 0.0, 124.0, sx=0.85, sy=(length + 20.0) / 100.0, sz=0.7)
    nfin = int((length - 60.0) / 20.0) + 1
    for i in range(nfin):
        ly = -length / 2 + 30.0 + i * 20.0
        f.put("bar_fin", MESH["fin"], MAT["black"], lx + 33.0, ly, 66.5, sx=1.0, sy=1.0, sz=1.0)
        bump("bar_fins")
    f.put("bar_led", MESH["slab"], MAT["led_warm"], lx + 39.0, 0.0, 117.0,
          sx=0.06, sy=length / 100.0, sz=0.4, shadow=False)
    f.put("bar_rail", MESH["tube"], MAT["steel"], lx + 58.0, 0.0, 28.0, sx=0.8, sy=length / 100.0, sz=0.8)
    for ly in range(int(-length / 2 + 60.0), int(length / 2 - 40.0), 180):
        seg_post(f, "bar_rail_bracket", MAT["steel"], (lx + 30.0, float(ly), 28.0), (lx + 58.0, float(ly), 28.0), 0.55)
        bump("bar_rail_brackets")
    bump("bars")
    if with_stools:
        nst = max(3, int(length / 200.0))
        for i in range(nst):
            ly = -length / 2 + 110.0 + i * (length - 220.0) / max(1, nst - 1)
            f.put("stool_base", MESH["disc"], MAT["black"], lx + 88.0, ly, -1.0, sx=0.7, sy=0.7, sz=1.0)
            f.put("stool_post", MESH["post"], MAT["steel"], lx + 88.0, ly, 4.0, sx=1.2, sy=1.2, sz=0.66)
            f.put("stool_seat", MESH["disc"], MAT["cushion_teal"], lx + 88.0, ly, 70.0, sx=0.55, sy=0.55, sz=1.0)
            bump("bar_stools")


def back_bar(f, lx, length, shelves=3):
    """Back-bar cabinet, glass backing, lit bottle shelves, uprights (dry boardwalk bar)."""
    f.put("backbar_cabinet", MESH["cabinet"], MAT["dark_panel"], lx, 0.0, 44.0, sx=1.0, sy=length / 100.0, sz=1.0)
    f.put("backbar_top", MESH["slab"], MAT["grey_base"], lx, 0.0, 90.5, sx=0.5, sy=length / 100.0, sz=0.5)
    f.put("backbar_glass", MESH["glasspanel"], MAT["glass"], lx - 17.0, 0.0, 195.0, sx=1.0, sy=length / 100.0, sz=1.3)
    for sgn in (-1.0, 1.0):
        f.put("backbar_upright", MESH["fin"], MAT["black"], lx - 8.0, sgn * (length / 2 - 20.0), 160.0,
              sx=1.4, sy=1.4, sz=290.0 / 110.0)
    mats = [(MAT["bottle_teal"], "bottle_teal"), (MAT["bottle_rose"], "bottle_rose"),
            (MAT["bottle_white"], "bottle_white")]
    for si in range(shelves):
        sz_ = 150.0 + si * 45.0
        f.put("backbar_shelf", MESH["slab"], MAT["steel"], lx - 3.0, 0.0, sz_, sx=0.26, sy=length / 100.0, sz=0.4)
        # warm LED strip on the back edge of each shelf, behind the bottles: the backing glass reads lit
        f.put("backbar_led", MESH["slab"], MAT["led_warm"], lx - 14.0, 0.0, sz_ + 1.5,
              sx=0.04, sy=length / 100.0, sz=0.1, shadow=False)
        bump("backbar_leds")
        for i, ly in enumerate(range(int(-length / 2 + 45.0), int(length / 2 - 40.0), 52)):
            bm, bk = mats[(i + si) % 3]
            # bottle base 0.3 cm into the shelf: it used to sit exactly on it (coplanar)
            f.put(bk, MESH["bottle"], bm, lx - 3.0, float(ly) + (si % 2) * 17.0, sz_ + 0.9,
                  dyaw=f.rng.uniform(0.0, 360.0), sx=0.95, sy=0.95, sz=f.rng.uniform(0.9, 1.12), shadow=False)
            bump("bottles")


def build_drybar(f):
    """Boardwalk bar: dry counter with stools on the water side, back-bar landward, slatted canopy."""
    sand_tray9(f)
    bar_counter(f, -30.0, 640.0, True)
    back_bar(f, -165.0, 600.0, shelves=2)
    for a in (-165.0, 60.0):
        for b in (-300.0, 300.0):
            f.put("tiki_post", MESH["fin"], MAT["black"], a, b, 138.0, sx=1.5, sy=1.5, sz=280.0 / 110.0)
    for a in (-165.0, 60.0):
        f.put("tiki_beam_y", MESH["beam"], MAT["black"], a, 0.0, 272.0, sx=1.3, sy=6.5, sz=1.3)
    for b in (-300.0, 300.0):
        f.put("tiki_beam_x", MESH["beam"], MAT["black"], -52.5, b, 272.0, dyaw=90.0, sx=1.3, sy=2.25, sz=1.3)
    for ly in range(-260, 261, 80):
        f.put("tiki_slat", MESH["beam"], MAT["deck_edge"], -52.0, float(ly), 283.0, dyaw=90.0, sx=0.8, sy=2.4, sz=0.8)
        bump("tiki_slats")
    f.put("tiki_canopy", MESH["slab"], MAT["canvas_teal"], -52.0, 0.0, 290.0, sx=2.55, sy=6.6, sz=1.0)
    f.put("tiki_sign_panel", MESH["signpanel"], MAT["dark_panel"], 68.0, 0.0, 238.0, sx=1.0, sy=0.72, sz=0.9)
    add_text(f, "tiki_sign_text", "BOARDWALK BAR", 76.0, 0.0, 238.0, 40.0)
    for ly in (-160.0, 0.0, 160.0):
        f.put("tiki_bulb", MESH["bulb"], MAT["bulb"], 58.0, ly, 259.0, sx=0.8, sy=0.8, sz=0.8, shadow=False)
        bump("tiki_bulbs")
    lantern_ground(f, 150.0, -400.0)
    planter(f, 150.0, 360.0, 0.0, "palm")
    add_light(f, "light_drybar", -40.0, 0.0, 240.0, 90.0, 1000.0)


def build_gazebo(f):
    """Hexagonal gazebo lounge on a sand tray: six posts, ring beams, faceted canopy roof,
    two armchairs and a side table inside, a daybed at each end of the module."""
    sand_tray9(f)
    posts = []
    for k in range(6):
        a = math.radians(60.0 * k)
        px, py = 170.0 * math.cos(a), 170.0 * math.sin(a)
        posts.append((px, py))
        # post tops at lz 252, exactly under the canopy's flat underside (no poke-through)
        f.put("gazebo_post", MESH["fin"], MAT["white_paint"], px, py, 125.0, sx=1.4, sy=1.4, sz=254.0 / 110.0)
        bump("gazebo_posts")
    for i in range(6):
        ax, ay = posts[i]
        bx, by = posts[(i + 1) % 6]
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        theta = math.degrees(math.atan2(by - ay, bx - ax))
        f.put("gazebo_beam", MESH["beam"], MAT["white_paint"], mx, my, 244.0, dyaw=theta - 90.0, sx=1.2, sy=1.7, sz=1.2)
        bump("gazebo_beams")
    f.put("gazebo_roof", MESH["canopy"], MAT["canvas_teal"], 0.0, 0.0, 252.0, sx=1.65, sy=1.65, sz=1.15)
    f.put("gazebo_finial", MESH["bulb"], MAT["white_paint"], 0.0, 0.0, 302.0, sx=1.2, sy=1.2, sz=1.2, shadow=False)
    for ang in (30.0, 150.0, 270.0):
        r = math.radians(ang)
        hx, hy = 150.0 * math.cos(r), 150.0 * math.sin(r)
        f.put("gazebo_wire", MESH["fin"], MAT["black"], hx, hy, 232.0, sx=0.3, sy=0.3, sz=0.25, shadow=False)
        f.put("gazebo_lantern", MESH["bulb"], MAT["bulb"], hx, hy, 211.0, sx=1.1, sy=1.1, sz=1.1, shadow=False)
        bump("gazebo_lanterns")
    armchair(f, -110.0, 0.0, 0.0)
    armchair(f, 110.0, 0.0, 180.0)
    side_table(f, 0.0, 0.0, with_bottle=False)
    daybed(f, -20.0, -385.0, MAT["cushion_white"], "cushion_white", MAT["pillow_coral"], "pillow_coral")
    daybed(f, -20.0, 385.0, MAT["cushion_teal"], "cushion_teal", MAT["towel_white"], "pillow_white")
    side_table(f, -140.0, -265.0)
    side_table(f, -140.0, 265.0)
    lantern_ground(f, 145.0, -180.0)
    lantern_ground(f, 145.0, 180.0)
    planter(f, 150.0, -360.0, 0.0, "palm")
    planter(f, 150.0, 360.0, 0.0, "shrub")
    bump("gazebos")
    add_light(f, "light_gazebo", 0.0, 0.0, 220.0, 55.0, 900.0)


def build_pool(f):
    """Beachside pool with swim-up bar on a stone plinth (plinth top at local lz P=2; the deck
    paving is lz -6.5). Open raised basin: floor, four walls, a water slab, coping, entry steps
    inside the far end and outside it. The swim-up counter steps from the deck well, over the
    south wall, into the water; stools stand in the water at its front, a foot rail runs along
    it, and the back shelf with lit bottles stands behind the counter in the well, under a
    slatted canopy. Festoon wires run from the canopy over the water to two poles."""
    P_ = 2.0
    f.put("pool_plinth", MESH["slab"], MAT["stone_white"], 0.0, 0.0, P_ - 4.0, sx=4.0, sy=9.0, sz=8.0 / 6.0)
    # basin floor and water (water ends at the south face of the lowest entry tread)
    f.put("pool_floor", MESH["slab"], MAT["pool_floor"], 0.0, 60.0, P_ + 3.0, sx=2.52, sy=5.92, sz=1.0, shadow=False)
    f.put("pool_water", MESH["slab"], MAT["pool_water"], 0.0, 25.0, P_ + 10.0, sx=2.44, sy=5.18, sz=8.0 / 6.0, shadow=False)
    # walls: side walls full length, end walls between them (butt edge to edge, no overlap)
    for sgn in (-1.0, 1.0):
        f.put("pool_wall", MESH["slab"], MAT["stone_white"], sgn * 138.0, 60.0, P_ + 14.0, sx=0.24, sy=6.40, sz=28.0 / 6.0)
    f.put("pool_wall_end", MESH["slab"], MAT["stone_white"], 0.0, -248.0, P_ + 14.0, sx=2.52, sy=0.24, sz=28.0 / 6.0)
    f.put("pool_wall_end", MESH["slab"], MAT["stone_white"], 0.0, 368.0, P_ + 14.0, sx=2.52, sy=0.24, sz=28.0 / 6.0)
    # coping: side strips full length incl. corners, end strips between them; the south strip is
    # split around the counter (two 10 cm pieces between side coping and counter)
    for sgn in (-1.0, 1.0):
        f.put("pool_coping", MESH["slab"], MAT["stone_white"], sgn * 138.0, 60.0, P_ + 31.0, sx=0.36, sy=6.52, sz=1.0)
        f.put("pool_coping_south_bit", MESH["slab"], MAT["stone_white"], sgn * 115.0, -248.0, P_ + 31.0, sx=0.10, sy=0.36, sz=1.0)
    f.put("pool_coping_north", MESH["slab"], MAT["stone_white"], 0.0, 368.0, P_ + 31.0, sx=2.40, sy=0.36, sz=1.0)
    # entry steps inside the north end, descending from the north wall into the water
    for (ly_c, top) in ((344.0, P_ + 22.0), (320.0, P_ + 17.0), (296.0, P_ + 12.0)):
        f.put("pool_step_in", MESH["slab"], MAT["stone_white"], 0.0, ly_c, (P_ + 6.0 + top) / 2.0,
              sx=2.52, sy=0.24, sz=(top - (P_ + 6.0)) / 6.0)
        bump("pool_steps")
    # entry steps outside the north end, up the plinth to the coping
    f.put("pool_step_out", MESH["slab"], MAT["stone_white"], 0.0, 400.0, (P_ + P_ + 18.0) / 2.0, sx=1.60, sy=0.28, sz=18.0 / 6.0)
    f.put("pool_step_out", MESH["slab"], MAT["stone_white"], 0.0, 432.0, (P_ + P_ + 6.0) / 2.0, sx=1.60, sy=0.36, sz=6.0 / 6.0)
    bump("pool_steps")
    # swim-up counter in three butted segments: deck well, over the south wall, into the water
    f.put("swim_counter_well", MESH["barbase"], MAT["dark_panel"], 0.0, -276.0, P_ + 37.0, dyaw=90.0, sx=0.53, sy=2.2, sz=74.0 / 110.0)
    f.put("swim_counter_wall", MESH["barbase"], MAT["dark_panel"], 0.0, -248.0, 30.0 + 23.0, dyaw=90.0, sx=0.40, sy=2.2, sz=46.0 / 110.0)
    f.put("swim_counter_water", MESH["barbase"], MAT["dark_panel"], 0.0, -220.0, P_ + 6.0 + 34.0, dyaw=90.0, sx=0.53, sy=2.2, sz=68.0 / 110.0)
    f.put("swim_top", MESH["slab"], MAT["stone_white"], 0.0, -248.0, P_ + 78.0, sx=2.44, sy=1.00, sz=8.0 / 6.0)
    for lx_i in range(-100, 101, 20):
        f.put("swim_fin", MESH["fin"], MAT["black"], float(lx_i), -201.0, P_ + 39.0, dyaw=90.0, sx=1.0, sy=1.0, sz=66.0 / 110.0)
        bump("swim_fins")
    f.put("swim_led", MESH["slab"], MAT["led_warm"], 0.0, -202.0, P_ + 73.0, sx=2.0, sy=0.04, sz=2.0 / 6.0, shadow=False)
    f.put("swim_rail", MESH["tube"], MAT["steel"], 0.0, -185.0, P_ + 30.0, dyaw=90.0, sx=0.8, sy=2.0, sz=0.8)
    for lx_i in (-70.0, 70.0):
        seg_post(f, "swim_rail_bracket", MAT["steel"], (lx_i, -204.0, P_ + 30.0), (lx_i, -185.0, P_ + 30.0), 0.5)
    for lx_i in (-72.0, 0.0, 72.0):
        f.put("swim_stool_base", MESH["disc"], MAT["black"], lx_i, -155.0, P_ + 6.0, sx=0.7, sy=0.7, sz=0.7)
        f.put("swim_stool_post", MESH["post"], MAT["steel"], lx_i, -155.0, P_ + 6.0, sx=0.9, sy=0.9, sz=0.5)
        f.put("swim_stool_seat", MESH["disc"], MAT["cushion_teal"], lx_i, -155.0, P_ + 56.0, sx=0.5, sy=0.5, sz=1.0)
        bump("swim_stools")
    for lx_i in (-55.0, 55.0):
        f.put("swim_bottle_top", MESH["bottle"], MAT["bottle_rose"], lx_i, -225.0, P_ + 81.7, sx=0.85, sy=0.85, sz=0.85, shadow=False)
        bump("bottles")
    bump("swim-up bars")
    # back shelf in the well behind the counter
    f.put("shelf_cabinet", MESH["cabinet"], MAT["dark_panel"], 0.0, -380.0, P_ + 45.0, dyaw=90.0, sx=1.0, sy=1.7, sz=1.0)
    f.put("shelf_top", MESH["slab"], MAT["stone_white"], 0.0, -380.0, P_ + 92.5, sx=1.9, sy=0.5, sz=5.0 / 6.0)
    f.put("shelf_glass", MESH["glasspanel"], MAT["glass"], 0.0, -399.0, P_ + 135.0, dyaw=90.0, sx=1.0, sy=1.7, sz=1.0)
    for sgn in (-1.0, 1.0):
        f.put("shelf_upright", MESH["fin"], MAT["black"], sgn * 80.0, -388.0, P_ + 174.0, sx=1.2, sy=1.2, sz=168.0 / 110.0)
    bottle_mats = [(MAT["bottle_teal"], "sbottle_teal"), (MAT["bottle_rose"], "sbottle_rose"),
                   (MAT["bottle_white"], "sbottle_white")]
    for si, shelf_z in enumerate((P_ + 151.0, P_ + 196.0)):
        f.put("shelf_board", MESH["slab"], MAT["steel"], 0.0, -382.0, shelf_z + 1.5, sx=1.6, sy=0.24, sz=0.5, shadow=False)
        for i, lx_i in enumerate(range(-65, 80, 52)):
            bm, bk = bottle_mats[(i + si) % 3]
            # bottle base 0.3 cm into the shelf: it used to sit exactly on it (coplanar)
            f.put(bk, MESH["bottle"], bm, float(lx_i), -382.0, shelf_z + 2.7,
                  dyaw=f.rng.uniform(0.0, 360.0), sx=0.9, sy=0.9, sz=0.9 + (si % 2) * 0.15, shadow=False)
            bump("bottles")
    # LED strip on the back edge of the top shelf, behind the bottles: the backing glass reads lit
    f.put("shelf_led", MESH["slab"], MAT["led_warm"], 0.0, -390.0, P_ + 199.3, sx=1.6, sy=0.04, sz=0.1, shadow=False)
    for lx_i in (-50.0, 0.0, 50.0):
        f.put("sbottle_top", MESH["bottle"], MAT["bottle_teal"], lx_i, -375.0, P_ + 94.7, sx=0.9, sy=0.9, sz=0.9, shadow=False)
        bump("bottles")
    # canopy over the well and counter: four posts, front/back beams, side beams butting them, slats
    for px in (-175.0, 175.0):
        for py in (-400.0, -220.0):
            f.put("pool_canopy_post", MESH["fin"], MAT["black"], px, py, P_ + 136.0, sx=1.4, sy=1.4, sz=272.0 / 110.0)
            bump("pool_canopy_posts")
    for py in (-400.0, -220.0):
        f.put("pool_beam_x", MESH["beam"], MAT["black"], 0.0, py, P_ + 266.0, dyaw=90.0, sx=1.2, sy=3.7, sz=1.2)
    for px in (-175.0, 175.0):
        f.put("pool_beam_y", MESH["beam"], MAT["black"], px, -310.0, P_ + 266.0, dyaw=0.0, sx=1.2, sy=1.56, sz=1.2)
    for py in (-385.0, -330.0, -275.0):
        f.put("pool_slat", MESH["beam"], MAT["deck_edge"], 0.0, float(py), P_ + 277.4, dyaw=90.0, sx=0.7, sy=3.7, sz=0.7)
        bump("pool_slats")
    # festoon poles at the far corners of the plinth; two diagonal wires cross over the water
    # (different sags, so they pass one above the other at the crossing)
    for px in (-175.0, 175.0):
        f.put("pool_festoon_pole", MESH["post"], MAT["black"], px, 400.0, P_, sx=1.4, sy=1.4, sz=3.0)
        f.put("pool_festoon_base", MESH["disc"], MAT["black"], px, 400.0, P_, sx=0.35, sy=0.35, sz=0.7)
        bump("pool_festoon_poles")
    festoon_line(f, (175.0, -220.0, P_ + 260.0), (-175.0, 400.0, P_ + 296.0), sag=40.0)
    festoon_line(f, (-175.0, -220.0, P_ + 260.0), (175.0, 400.0, P_ + 296.0), sag=52.0)
    lantern_ground(f, -160.0, -335.0)
    lantern_ground(f, 160.0, -335.0)
    corner_sign(f, f.place_name or "BEACH CLUB", z_panel=210.0, size=24.0, lx=-160.0, ly_c=-285.0)
    add_light(f, "light_bar", 0.0, -300.0, 250.0, 80.0, 1000.0)
    add_light(f, "light_pool", 0.0, 80.0, 200.0, 45.0, 950.0, color=(190, 225, 255))
    bump("pools")


BUILDERS = {
    "pool": build_pool,
    "cabanas": build_cabanas,
    "sand": build_sand,
    "firepit": build_firepit,
    "lifeguard": build_lifeguard,
    "drybar": build_drybar,
    "gazebo": build_gazebo,
}

CLEAR_H = {   # clear height above the traced deck ground for each module kind
    "pool": 330.0,
    "cabanas": 320.0,   # the roof finial tops out 315.7 above the deck ground
    "sand": 320.0,
    "firepit": 360.0,
    "lifeguard": 360.0,
    "drybar": 340.0,
    "gazebo": 330.0,
}


# ------------------------------------------------------------------ slots and clearance
MODULE_SPACING = 980.0    # module centres 9.8 m apart along the shore (0.8 m gaps between trays)
MODULE_HALF = 470.0       # along-shore half length of a module check box (tray + end beams)
STRIP_HALF = 225.0        # cross-shore half width of the club strip (4.5 m)
WEST_CX = 5875.0          # west deck club strip centre x (5650..6100)
SOUTH_CY = -9625.0        # south deck club strip centre y (-9850..-9400)
WEST_DECK_Y = (-9900.0, 6500.0)
SOUTH_DECK_X = (6500.0, 24000.0)
SOUTH_DECK = (6500.0, 24000.0, -9900.0, -9000.0)   # known dry deck inside city_clear's WATER rect

# job 271 (hang_beach_club.py) tray rectangles, expanded 60 cm: never build on its trays.
# its thin sand slabs are under city_clear's surface threshold, so this hard exclusion is
# needed on top of the clearance check (its daybeds/cabanas/bars still block via Clearance).
EXCL_WEST_Y = [(-3770.0, -2530.0), (-5270.0, -4030.0), (-6770.0, -5530.0),
               (-2270.0, -1030.0), (-9770.0, -8530.0)]
EXCL_SOUTH_X = [(9630.0, 10870.0), (12630.0, 13870.0), (15630.0, 16870.0)]


def module_rect(shore, along):
    if shore == "west":
        return (WEST_CX - STRIP_HALF, WEST_CX + STRIP_HALF, along - MODULE_HALF, along + MODULE_HALF)
    return (along - MODULE_HALF, along + MODULE_HALF, SOUTH_CY - STRIP_HALF, SOUTH_CY + STRIP_HALF)


def blocked_why(clear, x0, x1, y0, y1, z0, z1, shore):
    """None when clear. On the south deck the coarse bay-water rectangle is waived for the known
    dry deck strip only, after every real obstacle box has been re-checked (bay_lamps_detail recipe)."""
    why = clear.blocked_by(x0, x1, y0, y1, z0, z1, margin=50.0)
    if why is None:
        return None
    if shore == "south" and why == "protected: bay water" \
            and SOUTH_DECK[0] <= x0 and x1 <= SOUTH_DECK[1] and SOUTH_DECK[2] <= y0 and y1 <= SOUTH_DECK[3]:
        q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))
        hits = sorted({clear.boxes[i][1] for i in clear._hits(q, 50.0) if clear.boxes[i][0] is not None})
        if hits:
            return ", ".join(hits)
        return None
    return why


def sample_ground(clear, x0, x1, y0, y1):
    xs = (x0 + 120.0, x1 - 120.0, (x0 + x1) / 2)
    ys = (y0 + 120.0, y1 - 120.0, (y0 + y1) / 2)
    pts = [(xs[0], ys[0]), (xs[1], ys[0]), (xs[1], ys[1]), (xs[0], ys[1]), (xs[2], ys[2])]
    zs = []
    for (x, y) in pts:
        z = clear.ground(x, y, DECK_TRACE_TOP)
        if z is None:
            return None
        zs.append(z)
    return min(zs), max(zs)


def check_module(clear, shore, along, builder_name):
    """(True, deck_ghi) when the module stands on flat dry deck and is clear, else (False, reason)."""
    x0, x1, y0, y1 = module_rect(shore, along)
    if shore == "west":
        if y0 < WEST_DECK_Y[0] or y1 > WEST_DECK_Y[1]:
            return False, "module runs off the west deck"
        for (a, b) in EXCL_WEST_Y:
            if y0 < b and a < y1:
                return False, "inside a job 271 tray (west exclusion)"
    else:
        if x0 < SOUTH_DECK_X[0] or x1 > SOUTH_DECK_X[1]:
            return False, "module runs off the south deck"
        for (a, b) in EXCL_SOUTH_X:
            if x0 < b and a < x1:
                return False, "inside a job 271 tray (south exclusion)"
    mm = sample_ground(clear, x0, x1, y0, y1)
    if mm is None:
        return False, "no ground traced"
    glo, ghi = mm
    if not (-3715.0 <= ghi <= -3685.0) or ghi - glo > 5.0:
        return False, f"deck ground {glo:.1f}..{ghi:.1f} is not the flat boardwalk deck"
    why = blocked_why(clear, x0, x1, y0, y1, ghi, ghi + CLEAR_H[builder_name], shore)
    if why is not None:
        return False, f"blocked by {why}"
    return True, ghi


OFFSETS = [0.0, 250.0, -250.0, 500.0, -500.0, 750.0, -750.0, 1000.0, -1000.0,
           1500.0, -1500.0, 2000.0, -2000.0, 2500.0, -2500.0, 3000.0, -3000.0]

PLANS = [   # (key, shore, preferred centre along the shore, sign name, module builders in order)
    ("azure_palms", "south", 8170.0, "AZURE PALMS", ["pool", "cabanas", "sand"]),
    ("coral_bay", "west", 950.0, "CORAL BAY CLUB", ["gazebo", "pool", "sand", "firepit"]),
    ("tidewater", "south", 20400.0, "TIDEWATER CLUB", ["lifeguard", "sand", "pool", "drybar"]),
    ("sea_grape", "west", 4450.0, "SEA GRAPE CLUB", ["pool", "gazebo", "sand"]),
]

SHORE_YAW = {"west": 0.0, "south": 90.0}


def try_club(bt, clear, plan):
    key, shore, preferred, sign_name, modules = plan
    n_mod = len(modules)
    for off in OFFSETS:
        centre = preferred + off
        checks = []
        for i, builder_name in enumerate(modules):
            along = centre + (i - (n_mod - 1) / 2.0) * MODULE_SPACING
            ok, info = check_module(clear, shore, along, builder_name)
            checks.append((builder_name, along, ok, info))
        pool_ok = any(b == "pool" and ok for (b, _a, ok, _i) in checks)
        n_ok = sum(1 for (_b, _a, ok, _i) in checks if ok)
        if not pool_ok or n_ok < 3:
            reasons = "; ".join(f"{b}: {info}" for (b, _a, ok, info) in checks if not ok) or "no modules passed"
            log(f"skip {key} at centre {centre:.0f} on the {shore} deck: {reasons}")
            continue
        built = []
        for (builder_name, along, ok, info) in checks:
            if not ok:
                log(f"  {key} module {builder_name} at along {along:.0f}: skipped ({info})")
                continue
            ghi = info
            if shore == "west":
                wx, wy = WEST_CX, along
            else:
                wx, wy = along, SOUTH_CY
            seed = 318000 + int(abs(wx) // 10) * 1009 + int(abs(wy) // 10) * 917 \
                + sum(ord(c) for c in builder_name) * 131 + len(key) * 17
            f = Frame(bt, wx, wy, ghi + SAND_UP, SHORE_YAW[shore], random.Random(seed))
            f.place_name = sign_name
            snap = bt.snapshot()
            n_texts, n_lights = len(TEXTS), len(LIGHTS)
            cnt_before = dict(CNT)
            try:
                BUILDERS[builder_name](f)
            except Exception:  # noqa: BLE001
                bt.rollback(snap)
                del TEXTS[n_texts:]
                del LIGHTS[n_lights:]
                CNT.clear()
                CNT.update(cnt_before)
                log(f"  {key} module {builder_name} at along {along:.0f}: builder failed, its pieces were dropped:\n"
                    + traceback.format_exc()[-1200:])
                continue
            x0, x1, y0, y1 = module_rect(shore, along)
            clear.claim(x0, x1, y0, y1, ghi, ghi + CLEAR_H[builder_name])
            built.append(builder_name)
            bump("modules")
            log(f"  {key} module {builder_name} at along {along:.0f}: built, deck ground {ghi:.1f}, "
                f"sand/plinth top {ghi + SAND_UP:.1f}, facing yaw {SHORE_YAW[shore]:.0f}")
        if "pool" in built and len(built) >= 3:
            bump("clubs")
            log(f"built club {key} ({sign_name}) on the {shore} deck, centre along {centre:.0f}, "
                f"modules built: {', '.join(built)}")
            return True
        log(f"club {key} at centre {centre:.0f}: only {built or 'no modules'} built (pool module "
            f"{'built' if 'pool' in built else 'missing'}); its built modules stay as places, "
            f"but it does not count as a beach club")
        return False
    log(f"no clear placement for club {key} ({sign_name}) on the {shore} deck; that club is skipped this run")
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
    log(f"lights: {n} warm/cool point lights (no shadows)")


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
    # verify the reused meshes/materials exist before touching anything, so a missing
    # asset leaves a previous build intact (all paths verified under Content/ on this branch)
    for path, what in ((PALM, "palm mesh"), (LEAF_A, "leaf cluster A"), (LEAF_B, "leaf cluster B")):
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError(f"missing {what}: {path}")
    prior = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        ea.destroy_actor(a)
    log(f"destroyed {len(prior)} old bchbx_ actors (only bchbx_ actors are ever destroyed; nothing is hidden)")

    build_materials()
    build_meshes()

    clear = CC.Clearance(own_prefix=P, log=log)
    bt = Batch()
    built_clubs = []
    for plan in PLANS:
        if try_club(bt, clear, plan):
            built_clubs.append(plan[0])
    if len(built_clubs) < 3:
        log(f"ERROR: only {len(built_clubs)} beach club(s) built this run ({', '.join(built_clubs) or 'none'}); "
            f"job 318 asks for 3 to 6")
    ka, ni = bt.flush()
    bump("instances", ni)
    bump("actors", ka)
    log(f"instanced {ni} pieces in {ka} ISM actors")
    spawn_texts()
    spawn_lights()
    log(f"clubs built ({CNT.get('clubs', 0)}): {', '.join(built_clubs) or 'none'}; "
        f"modules built: {CNT.get('modules', 0)}")
    log(f"counts: {dict(sorted(CNT.items()))}")
    log("nothing hidden, nothing moved, nothing removed except bchbx_* actors from the previous run")


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
try:
    unreal.log("BCHBX " + " | ".join(L))
except Exception:  # noqa: BLE001
    pass
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
