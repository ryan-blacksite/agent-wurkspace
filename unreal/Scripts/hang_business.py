"""hang_business: Business District street life (job 266 of the office swarm). Label prefix hbzx_, folder
City/Hangout/Business, new materials and meshes in /Game/City/Hangout/Business.

Ryan's request, word for word (SWARM.md job 266):
    "Business District street life: cafe patios, wine bars, lounge terraces with fire pits, seating clusters in the
    plazas."

Where: the Business District is the downtown grid as built by city_plan.py (district_plan.py, "business"):
columns A-D, rows N2-S3, the 90 m blocks and the 30 m streets between them, x -52330..-7330, y -34500..22500, plus
their sidewalks. Everything this script builds stays inside that grid (AREA below). Growth blocks (D-N2, D-S2,
D-S3) are left alone: they belong to the growth phase.

What it builds (add-only: it destroys only its own hbzx_ actors first, hides and moves nothing):
- Street frontages on the free stretches of sidewalk, in three rotating kinds:
  cafe patio (bistro tables, chairs, market parasols, planter line, string lights, a lit name sign),
  wine bar (back-bar shelving with lit bottles, a stone counter with a brass foot rail, bar stools, high tables,
  a lit name sign),
  seating cluster (round palm planter, benches facing it, side tables with candles, warm light).
- Lounge terraces with a fire pit in clear courtyards inside blocks when a courtyard of 6 x 6 m or more is free:
  a lounge sofa, armchairs, a stone fire table with real flame cards and a warm light, planters, string lights.
- Rooftop terraces on free flat roofs at least 12 m x 12 m and 15 m up (Athens-style skyline views): a raised stone
  deck, a glass rail with brass or black posts round the edge, a bar with back bar and stools, a lounge group round
  a fire table, a pergola dining corner, planting, string lights, a lit name sign, and on the biggest roofs an
  infinity plunge pool. Every one of these has a skyline view.
Aim: 6-12 places (the hangout layer's target), at least two on a roof.

How it decides: one city Clearance scan is made at the start; every footprint is checked with is_clear() (and
claimed after) before a piece is placed, and anything not clear is skipped and logged. Roofs are found with a
downward trace (city_rooftops.py's method), the flatness is sampled over the whole venue, and rooftop plant keeps
its 4 m. Nothing is placed outside the grid, on the bay water or on Ryan's tower (the clearance protected area).

Look: the Business District is the "upscale Chicago / Dubai" night-out of the hangout layer: honed pale stone, black
granite, brushed and dark metal, brass, dark glass, cream, charcoal, teal and wine upholstery, warm string lights,
candles and fire. No browns on facades, no people, no real brands, invented names only.

Run in the live editor (PC session only, after the downtown jobs):
    py "Scripts/hang_business.py"
Log: hang_business.txt next to this script.

Photoreal pass (pass_hang_business, Dec 13, a different model family from the author): same places, same
counts, same prefix and folder. Fixes: the cafe planter ran 8.6 m across the venue (through facades and
into the walk) — now a 28 cm deep line along the street, and the name-sign posts stand on it; the venue
clearance starts at the lot line so the wine-bar back, bench backs and parasol rims are checked too. Look:
glass rails run to just under the handrail with a lit rail cap, sign glow strips and pool LEDs sit proud of
their faces instead of half-buried, and the bar shelf/counter LEDs no longer cast shadows.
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
import city_plan as CP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "hbzx_"
FOLDER = "City/Hangout/Business"
ASSETS = "/Game/City/Hangout/Business"
G = CP.G
AREA = (-55330.0, -7330.0, -37500.0, 25500.0)      # the downtown grid and its sidewalks
DECK_TOP = 10.0                                    # rooftop deck top above the roof slab
MAX_GROUND = 6
MAX_INTERIOR = 2
MAX_ROOF = 4

SF = "/Game/City/Storefronts/MI/"
PLZ = "/Game/City/Plazas/"
LIFE = "/Game/City/StreetLife/"
FH = "/Game/FurnitureHQ/"
EXT = "/Game/Exterior/Props/"

L = []
placed = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


def in_area(x, y):
    return AREA[0] <= x <= AREA[1] and AREA[2] <= y <= AREA[3]


# ================================================================== transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mats, xforms, shadow=True):
    """Spawn one actor holding every instance of one mesh (one draw call per part)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError("missing mesh for " + label)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m in enumerate(mats or []):
        if m is not None:
            comp.set_material(i, m)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # matches the ISM, or PIE aborts the attach
    for m in comp.get_materials():                   # flag ISM use on the base material (Map Check)
        if m is not None:
            mel.set_base_material_usage(m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(list(xforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "wire", "led", "glow", "flame", "lens", "strip", "water", "candle", "sign_glow", "string")
NO_SHADOW_KEYS = {"table_flame", "side_candle", "cluster_candle", "fire_flame", "bar_pendant_bulb", "pool_led",
                   "rail_glass", "bar_shelf_led", "bar_led", "rail_led"}


class Batch:
    """Queues instances by (part, mesh, materials) and turns each queue into one ISM actor at the end."""

    def __init__(self):
        self.q = {}

    def _add(self, key, mesh, mats, t):
        mkey = tuple(m.get_name() if m is not None else "-" for m in (mats or []))
        self.q.setdefault((key, mesh, mkey), (mats, []))[1].append(t)

    def box(self, key, mat, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if sx < 0.4 or sy < 0.4 or sz < 0.4:
            log("WARNING: degenerate box %s at (%.0f,%.0f,%.0f) %.1fx%.1fx%.1f, skipped" % (key, x, y, zc, sx, sy, sz))
            return
        self._add(key, box_mesh(sx, sy, sz), [mat], xform(x, y, zc, yaw, pitch, roll, 1.0, 1.0, 1.0))

    def mesh(self, key, sm, mats, t, shadow=True):
        if isinstance(mats, str):
            mats = [mats]
        elif mats is not None and not isinstance(mats, (list, tuple)):
            mats = [mats]
        self._add(key, sm, mats, t)

    def flush(self):
        n = 0
        names = {}
        for (key, mesh, mkey), (mats, ts) in self.q.items():
            names[key] = names.get(key, 0) + 1
            label = key if names[key] == 1 else "%s_%d" % (key, names[key])
            ism_actor(label, mesh, mats, ts,
                      shadow=not (key.startswith(NO_SHADOW) or key in NO_SHADOW_KEYS))
            n += len(ts)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}


class Frame:
    """A local frame: +x forward, +y to its left, z up from oz; yaw is the frame's heading in the world."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)

    # boxes: lx, ly are the centre, z0 the bottom
    def box(self, key, mat, lx, ly, z0, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + z0 + sz / 2.0, sx, sy, sz, self.yaw + yaw, pitch, roll, shadow)

    def rod(self, key, mat, a, b, w, h=None):
        """A straight bar of section w (x h) from local point a to b (each (lx, ly, lz))."""
        h = w if h is None else h
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.4:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        x, y = self.w((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        self.b.box(key, mat, x, y, self.oz + (a[2] + b[2]) / 2.0, ln, w, h, self.yaw + yaw, pitch, 0.0, True)

    def mesh(self, key, sm, mat, lx, ly, z0, yaw=0.0, s=1.0, sy=None, sz=None, pitch=0.0, shadow=True):
        x, y = self.w(lx, ly)
        self.b.mesh(key, sm, [mat] if mat is not None else [], xform(x, y, self.oz + z0, self.yaw + yaw, pitch,
                                                                    0.0, s, sy, sz), shadow)

    def prop(self, key, pname, lx, ly, z0, face=0.0, s=1.0, mats=None):
        """Place an existing project mesh, sitting its bounding-box bottom on z0. face is the direction it should
        face in frame coordinates (0 = +x); the asset's own facing offset is applied."""
        info = PROPS.get(pname)
        if info is None:
            return False
        x, y = self.w(lx, ly)
        z = self.oz + z0 - info["min"].z * s
        yaw = self.yaw + face + PROP_FACE.get(pname, 0.0)
        self.b.mesh(key, info["sm"], mats or [], xform(x, y, z, yaw, 0.0, 0.0, s, s, s))
        return True

    # round pieces from the unit lathe meshes
    def drum(self, key, mat, lx, ly, z0, r, h, yaw=0.0, shadow=True):
        if r < 0.3 or h < 0.3:
            return
        self.mesh(key, MESH["drum"], mat, lx, ly, z0, yaw, r / 50.0, r / 50.0, h / 100.0, shadow=shadow)

    def cone(self, key, mat, lx, ly, z0, r, h, yaw=0.0, shadow=True):
        if r < 0.3 or h < 0.3:
            return
        self.mesh(key, MESH["cone"], mat, lx, ly, z0, yaw, r / 50.0, r / 50.0, h / 100.0, shadow=shadow)

    def sphere(self, key, mat, lx, ly, cz, r, rz=None, shadow=True):
        rz = r if rz is None else rz
        if r < 0.2:
            return
        self.mesh(key, MESH["sphere"], mat, lx, ly, cz - rz, 0.0, r / 50.0, r / 50.0, rz / 50.0, shadow=shadow)

    def text(self, label, text, lx, ly, z, face=0.0, size=30.0, rgb=(255, 236, 210)):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, text, x, y, self.oz + z, self.yaw + face, size, rgb))

    def light(self, label, lx, ly, z, cd, radius, temp=2700.0):
        x, y = self.w(lx, ly)
        LIGHT_Q.append((label, x, y, self.oz + z, cd, radius, temp))


# ================================================================== materials
MAT_SPEC = {
    "stone": (SF + "MI_SF_StoneLight", "M_HBZX_Stone", (0.70, 0.69, 0.65), 0.55, 0.0),
    "stone2": (SF + "MI_SF_PaleStone", "M_HBZX_PaleStone", (0.62, 0.61, 0.58), 0.60, 0.0),
    "granite": (SF + "MI_SF_BlackStone", "M_HBZX_Granite", (0.025, 0.024, 0.026), 0.18, 0.0),
    "dark": (SF + "MI_SF_BlackMetal", "M_HBZX_BlackMetal", (0.02, 0.02, 0.022), 0.38, 0.85),
    "steel": (SF + "MI_SF_Steel", "M_HBZX_Steel", (0.58, 0.58, 0.60), 0.30, 1.0),
    "brass": (SF + "MI_SF_BrassGold", "M_HBZX_Brass", (0.80, 0.56, 0.24), 0.26, 1.0),
    "glass": (SF + "MI_SF_Glass", "M_HBZX_Glass", (0.03, 0.045, 0.06), 0.03, 0.4),
    "strip": (SF + "MI_SF_WarmStrip", "M_HBZX_Strip", (1.0, 0.62, 0.28), 0.5, 0.0),
    "planter": (SF + "MI_SF_Planter", "M_HBZX_Planter", (0.55, 0.55, 0.53), 0.72, 0.0),
    "water": (PLZ + "M_PLZ_Water", "M_HBZX_Water", (0.01, 0.032, 0.042), 0.03, 0.0),
    "soil": (LIFE + "M_Lifex_Soil", "M_HBZX_Soil", (0.028, 0.025, 0.022), 0.95, 0.0),
}
# key: (asset name, rgb, roughness, metallic, emissive, two sided)
NEW_SPEC = {
    "marble": ("M_HBZX_Marble", (0.86, 0.85, 0.82), 0.12, 0.0, 0.0, False),
    "cushion_cream": ("M_HBZX_CushionCream", (0.70, 0.67, 0.60), 0.90, 0.0, 0.0, False),
    "cushion_char": ("M_HBZX_CushionChar", (0.050, 0.052, 0.055), 0.92, 0.0, 0.0, False),
    "cushion_teal": ("M_HBZX_CushionTeal", (0.015, 0.100, 0.110), 0.90, 0.0, 0.0, False),
    "cushion_wine": ("M_HBZX_CushionWine", (0.160, 0.020, 0.040), 0.90, 0.0, 0.0, False),
    "glow": ("M_HBZX_Glow", (1.0, 0.68, 0.36), 0.40, 0.0, 16.0, False),
    "umbrella": ("M_HBZX_Umbrella", (0.68, 0.66, 0.60), 0.85, 0.0, 0.0, True),
    "umbrella_dark": ("M_HBZX_UmbrellaDark", (0.050, 0.055, 0.060), 0.85, 0.0, 0.0, True),
    "lava": ("M_HBZX_Lava", (0.030, 0.028, 0.026), 0.90, 0.0, 0.0, False),
}
M = {}


def _mat(name):
    path = ASSETS + "/" + name
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material " + path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log("  note: %s: used_with_instanced_static_meshes not set (%s)" % (name, e))
    return m


def flat_mat(name, rgb, rough=0.5, metal=0.0, emit=0.0, two_sided=False, opacity=None):
    m = _mat(name)
    m.set_editor_property("two_sided", two_sided)
    if opacity is not None:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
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
    if opacity is not None:
        o = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 450)
        o.set_editor_property("r", float(opacity))
        mel.connect_material_property(o, "", MP.MP_OPACITY)
    mel.recompile_material(m)
    return m


def flame_mat(name="M_HBZX_Flame"):
    """Additive unlit flame card: a swaying teardrop with a hot core, drawn from the card's UVs (no texture)."""
    m = _mat(name)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_ADDITIVE)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", True)
    tc = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, 0)
    cu = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -600, 0)
    cu.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    cu.set_editor_property("code", "\n".join([
        "float v = saturate(UV.y);",
        "float u = UV.x - 0.5;",
        "float sway = 0.07 * sin(v * 7.0 + 1.2) + 0.035 * sin(v * 17.0);",
        "float w = 0.30 * pow(1.0 - v, 0.85) + 0.025;",
        "float d = abs(u - sway) / w;",
        "float body = saturate(1.0 - d);",
        "body *= smoothstep(0.0, 0.10, v) * (1.0 - smoothstep(0.72, 1.0, v));",
        "float core = pow(body, 2.2);",
        "float3 col = lerp(float3(1.0, 0.22, 0.02), float3(1.0, 0.86, 0.42), core);",
        "return col * body * 5.0;",
    ]))
    ci = unreal.CustomInput()
    ci.set_editor_property("input_name", "UV")
    cu.set_editor_property("inputs", [ci])
    mel.connect_material_expressions(tc, "", cu, "UV")
    mel.connect_material_property(cu, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    reused = made = 0
    for key, (path, name, rgb, rough, metal) in MAT_SPEC.items():
        mat = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if mat is not None:
            M[key] = mat
            reused += 1
        else:
            M[key] = flat_mat(name, rgb, rough, metal)
            made += 1
    for key, (name, rgb, rough, metal, emit, two_sided) in NEW_SPEC.items():
        M[key] = flat_mat(name, rgb, rough, metal, emit, two_sided)
        made += 1
    M["flame"] = flame_mat()
    M["rail_glass"] = flat_mat("M_HBZX_RailGlass", (0.30, 0.40, 0.44), 0.05, 0.0, two_sided=True, opacity=0.20)
    made += 2
    log("materials: %d reused from the storefront, plaza and street-life kits, %d made in %s" % (reused, made, ASSETS))


# ================================================================== meshes
FLIP = True
PMESH = {}
MESH = {}


def build_mesh(name, verts, uvs, tris, centre_of):
    """A static mesh asset GAME/name from raw triangles (street_life.py's recipe). Every triangle is turned to
    face away from centre_of(its centroid), so the caller need not care about winding."""
    sm = unreal.load_asset(ASSETS + "/" + name) or tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError("could not create mesh " + ASSETS + "/" + name)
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
    for _ in range(max(sm.get_num_sections(0), 1) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def chamfer_box_data(sx, sy, sz, e):
    """A box sx x sy x sz centred on the origin with every edge chamfered by e (street_life.py's)."""
    a, b, c = sx / 2.0, sy / 2.0, sz / 2.0
    A, B, C = a - e, b - e, c - e
    verts, uvs, tris = [], [], []

    def quad(ps):
        i = len(verts)
        verts.extend(ps)
        uvs.extend([(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])
        tris.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])

    for s in (-1.0, 1.0):
        quad([(s * a, -B, -C), (s * a, B, -C), (s * a, B, C), (s * a, -B, C)])
        quad([(-A, s * b, -C), (A, s * b, -C), (A, s * b, C), (-A, s * b, C)])
        quad([(-A, -B, s * c), (A, -B, s * c), (A, B, s * c), (-A, B, s * c)])
    for s1 in (-1.0, 1.0):
        for s2 in (-1.0, 1.0):
            quad([(s1 * a, s2 * B, -C), (s1 * A, s2 * b, -C), (s1 * A, s2 * b, C), (s1 * a, s2 * B, C)])
            quad([(s1 * a, -B, s2 * C), (s1 * A, -B, s2 * c), (s1 * A, B, s2 * c), (s1 * a, B, s2 * C)])
            quad([(-A, s1 * b, s2 * C), (-A, s1 * B, s2 * c), (A, s1 * B, s2 * c), (A, s1 * b, s2 * C)])
    for s1 in (-1.0, 1.0):
        for s2 in (-1.0, 1.0):
            for s3 in (-1.0, 1.0):
                i = len(verts)
                verts.extend([(s1 * a, s2 * B, s3 * C), (s1 * A, s2 * b, s3 * C), (s1 * A, s2 * B, s3 * c)])
                uvs.extend([(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)])
                tris.append((i, i + 1, i + 2))
    return verts, uvs, tris


def box_mesh(sx, sy, sz):
    """The chamfered box at its real size, cached: a 100 x 100 x 100 cube scaled badly would smear its chamfer."""
    e = min(2.2, 0.10 * min(sx, sy, sz))
    e = max(0.2, min(e, 0.45 * min(sx, sy, sz)))
    rx, ry, rz = max(1.0, round(sx)), max(1.0, round(sy)), max(1.0, round(sz))
    key = "b_%d_%d_%d" % (rx, ry, rz)
    if key not in PMESH:
        vs, uvs, ts = chamfer_box_data(rx, ry, rz, round(e, 1))
        PMESH[key] = build_mesh("SM_HBZX_" + key, vs, uvs, ts, lambda c: (0.0, 0.0, 0.0))
        count("custom_meshes")
    return PMESH[key]


def taper_data(rings, sides, vrep=1.0):
    """A z-up round bar; rings [(z, radius)] bottom to top, seam vertices doubled for UVs, flat top cap
    (street_life.py's)."""
    verts, uvs, tris = [], [], []
    n = len(rings)
    zlo, zhi = rings[0][0], rings[-1][0]
    for (z, r) in rings:
        for j in range(sides + 1):
            a = 2.0 * math.pi * (j % sides) / sides
            verts.append((r * math.cos(a), r * math.sin(a), z))
            uvs.append((j / float(sides), vrep * (z - zlo) / (zhi - zlo)))
    w = sides + 1
    for i in range(n - 1):
        for j in range(sides):
            a, b = i * w + j, i * w + j + 1
            c, e = a + w, b + w
            tris.append((a, b, e))
            tris.append((a, e, c))
    zt, rt = rings[-1]
    base = len(verts)
    verts.append((0.0, 0.0, zt + 0.02 * rt))
    uvs.append((0.5, vrep))
    for j in range(sides):
        a = 2.0 * math.pi * j / sides
        verts.append((rt * math.cos(a), rt * math.sin(a), zt))
        uvs.append((0.5 + 0.5 * math.cos(a), vrep))
    for j in range(sides):
        tris.append((base, base + 1 + j, base + 1 + (j + 1) % sides))
    return verts, uvs, tris


def flame_data(n=3):
    """n crossed quads, each 70 cm wide and 100 cm tall, UV 0..1 (the flame material draws from it)."""
    verts, uvs, tris = [], [], []
    for k in range(n):
        a = math.pi * k / n
        ca, sa = math.cos(a), math.sin(a)
        i = len(verts)
        for (u, v) in ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)):
            lx = (u - 0.5) * 70.0
            verts.append((lx * ca, lx * sa, v * 100.0))
            uvs.append((u, v))
        tris.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])
    return verts, uvs, tris


def make_meshes():
    axis = lambda c: (0.0, 0.0, c[2])          # noqa: E731
    MESH["drum"] = build_mesh("SM_HBZX_Drum", *taper_data([(0.0, 50.0), (100.0, 50.0)], 24), centre_of=axis)
    MESH["cone"] = build_mesh("SM_HBZX_Cone", *taper_data([(0.0, 50.0), (100.0, 1.0)], 24), centre_of=axis)
    MESH["sphere"] = build_mesh("SM_HBZX_Sphere", *taper_data(
        [(0.0, 1.0), (8.0, 26.0), (22.0, 41.0), (38.0, 49.0), (50.0, 50.0), (62.0, 49.0), (78.0, 41.0),
         (92.0, 26.0), (100.0, 1.0)], 20), centre_of=axis)
    MESH["bottle"] = build_mesh("SM_HBZX_Bottle", *taper_data(
        [(0.0, 3.6), (1.0, 3.9), (20.0, 3.9), (23.0, 3.4), (24.5, 1.5), (29.0, 1.3), (30.0, 1.5)], 14), centre_of=axis)
    MESH["glass"] = build_mesh("SM_HBZX_Glass", *taper_data(
        [(0.0, 0.3), (0.5, 3.8), (1.3, 3.8), (1.8, 0.5), (7.0, 0.5), (8.5, 2.0), (10.5, 3.6), (13.0, 3.9),
         (15.0, 3.2)], 16), centre_of=axis)
    MESH["flame"] = build_mesh("SM_HBZX_Flame", *flame_data(), centre_of=lambda c: (0.0, 0.0, 50.0))
    log("custom meshes: %d built in %s" % (len(MESH), ASSETS))


# ================================================================== existing project props
PROP_SPEC = {
    "sofa": FH + "kt_furn_sofa_lounge/kt_furn_sofa_lounge/StaticMeshes/kt_furn_sofa_lounge",
    "armchair": FH + "kt_furn_armchair_lounge/StaticMeshes/kt_furn_armchair_lounge",
    "stool": FH + "kt_furn_ceo/kt_furn_ceo_bar_stool",
    "bottle_wine": FH + "kt_furn_ceo/kt_furn_ceo_bottle_wine",
    "bottle_champ": FH + "kt_furn_ceo/kt_furn_ceo_bottle_champagne",
    "bottle_gin": FH + "kt_furn_ceo/kt_furn_ceo_bottle_gin",
    "glass_wine": FH + "kt_furn_ceo/kt_furn_ceo_glass_wine",
    "glass_rocks": FH + "kt_furn_ceo/kt_furn_ceo_glass_rocks",
    "palm": EXT + "SM_ext_palm",
    "shrub": EXT + "SM_ext_shrub",
}
# yaw offset from "faces the frame's +x" to the asset's own rest facing
PROP_FACE = {"sofa": -90.0, "armchair": 0.0, "stool": 0.0, "bottle_wine": 0.0, "bottle_champ": 0.0,
             "bottle_gin": 0.0, "glass_wine": 0.0, "glass_rocks": 0.0, "palm": 0.0, "shrub": 0.0}
PROPS = {}


def load_props():
    for name, path in PROP_SPEC.items():
        sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if sm is None:
            log("  note: prop %s missing at %s: it is skipped" % (name, path))
            continue
        bb = sm.get_bounding_box()
        PROPS[name] = {"sm": sm, "min": bb.min, "max": bb.max}
    log("props: %d existing project meshes loaded (%s)" % (len(PROPS), ", ".join(sorted(PROPS))))


# ================================================================== text and lights
TEXT_Q = []
LIGHT_Q = []


def spawn_texts():
    n = 0
    for label, text, x, y, z, yaw, size, rgb in TEXT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", text)
            except Exception:  # noqa: BLE001
                c.set_text(text)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as e:  # noqa: BLE001
                log("  text alignment not set for %s: %s" % (label, e))
            a.set_actor_label(P + label + "_%02d" % (n + 1))
            a.set_folder_path(FOLDER + "/Signs")
            n += 1
        except Exception as e:  # noqa: BLE001
            log("text %s not made: %s" % (label, e))
    count("signs", n)


def spawn_lights():
    n = 0
    for label, x, y, z, cd, radius, temp in LIGHT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            c = a.point_light_component
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            c.set_editor_property("intensity", float(cd))
            c.set_editor_property("attenuation_radius", float(radius))
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("temperature", float(temp))
            c.set_editor_property("cast_shadows", False)
            a.set_actor_label(P + label + "_%02d" % (n + 1))
            a.set_folder_path(FOLDER + "/Lights")
            n += 1
        except Exception as e:  # noqa: BLE001
            log("light %s not made: %s" % (label, e))
    count("lights", n)


# ================================================================== furniture
FABRICS = ("cushion_cream", "cushion_char", "cushion_teal", "cushion_wine")
NAMES = ("NOCTURNE", "GILDED HOUR", "SABLE & SALT", "EMBER COURT", "LUMIERE", "THE OBSIDIAN", "CIRCA NINE",
         "MAISON BLEUE", "SOLSTICE", "NIGHTJAR", "VELOUR", "BLANC & NOIR")


def chair(f, M, lx, ly, face=0.0, fabric="cushion_cream"):
    """A dining chair facing face (0 = +x)."""
    g = f.sub(lx, ly, face)
    fab = M[fabric]
    for ax in (-14.0, 14.0):
        for ay in (-14.0, 14.0):
            g.box("chair_leg", M["dark"], ax, ay, 0.0, 2.4, 2.4, 43.0)
    g.box("chair_seat", fab, 0.0, 0.0, 43.0, 40.0, 40.0, 5.0)
    g.box("chair_rail", M["dark"], -19.0, 0.0, 40.0, 2.0, 40.0, 3.0)
    g.box("chair_back", fab, -20.0, 0.0, 50.0, 4.0, 38.0, 28.0, pitch=-8.0)
    g.box("chair_backrail", M["dark"], -22.0, 0.0, 44.0, 1.6, 40.0, 3.0)
    count("chairs")


def bistro_table(f, M, lx, ly, top_r=30.0, top_z=72.0, candle=True):
    f.drum("table_foot", M["dark"], lx, ly, 0.0, 16.0, 2.5)
    f.drum("table_stem", M["dark"], lx, ly, 2.5, 3.0, top_z - 6.0)
    f.drum("table_top", M["marble"], lx, ly, top_z - 4.0, top_r, 4.0)
    if candle:
        f.drum("table_candle", M["glow"], lx, ly, top_z, 2.4, 3.0, shadow=False)
        f.sphere("table_flame", M["glow"], lx, ly, top_z + 4.3, 1.3)
    count("tables")


def parasol(f, M, lx, ly, fabric, pole_h=236.0, r=92.0):
    f.drum("parasol_base", M["granite"], lx, ly, 0.0, 16.0, 4.0)
    f.drum("parasol_pole", M["dark"], lx, ly, 4.0, 1.5, pole_h - 4.0)
    f.cone("parasol_canopy", fabric, lx, ly, pole_h - 6.0, r, 36.0)
    for k in range(12):                                # a segmented valance hanging from the rim
        a = math.radians(k * 30.0)
        f.box("parasol_valance", fabric, lx + (r - 2.0) * math.cos(a), ly + (r - 2.0) * math.sin(a),
              pole_h - 14.0, 24.0, 1.0, 7.0, yaw=math.degrees(a) + 90.0)
    f.sphere("parasol_finial", M["brass"], lx, ly, pole_h + 33.5, 2.6)
    count("parasols")


def planter_box(f, M, r, lx, ly, w, d, h=42.0, palm=None, shrubs=0):
    f.box("planter_body", M["planter"], lx, ly, 0.0, w, d, h)
    t = 6.0                                          # the coping is a ring, open over the soil
    f.box("planter_coping", M["stone2"], lx, ly - d / 2.0, h, w + 6.0, t, 3.0)
    f.box("planter_coping", M["stone2"], lx, ly + d / 2.0, h, w + 6.0, t, 3.0)
    f.box("planter_coping", M["stone2"], lx - w / 2.0, ly, h, t, d - t, 3.0)
    f.box("planter_coping", M["stone2"], lx + w / 2.0, ly, h, t, d - t, 3.0)
    f.box("planter_soil", M["soil"], lx, ly, h, w - 8.0, d - 8.0, 0.5, shadow=False)
    if palm:
        f.prop("planter_palm", "palm", lx, ly, h + 0.5, face=r.uniform(0.0, 360.0), s=palm)
    for _ in range(shrubs):
        f.prop("planter_shrub", "shrub", lx + r.uniform(-w * 0.3, w * 0.3), ly + r.uniform(-d * 0.25, d * 0.25),
               h + 0.5, face=r.uniform(0.0, 360.0), s=r.uniform(0.35, 0.55))
    count("planters")


def string_lights(f, M, a, b, z0, z1, n=6, sag=20.0):
    """A sagging run of bulbs from local a to b (each (lx, ly))."""
    pts = []
    for k in range(n + 1):
        t = k / float(n)
        lx = a[0] + (b[0] - a[0]) * t
        ly = a[1] + (b[1] - a[1]) * t
        z = z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)
        pts.append((lx, ly, z))
    for i in range(n):
        f.rod("string_wire", M["dark"], pts[i], pts[i + 1], 0.7)
    for i in range(1, n):
        p = pts[i]
        f.sphere("string_bulb", M["glow"], p[0], p[1], p[2] - 2.0, 3.0)
    count("string_runs")


def bench(f, M, lx, ly, face=0.0, length=120.0):
    g = f.sub(lx, ly, face)
    g.box("bench_seat", M["stone2"], 0.0, 0.0, 40.0, 38.0, length, 6.0)
    for s in (-1.0, 1.0):
        g.box("bench_leg", M["dark"], 10.0, s * (length / 2.0 - 12.0), 0.0, 4.0, 4.0, 40.0)
    g.box("bench_back", M["stone2"], -19.0, 0.0, 47.0, 4.5, length, 32.0, pitch=-6.0)
    count("benches")


def fire_table(f, M, r, lx, ly, yaw=0.0, w=150.0, d=85.0):
    """A stone fire table with a metal burner tray, lava bed and crossed flame cards (real light)."""
    g = f.sub(lx, ly, yaw)
    g.box("fire_body", M["granite"], 0.0, 0.0, 0.0, w, d, 38.0)
    g.box("fire_top", M["stone2"], 0.0, 0.0, 38.0, w + 8.0, d + 8.0, 4.0)
    g.box("fire_tray", M["dark"], 0.0, 0.0, 42.0, w - 28.0, d - 28.0, 3.0)
    g.box("fire_bed", M["lava"], 0.0, 0.0, 45.0, w - 34.0, d - 34.0, 2.0, shadow=False)
    for _ in range(10):
        pr = r.uniform(2.5, 4.5)
        g.sphere("fire_pebble", M["lava"], r.uniform(-(w - 40) / 2.0, (w - 40) / 2.0),
                 r.uniform(-(d - 40) / 2.0, (d - 40) / 2.0), 47.0 + pr * 0.4, pr)
    for _ in range(5):
        g.mesh("fire_flame", MESH["flame"], M["flame"], r.uniform(-(w - 50) / 2.0, (w - 50) / 2.0),
               r.uniform(-(d - 50) / 2.0, (d - 50) / 2.0), 47.0, yaw=r.uniform(0.0, 180.0),
               s=r.uniform(0.22, 0.34), sz=r.uniform(0.35, 0.6), shadow=False)
    g.light("fire_light", 0.0, 0.0, 110.0, 160.0, 520.0, 2100.0)
    count("fire_tables")


def sign_at(f, M, text, lx, ly, z, face=0.0, width=160.0, size=26.0, foot=None):
    g = f.sub(lx, ly, face)
    g.box("sign_plate", M["granite"], 0.0, 0.0, z, 3.0, width, 34.0)
    g.box("sign_glow", M["strip"], 2.0, 0.0, z + 3.0, 0.6, width - 12.0, 0.6, shadow=False)
    if foot is not None and z > foot:
        for s in (-width / 2.0 + 12.0, width / 2.0 - 12.0):
            g.box("sign_post", M["dark"], 0.0, s, foot, 2.0, 2.0, z - foot)
    g.text("sign_text", text, 2.0, 0.0, z + 17.0, face=0.0, size=size, rgb=(255, 236, 210))
    count("named_signs")


def bar_run(f, M, r, length):
    """A back bar against local x=0 and a stone counter in front of it, facing +x, with stools."""
    half = length / 2.0
    f.box("bar_panel", M["granite"], 7.0, 0.0, 0.0, 6.0, length, 226.0)
    f.box("bar_panel_top", M["brass"], 7.0, 0.0, 226.0, 10.0, length + 4.0, 2.0)
    for z in (112.0, 146.0, 180.0):
        f.box("bar_shelf", M["stone2"], 20.0, 0.0, z, 18.0, length - 30.0, 2.5)
        f.box("bar_shelf_led", M["strip"], 27.0, 0.0, z + 2.5, 1.0, length - 34.0, 0.8, shadow=False)
        k = 0
        ly = -half + 34.0
        while ly < half - 30.0:
            f.prop("bar_bottle", ("bottle_wine", "bottle_champ", "bottle_gin")[k % 3], 20.0, ly, z + 2.5,
                   face=r.uniform(0.0, 360.0), s=r.uniform(0.9, 1.1))
            if k % 2 == 0:
                f.prop("bar_glass", ("glass_wine", "glass_rocks")[k % 2], 27.0, ly + 12.0, z + 2.5, s=0.9)
            ly += 34.0
            k += 1
    f.box("bar_body", M["granite"], 54.0, 0.0, 0.0, 64.0, length, 100.0)
    f.box("bar_counter", M["marble"], 54.0, 0.0, 100.0, 76.0, length + 6.0, 4.0)
    f.box("bar_led", M["strip"], 86.5, 0.0, 82.0, 1.0, length - 12.0, 2.0, shadow=False)
    f.rod("bar_footrail", M["brass"], (88.0, -half + 10.0, 17.0), (88.0, half - 10.0, 17.0), 2.4)
    for ly in (-half * 0.5, half * 0.5):               # brass arm pendants over the counter
        f.rod("bar_pendant_arm", M["brass"], (10.0, ly, 250.0), (36.0, ly, 250.0), 1.6)
        f.drum("bar_pendant_shade", M["brass"], 36.0, ly, 237.0, 9.0, 12.0)
        f.sphere("bar_pendant_bulb", M["glow"], 36.0, ly, 233.0, 3.2)
    n = max(2, int(length / 130.0))
    for i in range(n):
        ly = -half + 70.0 + (length - 140.0) * i / max(1, n - 1)
        f.prop("bar_stool", "stool", 118.0, ly, 0.0, face=-90.0)
    count("bar_runs")


def dining_set(f, M, r, cx, cy, top_r=42.0):
    bistro_table(f, M, cx, cy, top_r=top_r, top_z=74.0)
    for k in range(4):
        a = 45.0 + k * 90.0
        chair(f, M, cx + (top_r + 28.0) * math.cos(math.radians(a)),
              cy + (top_r + 28.0) * math.sin(math.radians(a)), face=a + 180.0,
              fabric=FABRICS[k % len(FABRICS)])
    count("dining_sets")


def plunge_pool(f, M, cx, cy, w, d, z0):
    """A raised infinity plunge pool: stone basin, dark water, LED under the coping."""
    t = 22.0
    f.box("pool_floor", M["granite"], cx, cy, z0, w, d, 8.0, shadow=False)
    for sx in (-1.0, 1.0):
        f.box("pool_wall", M["stone2"], cx + sx * (w - t) / 2.0, cy, z0 + 8.0, t, d, 24.0)
        f.box("pool_wall", M["stone2"], cx, cy + sx * (d - t) / 2.0, z0 + 8.0, w - 2.0 * t, t, 24.0)
    f.box("pool_water", M["water"], cx, cy, z0 + 22.0, w - 2.0 * t, d - 2.0 * t, 2.0, shadow=False)
    f.box("pool_cope", M["stone"], cx, cy - d / 2.0, z0 + 32.0, w + 6.0, 6.0, 3.0)
    f.box("pool_cope", M["stone"], cx, cy + d / 2.0, z0 + 32.0, w + 6.0, 6.0, 3.0)
    f.box("pool_cope", M["stone"], cx - w / 2.0, cy, z0 + 32.0, 6.0, d - 6.0, 3.0)
    f.box("pool_cope", M["stone"], cx + w / 2.0, cy, z0 + 32.0, 6.0, d - 6.0, 3.0)
    f.box("pool_led", M["strip"], cx, cy - d / 2.0 + t + 1.0, z0 + 29.0, w - 2.0 * t - 4.0, 1.0, 1.0, shadow=False)
    f.box("pool_led", M["strip"], cx, cy + d / 2.0 - t - 1.0, z0 + 29.0, w - 2.0 * t - 4.0, 1.0, 1.0, shadow=False)
    count("plunge_pools")


def pergola(f, M, cx, cy, w, d, z0, h=272.0):
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("perg_post", M["dark"], cx + sx * (w / 2.0 - 8.0), cy + sy * (d / 2.0 - 8.0), z0, 8.0, 8.0, h)
    f.box("perg_beam", M["dark"], cx, cy - d / 2.0 + 8.0, z0 + h, w, 10.0, 12.0)
    f.box("perg_beam", M["dark"], cx, cy + d / 2.0 - 8.0, z0 + h, w, 10.0, 12.0)
    f.box("perg_beam", M["dark"], cx - w / 2.0 + 8.0, cy, z0 + h + 12.0, 10.0, d, 12.0)
    f.box("perg_beam", M["dark"], cx + w / 2.0 - 8.0, cy, z0 + h + 12.0, 10.0, d, 12.0)
    n = max(2, int(w / 45.0))
    for i in range(n):                                # slats run across x and rest on both y beams
        f.box("perg_slat", M["dark"], cx, cy - d / 2.0 + 20.0 + i * (d - 40.0) / (n - 1), z0 + h + 24.0,
              w - 14.0, 6.0, 6.0)
    count("pergolas")


def glass_rail(f, M, x0, x1, y0, y1, z0, post_mat, h=102.0):
    """A frameless glass rail on brass or black posts round a roof terrace edge."""
    edges = (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)))
    for (ax, ay), (bx, by) in edges:
        ln = math.hypot(bx - ax, by - ay)
        if ln < 20.0:
            continue
        yaw = math.degrees(math.atan2(by - ay, bx - ax))
        n = max(2, int(round(ln / 160.0)))
        for k in range(n):
            t0, t1 = ln * k / float(n), ln * (k + 1) / float(n)
            px, py = ax + (bx - ax) * t0 / ln, ay + (by - ay) * t0 / ln
            f.b.box("rail_post", post_mat, px, py, f.oz + z0 + h / 2.0, 4.0, 4.0, h)
            gx, gy = ax + (bx - ax) * (t0 + t1) / 2.0 / ln, ay + (by - ay) * (t0 + t1) / 2.0 / ln
            f.b.box("rail_glass", M["rail_glass"], gx, gy, f.oz + z0 + 12.0 + (h - 14.0) / 2.0,
                    (t1 - t0) - 5.0, 1.5, h - 14.0, yaw)
        cx, cy = (ax + bx) / 2.0, (ay + by) / 2.0
        f.b.box("rail_top", post_mat, cx, cy, f.oz + z0 + h + 1.5, ln - 5.0, 5.0, 3.0, yaw)
        f.b.box("rail_led", M["strip"], cx, cy, f.oz + z0 + h + 3.5, ln - 5.0, 1.2, 1.0, yaw)
    count("glass_rails")


# ================================================================== ground frontages
def ground_cafe(f, M, r, name):
    planter_box(f, M, r, 29.0, 0.0, 28.0, 860.0, h=40.0, shrubs=3)
    for k, ly in enumerate((-225.0, 225.0)):
        bistro_table(f, M, 132.0, ly, top_r=28.0, top_z=70.0)
        chair(f, M, 132.0, ly - 54.0, face=90.0, fabric=FABRICS[(k + 1) % len(FABRICS)])
        chair(f, M, 132.0, ly + 54.0, face=-90.0, fabric=FABRICS[(k + 2) % len(FABRICS)])
        parasol(f, M, 95.0, ly, M["umbrella"] if k % 2 == 0 else M["umbrella_dark"])
    for ly in (-410.0, 410.0):
        f.drum("festoon_post", M["dark"], 195.0, ly, 0.0, 2.2, 250.0)
    string_lights(f, M, (195.0, -410.0), (195.0, 410.0), 246.0, 246.0, n=6, sag=22.0)
    sign_at(f, M, name, 40.0, 0.0, 120.0, width=150.0, size=20.0, foot=43.0)
    f.light("cafe_light", 110.0, 0.0, 238.0, 260.0, 820.0, 2700.0)
    count("cafes")


def ground_wine_bar(f, M, r, name):
    bar_run(f, M, r, 900.0)
    for ly in (-300.0, 300.0):
        f.drum("stand_table_stem", M["dark"], 170.0, ly, 0.0, 3.0, 96.0)
        f.drum("stand_table_top", M["marble"], 170.0, ly, 96.0, 24.0, 4.0)
        f.mesh("stand_glass", MESH["glass"], M["glass"], 170.0, ly, 100.0, s=0.9, sy=0.9, sz=0.9)
    sign_at(f, M, name, 11.0, 0.0, 228.0, width=190.0, size=24.0)
    f.light("wine_light_a", 96.0, -260.0, 250.0, 220.0, 620.0, 2600.0)
    f.light("wine_light_b", 96.0, 260.0, 250.0, 220.0, 620.0, 2600.0)
    count("wine_bars")


def ground_cluster(f, M, r, name):
    planter_box(f, M, r, 105.0, 0.0, 110.0, 110.0, h=45.0, palm=0.55, shrubs=2)
    bench(f, M, 105.0, -150.0, face=90.0, length=110.0)
    bench(f, M, 105.0, 150.0, face=-90.0, length=110.0)
    bench(f, M, 28.0, 0.0, face=0.0, length=110.0)
    for ly in (-115.0, 115.0):
        f.drum("side_stem", M["dark"], 182.0, ly, 0.0, 2.5, 58.0)
        f.drum("side_top", M["marble"], 182.0, ly, 58.0, 18.0, 4.0)
        f.sphere("side_candle", M["glow"], 182.0, ly, 65.0, 2.0)
    sign_at(f, M, name, 155.0, 0.0, 100.0, width=110.0, size=14.0, foot=45.0)
    f.light("cluster_light", 105.0, 0.0, 210.0, 180.0, 600.0, 2600.0)
    count("seating_clusters")


# ================================================================== interior lounge
def interior_lounge(f, M, r, W, D, name):
    hw, hd = W / 2.0, D / 2.0
    fab = M[FABRICS[0]]
    f.prop("lounge_sofa", "sofa", -hw + 140.0, 0.0, 0.0, face=0.0, mats=[M["cushion_char"]])
    fire_table(f, M, r, 30.0, 0.0, w=140.0, d=80.0)
    f.prop("lounge_chair_a", "armchair", hw - 130.0, -130.0, 0.0, face=180.0, mats=[fab])
    f.prop("lounge_chair_b", "armchair", hw - 130.0, 130.0, 0.0, face=180.0, mats=[fab])
    for sy in (-1.0, 1.0):
        planter_box(f, M, r, 0.0, sy * (hd - 70.0), 110.0, 110.0, h=44.0, palm=0.5, shrubs=1)
    for sy in (-1.0, 1.0):
        f.drum("lounge_post", M["dark"], -hw + 70.0, sy * (hd - 60.0), 0.0, 2.0, 248.0)
    string_lights(f, M, (-hw + 70.0, -(hd - 60.0)), (-hw + 70.0, hd - 60.0), 244.0, 244.0, n=6, sag=20.0)
    sign_at(f, M, name, -hw + 50.0, 0.0, 150.0, width=140.0, size=22.0, foot=0.0)
    f.light("lounge_light_a", 0.0, 0.0, 220.0, 240.0, 700.0, 2650.0)
    f.light("lounge_light_b", -hw + 90.0, 0.0, 250.0, 140.0, 420.0, 2500.0)
    count("interior_lounges")


# ================================================================== rooftop terrace
def roof_bar(f, M, r, length):
    bar_run(f, M, r, length)


def roof_terrace(f, M, r, S, name, style):
    half = S / 2.0
    big = S >= 1450.0
    fab = M[FABRICS[style % len(FABRICS)]]
    post = M["brass"] if style % 3 == 0 else M["dark"]
    f.box("roof_deck", M["stone2"], 0.0, 0.0, -DECK_TOP, S - 40.0, S - 40.0, DECK_TOP, shadow=False)
    glass_rail(f, M, -half + 30.0, half - 30.0, -half + 30.0, half - 30.0, 0.0, post)
    # the bar on the south edge, facing the terrace
    bg = f.sub(0.0, -half + 230.0, 90.0)
    roof_bar(bg, M, r, min(360.0, S - 280.0))
    sign_at(bg, M, name, 11.0, 0.0, 228.0, width=min(230.0, S - 320.0), size=26.0)
    # the lounge group round a fire table, north
    f.prop("roof_sofa", "sofa", 0.0, half - 190.0, 0.0, face=-90.0, mats=[fab])
    fire_table(f, M, r, 0.0, half - 360.0, w=150.0, d=85.0)
    dx = 160.0 if big else 140.0
    f.prop("roof_chair_w", "armchair", -dx, half - 360.0, 0.0, face=0.0, mats=[M["cushion_cream"]])
    f.prop("roof_chair_e", "armchair", dx, half - 360.0, 0.0, face=180.0, mats=[M["cushion_cream"]])
    f.drum("roof_ctable_stem", M["dark"], 0.0, half - 500.0, 0.0, 4.0, 38.0)
    f.drum("roof_ctable", M["marble"], 0.0, half - 500.0, 38.0, 34.0, 4.0)
    # pergola dining, west
    px, py = -half + (240.0 if big else 210.0), 30.0
    pw = 320.0 if big else 280.0
    pergola(f, M, px, py, pw, pw, 0.0, h=268.0)
    dining_set(f, M, r, px, py)
    # pool, east, on the bigger roofs
    if big:
        plunge_pool(f, M, half - 260.0, 40.0, 260.0, 200.0, 0.0)
    # planting at the corners
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            planter_box(f, M, r, sx * (half - 115.0), sy * (half - 115.0), 110.0, 110.0, h=44.0,
                        palm=r.uniform(0.45, 0.6), shrubs=1)
    sx = half - 180.0
    for sy in (-1.0, 1.0):
        f.drum("roof_string_post", M["dark"], sx, sy * (half - 100.0), 0.0, 2.0, 250.0)
    string_lights(f, M, (sx, -(half - 100.0)), (sx, half - 100.0), 246.0, 246.0, n=7, sag=30.0)
    f.light("roof_bar_light", 0.0, -half + 320.0, 250.0, 300.0, 800.0, 2700.0)
    f.light("roof_lounge_light", 0.0, half - 300.0, 220.0, 260.0, 700.0, 2650.0)
    f.light("roof_pergola_light", px, py, 260.0, 200.0, 520.0, 2500.0)
    if big:
        f.light("roof_pool_light", half - 260.0, 40.0, 120.0, 120.0, 420.0, 2400.0)
    count("roof_terraces")
    count("skyline_views")


# ================================================================== sites
SIDES = (("S", -90.0), ("N", 90.0), ("W", 180.0), ("E", 0.0))
ROOF_SURFACE = re.compile(r"_rooftop(_\d+)?$")
REAL_PREFIXES = ("hqk_", "bldk_", "entx_")
IGN = []


def hidden_actors():
    """Actors whose meshes are all hidden (other jobs hide old buildings and keep their collision): the roof
    traces look through them, as city_rooftops.py does."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def ground_spot(clear, x, y):
    """Ground z at (x, y) when it is street level (not a roof or an overhang), else None."""
    z = clear.ground(x, y)
    if z is None or z > G + 500.0:
        return None
    return z


def roof_at(clear, x, y):
    """(top z, label) under (x, y): the same downward trace as Clearance.ground, past World Partition HLOD
    stand-ins and hidden actors (city_rooftops.py's method)."""
    ignore = list(IGN)
    for _ in range(10):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        a = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else None
        label = a.get_actor_label() if a is not None else ""
        if a is not None and ("HLOD" in label or a.get_class().get_name().startswith("WorldPartitionHLOD")):
            ignore.append(a)
            continue
        return t[5].z, label
    return None, ""


def roof_class(label):
    """'real' for a real building's own roof slab, 'towx' for a generated tower, None for anything else (so this
    job never lands on another job's terrace deck)."""
    if label.startswith(REAL_PREFIXES) and ROOF_SURFACE.search(label):
        return "real"
    if label.startswith("towx_") and "beacon" not in label:
        return "towx"
    return None


def block_tag(label):
    """towx_B_N2_p0 -> B_N2 (the block tag inside a generated tower's label)."""
    rest = label[5:]
    return rest.split("_p")[0] if "_p" in rest else rest


def host_match(who, host, kind):
    """True when a trace hit on who is the host roof's own surface."""
    if kind == "real":
        return roof_class(who) == "real" and who[:4] == host[:4]
    return who.startswith("towx_" + block_tag(host))


def flat_roof(clear, x, y, z, r, host, kind, tol=14.0):
    """True when the host's roof is flat at z over a ring of radius r round (x, y)."""
    for k in range(9):
        if k == 0:
            px, py = x, y
        else:
            a = math.radians((k - 1) * 45.0)
            px, py = x + r * math.cos(a), y + r * math.sin(a)
        zn, who = roof_at(clear, px, py)
        if zn is None or abs(zn - z) > tol or not host_match(who, host, kind):
            return False
    return True


def roof_support(clear, x, y, z, S, host, kind):
    """Dense support grid over the venue: every sample lands on the host roof at the one height (a penthouse,
    parapet top or crane base inside the venue reads as a different height and rejects it)."""
    pts = [(x, y)]
    for i in range(-2, 3):
        for j in range(-2, 3):
            if i or j:
                pts.append((x + i * 0.2 * S, y + j * 0.2 * S))
    for k in range(8):
        a = math.radians(k * 45.0)
        pts.append((x + 0.45 * S * math.cos(a), y + 0.45 * S * math.sin(a)))
    for gx, gy in pts:
        zn, who = roof_at(clear, gx, gy)
        if zn is None or abs(zn - z) > 14.0 or not host_match(who, host, kind):
            return False
    return True


def venue_clear(clear, x0, x1, y0, y1, z, host, kind):
    """None when the venue box is free. For a generated tower only the tower's own pieces may block inside the
    4 m margin (its whole-tower bounding box covers its roof, the exception hang_rooftops.py and obs_deck.py
    make); rooftop plant and every other actor still block, and the protected areas always do."""
    why = clear.blocked_by(x0, x1, y0, y1, z + 1.0, z + 400.0, margin=400.0)
    if why is None:
        return None
    if why.startswith("protected") or why.startswith("rtopx_"):
        return why
    if kind != "towx":
        return why
    accepted = ("towx_" + block_tag(host), "towx_beacons")
    try:
        hits = clear._hits((x0, x1, y0, y1, z + 1.0, z + 400.0), 400.0)  # noqa: SLF001 - see hang_rooftops
        labels = {clear.boxes[i][1] for i in hits if clear.boxes[i][0] is not None}
    except Exception as e:  # noqa: BLE001
        return "tower exception unavailable (%s); first blocker %s" % (e, why)
    bad = sorted(lb for lb in labels if not any(lb.startswith(a) for a in accepted))
    return bad[0] if bad else None


# ------------------------------------------------------------------ street frontages
def scan_ground(clear, b, M, rng):
    cand = []
    for block in CP.blocks():
        if CP.ZONE.get(block) == "growth":
            continue
        bx0, bx1, by0, by1 = CP.block(block)
        mx, my = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
        for side, yaw in SIDES:
            if side == "E" and block.startswith("A-"):
                continue                             # the Paseo promenade is job 19's
            if side == "S":
                wx, wy = mx, by0
            elif side == "N":
                wx, wy = mx, by1
            elif side == "W":
                wx, wy = bx0, my
            else:
                wx, wy = bx1, my
            for off in (-3300.0, -2200.0, -1100.0, 0.0, 1100.0, 2200.0, 3300.0):
                ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
                tx, ty = wx + ca * 250.0 - sa * off, wy + sa * 250.0 + ca * off
                z = ground_spot(clear, tx, ty)
                if z is None:
                    continue
                za = ground_spot(clear, tx - sa * 400.0, ty + ca * 400.0)
                zb = ground_spot(clear, tx + sa * 400.0, ty - ca * 400.0)
                if za is None or zb is None or max(z, za, zb) - min(z, za, zb) > 4.0:
                    continue                         # the walk is not flat here (a kerb ramp or a step)
                z = max(z, za, zb)
                f0 = Frame(None, wx, wy, z, yaw)
                x0, x1, y0, y1 = f0.aabb(0.0, 200.0, off - 450.0, off + 450.0)
                if not (in_area(x0, y0) and in_area(x1, y1)):
                    continue
                if clear.is_clear(x0, x1, y0, y1, z + 1.0, z + 330.0, margin=10.0):
                    cand.append((block, side, off, wx, wy, z, yaw))
    rng.shuffle(cand)
    n, taken = 0, []
    for block, side, off, wx, wy, z, yaw in cand:
        if n >= MAX_GROUND:
            break
        cx = wx + math.cos(math.radians(yaw)) * 107.5
        cy = wy + math.sin(math.radians(yaw)) * 107.5
        if any(math.hypot(cx - tx, cy - ty) < 3000.0 for tx, ty in taken):
            continue
        x0, x1, y0, y1 = Frame(None, wx, wy, z, yaw).aabb(0.0, 200.0, off - 450.0, off + 450.0)
        if not clear.is_clear(x0, x1, y0, y1, z + 1.0, z + 330.0, margin=10.0,
                              what="frontage at %s %s" % (block, side)):
            continue
        f = Frame(b, wx, wy, z, yaw)
        kind = ("cafe", "wine", "cluster")[n % 3]
        name = NAMES[n % len(NAMES)]
        if kind == "cafe":
            ground_cafe(f, M, rng, name)
        elif kind == "wine":
            ground_wine_bar(f, M, rng, name)
        else:
            ground_cluster(f, M, rng, name)
        clear.claim(x0, x1, y0, y1, z + 1.0, z + 330.0)
        taken.append((cx, cy))
        log("%s on %s %s face at (%.0f,%.0f) z %.0f: %s" % (kind, block, side, cx, cy, z, name))
        n += 1
    log("street frontages: %d" % n)
    return n


# ------------------------------------------------------------------ courtyard lounges
def scan_interior(clear, b, M, rng):
    n = 0
    for block in CP.blocks():
        if n >= MAX_INTERIOR:
            break
        if CP.ZONE.get(block) == "growth":
            continue
        bx0, bx1, by0, by1 = CP.block(block)
        for fx in (0.22, 0.5, 0.78):
            for fy in (0.22, 0.5, 0.78):
                cx = bx0 + (bx1 - bx0) * fx
                cy = by0 + (by1 - by0) * fy
                z = ground_spot(clear, cx, cy)
                if z is None:
                    continue
                for S in (700.0, 600.0):
                    x0, x1, y0, y1 = cx - S / 2.0, cx + S / 2.0, cy - S / 2.0, cy + S / 2.0
                    if not clear.is_clear(x0, x1, y0, y1, z + 1.0, z + 330.0, margin=50.0):
                        continue
                    f = Frame(b, cx, cy, z, rng.choice((0.0, 90.0, 180.0, 270.0)))
                    interior_lounge(f, M, rng, S, S, NAMES[(MAX_GROUND + n) % len(NAMES)])
                    clear.claim(x0, x1, y0, y1, z + 1.0, z + 330.0)
                    log("courtyard lounge at %s (%.0f,%.0f) z %.0f: %.0f m square" % (block, cx, cy, z, S / 100.0))
                    n += 1
                    break
                if n >= MAX_INTERIOR:
                    break
            if n >= MAX_INTERIOR:
                break
    log("courtyard lounges: %d" % n)
    return n


# ------------------------------------------------------------------ rooftop terraces
def scan_roofs(clear, b, M, rng):
    best = {}
    for block in CP.blocks():
        if CP.ZONE.get(block) == "growth":
            continue
        bx0, bx1, by0, by1 = CP.block(block)
        for gx in ((bx0 + bx1) / 2.0, bx0 + 2200.0, bx1 - 2200.0):   # centre first: the most open point kept
            for gy in ((by0 + by1) / 2.0, by0 + 2200.0, by1 - 2200.0):
                if block in best:
                    continue
                z, who = roof_at(clear, gx, gy)
                if z is None or z < G + 1500.0:
                    continue
                kind = roof_class(who)
                if kind is None:
                    continue
                if not flat_roof(clear, gx, gy, z, 400.0, who, kind):
                    continue
                best[block] = (z, gx, gy, who, kind)
    cand = [(v[0], v[1], v[2], block, v[3], v[4]) for block, v in best.items()]
    cand.sort(key=lambda c: (-c[0], c[1], c[2]))
    log("host roofs at least 15 m up with a flat area: %d" % len(cand))
    n, taken, blocks = 0, [], set()
    for z, gx, gy, block, host, kind in cand:
        if n >= MAX_ROOF:
            break
        if block in blocks:
            continue
        if any(math.hypot(gx - tx, gy - ty) < 2600.0 and abs(z - tz) < 600.0 for tz, tx, ty in taken):
            continue
        for S in (1800.0, 1600.0, 1400.0, 1200.0):
            x0, x1, y0, y1 = gx - S / 2.0, gx + S / 2.0, gy - S / 2.0, gy + S / 2.0
            if not (in_area(x0, y0) and in_area(x1, y1)):
                continue
            if not roof_support(clear, gx, gy, z, S, host, kind):
                continue
            why = venue_clear(clear, x0, x1, y0, y1, z, host, kind)
            if why is not None:
                log("skip roof at (%.0f,%.0f) z %.0f: blocked by %s" % (gx, gy, z, why))
                continue
            name = NAMES[(MAX_GROUND + MAX_INTERIOR + n) % len(NAMES)]
            f = Frame(b, gx, gy, z + DECK_TOP, rng.choice((0.0, 90.0, 180.0, 270.0)))
            roof_terrace(f, M, rng, S, name, n)
            clear.claim(x0, x1, y0, y1, z + 1.0, z + 350.0)
            taken.append((z, gx, gy))
            blocks.add(block)
            log("rooftop terrace on %s at (%.0f,%.0f) z %.0f: %.0f m square, skyline view: %s" %
                (block, gx, gy, z, S / 100.0, name))
            n += 1
            break
    log("rooftop terraces: %d" % n)
    return n


# ================================================================== run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed %d old %s* actors" % (len(gone), P))
    clear = CC.Clearance(own_prefix=P, log=log)
    IGN[:] = hidden_actors()
    log("roof traces look through %d hidden actors (and HLOD stand-ins)" % len(IGN))
    build_materials()
    make_meshes()
    load_props()
    rng = random.Random(266)
    b = Batch()
    nr = scan_roofs(clear, b, M, rng)
    ni = scan_interior(clear, b, M, rng)
    ng = scan_ground(clear, b, M, rng)
    b.flush()
    spawn_texts()
    spawn_lights()
    log("photoreal pass: planter line along the street, venue check from the lot line, taller rail glass with a lit rail cap, proud sign/pool LEDs, no-shadow bar LEDs")
    log("places: %d rooftop, %d courtyard, %d street frontage" % (nr, ni, ng))
    log("built: " + (", ".join("%s %d" % (k, v) for k, v in sorted(placed.items())) or "nothing"))
    log("skipped %d clearance probes that were not clear" % clear.skipped)


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
unreal.log("HANGBUSINESS " + " | ".join(L))


