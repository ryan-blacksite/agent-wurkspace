"""Promenade detail: stone paving with joints and a border band, real stair treads, and rebuilt far-coast houses.

Job out_promenade (unreal/Jobs/SWARM.md job 13, label prefix promx_, folder Bay/PromenadeDetail). Ryan (Dec 9): "there's
still a lot of work to be done ... details are good in some places and absolute dog shit in other places. All you gotta
do is look around."  Job brief: "The waterfront promenade (west and north banks of Bay/Shore) has flat, noisy paving and
plain block steps, and the far coast shows white box houses on the hills (bay_coast_coast_house_*)."

Run in the live editor (no save step here; Bridget saves):
    py "Scripts/out_promenade.py"
Log: out_promenade.txt next to this script.

Safe to re-run: it destroys every promx_* actor first, then rebuilds. It never saves.

What it builds (Unreal cm, z up; deck top z -3700 (planks at -3699.4), ground -3800, water -3750):
- Paving (west, north, north-west and south decks of Bay/Shore): pale stone slabs 60 x 30 cm in running bond with real
  joints (colour, roughness and a world-space normal map with recessed joints), laid at z -3698.6 = 0.8 cm over the
  deck planks. A 60 cm charcoal setts border band runs along both long edges and round the free ends, with a 30 cm
  cross band every 12 m. Borders and field butt edge to edge. The water-side stone coping (z -3700..-3678), railings,
  bollards and lamps are untouched; the paving stops 0 cm short of the coping.
- Steps (the two steps down from the west, north and south decks to the plaza): on top of each existing block step a
  stone tread 4 cm thick with a 3.5 cm nosing over the riser, a dark contrast strip on the nosing, a stone riser plate
  set 0.6 cm proud of the block face, and a 3 cm dark shadow-gap strip recessed under the nosing. The deck edge gets
  the same: a nosing lip on the paving border and a riser plate with a gap strip down the wall face.
- Coast houses: REBUILT (see COAST DECISION below). Small gabled houses with eaves, a roof and wall colour that sit in the
  haze, and window bands, at every old house spot (position, yaw and footprint read from the old instances).

COAST DECISION: rebuild, not hide. The houses stand on the first slopes 430 - 700 m out. At that range an 8 m house is
13 - 20 px wide on a 1080p frame, so the roof pitch and the dark window row do read, and the old white boxes were the
one thing on those hills that looked like boxes. Without houses the hills lose their scale cue. The new houses use the
coast terrain's own unlit master (M_Bay_Coast: baked low sun on the normal plus aerial haze), so the two roof slopes
shade differently and the whole village fades into the haze exactly like the ground it stands on. Colours are muted
(cream, ochre, grey-white, blue-grey walls; terracotta, slate, warm grey roofs). Past 1 km they are just a lighter
speckle, which is the right answer there.

Hidden (not destroyed): bay_coast_coast_house_a / _b / _c (set hidden in game and in the editor). Their instance
transforms are read each run (and cached in out_promenade_source.json next to this script in case they are ever removed).
Nothing else from tower_city_bay.py is changed, moved or deleted.

New assets in /Game/Bay/PromenadeDetail: T_Prom_Paving_D / _N, T_Prom_Stone_D, M_Prom_Paving, M_Prom_Stone, M_Prom_Gap,
their MI_Prom_* instances, and the house meshes SM_Prom_HouseWall / _Roof / _Win. Needs tower_city_bay.py to have run
(M_Bay_Coast).
"""
import json
import math
import os
import random
import struct
import traceback
import zlib

import unreal

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "promx_"
FOLDER = "Bay/PromenadeDetail"
PD = "/Game/Bay/PromenadeDetail"
PROJECT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SRC = os.path.join(PROJECT, "Content", "Bay", "PromenadeDetail", "Source")
LOG = os.path.splitext(__file__)[0] + ".txt"
SRC_JSON = os.path.splitext(__file__)[0] + "_source.json"
REGEN = bool(os.environ.get("PROM_REGEN"))

CUBE, PLANE = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Plane"
COAST_MASTER = "/Game/Bay/M_Bay_Coast"
HOUSE_PREFIX = "bay_coast_coast_house_"

G = -3800.0             # plaza / landscape level
DECK = -3700.0          # boardwalk top (deck plane sits at DECK + 0.6)
PZ = DECK + 1.4         # top of the paving: 0.8 cm over the deck planks
L = []
touched = []


class PromError(Exception):
    pass


# ------------------------------------------------------------------ small helpers
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent), material slot 0."""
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    touched.append(a)
    return a


class Batch:
    """Queues instances by part (mesh + material) and turns each queue into one ISM actor."""
    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat, t, shadow=True):
        self.q.setdefault(key, (sm, mat, [], shadow))[2].append(t)

    def box(self, key, x0, x1, y0, y1, z0, z1, mat, shadow=True):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        self.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0, (x1 - x0) / 100, (y1 - y0) / 100,
                                       (z1 - z0) / 100), shadow)

    def flush(self):
        n = 0
        for key, (sm, mat, ts, shadow) in self.q.items():
            ism_actor(key, sm, mat, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n


# ------------------------------------------------------------------ textures (generated PNGs)
def _png(path, w, h, rows):
    raw = b"".join(b"\x00" + bytes(r) for r in rows)

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def _s(v):
    return int(255.0 * max(0.0, min(1.0, v)) ** (1.0 / 2.2) + 0.5)


def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


class Noise:
    """Tileable value noise on a size x size grid."""
    def __init__(self, rng, size, cells):
        self.size, self.cells = size, cells
        self.g = [[rng.random() for _ in range(cells)] for _ in range(cells)]

    def at(self, x, y):
        c = self.cells
        fx, fy = x / self.size * c, y / self.size * c
        x0, y0 = int(fx) % c, int(fy) % c
        x1, y1 = (x0 + 1) % c, (y0 + 1) % c
        tx, ty = fx - int(fx), fy - int(fy)
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        g = self.g
        return (g[y0][x0] * (1 - tx) + g[y0][x1] * tx) * (1 - ty) + (g[y1][x0] * (1 - tx) + g[y1][x1] * tx) * ty


def gen_paving(path_d, path_n, seed=7):
    """512 x 512 = 240 x 240 cm: slabs 60 x 30 cm (128 x 64 px) in running bond, 1.1 cm joints.
    Diffuse: RGB colour (alpha = low-frequency macro variation). Normal: WORLD-space vector (x, y, z) encoded 0.5 + 0.5 n,
    image column = world +x, image row = world +y, so the material needs no tangent frame (it transforms it itself)."""
    if os.path.exists(path_d) and os.path.exists(path_n) and not REGEN:
        return
    rng = random.Random(seed)
    S = 512
    nz, nz2, nz3, nzl = Noise(rng, S, 8), Noise(rng, S, 32), Noise(rng, S, 128), Noise(rng, S, 4)
    slab = {}
    height = [[0.0] * S for _ in range(S)]
    rows = []
    for y in range(S):
        r = y // 64
        off = 64 if r % 2 else 0
        jy = y % 64
        dyj = min(jy + 0.5, 64 - jy - 0.5)
        row = bytearray()
        hrow = height[y]
        for x in range(S):
            xs = (x + off) % S
            jx = xs % 128
            d = min(min(jx + 0.5, 128 - jx - 0.5), dyj)
            key = (r, xs // 128)
            sl = slab.get(key)
            if sl is None:
                sl = slab[key] = (rng.uniform(0.9, 1.1), rng.uniform(-0.03, 0.04))
            n = nz.at(x, y) * 0.5 + nz2.at(x, y) * 0.5
            gr = rng.random()
            mott = nz3.at(x, y)
            k = sl[0] * (0.88 + 0.24 * n) * (0.96 + 0.08 * gr) * (0.97 + 0.06 * mott)
            ao = 0.88 + 0.12 * sstep(1.2, 6.0, d)
            jt = 1.0 - sstep(1.0, 2.4, d)
            jc = 0.7 + 0.6 * gr
            br, bg, bb = 0.50 * (1 + sl[1]) * k * ao, 0.485 * k * ao, 0.45 * (1 - sl[1]) * k * ao
            r_, g_, b_ = br * (1 - jt) + 0.16 * jc * jt, bg * (1 - jt) + 0.15 * jc * jt, bb * (1 - jt) + 0.135 * jc * jt
            row += bytes((_s(r_), _s(g_), _s(b_), int(255 * nzl.at(x, y))))
            hrow[x] = 3.0 * sstep(0.9, 3.4, d) + 0.25 * n + 0.1 * gr
        rows.append(row)
    _png(path_d, S, S, rows)
    K = 0.7
    nrows = []
    for y in range(S):
        row = bytearray()
        hy0, hy1, hc = height[(y - 1) % S], height[(y + 1) % S], height[y]
        for x in range(S):
            gx = (hc[(x + 1) % S] - hc[(x - 1) % S]) * 0.5
            gy = (hy1[x] - hy0[x]) * 0.5
            nx, ny, nzz = -gx * K, -gy * K, 1.0
            ln = math.sqrt(nx * nx + ny * ny + nzz * nzz)
            row += bytes((int((nx / ln * 0.5 + 0.5) * 255 + 0.5), int((ny / ln * 0.5 + 0.5) * 255 + 0.5),
                          int((nzz / ln * 0.5 + 0.5) * 255 + 0.5), 255))
        nrows.append(row)
    _png(path_n, S, S, nrows)


def gen_stone(path, seed=11):
    """512 x 512 honed stone, no joints (treads, risers, nosings). Alpha = low-frequency macro variation."""
    if os.path.exists(path) and not REGEN:
        return
    rng = random.Random(seed)
    S = 512
    nz, nz2, nzl = Noise(rng, S, 8), Noise(rng, S, 64), Noise(rng, S, 4)
    rows = []
    for y in range(S):
        row = bytearray()
        for x in range(S):
            n = nz.at(x, y) * 0.5 + nz2.at(x, y) * 0.5
            gr = rng.random()
            k = 0.86 + 0.28 * n
            if gr < 0.02:
                k *= 0.55
            elif gr > 0.985:
                k *= 1.25
            row += bytes((_s(0.50 * k), _s(0.485 * k), _s(0.455 * k), int(255 * nzl.at(x, y))))
        rows.append(row)
    _png(path, S, S, rows)


def import_tex(png, name, srgb=True, vector=False):
    full = f"{PD}/{name}"
    old = unreal.load_asset(full)
    if old is not None and not REGEN:
        return old
    t = unreal.AssetImportTask()
    t.filename = os.path.join(SRC, png)
    t.destination_path, t.destination_name = PD, name
    t.automated, t.replace_existing, t.save = True, True, False
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(full)
    if tex is None:
        raise PromError(f"texture import failed: {png}")
    tex.set_editor_property("srgb", srgb)
    if vector:
        for nm in ("TC_VECTOR_DISPLACEMENTMAP", "TC_MASKS"):
            cs = getattr(unreal.TextureCompressionSettings, nm, None)
            if cs is not None:
                tex.set_editor_property("compression_settings", cs)
                break
    return tex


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
            mel.connect_material_expressions(c, "", e, "" if pin in ("Input", "VectorInput") else pin)
        elif isinstance(v, tuple):
            mel.connect_material_expressions(v[0], v[1], e, "" if pin in ("Input", "VectorInput") else pin)
        else:
            mel.connect_material_expressions(v, "", e, "" if pin in ("Input", "VectorInput") else pin)
    return e


def mask(m, src, ch):
    return node(m, unreal.MaterialExpressionComponentMask, {k: (k == ch) for k in "rgba"}, Input=src)


def const3(m, r, g, b):
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -1500, _pos[0] * 20)
    e.set_editor_property("constant", unreal.LinearColor(r, g, b, 1.0))
    _pos[0] += 1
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


def tparam(m, name, uvs, tex=None, props=None):
    e = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -1000, _pos[0] * 20)
    e.set_editor_property("parameter_name", name)
    if tex is not None:
        e.set_editor_property("texture", tex)
    for k, v in (props or {}).items():
        e.set_editor_property(k, v)
    mel.connect_material_expressions(uvs, "", e, "UVs")
    _pos[0] += 1
    return e


def new_material(name):
    m = unreal.load_asset(f"{PD}/{name}") or tools.create_asset(name, PD, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def new_mic(name, parent, scalars=None, vectors=None, textures=None):
    mi = unreal.load_asset(f"{PD}/{name}") or tools.create_asset(name, PD, unreal.MaterialInstanceConstant,
                                                                  unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", parent)
    for k, v in (scalars or {}).items():
        mel.set_material_instance_scalar_parameter_value(mi, k, v)
    for k, v in (vectors or {}).items():
        mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v, 1.0))
    for k, v in (textures or {}).items():
        mel.set_material_instance_texture_parameter_value(mi, k, v)
    mel.update_material_instance(mi)
    return mi


def world_mapping(m):
    """u, v for a surface: planar x,y on tops, wall-aligned (x or y across, -z down) on vertical faces."""
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    nrm = node(m, unreal.MaterialExpressionVertexNormalWS)
    wx, wy, wz = mask(m, wp, "r"), mask(m, wp, "g"), mask(m, wp, "b")
    ax = node(m, unreal.MaterialExpressionAbs, Input=mask(m, nrm, "r"))
    ay = node(m, unreal.MaterialExpressionAbs, Input=mask(m, nrm, "g"))
    az = node(m, unreal.MaterialExpressionAbs, Input=mask(m, nrm, "b"))
    wall_u = node(m, unreal.MaterialExpressionAdd, A=node(m, unreal.MaterialExpressionMultiply, A=wx, B=ay),
                  B=node(m, unreal.MaterialExpressionMultiply, A=wy, B=ax))
    wall_v = node(m, unreal.MaterialExpressionMultiply, A=wz, B=-1.0)
    roof = node(m, unreal.MaterialExpressionSaturate, Input=node(m, unreal.MaterialExpressionMultiply,
                                                                 A=node(m, unreal.MaterialExpressionSubtract, A=az, B=0.6), B=8.0))
    u = node(m, unreal.MaterialExpressionLinearInterpolate, A=wall_u, B=wx, Alpha=roof)
    v = node(m, unreal.MaterialExpressionLinearInterpolate, A=wall_v, B=wy, Alpha=roof)
    return node(m, unreal.MaterialExpressionAppendVector, A=u, B=v)


def build_materials():
    os.makedirs(SRC, exist_ok=True)
    gen_paving(os.path.join(SRC, "paving_d.png"), os.path.join(SRC, "paving_n.png"))
    gen_stone(os.path.join(SRC, "stone_d.png"))
    t_pd = import_tex("paving_d.png", "T_Prom_Paving_D")
    t_pn = import_tex("paving_n.png", "T_Prom_Paving_N", srgb=False, vector=True)
    t_sd = import_tex("stone_d.png", "T_Prom_Stone_D")
    mats = {}
    notes = []

    # --- paving master: flat tops only. World-planar uv, joints in the colour, roughness up in the joints, a
    # world-space normal map carried into tangent space, a second low-frequency sample so the 2.4 m tile never shows.
    m = new_material("M_Prom_Paving")
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    wxy = node(m, unreal.MaterialExpressionComponentMask, {"r": True, "g": True, "b": False, "a": False}, Input=wp)
    uv = node(m, unreal.MaterialExpressionDivide, A=wxy, B=sparam(m, "TileSize", 240.0))
    uv2 = node(m, unreal.MaterialExpressionDivide, A=wxy, B=sparam(m, "MacroSize", 1730.0))
    s1 = tparam(m, "Tex", uv, t_pd)
    s2 = tparam(m, "Tex2", uv2, t_pd)
    macro = node(m, unreal.MaterialExpressionLinearInterpolate, A=0.84, B=1.14, Alpha=(s2, "A"))
    col = node(m, unreal.MaterialExpressionMultiply, A=(s1, "RGB"), B=node(m, unreal.MaterialExpressionMultiply,
                                                                          A=vparam(m, "Tint", 1, 1, 1), B=macro))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    joint = node(m, unreal.MaterialExpressionSaturate, Input=node(m, unreal.MaterialExpressionOneMinus, Input=node(
        m, unreal.MaterialExpressionDivide, A=(s1, "R"), B=0.3)))
    mel.connect_material_property(node(m, unreal.MaterialExpressionAdd, A=sparam(m, "Rough", 0.6),
                                       B=node(m, unreal.MaterialExpressionMultiply, A=joint, B=0.3)), "", MP.MP_ROUGHNESS)
    try:
        sn = tparam(m, "Nrm", uv, t_pn, {"sampler_type": unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR})
        vec = node(m, unreal.MaterialExpressionSubtract, A=node(m, unreal.MaterialExpressionMultiply, A=(sn, "RGB"), B=2.0), B=1.0)
        vec = node(m, unreal.MaterialExpressionLinearInterpolate, A=const3(m, 0.0, 0.0, 1.0), B=vec, Alpha=sparam(m, "NormalStrength", 1.0))
        vec = node(m, unreal.MaterialExpressionNormalize, VectorInput=vec)
        tr = node(m, unreal.MaterialExpressionTransform,
                  {"transform_source_type": unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD,
                   "transform_type": unreal.MaterialVectorCoordTransform.TRANSFORM_TANGENT}, Input=vec)
        mel.connect_material_property(tr, "", MP.MP_NORMAL)
    except Exception as e:  # noqa: BLE001
        notes.append(f"paving normal map not connected ({e}); paving shows colour and roughness only")
    mel.recompile_material(m)
    paving = m

    # --- stone master: vertical-aware world mapping (treads, risers, nosings), honed, no normal map
    m = new_material("M_Prom_Stone")
    uvw = node(m, unreal.MaterialExpressionDivide, A=world_mapping(m), B=sparam(m, "TileSize", 160.0))
    uvm = node(m, unreal.MaterialExpressionDivide, A=world_mapping(m), B=sparam(m, "MacroSize", 1100.0))
    s1 = tparam(m, "Tex", uvw, t_sd)
    s2 = tparam(m, "Tex2", uvm, t_sd)
    macro = node(m, unreal.MaterialExpressionLinearInterpolate, A=0.88, B=1.1, Alpha=(s2, "A"))
    mel.connect_material_property(node(m, unreal.MaterialExpressionMultiply, A=(s1, "RGB"), B=node(
        m, unreal.MaterialExpressionMultiply, A=vparam(m, "Tint", 1, 1, 1), B=macro)), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(sparam(m, "Rough", 0.55), "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    stone = m

    m = new_material("M_Prom_Gap")
    mel.connect_material_property(const3(m, 0.012, 0.012, 0.013), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(node(m, unreal.MaterialExpressionConstant, {"r": 0.9}), "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    mats["gap"] = m

    pt = {"Tex": t_pd, "Tex2": t_pd, "Nrm": t_pn}
    mats["field"] = new_mic("MI_Prom_PavingField", paving, {"TileSize": 240.0, "Rough": 0.6, "NormalStrength": 1.0},
                            {"Tint": (1.0, 1.0, 1.0)}, pt)
    mats["border"] = new_mic("MI_Prom_PavingBorder", paving, {"TileSize": 120.0, "Rough": 0.52, "NormalStrength": 1.0},
                             {"Tint": (0.5, 0.51, 0.54)}, pt)
    st = {"Tex": t_sd, "Tex2": t_sd}
    mats["tread"] = new_mic("MI_Prom_Tread", stone, {"TileSize": 160.0, "Rough": 0.55}, {"Tint": (1.06, 1.06, 1.06)}, st)
    mats["riser"] = new_mic("MI_Prom_Riser", stone, {"TileSize": 160.0, "Rough": 0.65}, {"Tint": (0.84, 0.84, 0.85)}, st)
    mats["edge"] = new_mic("MI_Prom_NosingStrip", stone, {"TileSize": 160.0, "Rough": 0.5}, {"Tint": (0.28, 0.28, 0.3)}, st)

    # --- coast houses: instances of the terrain's own unlit master (baked sun + aerial haze), flat colour
    coast = unreal.load_asset(COAST_MASTER)
    if coast is None:
        raise PromError(f"{COAST_MASTER} not found (run tower_city_bay.py first)")
    walls = (("cream", (0.66, 0.62, 0.55)), ("ochre", (0.60, 0.54, 0.44)), ("white", (0.62, 0.64, 0.66)), ("blue", (0.52, 0.58, 0.66)))
    roofs = (("terracotta", (0.36, 0.20, 0.15)), ("slate", (0.20, 0.22, 0.26)), ("warm", (0.30, 0.28, 0.26)))
    mats["hwall"] = [(n, new_mic(f"MI_Prom_HouseWall_{n}", coast, {"Flat": 1.0}, {"FlatColor": c})) for n, c in walls]
    mats["hroof"] = [(n, new_mic(f"MI_Prom_HouseRoof_{n}", coast, {"Flat": 1.0}, {"FlatColor": c})) for n, c in roofs]
    mats["hwin"] = new_mic("MI_Prom_HouseWindow", coast, {"Flat": 1.0}, {"FlatColor": (0.05, 0.07, 0.10)})
    return mats, notes


# ------------------------------------------------------------------ generated house meshes
FLIP = True             # same winding convention as tower_city_bay.build_mesh


def build_mesh(name, verts, uvs, tris):
    path = f"{PD}/{name}"
    sm = unreal.load_asset(path) or tools.create_asset(name, PD, unreal.StaticMesh, None)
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
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    return sm


class Geo:
    """Triangles with their own vertices (hard edges). A face looks the way (b - a) x (c - a) points."""
    def __init__(self):
        self.v, self.t = [], []

    def quad(self, a, b, c, d):
        i = len(self.v)
        self.v.extend((a, b, c, d))
        self.t.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])

    def tri(self, a, b, c):
        i = len(self.v)
        self.v.extend((a, b, c))
        self.t.append((i, i + 1, i + 2))

    def box(self, x0, x1, y0, y1, z0, z1):
        p = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            self.quad(*(p[q] for q in f))

    def build(self, name):
        return build_mesh(name, self.v, [(0.0, 0.0)] * len(self.v), self.t)


# Unit house: 1 x 1 footprint centred on the origin, base at z 0, 1.0 tall; scaled per instance by (w, d, H) cm.
# Ridge runs along x. Walls to ZW, a gable roof with eaves over them to ZR.
ZW, ZR, ZE, RT = 0.60, 1.0, 0.585, 0.02      # wall top, ridge, eave edge (top), roof slab thickness
OW, OX = 0.56, 0.54                           # roof half-width across (eaves), half-length along (barge overhang)


def house_wall():
    g = Geo()
    g.box(-0.5, 0.5, -0.5, 0.5, 0.0, ZW)
    apex = ZR - RT - 0.005
    g.tri((0.5, -0.5, ZW), (0.5, 0.5, ZW), (0.5, 0.0, apex))          # gable ends, normal +x
    g.tri((-0.5, -0.5, ZW), (-0.5, 0.0, apex), (-0.5, 0.5, ZW))       # normal -x
    return g


def house_roof():
    g = Geo()
    X = OX
    # top slopes
    g.quad((-X, OW, ZE), (-X, 0.0, ZR), (X, 0.0, ZR), (X, OW, ZE))                      # +y slope, normal +y +z
    g.quad((-X, -OW, ZE), (X, -OW, ZE), (X, 0.0, ZR), (-X, 0.0, ZR))                    # -y slope
    # undersides (face down)
    t = RT
    g.quad((-X, OW, ZE - t), (X, OW, ZE - t), (X, 0.0, ZR - t), (-X, 0.0, ZR - t))
    g.quad((-X, -OW, ZE - t), (-X, 0.0, ZR - t), (X, 0.0, ZR - t), (X, -OW, ZE - t))
    # eave edges
    g.quad((-X, OW, ZE - t), (-X, OW, ZE), (X, OW, ZE), (X, OW, ZE - t))                # +y
    g.quad((-X, -OW, ZE - t), (X, -OW, ZE - t), (X, -OW, ZE), (-X, -OW, ZE))            # -y
    # barge edges at the two ends (thin chevrons)
    g.quad((X, OW, ZE - t), (X, OW, ZE), (X, 0.0, ZR), (X, 0.0, ZR - t))                # +x, +y half
    g.quad((X, -OW, ZE - t), (X, 0.0, ZR - t), (X, 0.0, ZR), (X, -OW, ZE))              # +x, -y half
    g.quad((-X, OW, ZE - t), (-X, 0.0, ZR - t), (-X, 0.0, ZR), (-X, OW, ZE))            # -x, +y half
    g.quad((-X, -OW, ZE - t), (-X, -OW, ZE), (-X, 0.0, ZR), (-X, 0.0, ZR - t))          # -x, -y half
    return g


def house_win():
    g = Geo()
    e = 0.0015
    z0, z1 = 0.32, 0.50
    for i in range(4):                                  # long faces: four windows each
        cx = -0.375 + i * 0.25
        x0, x1 = cx - 0.07, cx + 0.07
        g.quad((x0, 0.5 + e, z0), (x0, 0.5 + e, z1), (x1, 0.5 + e, z1), (x1, 0.5 + e, z0))      # +y
        g.quad((x0, -0.5 - e, z0), (x1, -0.5 - e, z0), (x1, -0.5 - e, z1), (x0, -0.5 - e, z1))  # -y
    for cy in (-0.2, 0.2):                              # short faces: two windows each
        y0, y1 = cy - 0.09, cy + 0.09
        g.quad((0.5 + e, y0, z0), (0.5 + e, y1, z0), (0.5 + e, y1, z1), (0.5 + e, y0, z1))      # +x
        g.quad((-0.5 - e, y0, z0), (-0.5 - e, y0, z1), (-0.5 - e, y1, z1), (-0.5 - e, y1, z0))  # -x
    return g


# ------------------------------------------------------------------ paving
BW = 60.0       # border band width
TB = 30.0       # cross band width
TS = 1200.0     # cross band spacing


def pave_bank(bt, mats, axis, field_s, field_t, borders):
    """A paved strip: field slabs between cross bands over (along range field_s, lateral range field_t), plus border pieces
    [(s0, s1, t0, t1), ...]. axis 'x': along = x, lateral = y; axis 'y': along = y, lateral = x. All at PZ, butting."""
    def put(key, s0, s1, t0, t1):
        if s1 - s0 < 0.5 or t1 - t0 < 0.5:
            return 0
        if axis == "x":
            cx, cy, sx, sy = (s0 + s1) / 2, (t0 + t1) / 2, s1 - s0, t1 - t0
        else:
            cx, cy, sx, sy = (t0 + t1) / 2, (s0 + s1) / 2, t1 - t0, s1 - s0
        bt.add("pave_" + key, PLANE, mats[key], xform(cx, cy, PZ, 0.0, sx / 100, sy / 100, 1.0), False)
        return 1
    n = 0
    for b in borders:
        n += put("border", *b)
    f0, f1 = field_s
    t0, t1 = field_t
    cuts = []
    p = f0 + TS * 0.5
    while p + TB < f1 - 300.0:
        cuts.append(p)
        p += TS
    s = f0
    for c in cuts:
        n += put("field", s, c, t0, t1)
        n += put("border", c, c + TB, t0, t1)
        s = c + TB
    n += put("field", s, f1, t0, t1)
    return n


def build_paving(bt, mats):
    n = 0
    # west deck: x 5600..6440 (coping 6440..6500), y -9900 .. 5660 field; the water-side border runs on to y 6440
    n += pave_bank(bt, mats, "y", (-9840.0, 5660.0), (5660.0, 6380.0), [
        (-9900.0, -9840.0, 5600.0, 6440.0),            # free-end cap
        (-9840.0, 5660.0, 5600.0, 5660.0),             # land-side border
        (-9840.0, 6440.0, 6380.0, 6440.0)])            # water-side border (also the north deck's east end)
    # north deck: y 5600..6440 (coping 6440..6500), x -3290 .. 6380 (the west deck's border closes the east end)
    n += pave_bank(bt, mats, "x", (-3230.0, 6380.0), (5660.0, 6380.0), [
        (-3290.0, -3230.0, 5600.0, 6440.0),            # west end cap
        (-3230.0, 5600.0, 5600.0, 5660.0),             # land-side border
        (-3230.0, 6380.0, 6380.0, 6440.0)])            # water-side border
    # north-west deck: x -3290..-2560 (coping -2560..-2500), y 6500 .. 30000
    n += pave_bank(bt, mats, "y", (6560.0, 29940.0), (-3230.0, -2620.0), [
        (6500.0, 6560.0, -3290.0, -2560.0), (29940.0, 30000.0, -3290.0, -2560.0),
        (6560.0, 29940.0, -3290.0, -3230.0), (6560.0, 29940.0, -2620.0, -2560.0)])
    # south deck: y -9900..-9060 (coping -9060..-9000), x 6500 .. 24000
    n += pave_bank(bt, mats, "x", (6560.0, 23940.0), (-9840.0, -9120.0), [
        (6500.0, 6560.0, -9900.0, -9060.0), (23940.0, 24000.0, -9900.0, -9060.0),
        (6560.0, 23940.0, -9900.0, -9840.0), (6560.0, 23940.0, -9120.0, -9060.0)])
    return n


# ------------------------------------------------------------------ steps
NOSE = 3.5      # nosing overhang past the riser
TREAD = 4.0     # tread slab thickness
RISER = 0.6     # riser plate thickness (proud of the block face)
GAP = 3.0       # shadow-gap strip height under the nosing


def sbox(bt, key, axis, mat, s0, s1, t0, t1, z0, z1, shadow=True):
    if axis == "x":
        bt.box(key, s0, s1, t0, t1, z0, z1, mat, shadow)
    else:
        bt.box(key, t0, t1, s0, s1, z0, z1, mat, shadow)


def build_steps(bt, mats):
    """Existing block steps (tower_city_bay.shore): two per bank, 80 cm deep, tops at DECK-33 and DECK-66, going down
    towards -along. Treads, nosings, riser plates and gap strips go on the blocks; nothing is moved or removed."""
    banks = (("west", "x", 5600.0, lambda k: (-9900.0, 5600.0), (-9900.0, 5600.0)),
             ("north", "y", 5600.0, lambda k: (-2500.0, 5600.0 - 80.0 * (k + 1)), (-3290.0, 5600.0)),
             ("south", "y", -9900.0, lambda k: (6500.0, 24000.0), (6500.0, 24000.0)))
    n = 0
    for name, axis, a_top, lat, lip in banks:
        for k in (0, 1):
            zt = DECK - 33.0 * (k + 1)
            a_hi, a_lo = a_top - 80.0 * k, a_top - 80.0 * (k + 1)
            t0, t1 = lat(k)
            below = (DECK - 66.0 + TREAD) if k == 0 else G
            sbox(bt, "step_tread", axis, mats["tread"], a_lo - NOSE, a_hi, t0, t1, zt, zt + TREAD)
            sbox(bt, "step_nosing_strip", axis, mats["edge"], a_lo - NOSE, a_lo - 1.0, t0, t1, zt + TREAD, zt + TREAD + 0.5, False)
            sbox(bt, "step_riser", axis, mats["riser"], a_lo - RISER, a_lo, t0, t1, below - 1.0, zt - GAP)
            sbox(bt, "step_gap", axis, mats["gap"], a_lo - 0.1, a_lo, t0, t1, zt - GAP, zt)
            n += 4
        # the deck edge: nosing lip butting the paving border (same top), riser plate on the wall face, dark gap under it
        zt0 = DECK - 33.0 + TREAD                       # top of the first tread
        sbox(bt, "deck_nosing", axis, mats["edge"], a_top - NOSE, a_top, lip[0], lip[1], DECK - TREAD, PZ)
        r0, r1 = lip[0], lip[1]
        if name == "north":
            r0 = -2500.0                                    # no steps (and no block below the wall) west of x -2500
        sbox(bt, "deck_riser", axis, mats["riser"], a_top - RISER, a_top, r0, r1, zt0, DECK - TREAD - GAP)
        sbox(bt, "deck_gap", axis, mats["gap"], a_top - 0.1, a_top, lip[0], lip[1], DECK - TREAD - GAP, DECK - TREAD)
        n += 3
    return n


# ------------------------------------------------------------------ coast houses
def read_house_sources(actors):
    srcs = [a for a in actors if a.get_actor_label().startswith(HOUSE_PREFIX)]
    out = []
    for a in srcs:
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                out.append({"x": t.translation.x, "y": t.translation.y, "z": t.translation.z,
                            "sx": t.scale3d.x, "sy": t.scale3d.y, "sz": t.scale3d.z, "yaw": t.rotation.rotator().yaw})
    return srcs, out


def build_houses(bt, mats, houses):
    rng = random.Random(21)
    combos = ((0, 0), (0, 1), (1, 0), (2, 1), (2, 0), (3, 1), (1, 2), (3, 2))
    walls = {i: [] for i in range(len(mats["hwall"]))}
    roofs = {i: [] for i in range(len(mats["hroof"]))}
    wins = []
    for h in houses:
        w, d, hh = h["sx"] * 100.0, h["sy"] * 100.0, h["sz"] * 100.0
        ground = h["z"] - hh / 2.0 + 120.0                        # old boxes were centred 120 cm under the terrain sample
        wi, ri = rng.choice(combos)
        t = xform(h["x"], h["y"], ground - 100.0, h["yaw"], w, d, hh * 1.2)
        walls[wi].append(t)
        roofs[ri].append(t)
        wins.append(t)
    sw = house_wall().build("SM_Prom_HouseWall")
    sr = house_roof().build("SM_Prom_HouseRoof")
    sn = house_win().build("SM_Prom_HouseWin")
    for i, (nm, mi) in enumerate(mats["hwall"]):
        for t in walls[i]:
            bt.add(f"house_wall_{nm}", sw, mi, t, False)
    for i, (nm, mi) in enumerate(mats["hroof"]):
        for t in roofs[i]:
            bt.add(f"house_roof_{nm}", sr, mi, t, False)
    for t in wins:
        bt.add("house_windows", sn, mats["hwin"], t, False)
    return len(houses)


# ------------------------------------------------------------------ run
def run():
    actors = list(ea.get_all_level_actors())
    mine = [a for a in actors if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    L.append(f"destroyed {len(mine)} earlier {P}* actors")

    srcs, houses = read_house_sources(actors)
    if srcs and houses:
        try:
            with open(SRC_JSON, "w", encoding="utf-8") as f:
                json.dump(houses, f)
        except OSError as e:  # noqa: BLE001
            L.append(f"could not cache house transforms: {e}")
    elif os.path.isfile(SRC_JSON):
        with open(SRC_JSON, encoding="utf-8") as f:
            houses = json.load(f)
        L.append(f"old coast house actors gone; read {len(houses)} houses from {SRC_JSON}")
    else:
        raise PromError(f"PROM_SOURCE_MISSING: no {HOUSE_PREFIX}* actors and no {SRC_JSON} (run tower_city_bay.py first)")
    L.append(f"coast houses: {len(houses)} instances read from {len(srcs)} old actors")

    mats, notes = build_materials()
    L.extend(notes)
    bt = Batch()
    npave = build_paving(bt, mats)
    nstep = build_steps(bt, mats)
    nh = build_houses(bt, mats, houses)
    k, n = bt.flush()
    L.append(f"built {n} instances in {k} instanced actors: {npave} paving pieces, {nstep} step pieces, {nh} houses")

    for a in srcs:                                              # hide, do not destroy
        a.set_actor_hidden_in_game(True)
        a.set_is_temporarily_hidden_in_editor(True)
    L.append("hidden: " + ", ".join(sorted(a.get_actor_label() for a in srcs)))
    L.append(f"actors touched this run: {len(touched)}")


try:
    run()
except Exception as e:  # noqa: BLE001
    L.append(f"FAILED: {e}")
    L.append(traceback.format_exc())
    unreal.log_error("MCPPROM " + " | ".join(L))
else:
    unreal.log("MCPPROM " + " | ".join(L))
try:
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
except OSError as e:  # noqa: BLE001
    unreal.log_error(f"MCPPROM could not write {LOG}: {e}")
