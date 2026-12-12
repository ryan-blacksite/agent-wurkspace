"""tram_line: the elevated tram loop, its eight stations and four trains (job 60 of the office swarm).

SWARM.md job 60, Ryan's words:
"The tram is elevated. You go up to a station and it runs throughout the city above the streets ... you see the city
as you go. The ride itself is part of the fun."

What it builds (label prefix tramx_, folder City/Tram; additions only, nothing else is touched):
- The loop (district_plan.TRAM_LOOP): one closed guideway with two tracks and the rail top at TRAM_RAIL_Z (9 m up).
  A pale concrete box deck 9 m wide (TRAM_GAUGE_W) with a white precast edge beam and drip on both sides, glass
  parapets with steel caps standing in it, and a warm LED line under each wing. Direct-fixation track: a concrete
  plinth under each rail and a real rail section (foot, web, head) on it. Curves of 75 m radius at the four corners.
  Built from 5 m pieces. Overhead line all the way round: a contact wire 4.2 m over each track, a messenger wire with
  droppers, and a slim centre mast with a cross arm and registration rods over every column (in the stations the
  canopy ribs carry the messenger). Single columns every TRAM_COLUMN_EVERY (30 m), each with a plinth collar and a
  cap under the deck. Every spot is checked with city_clear before it is placed; a column that is in the way shifts
  along the line (never into a lane), and a deck piece that is in the way is skipped and logged. Trees and shrubs
  under the line are not "in the way": city_clear (clear_vegetation=True) removes the ones inside a piece's box and
  logs them.
- Eight stations (TRAM_STATIONS, 60 m long): side platforms either side of the two tracks (one per track: a centre
  island won't fit between tracks 4.5 m apart without widening the deck), level with the cars' floor, with a white
  coping 7 cm off the cars and a yellow tactile strip. A long glass canopy on steel ribs and posts, warm downlights,
  two stair-and-lift cores to the street on each side of the road (the River Walk station keeps its west side only,
  because its east side is RW_SITE): solid steps with steel nosings, glass balustrades and handrails, and a glass lift
  shaft with a steel frame and doors that runs up past the platform. Benches with backs, a framed route map board with
  all eight stations, and the station name in lit letters: on panels hung over both platforms, and on the canopy's
  ends and sides when the space over it is clear.
- Four stations carry a three-car train on each track (both directions): white bodies with a dark band, flush lit
  windows and mullions, double doors, gangways, roof pods, rounded noses with a dark windscreen and lamps, and a half
  pantograph up to the wire. They don't move yet.

Units cm, z up. Street z is G (-3800). The rail top is TRAM_RAIL_Z (G + 900). Each station's frame: s runs along the
loop's travel direction, u is to the left of it, z is up.

Run in the live editor (PC session only, after Bridget's batch):
    py "Scripts/tram_line.py"
Log: tram_line.txt next to this script.
"""
import bisect
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "tramx_"
FOLDER = "City/Tram"
ASSETS = "/Game/City/Tram"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

G = CP.G
RAIL_TOP = DP.TRAM_RAIL_Z               # G + 900: top of rail, 9 m up
DECK_TOP = RAIL_TOP - 30.0              # the deck; the rails stand 30 cm on it
DECK_BOT = G + 750.0                    # underside of the deck, 7.5 m up
GAUGE = DP.TRAM_GAUGE_W                 # 900: deck width for two tracks
HW = GAUGE / 2.0                        # 450
TRACK_U = 225.0                         # track centre lines, either side of the loop line
RAIL_U = 72.0                           # rails 144 cm apart on each track (standard gauge)
PARAPET_TOP = DECK_TOP + 110.0          # glass parapet top
PLINTH_H = 16.0                         # direct-fixation track: a concrete plinth under each rail, the rail on it
FASCIA_UP = 10.0                        # white precast edge beam: 10 cm upstand over the deck, 2 cm drip under it
CW_Z = RAIL_TOP + 420.0                 # overhead contact wire (underside), 4.2 m over the rail
MW_Z = RAIL_TOP + 470.0                 # catenary messenger wire, under the station canopy ribs
ARM_Z = RAIL_TOP + 530.0                # mast cross arm (underside)
MAST_TOP = RAIL_TOP + 560.0
MAST_R = 10.0                           # 20 cm round steel mast between the tracks (u = 0)
COL_EVERY = DP.TRAM_COLUMN_EVERY        # 3000: a column every 30 m
COL_R = 60.0                            # 1.2 m column
CAP_BOT = G + 680.0                     # underside of a column cap
CAP_TOP = DECK_BOT + 5.0                # the cap runs 5 cm into the deck
STEP = 500.0                            # deck pieces are at most 5 m long
CORNER_R = 7500.0                       # corner radius: 75 m (the brief wants at least 60 m)
STATION_HALF = DP.TRAM_STATION_LEN / 2.0   # 3000
STATION_COLS = (-STATION_HALF, 0.0, STATION_HALF)   # station columns, along the track from the station centre
STATION_EXCL = 4500.0                   # no regular column within 45 m of a station that is built

PLAT_IN = HW                            # platform inner edge, beside the track
PLAT_OUT = 1000.0                       # platform outer edge; walkways and cores sit outside it
PLAT_BOT = DECK_TOP - 10.0              # 860
PLAT_TOP = DECK_TOP + 40.0              # 910: platform surface, level with the cars' floor (BODY_Z0): step-free
SC_BOT = G + 735.0                      # station cross beam underside (on the station column)
BAL_H = 110.0                           # glass balustrade on the platform's outer edge

STAIR_S0, STAIR_S1 = -2600.0, -1000.0  # stair flight: from the street (s0) up to the platform (s1)
LAND_S0, LAND_S1 = -1000.0, -600.0     # stair landing, level with the platform, beside it
LIFT_S0, LIFT_S1 = 1000.0, 1500.0      # lift shaft and its landing
STAIR_W = 400.0                        # stair width across the track
LIFT_W = 300.0                         # lift shaft width across the track
SKIP_SIDE = {"River Walk": 1}          # the east side of the River Walk station is RW_SITE (jobs 54-59)

CANOPY_BOT = G + 1400.0
CANOPY_TOP = CANOPY_BOT + 20.0
POST_U = PLAT_OUT - 50.0               # canopy posts stand on the platform's outer edge
POST_S = (-2985.0, 0.0, 2985.0)
BAL_SEGS = ((-STATION_HALF, STAIR_S1), (LAND_S1, LIFT_S0), (LIFT_S1, STATION_HALF))
BENCH_S = (-2100.0, 2100.0)
BENCH_U = PLAT_OUT - 120.0
POST_S2 = (-1800.0, -500.0, 500.0, 1800.0)   # canopy posts between the ends and the middle (clear of the openings)
RIB_S = (-2989.0, -2500.0, -2000.0, -1500.0, -1000.0, -500.0, 0.0, 500.0, 1000.0, 1500.0, 2000.0, 2500.0, 2989.0)
RIB_D = 15.0                           # steel ribs under the canopy glass (their underside clears the messenger wire)
HANGER_S = (-2500.0, -1500.0, -500.0, 500.0, 1500.0, 2500.0)   # messenger hangers from the ribs, in the stations
SIGN_S = (-2000.0, 2000.0)             # ribs that carry the platform name signs (no downlight on them)
EDGE_U = TRACK_U + 140.0 + 7.0          # 372: platform coping front, 7 cm off the cars' side (CAR_HALF_W 140)

BOARD_S = -2500.0                      # route map board, on the +u platform
BOARD_U = (640.0, 860.0)               # 220 cm wide
BOARD_Z = (PLAT_TOP, PLAT_TOP + 330.0)
MAP_UC, MAP_ZC = 750.0, PLAT_TOP + 165.0   # map centre on the board (u, world z)
MAP_W, MAP_H = 200.0, 300.0            # map box (kept in proportion)

TRAIN_STATIONS = ("Tower Plaza", "Marina", "River Walk", "The Strip")
CAR_L = 1900.0
CAR_GAP = 40.0
CAR_S = (-(CAR_L + CAR_GAP), 0.0, CAR_L + CAR_GAP)     # car centres, along the track
CAR_HALF_W = 140.0
NOSE_S = 800.0                          # an end car's body stops this far out from its centre; the nose goes on it
BODY_Z0 = RAIL_TOP + 10.0
BODY_Z1 = BODY_Z0 + 300.0
DOOR_S = (-450.0, 450.0)               # two double doors per side on each car

MATS = {}
CNT = {}
L = []


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def dist(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def unit(v):
    n = math.hypot(v[0], v[1])
    return (v[0] / n, v[1] / n)


# ------------------------------------------------------------------ instancing
_sds = [None]


def xform(x, y, z, yaw, pitch, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def ism_actor(label, sm, mat, transforms):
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
    comp.set_material(0, mat)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


# Which material each part uses (keys of MAT_SPEC).
KEY_MAT = {
    "deck": "concrete", "rail": "steel", "parapet": "glass", "parapet_cap": "steel",
    "plinth": "concrete", "fascia": "white", "deck_led": "led",
    "mast": "steel", "mast_base": "steel", "arm": "steel", "wire": "dark", "dropper": "steel",
    "column": "concrete", "col_base": "concrete", "cap": "concrete", "st_cap": "concrete", "plat": "concrete",
    "coping": "white", "tactile": "tactile",
    "bal": "glass", "post": "steel", "canopy": "glass", "rib": "steel", "downlight": "lit", "hanger": "steel",
    "sign": "dark", "stair": "concrete", "tread": "concrete", "nosing": "steel", "stair_glass": "glass",
    "handrail": "steel", "landing": "concrete",
    "lift": "glass", "lift_frame": "steel", "lift_door": "steel", "lift_roof": "dark",
    "bench": "dark", "bench_seat": "bench", "bench_back": "steel",
    "board": "board", "board_frame": "steel", "map_line": "mapline", "map_dot": "mapline", "map_now": "lit",
    "car": "white", "car_cap": "white", "car_pod": "white", "car_win": "lit", "car_roof": "dark",
    "car_skirt": "dark", "car_band": "dark", "car_door": "dark", "car_mull": "dark", "car_gang": "dark",
    "car_screen": "glass", "car_lamp": "lit", "panto": "dark", "panto_head": "steel",
}


class Batch:
    """Queues instances by part; each part becomes one ISM actor carrying every instance across the loop."""

    def __init__(self):
        self.q = {}

    def _add(self, key, mesh, t):
        self.q.setdefault((key, mesh), []).append(t)

    def box(self, key, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0):
        self._add(key, CUBE, xform(x, y, z, yaw, pitch, abs(sx) / 100.0, abs(sy) / 100.0, abs(sz) / 100.0))

    def cyl(self, key, x, y, z0, z1, r):
        h = abs(z1 - z0)
        if h < 1.0:
            return
        self._add(key, CYL, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, key, x, y, z, rx, ry, rz, yaw=0.0):
        self._add(key, SPHERE, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def flush(self):
        n = 0
        for (key, mesh), ts in self.q.items():
            ism_actor(key, mesh, MATS[KEY_MAT[key]], ts)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        self.q = {}


def text_at(label, text, x, y, z, yaw, size, color):
    """A lit TextRender name (its own actor)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", color)
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Text")
    count("text")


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


# key: (asset name, base colour, roughness, metallic, emissive, existing asset to reuse or None)
MAT_SPEC = {
    "concrete": ("M_Tram_Concrete", (0.72, 0.72, 0.71), 0.80, 0.0, None, None),
    "white": ("M_Tram_White", (0.90, 0.90, 0.89), 0.45, 0.0, None, None),
    "dark": ("M_Tram_Dark", (0.045, 0.047, 0.050), 0.42, 0.85, None, None),
    "bench": ("M_Tram_Bench", (0.34, 0.35, 0.36), 0.55, 0.0, None, None),
    "board": ("M_Tram_Board", (0.92, 0.92, 0.91), 0.50, 0.0, None, None),
    "mapline": ("M_Tram_MapLine", (0.12, 0.13, 0.15), 0.60, 0.0, None, None),
    "lit": ("M_Tram_Lit", (1.0, 0.95, 0.86), 0.40, 0.0, 2.2, None),
    "led": ("M_Tram_LED", (1.0, 0.93, 0.80), 0.40, 0.0, 1.4, None),
    "tactile": ("M_Tram_Tactile", (0.88, 0.70, 0.04), 0.65, 0.0, None, None),
    "glass": ("M_Tram_Glass", (0.05, 0.09, 0.10), 0.08, 0.40, None, "/Game/Materials/M_Glass"),
    "steel": ("M_Tram_Steel", (0.56, 0.57, 0.59), 0.32, 1.0, None, "/Game/Materials/M_Steel"),
}


def build_materials():
    out = {}
    for key, (name, rgb, rough, metal, emit, reuse) in MAT_SPEC.items():
        if reuse and unreal.EditorAssetLibrary.does_asset_exist(reuse):
            out[key] = unreal.load_asset(reuse)
            log(f"  material {key}: reusing {reuse}")
        else:
            out[key] = make_mat(name, rgb, rough, metal, emit)
    return out


# ------------------------------------------------------------------ frames
class Fr:
    """A local frame on the loop: origin c, s along the travel direction t, u to its left (L), z up."""

    def __init__(self, c, t):
        self.c = (float(c[0]), float(c[1]))
        self.t = unit(t)
        self.L = (-self.t[1], self.t[0])
        self.yaw = math.degrees(math.atan2(self.t[1], self.t[0]))

    def pt(self, s, u):
        return (self.c[0] + self.t[0] * s + self.L[0] * u, self.c[1] + self.t[1] * s + self.L[1] * u)

    def local(self, p):
        """(s, u) of a world point in this frame."""
        d = (p[0] - self.c[0], p[1] - self.c[1])
        return (d[0] * self.t[0] + d[1] * self.t[1], d[0] * self.L[0] + d[1] * self.L[1])

    def aabb(self, s0, s1, u0, u1, z0, z1):
        """Plan-axis-aligned bounding box (x0, x1, y0, y1, z0, z1) of a local box, for city_clear."""
        pts = [self.pt(s, u) for s in (s0, s1) for u in (u0, u1)]
        return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts),
                z0, z1)

    def box(self, B, key, s0, s1, u0, u1, z0, z1, pitch=0.0):
        x, y = self.pt((s0 + s1) / 2.0, (u0 + u1) / 2.0)
        B.box(key, x, y, (z0 + z1) / 2.0, abs(s1 - s0), abs(u1 - u0), abs(z1 - z0), yaw=self.yaw, pitch=pitch)

    def strut(self, B, key, s0, z0, s1, z1, u, w, h=None):
        """A bar from (s0, z0) to (s1, z1) at u, w wide across and h deep (default w), run w/2 past both ends."""
        x, y = self.pt((s0 + s1) / 2.0, u)
        ln = math.hypot(s1 - s0, z1 - z0) + w
        B.box(key, x, y, (z0 + z1) / 2.0, ln, w, w if h is None else h, yaw=self.yaw,
              pitch=math.degrees(math.atan2(z1 - z0, s1 - s0)))


def ok_box(clear, box, what):
    """Checks one box that is built straight away when it is clear (its trees and shrubs go now)."""
    if not clear.is_clear(*box, margin=10.0, what=what):
        return False
    return clear.commit()


# ------------------------------------------------------------------ the loop
def build_loop():
    """The closed centreline as a polyline (5 m pieces), with rounded corners. Returns (points, cumulative arc, total)."""
    pts = DP.TRAM_LOOP
    n = len(pts)
    corners = []
    for i in range(n):
        p = pts[i]
        a = pts[i - 1]
        b = pts[(i + 1) % n]
        d1 = unit((p[0] - a[0], p[1] - a[1]))
        d2 = unit((b[0] - p[0], b[1] - p[1]))
        A = (p[0] - d1[0] * CORNER_R, p[1] - d1[1] * CORNER_R)        # where the corner's arc starts
        B2 = (p[0] + d2[0] * CORNER_R, p[1] + d2[1] * CORNER_R)       # where it ends
        C = (p[0] + (d2[0] - d1[0]) * CORNER_R, p[1] + (d2[1] - d1[1]) * CORNER_R)   # arc centre
        corners.append((A, B2, C))
    poly = []
    for i in range(n):
        A, B2, C = corners[i]
        a0 = math.atan2(A[1] - C[1], A[0] - C[0])
        a1 = math.atan2(B2[1] - C[1], B2[0] - C[0])
        sweep = (a1 - a0 + math.pi) % (2.0 * math.pi) - math.pi        # the short way round: a 90 degree turn
        k = max(2, int(math.ceil(abs(sweep) * CORNER_R / STEP)))
        for j in range(k):
            a = a0 + sweep * j / k
            poly.append((C[0] + CORNER_R * math.cos(a), C[1] + CORNER_R * math.sin(a)))
        A2 = corners[(i + 1) % n][0]
        ln = dist(B2, A2)
        k = max(1, int(math.ceil(ln / STEP)))
        for j in range(k):
            f = j / float(k)
            poly.append((B2[0] + (A2[0] - B2[0]) * f, B2[1] + (A2[1] - B2[1]) * f))
    cum = [0.0]
    for i in range(len(poly)):
        cum.append(cum[-1] + dist(poly[i], poly[(i + 1) % len(poly)]))
    return poly, cum, cum[-1]


def pos_at(poly, cum, a):
    """Point and travel direction on the loop at arc length a."""
    n = len(poly)
    i = min(max(bisect.bisect_right(cum, a) - 1, 0), n - 1)
    p = poly[i]
    q = poly[(i + 1) % n]
    seg = cum[i + 1] - cum[i]
    f = (a - cum[i]) / seg if seg > 0 else 0.0
    return (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f), unit((q[0] - p[0], q[1] - p[1]))


def arc_gap(a, b, total):
    d = abs(a - b) % total
    return min(d, total - d)


def make_stations(poly, cum):
    out = []
    n = len(poly)
    for name, c in DP.TRAM_STATIONS.items():
        j = min(range(n), key=lambda i: dist(poly[i], c))
        t = unit((poly[(j + 1) % n][0] - poly[j][0], poly[(j + 1) % n][1] - poly[j][1]))
        fr = Fr(c, t)
        out.append({"name": name, "c": c, "fr": fr, "arc": cum[j], "ok": False, "zs": None,
                    "side_skip": SKIP_SIDE.get(name)})
    return out


# ------------------------------------------------------------------ deck and columns
def miter_ext(poly, v):
    """How far a piece must run past loop point v so its outer edge (u = HW) meets the next piece's:
    HW * tan(half the turn at v). Zero on the straights, about 15 cm on the 75 m corners."""
    n = len(poly)
    a, b, c = poly[(v - 1) % n], poly[v], poly[(v + 1) % n]
    if dist(a, b) < 1.0 or dist(b, c) < 1.0:
        return 0.0
    d0, d1 = unit((b[0] - a[0], b[1] - a[1])), unit((c[0] - b[0], c[1] - b[1]))
    turn = math.acos(max(-1.0, min(1.0, d0[0] * d1[0] + d0[1] * d1[1])))
    return HW * math.tan(turn / 2.0) + 1.0 if turn > 1e-4 else 0.0


def open_spans(s0, s1, mid, stations, total):
    """The parts of [s0, s1] (piece-local, the piece's centre at arc `mid`) outside every built station's
    platforms, so the parapets leave the boarding edges open."""
    spans = [(s0, s1)]
    for st in stations:
        d = (st["arc"] - mid + total / 2.0) % total - total / 2.0
        c0, c1 = d - STATION_HALF, d + STATION_HALF
        spans = [piece for a, b in spans
                 for piece in ((a, min(b, c0)), (max(a, c1), b)) if piece[1] - piece[0] > 1.0]
    return spans


def deck_pass(B, clear, poly, cum, total, stations):
    """The guideway, piece by piece. Returns the indices of the pieces placed (the catenary follows them)."""
    n = len(poly)
    placed = []
    gaps = []
    built = [st for st in stations if st["ok"]]
    for i in range(n):
        p = poly[i]
        q = poly[(i + 1) % n]
        ln = dist(p, q)
        if ln < 1.0:
            continue
        fr = Fr(((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0), (q[0] - p[0], q[1] - p[1]))
        hs = ln / 2.0
        # run each piece past its ends by the miter, so the offset rails and edges close up on the corners
        s0, s1 = -hs - miter_ext(poly, i), hs + miter_ext(poly, (i + 1) % n)
        # the check is the piece as built: miter ends, the fascia and parapet cap out to HW + 5, the fascia's foot
        if not ok_box(clear, fr.aabb(s0, s1, -HW - 5.0, HW + 5.0, DECK_BOT - 2.5, PARAPET_TOP + 6.0), ""):
            gaps.append(cum[i])
            continue
        fr.box(B, "deck", s0, s1, -HW, HW, DECK_BOT, DECK_TOP)
        for u in (-TRACK_U - RAIL_U, -TRACK_U + RAIL_U, TRACK_U - RAIL_U, TRACK_U + RAIL_U):
            # direct fixation: a 40 cm concrete plinth, then the rail's foot, web and head (UIC-60 proportions)
            fr.box(B, "plinth", s0, s1, u - 20.0, u + 20.0, DECK_TOP - 1.0, DECK_TOP + PLINTH_H)
            fr.box(B, "rail", s0, s1, u - 7.5, u + 7.5, DECK_TOP + PLINTH_H - 1.0, DECK_TOP + PLINTH_H + 1.5)
            fr.box(B, "rail", s0, s1, u - 0.8, u + 0.8, DECK_TOP + PLINTH_H + 1.0, RAIL_TOP - 3.5)
            fr.box(B, "rail", s0, s1, u - 3.6, u + 3.6, RAIL_TOP - 4.0, RAIL_TOP)
        for side in (-1.0, 1.0):
            # the white edge beam the parapet glass stands in, and a warm LED line under each wing of the deck
            fr.box(B, "fascia", s0, s1, side * (HW - 1.0), side * (HW + 4.0), DECK_BOT - 2.0, DECK_TOP + FASCIA_UP)
            fr.box(B, "deck_led", s0, s1, side * (HW - 34.0), side * (HW - 30.0), DECK_BOT - 1.5, DECK_BOT + 1.0)
        for a, b in open_spans(s0, s1, cum[i] + hs, built, total):
            for side in (-1.0, 1.0):
                fr.box(B, "parapet", a, b, side * HW - 2.0, side * HW + 2.0, DECK_TOP, PARAPET_TOP)
                fr.box(B, "parapet_cap", a, b, side * HW - 5.0, side * HW + 5.0, PARAPET_TOP, PARAPET_TOP + 6.0)
        placed.append(i)
    count("deck_pieces", len(placed))
    count("deck_pieces_blocked", len(gaps))
    if gaps:
        log(f"deck: {len(gaps)} pieces blocked (skipped), at arc positions (m): "
            + ", ".join(f"{g / 100.0:.0f}" for g in gaps[:40]) + (" ..." if len(gaps) > 40 else ""))
    log(f"deck: {len(placed)} pieces placed of {n}")
    return placed


def catenary_pass(B, clear, poly, cum, total, stations, placed):
    """Overhead line on every deck piece that was placed: a contact wire over each track, a messenger wire over it
    with a dropper per piece, and a centre mast with a cross arm and registration rods every TRAM_COLUMN_EVERY (over
    the columns), none inside a built station (there the canopy ribs carry the messenger)."""
    n = len(poly)
    wired = set()
    for i in placed:
        p, q = poly[i], poly[(i + 1) % n]
        fr = Fr(((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0), (q[0] - p[0], q[1] - p[1]))
        hs = dist(p, q) / 2.0
        s0, s1 = -hs - miter_ext(poly, i), hs + miter_ext(poly, (i + 1) % n)
        if not ok_box(clear, fr.aabb(s0, s1, -TRACK_U - 20.0, TRACK_U + 20.0, CW_Z - 5.0, MW_Z + 5.0), ""):
            continue
        for u in (-TRACK_U, TRACK_U):
            fr.box(B, "wire", s0, s1, u - 0.75, u + 0.75, CW_Z, CW_Z + 1.5)
            fr.box(B, "wire", s0, s1, u - 0.6, u + 0.6, MW_Z - 0.6, MW_Z + 0.6)
            fr.box(B, "dropper", -0.4, 0.4, u - 0.4, u + 0.4, CW_Z + 1.0, MW_Z)
        wired.add(i)
    count("wire_pieces", len(wired))
    built = [st["arc"] for st in stations if st["ok"]]
    masts = skipped = 0
    a = 0.0
    while a < total - 1.0:
        i = min(max(bisect.bisect_right(cum, a) - 1, 0), n - 1)
        if i in wired and all(arc_gap(a, b, total) >= STATION_HALF + 600.0 for b in built):
            p, t = pos_at(poly, cum, a)
            fr = Fr(p, t)
            if ok_box(clear, fr.aabb(-25.0, 25.0, -TRACK_U - 20.0, TRACK_U + 20.0, PARAPET_TOP + 6.0, MAST_TOP + 5.0),
                      ""):
                fr.box(B, "mast_base", -22.0, 22.0, -22.0, 22.0, DECK_TOP - 1.0, DECK_TOP + 4.0)
                B.cyl("mast", p[0], p[1], DECK_TOP + 3.0, MAST_TOP, MAST_R)
                fr.box(B, "arm", -5.0, 5.0, -TRACK_U - 15.0, TRACK_U + 15.0, ARM_Z, ARM_Z + 10.0)
                for u in (-TRACK_U, TRACK_U):
                    fr.box(B, "arm", -2.0, 2.0, u - 2.0, u + 2.0, CW_Z + 1.0, ARM_Z + 1.0)
                masts += 1
            else:
                skipped += 1
        a += COL_EVERY
    count("masts", masts)
    if skipped:
        log(f"catenary: {skipped} masts skipped (blocked)")
    log(f"catenary: {len(wired)} wire pieces of {len(placed)} deck pieces, {masts} masts")


def column_at(B, clear, x, y, t):
    """A regular column with its cap (cap oriented along t). Returns False if nothing fits."""
    z = clear.ground(x, y)
    if z is None or z > CAP_BOT - 100.0:
        return False
    if not clear.is_clear(x - COL_R, x + COL_R, y - COL_R, y + COL_R, z, CAP_BOT, margin=10.0, what=""):
        return False
    if not clear.is_clear(*Fr((x, y), t).aabb(-120.0, 120.0, -250.0, 250.0, CAP_BOT, CAP_TOP), margin=10.0, what=""):
        clear.rollback()      # the shaft passed but the cap didn't: keep the shaft spot's trees
        return False
    if not clear.commit():
        return False
    B.cyl("column", x, y, z, CAP_BOT, COL_R)
    B.cyl("col_base", x, y, z - 2.0, z + 30.0, COL_R + 8.0)     # a plinth collar (inside the checked margin)
    Fr((x, y), t).box(B, "cap", -120.0, 120.0, -250.0, 250.0, CAP_BOT, CAP_TOP)
    count("columns")
    return True


def column_pass(B, clear, poly, cum, total, stations):
    built = [s["arc"] for s in stations if s["ok"]]
    skipped = []
    a = 0.0
    while a < total - 1.0:
        if all(arc_gap(a, s, total) >= STATION_EXCL for s in built):
            p, t = pos_at(poly, cum, a)
            done = False
            for shift in (0.0, 300.0, -300.0, 600.0, -600.0, 900.0, -900.0):
                x = p[0] + t[0] * shift
                y = p[1] + t[1] * shift
                if column_at(B, clear, x, y, t):
                    done = True
                    break
            if not done:
                skipped.append(a)
        a += COL_EVERY
    count("columns_skipped", len(skipped))
    if skipped:
        log(f"columns: {len(skipped)} skipped (nothing clear within 9 m of the line), at arc (m): "
            + ", ".join(f"{s / 100.0:.0f}" for s in skipped[:40]))


# ------------------------------------------------------------------ stations
def plan_station(clear, st):
    """Checks the station's structure (columns and caps, then one envelope from the platforms' underside to the top of
    the canopy, which holds everything hung under it). Returns a reason, or None if OK.
    Trees and shrubs in its spots go only when every check passes (an OK station is always built)."""
    why = _check_station(clear, st)
    if why is None:
        if not clear.commit():
            return "trees in its spot couldn't be removed"
    else:
        clear.rollback()
    return why


def _check_station(clear, st):
    fr = st["fr"]
    name = st["name"]
    zs = []
    for d in STATION_COLS:
        x, y = fr.pt(d, 0.0)
        z = clear.ground(x, y)
        if z is None or z > SC_BOT - 100.0:
            return f"no ground under a station column at s {d:+.0f}"
        if not clear.is_clear(x - COL_R, x + COL_R, y - COL_R, y + COL_R, z, SC_BOT, margin=10.0,
                              what=f"{name} column"):
            return "a station column is blocked"
        if not clear.is_clear(*fr.aabb(d - 120.0, d + 120.0, -PLAT_OUT, PLAT_OUT, SC_BOT, PLAT_BOT), margin=10.0,
                              what=f"{name} cap"):
            return "a station cross beam is blocked"
        zs.append(z)
    # One envelope for everything the station holds between its platforms' underside and the top of the canopy's
    # edge beams, across both platforms and the tracks: the platforms, copings, balustrades, posts, benches, the route
    # board, the ribs, downlights, hangers and hung signs under the canopy, the canopy, the trains and the wires.
    if not clear.is_clear(*fr.aabb(-STATION_HALF - 2.0, STATION_HALF + 2.0, -PLAT_OUT - 1.5, PLAT_OUT + 1.5, PLAT_BOT,
                                   CANOPY_TOP + 2.5), margin=10.0, what=f"{name} platforms and canopy"):
        return "the platforms or the canopy are blocked"
    st["zs"] = zs
    return None


def build_station_structure(B, st):
    fr = st["fr"]
    for d, z in zip(STATION_COLS, st["zs"]):
        x, y = fr.pt(d, 0.0)
        B.cyl("column", x, y, z, SC_BOT, COL_R)
        B.cyl("col_base", x, y, z - 2.0, z + 30.0, COL_R + 8.0)
        fr.box(B, "st_cap", d - 120.0, d + 120.0, -PLAT_OUT, PLAT_OUT, SC_BOT, PLAT_BOT)
        count("station_columns")
    for side in (-1.0, 1.0):
        fr.box(B, "plat", -STATION_HALF, STATION_HALF, side * PLAT_IN, side * PLAT_OUT, PLAT_BOT, PLAT_TOP)
        # the boarding edge: a white precast coping on the deck out to 7 cm off the cars, then a yellow tactile strip
        fr.box(B, "coping", -STATION_HALF + 0.5, STATION_HALF - 0.5, side * EDGE_U, side * (PLAT_IN + 1.5),
               DECK_TOP - 1.0, PLAT_TOP + 1.0)
        fr.box(B, "tactile", -STATION_HALF + 30.0, STATION_HALF - 30.0, side * (EDGE_U + 82.0),
               side * (EDGE_U + 142.0), PLAT_TOP - 1.0, PLAT_TOP + 0.8)
        for s0, s1 in BAL_SEGS:  # inside the platform edge, so nothing is built past u = PLAT_OUT (protected plaza at Tower Plaza)
            fr.box(B, "bal", s0, s1, side * (PLAT_OUT - 4.0), side * PLAT_OUT, PLAT_TOP, PLAT_TOP + BAL_H)
        for d in POST_S + POST_S2:
            fr.box(B, "post", d - 15.0, d + 15.0, side * POST_U - 15.0, side * POST_U + 15.0, PLAT_TOP, CANOPY_BOT)
    fr.box(B, "canopy", -STATION_HALF, STATION_HALF, -PLAT_OUT, PLAT_OUT, CANOPY_BOT, CANOPY_TOP)
    for side in (-1.0, 1.0):  # a steel edge beam on each long edge, inside the canopy's outline, deeper than the glass
        fr.box(B, "post", -STATION_HALF - 1.0, STATION_HALF + 1.0, side * (PLAT_OUT - 10.0), side * (PLAT_OUT + 1.0),
               CANOPY_BOT - 12.0, CANOPY_TOP + 2.0)
    for d in RIB_S:  # steel ribs carry the glass, with warm downlights over both platforms
        fr.box(B, "rib", d - 10.0, d + 10.0, -(PLAT_OUT - 5.0), PLAT_OUT - 5.0, CANOPY_BOT - RIB_D, CANOPY_BOT + 1.0)
        if abs(d) < STATION_HALF - 100.0 and d not in SIGN_S:
            for u in (-700.0, 700.0):
                fr.box(B, "downlight", d - 12.0, d + 12.0, u - 12.0, u + 12.0, CANOPY_BOT - RIB_D - 2.0,
                       CANOPY_BOT - RIB_D + 1.0)
    for d in HANGER_S:  # the messenger wire hangs from the ribs through the station
        for u in (-TRACK_U, TRACK_U):
            fr.box(B, "hanger", d - 1.0, d + 1.0, u - 1.0, u + 1.0, MW_Z, CANOPY_BOT - RIB_D + 1.0)
    count("platforms", 2)
    count("canopies")


def build_benches(B, st):
    fr = st["fr"]
    for side in (-1.0, 1.0):
        for d in BENCH_S:
            fr.box(B, "bench", d - 90.0, d + 90.0, side * BENCH_U - 23.0, side * BENCH_U + 23.0, PLAT_TOP,
                   PLAT_TOP + 45.0)
            fr.box(B, "bench_seat", d - 90.0, d + 90.0, side * BENCH_U - 25.0, side * BENCH_U + 25.0,
                   PLAT_TOP + 45.0, PLAT_TOP + 53.0)
            fr.box(B, "bench_back", d - 88.0, d + 88.0, side * (BENCH_U + 19.0), side * (BENCH_U + 23.0),
                   PLAT_TOP + 50.0, PLAT_TOP + 95.0)
            count("benches")


def build_cores(B, clear, st):
    fr = st["fr"]
    name = st["name"]
    for side in (-1, 1):
        if st["side_skip"] == side:
            log(f"{name}: the east side is RW_SITE (River Walk, jobs 54-59): no stair or lift there")
            continue
        su0, su1 = side * PLAT_OUT, side * (PLAT_OUT + STAIR_W)
        # the box is the flight as built: the pitched glass and handrail run about 30 cm past the foot of the flight
        # and reach about 1.25 m over the platform at its head
        if ok_box(clear, fr.aabb(STAIR_S0 - 40.0, LAND_S1, su0, su1, G, PLAT_TOP + BAL_H + 30.0),
                  f"{name} stair side {side:+d}"):
            build_stair(B, fr, side)
            count("stairs")
        lu0, lu1 = side * PLAT_OUT, side * (PLAT_OUT + LIFT_W)
        if ok_box(clear, fr.aabb(LIFT_S0, LIFT_S1, lu0, lu1, G, PLAT_TOP), f"{name} lift side {side:+d}"):
            fr.box(B, "lift", LIFT_S0, LIFT_S1, lu0, lu1, G, PLAT_BOT)
            fr.box(B, "landing", LIFT_S0, LIFT_S1, lu0, lu1, PLAT_BOT, PLAT_TOP)
            # the shaft runs on up past the platform (the car stops there) when that space is clear
            head = ok_box(clear, fr.aabb(LIFT_S0 - 10.0, LIFT_S1 + 10.0, lu0, lu1 + side * 10.0, PLAT_TOP,
                                         PLAT_TOP + 300.0), f"{name} lift head side {side:+d}")
            build_lift_trim(B, fr, side, lu0, lu1, head)
            count("lifts")
            count("lift_heads", 1 if head else 0)


def build_stair(B, fr, side):
    """A straight flight from the street (STAIR_S0) up to the landing (STAIR_S1), beside the platform: a 40 cm
    sloped slab, solid concrete steps with steel nosings on it, frameless glass and a steel handrail both sides,
    and the landing with glass on its open sides."""
    su0, su1 = side * PLAT_OUT, side * (PLAT_OUT + STAIR_W)
    rise = PLAT_TOP - G
    run = STAIR_S1 - STAIR_S0
    theta = math.degrees(math.atan2(rise, run))
    length = math.hypot(run, rise)
    s_c = (STAIR_S0 + STAIR_S1) / 2.0
    x, y = fr.pt(s_c, side * (PLAT_OUT + STAIR_W / 2.0))
    z_c = G + rise / 2.0 - 20.0 / math.cos(math.radians(theta))     # the slab's top runs from (S0, G) to (S1, top)
    B.box("stair", x, y, z_c, length, STAIR_W - 10.0, 40.0, yaw=fr.yaw, pitch=theta)   # inside the steps and glass
    n = int(round(rise / 17.0))                                       # risers about 17 cm, treads about 30 cm
    r, t = rise / n, run / n
    for i in range(n):
        sa, sb = STAIR_S0 + i * t, STAIR_S0 + (i + 1) * t
        zt = G + (i + 1) * r
        fr.box(B, "tread", sa, sb, side * (PLAT_OUT + 1.0), side * (PLAT_OUT + STAIR_W - 1.0), G + i * r - 12.0, zt)
        fr.box(B, "nosing", sa - 0.5, sa + 5.0, side * (PLAT_OUT + 5.0), side * (PLAT_OUT + STAIR_W - 5.0), zt - 3.0,
               zt + 0.5)
    # glass from the slab line to 1 m over the nosing line, with the handrail on top
    zs_c = G + rise / 2.0                                             # slab line at s_c
    zn_c = zs_c + r                                                   # nosing line at s_c
    cos_t = math.cos(math.radians(theta))
    for u in (side * (PLAT_OUT + 3.0), side * (PLAT_OUT + STAIR_W - 3.0)):
        x, y = fr.pt(s_c, u)
        B.box("stair_glass", x, y, (zs_c - 5.0 + zn_c + 100.0) / 2.0, length, 2.0,
              (zn_c + 105.0 - zs_c) * cos_t, yaw=fr.yaw, pitch=theta)
        B.box("handrail", x, y, zn_c + 102.5, length, 5.0, 5.0, yaw=fr.yaw, pitch=theta)
    fr.box(B, "landing", LAND_S0, LAND_S1, su0, su1, PLAT_BOT, PLAT_TOP)
    fr.box(B, "bal", LAND_S0, LAND_S1, side * (PLAT_OUT + STAIR_W - 5.0), su1, PLAT_TOP, PLAT_TOP + BAL_H)
    fr.box(B, "bal", LAND_S1 - 4.0, LAND_S1, su0, side * (PLAT_OUT + STAIR_W - 5.0), PLAT_TOP, PLAT_TOP + BAL_H)


def build_lift_trim(B, fr, side, lu0, lu1, head):
    """Steel corner posts, a brushed steel door in a frame at the street (on the shaft's outer face), and, with the
    head, the glass shaft on up over the platform, a dark roof and the platform-side door."""
    top = PLAT_TOP + 280.0 if head else PLAT_TOP
    for s_ in (LIFT_S0, LIFT_S1):
        for u in (lu0, lu1):
            fr.box(B, "lift_frame", s_ - 5.0, s_ + 5.0, u - 5.0, u + 5.0, G, top + 1.0)
    sc = (LIFT_S0 + LIFT_S1) / 2.0
    doors = [(lu1, side, G + 0.5)]
    if head:
        fr.box(B, "lift", LIFT_S0, LIFT_S1, lu0, lu1, PLAT_TOP + 1.0, top)
        fr.box(B, "lift_roof", LIFT_S0 - 6.0, LIFT_S1 + 6.0, lu0 - side * 6.0, lu1 + side * 6.0, top, top + 12.0)
        doors.append((lu0, -side, PLAT_TOP + 0.5))
    for u, out, z0 in doors:   # out: which way the door faces (+u or -u)
        fr.box(B, "lift_frame", sc - 65.0, sc + 65.0, u - out * 0.5, u + out * 2.0, z0 - 0.5, z0 + 230.0)
        fr.box(B, "lift_door", sc - 55.0, sc - 0.5, u - out * 1.0, u + out * 3.0, z0, z0 + 220.0)
        fr.box(B, "lift_door", sc + 0.5, sc + 55.0, u - out * 1.0, u + out * 3.0, z0, z0 + 220.0)


def build_board(B, st, stations):
    fr = st["fr"]
    loop_pts = [fr.local(p) for p in DP.TRAM_LOOP]
    st_pts = [fr.local(s["c"]) for s in stations]
    us = [p[0] for p in loop_pts + st_pts]
    ss = [p[1] for p in loop_pts + st_pts]
    uc = (min(us) + max(us)) / 2.0
    sc_c = (min(ss) + max(ss)) / 2.0
    k = min(MAP_W / (max(us) - min(us)), MAP_H / (max(ss) - min(ss)))

    def to_board(p):
        return MAP_UC + (p[0] - uc) * k, MAP_ZC + (p[1] - sc_c) * k

    fr.box(B, "board", BOARD_S - 3.0, BOARD_S + 3.0, BOARD_U[0], BOARD_U[1], BOARD_Z[0], BOARD_Z[1])
    for u0, u1 in ((BOARD_U[0] - 10.0, BOARD_U[0] + 0.5), (BOARD_U[1] - 0.5, BOARD_U[1] + 10.0)):   # steel frame
        fr.box(B, "board_frame", BOARD_S - 5.0, BOARD_S + 5.0, u0, u1, PLAT_TOP, BOARD_Z[1] + 11.0)
    fr.box(B, "board_frame", BOARD_S - 6.0, BOARD_S + 6.0, BOARD_U[0] - 12.0, BOARD_U[1] + 12.0, BOARD_Z[1] - 0.5,
           BOARD_Z[1] + 12.0)
    n = len(loop_pts)
    for i in range(n):
        a = to_board(loop_pts[i])
        b = to_board(loop_pts[(i + 1) % n])
        du = abs(a[0] - b[0]) + 1.2
        dz = abs(a[1] - b[1]) + 1.2
        mu = (a[0] + b[0]) / 2.0
        mz = (a[1] + b[1]) / 2.0
        fr.box(B, "map_line", BOARD_S + 3.0, BOARD_S + 4.0, mu - du / 2.0, mu + du / 2.0, mz - dz / 2.0, mz + dz / 2.0)
    for other in stations:
        bu, bz = to_board(fr.local(other["c"]))
        key = "map_now" if other is st else "map_dot"
        fr.box(B, key, BOARD_S + 3.0, BOARD_S + 4.6, bu - 2.0, bu + 2.0, bz - 2.0, bz + 2.0)   # proud of the lines
        x, y = fr.pt(BOARD_S + 5.0, bu)
        text_at(f"lbl_{other['name'].replace(' ', '_')}_{st['name'].replace(' ', '_')}", other["name"], x, y,
                bz + 5.0, fr.yaw, 6.0, unreal.Color(r=20, g=22, b=25, a=255))
    count("route_boards")


def build_name_signs(B, clear, st):
    """The station name in warm lit letters on dark steel panels: hung from the canopy ribs at SIGN_S over both
    platforms, facing out to both ends (for people on the platform), each where its own box (panel and letters) is
    clear, since it hangs below the canopy's check; and, when the space over the canopy is clear, on panels standing
    on it at both ends (for the trains) and along both sides (for the street)."""
    fr = st["fr"]
    nm = st["name"].replace(" ", "_")
    warm = unreal.Color(r=255, g=242, b=220, a=255)
    z0, z1 = CANOPY_BOT - 110.0, CANOPY_BOT - RIB_D + 1.0
    for d, sg in ((SIGN_S[1], 1.0), (SIGN_S[0], -1.0)):
        for side in (-1.0, 1.0):
            s0, s1 = min(d - 5.0, d + sg * 7.0) - 2.0, max(d + 5.0, d + sg * 7.0) + 2.0     # panel and letters
            u0, u1 = sorted((side * 500.0, side * 900.0))
            if not ok_box(clear, fr.aabb(s0, s1, u0, u1, z0, z1), f"{st['name']} platform sign"):
                log(f"{st['name']}: platform sign at s {d:+.0f}, u {side * 700.0:+.0f} skipped (blocked)")
                continue
            fr.box(B, "sign", d - 5.0, d + 5.0, side * 500.0, side * 900.0, z0, z1)
            x, y = fr.pt(d + sg * 7.0, side * 700.0)
            text_at(f"plat_{nm}_{'fwd' if sg > 0 else 'back'}_{'l' if side > 0 else 'r'}", st["name"], x, y,
                    (z0 + CANOPY_BOT - RIB_D) / 2.0, fr.yaw if sg > 0 else fr.yaw + 180.0, 40.0, warm)
            count("platform_signs")
    zt0, zt1 = CANOPY_TOP - 1.0, CANOPY_TOP + 110.0
    if not ok_box(clear, fr.aabb(-STATION_HALF - 10.0, STATION_HALF + 10.0, -PLAT_OUT - 10.0, PLAT_OUT + 10.0,
                                 CANOPY_TOP, zt1 + 10.0), f"{st['name']} roof signs"):
        log(f"{st['name']}: no name panels on the canopy (the space over it is not clear)")
        return
    zc = (CANOPY_TOP + zt1) / 2.0
    for sg in (-1.0, 1.0):          # the ends, facing along the track
        fr.box(B, "sign", sg * (STATION_HALF - 12.0), sg * (STATION_HALF - 2.0), -600.0, 600.0, zt0, zt1)
        x, y = fr.pt(sg * (STATION_HALF + 1.0), 0.0)
        text_at(f"name_{nm}_{'fwd' if sg > 0 else 'back'}", st["name"], x, y, zc,
                fr.yaw if sg > 0 else fr.yaw + 180.0, 80.0, warm)
    for side in (-1.0, 1.0):        # the long sides, facing the street
        fr.box(B, "sign", -1500.0, 1500.0, side * (PLAT_OUT - 14.0), side * (PLAT_OUT - 4.0), zt0, zt1)
        x, y = fr.pt(0.0, side * (PLAT_OUT - 1.0))
        text_at(f"name_{nm}_{'l' if side > 0 else 'r'}", st["name"], x, y, zc, fr.yaw + side * 90.0, 80.0, warm)
    count("roof_signs")


def panto_ok(clear, st, u_c):
    fr = st["fr"]
    return clear.is_clear(*fr.aabb(-80.0, 90.0, u_c - 95.0, u_c + 95.0, BODY_Z1 + 6.0, CW_Z), margin=10.0,
                          what=f"{st['name']} pantograph")


def train_ok(clear, st, u_c):
    fr = st["fr"]
    return clear.is_clear(*fr.aabb(-2890.0, 2890.0, u_c - CAR_HALF_W, u_c + CAR_HALF_W, BODY_Z0 - 5.0,
                                   BODY_Z1 + 6.0), margin=10.0, what=f"{st['name']} train")


POD_D = (-450.0, 450.0)                 # roof pods, along the track from each car's centre


def pods_ok(clear, st, u_c):
    """The roof pods with room above the train's envelope, as (car index, offset): each pod's own box is checked (it
    stands 28 cm over the roof, above what train_ok covers); a blocked one is skipped and logged."""
    fr, ok = st["fr"], set()
    for k, s_c in enumerate(CAR_S):
        for d in POD_D:
            s = s_c + d
            if clear.is_clear(*fr.aabb(s - 190.0, s + 190.0, u_c - 80.0, u_c + 80.0, BODY_Z1 + 5.0, BODY_Z1 + 34.0),
                              margin=10.0, what=f"{st['name']} roof pod") and clear.commit():
                ok.add((k, d))
            else:
                clear.rollback()
                log(f"{st['name']}: roof pod at s {s:+.0f} on track u {u_c:+.0f} skipped (blocked)")
    return ok


def build_train(B, st, u_c, panto, pods):
    """Three cars coupled by dark gangways: white bodies with a dark grey band at the foot, flush lit windows split
    by dark mullions, two double doors a side, roof equipment pods (those in pods, from pods_ok); a rounded nose with
    a dark glass windscreen and two lamps at each end; a half pantograph up to the contact wire on the middle car
    when panto is True."""
    fr = st["fr"]
    zm = (BODY_Z0 + BODY_Z1) / 2.0
    last = len(CAR_S) - 1
    for k, s_c in enumerate(CAR_S):
        lo = s_c - (NOSE_S if k == 0 else CAR_L / 2.0)
        hi = s_c + (NOSE_S if k == last else CAR_L / 2.0)
        fr.box(B, "car", lo, hi, u_c - CAR_HALF_W, u_c + CAR_HALF_W, BODY_Z0, BODY_Z1)
        fr.box(B, "car_roof", lo + 100.0, hi - 100.0, u_c - 100.0, u_c + 100.0, BODY_Z1 - 1.0, BODY_Z1 + 6.0)
        fr.box(B, "car_skirt", lo + 50.0, hi - 50.0, u_c - 100.0, u_c + 100.0, RAIL_TOP + 5.0, RAIL_TOP + 25.0)
        for d in POD_D:
            if (k, d) not in pods:
                continue
            fr.box(B, "car_pod", s_c + d - 190.0, s_c + d + 190.0, u_c - 80.0, u_c + 80.0, BODY_Z1 + 5.0,
                   BODY_Z1 + 34.0)
        if k < last:
            fr.box(B, "car_gang", hi - 10.0, hi + CAR_GAP + 10.0, u_c - 115.0, u_c + 115.0, BODY_Z0 + 15.0,
                   BODY_Z1 - 15.0)
        doors = [(s_c + d - 65.0, s_c + d + 65.0) for d in DOOR_S]
        wins = [(lo + 60.0, doors[0][0] - 10.0), (doors[0][1] + 10.0, doors[1][0] - 10.0),
                (doors[1][1] + 10.0, hi - 60.0)]
        for side in (-1.0, 1.0):
            uf = u_c + side * CAR_HALF_W
            fr.box(B, "car_band", lo + 5.0, hi - 5.0, uf - 2.0, uf + 2.0, BODY_Z0 + 6.0, BODY_Z0 + 46.0)
            for w0, w1 in wins:
                fr.box(B, "car_win", w0, w1, uf - 1.5, uf + 1.5, BODY_Z0 + 65.0, BODY_Z0 + 195.0)
                nm = max(1, int(round((w1 - w0) / 160.0)))
                for j in range(1, nm):
                    m = w0 + (w1 - w0) * j / nm
                    fr.box(B, "car_mull", m - 4.0, m + 4.0, uf - 2.5, uf + 2.5, BODY_Z0 + 64.0, BODY_Z0 + 196.0)
            for d0, d1 in doors:
                dc = (d0 + d1) / 2.0
                fr.box(B, "car_door", d0, d1, uf - 3.0, uf + 3.0, BODY_Z0 + 3.0, BODY_Z0 + 212.0)
                for a, b in ((d0 + 10.0, dc - 3.0), (dc + 3.0, d1 - 10.0)):
                    fr.box(B, "car_win", a, b, uf - 4.0, uf + 4.0, BODY_Z0 + 70.0, BODY_Z0 + 190.0)
        for end, sg in ((lo, -1.0), (hi, 1.0)):
            if (sg < 0 and k != 0) or (sg > 0 and k != last):
                continue
            x, y = fr.pt(end, u_c)
            B.ell("car_cap", x, y, zm, 150.0, CAR_HALF_W, 150.0, yaw=fr.yaw)
            x, y = fr.pt(end + sg * 15.0, u_c)                # the windscreen: it shows through the nose's upper front
            B.ell("car_screen", x, y, zm + 40.0, 140.0, 118.0, 100.0, yaw=fr.yaw)
            for du in (-80.0, 80.0):
                x, y = fr.pt(end + sg * 104.0, u_c + du)
                B.ell("car_lamp", x, y, zm - 60.0, 10.0, 14.0, 7.0, yaw=fr.yaw)
        if panto and k == 1:
            k0, kn, hd = (s_c - 50.0, BODY_Z1 + 12.0), (s_c + 70.0, BODY_Z1 + 62.0), (s_c - 20.0, CW_Z - 6.0)
            fr.box(B, "panto", s_c - 60.0, s_c + 60.0, u_c - 55.0, u_c + 55.0, BODY_Z1 + 5.0, BODY_Z1 + 14.0)
            fr.strut(B, "panto", k0[0], k0[1], kn[0], kn[1], u_c, 7.0)
            fr.strut(B, "panto", kn[0], kn[1], hd[0], hd[1] - 3.0, u_c, 5.0)
            fr.box(B, "panto_head", hd[0] - 4.0, hd[0] + 4.0, u_c - 85.0, u_c + 85.0, CW_Z - 6.0, CW_Z - 0.5)
            count("pantographs")
    count("train_cars", len(CAR_S))


def build_station(B, clear, st, stations):
    name = st["name"]
    log(f"station {name}: built at s {st['arc'] / 100.0:.0f} m on the loop")
    build_station_structure(B, st)
    build_benches(B, st)
    build_name_signs(B, clear, st)
    build_board(B, st, stations)
    build_cores(B, clear, st)
    if name in TRAIN_STATIONS:
        for u_c in (TRACK_U, -TRACK_U):
            if train_ok(clear, st, u_c) and clear.commit():
                pods = pods_ok(clear, st, u_c)
                build_train(B, st, u_c, panto_ok(clear, st, u_c) and clear.commit(), pods)
                count("trains")
            else:
                log(f"{name}: train on track u {u_c:+.0f} skipped (blocked)")


# ------------------------------------------------------------------ run
def run():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log, clear_vegetation=True)
    MATS.update(build_materials())
    B = Batch()

    poly, cum, total = build_loop()
    log(f"loop: {len(poly)} points, length {total / 100.0:.0f} m, corners R {CORNER_R / 100.0:.0f} m")
    stations = make_stations(poly, cum)
    for st in stations:
        why = plan_station(clear, st)
        st["ok"] = why is None
        if why is not None:
            log(f"station {st['name']}: skipped ({why})")
    log(f"stations ok: {sum(1 for s in stations if s['ok'])} of {len(stations)}")

    placed = deck_pass(B, clear, poly, cum, total, stations)
    catenary_pass(B, clear, poly, cum, total, stations, placed)
    column_pass(B, clear, poly, cum, total, stations)
    for st in stations:
        if st["ok"]:
            build_station(B, clear, st, stations)
    B.flush()

    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(CNT.items())) or "nothing"))
    log(f"skipped {clear.skipped} spots that were not clear; cleared {clear.cleared} tree/shrub pieces in the way")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
