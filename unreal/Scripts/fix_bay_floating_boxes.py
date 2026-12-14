"""fix_bay_floating_boxes: the ship-channel cubes become overwater villas on piles (SWARM.md job 1136).

Ryan's request, word for word (SWARM.md row 1136):
"read each cube's bounds by label and turn it into an overwater villa under your prefix: a shell 10 cm bigger
than the cube with walls, roof, windows and a deck, on timber piles down into the water, joined by a boardwalk
to the east bank with a small dock bar; never touch the cube itself."

Where: the ship channel at x 27500..35500, y 36000..41000, and the east bank beside it near (24000, 43000).
Wrong: about ten plain grey cubes hang in the air 10 to 20 m above the water (old far-coast house boxes, label
`bay_coast_coast_house_*`, left behind when the channel was dug).

What this script builds (label prefix fbfbx_, folder City/Fix/Bay/FloatingBoxes):
- Finds every visible `bay_coast_coast_house_*` box hanging over the water in the channel box and reads its
  bounds (centre, size, yaw) by label. The cube itself is never moved, hidden, re-materialled or deleted.
- Round each cube, a villa shell 10 cm bigger than the cube: a floor slab under it (5 cm clear), four walls
  (2 cm clear inside, 10 cm proud outside), a roof slab with a 40 cm overhang and a dark fascia, proud windows
  with frames, sills and warm or dark glass on every face, and a door opening onto a deck.
- A timber deck on the chain side of each villa with railings, a ladder down toward the water, and timber
  piles from the villa floor down past the water line into the bed (probed per pile; WZ-800 when nothing traces).
- A piled boardwalk chaining the villa decks together and running to a bank platform near (24000, 43000),
  with a small dock bar on the platform (counter, stools, shade roof, warm lamps).
- Every piece is checked against city_clear.Clearance (allow_water=True: this job exists to build over the
  water) before anything is placed, ignoring only the wrapped cubes' own boxes; a blocked piece is skipped
  and logged. The bank platform stands on clear.ground(). New flat materials live in this job's own folder
  (/Game/City/Fix/Bay/FloatingBoxes), rebuilt on every run, never saved by the script. Safe to re-run: only
  its own fbfbx_* actors are destroyed at the start.

Done looks like: from (22000, 35000, 1500) looking yaw 15 no bare grey cube is visible and every villa
stands on piles.

Run in the live editor (PC session only, never saves):
    py "Scripts/fix_bay_floating_boxes.py"
Log: fix_bay_floating_boxes.txt next to this script.
"""
import collections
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

P = "fbfbx_"
FOLDER = "City/Fix/Bay/FloatingBoxes"
ASSETS = "/Game/City/Fix/Bay/FloatingBoxes"
LOG = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"

WZ = -3750.0                 # bay water surface (RULES.md heights)
AREA = (27500.0, 35500.0, 36000.0, 41000.0)   # the ship channel box
BANK = (24000.0, 43000.0)    # the east-bank anchor from the job row
BED_DEFAULT = WZ - 800.0     # pile footing when no bed traces under a pile
GAP = 2.0                    # shell pieces stay this far off the cube: never touching it
SHELL_OUT = 10.0             # the shell reads 10 cm bigger than the cube
WALL_T = 8.0                 # wall thickness (inner face GAP off the cube, outer SHELL_OUT proud)

CUBE_LABEL = "bay_coast_coast_house_"

# name: (asset name, rgb, roughness, metallic, emissive, existing fallback to reuse when creation fails)
MAT_SPECS = {
    "wall": ("M_Fbfbx_Wall", (0.87, 0.85, 0.81), 0.80, 0.0, 0.0, "/Game/City/Plazas/M_PLZ_White"),
    "trim": ("M_Fbfbx_Trim", (0.12, 0.13, 0.14), 0.50, 0.70, 0.0, "/Game/City/Plazas/M_PLZ_DarkMetal"),
    "timber": ("M_Fbfbx_Timber", (0.32, 0.21, 0.12), 0.90, 0.0, 0.0, "/Game/City/Plazas/M_PLZ_StoneDark"),
    "deck": ("M_Fbfbx_Deck", (0.45, 0.33, 0.20), 0.85, 0.0, 0.0, "/Game/Bay/MI_Bay_PaveLight"),
    "roof": ("M_Fbfbx_Roof", (0.36, 0.37, 0.39), 0.70, 0.10, 0.0, "/Game/City/Rooftops/M_Roof_Grey"),
    "glass": ("M_Fbfbx_Glass", (0.10, 0.17, 0.24), 0.08, 0.50, 0.0, "/Game/Bay/MI_Bay_DarkGlass"),
    "warm": ("M_Fbfbx_Warm", (1.0, 0.82, 0.55), 0.40, 0.0, 3.0, "/Game/City/Shops/M_SHOP_Glow"),
}

L = []

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(msg):
    L.append(str(msg))
    print("[fbfbx] " + str(msg))


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent), material slot 0."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for m in comp.get_materials():
        if m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(m.get_base_material(),
                                                                 unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (key, mesh, material) and turns each queue into one ISM actor."""

    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat, t, shadow=True):
        self.q.setdefault((key, sm if isinstance(sm, str) else sm.get_name(),
                           mat.get_name() if mat is not None else ""), (sm, mat, [], shadow))[2].append(t)

    def flush(self):
        n = 0
        per_key = collections.Counter(k for k, _, _ in self.q)
        for (key, _, _), (sm, mat, ts, shadow) in self.q.items():
            ism_actor(key if per_key[key] == 1 else f"{key}_{len(ts)}", sm, mat, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n


# ------------------------------------------------------------------ materials (own folder, rebuilt every run, never saved)
def flat_material(name, rgb, rough, metal, emit=0.0):
    mel = unreal.MaterialEditingLibrary
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, ASSETS, unreal.Material,
                                                                    unreal.MaterialFactoryNew())
    else:
        mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    for row, (value, prop) in enumerate(((rough, unreal.MaterialProperty.MP_ROUGHNESS),
                                        (metal, unreal.MaterialProperty.MP_METALLIC))):
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200 + 100 * row)
        e.set_editor_property("r", float(value))
        mel.connect_material_property(e, "", prop)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 450)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    try:
        m.set_editor_property("two_sided", True)
    except Exception:  # noqa: BLE001
        log(f"{name}: could not set two_sided")
    mel.recompile_material(m)
    return m          # never saved here (RULES.md): whoever reviews the run saves


def make_materials():
    mats = {}
    for key, (name, rgb, rough, metal, emit, fallback) in MAT_SPECS.items():
        try:
            mats[key] = flat_material(name, rgb, rough, metal, emit)
            log(f"material {ASSETS}/{name}: colour {rgb}")
        except Exception:  # noqa: BLE001
            log(f"could not make {name}, reusing {fallback}:\n" + traceback.format_exc())
            mats[key] = unreal.load_asset(fallback)
        if mats[key] is None:
            raise RuntimeError(f"no material for {key}: neither {ASSETS}/{name} nor {fallback}")
    return mats


# ------------------------------------------------------------------ reading the cubes
def actor_hidden(a):
    try:
        if a.is_hidden_ed():
            return True
    except Exception:  # noqa: BLE001
        pass
    for name in ("hidden", "is_temporarily_hidden_in_editor", "actor_hidden_in_game"):
        try:
            if bool(a.get_editor_property(name)):
                return True
        except Exception:  # noqa: BLE001
            pass
    return False


def inst_bounds(sm, t):
    bb = sm.get_bounding_box()
    lo, hi = bb.min, bb.max
    pts = [t.transform_location(unreal.Vector(x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y)
           for z in (lo.z, hi.z)]
    return (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts),
            min(p.z for p in pts), max(p.z for p in pts))


def instance_records(a):
    out = []
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if not c.is_visible():
            continue
        sm = c.static_mesh
        if sm is None:
            continue
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                out.append({"comp": c, "idx": i, "t": t, "bounds": inst_bounds(sm, t),
                            "yaw": t.rotation.rotator().yaw})
        else:
            o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
            out.append({"comp": c, "idx": None, "t": None,
                        "bounds": (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z),
                        "yaw": a.get_actor_rotation().yaw})
    return out


def in_area(x, y):
    return AREA[0] <= x <= AREA[1] and AREA[2] <= y <= AREA[3]


def collect_cubes(acts):
    """Every visible bay_coast_coast_house_* box hanging in the air over the channel box."""
    out = []
    for a in acts:
        lab = a.get_actor_label()
        if not lab.startswith(CUBE_LABEL) or actor_hidden(a):
            continue
        for r in instance_records(a):
            b = r["bounds"]
            cx, cy = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
            if not in_area(cx, cy):
                continue
            w, d, h = b[1] - b[0], b[3] - b[2], b[5] - b[4]
            if not (150.0 <= w <= 2500.0 and 150.0 <= d <= 2500.0 and 100.0 <= h <= 1500.0):
                continue
            if b[4] <= WZ + 150.0:      # not hanging in the air: leave it alone
                continue
            out.append({"label": lab, "cx": cx, "cy": cy, "yaw": r["yaw"] or 0.0, "bounds": b})
    out.sort(key=lambda c: (c["cx"], c["cy"]))
    kept = []
    for c in out:
        if all((c["cx"] - k["cx"]) ** 2 + (c["cy"] - k["cy"]) ** 2 >= 100.0 ** 2 for k in kept):
            kept.append(c)
    return kept


# ------------------------------------------------------------------ probes and clearance
def sea_base(world, water, x, y, z_from):
    """Bed under a pile: first solid hit below the cube (water planes ignored); BED_DEFAULT over deep water."""
    h = _trace(world, (x, y, z_from), (x, y, -12000.0), water)
    if h is None:
        return BED_DEFAULT
    return h[0] - 120.0


def _trace(world, p0, p1, ignore=()):
    r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(*p0), unreal.Vector(*p1),
                                               unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, list(ignore),
                                               unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z, (t[9] if len(t) > 9 else None)


def boxes_close(a, b, tol=3.0):
    return all(abs(a[k] - b[k]) <= tol for k in range(6))


def blocked_except(clear, taken, q, skip_boxes, margin=30.0, what=""):
    """None when the box q is clear, else what is in the way. The wrapped cubes never block (the shell
    sits round them by design); the tower plaza still protects; water never blocks (allow_water job)."""
    for name, r in CC.PROTECTED.items():
        if q[0] < r[1] and r[0] < q[1] and q[2] < r[3] and r[2] < q[3]:
            return f"protected: {name}"
    for i in clear._hits(q, margin):  # noqa: SLF001 - Clearance's own spatial query
        b, who = clear.boxes[i]
        if b is None:
            continue
        if any(boxes_close(b, s) for s in skip_boxes):
            continue
        return who
    for (t, _w) in taken:
        if (q[0] - margin < t[1] and t[0] - margin < q[1] and q[2] - margin < t[3]
                and t[2] - margin < q[3] and q[4] < t[5] and t[4] < q[5]):
            return _w
    return None


# ------------------------------------------------------------------ planning (local frame -> world, nothing spawned yet)
def local_frame(x, y, yaw):
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def w(lx, ly):
        return x + ca * lx - sa * ly, y + sa * lx + ca * ly
    return w


def aabb_of(w, lx0, lx1, ly0, ly1, z0, z1):
    pts = [w(lx, ly) for lx in (lx0, lx1) for ly in (ly0, ly1)]
    return (min(p[0] for p in pts), max(p[0] for p in pts),
            min(p[1] for p in pts), max(p[1] for p in pts), min(z0, z1), max(z0, z1))


class Plan:
    """One structure's pieces: each has a world AABB for the clearance check."""

    def __init__(self, name):
        self.name = name
        self.pieces = []      # (key, mesh, mat, transform, shadow, box, must, what)
        self.ok = False

    def add(self, w, yaw, key, mesh, mat, lx0, lx1, ly0, ly1, z0, z1, shadow=True, must=True, what="",
            pitch=0.0):
        lx0, lx1 = sorted((lx0, lx1))
        ly0, ly1 = sorted((ly0, ly1))
        z0, z1 = sorted((z0, z1))
        if lx1 - lx0 < 0.5 or ly1 - ly0 < 0.5 or z1 - z0 < 0.5:
            return
        wx, wy = w((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        t = xform(wx, wy, (z0 + z1) / 2.0, yaw, (lx1 - lx0) / 100.0, (ly1 - ly0) / 100.0,
                  (z1 - z0) / 100.0, pitch)
        self.pieces.append((key, mesh, mat, t, shadow, aabb_of(w, lx0, lx1, ly0, ly1, z0, z1),
                            must, what or key))

    def cyl(self, w, yaw, key, mat, lx, ly, z0, z1, r, shadow=True, must=True, what=""):
        z0, z1 = sorted((z0, z1))
        if z1 - z0 < 0.5:
            return
        wx, wy = w(lx, ly)
        t = xform(wx, wy, (z0 + z1) / 2.0, yaw, (2.0 * r) / 100.0, (2.0 * r) / 100.0, (z1 - z0) / 100.0)
        self.pieces.append((key, CYL, mat, t, shadow, (wx - r, wx + r, wy - r, wy + r, z0, z1),
                            must, what or key))

    def envelope(self, pad=60.0):
        b = [p[5] for p in self.pieces]
        return (min(x[0] for x in b) - pad, max(x[1] for x in b) + pad,
                min(x[2] for x in b) - pad, max(x[3] for x in b) + pad,
                min(x[4] for x in b) - pad, max(x[5] for x in b) + pad)


def pile_row(plan, w, yaw, mats, xs, ys, top, bases, stats):
    """Timber piles at the grid points plus cap beams along x under the floor."""
    for lx in xs:
        for ly in ys:
            wx, wy = w(lx, ly)
            base = bases.get((round(wx), round(wy)))
            if base is None:
                continue
            plan.cyl(w, yaw, "pile", mats["timber"], lx, ly, base, top, 15.0, True, True, "villa pile")
            stats["piles"] += 1
    for ly in ys:
        plan.add(w, yaw, "beam", CUBE, mats["timber"],
                 min(xs) - 15.0, max(xs) + 15.0, ly - 10.0, ly + 10.0, top - 24.0, top,
                 True, False, "cap beam")


def plan_windows(plan, w, yaw, mats, face, oo, a0, a1, z0, z1, rng, lit_chance=0.35):
    """Proud windows on one face: glass outside the wall (no wall is ever cut), frame, sill. Face is one of
    -x/+x/-y/+y; oo is the wall's outer offset from the centre, (a0, a1) runs along the face,
    (z0, z1) is the glass span."""
    n = max(1, int((a1 - a0) / 420.0))
    for k in range(n):
        c = a0 + (a1 - a0) * (k + 0.5) / n + (rng.uniform(-30.0, 30.0) if n > 1 else 0.0)
        hw_ = min(60.0, (a1 - a0) / (2.0 * n) - 30.0)
        if hw_ < 28.0:
            continue
        glass = mats["warm"] if rng.random() < lit_chance else mats["glass"]
        lo, hi = c - hw_, c + hw_
        fz0, fz1 = z0 - 7.0, z1 + 7.0
        if face == "-y":
            plan.add(w, yaw, "win_glass", CUBE, glass, lo, hi, -(oo + 3.0), -(oo + 1.0),
                     z0, z1, False, False, "window glass")
            for b0, b1, bz0, bz1 in ((lo - 7.0, hi + 7.0, fz0, z0), (lo - 7.0, hi + 7.0, z1, fz1),
                                    (lo - 7.0, lo, z0, z1), (hi, hi + 7.0, z0, z1)):
                plan.add(w, yaw, "win_frame", CUBE, mats["trim"], b0, b1, -(oo + 4.0),
                         -(oo + 1.0), bz0, bz1, False, False, "window frame")
            plan.add(w, yaw, "win_sill", CUBE, mats["trim"], lo - 10.0, hi + 10.0, -(oo + 5.0),
                     -(oo + 1.0), z0 - 12.0, z0 - 6.0, False, False, "window sill")
        elif face == "+y":
            plan.add(w, yaw, "win_glass", CUBE, glass, lo, hi, oo + 1.0, oo + 3.0,
                     z0, z1, False, False, "window glass")
            for b0, b1, bz0, bz1 in ((lo - 7.0, hi + 7.0, fz0, z0), (lo - 7.0, hi + 7.0, z1, fz1),
                                    (lo - 7.0, lo, z0, z1), (hi, hi + 7.0, z0, z1)):
                plan.add(w, yaw, "win_frame", CUBE, mats["trim"], b0, b1, oo + 1.0,
                         oo + 4.0, bz0, bz1, False, False, "window frame")
            plan.add(w, yaw, "win_sill", CUBE, mats["trim"], lo - 10.0, hi + 10.0, oo + 1.0,
                     oo + 5.0, z0 - 12.0, z0 - 6.0, False, False, "window sill")
        elif face == "-x":
            plan.add(w, yaw, "win_glass", CUBE, glass, -(oo + 3.0), -(oo + 1.0), lo, hi,
                     z0, z1, False, False, "window glass")
            for b0, b1, bz0, bz1 in ((lo - 7.0, hi + 7.0, fz0, z0), (lo - 7.0, hi + 7.0, z1, fz1),
                                    (lo - 7.0, lo, z0, z1), (hi, hi + 7.0, z0, z1)):
                plan.add(w, yaw, "win_frame", CUBE, mats["trim"], -(oo + 4.0), -(oo + 1.0),
                         b0, b1, bz0, bz1, False, False, "window frame")
            plan.add(w, yaw, "win_sill", CUBE, mats["trim"], -(oo + 5.0), -(oo + 1.0),
                     lo - 10.0, hi + 10.0, z0 - 12.0, z0 - 6.0, False, False, "window sill")
        else:
            plan.add(w, yaw, "win_glass", CUBE, glass, oo + 1.0, oo + 3.0, lo, hi,
                     z0, z1, False, False, "window glass")
            for b0, b1, bz0, bz1 in ((lo - 7.0, hi + 7.0, fz0, z0), (lo - 7.0, hi + 7.0, z1, fz1),
                                    (lo - 7.0, lo, z0, z1), (hi, hi + 7.0, z0, z1)):
                plan.add(w, yaw, "win_frame", CUBE, mats["trim"], oo + 1.0, oo + 4.0,
                         b0, b1, bz0, bz1, False, False, "window frame")
            plan.add(w, yaw, "win_sill", CUBE, mats["trim"], oo + 1.0, oo + 5.0,
                     lo - 10.0, hi + 10.0, z0 - 12.0, z0 - 6.0, False, False, "window sill")


def exit_face_for(x, y, yaw, tx, ty):
    """Which villa face looks most toward the target point (the deck and boardwalk go there)."""
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    dx, dy = tx - x, ty - y
    lx, ly = ca * dx + sa * dy, -sa * dx + ca * dy
    if abs(lx) >= abs(ly):
        return "+x" if lx >= 0 else "-x"
    return "+y" if ly >= 0 else "-y"


def plan_villa(world, water, mats, cube, tx, ty, rng, stats):
    """A villa shell 10 cm bigger than the cube, on timber piles, with a deck toward (tx, ty)."""
    x, y, yaw = cube["cx"], cube["cy"], cube["yaw"]
    b = cube["bounds"]
    hw, hd = (b[1] - b[0]) / 2.0, (b[3] - b[2]) / 2.0
    bz0, bz1 = b[4], b[5]
    w = local_frame(x, y, yaw)
    plan = Plan(f"villa {cube['label']}")
    OW, OD = hw + SHELL_OUT, hd + SHELL_OUT
    FT = bz0 - 5.0                       # floor top: 5 cm clear under the cube
    eave = bz1 + GAP
    face = exit_face_for(x, y, yaw, tx, ty)
    door_h = min(215.0, max(120.0, (eave - FT) - 15.0))   # door fits under the eave even on a low cube
    door_hd = door_h + 11.0

    # --- floor slab (full footprint, so the grey cube is hidden from below too)
    plan.add(w, yaw, "floor", CUBE, mats["deck"], -OW, OW, -OD, OD, FT - 20.0, FT,
             True, True, "floor slab")

    # --- four walls: inner face GAP off the cube, outer face SHELL_OUT proud
    for fc in ("-y", "+y", "-x", "+x"):
        if fc in ("-y", "+y"):
            ly0, ly1 = (-OD, -OD + WALL_T) if fc == "-y" else (OD - WALL_T, OD)
            plan.add(w, yaw, "wall", CUBE, mats["wall"], -OW, OW, ly0, ly1, FT, eave,
                     True, True, f"wall {fc}")
        else:
            lx0, lx1 = (-OW, -OW + WALL_T) if fc == "-x" else (OW - WALL_T, OW)
            plan.add(w, yaw, "wall", CUBE, mats["wall"], lx0, lx1, -OD + WALL_T, OD - WALL_T,
                     FT, eave, True, True, f"wall {fc}")

    # --- roof slab with overhang, dark fascia, coping
    plan.add(w, yaw, "roof", CUBE, mats["roof"], -OW - 40.0, OW + 40.0, -OD - 40.0, OD + 40.0,
             eave, eave + 12.0, True, True, "roof slab")
    for fc in ("-y", "+y", "-x", "+x"):
        if fc == "-y":
            plan.add(w, yaw, "fascia", CUBE, mats["trim"], -OW - 42.0, OW + 42.0,
                     -OD - 42.0, -OD - 38.0, eave - 2.0, eave + 12.0, False, False, "fascia")
        elif fc == "+y":
            plan.add(w, yaw, "fascia", CUBE, mats["trim"], -OW - 42.0, OW + 42.0,
                     OD + 38.0, OD + 42.0, eave - 2.0, eave + 12.0, False, False, "fascia")
        elif fc == "-x":
            plan.add(w, yaw, "fascia", CUBE, mats["trim"], -OW - 42.0, -OW - 38.0,
                     -OD - 42.0, OD + 42.0, eave - 2.0, eave + 12.0, False, False, "fascia")
        else:
            plan.add(w, yaw, "fascia", CUBE, mats["trim"], OW + 38.0, OW + 42.0,
                     -OD - 42.0, OD + 42.0, eave - 2.0, eave + 12.0, False, False, "fascia")

    # --- windows: mid band on all faces, door face keeps the middle for the door
    z0w, z1w = FT + 110.0, min(FT + 240.0, eave - 30.0)
    if z1w - z0w >= 70.0:
        for fc in ("-y", "+y", "-x", "+x"):
            oo = OD if fc in ("-y", "+y") else OW
            span = 2.0 * OW if fc in ("-y", "+y") else 2.0 * OD - 2.0 * WALL_T
            a0, a1 = -span / 2.0 + 60.0, span / 2.0 - 60.0
            if fc == face:      # windows flank the door instead of crossing it
                mid = 150.0
                if a0 < -mid - 60.0:
                    plan_windows(plan, w, yaw, mats, fc, oo, a0, -mid, z0w, z1w, rng)
                if mid + 60.0 < a1:
                    plan_windows(plan, w, yaw, mats, fc, oo, mid, a1, z0w, z1w, rng)
            elif a1 - a0 > 160.0:
                plan_windows(plan, w, yaw, mats, fc, oo, a0, a1, z0w, z1w, rng)

    # --- door on the deck face (proud leaf, frame, step light; the wall is never cut)
    if face == "-y":
        plan.add(w, yaw, "door_leaf", CUBE, mats["trim"], -55.0, 55.0, -OD - 4.0,
                 -OD - 1.0, FT, FT + door_h, False, False, "door leaf")
        plan.add(w, yaw, "door_frame", CUBE, mats["timber"], -70.0, 70.0, -OD - 5.0,
                 -OD - 1.0, FT + door_h, FT + door_hd, False, False, "door head")
        for s in (-1.0, 1.0):
            plan.add(w, yaw, "door_frame", CUBE, mats["timber"], s * 62.0 - 7.0 * s, s * 62.0,
                     -OD - 5.0, -OD - 1.0, FT, FT + door_hd, False, False, "door jamb")
        plan.add(w, yaw, "door_light", CUBE, mats["warm"], 95.0, 125.0, -OD - 4.0,
                 -OD - 1.0, FT + 180.0, FT + 195.0, False, False, "door light")
    elif face == "+y":
        plan.add(w, yaw, "door_leaf", CUBE, mats["trim"], -55.0, 55.0, OD + 1.0,
                 OD + 4.0, FT, FT + door_h, False, False, "door leaf")
        plan.add(w, yaw, "door_frame", CUBE, mats["timber"], -70.0, 70.0, OD + 1.0,
                 OD + 5.0, FT + door_h, FT + door_hd, False, False, "door head")
        for s in (-1.0, 1.0):
            plan.add(w, yaw, "door_frame", CUBE, mats["timber"], s * 62.0 - 7.0 * s, s * 62.0,
                     OD + 1.0, OD + 5.0, FT, FT + door_hd, False, False, "door jamb")
        plan.add(w, yaw, "door_light", CUBE, mats["warm"], 95.0, 125.0, OD + 1.0,
                 OD + 4.0, FT + 180.0, FT + 195.0, False, False, "door light")
    elif face == "-x":
        plan.add(w, yaw, "door_leaf", CUBE, mats["trim"], -OW - 4.0, -OW - 1.0,
                 -55.0, 55.0, FT, FT + door_h, False, False, "door leaf")
        plan.add(w, yaw, "door_frame", CUBE, mats["timber"], -OW - 5.0, -OW - 1.0,
                 -70.0, 70.0, FT + door_h, FT + door_hd, False, False, "door head")
        for s in (-1.0, 1.0):
            plan.add(w, yaw, "door_frame", CUBE, mats["timber"],
                     -OW - 5.0, -OW - 1.0, s * 62.0 - 7.0 * s, s * 62.0,
                     FT, FT + door_hd, False, False, "door jamb")
        plan.add(w, yaw, "door_light", CUBE, mats["warm"], -OW - 4.0, -OW - 1.0,
                 95.0, 125.0, FT + 180.0, FT + 195.0, False, False, "door light")
    else:
        plan.add(w, yaw, "door_leaf", CUBE, mats["trim"], OW + 1.0, OW + 4.0,
                 -55.0, 55.0, FT, FT + door_h, False, False, "door leaf")
        plan.add(w, yaw, "door_frame", CUBE, mats["timber"], OW + 1.0, OW + 5.0,
                 -70.0, 70.0, FT + door_h, FT + door_hd, False, False, "door head")
        for s in (-1.0, 1.0):
            plan.add(w, yaw, "door_frame", CUBE, mats["timber"], OW + 1.0, OW + 5.0,
                     s * 62.0 - 7.0 * s, s * 62.0, FT, FT + door_hd, False, False, "door jamb")
        plan.add(w, yaw, "door_light", CUBE, mats["warm"], OW + 1.0, OW + 4.0,
                 95.0, 125.0, FT + 180.0, FT + 195.0, False, False, "door light")

    # --- deck off the exit face: slab at floor level, railing with a landing gap, ladder to the water
    face_len = 2.0 * OW if face in ("-y", "+y") else 2.0 * OD
    WD = min(max(240.0, 0.7 * face_len), 520.0)
    LD = 380.0
    if face == "-y":
        dx0, dx1, dy0, dy1 = -WD / 2.0, WD / 2.0, -OD - LD, -OD
    elif face == "+y":
        dx0, dx1, dy0, dy1 = -WD / 2.0, WD / 2.0, OD, OD + LD
    elif face == "-x":
        dx0, dx1, dy0, dy1 = -OW - LD, -OW, -WD / 2.0, WD / 2.0
    else:
        dx0, dx1, dy0, dy1 = OW, OW + LD, -WD / 2.0, WD / 2.0
    plan.add(w, yaw, "deck", CUBE, mats["deck"], dx0, dx1, dy0, dy1, FT - 14.0, FT,
             True, True, "deck slab")
    # outer edge centre in world: the boardwalk landing
    if face == "-y":
        ex, ey = w((dx0 + dx1) / 2.0, dy0)
    elif face == "+y":
        ex, ey = w((dx0 + dx1) / 2.0, dy1)
    elif face == "-x":
        ex, ey = w(dx0, (dy0 + dy1) / 2.0)
    else:
        ex, ey = w(dx1, (dy0 + dy1) / 2.0)
    # railing posts + two rails round the exposed deck edges, with a 230 cm landing gap
    edges = []
    if face == "-y":
        edges = [(dx0, dy0, dx0, -OD, "-x"), (dx1, dy0, dx1, -OD, "+x")]
        end0, end1 = dx0, dx1
    elif face == "+y":
        edges = [(dx0, OD, dx0, dy1, "-x"), (dx1, OD, dx1, dy1, "+x")]
        end0, end1 = dx0, dx1
    elif face == "-x":
        edges = [(dx0, dy0, -OW, dy0, "-y"), (dx0, dy1, -OW, dy1, "+y")]
        end0, end1 = dy0, dy1
    else:
        edges = [(OW, dy0, dx1, dy0, "-y"), (OW, dy1, dx1, dy1, "+y")]
        end0, end1 = dy0, dy1
    for (ax0, ay0, ax1, ay1, _o) in edges:
        rail_line(plan, w, yaw, mats, ax0, ay0, ax1, ay1, FT, None)
    # outer edge with landing gap
    gap = 115.0
    mid = (end0 + end1) / 2.0
    if face in ("-y", "+y"):
        oy = dy0 if face == "-y" else dy1
        rail_line(plan, w, yaw, mats, end0, oy, mid - gap, oy, FT, None)
        rail_line(plan, w, yaw, mats, mid + gap, oy, end1, oy, FT, None)
    else:
        ox = dx0 if face == "-x" else dx1
        rail_line(plan, w, yaw, mats, ox, end0, ox, mid - gap, FT, None)
        rail_line(plan, w, yaw, mats, ox, mid + gap, ox, end1, FT, None)
    # ladder from the deck outer corner down toward the water
    lx_l = end1 - 60.0
    if face in ("-y", "+y"):
        lxo, lyo = (lx_l, dy0 if face == "-y" else dy1)
    else:
        lxo, lyo = (dx0 if face == "-x" else dx1, lx_l)
    for dy_ in (-25.0, 25.0):
        if face in ("-y", "+y"):
            plan.add(w, yaw, "ladder", CUBE, mats["trim"], lxo + dy_ - 3.0, lxo + dy_ + 3.0,
                     lyo - 3.0, lyo + 3.0, WZ + 60.0, FT, False, False, "ladder rail")
        else:
            plan.add(w, yaw, "ladder", CUBE, mats["trim"], lxo - 3.0, lxo + 3.0,
                     lyo + dy_ - 3.0, lyo + dy_ + 3.0, WZ + 60.0, FT, False, False, "ladder rail")
    for zi in range(int(WZ + 120.0), int(FT), 45):
        if face in ("-y", "+y"):
            plan.add(w, yaw, "ladder", CUBE, mats["trim"], lxo - 25.0, lxo + 25.0, lyo - 3.0,
                     lyo + 3.0, zi, zi + 6.0, False, False, "ladder rung")
        else:
            plan.add(w, yaw, "ladder", CUBE, mats["trim"], lxo - 3.0, lxo + 3.0, lyo - 25.0,
                     lyo + 25.0, zi, zi + 6.0, False, False, "ladder rung")

    # --- timber piles: grid under the villa + under the deck corners, probed to the bed
    xs = sorted({-hw + 30.0, hw - 30.0} | ({0.0} if hw > 250.0 else set()))
    ys = sorted({-hd + 30.0, hd - 30.0} | ({0.0} if hd > 250.0 else set()))
    pts = [(lx, ly) for lx in xs for ly in ys]
    pts += [(dx0 + 40.0, dy0 + 40.0), ((dx0 + dx1) / 2.0, dy0 + 40.0), (dx1 - 40.0, dy0 + 40.0)] \
        if face == "-y" else []
    pts += [(dx0 + 40.0, dy1 - 40.0), ((dx0 + dx1) / 2.0, dy1 - 40.0), (dx1 - 40.0, dy1 - 40.0)] \
        if face == "+y" else []
    pts += [(dx0 + 40.0, dy0 + 40.0), (dx0 + 40.0, (dy0 + dy1) / 2.0), (dx0 + 40.0, dy1 - 40.0)] \
        if face == "-x" else []
    pts += [(dx1 - 40.0, dy0 + 40.0), (dx1 - 40.0, (dy0 + dy1) / 2.0), (dx1 - 40.0, dy1 - 40.0)] \
        if face == "+x" else []
    bases = {}
    for lx, ly in pts:
        wx, wy = w(lx, ly)
        bases[(round(wx), round(wy))] = sea_base(world, water, wx, wy, bz0 - 30.0)
    pile_row(plan, w, yaw, mats, xs, ys, FT - 20.0, bases, stats)
    for lx, ly in pts[len(xs) * len(ys):]:
        wx, wy = w(lx, ly)
        base = bases.get((round(wx), round(wy)))
        if base is None:
            continue
        plan.cyl(w, yaw, "pile", mats["timber"], lx, ly, base, FT - 14.0, 13.0, True, False,
                 "deck pile")
        stats["piles"] += 1

    plan.exit = (ex, ey, FT)
    plan.floor_top = FT
    plan.face = face
    return plan


def rail_line(plan, w, yaw, mats, ax0, ay0, ax1, ay1, zdeck, ztop):
    """Posts and two rails along a local segment on a deck top."""
    seg = math.hypot(ax1 - ax0, ay1 - ay0)
    if seg < 20.0:
        return
    n = max(1, int(round(seg / 150.0)))
    for k in range(n + 1):
        lx = ax0 + (ax1 - ax0) * k / n
        ly = ay0 + (ay1 - ay0) * k / n
        plan.add(w, yaw, "rail_post", CUBE, mats["timber"], lx - 4.0, lx + 4.0, ly - 4.0, ly + 4.0,
                 zdeck, zdeck + 105.0, False, False, "rail post")
    for zh in (zdeck + 102.0, zdeck + 55.0):
        plan.add(w, yaw, "rail", CUBE, mats["timber"],
                 min(ax0, ax1) - 4.0, max(ax0, ax1) + 4.0,
                 min(ay0, ay1) - 4.0, max(ay0, ay1) + 4.0, zh - 4.0, zh + 4.0,
                 False, False, "deck rail")


def plan_walk(world, water, mats, ax, ay, az, bx, by, bz, stats):
    """A piled boardwalk deck from (ax, ay, az) to (bx, by, bz): sloped slab, pile pairs, both rails."""
    L = math.hypot(bx - ax, by - ay)
    plan = Plan(f"walk {ax:.0f},{ay:.0f}")
    if L < 60.0:
        return plan
    yaw = math.degrees(math.atan2(by - ay, bx - ax))
    pitch = math.degrees(math.atan2(bz - az, L))
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    # deck slab as one pitched box in a walk-local frame
    cx, cy, cz = (ax + bx) / 2.0, (ay + by) / 2.0, (az + bz) / 2.0 - 8.0
    t = xform(cx, cy, cz, yaw, L / 100.0, 200.0 / 100.0, 16.0 / 100.0, pitch)
    c, s = abs(ca), abs(sa)
    plan.pieces.append(("walk_deck", CUBE, mats["deck"], t, True,
                        (min(ax, bx) - (100.0 * c + 110.0 * s), max(ax, bx) + (100.0 * c + 110.0 * s),
                         min(ay, by) - (100.0 * s + 110.0 * c), max(ay, by) + (100.0 * s + 110.0 * c),
                         min(az, bz) - 16.0, max(az, bz) + 1.0), True, "boardwalk deck"))
    n = max(1, int(round(L / 300.0)))
    for k in range(n + 1):
        f = k / n
        px, py = ax + (bx - ax) * f, ay + (by - ay) * f
        top = az + (bz - az) * f - 16.0
        base = sea_base(world, water, px, py, top - 2.0)
        for side in (-85.0, 85.0):
            qx, qy = px - sa * side, py + ca * side
            t2 = xform(qx, qy, (base + top) / 2.0, 0.0, 0.26, 0.26, (top - base) / 100.0)
            plan.pieces.append(("pile", CYL, mats["timber"], t2, True,
                                (qx - 13.0, qx + 13.0, qy - 13.0, qy + 13.0, base, top),
                                True, "boardwalk pile"))
            stats["piles"] += 1
    # rails: vertical posts every ~1.5 m plus two pitched rails per side
    m = max(1, int(round(L / 150.0)))
    for k in range(m + 1):
        f = k / m
        px, py = ax + (bx - ax) * f, ay + (by - ay) * f
        top = az + (bz - az) * f
        for side in (-96.0, 96.0):
            qx, qy = px - sa * side, py + ca * side
            t2 = xform(qx, qy, top + 52.0, 0.0, 0.08, 0.08, 1.05)
            plan.pieces.append(("rail_post", CUBE, mats["timber"], t2, False,
                                (qx - 4.0, qx + 4.0, qy - 4.0, qy + 4.0, top, top + 105.0),
                                False, "walk rail post"))
    for side in (-96.0, 96.0):
        ox, oy = -sa * side, ca * side
        for zh in (102.0, 55.0):
            cx2, cy2 = (ax + bx) / 2.0 + ox, (ay + by) / 2.0 + oy
            t2 = xform(cx2, cy2, (az + bz) / 2.0 + zh, yaw, L / 100.0, 0.08, 0.08, pitch)
            c2, s2 = abs(ca), abs(sa)
            plan.pieces.append(("rail", CUBE, mats["timber"], t2, False,
                                (min(ax, bx) - (4.0 * c2 + 100.0 * s2) - abs(ox),
                                 max(ax, bx) + (4.0 * c2 + 100.0 * s2) + abs(ox),
                                 min(ay, by) - (4.0 * s2 + 100.0 * c2) - abs(oy),
                                 max(ay, by) + (4.0 * s2 + 100.0 * c2) + abs(oy),
                                 min(az, bz) + zh - 4.0, max(az, bz) + zh + 4.0),
                                False, "walk rail"))
    return plan


def plan_bar(mats, clear, stats):
    """The small dock bar on a platform at the bank anchor: counter, stools, shade roof, lamps."""
    plan = Plan("dock bar")
    g = clear.ground(BANK[0], BANK[1])
    log(f"bank ground at ({BANK[0]:.0f}, {BANK[1]:.0f}): "
        f"{g if g is None else f'{g:.0f}'} (water line {WZ:.0f})")
    if g is not None and abs(g - WZ) > 50.0:
        top = g + 15.0            # dry bank: a low platform standing on the traced ground
        foot = g - 60.0
    else:                         # water or no hit: an overwater platform on piles, deck 1.5 m over the water
        top = WZ + 150.0
        foot = None
    cx, cy = BANK
    plan.add(lambda lx, ly: (cx + lx, cy + ly), 0.0, "bar_deck", CUBE, mats["deck"],
             -350.0, 350.0, -250.0, 250.0, top - 16.0, top, True, True, "bar platform")
    if foot is None:
        for lx in (-300.0, 0.0, 300.0):
            for ly in (-200.0, 200.0):
                plan.pieces.append(("pile", CYL, mats["timber"],
                                    xform(cx + lx, cy + ly, (BED_DEFAULT + top - 16.0) / 2.0,
                                          0.0, 0.26, 0.26, (top - 16.0 - BED_DEFAULT) / 100.0),
                                    True,
                                    (cx + lx - 13.0, cx + lx + 13.0, cy + ly - 13.0, cy + ly + 13.0,
                                     BED_DEFAULT, top - 16.0), True, "bar pile"))
                stats["piles"] += 1
    else:
        for lx in (-300.0, 0.0, 300.0):
            for ly in (-200.0, 200.0):
                plan.add(lambda lx_, ly_: (cx + lx_, cy + ly_), 0.0, "foot", CUBE, mats["trim"],
                         lx - 20.0, lx + 20.0, ly - 20.0, ly + 20.0, foot, top - 16.0,
                         True, False, "platform footing")
    # counter in an L, top slab, back shelf, stools, shade roof on four posts, two lamps
    plan.add(lambda lx, ly: (cx + lx, cy + ly), 0.0, "bar_counter", CUBE, mats["timber"],
             -220.0, 220.0, -60.0, 0.0, top, top + 110.0, True, False, "bar counter")
    plan.add(lambda lx, ly: (cx + lx, cy + ly), 0.0, "bar_counter", CUBE, mats["timber"],
             160.0, 220.0, 0.0, 180.0, top, top + 110.0, True, False, "bar counter return")
    plan.add(lambda lx, ly: (cx + lx, cy + ly), 0.0, "bar_top", CUBE, mats["deck"],
             -230.0, 230.0, -70.0, 10.0, top + 110.0, top + 116.0, False, False, "bar top")
    plan.add(lambda lx, ly: (cx + lx, cy + ly), 0.0, "bar_top", CUBE, mats["deck"],
             150.0, 230.0, 0.0, 190.0, top + 110.0, top + 116.0, False, False, "bar top return")
    plan.add(lambda lx, ly: (cx + lx, cy + ly), 0.0, "bar_shelf", CUBE, mats["trim"],
             -220.0, 220.0, -78.0, -62.0, top + 150.0, top + 230.0, False, False, "back shelf")
    for i, sx in enumerate((-150.0, -50.0, 50.0, 150.0, 235.0)):
        sz_ = 90.0 if i < 4 else 190.0
        plan.add(lambda lx, ly: (cx + lx, cy + ly), 0.0, "stool", CYL, mats["trim"],
                 sx - 24.0, sx + 24.0, sz_ - 24.0, sz_ + 24.0, top, top + 62.0,
                 False, False, "bar stool")
    for px_ in (-260.0, 260.0):
        for py_ in (-190.0, 190.0):
            plan.add(lambda lx, ly: (cx + lx, cy + ly), 0.0, "bar_post", CUBE, mats["timber"],
                     px_ - 9.0, px_ + 9.0, py_ - 9.0, py_ + 9.0, top, top + 300.0,
                     True, False, "shade post")
    plan.add(lambda lx, ly: (cx + lx, cy + ly), 0.0, "bar_roof", CUBE, mats["roof"],
             -300.0, 300.0, -230.0, 230.0, top + 300.0, top + 314.0, True, False, "shade roof")
    for lx in (-120.0, 120.0):
        plan.add(lambda lx, ly: (cx + lx, cy + ly), 0.0, "bar_lamp", CUBE, mats["warm"],
                 lx - 14.0, lx + 14.0, -14.0, 14.0, top + 260.0, top + 274.0,
                 False, False, "bar lamp")
    plan.top = top
    plan.edge = (cx, cy, top)
    return plan


# ------------------------------------------------------------------ check, claim, build
SHELL_KEYS = {"floor", "wall", "roof", "fascia"}


def check_plan(clear, taken, plan, cube, other_cubes, stats):
    """Check every piece of one plan; drop blocked detail, fail the plan on a blocked must-piece.
    The plan's own cube never blocks; another cube blocks a shell piece (two villas must not share a cube)."""
    keep = []
    own = [cube["bounds"]] if cube["bounds"] is not None else []
    for (key, mesh, mat, t, shadow, box, must, what) in plan.pieces:
        # Every piece of the plan sits round or under its own cube by design (walls 2 cm off it,
        # windows and doors proud of the walls), so the cube itself never blocks any of them.
        why = blocked_except(clear, taken, box, own, 30.0, what)
        if why is None and key in SHELL_KEYS:
            for oc in other_cubes:
                b = oc["bounds"]
                if (box[0] - 30.0 < b[1] and b[0] - 30.0 < box[1] and box[2] - 30.0 < b[3]
                        and b[2] - 30.0 < box[3] and box[4] < b[5] and b[4] < box[5]):
                    why = f"another cube ({oc['label']})"
                    break
        if why is None:
            keep.append((key, mesh, mat, t, shadow, box, must, what))
        elif must:
            log(f"skip {plan.name}: {what} is blocked by {why}")
            stats["skip_blocked"] += 1
            return False
        else:
            stats["dropped_detail"] += 1
    plan.pieces = keep
    return True


def run():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    mats = make_materials()
    log(f"materials: {len(mats)} ready ({ASSETS})")

    acts = list(ea.get_all_level_actors())
    mine = [a for a in acts if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    log(f"own actors removed: {len(mine)} (prefix {P})")
    acts = list(ea.get_all_level_actors())      # fresh list: the destroyed ones are gone

    cubes = collect_cubes(acts)
    log(f"hanging cubes in the channel box: {len(cubes)}")
    for c in cubes:
        b = c["bounds"]
        log(f"  {c['label']}: centre ({c['cx']:.0f}, {c['cy']:.0f}), "
            f"{b[1] - b[0]:.0f} x {b[3] - b[2]:.0f} x {b[5] - b[4]:.0f} cm, "
            f"bottom z {b[4]:.0f} ({b[4] - WZ:.0f} over the water)")
    if not cubes:
        log("nothing hanging found inside the job area: nothing built")
        return

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    water = [a for a in acts if re.search(r"water", a.get_actor_label(), re.I)]
    log(f"water actors ignored by the bed traces: "
        f"{[a.get_actor_label() for a in water] or 'none'}")

    stats = collections.Counter()
    order = sorted(cubes, key=lambda c: (c["cx"] - BANK[0]) ** 2 + (c["cy"] - BANK[1]) ** 2)
    log(f"chain order (bank first): {[c['label'] for c in order]}")

    bar = plan_bar(mats, clear, stats)
    villas = []
    prev_exit = (bar.edge[0], bar.edge[1], bar.top)
    for cube in order:
        rng = random.Random((int(round(cube["cx"])) * 73856093
                             ^ int(round(cube["cy"])) * 19349663) & 0x7FFFFFFF)
        tx, ty = prev_exit[0], prev_exit[1]
        v = plan_villa(world, water, mats, cube, tx, ty, rng, stats)
        villas.append(v)
        prev_exit = v.exit

    walks = []
    for i, v in enumerate(villas):
        ax, ay, az = v.exit
        if i == 0:
            bx, by, bz = bar.edge
        else:
            bx, by, bz = villas[i - 1].exit
        walks.append(plan_walk(world, water, mats, ax, ay, az, bx, by, bz, stats))

    taken = []          # (box, owner): our own plans, checked before any claim exists
    kept = []
    for plan, cube in [(bar, None)] + list(zip(villas, order)):
        others = [c for c in cubes if cube is None or c["label"] != cube["label"]]
        if check_plan(clear, taken, plan, cube or {"bounds": None, "label": "bar"}, others, stats):
            taken.append((plan.envelope(), plan.name))
            kept.append(plan)
            if cube is not None:
                stats["villas"] += 1
                log(f"villa {stats['villas']} round {cube['label']}: deck {cube['cx']:.0f},{cube['cy']:.0f} "
                    f"faces {plan.face}, floor z {plan.floor_top:.0f}")
    for plan in walks:
        if not plan.pieces:
            continue
        if check_plan(clear, taken, plan, {"bounds": None, "label": "walk"}, [], stats):
            taken.append((plan.envelope(), plan.name))
            kept.append(plan)
            stats["walks"] += 1
    log(f"clearance: {len(kept)} structures kept, {len(villas) + len(walks) + 1 - len(kept)} skipped")
    if not kept:
        log("every structure was skipped: nothing built")
        return

    for plan in kept:
        env = plan.envelope()
        clear.claim(*env)
    bt = Batch()
    for plan in kept:
        for (key, mesh, mat, t, shadow, _box, _must, _what) in plan.pieces:
            bt.add(key, mesh, mat, t, shadow)
            stats["pieces"] += 1
    k, n = bt.flush()
    log(f"made {n} instances in {k} {P}* instanced actors")
    log(f"villas: {stats['villas']} of {len(cubes)} cubes wrapped, boardwalks: {stats['walks']}, "
        f"piles: {stats['piles']}, blocked: {stats['skip_blocked']}, "
        f"dropped detail: {stats['dropped_detail']}")
    log(f"pieces: {stats['pieces']}")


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

