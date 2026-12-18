"""fix_wonder_cablecar: wonder_cablecar.py (SWARM.md job 329) as a `cable` ride (SWARM row 1193).

SWARM.md job table, row 1193, word for word:
"Script-fix rows so every cable car, gondola and zipline is a `cable` ride: `wonder_cablecar` (329),
`par_gondola_sky_line` (1060), `par_ziplines` (378 and 651), and any other zip or cable line the scripts
build: route points along the cable, cabins or harness seats as ride cars, a station at each end."

This is a copy of wonder_cablecar.py with ONLY the ride contract changed (SWARM.md, "Everything works:
the Dec 17 attractions and making the city usable"): the same prefix, folder, stations, towers, cables
and cabins, nothing moved and no new footprints. Changes:
- the cabins keep their tags and also get `WurkRideCar`, `ride:wccx_cable`, `car:<n>` and `seat:<cm>`
  (the seat drop below each cabin's grip origin);
- one `WurkRideStation` box on each station platform, tagged `type:cable` and `ride:wccx_cable`;
- a chain of route point actors along the cable centreline, labelled `wccx_trk_wccx_cable_<0000>` and
  tagged `WurkRidePoint`, `i:<n>` and `ride:wccx_cable`, one every 4 m (within the contract's 2-5 m)
  following the sagged cable, yaw along it and pitch its slope.
The original script follows.

SWARM.md job table, row 329, word for word:
"A cable car from the bay front up to the hilltop gardens: towers, cables, glass cabins, a station with a bar at each
end (cabins stand still; PC animates later)"

SWARM.md, "Wonders and night lights (327-338, Dec 13): add-only", this job's line, word for word:
"- **329 `wonder_cablecar`:** from the bay front to the hilltop gardens (`gardens` district). Station at each end with a
bar terrace, 4 to 6 towers following the ground (trace each), two cables, 10 to 14 cabins spaced along them. Cabins are
separate actors labelled `wccx_cabin_<n>` and tagged `WurkCableCabin` so the PC can move them later."

What it builds (label prefix wccx_, folder City/Wonders/CableCar, additions only, engine shapes and existing
materials only, no new assets):
- THE GARDEN LINE, one aerial cable car from the bay front to the hilltop gardens:
  - a lower station on the tower plaza at the bay front (x ~3900, y ~4400), and an upper station over the ring 2
    avenue at the Garden District centre (-101830, -36000);
  - two cables (the up and the down line), 260 cm apart, carried on 6 towers whose bases follow the ground (each one
    traced with city_clear.Clearance.ground, never a guessed height), with a slight sag between towers;
  - 10 to 14 glass cabins as separate actors wccx_cabin_<n> tagged WurkCableCabin, spaced along the line
    (12) with one standing at each station. They stand still; the PC animates them later;
  - at each end a station: a glass hall 650 cm over the ground on four piers with a platform, the bullwheel and its
    drive, a spiral stair in a glass drum up from the ground, and a bar terrace on its roof (bar counter, back
    bar with lit bottles, stools, lounge seating, high tables, pergola, string lights, planters with real trees and a
    lit name sign).
- The line runs from the plaza at the bay front west along the AXIS boulevard corridor, then south down the ring 2
  avenue between H and I to the Garden District centre. Every station and tower spot is inside that corridor or its
  two station sites, and the cable never crosses Ryan's tower and plaza (city_clear.PROTECTED).

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with wccx_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every tower footprint, station site, cable segment and cabin is checked with city_clear.Clearance before it is
  placed, and skipped (and logged) when something is in the way.
- Heights come from traces, never a guess; towers and stations follow the ground.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and material); each cabin is one actor
  with instanced parts, its origin at the cable grip so the PC can drive it along the cable.
- No browns: whites, pale stone, greys, glass, brushed and dark metal, black, green planting, warm light. Invented
  names only, no people, no real brands.
- Photoreal pass pass_wonder_cablecar (Muse Spark; base script by SubQ Savant). Same prefix, folder, stations,
  towers, cables and cabin count; nothing moved, no new footprints. Changes, all inside the volumes the script
  already checks and claims: (a) cabins get a pale stone interior floor, a warm ceiling glow disc, door sill
  plates and a white reflective skirt stripe for the night read; (b) the station glass walls get dark sill and
  head rails so the glazing reads as framed, not floating; (c) the back bar gets warm LED strips under each
  bottle shelf and a pelmet cap over the mirror, plus vertical battens on the bar front; (d) each pylon gets an
  access door with a lintel and a threshold step on its plinth; (e) one warm shadowless uplight at each tower
  base (4 station lights + 6 tower uplights = 10 total, all shadowless).

Run in the live editor (PC session only, after its districts):
    py "Scripts/fix_wonder_cablecar.py"
Log: fix_wonder_cablecar.txt next to this script.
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
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "wccx_"
FOLDER = "City/Wonders/CableCar"
LOG = os.path.splitext(__file__)[0] + ".txt"
L = []
COUNT = {}

# Ride contract (SWARM row 1193): the id starts with the job prefix. seat:<cm> is the seat drop from the
# actor origin (the cable grip) down to the bench top, which sits 330 cm under the grip in this cabin.
RIDE = P + "cable"
SEAT = 330.0

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# ------------------------------------------------------------------ the line
# All world cm, z up. The route is a polyline: lower station -> tower spots -> upper station.
ST_A = (3900.0, 4400.0)                       # bay-front station, on the tower plaza by the bay
ST_B = (-101830.0, -36000.0)                  # upper station, ring 2 avenue at the Garden District centre
TOWER_NOM = [(-8000.0, 1500.0), (-30000.0, 0.0), (-56000.0, 0.0), (-83000.0, 0.0),
             (-101830.0, 0.0), (-101830.0, -18000.0)]

CABLE_SEP = 130.0            # half the distance between the two cables (cabins are 200 wide)
SAG_FRAC, SAG_MAX = 0.012, 450.0
CLEAR_MIN = 950.0           # cable keeps this far over the ground
TOWER_H = 2600.0            # nominal cable height over a tower's ground
TOWER_MAX = 5200.0          # a tower may grow this much over its ground to clear things
DECK = 650.0                # station platform deck over its ground
HALL_TOP = 1380.0           # top of the station glass walls
ROOF = 1386.0               # roof terrace floor (6 cm of paving on the station roof slab)
CABLE_H = 1050.0            # cable height over the station ground (400 over the deck)
PLAT = DECK + 8.0
PORTAL_H = 1050.0          # cable height at the station's line-side sheave: level with the bullwheel, so the
                           # platform lines up with the cabin floor

# Station search sites, in order of preference (the first clear one wins).
SITES_A = [(3900.0, 4400.0), (3900.0, 3800.0), (3500.0, 4400.0), (4300.0, 3800.0),
           (3400.0, 5000.0), (4500.0, 4500.0), (3000.0, 4000.0), (4700.0, 3500.0)]
SITES_B = [(-101830.0, -36000.0), (-101830.0, -34800.0), (-101830.0, -37200.0),
           (-101830.0, -33600.0), (-101830.0, -38400.0), (-101830.0, -32400.0)]

# ------------------------------------------------------------------ assets (all under unreal/Content on main)
MAT = {
    "white": "/Game/City/Furniture/M_Furn_White",
    "concrete_w": "/Game/Bay/MI_Bay_ConcreteWhite",
    "stone": "/Game/Bay/MI_Bay_Stone",
    "stone_w": "/Game/Bay/MI_Bay_StoneWhite",
    "granite": "/Game/City/Plazas/M_PLZ_Stone",
    "pave": "/Game/City/Plazas/M_PLZ_White",
    "dark": "/Game/City/Furniture/M_Furn_DarkMetal",
    "metal": "/Game/City/Furniture/M_Furn_Metal",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "black": "/Game/Bay/ParkDetail/M_ParkX_BlackMetal",
    "glass": "/Game/City/Furniture/M_Furn_Glass",
    "glass_b": "/Game/Materials/M_Glass",
    "glass_dark": "/Game/Bay/MI_Bay_DarkGlass",
    "glow": "/Game/City/Plazas/M_PLZ_Glow",
    "glow_w": "/Game/City/Signage/M_SGN_GlowWhite",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "leaf_a": "/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a",
    "leaf_b": "/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_b",
    "leaf_t": "/Game/City/StreetLife/MI_Lifex_Leaf_s0",
    "leaf_t2": "/Game/City/StreetLife/MI_Lifex_Leaf_s1",
    "bark": "/Game/City/StreetLife/M_Lifex_Bark",
    "soil": "/Game/City/Furniture/M_Furn_Soil",
}
MESH = {
    "leafA": "/Game/Bay/ParkDetail/SM_ParkX_LeafA",
    "leafB": "/Game/Bay/ParkDetail/SM_ParkX_LeafB",
    "trunk": "/Game/Bay/ParkDetail/SM_ParkX_Trunk",
    "limb": "/Game/Bay/ParkDetail/SM_ParkX_Limb",
    "flare": "/Game/Bay/ParkDetail/SM_ParkX_Flare",
}
M = {}      # material key -> loaded material
ME = {}     # mesh key -> loaded mesh


# ------------------------------------------------------------------ log and counts
def log(msg):
    L.append(msg)


def count(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ transforms
def xf(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z),
                            unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def beam_t(p, q, w, h=None):
    """Transform for a box whose local +x runs p -> q, section w (y) x h (z)."""
    h = w if h is None else h
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1e-3:
        return None
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return xf((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0, (p[2] + q[2]) / 2.0,
              yaw=yaw, pitch=pitch, sx=ln / 100.0, sy=w / 100.0, sz=h / 100.0)


def cyl_t(p, q, r):
    """Transform for a cylinder (axis local Z) running p -> q, radius r."""
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1e-3:
        return None
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(math.hypot(dx, dy), dz))
    return xf((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0, (p[2] + q[2]) / 2.0,
              yaw=yaw, pitch=pitch, sx=r / 50.0, sy=r / 50.0, sz=ln / 100.0)


def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    return (dx / n, dy / n) if n > 1e-6 else (1.0, 0.0)


def left(d):
    return (-d[1], d[0])


# ------------------------------------------------------------------ instancing
_sds = [None]


def _subobject_system():
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    return _sds[0]


def add_ism_component(actor, sm, mat_list, transforms, shadow=True, world_space=True):
    """Add one InstancedStaticMeshComponent to an existing actor and fill it.

    world_space=True for ISM actors spawned at the origin (the Batch pieces); False for parts of a placed,
    rotated actor like a cabin, whose instances are in the actor's own space.
    """
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    so = _subobject_system()
    root = so.k2_gather_subobject_data_for_instance(actor)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", shadow)
    for _m in comp.get_materials():
        if _m is not None:
            try:
                unreal.MaterialEditingLibrary.set_base_material_usage(
                    _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception:  # noqa: BLE001
                pass
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, world_space)
    return comp


def ism_actor(label, folder, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    add_ism_component(a, sm, mat_list, transforms, shadow)
    a.set_actor_label(label)
    a.set_folder_path(folder)
    return a


class Batch:
    """Queues instances by part key and turns each queue into one ISM actor."""

    def __init__(self, folder, prefix):
        self.folder, self.prefix, self.q = folder, prefix, {}

    def add(self, key, sm, mat_list, t, shadow=True):
        if t is None:
            return
        self.q.setdefault(key, (sm, mat_list, [], shadow))[2].append(t)

    def box(self, key, mat, x0, x1, y0, y1, z0, z1, yaw=0.0, shadow=True):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05:
            return
        self.add(key, CUBE, [mat], xf((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, yaw,
                                     (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0), shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        self.add(key, CYL, [mat], xf(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, (z1 - z0) / 100.0), shadow)

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        self.add(key, SPHERE, [mat], xf(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def beam(self, key, mat, p, q, w, h=None, shadow=True):
        self.add(key, CUBE, [mat], beam_t(p, q, w, h), shadow)

    def mesh(self, key, sm, mat, t, shadow=True):
        self.add(key, sm, [mat], t, shadow)

    def flush(self):
        k = n = 0
        for key, (sm, mat_list, ts, shadow) in self.q.items():
            ism_actor(f"{P}{self.prefix}_{key}", self.folder, sm, mat_list, ts, shadow)
            k += 1
            n += len(ts)
        self.q = {}
        return k, n


class Fr:
    """A local frame for one piece: (u, v, z) -> world, u along `yaw`, v to its left, z up from z0."""

    def __init__(self, x, y, yaw, z0=0.0):
        self.x, self.y, self.yaw, self.z0 = x, y, yaw, z0
        a = math.radians(yaw)
        self.c, self.s = math.cos(a), math.sin(a)

    def w(self, u, v):
        return (self.x + self.c * u - self.s * v, self.y + self.s * u + self.c * v)

    def box(self, b, key, mat, u0, u1, v0, v1, z0, z1, yaw=0.0, shadow=True):
        u0, u1 = sorted((u0, u1))
        v0, v1 = sorted((v0, v1))
        z0, z1 = sorted((z0, z1))
        if u1 - u0 < 0.05 or v1 - v0 < 0.05 or z1 - z0 < 0.05:
            return
        x, y = self.w((u0 + u1) / 2.0, (v0 + v1) / 2.0)
        b.add(key, CUBE, [mat], xf(x, y, self.z0 + (z0 + z1) / 2.0, yaw=self.yaw + yaw,
                                  sx=(u1 - u0) / 100.0, sy=(v1 - v0) / 100.0, sz=(z1 - z0) / 100.0), shadow)

    def cyl(self, b, key, mat, u, v, z0, z1, r, shadow=True):
        x, y = self.w(u, v)
        b.add(key, CYL, [mat], xf(x, y, self.z0 + (z0 + z1) / 2.0, yaw=self.yaw,
                                 sx=r / 50.0, sy=r / 50.0, sz=(z1 - z0) / 100.0), shadow)

    def ell(self, b, key, mat, u, v, z, rx, ry, rz, yaw=0.0, shadow=True):
        x, y = self.w(u, v)
        b.add(key, SPHERE, [mat], xf(x, y, self.z0 + z, yaw=self.yaw + yaw,
                                    sx=rx / 50.0, sy=ry / 50.0, sz=rz / 50.0), shadow)

    def beam(self, b, key, mat, p, q, w, h=None, shadow=True):
        w0 = self.w(p[0], p[1])
        w1 = self.w(q[0], q[1])
        b.add(key, CUBE, [mat], beam_t((w0[0], w0[1], self.z0 + p[2]), (w1[0], w1[1], self.z0 + q[2]), w, h), shadow)

    def add(self, b, key, sm, mat, u, v, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0, shadow=True):
        x, y = self.w(u, v)
        b.add(key, sm, [mat], xf(x, y, self.z0 + z, yaw=self.yaw + yaw, sx=sx, sy=sy, sz=sz,
                                 pitch=pitch, roll=roll), shadow)

    def aabb(self, u0, u1, v0, v1):
        xs, ys = [], []
        for u in (u0, u1):
            for v in (v0, v1):
                x, y = self.w(u, v)
                xs.append(x)
                ys.append(y)
        return min(xs), max(xs), min(ys), max(ys)


# ------------------------------------------------------------------ asset loading
def load_assets():
    for key, path in MAT.items():
        m = unreal.load_asset(path)
        if m is None:
            raise RuntimeError(f"material missing: {path}")
        M[key] = m
    for key, path in MESH.items():
        m = unreal.load_asset(path)
        if m is None:
            raise RuntimeError(f"mesh missing: {path}")
        ME[key] = m


# ------------------------------------------------------------------ planning
def plaza_ok(p, q):
    """True when the plan segment p-q stays out of Ryan's tower and plaza (city_clear.PROTECTED)."""
    r = getattr(CC, "PROTECTED", {}).get("tower_and_plaza")
    if r is None:
        return True
    dx, dy = q[0] - p[0], q[1] - p[1]
    if abs(dx) < 1e-6:
        return not (r[0] - 150 < p[0] < r[1] + 150 and min(p[1], q[1]) < r[3] and max(p[1], q[1]) > r[2])
    for xx in (r[0], r[1]):
        if min(p[0], q[0]) <= xx <= max(p[0], q[0]):
            y = p[1] + dy * (xx - p[0]) / dx
            if r[2] - 150 < y < r[3] + 150:
                return False
    return True


def find_tower(nom, along, perp, clear, guard=None):
    """A clear tower base near the nominal spot: (x, y, ground) or None. Searches along and across the line."""
    for da in (0, 400, -400, 800, -800, 1200, -1200, 1600, -1600, 2000, -2000, 2500, -2500):
        for dp in (0, 250, -250, 500, -500, 750, -750, 1000, -1000, 1300, -1300):
            x = nom[0] + along[0] * da + perp[0] * dp
            y = nom[1] + along[1] * da + perp[1] * dp
            if guard is not None and not guard((x, y)):
                continue
            g = clear.ground(x, y)
            if g is None:
                continue
            if clear.is_clear(x - 105.0, x + 105.0, y - 105.0, y + 105.0, g - 60.0, g + TOWER_MAX,
                              margin=0.0, what=""):
                return (x, y, g)
    return None


LEGS = ((950.0, 470.0), (-950.0, 470.0), (950.0, -470.0), (-950.0, -470.0))

# The station's own footprint (local u, v) and full height: checked and claimed whole.
ST_U, ST_V = 1200.0, 700.0
ST_TOP = ROOF + 520.0


def find_station(sites, yaw, clear, tag):
    """The first station site whose whole footprint is clear: (x, y, z0) or None."""
    for (sx, sy) in sites:
        f = Fr(sx, sy, yaw)
        x0, x1, y0, y1 = f.aabb(-ST_U, ST_U, -ST_V, ST_V)
        grounds = []
        ok = True
        for (u, v) in LEGS:
            g = clear.ground(*f.w(u, v))
            if g is None:
                ok = False
                break
            grounds.append(g)
        if not ok:
            log(f"skip station {tag} at ({sx:.0f}, {sy:.0f}): no ground under a pier")
            continue
        if max(grounds) - min(grounds) > 350.0:
            log(f"skip station {tag} at ({sx:.0f}, {sy:.0f}): ground step {max(grounds) - min(grounds):.0f} cm")
            continue
        z0 = max(grounds)
        if not clear.is_clear(x0, x1, y0, y1, min(grounds) - 60.0, z0 + ST_TOP, margin=20.0,
                              what=f"station {tag}"):
            continue
        return (sx, sy, z0, (x0, x1, y0, y1, min(grounds) - 60.0, z0 + ST_TOP))
    return None


def route_vertices(towers, a, b, fa, fb):
    """The cable's centre polyline: bullwheel -> line-side sheave -> tower sheave tops -> sheave -> bullwheel."""
    pa = fa.w(1000.0, 0.0)
    pb = fb.w(1000.0, 0.0)
    pts = [[a[0], a[1], fa.z0 + CABLE_H], [pa[0], pa[1], fa.z0 + PORTAL_H]]
    for t in towers:
        pts.append([t[0], t[1], t[3]])
    pts += [[pb[0], pb[1], fb.z0 + PORTAL_H], [b[0], b[1], fb.z0 + CABLE_H]]
    return pts


def dir_at(pts, i):
    """Unit plan direction of the route at vertex i (the mean of its two segments)."""
    if i == 0:
        return unit((pts[0][0], pts[0][1]), (pts[1][0], pts[1][1]))
    if i == len(pts) - 1:
        return unit((pts[-2][0], pts[-2][1]), (pts[-1][0], pts[-1][1]))
    d0 = unit((pts[i - 1][0], pts[i - 1][1]), (pts[i][0], pts[i][1]))
    d1 = unit((pts[i][0], pts[i][1]), (pts[i + 1][0], pts[i + 1][1]))
    return unit((0, 0), (d0[0] + d1[0], d0[1] + d1[1]))


def solve_heights(pts, caps, clear):
    """Raise cable vertices until the sagged cable is CLEAR_MIN over the ground on every span."""
    for _ in range(3):
        for i in range(len(pts) - 1):
            p, q = pts[i], pts[i + 1]
            span = math.sqrt((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 + (q[2] - p[2]) ** 2)
            sag = min(SAG_FRAC * span, SAG_MAX)
            need = 0.0
            for k in range(1, 20):
                t = k / 20.0
                g = clear.ground(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
                if g is None:
                    continue
                cz = p[2] + (q[2] - p[2]) * t - 4.0 * sag * t * (1.0 - t)
                need = max(need, g + CLEAR_MIN - cz)
            if need > 0.5:
                pts[i][2] += min(need, max(0.0, caps[i] - pts[i][2]))
                pts[i + 1][2] += min(need, max(0.0, caps[i + 1] - pts[i + 1][2]))


def lift_spans(pts, caps, clear, rounds=2):
    """Raise tower vertices where a span is blocked by something standing (not ground), so the cable clears it."""
    for _ in range(rounds):
        raised = 0
        for i in range(len(pts) - 1):
            p, q = pts[i], pts[i + 1]
            span = math.sqrt((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 + (q[2] - p[2]) ** 2)
            sag = min(SAG_FRAC * span, SAG_MAX)
            n = max(1, int(math.ceil(span / 1100.0)))
            hit = False
            for k in range(n):
                t0, t1 = k / float(n), (k + 1) / float(n)
                a = (p[0] + (q[0] - p[0]) * t0, p[1] + (q[1] - p[1]) * t0,
                     p[2] + (q[2] - p[2]) * t0 - 4.0 * sag * t0 * (1.0 - t0))
                c = (p[0] + (q[0] - p[0]) * t1, p[1] + (q[1] - p[1]) * t1,
                     p[2] + (q[2] - p[2]) * t1 - 4.0 * sag * t1 * (1.0 - t1))
                if not clear.is_clear(min(a[0], c[0]) - 45.0, max(a[0], c[0]) + 45.0,
                                      min(a[1], c[1]) - 45.0, max(a[1], c[1]) + 45.0,
                                      min(a[2], c[2]) - 45.0, max(a[2], c[2]) + 45.0, what=""):
                    hit = True
                    break
            if hit:
                for j in (i, i + 1):
                    room = max(0.0, caps[j] - pts[j][2])
                    step = min(300.0, room)
                    if step > 0.5:
                        pts[j][2] += step
                        raised += 1
        if not raised:
            return


def cable_samples(pts, step=1100.0):
    """Points along the sagged cable polyline: [(x, y, z)]."""
    out = []
    for i in range(len(pts) - 1):
        p, q = pts[i], pts[i + 1]
        span = math.sqrt((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 + (q[2] - p[2]) ** 2)
        sag = min(SAG_FRAC * span, SAG_MAX)
        n = max(1, int(math.ceil(span / step)))
        for k in range(n):
            t = k / float(n)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t,
                        p[2] + (q[2] - p[2]) * t - 4.0 * sag * t * (1.0 - t)))
    out.append(tuple(pts[-1]))
    return out


def cable_arclength(pts):
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + math.dist(pts[i - 1], pts[i]))
    return cum


def point_at(pts, cum, s):
    """Point and tangent yaw at arc length s along a sampled polyline."""
    s = max(0.0, min(s, cum[-1]))
    lo, hi = 0, len(cum) - 1
    while lo < hi - 1:
        mid = (lo + hi) // 2
        if cum[mid] <= s:
            lo = mid
        else:
            hi = mid
    p, q = pts[lo], pts[min(lo + 1, len(pts) - 1)]
    seg = max(1e-6, cum[lo + 1] - cum[lo]) if lo + 1 < len(cum) else 1.0
    t = (s - cum[lo]) / seg
    x, y, z = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t
    yaw = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    return x, y, z, yaw


# ------------------------------------------------------------------ the tower
def build_tower(t, sheave_z, yaw, b):
    """One gondola pylon: stone plinth, tapered steel mast with ring frames and X bracing, sheave head.

    Built in a frame turned to the cable direction at this tower, so the two sheave trains sit under the two cables.
    """
    x, y, g = t
    f = Fr(x, y, yaw, g)
    h = sheave_z - g                     # sheave top, local
    top = h - 320.0
    f.box(b, "tower_plinth", M["concrete_w"], -70, 70, -70, 70, -50, 55)
    f.box(b, "tower_collar", M["dark"], -62, 62, -62, 62, 55, 90)
    f.box(b, "tower_trim", M["steel"], -66, 66, -66, 66, 90, 96)
    # pass: access door on the plinth face with a lintel and a threshold step
    f.box(b, "tower_door", M["dark"], -40, 40, 70, 74, 14, 244)
    f.box(b, "tower_door_lintel", M["steel"], -46, 46, 69, 75, 244, 260)
    f.box(b, "tower_door_step", M["stone_w"], -50, 50, 74, 114, -30, 14)

    def leg(su, sv, tt):
        r = 60.0 + (26.0 - 60.0) * tt
        z = 96.0 + (top - 96.0) * tt
        return (su * r, sv * r, z)

    for su in (-1.0, 1.0):
        for sv in (-1.0, 1.0):
            for lv in range(3):
                f.beam(b, "tower_leg", M["steel"], leg(su, sv, lv / 3.0), leg(su, sv, (lv + 1) / 3.0), 14.0, 14.0)
    for lv in range(1, 4):
        tt = lv / 3.0
        ring = [leg(-1, -1, tt), leg(1, -1, tt), leg(1, 1, tt), leg(-1, 1, tt)]
        for k in range(4):
            f.beam(b, "tower_ring", M["dark"], ring[k], ring[(k + 1) % 4], 9.0, 9.0)
    faces = (((-1, -1), (-1, 1)), ((1, -1), (1, 1)), ((-1, -1), (1, -1)), ((-1, 1), (1, 1)))
    for lv in range(3):
        t0, t1 = lv / 3.0, (lv + 1) / 3.0
        for (pa, pb) in faces:
            f.beam(b, "tower_brace", M["dark"], leg(pa[0], pa[1], t0), leg(pb[0], pb[1], t1), 6.0, 6.0)
            f.beam(b, "tower_brace", M["dark"], leg(pb[0], pb[1], t0), leg(pa[0], pa[1], t1), 6.0, 6.0)

    # a service ladder on the -v face, following the taper: two rails and a rung every 40 cm
    for su in (-1.0, 1.0):
        f.beam(b, "tower_ladder_rail", M["steel"], (su * 60.0, -68.0, 96.0), (su * 26.0, -34.0, top), 4.0, 4.0)
    zz = 120.0
    while zz < top - 30.0:
        tt = (zz - 96.0) / max(1.0, top - 96.0)
        rr = 60.0 + (26.0 - 60.0) * tt
        f.beam(b, "tower_ladder_rung", M["steel"], (-rr, -rr - 12.0, zz), (rr, -rr - 12.0, zz), 3.0, 3.0)
        zz += 40.0

    # head: crossbeam, sheave trains for both cables, hoods, work platform and railing, beacon
    f.box(b, "tower_head", M["white"], -50, 50, -170, 170, top, top + 40)
    f.box(b, "tower_head_dark", M["dark"], -54, 54, -174, 174, top + 8, top + 22)
    for s in (-1.0, 1.0):
        vv = s * CABLE_SEP
        for sgn in (-1.0, 1.0):
            f.box(b, "tower_plate", M["dark"], sgn * 62, sgn * 78, vv - 9, vv + 9, top + 40, h - 12)
        for u in (-45.0, -15.0, 15.0, 45.0):
            f.add(b, "tower_sheave", CYL, M["steel"], u, vv, h - 30.0, roll=90.0,
                  sx=0.6, sy=0.6, sz=0.16)
            f.add(b, "tower_sheave_hub", CYL, M["dark"], u, vv + 10.0, h - 30.0, roll=90.0,
                  sx=0.16, sy=0.16, sz=0.06)
        f.box(b, "tower_hood", M["white"], -95, 95, vv - 42, vv + 42, h + 14, h + 22)
    f.box(b, "tower_platform", M["dark"], -110, 110, -210, 210, h - 190, h - 178)
    for (pu, pv) in ((-110, -210), (110, -210), (110, 210), (-110, 210), (-110, 0), (110, 0), (0, -210), (0, 210)):
        f.box(b, "tower_rail_post", M["steel"], pu - 3, pu + 3, pv - 3, pv + 3, h - 178, h - 95)
    for pz in (h - 145.0, h - 95.0):
        f.box(b, "tower_rail", M["steel"], -110, 110, -211, -209, pz, pz + 4)
        f.box(b, "tower_rail", M["steel"], -110, 110, 209, 211, pz, pz + 4)
        f.box(b, "tower_rail", M["steel"], -110, -108, -209, 209, pz, pz + 4)
        f.box(b, "tower_rail", M["steel"], 108, 110, -209, 209, pz, pz + 4)
    f.cyl(b, "tower_beacon_mast", M["dark"], 0.0, 0.0, h + 22.0, h + 42.0, 3.0)
    f.ell(b, "tower_beacon", M["glow"], 0.0, 0.0, h + 46.0, 7.0, 7.0, 7.0)


# ------------------------------------------------------------------ the cabin
def build_cabin(n, x, y, z, yaw):
    """One glass cabin: its own actor, origin at the cable grip, tagged WurkCableCabin. Returns True if made."""
    parts = {}

    def add(key, sm, mat, t):
        parts.setdefault(key, (sm, [mat], []))[2].append(t)

    def box(key, mat, x0, x1, y0, y1, z0, z1, yw=0.0):
        add(key, CUBE, mat, xf((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, yw,
                               (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0))

    def cylz(key, mat, cx, cy, z0, z1, rx, ry):
        add(key, CYL, mat, xf(cx, cy, (z0 + z1) / 2.0, 0.0, rx / 50.0, ry / 50.0, (z1 - z0) / 100.0))

    # grip on the cable, hanger arm down to the roof
    box("c_grip", M["dark"], -45.0, 45.0, -20.0, 20.0, -16.0, 12.0)
    box("c_grip", M["steel"], -52.0, 52.0, -8.0, 8.0, 12.0, 18.0)
    box("c_dark", M["dark"], -9.0, 9.0, -6.0, 6.0, -120.0, -16.0)
    box("c_dark", M["dark"], -70.0, 70.0, -5.0, 5.0, -128.0, -118.0)

    # roof: a rounded white cap with a dark rim
    cylz("c_white", M["white"], 0.0, 0.0, -142.0, -128.0, 148.0, 106.0)
    add("c_white", SPHERE, M["white"], xf(0.0, 0.0, -130.0, 0.0, 2.96, 2.12, 0.36))
    cylz("c_dark", M["dark"], 0.0, 0.0, -148.0, -140.0, 152.0, 110.0)

    # glass drum, elliptical
    cylz("c_glass", M["glass_b"], 0.0, 0.0, -360.0, -146.0, 128.0, 92.0)
    for k in range(8):
        a = k * 45.0
        px = 128.0 * math.cos(math.radians(a))
        py = 92.0 * math.sin(math.radians(a))
        box("c_dark", M["dark"], px - 3.5, px + 3.5, py - 3.5, py + 3.5, -358.0, -146.0, math.degrees(math.atan2(py, px)))
    for k in range(8):
        a0, a1 = k * 45.0, (k + 1) * 45.0
        for zz in (-350.0, -255.0):
            p = (128.0 * math.cos(math.radians(a0)), 92.0 * math.sin(math.radians(a0)), zz)
            q = (128.0 * math.cos(math.radians(a1)), 92.0 * math.sin(math.radians(a1)), zz)
            add("c_dark", CUBE, M["dark"], beam_t(p, q, 5.0, 7.0))

    # doors on both sides, floor ring with LED, skirt
    for s in (-1.0, 1.0):
        box("c_glass", M["glass"], -50.0, 50.0, s * 92.0 - 2.0, s * 92.0 + 2.0, -348.0, -160.0)
        box("c_dark", M["dark"], -54.0, 54.0, s * 96.0 - 2.0, s * 96.0 + 2.0, -352.0, -346.0)
        box("c_dark", M["dark"], -54.0, 54.0, s * 96.0 - 2.0, s * 96.0 + 2.0, -164.0, -158.0)
        box("c_led", M["glow"], -2.0, 2.0, s * 97.0 - 1.0, s * 97.0 + 1.0, -300.0, -210.0)
    cylz("c_dark", M["dark"], 0.0, 0.0, -374.0, -360.0, 138.0, 99.0)
    cylz("c_white", M["white"], 0.0, 0.0, -388.0, -374.0, 132.0, 95.0)
    cylz("c_led", M["glow"], 0.0, 0.0, -362.0, -359.0, 139.0, 100.0)
    # pass: interior floor, ceiling glow, door sills, skirt stripe (all inside the cabin's own volume)
    cylz("c_floor", M["stone_w"], 0.0, 0.0, -360.0, -356.5, 124.0, 88.0)
    cylz("c_ceil", M["bulb"], 0.0, 0.0, -156.0, -153.0, 64.0, 46.0)
    for s in (-1.0, 1.0):
        box("c_dark", M["dark"], -56.0, 56.0, s * 96.0 - 4.0, s * 96.0 + 4.0, -361.0, -357.5)
    cylz("c_stripe", M["glow_w"], 0.0, 0.0, -380.0, -378.0, 133.0, 96.0)
    # interior: two benches and a ceiling
    cylz("c_white", M["white"], 0.0, 0.0, -152.0, -146.0, 120.0, 86.0)
    for s in (-1.0, 1.0):
        box("c_seat", M["white"], s * 105.0 - 25.0, s * 105.0 + 25.0, -45.0, 45.0, -352.0, -330.0)
        box("c_dark", M["dark"], s * 105.0 - 20.0, s * 105.0 + 20.0, -42.0, 42.0, -360.0, -352.0)

    try:
        a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
        for key, (sm, mats, ts) in parts.items():
            add_ism_component(a, sm, mats, ts, shadow=key not in ("c_glass", "c_led"), world_space=False)
        a.set_actor_label(f"{P}cabin_{n}")
        a.set_folder_path(FOLDER + "/Cabins")
        try:
            a.set_editor_property("tags", [unreal.Name(t) for t in
                                           ("WurkCableCabin", "WurkRideCar", "ride:" + RIDE,
                                            "car:%d" % n, "seat:%d" % SEAT)])
        except Exception as e:  # noqa: BLE001
            log(f"  note: cabin tags not set on {P}cabin_{n}: {e}")
        count("cabins")
        return True
    except Exception as e:  # noqa: BLE001
        log(f"cabin {n} not made: {e}")
        return False


# ------------------------------------------------------------------ ride contract (SWARM row 1193)
def ride_actor(label, x, y, z, yaw, tags, pitch=0.0):
    """One ride-contract actor (a station box or a route point) with its tags. Returns True if made."""
    try:
        a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
        a.set_actor_label(label)
        a.set_folder_path(FOLDER + "/Rides")
        a.set_editor_property("tags", [unreal.Name(t) for t in tags])
        count("ride_marks")
        return True
    except Exception as e:  # noqa: BLE001
        log(f"  note: ride actor {label} not made: {e}")
        return False


def ride_contract(fa, fb, pts):
    """The two WurkRideStation boxes and the WurkRidePoint chain along the cable (every 4 m)."""
    made = 0
    for (f, tag) in ((fa, "bayfront"), (fb, "gardens")):
        p = f.w(0.0, 395.0)
        if ride_actor(f"{P}station_{tag}", p[0], p[1], f.z0 + PLAT, f.yaw,
                      ("WurkRideStation", "type:cable", "ride:" + RIDE)):
            made += 1
    log(f"ride stations: {made} of 2 tagged WurkRideStation type:cable")
    samples = cable_samples(pts)
    cum = cable_arclength(samples)
    total = cum[-1]
    n = 0
    s = 0.0
    while s <= total + 1.0:
        x, y, z, yw = point_at(samples, cum, s)
        x2, y2, z2, _ = point_at(samples, cum, min(s + 60.0, total))
        pitch = math.degrees(math.atan2(z2 - z, math.hypot(x2 - x, y2 - y))) if s + 1.0 < total else 0.0
        ride_actor(f"{P}trk_{RIDE}_{n:04d}", x, y, z, yw,
                   ("WurkRidePoint", "i:%d" % n, "ride:" + RIDE), pitch=pitch)
        n += 1
        s += 400.0
    log(f"ride points: {n} WurkRidePoint actors along {total:.0f} cm of cable, every 4 m")


# ------------------------------------------------------------------ planting
def tree(f, b, key, u, v, z, s, rng):
    """A real tree from the project's tree-part meshes, standing on local z."""
    x, y = f.w(u, v)
    th = 330.0 * s
    b.mesh(key + "_trunk", ME["trunk"], M["bark"], xf(x, y, z + th / 2.0, rng.uniform(0, 360),
                                                     0.16 * s, 0.16 * s, th / 100.0))
    b.mesh(key + "_flare", ME["flare"], M["bark"], xf(x, y, z + 5.0, rng.uniform(0, 360),
                                                     0.24 * s, 0.24 * s, 0.12 * s))
    for i in range(4):
        a = rng.uniform(0, 360)
        ln = rng.uniform(90.0, 160.0) * s
        p = (x, y, z + th * 0.85)
        q = (x + ln * 0.5 * math.cos(math.radians(a)), y + ln * 0.5 * math.sin(math.radians(a)), z + th + ln * 0.5)
        b.mesh(key + "_limb", ME["limb"], M["bark"], cyl_t(p, q, 6.0 * s))
    n = max(8, int(12 * s))
    for i in range(n):
        a = rng.uniform(0, 360)
        rr = rng.uniform(25.0, 105.0) * s
        hh = th * rng.uniform(0.80, 1.40)
        w = rng.uniform(0.55, 1.05) * s
        b.mesh(key + "_leaf", ME["leafA"] if i % 2 else ME["leafB"], M["leaf_t"] if i % 3 else M["leaf_t2"],
               xf(x + rr * math.cos(math.radians(a)), y + rr * math.sin(math.radians(a)), z + hh,
                  rng.uniform(0, 360), w, w, w * 0.75))
    count("trees")


def shrub(f, b, key, u, v, z, s, rng, mat="leaf_a"):
    x, y = f.w(u, v)
    for i in range(3):
        w = s * rng.uniform(0.7, 1.1)
        b.mesh(key, ME["leafA"] if i % 2 else ME["leafB"], M[mat],
               xf(x + rng.uniform(-18, 18) * s, y + rng.uniform(-18, 18) * s, z + w * 22.0,
                  rng.uniform(0, 360), w, w, w * 0.7))
    count("shrubs")


# ------------------------------------------------------------------ the station
def build_station(tag, site, yaw, clear, b, name, bar_name, rng):
    """The station at `site`: piers, deck, glass hall, bullwheel, spiral stair and rooftop bar terrace."""
    x, y, z0 = site[0], site[1], site[2]
    f = Fr(x, y, yaw, z0)
    probes = list(LEGS) + [(-700.0, 0.0), (-700.0, -270.0), (-700.0, 270.0)]
    grounds = []
    for (u, v) in probes:
        g = clear.ground(*f.w(u, v))
        if g is None:
            log(f"skip station {tag}: no ground under ({u:.0f}, {v:.0f})")
            return False
        grounds.append(g)
    gmin = min(grounds) - z0

    # ---- piers and deck (the deck is cut round the stair drum)
    for i, (u, v) in enumerate(LEGS):
        g = grounds[i] - z0
        f.box(b, "pier", M["concrete_w"], u - 60, u + 60, v - 60, v + 60, g - 50.0, DECK - 12.0)
        f.box(b, "pier_collar", M["dark"], u - 72, u + 72, v - 72, v + 72, DECK - 74.0, DECK - 58.0)
    f.box(b, "deck", M["concrete_w"], -1100, -980, -650, 650, DECK - 60, DECK)
    f.box(b, "deck", M["concrete_w"], -420, 1100, -650, 650, DECK - 60, DECK)
    f.box(b, "deck", M["concrete_w"], -980, -420, 280, 650, DECK - 60, DECK)
    f.box(b, "deck", M["concrete_w"], -980, -420, -650, -280, DECK - 60, DECK)
    for (u0, u1, v0, v1) in ((-1104, 1104, -654, -646), (-1104, 1104, 646, 654),
                            (-1104, -1096, -646, 646), (1096, 1104, -646, 646)):
        f.box(b, "deck_nose", M["stone_w"], u0, u1, v0, v1, DECK - 4, DECK + 2)
    for s in (-1.0, 1.0):
        f.box(b, "plat", M["stone_w"], -950, 950, s * 290, s * 500, DECK, PLAT)
        f.box(b, "plat_tactile", M["glow_w"], -950, 950, s * 290, s * 302, PLAT, PLAT + 1.0, shadow=False)
        f.box(b, "plat_edge", M["dark"], -950, 950, s * 488, s * 500, PLAT, PLAT + 4.0)

    # ---- glass hall
    for s in (-1.0, 1.0):
        uu = s * 1000.0
        for k in range(-5, 5):
            v0, v1 = k * 100.0, (k + 1) * 100.0
            if s > 0 and abs((v0 + v1) / 2.0) < 330.0:
                f.box(b, "wall_low", M["glass"], uu - 2, uu + 2, v0, v1, DECK + 2, DECK + 100)
                continue
            f.box(b, "wall", M["glass"], uu - 2, uu + 2, v0, v1, DECK + 2, HALL_TOP - 40)
        for k in range(-5, 6):
            f.box(b, "mullion", M["dark"], uu - 4, uu + 4, k * 100.0 - 4, k * 100.0 + 4, DECK, HALL_TOP - 30)
    for s in (-1.0, 1.0):
        vv = s * 500.0
        for k in range(-5, 5):
            f.box(b, "wall", M["glass"], k * 200.0, (k + 1) * 200.0, vv - 2, vv + 2, DECK + 2, HALL_TOP - 40)
        for k in range(-5, 6):
            f.box(b, "mullion", M["dark"], k * 200.0 - 4, k * 200.0 + 4, vv - 4, vv + 4, DECK, HALL_TOP - 30)
    for s in (-1.0, 1.0):
        f.box(b, "transom", M["dark"], s * 1000 - 5, s * 1000 + 5, -500, 500,
              (DECK + HALL_TOP) / 2 - 4, (DECK + HALL_TOP) / 2 + 4)
        f.box(b, "transom", M["dark"], -1000, 1000, s * 500 - 5, s * 500 + 5,
              (DECK + HALL_TOP) / 2 - 4, (DECK + HALL_TOP) / 2 + 4)
    # pass: sill and head rails so each glass run reads as a framed wall, not floating panes
    for s in (-1.0, 1.0):
        f.box(b, "sill", M["dark"], s * 1000 - 5, s * 1000 + 5, -500, 500, DECK, DECK + 10)
        f.box(b, "head", M["dark"], s * 1000 - 5, s * 1000 + 5, -500, 500, HALL_TOP - 50, HALL_TOP - 40)
        f.box(b, "sill", M["dark"], -1000, 1000, s * 500 - 5, s * 500 + 5, DECK, DECK + 10)
        f.box(b, "head", M["dark"], -1000, 1000, s * 500 - 5, s * 500 + 5, HALL_TOP - 50, HALL_TOP - 40)
    # cable opening frame at the line end, with the sheave beam the cable rides in the hall
    f.box(b, "portal", M["dark"], 990, 1010, -350, -330, DECK + 90, HALL_TOP - 20)
    f.box(b, "portal", M["dark"], 990, 1010, 330, 350, DECK + 90, HALL_TOP - 20)
    f.box(b, "portal", M["dark"], 990, 1010, -350, 350, HALL_TOP - 40, HALL_TOP - 20)
    f.box(b, "portal_beam", M["dark"], 975, 1025, -330, 330, PORTAL_H - 44, PORTAL_H - 12)
    for s in (-1.0, 1.0):
        f.add(b, "portal_sheave", CYL, M["steel"], 1000.0, s * 130.0, PORTAL_H - 28.0, roll=90.0,
              sx=0.5, sy=0.5, sz=0.14)
    # roof slab and fascia
    f.box(b, "roof", M["white"], -1120, 1120, -670, 670, HALL_TOP - 40, HALL_TOP)
    f.box(b, "fascia", M["dark"], -1130, 1130, -680, 680, HALL_TOP - 42, HALL_TOP + 2)
    for (u0, u1, v0, v1) in ((-1130, 1130, -682, -680), (-1130, 1130, 680, 682),
                            (-1132, -1130, -680, 680), (1130, 1132, -680, 680)):
        f.box(b, "roof_led", M["glow"], u0, u1, v0, v1, HALL_TOP - 30, HALL_TOP - 26, shadow=False)
    f.box(b, "name_panel", M["dark"], 1132, 1138, -300, 300, HALL_TOP - 38, HALL_TOP - 6)
    text(f"name_{name}", name, f, 1141.0, 0.0, HALL_TOP - 22.0, 0.0, 16.0)
    for uu in range(-1000, 1001, 200):
        f.box(b, "deck_seam", M["dark"], uu - 1, uu + 1, -656, -654, DECK - 56, DECK - 4)
        f.box(b, "deck_seam", M["dark"], uu - 1, uu + 1, 654, 656, DECK - 56, DECK - 4)
    for uu in range(-900, 901, 300):
        for vv in (-600.0, 600.0):
            f.cyl(b, "downlight", M["glow"], uu, vv, HALL_TOP - 48, HALL_TOP - 44, 12.0, shadow=False)

    # ---- bullwheel, drive, tension carriage
    for s in (-1.0, 1.0):
        f.cyl(b, "bullwheel", M["steel"], 0.0, s * 130.0, CABLE_H - 24, CABLE_H, 110.0)
        f.cyl(b, "bullwheel_hub", M["dark"], 0.0, s * 130.0, CABLE_H - 60, CABLE_H + 10, 35.0)
        f.box(b, "bullwheel_guard", M["dark"], -130, 130, s * 130.0 - 8, s * 130.0 + 8, CABLE_H + 10, CABLE_H + 20)
    f.box(b, "drive", M["dark"], -330, -230, 40, 220, DECK + 20, DECK + 140)
    f.box(b, "drive_motor", M["metal"], -320, -240, 60, 200, DECK + 140, DECK + 210)
    f.box(b, "tension", M["dark"], -120, 120, -220, 220, DECK - 140, DECK - 70)
    for s in (-1.0, 1.0):
        f.box(b, "tension_rail", M["steel"], -160, 160, s * 240.0 - 10, s * 240.0 + 10, DECK - 150, DECK - 130)

    # ---- spiral stair in a glass drum, up through an opening in the deck
    du = -700.0
    f.cyl(b, "stair_col", M["dark"], du, 0.0, gmin - 40.0, DECK - 10.0, 26.0)
    nst = max(24, int((DECK - gmin) / 17.0))
    rise = (DECK - gmin) / nst
    prev_rail = None
    for k in range(nst):
        a = math.radians(k * (720.0 / nst))
        zz = gmin + (k + 1) * rise
        cu, cv = du + 145.0 * math.cos(a), 145.0 * math.sin(a)
        f.box(b, "stair_step", M["stone_w"], cu - 72, cu + 72, cv - 33, cv + 33, zz - rise + 1.0, zz,
              yaw=math.degrees(a))
        rp = (du + 228.0 * math.cos(a), 228.0 * math.sin(a), zz + 92.0)
        f.box(b, "stair_post", M["steel"], rp[0] - 2, rp[0] + 2, rp[1] - 2, rp[1] + 2, zz, zz + 92.0)
        if prev_rail is not None:
            f.beam(b, "stair_rail", M["steel"], prev_rail, rp, 4.0)
        prev_rail = rp
    for k in range(8):
        amid = k * 45.0
        cu, cv = du + 250.0 * math.cos(math.radians(amid)), 250.0 * math.sin(math.radians(amid))
        f.box(b, "stair_glass", M["glass"], cu - 104, cu + 104, cv - 1, cv + 1, gmin - 10.0, DECK,
              yaw=amid + 90.0, shadow=False)
        mu, mv = du + 270.0 * math.cos(math.radians(amid)), 270.0 * math.sin(math.radians(amid))
        f.box(b, "stair_mullion", M["dark"], mu - 3, mu + 3, mv - 3, mv + 3, gmin - 10.0, DECK + 110.0)
    f.box(b, "stair_rail", M["steel"], -426, -420, -270, 270, DECK, DECK + 110)
    f.box(b, "stair_rail_glass", M["glass"], -425, -421, -268, 268, DECK + 10, DECK + 100, shadow=False)

    # ---- platform detail: benches, wayfinding totems, gate line, ticket kiosk, ceiling light lines
    for s in (-1.0, 1.0):
        for uu in (-720.0, -120.0, 520.0):
            f.box(b, "bench_frame", M["dark"], uu - 84, uu + 84, s * 350.0 - 14, s * 350.0 + 14, PLAT, PLAT + 38)
            f.box(b, "bench_seat", M["white"], uu - 90, uu + 90, s * 350.0 - 18, s * 350.0 + 18, PLAT + 38, PLAT + 44)
            f.box(b, "bench_back", M["white"], uu - 90, uu + 90, s * 372.0 - 4, s * 372.0 + 4, PLAT + 44, PLAT + 80)
        for uu in (-900.0, 900.0):
            f.box(b, "totem", M["dark"], uu - 20, uu + 20, s * 430.0 - 6, s * 430.0 + 6, PLAT, PLAT + 240)
            f.box(b, "totem_face", M["glow_w"], uu - 15, uu + 15, s * 430.0 - 7, s * 430.0 - 6, PLAT + 120, PLAT + 220,
                  shadow=False)
        for gu in (-320.0, -260.0, -200.0):
            f.box(b, "gate", M["dark"], gu - 8, gu + 8, s * 320.0 - 40, s * 320.0 + 40, PLAT, PLAT + 115)
            f.box(b, "gate_led", M["glow"], gu - 8, gu + 8, s * 320.0 - 40, s * 320.0 + 40, PLAT + 115, PLAT + 118,
                  shadow=False)
        f.box(b, "kiosk", M["white"], 740, 940, s * 400.0 - 55, s * 400.0 + 55, PLAT, PLAT + 105)
        f.box(b, "kiosk_top", M["stone_w"], 730, 950, s * 400.0 - 62, s * 400.0 + 62, PLAT + 105, PLAT + 111)
        f.box(b, "kiosk_glass", M["glass"], 720, 960, s * 400.0 - 2, s * 400.0 + 2, PLAT + 111, PLAT + 200)
    for uu in (-800.0, -400.0, 0.0, 400.0, 800.0):
        f.box(b, "ceil_light", M["glow"], uu - 150, uu + 150, -20, 20, HALL_TOP - 62, HALL_TOP - 58, shadow=False)

    # ---- roof terrace and bar
    terrace(f, b, rng, name, bar_name)
    count("station" + tag)
    return True


def railing_rect(f, b, u0, u1, v0, v1, z, h=110.0):
    """Glass parapet on steel posts round a rectangle (posts every ~2 m, panes between, a steel cap)."""
    for kind, fixed in (("u", v0), ("u", v1), ("v", u0), ("v", u1)):
        a0, a1 = (u0, u1) if kind == "u" else (v0, v1)
        n = max(1, int(round((a1 - a0) / 200.0)))
        for k in range(n):
            p0 = a0 + (a1 - a0) * k / n
            p1 = a0 + (a1 - a0) * (k + 1) / n
            if kind == "u":
                f.box(b, "parapet_glass", M["glass"], p0 + 2, p1 - 2, fixed - 1, fixed + 1, z + 4, z + h - 6,
                      shadow=False)
                f.box(b, "parapet_cap", M["steel"], p0, p1, fixed - 4, fixed + 4, z + h - 6, z + h)
            else:
                f.box(b, "parapet_glass", M["glass"], fixed - 1, fixed + 1, p0 + 2, p1 - 2, z + 4, z + h - 6,
                      shadow=False)
                f.box(b, "parapet_cap", M["steel"], fixed - 4, fixed + 4, p0, p1, z + h - 6, z + h)
        for k in range(n + 1):
            t = a0 + (a1 - a0) * k / n
            if kind == "u":
                f.box(b, "parapet_post", M["dark"], t - 5, t + 5, fixed - 5, fixed + 5, z, z + h)
            else:
                f.box(b, "parapet_post", M["dark"], fixed - 5, fixed + 5, t - 5, t + 5, z, z + h)


def terrace(f, b, rng, name, bar_name):
    """The rooftop bar terrace: paving, parapet, bar with lit bottles, stools, lounge, tables, planting, lights."""
    R = ROOF
    f.box(b, "terr_pave", M["pave"], -1120, 1120, -670, 670, HALL_TOP, R)
    f.box(b, "terr_band", M["stone"], -1120, 1120, -670, -650, R, R + 1.0, shadow=False)
    railing_rect(f, b, -1085, 1085, -635, 635, R)

    # pergola over the bar
    for pu in (-880.0, -300.0):
        for pv in (-440.0, 120.0):
            f.box(b, "perg_post", M["white"], pu - 7, pu + 7, pv - 7, pv + 7, R, R + 300)
    f.box(b, "perg_beam", M["white"], -890, -290, -447, -433, R + 292, R + 306)
    f.box(b, "perg_beam", M["white"], -890, -290, 113, 127, R + 292, R + 306)
    f.box(b, "perg_beam", M["white"], -888, -874, -440, 120, R + 292, R + 306)
    f.box(b, "perg_beam", M["white"], -306, -292, -440, 120, R + 292, R + 306)
    vv = -430.0
    while vv < 120.0:
        f.box(b, "perg_slat", M["white"], -880, -300, vv, vv + 12, R + 300, R + 310)
        vv += 34.0
    f.box(b, "perg_led", M["glow"], -860, -320, -432, -428, R + 288, R + 291, shadow=False)

    # bar counter: stone body, pale top with a nosing, LED, foot rail
    cb = -60.0
    f.box(b, "bar_body", M["granite"], -820, -320, cb - 60, cb + 30, R, R + 105)
    f.box(b, "bar_top", M["stone_w"], -830, -310, cb - 66, cb + 40, R + 105, R + 111)
    f.box(b, "bar_nose", M["white"], -830, -310, cb - 68, cb - 66, R + 106, R + 110)
    f.box(b, "bar_led", M["glow"], -820, -320, cb - 61, cb - 60, R + 98, R + 101, shadow=False)
    f.box(b, "bar_foot", M["steel"], -800, -340, cb - 78, cb - 74, R + 24, R + 27)
    # pass: vertical battens on the bar front for a crafted read
    for uu in range(-800, -319, 60):
        f.box(b, "bar_batten", M["dark"], uu - 3, uu + 3, cb + 30, cb + 33, R + 6, R + 99)
    for uu in (-780.0, -660.0, -540.0, -420.0, -360.0):
        f.box(b, "bar_foot_arm", M["steel"], uu - 2, uu + 2, cb - 76, cb - 60, R + 24, R + 27)
    # back bar: cabinet, top, mirror, two shelves of lit bottles
    bb = -370.0
    f.box(b, "back_body", M["dark"], -820, -320, bb - 46, bb, R, R + 100)
    f.box(b, "back_top", M["stone_w"], -830, -310, bb - 52, bb + 8, R + 100, R + 105)
    f.box(b, "back_mirror", M["glass_dark"], -800, -340, bb + 8, bb + 10, R + 108, R + 230)
    for zz in (R + 135.0, R + 180.0):
        f.box(b, "back_shelf", M["steel"], -800, -340, bb + 8, bb + 26, zz, zz + 3)
        # pass: warm strip under each shelf front so the bottles glow at night
        f.box(b, "shelf_led", M["bulb"], -800, -340, bb + 23, bb + 25, zz - 2.0, zz, shadow=False)
        bottles(f, b, zz + 3.0, bb + 17.0, -790.0, -350.0)
    # pass: pelmet cap over the mirror with a warm wash
    f.box(b, "back_pelmet", M["dark"], -800, -340, bb + 6, bb + 12, R + 228.0, R + 236.0)
    f.box(b, "pelmet_led", M["bulb"], -800, -340, bb + 7, bb + 11, R + 226.5, R + 228.0, shadow=False)
    bottles(f, b, R + 111.0, cb + 16.0, -790.0, -350.0)
    # stools
    for k in range(5):
        stool(f, b, -770.0 + k * 105.0, cb + 80.0, R)
    # pendants over the counter
    for uu in (-730.0, -570.0, -410.0):
        f.box(b, "pend_wire", M["black"], uu - 1, uu + 1, cb - 20, cb - 18, R + 230, R + 292)
        f.ell(b, "pend_bulb", M["bulb"], uu, cb - 19, R + 222, 7.0, 7.0, 8.0)

    # lounge seating: two sofas facing each other, a coffee table, two chairs
    sofa(f, b, 420.0, -180.0, R, 90.0)
    sofa(f, b, 420.0, 180.0, R, -90.0)
    f.box(b, "coffee_top", M["stone_w"], 380, 460, -60, 60, R + 34, R + 40)
    f.box(b, "coffee_leg", M["dark"], 400, 440, -40, 40, R, R + 34)
    chair(f, b, 250.0, -120.0, R, 35.0)
    chair(f, b, 250.0, 120.0, R, -35.0)
    # high tables
    for (tu, tv) in ((60.0, 380.0), (60.0, -380.0)):
        f.cyl(b, "htable_stem", M["dark"], tu, tv, R, R + 100, 4.0)
        f.cyl(b, "htable_top", M["stone_w"], tu, tv, R + 100, R + 105, 34.0)
        f.cyl(b, "htable_foot", M["dark"], tu, tv, R, R + 3, 20.0)
        for s in (-1.0, 1.0):
            stool(f, b, tu + s * 60.0, tv, R)

    # planters with a tree and shrubs
    for (pu, pv, pt) in ((880.0, 480.0, True), (880.0, -480.0, False), (-940.0, 500.0, True)):
        f.box(b, "planter_box", M["planter"], pu - 70, pu + 70, pv - 70, pv + 70, R, R + 55)
        f.box(b, "planter_cope", M["stone_w"], pu - 74, pu + 74, pv - 74, pv + 74, R + 55, R + 60)
        f.box(b, "planter_soil", M["soil"], pu - 64, pu + 64, pv - 64, pv + 64, R + 52, R + 56)
        if pt:
            tree(f, b, "terr_tree", pu, pv, R + 54, 0.85, rng)
        else:
            shrub(f, b, "terr_shrub", pu, pv, R + 54, 0.7, rng, "leaf_b")

    # string lights from the pergola to the parapet
    for (a, c) in (((-300.0, 120.0, R + 292.0), (700.0, 620.0, R + 110.0)),
                   ((-880.0, 120.0, R + 292.0), (-300.0, 620.0, R + 110.0))):
        string_light(f, b, a, c)

    # the bar's lit name hanging under the pergola beam
    f.box(b, "sign_panel", M["dark"], -500, 100, 127, 133, R + 250, R + 294)
    text(f"bar_{name}", bar_name, f, -200.0, 136.0, R + 272.0, 90.0, 13.0)

    # warm light
    wx, wy = f.w(-580.0, 0.0)
    light(wx, wy, R + 300.0, 1300.0, 1500.0)
    wx, wy = f.w(420.0, 0.0)
    light(wx, wy, R + 260.0, 900.0, 1200.0)


def bottles(f, b, z, v, u0, u1):
    """A row of lit bottles on a shelf."""
    n = int((u1 - u0) / 22.0)
    for k in range(n):
        uu = u0 + (k + 0.5) * 22.0
        f.cyl(b, "bottle", M["glass_b"], uu, v, z, z + 20.0, 4.0)
        f.cyl(b, "bottle_liq" if k % 3 else "bottle_liq_warm", M["bulb"] if k % 3 else M["glow"],
              uu, v, z + 1.0, z + 14.0, 3.3)
        f.cyl(b, "bottle_neck", M["glass_b"], uu, v, z + 20.0, z + 27.0, 1.5)


def stool(f, b, u, v, z):
    f.cyl(b, "stool_base", M["dark"], u, v, z, z + 2.5, 18.0)
    f.cyl(b, "stool_stem", M["steel"], u, v, z + 2.5, z + 62.0, 2.6)
    f.cyl(b, "stool_ring", M["steel"], u, v, z + 20.0, z + 22.0, 14.0)
    f.cyl(b, "stool_seat", M["white"], u, v, z + 62.0, z + 68.0, 20.0)


def sofa(f, b, u, v, z, face):
    """A low outdoor sofa, 190 x 90, facing `face` (0 = +v)."""
    a = math.radians(face)
    c, s = math.cos(a), math.sin(a)
    f.box(b, "sofa_frame", M["dark"], u - 95, u + 95, v - 45, v + 45, z + 8, z + 20, yaw=face)
    for dv in (-26.0, 26.0):
        cu, cv = u + dv * c, v + dv * s
        f.box(b, "sofa_seat", M["white"], cu - 85, cu + 85, cv - 18, cv + 18, z + 20, z + 40, yaw=face)
    bu, bv = u - 53.0 * c, v - 53.0 * s
    f.box(b, "sofa_back", M["white"], bu - 95, bu + 95, bv - 8, bv + 8, z + 20, z + 75, yaw=face)


def chair(f, b, u, v, z, face):
    """A low lounge chair, square footprint, facing `face` (0 = +v), its back behind it."""
    a = math.radians(face)
    c, s = math.cos(a), math.sin(a)
    f.box(b, "chair_frame", M["dark"], u - 22, u + 22, v - 22, v + 22, z + 2, z + 32)
    f.box(b, "chair_seat", M["white"], u - 24, u + 24, v - 24, v + 24, z + 32, z + 40)
    bu, bv = u - 24.0 * c, v - 24.0 * s
    f.box(b, "chair_back", M["white"], bu - 22, bu + 22, bv - 4, bv + 4, z + 40, z + 78, yaw=face)


def string_light(f, b, p, q):
    """A catenary wire with warm bulbs from p to q (local coords)."""
    sag = 26.0
    n = 14
    prev = None
    for k in range(n + 1):
        t = k / float(n)
        u = p[0] + (q[0] - p[0]) * t
        v = p[1] + (q[1] - p[1]) * t
        z = p[2] + (q[2] - p[2]) * t - 4.0 * sag * t * (1.0 - t)
        cur = (u, v, z)
        if prev is not None:
            f.beam(b, "string_wire", M["black"], prev, cur, 1.0)
        if 0 < k < n:
            f.ell(b, "string_bulb", M["bulb"], u, v, z - 4.0, 3.0, 3.0, 4.0)
        prev = cur


# ------------------------------------------------------------------ text and lights
TEXTS = []
LIGHTS = []


def text(label, words, f, u, v, z, face_rel, size):
    x, y = f.w(u, v)
    TEXTS.append((label, words, x, y, f.z0 + z, f.yaw + face_rel, size))


def light(x, y, z, intensity, radius):
    LIGHTS.append((x, y, z, intensity, radius))


def spawn_texts():
    n = 0
    for label, words, x, y, z, yaw, size in TEXTS:
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", words)
            except Exception:  # noqa: BLE001
                c.set_text(words)
            c.set_editor_property("world_size", float(size))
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
    for (x, y, z, inten, rad) in LIGHTS:
        try:
            a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            c = a.point_light_component
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            c.set_editor_property("intensity", float(inten))
            c.set_editor_property("attenuation_radius", float(rad))
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("temperature", 2700.0)
            c.set_editor_property("cast_shadows", False)
            a.set_actor_label(f"{P}light_{n}")
            a.set_folder_path(FOLDER + "/Lights")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"light {n} not made: {e}")
    count("lights", n)


# ------------------------------------------------------------------ run
def run():
    gone = 0
    for a in list(ea.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
                gone += 1
        except Exception:  # noqa: BLE001
            continue
    log(f"removed {gone} old {P}* actors")

    load_assets()
    clear = CC.Clearance(own_prefix=P, log=log)
    rng = random.Random(329)

    # ---- towers, following the ground
    towers = []
    for i, nom in enumerate(TOWER_NOM):
        prev = TOWER_NOM[i - 1] if i > 0 else ST_A
        nxt = TOWER_NOM[i + 1] if i + 1 < len(TOWER_NOM) else ST_B
        d = unit(prev, nxt)
        guard = (lambda c: plaza_ok(ST_A, c)) if i == 0 else None
        t = find_tower(nom, d, left(d), clear, guard)
        if t is None and guard is not None:
            t = find_tower(nom, d, left(d), clear)      # the plaza line is impossible here: build anyway
        if t is None:
            log(f"tower {i + 1} at ({nom[0]:.0f}, {nom[1]:.0f}): no clear base, skipped")
            continue
        g = t[2]
        towers.append([t[0], t[1], g, g + TOWER_H])
        log(f"tower {i + 1}: ({t[0]:.0f}, {t[1]:.0f}) ground {g:.1f}, cable {g + TOWER_H:.1f}")
    if not towers:
        log("no tower base was clear: nothing built")
        return
    count("towers", len(towers))

    # ---- stations
    yaw_a = math.degrees(math.atan2(towers[0][1] - ST_A[1], towers[0][0] - ST_A[0]))
    yaw_b = math.degrees(math.atan2(towers[-1][1] - ST_B[1], towers[-1][0] - ST_B[0]))
    sites_a = [s for s in SITES_A if plaza_ok(s, (towers[0][0], towers[0][1]))] or SITES_A
    sa = find_station(sites_a, yaw_a, clear, "bayfront")
    if sa is None:
        log("bayfront station: no clear site, nothing built")
        return
    sb = find_station(SITES_B, yaw_b, clear, "gardens")
    if sb is None:
        log("gardens station: no clear site, nothing built")
        return
    fa = Fr(sa[0], sa[1], yaw_a, sa[2])
    fb = Fr(sb[0], sb[1], yaw_b, sb[2])
    log(f"station bayfront: ({sa[0]:.0f}, {sa[1]:.0f}) ground {sa[2]:.1f}, yaw {yaw_a:.1f}")
    log(f"station gardens: ({sb[0]:.0f}, {sb[1]:.0f}) ground {sb[2]:.1f}, yaw {yaw_b:.1f}")

    # ---- cable height plan
    pts = route_vertices(towers, sa, sb, fa, fb)
    caps = [pts[0][2], pts[1][2]] + [t[2] + TOWER_MAX for t in towers] + [pts[-2][2], pts[-1][2]]
    solve_heights(pts, caps, clear)
    lift_spans(pts, caps, clear)

    # ---- carve the cable into segments and clear them
    towers_b = Batch(FOLDER + "/Towers", "tower")
    for i, t in enumerate(towers):
        t[3] = pts[i + 2][2]
        d = dir_at(pts, i + 2)
        build_tower((t[0], t[1], t[2]), t[3], math.degrees(math.atan2(d[1], d[0])), towers_b)
        clear.claim(t[0] - 105.0, t[0] + 105.0, t[1] - 105.0, t[1] + 105.0, t[2] - 60.0, t[3] - 60.0)
    tk, tn = towers_b.flush()
    log(f"towers: {len(towers)} built, {tn} instanced parts in {tk} actors")
    # pass: one warm shadowless uplight at each tower base so the pylons read at night
    for t in towers:
        light(t[0], t[1] + 260.0, t[2] + 30.0, 600.0, 850.0)
    log(f"tower uplights: {len(towers)}")

    cable_b = Batch(FOLDER + "/Cable", "cable")
    line_cabins = 0
    for ci, side in enumerate((-1.0, 1.0)):
        cpts = []
        for i, p in enumerate(pts):
            lf = left(dir_at(pts, i))
            cpts.append([p[0] + lf[0] * side * CABLE_SEP, p[1] + lf[1] * side * CABLE_SEP, p[2]])
        samples = cable_samples(cpts)
        cum = cable_arclength(samples)
        total = cum[-1]
        seg_ok = 0
        seg_skip = 0
        for i in range(len(samples) - 1):
            p, q = samples[i], samples[i + 1]
            x0, x1 = min(p[0], q[0]) - 40.0, max(p[0], q[0]) + 40.0
            y0, y1 = min(p[1], q[1]) - 40.0, max(p[1], q[1]) + 40.0
            z0, z1 = min(p[2], q[2]) - 40.0, max(p[2], q[2]) + 40.0
            if not clear.is_clear(x0, x1, y0, y1, z0, z1, what=""):
                seg_skip += 1
                continue
            cable_b.add("strand", CYL, [M["dark"]], cyl_t(p, q, 4.0))
            seg_ok += 1
        count("cable_segments", seg_ok)
        if seg_skip:
            log(f"cable {ci + 1}: {seg_skip} segments skipped (blocked), {seg_ok} laid")
        else:
            log(f"cable {ci + 1}: {seg_ok} segments laid")

        # cabins spaced along this cable, clear of towers and the station ends
        tw_arcs = []
        for t in towers:
            best = min(range(len(samples)), key=lambda k: (samples[k][0] - t[0]) ** 2 + (samples[k][1] - t[1]) ** 2)
            tw_arcs.append(cum[best])
        made = 0
        for k in range(6):
            s0 = total * (0.10 + 0.15 * k) + (0.05 * total if side > 0 else 0.0)
            if s0 > total * 0.90:
                continue
            for ds in (0.0, 600.0, -600.0, 1200.0, -1200.0, 1800.0, -1800.0):
                s = s0 + ds
                if s < 3000.0 or s > total - 3000.0:
                    continue
                if any(abs(s - ta) < 2400.0 for ta in tw_arcs):
                    continue
                x, y, z, yw = point_at(samples, cum, s)
                ca = math.radians(yw)
                hx = abs(math.cos(ca)) * 170.0 + abs(math.sin(ca)) * 130.0
                hy = abs(math.sin(ca)) * 170.0 + abs(math.cos(ca)) * 130.0
                if not clear.is_clear(x - hx, x + hx, y - hy, y + hy, z - 430.0, z - 5.0, what=""):
                    continue
                if build_cabin(line_cabins + 1, x, y, z, yw):
                    line_cabins += 1
                    made += 1
                break
        log(f"cable {ci + 1}: {made} cabins on the line")

    # ---- station cabin, standing at the platform
    n = line_cabins
    for (f, tag) in ((fa, "bayfront"), (fb, "gardens")):
        p = f.w(430.0, 130.0)
        z = f.z0 + CABLE_H
        if not clear.is_clear(p[0] - 170.0, p[0] + 170.0, p[1] - 170.0, p[1] + 170.0, z - 430.0, z,
                              what=f"station cabin {tag}"):
            continue
        n += 1
        if not build_cabin(n, p[0], p[1], z, f.yaw):
            n -= 1
            log(f"station cabin {tag} not made")

    ck, cn = cable_b.flush()
    log(f"cables: {cn} strand segments in {ck} actors")

    # ---- stations
    ba = Batch(FOLDER + "/StationBayfront", "sA")
    bb = Batch(FOLDER + "/StationGardens", "sB")
    try:
        build_station("bayfront", sa, yaw_a, clear, ba, "BAYFRONT", "HARBOUR LIGHT", rng)
        clear.claim(*sa[3])
        ak, an = ba.flush()
        log(f"station bayfront: {an} parts in {ak} actors")
    except Exception as e:  # noqa: BLE001
        log(f"station bayfront FAILED: {e} {traceback.format_exc()[-900:]}")
    try:
        build_station("gardens", sb, yaw_b, clear, bb, "HILLTOP GARDENS", "THE UPLIFT", rng)
        clear.claim(*sb[3])
        bk, bn = bb.flush()
        log(f"station gardens: {bn} parts in {bk} actors")
    except Exception as e:  # noqa: BLE001
        log(f"station gardens FAILED: {e} {traceback.format_exc()[-900:]}")

    # ---- ride contract: a station box at each end and the route points along the cable
    ride_contract(fa, fb, pts)

    spawn_texts()
    spawn_lights()
    log("hides: none (the section lists no hide-not-delete)")
    log("counts: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e} {traceback.format_exc()[-1500:]}")
unreal.log("WCCX " + " | ".join(L))
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write(chr(10).join(L))
except Exception:  # noqa: BLE001
    pass
