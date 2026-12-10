"""Job 19 `street_life`: dress the Paseo promenade and its median so the street feels busy and festive.

Ryan (Dec 9): "This whole city is going to be like dubai ... just way better! Think the coolest downtown areas in the
world." His street photos: an upscale downtown promenade at dusk, warm light everywhere, palms and trees, cafe tables,
market stalls, string lights.
SWARM.md job 19: "The Paseo promenade (PASEO_WALK) and median: patterned pavers, bollards, slim modern light poles with
a warm glow, palms and canopy trees wrapped in string lights, string lights overhead between poles, cafe tables and
chairs with umbrellas, a few market stalls with awnings, planters, benches. Busy and festive, like the photos."

Run in the live editor (no save here: Bridget saves):
    py "Scripts/street_life.py"
Safe to re-run: it destroys every actor labelled `lifex_*` first, then rebuilds. It removes nothing else.
Needs `unreal/Scripts/city_plan.py` (imported from this folder). Uses the palm from tower_exterior.py
(/Game/Exterior/Props/SM_ext_palm) when it exists, and builds a stand-in palm when it does not.

Layout (cm; promenade x -7330 (shopfronts) .. -5330 (kerb), y -37500 .. 25500; ground G = -3800, job 15's sidewalk
top is about -3788):
- Pavers (field top -3787.2, 0.8 cm over the sidewalk): a 90-degree herringbone of pale travertine laid by a
  world-space texture, split into 22 slabs, with a dark granite border, a dark travertine band across the walk at
  every light pole and two thin bronze inlay lines along it (those sit 0.6 cm over the field; the bronze inlay 1 cm).
- x -7230 .. -6450: cafe clusters, market stalls and bench-and-planter pockets, one per 18 m slot, skipping the six
  cross-street mouths.
- x -6450: slim festoon posts. x -6100: palms and canopy trees (alternate, every 15 m), benches and planters between
  them. x -5700: slim modern light poles every 30 m. x -5420: bollards every 4.5 m (open at the crossings).
- The median (x -4330): palms every 15 m and twin-arm poles every 30 m.
- String lights: catenary runs pole to pole along the walk, along the festoon posts, along the median, across the
  walk (post to pole) and across the carriageway (pole to median pole), plus helix wraps on every trunk.
Everything repeated is instanced (one InstancedStaticMeshComponent per mesh + material per feature). Real lights are
few: a point light on every third pole, every stall, every second cafe cluster and an uplight on some palms.
Labels `lifex_*`, folder City/StreetLife, new assets in /Game/City/StreetLife.
"""
import math
import os
import random
import struct
import sys
import zlib

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else None
if HERE and HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_plan as CP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []
P = "lifex_"
FOLDER = "City/StreetLife"
GAME = "/Game/City/StreetLife"
TEXD = GAME + "/Textures"
PROJECT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SRC = os.path.join(PROJECT, "SourceArt", "StreetLife")
CUBE, CYL, SPHERE, CONE = ("/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder", "/Engine/BasicShapes/Sphere",
                           "/Engine/BasicShapes/Cone")
PALM = "/Game/Exterior/Props/SM_ext_palm"

G = CP.G                       # -3800
ZW = -3787.2                   # paver field top (job 15 sidewalk top is about -3788)
ZB = -3786.6                   # bands, borders and inlay lines (0.6 cm over the field)
ZM = G + 12.0                  # top of the median kerb (assumed 12 cm like the kerbs)
WX0, WX1, WY0, WY1 = CP.PASEO_WALK
MED_X = (CP.PASEO_MEDIAN[0] + CP.PASEO_MEDIAN[1]) / 2.0

X_POST, X_TREE, X_POLE, X_BOLL = -6450.0, -6100.0, -5700.0, -5420.0
STATION_Y = [750.0 + 3000.0 * k for k in range(-12, 9)]       # poles, posts, bands (21)
TREE_Y = [1500.0 * k for k in range(-24, 17)]                   # trees (41)
GAPS = [(c[2], c[3]) for c in CP.CROSS_STREETS]                 # y ranges where a cross street meets the promenade
rng = random.Random(1909)


def in_gap(y, margin=0.0):
    return any(g0 - margin < y < g1 + margin for g0, g1 in GAPS)


def to_world(ox, oy, yaw, lx, ly):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return ox + c * lx - s * ly, oy + s * lx + c * ly


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw), unreal.Vector(sx, sy, sz))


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
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


SHAPE = {"cube": CUBE, "cyl": CYL, "sph": SPHERE, "cone": CONE}


class Batch:
    """Queues instances by (mesh, material) and turns each queue into one ISM actor. Sizes are in cm."""
    def __init__(self, name):
        self.name, self.q = name, {}

    def add(self, shape, mat, t, shadow=True, mesh=None):
        key = (shape, mat.get_name() if mat is not None else "default")
        self.q.setdefault(key, (mesh or SHAPE[shape], mat, [], shadow))[2].append(t)

    def box(self, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        """Cube centred at (x, y, z), full size sx (along its own x) by sy by sz."""
        self.add("cube", mat, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0, pitch, roll), shadow)

    def cyl(self, mat, x, y, z0, z1, r, shadow=True):
        self.add("cyl", mat, xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, abs(z1 - z0) / 100.0), shadow)

    def cone(self, mat, x, y, z, dia, h, shadow=True):
        self.add("cone", mat, xform(x, y, z, 0.0, dia / 100.0, dia / 100.0, h / 100.0), shadow)

    def ell(self, mat, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        self.add("sph", mat, xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def mesh(self, path, mat_list, x, y, z, yaw, scale):
        sm = unreal.load_asset(path)
        key = ("mesh", path.split("/")[-1])
        self.q.setdefault(key, (sm, mat_list, [], True))[2].append(xform(x, y, z, yaw, scale))

    def flush(self):
        n = 0
        for key, (sm, mat, ts, shadow) in self.q.items():
            ml = mat if isinstance(mat, list) else [mat]
            ism_actor(f"{self.name}_{key[0]}_{key[1]}", sm, ml, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        L.append(f"{self.name}: {n} instances in {k} actors")
        return n


class Frame:
    """Local frame (origin, yaw) so a piece is described with lx forward, ly left, lz up."""
    def __init__(self, b, ox, oy, oz, yaw):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def box(self, mat, lx, ly, lz, sx, sy, sz, pitch=0.0, shadow=True):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        self.b.box(mat, x, y, self.oz + lz, sx, sy, sz, self.yaw, pitch, 0.0, shadow)

    def cyl(self, mat, lx, ly, z0, z1, r, shadow=True):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        self.b.cyl(mat, x, y, self.oz + z0, self.oz + z1, r, shadow)

    def cone(self, mat, lx, ly, lz, dia, h, shadow=True):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        self.b.cone(mat, x, y, self.oz + lz, dia, h, shadow)

    def ell(self, mat, lx, ly, lz, rx, ry, rz, shadow=True):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        self.b.ell(mat, x, y, self.oz + lz, rx, ry, rz, self.yaw, shadow)


# ------------------------------------------------------------------ real lights
LIGHTS = [0, 0]


def _tag(a, label):
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


def point(label, x, y, z, cd, radius, color=(255, 190, 120)):
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = lamp.point_light_component
    c.set_editor_property("intensity", cd)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", False)
    LIGHTS[0] += 1
    return _tag(lamp, label)


def spot_up(label, x, y, z, cd, radius, cone=18.0, color=(255, 196, 130)):
    lamp = ea.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=90.0, yaw=0.0))
    c = lamp.spot_light_component
    c.set_editor_property("intensity", cd)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("outer_cone_angle", cone)
    c.set_editor_property("inner_cone_angle", cone * 0.5)
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", False)
    LIGHTS[1] += 1
    return _tag(lamp, label)


# ------------------------------------------------------------------ textures (generated PNGs, imported)
def _png(path, w, h, rows):
    raw = b"".join(b"\x00" + bytes(r) for r in rows)

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def _s(v):
    return int(255.0 * max(0.0, min(1.0, v)) ** (1.0 / 2.2) + 0.5)


def import_png(path, tname):
    t = unreal.AssetImportTask()
    t.filename, t.destination_path, t.destination_name = path, TEXD, tname
    t.automated, t.replace_existing, t.save = True, True, False
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(f"{TEXD}/{tname}")
    if tex is None:
        raise RuntimeError(f"texture import failed: {tname}")
    tex.set_editor_property("srgb", True)
    return tex


def herringbone_texture():
    """512 px = 16 cells of 10 cm = 160 cm, 90-degree herringbone of 20 x 10 cm pavers; tiles in both directions."""
    N, C = 512, 32
    r = random.Random(77)
    tones = [(0.60, 0.50, 0.38), (0.66, 0.56, 0.43), (0.54, 0.45, 0.35), (0.70, 0.61, 0.48), (0.48, 0.40, 0.32)]
    bright = {}
    rows = []
    for py in range(N):
        row = bytearray()
        for px in range(N):
            cx, cy = px // C, py // C
            m = (cx - cy) % 4
            if m < 2:                       # horizontal paver: two cells along x
                ax, ay, w, h = cx - m, cy, 2, 1
            else:                           # vertical paver: two cells along y
                ax, ay, w, h = cx, cy - (m == 2), 1, 2
            bid = (ax % 16, ay % 16)
            if bid not in bright:
                bright[bid] = (r.choice(tones), 0.92 + 0.16 * r.random())
            tone, k = bright[bid]
            dx = min(px - ax * C, (ax + w) * C - 1 - px)
            dy = min(py - ay * C, (ay + h) * C - 1 - py)
            if min(dx, dy) < 2:
                col = (0.11, 0.095, 0.085)
            else:
                n = 1.0 + (r.random() - 0.5) * 0.07
                col = (tone[0] * k * n, tone[1] * k * n, tone[2] * k * n)
            row += bytes((_s(col[0]), _s(col[1]), _s(col[2]), 255))
        rows.append(row)
    path = os.path.join(SRC, "lifex_herringbone.png")
    _png(path, N, N, rows)
    return import_png(path, "T_Lifex_Herringbone")


def stripe_texture(name, ca, cb):
    """4 px wide, 64 rows: 32 rows colour A then 32 rows colour B. The material maps world y onto the rows, so
    stripes run down the awning."""
    rows = []
    for py in range(64):
        c = ca if py < 32 else cb
        rows.append(bytes((_s(c[0]), _s(c[1]), _s(c[2]), 255)) * 4)
    path = os.path.join(SRC, f"lifex_{name}.png")
    _png(path, 4, 64, rows)
    return import_png(path, f"T_Lifex_{name}")


# ------------------------------------------------------------------ materials
def _mat(name):
    path = f"{GAME}/{name}"
    m = unreal.load_asset(path) or tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def _consts(m, rough, metal=0.0):
    for val, prop_, y in ((rough, MP.MP_ROUGHNESS, 400), (metal, MP.MP_METALLIC, 500)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, y)
        k.set_editor_property("r", val)
        mel.connect_material_property(k, "", prop_)


def flat(name, rgb, rough, metal=0.0, glow=0.0, two_sided=False):
    m = _mat(name)
    m.set_editor_property("two_sided", two_sided)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    if glow:
        g = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 200)
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 250)
        k.set_editor_property("r", glow)
        mel.connect_material_expressions(c, "", g, "A")
        mel.connect_material_expressions(k, "", g, "B")
        mel.connect_material_property(g, "", MP.MP_EMISSIVE_COLOR)
    _consts(m, rough, metal)
    mel.recompile_material(m)
    return m


def world_mat(name, tex, ku, kv, rough):
    """Texture laid by world position: UV = (world x, world y) * (ku, kv). Independent of mesh scale and UVs."""
    m = _mat(name)
    wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1300, 0)
    mask = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, -1100, 0)
    mask.set_editor_property("r", True)
    mask.set_editor_property("g", True)
    mask.set_editor_property("b", False)
    mask.set_editor_property("a", False)
    mel.connect_material_expressions(wp, "", mask, "")
    k = mel.create_material_expression(m, unreal.MaterialExpressionConstant2Vector, -1100, 200)
    k.set_editor_property("r", ku)
    k.set_editor_property("g", kv)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -900, 100)
    mel.connect_material_expressions(mask, "", mul, "A")
    mel.connect_material_expressions(k, "", mul, "B")
    s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -650, 0)
    s.set_editor_property("texture", tex)
    mel.connect_material_expressions(mul, "", s, "UVs")
    mel.connect_material_property(s, "RGB", MP.MP_BASE_COLOR)
    _consts(m, rough)
    mel.recompile_material(m)
    return m


def reuse(path, fallback):
    return unreal.load_asset(path) or fallback


def materials():
    M = {}
    M["field"] = world_mat("M_Lifex_PaverField", herringbone_texture(), 1.0 / 160.0, 1.0 / 160.0, 0.33)
    M["border"] = flat("M_Lifex_PaverBorder", (0.045, 0.045, 0.05), 0.3)
    M["band"] = flat("M_Lifex_PaverBand", (0.30, 0.19, 0.12), 0.4)
    M["inlay"] = flat("M_Lifex_PaverInlay", (0.62, 0.43, 0.22), 0.3, metal=1.0)
    M["black"] = reuse("/Game/Materials/Exterior/M_Ext_Black", flat("M_Lifex_Black", (0.012, 0.012, 0.013), 0.35))
    M["bronze"] = reuse("/Game/Materials/Exterior/M_Ext_Bronze", flat("M_Lifex_Bronze", (0.62, 0.42, 0.24), 0.3, metal=1.0))
    M["bark"] = reuse("/Game/Materials/Exterior/M_Ext_PalmBark", flat("M_Lifex_Bark", (0.36, 0.33, 0.28), 0.9))
    M["leaf_a"] = flat("M_Lifex_LeafA", (0.03, 0.10, 0.025), 0.55, two_sided=True)
    M["leaf_b"] = flat("M_Lifex_LeafB", (0.05, 0.14, 0.03), 0.55, two_sided=True)
    M["steel"] = flat("M_Lifex_BrushedSteel", (0.42, 0.42, 0.44), 0.35, metal=1.0)
    M["lamp"] = flat("M_Lifex_LampGlow", (1.0, 0.78, 0.5), 0.4, glow=12.0)
    M["collar"] = flat("M_Lifex_PoleCollar", (1.0, 0.7, 0.35), 0.4, glow=8.0)
    M["bulb_a"] = flat("M_Lifex_BulbWarm", (1.0, 0.72, 0.38), 0.3, glow=22.0)
    M["bulb_b"] = flat("M_Lifex_BulbAmber", (1.0, 0.52, 0.2), 0.3, glow=22.0)
    M["cap"] = flat("M_Lifex_BollardCap", (1.0, 0.82, 0.58), 0.5, glow=8.0)
    M["wire"] = flat("M_Lifex_Wire", (0.01, 0.01, 0.01), 0.5)
    M["teak"] = flat("M_Lifex_Teak", (0.22, 0.11, 0.05), 0.6)
    M["wood_dark"] = flat("M_Lifex_WoodDark", (0.07, 0.04, 0.022), 0.55)
    M["wood_light"] = flat("M_Lifex_WoodLight", (0.38, 0.25, 0.13), 0.65)
    M["rattan"] = flat("M_Lifex_Rattan", (0.36, 0.22, 0.10), 0.75)
    M["tabletop"] = flat("M_Lifex_TableTop", (0.025, 0.025, 0.028), 0.25, metal=0.6)
    M["stone"] = flat("M_Lifex_PlanterStone", (0.46, 0.43, 0.39), 0.8)
    M["soil"] = flat("M_Lifex_Soil", (0.03, 0.022, 0.017), 0.95)
    M["candle"] = flat("M_Lifex_Candle", (1.0, 0.65, 0.3), 0.4, glow=14.0)
    M["counter"] = flat("M_Lifex_CounterGlow", (1.0, 0.62, 0.3), 0.5, glow=3.0)
    M["shelf_glow"] = flat("M_Lifex_ShelfGlow", (1.0, 0.7, 0.4), 0.5, glow=10.0)
    M["umbrella"] = [flat("M_Lifex_UmbCream", (0.62, 0.55, 0.40), 0.7, two_sided=True),
                     flat("M_Lifex_UmbTerracotta", (0.40, 0.11, 0.05), 0.7, two_sided=True),
                     flat("M_Lifex_UmbSage", (0.14, 0.24, 0.13), 0.7, two_sided=True),
                     flat("M_Lifex_UmbNavy", (0.02, 0.05, 0.14), 0.7, two_sided=True)]
    M["flower"] = [flat("M_Lifex_FlowerRed", (0.55, 0.03, 0.06), 0.6), flat("M_Lifex_FlowerGold", (0.8, 0.42, 0.03), 0.6),
                   flat("M_Lifex_FlowerWhite", (0.8, 0.78, 0.72), 0.6)]
    M["fruit"] = [flat("M_Lifex_FruitOrange", (0.7, 0.2, 0.02), 0.5), flat("M_Lifex_FruitRed", (0.5, 0.03, 0.03), 0.4),
                  flat("M_Lifex_FruitGreen", (0.15, 0.4, 0.04), 0.5), flat("M_Lifex_FruitYellow", (0.8, 0.6, 0.04), 0.5)]
    cream = (0.8, 0.72, 0.55)
    M["awning"] = [world_mat("M_Lifex_AwningRed", stripe_texture("AwningRed", (0.5, 0.045, 0.04), cream), 0.0, 1.0 / 40.0, 0.75),
                   world_mat("M_Lifex_AwningTeal", stripe_texture("AwningTeal", (0.03, 0.26, 0.26), cream), 0.0, 1.0 / 40.0, 0.75),
                   world_mat("M_Lifex_AwningGold", stripe_texture("AwningGold", (0.6, 0.36, 0.04), cream), 0.0, 1.0 / 40.0, 0.75)]
    return M


# ------------------------------------------------------------------ builders
def seg_edges():
    return [WY0 + 200.0] + STATION_Y + [WY1 - 200.0]


def pavers(M):
    b = Batch("pavers")
    x0, x1 = WX0 + 20.0, WX1 - 40.0           # field edges: 20 cm off the shopfronts, 40 cm off the kerb
    ed = seg_edges()
    for a, c in zip(ed[:-1], ed[1:]):
        # field slab, buried down to the ground so it never floats if the sidewalk isn't under it
        b.box(M["field"], (x0 + x1) / 2, (a + c) / 2, (G + ZW) / 2, x1 - x0, c - a, ZW - G, shadow=False)
        # granite border strips on both long edges
        for ex in (x0 + 20.0, x1 - 20.0):
            b.box(M["border"], ex, (a + c) / 2, ZB - 3.0, 40.0, c - a, 6.0, shadow=False)
        # two thin bronze inlay lines along the walk
        for lx in (-6480.0, -5560.0):
            b.box(M["inlay"], lx, (a + c) / 2, ZB - 0.6, 12.0, c - a, 2.0, shadow=False)
    for y in (ed[0], ed[-1]):                                      # end caps
        b.box(M["border"], (x0 + x1) / 2, y, ZB - 3.0, x1 - x0, 40.0, 6.0, shadow=False)
    for y in STATION_Y:                                            # dark travertine band across the walk
        b.box(M["band"], (x0 + 60 + x1 - 60) / 2, y, ZB - 3.0, (x1 - 60) - (x0 + 60), 110.0, 6.0, shadow=False)
    b.flush()


def attach_pts():
    return {"walk_pole": [], "post": [], "med_pole": []}


def poles(M, A):
    b = Batch("poles")
    n = 0

    def pole(x, y, z0, arms, light):
        b.cyl(M["black"], x, y, z0, z0 + 5.0, 16.0)
        b.cyl(M["black"], x, y, z0 + 5.0, z0 + 380.0, 6.5)
        b.cyl(M["black"], x, y, z0 + 380.0, z0 + 650.0, 4.8)
        b.cyl(M["collar"], x, y, z0 + 250.0, z0 + 272.0, 6.8, shadow=False)
        b.ell(M["black"], x, y, z0 + 654.0, 6.0, 6.0, 6.0)
        for d in arms:
            b.box(M["black"], x + d * 55.0, y, z0 + 650.0, 110.0, 4.0, 4.0)
            b.box(M["black"], x + d * 110.0, y, z0 + 650.0, 92.0, 24.0, 5.0)
            b.box(M["lamp"], x + d * 110.0, y, z0 + 646.9, 84.0, 18.0, 1.5, shadow=False)
        if light:
            xl = x + (arms[0] * 110.0 if arms else 0.0)
            point(f"polelight_{int(x)}_{int(y)}", xl, y, z0 + 625.0, 1500.0, 1800.0)

    for i, y in enumerate(STATION_Y):
        pole(X_POLE, y, ZW, (-1.0,), i % 3 == 0)
        A["walk_pole"].append((X_POLE, y, ZW + 620.0))
        pole(MED_X, y, ZM, (-1.0, 1.0), i % 3 == 1)
        A["med_pole"].append((MED_X, y, ZM + 620.0))
        n += 2
    # slim festoon posts (no lamp head) on the cafe side, each with a warm finial
    for y in STATION_Y:
        b.cyl(M["black"], X_POST, y, ZW, ZW + 4.0, 12.0)
        b.cyl(M["black"], X_POST, y, ZW + 4.0, ZW + 570.0, 4.0)
        b.ell(M["bulb_a"], X_POST, y, ZW + 578.0, 6.0, 6.0, 6.0, shadow=False)
        A["post"].append((X_POST, y, ZW + 555.0))
    b.flush()
    L.append(f"poles: {n} light poles ({len(STATION_Y)} promenade, {len(STATION_Y)} median), {len(STATION_Y)} festoon posts")


def bollards(M):
    b = Batch("bollards")
    n = 0
    y = WY0 + 400.0
    while y < WY1 - 300.0:
        if not in_gap(y, 450.0):
            b.cyl(M["black"], X_BOLL, y, ZW, ZW + 90.0, 9.0)
            b.cyl(M["bronze"], X_BOLL, y, ZW + 62.0, ZW + 66.0, 9.6)
            b.cyl(M["cap"], X_BOLL, y, ZW + 78.0, ZW + 88.0, 9.4, shadow=False)
            b.cyl(M["black"], X_BOLL, y, ZW + 88.0, ZW + 90.5, 9.0)
            n += 1
        y += 450.0
    b.flush()
    L.append(f"bollards: {n}")


def wire_run(b, M, p0, p1, sag, k=[0]):
    """Catenary (parabola) of wire with a warm bulb about every 70 cm."""
    ln = math.dist(p0, p1)
    n = max(4, int(math.ceil(ln / 70.0)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts[:-1], pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        h = math.hypot(dx, dy)
        b.box(M["wire"], (a[0] + c[0]) / 2, (a[1] + c[1]) / 2, (a[2] + c[2]) / 2, math.sqrt(h * h + dz * dz) + 0.4, 0.9, 0.9,
              math.degrees(math.atan2(dy, dx)), math.degrees(math.atan2(dz, h)), 0.0, shadow=False)
    for i, p in enumerate(pts[1:-1]):
        k[0] += 1
        b.ell(M["bulb_a"] if k[0] % 3 else M["bulb_b"], p[0], p[1], p[2] - 4.0, 3.5, 3.5, 3.5, shadow=False)
    return n


def string_lights(M, A):
    b = Batch("stringlights")
    wp, po, md = A["walk_pole"], A["post"], A["med_pole"]
    runs = 0
    for a, c in zip(wp[:-1], wp[1:]):
        wire_run(b, M, a, c, 70.0)
        runs += 1
    for a, c in zip(po[:-1], po[1:]):
        wire_run(b, M, a, c, 60.0)
        runs += 1
    for a, c in zip(md[:-1], md[1:]):
        wire_run(b, M, a, c, 70.0)
        runs += 1
    for a, c in zip(po, wp):                      # across the walk, over the gaps between the trees
        wire_run(b, M, a, c, 55.0)
        runs += 1
    for a, c in zip(wp, md):                      # across the carriageway
        wire_run(b, M, a, c, 90.0)
        runs += 1
    b.flush()
    L.append(f"string light runs: {runs}")


def wrap(b, M, x, y, z0, h, r, turns=4.0, n=26):
    for i in range(n):
        t = i / (n - 1.0)
        a = t * turns * 2.0 * math.pi
        b.ell(M["bulb_a"] if i % 3 else M["bulb_b"], x + r * math.cos(a), y + r * math.sin(a), z0 + 20.0 + t * (h - 20.0),
              2.8, 2.8, 2.8, shadow=False)


def trees(M, A):
    b = Batch("trees")
    sm = unreal.load_asset(PALM)
    palms = canopy = 0
    r = random.Random(4242)

    def palm(x, y, z, med):
        s = r.uniform(0.95, 1.2)
        if sm is not None:
            b.mesh(PALM, [], x, y, z, r.uniform(0, 360), s)
            h = 470.0 * s
        else:                                    # stand-in palm: leaning trunk and a crown of drooping fronds
            h = 520.0 * s
            b.cyl(M["bark"], x, y, z, z + h, 16.0 * s)
            for j in range(9):
                a = j * 40.0 + r.uniform(-8, 8)
                lx, ly = 150.0 * math.cos(math.radians(a)) * s, 150.0 * math.sin(math.radians(a)) * s
                b.box(M["leaf_a"], x + lx / 2, y + ly / 2, z + h - 10.0 - 30.0, 320.0 * s, 26.0, 3.0, a, -18.0, 0.0)
            b.ell(M["leaf_b"], x, y, z + h, 40.0 * s, 40.0 * s, 28.0 * s)
        wrap(b, M, x, y, z, h, 25.0 * s)
        return s

    for i, y in enumerate(TREE_Y):
        x = X_TREE
        if i % 2 == 0:
            palm(x, y, ZW, False)
            palms += 1
            if i % 4 == 0:
                spot_up(f"palmup_{int(y)}", x - 50.0, y, ZW + 8.0, 600.0, 1500.0, cone=16.0)
        else:
            canopy += 1
            h = r.uniform(250.0, 300.0)
            b.cyl(M["bark"], x, y, ZW, ZW + h, 17.0)
            for j in range(9):                   # crown: overlapping flattened ellipsoids
                a = r.uniform(0, 2 * math.pi)
                d = r.uniform(0, 120.0)
                b.ell(M["leaf_a"] if j % 2 else M["leaf_b"], x + d * math.cos(a), y + d * math.sin(a),
                      ZW + h + r.uniform(60.0, 190.0), r.uniform(120, 175), r.uniform(120, 175), r.uniform(85, 125))
            wrap(b, M, x, y, ZW, h, 21.0, turns=3.0, n=18)
            for _ in range(24):                  # lights scattered through the crown
                a, e = r.uniform(0, 2 * math.pi), r.uniform(-0.2, 1.1)
                b.ell(M["bulb_a"] if r.random() < 0.7 else M["bulb_b"], x + 190.0 * math.cos(a) * math.cos(e) * 0.9,
                      y + 190.0 * math.sin(a) * math.cos(e) * 0.9, ZW + h + 120.0 + 120.0 * math.sin(e), 3.2, 3.2, 3.2, shadow=False)
        # tree pit: bronze ring and black grate
        b.cyl(M["bronze"], x, y, ZW, ZW + 1.0, 64.0, shadow=False)
        b.cyl(M["black"], x, y, ZW, ZW + 1.8, 52.0, shadow=False)
    for i, y in enumerate(TREE_Y):               # median: palms only
        palm(MED_X, y, ZM, True)
        palms += 1
    b.flush()
    L.append(f"trees: {palms} palms ({len(TREE_Y)} median + {len([1 for i in range(len(TREE_Y)) if i % 2 == 0])} promenade), "
             f"{canopy} canopy trees; palm mesh {'SM_ext_palm' if sm is not None else 'stand-in (SM_ext_palm missing)'}")


def planter_plants(f, M, lx, ly, length, width, top, r):
    """Shrub clumps and a few flowers on a planter, local to frame f."""
    n = max(3, int(length / 55.0))
    for i in range(n):
        py = ly - length / 2 + (i + 0.5) * length / n + r.uniform(-8, 8)
        f.ell(M["leaf_a"] if i % 2 else M["leaf_b"], lx + r.uniform(-width / 5, width / 5), py, top + 18.0,
              r.uniform(26, 38), r.uniform(26, 38), r.uniform(22, 32))
    for _ in range(max(3, n)):
        f.ell(r.choice(M["flower"]), lx + r.uniform(-width / 3, width / 3), ly + r.uniform(-length / 2, length / 2),
              top + r.uniform(30, 52), 5.0, 5.0, 5.0, shadow=False)


def planter_box(f, M, lx, ly, length, width, h, r):
    f.box(M["stone"], lx, ly, h / 2, width, length, h)
    f.box(M["soil"], lx, ly, h + 0.6, width - 8.0, length - 8.0, 1.2, shadow=False)
    planter_plants(f, M, lx, ly, length, width, h, r)


def bench(f, M, lx, ly):
    """A teak slatted bench centred at (lx, ly) of the frame, seat facing +x of the frame."""
    for dx in (-14.0, 0.0, 14.0):
        f.box(M["teak"], lx + dx, ly, 45.0, 12.5, 190.0, 3.5)
    f.box(M["teak"], lx - 22.0, ly, 64.0, 3.0, 190.0, 12.0)
    f.box(M["teak"], lx - 22.0, ly, 79.0, 3.0, 190.0, 12.0)
    for s in (-85.0, 85.0):
        f.box(M["black"], lx, ly + s, 22.0, 44.0, 4.0, 44.0)
        f.box(M["black"], lx - 22.0, ly + s, 66.0, 3.5, 4.0, 44.0)


def furniture(M):
    """Benches and planters between the trees, on the tree row."""
    b = Batch("benches")
    pb = Batch("planters")
    r = random.Random(808)
    nb = npl = 0
    for i, y in enumerate(STATION_Y):
        # a back-to-back bench pair on the station gap
        fa = Frame(b, X_TREE - 28.0, y, ZW, 180.0)       # faces the shops (west)
        bench(fa, M, 0.0, 0.0)
        fb = Frame(b, X_TREE + 28.0, y, ZW, 0.0)         # faces the road (east)
        bench(fb, M, 0.0, 0.0)
        nb += 2
    for k in range(-12, 8):                              # planters on the other gaps (y = 2250 + 3000 k)
        y = 2250.0 + 3000.0 * k
        f = Frame(pb, X_TREE, y, ZW, 0.0)
        planter_box(f, M, 0.0, 0.0, 320.0, 95.0, 55.0, r)
        npl += 1
    b.flush()
    pb.flush()
    L.append(f"benches: {nb}; long planters: {npl}")


def cafe(b, M, cx, cy, r):
    nt = nc = nu = 0
    for col in (-7000.0, -6650.0):
        for dy in (-520.0, 0.0, 520.0):
            tx, ty = col + r.uniform(-12, 12), cy + dy + r.uniform(-12, 12)
            b.cyl(M["steel"], tx, ty, ZW, ZW + 2.0, 24.0)
            b.cyl(M["steel"], tx, ty, ZW + 2.0, ZW + 73.0, 3.0)
            b.cyl(M["tabletop"], tx, ty, ZW + 73.0, ZW + 76.0, 40.0)
            b.ell(M["candle"], tx, ty, ZW + 79.0, 2.4, 2.4, 2.4, shadow=False)
            nt += 1
            a0 = r.uniform(0, 360)
            for j in range(r.choice((2, 3, 3, 4))):
                a = a0 + j * 90.0 + r.uniform(-12, 12)
                cxp = tx + 56.0 * math.cos(math.radians(a))
                cyp = ty + 56.0 * math.sin(math.radians(a))
                f = Frame(b, cxp, cyp, ZW, a + 180.0)     # chair front (+x) faces the table
                f.box(M["rattan"], 0.0, 0.0, 45.0, 40.0, 40.0, 4.0)
                f.box(M["rattan"], -18.0, 0.0, 66.0, 3.0, 40.0, 38.0)
                for s in (-18.0, 18.0):
                    f.box(M["black"], 0.0, s, 22.0, 3.0, 3.0, 45.0)
                    f.box(M["black"], -18.0, s, 22.0, 3.0, 3.0, 45.0)
                nc += 1
            um = r.choice(M["umbrella"])
            b.cyl(M["black"], tx, ty, ZW, ZW + 235.0, 2.0)
            b.cone(um, tx, ty, ZW + 246.0, 310.0, 44.0)
            b.ell(M["bronze"], tx, ty, ZW + 270.0, 4.0, 4.0, 4.0)
            nu += 1
    return nt, nc, nu


def stall(b, M, cx, cy, awning, r):
    f = Frame(b, cx, cy, ZW, 0.0)           # faces +x, the promenade
    f.box(M["wood_dark"], 75.0, 0.0, 46.0, 70.0, 280.0, 92.0)                     # counter
    f.box(M["counter"], 75.0, 0.0, 93.2, 74.0, 284.0, 2.5, shadow=False)          # lit counter top
    f.box(M["shelf_glow"], 110.6, 0.0, 74.0, 1.5, 270.0, 4.0, shadow=False)       # glowing lip on the counter front
    f.box(M["wood_dark"], -105.0, 0.0, 105.0, 6.0, 290.0, 210.0)                  # back wall
    for z in (115.0, 155.0, 195.0):
        f.box(M["wood_light"], -92.0, 0.0, z, 22.0, 270.0, 3.0)
        f.box(M["shelf_glow"], -88.0, 0.0, z - 2.4, 14.0, 266.0, 1.4, shadow=False)
    for lx in (-105.0, 110.0):
        for ly in (-145.0, 145.0):
            f.cyl(M["black"], lx, ly, 0.0, 262.0 if lx < 0 else 238.0, 4.0)
    f.box(awning, 8.0, 0.0, 252.0, 252.0, 312.0, 3.0, pitch=-8.5)                 # striped awning, sloping to the front
    f.box(awning, 133.0, 0.0, 224.0, 2.5, 312.0, 24.0)                            # scalloped valance (flat band)
    for k in range(13):
        f.ell(M["bulb_a"] if k % 2 else M["bulb_b"], 136.0, -144.0 + k * 24.0, 209.0, 3.6, 3.6, 3.6, shadow=False)
    for ly in (-90.0, 90.0):
        f.ell(M["bulb_b"], 60.0, ly, 195.0, 9.0, 9.0, 9.0, shadow=False)          # hanging lanterns
        f.cyl(M["black"], 60.0, ly, 200.0, 245.0, 0.6)
    for k in range(10):                                                           # goods on the counter
        ly = -125.0 + k * 28.0 + r.uniform(-5, 5)
        if k % 3 == 0:
            f.box(M["wood_light"], 78.0, ly, 102.0, 28.0, 36.0, 14.0)
            f.ell(r.choice(M["fruit"]), 78.0, ly, 112.0, 10.0, 10.0, 6.0)
        else:
            for _ in range(3):
                f.ell(r.choice(M["fruit"]), 78.0 + r.uniform(-12, 12), ly + r.uniform(-10, 10), 101.0, 7.0, 7.0, 7.0)
    x, y = to_world(cx, cy, 0.0, 30.0, 0.0)
    point(f"stalllight_{int(cy)}", x, y, ZW + 190.0, 800.0, 700.0, color=(255, 170, 100))


def pocket(b, pb, M, cx, cy, r):
    """A seating pocket: two benches facing each other around a round planter, two tall planters at the ends."""
    f = Frame(b, cx, cy, ZW, 0.0)
    fa = Frame(b, cx, cy - 330.0, ZW, 90.0)
    bench(fa, M, 0.0, 0.0)
    fb = Frame(b, cx, cy + 330.0, ZW, -90.0)
    bench(fb, M, 0.0, 0.0)
    pf = Frame(pb, cx, cy, ZW, 0.0)
    pb.cyl(M["stone"], cx, cy, ZW, ZW + 50.0, 62.0)
    pb.cyl(M["soil"], cx, cy, ZW + 50.0, ZW + 51.2, 55.0, shadow=False)
    planter_plants(pf, M, 0.0, 0.0, 100.0, 100.0, 50.0, r)
    for dy in (-700.0, 700.0):
        planter_box(Frame(pb, cx, cy + dy, ZW, 0.0), M, 0.0, 0.0, 110.0, 70.0, 70.0, r)


def street_scene(M):
    cb, sb, bb, pb = Batch("cafes"), Batch("stalls"), Batch("seating"), Batch("pockets")
    r = random.Random(1234)
    kinds = ["cafe", "cafe", "stall", "cafe", "cafe", "seat"]
    ncl = nt = nc = nu = nst = nse = 0
    i = 0
    y = -36400.0
    while y < WY1 - 700.0:
        kind = kinds[i % 6]
        if not in_gap(y, 800.0):
            if kind == "cafe":
                t, c, u = cafe(cb, M, -6825.0, y, r)
                nt, nc, nu, ncl = nt + t, nc + c, nu + u, ncl + 1
                # low hedge planter along the edge of the cafe zone
                planter_box(Frame(pb, -6495.0, y, ZW, 0.0), M, 0.0, 0.0, 900.0, 44.0, 42.0, r)
                if ncl % 2 == 0:
                    point(f"cafelight_{int(y)}", -6825.0, y, ZW + 280.0, 500.0, 1000.0, color=(255, 175, 105))
            elif kind == "stall":
                stall(sb, M, -6900.0, y, M["awning"][nst % 3], r)
                nst += 1
            else:
                pocket(bb, pb, M, -6900.0, y, r)
                nse += 1
        i += 1
        y += 1800.0
    for bt in (cb, sb, bb, pb):
        bt.flush()
    L.append(f"cafe clusters: {ncl} ({nt} tables, {nc} chairs, {nu} umbrellas); market stalls: {nst}; seating pockets: {nse}")


# ------------------------------------------------------------------ run
def clear():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    L.append(f"cleared {len(gone)} old {P}* actors")


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    clear()
    M = materials()
    A = attach_pts()
    pavers(M)
    poles(M, A)
    bollards(M)
    string_lights(M, A)
    trees(M, A)
    furniture(M)
    street_scene(M)
    L.append(f"real lights: {LIGHTS[0]} point + {LIGHTS[1]} spot")
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    L.append(f"made {len(mine)} actors")


try:
    run()
except Exception as e:   # noqa: BLE001 - report into the log
    import traceback
    L.append(f"FAILED: {e} {traceback.format_exc()[-1200:]}")
try:
    with open(os.path.splitext(__file__)[0] + ".txt", "w") as _f:
        _f.write("\n".join(L))
except Exception:   # noqa: BLE001
    pass
unreal.log("STREETLIFE " + " | ".join(L))
