"""fix_par_gondola_sky_line: par_gondola_sky_line.py (SWARM row 1060) as a `cable` ride (SWARM row 1193).

SWARM.md job table, row 1193, word for word:
"Script-fix rows so every cable car, gondola and zipline is a `cable` ride: `wonder_cablecar` (329),
`par_gondola_sky_line` (1060), `par_ziplines` (378 and 651), and any other zip or cable line the scripts
build: route points along the cable, cabins or harness seats as ride cars, a station at each end."

This is a copy of par_gondola_sky_line.py with ONLY the ride contract changed (SWARM.md, "Everything
works: the Dec 17 attractions and making the city usable"): the same prefix, folder, stations, towers,
cables and cabins, nothing moved and no new footprints. Changes:
- the cabins keep their tags and also get `WurkRideCar`, `ride:pgslx_cable`, `car:<n>` and `seat:<cm>`
  (the seat drop below each cabin's grip origin);
- one `WurkRideStation` box on each station platform, tagged `type:cable` and `ride:pgslx_cable`;
- a chain of route point actors along the cable centreline, labelled `pgslx_trk_pgslx_cable_<0000>` and
  tagged `WurkRidePoint`, `i:<n>` and `ride:pgslx_cable`, one every 4 m (within the contract's 2-5 m)
  following the sagged cable, yaw along it and pitch its slope.
The original script follows.

SWARM.md job table, row 1060, word for word:
"| 1060 | `par_gondola_sky_line` | Sky gondola (rideable): a cable gondola from the marina to a hilltop lounge | `pgslx_` | `City/Paradise/SkyGondola` |  | open |"

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang out like
clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix pgslx_, folder City/Paradise/SkyGondola; engine shapes and existing materials only, no
new assets):
- THE SKY LINE, one aerial gondola from the marina on the bay front up to a hilltop lounge on the hills across the
  water:
  - the marina station on the bay-front boardwalk beside the marina landing: a pier-raised deck with a mullioned
    glass hall, the two bullwheels, the drive and tension carriage, a portal with sheaves where the cables leave,
    boarding platforms with tactile edges, benches, wayfinding totems, gate line and a ticket kiosk, a spiral
    stair in a glass drum up from the ground, and a roof deck with a dockside bar counter, stools, planters and a
    lit name sign;
  - the hilltop station on the far hills: the same hall, and on its roof the hilltop lounge - a pergola bar with
    a counter, lit bottle shelves and stools, two facing sofas round a coffee table, a fire table with chairs,
    high tables, planted palms and shrubs, festoon lights, a brass telescope at the view rail looking back over
    the bay to the city, and a lit invented-name sign;
  - up to two lattice steel towers standing the cable off the hillside between the shore and the hilltop
    station, each on a stone plinth with a tapered mast, ring frames, X bracing, sheave heads for both cables, a
    work platform, a ladder and a beacon;
  - two cables 320 cm apart on the sagged line marina -> towers -> hilltop, heights solved so the cable keeps
    its clearance over the traced ground and lifted where a standing piece blocks a span, every laid segment
    checked with Clearance before it is queued;
  - rideable cabins: separate actors pgslx_cabin_<n>, origin at the cable grip, tagged WurkCableCabin and
    WurkSkyGondolaCabin, spaced along both cables plus one standing at each station platform with its floor at
    the platform top. The run log lists each cabin's arc position and both cable lengths so the PC can put them
    on the loop (out on one cable, back on the other, round the bullwheels). Cabins stand still here; the script
    itself never animates anything.

Where (found at run time, nothing guessed):
- Marina station: candidate pads along the bay-front boardwalk south of the marina landing (x 5300..6300,
  y 3000..6400, the bay's west bank), each needing traced ground on the bay front (boardwalk or promenade,
  z -4100..-3300), a level pad and a clear footprint. The marina itself is over the water, so the Clearance is made
  with allow_water=True (the city_marina.py precedent, its own job is the only one allowed over the water); every
  pier still needs real ground under it.
- Hilltop station: from the marina pad, headings across the bay are marched outward over the water until traced
  ground comes out of the bay water and stays dry for 100 m (the par_glamping.py far-coast technique, 41 km out
  and beyond). The water crossing must be at least 120 m. Inland of that shore, ground is sampled out to 240 m and
  the highest point taken; it must rise at least 5 m above the shore. The station pad there (dry ground under
  every pier, spread at most 4 m, a clear footprint) is the hilltop; if it fails, the next offset or heading is
  tried. Nothing is built if no hill site is found.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pgslx_, and nothing else. It never
  moves, hides, re-materials or deletes anything it did not make. Its "Removes" is nothing; it hides nothing.
  Materials are all loaded and checked before anything is destroyed.
- Every footprint (station, tower, each cable segment, each cabin) is checked with city_clear.Clearance before
  anything is placed for it and claimed afterwards. Heights stand on clear.ground(x, y) traces only, never a
  guessed height. Repeated parts are instanced (one ISM actor per part, mesh and material); each cabin is one
  actor with instanced parts.
- Units are centimetres, z is up. No people, no real brands, invented names only, no browns on furniture. Point
  lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/fix_par_gondola_sky_line.py"
Log: fix_par_gondola_sky_line.txt next to this script.
Model: SubQ Savant 1.4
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

P = "pgslx_"
FOLDER = "City/Paradise/SkyGondola"
LOG = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
L = []
COUNT = {}

# Ride contract (SWARM row 1193): the id starts with the job prefix. seat:<cm> is the seat drop from the
# actor origin (the cable grip) down to the bench top, which sits 288 cm under the grip in this cabin.
RIDE = P + "cable"
SEAT = 288.0

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WATER_Z = -3750.0             # bay water surface (tower_city_bay.py WZ)

# ------------------------------------------------------------------ the line
CABLE_SEP = 160.0             # half the distance between the two cables
SAG_FRAC, SAG_MAX = 0.012, 450.0
CLEAR_MIN = 950.0             # the cable keeps this far over the ground
TOWER_H = 2600.0              # nominal sheave height over a tower's ground
TOWER_MAX = 5200.0            # a tower may grow this much over its ground to clear things
TOWER_HALF = 105.0

# Station geometry, all local to the station ground z0.
DECK = 700.0                  # main deck top
HALL_TOP = DECK + 730.0       # top of the glass walls
ROOF = HALL_TOP + 6.0         # roof terrace floor
PLAT = DECK + 74.0            # boarding platform top (the cabin floor hangs flush with it)
CABLE_H = DECK + 400.0        # cable height over the station ground (platform + cabin drop)
PORTAL_H = CABLE_H
ST_TOP = ROOF + 640.0         # station box top over ground (pergola and sign included)
ST_U, ST_V = 870.0, 520.0     # station footprint half extents
LEGS = ((380.0, 300.0), (-380.0, 300.0), (380.0, -300.0), (-380.0, -300.0))

# Marina pad candidates, tried in order: the bay-front boardwalk south of the marina landing.
MARINA_SITES = [(5500.0, 4800.0), (5300.0, 4200.0), (5300.0, 5400.0), (5100.0, 3600.0),
                (4900.0, 4800.0), (4700.0, 4200.0), (4500.0, 4800.0), (4300.0, 5400.0),
                (4100.0, 4200.0), (5500.0, 3600.0), (5500.0, 6000.0), (5100.0, 6000.0),
                (5700.0, 4200.0), (5700.0, 5400.0), (5900.0, 4800.0), (6100.0, 4800.0),
                (6100.0, 4200.0), (6100.0, 5400.0), (5900.0, 3600.0), (5700.0, 3000.0)]

# Headings from the marina across the bay, tried in order (east first; north last).
HEADINGS = [5.0, 0.0, 10.0, -5.0, 15.0, -10.0, 20.0, 25.0, 90.0, 100.0]
MARCH_START = 15000.0         # start the shore march past the marina itself
MARCH_STEP = 500.0
MARCH_MAX = 95000.0
DRY_RUN = 20                 # 100 m of consecutive dry ground before the shore counts
CROSS_MIN = 12000.0          # at least 120 m of water crossed: a bay hop, not a puddle
HILL_REACH = 16              # inland samples of 15 m each (up to 240 m)
HILL_STEP = 1500.0
HILL_MIN = 500.0             # the hill must rise this much over the shore

NAMES_A = [("MARINA SKY DOCK", "TIDE & LIFT")]
NAMES_B = [("HILLTOP SKY LOUNGE", "THE UPLIFT")]

# Existing materials only, first choice first. Every key has fallbacks, so one missing
# path on main cannot stop the run; a key with nothing loadable does (RULES checklist item 8).
MATS = {
    "white": ["/Game/City/Furniture/M_Furn_White", "/Game/City/RealBuildings/M_RBT_Render"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone", "/Game/Bay/MI_Bay_Stone"],
    "stonelight": ["/Game/City/Plazas/M_PLZ_White", "/Game/City/Storefronts/M_SF_StoneLight"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/Bay/MI_Bay_ConcreteWhite"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite", "/Game/City/Plazas/M_PLZ_Stone"],
    "dark": ["/Game/City/Furniture/M_Furn_DarkMetal", "/Game/City/Plazas/M_PLZ_DarkMetal",
             "/Game/City/Storefronts/M_SF_BlackMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "black": ["/Game/Bay/ParkDetail/M_ParkX_BlackMetal", "/Game/City/Storefronts/M_SF_BlackMetal"],
    "glass": ["/Game/City/Furniture/M_Furn_Glass", "/Game/City/Storefronts/M_SF_Glass"],
    "glassb": ["/Game/Materials/M_Glass", "/Game/City/Storefronts/M_SF_Glass"],
    "glassdark": ["/Game/Bay/MI_Bay_DarkGlass", "/Game/City/Rooftops/M_Roof_Glass"],
    "glow": ["/Game/City/Plazas/M_PLZ_Glow", "/Game/City/StreetLife/M_Lifex_LampGlow"],
    "gloww": ["/Game/City/Signage/M_SGN_GlowWhite", "/Game/City/StreetLife/M_Lifex_LampGlow"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil", "/Game/City/Furniture/M_Furn_Soil"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_b"],
    "bark": ["/Game/City/StreetLife/M_Lifex_Bark"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold", "/Game/City/Furniture/M_Furn_Metal"],
}
M = {}      # material key -> loaded material


# ------------------------------------------------------------------ log and counts
def log(msg):
    L.append(str(msg))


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

    world_space=True for ISM actors spawned at the origin (the Batch pieces); False for parts of a
    placed, rotated actor like a cabin, whose instances are in the actor's own space.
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
                base = _m.get_base_material()
                if base is not None:
                    unreal.MaterialEditingLibrary.set_base_material_usage(
                        base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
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
        sig = (key, sm, tuple(m.get_path_name() for m in mat_list if m is not None), shadow)
        self.q.setdefault(sig, (sm, mat_list, [], shadow))[2].append(t)

    def box(self, key, mat, x0, x1, y0, y1, z0, z1, yaw=0.0, shadow=True):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05:
            return
        self.add(key, CUBE, [mat], xf((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, yaw,
                                     (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0), shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        z0, z1 = sorted((z0, z1))
        if z1 - z0 < 0.05 or r < 0.05:
            return
        self.add(key, CYL, [mat], xf(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, (z1 - z0) / 100.0), shadow)

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        if min(rx, ry, rz) < 0.05:
            return
        self.add(key, SPHERE, [mat], xf(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def beam(self, key, mat, p, q, w, h=None, shadow=True):
        self.add(key, CUBE, [mat], beam_t(p, q, w, h), shadow)

    def flush(self):
        k = n = 0
        for (key, sm, _sig, _sh), (sm2, mat_list, ts, shadow) in self.q.items():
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
        z0, z1 = sorted((z0, z1))
        if z1 - z0 < 0.05 or r < 0.05:
            return
        x, y = self.w(u, v)
        b.add(key, CYL, [mat], xf(x, y, self.z0 + (z0 + z1) / 2.0, yaw=self.yaw,
                                 sx=r / 50.0, sy=r / 50.0, sz=(z1 - z0) / 100.0), shadow)

    def ell(self, b, key, mat, u, v, z, rx, ry, rz, yaw=0.0, shadow=True):
        if min(rx, ry, rz) < 0.05:
            return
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
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            m = unreal.load_asset(path)
            if m is not None:
                M[key] = m
                if i:
                    log(f"material {key}: first choice missing, using {path}")
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ siting
def pad_at(clear, x, y, yaw, tag, zlo_ok=None, zhi_ok=None):
    """A station pad at (x, y, yaw): dry traced ground under every pier and probe, a level pad and a
    clear footprint. Returns a site dict, or None (logged)."""
    f = Fr(x, y, yaw)
    probes = list(LEGS) + [(0.0, 0.0), (500.0, 0.0), (-500.0, 0.0), (0.0, 500.0), (0.0, -500.0)]
    grounds = []
    for (u, v) in probes:
        g = clear.ground(*f.w(u, v))
        if g is None:
            log(f"skip {tag} at ({x:.0f}, {y:.0f}): no ground under ({u:.0f}, {v:.0f})")
            return None
        grounds.append(g)
    if max(grounds) - min(grounds) > 400.0:
        log(f"skip {tag} at ({x:.0f}, {y:.0f}): ground step {max(grounds) - min(grounds):.0f} cm")
        return None
    z0 = max(grounds)
    if z0 <= WATER_Z + 80.0:
        log(f"skip {tag} at ({x:.0f}, {y:.0f}): water under the pad")
        return None
    if zlo_ok is not None and z0 < zlo_ok:
        log(f"skip {tag} at ({x:.0f}, {y:.0f}): ground {z0:.0f} below {zlo_ok:.0f}")
        return None
    if zhi_ok is not None and z0 > zhi_ok:
        log(f"skip {tag} at ({x:.0f}, {y:.0f}): ground {z0:.0f} above {zhi_ok:.0f}")
        return None
    x0, x1, y0, y1 = f.aabb(-ST_U, ST_U, -ST_V, ST_V)
    zlo = min(grounds) - 100.0
    why = clear.blocked_by(x0, x1, y0, y1, zlo, z0 + ST_TOP, margin=20.0, veg_ok=True)
    if why is not None:
        log(f"skip {tag} at ({x:.0f}, {y:.0f}): blocked by {why}")
        return None
    return {"x": x, "y": y, "z0": z0, "yaw": yaw, "f": f, "gmin": min(grounds),
            "aabb": (x0, x1, y0, y1, zlo, z0 + ST_TOP)}


def find_marina(clear):
    """The first clear bay-front pad on the boardwalk by the marina (yaw fixed later, so a square probe)."""
    for (x, y) in MARINA_SITES:
        grounds = []
        ok = True
        for (dx, dy) in ((0.0, 0.0), (500.0, 500.0), (500.0, -500.0), (-500.0, 500.0), (-500.0, -500.0),
                         (500.0, 0.0), (-500.0, 0.0), (0.0, 500.0), (0.0, -500.0)):
            g = clear.ground(x + dx, y + dy)
            if g is None:
                ok = False
                break
            grounds.append(g)
        if not ok:
            log(f"skip marina pad ({x:.0f}, {y:.0f}): no ground")
            continue
        if max(grounds) - min(grounds) > 400.0:
            log(f"skip marina pad ({x:.0f}, {y:.0f}): ground step {max(grounds) - min(grounds):.0f} cm")
            continue
        z0 = max(grounds)
        if not (-4100.0 <= z0 <= -3300.0):
            log(f"skip marina pad ({x:.0f}, {y:.0f}): ground {z0:.0f} is not the bay front")
            continue
        r = 1040.0
        why = clear.blocked_by(x - r, x + r, y - r, y + r, min(grounds) - 100.0, z0 + ST_TOP,
                               margin=20.0, veg_ok=True)
        if why is not None:
            log(f"skip marina pad ({x:.0f}, {y:.0f}): blocked by {why}")
            continue
        return {"x": x, "y": y, "z0": z0, "gmin": min(grounds), "yaw": 0.0}
    return None


def find_hill(clear, ma):
    """The first hill pad across the bay from the marina: march to the far shore, climb inland, check the pad."""
    mx, my = ma["x"], ma["y"]
    for heading in HEADINGS:
        a = math.radians(heading)
        dx, dy = math.cos(a), math.sin(a)
        px, py = -dy, dx
        d, run, shore = MARCH_START, 0, None
        while d <= MARCH_MAX:
            g = clear.ground(mx + dx * d, my + dy * d)
            if g is not None and g > WATER_Z + 80.0:
                run += 1
                if run >= DRY_RUN:
                    shore = (d - (DRY_RUN - 1) * MARCH_STEP, g)
                    break
            else:
                run = 0
            d += MARCH_STEP
        if shore is None:
            log(f"hill search heading {heading:.0f}: no far shore within {MARCH_MAX / 100.0:.0f} m")
            continue
        d0 = shore[0]
        if d0 < CROSS_MIN:
            log(f"hill search heading {heading:.0f}: shore only {d0 / 100.0:.0f} m out, not a bay crossing")
            continue
        best = None
        for k in range(1, HILL_REACH + 1):
            dd = d0 + HILL_STEP * k
            g = clear.ground(mx + dx * dd, my + dy * dd)
            if g is None:
                continue
            if best is None or g > best[2]:
                best = (mx + dx * dd, my + dy * dd, g, dd)
        if best is None or best[2] < shore[1] + HILL_MIN:
            log(f"hill search heading {heading:.0f}: shore at {d0 / 100.0:.0f} m but no hill rises inland")
            continue
        yaw = math.degrees(math.atan2(my - best[1], mx - best[0]))
        for (oa, op) in ((0.0, 0.0), (0.0, 3000.0), (0.0, -3000.0), (3000.0, 0.0), (-3000.0, 0.0),
                         (0.0, 6000.0), (0.0, -6000.0), (6000.0, 0.0)):
            x, y = best[0] + dx * oa + px * op, best[1] + dy * oa + py * op
            site = pad_at(clear, x, y, yaw, "hilltop")
            if site is not None:
                site["shore"] = d0
                log(f"hilltop: heading {heading:.0f}, shore {d0 / 100.0:.0f} m, pad ({x:.0f}, {y:.0f}) "
                    f"ground {site['z0']:.0f} ({(site['z0'] - shore[1]) / 100.0:.1f} m over the shore)")
                return site
    return None


# ------------------------------------------------------------------ cable planning
def route_vertices(towers, a, b, fa, fb):
    """The cable's centre polyline: station centre -> portal -> tower sheaves -> portal -> station centre."""
    pa = fa.w(700.0, 0.0)
    pb = fb.w(700.0, 0.0)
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
    return unit((0.0, 0.0), (d0[0] + d1[0], d0[1] + d1[1]))


def span_sag(p, q):
    span = math.sqrt((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 + (q[2] - p[2]) ** 2)
    return min(SAG_FRAC * span, SAG_MAX)


def solve_heights(pts, caps, clear):
    """Raise cable vertices until the sagged cable is CLEAR_MIN over the ground on every span."""
    for _ in range(3):
        for i in range(len(pts) - 1):
            p, q = pts[i], pts[i + 1]
            sag = span_sag(p, q)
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
    """Raise tower vertices where a span is blocked by something standing, so the cable clears it."""
    for _ in range(rounds):
        raised = 0
        for i in range(len(pts) - 1):
            p, q = pts[i], pts[i + 1]
            sag = span_sag(p, q)
            span = math.dist(p, q)
            n = max(1, int(math.ceil(span / 1100.0)))
            hit = False
            for k in range(n):
                t0, t1 = k / float(n), (k + 1) / float(n)
                a = (p[0] + (q[0] - p[0]) * t0, p[1] + (q[1] - p[1]) * t0,
                     p[2] + (q[2] - p[2]) * t0 - 4.0 * sag * t0 * (1.0 - t0))
                c = (p[0] + (q[0] - p[0]) * t1, p[1] + (q[1] - p[1]) * t1,
                     p[2] + (q[2] - p[2]) * t1 - 4.0 * sag * t1 * (1.0 - t1))
                why = clear.blocked_by(min(a[0], c[0]) - 45.0, max(a[0], c[0]) + 45.0,
                                       min(a[1], c[1]) - 45.0, max(a[1], c[1]) + 45.0,
                                       min(a[2], c[2]) - 45.0, max(a[2], c[2]) + 45.0, veg_ok=True)
                if why is not None:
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
        sag = span_sag(p, q)
        span = math.dist(p, q)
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
    x = p[0] + (q[0] - p[0]) * t
    y = p[1] + (q[1] - p[1]) * t
    z = p[2] + (q[2] - p[2]) * t
    yaw = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    return x, y, z, yaw


# ------------------------------------------------------------------ the tower
def build_tower(t, sheave_z, yaw, b):
    """One gondola pylon: stone plinth, tapered steel mast with ring frames and X bracing, sheave head."""
    x, y, g = t[0], t[1], t[2]
    f = Fr(x, y, yaw, g)
    h = sheave_z - g
    top = h - 320.0
    f.box(b, "tower_plinth", M["concrete"], -70, 70, -70, 70, -50, 55)
    f.box(b, "tower_collar", M["dark"], -62, 62, -62, 62, 55, 90)
    f.box(b, "tower_trim", M["steel"], -66, 66, -66, 66, 90, 96)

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

    for su in (-1.0, 1.0):
        f.beam(b, "tower_ladder_rail", M["steel"], (su * 60.0, -68.0, 96.0), (su * 26.0, -34.0, top), 4.0, 4.0)
    zz = 120.0
    while zz < top - 30.0:
        tt = (zz - 96.0) / max(1.0, top - 96.0)
        rr = 60.0 + (26.0 - 60.0) * tt
        f.beam(b, "tower_ladder_rung", M["steel"], (-rr, -rr - 12.0, zz), (rr, -rr - 12.0, zz), 3.0, 3.0)
        zz += 40.0

    f.box(b, "tower_head", M["white"], -50, 50, -180, 180, top, top + 40)
    f.box(b, "tower_head_dark", M["dark"], -54, 54, -184, 184, top + 8, top + 22)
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
    f.box(b, "tower_platform", M["dark"], -110, 110, -215, 215, h - 190, h - 178)
    for (pu, pv) in ((-110, -215), (110, -215), (110, 215), (-110, 215), (-110, 0), (110, 0), (0, -215), (0, 215)):
        f.box(b, "tower_rail_post", M["steel"], pu - 3, pu + 3, pv - 3, pv + 3, h - 178, h - 95)
    for pz in (h - 145.0, h - 95.0):
        f.box(b, "tower_rail", M["steel"], -110, 110, -216, -214, pz, pz + 4)
        f.box(b, "tower_rail", M["steel"], -110, 110, 214, 216, pz, pz + 4)
        f.box(b, "tower_rail", M["steel"], -111, -109, -214, 214, pz, pz + 4)
        f.box(b, "tower_rail", M["steel"], 109, 111, -214, 214, pz, pz + 4)
    f.cyl(b, "tower_beacon_mast", M["dark"], 0.0, 0.0, h + 22.0, h + 42.0, 3.0)
    f.ell(b, "tower_beacon", M["glow"], 0.0, 0.0, h + 46.0, 7.0, 7.0, 7.0)


# ------------------------------------------------------------------ the cabin
def build_cabin(n, x, y, z, yaw):
    """One glass cabin: its own actor, origin at the cable grip, tagged for the PC's loop animation."""
    parts = {}

    def add(key, mesh, mat, t):
        if t is not None:
            parts.setdefault(key, (mesh, [mat], []))[2].append(t)

    def box(key, mat, x0, x1, y0, y1, z0, z1, yw=0.0):
        xa, xb = sorted((x0, x1))
        ya, yb = sorted((y0, y1))
        za, zb = sorted((z0, z1))
        add(key, CUBE, mat, xf((xa + xb) / 2.0, (ya + yb) / 2.0, (za + zb) / 2.0, yw,
                              (xb - xa) / 100.0, (yb - ya) / 100.0, (zb - za) / 100.0))

    def cylz(key, mat, cx, cy, z0, z1, rx, ry):
        add(key, CYL, mat, xf(cx, cy, (z0 + z1) / 2.0, 0.0, rx / 50.0, ry / 50.0, (z1 - z0) / 100.0))

    box("grip", M["dark"], -45.0, 45.0, -20.0, 20.0, -18.0, 10.0)
    box("griptop", M["steel"], -52.0, 52.0, -8.0, 8.0, 10.0, 18.0)
    for sx in (-1.0, 1.0):
        box("hanger", M["dark"], sx * 26.0, sx * 34.0, -6.0, 6.0, -110.0, -16.0)
    box("crossbar", M["dark"], -70.0, 70.0, -5.0, 5.0, -118.0, -108.0)
    cylz("roof", M["white"], 0.0, 0.0, -126.0, -114.0, 150.0, 108.0)
    add("roof_cap", SPHERE, M["white"], xf(0.0, 0.0, -112.0, 0.0, 3.0, 2.16, 0.34))
    cylz("roofrim", M["dark"], 0.0, 0.0, -132.0, -122.0, 154.0, 112.0)
    add("beacon", SPHERE, M["glow"], xf(0.0, 0.0, -94.0, 0.0, 0.12, 0.12, 0.12))
    cylz("glassdrum", M["glassb"], 0.0, 0.0, -330.0, -126.0, 128.0, 92.0)
    for k in range(8):
        a = math.radians(k * 45.0)
        px, py = 128.0 * math.cos(a), 92.0 * math.sin(a)
        add("mullion", CUBE, M["dark"], xf(px, py, -228.0, math.degrees(a), 0.05, 0.10, 2.04))
    for k in range(24):
        a0, a1 = math.radians(k * 15.0), math.radians((k + 1) * 15.0)
        for zz in (-320.0, -232.0):
            p = (130.5 * math.cos(a0), 94.0 * math.sin(a0), zz)
            q = (130.5 * math.cos(a1), 94.0 * math.sin(a1), zz)
            add("band", CUBE, M["dark"], beam_t(p, q, 5.0, 7.0))
    for s in (-1.0, 1.0):
        box("door", M["glass"], -48.0, 48.0, s * 89.0 - 2.5, s * 89.0 + 2.5, -318.0, -160.0)
        box("doorframe", M["dark"], -54.0, 54.0, s * 89.0 - 4.5, s * 89.0 + 4.5, -326.0, -318.0)
        box("doorframe", M["dark"], -54.0, 54.0, s * 89.0 - 4.5, s * 89.0 + 4.5, -168.0, -160.0)
        box("doorframe", M["dark"], -56.0, -48.0, s * 89.0 - 4.5, s * 89.0 + 4.5, -326.0, -160.0)
        box("doorframe", M["dark"], 48.0, 56.0, s * 89.0 - 4.5, s * 89.0 + 4.5, -326.0, -160.0)
        box("doorled", M["glow"], -2.0, 2.0, s * 94.5 - 1.0, s * 94.5 + 1.0, -300.0, -210.0)
        box("thresh", M["dark"], -52.0, 52.0, s * 85.0 - 7.0, s * 85.0 + 7.0, -326.0, -323.0)
    cylz("floorring", M["dark"], 0.0, 0.0, -344.0, -330.0, 138.0, 99.0)
    cylz("skirt", M["white"], 0.0, 0.0, -358.0, -344.0, 132.0, 95.0)
    cylz("stripe", M["gloww"], 0.0, 0.0, -352.0, -349.0, 133.0, 96.0)
    cylz("floor", M["stonelight"], 0.0, 0.0, -330.0, -326.0, 124.0, 88.0)
    cylz("ceiling", M["white"], 0.0, 0.0, -152.0, -146.0, 120.0, 86.0)
    cylz("ceillight", M["bulb"], 0.0, 0.0, -156.0, -152.0, 64.0, 46.0)
    cylz("ceilpost", M["dark"], 0.0, 0.0, -152.0, -114.0, 8.0, 8.0)
    for s in (-1.0, 1.0):
        box("benchbase", M["dark"], s * 58.0, s * 104.0, -48.0, 48.0, -326.0, -304.0)
        box("benchseat", M["cream"], s * 56.0, s * 106.0, -48.0, 48.0, -304.0, -288.0)
        box("benchback", M["cream"], s * 102.0, s * 110.0, -44.0, 44.0, -304.0, -232.0)
    add("handrail", CYL, M["steel"], xf(0.0, 0.0, -190.0, 0.0, 0.06, 0.06, 1.7, pitch=90.0))
    for sx in (-60.0, 60.0):
        add("hangrail", CYL, M["steel"], xf(sx, 0.0, -171.0, 0.0, 0.05, 0.05, 0.38))

    try:
        a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        a.set_actor_label(f"{P}cabin_{n}")
        a.set_folder_path(FOLDER + "/Cabins")
        a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
        for key, (mesh, mats, ts) in parts.items():
            shadow = key not in ("glassdrum", "door", "doorled", "stripe", "ceillight", "beacon")
            add_ism_component(a, mesh, mats, ts, shadow=shadow, world_space=False)
        try:
            a.set_editor_property("tags", [unreal.Name(t) for t in
                                           ("WurkCableCabin", "WurkSkyGondolaCabin", "WurkRideCar",
                                            "ride:" + RIDE, "car:%d" % n, "seat:%d" % SEAT)])
        except Exception as e:  # noqa: BLE001
            log(f"  note: cabin tags not set on {P}cabin_{n}: {e}")
        count("cabins")
        return True
    except Exception as e:  # noqa: BLE001
        log(f"cabin {n} not made: {e}")
        return False


CABIN_HALF_X, CABIN_HALF_Y = 170.0, 130.0


def cabin_ground_ok(clear, x, y, z, yaw):
    """True when the traced ground under the cabin (centre and four skirt corners) is at least
    500 cm below the cable, so the skirt (358 cm under the grip) cannot clip the slope."""
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for (lx, ly) in ((0.0, 0.0), (120.0, 90.0), (120.0, -90.0), (-120.0, 90.0), (-120.0, -90.0)):
        gx = x + ca * lx - sa * ly
        gy = y + sa * lx + ca * ly
        g = clear.ground(gx, gy)
        if g is None or z - g < 500.0:
            return False
    return True


def cabin_box_ok(clear, x, y, z, yaw, what=""):
    ca, sa = abs(math.cos(math.radians(yaw))), abs(math.sin(math.radians(yaw)))
    hx = ca * CABIN_HALF_X + sa * CABIN_HALF_Y
    hy = sa * CABIN_HALF_X + ca * CABIN_HALF_Y
    return clear.blocked_by(x - hx, x + hx, y - hy, y + hy, z - 370.0, z + 25.0,
                            margin=50.0, veg_ok=True) is None


# ------------------------------------------------------------------ furniture helpers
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
    for (f, tag) in ((fa, "marina"), (fb, "hilltop")):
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


def stool(f, b, u, v, z):
    f.cyl(b, "stool_base", M["dark"], u, v, z, z + 2.5, 18.0)
    f.cyl(b, "stool_stem", M["steel"], u, v, z + 2.5, z + 62.0, 2.6)
    f.cyl(b, "stool_ring", M["steel"], u, v, z + 20.0, z + 22.0, 14.0)
    f.cyl(b, "stool_seat", M["cream"], u, v, z + 62.0, z + 68.0, 20.0)


def sofa(f, b, u, v, z, face):
    """A low outdoor sofa, 190 x 90, facing `face` (0 = +v)."""
    a = math.radians(face)
    c, s = math.cos(a), math.sin(a)
    f.box(b, "sofa_frame", M["dark"], u - 95, u + 95, v - 45, v + 45, z + 8, z + 20, yaw=face)
    for dv in (-26.0, 26.0):
        cu, cv = u + dv * c, v + dv * s
        f.box(b, "sofa_seat", M["cream"], cu - 85, cu + 85, cv - 18, cv + 18, z + 20, z + 40, yaw=face)
    bu, bv = u - 53.0 * c, v - 53.0 * s
    f.box(b, "sofa_back", M["cream"], bu - 95, bu + 95, bv - 8, bv + 8, z + 20, z + 75, yaw=face)
    pu, pv = u + 10.0 * c, v + 10.0 * s
    f.box(b, "sofa_pillow", M["navy"], pu - 15.0, pu + 15.0, pv - 7.0, pv + 7.0, z + 40, z + 70, yaw=face + 15.0)


def chair(f, b, u, v, z, face):
    """A low lounge chair, square footprint, facing `face` (0 = +v), its back behind it."""
    a = math.radians(face)
    c, s = math.cos(a), math.sin(a)
    f.box(b, "chair_frame", M["dark"], u - 22, u + 22, v - 22, v + 22, z + 2, z + 32)
    f.box(b, "chair_seat", M["cream"], u - 24, u + 24, v - 24, v + 24, z + 32, z + 40)
    bu, bv = u - 24.0 * c, v - 24.0 * s
    f.box(b, "chair_back", M["cream"], bu - 22, bu + 22, bv - 4, bv + 4, z + 40, z + 78, yaw=face)


def lounger(f, b, u, v, z, yaw=0.0):
    f.box(b, "lounge_frame", M["dark"], u - 90, u + 90, v - 32, v + 32, z, z + 14, yaw=yaw)
    f.box(b, "lounge_bed", M["cream"], u - 88, u + 88, v - 28, v + 28, z + 14, z + 30, yaw=yaw)
    f.box(b, "lounge_rest", M["cream"], u - 118, u - 88, v - 28, v + 28, z + 14, z + 58, yaw=yaw, shadow=True)


def coffee_table(f, b, u, v, z):
    f.box(b, "coffee_top", M["stonelight"], u - 40, u + 40, v - 60, v + 60, z + 34, z + 40)
    f.box(b, "coffee_leg", M["dark"], u - 20, u + 20, v - 40, v + 40, z, z + 34)


def high_table(f, b, u, v, z):
    f.cyl(b, "htable_stem", M["dark"], u, v, z, z + 100, 4.0)
    f.cyl(b, "htable_top", M["stonelight"], u, v, z + 100, z + 105, 34.0)
    f.cyl(b, "htable_foot", M["dark"], u, v, z, z + 3, 20.0)
    for s in (-1.0, 1.0):
        stool(f, b, u + s * 60.0, v, z)


def fire_table(f, b, u, v, z):
    f.cyl(b, "fire_bowl", M["stone"], u, v, z, z + 48.0, 68.0)
    f.cyl(b, "fire_embers", M["bulb"], u, v, z + 40.0, z + 60.0, 54.0)
    f.cyl(b, "fire_rim", M["steel"], u, v, z + 48.0, z + 58.0, 70.0)
    for (du, dv, face) in ((130.0, 0.0, -90.0), (-130.0, 0.0, 90.0), (0.0, 130.0, 0.0), (0.0, -130.0, 180.0)):
        chair(f, b, u + du, v + dv, z, face)


def planter(f, b, u, v, z, rng, big=False, mat="leaf"):
    r = 85.0 if big else 58.0
    f.cyl(b, "planter_pot", M["planter"], u, v, z, z + 55.0, r)
    f.cyl(b, "planter_soil", M["soil"], u, v, z + 50.0, z + 56.0, r - 8.0)
    if big:
        tree(f, b, "planter_tree", u, v, z + 52.0, 0.75, rng)
    else:
        shrub(f, b, "planter_shrub", u, v, z + 52.0, 0.7, rng, mat)


def tree(f, b, key, u, v, z, s, rng):
    """A tropical tree from engine shapes: bark trunk, leaf blobs."""
    x, y = f.w(u, v)
    th = 340.0 * s
    b.cyl(key + "_trunk", M["bark"], x, y, z, z + th, 13.0 * s)
    for i in range(6):
        a = rng.uniform(0, 360)
        rr = rng.uniform(20.0, 110.0) * s
        hh = th * rng.uniform(0.85, 1.35)
        w = rng.uniform(0.50, 0.95) * s
        b.ell(key + "_leaf", M["leaf"] if i % 2 else M["leafb"],
              x + rr * math.cos(math.radians(a)), y + rr * math.sin(math.radians(a)), z + hh,
              55.0 * w, 55.0 * w, 42.0 * w)
    count("trees")


def shrub(f, b, key, u, v, z, s, rng, mat="leaf"):
    x, y = f.w(u, v)
    for i in range(3):
        w = s * rng.uniform(0.7, 1.1)
        b.ell(key, M[mat] if i % 2 else M["leafb"],
              x + rng.uniform(-18, 18) * s, y + rng.uniform(-18, 18) * s, z + w * 22.0,
              30.0 * w, 30.0 * w, 21.0 * w)
    count("shrubs")


def bottles(f, b, z, v, u0, u1):
    """A row of lit bottles on a shelf."""
    n = int((u1 - u0) / 22.0)
    for k in range(n):
        uu = u0 + (k + 0.5) * 22.0
        f.cyl(b, "bottle", M["glassb"], uu, v, z, z + 20.0, 4.0)
        f.cyl(b, "bottle_liq" if k % 3 else "bottle_liq_warm", M["bulb"] if k % 3 else M["glow"],
              uu, v, z + 1.0, z + 14.0, 3.3)
        f.cyl(b, "bottle_neck", M["glassb"], uu, v, z + 20.0, z + 27.0, 1.5)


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


def telescope(f, b, u, v, z, yaw=0.0):
    f.cyl(b, "tele_foot", M["dark"], u, v, z, z + 8.0, 24.0)
    f.cyl(b, "tele_post", M["dark"], u, v, z + 8.0, z + 125.0, 4.0)
    f.add(b, "tele_tube", CYL, M["brass"], u, v, z + 140.0, yaw=yaw, pitch=32.0, sx=0.18, sy=0.18, sz=0.70)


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
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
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


# ------------------------------------------------------------------ the station
def build_hall(f, b, tag, z0, clear, gmin):
    """The station core: piers, deck cut round the stair drum, glass hall, bullwheels, drive, portal,
    platforms and their detail, the spiral stair and the roof slab. Returns the roof z (local)."""
    # ---- piers and deck (the hole is the stair drum's, u -580..-20, v -270..270)
    for (u, v) in LEGS:
        g = clear.ground(*f.w(u, v))
        gz = (g - z0) if g is not None else gmin - z0
        f.box(b, tag + "_pier", M["concrete"], u - 60, u + 60, v - 60, v + 60, gz - 50.0, DECK - 12.0)
        f.box(b, tag + "_pier_collar", M["dark"], u - 72, u + 72, v - 72, v + 72, DECK - 74.0, DECK - 58.0)
    f.box(b, tag + "_deck", M["concrete"], -20, 800, -500, 500, DECK - 60, DECK)
    f.box(b, tag + "_deck", M["concrete"], -800, -20, 270, 500, DECK - 60, DECK)
    f.box(b, tag + "_deck", M["concrete"], -800, -20, -500, -270, DECK - 60, DECK)
    f.box(b, tag + "_deck", M["concrete"], -800, -580, -270, 270, DECK - 60, DECK)
    for (u0, u1, v0, v1) in ((-804, 804, -504, -496), (-804, 804, 496, 504),
                            (-804, -796, -496, 496), (796, 804, -496, 496)):
        f.box(b, tag + "_deck_nose", M["stonelight"], u0, u1, v0, v1, DECK - 4, DECK + 2)
    f.box(b, tag + "_hole_rail", M["steel"], -580, -20, 268, 272, DECK, DECK + 110)
    f.box(b, tag + "_hole_rail", M["steel"], -580, -20, -272, -268, DECK, DECK + 110)
    f.box(b, tag + "_hole_rail", M["steel"], -24, -20, -270, 270, DECK, DECK + 110)
    f.box(b, tag + "_hole_glass", M["glass"], -578, -22, 269, 271, DECK + 10, DECK + 100, shadow=False)
    f.box(b, tag + "_hole_glass", M["glass"], -578, -22, -271, -269, DECK + 10, DECK + 100, shadow=False)

    # ---- platforms
    for s in (-1.0, 1.0):
        f.box(b, tag + "_plat", M["stonelight"], -760, 760, s * 280, s * 440, DECK, PLAT)
        f.box(b, tag + "_plat_tactile", M["gloww"], -760, 760, s * 280, s * 292, PLAT, PLAT + 1.0, shadow=False)
        f.box(b, tag + "_plat_edge", M["dark"], -760, 760, s * 428, s * 440, PLAT, PLAT + 4.0)

    # ---- glass hall: side walls (v +-450), back wall (u -700), portal end (u +700)
    for s in (-1.0, 1.0):
        for k in range(-7, 7):
            u0, u1 = k * 100.0, (k + 1) * 100.0
            if s > 0 and -250.0 < (u0 + u1) / 2.0 < 50.0:
                f.box(b, tag + "_wall_low", M["glass"], u0, u1, s * 450.0 - 2, s * 450.0 + 2, DECK + 2, DECK + 100)
                continue
            f.box(b, tag + "_wall", M["glass"], u0, u1, s * 450.0 - 2, s * 450.0 + 2, DECK + 2, HALL_TOP - 40)
        for k in range(-7, 8):
            f.box(b, tag + "_mullion", M["dark"], k * 100.0 - 4, k * 100.0 + 4, s * 450.0 - 4, s * 450.0 + 4,
                  DECK, HALL_TOP - 30)
        f.box(b, tag + "_sill", M["dark"], -700, 700, s * 450.0 - 5, s * 450.0 + 5, DECK, DECK + 10)
        f.box(b, tag + "_head", M["dark"], -700, 700, s * 450.0 - 5, s * 450.0 + 5, HALL_TOP - 50, HALL_TOP - 40)
    for k in range(-4, 5):
        v0, v1 = k * 100.0, (k + 1) * 100.0
        f.box(b, tag + "_wall", M["glass"], -702, -698, v0, v1, DECK + 2, HALL_TOP - 40)
    for k in range(-4, 5):
        f.box(b, tag + "_mullion", M["dark"], -704, -696, k * 100.0 - 4, k * 100.0 + 4, DECK, HALL_TOP - 30)
    f.box(b, tag + "_door", M["dark"], -706, -694, -60, 100, DECK, DECK + 240)
    f.box(b, tag + "_door_glass", M["glass"], -707, -693, -50, 90, DECK + 10, DECK + 230)
    for s in (-1.0, 1.0):
        f.box(b, tag + "_wall", M["glass"], 698, 702, s * 330.0, s * 450.0, DECK + 2, HALL_TOP - 40)
        f.box(b, tag + "_mullion", M["dark"], 696, 704, s * 450.0 - 4, s * 450.0 + 4, DECK, HALL_TOP - 30)
        f.box(b, tag + "_mullion", M["dark"], 696, 704, s * 330.0 - 4, s * 330.0 + 4, DECK, HALL_TOP - 30)
    f.box(b, tag + "_portal_head", M["dark"], 696, 704, -330, 330, HALL_TOP - 60, HALL_TOP - 40)

    # ---- bullwheels, drive, tension carriage, portal sheaves
    for s in (-1.0, 1.0):
        f.cyl(b, "bullwheel", M["steel"], 100.0, s * CABLE_SEP, CABLE_H - 24, CABLE_H, 110.0)
        f.cyl(b, "bullwheel_hub", M["dark"], 100.0, s * CABLE_SEP, CABLE_H - 60, CABLE_H + 10, 35.0)
        f.box(b, "bullwheel_guard", M["dark"], -30, 230, s * CABLE_SEP - 8, s * CABLE_SEP + 8, CABLE_H + 10,
              CABLE_H + 20)
    f.box(b, "drive", M["dark"], 250, 370, 40, 220, DECK + 20, DECK + 140)
    f.box(b, "drive_motor", M["steel"], 280, 340, 70, 190, DECK + 140, DECK + 210)
    f.box(b, "tension", M["dark"], 60, 220, -160, 160, DECK - 140, DECK - 70)
    for s in (-1.0, 1.0):
        f.box(b, "tension_rail", M["steel"], 40, 240, s * 180.0 - 10, s * 180.0 + 10, DECK - 150, DECK - 130)
    f.box(b, "portal_beam", M["dark"], 670, 730, -330, 330, PORTAL_H - 44, PORTAL_H - 12)
    for s in (-1.0, 1.0):
        f.add(b, "portal_sheave", CYL, M["steel"], 700.0, s * CABLE_SEP, PORTAL_H - 28.0, roll=90.0,
              sx=0.5, sy=0.5, sz=0.14)

    # ---- spiral stair in a glass drum up from the ground
    du = -300.0
    f.cyl(b, "stair_col", M["dark"], du, 0.0, gmin - z0 - 40.0, DECK - 10.0, 26.0)
    nst = max(24, int((DECK - (gmin - z0)) / 17.0))
    rise = (DECK - (gmin - z0)) / nst
    prev_rail = None
    for k in range(nst):
        a = math.radians(k * (720.0 / nst))
        zz = (gmin - z0) + (k + 1) * rise
        cu, cv = du + 145.0 * math.cos(a), 145.0 * math.sin(a)
        f.box(b, "stair_step", M["stonelight"], cu - 72, cu + 72, cv - 33, cv + 33, zz - rise + 1.0, zz,
              yaw=math.degrees(a))
        rp = (du + 228.0 * math.cos(a), 228.0 * math.sin(a), zz + 92.0)
        f.box(b, "stair_post", M["steel"], rp[0] - 2, rp[0] + 2, rp[1] - 2, rp[1] + 2, zz, zz + 92.0)
        if prev_rail is not None:
            f.beam(b, "stair_rail", M["steel"], prev_rail, rp, 4.0)
        prev_rail = rp
    for k in range(8):
        amid = k * 45.0
        cu, cv = du + 250.0 * math.cos(math.radians(amid)), 250.0 * math.sin(math.radians(amid))
        f.box(b, "stair_glass", M["glass"], cu - 104, cu + 104, cv - 1, cv + 1, gmin - z0 - 10.0, DECK,
              yaw=amid + 90.0, shadow=False)
        mu, mv = du + 270.0 * math.cos(math.radians(amid)), 270.0 * math.sin(math.radians(amid))
        f.box(b, "stair_mullion", M["dark"], mu - 3, mu + 3, mv - 3, mv + 3, gmin - z0 - 10.0, DECK + 110.0)

    # ---- platform detail: benches, totems, gate line, ticket kiosk, ceiling light lines
    for s in (-1.0, 1.0):
        for uu in (-420.0, 0.0):
            f.box(b, "bench_frame", M["dark"], uu - 84, uu + 84, s * 350.0 - 14, s * 350.0 + 14, PLAT, PLAT + 38)
            f.box(b, "bench_seat", M["cream"], uu - 90, uu + 90, s * 350.0 - 18, s * 350.0 + 18, PLAT + 38, PLAT + 44)
            f.box(b, "bench_back", M["cream"], uu - 90, uu + 90, s * 372.0 - 4, s * 372.0 + 4, PLAT + 44, PLAT + 80)
        for uu in (-700.0, 700.0):
            f.box(b, "totem", M["dark"], uu - 20, uu + 20, s * 420.0 - 6, s * 420.0 + 6, PLAT, PLAT + 240)
            f.box(b, "totem_face", M["gloww"], uu - 15, uu + 15, s * 420.0 - 7, s * 420.0 - 6, PLAT + 120,
                  PLAT + 220, shadow=False)
        for gu in (-260.0, -200.0):
            f.box(b, "gate", M["dark"], gu - 8, gu + 8, s * 320.0 - 40, s * 320.0 + 40, PLAT, PLAT + 115)
            f.box(b, "gate_led", M["glow"], gu - 8, gu + 8, s * 320.0 - 40, s * 320.0 + 40, PLAT + 115, PLAT + 118,
                  shadow=False)
        f.box(b, "kiosk", M["white"], 340, 480, s * 390.0 - 55, s * 390.0 + 55, PLAT, PLAT + 105)
        f.box(b, "kiosk_top", M["stonelight"], 330, 490, s * 390.0 - 62, s * 390.0 + 62, PLAT + 105, PLAT + 111)
        f.box(b, "kiosk_glass", M["glass"], 330, 490, s * 390.0 - 2, s * 390.0 + 2, PLAT + 111, PLAT + 200)
    for uu in (-600.0, -300.0, 0.0, 300.0, 600.0):
        f.box(b, "ceil_light", M["glow"], uu - 110, uu + 110, -20, 20, HALL_TOP - 62, HALL_TOP - 58, shadow=False)

    # ---- roof slab, fascia, LED
    f.box(b, tag + "_roof", M["white"], -820, 820, -520, 520, HALL_TOP - 40, HALL_TOP)
    f.box(b, tag + "_fascia", M["dark"], -830, 830, -530, 530, HALL_TOP - 42, HALL_TOP + 2)
    for (u0, u1, v0, v1) in ((-830, 830, -532, -530), (-830, 830, 530, 532),
                            (-832, -830, -530, 530), (830, 832, -530, 530)):
        f.box(b, tag + "_roof_led", M["glow"], u0, u1, v0, v1, HALL_TOP - 30, HALL_TOP - 26, shadow=False)
    return ROOF


def marina_roof(f, b, rng, name, bar_name):
    """The marina station's roof deck: a dockside bar, stools, planters, benches and the name sign."""
    R = ROOF
    f.box(b, "mroof_pave", M["stonelight"], -580, 580, -480, 480, HALL_TOP, R)
    railing_rect(f, b, -560, 560, -460, 460, R)
    # bar kiosk at the back
    f.box(b, "mbar_body", M["white"], -520, -180, -160, 60, R, R + 108)
    f.box(b, "mbar_top", M["stonelight"], -530, -170, -172, 72, R + 108, R + 114)
    f.box(b, "mbar_led", M["glow"], -520, -180, 60, 61, R + 100, R + 103, shadow=False)
    f.box(b, "mbar_back", M["dark"], -520, -180, 72, 78, R + 114, R + 210)
    for zz in (R + 130.0, R + 170.0):
        f.box(b, "mbar_shelf", M["steel"], -510, -190, 58, 70, zz, zz + 3)
        bottles(f, b, zz + 3.0, 64.0, -500.0, -200.0)
    for k in range(4):
        stool(f, b, -480.0 + k * 85.0, 115.0, R)
    # loungers and benches facing the water
    lounger(f, b, 150.0, -350.0, R)
    lounger(f, b, 150.0, -200.0, R)
    for vv in (-260.0, 0.0, 260.0):
        f.box(b, "mbench_frame", M["dark"], 300, 470, vv - 14, vv + 14, R, R + 38)
        f.box(b, "mbench_seat", M["cream"], 300, 470, vv - 18, vv + 18, R + 38, R + 44)
    for (pu, pv) in ((520.0, -400.0), (520.0, 400.0), (-540.0, -400.0), (-540.0, 400.0)):
        planter(f, b, pu, pv, R, rng, big=(pv > 0))
    string_light(f, b, (-180.0, 60.0, R + 210.0), (520.0, -430.0, R + 110.0))
    string_light(f, b, (-180.0, 60.0, R + 210.0), (520.0, 430.0, R + 110.0))
    f.box(b, "msign_panel", M["dark"], 100, 500, 130, 136, R + 250, R + 294)
    text(f"bar_{name}", bar_name, f, 300.0, 139.0, R + 272.0, 90.0, 12.0)
    wx, wy = f.w(-350.0, -60.0)
    light(wx, wy, R + 260.0, 1300.0, 1500.0)
    wx, wy = f.w(300.0, 0.0)
    light(wx, wy, R + 220.0, 800.0, 1200.0)


def hilltop_lounge(f, b, rng, name, bar_name):
    """The hilltop lounge on the station roof: pergola bar, sofas, fire table, high tables, planting."""
    R = ROOF
    f.box(b, "hroof_pave", M["stonelight"], -580, 580, -480, 480, HALL_TOP, R)
    railing_rect(f, b, -560, 560, -460, 460, R)

    # pergola over the bar
    for pu in (-520.0, -60.0):
        for pv in (-420.0, -160.0):
            f.box(b, "perg_post", M["white"], pu - 7, pu + 7, pv - 7, pv + 7, R, R + 300)
    f.box(b, "perg_beam", M["white"], -530, -50, -407, -393, R + 292, R + 306)
    f.box(b, "perg_beam", M["white"], -530, -50, -187, -173, R + 292, R + 306)
    f.box(b, "perg_beam", M["white"], -528, -514, -400, -180, R + 292, R + 306)
    f.box(b, "perg_beam", M["white"], -66, -52, -400, -180, R + 292, R + 306)
    vv = -390.0
    while vv < -180.0:
        f.box(b, "perg_slat", M["white"], -520, -60, vv, vv + 12, R + 300, R + 310)
        vv += 34.0
    f.box(b, "perg_led", M["glow"], -500, -80, -292, -288, R + 288, R + 291, shadow=False)

    # bar counter and back bar
    cb = -270.0
    f.box(b, "bar_body", M["granite"], -480, -100, cb - 60, cb + 30, R, R + 105)
    f.box(b, "bar_top", M["stonelight"], -490, -90, cb - 66, cb + 40, R + 105, R + 111)
    f.box(b, "bar_nose", M["white"], -490, -90, cb - 68, cb - 66, R + 106, R + 110)
    f.box(b, "bar_led", M["glow"], -480, -100, cb - 61, cb - 60, R + 98, R + 101, shadow=False)
    f.box(b, "bar_foot", M["steel"], -460, -120, cb - 78, cb - 74, R + 24, R + 27)
    for uu in range(-460, -119, 60):
        f.box(b, "bar_batten", M["dark"], uu - 3, uu + 3, cb + 30, cb + 33, R + 6, R + 99)
    bb = -350.0
    f.box(b, "back_body", M["dark"], -480, -100, bb - 46, bb, R, R + 100)
    f.box(b, "back_top", M["stonelight"], -490, -90, bb - 52, bb + 8, R + 100, R + 105)
    f.box(b, "back_mirror", M["glassdark"], -460, -120, bb + 8, bb + 10, R + 108, R + 230)
    for zz in (R + 135.0, R + 180.0):
        f.box(b, "back_shelf", M["steel"], -460, -120, bb + 8, bb + 26, zz, zz + 3)
        f.box(b, "shelf_led", M["bulb"], -460, -120, bb + 23, bb + 25, zz - 2.0, zz, shadow=False)
        bottles(f, b, zz + 3.0, bb + 17.0, -455.0, -125.0)
    f.box(b, "back_pelmet", M["dark"], -460, -120, bb + 6, bb + 12, R + 228.0, R + 236.0)
    f.box(b, "pelmet_led", M["bulb"], -460, -120, bb + 7, bb + 11, R + 226.5, R + 228.0, shadow=False)
    bottles(f, b, R + 111.0, cb + 16.0, -470.0, -110.0)
    for k in range(5):
        stool(f, b, -460.0 + k * 85.0, cb + 80.0, R)
    for uu in (-420.0, -290.0, -160.0):
        f.box(b, "pend_wire", M["black"], uu - 1, uu + 1, cb - 20, cb - 18, R + 230, R + 292)
        f.ell(b, "pend_bulb", M["bulb"], uu, cb - 19, R + 222, 7.0, 7.0, 8.0)

    # lounge: two sofas facing each other, a coffee table, two chairs
    sofa(f, b, 180.0, -120.0, R, 90.0)
    sofa(f, b, 180.0, 120.0, R, -90.0)
    coffee_table(f, b, 180.0, 0.0, R)
    chair(f, b, 30.0, -90.0, R, 35.0)
    chair(f, b, 30.0, 90.0, R, -35.0)

    # fire table and high tables
    fire_table(f, b, 280.0, 280.0, R)
    high_table(f, b, 420.0, -320.0, R)
    high_table(f, b, -200.0, 260.0, R)

    # planted corners
    for (pu, pv, big) in ((520.0, -430.0, True), (520.0, 430.0, True), (-540.0, 430.0, False),
                          (-540.0, -430.0, False), (20.0, 420.0, False)):
        planter(f, b, pu, pv, R, rng, big=big)

    # string lights from the pergola to the parapet
    for (a, c) in (((-60.0, -180.0, R + 292.0), (420.0, 430.0, R + 110.0)),
                   ((-520.0, -180.0, R + 292.0), (-60.0, 430.0, R + 110.0))):
        string_light(f, b, a, c)

    # telescope at the view rail, the bar's lit name, and warm light
    telescope(f, b, 520.0, 0.0, R, yaw=90.0)
    f.box(b, "hsign_panel", M["dark"], 300, 520, 130, 136, R + 250, R + 294)
    text(f"bar_{name}", bar_name, f, 410.0, 139.0, R + 272.0, 90.0, 12.0)
    wx, wy = f.w(-280.0, -260.0)
    light(wx, wy, R + 300.0, 1500.0, 1600.0)
    wx, wy = f.w(180.0, 0.0)
    light(wx, wy, R + 260.0, 900.0, 1200.0)
    wx, wy = f.w(330.0, 330.0)
    light(wx, wy, R + 200.0, 500.0, 800.0)


def build_station(site, kind, b, clear, rng, name, bar_name):
    """One station: the hall plus its roof deck (the marina bar or the hilltop lounge)."""
    f = site["f"]
    z0 = site["z0"]
    gmin = site["gmin"]
    tag = "stA" if kind == "marina" else "stB"
    build_hall(f, b, tag, z0, clear, gmin)
    if kind == "marina":
        marina_roof(f, b, rng, name, bar_name)
    else:
        hilltop_lounge(f, b, rng, name, bar_name)
    # the lit name over the portal end
    f.box(b, "name_panel", M["dark"], 832, 838, -300, 300, HALL_TOP - 120, HALL_TOP - 88)
    text(f"name_{name}", name, f, 841.0, 0.0, HALL_TOP - 104.0, 0.0, 16.0)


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
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True, clear_vegetation=True)
    rng = random.Random(1060)

    ma = find_marina(clear)
    if ma is None:
        log("no clear marina pad on the bay front: nothing built")
        return
    log(f"marina pad: ({ma['x']:.0f}, {ma['y']:.0f}) ground {ma['z0']:.1f}")

    hb = find_hill(clear, ma)
    if hb is None:
        log("no hill pad across the bay: nothing built")
        return

    yaw_a = math.degrees(math.atan2(hb["y"] - ma["y"], hb["x"] - ma["x"]))
    yaw_b = yaw_a + 180.0
    sa = pad_at(clear, ma["x"], ma["y"], yaw_a, "marina", zlo_ok=-4100.0, zhi_ok=-3300.0)
    if sa is None:
        log("marina pad failed its exact check: nothing built")
        return
    sb = pad_at(clear, hb["x"], hb["y"], yaw_b, "hilltop")
    if sb is None:
        log("hilltop pad failed its exact check: nothing built")
        return
    log(f"station marina: ({sa['x']:.0f}, {sa['y']:.0f}) ground {sa['z0']:.1f}, yaw {yaw_a:.1f}")
    log(f"station hilltop: ({sb['x']:.0f}, {sb['y']:.0f}) ground {sb['z0']:.1f}, yaw {yaw_b:.1f}")

    # ---- towers on the hillside between the shore and the hilltop station
    towers = []
    a_xy = (sa["x"], sa["y"])
    b_xy = (sb["x"], sb["y"])
    d_ab = unit(a_xy, b_xy)
    perp = left(d_ab)
    ln_ab = math.dist(a_xy, b_xy)
    for frac in (0.94, 0.86, 0.78, 0.70):
        if len(towers) >= 2:
            break
        nom = (a_xy[0] + d_ab[0] * ln_ab * frac, a_xy[1] + d_ab[1] * ln_ab * frac)
        found = None
        for da in (0.0, 800.0, -800.0, 1600.0, -1600.0, 2400.0, -2400.0):
            for dp in (0.0, 500.0, -500.0, 1000.0, -1000.0):
                x = nom[0] + d_ab[0] * da + perp[0] * dp
                y = nom[1] + d_ab[1] * da + perp[1] * dp
                g = clear.ground(x, y)
                if g is None or g <= WATER_Z + 80.0:
                    continue
                if any(math.dist((x, y), (t[0], t[1])) < 3500.0 for t in towers):
                    continue
                gs = [clear.ground(x + ox, y + oy) for (ox, oy) in
                      ((80.0, 80.0), (80.0, -80.0), (-80.0, 80.0), (-80.0, -80.0))]
                if any(q is None for q in gs) or max(gs) - min(gs) > 250.0:
                    continue
                if clear.blocked_by(x - TOWER_HALF, x + TOWER_HALF, y - TOWER_HALF, y + TOWER_HALF,
                                    min(gs) - 60.0, max(gs) + TOWER_MAX, margin=0.0) is not None:
                    continue
                found = [x, y, max(gs), max(gs) + TOWER_H]
                break
            if found is not None:
                break
        if found is None:
            log(f"tower near {frac:.2f} of the line: no clear dry base, skipped")
            continue
        towers.append(found)
        log(f"tower {len(towers)}: ({found[0]:.0f}, {found[1]:.0f}) ground {found[2]:.1f}")
    count("towers", len(towers))
    towers.sort(key=lambda t: math.dist((t[0], t[1]), a_xy))

    # ---- cable height plan
    pts = route_vertices(towers, (sa["x"], sa["y"], sa["z0"], sa["aabb"]),
                         (sb["x"], sb["y"], sb["z0"], sb["aabb"]), sa["f"], sb["f"])
    caps = [pts[0][2], pts[1][2]] + [t[2] + TOWER_MAX for t in towers] + [pts[-2][2], pts[-1][2]]
    solve_heights(pts, caps, clear)
    lift_spans(pts, caps, clear)

    # ---- towers: build and claim
    if towers:
        tw_b = Batch(FOLDER + "/Towers", "tower")
        for i, t in enumerate(towers):
            t[3] = pts[i + 2][2]
            d = dir_at(pts, i + 2)
            build_tower((t[0], t[1], t[2]), t[3], math.degrees(math.atan2(d[1], d[0])), tw_b)
            clear.claim(t[0] - TOWER_HALF, t[0] + TOWER_HALF, t[1] - TOWER_HALF, t[1] + TOWER_HALF,
                        t[2] - 60.0, t[3] - 60.0)
        tk, tn = tw_b.flush()
        log(f"towers: {len(towers)} built, {tn} instanced parts in {tk} actors")
        for t in towers:
            light(t[0], t[1], t[2] + 30.0, 600.0, 850.0)

    # ---- cables and line cabins
    cable_b = Batch(FOLDER + "/Cable", "cable")
    cabin_n = 0
    centre_total = None
    for side in (-1.0, 1.0):
        cpts = []
        for i, p in enumerate(pts):
            lf = left(dir_at(pts, i))
            cpts.append([p[0] + lf[0] * side * CABLE_SEP, p[1] + lf[1] * side * CABLE_SEP, p[2]])
        samples = cable_samples(cpts)
        cum = cable_arclength(samples)
        total = cum[-1]
        if centre_total is None:
            centre_total = cable_arclength(cable_samples(pts))[-1]
        seg_ok = seg_skip = 0
        for i in range(len(samples) - 1):
            p, q = samples[i], samples[i + 1]
            if clear.blocked_by(min(p[0], q[0]) - 40.0, max(p[0], q[0]) + 40.0,
                                min(p[1], q[1]) - 40.0, max(p[1], q[1]) + 40.0,
                                min(p[2], q[2]) - 40.0, max(p[2], q[2]) + 40.0, veg_ok=True) is not None:
                seg_skip += 1
                continue
            cable_b.add("strand", CYL, [M["dark"]], cyl_t(p, q, 4.0))
            seg_ok += 1
        count("cable_segments", seg_ok)
        log(f"cable {'left' if side > 0 else 'right'}: length {total:.0f} cm, {seg_ok} segments laid"
            + (f", {seg_skip} skipped (blocked)" if seg_skip else ""))
        tw_arcs = []
        for t in towers:
            best = min(range(len(samples)), key=lambda k: (samples[k][0] - t[0]) ** 2 + (samples[k][1] - t[1]) ** 2)
            tw_arcs.append(cum[best])
        made = 0
        for k in range(6):
            s0 = total * (k + 0.5) / 6.0
            for ds in (0.0, 600.0, -600.0, 1200.0, -1200.0, 1800.0, -1800.0):
                s = s0 + ds
                if s < 3500.0 or s > total - 3500.0:
                    continue
                if any(abs(s - ta) < 2600.0 for ta in tw_arcs):
                    continue
                x, y, z, yw = point_at(samples, cum, s)
                if not cabin_ground_ok(clear, x, y, z, yw):
                    continue
                if not cabin_box_ok(clear, x, y, z, yw):
                    continue
                cabin_n += 1
                if build_cabin(cabin_n, x, y, z, yw):
                    made += 1
                    log(f"cabin: {P}cabin_{cabin_n} cable {'left' if side > 0 else 'right'} "
                        f"arc {s:.0f}/{total:.0f} cm at ({x:.0f}, {y:.0f}, {z:.0f}) yaw {yw:.1f}")
                break
        log(f"cable {'left' if side > 0 else 'right'}: {made} line cabins")
    cable_b.flush()

    # ---- one cabin standing at each station platform
    for (site, tag) in ((sa, "marina"), (sb, "hilltop")):
        fr = site["f"]
        px, py = fr.w(520.0, CABLE_SEP)
        z = fr.z0 + CABLE_H
        if not cabin_box_ok(clear, px, py, z, fr.yaw, what=f"station cabin {tag}"):
            log(f"station cabin {tag}: blocked, not made")
            continue
        cabin_n += 1
        if build_cabin(cabin_n, px, py, z, fr.yaw):
            log(f"cabin: {P}cabin_{cabin_n} station {tag} at ({px:.0f}, {py:.0f}, {z:.0f}) "
                f"(floor flush with the platform top {fr.z0 + PLAT:.0f})")
        else:
            cabin_n -= 1
            log(f"station cabin {tag} not made")

    # ---- stations (claimed only now, so the cable and cabin checks saw the level as found)
    for (site, kind, names) in ((sa, "marina", NAMES_A[0]), (sb, "hilltop", NAMES_B[0])):
        sbatch = Batch(FOLDER + ("/StationMarina" if kind == "marina" else "/StationHilltop"),
                       "sA" if kind == "marina" else "sB")
        name, bar_name = names
        x0, x1, y0, y1, zlo, zhi = site["aabb"]
        try:
            if not clear.is_clear(x0, x1, y0, y1, zlo, zhi, margin=20.0, what=f"{kind} station"):
                continue
            build_station(site, kind, sbatch, clear, rng, name, bar_name)
            if not clear.claim(x0, x1, y0, y1, zlo, zhi):
                log(f"station {kind}: some vegetation in the footprint could not be removed")
            k, n = sbatch.flush()
            count("stations")
            log(f"station {kind} ({name}): {n} instanced parts in {k} actors")
        except Exception as e:  # noqa: BLE001
            clear.rollback()
            log(f"station {kind} FAILED: {e} {traceback.format_exc()[-900:]}")

    # ---- ride contract: a station box at each end and the route points along the cable
    ride_contract(sa["f"], sb["f"], pts)

    spawn_texts()
    spawn_lights()
    log("hides: none (the job lists no hide-not-delete)")
    log(f"loop: centreline {centre_total:.0f} cm one way; cabins ride the loop (out on one cable, back on the "
        f"other); tags WurkCableCabin, WurkSkyGondolaCabin, WurkRideCar, ride:{RIDE}, car:<n>, seat:<cm>")
    log("counts: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log(f"clearance skipped pieces this run: {clear.skipped}")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e} {traceback.format_exc()[-1500:]}")
unreal.log("PGSLX " + " | ".join(L))
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write(chr(10).join(L))
except Exception:  # noqa: BLE001
    pass
print("PAR_GONDOLA_SKY_LINE DONE")
