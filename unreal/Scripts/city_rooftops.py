"""city_rooftops: rooftop detail on the existing towers and real buildings (job 33 of the office swarm).

SWARM.md job 33, word for word:
"Rooftop detail on the existing towers: rooftop plant (HVAC units, ducts, cooling towers behind louvred screens),
water tanks, antennas and masts, window-cleaning cranes, aviation warning lights on the tallest, a helipad on one or
two, a rooftop terrace with planters on a few. **Where:** the roofs of the generated towers and the hq_kit /
bldg_types / enterable buildings, found with `Clearance.ground()` from above. Keep 4 m clear around any roof stair or
hatch. **Not on Ryan's tower.**"

What it does (prefix rtopx_, folder City/Rooftops, materials in /Game/City/Rooftops):
- Additions only. Destroys only its own rtopx_ actors first. Removes: nothing.
- city_towers (job 16) already finished every generated tower roof: parapet, louvred plant penthouse, rooftop plant,
  a window-cleaning crane, lanterns / fins / masts, and aircraft warning lights on the corners of every tower over
  80 m. So this job works on the roofs that only have a few plant boxes: the hq_kit (hqk_), bldg_types (bldk_) and
  enterable (entx_) buildings. Aviation lights on the tallest are already there (towers), so none are added.
- Scans the downtown grid on a 10 m lattice with a downward trace that also reports what it hit. A point counts as a
  roof when the hit is one of those buildings, at least 8 m above the street, and flat around it (six of eight
  neighbours at the same height). Ryan's tower is excluded by the clearance check's protected area.
- On those roofs it places, deterministically per point, HVAC units, ducts, cooling towers behind louvre fins, water
  tanks, antennas and masts, window-cleaning cranes (roofs over 40 m), terraces with planters, and a helipad on the
  highest one or two roofs with room. Every spot is checked at roof level with a 4 m margin, so it stays clear of
  stairs, hatches and the existing plant, and claims its own boxes so nothing piles up.
- Instanced: one actor per part across the whole city.

Run in the live editor (PC session only):
    py "Scripts/city_rooftops.py"
Log: city_rooftops.txt next to this script.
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

P = "rtopx_"
FOLDER = "City/Rooftops"
ASSETS = "/Game/City/Rooftops"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

STEP = 1000.0            # scan lattice (10 m)
ROOF_MIN = 800.0         # a roof must be at least this far above street G
ROOF_PREFIXES = ("hqk_", "bldk_", "entx_")   # roofs this job dresses (towx_ roofs are already finished)
CRANE_MIN = 4000.0       # window-cleaning cranes only on roofs this far above the street
FLAT_TOL = 60.0          # neighbours count as the same roof within this
FLAT_R = 320.0           # neighbour sampling radius
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 400.0           # keep 4 m clear of any roof stair or hatch
SEED = 3333

L = []
placed = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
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
        self._add(key, CUBE, mat, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, key, mat, x, y, z0, z1, r):
        h = abs(z1 - z0)
        if h < 0.01:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0))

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

    def box(self, key, mat, lx, ly, lz, sx, sy, sz):
        x, y = local(self.ox, self.oy, self.yaw, lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw)

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = local(self.ox, self.oy, self.yaw, lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz):
        x, y = local(self.ox, self.oy, self.yaw, lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw)


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    path = f"{ASSETS}/{name}"
    # check first: load_asset on a missing path logs "Failed to find object" on every first run
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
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
        "concrete": make_mat("M_Roof_Concrete", (0.58, 0.58, 0.58), 0.85, 0.0),
        "metal": make_mat("M_Roof_Metal", (0.56, 0.57, 0.59), 0.30, 1.0),
        "dark": make_mat("M_Roof_DarkMetal", (0.045, 0.047, 0.050), 0.40, 0.85),
        "black": make_mat("M_Roof_Black", (0.012, 0.012, 0.014), 0.50, 0.30),
        "white": make_mat("M_Roof_White", (0.72, 0.72, 0.71), 0.50, 0.0),
        "glass": make_mat("M_Roof_Glass", (0.05, 0.09, 0.10), 0.10, 0.40),
        "green": make_mat("M_Roof_Green", (0.05, 0.14, 0.05), 0.72, 0.0),
        "soil": make_mat("M_Roof_Soil", (0.025, 0.025, 0.026), 0.95, 0.0),
        "red": make_mat("M_Roof_RedLight", (0.75, 0.04, 0.03), 0.40, 0.0, emit=2.6),
        "grey": make_mat("M_Roof_Grey", (0.36, 0.37, 0.38), 0.60, 0.6),
    }


# ------------------------------------------------------------------ ground
def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): the same downward complex trace as Clearance.ground(); this job's
    own pieces are all destroyed at the start and only spawned at the end, so there is nothing of ours to ignore."""
    r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0), unreal.Vector(x, y, -20000.0),
                                               unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                               unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None, ""
    t = h.to_tuple()
    if not t[0]:
        return None, ""
    actor = next((v for v in t if isinstance(v, unreal.Actor)), None)
    return t[5].z, (actor.get_actor_label() if actor is not None else "")


def supported(clear, x, y, z, r):
    """True when the roof under a piece of radius r is all at height z: 8 samples on the rim and 4 halfway in, each
    within FLAT_TOL. Stops a piece hanging off a stair headhouse or a narrow roof (the scan only samples at FLAT_R)."""
    for k in range(12):
        rr = r if k < 8 else r * 0.5
        a = math.radians(k * 45.0 if k < 8 else (k - 8) * 90.0 + 45.0)
        zn = roof_at(clear, x + rr * math.cos(a), y + rr * math.sin(a))[0]
        if zn is None or abs(zn - z) > FLAT_TOL:
            return False
    return True


def seed_of(x, y):
    return (int(round(x)) * 73856093) ^ (int(round(y)) * 19349663) ^ SEED


# ------------------------------------------------------------------ roof pieces
def p_hvac(b, M, x, y, z, yaw, rng):
    f = Frame(b, x, y, z, yaw)
    f.box("hvac", M["grey"], 0.0, 0.0, 55.0, 240.0, 160.0, 110.0)
    f.box("hvac_lid", M["dark"], 0.0, 0.0, 112.0, 250.0, 170.0, 8.0)
    for ly in (-45.0, 45.0):
        f.cyl("fan", M["black"], 0.0, ly, 116.0, 132.0, 42.0)
    f.box("hvac_pipe", M["metal"], -130.0, 50.0, 40.0, 30.0, 20.0, 60.0)


def p_duct(b, M, x, y, z, yaw, rng):
    f = Frame(b, x, y, z, yaw)
    ln = rng.choice((360.0, 480.0, 600.0))
    f.box("duct", M["metal"], 0.0, 0.0, 72.0, ln, 90.0, 84.0)
    for lx in (-ln * 0.35, ln * 0.35):
        f.box("duct_supp", M["dark"], lx, 0.0, 30.0, 12.0, 110.0, 60.0)
    for i in range(int(ln / 90.0)):
        f.box("duct_rib", M["dark"], -ln / 2.0 + 45.0 + i * 90.0, 0.0, 114.0, 6.0, 96.0, 6.0)


def p_cooling(b, M, x, y, z, yaw, rng):
    f = Frame(b, x, y, z, yaw)
    f.box("cool", M["grey"], 0.0, 0.0, 130.0, 300.0, 300.0, 260.0)
    f.box("cool_trim", M["dark"], 0.0, 0.0, 262.0, 312.0, 312.0, 10.0)
    for s in (-1.0, 1.0):
        for i in range(6):
            f.box("louvre", M["dark"], s * 152.0, 0.0, 55.0 + i * 32.0, 4.0, 290.0, 18.0)
    for ly in (-70.0, 70.0):
        f.cyl("coolfan", M["black"], 0.0, ly, 266.0, 286.0, 92.0)


def p_tank(b, M, x, y, z, yaw, rng):
    f = Frame(b, x, y, z, yaw)
    for lx in (-60.0, 60.0):
        for ly in (-60.0, 60.0):
            f.cyl("tank_leg", M["dark"], lx, ly, 0.0, 90.0, 9.0)
    f.cyl("tank", M["metal"], 0.0, 0.0, 90.0, 320.0, 95.0)
    f.cyl("tank_cap", M["dark"], 0.0, 0.0, 320.0, 348.0, 100.0)
    f.box("tank_ladder", M["dark"], 100.0, 0.0, 200.0, 4.0, 34.0, 240.0)


def p_antenna(b, M, x, y, z, yaw, rng, h=800.0):
    f = Frame(b, x, y, z, yaw)
    f.box("ant_base", M["grey"], 0.0, 0.0, 30.0, 90.0, 90.0, 60.0)
    f.cyl("ant_mast", M["metal"], 0.0, 0.0, 60.0, h, 8.0)
    for i, lz in enumerate((h * 0.55, h * 0.72, h * 0.9)):
        w = 90.0 - i * 18.0
        f.box("ant_bar", M["metal"], 0.0, 0.0, lz, w, 8.0, 8.0)
        f.box("ant_bar2", M["metal"], 0.0, 0.0, lz, 8.0, w, 8.0)
    f.box("ant_light", M["red"], 0.0, 0.0, h + 12.0, 18.0, 18.0, 18.0)


def p_crane(b, M, x, y, z, yaw, rng):
    f = Frame(b, x, y, z, yaw)
    f.box("crane_base", M["concrete"], 0.0, 0.0, 25.0, 130.0, 130.0, 50.0)
    f.cyl("crane_mast", M["white"], 0.0, 0.0, 50.0, 620.0, 17.0)
    f.box("crane_jib", M["white"], 210.0, 0.0, 640.0, 640.0, 34.0, 34.0)
    f.box("crane_counter", M["dark"], -190.0, 0.0, 620.0, 110.0, 60.0, 70.0)
    f.box("crane_cab", M["glass"], 40.0, 0.0, 560.0, 50.0, 40.0, 60.0)
    f.cyl("crane_cable", M["dark"], 480.0, 0.0, 250.0, 620.0, 2.0)
    f.box("crane_hook", M["dark"], 480.0, 0.0, 235.0, 18.0, 18.0, 30.0)


def p_terrace(b, M, x, y, z, yaw, rng):
    f = Frame(b, x, y, z, yaw)
    f.box("terr_pave", M["concrete"], 0.0, 0.0, 2.0, 440.0, 440.0, 4.0)
    for lx in (-170.0, 170.0):
        for ly in (-170.0, 170.0):
            f.box("terr_pot", M["concrete"], lx, ly, 28.0, 64.0, 64.0, 56.0)
            f.box("terr_soil", M["soil"], lx, ly, 56.5, 54.0, 54.0, 2.0)
            f.ell("terr_leaf", M["green"], lx, ly, 92.0, 30.0, 30.0, 34.0)
    f.box("terr_bench", M["metal"], 0.0, -20.0, 46.0, 200.0, 42.0, 8.0)
    f.box("terr_benchback", M["metal"], 0.0, -40.0, 74.0, 200.0, 8.0, 40.0)


def p_helipad(b, M, x, y, z, yaw, rng):
    f = Frame(b, x, y, z, yaw)
    f.cyl("pad", M["dark"], 0.0, 0.0, 1.0, 7.0, 600.0)
    f.cyl("pad_ring", M["white"], 0.0, 0.0, 7.0, 8.0, 560.0)
    f.cyl("pad_in", M["dark"], 0.0, 0.0, 8.0, 9.0, 530.0)
    f.box("pad_h1", M["white"], -130.0, 0.0, 10.0, 60.0, 360.0, 2.0)
    f.box("pad_h2", M["white"], 130.0, 0.0, 10.0, 60.0, 360.0, 2.0)
    f.box("pad_h3", M["white"], 0.0, 0.0, 10.0, 200.0, 60.0, 2.0)
    for a in range(12):
        ang = math.radians(a * 30.0)
        f.box("pad_light", M["red"], 585.0 * math.cos(ang), 585.0 * math.sin(ang), 12.0, 16.0, 16.0, 10.0)


PIECES = [
    ("hvac", p_hvac, 300.0, 260.0),
    ("duct", p_duct, 420.0, 220.0),
    ("cooling", p_cooling, 320.0, 320.0),
    ("tank", p_tank, 260.0, 260.0),
    ("terrace", p_terrace, 380.0, 380.0),
]
BY_NAME = {n: (fn, rx, ry) for (n, fn, rx, ry) in PIECES}


def place_item(b, M, clear, kind, x, y, z, yaw, rng):
    fn, rx, ry = BY_NAME[kind]
    if not clear.is_clear(x - rx, x + rx, y - ry, y + ry, z + 1.0, z + 900.0, margin=MARGIN,
                          what=f"{kind} on roof at ({x:.0f},{y:.0f},{z:.0f})"):
        return False
    if not supported(clear, x, y, z, math.hypot(rx, ry)):
        return False
    fn(b, M, x, y, z, yaw, rng)
    clear.claim(x - rx, x + rx, y - ry, y + ry, z + 1.0, z + 900.0)
    placed[kind] = placed.get(kind, 0) + 1
    return True


# ------------------------------------------------------------------ scan
def scan(clear):
    x0, x1 = -55330.0, -7330.0
    y0, y1 = -37500.0, 25500.0
    cand = []
    nx = int((x1 - x0) / STEP)
    ny = int((y1 - y0) / STEP)
    for i in range(nx):
        x = x0 + (i + 0.5) * STEP
        for j in range(ny):
            y = y0 + (j + 0.5) * STEP
            z, who = roof_at(clear, x, y)
            if z is None or z < CP.G + ROOF_MIN or not who.startswith(ROOF_PREFIXES):
                continue
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))[0]
                if zn is not None and abs(zn - z) <= FLAT_TOL:
                    good += 1
            if good >= FLAT_NEED:
                cand.append((z, x, y))
    cand.sort(key=lambda c: (-c[0], c[1], c[2]))
    log(f"roof candidates: {len(cand)} flat points on {', '.join(ROOF_PREFIXES)} roofs")
    return cand


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    M = build_materials()
    b = Batch()
    cand = scan(clear)
    # a helipad on the highest one or two roofs with room (at least 100 m apart)
    pads = []
    for (z, x, y) in cand:
        if len(pads) >= 2:
            break
        if any(math.hypot(x - px, y - py) < 10000.0 for px, py in pads):
            continue
        if (clear.is_clear(x - 650.0, x + 650.0, y - 650.0, y + 650.0, z + 1.0, z + 30.0, margin=MARGIN)
                and supported(clear, x, y, z, 650.0)):
            p_helipad(b, M, x, y, z, 0.0, random.Random(seed_of(x, y)))
            clear.claim(x - 650.0, x + 650.0, y - 650.0, y + 650.0, z + 1.0, z + 220.0)
            placed["helipad"] = placed.get("helipad", 0) + 1
            pads.append((x, y))
            log(f"helipad on roof at ({x:.0f},{y:.0f},{z:.0f})")
    if not pads:
        log("no flat roof with room for a helipad")

    for (z, x, y) in cand:
        rng = random.Random(seed_of(x, y))
        yaw = rng.uniform(0.0, 360.0)
        table = [("hvac", 3), ("duct", 2), ("cooling", 1), ("tank", 2), ("terrace", 1), ("ant", 1)]
        if z - CP.G >= CRANE_MIN:
            table.append(("crane", 1))
        r = rng.uniform(0.0, sum(w for _, w in table))
        kind = table[-1][0]
        for k, w in table:
            r -= w
            if r <= 0.0:
                kind = k
                break
        if kind == "ant":
            if clear.is_clear(x - 90, x + 90, y - 90, y + 90, z + 1.0, z + 1100.0, margin=MARGIN,
                              what=f"antenna on roof at ({x:.0f},{y:.0f},{z:.0f})"):
                p_antenna(b, M, x, y, z, yaw, rng, h=rng.uniform(650.0, 1000.0))
                clear.claim(x - 90, x + 90, y - 90, y + 90, z + 1.0, z + 1100.0)
                placed["antenna"] = placed.get("antenna", 0) + 1
        elif kind == "crane":
            if clear.is_clear(x - 560, x + 560, y - 560, y + 560, z + 1.0, z + 700.0, margin=MARGIN,
                              what=f"crane on roof at ({x:.0f},{y:.0f},{z:.0f})") and supported(clear, x, y, z, 300.0):
                p_crane(b, M, x, y, z, yaw, rng)
                clear.claim(x - 560, x + 560, y - 560, y + 560, z + 1.0, z + 700.0)
                placed["crane"] = placed.get("crane", 0) + 1
        else:
            place_item(b, M, clear, kind, x, y, z, yaw, rng)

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

