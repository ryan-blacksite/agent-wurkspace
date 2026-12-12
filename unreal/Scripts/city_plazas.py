"""city_plazas: plazas and pocket parks on the free block corners, and the AXIS median (job 25 of the office swarm).

SWARM.md job 25, word for word:
"Plazas and pocket parks: stone paving a step above the sidewalk, planters with real trees and low shrubs, a water
feature or two (shallow reflecting pool, jets), seating walls, light bollards, a sculpture in steel or stone on the
bigger ones. **Where:** the front corners of every block where the corner is clear (a 20-35 m square at the street
corner, inside the block line), and the AXIS boulevard's central median west of the Paseo. Not on growth blocks
(job 30)."

What it does (prefix plzx_, folder City/Plazas, materials in /Game/City/Plazas):
- Additions only. Destroys only its own plzx_ actors at the start. Removes: nothing.
- For every block that is not a growth block, at each of its four corners it tries a 35, 30, 25 then 20 m square set
  inside the block line, and keeps the largest one city_clear says is clear (a podium or tower makes it shrink or
  skip, and the skip is logged). On the square it builds: a stone platform one step above the sidewalk, a stone
  border, planters with real trees and low shrubs, seating walls, light bollards, and on the bigger squares a shallow
  reflecting pool with jets or a steel / stone sculpture.
- Also lays out the AXIS boulevard's planted central median between the Paseo and the west avenue (the AXIS is a
  normal cross street in city_grid, so the median is this job's to make): raised stone and kerbs, trees, clipped
  shrubs, light bollards and benches, with a long shallow pool on one segment. It stops 12 m short of every avenue
  crossing, which job 32 owns, and leaves the carriageway 6.5 m clear each side.
- Every height is a downward trace, never a guess; every square, median segment and piece is checked with
  Clearance before it is built. Everything is instanced: one actor per part across the whole city.
- No browns: whites, light and mid greys, dark metal, glass, and greens.

Run in the live editor (PC session only):
    py "Scripts/city_plazas.py"
Log: city_plazas.txt next to this script.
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

P = "plzx_"
FOLDER = "City/Plazas"
ASSETS = "/Game/City/Plazas"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

STEP = 15.0                     # plaza paving one step (15 cm) above the sidewalk
SIZES = (3500.0, 3000.0, 2500.0, 2000.0)
CLEAR_H = 800.0                 # clear height checked above the paving for the whole square
AXIS_CLEAR = 1200.0             # keep 12 m off every avenue crossing on the AXIS
AXIS_W = 300.0                  # AXIS median half width (6 m median)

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

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0):
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0))

    def slab(self, key, mat, x0, x1, y0, y1, z0, z1):
        sx = abs(x1 - x0)
        sy = abs(y1 - y0)
        sz = abs(z1 - z0)
        if sx < 0.01 or sy < 0.01 or sz < 0.01:
            return
        self.box(key, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, sx, sy, sz)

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


def local(x, y, yaw, lx, ly):
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    def __init__(self, b, ox, oy, oz, yaw):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, pitch=0.0):
        x, y = local(self.ox, self.oy, self.yaw, lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw, pitch)

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = local(self.ox, self.oy, self.yaw, lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz):
        x, y = local(self.ox, self.oy, self.yaw, lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw)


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


def build_materials():
    return {
        "stone": make_mat("M_PLZ_Stone", (0.72, 0.72, 0.70), 0.72, 0.0),
        "stone2": make_mat("M_PLZ_StoneDark", (0.42, 0.43, 0.44), 0.66, 0.0),
        "concrete": make_mat("M_PLZ_Concrete", (0.56, 0.56, 0.56), 0.85, 0.0),
        "soil": make_mat("M_PLZ_Soil", (0.028, 0.028, 0.029), 0.95, 0.0),
        "dark": make_mat("M_PLZ_DarkMetal", (0.045, 0.047, 0.050), 0.40, 0.85),
        "black": make_mat("M_PLZ_Black", (0.012, 0.012, 0.014), 0.50, 0.30),
        "steel": make_mat("M_PLZ_Steel", (0.55, 0.57, 0.60), 0.28, 1.0),
        "white": make_mat("M_PLZ_White", (0.82, 0.82, 0.80), 0.55, 0.0),
        "water": make_mat("M_PLZ_Water", (0.018, 0.065, 0.085), 0.05, 0.20),
        "jet": make_mat("M_PLZ_Jet", (0.72, 0.88, 0.96), 0.30, 0.0, emit=1.5),
        "glow": make_mat("M_PLZ_Glow", (1.00, 0.88, 0.66), 0.40, 0.0, emit=1.7),
        "leaf1": make_mat("M_PLZ_LeafA", (0.048, 0.150, 0.055), 0.78, 0.0),
        "leaf2": make_mat("M_PLZ_LeafB", (0.075, 0.230, 0.095), 0.78, 0.0),
        "leaf3": make_mat("M_PLZ_LeafC", (0.035, 0.110, 0.045), 0.82, 0.0),
        "trunk": make_mat("M_PLZ_Trunk", (0.165, 0.165, 0.158), 0.90, 0.0),
        "shrub": make_mat("M_PLZ_Shrub", (0.060, 0.185, 0.075), 0.80, 0.0),
    }


# ------------------------------------------------------------------ ground
STREET_RISE = 150.0       # highest ground above street level (CP.G) a piece may stand on, cm


def ground_at(clear, x, y):
    """Ground height at (x, y) from city_clear (a downward trace)."""
    z = clear.ground(x, y)
    # Dec 11: west of x ~-43000 the coast terrain (bay_coast_terrain) covers the grid's edge, up to 24 m above the
    # street, and pieces were landing on the hillside. Street pieces belong at street level: no ground up there.
    if z is not None and z > CP.G + STREET_RISE:
        return None
    return z


def seed_of(x, y):
    return (int(round(x)) * 73856093) ^ (int(round(y)) * 19349663) ^ 2525


# ------------------------------------------------------------------ plants
def tree(b, M, x, y, gz, rng, scale=1.0):
    h = rng.uniform(230.0, 330.0) * scale
    r = rng.uniform(10.0, 15.0) * scale
    b.cyl("trunk", M["trunk"], x, y, gz, gz + h, r)
    n = rng.randint(4, 6)
    for i in range(n):
        ang = rng.uniform(0.0, 2.0 * math.pi)
        rr = rng.uniform(0.45, 1.15) * scale
        leaf = (M["leaf1"], M["leaf2"], M["leaf3"])[i % 3]
        cz = gz + h * rng.uniform(0.82, 1.30)
        rad = rng.uniform(78.0, 128.0) * scale
        b.ell(("crown1", "crown2", "crown3")[i % 3], leaf,
              x + math.cos(ang) * rr * 62.0, y + math.sin(ang) * rr * 62.0, cz,
              rad, rad * rng.uniform(0.85, 1.05), rad * rng.uniform(0.75, 0.95))


def shrub(b, M, x, y, gz, rng, r=36.0):
    b.ell("shrub", M["shrub"], x, y, gz + r * 0.55,
          r * rng.uniform(0.9, 1.2), r * rng.uniform(0.8, 1.1), r * rng.uniform(0.6, 0.9))


# ------------------------------------------------------------------ plaza
def plaza_corner(block, bx0, bx1, by0, by1, cx, cy, sx, sy, clear, b, M):
    S = None
    for cand in SIZES:
        xr0, xr1 = sorted((cx, cx + sx * cand))
        yr0, yr1 = sorted((cy, cy + sy * cand))
        g = ground_at(clear, (xr0 + xr1) / 2.0, (yr0 + yr1) / 2.0)
        if g is None or g > CP.G + 500.0:      # a roof, not the lot: the corner is under a building
            continue
        if clear.blocked_by(xr0, xr1, yr0, yr1, g + 5.0, g + CLEAR_H, margin=50.0) is None:
            S = cand
            break
    if S is None:
        log(f"skip corner {block} ({cx:.0f},{cy:.0f}): no clear 20 m square")
        return

    xr0, xr1 = sorted((cx, cx + sx * S))
    yr0, yr1 = sorted((cy, cy + sy * S))
    gx, gy = (xr0 + xr1) / 2.0, (yr0 + yr1) / 2.0
    g = ground_at(clear, gx, gy)
    if g is None or g > CP.G + 500.0:
        return
    why = clear.blocked_by(xr0, xr1, yr0, yr1, g + 5.0, g + CLEAR_H, margin=50.0)
    if why is not None:
        log(f"skip corner {block}: {S / 100:.0f} m square blocked by {why}")
        return
    clear.claim(xr0, xr1, yr0, yr1, g - 50.0, g + CLEAR_H)

    side_x = ground_at(clear, cx - sx * 150.0, cy)
    side_y = ground_at(clear, cx, cy - sy * 150.0)
    sides = [v for v in (side_x, side_y) if v is not None]
    base = max(sides) if sides else g + 17.0
    top = max(base + STEP, g + 30.0)

    rng = random.Random(seed_of(cx, cy))
    occ = []

    def ftake(u0, u1, v0, v1):
        for (a0, a1, c0, c1) in occ:
            if u0 < a1 and a0 < u1 and v0 < c1 and c0 < v1:
                return False
        occ.append((min(u0, u1), max(u0, u1), min(v0, v1), max(v0, v1)))
        return True

    def frm(u0, u1, v0, v1):
        xa, xb = cx + sx * u0, cx + sx * u1
        ya, yb = cy + sy * v0, cy + sy * v1
        return (min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb))

    def fbox(key, mat, u0, u1, v0, v1, z0, z1):
        w = frm(u0, u1, v0, v1)
        b.slab(key, mat, w[0], w[1], w[2], w[3], z0, z1)

    def fpoint(u, v):
        return cx + sx * u, cy + sy * v

    # platform and border
    fbox("pave", M["stone"], 0.0, S, 0.0, S, g - 5.0, top)
    fbox("border_s", M["stone2"], 0.0, S, 0.0, 35.0, top, top + 2.0)
    fbox("border_n", M["stone2"], 0.0, S, S - 35.0, S, top, top + 2.0)
    fbox("border_w", M["stone2"], 0.0, 35.0, 35.0, S - 35.0, top, top + 2.0)
    fbox("border_e", M["stone2"], S - 35.0, S, 35.0, S - 35.0, top, top + 2.0)

    # feature in the middle: water pool, or a sculpture on the biggest squares
    fh = 0.17 * S
    fu0, fu1 = 0.5 * S - fh, 0.5 * S + fh
    fv0, fv1 = 0.5 * S - fh, 0.5 * S + fh
    feature = None
    if S >= 3000.0:
        feature = "sculpture" if (S >= 3500.0 and rng.random() < 0.45) else "water"
    if feature and ftake(fu0, fu1, fv0, fv1):
        if feature == "water":
            rim = 32.0
            fbox("poolfloor", M["black"], fu0, fu1, fv0, fv1, top, top + 8.0)
            fbox("poolrim_s", M["stone2"], fu0, fu1, fv0, fv0 + rim, top, top + 44.0)
            fbox("poolrim_n", M["stone2"], fu0, fu1, fv1 - rim, fv1, top, top + 44.0)
            fbox("poolrim_w", M["stone2"], fu0, fu0 + rim, fv0 + rim, fv1 - rim, top, top + 44.0)
            fbox("poolrim_e", M["stone2"], fu1 - rim, fu1, fv0 + rim, fv1 - rim, top, top + 44.0)
            fbox("water", M["water"], fu0 + rim, fu1 - rim, fv0 + rim, fv1 - rim, top + 26.0, top + 30.0)
            mx, my = fpoint(0.5 * S, 0.5 * S)
            for k in range(3):
                b.cyl("jet", M["jet"], mx + (k - 1) * 95.0, my, top + 30.0,
                      top + 30.0 + (70.0 if k != 1 else 110.0), 4.0)
            fbox("jetbase", M["dark"], 0.5 * S - 130.0, 0.5 * S + 130.0,
                 0.5 * S - 25.0, 0.5 * S + 25.0, top + 30.0, top + 36.0)
            clear.claim(*frm(fu0, fu1, fv0, fv1), top, top + 44.0)
            placed["water"] = placed.get("water", 0) + 1
        else:
            p = 0.24 * S * 0.5
            fbox("splinth", M["concrete"], 0.5 * S - p, 0.5 * S + p, 0.5 * S - p, 0.5 * S + p, top, top + 42.0)
            fbox("scap", M["stone2"], 0.5 * S - p + 12.0, 0.5 * S + p - 12.0,
                 0.5 * S - p + 12.0, 0.5 * S + p - 12.0, top + 42.0, top + 44.0)
            f = Frame(b, *fpoint(0.5 * S, 0.5 * S), top + 44.0, rng.uniform(-20.0, 20.0))
            zc = 0.0
            for i in range(4):
                hgt = rng.uniform(105.0, 155.0)
                f.box("mast", M["steel"], 0.0, 0.0, zc + hgt / 2.0, 34.0 - i * 4.0, 34.0 - i * 4.0, hgt, 18.0 * i)
                zc += hgt
            for i in range(3):
                f.box("blade", M["steel"], 0.0, 0.0, zc - 60.0 - i * 90.0,
                      rng.uniform(240.0, 340.0), 26.0, 54.0, rng.uniform(-40.0, 40.0))
            f.ell("orb", M["white"], 0.0, 0.0, zc + 55.0, 46.0, 46.0, 46.0)
            clear.claim(*frm(fu0, fu1, fv0, fv1), top, top + zc + 130.0)
            placed["sculpture"] = placed.get("sculpture", 0) + 1

    # planters on the two inner edges, each with a tree and low shrubs
    pl = 0.10 * S
    for i, uu in enumerate((0.20 * S, 0.50 * S, 0.80 * S)):
        u0, u1 = uu - 0.085 * S, uu + 0.085 * S
        v1 = S - 55.0
        v0 = v1 - pl
        if not ftake(u0, u1, v0, v1):
            continue
        fbox("planter", M["concrete"], u0, u1, v0, v1, top, top + 48.0)
        fbox("soil", M["soil"], u0 + 10.0, u1 - 10.0, v0 + 10.0, v1 - 10.0, top + 48.0, top + 50.0)
        px, py = fpoint((u0 + u1) / 2.0, (v0 + v1) / 2.0 - 12.0)
        tree(b, M, px, py, top + 50.0, rng, rng.uniform(0.9, 1.15))
        for k in range(3):
            sxp, syp = fpoint((u0 + u1) / 2.0 + (k - 1) * 0.055 * S, v0 + (v1 - v0) * 0.35)
            shrub(b, M, sxp, syp, top + 50.0, rng, 30.0)
        placed["planter"] = placed.get("planter", 0) + 1
    for i, vv in enumerate((0.35 * S, 0.65 * S)):
        u1 = S - 55.0
        u0 = u1 - pl
        v0, v1 = vv - 0.085 * S, vv + 0.085 * S
        if not ftake(u0, u1, v0, v1):
            continue
        fbox("planter", M["concrete"], u0, u1, v0, v1, top, top + 48.0)
        fbox("soil", M["soil"], u0 + 10.0, u1 - 10.0, v0 + 10.0, v1 - 10.0, top + 48.0, top + 50.0)
        px, py = fpoint((u0 + u1) / 2.0 - 12.0, (v0 + v1) / 2.0)
        tree(b, M, px, py, top + 50.0, rng, rng.uniform(0.9, 1.1))
        for k in range(2):
            sxp, syp = fpoint(u0 + (u1 - u0) * 0.35, (v0 + v1) / 2.0 + (k - 0.5) * 0.055 * S)
            shrub(b, M, sxp, syp, top + 50.0, rng, 28.0)
        placed["planter"] = placed.get("planter", 0) + 1

    # seating walls just inside the planters, clear of the centre feature
    for a0, a1, vv in ((0.28 * S, 0.46 * S, 0.80 * S), (0.54 * S, 0.72 * S, 0.80 * S)):
        if ftake(a0, a1, vv - 22.0, vv + 22.0):
            fbox("seatwall", M["concrete"], a0, a1, vv - 22.0, vv + 22.0, top, top + 45.0)
            placed["seatwall"] = placed.get("seatwall", 0) + 1
    for b0, b1, uu in ((0.28 * S, 0.46 * S, 0.80 * S), (0.54 * S, 0.72 * S, 0.80 * S)):
        if ftake(uu - 22.0, uu + 22.0, b0, b1):
            fbox("seatwall", M["concrete"], uu - 22.0, uu + 22.0, b0, b1, top, top + 45.0)
            placed["seatwall"] = placed.get("seatwall", 0) + 1

    # light bollards along the two street edges
    for vv in (0.10 * S, 0.26 * S, 0.42 * S, 0.58 * S, 0.74 * S, 0.90 * S):
        for uu in (0.035 * S,):
            if ftake(uu - 9.0, uu + 9.0, vv - 9.0, vv + 9.0):
                x, y = fpoint(uu, vv)
                b.cyl("bollard", M["dark"], x, y, top, top + 84.0, 8.0)
                b.cyl("bollard_glow", M["glow"], x, y, top + 84.0, top + 90.0, 8.2)
                placed["bollard"] = placed.get("bollard", 0) + 1
    for uu in (0.10 * S, 0.26 * S, 0.42 * S, 0.58 * S, 0.74 * S, 0.90 * S):
        for vv in (0.035 * S,):
            if ftake(uu - 9.0, uu + 9.0, vv - 9.0, vv + 9.0):
                x, y = fpoint(uu, vv)
                b.cyl("bollard", M["dark"], x, y, top, top + 84.0, 8.0)
                b.cyl("bollard_glow", M["glow"], x, y, top + 84.0, top + 90.0, 8.2)
                placed["bollard"] = placed.get("bollard", 0) + 1

    placed["plaza"] = placed.get("plaza", 0) + 1
    log(f"plaza {block} corner ({cx:.0f},{cy:.0f}): {S / 100:.0f} m square, top {top:.0f}"
        + (f", {feature}" if feature else ""))


# ------------------------------------------------------------------ AXIS median
AXIS_GAPS = [(-16330.0, -7330.0), (-28330.0, -19330.0), (-40330.0, -31330.0), (-52330.0, -43330.0)]


def axis_segment(clear, b, M, x0, x1, rng, with_pool):
    g = ground_at(clear, (x0 + x1) / 2.0, 0.0)
    if g is None:
        log(f"skip AXIS median {x0:.0f}..{x1:.0f}: no ground")
        return
    top = g + 17.0
    why = clear.blocked_by(x0, x1, -AXIS_W, AXIS_W, g + 5.0, g + 700.0, margin=60.0)
    if why is not None:
        log(f"skip AXIS median {x0:.0f}..{x1:.0f}: blocked by {why}")
        return
    clear.claim(x0, x1, -AXIS_W, AXIS_W, g - 50.0, g + 700.0)

    b.slab("med_pave", M["stone"], x0, x1, -AXIS_W + 25.0, AXIS_W - 25.0, g - 2.0, top)
    for s in (-1.0, 1.0):
        b.slab("med_kerb", M["stone2"], x0, x1,
               s * (AXIS_W - 25.0) if s > 0 else -AXIS_W,
               AXIS_W if s > 0 else -(AXIS_W - 25.0), g - 2.0, top + 2.0)

    px0 = px1 = None
    if with_pool and (x1 - x0) > 4000.0:
        mid = (x0 + x1) / 2.0
        px0, px1 = mid - 600.0, mid + 600.0
        b.slab("med_soil", M["soil"], x0 + 30.0, px0 - 20.0, -190.0, 190.0, top, top + 1.0)
        b.slab("med_soil", M["soil"], px1 + 20.0, x1 - 30.0, -190.0, 190.0, top, top + 1.0)
        b.slab("med_poolfloor", M["black"], px0, px1, -170.0, 170.0, top, top + 8.0)
        b.slab("med_poolrim", M["stone2"], px0, px1, -190.0, -160.0, top, top + 40.0)
        b.slab("med_poolrim", M["stone2"], px0, px1, 160.0, 190.0, top, top + 40.0)
        b.slab("med_poolrim", M["stone2"], px0, px0 + 30.0, -160.0, 160.0, top, top + 40.0)
        b.slab("med_poolrim", M["stone2"], px1 - 30.0, px1, -160.0, 160.0, top, top + 40.0)
        b.slab("med_water", M["water"], px0 + 30.0, px1 - 30.0, -160.0, 160.0, top + 24.0, top + 28.0)
        for k in (-1, 0, 1):
            b.cyl("med_jet", M["jet"], mid + k * 260.0, 0.0, top + 28.0, top + 28.0 + (80.0 if k else 125.0), 4.0)
        placed["median_pool"] = placed.get("median_pool", 0) + 1
    else:
        b.slab("med_soil", M["soil"], x0 + 30.0, x1 - 30.0, -190.0, 190.0, top, top + 1.0)

    start = x0 + 500.0
    end = x1 - 500.0
    x = start + rng.uniform(0.0, 300.0)
    i = 0
    while x < end - 100.0:
        if px0 is None or x < px0 - 350.0 or x > px1 + 350.0:
            b.cyl("med_grate", M["dark"], x, 0.0, top + 1.0, top + 4.0, 52.0)
            tree(b, M, x, 0.0, top + 4.0, rng, rng.uniform(0.95, 1.2))
            for s in (-1.0, 1.0):
                shrub(b, M, x + rng.uniform(-60.0, 60.0), s * 140.0, top + 1.0, rng, 34.0)
            placed["median_tree"] = placed.get("median_tree", 0) + 1
        if i % 2 == 0:
            bx = x + 240.0
            if bx < end and (px0 is None or bx < px0 - 120.0 or bx > px1 + 120.0):
                for s in (-1.0, 1.0):
                    b.cyl("med_bollard", M["dark"], bx, s * (AXIS_W - 55.0), top, top + 76.0, 7.0)
                    b.cyl("med_bollard_glow", M["glow"], bx, s * (AXIS_W - 55.0), top + 76.0, top + 82.0, 7.2)
                placed["median_bollard"] = placed.get("median_bollard", 0) + 2
        x += 1500.0
        i += 1

    # two benches on the median, in the first gap between trees
    for s in (-1.0, 1.0):
        bx = x0 + 900.0 + (0.0 if s < 0 else 700.0)
        if px0 is None or bx < px0 - 200.0 or bx > px1 + 200.0:
            b.slab("med_bench", M["stone"], bx - 90.0, bx + 90.0, s * 120.0 - 26.0, s * 120.0 + 26.0, top + 1.0, top + 46.0)
            b.slab("med_benchback", M["stone"], bx - 90.0, bx + 90.0, s * 120.0 + s * 18.0,
                   s * 120.0 + s * 30.0, top + 46.0, top + 82.0)
            placed["median_bench"] = placed.get("median_bench", 0) + 1

    placed["median_segment"] = placed.get("median_segment", 0) + 1
    log(f"AXIS median {x0:.0f}..{x1:.0f}: {((x1 - x0) / 100.0):.0f} m" + (", with pool" if px0 else ""))


def build_axis(clear, b, M, rng):
    for i, (g0, g1) in enumerate(AXIS_GAPS):
        x0 = g0 + AXIS_CLEAR
        x1 = g1 - AXIS_CLEAR
        if x1 - x0 < 1200.0:
            continue
        axis_segment(clear, b, M, x0, x1, rng, with_pool=(i == 0))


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
    rng = random.Random(2525)

    for block in CP.blocks():
        if CP.ZONE.get(block) == "growth":
            log(f"skip block {block}: growth block, job 30")
            continue
        x0, x1, y0, y1 = CP.block(block)
        corners = (
            (x0, y0, +1, +1), (x1, y0, -1, +1),   # south-west, south-east (inward x, inward y)
            (x0, y1, +1, -1), (x1, y1, -1, -1),   # north-west, north-east
        )
        for (cx, cy, sx, sy) in corners:
            plaza_corner(block, x0, x1, y0, y1, cx, cy, sx, sy, clear, b, M)

    build_axis(clear, b, M, rng)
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

