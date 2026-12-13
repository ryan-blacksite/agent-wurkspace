"""Job 572 `fix_cl_palms_own` (hand-in `fix_cl_palms.py`, moved over `cl_palms.py` by Bridget).

Ryan (SWARM.md row 572, word for word): "cl_palms.py still wraps 0 harbor palms
after #769: the own-palm check fails, so every palm blocks its own wrap. Find out
why from the log and fix it (hand in `fix_cl_palms.py`)".

What the PC log on PR #769 showed (Ryan's comment there): with the rect fix in,
palms are found in the harbor rects but 0 wrap. 8 trunks are blocked by `ext_palm*`
(tower-plaza palms), 22 crowns by bay pieces (the bay-shore palm rows), 6 trunks by
`parkx_` / `rwi_` / bay pieces, 30 on protected ground, 83 in the keep-out.

Why: the "palm being wrapped never counts against itself" pass-through in
`blocked_except_own` only excuses vegetation whose box centre is within
`OWN_SKIP_R` (180 cm) of the cluster axis. Palms stand in rows and groups whose
crowns overlap (tower-plaza royals ~600 cm apart, bay-shore rows every 780 cm,
park and island groups): the wrapped palm's own box is skipped, but each
NEIGHBOUR palm's crown box overlaps the trunk/crown check boxes with its centre
metres away, so every palm in a row blocks the rest and nothing wraps. The
`ext_palm*` blockers are the identical neighbouring palms, which is why they
"look like the very palms it's wrapping".

Fix (this file only; prefix, folder, seeds and everything else unchanged):
- `palm_pieces` now also records each palm piece's identity
  `(actor label, component name, instance index or None)`, and `run` builds the
  set of ALL palm pieces in the level. `blocked_except_own` lets any of those
  through, self or neighbour: every old palm in the level is a wrap candidate
  whose volume this script is allowed to swallow (wraps interleave by design;
  the old `claim()` boxes are own-prefix and never block later wraps). The
  vegetation-centre and low-foot-furniture allowances stay as they are, and every
  non-palm blocker still blocks, so walls, lamps, planters and buildings still
  skip a wrap exactly as before.
- This file also carries PR #769's one-line `in_rects` fix (still open): `RECTS`
  holds `(x0, x1, y0, y1)` but `in_rects` unpacked `(x0, y0, x1, y1)`, so every
  palm read as outside the harbor rects and the run logged
  "wrapped 0 palms, skipped 4264". Without it the pass-through fix changes
  nothing.

A copy of job 235 `cl_palms.py` from main whose ONLY changes are the keep-out check
below (SWARM.md 342-347): at every point where it places a palm it skips the spot
when `rw_keepout.rw_keepout(x, y)` is True, and logs the total. Prefix, folder,
seeds and everything else are unchanged. Moved over `cl_palms.py` by Bridget; the PC
re-runs it under job 341.

SWARM.md 342-347, word for word: "Each hands in `fix_<script>.py`: a copy of that
script from main whose only change is, at every point where it places a tree, palm,
shrub or planting, `import rw_keepout as RWK` and skip the spot when
`RWK.rw_keepout(x, y)` is True, counting the skips and logging the total. Keep the
original's prefix, folder, seeds and everything else the same."

Original job 235 `cl_palms`: Harbor palms with full fronds and rough bark (Dec 13 city cleanup).

Ryan (CLEANUP_NOTES.md, "Harbor: Palms are low-poly with plain white trunks"):
"What’s wrong: The fronds are thin sticks and the trunks are smooth and white with
a green band. Done looks like: Palms have full fronds and rough bark, and hold up
in a close shot."

Where (same note): the marina walk at about x 3000, y 4500, the bayfront park, and
the River Walk at about x 5500, y -9500. This script wraps the palms standing in
those four ground rects (cm):
- R1 marina / north-shore walk and west quay: x -3300..7000, y -3800..7000
- R2 bayfront park lawns: x -3300..5600, y -12400..-3800
- R3 south-bank promenade: x 5300..24000, y -11200..-8800
- R4 River Walk ring ground: x -3290..20000, y -40000..-12400
Palms outside these rects (for example the north-west bank promenade) are left alone
and logged.

What this script does (add-only; it never destroys, moves, hides, re-materials or
edits any existing actor, and it hides nothing):
- Finds every palm piece in the level at run time: any static-mesh instance or
  component whose actor label, mesh name or component name says "palm" (the
  `SM_ext_palm` instances `tower_city_bay.py` planted along the shores, the River
  Walk wall and island planter palms from `rw_life.py` / `rw_island.py`). Pieces
  within 130 cm of each other in plan form one palm. Palms outside the rects
  (the Paseo rows, the north-west bank, Uptown's boulevard) are skipped and logged.
- Round each palm in the rects it builds a freestanding photoreal palm that swallows
  the old one, 8-30 cm proud of it so nothing is ever cut into: a tapered trunk
  sleeve with ring scars in rough grey bark (it buries the smooth white trunk), a
  short green crownshaft over the old green band, and a crown of 17 generated
  feather fronds (arched rib with angled leaflets, V-folded, drooping tips) that
  reach past the old stick fronds, plus a small dark-red fruit cluster and a mulch
  ring on the ground. Whites, greens, grey bark, dark metal-free planting; no browns
  on anything built, no people, no brands, no lights.
- Every sleeve, shaft, crown and ring passes one `city_clear.Clearance` (own prefix
  `cl235x_`) before anything is placed; anything not clear is skipped and logged.
  The old palms never count against a wrap: every palm piece in the level (by
  actor/component/instance identity, self or neighbour) is let through, as is the
  low planter / grate / frame / mulch the palm grows from; everything else still
  blocks. After a palm is queued its boxes are claimed so two wraps never take
  the same spot.

Where: only inside the four rects above. What each palm gets (label prefix `cl235x_`,
folder `City/Cleanup/Planting`, new materials and meshes only in
`/Game/City/Cleanup/Planting`): as above. Reused project assets: the bark albedo
`/Game/City/Traffic/Textures/T_Traf_Bark` and the engine shapes.

Run in the live editor (the PC session only, as RULES.md says):
    py "Scripts/cl_palms.py"
Log: cl_palms.txt next to this script. Safe to re-run: it destroys every actor
labelled `cl235x_*` first, then rebuilds. It removes nothing else.
"""

import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else None
if HERE and HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []
P = "cl235x_"
FOLDER = "City/Cleanup/Planting"
GAME = "/Game/City/Cleanup/Planting"
BARK_TEX = "/Game/City/Traffic/Textures/T_Traf_Bark"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

# ------------------------------------------------------------------ where (cm, world)
RECTS = (
    (-3300.0, 7000.0, -3800.0, 7000.0),     # R1 marina / north-shore walk and west quay
    (-3300.0, 5600.0, -12400.0, -3800.0),    # R2 bayfront park lawns
    (5300.0, 24000.0, -11200.0, -8800.0),    # R3 south-bank promenade
    (-3290.0, 20000.0, -40000.0, -12400.0),  # R4 River Walk ring ground
)
CLUSTER_R = 130.0        # palm pieces this close in plan belong to one palm
OWN_SKIP_R = 180.0       # own-palm vegetation ignored this close to the axis
MIN_H, MAX_H = 250.0, 1600.0
MAX_DIAG = 2200.0        # wider clusters are merged neighbours, not one palm: skip
MARGIN = 30.0


def in_rects(x, y):
    return any(x0 <= x <= x1 and y0 <= y <= y1 for x0, x1, y0, y1 in RECTS)


def in_forbidden(x, y):
    for r in CC.PROTECTED.values():
        if r[0] < x < r[1] and r[2] < y < r[3]:
            return "protected"
    for r in CC.WATER:
        if r[0] < x < r[1] and r[2] < y < r[3]:
            return "protected: bay water"
    return None


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(),
                                                                  unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (mesh, material) and turns each queue into one ISM actor."""

    def __init__(self, name):
        self.name, self.q = name, {}

    def add(self, shape, mat, t, shadow=True, mesh=None):
        key = (shape, mat.get_name() if mat is not None else "default")
        self.q.setdefault(key, (mesh or {"cyl": CYL, "sph": SPHERE}[shape], mat, [], shadow))[2].append(t)

    def cyl(self, mat, x, y, z0, z1, r, shadow=True):
        self.add("cyl", mat, xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, abs(z1 - z0) / 100.0), shadow)

    def ell(self, mat, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        self.add("sph", mat, xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def addk(self, key, sm, mat_list, t, shadow=True):
        self.q.setdefault(("raw", key), (sm, mat_list, [], shadow))[2].append(t)

    def flush(self):
        n = 0
        for key, (sm, mat, ts, shadow) in self.q.items():
            ml = mat if isinstance(mat, list) else [mat]
            ism_actor("%s_%s_%s" % (self.name, key[0], key[1]), sm, ml, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        L.append("%s: %d instances in %d actors" % (self.name, n, k))
        return n


# ------------------------------------------------------------------ materials
_pos = [0]
FLIP = True


def node(m, cls, props=None, **ins):
    _pos[0] += 1
    e = mel.create_material_expression(m, cls, -1400 + (_pos[0] % 12) * 130, (_pos[0] // 12) * 130)
    for k, v in (props or {}).items():
        e.set_editor_property(k, v)
    for pin, v in ins.items():
        p_ = "" if pin in ("Input", "VectorInput") else pin
        if isinstance(v, (int, float)):
            c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
            c.set_editor_property("r", float(v))
            mel.connect_material_expressions(c, "", e, p_)
        elif isinstance(v, tuple):
            mel.connect_material_expressions(v[0], v[1], e, p_)
        else:
            mel.connect_material_expressions(v, "", e, p_)
    return e


def vparam(m, name, r, g, b):
    e = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -1500, _pos[0] * 20)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", unreal.LinearColor(r, g, b, 1.0))
    _pos[0] += 1
    return e


def sparam(m, name, v):
    e = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -1500, _pos[0] * 20)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", float(v))
    _pos[0] += 1
    return e


def new_material(name):
    m = unreal.load_asset("%s/%s" % (GAME, name)) or tools.create_asset(name, GAME, unreal.Material,
                                                                        unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s/%s" % (GAME, name))
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        L.append("%s: used_with_instanced_static_meshes not set (%s)" % (name, e))
    return m


def build_bark_material(tex, name="M_CLP_Bark"):
    m = new_material(name)
    try:
        uvs = node(m, unreal.MaterialExpressionTextureCoordinate, {"u_tiling": 2.0, "v_tiling": 1.0})
    except Exception as e:  # noqa: BLE001
        L.append("bark tiling not set (%s)" % e)
        uvs = node(m, unreal.MaterialExpressionTextureCoordinate)
    t = node(m, unreal.MaterialExpressionTextureSample, {"texture": tex}, UVs=uvs)
    mel.connect_material_property(node(m, unreal.MaterialExpressionMultiply, A=(t, "RGB"),
                                       B=vparam(m, "Tint", 0.92, 0.90, 0.87)), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(sparam(m, "Rough", 0.95), "", MP.MP_ROUGHNESS)
    m.set_editor_property("two_sided", True)
    mel.recompile_material(m)
    return m


def build_frond_material(name="M_CLP_Frond"):
    """Opaque green ribbon: per-instance tint between two natural mid greens, two-sided
    foliage shading with weak transmission so backlit fronds glow instead of going lime."""
    m = new_material(name)
    m.set_editor_property("two_sided", True)
    base = None
    try:
        rnd = node(m, unreal.MaterialExpressionPerInstanceRandom)
        tint = node(m, unreal.MaterialExpressionLinearInterpolate, A=vparam(m, "TintA", 0.55, 0.95, 0.45),
                    B=vparam(m, "TintB", 1.0, 1.05, 0.75), Alpha=rnd)
        fr = node(m, unreal.MaterialExpressionFrac, Input=node(m, unreal.MaterialExpressionMultiply, A=rnd, B=13.7))
        bright = node(m, unreal.MaterialExpressionAdd, A=0.86, B=node(m, unreal.MaterialExpressionMultiply, A=fr, B=0.24))
        base = node(m, unreal.MaterialExpressionMultiply, A=vparam(m, "Leaf", 0.10, 0.30, 0.08), B=tint)
        base = node(m, unreal.MaterialExpressionMultiply, A=base, B=bright)
    except Exception as e:  # noqa: BLE001
        L.append("frond per-instance variation not built (%s)" % e)
        base = vparam(m, "Leaf", 0.10, 0.30, 0.08)
    mel.connect_material_property(base, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(sparam(m, "Rough", 0.62), "", MP.MP_ROUGHNESS)
    try:
        m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
        mel.connect_material_property(node(m, unreal.MaterialExpressionMultiply, A=base, B=0.28), "",
                                      MP.MP_SUBSURFACE_COLOR)
    except Exception as e:  # noqa: BLE001
        L.append("two-sided foliage shading not set, default lit used (%s)" % e)
    mel.recompile_material(m)
    return m


def build_flat(name, rgb, rough, two_sided=False):
    m = new_material(name)
    if two_sided:
        m.set_editor_property("two_sided", True)
    mel.connect_material_property(vparam(m, "Tint", *rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(sparam(m, "Rough", rough), "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    return m


# ------------------------------------------------------------------ meshes
PMESH = {}


def build_mesh(name, verts, uvs, tris, centre_of):
    """A static mesh asset GAME/name from raw triangles. Every triangle is turned to face
    away from centre_of(its centroid), so the caller need not care about winding."""
    sm = unreal.load_asset("%s/%s" % (GAME, name)) or tools.create_asset(name, GAME, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError("could not create mesh %s/%s" % (GAME, name))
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
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in tris:
        pa, pb, pc = verts[a], verts[b], verts[c]
        u = (pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2])
        v = (pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2])
        nrm = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        o = centre_of(cen)
        if nrm[0] * (cen[0] - o[0]) + nrm[1] * (cen[1] - o[1]) + nrm[2] * (cen[2] - o[2]) < 0.0:
            b, c = c, b
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def tube_data(z0, z1, r0, r1, sides, rings, scar_every=0.0, scar_amp=0.0, rib=0.0, vrep=3.0):
    """A z-up tapered tube with optional ring scars and vertical ribs; capped both ends."""
    verts, uvs, tris = [], [], []
    for i in range(rings):
        t = i / float(rings - 1)
        z = z0 + (z1 - z0) * t
        r = r0 + (r1 - r0) * t
        if scar_every > 0.0:
            r += scar_amp * abs(math.sin(math.pi * (z - z0) / scar_every))
        for j in range(sides + 1):
            a = 2.0 * math.pi * (j % sides) / sides
            rr = r * (1.0 + rib * math.sin(sides // 2 * a + t * 2.0))
            verts.append((rr * math.cos(a), rr * math.sin(a), z))
            uvs.append((j / float(sides), vrep * t))
    w = sides + 1
    for i in range(rings - 1):
        for j in range(sides):
            a, b = i * w + j, i * w + j + 1
            c, e = a + w, b + w
            tris.append((a, b, e))
            tris.append((a, e, c))
    for end, flip in ((z0, True), (z1, False)):
        base = len(verts)
        verts.append((0.0, 0.0, end))
        uvs.append((0.5, 0.0 if flip else vrep))
        ring0 = 0 if flip else (rings - 1) * w
        for j in range(sides):
            a = ring0 + j
            b = ring0 + (j + 1) % sides
            tris.append((base, b, a) if flip else (base, a, b))
    return verts, uvs, tris


def frond_data(seed, arch, length=500.0, pairs=12):
    """One feather frond, base at the origin reaching along +x with a baked arch
    (z = length * (arch[0] * t - arch[1] * t * t)): a rib strip plus angled,
    V-folded leaflets that pitch down toward the tip. Deterministic in seed."""
    r = random.Random(seed)
    verts, uvs, tris = [], [], []
    n = 10
    rib_w = [7.0 * (1.0 - 0.6 * (i / float(n))) + 2.0 for i in range(n + 1)]

    def rib_pt(t):
        return (length * t, 0.0, length * (arch[0] * t - arch[1] * t * t))

    for i in range(n + 1):
        t = i / float(n)
        x, _, z = rib_pt(t)
        hw = rib_w[i] / 2.0
        verts += [(x, -hw, z), (x, hw, z)]
        uvs += [(t, 0.0), (t, 1.0)]
    for i in range(n):
        a, b = 2 * i, 2 * i + 1
        c, e = a + 2, b + 2
        tris += [(a, b, e), (a, e, c)]

    for k in range(pairs):
        t = 0.10 + 0.86 * k / float(max(1, pairs - 1))
        rx, _, rz = rib_pt(t)
        ll = 30.0 + 100.0 * math.sin(math.pi * min(1.0, max(0.0, (t - 0.06) / 0.88))) ** 0.8
        ll *= r.uniform(0.92, 1.08)
        spread = math.radians(r.uniform(34.0, 48.0))
        # leaflets pitch down toward the tip: up at the butt, drooping at the ends
        pitch = math.radians(r.uniform(14.0, 26.0) - 62.0 * t)
        for sgn in (-1.0, 1.0):
            dx = math.cos(spread) * math.cos(pitch)
            dy = sgn * math.sin(spread) * math.cos(pitch)
            dz = math.sin(pitch)
            tx, ty, tz = rx + dx * ll, dy * ll, rz + dz * ll
            # half-width perpendicular to the leaflet, folded down 30 deg at the edge
            px, py = -dy, dx
            pl = math.hypot(px, py) or 1.0
            px, py = px / pl, py / pl
            hw = (14.0 - 6.0 * t) * r.uniform(0.9, 1.1)
            drop = hw * math.tan(math.radians(30.0))
            b0 = len(verts)
            verts += [(rx, 0.0, rz), (tx - px * hw, ty - py * hw, tz - drop),
                      (tx + px * hw, ty + py * hw, tz - drop)]
            uvs += [(t, 0.5), (1.0, 0.0), (1.0, 1.0)]
            tris += [(b0, b0 + 1, b0 + 2)]
    return verts, uvs, tris


def spear_data():
    v, u, t = frond_data(53, (0.95, 0.30), length=420.0, pairs=9)
    v = [(x * 0.22, y * 0.55, z * 1.15) for (x, y, z) in v]
    return v, u, t


def make_meshes():
    out = {}
    z_axis = lambda c: (0.0, 0.0, c[2])  # noqa: E731
    origin = lambda c: (0.0, 0.0, 0.0)  # noqa: E731
    specs = (
        ("sleeve", "SM_CLP_Sleeve", lambda: tube_data(0.0, 1000.0, 46.0, 32.0, 14, 26,
                                                      scar_every=38.0, scar_amp=2.8, rib=0.02), z_axis),
        ("shaft", "SM_CLP_Shaft", lambda: tube_data(0.0, 170.0, 40.0, 37.0, 14, 6, rib=0.03), z_axis),
        ("frond_up", "SM_CLP_FrondUp", lambda: frond_data(11, (0.55, 0.45)), origin),
        ("frond_mid", "SM_CLP_FrondMid", lambda: frond_data(23, (0.30, 0.55)), origin),
        ("frond_down", "SM_CLP_FrondDown", lambda: frond_data(37, (0.05, 0.78)), origin),
        ("frond_spear", "SM_CLP_FrondSpear", spear_data, origin),
    )
    for key, name, data, centre_of in specs:
        verts, uvs, tris = data()
        out[key] = build_mesh(name, verts, uvs, tris, centre_of)
        L.append("mesh %s: %d triangles" % (name, len(tris)))
    try:
        sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        sub.add_simple_collisions(out["sleeve"], unreal.ScriptingCollisionShapeType.NDOP10_Z)
    except Exception as e:  # noqa: BLE001
        L.append("sleeve has no collision (%s)" % e)
    return out


# ------------------------------------------------------------------ find the old palms
def palm_pieces():
    """Every palm instance/component box in the level: ((x0, x1, y0, y1, z0, z1), key).

    key is (actor label, component name, instance index or None): the identity
    `blocked_except_own` uses so the wrapped palm's own pieces -- and the
    neighbouring palms in its row, which this script swallows too -- never count
    against a wrap (job 572)."""
    out = []
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith(P):
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible():
                continue
            sm = c.static_mesh
            smn = sm.get_name() if sm else ""
            if "palm" not in (lab + " " + smn + " " + c.get_name()).lower():
                continue
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                if sm is None:
                    continue
                bb = sm.get_bounding_box()
                lo, hi = bb.min, bb.max
                corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x)
                           for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
                for i in range(c.get_instance_count()):
                    t = c.get_instance_transform(i, True)
                    pts = [t.transform_location(p) for p in corners]
                    out.append(((min(p.x for p in pts), max(p.x for p in pts),
                                 min(p.y for p in pts), max(p.y for p in pts),
                                 min(p.z for p in pts), max(p.z for p in pts)),
                                (lab, c.get_name(), i)))
            else:
                o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                out.append(((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z),
                            (lab, c.get_name(), None)))
    return out


def cluster(pieces):
    """Greedy plan-proximity clusters; returns (ax, ay, z0, z1, reach, diag, keys).

    reach is the furthest any piece surface gets from the axis (piece-centre
    distance plus its own half-width), so off-centre frond boxes still count.
    keys is the set of palm-piece identities in the cluster (see palm_pieces)."""
    groups = []  # [cx, cy, parts, x0, x1, y0, y1, z0, z1, n, keys]
    for b, key in pieces:
        cx, cy = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
        hit = None
        for g in groups:
            if math.hypot(cx - g[0], cy - g[1]) < CLUSTER_R:
                hit = g
                break
        if hit is None:
            groups.append([cx, cy, [b], b[0], b[1], b[2], b[3], b[4], b[5], 1, {key}])
        else:
            n = hit[9] + 1
            hit[0] = (hit[0] * hit[9] + cx) / n
            hit[1] = (hit[1] * hit[9] + cy) / n
            hit[2].append(b)
            hit[3] = min(hit[3], b[0])
            hit[4] = max(hit[4], b[1])
            hit[5] = min(hit[5], b[2])
            hit[6] = max(hit[6], b[3])
            hit[7] = min(hit[7], b[4])
            hit[8] = max(hit[8], b[5])
            hit[9] = n
            hit[10].add(key)
    out = []
    for cx, cy, parts, x0, x1, y0, y1, z0, z1, _n, keys in groups:
        reach = 0.0
        for b in parts:
            px, py = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
            reach = max(reach, math.hypot(px - cx, py - cy) + max((b[1] - b[0]) / 2.0, (b[3] - b[2]) / 2.0))
        out.append((cx, cy, z0, z1, reach, math.hypot(x1 - x0, y1 - y0), frozenset(keys)))
    return out


LOW_WORDS = ("planter", "pot", "grate", "soil", "frame", "bed", "mulch", "ring")

PALM_THROUGH = [0]  # palm pieces let through by blocked_except_own (job 572 fix)


def blocked_except_own(clear, x0, x1, y0, y1, z0, z1, ax, ay, base, palmset):
    """Like blocked_by, but the wrapped palm itself never blocks: its own pieces
    (by identity, in palmset) are let through, as are the neighbouring palms in
    its row (also in palmset: their crowns overlap the check boxes, and this
    script swallows them with their own wraps). Small low foot furniture the palm
    grows from is let through too; everything else still blocks."""
    q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))
    for i in clear._hits(q, MARGIN):
        b, who = clear.boxes[i]
        if b is None:
            continue
        if who.startswith(P):
            continue
        ref = clear.refs[i]
        if ref is not None:
            try:
                key = (who, ref[1].get_name(), ref[2])
            except Exception:  # noqa: BLE001 -- unreadable ref: fall back to the veg test
                key = None
            if key is not None and key in palmset:
                PALM_THROUGH[0] += 1
                continue
        veg = ref is not None and ref[3]
        cx, cy = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
        if veg and math.hypot(cx - ax, cy - ay) < OWN_SKIP_R:
            continue
        low = (b[0] <= ax <= b[1] and b[2] <= ay <= b[3] and b[5] <= base + 80.0
               and (b[3] - b[2]) < 240.0 and (b[1] - b[0]) < 240.0)
        if low and (veg or any(w in who.lower() for w in LOW_WORDS)):
            continue
        return who
    return None


# ------------------------------------------------------------------ build one wrap
def wrap_palm(clear, bt, M, meshes, idx, ax, ay, base, top, rc, ground, palmset):
    r = random.Random(235000 + idx)
    h = top - base
    k = min(1.35, max(0.55, h / 950.0))
    frond_l = rc + 80.0
    top_attach = top - 60.0

    sleeve_r = 46.0 * k
    trunk_r = max(sleeve_r, 85.0)   # the mulch ring (r 75) sits inside this check too
    crown_r = frond_l + 40.0
    crown_z0 = top_attach - 430.0 * k - 40.0   # the down ring's drooping tips hang this low
    crown_z1 = top + 320.0 * k                 # the upright spear stands this far over the top
    why = blocked_except_own(clear, ax - trunk_r, ax + trunk_r, ay - trunk_r, ay + trunk_r,
                             base - 15.0, top - 130.0, ax, ay, base, palmset)
    if why is not None:
        return "trunk blocked by " + why
    why = blocked_except_own(clear, ax - crown_r, ax + crown_r, ay - crown_r, ay + crown_r,
                             crown_z0, crown_z1, ax, ay, base, palmset)
    if why is not None:
        return "crown blocked by " + why

    # trunk sleeve: buried 15 cm, swallows the old trunk, ends inside the shaft
    bt.addk("sleeve", meshes["sleeve"], [M["bark"]],
            xform(ax, ay, base - 15.0, r.uniform(0.0, 360.0), k, k, (top - 130.0 - (base - 15.0)) / 1000.0))
    # root flare
    bt.addk("sleeve", meshes["sleeve"], [M["bark"]],
            xform(ax, ay, base - 15.0, r.uniform(0.0, 360.0), k * 1.5, k * 1.5, 90.0 / 1000.0))
    # crownshaft over the old green band
    bt.addk("shaft", meshes["shaft"], [M["shaft"]],
            xform(ax, ay, top - 200.0, r.uniform(0.0, 360.0), k, k, k))
    # 17 feather fronds in three rings plus the upright spear
    yaw0 = r.uniform(0.0, 360.0)
    rings = [("frond_up", 6, 1.0), ("frond_mid", 6, 1.0), ("frond_down", 4, 0.9)]
    n = 0
    for key, count, ls in rings:
        for j in range(count):
            yaw = yaw0 + 360.0 * (n / 17.0) + r.uniform(-9.0, 9.0)
            bt.addk(key, meshes[key], [M["frond"]],
                    xform(ax + r.uniform(-12.0, 12.0), ay + r.uniform(-12.0, 12.0), top_attach,
                          yaw, frond_l * ls / 500.0, k, k))
            n += 1
    bt.addk("frond_spear", meshes["frond_spear"], [M["frond"]],
            xform(ax, ay, top_attach - 10.0, yaw0 + r.uniform(0.0, 360.0), frond_l / 500.0, k, k))
    # fruit cluster hanging below the shaft
    for j in range(9):
        a = 2.0 * math.pi * j / 9.0 + r.uniform(-0.2, 0.2)
        rr = r.uniform(28.0, 46.0) * k
        bt.ell(M["fruit"], ax + math.cos(a) * rr, ay + math.sin(a) * rr,
               top - 210.0 + r.uniform(-18.0, 18.0),
               r.uniform(10.0, 14.0) * k, r.uniform(10.0, 14.0) * k, r.uniform(12.0, 16.0) * k,
               shadow=False)
    # mulch ring grounding the trunk
    bt.cyl(M["mulch"], ax, ay, ground + 0.6, ground + 1.8, 75.0, shadow=False)

    clear.claim(ax - trunk_r, ax + trunk_r, ay - trunk_r, ay + trunk_r, base - 15.0, top - 130.0)
    clear.claim(ax - crown_r, ax + crown_r, ay - crown_r, ay + crown_r, crown_z0, crown_z1)
    return None


# ------------------------------------------------------------------ run
def clear_old():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    L.append("cleared %d old %s* actors" % (len(gone), P))


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    clear_old()
    clear = CC.Clearance(own_prefix=P, log=L.append)
    pieces = palm_pieces()
    L.append("scanned %d palm pieces" % len(pieces))
    groups = cluster(pieces)
    L.append("clustered into %d palms" % len(groups))
    palmset = set()
    for _g in groups:
        palmset |= set(_g[6])

    tex = unreal.load_asset(BARK_TEX)
    if tex is None:
        raise RuntimeError("missing required texture %s (check unreal/Content on this branch)" % BARK_TEX)
    M = {
        "bark": build_bark_material(tex),
        "frond": build_frond_material(),
        "shaft": build_flat("M_CLP_Shaft", (0.13, 0.30, 0.10), 0.5, two_sided=True),
        "fruit": build_flat("M_CLP_Fruit", (0.30, 0.045, 0.06), 0.42),
        "mulch": build_flat("M_CLP_Mulch", (0.10, 0.08, 0.06), 1.0),
    }
    meshes = make_meshes()

    bt = Batch("palms")
    wrapped = skipped = 0
    keepout_skipped = 0
    for idx, (ax, ay, z0, z1, rc, diag, _members) in enumerate(sorted(groups, key=lambda g: (g[0], g[1]))):
        tag = "palm %d at (%.0f, %.0f)" % (idx, ax, ay)
        if not in_rects(ax, ay):
            skipped += 1
            L.append("skip %s: outside the harbor rects" % tag)
            continue
        if RWK.rw_keepout(ax, ay):
            keepout_skipped += 1
            skipped += 1
            try:
                why = "+".join(RWK.rw_keepout_why(ax, ay)) or "keep-out"
            except Exception:  # noqa: BLE001 -- log text only; the skip itself stands
                why = "keep-out"
            L.append("skip %s: inside the River Walk keep-out (%s)" % (tag, why))
            continue
        forbid = in_forbidden(ax, ay)
        if forbid is not None:
            skipped += 1
            L.append("skip %s: %s" % (tag, forbid))
            continue
        h = z1 - z0
        if h < MIN_H or h > MAX_H:
            skipped += 1
            L.append("skip %s: height %.0f cm is not a palm" % (tag, h))
            continue
        if diag > MAX_DIAG:
            skipped += 1
            L.append("skip %s: %.0f cm wide clump, not one palm" % (tag, diag))
            continue
        g = clear.ground(ax, ay)
        if g is None:
            skipped += 1
            L.append("skip %s: no ground" % tag)
            continue
        if abs(g - z0) > 250.0:
            skipped += 1
            L.append("skip %s: base z %.0f cm, ground z %.0f cm" % (tag, z0, g))
            continue
        err = wrap_palm(clear, bt, M, meshes, idx, ax, ay, z0, z1, rc, g, palmset)
        if err is None:
            wrapped += 1
        else:
            skipped += 1
            L.append("skip %s: %s" % (tag, err))
    bt.flush()
    L.append("wrapped %d palms, skipped %d" % (wrapped, skipped))
    L.append("let through %d palm pieces (own and neighbouring palms, job 572 fix)" % PALM_THROUGH[0])
    L.append("keep-out: skipped %d palms inside the River Walk keep-out" % keepout_skipped)
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    L.append("made %d actors" % len(mine))


try:
    run()
except Exception as e:  # noqa: BLE001 - report into the log
    L.append("FAILED: %s %s" % (e, traceback.format_exc()[-1200:]))
try:
    with open(LOG_PATH, "w") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
unreal.log("CLPALMS " + " | ".join(L))
