"""1185 cruise_liner_hull (prefix crhx_, folder City/Attractions/Cruise/Hull).

SWARM.md row 1185, word for word:
    "An omega-class cruise liner bigger than any real one: 420 m long, 66 m wide, 22 decks, berthed at the
    terminal. Hull, superstructure with balcony rows, bridge, funnels and lifeboats; every deck a walkable floor
    with stairs, WurkElevator lift banks and WurkDoor doors. One root actor `crhx_root` tagged WurkShip, and
    everything this job and jobs 1186-1188 build is attached to it so the whole ship sails. Also the
    WurkShipRoute points from the `voyage` route."

What it builds and where: the hull and superstructure of the omega-class liner OMEGA MERIDIAN, berthed at the
`cruise_terminal` site of the Dec 17 attractions (read from unreal/Scripts/attractions_sites.json at run time;
the ship floats at the water surface, its stern at the first `voyage` waypoint, bow along the route, nudged
seaward until its footprint is clear). One root actor `crhx_root` (tagged WurkShip) sits at that waypoint and
every actor this script makes is attached to it, so the whole ship sails with the WurkitVoyage plugin; jobs
1186-1188 attach their actors to it too.
- Hull: 420 m long, 66 m wide, station-by-station shell following the plan curve (rounded transom, parallel
  body, tapered bow), navy bottom, red boot stripe, white topsides, promenade ledge with a teal accent line,
  anchor pockets and anchors, a forecastle with mooring gear and a forward mast, the name on both bows and
  the stern.
- 22 decks: each a walkable colliding floor cut for the stair wells and lift shafts, a shell with lit and
  dark window bands, and railings on the open decks (5, 21, 22).
- Superstructure balcony rows on the cabin decks: floor, divider, glass balustrade, rail, a dark glass door
  and a seat per cabin cell, port and starboard.
- Bridge on deck 17: full-width bridge house with wings, continuous glazing, consoles, wheel, chairs, roof
  and radar mast, red port / green starboard navigation lights.
- Two big funnels on the top deck (navy body, white band, teal LED accent, exhaust pipes), aft mast.
- Lifeboat rows on deck 6 (hull, canopy, window band, davits), port and starboard.
- Stairs: two switchback stairwells joining every deck 1-22, with treads, risers, landings, stringers,
  handrails and a walled well.
- Lift banks: four WurkElevator lifts (two banks of two), each with a WurkElevator shaft, a WurkElevatorCar
  and a WurkElevatorStop on every deck (stop:<n>, lift:<id>).
- WurkDoor doors: gangway doors on deck 5 both sides and a door at every stairwell on every deck, in frames.
- WurkShipRoute points along the `voyage` waypoints (i:<n> order), hidden in game.

Rules this script keeps (unreal/Jobs/RULES.md): additions only; at the start it destroys only crhx_ actors and
nothing else; it never moves, hides or edits another job's actor; own prefix and folder throughout; existing
materials are reused and missing ones are made in this job's folder; no save, delete or shell calls. The
footprint is checked with city_clear (allow_water=True: the ship floats) before it is built and claimed after.

Run in the live editor (PC session only):
    py "Scripts/cruise_liner_hull.py"
Log: cruise_liner_hull.txt next to this script. Units are cm, z is up, the water surface is z -3750.
"""

import json
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

PREFIX = "crhx_"
FOLDER = "City/Attractions/Cruise/Hull"
ASSETS = "/Game/City/Attractions/Cruise/Hull"
SITES_JSON = os.path.join(HERE, "attractions_sites.json")
LOG_OUT = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WATER_Z = -3750.0            # bay / ocean water surface (tower_city_bay.WZ)
SHIP_L = 42000.0             # 420 m over all
HB = 3300.0                  # half beam, 66 m
D0 = 400.0                   # deck 1 floor above the waterline
DH = 340.0                   # deck pitch
ND = 22                      # decks
SS_HB = 2950.0               # superstructure half width (59 m)
DECK_T = 35.0                # floor slab thickness
WALL_T = 28.0                # shell wall thickness
SHIP_NAME = "OMEGA MERIDIAN"

OPEN = {5, 21, 22}                                   # open decks: railings, no shell wall
BALCONY = {7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 19, 20}
BRIDGE_DECK = 17

# vertical wells cut through every deck floor: (x0, x1, y0, y1)
ST1, ST2 = (10000.0, 12950.0), (24000.0, 26950.0)
HOLES = [
    (ST1[0], ST1[1], -380.0, 380.0),
    (ST2[0], ST2[1], -380.0, 380.0),
    (6020.0, 6580.0, -1280.0, -720.0),
    (6020.0, 6580.0, 720.0, 1280.0),
    (30020.0, 30580.0, -1280.0, -720.0),
    (30020.0, 30580.0, 720.0, 1280.0),
]
LIFTS = (  # id, x, y
    ("A1", 6300.0, -1000.0), ("A2", 6300.0, 1000.0),
    ("B1", 30300.0, -1000.0), ("B2", 30300.0, 1000.0),
)

NO_COLLIDE = ("win_", "rail_glass", "rail_top", "led_", "glow_", "nav_", "balc_glass", "balc_rail",
              "bridge_glass", "funnel_band", "boat_win", "lido_parasol_top")

LOG = []
STAT = {}
ROOT = None
POSE = None
M = {}
CLEAR = None
_sds = [None]


def log(msg):
    LOG.append(str(msg))
    print("[crhx] " + str(msg))


def count(key, n=1):
    STAT[key] = STAT.get(key, 0) + n


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def attach(child, parent, what=""):
    """Attach an actor to the ship root keeping its world pose (the hierarchy the voyage plugin sails)."""
    if parent is None:
        return True
    try:
        if child.root_component is not None:
            child.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    except Exception as e:  # noqa: BLE001
        log(f"mobility not set on {what}: {e}")
    ok = False
    try:
        ok = child.root_component.attach_to_component(
            parent.root_component, "", unreal.AttachmentRule.KEEP_WORLD,
            unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
    except Exception as e:  # noqa: BLE001
        log(f"attach_to_component failed for {what}: {e}")
    if not ok:
        try:
            ok = child.attach_to_actor(parent, "", unreal.AttachmentRule.KEEP_WORLD,
                                       unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
        except Exception as e:  # noqa: BLE001
            log(f"attach_to_actor failed for {what}: {e}")
    if not ok:
        count("attach_failures")
        log(f"ERROR: {what} is not attached to the ship root")
    return ok


def set_tags(a, tags):
    try:
        a.set_editor_property("tags", [unreal.Name(t) for t in tags])
    except Exception as e:  # noqa: BLE001
        log(f"tags {tags} not set on {a.get_actor_label()}: {e}")


def ism_actor(label, sm, mat_list, transforms, shadow=True, collide=True, parent=None, tags=(),
              origin=None, yaw=None):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent).

    The instances are in the actor's own space. With a parent and no origin the actor is spawned at the
    parent's pose, so a ship-local build lands exactly on the ship.
    """
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
    if origin is not None:
        loc = unreal.Vector(origin[0], origin[1], origin[2])
    elif parent is not None:
        loc = parent.get_actor_location()
    else:
        loc = unreal.Vector(0.0, 0.0, 0.0)
    if yaw is None:
        yaw = parent.get_actor_rotation().yaw if parent is not None else 0.0
    a = ea.spawn_actor_from_class(unreal.Actor, loc, unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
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
    a.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    for _m in comp.get_materials():
        if _m is not None:
            try:
                mel.set_base_material_usage(_m.get_base_material(),
                                            unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception:  # noqa: BLE001
                pass
    comp.set_mobility(unreal.ComponentMobility.MOVABLE)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    if not collide:
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    if tags:
        set_tags(a, tags)
    if parent is not None:
        attach(a, parent, label)
    return a


class Batch:
    """Queues instances in ship-local space by (part, mesh, material, collide); one ISM actor per queue at
    flush, each spawned at the ship root's pose and attached to it, so every piece sails with the ship."""

    def __init__(self, parent=None):
        self.q = {}
        self.parent = parent
        self.used = set()

    def _add(self, key, mesh, mat, t, collide):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname, collide), (mesh, mat, []))[2].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, collide=None):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}")
            return
        if collide is None:
            collide = not key.startswith(NO_COLLIDE)
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll), collide)

    def cyl(self, key, mat, x, y, z, h, r, yaw=0.0, pitch=0.0, roll=0.0, collide=None):
        if h < 0.5 or r < 0.5:
            return
        if collide is None:
            collide = not key.startswith(NO_COLLIDE)
        self._add(key, CYL, mat, xform(x, y, z, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll), collide)

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0, collide=None):
        if rx < 0.5 or ry < 0.5 or rz < 0.5:
            return
        if collide is None:
            collide = False
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), collide)

    def flush(self):
        n = 0
        for (key, mesh, mname, collide), (_m, mat, ts) in self.q.items():
            base = f"{key}_{mname}" + ("" if collide else "_x")
            label = base
            k = 2
            while label in self.used:
                label = f"{base}{k}"
                k += 1
            self.used.add(label)
            ism_actor(PREFIX + label, mesh, [mat], ts, shadow=not key.startswith(NO_COLLIDE),
                      collide=collide, parent=self.parent)
            n += len(ts)
            count("part_" + key, len(ts))
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Pose:
    """The ship's world pose: origin (root) + heading. Maps ship-local points to the world."""

    def __init__(self, ox, oy, yaw=0.0):
        self.ox, self.oy, self.yaw = ox, oy, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def wz(self, lz):
        return WATER_Z + lz

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, c) for a in (lx0, lx1) for c in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


# ------------------------------------------------------------------ materials
MAT_SPEC = {
    # key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive)
    "white": ("/Game/City/Plazas/M_PLZ_White", "M_Crhx_White", (0.86, 0.87, 0.86), 0.35, 0.0, 0.0),
    "hullwhite": ("/Game/Bay/M_Bay_BoatWhite", "M_Crhx_HullWhite", (0.88, 0.89, 0.88), 0.28, 0.0, 0.0),
    "navy": ("/Game/City/Cleanup/NorthPad/M_NP_Navy", "M_Crhx_Navy", (0.015, 0.03, 0.08), 0.40, 0.1, 0.0),
    "hull": ("/Game/Bay/M_Bay_ShipHull", "M_Crhx_Hull", (0.03, 0.05, 0.09), 0.45, 0.1, 0.0),
    "red": ("/Game/Bay/M_Bay_ContainerRed", "M_Crhx_Red", (0.50, 0.03, 0.04), 0.45, 0.0, 0.0),
    "teal": (None, "M_Crhx_Teal", (0.02, 0.45, 0.50), 0.35, 0.2, 0.0),
    "glass": ("/Game/Bay/M_Bay_BoatGlass", "M_Crhx_Glass", (0.02, 0.04, 0.06), 0.06, 0.3, 0.0),
    "dglass": ("/Game/Bay/MI_Bay_DarkGlass", "M_Crhx_DarkGlass", (0.01, 0.02, 0.03), 0.10, 0.2, 0.0),
    "steel": ("/Game/Bay/M_Bay_Steel", "M_Crhx_Steel", (0.55, 0.56, 0.58), 0.30, 1.0, 0.0),
    "stainless": ("/Game/Bay/BoatsDetail/M_Boatd_Stainless", "M_Crhx_Stainless", (0.65, 0.66, 0.68),
                  0.22, 1.0, 0.0),
    "dark": ("/Game/City/Furniture/M_Furn_DarkMetal", "M_Crhx_Dark", (0.03, 0.03, 0.035), 0.45, 0.3, 0.0),
    "black": ("/Game/City/Plazas/M_PLZ_Black", "M_Crhx_Black", (0.010, 0.010, 0.012), 0.50, 0.0, 0.0),
    "deck": ("/Game/City/Plazas/M_PLZ_Stone", "M_Crhx_Deck", (0.55, 0.55, 0.53), 0.70, 0.0, 0.0),
    "teak": ("/Game/Bay/MI_Bay_Boardwalk", "M_Crhx_Teak", (0.32, 0.20, 0.10), 0.80, 0.0, 0.0),
    "carpet": (None, "M_Crhx_Carpet", (0.10, 0.11, 0.14), 0.95, 0.0, 0.0),
    "warm": ("/Game/City/Signage/M_SGN_GlowWarm", "M_Crhx_Warm", (1.0, 0.72, 0.42), 0.50, 0.0, 6.0),
    "cool": ("/Game/City/Signage/M_SGN_GlowWhite", "M_Crhx_Cool", (0.85, 0.92, 1.0), 0.50, 0.0, 5.0),
    "winwarm": ("/Game/Bay/East/Infill/M_Neix_WinWarm", "M_Crhx_WinWarm", (1.0, 0.78, 0.50), 0.40, 0.0, 2.5),
    "windim": ("/Game/Bay/East/Infill/M_Neix_WinDim", "M_Crhx_WinDim", (0.14, 0.19, 0.25), 0.20, 0.2, 0.3),
    "led": (None, "M_Crhx_Led", (0.05, 0.75, 0.85), 0.40, 0.0, 8.0),
    "orange": (None, "M_Crhx_Orange", (0.85, 0.28, 0.03), 0.55, 0.0, 0.0),
    "pool": ("/Game/Bay/East/Towers/M_Bxet_Pool", "M_Crhx_Pool", (0.05, 0.35, 0.45), 0.10, 0.0, 0.2),
    "concrete": ("/Game/City/Furniture/M_Furn_Concrete", "M_Crhx_Concrete", (0.50, 0.50, 0.48), 0.80, 0.0, 0.0),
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
    reused = made = 0
    for key, (path, name, rgb, rough, metal, emit) in MAT_SPEC.items():
        mat = None
        if path:
            if unreal.EditorAssetLibrary.does_asset_exist(path):
                mat = unreal.load_asset(path)
            else:
                log(f"  material {key}: {path} missing, making {name}")
        if mat is None:
            mat = make_mat(name, rgb, rough, metal, emit)
            made += 1
        else:
            reused += 1
        M[key] = mat
    log(f"materials: {reused} reused, {made} made in {ASSETS}")


# ------------------------------------------------------------------ ship shape (local cm, z above water)
def dz(n):
    """Floor top of deck n (1..22) above the waterline."""
    return D0 + (n - 1) * DH


def hull_half(x):
    """Half beam of the hull at x (0 stern .. SHIP_L bow): rounded transom, parallel body, tapered bow."""
    if x <= 0.0 or x >= SHIP_L:
        return 0.0
    if x < 3000.0:
        return HB * (0.55 + 0.45 * math.sin(x / 3000.0 * math.pi / 2.0))
    if x <= 34000.0:
        return HB
    u = (x - 34000.0) / (SHIP_L - 34000.0)
    return HB * max(0.0, 1.0 - u * u) ** 0.55


def bow_end(n):
    if n <= 5:
        return 41900.0
    return 39000.0 - (n - 6) * 240.0


def stern_end(n):
    if n <= 5:
        return 40.0
    if n <= 9:
        return 1400.0
    if n <= 14:
        return 2200.0
    if n <= 20:
        return 3200.0
    return 5200.0


def floor_half(x, n):
    if x < stern_end(n) or x > bow_end(n):
        return 0.0
    if n <= 5:
        return max(0.0, hull_half(x) - 60.0)
    return max(0.0, min(hull_half(x) - 60.0, SS_HB))


def wall_half(x, n):
    if x < stern_end(n) or x > bow_end(n):
        return 0.0
    if n <= 4:
        return max(0.0, hull_half(x) - 60.0)
    return max(0.0, min(hull_half(x) - 60.0, SS_HB))


def stations(n, step=400.0, x0=None, x1=None):
    a = stern_end(n) if x0 is None else x0
    b = bow_end(n) if x1 is None else x1
    out = []
    x = a
    while x < b - 1.0:
        out.append((x, min(x + step, b)))
        x += step
    return out


def cut(segs, a, b):
    """Remove [a, b] from a list of (y0, y1) segments."""
    out = []
    for (s0, s1) in segs:
        if b <= s0 or a >= s1:
            out.append((s0, s1))
            continue
        if a > s0:
            out.append((s0, min(a, s1)))
        if b < s1:
            out.append((max(b, s0), s1))
    return [(s0, s1) for (s0, s1) in out if s1 - s0 > 1.0]


def merge_x(boxes):
    """Merge boxes (x0, x1, y0, y1, z0, z1) with equal y/z that touch along x."""
    groups = {}
    for (x0, x1, y0, y1, z0, z1) in boxes:
        groups.setdefault((round(y0, 1), round(y1, 1), round(z0, 1), round(z1, 1)), []).append((x0, x1))
    out = []
    for (y0, y1, z0, z1), runs in groups.items():
        runs.sort()
        cx0, cx1 = runs[0]
        for (x0, x1) in runs[1:]:
            if abs(x0 - cx1) < 0.5:
                cx1 = x1
            else:
                out.append((cx0, cx1, y0, y1, z0, z1))
                cx0, cx1 = x0, x1
        out.append((cx0, cx1, y0, y1, z0, z1))
    return out


def hash01(i, j=0):
    n = (int(i) * 374761393 + int(j) * 668265263 + 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


# ------------------------------------------------------------------ the root
def build_root(x, y, yaw):
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, WATER_Z),
                                 unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    if a.root_component is None:
        log("plain actor came without a scene root: using a target point for the ship root")
        a = ea.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(x, y, WATER_Z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(PREFIX + "root")
    a.set_folder_path(FOLDER)
    try:
        a.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    except Exception as e:  # noqa: BLE001
        log(f"root mobility not set: {e}")
    set_tags(a, ["WurkShip"])
    log(f"root {PREFIX}root at ({x:.0f}, {y:.0f}) yaw {yaw:.1f}, tagged WurkShip")
    return a


# ------------------------------------------------------------------ hull
def rail_span(b, x0, x1, y, z, h=110.0, glass=True):
    """A railing run along x at y (ship-local): post at x0, a panel, a top rail."""
    b.box("rail_post", M["stainless"], x0, y, z, 8.0, 8.0, h)
    b.box("rail_glass" if glass else "rail_bar", M["glass"] if glass else M["stainless"],
          (x0 + x1) / 2.0, y, z + h / 2.0, x1 - x0 - 8.0, 3.0, h - 12.0)
    b.box("rail_top", M["stainless"], (x0 + x1) / 2.0, y, z + h, x1 - x0, 9.0, 6.0)


def build_hull(b):
    ztop = dz(5)
    rows = {k: [] for k in ("bottom", "boot", "top", "ledge", "accent")}
    for (x0, x1) in stations(5, x0=40.0, x1=41900.0):
        xc = (x0 + x1) / 2.0
        h = hull_half(xc)
        if h < 60.0:
            continue
        for side in (-1.0, 1.0):
            y = side * (h - 15.0)
            rows["bottom"].append((x0, x1, y - 15.0, y + 15.0, -250.0, 200.0))
            rows["boot"].append((x0, x1, y - 16.0, y + 16.0, 200.0, 260.0))
            rows["top"].append((x0, x1, y - 15.0, y + 15.0, 260.0, ztop - 40.0))
            ya = side * (h + 20.0)
            rows["accent"].append((x0, x1, min(ya - 3.0, ya + 3.0), max(ya - 3.0, ya + 3.0),
                                   ztop - 60.0, ztop - 42.0))
            rows["ledge"].append((x0, x1, min(side * (h - 40.0), side * (h + 30.0)),
                                  max(side * (h - 40.0), side * (h + 30.0)), ztop - 40.0, ztop - 8.0))
    for key, mat in (("bottom", "hull"), ("boot", "red"), ("top", "hullwhite"),
                     ("ledge", "white"), ("accent", "teal")):
        for (x0, x1, y0, y1, z0, z1) in merge_x(rows[key]):
            b.box("hull_" + key, M[mat], (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                  x1 - x0, y1 - y0, z1 - z0)
    # transom
    hs = hull_half(40.0)
    for (ya, yb) in ((-hs, -hs * 0.45), (-hs * 0.45, hs * 0.45), (hs * 0.45, hs)):
        b.box("stern_transom", M["hullwhite"], 20.0, (ya + yb) / 2.0, (ztop - 250.0) / 2.0,
              40.0, yb - ya, ztop + 250.0)
    # stem: closes the bow tip
    b.box("bow_stem", M["hullwhite"], 41925.0, 0.0, (ztop - 250.0) / 2.0, 50.0, 700.0, ztop + 250.0)
    b.box("bow_stem", M["hullwhite"], 41975.0, 0.0, (ztop - 250.0) / 2.0, 50.0, 350.0, ztop + 250.0)
    # anchor pockets and anchors
    for side in (-1.0, 1.0):
        xa = 39600.0
        ha = hull_half(xa) - 20.0
        b.box("anchor_pocket", M["black"], xa, side * (ha + 5.0), 760.0, 260.0, 30.0, 190.0)
        b.box("anchor_shank", M["steel"], xa, side * (ha + 18.0), 720.0, 26.0, 26.0, 150.0)
        b.box("anchor_stock", M["steel"], xa, side * (ha + 18.0), 800.0, 140.0, 22.0, 22.0)
        b.box("anchor_fluke", M["steel"], xa - 40.0, side * (ha + 18.0), 650.0, 60.0, 20.0, 40.0, pitch=35.0)
        b.box("anchor_fluke", M["steel"], xa + 40.0, side * (ha + 18.0), 650.0, 60.0, 20.0, 40.0, pitch=-35.0)
    # forecastle fittings on deck 5
    b.cyl("fore_mast", M["white"], 40000.0, 0.0, ztop + 750.0, 1500.0, 45.0)
    b.box("fore_yard", M["white"], 40000.0, 0.0, ztop + 1350.0, 40.0, 900.0, 30.0)
    b.cyl("fore_mast_top", M["steel"], 40000.0, 0.0, ztop + 1700.0, 400.0, 18.0)
    for xw in (36000.0, 38000.0):
        for side in (-1.0, 1.0):
            b.cyl("moor_winch", M["dark"], xw, side * 1500.0, ztop + 45.0, 90.0, 90.0)
            b.box("moor_drum", M["steel"], xw, side * 1500.0, ztop + 95.0, 160.0, 130.0, 40.0)
    for xb in (34500.0, 36500.0, 38500.0):
        for side in (-1.0, 1.0):
            b.cyl("bollard", M["black"], xb, side * 800.0, ztop + 27.0, 55.0, 24.0)
    # bow railings
    for (x0, x1) in stations(5, x0=34000.0, x1=41900.0):
        xc = (x0 + x1) / 2.0
        h = hull_half(xc)
        if h < 60.0:
            continue
        for side in (-1.0, 1.0):
            rail_span(b, x0, x1, side * (h - 45.0), ztop + 55.0, h=110.0, glass=False)
    count("hull_run")


# ------------------------------------------------------------------ decks
def build_decks(b):
    for n in range(1, ND + 1):
        z = dz(n)
        # ---- floor slab, cut for the stair wells and lift shafts
        rows = []
        for (x0, x1) in stations(n):
            xc = (x0 + x1) / 2.0
            h = floor_half(xc, n)
            if h < 120.0:
                continue
            segs = [(-h, h)]
            for (hx0, hx1, hy0, hy1) in HOLES:
                if hx0 - 60.0 <= xc <= hx1 + 60.0:
                    segs = cut(segs, hy0, hy1)
            for (y0, y1) in segs:
                rows.append((x0, x1, y0, y1, z - DECK_T, z))
        mat = M["teak"] if n in OPEN else M["deck"]
        for (x0, x1, y0, y1, z0, z1) in merge_x(rows):
            b.box("deck_floor", mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                  x1 - x0, y1 - y0, z1 - z0)
        # ---- shell: wall with a window band, or railings on the open decks
        if n <= 4 or (6 <= n <= 20):
            build_wall_row(b, n, windows=n not in BALCONY)
        elif n == 5:
            build_wall_row(b, n, windows=True)
            for (x0, x1) in stations(n):
                xc = (x0 + x1) / 2.0
                h = floor_half(xc, n)
                if xc > 33000.0 or h - wall_half(xc, n) < 100.0:
                    continue  # the bow railings (build_hull) cover the forecastle
                for side in (-1.0, 1.0):
                    rail_span(b, x0, x1, side * (h - 12.0), z + 55.0, h=100.0)
        else:  # 21, 22
            for (x0, x1) in stations(n):
                xc = (x0 + x1) / 2.0
                h = floor_half(xc, n)
                if h < 60.0:
                    continue
                for side in (-1.0, 1.0):
                    rail_span(b, x0, x1, side * (h - 12.0), z + 55.0, h=110.0)
    # columns through the decks
    for xc in (4000.0, 12000.0, 20000.0, 28000.0, 36000.0):
        for side in (-1.0, 1.0):
            for n in range(1, ND):
                if floor_half(xc, n) < abs(side * 2400.0) + 100.0:
                    continue
                b.cyl("column", M["white"], xc, side * 2400.0, (dz(n) + dz(n + 1) - DECK_T) / 2.0,
                      DH - DECK_T, 55.0)
    count("decks", ND)


def build_wall_row(b, n, windows=True):
    z = dz(n)
    ztop = z + DH - DECK_T
    walls, warm, dim = [], [], []

    def one(seg, a0, a1, axis="x"):
        """A wall segment with its window band (or solid when this deck has no windows)."""
        if axis == "x":
            x0, x1, y0, y1 = seg[0], seg[1], a0, a1
        else:
            y0, y1, x0, x1 = seg[0], seg[1], a0, a1
        if not windows:
            walls.append((x0, x1, y0, y1, z, ztop))
            return
        walls.append((x0, x1, y0, y1, z, z + 225.0))
        walls.append((x0, x1, y0, y1, z + 300.0, ztop))
        if axis == "x":
            win = (x0, x1, (y0 + y1) / 2.0 - 5.0, (y0 + y1) / 2.0 + 5.0, z + 225.0, z + 300.0)
        else:
            win = ((x0 + x1) / 2.0 - 5.0, (x0 + x1) / 2.0 + 5.0, y0, y1, z + 225.0, z + 300.0)
        (warm if hash01((x0 + x1 + y0 + y1) / 2.0, n) < 0.34 else dim).append(win)

    for (x0, x1) in stations(n):
        xc = (x0 + x1) / 2.0
        h = wall_half(xc, n)
        if h < 120.0:
            continue
        gangway = n == 5 and x1 > 20190.0 and x0 < 20610.0
        for side in (-1.0, 1.0):
            y = side * (h - WALL_T / 2.0)
            if gangway:
                walls.append((x0, x1, y - WALL_T / 2.0, y + WALL_T / 2.0, z + 250.0, ztop))
            else:
                one((x0, x1), y - WALL_T / 2.0, y + WALL_T / 2.0)
    # cross bulkheads at both ends of the deck, so each deck is closed fore and aft
    for xx in (stern_end(n) + 15.0, bow_end(n) - 15.0):
        if n == BRIDGE_DECK and xx > 30000.0:
            continue  # the bridge glazing is this deck's front
        h = wall_half(xx, n) - 20.0
        if h < 120.0:
            continue
        y = -h
        while y < h - 1.0:
            yb = min(y + 400.0, h)
            one((y, yb), xx - WALL_T / 2.0, xx + WALL_T / 2.0, axis="y")
            y = yb
    for (x0, x1, y0, y1, z0, z1) in merge_x(walls):
        b.box("deck_wall", M["white"], (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
              x1 - x0, y1 - y0, z1 - z0)
    for boxes, key, mat in ((warm, "win_lit", "winwarm"), (dim, "win_dark", "windim")):
        for (x0, x1, y0, y1, z0, z1) in merge_x(boxes):
            b.box(key, M[mat], (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                  x1 - x0, y1 - y0, z1 - z0)


# ------------------------------------------------------------------ balconies
def build_balconies(b):
    for n in sorted(BALCONY):
        z = dz(n)
        for (x0, x1) in stations(n):
            xc = (x0 + x1) / 2.0
            h = wall_half(xc, n)
            if h < 400.0 or xc < 6000.0 or xc > bow_end(n) - 600.0:
                continue
            for side in (-1.0, 1.0):
                b.box("balc_floor", M["white"], xc, side * (h + 87.5), z - 12.0, x1 - x0, 175.0, 24.0)
                b.box("balc_div", M["white"], x0, side * (h + 87.5), z + 62.0, 12.0, 175.0, 124.0)
                b.box("balc_glass", M["glass"], xc, side * (h + 168.0), z + 60.0,
                      x1 - x0 - 14.0, 4.0, 100.0)
                b.box("balc_rail", M["stainless"], xc, side * (h + 168.0), z + 112.0,
                      x1 - x0 - 14.0, 8.0, 5.0)
                b.box("balc_door", M["dglass"], xc, side * (h + 3.0), z + 112.0, 200.0, 6.0, 215.0)
                b.box("balc_seat", M["dark"], xc - 40.0, side * (h + 100.0), z + 22.0, 90.0, 70.0, 38.0)
    count("balcony_decks", len(BALCONY))


# ------------------------------------------------------------------ stairs
def build_stair(b, x0):
    """A switchback stair in the well x0..x0+2950, y -380..380, joining every deck 1-22.

    On each deck a landing at the door end (x0) leads onto flight A up the port half to a
    half-height landing at the far end, then flight B up the starboard half back to the door
    end at the next deck, so the same door serves both the arriving and the departing flight.
    """
    well = 2950.0
    run = 2100.0
    steps = 8
    riser = (DH / 2.0) / steps
    going = run / steps
    ang = math.degrees(math.atan2(DH / 2.0, run))
    ln = math.sqrt((DH / 2.0) ** 2 + run * run)

    def flight(xs, sgn, yy, zb):
        for i in range(steps):
            sx = xs + sgn * (i * going + going / 2.0)
            zt = zb + (i + 1) * riser
            b.box("stair_tread", M["deck"], sx, yy, zt - 10.0, going, 340.0, 20.0)
            b.box("stair_riser", M["white"], sx - sgn * going / 2.0, yy, zt - riser / 2.0,
                  6.0, 340.0, riser)
        cx = xs + sgn * run / 2.0
        for side in (-1.0, 1.0):
            b.box("stair_stringer", M["steel"], cx, yy + side * 160.0, zb + DH / 4.0 - 15.0,
                  ln, 14.0, 26.0, pitch=sgn * ang)
            b.box("stair_rail", M["stainless"], cx, yy + side * 160.0, zb + DH / 4.0 + 95.0,
                  ln, 7.0, 7.0, pitch=sgn * ang)
            for i in (1, 4, 7):
                b.box("stair_post", M["stainless"], xs + sgn * (i * going + going / 2.0),
                      yy + side * 160.0, zb + (i + 1) * riser + 48.0, 7.0, 7.0, 96.0)

    for n in range(1, ND + 1):
        zb = dz(n)
        zt = zb + DH - DECK_T
        for side in (-1.0, 1.0):
            b.box("stair_wall", M["white"], x0 + well / 2.0, side * 390.0, (zb + zt) / 2.0,
                  well, 20.0, zt - zb)
        b.box("stair_wall", M["white"], x0 + well + 10.0, 0.0, (zb + zt) / 2.0, 20.0, 800.0, zt - zb)
        # entry / top landing at the door end
        b.box("stair_landing", M["deck"], x0 + 150.0, 0.0, zb - 17.0, 300.0, 720.0, 34.0)
        if n >= ND:
            continue
        flight(x0 + 300.0, 1.0, 190.0, zb)                       # A: port half, up
        b.box("stair_landing", M["deck"], x0 + (2400.0 + well) / 2.0, 0.0, zb + DH / 2.0 - 17.0,
              well - 2400.0, 720.0, 34.0)                         # half landing, far end
        flight(x0 + 2400.0, -1.0, -190.0, zb + DH / 2.0)         # B: starboard half, back up
    count("stairwells", 2)


# ------------------------------------------------------------------ lifts
def build_lifts():
    """Four WurkElevator lifts: a shaft, a car and a stop on every deck."""
    made = 0
    for (lid, cx, cy) in LIFTS:
        # shaft walls round the 560 x 560 well, with a doorway on the +x face at every deck
        walls = []
        for n in range(1, ND + 1):
            z = dz(n)
            zc, zh = z + DH / 2.0, DH
            walls.append(xform(cx - 290.0, cy, zc, 0.0, 0.0, 0.2, 6.0, zh / 100.0))
            for side in (-1.0, 1.0):
                walls.append(xform(cx, cy + side * 290.0, zc, 0.0, 0.0, 6.0, 0.2, zh / 100.0))
            for yy in ((-280.0, -120.0), (120.0, 280.0)):
                walls.append(xform(cx + 290.0, cy + (yy[0] + yy[1]) / 2.0, zc, 0.0, 0.0,
                                   0.2, (yy[1] - yy[0]) / 100.0, zh / 100.0))
            walls.append(xform(cx + 290.0, cy, z + (240.0 + DH) / 2.0, 0.0, 0.0,
                               0.2, 5.6, (DH - 240.0) / 100.0))
        ism_actor(f"{PREFIX}lift_{lid}_shaft", CUBE, [M["steel"]], walls,
                  parent=ROOT, tags=("WurkElevator", f"lift:{lid}"))
        # car parked at deck 1, origin at the shaft centre on deck 1's floor, parts above it
        wx, wy = POSE.w(cx, cy)
        z1 = dz(1)
        car_parts = [
            xform(0.0, 0.0, 8.0, 0.0, 0.0, 5.5, 4.4, 0.16),            # floor
            xform(0.0, 0.0, 288.0, 0.0, 0.0, 5.5, 4.4, 0.16),          # ceiling
            xform(-270.0, 0.0, 150.0, 0.0, 0.0, 0.08, 4.4, 2.8),       # back wall
            xform(0.0, -216.0, 150.0, 0.0, 0.0, 5.5, 0.08, 2.8),       # side
            xform(0.0, 216.0, 150.0, 0.0, 0.0, 5.5, 0.08, 2.8),        # side
            xform(270.0, 0.0, 285.0, 0.0, 0.0, 0.08, 4.2, 0.55),       # door head
            xform(0.0, 0.0, 284.0, 0.0, 0.0, 4.8, 3.6, 0.05),          # lit ceiling
        ]
        ism_actor(f"{PREFIX}lift_{lid}_car", CUBE, [M["stainless"]], car_parts, parent=ROOT,
                  tags=("WurkElevatorCar", f"lift:{lid}"), origin=(wx, wy, WATER_Z + z1), yaw=POSE.yaw)
        # stops: one per deck at the shaft centre, floor level
        for n in range(1, ND + 1):
            a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(wx, wy, WATER_Z + dz(n)))
            a.set_actor_label(f"{PREFIX}lift_{lid}_stop_{n:02d}")
            a.set_folder_path(FOLDER + "/Lifts")
            set_tags(a, ["WurkElevatorStop", f"stop:{n}", f"lift:{lid}"])
            attach(a, ROOT, f"lift {lid} stop {n}")
            made += 1
        made += 2
    count("lift_actors", made)
    log(f"lifts: {len(LIFTS)} shafts and cars, {len(LIFTS) * ND} stops")


# ------------------------------------------------------------------ doors
def door_leaf(b, label, lx, ly, lz, sx, sy, sz, mat):
    """One WurkDoor leaf (an ISM actor with a single instance) at a ship-local spot."""
    wx, wy = POSE.w(lx, ly)
    a = ism_actor(PREFIX + label, CUBE, [mat], [xform(0.0, 0.0, 0.0, 0.0, 0.0,
                                                     sx / 100.0, sy / 100.0, sz / 100.0)],
                  parent=ROOT, tags=("WurkDoor", "door:slide"),
                  origin=(wx, wy, WATER_Z + lz), yaw=POSE.yaw)
    try:
        a.set_folder_path(FOLDER + "/Doors")
    except Exception:  # noqa: BLE001
        pass
    return a


def build_doors(b):
    n = 0
    z5 = dz(5)
    for side in (-1.0, 1.0):
        h = wall_half(20400.0, 5)
        yw = side * (h - WALL_T / 2.0)
        door_leaf(b, f"door_gangway_{'p' if side > 0 else 's'}", 20400.0, yw, z5 + 110.0,
                  380.0, 12.0, 220.0, M["dglass"])
        b.box("door_jamb", M["steel"], 20190.0, yw, z5 + 115.0, 20.0, 34.0, 230.0)
        b.box("door_jamb", M["steel"], 20610.0, yw, z5 + 115.0, 20.0, 34.0, 230.0)
        b.box("door_head", M["steel"], 20400.0, yw, z5 + 235.0, 440.0, 34.0, 30.0)
        b.box("door_thresh", M["steel"], 20400.0, yw, z5 + 2.0, 440.0, 40.0, 6.0)
        n += 1
    for nn in range(1, ND + 1):
        z = dz(nn)
        for (sx0, _sx1) in (ST1, ST2):
            door_leaf(b, f"door_stair_{nn:02d}_{int(sx0)}", sx0 - 60.0, 0.0, z + 110.0,
                      12.0, 150.0, 220.0, M["glass"])
            for yy in (-95.0, 95.0):
                b.box("door_jamb", M["steel"], sx0 - 60.0, yy, z + 115.0, 30.0, 20.0, 230.0)
            b.box("door_head", M["steel"], sx0 - 60.0, 0.0, z + 235.0, 30.0, 210.0, 30.0)
            b.box("door_thresh", M["steel"], sx0 - 60.0, 0.0, z + 2.0, 40.0, 210.0, 6.0)
            n += 1
    count("doors", n)
    log(f"doors: {n} WurkDoor leaves")


# ------------------------------------------------------------------ bridge
def build_bridge(b):
    z = dz(BRIDGE_DECK)
    zt = z + DH - DECK_T
    xb = bow_end(BRIDGE_DECK)
    x0 = 33000.0
    wy = 3400.0
    for side in (-1.0, 1.0):
        b.box("bridge_wing", M["deck"], (x0 + xb) / 2.0, side * 3175.0, z - DECK_T / 2.0,
              xb - x0, 450.0, DECK_T)
    nseg = int((2.0 * wy) / 300.0)
    for i in range(nseg):
        ya = -wy + i * 300.0
        b.box("bridge_glass", M["dglass"], xb - 6.0, ya + 150.0, z + 200.0, 10.0, 286.0, 120.0)
        b.box("bridge_mullion", M["white"], xb - 10.0, ya, z + 200.0, 22.0, 14.0, 130.0)
    b.box("bridge_sill", M["white"], xb - 10.0, 0.0, z + 100.0, 26.0, 2.0 * wy, 80.0)
    b.box("bridge_fascia", M["white"], xb - 10.0, 0.0, z + 290.0, 30.0, 2.0 * wy, 60.0)
    for side in (-1.0, 1.0):
        b.box("bridge_glass", M["dglass"], (x0 + xb) / 2.0, side * (wy - 5.0), z + 200.0,
              xb - x0, 10.0, 120.0)
        b.box("bridge_sill", M["white"], (x0 + xb) / 2.0, side * (wy - 10.0), z + 100.0,
              xb - x0, 24.0, 80.0)
        b.box("bridge_fascia", M["white"], (x0 + xb) / 2.0, side * (wy - 10.0), z + 290.0,
              xb - x0, 28.0, 60.0)
        b.box("nav_light", M["red"] if side > 0 else M["teal"], xb - 40.0, side * (wy + 15.0),
              z + 210.0, 30.0, 20.0, 24.0)
    b.box("bridge_roof", M["white"], (x0 + xb) / 2.0, 0.0, zt + 18.0, xb - x0 + 200.0, 2.0 * wy + 200.0, 36.0)
    b.box("bridge_console", M["dark"], xb - 350.0, 0.0, z + 95.0, 160.0, 4200.0, 90.0)
    b.box("bridge_console_face", M["cool"], xb - 300.0, 0.0, z + 128.0, 60.0, 4000.0, 16.0)
    b.cyl("bridge_wheel", M["black"], xb - 900.0, 0.0, z + 120.0, 12.0, 55.0, yaw=90.0)
    for yy in (-600.0, 600.0):
        b.box("bridge_chair", M["dark"], xb - 1000.0, yy, z + 60.0, 90.0, 90.0, 60.0)
        b.box("bridge_chair_back", M["dark"], xb - 1040.0, yy, z + 100.0, 20.0, 90.0, 90.0)
    b.cyl("radar_mast", M["white"], 34200.0, 0.0, zt + 486.0, 900.0, 35.0)
    b.box("radar_yard", M["white"], 34200.0, 0.0, zt + 760.0, 30.0, 700.0, 26.0)
    b.ell("radar_dome", M["white"], 34200.0, 0.0, zt + 560.0, 90.0, 90.0, 70.0)
    b.box("radar_scanner", M["steel"], 34200.0, 0.0, zt + 930.0, 18.0, 300.0, 50.0)
    b.cyl("mast_light", M["warm"], 34200.0, 0.0, zt + 900.0, 40.0, 10.0)
    count("bridge")


# ------------------------------------------------------------------ funnels and top
def build_funnels(b):
    z0 = dz(ND)
    for fx in (13000.0, 23000.0):
        b.box("funnel_plinth", M["white"], fx, 0.0, z0 + 60.0, 2100.0, 1000.0, 120.0)
        zz = z0 + 120.0
        w, d = 1900.0, 860.0
        for _i in range(4):
            b.box("funnel_body", M["navy"], fx, 0.0, zz + 190.0, w, d, 380.0)
            b.cyl("funnel_round", M["navy"], fx + w / 2.0 - 60.0, 0.0, zz + 190.0, 380.0, d / 2.0)
            b.cyl("funnel_round", M["navy"], fx - w / 2.0 + 60.0, 0.0, zz + 190.0, 380.0, d / 2.0)
            zz += 380.0
            w -= 90.0
            d -= 30.0
        b.box("funnel_band", M["white"], fx, 0.0, zz - 60.0, w + 8.0, d + 8.0, 120.0)
        b.box("funnel_band", M["teal"], fx, 0.0, zz - 130.0, w + 8.0, d + 8.0, 30.0)
        b.box("funnel_cap", M["black"], fx, 0.0, zz + 30.0, w + 20.0, d + 20.0, 60.0)
        for yy in (-200.0, 0.0, 200.0):
            b.cyl("funnel_pipe", M["dark"], fx - 100.0, yy, zz + 210.0, 300.0, 30.0)
        b.cyl("whistle", M["steel"], fx + 300.0, 0.0, zz + 105.0, 90.0, 12.0)
    b.cyl("aft_mast", M["white"], 8000.0, 0.0, z0 + 600.0, 1200.0, 30.0)
    b.box("aft_yard", M["white"], 8000.0, 0.0, z0 + 1050.0, 26.0, 600.0, 22.0)
    b.cyl("aft_mast_light", M["warm"], 8000.0, 0.0, z0 + 1215.0, 30.0, 10.0)
    count("funnels", 2)


# ------------------------------------------------------------------ lifeboats
def build_lifeboats(b):
    z = dz(6)
    n = 0
    x = 8000.0
    while x < 36000.0:
        h = wall_half(x, 6) + 240.0
        for side in (-1.0, 1.0):
            y = side * h
            b.box("boat_hull", M["white"], x, y, z + 150.0, 1300.0, 380.0, 280.0)
            b.box("boat_sheer", M["white"], x, y, z + 295.0, 1320.0, 400.0, 30.0)
            b.box("boat_canopy", M["orange"], x, y, z + 370.0, 1240.0, 340.0, 120.0)
            b.box("boat_win", M["dglass"], x, y, z + 320.0, 1200.0, 360.0, 40.0)
            for dx in (-450.0, 450.0):
                b.box("davit_post", M["steel"], x + dx, side * (h - 340.0), z + 330.0, 40.0, 40.0, 700.0)
                b.box("davit_arm", M["steel"], x + dx, side * (h - 120.0), z + 660.0, 36.0, 240.0, 34.0)
                b.box("davit_fall", M["dark"], x + dx, y, z + 470.0, 10.0, 10.0, 220.0)
            n += 1
        x += 1700.0
    count("lifeboats", n)


# ------------------------------------------------------------------ top deck extras
def build_top(b):
    z = dz(21)
    for (bx, by) in ((10000.0, 2100.0), (26000.0, -2100.0)):
        b.box("lido_bar", M["dark"], bx, by, z + 55.0, 900.0, 200.0, 110.0)
        b.box("lido_bar_top", M["stainless"], bx, by, z + 112.0, 940.0, 220.0, 6.0)
        for i in range(4):
            b.box("lido_stool", M["white"], bx - 300.0 + i * 200.0, by - 260.0, z + 35.0, 60.0, 60.0, 70.0)
        for i in range(3):
            px = bx - 280.0 + i * 280.0
            b.cyl("lido_parasol", M["white"], px, by + 380.0, z + 180.0, 240.0, 14.0)
            b.cyl("lido_parasol_top", M["white"], px, by + 380.0, z + 305.0, 30.0, 150.0)
            b.box("lido_table", M["stainless"], px, by + 380.0, z + 60.0, 90.0, 90.0, 8.0)
            for dy in (-55.0, 55.0):
                b.box("lido_chair", M["white"], px, by + 380.0 + dy, z + 30.0, 60.0, 50.0, 44.0)
    for (px, py) in ((17000.0, 0.0), (27000.0, 0.0)):
        zz = dz(ND)
        for dx in (-400.0, 400.0):
            for dy in (-350.0, 350.0):
                b.cyl("perg_post", M["white"], px + dx, py + dy, zz + 150.0, 300.0, 16.0)
        b.box("perg_roof", M["white"], px, py, zz + 310.0, 1000.0, 900.0, 14.0)
        for i in range(6):
            b.box("perg_slat", M["white"], px - 450.0 + i * 180.0, py, zz + 322.0, 60.0, 900.0, 8.0)
    count("top_pieces")


# ------------------------------------------------------------------ voyage route
def build_route(wps):
    n = 0
    for i, wp in enumerate(wps):
        if not CLEAR.is_clear(wp[0] - 100.0, wp[0] + 100.0, wp[1] - 100.0, wp[1] + 100.0,
                             WATER_Z - 100.0, WATER_Z + 100.0, what=f"route point {i}"):
            continue
        a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(wp[0], wp[1], WATER_Z + 20.0))
        a.set_actor_label(f"{PREFIX}route_{i:03d}")
        a.set_folder_path(FOLDER + "/Route")
        set_tags(a, ["WurkShipRoute", f"i:{i}"])
        try:
            a.set_actor_hidden_in_game(True)
        except Exception as e:  # noqa: BLE001
            log(f"route point {i} not hidden: {e}")
        n += 1
    count("route_points", n)
    log(f"voyage route: {n} WurkShipRoute points of {len(wps)} from ({wps[0][0]:.0f}, {wps[0][1]:.0f}) to "
        f"({wps[-1][0]:.0f}, {wps[-1][1]:.0f})")


def build_carry_marker():
    """The voyage plugin measures a ship's carry radius from the origins of the actors attached to its root,
    so one invisible marker at the bow extends that radius over the whole 420 m ship (a visitor at the bow
    is still carried along with the decks)."""
    wx, wy = POSE.w(SHIP_L - 100.0, 0.0)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(wx, wy, WATER_Z + 100.0))
    a.set_actor_label(PREFIX + "carry_bow")
    a.set_folder_path(FOLDER + "/Route")
    try:
        a.set_actor_hidden_in_game(True)
    except Exception:  # noqa: BLE001
        pass
    attach(a, ROOT, "carry marker")


# ------------------------------------------------------------------ texts and lights
def build_texts():
    n = 0
    spots = []
    for side in (-1.0, 1.0):
        x = 37200.0
        spots.append((x, side * (hull_half(x) + 12.0), 1150.0, 90.0 if side > 0 else -90.0))
    spots.append((-25.0, 0.0, 1250.0, 180.0))
    for i, (lx, ly, lz, yaw) in enumerate(spots):
        wx, wy = POSE.w(lx, ly)
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(wx, wy, WATER_Z + lz),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=POSE.yaw + yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", SHIP_NAME)
            except Exception:  # noqa: BLE001
                c.set_text(SHIP_NAME)
            c.set_editor_property("world_size", 320.0)
            c.set_editor_property("text_render_color", unreal.Color(r=248, g=250, b=252, a=255))
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as e:  # noqa: BLE001
                log(f"  text alignment not set for the name {i}: {e}")
            a.set_actor_label(f"{PREFIX}name_{i}")
            a.set_folder_path(FOLDER + "/Text")
            attach(a, ROOT, f"name text {i}")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"name text {i} not made: {e}")
    count("texts", n)


def build_lights():
    n = 0
    spots = [(12000.0, 0.0, dz(21) + 300.0, 2600.0), (22000.0, 0.0, dz(21) + 300.0, 2600.0),
             (16000.0, 2600.0, dz(5) + 250.0, 1800.0), (16000.0, -2600.0, dz(5) + 250.0, 1800.0),
             (34000.0, 0.0, dz(18) + 250.0, 1600.0)]
    for i, (lx, ly, lz, rad) in enumerate(spots):
        wx, wy = POSE.w(lx, ly)
        try:
            a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(wx, wy, WATER_Z + lz))
            c = a.point_light_component
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            c.set_editor_property("intensity", 1600.0)
            c.set_editor_property("attenuation_radius", float(rad))
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("temperature", 2700.0)
            c.set_editor_property("cast_shadows", False)
            a.set_actor_label(f"{PREFIX}light_{i}")
            a.set_folder_path(FOLDER + "/Lights")
            attach(a, ROOT, f"light {i}")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"light {i} not made: {e}")
    count("lights", n)


# ------------------------------------------------------------------ site and pose
def read_sites():
    """(terminal rect, voyage waypoints) from attractions_sites.json, or the documented fallback."""
    try:
        with open(SITES_JSON, "r", encoding="utf-8") as fh:
            plan = json.load(fh)
        sites = plan.get("sites", {})
        term = sites.get("cruise_terminal") or {}
        wps = (sites.get("voyage") or {}).get("waypoints") or []
        if "x0" in term and len(wps) >= 2:
            log(f"site plan {os.path.basename(SITES_JSON)}: terminal "
                f"({term['x0']:.0f}..{term['x1']:.0f}, {term['y0']:.0f}..{term['y1']:.0f}), "
                f"{len(wps)} voyage waypoints")
            return term, wps
        log("attractions_sites.json has no cruise_terminal or voyage; using the default site")
    except Exception as e:  # noqa: BLE001
        log(f"attractions_sites.json not read ({e}); using the default terminal site")
    term = {"x0": -440000.0, "x1": -360000.0, "y0": 10000.0, "y1": 70000.0, "z": WATER_Z}
    p0, p1 = (-440000.0, 40000.0), (-820000.0, 40000.0)
    wps = [[p0[0] + (p1[0] - p0[0]) * i / 5.0, p0[1], WATER_Z] for i in range(6)]
    return term, wps


def choose_pose(wps):
    """Heading along the voyage, and the first seaward offset whose hull footprint is clear."""
    p0, p1 = wps[0], wps[1]
    yaw = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
    dx, dy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for i in range(0, 21):
        off = i * 10000.0
        pose = Pose(p0[0] + dx * off, p0[1] + dy * off, yaw)
        ax0, ax1, ay0, ay1 = pose.aabb(0.0, SHIP_L, -3800.0, 3800.0)
        what = f"ship hull, stern {off / 100:.0f} m past the berth point"
        if CLEAR.is_clear(ax0, ax1, ay0, ay1, WATER_Z - 1500.0, WATER_Z + 10000.0, margin=100.0, what=what):
            log(f"pose: ({p0[0]:.0f}, {p0[1]:.0f}) yaw {yaw:.1f}, hull starts {off / 100:.0f} m along the route")
            return pose, off
        log(f"  {off / 100:.0f} m offset blocked, trying further seaward")
    raise RuntimeError("no clear water for the cruise liner along the voyage route")


# ------------------------------------------------------------------ run
def clear_old():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(PREFIX)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def main():
    global ROOT, POSE, CLEAR
    log("cruise_liner_hull run")
    build_materials()
    n_old = clear_old()
    log(f"destroyed {n_old} {PREFIX}* actors (earlier run)")
    CLEAR = CC.Clearance(own_prefix=PREFIX, log=log, allow_water=True)
    _term, wps = read_sites()
    POSE, _off = choose_pose(wps)
    ROOT = build_root(wps[0][0], wps[0][1], POSE.yaw)

    b = Batch(parent=ROOT)
    build_hull(b)
    build_decks(b)
    build_balconies(b)
    build_stair(b, ST1[0])
    build_stair(b, ST2[0])
    build_bridge(b)
    build_funnels(b)
    build_lifeboats(b)
    build_top(b)
    b.flush()

    build_lifts()
    build_doors(b)
    b.flush()

    build_route(wps)
    build_carry_marker()
    build_texts()
    build_lights()

    ax0, ax1, ay0, ay1 = POSE.aabb(0.0, SHIP_L, -3800.0, 3800.0)
    CLEAR.claim(ax0, ax1, ay0, ay1, WATER_Z - 1500.0, WATER_Z + 10000.0)
    log(f"ship footprint claimed: ({ax0:.0f}..{ax1:.0f}, {ay0:.0f}..{ay1:.0f})")
    log(f"ship: {SHIP_L / 100:.0f} m long, {2 * HB / 100:.0f} m wide, {ND} decks, funnels top "
        f"{dz(ND) + 1840:.0f} cm over the water")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")


try:
    main()
except Exception:  # noqa: BLE001
    LOG.append("ERROR:\n" + traceback.format_exc())
    print("[crhx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(LOG_OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")
    print("[crhx] done")
