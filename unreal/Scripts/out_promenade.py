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
- Coast houses: REBUILT (see COAST DECISION below), round 2: five archetype meshes (one storey and two storey, 7-10.5 m
  wide) built from real geometry in cm: recessed windows (10 cm reveals, glass at the back, white frames with mullions,
  sills, head trim, shutters on some), a front door in a raised landing with a canopy or porch, balconies on the big
  houses, a dark stone plinth, corner trim and a floor band, a gable roof with 40 cm eaves, fascia boards, soffit and a
  ridge cap, and a chimney. Each house also gets a garden: a paved terrace and path, a low stone front wall with gate
  posts, hedge on the other three sides, two small trees and shrubs. ONE unlit material (M_Prom_House) shades them with
  the same baked sun and haze as the coast terrain and makes stucco grain and dirt, plinth blocks, roof tile courses,
  tinted reflective-looking glass and paint in the shader (colours hashed per instance; fine detail fades with distance).
  Houses face the tower. Houses whose anchor falls inside the future city grid (x -55330..-7330, y -37500..25500, from
  city_plan.py) are skipped, and so are houses within 18 m of an already placed one; both counts go in the log.

COAST DECISION below). Small gabled houses with eaves, a roof and wall colour that sit in the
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

    # --- coast houses: ONE unlit material, same baked sun + aerial haze as the coast terrain (M_Bay_Coast), but with the
    # surface detail made in the shader. The mesh carries the part id in uv.x (4 * part + 2 + u cm / 1000) and the local
    # surface coordinate in cm / 1000, so one mesh and one material give stucco, plinth stone, trim, roof tile courses,
    # reflective glass, door/shutter paint, terrace pavers, hedge and trunk. Wall, roof and paint colours come from a hash
    # of the instance position (ObjectPositionWS), so every house differs. Fine detail fades out with distance.
    coast = unreal.load_asset(COAST_MASTER)
    if coast is None:
        raise PromError(f"{COAST_MASTER} not found (run tower_city_bay.py first)")

    def cdef(name, kind, fallback):
        try:
            fn = mel.get_material_default_scalar_parameter_value if kind == "s" else mel.get_material_default_vector_parameter_value
            v = fn(coast, name)
            if kind == "v":
                return (v.r, v.g, v.b)
            return float(v)
        except Exception:  # noqa: BLE001
            return fallback
    m = new_material("M_Prom_House")
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    code = HOUSE_HLSL
    emi = custom(m, code, 3, UV=node(m, unreal.MaterialExpressionTextureCoordinate),
                 N=node(m, unreal.MaterialExpressionVertexNormalWS), WP=node(m, unreal.MaterialExpressionWorldPosition),
                 OP=node(m, unreal.MaterialExpressionObjectPositionWS), Cam=node(m, unreal.MaterialExpressionCameraPositionWS),
                 Sun=vparam(m, "SunDir", *cdef("SunDir", "v", sun_dir())),
                 HazeCol=vparam(m, "HazeColor", *cdef("HazeColor", "v", (0.33, 0.45, 0.60))),
                 HazeDist=sparam(m, "HazeDist", cdef("HazeDist", "s", 175000.0)),
                 Amb=sparam(m, "Ambient", cdef("Ambient", "s", 0.75)), SunK=sparam(m, "SunK", cdef("SunK", "s", 1.6)),
                 Gain=sparam(m, "Gain", cdef("Gain", "s", 0.72)))
    mel.connect_material_property(emi, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    mats["house"] = m
    return mats, notes


# ------------------------------------------------------------------ house shader (HLSL for the Custom node)
HOUSE_HLSL = """
#define H2(p) frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453)
float part = floor(UV.x / 4.0);
float2 L = float2(UV.x - 4.0 * part - 2.0, UV.y) * 1000.0;
float3 n = normalize(N);
float dist = length(WP - Cam);
float fd = saturate(1.0 - dist / 30000.0);
float fm = saturate(1.0 - dist / 120000.0);
float ft = saturate(1.0 - dist / 60000.0);
float hh = H2(OP.xy * 0.01);
float hh2 = frac(hh * 17.31 + 0.37);
float hh3 = frac(hh * 53.7 + 0.71);
float grain = H2(floor(L * 0.35 + part * 7.0));
float dirt = 0.5 + 0.5 * sin(L.x * 0.012 + hh * 40.0) * sin(L.y * 0.019 + hh2 * 40.0);
float3 col = float3(0.5, 0.5, 0.5);
if (part < 0.5)
{
    float3 w0 = float3(0.74, 0.70, 0.62);
    float3 w1 = float3(0.70, 0.63, 0.50);
    float3 w2 = float3(0.60, 0.57, 0.52);
    float3 w3 = float3(0.72, 0.70, 0.66);
    float3 wc = lerp(lerp(w0, w1, step(0.25, hh)), lerp(w2, w3, step(0.75, hh)), step(0.5, hh));
    float k = (0.93 + 0.14 * grain * fd + 0.07 * (1.0 - fd) * 0.5) * (0.86 + 0.18 * dirt * fm + 0.09 * (1.0 - fm));
    k *= 0.84 + 0.16 * saturate(L.y / 250.0);
    col = wc * k;
}
else if (part < 1.5)
{
    float row = floor(L.y / 35.0);
    float cell = floor(L.x / 70.0 + 0.5 * row);
    float br = 0.8 + 0.4 * H2(float2(cell, row));
    float mort = max(step(0.94, frac(L.y / 35.0)), step(0.96, frac(L.x / 70.0 + 0.5 * row)));
    col = float3(0.30, 0.29, 0.28) * lerp(1.0, br * (1.0 - 0.35 * mort), ft);
}
else if (part < 2.5)
{
    col = float3(0.80, 0.80, 0.78) * (0.93 + 0.07 * dirt);
}
else if (part < 3.5)
{
    float3 r0 = float3(0.40, 0.17, 0.10);
    float3 r1 = float3(0.16, 0.18, 0.22);
    float3 r2 = float3(0.30, 0.26, 0.23);
    float3 rc = lerp(lerp(r0, r1, step(0.4, hh2)), r2, step(0.75, hh2));
    float row = floor(L.y / 30.0);
    float t = frac(L.y / 30.0);
    float u2 = L.x / 24.0 + 0.5 * row;
    float tv = H2(float2(floor(u2), row));
    float shade = lerp(0.68, 1.0, smoothstep(0.0, 0.35, t));
    float jt = 1.0 - 0.25 * step(0.93, frac(u2));
    float detail = shade * jt * (0.85 + 0.3 * tv);
    col = rc * lerp(1.0, detail, ft) * (0.9 + 0.15 * dirt);
}
else if (part < 4.5)
{
    float streak = 0.5 + 0.5 * sin((L.x + L.y) * 0.012 + hh * 10.0);
    col = lerp(float3(0.05, 0.08, 0.11), float3(0.25, 0.42, 0.60), 0.35 + 0.4 * streak);
}
else if (part < 5.5)
{
    float3 a0 = float3(0.10, 0.22, 0.15);
    float3 a1 = float3(0.07, 0.12, 0.24);
    float3 a2 = float3(0.30, 0.07, 0.05);
    float3 a3 = float3(0.20, 0.11, 0.06);
    col = lerp(lerp(a0, a1, step(0.25, hh3)), lerp(a2, a3, step(0.75, hh3)), step(0.5, hh3));
}
else if (part < 6.5)
{
    float j = max(step(0.97, frac(L.x / 60.0)), step(0.97, frac(L.y / 60.0)));
    col = float3(0.50, 0.47, 0.42) * (1.0 - 0.3 * j * ft) * (0.92 + 0.16 * grain * fd);
}
else if (part < 7.5)
{
    float2 cq = float2(floor(WP.x / 30.0) + floor(WP.z / 30.0) * 3.1, floor(WP.y / 30.0) + floor(WP.z / 30.0) * 5.7);
    col = float3(0.035, 0.10, 0.03) * (0.7 + 0.6 * lerp(0.5, H2(cq), fm));
}
else
{
    col = float3(0.09, 0.06, 0.04);
}
float ndl = saturate(dot(n, normalize(Sun)));
col *= 0.18 * (Amb + SunK * ndl) * Gain;
float h = WP.z + 3750.0;
float f = pow(saturate((dist - 45000.0) / HazeDist), 1.3) * 0.8;
float mist = saturate(1.0 - h / 9000.0);
f = saturate(f * (0.85 + 0.3 * mist));
return lerp(col, HazeCol, f);
"""


def sun_dir():
    try:
        for a in ea.get_all_level_actors():
            if a.get_class().get_name() == "DirectionalLight":
                f = unreal.MathLibrary.conv_rotator_to_vector(a.get_actor_rotation())
                return (-f.x, -f.y, -f.z)
    except Exception:  # noqa: BLE001
        pass
    return (0.919, -0.335, 0.208)


def custom(m, code, out_n, **ins):
    """A Custom (HLSL) node with named inputs (expressions or numbers)."""
    e = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -700, _pos[0] * 20)
    _pos[0] += 1
    e.set_editor_property("code", code)
    e.set_editor_property("output_type", {1: unreal.CustomMaterialOutputType.CMOT_FLOAT1, 3: unreal.CustomMaterialOutputType.CMOT_FLOAT3}[out_n])
    lst = []
    for k in ins:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", k)
        lst.append(ci)
    e.set_editor_property("inputs", lst)
    for k, v in ins.items():
        if not mel.connect_material_expressions(v, "", e, k):
            L.append(f"custom node: input {k} did not connect")
    return e


# ------------------------------------------------------------------ generated house meshes
FLIP = True             # same winding convention as tower_city_bay.build_mesh

# part ids carried in uv.x (see HOUSE_HLSL)
WALL, PLINTH, TRIM, TILE, GLASS, PAINT, PAVER, HEDGE, DARK = range(9)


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


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


class Geo:
    """Triangles with their own vertices (hard edges). Every face takes an outward `hint` normal; the winding is fixed to
    match it, so the order of the points never matters. uv.x = 4 * part + 2 + u / 1000 cm, uv.y = v / 1000 cm, where (u, v)
    follows the dominant axis of the hint: x faces (y, z), y faces (x, z), z faces (x, y); roof slopes (roof=ridge z) use
    (x, distance down the slope)."""
    def __init__(self):
        self.v, self.uv, self.t = [], [], []

    def _uv(self, part, p, hint, roof):
        if roof is not None:
            u, v = p[0], math.hypot(p[1], p[2] - roof)
        else:
            ax = max(range(3), key=lambda i: abs(hint[i]))
            u, v = ((p[1], p[2]), (p[0], p[2]), (p[0], p[1]))[ax]
        return (4.0 * part + 2.0 + u / 1000.0, v / 1000.0)

    def q(self, part, pts, hint, roof=None):
        n = _cross(_sub(pts[1], pts[0]), _sub(pts[2], pts[0]))
        if _dot(n, hint) < 0:
            pts = [pts[0], pts[3], pts[2], pts[1]]
        i = len(self.v)
        for p in pts:
            self.v.append(p)
            self.uv.append(self._uv(part, p, hint, roof))
        self.t.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])

    def tri(self, part, pts, hint, roof=None):
        n = _cross(_sub(pts[1], pts[0]), _sub(pts[2], pts[0]))
        if _dot(n, hint) < 0:
            pts = [pts[0], pts[2], pts[1]]
        i = len(self.v)
        for p in pts:
            self.v.append(p)
            self.uv.append(self._uv(part, p, hint, roof))
        self.t.append((i, i + 1, i + 2))

    def bx(self, part, x0, x1, y0, y1, z0, z1, skip=("-z",)):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        f = {"+x": ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0)),
             "-x": ([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (-1, 0, 0)),
             "+y": ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)),
             "-y": ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)),
             "+z": ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1)),
             "-z": ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1))}
        for k, (pts, h) in f.items():
            if k not in skip:
                self.q(part, pts, h)

    def blob(self, part, cx, cy, cz, rx, rz):
        """A faceted shrub / tree crown: two rings of six, a point above and a point below."""
        ring = lambda z, r, ph: [(cx + r * math.cos(ph + k * math.pi / 3), cy + r * math.sin(ph + k * math.pi / 3), z) for k in range(6)]
        r1, r2 = ring(cz - 0.2 * rz, 0.95 * rx, 0.0), ring(cz + 0.4 * rz, 0.75 * rx, 0.3)
        bot, top = (cx, cy, cz - 0.75 * rz), (cx, cy, cz + 0.85 * rz)
        c = (cx, cy, cz)

        def out(*ps):
            return tuple(sum(p[i] for p in ps) / len(ps) - c[i] for i in range(3))
        for k in range(6):
            a, b = r1[k], r1[(k + 1) % 6]
            self.tri(part, [bot, a, b], out(bot, a, b))
            a2, b2 = r2[k], r2[(k + 1) % 6]
            self.q(part, [a, b, b2, a2], out(a, b, b2, a2))
            self.tri(part, [top, a2, b2], out(top, a2, b2))

    def build(self, name):
        return build_mesh(name, self.v, self.uv, self.t)


# Archetypes: (name, W (x, ridge direction), D (y), floors, features). Front (the door side) is local -y.
FH = 270.0                      # floor height
EAVE, SLAB = 40.0, 12.0         # eave overhang, roof slab thickness
ARCH = (
    ("a0", 700.0, 500.0, 1, ("canopy", "shutters", "chimney_l")),
    ("a1", 860.0, 580.0, 1, ("porch", "shutters", "chimney_r")),
    ("a2", 860.0, 600.0, 2, ("canopy", "shutters", "chimney_l")),
    ("a3", 1050.0, 680.0, 2, ("porch", "balcony", "chimney_r")),
    ("a4", 960.0, 640.0, 2, ("canopy", "balcony", "shutters", "chimney_l")),
)


def wall_face(g, axis, sign, c, s0, s1, z0, z1, openings):
    """A wall face on the plane axis = c, spanning s0..s1 (the other horizontal axis) and z0..z1, with rectangular openings
    [(h0, h1, zb0, zb1)] cut out. Pieces butt; the face normal is axis * sign."""
    xs = sorted({s0, s1} | {o[0] for o in openings} | {o[1] for o in openings})

    def face(sa, sb, za, zb):
        if axis == "y":
            pts, hint = [(sa, c, za), (sb, c, za), (sb, c, zb), (sa, c, zb)], (0, sign, 0)
        else:
            pts, hint = [(c, sa, za), (c, sb, za), (c, sb, zb), (c, sa, zb)], (sign, 0, 0)
        g.q(WALL, pts, hint)
    for xa, xb in zip(xs, xs[1:]):
        mid = (xa + xb) / 2
        z = z0
        for oz0, oz1 in sorted((o[2], o[3]) for o in openings if o[0] <= mid <= o[1]):
            if oz0 > z:
                face(xa, xb, z, oz0)
            z = max(z, oz1)
        if z < z1:
            face(xa, xb, z, z1)


def hbox(g, part, axis, h0, h1, c0, c1, z0, z1):
    """A box on a wall: horizontal range h0..h1 along the wall, depth range c0..c1 along the wall's normal axis."""
    if axis == "y":
        g.bx(part, h0, h1, c0, c1, z0, z1)
    else:
        g.bx(part, c0, c1, h0, h1, z0, z1)


def opening_detail(g, axis, sign, c, o, kind, shutters):
    """Recessed reveal, glass (or door leaf) 10 cm back, white frame with mullions, sill and head trim, optional shutters."""
    h0, h1, z0, z1 = o
    R = 10.0 if kind != "door" else 12.0
    cd = c - sign * R

    def pl(h, ca, cb, za, zb):                      # a quad in the plane h = const spanning depth ca..cb
        return [(h, ca, za), (h, cb, za), (h, cb, zb), (h, ca, zb)] if axis == "y" else [(ca, h, za), (cb, h, za), (cb, h, zb), (ca, h, zb)]

    def fl(z, ca, cb, ha, hb):                      # a quad at height z
        return [(ha, ca, z), (hb, ca, z), (hb, cb, z), (ha, cb, z)] if axis == "y" else [(ca, ha, z), (ca, hb, z), (cb, hb, z), (cb, ha, z)]

    def nrm(h=0.0, n=0.0, z=0.0):
        return (h, n, z) if axis == "y" else (n, h, z)
    g.q(WALL, pl(h0, c, cd, z0, z1), nrm(h=1.0))
    g.q(WALL, pl(h1, c, cd, z0, z1), nrm(h=-1.0))
    g.q(WALL, fl(z0, c, cd, h0, h1), nrm(z=1.0))
    g.q(WALL, fl(z1, c, cd, h0, h1), nrm(z=-1.0))
    # glass or door leaf at the back of the reveal
    plane = ([(h0, cd, z0), (h1, cd, z0), (h1, cd, z1), (h0, cd, z1)] if axis == "y"
             else [(cd, h0, z0), (cd, h1, z0), (cd, h1, z1), (cd, h0, z1)])
    g.q(PAINT if kind == "door" else GLASS, plane, nrm(n=sign))
    d0, d1 = sorted((cd, cd + sign * 6.0))                                  # frame: 6 cm deep, in front of the glass
    fw = 6.0
    hbox(g, TRIM, axis, h0, h0 + fw, d0, d1, z0, z1)
    hbox(g, TRIM, axis, h1 - fw, h1, d0, d1, z0, z1)
    hbox(g, TRIM, axis, h0, h1, d0, d1, z1 - fw, z1)
    hbox(g, TRIM, axis, h0, h1, d0, d1, z0, z0 + fw)
    if kind == "win":
        hm, zm = (h0 + h1) / 2, (z0 + z1) / 2
        hbox(g, TRIM, axis, hm - 2.0, hm + 2.0, d0, d1, z0, z1)
        hbox(g, TRIM, axis, h0, h1, d0, d1, zm - 2.0, zm + 2.0)
    s0_, s1_ = sorted((c, c + sign * 8.0))
    hbox(g, TRIM, axis, h0 - 8.0, h1 + 8.0, s0_, s1_, z0 - 8.0, z0)             # sill
    t0_, t1_ = sorted((c, c + sign * 4.0))
    hbox(g, TRIM, axis, h0 - 6.0, h1 + 6.0, t0_, t1_, z1, z1 + 10.0)            # head
    if shutters and kind == "win":
        sh0, sh1 = sorted((c, c + sign * 3.0))
        hbox(g, PAINT, axis, h0 - 52.0, h0 - 5.0, sh0, sh1, z0, z1)
        hbox(g, PAINT, axis, h1 + 5.0, h1 + 52.0, sh0, sh1, z0, z1)


def make_house(name, W, D, floors, feats):
    g = Geo()
    hx, hy = W / 2.0, D / 2.0
    WH = floors * FH
    base = -250.0
    # --- openings per face: ground floor z 95..235, first floor +FH; door on the front (-y)
    def win(h, f):
        return (h - 60.0, h + 60.0, f * FH + 95.0, f * FH + 235.0)
    front, back, side_r, side_l = [], [], [], []
    for f in range(floors):
        for h in (-0.3 * W, 0.3 * W):
            front.append(win(h, f))
        back.extend(win(h, f) for h in (-0.3 * W, 0.0, 0.3 * W))
        side_r.append(win(0.0, f))
        side_l.append(win(0.0, f))
    door = (-52.0, 52.0, 62.0, 245.0)
    front.append(door)
    balc = None
    if floors == 2:
        if "balcony" in feats:
            balc = (-55.0, 55.0, FH + 4.0, FH + 214.0)
            front.append(balc)
        else:
            front.append(win(0.0, 1))
    wall_face(g, "y", -1, -hy, -hx, hx, base, WH, front)
    wall_face(g, "y", 1, hy, -hx, hx, base, WH, back)
    wall_face(g, "x", 1, hx, -hy, hy, base, WH, side_r)
    wall_face(g, "x", -1, -hx, -hy, hy, base, WH, side_l)
    shut = "shutters" in feats
    for o in front:
        if o is door:
            opening_detail(g, "y", -1, -hy, o, "door", False)
        elif o is balc:
            opening_detail(g, "y", -1, -hy, o, "balc", False)
        else:
            opening_detail(g, "y", -1, -hy, o, "win", shut)
    for o in back:
        opening_detail(g, "y", 1, hy, o, "win", False)
    for o in side_r:
        opening_detail(g, "x", 1, hx, o, "win", False)
    for o in side_l:
        opening_detail(g, "x", -1, -hx, o, "win", False)
    # --- plinth (proud 4 cm), corner trim, floor band
    g.bx(PLINTH, -hx - 4, hx + 4, -hy - 4, hy + 4, base, 60.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = (hx - 14.0, hx + 3.0) if sx > 0 else (-hx - 3.0, -hx + 14.0)
            y0, y1 = (hy - 14.0, hy + 3.0) if sy > 0 else (-hy - 3.0, -hy + 14.0)
            g.bx(TRIM, x0, x1, y0, y1, 60.0, WH)
    if floors == 2 and balc is None:
        g.bx(TRIM, -hx - 3, hx + 3, -hy - 3, hy + 3, FH - 8.0, FH + 8.0)
    # --- roof: gable along x, eaves 40 cm, fascia, soffit, ridge cap
    HS = hy + EAVE
    ZE = WH + 4.0
    RZ = ZE + HS * 0.5
    X = hx + EAVE
    T = SLAB
    g.q(TILE, [(-X, HS, ZE), (X, HS, ZE), (X, 0.0, RZ), (-X, 0.0, RZ)], (0, 0.5, 1), roof=RZ)
    g.q(TILE, [(-X, -HS, ZE), (X, -HS, ZE), (X, 0.0, RZ), (-X, 0.0, RZ)], (0, -0.5, 1), roof=RZ)
    g.q(TRIM, [(-X, HS, ZE - T), (X, HS, ZE - T), (X, 0.0, RZ - T), (-X, 0.0, RZ - T)], (0, -0.5, -1))
    g.q(TRIM, [(-X, -HS, ZE - T), (X, -HS, ZE - T), (X, 0.0, RZ - T), (-X, 0.0, RZ - T)], (0, 0.5, -1))
    for sgn in (-1, 1):                                                  # barge edges at both gable ends
        for sy in (-1, 1):
            g.q(TRIM, [(sgn * X, sy * HS, ZE - T), (sgn * X, 0.0, RZ - T), (sgn * X, 0.0, RZ), (sgn * X, sy * HS, ZE)], (sgn, 0, 0))
    g.bx(TRIM, -X, X, HS, HS + 3.0, ZE - 18.0, ZE + 4.0)                 # fascia boards
    g.bx(TRIM, -X, X, -HS - 3.0, -HS, ZE - 18.0, ZE + 4.0)
    g.bx(TILE, -X, X, -13.0, 13.0, RZ - 5.0, RZ + 9.0)                   # ridge cap
    apex = RZ - T - 2.0
    g.tri(WALL, [(hx, -hy, WH), (hx, hy, WH), (hx, 0.0, apex)], (1, 0, 0))
    g.tri(WALL, [(-hx, -hy, WH), (-hx, hy, WH), (-hx, 0.0, apex)], (-1, 0, 0))
    # --- chimney
    cxp = (-0.28 if "chimney_l" in feats else 0.28) * W
    g.bx(PLINTH, cxp - 36, cxp + 36, hy * 0.25 - 36, hy * 0.25 + 36, WH, RZ + 110.0)
    g.bx(TRIM, cxp - 44, cxp + 44, hy * 0.25 - 44, hy * 0.25 + 44, RZ + 110.0, RZ + 122.0)
    # --- door: raised landing and step, canopy (and porch posts)
    g.bx(PAVER, -85.0, 85.0, -hy - 100.0, -hy - 4.0, base, 57.0)
    g.bx(PAVER, -105.0, 105.0, -hy - 150.0, -hy - 100.0, base, 28.0)
    if "canopy" in feats or "porch" in feats:
        dep = 105.0 if "porch" in feats else 80.0
        g.bx(TRIM, -115.0, 115.0, -hy - dep, -hy, 262.0, 274.0)
        g.bx(TILE, -125.0, 125.0, -hy - dep - 6.0, -hy, 274.0, 280.0)
    if "porch" in feats:
        for sx in (-1, 1):
            g.bx(TRIM, sx * 105.0 - 7, sx * 105.0 + 7, -hy - 99.0, -hy - 85.0, 57.0, 262.0)
    # --- balcony (first-floor door-window, slab, rail, balusters)
    if balc is not None:
        g.bx(TRIM, -135.0, 135.0, -hy - 95.0, -hy, FH - 16.0, FH - 2.0)
        for (x0, x1, y0, y1) in ((-135.0, 135.0, -hy - 95.0, -hy - 91.0), (-135.0, -131.0, -hy - 95.0, -hy), (131.0, 135.0, -hy - 95.0, -hy)):
            g.bx(DARK, x0, x1, y0, y1, FH + 96.0, FH + 104.0)
        for k in range(15):
            xb = -131.0 + k * 262.0 / 14
            g.bx(DARK, xb - 1.5, xb + 1.5, -hy - 94.0, -hy - 91.0, FH - 2.0, FH + 96.0)
        for sx in (-1, 1):
            for k in range(1, 5):
                yb = -hy - k * 19.0
                g.bx(DARK, sx * 133.0 - 1.5, sx * 133.0 + 1.5, yb - 1.5, yb + 1.5, FH - 2.0, FH + 96.0)
    # --- garden: terrace, path, low front wall, hedge on the other sides, trees and shrubs
    GX, GF, GB = hx + 260.0, hy + 420.0, hy + 260.0
    g.bx(PAVER, -hx, hx, -hy - 300.0, -hy - 4.0, base, 6.0)
    g.bx(PAVER, -70.0, 70.0, -GF, -hy - 300.0, base, 5.0)
    for sx in (-1, 1):
        g.bx(PLINTH, sx * 80.0 - 15.0, sx * 80.0 + 15.0, -GF - 15.0, -GF + 15.0, base, 95.0)
    g.bx(PLINTH, -GX, -80.0, -GF - 12.0, -GF + 12.0, base, 72.0)
    g.bx(PLINTH, 80.0, GX, -GF - 12.0, -GF + 12.0, base, 72.0)
    g.bx(HEDGE, -GX - 30.0, -GX + 30.0, -GF + 12.0, GB, base, 110.0)
    g.bx(HEDGE, GX - 30.0, GX + 30.0, -GF + 12.0, GB, base, 110.0)
    g.bx(HEDGE, -GX, GX, GB - 30.0, GB + 30.0, base, 110.0)
    for tx, ty in ((-hx - 130.0, -hy - 220.0), (hx + 150.0, hy * 0.2)):
        g.bx(DARK, tx - 11, tx + 11, ty - 11, ty + 11, -20.0, 175.0)
        g.blob(HEDGE, tx, ty, 285.0, 150.0, 130.0)
    for sx, sy in ((-hx - 45.0, -hy + 40.0), (hx + 45.0, -hy + 60.0), (-hx - 45.0, hy - 80.0)):
        g.blob(HEDGE, sx, sy, 38.0, 55.0, 48.0)
    return g.build("SM_Prom_House_" + name)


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
CITY_BOX = (-55330.0, -7330.0, -37500.0, 25500.0)       # city_plan.py: AXIS x range, COLS/ROWS y extent (future city grid)
MIN_SPACING = 1800.0                                     # cm between house anchors, so gardens do not overlap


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
    meshes = {a[0]: (make_house(*a), a[1], a[2]) for a in ARCH}
    kept = []
    in_city = close = 0
    for h in houses:
        x, y = h["x"], h["y"]
        if CITY_BOX[0] <= x <= CITY_BOX[1] and CITY_BOX[2] <= y <= CITY_BOX[3]:
            in_city += 1
            continue
        if any(math.hypot(x - k[0], y - k[1]) < MIN_SPACING for k in kept):
            close += 1
            continue
        kept.append((x, y))
        w, d, hh = h["sx"] * 100.0, h["sy"] * 100.0, h["sz"] * 100.0
        ground = h["z"] - hh / 2.0 + 120.0                        # old boxes were centred 120 cm under the terrain sample
        if hh < 400.0:
            name = "a0" if w < 800.0 else "a1"
        else:
            name = "a2" if w < 950.0 else ("a4" if w < 1030.0 else "a3")
        sm, aw, ad = meshes[name]
        r = math.hypot(x, y) or 1.0
        yaw = math.degrees(math.atan2(-x / r, y / r)) + rng.uniform(-25.0, 25.0)       # door side (-y) faces the tower / the bay
        xs, ys = max(0.88, min(1.2, w / aw)), max(0.88, min(1.2, d / ad))
        bt.add("house_" + name, sm, mats["house"], xform(x, y, ground, yaw, xs, ys, 1.0), False)
    L.append(f"coast houses: {len(houses)} read, {in_city} skipped inside the city grid x {CITY_BOX[0]:.0f}..{CITY_BOX[1]:.0f}, "
             f"y {CITY_BOX[2]:.0f}..{CITY_BOX[3]:.0f}, {close} skipped for overlap (< {MIN_SPACING:.0f} cm apart), {len(kept)} built")
    return len(kept)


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
