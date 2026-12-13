"""cl_ep_flat_towers: job 229 of the office swarm. Cleanup on the Neon (east) pad.

Ryan: "East pad: Towers are flat white with black window squares." (CLEANUP_NOTES.md,
Dec 13 look-only camera walk.)

Where (CLEANUP_NOTES.md, "East pad: Towers are flat white with black window squares"):
all towers and low blocks on the neon pad, x 23200..40800, y -10600..12900. The walls
are plain white with black rectangles for windows, like a checkerboard. The low blocks
are plain white boxes.
Done looks like: the towers have glass, frames, balconies and material detail, and no
flat white wall with black squares is left.

What this script does (add-only; it never destroys, moves, hides or re-materials any
existing actor, and it hides nothing):
- Finds the old far-shore towers that are still standing and still visible on the east
  pad (`bay_b1000`-`bay_b1022` from `tower_city_bay.py`: grid-pattern "checkerboard"
  facades in white, stone, concrete and brick, plus plain white low blocks). Actors job
  42 (`bayx_east_streets.py`) already hid are left alone; glass parts (the glasscone
  landmark, sky bridges) are left alone.
- Wraps every visible flat wall in a real rainscreen facade, 8-30 cm proud of the old
  face so nothing is ever cut into: floor-to-floor curtain glass in varied lit and dark
  panes, black mullions, white slab-edge bands, a teal or pink neon light line under
  every band and up every corner fin, projecting balconies with glass rails on the wide
  towers, a clear-glass ground floor with a canopy portal, and a roof deck with a glass
  parapet. The envelope is freestanding and watertight, so it still reads as a finished
  glass tower even where an old wall sits behind it.
- Every shell is checked with one `city_clear.Clearance` (own prefix `cl229x_`,
  `allow_water=True` like job 43, the pad stands in the bay) before anything is placed;
  anything not clear is skipped and logged. Balconies and canopies, which reach past
  the shell, get their own check plus a same-building overlap test.

Where: the east pad rect x 23200..40800, y -10600..12900 (the note's rect).
What each target gets (label prefix cl229x_, folder City/Cleanup/EastPad, new materials
only in /Game/City/Cleanup/EastPad): as above. Whites, glass, dark metal, neon teal and
pink; no browns, no red light, no people, no real brands, no text signs.

Rules kept:
- Additions only: destroys only its own cl229x_* actors at the start and touches nothing
  else. Never moves, rescales, re-materials or hides an existing actor.
- Stays inside the note's rect; every shell, balcony and canopy passes Clearance first.

Run in the live editor (the PC session only, as RULES.md says):
    py "Scripts/cl_ep_flat_towers.py"
Log: cl_ep_flat_towers.txt next to this script.
"""

import math
import os
import random
import re
import sys
import traceback

try:
    import unreal
except ImportError:
    unreal = None

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

if unreal is None:
    CC = None
    DP = None
else:
    import city_clear as CC  # noqa: E402
    import district_plan as DP  # noqa: E402

# ------------------------------------------------------------------ names and paths
P = "cl229x_"
FOLDER = "City/Cleanup/EastPad"
ASSETS = "/Game/City/Cleanup/EastPad"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"

# the note's rect: every piece stays inside it
AREA = (23200.0, 40800.0, -10600.0, 12900.0)

# old far-shore towers on the east pad (tower_city_bay.far_shore, hidden by job 42 where it ran)
K_MIN, K_MAX = 1000, 1022
LABEL_RX = re.compile(r"^bay_b(\d+)_([A-Za-z]+\d*)$")
# suffixes worth re-cladding (shafts, tiers, wings, podiums, bases, low bodies, roof rooms)
WANT_RX = re.compile(r"^(base|body|podium|slab|wing|pent|t\d+|tw\d+|r\d+|a|b)$")

# committed project materials (all present under unreal/Content on main)
EXISTING = {
    "white": "/Game/Materials/CEO/M_Break_White",
    "black": "/Game/Materials/Eli/M_Eli_MatteBlack",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "lightmetal": "/Game/City/RealBuildings/M_RB_LightMetal",
    "glass": "/Game/City/RealBuildings/M_RB_Glass",
    "shopglass": "/Game/City/Shops/M_SHOP_Glass",
    "warmglass": "/Game/City/Shops/M_SHOP_WarmGlass",
    "soffit": "/Game/Materials/Exterior/M_Ext_WarmDownlight",
    "membrane": "/Game/Materials/Tower/M_Roof_Membrane",
}
# made here: (rgb, roughness, metallic, emissive strength)
FLATS = {
    "glass_dark": ((0.020, 0.028, 0.036), 0.06, 0.85, 0.0),  # coated tower glass, unlit room behind
    "win_warm": ((1.00, 0.80, 0.58), 0.35, 0.0, 3.2),        # a lit flat seen through the glass
    "win_cool": ((0.80, 0.90, 1.00), 0.35, 0.0, 2.6),        # a lit office floor
    "win_dim": ((0.30, 0.34, 0.42), 0.30, 0.0, 0.35),        # blinds down, a lamp on somewhere
    "neon_teal": ((0.00, 0.95, 0.85), 0.40, 0.0, 22.0),
    "neon_pink": ((1.00, 0.24, 0.66), 0.40, 0.0, 22.0),
}

# ------------------------------------------------------------------ sizes (cm)
FH = 400.0            # the old towers' floor-to-floor height (storeys * 400)
GLASS_OFF = 8.0       # curtain glass sits this far off the old face (rainscreen cavity)
GLASS_DEP = 6.0
MULL_W = 12.0         # black mullion fins, every MULL_EVERY cm
MULL_EVERY = 150.0
MULL_OFF0, MULL_OFF1 = 4.0, 22.0
BAND_H = 36.0         # white slab-edge band at every floor line
BAND_OFF0, BAND_OFF1 = 10.0, 26.0
NEON_H = 8.0          # light line tucked under each band
NEON_OFF0, NEON_OFF1 = 26.0, 30.0
FIN_W = 70.0          # white corner blades, standing 24 cm proud
SEG_MAX = 1200.0      # widest single glass segment
BALC_D = 130.0        # balcony slab depth
BALC_EVERY = 800.0    # a balcony row every two old floors
RAIL_H = 100.0
PARA_H = 100.0        # roof parapet glass height
PARA_IN = 30.0
DECK_T = 40.0         # roof deck slab thickness
SHELL_GROW = 45.0     # shell check grows the old box by this in plan (pieces reach 30 cm out)
TOP_EXTRA = 170.0     # shell check runs this far above the roof (parapet + cap)

L = []
STATS = {}


def log(msg):
    L.append(str(msg))
    print("CL229", msg)


def stat(k, n=1):
    STATS[k] = STATS.get(k, 0) + n


# ------------------------------------------------------------------ instancing (job 43's recipe)
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(unreal.load_asset(sm) if isinstance(sm, str) else sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    mel = unreal.MaterialEditingLibrary
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


def mat_name(mat):
    if mat is None:
        return "own"
    if isinstance(mat, str):
        return mat
    n = mat.get_name()
    for pre in ("MI_", "M_", "Cl229_"):
        if n.startswith(pre):
            n = n[len(pre):]
    return n


class Batch:
    """Instances queued by (part key, mesh, material); each triple becomes one ISM actor."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        self.q.setdefault((key, mesh, mat_name(mat)), (mat, [], shadow))[1].append(t)

    def _put(self, key, mesh, mat, x, y, z, yaw, sx, sy, sz, shadow=True):
        t = unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                             unreal.Vector(sx, sy, sz))
        self.add(key, mesh, mat, t, shadow)

    def box(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05:
            return
        self._put(key, CUBE, mat, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0,
                  (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0, shadow)

    def flush(self):
        n = sum(len(v[1]) for v in self.q.values())
        mats_of = {}
        for key, mesh, mn in self.q:
            mats_of.setdefault((key, mesh), []).append(mn)
        for (key, mesh, mn), (mat, ts, shadow) in self.q.items():
            label = key if len(mats_of[(key, mesh)]) == 1 else "%s_%s" % (key, mn.lower())
            ism_actor(label, mesh, mat, ts, shadow)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        self.q = {}
        return n


# ------------------------------------------------------------------ materials
def _asset(name, cls, factory):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path)
    if m is None:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, ASSETS, cls, factory)
    if m is None:
        raise RuntimeError("could not create %s" % path)
    return m


def make_flat(name, rgb, rough, metal=0.0, glow=0.0):
    mel = unreal.MaterialEditingLibrary
    m = _asset(name, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    if glow:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 200)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * glow, rgb[1] * glow, rgb[2] * glow, 1.0))
        mel.connect_material_property(e, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    for val, prop, y in ((rough, unreal.MaterialProperty.MP_ROUGHNESS, 400),
                         (metal, unreal.MaterialProperty.MP_METALLIC, 500)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, y)
        k.set_editor_property("r", float(val))
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def make_materials():
    m, missing = {}, []
    for key, path in EXISTING.items():
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        m[key] = a
    if missing:
        raise RuntimeError("missing assets (should be on main): " + ", ".join(missing))
    for key, (rgb, rough, metal, glow) in FLATS.items():
        m[key] = make_flat("M_Cl229_" + "".join(w.capitalize() for w in key.split("_")), rgb, rough, metal, glow)
    log("materials: %d existing loaded; made %d flats in %s" % (len(EXISTING), len(FLATS), ASSETS))
    return m


# ------------------------------------------------------------------ plan helpers
def boxes_overlap(a, b):
    return (a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]
            and a[4] < b[5] and b[4] < a[5])


def face_segments(a0, a1):
    """Split a face run into glass segments no wider than SEG_MAX."""
    n = max(1, int(math.ceil((a1 - a0) / SEG_MAX)))
    return [(a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n) for i in range(n)]


def pick_glass(rng):
    r = rng.random()
    if r < 0.30:
        return "win_warm" if rng.random() < 0.7 else "win_cool"
    if r < 0.42:
        return "win_dim"
    return "glass_dark"


# ------------------------------------------------------------------ targets
def mesh_kind(sm_name):
    n = (sm_name or "").lower()
    if "cylinder" in n:
        return "round"
    if "cube" in n or "box" in n:
        return "box"
    return "other"


def comp_material_name(c):
    try:
        mats = c.get_materials()
    except Exception:  # noqa: BLE001
        try:
            return c.get_material(0).get_name()
        except Exception:  # noqa: BLE001
            return ""
    if not mats:
        return ""
    try:
        return mats[0].get_name() if mats[0] is not None else ""
    except Exception:  # noqa: BLE001
        return ""


def find_targets():
    """Visible old east-pad tower boxes.

    Returns (targets, allboxes): targets are the WANT-filtered parts worth
    re-cladding (k, label, kind, box, matname); allboxes maps every building
    number to every visible box of that building in the rect (caps, bands,
    plant, the lot), so exposure, roofs and overlap tests see the whole mass.
    """
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    targets, allboxes = [], {}
    for a in eas.get_all_level_actors():
        label = a.get_actor_label()
        m = LABEL_RX.match(label)
        if not m:
            continue
        k = int(m.group(1))
        if k < K_MIN or k > K_MAX:
            continue
        if "HLOD" in label:
            continue
        try:
            comps = [c for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.is_visible()]
        except Exception:  # noqa: BLE001
            continue
        if not comps:
            continue  # job 42 hid it: leave it alone
        try:
            o, e = unreal.SystemLibrary.get_component_bounds(comps[0])[:2]
        except Exception:  # noqa: BLE001
            continue
        box = (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)
        cx, cy = (box[0] + box[1]) / 2, (box[2] + box[3]) / 2
        if not (AREA[0] - 100 < cx < AREA[1] + 100 and AREA[2] - 100 < cy < AREA[3] + 100):
            continue
        allboxes.setdefault(k, []).append((label, box))
        if not WANT_RX.match(m.group(2)):
            continue
        try:
            sm_name = comps[0].static_mesh.get_name() if comps[0].static_mesh else ""
        except Exception:  # noqa: BLE001
            sm_name = ""
        kind = mesh_kind(sm_name)
        if kind == "other":
            continue
        mat = comp_material_name(comps[0]).lower()
        if "glass" in mat:
            log("skip %s: already glass (%s)" % (label, mat or "unknown material"))
            stat("skipped_glass")
            continue
        targets.append((k, label, kind, box, mat))
    targets.sort()
    return targets, allboxes


def clad_ranges(padtop, box, siblings):
    """Where this box's own wall shows: ([ranges], roofTop, internal).

    ranges: the exposed z bands of this box's wall (its z range minus the
    z covered by same-building solids holding its centre column with a real
    footprint: lower tiers, bases, podiums, and proud trim bands). Bands under
    250 cm are dropped. roofTop/internal as before: a cap or setback slab
    sitting on this roof lifts the deck; a bigger mass rising well past it
    means this roof is internal and gets no deck or parapet.
    """
    cx, cy = (box[0] + box[1]) / 2, (box[2] + box[3]) / 2
    area = max(1.0, (box[1] - box[0]) * (box[3] - box[2]))
    lo = max(padtop, box[4])
    covered, top, internal = [], box[5], False
    corners = ((box[0] + 30.0, box[2] + 30.0), (box[1] - 30.0, box[2] + 30.0),
               (box[0] + 30.0, box[3] - 30.0), (box[1] - 30.0, box[3] - 30.0))
    for _lab, o in siblings:
        if o == box:
            continue
        if not (o[0] < cx < o[1] and o[2] < cy < o[3]):
            continue
        if (o[1] - o[0]) * (o[3] - o[2]) < 0.4 * area:
            continue
        if o[4] >= box[5] - 100.0:
            # starts at or above this roof: a cap or setback slab lifts the deck;
            # anything taller (a penthouse, plant) is left to this roof's own box
            if o[5] <= box[5] + 400.0:
                top = max(top, o[5])
            continue
        if o[5] < box[5] - 100.0:
            if o[5] > lo + 100.0:
                covered.append((max(lo, o[4]), min(box[5], o[5])))
        elif o[5] < box[5] + 400.0:
            top = max(top, o[5])       # a cap or setback slab sitting on this roof
        elif all(o[0] < px < o[1] and o[2] < py < o[3] for px, py in corners):
            internal = True            # a bigger mass covers this whole roof: no deck here
    covered.sort()
    merged = []
    for a, b in covered:
        if merged and a <= merged[-1][1] + 1.0:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))
    ranges, cur = [], lo
    for a, b in merged:
        if a > cur + 250.0:
            ranges.append((cur, a))
        cur = max(cur, b)
    if box[5] > cur + 250.0:
        ranges.append((cur, box[5]))
    return ranges, top, internal


def pad_top(clear, box):
    cx, cy = (box[0] + box[1]) / 2, (box[2] + box[3]) / 2
    hw, hd = (box[1] - box[0]) / 2, (box[3] - box[2]) / 2
    pts = [(cx - hw - 400.0, cy), (cx + hw + 400.0, cy),
           (cx, cy - hd - 400.0), (cx, cy + hd + 400.0)]
    got = []
    for px, py in pts:
        if not (AREA[0] < px < AREA[1] and AREA[2] < py < AREA[3]):
            continue
        try:
            z = clear.ground(px, py)
        except Exception:  # noqa: BLE001
            z = None
        if z is not None:
            got.append(z)
    if got:
        return min(got)
    return DP.NEON_SLAB_Z


# ------------------------------------------------------------------ facades
def emit_face(B, M, rng, x0, x1, y0, y1, z0, z1, ground_floor):
    """Curtain glass + slab bands + neon on one axis-aligned face run.

    One axis of the run is degenerate (x0 == x1 on a +-x face, y0 == y1 on a
    +-y face); the glass sits GLASS_OFF..GLASS_OFF + GLASS_DEP outside it.
    """
    along_x = (x1 - x0) >= (y1 - y0)
    n = max(1, int(round((z1 - z0) / FH)))
    fh = (z1 - z0) / n
    for i in range(n):
        fz0, fz1 = z0 + i * fh, z0 + (i + 1) * fh
        segs = face_segments(x0, x1) if along_x else face_segments(y0, y1)
        for s0, s1 in segs:
            if i == 0 and ground_floor:
                key = "warmglass" if rng.random() < 0.5 else "shopglass"
            else:
                key = pick_glass(rng)
            mat = M[key]
            if along_x:
                B.box("glass", mat, s0, s1, y0 + GLASS_OFF, y0 + GLASS_OFF + GLASS_DEP,
                      fz0, fz1, shadow=False)
            else:
                B.box("glass", mat, x0 + GLASS_OFF, x0 + GLASS_OFF + GLASS_DEP, s0, s1,
                      fz0, fz1, shadow=False)
        # white slab band at this floor line + neon tucked under it (skip the bottom line)
        if i > 0:
            fz = z0 + i * fh
            if along_x:
                B.box("band", M["white"], x0, x1, y0 + BAND_OFF0, y0 + BAND_OFF1, fz - BAND_H / 2, fz + BAND_H / 2)
                B.box("neon", M["neon"], x0, x1, y0 + NEON_OFF0, y0 + NEON_OFF1,
                      fz - BAND_H / 2 - NEON_H, fz - BAND_H / 2, shadow=False)
            else:
                B.box("band", M["white"], x0 + BAND_OFF0, x0 + BAND_OFF1, y0, y1,
                      fz - BAND_H / 2, fz + BAND_H / 2)
                B.box("neon", M["neon"], x0 + NEON_OFF0, x0 + NEON_OFF1, y0, y1,
                      fz - BAND_H / 2 - NEON_H, fz - BAND_H / 2, shadow=False)


def emit_mullions(B, M, x0, x1, y0, y1, z0, z1):
    if (x1 - x0) >= (y1 - y0):
        p = x0 + 75.0
        while p < x1 - 20.0:
            B.box("mullion", M["black"], p - MULL_W / 2, p + MULL_W / 2, y0 + MULL_OFF0, y0 + MULL_OFF1, z0, z1)
            p += MULL_EVERY
    else:
        p = y0 + 75.0
        while p < y1 - 20.0:
            B.box("mullion", M["black"], x0 + MULL_OFF0, x0 + MULL_OFF1, p - MULL_W / 2, p + MULL_W / 2, z0, z1)


def emit_corners(B, M, x0, x1, y0, y1, z0, z1):
    for cx, cy, sx, sy in ((x0, y0, -1, -1), (x0, y1, -1, 1), (x1, y0, 1, -1), (x1, y1, 1, 1)):
        B.box("fin", M["white"], min(cx, cx + sx * FIN_W), max(cx, cx + sx * FIN_W),
              min(cy, cy + sy * FIN_W), max(cy, cy + sy * FIN_W), z0, z1)
        B.box("finneon", M["neon"], min(cx + sx * (FIN_W - 4.0), cx + sx * (FIN_W + 6.0)),
              max(cx + sx * (FIN_W - 4.0), cx + sx * (FIN_W + 6.0)),
              min(cy + sy * (FIN_W - 4.0), cy + sy * (FIN_W + 6.0)),
              max(cy + sy * (FIN_W - 4.0), cy + sy * (FIN_W + 6.0)), z0, z1, shadow=False)


def clear_of_group(box, siblings, skip_box):
    for _lab, o in siblings:
        if o == skip_box:
            continue
        if boxes_overlap(box, o):
            return False
    return True


def emit_balconies(B, M, clear, siblings, box, z0, z1):
    x0, x1, y0, y1 = box[0], box[1], box[2], box[3]
    if min(x1 - x0, y1 - y0) < 1400.0 or z1 - z0 < 3000.0:
        return 0
    # (run axis, fixed face coordinate, outward sign): a balcony row on every face
    faces = ((y0, y1, x0, -1.0, False), (y0, y1, x1, 1.0, False),
             (x0, x1, y0, -1.0, True), (x0, x1, y1, 1.0, True))
    made = 0
    z = z0 + BALC_EVERY
    while z < z1 - 400.0:
        for a0, a1, f, sgn, along_x in faces:
            if a1 - a0 < 1400.0:
                continue
            for s0, s1 in face_segments(a0 + 100.0, a1 - 100.0):
                if s1 - s0 < 300.0:
                    continue
                if along_x:
                    f0, f1 = (f, f + BALC_D) if sgn > 0 else (f - BALC_D, f)
                    slab = (s0, s1, f0, f1, z, z + 36.0)
                else:
                    f0, f1 = (f, f + BALC_D) if sgn > 0 else (f - BALC_D, f)
                    slab = (f0, f1, s0, s1, z, z + 36.0)
                if not clear_of_group(slab, siblings, box):
                    continue
                if not clear.is_clear(slab[0], slab[1], slab[2], slab[3], slab[4], slab[5],
                                      margin=0.0, what="balcony"):
                    continue
                clear.claim(slab[0], slab[1], slab[2], slab[3], slab[4], slab[5])
                if along_x:
                    B.box("balc", M["white"], s0, s1, f0, f1, z, z + 36.0)
                    B.box("balcrail", M["glass"], s0, s1, f1 - 6.0 if sgn > 0 else f0,
                          f1 if sgn > 0 else f0 + 6.0, z + 36.0, z + 36.0 + RAIL_H, shadow=False)
                    B.box("balccap", M["steel"], s0, s1, f1 - 8.0 if sgn > 0 else f0,
                          f1 + 2.0 if sgn > 0 else f0 + 8.0,
                          z + 36.0 + RAIL_H, z + 36.0 + RAIL_H + 6.0)
                else:
                    B.box("balc", M["white"], f0, f1, s0, s1, z, z + 36.0)
                    B.box("balcrail", M["glass"], f1 - 6.0 if sgn > 0 else f0,
                          f1 if sgn > 0 else f0 + 6.0, s0, s1, z + 36.0, z + 36.0 + RAIL_H, shadow=False)
                    B.box("balccap", M["steel"], f1 - 8.0 if sgn > 0 else f0,
                          f1 + 2.0 if sgn > 0 else f0 + 8.0, s0, s1,
                          z + 36.0 + RAIL_H, z + 36.0 + RAIL_H + 6.0)
                made += 1
        z += BALC_EVERY
    return made


def emit_round_roof(B, M, cx, cy, r, roof_top):
    """A faceted deck disc, glass parapet ring and steel cap on a round tower."""
    facets = 20
    z0 = roof_top
    hw = max(100.0, r - 40.0)
    B.box("roofdeck", M["membrane"], cx - hw, cx + hw, cy - hw, cy + hw, z0, z0 + DECK_T)
    for f in range(facets):
        am = 2.0 * math.pi * (f + 0.5) / facets
        chord = 2.0 * (r - 70.0) * math.sin(math.pi / facets) + 60.0
        px, py = cx + (r - 70.0) * math.cos(am), cy + (r - 70.0) * math.sin(am)
        B._put("roofdeck", CUBE, M["membrane"], px, py, z0 + DECK_T / 2, math.degrees(am) + 90.0,
               chord / 100.0, 1.2, DECK_T / 100.0, True)
    z1 = z0 + DECK_T
    for f in range(facets):
        am = 2.0 * math.pi * (f + 0.5) / facets
        chord = 2.0 * (r - 70.0) * math.sin(math.pi / facets) + 2.0
        px, py = cx + (r - 70.0) * math.cos(am), cy + (r - 70.0) * math.sin(am)
        B._put("parapet", CUBE, M["glass"], px, py, z1 + PARA_H / 2, math.degrees(am) + 90.0,
               chord / 100.0, 0.06, PARA_H / 100.0, False)
        B._put("parcap", CUBE, M["lightmetal"], px, py, z1 + PARA_H + 3.0, math.degrees(am) + 90.0,
               chord / 100.0, 0.10, 0.06, True)


def emit_canopy(B, M, clear, siblings, box, padtop):
    """A lit entry portal with a canopy on every wide face."""
    x0, x1, y0, y1 = box[0], box[1], box[2], box[3]
    made = 0
    for horiz, f0, f1, g0, sgn in ((True, x0, x1, y0, -1.0), (True, x0, x1, y1, 1.0),
                                  (False, y0, y1, x0, -1.0), (False, y0, y1, x1, 1.0)):
        if f1 - f0 < 1200.0:
            continue
        cw = min(800.0, (f1 - f0) / 3.0)
        cc = (f0 + f1) / 2
        cz0, cz1 = padtop + 420.0, padtop + 442.0
        if horiz:
            c0, c1 = (g0, g0 + 200.0) if sgn > 0 else (g0 - 200.0, g0)
            can = (cc - cw / 2, cc + cw / 2, c0, c1, cz0, cz1)
            edge = (cc - cw / 2, cc + cw / 2,
                    c1 - 8.0 if sgn > 0 else c0, c1 if sgn > 0 else c0 + 8.0)
        else:
            c0, c1 = (g0, g0 + 200.0) if sgn > 0 else (g0 - 200.0, g0)
            can = (c0, c1, cc - cw / 2, cc + cw / 2, cz0, cz1)
            edge = (c1 - 8.0 if sgn > 0 else c0, c1 if sgn > 0 else c0 + 8.0,
                    cc - cw / 2, cc + cw / 2)
        if not clear_of_group(can, siblings, box):
            continue
        if not clear.is_clear(can[0], can[1], can[2], can[3], can[4], can[5], margin=0.0, what="canopy"):
            continue
        clear.claim(can[0], can[1], can[2], can[3], can[4], can[5])
        B.box("canopy", M["white"], can[0], can[1], can[2], can[3], can[4], can[5])
        B.box("canopyglow", M["soffit"], can[0] + 10.0, can[1] - 10.0, can[2] + 10.0, can[3] - 10.0,
              can[4] - 1.4, can[4], shadow=False)
        B.box("canopyedge", M["neon"], edge[0], edge[1], edge[2], edge[3], can[5], can[5] + 8.0,
              shadow=False)
        made += 1
    return made


def emit_roof(B, M, box, roof_top):
    x0, x1, y0, y1 = box[0], box[1], box[2], box[3]
    B.box("roofdeck", M["membrane"], x0 + 15.0, x1 - 15.0, y0 + 15.0, y1 - 15.0, roof_top, roof_top + DECK_T)
    z0 = roof_top + DECK_T
    B.box("parapet", M["glass"], x0 + PARA_IN, x1 - PARA_IN, y0 + PARA_IN, y0 + PARA_IN + 6.0, z0, z0 + PARA_H,
          shadow=False)
    B.box("parapet", M["glass"], x0 + PARA_IN, x1 - PARA_IN, y1 - PARA_IN - 6.0, y1 - PARA_IN, z0, z0 + PARA_H,
          shadow=False)
    B.box("parapet", M["glass"], x0 + PARA_IN, x0 + PARA_IN + 6.0, y0 + PARA_IN, y1 - PARA_IN, z0, z0 + PARA_H,
          shadow=False)
    B.box("parapet", M["glass"], x1 - PARA_IN - 6.0, x1 - PARA_IN, y0 + PARA_IN, y1 - PARA_IN, z0, z0 + PARA_H,
          shadow=False)
    B.box("parcap", M["lightmetal"], x0 + PARA_IN - 2.0, x1 - PARA_IN + 2.0, y0 + PARA_IN - 2.0, y0 + PARA_IN + 8.0,
          z0 + PARA_H, z0 + PARA_H + 6.0)
    B.box("parcap", M["lightmetal"], x0 + PARA_IN - 2.0, x1 - PARA_IN + 2.0, y1 - PARA_IN - 8.0, y1 - PARA_IN + 2.0,
          z0 + PARA_H, z0 + PARA_H + 6.0)
    B.box("parcap", M["lightmetal"], x0 + PARA_IN - 2.0, x0 + PARA_IN + 8.0, y0 + PARA_IN, y1 - PARA_IN,
          z0 + PARA_H, z0 + PARA_H + 6.0)
    B.box("parcap", M["lightmetal"], x1 - PARA_IN - 8.0, x1 - PARA_IN + 2.0, y0 + PARA_IN, y1 - PARA_IN,
          z0 + PARA_H, z0 + PARA_H + 6.0)


def emit_round(B, M, rng, cx, cy, r, z0, z1, neon_mat):
    """Faceted curtain glass round a cylinder tower: 20 facets of glass with fins."""
    n = max(1, int(round((z1 - z0) / FH)))
    fh = (z1 - z0) / n
    facets = 20
    for i in range(n):
        fz0, fz1 = z0 + i * fh, z0 + (i + 1) * fh
        for f in range(facets):
            a0 = 2.0 * math.pi * f / facets
            a1 = 2.0 * math.pi * (f + 1) / facets
            am = (a0 + a1) / 2
            chord = 2.0 * (r + GLASS_OFF + GLASS_DEP / 2) * math.sin(math.pi / facets)
            px, py = cx + (r + GLASS_OFF + GLASS_DEP / 2) * math.cos(am), cy + (r + GLASS_OFF + GLASS_DEP / 2) * math.sin(am)
            yaw = math.degrees(am) + 90.0
            key = pick_glass(rng)
            B._put("glass", CUBE, M[key], px, py, (fz0 + fz1) / 2, yaw, chord / 100.0, GLASS_DEP / 100.0,
                   (fz1 - fz0) / 100.0, False)
            if f % 2 == 0:
                fx, fy = cx + (r + 14.0) * math.cos(a0), cy + (r + 14.0) * math.sin(a0)
                B._put("mullion", CUBE, M["black"], fx, fy, (fz0 + fz1) / 2, math.degrees(a0) + 90.0,
                       0.12, 0.18, (fz1 - fz0) / 100.0, True)
        if i > 0:
            fz = z0 + i * fh
            for f in range(facets):
                am = 2.0 * math.pi * (f + 0.5) / facets
                chord = 2.0 * (r + 18.0) * math.sin(math.pi / facets) + 4.0
                px, py = cx + (r + 18.0) * math.cos(am), cy + (r + 18.0) * math.sin(am)
                B._put("band", CUBE, M["white"], px, py, fz, math.degrees(am) + 90.0,
                       chord / 100.0, 0.16, BAND_H / 100.0, True)
    # crown ring in neon
    for f in range(facets):
        am = 2.0 * math.pi * (f + 0.5) / facets
        chord = 2.0 * (r + 28.0) * math.sin(math.pi / facets) + 2.0
        px, py = cx + (r + 28.0) * math.cos(am), cy + (r + 28.0) * math.sin(am)
        B._put("neon", CUBE, neon_mat, px, py, z1 - 30.0, math.degrees(am) + 90.0,
               chord / 100.0, 0.06, NEON_H / 100.0, False)


# ------------------------------------------------------------------ run
def run():
    M = make_materials()
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log("destroyed %d old %s* actors (only my own)" % (len(gone), P))
    first_run = not gone

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    targets, allboxes = find_targets()
    log("visible old east-pad tower parts: %d" % len(targets))
    if first_run and not targets:
        log("first run and no visible bay_b1000-bay_b1022 parts in the pad rect: "
            "job 42 already hid them or they never stood here; nothing to reclad")
    groups = allboxes

    B = Batch()
    for k, label, kind, box, _mat in targets:
        try:
            clad_one(B, clear, M, groups, k, label, kind, box)
        except Exception as e:  # noqa: BLE001
            log("FAILED on %s: %s\n%s" % (label, e, traceback.format_exc()[-1500:]))
    B.flush()
    log("built: %s" % (", ".join("%s %d" % kv for kv in sorted(STATS.items())) or "nothing"))
    log("skipped %d spots that were not clear" % clear.skipped)
    return B


def clad_one(B, clear, M, groups, k, label, kind, box):
    siblings = groups.get(k, [])
    # drop this building's own boxes so the shell check sees neighbours, not itself
    dropped = []
    for i, (b, who) in enumerate(clear.boxes):
        if b is not None and who.startswith("bay_b%d_" % k):
            dropped.append((i, b, who))
            clear.boxes[i] = (None, who)
    try:
        padtop = pad_top(clear, box)
        ranges, roof_top, internal = clad_ranges(padtop, box, siblings)
        w, d = box[1] - box[0], box[3] - box[2]
        if min(w, d) < 400.0:
            log("skip %s: footprint %.0f x %.0f too small to reclad" % (label, w, d))
            stat("skipped_small")
            return
        if not ranges:
            log("skip %s: no exposed wall above pad %.0f" % (label, padtop))
            stat("skipped_buried")
            return
        if roof_top <= ranges[0][0] + 200.0:
            log("skip %s: nothing exposed above %.0f" % (label, ranges[0][0]))
            stat("skipped_buried")
            return
        start = ranges[0][0]
        # check only: no claim, so nested tiers above this one's shell still pass
        # their own check (balconies and canopies, which reach past the shell,
        # get their own check plus a claim each)
        shell = (box[0] - SHELL_GROW, box[1] + SHELL_GROW, box[2] - SHELL_GROW, box[3] + SHELL_GROW,
                 start, max(box[5], roof_top) + TOP_EXTRA)
        if not clear.is_clear(shell[0], shell[1], shell[2], shell[3], shell[4], shell[5],
                              margin=0.0, what="shell " + label):
            stat("skipped_blocked")
            return
        rng = random.Random(1000 + k)
        neon = "neon_teal" if rng.random() < 0.5 else "neon_pink"
        M = dict(M)
        M["neon"] = M[neon]
        x0, x1, y0, y1 = box[0], box[1], box[2], box[3]
        gf = start < padtop + 200.0
        h = sum(b - a for a, b in ranges)
        if kind == "round":
            r = min(w, d) / 2
            for a, b in ranges:
                emit_round(B, M, rng, (x0 + x1) / 2, (y0 + y1) / 2, r, a, b, M[neon])
            stat("towers_round")
        else:
            low = h < 1500.0
            for a, b in ranges:
                emit_face(B, M, rng, x0, x1, y0, y0, a, b, gf and a == start)
                emit_face(B, M, rng, x0, x1, y1, y1, a, b, gf and a == start)
                emit_face(B, M, rng, x0, x0, y0, y1, a, b, gf and a == start)
                emit_face(B, M, rng, x1, x1, y0, y1, a, b, gf and a == start)
            emit_mullions(B, M, x0, x1, y0, y0, start, box[5])
            emit_mullions(B, M, x0, x1, y1, y1, start, box[5])
            emit_mullions(B, M, x0, x0, y0, y1, start, box[5])
            emit_mullions(B, M, x1, x1, y0, y1, start, box[5])
            if not low:
                emit_corners(B, M, x0, x1, y0, y1, start, box[5])
            stat("towers_low" if low else "towers_box")
        nb = emit_balconies(B, M, clear, siblings, box, start, box[5]) if kind != "round" else 0
        nc = emit_canopy(B, M, clear, siblings, box, padtop) if kind != "round" else 0
        if internal:
            stat("roofs_internal")
        elif kind == "round":
            emit_round_roof(B, M, (x0 + x1) / 2, (y0 + y1) / 2, r, roof_top)
            stat("roofs_round")
        else:
            emit_roof(B, M, box, roof_top)
            stat("roofs_box")
        stat("balconies", nb)
        stat("canopies", nc)
        log("reclad %s (%.0f x %.0f, z %.0f..%.0f from pad %.0f): %s, %d balconies, %d canopies"
            % (label, w, d, start, box[5], padtop, neon.replace("neon_", ""), nb, nc))
    finally:
        for i, b, who in dropped:
            clear.boxes[i] = (b, who)


if unreal is not None:
    try:
        run()
    except Exception as e:  # noqa: BLE001
        log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
    try:
        with open(LOG_PATH, "w", encoding="utf-8") as _f:
            _f.write("\n".join(L))
    except Exception:  # noqa: BLE001
        pass
