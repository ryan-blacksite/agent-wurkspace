"""Job 317, parking_downtown: downtown parking, hidden (label prefix pkdx_, folder City/Parking/Downtown).

Ryan (Dec 13, the parking rule): "One thing I am noticing is random parking structures way away from anything
that would need it. No parking downtown though. Parking has to be wise, not random... Oh, don't worry, up on
the hill 3 miles away is a parking structure." Parking goes only where people go, sized to it and mostly
hidden: underground entrances, garages wrapped with shopfronts, rooftop lounges or gardens on top, valet
drop-offs at hotels and clubs. "No standalone garage in a district with nothing to serve, out in the hills
or on empty land."

Job (unreal/Jobs/SWARM.md, job 317, Parking 300-317): underground garage entrances on downtown side streets
(a ramp down to a lit portal with a "P" sign, barrier arms, a short lit tunnel mouth; never in the Paseo, a
crossing or a bus stop), two or three garages on blocks with room, wrapped with lit shopfronts on every
street face and with a rooftop lounge or garden on the top deck, and valet drop-off lay-bys with a canopy
at the hotels, clubs and towers. Additions only, Clearance, never on Ryan's tower block.

What it builds (all found at run time with city_clear.Clearance; a blocked trial is skipped and logged):
- Up to 3 shop-wrapped podium garages on downtown blocks with room (core, midrise, paseo and enterable
  blocks, in that order; growth blocks and the landmark block are refused outright, and column A never
  takes an entry off the Paseo). Three levels (ground, one deck, roof deck) on a stone plinth: columns,
  deck slabs, an internal scissor ramp pair, screened open decks (aluminium fins on every face), a glazed
  lift/stair tower in one corner with per-level doors, and parked CarsDetail cars. Every street face is
  wrapped at ground floor with lit shops (glazed bays with mullions, head and sill, a lit interior with
  counters and goods behind the glass, an LED strip, a door bay with handles and a threshold, a canopy
  roof slab with a dark fascia and an invented shop name in lit lettering per bay). The entry face has
  the garage portal in place of the middle shops: a lit "PARKING / P" header, jambs, a driveway apron
  from the block line with kerbs, a centre island with two banded barrier arms, a ticket/pay machine,
  bollards and stop lines, and a "P" pylon by the driveway mouth when a clear spot exists. The top deck
  carries a rooftop lounge-garden along its north side: paver pad, glass screen with an entry gap, a
  pergola over a sofa cluster, a fire bowl with chairs and a facing sofa, a bar with stools and a bottle
  shelf, a parasol with sun loungers, planters with layered planting and small trees, bollard lights.
  Trials try several footprint sizes and anchor spots per block (corners, edge centres, centre) and every
  entry side nearest-first; the first spot whose whole footprint (wraps included), driveway and ground
  (spread at most 80 cm) pass is built, and the block is then left alone.
- Up to 5 underground garage entrances on downtown cross streets (never the Paseo or the Axis boulevard;
  the two edge roads are tried last; mid-block only, at least 18.5 m from a junction). Each is a driveway apron crossing
  the sidewalk, a ramp sloping down into the block between granite cheek walls, a headwall with a lit
  tunnel mouth (piers and lintel round a real opening, a blue "PARKING" sign and a "P" on the pier, an LED
  strip under the lintel), a short lit tunnel behind it (side walls, ceiling with LED strips, a glowing
  back panel), a dark canopy over the mouth on two posts, a barrier cabinet with a banded arm and a ticket
  machine beside the ramp, bollards, edge lines, a "P" pylon on the sidewalk when clear, and one parked
  car approaching on the street when that spot is clear. Positions step along each block frontage until
  one passes Clearance, so a lamp, tree, shelter or parked car in the way moves the entrance along.
- Up to 6 valet drop-off lay-bys at downtown tower/hotel/club frontages (the same candidate blocks, every
  street side except the Paseo side of column A, mid-block positions): a freestanding canopy pavilion on
  the sidewalk (four posts, dark slab and fascia with lit "VALET" lettering, an LED strip and a point
  light under it), stanchions with a rope rail, planters, bollards, painted lay-by lines in the parking
  lane, and one dark luxury car parked in the lay-by facing the traffic on that side (driving on the
  right, as street_traffic.py: on a cross street the north side heads +x, on an avenue the east side
  heads +y).

Method, as the city rules ask:
- Additions only: at the start it destroys only its own pkdx_ actors. Nothing else is destroyed, hidden,
  moved or re-materialled, and no existing actor is touched at all (this job lists no hide-not-delete).
- Every spot is checked with city_clear.Clearance.is_clear before anything is claimed there (all checks
  first, then all claims, so a piece never fails against its own claim), and built spots are claimed to
  the same heights. Ground comes from downward traces started just above street level (GROUND_TOP, never
  the sky), sampled at each spot's corners and centre; a spot whose ground varies more than 80 cm is
  skipped. Optional pieces (pylons, the approaching car at an underground entrance) get their own check
  and are simply left off, logged, when blocked.
- Repeated pieces are instanced: one InstancedStaticMeshComponent actor per part and material across the
  whole job (Batch, as in park_city_parking.py). Lights cast no shadows. Car meshes/materials are
  bay_cars_detail.py's and the glass is building_kit.py's M_RB_LobbyGlass, both checked present on main;
  new materials go in /Game/City/Parking/Downtown. It never saves anything and never opens a level.
- Heights downtown: street asphalt top about z -3798, sidewalk top about -3783, lot pad about -3799
  (city_grid.py); every piece here stands on its traced ground, so those are only sanity checks.

Run in the live editor (PC session only):   py "Scripts/parking_downtown.py"
Log: parking_downtown.txt next to this script.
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

P = "pkdx_"
FOLDER = "City/Parking/Downtown"
ASSETS = "/Game/City/Parking/Downtown"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
CARS = "/Game/Bay/CarsDetail"                          # bay_cars_detail.py's meshes and materials (on main)
GLASS = "/Game/City/RealBuildings/M_RB_LobbyGlass"     # building_kit.py's two-sided translucent glass (on main)
G = CP.G
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

# ------------------------------------------------------------------ where
SEED = 31700
MAX_GARAGES = 3
MAX_UG = 5
MAX_VALETS = 6
# Downtown blocks tried for a podium garage and for valet frontages, best room first: the real-building
# blocks (a tower on the front-centre of the block leaves its back and sides free), then the enterable
# towers' blocks, then the Paseo blocks behind their storefront podium, then the generated midrise
# blocks. Growth blocks (empty land) and the landmark block (the supertall's base) are never tried.
PODIUM_BLOCKS = ["B-N2", "B-S2", "C-S1", "C-N2", "C-S2", "B-S3", "C-S3",
                 "B-N1", "B-S1", "A-N1", "A-S1", "A-N2", "A-S2", "A-S3", "D-N1", "D-S1"]
INSET = 1100.0               # podium footprint at least this far inside every block line (wraps add more)
GROUND_SPREAD = 80.0         # most the ground may vary under a spot; more: next trial
GROUND_TOP = G + 600.0       # ground traces start here
PODIUM_SIZES = [(4600.0, 3200.0), (3200.0, 4600.0), (4200.0, 2100.0),
                (2100.0, 4200.0), (3400.0, 2600.0), (2600.0, 3400.0)]
# cross streets tried for underground entrances, centre of downtown first (y ranges from city_plan)
UG_STREET_ORDER = [(-13500.0, -10500.0), (10500.0, 13500.0), (-25500.0, -22500.0),
                   (22500.0, 25500.0), (-37500.0, -34500.0)]

# ------------------------------------------------------------------ podium garage, local cm: u east, v north
DECK_H = 300.0
T = 2                        # roof deck index (levels: ground, deck 1, roof deck)
SLAB_T = 25.0
WRAP_D = 450.0               # shop wrap depth outside the garage face
WRAP_TOP = 430.0             # shop wrap roof top over floor0 (405 slab underside, 25 cm roof slab)
WRAP_GLASS_H = 360.0         # shop glazing head over floor0
EXP = WRAP_D + 120.0         # search/claim expansion round a podium (wraps plus their thresholds)
FIN_STEP = 60.0
PORTAL_W = 720.0
SHOP_NAMES = ("SABLE & THYME", "METRO DELI", "ATELIER LUMIERE", "THE GRID BAKERY", "VERDE FLORIST",
              "NOIR BOOKS", "CAFE MERIDIAN", "THE MARBLE LOUNGE", "KIOSK HARBOUR", "STUDIO FORMA",
              "LITTLE KAFFE", "MAISON BLEU", "THE DAILY FIBRE", "OLIVE & SALT", "GLASSHOUSE CAFE",
              "NORTH PRESS", "SUD STUDIO", "THE PAPER HOUSE", "AURELIA", "BRASSERIE NINE")
PAINTS = (("w", 0.36), ("s", 0.30), ("k", 0.24), ("b", 0.07), ("r", 0.03))   # CarsDetail paints, no browns

L = []
placed = {}
TEXT_Q = []
LIGHTS = [0]
M = {}


def log(msg):
    L.append(str(msg))
    print("parking_downtown: " + str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


def bays(a, b, target=450.0):
    """Split a..b into shop bays of about target cm; returns [(start, end), ...] edge to edge."""
    n = max(1, int(round((b - a) / target)))
    step = (b - a) / n
    return [(a + i * step, a + (i + 1) * step) for i in range(n)]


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
    a.set_actor_label(P + label)                 # labelled first: a failure below still leaves a pkdx_ actor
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
    "concrete": ("M_Pkdx_Concrete", (0.52, 0.525, 0.53), 0.85),
    "concrete_light": ("M_Pkdx_ConcreteLight", (0.66, 0.66, 0.65), 0.8),
    "deck_top": ("M_Pkdx_DeckCoating", (0.17, 0.18, 0.19), 0.75),
    "asphalt": ("M_Pkdx_Asphalt", (0.035, 0.037, 0.04), 0.88),
    "granite": ("M_Pkdx_KerbGranite", (0.30, 0.31, 0.32), 0.6),
    "groove": ("M_Pkdx_AntiSkid", (0.26, 0.27, 0.28), 0.95),
    "line_white": ("M_Pkdx_LineWhite", (0.82, 0.82, 0.80), 0.6),
    "line_yellow": ("M_Pkdx_LineYellow", (0.85, 0.70, 0.05), 0.6),
    "galv": ("M_Pkdx_Galvanised", (0.56, 0.58, 0.60), 0.45, 1.0),
    "alu": ("M_Pkdx_Aluminium", (0.70, 0.72, 0.75), 0.35, 1.0),
    "brushed": ("M_Pkdx_BrushedSteel", (0.60, 0.60, 0.62), 0.28, 1.0),
    "dark": ("M_Pkdx_DarkMetal", (0.045, 0.05, 0.055), 0.45, 0.8),
    "led": ("M_Pkdx_LED", (1.0, 0.97, 0.92), 0.4, 0.0, 6.0),
    "sign_blue": ("M_Pkdx_SignBlue", (0.02, 0.16, 0.55), 0.35, 0.0, 2.5),
    "screen": ("M_Pkdx_Screen", (0.10, 0.30, 0.62), 0.3, 0.0, 2.0),
    "button": ("M_Pkdx_Button", (0.15, 0.85, 0.35), 0.3, 0.0, 4.0),
    "arm_white": ("M_Pkdx_ArmWhite", (0.88, 0.88, 0.88), 0.4),
    "arm_red": ("M_Pkdx_ArmRed", (0.62, 0.03, 0.03), 0.4),
    "shop_interior": ("M_Pkdx_ShopInterior", (0.80, 0.79, 0.75), 0.7, 0.0, 0.35),
    "fabric_light": ("M_Pkdx_FabricLight", (0.62, 0.64, 0.66), 0.95),
    "fabric_dark": ("M_Pkdx_FabricDark", (0.18, 0.19, 0.21), 0.95),
    "canvas": ("M_Pkdx_CanvasWhite", (0.85, 0.85, 0.83), 0.9),
    "planting": ("M_Pkdx_Planting", (0.05, 0.22, 0.06), 1.0),
    "grass_blade": ("M_Pkdx_GrassBlade", (0.16, 0.36, 0.13), 1.0),
    "soil": ("M_Pkdx_Soil", (0.08, 0.075, 0.07), 1.0),
    "fire": ("M_Pkdx_FireGlow", (1.0, 0.42, 0.07), 0.6, 0.0, 3.0),
}


def build_materials():
    for key, spec in NEW_MATS.items():
        M[key] = make_mat(*spec)
    g = unreal.load_asset(GLASS)
    if g is None:
        raise RuntimeError(f"{GLASS} is missing: building_kit.py's glass is on main, check the project")
    M["glass"] = g
    log(f"materials: {len(M)} ({len(NEW_MATS)} new in {ASSETS}, glass from {GLASS})")


def load_cars():
    """bay_cars_detail.py's car meshes and materials, as park_city_parking.py loads them. None when missing."""
    paths = [f"{CARS}/SM_CarsDetail_{p}_{k}" for p in ("Body", "Glass", "Trim") for k in ("sedan", "suv")]
    paths += [f"{CARS}/SM_CarsDetail_Tyre", f"{CARS}/SM_CarsDetail_Rim", f"{CARS}/M_Bay_CarGlass"]
    paths += [f"{CARS}/M_CarsDetail_{n}" for n in ("Trim", "Tyre", "Rim", "Head", "Tail")]
    paths += [f"{CARS}/M_CarsDetail_Paint_{c}" for c, _ in PAINTS]
    missing = [p for p in paths if not unreal.EditorAssetLibrary.does_asset_exist(p)]
    if missing:
        log(f"WARNING: car assets missing ({', '.join(missing)}): run bay_cars_detail.py first; no cars")
        return None
    mat = {n: unreal.load_asset(f"{CARS}/M_CarsDetail_{n}") for n in ("Trim", "Tyre", "Rim", "Head", "Tail")}
    mat["Glass"] = unreal.load_asset(f"{CARS}/M_Bay_CarGlass")
    for c, _ in PAINTS:
        mat["paint_" + c] = unreal.load_asset(f"{CARS}/M_CarsDetail_Paint_{c}")
    return mat


def place_car(wx, wy, wz, yaw, rng, car_mats):
    """One CarsDetail car at a world spot, nose along yaw (0 = +x), wheels on wz. Returns True when placed."""
    if car_mats is None:
        return False
    kind = "suv" if rng.random() < 0.25 else "sedan"
    r, acc, colour = rng.random(), 0.0, PAINTS[-1][0]
    for c, w in PAINTS:
        acc += w
        if r < acc:
            colour = c
            break
    cm = car_mats
    cs, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def put(key, mesh, mat, lx, ly, lz, sx=100.0, sy=100.0, sz=100.0):
        B.mesh(key, mesh, mat, xform(wx + cs * lx - sn * ly, wy + sn * lx + cs * ly, wz + lz, yaw, 0.0,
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
    count("cars")
    return True


# ------------------------------------------------------------------ face frames (podium-local)
def face_pt(x0, y0, W, D, face, a, d):
    """World point at along-a, outward-d from a podium footprint's face (d<0 is inside the footprint)."""
    if face == "S":
        return (x0 + a, y0 - d)
    if face == "N":
        return (x0 + a, y0 + D + d)
    if face == "W":
        return (x0 - d, y0 + a)
    return (x0 + W + d, y0 + a)          # E


def face_rect(x0, y0, W, D, face, a0, a1, d0, d1):
    """World (x0, x1, y0, y1) of along a0..a1 by outward d0..d1 from a footprint face."""
    p0 = face_pt(x0, y0, W, D, face, a0, d0)
    p1 = face_pt(x0, y0, W, D, face, a1, d1)
    return (min(p0[0], p1[0]), max(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[1], p1[1]))


FACE_YAW = {"S": -90.0, "N": 90.0, "E": 0.0, "W": 180.0}


# ------------------------------------------------------------------ the podium garage
class Podium:
    def __init__(self, spot, rng, car_mats):
        self.name = spot["block"]
        self.x0, self.y0, self.W, self.D = spot["x0"], spot["y0"], spot["W"], spot["D"]
        self.floor0, self.z_lo = spot["floor0"], spot["z_lo"]
        self.entry = spot["entry"]                    # face the driveway comes in on
        self.pc = spot["pc"]                          # portal centre, along coords on the entry face
        self.g0, self.g1 = self.pc - PORTAL_W / 2.0, self.pc + PORTAL_W / 2.0
        self.dist = spot["dist"]                      # footprint face to that block line, along outward
        self.pylon = spot.get("pylon")                # (along, d, gz) or None
        self.rng = rng
        self.car_mats = car_mats
        self.ramp_u = self.W >= self.D                # ramp strip runs along the long axis
        self.tu0 = 70.0 if self.ramp_u else self.W - 630.0   # lift tower corner (SW, or SE beside a west ramp)
        self.tv0 = 70.0
        self.shop_off = CP.seed(self.name) % len(SHOP_NAMES)
        self.n_shops = 0
        self.lounge = None
        self.ulines = self._lines("u")
        self.vlines = self._lines("v")

    # local -> world
    def X(self, u):
        return self.x0 + u

    def Y(self, v):
        return self.y0 + v

    def deck(self, j):
        return self.floor0 + j * DECK_H

    def _lines(self, axis):
        if axis == "u":
            lo, hi = (150.0, self.W - 150.0) if self.ramp_u else (720.0, self.W - 720.0)
        else:
            lo, hi = (720.0, self.D - 720.0) if self.ramp_u else (150.0, self.D - 150.0)
        if hi <= lo:
            return [(lo + hi) / 2.0]
        out = [lo] + frange(lo + 850.0, hi - 1.0, 850.0)
        if hi - out[-1] > 300.0:
            out.append(hi)
        return out

    def box(self, key, mk, u0, u1, v0, v1, z0, z1):
        B.slab(key, mk, self.X(u0), self.X(u1), self.Y(v0), self.Y(v1), z0, z1)

    def rf(self, face, a0, a1, d0, d1):
        return face_rect(self.x0, self.y0, self.W, self.D, face, a0, a1, d0, d1)

    def pf(self, face, a, d):
        return face_pt(self.x0, self.y0, self.W, self.D, face, a, d)

    def fbox(self, key, mk, face, a0, a1, d0, d1, z0, z1):
        r = self.rf(face, a0, a1, d0, d1)
        B.slab(key, mk, r[0], r[1], r[2], r[3], z0, z1)

    # ---------------------------------------------------------------- structure
    def structure(self):
        W, D, f0 = self.W, self.D, self.floor0
        self.box("ground_slab", "concrete", 0.0, W, 0.0, D, self.z_lo - 30.0, f0)
        if self.ramp_u:
            well = (620.0, W - 620.0, 40.0, 680.0)
        else:
            well = (40.0, 680.0, 620.0, D - 620.0)
        tower_r = (self.tu0 - 10.0, self.tu0 + 570.0, self.tv0 - 10.0, self.tv0 + 570.0)
        for j in (1, 2):
            top = self.deck(j)
            mk = "deck_top" if j == T else "concrete"
            for r in subtract((0.0, W, 0.0, D), [well, tower_r]):
                self.box("deck_slab", mk, r[0], r[1], r[2], r[3], top - SLAB_T, top)
            if self.ramp_u:      # beam under the deck edge along the ramp well
                self.box("beam", "concrete", 620.0, W - 620.0, 660.0, 700.0, top - SLAB_T - 50.0, top - SLAB_T)
            else:
                self.box("beam", "concrete", 660.0, 700.0, 620.0, D - 620.0, top - SLAB_T - 50.0, top - SLAB_T)
        n_col = 0
        for uc in self.ulines:
            for vc in self.vlines:
                if self.tu0 - 10.0 < uc < self.tu0 + 570.0 and self.tv0 - 10.0 < vc < self.tv0 + 570.0:
                    continue                      # inside the lift tower footprint
                for j in (0, 1):
                    self.box("column", "concrete", uc - 20.0, uc + 20.0, vc - 30.0, vc + 30.0,
                             self.deck(j), self.deck(j + 1) - SLAB_T)
                n_col += 1
        count("columns", n_col)

    def sbox_u(self, key, mk, v0, v1, a, b, o0, o1):
        """A box across v0..v1 laid along the line a -> b ((u, z) points, u increasing), from o0 to o1
        along the line's upward normal (o < 0: below the line)."""
        du, dz = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(du, dz)
        nu, nz = -dz / ln, du / ln
        m = (o0 + o1) / 2.0
        cu = (a[0] + b[0]) / 2.0 + nu * m
        cz = (a[1] + b[1]) / 2.0 + nz * m
        B.obox(key, mk, self.X(cu), self.Y((v0 + v1) / 2.0), cz, ln, v1 - v0, o1 - o0,
               0.0, math.degrees(math.atan2(dz, du)))

    def sbox_v(self, key, mk, u0, u1, a, b, o0, o1):
        """As sbox_u but along the line a -> b ((v, z) points, v increasing), across u0..u1."""
        dv, dz = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dv, dz)
        nv, nz = -dz / ln, dv / ln
        m = (o0 + o1) / 2.0
        cv = (a[0] + b[0]) / 2.0 + nv * m
        cz = (a[1] + b[1]) / 2.0 + nz * m
        B.obox(key, mk, self.X((u0 + u1) / 2.0), self.Y(cv), cz, ln, u1 - u0, o1 - o0,
               90.0, math.degrees(math.atan2(dz, dv)))

    def ramps(self):
        f0 = self.floor0
        if self.ramp_u:
            a1, b1 = (700.0, f0), (self.W - 700.0, self.deck(1))
            a2, b2 = (700.0, self.deck(2)), (self.W - 700.0, self.deck(1))
            for a, b in ((a1, b1), (a2, b2)):
                self.sbox_u("ramp_slab", "concrete", 60.0, 660.0, a, b, -SLAB_T, 0.0)
                self.sbox_u("ramp_wall", "concrete", 60.0, 75.0, a, b, 0.0, 105.0)
                self.sbox_u("ramp_wall", "concrete", 645.0, 660.0, a, b, 0.0, 105.0)
                self.sbox_u("ramp_line", "line_yellow", 85.0, 95.0, a, b, 0.0, 0.5)
                self.sbox_u("ramp_line", "line_yellow", 625.0, 635.0, a, b, 0.0, 0.5)
                self.sbox_u("ramp_led", "led", 640.0, 645.0, a, b, 100.0, 104.0)
            self.box("ramp_joint_plate", "galv", self.W - 712.0, self.W - 688.0, 75.0, 645.0,
                     self.deck(1), self.deck(1) + 1.0)
        else:
            a1, b1 = (700.0, f0), (self.D - 700.0, self.deck(1))
            a2, b2 = (700.0, self.deck(2)), (self.D - 700.0, self.deck(1))
            for a, b in ((a1, b1), (a2, b2)):
                self.sbox_v("ramp_slab", "concrete", 60.0, 660.0, a, b, -SLAB_T, 0.0)
                self.sbox_v("ramp_wall", "concrete", 60.0, 75.0, a, b, 0.0, 105.0)
                self.sbox_v("ramp_wall", "concrete", 645.0, 660.0, a, b, 0.0, 105.0)
                self.sbox_v("ramp_line", "line_yellow", 85.0, 95.0, a, b, 0.0, 0.5)
                self.sbox_v("ramp_line", "line_yellow", 625.0, 635.0, a, b, 0.0, 0.5)
                self.sbox_v("ramp_led", "led", 640.0, 645.0, a, b, 100.0, 104.0)
            self.box("ramp_joint_plate", "galv", 75.0, 645.0, self.D - 712.0, self.D - 688.0,
                     self.deck(1), self.deck(1) + 1.0)
        count("ramps", 2)

    # ---------------------------------------------------------------- edges: parapets and fin screens
    def edges(self):
        W, D, f0 = self.W, self.D, self.floor0
        for j in range(T + 1):
            z = self.deck(j)

            def segs(face, lo, hi):
                if j == 0 and face == self.entry:
                    return [(lo, self.g0), (self.g1, hi)]
                return [(lo, hi)]

            for a0, a1 in segs("S", 0.0, W):
                self.box("parapet", "concrete", a0, a1, 8.0, 23.0, z, z + 105.0)
            for a0, a1 in segs("N", 0.0, W):
                self.box("parapet", "concrete", a0, a1, D - 23.0, D - 8.0, z, z + 105.0)
            for a0, a1 in segs("W", 0.0, D):
                self.box("parapet", "concrete", 8.0, 23.0, a0, a1, z, z + 105.0)
            for a0, a1 in segs("E", 0.0, D):
                self.box("parapet", "concrete", W - 23.0, W - 8.0, a0, a1, z, z + 105.0)
        # vertical fin screens outside every face, from the shop-wrap roof to the roof parapet top
        z0, z1 = f0 + WRAP_TOP, self.deck(T) + 110.0
        for u in frange(10.0, W - 9.0, FIN_STEP):
            self.fbox("screen_fin", "alu", "S", u - 1.0, u + 1.0, 4.0, 20.0, z0, z1)
            self.fbox("screen_fin", "alu", "N", u - 1.0, u + 1.0, 4.0, 20.0, z0, z1)
        for v in frange(10.0, D - 9.0, FIN_STEP):
            self.fbox("screen_fin", "alu", "W", v - 1.0, v + 1.0, 4.0, 20.0, z0, z1)
            self.fbox("screen_fin", "alu", "E", v - 1.0, v + 1.0, 4.0, 20.0, z0, z1)
        for cu, cv in ((-12.0, -12.0), (W + 4.0, -12.0), (-12.0, D + 4.0), (W + 4.0, D + 4.0)):
            self.box("screen_corner", "alu", cu, cu + 16.0, cv, cv + 16.0, z0, z1)
        for face, ln in (("S", W), ("N", W), ("W", D), ("E", D)):
            self.fbox("screen_rail", "alu", face, 0.0, ln, 2.0, 22.0, z0 - 8.0, z0)
            self.fbox("screen_rail", "alu", face, 0.0, ln, 2.0, 22.0, z1, z1 + 6.0)
            for j in (1, 2):
                zj = self.deck(j)
                self.fbox("screen_bracket_rail", "alu", face, 0.0, ln, 0.0, 4.0, zj - 20.0, zj - 12.0)

    # ---------------------------------------------------------------- lift and stair tower
    def tower(self):
        tu, tv, f0 = self.tu0, self.tv0, self.floor0
        zt = self.deck(T)
        roof0, roof1 = zt + 260.0, zt + 285.0
        # concrete lift shaft at the tower's back (north-west of its own square), glazed faces south and east
        self.box("tower_shaft", "concrete", tu, tu + 260.0, tv + 280.0, tv + 540.0, f0, zt + 420.0)
        self.box("tower_shaft_cap", "alu", tu - 5.0, tu + 265.0, tv + 275.0, tv + 545.0, zt + 420.0, zt + 430.0)
        for du in (0.0, 540.0):
            for dv in (0.0, 540.0):
                self.box("tower_post", "alu", tu + du, tu + du + 20.0, tv + dv, tv + dv + 20.0, f0, roof0)
        for r in subtract((tu, tu + 560.0, tv, tv + 560.0), [(tu, tu + 260.0, tv + 280.0, tv + 540.0)]):
            self.box("tower_roof", "concrete", r[0], r[1], r[2], r[3], roof0, roof1)
        # fascia ring round the tower top
        self.box("tower_fascia", "alu", tu - 6.0, tu + 566.0, tv - 6.0, tv, zt + 255.0, zt + 300.0)
        self.box("tower_fascia", "alu", tu - 6.0, tu + 566.0, tv + 560.0, tv + 566.0, zt + 255.0, zt + 300.0)
        self.box("tower_fascia", "alu", tu - 6.0, tu, tv, tv + 560.0, zt + 255.0, zt + 300.0)
        self.box("tower_fascia", "alu", tu + 560.0, tu + 566.0, tv, tv + 560.0, zt + 255.0, zt + 300.0)
        for j in range(T + 1):
            z = self.deck(j)
            hi = self.deck(j + 1) - 20.0 if j < T else zt + 255.0
            lo = z + 15.0
            if j > 0:      # landing slab filling the deck-slab hole at this level
                self.box("tower_landing", "concrete", tu, tu + 560.0, tv, tv + 280.0, z - 20.0, z)
                self.box("tower_landing", "concrete", tu + 260.0, tu + 560.0, tv + 280.0, tv + 560.0, z - 20.0, z)
            # south face: sill, head, mullions, glass panes (the stair bay west of the shaft junction)
            self.box("tower_sill", "alu", tu + 20.0, tu + 560.0, tv - 2.0, tv + 8.0, z, z + 15.0)
            self.box("tower_head", "alu", tu + 20.0, tu + 560.0, tv - 2.0, tv + 8.0, hi - 5.0, hi)
            for mu in (tu + 20.0, tu + 260.0, tu + 410.0, tu + 560.0):
                self.box("tower_mullion", "alu", mu - 3.0, mu + 3.0, tv - 4.0, tv + 10.0, lo, hi - 5.0)
            for p0, p1 in ((tu + 20.0, tu + 257.0), (tu + 263.0, tu + 407.0), (tu + 413.0, tu + 560.0)):
                self.box("tower_glass", "glass", p0, p1, tv + 2.0, tv + 4.4, lo, hi - 5.0)
            # east face: sill, head, mullions, glass panes either side of the deck door (v door+80..+180)
            self.box("tower_sill", "alu", tu + 552.0, tu + 562.0, tv, tv + 560.0, z, z + 15.0)
            self.box("tower_head", "alu", tu + 552.0, tu + 562.0, tv, tv + 560.0, hi - 5.0, hi)
            for mv in (tv, tv + 280.0, tv + 560.0):
                self.box("tower_mullion", "alu", tu + 550.0, tu + 564.0, mv - 3.0, mv + 3.0, lo, hi - 5.0)
            for p0, p1 in ((tv, tv + 74.0), (tv + 186.0, tv + 277.0), (tv + 283.0, tv + 560.0)):
                self.box("tower_glass", "glass", tu + 555.6, tu + 558.0, p0, p1, lo, hi - 5.0)
            self.box("tower_door_glass", "glass", tu + 552.0, tu + 562.0, tv + 80.0, tv + 180.0, z + 15.0, z + 220.0)
            self.box("tower_door_rail", "alu", tu + 552.0, tu + 562.0, tv + 80.0, tv + 180.0, z + 210.0, z + 220.0)
            for dvv in (tv + 74.0, tv + 180.0):
                self.box("tower_door_stile", "alu", tu + 552.0, tu + 562.0, dvv, dvv + 6.0, z + 15.0, z + 220.0)
            self.box("tower_door_handle", "brushed", tu + 560.0, tu + 566.0, tv + 165.0, tv + 171.0, z + 90.0, z + 135.0)
            # west and north faces of the tower square: fixed glass proud of the shaft (reads as the stair)
            self.box("tower_glass", "glass", tu - 2.4, tu, tv + 280.0, tv + 540.0, lo, hi - 5.0)
            self.box("tower_glass", "glass", tu, tu + 260.0, tv + 560.0, tv + 562.4, lo, hi - 5.0)
            # lift doors on the shaft's east face (proud of it), call panel and button beside them
            self.box("lift_frame", "brushed", tu + 260.0, tu + 264.0, tv + 300.0, tv + 310.0, z, z + 220.0)
            self.box("lift_frame", "brushed", tu + 260.0, tu + 264.0, tv + 390.0, tv + 400.0, z, z + 220.0)
            self.box("lift_frame", "brushed", tu + 260.0, tu + 264.0, tv + 300.0, tv + 400.0, z + 210.0, z + 220.0)
            self.box("lift_door", "brushed", tu + 261.0, tu + 264.0, tv + 310.0, tv + 390.0, z, z + 210.0)
            self.box("lift_call_panel", "dark", tu + 260.0, tu + 264.0, tv + 420.0, tv + 432.0, z + 100.0, z + 130.0)
            self.box("lift_call_button", "button", tu + 264.0, tu + 265.0, tv + 424.0, tv + 428.0, z + 112.0, z + 118.0)
        # lit P sign over the tower roof, readable from south and north
        for pu in (tu + 330.0, tu + 460.0):
            self.box("roof_sign_post", "dark", pu, pu + 10.0, tv + 270.0, tv + 290.0, roof1, roof1 + 150.0)
        self.box("roof_sign_box", "dark", tu + 310.0, tu + 510.0, tv + 270.0, tv + 290.0, roof1 + 150.0, roof1 + 350.0)
        self.box("roof_sign_face", "sign_blue", tu + 315.0, tu + 505.0, tv + 269.0, tv + 270.0, roof1 + 155.0, roof1 + 345.0)
        self.box("roof_sign_face", "sign_blue", tu + 315.0, tu + 505.0, tv + 290.0, tv + 291.0, roof1 + 155.0, roof1 + 345.0)
        text(f"{self.name}_tower_p_s", "P", self.X(tu + 410.0), self.Y(tv + 268.4), roof1 + 250.0, -90.0, 170.0)
        text(f"{self.name}_tower_p_n", "P", self.X(tu + 410.0), self.Y(tv + 291.6), roof1 + 250.0, 90.0, 170.0)
        point_light(f"{self.name}_tower_light", self.X(tu + 280.0), self.Y(tv + 280.0), zt + 180.0, 250.0, 1300.0)
        count("towers")

    # ---------------------------------------------------------------- shop wraps on every street face
    def shop_face(self, face):
        f0 = self.floor0
        if face in ("S", "N"):
            a0, a1 = -WRAP_D, self.W + WRAP_D
        else:
            a0, a1 = 0.0, self.D
        gap = (self.g0, self.g1) if face == self.entry else None
        segs = [(a0, a1)] if gap is None else [(a0, gap[0]), (gap[1], a1)]
        for s0, s1 in segs:
            self.fbox("wrap_floor", "concrete_light", face, s0, s1, 0.0, WRAP_D, self.z_lo - 30.0, f0)
            self.fbox("wrap_back", "shop_interior", face, s0, s1, 0.0, 15.0, f0, f0 + 405.0)
            self.fbox("wrap_head", "dark", face, s0, s1, 425.0, 450.0, f0 + WRAP_GLASS_H, f0 + 405.0)
            self.fbox("wrap_sill", "dark", face, s0, s1, 448.0, 452.0, f0, f0 + 15.0)
        self.fbox("wrap_roof", "concrete", face, a0, a1, 0.0, WRAP_D + 5.0, f0 + 405.0, f0 + WRAP_TOP)
        self.fbox("wrap_fascia", "dark", face, a0, a1, WRAP_D, WRAP_D + 10.0, f0 + 380.0, f0 + WRAP_TOP)
        self.fbox("wrap_end", "concrete_light", face, a0, a0 + 15.0, 0.0, WRAP_D, f0, f0 + 405.0)
        self.fbox("wrap_end", "concrete_light", face, a1 - 15.0, a1, 0.0, WRAP_D, f0, f0 + 405.0)
        self.fbox("wrap_corner_post", "dark", face, a0 - 8.0, a0 + 12.0, 438.0, 458.0, f0, f0 + WRAP_GLASS_H)
        self.fbox("wrap_corner_post", "dark", face, a1 - 12.0, a1 + 8.0, 438.0, 458.0, f0, f0 + WRAP_GLASS_H)
        # one door bay per face, in its longest segment
        door_seg = max(segs, key=lambda s: s[1] - s[0])
        for si, (s0, s1) in enumerate(segs):
            spans = bays(s0, s1)
            is_door_seg = (s0, s1) == door_seg
            door_i = len(spans) // 2 if is_door_seg else -1
            for b0, b1 in spans[1:]:
                self.fbox("wrap_partition", "concrete_light", face, b0 - 4.0, b0 + 4.0, 15.0, 442.0,
                          f0 + 15.0, f0 + 405.0)
                self.fbox("wrap_mullion", "alu", face, b0 - 6.0, b0 + 6.0, 436.0, 456.0, f0, f0 + WRAP_GLASS_H)
            for i, (b0, b1) in enumerate(spans):
                mid = (b0 + b1) / 2.0
                if i == door_i:
                    for l0, l1 in ((b0 + 6.0, mid - 3.0), (mid + 3.0, b1 - 6.0)):
                        self.fbox("shop_door_glass", "glass", face, l0, l1, 442.0, 450.0, f0 + 30.0,
                                  f0 + WRAP_GLASS_H)
                        self.fbox("shop_door_rail", "alu", face, l0, l1, 440.0, 452.0, f0 + 15.0, f0 + 30.0)
                    self.fbox("shop_door_stile", "alu", face, mid - 3.0, mid + 3.0, 438.0, 452.0,
                              f0 + 15.0, f0 + WRAP_GLASS_H)
                    for ha in (mid - 21.0, mid + 15.0):
                        self.fbox("shop_door_handle", "brushed", face, ha, ha + 6.0, 452.0, 459.0,
                                  f0 + 90.0, f0 + 132.0)
                    self.fbox("shop_threshold", "concrete_light", face, b0 + 50.0, b1 - 50.0, WRAP_D, WRAP_D + 90.0,
                              self.z_lo - 10.0, f0 + 2.0)
                    count("shop_doors")
                else:
                    self.fbox("shop_glass", "glass", face, b0 + 6.0, b1 - 6.0, 442.0, 450.0, f0 + 15.0,
                              f0 + WRAP_GLASS_H)
                    self.fbox("shop_counter", "dark", face, b0 + 75.0, b1 - 75.0, 215.0, 330.0, f0, f0 + 95.0)
                    self.fbox("shop_counter_top", "concrete_light", face, b0 + 60.0, b1 - 60.0, 200.0, 345.0,
                              f0 + 95.0, f0 + 102.0)
                    for goff, gh, gmk in ((-82.0, 24.0, "canvas"), (-26.0, 16.0, "fabric_dark"),
                                          (32.0, 20.0, "fabric_light")):
                        self.fbox("shop_goods", gmk, face, mid + goff - 14.0, mid + goff + 14.0, 288.0, 312.0,
                                  f0 + 102.0, f0 + 102.0 + gh)
                self.fbox("shop_led_strip", "led", face, b0 + 10.0, b1 - 10.0, 428.0, 440.0,
                          f0 + 354.0, f0 + 360.0)
                nm = SHOP_NAMES[(self.shop_off + self.n_shops) % len(SHOP_NAMES)]
                px, py = self.pf(face, mid, WRAP_D + 12.0)
                text(f"{self.name}_shop_{face}{si}_{i}", nm, px, py, f0 + 405.0, FACE_YAW[face], 34.0)
                self.n_shops += 1

    def entry_header(self):
        """The lit header over the portal gap in the entry face's shop wrap, and its jambs."""
        face, f0 = self.entry, self.floor0
        self.fbox("entry_jamb", "concrete", face, self.g0 - 18.0, self.g0, 15.0, WRAP_D, f0, f0 + 260.0)
        self.fbox("entry_jamb", "concrete", face, self.g1, self.g1 + 18.0, 15.0, WRAP_D, f0, f0 + 260.0)
        self.fbox("entry_header", "dark", face, self.g0, self.g1, 0.0, WRAP_D, f0 + 260.0, f0 + 405.0)
        self.fbox("entry_sign_face", "sign_blue", face, self.g0 + 5.0, self.g1 - 5.0, WRAP_D, WRAP_D + 10.0,
                  f0 + 275.0, f0 + 380.0)
        yaw = FACE_YAW[face]
        px, py = self.pf(face, self.g0 + 110.0, WRAP_D + 12.0)
        text(f"{self.name}_portal_p", "P", px, py, f0 + 328.0, yaw, 95.0)
        px, py = self.pf(face, self.pc + 60.0, WRAP_D + 12.0)
        text(f"{self.name}_portal_parking", "PARKING", px, py, f0 + 328.0, yaw, 46.0)
        px, py = self.pf(face, self.pc, -250.0)
        point_light(f"{self.name}_entry_light", px, py, f0 + 235.0, 500.0, 1500.0)

    # ---------------------------------------------------------------- driveway, barriers, pylon
    def entry(self):
        face, f0, pc, dist = self.entry, self.floor0, self.pc, self.dist
        self.fbox("drive_apron", "asphalt", face, pc - 360.0, pc + 360.0, 0.0, dist, self.z_lo - 30.0, f0)
        self.fbox("drive_floor", "asphalt", face, pc - 360.0, pc + 360.0, -800.0, 0.0, f0, f0 + 0.6)
        self.fbox("drive_kerb", "granite", face, pc - 380.0, pc - 360.0, WRAP_D, dist, f0, f0 + 15.0)
        self.fbox("drive_kerb", "granite", face, pc + 360.0, pc + 380.0, WRAP_D, dist, f0, f0 + 15.0)
        self.fbox("island", "concrete_light", face, pc - 30.0, pc + 30.0, 560.0, min(dist, 1100.0), f0, f0 + 15.0)
        iz = f0 + 15.0
        for d_cab, sgn in ((640.0, 1.0), (1000.0, -1.0)):
            if d_cab > dist - 60.0:
                continue
            self.fbox("barrier_cabinet", "dark", face, pc - 25.0, pc + 25.0, d_cab - 35.0, d_cab + 35.0,
                      iz, iz + 100.0)
            base = pc + sgn * 25.0
            for n in range(6):                     # a 3 m arm in 50 cm bands, white and red
                a0 = base + sgn * 50.0 * n
                a1 = base + sgn * 50.0 * (n + 1)
                self.fbox("barrier_arm", "arm_white" if n % 2 == 0 else "arm_red", face,
                          min(a0, a1), max(a0, a1), d_cab - 4.0, d_cab + 4.0, f0 + 95.0, f0 + 105.0)
        if dist > 700.0:                            # ticket / pay machine on the island, facing the entry lane (+along)
            self.fbox("pay_machine", "dark", face, pc - 22.0, pc + 22.0, 780.0, 820.0, iz, iz + 125.0)
            self.fbox("pay_screen", "screen", face, pc + 22.0, pc + 23.0, 788.0, 812.0, iz + 85.0, iz + 110.0)
            self.fbox("pay_slot", "led", face, pc + 22.0, pc + 23.0, 795.0, 805.0, iz + 65.0, iz + 77.0)
        for ba, bd in ((pc - 28.0, 575.0), (pc + 28.0, 575.0), (pc - 28.0, 1085.0), (pc + 28.0, 1085.0)):
            if bd > dist - 20.0:
                continue
            bx, by = self.pf(face, ba, bd)
            B.cyl("bollard", "galv", bx, by, iz, iz + 70.0, 9.0)
            B.cyl("bollard_top", "dark", bx, by, iz + 70.0, iz + 78.0, 9.0)
        self.fbox("stop_line", "line_white", face, pc + 40.0, pc + 330.0, 668.0, 698.0, f0, f0 + 0.6)
        self.fbox("stop_line", "line_white", face, pc - 330.0, pc - 40.0, 915.0, 945.0, f0, f0 + 0.6)
        count("entries")

    def pylon(self):
        if self.pylon is None:
            log(f"  {self.name}: no clear spot for a P pylon at the driveway mouth: skipped")
            return
        along, d, gz = self.pylon
        face = self.entry
        self.fbox("pylon_plinth", "concrete_light", face, along - 20.0, along + 20.0, d - 30.0, d + 30.0,
                  gz - 10.0, gz + 8.0)
        self.fbox("pylon_body", "alu", face, along - 7.0, along + 7.0, d - 15.0, d + 15.0, gz + 8.0, gz + 260.0)
        self.fbox("pylon_box", "dark", face, along - 8.0, along + 8.0, d - 60.0, d + 60.0, gz + 260.0, gz + 410.0)
        for sgn, yaw in ((1.0, FACE_YAW[face]), (-1.0, FACE_YAW[face] + 180.0)):
            dd = d + sgn * 60.0
            flo, fhi = (dd, dd + 1.0) if sgn > 0 else (dd - 1.0, dd)
            self.fbox("pylon_face", "sign_blue", face, along - 54.0, along + 54.0, flo, fhi, gz + 266.0, gz + 404.0)
            px, py = self.pf(face, along, dd + sgn * 1.6)
            tag = "o" if sgn > 0 else "i"
            text(f"{self.name}_pylon_p_{tag}", "P", px, py, gz + 352.0, yaw, 100.0)
            text(f"{self.name}_pylon_parking_{tag}", "PARKING", px, py, gz + 287.0, yaw, 20.0)
        px, py = self.pf(face, along, d - 90.0)
        point_light(f"{self.name}_pylon_light", px, py, gz + 330.0, 200.0, 600.0)
        count("p_pylons")

    # ---------------------------------------------------------------- lighting and stalls
    def lighting(self):
        W, D = self.W, self.D
        zt = self.deck(T)
        u0, u1, v0, v1 = self.lounge
        for j in (1, 2):
            soffit = self.deck(j) - SLAB_T
            rows = [1000.0, (1000.0 + D - 1000.0) / 2.0, D - 1000.0] if D > 2400.0 else [D / 2.0]
            for uc in frange(400.0, W - 300.0, 900.0):
                for vc in rows:
                    if self.ramp_u and vc < 720.0 and 620.0 < uc < W - 620.0 and j == 1:
                        continue                      # over the ramp well in deck 1: no slab to mount on
                    self.box("batten", "dark", uc - 7.0, uc + 7.0, vc - 60.0, vc + 60.0, soffit - 7.0, soffit)
                    self.box("batten_lens", "led", uc - 5.0, uc + 5.0, vc - 58.0, vc + 58.0, soffit - 8.0, soffit - 7.0)
                    count("battens")
            point_light(f"{self.name}_level{j - 1}_light", self.X(W / 2.0), self.Y(D / 2.0),
                        self.deck(j - 1) + 200.0, 600.0, 2200.0)
        # roof light poles at the west and east ends, south of the stall row, arms reaching north over it;
        # skipped where the lounge stands (its bollard lights and point light cover that side)
        pv = D - 760.0
        for pu in (150.0, W - 150.0):
            if u0 - 40.0 <= pu <= u1 + 40.0 and v0 - 40.0 <= pv <= v1 + 40.0:
                count("skipped_roof_poles")
                continue
            self.box("pole_base", "galv", pu - 15.0, pu + 15.0, pv - 15.0, pv + 15.0, zt, zt + 2.0)
            B.cyl("pole", "galv", self.X(pu), self.Y(pv), zt + 2.0, zt + 600.0, 7.0)
            B.cyl("pole_cap", "galv", self.X(pu), self.Y(pv), zt + 600.0, zt + 604.0, 9.0)
            self.box("pole_arm", "galv", pu - 4.0, pu + 4.0, pv + 7.0, pv + 80.0, zt + 575.0, zt + 585.0)
            self.box("pole_head", "dark", pu - 15.0, pu + 15.0, pv + 80.0, pv + 150.0, zt + 570.0, zt + 586.0)
            self.box("pole_lens", "led", pu - 12.0, pu + 12.0, pv + 83.0, pv + 147.0, zt + 569.0, zt + 570.0)
        point_light(f"{self.name}_roof_light", self.X(W / 2.0), self.Y(D / 2.0), zt + 550.0, 400.0, 2400.0)

    def parking(self):
        W, D = self.W, self.D
        u0, u1, v0, v1 = self.lounge
        for j in range(T + 1):
            z = self.deck(j)
            occ = 0.33 if j == T else 0.5
            # north row, nose to the north parapet
            centres = frange(300.0, W - 290.0, 270.0)
            lines = [centres[0] - 135.0] + [c + 135.0 for c in centres] if centres else []
            for ln in lines:
                self.box("bay_line", "line_white", ln - 5.0, ln + 5.0, D - 520.0, D - 40.0, z, z + 0.5)
            self.arrow(W / 2.0, D * 0.45, z, 1.0)
            self.arrow(W / 2.0 - 900.0, D * 0.6, z, -1.0)
            for uc in centres:
                vc = D - 280.0
                self.box("wheel_stop", "concrete_light", uc - 90.0, uc + 90.0, D - 105.0, D - 90.0, z, z + 12.0)
                count("stalls")
                if any(abs(uc - c) < 150.0 for c in self.ulines):
                    continue
                if j == T and u0 - 150.0 <= uc <= u1 + 150.0 and v0 - 150.0 <= vc <= v1 + 150.0:
                    continue                          # the rooftop lounge stands here
                if j == 0 and self.entry == "N" and abs(uc - self.pc) < 500.0:
                    continue                          # the portal lane off the north face
                if self.car_mats is not None and self.rng.random() < occ:
                    place_car(self.X(uc), self.Y(vc), z, 90.0, self.rng, self.car_mats)
            if W < 3400.0:
                continue
            # west and east rows on wide garages, nose to the side parapet
            vcentres = frange(900.0, D - 290.0, 270.0)
            for side_u, yaw, face in ((280.0, 180.0, "W"), (W - 280.0, 0.0, "E")):
                u_row = (40.0, 520.0) if face == "W" else (W - 520.0, W - 40.0)
                for ln in ([vcentres[0] - 135.0] + [c + 135.0 for c in vcentres] if vcentres else []):
                    self.box("bay_line", "line_white", u_row[0], u_row[1], ln - 5.0, ln + 5.0, z, z + 0.5)
                for vc in vcentres:
                    if face == "W":
                        self.box("wheel_stop", "concrete_light", side_u - 190.0, side_u - 175.0,
                                 vc - 90.0, vc + 90.0, z, z + 12.0)
                    else:
                        self.box("wheel_stop", "concrete_light", side_u + 175.0, side_u + 190.0,
                                 vc - 90.0, vc + 90.0, z, z + 12.0)
                    count("stalls")
                    if any(abs(vc - c) < 150.0 for c in self.vlines):
                        continue
                    if j == 0 and face == self.entry and abs(vc - self.pc) < 500.0:
                        continue
                    if self.car_mats is not None and self.rng.random() < occ * 0.8:
                        place_car(self.X(side_u), self.Y(vc), z, yaw, self.rng, self.car_mats)

    def arrow(self, uc, vc, z, dirv):
        """A painted arrow along +v (dirv 1) or -v: a shaft and a two-stroke head, strokes 0.5 cm apart in z."""
        apex = vc + dirv * 90.0
        v0, v1 = sorted((vc - dirv * 90.0, apex - dirv * 25.0))
        self.box("arrow", "line_white", uc - 7.5, uc + 7.5, v0, v1, z, z + 0.5)
        for side, zz in ((-1.0, z), (1.0, z + 0.5)):
            du, dv = side * math.sin(math.radians(40.0)), -dirv * math.cos(math.radians(40.0))
            cu, cv = uc + du * 45.0, apex + dv * 45.0
            B.obox("arrow", "line_white", self.X(cu), self.Y(cv), zz + 0.25, 90.0, 15.0, 0.5,
                   math.degrees(math.atan2(dv, du)))

    # ---------------------------------------------------------------- rooftop lounge-garden
    def sofa_east(self, cu, cv, zb):
        """A two-seat sofa facing +u (east): frame, seats, backs, pillows, arms, on the pad top zb."""
        for lu in (cu - 42.0, cu + 37.0):
            for lv in (cv - 118.0, cv + 118.0):
                self.box("sofa_leg", "dark", lu - 4.0, lu + 4.0, lv - 4.0, lv + 4.0, zb, zb + 18.0)
        self.box("sofa_base", "dark", cu - 50.0, cu + 45.0, cv - 130.0, cv + 130.0, zb + 18.0, zb + 38.0)
        self.box("sofa_back_frame", "dark", cu - 74.0, cu - 50.0, cv - 130.0, cv + 130.0, zb + 18.0, zb + 112.0)
        for s0, s1 in ((cv - 124.0, cv - 4.0), (cv + 4.0, cv + 124.0)):
            self.box("sofa_seat", "fabric_light", cu - 38.0, cu + 36.0, s0, s1, zb + 38.0, zb + 60.0)
            self.box("sofa_back", "fabric_light", cu - 50.0, cu - 28.0, s0, s1, zb + 60.0, zb + 92.0)
            self.box("sofa_back", "fabric_light", cu - 56.0, cu - 34.0, s0, s1, zb + 92.0, zb + 118.0)
            self.box("sofa_pillow", "fabric_dark", cu - 22.0, cu + 2.0, (s0 + s1) / 2.0 - 15.0,
                     (s0 + s1) / 2.0 + 15.0, zb + 60.0, zb + 92.0)
        for a0, a1 in ((cv - 130.0, cv - 116.0), (cv + 116.0, cv + 130.0)):
            self.box("sofa_arm", "fabric_dark", cu - 50.0, cu + 45.0, a0, a1, zb + 38.0, zb + 82.0)

    def chair_east(self, cu, cv, zb):
        """A lounge chair facing +u (east)."""
        for lu in (cu - 47.0, cu + 37.0):
            for lv in (cv - 30.0, cv + 30.0):
                self.box("lounge_chair_leg", "dark", lu - 4.0, lu + 4.0, lv - 4.0, lv + 4.0, zb, zb + 16.0)
        self.box("lounge_chair_base", "dark", cu - 55.0, cu + 45.0, cv - 38.0, cv + 38.0, zb + 16.0, zb + 34.0)
        self.box("lounge_chair_seat", "fabric_light", cu - 45.0, cu + 38.0, cv - 34.0, cv + 34.0, zb + 34.0, zb + 52.0)
        self.box("lounge_chair_back", "fabric_light", cu - 55.0, cu - 33.0, cv - 34.0, cv + 34.0, zb + 34.0, zb + 78.0)
        self.box("lounge_chair_back", "fabric_light", cu - 67.0, cu - 45.0, cv - 34.0, cv + 34.0, zb + 78.0, zb + 108.0)
        self.box("lounge_chair_pillow", "fabric_dark", cu - 45.0, cu - 30.0, cv - 20.0, cv + 20.0, zb + 52.0, zb + 95.0)
        for a0, a1 in ((cv - 38.0, cv - 30.0), (cv + 30.0, cv + 38.0)):
            self.box("lounge_chair_arm", "fabric_dark", cu - 55.0, cu + 45.0, a0, a1, zb + 34.0, zb + 68.0)

    def rooftop_lounge(self):
        zt = self.deck(T)
        zb = zt + 1.2                       # pad top: furniture stands on this
        u0, u1, v0, v1 = self.lounge
        self.box("roof_pad", "concrete_light", u0, u1, v0, v1, zt, zb)
        for ju in frange(u0 + 250.0, u1 - 1.0, 250.0):        # paver joints across the pad
            self.box("pad_joint", "groove", ju - 3.0, ju + 3.0, v0, v1, zb, zb + 0.6)
        # planters along the north edge: box, soil, three clipped hedge steps, trees in the gaps
        self.box("roof_planter", "concrete_light", u0 + 40.0, u1 - 40.0, v1 - 110.0, v1 - 30.0, zb, zb + 46.0)
        self.box("roof_soil", "soil", u0 + 50.0, u1 - 50.0, v1 - 100.0, v1 - 40.0, zb + 46.0, zb + 51.0)
        lw = u1 - u0
        for h0f, h1f in ((0.04, 0.34), (0.40, 0.70), (0.76, 0.96)):
            h0, h1 = u0 + lw * h0f, u0 + lw * h1f
            self.box("roof_hedge", "planting", h0, h1, v1 - 92.0, v1 - 48.0, zb + 51.0, zb + 79.0)
            self.box("roof_hedge", "planting", h0 + 6.0, h1 - 6.0, v1 - 86.0, v1 - 54.0, zb + 79.0, zb + 99.0)
            self.box("roof_hedge", "grass_blade", h0 + 12.0, h1 - 12.0, v1 - 80.0, v1 - 60.0, zb + 99.0, zb + 114.0)
        for ti, tf in enumerate((0.37, 0.73)):
            tu = u0 + lw * tf
            tv = v1 - 70.0
            B.cyl("roof_tree_trunk", "soil", self.X(tu), self.Y(tv), zb + 51.0, zb + 288.0, 8.0)
            for k in range(10):
                ang = math.radians(ti * 23.0 + k * 36.0)
                B.obox("roof_tree_leaf", "planting" if k % 2 else "grass_blade",
                       self.X(tu + 40.0 * math.cos(ang)), self.Y(tv + 40.0 * math.sin(ang)),
                       zb + 242.0 + (k % 3) * 18.0, 48.0, 20.0, 10.0, math.degrees(ang), (k % 3 - 1) * 18.0)
            B.obox("roof_tree_leaf", "grass_blade", self.X(tu), self.Y(tv), zb + 292.0, 56.0, 26.0, 10.0, ti * 31.0)
            count("roof_trees")
        # glass wind screen along the south (aisle) edge, entry gap in the westernmost bay
        scr = bays(u0, u1, 250.0)
        for b0, b1 in scr:
            self.box("roof_screen_post", "dark", b0 - 7.0, b0 + 7.0, v0, v0 + 14.0, zb, zb + 110.0)
        self.box("roof_screen_post", "dark", u1 - 14.0, u1, v0, v0 + 14.0, zb, zb + 110.0)
        for i, (b0, b1) in enumerate(scr):
            if i == 0:
                continue
            self.box("roof_screen_glass", "glass", b0 + 14.0, b1 - 14.0, v0 + 4.0, v0 + 10.0, zb + 18.0, zb + 102.0)
            self.box("roof_screen_rail", "brushed", b0, b1, v0, v0 + 14.0, zb + 102.0, zb + 110.0)
            self.box("roof_screen_kick", "dark", b0, b1, v0 + 2.0, v0 + 12.0, zb, zb + 18.0)
        # pergola over the west seating cluster
        pu0, pu1, pv0, pv1 = u0 + 80.0, u0 + 680.0, v0 + 120.0, min(v0 + 920.0, v1 - 260.0)
        if pu1 > u1 - 60.0:
            pu1 = u1 - 60.0
        for cu in (pu0 + 35.0, pu1 - 35.0):
            for cv in (pv0 + 35.0, pv1 - 35.0):
                self.box("pergola_post", "dark", cu - 6.0, cu + 6.0, cv - 6.0, cv + 6.0, zb, zb + 255.0)
        for cv in (pv0 + 35.0, pv1 - 35.0):
            self.box("pergola_beam", "dark", pu0, pu1, cv - 7.0, cv + 7.0, zb + 240.0, zb + 255.0)
        for cu in (pu0 + 35.0, pu1 - 35.0):
            self.box("pergola_beam", "dark", cu - 7.0, cu + 7.0, pv0, pv1, zb + 240.0, zb + 255.0)
        self.box("pergola_led", "led", pu0 + 60.0, pu1 - 60.0, pv0 + 28.0, pv0 + 35.0, zb + 233.0, zb + 240.0)
        for su in frange(pu0 + 30.0, pu1 - 20.0, 60.0):
            self.box("pergola_slat", "alu", su - 4.0, su + 4.0, pv0, pv1, zb + 255.0, zb + 262.0)
        sc_u, sc_v = pu0 + 300.0, (pv0 + pv1) / 2.0
        if sc_u + 260.0 < pu1:
            self.sofa_east(sc_u, sc_v, zb)
            self.box("coffee_table_top", "concrete_light", sc_u + 85.0, sc_u + 185.0, sc_v - 75.0, sc_v + 75.0,
                     zb + 44.0, zb + 50.0)
            self.box("coffee_table_base", "dark", sc_u + 115.0, sc_u + 155.0, sc_v - 45.0, sc_v + 45.0, zb, zb + 44.0)
            B.cyl("cup", "canvas", self.X(sc_u + 115.0), self.Y(sc_v - 30.0), zb + 50.0, zb + 58.0, 4.0)
            B.cyl("cup", "canvas", self.X(sc_u + 115.0), self.Y(sc_v + 25.0), zb + 50.0, zb + 58.0, 4.0)
            self.box("table_book", "sign_blue", sc_u + 135.0, sc_u + 159.0, sc_v - 10.0, sc_v + 14.0, zb + 50.0, zb + 53.0)
        # fire bowl mid-terrace, two chairs facing it from the west on wide lounges
        fu, fv = (u0 + u1) / 2.0 + 150.0, (v0 + v1) / 2.0
        B.cyl("fire_bowl", "dark", self.X(fu), self.Y(fv), zb, zb + 30.0, 58.0)
        B.cyl("fire_glow", "fire", self.X(fu), self.Y(fv), zb + 30.0, zb + 34.0, 44.0)
        for k in range(8):
            ang = math.radians(k * 45.0)
            B.obox("fire_stone", "concrete_light", self.X(fu + 70.0 * math.cos(ang)),
                   self.Y(fv + 70.0 * math.sin(ang)), zb + 6.0, 24.0, 14.0, 12.0, math.degrees(ang) + 90.0)
            if k < 3:
                B.obox("fire_log", "soil", self.X(fu), self.Y(fv), zb + 38.0, 52.0, 7.0, 7.0, k * 60.0)
        if fu - 320.0 > pu1 + 40.0:
            for cc in (fv - 190.0, fv + 190.0):
                self.chair_east(fu - 230.0, cc, zb)
        # bar along the west edge at the north end, stools on its east side (clear of the pergola)
        bv0, bv1 = max(v1 - 560.0, pv1 + 140.0), v1 - 140.0
        if bv1 - bv0 > 300.0 and u0 + 300.0 < u1:
            self.box("bar_base", "dark", u0 + 60.0, u0 + 160.0, bv0, bv1, zb, zb + 105.0)
            self.box("bar_top", "concrete_light", u0 + 45.0, u0 + 175.0, bv0 - 15.0, bv1 + 15.0, zb + 105.0, zb + 112.0)
            for cv in (bv0 + 30.0, bv1 - 30.0):
                self.box("bar_shelf_post", "dark", u0 + 20.0, u0 + 32.0, cv - 6.0, cv + 6.0, zb, zb + 195.0)
            self.box("bar_shelf", "brushed", u0 + 12.0, u0 + 42.0, bv0 + 20.0, bv1 - 20.0, zb + 165.0, zb + 171.0)
            self.box("bar_shelf_led", "led", u0 + 14.0, u0 + 40.0, bv0 + 25.0, bv1 - 25.0, zb + 158.0, zb + 165.0)
            nb = 0
            for bv in frange(bv0 + 50.0, bv1 - 45.0, 55.0):
                B.cyl("bar_bottle", "planting" if nb % 3 == 2 else "glass", self.X(u0 + 27.0), self.Y(bv),
                      zb + 171.0, zb + 199.0, 5.0)
                nb += 1
            for sv in (bv0 + 120.0, bv0 + 250.0, bv0 + 380.0):
                if sv > bv1 - 40.0:
                    continue
                B.cyl("bar_stool_base", "dark", self.X(u0 + 290.0), self.Y(sv), zb, zb + 8.0, 17.0)
                B.cyl("bar_stool_post", "brushed", self.X(u0 + 290.0), self.Y(sv), zb + 8.0, zb + 62.0, 3.5)
                B.cyl("bar_stool_seat", "fabric_dark", self.X(u0 + 290.0), self.Y(sv), zb + 62.0, zb + 71.0, 20.0)
                B.cyl("bar_glass", "glass", self.X(u0 + 110.0), self.Y(sv), zb + 112.0, zb + 124.0, 4.0)
        # parasol and two sun loungers at the north-east of the terrace
        pu, pv = u1 - 260.0, v0 + 300.0
        B.cyl("parasol_pole", "dark", self.X(pu), self.Y(pv), zb, zb + 205.0, 4.0)
        B.cyl("parasol_base", "dark", self.X(pu), self.Y(pv), zb, zb + 6.0, 26.0)
        B.cyl("parasol_canopy", "canvas", self.X(pu), self.Y(pv), zb + 205.0, zb + 212.0, 110.0)
        B.cyl("parasol_canopy", "canvas", self.X(pu), self.Y(pv), zb + 212.0, zb + 218.0, 70.0)
        B.cyl("parasol_finial", "dark", self.X(pu), self.Y(pv), zb + 218.0, zb + 232.0, 3.0)
        for cc in (pv - 160.0, pv + 160.0):
            if not (v0 + 60.0 < cc < v1 - 60.0):
                continue
            self.box("sun_lounger_frame", "dark", pu - 120.0, pu + 30.0, cc - 34.0, cc + 34.0, zb + 14.0, zb + 28.0)
            self.box("sun_lounger_pad", "fabric_light", pu - 110.0, pu + 22.0, cc - 30.0, cc + 30.0, zb + 28.0, zb + 40.0)
            self.box("sun_lounger_head", "fabric_light", pu - 110.0, pu - 70.0, cc - 30.0, cc + 30.0, zb + 40.0, zb + 62.0)
            for lu in (pu - 105.0, pu + 15.0):
                for lv in (cc - 28.0, cc + 28.0):
                    self.box("sun_lounger_leg", "dark", lu - 4.0, lu + 4.0, lv - 4.0, lv + 4.0, zb, zb + 14.0)
        for bv in (v0 + 140.0, (v0 + v1) / 2.0, v1 - 300.0):
            B.cyl("roof_bollard", "dark", self.X(u1 - 150.0), self.Y(bv), zb, zb + 45.0, 5.0)
            B.cyl("roof_bollard_lens", "led", self.X(u1 - 150.0), self.Y(bv), zb + 45.0, zb + 51.0, 7.0)
        point_light(f"{self.name}_roof_lounge_light", self.X((u0 + u1) / 2.0), self.Y((v0 + v1) / 2.0),
                    zt + 320.0, 400.0, 2000.0)
        count("roof_lounges")

    def build(self):
        W, D = self.W, self.D
        ld = min(2000.0, max(1250.0, D - 750.0))
        u1 = W - 180.0
        u0 = max(900.0, W * 0.32)
        if u1 - u0 < 1500.0:
            u0 = u1 - 1500.0
        v1 = D - 180.0
        self.lounge = (u0, u1, v1 - ld, v1)
        self.structure()
        self.ramps()
        self.edges()
        self.tower()
        for face in ("S", "E", "N", "W"):
            self.shop_face(face)
        self.entry_header()
        self.entry()
        self.lighting()
        self.parking()
        self.rooftop_lounge()
        self.pylon()
        count("shop_bays", self.n_shops)
        count("garages")
        log(f"{self.name}: podium garage {W / 100:.0f} x {D / 100:.0f} m at x {self.X(0):.0f}..{self.X(W):.0f}, "
            f"y {self.Y(0):.0f}..{self.Y(D):.0f}, floor z {self.floor0:.1f}, entry on the {self.entry} face, "
            f"{self.n_shops} shop bays wrapped on all four faces, rooftop lounge on the top deck")


# ------------------------------------------------------------------ finding podium spots
def find_podiums(clear):
    """First clear spot per candidate block (size, then anchor trials; entry side nearest block line
    first), up to MAX_GARAGES. Claims each built spot's footprint, driveway and pylon before returning."""
    made = []
    for name in PODIUM_BLOCKS:
        if len(made) >= MAX_GARAGES:
            log(f"{MAX_GARAGES} podium garages found: the rest of the candidates are left")
            break
        zone = CP.ZONE.get(name)
        if zone in ("growth", "landmark"):
            log(f"{name}: {zone} block: no garage here (job 317: blocks with room, serving downtown demand)")
            continue
        bx0, bx1, by0, by1 = CP.block(name)
        ix0, ix1, iy0, iy1 = bx0 + INSET, bx1 - INSET, by0 + INSET, by1 - INSET
        tried = ground_ok = 0
        found = None
        for W, D in PODIUM_SIZES:
            if found is not None or W > ix1 - ix0 or D > iy1 - iy0:
                continue
            anchors = [(ix0, iy1 - D), (ix1 - W, iy1 - D), (ix0, iy0), (ix1 - W, iy0),
                       (ix0, (iy0 + iy1 - D) / 2.0), (ix1 - W, (iy0 + iy1 - D) / 2.0),
                       ((ix0 + ix1 - W) / 2.0, iy1 - D), ((ix0 + ix1 - W) / 2.0, iy0),
                       ((ix0 + ix1 - W) / 2.0, (iy0 + iy1 - D) / 2.0)]
            for x0, y0 in anchors:
                tried += 1
                pts = [(x0 + 300.0, y0 + 300.0), (x0 + W - 300.0, y0 + 300.0),
                       (x0 + 300.0, y0 + D - 300.0), (x0 + W - 300.0, y0 + D - 300.0),
                       (x0 + W / 2.0, y0 + D / 2.0)]
                zs = [clear.ground(px, py, z_top=GROUND_TOP) for px, py in pts]
                if any(z is None for z in zs):
                    continue
                lo, hi = min(zs), max(zs)
                if hi - lo > GROUND_SPREAD:
                    continue
                ground_ok += 1
                floor0 = hi + 15.0
                claim_top = floor0 + T * DECK_H + 700.0
                er = (x0 - EXP, x0 + W + EXP, y0 - EXP, y0 + D + EXP)
                if not clear.is_clear(er[0], er[1], er[2], er[3], hi + 5.0, claim_top,
                                      margin=50.0, what=""):
                    continue
                gaps = [("S", y0 - by0), ("N", by1 - (y0 + D)), ("W", x0 - bx0), ("E", bx1 - (x0 + W))]
                if name.startswith("A-"):
                    gaps = [g for g in gaps if g[0] != "E"]          # never an entry off the Paseo
                gaps.sort(key=lambda t: t[1])
                chosen = None
                for face, dist in gaps:
                    flen = W if face in ("S", "N") else D
                    pc = min(max(0.38 * flen, 470.0), flen - 470.0)
                    dr = face_rect(x0, y0, W, D, face, pc - 380.0, pc + 380.0, 0.0, dist)
                    if not clear.is_clear(dr[0], dr[1], dr[2], dr[3], hi + 5.0, floor0 + 300.0,
                                          margin=50.0, what=""):
                        continue
                    pyl = None
                    for pa in (pc - 560.0, pc + 560.0):
                        px, py = face_pt(x0, y0, W, D, face, pa, dist - 350.0)
                        pgz = clear.ground(px, py, z_top=GROUND_TOP)
                        if pgz is None:
                            continue
                        pr = face_rect(x0, y0, W, D, face, pa - 30.0, pa + 30.0, dist - 420.0, dist - 280.0)
                        if clear.is_clear(pr[0], pr[1], pr[2], pr[3], pgz + 5.0, pgz + 420.0,
                                          margin=50.0, what=""):
                            pyl = (pa, dist - 350.0, pgz, pr)
                            break
                    chosen = (face, dist, pc, pyl, dr)
                    break
                if chosen is None:
                    continue
                face, dist, pc, pyl, dr = chosen
                clear.claim(er[0], er[1], er[2], er[3], hi + 5.0, claim_top)
                clear.claim(dr[0], dr[1], dr[2], dr[3], hi + 5.0, floor0 + 300.0)
                if pyl is not None:
                    clear.claim(pyl[3][0], pyl[3][1], pyl[3][2], pyl[3][3], pyl[2] + 5.0, pyl[2] + 420.0)
                found = {"block": name, "x0": x0, "y0": y0, "W": W, "D": D, "floor0": floor0,
                         "z_lo": lo, "entry": face, "pc": pc, "dist": dist,
                         "pylon": (pyl[0], pyl[1], pyl[2]) if pyl else None}
                log(f"{name}: podium spot {W / 100:.0f} x {D / 100:.0f} m at x {x0:.0f}..{x0 + W:.0f}, "
                    f"y {y0:.0f}..{y0 + D:.0f}, entry {face}, floor z {floor0:.1f} "
                    f"({tried} trials on this block)")
                break
        if found is None:
            log(f"{name}: no clear podium spot ({tried} trials, {ground_ok} with flat ground): skipped")
            count("skipped_podium_blocks")
        else:
            made.append(found)
    return made


# ------------------------------------------------------------------ underground entrances
class UgEntrance:
    """A ramp down from a cross street into its block: apron, cheek-walled ramp, lit portal and tunnel."""

    def __init__(self, spot, idx):
        self.idx = idx
        self.cx = spot["cx"]                       # centre along the street (world x)
        self.line = spot["line"]                   # block line y on the street side
        self.s = spot["s"]                         # +1 into the block is +y, -1 is -y
        self.gz_street = spot["gz_street"]
        self.gz_sw = spot["gz_sw"]
        self.gz_lot = spot["gz_lot"]
        # The driveway court sits 12 cm over the sidewalk top so the descending ramp stays visible above
        # the existing sidewalk and lot slabs (a ramp drawn below them is buried under their surfaces);
        # its floor at the portal is 90 cm under the court, and a flat asphalt strip at lot level carries
        # the drive through the tunnel mouth. Heights below are relative to the court top C.
        self.C = self.gz_sw + 12.0
        self.ramp_bot = self.C - 90.0
        self.pylon_ok = spot["pylon_ok"]
        self.car_ok = spot["car_ok"]

    def X(self, a):
        return self.cx + a

    def Y(self, b):
        return self.line + self.s * b

    def box(self, key, mk, a0, a1, b0, b1, z0, z1):
        B.slab(key, mk, self.X(a0), self.X(a1), self.Y(b0), self.Y(b1), z0, z1)

    def build(self, rng, car_mats):
        C, rb = self.C, self.ramp_bot
        strip_top = self.gz_lot + 1.2
        # flat asphalt strip at lot level from where the ramp surface reaches it, through the tunnel
        bx = min(1700.0, max(100.0, 1800.0 * (C - strip_top) / 90.0))
        self.box("ug_drive_strip", "asphalt", -360.0, 360.0, bx, 2600.0, self.gz_lot - 10.0, strip_top)
        # court over the sidewalk and gutter, with a short pitched approach up from the street
        self.box("ug_court", "asphalt", -380.0, 380.0, -500.0, 0.0, self.gz_sw - 30.0, C)
        self.box("ug_edge_line", "line_white", -360.0, -345.0, -500.0, 0.0, C, C + 0.6)
        self.box("ug_edge_line", "line_white", 345.0, 360.0, -500.0, 0.0, C, C + 0.6)
        yaw = 90.0 if self.s > 0 else -90.0
        rise = C - (self.gz_street + 0.6)
        B.obox("ug_approach", "asphalt", self.X(0.0), self.Y(-650.0),
               (self.gz_street + 0.6 + C) / 2.0 - 15.0, math.hypot(300.0, rise), 720.0, 30.0, yaw,
               math.degrees(math.atan2(rise, 300.0)))
        # the ramp: from the court at b=0 down 90 cm to the portal floor at b=1800, between granite cheeks
        pitch = math.degrees(math.atan2(-90.0, 1800.0))
        ln = math.hypot(1800.0, 90.0)
        zmid = C - 45.0
        B.obox("ug_ramp", "asphalt", self.X(0.0), self.Y(900.0), zmid - 20.0, ln, 720.0, 40.0, yaw, pitch)
        for aa in (-375.0, 375.0):
            B.obox("ug_cheek", "granite", self.X(aa), self.Y(900.0), zmid + 10.0, ln, 30.0, 200.0, yaw, pitch)
            self.box("ug_cheek_post", "granite", aa - 45.0, aa + 45.0, -60.0, 0.0,
                     self.gz_sw - 10.0, C + 115.0)
            B.obox("ug_ramp_edge_line", "line_white", self.X(aa - 45.0 if aa < 0 else aa + 45.0), self.Y(900.0),
                   zmid + 0.5, ln - 100.0, 10.0, 1.0, yaw, pitch)
        # headwall: piers and a lintel round a real opening, blue sign on the lintel, P on the west pier
        self.box("ug_pier", "concrete", -550.0, -330.0, 1780.0, 1820.0, rb - 40.0, C + 340.0)
        self.box("ug_pier", "concrete", 330.0, 550.0, 1780.0, 1820.0, rb - 40.0, C + 340.0)
        self.box("ug_lintel", "dark", -550.0, 550.0, 1780.0, 1820.0, C + 170.0, C + 340.0)
        self.box("ug_sign_face", "sign_blue", -500.0, 500.0, 1770.0, 1780.0, C + 190.0, C + 320.0)
        tyaw = -90.0 if self.s > 0 else 90.0
        text(f"ug{self.idx}_parking", "PARKING", self.X(40.0), self.Y(1768.0), C + 255.0, tyaw, 48.0)
        text(f"ug{self.idx}_p_pier", "P", self.X(-440.0), self.Y(1768.0), C + 120.0, tyaw, 90.0)
        self.box("ug_mouth_led", "led", -330.0, 330.0, 1760.0, 1780.0, C + 164.0, C + 170.0)
        # the short lit tunnel behind the mouth (its floor is the drive strip at lot level)
        self.box("ug_tunnel_wall", "concrete", -350.0, -330.0, 1820.0, 2600.0, self.gz_lot - 10.0, C + 170.0)
        self.box("ug_tunnel_wall", "concrete", 330.0, 350.0, 1820.0, 2600.0, self.gz_lot - 10.0, C + 170.0)
        self.box("ug_tunnel_ceil", "concrete", -350.0, 350.0, 1820.0, 2600.0, C + 170.0, C + 195.0)
        self.box("ug_tunnel_led", "led", -300.0, -285.0, 1900.0, 2500.0, C + 164.0, C + 170.0)
        self.box("ug_tunnel_led", "led", 285.0, 300.0, 1900.0, 2500.0, C + 164.0, C + 170.0)
        self.box("ug_tunnel_glow", "screen", -300.0, 300.0, 2580.0, 2600.0, strip_top, C + 160.0)
        # canopy over the mouth and tunnel, on the headwall and two street-side posts, planted on top
        self.box("ug_canopy", "dark", -620.0, 620.0, 1500.0, 2650.0, C + 340.0, C + 362.0)
        self.box("ug_canopy_led", "led", -560.0, 560.0, 1510.0, 1525.0, C + 334.0, C + 340.0)
        for pa in (-600.0, 450.0):
            self.box("ug_canopy_planter", "concrete_light", pa, pa + 150.0, 1580.0, 2570.0, C + 362.0, C + 392.0)
            self.box("ug_canopy_soil", "soil", pa + 10.0, pa + 140.0, 1590.0, 2560.0, C + 392.0, C + 397.0)
            self.box("ug_canopy_hedge", "planting", pa + 18.0, pa + 132.0, 1600.0, 2550.0, C + 397.0, C + 408.0)
        for aa in (-575.0, 545.0):
            self.box("ug_canopy_post", "dark", aa, aa + 30.0, 1485.0, 1515.0, self.gz_lot - 20.0, C + 340.0)
        # barrier cabinet and banded arm across the ramp, ticket machine beside it
        surf550 = C - 550.0 * 90.0 / 1800.0
        self.box("ug_barrier_cabinet", "dark", -485.0, -445.0, 520.0, 580.0, self.gz_lot - 10.0, self.gz_lot + 110.0)
        for n in range(12):
            a0 = -445.0 + 65.0 * n
            self.box("ug_barrier_arm", "arm_white" if n % 2 == 0 else "arm_red", a0, a0 + 65.0, 545.0, 555.0,
                     surf550 + 95.0, surf550 + 105.0)
        self.box("ug_ticket", "dark", -500.0, -460.0, 700.0, 740.0, self.gz_lot - 10.0, self.gz_lot + 125.0)
        self.box("ug_ticket_screen", "screen", -460.0, -459.0, 708.0, 732.0, self.gz_lot + 85.0, self.gz_lot + 110.0)
        for aa in (-460.0, 460.0):
            B.cyl("ug_bollard", "dark", self.X(aa), self.Y(-650.0), self.gz_street, self.gz_street + 93.0, 9.0)
            B.cyl("ug_bollard_cap", "galv", self.X(aa), self.Y(-650.0), self.gz_street + 93.0, self.gz_street + 101.0, 9.0)
        if self.pylon_ok:
            self._pylon()
        point_light(f"ug{self.idx}_tunnel_light", self.X(0.0), self.Y(2200.0), C + 120.0, 350.0, 1300.0)
        point_light(f"ug{self.idx}_portal_light", self.X(0.0), self.Y(1400.0), C + 300.0, 250.0, 1100.0)
        if self.car_ok and car_mats is not None:
            cyaw = 90.0 if self.s > 0 else -90.0
            place_car(self.X(0.0), self.Y(-1050.0), self.gz_street, cyaw, rng, car_mats)
        count("ug_entrances")
        log(f"ug{self.idx}: underground entrance at x {self.cx:.0f}, block line y {self.line:.0f}, "
            f"into the block {'north' if self.s > 0 else 'south'} (court z {C:.0f}, portal floor z {rb:.0f})")

    def _pylon(self):
        gz = self.gz_sw
        self.box("ug_pylon_plinth", "concrete_light", -700.0, -660.0, -340.0, -260.0, gz - 10.0, gz + 8.0)
        self.box("ug_pylon_body", "alu", -688.0, -672.0, -315.0, -285.0, gz + 8.0, gz + 260.0)
        self.box("ug_pylon_box", "dark", -695.0, -665.0, -360.0, -240.0, gz + 260.0, gz + 410.0)
        for sgn, yaw in ((-1.0, 180.0), (1.0, 0.0)):
            fa = -680.0 + sgn * 15.0
            self.box("ug_pylon_face", "sign_blue", fa - 1.0, fa + 1.0, -355.0, -245.0, gz + 266.0, gz + 404.0)
            tag = "w" if sgn < 0 else "e"
            text(f"ug{self.idx}_pylon_p_{tag}", "P", self.X(fa + sgn * 1.6), self.Y(-300.0), gz + 352.0, yaw, 100.0)
            text(f"ug{self.idx}_pylon_parking_{tag}", "PARKING", self.X(fa + sgn * 1.6), self.Y(-300.0),
                 gz + 287.0, yaw, 20.0)
        point_light(f"ug{self.idx}_pylon_light", self.X(-680.0), self.Y(-390.0), gz + 330.0, 200.0, 600.0)
        count("ug_pylons")


def find_ug_entrances(clear):
    """Mid-block spots on downtown cross streets, stepping along each frontage until one is clear."""
    streets = [r for r in CP.CROSS_STREETS if (r[2], r[3]) != (-1500.0, 1500.0)]
    streets.sort(key=lambda r: (UG_STREET_ORDER.index((r[2], r[3])) if (r[2], r[3]) in UG_STREET_ORDER
                                else len(UG_STREET_ORDER)))
    found = []
    tried = 0
    for sx0, sx1, sy0, sy1 in streets:
        if len(found) >= MAX_UG:
            break
        # blocks south of the street (ramp runs south, s=-1) then blocks north of it (s=+1)
        sides = []
        for name in CP.blocks():
            bx0, bx1, by0, by1 = CP.block(name)
            if by1 == sy0:
                sides.append((name, bx0, bx1, by1, -1.0))
            elif by0 == sy1:
                sides.append((name, bx0, bx1, by0, 1.0))
        sides.sort(key=lambda t: (0 if t[0][0] in "BC" else 1, t[0]))   # core columns first
        for name, bx0, bx1, line, s in sides:
            if len(found) >= MAX_UG:
                break
            centre = (bx0 + bx1) / 2.0
            for off in (0.0, -1400.0, 1400.0, -2200.0, 2200.0):
                if len(found) >= MAX_UG:
                    break
                cx = centre + off
                tried += 1
                g_lot = clear.ground(cx, line + s * 1800.0, z_top=GROUND_TOP)
                g_lot2 = clear.ground(cx, line + s * 2500.0, z_top=GROUND_TOP)
                g_sw = clear.ground(cx, line - s * 250.0, z_top=GROUND_TOP)
                g_st = clear.ground(cx, line - s * 900.0, z_top=GROUND_TOP)
                if g_lot is None or g_lot2 is None or g_sw is None or g_st is None:
                    continue
                if abs(g_lot2 - g_lot) > 40.0:
                    continue          # the lot must be level where the tunnel mouth and drive strip sit
                y_lo, y_hi = sorted((line - s * 900.0, line + s * 2700.0))
                z_lo = min(g_lot, g_sw, g_st) - 260.0
                z_hi = g_sw + 420.0
                if not clear.is_clear(cx - 720.0, cx + 720.0, y_lo, y_hi, z_lo, z_hi, margin=50.0, what=""):
                    continue
                # optional pieces, each checked on its own spot before the claim
                pylon_ok = clear.is_clear(cx - 710.0, cx - 650.0, *sorted((line - s * 360.0, line - s * 240.0)),
                                          g_sw + 5.0, g_sw + 420.0, margin=50.0, what="")
                car_rect = (cx - 170.0, cx + 170.0, *sorted((line - s * 1400.0, line - s * 700.0)))
                car_ok = clear.is_clear(car_rect[0], car_rect[1], car_rect[2], car_rect[3],
                                        g_st + 5.0, g_st + 220.0, margin=50.0, what="")
                clear.claim(cx - 720.0, cx + 720.0, y_lo, y_hi, z_lo, z_hi)
                if pylon_ok:
                    clear.claim(cx - 710.0, cx - 650.0, *sorted((line - s * 360.0, line - s * 240.0)),
                                g_sw + 5.0, g_sw + 420.0)
                if car_ok:
                    clear.claim(car_rect[0], car_rect[1], car_rect[2], car_rect[3], g_st + 5.0, g_st + 220.0)
                found.append({"cx": cx, "line": line, "s": s, "gz_street": g_st, "gz_sw": g_sw,
                              "gz_lot": g_lot, "pylon_ok": pylon_ok, "car_ok": car_ok, "block": name})
                log(f"ug{len(found)}: spot on street y {sy0:.0f}..{sy1:.0f} at x {cx:.0f} "
                    f"(block {name}, {'pylon yes' if pylon_ok else 'no pylon spot'}, "
                    f"{'approach car yes' if car_ok else 'no approach car'})")
                break
    log(f"underground entrances: {len(found)} built from {tried} trials")
    return found


# ------------------------------------------------------------------ valet lay-bys
class Valet:
    """A canopy pavilion on a sidewalk, a painted lay-by in the parking lane, and a car in it."""

    def __init__(self, spot, idx):
        self.idx = idx
        self.axis = spot["axis"]                   # street runs along x ("x") or along y ("y")
        self.centre = spot["centre"]               # street centreline coordinate across the street
        self.side = spot["side"]                   # +1: block is at +across from the centreline
        self.along0 = spot["along0"]               # centre along the street
        self.gz_road = spot["gz_road"]
        self.gz_sw = spot["gz_sw"]

    def pt(self, a, d):
        if self.axis == "x":
            return (self.along0 + a, self.centre + self.side * d)
        return (self.centre + self.side * d, self.along0 + a)

    def rect(self, a0, a1, d0, d1):
        p0 = self.pt(a0, d0)
        p1 = self.pt(a1, d1)
        return (min(p0[0], p1[0]), max(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[1], p1[1]))

    def vbox(self, key, mk, a0, a1, d0, d1, z0, z1):
        r = self.rect(a0, a1, d0, d1)
        B.slab(key, mk, r[0], r[1], r[2], r[3], z0, z1)

    def build(self, rng, car_mats):
        gz, road = self.gz_sw, self.gz_road
        for pa in (-680.0, 680.0):
            for pd_ in (1020.0, 1480.0):
                self.vbox("valet_post", "dark", pa - 6.0, pa + 6.0, pd_ - 6.0, pd_ + 6.0, gz - 10.0, gz + 330.0)
        self.vbox("valet_canopy", "dark", -750.0, 750.0, 950.0, 1550.0, gz + 330.0, gz + 352.0)
        self.vbox("valet_fascia", "dark", -750.0, 750.0, 940.0, 950.0, gz + 315.0, gz + 352.0)
        self.vbox("valet_led", "led", -700.0, 700.0, 960.0, 975.0, gz + 322.0, gz + 330.0)
        if self.axis == "x":
            tyaw = -90.0 if self.side > 0 else 90.0
            cyaw = 0.0 if self.side > 0 else 180.0
        else:
            tyaw = 180.0 if self.side > 0 else 0.0
            cyaw = 90.0 if self.side > 0 else -90.0
        px, py = self.pt(0.0, 936.0)
        text(f"valet{self.idx}_sign", "VALET", px, py, gz + 333.0, tyaw, 40.0)
        px, py = self.pt(0.0, 1250.0)
        point_light(f"valet{self.idx}_light", px, py, gz + 280.0, 250.0, 1100.0)
        # lay-by paint in the parking lane (car centre 875 from the street axis, as street_traffic.py)
        self.vbox("valet_line", "line_white", -370.0, -360.0, 780.0, 980.0, road, road + 0.6)
        self.vbox("valet_line", "line_white", 360.0, 370.0, 780.0, 980.0, road, road + 0.6)
        self.vbox("valet_line", "line_white", -370.0, 370.0, 970.0, 980.0, road, road + 0.6)
        # stanchions with a rope rail on the block side of the canopy, planters at its ends
        for sa in (-450.0, 0.0, 450.0):
            sx_, sy_ = self.pt(sa, 1400.0)
            B.cyl("valet_stanchion", "dark", sx_, sy_, gz, gz + 90.0, 3.0)
            B.cyl("valet_stanchion_cap", "galv", sx_, sy_, gz + 90.0, gz + 96.0, 5.0)
        self.vbox("valet_rope", "dark", -450.0, 0.0, 1397.0, 1403.0, gz + 82.0, gz + 88.0)
        self.vbox("valet_rope", "dark", 0.0, 450.0, 1397.0, 1403.0, gz + 82.0, gz + 88.0)
        for pa in (-780.0, 690.0):
            self.vbox("valet_planter", "concrete_light", pa, pa + 90.0, 1380.0, 1480.0, gz - 5.0, gz + 45.0)
            self.vbox("valet_soil", "soil", pa + 8.0, pa + 82.0, 1388.0, 1472.0, gz + 45.0, gz + 50.0)
            self.vbox("valet_hedge", "planting", pa + 14.0, pa + 76.0, 1396.0, 1464.0, gz + 50.0, gz + 80.0)
        for ba in (-720.0, 720.0):            # kerb-corner bollards stand in the gutter, on the road level
            bx_, by_ = self.pt(ba, 990.0)
            B.cyl("valet_bollard", "dark", bx_, by_, road - 5.0, road + 80.0, 9.0)
            B.cyl("valet_bollard_cap", "galv", bx_, by_, road + 80.0, road + 88.0, 9.0)
        cx_, cy_ = self.pt(0.0, 875.0)
        placed_car = place_car(cx_, cy_, road, cyaw, rng, car_mats)
        count("valets")
        log(f"valet{self.idx}: lay-by on the {'x' if self.axis == 'x' else 'y'} street at along {self.along0:.0f}, "
            f"side {self.side:+.0f} ({'car yes' if placed_car else 'no car assets'})")
        return placed_car


def find_valets(clear):
    """Mid-block frontage spots on the candidate blocks' streets (never the Paseo side of column A)."""
    found = []
    tried = 0
    for name in PODIUM_BLOCKS:
        if len(found) >= MAX_VALETS:
            break
        bx0, bx1, by0, by1 = CP.block(name)
        cxm, cym = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
        # (axis, street centreline, side to the block, along-centre, along range endpoints)
        sides = [
            ("x", by0 - 1500.0, 1.0, cxm, (bx0, bx1)),          # south cross street
            ("y", bx1 + 1500.0, -1.0, cym, (by0, by1)),         # east avenue
            ("x", by1 + 1500.0, -1.0, cxm, (bx0, bx1)),         # north cross street
            ("y", bx0 - 1500.0, 1.0, cym, (by0, by1)),          # west avenue
        ]
        if name.startswith("A-"):
            sides = [s for s in sides if not (s[0] == "y" and s[2] < 0)]   # east side is the Paseo promenade
        for axis, centre, side, along_mid, (a_lo, a_hi) in sides:
            if len(found) >= MAX_VALETS:
                break
            for off in (0.0, -1500.0, 1500.0, -2400.0, 2400.0):
                if len(found) >= MAX_VALETS:
                    break
                along0 = along_mid + off
                tried += 1

                def pt(a, d, axis=axis, centre=centre, side=side, along0=along0):
                    if axis == "x":
                        return (along0 + a, centre + side * d)
                    return (centre + side * d, along0 + a)

                rp = pt(0.0, 875.0)
                sp = pt(0.0, 1250.0)
                g_road = clear.ground(rp[0], rp[1], z_top=GROUND_TOP)
                g_sw = clear.ground(sp[0], sp[1], z_top=GROUND_TOP)
                if g_road is None or g_sw is None:
                    continue
                r0 = pt(-800.0, 780.0)
                r1 = pt(800.0, 1580.0)
                rect = (min(r0[0], r1[0]), max(r0[0], r1[0]), min(r0[1], r1[1]), max(r0[1], r1[1]))
                if not clear.is_clear(rect[0], rect[1], rect[2], rect[3], min(g_road, g_sw) + 5.0,
                                      g_sw + 420.0, margin=50.0, what=""):
                    continue
                clear.claim(rect[0], rect[1], rect[2], rect[3], min(g_road, g_sw) + 5.0, g_sw + 420.0)
                found.append({"axis": axis, "centre": centre, "side": side, "along0": along0,
                              "gz_road": g_road, "gz_sw": g_sw, "block": name})
                log(f"valet{len(found)}: spot on block {name}'s "
                    f"{'south' if axis == 'x' and side > 0 else 'east' if axis == 'y' and side < 0 else 'north' if axis == 'x' else 'west'} "
                    f"frontage at along {along0:.0f}")
                break
    log(f"valet lay-bys: {len(found)} built from {tried} trials")
    return found


# ------------------------------------------------------------------ main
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
    # podium garages first (biggest claims), then underground entrances, then valet lay-bys
    spots = find_podiums(clear)
    for spot in spots:
        rng = random.Random(SEED + CP.seed(spot["block"]))
        Podium(spot, rng, car_mats).build()
    rng_ug = random.Random(SEED + 71)
    for i, spot in enumerate(find_ug_entrances(clear), 1):
        UgEntrance(spot, i).build(rng_ug, car_mats)
    rng_valet = random.Random(SEED + 97)
    for i, spot in enumerate(find_valets(clear), 1):
        Valet(spot, i).build(rng_valet, car_mats)
    B.flush()
    spawn_texts()
    count("lights", LIGHTS[0])
    log(f"done: {placed.get('garages', 0)} podium garages, {placed.get('ug_entrances', 0)} underground "
        f"entrances, {placed.get('valets', 0)} valet lay-bys; counts: {dict(sorted(placed.items()))}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}")
    log(traceback.format_exc())
finally:
    with open(LOG_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
