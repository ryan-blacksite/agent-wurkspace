"""cl_bay_float_houses: houses and a cul-de-sac float over the bay water; give them land or a pier.

Job 223 of the office swarm (SWARM.md), label prefix cl223x_, folder City/Cleanup/Bay.

Ryan's request, word for word (SWARM.md job row 223):
"Cleanup: Bay: houses and a cul-de-sac float over water; put them on land or a pier"

CLEANUP_NOTES.md heading, word for word:
"Bay: Houses and their road float over the water"
- Where: north-east bay, x 30000..36000, y 34000..40000.
- What's wrong: A group of houses, their lawns and a cul-de-sac road hang over open water with nothing under them.
- Done looks like: Every house and road stands on land or on a built pier, and none hangs over the water.

What this script does (label prefix cl223x_, folder City/Cleanup/Bay)
- Destroys only its own cl223x_* actors at the start, then builds again (safe to re-run). Nothing else is ever
  moved, hidden or deleted: the houses and the road are supported from below, never edited.
- Finds what floats inside the job area at run time: every visible house / garage / garden / lane / ground piece
  whose lowest point has open water under it. Merged surface meshes (out_promenade lays every coast lane and lawn
  in one mesh) are sampled on a 3 m grid and traced upward from the water line, so only the part of them that is
  really above the water is picked up.
- Groups the floating footprints into 5 cm height bands, merges each band into rectangles on a 25 cm grid, and
  builds a stone quay island under them: an ashlar body from the sea bed up to just under each piece (1 cm clear,
  never touching it), a granite paving cap on every terrace, and a riprap rock toe at the water line. Terraces step
  up with the houses, so every house and every bit of road stands on stone.
- Every plinth is checked with city_clear.Clearance (allow_water=True: this job exists to build a pier over the
  bay) before anything is placed, and claimed after. A blocked spot is skipped and logged.
- Look: pale ashlar quay stone, granite coping, dark riprap at the water line (the ashlar material already darkens
  and greens at the water line). Existing project materials only, no new assets.

Run in the live editor (PC session only):
    py "Scripts/cl_bay_float_houses.py"
Log: cl_bay_float_houses.txt next to this script.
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

P = "cl223x_"
FOLDER = "City/Cleanup/Bay"
LOG = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
CUBE = "/Engine/BasicShapes/Cube"
SPHERE = "/Engine/BasicShapes/Sphere"
PLANE = "/Engine/BasicShapes/Plane"

AREA = (30000.0, 36000.0, 34000.0, 40000.0)      # the job's Where, from CLEANUP_NOTES.md
AX0, AX1, AY0, AY1 = AREA
WATER_Z = -3750.0                                # bay water surface (RULES.md heights)
SEABED_Z = -4550.0                               # sea floor used by city_ocean where nothing else is traced
GAP = 1.0                                        # pier top stays this far under a piece: never touches it
CELL = 300.0                                     # sample / support cell, 3 m
LEVEL_STEP = 5.0                                 # pier terraces are grouped in 5 cm bands (always rounded down)
GRID = 25.0                                      # merge grid, 25 cm
ROCK_STEP = 400.0                                # riprap toe spacing
ROCK_MIN_TOP = 160.0                             # rocks only where the quay stands this far over the water

MATS = {
    "quay": "/Game/Bay/SeawallDetail/M_Wallx_Ashlar",   # procedural ashlar, wet band at the water line
    "cap": "/Game/City/Grid/MI_Grid_Granite",            # granite paving for the terrace tops
    "rock": "/Game/Bay/SeawallDetail/M_Wallx_Riprap",    # procedural quarry stone
}

# What can be a floating house, garden or road piece (matched on actor label, mesh name, component name).
CAND = re.compile(r"house|villa|cottage|home\b|garage|basement|garden|lawn|lane|road|drive|path|kerb|curb|"
                  r"pav(ing|e)|ground|terrace", re.I)
# Never a house or road: water planes, boats (they float by design), the coast terrain and the sky.
SKIP = re.compile(r"water|boat|ship|yacht|wake|buoy|sky|cloud|fog|terrain|landscape", re.I)
SKIP_CLASSES = ("Landscape", "LandscapeProxy", "LandscapeStreamingProxy", "WorldPartitionHLOD")

L = []


def log(*a):
    s = " ".join(str(x) for x in a)
    L.append(s)
    print(s)


def fail(msg):
    raise RuntimeError(msg)


# ------------------------------------------------------------------ scene helpers
WORLD = None


def trace(p0, p1, ignore=()):
    """First blocking hit along the segment: (z of the hit, hit actor or None), or None."""
    r = unreal.SystemLibrary.line_trace_single(WORLD, unreal.Vector(*p0), unreal.Vector(*p1),
                                               unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, list(ignore),
                                               unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z, (t[9] if len(t) > 9 else None)


def path_of(a):
    return a.get_path_name() if a is not None else ""


def clamp_rect(x0, x1, y0, y1):
    return max(x0, AX0), min(x1, AX1), max(y0, AY0), min(y1, AY1)


def inside_area(x0, x1, y0, y1):
    return x1 > AX0 and x0 < AX1 and y1 > AY0 and y0 < AY1


def load_materials():
    out = {}
    for k, path in MATS.items():
        m = unreal.load_asset(path)
        if m is None:
            fail(f"material missing: {path} (expected under unreal/Content)")
        out[k] = m
    log(f"materials: {len(out)} loaded from /Game")
    return out


# ------------------------------------------------------------------ instanced output
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh + material (InstancedStaticMeshComponent)."""
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                                             blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():   # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(),
                                                                  unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


def xform(x, y, z, yaw=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


class Batch:
    """Queues instances by part and turns each queue into one ISM actor."""

    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat, t, shadow=True):
        self.q.setdefault(key, (sm, mat, [], shadow))[2].append(t)

    def box(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.5 or y1 - y0 < 0.5 or z1 - z0 < 0.5:
            return
        self.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2,
                                       sx=(x1 - x0) / 100.0, sy=(y1 - y0) / 100.0, sz=(z1 - z0) / 100.0), shadow)

    def plane(self, key, mat, x0, x1, y0, y1, z):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        if x1 - x0 < 0.5 or y1 - y0 < 0.5:
            return
        self.add(key, PLANE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, z,
                                       sx=(x1 - x0) / 100.0, sy=(y1 - y0) / 100.0), False)

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        self.add(key, SPHERE, mat, xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def flush(self):
        k = n = 0
        for key, (sm, mat, ts, shadow) in self.q.items():
            ism_actor(key, unreal.load_asset(sm), mat, ts, shadow)
            k += 1
            n += len(ts)
        self.q = {}
        return k, n


# ------------------------------------------------------------------ finding what floats
def is_candidate(label, mesh_name="", comp_name=""):
    t = " ".join(n for n in (label, mesh_name, comp_name) if n)
    if SKIP.search(t):
        return False
    return bool(CAND.search(t))


def floats_at(x, y, z_bottom):
    """True when the first solid thing under (x, y) is the water or nothing (open water under the piece)."""
    h = trace((x, y, z_bottom - 2.0), (x, y, -9000.0))
    return h is None or h[0] <= WATER_Z + 5.0


def add_box_cells(cells, box, what):
    """Split a piece's plan box into 3 m cells and keep the cells that float."""
    x0, x1, y0, y1 = clamp_rect(box[0], box[1], box[2], box[3])
    if x1 - x0 < 1.0 or y1 - y0 < 1.0:
        return
    zb = box[4]
    if zb <= WATER_Z + 2.0:
        log(f"  {what}: bottom z {zb:.0f} is at or under the water line, skipped")
        return
    ix0, ix1 = int(math.floor((x0 - AX0) / CELL)), int(math.ceil((x1 - AX0) / CELL))
    iy0, iy1 = int(math.floor((y0 - AY0) / CELL)), int(math.ceil((y1 - AY0) / CELL))
    n = 0
    for ix in range(ix0, ix1):
        for iy in range(iy0, iy1):
            cx0 = max(x0, AX0 + ix * CELL)
            cx1 = min(x1, AX0 + (ix + 1) * CELL)
            cy0 = max(y0, AY0 + iy * CELL)
            cy1 = min(y1, AY0 + (iy + 1) * CELL)
            if cx1 - cx0 < 1.0 or cy1 - cy0 < 1.0:
                continue
            if floats_at((cx0 + cx1) / 2.0, (cy0 + cy1) / 2.0, zb):
                cells.append((cx0, cx1, cy0, cy1, zb - GAP, what))
                n += 1
    if n:
        log(f"  {what}: {n} floating cells, bottom z {zb:.0f}")


def underside_of(actor, x, y):
    """Lowest surface of this actor at (x, y), traced upward from the water line (skips what stands below it)."""
    z = WATER_Z + 1.0
    for _ in range(20):
        h = trace((x, y, z), (x, y, 60000.0))
        if h is None:
            return None
        hz, ha = h
        if path_of(ha) == path_of(actor):
            return hz
        z = hz + 2.0
    return None


def gather_cells(eas):
    cells = []
    n_comp = 0
    for a in eas.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(P):
            continue
        if a.get_class().get_name().startswith(SKIP_CLASSES):
            continue
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if not comps:
            continue
        for c in comps:
            if not c.is_visible():
                continue
            sm = c.static_mesh
            if sm is None:
                continue
            if not is_candidate(label, sm.get_name(), c.get_name()):
                continue
            n_comp += 1
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                bb = sm.get_bounding_box()
                lo, hi = bb.min, bb.max
                corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
                for i in range(c.get_instance_count()):
                    t = c.get_instance_transform(i, True)
                    pts = [t.transform_location(p) for p in corners]
                    box = (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts),
                           max(p.y for p in pts), min(p.z for p in pts), max(p.z for p in pts))
                    if not inside_area(*box[:4]):
                        continue
                    add_box_cells(cells, box, f"{label}[{i}]")
            else:
                o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                if o.z + e.z <= WATER_Z + 2.0:      # wholly under the water line: nothing to support
                    continue
                if not inside_area(o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y):
                    continue
                x0, x1, y0, y1 = clamp_rect(o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y)
                ix0, ix1 = int(math.floor((x0 - AX0) / CELL)), int(math.ceil((x1 - AX0) / CELL))
                iy0, iy1 = int(math.floor((y0 - AY0) / CELL)), int(math.ceil((y1 - AY0) / CELL))
                n = 0
                for ix in range(ix0, ix1):
                    for iy in range(iy0, iy1):
                        cx0 = max(x0, AX0 + ix * CELL)
                        cx1 = min(x1, AX0 + (ix + 1) * CELL)
                        cy0 = max(y0, AY0 + iy * CELL)
                        cy1 = min(y1, AY0 + (iy + 1) * CELL)
                        if cx1 - cx0 < 1.0 or cy1 - cy0 < 1.0:
                            continue
                        hz = underside_of(a, (cx0 + cx1) / 2.0, (cy0 + cy1) / 2.0)
                        if hz is not None and hz > WATER_Z + 2.0:
                            cells.append((cx0, cx1, cy0, cy1, hz - GAP, label))
                            n += 1
                if n:
                    log(f"  {label}: {n} floating surface cells")
    log(f"scanned {n_comp} candidate components")
    return cells


# ------------------------------------------------------------------ terraces
def rasterize(cells):
    """(band -> {(ix, iy): lowest top}) for the pier footprint at each height band."""
    levels = {}
    for x0, x1, y0, y1, top, _what in cells:
        q = math.floor(top / LEVEL_STEP) * LEVEL_STEP
        ix0, ix1 = int(math.floor((x0 - AX0) / GRID)), int(math.ceil((x1 - AX0) / GRID))
        iy0, iy1 = int(math.floor((y0 - AY0) / GRID)), int(math.ceil((y1 - AY0) / GRID))
        d = levels.setdefault(q, {})
        for ix in range(ix0, ix1):
            for iy in range(iy0, iy1):
                old = d.get((ix, iy))
                if old is None or top < old:
                    d[(ix, iy)] = top
    return levels


def merge_squares(sq):
    """Cover a mapping of grid squares with a few rectangles (extend right, then up)."""
    left = set(sq)
    rects = []
    for iy, ix in sorted((y, x) for (x, y) in left):
        if (ix, iy) not in left:
            continue
        x1 = ix
        while (x1 + 1, iy) in left:
            x1 += 1
        y1 = iy
        while all((x, y1 + 1) in left for x in range(ix, x1 + 1)):
            y1 += 1
        for y in range(iy, y1 + 1):
            for x in range(ix, x1 + 1):
                left.discard((x, y))
        rects.append((ix, x1 + 1, iy, y1 + 1))
    return rects


def terraces(cells):
    out = []
    levels = rasterize(cells)
    for heights in levels.values():
        for ix0, ix1, iy0, iy1 in merge_squares(heights):
            top = min(heights[(x, y)] for x in range(ix0, ix1) for y in range(iy0, iy1))
            out.append((AX0 + ix0 * GRID, AX0 + ix1 * GRID, AY0 + iy0 * GRID, AY0 + iy1 * GRID, top))
    out.sort(key=lambda r: (r[4], r[2], r[0]))
    log(f"terraces: {len(cells)} floating cells -> {len(out)} stone rectangles on {len(levels)} levels")
    return out


# ------------------------------------------------------------------ build
def sea_bed(x0, x1, y0, y1, z_start, water):
    """Lowest solid ground under a rectangle (water planes ignored); SEABED_Z when nothing is traced."""
    zs = []
    for fx in (0.12, 0.5, 0.88):
        for fy in (0.12, 0.5, 0.88):
            x, y = x0 + (x1 - x0) * fx, y0 + (y1 - y0) * fy
            h = trace((x, y, z_start), (x, y, -12000.0), water)
            if h is not None:
                zs.append(h[0])
    return min(zs) if zs else SEABED_Z


def plan_plinths(rects, water):
    plans = []
    for x0, x1, y0, y1, top in rects:
        if top <= WATER_Z + 2.0:
            log(f"skip pier [{x0:.0f},{x1:.0f}]x[{y0:.0f},{y1:.0f}]: top {top:.0f} is below the water line")
            continue
        base = sea_bed(x0, x1, y0, y1, top - 2.0, water) - 150.0
        if top - base < 50.0:
            log(f"skip pier [{x0:.0f},{x1:.0f}]x[{y0:.0f},{y1:.0f}]: only {top - base:.0f} cm over the sea bed")
            continue
        plans.append({"rect": (x0, x1, y0, y1), "base": base, "top": top, "ok": False, "rocks": []})
    log(f"planned {len(plans)} piers")
    return plans


def check_and_claim(clear, plans, rng):
    """Check everything against the untouched level first, then claim: stacked terraces must not block each other."""
    for p in plans:
        x0, x1, y0, y1 = p["rect"]
        p["ok"] = clear.is_clear(x0, x1, y0, y1, p["base"], p["top"],
                                what=f"pier [{x0:.0f},{x1:.0f}]x[{y0:.0f},{y1:.0f}] top {p['top']:.0f}")
    kept = [p for p in plans if p["ok"]]
    for p in kept:
        x0, x1, y0, y1 = p["rect"]
        p["rocks"] = rock_spots(p, kept, rng)
    # rock spots are checked too, still before any of our claims exist
    for p in kept:
        good = []
        for (x, y, rx, ry, rz, yaw) in p["rocks"]:
            r = max(rx, ry)                    # the rock is turned: check its full round envelope
            cz = WATER_Z - 20.0
            if clear.is_clear(x - r, x + r, y - r, y + r, cz - rz, cz + rz, what="riprap stone"):
                good.append((x, y, rx, ry, rz, yaw))
        p["rocks"] = good
    for p in kept:
        x0, x1, y0, y1 = p["rect"]
        clear.claim(x0 - 120.0, x1 + 120.0, y0 - 120.0, y1 + 120.0, p["base"], p["top"])
    log(f"clearance: {len(kept)} piers clear, {len(plans) - len(kept)} skipped")
    return kept


def rock_spots(p, kept, rng):
    """Half-submerged stones along the water line of a pier edge that no other terrace covers."""
    x0, x1, y0, y1 = p["rect"]
    top = p["top"]
    if top <= WATER_Z + ROCK_MIN_TOP:
        return []
    per = 2.0 * ((x1 - x0) + (y1 - y0))
    steps = max(4, int(per // ROCK_STEP))
    out = []
    for s in range(steps):
        d = per * s / steps
        if d < (x1 - x0):
            x, y = x0 + d, y0
        elif d < (x1 - x0) + (y1 - y0):
            x, y = x1, y0 + d - (x1 - x0)
        elif d < 2.0 * (x1 - x0) + (y1 - y0):
            x, y = x1 - (d - (x1 - x0) - (y1 - y0)), y1
        else:
            x, y = x0, y1 - (d - 2.0 * (x1 - x0) - (y1 - y0))
        if any(q is not p and q["rect"][0] - 60.0 < x < q["rect"][1] + 60.0
               and q["rect"][2] - 60.0 < y < q["rect"][3] + 60.0 for q in kept):
            continue
        rx, ry, rz, yaw = rng.uniform(45, 85), rng.uniform(45, 85), rng.uniform(45, 80), rng.uniform(0, 180)
        px, py = x + rng.uniform(-25, 25), y + rng.uniform(-25, 25)
        r = max(rx, ry)
        if px - r < AX0 or px + r > AX1 or py - r < AY0 or py + r > AY1:
            continue
        out.append((px, py, rx, ry, rz, yaw))
    return out


def build(batch, plans, mats):
    n_rock = 0
    for p in plans:
        x0, x1, y0, y1 = p["rect"]
        batch.box("quay", mats["quay"], x0, x1, y0, y1, p["base"], p["top"])
        batch.plane("cap", mats["cap"], x0, x1, y0, y1, p["top"] + 0.5)
        for (x, y, rx, ry, rz, yaw) in p["rocks"]:
            batch.ell("toe", mats["rock"], x, y, WATER_Z - 20.0, rx, ry, rz, yaw=yaw)
            n_rock += 1
    log(f"piers: {len(plans)} built, riprap toe: {n_rock} stones")


def run():
    global WORLD
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

    own = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in own:
        eas.destroy_actor(a)
    log(f"own actors removed: {len(own)} (prefix {P})")

    mats = load_materials()
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    water = [a for a in eas.get_all_level_actors() if re.search(r"water", a.get_actor_label(), re.I)]
    log(f"water actors ignored by the sea-bed trace: {[a.get_actor_label() for a in water] or 'none'}")

    cells = gather_cells(eas)
    if not cells:
        log("nothing floating found inside the job area: nothing built")
        return
    plans = plan_plinths(terraces(cells), water)
    kept = check_and_claim(clear, plans, random.Random(223))
    if not kept:
        log("every pier was skipped: nothing built")
        return
    batch = Batch()
    build(batch, kept, mats)
    k, n = batch.flush()
    log(f"made {n} instances in {k} instanced actors")


try:
    run()
    log("done")
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc())
    raise
finally:
    try:
        with open(LOG, "w", encoding="utf-8") as _f:
            _f.write("\n".join(L) + "\n")
    except OSError:
        print("could not write the log", LOG)
