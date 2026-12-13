"""beach_north_pad (SWARM.md job 319, label prefix bchnx_, folder City/Beaches/NorthPad):
Beach clubs (add-only) on the north pad's shore (the Marina pad): sand beaches, beachside pools
with swim-up bars, cabanas, gazebos, daybeds, fire pits, boardwalk bars.

Ryan (Dec 13, beaches, word for word): "Get some nice beaches with all kinds of nice beach side
pools with bars in the pools and seating area's and gazebos and cabanas and that nice shit on
the beaches."
SWARM.md beaches rules (jobs 318-323): each job builds 3 to 6 beach clubs along its stretch of
shore, never on top of another job's beach (job 271 included; use Clearance). A beach club is a
wide sand beach that slopes into the water at the shore (sand on the ground or over the seawall
edge, wet sand darker at the waterline, never floating over open water), beachside pools with
swim-up bars and stools in the water, lounge seating, gazebos, curtained cabanas, daybeds and
umbrellas in rows, palms, fire pits, and a boardwalk with bars. Pools follow the apartment
amenity water rules: open water inside stone walls with a coping ring, steps you can see, never
water hidden inside a solid deck.
Job row, word for word: "Beach clubs (add-only) on the north pad's shore (the Marina pad): sand
beaches, beachside pools with swim-up bars, cabanas, gazebos, daybeds, fire pits, boardwalk bars".

Where (runtime-checked, nothing guessed in advance): the natural shore immediately north of the
north pad (bay_slab_n x -4000..9000, y 24000..40000, slab top z -3740; water z -3750). This is the
shore job 226 (cl_np_dirt_shore) dressed with riprap and pebble beach: x -6500..10000,
y 40000..56000. The pad's own water faces (south y 24000, east x 9000, north y 40000) carry only a
5 m waterfront sidewalk inside out_seawall's coping and railing (jobs 45-47, and hang_marina's
east-walk patios), so a club with a pool cannot stand there without taking the walking lane; the
clubs therefore stand on the traced natural shore just north of the pad, clear of its coping and
railing (deck south edge y >= 40180, and the clearance check catches the railing posts), inside
job 226's shore area. Club centres are found
from a 2.5 m ground scan of x -6250..9750, y 40250..54750 at run time: land cells next to water
cells with a gentle inland slope, grouped along the shore. Nothing is built on the pad, on a
street or sidewalk, on the boardwalk, or over open water (the sand toe ends at the waterline,
its last band wet and 2 cm over the water, every band's bottom buried under the traced ground).

Each club (6 planned variants, built only where its whole footprint passes city_clear.Clearance
and its deck traces level, dry and low): a stone plinth deck 15 m (along shore) x 8.2 m from the
lowest traced ground to a deck top 20 cm over the highest deck trace; a boardwalk strip of pale
pavers along the inland edge with the dry boardwalk bar on it where the variant has one; a
beachside pool of stone walls, open water (M_PLZ_Water) and a coping ring, two variants with the
bar counter standing in the water and stools in the water at it plus a back bar with lit bottles
behind; a ten-band sand apron stepping from the deck down to the water (dry sand, the last
band wet sand at the waterline); curtained cabanas with daybeds inside, a gazebo, daybed rows
with umbrellas, a stone fire pit with sofas and armchairs round it, palm planters, lanterns,
string lights, a lit invented-name sign (text on both faces, just in front of the blade) and
warm shadowless point lights. Variants: 1 SOLSTICE BEACH CLUB (swim-up pool, gazebo), 2 PALM
SHADE CABANAS (two cabanas, plunge pool, boardwalk bar), 3 DUNE FIRE LOUNGE (fire pit, plunge
pool, daybeds), 4 KESTREL POOL HOUSE (swim-up pool mirrored, gazebo, daybed), 5 LOW TIDE
DAYBEDS (daybed rows, plunge pool, boardwalk bar, fire pit), 6 NORTH LIGHT LOUNGE (plunge pool,
boardwalk bar, sofa lounge, daybeds).

Photoreal pass (job 545, edits this script in place, same bchnx_ prefix and folder): every
placement is kept except the fixes listed here (a comment at each call).
- The sand apron is ten 44 cm bands instead of five 88 cm ones: the slope reads as a beach,
  not five big steps (same 260..700 apron, toe at lx 678).
- The cabana daybed is centred and scaled to 80%: at full size its foot and head ran through
  the cabana posts at both ends.
- The two NORTH LIGHT sofas turn to face their table (they faced along the shore, not at it).
- The daybed slats, cushion, pillow, towel and headboard sit on each other (the slats floated
  0.5 cm over the base; the headboard stood 32 cm above its posts); the sofa and armchair back
  panels reach the deck (they floated 15 cm); the lantern cap, side-table top and back-bar top
  close their 0.5 cm gaps.
- The boardwalk strip sinks 0.2 cm into the plinth, and the pool floor and walls sink 1 cm:
  no two faces at the same height to flicker.
- The back-bar glass is taller, so the top shelf bottles stay inside it.
- The boardwalk bar counter drops 18 cm (top 127.5 -> 109.5): it stood 52 cm over its stool
  seats; the resort's bars are 109 over a 76 seat.
- The stone step at the sand edge is 36 cm wide over the first sand band (it was 70, hanging
  over the second band 30 cm in the air).
- The gazebo canopy is 1.85x (radius 204 cm) instead of 2.9x (319): it overhung the deck edge
  by 109 cm, outside the cleared and claimed club footprint.
Realism: every generated mesh now carries box-projected UVs (they were all (0, 0), so every
textured material sampled one texel); the curtain is a folded fabric panel (not a flat slab)
and the umbrella canopy is scalloped; the pool gains a dark waterline tile band, a stainless
entry handrail and a cool underwater light; the bar gains mats and glasses and the back bar a
warm LED strip behind the bottles; the deck gains a dark metal fascia. Canvas, pavers, planter
stone, soil, dark metal, warm lit glass and the glow strip reuse textured materials already
on main.

Safety (user rules for this run): the only actors ever destroyed are bchnx_* from a previous run
of this script (destroyed after every reused asset path has been verified, so a missing asset
leaves the old build intact); nothing existing is moved, hidden, re-materialled or deleted, and
nothing is hidden by this job. Every piece is instanced (generated chamfered/lathed/extruded
meshes, one ISM actor per part+material, plus the promenade palm mesh and park leaf clusters for
planting). New materials and meshes go in /Game/City/Beaches/NorthPad; a few proven materials are
reused from main after an existence check. No people, no real brands, invented names only, no
browns on anything new (pale stone, white/teal/navy canvas, black metal).

Clearance: one city_clear.Clearance(own_prefix="bchnx_", allow_water=True), as jobs 45, 46, 47
and 226 use on this pad and shore (the pad and its north shore lie inside city_clear's bay-water
rectangles). That only opens the plan rectangles; every club still has to trace dry, level deck
ground and a shallow bed at its sand toe before anything is built, so nothing lands on open
water, and cl226x_ riprap, bxnl_/hmrx_ pieces and pad structures block a spot in the usual way.

Run in the live editor (PC session only, after job 226 in PC order):
    py "Scripts/beach_north_pad.py"
Log: beach_north_pad.txt next to this script. Safe to re-run (destroys only bchnx_* first).
Model: Muse Ember (job 319), SubQ Savant 1.4 Free (job 545 photoreal pass)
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

P = "bchnx_"
FOLDER = "City/Beaches/NorthPad"
GAME = "/Game/City/Beaches/NorthPad"
LOG = os.path.splitext(__file__)[0] + ".txt"
FLIP = True             # triangle winding of generated meshes (same convention as out_park.py)

L = []
CNT = {}
TEXTS = []              # (label, text, x, y, z, yaw, size) spawned after the batch flush
LIGHTS = []             # (label, x, y, z, candela, radius, (r, g, b))
MESH = {}
MAT = {}

# reused assets (checked with does_asset_exist at run time; a fallback is made if one is missing)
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
STONE = "/Game/City/Plazas/M_PLZ_Stone"
PAVER = "/Game/City/RealBuildings/M_RB_Pavers"
POOL_FLOOR = "/Game/City/Plazas/M_PLZ_White"
POOL_WATER = "/Game/City/Plazas/M_PLZ_Water"
# textured materials already on main, reused by the photoreal pass (job 545)
CANVAS_CREAM = "/Game/City/StreetLife/M_Lifex_UmbCream"
CANVAS_TEAL = "/Game/City/StreetLife/M_Lifex_AwningTeal"
PAVER_FIELD = "/Game/City/StreetLife/M_Lifex_PaverField"
PLANTER_STONE = "/Game/City/StreetLife/M_Lifex_PlanterStone"
SOIL_MAT = "/Game/City/StreetLife/M_Lifex_Soil"
DARK_METAL = "/Game/City/Furniture/M_Furn_DarkMetal"
WARM_GLASS = "/Game/City/Shops/M_SHOP_WarmGlass"
GLOW_WARM = "/Game/City/Signage/M_SGN_GlowWarm"
TILE_DARK = "/Game/City/Plazas/M_PLZ_StoneDark"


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
    a.set_actor_label(label if label.startswith(P) else P + label)   # first: a failure below still leaves an bchnx_ actor to clean up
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
            raise ValueError(f"bchnx part {key} mixes meshes")
        if e[1] is not mat:
            raise ValueError(f"bchnx part {key} mixes materials")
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


def curtain_geometry(hw=140.0, hh=75.0, folds=6, amp=7.0, thick=2.4, seg=48):
    """A hanging fabric panel in the y-z plane with soft vertical folds and a real thickness.
    hw is the half width along y, hh the half height along z; the front face is a sine fold
    surface, the back is the same surface pushed by thick, and the four edges close it."""
    def x_at(y):
        return amp * math.sin(folds * math.pi * (y + hw) / (2.0 * hw))
    ys = [-hw + 2.0 * hw * i / seg for i in range(seg + 1)]
    verts, tris, front, back = [], [], [], []
    for y in ys:
        x = x_at(y)
        front.append((len(verts), len(verts) + 1))
        verts += [(x + thick / 2.0, y, -hh), (x + thick / 2.0, y, hh)]
        back.append((len(verts), len(verts) + 1))
        verts += [(x - thick / 2.0, y, -hh), (x - thick / 2.0, y, hh)]
    for i in range(seg):
        a0, a1 = front[i]
        b0, b1 = front[i + 1]
        tris += [(a0, b0, b1), (a0, b1, a1)]
        a0, a1 = back[i]
        b0, b1 = back[i + 1]
        tris += [(a0, b1, b0), (a0, a1, b1)]
        f0, f1 = front[i][1], front[i + 1][1]
        b0, b1 = back[i][1], back[i + 1][1]
        tris += [(f0, b0, b1), (f0, b1, f1)]
        f0, f1 = front[i][0], front[i + 1][0]
        b0, b1 = back[i][0], back[i + 1][0]
        tris += [(f0, b1, b0), (f0, f1, b1)]
    for idx in (0, seg):
        f0, f1 = front[idx]
        b0, b1 = back[idx]
        tris += [(f0, f1, b1), (f0, b1, b0)]
    return verts, tris


def canopy_geometry(sides=48, lobes=12, scallop=0.045):
    """Umbrella canopy: a lathe cone with a gently scalloped fabric edge."""
    profile = [(110.0, 0.0), (98.0, 5.0), (68.0, 19.0), (32.0, 31.0), (7.0, 37.0), (2.5, 40.0)]
    verts, tris, rings = [], [], []
    for r, z in profile:
        ring = []
        fade = max(0.0, 1.0 - z / 40.0)
        for i in range(sides):
            a = 2.0 * math.pi * i / sides
            rr = r * (1.0 + scallop * fade * math.cos(lobes * a))
            ring.append(len(verts))
            verts.append((rr * math.cos(a), rr * math.sin(a), z))
        rings.append(ring)
    for k in range(len(rings) - 1):
        lo, hi = rings[k], rings[k + 1]
        for i in range(sides):
            j = (i + 1) % sides
            tris += [(lo[i], lo[j], hi[j]), (lo[i], hi[j], hi[i])]
    for k, up in ((0, False), (len(rings) - 1, True)):
        ring = rings[k]
        c = len(verts)
        verts.append((0.0, 0.0, profile[k][1]))
        for i in range(sides):
            j = (i + 1) % sides
            tris.append((c, ring[i], ring[j]) if up else (c, ring[j], ring[i]))
    return verts, tris


def glass_geometry():
    """A small drinking glass: a lathed tumbler, heavier at the base."""
    return lathe([(2.6, 0.0), (2.6, 1.0), (2.2, 5.0), (2.4, 9.0), (2.6, 11.0)], 12)


def _box_uv(p, nrm, scale=100.0):
    """Planar UV on the plane the triangle faces most (1 m = 1 UV unit), so textured materials tile
    instead of sampling one texel: every generated mesh used to carry UV (0, 0)."""
    ax = 0 if abs(nrm[0]) >= abs(nrm[1]) and abs(nrm[0]) >= abs(nrm[2]) \
        else (1 if abs(nrm[1]) >= abs(nrm[2]) else 2)
    if ax == 0:
        return (p[1] / scale, p[2] / scale)
    if ax == 1:
        return (p[0] / scale, p[2] / scale)
    return (p[0] / scale, p[1] / scale)


def build_mesh(name, verts, tris, centre_of):
    """A static mesh asset GAME/name from raw triangles, wound away from centre_of(centroid) (out_park recipe)."""
    path = f"{GAME}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, GAME, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError(f"could not create mesh {path}")
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(verts))
    d.reserve_new_vertex_instances(len(tris) * 3)
    d.reserve_new_triangles(len(tris))
    vi = []
    for (x, y, z) in verts:
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(float(x), float(y), float(z)))
        vi.append(vid)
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
        ids = []
        for idx in (a, b, c):
            ins = d.create_vertex_instance(vi[idx])
            uu, vv = _box_uv(verts[idx], nrm)
            d.set_vertex_instance_uv(ins, unreal.Vector2D(float(uu), float(vv)), 0)
            ids.append(ins)
        d.create_triangle(pg, [ids[0], ids[2], ids[1]] if FLIP else ids)
    sm.build_from_static_mesh_descriptions([d], False, False)
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def build_meshes():
    origin = lambda c: (0.0, 0.0, 0.0)       # noqa: E731
    zaxis = lambda c: (0.0, 0.0, c[2])       # noqa: E731
    specs = [
        ("SM_Bchnx_Slab", lambda: chamfer_box(50.0, 50.0, 3.0, 1.2), origin),
        ("SM_Bchnx_Cushion", lambda: chamfer_box(90.0, 42.0, 11.0, 5.0), origin),
        ("SM_Bchnx_CushionSq", lambda: chamfer_box(30.0, 30.0, 10.0, 4.0), origin),
        ("SM_Bchnx_BackCush", lambda: chamfer_box(11.0, 90.0, 30.0, 5.0), origin),
        ("SM_Bchnx_Headboard", lambda: chamfer_box(10.0, 55.0, 55.0, 4.0), origin),
        ("SM_Bchnx_Fin", lambda: chamfer_box(3.0, 7.0, 55.0, 2.0), origin),
        ("SM_Bchnx_Stone", lambda: chamfer_box(42.0, 28.0, 16.0, 7.0), origin),
        ("SM_Bchnx_Curtain", lambda: curtain_geometry(), origin),
        ("SM_Bchnx_GlassPanel", lambda: chamfer_box(1.5, 50.0, 40.0, 0.5), origin),
        ("SM_Bchnx_SignPanel", lambda: chamfer_box(4.0, 500.0, 35.0, 2.0), origin),
        ("SM_Bchnx_Arm", lambda: chamfer_box(45.0, 4.0, 27.0, 3.0), origin),
        ("SM_Bchnx_Beam", lambda: extrude_y(chamfer_rect(10.0, 6.0, 2.0), 50.0), origin),
        ("SM_Bchnx_Slat", lambda: extrude_y(chamfer_rect(9.0, 1.5, 0.7), 50.0), origin),
        ("SM_Bchnx_BarBase", lambda: extrude_y(chamfer_rect(30.0, 55.0, 3.0), 50.0), origin),
        ("SM_Bchnx_Cabinet", lambda: extrude_y(chamfer_rect(20.0, 45.0, 2.0), 50.0), origin),
        ("SM_Bchnx_SofaBase", lambda: extrude_y(chamfer_rect(47.5, 19.0, 4.0), 50.0), origin),
        ("SM_Bchnx_BedBase", lambda: extrude_y(chamfer_rect(50.0, 7.0, 2.0), 105.0), origin),
        ("SM_Bchnx_PWall", lambda: extrude_y(chamfer_rect(4.0, 22.5, 1.5), 50.0), origin),
        ("SM_Bchnx_SofaBack", lambda: chamfer_box(9.0, 110.0, 42.0, 4.0), origin),
        ("SM_Bchnx_Tube", lambda: tube_geometry(2.5, 100.0, 16), origin),
        ("SM_Bchnx_Post", lambda: lathe([(5.0, 0.0), (5.0, 3.0), (3.8, 5.0), (3.4, 12.0),
                                        (3.0, 90.0), (3.6, 95.0), (2.2, 100.0)], 14), zaxis),
        ("SM_Bchnx_Disc", lambda: lathe([(1.0, 0.0), (40.0, 0.0), (46.0, 2.0), (46.0, 5.0),
                                        (40.0, 7.0), (1.0, 7.0)], 20), zaxis),
        ("SM_Bchnx_Bowl", lambda: lathe([(4.0, 0.0), (22.0, 1.0), (36.0, 8.0), (43.0, 18.0),
                                        (44.0, 24.0), (8.0, 26.0)], 20), zaxis),
        ("SM_Bchnx_Flame", lambda: lathe([(4.0, 0.0), (9.0, 8.0), (10.0, 24.0), (6.0, 44.0),
                                         (2.0, 60.0), (1.0, 64.0)], 14), zaxis),
        ("SM_Bchnx_Bulb", lambda: lathe([(1.2, -6.0), (3.2, -3.0), (3.6, 1.0), (2.4, 4.0),
                                        (1.2, 6.0)], 12), origin),
        ("SM_Bchnx_Bottle", lambda: lathe([(3.2, 0.0), (3.2, 15.0), (2.8, 19.0), (1.5, 24.0),
                                          (1.5, 29.0), (2.1, 30.0), (2.1, 32.0)], 12), zaxis),
        ("SM_Bchnx_Canopy", lambda: canopy_geometry(), zaxis),
        ("SM_Bchnx_Glass", lambda: glass_geometry(), zaxis),
    ]
    for name, data, centre_of in specs:
        verts, tris = data()
        if not verts or not tris:
            raise RuntimeError(f"mesh {name} generated no triangles")
        key = name.replace("SM_Bchnx_", "").lower()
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
float3 col = float3(0.62, 0.56, 0.45) * (0.86 + 0.28 * n) * (0.94 + 0.12 * grain);
float fleck = frac(sin(dot(floor(WP * 1.4), float3(31.7, 11.3, 57.1))) * 24634.63);
col = lerp(col, col * 0.55, step(0.965, fleck));
col = lerp(col, col * 1.18, step(fleck, 0.03));
return float4(saturate(col), 0.96);
"""


def make_sand():
    name = "M_Bchnx_Sand"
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
        "sand_wet": ("M_Bchnx_SandWet", (0.34, 0.30, 0.23), 0.5, 0.0, 0.0),
        "cushion_navy": ("M_Bchnx_CushionNavy", (0.02, 0.04, 0.10), 0.92, 0.0, 0.0),
        "pillow_coral": ("M_Bchnx_PillowCoral", (0.58, 0.17, 0.11), 0.9, 0.0, 0.0),
        "towel_white": ("M_Bchnx_TowelWhite", (0.86, 0.85, 0.82), 0.95, 0.0, 0.0),
        "grey_base": ("M_Bchnx_GreyBase", (0.30, 0.30, 0.31), 0.8, 0.0, 0.0),
        "deck_edge": ("M_Bchnx_DeckEdge", (0.15, 0.16, 0.17), 0.65, 0.25, 0.0),
        "white_paint": ("M_Bchnx_WhitePaint", (0.76, 0.76, 0.75), 0.55, 0.0, 0.0),
        "coal": ("M_Bchnx_Coal", (0.014, 0.014, 0.015), 0.9, 0.0, 0.0),
        "flame_o": ("M_Bchnx_FlameOrange", (1.0, 0.36, 0.05), 0.4, 0.0, 3.0),
        "flame_y": ("M_Bchnx_FlameYellow", (1.0, 0.72, 0.25), 0.4, 0.0, 4.0),
        "bottle_teal": ("M_Bchnx_BottleTeal", (0.02, 0.13, 0.10), 0.15, 0.0, 0.7),
        "bottle_amber": ("M_Bchnx_BottleAmber", (0.30, 0.12, 0.02), 0.15, 0.0, 0.7),
        "bottle_white": ("M_Bchnx_BottleWhite", (0.55, 0.54, 0.50), 0.2, 0.0, 0.4),
    }
    for key, (nm, rgb, rough, metal, emit) in specs.items():
        MAT[key] = make_mat(nm, rgb, rough, metal, emit)
        bump("materials_made")
    reuse_or_make("black", BLACK_METAL, "M_Bchnx_Black", (0.012, 0.012, 0.013), 0.35, 0.4)
    reuse_or_make("steel", STEEL, "M_Bchnx_Steel", (0.56, 0.56, 0.57), 0.32, 1.0)
    reuse_or_make("stone_white", STONE_WHITE, "M_Bchnx_StoneWhite", (0.72, 0.71, 0.68), 0.6)
    reuse_or_make("glass", GLASS_TEAL, "M_Bchnx_Glass", (0.03, 0.10, 0.12), 0.08, 0.4)
    reuse_or_make("bulb", BULB_WARM, "M_Bchnx_BulbWarm", (1.0, 0.78, 0.5), 0.4, 0.0, 10.0)
    reuse_or_make("leaf_a", LEAF_A_MAT, "M_Bchnx_LeafA", (0.05, 0.11, 0.04), 0.75)
    reuse_or_make("leaf_b", LEAF_B_MAT, "M_Bchnx_LeafB", (0.06, 0.12, 0.04), 0.75)
    reuse_or_make("stone", STONE, "M_Bchnx_Stone", (0.42, 0.42, 0.42), 0.75)
    paver_path = PAVER_FIELD if unreal.EditorAssetLibrary.does_asset_exist(PAVER_FIELD) else PAVER
    reuse_or_make("paver", paver_path, "M_Bchnx_Paver", (0.55, 0.54, 0.50), 0.8)
    reuse_or_make("pool_floor", POOL_FLOOR, "M_Bchnx_PoolFloor", (0.75, 0.78, 0.76), 0.35)
    reuse_or_make("pool_water", POOL_WATER, "M_Bchnx_PoolWater", (0.02, 0.16, 0.20), 0.08, 0.2)
    # textured fabric, stone and glass from main (job 545 photoreal pass)
    reuse_or_make("canvas_white", CANVAS_CREAM, "M_Bchnx_CanvasWhite", (0.80, 0.79, 0.74), 0.9)
    reuse_or_make("canvas_teal", CANVAS_TEAL, "M_Bchnx_CanvasTeal", (0.02, 0.23, 0.26), 0.88)
    reuse_or_make("cushion_white", CANVAS_CREAM, "M_Bchnx_CushionWhite", (0.83, 0.82, 0.79), 0.92)
    reuse_or_make("cushion_teal", CANVAS_TEAL, "M_Bchnx_CushionTeal", (0.02, 0.19, 0.21), 0.92)
    reuse_or_make("planter_stone", PLANTER_STONE, "M_Bchnx_PlanterStone", (0.55, 0.55, 0.53), 0.7)
    reuse_or_make("soil", SOIL_MAT, "M_Bchnx_Soil", (0.028, 0.026, 0.024), 0.98)
    reuse_or_make("dark_panel", DARK_METAL, "M_Bchnx_DarkPanel", (0.018, 0.022, 0.028), 0.45, 0.25)
    reuse_or_make("led_warm", GLOW_WARM, "M_Bchnx_LedWarm", (1.0, 0.62, 0.30), 0.5, 0.0, 6.0)
    reuse_or_make("warm_glass", WARM_GLASS, "M_Bchnx_WarmGlass", (0.55, 0.36, 0.16), 0.15, 0.0, 1.4)
    reuse_or_make("tile_dark", TILE_DARK, "M_Bchnx_TileDark", (0.03, 0.10, 0.11), 0.25, 0.1)
    log("materials: %d made in %s, %d reused from main" % (CNT.get("materials_made", 0), GAME,
                                                          CNT.get("materials_reused", 0)))


# ------------------------------------------------------------------ local frame
class Frame:
    """Local frame: lx forward (toward the water), ly left along the shore, lz up from the deck top."""

    def __init__(self, bt, ox, oy, oz, yaw, rng):
        self.b, self.ox, self.oy, self.oz, self.yaw, self.rng = bt, ox, oy, oz, yaw, rng
        self.place_name = ""   # set by try_place; the daybed/cabana builders sign their place with it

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


def add_text(f, label, text, lx, ly, lz, size, dyaw=0.0):
    x, y = f.at(lx, ly)
    TEXTS.append(("%s_%d" % (label, len(TEXTS)), text, x, y, f.oz + lz, f.yaw + dyaw, size))
    bump("signs")


def add_light(f, label, lx, ly, lz, cd, radius, color=(255, 190, 130)):
    x, y = f.at(lx, ly)
    LIGHTS.append(("%s_%d" % (label, len(LIGHTS)), x, y, f.oz + lz, cd, radius, color))
    bump("lights")


# ------------------------------------------------------------------ shared pieces
def corner_sign(f, name, z_panel=200.0, size=30.0, lx=-160.0, ly_c=-365.0):
    """Lit name sign on two posts at the land-side corner of a place, facing the water (+lx)."""
    plen = min(760.0, max(330.0, len(name) * size * 0.72 + 90.0))
    for sgn in (-1.0, 1.0):
        # post foot buried 3 cm in the sand, top at the panel centre so the panel is carried by the posts
        f.put("sign_post", MESH["fin"], MAT["black"], lx - 6.0, ly_c + sgn * (plen / 2 - 18.0),
              (z_panel - 3.0) / 2.0, sx=1.4, sy=1.4, sz=(z_panel + 3.0) / 110.0)
    f.put("sign_panel", MESH["signpanel"], MAT["dark_panel"], lx, ly_c, z_panel, sx=1.0, sy=plen / 1000.0, sz=1.0)
    f.put("sign_trim", MESH["slab"], MAT["led_warm"], lx + 6.0, ly_c, z_panel - 30.0,
          sx=0.08, sy=plen / 100.0, sz=0.5, shadow=False)
    # text on both faces, 5 cm in front of each blade face (panel is 8 cm thick in lx)
    add_text(f, "sign", name, lx + 9.0, ly_c, z_panel, size)
    add_text(f, "sign_back", name, lx - 9.0, ly_c, z_panel, size, dyaw=180.0)


def planter(f, lx, ly, dyaw, kind):
    """A grey planter box 160 (v) x 60 (u) x 45 high with soil; kind 'shrub' or 'palm'."""
    def at(u, v):
        a, b = rot2(dyaw, u, v)
        return lx + a, ly + b
    for sgn in (-1.0, 1.0):
        x, y = at(sgn * 26.0, 0.0)
        f.put("planter_wall", MESH["pwall"], MAT["planter_stone"], x, y, 21.5, dyaw=dyaw, sx=1.0, sy=1.6, sz=1.0)
        x, y = at(0.0, sgn * 76.0)
        f.put("planter_wall", MESH["pwall"], MAT["planter_stone"], x, y, 21.5, dyaw=dyaw + 90.0, sx=1.0,
              sy=0.44, sz=1.0)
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
    f.put("lantern_cap", MESH["disc"], MAT["black"], lx, ly, 19.5, sx=0.7, sy=0.7, sz=1.0)
    bump("lanterns")


def side_table(f, lx, ly, with_bottle=True):
    f.put("table_base", MESH["disc"], MAT["black"], lx, ly, -1.0, sx=0.85, sy=0.85, sz=1.0)
    f.put("table_post", MESH["post"], MAT["black"], lx, ly, 4.0, sx=0.9, sy=0.9, sz=0.5)
    f.put("table_top", MESH["disc"], MAT["stone_white"], lx, ly, 53.5, sx=0.85, sy=0.85, sz=1.0)
    bump("side_tables")
    if with_bottle:
        f.put("bottle_counter", MESH["bottle"], MAT["bottle_teal"], lx + 8.0, ly - 6.0, 61.0,
              dyaw=f.rng.uniform(0.0, 360.0), sx=0.9, sy=0.9, sz=0.9, shadow=False)
        bump("bottles")


def umbrella(f, lx, ly, canopy_mat, canopy_key):
    f.put("umbrella_base", MESH["disc"], MAT["grey_base"], lx, ly, -1.0, sx=1.6, sy=1.6, sz=1.4)
    f.put("umbrella_pole", MESH["post"], MAT["white_paint"], lx, ly, -2.0, sx=1.3, sy=1.3, sz=2.35)
    f.put(canopy_key, MESH["canopy"], canopy_mat, lx, ly, 228.0, sx=1.15, sy=1.15, sz=1.0)
    f.put("umbrella_finial", MESH["bulb"], MAT["white_paint"], lx, ly, 272.0, sx=0.7, sy=0.7, sz=0.7, shadow=False)
    bump("umbrellas")


def daybed(f, lx, ly, cushion_mat, cushion_key, pillow_mat, pillow_key, k=1.0):
    """Daybed centred at (lx, ly): head at -lx, feet at +lx. k scales it: a cabana is 210 wide
    inside its posts, so its daybed is built at 0.8 and centred, clear of the posts."""
    def q(v):
        return v * k
    for a in (-80.0, 80.0):
        for b in (-42.0, 42.0):
            f.put("bed_leg", MESH["fin"], MAT["black"], lx + q(a), ly + q(b), 13.7,
                  sx=1.2, sy=1.2, sz=30.0 / 110.0)
    f.put("bed_base", MESH["bedbase"], MAT["grey_base"], lx, ly, 35.5, dyaw=90.0, sx=1.1 * k, sy=k, sz=1.0)
    for a in (-80.0, -40.0, 0.0, 40.0, 80.0):
        f.put("bed_slat", MESH["slat"], MAT["white_paint"], lx + q(a), ly, 43.8, sx=1.0, sy=1.05 * k, sz=1.0)
    f.put(cushion_key, MESH["cushion"], cushion_mat, lx, ly, 56.2, dyaw=90.0, sx=0.95 * k, sy=k, sz=1.0)
    f.put(pillow_key, MESH["cushionsq"], pillow_mat, lx - q(58.0), ly, 77.0, dyaw=90.0, sx=0.9, sy=0.9, sz=0.9)
    for b in (-45.0, 45.0):
        f.put("bed_headpost", MESH["fin"], MAT["black"], lx - q(108.0), ly + q(b), 48.0,
              sx=1.2, sy=1.2, sz=100.0 / 110.0)
    f.put("bed_headboard", MESH["headboard"], MAT["grey_base"], lx - q(100.0), ly, 50.0,
          sx=1.0, sy=k, sz=0.8)
    f.put("bed_towel", MESH["slab"], MAT["towel_white"], lx + q(42.0), ly, 68.4,
          sx=0.55 * k, sy=0.8 * k, sz=0.3, shadow=False)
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
    # back curtain (land side) and side curtains; the water side stays open
    f.put(curtain_key, MESH["curtain"], curtain_mat, cx - 105.0, cy, 141.0, sx=1.0, sy=0.86, sz=1.47)
    for b in (-125.0, 125.0):
        f.put(curtain_key, MESH["curtain"], curtain_mat, cx, cy + b, 141.0, dyaw=90.0, sx=1.0, sy=0.75, sz=1.47)
    # hanging lantern from the front beam
    f.put("cabana_lantern_wire", MESH["fin"], MAT["black"], cx + 105.0, cy, 235.5, sx=0.4, sy=0.4, sz=0.3, shadow=False)
    f.put("cabana_lantern", MESH["bulb"], MAT["bulb"], cx + 105.0, cy, 212.0, sx=1.3, sy=1.3, sz=1.3, shadow=False)
    # centred and 80%: at full size the daybed ran through the cabana posts at both ends
    daybed(f, cx, cy, cushion_mat, cushion_key, pillow_mat, pillow_key, k=0.8)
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
            f.put("sofa_leg", MESH["fin"], MAT["black"], x, y, 13.7, dyaw=facing, sx=1.2, sy=1.2, sz=30.0 / 110.0)
    x, y = at(-50.0, 0.0)
    f.put("sofa_backpanel", MESH["sofaback"], MAT["grey_base"], x, y, 55.0, dyaw=facing, sx=1.0, sy=1.0, sz=1.0)
    x, y = at(0.0, 0.0)
    f.put("sofa_base", MESH["sofabase"], MAT["grey_base"], x, y, 47.5, dyaw=facing, sx=1.0, sy=2.2, sz=1.0)
    x, y = at(5.0, 0.0)
    f.put("cushion_white", MESH["cushion"], MAT["cushion_white"], x, y, 77.4, dyaw=facing + 90.0, sx=1.22, sy=1.05, sz=1.0)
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
            f.put("chair_leg", MESH["fin"], MAT["black"], x, y, 13.7, dyaw=facing, sx=1.2, sy=1.2, sz=30.0 / 110.0)
    x, y = at(-42.0, 0.0)
    f.put("chair_backpanel", MESH["sofaback"], MAT["grey_base"], x, y, 55.0, dyaw=facing, sx=1.0, sy=0.48, sz=1.0)
    x, y = at(0.0, 0.0)
    f.put("chair_base", MESH["sofabase"], MAT["grey_base"], x, y, 47.5, dyaw=facing, sx=0.85, sy=1.05, sz=1.0)
    x, y = at(4.0, 0.0)
    f.put("cushion_white", MESH["cushion"], MAT["cushion_white"], x, y, 77.4, dyaw=facing + 90.0, sx=0.52, sy=0.95, sz=1.0)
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


# ------------------------------------------------------------------ deck, sand, pool, bars (shore frame)
# Frame for every club: yaw 90, so local +lx is world +y (toward the water north of the pad) and
# local +ly is world -x (along the shore). Deck lx -560..260, ly -750..750; sand lx 260..700.
WZ = -3750.0
SCAN = (-6250.0, 9750.0, 40250.0, 54750.0)      # x0, x1, y0, y1: job 226's shore, 3 m off the pad
STEP = 250.0
DECK_LX0, DECK_LX1, DECK_HALF = -560.0, 260.0, 750.0
SAND_BANDS = 10                                  # ten 44 cm bands: a beach slope, not five big steps
SAND_W = 44.0                                    # band width along lx (260..700)
TOE_LX = DECK_LX1 + SAND_W / 2.0 + (SAND_BANDS - 1) * SAND_W   # centre of the wet band at the waterline
WATER_ACTORS = []


def deck_and_sand(f, ctx):
    """Stone plinth deck from under the lowest deck trace to the deck top, the boardwalk strip on
    its inland edge, and the ten-band sand apron stepping down to the waterline (tops and buried
    bottoms from the traced ground in ctx)."""
    oz = f.oz
    bot = ctx["deck_min"] - 80.0
    f.put("plinth", MESH["slab"], MAT["stone"], -150.0, 0.0, (oz + bot) / 2.0 - oz,
          sx=8.2, sy=15.0, sz=(oz - bot) / 6.0)
    # dark metal fascia round the plinth edge, so the deck reads as a real slab with thickness
    for (fx, fy, fsx, fsy) in ((-560.0, 0.0, 0.03, 15.0), (260.0, 0.0, 0.03, 15.0),
                              (-150.0, -750.0, 8.2, 0.03), (-150.0, 750.0, 8.2, 0.03)):
        f.put("deck_fascia", MESH["slab"], MAT["deck_edge"], fx, fy, -4.0, sx=fsx, sy=fsy, sz=1.0,
              shadow=False)
    for k in range(6):                           # pale boardwalk slabs, butting edge to edge
        f.put("boardwalk", MESH["slab"], MAT["paver"], -515.0, -625.0 + 250.0 * k, 0.8,
              sx=0.9, sy=2.5, sz=0.33, shadow=False)
    for i, (top, btm) in enumerate(ctx["bands"]):
        key = "sand_wet" if i == SAND_BANDS - 1 else "sand"
        f.put(key, MESH["slab"], MAT[key], DECK_LX1 + SAND_W / 2.0 + i * SAND_W, 0.0,
              (top + btm) / 2.0 - oz, sx=SAND_W / 100.0, sy=15.0, sz=(top - btm) / 6.0, shadow=False)
    f.put("sand_step", MESH["slab"], MAT["stone_white"], 285.0, 0.0, -14.0, sx=0.36, sy=1.2, sz=0.67,
          shadow=False)
    bump("deck_plinths")
    bump("sand_aprons")


def pool(f, clx, cly, deep, along, swim_bar=False):
    """Raised beachside pool on the deck: floor, four stone walls, open water, coping ring and
    entry steps up the front (seaward) wall. With swim_bar, the counter stands in the water with
    stools in the water at its front (the back bar is built by the variant, behind the pool)."""
    # sunk 1 cm into the deck: no face at the same height as the deck top to flicker
    f.put("pool_floor", MESH["slab"], MAT["pool_floor"], clx, cly, 5.0,
          sx=deep / 100.0, sy=along / 100.0, sz=1.333)
    for sgn in (-1.0, 1.0):
        f.put("pool_wall", MESH["slab"], MAT["stone"], clx + sgn * (deep / 2.0 - 10.0), cly, 30.5,
              sx=0.2, sy=along / 100.0, sz=10.333)
        f.put("pool_wall", MESH["slab"], MAT["stone"], clx, cly + sgn * (along / 2.0 - 10.0), 30.5,
              sx=(deep - 40.0) / 100.0, sy=0.2, sz=10.333)
        f.put("pool_coping", MESH["slab"], MAT["stone_white"], clx + sgn * (deep / 2.0 - 10.0), cly, 64.8,
              sx=0.6, sy=(along + 40.0) / 100.0, sz=1.167)
        f.put("pool_coping", MESH["slab"], MAT["stone_white"], clx, cly + sgn * (along / 2.0 - 10.0), 64.8,
              sx=(deep - 40.0) / 100.0, sy=0.6, sz=1.167)
        # dark waterline tile band on the inner face, just under the coping
        f.put("pool_tile", MESH["slab"], MAT["tile_dark"], clx + sgn * (deep / 2.0 - 20.0), cly, 58.0,
              sx=0.02, sy=(along - 40.0) / 100.0, sz=1.333)
        f.put("pool_tile", MESH["slab"], MAT["tile_dark"], clx, cly + sgn * (along / 2.0 - 20.0), 58.0,
              sx=(deep - 40.0) / 100.0, sy=0.02, sz=1.333)
    f.put("pool_water", MESH["slab"], MAT["pool_water"], clx, cly, 31.8,
          sx=(deep - 40.0) / 100.0, sy=(along - 40.0) / 100.0, sz=7.667, shadow=False)
    front = clx + deep / 2.0
    f.put("pool_step", MESH["slab"], MAT["stone"], front + 30.0, cly, 11.5, sx=0.6, sy=1.9, sz=3.833)
    f.put("pool_step", MESH["slab"], MAT["stone"], front + 90.0, cly, 23.0, sx=0.6, sy=1.9, sz=7.667)
    for ly in (cly - 100.0, cly + 100.0):     # outside the 190 cm steps, anchored in the coping
        f.put("pool_rail_post", MESH["post"], MAT["steel"], front + 10.0, ly, -2.0,
              sx=1.1, sy=1.1, sz=1.0)
    f.put("pool_rail", MESH["tube"], MAT["steel"], front + 10.0, cly, 96.0,
          sx=0.8, sy=2.0, sz=0.8, shadow=False)
    add_light(f, "light_pool_under", clx, cly, 45.0, 18.0, 420.0, color=(120, 190, 255))
    bump("pools")
    if not swim_bar:
        return
    lx = clx - deep / 2.0 + 110.0                # counter inside the pool, near its back wall
    f.put("swim_counter", MESH["slab"], MAT["dark_panel"], lx, cly, 53.0,
          sx=0.8, sy=(along - 200.0) / 100.0, sz=15.0)
    f.put("swim_counter_top", MESH["slab"], MAT["stone_white"], lx, cly, 101.5,
          sx=1.24, sy=(along - 136.0) / 100.0, sz=1.167)
    f.put("swim_led", MESH["slab"], MAT["led_warm"], lx + 43.0, cly, 90.0,
          sx=0.06, sy=(along - 200.0) / 100.0, sz=0.33, shadow=False)
    f.put("swim_rail", MESH["tube"], MAT["steel"], lx + 62.0, cly, 58.0,
          sx=0.8, sy=(along - 200.0) / 100.0, sz=0.8, shadow=False)
    for ly in (cly - (along / 2.0 - 160.0), cly, cly + (along / 2.0 - 160.0)):
        seg_post(f, "swim_rail_bracket", MAT["steel"], (lx + 40.0, ly, 58.0), (lx + 62.0, ly, 58.0), 0.55)
        bump("swim_rail_brackets")
    n = max(3, int(along / 220.0))
    for i in range(n):
        ly = cly - (along / 2.0 - 140.0) + i * (along - 280.0) / max(1, n - 1)
        f.put("stool_base", MESH["disc"], MAT["black"], lx + 130.0, ly, 8.0, sx=1.05, sy=1.05, sz=1.0)
        f.put("stool_post", MESH["post"], MAT["steel"], lx + 130.0, ly, 12.0, sx=1.2, sy=1.2, sz=0.5)
        f.put("stool_seat", MESH["disc"], MAT["cushion_teal"], lx + 130.0, ly, 62.0, sx=1.0, sy=1.0, sz=1.0)
        bump("swim_stools")
    for ly in (cly - 120.0, cly, cly + 120.0):
        f.put("bottle_amber", MESH["bottle"], MAT["bottle_amber"], lx - 10.0, ly, 105.0,
              sx=0.85, sy=0.85, sz=0.85, shadow=False)
        bump("bottles")
    bump("swim_bars")


def bar_counter(f, lx, length, ly0=0.0, with_stools=True):
    """Dry boardwalk bar counter run along ly at lx: plinth, fluted front, top, LED, foot rail, stools."""
    # top 109.5 above the deck, the resort's 109 bar height: it was 127.5, 52 over the 75 stool seat
    top_z = 106.0
    base_z = top_z - 57.5
    f.put("bar_plinth", MESH["beam"], MAT["deck_edge"], lx, ly0, 5.0, sx=3.0, sy=length / 100.0, sz=1.0)
    f.put("bar_base", MESH["barbase"], MAT["dark_panel"], lx, ly0, base_z, sx=1.0, sy=length / 100.0, sz=1.0)
    f.put("bar_top", MESH["slab"], MAT["stone_white"], lx, ly0, top_z, sx=0.85,
          sy=(length + 20.0) / 100.0, sz=0.7)
    nfin = int((length - 60.0) / 20.0) + 1
    for i in range(nfin):
        f.put("bar_fin", MESH["fin"], MAT["black"], lx + 33.0, ly0 - length / 2 + 30.0 + i * 20.0, base_z,
              sx=1.0, sy=1.0, sz=1.0)
        bump("bar_fins")
    f.put("bar_led", MESH["slab"], MAT["led_warm"], lx + 38.0, ly0, top_z - 7.0, sx=0.06,
          sy=length / 100.0, sz=0.4, shadow=False)
    for i in range(int(length / 200.0)):
        f.put("bar_mat", MESH["slab"], MAT["deck_edge"], lx + 8.0, ly0 - length / 2 + 100.0 + i * 200.0,
              top_z + 3.4, sx=0.6, sy=0.5, sz=0.1, shadow=False)
    for ly in (ly0 - length / 4, ly0 + 20.0, ly0 + length / 4):
        f.put("bar_glass", MESH["glass"], MAT["glass"], lx + 6.0, ly, top_z + 3.4, sx=1.6, sy=1.6, sz=1.6,
              shadow=False)
    f.put("bar_rail", MESH["tube"], MAT["steel"], lx + 58.0, ly0, 28.0, sx=0.8, sy=length / 100.0, sz=0.8)
    for ly in range(int(ly0 - length / 2 + 60.0), int(ly0 + length / 2 - 40.0), 180):
        seg_post(f, "bar_rail_bracket", MAT["steel"], (lx + 34.0, float(ly), 28.0),
                 (lx + 58.0, float(ly), 28.0), 0.55)
        bump("bar_rail_brackets")
    bump("bars")
    if with_stools:
        nst = max(3, int(length / 200.0))
        for i in range(nst):
            ly = ly0 - length / 2 + 110.0 + i * (length - 220.0) / max(1, nst - 1)
            f.put("stool_base", MESH["disc"], MAT["black"], lx + 88.0, ly, -1.0, sx=1.05, sy=1.05, sz=1.0)
            f.put("stool_post", MESH["post"], MAT["steel"], lx + 88.0, ly, 4.0, sx=1.2, sy=1.2, sz=0.66)
            f.put("stool_seat", MESH["disc"], MAT["cushion_teal"], lx + 88.0, ly, 70.0, sx=1.0, sy=1.0, sz=1.0)
            bump("bar_stools")


def back_bar(f, lx, length, ly0=0.0, shelves=3):
    """Back-bar cabinet, glass backing, lit bottle shelves and uprights, run along ly at lx."""
    f.put("backbar_cabinet", MESH["cabinet"], MAT["dark_panel"], lx, ly0, 44.0, sx=1.0, sy=length / 100.0, sz=1.0)
    f.put("backbar_top", MESH["slab"], MAT["grey_base"], lx, ly0, 90.4, sx=0.5, sy=length / 100.0, sz=0.5)
    f.put("backbar_glass", MESH["glasspanel"], MAT["warm_glass"], lx - 17.0, ly0, 205.0, sx=1.0,
          sy=length / 100.0, sz=1.6)
    # warm LED wash behind the bottles, seen through the glass
    f.put("backbar_led", MESH["slab"], MAT["led_warm"], lx - 8.0, ly0, 250.0, sx=0.04,
          sy=length / 100.0, sz=0.3, shadow=False)
    for sgn in (-1.0, 1.0):
        f.put("backbar_upright", MESH["fin"], MAT["black"], lx - 8.0, ly0 + sgn * (length / 2 - 20.0), 160.0,
              sx=1.4, sy=1.4, sz=290.0 / 110.0)
    mats = [(MAT["bottle_teal"], "bottle_teal"), (MAT["bottle_amber"], "bottle_amber"),
            (MAT["bottle_white"], "bottle_white")]
    for si in range(shelves):
        sz_ = 150.0 + si * 45.0
        f.put("backbar_shelf", MESH["slab"], MAT["steel"], lx - 3.0, ly0, sz_, sx=0.3,
              sy=length / 100.0, sz=0.4)
        for i, ly in enumerate(range(int(ly0 - length / 2 + 45.0), int(ly0 + length / 2 - 40.0), 52)):
            bm, bk = mats[(i + si) % 3]
            f.put(bk, MESH["bottle"], bm, lx - 3.0, float(ly) + (si % 2) * 17.0, sz_ + 1.2,
                  dyaw=f.rng.uniform(0.0, 360.0), sx=0.95, sy=0.95, sz=f.rng.uniform(0.9, 1.12), shadow=False)
            bump("bottles")


def fire_pit_at(f, cx, cy, ring_r=85.0):
    """Stone-ringed fire pit at (cx, cy) on the deck: bowl, coal, logs, flames and a warm light."""
    for i in range(9):
        phi = 2.0 * math.pi * i / 9.0
        lx, ly = cx + ring_r * math.cos(phi), cy + ring_r * math.sin(phi)
        s = f.rng.uniform(0.9, 1.2)
        f.put("fire_stone", MESH["stone"], MAT["stone_white"], lx, ly, 14.0,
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
    f.put("flame_y", MESH["flame"], MAT["flame_y"], cx + 4.0, cy - 3.0, 32.0, sx=0.55, sy=0.55, sz=0.62,
          shadow=False)
    f.put("flame_o2", MESH["flame"], MAT["flame_o"], cx - 14.0, cy + 10.0, 29.0, dyaw=70.0, sx=0.65, sy=0.65,
          sz=0.72, shadow=False)
    bump("fire_pits")
    add_light(f, "light_fire", cx, cy, 150.0, 45.0, 750.0, color=(255, 150, 80))


def gazebo(f, cx, cy):
    """Round open gazebo: four white posts, two beam rings, a canvas canopy roof, a hanging lantern."""
    for a in (-170.0, 170.0):
        for b in (-170.0, 170.0):
            f.put("gazebo_post", MESH["post"], MAT["white_paint"], cx + a, cy + b, -2.0,
                  sx=1.6, sy=1.6, sz=2.8)
    for a in (-170.0, 170.0):
        f.put("gazebo_beam_y", MESH["beam"], MAT["white_paint"], cx + a, cy, 264.0, sx=1.4, sy=3.6, sz=1.4)
        f.put("gazebo_beam_x", MESH["beam"], MAT["white_paint"], cx, cy + a, 265.6, dyaw=90.0, sx=1.4, sy=3.6,
              sz=1.4)
    # 1.85 not 2.9: at 2.9 the canopy (radius 319) overhung the deck edge by 109 cm
    f.put("gazebo_roof", MESH["canopy"], MAT["canvas_teal"], cx, cy, 271.5, sx=1.85, sy=1.85, sz=1.0)
    f.put("gazebo_finial", MESH["bulb"], MAT["white_paint"], cx, cy, 316.0, sx=0.7, sy=0.7, sz=0.7,
          shadow=False)
    f.put("gazebo_wire", MESH["fin"], MAT["black"], cx, cy, 252.0, sx=0.4, sy=0.4, sz=0.6, shadow=False)
    f.put("gazebo_lantern", MESH["bulb"], MAT["bulb"], cx, cy, 214.0, sx=1.3, sy=1.3, sz=1.3, shadow=False)
    bump("gazebos")
    add_light(f, "light_gazebo", cx, cy, 215.0, 40.0, 800.0)


def seaward_palms(f):
    """Palm planters at the two seaward deck corners (every variant keeps them clear)."""
    planter(f, 180.0, -660.0, 0.0, "palm")
    planter(f, 180.0, 660.0, 0.0, "palm")


# ------------------------------------------------------------------ the clubs
def build_v1(f, ctx):
    """SOLSTICE BEACH CLUB: swim-up pool and back bar, gazebo behind it, lanterns on the front deck."""
    deck_and_sand(f, ctx)
    seaward_palms(f)
    pool(f, -60.0, -260.0, 360.0, 820.0, swim_bar=True)
    back_bar(f, -330.0, 760.0, ly0=-260.0, shelves=3)
    gazebo(f, -350.0, 470.0)
    side_table(f, -350.0, 470.0)
    lantern_ground(f, 220.0, -520.0)
    lantern_ground(f, 220.0, 60.0)
    corner_sign(f, "SOLSTICE BEACH CLUB", z_panel=205.0, size=30.0, lx=-520.0, ly_c=-450.0)
    add_light(f, "light_bar", -180.0, -260.0, 250.0, 110.0, 1050.0)


def build_v2(f, ctx):
    """PALM SHADE CABANAS: two curtained cabanas, a plunge pool, the boardwalk bar inland."""
    deck_and_sand(f, ctx)
    seaward_palms(f)
    cabana(f, -60.0, -420.0, MAT["canvas_white"], "cabana_roof_white", MAT["canvas_teal"], "curtain_teal",
           MAT["cushion_white"], "cushion_white", MAT["pillow_coral"], "pillow_coral")
    cabana(f, -60.0, 40.0, MAT["canvas_teal"], "cabana_roof_teal", MAT["canvas_white"], "curtain_white",
           MAT["cushion_teal"], "cushion_teal", MAT["towel_white"], "pillow_white")
    pool(f, -300.0, 470.0, 280.0, 480.0)
    bar_counter(f, -380.0, 560.0, ly0=-430.0)
    back_bar(f, -520.0, 520.0, ly0=-430.0, shelves=2)
    string_lights(f, [(-200.0, -640.0), (90.0, -600.0), (140.0, -250.0), (-90.0, 210.0)])
    lantern_ground(f, 220.0, -420.0)
    lantern_ground(f, 220.0, 40.0)
    lantern_ground(f, 60.0, 470.0)
    corner_sign(f, "PALM SHADE CABANAS", z_panel=305.0, size=30.0, lx=-520.0, ly_c=500.0)
    add_light(f, "light_bar", -420.0, -430.0, 230.0, 80.0, 1000.0)
    add_light(f, "light_cabanas", -30.0, -440.0, 260.0, 60.0, 950.0)


def build_v3(f, ctx):
    """DUNE FIRE LOUNGE: fire pit with sofas and armchair round it, plunge pool, daybed row."""
    deck_and_sand(f, ctx)
    seaward_palms(f)
    fire_pit_at(f, -90.0, -400.0)
    sofa(f, -90.0, -620.0, 90.0)
    sofa(f, -90.0, -180.0, 270.0)
    armchair(f, -300.0, -400.0, 0.0)
    side_table(f, -300.0, -520.0)
    pool(f, -220.0, 420.0, 300.0, 540.0)
    beds = [(MAT["cushion_white"], "cushion_white", MAT["pillow_coral"], "pillow_coral"),
            (MAT["cushion_teal"], "cushion_teal", MAT["towel_white"], "pillow_white"),
            (MAT["cushion_white"], "cushion_white", MAT["cushion_navy"], "pillow_navy")]
    for (ly, (cm, ck, pm, pk)) in zip((-470.0, -40.0, 470.0), beds):
        daybed(f, 160.0, ly, cm, ck, pm, pk)
    umbrella(f, 160.0, -270.0, MAT["canvas_teal"], "umbrella_teal")
    umbrella(f, 160.0, 210.0, MAT["canvas_white"], "umbrella_white")
    lantern_ground(f, 220.0, -170.0)
    lantern_ground(f, 220.0, 300.0)
    string_lights(f, [(-330.0, -620.0), (90.0, -620.0), (90.0, -180.0), (-330.0, -180.0)])
    corner_sign(f, "DUNE FIRE LOUNGE", z_panel=205.0, size=28.0, lx=-520.0, ly_c=-480.0)
    add_light(f, "light_pool", -220.0, 420.0, 200.0, 35.0, 900.0, color=(190, 225, 255))


def build_v4(f, ctx):
    """KESTREL POOL HOUSE: swim-up pool mirrored, gazebo, one daybed, a sofa facing the water."""
    deck_and_sand(f, ctx)
    seaward_palms(f)
    pool(f, -60.0, 260.0, 360.0, 820.0, swim_bar=True)
    back_bar(f, -330.0, 760.0, ly0=260.0, shelves=3)
    gazebo(f, -350.0, -470.0)
    side_table(f, -350.0, -470.0)
    daybed(f, 150.0, -470.0, MAT["cushion_white"], "cushion_white", MAT["pillow_coral"], "pillow_coral")
    umbrella(f, 150.0, -250.0, MAT["canvas_white"], "umbrella_white")
    side_table(f, 90.0, -600.0)
    sofa(f, 190.0, -60.0, 0.0)
    lantern_ground(f, 220.0, 105.0)
    lantern_ground(f, 110.0, -680.0)
    corner_sign(f, "KESTREL POOL HOUSE", z_panel=205.0, size=30.0, lx=-520.0, ly_c=480.0)
    add_light(f, "light_bar", -180.0, 260.0, 250.0, 110.0, 1050.0)


def build_v5(f, ctx):
    """LOW TIDE DAYBEDS: daybed rows with umbrellas, plunge pool, boardwalk bar, fire pit lounge."""
    deck_and_sand(f, ctx)
    seaward_palms(f)
    beds = [(MAT["cushion_white"], "cushion_white", MAT["pillow_coral"], "pillow_coral"),
            (MAT["cushion_teal"], "cushion_teal", MAT["towel_white"], "pillow_white"),
            (MAT["cushion_white"], "cushion_white", MAT["cushion_navy"], "pillow_navy")]
    for (ly, (cm, ck, pm, pk)) in zip((-470.0, 0.0, 470.0), beds):
        daybed(f, 150.0, ly, cm, ck, pm, pk)
    umbrella(f, 150.0, -240.0, MAT["canvas_teal"], "umbrella_teal")
    umbrella(f, 150.0, 240.0, MAT["canvas_white"], "umbrella_white")
    pool(f, -260.0, -430.0, 300.0, 560.0)
    bar_counter(f, -380.0, 560.0, ly0=430.0)
    back_bar(f, -520.0, 520.0, ly0=430.0, shelves=2)
    fire_pit_at(f, -90.0, 430.0)
    sofa(f, -90.0, 180.0, 90.0)
    sofa(f, -90.0, 680.0, 270.0)
    lantern_ground(f, 220.0, -150.0)
    lantern_ground(f, 220.0, 150.0)
    string_lights(f, [(-270.0, 150.0), (60.0, 180.0), (60.0, 680.0), (-300.0, 680.0)])
    corner_sign(f, "LOW TIDE DAYBEDS", z_panel=205.0, size=28.0, lx=-520.0, ly_c=-480.0)
    add_light(f, "light_pool", -260.0, -430.0, 200.0, 35.0, 900.0, color=(190, 225, 255))
    add_light(f, "light_bar", -400.0, 430.0, 230.0, 80.0, 1000.0)


def build_v6(f, ctx):
    """NORTH LIGHT LOUNGE: plunge pool, boardwalk bar, sofa lounge round a table, two daybeds."""
    deck_and_sand(f, ctx)
    seaward_palms(f)
    pool(f, -400.0, 500.0, 220.0, 420.0)
    bar_counter(f, -380.0, 540.0, ly0=0.0)
    back_bar(f, -520.0, 540.0, ly0=0.0, shelves=2)
    sofa(f, 40.0, 0.0, 90.0)                 # turn to face the table: was 0, along the shore
    sofa(f, 40.0, 300.0, 270.0)              # was 180
    side_table(f, 40.0, 150.0, with_bottle=False)
    daybed(f, 150.0, -460.0, MAT["cushion_teal"], "cushion_teal", MAT["towel_white"], "pillow_white")
    daybed(f, 150.0, 470.0, MAT["cushion_white"], "cushion_white", MAT["pillow_coral"], "pillow_coral")
    umbrella(f, 150.0, -260.0, MAT["canvas_teal"], "umbrella_teal")
    umbrella(f, 170.0, 260.0, MAT["canvas_white"], "umbrella_white")
    lantern_ground(f, 220.0, -150.0)
    lantern_ground(f, 220.0, 150.0)
    corner_sign(f, "NORTH LIGHT LOUNGE", z_panel=205.0, size=28.0, lx=-520.0, ly_c=-520.0)
    add_light(f, "light_bar", -400.0, 0.0, 230.0, 80.0, 1000.0)
    add_light(f, "light_lounge", 40.0, 150.0, 230.0, 60.0, 950.0)


BUILDERS = [
    ("solstice", build_v1, "SOLSTICE BEACH CLUB"),
    ("palm_shade", build_v2, "PALM SHADE CABANAS"),
    ("dune_fire", build_v3, "DUNE FIRE LOUNGE"),
    ("kestrel", build_v4, "KESTREL POOL HOUSE"),
    ("low_tide", build_v5, "LOW TIDE DAYBEDS"),
    ("north_light", build_v6, "NORTH LIGHT LOUNGE"),
]
MAX_CLUBS = 6


# ------------------------------------------------------------------ shore scan and club spots
def in_water_rect(x, y):
    return any(r[0] <= x <= r[1] and r[2] <= y <= r[3] for r in CC.WATER)


def bed_ground(clear, x, y):
    """Ground at x, y; over the bay water (first hit is the surface plane) trace on under it for
    the bed, the way cl_np_dirt_shore.py does."""
    z = clear.ground(x, y)
    if z is None:
        return None
    if in_water_rect(x, y) and z <= WZ + 5.0:
        ignore = list(clear._ignore or []) + WATER_ACTORS
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, WZ - 5.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return z
        t = h.to_tuple()
        return t[5].z if t[0] else z
    return z


def at90(ox, oy, lx, ly):
    """World (x, y) of frame point (lx, ly) at yaw 90: x = ox - ly, y = oy + lx."""
    return (ox - ly, oy + lx)


def scan_shore(clear):
    """Ground grid over SCAN and the waterline points: land cells with water to their north and a
    gentle inland slope (job 226's recipe). Returns the shore points."""
    x0, x1, y0, y1 = SCAN
    nx = int((x1 - x0) / STEP) + 1
    ny = int((y1 - y0) / STEP) + 1
    zs = []
    for j in range(ny):
        row = []
        for i in range(nx):
            row.append(bed_ground(clear, x0 + i * STEP, y0 + j * STEP))
        zs.append(row)
    log("shore scan: %d x %d = %d ground traces over x %.0f..%.0f, y %.0f..%.0f"
        % (nx, ny, nx * ny, x0, x1, y0, y1))
    pts = []
    for j in range(2, ny - 1):
        for i in range(nx):
            z = zs[j][i]
            if z is None or z <= WZ + 15.0 or z > WZ + 700.0:
                continue
            zn = zs[j + 1][i]
            xn, yn = x0 + i * STEP, y0 + (j + 1) * STEP
            if not ((zn is None or zn <= WZ + 5.0) and in_water_rect(xn, yn)):
                continue
            zi = zs[j - 2][i]
            if zi is None:
                continue
            slope = abs(zi - z) / (2.0 * STEP)
            if slope > 0.22:
                continue
            pts.append((xn, yn - STEP / 2.0, slope))
    log("shore scan: %d gentle waterline points" % len(pts))
    return pts


def shore_centres(pts):
    """Candidate club centres along the shore: gentle points at least 17 m apart in x, west first."""
    out = []
    for (x, yw, slope) in sorted(pts):
        if all(abs(x - c[0]) >= 1700.0 for c in out):
            out.append((x, yw, slope))
    log("shore scan: %d candidate centres at least 17 m apart: %s"
        % (len(out), ", ".join("x %.0f (y %.0f, slope %.2f)" % c for c in out) or "none"))
    return out


def eval_candidate(clear, cx, yw, what):
    """Traces and clearance for a club centred on waterline (cx, yw). Returns (ctx, None) or
    (None, reason). The frame origin sits so the wet band's centre (TOE_LX) is on the waterline."""
    oy = yw - TOE_LX
    x0, x1, y0, y1 = cx - DECK_HALF, cx + DECK_HALF, oy + DECK_LX0, oy + DECK_LX1 + SAND_W * SAND_BANDS
    if x0 < -6200.0 or x1 > 9800.0 or y0 < 40180.0 or y1 > 54750.0:
        return None, "footprint outside the shore area (x %.0f..%.0f, y %.0f..%.0f)" % (x0, x1, y0, y1)
    deck_zs = []
    for lx in (-460.0, -150.0, 160.0):
        for ly in (-650.0, 0.0, 650.0):
            wx, wy = at90(cx, oy, lx, ly)
            z = clear.ground(wx, wy)
            if z is None:
                return None, "no ground traced on the deck at (%.0f, %.0f)" % (wx, wy)
            deck_zs.append(z)
    if min(deck_zs) <= WZ + 25.0:
        return None, "deck ground at or below the water (%.1f)" % min(deck_zs)
    if max(deck_zs) - min(deck_zs) > 170.0:
        return None, "deck ground spread %.0f cm over the samples" % (max(deck_zs) - min(deck_zs))
    if max(deck_zs) > WZ + 500.0:
        return None, "deck ground %.1f is up the hill, not the shore (the sand bands would terrace)" % max(deck_zs)
    deck_top = max(deck_zs) + 20.0
    if deck_top - (WZ + 2.0) < 80.0:
        return None, "deck only %.0f cm over the water: no sand slope" % (deck_top - WZ)
    for ly in (-650.0, -300.0, 0.0, 300.0, 650.0):
        wx, wy = at90(cx, oy, 640.0, ly)
        z = bed_ground(clear, wx, wy)
        if z is None or z > WZ + 90.0 or z < WZ - 350.0:
            return None, "sand toe bed at (%.0f, %.0f) is %s, not shallow water edge" % (
                wx, wy, "missing" if z is None else "%.0f" % z)
    band_min = []
    for i in range(SAND_BANDS):
        clx = DECK_LX1 + SAND_W / 2.0 + i * SAND_W
        vals = []
        for ly in (-650.0, 0.0, 650.0):
            wx, wy = at90(cx, oy, clx, ly)
            z = bed_ground(clear, wx, wy)
            if z is None:
                return None, "no ground under sand band %d at (%.0f, %.0f)" % (i, wx, wy)
            vals.append(z)
        if i == 0 and min(vals) <= WZ + 5.0:
            return None, "water reaches the upper sand band (%.1f)" % min(vals)
        band_min.append(min(vals))
    tops = [deck_top - 16.0 - i * ((deck_top - 16.0) - (WZ + 2.0)) / (SAND_BANDS - 1.0)
            for i in range(SAND_BANDS)]
    bands = []
    for i in range(SAND_BANDS):
        if i < SAND_BANDS - 1:
            btm = min(tops[i + 1] - 20.0, band_min[i] - 50.0)
        else:
            btm = min(WZ - 120.0, band_min[i] - 50.0)
        bands.append((tops[i], btm))
    if not clear.is_clear(x0, x1, y0, y1, deck_top - 260.0, deck_top + 460.0, margin=50.0, what=what):
        return None, "blocked (see skip line above)"
    ctx = {"ox": cx, "oy": oy, "deck_top": deck_top, "deck_min": min(deck_zs), "bands": bands,
           "rect": (x0, x1, y0, y1)}
    return ctx, None


def rects_overlap(a, b, m=50.0):
    return a[0] - m < b[1] and b[0] - m < a[1] and a[2] - m < b[3] and b[2] - m < a[3]


def try_club(bt, clear, key, builder, disp_name, cx, yw, built_rects):
    """One club at centre (cx, yw): traces, clearance, build with rollback on failure, claim."""
    ctx, why = eval_candidate(clear, cx, yw, "%s at x %.0f" % (key, cx))
    if ctx is None:
        log("skip %s at x %.0f, waterline y %.0f: %s" % (key, cx, yw, why))
        return False
    if any(rects_overlap(ctx["rect"], r) for r in built_rects):
        log("skip %s at x %.0f: overlaps a club already built this run" % (key, cx))
        return False
    rng = random.Random(319000 + int(abs(cx)) + int(abs(yw)))
    f = Frame(bt, ctx["ox"], ctx["oy"], ctx["deck_top"], 90.0, rng)
    f.place_name = disp_name
    snap = bt.snapshot()
    n_texts, n_lights = len(TEXTS), len(LIGHTS)
    cnt_before = dict(CNT)
    try:
        builder(f, ctx)
    except Exception:  # noqa: BLE001
        bt.rollback(snap)
        del TEXTS[n_texts:]
        del LIGHTS[n_lights:]
        CNT.clear()
        CNT.update(cnt_before)
        log("skip %s at x %.0f: builder failed, its pieces were dropped:\n%s"
            % (key, cx, traceback.format_exc()[-1200:]))
        return False
    x0, x1, y0, y1 = ctx["rect"]
    clear.claim(x0, x1, y0, y1, ctx["deck_top"] - 260.0, ctx["deck_top"] + 460.0)
    built_rects.append(ctx["rect"])
    bump("clubs")
    log("built %s (%s) at club centre x %.0f, waterline y %.0f, deck top %.1f (lowest deck trace %.1f), "
        "sand toe y %.0f" % (key, disp_name, cx, yw, ctx["deck_top"], ctx["deck_min"], y1))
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
    log("lights: %d warm point lights (no shadows)" % n)


def spawn_texts():
    text_mat = None
    if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
        text_mat = unreal.load_asset(TEXT_MAT)
    else:
        log("text material %s missing: signs use the default text material" % TEXT_MAT)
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
            log("text %s: alignment not set (%s)" % (label, e))
        if text_mat is not None:
            c.set_editor_property("text_material", text_mat)
        try:
            c.set_editor_property("cast_shadow", False)
        except Exception:  # noqa: BLE001
            pass
        n += 1
    log("signs: %d lit invented-name text signs" % n)


# ------------------------------------------------------------------ run
def run():
    # verify the meshes with no fallback first: a missing one leaves the old build intact
    missing = [p for p in (PALM, LEAF_A, LEAF_B) if not unreal.EditorAssetLibrary.does_asset_exist(p)]
    if missing:
        raise RuntimeError("missing reused meshes (on main?): " + ", ".join(missing))
    prior = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        ea.destroy_actor(a)
    log("destroyed %d old bchnx_ actors (only bchnx_ actors are ever destroyed; nothing is hidden)" % len(prior))

    build_materials()
    build_meshes()

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    WATER_ACTORS[:] = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith("bay_water")]
    log("water actors ignored in bed traces: %d" % len(WATER_ACTORS))
    centres = shore_centres(scan_shore(clear))

    bt = Batch()
    built, built_rects = [], []
    for (cx0, yw, _slope) in centres:
        if len(built) >= MAX_CLUBS:
            break
        key, builder, disp_name = BUILDERS[len(built) % len(BUILDERS)]
        done = False
        for dx in (0.0, -300.0, 300.0, -600.0, 600.0, -900.0, 900.0):
            if try_club(bt, clear, key, builder, disp_name, cx0 + dx, yw, built_rects):
                built.append(key)
                done = True
                break
        if not done:
            bump("clubs_skipped")
            log("no clear spot for %s (%s) near centre x %.0f this run" % (key, disp_name, cx0))
    if len(built) < 3:
        log("ERROR: only %d beach club(s) built (%s); the shore needs 3 to 6 - check the scan and skip lines above"
            % (len(built), ", ".join(built) or "none"))
    ka, ni = bt.flush()
    bump("instances", ni)
    bump("actors", ka)
    log("instanced %d pieces in %d ISM actors" % (ni, ka))
    spawn_texts()
    spawn_lights()
    log("clubs built (%d): %s" % (len(built), ", ".join(built) or "none"))
    log("counts: %s" % dict(sorted(CNT.items())))
    log("nothing existing hidden, moved or removed; only bchnx_* actors from the previous run were destroyed")


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
try:
    unreal.log("BCHNX " + " | ".join(L))
except Exception:  # noqa: BLE001
    pass
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
