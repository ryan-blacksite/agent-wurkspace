"""use_existing_water: every pool, wave pool, lagoon, lazy river, hot tub and swim beach in the city
becomes swimmable (SWARM.md job 1195, label prefix uswx_).

Ryan (Dec 17): "Nothing in this town can be for looks only."

SWARM.md row 1195, word for word:
"Make every pool, wave pool, lagoon, lazy river, hot tub and swim beach in the city swimmable: new
WurkSwim volumes (and WurkCurrent on rivers, WurkWaves on wave pools) under this prefix, fitted to each
water body's bounds. Add-only: new actors, nothing else touched."

What it builds and where (label prefix uswx_, folder City/Attractions/Use/Water):
- It reads the level (never opens or saves it) and finds every water surface a visitor could swim in:
  static meshes whose material is a water material (M_PLZ_Water, M_Bay_Water, pool water ...) or whose
  label ends in _water (pool_water, lagoon_water, river_water, tub_water, beach_water ...). Fountain
  bowls, jets, waterfalls, flumes, waterline bands and the huge open bay/ocean sheets are left out.
- Nearby pieces at one level are grouped into one water body each (a pool, a lagoon, a lazy river
  loop, a hot tub, a wave pool, a swim beach), the way par_cabana_islands.py merges lagoon rectangles.
- For each body one hidden, no-collision box actor uswx_swim_<n> tagged WurkSwim (and WurkWaves on
  wave pools), fitted to the body's bounds from the water surface down to the basin floor (traced
  under the surface with city_clear's ground(); 3 m when there is nothing solid under it).
- On rivers and lazy rivers the centreline is sampled every 4 m: uswx_cur_<n>_<iiii> actors tagged
  WurkCurrent and i:<n> at the water surface, so the current carries swimmers round the loop.
- Add-only: at the start it destroys only its own uswx_ actors (re-run safe) and otherwise touches
  nothing: no other actor is moved, hidden, edited or deleted, no material is edited, nothing is
  saved, and there are no shell calls.

Run in the live editor (PC session only, after the city jobs):
    py "Scripts/use_existing_water.py"
Log: use_existing_water.txt next to this script.
Model: SubQ Savant 1.4
"""
import math
import os
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

P = "uswx_"
FOLDER = "City/Attractions/Use/Water"
CUBE = "/Engine/BasicShapes/Cube"

# The office and the tower are somebody else's: their actors are never read as water bodies.
BANNED_ROOTS = ("Tower", "Lobby", "Reception", "Floors89", "FurnitureHQ", "Furniture", "Branding",
                "Interact", "Maps", "Minimap", "Floor1", "Floor9")

# Words that make a label a water body worth keeping (a plain water sheet has none of them).
KEEP_WORDS = {"pool", "pools", "lagoon", "lagoons", "lazy", "river", "wave", "waves", "swim", "beach",
              "tub", "spa", "jacuzzi", "plunge", "pond", "lake", "stream", "canal", "creek"}

# A piece whose label says one of these is not open water: fountain parts, jets, falls, edges and
# lines, or poolside furniture. HARD_DRY also applies when the material is water (a fountain bowl
# can be water-material); DRY_WORDS applies when only the label suggested water.
HARD_DRY = {"fountain", "fnt", "fount", "bucket", "shower", "vent", "bubbler", "jet", "jets", "spray",
            "flume", "falls", "waterfall", "waterfalls", "waterline", "top", "bowl", "light", "lights",
            "led", "lens", "glow", "waterdark", "underwater", "map", "waterfront", "station"}
DRY_WORDS = HARD_DRY | {
    "line", "band", "bed", "sides", "dark", "z", "dist", "trough", "pump", "pipe", "foam", "steam",
    "splash", "mist", "wake", "ripple", "shimmer", "reflect", "reflection", "wall", "walls", "floor",
    "coping", "cope", "rim", "border", "apron", "deck", "ladder", "rail", "rails", "step", "steps",
    "tile", "tileband", "plinth", "found", "foundation", "sign", "name", "post", "posts", "fence",
    "gate", "cabana", "lounger", "planter", "glass", "inner", "edge", "edges", "joint", "cliff",
    "rock", "rocks", "bollard", "bench", "seat", "counter", "stool", "shelf", "cue", "ball", "felt",
    "leg", "legs", "cover", "grate", "skimmer", "bulb", "lantern", "wicker", "wood", "timber",
    "porcelain", "mosaic", "grout", "seal", "lifeguard", "shade", "umbrella", "drain", "spout",
}

CELL = 2000.0             # spatial hash cell for grouping, cm
MAX_PIECE_SPAN = 20000.0   # one water piece wider than 200 m both ways is open sea, not a pool
MAX_GROUP_SPAN = 40000.0   # a water body wider than 400 m is the bay or the ocean, not a swim body
GENERIC_MAX_SPAN = 10000.0  # an unnamed water sheet over 100 m is open water
BAY_MAX_SPAN = 3000.0      # ... and over 30 m inside the bay's water rectangles is the bay itself
MIN_SIDE = 100.0          # smallest water body side, cm (a hot tub is 2-3 m)
MIN_AREA = 20000.0        # smallest water body area, cm2 (2 m2)
MERGE_GAP = 40.0          # pieces this close (cm) at one level belong to the same body
MERGE_ZTOL = 100.0        # ... and their surfaces this close in height
MAX_DEPTH = 600.0         # deepest swim volume under the surface, cm (a trace below that is not a floor)
DEFAULT_DEPTH = 300.0     # when there is no solid floor under the water
CUR_STEP = 400.0          # WurkCurrent point spacing on a river, cm
MARKER_REACH = {"wave": 1200.0, "lazy": 1500.0, "river": 1500.0, "hot_tub": 800.0}
MARKER_CELL = 5000.0

L = []
COUNT = {}


def log(msg):
    L.append(str(msg))
    try:
        unreal.log("uswx: " + str(msg))
    except Exception:  # noqa: BLE001
        pass


def write_log():
    path = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


# ------------------------------------------------------------------ names
_SPLIT = re.compile(r"[^a-z0-9]+")


def tokens(*names):
    out = set()
    for n in names:
        if n:
            out.update(t for t in _SPLIT.split(str(n).lower()) if t)
    return out


def folder_of(a):
    try:
        return str(a.get_folder_path())
    except Exception:  # noqa: BLE001
        return ""


# ------------------------------------------------------------------ reading the level
class Piece:
    __slots__ = ("box", "label", "mat")

    def __init__(self, box, label, mat):
        self.box = box          # (x0, x1, y0, y1, z0, z1)
        self.label = label
        self.mat = mat          # MaterialInterface or None


def comp_boxes(c, sm):
    """World boxes of one static mesh component: one per instance for instanced meshes, as
    city_clear scans them, else the component bounds."""
    try:
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            bb = sm.get_bounding_box()
            lo, hi = bb.min, bb.max
            corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y)
                       for z in (lo.z, hi.z)]
            n = c.get_instance_count()
            step = 1 if n <= 800 else int(math.ceil(n / 800.0))
            for i in range(0, n, step):
                try:
                    t = c.get_instance_transform(i, True)
                    pts = [t.transform_location(p) for p in corners]
                except Exception:  # noqa: BLE001
                    continue
                yield (min(p.x for p in pts), max(p.x for p in pts),
                       min(p.y for p in pts), max(p.y for p in pts),
                       min(p.z for p in pts), max(p.z for p in pts))
        else:
            o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
            yield (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)
    except Exception:  # noqa: BLE001
        return


def piece_ok(label, mat_name, box):
    """True when this box is open water a swimmer could be in."""
    span = max(box[1] - box[0], box[3] - box[2])
    side = min(box[1] - box[0], box[3] - box[2])
    if span > MAX_PIECE_SPAN or side < 20.0:
        return False
    tk = tokens(label)
    mw = bool(mat_name) and "water" in mat_name.lower() and "watercolor" not in mat_name.lower()
    lw = any(t.endswith("water") for t in tk)
    if not (mw or lw):
        return False
    if tk & (HARD_DRY if mw else DRY_WORDS):
        return False
    if not (tk & KEEP_WORDS) and span > 5000.0:
        return False
    return True


def marker_kind(tk):
    """What a label or a sign says is near the water: a wave machine, a river, a hot tub."""
    if "lazy" in tk:
        return "lazy"
    if "river" in tk and (tk & {"water", "floor", "edge", "coping", "current", "channel", "loop",
                               "steps", "wall", "walls"}):
        return "river"
    if "wave" in tk or "waves" in tk:
        return "wave"
    if ("hot" in tk and "tub" in tk) or "jacuzzi" in tk:
        return "hot_tub"
    return None


def actor_texts(a):
    """The words on an actor's TextRender components (a totem's pool name, a wave plate)."""
    out = []
    try:
        comps = a.get_components_by_class(unreal.TextRenderComponent)
    except Exception:  # noqa: BLE001
        return out
    for c in comps:
        try:
            t = c.get_editor_property("text")
            if t:
                out.append(str(t))
        except Exception:  # noqa: BLE001
            pass
    return out


def scan_level(eas):
    """Every open-water piece and every nearby-water marker in the level, read-only."""
    pieces, markers = [], []
    skipped_folder = 0
    for a in eas.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(P):
            continue
        if folder_of(a).split("/", 1)[0] in BANNED_ROOTS:
            skipped_folder += 1
            continue
        try:
            loc = a.get_actor_location()
        except Exception:  # noqa: BLE001
            loc = None
        if loc is not None:
            kind = marker_kind(tokens(label, *actor_texts(a)))
            if kind:
                markers.append((kind, loc.x, loc.y, loc.z))
        try:
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
        except Exception:  # noqa: BLE001
            comps = ()
        for c in comps:
            try:
                if not c.is_visible():
                    continue
            except Exception:  # noqa: BLE001
                pass
            sm = c.static_mesh
            if sm is None:
                continue
            mat, mat_name = None, ""
            try:
                mat = c.get_material(0)
                mat_name = mat.get_name() if mat else ""
            except Exception:  # noqa: BLE001
                mat, mat_name = None, ""
            for box in comp_boxes(c, sm):
                if box is None or not piece_ok(label, mat_name, box):
                    continue
                pieces.append(Piece(box, label, mat))
    return pieces, markers, skipped_folder


# ------------------------------------------------------------------ grouping
def pieces_join(a, b, gap=MERGE_GAP, ztol=MERGE_ZTOL):
    return (a[0] - gap <= b[1] and b[0] - gap <= a[1]
            and a[2] - gap <= b[3] and b[2] - gap <= a[3]
            and abs(a[5] - b[5]) <= ztol)


def group_pieces(pieces):
    n = len(pieces)
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i, j):
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[rj] = ri

    grid = {}
    for i, pc in enumerate(pieces):
        b = pc.box
        for cx in range(int(math.floor(b[0] / CELL)), int(math.floor(b[1] / CELL)) + 1):
            for cy in range(int(math.floor(b[2] / CELL)), int(math.floor(b[3] / CELL)) + 1):
                grid.setdefault((cx, cy), []).append(i)
    for i, pc in enumerate(pieces):
        b = pc.box
        g = MERGE_GAP
        near = set()
        for cx in range(int(math.floor((b[0] - g) / CELL)), int(math.floor((b[1] + g) / CELL)) + 1):
            for cy in range(int(math.floor((b[2] - g) / CELL)), int(math.floor((b[3] + g) / CELL)) + 1):
                near.update(grid.get((cx, cy), ()))
        for j in near:
            if j > i and pieces_join(b, pieces[j].box):
                union(i, j)
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    return list(groups.values())


# ------------------------------------------------------------------ classifying a body
def token_type(tk):
    if "wave" in tk or "waves" in tk:
        return "wave_pool"
    if "lazy" in tk:
        return "lazy_river"
    if "river" in tk:
        return "river"
    if "jacuzzi" in tk or "tub" in tk or "spa" in tk:
        return "hot_tub"
    if "beach" in tk:
        return "swim_beach"
    if "lagoon" in tk:
        return "lagoon"
    if "pool" in tk or "pools" in tk or "plunge" in tk:
        return "pool"
    return "water"


def rect_dist(b, x, y):
    dx = max(b[0] - x, 0.0, x - b[1])
    dy = max(b[2] - y, 0.0, y - b[3])
    return math.hypot(dx, dy)


def marker_grid(markers):
    grid = {}
    for mk in markers:
        _, x, y, _ = mk
        grid.setdefault((int(math.floor(x / MARKER_CELL)), int(math.floor(y / MARKER_CELL))),
                        []).append(mk)
    return grid


def nearby_markers(grid, b, reach):
    out = set()
    for cx in range(int(math.floor((b[0] - reach) / MARKER_CELL)),
                    int(math.floor((b[1] + reach) / MARKER_CELL)) + 1):
        for cy in range(int(math.floor((b[2] - reach) / MARKER_CELL)),
                        int(math.floor((b[3] + reach) / MARKER_CELL)) + 1):
            out.update(grid.get((cx, cy), ()))
    return out


def classify(tk, bounds, surface, markers):
    base = token_type(tk)
    best = None
    for kind, x, y, z in markers:
        if abs(z - surface) > 1500.0:
            continue
        d = rect_dist(bounds, x, y)
        if d <= MARKER_REACH.get(kind, 1200.0) and (best is None or d < best[0] - 1.0):
            best = (d, kind)
    if best is not None:
        kind = best[1]
        span = max(bounds[1] - bounds[0], bounds[3] - bounds[2])
        if kind == "wave" and span >= 1500.0:
            return "wave_pool"
        if kind in ("lazy", "river") and base == "water":
            return "lazy_river" if kind == "lazy" else "river"
        if kind == "hot_tub" and base == "water":
            return "hot_tub"
    return base


def group_info(idxs, pieces, mgrid):
    x0 = min(pieces[i].box[0] for i in idxs)
    x1 = max(pieces[i].box[1] for i in idxs)
    y0 = min(pieces[i].box[2] for i in idxs)
    y1 = max(pieces[i].box[3] for i in idxs)
    z1 = max(pieces[i].box[5] for i in idxs)
    labels = [pieces[i].label for i in idxs]
    tk = tokens(*labels)
    bounds = (x0, x1, y0, y1)
    typ = classify(tk, bounds, z1, nearby_markers(mgrid, bounds, max(MARKER_REACH.values())))
    mat = None
    for i in idxs:
        if pieces[i].mat is not None:
            mat = pieces[i].mat
            break
    return {"idxs": idxs, "x0": x0, "x1": x1, "y0": y0, "y1": y1, "z1": z1, "type": typ,
            "tokens": tk, "labels": labels, "mat": mat}


def skip_reason(g):
    xd, yd = g["x1"] - g["x0"], g["y1"] - g["y0"]
    if min(xd, yd) < MIN_SIDE:
        return "smaller than %.0f cm across" % MIN_SIDE
    if xd * yd < MIN_AREA:
        return "under %.0f m2" % (MIN_AREA / 10000.0)
    if max(xd, yd) > MAX_GROUP_SPAN:
        return "over %.0f m across (open water)" % (MAX_GROUP_SPAN / 100.0)
    if g["type"] == "water" and not (g["tokens"] & KEEP_WORDS):
        span = max(xd, yd)
        if span > GENERIC_MAX_SPAN:
            return "unnamed water sheet over %.0f m" % (GENERIC_MAX_SPAN / 100.0)
        if span > BAY_MAX_SPAN and any(
                g["x0"] < r[1] and r[0] < g["x1"] and g["y0"] < r[3] and r[2] < g["y1"]
                for r in CC.WATER):
            return "open bay water"
    for rect in CC.PROTECTED.values():
        if g["x0"] < rect[1] and rect[0] < g["x1"] and g["y0"] < rect[3] and rect[2] < g["y1"]:
            return "protected: tower and plaza"
    return None


# ------------------------------------------------------------------ building
def set_tags(a, tags):
    names = [unreal.Name(t) for t in tags]
    try:
        a.set_editor_property("tags", names)
        return
    except Exception:  # noqa: BLE001
        pass
    try:
        a.tags = names
        return
    except Exception:  # noqa: BLE001
        pass
    for n in names:
        try:
            a.add_tag(n)
        except Exception:  # noqa: BLE001
            pass


def find_floor(clear, g, pieces):
    """Top of the basin floor under the water, traced down from just below the surface."""
    surface = g["z1"]
    hits = []
    order = sorted(g["idxs"], key=lambda i: -((pieces[i].box[1] - pieces[i].box[0])
                                             * (pieces[i].box[3] - pieces[i].box[2])))
    for i in order[:8]:
        b = pieces[i].box
        cx, cy = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
        try:
            z = clear.ground(cx, cy, surface - 40.0)
        except Exception:  # noqa: BLE001
            z = None
        if z is not None and surface - MAX_DEPTH - 20.0 <= z <= surface - 60.0:
            hits.append(z)
    if not hits:
        return surface - DEFAULT_DEPTH
    return max(min(hits), surface - MAX_DEPTH)


def spawn_volume(eas, cube, g, floor, idx):
    surface = g["z1"]
    z0 = min(floor, surface - 60.0)
    z1 = surface - 1.0
    h = max(z1 - z0, 60.0)
    w = max(g["x1"] - g["x0"], 50.0)
    d = max(g["y1"] - g["y0"], 50.0)
    cx, cy = (g["x0"] + g["x1"]) / 2.0, (g["y0"] + g["y1"]) / 2.0
    a = eas.spawn_actor_from_object(cube, unreal.Vector(cx, cy, z0 + h / 2.0),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    label = "%sswim_%03d" % (P, idx)
    a.set_actor_label(label)
    a.set_actor_scale3d(unreal.Vector(w / 100.0, d / 100.0, h / 100.0))
    try:
        a.set_folder_path(FOLDER)
    except Exception as e:  # noqa: BLE001
        log("  folder not set on %s: %s" % (label, e))
    comp = a.static_mesh_component
    if g["mat"] is not None:
        try:
            comp.set_material(0, g["mat"])
        except Exception:  # noqa: BLE001
            pass
    for what, fn in (("no collision",
                      lambda: comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)),
                     ("no shadow", lambda: comp.set_editor_property("cast_shadow", False)),
                     ("hidden in game", lambda: a.set_actor_hidden_in_game(True)),
                     ("actor collision off", lambda: a.set_actor_enable_collision(False))):
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            log("  %s not set on %s: %s" % (what, label, e))
    tags = ["WurkSwim", "type:" + g["type"], "depth:%d" % round(h)]
    if g["type"] == "wave_pool":
        tags.append("WurkWaves")
    set_tags(a, tags)
    return (w, d, h), tags


def order_loop(pts):
    left = list(range(len(pts)))
    start = min(left, key=lambda i: (pts[i][0], pts[i][1]))
    order = [start]
    left.remove(start)
    while left:
        ax, ay = pts[order[-1]]
        nxt = min(left, key=lambda i: (pts[i][0] - ax) ** 2 + (pts[i][1] - ay) ** 2)
        order.append(nxt)
        left.remove(nxt)
    return [pts[i] for i in order]


def resample_loop(pts, step):
    if len(pts) < 2:
        return pts
    seq = list(pts) + [pts[0]]
    segs = []
    total = 0.0
    for a, b in zip(seq, seq[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        if d > 1e-6:
            segs.append((a, b, d))
            total += d
    if not segs or total < step:
        return [pts[0]]
    n = max(1, int(total / step))
    out = []
    for k in range(n):
        target = k * total / n
        acc = 0.0
        for a, b, d in segs:
            if acc + d >= target:
                f = (target - acc) / d
                out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
                break
            acc += d
    return out


def spawn_current(eas, g, pieces, idx, surface):
    pts = [((pieces[i].box[0] + pieces[i].box[1]) / 2.0,
            (pieces[i].box[2] + pieces[i].box[3]) / 2.0) for i in g["idxs"]]
    if len(pts) >= 3:
        path = order_loop(pts)
    else:
        ins = min(500.0, 0.25 * min(g["x1"] - g["x0"], g["y1"] - g["y0"]))
        x0, x1, y0, y1 = g["x0"] + ins, g["x1"] - ins, g["y0"] + ins, g["y1"] - ins
        path = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    n = 0
    for k, (x, y) in enumerate(resample_loop(path, CUR_STEP)):
        try:
            a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, surface - 30.0),
                                           unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
        except Exception as e:  # noqa: BLE001
            log("  current point %d not spawned on %scur_%03d: %s" % (k, P, idx, e))
            break
        a.set_actor_label("%scur_%03d_%04d" % (P, idx, k))
        try:
            a.set_folder_path(FOLDER + "/Current")
        except Exception:  # noqa: BLE001
            pass
        set_tags(a, ["WurkCurrent", "i:%d" % k])
        n += 1
    return n


# ------------------------------------------------------------------ run
def run():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    prior = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        try:
            eas.destroy_actor(a)
        except Exception as e:  # noqa: BLE001
            log("could not destroy %s: %s" % (a.get_actor_label(), e))
    log("removed %d old %s* actors (no other actor touched)" % (len(prior), P))

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    pieces, markers, skipped_folder = scan_level(eas)
    log("water pieces: %d; water markers: %d; actors left alone in the office/tower folders: %d"
        % (len(pieces), len(markers), skipped_folder))
    if not pieces:
        log("no water surfaces found: nothing to make swimmable (the city water jobs not run yet?)")
        return

    mgrid = marker_grid(markers)
    groups = []
    for idxs in group_pieces(pieces):
        g = group_info(idxs, pieces, mgrid)
        why = skip_reason(g)
        if why:
            COUNT["skip " + why] = COUNT.get("skip " + why, 0) + 1
            continue
        groups.append(g)
    groups.sort(key=lambda g: (round(g["x0"]), round(g["y0"]), round(g["z1"])))
    log("water bodies to make swimmable: %d (from %d groups)" % (len(groups), len(groups) + sum(COUNT.values())))

    cube = unreal.load_asset(CUBE)
    vols = curs = 0
    types = {}
    for n, g in enumerate(groups, 1):
        floor = find_floor(clear, g, pieces)
        size, tags = spawn_volume(eas, cube, g, floor, n)
        vols += 1
        types[g["type"]] = types.get(g["type"], 0) + 1
        log("swim %03d %-10s at (%.0f, %.0f) surface %.0f: %.0f x %.0f cm, %.0f cm deep, %d piece(s) [%s]"
            % (n, g["type"], (g["x0"] + g["x1"]) / 2.0, (g["y0"] + g["y1"]) / 2.0, g["z1"],
               size[0], size[1], size[2], len(g["idxs"]), ",".join(tags)))
        if g["type"] in ("lazy_river", "river") and (
                g["type"] == "lazy_river" or min(g["x1"] - g["x0"], g["y1"] - g["y0"]) <= 2500.0):
            curs += spawn_current(eas, g, pieces, n, g["z1"])

    log("made %d WurkSwim volumes (%s) and %d WurkCurrent points"
        % (vols, ", ".join("%s %d" % kv for kv in sorted(types.items())), curs))
    if COUNT:
        log("skipped: " + ", ".join("%s x%d" % (k, v) for k, v in sorted(COUNT.items())))
    log("done: %d actors under %s (add-only; nothing else touched, nothing saved)" % (vols + curs, P))


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-2000:]))
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
