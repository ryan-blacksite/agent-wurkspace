"""night_beaches (SWARM.md job 336, label prefix nl336x_, folder City/Night/Beaches):
Night lights for the beach clubs: string lights over patios, uplit palms and trees, lit pool
edges, lanterns, warm window glow on hangout spots.

Job row, word for word: "Night lights for the beach clubs: string lights over patios, uplit
palms and trees, lit pool edges, lanterns, warm window glow on hangout spots | nl336x_ |
City/Night/Beaches | open"
Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"
Ryan (Dec 13, beaches, word for word): "Get some nice beaches with all kinds of nice beach side
pools with bars in the pools and seating area's and gazebos and cabanas and that nice shit on
the beaches."
Governing rules (SWARM.md "Wonders and night lights (327-338)"): add only (never tear out, move
or re-material a built piece), every spot checked with Scripts/city_clear.py, real-looking pieces
only, no real brands, lights cast no shadows, at most 150 real light actors (the rest emissive).

Where (found at run time, nothing guessed in advance): this job adds light to beach clubs that are
already in the level, it does not invent new club sites. At run time it reads back every instanced
piece of jobs 271 (hbcx_), 318 (bchbx_), 319 (bchnx_), 320 (bchex_), 321 (bchfx_), 322 (bchcx_) and
323 (bchrx_), so clubs that had to shift to find a clear spot are lit where they actually stand,
and clubs a later job has not built yet are simply absent. Each fixture is anchored to a discovered
piece (a pool's water rectangle, a sign panel, a palm, a tray/deck slab) and is placed only when
its own box passes Clearance.is_clear and its traced ground is dry land over the waterline; a bay
or a segment that fails is skipped and logged. One Clearance with allow_water=True is used, as
beach_north_pad.py and beach_channel.py do on their shores: the coarse bay-water rectangles cover
dry decks (the south boardwalk, the north pad shore, the channel coves), so the dry-ground trace
at every fixture (never at or below the water surface z -3750) plus staying on/near a discovered
beach piece is what keeps every new piece out of open water. Bayfront walkways stay clear: festoon
poles and lanterns must stand inside a discovered tray/deck slab footprint, never on the paved
walkway east/north of a tray.

What it builds (all generated meshes under nl336x_, materials in /Game/City/Night/Beaches):
  1. pool edge LEDs: segmented warm-white strips sitting 0.6 cm over the traced coping top along
     both long edges of every discovered pool (emissive only; the pool lights the beach scripts
     already placed stay as they are).
  2. sign underglow: a warm LED bar 0.6 cm under the bottom edge of every discovered club sign
     panel (emissive only) -- the warm glow on the hangout spots' lit signs and bar fronts.
  3. festoon bays: over seating that has no strings yet, four slim black poles at the corners of
     an 8.0 x 3.4 m bay on the tray/deck, sagging wires round the perimeter with warm bulbs every
     ~95 cm, and one shadowless warm point light over the bay. Bays already strung by a beach job
     (festoon/string/pergola bulbs found there) are left alone.
  4. palm uplights: one or two small black uplight cans with emissive lenses on the deck/tray
     1.15-1.7 m from each discovered palm (only where the can's own spot is clear), plus one small
     shadowless warm light at the first can when a palm gets at least one.
  5. corner lanterns: low bollard lanterns with emissive globes at the corners of tray/deck slabs
     where the corner spot is clear and no beach-job lantern already stands there (emissive only).
Real point lights are capped at 140 (under the 150 rule) and cast no shadows; everything else is
emissive material. No people, no real brands, no new buildings, no text.

Safety: the only actors ever destroyed are nl336x_* from a previous run of this script (the reused
material paths are checked first and a fallback material is made if one is missing).
Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only, after the beach jobs in that stretch):
    py "Scripts/night_beaches.py"
Log: night_beaches.txt next to this script. Safe to re-run (destroys only nl336x_* first).
Model: Muse Spark 1.3 Contributor (photoreal pass; no geometry moved, only fixture gauges)
"""

import math
import os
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

P = "nl336x_"
FOLDER = "City/Night/Beaches"
GAME = "/Game/City/Night/Beaches"
LOG = os.path.splitext(__file__)[0] + ".txt"
FLIP = True             # triangle winding of generated meshes (same convention as out_park.py)

BEACH_PREFIXES = ("hbcx_", "bchbx_", "bchnx_", "bchex_", "bchfx_", "bchcx_", "bchrx_")
WATERLINE = -3750.0     # bay / channel water surface
DRY_MIN = WATERLINE + 5.0   # traced ground must be over this to stand a fixture on it
MAX_LIGHTS = 140        # SWARM cap is 150 real light actors; keep a margin

L = []
CNT = {}
LIGHTS = []             # (label, x, y, z, candela, radius, (r, g, b))
MESH = {}
MAT = {}

# reused materials (every path verified under unreal/Content/ on this branch; a fallback is made
# if one is missing at run time, logged before anything is destroyed)
BLACK_METAL = "/Game/Materials/Exterior/M_Ext_Black"
BULB_WARM = "/Game/City/StreetLife/M_Lifex_BulbWarm"
UPLIGHT_LENS = "/Game/City/StreetLife/M_Lifex_UplightLens"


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
    a.set_actor_label(label if label.startswith(P) else P + label)   # first: a failure below still leaves an nl336x_ actor to clean up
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
            raise ValueError(f"nl336x part {key} mixes meshes")
        if e[1] is not mat:
            raise ValueError(f"nl336x part {key} mixes materials")
        e[2].append(t)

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
        ("SM_Nl336x_Slab", lambda: chamfer_box(50.0, 50.0, 3.0, 1.2), origin),
        ("SM_Nl336x_Post", lambda: lathe([(5.0, 0.0), (5.0, 3.0), (3.8, 5.0), (3.4, 12.0),
                                          (3.0, 90.0), (3.6, 95.0), (2.2, 100.0)], 14), zaxis),
        ("SM_Nl336x_Disc", lambda: lathe([(1.0, 0.0), (40.0, 0.0), (46.0, 2.0), (46.0, 5.0),
                                          (40.0, 7.0), (1.0, 7.0)], 20), zaxis),
        ("SM_Nl336x_Bulb", lambda: lathe([(1.2, -6.0), (3.2, -3.0), (3.6, 1.0), (2.4, 4.0),
                                          (1.2, 6.0)], 12), origin),
    ]
    for name, data, centre_of in specs:
        verts, tris = data()
        if not verts or not tris:
            raise RuntimeError(f"mesh {name} generated no triangles")
        key = name.replace("SM_Nl336x_", "").lower()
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
    MAT["led_warm"] = make_mat("M_Nl336x_LedWarm", (1.0, 0.70, 0.42), 0.45, 0.0, 3.5)
    bump("materials_made")
    reuse_or_make("black", BLACK_METAL, "M_Nl336x_Black", (0.012, 0.012, 0.013), 0.35, 0.4)
    reuse_or_make("bulb", BULB_WARM, "M_Nl336x_BulbWarm", (1.0, 0.78, 0.5), 0.4, 0.0, 10.0)
    reuse_or_make("lens", UPLIGHT_LENS, "M_Nl336x_UplightLens", (1.0, 0.72, 0.44), 0.4, 0.0, 6.0)
    log("materials: %d made in %s, %d reused from main" % (CNT.get("materials_made", 0), GAME,
                                                           CNT.get("materials_reused", 0)))


# ------------------------------------------------------------------ small geometry helpers
def median(vals):
    s = sorted(vals)
    n = len(s)
    if not n:
        return None
    return s[n // 2] if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2])


def aabb(cx, cy, hx, hy, yaw_deg):
    """Axis-aligned box (x0, x1, y0, y1) of a rectangle centred (cx, cy), half extents hx (local x)
    and hy (local y), turned by yaw_deg."""
    r = math.radians(yaw_deg)
    pts = []
    for lx, ly in ((hx, hy), (hx, -hy), (-hx, hy), (-hx, -hy)):
        pts.append((cx + math.cos(r) * lx - math.sin(r) * ly,
                    cy + math.sin(r) * lx + math.cos(r) * ly))
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys)


def ground_ok(clear, x, y):
    """Traced standing ground at (x, y) when it is dry land over the waterline, else None."""
    z = clear.ground(x, y)
    if z is None or z <= DRY_MIN:
        return None
    return z


def in_support(x, y, supports, expand=20.0):
    """True when (x, y) lies inside a discovered tray/deck slab footprint (expanded by expand)."""
    for s in supports:
        dx, dy = x - s["x"], y - s["y"]
        r = math.radians(s["yaw"])
        lx = math.cos(r) * dx + math.sin(r) * dy
        ly = -math.sin(r) * dx + math.cos(r) * dy
        if abs(lx) <= s["hx"] + expand and abs(ly) <= s["hy"] + expand:
            return True
    return False


def seg_world(bt, key, mesh, mat, p0, p1, r_scale):
    """A post-mesh segment between world points p0 and p1 (the beach scripts' seg_post, in world)."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1.0:
        return
    pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
    yaw = math.degrees(math.atan2(dy, dx))
    bt.add(key, mesh, mat,
           xform(p0[0], p0[1], p0[2], yaw=yaw, sx=r_scale, sy=r_scale, sz=ln / 100.0, pitch=pitch))


def add_light(label, x, y, z, candela, radius, color=(255, 190, 130)):
    if len(LIGHTS) >= MAX_LIGHTS:
        bump("lights_over_budget")
        return
    LIGHTS.append((f"{label}_{len(LIGHTS)}", float(x), float(y), float(z), float(candela),
                   float(radius), color))


# ------------------------------------------------------------------ discovery of the beach clubs
def discover():
    """Every beach-club piece already in the level, as dicts with centre, yaw and local half extents.

    Instanced pieces give one entry per instance (translation/yaw/scale of the instance plus the mesh
    bounding box); single-actor pieces give one entry from the actor transform. Own nl336x_ actors
    are already destroyed when this runs, and are skipped anyway."""
    pieces = []
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith(P):
            continue
        pref = None
        for pfx in BEACH_PREFIXES:
            if lab.startswith(pfx):
                pref = pfx
                break
        if pref is None:
            continue
        key = lab[len(pref):].lower()
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible():
                continue
            sm = c.static_mesh
            if sm is None:
                continue
            bb = sm.get_bounding_box()
            lo, hi = bb.min, bb.max
            base = {"prefix": pref, "key": key, "mesh": sm.get_name(), "label": lab}
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                for i in range(c.get_instance_count()):
                    t = c.get_instance_transform(i, True)
                    rot = t.rotation.rotator()
                    d = dict(base)
                    d.update(x=t.translation.x, y=t.translation.y, z=t.translation.z,
                             yaw=rot.yaw, pitch=rot.pitch, roll=rot.roll,
                             sx=t.scale3d.x, sy=t.scale3d.y, sz=t.scale3d.z,
                             hx=0.5 * (hi.x - lo.x) * t.scale3d.x,
                             hy=0.5 * (hi.y - lo.y) * t.scale3d.y,
                             top_off=hi.z * t.scale3d.z, bot_off=lo.z * t.scale3d.z)
                    pieces.append(d)
            else:
                try:
                    loc = a.get_actor_location()
                    rot = a.get_actor_rotation()
                    sc = a.get_actor_scale3d()
                    d = dict(base)
                    d.update(x=loc.x, y=loc.y, z=loc.z, yaw=rot.yaw, pitch=rot.pitch, roll=rot.roll,
                             sx=sc.x, sy=sc.y, sz=sc.z,
                             hx=0.5 * (hi.x - lo.x) * sc.x, hy=0.5 * (hi.y - lo.y) * sc.y,
                             top_off=hi.z * sc.z, bot_off=lo.z * sc.z)
                    pieces.append(d)
                except Exception as e:  # noqa: BLE001
                    log(f"discover: single-actor piece {lab} unreadable ({e}); skipped")
    counts = {}
    for p in pieces:
        counts[p["prefix"]] = counts.get(p["prefix"], 0) + 1
    log(f"discovered {len(pieces)} beach-club pieces: " +
        (", ".join(f"{k} {v}" for k, v in sorted(counts.items())) or "none"))
    return pieces


def is_palm(p):
    return p["key"] == "palm" or "palm" in p["mesh"].lower()


def is_pool(p):
    return p["key"] in ("pool_water", "cube_water")


def is_sign(p):
    return p["key"].endswith("sign_panel") or p["key"] == "guard_sign"


def dedupe(items, cell=50.0):
    """Items sorted deterministically, first of each cell-sized plan bucket kept."""
    out, seen = [], set()
    for it in sorted(items, key=lambda q: (round(q["x"]), round(q["y"]), q["prefix"], q["label"])):
        k = (int(round(it["x"] / cell)), int(round(it["y"] / cell)))
        if k in seen:
            continue
        seen.add(k)
        out.append(it)
    return out


# ------------------------------------------------------------------ 1. pool edge LEDs
def build_pool_leds(bt, clear, pools):
    for idx, p in enumerate(pools):
        if abs(p["pitch"]) > 1.0 or abs(p["roll"]) > 1.0:
            log(f"pool {idx} ({p['label']} at {p['x']:.0f},{p['y']:.0f}): tilted water piece, no edge strips")
            bump("pools_skipped_tilted")
            continue
        hx, hy = p["hx"], p["hy"]
        long_x = hx >= hy
        long_len = 2.0 * (hx if long_x else hy)
        short_half = hy if long_x else hx
        if long_len < 300.0:
            log(f"pool {idx} ({p['label']}): only {long_len:.0f} cm long, too small for edge strips")
            bump("pools_skipped_small")
            continue
        water_top = p["z"] + p["top_off"]
        yaw = p["yaw"]
        r = math.radians(yaw)
        usable = long_len - 90.0
        seg_len, seg_pitch = 96.0, 104.0
        placed = skipped = 0
        for side in (-1.0, 1.0):
            cross = side * (short_half + 18.0)
            along = -usable / 2.0 + seg_len / 2.0
            while along <= usable / 2.0 - seg_len / 2.0 + 1.0:
                lx, ly = (along, cross) if long_x else (cross, along)
                wx = p["x"] + math.cos(r) * lx - math.sin(r) * ly
                wy = p["y"] + math.sin(r) * lx + math.cos(r) * ly
                gz = ground_ok(clear, wx, wy)
                if gz is None or not (water_top - 15.0 <= gz <= water_top + 40.0):
                    skipped += 1
                else:
                    yaw_i = yaw if long_x else yaw + 90.0
                    x0, x1, y0, y1 = aabb(wx, wy, seg_len / 2.0, 4.0, yaw_i)
                    if clear.is_clear(x0, x1, y0, y1, gz + 0.6, gz + 3.6, margin=5.0):
                        # LED channel: 4 cm wide emissive strip (the clearance box stays 8 cm, conservative)
                        bt.add("pool_led", MESH["slab"], MAT["led_warm"],
                               xform(wx, wy, gz + 0.6 + 1.5, yaw=yaw_i,
                                     sx=seg_len / 100.0, sy=0.04, sz=0.5), shadow=False)
                        clear.claim(x0, x1, y0, y1, gz + 0.6, gz + 3.6)
                        placed += 1
                        bump("pool_led_segments")
                    else:
                        skipped += 1
                along += seg_pitch
        bump("pools")
        log(f"pool {idx} ({p['prefix']} at {p['x']:.0f},{p['y']:.0f}, water top {water_top:.1f}): "
            f"{placed} coping LED segments placed, {skipped} skipped (no coping traced there or not clear)")


# ------------------------------------------------------------------ 2. sign underglow bars
def build_sign_bars(bt, clear, signs):
    for idx, p in enumerate(signs):
        if abs(p["pitch"]) > 1.0 or abs(p["roll"]) > 1.0:
            bump("signs_skipped_tilted")
            continue
        hx, hy = p["hx"], p["hy"]
        long_x = hx >= hy
        length = 2.0 * (hx if long_x else hy)
        if length < 200.0:
            bump("signs_skipped_small")
            continue
        bottom = p["z"] + p["bot_off"]
        strip_len = length - 80.0
        yaw_i = p["yaw"] if long_x else p["yaw"] + 90.0
        x0, x1, y0, y1 = aabb(p["x"], p["y"], strip_len / 2.0, 3.0, yaw_i)
        if not clear.is_clear(x0, x1, y0, y1, bottom - 3.6, bottom - 0.6, margin=5.0):
            log(f"sign {idx} ({p['label']} at {p['x']:.0f},{p['y']:.0f}): underglow bar not clear, skipped")
            bump("sign_bars_skipped")
            continue
        bt.add("sign_led", MESH["slab"], MAT["led_warm"],
               xform(p["x"], p["y"], bottom - 0.6 - 1.5, yaw=yaw_i,
                     sx=strip_len / 100.0, sy=0.06, sz=0.5), shadow=False)
        clear.claim(x0, x1, y0, y1, bottom - 3.6, bottom - 0.6)
        bump("sign_bars")
        log(f"sign {idx} ({p['label']} at {p['x']:.0f},{p['y']:.0f}): underglow bar {strip_len:.0f} cm under the panel")


# ------------------------------------------------------------------ 3. festoon bays over unstrung seating
BAY_CROSS = 170.0     # pole offset cross-shore (bay 3.4 m wide, fits a 4.5 m tray with poles on it)
BAY_ALONG = 400.0     # pole offset along-shore (bay 8.0 m long)
POLE_H = 320.0
BIN = 1000.0


def festoon_bulb_count(bulbs_xy, cx, cy, yaw_deg):
    r = math.radians(yaw_deg)
    n = 0
    for (x, y) in bulbs_xy:
        dx, dy = x - cx, y - cy
        lx = math.cos(r) * dx + math.sin(r) * dy
        ly = -math.sin(r) * dx + math.cos(r) * dy
        if abs(lx) <= BAY_CROSS + 150.0 and abs(ly) <= BAY_ALONG + 150.0:
            n += 1
    return n


def build_festoon_bays(bt, clear, anchors, bulbs_xy, supports, pools):
    bins = {}
    for p in anchors:
        bins.setdefault((int(math.floor(p["x"] / BIN)), int(math.floor(p["y"] / BIN))), []).append(p)
    shifts = [(0.0, 0.0), (0.0, 250.0), (0.0, -250.0), (120.0, 0.0), (-120.0, 0.0),
              (0.0, 500.0), (0.0, -500.0), (120.0, 250.0), (-120.0, -250.0), (120.0, -250.0), (-120.0, 250.0)]
    pole_locals = [(-BAY_CROSS, -BAY_ALONG), (BAY_CROSS, -BAY_ALONG),
                   (BAY_CROSS, BAY_ALONG), (-BAY_CROSS, BAY_ALONG)]   # perimeter order
    for bk in sorted(bins):
        here = bins[bk]
        if len(here) < 10:
            continue
        cx = sum(p["x"] for p in here) / len(here)
        cy = sum(p["y"] for p in here) / len(here)
        votes = {}
        for p in here:
            if abs(p["pitch"]) > 1.0 or abs(p["roll"]) > 1.0 or is_palm(p):
                continue
            bucket = int(round((p["yaw"] % 180.0) / 5.0)) * 5 % 180
            # weight by plan area (capped): a tray/deck slab's yaw is the club's frame yaw, and it
            # must outvote the many small pieces a builder turned 90 degrees (daybed slats and the like)
            votes[bucket] = votes.get(bucket, 0.0) + min(p["hx"] * p["hy"], 50000.0)
        if not votes:
            continue
        yaw = sorted(votes.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
        r = math.radians(yaw)
        built = False
        first_reason = "no candidate tried"
        for ci, (ds_cross, ds_along) in enumerate(shifts):
            bcx = cx + math.cos(r) * ds_cross - math.sin(r) * ds_along
            bcy = cy + math.sin(r) * ds_cross + math.cos(r) * ds_along
            if festoon_bulb_count(bulbs_xy, bcx, bcy, yaw) >= 3:
                bump("bays_already_strung")
                if ci == 0:
                    first_reason = "already strung by a beach job at this centre"
                continue
            poles = []
            reason = None
            for (lx, ly) in pole_locals:
                wx = bcx + math.cos(r) * lx - math.sin(r) * ly
                wy = bcy + math.sin(r) * lx + math.cos(r) * ly
                gz = ground_ok(clear, wx, wy)
                if gz is None:
                    reason = "a pole spot has no dry ground"
                    break
                if not in_support(wx, wy, supports, expand=20.0):
                    reason = "a pole spot is off the tray/deck slabs"
                    break
                in_pool = False
                for pp in pools:
                    dx, dy = wx - pp["x"], wy - pp["y"]
                    pr = math.radians(pp["yaw"])
                    plx = math.cos(pr) * dx + math.sin(pr) * dy
                    ply = -math.sin(pr) * dx + math.cos(pr) * dy
                    if abs(plx) <= pp["hx"] + 60.0 and abs(ply) <= pp["hy"] + 60.0:
                        in_pool = True
                        break
                if in_pool:
                    reason = "a pole spot is in a pool"
                    break
                poles.append((wx, wy, gz))
            if reason is None:
                zs = [p[2] for p in poles]
                if max(zs) - min(zs) > 60.0:
                    reason = f"pole grounds range {min(zs):.0f}..{max(zs):.0f} cm is not one flat tray/deck"
            if reason is None:
                for (wx, wy, gz) in poles:
                    if not clear.is_clear(wx - 22.0, wx + 22.0, wy - 22.0, wy + 22.0,
                                          gz - 2.0, gz + POLE_H, margin=20.0):
                        reason = "a pole spot is not clear"
                        break
            tops = [(wx, wy, gz - 2.0 + POLE_H - 15.0) for (wx, wy, gz) in poles]
            wires = []
            if reason is None:
                for i in range(4):
                    a3, b3 = tops[i], tops[(i + 1) % 4]
                    span = math.hypot(b3[0] - a3[0], b3[1] - a3[1])
                    sag = min(35.0, span * 0.045)
                    wx0, wx1 = min(a3[0], b3[0]) - 4.0, max(a3[0], b3[0]) + 4.0
                    wy0, wy1 = min(a3[1], b3[1]) - 4.0, max(a3[1], b3[1]) + 4.0
                    wz0, wz1 = min(a3[2], b3[2]) - sag - 14.0, max(a3[2], b3[2]) + 6.0
                    if not clear.is_clear(wx0, wx1, wy0, wy1, wz0, wz1, margin=5.0):
                        reason = "a festoon wire span is not clear"
                        break
                    wires.append((a3, b3, sag, wx0, wx1, wy0, wy1, wz0, wz1))
            if reason is not None:
                if ci == 0:
                    first_reason = reason
                continue
            # all four poles and wires clear: build this bay
            for (wx, wy, gz) in poles:
                bt.add("festoon_pole", MESH["post"], MAT["black"],
                       xform(wx, wy, gz - 2.0, yaw=yaw, sx=1.3, sy=1.3, sz=POLE_H / 100.0))
                bt.add("festoon_base", MESH["disc"], MAT["black"],
                       xform(wx, wy, gz - 1.0, yaw=yaw, sx=0.42, sy=0.42, sz=1.0))
                clear.claim(wx - 22.0, wx + 22.0, wy - 22.0, wy + 22.0, gz - 2.0, gz + POLE_H)
                bump("festoon_poles")
            bay_bulbs = 0
            for (a3, b3, sag, wx0, wx1, wy0, wy1, wz0, wz1) in wires:
                pts = []
                for k in range(5):
                    t = k / 4.0
                    pts.append((a3[0] + (b3[0] - a3[0]) * t, a3[1] + (b3[1] - a3[1]) * t,
                                a3[2] + (b3[2] - a3[2]) * t - sag * math.sin(math.pi * t)))
                for k in range(4):
                    # festoon cable: ~1.2 cm diameter cord (0.12 x the 5 cm post radius), not a rope
                    seg_world(bt, "festoon_wire", MESH["post"], MAT["black"], pts[k], pts[k + 1], 0.12)
                    bump("festoon_wires")
                span = math.hypot(b3[0] - a3[0], b3[1] - a3[1])
                n_bulb = max(2, int(span / 95.0))
                for bi in range(n_bulb):
                    t = (bi + 0.5) / n_bulb
                    bt.add("festoon_bulb", MESH["bulb"], MAT["bulb"],
                           xform(a3[0] + (b3[0] - a3[0]) * t, a3[1] + (b3[1] - a3[1]) * t,
                                 a3[2] + (b3[2] - a3[2]) * t - sag * math.sin(math.pi * t) - 5.5,
                                 sx=0.85, sy=0.85, sz=0.85), shadow=False)
                    bay_bulbs += 1
                    bump("festoon_bulbs")
                clear.claim(wx0, wx1, wy0, wy1, wz0, wz1)
            gz_mid = median([p[2] for p in poles])
            add_light("festoon", bcx, bcy, gz_mid + 260.0, 45.0, 750.0)
            bump("festoon_bays")
            log(f"festoon bay centred {bcx:.0f},{bcy:.0f} yaw {yaw:.0f} (bin {bk}, candidate {ci}): "
                f"4 poles, 4 wires, {bay_bulbs} bulbs, 1 warm light, deck ground {gz_mid:.1f}")
            built = True
            break
        if not built:
            bump("bays_skipped")
            log(f"festoon bin {bk} (centroid {cx:.0f},{cy:.0f}, yaw {yaw:.0f}): no clear bay "
                f"in {len(shifts)} candidates (first: {first_reason})")


# ------------------------------------------------------------------ 4. palm uplights
def build_palm_uplights(bt, clear, palms, supports):
    for idx, p in enumerate(palms):
        ring = []
        for k in range(8):
            a = math.radians(k * 45.0)
            gz = ground_ok(clear, p["x"] + 300.0 * math.cos(a), p["y"] + 300.0 * math.sin(a))
            if gz is not None:
                ring.append(gz)
        if len(ring) < 3:
            log(f"palm {idx} ({p['prefix']} at {p['x']:.0f},{p['y']:.0f}): no deck ground around it, skipped")
            bump("palm_uplights_skipped")
            continue
        deck_z = median(ring)
        cands = []
        for radius in (115.0, 170.0):
            for k in range(8):
                a = math.radians(k * 45.0)
                wx, wy = p["x"] + radius * math.cos(a), p["y"] + radius * math.sin(a)
                gz = ground_ok(clear, wx, wy)
                if gz is None or not (deck_z - 15.0 <= gz <= deck_z + 25.0):
                    continue
                if not in_support(wx, wy, supports, expand=30.0):
                    continue
                if clear.is_clear(wx - 13.0, wx + 13.0, wy - 13.0, wy + 13.0,
                                  gz - 2.0, gz + 16.0, margin=10.0):
                    cands.append((wx, wy, gz, k * 45.0))
        picked = []
        for c in cands:
            if not picked:
                picked.append(c)
            elif len(picked) == 1 and abs((c[3] - picked[0][3] + 180.0) % 360.0 - 180.0) >= 90.0:
                picked.append(c)
                break
        if not picked:
            log(f"palm {idx} ({p['prefix']} at {p['x']:.0f},{p['y']:.0f}): no clear uplight spot around it, skipped")
            bump("palm_uplights_skipped")
            continue
        for (wx, wy, gz, _ang) in picked:
            bt.add("uplight_body", MESH["post"], MAT["black"],
                   xform(wx, wy, gz - 1.0, sx=2.0, sy=2.0, sz=0.12))
            bt.add("uplight_lens", MESH["disc"], MAT["lens"],
                   xform(wx, wy, gz + 10.4, sx=0.2, sy=0.2, sz=0.5), shadow=False)   # bottom buried 0.6 cm in the can top (can top gz+11)
            clear.claim(wx - 13.0, wx + 13.0, wy - 13.0, wy + 13.0, gz - 2.0, gz + 16.0)
            bump("palm_uplights")
        add_light("palm_uplight", picked[0][0], picked[0][1], picked[0][2] + 20.0, 10.0, 420.0)
        log(f"palm {idx} ({p['prefix']} at {p['x']:.0f},{p['y']:.0f}): {len(picked)} uplight can(s) on deck {deck_z:.1f}, 1 warm light")


# ------------------------------------------------------------------ 5. corner lanterns on tray/deck slabs
def build_corner_lanterns(bt, clear, supports, existing_lanterns_xy):
    placed_xy = []
    for s in supports:
        pts = []
        for (lx, ly) in ((0.0, 0.0),
                         (s["hx"] - 60.0, s["hy"] - 60.0), (-(s["hx"] - 60.0), s["hy"] - 60.0),
                         (s["hx"] - 60.0, -(s["hy"] - 60.0)), (-(s["hx"] - 60.0), -(s["hy"] - 60.0)),
                         (0.0, s["hy"] - 60.0), (0.0, -(s["hy"] - 60.0))):
            r = math.radians(s["yaw"])
            pts.append((s["x"] + math.cos(r) * lx - math.sin(r) * ly,
                        s["y"] + math.sin(r) * lx + math.cos(r) * ly))
        grounds = [ground_ok(clear, x, y) for (x, y) in pts]
        ok_z = [z for z in grounds if z is not None]
        if len(ok_z) < 4:
            bump("lantern_supports_skipped")
            continue
        deck_z = median(ok_z)
        for (wx, wy) in pts[1:5]:
            gz = ground_ok(clear, wx, wy)
            if gz is None or not (deck_z - 15.0 <= gz <= deck_z + 25.0):
                bump("lanterns_skipped_ground")
                continue
            if any(math.hypot(wx - ex, wy - ey) < 150.0 for (ex, ey) in existing_lanterns_xy + placed_xy):
                bump("lanterns_skipped_existing")
                continue
            if not clear.is_clear(wx - 16.0, wx + 16.0, wy - 16.0, wy + 16.0,
                                  gz - 1.0, gz + 52.0, margin=25.0):
                bump("lanterns_skipped_blocked")
                continue
            bt.add("lantern_base", MESH["disc"], MAT["black"],
                   xform(wx, wy, gz - 1.0, sx=0.3, sy=0.3, sz=1.0))
            bt.add("lantern_stem", MESH["post"], MAT["black"],
                   xform(wx, wy, gz + 5.0, sx=0.9, sy=0.9, sz=0.3))
            bt.add("lantern_globe", MESH["bulb"], MAT["bulb"],
                   xform(wx, wy, gz + 42.0, sx=2.2, sy=2.2, sz=2.2), shadow=False)
            bt.add("lantern_cap", MESH["disc"], MAT["black"],
                   xform(wx, wy, gz + 52.0, sx=0.22, sy=0.22, sz=0.6))
            clear.claim(wx - 16.0, wx + 16.0, wy - 16.0, wy + 16.0, gz - 1.0, gz + 56.0)
            placed_xy.append((wx, wy))
            bump("lanterns")
    log(f"corner lanterns: {CNT.get('lanterns', 0)} placed; skipped ground {CNT.get('lanterns_skipped_ground', 0)}, "
        f"existing lantern near {CNT.get('lanterns_skipped_existing', 0)}, blocked {CNT.get('lanterns_skipped_blocked', 0)}, "
        f"support slabs with too little traced ground {CNT.get('lantern_supports_skipped', 0)}")


# ------------------------------------------------------------------ lights
def spawn_lights():
    n = 0
    dropped = 0
    for (label, x, y, z, cd, radius, color) in LIGHTS:
        if n >= MAX_LIGHTS:
            dropped += 1
            continue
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
    log(f"lights: {n} shadowless point lights spawned ({dropped} over the {MAX_LIGHTS} cap dropped, "
        f"their emissive fixtures stay)")


# ------------------------------------------------------------------ run
def run():
    # verify the reused materials exist before touching anything, so a missing asset is logged
    # (and a fallback made) rather than failing halfway; old nl336x_ actors are then destroyed
    for path, what in ((BLACK_METAL, "black metal"),
                       (BULB_WARM, "warm bulb material"), (UPLIGHT_LENS, "uplight lens material")):
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            log(f"reused {what} missing: {path} (a fallback material will be made)")
    prior = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        ea.destroy_actor(a)
    log(f"destroyed {len(prior)} old nl336x_ actors (only nl336x_ actors are ever destroyed; nothing is hidden)")

    build_materials()
    build_meshes()

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    pieces = discover()
    if not pieces:
        log("no beach-club pieces found in the level (jobs 271/318-323 not run yet?): nothing built, ending cleanly")
        return
    bump("pieces_found", len(pieces))

    pools = dedupe([p for p in pieces if is_pool(p)])
    signs = dedupe([p for p in pieces if is_sign(p)])
    palms = dedupe([p for p in pieces if is_palm(p)])
    supports = [p for p in pieces
                if abs(p["pitch"]) <= 1.0 and abs(p["roll"]) <= 1.0
                and "pool" not in p["key"] and "water" not in p["key"]
                and not any(w in p["key"] for w in ("roof", "canopy", "umbrella", "pergola", "gazebo"))
                and min(p["hx"], p["hy"]) >= 125.0 and max(p["hx"], p["hy"]) >= 350.0]
    bump("pools_found", len(pools))
    bump("signs_found", len(signs))
    bump("palms_found", len(palms))
    bump("supports_found", len(supports))
    log(f"anchors for lighting: {len(pools)} pools, {len(signs)} sign panels, {len(palms)} palms, "
        f"{len(supports)} tray/deck slabs")

    bt = Batch()
    build_pool_leds(bt, clear, pools)
    build_sign_bars(bt, clear, signs)

    anchors = [p for p in pieces
               if not any(w in p["key"] for w in ("bulb", "bottle", "wire", "_led", "flame"))]
    festoon_bulbs = [(p["x"], p["y"]) for p in pieces
                     if p["key"] in ("festoon_bulb", "string_bulb", "pergola_bulb")]
    build_festoon_bays(bt, clear, anchors, festoon_bulbs, supports, pools)
    build_palm_uplights(bt, clear, palms, supports)

    existing_lanterns = [(p["x"], p["y"]) for p in pieces if p["key"] == "lantern_bulb"]
    build_corner_lanterns(bt, clear, supports, existing_lanterns)

    ka, ni = bt.flush()
    bump("instances", ni)
    bump("actors", ka)
    log(f"instanced {ni} pieces in {ka} ISM actors")
    spawn_lights()
    log(f"counts: {dict(sorted(CNT.items()))}")
    log("nothing hidden, nothing moved, nothing removed except nl336x_* actors from the previous run")


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
try:
    unreal.log("NL336X " + " | ".join(L))
except Exception:  # noqa: BLE001
    pass
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
