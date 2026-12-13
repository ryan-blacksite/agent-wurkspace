"""cl_bay_grey_boxes: Bay houses: grey boxes become real garages or sheds (SWARM.md job 224).

Ryan's note, word for word (CLEANUP_NOTES.md, "Bay: Plain grey boxes beside the houses"):
  "A plain grey box stands next to most houses, in place of a garage or shed."
  Done looks like: "Each box is a real garage or shed with a door and a roof, or it is removed."

Where (CLEANUP_NOTES.md): the houses at x 30000..36000, y 34000..40000, and the houses at
x 38500..50500, y -23000..-13000 (the far coast round the bay).

What it builds (label prefix cl224x_, folder City/Cleanup/Bay):
- Additions only, like every city job: it destroys only its own cl224x_* actors at the start and
  never destroys, moves, re-materials or hides another actor. The plain box stays where it is
  (the job's "or it is removed" is not done here: removing or hiding an actor that is not ours
  is against the swarm rules), and a real garage or shed is built round it, fitted to its
  footprint and height, so the box reads as the garage's interior mass from every side.
- Boxes it wraps (only visible ones, only in the two areas above, only within 35 m of a house):
  * the old coast-house cubes, `bay_coast_coast_house_*` (plain blue-grey / beige boxes);
  * the promenade garages, `promx_garage_*`, when they read as plain boxes from the air;
  * any other box in the area whose material names it a placeholder (coast-house material,
    default/grid/white-box material).
  A box with a real house standing in the same footprint is skipped and logged: covering it
  would hide the house.
- Each garage/shed is modern and real: a stone plinth ring down to the lowest ground, white
  render walls, a sectional garage door with five panels, dark jamb and head frames, a warm
  light over the door, framed windows with lit or dark glass, steel downpipes, a flat roof
  with a parapet and brushed-steel coping, a roof membrane, and a paved apron in front of the
  door. The door faces away from the nearest house, so it opens to the yard or lane. A box
  under 8 m across gets a two-car garage; a bigger one gets a coach-house shed. The look is
  whites, light greys, stone, dark metal and glass (no browns).
- Every piece is checked against city_clear.Clearance before it is placed, and skipped (with a
  log line) when it is not clear. The checker ignores only the one box being wrapped (it sits
  inside the new shell by design); everything else in the level still blocks. The footprint
  must also be dry land (ground traced over the bay water line), as in coast_houses.
- Safe to re-run: the same boxes get the same shell (the look is seeded by each box's position).

Run in the live editor (never saves):
    py "Scripts/cl_bay_grey_boxes.py"
Log: cl_bay_grey_boxes.txt next to this script.

Needs tower_city_bay.py and out_promenade.py to have run (the houses and the boxes are theirs).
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "cl224x_"
FOLDER = "City/Cleanup/Bay"
LOG = os.path.splitext(__file__)[0] + ".txt"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"

WZ = -3750.0                 # bay water surface
DRY = 100.0                  # lowest ground under a shell must be this far over the water line
AREAS = ((30000.0, 36000.0, 34000.0, 40000.0),
         (38500.0, 50500.0, -23000.0, -13000.0))
AREA_PAD = 4000.0            # houses this close to an area still give the door its direction

HOUSE_PREFIXES = ("promx_house_", "coastx_", "promx_basement_")
BOX_PREFIXES = ("bay_coast_coast_house_", "promx_garage_")
PLACEHOLDER_MAT = re.compile(r"coast_house|house[abc]$|defaultmaterial|worldgridmaterial|greybox|whitebox", re.I)

# Existing project materials only (each path checked under unreal/Content on this branch).
MAT_PATHS = {
    "white": "/Game/City/Plazas/M_PLZ_White",       # render walls and parapets
    "grey": "/Game/City/Plazas/M_PLZ_Stone",        # roof slab band
    "stone": "/Game/City/Plazas/M_PLZ_StoneDark",   # plinth and sills
    "dark": "/Game/City/Plazas/M_PLZ_DarkMetal",    # frames, door leaf, downpipes
    "steel": "/Game/City/Plazas/M_PLZ_Steel",       # coping
    "glass": "/Game/Bay/MI_Bay_DarkGlass",          # unlit windows
    "warm": "/Game/City/Shops/M_SHOP_Glow",         # lit windows and door lights
    "pave": "/Game/Bay/MI_Bay_PaveLight",           # apron
    "roof": "/Game/City/Rooftops/M_Roof_Grey",      # roof membrane
    "intdark": "/Game/City/Storefronts/M_SF_IntDark",   # behind the door panels
}

L = []
SUMMARY_KEYS = ("structures", "garages", "sheds", "pieces", "downpipes")


class ClError(Exception):
    pass


def log(msg):
    L.append(str(msg))
    print(str(msg))


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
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
        self.q.setdefault((key, sm, mat), ([], shadow))[0].append(t)

    def flush(self):
        n = 0
        per_key = collections.Counter(k for k, _, _ in self.q)
        for (key, sm, mat), (ts, shadow) in self.q.items():
            # one actor per (key, material): a key used with two materials keeps both, named after the material
            ism_actor(key if per_key[key] == 1 else f"{key}_{mat.get_name()}", sm, mat, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n


# ------------------------------------------------------------------ small geometry helpers
def median(v):
    v = sorted(v)
    n = len(v)
    return v[n // 2] if n % 2 else 0.5 * (v[n // 2 - 1] + v[n // 2])


def in_area(x, y, pad=0.0):
    return any(a[0] - pad <= x <= a[1] + pad and a[2] - pad <= y <= a[3] + pad for a in AREAS)


def area_contains(x0, x1, y0, y1):
    return any(x0 >= a[0] and x1 <= a[1] and y0 >= a[2] and y1 <= a[3] for a in AREAS)


def dedupe(pts, rad):
    """Points thinned so no two kept ones are closer than rad (O(n^2); the lists here are short)."""
    out = []
    r2 = rad * rad
    for x, y in pts:
        if all((x - kx) ** 2 + (y - ky) ** 2 >= r2 for kx, ky in out):
            out.append((x, y))
    return out


def inst_bounds(sm, t):
    """World AABB of one ISM instance (same corners as city_clear)."""
    bb = sm.get_bounding_box()
    lo, hi = bb.min, bb.max
    pts = [t.transform_location(unreal.Vector(x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y)
           for z in (lo.z, hi.z)]
    return (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts),
            min(p.z for p in pts), max(p.z for p in pts))


def actor_hidden(a):
    """True when the actor is hidden in game or in the editor. Unreadable flags count as visible."""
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


def instance_records(a):
    """Every visible static-mesh instance of an actor: its component, index (None for a single mesh actor), mesh,
    instance transform (None for a single actor), world AABB and yaw."""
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
                out.append({"comp": c, "idx": i, "sm": sm, "t": t, "bounds": inst_bounds(sm, t),
                            "yaw": t.rotation.rotator().yaw})
        else:
            o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
            out.append({"comp": c, "idx": None, "sm": sm, "t": None,
                        "bounds": (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z),
                        "yaw": a.get_actor_rotation().yaw})
    return out


def ring_ground(clear, x, y, rad, n=12):
    zs = []
    for i in range(n):
        th = 2.0 * math.pi * i / n + 0.37
        z = clear.ground(x + rad * math.cos(th), y + rad * math.sin(th))
        if z is not None:
            zs.append(z)
    return zs


def boxes_close(a, b, tol=2.0):
    return all(abs(a[k] - b[k]) <= tol for k in range(6))


def blocked_except(clear, q, skip, margin=5.0):
    """None when the box q is clear, else what is in the way. Like Clearance.blocked_by, but the one box `skip`
    (the placeholder this structure wraps) does not count. Uses Clearance's own scan, never a new one."""
    for name, r in CC.PROTECTED.items():
        if q[0] < r[1] and r[0] < q[1] and q[2] < r[3] and r[2] < q[3]:
            return f"protected: {name}"
    for i in clear._hits(q, margin):  # noqa: SLF001 - Clearance's own spatial query
        b, who = clear.boxes[i]
        if b is None:
            continue
        if skip is not None and boxes_close(b, skip):
            continue
        return who
    return None


# ------------------------------------------------------------------ the garage / shed
FACES = ("-y", "+y", "-x", "+x")


def build_shed(bt, clear, cand, houses, mats, rng, stats):
    """A fitted garage or shed round one placeholder box. Additions only: the box is never touched."""
    x, y, yaw = cand["cx"], cand["cy"], cand["yaw"]
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    bx0, bx1, by0, by1, _bz0, bz1 = cand["bounds"]
    hw, hd = (bx1 - bx0) / 2.0, (by1 - by0) / 2.0
    SW, SD = hw + 62.0, hd + 62.0
    T = 22.0
    here = f"{x:.0f},{y:.0f}"

    def w(lx, ly):
        return x + ca * lx - sa * ly, y + sa * lx + ca * ly

    def aabb(lx0, lx1, ly0, ly1):
        pts = [w(lx, ly) for lx in (lx0, lx1) for ly in (ly0, ly1)]
        return (min(p[0] for p in pts), max(p[0] for p in pts),
                min(p[1] for p in pts), max(p[1] for p in pts))

    # --- ground: trace round the shell, never on it (the box top is not ground)
    zs = ring_ground(clear, x, y, math.hypot(SW, SD) + 180.0)
    dry = [z for z in zs if abs(z - WZ) > 3.0]
    if len(dry) < 6:
        stats["skip_no_ground"] += 1
        log(f"skip {cand['label']} [{here}]: no dry ground round it ({len(zs)} samples, {len(zs) - len(dry)} water)")
        return False
    if len(dry) < len(zs) * 0.5:
        stats["skip_water"] += 1
        log(f"skip {cand['label']} [{here}]: {len(zs) - len(dry)} of {len(zs)} ground samples are the bay water")
        return False
    zmin = min(dry)
    if zmin < WZ + DRY:
        stats["skip_water"] += 1
        log(f"skip {cand['label']} [{here}]: ground {zmin:.0f} is not over the water line {WZ:.0f}")
        return False
    near = [z for z in dry if z <= zmin + 500.0] or dry
    floor = median(near) + 5.0
    base = min(zmin, floor) - 60.0
    eave = max(bz1 + 60.0, floor + 280.0)
    roof_top = eave + 20.0
    par_top = roof_top + 40.0
    cop_top = par_top + 4.0

    # --- the whole shell inside one job area
    ax0, ax1, ay0, ay1 = aabb(-SW - 20.0, SW + 20.0, -SD - 20.0, SD + 20.0)
    if not area_contains(ax0, ax1, ay0, ay1):
        stats["skip_area"] += 1
        log(f"skip {cand['label']} [{here}]: its shell x {ax0:.0f}..{ax1:.0f}, y {ay0:.0f}..{ay1:.0f} leaves the job area")
        return False

    # --- the boxes this job is about stand by the houses
    if houses:
        dmin = min(math.hypot(hx - x, hy - y) for hx, hy in houses)
        if dmin > 3500.0:
            stats["skip_far"] += 1
            log(f"skip {cand['label']} [{here}]: nearest house is {dmin:.0f} cm away")
            return False

    # --- never cover a real house
    reach = math.hypot(SW, SD) + 100.0
    for hx, hy in houses:
        dx, dy = hx - x, hy - y
        if abs(dx) > reach or abs(dy) > reach:
            continue
        lx, ly = ca * dx + sa * dy, -sa * dx + ca * dy
        if abs(lx) <= SW and abs(ly) <= SD:
            stats["skip_house"] += 1
            log(f"skip {cand['label']} [{here}]: a house stands in the same footprint; covering it would hide a real house")
            return False

    # --- door away from the nearest house (so it opens to the yard or lane, never into a wall)
    nh = None
    best = None
    for hx, hy in houses:
        d2 = (hx - x) ** 2 + (hy - y) ** 2
        if best is None or d2 < best:
            best, nh = d2, (hx, hy)
    if nh is not None:
        dx, dy = nh[0] - x, nh[1] - y
        lx, ly = ca * dx + sa * dy, -sa * dx + ca * dy
        if abs(lx) > abs(ly):
            face = "-x" if lx > 0 else "+x"
        else:
            face = "-y" if ly > 0 else "+y"
    else:
        face = "-y"

    a_face = SW if face in ("-y", "+y") else SD - T
    DWH = min(240.0, a_face - 80.0)           # door half width
    DH = min(240.0, eave - floor - 90.0)      # door height
    if DWH < 90.0 or DH < 150.0:
        stats["skip_tight"] += 1
        log(f"skip {cand['label']} [{here}]: too tight for a door ({2 * SW:.0f} x {2 * SD:.0f} cm, "
            f"eave {eave - floor:.0f} over the floor)")
        return False

    plan = []

    def add(key, lx0, lx1, ly0, ly1, z0, z1, mat, shadow=True, must=True, what=""):
        lx0, lx1 = sorted((lx0, lx1))
        ly0, ly1 = sorted((ly0, ly1))
        z0, z1 = sorted((z0, z1))
        if lx1 - lx0 < 0.5 or ly1 - ly0 < 0.5 or z1 - z0 < 0.5:
            return
        plan.append({"key": key, "lx0": lx0, "lx1": lx1, "ly0": ly0, "ly1": ly1, "z0": z0, "z1": z1,
                     "mat": mat, "shadow": shadow, "must": must, "what": what or key, "ok": False})

    def fbox(key, fc, a0, a1, n0, n1, z0, z1, mat, shadow=True, must=True):
        """A box on one face: a along the face, n out from the wall's outer plane (0 at the plane, + outside)."""
        n0, n1 = sorted((n0, n1))
        a0, a1 = sorted((a0, a1))
        if fc in ("-y", "+y"):
            ly0, ly1 = (-SD - n1, -SD - n0) if fc == "-y" else (SD + n0, SD + n1)
            add(key, a0, a1, ly0, ly1, z0, z1, mat, shadow, must, f"{key} on {fc}")
        else:
            lx0, lx1 = (-SW - n1, -SW - n0) if fc == "-x" else (SW + n0, SW + n1)
            add(key, lx0, lx1, a0, a1, z0, z1, mat, shadow, must, f"{key} on {fc}")

    # --- plinth ring and walls (the door wall is split round the opening)
    for fc in FACES:
        A = SW if fc in ("-y", "+y") else SD - T
        if fc == face:
            for a0, a1 in ((-A, -DWH), (DWH, A)):
                fbox("plinth", fc, a0, a1, -T, 3, base, floor + 15.0, mats["stone"])
                fbox("wall_white", fc, a0, a1, -T, 0, floor + 15.0, eave, mats["white"])
            fbox("wall_white", fc, -DWH, DWH, -T, 0, floor + DH, eave, mats["white"])
        else:
            fbox("plinth", fc, -A, A, -T, 3, base, floor + 15.0, mats["stone"])
            fbox("wall_white", fc, -A, A, -T, 0, floor + 15.0, eave, mats["white"])

    # --- sectional door, frame and light
    fbox("door_back", face, -DWH + 5.0, DWH - 5.0, -17, -11, floor + 2.0, floor + DH - 2.0, mats["intdark"], False, False)
    npanel = 5
    span = (DH - 8.0) / npanel
    for k in range(npanel):
        z0 = floor + 4.0 + k * span + 1.3
        z1 = floor + 4.0 + (k + 1) * span - 1.3
        fbox("door_leaf", face, -DWH + 6.0, DWH - 6.0, -10, -6, z0, z1, mats["dark"], False, False)
    for a0, a1 in ((-DWH - 9.0, -DWH), (DWH, DWH + 9.0)):
        fbox("door_frame", face, a0, a1, 0, 7, floor + 15.0, floor + DH, mats["dark"], True, False)
    fbox("door_frame", face, -DWH - 9.0, DWH + 9.0, 0, 7, floor + DH, floor + DH + 9.0, mats["dark"], True, False)
    fbox("door_light", face, -22.0, 22.0, 0, 8, floor + DH + 17.0, floor + DH + 25.0, mats["warm"], False, False)

    # --- windows on the other three faces (proud frame, glass outside the wall face: no wall is cut)
    rows = [(floor + 110.0, min(floor + 205.0, eave - 45.0))]
    if eave - floor > 460.0:      # a tall coach house gets an upper row too
        rows.append((floor + 260.0, min(floor + 355.0, eave - 45.0)))
    for fc in FACES:
        if fc == face:
            continue
        a_win = SW if fc in ("-y", "+y") else SD - T
        hww = min(45.0, a_win - 30.0)
        if hww < 25.0:
            continue
        for z0w, z1w in rows:
            if z1w - z0w < 60.0:
                continue
            lit = rng.random() < 0.30
            fbox("win_glass", fc, -hww, hww, 1, 3, z0w, z1w, mats["warm"] if lit else mats["glass"], False, False)
            for a0, a1, zb0, zb1 in ((-hww - 6.0, hww + 6.0, z0w - 6.0, z0w), (-hww - 6.0, hww + 6.0, z1w, z1w + 6.0),
                                    (-hww - 6.0, -hww, z0w, z1w), (hww, hww + 6.0, z0w, z1w)):
                fbox("win_frame", fc, a0, a1, 0, 5, zb0, zb1, mats["dark"], False, False)
            fbox("win_sill", fc, -hww - 10.0, hww + 10.0, 0, 8, z0w - 10.0, z0w - 6.0, mats["stone"], False, False)

    # --- flat roof: slab, membrane, parapet, coping
    RW, RD = SW + 18.0, SD + 18.0
    add("roof_slab", -RW, RW, -RD, RD, eave, roof_top, mats["grey"], True, True)
    add("roof_deck", -SW - 6.0, SW + 6.0, -SD - 6.0, SD + 6.0, roof_top, roof_top + 2.0, mats["roof"], False, False)
    add("parapet", -RW, RW, RD - 12.0, RD, roof_top, par_top, mats["white"], True, True)
    add("parapet", -RW, RW, -RD, -RD + 12.0, roof_top, par_top, mats["white"], True, True)
    add("parapet", -RW, -RW + 12.0, -RD + 12.0, RD - 12.0, roof_top, par_top, mats["white"], True, True)
    add("parapet", RW - 12.0, RW, -RD + 12.0, RD - 12.0, roof_top, par_top, mats["white"], True, True)
    add("coping", -RW - 2.0, RW + 2.0, RD - 14.0, RD + 2.0, par_top, cop_top, mats["steel"], False, False)
    add("coping", -RW - 2.0, RW + 2.0, -RD - 2.0, -RD + 14.0, par_top, cop_top, mats["steel"], False, False)
    add("coping", -RW - 2.0, -RW + 14.0, -RD + 14.0, RD - 14.0, par_top, cop_top, mats["steel"], False, False)
    add("coping", RW - 14.0, RW + 2.0, -RD + 14.0, RD - 14.0, par_top, cop_top, mats["steel"], False, False)

    # --- apron in front of the door, on the traced ground
    gs = []
    for a in (-DWH, 0.0, DWH):
        for n in (40.0, 150.0, 260.0):
            if face in ("-y", "+y"):
                px, py = w(a, -SD - n if face == "-y" else SD + n)
            else:
                px, py = w(-SW - n if face == "-x" else SW + n, a)
            gz = clear.ground(px, py)
            if gz is not None and abs(gz - WZ) > 3.0:
                gs.append(gz)
    if len(gs) >= 6:
        top = min(floor - 2.0, max(gs) + 2.0)
        bot = min(gs) - 5.0
        if top - bot >= 4.0:
            fbox("apron", face, -DWH - 30.0, DWH + 30.0, 8.0, 280.0, bot, top, mats["pave"], False, False)

    # --- clearance: every piece, the wrapped box being the only thing ignored
    for e in plan:
        ex0, ex1, ey0, ey1 = aabb(e["lx0"], e["lx1"], e["ly0"], e["ly1"])
        why = blocked_except(clear, (ex0, ex1, ey0, ey1, e["z0"], e["z1"]), cand["bounds"])
        if why is None:
            e["ok"] = True
        elif e["must"]:
            stats["skip_blocked"] += 1
            log(f"skip {cand['label']} [{here}]: {e['what']} is blocked by {why}")
            return False
        else:
            stats["dropped_detail"] += 1

    # --- queue it
    for e in plan:
        if not e["ok"]:
            continue
        wx, wy = w((e["lx0"] + e["lx1"]) / 2.0, (e["ly0"] + e["ly1"]) / 2.0)
        bt.add(e["key"], CUBE, e["mat"],
               xform(wx, wy, (e["z0"] + e["z1"]) / 2.0, yaw, (e["lx1"] - e["lx0"]) / 100.0,
                     (e["ly1"] - e["ly0"]) / 100.0, (e["z1"] - e["z0"]) / 100.0), e["shadow"])
        stats["pieces"] += 1

    # --- steel downpipes outside the wall on the corners away from the door
    for sign in (-1.0, 1.0):
        if face == "-y":
            lx, ly = sign * (SW - 10.0), SD + 8.0
        elif face == "+y":
            lx, ly = sign * (SW - 10.0), -SD - 8.0
        elif face == "-x":
            lx, ly = SW + 8.0, sign * (SD - 10.0)
        else:
            lx, ly = -SW - 8.0, sign * (SD - 10.0)
        wx, wy = w(lx, ly)
        h = eave - floor
        if blocked_except(clear, (wx - 8.0, wx + 8.0, wy - 8.0, wy + 8.0, floor, eave), cand["bounds"]):
            stats["dropped_detail"] += 1
            continue
        bt.add("downpipe", CYL, mats["dark"], xform(wx, wy, floor + h / 2.0, yaw, 0.07, 0.07, h / 100.0))
        stats["downpipes"] += 1

    clear.claim(ax0, ax1, ay0, ay1, base, cop_top)
    big = 2.0 * SW >= 800.0
    stats["structures"] += 1
    stats["sheds" if big else "garages"] += 1
    log(f"{'shed' if big else 'garage'} round {cand['label']} [{here}]: {2.0 * SW:.0f} x {2.0 * SD:.0f} cm, "
        f"door on {face}, floor z {floor:.0f}, eave z {eave:.0f}")
    return True


# ------------------------------------------------------------------ collect
def collect_houses(acts):
    pts = []
    for a in acts:
        if not a.get_actor_label().startswith(HOUSE_PREFIXES):
            continue
        for r in instance_records(a):
            b = r["bounds"]
            cx, cy = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
            if in_area(cx, cy, AREA_PAD):
                pts.append((cx, cy))
    return dedupe(pts, 400.0)


def collect_candidates(acts):
    out = []
    for a in acts:
        lab = a.get_actor_label()
        if lab.startswith(P) or actor_hidden(a):
            continue
        for r in instance_records(a):
            b = r["bounds"]
            cx, cy = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
            if not in_area(cx, cy):
                continue
            w_, d_, h_ = b[1] - b[0], b[3] - b[2], b[5] - b[4]
            if not (150.0 <= w_ <= 1400.0 and 150.0 <= d_ <= 1400.0 and 100.0 <= h_ <= 700.0):
                continue
            mats_ = [m.get_name() for m in r["comp"].get_materials() if m is not None]
            if lab.startswith(BOX_PREFIXES):
                kind = "old coast house" if lab.startswith("bay_coast_coast_house_") else "promenade garage"
            elif any(PLACEHOLDER_MAT.search(n) for n in mats_):
                kind = "placeholder box"
            else:
                continue
            out.append({"label": lab, "kind": kind, "cx": cx, "cy": cy, "yaw": r["yaw"], "bounds": b})
    out.sort(key=lambda c: (c["kind"], c["cx"], c["cy"]))
    kept = []
    for c in out:
        if all((c["cx"] - k["cx"]) ** 2 + (c["cy"] - k["cy"]) ** 2 >= 100.0 ** 2 for k in kept):
            kept.append(c)
    return kept, out


# ------------------------------------------------------------------ run
def load_materials():
    out = {}
    for k, path in MAT_PATHS.items():
        m = unreal.load_asset(path)
        if m is None:
            raise ClError(f"material missing: {path} (expected under unreal/Content)")
        out[k] = m
    return out


def run():
    mats = load_materials()
    log(f"materials: {len(mats)} loaded from /Game")

    acts = list(ea.get_all_level_actors())
    mine = [a for a in acts if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    log(f"destroyed {len(mine)} earlier {P}* actors")
    acts = list(ea.get_all_level_actors())      # fresh list: the destroyed ones are gone

    houses = collect_houses(acts)
    log(f"house anchors: {len(houses)} (promx_house_*, coastx_*, promx_basement_*; thinned at 400 cm)")
    cands, allc = collect_candidates(acts)
    per = collections.Counter(c["kind"] for c in allc)
    hidden_boxes = sum(1 for a in acts if a.get_actor_label().startswith(BOX_PREFIXES) and actor_hidden(a))
    log(f"boxes in the job area: {len(allc)} visible read ({', '.join(f'{k}={v}' for k, v in sorted(per.items())) or 'none'}), "
        f"{len(cands)} after de-duplicating at 100 cm; {hidden_boxes} box actor(s) already hidden")
    if not cands:
        log("nothing to wrap: no visible placeholder box in the two areas (they may already be hidden or gone)")
        return

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    stats = collections.defaultdict(int)
    bt = Batch()
    for c in cands:
        rng = random.Random((int(round(c["cx"])) * 73856093 ^ int(round(c["cy"])) * 19349663) & 0x7FFFFFFF)
        build_shed(bt, clear, c, houses, mats, rng, stats)
    k, n = bt.flush()
    log(f"built {n} instanced pieces in {k} {P}* ISM actors")
    log(f"shells: {stats['structures']} built ({stats['garages']} garages, {stats['sheds']} sheds); "
        f"{stats['skip_house']} skipped with a house in the footprint, {stats['skip_blocked']} blocked, "
        f"{stats['skip_water']} on water, {stats['skip_no_ground']} no ground, {stats['skip_area']} outside the area, "
        f"{stats['skip_far']} away from any house, {stats['skip_tight']} too tight; {stats['dropped_detail']} detail pieces dropped")
    log("pieces: " + ", ".join(f"{k_}={stats[k_]}" for k_ in sorted(stats)
                               if stats[k_] and k_ not in SUMMARY_KEYS and not k_.startswith(("skip_", "dropped"))))


try:
    run()
except Exception as e:  # noqa: BLE001
    L.append(f"FAILED: {e}")
    L.append(traceback.format_exc())
    unreal.log_error("MCPCL224 " + " | ".join(L))
else:
    unreal.log("MCPCL224 " + " | ".join(L))
try:
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
except OSError as e:  # noqa: BLE001
    unreal.log_error(f"MCPCL224 could not write {LOG}: {e}")
