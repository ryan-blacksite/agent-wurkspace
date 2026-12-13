"""beach_far_coast (SWARM.md job 321, label prefix bchfx_, folder City/Beaches/FarCoast):
Beach clubs (add-only) on the far coast across the water, between the coast villages.

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"
Ryan (Dec 13, beaches, word for word): "Get some nice beaches with all kinds of nice beach side
pools with bars in the pools and seating area's and gazebos and cabanas and that nice shit on
the beaches."
Job row 321, word for word: "Beach clubs (add-only) on the far coast across the water, between
the coast villages: sand beaches, beachside pools with swim-up bars, cabanas, gazebos, daybeds,
fire pits, boardwalk bars | bchfx_ | City/Beaches/FarCoast | 51 (PC order) | open"

Governing rules (SWARM.md "Beaches (318-323)" and "Hangout layer (265-289)"): each beach job
builds 3 to 6 beach clubs along its stretch of shore, never on top of another job's beach (use
Clearance); additions only; seating/bar/pool/shade/lighting/planting with a lit invented-name
sign at each place; real materials and proportions, no engine-cube furniture, no people, no real
brands, no browns on facades or furniture. A beach club is a wide sand beach sloping into the
water at the shore (on the ground, wet sand darker at the waterline, never floating over open
water), a beachside pool with a swim-up bar and stools in the water, lounge seating, gazebos,
curtained cabanas, daybeds and umbrellas in rows, palms, fire pits, and a boardwalk with bars.
Pools follow the apartment-amenity water rules: open water inside a tiled basin with stone
coping, visible entry steps/ledges, never water hidden inside a solid deck. Safety for this run:
the ONLY actors destroyed are earlier bchfx_* actors from this script; nothing existing is
moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Where (found at run time, nothing guessed in advance): the far coast across the bay is the
polar terrain ring around the tower (tower_city_bay.py `coast()`: 41 km out and beyond, angles
-44..184 degrees). The script walks radial spokes from the tower, finds where traced ground
comes out of the bay water (z -3750), then tests a whole club footprint there: deck ground
all dry and level enough (range at most 420 cm, terrace top 6 cm over the highest traced
point, plinth down past the lowest), a beach strip whose waterline is straight across the
62 m frontage (range at most 650 cm) and reaches the water, no road/lane/drive surface and
no coast-village surface under the footprint, club centre at least 80 m from every coast house
instance already in the level (promx_house_ / promx_garage_ / bay_coast_coast_house_ / coastx_, read
at run time), outside the north-east sea-channel falloff (city_ocean.py heading 40 degrees,
half width 12 + falloff 10 degrees, radius over 36 km: that is job 322's coves), and clear
with city_clear.Clearance in tiled rotated boxes before anything is queued. Candidates are
scored (deck levelness + waterline straightness + beach evenness), tried best first, kept at
least 180 m apart, until 5 clubs are built or the candidates run out; a candidate that fails
any check is logged and skipped. Clearance is created with allow_water=True (the coastx_
precedent: far-coast dry land sits inside city_clear's coarse bay-water plan rectangles);
the real water guard is the dry-land sampling above, so nothing is ever built in the water.
Local frame per club: +lx toward the water (toward the tower), ly along the shore, deck top
is local z 0. Footprint: deck lx -2300..300, ly -3100..3100; sloped sand beach lx 275..1450.

Each club (the same complete place, five sites with different invented names):
  - sloped sand beach: 20 thick sand patches following the traced terrain (dry sand above,
    wet darker sand at the waterline), rock chunks at the water edge, two umbrellas on sand
    mounds, palms at the beach corners, stone steps with cheek walls down from the deck;
  - terrace deck on a stone plinth: pale pavers with joints, a grey boardwalk strip at the
    back, stone coping borders, back steps up to the land where the ground behind allows;
  - beachside pool (lx -1680..-680, ly -1250..1250): tiled basin, open water 18 cm under the
    deck, segmented stone coping, entry steps at the front edge, and a swim-up bar at its
    land edge: counter standing in the pool edge, foot rail, six stools in the water facing
    it, a back-bar behind on the boardwalk with lit bottle shelves and the club's lit name
    sign above it, bottles on the counter;
  - a second boardwalk bar (tiki counter, dry stools, back-bar, slatted canopy, small sign);
  - front deck: three daybeds in a row with two umbrellas and side tables, two curtained
    cabanas (daybeds inside), a lifeguard stand overlooking the beach;
  - side decks: a gazebo lounge (six posts, ring beam, lathe roof, sofa and armchairs, a
    hanging lantern) on one side and a fire-pit lounge (stone-ringed fire, two sofas, two
    armchairs on a rug, string lights) on the other;
  - palm and shrub planters at the deck corners, ground lanterns, festoon string lights over
    the daybeds and the fire pit, warm shadowless point lights (one cool pool light each).
Parts are generated chamfered/lathe/extruded meshes instanced one actor per part+material
(the hang_beach_club.py builders, reused under this job's prefix), plus the project's palm
mesh and leaf clusters for planting. New materials/meshes go in
/Game/City/Beaches/FarCoast; proven materials are reused from main after an existence check
(black metal, brushed steel, pale stone/pavers, pool water, warm bulbs, leaf materials).
No people, no real brands, invented names only, nothing hidden, nothing removed except
bchfx_* actors from a previous run of this script.

Photoreal pass (SWARM.md job 544, Dec 13):
  - floor traces start 120 m over the water, not from the sky (RULES.md checklist 3);
  - the plinth bottom is a local height now: it was the world base used as a local z, so the
    plinth core and back steps ran ~37 m underground;
  - the deck pavers are full 300 cm tiles on the 300 cm grid (the old 280 left a 20 cm trench of bare
    core between every tile), the pool front band sits 0.5 cm under them instead of z-fighting, the
    borders sit on the core top and butt the pavers, and a joint strip closes the boardwalk slot;
  - a stone apron fills the 2.6 m strip of bare plinth round both pool sides between the coping and
    the pavers;
  - the fire-ring blocks are 46-59 cm and rest on the rug (they were 76-101 cm and ran through each
    other); the fire bowl rests on the rug too;
  - the daybed pillow and the side-table bottle rest on what they sit on instead of floating;
  - the back-bar bottles sit 0.3 cm into their shelves and every shelf carries a warm LED strip, so
    the glass backing reads lit;
  - the cabana curtains hang from the beams down to the deck and stay inside the posts;
  - the umbrella base is a 92 cm cast base, not a 1.5 m one;
  - the amber bottle is a rose glass (no browns);
  - the tiki cross beams lap 1 cm over the side beams (their faces were coplanar), the lifeguard sign
    is mounted on its posts, and the sea-channel keep-out matches city_ocean's 12 + 10 degrees;
  - the four tiki stools moved 65 cm toward the counter (they stood 130 cm off the bar front).
Nothing else moved, and only bchfx_* actors are ever destroyed.

Run in the live editor (PC session only, after job 51 coast_houses):
    py "Scripts/beach_far_coast.py"
Log: beach_far_coast.txt next to this script. Safe to re-run (destroys only bchfx_* first).
"""

import math
import os
import random
import re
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

P = "bchfx_"
FOLDER = "City/Beaches/FarCoast"
GAME = "/Game/City/Beaches/FarCoast"
LOG = os.path.splitext(__file__)[0] + ".txt"
FLIP = True             # triangle winding of generated meshes (same convention as out_park.py / hang_beach_club.py)

WZ = -3750.0            # bay water surface (tower_city_bay.py / city_plan.py WATER_Z)
TRACE_TOP = WZ + 12000.0  # floor traces start 120 m over the water (above every coast house, palm and club; the
                         # beach sits within a few m of the waterline), never from the sky: a trace from z 60000
                         # lands on whatever hangs above the coast (RULES.md checklist 3)

# club footprint (local cm: +lx toward the water, ly along the shore, deck top z 0)
DECK_LX0, DECK_LX1 = -2300.0, 300.0
HALF_W = 3100.0
BEACH_LX0, BEACH_LX1 = 275.0, 1450.0
POOL_LX0, POOL_LX1, POOL_LY = -1680.0, -680.0, 1250.0
BOARDWALK_LX1 = -1700.0          # grey boardwalk strip: lx -2300..-1700
MAX_CLUBS = 5                    # SWARM beaches: 3 to 6 clubs per job
MIN_SPACING = 18000.0            # cm between club centres along the coast
HOUSE_KEEP = 8000.0              # cm from any coast house instance to a club centre
CHANNEL_HC = 40.0                # city_ocean.py sea channel heading (deg)
CHANNEL_EXCL = 22.0              # excluded half-angle around it (HW 12 + falloff 10, city_ocean.py)
CHANNEL_R = 36000.0              # ... beyond this radius (channel ramp starts at 40 km)

CLUB_NAMES = ["SOLMAR BEACH CLUB", "PALMERA COVE CLUB", "KAIA TIDE CLUB",
              "CORAL FAR COAST", "SUNDARA BEACH CLUB", "TIDEWATER HALE"]

L = []
CNT = {}
TEXTS = []              # (label, text, x, y, z, yaw, size) spawned after the batch flush
LIGHTS = []             # (label, x, y, z, candela, radius, (r, g, b))
MESH = {}
MAT = {}

# reused assets (each checked with does_asset_exist before anything is destroyed)
BLACK_METAL = "/Game/Materials/Exterior/M_Ext_Black"
STEEL = "/Game/City/Plazas/M_PLZ_Steel"
STONE = "/Game/City/Plazas/M_PLZ_Stone"
STONE_DARK = "/Game/City/Plazas/M_PLZ_StoneDark"
PAVE = "/Game/Bay/MI_Bay_PaveLight"
WHITE = "/Game/City/Plazas/M_PLZ_White"
WATER_MAT = "/Game/City/Plazas/M_PLZ_Water"
GLASS_TEAL = "/Game/Bay/MI_Bay_GlassTeal"
BULB_WARM = "/Game/City/StreetLife/M_Lifex_BulbWarm"
LEAF_A_MAT = "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"
LEAF_B_MAT = "/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime"
LEAF_A = "/Game/Bay/ParkDetail/SM_ParkX_LeafA"
LEAF_B = "/Game/Bay/ParkDetail/SM_ParkX_LeafB"
PALM = "/Game/Exterior/Props/SM_ext_palm"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
REUSE_PATHS = [BLACK_METAL, STEEL, STONE, STONE_DARK, PAVE, WHITE, WATER_MAT,
               GLASS_TEAL, BULB_WARM, LEAF_A_MAT, LEAF_B_MAT, LEAF_A, LEAF_B, PALM, TEXT_MAT]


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


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent), material slot 0."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(label if label.startswith(P) else P + label)   # first: a failure below still leaves a bchfx_ actor to clean up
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
    if mat is not None:
        comp.set_material(0, mat)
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
    """Queues instances by (key, mesh, material) and flushes to ISM actors (a key used with two
    materials keeps both; the label gets the material name then)."""

    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat, t, shadow=True):
        self.q.setdefault((key, sm, mat), ([], shadow))[0].append(t)

    def snapshot(self):
        return {k: len(v[0]) for k, v in self.q.items()}

    def rollback(self, snap):
        for k in list(self.q):
            if k not in snap:
                del self.q[k]
            else:
                del self.q[k][0][snap[k]:]

    def flush(self):
        n = 0
        per_key = {}
        for (key, _sm, _mat) in self.q:
            per_key[key] = per_key.get(key, 0) + 1
        for (key, sm, mat), (ts, shadow) in self.q.items():
            if not ts:
                continue
            label = key if per_key[key] == 1 else f"{key}_{mat.get_name()}"
            ism_actor(label, sm, mat, ts, shadow)
            n += len(ts)
        k = len([1 for v in self.q.values() if v[0]])
        self.q = {}
        return k, n


# ------------------------------------------------------------------ generated meshes (hang_beach_club.py builders, renamed)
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
        ("SM_Bchfx_Slab", lambda: chamfer_box(50.0, 50.0, 3.0, 1.2), origin),
        ("SM_Bchfx_Paver", lambda: chamfer_box(50.0, 50.0, 3.0, 1.2), origin),
        ("SM_Bchfx_Plank", lambda: chamfer_box(50.0, 50.0, 2.5, 1.0), origin),
        ("SM_Bchfx_Core", lambda: chamfer_box(50.0, 50.0, 50.0, 3.0), origin),
        ("SM_Bchfx_BeachPatch", lambda: chamfer_box(50.0, 50.0, 70.0, 2.0), origin),
        ("SM_Bchfx_Cushion", lambda: chamfer_box(90.0, 42.0, 11.0, 5.0), origin),
        ("SM_Bchfx_CushionSq", lambda: chamfer_box(30.0, 30.0, 10.0, 4.0), origin),
        ("SM_Bchfx_BackCush", lambda: chamfer_box(11.0, 90.0, 30.0, 5.0), origin),
        ("SM_Bchfx_Headboard", lambda: chamfer_box(10.0, 55.0, 55.0, 4.0), origin),
        ("SM_Bchfx_Fin", lambda: chamfer_box(3.0, 7.0, 55.0, 2.0), origin),
        ("SM_Bchfx_Stone", lambda: chamfer_box(42.0, 28.0, 16.0, 7.0), origin),
        ("SM_Bchfx_Curtain", lambda: chamfer_box(2.0, 140.0, 75.0, 1.5), origin),
        ("SM_Bchfx_GlassPanel", lambda: chamfer_box(1.5, 50.0, 40.0, 0.5), origin),
        ("SM_Bchfx_SignPanel", lambda: chamfer_box(4.0, 500.0, 35.0, 2.0), origin),
        ("SM_Bchfx_Board", lambda: chamfer_box(4.0, 28.0, 150.0, 3.0), origin),
        ("SM_Bchfx_Arm", lambda: chamfer_box(45.0, 4.0, 27.0, 3.0), origin),
        ("SM_Bchfx_Beam", lambda: extrude_y(chamfer_rect(10.0, 6.0, 2.0), 50.0), origin),
        ("SM_Bchfx_Slat", lambda: extrude_y(chamfer_rect(9.0, 1.5, 0.7), 50.0), origin),
        ("SM_Bchfx_Cabinet", lambda: extrude_y(chamfer_rect(20.0, 45.0, 2.0), 50.0), origin),
        ("SM_Bchfx_SofaBase", lambda: extrude_y(chamfer_rect(47.5, 19.0, 4.0), 50.0), origin),
        ("SM_Bchfx_BedBase", lambda: extrude_y(chamfer_rect(50.0, 7.0, 2.0), 105.0), origin),
        ("SM_Bchfx_PWall", lambda: extrude_y(chamfer_rect(4.0, 22.5, 1.5), 50.0), origin),
        ("SM_Bchfx_SofaBack", lambda: chamfer_box(9.0, 110.0, 42.0, 4.0), origin),
        ("SM_Bchfx_Tube", lambda: tube_geometry(2.5, 100.0, 16), origin),
        ("SM_Bchfx_Post", lambda: lathe([(5.0, 0.0), (5.0, 3.0), (3.8, 5.0), (3.4, 12.0),
                                         (3.0, 90.0), (3.6, 95.0), (2.2, 100.0)], 14), zaxis),
        ("SM_Bchfx_Disc", lambda: lathe([(1.0, 0.0), (40.0, 0.0), (46.0, 2.0), (46.0, 5.0),
                                         (40.0, 7.0), (1.0, 7.0)], 20), zaxis),
        ("SM_Bchfx_Bowl", lambda: lathe([(4.0, 0.0), (22.0, 1.0), (36.0, 8.0), (43.0, 18.0),
                                         (44.0, 24.0), (8.0, 26.0)], 20), zaxis),
        ("SM_Bchfx_Flame", lambda: lathe([(4.0, 0.0), (9.0, 8.0), (10.0, 24.0), (6.0, 44.0),
                                          (2.0, 60.0), (1.0, 64.0)], 14), zaxis),
        ("SM_Bchfx_Bulb", lambda: lathe([(1.2, -6.0), (3.2, -3.0), (3.6, 1.0), (2.4, 4.0),
                                         (1.2, 6.0)], 12), origin),
        ("SM_Bchfx_Bottle", lambda: lathe([(3.2, 0.0), (3.2, 15.0), (2.8, 19.0), (1.5, 24.0),
                                           (1.5, 29.0), (2.1, 30.0), (2.1, 32.0)], 12), zaxis),
        ("SM_Bchfx_Canopy", lambda: lathe([(110.0, 0.0), (98.0, 5.0), (68.0, 19.0), (32.0, 31.0),
                                           (7.0, 37.0), (2.5, 40.0)], 20), zaxis),
        ("SM_Bchfx_Gazebo_Roof", lambda: lathe([(330.0, 0.0), (315.0, 10.0), (240.0, 38.0),
                                               (140.0, 68.0), (50.0, 88.0), (1.0, 96.0)], 18), zaxis),
    ]
    for name, data, centre_of in specs:
        verts, tris = data()
        if not verts or not tris:
            raise RuntimeError(f"mesh {name} generated no triangles")
        key = name.replace("SM_Bchfx_", "").lower()
        if key == "beachpatch":
            key = "beachpatch"
        MESH[key] = build_mesh(name, verts, tris, centre_of)
        log(f"mesh {name}: {len(verts)} verts, {len(tris)} tris")
    bump("meshes", len(MESH))


# native (x, y, z) sizes of the box-like meshes, for put_box scaling
BOX_NATIVE = {"slab": (100.0, 100.0, 6.0), "paver": (100.0, 100.0, 6.0), "plank": (100.0, 100.0, 5.0),
              "core": (100.0, 100.0, 100.0), "beachpatch": (100.0, 100.0, 140.0)}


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
    name = "M_Bchfx_Sand"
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
        "sand_wet": ("M_Bchfx_SandWet", (0.21, 0.17, 0.11), 0.45, 0.0, 0.0),
        "canvas_white": ("M_Bchfx_CanvasWhite", (0.80, 0.79, 0.74), 0.9, 0.0, 0.0),
        "canvas_teal": ("M_Bchfx_CanvasTeal", (0.02, 0.23, 0.26), 0.88, 0.0, 0.0),
        "cushion_white": ("M_Bchfx_CushionWhite", (0.83, 0.82, 0.79), 0.92, 0.0, 0.0),
        "cushion_teal": ("M_Bchfx_CushionTeal", (0.02, 0.19, 0.21), 0.92, 0.0, 0.0),
        "cushion_navy": ("M_Bchfx_CushionNavy", (0.02, 0.04, 0.10), 0.92, 0.0, 0.0),
        "pillow_coral": ("M_Bchfx_PillowCoral", (0.58, 0.17, 0.11), 0.9, 0.0, 0.0),
        "towel_white": ("M_Bchfx_TowelWhite", (0.86, 0.85, 0.82), 0.95, 0.0, 0.0),
        "grey_base": ("M_Bchfx_GreyBase", (0.30, 0.30, 0.31), 0.8, 0.0, 0.0),
        "deck_edge": ("M_Bchfx_DeckEdge", (0.15, 0.16, 0.17), 0.65, 0.25, 0.0),
        "dark_panel": ("M_Bchfx_DarkPanel", (0.018, 0.022, 0.028), 0.45, 0.25, 0.0),
        "white_paint": ("M_Bchfx_WhitePaint", (0.76, 0.76, 0.75), 0.55, 0.0, 0.0),
        "soil": ("M_Bchfx_Soil", (0.028, 0.026, 0.024), 0.98, 0.0, 0.0),
        "coal": ("M_Bchfx_Coal", (0.014, 0.014, 0.015), 0.9, 0.0, 0.0),
        "flame_o": ("M_Bchfx_FlameOrange", (1.0, 0.36, 0.05), 0.4, 0.0, 3.0),
        "flame_y": ("M_Bchfx_FlameYellow", (1.0, 0.72, 0.25), 0.4, 0.0, 4.0),
        "bottle_teal": ("M_Bchfx_BottleTeal", (0.02, 0.13, 0.10), 0.15, 0.0, 0.7),
        "bottle_rose": ("M_Bchfx_BottleRose", (0.42, 0.09, 0.15), 0.15, 0.0, 0.8),
        "bottle_white": ("M_Bchfx_BottleWhite", (0.55, 0.54, 0.50), 0.2, 0.0, 0.4),
        "led_warm": ("M_Bchfx_LedWarm", (1.0, 0.62, 0.30), 0.5, 0.0, 6.0),
        "boardwalk": ("M_Bchfx_Boardwalk", (0.16, 0.17, 0.18), 0.7, 0.05, 0.0),
        "pool_tile": ("M_Bchfx_PoolTile", (0.32, 0.48, 0.52), 0.35, 0.0, 0.0),
    }
    for key, (nm, rgb, rough, metal, emit) in specs.items():
        MAT[key] = make_mat(nm, rgb, rough, metal, emit)
        bump("materials_made")
    reuse_or_make("black", BLACK_METAL, "M_Bchfx_Black", (0.012, 0.012, 0.013), 0.35, 0.4)
    reuse_or_make("steel", STEEL, "M_Bchfx_Steel", (0.56, 0.56, 0.57), 0.32, 1.0)
    reuse_or_make("stone", STONE, "M_Bchfx_Stone", (0.55, 0.56, 0.57), 0.65)
    reuse_or_make("stone_dark", STONE_DARK, "M_Bchfx_StoneDark", (0.30, 0.31, 0.32), 0.7)
    reuse_or_make("pave", PAVE, "M_Bchfx_Pave", (0.62, 0.62, 0.60), 0.7)
    reuse_or_make("white", WHITE, "M_Bchfx_White", (0.76, 0.76, 0.74), 0.6)
    reuse_or_make("water", WATER_MAT, "M_Bchfx_Water", (0.03, 0.14, 0.18), 0.12, 0.0)
    reuse_or_make("glass", GLASS_TEAL, "M_Bchfx_Glass", (0.03, 0.10, 0.12), 0.08, 0.4)
    reuse_or_make("bulb", BULB_WARM, "M_Bchfx_BulbWarm", (1.0, 0.78, 0.5), 0.4, 0.0, 10.0)
    reuse_or_make("leaf_a", LEAF_A_MAT, "M_Bchfx_LeafA", (0.05, 0.11, 0.04), 0.75)
    reuse_or_make("leaf_b", LEAF_B_MAT, "M_Bchfx_LeafB", (0.06, 0.12, 0.04), 0.75)
    log("materials: %d made in %s, %d reused from main" % (CNT.get("materials_made", 0), GAME,
                                                           CNT.get("materials_reused", 0)))


# ------------------------------------------------------------------ local frame
class Frame:
    """Local frame: lx toward the water, ly left along the shore, lz up from the deck top (world T)."""

    def __init__(self, bt, ox, oy, oz, yaw, rng, tag, samples):
        self.b, self.ox, self.oy, self.oz, self.yaw, self.rng = bt, ox, oy, oz, yaw, rng
        self.tag = tag                  # unique per club, prefixes sign/light labels
        self.samples = samples          # {(lx, ly): traced ground z} for beach pieces
        self.place_name = ""            # set per club; daybed/cabana builders sign with it

    def at(self, lx, ly):
        r = math.radians(self.yaw)
        return (self.ox + math.cos(r) * lx - math.sin(r) * ly,
                self.oy + math.sin(r) * lx + math.cos(r) * ly)

    def at3(self, lx, ly, lz):
        x, y = self.at(lx, ly)
        return (x, y, self.oz + lz)

    def z_at(self, lx, ly):
        return self.samples.get((int(round(lx)), int(round(ly))))

    def put(self, key, mesh, mat, lx, ly, lz, dyaw=0.0, sx=1.0, sy=None, sz=None,
            pitch=0.0, roll=0.0, shadow=True):
        """lz is the mesh centre height for centred meshes, the base height for base-origin meshes
        (post, disc, bowl, flame, bottle, canopy, gazebo_roof). Mesh long axes are built along
        local y unless noted."""
        x, y = self.at(lx, ly)
        self.b.add(key, mesh, mat,
                   xform(x, y, self.oz + lz, yaw=self.yaw + dyaw, sx=sx, sy=sy, sz=sz,
                         pitch=pitch, roll=roll), shadow)


def put_box(f, key, mat, lx, ly, top, slx, sly, thick, mesh="slab", pitch=0.0, roll=0.0, shadow=True):
    """A box-like piece in frame axes (no dyaw): centre (lx, ly), top at local lz `top`,
    size slx (along lx) x sly (along ly), thickness `thick` hanging below the top."""
    nx, ny, nz = BOX_NATIVE[mesh]
    f.put(key, MESH[mesh], mat, lx, ly, top - thick / 2.0,
          sx=slx / nx, sy=sly / ny, sz=thick / nz, pitch=pitch, roll=roll, shadow=shadow)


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
    TEXTS.append((f.tag + label, text, x, y, f.oz + lz, f.yaw, size))
    bump("signs")


def add_light(f, label, lx, ly, lz, cd, radius, color=(255, 190, 130)):
    x, y = f.at(lx, ly)
    LIGHTS.append((f.tag + label, x, y, f.oz + lz, cd, radius, color))
    bump("lights")


# ------------------------------------------------------------------ shared pieces (hang_beach_club builders, deck-top frame)
def corner_sign(f, name, z_panel=200.0, size=30.0, lx=-160.0, ly_c=-365.0):
    """Lit name sign on two posts, facing the water (+lx). Text sits 9 cm in front of the panel face."""
    plen = min(760.0, max(330.0, len(name) * size * 0.72 + 90.0))
    for sgn in (-1.0, 1.0):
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
    f.put("lantern_base", MESH["disc"], MAT["black"], lx, ly, -1.0, sx=0.7, sy=0.7, sz=1.0)
    f.put("lantern_bulb", MESH["bulb"], MAT["bulb"], lx, ly, 14.0, sx=1.5, sy=1.5, sz=1.5, shadow=False)
    f.put("lantern_cap", MESH["disc"], MAT["black"], lx, ly, 24.0, sx=0.7, sy=0.7, sz=1.0)
    bump("lanterns")


def side_table(f, lx, ly, with_bottle=True):
    f.put("table_base", MESH["disc"], MAT["black"], lx, ly, -1.0, sx=0.85, sy=0.85, sz=1.0)
    f.put("table_post", MESH["post"], MAT["black"], lx, ly, 4.0, sx=0.9, sy=0.9, sz=0.5)
    f.put("table_top", MESH["disc"], MAT["white"], lx, ly, 54.0, sx=0.85, sy=0.85, sz=1.0)
    bump("side_tables")
    if with_bottle:
        f.put("bottle_counter", MESH["bottle"], MAT["bottle_teal"], lx + 8.0, ly - 6.0, 60.9,
              dyaw=f.rng.uniform(0.0, 360.0), sx=0.9, sy=0.9, sz=0.9, shadow=False)
        bump("bottles")


def umbrella(f, lx, ly, canopy_mat, canopy_key):
    """Deck umbrella at ground lz 0."""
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
    f.put(cushion_key, MESH["cushion"], cushion_mat, lx, ly, 57.5, dyaw=90.0, sx=0.95, sy=1.0, sz=1.0)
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
        f.put("cabana_beam_x", MESH["beam"], MAT["white_paint"], cx, cy + b, 258.0, dyaw=90.0, sx=1.4, sy=1.82, sz=1.4)
    f.put(roof_key, MESH["slab"], roof_mat, cx, cy, 270.0, sx=2.5, sy=3.1, sz=1.0)
    # curtains hang from the beams down to the deck and stay inside the posts (the old 1.47
    # curtain floated 31 cm up, and the 0.86/0.75 widths ran through the posts)
    f.put(curtain_key, MESH["curtain"], curtain_mat, cx - 105.0, cy, 125.0, sx=1.0, sy=0.82, sz=1.68)
    for b in (-125.0, 125.0):
        f.put(curtain_key, MESH["curtain"], curtain_mat, cx, cy + b, 125.0, dyaw=90.0, sx=1.0, sy=0.68, sz=1.68)
    f.put("cabana_lantern_wire", MESH["fin"], MAT["black"], cx + 105.0, cy, 233.0, sx=0.4, sy=0.4, sz=0.3, shadow=False)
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
        f.put("string_base", MESH["disc"], MAT["black"], lx, ly, -1.0, sx=1.1, sy=1.1, sz=1.0)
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
    for i in range(9):
        phi = 2.0 * math.pi * i / 9.0
        lx, ly = cx + 85.0 * math.cos(phi), cy + 85.0 * math.sin(phi)
        # 46-59 cm ring blocks: a 9-stone ring at radius 85 has 59 cm between centres, and the old
        # 76-101 cm blocks ran through each other. Each one rests on the rug (top 3), not above it.
        s = f.rng.uniform(0.55, 0.7)
        sg = s * f.rng.uniform(0.85, 1.1)
        f.put("fire_stone", MESH["stone"], MAT["stone"], lx, ly, 3.0 + 16.0 * sg,
              dyaw=math.degrees(phi) + 90.0, sx=s, sy=s, sz=sg)
        bump("fire_stones")
    f.put("fire_bowl", MESH["bowl"], MAT["black"], cx, cy, 3.0, sx=1.15, sy=1.15, sz=1.1)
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
    add_light(f, "light_fire", cx, cy, 150.0, 45.0, 750.0, color=(255, 150, 80))


def lifeguard_at(f, cx, cy):
    def P(lx, ly, lz):
        return (cx + lx, cy + ly, lz)
    for a in (-55.0, 55.0):
        for b in (-55.0, 55.0):
            seg_post(f, "guard_leg", MAT["white_paint"], P(a, b, -2.0), P(a * 0.72, b * 0.72, 179.0), 1.7)
            bump("guard_legs")
    for a in (-50.0, 50.0):
        seg_post(f, "guard_brace", MAT["white_paint"], P(a, -52.0, 62.0), P(a, 52.0, 62.0), 0.9)
    f.put("guard_platform", MESH["slab"], MAT["white_paint"], cx, cy, 182.0, sx=1.15, sy=1.15, sz=1.2)
    for (lx, top) in ((-80.0, 140.0), (-110.0, 96.0), (-140.0, 52.0), (-168.0, 14.0)):
        f.put("guard_step", MESH["slab"], MAT["deck_edge"], cx + lx, cy, (top - 2.0) / 2.0,
              sx=0.3, sy=0.9, sz=(top + 2.0) / 6.0)
        bump("guard_steps")
    f.put("guard_seat", MESH["cushionsq"], MAT["pillow_coral"], cx - 12.0, cy, 196.0, sx=1.0, sy=1.0, sz=1.0)
    f.put("guard_back", MESH["backcush"], MAT["pillow_coral"], cx - 42.0, cy, 222.0, sx=1.0, sy=0.55, sz=1.0)
    for a in (-42.0, 42.0):
        for b in (-42.0, 42.0):
            f.put("guard_roofpost", MESH["fin"], MAT["white_paint"], cx + a, cy + b, 248.0, sx=1.1, sy=1.1, sz=124.0 / 110.0)
    f.put("guard_roof", MESH["slab"], MAT["canvas_white"], cx, cy, 313.0, sx=1.3, sy=1.3, sz=1.0)
    f.put("guard_board", MESH["board"], MAT["white_paint"], cx + 72.0, cy + 128.0, 148.0, sx=1.0, sy=1.0, sz=1.0)
    f.put("guard_board_stripe", MESH["slab"], MAT["pillow_coral"], cx + 77.0, cy + 128.0, 190.0, sx=0.05, sy=0.5, sz=2.2, shadow=False)
    f.put("guard_sign", MESH["signpanel"], MAT["dark_panel"], cx + 47.0, cy, 205.0, sx=1.0, sy=0.22, sz=0.8)
    add_text(f, "guard_sign_text", "LIFEGUARD", cx + 53.0, cy, 205.0, 24.0)
    bump("lifeguards")
    add_light(f, "light_lifeguard", cx, cy, 260.0, 50.0, 800.0)


def back_bar_at(f, lx, cy, length, shelves=3):
    """Back-bar cabinet, glass backing, lit bottle shelves, uprights, facing +lx (water)."""
    f.put("backbar_cabinet", MESH["cabinet"], MAT["dark_panel"], lx, cy, 44.0, sx=1.0, sy=length / 100.0, sz=1.0)
    f.put("backbar_top", MESH["slab"], MAT["grey_base"], lx, cy, 92.0, sx=0.5, sy=length / 100.0, sz=0.5)
    f.put("backbar_glass", MESH["glasspanel"], MAT["glass"], lx - 17.0, cy, 195.0, sx=1.0, sy=length / 100.0, sz=1.3)
    for sgn in (-1.0, 1.0):
        f.put("backbar_upright", MESH["fin"], MAT["black"], lx - 8.0, cy + sgn * (length / 2 - 20.0), 160.0,
              sx=1.4, sy=1.4, sz=290.0 / 110.0)
    mats = [(MAT["bottle_teal"], "bottle_teal_b"), (MAT["bottle_rose"], "bottle_rose_b"),
            (MAT["bottle_white"], "bottle_white_b")]
    for si in range(shelves):
        sz_ = 150.0 + si * 45.0
        f.put("backbar_shelf", MESH["slab"], MAT["steel"], lx - 3.0, cy, sz_, sx=0.3, sy=length / 100.0, sz=0.4)
        # warm LED strip behind the bottles: the glass backing reads lit, not like a dark panel
        f.put("backbar_led", MESH["slab"], MAT["led_warm"], lx - 9.0, cy, sz_ + 1.5,
              sx=0.05, sy=length / 100.0, sz=0.12, shadow=False)
        bump("backbar_leds")
        for i, ly0 in enumerate(range(int(-length / 2 + 45.0), int(length / 2 - 40.0), 52)):
            bm, bk = mats[(i + si) % 3]
            # bottle base 0.3 cm into the shelf top (it used to sit exactly on it, coplanar)
            f.put(bk, MESH["bottle"], bm, lx - 3.0, cy + float(ly0) + (si % 2) * 17.0, sz_ + 0.9,
                  dyaw=f.rng.uniform(0.0, 360.0), sx=0.95, sy=0.95, sz=f.rng.uniform(0.9, 1.12), shadow=False)
            bump("bottles")


def dry_stool(f, lx, ly, seat_key="stool_seat_teal", seat_mat=None):
    f.put("stool_base", MESH["disc"], MAT["black"], lx, ly, -1.0, sx=1.05, sy=1.05, sz=1.0)
    f.put("stool_post", MESH["post"], MAT["steel"], lx, ly, 4.0, sx=1.2, sy=1.2, sz=0.66)
    f.put(seat_key, MESH["disc"], seat_mat or MAT["cushion_teal"], lx, ly, 70.0, sx=1.0, sy=1.0, sz=1.0)
    bump("bar_stools")


# ------------------------------------------------------------------ club construction
def build_terrace(f, plan):
    """Plinth core (around the pool hole), pavers, boardwalk, borders, pool basin/coping/water/steps."""
    Tlo = plan["base"] - f.oz       # local lz of plinth bottom (plan["base"] is the world z, deck top is f.oz)
    core_top = -6.0
    core_thick = core_top - Tlo

    def core(lx0, lx1, ly0, ly1, key="plinth_core"):
        put_box(f, key, MAT["stone_dark"], (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, core_top,
                lx1 - lx0, ly1 - ly0, core_thick, mesh="core")
    # four core pieces round the pool hole (never a solid slab over the basin)
    core(POOL_LX1, DECK_LX1, -HALF_W, HALF_W)                       # front of pool to beach edge
    core(DECK_LX0, POOL_LX0, -HALF_W, HALF_W)                       # back / boardwalk strip
    core(POOL_LX0, POOL_LX1, -HALF_W, -POOL_LY)                     # pool sides
    core(POOL_LX0, POOL_LX1, POOL_LY, HALF_W)
    bump("plinth_pieces", 4)
    # a lighter stone course band along the exposed front face of the plinth (breaks up the flat wall)
    put_box(f, "plinth_band", MAT["stone"], DECK_LX1 + 2.0, 0.0, -44.0, 24.0, 2 * HALF_W, 22.0, mesh="slab")
    bump("plinth_bands")

    # pavers: 300 cm tiles on a 300 cm grid (their chamfered edges make the joint), top at deck 0,
    # skipping the boardwalk zone and every tile overlapping the pool hole with its coping ring
    for lx_c in range(-2160, 200, 300):
        for ly_c in range(-2860, 3000, 300):
            tx0, tx1, ty0, ty1 = lx_c - 150.0, lx_c + 150.0, ly_c - 150.0, ly_c + 150.0
            if tx1 <= BOARDWALK_LX1 + 20.0:
                continue
            if tx0 < POOL_LX1 + 60.0 and tx1 > POOL_LX0 - 60.0 and ty0 < POOL_LY + 60.0 and ty1 > -POOL_LY - 60.0:
                continue
            # full 300 tiles on the 300 grid: the chamfered edges form a V joint. The old 280 left a 20 cm
            # trench of bare core between every tile.
            put_box(f, "paver", MAT["pave"], float(lx_c), float(ly_c), 0.0, 300.0, 300.0, 6.0,
                    mesh="paver", shadow=False)
            bump("pavers")
    # dark stone band in front of the pool coping: top 0.5 cm under the paver deck so the two never
    # z-fight (the old band was flush at the same height); it shows as a joint slot at the deck edge
    put_box(f, "pool_front_band", MAT["stone_dark"], -560.0, 0.0, -0.5, 120.0, 3040.0, 5.5, mesh="slab")
    bump("pool_front_bands")
    # stone apron filling the bare plinth ring between the pool coping and the pavers (the 300 grid
    # drops a whole tile row, leaving a 2.6 m strip 6 cm below the deck round both pool sides)
    for sgn in (-1.0, 1.0):
        put_box(f, "pool_apron", MAT["stone"], -1172.0, sgn * 1370.0, 0.0, 1104.0, 240.0, 6.0, mesh="slab")
    bump("pool_aprons", 2)

    # grey boardwalk planks along the shore at the back (top flush with the pavers)
    lx = DECK_LX0 + 17.0
    while lx < BOARDWALK_LX1 - 10.0:
        put_box(f, "plank", MAT["boardwalk"], lx, 0.0, 0.0, 30.0, 6000.0, 6.0, mesh="plank")
        bump("boardwalk_planks")
        lx += 34.0
    # joint strip between the last plank (-1724) and the first paver (-1710): the bare core slot
    put_box(f, "boardwalk_joint", MAT["boardwalk"], -1717.0, 0.0, -0.5, 14.0, 6000.0, 5.5, mesh="slab")

    # stone borders (butt-jointed at the corners, never overlapping: front band lx -60..320 with a gap
    # at the beach steps, side bands lx -2220..-60 butting the pavers, back band lx -2300..-2220 with a
    # gap at the back steps). 10 thick so their bottoms sit on the core top (-6), not 2 cm over it.
    for (ly0, ly1) in ((-HALF_W, -185.0), (185.0, HALF_W)):
        put_box(f, "border_front", MAT["stone"], 130.0, (ly0 + ly1) / 2.0, 4.0, 380.0, ly1 - ly0, 10.0, mesh="slab")
    for sgn in (-1.0, 1.0):
        put_box(f, "border_side", MAT["stone"], -1140.0, sgn * 3035.0, 4.0, 2160.0, 90.0, 10.0, mesh="slab")
    for (ly0, ly1) in ((-HALF_W, -205.0), (205.0, HALF_W)):
        put_box(f, "border_back", MAT["stone"], -2260.0, (ly0 + ly1) / 2.0, 4.0, 80.0, ly1 - ly0, 10.0, mesh="slab")
    bump("border_pieces", 6)

    # pool basin: tiled floor, lining walls, open water, segmented coping, entry steps
    floor_top = -125.0
    put_box(f, "pool_floor", MAT["pool_tile"], (POOL_LX0 + POOL_LX1) / 2.0, 0.0, floor_top,
            POOL_LX1 - POOL_LX0, 2 * POOL_LY, 10.0, mesh="slab")
    wall_top = 1.0
    wall_h = wall_top - floor_top
    put_box(f, "pool_wall", MAT["pool_tile"], POOL_LX0 + 6.0, 0.0, wall_top, 12.0, 2 * POOL_LY, wall_h, mesh="core")
    put_box(f, "pool_wall", MAT["pool_tile"], POOL_LX1 - 6.0, 0.0, wall_top, 12.0, 2 * POOL_LY, wall_h, mesh="core")
    for sgn in (-1.0, 1.0):
        put_box(f, "pool_wall", MAT["pool_tile"], (POOL_LX0 + POOL_LX1) / 2.0, sgn * (POOL_LY - 6.0), wall_top,
                POOL_LX1 - POOL_LX0, 12.0, wall_h, mesh="core")
    bump("pool_walls", 4)
    put_box(f, "pool_water", MAT["water"], (POOL_LX0 + POOL_LX1) / 2.0, 0.0, -18.0,
            (POOL_LX1 - POOL_LX0) - 24.0, 2 * POOL_LY - 24.0, 8.0, mesh="slab", shadow=False)
    bump("pool_water")
    # segmented coping ring (segments fitted exactly between the corners, 4 cm gaps), top 5 cm over the deck
    def coping_segments(a0, a1, fixed, axis):
        """Segments along one axis from a0 to a1 at a fixed other-axis centre; axis 'ly' runs along ly."""
        total = a1 - a0
        nseg = max(1, int(round(total / 300.0)))
        seg = (total - (nseg - 1) * 4.0) / nseg
        for k in range(nseg):
            c = a0 + seg / 2.0 + k * (seg + 4.0)
            if axis == "ly":
                put_box(f, "pool_coping", MAT["white"], fixed, c, 5.0, 60.0, seg, 7.0, mesh="slab")
            else:
                put_box(f, "pool_coping", MAT["white"], c, fixed, 5.0, seg, 60.0, 7.0, mesh="slab")
            bump("pool_coping")
    coping_segments(-POOL_LY - 60.0, POOL_LY + 60.0, POOL_LX0 - 30.0, "ly")   # land-edge strip
    coping_segments(-POOL_LY - 60.0, POOL_LY + 60.0, POOL_LX1 + 30.0, "ly")   # front strip
    coping_segments(POOL_LX0, POOL_LX1, -POOL_LY + 30.0, "lx")                # side strips, butt-jointed between
    coping_segments(POOL_LX0, POOL_LX1, POOL_LY - 30.0, "lx")
    # entry steps down inside the front edge (first tread dry, the rest submerged ledges)
    for i, top in enumerate((-8.0, -55.0, -100.0)):
        put_box(f, "pool_step", MAT["pool_tile"], POOL_LX1 - 85.0 - i * 160.0, 600.0, top,
                160.0, 500.0, top - floor_top, mesh="core")
        bump("pool_steps")
    add_light(f, "light_pool", (POOL_LX0 + POOL_LX1) / 2.0, 0.0, 120.0, 35.0, 1300.0, color=(190, 225, 255))

    # back steps up to the land, only where the ground behind is a little over the deck and the
    # strip behind the deck is clear (the clearance check in club_clear)
    zb = f.z_at(-2450, 0)
    if not plan.get("back_steps_ok", True):
        bump("back_steps_skipped_blocked")
    elif zb is not None:
        rel = zb - f.oz
        if 15.0 < rel < 130.0:
            tops = [35.0, 70.0, min(rel + 4.0, 105.0)]
            for i, top in enumerate(tops):
                put_box(f, "back_step", MAT["stone"], DECK_LX0 - 28.0 - i * 56.0, 0.0, top,
                        56.0, 400.0, top - Tlo, mesh="slab")
                bump("back_steps")
        elif rel >= 130.0:
            bump("back_steps_skipped_steep")
    else:
        bump("back_steps_skipped_noground")


def build_beach(f, plan):
    """Sloped sand patches following the traced terrain, waterline rocks, beach umbrellas,
    corner palms, and the stone steps down from the deck."""
    lx_bounds = [275, 569, 863, 1157, 1450]
    ly_bounds = [-3000, -1800, -600, 600, 1800, 3000]
    T = f.oz
    for i in range(len(lx_bounds) - 1):
        lx0, lx1 = lx_bounds[i], lx_bounds[i + 1]
        for j in range(len(ly_bounds) - 1):
            ly0, ly1 = ly_bounds[j], ly_bounds[j + 1]
            corners = {}
            ok = True
            for (lx, ly) in ((lx0, ly0), (lx0, ly1), (lx1, ly0), (lx1, ly1)):
                z = f.z_at(lx, ly)
                if z is None:
                    ok = False
                    break
                corners[(lx, ly)] = max(z, WZ - 40.0) if z <= WZ + 10.0 else z
            if not ok:
                bump("beach_patches_skipped")
                continue
            back_avg = (corners[(lx0, ly0)] + corners[(lx0, ly1)]) / 2.0
            front_avg = (corners[(lx1, ly0)] + corners[(lx1, ly1)]) / 2.0
            left_avg = (corners[(lx0, ly0)] + corners[(lx1, ly0)]) / 2.0
            right_avg = (corners[(lx0, ly1)] + corners[(lx1, ly1)]) / 2.0
            avg = (back_avg + front_avg) / 2.0
            pitch = math.degrees(math.atan2(front_avg - back_avg, float(lx1 - lx0)))
            roll = -math.degrees(math.atan2(right_avg - left_avg, float(ly1 - ly0)))
            wet = avg < WZ + 85.0
            f.put("beach_wet" if wet else "beach_sand", MESH["beachpatch"],
                  MAT["sand_wet"] if wet else MAT["sand"],
                  (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (avg + 4.0 - T) - 70.0,
                  sx=(lx1 - lx0 + 24.0) / 100.0, sy=(ly1 - ly0 + 12.0) / 100.0, sz=1.0,
                  pitch=pitch, roll=roll, shadow=False)
            bump("beach_patches_wet" if wet else "beach_patches")

    # rock chunks along the waterline and down both beach ends (masking the patch side faces)
    for ly in range(-2700, 2701, 675):
        z = f.z_at(1420, ly)
        if z is None:
            bump("rocks_skipped")
            continue
        cz = (z + 14.0) if z > WZ + 10.0 else (WZ + 24.0)
        s = f.rng.uniform(1.3, 2.2)
        f.put("beach_rock", MESH["stone"], MAT["stone_dark"], 1420.0, float(ly), (cz - T),
              dyaw=f.rng.uniform(0.0, 360.0), sx=s, sy=s * f.rng.uniform(0.8, 1.2), sz=s * 0.9)
        bump("beach_rocks")
    for (lx, ly) in ((600, -2950), (1000, -2950), (1400, -2950), (600, 2950), (1000, 2950), (1400, 2950)):
        z = f.z_at(lx, ly)
        if z is None:
            bump("beach_side_rocks_skipped")
            continue
        cz = (z + 10.0) if z > WZ + 10.0 else (WZ + 20.0)
        s = f.rng.uniform(1.1, 1.8)
        f.put("beach_side_rock", MESH["stone"], MAT["stone_dark"], float(lx), float(ly), (cz - T),
              dyaw=f.rng.uniform(0.0, 360.0), sx=s, sy=s * f.rng.uniform(0.8, 1.2), sz=s * 0.9)
        bump("beach_side_rocks")

    # umbrellas on sand mounds on the upper beach
    for ly in (-1500, 1500):
        z = f.z_at(700, ly)
        if z is None:
            bump("beach_umbrellas_skipped")
            continue
        rel = z - T
        put_box(f, "sand_mound", MAT["sand"], 700.0, float(ly), rel + 6.0, 260.0, 260.0, 34.0,
                mesh="beachpatch", shadow=False)
        lz = rel + 6.0
        f.put("beach_umbrella_base", MESH["disc"], MAT["grey_base"], 700.0, float(ly), lz - 2.0, sx=1.5, sy=1.5, sz=1.2)
        f.put("beach_umbrella_pole", MESH["post"], MAT["white_paint"], 700.0, float(ly), lz - 4.0, sx=1.2, sy=1.2, sz=2.2)
        f.put("beach_umbrella_teal" if ly < 0 else "beach_umbrella_white", MESH["canopy"],
              MAT["canvas_teal"] if ly < 0 else MAT["canvas_white"], 700.0, float(ly), lz + 212.0, sx=1.1, sy=1.1, sz=1.0)
        bump("beach_umbrellas")

    # free palms at the beach back corners (base sunk 12 cm into the sand)
    for ly in (-2850, 2850):
        z = f.z_at(450, ly)
        if z is None:
            bump("beach_palms_skipped")
            continue
        rel = z - T
        s = f.rng.uniform(0.8, 0.95)
        x, y = f.at(450.0, float(ly))
        f.b.add("beach_palm", PALM, None, xform(x, y, T + rel - 12.0, yaw=f.rng.uniform(0.0, 360.0), sx=s, sy=s, sz=s))
        f.b.add("beach_palm_shrub", LEAF_B, MAT["leaf_b"],
                xform(x, y, T + rel + 42.0, yaw=f.rng.uniform(0.0, 360.0), sx=1.1, sy=1.1, sz=0.85))
        bump("beach_palms")

    # stone steps with cheek walls from the deck front (lx 300) down to the beach at lx ~570
    z_beach = f.z_at(569, 0)
    if z_beach is None:
        bump("beach_steps_skipped")
        return
    drop = T - (z_beach + 4.0)          # deck top over the beach patch top at the step foot
    if drop < 25.0:
        put_box(f, "beach_threshold", MAT["stone"], 300.0, 0.0, 2.0, 60.0, 360.0, 10.0, mesh="slab")
        bump("beach_thresholds")
        return
    n = max(1, min(7, int(round(drop / 22.0))))
    run = n * 55.0
    foot_top = z_beach + 4.0 - T        # local lz of the beach surface at the foot
    for i in range(n):
        top = -drop * (i + 1) / (n + 1)
        put_box(f, "beach_step", MAT["stone"], 285.0 + i * 55.0 + 27.5, 0.0, top, 56.0, 360.0,
                top - (foot_top - 160.0), mesh="slab")
        bump("beach_steps")
    # cheek walls: pitched stone slabs following the step slope (deck top at lx 285 down to the
    # beach surface at the foot), sunk 180 cm below their tops and extended past both ends
    pitch = math.degrees(math.atan2(foot_top - 0.0, run))
    mid_lx = 285.0 + run / 2.0
    mid_top = foot_top / 2.0
    steep_cos = max(0.5, math.cos(math.radians(pitch)))
    for sgn in (-1.0, 1.0):
        f.put("beach_step_cheek", MESH["slab"], MAT["stone_dark"], mid_lx, sgn * 192.0, mid_top - 90.0,
              sx=(run + 40.0) / 100.0 / steep_cos, sy=0.24, sz=30.0, pitch=pitch)
        bump("beach_step_cheeks")


def build_swimup_bar(f, plan):
    """Swim-up bar at the pool's land edge: counter in the pool edge, stools in the water,
    back-bar on the boardwalk behind, lit name sign above the back-bar."""
    # counter base from the basin floor up (front face 40 cm inside the pool)
    put_box(f, "swimup_base", MAT["dark_panel"], -1730.0, 0.0, 98.0, 180.0, 1900.0, 223.0, mesh="core")
    put_box(f, "swimup_top", MAT["white"], -1725.0, 0.0, 108.0, 270.0, 1980.0, 10.0, mesh="slab")
    for ly in range(-855, 856, 90):
        put_box(f, "swimup_fin", MAT["black"], -1632.0, float(ly), 92.0, 16.0, 9.0, 102.0, mesh="slab")
        bump("swimup_fins")
    put_box(f, "swimup_led", MAT["led_warm"], -1600.0, 0.0, 100.0, 4.0, 1900.0, 4.0, mesh="slab", shadow=False)
    f.put("swimup_rail", MESH["tube"], MAT["steel"], -1545.0, 0.0, -35.0, sx=1.6, sy=17.0, sz=1.6)
    for ly in range(-800, 801, 400):
        seg_post(f, "swimup_rail_bracket", MAT["steel"], (-1640.0, float(ly), -35.0), (-1545.0, float(ly), -35.0), 0.55)
        bump("rail_brackets")
    for ly in range(-750, 751, 300):
        f.put("pool_stool_base", MESH["disc"], MAT["black"], -1520.0, float(ly), -125.0, sx=1.05, sy=1.05, sz=1.0)
        f.put("pool_stool_post", MESH["post"], MAT["steel"], -1520.0, float(ly), -121.0, sx=1.2, sy=1.2, sz=1.06)
        f.put("pool_stool_seat", MESH["disc"], MAT["cushion_teal"], -1520.0, float(ly), -19.0, sx=1.1, sy=1.1, sz=1.0)
        bump("pool_stools")
    for ly in (-220.0, 0.0, 220.0):
        f.put("bottle_counter", MESH["bottle"], MAT["bottle_rose"], -1780.0, ly, 108.0, sx=0.85, sy=0.85, sz=0.85, shadow=False)
        bump("bottles")
    bump("swimup_bars")
    back_bar_at(f, -2040.0, 0.0, 1800.0, shelves=3)
    f.put("main_sign_panel", MESH["signpanel"], MAT["dark_panel"], -2053.0, 0.0, 332.0, sx=1.0, sy=1.05, sz=1.0)
    add_text(f, "main_sign_text", f.place_name, -2044.0, 0.0, 332.0, 54.0)
    add_light(f, "light_bar", -1850.0, 0.0, 260.0, 110.0, 1100.0)
    add_light(f, "light_bar_seating", -1450.0, 0.0, 180.0, 60.0, 1000.0)


def build_tiki_bar(f, plan):
    """Second boardwalk bar at the back corner: dry counter, back-bar, slatted canopy, stools."""
    cy = 2350.0
    put_box(f, "tiki_base", MAT["dark_panel"], -1930.0, cy, 98.0, 100.0, 700.0, 98.0, mesh="core")
    put_box(f, "tiki_top", MAT["white"], -1930.0, cy, 108.0, 160.0, 740.0, 10.0, mesh="slab")
    for ly in range(2055, 2646, 90):
        put_box(f, "tiki_fin", MAT["black"], -1874.0, float(ly), 92.0, 12.0, 9.0, 92.0, mesh="slab")
        bump("tiki_fins")
    put_box(f, "tiki_led", MAT["led_warm"], -1852.0, cy, 100.0, 4.0, 700.0, 4.0, mesh="slab", shadow=False)
    # stools 35 cm off the counter front (they stood 130 cm away, out of reach of the bar)
    for ly in (2120.0, 2260.0, 2400.0, 2540.0):
        dry_stool(f, -1815.0, ly)
    log("moved the four tiki stools 65 cm toward the counter (they stood 130 cm off the bar front)")
    back_bar_at(f, -2180.0, cy, 640.0, shelves=2)
    for lx in (-2150.0, -1720.0):
        for ly in (2050.0, 2650.0):
            f.put("tiki_post", MESH["fin"], MAT["black"], lx, ly, 140.0, sx=1.5, sy=1.5, sz=280.0 / 110.0)
    for lx in (-2150.0, -1720.0):
        f.put("tiki_beam_y", MESH["beam"], MAT["black"], lx, cy, 272.0, sx=1.3, sy=6.9, sz=1.3)
    for ly in (2050.0, 2650.0):
        f.put("tiki_beam_x", MESH["beam"], MAT["black"], -1935.0, ly, 273.0, dyaw=90.0, sx=1.3, sy=4.6, sz=1.3)
    for ly in range(2100, 2601, 80):
        f.put("tiki_slat", MESH["beam"], MAT["deck_edge"], -1935.0, float(ly), 283.0, dyaw=90.0, sx=0.8, sy=5.1, sz=0.8)
        bump("tiki_slats")
    put_box(f, "tiki_canopy", MAT["canvas_teal"], -1935.0, cy, 292.0, 510.0, 700.0, 6.0, mesh="slab")
    f.put("tiki_sign_panel", MESH["signpanel"], MAT["dark_panel"], -1710.0, cy, 238.0, sx=1.0, sy=0.72, sz=0.9)
    add_text(f, "tiki_sign_text", "TIKI BAR", -1700.0, cy, 238.0, 46.0)
    lantern_ground(f, -1680.0, 2050.0)
    lantern_ground(f, -1680.0, 2650.0)
    bump("tiki_bars")
    add_light(f, "light_tiki", -1950.0, cy, 240.0, 80.0, 1000.0)


def build_gazebo(f, plan):
    cx, cy = -1150.0, 2150.0
    posts = []
    for k in range(6):
        a = math.radians(k * 60.0 + 30.0)
        px, py = cx + 270.0 * math.cos(a), cy + 270.0 * math.sin(a)
        posts.append((px, py))
        f.put("gazebo_post", MESH["post"], MAT["white_paint"], px, py, -2.0, sx=1.7, sy=1.7, sz=2.55)
        bump("gazebo_posts")
    for i in range(6):
        x0, y0 = posts[i]
        x1, y1 = posts[(i + 1) % 6]
        seg_post(f, "gazebo_ring", MAT["black"], (x0, y0, 248.0), (x1, y1, 248.0), 1.8)
        bump("gazebo_ring_beams")
    f.put("gazebo_roof", MESH["gazebo_roof"], MAT["canvas_teal"], cx, cy, 252.0, sx=1.15, sy=1.15, sz=1.0)
    f.put("gazebo_finial", MESH["bulb"], MAT["white_paint"], cx, cy, 356.0, sx=1.1, sy=1.1, sz=1.1, shadow=False)
    f.put("gazebo_lantern_wire", MESH["fin"], MAT["black"], cx, cy, 232.0, sx=0.4, sy=0.4, sz=0.35, shadow=False)
    f.put("gazebo_lantern", MESH["bulb"], MAT["bulb"], cx, cy, 208.0, sx=1.4, sy=1.4, sz=1.4, shadow=False)
    sofa(f, cx, cy + 70.0, -90.0)
    armchair(f, cx - 150.0, cy - 130.0, 35.0)
    armchair(f, cx + 150.0, cy - 130.0, -35.0)
    side_table(f, cx, cy - 60.0, with_bottle=False)
    bump("gazebos")
    add_light(f, "light_gazebo", cx, cy, 210.0, 55.0, 1000.0)


def build_fire_lounge(f, plan):
    cx, cy = -1150.0, -2150.0
    put_box(f, "fire_rug", MAT["cushion_navy"], cx, cy, 3.0, 620.0, 760.0, 6.0, mesh="slab", shadow=False)
    fire_pit_at(f, cx, cy)
    sofa(f, cx, cy - 260.0, 90.0)
    sofa(f, cx, cy + 260.0, -90.0)
    armchair(f, cx - 250.0, cy, 0.0)
    armchair(f, cx + 250.0, cy, 180.0)
    string_lights(f, [(cx - 400.0, cy - 420.0), (cx + 400.0, cy - 420.0), (cx + 400.0, cy + 420.0), (cx - 400.0, cy + 420.0)])
    planter(f, cx, cy - 560.0, 0.0, "shrub")
    add_light(f, "light_firelounge", cx, cy, 240.0, 55.0, 1000.0)


def build_front_deck(f, plan):
    cushions = [(MAT["cushion_white"], "cushion_white", MAT["pillow_coral"], "pillow_coral"),
                (MAT["cushion_teal"], "cushion_teal", MAT["towel_white"], "pillow_white"),
                (MAT["cushion_white"], "cushion_white", MAT["cushion_navy"], "pillow_navy")]
    for i, ly in enumerate((-800.0, 0.0, 800.0)):
        cm, ck, pm, pk = cushions[i]
        daybed(f, -80.0, ly, cm, ck, pm, pk)
    umbrella(f, -80.0, -400.0, MAT["canvas_teal"], "umbrella_teal")
    umbrella(f, -80.0, 400.0, MAT["canvas_white"], "umbrella_white")
    side_table(f, 80.0, -400.0)
    side_table(f, 80.0, 400.0)
    lantern_ground(f, 140.0, -180.0)
    lantern_ground(f, 140.0, 180.0)
    cabana(f, -100.0, -2250.0, MAT["canvas_white"], "cabana_roof_white", MAT["canvas_teal"], "curtain_teal",
           MAT["cushion_white"], "cushion_white", MAT["pillow_coral"], "pillow_coral")
    cabana(f, -100.0, 2250.0, MAT["canvas_teal"], "cabana_roof_teal", MAT["canvas_white"], "curtain_white",
           MAT["cushion_teal"], "cushion_teal", MAT["towel_white"], "pillow_white")
    lifeguard_at(f, -50.0, -2725.0)
    string_lights(f, [(-500.0, -1100.0), (100.0, -1100.0), (100.0, 1100.0), (-500.0, 1100.0)])
    add_light(f, "light_frontdeck", 0.0, 0.0, 220.0, 60.0, 1100.0)


def build_planting(f, plan):
    planter(f, -2100.0, -2800.0, 0.0, "palm")
    planter(f, -2100.0, 2800.0, 0.0, "palm")
    planter(f, -120.0, 2800.0, 0.0, "palm")
    planter(f, -1650.0, -1450.0, 90.0, "shrub")
    planter(f, -1650.0, 1450.0, 90.0, "shrub")
    lantern_ground(f, -2250.0, -1500.0)
    lantern_ground(f, -2250.0, 1500.0)


def build_club(f, plan):
    f.place_name = plan["name"]
    build_terrace(f, plan)
    build_beach(f, plan)
    build_swimup_bar(f, plan)
    build_tiki_bar(f, plan)
    build_front_deck(f, plan)
    build_gazebo(f, plan)
    build_fire_lounge(f, plan)
    build_planting(f, plan)
    corner_sign(f, f.place_name, z_panel=260.0, size=28.0, lx=-1850.0, ly_c=1500.0)
    bump("clubs")


# ------------------------------------------------------------------ site search
HOUSE_PREFIXES = ("coastx_", "promx_house_", "promx_garage_", "promx_basement_", "bay_coast_coast_house_")
ROAD_RE = re.compile(r"road|street|lane|asphalt|drive|sidewalk|kerb|curb|crosswalk")
BUILDING_RE = re.compile(r"coastx_|promx_house|bay_coast_coast_house")


def collect_house_points():
    """World points of every coast village house instance already in the level (exclusion + logging)."""
    pts = []
    n_actors = 0
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        if not lab.startswith(HOUSE_PREFIXES):
            continue
        n_actors += 1
        comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
        if comps:
            for c in comps:
                for i in range(c.get_instance_count()):
                    t = c.get_instance_transform(i, True)
                    pts.append((t.translation.x, t.translation.y))
        else:
            v = a.get_actor_location()
            pts.append((v.x, v.y))
    log(f"coast villages: {n_actors} house actors, {len(pts)} house points read for the keep-out check")
    return pts


def nearest_house_dist(pts, x, y):
    best = None
    for (hx, hy) in pts:
        d = (hx - x) * (hx - x) + (hy - y) * (hy - y)
        if best is None or d < best:
            best = d
    return math.sqrt(best) if best is not None else 1e18


def in_channel(ox, oy):
    r = math.hypot(ox, oy)
    if r < CHANNEL_R:
        return False
    ang = math.degrees(math.atan2(oy, ox))
    d = abs((ang - CHANNEL_HC + 180.0) % 360.0 - 180.0)
    return d < CHANNEL_EXCL


def surface_text(clear, x, y, z):
    """Lowercase actor/component/mesh names of the surface at (x, y, z) (short trace across it)."""
    try:
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, z + 15.0),
                                                   unreal.Vector(x, y, z - 15.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        t = h.to_tuple() if h is not None else None
    except Exception:  # noqa: BLE001 - a failed look-up only means the surface stays unnamed
        return ""
    if not t or not t[0]:
        return ""
    names = []
    act = t[9] if len(t) > 9 else None
    comp = t[10] if len(t) > 10 else None
    if act is not None:
        names.append(act.get_actor_label())
    if comp is not None:
        names.append(comp.get_name())
        sm = getattr(comp, "static_mesh", None)
        if sm is not None:
            names.append(sm.get_name())
    return " ".join(names).lower()


def frame_xy(ox, oy, yaw_deg, lx, ly):
    r = math.radians(yaw_deg)
    return (ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly)


def ground(clear, x, y):
    """Traced ground at x, y from a trace top just over the coast heights (RULES.md checklist 3), never from the sky."""
    return clear.ground(x, y, TRACE_TOP)


def waterline_lx(profile):
    """profile: [(lx, z)] toward the water; lx where z crosses WZ+35 going down, or None."""
    lvl = WZ + 35.0
    for (lx0, z0), (lx1, z1) in zip(profile, profile[1:]):
        if z0 > lvl and z1 <= lvl:
            if z0 == z1:
                return lx0
            return lx0 + (lx1 - lx0) * (z0 - lvl) / (z0 - z1)
    return None


def evaluate_candidate(clear, theta_deg, r0, house_pts):
    """Test one shoreline candidate (spoke angle + first-dry radius). Returns a plan dict or None (logged)."""
    yaw = theta_deg + 180.0
    ca, sa = math.cos(math.radians(theta_deg)), math.sin(math.radians(theta_deg))
    tag = f"theta {theta_deg:.0f}"

    def centreline(rad):
        prof = []
        for lx in range(-2600, 1801, 200):
            # centreline point at local lx: radius rad - lx along the spoke
            rr = rad - lx
            prof.append((float(lx), ground(clear, rr * ca, rr * sa)))
        return prof

    prof = centreline(r0)
    if any(z is None for _lx, z in prof):
        # a missing sample on the centreline is fine only seaward of the waterline; require the dry part present
        dry_part = [(lx, z) for lx, z in prof if lx <= 900]
        if any(z is None for _lx, z in dry_part):
            log(f"skip {tag}: no ground on the centreline")
            return None
    usable = [(lx, z if z is not None else WZ - 100.0) for lx, z in prof]
    lx_w = waterline_lx(usable)
    if lx_w is None or not (-200.0 <= lx_w <= 1600.0):
        log(f"skip {tag}: no waterline crossing in the beach strip (centreline lx {lx_w})")
        return None
    # shift the origin landward/seaward so the waterline sits at lx 900
    r1 = r0 + (900.0 - lx_w)
    ox, oy = r1 * ca, r1 * sa
    if in_channel(ox, oy):
        log(f"skip {tag}: inside the NE sea-channel falloff (job 322 ground), centre {ox:.0f},{oy:.0f}")
        return None
    dh = nearest_house_dist(house_pts, ox, oy)
    if dh < HOUSE_KEEP:
        log(f"skip {tag}: {dh:.0f} cm from a coast house (< {HOUSE_KEEP:.0f}), centre {ox:.0f},{oy:.0f}")
        return None

    # full sampling grid (deck, beach patch corners, and every point the builders need)
    deck_lxs = [-2300, -1700, -1100, -500, 100, 300]
    deck_lys = [-3000, -2000, -1000, 0, 1000, 2000, 3000]
    beach_lx_bounds = [275, 569, 863, 1157, 1450]
    beach_ly_bounds = [-3000, -1800, -600, 600, 1800, 3000]
    extra = [(569, 0), (275, 0), (550, 0), (1450, 0), (700, -1500), (700, 1500), (450, -2850), (450, 2850), (-2450, 0)]
    extra += [(1420, ly) for ly in range(-2700, 2701, 675)]
    extra += [(600, -2950), (1000, -2950), (1400, -2950), (600, 2950), (1000, 2950), (1400, 2950)]
    samples = {}
    pts = []
    for lx in deck_lxs:
        for ly in deck_lys:
            pts.append((lx, ly))
    for lx in beach_lx_bounds:
        for ly in beach_ly_bounds:
            pts.append((lx, ly))
    pts += extra
    for (lx, ly) in pts:
        if (lx, ly) in samples:
            continue
        x, y = frame_xy(ox, oy, yaw, float(lx), float(ly))
        samples[(lx, ly)] = ground(clear, x, y)

    deck_zs = [samples[(lx, ly)] for lx in deck_lxs for ly in deck_lys]
    if any(z is None for z in deck_zs):
        log(f"skip {tag}: no ground under part of the deck")
        return None
    if min(deck_zs) <= WZ + 60.0:
        log(f"skip {tag}: deck ground reaches z {min(deck_zs):.0f}, not dry land over the water {WZ:.0f}")
        return None
    deck_range = max(deck_zs) - min(deck_zs)
    if deck_range > 420.0:
        log(f"skip {tag}: deck ground range {deck_range:.0f} cm is too steep for one terrace")
        return None
    T = max(deck_zs) + 6.0
    if T - WZ < 100.0:
        log(f"skip {tag}: terrace top would be only {T - WZ:.0f} cm over the water")
        return None

    # beach profile checks per ly column (patch corner columns + centreline)
    wls = []
    for ly in (-1800, -600, 600, 1800):
        prof2 = []
        ok = True
        for lx in beach_lx_bounds:
            z = samples.get((lx, ly))
            if z is None:
                ok = False
                break
            prof2.append((float(lx), z))
        if not ok:
            log(f"skip {tag}: no ground on the beach at ly {ly}")
            return None
        wl = waterline_lx(prof2)
        if wl is None:
            log(f"skip {tag}: beach at ly {ly} never reaches the water")
            return None
        wls.append(wl)
    wl_range = max(wls) - min(wls)
    if wl_range > 650.0:
        log(f"skip {tag}: waterline wanders {wl_range:.0f} cm across the frontage (shoreline too curved)")
        return None
    row_ranges = []
    for lx in beach_lx_bounds:
        row = [samples[(lx, ly)] for ly in beach_ly_bounds]
        if any(z is None for z in row):
            log(f"skip {tag}: no ground on the beach at lx {lx}")
            return None
        row_ranges.append(max(row) - min(row))
    if max(row_ranges) > 300.0:
        log(f"skip {tag}: beach rows vary {max(row_ranges):.0f} cm along the shore (too uneven)")
        return None
    if any(samples[(275, ly)] <= WZ + 25.0 for ly in beach_ly_bounds):
        log(f"skip {tag}: top of the beach is at/below the water on a side column")
        return None
    front_centre = samples[(1450, 0)]
    if front_centre is None or front_centre > WZ + 90.0:
        log(f"skip {tag}: centreline beach front is {front_centre}, never reaching the water")
        return None
    z_top_c = samples.get((275, 0))
    if z_top_c is None:
        log(f"skip {tag}: no ground at the beach top centre")
        return None
    drop_c = z_top_c - front_centre
    if drop_c < 50.0 or drop_c > 650.0:
        log(f"skip {tag}: centreline beach drop {drop_c:.0f} cm over the strip (want 50..650)")
        return None

    # surface names: never on a road/lane/drive, a building surface, or the village ground mesh
    prom = 0
    checked = [(lx, ly) for lx in deck_lxs for ly in deck_lys] + [(275, ly) for ly in beach_ly_bounds]
    for (lx, ly) in checked:
        z = samples.get((lx, ly))
        if z is None:
            continue
        x, y = frame_xy(ox, oy, yaw, float(lx), float(ly))
        txt = surface_text(clear, x, y, z)
        if BUILDING_RE.search(txt):
            log(f"skip {tag}: building surface under the footprint at lx {lx} ly {ly} ({txt.strip()[:80]})")
            return None
        if ROAD_RE.search(txt):
            log(f"skip {tag}: road/lane surface under the footprint at lx {lx} ly {ly} ({txt.strip()[:80]})")
            return None
        if "promx_ground_surfaces" in txt or ("sm_prom_ground" in txt and "banks" not in txt):
            prom += 1
    if prom >= 3:
        log(f"skip {tag}: {prom} footprint samples are on the coast-village ground/lane mesh")
        return None

    score = deck_range + 0.5 * wl_range + 0.5 * max(row_ranges)
    plan = {"theta": theta_deg, "yaw": yaw, "ox": ox, "oy": oy, "T": T,
            "base": min(deck_zs) - 150.0, "samples": samples, "score": score,
            "deck_range": deck_range, "wl_range": wl_range, "house_dist": dh}
    log(f"candidate {tag}: centre {ox:.0f},{oy:.0f} radius {r1:.0f} terrace top {T:.0f} "
        f"deck range {deck_range:.0f} waterline range {wl_range:.0f} house dist {dh:.0f} score {score:.0f}")
    return plan


def find_candidates(clear, house_pts):
    """Walk radial spokes from open bay water, find water-to-land shoreline crossings, test each candidate.

    The walk starts at 12 km (open water on the bay spokes) and scans every low-to-dry transition, so
    spokes that cross the east/north pads first (their slabs read low, their building roofs read as dry
    spikes that do not continue inland) still reach the real far-coast shoreline beyond them."""
    out = []
    theta = -42.0
    while theta <= 168.0:
        ca, sa = math.cos(math.radians(theta)), math.sin(math.radians(theta))
        zs = []
        r = 12000.0
        while r <= 108000.0:
            # the whole-ring terrain profile (12-108 km out): a classification scan, not a floor trace, so it
            # keeps the full-height trace that sees the distant mountain ridges
            zs.append(clear.ground(r * ca, r * sa))
            r += 1500.0
        def dry(z):
            return z is not None and z > WZ + 60.0

        found = None
        for i in range(1, len(zs)):
            if not dry(zs[i]) or dry(zs[i - 1]):
                continue
            before = zs[max(0, i - 4):i]
            if sum(1 for z in before if not dry(z)) < min(3, len(before)):
                continue
            after = zs[i:i + 12]
            if sum(1 for z in after if dry(z)) < 10:
                continue    # a pad roof or island spike: dry does not continue inland, keep scanning
            if zs[i] > WZ + 3000.0:
                continue    # a cliff jump, not a beach
            found = i
            break
        if found is None:
            log(f"spoke {theta:.0f}: no water-to-land shoreline crossing found")
        else:
            r_first = 12000.0 + found * 1500.0
            plan = evaluate_candidate(clear, theta, r_first, house_pts)
            if plan is not None:
                out.append(plan)
        theta += 2.0
    return out


def tile_clear(clear, plan, lx0, lx1, ly0, ly1, z0, z1, what):
    """Rotated-rectangle clearance via its axis-aligned bounds (conservative), margin 50 already in is_clear."""
    yaw = plan["yaw"]
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cx = (lx0 + lx1) / 2.0
    cy = (ly0 + ly1) / 2.0
    wx, wy = frame_xy(plan["ox"], plan["oy"], yaw, cx, cy)
    ex = (lx1 - lx0) / 2.0 * abs(ca) + (ly1 - ly0) / 2.0 * abs(sa)
    ey = (lx1 - lx0) / 2.0 * abs(sa) + (ly1 - ly0) / 2.0 * abs(ca)
    if not clear.is_clear(wx - ex, wx + ex, wy - ey, wy + ey, z0, z1, 50.0, what):
        return False
    plan.setdefault("claims", []).append((wx - ex, wx + ex, wy - ey, wy + ey, z0, z1))
    return True


def club_clear(clear, plan):
    """All deck and beach tiles clear, or False (each failure already logged by is_clear)."""
    what = plan["name"]
    T = plan["T"]
    base = plan["base"]
    for lx0, lx1 in ((-2300.0, -1100.0), (-1100.0, 100.0), (100.0, 300.0)):
        for ly0, ly1 in ((-3100.0, -1550.0), (-1550.0, 0.0), (0.0, 1550.0), (1550.0, 3100.0)):
            if not tile_clear(clear, plan, lx0, lx1, ly0, ly1, base, T + 700.0, f"{what} deck"):
                return False
    samples = plan["samples"]
    # the back steps run 28..168 cm behind the deck (lx -2328..-2468): give them their own clear tile,
    # but a blocked strip only drops the steps (a small detail), never the whole club
    plan["back_steps_ok"] = tile_clear(clear, plan, -2500.0, -2300.0, -250.0, 250.0, base, T + 200.0,
                                      f"{what} back steps")
    for lx0, lx1 in ((275.0, 900.0), (900.0, 1450.0)):
        for ly0, ly1 in ((-3100.0, -1550.0), (-1550.0, 0.0), (0.0, 1550.0), (1550.0, 3100.0)):
            zs = [z for (lx, ly), z in samples.items()
                  if lx0 - 200 <= lx <= lx1 + 200 and ly0 - 200 <= ly <= ly1 + 200 and z is not None]
            if not zs:
                return False
            if not tile_clear(clear, plan, lx0, lx1, ly0, ly1, min(zs) - 40.0, max(zs) + 60.0, f"{what} beach"):
                return False
    return True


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
    log(f"lights: {n} point lights (no shadows)")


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
    # verify every reused asset exists before touching the level (a missing one leaves the old build standing)
    missing = [p for p in REUSE_PATHS if not unreal.EditorAssetLibrary.does_asset_exist(p)]
    if missing:
        raise RuntimeError(f"missing reused assets on main: {', '.join(missing)}")
    build_materials()
    build_meshes()

    prior = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        ea.destroy_actor(a)
    log(f"destroyed {len(prior)} old bchfx_ actors (only bchfx_ actors are ever destroyed; nothing is hidden)")

    # allow_water: far-coast dry land lies inside city_clear's coarse bay-water plan rectangles
    # (the coastx_ precedent); the dry-land sampling in evaluate_candidate is the real water guard.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    house_pts = collect_house_points()
    candidates = find_candidates(clear, house_pts)
    candidates.sort(key=lambda p: (p["score"], p["theta"]))
    log(f"site search: {len(candidates)} candidate(s) passed the shoreline tests")

    bt = Batch()
    built = []          # (theta, name, plan)
    for cand in candidates:
        if len(built) >= MAX_CLUBS:
            break
        if any(math.hypot(cand["ox"] - b[2]["ox"], cand["oy"] - b[2]["oy"]) < MIN_SPACING for b in built):
            log(f"skip candidate theta {cand['theta']:.0f}: within {MIN_SPACING:.0f} cm of a club already built this run")
            continue
        # distinct invented name per built club, in build (score) order; the final log maps names to angles
        cand["name"] = CLUB_NAMES[min(len(built), len(CLUB_NAMES) - 1)]
        cand["claims"] = []
        if not club_clear(clear, cand):
            log(f"skip candidate theta {cand['theta']:.0f} centre {cand['ox']:.0f},{cand['oy']:.0f}: "
                f"Clearance blocked part of the footprint")
            continue
        seed = (int(round(cand["ox"])) * 73856093 ^ int(round(cand["oy"])) * 19349663) & 0x7FFFFFFF
        rng = random.Random(seed)
        f = Frame(bt, cand["ox"], cand["oy"], cand["T"], cand["yaw"], rng,
                  f"c{len(built) + 1}_", cand["samples"])
        snap = bt.snapshot()
        n_texts, n_lights = len(TEXTS), len(LIGHTS)
        cnt_before = dict(CNT)
        try:
            build_club(f, cand)
        except Exception:  # noqa: BLE001
            bt.rollback(snap)
            del TEXTS[n_texts:]
            del LIGHTS[n_lights:]
            CNT.clear()
            CNT.update(cnt_before)
            log(f"skip club at {cand['ox']:.0f},{cand['oy']:.0f}: builder failed, its pieces were dropped:\n"
                + traceback.format_exc()[-1200:])
            continue
        for (x0, x1, y0, y1, z0, z1) in cand["claims"]:
            clear.claim(x0, x1, y0, y1, z0, z1)
        built.append((cand["theta"], cand["name"], cand))
        bump("clubs_built")
        log(f"built {cand['name']} theta {cand['theta']:.0f} centre {cand['ox']:.0f},{cand['oy']:.0f} "
            f"terrace top {cand['T']:.1f} deck range {cand['deck_range']:.0f} facing yaw {cand['yaw']:.0f}")

    # log the built clubs in angle order (names were assigned in build order; sign text already carries them)
    built_sorted = sorted(built, key=lambda b: b[0])
    for i, (theta, name, cand) in enumerate(built_sorted):
        log(f"club {i + 1} of {len(built_sorted)}: {name} at theta {theta:.0f} "
            f"centre {cand['ox']:.0f},{cand['oy']:.0f} terrace {cand['T']:.1f}")

    if not built:
        log("ERROR: no far-coast shoreline candidate passed the checks this run; nothing was built")
    if 0 < len(built) < 3:
        log(f"WARNING: only {len(built)} club(s) built, SWARM asks for 3 to 6 per beach job; "
            f"the remaining candidates all failed a check (see skip lines above)")
    ka, ni = bt.flush()
    bump("instances", ni)
    bump("actors", ka)
    log(f"instanced {ni} pieces in {ka} ISM actors")
    spawn_texts()
    spawn_lights()
    log(f"clubs built ({len(built)}): {', '.join(b[1] for b in built_sorted) or 'none'}")
    log(f"counts: {dict(sorted(CNT.items()))}")
    log("nothing hidden, nothing moved, nothing removed except bchfx_* actors from the previous run")


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
try:
    unreal.log("BCHFX " + " | ".join(L))
except Exception:  # noqa: BLE001
    pass
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
