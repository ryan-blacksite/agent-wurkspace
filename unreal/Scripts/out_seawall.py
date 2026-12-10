"""Seawall and riprap: stone and a real wall edge wherever the bay's water meets land (job out_seawall, label prefix wallx_,
folder Bay/SeawallDetail). Part of the outdoor quality pass (unreal/Jobs/SWARM.md, job 10).

Ryan (Dec 9): "there's still a lot of work to be done ... details are good in some places and absolute dog shit in other
places. All you gotta do is look around."

Run in the live editor (no save step here; Bridget saves):
    py "Scripts/out_seawall.py"
Log: out_seawall.txt next to this script.

Safe to re-run: it destroys every wallx_* actor first, then rebuilds. The old rock beach (bay_shore_rocks) is removed
(on a re-run it is already gone, which is fine); the far-shore aprons (bay_apron_*) are hidden, not deleted. Nothing else
is touched. Never saves.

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
- Riprap: generated angular stones (convex hulls of random planes, flat shaded, 6 shapes) as instanced actors, laid in a
  sloped band (two layers near the wall) down to the sea bed, with a dark core panel under them. One material: dry stone
  above the water, dark glossy wet stone below z -3740 (height driven, so it follows the real water line).
- Wall face: courses of dark ashlar blocks 3 cm proud of the wall (matches bay_wall_* grey), a dark wet band at the water.
- Coping: pale stone slabs, 40 cm wide, 22 cm tall, joints 1.5 cm (MI_Bay_StoneWhite as the bay_coping_* pieces).
- Railing (new edges only): black posts and three rails on the coping, along the water sides.
New materials in /Game/Bay/SeawallDetail: M_Wallx_Riprap, M_Wallx_Ashlar, M_Wallx_Rail. Stone meshes in the same folder.
"""
import math
import os
import random
import traceback

import unreal

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "wallx_"
FOLDER = "Bay/SeawallDetail"
GAME = "/Game/Bay/SeawallDetail"
LOG = os.path.splitext(__file__)[0] + ".txt"
CUBE = "/Engine/BasicShapes/Cube"
L = []
touched = []

WZ = -3750.0        # water surface
DECK = -3700.0      # boardwalk top
SLABZ = -3740.0     # far-shore slab top
SEABED = -3790.0
FLIP = True         # triangle winding of the generated meshes (same as tower_city_bay.py; check by looking at a stone)

WHITE_STONE = "/Game/Bay/MI_Bay_StoneWhite"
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


def stone_geometry(rng, slab=False):
    """A convex, angular quarry stone: the hull of 9-13 random planes (found by intersecting plane triples), squashed and
    stretched. Every face gets its own vertices, so the edges shade hard. Returns (verts, tris), about 100 cm long."""
    planes = []
    for ax in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        n = _norm((ax[0] + rng.uniform(-0.55, 0.55), ax[1] + rng.uniform(-0.55, 0.55), ax[2] + rng.uniform(-0.55, 0.55)))
        planes.append((n, rng.uniform(0.55, 0.95)))
    for _ in range(rng.randint(2, 6)):
        n = _norm((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))
        planes.append((n, rng.uniform(0.62, 0.88)))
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
                    pts.append((p, {i, j, k}))
    sx, sy, sz = rng.uniform(0.95, 1.15), rng.uniform(0.7, 1.0), rng.uniform(0.5, 0.8)   # long, flatter than tall
    if slab:
        sx, sy, sz = rng.uniform(1.7, 2.2), rng.uniform(0.6, 0.8), rng.uniform(0.3, 0.42)
    S = 52.0
    verts, tris = [], []
    for pi, (n, d) in enumerate(planes):
        face = []
        for p, ids in pts:
            if abs(_dot(n, p) - d) < 1e-4 and not any(math.dist(p, q) < 1e-4 for q in face):
                face.append(p)
        if len(face) < 3:
            continue
        c = tuple(sum(f[q] for f in face) / len(face) for q in range(3))
        ref = _norm(_sub(face[0], c))
        side = _cross(n, ref)
        face.sort(key=lambda f: math.atan2(_dot(_sub(f, c), side), _dot(_sub(f, c), ref)))
        sc = [(f[0] * sx * S, f[1] * sy * S, f[2] * sz * S) for f in face]
        cc = tuple(sum(f[q] for f in sc) / len(sc) for q in range(3))
        # make the winding face outward (the stone's centre is the origin)
        nn = _cross(_sub(sc[1], sc[0]), _sub(sc[2], sc[0]))
        if _dot(nn, cc) < 0:
            sc.reverse()
        base = len(verts)
        verts.extend(sc)
        for j in range(1, len(sc) - 1):
            tris.append((base, base + j, base + j + 1))
    return verts, tris


# ------------------------------------------------------------------ materials
_pos = [0]


def node(m, cls, props=None, **ins):
    _pos[0] += 1
    e = mel.create_material_expression(m, cls, -1400 + (_pos[0] % 12) * 130, (_pos[0] // 12) * 130)
    for k, v in (props or {}).items():
        e.set_editor_property(k, v)
    for pin, v in ins.items():
        if isinstance(v, (int, float)):
            c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
            c.set_editor_property("r", float(v))
            mel.connect_material_expressions(c, "", e, pin)
        elif isinstance(v, tuple):
            mel.connect_material_expressions(v[0], v[1], e, pin)
        else:
            mel.connect_material_expressions(v, "", e, pin)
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
float3 pg = WP * 0.21;
float grain = frac(sin(dot(floor(pg), float3(12.9898, 78.233, 37.719))) * 43758.5453);
float z = WP.z;
float tone = lerp(0.32, 1.55, frac(R * 3.7 + 0.13));
float warm = step(0.85, frac(R * 7.31));
float3 g = float3(0.205, 0.215, 0.228) * tone;
g = lerp(g, float3(0.36, 0.31, 0.25) * (0.7 + 0.6 * tone), warm * 0.6);
g *= (0.55 + 0.9 * n) * (0.82 + 0.36 * grain);
float wet = 1.0 - smoothstep(-3754.0, -3734.0, z + (n - 0.5) * 14.0);
float3 wetc = g * float3(0.28, 0.31, 0.34);
float alg = 1.0 - smoothstep(-3774.0, -3752.0, z);
wetc *= lerp(float3(1.0, 1.0, 1.0), float3(0.78, 1.0, 0.66), alg * 0.7);
float salt = smoothstep(-3744.0, -3732.0, z) * (1.0 - smoothstep(-3724.0, -3700.0, z)) * smoothstep(0.52, 0.78, n);
float fleck = step(0.93, frac(sin(dot(floor(WP * 0.6), float3(31.7, 11.3, 57.1))) * 24634.63));
float dry = 1.0 - wet;
float3 col = lerp(g, wetc, wet) + salt * 0.10;
col = lerp(col, float3(0.52, 0.5, 0.2) * 0.6, fleck * dry * step(0.5, n) * 0.55);
col = lerp(col, float3(0.62, 0.62, 0.6), fleck * dry * step(n, 0.5) * 0.6);
float rough = lerp(0.9, 0.17, wet);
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
    m = new_material("M_Wallx_Rail")             # black powder-coated steel
    mel.connect_material_property(const3(m, 0.012, 0.012, 0.014), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(m, 0.4), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(m, 0.55), "", MP.MP_METALLIC)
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
                 coping=None, rail=False, off=0.0, top=None, rows=2, near=False):
        self.name, self.A, self.B, self.theta = name, a, b, theta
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
    E.append(Edge("slab E west", (x0, -9000.0), (x0, y1), 180.0, ext1=True, top=SLABZ - 1.0, off=0.5, riprap=(0.0, 21000.0), rail=True, coping=True))
    E.append(Edge("slab E east", (x1, -9000.0), (x1, y1), 0.0, ext1=True, top=SLABZ - 1.0, off=0.5, riprap=(0.0, 21000.0), rail=True, coping=True))
    E.append(Edge("slab E north", (x0, y1), (x1, y1), 90.0, ext0=True, ext1=True, top=SLABZ - 1.0, off=0.5, riprap=(0.0, 16000.0), rail=True, coping=True))
    # --- far-shore slab N: x -4000..9000, y 24000..40000 (water side: x >= -2500)
    x0, x1, y0, y1 = FAR_N
    E.append(Edge("slab N south", (-2500.0, y0), (x1, y0), 270.0, ext1=True, top=SLABZ - 1.0, off=0.5, riprap=(0.0, 11500.0), rail=True, coping=True))
    E.append(Edge("slab N east", (x1, y0), (x1, y1), 0.0, ext0=True, ext1=True, top=SLABZ - 1.0, off=0.5, riprap=(0.0, 16000.0), rail=True, coping=True))
    E.append(Edge("slab N north", (-2500.0, y1), (x1, y1), 90.0, ext1=True, top=SLABZ - 1.0, off=0.5, riprap=(0.0, 11500.0), rail=True, coping=True))
    return E


# ------------------------------------------------------------------ builders
def courses(bt, e, rng):
    """Rows of dark ashlar blocks, 3 cm proud of the wall face, running bond, 2 cm joints."""
    rowh, thick = 24.0, 3.0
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
            sm_ = (s0 + s1) / 2
            px, py = e.p(sm_, e.off + thick / 2)
            bt.add("blocks", CUBE, "M_Wallx_Ashlar", xform(px, py, z1 - rowh / 2, e.theta, thick / 100, (s1 - s0 - 2.0) / 100, rowh / 100))
    return


def coping(bt, e, mats):
    """Pale stone slabs 40 cm wide, 22 cm tall, on the slab's top edge (inner face 38 cm in, outer 2 cm proud)."""
    w, h = 40.0, 22.0
    z0 = SLABZ - 1.0
    s_a = 0.0 if not e.ext0 else -2.0
    s_b = e.len if not e.ext1 else e.len + 2.0
    # corner squares belong to the north / south pieces: east and west pieces stop 38 cm short of them
    inset0 = 38.0 if (e.theta in (0.0, 180.0) and e.ext0) else 0.0
    inset1 = 38.0 if (e.theta in (0.0, 180.0) and e.ext1) else 0.0
    pos = s_a + inset0
    end = s_b - inset1
    while pos < end - 1.0:
        s1 = min(pos + 240.0, end)
        sm_ = (pos + s1) / 2
        px, py = e.p(sm_, -(w / 2) + 2.0)
        bt.add("coping", CUBE, "white", xform(px, py, z0 + h / 2, e.theta, w / 100, (s1 - pos - 1.5) / 100, h / 100))
        pos = s1


def land_coping(bt):
    """Coping on the dry sides of the two slabs (the water sides come from the edges)."""
    w, h, z0 = 40.0, 22.0, SLABZ - 1.0

    def run(x0, x1, y0, y1, yaw, along_x):
        length = (x1 - x0) if along_x else (y1 - y0)
        n = max(1, int(length // 240.0))
        for i in range(n):
            a, b = i / n, (i + 1) / n
            if along_x:
                xa, xb, ya, yb = x0 + length * a, x0 + length * b - 1.5, y0, y1
            else:
                xa, xb, ya, yb = x0, x1, y0 + length * a, y0 + length * b - 1.5
            bt.add("coping", CUBE, "white", xform((xa + xb) / 2, (ya + yb) / 2, z0 + h / 2, yaw, abs(xb - xa) / 100, abs(yb - ya) / 100, h / 100))
    x0, x1, y0, y1 = FAR_E
    run(x0 - 2, x1 + 2, y0 - 2, y0 + 38, 0.0, True)                 # south face (dry)
    run(x0 - 2, x0 + 38, y0 + 38, -9000.0, 0.0, False)              # west face, dry part
    run(x1 - 38, x1 + 2, y0 + 38, -9000.0, 0.0, False)              # east face, dry part
    x0, x1, y0, y1 = FAR_N
    run(x0 - 2, x0 + 38, y0 + 38, y1 - 38, 0.0, False)              # west face (dry)
    run(x0 - 2, -2500.0, y0 - 2, y0 + 38, 0.0, True)                # south face west of the bank
    run(x0 - 2, -2500.0, y1 - 38, y1 + 2, 0.0, True)                # north face west of x -2500


def railing(bt, e):
    """Black posts every 200 cm and three rails on the coping, 8 cm in from its water edge."""
    zb = SLABZ - 1.0 + 22.0
    inset = -8.0
    s0 = 20.0
    s1 = e.len - 20.0
    n = max(1, int((s1 - s0) // 200.0))
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n
        px, py = e.p(s, inset)
        bt.add("rail_posts", CUBE, "M_Wallx_Rail", xform(px, py, zb + 52.5, e.theta, 0.05, 0.05, 1.05))
    for hz, th in ((101.0, 0.06), (62.0, 0.035), (24.0, 0.035)):
        px, py = e.p((s0 + s1) / 2, inset)
        bt.add("rails", CUBE, "M_Wallx_Rail", xform(px, py, zb + hz, e.theta, th, (s1 - s0) / 100, th))


def profile(e, W, W1):
    zb = SEABED + 6.0

    def h(d):
        if d <= W1:
            return e.zc + (e.zm - e.zc) * d / W1
        return e.zm + (zb - e.zm) * min(1.0, (d - W1) / max(1.0, W - W1))
    return h


def riprap(bt, e, stones, rng):
    s0, s1 = e.riprap
    if e.near:
        W, grid, size = 430.0, 44.0, (30.0, 130.0)
        W1 = 250.0                      # the stones stay above the water for 2.5 m, then dive
    else:
        W, grid, size = 400.0, 92.0, (60.0, 180.0)
        W1 = 2.1 * (e.zc - e.zm)
    h = profile(e, W, W1)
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
            bt.add("core", CUBE, "M_Wallx_Riprap",
                   xform(px, py, hc - uz * 22.0, e.theta, ln / 100, (sn - s + 4.0) / 100, 0.30, pitch=-math.degrees(al)))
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
                z = h(dd) + sz * (0.12 + 0.26 * ly)
                sx_ = sz / 100.0
                tf = xform(px, py, z, rng.uniform(0, 360), sx_ * rng.uniform(0.85, 1.25), sx_ * rng.uniform(0.75, 1.1), sx_ * rng.uniform(0.7, 1.05),
                           pitch=rng.uniform(-28, 28), roll=rng.uniform(-28, 28))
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


# ------------------------------------------------------------------ run
def run():
    prior = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        ea.destroy_actor(a)
    L.append(f"destroyed {len(prior)} old wallx_ actors")

    # --- removes: the rock strip; hides: the far-shore aprons
    rocks = [a for a in ea.get_all_level_actors() if a.get_actor_label() == "bay_shore_rocks"]
    if rocks:
        for a in rocks:
            ea.destroy_actor(a)
        L.append(f"removed bay_shore_rocks ({len(rocks)} actor)")
    elif prior:
        L.append("bay_shore_rocks already gone (re-run)")
    else:
        raise RuntimeError("bay_shore_rocks not found on the first run: run tower_city_bay.py first (or job out_seawall is already merged)")
    aprons = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith("bay_apron_")]
    for a in aprons:
        a.set_actor_hidden_in_game(True)
        a.set_is_temporarily_hidden_in_editor(True)
    L.append("hid " + ",".join(sorted(a.get_actor_label() for a in aprons)))
    if not aprons:
        L.append("WARNING: no bay_apron_* actors found")

    mats = build_materials()
    L.append("materials: " + ",".join(k for k in mats if k.startswith("M_")))
    stones = []
    for i in range(8):
        v, t = stone_geometry(random.Random(100 + i), slab=i >= 6)
        stones.append(build_mesh(f"SM_Wallx_Stone{i}", v, [(0.0, 0.0)] * len(v), t))
        L.append(f"stone {i}: {len(v)} verts, {len(t)} tris")

    rng = random.Random(77)
    bt = Batch()
    edges = build_edges()
    total_stones = 0
    ign = [a for a in ea.get_all_level_actors() if "HLOD" in a.get_class().get_name() or a.get_actor_label().startswith(("bay_", P))]
    skipped = []
    for e in edges:
        if e.name.startswith("slab"):
            blocked, hits, total = landscape_blocks(e, ign)
            L.append(f"landscape check {e.name}: {hits}/{total} samples are land above the water")
            if blocked:
                skipped.append(e.name)
                L.append(f"edge {e.name}: SKIPPED, its water side is under the landscape")
                continue
        courses(bt, e, rng)
        if e.coping:
            coping(bt, e, mats)
        if e.rail:
            railing(bt, e)
        if e.riprap:
            n, c = riprap(bt, e, stones, rng)
            total_stones += n
            L.append(f"edge {e.name}: {e.len:.0f} cm, riprap {n} stones + {c} core panels, coping={bool(e.coping)}, rail={e.rail}")
        else:
            L.append(f"edge {e.name}: {e.len:.0f} cm, wall courses only")
    land_coping(bt)
    L.append("skipped edges: " + (", ".join(skipped) or "none"))

    # turn the queue into actors: stones use their own mesh, the rest the cube
    mat_of = {"M_Wallx_Riprap": mats["M_Wallx_Riprap"], "M_Wallx_Ashlar": mats["M_Wallx_Ashlar"], "M_Wallx_Rail": mats["M_Wallx_Rail"],
              "white": mats["white"]}
    for key, (sm, mat, ts, shadow) in list(bt.q.items()):
        if key.startswith("stones"):
            sm = stones[int(key[6:])]
        bt.q[key] = (sm, mat_of[mat], ts, shadow)
    ka, ni = bt.flush()
    L.append(f"made {ni} instances ({total_stones} riprap stones) in {ka} instanced actors")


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
