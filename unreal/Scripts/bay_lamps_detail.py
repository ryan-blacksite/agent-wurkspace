"""bay_lamps_detail: real street lamps for the bay city (Bridget runs this in the editor).

SWARM.md section 6, the whole request, word for word:
"Street lamps are a cylinder and a box: `bay_street_lamp_poles` and `bay_street_lamp_heads`
(65 each). Removes: those two actors, after reading their transforms (pole base and head
direction). Build: a modern street light at each: tapered dark grey pole on a small base
plate, a slim curved or angled arm, a flat LED head with a softly glowing underside
(emissive, no light actors), height as before (about 8 m). Instanced: one actor per part."

SWARM.md job 140 (`fix2_bay_lamps_detail`, base `swarm/fix_bay_lamps_detail`), word for
word: "(a) the old `bay_street_lamp_poles` / `_heads` are read but left in place, so old
and new lamps overlap: destroy those listed actors after reading their transforms.
(b) the waterfront pole check starts at -3802, below the seawall top (-3700), so every
quay lamp fails against its own wall: start the check above the support or leave the
quay walls out. (c) the 11 south-deck lamps (x 7000-22000, y -9250) sit inside
`city_clear.WATER`'s east rectangle: let those known deck spots through the water rule,
still checking real obstacles."

SWARM.md job 151 (`fix3_bay_lamps_detail`, base main), word for word: "the new
`SM_LampX_*` meshes are built with simple collision off, so the poles are
walk-through. Give the pole and base meshes simple collision the way
`city_furniture.py` does its upright posts; leave lens and trim visual-only."

What it builds and where: the same 65 modern street lights as the pass version of
`bay_lamps_detail.py`, at the same spots (read from the old `bay_street_lamp_poles` /
`bay_street_lamp_heads` instances when they are still there, else read back from the
existing `lampx_base` / `lampx_housing` instances), same heights, same head offsets and
yaws, same generated `SM_LampX_*` meshes and materials, in folder `Bay/LampsDetail`,
one instanced actor per part (`lampx_` prefix). No lamp is moved. The three fix2
changes: (a) the listed `bay_street_lamp_*` actors are destroyed after their transforms
are read (nothing else is ever destroyed); (b) each pole check starts above its support
(`clear.ground` + base-plate height, so the quay/seawall under a waterfront lamp never
blocks its own pole); (c) the known south-deck spots waive the bay-water rule but still
check every real obstacle. Safe to re-run: destroys every `lampx_*` actor first (the
removes are already gone on a re-run), then rebuilds. Every spot is checked with
`city_clear.Clearance` first; a blocked spot is skipped and logged.

Run in the live editor (no save step here: Bridget saves):
    py "Scripts/bay_lamps_detail.py"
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

P = "lampx_"
FOLDER = "Bay/LampsDetail"
ASSETS = "/Game/Bay/LampsDetail"
REMOVES = ("bay_street_lamp_poles", "bay_street_lamp_heads")
G = -3800.0            # plaza / street level (pole bases sit here, as the old poles did)
BASE_TOP = 16.0        # pole check starts this far above the traced support top (fix2 b)
SOUTH_DECK = (6500.0, 24000.0, -9900.0, -9000.0)  # dry south-bank deck inside WATER's east rect (fix2 c)
POLE_MAT = "/Game/Bay/M_Bay_LampPole"
FLIP = True            # triangle winding of the generated meshes (city_furniture's, PC-tested)

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []


# ------------------------------------------------------------------ transform helper (tower_city_bay.py Batch style)
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw), unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one part (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (mesh, material) and turns each queue into one ISM actor."""

    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat_list, t, shadow=True):
        self.q.setdefault(key, (sm, mat_list, [], shadow))[2].append(t)

    def flush(self):
        n = 0
        for key, (sm, mat_list, ts, shadow) in self.q.items():
            ism_actor(key, sm, mat_list, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n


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
        """Turn every triangle round if the closed surface's signed volume is negative."""
        vol = 0.0
        for a, b, c in self.t:
            pa, pb, pc = self.v[a], self.v[b], self.v[c]
            vol += (pa[0] * (pb[1] * pc[2] - pb[2] * pc[1]) - pa[1] * (pb[0] * pc[2] - pb[2] * pc[0])
                    + pa[2] * (pb[0] * pc[1] - pb[1] * pc[0]))
        if vol < 0.0:
            self.t = [(a, c, b) for a, b, c in self.t]
        return self


def _fix_each_face(p, centre):
    """Chamfer-box faces are built in mixed order: turn each triangle away from the box centre."""
    t2 = []
    for a, b, c in p.t:
        pa, pb, pc = p.v[a], p.v[b], p.v[c]
        n = _cross(_vsub(pb, pa), _vsub(pc, pa))
        m = ((pa[0] + pb[0] + pc[0]) / 3.0 - centre[0], (pa[1] + pb[1] + pc[1]) / 3.0 - centre[1],
             (pa[2] + pb[2] + pc[2]) / 3.0 - centre[2])
        t2.append((a, b, c) if n[0] * m[0] + n[1] * m[1] + n[2] * m[2] >= 0.0 else (a, c, b))
    p.t = t2
    return p


def cb_part(sx, sy, sz, e, cx=0.0, cy=0.0, cz=0.0):
    """A box sx x sy x sz centred on (cx, cy, cz), every edge chamfered by e: hard edges
    that catch a thin line of light instead of a razor-sharp engine cube edge."""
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


def lathe_part(rings, sides=20, cx=0.0, cy=0.0, cz=0.0):
    """A turned body round the z axis through (cx, cy): rings [(z, r)] bottom to top,
    flat caps at both ends."""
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
    for end, (z, _r) in ((0, rings[0]), (1, rings[-1])):
        c = len(p.v)
        p.v.append((cx, cy, cz + z))
        p.uv.append((0.0, 0.0))
        ring0 = 0 if end == 0 else (len(rings) - 1) * w
        for j in range(sides):
            a, b = ring0 + j, ring0 + j + 1
            p.t.append((c, b, a) if end == 0 else (c, a, b))
    return p.outward()


def tube_part(pts, r, sides=12):
    """A round tube of radius r along the polyline pts, capped at both ends. Frames are
    carried by parallel transport, so the tube never twists (city_furniture's recipe)."""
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
            d = nrm[0] * t[0] + nrm[1] * t[1] + nrm[2] * t[2]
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


def build_mesh(name, parts, collision=None):
    """The static mesh asset ASSETS/name from closed parts (city_furniture's recipe):
    one section, one material slot (a stand-in: components carry the real material).
    collision (city_crossings'/city_furniture's kinds): None (visual only: glass, trim,
    lit parts) or "upright" (a simple 10-sided k-DOP round the vertical axis, the way
    city_furniture builds its bollards, bins and posts). Old collision is removed
    first, so a re-run never stacks a second shape on the first."""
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
    sm.build_from_static_mesh_descriptions([d], False, False)
    for _ in range(max(sm.get_num_sections(0), 1) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    if collision:
        set_collision(sm, name, collision)
    return sm


def set_collision(sm, name, kind):
    """Simple collision for a generated mesh, as city_furniture does it (best effort,
    logged when the editor refuses it). "upright" is a 10-sided k-DOP round the
    vertical axis: right for the pole and base a player walks into."""
    try:
        sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        sub.remove_collisions(sm)          # a rerun would stack a second k-DOP on the first
        if kind == "upright":
            sub.add_simple_collisions(sm, unreal.ScriptingCollisionShapeType.NDOP10_Z)
    except Exception as e:  # noqa: BLE001
        L.append(f"note: {name}: simple collision not set ({e})")
    try:
        bs = sm.get_editor_property("body_setup")
        flag = unreal.CollisionTraceFlag.CTF_USE_DEFAULT
        if bs is not None:
            bs.set_editor_property("collision_trace_flag", flag)
    except Exception as e:  # noqa: BLE001
        L.append(f"note: {name}: collision trace flag not set ({e})")


def make_meshes():
    """Every lamp mesh, built once (SM_LampX_* in /Game/Bay/LampsDetail). Local units are
    centimetres; the pole is 800 tall by design and instances scale it to each lamp.
    Fix3 (job 151): the pole and its base assembly (base plate + studs, foot flare,
    tapered pole) get upright simple collision like city_furniture's posts, so the
    lamps block walking; the collar, cap, arm, housing, gasket, door and lens stay
    visual-only (overhead or trim a player never walks through)."""
    M = {}
    studs = [cb_part(90.0, 90.0, 16.0, 1.5, 0.0, 0.0, 8.0)]
    for sx in (-32.0, 32.0):
        for sy in (-32.0, 32.0):
            studs.append(lathe_part([(0.0, 3.4), (0.8, 3.4), (3.6, 2.4), (4.2, 1.6)], 12, sx, sy, 16.0))
    M["base"] = build_mesh("SM_LampX_Base", studs, "upright")
    M["foot"] = build_mesh("SM_LampX_Foot", [lathe_part(
        [(0.0, 15.5), (2.0, 14.8), (10.0, 13.0), (20.0, 12.0), (28.0, 11.6), (34.0, 11.2)], 20)], "upright")
    M["pole"] = build_mesh("SM_LampX_Pole", [lathe_part(
        [(0.0, 11.0), (200.0, 10.0), (400.0, 9.0), (600.0, 8.0), (800.0, 7.0)], 16)], "upright")
    M["collar"] = build_mesh("SM_LampX_Collar", [lathe_part(
        [(0.0, 8.2), (2.0, 8.8), (18.0, 8.8), (22.0, 8.2)], 16)])
    M["cap"] = build_mesh("SM_LampX_Cap", [lathe_part(
        [(0.0, 8.0), (2.0, 7.6), (4.5, 5.4), (6.2, 2.6), (6.8, 0.4)], 16)])
    M["arm"] = build_mesh("SM_LampX_Arm", [tube_part(
        [(0.0, 0.0, 0.0), (35.0, 0.0, 2.0), (70.0, 0.0, 6.0), (100.0, 0.0, 12.0)], 5.0, 12)])
    M["housing"] = build_mesh("SM_LampX_Housing", [
        cb_part(150.0, 46.0, 14.0, 1.2),
        cb_part(120.0, 3.5, 4.5, 0.8, 0.0, -14.0, 9.2),
        cb_part(120.0, 3.5, 4.5, 0.8, 0.0, 0.0, 9.2),
        cb_part(120.0, 3.5, 4.5, 0.8, 0.0, 14.0, 9.2),
        cb_part(10.0, 40.0, 12.0, 1.0, -72.0, 0.0, -1.0),
    ])
    M["gasket"] = build_mesh("SM_LampX_Gasket", [
        cb_part(134.0, 4.0, 2.5, 0.5, 0.0, -17.0, 0.0),
        cb_part(134.0, 4.0, 2.5, 0.5, 0.0, 17.0, 0.0),
        cb_part(4.0, 34.0, 2.5, 0.5, -65.0, 0.0, 0.0),
        cb_part(4.0, 34.0, 2.5, 0.5, 65.0, 0.0, 0.0),
    ])
    M["lens"] = build_mesh("SM_LampX_Lens", [cb_part(128.0, 34.0, 3.0, 0.5)])
    M["door"] = build_mesh("SM_LampX_Door", [
        cb_part(2.5, 16.0, 64.0, 0.6),
        cb_part(2.0, 5.0, 3.0, 0.4, 1.0, 5.0, 18.0),
    ])
    L.append("meshes: " + ", ".join(sorted(M)))
    return M


# ------------------------------------------------------------------ materials
def materials():
    pole = unreal.load_asset(POLE_MAT)
    if pole is None:
        raise RuntimeError(f"missing reused pole material {POLE_MAT}")
    lens = unreal.load_asset(f"{ASSETS}/M_LampX_Lens") or tools.create_asset(
        "M_LampX_Lens", ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(lens)
    c = mel.create_material_expression(lens, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(0.95, 0.90, 0.80, 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(lens, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", 0.35)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    e = mel.create_material_expression(lens, unreal.MaterialExpressionConstant3Vector, -400, 300)
    e.set_editor_property("constant", unreal.LinearColor(3.20, 2.75, 1.90, 1.0))
    mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(lens)
    gasket = unreal.load_asset(f"{ASSETS}/M_LampX_Gasket") or tools.create_asset(
        "M_LampX_Gasket", ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(gasket)
    g = mel.create_material_expression(gasket, unreal.MaterialExpressionConstant3Vector, -400, 0)
    g.set_editor_property("constant", unreal.LinearColor(0.012, 0.012, 0.014, 1.0))
    mel.connect_material_property(g, "", MP.MP_BASE_COLOR)
    gr = mel.create_material_expression(gasket, unreal.MaterialExpressionConstant, -400, 150)
    gr.set_editor_property("r", 0.9)
    mel.connect_material_property(gr, "", MP.MP_ROUGHNESS)
    mel.recompile_material(gasket)
    return pole, lens, gasket


# ------------------------------------------------------------------ reading the old lamps
def ism_of(actor):
    try:
        c = actor.get_component_by_class(unreal.InstancedStaticMeshComponent)
        if c is not None:
            return c
    except Exception:  # noqa: BLE001
        pass
    for c in actor.get_components_by_class(unreal.InstancedStaticMeshComponent):
        return c
    return None


def read_instances(label):
    """Instance transforms of one old actor, or None when the actor is gone. Each entry is
    (x, y, z, yaw, sx, sy, sz): translation, yaw and scale of the instance."""
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == label:
            comp = ism_of(a)
            if comp is None:
                raise RuntimeError(f"{label} has no InstancedStaticMeshComponent")
            out = []
            for i in range(comp.get_instance_count()):
                t = comp.get_instance_transform(i, True)
                out.append((t.translation.x, t.translation.y, t.translation.z,
                            t.rotation.rotator().yaw, t.scale3d.x, t.scale3d.y, t.scale3d.z))
            return out
    return None


def spots_from_removes(poles, heads):
    """Pole base + pole top (from the cylinder instance) and head centre + yaw (from the box)."""
    n = min(len(poles), len(heads))
    if len(poles) != len(heads):
        L.append(f"pole/head count mismatch: {len(poles)} poles, {len(heads)} heads; pairing first {n}")
    spots = []
    for i in range(n):
        bx, by, cz, _, _, _, ssz = poles[i]
        hx, hy, _, yaw, _, _, _ = heads[i]
        spots.append((bx, by, cz + ssz * 50.0, hx, hy, yaw))
    return spots


def spots_from_lampx():
    """Re-run fallback: the removes are already gone, so read the spots back from the
    lampx_base plates (pole base) and lampx_housing heads (head centre, yaw, top)."""
    plates = read_instances(P + "base")
    housings = read_instances(P + "housing")
    if not plates or not housings:
        return None
    n = min(len(plates), len(housings))
    if len(plates) != len(housings):
        L.append(f"lampx base/housing count mismatch: {len(plates)} bases, {len(housings)} housings; pairing first {n}")
    spots = []
    for i in range(n):
        bx, by = plates[i][0], plates[i][1]
        hx, hy, hz, yaw = housings[i][0], housings[i][1], housings[i][2], housings[i][3]
        spots.append((bx, by, hz - 13.0, hx, hy, yaw))
    return spots


# ------------------------------------------------------------------ building the new lamps
def build_lamp(bt, meshes, bx, by, top, hx, hy, yaw, pole, lens, gasket):
    plen = top + 25.0 - (G + 10.0)
    bt.add("base", meshes["base"], [pole], xform(bx, by, G - 2.0))
    bt.add("foot", meshes["foot"], [pole], xform(bx, by, G + 8.0))
    bt.add("pole", meshes["pole"], [pole],
           xform(bx, by, G + 10.0, 0.0, 1.0, 1.0, plen / 800.0))
    bt.add("collar", meshes["collar"], [pole], xform(bx, by, top - 82.0))
    bt.add("cap", meshes["cap"], [pole], xform(bx, by, top + 24.0))
    jx, jy, jz = bx, by, top - 70.0          # arm root, inside the collar
    mx, my, mz = hx, hy, top + 8.0           # arm tip, inside the head housing
    dx, dy, dz = mx - jx, my - jy, mz - jz
    d = math.hypot(dx, dy)
    ln = math.hypot(d, dz)
    ayaw = math.degrees(math.atan2(dy, dx)) if d > 0.01 else yaw
    pitch = math.degrees(math.atan2(dz, d)) if d > 0.01 else 0.0
    # Arm mesh runs from local x 0 to 100 (root at the origin), so the instance origin
    # sits at the collar root and the mesh spans the root-to-tip length ln, landing
    # inside the head housing (job 131 fix, kept).
    bt.add("arm", meshes["arm"], [pole],
           xform(jx, jy, jz, ayaw, ln / 100.0, 1.0, 1.0, pitch=pitch))
    bt.add("housing", meshes["housing"], [pole], xform(hx, hy, top + 13.0, yaw))
    bt.add("gasket", meshes["gasket"], [gasket], xform(hx, hy, top + 5.5, yaw))
    bt.add("lens", meshes["lens"], [lens], xform(hx, hy, top + 3.5, yaw), False)
    if d > 0.01:                             # access door faces away from the road
        dxa, dya = -dx / d, -dy / d
        dyaw = math.degrees(math.atan2(dya, dxa))
        bt.add("door", meshes["door"], [pole],
               xform(bx + dxa * 8.5, by + dya * 8.5, G + 120.0, dyaw))
    else:
        bt.add("door", meshes["door"], [pole], xform(bx + 8.5, by, G + 120.0, 0.0))


def blockers(clear, x0, x1, y0, y1, z0, z1, margin=20.0, waive_water=False):
    """Labels blocking the box, or None when it is clear. `waive_water` is only for the
    known dry south-deck spots inside `city_clear.WATER`'s east rectangle (fix2 c): the
    bay-water rule is waived there, but every real obstacle box is still checked. The
    old `bay_street_lamp_*` placeholders are gone by now (fix2 a: destroyed after their
    transforms were read), so they never appear here."""
    why = clear.blocked_by(x0, x1, y0, y1, z0, z1, margin=margin)
    if why is None:
        return None
    if waive_water and why == "protected: bay water":
        q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))
        hits = sorted({clear.boxes[i][1] for i in clear._hits(q, margin)
                       if clear.boxes[i][0] is not None})
        if not hits:
            L.append("deck spot: water rule waived, no obstacle boxes in the way")
            return None
        return ", ".join(hits)
    return why


def on_deck(bx, by):
    """True for the known dry south-bank deck spots (fix2 c)."""
    return SOUTH_DECK[0] <= bx <= SOUTH_DECK[1] and SOUTH_DECK[2] <= by <= SOUTH_DECK[3]


def run():
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    mine = [a for label, a in acts.items() if label.startswith(P)]

    poles = read_instances(REMOVES[0])
    heads = read_instances(REMOVES[1])
    if poles is not None and heads is not None:
        if not poles or not heads:
            raise RuntimeError(f"{REMOVES} have no instances left to read")
        spots = spots_from_removes(poles, heads)
        src = "removes"
    else:
        spots = spots_from_lampx() if mine else None
        if not spots:
            missing = [r for r in REMOVES if acts.get(r) is None]
            raise RuntimeError(f"missing removes {missing} and no {P}* actors to re-read; "
                               "first run needs bay_street_lamp_poles/heads")
        src = "lampx (re-run)"
    L.append(f"read {len(spots)} lamp spots from {src}")

    # Idempotent cleanup first. Fix2 (a): the listed bay_street_lamp_* placeholders are
    # destroyed here, AFTER their transforms were read above (nothing else is ever
    # destroyed: only lampx_* actors and the two listed REMOVES labels).
    for a in mine:
        eas.destroy_actor(a)
    L.append(f"destroyed {len(mine)} {P}* actors")
    for r in REMOVES:
        a = acts.get(r)
        if a is not None:
            eas.destroy_actor(a)
            L.append(f"removed {r} after reading its transforms (fix2 a)")
        else:
            L.append(f"{r} already gone")

    # The Clearance scan is built AFTER the cleanup, so a lamp is never rejected at
    # its own old pole/head spot.
    clear = CC.Clearance(own_prefix=P, log=L.append)
    L.append("arm anchored at the collar root; no lamp moved")

    pole, lens, gasket = materials()
    meshes = make_meshes()
    bt = Batch()
    made, skipped = 0, 0
    for i, (bx, by, top, hx, hy, yaw) in enumerate(spots):
        what = f"lamp {i} at ({bx:.0f}, {by:.0f})"
        deck = on_deck(bx, by)
        # Fix2 (b): start the pole check above the lamp's own support, so a
        # waterfront lamp never fails against the quay/seawall it stands on.
        gz = clear.ground(bx, by)
        if gz is None:
            L.append(f"skip {what}: no ground under the spot")
            skipped += 1
            continue
        z0 = gz + BASE_TOP
        why = blockers(clear, bx - 60.0, bx + 60.0, by - 60.0, by + 60.0, z0, top + 32.0,
                       waive_water=deck)
        if why is not None:
            L.append(f"skip {what}: blocked by {why}")
            skipped += 1
            continue
        why = blockers(clear, hx - 90.0, hx + 90.0, hy - 35.0, hy + 35.0, top, top + 28.0,
                       waive_water=deck)
        if why is not None:
            L.append(f"skip {what} head: blocked by {why}")
            skipped += 1
            continue
        build_lamp(bt, meshes, bx, by, top, hx, hy, yaw, pole, lens, gasket)
        clear.claim(bx - 60.0, bx + 60.0, by - 60.0, by + 60.0, z0, top + 32.0)
        made += 1
    k, n = bt.flush()
    L.append(f"made {k} actors, {n} instances for {made} lamps ({skipped} skipped, moved 0)")


try:
    run()
except Exception:  # noqa: BLE001
    L.append("FAILED: " + traceback.format_exc()[-2000:])
unreal.log("MCPBAYLAMPS " + " | ".join(L))
try:
    with open(os.path.splitext(__file__)[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
