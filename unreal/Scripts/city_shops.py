"""city_shops: single-storey glass shops and cafes along the grid streets (job 26 of the office swarm).

SWARM.md job 26, word for word:
"Single-storey glass retail pavilions and cafes, 8-20 m long, lit warm inside, with awnings and outdoor seating behind
a planter line. **Where:** the mid-stretch of each block's street faces (not the corners: job 25), set back to the
block line, on every grid street except the Paseo (jobs 18-19 own the Paseo). Leave every building entrance clear
(keep 6 m either side of a doorway)."

What it does (prefix cafx_, folder City/Shops, materials in /Game/City/Shops):
- Additions only. Destroys only its own cafx_ actors at the start. Removes: nothing.
- Walks every block and every face except the Paseo frontage of column A (job 18); growth blocks are job 30's and are
  skipped. For each face it tries the mid-stretch (0.5, 0.3 then 0.7 of the frontage) and places up to two pavilions
  9-19 m long, set back to the block line: a two-step stone plinth, see-through glass on three sides with a warm lit interior, a dark frame grid, a
  flat overhanging roof, a fascia sign band, a projecting awning, two cafe tables with chairs, and a planter line along
  the block line with low shrubs and a small tree at each end. A central 1.6 m gap in the planter line is the way in.
- It keeps a 14 m band clear in front of every known entrance (the real buildings' entrance side, the paseo towers'
  north and south faces, the enterable towers' street doors, the landmark's south face), so no shop sits on a doorway
  or the path to one. Jobs 18-19 own the Paseo, so its frontage is left alone.
- Every shop footprint is checked with city_clear.Clearance (the planter/seating strip to the roof) and skipped with a
  log line when a podium, tower, plaza or another job's piece is in the way. Every height is a downward trace.
- Instanced: one actor per part across the whole city. No browns: whites, greys, dark metal, warm lit glass, greens.

Run in the live editor (PC session only):
    py "Scripts/city_shops.py"
Log: city_shops.txt next to this script.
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
import city_plan as CP  # noqa: E402
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "cafx_"
FOLDER = "City/Shops"
ASSETS = "/Game/City/Shops"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

D0 = 300.0                       # pavilion front, this far back from the block line (seating in front)
LENGTHS = (1900.0, 1700.0, 1500.0, 1300.0, 1100.0, 900.0)
SLOTS = (0.50, 0.30, 0.70)       # where on a face to try, as a fraction of its length (mid-stretch first)
PER_FACE = 2
DOOR_KEEP = 700.0                # 7 m either side of a doorway (14 m band)
CLEAR_H = 470.0

L = []
placed = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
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
    def __init__(self):
        self.q = {}

    def _add(self, key, mesh, mat, t):
        self.q.setdefault((key, mesh), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0):
        self._add(key, CUBE, mat, xform(x, y, z, yaw, 0.0, sx / 100.0, sy / 100.0, sz / 100.0))

    def slab(self, key, mat, x0, x1, y0, y1, z0, z1):
        if abs(x1 - x0) < 0.01 or abs(y1 - y0) < 0.01 or abs(z1 - z0) < 0.01:
            return
        self.box(key, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                 abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))

    def cyl(self, key, mat, x, y, z0, z1, r):
        h = abs(z1 - z0)
        if h < 0.01:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def flush(self):
        n = 0
        for (key, mesh), (mat, ts) in self.q.items():
            ism_actor(key, mesh, [mat], ts)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path)
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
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
    mel.recompile_material(m)
    return m


def glass_mat(name):
    """See-through shop glazing (the city_enterable lobby_glass recipe, a little clearer): two-sided translucent,
    clearer face-on and more opaque at grazing angles, so the warm lit interior reads from the street."""
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) or tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    for prop, val in (("used_with_instanced_static_meshes", True),
                      ("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                      ("screen_space_reflections", False), ("allow_front_layer_translucency", False)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {name}: {prop} not set ({e})")
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(0.045, 0.06, 0.065, 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    lo = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    lo.set_editor_property("r", 0.22)                                  # opacity face-on
    hi = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    hi.set_editor_property("r", 0.85)                                  # opacity at grazing angles
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    mel.connect_material_expressions(lo, "", lerp, "A")
    mel.connect_material_expressions(hi, "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", MP.MP_OPACITY)
    for val, prop, y in ((0.02, MP.MP_ROUGHNESS, 200), (0.30, MP.MP_METALLIC, 300), (1.0, MP.MP_SPECULAR, 100)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, y)
        k.set_editor_property("r", val)
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def build_materials():
    return {
        "stone": make_mat("M_SHOP_Stone", (0.70, 0.70, 0.68), 0.70, 0.0),
        "stone2": make_mat("M_SHOP_StoneDark", (0.40, 0.41, 0.42), 0.66, 0.0),
        "concrete": make_mat("M_SHOP_Concrete", (0.56, 0.56, 0.56), 0.85, 0.0),
        "soil": make_mat("M_SHOP_Soil", (0.028, 0.028, 0.029), 0.95, 0.0),
        "dark": make_mat("M_SHOP_DarkMetal", (0.042, 0.044, 0.047), 0.38, 0.85),
        "black": make_mat("M_SHOP_Black", (0.012, 0.012, 0.014), 0.50, 0.30),
        "white": make_mat("M_SHOP_White", (0.82, 0.82, 0.80), 0.55, 0.0),
        "warmglass": make_mat("M_SHOP_WarmGlass", (1.00, 0.87, 0.68), 0.28, 0.0, emit=0.95),
        "glass": glass_mat("M_SHOP_Glass"),
        "glow": make_mat("M_SHOP_Glow", (1.00, 0.90, 0.70), 0.40, 0.0, emit=1.6),
        "awning": make_mat("M_SHOP_AwningLight", (0.76, 0.77, 0.77), 0.70, 0.0),
        "awning2": make_mat("M_SHOP_AwningDark", (0.14, 0.15, 0.16), 0.60, 0.20),
        "leaf1": make_mat("M_SHOP_LeafA", (0.050, 0.155, 0.058), 0.78, 0.0),
        "leaf2": make_mat("M_SHOP_LeafB", (0.075, 0.225, 0.095), 0.78, 0.0),
        "trunk": make_mat("M_SHOP_Trunk", (0.165, 0.165, 0.158), 0.90, 0.0),
        "shrub": make_mat("M_SHOP_Shrub", (0.060, 0.180, 0.075), 0.80, 0.0),
    }


# ------------------------------------------------------------------ ground
def ground_at(clear, x, y):
    """Ground height at (x, y) from city_clear (a downward trace)."""
    return clear.ground(x, y)


def seed_of(x, y):
    return (int(round(x)) * 73856093) ^ (int(round(y)) * 19349663) ^ 2626


# ------------------------------------------------------------------ faces
class Face:
    def __init__(self, block, side):
        self.block, self.side = block, side
        self.x0, self.x1, self.y0, self.y1 = CP.block(block)
        self.L = (self.y1 - self.y0) if side in ("E", "W") else (self.x1 - self.x0)

    def pt(self, a, d):
        if self.side == "E":
            return (self.x1 - d, self.y0 + a)
        if self.side == "W":
            return (self.x0 + d, self.y0 + a)
        if self.side == "N":
            return (self.x0 + a, self.y1 - d)
        return (self.x0 + a, self.y0 + d)

    def rect(self, a0, a1, d0, d1):
        p0, p1 = self.pt(a0, d0), self.pt(a1, d1)
        return (min(p0[0], p1[0]), max(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[1], p1[1]))

    def box(self, b, key, mat, a0, a1, d0, d1, z0, z1):
        r = self.rect(a0, a1, d0, d1)
        b.slab(key, mat, r[0], r[1], r[2], r[3], z0, z1)


def facing_toward(block, target=(-4430.0, 0.0)):
    x0, x1, y0, y1 = CP.block(block)
    dx, dy = target[0] - (x0 + x1) / 2.0, target[1] - (y0 + y1) / 2.0
    if abs(dx) >= abs(dy):
        return "E" if dx > 0 else "W"
    return "N" if dy > 0 else "S"


def door_bands(block, face):
    """(along_centre, half_keep) of every doorway on this face we must leave clear. None means skip the block."""
    z = CP.ZONE.get(block)
    bands = []
    if block in CP.REAL_BUILDINGS:
        rb = CP.REAL_BUILDINGS[block]
        if rb["kind"] == "retail":
            return None                      # a ring of walk-in shops already: no pavilion in front of it
        f = rb.get("facing") or facing_toward(block)
        if f == face.side:
            bands.append((face.L / 2.0, DOOR_KEEP))
        return bands
    if z == "paseo":
        if face.side in ("N", "S"):
            bands.append((face.L / 2.0, DOOR_KEEP))
    elif z == "landmark":
        if face.side == "S":
            bands.append((face.L / 2.0, DOOR_KEEP + 200.0))
    elif z == "enterable":
        if (block == "B-N1" and face.side == "S") or (block == "B-S1" and face.side == "N"):
            bands.append((face.L / 2.0, DOOR_KEEP + 100.0))
    return bands


# ------------------------------------------------------------------ pieces
def tree_small(b, M, x, y, gz, rng, scale=0.85):
    h = rng.uniform(210.0, 270.0) * scale
    r = rng.uniform(9.0, 13.0) * scale
    b.cyl("trunk", M["trunk"], x, y, gz, gz + h, r)
    for i in range(4):
        ang = rng.uniform(0.0, 2.0 * math.pi)
        rr = rng.uniform(0.4, 1.0) * scale
        rad = rng.uniform(66.0, 104.0) * scale
        leaf = M["leaf1"] if i % 2 == 0 else M["leaf2"]
        b.ell("crown", leaf, x + math.cos(ang) * rr * 55.0, y + math.sin(ang) * rr * 55.0,
              gz + h * rng.uniform(0.82, 1.20), rad, rad * 0.92, rad * 0.82)


def shop(face, ac, ln, clear, b, M, rng):
    a0, a1 = ac - ln / 2.0, ac + ln / 2.0
    depth = rng.uniform(390.0, 440.0)
    D1 = D0 + depth
    gx, gy = face.pt(ac, D1 * 0.55)
    g = ground_at(clear, gx, gy)
    if g is None or g > CP.G + 500.0:
        return None
    r = face.rect(a0 - 20.0, a1 + 20.0, 0.0, D1 + 20.0)
    if not clear.is_clear(r[0], r[1], r[2], r[3], g - 50.0, g + CLEAR_H, margin=45.0,
                          what=f"shop {face.block} {face.side} at {ac:.0f}"):
        return None
    clear.claim(r[0], r[1], r[2], r[3], g - 50.0, g + CLEAR_H)

    floor_top = g + 24.0
    glass_top = g + 300.0
    roof_z = g + 310.0
    # plinth, floor
    face.box(b, "plinth", M["concrete"], a0 - 18.0, a1 + 18.0, D0 - 18.0, D1 + 18.0, g - 5.0, g + 18.0)
    face.box(b, "floor", M["stone"], a0, a1, D0, D1, g + 18.0, floor_top)
    # see-through glass on the front and both ends; inside, a warm lit back wall and a lit ceiling panel
    face.box(b, "glass_front", M["glass"], a0 + 8.0, a1 - 8.0, D0, D0 + 6.0, floor_top, glass_top)
    face.box(b, "glass_w", M["glass"], a0, a0 + 6.0, D0, D1, floor_top, glass_top)
    face.box(b, "glass_e", M["glass"], a1 - 6.0, a1, D0, D1, floor_top, glass_top)
    face.box(b, "backwall", M["warmglass"], a0 + 6.0, a1 - 6.0, D1 - 10.0, D1, floor_top, glass_top)
    face.box(b, "ceiling", M["white"], a0 + 6.0, a1 - 6.0, D0 + 6.0, D1 - 10.0, glass_top - 6.0, glass_top)
    face.box(b, "ceil_light", M["glow"], a0 + ln * 0.2, a1 - ln * 0.2, D0 + depth * 0.3, D0 + depth * 0.7,
             glass_top - 9.0, glass_top - 6.0)
    # a dark interior counter seen behind the glass
    face.box(b, "counter", M["dark"], a0 + ln * 0.18, a0 + ln * 0.48, D1 - 120.0, D1 - 70.0,
             floor_top, g + 115.0)
    # frame grid: corner posts, front mullions, top rail
    face.box(b, "post", M["dark"], a0, a0 + 9.0, D0 - 5.0, D0 + 10.0, floor_top, roof_z)
    face.box(b, "post", M["dark"], a1 - 9.0, a1, D0 - 5.0, D0 + 10.0, floor_top, roof_z)
    n = max(3, int(ln / 220.0))
    for i in range(1, n):
        u = a0 + ln * i / float(n)
        face.box(b, "post", M["dark"], u - 4.0, u + 4.0, D0 - 5.0, D0 + 10.0, floor_top, roof_z)
    face.box(b, "rail", M["dark"], a0, a1, D0 - 7.0, D0 + 10.0, g + 288.0, glass_top + 10.0)
    # roof
    face.box(b, "roof", M["dark"], a0 - 30.0, a1 + 30.0, D0 - 45.0, D1 + 20.0, roof_z, g + 336.0)
    # fascia sign band and awning
    face.box(b, "fascia", M["glow"], a0 + 40.0, a1 - 40.0, D0 - 14.0, D0 - 6.0, g + 252.0, g + 286.0)
    am = M["awning"] if rng.random() < 0.55 else M["awning2"]
    face.box(b, "awning", am, a0 + 15.0, a1 - 15.0, D0 - 150.0, D0 - 4.0, g + 290.0, g + 300.0)
    face.box(b, "awningedge", M["dark"], a0 + 15.0, a1 - 15.0, D0 - 155.0, D0 - 146.0, g + 288.0, g + 300.0)
    # planter line along the block line, with a 1.6 m way in at the centre
    pl0 = a0 + 30.0
    gap = 80.0
    pa = a0 + ln * 0.42 - gap
    pb = a0 + ln * 0.58 + gap
    for (s0, s1, tree_u) in ((pl0, pa, a0 + ln * 0.18), (pb, a1 - 30.0, a1 - ln * 0.18)):
        if s1 - s0 < 120.0:
            continue
        face.box(b, "plantline", M["concrete"], s0, s1, 0.0, 42.0, g, g + 44.0)
        face.box(b, "plsoil", M["soil"], s0 + 8.0, s1 - 8.0, 8.0, 34.0, g + 44.0, g + 46.0)
        tx, ty = face.pt(tree_u, 21.0)
        tree_small(b, M, tx, ty, g + 46.0, rng)
        for k in range(3):
            u = s0 + (s1 - s0) * (0.25 + 0.25 * k)
            sx, sy = face.pt(u, 21.0)
            b.ell("shrub", M["shrub"], sx, sy, g + 70.0, 34.0, 32.0, 30.0)
    # cafe tables and chairs, two sets off the centre path
    for frac in (0.24, 0.76):
        ta = a0 + ln * frac
        tx, ty = face.pt(ta, 190.0)
        b.cyl("table", M["stone2"], tx, ty, g + 24.0, g + 72.0, 6.0)
        b.cyl("tabletop", M["white"], tx, ty, g + 72.0, g + 76.0, 38.0)
        for k in range(3):
            ang = math.radians(40.0 + k * 120.0)
            cx, cy = tx + math.cos(ang) * 62.0, ty + math.sin(ang) * 62.0
            b.box("chair", M["white"], cx, cy, g + 51.0, 40.0, 40.0, 6.0)
            b.box("chairleg", M["dark"], cx, cy, g + 36.0, 34.0, 34.0, 24.0)
            bx, by = tx + math.cos(ang) * 86.0, ty + math.sin(ang) * 86.0
            b.box("chairback", M["white"], bx, by, g + 74.0, 34.0, 6.0, 40.0, math.degrees(ang) + 90.0)
    placed["shop"] = placed.get("shop", 0) + 1
    return (a0, a1)


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    M = build_materials()
    b = Batch()

    for block in CP.blocks():
        if CP.ZONE.get(block) == "growth":
            log(f"skip {block}: growth block, job 30")
            continue
        for side in ("E", "W", "N", "S"):
            if block.startswith("A-") and side == "E":
                log(f"skip {block} E: the Paseo frontage is jobs 18-19")
                continue
            face = Face(block, side)
            bands = door_bands(block, face)
            if bands is None:
                log(f"skip {block} {side}: a retail arcade already, no pavilion in front")
                continue
            rng = random.Random(seed_of(*(face.pt(face.L / 2.0, 0.0))) + sum(ord(c) for c in side))
            made = []
            for frac in SLOTS:
                if len(made) >= PER_FACE:
                    break
                ac = face.L * frac
                for ln in LENGTHS:
                    a0, a1 = ac - ln / 2.0, ac + ln / 2.0
                    if a0 < 300.0 or a1 > face.L - 300.0:
                        continue
                    if any(a0 < e1 + 500.0 and e0 < a1 + 500.0 for (e0, e1) in made):
                        continue
                    hit = False
                    for (c, half) in bands:
                        if a0 < c + half and c - half < a1:
                            hit = True
                            break
                    if hit:
                        continue
                    got = shop(face, ac, ln, clear, b, M, rng)
                    if got is not None:
                        made.append(got)
                        log(f"shop {block} {side}: {ln / 100:.0f} m at {ac / 100:.1f} m")
                        break

    b.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass

