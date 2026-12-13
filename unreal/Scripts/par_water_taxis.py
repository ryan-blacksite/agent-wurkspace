"""394. par_water_taxis (prefix pwtx_, folder City/Paradise/WaterTaxis).

Job (unreal/Jobs/SWARM.md table row 394, word for word): "Water taxi stops around the bay and up the
ship channel: floating docks, a covered kiosk with seats, two or three moored taxi boats each |
pwtx_ | City/Paradise/WaterTaxis | | open".

Section that governs it, "Play and wonder (386-395, Dec 13): add-only", word for word: "Still Ryan's
utopia rule, in new places only. Additions only, your own prefix and folder, city_clear.Clearance
before every piece, stand on clear.ground(x, y) (on the water's surface for 394), and where that finds
nothing usable, skip the spot and log it. Invented names, no people, no real brands, no browns on
furniture. Never build on Ryan's tower or inside another job's footprint; skip and log instead. 386,
389, 392 and 394 stay off the River Walk keep-out (rw_keepout.py), shipping lanes, the port piers and
the marina berths; ... Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check
by another AI family)."

What it builds (each stop checked whole, skipped and logged when blocked):
- A floating taxi landing: a pontoon deck 45 cm over the water on dark floats, light composite paving
  inside a dark edge band, recessed expansion joints, a warm LED line under both edges, steel mooring
  piles with wet bands and caps, a rub strake, cleats, hanging fenders, steel rails, open boarding
  edges with two-step boarding stairs and grab posts, berth power pedestals, a litter bin.
- A glazed ticket kiosk with a counter, a lit route screen, a bench, a deep-overhang roof with a lit
  cove, a "TICKETS" blade and a fire cabinet on its outer wall.
- A covered waiting canopy on six posts with two facing benches and a low table, lit edge strips.
- A lit name pylon with the stop name and a line board, bollard lights and two globe lamps, round
  planters with palms and shrub planters.
- Two or three moored taxi boats per stop: the bay kit's lofted hull meshes (reused under this
  prefix), a navy stripe, a grey sole, a console with a raked screen, two passenger bench rows, a
  white canopy with a lit TAXI roof sign facing the dock, bow rails, cleats, fenders, spring lines to
  the dock cleats, nav lights, a stern flag.

Where: five stops, all in open bay water, clear of the marina berths, the port search water, the
far-shore slabs, the River Walk keep-out and the shipping lane (the centre of the north-east sea
channel city_ocean.py cut, heading 40 deg, half width 12 deg; channel stops sit 13.5 deg or more off
it). Three bay stops are fixed and nudged to the first clear spot: HARBOUR STEPS (8600, 4600) south of
the marina, BAYFRONT LANDING (8200, -7600) off the south shore, NORTH BASIN (7800, 16000) north of the
marina toward the channel mouth. Two channel stops (CHANNEL REACH, MANSION ROW) are found at run time
on the channel slopes at radii 41500..47500, 13.5..17 deg off the centreline, one each side.

Standing height: the water's surface, WZ -3750 (tower_city_bay.WZ), as the section says for 394.
Every footprint's corners are also traced down through the water to the seabed: a spot where the
trace hits land above the water is skipped, so nothing is built on a dry slope.

Clearance: city_clear.Clearance(own_prefix="pwtx_", log=log, allow_water=True) - the job floats, so
the bay water is allowed, but every real obstacle still blocks. Every footprint is claimed after it is
built so later stops do not land on it.

Rules this script keeps: additions only; at the start it destroys only pwtx_ actors and nothing else;
it never moves, hides or edits another job's actor; no people, no real brands, invented names only,
no browns; point lights cast no shadows; materials are reused from the bay and street-life kits and
only a few flat ones are made in /Game/City/Paradise/WaterTaxis.

Photoreal pass (pass_par_water_taxis, Dec 13): same five stops on the same water, same
footprints. Only the plainly-wrong bits were fixed or moved (logged at run time): the
taxi hull instances used the bay call order on this script's own xform, so every hull
came out pitched 11 deg, 34 cm wide and 11 m tall (added the missing pitch argument);
the side lights were swapped against the ship's convention (red back to +y, as
out_ship.py); the boarding grab now stands at the boat's middle, at the steps; fender
lines tie back to the deck edge instead of ending in the air; the berth meter face sits
proud of its post. Photoreal upgrades, same centrelines: round stainless tube rails on
the dock and the boat bows instead of square bars, a perimeter nosing on the boat sole
instead of a solid cap over it, a dark kick under the kiosk counter, and a life-ring
cabinet hung on each end rail.

Run in the live editor (PC session only):  py "Scripts/par_water_taxis.py"
Log: par_water_taxis.txt next to this script. Never saves. Safe to re-run: destroys every pwtx_*
actor first, then rebuilds.
Units are cm, z is up.
"""

import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import rw_keepout as RWK  # noqa: E402 -- import-safe: audits only as __main__

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pwtx_"
FOLDER = "City/Paradise/WaterTaxis"
ASSETS = "/Game/City/Paradise/WaterTaxis"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = -3750.0                  # water surface (tower_city_bay.WZ)
DECK = WZ + 45.0              # floating pontoon deck top, 45 cm over the water (city_marina)
MARGIN = 50.0                 # cm clearance margin around each stop

HC = 40.0                     # ship-channel heading, degrees (city_ocean.HC)
LANE_HALF = 12.0              # channel cut half width (city_ocean.HW): the shipping lane
CH_OFFS = (13.5, 15.0, 17.0)   # deg off the centreline: outside the lane, on the channel slopes
CH_RADII = (41500.0, 43500.0, 45500.0, 47500.0)

DOCK_L = 2400.0               # pontoon deck length
DOCK_W = 760.0                # pontoon deck width
BOAT_L = 1100.0               # taxi boat length
BOAT_GAP = 25.0               # fender gap between hull and dock
BERTH = (-600.0, 600.0)        # boat centres along the -y boarding edge
CLEATS_S = (-1120.0, -820.0, -380.0, 60.0, 500.0, 900.0, 1140.0)    # -y boarding edge
CLEATS_N = (-1120.0, -820.0, -300.0, 300.0, 820.0, 1120.0)         # +y edge
PORT_EXCL = (9000.0, 25000.0, 11000.0, 33000.0)   # port search water + margin (job 61)
FAR_E = (22900.0, 41100.0, -11100.0, 13100.0)     # far-shore east slab + apron + margin
FAR_N = (-5100.0, 10100.0, 22900.0, 41100.0)      # far-shore north slab + apron + margin

L = []
STAT = {}
TEXT_Q = []                  # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []                 # (label, x, y, z, intensity, radius)
WORLD = None
WATER_IGNORE = []            # the bay's water planes: traces look through them to the seabed
CLEAR = None


def log(msg):
    L.append(str(msg))
    print("[pwtx] " + str(msg))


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


NO_SHADOW = ("bulb", "led", "lens", "glow", "screen", "glass", "nav", "strip", "flag")
EMISSIVE = set()             # materials with an emissive term: their pieces cast no shadow either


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

    def mesh(self, key, path, mat, t):
        self._add(key, path, mat, t)

    def flush(self):
        names = {}
        for (key, _mesh, _mname) in self.q:
            names[key] = names.get(key, 0) + 1
        n = 0
        for (key, mesh, mname), (_m, mat, ts) in self.q.items():
            label = key if names[key] == 1 else f"{key}_{mname}"
            ism_actor(label, mesh, mat, ts, shadow=not (key.startswith(NO_SHADOW) or mat in EMISSIVE))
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

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + (z0 + z1) / 2.0, abs(z1 - z0), r, self.yaw)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def mesh(self, key, mesh, mat, t):
        """A static-mesh instance at an already world-space transform t."""
        self.b.mesh(key, mesh, mat, t)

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
        """A round tube from local point a to b (each (lx, ly, lz)): rails read as real
        stainless tube instead of square bars. Pitch 90 lays it along local x (amen_campus)."""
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


# ------------------------------------------------------------------ materials
# key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "deck": ("/Game/Bay/MI_Bay_PaveLight", "M_Pwtx_Deck", (0.56, 0.57, 0.58), 0.75, 0.0, 0.0),
    "edge": ("/Game/Bay/M_Bay_Trim", "M_Pwtx_Edge", (0.02, 0.02, 0.022), 0.50, 0.2, 0.0),
    "steel": ("/Game/Bay/M_Bay_Steel", "M_Pwtx_Steel", (0.60, 0.61, 0.62), 0.30, 1.0, 0.0),
    "white": ("/Game/Bay/M_Bay_BoatWhite", "M_Pwtx_White", (0.86, 0.87, 0.87), 0.30, 0.0, 0.0),
    "glass": ("/Game/Bay/M_Bay_BoatGlass", "M_Pwtx_Glass", (0.02, 0.035, 0.06), 0.05, 0.3, 0.0),
    "dglass": ("/Game/Bay/MI_Bay_DarkGlass", "M_Pwtx_DarkGlass", (0.02, 0.03, 0.04), 0.10, 0.2, 0.0),
    "stone": ("/Game/Bay/MI_Bay_StoneWhite", "M_Pwtx_Stone", (0.80, 0.80, 0.78), 0.40, 0.0, 0.0),
    "concrete": ("/Game/Bay/MI_Bay_ConcreteWhite", "M_Pwtx_Concrete", (0.65, 0.66, 0.66), 0.80, 0.0, 0.0),
    "navy": ("/Game/Bay/BoatsDetail/M_Boatd_GelNavy", "M_Pwtx_Navy", (0.02, 0.05, 0.13), 0.15, 0.0, 0.0),
    "antifoul": ("/Game/Bay/BoatsDetail/M_Boatd_Antifoul", "M_Pwtx_Antifoul", (0.012, 0.016, 0.03), 0.6, 0.0, 0.0),
    "stainless": ("/Game/Bay/BoatsDetail/M_Boatd_Stainless", "M_Pwtx_Stainless", (0.62, 0.63, 0.65), 0.25, 1.0, 0.0),
    "bulb": ("/Game/City/StreetLife/M_Lifex_BulbWarm", "M_Pwtx_Bulb", (1.0, 0.75, 0.45), 0.40, 0.0, 12.0),
    "black": ("/Game/Materials/Exterior/M_Ext_Black", "M_Pwtx_Black", (0.010, 0.010, 0.012), 0.50, 0.0, 0.0),
    "leaf": ("/Game/Bay/M_Bay_Leaf", "M_Pwtx_Leaf", (0.04, 0.08, 0.03), 0.70, 0.0, 0.0),
    "soil": ("/Game/City/Plazas/M_PLZ_Soil", "M_Pwtx_Soil", (0.03, 0.025, 0.02), 0.95, 0.0, 0.0),
    "cushion": (None, "M_Pwtx_Cushion", (0.72, 0.71, 0.68), 0.90, 0.0, 0.0),
    "led": (None, "M_Pwtx_Led", (1.0, 0.62, 0.30), 0.50, 0.0, 10.0),
    "screen": (None, "M_Pwtx_Screen", (0.25, 0.60, 0.85), 0.30, 0.0, 4.0),
    "navred": (None, "M_Pwtx_NavRed", (0.90, 0.05, 0.03), 0.30, 0.0, 6.0),
    "navgreen": (None, "M_Pwtx_NavGreen", (0.05, 0.80, 0.20), 0.30, 0.0, 6.0),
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
    reused = made = 0
    for key, (path, name, rgb, rough, metal, emit) in MAT_SPEC.items():
        mat = None
        if path and unreal.EditorAssetLibrary.does_asset_exist(path):
            mat = unreal.load_asset(path)
        if mat is None:
            if path:
                log(f"  material {key}: {path} missing, making {name}")
            mat = make_mat(name, rgb, rough, metal, emit)
            made += 1
        else:
            reused += 1
        if emit:
            EMISSIVE.add(mat)
        M[key] = mat
    log(f"materials: {reused} reused from the bay and street kits, {made} made in {ASSETS}")
    return M


# ------------------------------------------------------------------ meshes
MESH_PATHS = {
    "hull_bottom": "/Game/Bay/BoatsDetail/SM_Boatd_HullBottom",
    "hull_stripe": "/Game/Bay/BoatsDetail/SM_Boatd_HullStripe",
    "hull_top": "/Game/Bay/BoatsDetail/SM_Boatd_HullTopsides",
    "hull_deck": "/Game/Bay/BoatsDetail/SM_Boatd_HullDeck",
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "planter": "/Game/City/StreetLife/SM_Lifex_RoundPlanter",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}


def load_meshes():
    G = {}
    for key, path in MESH_PATHS.items():
        sm = unreal.load_asset(path)
        if sm is None:
            raise RuntimeError(f"mesh missing on main: {path} (needed by par_water_taxis)")
        G[key] = sm
    log(f"meshes: {len(G)} loaded from the bay, exterior and street-life kits")
    return G


# ------------------------------------------------------------------ taxi boat hull helpers
# The unit hull outline, copied from bay_boats_detail.py (that script builds on import, so its
# helpers are copied here rather than imported). HULL_SQUAT and hull_height are this script's own
# choice: a lower, sleeker launch profile than the marina yachts, scaled on the same unit mesh.
HW = 16.5
TAPER_AT = 70.0
SHEER = 30.0
SHEER_FROM = 0.30
Z_WL = 20.0


def outline_half(x):
    if x <= TAPER_AT:
        return HW
    return HW * math.cos(math.asin(min(1.0, (x - TAPER_AT) / (100.0 - TAPER_AT))))


def half_beam(t, beam):
    return 0.5 * beam * outline_half(100.0 * t) / HW


def sheer_frac(t):
    return max(0.0, (t - SHEER_FROM) / (1.0 - SHEER_FROM)) ** 2


HULL_SQUAT = 0.85           # a low launch profile: the bay kit's hull height, lowered


def hull_height(length):
    return min(260.0, max(90.0, 0.11 * length)) * HULL_SQUAT


def to_world(x, y, yaw, lx, ly):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return x + c * lx - s * ly, y + s * lx + c * ly


def deck_z(t, length):
    Hh = hull_height(length)
    z_keel = WZ - Hh * Z_WL / 100.0
    return z_keel + Hh * (100.0 + SHEER * sheer_frac(t)) / 100.0


# ------------------------------------------------------------------ the taxi boats
def bench_row(g, M, lx, width, z, back_aft=True):
    """A passenger bench: pedestal, cushion, backrest on the aft edge."""
    g.box("bench_base", M["edge"], lx, 0.0, z + 19.0, 44.0, width, 38.0)
    g.box("bench_cushion", M["cushion"], lx, 0.0, z + 42.0, 46.0, width + 4.0, 8.0)
    g.box("bench_back", M["cushion"], lx - 25.0 if back_aft else lx + 25.0, 0.0, z + 66.0,
          7.0, width + 4.0, 42.0, pitch=-8.0)
    for sx in (-19.0, 19.0):
        g.box("bench_leg", M["stainless"], lx + sx, 0.0, z + 8.0, 3.0, width - 12.0, 16.0)


def build_boat(b, M, G, tag, x, y, yaw, length, number):
    """One moored taxi boat: reused lofted hull, open passenger deck, canopy, TAXI roof sign."""
    B = length / 3.0
    Hh = hull_height(length)
    z_keel = WZ - Hh * Z_WL / 100.0
    zd = z_keel + Hh                       # deck line at the level stern deck
    hx, hy = to_world(x, y, yaw, -length / 2.0, 0.0)
    # this script's xform takes (x, y, z, yaw, pitch, sx, sy, sz): pitch first, unlike
    # bay_boats_detail's (x, y, z, yaw, sx, sy, sz), so the copied call pitched the hull
    # 11 deg and scaled it to a tall fin. The explicit 0.0 pitch keeps the hull level.
    ht = xform(hx, hy, z_keel, yaw, 0.0, length / 100.0, B / 33.0, Hh / 100.0)
    b.mesh("taxi_hull_bottom", G["hull_bottom"], M["antifoul"], ht)
    b.mesh("taxi_hull_stripe", G["hull_stripe"], M["navy"], ht)
    b.mesh("taxi_hull_top", G["hull_top"], M["white"], ht)
    b.mesh("taxi_hull_deck", G["hull_deck"], M["concrete"], ht)

    g = Frame(b, x, y, 0.0, yaw)            # boat local: lx from the stern, ly across, z absolute
    lx_at = lambda t: -length / 2.0 + t * length

    # grey composite sole over the level aft deck, 1.2 cm proud of the white deck, with
    # a dark perimeter nosing (four strips, 0.8 cm proud of the sole) instead of a cap
    g.slab("boat_sole", M["concrete"], lx_at(0.04), lx_at(0.27), -0.42 * B, 0.42 * B, zd - 2.0, zd + 1.2)
    _sx0, _sx1, _sw = lx_at(0.04), lx_at(0.27), 0.43 * B
    for (_ax, _bx, _ay, _by) in ((_sx0, _sx0 + 6.0, -_sw, _sw), (_sx1 - 6.0, _sx1, -_sw, _sw),
                                (_sx0, _sx1, -_sw, -_sw + 6.0), (_sx0, _sx1, _sw - 6.0, _sw)):
        g.slab("boat_sole_edge", M["edge"], _ax, _bx, _ay, _by, zd - 2.0, zd + 2.0)

    # console with a raked screen, a dash and a throttle
    cz = deck_z(0.42, length)
    g.box("boat_console", M["white"], lx_at(0.42), 0.0, cz + 27.0, 52.0, 96.0, 54.0)
    g.box("boat_dash", M["edge"], lx_at(0.42) + 2.0, 0.0, cz + 56.0, 48.0, 92.0, 8.0, pitch=-12.0)
    g.box("boat_screen", M["glass"], lx_at(0.46), 0.0, cz + 82.0, 2.0, 104.0, 46.0, pitch=-24.0)
    for sy in (-50.0, 50.0):
        g.box("boat_screen_post", M["stainless"], lx_at(0.455), sy, cz + 80.0, 2.5, 2.5, 48.0, pitch=-24.0)
    g.box("boat_throttle", M["stainless"], lx_at(0.40) + 20.0, 22.0, cz + 62.0, 4.0, 4.0, 12.0, pitch=18.0)

    # two passenger bench rows facing forward, plus a stern bench facing aft
    bench_row(g, M, lx_at(0.19), 0.62 * B, zd + 1.0)
    bench_row(g, M, lx_at(0.30), 0.62 * B, deck_z(0.30, length) + 1.0)
    bench_row(g, M, lx_at(0.075), 0.58 * B, zd + 1.0, back_aft=False)

    # canopy on four posts with a white roof, a dark fascia and a lit underside strip
    zr = zd + 196.0
    for t in (0.08, 0.33):
        for sy in (-0.50, 0.50):
            zt = deck_z(t, length)
            g.box("canopy_post", M["stainless"], lx_at(t), sy * B, (zt + zr) / 2.0, 5.0, 5.0, zr - zt)
    g.slab("canopy_roof", M["white"], lx_at(0.055), lx_at(0.355), -0.60 * B, 0.60 * B, zr, zr + 10.0)
    g.box("canopy_fascia", M["navy"], (lx_at(0.055) + lx_at(0.355)) / 2.0, -0.60 * B, zr + 3.0,
          lx_at(0.355) - lx_at(0.055), 3.0, 12.0)
    g.box("canopy_fascia", M["navy"], (lx_at(0.055) + lx_at(0.355)) / 2.0, 0.60 * B, zr + 3.0,
          lx_at(0.355) - lx_at(0.055), 3.0, 12.0)
    g.box("canopy_led", M["led"], (lx_at(0.055) + lx_at(0.355)) / 2.0, 0.0, zr - 1.5,
          lx_at(0.355) - lx_at(0.055) - 30.0, 1.6, 2.0)

    # TAXI roof sign on two posts, readable from the dock (-y) side
    sx = (lx_at(0.14) + lx_at(0.20)) / 2.0
    g.box("taxi_sign", M["edge"], sx, 0.0, zr + 24.0, 68.0, 3.0, 22.0)
    g.box("taxi_sign_face", M["led"], sx, -1.8, zr + 24.0, 60.0, 0.8, 1.6)
    for px in (-26.0, 26.0):
        g.box("taxi_sign_post", M["stainless"], sx + px, 0.0, zr + 8.0, 3.0, 3.0, 16.0)
    g.text(f"{tag}_taxi", "TAXI", sx, -2.6, zr + 24.0, -90.0, 9.5, AMBER_TEXT)

    # bow rails: stanchions following the sheer, a top rail and a mid rail, closing at the pulpit
    for sy in (-1.0, 1.0):
        feet = [(lx_at(t), sy * 0.90 * half_beam(t, B), deck_z(t, length))
                for t in (0.50, 0.60, 0.70, 0.80, 0.90, 0.97)]
        for lx, ly, z in feet:
            g.cyl("boat_rail_post", M["stainless"], lx, ly, z - 1.0, z + 62.0, 1.4)
        feet.append((lx_at(1.0), 0.0, deck_z(1.0, length)))
        for (lx0, ly0, z0), (lx1, ly1, z1) in zip(feet, feet[1:]):
            for h in (62.0, 32.0):
                g.tube("boat_rail", M["stainless"], (lx0, ly0, z0 + h), (lx1, ly1, z1 + h), 1.1)

    # cleats, fenders on the dock side, nav lights, a stern flag
    for t in (0.10, 0.36):
        for sy in (-1.0, 1.0):
            lx, ly = lx_at(t), sy * 0.84 * half_beam(t, B)
            g.box("boat_cleat", M["stainless"], lx, ly, deck_z(t, length) + 3.0, 26.0, 5.0, 5.0)
            g.box("boat_cleat_base", M["stainless"], lx, ly, deck_z(t, length) + 1.0, 8.0, 8.0, 3.0)
    for t in (0.12, 0.24, 0.34):
        lx, ly = lx_at(t), -(half_beam(t, B) + 12.0)      # hanging over the side, into the dock gap
        z = deck_z(t, length)
        g.cyl("boat_fender", M["white"], lx, ly, z - 42.0, z + 2.0, 11.0)
        g.cyl("boat_fender_line", M["edge"], lx, ly, z + 2.0, z + 10.0, 1.2)
    g.box("nav_port", M["navred"], lx_at(0.52), 0.95 * half_beam(0.52, B), deck_z(0.52, length) + 8.0, 6.0, 5.0, 4.0)
    g.box("nav_starboard", M["navgreen"], lx_at(0.52), -0.95 * half_beam(0.52, B),
          deck_z(0.52, length) + 8.0, 6.0, 5.0, 4.0)
    g.box("nav_stern", M["bulb"], lx_at(0.015), 0.0, zd + 20.0, 4.0, 4.0, 4.0)
    g.cyl("flag_pole", M["stainless"], lx_at(0.03), 0.0, zd, zd + 110.0, 1.4)
    g.box("flag", M["navy"], lx_at(0.03) - 14.0, 0.0, zd + 96.0, 24.0, 1.0, 16.0)

    # a grab post at the boat's middle, where the boarding steps land on the dock side
    g.cyl("board_grab", M["stainless"], lx_at(0.5), -0.78 * half_beam(0.5, B), zd, zd + 95.0, 1.8)

    g.text(f"{tag}_bow", f"{number:02d}", lx_at(0.72), -0.78 * half_beam(0.72, B),
           deck_z(0.72, length) + 40.0, -90.0, 9.0, WHITE_TEXT)
    count("taxi_boats")


# ------------------------------------------------------------------ the floating dock
def rail_run(f, M, a, b, z0, step=140.0, skip_first=False):
    """Posts every step plus a top and a mid rail between local points a and b (each (lx, ly)).
    skip_first drops the post at a, when another run already put one there."""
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


def mooring_pile(f, M, lx, ly):
    f.cyl("pile", M["steel"], lx, ly, -150.0, 110.0, 16.0)
    f.cyl("pile_wet", M["edge"], lx, ly, -60.0, 15.0, 16.8)
    f.cyl("pile_collar", M["edge"], lx, ly, 105.0, 111.0, 18.5)
    f.cyl("pile_cap", M["edge"], lx, ly, 110.5, 116.0, 19.0)
    f.ell("pile_cap_top", M["edge"], lx, ly, 115.5, 19.0, 19.0, 5.0)
    count("piles")


def cleat(f, M, lx, ly, side):
    """A mooring cleat on the deck edge: base plate, two horns."""
    f.box("cleat_base", M["steel"], lx, ly, 1.2, 10.0, 26.0, 2.4)
    f.box("cleat_horn", M["steel"], lx, ly - 7.0 * side, 6.0, 7.0, 5.0, 8.0)
    f.box("cleat_horn", M["steel"], lx, ly + 7.0 * side, 6.0, 7.0, 5.0, 8.0)
    f.box("cleat_bar", M["steel"], lx, ly, 9.5, 8.0, 20.0, 4.0)
    count("cleats")


def fender(f, M, lx, ly, side):
    """A hanging fender outboard of the deck edge, its line tied back to the deck edge."""
    f.cyl("dock_fender", M["white"], lx, ly, -35.0, 3.0, 12.0)
    f.tube("dock_fender_rope", M["edge"], (lx, ly, 3.0), (lx, ly - side * 15.0, 2.0), 1.2)


def power_pedestal(f, M, lx, ly):
    """A berth power pedestal: dark post, white cap, a small lit meter face."""
    f.cyl("ped_post", M["edge"], lx, ly, 0.0, 92.0, 6.0)
    f.cyl("ped_cap", M["white"], lx, ly, 92.0, 100.0, 9.0)
    f.box("ped_face", M["screen"], lx + 6.4, ly, 66.0, 1.0, 10.0, 16.0)
    f.box("ped_socket", M["steel"], lx - 2.0, ly, 24.0, 4.0, 8.0, 10.0)
    count("pedestals")


def litter_bin(f, M, lx, ly):
    f.cyl("bin_body", M["edge"], lx, ly, 0.0, 62.0, 19.0)
    f.cyl("bin_band", M["steel"], lx, ly, 56.0, 60.0, 19.6)
    f.cyl("bin_lid", M["edge"], lx, ly, 62.0, 68.0, 21.0)
    f.box("bin_mouth", M["black"], lx, ly, 66.0, 22.0, 16.0, 5.0)
    count("bins")


def life_ring_cabinet(f, M, lx, ly):
    """A white life-ring cabinet with a red lid hung between the end-rail posts, its
    red mark facing outboard, a strap tying it to the top rail."""
    f.box("life_cabinet", M["white"], lx, ly, 62.0, 14.0, 44.0, 56.0)
    f.box("life_cabinet_lid", M["navred"], lx, ly, 92.0, 16.0, 46.0, 6.0)
    out = -7.5 if lx < 0.0 else 7.5
    f.box("life_cabinet_mark", M["navred"], lx + out, ly, 62.0, 1.0, 20.0, 20.0)
    f.box("life_cabinet_strap", M["edge"], lx, ly, 96.0, 6.0, 6.0, 8.0)
    count("life_cabinets")


def mooring_line(f, M, px, py, pz, ex, ey):
    """A rope from a hull cleat (absolute z pz) down to a dock cleat, in the dock frame."""
    f.rod("moor_line", M["white"], (px, py, pz - f.oz), (ex, ey, 8.0), 2.4)
    count("moor_lines")


def board_steps(f, M, lx, side):
    """Two steps rising toward the boat and a grab post, so boarding is not one tall jump."""
    f.box("board_step", M["stone"], lx, side * (DOCK_W / 2.0 - 32.0), 8.0, 120.0, 40.0, 16.0)
    f.box("board_step", M["stone"], lx, side * (DOCK_W / 2.0 - 13.0), 16.0, 100.0, 24.0, 32.0)
    f.box("board_step_nose", M["steel"], lx, side * (DOCK_W / 2.0 - 2.0), 31.0, 100.0, 2.0, 2.0)
    f.cyl("board_post", M["stainless"], lx + 64.0, side * (DOCK_W / 2.0 - 18.0), 0.0, 112.0, 2.0)
    count("board_steps")


def kiosk(f, M, tag):
    """The glazed ticket kiosk: plinth, mullions, glass, counter, screen, bench, roof with a lit cove."""
    x0, x1, y0, y1 = -1050.0, -610.0, -140.0, 140.0
    cx = (x0 + x1) / 2.0
    f.slab("kiosk_plinth", M["concrete"], x0 - 18.0, x1 + 18.0, y0 - 18.0, y1 + 18.0, -1.0, 4.0)
    z0, z1 = 4.0, 224.0
    # corner and intermediate mullions on all four walls
    xs = [x0, x0 + (x1 - x0) / 3.0, x0 + 2.0 * (x1 - x0) / 3.0, x1]
    for lx in xs:
        for ly in (y0, y1):
            f.box("kiosk_mullion", M["white"], lx, ly, (z0 + z1) / 2.0, 5.0, 5.0, z1 - z0)
    for lx in (x0, x1):        # the corner mullions are already made above; only the mid ones here
        f.box("kiosk_mullion", M["white"], lx, (y0 + y1) / 2.0, (z0 + z1) / 2.0, 5.0, 5.0, z1 - z0)
    # glass between the mullions, 1 cm inside the frame at top and bottom
    for ly in (y0, y1):
        for i in range(3):
            a = xs[i] + 2.5
            b = xs[i + 1] - 2.5
            f.box("kiosk_glass", M["glass"], (a + b) / 2.0, ly, (z0 + z1) / 2.0, b - a, 1.2, z1 - z0 - 2.0)
    for lx in (x0, x1):
        for (a, b) in ((y0 + 2.5, y0 + (y1 - y0) / 2.0 - 2.5), (y0 + (y1 - y0) / 2.0 + 2.5, y1 - 2.5)):
            f.box("kiosk_glass", M["glass"], lx, (a + b) / 2.0, (z0 + z1) / 2.0, 1.2, b - a, z1 - z0 - 2.0)
    # header band closing the top of the walls into the roof
    for (a, b, c, d) in ((x0 - 2.5, x1 + 2.5, y0 - 2.5, y0 + 2.5), (x0 - 2.5, x1 + 2.5, y1 - 2.5, y1 + 2.5),
                        (x0 - 2.5, x0 + 2.5, y0 - 2.5, y1 + 2.5), (x1 - 2.5, x1 + 2.5, y0 - 2.5, y1 + 2.5)):
        f.slab("kiosk_header", M["edge"], a, b, c, d, 222.0, 228.0)
    # sliding glass door in front of the +x wall, 0.1 cm clear of it, with a handle and a threshold
    f.box("kiosk_door", M["dglass"], x1 + 3.4, 0.0, 114.0, 1.6, 86.0, 208.0)
    f.box("kiosk_door_frame", M["steel"], x1 + 3.4, -45.0, 114.0, 2.0, 4.0, 212.0)
    f.box("kiosk_door_frame", M["steel"], x1 + 3.4, 45.0, 114.0, 2.0, 4.0, 212.0)
    f.box("kiosk_handle", M["steel"], x1 + 5.2, -30.0, 112.0, 2.2, 2.2, 44.0)
    f.box("kiosk_threshold", M["stone"], x1 + 6.0, 0.0, 2.0, 12.0, 100.0, 4.0)
    # roof: white slab, dark fascia hanging below its edge, a lit cove and a lit ceiling embedded in it
    f.slab("kiosk_roof", M["white"], x0 - 45.0, x1 + 45.0, y0 - 45.0, y1 + 45.0, 227.0, 243.0)
    for (a, b, c, d) in ((x0 - 45.0, x1 + 45.0, y0 - 45.0, y0 - 41.0), (x0 - 45.0, x1 + 45.0, y1 + 41.0, y1 + 45.0),
                        (x0 - 45.0, x0 - 41.0, y0 - 45.0, y1 + 45.0), (x1 + 41.0, x1 + 45.0, y0 - 45.0, y1 + 45.0)):
        f.slab("kiosk_fascia", M["edge"], a, b, c, d, 221.0, 228.0)
    f.slab("kiosk_cove", M["led"], x0 - 32.0, x1 + 32.0, y0 - 32.0, y0 - 30.0, 225.0, 228.0)
    f.slab("kiosk_cove", M["led"], x0 - 32.0, x1 + 32.0, y1 + 30.0, y1 + 32.0, 225.0, 228.0)
    f.slab("kiosk_cove", M["led"], x0 - 32.0, x0 - 30.0, y0 - 32.0, y1 + 32.0, 225.0, 228.0)
    f.slab("kiosk_cove", M["led"], x1 + 30.0, x1 + 32.0, y0 - 32.0, y1 + 32.0, 225.0, 228.0)
    # interior: counter along -y, a dark kick at its base, a white top, a screen, a shelf, a bench on +y
    f.box("kiosk_counter", M["edge"], cx, y0 + 34.0, 55.0, 300.0, 56.0, 102.0)
    f.box("kiosk_counter_kick", M["black"], cx, y0 + 34.0, 9.0, 304.0, 60.0, 10.0)
    f.box("kiosk_counter_top", M["white"], cx, y0 + 34.0, 107.0, 312.0, 64.0, 5.0)
    f.box("kiosk_screen_frame", M["edge"], cx - 60.0, y0 + 46.0, 138.0, 76.0, 2.6, 48.0, pitch=-8.0)
    f.box("kiosk_screen", M["screen"], cx - 60.0, y0 + 47.6, 138.0, 70.0, 2.0, 42.0, pitch=-8.0)
    f.box("kiosk_shelf", M["white"], cx + 70.0, y0 + 12.0, 170.0, 120.0, 18.0, 4.0)
    f.box("kiosk_bench", M["cushion"], cx - 10.0, y1 - 30.0, 46.0, 220.0, 40.0, 8.0)
    f.box("kiosk_bench_back", M["cushion"], cx - 10.0, y1 - 8.0, 72.0, 220.0, 8.0, 48.0, pitch=6.0)
    for sx in (cx - 100.0, cx + 80.0):
        f.box("kiosk_bench_leg", M["edge"], sx, y1 - 30.0, 23.0, 5.0, 34.0, 46.0)
    f.box("kiosk_ceiling", M["bulb"], cx, 0.0, 226.0, 300.0, 160.0, 4.0)
    # blade sign over the door, its lower edge sunk into the roof edge
    f.box("kiosk_sign", M["edge"], x1 + 20.0, 0.0, 258.0, 6.0, 210.0, 40.0)
    f.box("kiosk_sign_led", M["led"], x1 + 23.5, 0.0, 240.0, 1.0, 196.0, 1.6)
    f.text(f"{tag}_kiosk", "TICKETS", x1 + 24.0, 0.0, 258.0, 0.0, 12.0, AMBER_TEXT)
    count("kiosks")


def canopy(f, M):
    """A waiting canopy on six posts with two facing benches and a low table."""
    x0, x1, y0, y1 = -500.0, 100.0, -300.0, 300.0
    zr = 248.0
    for lx in (x0 + 40.0, (x0 + x1) / 2.0, x1 - 40.0):
        for ly in (y0 + 25.0, y1 - 25.0):
            f.box("canopy_post", M["white"], lx, ly, zr / 2.0, 7.0, 7.0, zr)
            f.cyl("canopy_foot", M["steel"], lx, ly, 0.0, 3.0, 10.0)
    f.slab("canopy_roof", M["white"], x0, x1, y0, y1, zr, zr + 14.0)
    for (a, b, c, d) in ((x0, x1, y0, y0 + 4.0), (x0, x1, y1 - 4.0, y1),
                        (x0, x0 + 4.0, y0, y1), (x1 - 4.0, x1, y0, y1)):
        f.slab("canopy_fascia", M["edge"], a, b, c, d, zr - 6.0, zr + 2.0)
    f.slab("canopy_led", M["led"], x0 + 60.0, x1 - 60.0, -1.0, 1.0, zr - 4.0, zr + 1.0)
    for ly, face in ((-150.0, 1.0), (150.0, -1.0)):
        f.box("wait_bench_base", M["edge"], -200.0, ly, 20.0, 200.0, 46.0, 40.0)
        f.box("wait_bench_seat", M["cushion"], -200.0, ly, 43.0, 204.0, 50.0, 7.0)
        f.box("wait_bench_back", M["cushion"], -200.0, ly + 26.0 * face, 70.0, 204.0, 8.0, 48.0, pitch=7.0 * face)
        for sx in (-90.0, 90.0):
            f.box("wait_bench_leg", M["steel"], -200.0 + sx, ly, 9.0, 5.0, 40.0, 18.0)
    f.box("wait_table_top", M["white"], -200.0, 0.0, 42.0, 130.0, 64.0, 4.0)
    f.box("wait_table_edge", M["steel"], -200.0, 0.0, 39.5, 134.0, 68.0, 1.5)
    f.cyl("wait_table_stem", M["steel"], -200.0, 0.0, 2.0, 39.5, 3.5)
    f.cyl("wait_table_foot", M["edge"], -200.0, 0.0, 0.0, 4.0, 26.0)
    count("canopies")


def name_pylon(f, M, tag, name):
    """The lit stop-name pylon with a route board, facing -x (the boarding area)."""
    lx = 1050.0
    for ly in (-70.0, 70.0):
        f.box("pylon_post", M["steel"], lx, ly, 158.0, 10.0, 10.0, 316.0)
        f.cyl("pylon_base", M["edge"], lx, ly, 0.0, 4.0, 16.0)
    f.box("pylon_panel", M["edge"], lx, 0.0, 268.0, 8.0, 200.0, 96.0)
    # white frame strips round the -x face of the panel
    f.box("pylon_frame", M["white"], lx - 4.8, 0.0, 318.0, 1.6, 208.0, 4.0)
    f.box("pylon_frame", M["white"], lx - 4.8, 0.0, 218.0, 1.6, 208.0, 4.0)
    f.box("pylon_frame", M["white"], lx - 4.8, -102.0, 268.0, 1.6, 4.0, 104.0)
    f.box("pylon_frame", M["white"], lx - 4.8, 102.0, 268.0, 1.6, 4.0, 104.0)
    f.box("pylon_led", M["led"], lx - 4.4, 0.0, 215.0, 1.0, 190.0, 2.0)
    f.text(f"{tag}_name", name, lx - 7.0, 0.0, 274.0, 180.0, 14.0, WHITE_TEXT)
    # route board below: a dark panel with the line and its headway
    f.box("route_board", M["edge"], lx, 0.0, 178.0, 6.0, 170.0, 60.0)
    f.box("route_board_face", M["dglass"], lx - 3.8, 0.0, 178.0, 1.0, 160.0, 52.0)
    f.text(f"{tag}_line", "BAY LINE 1", lx - 5.2, 0.0, 189.0, 180.0, 7.0, AMBER_TEXT)
    f.text(f"{tag}_route", "EVERY 10 MIN  -  DAWN TO MIDNIGHT", lx - 5.2, 0.0, 169.0, 180.0, 4.6, WHITE_TEXT)
    count("pylons")


def dock_lamp(f, M, lx, ly, tall=False):
    if tall:
        f.cyl("lamp_pole", M["steel"], lx, ly, 0.0, 320.0, 3.5)
        f.cyl("lamp_collar", M["edge"], lx, ly, 300.0, 308.0, 5.0)
        f.ell("lamp_globe", M["bulb"], lx, ly, 330.0, 17.0, 17.0, 19.0)
        f.cyl("lamp_cap", M["edge"], lx, ly, 349.0, 353.0, 8.0)
        count("tall_lamps")
    else:
        f.cyl("bollard", M["edge"], lx, ly, 0.0, 88.0, 9.0)
        f.cyl("bollard_band", M["led"], lx, ly, 70.0, 80.0, 9.2)
        f.cyl("bollard_cap", M["steel"], lx, ly, 88.0, 92.0, 9.5)
        count("bollards")


def planter_palm(f, M, G, lx, ly, yaw):
    rs = 55.0 / 61.0
    f.mesh("round_planter", MESH_PATHS["planter"], None,
           xform(*f.w(lx, ly), f.oz, f.yaw, 0.0, rs, rs, rs))
    f.cyl("palm_soil", M["soil"], lx, ly, 45.0 * rs, 47.0, 49.0)
    x, y = f.w(lx, ly)
    f.b.mesh("palm", MESH_PATHS["palm"], None, xform(x, y, f.oz + 46.0, yaw, 0.0, 0.5, 0.5, 0.5))
    count("palms")


def planter_box(f, M, G, lx, ly):
    f.box("planter_wall", M["stone"], lx, ly, 25.0, 70.0, 70.0, 50.0)
    f.box("planter_coping", M["white"], lx, ly - 34.0, 51.0, 74.0, 6.0, 6.0)
    f.box("planter_coping", M["white"], lx, ly + 34.0, 51.0, 74.0, 6.0, 6.0)
    f.box("planter_coping", M["white"], lx - 34.0, ly, 51.0, 6.0, 62.0, 6.0)
    f.box("planter_coping", M["white"], lx + 34.0, ly, 51.0, 6.0, 62.0, 6.0)
    f.box("planter_soil", M["soil"], lx, ly, 50.0, 62.0, 62.0, 4.0)
    x, y = f.w(lx, ly)
    f.b.mesh("shrub", MESH_PATHS["shrub"], None, xform(x, y, f.oz + 52.0, f.yaw, 0.0, 0.55, 0.55, 0.55))
    count("planters")


def build_dock(f, M, G, tag, name):
    """The pontoon, piles, rails, kiosk, canopy, pylon, lamps and planters."""
    L2, W2 = DOCK_L / 2.0, DOCK_W / 2.0
    # deck: light composite field inside a dark edge band, both top DECK; the field is laid in six
    # panels with recessed expansion joints between them (a strip inside one solid slab would be hidden)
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
    # a warm LED line under both long edges, lighting the water
    f.slab("deck_led", M["led"], -L2 + 60.0, L2 - 60.0, -W2 + 1.0, -W2 + 3.0, -16.0, -13.0)
    f.slab("deck_led", M["led"], -L2 + 60.0, L2 - 60.0, W2 - 3.0, W2 - 1.0, -16.0, -13.0)
    # floats: five dark pontoon boxes under the deck, just into the water
    n = 5
    seg = (DOCK_L - 120.0) / n
    for i in range(n):
        x0 = -L2 + 60.0 + i * seg
        f.slab("float", M["edge"], x0 + 6.0, x0 + seg - 6.0, -W2 + 70.0, W2 - 70.0, -75.0, -13.0)
        f.slab("float_beam", M["edge"], x0 + seg / 2.0 - 20.0, x0 + seg / 2.0 + 20.0,
               -W2 + 70.0, W2 - 70.0, -70.0, -60.0)
    # rub strake along both long edges
    for ly0, ly1 in ((-W2 - 5.0, -W2 + 2.0), (W2 - 2.0, W2 + 5.0)):
        f.slab("rub_strake", M["edge"], -L2, L2, ly0, ly1, -36.0, -18.0)
    f.slab("rub_strake", M["edge"], -L2 - 5.0, -L2 + 2.0, -W2, W2, -36.0, -18.0)
    f.slab("rub_strake", M["edge"], L2 - 2.0, L2 + 5.0, -W2, W2, -36.0, -18.0)
    # piles: four corners plus two mid stations on each side, steel with a wet band and a cap
    for px in (-L2 + 70.0, 0.0, L2 - 70.0):
        for py in (-W2 + 30.0, W2 - 30.0):
            mooring_pile(f, M, px, py)
    # rails: around the ends and the stretches of the +y side clear of the moored boat
    rail_run(f, M, (-L2 + 30.0, -W2 + 24.0), (-L2 + 30.0, W2 - 24.0), 0.0)
    rail_run(f, M, (L2 - 30.0, -W2 + 24.0), (L2 - 30.0, W2 - 24.0), 0.0)
    rail_run(f, M, (-L2 + 30.0, W2 - 24.0), (-620.0, W2 - 24.0), 0.0, skip_first=True)
    rail_run(f, M, (L2 - 30.0, W2 - 24.0), (620.0, W2 - 24.0), 0.0, skip_first=True)
    # cleats and fenders along the open boarding edges (the -y edge is the working side)
    for lx in CLEATS_S:
        cleat(f, M, lx, -W2 + 16.0, -1.0)
        fender(f, M, lx + 40.0, -W2 - 15.0, -1.0)
    for lx in CLEATS_N:
        cleat(f, M, lx, W2 - 16.0, 1.0)
        fender(f, M, lx + 40.0, W2 + 15.0, 1.0)
    for lx in (BERTH[0], BERTH[1]):
        board_steps(f, M, lx, -1.0)
    board_steps(f, M, 0.0, 1.0)
    # a life-ring cabinet hung mid-run on each end rail, clear of the corner posts
    life_ring_cabinet(f, M, -L2 + 30.0, 0.0)
    life_ring_cabinet(f, M, L2 - 30.0, 0.0)
    # kiosk, canopy, pylon, lamps, planters
    kiosk(f, M, tag)
    canopy(f, M)
    name_pylon(f, M, tag, name)
    for lx, ly in ((-1180.0, -W2 + 44.0), (-1180.0, W2 - 44.0), (1180.0, -W2 + 44.0), (1180.0, W2 - 44.0)):
        dock_lamp(f, M, lx, ly)
    for lx, ly in ((-560.0, -W2 + 60.0), (-560.0, W2 - 60.0)):
        dock_lamp(f, M, lx, ly, tall=True)
    planter_palm(f, M, G, -830.0, -W2 + 110.0, 20.0)
    planter_palm(f, M, G, -830.0, W2 - 110.0, 160.0)
    planter_box(f, M, G, 400.0, W2 - 70.0)
    planter_box(f, M, G, 700.0, W2 - 70.0)
    for lx in (-300.0, 320.0):
        power_pedestal(f, M, lx, -W2 + 48.0)
    power_pedestal(f, M, 980.0, W2 - 48.0)
    litter_bin(f, M, 880.0, -W2 + 55.0)
    # a fire cabinet on the outside of the kiosk's bay-side wall
    f.box("fire_cabinet", M["navred"], -900.0, -146.0, 66.0, 44.0, 14.0, 52.0)
    f.box("fire_cabinet_face", M["white"], -900.0, -154.0, 66.0, 36.0, 1.0, 44.0)
    # lights: kiosk, canopy, pylon (warm, shadowless)
    for label, lx, ly, lz, inten, rad in (
            ("kiosk", -830.0, 0.0, 220.0, 600.0, 700.0),
            ("canopy", -200.0, 0.0, 240.0, 500.0, 600.0),
            ("pylon", 1030.0, 0.0, 240.0, 300.0, 450.0)):
        x, y = f.w(lx, ly)
        LIGHT_Q.append((f"{tag}_{label}", x, y, f.oz + lz, inten, rad))
    count("docks")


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
    """True when the whole footprint is over the bay's water: inside one of city_clear's water
    rectangles (the water surface only spans the bay) and with no traced ground above the water
    line (the channel slopes are dry land inside that rectangle)."""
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


def spot_ok(nx, ny, x0, x1, y0, y1, channel=False):
    """River Walk keep-out, port search water, far-shore slabs and (channel stops) the shipping lane."""
    for dx in (x0, nx, x1):
        for dy in (y0, ny, y1):
            if RWK.rw_keepout(dx, dy):
                return False, f"inside the River Walk keep-out at ({dx:.0f},{dy:.0f})"
    box = (x0, x1, y0, y1)
    if rects_overlap(box, PORT_EXCL):
        return False, "inside the port search water (job 61)"
    if rects_overlap(box, FAR_E) or rects_overlap(box, FAR_N):
        return False, "inside the far-shore slab water"
    if channel:
        hdg = math.degrees(math.atan2(ny, nx)) % 360.0
        off = abs((hdg - HC + 180.0) % 360.0 - 180.0)
        if off < LANE_HALF + 1.0:
            return False, f"{off:.1f} deg off the channel centreline: inside the shipping lane"
    return True, "clear of the keep-out, the port and the far shore"


def build_stop(b, M, G, clear, tag, name, cx, cy, yaw, n_boats, channel=False):
    """One stop: check the whole footprint, build the dock and its boats, claim the footprint."""
    f = Frame(b, cx, cy, DECK, yaw)
    x0, x1, y0, y1 = f.aabb(-DOCK_L / 2.0 - 100.0, DOCK_L / 2.0 + 100.0, -DOCK_W / 2.0 - 700.0,
                           DOCK_W / 2.0 + 700.0)
    what = f"stop {name} at ({cx:.0f},{cy:.0f})"
    ok, why = spot_ok(cx, cy, x0, x1, y0, y1, channel)
    if not ok:
        log(f"skip {what}: {why}")
        return False
    ok, why = open_water(x0, x1, y0, y1)
    if not ok:
        log(f"skip {what}: {why}")
        return False
    if not clear.is_clear(x0, x1, y0, y1, WZ - 250.0, DECK + 700.0, margin=MARGIN, what=what):
        return False
    build_dock(f, M, G, tag, name)
    # boats along the -y boarding edge and one on +y
    places = [(BERTH[i], -1.0) for i in range(min(2, n_boats))]
    if n_boats >= 3:
        places.append((0.0, 1.0))
    for lx, side in places:
        ly = side * (DOCK_W / 2.0 + BOAT_GAP + (BOAT_L / 3.0) / 2.0)
        bx, by = f.w(lx, ly)
        number = STAT.get("taxi_boats", 0) + 1
        build_boat(b, M, G, f"{tag}_b{number}", bx, by, yaw + 180.0 if side < 0 else yaw, BOAT_L, number)
        # spring lines from the hull cleats to the dock cleats
        for t in (0.10, 0.36):
            lxl = -BOAT_L / 2.0 + t * BOAT_L
            hb = 0.84 * half_beam(t, BOAT_L / 3.0)
            if side < 0:
                px, py = lx - lxl, ly + hb
                anchor = min(CLEATS_S, key=lambda c: abs(c - px))
            else:
                px, py = lx + lxl, ly - hb
                anchor = min(CLEATS_N, key=lambda c: abs(c - px))
            if abs(anchor - px) <= 420.0:
                mooring_line(f, M, px, py, deck_z(t, BOAT_L) + 5.0, anchor,
                             side * (DOCK_W / 2.0 - 16.0))
    clear.claim(x0, x1, y0, y1, WZ - 250.0, DECK + 700.0)
    count("stops")
    log(f"{name}: built at ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}, {n_boats} taxi boats")
    return True


STOPS = (
    # tag, name, x, y, yaw, boats, channel
    ("harbour", "HARBOUR STEPS", 8600.0, 4600.0, 0.0, 3, False),
    ("bayfront", "BAYFRONT LANDING", 8200.0, -7600.0, 0.0, 3, False),
    ("north", "NORTH BASIN", 7800.0, 16000.0, 90.0, 3, False),
)
CHANNEL_STOPS = (
    ("reach", "CHANNEL REACH", -1.0, 2),
    ("row", "MANSION ROW", 1.0, 2),
)
NUDGE = ((0.0, 0.0), (450.0, 0.0), (-450.0, 0.0), (0.0, 450.0), (0.0, -450.0))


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
    global WORLD, WATER_IGNORE, CLEAR
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    WATER_IGNORE = [a for a in ea.get_all_level_actors() if "water" in a.get_actor_label().lower()]
    log(f"water surfaces ignored by the seabed traces: {len(WATER_IGNORE)}")
    # every asset is loaded and checked before anything is destroyed
    M = build_materials()
    G = load_meshes()
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors (earlier run)")
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    made = 0
    for tag, name, cx, cy, yaw, boats, channel in STOPS:
        for dx, dy in NUDGE:
            if build_stop(b, M, G, CLEAR, tag, name, cx + dx, cy + dy, yaw, boats, channel):
                made += 1
                break
    for tag, name, side, boats in CHANNEL_STOPS:
        done = False
        for r in CH_RADII:
            for off in CH_OFFS:
                a = math.radians(HC + side * off)
                x, y = r * math.cos(a), r * math.sin(a)
                if build_stop(b, M, G, CLEAR, tag, name, x, y, HC, boats, True):
                    done = True
                    made += 1
                    break
            if done:
                break
        if not done:
            log(f"{name}: no clear water on the channel slope (radii {CH_RADII[0]:.0f}..{CH_RADII[-1]:.0f}, "
                f"{CH_OFFS[0]}..{CH_OFFS[-1]} deg off the centreline)")
    b.flush()
    spawn_texts()
    spawn_lights()
    log(f"made {made} of {len(STOPS) + len(CHANNEL_STOPS)} water taxi stops")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_water_taxis")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[pwtx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
