"""cleanup2_survey: READ-ONLY survey of everything in the city that isn't sitting on real ground.

Ryan (Dec 15): "the city looks like a normal city but with random mistakes: floating pads in the water or in the
sky." Find anything that isn't sitting on real ground: villa and garden pads floating in the bay and channel, pads
and buildings hovering in the sky, pieces stranded on bare hillsides with no road to them, half-sunk or overlapping
props.

Changes nothing: no spawn, no move, no save. It reads every mesh piece in the level (one per static mesh component,
one per instance of an instanced mesh), runs downward line traces, and writes:
    C:/Projects/wurkit/_runner/cleanup2_suspects.json    the suspects (label, class, location, what is below, gap cm)
    C:/Projects/wurkit/_runner/cleanup2_inventory.json   every actor's box and cluster, for writing the fix scripts
    C:/Projects/wurkit/_runner/cleanup2_survey.log       progress and errors

How it decides "sitting on real ground":
- Terrain is the Landscape and any mesh more than 200 m across both ways (the coast ring, the graded ground).
  Water (a flat piece named water / ocean / sea / lake / river / pond / lagoon) is not ground.
- Pieces that touch (boxes within 25 cm, yaw-rotated footprints tested exactly) form a cluster: a house, its pad,
  the road it joins, the next block. A cluster is grounded when one of its pieces rests on or in the terrain
  (within 30 cm), or it holds a protected piece (DIST2_, the tower and office, the plateau pad): those are never
  suspects and count as real foundations.
- A cluster with no piece on the terrain is FLOATING: a pad over the bay, a platform in the sky.
- Also listed: plants whose base hangs in the air or stands in water, props more than 40 % buried in the terrain,
  grounded pieces standing in the water, exact duplicates, overlapping street props, and grounded clusters with no
  road within 80 m (stranded).

Skipped as suspects: DIST2_ actors, the tower and office (/Game/Tower, /Game/Lobby, /Game/Reception,
/Game/Floors89, ... and the tower plaza), the plateau pad north of town, hidden actors, HLOD stand-ins.

Run in the editor:  py "Scripts/cleanup2_survey.py"
"""
import json
import math
import os
import re
import time
import traceback

import unreal

_DIR = os.environ.get("CLEANUP2_DIR", "C:/Projects/wurkit/_runner")    # the env var is only for dry tests
OUT = _DIR + "/cleanup2_suspects.json"
INV = _DIR + "/cleanup2_inventory.json"
LOG = _DIR + "/cleanup2_survey.log"

G = -3800.0
WATER_Z = -3750.0
TERRAIN_SPAN = 20000.0
TOUCH = 25.0            # boxes this close count as touching
SEED_TOL = 30.0         # a piece whose bottom is within this of the terrain (or in it) rests on it
PHASE_BUDGET = 480.0    # seconds; a slow optional phase stops here and says so

PLAZA = (-3330.0, 2500.0, -2400.0, 2400.0)                 # Ryan's tower and its plaza
PLATEAU = (-160000.0, -112000.0, 124000.0, 160000.0)       # the plateau pad north of town
OFFICE_DIRS = ("/Game/Tower", "/Game/Lobby", "/Game/Reception", "/Game/Floors89", "/Game/FurnitureHQ",
               "/Game/Furniture/", "/Game/Branding", "/Game/Interact", "/Game/Kitchen", "/Game/Art/",
               "/Game/MetaHumans", "/Game/Minimap")

VEG_WORDS = re.compile(r"(?<!s)tree|palm|shrub|bush|hedge|scrub|olive|frond|fern|grass|flower|foliage|leaf|leaves")
NOT_VEG_WORDS = re.compile(r"planter|(?<![a-z])pot|grate|glass|frame|door|sign|canopy|wall|tower")
WATER_WORDS = re.compile(r"(?<![a-z])(water|ocean|sea|lake|river|pond|lagoon)(?![a-z])")
SKY_WORDS = re.compile(r"sky|dome|atmos|cloud|horizon|backdrop")
ROAD_WORDS = re.compile(r"road|street|avenue|asphalt|(?<![a-z])lane|drive|blvd|boulevard|highway|path|trail|"
                        r"sidewalk|pavement|paving|plaza|bridge|dock|pier|jetty|boardwalk|promenade|quay|track")
WET_OK_WORDS = re.compile(r"boat|yacht|ship|ferry|sail|kayak|canoe|buoy|jetski|raft|pontoon|dock|pier|jetty|pile|"
                          r"piling|quay|seawall|wall|bridge|marina|mooring|reef|rock|boulder|fountain|foam|wave|"
                          r"wake|swim|lily|fish|duck|swan|float|hull|barge|gondola|falls|bank|bed|channel|canal|"
                          r"pool|basin|beach|sand|shore|slip|ramp|step|stair|lock|weir")
FOUND_WORDS = re.compile(r"found|footing|pile|pier|pylon|column|base|skirt|plinth|wall|stair|step|ramp|pad|slab|"
                         r"deck|floor|pool|basin|tunnel|bed|bank|rock|boulder|cliff|stone|terrain|ground|soil|sand|"
                         r"beach|shore|dune|root|curb|kerb|road|street|path|pave|lot|plaza|terrace|garage|basement|"
                         r"cellar|retain|berm|grade|fill|quay|dock|bridge|trunk")
FLY_WORDS = re.compile(r"bird|gull|plane|drone|balloon|heli|blimp|kite|firework|lantern|cable|wire|string|banner|"
                       r"flag|beam|laser|moon|bulb|glow|festoon|drape|awning")
PROP_WORDS = re.compile(r"car|bus|truck|van|taxi|suv|sedan|vehicle|bench|lamp|pole|post|bollard|sign|hydrant|bin|"
                        r"kiosk|shelter|table|chair|planter|statue|cart|stall|bike|scooter")
ROCK_WORDS = re.compile(r"rock|boulder|stone|cliff|pebble")

F_EXCL, F_VEG, F_ROAD, F_WETOK, F_FOUND, F_FLY, F_PROP, F_ROCK = 1, 2, 4, 8, 16, 32, 64, 128

_t0 = time.time()


def log(m):
    try:
        with open(LOG, "a") as f:
            f.write("%7.1fs %s\n" % (time.time() - _t0, m))
    except Exception:
        pass


def hit_of(r):
    if isinstance(r, unreal.HitResult):
        return r
    if isinstance(r, (tuple, list)):
        for x in r:
            h = hit_of(x)
            if h is not None:
                return h
    return None


def r0(v):
    return int(round(v))


def main():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    actors = eas.get_all_level_actors()
    log("actors %d" % len(actors))
    notes = []

    # ------------------------------------------------------------------ tables
    ACT = []            # per actor: dict(label, cls, path, folder, loc, excl, obj, n, mesh, mat, pre)
    COMP = []           # per component: (object, name, mesh name, is instanced, flags)
    PB = []             # per piece: box (x0, x1, y0, y1, z0, z1)
    PF = []             # per piece: rotated footprint (cx, cy, hx, hy, cos, sin), or None when axis aligned
    PA = []             # per piece: actor index
    PC = []             # per piece: component index
    PI = []             # per piece: instance index, -1 for a plain component
    PX = []             # per piece: flags
    VEG = []            # plants, kept apart: (box, actor index, component index, instance index)
    TERRAIN = set()     # actor paths that are ground
    WATERP = set()      # actor paths that are water
    SKIPHIT = set()     # actor paths a trace must look past (HLOD, hidden)
    PATH2A = {}
    WATER_BIG = []      # (box, label) water pieces wider than 500 m
    WATER_GRID = {}     # 50 m cells -> [(box, label)]
    terrain_info = []
    water_info = []
    loose = []
    MB = {}             # mesh path -> (lo, hi)
    cnt = {"hidden": 0, "hlod": 0, "landscape": 0, "nomesh": 0, "inst": 0, "comp": 0}

    def in_rect(x, y, r):
        return r[0] <= x <= r[1] and r[2] <= y <= r[3]

    def add_water(box, label):
        if box[1] - box[0] > 50000.0 or box[3] - box[2] > 50000.0:
            WATER_BIG.append((box, label))
        else:
            for cx in range(int(box[0] // 5000), int(box[1] // 5000) + 1):
                for cy in range(int(box[2] // 5000), int(box[3] // 5000) + 1):
                    WATER_GRID.setdefault((cx, cy), []).append((box, label))
        if len(water_info) < 400:
            water_info.append({"label": label, "box": [r0(v) for v in box]})

    def actor_rec(a, label, cls, path, excl):
        ai = len(ACT)
        try:
            folder = str(a.get_folder_path())
        except Exception:
            folder = ""
        try:
            l = a.get_actor_location()
            loc = [r0(l.x), r0(l.y), r0(l.z)]
        except Exception:
            loc = [0, 0, 0]
        toks = label.split("_")
        ACT.append({"label": label, "cls": cls, "path": path, "folder": folder, "loc": loc, "excl": excl, "obj": a,
                    "n": 0, "mesh": "", "mat": "", "pre": "_".join(toks[:2]) if len(toks) > 1 else label[:16]})
        PATH2A[path] = ai
        return ai

    def piece_box(t, lo, hi):
        """Box and footprint of a mesh (local bounds lo..hi) under transform t. Third value: True when tilted."""
        tr = t.translation
        sc = t.scale3d
        ro = t.rotation.rotator()
        if abs(ro.pitch) > 1.0 or abs(ro.roll) > 1.0:
            pts = [t.transform_location(unreal.Vector(x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])
                   for z in (lo[2], hi[2])]
            return ((min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts),
                     min(p.z for p in pts), max(p.z for p in pts)), None, True)
        cxl = (lo[0] + hi[0]) * 0.5 * sc.x
        cyl = (lo[1] + hi[1]) * 0.5 * sc.y
        czl = (lo[2] + hi[2]) * 0.5 * sc.z
        hx = (hi[0] - lo[0]) * 0.5 * abs(sc.x)
        hy = (hi[1] - lo[1]) * 0.5 * abs(sc.y)
        hz = (hi[2] - lo[2]) * 0.5 * abs(sc.z)
        yaw = math.radians(ro.yaw)
        c = math.cos(yaw)
        s = math.sin(yaw)
        wx = tr.x + c * cxl - s * cyl
        wy = tr.y + s * cxl + c * cyl
        wz = tr.z + czl
        ex = abs(c) * hx + abs(s) * hy
        ey = abs(s) * hx + abs(c) * hy
        fp = None if (abs(s) < 0.02 or abs(c) < 0.02) else (wx, wy, hx, hy, c, s)
        return ((wx - ex, wx + ex, wy - ey, wy + ey, wz - hz, wz + hz), fp, False)

    # ------------------------------------------------------------------ scan
    has_spline = hasattr(unreal, "SplineMeshComponent")
    has_skel = hasattr(unreal, "SkeletalMeshComponent")
    for a in actors:
        try:
            label = a.get_actor_label()
            cls = a.get_class().get_name()
            path = a.get_path_name()
        except Exception:
            continue
        if cls.startswith("WorldPartitionHLOD") or "HLOD" in label:
            SKIPHIT.add(path)
            cnt["hlod"] += 1
            continue
        if cls.startswith("Landscape"):
            TERRAIN.add(path)
            cnt["landscape"] += 1
            continue
        hidden = False
        try:
            hidden = bool(a.is_temporarily_hidden_in_editor())
        except Exception:
            pass
        if not hidden:
            try:
                hidden = bool(a.is_hidden_ed())
            except Exception:
                pass
        if hidden:
            SKIPHIT.add(path)
            cnt["hidden"] += 1
            continue
        try:
            comps = list(a.get_components_by_class(unreal.StaticMeshComponent))
        except Exception:
            comps = []
        skels = []
        if has_skel:
            try:
                skels = list(a.get_components_by_class(unreal.SkeletalMeshComponent))
            except Exception:
                skels = []
        if not comps and not skels:
            cnt["nomesh"] += 1
            continue
        ai = -1
        a_excl = "dist2" if label.startswith("DIST2_") else ""
        for c in comps + skels:
            try:
                if not c.is_visible():
                    continue
                is_sm = isinstance(c, unreal.StaticMeshComponent)
                sm = c.static_mesh if is_sm else None
                if is_sm and sm is None:
                    continue
                mp = sm.get_path_name() if sm is not None else ""
                mname = sm.get_name() if sm is not None else "skeletal"
                cname = c.get_name()
                names = (label + " " + mname + " " + cname).lower()
                fl = 0
                if mp.startswith(OFFICE_DIRS):
                    a_excl = a_excl or "office"
                if VEG_WORDS.search(names) and not NOT_VEG_WORDS.search(names) or cls.startswith("InstancedFoliage"):
                    fl |= F_VEG
                if ROAD_WORDS.search(names):
                    fl |= F_ROAD
                if WET_OK_WORDS.search(names):
                    fl |= F_WETOK
                if FOUND_WORDS.search(names):
                    fl |= F_FOUND
                if FLY_WORDS.search(names):
                    fl |= F_FLY
                if PROP_WORDS.search(names):
                    fl |= F_PROP
                if ROCK_WORDS.search(names):
                    fl |= F_ROCK
                watery = bool(WATER_WORDS.search(names))
                skyish = bool(SKY_WORDS.search(names))
                is_ism = is_sm and isinstance(c, unreal.InstancedStaticMeshComponent)
                boxes = []     # (box, footprint, tilted, instance index)
                if not is_sm or (has_spline and isinstance(c, unreal.SplineMeshComponent)):
                    o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                    boxes.append(((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z), None, True, -1))
                else:
                    if mp not in MB:
                        bb = sm.get_bounding_box()
                        MB[mp] = ((bb.min.x, bb.min.y, bb.min.z), (bb.max.x, bb.max.y, bb.max.z))
                    lo, hi = MB[mp]
                    if is_ism:
                        for i in range(c.get_instance_count()):
                            t = c.get_instance_transform(i, True)
                            if isinstance(t, (tuple, list)):
                                t = t[-1]
                            if t is None:
                                continue
                            b, f, tilt = piece_box(t, lo, hi)
                            boxes.append((b, f, tilt, i))
                        cnt["inst"] += len(boxes)
                    else:
                        b, f, tilt = piece_box(c.get_world_transform(), lo, hi)
                        boxes.append((b, f, tilt, -1))
                        cnt["comp"] += 1
                ci = -1
                for b, f, tilt, inst in boxes:
                    dx = b[1] - b[0]
                    dy = b[3] - b[2]
                    dz = b[5] - b[4]
                    if dx > TERRAIN_SPAN and dy > TERRAIN_SPAN:
                        if watery:
                            WATERP.add(path)
                            add_water(b, label)
                        elif skyish:
                            SKIPHIT.add(path)
                        else:
                            TERRAIN.add(path)
                            col = "?"
                            try:
                                col = str(c.get_collision_enabled())
                            except Exception:
                                pass
                            if len(terrain_info) < 200:
                                terrain_info.append({"label": label, "cls": cls, "box": [r0(v) for v in b],
                                                     "collision": col, "excl": a_excl})
                        continue
                    if watery and dz <= 150.0:
                        WATERP.add(path)
                        add_water(b, label)
                        continue
                    if tilt and max(dx, dy, dz) > 3000.0:
                        if len(loose) < 300:
                            loose.append({"label": label, "comp": cname, "box": [r0(v) for v in b]})
                        continue
                    if ai < 0:
                        ai = actor_rec(a, label, cls, path, a_excl)
                    if ci < 0:
                        ci = len(COMP)
                        COMP.append((c, cname, mname, is_ism, fl))
                        if not ACT[ai]["mesh"]:
                            ACT[ai]["mesh"] = mp
                            try:
                                m0 = c.get_material(0)
                                ACT[ai]["mat"] = m0.get_path_name() if m0 is not None else ""
                            except Exception:
                                pass
                    ACT[ai]["n"] += 1
                    if fl & F_VEG:
                        VEG.append((b, ai, ci, inst))
                        continue
                    pf = fl
                    mx = (b[0] + b[1]) * 0.5
                    my = (b[2] + b[3]) * 0.5
                    if a_excl or in_rect(mx, my, PLAZA) or in_rect(mx, my, PLATEAU):
                        pf |= F_EXCL
                    PB.append(b)
                    PF.append(f)
                    PA.append(ai)
                    PC.append(ci)
                    PI.append(inst)
                    PX.append(pf)
            except Exception:
                if len(notes) < 40:
                    notes.append("scan error on %s: %s" % (label, traceback.format_exc().splitlines()[-1]))
        if ai >= 0 and a_excl:
            ACT[ai]["excl"] = a_excl
    N = len(PB)
    # an actor found to be office/DIST2 part-way through: mark all of its pieces
    for i in range(N):
        if ACT[PA[i]]["excl"]:
            PX[i] |= F_EXCL
    log("scan done: %d mesh actors, %d pieces, %d plants, %s; terrain actors %d, water actors %d" % (
        len(ACT), N, len(VEG), cnt, len(TERRAIN), len(WATERP)))

    # ------------------------------------------------------------------ traces
    TQ = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
    NONE = unreal.DrawDebugTrace.NONE
    ntrace = [0]

    def trace(x, y, z_from, ign):
        ntrace[0] += 1
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, z_from), unreal.Vector(x, y, -30000.0),
                                                   TQ, True, ign, NONE, True)
        h = hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        return (t[5].z, t[9] if len(t) > 9 else None)

    def _tz(x, y, z_from, own, n):
        ign = [own] if own is not None else []
        for _ in range(n):
            h = trace(x, y, z_from, ign)
            if h is None:
                return None
            if h[1] is None:
                return h[0]
            if h[1].get_path_name() in TERRAIN:
                return h[0]
            ign.append(h[1])
        return "unk"

    TZ = {}

    def tz(x, y, z_from, own=None):
        """Terrain height at x, y: a float, None (no terrain: open water or void), or "unk"."""
        k = (int(x // 100), int(y // 100))
        if k in TZ:
            return TZ[k]
        r = _tz(x, y, z_from, own, 12)
        if r is None:
            r = _tz(x, y, 60000.0, None, 60)
        TZ[k] = r
        return r

    def first_hit(x, y, z_from, own=None):
        """What is directly below: (z, label, class, kind, actor index) or None."""
        ign = [own] if own is not None else []
        for _ in range(8):
            h = trace(x, y, z_from, ign)
            if h is None:
                return None
            a = h[1]
            if a is None:
                return (h[0], "?", "?", "other", -1)
            p = a.get_path_name()
            if p in SKIPHIT:
                ign.append(a)
                continue
            kind = "terrain" if p in TERRAIN else ("water" if p in WATERP else "other")
            return (h[0], a.get_actor_label(), a.get_class().get_name(), kind, PATH2A.get(p, -1))
        return None

    def over_water(x, y, tzv):
        """Label of the water piece over x, y whose surface is above the terrain there, else ''."""
        tf = tzv if isinstance(tzv, float) else -1e9
        for b, lab in WATER_GRID.get((int(x // 5000), int(y // 5000)), ()):
            if b[0] <= x <= b[1] and b[2] <= y <= b[3] and tf < b[5] - 5.0:
                return lab
        for b, lab in WATER_BIG:
            if b[0] <= x <= b[1] and b[2] <= y <= b[3] and tf < b[5] - 5.0:
                return lab
        return ""

    # ------------------------------------------------------------------ grids and touching
    LV = bytearray(N)                    # 0 tiny, 1 medium, 2 big
    GRIDS = ({}, {}, {})
    CS = (400.0, 1500.0, 12000.0)
    for i in range(N):
        b = PB[i]
        md = max(b[1] - b[0], b[3] - b[2])
        lv = 0 if md <= 400.0 else (1 if md <= 3000.0 else 2)
        LV[i] = lv
        g = GRIDS[lv]
        cs = CS[lv]
        for cx in range(int(b[0] // cs), int(b[1] // cs) + 1):
            for cy in range(int(b[2] // cs), int(b[3] // cs) + 1):
                g.setdefault((cx, cy), []).append(i)
    STATIC = (dict(GRIDS[0]), dict(GRIDS[1]), dict(GRIDS[2]))   # the cell lists are replaced, never edited in place
    log("grids: tiny %d cells, medium %d, big %d" % (len(GRIDS[0]), len(GRIDS[1]), len(GRIDS[2])))

    def sat(i, j, m):
        """Exact plan test of two yaw-rotated rectangles, grown by m."""
        b = PB[i]
        fa = PF[i] or ((b[0] + b[1]) * 0.5, (b[2] + b[3]) * 0.5, (b[1] - b[0]) * 0.5, (b[3] - b[2]) * 0.5, 1.0, 0.0)
        b = PB[j]
        fb = PF[j] or ((b[0] + b[1]) * 0.5, (b[2] + b[3]) * 0.5, (b[1] - b[0]) * 0.5, (b[3] - b[2]) * 0.5, 1.0, 0.0)
        dx = fb[0] - fa[0]
        dy = fb[1] - fa[1]
        for ux, uy in ((fa[4], fa[5]), (-fa[5], fa[4]), (fb[4], fb[5]), (-fb[5], fb[4])):
            ra = fa[2] * abs(ux * fa[4] + uy * fa[5]) + fa[3] * abs(-ux * fa[5] + uy * fa[4])
            rb = fb[2] * abs(ux * fb[4] + uy * fb[5]) + fb[3] * abs(-ux * fb[5] + uy * fb[4])
            if abs(dx * ux + dy * uy) > ra + rb + m:
                return False
        return True

    seen = bytearray(N)

    def scan_take(i, levels):
        """Unseen pieces touching piece i in the given grid levels; marks them seen and drops seen ones from cells."""
        b = PB[i]
        x0 = b[0] - TOUCH
        x1 = b[1] + TOUCH
        y0 = b[2] - TOUCH
        y1 = b[3] + TOUCH
        z0 = b[4] - TOUCH
        z1 = b[5] + TOUCH
        fi = PF[i]
        out = []
        for lv in levels:
            g = GRIDS[lv]
            cs = CS[lv]
            for cx in range(int(x0 // cs), int(x1 // cs) + 1):
                for cy in range(int(y0 // cs), int(y1 // cs) + 1):
                    lst = g.get((cx, cy))
                    if not lst:
                        continue
                    keep = [j for j in lst if not seen[j]]
                    if len(keep) != len(lst):
                        g[(cx, cy)] = keep
                    for j in keep:
                        if seen[j]:
                            continue
                        c = PB[j]
                        if c[0] >= x1 or c[1] <= x0 or c[2] >= y1 or c[3] <= y0 or c[4] >= z1 or c[5] <= z0:
                            continue
                        if (fi is not None or PF[j] is not None) and not sat(i, j, TOUCH):
                            continue
                        seen[j] = 1
                        out.append(j)
        return out

    def first_touch(i, levels):
        """Any piece (in the static grids) touching piece i, or -1."""
        b = PB[i]
        x0 = b[0] - TOUCH
        x1 = b[1] + TOUCH
        y0 = b[2] - TOUCH
        y1 = b[3] + TOUCH
        z0 = b[4] - TOUCH
        z1 = b[5] + TOUCH
        fi = PF[i]
        for lv in levels:
            g = STATIC[lv]
            cs = CS[lv]
            for cx in range(int(x0 // cs), int(x1 // cs) + 1):
                for cy in range(int(y0 // cs), int(y1 // cs) + 1):
                    for j in g.get((cx, cy), ()):
                        c = PB[j]
                        if c[0] >= x1 or c[1] <= x0 or c[2] >= y1 or c[3] <= y0 or c[4] >= z1 or c[5] <= z0:
                            continue
                        if j == i:
                            continue
                        if (fi is not None or PF[j] is not None) and not sat(i, j, TOUCH):
                            continue
                        return j
        return -1

    # ------------------------------------------------------------------ clusters
    comp = [-1] * N
    par = {}

    def find(x):
        r = x
        while par.get(r, r) != r:
            r = par[r]
        while par.get(x, x) != x:
            nx = par[x]
            par[x] = r
            x = nx
        return r

    for i in range(N):                       # medium and big pieces among themselves
        if LV[i] == 0 or seen[i]:
            continue
        seen[i] = 1
        comp[i] = i
        q = [i]
        while q:
            p = q.pop()
            for j in scan_take(p, (1, 2)):
                comp[j] = i
                q.append(j)
    log("clustered medium and big pieces")
    for i in range(N):                       # small pieces onto the medium or big piece they touch
        if LV[i] == 0:
            j = first_touch(i, (1, 2))
            if j >= 0:
                comp[i] = comp[j]
    log("attached small pieces")
    for i in range(N):                       # small pieces among themselves
        if LV[i] != 0 or seen[i]:
            continue
        seen[i] = 1
        S = [i]
        q = [i]
        while q:
            p = q.pop()
            for j in scan_take(p, (0,)):
                S.append(j)
                q.append(j)
        roots = set(find(comp[s]) for s in S if comp[s] >= 0)
        if roots:
            r = min(roots)
            for o in roots:
                par[o] = r
        else:
            r = i
        for s in S:
            if comp[s] < 0:
                comp[s] = r
    CL = {}
    for i in range(N):
        r = find(comp[i])
        comp[i] = r
        CL.setdefault(r, []).append(i)
    log("clusters: %d" % len(CL))

    # ------------------------------------------------------------------ grounded or floating
    def samples(i):
        b = PB[i]
        cx = (b[0] + b[1]) * 0.5
        cy = (b[2] + b[3]) * 0.5
        pts = [(cx, cy)]
        dx = b[1] - b[0]
        dy = b[3] - b[2]
        if max(dx, dy) > 600.0:
            f = PF[i]
            if f:
                hx, hy, c, s = f[2], f[3], f[4], f[5]
            else:
                hx, hy, c, s = dx * 0.5, dy * 0.5, 1.0, 0.0
            uv = [(.9, .9), (-.9, .9), (.9, -.9), (-.9, -.9), (.9, 0), (-.9, 0), (0, .9), (0, -.9)]
            if max(hx, hy) > 3000.0:         # long pieces: more points along the long side
                n = min(20, int(max(hx, hy) / 1500.0))
                for k in range(1, n):
                    u = -0.9 + 1.8 * k / n
                    uv.append((u, 0.0) if hx >= hy else (0.0, u))
            for ux, uy in uv:
                lx = ux * hx
                ly = uy * hy
                pts.append((cx + c * lx - s * ly, cy + s * lx + c * ly))
        return pts

    def piece_gap(i):
        """(smallest bottom-to-terrain distance over the sample points or None, saw an unknown)."""
        b = PB[i]
        own = ACT[PA[i]]["obj"]
        best = None
        unk = False
        for x, y in samples(i):
            z = tz(x, y, b[5] + 200.0, own)
            if isinstance(z, float):
                g = b[4] - z
                if best is None or g < best:
                    best = g
            elif z == "unk":
                unk = True
        return best, unk

    CINFO = {}
    floating = []
    for r, mem in CL.items():
        info = {"n": len(mem), "grounded": False, "excl": False, "road": 0}
        bx = [1e18, -1e18, 1e18, -1e18, 1e18, -1e18]
        for i in mem:
            b = PB[i]
            if b[0] < bx[0]: bx[0] = b[0]
            if b[1] > bx[1]: bx[1] = b[1]
            if b[2] < bx[2]: bx[2] = b[2]
            if b[3] > bx[3]: bx[3] = b[3]
            if b[4] < bx[4]: bx[4] = b[4]
            if b[5] > bx[5]: bx[5] = b[5]
            fl = PX[i]
            if fl & F_EXCL:
                info["excl"] = True
            if fl & F_ROAD:
                info["road"] += 1
        info["box"] = bx
        CINFO[r] = info
        if info["excl"]:
            info["grounded"] = True
            continue
        mem.sort(key=lambda k: PB[k][4])
        best = None
        unk = False
        for i in mem:
            g, u = piece_gap(i)
            unk = unk or u
            if g is not None and (best is None or g < best):
                best = g
                if g <= SEED_TOL:
                    break
        info["gap"] = best
        info["unk"] = unk
        if best is not None and best <= SEED_TOL:
            info["grounded"] = True
        else:
            floating.append(r)
    log("grounded check done: %d floating clusters, %d traces so far" % (len(floating), ntrace[0]))

    # ------------------------------------------------------------------ helpers for the report
    def actor_groups(mem):
        by = {}
        for i in mem:
            by.setdefault(PA[i], []).append(i)
        return by

    def piece_ref(i):
        b = PB[i]
        return [COMP[PC[i]][1], PI[i], r0((b[0] + b[1]) * 0.5), r0((b[2] + b[3]) * 0.5), r0(b[4]), r0(b[5])]

    def pre_hist(mem, top=8):
        h = {}
        for i in mem:
            p = ACT[PA[i]]["pre"]
            h[p] = h.get(p, 0) + 1
        return sorted(h.items(), key=lambda kv: -kv[1])[:top]

    def near_pieces(bx, R, pred, limit, levels=(1, 2)):
        """Pieces within R (plan) of box bx that pass pred: [(distance, piece)], nearest first."""
        found = {}
        for lv in levels:
            g = STATIC[lv]
            cs = CS[lv]
            for cx in range(int((bx[0] - R) // cs), int((bx[1] + R) // cs) + 1):
                for cy in range(int((bx[2] - R) // cs), int((bx[3] + R) // cs) + 1):
                    for j in g.get((cx, cy), ()):
                        if j in found or not pred(j):
                            continue
                        c = PB[j]
                        ddx = max(bx[0] - c[1], c[0] - bx[1], 0.0)
                        ddy = max(bx[2] - c[3], c[2] - bx[3], 0.0)
                        d = math.hypot(ddx, ddy)
                        if d <= R:
                            found[j] = d
        return sorted(((d, j) for j, d in found.items()))[:limit]

    def comp_mat(ci):
        try:
            m0 = COMP[ci][0].get_material(0)
            return m0.get_path_name() if m0 is not None else ""
        except Exception:
            return ""

    suspects = []
    groups = []

    # ------------------------------------------------------------------ 1. floating clusters
    def area(r):
        b = CINFO[r]["box"]
        return (b[1] - b[0]) * (b[3] - b[2])

    floating.sort(key=area, reverse=True)
    n_ctx = 0
    for gi, r in enumerate(floating[:5000]):
        mem = CL[r]
        info = CINFO[r]
        bx = info["box"]
        low = mem[0]
        lb = PB[low]
        lx = (lb[0] + lb[1]) * 0.5
        ly = (lb[2] + lb[3]) * 0.5
        own = ACT[PA[low]]["obj"]
        tzl = tz(lx, ly, lb[5] + 200.0, own)
        fh = first_hit(lx, ly, lb[4] + 2.0, own)
        mx = (bx[0] + bx[1]) * 0.5
        my = (bx[2] + bx[3]) * 0.5
        wlab = over_water(lx, ly, tzl) or over_water(mx, my, tz(mx, my, bx[5] + 200.0))
        if fh is not None:
            below = {"label": fh[1], "cls": fh[2], "kind": fh[3], "z": r0(fh[0]), "gap_cm": r0(lb[4] - fh[0])}
        else:
            below = {"label": "", "cls": "", "kind": "nothing", "z": None, "gap_cm": None}
        if wlab:
            below["water"] = wlab
        by = actor_groups(mem)
        alist = []
        for ai, ps in by.items():
            A = ACT[ai]
            cxs = sum((PB[p][0] + PB[p][1]) * 0.5 for p in ps) / len(ps)
            cys = sum((PB[p][2] + PB[p][3]) * 0.5 for p in ps) / len(ps)
            zlo = min(PB[p][4] for p in ps)
            zhi = max(PB[p][5] for p in ps)
            ent = {"label": A["label"], "cls": A["cls"], "path": A["path"], "folder": A["folder"], "loc": A["loc"],
                   "centre": [r0(cxs), r0(cys)], "z0": r0(zlo), "z1": r0(zhi), "n_here": len(ps), "n_total": A["n"],
                   "mesh": A["mesh"]}
            if len(ps) < A["n"] or len(ps) <= 40:
                ent["pieces"] = [piece_ref(p) for p in ps[:300]]
            alist.append(ent)
        alist.sort(key=lambda e: -e["n_here"])
        names = " ".join(e["label"].lower() for e in alist[:40])
        grp = {"id": "F%d" % gi, "kind": "floating", "n_pieces": len(mem), "n_actors": len(alist),
               "box": [r0(v) for v in bx], "gap_terrain_cm": None if info.get("gap") is None else r0(info["gap"]),
               "terrain_z_under_lowest": r0(tzl) if isinstance(tzl, float) else tzl, "below": below,
               "uncertain": bool(info.get("unk")), "prefixes": pre_hist(mem),
               "hint_wet_ok": bool(WET_OK_WORDS.search(names)), "hint_fly": bool(FLY_WORDS.search(names)),
               "actors": alist[:1500]}
        big_enough = max(bx[1] - bx[0], bx[3] - bx[2]) >= 300.0
        if big_enough and n_ctx < 250:
            n_ctx += 1
            # plants standing on it
            riders = {}
            for vb, vai, vci, vin in VEG:
                vx = (vb[0] + vb[1]) * 0.5
                vy = (vb[2] + vb[3]) * 0.5
                if bx[0] <= vx <= bx[1] and bx[2] <= vy <= bx[3] and bx[4] - 50.0 <= vb[4] <= bx[5] + 300.0:
                    riders.setdefault((vai, vci), []).append([vin, r0(vx), r0(vy), r0(vb[4])])
            grp["plants_on_it"] = [{"label": ACT[k[0]]["label"], "path": ACT[k[0]]["path"], "comp": COMP[k[1]][1],
                                    "n": len(v), "inst": v[:400]} for k, v in riders.items()]
            # what is around: flat surfaces and roads within 150 m
            mset = set(mem)

            def ctx_ok(j):
                if j in mset:
                    return False
                c = PB[j]
                return bool(PX[j] & F_ROAD) or (c[5] - c[4] < 60.0 and max(c[1] - c[0], c[3] - c[2]) >= 600.0)

            ctx = []
            for d, j in near_pieces(bx, 15000.0, ctx_ok, 60):
                f = PF[j]
                ctx.append({"d": r0(d), "label": ACT[PA[j]]["label"], "comp": COMP[PC[j]][1],
                            "box": [r0(v) for v in PB[j]],
                            "yaw": r0(math.degrees(math.atan2(f[5], f[4]))) if f else 0,
                            "mat": comp_mat(PC[j]), "grounded": CINFO[comp[j]]["grounded"],
                            "road": bool(PX[j] & F_ROAD)})
            grp["nearby_surfaces"] = ctx
            # the land around it: an 11 x 11 grid of terrain height and what is on top
            pad = max(6000.0, 0.5 * max(bx[1] - bx[0], bx[3] - bx[2]))
            land = []
            for ix in range(11):
                for iy in range(11):
                    x = bx[0] - pad + (bx[1] - bx[0] + 2 * pad) * ix / 10.0
                    y = bx[2] - pad + (bx[3] - bx[2] + 2 * pad) * iy / 10.0
                    z = tz(x, y, bx[5] + 3000.0)
                    h = first_hit(x, y, bx[5] + 3000.0)
                    land.append([r0(x), r0(y), r0(z) if isinstance(z, float) else z,
                                 [r0(h[0]), h[1][:28], h[3]] if h else None,
                                 1 if over_water(x, y, z) else 0])
            grp["land_around"] = land
        groups.append(grp)
        for e in alist[:1500]:
            suspects.append({"kind": "floating", "group": grp["id"], "label": e["label"], "class": e["cls"],
                             "location": e["centre"] + [e["z0"]], "below": below.get("water") or below["label"] or below["kind"],
                             "below_kind": "water" if wlab else below["kind"],
                             "gap_cm": below["gap_cm"], "gap_terrain_cm": grp["gap_terrain_cm"]})
    log("floating clusters written: %d (context for %d)" % (len(groups), n_ctx))

    # ------------------------------------------------------------------ 2. plants in the air or in the water
    t_phase = time.time()
    try:
        vg = {}
        for k, (vb, vai, vci, vin) in enumerate(VEG):
            key = (vai, int((vb[0] + vb[1]) * 0.5 // 150), int((vb[2] + vb[3]) * 0.5 // 150))
            o = vg.get(key)
            if o is None or vb[4] < VEG[o][0][4]:
                vg[key] = k
        nv = 0
        vsus = {}
        for key, k in vg.items():
            nv += 1
            if nv % 5000 == 0 and time.time() - t_phase > PHASE_BUDGET:
                notes.append("plant check stopped at %d of %d (time)" % (nv, len(vg)))
                break
            vb, vai, vci, vin = VEG[k]
            if ACT[vai]["excl"]:
                continue
            x = (vb[0] + vb[1]) * 0.5
            y = (vb[2] + vb[3]) * 0.5
            if in_rect(x, y, PLAZA) or in_rect(x, y, PLATEAU):
                continue
            h = first_hit(x, y, vb[4] + 50.0, ACT[vai]["obj"])
            why = ""
            gap = None
            if h is None:
                why = "nothing below"
            else:
                gap = vb[4] - h[0]
                if h[3] == "water":
                    why = "in water"
                elif gap > 150.0:
                    why = "in the air"
            if not why:
                continue
            if why != "in water":
                z = tz(x, y, vb[5] + 200.0, ACT[vai]["obj"])
                if over_water(x, y, z):
                    why += ", over water"
            vsus.setdefault((vai, vci), []).append((vin, r0(x), r0(y), r0(vb[4]), why, None if gap is None else r0(gap),
                                                    h[1] if h else ""))
        for gi, ((vai, vci), lst) in enumerate(vsus.items()):
            A = ACT[vai]
            gid = "V%d" % gi
            groups.append({"id": gid, "kind": "plant", "label": A["label"], "path": A["path"], "cls": A["cls"],
                           "comp": COMP[vci][1], "instanced": COMP[vci][3], "n": len(lst), "n_total": A["n"],
                           "pieces": [list(v) for v in lst[:600]]})
            v = lst[0]
            suspects.append({"kind": "plant", "group": gid, "label": A["label"], "class": A["cls"],
                             "location": [v[1], v[2], v[3]], "below": v[6] or v[4], "below_kind": v[4],
                             "gap_cm": v[5], "count": len(lst)})
        log("plants: %d bases checked, %d plant groups listed" % (nv, len(vsus)))
    except Exception:
        notes.append("plant check failed: " + traceback.format_exc())

    # ------------------------------------------------------------------ 3. buried props and pieces standing in water
    t_phase = time.time()
    try:
        sunk = {}
        wet = {}
        nchk = 0
        for i in range(N):
            if PX[i] & F_EXCL or not CINFO[comp[i]]["grounded"]:
                continue
            b = PB[i]
            h = b[5] - b[4]
            md = max(b[1] - b[0], b[3] - b[2])
            fl = PX[i]
            want_sunk = h >= 40.0 and md < 3000.0 and not fl & F_FOUND
            want_wet = b[4] < WATER_Z + 300.0 and b[5] > WATER_Z - 800.0 and not fl & F_WETOK and (WATER_BIG or WATER_GRID)
            if not want_sunk and not want_wet:
                continue
            nchk += 1
            if nchk % 5000 == 0 and time.time() - t_phase > PHASE_BUDGET:
                notes.append("buried / in-water check stopped at piece %d of %d (time)" % (i, N))
                break
            x = (b[0] + b[1]) * 0.5
            y = (b[2] + b[3]) * 0.5
            z = tz(x, y, b[5] + 200.0, ACT[PA[i]]["obj"])
            if want_wet:
                w = over_water(x, y, z)
                if w:
                    wet.setdefault(PA[i], []).append((i, w, z))
                    continue
            if want_sunk and isinstance(z, float):
                bur = z - b[4]
                if bur > max(60.0, 0.4 * h):
                    sunk.setdefault(PA[i], []).append((i, bur, z))
        for gi, (ai, lst) in enumerate(sunk.items()):
            A = ACT[ai]
            gid = "S%d" % gi
            lst.sort(key=lambda v: -v[1])
            groups.append({"id": gid, "kind": "sunk", "label": A["label"], "path": A["path"], "cls": A["cls"],
                           "folder": A["folder"], "n": len(lst), "n_total": A["n"],
                           "pieces": [piece_ref(i) + [r0(bur), r0(z)] for i, bur, z in lst[:300]]})
            i, bur, z = lst[0]
            b = PB[i]
            suspects.append({"kind": "sunk", "group": gid, "label": A["label"], "class": A["cls"],
                             "location": [r0((b[0] + b[1]) * 0.5), r0((b[2] + b[3]) * 0.5), r0(b[4])],
                             "below": "terrain", "below_kind": "buried in terrain", "gap_cm": -r0(bur), "count": len(lst)})
        for gi, (ai, lst) in enumerate(wet.items()):
            A = ACT[ai]
            gid = "W%d" % gi
            groups.append({"id": gid, "kind": "in_water", "label": A["label"], "path": A["path"], "cls": A["cls"],
                           "folder": A["folder"], "n": len(lst), "n_total": A["n"], "cluster_n": CINFO[comp[lst[0][0]]]["n"],
                           "pieces": [piece_ref(i) + [w, r0(z) if isinstance(z, float) else z] for i, w, z in lst[:300]]})
            i, w, z = lst[0]
            b = PB[i]
            suspects.append({"kind": "in_water", "group": gid, "label": A["label"], "class": A["cls"],
                             "location": [r0((b[0] + b[1]) * 0.5), r0((b[2] + b[3]) * 0.5), r0(b[4])],
                             "below": w, "below_kind": "water",
                             "gap_cm": r0(b[4] - z) if isinstance(z, float) else None, "count": len(lst)})
        log("buried: %d actors, in water: %d actors (%d pieces checked)" % (len(sunk), len(wet), nchk))
    except Exception:
        notes.append("buried / in-water check failed: " + traceback.format_exc())

    # ------------------------------------------------------------------ 4. exact duplicates and overlapping props
    try:
        dup = {}
        dups = {}
        for i in range(N):
            if PX[i] & F_EXCL:
                continue
            b = PB[i]
            if max(b[1] - b[0], b[3] - b[2], b[5] - b[4]) < 50.0:
                continue
            key = (r0((b[0] + b[1]) / 20.0), r0((b[2] + b[3]) / 20.0), r0((b[4] + b[5]) / 20.0),
                   r0((b[1] - b[0]) / 10.0), r0((b[3] - b[2]) / 10.0), r0((b[5] - b[4]) / 10.0), COMP[PC[i]][2])
            o = dup.get(key)
            if o is None:
                dup[key] = i
            else:
                dups.setdefault((PA[o], PA[i]), []).append((o, i))
        for gi, ((a1, a2), lst) in enumerate(sorted(dups.items(), key=lambda kv: -len(kv[1]))[:1500]):
            gid = "D%d" % gi
            groups.append({"id": gid, "kind": "duplicate", "label": ACT[a2]["label"], "path": ACT[a2]["path"],
                           "same_as": ACT[a1]["label"], "same_as_path": ACT[a1]["path"], "n": len(lst),
                           "pieces": [piece_ref(i) + piece_ref(o)[:2] for o, i in lst[:200]]})
            b = PB[lst[0][1]]
            suspects.append({"kind": "duplicate", "group": gid, "label": ACT[a2]["label"], "class": ACT[a2]["cls"],
                             "location": [r0((b[0] + b[1]) * 0.5), r0((b[2] + b[3]) * 0.5), r0(b[4])],
                             "below": "same spot as " + ACT[a1]["label"], "below_kind": "duplicate", "gap_cm": 0,
                             "count": len(lst)})
        log("duplicates: %d actor pairs" % len(dups))
        # street props sharing more than half their volume
        t_phase = time.time()
        ov = {}
        for i in range(N):
            fl = PX[i]
            if not fl & F_PROP or fl & F_EXCL:
                continue
            b = PB[i]
            h = b[5] - b[4]
            md = max(b[1] - b[0], b[3] - b[2])
            if h < 60.0 or h > 600.0 or md < 100.0 or md > 1500.0:
                continue
            if i % 2000 == 0 and time.time() - t_phase > PHASE_BUDGET * 0.5:
                notes.append("prop overlap check stopped at piece %d (time)" % i)
                break
            vi = (b[1] - b[0]) * (b[3] - b[2]) * h
            for lv in (0, 1):
                g = STATIC[lv]
                cs = CS[lv]
                for cx in range(int(b[0] // cs), int(b[1] // cs) + 1):
                    for cy in range(int(b[2] // cs), int(b[3] // cs) + 1):
                        for j in g.get((cx, cy), ()):
                            if j <= i or not PX[j] & F_PROP or PX[j] & F_EXCL:
                                continue
                            if PA[j] == PA[i] and PC[j] != PC[i]:
                                continue        # parts of one thing
                            c = PB[j]
                            hj = c[5] - c[4]
                            if hj < 60.0 or hj > 600.0:
                                continue
                            ix = min(b[1], c[1]) - max(b[0], c[0])
                            iy = min(b[3], c[3]) - max(b[2], c[2])
                            iz = min(b[5], c[5]) - max(b[4], c[4])
                            if ix <= 0 or iy <= 0 or iz <= 0:
                                continue
                            vj = (c[1] - c[0]) * (c[3] - c[2]) * hj
                            if vj < 0.2 * vi or vi < 0.2 * vj:
                                continue        # a small part on a big thing
                            if ix * iy * iz < 0.5 * min(vi, vj):
                                continue
                            if (PF[i] is not None or PF[j] is not None) and not sat(i, j, -0.25 * min(md, c[1] - c[0])):
                                continue
                            ov.setdefault((PA[i], PA[j]), []).append((i, j))
        for gi, ((a1, a2), lst) in enumerate(sorted(ov.items(), key=lambda kv: -len(kv[1]))[:1500]):
            gid = "O%d" % gi
            groups.append({"id": gid, "kind": "overlap", "label": ACT[a1]["label"], "path": ACT[a1]["path"],
                           "with": ACT[a2]["label"], "with_path": ACT[a2]["path"], "n": len(lst),
                           "pieces": [piece_ref(i) + piece_ref(j) for i, j in lst[:200]]})
            b = PB[lst[0][0]]
            suspects.append({"kind": "overlap", "group": gid, "label": ACT[a1]["label"], "class": ACT[a1]["cls"],
                             "location": [r0((b[0] + b[1]) * 0.5), r0((b[2] + b[3]) * 0.5), r0(b[4])],
                             "below": "overlaps " + ACT[a2]["label"], "below_kind": "overlap", "gap_cm": 0,
                             "count": len(lst)})
        log("prop overlaps: %d actor pairs" % len(ov))
    except Exception:
        notes.append("duplicate / overlap check failed: " + traceback.format_exc())

    # ------------------------------------------------------------------ 5. stranded: grounded, no road within 80 m
    t_phase = time.time()
    try:
        fabric = set(r for r, inf in CINFO.items() if inf["road"] > 0 or inf["n"] >= 2000 or inf["excl"])
        cand = []
        for r, inf in CINFO.items():
            if not inf["grounded"] or r in fabric or inf["n"] > 3000:
                continue
            mem = CL[r]
            ok = False
            for i in mem:
                b = PB[i]
                if max(b[1] - b[0], b[3] - b[2]) >= 600.0 and not PX[i] & F_ROCK:
                    ok = True
                    break
            if ok:
                cand.append(r)
        cand.sort(key=area, reverse=True)
        nst = 0
        for r in cand:
            if time.time() - t_phase > PHASE_BUDGET:
                notes.append("stranded check stopped after %d of %d clusters (time)" % (nst, len(cand)))
                break
            inf = CINFO[r]
            bx = inf["box"]

            def is_fabric(j, _r=r):
                return comp[j] != _r and (bool(PX[j] & F_ROAD) or comp[j] in fabric)

            if near_pieces(bx, 8000.0, is_fabric, 1):
                continue
            far = near_pieces(bx, 30000.0, is_fabric, 1)
            mem = CL[r]
            zs = []
            for i in mem[:60]:
                b = PB[i]
                z = tz((b[0] + b[1]) * 0.5, (b[2] + b[3]) * 0.5, b[5] + 200.0, ACT[PA[i]]["obj"])
                if isinstance(z, float):
                    zs.append(z)
            by = actor_groups(mem)
            alist = []
            for ai, ps in by.items():
                A = ACT[ai]
                ent = {"label": A["label"], "cls": A["cls"], "path": A["path"], "folder": A["folder"], "loc": A["loc"],
                       "n_here": len(ps), "n_total": A["n"], "mesh": A["mesh"]}
                if len(ps) < A["n"] or len(ps) <= 20:
                    ent["pieces"] = [piece_ref(p) for p in ps[:120]]
                alist.append(ent)
            alist.sort(key=lambda e: -e["n_here"])
            gid = "R%d" % nst
            nst += 1
            grp = {"id": gid, "kind": "stranded", "n_pieces": len(mem), "n_actors": len(alist),
                   "box": [r0(v) for v in bx], "prefixes": pre_hist(mem),
                   "terrain_z": [r0(min(zs)), r0(max(zs))] if zs else None,
                   "nearest_road": ({"d": r0(far[0][0]), "label": ACT[PA[far[0][1]]]["label"],
                                     "box": [r0(v) for v in PB[far[0][1]]], "mat": comp_mat(PC[far[0][1]])}
                                    if far else None),
                   "actors": alist[:400]}
            groups.append(grp)
            suspects.append({"kind": "stranded", "group": gid, "label": alist[0]["label"], "class": alist[0]["cls"],
                             "location": [r0((bx[0] + bx[1]) * 0.5), r0((bx[2] + bx[3]) * 0.5), r0(bx[4])],
                             "below": "terrain, no road within 80 m" + ("" if far else " (none within 300 m)"),
                             "below_kind": "terrain", "gap_cm": 0, "count": len(mem)})
            if nst >= 1500:
                break
        log("stranded: %d clusters (of %d candidates)" % (nst, len(cand)))
    except Exception:
        notes.append("stranded check failed: " + traceback.format_exc())

    # ------------------------------------------------------------------ write
    summary = {"actors": len(actors), "mesh_actors": len(ACT), "pieces": N, "plants": len(VEG), "clusters": len(CL),
               "floating_clusters": len(floating), "traces": ntrace[0], "seconds": r0(time.time() - _t0),
               "counts": cnt, "by_kind": {}}
    for s in suspects:
        summary["by_kind"][s["kind"]] = summary["by_kind"].get(s["kind"], 0) + 1
    try:
        inv_actors = {}
        for i in range(N):
            ai = PA[i]
            e = inv_actors.get(ai)
            b = PB[i]
            if e is None:
                inv_actors[ai] = [list(b), set([comp[i]])]
            else:
                bb = e[0]
                if b[0] < bb[0]: bb[0] = b[0]
                if b[1] > bb[1]: bb[1] = b[1]
                if b[2] < bb[2]: bb[2] = b[2]
                if b[3] > bb[3]: bb[3] = b[3]
                if b[4] < bb[4]: bb[4] = b[4]
                if b[5] > bb[5]: bb[5] = b[5]
                if len(e[1]) < 4:
                    e[1].add(comp[i])
        inv = []
        for ai, A in enumerate(ACT):
            e = inv_actors.get(ai)
            inv.append({"label": A["label"], "cls": A["cls"], "folder": A["folder"], "loc": A["loc"], "n": A["n"],
                        "mesh": A["mesh"], "mat": A["mat"], "excl": A["excl"],
                        "box": [r0(v) for v in e[0]] if e else None,
                        "clusters": sorted(e[1]) if e else [],
                        "grounded": all(CINFO[c]["grounded"] for c in e[1]) if e else None})
        cl = [{"id": r, "n": inf["n"], "box": [r0(v) for v in inf["box"]], "grounded": inf["grounded"],
               "road": inf["road"], "excl": inf["excl"], "prefixes": pre_hist(CL[r], 6)}
              for r, inf in CINFO.items() if inf["n"] >= 20 or not inf["grounded"]]
        with open(INV, "w") as f:
            json.dump({"actors": inv, "clusters": cl}, f)
        log("inventory written: %d actors, %d clusters" % (len(inv), len(cl)))
    except Exception:
        notes.append("inventory failed: " + traceback.format_exc())
    with open(OUT, "w") as f:
        json.dump({"summary": summary, "notes": notes, "terrain": terrain_info, "water": water_info,
                   "loose_tilted_pieces_not_checked": loose, "suspects": suspects, "groups": groups}, f)
    log("DONE %s; notes: %s" % (summary, notes))


try:
    with open(LOG, "w") as _f:
        _f.write("")
    log("start")
    main()
except Exception:
    log("ERR " + traceback.format_exc())
    try:
        with open(OUT, "w") as _f:
            json.dump({"error": traceback.format_exc(), "suspects": [], "groups": []}, _f)
    except Exception:
        pass
