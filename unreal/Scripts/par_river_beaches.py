"""653. par_river_beaches (label prefix prvrx_, folder City/Paradise/RiverBeaches).

Ryan (SWARM.md job table row 653, word for word): "Town beaches along the River Walk:
sand banks with steps into the water, umbrellas, loungers, a kiosk, lifeguard chair".

Governing section (SWARM.md "Paradise layer 4 (650-669, Dec 13): add-only"): same rules as
630-649 -- your own prefix and folder, city_clear.Clearance before every piece, stand on
clear.ground(x, y), skip and log where that finds nothing, invented names, no people, no
real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's
pieces. "653 builds on the river's own banks, never in the boat lane." Every RULES.md
pass holds. No final pass.

Where (all from district_plan.py and the River Walk jobs on main, nothing invented here):
- The loop (LOOP_C, LOOP_A/B, CHANNEL_W 1800, WALK_W 600): water to +-900 cm off the
  centreline, 6 m walkways to +-1500 (the wall line: job 55's walls and jobs 56/57's
  shopfronts), RW_WATER_Z -4360, RW_WALK_Z -4260, walkway paving top WALK_TOP -4258
  (rw_banks.py), street G -3800. The tour barges (rw_life.py) cruise the loop mid-channel.
- A beach is a town-beach slot on the OUTER or ISLAND walkway: a sand bank (pad) on the
  water-edge strip (radial offsets 895..1145, 2.5 m deep, top 10 cm over the paving so no
  two surfaces are coplanar), stone steps from the pad down into the water at the edge
  (4 treads, 1.2 m max intrusion past the edge line into an 18 m channel -- the boat lane
  mid-channel stays 7+ m clear either side), three umbrellas, six loungers, a kiosk at
  the west end, a lifeguard chair at the east end, a lantern pole with a bulb wire
  strung to a mast on the kiosk roof.
- The walking lane stays clear per job 58's rule (2.5 m): the lane strip (radial
  1150..1390, 2.4 m) is clearance-checked with a tight margin so patios, planters and bars
  block the beach, and the terrace/shopfront walls (radial 1414+) stay 9+ cm outside the
  grown lane box. Nothing is built on stairs, bridges or the falls (STAIRS_OUTER /
  STAIRS_ISLAND, BRIDGES and 90 deg keep-outs in arc cm, as rw_life.py does), and built
  beaches keep 25 deg apart on the same bank.
- Every spot is found at run time: candidate thetas every 8 deg (outer) / 10 deg
  (island), keep-out filtered, then ground-traced (walkway paving +-60 cm) and
  clearance-checked; a blocked spot is skipped and logged. allow_water=True (the loop's
  east half sits inside city_clear's coarse bay-water rectangles, like jobs 55/58/267)
  with an in_site guard to RW_SITE. The sand slab and steps knowingly cap/abut job 55's
  channel edge (kerb lip, channel wall face): boxes whose label starts with rwb_/rwr_/
  rwf_ are treated as known edge geometry for those two boxes ONLY (rw_life.py's
  reasoning: the long RW pieces' boxes over-cover the real geometry). Every other box --
  including the lane strip, kiosk, and the steps vs tour barges (rwx_) -- is strict: any
  other job's piece blocks, and barges keep the steps honest.

What it builds (up to 3 beaches per bank, each with all of the job row's pieces):
sand bank pad, 4 water steps with 2 stone cheeks, 3 umbrella sets (pole, canopy, finial),
6 loungers (frame, cushion, tilted backrest, towel) with side tables, 1 kiosk (posts,
counter with stone top, open back shelf with glowing bottles, roof, 2 invented-name
signs, wire mast), 1 lifeguard chair (legs, platform, seat + backrest, ladder, canopy),
1 lantern pole with a sagging 6-bulb wire to the kiosk mast, 1 warm point light in the
kiosk (no shadows). Instanced: one ISM actor per part+material. Engine shapes + existing
materials only (all paths checked at run time BEFORE anything is destroyed, RULES.md
item 8); nothing new is created.

Safety: the only actors ever destroyed are prvrx_* from a previous run. Nothing existing
is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only, after jobs 54-59 are in the level):
    py "Scripts/par_river_beaches.py"
Log: par_river_beaches.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Model: Muse Spark 1.3 Contributor.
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
import district_plan as DP  # noqa: E402 -- import-safe (no Unreal calls at import)

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

P = "prvrx_"
FOLDER = "City/Paradise/RiverBeaches"
LOG = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"        # 100 cm across, centred
CYL = "/Engine/BasicShapes/Cylinder"     # 100 cm tall, 100 cm across, centred, axis +Z
SPHERE = "/Engine/BasicShapes/Sphere"    # 100 cm across, centred
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Existing materials only (RULES.md item 8). Every path was verified under
# unreal/Content/ on this branch and is re-checked at run time before anything is built.
MATS = {
    "sand": "/Game/Bay/M_Bay_Sand",
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "white": "/Game/City/Plazas/M_PLZ_White",
    "granite": "/Game/City/Grid/MI_Grid_Granite",
    "black": "/Game/City/StreetLife/M_Lifex_Black",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "cream": "/Game/City/StreetLife/M_Lifex_UmbCream",
    "teal": "/Game/City/StreetLife/M_Lifex_AwningTeal",
    "wire": "/Game/City/StreetLife/M_Lifex_Wire",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
}

# River Walk levels (district_plan / rw_banks.py).
WALK_TOP = DP.RW_WALK_Z + 2.0   # -4258: walkway paving top
SAND_TOP = WALK_TOP + 10.0      # -4248: sand pad top (10 cm proud of the paving)
WATER_Z = DP.RW_WATER_Z         # -4360: lower river surface
HALF_CH = DP.CHANNEL_W / 2.0    # 900: water edge offset from the centreline
WALL_OFF = HALF_CH + DP.WALK_W  # 1500: the wall line (walls and shopfronts)

# Pad geometry (radial offsets from the loop centreline; island side mirrors sign).
PAD_IN, PAD_OUT = 895.0, 1145.0     # sand pad radial extent (2.5 m strip at the water edge)
PAD_HALF_LEN = 1000.0               # pad half length along the shore (20 m beach)
LANE_IN, LANE_OUT = 1150.0, 1390.0  # walking-lane check strip (wall side of the pad)
STEP_W = 320.0                      # steps width along the shore
STEP_DROP = (WALK_TOP - WATER_Z) / 4.0   # 25.5 cm per tread (4 treads to the water)

# Keep-outs along the ring (arc cm each side of the plan point, as rw_life.py does).
STAIR_KEEP = 950.0
BRIDGE_KEEP = 650.0
FALLS_KEEP = 1500.0
MIN_SEP_DEG = 25.0                  # built beaches keep this far apart on the same bank
MAX_PER_BANK = 3

# Candidate centreline thetas (deg). Falls at 90, footbridges at 0/180/270.
OUTER_THETAS = [float(t) for t in range(0, 360, 8)]
ISLAND_THETAS = [float(t) for t in range(5, 365, 10)]

NAMES = ["SANDLINE", "LOW WATER", "COVE SEVEN", "PALM REACH", "STILL SAND", "THE SHALLOWS"]

# Clearance boxes of the long River Walk edge pieces over-cover the real geometry, so for
# the sand slab and the steps (which cap/abut job 55's kerb and channel wall face) those
# labels count as known edge geometry. Everything else, and every other box, is strict.
KNOWN_EDGE = ("rwb_", "rwr_", "rwf_")

L = []
CNT = {}
TEXT_Q = []        # (label, text, x, y, z, yaw, size, color)
LIGHT_Q = []       # (label, x, y, z)
M = {}


def log(msg):
    L.append(str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A missing one stops the run BEFORE anything is destroyed."""
    for key, path in MATS.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError("material path missing on main: %s (key %s)" % (path, key))
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError("material did not load: %s (key %s)" % (path, key))
        M[key] = mat
    for path in (CUBE, CYL, SPHERE):
        if not eal.does_asset_exist(path):
            raise RuntimeError("mesh path missing on main: %s" % path)
        if unreal.load_asset(path) is None:
            raise RuntimeError("mesh did not load: %s" % path)
    log("materials/meshes: %d existing assets loaded, none created" % len(MATS))


# ------------------------------------------------------------------ ring geometry
def cm_per_deg(th, off=1000.0):
    a, b = DP.ring(off)
    t = math.radians(th)
    return math.hypot(a * math.sin(t), b * math.cos(t)) * math.pi / 180.0


def angdiff(a, b):
    return (a - b + 180.0) % 360.0 - 180.0


def at(th, off):
    x, y, yaw = DP.at(th, off)
    return x, y, yaw


def shore_point(thc, u, v):
    """World (x, y) for u cm along the shore from the beach centre and radial offset v."""
    return at((thc + u / cm_per_deg(thc, abs(v))) % 360.0, v)[:2]


def near_keepout(th, side):
    pts = [(b, BRIDGE_KEEP) for b in DP.BRIDGES]
    pts += [(s, STAIR_KEEP) for s in (DP.STAIRS_OUTER if side > 0 else DP.STAIRS_ISLAND)]
    pts.append((90.0, FALLS_KEEP))   # falls + plunge-pool deck: both banks stay clear
    for k, keep in pts:
        if abs(angdiff(th, k)) * cm_per_deg(th, 1000.0) < keep:
            return True
    return False


def in_site(x, y):
    s = DP.RW_SITE
    return s[0] <= x <= s[1] and s[2] <= y <= s[3]


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError("mesh for %s did not load" % label)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    # Label first: a failure below still leaves a prvrx_ actor the next run cleans up.
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
        blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
        so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW_SUB = ("bulb", "wire", "glass", "bottle", "flame")


class Batch:
    """Queues instances by (part, mesh, material); flush() turns each queue into one ISM actor."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _queue(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def xform(self, x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                                unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                                unreal.Vector(float(sx), float(sy), float(sz)))

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        """A Cube scaled to sx/sy/sz cm (full sizes), centred at (x, y, z)."""
        if min(sx, sy, sz) < 1.0:
            if self.warned < 20:
                log("WARNING: degenerate box %s at (%.0f,%.0f,%.0f) %.1fx%.1fx%.1f, skipped"
                    % (key, x, y, z, sx, sy, sz))
            self.warned += 1
            return
        self._queue(key, CUBE, mat,
                    self.xform(x, y, z, yaw=yaw, sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0,
                               pitch=pitch, roll=roll))
        bump("box_" + key)

    def cyl(self, key, mat, x, y, z, r, h, yaw=0.0, pitch=0.0):
        """A Cylinder r cm radius, h cm tall, centred at (x, y, z)."""
        if r < 1.0 or h < 1.0:
            if self.warned < 20:
                log("WARNING: degenerate cyl %s at (%.0f,%.0f,%.0f) r=%.1f h=%.1f, skipped"
                    % (key, x, y, z, r, h))
            self.warned += 1
            return
        self._queue(key, CYL, mat,
                    self.xform(x, y, z, yaw=yaw, sx=2.0 * r / 100.0, sy=2.0 * r / 100.0,
                               sz=h / 100.0, pitch=pitch))
        bump("cyl_" + key)

    def sph(self, key, mat, x, y, z, rx, ry=None, rz=None, yaw=0.0):
        """A Sphere scaled to rx/ry/rz cm radii, centred at (x, y, z)."""
        ry = rx if ry is None else ry
        rz = rx if rz is None else rz
        if min(rx, ry, rz) < 1.0:
            if self.warned < 20:
                log("WARNING: degenerate sph %s at (%.0f,%.0f,%.0f), skipped" % (key, x, y, z))
            self.warned += 1
            return
        self._queue(key, SPHERE, mat,
                    self.xform(x, y, z, yaw=yaw, sx=2.0 * rx / 100.0, sy=2.0 * ry / 100.0,
                               sz=2.0 * rz / 100.0))
        bump("sph_" + key)

    def seg(self, key, mat, p0, p1, r):
        """A cylinder of radius r from world p0 to p1 (base-mesh axis is +Z; pitch tilts it)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r < 0.5:
            if self.warned < 20:
                log("WARNING: degenerate seg %s (ln %.1f r %.1f), skipped" % (key, ln, r))
            self.warned += 1
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        self.cyl(key, mat, (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                 r, ln, yaw=yaw, pitch=pitch)
        bump("seg_" + key)

    def mesh(self, key, mesh, mat, x, y, z, yaw=0.0, s=1.0, sy=None, sz=None):
        sy = s if sy is None else sy
        sz = s if sz is None else sz
        self._queue(key, mesh, mat, self.xform(x, y, z, yaw=yaw, sx=s, sy=sy, sz=sz))
        bump("mesh_" + key)

    def flush(self):
        n = 0
        for (key, mesh, _mname), (mat, ts) in sorted(self.q.items()):
            if not ts:
                continue
            shadow = not any(s in key for s in NO_SHADOW_SUB)
            ism_actor(P + key, mesh, [mat] if mat is not None else [], ts, shadow)
            n += len(ts)
        k = len([1 for v in self.q.values() if v[1]])
        self.q = {}
        return k, n


# ------------------------------------------------------------------ clearance helpers
def strict_blocked(clear, x0, x1, y0, y1, z0, z1, margin):
    """First blocking label in the box, or None. Every job's pieces count."""
    return clear.blocked_by(x0, x1, y0, y1, z0, z1, margin)


def edge_blocked(clear, x0, x1, y0, y1, z0, z1, margin):
    """First blocking label that is NOT known River Walk edge geometry, or None.

    Read-only: walks clear's spatial hash and skips boxes of the edge pieces the sand
    slab and steps intentionally cap/abut (job 55's kerb/channel wall, job 54's ground
    planes, job 201's water). Tour barges (rwx_), lounges (rwl_), island (rwi_) and
    everything else still block.
    """
    q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))
    try:
        hits = list(clear._hits(q, margin))
    except Exception:  # noqa: BLE001 -- fall back to the strict public check
        return clear.blocked_by(x0, x1, y0, y1, z0, z1, margin)
    for i in hits:
        try:
            label = clear.boxes[i][1]
        except Exception:  # noqa: BLE001
            return "unreadable obstacle box"
        if label is None:
            continue
        if not label.startswith(KNOWN_EDGE):
            return label
    return None


# ------------------------------------------------------------------ one beach
class Beach:
    """A town-beach slot: centreline theta thc on bank side (+1 outer, -1 island)."""

    def __init__(self, clear, batch, side, thc, name):
        self.clear = clear
        self.b = batch
        self.side = side
        self.thc = thc
        self.name = name
        # Water lies toward the centreline on the outer bank, away from it on island.
        _cx, _cy, ny = at(thc, 1000.0 * side)
        self.ny = ny
        self.face = ny + (180.0 if side > 0 else 0.0)  # yaw facing the water
        self.v = lambda r: side * r                    # signed radial offset

    def w(self, u, r):
        """World (x, y) for u cm along the shore, r cm of radial offset magnitude."""
        return shore_point(self.thc, u, self.v(r))

    def ground_ok(self):
        """Walkway paving must be where the plan says at the pad's corners and centre."""
        for u, r in ((0.0, 1020.0), (-950.0, 1020.0), (950.0, 1020.0),
                     (-950.0, 920.0), (950.0, 920.0)):
            x, y = self.w(u, r)
            if not in_site(x, y):
                log("  beach %s: ground sample (%.0f,%.0f) outside RW_SITE" % (self.name, x, y))
                return False
            try:
                g = self.clear.ground(x, y)
            except Exception as e:  # noqa: BLE001
                log("  beach %s: ground trace failed at (%.0f,%.0f): %s" % (self.name, x, y, e))
                return False
            if g is None or abs(g - WALK_TOP) > 60.0:
                log("  beach %s: no walkway paving at (%.0f,%.0f) (ground %s)" % (self.name, x, y, g))
                return False
        return True

    def boxes_ok(self):
        """Sand slab + steps (edge-tolerant) and lane + kiosk (strict) must all be clear."""
        pad = [self.w(u, r) for u in (-PAD_HALF_LEN, PAD_HALF_LEN)
               for r in (PAD_IN, PAD_OUT)]
        x0, x1 = min(p[0] for p in pad), max(p[0] for p in pad)
        y0, y1 = min(p[1] for p in pad), max(p[1] for p in pad)
        self.pad_box = (x0, x1, y0, y1)
        lane = [self.w(u, r) for u in (-PAD_HALF_LEN, PAD_HALF_LEN)
                for r in (LANE_IN, LANE_OUT)]
        lx0, lx1 = min(p[0] for p in lane), max(p[0] for p in lane)
        ly0, ly1 = min(p[1] for p in lane), max(p[1] for p in lane)
        self.lane_box = (lx0, lx1, ly0, ly1)
        steps = [self.w(u, r) for u in (-STEP_W / 2.0, STEP_W / 2.0) for r in (780.0, 910.0)]
        sx0, sx1 = min(p[0] for p in steps), max(p[0] for p in steps)
        sy0, sy1 = min(p[1] for p in steps), max(p[1] for p in steps)
        self.step_box = (sx0, sx1, sy0, sy1)

        why = edge_blocked(self.clear, x0, x1, y0, y1, WALK_TOP - 7.0, WALK_TOP + 8.0, 50.0)
        if why:
            log("  beach %s: sand pad blocked by %s" % (self.name, why))
            return False
        why = edge_blocked(self.clear, sx0, sx1, sy0, sy1, WATER_Z - 40.0, WALK_TOP - 3.0, 30.0)
        if why:
            log("  beach %s: water steps blocked by %s" % (self.name, why))
            return False
        why = strict_blocked(self.clear, lx0, lx1, ly0, ly1, WALK_TOP + 18.0, WALK_TOP + 320.0,
                             15.0)
        if why:
            log("  beach %s: walking lane blocked by %s" % (self.name, why))
            return False
        # Kiosk volume (tall box over its end of the pad): strict, no edge exception.
        # Its bottom starts at the sand top, above job 55's kerb lip, so the channel
        # wall can never overlap it vertically -- only real furniture blocks.
        k = [self.w(u, r) for u in (-1015.0, -725.0) for r in (900.0, 1140.0)]
        kx0, kx1 = min(p[0] for p in k), max(p[0] for p in k)
        ky0, ky1 = min(p[1] for p in k), max(p[1] for p in k)
        why = strict_blocked(self.clear, kx0, kx1, ky0, ky1, SAND_TOP, SAND_TOP + 330.0,
                             30.0)
        if why:
            log("  beach %s: kiosk spot blocked by %s" % (self.name, why))
            return False
        return True

    def claim(self):
        x0, x1, y0, y1 = self.pad_box
        self.clear.claim(x0, x1, y0, y1, WALK_TOP - 40.0, SAND_TOP + 330.0)
        sx0, sx1, sy0, sy1 = self.step_box
        self.clear.claim(sx0, sx1, sy0, sy1, WATER_Z - 40.0, WALK_TOP)
        bump("beaches")

    # -- pieces (everything stands on SAND_TOP; bases sit 3 cm buried) --
    def sand(self):
        for u in (-800.0, -400.0, 0.0, 400.0, 800.0):
            x, y = self.w(u, 1020.0)
            self.b.box("sand", M["sand"], x, y, SAND_TOP - 7.5, 410.0, 250.0, 15.0,
                       yaw=self.ny + 90.0)
        # A darker wet-sand band at the water edge either side of the steps, sitting
        # proud of the sand so it reads (same dark neutral job 271 uses for wet sand).
        for u in (-875.0, -725.0, -575.0, -425.0, -275.0, 275.0, 425.0, 575.0, 725.0,
                  875.0):
            x, y = self.w(u, 912.0)
            self.b.box("sand_wetband", M["soil"], x, y, SAND_TOP - 1.0, 140.0, 44.0, 7.0,
                       yaw=self.ny + 90.0)
        bump("sand_pads")

    def steps(self):
        for i in range(4):
            r1, r0 = 905.0 - 30.0 * (i + 1), 905.0 - 30.0 * i
            top = WALK_TOP - STEP_DROP * (i + 1)
            x, y = self.w(0.0, (r0 + r1) / 2.0)
            self.b.box("step", M["stone"], x, y, top - 13.0, STEP_W, abs(r1 - r0), 26.0,
                       yaw=self.ny + 90.0)
            bump("steps")
        for sgn in (-1.0, 1.0):   # stone cheeks flanking the stair, caps 2 cm proud
            x, y = self.w(sgn * (STEP_W / 2.0 + 12.5), 845.0)
            self.b.box("step_cheek", M["stone"], x, y, (WALK_TOP + 2.0 + WATER_Z - 30.0) / 2.0,
                       25.0, 140.0, (WALK_TOP + 2.0) - (WATER_Z - 30.0), yaw=self.ny + 90.0)
        bump("step_cheeks", 2)

    def umbrella(self, u, mat):
        x, y = self.w(u, 1020.0)
        self.b.cyl("umb_pole", M["black"], x, y, SAND_TOP + 112.0, 5.0, 230.0)
        self.b.sph("umb_canopy", mat, x, y, SAND_TOP + 232.0, 130.0, 130.0, 32.0)
        self.b.sph("umb_finial", M["white"], x, y, SAND_TOP + 268.0, 7.0, 7.0, 9.0)
        bump("umbrellas")

    def side_table(self, u):
        x, y = self.w(u, 1010.0)
        self.b.cyl("table_base", M["black"], x, y, SAND_TOP + 6.0, 22.0, 18.0)
        self.b.cyl("table_post", M["black"], x, y, SAND_TOP + 30.0, 4.0, 42.0)
        self.b.cyl("table_top", M["white"], x, y, SAND_TOP + 52.0, 26.0, 5.0)
        # Two glowing bottles on the table (bottoms 0.5 cm proud of the top).
        for du in (-10.0, 8.0):
            r = math.radians(self.ny + 90.0)
            bx, by = x + math.cos(r) * du, y + math.sin(r) * du
            self.b.box("bottle", M["bulb"], bx, by, SAND_TOP + 63.0, 7.0, 7.0, 16.0)
        bump("side_tables")

    def kiosk(self):
        yaw = self.face
        r = math.radians(yaw)
        dx, dy = math.cos(r), math.sin(r)   # local +X: toward the water
        px, py = -dy, dx
        cx, cy = self.w(-860.0, 1020.0)     # kiosk centre on the pad's west end
        # Corner posts (buried 5 cm in the sand, tops meeting the roof slab).
        for lu, lr in ((-115.0, -95.0), (115.0, -95.0), (-115.0, 95.0), (115.0, 95.0)):
            x = cx + dx * lu + px * lr
            y = cy + dy * lu + py * lr
            self.b.cyl("kiosk_post", M["black"], x, y, SAND_TOP + 135.0, 6.0, 280.0)
        # Counter on the water side with a stone top; shelf wall on the lane side.
        x = cx + dx * 78.0
        y = cy + dy * 78.0
        self.b.box("kiosk_counter", M["granite"], x, y, SAND_TOP + 45.0, 56.0, 220.0, 96.0,
                   yaw=yaw)
        self.b.box("kiosk_top", M["stone"], x, y, SAND_TOP + 96.0, 66.0, 232.0, 6.0, yaw=yaw)
        # Open back shelf on the lane side: thin back panel, side panels, three
        # boards, glowing bottles standing on the boards (never buried in a solid).
        x = cx - dx * 100.0
        y = cy - dy * 100.0
        self.b.box("kiosk_shelf_back", M["black"], x, y, SAND_TOP + 93.0, 8.0, 220.0,
                   190.0, yaw=yaw)
        for lr in (-106.0, 106.0):
            self.b.box("kiosk_shelf_side", M["black"], x + px * lr, y + py * lr,
                       SAND_TOP + 93.0, 36.0, 8.0, 190.0, yaw=yaw)
        for lvl in (56.0, 106.0, 156.0):
            self.b.box("kiosk_shelf_board", M["black"], cx - dx * 83.0, cy - dy * 83.0,
                       SAND_TOP + lvl, 34.0, 212.0, 4.0, yaw=yaw)
            for off in (-80.0, -40.0, 0.0, 40.0, 80.0):
                bx = cx - dx * 83.0 + px * off
                by = cy - dy * 83.0 + py * off
                self.b.box("bottle", M["bulb"], bx, by, SAND_TOP + lvl + 10.0, 7.0, 7.0,
                           15.0)
        # Roof slab + fascia; signs face the water and the lane. A short mast on the
        # roof's east edge anchors the lantern wire to the east pole.
        self.b.box("kiosk_roof", M["white"], cx, cy, SAND_TOP + 268.0, 280.0, 260.0, 8.0,
                   yaw=yaw)
        self.b.box("kiosk_fascia", M["teal"], cx + dx * 138.0, cy + dy * 138.0,
                   SAND_TOP + 250.0, 8.0, 260.0, 30.0, yaw=yaw)
        TEXT_Q.append(("sign_water_%s" % self.name.lower().replace(" ", "_"), self.name,
                       cx + dx * 144.0, cy + dy * 144.0, SAND_TOP + 250.0, yaw, 26.0,
                       unreal.Color(r=255, g=244, b=225, a=255)))
        self.b.box("kiosk_fascia_back", M["teal"], cx - dx * 138.0, cy - dy * 138.0,
                   SAND_TOP + 250.0, 8.0, 260.0, 30.0, yaw=yaw)
        TEXT_Q.append(("sign_lane_%s" % self.name.lower().replace(" ", "_"), self.name,
                       cx - dx * 144.0, cy - dy * 144.0, SAND_TOP + 250.0, yaw + 180.0, 26.0,
                       unreal.Color(r=255, g=244, b=225, a=255)))
        mx, my = self.w(-725.0, 1100.0)
        self.b.cyl("wire_mast", M["black"], mx, my, SAND_TOP + 292.0, 4.0, 40.0)
        bump("wire_mast")
        LIGHT_Q.append(("kiosk_%s" % self.name.lower().replace(" ", "_"), cx, cy,
                        SAND_TOP + 220.0))
        bump("kiosks")

    def lifeguard_chair(self):
        yaw = self.face
        r = math.radians(yaw)
        dx, dy = math.cos(r), math.sin(r)
        px, py = -dy, dx
        cx, cy = self.w(875.0, 1020.0)
        for lu, lr in ((-55.0, -55.0), (55.0, -55.0), (-55.0, 55.0), (55.0, 55.0)):
            x = cx + dx * lu + px * lr
            y = cy + dy * lu + py * lr
            self.b.cyl("chair_leg", M["white"], x, y, SAND_TOP + 147.0, 5.0, 300.0)
        self.b.box("chair_platform", M["white"], cx, cy, SAND_TOP + 300.0, 130.0, 130.0,
                   10.0, yaw=yaw)
        # Seat + backrest (coral-cream: teal cushion reads lifeguard against white).
        x = cx - dx * 28.0
        y = cy - dy * 28.0
        self.b.box("chair_seat", M["teal"], x, y, SAND_TOP + 340.0, 60.0, 60.0, 10.0,
                   yaw=yaw)
        self.b.box("chair_back", M["teal"], x - dx * 30.0, y - dy * 30.0, SAND_TOP + 372.0,
                   10.0, 60.0, 56.0, yaw=yaw, pitch=-12.0)
        # Footrest rungs toward the water, hung between two sloped side rails bolted
        # under the platform's front lip. Rail slope meets every rung end.
        for sgn in (-1.0, 1.0):
            self.b.seg("chair_rail", M["black"],
                       (cx + dx * 62.0 + px * sgn * 35.0, cy + dy * 62.0 + py * sgn * 35.0,
                        SAND_TOP + 292.0),
                       (cx + dx * 84.0 + px * sgn * 35.0, cy + dy * 84.0 + py * sgn * 35.0,
                        SAND_TOP + 202.0), 3.0)
        for lu, lz in ((66.0, 277.0), (74.0, 241.0), (82.0, 205.0)):
            x = cx + dx * lu
            y = cy + dy * lu
            self.b.box("chair_step", M["white"], x, y, SAND_TOP + lz, 8.0, 70.0, 8.0,
                       yaw=yaw)
        # Canopy roof on slim posts.
        for lu, lr in ((-60.0, -60.0), (60.0, -60.0), (-60.0, 60.0), (60.0, 60.0)):
            x = cx + dx * lu + px * lr
            y = cy + dy * lu + py * lr
            self.b.cyl("chair_roofpost", M["black"], x, y, SAND_TOP + 375.0, 3.0, 140.0)
        self.b.box("chair_roof", M["cream"], cx, cy, SAND_TOP + 448.0, 150.0, 150.0, 6.0,
                   yaw=yaw)
        bump("lifeguard_chairs")

    def lantern_poles(self):
        """One lantern pole at the pad's east end; the bulb wire runs from the kiosk
        roof mast to its top (a west pole would pierce the kiosk roof)."""
        x, y = self.w(940.0, 1110.0)
        self.b.cyl("pole", M["black"], x, y, SAND_TOP + 157.0, 6.0, 325.0)
        self.b.box("pole_base", M["black"], x, y, SAND_TOP + 1.0, 24.0, 24.0, 8.0)
        self.b.box("pole_lantern", M["bulb"], x, y, SAND_TOP + 313.0, 14.0, 14.0, 20.0)
        self.b.box("pole_cap", M["black"], x, y, SAND_TOP + 327.0, 20.0, 20.0, 5.0)
        bump("lantern_poles")
        mx, my = self.w(-725.0, 1100.0)
        p0, p1 = (mx, my, SAND_TOP + 310.0), (x, y, SAND_TOP + 318.0)
        for k in range(6):
            t0, t1 = k / 6.0, (k + 1) / 6.0
            a = (p0[0] + (p1[0] - p0[0]) * t0, p0[1] + (p1[1] - p0[1]) * t0,
                 p0[2] + (p1[2] - p0[2]) * t0 - 40.0 * math.sin(math.pi * t0))
            b = (p0[0] + (p1[0] - p0[0]) * t1, p0[1] + (p1[1] - p0[1]) * t1,
                 p0[2] + (p1[2] - p0[2]) * t1 - 40.0 * math.sin(math.pi * t1))
            self.b.seg("wire", M["wire"], a, b, 1.5)
        for t in (0.10, 0.26, 0.42, 0.58, 0.74, 0.90):
            wx = p0[0] + (p1[0] - p0[0]) * t
            wy = p0[1] + (p1[1] - p0[1]) * t
            wz = p0[2] + (p1[2] - p0[2]) * t - 40.0 * math.sin(math.pi * t)
            self.b.sph("wire_bulb", M["bulb"], wx, wy, wz - 8.0, 5.0, 5.0, 6.0)
            bump("wire_bulbs")

    def build(self):
        self.sand()
        self.steps()
        # Umbrella poles stand on the sand line; canopies may overhang loungers (2 m
        # above them) but poles keep 10+ cm off every lounger frame.
        for u, mat in ((-560.0, M["cream"]), (50.0, M["teal"]), (640.0, M["cream"])):
            self.umbrella(u, mat)
        for u, mat in ((-350.0, M["cream"]), (-190.0, M["cream"]),
                       (-30.0, M["teal"]), (130.0, M["teal"]),
                       (300.0, M["cream"]), (460.0, M["cream"])):
            ux, uy = self.w(u, 1000.0)
            yaw = self.face
            r = math.radians(yaw)
            dx, dy = math.cos(r), math.sin(r)
            self.b.box("lounge_frame", M["black"], ux, uy, SAND_TOP + 13.0, 190.0, 70.0,
                       32.0, yaw=yaw)
            self.b.box("lounge_cushion", mat, ux, uy, SAND_TOP + 34.0, 180.0, 62.0, 10.0,
                       yaw=yaw)
            bx, by = ux - dx * 62.0, uy - dy * 62.0
            self.b.box("lounge_back", mat, bx, by, SAND_TOP + 52.0, 58.0, 62.0, 10.0,
                       yaw=yaw, pitch=-28.0)
            tx, ty = ux + dx * 58.0, uy + dy * 58.0
            self.b.box("lounge_towel", M["white"], tx, ty, SAND_TOP + 41.0, 34.0, 50.0,
                       4.0, yaw=yaw)
            bump("loungers")
        self.side_table(-270.0)
        self.side_table(-110.0)
        self.side_table(380.0)
        self.kiosk()
        self.lifeguard_chair()
        self.lantern_poles()
        log("  beach %s (%s bank, theta %.0f): built" % (
            self.name, "outer" if self.side > 0 else "island", self.thc))


# ------------------------------------------------------------------ run
def spawn_texts():
    tmat = unreal.load_asset(TEXT_MAT) if eal.does_asset_exist(TEXT_MAT) else None
    if tmat is None:
        log("text material %s missing at spawn time: signs use the default" % TEXT_MAT)
    n = 0
    for label, text, x, y, z, yaw, size, color in TEXT_Q:
        try:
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
                c.set_editor_property("horizontal_alignment",
                                      unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment",
                                      unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as e:  # noqa: BLE001
                log("text alignment not set for %s: %s" % (label, e))
            if tmat is not None:
                c.set_editor_property("text_material", tmat)
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Signs")
            n += 1
        except Exception as e:  # noqa: BLE001
            log("text %s not made: %s" % (label, e))
    bump("signs", n)


def spawn_lights():
    n = 0
    for label, x, y, z in LIGHT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            c = a.point_light_component
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            c.set_editor_property("intensity", 25.0)
            c.set_editor_property("attenuation_radius", 900.0)
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("temperature", 2700.0)
            c.set_editor_property("cast_shadows", False)
            a.set_actor_label(P + "light_" + label)
            a.set_folder_path(FOLDER + "/Lights")
            n += 1
        except Exception as e:  # noqa: BLE001
            log("light %s not made: %s" % (label, e))
    bump("point_lights", n)


def try_bank(clear, batch, side, thetas, built):
    """Try candidate thetas on one bank; return the names built there."""
    names_here = []
    skip_keep, skip_sep = 0, 0
    for thc in thetas:
        if len(names_here) >= MAX_PER_BANK:
            break
        if near_keepout(thc, side):
            skip_keep += 1
            continue
        if any(abs(angdiff(thc, b)) < MIN_SEP_DEG for b in built):
            skip_sep += 1
            continue
        name = NAMES[(len(built) + (0 if side > 0 else 3)) % len(NAMES)]
        beach = Beach(clear, batch, side, thc, name)
        if not beach.ground_ok():
            log("bank %s theta %.0f: skipped (no walkway ground)" % (
                "outer" if side > 0 else "island", thc))
            continue
        if not beach.boxes_ok():
            continue
        beach.claim()
        beach.build()
        built.append(thc)
        names_here.append(name)
    log("bank %s: %d keep-out skips, %d separation skips" % (
        "outer" if side > 0 else "island", skip_keep, skip_sep))
    return names_here


def run():
    load_materials()
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    # Idempotent cleanup: only our own prefix, nothing else touched.
    removed = 0
    for a in ea.get_all_level_actors():
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
                removed += 1
        except Exception as e:  # noqa: BLE001
            log("warning: could not destroy actor: %s" % e)
    log("removed %d %s* actors (own prefix cleanup)" % (removed, P))

    batch = Batch()
    outer_built, island_built = [], []
    outer_names = try_bank(clear, batch, +1, OUTER_THETAS, outer_built)
    island_names = try_bank(clear, batch, -1, ISLAND_THETAS, island_built)
    parts, inst = batch.flush()
    spawn_texts()
    spawn_lights()
    log("beaches: outer %s; island %s" % (outer_names or "none", island_names or "none"))
    log("instanced parts: %d actors, %d instances" % (parts, inst))
    log("counts: %s" % CNT)
    log("lights: %d point (no shadows), strings are emissive only" % len(LIGHT_Q))
    log("done: additions only on the river banks; the boat lane mid-channel stays 7+ m "
        "clear of every step; nothing saved.")


if __name__ == "__main__":
    try:
        run()
    except Exception as e:  # noqa: BLE001
        log("FAILED: %s\n%s" % (e, traceback.format_exc()[-2400:]))
    try:
        with open(LOG, "w", encoding="utf-8") as _f:
            _f.write("\n".join(L) + "\n")
    except Exception:  # noqa: BLE001
        pass
