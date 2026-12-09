"""A city and an ocean bay around the tower, for the view out of Ryan's office (floor 10, the +x/+y corner).

Ryan: "I want to be able to see the ocean out of my office window."

Run in the live editor (no save step here: whoever reviews the result saves it):
    py "Scripts/tower_city_bay.py"
Safe to re-run: it destroys every bay_* actor first, then rebuilds. It also destroys the old cartoon background towers
(ext_tower0..6 and their ext_towerN_crown caps, folder Exterior/City) that this replaces. It touches nothing else (no
tower, plaza, street, palms, interiors, sun, sky or landscape).

Layout (Unreal cm, z up; ground / plaza / the landscape top are all z -3800, so the water sits 20 cm above them):
- The bay is every water plane (Bay/Water): A = x >= 6500, y >= -9000 and B = -2500 <= x <= 6500, y >= 6500, running 4 km
  out so the horizon is open sea. The level's own landscape hills, 350 m+ away, poke through it as the far coast.
- Shore (Bay/Shore): a raised boardwalk deck with a railing and stairs down to the land, a stone sea wall, a promenade
  with palms, a bayfront lawn, two piers with moored boats, a rock beach strip, a far-shore peninsula with a skyline.
- City (Bay/City): ~70 lots on a 48 m grid west and south of the tower with podium + tower + setback + roof plant, all on
  one world-aligned facade material (curtain wall / dark glass / concrete / stone / brick) with per-building tint.
  The street-side (-x) view from the street is kept clear: nothing stands between x -9800 and the street.
- Textures are generated here as PNGs into Content/Bay/Source and imported to /Game/Bay/Textures; materials in /Game/Bay.
"""
import math
import os
import random
import struct
import sys
import zlib

import unreal

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []
touched = []
P = "bay_"
FOLDER = "Bay"
CUBE, CYL, PLANE, SPHERE = ("/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder", "/Engine/BasicShapes/Plane",
                            "/Engine/BasicShapes/Sphere")
GAME = "/Game/Bay"
MATS = GAME
TEXD = GAME + "/Textures"
PROJECT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SRC = os.path.join(PROJECT, "Content", "Bay", "Source")

G = -3800.0            # plaza / landscape level
GZ = -3799.3           # my ground planes (0.7 cm over the landscape, under the existing plaza pavers at -3798.5)
WZ = -3780.0           # water surface
DECK = -3700.0         # boardwalk top
BASE = -4400.0         # bottom of every building (buried)
FAR = 400000.0         # how far out the water runs

# ------------------------------------------------------------------ actor helpers
def tag(a, label, folder):
    a.set_actor_label(P + label)
    a.set_folder_path(f"{FOLDER}/{folder}")
    a.tags = []
    try:
        a.static_mesh_component.set_mobility(unreal.ComponentMobility.STATIC)
    except Exception:  # noqa: BLE001
        pass
    touched.append(a)
    return a


def _spawn(path, x, y, z, sx, sy, sz, mat, yaw=0.0):
    a = ea.spawn_actor_from_object(unreal.load_asset(path), unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_scale3d(unreal.Vector(sx, sy, sz))
    a.static_mesh_component.set_material(0, mat)
    return a


def box(label, x0, x1, y0, y1, z0, z1, mat, folder, yaw=0.0):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    return tag(_spawn(CUBE, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, (x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100, mat, yaw),
               label, folder)


def cyl(label, x, y, z0, z1, r, mat, folder):
    return tag(_spawn(CYL, x, y, (z0 + z1) / 2, r / 50, r / 50, (z1 - z0) / 100, mat), label, folder)


def ellipsoid(label, x, y, z, rx, ry, rz, mat, folder, yaw=0.0):
    return tag(_spawn(SPHERE, x, y, z, rx / 50, ry / 50, rz / 50, mat, yaw), label, folder)


def rect(label, x0, x1, y0, y1, z, mat, folder):
    """A horizontal plane facing up."""
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1))
    return tag(_spawn(PLANE, (x0 + x1) / 2, (y0 + y1) / 2, z, (x1 - x0) / 100, (y1 - y0) / 100, 1.0, mat), label, folder)


def mesh(path, label, x, y, z, yaw, folder, scale=1.0):
    a = ea.spawn_actor_from_object(unreal.load_asset(path), unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    return tag(a, label, folder)


# ------------------------------------------------------------------ PNG / texture generation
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


def gen_facade(path, kind, seed):
    """512 x 1024 = 4 panes across x 4 floors (600 x 1600 cm). RGB colour, alpha 255 = frame / solid wall, 0 = glass."""
    if os.path.exists(path) and not os.environ.get("BAY_REGEN"):
        return
    rng = random.Random(seed)
    W, H = 512, 1024
    nz = Noise(rng, 512, 32)
    pv = [[rng.uniform(0.8, 1.2) for _ in range(4)] for _ in range(4)]
    blind = [[rng.random() < 0.13 for _ in range(4)] for _ in range(4)]
    blind_h = [[rng.uniform(0.3, 1.0) for _ in range(4)] for _ in range(4)]
    stain = [rng.uniform(0.85, 1.0) for _ in range(4)]
    rows = []
    for y in range(H):
        fl, fy = y // 256, y % 256
        row = bytearray()
        for x in range(W):
            col, fx = x // 128, x % 128
            n = nz.at(x, y)
            a = 0
            if kind in ("glass", "dark"):
                if kind == "glass":
                    glass, span, mull = (0.045, 0.085, 0.105), (0.02, 0.035, 0.04), (0.40, 0.41, 0.42)
                else:
                    glass, span, mull = (0.012, 0.018, 0.026), (0.008, 0.01, 0.012), (0.035, 0.036, 0.04)
                if fx < 3 or fx >= 125 or fy < 4:
                    r, g, b = mull; a = 255
                elif fy >= 186:
                    k = 0.8 + 0.4 * n
                    r, g, b = span[0] * k, span[1] * k, span[2] * k; a = 110
                else:
                    k = pv[fl][col] * (1.25 - 0.5 * fy / 186.0) * (0.9 + 0.2 * n)
                    r, g, b = glass[0] * k, glass[1] * k, glass[2] * k
                    if blind[fl][col] and fy > 186 * (1 - blind_h[fl][col]):
                        r, g, b = 0.30 * (0.8 + 0.3 * n), 0.27 * (0.8 + 0.3 * n), 0.22 * (0.8 + 0.3 * n)
            elif kind == "concrete":
                base = (0.34, 0.335, 0.32)
                k = (0.8 + 0.4 * n) * (stain[col] if fy > 200 else 1.0)
                win = 70 <= fy < 190 and 14 <= fx < 114
                if win:
                    edge = fy < 74 or fy >= 186 or fx < 18 or fx >= 110
                    if edge:
                        r, g, b = base[0] * 0.55, base[1] * 0.55, base[2] * 0.55; a = 255
                    else:
                        gk = pv[fl][col] * (1.2 - 0.5 * (fy - 74) / 112.0)
                        r, g, b = 0.03 * gk, 0.05 * gk, 0.065 * gk
                        if blind[fl][col]:
                            r, g, b = 0.28, 0.26, 0.22
                else:
                    r, g, b = base[0] * k, base[1] * k, base[2] * k; a = 255
            elif kind == "stone":
                base = (0.46, 0.39, 0.29)
                k = (0.82 + 0.36 * n) * (stain[col] if fy > 210 else 1.0)
                win = 52 <= fy < 206 and 30 <= fx < 98
                if win:
                    sill = fy >= 196 or fy < 58 or fx < 35 or fx >= 93
                    if sill:
                        r, g, b = base[0] * 0.5, base[1] * 0.5, base[2] * 0.5; a = 255
                    else:
                        gk = pv[fl][col] * (1.2 - 0.5 * (fy - 58) / 138.0)
                        r, g, b = 0.028 * gk, 0.045 * gk, 0.06 * gk
                        if fy in (130, 131):
                            r, g, b = base[0] * 0.5, base[1] * 0.5, base[2] * 0.5; a = 255
                        if blind[fl][col]:
                            r, g, b = 0.26, 0.23, 0.18
                else:
                    line = 1.0 - (0.18 if (fy % 32) < 2 else 0.0)
                    r, g, b = base[0] * k * line, base[1] * k * line, base[2] * k * line; a = 255
            else:  # brick
                course = y // 6
                off = 9 if course % 2 else 0
                mortar = (y % 6) == 0 or ((x + off) % 19) == 0
                bk = 0.65 + 0.7 * rng.random()
                win = 58 <= fy < 200 and 26 <= fx < 102
                if win:
                    frame = fy < 64 or fy >= 192 or fx < 32 or fx >= 96 or fy in (126, 127) or fx in (63, 64)
                    if frame:
                        r, g, b = 0.45, 0.43, 0.38; a = 255
                    else:
                        gk = pv[fl][col] * (1.2 - 0.5 * (fy - 64) / 128.0)
                        r, g, b = 0.025 * gk, 0.04 * gk, 0.05 * gk
                        if blind[fl][col]:
                            r, g, b = 0.30, 0.27, 0.23
                elif mortar:
                    r, g, b = 0.27, 0.25, 0.22; a = 255
                else:
                    kk = bk * (0.85 + 0.3 * n)
                    r, g, b = 0.20 * kk, 0.075 * kk, 0.05 * kk; a = 255
            row += bytes((_s(r), _s(g), _s(b), a))
        rows.append(row)
    _png(path, W, H, rows)


def gen_ground(path, kind, seed):
    if os.path.exists(path) and not os.environ.get("BAY_REGEN"):
        return
    rng = random.Random(seed)
    S = 256
    nz = Noise(rng, S, 8)
    nz2 = Noise(rng, S, 32)
    plank_col = [rng.uniform(0.7, 1.25) for _ in range(S // 16)]
    block_col = {}
    rows = []
    for y in range(S):
        row = bytearray()
        for x in range(S):
            n = nz.at(x, y) * 0.5 + nz2.at(x, y) * 0.5
            gr = rng.random()
            if kind == "pave":
                joint = (x % 64) < 2 or (y % 64) < 2
                t = ((x // 64) * 7 + (y // 64) * 13) % 5
                k = (0.82 + 0.36 * n) * (0.94 + 0.03 * t) * (0.94 + 0.12 * gr)
                v = 0.10 if joint else 0.30 * k
                r, g, b = v, v * 0.99, v * 0.97
            elif kind == "asphalt":
                k = 0.6 + 0.9 * (n * 0.5 + gr * 0.5)
                r, g, b = 0.034 * k, 0.034 * k, 0.036 * k
            elif kind == "wood":
                p = y // 16
                grain = 0.9 + 0.2 * nz2.at(x * 0.1, y)
                joint = (y % 16) < 1 or ((x + p * 70) % 128) < 1
                k = plank_col[p % len(plank_col)] * grain
                v = 0.3 if joint else 1.0
                r, g, b = 0.25 * k * v, 0.15 * k * v, 0.08 * k * v
            elif kind == "wall":
                rowi = y // 64
                off = 64 if rowi % 2 else 0
                mortar = (y % 64) < 3 or ((x + off) % 128) < 3
                key = (rowi, ((x + off) // 128))
                if key not in block_col:
                    block_col[key] = rng.uniform(0.75, 1.2)
                k = block_col[key] * (0.85 + 0.3 * n)
                v = 0.09 if mortar else 0.21 * k
                r, g, b = v, v, v * 1.02
            elif kind == "gravel":
                k = 0.5 + 1.0 * (gr * 0.6 + n * 0.4)
                r, g, b = 0.16 * k, 0.15 * k, 0.14 * k
            elif kind == "grass":
                k = 0.6 + 0.8 * (gr * 0.5 + n * 0.5)
                r, g, b = 0.05 * k, 0.12 * k, 0.03 * k
            elif kind == "concrete":
                k = 0.75 + 0.5 * n
                r, g, b = 0.27 * k, 0.27 * k, 0.26 * k
            else:  # rock
                k = 0.4 + 1.2 * (n * 0.7 + gr * 0.3)
                r, g, b = 0.13 * k, 0.125 * k, 0.12 * k
            row += bytes((_s(r), _s(g), _s(b), 255))
        rows.append(row)
    _png(path, S, S, rows)


def import_tex(png, name, srgb=True):
    t = unreal.AssetImportTask()
    t.filename = os.path.join(SRC, png)
    t.destination_path, t.destination_name = TEXD, name
    t.automated, t.replace_existing, t.save = True, True, False
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(f"{TEXD}/{name}")
    tex.set_editor_property("srgb", srgb)
    return tex


# ------------------------------------------------------------------ material graph helpers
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


def mask(m, src, ch, out=""):
    props = {k: (k == ch) for k in "rgba"}
    return node(m, unreal.MaterialExpressionComponentMask, props, Input=(src, out) if out else src)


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


def tparam(m, name, uvs, tex=None):
    e = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -1000, _pos[0] * 20)
    e.set_editor_property("parameter_name", name)
    if tex is not None:
        e.set_editor_property("texture", tex)
    mel.connect_material_expressions(uvs, "", e, "UVs")
    _pos[0] += 1
    return e


def new_material(name, path=MATS):
    m = unreal.load_asset(f"{path}/{name}") or tools.create_asset(name, path, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def new_mic(name, parent, scalars=None, vectors=None, textures=None):
    mi = unreal.load_asset(f"{MATS}/{name}") or tools.create_asset(name, MATS, unreal.MaterialInstanceConstant,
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


def world_mapping(m, tile):
    """u, v for a surface: planar x,y on floors and roofs, wall-aligned (x or y across, -z down) on vertical faces.
    Returns (uv, absNz)."""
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
    uv = node(m, unreal.MaterialExpressionAppendVector, A=u, B=v)
    return uv, roof, wp, wx, wy, wz


def build_materials():
    os.makedirs(SRC, exist_ok=True)
    tex = {}
    specs = [("T_Bay_GlassA", "glass", 1, "facade_glass.png"), ("T_Bay_GlassDark", "dark", 2, "facade_dark.png"),
             ("T_Bay_Concrete", "concrete", 3, "facade_concrete.png"), ("T_Bay_Stone", "stone", 4, "facade_stone.png"),
             ("T_Bay_Brick", "brick", 5, "facade_brick.png")]
    for name, kind, seed, fn in specs:
        gen_facade(os.path.join(SRC, fn), kind, seed)
        tex[kind] = import_tex(fn, name)
    for name, kind, seed in [("T_Bay_Pave", "pave", 11), ("T_Bay_Asphalt", "asphalt", 12), ("T_Bay_Wood", "wood", 13),
                             ("T_Bay_Wall", "wall", 14), ("T_Bay_Gravel", "gravel", 15), ("T_Bay_Grass", "grass", 16),
                             ("T_Bay_ConcreteG", "concrete", 17), ("T_Bay_Rock", "rock", 18)]:
        fn = f"ground_{kind}.png"
        gen_ground(os.path.join(SRC, fn), kind, seed)
        tex[kind + "_g"] = import_tex(fn, name)

    # --- facade master: world-aligned so any box gets the right pane size, per-building tint from its position
    m = new_material("M_Bay_Facade")
    uv, roof, wp, wx, wy, wz = world_mapping(m, 1.0)
    tw, th = sparam(m, "TileW", 600.0), sparam(m, "TileH", 1600.0)
    # re-derive uv with the tile size: world_mapping gave raw cm, so divide
    uvd = node(m, unreal.MaterialExpressionDivide, A=uv, B=node(m, unreal.MaterialExpressionAppendVector, A=tw, B=th))
    ft = tparam(m, "FacadeTex", uvd, tex["glass"])
    roof_uv = node(m, unreal.MaterialExpressionDivide, A=node(m, unreal.MaterialExpressionAppendVector, A=wx, B=wy), B=300.0)
    rt = tparam(m, "RoofTex", roof_uv, tex["gravel_g"])
    obj = node(m, unreal.MaterialExpressionObjectPositionWS)
    ox, oy = mask(m, obj, "r"), mask(m, obj, "g")
    h1 = node(m, unreal.MaterialExpressionFrac, Input=node(m, unreal.MaterialExpressionMultiply, A=node(
        m, unreal.MaterialExpressionSine, Input=node(m, unreal.MaterialExpressionAdd, A=node(
            m, unreal.MaterialExpressionMultiply, A=ox, B=12.9898), B=node(m, unreal.MaterialExpressionMultiply, A=oy, B=78.233))),
        B=43758.5453))
    h2 = node(m, unreal.MaterialExpressionFrac, Input=node(m, unreal.MaterialExpressionMultiply, A=h1, B=7.31))
    tint = node(m, unreal.MaterialExpressionLinearInterpolate, A=vparam(m, "TintA", 1, 1, 1), B=vparam(m, "TintB", 1, 1, 1), Alpha=h1)
    bright = node(m, unreal.MaterialExpressionLinearInterpolate, A=0.8, B=1.2, Alpha=h2)
    fac_rgb = node(m, unreal.MaterialExpressionMultiply, A=node(m, unreal.MaterialExpressionMultiply, A=(ft, "RGB"), B=tint), B=bright)
    roof_rgb = node(m, unreal.MaterialExpressionMultiply, A=(rt, "RGB"), B=vparam(m, "RoofColor", 1, 1, 1))
    mel.connect_material_property(node(m, unreal.MaterialExpressionLinearInterpolate, A=fac_rgb, B=roof_rgb, Alpha=roof), "", MP.MP_BASE_COLOR)
    a = (ft, "A")
    rough_f = node(m, unreal.MaterialExpressionLinearInterpolate, A=sparam(m, "GlassRough", 0.05), B=0.6, Alpha=a)
    mel.connect_material_property(node(m, unreal.MaterialExpressionLinearInterpolate, A=rough_f, B=0.9, Alpha=roof), "", MP.MP_ROUGHNESS)
    metal = node(m, unreal.MaterialExpressionMultiply, A=node(m, unreal.MaterialExpressionMultiply, A=a, B=sparam(m, "FrameMetal", 0.5)),
                 B=node(m, unreal.MaterialExpressionOneMinus, Input=roof))
    mel.connect_material_property(metal, "", MP.MP_METALLIC)
    # a soft sky tint on the glass (stands in for the sky reflection the far field does not trace): bluer higher up
    skyk = node(m, unreal.MaterialExpressionSaturate, Input=node(m, unreal.MaterialExpressionDivide, A=node(
        m, unreal.MaterialExpressionAdd, A=wz, B=3800.0), B=18000.0))
    sky = node(m, unreal.MaterialExpressionLinearInterpolate, A=const3(m, 0.05, 0.07, 0.085), B=const3(m, 0.16, 0.26, 0.38), Alpha=skyk)
    glow = node(m, unreal.MaterialExpressionMultiply, A=node(m, unreal.MaterialExpressionMultiply, A=sky, B=node(
        m, unreal.MaterialExpressionOneMinus, Input=a)), B=node(m, unreal.MaterialExpressionMultiply, A=sparam(m, "SkyGlow", 0.2),
                                                                B=node(m, unreal.MaterialExpressionOneMinus, Input=roof)))
    mel.connect_material_property(glow, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    fac = m

    def fm(name, kind, tintA, tintB, tw_=600.0, th_=1600.0, rough=0.05, roofc=(0.6, 0.6, 0.6)):
        return new_mic(name, fac, {"TileW": tw_, "TileH": th_, "GlassRough": rough, "FrameMetal": 0.5 if kind in ("glass", "dark") else 0.0},
                       {"TintA": tintA, "TintB": tintB, "RoofColor": roofc}, {"FacadeTex": tex[kind], "RoofTex": tex["gravel_g"]})
    mats = {
        "glass_blue": fm("MI_Bay_GlassBlue", "glass", (0.85, 1.0, 1.12), (1.0, 1.1, 1.2)),
        "glass_green": fm("MI_Bay_GlassGreen", "glass", (0.8, 1.15, 1.0), (0.95, 1.25, 1.05)),
        "glass_bronze": fm("MI_Bay_GlassBronze", "glass", (1.5, 1.05, 0.7), (1.8, 1.25, 0.8)),
        "glass_gray": fm("MI_Bay_GlassGray", "glass", (1.0, 1.05, 1.1), (1.3, 1.3, 1.3)),
        "dark": fm("MI_Bay_DarkGlass", "dark", (1.0, 1.0, 1.1), (1.6, 1.6, 1.8)),
        "concrete": fm("MI_Bay_Concrete", "concrete", (0.9, 0.9, 0.9), (1.15, 1.1, 1.05), rough=0.04),
        "stone": fm("MI_Bay_Stone", "stone", (0.85, 0.85, 0.85), (1.2, 1.1, 1.0), rough=0.04),
        "brick": fm("MI_Bay_Brick", "brick", (0.8, 0.8, 0.8), (1.4, 1.2, 1.1), rough=0.04),
    }

    # --- world-aligned surface master (paving, asphalt, wood, wall, grass, rock)
    m = new_material("M_Bay_Surface")
    uv, roof, wp, wx, wy, wz = world_mapping(m, 1.0)
    uvd = node(m, unreal.MaterialExpressionDivide, A=uv, B=sparam(m, "TileSize", 240.0))
    st = tparam(m, "Tex", uvd, tex["pave_g"])
    mel.connect_material_property(node(m, unreal.MaterialExpressionMultiply, A=(st, "RGB"), B=vparam(m, "Tint", 1, 1, 1)), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(sparam(m, "Rough", 0.6), "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    sur = m

    def sm(name, tk, tile, rough=0.6, tint=(1, 1, 1)):
        return new_mic(name, sur, {"TileSize": tile, "Rough": rough}, {"Tint": tint}, {"Tex": tex[tk + "_g"]})
    mats["pave"] = sm("MI_Bay_Pave", "pave", 256.0, 0.45)
    mats["pave_light"] = sm("MI_Bay_PaveLight", "concrete", 300.0, 0.5, (1.4, 1.4, 1.4))
    mats["asphalt"] = sm("MI_Bay_Asphalt", "asphalt", 400.0, 0.7)
    mats["wood"] = sm("MI_Bay_Boardwalk", "wood", 200.0, 0.55)
    mats["wall"] = sm("MI_Bay_SeaWall", "wall", 320.0, 0.8)
    mats["grass"] = sm("MI_Bay_Lawn", "grass", 180.0, 0.9)
    mats["rock"] = sm("MI_Bay_Rock", "rock", 220.0, 0.85)
    mats["gravel"] = sm("MI_Bay_Gravel", "gravel", 160.0, 0.95)

    def flat(name, rgb, rough, metal=0.0):
        m = new_material(name)
        mel.connect_material_property(const3(m, *rgb), "", MP.MP_BASE_COLOR)
        mel.connect_material_property(node(m, unreal.MaterialExpressionConstant, {"r": rough}), "", MP.MP_ROUGHNESS)
        mel.connect_material_property(node(m, unreal.MaterialExpressionConstant, {"r": metal}), "", MP.MP_METALLIC)
        mel.recompile_material(m)
        return m
    mats["steel"] = flat("M_Bay_Steel", (0.18, 0.19, 0.2), 0.35, 1.0)
    mats["white"] = flat("M_Bay_BoatWhite", (0.7, 0.72, 0.75), 0.12)
    mats["boat_glass"] = flat("M_Bay_BoatGlass", (0.01, 0.015, 0.02), 0.04)
    mats["hull_dark"] = flat("M_Bay_ShipHull", (0.12, 0.02, 0.02), 0.5)
    mats["blue_c"] = flat("M_Bay_ContainerBlue", (0.03, 0.08, 0.2), 0.5, 0.3)
    mats["red_c"] = flat("M_Bay_ContainerRed", (0.3, 0.04, 0.03), 0.5, 0.3)
    mats["gray_c"] = flat("M_Bay_ContainerGray", (0.25, 0.26, 0.26), 0.5, 0.3)
    mats["plant"] = flat("M_Bay_RoofPlant", (0.36, 0.37, 0.38), 0.55, 0.6)

    # --- water: opaque, glossy dark teal, three scales of the Water plugin's tiling normal map, sky reflected by Lumen
    m = new_material("M_Bay_Water")
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    xy = node(m, unreal.MaterialExpressionComponentMask, {"r": True, "g": True, "b": False, "a": False}, Input=wp)
    time = node(m, unreal.MaterialExpressionTime)
    n1t = unreal.load_asset("/Water/Textures/Normals/T_Water_TilingNormal_Waves_02")
    n2t = n1t

    def wave(tx, scale, sx, sy, w):
        uvp = node(m, unreal.MaterialExpressionPanner, {"speed_x": sx, "speed_y": sy},
                   Coordinate=node(m, unreal.MaterialExpressionMultiply, A=xy, B=1.0 / scale), Time=time)
        s = node(m, unreal.MaterialExpressionTextureSample, {"texture": tx, "sampler_type": unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL}, UVs=uvp)
        return node(m, unreal.MaterialExpressionMultiply, A=node(m, unreal.MaterialExpressionComponentMask,
                                                                   {"r": True, "g": True, "b": False, "a": False}, Input=(s, "RGB")), B=w)
    pd = node(m, unreal.MaterialExpressionPixelDepth)
    fade = node(m, unreal.MaterialExpressionSaturate, Input=node(m, unreal.MaterialExpressionOneMinus, Input=node(
        m, unreal.MaterialExpressionDivide, A=pd, B=90000.0)))
    r1 = wave(n1t, 5200.0, 0.002, 0.001, 0.26)
    r2 = wave(n2t, 1500.0, -0.004, 0.003, 0.14)
    r3 = node(m, unreal.MaterialExpressionMultiply, A=wave(n2t, 420.0, 0.006, -0.007, 0.07), B=fade)
    tot = node(m, unreal.MaterialExpressionAdd, A=node(m, unreal.MaterialExpressionAdd, A=r1, B=r2), B=r3)
    nrm = node(m, unreal.MaterialExpressionNormalize, VectorInput=node(m, unreal.MaterialExpressionAppendVector, A=tot, B=1.0))
    mel.connect_material_property(nrm, "", MP.MP_NORMAL)
    mel.connect_material_property(const3(m, 0.005, 0.03, 0.042), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(node(m, unreal.MaterialExpressionAdd, A=0.025, B=node(
        m, unreal.MaterialExpressionMultiply, A=node(m, unreal.MaterialExpressionSaturate, Input=node(
            m, unreal.MaterialExpressionDivide, A=pd, B=600000.0)), B=0.25)), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const3(m, 0.0, 0.004, 0.0065), "", MP.MP_EMISSIVE_COLOR)
    mel.connect_material_property(node(m, unreal.MaterialExpressionConstant, {"r": 0.8}), "", MP.MP_SPECULAR)
    mel.recompile_material(m)
    mats["water"] = m
    L.append(f"materials: {len(mats)}, textures: {len(tex)}")
    return mats


# ------------------------------------------------------------------ geometry
def overlap(a, b, pad=0.0):
    return not (a[1] + pad < b[0] or b[1] + pad < a[0] or a[3] + pad < b[2] or b[3] + pad < a[2])


BIG = 1.0e7
TOWER = (-6200.0, 6900.0, -3900.0, 6900.0)           # tower, plaza, waterfront plaza
STREETBOX = (-5800.0, -3000.0, -BIG, BIG)            # the street
PARK = (-3000.0, 6400.0, -12400.0, -3900.0)          # bayfront lawn south of the plaza
WATER_A = (6500.0, FAR, -9000.0, FAR)
WATER_B = (-2500.0, 6500.0, 6500.0, FAR)
WATER_AM = (6100.0, BIG, -9400.0, BIG)               # water plus its deck, as an exclusion
WATER_BM = (-3400.0, BIG, 6000.0, BIG)
FAR_E = (24000.0, 36000.0, -9000.0, 8000.0)          # far-shore peninsulas
FAR_N = (-2500.0, 5000.0, 24000.0, 36000.0)
RES = [TOWER, STREETBOX, PARK, WATER_AM, WATER_BM, FAR_E, FAR_N]


def clip(a0, a1, cuts):
    """Remove intervals from [a0, a1]; returns the pieces."""
    pieces = [(a0, a1)]
    for c0, c1 in cuts:
        out = []
        for p0, p1 in pieces:
            if c1 <= p0 or c0 >= p1:
                out.append((p0, p1))
            else:
                if c0 > p0:
                    out.append((p0, c0))
                if c1 < p1:
                    out.append((c1, p1))
        pieces = out
    return [(p0, p1) for p0, p1 in pieces if p1 - p0 > 200]


def roof_plant(rng, k, cx, cy, w, d, zt, mats, folder):
    n = rng.randint(1, 3)
    for i in range(n):
        bw, bd, bh = rng.uniform(w * 0.15, w * 0.35), rng.uniform(d * 0.15, d * 0.35), rng.uniform(250, 500)
        bx, by = cx + rng.uniform(-w * 0.3, w * 0.3), cy + rng.uniform(-d * 0.3, d * 0.3)
        box(f"b{k}_plant{i}", bx - bw / 2, bx + bw / 2, by - bd / 2, by + bd / 2, zt, zt + bh, mats["plant"], folder)
    if rng.random() < 0.55:
        cyl(f"b{k}_mast", cx + rng.uniform(-w * 0.2, w * 0.2), cy + rng.uniform(-d * 0.2, d * 0.2), zt, zt + rng.uniform(500, 2200), 25, mats["steel"], folder)


def building(k, cx, cy, w, d, storeys, mats, rng, folder="City"):
    H = storeys * 400.0
    zt = G + H
    low = ["brick", "stone", "concrete"]
    tall = ["glass_blue", "glass_green", "glass_bronze", "glass_gray", "dark", "glass_blue", "glass_gray"]
    if storeys <= 14:
        box(f"b{k}_body", cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, BASE, zt, mats[rng.choice(low + ["glass_gray"])], folder)
        roof_plant(rng, k, cx, cy, w, d, zt, mats, folder)
        return
    ph = min(H * 0.45, rng.choice([1200.0, 1600.0, 2000.0, 2800.0]))
    box(f"b{k}_podium", cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, BASE, G + ph, mats[rng.choice(low)], folder)
    r = rng.uniform(0.62, 0.88)
    tw_, td_ = w * r, d * r
    tx, ty = cx + rng.uniform(-1, 1) * (w - tw_) * 0.45, cy + rng.uniform(-1, 1) * (d - td_) * 0.45
    tmat = mats[rng.choice(tall)]
    z1 = G + H * rng.uniform(0.72, 0.88)
    box(f"b{k}_tower", tx - tw_ / 2, tx + tw_ / 2, ty - td_ / 2, ty + td_ / 2, G + ph - 5, z1, tmat, folder)
    sw, sd = tw_ * rng.uniform(0.6, 0.85), td_ * rng.uniform(0.6, 0.85)
    sx, sy = tx + rng.uniform(-1, 1) * (tw_ - sw) * 0.4, ty + rng.uniform(-1, 1) * (td_ - sd) * 0.4
    smat = tmat if rng.random() < 0.6 else mats[rng.choice(tall)]
    box(f"b{k}_upper", sx - sw / 2, sx + sw / 2, sy - sd / 2, sy + sd / 2, z1 - 5, zt, smat, folder)
    roof_plant(rng, k, sx, sy, sw, sd, zt, mats, folder)
    # roof of the podium
    box(f"b{k}_podium_roof_plant", cx + w * 0.3 - 150, cx + w * 0.3 + 150, cy - d * 0.3, cy - d * 0.3 + 400, G + ph, G + ph + 220, mats["plant"], folder)


def city(mats):
    rng = random.Random(7)
    lots = []
    for i in range(-9, 8):
        cx = -8400.0 + 4800.0 * i
        for j in range(-8, 8):
            cy = 4800.0 * j
            lot = (cx - 1900, cx + 1900, cy - 1900, cy + 1900)
            dist = math.hypot(cx, cy)
            if dist > 36000 or any(overlap(lot, r_, 300) for r_ in RES):
                continue
            if lot[1] > -9800 and abs(cy + 400) < max(0.0, (max(cx, -9000.0) + 9000.0)) * 1.0 + 3000:
                continue
            if dist > 26000 and rng.random() < 0.4:
                continue
            if rng.random() < 0.08:
                continue
            lots.append((cx, cy, dist))
    n = 0
    for cx, cy, dist in lots:
        near = dist < 14000
        top = 22 if near else 58
        storeys = int(min(top, max(7, rng.gauss(24 if not near else 14, 14))))
        if rng.random() < 0.18:
            storeys = rng.randint(6, 12)
        if dist > 20000 and storeys < 20 and rng.random() < 0.7:
            storeys += rng.randint(8, 22)
        w, d = rng.uniform(2600, 3500), rng.uniform(2600, 3500)
        ox, oy = rng.uniform(-150, 150), rng.uniform(-150, 150)
        if storeys <= 10 and rng.random() < 0.5:   # two smaller buildings on the lot
            building(n, cx - 900 + ox, cy + oy, w * 0.5, d * 0.9, storeys, mats, rng)
            building(n + 500, cx + 900 + ox, cy + oy, w * 0.5, d * 0.9, rng.randint(5, 14), mats, rng)
        else:
            building(n, cx + ox, cy + oy, w, d, storeys, mats, rng)
        n += 1
    L.append(f"city: {n} lots")
    return n


def roads(mats):
    n = 0
    for i in range(-9, 8):
        x = -8400.0 + 4800.0 * i + 2400.0
        for p0, p1 in clip(-36000.0, 36000.0, [(r_[2], r_[3]) for r_ in RES if r_[0] - 600 < x < r_[1] + 600]):
            rect(f"road_x{n}", x - 600, x + 600, p0, p1, -3798.6, mats["asphalt"], "Ground")
            n += 1
    for j in range(-8, 8):
        y = 4800.0 * j + 2400.0
        for p0, p1 in clip(-52000.0, 36000.0, [(r_[0], r_[1]) for r_ in RES if r_[2] - 600 < y < r_[3] + 600]):
            rect(f"road_y{n}", p0, p1, y - 600, y + 600, -3798.6, mats["asphalt"], "Ground")
            n += 1
    rect("road_bay_drive", 6100.0, 24000.0, -11900.0, -10300.0, -3798.6, mats["asphalt"], "Ground")
    L.append(f"roads: {n + 1}")


def ground(mats):
    folder = "Ground"
    rect("ground_west", -52000.0, -5560.0, -40000.0, 40000.0, GZ, mats["pave"], folder)
    rect("ground_mid", -3290.0, 6500.0, -40000.0, 6500.0, GZ, mats["pave"], folder)
    rect("ground_south", 6500.0, 30000.0, -40000.0, -9000.0, GZ, mats["pave"], folder)
    rect("ground_nw", -3290.0, -2500.0, 6500.0, 40000.0, GZ, mats["pave"], folder)
    # waterfront plaza beside the tower and the bayfront lawn
    rect("plaza_east", 1560.0, 5600.0, -3400.0, 5600.0, -3799.0, mats["pave_light"], folder)
    rect("plaza_north", -2500.0, 1560.0, 3400.0, 5600.0, -3799.0, mats["pave_light"], folder)
    rect("plaza_gap", -3000.0, 5600.0, -3900.0, -3400.0, -3799.0, mats["pave_light"], folder)
    rect("lawn", -3000.0, 5600.0, -12400.0, -3900.0, -3799.0, mats["grass"], folder)
    rect("lawn_north", -3290.0, -2500.0, 5600.0, 30000.0, -3799.0, mats["grass"], folder)
    L.append("ground planes and lawn")


def water(mats):
    folder = "Water"
    rect("water_A", WATER_A[0], WATER_A[1], WATER_A[2], WATER_A[3], WZ, mats["water"], folder)
    rect("water_B", WATER_B[0], WATER_B[1], WATER_B[2], WATER_B[3], WZ, mats["water"], folder)
    L.append("water: 2 planes out to 4 km")


def railing(label, x0, y0, x1, y1, z, mats, folder, step=300.0):
    """Posts every `step` along a straight line plus two rails."""
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(length // step))
    for i in range(n + 1):
        t = i / n
        cyl(f"{label}_post{i}", x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, z + 105, 3.5, mats["steel"], folder)
    for hz in (95.0, 55.0):
        if abs(x1 - x0) > abs(y1 - y0):
            box(f"{label}_rail{int(hz)}", x0, x1, y0 - 2.5, y0 + 2.5, z + hz, z + hz + 4, mats["steel"], folder)
        else:
            box(f"{label}_rail{int(hz)}", x0 - 2.5, x0 + 2.5, y0, y1, z + hz, z + hz + 4, mats["steel"], folder)


def shore(mats):
    f = "Shore"
    # each bank: a stone sea wall block down into the water, a plank deck on top, and 2 steps down to the land
    banks = {"west": (5600, 6500, -9900, 6500), "north": (-3290, 5600, 5600, 6500), "nw": (-3290, -2500, 6500, 30000),
             "south": (6500, 24000, -9900, -9000)}
    for nm, (x0, x1, y0, y1) in banks.items():
        box(f"wall_{nm}", x0, x1, y0, y1, -3950, DECK, mats["wall"], f)
        rect(f"deck_{nm}", x0, x1, y0, y1, DECK + 0.6, mats["wood"], f)
    for k, z in enumerate((DECK - 33, DECK - 66)):
        o = 80 * (k + 1)
        box(f"steps_west{k}", 5600 - o, 5600 - o + 80, -9900, 5600, G, z, mats["pave_light"], f)
        box(f"steps_north{k}", -2500, 5600 - o, 5600 - o, 5600 - o + 80, G, z, mats["pave_light"], f)
        box(f"steps_south{k}", 6500, 24000, -9900 - o, -9900 - o + 80, G, z, mats["pave_light"], f)
    # railings along the water edges
    railing("rail_west", 6485, -9900, 6485, 6485, DECK, mats, f)
    railing("rail_north", -2500, 6485, 6485, 6485, DECK, mats, f)
    railing("rail_nw", -2515, 6500, -2515, 12000, DECK, mats, f)
    railing("rail_south", 6500, -9015, 24000, -9015, DECK, mats, f)
    # palms along the promenade
    palm = "/Game/Exterior/Props/SM_ext_palm"
    rng = random.Random(3)
    k = 0
    for y in range(-8200, 5400, 780):
        mesh(palm, f"palm_w{k}", 5300.0, float(y), G, rng.uniform(0, 360), f, rng.uniform(0.95, 1.2)); k += 1
    for x in range(-2000, 5200, 780):
        mesh(palm, f"palm_n{k}", float(x), 5350.0, G, rng.uniform(0, 360), f, rng.uniform(0.95, 1.2)); k += 1
    for x in range(7000, 23000, 900):
        mesh(palm, f"palm_s{k}", float(x), -10400.0, G, rng.uniform(0, 360), f, rng.uniform(0.95, 1.2)); k += 1
    # rock beach strip by the west deck's south end
    for i in range(70):
        x = 6560 + rng.uniform(0, 380) + (i % 7) * 20
        y = rng.uniform(-9900, -6200)
        s = rng.uniform(40, 130)
        ellipsoid(f"rock{i}", x, y, WZ - 5, s * rng.uniform(0.9, 1.6), s * rng.uniform(0.9, 1.5), s * rng.uniform(0.5, 0.9), mats["rock"], f, rng.uniform(0, 180))
    # piers
    for name, py, ln in (("pier1", 1700.0, 4200.0), ("pier2", -4300.0, 3400.0)):
        box(f"{name}_deck", 6500, 6500 + ln, py - 200, py + 200, DECK - 25, DECK, mats["wood"], f)
        for i in range(0, int(ln // 500) + 1):
            for yy in (py - 190, py + 190):
                cyl(f"{name}_pile{i}_{int(yy)}", 6600 + i * 500, yy, -4100, DECK - 25, 14, mats["steel"], f)
        railing(f"{name}_rail_a", 6500, py - 195, 6500 + ln, py - 195, DECK, mats, f, 400)
        railing(f"{name}_rail_b", 6500, py + 195, 6500 + ln, py + 195, DECK, mats, f, 400)
    L.append("shore: decks, sea walls, steps, railings, palms, rocks, piers")


def boat(label, x, y, yaw, length, mats, folder="Boats", cabin=True):
    r = length / 2
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    ellipsoid(f"{label}_hull", x - c * r * 0.15, y - s * r * 0.15, WZ + r * 0.02, r * 0.85, r * 0.27, r * 0.15, mats["white"], folder, yaw)
    ellipsoid(f"{label}_bow", x + c * r * 0.62, y + s * r * 0.62, WZ + r * 0.07, r * 0.45, r * 0.15, r * 0.11, mats["white"], folder, yaw)
    ellipsoid(f"{label}_stripe", x - c * r * 0.15, y - s * r * 0.15, WZ + r * 0.04, r * 0.86, r * 0.275, r * 0.045, mats["boat_glass"], folder, yaw)
    if cabin:
        cx, cy = x - c * r * 0.25, y - s * r * 0.25
        box(f"{label}_cabin", cx - r * 0.3, cx + r * 0.3, cy - r * 0.15, cy + r * 0.15, WZ + r * 0.12, WZ + r * 0.3, mats["white"], folder, yaw)
        box(f"{label}_glass", cx - r * 0.1, cx + r * 0.32, cy - r * 0.155, cy + r * 0.155, WZ + r * 0.18, WZ + r * 0.26, mats["boat_glass"], folder, yaw)
        box(f"{label}_top", cx - r * 0.32, cx + r * 0.2, cy - r * 0.16, cy + r * 0.16, WZ + r * 0.3, WZ + r * 0.33, mats["white"], folder, yaw)


def boats(mats):
    rng = random.Random(5)
    for i, (x, y, yaw, ln) in enumerate([(7000, 2000, 0, 1300), (7900, 1400, 0, 900), (8800, 2000, 0, 1100), (7300, -4500, 0, 1500),
                                         (8400, -3800, 0, 800), (9300, -4700, 0, 1000), (10500, 6900, 90, 1200),
                                         (13000, 3500, 40, 2200), (16500, -2500, 75, 1800), (19000, 11000, 20, 2600)]):
        boat(f"boat{i}", x, y, yaw, ln, mats)
    # a cargo ship out in the bay mouth
    sx, sy, yaw = 60000.0, 42000.0, 28.0
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    box("ship_hull", sx - 16000, sx + 16000, sy - 2200, sy + 2200, WZ - 300, WZ + 1500, mats["hull_dark"], "Boats", yaw)
    for r_ in range(3):
        for q in range(14):
            lx = -13000 + q * 1900
            ox, oy = sx + c * lx - s * (r_ - 1) * 1250, sy + s * lx + c * (r_ - 1) * 1250
            hh = rng.choice((0, 1, 1, 2))
            mat = rng.choice([mats["blue_c"], mats["red_c"], mats["gray_c"]])
            box(f"ship_cont{r_}_{q}", ox - 900, ox + 900, oy - 600, oy + 600, WZ + 1500, WZ + 1500 + 260 * (1 + hh), mat, "Boats", yaw)
    bx, by = sx + c * 14500, sy + s * 14500
    box("ship_bridge", bx - 600, bx + 600, by - 1800, by + 1800, WZ + 1500, WZ + 3400, mats["white"], "Boats", yaw)
    L.append("boats: 10 + 1 cargo ship")


def far_shore(mats):
    f = "FarShore"
    rng = random.Random(21)
    for name, r_ in (("e", FAR_E), ("n", FAR_N)):
        box(f"slab_{name}", r_[0], r_[1], r_[2], r_[3], -4100, -3770, mats["wall"], f)
    # skyline: a handful of towers of every height, plus tree-line
    k = 1000
    for name, r_, along_x in (("e", FAR_E, False), ("n", FAR_N, True)):
        for a in range(3):
            for b in range(5):
                if along_x:
                    cx = r_[0] + 800 + b * (r_[1] - r_[0] - 1600) / 4 + rng.uniform(-200, 200)
                    cy = r_[2] + 900 + a * (r_[3] - r_[2] - 1800) / 2 + rng.uniform(-150, 150)
                else:
                    cx = r_[0] + 900 + a * (r_[1] - r_[0] - 1800) / 2 + rng.uniform(-150, 150)
                    cy = r_[2] + 900 + b * (r_[3] - r_[2] - 1800) / 4 + rng.uniform(-200, 200)
                if rng.random() < 0.15:
                    continue
                st = rng.randint(6, 14) if a == 0 else rng.randint(10, 34)
                building(k, cx, cy, rng.uniform(1500, 2300), rng.uniform(1500, 2300), st, mats, rng, f); k += 1
    L.append(f"far shore: {k - 1000} buildings")


# ------------------------------------------------------------------ run
def clear():
    gone = []
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith(P) or lab.startswith("ext_tower"):
            gone.append(lab)
    for a in list(ea.get_all_level_actors()):
        lab = a.get_actor_label()
        if lab.startswith(P) or lab.startswith("ext_tower"):
            ea.destroy_actor(a)
    L.append(f"destroyed {len(gone)}: " + ",".join(sorted(x for x in gone if x.startswith('ext_tower'))))


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    clear()
    mats = build_materials()
    ground(mats)
    roads(mats)
    water(mats)
    shore(mats)
    boats(mats)
    far_shore(mats)
    city(mats)
    L.append(f"made {len(touched)} actors")


try:
    run()
except Exception as e:   # noqa: BLE001
    import traceback
    L.append(f"FAILED: {e} {traceback.format_exc()[-1200:]}")
unreal.log("MCPBAY " + " | ".join(L))
