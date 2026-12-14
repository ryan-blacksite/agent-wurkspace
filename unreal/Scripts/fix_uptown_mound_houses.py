"""fix_uptown_mound_houses: finished houses round the grey boxes on the Uptown dirt mound (SWARM.md job 1133).

SWARM.md row 1133, word for word:
"Uptown (high). Where: the dirt mound in the grid at x -56000..-28000, y 22000..50000 (worst round
(-50000, 27000)). Wrong: about 25 plain grey-blue boxes and gable blocks with no material stand on the dirt
as a whitebox village (old `promx_house_*`, `promx_garage_*`, `promx_basement_*` pieces). Do: read each grey
piece's bounds by label and build a real house shell round it under your prefix, 10 cm bigger on every side
so the grey box is fully inside: stucco or stone walls, tiled roof, windows, door, a terrace with seating;
never touch the grey piece itself. Done: from (-56000, 24000, 500) looking yaw 25 no plain grey box is
visible, only finished houses. Add-only, own prefix (RULES.md): never delete, move, hide or edit another
job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`."

What it builds (label prefix fumhx_, folder City/Fix/Uptown/MoundHouses, own flat materials in that folder):
- Materials are loaded/created and the grey pieces read first (so a failed run leaves the last build
  standing), then it destroys only its own fumhx_* actors and builds again (safe to re-run).
- Reads every visible `promx_house_*` / `promx_garage_*` / `promx_basement_*` piece (each ISM instance or
  single mesh) whose centre stands in x -56000..-28000, y 22000..50000: its world bounds, its plan corners,
  its origin and yaw. Hidden pieces (already covered by coast_houses) are skipped and counted. Pieces at
  the same centre (a house and its walk-out basement) are clustered, so one shell wraps the whole stack.
- Round each cluster it builds a real house shell in the cluster's own yaw frame, sized from the grey
  pieces' projected corners: the wall's inner face stands 10 cm clear of the grey bounds on every side
  (20 cm wall beyond that), the walls rise at least 10 cm over the grey top, and the plinth runs at least
  10 cm under the grey bottom and 60 cm under the lowest ground sampled round the shell. The grey piece is
  inside the shell volume on every side and is never touched, moved, hidden or re-materialled.
- The shell: stone plinth ring, stucco walls (three warm tints, seeded per house) with stone corner
  pilasters, a floor band on tall houses and a dark eave fascia; framed windows on all four faces (some
  warm-lit), a front door with frame, handle, canopy and lamp, a back door; a pitched tiled gable roof
  (terracotta or dark slate, seeded) with eaves, ridge cap, stepped stucco gable ends with attic windows
  and a capped stone chimney; dark downpipes at the back corners.
- A terrace with seating in front (back side only if the front is blocked): paved podium standing on
  `clear.ground()` samples, low stone parapet with a step gap, two lounge chairs and a bench with
  cushions, a table, a checked umbrella, planted planters, stone steps down and a path slab.
- Every spot is checked with city_clear.Clearance before it is placed: shell and terrace pieces are tested
  piece by piece (must pieces abort their house/terrace instead of leaving a partial shell; detail pieces
  are dropped and counted). The grey pieces of the cluster itself are the one thing ignored by those tests
  (they sit inside the shell by design, as in cl_bay_grey_boxes.py); everything else in the level still
  blocks. Built clusters are claimed so later houses never land on them. Ground heights come from
  `clear.ground()` sampled round the shell and under the terrace, never from a guessed height.

Run in the live editor (PC session only, never saves):
    py "Scripts/fix_uptown_mound_houses.py"
Log: fix_uptown_mound_houses.txt next to this script.
"""
import collections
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
tools = unreal.AssetToolsHelpers.get_asset_tools()
MP = unreal.MaterialProperty

P = "fumhx_"
FOLDER = "City/Fix/Uptown/MoundHouses"
ASSETS = "/Game/City/Fix/Uptown/MoundHouses"
LOG = os.path.splitext(__file__)[0] + ".txt"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

AX0, AX1, AY0, AY1 = -56000.0, -28000.0, 22000.0, 50000.0     # the dirt mound (SWARM row 1133)
GREY_PREFIXES = ("promx_house_", "promx_garage_", "promx_basement_")

GAP = 10.0        # wall inner face stands this far clear of the grey bounds, every side (row 1133)
WALL_T = 20.0     # shell wall thickness, beyond the gap

# Own flat materials in this job's folder only: name, linear rgb, roughness, metallic, emissive.
MAT_SPEC = {
    "stucco_a": ("M_FUMHX_StuccoCream", (0.80, 0.73, 0.60), 0.88, 0.0, 0.0),
    "stucco_b": ("M_FUMHX_StuccoSand", (0.74, 0.67, 0.53), 0.90, 0.0, 0.0),
    "stucco_c": ("M_FUMHX_StuccoWarmGrey", (0.68, 0.65, 0.58), 0.90, 0.0, 0.0),
    "stone": ("M_FUMHX_Stone", (0.42, 0.39, 0.34), 0.92, 0.0, 0.0),
    "stone_dark": ("M_FUMHX_StoneDark", (0.24, 0.23, 0.21), 0.90, 0.0, 0.0),
    "tile_a": ("M_FUMHX_TileClay", (0.52, 0.19, 0.10), 0.82, 0.0, 0.0),     # terracotta roof tiles
    "tile_b": ("M_FUMHX_TileSlate", (0.23, 0.22, 0.24), 0.78, 0.0, 0.0),    # dark slate tiles
    "trim": ("M_FUMHX_TrimWhite", (0.88, 0.86, 0.81), 0.70, 0.0, 0.0),
    "dark": ("M_FUMHX_DarkMetal", (0.07, 0.07, 0.08), 0.45, 0.65, 0.0),
    "steel": ("M_FUMHX_Steel", (0.55, 0.56, 0.58), 0.35, 0.90, 0.0),
    "glass": ("M_FUMHX_GlassDark", (0.045, 0.085, 0.115), 0.08, 0.10, 0.0),
    "warm": ("M_FUMHX_GlassWarm", (1.00, 0.62, 0.30), 0.40, 0.0, 3.0),      # lit windows, lamps
    "door": ("M_FUMHX_DoorGreen", (0.035, 0.15, 0.12), 0.60, 0.0, 0.0),
    "pave": ("M_FUMHX_Pave", (0.60, 0.57, 0.50), 0.92, 0.0, 0.0),
    "cushion_cream": ("M_FUMHX_CushionCream", (0.82, 0.74, 0.58), 0.95, 0.0, 0.0),
    "cushion_teal": ("M_FUMHX_CushionTeal", (0.05, 0.33, 0.34), 0.95, 0.0, 0.0),
    "canvas_cream": ("M_FUMHX_CanvasCream", (0.85, 0.80, 0.68), 0.92, 0.0, 0.0),
    "canvas_teal": ("M_FUMHX_CanvasTeal", (0.06, 0.36, 0.37), 0.92, 0.0, 0.0),
    "shrub": ("M_FUMHX_Shrub", (0.12, 0.29, 0.11), 0.96, 0.0, 0.0),
    "soil": ("M_FUMHX_Soil", (0.15, 0.11, 0.08), 0.98, 0.0, 0.0),
}
MATS = {}
L = []


class FumError(Exception):
    pass


def log(msg):
    L.append(str(msg))
    print(str(msg))


# ------------------------------------------------------------------ materials (own, this job's folder)
def _mat(name):
    path = ASSETS + "/" + name
    m = unreal.load_asset(path)
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise FumError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001 - best effort, the ISM usage flag is a Map Check nicety
        log(f"note: {name}: ISM usage not set ({e})")
    return m


def flat_mat(name, rgb, rough=0.85, metal=0.0, emit=0.0):
    m = _mat(name)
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


def load_materials():
    for mesh in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(mesh) is None:
            raise FumError(f"engine shape missing: {mesh}")
    for key, (name, rgb, rough, metal, emit) in MAT_SPEC.items():
        MATS[key] = flat_mat(name, rgb, rough, metal, emit)
    log(f"materials: {len(MATS)} own materials in {ASSETS}")


# ------------------------------------------------------------------ instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent), material slot 0."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_editor_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for m in comp.get_materials():
        if m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (key, mesh, material) and turns each queue into one fumhx_ ISM actor."""

    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat, t, shadow=True):
        self.q.setdefault((key, sm, mat), ([], shadow))[0].append(t)

    def flush(self):
        per_key = collections.Counter(k for k, _, _ in self.q)
        n = 0
        for (key, sm, mat), (ts, shadow) in self.q.items():
            label = key if per_key[key] == 1 else f"{key}_{mat.get_name()}"
            ism_actor(label, sm, mat, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n


# ------------------------------------------------------------------ reading the grey pieces
def median(v):
    v = sorted(v)
    n = len(v)
    return v[n // 2] if n % 2 else 0.5 * (v[n // 2 - 1] + v[n // 2])


def boxes_close(a, b, tol=3.0):
    return all(abs(a[k] - b[k]) <= tol for k in range(6))


def actor_hidden(a):
    """True when the actor is hidden in game or in the editor (coast_houses hides the old houses it replaced)."""
    try:
        if a.is_hidden_ed():
            return True
    except Exception:  # noqa: BLE001
        pass
    for name in ("hidden", "is_temporarily_hidden_in_editor", "actor_hidden_in_game"):
        try:
            if bool(a.get_editor_property(name)):
                return True
        except Exception:  # noqa: BLE001 - property name differs by engine version
            pass
    return False


def in_area(x, y, pad=0.0):
    return AX0 - pad <= x <= AX1 + pad and AY0 - pad <= y <= AY1 + pad


def kind_of(label):
    if label.startswith("promx_house_"):
        return "house"
    if label.startswith("promx_garage_"):
        return "garage"
    return "basement"


def piece_records(a):
    """Every visible static-mesh piece of one grey actor: world AABB, plan corners, origin and yaw."""
    out = []
    lab = a.get_actor_label()
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if not c.is_visible():
            continue
        sm = c.static_mesh
        if sm is None:
            continue
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            bb = sm.get_bounding_box()
            lo, hi = bb.min, bb.max
            corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                pts = [t.transform_location(p) for p in corners]
                out.append({
                    "label": lab, "kind": kind_of(lab),
                    "bounds": (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts),
                               max(p.y for p in pts), min(p.z for p in pts), max(p.z for p in pts)),
                    "corners": [(p.x, p.y) for p in pts],
                    "ox": t.translation.x, "oy": t.translation.y, "yaw": t.rotation.rotator().yaw})
        else:
            o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
            b = (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)
            loc = a.get_actor_location()
            out.append({
                "label": lab, "kind": kind_of(lab), "bounds": b,
                "corners": [(b[0], b[2]), (b[0], b[3]), (b[1], b[2]), (b[1], b[3])],
                "ox": loc.x, "oy": loc.y, "yaw": a.get_actor_rotation().yaw})
    return out


def discover(acts):
    """All visible grey pieces in the mound rect, by label, with their bounds read from the level."""
    pieces = []
    stats = collections.Counter()
    for a in acts:
        lab = a.get_actor_label()
        if lab.startswith(P) or not lab.startswith(GREY_PREFIXES):
            continue
        stats["grey_actors"] += 1
        if actor_hidden(a):
            stats["hidden_actors"] += 1
            continue
        try:
            records = piece_records(a)
        except Exception as e:  # noqa: BLE001 - one bad actor never stops the scan
            stats["actor_errors"] += 1
            log(f"note: could not read grey actor {lab} ({e}); skipped")
            continue
        for r in records:
            stats["pieces_seen"] += 1
            b = r["bounds"]
            cx, cy = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
            w_, d_, h_ = b[1] - b[0], b[3] - b[2], b[5] - b[4]
            if not in_area(cx, cy):
                stats["outside_area"] += 1
                continue
            if not (120.0 <= w_ <= 3500.0 and 120.0 <= d_ <= 3500.0 and 80.0 <= h_ <= 1800.0):
                stats["size_skipped"] += 1
                log(f"skip {lab} at {cx:.0f},{cy:.0f}: bounds {w_:.0f} x {d_:.0f} x {h_:.0f} are not house-sized")
                continue
            r["cx"], r["cy"] = cx, cy
            pieces.append(r)
    kept = []
    for r in pieces:
        if any(boxes_close(r["bounds"], k["bounds"]) for k in kept):
            stats["duplicates"] += 1
            continue
        kept.append(r)
    kept.sort(key=lambda r: (r["cx"], r["cy"], r["label"]))
    for r in kept:
        b = r["bounds"]
        log(f"grey {r['kind']} {r['label']} at {r['cx']:.0f},{r['cy']:.0f}: bounds {b[1]-b[0]:.0f} x {b[3]-b[2]:.0f} "
            f"x {b[5]-b[4]:.0f} cm, z {b[4]:.0f}..{b[5]:.0f}, yaw {r['yaw']:.0f}")
    log(f"discovery: {stats['grey_actors']} grey actors, {stats['pieces_seen']} pieces seen, "
        f"{stats['hidden_actors']} hidden actors skipped, {stats['outside_area']} pieces outside the rect, "
        f"{stats['size_skipped']} not house-sized, {stats['duplicates']} duplicate bounds; "
        f"{len(kept)} grey pieces to wrap")
    return kept


def cluster_pieces(pieces):
    """Group co-centred pieces (a house and its basement stack) into one shell each."""
    clusters = []
    for r in pieces:
        target = None
        for cl in clusters:
            b = cl["bounds"]
            overlap = (min(r["bounds"][1], b[1]) > max(r["bounds"][0], b[0])
                       and min(r["bounds"][3], b[3]) > max(r["bounds"][2], b[2]))
            if not overlap:
                continue
            if any(math.hypot(r["cx"] - m["cx"], r["cy"] - m["cy"]) <= 220.0 for m in cl["members"]):
                target = cl
                break
        if target is None:
            clusters.append({"members": [r], "bounds": r["bounds"]})
        else:
            target["members"].append(r)
            tb, rb = target["bounds"], r["bounds"]
            target["bounds"] = (min(tb[0], rb[0]), max(tb[1], rb[1]), min(tb[2], rb[2]),
                                max(tb[3], rb[3]), min(tb[4], rb[4]), max(tb[5], rb[5]))
    prio = {"house": 0, "garage": 1, "basement": 2}
    for cl in clusters:
        dom = min(cl["members"], key=lambda m: (prio[m["kind"]],
                                                -((m["bounds"][1] - m["bounds"][0]) * (m["bounds"][3] - m["bounds"][2]))))
        cl["dom"] = dom
        cl["ox"], cl["oy"], cl["yaw"] = dom["ox"], dom["oy"], dom["yaw"]
        ca, sa = math.cos(math.radians(dom["yaw"])), math.sin(math.radians(dom["yaw"]))
        lx, ly = [], []
        for m in cl["members"]:
            for (x, y) in m["corners"]:
                dx, dy = x - cl["ox"], y - cl["oy"]
                lx.append(ca * dx + sa * dy)
                ly.append(-sa * dx + ca * dy)
        cl["glx0"], cl["glx1"], cl["gly0"], cl["gly1"] = min(lx), max(lx), min(ly), max(ly)
        cl["gz0"] = min(m["bounds"][4] for m in cl["members"])
        cl["gz1"] = max(m["bounds"][5] for m in cl["members"])
        b = cl["bounds"]
        cl["cx"], cl["cy"] = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
    clusters.sort(key=lambda c: (c["cy"], c["cx"]))
    return clusters


# ------------------------------------------------------------------ clearance (city_clear's own scan)
def blocked_except(clear, q, skip_bounds, margin=8.0):
    """None when box q (x0,x1,y0,y1,z0,z1) is clear per city_clear, else what blocks it. The grey pieces of
    this cluster (skip_bounds) do not count: they sit inside the shell by design. Uses Clearance's own scan."""
    for name, r in CC.PROTECTED.items():
        if q[0] < r[1] and r[0] < q[1] and q[2] < r[3] and r[2] < q[3]:
            return f"protected: {name}"
    if not clear.allow_water:
        for r in CC.WATER:
            if q[0] < r[1] and r[0] < q[1] and q[2] < r[3] and r[2] < q[3]:
                return "protected: bay water"
    for i in clear._hits(q, margin):  # noqa: SLF001 - Clearance's own spatial query, as in cl_bay_grey_boxes
        b, who = clear.boxes[i]
        if b is None:
            continue
        if any(boxes_close(b, s) for s in skip_bounds):
            continue
        return who
    return None


# ------------------------------------------------------------------ one house shell
def build_cluster(bt, clear, cl, stats):
    """A finished house shell round one cluster of grey pieces. Additions only: the grey pieces are untouched."""
    ox, oy, yaw = cl["ox"], cl["oy"], cl["yaw"]
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    here = f"{cl['cx']:.0f},{cl['cy']:.0f}"
    skip_bounds = [m["bounds"] for m in cl["members"]]
    rng = random.Random((int(round(cl["cx"])) * 73856093 ^ int(round(cl["cy"])) * 19349663) & 0x7FFFFFFF)

    def w(lx, ly):
        return ox + ca * lx - sa * ly, oy + sa * lx + ca * ly

    def aabb(lx0, lx1, ly0, ly1):
        pts = [w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))

    def ground_at(lx, ly):
        x, y = w(lx, ly)
        try:
            return clear.ground(x, y)
        except Exception:  # noqa: BLE001 - a failed trace only loses this sample
            return None

    # Shell outer rect: grey local bounds, 10 cm clear inside a 20 cm wall, every side; top/bottom likewise.
    X0, X1 = cl["glx0"] - GAP - WALL_T, cl["glx1"] + GAP + WALL_T
    Y0, Y1 = cl["gly0"] - GAP - WALL_T, cl["gly1"] + GAP + WALL_T
    XC, YC = (X0 + X1) / 2.0, (Y0 + Y1) / 2.0

    ring = [(X0 - 170.0, YC), (X1 + 170.0, YC), (XC, Y0 - 170.0), (XC, Y1 + 170.0),
            (X0 - 170.0, Y0 - 170.0), (X0 - 170.0, Y1 + 170.0), (X1 + 170.0, Y0 - 170.0), (X1 + 170.0, Y1 + 170.0)]
    zs = [z for z in (ground_at(a, b) for a, b in ring) if z is not None]
    if len(zs) < 5:
        stats["skip_no_ground"] += 1
        log(f"skip house at {here}: only {len(zs)} ground samples round the grey bounds (clear.ground)")
        return False
    floor_z = median(zs) + 25.0
    shell_bottom = min(min(zs) - 60.0, cl["gz0"] - GAP)
    eave_z = max(cl["gz1"] + GAP, floor_z + 300.0)
    stucco = MATS[rng.choice(("stucco_a", "stucco_a", "stucco_b", "stucco_b", "stucco_c"))]
    tile_mat = MATS["tile_a"] if rng.random() < 0.65 else MATS["tile_b"]

    # --- plan helpers (local boxes, checked piece by piece before anything is queued)
    def make_add(plan):
        def add(key, lx0, lx1, ly0, ly1, z0, z1, mat, shadow=True, must=True, what=""):
            lx0, lx1 = sorted((lx0, lx1))
            ly0, ly1 = sorted((ly0, ly1))
            z0, z1 = sorted((z0, z1))
            if lx1 - lx0 < 0.5 or ly1 - ly0 < 0.5 or z1 - z0 < 0.5:
                return
            plan.append({"key": key, "lx0": lx0, "lx1": lx1, "ly0": ly0, "ly1": ly1, "z0": z0, "z1": z1,
                         "mat": mat, "shadow": shadow, "must": must, "what": what or key, "ok": False})
        return add

    def evaluate(plan, group):
        for e in plan:
            ax0, ax1, ay0, ay1 = aabb(e["lx0"], e["lx1"], e["ly0"], e["ly1"])
            why = blocked_except(clear, (ax0, ax1, ay0, ay1, e["z0"], e["z1"]), skip_bounds)
            if why is None:
                e["ok"] = True
            elif e["must"]:
                log(f"skip {group} at {here}: {e['what']} is blocked by {why}")
                return False
            else:
                stats["dropped_detail"] += 1
        return True

    def queue(plan):
        for e in plan:
            if not e["ok"]:
                continue
            wx, wy = w((e["lx0"] + e["lx1"]) / 2.0, (e["ly0"] + e["ly1"]) / 2.0)
            bt.add(e["key"], CUBE, e["mat"],
                   xform(wx, wy, (e["z0"] + e["z1"]) / 2.0, yaw, (e["lx1"] - e["lx0"]) / 100.0,
                         (e["ly1"] - e["ly0"]) / 100.0, (e["z1"] - e["z0"]) / 100.0), e["shadow"])
            stats[e["key"]] += 1
            stats["pieces"] += 1

    def put_box(key, lx0, lx1, ly0, ly1, z0, z1, mat, shadow=True):
        """Queue one local box directly (already covered by a footprint clearance check)."""
        lx0, lx1 = sorted((lx0, lx1))
        ly0, ly1 = sorted((ly0, ly1))
        wx, wy = w((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        bt.add(key, CUBE, mat, xform(wx, wy, (z0 + z1) / 2.0, yaw, (lx1 - lx0) / 100.0,
                                     (ly1 - ly0) / 100.0, (z1 - z0) / 100.0), shadow)
        stats[key] += 1
        stats["pieces"] += 1

    # --- the shell plan
    plan = []
    add = make_add(plan)
    PX0, PX1, PY0, PY1, PTH = X0 - 6.0, X1 + 6.0, Y0 - 6.0, Y1 + 6.0, WALL_T + 6.0
    # stone plinth ring, from under the grey bottom and the ground up to the floor
    add("plinth", PX0, PX1, PY0, PY0 + PTH, shell_bottom, floor_z + 15.0, MATS["stone"], True, True, "plinth front")
    add("plinth", PX0, PX1, PY1 - PTH, PY1, shell_bottom, floor_z + 15.0, MATS["stone"], True, True, "plinth back")
    add("plinth", PX0, PX0 + PTH, PY0 + PTH, PY1 - PTH, shell_bottom, floor_z + 15.0, MATS["stone"], True, True, "plinth left")
    add("plinth", PX1 - PTH, PX1, PY0 + PTH, PY1 - PTH, shell_bottom, floor_z + 15.0, MATS["stone"], True, True, "plinth right")
    # stucco walls (front/back full width, sides butt between them)
    wz0, wz1 = floor_z + 10.0, eave_z
    add("wall", X0, X1, Y0, Y0 + WALL_T, wz0, wz1, stucco, True, True, "front wall")
    add("wall", X0, X1, Y1 - WALL_T, Y1, wz0, wz1, stucco, True, True, "back wall")
    add("wall", X0, X0 + WALL_T, Y0 + WALL_T, Y1 - WALL_T, wz0, wz1, stucco, True, True, "left wall")
    add("wall", X1 - WALL_T, X1, Y0 + WALL_T, Y1 - WALL_T, wz0, wz1, stucco, True, True, "right wall")
    # stone corner pilasters, proud of the stucco
    for left in (True, False):
        cx0, cx1 = (X0 - 6.0, X0 + 28.0) if left else (X1 - 28.0, X1 + 6.0)
        for front in (True, False):
            cy0, cy1 = (Y0 - 6.0, Y0 + 4.0) if front else (Y1 - 4.0, Y1 + 6.0)
            add("pilaster", cx0, cx1, cy0, cy1, floor_z + 15.0, eave_z - 24.0, MATS["stone"], True, False, "corner pilaster")
    for front in (True, False):
        cy0, cy1 = (Y0 + 4.0, Y0 + 28.0) if front else (Y1 - 28.0, Y1 - 4.0)   # butt into the corner strips above
        for left in (True, False):
            cx0, cx1 = (X0 - 6.0, X0 + 4.0) if left else (X1 - 4.0, X1 + 6.0)
            add("pilaster", cx0, cx1, cy0, cy1, floor_z + 15.0, eave_z - 24.0, MATS["stone"], True, False, "corner pilaster")
    # floor band on tall shells
    if eave_z - floor_z >= 430.0:
        bz0, bz1 = floor_z + 210.0, floor_z + 228.0
        add("band", X0 - 4.0, X1 + 4.0, Y0 - 4.0, Y0 + WALL_T, bz0, bz1, MATS["stone"], True, False, "floor band front")
        add("band", X0 - 4.0, X1 + 4.0, Y1 - WALL_T, Y1 + 4.0, bz0, bz1, MATS["stone"], True, False, "floor band back")
        add("band", X0 - 4.0, X0 + WALL_T, Y0 + WALL_T, Y1 - WALL_T, bz0, bz1, MATS["stone"], True, False, "floor band left")
        add("band", X1 - WALL_T, X1 + 4.0, Y0 + WALL_T, Y1 - WALL_T, bz0, bz1, MATS["stone"], True, False, "floor band right")
    # dark eave fascia
    add("fascia", X0 - 6.0, X1 + 6.0, Y0 - 6.0, Y0 + WALL_T, eave_z - 24.0, eave_z, MATS["dark"], True, False, "fascia front")
    add("fascia", X0 - 6.0, X1 + 6.0, Y1 - WALL_T, Y1 + 6.0, eave_z - 24.0, eave_z, MATS["dark"], True, False, "fascia back")
    add("fascia", X0 - 6.0, X0 + WALL_T, Y0 + WALL_T, Y1 - WALL_T, eave_z - 24.0, eave_z, MATS["dark"], True, False, "fascia left")
    add("fascia", X1 - WALL_T, X1 + 6.0, Y0 + WALL_T, Y1 - WALL_T, eave_z - 24.0, eave_z, MATS["dark"], True, False, "fascia right")

    def fbox(key, face, a0, a1, n0, n1, z0, z1, mat, shadow=True):
        """Box on a wall face: a along the face, n outward from the wall's outer plane (0 at the plane)."""
        n0, n1 = sorted((n0, n1))
        if face == "-y":
            add(key, a0, a1, Y0 - n1, Y0 - n0, z0, z1, mat, shadow, False, key)
        elif face == "+y":
            add(key, a0, a1, Y1 + n0, Y1 + n1, z0, z1, mat, shadow, False, key)
        elif face == "-x":
            add(key, X0 - n1, X0 - n0, a0, a1, z0, z1, mat, shadow, False, key)
        else:
            add(key, X1 + n0, X1 + n1, a0, a1, z0, z1, mat, shadow, False, key)

    # --- front door (front is the source meshes' -y face), back door, canopy and lamps
    door_h = min(215.0, eave_z - floor_z - 70.0)
    door_c = XC + rng.choice((-0.22, 0.0, 0.22)) * (X1 - X0)
    door_c = min(max(door_c, X0 + 120.0), X1 - 120.0)
    back_c = X0 + (X1 - X0) * rng.choice((0.30, 0.70))
    if door_h >= 170.0:
        dz0, dz1 = floor_z + 15.0, floor_z + 15.0 + door_h
        fbox("door", "-y", door_c - 50.0, door_c + 50.0, -2.0, 4.0, dz0, dz1, MATS["door"])
        fbox("door_frame", "-y", door_c - 58.0, door_c - 50.0, -1.0, 6.0, dz0, dz1, MATS["trim"])
        fbox("door_frame", "-y", door_c + 50.0, door_c + 58.0, -1.0, 6.0, dz0, dz1, MATS["trim"])
        fbox("door_frame", "-y", door_c - 58.0, door_c + 58.0, -1.0, 6.0, dz1, dz1 + 8.0, MATS["trim"])
        fbox("door_handle", "-y", door_c + 32.0, door_c + 44.0, 4.0, 9.0, floor_z + 112.0, floor_z + 116.0, MATS["steel"])
        if dz1 + 44.0 < eave_z:
            fbox("canopy", "-y", door_c - 115.0, door_c + 115.0, -2.0, 88.0, dz1 + 18.0, dz1 + 36.0, MATS["trim"])
            fbox("lamp", "-y", door_c - 14.0, door_c + 14.0, 40.0, 56.0, dz1 + 14.0, dz1 + 18.0, MATS["warm"], False)
        if floor_z + 215.0 < eave_z:
            fbox("lamp", "-y", door_c + 72.0, door_c + 84.0, 0.0, 7.0, floor_z + 185.0, floor_z + 215.0, MATS["warm"], False)
        stats["doors"] += 1
    # back door, plain
    if door_h >= 170.0:
        dz0, dz1 = floor_z + 15.0, floor_z + 15.0 + door_h
        fbox("door", "+y", back_c - 46.0, back_c + 46.0, -2.0, 4.0, dz0, dz1, MATS["door"])
        fbox("door_frame", "+y", back_c - 54.0, back_c + 54.0, -1.0, 5.0, dz1, dz1 + 8.0, MATS["dark"])

    # --- windows on every face, two rows on tall shells
    def window(face, c, half, z0, z1):
        gm = MATS["warm"] if rng.random() < 0.28 else MATS["glass"]
        fbox("win_glass", face, c - half, c + half, -2.0, 3.0, z0, z1, gm, False)
        fbox("win_frame", face, c - half - 6.0, c + half + 6.0, -1.0, 6.0, z1, z1 + 6.0, MATS["dark"])
        fbox("win_frame", face, c - half - 6.0, c + half + 6.0, -1.0, 6.0, z0 - 6.0, z0, MATS["dark"])
        fbox("win_frame", face, c - half - 6.0, c - half, -1.0, 6.0, z0, z1, MATS["dark"])
        fbox("win_frame", face, c + half, c + half + 6.0, -1.0, 6.0, z0, z1, MATS["dark"])
        if half >= 48.0:
            fbox("win_frame", face, c - 2.5, c + 2.5, -1.0, 5.0, z0, z1, MATS["dark"])
        fbox("win_sill", face, c - half - 10.0, c + half + 10.0, -1.0, 8.0, z0 - 14.0, z0 - 6.0, MATS["stone"])
        stats["windows"] += 1

    def window_row(face, a0, a1, z0, z1, avoid=None):
        span = a1 - a0
        if span < 140.0:
            return
        n = max(1, int(round(span / 270.0)))
        half = max(34.0, min(56.0, span / n / 2.0 - 26.0))
        for k in range(n):
            c = a0 + span * (k + 0.5) / n
            if avoid is not None and abs(c - avoid) < 150.0 + half:
                continue
            window(face, c, half, z0, z1)

    rows = [(floor_z + 102.0, floor_z + 192.0)]
    if eave_z - (floor_z + 282.0) > 85.0:
        rows.append((floor_z + 282.0, min(floor_z + 372.0, eave_z - 58.0)))
    for ri, (rz0, rz1) in enumerate(rows):
        if rz1 - rz0 < 60.0:
            continue
        window_row("-y", X0 + 110.0, X1 - 110.0, rz0, rz1, avoid=door_c if ri == 0 else None)
        window_row("+y", X0 + 110.0, X1 - 110.0, rz0, rz1, avoid=back_c if ri == 0 else None)
        window_row("-x", Y0 + 110.0, Y1 - 110.0, rz0, rz1)
        window_row("+x", Y0 + 110.0, Y1 - 110.0, rz0, rz1)

    # --- gable roof constants and stepped gable ends (stucco triangles over both end walls)
    half_span = (Y1 - Y0) / 2.0 + 50.0
    RH = max(150.0, min(260.0, rng.uniform(0.36, 0.46) * (2.0 * half_span)))
    ridge_z = eave_z + RH
    bands = 8
    for left in (True, False):
        ex0, ex1 = (X0, X0 + 20.0) if left else (X1 - 20.0, X1)
        for k in range(bands):
            frac = (k + 0.5) / bands
            half_b = max(10.0, (Y1 - Y0) / 2.0 * (1.0 - frac) - 4.0)
            add("gable", ex0, ex1, YC - half_b, YC + half_b, eave_z + k * RH / bands,
                eave_z + (k + 1) * RH / bands, stucco, True, True, "gable end")
        az0 = eave_z + RH * 0.32
        if left:
            add("attic_win", X0 - 4.0, X0 + 2.0, YC - 28.0, YC + 28.0, az0, az0 + 65.0, MATS["glass"], False, False, "attic window")
            add("attic_sill", X0 - 6.0, X0 + 2.0, YC - 36.0, YC + 36.0, az0 - 8.0, az0, MATS["stone"], True, False, "attic sill")
        else:
            add("attic_win", X1 - 2.0, X1 + 4.0, YC - 28.0, YC + 28.0, az0, az0 + 65.0, MATS["glass"], False, False, "attic window")
            add("attic_sill", X1 - 2.0, X1 + 6.0, YC - 36.0, YC + 36.0, az0 - 8.0, az0, MATS["stone"], True, False, "attic sill")

    if not evaluate(plan, "house shell"):
        stats["skip_blocked"] += 1
        return False

    # --- roof footprint clearance (both slabs, ridge and chimney stand in this volume), then queue
    rax0, rax1, ray0, ray1 = aabb(X0 - 50.0, X1 + 50.0, Y0 - 50.0, Y1 + 50.0)
    why = blocked_except(clear, (rax0, rax1, ray0, ray1, eave_z - 30.0, ridge_z + 30.0), skip_bounds, 15.0)
    if why is not None:
        stats["skip_blocked"] += 1
        log(f"skip house at {here}: tiled roof is blocked by {why}")
        return False
    queue(plan)

    thick = 14.0
    L0 = math.hypot(half_span, RH)
    extra = 6.0                       # slab ends just past the ridge, under the ridge cap (no crossed tips)
    slope_len = L0 + extra
    ang = math.degrees(math.atan2(RH, half_span))
    for sgn in (-1.0, 1.0):
        dir_y, dir_z = -sgn * half_span / L0, RH / L0
        eave_y = YC + sgn * half_span
        end_y = eave_y + dir_y * slope_len
        end_z = eave_z + dir_z * slope_len
        mid_y, mid_z = (eave_y + end_y) / 2.0, (eave_z + end_z) / 2.0
        ny, nz = sgn * RH / L0, half_span / L0     # outward slope normal
        wx, wy = w(XC, mid_y + ny * thick / 2.0)
        bt.add("roof_slab", CUBE, tile_mat,
               # UE positive roll drops the local +y end (r2_sports fix note): the +y slab falls to its eave
               # at +y, the -y slab rises toward the ridge along +y, so roll follows the slab's own side.
               xform(wx, wy, mid_z + nz * thick / 2.0, yaw, (X1 - X0 + 100.0) / 100.0, slope_len / 100.0,
                     thick / 100.0, roll=sgn * ang), True)
        stats["roof_slab"] += 1
        stats["pieces"] += 1
    put_box("ridge_cap", X0 - 50.0, X1 + 50.0, YC - 22.0, YC + 22.0, ridge_z, ridge_z + 20.0, MATS["stone_dark"])

    # chimney on the ridge, capped; dropped (detail) if something stands over it
    ch_lx = XC + rng.uniform(-0.25, 0.25) * (X1 - X0)
    ch = (ch_lx - 26.0, ch_lx + 26.0, YC - 26.0, YC + 26.0)
    cax0, cax1, cay0, cay1 = aabb(ch[0], ch[1], ch[2], ch[3])
    if blocked_except(clear, (cax0, cax1, cay0, cay1, ridge_z - 50.0, ridge_z + 135.0), skip_bounds) is None:
        put_box("chimney", ch[0], ch[1], ch[2], ch[3], ridge_z - 50.0, ridge_z + 115.0, MATS["stone"])
        put_box("chimney_cap", ch[0] - 10.0, ch[1] + 10.0, ch[2] - 10.0, ch[3] + 10.0,
                ridge_z + 115.0, ridge_z + 131.0, MATS["stone_dark"])
    else:
        stats["dropped_detail"] += 1

    # downpipes at the back corners
    for lx_c in (X0 + 16.0, X1 - 16.0):
        wx, wy = w(lx_c, Y1 + 11.0)
        if blocked_except(clear, (wx - 10.0, wx + 10.0, wy - 10.0, wy + 10.0, floor_z, eave_z), skip_bounds) is None:
            bt.add("downpipe", CYL, MATS["dark"],
                   xform(wx, wy, (floor_z + eave_z) / 2.0, yaw, 0.10, 0.10, (eave_z - floor_z) / 100.0), True)
            stats["downpipe"] += 1
            stats["pieces"] += 1
        else:
            stats["dropped_detail"] += 1

    # --- terrace with seating (front first, then the back side)
    def try_terrace(sgn):
        tplan = []
        tadd = make_add(tplan)
        terr_w = min(X1 - X0 - 80.0, 540.0)
        if terr_w < 260.0:
            return None
        centre = door_c if sgn < 0 else XC
        centre = min(max(centre, X0 + 40.0 + terr_w / 2.0), X1 - 40.0 - terr_w / 2.0)
        tx0, tx1 = centre - terr_w / 2.0, centre + terr_w / 2.0
        ty_wall = (Y0 - 6.0) if sgn < 0 else (Y1 + 6.0)
        ty_out = ty_wall + sgn * 300.0
        ty0, ty1 = sorted((ty_wall, ty_out))
        tax0, tax1, tay0, tay1 = aabb(tx0, tx1, ty0, ty1)
        if tax0 < AX0 - 600.0 or tax1 > AX1 + 600.0 or tay0 < AY0 - 600.0 or tay1 > AY1 + 600.0:
            log(f"terrace at {here}: footprint leaves the mound rect, not built on this side")
            return None
        tzs = []
        for a in (tx0 + 40.0, centre, tx1 - 40.0):
            for off in (70.0, 150.0, 250.0):
                z = ground_at(a, ty_wall + sgn * off)
                if z is not None:
                    tzs.append(z)
        if len(tzs) < 5:
            log(f"terrace at {here}: only {len(tzs)} ground samples under it (clear.ground)")
            return None
        tt = floor_z - 6.0
        if median(tzs) > tt:
            tt = min(median(tzs) + 4.0, floor_z + 35.0)
        tbase = min(tzs) - 50.0
        if tt - tbase < 18.0:
            return None
        scx = door_c if sgn < 0 else centre     # steps centre (the door on the front side)

        def tbox(key, lx0, lx1, ly0, ly1, z0, z1, mat, shadow=True, must=False, what=""):
            tadd(key, lx0, lx1, ly0, ly1, z0, z1, mat, shadow, must, what or key)

        tbox("terrace", tx0, tx1, ty0, ty1, tbase, tt, MATS["pave"], True, True, "terrace deck")
        # low parapet: outer edge in two runs round the step gap, plus both sides back to the wall
        oy_a, oy_b = sorted((ty_out, ty_out - sgn * 16.0))
        for a0, a1 in ((tx0, scx - 88.0), (scx + 88.0, tx1)):
            if a1 - a0 > 20.0:
                tbox("terrace_parapet", a0, a1, oy_a, oy_b, tt, tt + 40.0, MATS["stone"], True, True, "terrace parapet")
        spy0, spy1 = sorted((ty_wall, ty_out - sgn * 16.0))   # butt into the outer parapet's inner face
        tbox("terrace_parapet", tx0, tx0 + 16.0, spy0, spy1, tt, tt + 40.0, MATS["stone"], True, True, "terrace parapet")
        tbox("terrace_parapet", tx1 - 16.0, tx1, spy0, spy1, tt, tt + 40.0, MATS["stone"], True, True, "terrace parapet")
        # planters inside the outer corners, soil and (queued later) shrubs on top
        for pa in (tx0 + 36.0, tx1 - 102.0):
            py0, py1 = sorted((ty_out - sgn * 24.0, ty_out - sgn * 86.0))
            tbox("planter", pa, pa + 66.0, py0, py1, tt, tt + 44.0, MATS["stone_dark"], True, False, "planter")
            tbox("soil", pa + 6.0, pa + 60.0, min(py0, py1) + 6.0, max(py0, py1) - 6.0, tt + 44.0, tt + 48.0,
                 MATS["soil"], False, False, "planter soil")
        # seating: two lounge chairs facing out, a bench against the house wall
        tcy = ty_wall + sgn * 140.0
        for ci, cx_lx in enumerate((centre - 135.0, centre + 135.0)):
            if not (tx0 + 45.0 <= cx_lx <= tx1 - 45.0):
                continue
            cushion = MATS["cushion_cream"] if ci == 0 else MATS["cushion_teal"]
            tbox("chair_seat", cx_lx - 29.0, cx_lx + 29.0, tcy - 26.0, tcy + 26.0, tt + 40.0, tt + 52.0, cushion, True, False, "chair seat")
            by0, by1 = sorted((tcy - sgn * 26.0, tcy - sgn * 16.0))
            tbox("chair_back", cx_lx - 29.0, cx_lx + 29.0, by0, by1, tt + 52.0, tt + 96.0, cushion, True, False, "chair back")
            for dx in (-22.0, 22.0):
                for dy in (-18.0, 18.0):
                    tbox("chair_leg", cx_lx + dx - 4.0, cx_lx + dx + 4.0, tcy + dy - 4.0, tcy + dy + 4.0,
                         tt, tt + 40.0, MATS["dark"], True, False, "chair leg")
        bench_y = ty_wall + sgn * 52.0
        tbox("bench_seat", centre - 120.0, centre + 120.0, bench_y - 25.0, bench_y + 25.0, tt + 40.0, tt + 52.0,
             MATS["cushion_cream"], True, False, "bench seat")
        bby0, bby1 = sorted((bench_y - sgn * 25.0, bench_y - sgn * 15.0))
        tbox("bench_back", centre - 120.0, centre + 120.0, bby0, bby1, tt + 52.0, tt + 92.0, MATS["cushion_cream"], True, False, "bench back")
        for bx in (centre - 105.0, centre + 105.0):
            tbox("bench_leg", bx - 5.0, bx + 5.0, bench_y - 18.0, bench_y + 18.0, tt, tt + 40.0, MATS["dark"], True, False, "bench leg")
        # steps down and a path out, on the ground sampled in front of the terrace
        fzs = [z for z in (ground_at(a, ty_out + sgn * b) for a in (scx - 70.0, scx, scx + 70.0) for b in (110.0, 220.0))
               if z is not None]
        nsteps = 0
        fg = median(fzs) if len(fzs) >= 3 else None
        if fg is not None and tt - fg > 42.0:
            nsteps = max(1, min(4, int((tt - fg) // 20.0)))
            riser = (tt - fg) / (nsteps + 1.0)
            for i in range(1, nsteps + 1):
                top_i = tt - i * riser
                sy0, sy1 = sorted((ty_out + sgn * (i - 1) * 55.0, ty_out + sgn * i * 55.0))
                tbox("terrace_step", scx - 88.0, scx + 88.0, sy0, sy1, min(fg - 45.0, top_i - 28.0), top_i,
                     MATS["stone"], True, False, "terrace step")
        if fg is not None:
            py_a = ty_out + sgn * (nsteps * 55.0 + 10.0)
            py_b = py_a + sgn * 260.0
            pzs = [z for z in (ground_at(scx, py_a + sgn * f) for f in (30.0, 150.0, 250.0)) if z is not None]
            if len(pzs) >= 2:
                ptop = median(pzs) + 4.0
                tbox("terrace_path", scx - 80.0, scx + 80.0, min(py_a, py_b), max(py_a, py_b), ptop - 24.0, ptop,
                     MATS["pave"], False, False, "terrace path")

        if not evaluate(tplan, "terrace"):
            return None
        queue(tplan)

        # table, umbrella and planter shrubs stand on the built deck (deck footprint was checked above)
        tab_x, tab_y = w(centre, tcy)
        bt.add("table_top", CYL, MATS["dark"], xform(tab_x, tab_y, tt + 64.0, yaw, 0.88, 0.88, 0.07), True)
        bt.add("table_leg", CYL, MATS["dark"], xform(tab_x, tab_y, tt + 32.0, yaw, 0.09, 0.09, 0.58), True)
        bt.add("table_base", CYL, MATS["dark"], xform(tab_x, tab_y, tt + 3.0, yaw, 0.42, 0.42, 0.06), True)
        stats["table"] += 3
        stats["pieces"] += 3
        if blocked_except(clear, (tab_x - 155.0, tab_x + 155.0, tab_y - 155.0, tab_y + 155.0, tt, tt + 300.0),
                          skip_bounds) is None:
            bt.add("umbrella_pole", CYL, MATS["dark"], xform(tab_x, tab_y, tt + 150.0, yaw, 0.06, 0.06, 1.80), True)
            bt.add("umbrella", CONE, MATS["canvas_teal"] if rng.random() < 0.5 else MATS["canvas_cream"],
                   xform(tab_x, tab_y, tt + 244.0, yaw, 3.0, 3.0, 0.85), True)
            stats["umbrella"] += 2
            stats["pieces"] += 2
        else:
            stats["dropped_detail"] += 1
        for pa in (tx0 + 69.0, tx1 - 69.0):
            py_c = ty_out - sgn * 55.0
            for off, sc_, zz in ((-22.0, 0.78, tt + 80.0), (20.0, 0.62, tt + 96.0)):
                sx_, sy_ = w(pa + off, py_c)
                bt.add("shrub", SPHERE, MATS["shrub"], xform(sx_, sy_, zz, yaw + off, sc_, sc_, sc_ * 0.72), True)
                stats["shrub"] += 1
                stats["pieces"] += 1
        return (tx0, tx1, ty0, ty1)

    terr = try_terrace(-1.0)
    terr_side = "-y front"
    if terr is None:
        terr = try_terrace(1.0)
        terr_side = "+y back"
    claim_lx0, claim_lx1, claim_ly0, claim_ly1 = X0 - 60.0, X1 + 60.0, Y0 - 60.0, Y1 + 60.0
    if terr is not None:
        stats["terraces"] += 1
        claim_lx0, claim_lx1 = min(claim_lx0, terr[0]), max(claim_lx1, terr[1])
        claim_ly0, claim_ly1 = min(claim_ly0, terr[2]), max(claim_ly1, terr[3])
    else:
        stats["terraces_skipped"] += 1
    cax0, cax1, cay0, cay1 = aabb(claim_lx0, claim_lx1, claim_ly0, claim_ly1)
    clear.claim(cax0, cax1, cay0, cay1, shell_bottom, ridge_z + 150.0)

    stats["houses"] += 1
    members = ", ".join(f"{m['kind']} {m['label']}" for m in cl["members"])
    log(f"house round {members} at {here}: shell {X1-X0:.0f} x {Y1-Y0:.0f} cm round grey bounds "
        f"{cl['glx1']-cl['glx0']:.0f} x {cl['gly1']-cl['gly0']:.0f} cm (10 cm clear inside the walls), "
        f"floor z {floor_z:.0f}, eave z {eave_z:.0f}, ridge z {ridge_z:.0f}, terrace {terr_side if terr else 'none'}")
    return True


# ------------------------------------------------------------------ run
def run():
    load_materials()
    acts = list(ea.get_all_level_actors())
    # Read the grey pieces before destroying anything: pieces hold plain numbers only, so a failed read
    # leaves the last build standing (discover already ignores this job's own fumhx_* actors).
    pieces = discover(acts)
    mine = [a for a in acts if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    log(f"destroyed {len(mine)} earlier {P}* actors (the only actors this script destroys)")

    clusters = cluster_pieces(pieces)
    log(f"clusters: {len(clusters)} shells to build round {len(pieces)} grey pieces "
        f"({sum(1 for c in clusters for m in c['members'] if m['kind'] == 'house')} houses, "
        f"{sum(1 for c in clusters for m in c['members'] if m['kind'] == 'garage')} garages, "
        f"{sum(1 for c in clusters for m in c['members'] if m['kind'] == 'basement')} basements)")
    if not clusters:
        log("nothing to wrap: no visible promx_house_*/promx_garage_*/promx_basement_* piece stands in "
            "x -56000..-28000, y 22000..50000 (they may already be hidden, gone, or outside the rect)")
        return

    clear = CC.Clearance(own_prefix=P, log=log)
    bt = Batch()
    stats = collections.defaultdict(int)
    for cl in clusters:
        build_cluster(bt, clear, cl, stats)
    k, n = bt.flush()
    log(f"built {n} instanced pieces in {k} {P}* ISM actors, folder {FOLDER}")
    summary = ("houses", "doors", "windows", "terraces", "terraces_skipped", "pieces",
               "skip_no_ground", "skip_blocked", "dropped_detail")
    log("summary: " + ", ".join(f"{k_}={stats[k_]}" for k_ in summary))
    log("pieces: " + ", ".join(f"{k_}={stats[k_]}" for k_ in sorted(stats)
                               if stats[k_] and k_ not in summary and not k_.startswith("skip_")))


try:
    run()
except Exception as e:  # noqa: BLE001
    L.append(f"FAILED: {e}")
    L.append(traceback.format_exc())
    unreal.log_error("fumhx " + " | ".join(L))
else:
    unreal.log("fumhx " + " | ".join(L))
try:
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
except OSError as e:  # noqa: BLE001
    unreal.log_error(f"fumhx could not write {LOG}: {e}")
