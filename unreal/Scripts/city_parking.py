"""Job 24, city_parking: multi-storey parking garages (label prefix pkgx_, folder City/Parking).

Ryan (Dec 11): "there are no parking structures in this city!"

Job (unreal/Jobs/SWARM.md, job 24): Five or six multi-storey garages, 5-8 decks (about 3 m floor to floor), open sides
with slim spandrel panels or perforated metal screens, a lit ramp entry and exit with barrier arms and a "P" sign on the
street, a stair and lift tower at a corner, deck lighting, and some parked cars inside (reuse the car part builders from
bay_cars_detail.py). Where: the free back half of the core and midrise blocks (the half away from the street the
block's tower faces), and one on each growth block's back third. One garage per block at most. Measure each spot with
city_clear.Clearance; if the whole footprint isn't clear, shrink it in 10 m steps, then skip.

Built up from Quinn's draft (blacksite-comms PR #4): her spot logic is kept (the west half of a core or midrise block
inside a 15 m setback, the west third of a growth block, one garage per block, the depth shrunk 10 m at a time down
to 40 m, the north edge fixed), and every piece is rebuilt to the photoreal bar.

What each garage is (25 m wide, 40-60 m deep, 5-8 levels at 3 m, the ground floor and the open roof deck included):
- Structure: a ground slab, suspended 25 cm decks with a cast nosing and a real drip groove on every outer edge,
  40 x 60 cm columns on a grid (the parking-zone columns carry a 1.2 m band in each level's wayfinding colour) and
  50 cm deep beams spanning the 16 m parking bay. The roof deck has a darker traffic coating and light poles.
- Ramps: a two-lane scissor ramp strip on the west side. Lane A climbs north on even levels, lane B climbs south on odd
  ones, so every level is reached. Each ramp is a sloped slab on downstand edge beams, with 1.05 m concrete side walls,
  yellow edge lines, dark anti-skid strips and a steel cover plate over the joint at its top. Landings at both ends;
  where a lane doesn't connect, the landing edge gets a guard wall.
- Edges: a concrete curb with a galvanised six-cable vehicle barrier on posts round every open deck edge, a 1.05 m
  upstand where a deck meets the ramp void, and a screen of vertical aluminium fins on rails across the street face.
- Entry and exit: an asphalt driveway from the block line with granite kerbs and a double yellow centre line, then a
  flat apron at floor level with a raised island, a ticket machine and a pay station, two barrier arms (white with red
  bands) on cabinets, stop lines, painted arrows and bollards. A lit header over the opening ("ENTRY", "P", "EXIT"),
  and a lit "P PARKING" pylon at the driveway mouth facing both ways along the street (TextRender lettering).
- Stair and lift tower outside the north-east corner: clear translucent glazing (M_RB_LobbyGlass, already on main) in
  aluminium mullions, spandrel bands and corner posts, a concrete lift shaft with steel doors, call buttons and a
  lit "LEVEL n" sign at every level, an open-riser steel stair with glass balustrades and handrails, a lobby open to
  each deck, a glass door, a roof with fascia and a lit two-sided "P" sign on top.
- Lighting: an LED batten under each deck over the aisle in every bay and over the ramp landings, poles on the roof
  deck, a few shadowless point lights per garage.
- Parking: 2.5 x 5 m stalls in two rows off a 6 m aisle, white bay lines, concrete wheel stops, aisle arrows and a
  zebra walkway to the lift lobby. About half the stalls hold a car (a third on the roof): full cars from
  bay_cars_detail.py's meshes (body, greenhouse, trim, ring tyres with rims, head and tail lights) in white, silver,
  black, blue and dark red, no browns. No brands, no people.

Where (from the plan modules): Quinn's candidate blocks, D-S2 first (the conference center keeps that block's back
third free for this garage; the garage stays west of it, 1.5 m short of the line), then the core and midrise blocks,
then the other growth blocks. At most six garages.

Method, as the city rules ask:
- Additions only: at the start it destroys only its own pkgx_ actors. Nothing else is moved or removed (no
  vegetation clearing: a tree in the way blocks the spot).
- Ground from downward traces (Clearance.ground) started just above street level. The garage, its tower and its
  driveway are checked together with city_clear.Clearance (margin 1 m round the garage), from the ground up to the
  tops of the roof fixtures (6.2 m over the roof deck for the poles and cars, 6.5 m on the tower for its roof sign); if
  any is blocked, the depth shrinks 10 m (60, 50, 40 m), then the block is skipped and logged. Ground that varies
  more than 80 cm under a spot also skips it. The ground slab runs from 30 cm below the lowest sample to 15 cm over the
  highest, so nothing floats or sinks. Built spots are claimed to the same heights.
- Every repeated piece is instanced: one InstancedStaticMeshComponent actor per part and material across all garages.
  Lights cast no shadows. New materials only in /Game/City/Parking; existing assets are loaded, not changed. Never
  saves anything.

Run in the live editor (PC session only):   py "Scripts/city_parking.py"
Log: city_parking.txt next to this script.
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

P = "pkgx_"
FOLDER = "City/Parking"
ASSETS = "/Game/City/Parking"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
CARS = "/Game/Bay/CarsDetail"                          # bay_cars_detail.py's meshes and materials (on main)
GLASS = "/Game/City/RealBuildings/M_RB_LobbyGlass"     # building_kit.py's two-sided translucent glass (on main)
G = CP.G
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

# ------------------------------------------------------------------ where
SEED = 2401
MAX_GARAGES = 6
CANDIDATES = ["D-S2", "B-N2", "B-S2", "C-N2", "C-S1", "C-S2", "B-S3", "C-S3", "D-N1", "D-S1", "D-N2", "D-S3"]
EDGE_KEEP = 1500.0           # 15 m setback inside the block line (core and midrise; y on every block)
GROWTH_EDGE = 300.0          # on a growth block: 3 m in from the west block line ...
THIRD_KEEP = 150.0           # ... and 1.5 m short of the line to the front two thirds
SIGN_KEEP = 1000.0           # 10 m clear round a growth block's sign (SWARM job 30)
DEPTHS = (6000.0, 5000.0, 4000.0)   # 60 m, shrunk 10 m at a time down to 40 m
GROUND_SPREAD = 80.0         # most the ground may vary under a spot; more: next depth, then skip
GROUND_TOP = G + 600.0       # ground traces start here
ROOF_FIX_H = 620.0           # over the roof deck: the light poles (caps at 6.04 m), cars, barrier and fin screen
TOWER_TOP_H = 650.0          # over the roof deck: the stair tower's roof sign (top at 6.35 m)

# ------------------------------------------------------------------ the garage, local cm: u east from its west edge,
# v north from its south edge, z world
W = 2500.0
DECK_H = 300.0
DECKS_MIN, DECKS_MAX = 5, 8  # levels, the ground floor and the roof deck included
SLAB_T, BEAM_D = 25.0, 50.0
END = 650.0                  # landings / cross aisles at both ends
XL = (45.0, 445.0, 845.0, 2460.0)   # column lines (u centres); columns are 40 (u) x 60 (v)
LANE_A, LANE_B = (65.0, 425.0), (465.0, 805.0)
PARK_U0 = 805.0              # the parking slab runs from here to the east edge
WEST_ROW, AISLE, EAST_ROW = (865.0, 1365.0), (1365.0, 1965.0), (1965.0, 2440.0)
STALL_W = 250.0
CAR_U = (1115.0, 2190.0)     # car centres in the west and east rows (front wheels 1 cm short of the wheel stop)
STOP_U = ((925.0, 940.0), (2365.0, 2380.0))          # wheel stops
WALK_V = 450.0               # no stalls in the east row this close to the north edge: the walk to the lift lobby
TOWER = 560.0                # stair and lift tower, outside the north edge at the east end
TU0 = W - TOWER
DRIVE, ISLAND, APRON = (1315.0, 2015.0), (1635.0, 1695.0), 700.0
OPENING = (1300.0, 2030.0)   # gap in the ground-floor barrier
WALL_T, WALL_H = 15.0, 105.0
CURB_W, CURB_H = 20.0, 15.0
POST_H, POST_STEP = 112.0, 240.0
CABLES = (30.0, 45.0, 60.0, 75.0, 90.0, 105.0)
FIN_STEP = 30.0
LEVEL_RGB = [(0.32, 0.33, 0.35), (0.04, 0.22, 0.62), (0.05, 0.42, 0.20), (0.40, 0.12, 0.55),
             (0.62, 0.05, 0.06), (0.03, 0.42, 0.44), (0.80, 0.66, 0.04), (0.20, 0.45, 0.80)]
PAINTS = (("w", 0.36), ("s", 0.30), ("k", 0.24), ("b", 0.07), ("r", 0.03))   # CarsDetail paints, no browns

L = []
placed = {}
TEXT_Q = []
LIGHTS = [0]
M = {}


def log(msg):
    L.append(str(msg))
    print("city_parking: " + str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


def frange(a, b, step):
    out = []
    v = a
    while v < b - 1e-6:
        out.append(v)
        v += step
    return out


def subtract(r, holes):
    """Rectangle r = (x0, x1, y0, y1) minus the holes (rectangles), as a list of rectangles."""
    out = [r]
    for h in holes:
        nxt = []
        for a in out:
            if h[0] >= a[1] or h[1] <= a[0] or h[2] >= a[3] or h[3] <= a[2]:
                nxt.append(a)
                continue
            if a[0] < h[0]:
                nxt.append((a[0], h[0], a[2], a[3]))
            if h[1] < a[1]:
                nxt.append((h[1], a[1], a[2], a[3]))
            ix0, ix1 = max(a[0], h[0]), min(a[1], h[1])
            if a[2] < h[2]:
                nxt.append((ix0, ix1, a[2], h[2]))
            if h[3] < a[3]:
                nxt.append((ix0, ix1, h[3], a[3]))
        out = nxt
    return [a for a in out if a[1] - a[0] > 0.3 and a[3] - a[2] > 0.3]


def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)                 # labelled first: a failure below still leaves a pkgx_ actor
    a.set_folder_path(FOLDER)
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
    if mat is not None:
        comp.set_material(0, mat)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by (part, mesh, material) and turns each queue into one ISM actor at the end."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def _small(self, key, x, y, z, sx, sy, sz):
        if sx < 0.3 or sy < 0.3 or sz < 0.3:
            if self.warned < 20:
                log(f"WARNING: degenerate piece {key} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return True
        return False

    def obox(self, key, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0):
        """A box centred at x, y, z, sized sx (along its yawed/pitched x) by sy by sz."""
        if self._small(key, x, y, z, sx, sy, sz):
            return
        self._add(key, CUBE, M[mk], xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0))

    def slab(self, key, mk, x0, x1, y0, y1, z0, z1):
        self.obox(key, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, abs(x1 - x0), abs(y1 - y0),
                  abs(z1 - z0))

    def cyl(self, key, mk, x, y, z0, z1, r):
        if self._small(key, x, y, z0, 2.0 * r, 2.0 * r, abs(z1 - z0)):
            return
        self._add(key, CYL, M[mk], xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, r / 50.0, r / 50.0, abs(z1 - z0) / 100.0))

    def mesh(self, key, path, mat, t):
        self._add(key, path, mat, t)

    def flush(self):
        n = 0
        names = {}
        for (key, mesh, mname), (mat, ts) in sorted(self.q.items(), key=lambda kv: kv[0]):
            names[key] = names.get(key, 0) + 1
            label = key if names[key] == 1 else f"{key}_{mname}"
            ism_actor(label, mesh, mat, ts)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}


B = Batch()


def text(label, txt, x, y, z, yaw, size, color=(255, 255, 255)):
    """Queue a TextRender; it reads from the side its yaw points at (yaw 0: read from +x, -90: from -y)."""
    TEXT_Q.append((label, txt, x, y, z, yaw, size, unreal.Color(r=color[0], g=color[1], b=color[2], a=255)))


def spawn_texts():
    n = 0
    for label, txt, x, y, z, yaw, size, color in TEXT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", txt)
            except Exception:  # noqa: BLE001
                c.set_text(txt)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", color)
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as e:  # noqa: BLE001
                log(f"  text alignment not set for {label}: {e}")
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Text")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"text {label} not made: {e}")
    log(f"text: {n} signs")
    count("texts", n)


def point_light(label, x, y, z, cd, radius, color=(255, 246, 236)):
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        c.set_editor_property("intensity", cd)
        c.set_editor_property("attenuation_radius", radius)
        c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Lights")
        LIGHTS[0] += 1
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    path = f"{ASSETS}/{name}"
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


NEW_MATS = {
    "concrete": ("M_Pkgx_Concrete", (0.52, 0.525, 0.53), 0.85),
    "concrete_light": ("M_Pkgx_ConcreteLight", (0.66, 0.66, 0.65), 0.8),
    "deck_top": ("M_Pkgx_DeckCoating", (0.17, 0.18, 0.19), 0.75),
    "asphalt": ("M_Pkgx_Asphalt", (0.035, 0.037, 0.04), 0.88),
    "granite": ("M_Pkgx_KerbGranite", (0.30, 0.31, 0.32), 0.6),
    "groove": ("M_Pkgx_AntiSkid", (0.26, 0.27, 0.28), 0.95),
    "line_white": ("M_Pkgx_LineWhite", (0.82, 0.82, 0.80), 0.6),
    "line_yellow": ("M_Pkgx_LineYellow", (0.85, 0.70, 0.05), 0.6),
    "galv": ("M_Pkgx_Galvanised", (0.56, 0.58, 0.60), 0.45, 1.0),
    "cable": ("M_Pkgx_Cable", (0.62, 0.63, 0.66), 0.3, 1.0),
    "alu": ("M_Pkgx_Aluminium", (0.70, 0.72, 0.75), 0.35, 1.0),
    "brushed": ("M_Pkgx_BrushedSteel", (0.60, 0.60, 0.62), 0.28, 1.0),
    "dark": ("M_Pkgx_DarkMetal", (0.045, 0.05, 0.055), 0.45, 0.8),
    "led": ("M_Pkgx_LED", (1.0, 0.97, 0.92), 0.4, 0.0, 6.0),
    "sign_blue": ("M_Pkgx_SignBlue", (0.02, 0.16, 0.55), 0.35, 0.0, 2.5),
    "screen": ("M_Pkgx_Screen", (0.10, 0.30, 0.62), 0.3, 0.0, 2.0),
    "button": ("M_Pkgx_Button", (0.15, 0.85, 0.35), 0.3, 0.0, 4.0),
    "arm_white": ("M_Pkgx_ArmWhite", (0.88, 0.88, 0.88), 0.4),
    "arm_red": ("M_Pkgx_ArmRed", (0.62, 0.03, 0.03), 0.4),
}


def build_materials():
    for key, spec in NEW_MATS.items():
        M[key] = make_mat(*spec)
    for j, rgb in enumerate(LEVEL_RGB):
        M[f"level_{j}"] = make_mat(f"M_Pkgx_Level{j}", rgb, 0.55)
    g = unreal.load_asset(GLASS)
    if g is None:
        raise RuntimeError(f"{GLASS} is missing: building_kit.py's glass is on main, check the project")
    M["glass"] = g
    log(f"materials: {len(M)} ({len(NEW_MATS) + len(LEVEL_RGB)} new in {ASSETS}, glass from {GLASS})")


def load_cars():
    """bay_cars_detail.py's car meshes and materials, as city_vehicles.py loads them. None when any is missing."""
    paths = [f"{CARS}/SM_CarsDetail_{p}_{k}" for p in ("Body", "Glass", "Trim") for k in ("sedan", "suv")]
    paths += [f"{CARS}/SM_CarsDetail_Tyre", f"{CARS}/SM_CarsDetail_Rim", f"{CARS}/M_Bay_CarGlass"]
    paths += [f"{CARS}/M_CarsDetail_{n}" for n in ("Trim", "Tyre", "Rim", "Head", "Tail")]
    paths += [f"{CARS}/M_CarsDetail_Paint_{c}" for c, _ in PAINTS]
    missing = [p for p in paths if not unreal.EditorAssetLibrary.does_asset_exist(p)]
    if missing:
        log(f"WARNING: car assets missing ({', '.join(missing)}): run bay_cars_detail.py first; no cars parked")
        return None
    mat = {n: unreal.load_asset(f"{CARS}/M_CarsDetail_{n}") for n in ("Trim", "Tyre", "Rim", "Head", "Tail")}
    mat["Glass"] = unreal.load_asset(f"{CARS}/M_Bay_CarGlass")
    for c, _ in PAINTS:
        mat["paint_" + c] = unreal.load_asset(f"{CARS}/M_CarsDetail_Paint_{c}")
    return mat


# ------------------------------------------------------------------ geometry helpers
def column_rows(depth):
    """Column rows (v centres): one just inside each end, one at each landing's inner edge, and even bays of at most
    8.2 m between the landings."""
    a, b = END - 30.0, depth - END + 30.0
    n = max(1, int(math.ceil((b - a) / 820.0)))
    return [55.0] + [a + (b - a) * i / n for i in range(n + 1)] + [depth - 55.0]


def trimmed(a, b, h):
    """The point on the line a -> b ((v, z) points) that is h short of b, measured along v."""
    run = abs(b[0] - a[0])
    f = (run - h) / run
    return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)


def on_line(a, b, d):
    """The point on the line a -> b that is d from a, measured along v."""
    f = d / abs(b[0] - a[0])
    return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)


class Garage:
    def __init__(self, name, spot, levels, rng, car_mats):
        self.name = name
        self.gx0, self.y0, self.D = spot["gx0"], spot["y0"], spot["depth"]
        self.floor0, self.z_lo, self.street_z = spot["floor0"], spot["z_lo"], spot["street_z"]
        self.vs = spot["by0"] + 40.0 - self.y0        # the driveway starts 40 cm inside the block line
        self.N, self.T = levels, levels - 1
        self.rng = rng
        self.car_mats = car_mats
        self.rows = column_rows(self.D)
        self.slabs = []
        self.n_cars = 0

    # local -> world
    def X(self, u):
        return self.gx0 + u

    def Y(self, v):
        return self.y0 + v

    def deck(self, j):
        return self.floor0 + j * DECK_H

    def box(self, key, mk, u0, u1, v0, v1, z0, z1):
        B.slab(key, mk, self.X(u0), self.X(u1), self.Y(v0), self.Y(v1), z0, z1)

    def tbox(self, key, mk, tx0, tx1, tv0, tv1, z0, z1):
        """A box in tower coordinates (tx east from the tower's west face, tv north from the garage's north edge)."""
        self.box(key, mk, TU0 + tx0, TU0 + tx1, self.D + tv0, self.D + tv1, z0, z1)

    def sbox(self, key, mk, u0, u1, a, b, o0, o1):
        """A box across u0..u1 laid along the line a -> b ((v, z) points), from o0 to o1 along the line's upward
        normal (o < 0: below the line)."""
        dv, dz = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dv, dz)
        nv, nz = -dz / ln, dv / ln
        if nz < 0.0:
            nv, nz = -nv, -nz
        m = (o0 + o1) / 2.0
        cv = (a[0] + b[0]) / 2.0 + nv * m
        cz = (a[1] + b[1]) / 2.0 + nz * m
        B.obox(key, mk, self.X((u0 + u1) / 2.0), self.Y(cv), cz, ln, u1 - u0, o1 - o0,
               90.0 if dv > 0 else -90.0, math.degrees(math.atan2(dz, abs(dv))))

    # ---------------------------------------------------------------- structure
    def edge_slab(self, u0, u1, v0, v1, top, edges, mk):
        """A deck slab; on each outer edge in edges ("W", "E", "S", "N") a 6.5 cm cast nosing and, just inside it, a
        1.5 cm drip groove (the soffit steps up 1.2 cm), so rain drips off the edge instead of running back under."""
        e, g = 6.5, 1.5
        inn = e + g
        z0 = top - SLAB_T
        w_, e_, s_, n_ = ("W" in edges), ("E" in edges), ("S" in edges), ("N" in edges)
        self.box("slab", mk, u0 + (inn if w_ else 0.0), u1 - (inn if e_ else 0.0),
                 v0 + (inn if s_ else 0.0), v1 - (inn if n_ else 0.0), z0, top)
        if s_:
            self.box("slab_nosing", "concrete", u0, u1, v0, v0 + e, z0, top)
        if n_:
            self.box("slab_nosing", "concrete", u0, u1, v1 - e, v1, z0, top)
        nv0, nv1 = v0 + (e if s_ else 0.0), v1 - (e if n_ else 0.0)
        if w_:
            self.box("slab_nosing", "concrete", u0, u0 + e, nv0, nv1, z0, top)
        if e_:
            self.box("slab_nosing", "concrete", u1 - e, u1, nv0, nv1, z0, top)
        gu0, gu1 = u0 + (e if w_ else 0.0), u1 - (e if e_ else 0.0)
        if s_:
            self.box("slab_groove", "concrete", gu0, gu1, v0 + e, v0 + inn, z0 + 1.2, top)
        if n_:
            self.box("slab_groove", "concrete", gu0, gu1, v1 - inn, v1 - e, z0 + 1.2, top)
        gv0, gv1 = v0 + (inn if s_ else 0.0), v1 - (inn if n_ else 0.0)
        if w_:
            self.box("slab_groove", "concrete", u0 + e, u0 + inn, gv0, gv1, z0 + 1.2, top)
        if e_:
            self.box("slab_groove", "concrete", u1 - inn, u1 - e, gv0, gv1, z0 + 1.2, top)
        self.slabs.append((u0, u1, v0, v1, z0, top))

    def structure(self):
        D, T = self.D, self.T
        self.box("ground_slab", "concrete", 0.0, W, 0.0, D, self.z_lo - 30.0, self.floor0)
        for j in range(1, T + 1):
            top = self.deck(j)
            mk = "deck_top" if j == T else "concrete"
            self.edge_slab(PARK_U0, W, 0.0, D, top, "SEN", mk)
            self.edge_slab(0.0, PARK_U0, 0.0, END, top, "WS", mk)
            self.edge_slab(0.0, PARK_U0, D - END, D, top, "WN", mk)
            soffit = top - SLAB_T
            for r in self.rows:
                # 50 cm beams across the 16 m parking bay, column face to column face
                self.box("beam", "concrete", WEST_ROW[0], EAST_ROW[1], r - 20.0, r + 20.0, soffit - BEAM_D, soffit)
                if r < END or r > D - END:     # under the landings, between the ramp-strip columns
                    self.box("beam", "concrete", LANE_A[0], LANE_A[1], r - 20.0, r + 20.0, soffit - BEAM_D, soffit)
                    self.box("beam", "concrete", LANE_B[0], XL[2] - 20.0, r - 20.0, r + 20.0, soffit - BEAM_D,
                             soffit)
            # upstand where the deck meets the ramp void
            self.box("upstand", "concrete", PARK_U0, PARK_U0 + 20.0, END, D - END, top, top + WALL_H)
        top = self.deck(T) - SLAB_T
        for r in self.rows:
            for i, xl in enumerate(XL):
                self.column(xl, r, top, banded=(i >= 2))
        count("columns", len(self.rows) * len(XL))

    def column(self, uc, vc, ztop, banded):
        """A 40 x 60 cm column from the ground slab up to ztop, cut where a deck slab passes over it. Parking-zone
        columns get a 1.2 m band in each level's colour."""
        u0, u1, v0, v1 = uc - 20.0, uc + 20.0, vc - 30.0, vc + 30.0
        cuts = sorted((s[4], s[5]) for s in self.slabs
                      if s[0] < u1 - 0.1 and u0 + 0.1 < s[1] and s[2] < v1 - 0.1 and v0 + 0.1 < s[3])
        z = self.floor0
        segs = []
        for c0, c1 in cuts:
            if c1 <= z + 0.1:
                continue
            if c0 > z + 1.0:
                segs.append((z, min(c0, ztop)))
            z = max(z, c1)
            if z >= ztop:
                break
        if z < ztop - 1.0:
            segs.append((z, ztop))
        for za, zb in segs:
            if banded:
                lvl = int(round((za - self.floor0) / DECK_H))
                zm = min(za + 120.0, zb)
                self.box("column_band", f"level_{min(lvl, len(LEVEL_RGB) - 1)}", u0, u1, v0, v1, za, zm)
                if zb > zm + 0.3:
                    self.box("column", "concrete", u0, u1, v0, v1, zm, zb)
            else:
                self.box("column", "concrete", u0, u1, v0, v1, za, zb)

    # ---------------------------------------------------------------- ramps
    def ramps(self):
        """The scissor ramp strip: lane A climbs north from every even level, lane B climbs south from every odd one."""
        D, T = self.D, self.T
        connected = set()
        for k in range(T):
            if k % 2 == 0:
                lane, a, b = LANE_A, (END, self.deck(k)), (D - END, self.deck(k + 1))
                connected.update({(k, "S", "A"), (k + 1, "N", "A")})
            else:
                lane, a, b = LANE_B, (D - END, self.deck(k)), (END, self.deck(k + 1))
                connected.update({(k, "N", "B"), (k + 1, "S", "B")})
            self.ramp(lane, a, b, k)
        for j in range(1, T + 1):
            for end in ("S", "N"):
                for name, (u0, u1) in (("A", LANE_A), ("B", LANE_B)):
                    if (j, end, name) in connected:
                        continue
                    v0, v1 = (END - WALL_T, END) if end == "S" else (D - END, D - END + WALL_T)
                    self.box("landing_guard", "concrete", u0, u1, v0, v1, self.deck(j), self.deck(j) + WALL_H)
        count("ramps", T)

    def ramp(self, lane, a, b, k):
        u0, u1 = lane
        run = abs(b[0] - a[0])
        s = DECK_H / math.hypot(run, DECK_H)
        up = 1.0 if b[0] > a[0] else -1.0
        bs = trimmed(a, b, SLAB_T * s)              # the slab's end face meets the landing edge at its bottom corner
        self.sbox("ramp_slab", "concrete", u0, u1, a, bs, -SLAB_T, 0.0)
        # downstand edge beams; on the ground ramp they start where they clear the ground slab
        ab = a
        if k == 0:
            ab = on_line(a, b, (SLAB_T + 40.0) * math.sqrt(1.0 - s * s) / (DECK_H / run) + 5.0)
        bb = trimmed(a, b, (SLAB_T + 40.0) * s)
        for e0, e1 in ((u0, u0 + 25.0), (u1 - 25.0, u1)):
            self.sbox("ramp_beam", "concrete", e0, e1, ab, bb, -SLAB_T - 40.0, -SLAB_T)
        # solid side walls, yellow edge lines, anti-skid strips
        for w0, w1 in ((u0, u0 + WALL_T), (u1 - WALL_T, u1)):
            self.sbox("ramp_wall", "concrete", w0, w1, a, bs, 0.0, WALL_H)
        bl = trimmed(a, b, 12.0)
        for l0 in (u0 + WALL_T + 10.0, u1 - WALL_T - 20.0):
            self.sbox("ramp_line", "line_yellow", l0, l0 + 10.0, a, bl, 0.0, 0.5)
        for d in frange(40.0, run - 40.0, 60.0):
            p0, p1 = on_line(a, b, d - 3.0 * math.sqrt(1.0 - s * s)), on_line(a, b, d + 3.0 * math.sqrt(1.0 - s * s))
            self.sbox("ramp_antiskid", "groove", u0 + WALL_T + 25.0, u1 - WALL_T - 25.0, p0, p1, 0.0, 0.5)
        # steel cover plate over the joint at the top landing
        v0, v1 = (b[0] - 5.0, b[0] + 8.0) if up > 0 else (b[0] - 8.0, b[0] + 5.0)
        self.box("ramp_joint_plate", "galv", u0 + WALL_T, u1 - WALL_T, v0, v1, b[1], b[1] + 1.0)

    # ---------------------------------------------------------------- edges
    def barrier(self, pts, z):
        """Curb with a six-cable barrier along a polyline of (u, v) points on the curb centreline (10 cm in from the
        slab edge). Runs along u cover the corners; runs along v stop at them. Free ends are flush with their point."""
        n = len(pts)
        for i in range(n - 1):
            (ua, va), (ub, vb) = pts[i], pts[i + 1]
            if abs(vb - va) < 1e-6:
                lo, hi = min(ua, ub), max(ua, ub)
                ext_lo = 10.0 if (lo == ua and i > 0) or (lo == ub and i + 1 < n - 1) else 0.0
                ext_hi = 10.0 if (hi == ua and i > 0) or (hi == ub and i + 1 < n - 1) else 0.0
                self.box("curb", "concrete", lo - ext_lo, hi + ext_hi, va - 10.0, va + 10.0, z, z + CURB_H)
            else:
                lo, hi = min(va, vb), max(va, vb)
                sh_lo = 10.0 if (lo == va and i > 0) or (lo == vb and i + 1 < n - 1) else 0.0
                sh_hi = 10.0 if (hi == va and i > 0) or (hi == vb and i + 1 < n - 1) else 0.0
                self.box("curb", "concrete", ua - 10.0, ua + 10.0, lo + sh_lo, hi - sh_hi, z, z + CURB_H)
        posts = [pts[0]]
        for i in range(n - 1):
            (ua, va), (ub, vb) = pts[i], pts[i + 1]
            k = max(1, int(math.ceil(math.hypot(ub - ua, vb - va) / POST_STEP)))
            for m in range(1, k + 1):
                posts.append((ua + (ub - ua) * m / k, va + (vb - va) * m / k))
        for pu, pv in posts:
            self.box("barrier_post", "galv", pu - 4.0, pu + 4.0, pv - 4.0, pv + 4.0, z + CURB_H, z + POST_H)
        for (ua, va), (ub, vb) in zip(posts, posts[1:]):
            for h in CABLES:
                if abs(vb - va) < 1e-6:
                    self.box("cable", "cable", min(ua, ub) + 4.0, max(ua, ub) - 4.0, va - 0.8, va + 0.8,
                             z + h - 0.8, z + h + 0.8)
                else:
                    self.box("cable", "cable", ua - 0.8, ua + 0.8, min(va, vb) + 4.0, max(va, vb) - 4.0,
                             z + h - 0.8, z + h + 0.8)

    def edges(self):
        D = self.D
        for j in range(self.T + 1):
            z = self.deck(j)
            if j == 0:
                runs = [[(OPENING[0], 10.0), (10.0, 10.0), (10.0, D - 10.0), (TU0, D - 10.0)],
                        [(OPENING[1], 10.0), (W - 10.0, 10.0), (W - 10.0, D - 6.0)]]
            else:
                runs = [[(10.0, END), (10.0, 10.0), (W - 10.0, 10.0), (W - 10.0, D - 6.0)],
                        [(TU0, D - 10.0), (10.0, D - 10.0), (10.0, D - END)]]
            for pts in runs:
                self.barrier(pts, z)
        # vertical aluminium fin screen on rails across the street (south) face, above the entry
        z0, z1 = self.floor0 + 260.0, self.deck(self.T) + 110.0
        for u in frange(15.0, W, FIN_STEP):
            self.box("screen_fin", "alu", u - 1.0, u + 1.0, -20.0, -4.0, z0, z1)
        self.box("screen_rail", "alu", 0.0, W, -22.0, -2.0, z0 - 8.0, z0)
        self.box("screen_rail", "alu", 0.0, W, -22.0, -2.0, z1, z1 + 6.0)
        for j in range(1, self.T + 1):
            self.box("screen_bracket_rail", "alu", 0.0, W, -4.0, 0.0, self.deck(j) - 20.0, self.deck(j) - 12.0)

    # ---------------------------------------------------------------- stair and lift tower
    def tower(self):
        """A glazed stair and lift tower outside the north edge at the east end: 5.6 x 5.6 m, concrete lift shaft at
        the back west, open-riser steel stair at the east, a lobby open to each deck."""
        D, T, f0 = self.D, self.T, self.floor0
        top_glass, roof0, roof1 = self.deck(T) + 255.0, self.deck(T) + 260.0, self.deck(T) + 285.0
        tb = self.tbox
        tb("tower_plinth", "concrete", 0.0, TOWER, 0.0, TOWER, self.z_lo - 30.0, f0)
        for a in (0.0, TOWER - 20.0):
            for c in (0.0, TOWER - 20.0):
                tb("tower_post", "alu", a, a + 20.0, c, c + 20.0, f0, roof0)
        tb("tower_shaft", "concrete", 20.0, 280.0, 280.0, 540.0, f0, self.deck(T) + 420.0)
        tb("tower_shaft_cap", "alu", 15.0, 285.0, 275.0, 545.0, self.deck(T) + 420.0, self.deck(T) + 430.0)
        for j in range(1, T + 1):
            z = self.deck(j)
            tb("tower_landing", "concrete", 20.0, 540.0, 0.0, 150.0, z - 20.0, z)
            tb("tower_landing", "concrete", 20.0, 280.0, 150.0, 280.0, z - 20.0, z)
            tb("tower_landing_light", "led", 60.0, 240.0, 60.0, 80.0, z - 21.0, z - 20.0)
        for j in range(T + 1):
            z = self.deck(j)
            hi = self.deck(j + 1) - 20.0 if j < T else top_glass
            self.tower_faces(j, z, hi)
            self.lift_door(j, z)
            if j < T:
                self.stair(z)
        # a glass guard where the top landing meets the stair void
        z = self.deck(T)
        tb("stair_balustrade", "glass", 300.0, 410.0, 148.8, 150.0, z, z + 100.0)
        tb("stair_handrail", "brushed", 300.0, 410.0, 147.9, 150.9, z + 100.0, z + 105.0)
        # roof: slab round the shaft, fascia ring, light strip, a lit two-sided P sign
        for r in subtract((0.0, TOWER, 0.0, TOWER), [(20.0, 280.0, 280.0, 540.0)]):
            tb("tower_roof", "concrete", r[0], r[1], r[2], r[3], roof0, roof1)
        zf0, zf1 = self.deck(T) + 255.0, self.deck(T) + 300.0
        tb("tower_fascia", "alu", -6.0, TOWER + 6.0, -6.0, 0.0, zf0, zf1)
        tb("tower_fascia", "alu", -6.0, TOWER + 6.0, TOWER, TOWER + 6.0, zf0, zf1)
        tb("tower_fascia", "alu", -6.0, 0.0, 0.0, TOWER, zf0, zf1)
        tb("tower_fascia", "alu", TOWER, TOWER + 6.0, 0.0, TOWER, zf0, zf1)
        tb("tower_roof_light", "led", 320.0, 520.0, 40.0, 60.0, roof0 - 1.0, roof0)
        for px in (350.0, 500.0):
            tb("roof_sign_post", "dark", px, px + 10.0, 405.0, 415.0, roof1, roof1 + 150.0)
        tb("roof_sign_box", "dark", 330.0, 530.0, 400.0, 420.0, roof1 + 150.0, roof1 + 350.0)
        tb("roof_sign_face", "sign_blue", 335.0, 525.0, 399.0, 400.0, roof1 + 155.0, roof1 + 345.0)
        tb("roof_sign_face", "sign_blue", 335.0, 525.0, 420.0, 421.0, roof1 + 155.0, roof1 + 345.0)
        sx = self.X(TU0 + 430.0)
        text(f"{self.name}_roof_p_s", "P", sx, self.Y(D + 398.4), roof1 + 250.0, -90.0, 170.0)
        text(f"{self.name}_roof_p_n", "P", sx, self.Y(D + 421.6), roof1 + 250.0, 90.0, 170.0)
        point_light(f"{self.name}_tower_light", self.X(TU0 + 420.0), self.Y(D + 280.0), self.deck(T) + 200.0,
                    300.0, 1500.0)
        count("towers")

    def tower_faces(self, j, z, hi):
        """Glazing for level j between z and hi: the west, north and east faces get spandrel bands at the floors,
        mullions every 1.3 m and clear glass; the south face (onto the deck) has the open lift lobby, a glass door
        and fixed glass on the stair side."""
        tb = self.tbox
        lo = z + 10.0 if j > 0 else z + 5.0                       # glass from the spandrel (or sill) up ...
        top = self.deck(j + 1) - 30.0 if j < self.T else hi - 5.0  # ... to the next spandrel (or the head rail)
        if j > 0:
            tb("tower_spandrel", "alu", -2.0, 4.0, 20.0, 540.0, z - 30.0, z + 10.0)
            tb("tower_spandrel", "alu", 20.0, 540.0, TOWER - 4.0, TOWER + 2.0, z - 30.0, z + 10.0)
            tb("tower_spandrel", "alu", TOWER - 4.0, TOWER + 2.0, 20.0, 540.0, z - 30.0, z + 10.0)
        else:
            tb("tower_sill", "alu", -2.0, 4.0, 20.0, 540.0, z, z + 5.0)
            tb("tower_sill", "alu", 20.0, 540.0, TOWER - 4.0, TOWER + 2.0, z, z + 5.0)
            tb("tower_sill", "alu", TOWER - 4.0, TOWER + 2.0, 20.0, 540.0, z, z + 5.0)
        if j == self.T:
            tb("tower_head", "alu", -2.0, 4.0, 20.0, 540.0, top, hi)
            tb("tower_head", "alu", 20.0, 540.0, TOWER - 4.0, TOWER + 2.0, top, hi)
            tb("tower_head", "alu", TOWER - 4.0, TOWER + 2.0, 20.0, 540.0, top, hi)
        panes = [(20.0, 147.0), (153.0, 277.0), (283.0, 407.0), (413.0, 540.0)]
        for p0, p1 in panes:
            tb("tower_glass", "glass", 0.0, 2.4, p0, p1, lo, top)
            tb("tower_glass", "glass", p0, p1, TOWER - 2.4, TOWER, lo, top)
            tb("tower_glass", "glass", TOWER - 2.4, TOWER, p0, p1, lo, top)
        for m in (150.0, 280.0, 410.0):
            tb("tower_mullion", "alu", -3.8, 6.2, m - 3.0, m + 3.0, lo, top)
            tb("tower_mullion", "alu", m - 3.0, m + 3.0, TOWER - 6.2, TOWER + 3.8, lo, top)
            tb("tower_mullion", "alu", TOWER - 6.2, TOWER + 3.8, m - 3.0, m + 3.0, lo, top)
        # south face, stair side: sill and head rails, mullions, a glass door and fixed glass
        tb("tower_sill", "alu", 286.0, 540.0, 1.2, 7.2, z, z + 5.0)
        tb("tower_head", "alu", 280.0, 540.0, 1.2, 7.2, hi - 5.0, hi)
        for m0 in (280.0, 386.0, 464.0):
            tb("tower_mullion", "alu", m0, m0 + 6.0, 0.2, 8.2, z if m0 == 280.0 else z + 5.0, hi - 5.0)
        tb("tower_glass", "glass", 392.0, 464.0, 3.0, 5.4, z + 5.0, hi - 5.0)
        tb("tower_glass", "glass", 470.0, 540.0, 3.0, 5.4, z + 5.0, hi - 5.0)
        tb("door_frame", "alu", 286.0, 386.0, 1.2, 7.2, z + 220.0, z + 225.0)
        tb("tower_glass", "glass", 286.0, 386.0, 3.0, 5.4, z + 225.0, hi - 5.0)
        tb("door_stile", "alu", 286.0, 291.0, 1.2, 7.2, z + 5.0, z + 220.0)
        tb("door_stile", "alu", 381.0, 386.0, 1.2, 7.2, z + 5.0, z + 220.0)
        tb("door_rail", "alu", 291.0, 381.0, 1.2, 7.2, z + 5.0, z + 15.0)
        tb("door_rail", "alu", 291.0, 381.0, 1.2, 7.2, z + 210.0, z + 220.0)
        tb("tower_glass", "glass", 291.0, 381.0, 3.0, 5.4, z + 15.0, z + 210.0)
        tb("door_handle", "brushed", 374.0, 377.0, -1.8, 1.2, z + 90.0, z + 135.0)

    def lift_door(self, j, z):
        tb = self.tbox
        tb("lift_frame", "brushed", 100.0, 110.0, 276.0, 280.0, z, z + 220.0)
        tb("lift_frame", "brushed", 190.0, 200.0, 276.0, 280.0, z, z + 220.0)
        tb("lift_frame", "brushed", 110.0, 190.0, 276.0, 280.0, z + 210.0, z + 220.0)
        tb("lift_door", "brushed", 110.0, 149.5, 278.0, 280.0, z, z + 210.0)
        tb("lift_door", "brushed", 150.5, 190.0, 278.0, 280.0, z, z + 210.0)
        tb("lift_call_panel", "dark", 215.0, 227.0, 278.0, 280.0, z + 100.0, z + 130.0)
        tb("lift_call_button", "button", 219.0, 223.0, 277.0, 278.0, z + 112.0, z + 118.0)
        rgb = LEVEL_RGB[min(j, len(LEVEL_RGB) - 1)] if j > 0 else (0.9, 0.9, 0.9)
        text(f"{self.name}_level_{j}", "LEVEL " + ("G" if j == 0 else str(j)), self.X(TU0 + 150.0),
             self.Y(self.D + 279.4), z + 255.0, -90.0, 34.0, tuple(int(255 * min(1.0, c * 1.4)) for c in rgb))

    def stair(self, z):
        """One storey of open-riser steel stair: flight A north to the half landing, flight B back south, 18 risers,
        steel stringers, 4 cm treads, glass balustrades with a steel handrail on every stringer."""
        tb = self.tbox
        rise = DECK_H / 18.0
        D = self.D
        for k in range(8):
            tb("stair_tread", "dark", 304.0, 406.0, 150.0 + 30.0 * k, 180.0 + 30.0 * k,
               z + (k + 1) * rise - 4.0, z + (k + 1) * rise)
            tb("stair_tread", "dark", 434.0, 536.0, 390.0 - 30.0 * (k + 1), 390.0 - 30.0 * k,
               z + 150.0 + (k + 1) * rise - 4.0, z + 150.0 + (k + 1) * rise)
        tb("stair_landing", "dark", 300.0, 540.0, 390.0, 540.0, z + 140.0, z + 150.0)
        fa = ((D + 150.0, z), (D + 390.0, z + 150.0))
        fb = ((D + 390.0, z + 150.0), (D + 150.0, z + 300.0))
        for (a, b), sts in ((fa, ((300.0, 304.0), (406.0, 410.0))), (fb, ((430.0, 434.0), (536.0, 540.0)))):
            for s0, s1 in sts:
                self.sbox("stair_stringer", "dark", TU0 + s0, TU0 + s1, a, b, 0.0, 25.0)
                self.sbox("stair_balustrade", "glass", TU0 + s0 + 1.4, TU0 + s1 - 1.4, a, b, 25.0, 88.0)
                self.sbox("stair_handrail", "brushed", TU0 + s0, TU0 + s1, a, b, 88.0, 93.0)

    # ---------------------------------------------------------------- entry and exit
    def entry(self):
        f0, d0, d1 = self.floor0, DRIVE[0], DRIVE[1]
        a, b = (self.vs, self.street_z), (-APRON, f0)
        s = abs(b[1] - a[1]) / math.hypot(b[0] - a[0], b[1] - a[1])
        bt = trimmed(a, b, 50.0 * s + 0.1)             # end faces stop where they meet the apron
        self.sbox("drive_asphalt", "asphalt", d0, d1, a, bt, -50.0, 0.0)
        self.box("drive_apron", "asphalt", d0, d1, -APRON, 0.0, self.z_lo - 30.0, f0)
        for k0, k1 in ((d0 - 20.0, d0), (d1, d1 + 20.0)):
            self.sbox("drive_kerb", "granite", k0, k1, a, bt, -50.0, CURB_H)
            self.box("drive_kerb", "granite", k0, k1, -APRON, 0.0, self.z_lo - 30.0, f0 + CURB_H)
        c0, c1 = on_line(a, b, 20.0), trimmed(a, b, 20.0)
        for l0 in (1655.0, 1667.0):
            self.sbox("drive_centre_line", "line_yellow", l0, l0 + 8.0, c0, c1, 0.0, 0.5)
        # the island with its barrier cabinets and arms, ticket machine, pay station and bollards
        i0, i1 = ISLAND
        im = (i0 + i1) / 2.0
        self.box("island", "concrete_light", i0, i1, -500.0, -60.0, f0, f0 + CURB_H)
        for bv in (-525.0, -35.0):
            for zb0, zb1, mk in ((0.0, 70.0, "galv"), (70.0, 78.0, "line_white"), (78.0, 90.0, "galv")):
                B.cyl("bollard", mk, self.X(im), self.Y(bv), f0 + zb0, f0 + zb1, 9.0)
        fz = f0 + CURB_H
        for v0, sign, u_arm in ((-215.0, 1.0, i1 - 15.0), (-395.0, -1.0, i0 + 15.0)):
            self.box("barrier_cabinet", "dark", im - 15.0, im + 15.0, v0, v0 + 30.0, fz, fz + 100.0)
            base = im + sign * 15.0
            for n in range(6):                        # a 3 m arm in 50 cm bands, white and red
                ua, ub = base + sign * 50.0 * n, base + sign * 50.0 * (n + 1)
                self.box("barrier_arm", "arm_white" if n % 2 == 0 else "arm_red", min(ua, ub), max(ua, ub),
                         v0 + 11.0, v0 + 19.0, f0 + 95.0, f0 + 105.0)
        for v0, face in ((-290.0, 1.0), (-470.0, -1.0)):   # ticket machine (entry side), pay station (exit side)
            u0, u1 = (im - 10.0, im + 15.0) if face > 0 else (im - 15.0, im + 10.0)
            self.box("pay_machine", "dark", u0, u1, v0, v0 + 28.0, fz, fz + 125.0)
            su = u1 if face > 0 else u0 - 1.0
            self.box("pay_screen", "screen", su, su + 1.0, v0 + 6.0, v0 + 22.0, fz + 85.0, fz + 107.0)
            self.box("pay_slot", "led", su, su + 1.0, v0 + 10.0, v0 + 18.0, fz + 70.0, fz + 73.0)
        self.box("stop_line", "line_white", i1 + 5.0, d1 - 5.0, -265.0, -235.0, f0, f0 + 0.5)
        self.box("stop_line", "line_white", d0 + 5.0, i0 - 5.0, -345.0, -315.0, f0, f0 + 0.5)
        self.arrow((i1 + d1) / 2.0, -600.0, f0, 1.0)
        self.arrow((d0 + i0) / 2.0, -600.0, f0, -1.0)
        # lit header over the opening, hung from the first deck
        o0, o1 = OPENING
        self.box("entry_header", "dark", o0, o1, 8.0, 20.0, f0 + 215.0, f0 + 275.0)
        self.box("entry_header_face", "sign_blue", o0 + 5.0, o1 - 5.0, 7.0, 8.0, f0 + 220.0, f0 + 270.0)
        hz, hv = f0 + 245.0, self.Y(6.4)
        text(f"{self.name}_header_entry", "ENTRY", self.X((i1 + d1) / 2.0), hv, hz, -90.0, 26.0)
        text(f"{self.name}_header_p", "P", self.X(im), hv, hz, -90.0, 44.0)
        text(f"{self.name}_header_exit", "EXIT", self.X((d0 + i0) / 2.0), hv, hz, -90.0, 26.0)
        point_light(f"{self.name}_entry_light", self.X(im), self.Y(-150.0), f0 + 320.0, 500.0, 1400.0)
        count("entries")

    def arrow(self, uc, vc, z, dirv):
        """A painted arrow 1.8 m long pointing along +v (dirv 1) or -v (dirv -1): a shaft and a two-stroke head
        (the second stroke 5 mm higher, so the strokes never share a surface)."""
        apex = vc + dirv * 90.0
        v0, v1 = sorted((vc - dirv * 90.0, apex - dirv * 25.0))
        self.box("arrow", "line_white", uc - 7.5, uc + 7.5, v0, v1, z, z + 0.5)
        for side, zz in ((-1.0, z), (1.0, z + 0.5)):
            du, dv = side * math.sin(math.radians(40.0)), -dirv * math.cos(math.radians(40.0))
            cu, cv = uc + du * 45.0, apex + dv * 45.0
            B.obox("arrow", "line_white", self.X(cu), self.Y(cv), zz + 0.25, 90.0, 15.0, 0.5,
                   math.degrees(math.atan2(dv, du)))

    # ---------------------------------------------------------------- lighting
    def lighting(self):
        D, T = self.D, self.T
        land = [(55.0 + END - 30.0) / 2.0, D - (55.0 + END - 30.0) / 2.0]
        for j in range(1, T + 1):
            soffit = self.deck(j) - SLAB_T
            spots = [(uc, (r0 + r1) / 2.0) for r0, r1 in zip(self.rows, self.rows[1:]) for uc in (1480.0, 1850.0)]
            spots += [(uc, vm) for vm in land for uc in ((LANE_A[0] + LANE_A[1]) / 2.0, (LANE_B[0] + LANE_B[1]) / 2.0)]
            for uc, vm in spots:
                self.box("batten", "dark", uc - 7.0, uc + 7.0, vm - 60.0, vm + 60.0, soffit - 7.0, soffit)
                self.box("batten_lens", "led", uc - 5.0, uc + 5.0, vm - 58.0, vm + 58.0, soffit - 8.0, soffit - 7.0)
                count("battens")
        for lv in range(T):
            point_light(f"{self.name}_level_{lv}_light", self.X(1665.0), self.Y(D / 2.0), self.deck(lv) + 200.0,
                        600.0, 2200.0)
        # roof deck poles over the column lines, heads reaching over the stalls
        zt = self.deck(T)
        n = len(self.rows)
        for v in (self.rows[n // 3], self.rows[(2 * n) // 3]):
            for u, d in ((XL[3], -1.0), (XL[2], 1.0)):
                self.box("pole_base", "galv", u - 15.0, u + 15.0, v - 15.0, v + 15.0, zt, zt + 2.0)
                B.cyl("pole", "galv", self.X(u), self.Y(v), zt + 2.0, zt + 600.0, 7.0)
                B.cyl("pole_cap", "galv", self.X(u), self.Y(v), zt + 600.0, zt + 604.0, 9.0)
                a0, a1 = sorted((u + d * 7.0, u + d * 80.0))
                self.box("pole_arm", "galv", a0, a1, v - 4.0, v + 4.0, zt + 575.0, zt + 585.0)
                h0, h1 = sorted((u + d * 80.0, u + d * 150.0))
                self.box("pole_head", "dark", h0, h1, v - 15.0, v + 15.0, zt + 570.0, zt + 586.0)
                self.box("pole_lens", "led", h0 + 3.0, h1 - 3.0, v - 12.0, v + 12.0, zt + 569.0, zt + 570.0)
        point_light(f"{self.name}_roof_light", self.X(1665.0), self.Y(D / 2.0), zt + 550.0, 500.0, 2400.0)

    # ---------------------------------------------------------------- stalls and cars
    def parking(self):
        D, T = self.D, self.T
        for j in range(T + 1):
            z = self.deck(j)
            occ = 0.33 if j == T else 0.55
            self.stall_row(z, WEST_ROW, END, D - END, True, occ)
            self.stall_row(z, EAST_ROW, END if j == 0 else 60.0, D - WALK_V, False, occ)
            self.arrow(1800.0, D * 0.35, z, 1.0)
            self.arrow(1530.0, D * 0.65, z, -1.0)
            for k in range(7):                            # zebra walk across the aisle to the lift lobby
                u = AISLE[0] + 30.0 + 80.0 * k
                self.box("zebra", "line_white", u, u + 40.0, D - 420.0, D - 180.0, z, z + 0.5)

    def stall_row(self, z, row, v0, v1, west, occ):
        n = int((v1 - v0 + 1e-6) // STALL_W)
        if n < 1:
            return
        s0 = v0 + (v1 - v0 - n * STALL_W) / 2.0
        for k in range(n + 1):
            v = s0 + k * STALL_W
            self.box("bay_line", "line_white", row[0], row[1], v - 5.0, v + 5.0, z, z + 0.5)
        su = STOP_U[0 if west else 1]
        for k in range(n):
            vc = s0 + (k + 0.5) * STALL_W
            self.box("wheel_stop", "concrete_light", su[0], su[1], vc - 90.0, vc + 90.0, z, z + 12.0)
            count("stalls")
            if self.car_mats is not None and self.rng.random() < occ:
                self.car(CAR_U[0 if west else 1], vc, z, 180.0 if west else 0.0)

    def car(self, uc, vc, z, yaw):
        """A car from bay_cars_detail.py's meshes, nose to the wall (as city_vehicles.py's build_car)."""
        kind = "suv" if self.rng.random() < 0.25 else "sedan"
        r, acc, colour = self.rng.random(), 0.0, PAINTS[-1][0]
        for c, w in PAINTS:
            acc += w
            if r < acc:
                colour = c
                break
        cm = self.car_mats
        cx, cy = self.X(uc), self.Y(vc)
        cs, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

        def put(key, mesh, mat, lx, ly, lz, sx=100.0, sy=100.0, sz=100.0):
            B.mesh(key, mesh, mat, xform(cx + cs * lx - sn * ly, cy + sn * lx + cs * ly, z + lz, yaw, 0.0,
                                         sx / 100.0, sy / 100.0, sz / 100.0))

        put(f"car_body_{kind}_{colour}", f"{CARS}/SM_CarsDetail_Body_{kind}", cm["paint_" + colour], 0.0, 0.0, 0.0)
        put(f"car_glass_{kind}", f"{CARS}/SM_CarsDetail_Glass_{kind}", cm["Glass"], 0.0, 0.0, 0.0)
        put(f"car_trim_{kind}", f"{CARS}/SM_CarsDetail_Trim_{kind}", cm["Trim"], 0.0, 0.0, 0.0)
        wr = 36.0 if kind == "suv" else 33.0
        for side in (-1.0, 1.0):
            for lx in (-130.0, 130.0):
                put("car_tyre", f"{CARS}/SM_CarsDetail_Tyre", cm["Tyre"], lx, side * 79.0, wr, 2 * wr, 24.0, 2 * wr)
                put("car_rim", f"{CARS}/SM_CarsDetail_Rim", cm["Rim"], lx, side * 79.0, wr, 2 * wr, 24.0, 2 * wr)
        hx, hz, hh = (213.5, 72.0, 9.0) if kind == "suv" else (213.0, 62.0, 8.0)
        tz, th = (76.0, 12.0) if kind == "suv" else (64.0, 8.0)
        for ly in (-42.0, 42.0):
            put("car_head", CUBE, cm["Head"], hx, ly, hz, 6.0, 30.0, hh)
            put("car_tail", CUBE, cm["Tail"], -214.5, ly, tz, 4.0, 30.0, th)
        self.n_cars += 1

    # ---------------------------------------------------------------- the P pylon at the driveway mouth
    def pylon(self, clear):
        v = self.vs + 150.0
        for u in (DRIVE[1] + 150.0, DRIVE[0] - 150.0):
            x, y = self.X(u), self.Y(v)
            gz = clear.ground(x, y, z_top=GROUND_TOP)
            if gz is None:
                continue
            if not clear.is_clear(x - 30.0, x + 30.0, y - 70.0, y + 70.0, gz + 5.0, gz + 420.0, margin=50.0,
                                  what=f"{self.name} P sign"):
                continue
            B.slab("pylon_plinth", "concrete_light", x - 20.0, x + 20.0, y - 30.0, y + 30.0, gz - 10.0, gz + 8.0)
            B.slab("pylon_body", "alu", x - 7.0, x + 7.0, y - 15.0, y + 15.0, gz + 8.0, gz + 260.0)
            B.slab("pylon_box", "dark", x - 8.0, x + 8.0, y - 60.0, y + 60.0, gz + 260.0, gz + 410.0)
            for s in (-1.0, 1.0):
                f0, f1 = sorted((s * 8.0, s * 9.0))
                B.slab("pylon_face", "sign_blue", x + f0, x + f1, y - 54.0, y + 54.0, gz + 266.0, gz + 404.0)
                tag = "e" if s > 0 else "w"
                yaw = 0.0 if s > 0 else 180.0
                text(f"{self.name}_pylon_p_{tag}", "P", x + s * 9.6, y, gz + 352.0, yaw, 100.0)
                text(f"{self.name}_pylon_parking_{tag}", "PARKING", x + s * 9.6, y, gz + 287.0, yaw, 20.0)
            point_light(f"{self.name}_pylon_light", x, y - 90.0, gz + 330.0, 200.0, 600.0)
            clear.claim(x - 30.0, x + 30.0, y - 70.0, y + 70.0, gz + 5.0, gz + 420.0)
            count("p_pylons")
            return
        log(f"  {self.name}: no clear spot for the P pylon at the driveway mouth (both sides blocked): skipped")

    def build(self, clear):
        self.structure()
        self.ramps()
        self.edges()
        self.tower()
        self.entry()
        self.lighting()
        self.parking()
        self.pylon(clear)
        log(f"{self.name}: {self.N} levels, {W / 100:.0f} x {self.D / 100:.0f} m at x {self.X(0):.0f}.."
            f"{self.X(W):.0f}, y {self.Y(0):.0f}..{self.Y(self.D):.0f}, floor z {self.floor0:.1f}, roof deck z "
            f"{self.deck(self.T):.1f}, {self.n_cars} cars parked")
        count("cars", self.n_cars)


# ------------------------------------------------------------------ where each garage goes
def slab_spot(name):
    """Quinn's spot: the west (back) half of a core or midrise block inside the 15 m setback, or the west third of a
    growth block (3 m in from its west line, 1.5 m short of the front two thirds); y inside the setback."""
    bx0, bx1, by0, by1 = CP.block(name)
    if CP.ZONE.get(name) == "growth":
        x0, x1 = bx0 + GROWTH_EDGE, bx0 + (bx1 - bx0) / 3.0 - THIRD_KEEP
    else:
        x0, x1 = bx0 + EDGE_KEEP, bx0 + (bx1 - bx0) / 2.0
    return x0, x1, by0 + EDGE_KEEP, by1 - EDGE_KEEP, by0


def growth_signs(name):
    """Keep-outs (sign box grown by SIGN_KEEP) round a growth block's sign, found the way city_outskirts.py finds it:
    any actor in the block, not ours, whose label says growth, or sign together with plot, available, coming or lot."""
    if CP.ZONE.get(name) != "growth":
        return []
    bx0, bx1, by0, by1 = CP.block(name)
    out = []
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        t = lab.lower()
        signish = "sign" in t and any(w in t for w in ("plot", "avail", "coming", "lot", "grow"))
        if lab.startswith(P) or not ("growth" in t or signish):
            continue
        try:
            o, e = a.get_actor_bounds(False)[:2]
        except Exception:  # noqa: BLE001
            continue
        if e.x > 4000.0 or e.y > 4000.0:
            continue                                         # a pad or a folder-sized thing, not a sign
        if bx0 <= o.x <= bx1 and by0 <= o.y <= by1:
            out.append(((o.x - e.x - SIGN_KEEP, o.x + e.x + SIGN_KEEP, o.y - e.y - SIGN_KEEP, o.y + e.y + SIGN_KEEP),
                        lab))
    return out


def find_spot(name, clear, levels):
    """The deepest clear spot (60, 50, then 40 m; the north edge stays put) with its tower and driveway, or None."""
    x0, x1, iy0, iy1, by0 = slab_spot(name)
    if x1 - x0 < W:
        log(f"{name}: spot only {(x1 - x0) / 100:.1f} m wide, the garage needs {W / 100:.0f} m: skipped")
        return None
    gx0 = x0                                    # against the back (west) line
    signs = growth_signs(name)
    for depth in DEPTHS:
        if depth > iy1 - iy0 + 0.1:
            continue
        y0 = iy1 - depth
        g = (gx0, gx0 + W, y0, iy1)
        tw = (gx0 + TU0, gx0 + W, iy1, iy1 + TOWER)
        dr = (gx0 + DRIVE[0] - 20.0, gx0 + DRIVE[1] + 20.0, by0 + 40.0, y0)
        hit = [lab for k, lab in signs for r in (g, tw, dr)
               if r[0] < k[1] and k[0] < r[1] and r[2] < k[3] and k[2] < r[3]]
        if hit:
            log(f"{name} ({depth / 100:.0f} m deep): inside the 10 m keep-out round the growth sign {hit[0]}")
            continue
        pts = [(g[0] + (g[1] - g[0]) * fx, g[2] + (g[3] - g[2]) * fy) for fx in (0.05, 0.5, 0.95)
               for fy in (0.05, 0.5, 0.95)]
        pts += [((tw[0] + tw[1]) / 2.0, (tw[2] + tw[3]) / 2.0), (gx0 + 1475.0, y0 - 350.0), (gx0 + 1855.0, y0 - 350.0)]
        zs = [clear.ground(x, y, z_top=GROUND_TOP) for x, y in pts]
        if any(z is None for z in zs):
            log(f"{name} ({depth / 100:.0f} m deep): no ground under part of the spot")
            continue
        lo, hi = min(zs), max(zs)
        if hi - lo > GROUND_SPREAD:
            log(f"{name} ({depth / 100:.0f} m deep): ground varies {hi - lo:.0f} cm (most {GROUND_SPREAD:.0f})")
            continue
        floor0 = hi + 15.0
        top = floor0 + (levels - 1) * DECK_H
        g_top, t_top = top + ROOF_FIX_H, top + TOWER_TOP_H          # everything the roof deck carries
        ok = (clear.is_clear(*g, hi + 5.0, g_top, margin=100.0, what=f"{name} garage {depth / 100:.0f} m")
              and clear.is_clear(*tw, hi + 5.0, t_top, margin=100.0, what=f"{name} stair tower")
              and clear.is_clear(*dr, hi + 5.0, floor0 + 300.0, margin=50.0, what=f"{name} driveway"))
        if not ok:
            continue
        street = clear.ground(gx0 + (DRIVE[0] + DRIVE[1]) / 2.0, by0 + 60.0, z_top=GROUND_TOP)
        return {"gx0": gx0, "y0": y0, "depth": depth, "floor0": floor0, "z_lo": lo, "by0": by0,
                "street_z": (street if street is not None else lo) + 1.0,
                "claims": [(g, hi + 5.0, g_top), (tw, hi + 5.0, t_top), (dr, hi + 5.0, floor0 + 300.0)]}
    log(f"{name}: no clear spot down to {DEPTHS[-1] / 100:.0f} m deep: skipped")
    return None


def destroy_own():
    n = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            n += 1
    return n


def main():
    log(f"destroyed {destroy_own()} old {P}* actors")
    build_materials()
    car_mats = load_cars()
    clear = CC.Clearance(own_prefix=P, log=log)
    made = []
    for name in CANDIDATES:
        if len(made) >= MAX_GARAGES:
            log(f"{MAX_GARAGES} garages built: the rest of the candidates are left")
            break
        rng = random.Random(SEED + CP.seed(name))
        levels = rng.randint(DECKS_MIN, DECKS_MAX)
        spot = find_spot(name, clear, levels)
        if spot is None:
            count("skipped")
            continue
        for r, z0, z1 in spot["claims"]:
            clear.claim(r[0], r[1], r[2], r[3], z0, z1)
        g = Garage(name, spot, levels, rng, car_mats)
        g.build(clear)
        made.append(name)
    count("garages", len(made))
    B.flush()
    spawn_texts()
    count("lights", LIGHTS[0])
    log(f"done: {len(made)} garages ({', '.join(made) or 'none'}); counts: {dict(sorted(placed.items()))}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}")
    log(traceback.format_exc())
finally:
    with open(LOG_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
