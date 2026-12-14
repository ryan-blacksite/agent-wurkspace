"""1122. par_glass_bottom_boats (prefix pgbb2x_, folder City/Paradise/GlassBottomBoats).

Job (unreal/Jobs/SWARM.md table row 1122, word for word): "Glass-bottom boat docks: reef boat
docks with a waiting lounge and a seafood shack | pgbb2x_ | City/Paradise/GlassBottomBoats | | open".

Ryan's utopia rule (Dec 13, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"

What it builds (each dock checked whole, skipped and logged when blocked):
- A floating reef dock: a dark-edged pontoon deck with light composite panels, recessed
  expansion joints, a warm LED line under both long edges, dark floats, rub strakes, steel
  mooring piles with wet bands and caps, steel rails with open boarding gaps, cleats, hanging
  fenders, two-step boarding treads and grab posts, berth power pedestals, a litter bin and a
  life-ring cabinet on each end rail.
- A waiting lounge: a covered pavilion on the west end with a glazed back wall, half-glazed
  sides, a warm-lit roof cove, facing bench seats with a low table, and a lit reef display tank
  showing sand, coral and a few fish, plus a "WAITING LOUNGE" sign.
- A seafood shack: a raised-deck serving shack on the east end with a counter, a striped awning,
  a lit menu board, a back bar with bottles, a grill hood, a screen, counter stools, a bench and a
  "SEAFOOD SHACK" sign.
- A lit "GLASS BOTTOM TOURS" name pylon with a route board, bollard and tall lamps, planter
  boxes with shrubs.
- Two or three moored glass-bottom tour boats: a white hull with a navy stripe, a recessed glass
  viewing well framed in stainless with benches round it facing the glass, a console with a raked
  screen and wheel, a canopy with a lit "REEF LINE" sign, bow rails, cleats, fenders, spring
  lines to the dock cleats, nav lights and a stern flag.
- A small coral garden round each pile, just under the water, so the dock sits on a reef.

Where: three floating reef docks in open bay water, each nudged to the first clear spot and
skipped when blocked: REEF DOCK SOUTH (30000, -22000) in the south bay, CORAL DOCK EAST
(45000, 0) in the east bay, LAGOON DOCK (25000, -35000) in the south-east bay. Every candidate
stays out of the River Walk keep-out, the shipping lane, the port search water, the far-shore
slabs, the marina, the water taxi stops and the bay islands and party barges.

Standing height: the water's surface, WZ -3750 (tower_city_bay.WZ). The dock deck top is 45 cm
over the water. Every footprint's corners are also traced down through the water to the seabed;
a spot where the trace hits dry land above the water is skipped.

Rules this script keeps: additions only; at the start it destroys only pgbb2x_ actors and nothing
else; it never moves, hides or edits another job's actor; no people, no real brands, invented
names only, no browns on furniture; point lights cast no shadows; every material is made in
/Game/City/Paradise/GlassBottomBoats and every piece is an engine basic shape (no project mesh or
material is loaded, so there is nothing to miss on main); no save, delete or shell calls.

Run in the live editor (PC session only):  py "Scripts/par_glass_bottom_boats.py"
Log: par_glass_bottom_boats.txt next to this script. Never saves. Safe to re-run: destroys every
pgbb2x_* actor first, then rebuilds.
Units are cm, z is up.
Model: SubQ Savant 1.4
"""

import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402 -- import-safe (no Unreal calls at import)

try:
    import rw_keepout as RWK  # noqa: E402 -- import-safe: audits only as __main__
except Exception:  # noqa: BLE001
    RWK = None

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pgbb2x_"
FOLDER = "City/Paradise/GlassBottomBoats"
ASSETS = "/Game/City/Paradise/GlassBottomBoats"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = -3750.0                  # water surface (tower_city_bay.WZ)
DECK = WZ + 45.0             # pontoon deck top, 45 cm over the water
MARGIN = 50.0

DOCK_L = 3400.0
DOCK_W = 1300.0
BOAT_L = 900.0
BOAT_B = 320.0
BOAT_GAP = 35.0

HC, LANE_HALF = 40.0, 12.0    # ship channel heading and half width (city_ocean)
LANE_SAFE = 14.0             # deg off the centreline a dock keeps

PORT_EXCL = (9000.0, 25000.0, 11000.0, 33000.0)     # port search water + margin (job 61)
FAR_E = (22900.0, 41100.0, -11100.0, 13100.0)       # far-shore east slab + apron + margin
FAR_N = (-5100.0, 10100.0, 22900.0, 41100.0)        # far-shore north slab + apron + margin
EXCL = (
    (6300.0, 17800.0, 6400.0, 8800.0, "the marina"),
    (11000.0, 25000.0, -10000.0, 8000.0, "the bay islands and party barges"),
    (6800.0, 10400.0, 2800.0, 6400.0, "a water taxi stop"),
    (6400.0, 10000.0, -9400.0, -5800.0, "a water taxi stop"),
    (6000.0, 9600.0, 14200.0, 17800.0, "a water taxi stop"),
)
RW_RECT = (-3290.0, 20000.0, -40000.0, -12400.0)    # River Walk site (coarse fallback)

L = []
STAT = {}
TEXT_Q = []                  # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []                 # (label, x, y, z, intensity, radius)
WORLD = None
WATER_IGNORE = []            # the bay's water planes: traces look through them to the seabed


def log(msg):
    L.append(str(msg))
    print("[pgbb] " + str(msg))


def count(key, n=1):
    STAT[key] = STAT.get(key, 0) + n


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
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
    if mat is not None:
        comp.set_material(0, mat)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "led", "lens", "glow", "screen", "glass", "nav", "strip", "flag", "menu", "reef_fish")
EMISSIVE = set()             # materials with an emissive term: their pieces cast no shadow either
NO_SHADOW_MATS = set()       # glass and light materials: a transparent pane must not cast an opaque shadow


class Batch:
    """Queues instances by (part, mesh, material); one ISM actor per queue at flush."""

    def __init__(self):
        self.q = {}

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mesh, mat, []))[2].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}")
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mat, x, y, z, h, r, yaw=0.0, pitch=0.0, roll=0.0):
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CYL, mat, xform(x, y, z, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.5 or ry < 0.5 or rz < 0.5:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def flush(self):
        names = {}
        for (key, _mesh, _mname) in self.q:
            names[key] = names.get(key, 0) + 1
        n = 0
        for (key, mesh, mname), (_m, mat, ts) in self.q.items():
            label = key if names[key] == 1 else f"{key}_{mname}"
            ism_actor(label, mesh, mat, ts,
                      shadow=not (key.startswith(NO_SHADOW) or mat in EMISSIVE or mat in NO_SHADOW_MATS))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +x forward, +y to its left, z from oz; yaw is the heading."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mat, lx, ly, z0, z1, r, pitch=0.0):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + (z0 + z1) / 2.0, abs(z1 - z0), r, self.yaw, pitch)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def rod(self, key, mat, a, b, w, h=None):
        """A straight bar of square section w (x h) from local point a to b (each (lx, ly, lz))."""
        h = w if h is None else h
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mat, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                 ln, w, h, yaw, pitch)

    def tube(self, key, mat, a, b, r):
        """A round tube from local point a to b (each (lx, ly, lz))."""
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or r < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(math.hypot(dx, dy), dz))
        x, y = self.w((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        self.b.cyl(key, mat, x, y, self.oz + (a[2] + b[2]) / 2.0, ln, r, self.yaw + yaw, pitch)

    def text(self, label, words, lx, ly, lz, normal_deg, size, color):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, color))

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


WHITE_TEXT = unreal.Color(r=244, g=246, b=250, a=255)
AMBER_TEXT = unreal.Color(r=255, g=206, b=150, a=255)
TEAL_TEXT = unreal.Color(r=150, g=235, b=230, a=255)


# ------------------------------------------------------------------ materials
# Every material is made here, in this job's folder: no project material is loaded.
# key: (name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "deck": ("M_Pgbb_Deck", (0.56, 0.57, 0.58), 0.75, 0.0, 0.0),
    "edge": ("M_Pgbb_Edge", (0.02, 0.02, 0.022), 0.50, 0.2, 0.0),
    "steel": ("M_Pgbb_Steel", (0.60, 0.61, 0.62), 0.30, 1.0, 0.0),
    "white": ("M_Pgbb_White", (0.86, 0.87, 0.87), 0.30, 0.0, 0.0),
    "glass": ("M_Pgbb_Glass", (0.02, 0.035, 0.06), 0.05, 0.3, 0.0),
    "dglass": ("M_Pgbb_DarkGlass", (0.02, 0.03, 0.04), 0.10, 0.2, 0.0),
    "stone": ("M_Pgbb_Stone", (0.80, 0.80, 0.78), 0.40, 0.0, 0.0),
    "concrete": ("M_Pgbb_Concrete", (0.65, 0.66, 0.66), 0.80, 0.0, 0.0),
    "navy": ("M_Pgbb_Navy", (0.02, 0.05, 0.13), 0.15, 0.0, 0.0),
    "antifoul": ("M_Pgbb_Antifoul", (0.012, 0.016, 0.03), 0.60, 0.0, 0.0),
    "stainless": ("M_Pgbb_Stainless", (0.62, 0.63, 0.65), 0.25, 1.0, 0.0),
    "bulb": ("M_Pgbb_Bulb", (1.0, 0.75, 0.45), 0.40, 0.0, 12.0),
    "black": ("M_Pgbb_Black", (0.010, 0.010, 0.012), 0.50, 0.0, 0.0),
    "leaf": ("M_Pgbb_Leaf", (0.04, 0.08, 0.03), 0.70, 0.0, 0.0),
    "soil": ("M_Pgbb_Soil", (0.03, 0.025, 0.02), 0.95, 0.0, 0.0),
    "cushion": ("M_Pgbb_Cushion", (0.72, 0.71, 0.68), 0.90, 0.0, 0.0),
    "teal": ("M_Pgbb_Teal", (0.05, 0.32, 0.33), 0.60, 0.0, 0.0),
    "coral": ("M_Pgbb_Coral", (0.85, 0.35, 0.42), 0.70, 0.0, 0.0),
    "coral2": ("M_Pgbb_Coral2", (0.95, 0.55, 0.25), 0.70, 0.0, 0.0),
    "sand": ("M_Pgbb_Sand", (0.72, 0.66, 0.52), 0.95, 0.0, 0.0),
    "led": ("M_Pgbb_Led", (1.0, 0.62, 0.30), 0.50, 0.0, 10.0),
    "screen": ("M_Pgbb_Screen", (0.25, 0.60, 0.85), 0.30, 0.0, 4.0),
    "navred": ("M_Pgbb_NavRed", (0.90, 0.05, 0.03), 0.30, 0.0, 6.0),
    "navgreen": ("M_Pgbb_NavGreen", (0.05, 0.80, 0.20), 0.30, 0.0, 6.0),
}


def make_mat(name, rgb, rough, metal, emit):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception:  # noqa: BLE001
        pass
    try:
        m.set_editor_property("two_sided", True)
    except Exception:  # noqa: BLE001
        pass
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
    M = {}
    made = 0
    for key, (name, rgb, rough, metal, emit) in MAT_SPEC.items():
        mat = make_mat(name, rgb, rough, metal, emit)
        made += 1
        if emit:
            EMISSIVE.add(mat)
        M[key] = mat
    NO_SHADOW_MATS.update(M[k] for k in ("glass", "dglass", "bulb", "led", "screen", "navred", "navgreen"))
    log(f"materials: {made} made in {ASSETS}")
    return M


# ------------------------------------------------------------------ small dock parts
def mooring_pile(f, M, lx, ly):
    f.cyl("pile", M["steel"], lx, ly, -195.0, 110.0, 16.0)
    f.cyl("pile_wet", M["edge"], lx, ly, -105.0, 15.0, 16.8)
    f.cyl("pile_collar", M["edge"], lx, ly, 105.0, 111.0, 18.5)
    f.cyl("pile_cap", M["edge"], lx, ly, 110.5, 116.0, 19.0)
    f.ell("pile_cap_top", M["edge"], lx, ly, 115.5, 19.0, 19.0, 5.0)
    count("piles")


def cleat(f, M, lx, ly, side):
    f.box("cleat_base", M["steel"], lx, ly, 1.2, 10.0, 26.0, 2.4)
    f.box("cleat_horn", M["steel"], lx, ly - 7.0 * side, 6.0, 7.0, 5.0, 8.0)
    f.box("cleat_horn", M["steel"], lx, ly + 7.0 * side, 6.0, 7.0, 5.0, 8.0)
    f.box("cleat_bar", M["steel"], lx, ly, 9.5, 8.0, 20.0, 4.0)
    count("cleats")


def fender(f, M, lx, ly, side):
    f.cyl("dock_fender", M["white"], lx, ly, -35.0, 3.0, 12.0)
    f.tube("dock_fender_rope", M["edge"], (lx, ly, 3.0), (lx, ly - side * 15.0, 2.0), 1.2)
    count("fenders")


def rail_run(f, M, a, b, z0=0.0, step=140.0, skip_first=False):
    ln = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(1, int(ln // step))
    for i in range(n + 1):
        if skip_first and i == 0:
            continue
        t = i / float(n)
        lx, ly = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        f.box("rail_post", M["steel"], lx, ly, z0 + 50.0, 4.0, 4.0, 100.0)
        f.cyl("rail_base", M["steel"], lx, ly, z0, z0 + 2.0, 7.0)
    for h in (100.0, 55.0):
        f.tube("rail", M["steel"], (a[0], a[1], z0 + h), (b[0], b[1], z0 + h), 1.5)
    count("rail_runs")


def board_steps(f, M, lx, side):
    """Two treads stepping down toward the boat's lower deck, and a grab post."""
    f.box("board_step", M["stone"], lx, side * (DOCK_W / 2.0 - 10.0), 3.0, 130.0, 20.0, 6.0)
    f.box("board_step", M["stone"], lx, side * (DOCK_W / 2.0 + 12.0), -3.0, 120.0, 24.0, 6.0)
    f.box("board_step_nose", M["steel"], lx, side * (DOCK_W / 2.0 + 24.0), -5.5, 120.0, 2.0, 2.0)
    f.cyl("board_post", M["stainless"], lx + 70.0, side * (DOCK_W / 2.0 - 18.0), 0.0, 112.0, 2.0)
    count("board_steps")


def litter_bin(f, M, lx, ly):
    f.cyl("bin_body", M["edge"], lx, ly, 0.0, 62.0, 19.0)
    f.cyl("bin_band", M["steel"], lx, ly, 56.0, 60.0, 19.6)
    f.cyl("bin_lid", M["edge"], lx, ly, 62.0, 68.0, 21.0)
    f.box("bin_mouth", M["black"], lx, ly, 66.0, 22.0, 16.0, 5.0)
    count("bins")


def power_pedestal(f, M, lx, ly):
    f.cyl("ped_post", M["edge"], lx, ly, 0.0, 92.0, 6.0)
    f.cyl("ped_cap", M["white"], lx, ly, 92.0, 100.0, 9.0)
    f.box("ped_face", M["screen"], lx + 6.4, ly, 66.0, 1.0, 10.0, 16.0)
    f.box("ped_socket", M["steel"], lx - 2.0, ly, 24.0, 4.0, 8.0, 10.0)
    count("pedestals")


def life_ring_cabinet(f, M, lx, ly):
    f.box("life_cabinet", M["white"], lx, ly, 62.0, 14.0, 44.0, 56.0)
    f.box("life_cabinet_lid", M["navred"], lx, ly, 92.0, 16.0, 46.0, 6.0)
    out = -7.5 if lx < 0.0 else 7.5
    f.box("life_cabinet_mark", M["navred"], lx + out, ly, 62.0, 1.0, 20.0, 20.0)
    f.box("life_cabinet_strap", M["edge"], lx, ly, 96.0, 6.0, 6.0, 8.0)
    count("life_cabinets")


def bollard(f, M, lx, ly):
    f.cyl("bollard", M["edge"], lx, ly, 0.0, 88.0, 9.0)
    f.cyl("bollard_band", M["led"], lx, ly, 70.0, 80.0, 9.2)
    f.cyl("bollard_cap", M["steel"], lx, ly, 88.0, 92.0, 9.5)
    count("bollards")


def tall_lamp(f, M, lx, ly):
    f.cyl("lamp_pole", M["steel"], lx, ly, 0.0, 320.0, 3.5)
    f.cyl("lamp_collar", M["edge"], lx, ly, 300.0, 308.0, 5.0)
    f.ell("lamp_globe", M["bulb"], lx, ly, 330.0, 17.0, 17.0, 19.0)
    f.cyl("lamp_cap", M["edge"], lx, ly, 349.0, 353.0, 8.0)
    count("tall_lamps")


def planter_box(f, M, lx, ly):
    f.box("planter_wall", M["stone"], lx, ly, 25.0, 70.0, 70.0, 50.0)
    f.box("planter_coping", M["white"], lx, ly - 34.0, 53.0, 74.0, 6.0, 6.0)
    f.box("planter_coping", M["white"], lx, ly + 34.0, 53.0, 74.0, 6.0, 6.0)
    f.box("planter_coping", M["white"], lx - 34.0, ly, 53.0, 6.0, 62.0, 6.0)
    f.box("planter_coping", M["white"], lx + 34.0, ly, 53.0, 6.0, 62.0, 6.0)
    f.box("planter_soil", M["soil"], lx, ly, 52.0, 62.0, 62.0, 4.0)
    for (ox, oy, r) in ((0.0, 0.0, 24.0), (18.0, 10.0, 15.0), (-16.0, -8.0, 14.0), (4.0, -18.0, 12.0)):
        f.ell("shrub", M["leaf"], lx + ox, ly + oy, 52.0 + r * 0.7, r, r, r * 0.8)
    count("planters")


def reef_cluster(f, M, lx, ly):
    """A small coral garden just under the water round a pile."""
    f.ell("reef_shelf", M["stone"], lx, ly, -58.0, 120.0, 92.0, 12.0)
    bits = (
        ("reef_coral", "coral", 30.0, 12.0, 14.0, 14.0, 22.0),
        ("reef_coral", "coral2", -26.0, 24.0, 11.0, 11.0, 18.0),
        ("reef_coral", "coral", 8.0, -30.0, 12.0, 12.0, 16.0),
        ("reef_coral", "coral2", -36.0, -14.0, 9.0, 9.0, 13.0),
        ("reef_coral", "teal", 44.0, -6.0, 10.0, 10.0, 15.0),
        ("reef_rock", "edge", 0.0, 38.0, 13.0, 11.0, 8.0),
        ("reef_rock", "stone", -12.0, -44.0, 9.0, 8.0, 6.0),
    )
    for key, mat, ox, oy, rx, ry, rz in bits:
        f.ell(key, M[mat], lx + ox, ly + oy, -40.0 + rz * 0.5, rx, ry, rz)
    for (ox, oy) in ((20.0, 20.0), (-20.0, -22.0), (34.0, 30.0)):
        f.cyl("reef_grass", M["leaf"], lx + ox, ly + oy, -44.0, -14.0, 4.0)
    count("reef_clusters")


# ------------------------------------------------------------------ waiting lounge
def lounge(f, M, tag):
    x0, x1, y0, y1 = -1600.0, -600.0, -470.0, 470.0
    f.slab("lounge_floor", M["deck"], x0, x1, y0, y1, 0.0, 4.0)
    f.slab("lounge_floor_edge", M["edge"], x0 - 6.0, x1 + 6.0, y0 - 6.0, y0, 0.0, 4.0)
    f.slab("lounge_floor_edge", M["edge"], x0 - 6.0, x1 + 6.0, y1, y1 + 6.0, 0.0, 4.0)
    f.slab("lounge_floor_edge", M["edge"], x0 - 6.0, x0, y0, y1, 0.0, 4.0)
    f.slab("lounge_floor_edge", M["edge"], x1, x1 + 6.0, y0, y1, 0.0, 4.0)
    f.slab("lounge_led", M["led"], x1 - 4.0, x1 + 1.0, y0 + 30.0, y1 - 30.0, 4.0, 5.0)
    # posts
    for px in (x0 + 25.0, x1 - 25.0):
        for py in (y0 + 25.0, y1 - 25.0):
            f.box("lounge_post", M["white"], px, py, 133.0, 9.0, 9.0, 258.0)
    # glazed back wall (the west wall at x0)
    for py in (y0 + 25.0, 0.0, y1 - 25.0):
        f.box("lounge_mullion", M["white"], x0 + 8.0, py, 128.0, 6.0, 6.0, 248.0)
    for (a, b) in ((y0 + 28.0, -3.0), (3.0, y1 - 28.0)):
        f.box("lounge_glass", M["glass"], x0 + 8.0, (a + b) / 2.0, 129.0, 1.4, b - a, 246.0)
    f.slab("lounge_header", M["edge"], x0 - 2.0, x0 + 14.0, y0, y1, 252.0, 262.0)
    # half-glazed side walls, back half only, leaving the front open
    for side in (-1.0, 1.0):
        wy = y0 + 8.0 if side < 0 else y1 - 8.0
        f.slab("lounge_low_wall", M["stone"], x0 + 14.0, x0 + 520.0, wy - 4.0, wy + 4.0, 4.0, 84.0)
        f.slab("lounge_low_cap", M["steel"], x0 + 14.0, x0 + 520.0, wy - 5.0, wy + 5.0, 84.0, 88.0)
        f.box("lounge_mullion", M["white"], x0 + 250.0, wy, 169.0, 6.0, 6.0, 162.0)
        f.box("lounge_glass", M["glass"], x0 + 250.0, wy, 169.0, 496.0, 1.4, 162.0)
        f.slab("lounge_header", M["edge"], x0, x0 + 520.0, wy - 3.0, wy + 3.0, 250.0, 262.0)
    # roof, fascia, lit cove, ceiling panel
    f.slab("lounge_roof", M["white"], x0 - 40.0, x1 + 40.0, y0 - 40.0, y1 + 40.0, 262.0, 276.0)
    for (a, b, c, d) in ((x0 - 40.0, x1 + 40.0, y0 - 40.0, y0 - 36.0), (x0 - 40.0, x1 + 40.0, y1 + 36.0, y1 + 40.0),
                        (x0 - 40.0, x0 - 36.0, y0 - 40.0, y1 + 40.0), (x1 + 36.0, x1 + 40.0, y0 - 40.0, y1 + 40.0)):
        f.slab("lounge_fascia", M["edge"], a, b, c, d, 254.0, 262.0)
    f.slab("lounge_cove", M["led"], x0 - 26.0, x1 + 26.0, y0 - 26.0, y0 - 24.0, 260.0, 262.0)
    f.slab("lounge_cove", M["led"], x0 - 26.0, x1 + 26.0, y1 + 24.0, y1 + 26.0, 260.0, 262.0)
    f.slab("lounge_cove", M["led"], x0 - 26.0, x0 - 24.0, y0 - 26.0, y1 + 26.0, 260.0, 262.0)
    f.slab("lounge_cove", M["led"], x1 + 24.0, x1 + 26.0, y0 - 26.0, y1 + 26.0, 260.0, 262.0)
    f.slab("lounge_ceiling", M["bulb"], x0 + 120.0, x1 - 120.0, y0 + 120.0, y1 - 120.0, 258.0, 261.0)
    # facing benches with a low table between them
    for ly, face in ((-250.0, 1.0), (250.0, -1.0)):
        f.box("wait_bench_base", M["edge"], -1180.0, ly, 22.0, 560.0, 84.0, 36.0)
        f.box("wait_bench_seat", M["cushion"], -1180.0, ly, 44.0, 564.0, 90.0, 8.0)
        f.box("wait_bench_back", M["cushion"], -1180.0, ly + 40.0 * face, 72.0, 564.0, 10.0, 48.0)
        for sx in (-270.0, 0.0, 270.0):
            f.box("wait_bench_leg", M["steel"], -1180.0 + sx, ly, 8.0, 5.0, 60.0, 16.0)
    f.box("wait_table_top", M["white"], -1180.0, 0.0, 42.0, 160.0, 90.0, 4.0)
    f.box("wait_table_edge", M["steel"], -1180.0, 0.0, 39.5, 164.0, 94.0, 1.5)
    f.cyl("wait_table_stem", M["steel"], -1180.0, 0.0, 8.0, 39.5, 4.0)
    f.cyl("wait_table_foot", M["edge"], -1180.0, 0.0, 0.0, 8.0, 28.0)
    # reef display tank on the back wall
    f.box("tank_plinth", M["edge"], x0 + 45.0, 0.0, 35.0, 70.0, 210.0, 62.0)
    f.box("tank_base", M["white"], x0 + 45.0, 0.0, 69.0, 64.0, 200.0, 6.0)
    f.box("tank_glass", M["glass"], x0 + 78.0, 0.0, 128.0, 2.0, 196.0, 112.0)
    f.box("tank_glass", M["glass"], x0 + 45.0, -98.0, 128.0, 64.0, 2.0, 112.0)
    f.box("tank_glass", M["glass"], x0 + 45.0, 98.0, 128.0, 64.0, 2.0, 112.0)
    f.box("tank_rim", M["steel"], x0 + 45.0, 0.0, 186.0, 68.0, 204.0, 4.0)
    f.box("tank_sand", M["sand"], x0 + 45.0, 0.0, 76.0, 58.0, 190.0, 8.0)
    for (ox, oy, r, mat) in ((52.0, -70.0, 14.0, "coral"), (38.0, -30.0, 11.0, "coral2"),
                            (55.0, 10.0, 16.0, "coral"), (40.0, 55.0, 10.0, "teal"),
                            (50.0, 80.0, 8.0, "coral2")):
        f.ell("tank_coral", M[mat], x0 + ox, oy, 84.0 + r * 0.6, r, r, r * 0.9)
    for (oy, z) in ((-45.0, 120.0), (35.0, 132.0), (72.0, 112.0)):
        f.ell("tank_fish", M["coral2"], x0 + 60.0, oy, z, 7.0, 3.0, 4.0)
    f.box("tank_light", M["bulb"], x0 + 50.0, 0.0, 180.0, 6.0, 170.0, 3.0)
    # entrance sign over the open +x side
    f.box("lounge_sign", M["edge"], x1 + 20.0, 0.0, 240.0, 5.0, 300.0, 30.0)
    f.box("lounge_sign_led", M["led"], x1 + 23.0, 0.0, 226.0, 1.0, 280.0, 1.6)
    f.text(f"{tag}_lounge", "WAITING LOUNGE", x1 + 24.0, 0.0, 240.0, 0.0, 9.0, AMBER_TEXT)
    count("lounges")


# ------------------------------------------------------------------ seafood shack
def shack(f, M, tag):
    x0, x1, y0, y1 = 250.0, 1600.0, -500.0, 380.0
    f.slab("shack_floor_base", M["edge"], x0, x1, y0, y1, 0.0, 4.5)
    f.slab("shack_floor", M["deck"], x0, x1, y0, y1, 4.5, 6.0)
    # corner posts
    for px in (x0 + 12.0, x1 - 12.0):
        for py in (y0 + 12.0, y1 - 12.0):
            f.box("shack_post", M["white"], px, py, 141.0, 10.0, 10.0, 270.0)
    # back wall (east), solid with a service window frame
    f.slab("shack_wall", M["stone"], x1 - 14.0, x1 - 4.0, y0 + 12.0, y1 - 12.0, 6.0, 270.0)
    f.box("shack_window", M["dglass"], x1 - 16.0, 40.0, 180.0, 3.0, 150.0, 70.0)
    f.box("shack_window_frame", M["steel"], x1 - 17.0, 40.0, 216.0, 2.0, 158.0, 4.0)
    f.box("shack_window_frame", M["steel"], x1 - 17.0, 40.0, 144.0, 2.0, 158.0, 4.0)
    # side walls: solid low, glass above
    for wy in (y0 + 8.0, y1 - 8.0):
        f.slab("shack_low_wall", M["stone"], x0, x1 - 14.0, wy - 4.0, wy + 4.0, 6.0, 106.0)
        f.slab("shack_low_cap", M["steel"], x0, x1 - 14.0, wy - 5.0, wy + 5.0, 106.0, 110.0)
        f.box("shack_mullion", M["white"], (x0 + x1) / 2.0, wy, 179.0, 6.0, 6.0, 142.0)
        f.box("shack_glass", M["glass"], (x0 + x1) / 2.0, wy, 179.0, x1 - x0 - 18.0, 1.4, 142.0)
        f.slab("shack_header", M["edge"], x0, x1, wy - 3.0, wy + 3.0, 252.0, 264.0)
    # front counter with an open serving above
    f.box("shack_counter", M["edge"], x0 + 15.0, (y0 + y1) / 2.0, 56.5, 30.0, y1 - y0 - 40.0, 101.0)
    f.box("shack_counter_top", M["white"], x0 + 15.0, (y0 + y1) / 2.0, 109.5, 44.0, y1 - y0 - 30.0, 5.0)
    f.box("shack_counter_kick", M["black"], x0 - 3.0, (y0 + y1) / 2.0, 8.0, 4.0, y1 - y0 - 36.0, 6.0)
    f.slab("shack_header", M["edge"], x0 + 4.0, x0 + 24.0, y0, y1, 252.0, 264.0)
    # interior back bar, bottles, grill hood, screen
    f.box("shack_bar", M["edge"], x1 - 70.0, (y0 + y1) / 2.0, 56.0, 60.0, y1 - y0 - 90.0, 100.0)
    f.box("shack_bar_top", M["white"], x1 - 70.0, (y0 + y1) / 2.0, 108.0, 64.0, y1 - y0 - 82.0, 5.0)
    f.box("shack_shelf", M["white"], x1 - 26.0, (y0 + y1) / 2.0, 158.0, 16.0, y1 - y0 - 110.0, 4.0)
    for i, (oy, mat) in enumerate(((-110.0, "teal"), (-70.0, "coral"), (-30.0, "navgreen"),
                                  (10.0, "coral2"), (50.0, "teal"), (90.0, "navred"))):
        f.cyl("bottle", M[mat], x1 - 26.0, (y0 + y1) / 2.0 + oy, 162.0, 172.0, 6.0)
    f.box("shack_hood", M["steel"], x1 - 44.0, (y0 + y1) / 2.0, 208.0, 36.0, y1 - y0 - 120.0, 22.0)
    f.box("shack_hood_lip", M["edge"], x1 - 62.0, (y0 + y1) / 2.0, 198.0, 8.0, y1 - y0 - 116.0, 3.0)
    f.box("shack_screen", M["screen"], x0 + 32.0, y0 + 70.0, 137.0, 2.0, 60.0, 40.0)
    f.box("shack_screen_frame", M["edge"], x0 + 33.5, y0 + 70.0, 137.0, 2.0, 70.0, 50.0)
    # roof, fascia, cove
    f.slab("shack_roof", M["white"], x0 - 30.0, x1 + 30.0, y0 - 30.0, y1 + 30.0, 276.0, 290.0)
    for (a, b, c, d) in ((x0 - 30.0, x1 + 30.0, y0 - 30.0, y0 - 26.0), (x0 - 30.0, x1 + 30.0, y1 + 26.0, y1 + 30.0),
                        (x0 - 30.0, x0 - 26.0, y0 - 30.0, y1 + 30.0), (x1 + 26.0, x1 + 30.0, y0 - 30.0, y1 + 30.0)):
        f.slab("shack_fascia", M["edge"], a, b, c, d, 268.0, 276.0)
    f.slab("shack_cove", M["led"], x0 - 16.0, x1 + 16.0, y0 - 16.0, y0 - 14.0, 274.0, 276.0)
    f.slab("shack_cove", M["led"], x0 - 16.0, x1 + 16.0, y1 + 14.0, y1 + 16.0, 274.0, 276.0)
    f.slab("shack_cove", M["led"], x0 - 16.0, x0 - 14.0, y0 - 16.0, y1 + 16.0, 274.0, 276.0)
    # striped awning over the counter
    n = 6
    seg = (y1 - y0 - 60.0) / n
    for i in range(n):
        a = y0 + 30.0 + i * seg
        f.box("awning", M["teal"] if i % 2 else M["white"], x0 - 55.0, a + seg / 2.0, 220.0,
              130.0, seg, 5.0, pitch=18.0)
    f.box("awning_edge", M["edge"], x0 - 116.0, (y0 + y1) / 2.0, 189.0, 5.0, y1 - y0 - 52.0, 6.0)
    # menu board on the back wall above the bar, facing the customers
    f.box("menu_board", M["edge"], x1 - 18.0, -120.0, 190.0, 2.0, 130.0, 26.0)
    f.box("menu_face", M["dglass"], x1 - 19.5, -120.0, 190.0, 1.0, 124.0, 22.0)
    f.text(f"{tag}_menu", "OYSTERS  -  SHRIMP  -  CHOWDER", x1 - 20.5, -120.0, 190.0, 180.0, 3.4, WHITE_TEXT)
    # roof sign
    f.box("shack_sign", M["edge"], x0 - 20.0, 0.0, 305.0, 6.0, 300.0, 30.0)
    f.box("shack_sign_led", M["led"], x0 - 23.0, 0.0, 291.5, 1.0, 280.0, 1.6)
    f.text(f"{tag}_shack", "SEAFOOD SHACK", x0 - 24.0, 0.0, 305.0, 180.0, 8.5, TEAL_TEXT)
    # counter stools and a bench outside
    for oy in (-170.0, -60.0, 50.0):
        f.cyl("stool_leg", M["steel"], x0 - 45.0, oy, 0.0, 48.0, 3.0)
        f.cyl("stool_seat", M["cushion"], x0 - 45.0, oy, 48.0, 56.0, 17.0)
    f.box("shack_bench_base", M["edge"], 900.0, 520.0, 20.0, 220.0, 60.0, 40.0)
    f.box("shack_bench_seat", M["cushion"], 900.0, 520.0, 44.0, 224.0, 64.0, 8.0)
    f.box("shack_bench_back", M["cushion"], 900.0, 548.0, 72.0, 224.0, 8.0, 48.0)
    count("shacks")


# ------------------------------------------------------------------ name pylon
def name_pylon(f, M, tag, name):
    lx, ly = 0.0, 560.0
    for px in (-70.0, 70.0):
        f.box("pylon_post", M["steel"], lx + px, ly, 158.0, 10.0, 10.0, 316.0)
        f.cyl("pylon_base", M["edge"], lx + px, ly, 0.0, 4.0, 16.0)
    f.box("pylon_panel", M["edge"], lx, ly, 268.0, 120.0, 8.0, 96.0)
    f.box("pylon_frame", M["white"], lx, ly - 4.8, 318.0, 124.0, 1.6, 4.0)
    f.box("pylon_frame", M["white"], lx, ly - 4.8, 218.0, 124.0, 1.6, 4.0)
    f.box("pylon_frame", M["white"], lx - 62.0, ly - 4.8, 268.0, 4.0, 1.6, 104.0)
    f.box("pylon_frame", M["white"], lx + 62.0, ly - 4.8, 268.0, 4.0, 1.6, 104.0)
    f.box("pylon_led", M["led"], lx, ly - 4.4, 215.0, 110.0, 1.0, 2.0)
    f.text(f"{tag}_name", name, lx, ly - 7.0, 274.0, -90.0, 8.5, WHITE_TEXT)
    f.box("route_board", M["edge"], lx, ly, 178.0, 120.0, 6.0, 60.0)
    f.box("route_board_face", M["dglass"], lx, ly - 3.8, 178.0, 114.0, 1.0, 52.0)
    f.text(f"{tag}_line", "REEF LINE 2", lx, ly - 5.2, 189.0, -90.0, 6.0, AMBER_TEXT)
    f.text(f"{tag}_route", "EVERY 20 MIN  -  GLASS BOTTOM", lx, ly - 5.2, 169.0, -90.0, 4.0, WHITE_TEXT)
    count("pylons")


# ------------------------------------------------------------------ glass-bottom boat
def build_boat(b, M, tag, x, y, yaw, dock_side):
    """One moored glass-bottom tour boat. dock_side: +1 when the dock is on the boat's +y."""
    f = Frame(b, x, y, WZ, yaw)
    # hull
    f.slab("boat_keel", M["antifoul"], -430.0, 430.0, -130.0, 130.0, -45.0, -27.0)
    f.slab("boat_glass", M["glass"], -240.0, 240.0, -75.0, 75.0, -26.0, -24.0)
    f.slab("glass_well", M["glass"], -240.0, 240.0, -78.0, -75.0, -24.0, 30.0)
    f.slab("glass_well", M["glass"], -240.0, 240.0, 75.0, 78.0, -24.0, 30.0)
    f.slab("glass_well", M["glass"], -243.0, -240.0, -78.0, 78.0, -24.0, 30.0)
    f.slab("glass_well", M["glass"], 240.0, 243.0, -78.0, 78.0, -24.0, 30.0)
    for sy in (-1.0, 1.0):
        f.slab("boat_side", M["white"], -430.0, 430.0, sy * 130.0, sy * 144.0, -45.0, 30.0)
        f.slab("boat_stripe", M["navy"], -430.0, 430.0, sy * 144.0, sy * 146.0, -8.0, 4.0)
    f.slab("boat_stern", M["white"], -430.0, -416.0, -144.0, 144.0, -45.0, 30.0)
    for sy in (-1.0, 1.0):
        f.rod("boat_bow", M["white"], (430.0, sy * 138.0, -7.5), (552.0, sy * 12.0, -7.5), 14.0, 75.0)
    f.slab("boat_bow_tip", M["white"], 546.0, 556.0, -12.0, 12.0, -45.0, 30.0)
    # deck
    f.slab("boat_deck", M["concrete"], -430.0, -240.0, -130.0, 130.0, 26.0, 32.0)
    f.slab("boat_deck", M["concrete"], 240.0, 430.0, -130.0, 130.0, 26.0, 32.0)
    f.slab("boat_deck", M["concrete"], -240.0, 240.0, 78.0, 130.0, 26.0, 32.0)
    f.slab("boat_deck", M["concrete"], -240.0, 240.0, -130.0, -78.0, 26.0, 32.0)
    f.slab("boat_deck", M["concrete"], 430.0, 500.0, -80.0, 80.0, 26.0, 32.0)
    f.slab("boat_deck", M["concrete"], 500.0, 545.0, -30.0, 30.0, 26.0, 32.0)
    # stainless rim round the viewing well
    f.box("well_rim", M["stainless"], 0.0, 82.0, 35.0, 496.0, 8.0, 6.0)
    f.box("well_rim", M["stainless"], 0.0, -82.0, 35.0, 496.0, 8.0, 6.0)
    f.box("well_rim", M["stainless"], -244.0, 0.0, 35.0, 8.0, 156.0, 6.0)
    f.box("well_rim", M["stainless"], 244.0, 0.0, 35.0, 8.0, 156.0, 6.0)
    # benches facing the glass
    for lx in (-170.0, 10.0, 190.0):
        for sy in (-1.0, 1.0):
            f.box("boat_bench_base", M["edge"], lx, sy * 105.0, 41.0, 120.0, 38.0, 18.0)
            f.box("boat_bench_seat", M["cushion"], lx, sy * 103.0, 54.0, 124.0, 42.0, 8.0)
            f.box("boat_bench_back", M["cushion"], lx, sy * 124.0, 76.0, 124.0, 8.0, 36.0)
    # console with a raked screen, a dash and a wheel
    f.box("boat_console", M["white"], 330.0, 0.0, 62.0, 55.0, 100.0, 60.0)
    f.box("boat_dash", M["edge"], 332.0, 0.0, 92.0, 48.0, 96.0, 8.0, pitch=-12.0)
    f.box("boat_screen", M["glass"], 356.0, 0.0, 112.0, 2.0, 104.0, 40.0, pitch=-24.0)
    f.cyl("boat_wheel", M["stainless"], 312.0, 0.0, 76.0, 82.0, 12.0, pitch=90.0)
    f.box("boat_throttle", M["stainless"], 322.0, 22.0, 96.0, 4.0, 4.0, 12.0, pitch=18.0)
    # canopy
    zr = 230.0
    for lx in (-250.0, 240.0):
        for sy in (-1.0, 1.0):
            f.box("boat_canopy_post", M["stainless"], lx, sy * 118.0, (32.0 + zr) / 2.0, 5.0, 5.0, zr - 32.0)
    f.slab("boat_canopy", M["white"], -290.0, 280.0, -150.0, 150.0, zr, zr + 12.0)
    for (a, b, c, d) in ((-290.0, 280.0, -150.0, -146.0), (-290.0, 280.0, 146.0, 150.0),
                        (-290.0, -286.0, -150.0, 150.0), (276.0, 280.0, -150.0, 150.0)):
        f.slab("boat_canopy_fascia", M["navy"], a, b, c, d, zr - 8.0, zr)
    f.slab("boat_canopy_led", M["led"], -230.0, 220.0, -2.0, 2.0, zr - 4.0, zr - 1.0)
    f.box("boat_sign", M["edge"], 0.0, dock_side * 152.0, zr + 4.0, 150.0, 3.0, 24.0)
    f.text(f"{tag}_sign", "REEF LINE", 0.0, dock_side * 154.5, zr + 4.0,
           90.0 if dock_side > 0 else -90.0, 6.0, TEAL_TEXT)
    # bow rails
    for sy in (-1.0, 1.0):
        feet = [(430.0, sy * 120.0), (470.0, sy * 85.0), (505.0, sy * 52.0), (535.0, sy * 20.0)]
        for lx, ly in feet:
            f.cyl("boat_rail_post", M["stainless"], lx, ly, 32.0, 92.0, 1.4)
        for (a, b) in zip(feet, feet[1:]):
            f.tube("boat_rail", M["stainless"], (a[0], a[1], 92.0), (b[0], b[1], 92.0), 1.1)
    # cleats, fenders, nav lights, flag, boarding grab
    for lx in (-380.0, 380.0):
        for sy in (-1.0, 1.0):
            f.box("boat_cleat", M["stainless"], lx, sy * 140.0, 34.0, 26.0, 5.0, 5.0)
    for lx in (-200.0, 0.0, 200.0):
        f.cyl("boat_fender", M["white"], lx, dock_side * 152.0, -30.0, 30.0, 11.0)
        f.cyl("boat_fender_line", M["edge"], lx, dock_side * 152.0, 30.0, 38.0, 1.2)
    f.box("nav_port", M["navred"], 350.0, 130.0, 36.0, 6.0, 5.0, 4.0)
    f.box("nav_starboard", M["navgreen"], 350.0, -130.0, 36.0, 6.0, 5.0, 4.0)
    f.box("nav_stern", M["bulb"], -420.0, 0.0, 36.0, 4.0, 4.0, 4.0)
    f.cyl("flag_pole", M["stainless"], -400.0, 0.0, 32.0, 142.0, 1.4)
    f.box("flag", M["navy"], -414.0, 0.0, 128.0, 24.0, 1.0, 16.0)
    f.cyl("board_grab", M["stainless"], 0.0, dock_side * 140.0, 32.0, 124.0, 1.8)
    count("boats")


# ------------------------------------------------------------------ the dock
def build_dock(f, M, tag, name):
    L2, W2 = DOCK_L / 2.0, DOCK_W / 2.0
    # deck: light field inside a dark edge band, laid in six panels with recessed joints
    f.slab("deck_edge", M["edge"], -L2, L2, -W2, -W2 + 34.0, -12.0, 0.0)
    f.slab("deck_edge", M["edge"], -L2, L2, W2 - 34.0, W2, -12.0, 0.0)
    f.slab("deck_edge", M["edge"], -L2, -L2 + 34.0, -W2 + 34.0, W2 - 34.0, -12.0, 0.0)
    f.slab("deck_edge", M["edge"], L2 - 34.0, L2, -W2 + 34.0, W2 - 34.0, -12.0, 0.0)
    n_pan = 6
    seg = (DOCK_L - 68.0) / n_pan
    for i in range(n_pan):
        a = -L2 + 34.0 + i * seg
        b = a + seg
        if i:
            a += 1.5
        if i < n_pan - 1:
            b -= 1.5
        f.slab("deck_field", M["deck"], a, b, -W2 + 34.0, W2 - 34.0, -12.0, 0.0)
        if i < n_pan - 1:
            f.slab("deck_joint", M["edge"], b, b + 3.0, -W2 + 34.0, W2 - 34.0, -12.0, -0.8)
    # warm LED line under both long edges
    f.slab("deck_led", M["led"], -L2 + 60.0, L2 - 60.0, -W2 + 1.0, -W2 + 3.0, -16.0, -13.0)
    f.slab("deck_led", M["led"], -L2 + 60.0, L2 - 60.0, W2 - 3.0, W2 - 1.0, -16.0, -13.0)
    # floats
    n = 6
    seg = (DOCK_L - 120.0) / n
    for i in range(n):
        x0 = -L2 + 60.0 + i * seg
        f.slab("float", M["edge"], x0 + 6.0, x0 + seg - 6.0, -W2 + 70.0, W2 - 70.0, -75.0, -13.0)
        f.slab("float_beam", M["edge"], x0 + seg / 2.0 - 20.0, x0 + seg / 2.0 + 20.0,
               -W2 + 70.0, W2 - 70.0, -70.0, -60.0)
    # rub strakes
    for ly0, ly1 in ((-W2 - 5.0, -W2 + 2.0), (W2 - 2.0, W2 + 5.0)):
        f.slab("rub_strake", M["edge"], -L2, L2, ly0, ly1, -36.0, -18.0)
    f.slab("rub_strake", M["edge"], -L2 - 5.0, -L2 + 2.0, -W2, W2, -36.0, -18.0)
    f.slab("rub_strake", M["edge"], L2 - 2.0, L2 + 5.0, -W2, W2, -36.0, -18.0)
    # piles and their reef gardens
    for px in (-L2 + 70.0, 0.0, L2 - 70.0):
        for py in (-W2 + 30.0, W2 - 30.0):
            mooring_pile(f, M, px, py)
            reef_cluster(f, M, px, py)
    # rails, with boarding gaps at -1100 and -100 on -y, -350 on +y
    rail_run(f, M, (-L2 + 30.0, -W2 + 24.0), (-L2 + 30.0, W2 - 24.0), 0.0)
    rail_run(f, M, (L2 - 30.0, -W2 + 24.0), (L2 - 30.0, W2 - 24.0), 0.0)
    rail_run(f, M, (-L2 + 30.0, -W2 + 24.0), (-1250.0, -W2 + 24.0), 0.0, skip_first=True)
    rail_run(f, M, (-950.0, -W2 + 24.0), (-250.0, -W2 + 24.0), 0.0)
    rail_run(f, M, (50.0, -W2 + 24.0), (L2 - 30.0, -W2 + 24.0), 0.0)
    rail_run(f, M, (-L2 + 30.0, W2 - 24.0), (-500.0, W2 - 24.0), 0.0, skip_first=True)
    rail_run(f, M, (-200.0, W2 - 24.0), (L2 - 30.0, W2 - 24.0), 0.0)
    # cleats and fenders
    for lx in (-1550.0, -800.0, -400.0, 200.0, 700.0, 1200.0, 1550.0):
        cleat(f, M, lx, -W2 + 16.0, -1.0)
        fender(f, M, lx + 40.0, -W2 - 15.0, -1.0)
    for lx in (-1550.0, -800.0, 0.0, 700.0, 1550.0):
        cleat(f, M, lx, W2 - 16.0, 1.0)
        fender(f, M, lx + 40.0, W2 + 15.0, 1.0)
    for lx in (-1100.0, -100.0):
        board_steps(f, M, lx, -1.0)
    board_steps(f, M, -350.0, 1.0)
    life_ring_cabinet(f, M, -L2 + 30.0, 0.0)
    life_ring_cabinet(f, M, L2 - 30.0, 0.0)
    # the two buildings and the pylon
    lounge(f, M, tag)
    shack(f, M, tag)
    name_pylon(f, M, tag, name)
    # lamps and planters
    for lx, ly in ((-1450.0, -560.0), (-1450.0, 560.0), (1450.0, -560.0), (1450.0, 560.0)):
        bollard(f, M, lx, ly)
    tall_lamp(f, M, -350.0, 540.0)
    tall_lamp(f, M, 900.0, -560.0)
    planter_box(f, M, -450.0, 560.0)
    planter_box(f, M, 100.0, -560.0)
    power_pedestal(f, M, -700.0, -W2 + 48.0)
    power_pedestal(f, M, 500.0, W2 - 48.0)
    litter_bin(f, M, 1250.0, -W2 + 55.0)
    # warm, shadowless lights
    for label, lx, ly, lz, inten, rad in (
            ("lounge", -1100.0, 0.0, 240.0, 700.0, 800.0),
            ("shack_counter", 400.0, 0.0, 240.0, 600.0, 700.0),
            ("shack_back", 1480.0, 0.0, 240.0, 400.0, 500.0),
            ("pylon", 0.0, 545.0, 250.0, 300.0, 450.0)):
        x, y = f.w(lx, ly)
        LIGHT_Q.append((f"{tag}_{label}", x, y, f.oz + lz, inten, rad))


# ------------------------------------------------------------------ site checks
def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def trace_floor(x, y):
    """Seabed z at x, y traced down from just above the water with the water planes ignored."""
    r = unreal.SystemLibrary.line_trace_single(
        WORLD, unreal.Vector(x, y, WZ + 60.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, WATER_IGNORE, unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


def open_water(x0, x1, y0, y1, margin=200.0):
    """True when the whole footprint is over the bay's water with no dry ground traced above it."""
    inside = any(x0 >= r[0] + margin and x1 <= r[1] - margin and y0 >= r[2] + margin and y1 <= r[3] - margin
                 for r in CC.WATER)
    if not inside:
        return False, "footprint reaches past the bay's water edge"
    for dx in (x0, (x0 + x1) / 2.0, x1):
        for dy in (y0, (y0 + y1) / 2.0, y1):
            z = trace_floor(dx, dy)
            if z is not None and z > WZ - 10.0:
                return False, f"dry ground at ({dx:.0f},{dy:.0f}) z {z:.0f}"
    return True, "open water"


def lane_off(x, y):
    """Degrees off the ship channel centreline (99 when closer in than the channel starts)."""
    if math.hypot(x, y) < 30000.0:
        return 99.0
    hdg = math.degrees(math.atan2(y, x)) % 360.0
    return abs((hdg - HC + 180.0) % 360.0 - 180.0)


def spot_ok(nx, ny, x0, x1, y0, y1):
    """River Walk keep-out, shipping lane, port water, far shore, marina, taxi stops, islands, barges."""
    for dx in (x0, nx, x1):
        for dy in (y0, ny, y1):
            if RWK is not None and RWK.rw_keepout(dx, dy):
                return False, f"inside the River Walk keep-out at ({dx:.0f},{dy:.0f})"
            if RWK is None and (RW_RECT[0] <= dx <= RW_RECT[1] and RW_RECT[2] <= dy <= RW_RECT[3]):
                return False, f"inside the River Walk site at ({dx:.0f},{dy:.0f})"
    box = (x0, x1, y0, y1)
    if rects_overlap(box, RW_RECT):
        return False, "overlaps the River Walk site"
    if lane_off(nx, ny) < LANE_SAFE:
        return False, f"{lane_off(nx, ny):.1f} deg off the channel centreline: shipping lane"
    if rects_overlap(box, PORT_EXCL):
        return False, "inside the port search water (job 61)"
    if rects_overlap(box, FAR_E) or rects_overlap(box, FAR_N):
        return False, "inside the far-shore slab water"
    for ex0, ex1, ey0, ey1, what in EXCL:
        if rects_overlap(box, (ex0, ex1, ey0, ey1)):
            return False, f"inside {what}"
    return True, "clear of the keep-out, the lane, the port, the far shore and the bay clubs"


def build_stop(b, M, clear, tag, name, cx, cy, yaw):
    f = Frame(b, cx, cy, DECK, yaw)
    x0, x1, y0, y1 = f.aabb(-DOCK_L / 2.0 - 150.0, DOCK_L / 2.0 + 150.0,
                           -DOCK_W / 2.0 - 800.0, DOCK_W / 2.0 + 800.0)
    what = f"dock {name} at ({cx:.0f},{cy:.0f})"
    ok, why = spot_ok(cx, cy, x0, x1, y0, y1)
    if not ok:
        log(f"skip {what}: {why}")
        return False
    ok, why = open_water(x0, x1, y0, y1)
    if not ok:
        log(f"skip {what}: {why}")
        return False
    if not clear.is_clear(x0, x1, y0, y1, WZ - 250.0, DECK + 700.0, margin=MARGIN, what=what):
        return False
    build_dock(f, M, tag, name)
    places = ((-1100.0, -1.0), (-100.0, -1.0), (-350.0, 1.0))
    cleats_s = (-1550.0, -800.0, -400.0, 200.0, 700.0, 1200.0, 1550.0)
    cleats_n = (-1550.0, -800.0, 0.0, 700.0, 1550.0)
    number = STAT.get("boats", 0)
    for lx, side in places:
        ly = side * (DOCK_W / 2.0 + BOAT_GAP + BOAT_B / 2.0)
        bx, by = f.w(lx, ly)
        number += 1
        build_boat(b, M, f"{tag}_b{number}", bx, by, yaw, -side)
        cleats = cleats_s if side < 0 else cleats_n
        for dx in (-380.0, 380.0):
            px = lx + dx
            anchor = min(cleats, key=lambda c: abs(c - px))
            if abs(anchor - px) <= 450.0:
                f.rod("moor_line", M["white"], (px, ly + (-side) * 140.0, -13.0),
                      (anchor, side * (DOCK_W / 2.0 - 16.0), 8.0), 2.4)
                count("moor_lines")
    clear.claim(x0, x1, y0, y1, WZ - 250.0, DECK + 700.0)
    count("docks")
    log(f"{name}: built at ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}")
    return True


STOPS = (
    ("reef_south", "REEF DOCK SOUTH", 30000.0, -22000.0, 0.0),
    ("coral_east", "CORAL DOCK EAST", 45000.0, 0.0, 90.0),
    ("lagoon", "LAGOON DOCK", 25000.0, -35000.0, 180.0),
)
NUDGE = ((0.0, 0.0), (600.0, 0.0), (-600.0, 0.0), (0.0, 600.0), (0.0, -600.0),
         (600.0, 600.0), (-600.0, -600.0))


# ------------------------------------------------------------------ texts and lights
def spawn_texts():
    n = 0
    for label, words, x, y, z, yaw, size, color in TEXT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", words)
            except Exception:  # noqa: BLE001
                c.set_text(words)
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
    count("texts", n)


def spawn_lights():
    n = 0
    for label, x, y, z, inten, rad in LIGHT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            c = a.point_light_component
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            c.set_editor_property("intensity", float(inten))
            c.set_editor_property("attenuation_radius", float(rad))
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("temperature", 2700.0)
            c.set_editor_property("cast_shadows", False)
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Lights")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"light {label} not made: {e}")
    count("lights", n)


# ------------------------------------------------------------------ run
def clear_old():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def main():
    global WORLD, WATER_IGNORE
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    WATER_IGNORE = [a for a in ea.get_all_level_actors() if "water" in a.get_actor_label().lower()]
    log(f"water surfaces ignored by the seabed traces: {len(WATER_IGNORE)}")
    M = build_materials()
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors (earlier run)")
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    made = 0
    for tag, name, cx, cy, yaw in STOPS:
        for dx, dy in NUDGE:
            if build_stop(b, M, clear, tag, name, cx + dx, cy + dy, yaw):
                made += 1
                break
    b.flush()
    spawn_texts()
    spawn_lights()
    log(f"made {made} of {len(STOPS)} glass-bottom boat docks")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_glass_bottom_boats")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[pgbb] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
