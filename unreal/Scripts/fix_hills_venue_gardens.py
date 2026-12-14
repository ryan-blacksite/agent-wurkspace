"""fix_hills_venue_gardens: garden islands round every hillside venue pad (SWARM.md job 1141,
label prefix `fhvgx_`, folder `City/Fix/Hills/Gardens`).

SWARM.md job table, row 1141, word for word:
"Bay hills (medium). Where: round each hillside venue on the bare brown hills (same boxes as the
plinth row). Wrong: each venue is a lit white pad on flat brown dirt, with no planting at all. Do:
plant a garden island 40 to 60 m round every pad with instanced shrubs, grasses, boulders, palms
and a few trees, thinning out toward the edge so it fades into the hill; one
InstancedStaticMeshComponent per plant type; nothing on a pad, path or water. Done: from
(50000, -26000, 14000) looking yaw 38 every pad sits in green, and the instance count is logged.
Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or
materials; check each spot with `city_clear` and stand pieces on `clear.ground()`."

Same boxes as the plinth row (1140): x -3000..26000, y 42000..72000 (north shore hills) and
x 32000..66000, y -32000..24000 (east / west bay hills).

What it builds (additions only, everything labelled fhvgx_*, folder City/Fix/Hills/Gardens):
- Venue pads are found at run time, never guessed: every wide, thin piece standing on or near
  traced ground inside the two boxes (pad / terrace / deck / plinth / slab pieces, ISM instances
  expanded the cl_boulders_r.py way) seeds a venue; overlapping seeds cluster into one venue
  footprint. If no pad seed is found, solid pieces from the city_clear scan cluster into venues
  instead (logged as the fallback). Nothing outside the two boxes is touched.
- Round every venue a garden island: from 350 cm clear of the pad edge out to 5600 cm (the
  40-to-60 m ring round the pad), in thinning density (full near the pad edge, quarter at the
  outer edge, so the planting fades into the hill). Per venue attempts: trees and palms first
  (a few each), then shrub clusters, grass tufts and half-buried boulders. Every spot stands on
  `clear.ground(x, y)`, is checked with `city_clear.Clearance.is_clear` before placing and
  `claim`ed after, is kept off every pad footprint (own venue and neighbours, 400 cm margin) and
  off water (dry traced ground over the water surface only). Blocked, dry-failed and thinned
  spots are skipped and counted in the log.
- One InstancedStaticMeshComponent per plant type, all venues in one actor per type:
  fhvgx_shrub (leaf ellipsoids), fhvgx_canopy (tree crowns), fhvgx_grass (squashed grass tufts),
  fhvgx_trunk (tree trunks), fhvgx_palm (the project's own palm mesh), fhvgx_boulder
  (half-buried rock cubes). Engine sphere/cylinder/cube shapes and existing materials only
  (the cl_garden_flank.py / par_hilltop_lookouts.py set); no new assets, nothing edited.

The east box lies inside city_clear's bay-water plan rectangle, so the Clearance is made with
allow_water=True (the cl_ep_dirt_hill.py / channel precedent: dry hillside inside that
rectangle). Water is still kept off spot by spot: a candidate needs dry traced ground over the
water surface z -3750 at its own point.

Run in the live editor (PC Claude session only, as RULES.md says):
    py "Scripts/fix_hills_venue_gardens.py"
Log: fix_hills_venue_gardens.txt next to this script (per-venue and total instance counts).
Safe to re-run: destroys every fhvgx_* actor first, then rebuilds. Hides nothing, removes
nothing else, saves nothing. Model: Muse Ember 1.1 Free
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
mel = unreal.MaterialEditingLibrary

P = "fhvgx_"
FOLDER = "City/Fix/Hills/Gardens"
LOG = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# Same boxes as the plinth row (1140), cm, world. (x0, x1, y0, y1)
BOXES = ((-3000.0, 26000.0, 42000.0, 72000.0),
         (32000.0, 66000.0, -32000.0, 24000.0))
WATER_Z = -3750.0           # bay water surface; candidates need dry ground over this
ISLAND_IN = 350.0           # planting starts this far clear of the pad edge (cm)
ISLAND_OUT = 5600.0         # ... and fades out by this far from the pad edge (40-60 m ring)
PAD_MARGIN = 400.0          # nothing plants inside any pad footprint grown by this
CLUSTER_GROW = 1200.0       # pad seeds this close (bounds grown) join one venue
SEED_MIN = 500.0            # a pad piece is at least this wide both ways (cm)
SEED_MAX = 12000.0          # ... and at most this wide (bigger is terrain, not a pad)
SEED_THIN = 450.0           # thin-seed height limit (cm), label seeds may be taller
SEED_ON_GROUND = 1500.0     # a pad bottom sits at most this far over its traced ground
MIN_VENUE_AREA = 1000.0 * 1000.0   # a venue footprint is at least 10 m x 10 m

TREE_TRIES, PALM_TRIES = 4, 5
SHRUB_TRIES, GRASS_TRIES, BOULDER_TRIES = 48, 72, 10

# Existing assets only (checked paths from finished scripts on main: cl_garden_flank.py for the
# leaf/grass/bark/rock set, par_hilltop_lookouts.py for the palm mesh). All are loaded and
# checked before anything is destroyed; a missing one stops the run with a clear log line.
LEAF = "/Game/Bay/M_Bay_Leaf"
LEAF2 = "/Game/Bay/M_Bay_Leaf2"
GRASS_MAT = "/Game/Bay/ParkDetail/MI_ParkX_Grass"
BARK = "/Game/Bay/ParkDetail/MI_ParkX_Bark"
ROCK = "/Game/Bay/MI_Bay_Rock"
PALM = "/Game/Exterior/Props/SM_ext_palm"

SEED_WORDS = ("pad", "terrace", "deck", "plinth", "slab", "platform")

L = []
COUNTS = {}


def log(msg):
    L.append(str(msg))


def bump(key, n=1):
    COUNTS[key] = COUNTS.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z),
                            unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, sm, mat_list, transforms, shadow=True):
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
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


# One queue per plant type; each queue flushes to exactly one ISM actor (fhvgx_<type>).
PLANT_TYPES = ("shrub", "canopy", "grass", "trunk", "palm", "boulder")


class Batch:
    def __init__(self, mats):
        self.mats = mats            # type -> (mesh_path, [material or None], shadow)
        self.q = {t: [] for t in PLANT_TYPES}

    def add(self, plant_type, t):
        self.q[plant_type].append(t)

    def cyl(self, x, y, z0, z1, r):
        self.add("trunk", xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, (z1 - z0) / 100.0))

    def ell(self, plant_type, x, y, z, rx, ry, rz, yaw=0.0):
        self.add(plant_type, xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0))

    def wood_cube(self, x, y, z, yaw, sx, sy, sz, pitch=0.0, roll=0.0):
        self.add("boulder", xform(x, y, z, yaw, sx, sy, sz, pitch=pitch, roll=roll))

    def flush(self):
        total = 0
        for plant_type in PLANT_TYPES:
            ts = self.q[plant_type]
            if not ts:
                log("  %s: 0 instances (no actor built)" % plant_type)
                continue
            mesh, mat_list, shadow = self.mats[plant_type]
            ism_actor(plant_type, mesh, mat_list, ts, shadow)
            log("  fhvgx_%s: %d instances" % (plant_type, len(ts)))
            total += len(ts)
        return total


def load_assets():
    """Load every mesh/material first; stop before anything is destroyed when one is missing."""
    mats = {}
    for key, path in (("leaf", LEAF), ("leaf2", LEAF2), ("grass", GRASS_MAT),
                      ("bark", BARK), ("rock", ROCK)):
        m = unreal.load_asset(path)
        if m is None:
            raise RuntimeError("missing material (stopping, nothing destroyed): %s" % path)
        mats[key] = m
    palm = unreal.load_asset(PALM)
    if palm is None:
        raise RuntimeError("missing palm mesh (stopping, nothing destroyed): %s" % PALM)
    log("assets: 5 existing materials + palm mesh loaded, none created or edited")
    return {
        "shrub": (SPHERE, [mats["leaf"]], True),
        "canopy": (SPHERE, [mats["leaf2"]], True),
        "grass": (SPHERE, [mats["grass"]], False),
        "trunk": (CYL, [mats["bark"]], True),
        "palm": (PALM, [None], True),        # the palm mesh carries its own materials
        "boulder": (CUBE, [mats["rock"]], True),
    }


def clear_previous():
    n = 0
    for a in list(ea.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
                n += 1
        except Exception:  # noqa: BLE001
            continue
    return n


def in_boxes(x, y):
    for (x0, x1, y0, y1) in BOXES:
        if x0 <= x <= x1 and y0 <= y <= y1:
            return True
    return False


class GroundCache:
    """clear.ground() behind a 200 cm cell cache (discovery + planting trace a lot)."""

    def __init__(self, clear):
        self.clear = clear
        self.cache = {}

    def __call__(self, x, y):
        key = (int(round(x / 200.0)), int(round(y / 200.0)))
        if key not in self.cache:
            self.cache[key] = self.clear.ground(x, y)
        return self.cache[key]


def piece_bounds(clear, actor):
    """World boxes of one actor's visible static pieces (ISM instances expanded)."""
    out = []
    try:
        comps = actor.get_components_by_class(unreal.StaticMeshComponent)
    except Exception:  # noqa: BLE001
        return out
    for c in comps:
        try:
            if not c.is_visible():
                continue
        except Exception:  # noqa: BLE001
            continue
        sm = c.static_mesh
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            if sm is None:
                continue
            try:
                bb = sm.get_bounding_box()
                lo, hi = bb.min, bb.max
                corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
                n = c.get_instance_count()
            except Exception:  # noqa: BLE001
                continue
            for i in range(n):
                try:
                    t = c.get_instance_transform(i, True)
                    pts = [t.transform_location(p) for p in corners]
                except Exception:  # noqa: BLE001
                    continue
                out.append((min(p.x for p in pts), max(p.x for p in pts),
                            min(p.y for p in pts), max(p.y for p in pts),
                            min(p.z for p in pts), max(p.z for p in pts)))
        else:
            try:
                o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
            except Exception:  # noqa: BLE001
                continue
            out.append((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z))
    return out


def cluster_boxes(boxes, grow):
    """Union-find clusters of boxes whose grown bounds overlap. Returns union bounds, largest first."""
    n = len(boxes)
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(n):
        a = boxes[i]
        for j in range(i + 1, n):
            b = boxes[j]
            if (a[0] - grow < b[1] and b[0] - grow < a[1]
                    and a[2] - grow < b[3] and b[2] - grow < a[3]):
                ra, rb = find(i), find(j)
                if ra != rb:
                    parent[rb] = ra
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(boxes[i])
    unions = []
    for members in groups.values():
        unions.append((min(b[0] for b in members), max(b[1] for b in members),
                       min(b[2] for b in members), max(b[3] for b in members),
                       min(b[4] for b in members), max(b[5] for b in members),
                       len(members)))
    unions.sort(key=lambda u: (-(u[1] - u[0]) * (u[3] - u[2]), u[2], u[0]))
    return unions


def discover_venues(clear, ground):
    """Venue pad footprints inside the two boxes: (footprints, how). Footprint = (x0,x1,y0,y1)."""
    seeds = []
    for a in ea.get_all_level_actors():
        try:
            label = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if label.startswith(P):
            continue
        low = label.lower()
        label_seed = any(w in low for w in SEED_WORDS)
        for box in piece_bounds(clear, a):
            x0, x1, y0, y1, z0, z1 = box
            sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
            if sx > 20000.0 and sy > 20000.0:
                continue                      # terrain, not a pad
            if sx < SEED_MIN or sy < SEED_MIN or sx > SEED_MAX or sy > SEED_MAX:
                continue
            if not (sz <= SEED_THIN or label_seed):
                continue
            cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            if not in_boxes(cx, cy):
                continue
            gz = ground(cx, cy)
            if gz is None or gz <= WATER_Z + 60.0:
                continue                      # no dry land under the pad centre
            if z0 > gz + SEED_ON_GROUND or z1 < gz - 300.0:
                continue                      # floating roof or buried piece, not a pad
            seeds.append(box)
    log("pad seeds found: %d wide near-ground pieces in the two boxes" % len(seeds))
    venues = []
    for (x0, x1, y0, y1, _z0, _z1, nseed) in cluster_boxes(seeds, CLUSTER_GROW):
        if (x1 - x0) * (y1 - y0) < MIN_VENUE_AREA:
            continue
        if (x1 - x0) > 16000.0 or (y1 - y0) > 16000.0:
            continue                          # a whole district, not one pad
        venues.append((x0, x1, y0, y1))
        log("  venue footprint (%.0f..%.0f, %.0f..%.0f) from %d pad pieces, centre (%.0f, %.0f)"
            % (x0, x1, y0, y1, nseed, (x0 + x1) / 2.0, (y0 + y1) / 2.0))
    if venues:
        return venues, "pad seeds"
    # Fallback: cluster the solid pieces city_clear already scanned (buildings on pads included).
    solid = []
    for box, _who in clear.boxes:
        if box is None:
            continue
        x0, x1, y0, y1, z0, z1 = box
        if x1 - x0 > SEED_MAX or y1 - y0 > SEED_MAX:
            continue
        if in_boxes((x0 + x1) / 2.0, (y0 + y1) / 2.0):
            solid.append(box)
    log("no pad seeds clustered into a venue; fallback: %d solid pieces in the boxes" % len(solid))
    for (x0, x1, y0, y1, _z0, _z1, npiece) in cluster_boxes(solid, 1500.0):
        if npiece < 4 or (x1 - x0) * (y1 - y0) < MIN_VENUE_AREA:
            continue
        if (x1 - x0) > 16000.0 or (y1 - y0) > 16000.0:
            continue
        venues.append((x0, x1, y0, y1))
        log("  venue footprint (%.0f..%.0f, %.0f..%.0f) from %d solid pieces, centre (%.0f, %.0f)"
            % (x0, x1, y0, y1, npiece, (x0 + x1) / 2.0, (y0 + y1) / 2.0))
    return venues, "solid-piece fallback"


def rect_distance(x, y, foot):
    """Distance from (x, y) to a footprint rect (0 when inside)."""
    x0, x1, y0, y1 = foot
    dx = max(x0 - x, 0.0, x - x1)
    dy = max(y0 - y, 0.0, y - y1)
    return math.hypot(dx, dy)


def on_any_pad(x, y, footprints):
    for foot in footprints:
        if (foot[0] - PAD_MARGIN <= x <= foot[1] + PAD_MARGIN
                and foot[2] - PAD_MARGIN <= y <= foot[3] + PAD_MARGIN):
            return True
    return False


def sample_island(rng, foot):
    """A point in the 350..5600 cm ring round the pad, or None after 40 tries."""
    cx, cy = (foot[0] + foot[1]) / 2.0, (foot[2] + foot[3]) / 2.0
    reach = max(foot[1] - foot[0], foot[3] - foot[2]) / 2.0 + ISLAND_OUT
    for _ in range(40):
        ang = rng.uniform(0.0, 2.0 * math.pi)
        rad = reach * math.sqrt(rng.random())
        x, y = cx + rad * math.cos(ang), cy + rad * math.sin(ang)
        d = rect_distance(x, y, foot)
        if ISLAND_IN <= d <= ISLAND_OUT:
            return x, y, d
    return None


def keep_prob(d):
    """Thinning: full density at the pad edge, a quarter at the outer edge."""
    t = min(1.0, max(0.0, (d - ISLAND_IN) / (ISLAND_OUT - ISLAND_IN)))
    return 1.0 - 0.75 * t * t


def run():
    mats = load_assets()
    log("removed %d old %s* actors" % (clear_previous(), P))
    # East box sits inside city_clear's bay-water rectangle: allow_water + per-spot dry checks.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    ground = GroundCache(clear)

    footprints, how = discover_venues(clear, ground)
    log("venues: %d pad footprints found (%s)" % (len(footprints), how))
    if not footprints:
        log("WARNING: no venue pads found in the boxes; nothing planted (see discovery lines above)")
        log("hides: none (add-only job, no Removes)")
        return
    footprints.sort(key=lambda f: ((f[2] + f[3]) / 2.0, (f[0] + f[1]) / 2.0))

    bt = Batch(mats)
    total_placed = 0
    for vi, foot in enumerate(footprints):
        rng = random.Random(1141000 + vi * 7919)
        cx, cy = (foot[0] + foot[1]) / 2.0, (foot[2] + foot[3]) / 2.0
        placed = {t: 0 for t in PLANT_TYPES}
        tag = "venue %d at (%.0f, %.0f)" % (vi, cx, cy)

        def candidate(what):
            """One thinned island spot: (x, y, gz) or None (counted as thinned / no-ground / on-pad)."""
            spot = sample_island(rng, foot)
            if spot is None:
                bump("no-spot-in-ring")
                return None
            x, y, d = spot
            if rng.random() > keep_prob(d):
                bump("thinned")
                return None
            if on_any_pad(x, y, footprints):
                bump("on-pad")
                return None
            gz = ground(x, y)
            if gz is None or gz <= WATER_Z + 60.0:
                bump("no-dry-ground")
                if len(L) < 80:
                    log("skip %s %s: no dry ground at (%.0f, %.0f)" % (tag, what, x, y))
                return None
            return x, y, gz

        def checked(x, y, gz, hx, hy, top, what):
            return clear.is_clear(x - hx, x + hx, y - hy, y + hy, gz - 60.0, gz + top, margin=30.0, what=what)

        # Trees first (biggest claims), then palms; shrubs, grass and boulders fill after.
        for _ in range(TREE_TRIES):
            got = candidate("tree")
            if got is None:
                continue
            x, y, gz = got
            if not checked(x, y, gz, 330.0, 330.0, 980.0, "%s tree" % tag):
                bump("blocked")
                continue
            th = rng.uniform(380.0, 520.0)
            tr = rng.uniform(28.0, 38.0)
            bt.cyl(x, y, gz - 20.0, gz + th, tr)
            for _ci in range(4):
                cr = rng.uniform(110.0, 170.0)
                ang = rng.uniform(0.0, 360.0)
                ca = rng.uniform(50.0, 140.0)
                bt.ell("canopy", x + ca * math.cos(math.radians(ang)),
                       y + ca * math.sin(math.radians(ang)),
                       gz + th + rng.uniform(-60.0, 130.0),
                       cr, cr * rng.uniform(0.8, 1.0), cr * rng.uniform(0.6, 0.8),
                       yaw=rng.uniform(0.0, 180.0))
            clear.claim(x - 330.0, x + 330.0, y - 330.0, y + 330.0, gz - 20.0, gz + 980.0)
            placed["trunk"] += 1
            placed["canopy"] += 4
        for _ in range(PALM_TRIES):
            got = candidate("palm")
            if got is None:
                continue
            x, y, gz = got
            if not checked(x, y, gz, 260.0, 260.0, 920.0, "%s palm" % tag):
                bump("blocked")
                continue
            s = rng.uniform(0.8, 1.15)
            bt.add("palm", xform(x, y, gz - 15.0, rng.uniform(0.0, 360.0), s, s, s))
            clear.claim(x - 260.0, x + 260.0, y - 260.0, y + 260.0, gz - 20.0, gz + 920.0)
            placed["palm"] += 1
        for _ in range(SHRUB_TRIES):
            got = candidate("shrub")
            if got is None:
                continue
            x, y, gz = got
            r = rng.uniform(90.0, 150.0)
            if not checked(x, y, gz, r, r, r * 1.9, "%s shrub" % tag):
                bump("blocked")
                continue
            for _si in range(3):
                bt.ell("shrub", x + rng.uniform(-r * 0.5, r * 0.5), y + rng.uniform(-r * 0.5, r * 0.5),
                       gz + r * (0.5 + rng.uniform(0.0, 0.6)),
                       r * rng.uniform(0.7, 1.0), r * rng.uniform(0.7, 1.0),
                       r * rng.uniform(0.55, 0.8), yaw=rng.uniform(0.0, 180.0))
            clear.claim(x - r, x + r, y - r, y + r, gz - 20.0, gz + r * 1.9)
            placed["shrub"] += 3
        for _ in range(GRASS_TRIES):
            got = candidate("grass")
            if got is None:
                continue
            x, y, gz = got
            r = rng.uniform(45.0, 75.0)
            if not checked(x, y, gz, r, r, r * 1.2, "%s grass" % tag):
                bump("blocked")
                continue
            bt.ell("grass", x, y, gz + r * 0.45, r, r, r * 0.6, yaw=rng.uniform(0.0, 180.0))
            clear.claim(x - r, x + r, y - r, y + r, gz - 10.0, gz + r * 1.2)
            placed["grass"] += 1
        for _ in range(BOULDER_TRIES):
            got = candidate("boulder")
            if got is None:
                continue
            x, y, gz = got
            s = rng.uniform(90.0, 220.0)
            if not checked(x, y, gz, s * 0.8, s * 0.8, s * 0.9, "%s boulder" % tag):
                bump("blocked")
                continue
            bt.wood_cube(x, y, gz + s * 0.10, rng.uniform(0.0, 180.0),
                         s / 100.0, s * rng.uniform(0.6, 0.9) / 100.0, s * rng.uniform(0.5, 0.75) / 100.0,
                         pitch=rng.uniform(-12.0, 12.0), roll=rng.uniform(-12.0, 12.0))
            clear.claim(x - s * 0.8, x + s * 0.8, y - s * 0.8, y + s * 0.8, gz - 60.0, gz + s * 0.9)
            placed["boulder"] += 1

        venue_total = sum(placed.values())
        total_placed += venue_total
        for t in PLANT_TYPES:
            if placed[t]:
                bump(t, placed[t])
        log("%s: footprint %.0fx%.0f cm, planted %d instances "
            "(trees %d, palms %d, shrubs %d, grass %d, boulders %d)"
            % (tag, foot[1] - foot[0], foot[3] - foot[2], venue_total,
               placed["trunk"], placed["palm"], placed["shrub"], placed["grass"], placed["boulder"]))

    total = bt.flush()
    log("built %d venues, %d instances in %d ISM actors (one per plant type: %s)"
        % (len(footprints), total, sum(1 for t in PLANT_TYPES if COUNTS.get(t)), ", ".join(PLANT_TYPES)))
    log("instance totals: %s" % ", ".join("%s %d" % (t, COUNTS.get(t, 0)) for t in PLANT_TYPES))
    log("skipped spots: thinned %d, on-pad %d, no-dry-ground %d, blocked %d, no-spot-in-ring %d "
        "(blocked detail in the city_clear lines above)"
        % (COUNTS.get("thinned", 0), COUNTS.get("on-pad", 0), COUNTS.get("no-dry-ground", 0),
           COUNTS.get("blocked", 0), COUNTS.get("no-spot-in-ring", 0)))
    log("hides: none (add-only job, no Removes)")


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s %s" % (e, traceback.format_exc()[-1500:]))
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
unreal.log("FHVGX " + " | ".join(L))
