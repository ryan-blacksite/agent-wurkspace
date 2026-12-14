"""fix_hills_pad_plinths: stone plinths under the Paradise venue pads on the bay hills (job 1140).

SWARM.md job table, row 1140, word for word:
"| 1140 | `fix_hills_pad_plinths` | Bay hills (medium). Where: every Paradise venue pad on the bay hills:
x -3000..26000, y 42000..72000; x 32000..66000, y -32000..24000. Wrong: the white pads stick out of the
slope with the downhill side hanging in the air and an open underside. Do: under each pad add a
stone-clad plinth under your prefix from 5 cm below the pad underside down to 50 cm below the lowest
ground under it, on all four sides, with a planted bank at the foot. Done: from (2000, 42000, 4000)
looking yaw 55 no pad shows daylight or an open underside beneath it. Add-only, own prefix (RULES.md):
never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear`
and stand pieces on `clear.ground()`. | `fhppx_` | `City/Fix/Hills/Plinths` |  | open |"

What it builds and where (found at run time, nothing guessed in advance): for every flat pad that a
Paradise venue (any actor in a City/Paradise folder) left hanging over a slope inside the two bay-hill
boxes above, a stone-clad plinth under the pad:
- the plinth runs the pad's whole footprint: its top 5 cm under the pad underside, its bottom 50 cm
  below the lowest traced ground under the pad (never above, so it always reaches the ground);
- it is built as one solid stone block when the whole volume is clear, else as four perimeter walls
  (80 cm thick) so the pad is closed on all four sides even where furniture or planting sits under
  part of it; each wall segment is checked on its own and any blocked segment is skipped and logged;
- a footing course (60 cm tall, 12 cm proud) runs along the foot of every wall that stands clear;
- a planted bank (real SM_ext_shrub / SM_Terrx_Bush shrubs, instanced) rings the foot on every side
  where the plinth face is exposed, standing on the traced ground.

How a pad is recognised: a static mesh (or one instance of an instanced mesh) in a City/Paradise
folder, 5..250 cm thick, at least 5 m across both ways, whose plan rect lies inside one of the two
boxes, whose material is not water, and which hangs: the ground under a good part of it is at least
60 cm below its underside while the ground still reaches it somewhere (so roofs over a floor, pool
water, plazas lying flat on the ground and decks stacked on a building are not taken for pads).
Pads sharing an edge or a stack are grouped and get one plinth. Ground is always the traced ground
(`clear.ground`), never a guessed height; every plinth box is checked with
`city_clear.Clearance.is_clear` and claimed after it is placed.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with fhppx_, and nothing
  else. It never moves, hides, re-materials, rescales or deletes anything it did not make.
- Own materials only: M_Fhppx_Stone and M_Fhppx_StoneDark are made (or refreshed) in
  /Game/City/Fix/Hills/Plinths. No shared material is edited.
- Units are centimetres, z is up. No two surfaces share a height over the same ground (the plinth
  top stops 5 cm under the pad, wall segments butt, the footing nests inside the wall).
- No save, no delete of anything foreign, no shell calls. The log is written next to the script.

Run in the live editor (PC session only):
    py "Scripts/fix_hills_pad_plinths.py"
Log: fix_hills_pad_plinths.txt next to this script. Safe to re-run: same pads, same pieces.
"""
import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else None
if HERE and HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "fhppx_"
FOLDER = "City/Fix/Hills/Plinths"
GAME = "/Game/City/Fix/Hills/Plinths"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt" if "__file__" in globals() else None

CUBE = "/Engine/BasicShapes/Cube"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
BUSH1 = "/Game/Bay/TerrainDetail/SM_Terrx_Bush1"
BUSH2 = "/Game/Bay/TerrainDetail/SM_Terrx_Bush2"

WZ = -3750.0                    # bay water surface (tower_city_bay.WZ)
AREAS = (                       # the two bay-hill boxes of the row: x0, x1, y0, y1
    (-3000.0, 26000.0, 42000.0, 72000.0),
    (32000.0, 66000.0, -32000.0, 24000.0),
)
PARADISE = "city/paradise"       # every par_* script's folder root

PAD_MIN_H = 5.0                 # a pad slab is at least this thick, cm
PAD_MAX_H = 250.0              # ... and at most this thick (a whole building is not a pad)
PAD_MIN_SPAN = 500.0            # ... and at least 5 m across both ways
MERGE_GAP = 10.0                # pad pieces this close in plan (and 60 cm in z) are one pad
MERGE_Z = 60.0
SAMPLE_STEP = 400.0              # ground sample spacing under a pad, cm
HANG_MIN = 60.0                 # open underside: ground at least this far under the pad somewhere
HANG_FRAC = 0.2                 # ... under at least this share of the ground samples
CONTACT_MAX = 150.0             # ground comes within this of the pad underside somewhere (uphill side)
TOP_MAX = 400.0                 # pad top is at most this far above that contact ground (not a roof)
MAX_PLINTH_H = 6000.0           # taller than this is a tower or a sky deck, not a hillside plinth: skip and log
WALL_T = 80.0                   # plinth wall thickness, cm
SEG_MAX = 400.0                 # wall segment length checked/placed at a time, cm
FOOT_H = 60.0                   # footing course height, cm
FOOT_OUT = 12.0                 # footing course proud of the wall, cm
BANK_OFFS = (140.0, 360.0)       # planted bank rows, cm outside the pad edge
BANK_STEP = 250.0              # spacing along a side, cm
BANK_MAX_H = 180.0             # plant check height, cm

L = []
CNT = {}
MAT = {}

SHRUB_PATHS = {"bank_shrub": SHRUB, "bank_bush1": BUSH1, "bank_bush2": BUSH2}


def log(msg):
    L.append(str(msg))
    print("[fhppx] " + str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


# ------------------------------------------------------------------ materials
_pos = [0]


def _node(mat, cls):
    _pos[0] += 1
    return mel.create_material_expression(mat, cls, -1200 + (_pos[0] % 10) * 140, (_pos[0] // 10) * 120)


def _const3(mat, rgb):
    e = _node(mat, unreal.MaterialExpressionConstant3Vector)
    e.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    return e


def _const(mat, value):
    e = _node(mat, unreal.MaterialExpressionConstant)
    e.set_editor_property("r", float(value))
    return e


def make_mat(name, rgb, rough=0.8, metal=0.0):
    """A flat material in this job's folder, loaded if it exists."""
    path = "%s/%s" % (GAME, name)
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log("material %s: used_with_instanced_static_meshes not set (%s)" % (name, ex))
    mel.connect_material_property(_const3(m, rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    mel.recompile_material(m)
    return m


def build_materials():
    MAT["stone"] = make_mat("M_Fhppx_Stone", (0.66, 0.63, 0.57), rough=0.92)
    MAT["stone_dark"] = make_mat("M_Fhppx_StoneDark", (0.42, 0.40, 0.36), rough=0.94)
    bump("materials_made", 2)
    log("materials: 2 made in %s (M_Fhppx_Stone, M_Fhppx_StoneDark)" % GAME)


# ------------------------------------------------------------------ spawning
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError("mesh for %s did not load" % label)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
        so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    for m_ in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if m_ is not None:
            try:
                mel.set_base_material_usage(m_.get_base_material(),
                                            unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as ex:  # noqa: BLE001
                log("material %s: instanced usage not set (%s)" % (m_.get_name(), ex))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by part key (one mesh + one material per key) and flushes to ISM actors."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        e = self.q.setdefault(key, [mesh, mat, [], shadow])
        if e[0] != mesh:
            raise ValueError("fhppx part %s mixes meshes" % key)
        if e[1] is not mat:
            raise ValueError("fhppx part %s mixes materials" % key)
        e[2].append(t)

    def flush(self):
        actors = instances = 0
        for key in sorted(self.q):
            mesh, mat, ts, shadow = self.q[key]
            if not ts:
                continue
            ism_actor(P + key, mesh, mat, ts, shadow)
            actors += 1
            instances += len(ts)
            log("actor %s%s: %d instances" % (P, key, len(ts)))
        self.q = {}
        return actors, instances


# ------------------------------------------------------------------ the pad scan
def in_areas(box):
    for (ax0, ax1, ay0, ay1) in AREAS:
        if ax0 <= box[0] and box[1] <= ax1 and ay0 <= box[2] and box[3] <= ay1:
            return True
    return False


def component_boxes(c):
    """World (x0, x1, y0, y1, z0, z1) boxes of one static mesh component, one per ISM instance."""
    sm = c.static_mesh
    out = []
    if sm is None:
        return out
    if isinstance(c, unreal.InstancedStaticMeshComponent):
        bb = sm.get_bounding_box()
        lo, hi = bb.min, bb.max
        corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
        for i in range(c.get_instance_count()):
            t = c.get_instance_transform(i, True)
            pts = [t.transform_location(p) for p in corners]
            out.append((min(p.x for p in pts), max(p.x for p in pts),
                        min(p.y for p in pts), max(p.y for p in pts),
                        min(p.z for p in pts), max(p.z for p in pts)))
    else:
        o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
        if e.x < 1.0 or e.y < 1.0 or e.z < 1.0:
            return out
        out.append((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z))
    return out


def mat_names(c):
    names = []
    try:
        for k in range(len(c.get_materials())):
            m = c.get_material(k)
            if m is not None:
                names.append(m.get_name())
    except Exception:  # noqa: BLE001
        pass
    return " ".join(names).lower()


def scan_pads():
    """Every flat, pad-sized Paradise piece inside the two boxes: (box, label, material names)."""
    pads = []
    acts = 0
    for a in eas.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(P):
            continue
        fp = str(a.get_folder_path()).strip("/").lower()
        if not (fp == PARADISE or fp.startswith(PARADISE + "/")):
            continue
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if not comps:
            continue
        acts += 1
        for c in comps:
            if not c.is_visible():
                continue
            mn = mat_names(c)
            if "water" in mn:          # pool and lagoon sheets are not pads
                continue
            for box in component_boxes(c):
                h = box[5] - box[4]
                if h < PAD_MIN_H or h > PAD_MAX_H:
                    continue
                if min(box[1] - box[0], box[3] - box[2]) < PAD_MIN_SPAN:
                    continue
                if not in_areas(box):
                    continue
                pads.append((box, label, mn))
    log("pad scan: %d Paradise actors read, %d flat pad-sized pieces inside the two bay-hill boxes"
        % (acts, len(pads)))
    return pads


def group_pads(pads):
    """Union pad pieces that touch in plan and stack in z into one pad."""
    n = len(pads)
    par = list(range(n))

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i

    for i in range(n):
        a = pads[i][0]
        for j in range(i + 1, n):
            b = pads[j][0]
            if (a[0] - MERGE_GAP < b[1] and b[0] - MERGE_GAP < a[1]
                    and a[2] - MERGE_GAP < b[3] and b[2] - MERGE_GAP < a[3]
                    and a[4] - MERGE_Z <= b[5] and b[4] - MERGE_Z <= a[5]):
                ri, rj = find(i), find(j)
                if ri != rj:
                    par[ri] = rj
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    return list(groups.values())


def pad_at(pads, x, y, z, skip):
    """Label of a scanned pad piece covering (x, y) at height z, or None."""
    for i, (b, lab, _m) in enumerate(pads):
        if i in skip:
            continue
        if b[0] - 5.0 <= x <= b[1] + 5.0 and b[2] - 5.0 <= y <= b[3] + 5.0 and b[4] - 30.0 <= z <= b[5] + 30.0:
            return lab
    return None


def frange(a, b, step):
    n = max(1, int(math.ceil((b - a) / step)))
    return [a + (b - a) * k / n for k in range(n + 1)]


def analyse(clear, pads, idxs):
    """(rect, pad underside, pad top, lowest ground) for a pad that hangs, else None (logged)."""
    skip = set(idxs)
    x0 = min(pads[i][0][0] for i in idxs)
    x1 = max(pads[i][0][1] for i in idxs)
    y0 = min(pads[i][0][2] for i in idxs)
    y1 = max(pads[i][0][3] for i in idxs)
    z0 = min(pads[i][0][4] for i in idxs)
    z1 = max(pads[i][0][5] for i in idxs)
    where = "pad at x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f (%s)" % (
        x0, x1, y0, y1, z0, z1, pads[idxs[0]][1])
    # a pad-sized flat thing right under it: a roof over a floor, or a terrace over the terrace below
    for j, (b, _lab, _m) in enumerate(pads):
        if j in skip:
            continue
        if b[0] < x1 and x0 < b[1] and b[2] < y1 and y0 < b[3] and z0 - 600.0 < b[5] < z0 - 10.0:
            log("skip %s: another pad-sized piece sits %.0f cm under it" % (where, z0 - b[5]))
            return None
    step = max(SAMPLE_STEP, max(x1 - x0, y1 - y0) / 7.0)
    grounds = []
    water = on_pad = 0
    for x in frange(x0 + 40.0, x1 - 40.0, step):
        for y in frange(y0 + 40.0, y1 - 40.0, step):
            g = clear.ground(x, y, z0 - 2.0)
            if g is None:
                continue
            if g <= WZ + 25.0:
                water += 1
                continue
            if pad_at(pads, x, y, g, skip):
                on_pad += 1
                continue
            grounds.append(g)
    if water:
        log("skip %s: water under it (%d samples)" % (where, water))
        return None
    if len(grounds) < 4:
        log("skip %s: only %d ground samples under it (%d on other pads)" % (where, len(grounds), on_pad))
        return None
    gmin, gmax = min(grounds), max(grounds)
    hang = z0 - gmin
    over = sum(1 for g in grounds if z0 - g >= HANG_MIN)
    if hang < HANG_MIN or over < max(2, int(HANG_FRAC * len(grounds))):
        log("skip %s: not hanging (lowest ground %.0f, %d of %d samples hang)" % (where, gmin, over, len(grounds)))
        return None
    if hang > MAX_PLINTH_H:
        log("skip %s: hangs %.0f cm, taller than a plinth" % (where, hang))
        return None
    if gmin < WZ + 60.0:
        log("skip %s: lowest ground %.0f is at the water" % (where, gmin))
        return None
    # ground that still reaches the pad somewhere (the uphill side) - not a roof over a floor
    ring = []
    for f in (0.2, 0.5, 0.8):
        x = x0 + (x1 - x0) * f
        y = y0 + (y1 - y0) * f
        for (rx, ry) in ((x, y0 - 120.0), (x, y1 + 120.0), (x0 - 120.0, y), (x1 + 120.0, y)):
            g = clear.ground(rx, ry, z1 + 5000.0)
            if g is None or g <= WZ + 25.0 or pad_at(pads, rx, ry, g, skip):
                continue
            ring.append(g)
    contact = max([gmax] + ring)
    if contact < z0 - CONTACT_MAX:
        log("skip %s: ground never reaches it (highest ground %.0f, pad underside %.0f) - a roof or deck"
            % (where, contact, z0))
        return None
    if z1 - contact > TOP_MAX:
        log("skip %s: pad top %.0f cm over the ground (a floor, not a pad)" % (where, z1 - contact))
        return None
    log("pad: x %.0f..%.0f y %.0f..%.0f, underside %.0f, ground %.0f..%.0f, hangs %.0f cm (%d/%d samples)"
        % (x0, x1, y0, y1, z0, gmin, gmax, hang, over, len(grounds)))
    return (x0, x1, y0, y1), z0, z1, gmin


# ------------------------------------------------------------------ the plinth
def build_plinth(bt, clear, pads, idxs, rect, z0, z1, gmin):
    """Plinth under one pad. Returns the number of wall segments placed."""
    skip = set(idxs)
    x0, x1, y0, y1 = rect
    bottom = gmin - 50.0
    top = z0 - 5.0
    if top - bottom < 20.0:
        log("skip plinth x %.0f..%.0f y %.0f..%.0f: only %.0f cm tall" % (x0, x1, y0, y1, top - bottom))
        return 0
    if clear.is_clear(x0, x1, y0, y1, bottom, top - 1.0, margin=5.0, what="solid plinth"):
        cxm, cym, h = (x0 + x1) / 2.0, (y0 + y1) / 2.0, top - bottom
        bt.add("plinth_stone", CUBE, MAT["stone"],
               xform(cxm, cym, bottom + h / 2.0, sx=(x1 - x0) / 100.0, sy=(y1 - y0) / 100.0, sz=h / 100.0))
        clear.claim(x0, x1, y0, y1, bottom, top)
        bump("plinth_solid")
        log("plinth (solid) x %.0f..%.0f y %.0f..%.0f: %.0f cm (%.0f..%.0f)" % (x0, x1, y0, y1, h, bottom, top))
        bank(bt, clear, pads, skip, x0, x1, y0, y1, z0)
        return 1
    log("plinth x %.0f..%.0f y %.0f..%.0f: the solid block is not clear, building four walls"
        % (x0, x1, y0, y1))
    walls = (
        ("w", x0, x0 + WALL_T, y0, y1),
        ("e", x1 - WALL_T, x1, y0, y1),
        ("s", x0 + WALL_T, x1 - WALL_T, y0, y0 + WALL_T),
        ("n", x0 + WALL_T, x1 - WALL_T, y1 - WALL_T, y1),
    )
    placed = 0
    for name, wx0, wx1, wy0, wy1 in walls:
        along_x = (wx1 - wx0) >= (wy1 - wy0)
        length = (wx1 - wx0) if along_x else (wy1 - wy0)
        nseg = max(1, int(math.ceil(length / SEG_MAX)))
        for k in range(nseg):
            if along_x:
                sx0 = wx0 + (wx1 - wx0) * k / nseg
                sx1 = wx0 + (wx1 - wx0) * (k + 1) / nseg
                sy0, sy1 = wy0, wy1
            else:
                sy0 = wy0 + (wy1 - wy0) * k / nseg
                sy1 = wy0 + (wy1 - wy0) * (k + 1) / nseg
                sx0, sx1 = wx0, wx1
            seg_bottom = bottom
            blocked = False
            for j, (b, _lab, _m) in enumerate(pads):
                if j in skip:
                    continue
                if not (b[0] < sx1 and sx0 < b[1] and b[2] < sy1 and sy0 < b[3]):
                    continue
                if b[5] <= seg_bottom or b[4] >= top - 20.0:
                    continue
                if b[5] <= top - 40.0:
                    seg_bottom = max(seg_bottom, b[5] + 2.0)
                else:
                    blocked = True
                    break
            if blocked:
                log("skip plinth wall %s seg %d: a pad-sized piece crosses it" % (name, k))
                bump("wall_segments_skipped")
                continue
            what = "plinth wall %s seg %d" % (name, k)
            if not clear.is_clear(sx0, sx1, sy0, sy1, seg_bottom, top - 1.0, margin=8.0, what=what):
                bump("wall_segments_skipped")
                continue
            h = top - seg_bottom
            bt.add("plinth_stone", CUBE, MAT["stone"],
                   xform((sx0 + sx1) / 2.0, (sy0 + sy1) / 2.0, seg_bottom + h / 2.0,
                         sx=(sx1 - sx0) / 100.0, sy=(sy1 - sy0) / 100.0, sz=h / 100.0))
            placed += 1
            bump("wall_segments")
            # footing course, proud of the wall, nested into it (no coplanar faces)
            fx0, fx1 = sx0 - FOOT_OUT, sx1 + FOOT_OUT
            fy0, fy1 = sy0 - FOOT_OUT, sy1 + FOOT_OUT
            if clear.is_clear(fx0, fx1, fy0, fy1, seg_bottom, seg_bottom + FOOT_H, margin=4.0,
                              what=what + " footing"):
                bt.add("plinth_footing", CUBE, MAT["stone_dark"],
                       xform((fx0 + fx1) / 2.0, (fy0 + fy1) / 2.0, seg_bottom + FOOT_H / 2.0,
                             sx=(fx1 - fx0) / 100.0, sy=(fy1 - fy0) / 100.0, sz=FOOT_H / 100.0))
                bump("footings")
    if placed:
        clear.claim(x0, x1, y0, y1, bottom, top)
        bank(bt, clear, pads, skip, x0, x1, y0, y1, z0)
    return placed


def bank(bt, clear, pads, skip, x0, x1, y0, y1, z0):
    """A planted bank at the foot: shrubs on the ground round the plinth where its face is exposed."""
    top = z0 - 5.0
    sides = (
        ("s", frange(x0 + 100.0, x1 - 100.0, BANK_STEP), lambda v, off: (v, y0 - off)),
        ("n", frange(x0 + 100.0, x1 - 100.0, BANK_STEP), lambda v, off: (v, y1 + off)),
        ("w", frange(y0 + 100.0, y1 - 100.0, BANK_STEP), lambda v, off: (x0 - off, v)),
        ("e", frange(y0 + 100.0, y1 - 100.0, BANK_STEP), lambda v, off: (x1 + off, v)),
    )
    for _name, vals, at in sides:
        for v in vals:
            for off in BANK_OFFS:
                x, y = at(v, off)
                g = clear.ground(x, y, z0 - 2.0)
                if g is None or g <= WZ + 30.0:
                    continue
                if g > top - 40.0:          # the plinth face is not exposed here
                    continue
                if pad_at(pads, x, y, g, skip):
                    continue
                if not clear.is_clear(x - 70.0, x + 70.0, y - 70.0, y + 70.0, g, g + BANK_MAX_H,
                                      margin=4.0, what="bank plant"):
                    continue
                r = random.Random(int(x) * 7919 + int(y) * 104729 + 13)
                k = r.random()
                key = "bank_shrub" if k < 0.55 else ("bank_bush1" if k < 0.8 else "bank_bush2")
                s = 0.8 + 0.5 * r.random()
                bt.add(key, SHRUB_PATHS[key], None, xform(x, y, g - 3.0, yaw=r.random() * 360.0, sx=s))
                bump("bank_plants")


# ------------------------------------------------------------------ run
def run():
    prior = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        eas.destroy_actor(a)
    log("destroyed %d old %s* actors (only %s* actors are ever destroyed; nothing else is touched)"
        % (len(prior), P, P))

    build_materials()

    # The bay hills lie partly inside city_clear's plan-only bay-water rectangles, so allow_water=True
    # (the par_hillside_villas_pools / channel_mansions precedent). The traced dry ground under each
    # pad is the real water guard: water samples skip a pad and no plinth foot goes near the water.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    pads = scan_pads()
    groups = group_pads(pads)
    log("pad groups: %d" % len(groups))

    bt = Batch()
    built = skipped = 0
    for idxs in groups:
        try:
            site = analyse(clear, pads, idxs)
            if site is None:
                skipped += 1
                continue
            rect, z0, z1, gmin = site
            n = build_plinth(bt, clear, pads, idxs, rect, z0, z1, gmin)
        except Exception:  # noqa: BLE001
            log("pad group at index %d: builder failed:\n%s" % (idxs[0], traceback.format_exc()[-1200:]))
            skipped += 1
            continue
        if n:
            built += 1
        else:
            skipped += 1
    actors, instances = bt.flush()
    bump("ism_actors", actors)
    bump("instances", instances)
    log("fix_hills_pad_plinths: %d plinths built, %d pad groups skipped; %d ISM actors, %d instances, "
        "%d is_clear refusals" % (built, skipped, actors, instances, clear.skipped))
    log("counts: %s" % (dict(sorted(CNT.items()))))
    log("nothing hidden, nothing moved, nothing removed except fhppx_* actors from the previous run")
    return built > 0


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
    try:
        unreal.log("FHPPX FAILED\n" + traceback.format_exc()[-2500:])
    except Exception:  # noqa: BLE001
        pass
    raise
finally:
    if LOG_PATH:
        try:
            with open(LOG_PATH, "w", encoding="utf-8") as _f:
                _f.write("\n".join(L) + "\n")
        except Exception:  # noqa: BLE001
            pass
