"""1109. par_dhow_cruise_docks (prefix pdcdx_, folder City/Paradise/DhowDocks).

Job (unreal/Jobs/SWARM.md table row 1109, word for word): "Dhow cruise docks: Dubai wooden
dhow dinner boats moored at lantern-lit docks | pdcdx_ | City/Paradise/DhowDocks | | open".

What it builds (three lantern-lit timber dhow cruise docks in open bay water, additions
only, each spot checked whole and skipped with a log line when blocked):
- A timber pier per site: plank deck on round piles with cap beams, a darker edge band,
  recessed plank joints, mooring bollards and cleats on the berth edges, steel rails on
  the outer edges with open boarding gaps, hanging fenders, a berth power pedestal, a
  litter bin and a life-ring cabinet.
- A boarding gate arch with the site name board, two hanging lanterns and a warm light;
  a ticket hut with a counter, a lit route board, a bench, a deep-overhang roof with a
  lit cove; waiting benches and stone planters with clipped topiary balls.
- Lantern posts along both deck edges: a timber post, a curved arm, a hanging amber
  lantern (emissive) and two warm point lights per site; the rest of the glow is emissive
  only so the night cost stays low.
- Three wooden dinner dhows per site moored parallel to the pier: a planked hull with
  raked stem and transom stern, a deck with rails, a stern cabin with a lit window band,
  a canvas canopy over the dining deck on four posts with a valance and sagging string
  lights, round dinner tables with white cloths, stools and lantern centrepieces, a
  buffet counter by the cabin, a raked mast with a lateen yard and a furled sail, rope
  coils, a windlass, bow and stern lanterns, red (+y) / green (-y) nav lights as on
  out_ship.py, fenders on the dock side, spring lines to the dock bollards, boarding
  planks with rope handrails, and the boat name on the transom.

Where: three sites in open bay water, clear of the marina berths, the port search water
(job 61), the far-shore slabs, the River Walk keep-out and the shipping lane (the centre
of the north-east sea channel cut heading 40 deg, half width 12 deg). PEARL QUAY
(15000, -14000), SPICE ROUTE (18000, -2000) and MOONLIGHT CREEK (26000, -26000); each is
nudged to the first clear spot. Standing height is the water surface WZ -3750
(tower_city_bay.WZ); every footprint corner is also traced down through the water to the
seabed, and a spot where the trace hits land above the water is skipped.

Clearance: city_clear.Clearance(own_prefix="pdcdx_", log=log, allow_water=True) - the job
floats, so the bay water is allowed, but every real obstacle still blocks. Every
footprint is claimed after it is built so later sites do not land on it.

Rules this script keeps: additions only; at the start it destroys only pdcdx_ actors and
nothing else; it never moves, hides or edits another job's actor; no people, no real
brands, invented names only; point lights cast no shadows; materials are reused from the
bay kits where they exist and the rest are made in /Game/City/Paradise/DhowDocks.

Run in the live editor (PC session only):  py "Scripts/par_dhow_cruise_docks.py"
Log: par_dhow_cruise_docks.txt next to this script. Never saves. Safe to re-run:
destroys every pdcdx_* actor first, then rebuilds.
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

P = "pdcdx_"
FOLDER = "City/Paradise/DhowDocks"
ASSETS = "/Game/City/Paradise/DhowDocks"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = -3750.0                  # water surface (tower_city_bay.WZ)
DECK = WZ + 60.0              # pier deck top, 60 cm over the water
MARGIN = 50.0                 # cm clearance margin around each site

HC = 40.0                     # ship-channel heading, degrees (city_ocean.HC)
LANE_HALF = 12.0              # channel cut half width (city_ocean.HW): the shipping lane

PORT_EXCL = (9000.0, 25000.0, 11000.0, 33000.0)   # port search water + margin (job 61)
FAR_E = (22900.0, 41100.0, -11100.0, 13100.0)     # far-shore east slab + apron + margin
FAR_N = (-5100.0, 10100.0, 22900.0, 41100.0)      # far-shore north slab + apron + margin

DOCK_L = 3000.0               # pier deck length
DOCK_W = 700.0                # pier deck width
BOAT_L = 2200.0               # dhow hull length
BOAT_B = 560.0                # dhow hull beam
BOAT_GAP = 90.0               # fender gap between hull and pier edge
BERTH = (-750.0, 750.0)       # boat centres along the -y berth edge

L = []
STAT = {}
TEXT_Q = []                  # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []                 # (label, x, y, z, intensity, radius)
WORLD = None
WATER_IGNORE = []            # the bay's water planes: traces look through them to the seabed
CLEAR = None


def log(msg):
    L.append(str(msg))
    print("[pdcdx] " + str(msg))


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


NO_SHADOW = ("bulb", "led", "lens", "glow", "screen", "glass", "nav", "strip", "flag", "lantern")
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
        stainless tube instead of square bars. Pitch 90 lays it along local x."""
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

    def light(self, label, lx, ly, lz, intensity, radius):
        x, y = self.w(lx, ly)
        LIGHT_Q.append((label, x, y, self.oz + lz, intensity, radius))

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


WHITE_TEXT = unreal.Color(r=244, g=246, b=250, a=255)
AMBER_TEXT = unreal.Color(r=255, g=206, b=150, a=255)


# ------------------------------------------------------------------ materials
# key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "deck": ("/Game/Bay/MI_Bay_PaveLight", "M_Pdcd_Deck", (0.56, 0.57, 0.58), 0.75, 0.0, 0.0),
    "stone": ("/Game/Bay/MI_Bay_StoneWhite", "M_Pdcd_Stone", (0.80, 0.80, 0.78), 0.40, 0.0, 0.0),
    "steel": ("/Game/Bay/M_Bay_Steel", "M_Pdcd_Steel", (0.60, 0.61, 0.62), 0.30, 1.0, 0.0),
    "stainless": ("/Game/Bay/BoatsDetail/M_Boatd_Stainless", "M_Pdcd_Stainless",
                  (0.62, 0.63, 0.65), 0.25, 1.0, 0.0),
    "white": ("/Game/Bay/M_Bay_BoatWhite", "M_Pdcd_White", (0.86, 0.87, 0.87), 0.30, 0.0, 0.0),
    "glass": ("/Game/Bay/M_Bay_BoatGlass", "M_Pdcd_Glass", (0.02, 0.035, 0.06), 0.05, 0.3, 0.0),
    "dglass": ("/Game/Bay/MI_Bay_DarkGlass", "M_Pdcd_DarkGlass", (0.02, 0.03, 0.04), 0.10, 0.2, 0.0),
    "antifoul": ("/Game/Bay/BoatsDetail/M_Boatd_Antifoul", "M_Pdcd_Antifoul",
                 (0.012, 0.016, 0.03), 0.6, 0.0, 0.0),
    "bulb": ("/Game/City/StreetLife/M_Lifex_BulbWarm", "M_Pdcd_Bulb", (1.0, 0.75, 0.45), 0.40, 0.0, 12.0),
    "black": ("/Game/Materials/Exterior/M_Ext_Black", "M_Pdcd_Black", (0.010, 0.010, 0.012), 0.50, 0.0, 0.0),
    "leaf": ("/Game/Bay/M_Bay_Leaf", "M_Pdcd_Leaf", (0.04, 0.08, 0.03), 0.70, 0.0, 0.0),
    "timber": (None, "M_Pdcd_Timber", (0.36, 0.23, 0.12), 0.80, 0.0, 0.0),
    "timberdark": (None, "M_Pdcd_TimberDark", (0.20, 0.12, 0.07), 0.85, 0.0, 0.0),
    "canvas": (None, "M_Pdcd_Canvas", (0.90, 0.85, 0.72), 0.90, 0.0, 0.0),
    "cloth": (None, "M_Pdcd_Cloth", (0.90, 0.89, 0.85), 0.90, 0.0, 0.0),
    "cushion": (None, "M_Pdcd_Cushion", (0.52, 0.10, 0.12), 0.90, 0.0, 0.0),
    "rope": (None, "M_Pdcd_Rope", (0.55, 0.48, 0.35), 0.95, 0.0, 0.0),
    "sail": (None, "M_Pdcd_Sail", (0.84, 0.79, 0.66), 0.90, 0.0, 0.0),
    "lantern": (None, "M_Pdcd_Lantern", (1.0, 0.55, 0.20), 0.50, 0.0, 8.0),
    "led": (None, "M_Pdcd_Led", (1.0, 0.62, 0.30), 0.50, 0.0, 10.0),
    "screen": (None, "M_Pdcd_Screen", (0.25, 0.60, 0.85), 0.30, 0.0, 4.0),
    "navred": (None, "M_Pdcd_NavRed", (0.90, 0.05, 0.03), 0.30, 0.0, 6.0),
    "navgreen": (None, "M_Pdcd_NavGreen", (0.05, 0.80, 0.20), 0.30, 0.0, 6.0),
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
    log(f"materials: {reused} reused, {made} made in {ASSETS}")
    return M


# ------------------------------------------------------------------ small dock parts (pier frame, oz = DECK)
def pier_pile(f, M, lx, ly):
    """A round timber pile with a cap beam seat, driven 14 m under the deck."""
    f.cyl("pile", M["timberdark"], lx, ly, -1400.0, -30.0, 20.0)


def bollard(f, M, lx, ly):
    """A mooring bollard: two posts and a cap bar."""
    for dx in (-22.0, 22.0):
        f.cyl("bollard", M["black"], lx + dx, ly, 0.0, 55.0, 9.0)
    f.box("bollard_cap", M["black"], lx, ly, 58.0, 70.0, 16.0, 8.0)
    f.box("bollard_base", M["black"], lx, ly, 4.0, 80.0, 40.0, 8.0)


def cleat(f, M, lx, ly):
    """A small deck cleat for the spring lines."""
    f.box("cleat_base", M["steel"], lx, ly, 3.0, 34.0, 12.0, 6.0)
    f.box("cleat_horn", M["steel"], lx, ly, 10.0, 30.0, 8.0, 6.0)


def fender(f, M, lx, ly):
    """A hanging rope fender on the berth edge."""
    f.cyl("fender", M["rope"], lx, ly, -150.0, -30.0, 22.0)
    f.box("fender_strap", M["timberdark"], lx, ly, -24.0, 10.0, 10.0, 14.0)


def rail_run(f, M, lx0, lx1, ly, z0=0.0, top=100.0, step=150.0):
    """Timber posts with a double stainless tube rail along the pier edge."""
    n = max(1, int(round(abs(lx1 - lx0) / step)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n
        f.box("rail_post", M["timberdark"], lx, ly, z0 + top / 2.0, 10.0, 10.0, top)
    f.tube("rail_top", M["stainless"], (lx0, ly, z0 + top), (lx1, ly, z0 + top), 4.0)
    f.tube("rail_mid", M["stainless"], (lx0, ly, z0 + top * 0.55), (lx1, ly, z0 + top * 0.55), 3.0)


def lantern_post(f, M, tag, lx, ly):
    """A timber lantern post: post, curved arm, hanging amber lantern."""
    f.cyl("lamp_post", M["timberdark"], lx, ly, 0.0, 270.0, 9.0)
    f.box("lamp_collar", M["black"], lx, ly, 30.0, 22.0, 22.0, 10.0)
    f.rod("lamp_arm", M["timberdark"], (lx, ly, 262.0), (lx + 55.0, ly, 292.0), 7.0)
    f.box("lamp_cap", M["black"], lx + 55.0, ly, 288.0, 26.0, 26.0, 6.0)
    f.box("lamp_glass", M["lantern"], lx + 55.0, ly, 268.0, 18.0, 18.0, 34.0)
    f.box("lamp_base", M["black"], lx + 55.0, ly, 248.0, 22.0, 22.0, 5.0)
    f.rod("lamp_chain", M["black"], (lx + 55.0, ly, 292.0), (lx + 55.0, ly, 285.0), 3.0)


def power_pedestal(f, M, lx, ly):
    """A berth power pedestal with a lit meter face."""
    f.box("power_body", M["steel"], lx, ly, 45.0, 30.0, 24.0, 90.0)
    f.box("power_face", M["screen"], lx, ly + 13.0, 70.0, 20.0, 2.0, 26.0)
    f.box("power_cap", M["black"], lx, ly, 93.0, 34.0, 28.0, 6.0)


def litter_bin(f, M, lx, ly):
    """A slatted litter bin."""
    f.cyl("bin_body", M["timberdark"], lx, ly, 0.0, 70.0, 26.0)
    f.cyl("bin_rim", M["black"], lx, ly, 70.0, 76.0, 27.0)
    f.box("bin_slot", M["black"], lx, ly, 60.0, 30.0, 54.0, 8.0)


def life_ring_cabinet(f, M, lx, ly, yaw=0.0):
    """A life-ring cabinet on the end rail: box, glass front, orange ring."""
    f.box("ring_box", M["white"], lx, ly, 130.0, 70.0, 20.0, 70.0, yaw=yaw)
    f.box("ring_glass", M["glass"], lx, ly, 130.0, 60.0, 3.0, 60.0, yaw=yaw)
    f.ell("ring_donut", M["cushion"], lx, ly, 130.0, 22.0, 8.0, 22.0, yaw=yaw)


def bench(f, M, lx, ly, yaw=0.0):
    """A timber waiting bench with iron ends."""
    for dx in (-80.0, 80.0):
        f.box("bench_end", M["black"], lx + dx, ly, 22.0, 8.0, 50.0, 44.0, yaw=yaw)
    f.box("bench_seat", M["timber"], lx, ly, 48.0, 190.0, 50.0, 8.0, yaw=yaw)
    f.box("bench_back", M["timber"], lx, ly - 24.0, 78.0, 190.0, 8.0, 40.0, yaw=yaw)


def planter_topiary(f, M, lx, ly):
    """A square stone planter with a clipped topiary ball."""
    f.box("planter", M["stone"], lx, ly, 25.0, 90.0, 90.0, 50.0)
    f.box("planter_soil", M["black"], lx, ly, 52.0, 78.0, 78.0, 6.0)
    f.ell("topiary", M["leaf"], lx, ly, 120.0, 42.0, 42.0, 48.0)
    f.cyl("topiary_trunk", M["timberdark"], lx, ly, 55.0, 95.0, 5.0)


def mooring_line(f, M, a, b):
    """A sagging rope from point a to point b (each (lx, ly, lz)), dipped mid-span."""
    mx, my, mz = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, min(a[2], b[2]) - 45.0
    f.rod("mooring", M["rope"], a, (mx, my, mz), 4.0)
    f.rod("mooring", M["rope"], (mx, my, mz), b, 4.0)


def sag_lights(f, M, ax, ay, az, bx, by, bz, sag=45.0, step=130.0):
    """A festoon run: a dark wire sagging between two points with warm bulbs."""
    dx, dy, dz = bx - ax, by - ay, bz - az
    ln = math.sqrt(dx * dx + dy * dy)
    n = max(1, int(round(ln / step)))
    prev = None
    for i in range(n + 1):
        t = i / n
        px, py = ax + dx * t, ay + dy * t
        pz = az + dz * t - sag * 4.0 * t * (1.0 - t)
        if prev is not None:
            f.rod("festoon_wire", M["black"], prev, (px, py, pz), 2.0)
        f.ell("festoon_bulb", M["bulb"], px, py, pz - 8.0, 5.0, 5.0, 7.0)
        prev = (px, py, pz)


# ------------------------------------------------------------------ the dinner dhows (boat frame, oz = WZ)
def dinner_table(g, M, lx, ly, deck_top):
    """A round dinner table: white cloth, pedestal, three stools, lantern centrepiece."""
    g.cyl("table_cloth", M["cloth"], lx, ly, deck_top, deck_top + 74.0, 72.0)
    g.cyl("table_top", M["cloth"], lx, ly, deck_top + 74.0, deck_top + 80.0, 76.0)
    g.cyl("table_base", M["timberdark"], lx, ly, deck_top, deck_top + 20.0, 20.0)
    for k in range(3):
        a = math.radians(90.0 + k * 120.0)
        sx, sy = lx + 115.0 * math.cos(a), ly + 115.0 * math.sin(a)
        g.cyl("stool_seat", M["cushion"], sx, sy, deck_top + 40.0, deck_top + 48.0, 26.0)
        g.cyl("stool_leg", M["timberdark"], sx, sy, deck_top, deck_top + 40.0, 6.0)
    g.cyl("table_stem", M["black"], lx, ly, deck_top + 80.0, deck_top + 104.0, 4.0)
    g.box("table_lantern", M["lantern"], lx, ly, deck_top + 118.0, 14.0, 14.0, 26.0)
    g.box("table_lantern_cap", M["black"], lx, ly, deck_top + 133.0, 18.0, 18.0, 5.0)


def build_dhow(g, M, tag, name):
    """One wooden dinner dhow: planked hull, stern cabin, canopy dining deck, mast and yard."""
    L2, B2 = BOAT_L, BOAT_B
    # keel, bottom and antifoul band
    g.box("hull_keel", M["timberdark"], 0.0, 0.0, -190.0, L2 * 0.96, 34.0, 40.0)
    g.box("hull_bottom", M["antifoul"], 0.0, 0.0, -150.0, L2 * 0.94, B2 * 0.60, 50.0)
    # side strakes, flared outward
    for s in (-1.0, 1.0):
        g.box("hull_side", M["timber"], 0.0, s * (B2 / 2.0 - 20.0), -30.0,
              L2 * 0.94, 30.0, 250.0, roll=-s * 18.0)
        g.box("hull_rail_cap", M["timberdark"], 0.0, s * (B2 / 2.0 + 2.0), 105.0,
              L2 * 0.94, 44.0, 25.0)
    # bow taper: angled fore boxes converging on the stem
    for s in (-1.0, 1.0):
        g.box("hull_bow", M["timber"], 880.0, s * 150.0, -30.0, 640.0, 28.0, 230.0, yaw=-s * 30.0)
    g.tube("stem_post", M["timberdark"], (1000.0, 0.0, -120.0), (1180.0, 0.0, 200.0), 16.0)
    g.box("stem_head", M["timberdark"], 1185.0, 0.0, 210.0, 30.0, 30.0, 40.0)
    # transom stern with the boat name
    g.box("hull_transom", M["timber"], -1080.0, 0.0, -20.0, 30.0, B2 * 0.70, 240.0)
    g.text(f"{tag}_stern", name, -1098.0, 0.0, 40.0, -90.0, 42.0, AMBER_TEXT)
    # deck and bulwark rails
    g.box("deck", M["timber"], -40.0, 0.0, 60.0, 2000.0, 430.0, 25.0)
    for s in (-1.0, 1.0):
        for i in range(9):
            lx = -880.0 + i * 220.0
            if abs(lx) < 260.0:
                continue  # midship boarding gap for the gangplank
            g.box("bulwark_post", M["timberdark"], lx, s * 215.0, 170.0, 10.0, 10.0, 190.0)
        g.tube("bulwark_rail", M["timberdark"], (-990.0, s * 215.0, 265.0),
               (-260.0, s * 215.0, 265.0), 5.0)
        g.tube("bulwark_rail", M["timberdark"], (260.0, s * 215.0, 265.0),
               (990.0, s * 215.0, 265.0), 5.0)
        # rail lanterns every other bay
        for i in range(0, 9, 2):
            lx = -880.0 + i * 220.0
            if abs(lx) < 260.0:
                continue
            g.box("rail_lantern", M["lantern"], lx, s * 215.0, 295.0, 14.0, 14.0, 24.0)
            g.box("rail_lantern_cap", M["black"], lx, s * 215.0, 309.0, 18.0, 18.0, 5.0)
    # stern cabin with a lit window band and roof terrace rail
    g.box("cabin", M["timber"], -750.0, 0.0, 187.0, 380.0, 340.0, 230.0)
    for s in (-1.0, 1.0):
        g.box("cabin_window", M["dglass"], -750.0, s * 172.0, 210.0, 300.0, 4.0, 70.0)
    g.box("cabin_window_aft", M["dglass"], -942.0, 0.0, 210.0, 4.0, 260.0, 70.0)
    g.box("cabin_roof", M["timberdark"], -750.0, 0.0, 312.0, 420.0, 380.0, 20.0)
    g.tube("cabin_rail", M["stainless"], (-940.0, -180.0, 322.0), (-560.0, -180.0, 322.0), 3.0)
    g.tube("cabin_rail", M["stainless"], (-940.0, 180.0, 322.0), (-560.0, 180.0, 322.0), 3.0)
    # canopy over the dining deck on four posts, with a valance
    for px in (-450.0, 450.0):
        for py in (-200.0, 200.0):
            g.cyl("canopy_post", M["timberdark"], 150.0 + px, py, 72.0, 480.0, 11.0)
    g.box("canopy_roof", M["canvas"], 150.0, 0.0, 490.0, 1000.0, 460.0, 20.0)
    g.box("canopy_trim", M["timberdark"], 150.0, 0.0, 476.0, 1020.0, 480.0, 10.0)
    for s in (-1.0, 1.0):
        g.box("canopy_valance", M["cushion"], 150.0, s * 235.0, 440.0, 1000.0, 12.0, 60.0)
    g.box("canopy_valance_f", M["cushion"], 650.0, 0.0, 440.0, 12.0, 460.0, 60.0)
    # string lights sagging under the canopy
    for py in (-150.0, 0.0, 150.0):
        sag_lights(g, M, -330.0, py, 472.0, 630.0, py, 472.0, sag=40.0, step=120.0)
    # dinner tables and a buffet counter by the cabin
    for i, lx in enumerate((-150.0, 150.0, 450.0)):
        dinner_table(g, M, lx, 0.0, 72.0)
    g.box("buffet", M["timberdark"], -480.0, 0.0, 140.0, 120.0, 300.0, 90.0)
    g.box("buffet_top", M["white"], -480.0, 0.0, 188.0, 130.0, 310.0, 10.0)
    g.box("buffet_lamp", M["lantern"], -480.0, -100.0, 215.0, 14.0, 14.0, 26.0)
    g.box("buffet_lamp", M["lantern"], -480.0, 100.0, 215.0, 14.0, 14.0, 26.0)
    # raked mast, lateen yard and furled sail
    g.tube("mast", M["timberdark"], (600.0, 0.0, 72.0), (700.0, 0.0, 780.0), 16.0)
    g.tube("yard", M["timber"], (100.0, 0.0, 560.0), (1050.0, 0.0, 300.0), 11.0)
    g.box("furled_sail", M["sail"], 575.0, 0.0, 408.0, 950.0, 60.0, 44.0, pitch=15.4)
    for t in (0.2, 0.5, 0.8):
        lx = 100.0 + t * 950.0
        lz = 560.0 - t * 260.0 - 30.0
        g.box("sail_tie", M["rope"], lx, 0.0, lz, 8.0, 70.0, 52.0, pitch=15.4)
    # foredeck: windlass, rope coil, cargo crates and water jars
    g.box("windlass", M["timberdark"], 880.0, 0.0, 110.0, 90.0, 120.0, 60.0)
    g.cyl("rope_coil", M["rope"], 760.0, -120.0, 72.0, 110.0, 45.0)
    g.box("crate", M["timber"], 880.0, 120.0, 120.0, 90.0, 90.0, 90.0)
    g.cyl("jar", M["cushion"], 880.0, -140.0, 72.0, 150.0, 32.0)
    # bow and stern lamps, nav lights (red +y, green -y, as on out_ship.py)
    g.box("bow_lantern", M["lantern"], 1120.0, 0.0, 240.0, 16.0, 16.0, 30.0)
    g.box("stern_lamp", M["lantern"], -1095.0, 0.0, 330.0, 16.0, 16.0, 30.0)
    g.box("stern_lamp_post", M["black"], -1095.0, 0.0, 290.0, 6.0, 6.0, 60.0)
    g.ell("nav_red", M["navred"], 950.0, 230.0, 280.0, 8.0, 8.0, 8.0)
    g.ell("nav_green", M["navgreen"], 950.0, -230.0, 280.0, 8.0, 8.0, 8.0)
    g.ell("nav_white", M["bulb"], -1095.0, 0.0, 350.0, 8.0, 8.0, 8.0)
    count("dhows")


# ------------------------------------------------------------------ the pier (pier frame, oz = DECK)
def gate_arch(f, M, tag, name):
    """Boarding gate at the pier root: two posts, a beam, the site name board, lanterns."""
    for py in (-260.0, 260.0):
        f.box("gate_post", M["timberdark"], -1500.0, py, 200.0, 30.0, 30.0, 400.0)
        f.box("gate_foot", M["stone"], -1500.0, py, 25.0, 90.0, 90.0, 50.0)
        f.box("gate_lantern", M["lantern"], -1500.0, py, 330.0, 18.0, 18.0, 34.0)
        f.box("gate_lantern_cap", M["black"], -1500.0, py, 349.0, 24.0, 24.0, 6.0)
    f.box("gate_beam", M["timberdark"], -1500.0, 0.0, 420.0, 34.0, 560.0, 30.0)
    f.box("gate_board", M["timber"], -1500.0, 0.0, 360.0, 12.0, 440.0, 70.0)
    f.text(f"{tag}_gate", name, -1508.0, 0.0, 360.0, 180.0, 54.0, AMBER_TEXT)
    f.light(f"{tag}_gate", -1500.0, 0.0, 420.0, 900.0, 1400.0)


def ticket_hut(f, M, tag):
    """A timber ticket hut: counter front, route board, overhang roof with a lit cove."""
    hx, hy = -1150.0, 150.0
    # walls: back (+y), two sides, low front counter wall
    f.box("hut_back", M["timber"], hx, hy + 100.0, 120.0, 240.0, 16.0, 240.0)
    for dx in (-112.0, 112.0):
        f.box("hut_side", M["timber"], hx + dx, hy, 120.0, 16.0, 200.0, 240.0)
    f.box("hut_counter", M["timberdark"], hx, hy - 92.0, 105.0, 224.0, 24.0, 30.0)
    f.box("hut_counter_top", M["white"], hx, hy - 92.0, 122.0, 240.0, 40.0, 8.0)
    f.box("hut_floor", M["timberdark"], hx, hy, 8.0, 240.0, 220.0, 16.0)
    # roof with a deep overhang and a lit cove strip under it
    f.box("hut_roof", M["canvas"], hx, hy - 20.0, 270.0, 320.0, 320.0, 16.0)
    f.box("hut_roof_trim", M["timberdark"], hx, hy - 20.0, 260.0, 330.0, 330.0, 8.0)
    f.box("hut_cove", M["led"], hx, hy - 100.0, 258.0, 280.0, 8.0, 6.0)
    for dx in (-140.0, 140.0):
        f.box("hut_roof_post", M["timberdark"], hx + dx, hy - 160.0, 130.0, 12.0, 12.0, 260.0)
    # lit route board on the back wall, menu board by the counter
    f.box("hut_routes", M["screen"], hx, hy + 90.0, 150.0, 160.0, 4.0, 90.0)
    f.box("hut_menu", M["black"], hx + 150.0, hy - 60.0, 130.0, 60.0, 6.0, 80.0)
    f.box("hut_menu_face", M["screen"], hx + 150.0, hy - 63.0, 130.0, 50.0, 2.0, 66.0)
    bench(f, M, hx - 40.0, hy - 190.0, yaw=90.0)
    f.light(f"{tag}_hut", hx, hy - 60.0, 300.0, 700.0, 1100.0)


def build_pier(f, M, tag, name):
    """The timber pier: deck, piles, rails, lanterns, gate, hut and waiting furniture."""
    # deck slab, darker edge bands, plank joint strips
    f.box("pier_deck", M["timber"], 0.0, 0.0, -15.0, DOCK_L, DOCK_W, 30.0)
    for s in (-1.0, 1.0):
        f.box("pier_edge", M["timberdark"], 0.0, s * (DOCK_W / 2.0 - 12.0), -10.0,
              DOCK_L, 24.0, 40.0)
    lx = -DOCK_L / 2.0
    while lx <= DOCK_L / 2.0 + 1.0:
        f.box("pier_joint", M["timberdark"], lx, 0.0, 1.0, 3.0, DOCK_W, 2.0)
        lx += 150.0
    # piles in pairs with cap beams
    lx = -DOCK_L / 2.0
    while lx <= DOCK_L / 2.0 + 1.0:
        for s in (-1.0, 1.0):
            pier_pile(f, M, lx, s * (DOCK_W / 2.0 - 50.0))
        lx += 375.0
    lx = -DOCK_L / 2.0
    while lx <= DOCK_L / 2.0 + 1.0:
        f.box("pier_beam", M["timberdark"], lx, 0.0, -45.0, 30.0, DOCK_W - 60.0, 30.0)
        lx += 750.0
    # rails: +y edge with a boarding gap at midship, -y edge with gaps at the two berths
    for lx0, lx1 in ((-1500.0, -150.0), (150.0, 1500.0)):
        rail_run(f, M, lx0, lx1, DOCK_W / 2.0 - 8.0)
    for lx0, lx1 in ((-1500.0, -950.0), (-550.0, 550.0), (950.0, 1500.0)):
        rail_run(f, M, lx0, lx1, -(DOCK_W / 2.0 - 8.0))
    # end rails across both pier ends
    for ex in (-DOCK_L / 2.0 + 8.0, DOCK_L / 2.0 - 8.0):
        n = 5
        for i in range(n + 1):
            ly = -DOCK_W / 2.0 + DOCK_W * i / n
            f.box("rail_post", M["timberdark"], ex, ly, 50.0, 10.0, 10.0, 100.0)
        f.tube("rail_top", M["stainless"], (ex, -DOCK_W / 2.0, 100.0), (ex, DOCK_W / 2.0, 100.0), 4.0)
    # berth furniture on the -y edge: bollards, cleats, fenders, pedestals
    for lx in (-1250.0, -350.0, 350.0, 1250.0):
        bollard(f, M, lx, -(DOCK_W / 2.0 - 40.0))
    for lx in (-1000.0, -500.0, 500.0, 1000.0, -100.0, 100.0):
        cleat(f, M, lx, -(DOCK_W / 2.0 - 30.0))
    for lx in (-950.0, -750.0, -550.0, 550.0, 750.0, 950.0):
        fender(f, M, lx, -(DOCK_W / 2.0 + 6.0))
    for lx in (-200.0, 1100.0):
        bollard(f, M, lx, DOCK_W / 2.0 - 40.0)
        cleat(f, M, lx + 150.0, DOCK_W / 2.0 - 30.0)
    power_pedestal(f, M, -1050.0, DOCK_W / 2.0 - 60.0)
    power_pedestal(f, M, 1050.0, -(DOCK_W / 2.0 - 60.0))
    litter_bin(f, M, -1350.0, DOCK_W / 2.0 - 60.0)
    litter_bin(f, M, 1350.0, -(DOCK_W / 2.0 - 60.0))
    life_ring_cabinet(f, M, DOCK_L / 2.0 - 8.0, 0.0, yaw=90.0)
    # lantern posts alternating down both edges, festoons strung between them
    posts = []
    for i, lx in enumerate((-1250.0, -750.0, -250.0, 250.0, 750.0, 1250.0)):
        ly = (DOCK_W / 2.0 - 50.0) if i % 2 == 0 else -(DOCK_W / 2.0 - 50.0)
        lantern_post(f, M, tag, lx, ly)
        posts.append((lx, ly))
    for (ax, ay), (bx, by) in zip(posts, posts[1:]):
        sag_lights(f, M, ax, ay, 280.0, bx, by, 280.0, sag=55.0, step=150.0)
    f.light(f"{tag}_mid", 0.0, 0.0, 320.0, 800.0, 1300.0)
    # gate, hut, waiting benches and planters
    gate_arch(f, M, tag, name)
    ticket_hut(f, M, tag)
    bench(f, M, -400.0, 220.0, yaw=180.0)
    bench(f, M, 400.0, 220.0, yaw=180.0)
    for lx, ly in ((-1400.0, 250.0), (-1400.0, -250.0), (1400.0, 250.0), (1400.0, -250.0)):
        planter_topiary(f, M, lx, ly)


# ------------------------------------------------------------------ water and spot checks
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
    """True when the whole footprint is over the bay's water: inside one of city_clear's
    water rectangles and with no traced ground above the water line."""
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


def spot_ok(nx, ny, x0, x1, y0, y1):
    """River Walk keep-out, port search water, far-shore slabs and the shipping lane."""
    for dx in (x0, nx, x1):
        for dy in (y0, ny, y1):
            if RWK.rw_keepout(dx, dy):
                return False, f"inside the River Walk keep-out at ({dx:.0f},{dy:.0f})"
    box = (x0, x1, y0, y1)
    if rects_overlap(box, PORT_EXCL):
        return False, "inside the port search water (job 61)"
    if rects_overlap(box, FAR_E) or rects_overlap(box, FAR_N):
        return False, "inside the far-shore slab water"
    hdg = math.degrees(math.atan2(ny, nx)) % 360.0
    off = abs((hdg - HC + 180.0) % 360.0 - 180.0)
    if off < LANE_HALF + 1.0:
        return False, f"{off:.1f} deg off the channel centreline: inside the shipping lane"
    return True, "clear of the keep-out, the port, the far shore and the lane"


BERTH_LX = (-750.0, 750.0)        # boat centres along the -y berth edge
BOAT_OFF = DOCK_W / 2.0 + BOAT_GAP + BOAT_B / 2.0   # boat centreline off the pier centre
BOLLARDS_S = (-1250.0, -350.0, 350.0, 1250.0)        # -y edge bollards
BOLLARDS_N = (-200.0, 1100.0)                        # +y edge bollards


def moor_boat(f, M, blx, bly, rel_yaw, side):
    """Spring lines from the hull cleats to the nearest pier bollards, plus hull fenders."""
    s = 1.0 if rel_yaw == 0.0 else -1.0
    edge = -(DOCK_W / 2.0 - 40.0) if side < 0 else (DOCK_W / 2.0 - 40.0)
    bollards = BOLLARDS_S if side < 0 else BOLLARDS_N
    for bl_lx in (BOAT_L / 2.0 - 150.0, -(BOAT_L / 2.0 - 150.0)):
        hulx, huly = blx + s * bl_lx, bly
        anchor = min(bollards, key=lambda c: abs(c - hulx))
        mooring_line(f, M, (hulx, huly, 25.0), (anchor, edge, 60.0))
    # boarding plank over the berth gap onto the deck through the rail gap
    f.box("gangplank", M["timber"], blx, side * 395.0, 8.0, 90.0, 150.0, 8.0)
    for dx in (-38.0, 38.0):
        f.tube("plank_rail", M["rope"], (blx + dx, side * 330.0, 100.0),
               (blx + dx, side * 460.0, 105.0), 3.0)


def build_site(b, M, clear, tag, name, cx, cy, yaw, boat_names):
    """One dhow cruise dock: check the whole footprint, build the pier and its dhows."""
    f = Frame(b, cx, cy, DECK, yaw)
    x0, x1, y0, y1 = f.aabb(-1600.0, 1600.0, -1100.0, 1100.0)
    what = f"dock {name} at ({cx:.0f},{cy:.0f})"
    ok, why = spot_ok(cx, cy, x0, x1, y0, y1)
    if not ok:
        log(f"skip {what}: {why}")
        return False
    ok, why = open_water(x0, x1, y0, y1)
    if not ok:
        log(f"skip {what}: {why}")
        return False
    if not clear.is_clear(x0, x1, y0, y1, WZ - 1500.0, DECK + 900.0, margin=MARGIN, what=what):
        return False
    build_pier(f, M, tag, name)
    # two dhows on the -y berth edge (bow -x), one on the +y edge (bow +x)
    places = [(BERTH_LX[0], -1.0, 180.0), (BERTH_LX[1], -1.0, 180.0), (0.0, 1.0, 0.0)]
    for i, (blx, side, rel) in enumerate(places):
        bly = side * BOAT_OFF
        g = f.sub(blx, bly, yaw=rel, dz=WZ - DECK)
        build_dhow(g, M, f"{tag}_b{i}", boat_names[i])
        for flx in (-600.0, 0.0, 600.0):
            for fs in (-1.0, 1.0):
                g.cyl("hull_fender", M["rope"], flx, fs * (BOAT_B / 2.0 + 5.0), -60.0, 50.0, 20.0)
        moor_boat(f, M, blx, bly, rel, side)
    clear.claim(x0, x1, y0, y1, WZ - 1500.0, DECK + 900.0)
    count("sites")
    log(f"{name}: built at ({cx:.0f},{cy:.0f}) yaw {yaw:.0f} with {len(places)} dhows")
    return True


SITES = (
    # tag, name, x, y, yaw, boat names
    ("pearl", "PEARL QUAY", 15000.0, -14000.0, 90.0,
     ("PEARL OF THE CREEK", "CORAL STAR", "DESERT ROSE")),
    ("spice", "SPICE ROUTE", 18000.0, -2000.0, 0.0,
     ("SPICE WIND", "SAFFRON MOON", "CARAVAN")),
    ("moon", "MOONLIGHT CREEK", 26000.0, -26000.0, 45.0,
     ("MOONLIGHT", "HARBOUR LIGHT", "DUNE DRIFTER")),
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
    # every asset path is checked before anything is destroyed
    M = build_materials()
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors (earlier run)")
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    made = 0
    for tag, name, cx, cy, yaw, boat_names in SITES:
        for dx, dy in NUDGE:
            if build_site(b, M, CLEAR, tag, name, cx + dx, cy + dy, yaw, boat_names):
                made += 1
                break
    b.flush()
    spawn_texts()
    spawn_lights()
    log(f"made {made} of {len(SITES)} dhow cruise docks")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_dhow_cruise_docks")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[pdcdx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
