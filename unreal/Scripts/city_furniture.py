"""city_furniture: street furniture and lighting on the grid sidewalks (job 27 of the office swarm).

SWARM.md job 27, word for word:
"Benches, litter bins, bike racks with bikes, bus shelters with glass and a lit ad panel (invented ads), bollards,
planters, newspaper boxes, a few kiosks. **Where:** the 5 m sidewalks of the grid streets and the AXIS
(`city_plan.SIDEWALK`), in the gaps between the lamps and trees `trafx_` already placed; keep a 2 m walking lane clear
along the building side. Not on the Paseo promenade (job 19) and not on corners (job 32 owns the crossing corners)."

What it does (label prefix furnx_, folder City/Furniture, new assets only in /Game/City/Furniture):
- Additions only. At the start it destroys only its own furnx_ actors; it never moves, replaces or deletes anything
  else, and its "Removes" is nothing.
- Walks both 5 m sidewalks of every grid street (the 4 avenues and the 6 cross streets incl. the AXIS), 15 m clear of
  every intersection so job 32 keeps the crossing corners. Every spot is checked with city_clear.Clearance before it
  is built and claimed after, so nothing lands on an existing lamp, tree, door, car or another new piece.
- Between the lamps and trees trafx_ already placed, keeping the 2 m walking lane along the building line clear, it
  places benches, litter bins, bike racks with parked bikes, bollards, planters, newspaper boxes, a few kiosks, and
  bus shelters with a lit ad panel (avenues, about every 250 m). The look is modern: white, light/mid grey, glass,
  brushed and dark metal, black. No browns.
- Everything is instanced: one actor carries every instance of one part across the whole city.

Run in the live editor (PC session only, after Bridget's batch):
    py "Scripts/city_furniture.py"
Log: city_furniture.txt next to this script.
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

P = "furnx_"
FOLDER = "City/Furniture"
ASSETS = "/Game/City/Furniture"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

PAD = 1500.0          # keep 15 m clear of every intersection (job 32 owns the corners)
LANE = 275.0          # centre of the furniture band, measured from the building line (leaves >2 m to walk)
LAMP_OFF = 340.0      # larger pieces sit a little further out, still inside the 5 m sidewalk
SEED = 2727

# lateral offset from the building line and clearance box (radius, height) per kind
OFF = {"bench": LANE, "bin": LANE, "rack": LANE, "bollard": LANE, "planter": LANE,
       "newsbox": LANE, "kiosk": LAMP_OFF, "shelter": LAMP_OFF}
RAD = {"bench": 120.0, "bin": 70.0, "rack": 120.0, "bollard": 45.0, "planter": 110.0,
       "newsbox": 70.0, "kiosk": 150.0, "shelter": 250.0}
HGT = {"bench": 95.0, "bin": 100.0, "rack": 95.0, "bollard": 100.0, "planter": 105.0,
       "newsbox": 115.0, "kiosk": 265.0, "shelter": 275.0}

CYCLE = [("bench", 3), ("bin", 3), ("rack", 2), ("bollard", 3), ("planter", 2), ("newsbox", 1), ("kiosk", 1)]

L = []
placed = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


STREET_RISE = 150.0       # highest ground above street level (CP.G) a piece may stand on, cm


def ground_at(clear, x, y):
    """Top z under (x, y), from city_clear's downward trace (it ignores this job's own prefix)."""
    z = clear.ground(x, y)
    # Dec 11: west of x ~-43000 the coast terrain (bay_coast_terrain) covers the grid's edge, up to 24 m above the
    # street, and pieces were landing on the hillside. Street pieces belong at street level: no ground up there.
    if z is not None and z > CP.G + STREET_RISE:
        return None
    return z


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat_list, transforms):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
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
    """Queues instances by (part) and turns each queue into one ISM actor across the whole city."""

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


def to_world(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """Local frame: +x faces the road, +y runs along the sidewalk, z is up from the sidewalk top."""

    def __init__(self, b, ox, oy, oz, yaw):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def box(self, key, mat, lx, ly, lz, sx, sy, sz):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw)

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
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
        "concrete": make_mat("M_Furn_Concrete", (0.60, 0.60, 0.60), 0.80, 0.0),
        "metal": make_mat("M_Furn_Metal", (0.56, 0.57, 0.59), 0.32, 1.0),
        "dark": make_mat("M_Furn_DarkMetal", (0.045, 0.047, 0.050), 0.42, 0.85),
        "black": make_mat("M_Furn_Black", (0.012, 0.012, 0.014), 0.50, 0.30),
        "white": make_mat("M_Furn_White", (0.72, 0.72, 0.71), 0.55, 0.0),
        "glass": make_mat("M_Furn_Glass", (0.05, 0.09, 0.10), 0.08, 0.40),
        "bench": make_mat("M_Furn_Bench", (0.34, 0.35, 0.36), 0.55, 0.0),
        "soil": make_mat("M_Furn_Soil", (0.025, 0.025, 0.026), 0.95, 0.0),
        "green": make_mat("M_Furn_Green", (0.045, 0.13, 0.05), 0.72, 0.0),
        "ad": make_mat("M_Furn_Ad", (0.92, 0.88, 0.74), 0.40, 0.0, emit=2.4),
    }


# ------------------------------------------------------------------ piece builders
def b_bench(f, rng, M, k):
    for i in range(5):
        f.box(k + "_seat", M["bench"], -20.0 + i * 10.0, 0.0, 44.0, 9.0, 170.0, 5.0)
    for z in (58.0, 70.0, 82.0):
        f.box(k + "_back", M["bench"], -30.0, 0.0, z, 6.0, 170.0, 5.0)
    for ly in (-78.0, 78.0):
        f.box(k + "_leg", M["dark"], -2.0, ly, 22.0, 50.0, 7.0, 44.0)
    for ly in (-86.0, 86.0):
        f.box(k + "_arm", M["dark"], -4.0, ly, 46.0, 60.0, 5.0, 4.0)


def b_bin(f, rng, M, k):
    f.cyl(k + "_foot", M["metal"], 0.0, 0.0, 0.0, 5.0, 24.0)
    f.cyl(k + "_body", M["dark"], 0.0, 0.0, 5.0, 86.0, 22.0)
    f.cyl(k + "_lid", M["metal"], 0.0, 0.0, 86.0, 94.0, 24.0)
    f.box(k + "_slot", M["black"], 22.0, 0.0, 84.0, 2.0, 22.0, 10.0)


def b_rack(f, rng, M, k):
    for ly in (-70.0, 0.0, 70.0):
        for dy in (-28.0, 28.0):
            f.cyl(k + "_post", M["metal"], 0.0, ly + dy, 0.0, 78.0, 3.5)
        f.box(k + "_top", M["metal"], 0.0, ly, 78.0, 7.0, 62.0, 7.0)
    # one parked bike per rack (two wheels, a frame, seat and bars), local x = the bike's length
    for wx in (-34.0, 34.0):
        f.ell(k + "_wheel", M["dark"], wx, 0.0, 33.0, 33.0, 3.0, 33.0)
    f.box(k + "_frame", M["metal"], 0.0, 0.0, 45.0, 62.0, 3.0, 4.0)
    f.box(k + "_seat", M["black"], -24.0, 0.0, 58.0, 18.0, 6.0, 6.0)
    f.box(k + "_bars", M["black"], 30.0, 0.0, 56.0, 4.0, 40.0, 4.0)


def b_bollard(f, rng, M, k):
    f.cyl(k + "_stem", M["dark"], 0.0, 0.0, 0.0, 86.0, 11.0)
    f.cyl(k + "_cap", M["metal"], 0.0, 0.0, 86.0, 96.0, 12.0)


def b_planter(f, rng, M, k):
    f.box(k + "_pot", M["concrete"], 0.0, 0.0, 30.0, 60.0, 110.0, 60.0)
    f.box(k + "_soil", M["soil"], 0.0, 0.0, 60.5, 52.0, 102.0, 2.0)
    for dy in (-32.0, 0.0, 32.0):
        rx = rng.uniform(20.0, 26.0)
        ry = rng.uniform(20.0, 26.0)
        f.ell(k + "_leaf", M["green"], rng.uniform(-6.0, 6.0), dy, 60.0 + rng.uniform(14.0, 24.0),
              rx, ry, rng.uniform(14.0, 20.0))


def b_newsbox(f, rng, M, k):
    for ly in (-15.0, 15.0):
        f.box(k + "_leg", M["dark"], 0.0, ly, 10.0, 6.0, 4.0, 20.0)
    f.box(k + "_body", M["white"], 0.0, 0.0, 55.0, 45.0, 40.0, 90.0)
    f.box(k + "_top", M["dark"], 0.0, 0.0, 102.0, 48.0, 43.0, 6.0)
    f.box(k + "_ad", M["ad"], 23.0, 0.0, 62.0, 2.0, 30.0, 42.0)


def b_kiosk(f, rng, M, k):
    f.box(k + "_body", M["white"], 0.0, 0.0, 120.0, 150.0, 200.0, 240.0)
    f.box(k + "_roof", M["dark"], 0.0, 0.0, 245.0, 172.0, 222.0, 10.0)
    f.box(k + "_counter", M["metal"], 90.0, 0.0, 105.0, 30.0, 180.0, 6.0)
    f.box(k + "_window", M["glass"], 76.0, 20.0, 85.0, 2.0, 60.0, 120.0)
    f.box(k + "_sign", M["ad"], 77.0, 0.0, 176.0, 2.0, 140.0, 58.0)


def b_shelter(f, rng, M, k):
    f.box(k + "_roof", M["metal"], 40.0, 0.0, 250.0, 220.0, 460.0, 8.0)
    f.box(k + "_back", M["glass"], -45.0, 0.0, 115.0, 4.0, 440.0, 210.0)
    for ly in (-220.0, 220.0):
        f.box(k + "_side", M["glass"], 50.0, ly, 115.0, 180.0, 4.0, 210.0)
    f.box(k + "_seat", M["bench"], 0.0, 0.0, 45.0, 40.0, 300.0, 6.0)
    for ly in (-120.0, 120.0):
        f.box(k + "_seatleg", M["dark"], 0.0, ly, 22.0, 30.0, 6.0, 44.0)
    for lx, ly in ((130.0, -220.0), (130.0, 220.0), (-45.0, -220.0), (-45.0, 220.0)):
        f.box(k + "_post", M["dark"], lx, ly, 125.0, 8.0, 8.0, 250.0)
    f.box(k + "_ad", M["ad"], 42.0, 200.0, 150.0, 10.0, 120.0, 200.0)


BUILD = {"bench": b_bench, "bin": b_bin, "rack": b_rack, "bollard": b_bollard, "planter": b_planter,
         "newsbox": b_newsbox, "kiosk": b_kiosk, "shelter": b_shelter}


# ------------------------------------------------------------------ the street grid
def street_sidewalks():
    sides = []
    for (x0, x1, y0, y1) in CP.AVENUES:
        sides.append(dict(axis="v", a0=y0, a1=y1, bld=x0, sign=+1, yaw=0.0, kind="avenue"))
        sides.append(dict(axis="v", a0=y0, a1=y1, bld=x1, sign=-1, yaw=180.0, kind="avenue"))
    for (x0, x1, y0, y1) in CP.CROSS_STREETS:   # already includes CP.AXIS
        sides.append(dict(axis="h", a0=x0, a1=x1, bld=y0, sign=+1, yaw=90.0, kind="cross"))
        sides.append(dict(axis="h", a0=x0, a1=x1, bld=y1, sign=-1, yaw=270.0, kind="cross"))
    return sides


def intersections():
    out = []
    for (ax0, ax1, ay0, ay1) in CP.AVENUES:
        for (cx0, cx1, cy0, cy1) in CP.CROSS_STREETS:
            x0, x1 = max(ax0, cx0), min(ax1, cx1)
            y0, y1 = max(ay0, cy0), min(ay1, cy1)
            if x1 > x0 and y1 > y0:
                out.append((x0, x1, y0, y1))
    return out


INTERS = []


def near_intersection(x, y):
    for x0, x1, y0, y1 in INTERS:
        if x0 - PAD <= x <= x1 + PAD and y0 - PAD <= y <= y1 + PAD:
            return True
    return False


def point(side, along, off):
    if side["axis"] == "v":
        return side["bld"] + side["sign"] * off, along
    return along, side["bld"] + side["sign"] * off


def side_seed(side):
    s = int(abs(side["bld"])) + (0 if side["sign"] > 0 else 7)
    return (s + (0 if side["axis"] == "v" else 100003)) * 131 + SEED


def weighted(rng, table):
    total = sum(w for _, w in table)
    r = rng.uniform(0.0, total)
    acc = 0.0
    for item, w in table:
        acc += w
        if r <= acc:
            return item
    return table[-1][0]


def try_place(side, along, kind, rng, clear, batch):
    x, y = point(side, along, OFF[kind])
    z = ground_at(clear, x, y)
    if z is None:
        log(f"skip {kind} at ({x:.0f},{y:.0f}): no ground")
        return False
    r, h = RAD[kind], HGT[kind]
    if not clear.is_clear(x - r, x + r, y - r, y + r, z, z + h, what=f"{kind} at ({x:.0f},{y:.0f})"):
        return False
    f = Frame(batch, x, y, z, side["yaw"])
    BUILD[kind](f, rng, MATS, kind)
    clear.claim(x - r, x + r, y - r, y + r, z, z + h)
    placed[kind] = placed.get(kind, 0) + 1
    return True


def shelter_pass(side, clear, batch):
    """Bus shelters on the avenues: one mid-block on every other block face, staggered between the two sidewalks
    (about every 240 m on each side). Mid-block keeps them well clear of the junction pads."""
    if side["kind"] != "avenue":
        return
    rng = random.Random(side_seed(side) ^ 0x5E1F)
    cuts = sorted((c[2], c[3]) for c in CP.CROSS_STREETS)
    mids = [(cuts[i][1] + cuts[i + 1][0]) / 2.0 for i in range(len(cuts) - 1)]
    first = 0 if side["sign"] > 0 else 1
    for k, a in enumerate(mids):
        if k % 2 != first or not (side["a0"] < a < side["a1"]):
            continue
        x, y = point(side, a, OFF["shelter"])
        if not near_intersection(x, y):
            try_place(side, a, "shelter", rng, clear, batch)


def fill_side(side, clear, batch):
    rng = random.Random(side_seed(side))
    a = side["a0"] + PAD + rng.uniform(0.0, 900.0)
    end = side["a1"] - PAD
    while a < end:
        x, y = point(side, a, LANE)
        if not near_intersection(x, y):
            try_place(side, a, weighted(rng, CYCLE), rng, clear, batch)
        a += 1500.0 + rng.uniform(-250.0, 500.0)


# ------------------------------------------------------------------ run
MATS = {}


def run():
    global INTERS, MATS
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    INTERS = intersections()
    clear = CC.Clearance(own_prefix=P, log=log)
    MATS = build_materials()
    batch = Batch()

    sides = street_sidewalks()
    log(f"sidewalks: {len(sides)}; intersections kept clear: {len(INTERS)}")
    for side in sides:
        shelter_pass(side, clear, batch)
    for side in sides:
        fill_side(side, clear, batch)
    batch.flush()
    total = sum(placed.values())
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing") + f" (total {total})")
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

