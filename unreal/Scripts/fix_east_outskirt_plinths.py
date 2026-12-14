"""fix_east_outskirt_plinths: stone plinths under the overhanging pads of the northeast outskirt (job 1158).

SWARM.md job table, row 1158, word for word:
"Northeast edge (medium). Where: the houses and venue pads on the open slope east of the grid,
x -62000..-56000, y 62000..83000. Wrong: their flat pads overhang the slope, with one side floating above the
ground. Do: add a stone plinth under each pad from 5 cm below its underside to 50 cm below the lowest ground under
it, steps from the pad down to the nearest road, and planting round the base. Done: from (-70000, 56000, 8000)
looking yaw 40 no pad edge floats. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's
actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`."
Folder City/Fix/Northeast/Plinths, label prefix feopx_.

What it builds (engine shapes and existing materials only, no new assets):
- For every flat pad in the box (a static mesh piece 4.5 m thick or less, at least 3.5 m on each side, whose
  underside stands over the ground on at least one side but which still meets ground on its uphill side: a
  house or venue pad on the slope, not a roof, wire or sign), it adds a stone plinth wall under the pad's edges,
  from 5 cm below the pad underside down to 50 cm below the lowest ground found along that edge. Each edge is
  split into short segments; a segment that city_clear says is clear is built and claimed, one blocked by an
  existing piece (another job's plinth, a tree, a wall) is skipped and logged, never moved or removed.
- Steps from each plinthed pad down to the nearest road: a solid stone stair, one tread at a time, each tread
  from the traced ground up to its height, so no tread floats. The bearing to the road is tried straight on and
  at +-25, 50 and 75 degrees; the one with the longest clear run wins. It stops at the first tread that is
  buried or blocked and logs how far it got.
- Planting round each plinth's base: the project's own shrub and palm meshes (when present) on the traced
  ground, one InstancedStaticMeshComponent actor per plant type, kept off roads, pads and blocked spots.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with feopx_, and nothing else. It
  never moves, hides, re-materials or deletes anything it did not make; its "Removes" is nothing.
- Every piece is checked with city_clear.Clearance before it is placed (is_clear / blocked_by) and claimed
  after; heights come from traced ground (clear.ground), never a guessed height.
- Nothing in the tower or the office: the box is 56..83 km away from them.
- Repeated parts are instanced (one ISM actor per part, mesh and material). Units are centimetres, z up.

Run in the live editor (PC session only):
    py "Scripts/fix_east_outskirt_plinths.py"
Log: fix_east_outskirt_plinths.txt next to this script. Safe to re-run: it rebuilds its own pieces.
"""
import math
import os
import random
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

P = "feopx_"
FOLDER = "City/Fix/Northeast/Plinths"
BOX = (-62000.0, -56000.0, 62000.0, 83000.0)      # x0, x1, y0, y1 (SWARM.md "Where")

GAP_MIN = 20.0            # an underside this far over the ground on one side is a floating pad edge
NEAR_GROUND = 350.0       # the uphill side must have ground this close under the pad: not a roof or a wire
PAD_MIN_SIDE = 350.0      # a pad is at least this wide both ways
PAD_MAX_SIDE = 8000.0     # bigger than this is a ground bank or a road slab, not a pad
PAD_MAX_T = 450.0         # a pad is a slab, at most this thick
WALL_T = 40.0            # plinth wall thickness
SEG_MAX = 400.0          # longest plinth wall segment tried in one go
FOUND_BELOW = 50.0        # plinth bottom: this far under the lowest ground it stands over
STEP_RISE = 18.0         # stair riser
STEP_RUN_MIN = 28.0      # shortest tread
STEP_RUN_MAX = 60.0      # longest tread
STEP_W = 150.0           # stair width
MAX_STEPS = 60           # treads per stair
MAX_STAIRS = 10          # pads that get a stair
PLANT_EVERY = 250.0       # planting spacing along a plinth's base
PLANT_OFF = 260.0         # planting distance outside the pad edge
MAX_PLANTS = 24          # plants per plinthed pad
MAX_PADS = 150           # pads plinthed per run (the biggest first), so one run stays bounded

MATS = {
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "granite": "/Game/City/RealBuildings/M_RB_PathGranite",
}
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
PALM = "/Game/Exterior/Props/SM_ext_palm"

# A piece whose label, component or mesh says one of these is not a pad (glass, rails, roofs, lights, plants,
# road surfaces...). Water pieces are caught by their material name.
EXCLUDE = re.compile(
    r"window|glass|rail|fence|roof|canopy|awning|umbrella|pergola|sign|banner|flag|wire|string|bulb|lamp|light|"
    r"neon|beam|truss|curtain|screen|antenna|dish|speaker|foliage|tree|palm|shrub|bush|hedge|grass|flower|leaf|"
    r"leaves|planter|statue|sculpt|asph|kerb|paint|lane|marking|zebra|crosswalk|sidewalk")

CUBE = "/Engine/BasicShapes/Cube"
ROAD_PREFIXES = ("r2rdx_", "r3rdx_", "oroadx_", "ogrdx_", "tramx_")

M = {}
SHRUB_OBJ = [None]
PALM_OBJ = [None]
LOG = []
COUNT = {}
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def aabb_rect(x, y, yaw, sx, sy):
    """Axis-aligned (x0, x1, y0, y1) round a sx x sy rectangle at (x, y) turned yaw."""
    pts = [rel(x, y, yaw, lx, ly) for lx in (-sx / 2.0, sx / 2.0) for ly in (-sy / 2.0, sy / 2.0)]
    return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))


def rect_dist(x, y, r):
    """Plan distance from (x, y) to the rectangle r = (x0, x1, y0, y1)."""
    px = min(max(x, r[0]), r[1])
    py = min(max(y, r[2]), r[3])
    return math.hypot(x - px, y - py)


def plan_overlap(a, b, margin=0.0):
    return (a[0] < b[1] + margin and b[0] - margin < a[1]
            and a[2] < b[3] + margin and b[2] - margin < a[3])


def in_box_plan(a, box, margin=0.0):
    return plan_overlap((a[0], a[1], a[2], a[3]), box, margin)


# ------------------------------------------------------------------ assets
def load_assets():
    """Existing materials and meshes only. A missing material stops the run before anything is destroyed."""
    for key, path in MATS.items():
        if not EAL.does_asset_exist(path):
            raise RuntimeError(f"required material missing: {path}")
        M[key] = unreal.load_asset(path)
    for path, slot in ((SHRUB, SHRUB_OBJ), (PALM, PALM_OBJ)):
        if EAL.does_asset_exist(path):
            slot[0] = unreal.load_asset(path)
        else:
            log(f"{path} not found: that plant is left out")
    log(f"assets: {len(M)} existing materials loaded, shrub {bool(SHRUB_OBJ[0])}, palm {bool(PALM_OBJ[0])}")


# ------------------------------------------------------------------ instancing (the tower_city_bay Batch pattern)
_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a = EA.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)      # first: a failure below still leaves a feopx_ actor to clean up next run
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
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    mel = unreal.MaterialEditingLibrary
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
            break
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in M:
            raise KeyError(f"material key {mk!r} is not loaded")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            ism_actor(f"{label}_{(mk or 'own')}_{mesh.rsplit('/', 1)[-1]}", mesh, M.get(mk) if mk else None, ts)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        self.q = {}


# ------------------------------------------------------------------ reading the level
def piece_record(label, comp_name, sm, mats, t):
    """One static mesh piece (an ISM instance or a whole component) with its world size, centre, yaw and AABB."""
    bb = sm.get_bounding_box()
    lo, hi = bb.min, bb.max
    sc = t.scale3d
    sx = (hi.x - lo.x) * sc.x
    sy = (hi.y - lo.y) * sc.y
    sz = (hi.z - lo.z) * sc.z
    mid = unreal.Vector((hi.x + lo.x) / 2.0, (hi.y + lo.y) / 2.0, (hi.z + lo.z) / 2.0)
    c = t.transform_location(mid)
    pts = [t.transform_location(unreal.Vector(x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y)
           for z in (lo.z, hi.z)]
    aabb = (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts),
            min(p.z for p in pts), max(p.z for p in pts))
    return {"label": label, "comp": comp_name, "mesh": sm.get_name(), "mats": mats,
            "cx": c.x, "cy": c.y, "cz": c.z, "yaw": t.rotation.rotator().yaw,
            "sx": sx, "sy": sy, "sz": sz, "aabb": aabb}


def scan_pieces():
    """Every visible static mesh piece whose plan box overlaps BOX, one instance at a time (own prefix skipped)."""
    pieces = []
    scanned = 0
    for a in EA.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(P):
            continue
        cls = a.get_class().get_name()
        if cls.startswith(("Landscape", "WorldPartitionHLOD")) or "HLOD" in label:
            continue
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if not comps:
            continue
        try:
            o, e = a.get_actor_bounds(False)[:2]
        except Exception:  # noqa: BLE001
            o, e = None, None
        if o is not None and not plan_overlap((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y), BOX, margin=3000.0):
            continue
        scanned += 1
        for c in comps:
            if not c.is_visible():
                continue
            sm = c.static_mesh
            if sm is None:
                continue
            mats = [m.get_name() for m in c.get_materials() if m is not None]
            try:
                if isinstance(c, unreal.InstancedStaticMeshComponent):
                    for i in range(c.get_instance_count()):
                        rec = piece_record(label, c.get_name(), sm, mats, c.get_instance_transform(i, True))
                        if in_box_plan(rec["aabb"], BOX):
                            pieces.append(rec)
                else:
                    rec = piece_record(label, c.get_name(), sm, mats, c.get_world_transform())
                    if in_box_plan(rec["aabb"], BOX):
                        pieces.append(rec)
            except Exception as ex:  # noqa: BLE001
                log(f"  could not read a piece of {label}: {ex}")
    log(f"scanned {scanned} actors near the box; {len(pieces)} pieces in it")
    return pieces


# ------------------------------------------------------------------ pads
def find_pads(pieces):
    """Flat, pad-sized slabs that are not water, plants, road surfaces or one of the excluded part names."""
    cands = []
    for p in pieces:
        a = p["aabb"]
        h = a[5] - a[4]
        if h < 5.0 or h > PAD_MAX_T:
            continue
        if p["label"].startswith(ROAD_PREFIXES):          # streets and their sidewalks are ground, not pads
            continue
        if min(p["sx"], p["sy"]) < PAD_MIN_SIDE or max(p["sx"], p["sy"]) > PAD_MAX_SIDE:
            continue
        if CC.is_vegetation(p["label"], p["comp"], p["mesh"]):
            continue
        names = f"{p['label']} {p['comp']} {p['mesh']}".lower()
        if EXCLUDE.search(names):
            continue
        if any("water" in m.lower() for m in p["mats"]):
            continue
        p["round"] = any(w in p["mesh"].lower() for w in ("cylinder", "round", "disc"))
        cands.append(p)
    cands.sort(key=lambda p: -(p["sx"] * p["sy"]))
    pads = []
    for p in cands:
        dup = False
        for q in pads:
            a, b = p["aabb"], q["aabb"]
            ox = min(a[1], b[1]) - max(a[0], b[0])
            oy = min(a[3], b[3]) - max(a[2], b[2])
            if ox > 0 and oy > 0 and abs(a[4] - b[4]) <= 150.0 and \
                    ox * oy > 0.4 * min((a[1] - a[0]) * (a[3] - a[2]), (b[1] - b[0]) * (b[3] - b[2])):
                dup = True
                break
        if not dup:
            pads.append(p)
    log(f"pads: {len(pads)} flat slabs of {len(cands)} candidates (after de-duplicating stacked copies)")
    return pads


def ring_ground(clear, pad):
    """Ground z round the pad, 150 and 450 cm outside every edge (its lowest is the lowest ground under it)."""
    hx, hy = pad["sx"] / 2.0, pad["sy"] / 2.0
    zs = []
    for off in (150.0, 450.0):
        for side in range(4):
            for k in range(5):
                tt = -0.5 + (k + 0.5) / 5.0
                if side == 0:
                    lx, ly = tt * 2 * hx, hy + off
                elif side == 1:
                    lx, ly = tt * 2 * hx, -hy - off
                elif side == 2:
                    lx, ly = hx + off, tt * 2 * hy
                else:
                    lx, ly = -hx - off, tt * 2 * hy
                x, y = rel(pad["cx"], pad["cy"], pad["yaw"], lx, ly)
                z = clear.ground(x, y)
                if z is not None:
                    zs.append(z)
    return zs


def ground_at(clear, x, y, z_top):
    """Ground under (x, y), traced down from z_top (so nothing above it is mistaken for ground)."""
    z = clear.ground(x, y, z_top)
    if z is None:
        z = clear.ground(x, y)
        if z is None or z > z_top + 1.0:
            return None
    return z


# ------------------------------------------------------------------ building
def fill_column(b, clear, pad, x, y, z0, z1, stats, depth=0):
    """One stone column under a pad edge, from z0 to z1. A blocked column is halved (the lower half first, so a
    wall under an existing short plinth still reaches the ground); a clear leaf is built and claimed."""
    seg_len = stats["seg"]
    ab = aabb_rect(x, y, pad["yaw"], seg_len, WALL_T)
    if z1 - z0 < 25.0:
        return 0
    if clear.blocked_by(ab[0], ab[1], ab[2], ab[3], z0, z1) is None:
        b.box("plinth", "stone", x, y, (z0 + z1) / 2.0, seg_len, WALL_T, z1 - z0, yaw=pad["yaw"])
        clear.claim(ab[0], ab[1], ab[2], ab[3], z0, z1)
        bump("plinth_segment")
        return 1
    if depth >= 2:
        return 0
    zm = (z0 + z1) / 2.0
    n = fill_column(b, clear, pad, x, y, z0, zm, stats, depth + 1)
    n += fill_column(b, clear, pad, x, y, zm, z1, stats, depth + 1)
    return n


def pad_half(pad):
    """Half sizes of the pad's plan footprint (a round pad is shrunk to the square inside its circle)."""
    s = 0.75 if pad.get("round") else 1.0
    return pad["sx"] / 2.0 * s, pad["sy"] / 2.0 * s


def build_pad(b, clear, pad, roads, pads, rng, stats):
    """Plinth walls under one pad's edges. Returns how many segments were built."""
    hx, hy = pad_half(pad)
    top = pad["aabb"][4] - 5.0                 # 5 cm below the pad underside
    made = 0
    for side in range(4):
        if side in (0, 1):
            length = pad["sx"]
            ly_c = (hy - WALL_T / 2.0) * (1.0 if side == 0 else -1.0)
            out = 30.0 if side == 0 else -30.0
        else:
            length = pad["sy"]
            lx_c = (hx - WALL_T / 2.0) * (1.0 if side == 2 else -1.0)
            out = 30.0 if side == 2 else -30.0
        n = max(1, int(math.ceil(length / SEG_MAX)))
        for i in range(n):
            t0 = -length / 2.0 + length * i / n
            t1 = -length / 2.0 + length * (i + 1) / n
            zs = []
            for t in (t0 + 10.0, (t0 + t1) / 2.0, t1 - 10.0):
                if side in (0, 1):
                    lx_s, ly_s = t, ly_c + (WALL_T / 2.0 + out)
                else:
                    lx_s, ly_s = lx_c + (WALL_T / 2.0 + out), t
                x, y = rel(pad["cx"], pad["cy"], pad["yaw"], lx_s, ly_s)
                z = clear.ground(x, y)
                if z is not None and z <= pad["aabb"][4] + 2000.0:
                    zs.append(z)
            if not zs:
                zs = pad["ring"]
            if not zs:
                continue
            gmin = min(zs)
            if top - gmin < GAP_MIN:            # no gap under this edge
                continue
            bottom = gmin - FOUND_BELOW
            if side in (0, 1):
                lx_c2, ly_c2, seg_len = (t0 + t1) / 2.0, ly_c, t1 - t0
            else:
                lx_c2, ly_c2, seg_len = lx_c, (t0 + t1) / 2.0, t1 - t0
            x, y = rel(pad["cx"], pad["cy"], pad["yaw"], lx_c2, ly_c2)
            stats["seg"] = seg_len
            got = fill_column(b, clear, pad, x, y, bottom, top, stats)
            if not got:
                stats["blocked"] += 1
                log(f"skip plinth under {pad['label']} at ({x:.0f}, {y:.0f}) z {bottom:.0f}..{top:.0f}: blocked")
            made += got
    return made


def stair_plan(clear, pad, ang, n, run, rise):
    """Treads of a stair from the pad edge along bearing ang, without placing anything."""
    hx, hy = pad_half(pad)
    r = math.radians(ang - pad["yaw"])
    dx, dy = math.cos(r), math.sin(r)
    tx = hx / abs(dx) if abs(dx) > 1e-6 else 1e12
    ty = hy / abs(dy) if abs(dy) > 1e-6 else 1e12
    tt = min(tx, ty) + 100.0
    ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    sx0, sy0 = pad["cx"] + ux * tt, pad["cy"] + uy * tt
    pad_top = pad["aabb"][5]
    treads = []
    for k in range(1, n + 1):
        x = sx0 + ux * (k * run - run / 2.0)
        y = sy0 + uy * (k * run - run / 2.0)
        z1 = pad_top - rise * k
        gz = ground_at(clear, x, y, z1 - 1.0)
        if gz is None or gz > z1 - 5.0:          # buried, or no ground under it
            break
        z0 = gz - 30.0
        ab = aabb_rect(x, y, ang, run + 2.0, STEP_W)
        if clear.blocked_by(ab[0], ab[1], ab[2], ab[3], z0, z1, margin=20.0) is not None:
            break
        treads.append({"x": x, "y": y, "z0": z0, "z1": z1, "aabb": ab})
    return {"ang": ang, "treads": treads}


def build_stairs(b, clear, pad, roads, stats):
    """A solid stone stair from the pad down toward the nearest road, on the clearest bearing."""
    if not roads:
        return
    best = None
    for r in roads:
        d = rect_dist(pad["cx"], pad["cy"], r)
        if best is None or d < best[0]:
            best = (d, r)
    if best is None:
        return
    d, road = best
    if d < 250.0 or d > 30000.0:
        return
    px = min(max(pad["cx"], road[0]), road[1])
    py = min(max(pad["cy"], road[2]), road[3])
    road_z = clear.ground(px, py)
    if road_z is None:
        log(f"stairs for {pad['label']}: no ground at the road point ({px:.0f}, {py:.0f})")
        return
    drop = pad["aabb"][5] - road_z
    if abs(drop) < 60.0:
        return
    rise = STEP_RISE if drop > 0 else -STEP_RISE
    n = min(int(math.ceil(abs(drop) / STEP_RISE)), int(d / STEP_RUN_MIN), MAX_STEPS)
    if n < 2:
        return
    run = min(STEP_RUN_MAX, d / n)
    base = math.degrees(math.atan2(py - pad["cy"], px - pad["cx"]))
    best_plan = None
    for off in (0.0, 25.0, -25.0, 50.0, -50.0, 75.0, -75.0):
        plan = stair_plan(clear, pad, base + off, n, run, rise)
        if best_plan is None or len(plan["treads"]) > len(best_plan["treads"]):
            best_plan = plan
    if best_plan is None or len(best_plan["treads"]) < 2:
        stats["no_stair_room"] += 1
        log(f"stairs for {pad['label']}: no clear bearing to the road at {d:.0f} cm")
        return
    for tr in best_plan["treads"]:
        b.box("step", "granite", tr["x"], tr["y"], (tr["z0"] + tr["z1"]) / 2.0, run + 2.0,
              STEP_W, tr["z1"] - tr["z0"], yaw=best_plan["ang"])
        clear.claim(tr["aabb"][0], tr["aabb"][1], tr["aabb"][2], tr["aabb"][3], tr["z0"], tr["z1"])
        bump("step")
    stats["stairs"] += 1
    log(f"stairs for {pad['label']}: {len(best_plan['treads'])} treads at bearing {best_plan['ang']:.0f} deg "
        f"(road {d:.0f} cm away, pad top {pad['aabb'][5]:.0f}, road top {road_z:.0f})")


def under_pad(pads, x, y):
    return any(p["aabb"][0] - 10.0 <= x <= p["aabb"][1] + 10.0 and p["aabb"][2] - 10.0 <= y <= p["aabb"][3] + 10.0
               for p in pads)


def on_road(roads, x, y):
    return any(r[0] - 100.0 <= x <= r[1] + 100.0 and r[2] - 100.0 <= y <= r[3] + 100.0 for r in roads)


def plant_base(b, clear, pad, pads, roads, rng, stats):
    """Shrubs and palms on the ground round the plinth's base, off roads, pads and blocked spots."""
    hx, hy = pad_half(pad)
    made = 0
    for side in range(4):
        length = (hx if side in (0, 1) else hy) * 2.0
        n = max(1, int(length / PLANT_EVERY))
        for i in range(n):
            if made >= MAX_PLANTS:
                return made
            tt = -length / 2.0 + length * (i + 0.5) / n
            if side == 0:
                lx, ly = tt, hy + PLANT_OFF
            elif side == 1:
                lx, ly = tt, -hy - PLANT_OFF
            elif side == 2:
                lx, ly = hx + PLANT_OFF, tt
            else:
                lx, ly = -hx - PLANT_OFF, tt
            x, y = rel(pad["cx"], pad["cy"], pad["yaw"], lx, ly)
            if on_road(roads, x, y) or under_pad(pads, x, y):
                continue
            gz = clear.ground(x, y)
            if gz is None or gz > pad["aabb"][5] + 300.0:
                continue
            if not clear.is_clear(x - 60.0, x + 60.0, y - 60.0, y + 60.0, gz, gz + 160.0, margin=10.0):
                continue
            if SHRUB_OBJ[0] is not None and (PALM_OBJ[0] is None or rng.random() < 0.85):
                s = rng.uniform(0.45, 0.8)
                b._put("plant_shrub", SHRUB, None, xform(x, y, gz, rng.uniform(0, 360), 0, 0, s, s, s))
                made += 1
                bump("shrub")
            else:
                s = rng.uniform(0.7, 0.9)
                b._put("plant_palm", PALM, None, xform(x, y, gz, rng.uniform(0, 360), 0, 0, s, s, s))
                made += 1
                bump("palm")
    return made


# ------------------------------------------------------------------ run
def main():
    load_assets()
    removed = 0
    for a in EA.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            EA.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")
    clear = CC.Clearance(own_prefix=P, log=log)
    pieces = scan_pieces()
    roads = [p["aabb"][:4] for p in pieces if p["label"].startswith(("r2rdx_", "oroadx_", "r3rdx_", "ogrdx_"))]
    log(f"road pieces in the box: {len(roads)}")
    pads = find_pads(pieces)

    overhang = []
    for p in pads:
        zs = ring_ground(clear, p)
        if not zs:
            continue
        p["ring"] = zs
        if min(zs) > p["aabb"][4] - GAP_MIN:          # nothing under it to fill
            continue
        if max(zs) < p["aabb"][4] - NEAR_GROUND:      # floats everywhere: a roof, a wire, not a pad on a slope
            continue
        overhang.append(p)
    overhang.sort(key=lambda p: -(p["sx"] * p["sy"]))
    log(f"pads overhanging their slope: {len(overhang)} of {len(pads)}")
    if len(overhang) > MAX_PADS:
        log(f"capping at the {MAX_PADS} biggest pads this run")
        overhang = overhang[:MAX_PADS]

    b = Batch()
    rng = random.Random(1158)
    stats = {"pads": 0, "blocked": 0, "stairs": 0, "no_stair_room": 0}
    for p in overhang:
        made = build_pad(b, clear, p, roads, pads, rng, stats)
        if not made:
            continue
        stats["pads"] += 1
        log(f"plinthed {p['label']} at ({p['cx']:.0f}, {p['cy']:.0f}) yaw {p['yaw']:.0f}: "
            f"{made} segments, pad {p['sx']:.0f} x {p['sy']:.0f} x {p['sz']:.0f}, "
            f"ground {min(p['ring']):.0f}..{max(p['ring']):.0f}, underside {p['aabb'][4]:.0f}")
        if stats["stairs"] < MAX_STAIRS:
            build_stairs(b, clear, p, roads, stats)
        plant_base(b, clear, p, pads, roads, rng, stats)
    b.flush()
    log(f"done: {stats['pads']} pads plinthed, {stats['blocked']} segments blocked, "
        f"{stats['stairs']} stairs, {stats['no_stair_room']} without stair room")
    log("counts: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log(f"clearance skips: {clear.skipped}")
    if not stats["pads"]:
        log("WARNING: no overhanging pad was plinthed this run")


try:
    main()
except Exception:  # noqa: BLE001
    log("ERROR")
    log(traceback.format_exc())
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG) + "\n")
except Exception:  # noqa: BLE001
    pass
print("FIX_EAST_OUTSKIRT_PLINTHS DONE")
