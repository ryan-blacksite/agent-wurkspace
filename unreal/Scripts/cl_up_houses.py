"""cl_up_houses: cleanup job 240 of the office swarm.

SWARM.md job row, word for word:
"Cleanup: Uptown houses: gardens, real garages, roads that join a street"

CLEANUP_NOTES.md heading, word for word:
"### Uptown: Houses on bare dirt with grey boxes and stub roads
- **Where:** x -45000..-33000, y 27000..41000. Shots `06_uptown_top.jpg`, `24_uptown_drone.jpg`.
- **What's wrong:** Small houses sit on raw dirt with a plain grey box beside each. Their short roads end in circles
  and join no street.
- **Done looks like:** The houses have gardens and real garages, and their roads join the Uptown streets."

What this script builds (label prefix cl240x_, folder City/Cleanup/Uptown; engine shapes and existing project
materials only, no new assets, nothing hidden, nothing moved, nothing deleted but my own actors):
- Gardens round every house found in the rect: a lawn ring, foundation beds with uneven shrubs, one or two small
  trees, a low stone garden wall with capped piers, a pedestrian gate and a paved path to the house.
- A real detached garage beside each house: stone walls, a ribbed dark-metal door under a lit sconce, a side door,
  corner pilasters, a fascia band, a flat roof with coping, and a paver drive out through a second gap in the wall.
- Lanes that join the Uptown streets: the stub-road ends (cul-de-sac circles and open tips) found at run time are
  linked to the nearest street asphalt with asphalt, kerbs, centre dashes and grass verges; each lane ends in a
  driveway apron across the sidewalk with a three-step dropped kerb. Interior joints get a junction square, dead
  tips without a circle get a 12 m turning pad, and the built lengths get lane lamps.
Everything stays inside x -45000..-33000, y 27000..41000.

Rules kept (City cleanup 209-262 and the City build-out rules in RULES.md):
- Additions only. Destroys only actors whose label starts with cl240x_. Hides nothing. Never touches another
  script's actors.
- One city_clear.Clearance(own_prefix="cl240x_"); every piece (or road slice) is is_clear-checked before it is
  placed, and my own boxes are tracked exact (butt joints pass, overlaps never land), so a re-run never doubles up.
  Anything not clear, with no ground, or too steep is skipped and logged.
- Everything stands on clear.ground(x, y). No light actors (emissive lens boxes only), no people, no real brands,
  no browns on anything built.
- Repeated parts are instanced (one ISM actor per part key and material).

Run in the live editor (PC session only):
    py "Scripts/cl_up_houses.py"
Log: cl_up_houses.txt next to this script.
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

P = "cl240x_"
FOLDER = "City/Cleanup/Uptown"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# The job's Where, from CLEANUP_NOTES.md. Nothing is placed outside it.
AREA = (-45000.0, -33000.0, 27000.0, 41000.0)
AX0, AX1, AY0, AY1 = AREA

# Uptown street rects (the full street, sidewalks included) that cross the area, used only if job 34's
# oroadx_ asphalt can't be read from the level: city_plan.AVENUES carried north by outskirts_plan.
FALLBACK_STREETS = (
    (-43330.0, -40330.0, AY0, AY1),      # avenue between columns C and D
    (AX0, AX1, 34500.0, 37500.0),        # cross street between rows N3 and N4
)
SIDEWALK = 500.0                        # 5 m sidewalk each side of the 20 m carriageway

# Existing project materials (all checked under Content/ on main; nothing new is made).
EXISTING = {
    "white": "/Game/City/Plazas/M_PLZ_White",
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "stonedark": "/Game/City/Plazas/M_PLZ_StoneDark",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
    "dark": "/Game/City/Plazas/M_PLZ_DarkMetal",
    "steel": "/Game/City/Plazas/M_PLZ_Steel",
    "soil": "/Game/City/Plazas/M_PLZ_Soil",
    "shrub": "/Game/City/Plazas/M_PLZ_Shrub",
    "leafA": "/Game/City/Plazas/M_PLZ_LeafA",
    "leafB": "/Game/City/Plazas/M_PLZ_LeafB",
    "leafC": "/Game/City/Plazas/M_PLZ_LeafC",
    "lawn": "/Game/Bay/MI_Bay_Lawn",
    "pave": "/Game/Bay/MI_Bay_Pave",
    "pavelight": "/Game/Bay/MI_Bay_PaveLight",
    "asphalt": "/Game/Bay/MI_Bay_Asphalt",
    "glass": "/Game/Bay/MI_Bay_DarkGlass",
    "glow": "/Game/City/Plazas/M_PLZ_Glow",
}

# What can be a house (actor label, mesh name or component name).
HOUSE_RE = re.compile(r"(?<!ware)(?<!boat)house|villa|cottage|bungalow|townhome|resid(ence|ential)|manor|home\b",
                      re.I)
# What can be a stub road / drive / turning circle.
ROAD_RE = re.compile(r"road|street|avenue|lane|asphalt|drive|circle|cul|turning|court|close|paving|pave\b", re.I)
# Street pieces that are the Uptown grid itself, never hamlet stubs.
STREET_PREFIXES = ("oroadx_", "gridx_", "trafx_", "carx_", "lampx_", "treex_", "onorx_", "upbx_", "uptown_",
                   "lifex_", "furnx_", "xwkx_", "plzx_", "cafx_", "rtopx_", "sgnx_")

LEAF_KEYS = ("leafA", "leafB", "leafC", "shrub")

L = []
COUNT = {}
M = {}
_sds = [None]
MINE = []


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z),
                            unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def load_assets():
    missing = []
    for key, path in EXISTING.items():
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        M[key] = a
    for mesh in (CUBE, CYL, SPHERE):
        if unreal.load_asset(mesh) is None:
            missing.append(mesh)
    if missing:
        raise RuntimeError("missing assets (should be on main): " + ", ".join(missing))
    log("assets: %d materials + 3 engine shapes loaded, none created" % len(EXISTING))


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh + material (the pattern tower_city_bay.py uses)."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    try:
        base = mat.get_base_material()
        if base is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    except Exception as e:  # noqa: BLE001 - flagging is best-effort only
        log("note: ISM usage not flagged on %s: %s" % (mat.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Instances queued by (part key, mesh, material); flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        self.q.setdefault((key, mesh, mat), ([], shadow))[0].append(t)

    def flush(self):
        n_act = 0
        n_inst = 0
        for (key, mesh, mat), (ts, shadow) in self.q.items():
            ism_actor(key, mesh, mat, ts, shadow)
            n_act += 1
            n_inst += len(ts)
            bump("actors")
            bump("instances", len(ts))
        self.q = {}
        return n_act, n_inst


# ------------------------------------------------------------------ geometry helpers
def in_area(x, y, m=0.0):
    return AX0 - m <= x <= AX1 + m and AY0 - m <= y <= AY1 + m


def frame(cx, cy, yaw_deg):
    ca, sa = math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg))

    def w(lx, ly):
        return cx + ca * lx - sa * ly, cy + sa * lx + ca * ly

    return w, ca, sa


def world_aabb(cx, cy, yaw_deg, hlx, hly):
    ca, sa = abs(math.cos(math.radians(yaw_deg))), abs(math.sin(math.radians(yaw_deg)))
    ex = hlx * ca + hly * sa
    ey = hlx * sa + hly * ca
    return cx - ex, cx + ex, cy - ey, cy + ey


def corners_in_area(cx, cy, yaw_deg, hlx, hly, m=0.0):
    w, _, _ = frame(cx, cy, yaw_deg)
    return all(in_area(*w(sx * hlx, sy * hly), m=m) for sx in (-1.0, 1.0) for sy in (-1.0, 1.0))


def mine_add(cx, cy, yaw_deg, hlx, hly, z0, z1):
    b = world_aabb(cx, cy, yaw_deg, hlx, hly)
    MINE.append((b[0], b[1], b[2], b[3], min(z0, z1), max(z0, z1)))


def mine_hit(x0, x1, y0, y1, z0, z1):
    for b in MINE:
        if (x0 < b[1] and b[0] < x1 and y0 < b[3] and b[2] < y1 and z0 < b[5] and b[4] < z1):
            return True
    return False


def split_seg(a, b, step):
    n = max(1, int(math.ceil(abs(b - a) / step)))
    return [(a + (b - a) * k / n, a + (b - a) * (k + 1) / n) for k in range(n)]


def split_rect(a0, a1, b0, b1, step):
    if (a1 - a0) >= (b1 - b0):
        return [(p0, p1, b0, b1) for (p0, p1) in split_seg(a0, a1, step)]
    return [(a0, a1, q0, q1) for (q0, q1) in split_seg(b0, b1, step)]


# ------------------------------------------------------------------ ground
def dry_ground(clear, x, y):
    """clear.ground, rejecting a hit on the water plane (none in Uptown, but keeps it honest)."""
    try:
        z = clear.ground(x, y)
    except Exception:  # noqa: BLE001 - a failed trace only loses this sample
        return None
    if z is None:
        return None
    if abs(z - (-3750.0)) <= 5.0:
        return None
    return z


def sample_grounds(clear, pts):
    zs = []
    for (x, y) in pts:
        z = dry_ground(clear, x, y)
        if z is None:
            return None
        zs.append(z)
    return zs


def level_top(clear, pts):
    """One shared level for a footprint: the max once roof and pit hits are thrown out."""
    zs = sample_grounds(clear, pts)
    if zs is None or len(zs) < 3:
        return None
    s = sorted(zs)
    med = s[len(s) // 2]
    filt = [z for z in zs if abs(z - med) <= 400.0]
    if len(filt) < 3 or max(filt) - min(filt) > 260.0:
        return None
    return max(filt)


# ------------------------------------------------------------------ discovery: stubs
def discover_stubs(ea):
    """Flat paving boxes (short roads, drives, turning circles) in and round the hamlet."""
    boxes = []
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith(P) or lab.startswith(STREET_PREFIXES):
            continue
        if not ROAD_RE.search(lab):
            continue
        try:
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
        except Exception:  # noqa: BLE001
            continue
        for c in comps:
            try:
                sm = c.static_mesh
                if sm is None:
                    continue
                if isinstance(c, unreal.InstancedStaticMeshComponent):
                    bb = sm.get_bounding_box()
                    lo, hi = bb.min, bb.max
                    corners = [unreal.Vector(v[0], v[1], v[2]) for v in
                               ((lo.x, lo.y, lo.z), (lo.x, lo.y, hi.z), (lo.x, hi.y, lo.z),
                                (lo.x, hi.y, hi.z), (hi.x, lo.y, lo.z), (hi.x, lo.y, hi.z),
                                (hi.x, hi.y, lo.z), (hi.x, hi.y, hi.z))]
                    for i in range(c.get_instance_count()):
                        t = c.get_instance_transform(i, True)
                        pts = [t.transform_location(p) for p in corners]
                        b = (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts),
                             max(p.y for p in pts), min(p.z for p in pts), max(p.z for p in pts))
                        if b[5] - b[4] > 60.0 or max(b[1] - b[0], b[3] - b[2]) > 6000.0:
                            continue
                        if min(b[1] - b[0], b[3] - b[2]) < 200.0:
                            continue
                        if in_area((b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0, 1500.0):
                            boxes.append(b)
                else:
                    o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                    b = (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)
                    if b[5] - b[4] > 60.0 or max(b[1] - b[0], b[3] - b[2]) > 6000.0:
                        continue
                    if min(b[1] - b[0], b[3] - b[2]) < 200.0:
                        continue
                    if in_area((b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0, 1500.0):
                        boxes.append(b)
            except Exception:  # noqa: BLE001 - one bad component never stops the scan
                continue
    uniq = []
    for b in boxes:
        if all(abs(b[0] - u[0]) > 5.0 or abs(b[1] - u[1]) > 5.0 or abs(b[2] - u[2]) > 5.0
               or abs(b[3] - u[3]) > 5.0 for u in uniq):
            uniq.append(b)
    log("stubs: %d flat paving boxes in/round the hamlet" % len(uniq))
    bump("stub_boxes", len(uniq))
    return uniq


def stub_ends(boxes):
    """Open tips of the stub boxes, and the cul-de-sac circle centres."""
    ends = []
    circles = []
    for b in boxes:
        cx, cy = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
        if not in_area(cx, cy, 1200.0):
            continue
        w, d = b[1] - b[0], b[3] - b[2]
        if max(w, d) / max(min(w, d), 1.0) < 1.6 and w * d < 4000000.0:
            circles.append((cx, cy))
            continue
        along_x = w >= d
        for sgn in (-1.0, 1.0):
            ex, ey = (cx + sgn * w / 2.0, cy) if along_x else (cx, cy + sgn * d / 2.0)
            ox = ex + (sgn * 900.0 if along_x else 0.0)
            oy = ey + (sgn * 900.0 if not along_x else 0.0)
            blocked = any(o[0] - 300.0 < ox < o[1] + 300.0 and o[2] - 300.0 < oy < o[3] + 300.0
                          for o in boxes if o is not b)
            if not blocked:
                ends.append((ex, ey))
    uniq = []
    for e in ends:
        if all(math.hypot(e[0] - u[0], e[1] - u[1]) > 600.0 for u in uniq):
            uniq.append(e)
    ucircles = []
    for c in circles:
        if all(math.hypot(c[0] - u[0], c[1] - u[1]) > 600.0 for u in ucircles):
            ucircles.append(c)
    log("stub ends: %d open tips, %d turning circles" % (len(uniq), len(ucircles)))
    return uniq, ucircles


# ------------------------------------------------------------------ discovery: houses
def _instances(a):
    """(x, y, yaw, w, d, h, label, mesh name) for every static mesh instance/component of an actor."""
    out = []
    lab = a.get_actor_label()
    try:
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
    except Exception:  # noqa: BLE001
        return out
    for c in comps:
        try:
            sm = c.static_mesh
            if sm is None:
                continue
            mn = sm.get_name()
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                bb = sm.get_bounding_box()
                ex = (bb.max.x - bb.min.x) / 2.0
                ey = (bb.max.y - bb.min.y) / 2.0
                ez = (bb.max.z - bb.min.z)
                if ex <= 0.0 or ey <= 0.0:
                    continue
                for i in range(c.get_instance_count()):
                    t = c.get_instance_transform(i, True)
                    out.append((t.translation.x, t.translation.y, t.rotation.rotator().yaw,
                                2.0 * ex * abs(t.scale3d.x), 2.0 * ey * abs(t.scale3d.y),
                                ez * abs(t.scale3d.z), lab, mn))
            else:
                o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                if e.x <= 0.0 or e.y <= 0.0:
                    continue
                out.append((o.x, o.y, a.get_actor_rotation().yaw, 2.0 * e.x, 2.0 * e.y, 2.0 * e.z,
                            lab, mn))
        except Exception:  # noqa: BLE001 - one bad component never stops the scan
            continue
    return out


def _dedupe(found):
    anchors = []
    for f in found:
        if all(math.hypot(f["x"] - g["x"], f["y"] - g["y"]) > 800.0 for g in anchors):
            anchors.append(f)
    for g in anchors:
        same = [f for f in found if math.hypot(f["x"] - g["x"], f["y"] - g["y"]) <= 800.0]
        big = max(same, key=lambda f: f["w"] * f["d"])
        g.update(x=big["x"], y=big["y"], yaw=big["yaw"], w=big["w"], d=big["d"], label=big["label"])
    return anchors


def discover_houses(ea, nodes):
    """House anchors in the rect: named houses first, then small buildings beside the stub roads."""
    named = []
    small = []
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith(P) or lab.startswith(STREET_PREFIXES):
            continue
        for (x, y, yaw, w, d, h, alab, mn) in _instances(a):
            if not in_area(x, y):
                continue
            if not (400.0 <= w <= 3200.0 and 400.0 <= d <= 3200.0 and 150.0 <= h <= 2500.0):
                continue
            rec = {"x": x, "y": y, "yaw": yaw, "w": w, "d": d, "label": alab}
            if HOUSE_RE.search(alab) or HOUSE_RE.search(mn):
                named.append(rec)
            elif (nodes and h <= 1400.0 and w <= 2600.0 and d <= 2600.0
                  and min(math.hypot(x - nx, y - ny) for (nx, ny) in nodes) <= 3500.0):
                small.append(rec)
    found = named if named else small
    anchors = _dedupe(found)
    anchors.sort(key=lambda g: min([math.hypot(g["x"] - nx, g["y"] - ny) for (nx, ny) in nodes] or [0.0]))
    anchors = anchors[:60]
    log("houses: %d anchors (%s) in x -45000..-33000, y 27000..41000"
        % (len(anchors), "named" if named else "small beside the stubs"))
    for g in anchors:
        log("  house at %.0f,%.0f yaw %.0f footprint %.0fx%.0f (%s)"
            % (g["x"], g["y"], g["yaw"], g["w"], g["d"], g["label"]))
        bump("house_anchors")
    return anchors


def blob_houses(clear, nodes):
    """Fallback when nothing is labelled: cluster blocked plan cells that are house-height, near a stub."""
    if not nodes:
        return []
    cells = []
    gx = AX0 + 250.0
    while gx <= AX1:
        gy = AY0 + 250.0
        while gy <= AY1:
            if min(math.hypot(gx - nx, gy - ny) for (nx, ny) in nodes) <= 4000.0:
                gz = dry_ground(clear, gx, gy)
                if gz is not None:
                    low = clear.blocked_by(gx - 150.0, gx + 150.0, gy - 150.0, gy + 150.0,
                                           gz, gz + 250.0, 10.0)
                    high = clear.blocked_by(gx - 150.0, gx + 150.0, gy - 150.0, gy + 150.0,
                                            gz + 1400.0, gz + 1700.0, 10.0)
                    if low is not None and high is None:
                        cells.append((gx, gy, gz))
            gy += 500.0
        gx += 500.0
    blobs = []
    for (cx, cy, cz) in cells:
        for b in blobs:
            if math.hypot(cx - b["x"], cy - b["y"]) < 1000.0:
                b["pts"].append((cx, cy, cz))
                n = len(b["pts"])
                b["x"] = sum(p[0] for p in b["pts"]) / n
                b["y"] = sum(p[1] for p in b["pts"]) / n
                break
        else:
            blobs.append({"x": cx, "y": cy, "pts": [(cx, cy, cz)]})
    out = []
    for b in blobs:
        xs = [p[0] for p in b["pts"]]
        ys = [p[1] for p in b["pts"]]
        w, d = max(xs) - min(xs) + 500.0, max(ys) - min(ys) + 500.0
        if 400.0 <= w <= 2600.0 and 400.0 <= d <= 2600.0 and len(b["pts"]) >= 2 and in_area(b["x"], b["y"]):
            out.append({"x": b["x"], "y": b["y"], "yaw": 0.0, "w": w, "d": d, "label": "blob-scan"})
    log("blob scan: %d house footprints" % len(out))
    bump("house_anchors", len(out))
    return out[:40]


# ------------------------------------------------------------------ the Uptown streets
class Streets:
    """The asphalt rectangles of the Uptown streets inside the area, read from job 34's oroadx_ actors."""

    def __init__(self, ea, clear):
        self.rects = []          # (x0, x1, y0, y1, top)
        for a in ea.get_all_level_actors():
            lab = a.get_actor_label()
            if not lab.startswith("oroadx_"):
                continue
            try:
                comps = a.get_components_by_class(unreal.StaticMeshComponent)
            except Exception:  # noqa: BLE001
                continue
            for c in comps:
                try:
                    sm = c.static_mesh
                    if sm is None:
                        continue
                    nm = (sm.get_name() + " " + c.get_name() + " " + lab).lower()
                    if "asph" not in nm:
                        continue
                    if isinstance(c, unreal.InstancedStaticMeshComponent):
                        bb = sm.get_bounding_box()
                        lo, hi = bb.min, bb.max
                        corners = [unreal.Vector(v[0], v[1], v[2]) for v in
                                   ((lo.x, lo.y, lo.z), (lo.x, lo.y, hi.z), (lo.x, hi.y, lo.z),
                                    (lo.x, hi.y, hi.z), (hi.x, lo.y, lo.z), (hi.x, lo.y, hi.z),
                                    (hi.x, hi.y, lo.z), (hi.x, hi.y, hi.z))]
                        for i in range(c.get_instance_count()):
                            t = c.get_instance_transform(i, True)
                            pts = [t.transform_location(p) for p in corners]
                            r = (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts),
                                 max(p.y for p in pts), max(p.z for p in pts))
                            self._add(r)
                    else:
                        o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                        self._add((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z + e.z))
                except Exception:  # noqa: BLE001 - one bad component never stops the scan
                    continue
        if not self.rects:
            log("streets: no oroadx_ asphalt read; using the plan rects")
            for (x0, x1, y0, y1) in FALLBACK_STREETS:
                r = (max(x0, x0 + SIDEWALK), min(x1, x1 - SIDEWALK), max(y0, y0 + SIDEWALK),
                     min(y1, y1 - SIDEWALK))
                top = dry_ground(clear, (r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0)
                if top is not None:
                    self._add((r[0], r[1], r[2], r[3], top))
        log("streets: %d asphalt rectangles in the area" % len(self.rects))
        bump("street_rects", len(self.rects))

    def _add(self, r):
        if r[1] - r[0] < 700.0 or r[3] - r[2] < 700.0:
            return
        if r[1] < AX0 - 2000.0 or r[0] > AX1 + 2000.0 or r[3] < AY0 - 2000.0 or r[2] > AY1 + 2000.0:
            return
        key = (round(r[0]), round(r[1]), round(r[2]), round(r[3]))
        if any((round(q[0]), round(q[1]), round(q[2]), round(q[3])) == key for q in self.rects):
            return
        self.rects.append((r[0], r[1], r[2], r[3], r[4]))

    def candidates(self, px, py):
        """[(block point, asphalt edge point, street top, distance)] for the streets, nearest first."""
        out = []
        for (x0, x1, y0, y1, top) in self.rects:
            if x0 < px < x1 and y0 < py < y1:
                ds = [(px - x0, (x0, py, -1.0, 0.0)), (x1 - px, (x1, py, 1.0, 0.0)),
                      (py - y0, (px, y0, 0.0, -1.0)), (y1 - py, (px, y1, 0.0, 1.0))]
                _, (cx, cy, ux, uy) = min(ds)
            else:
                cx = min(max(px, x0), x1)
                cy = min(max(py, y0), y1)
                dx, dy = px - cx, py - cy
                if abs(dx) >= abs(dy):
                    ux = (1.0 if dx > 0 else -1.0) if abs(dx) > 1.0 else \
                        (1.0 if px > (x0 + x1) / 2.0 else -1.0)
                    uy = 0.0
                else:
                    ux = 0.0
                    uy = (1.0 if dy > 0 else -1.0) if abs(dy) > 1.0 else \
                        (1.0 if py > (y0 + y1) / 2.0 else -1.0)
            bx, by = cx + ux * SIDEWALK, cy + uy * SIDEWALK
            if not in_area(bx, by):
                continue
            out.append(((bx, by), (cx, cy), top, math.hypot(px - bx, py - by)))
        out.sort(key=lambda q: q[3])
        return out


# ------------------------------------------------------------------ roads
def slice_top(clear, cx, cy, ang, length, width):
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    pts = []
    for lx in (-length / 2.0, 0.0, length / 2.0):
        for ly in (-width / 2.0, 0.0, width / 2.0):
            pts.append((cx + ca * lx - sa * ly, cy + sa * lx + ca * ly))
    base = level_top(clear, pts)
    return None if base is None else base + 4.0


def plan_link(clear, ax, ay, bx, by, width, what, ramp_to=None):
    """Level (and clearance) for each ~8 m slice of a link. Returns a list of dicts, top None where skipped."""
    dist = math.hypot(bx - ax, by - ay)
    if dist < 400.0:
        return []
    ang = math.degrees(math.atan2(by - ay, bx - ax))
    n = max(1, int(round(dist / 800.0)))
    raw = []
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        cx = ax + (bx - ax) * (t0 + t1) / 2.0
        cy = ay + (by - ay) * (t0 + t1) / 2.0
        raw.append(slice_top(clear, cx, cy, ang, dist / n, width))
    if ramp_to is not None:
        if raw[0] is None:
            log("skip %s ramp: no start level" % what)
            return []
        if abs(raw[0] - ramp_to) > 420.0:
            log("skip %s ramp: rise %.0f cm too steep" % (what, ramp_to - raw[0]))
            return []
        tops = [raw[0] + (ramp_to - raw[0]) * (k + 0.5) / n if raw[k] is not None else None
                for k in range(n)]
    else:
        tops = raw
    ca, sa = abs(math.cos(math.radians(ang))), abs(math.sin(math.radians(ang)))
    ex = (dist / n) / 2.0 * ca + width / 2.0 * sa + 60.0
    ey = (dist / n) / 2.0 * sa + width / 2.0 * ca + 60.0
    out = []
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        cx = ax + (bx - ax) * (t0 + t1) / 2.0
        cy = ay + (by - ay) * (t0 + t1) / 2.0
        top = tops[k]
        if top is None:
            log("skip %s slice %d/%d: no level ground" % (what, k + 1, n))
            continue
        if not corners_in_area(cx, cy, ang, dist / n / 2.0, width / 2.0 + 15.0):
            log("skip %s slice %d/%d: outside the job area" % (what, k + 1, n))
            continue
        if mine_hit(cx - ex, cx + ex, cy - ey, cy + ey, top - 60.0, top + 600.0):
            log("skip %s slice %d/%d: overlaps my own road" % (what, k + 1, n))
            continue
        if not clear.is_clear(cx - ex, cx + ex, cy - ey, cy + ey, top - 60.0, top + 600.0, 30.0,
                              "%s slice %d/%d" % (what, k + 1, n)):
            continue
        out.append({"cx": cx, "cy": cy, "ang": ang, "len": dist / n, "width": width, "top": top,
                    "kerbs": k < n - 1 or ramp_to is None})
    return out


def build_road_slice(bt, clear, plan):
    """Asphalt + kerbs + centre dash for one checked slice. Claims its exact box."""
    cx, cy, ang, ln, width, top = plan["cx"], plan["cy"], plan["ang"], plan["len"], plan["width"], plan["top"]
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def w(lx, ly):
        return cx + ca * lx - sa * ly, cy + sa * lx + ca * ly

    def abox(key, lx0, lx1, ly0, ly1, z0, z1, mat, shadow=True):
        lx0, lx1 = sorted((lx0, lx1))
        ly0, ly1 = sorted((ly0, ly1))
        if lx1 - lx0 < 1.0 or ly1 - ly0 < 1.0 or z1 - z0 < 1.0:
            return
        wx, wy = w((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        bt.add(key, CUBE, mat, xform(wx, wy, (z0 + z1) / 2.0, ang,
                                    (lx1 - lx0) / 100.0, (ly1 - ly0) / 100.0, (z1 - z0) / 100.0), shadow)
        bump(key)

    hw = width / 2.0
    abox("road", -ln / 2.0, ln / 2.0, -hw, hw, top - 30.0, top, M["asphalt"])
    if plan["kerbs"]:
        abox("kerb_l", -ln / 2.0, ln / 2.0, -hw - 15.0, -hw, top - 12.0, top + 15.0, M["concrete"])
        abox("kerb_r", -ln / 2.0, ln / 2.0, hw, hw + 15.0, top - 12.0, top + 14.0, M["concrete"])
        abox("dash", -150.0, 150.0, -7.5, 7.5, top + 0.5, top + 1.5, M["white"], False)
    mine_add(cx, cy, ang, ln / 2.0, hw + 15.0, top - 60.0, top + 600.0)
    # Grass verges each side where the dirt beside the kerb is clear.
    for sgn in (-1.0, 1.0):
        vx, vy = w(0.0, sgn * (hw + 90.0))
        vzs = [dry_ground(clear, vx + dx, vy + dy) for (dx, dy) in
               ((-200.0 * ca, -200.0 * sa), (0.0, 0.0), (200.0 * ca, 200.0 * sa))]
        if None in vzs or max(vzs) - min(vzs) > 120.0:
            continue
        vtop = max(vzs) + 3.0
        if vtop > top + 13.0:
            continue
        vex0, vex1, vey0, vey1 = world_aabb(vx, vy, ang, ln / 2.0, 75.0)
        if mine_hit(vex0, vex1, vey0, vey1, vtop - 40.0, vtop + 120.0):
            continue
        if not clear.is_clear(vex0, vex1, vey0, vey1, vtop - 40.0, vtop + 120.0, 10.0,
                              "verge at %.0f,%.0f" % (vx, vy)):
            continue
        abox("verge", -ln / 2.0, ln / 2.0, sgn * (hw + 15.0), sgn * (hw + 165.0),
             vtop - 24.0, vtop, M["lawn"])
        mine_add(vx, vy, ang, ln / 2.0, 75.0, vtop - 40.0, vtop + 120.0)
        bump("verges")


def build_junction(bt, clear, cx, cy, what):
    """700 cm asphalt square over a link joint, a touch above the link tops."""
    pts = [(cx + dx, cy + dy) for dx in (-350.0, 0.0, 350.0) for dy in (-350.0, 0.0, 350.0)]
    base = level_top(clear, pts)
    if base is None:
        log("skip %s: no level ground" % what)
        return False
    top = base + 5.0
    if not corners_in_area(cx, cy, 0.0, 350.0, 350.0):
        return False
    if not clear.is_clear(cx - 410.0, cx + 410.0, cy - 410.0, cy + 410.0, top - 60.0, top + 400.0, 30.0, what):
        return False
    bt.add("junction", CUBE, M["asphalt"], xform(cx, cy, top - 15.0, 0.0, 7.0, 7.0, 0.3), True)
    bump("junctions")
    MINE.append((cx - 350.0, cx + 350.0, cy - 350.0, cy + 350.0, top - 60.0, top + 400.0))
    return True


def build_pad(bt, clear, cx, cy, ang, open_side, what):
    """12 x 12 m turning pad, kerbed on three sides, open toward the road."""
    top = slice_top(clear, cx, cy, ang, 1200.0, 1200.0)
    if top is None:
        log("skip %s: no level ground" % what)
        return False
    if not corners_in_area(cx, cy, ang, 615.0, 615.0):
        return False
    if not clear.is_clear(cx - 700.0, cx + 700.0, cy - 700.0, cy + 700.0, top - 60.0, top + 400.0, 30.0,
                          what):
        return False
    if mine_hit(cx - 615.0, cx + 615.0, cy - 615.0, cy + 615.0, top - 60.0, top + 400.0):
        log("skip %s: overlaps my own road" % what)
        return False
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def w(lx, ly):
        return cx + ca * lx - sa * ly, cy + sa * lx + ca * ly

    def abox(key, lx0, lx1, ly0, ly1, z0, z1, mat, shadow=True):
        lx0, lx1 = sorted((lx0, lx1))
        ly0, ly1 = sorted((ly0, ly1))
        if lx1 - lx0 < 1.0 or ly1 - ly0 < 1.0 or z1 - z0 < 1.0:
            return
        wx, wy = w((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        bt.add(key, CUBE, mat, xform(wx, wy, (z0 + z1) / 2.0, ang,
                                    (lx1 - lx0) / 100.0, (ly1 - ly0) / 100.0, (z1 - z0) / 100.0), shadow)
        bump(key)

    abox("pad", -600.0, 600.0, -600.0, 600.0, top - 30.0, top, M["asphalt"])
    for key, side, a0, a1, b0, b1, zt in (
            ("padk_n", 0, -600.0, 600.0, -615.0, -600.0, top + 15.0),
            ("padk_s", 2, -600.0, 600.0, 600.0, 615.0, top + 14.0),
            ("padk_w", 3, -615.0, -600.0, -600.0, 600.0, top + 13.0),
            ("padk_e", 1, 600.0, 615.0, -600.0, 600.0, top + 12.0)):
        if side == open_side:
            continue
        abox(key, a0, a1, b0, b1, top - 12.0, zt, M["concrete"])
    mine_add(cx, cy, ang, 615.0, 615.0, top - 60.0, top + 400.0)
    bump("pads")
    log("pad: 12 m turning place at %.0f,%.0f (open side %d)" % (cx, cy, open_side))
    return True


def sidewalk_top(clear, block_pt, edge_pt, street_top):
    """The sidewalk's top at a tie: the highest ground sampled from the block line to the kerb."""
    zs = []
    for t in (0.0, 0.5, 1.0):
        px = block_pt[0] + (edge_pt[0] - block_pt[0]) * t
        py = block_pt[1] + (edge_pt[1] - block_pt[1]) * t
        z = dry_ground(clear, px, py)
        if z is not None:
            zs.append(z)
    return max(zs + [street_top + 15.0])


def build_apron(bt, clear, block_pt, edge_pt, street_top, width=450.0):
    """Driveway apron across the sidewalk plus a three-step dropped kerb into the street."""
    bx, by = block_pt
    ex, ey = edge_pt
    dx, dy = ex - bx, ey - by
    dist = math.hypot(dx, dy)
    if dist < 100.0:
        return False
    ux, uy = dx / dist, dy / dist
    ang = math.degrees(math.atan2(uy, ux))
    za = sidewalk_top(clear, block_pt, edge_pt, street_top) + 0.5

    def put(key, c0, c1, z0, z1, mat, shadow=True):
        cx, cy = bx + ux * (c0 + c1) / 2.0, by + uy * (c0 + c1) / 2.0
        hx = (c1 - c0) / 2.0
        x0, x1, y0, y1 = world_aabb(cx, cy, ang, hx, width / 2.0)
        if not (in_area(x0, y0) and in_area(x1, y1)):
            return False
        if mine_hit(x0, x1, y0, y1, z0, z1):
            return False
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, 10.0, "apron %s" % key):
            return False
        bt.add(key, CUBE, mat, xform(cx, cy, (z0 + z1) / 2.0, ang, (c1 - c0) / 100.0,
                                    width / 100.0, (z1 - z0) / 100.0), shadow)
        mine_add(cx, cy, ang, hx, width / 2.0, z0, z1)
        bump(key)
        return True

    ok = put("apron", 0.0, dist, za - 10.0, za, M["pave"])
    # dropped kerb: three 40 cm steps from the apron down to the street
    for k in range(3):
        zt = za - 5.0 * (k + 1)
        if zt <= street_top + 0.5:
            zt = street_top + 0.5
        put("apron_step", dist + 40.0 * k, dist + 40.0 * (k + 1), street_top - 35.0, zt,
            M["concrete"] if k < 2 else M["pave"])
    return ok


# ------------------------------------------------------------------ garden + garage
def shrub(bt, rng, x, y, g, s=1.0):
    """One uneven shrub: a soil ring and 3-5 leaf blobs in mixed greens, never a ball."""
    bt.add("bed", CUBE, M["soil"],
           xform(x, y, g + 8.0, rng.uniform(0, 90), 1.6 * s, 1.6 * s, 0.32), True)
    bump("beds")
    for k in range(rng.randint(3, 5)):
        lk = LEAF_KEYS[(k + rng.randint(0, 3)) % len(LEAF_KEYS)]
        bx, by = x + rng.uniform(-42, 42) * s, y + rng.uniform(-42, 42) * s
        bw, bh = rng.uniform(55, 105) * s, rng.uniform(45, 80) * s
        bt.add("shrub_" + lk, SPHERE, M[lk],
               xform(bx, by, g + 16.0 + bh * 0.45 + k * 8.0, rng.uniform(0, 180),
                     bw / 100.0, bw / 100.0 * rng.uniform(0.8, 1.1), bh / 100.0), True)
        bump("shrubs")


def tree(bt, rng, x, y, g, s=1.0):
    """One small garden tree: flared trunk, forked stem, 4-6 leaf blobs in mixed greens."""
    h = rng.uniform(380, 520) * s
    bt.add("troots", CYL, M["stonedark"], xform(x, y, g + 25.0, 0.0, 0.55 * s, 0.55 * s, 0.5), True)
    bt.add("trunk", CYL, M["stonedark"],
           xform(x, y, g + h * 0.30, rng.uniform(0, 360), 0.34 * s, 0.34 * s, h * 0.60 / 100.0), True)
    bump("trees")
    bump("trunks", 2)
    for _ in range(rng.randint(4, 6)):
        lk = LEAF_KEYS[rng.randint(0, 3)]
        bx, by = x + rng.uniform(-110, 110) * s, y + rng.uniform(-110, 110) * s
        bw = rng.uniform(120, 220) * s
        bt.add("crown_" + lk, SPHERE, M[lk],
               xform(bx, by, g + h * rng.uniform(0.62, 1.02), rng.uniform(0, 180), bw / 100.0,
                     bw / 100.0 * rng.uniform(0.75, 1.0), bw / 100.0 * rng.uniform(0.6, 0.8)), True)
        bump("crowns")


def plot(bt, clear, rng, g, road_pts):
    """Wall, gate, path, drive, detached garage, beds, trees and a lawn ring for one house."""
    x, y, yaw = g["x"], g["y"], g["yaw"]
    w, _, _ = frame(x, y, yaw)
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    hw, hd = g["w"] / 2.0, g["d"] / 2.0
    here = "garden at %.0f,%.0f" % (x, y)
    ring = 650.0

    ring_pts = [w(lx, ly) for lx in (-hw - ring, hw + ring) for ly in (-hd - ring, hd + ring)]
    ring_pts += [w(0.0, -hd - ring), w(0.0, hd + ring), w(-hw - ring, 0.0), w(hw + ring, 0.0)]
    base = level_top(clear, ring_pts)
    if base is None:
        log("skip %s: no level dry ground round the house" % here)
        return False
    lawn_top = base + 4.0

    def check(lx0, lx1, ly0, ly1, z0, z1, what):
        lx0, lx1 = sorted((lx0, lx1))
        ly0, ly1 = sorted((ly0, ly1))
        if lx1 - lx0 < 1.0 or ly1 - ly0 < 1.0 or z1 - z0 < 1.0:
            return False
        wx, wy = w((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        if not corners_in_area(wx, wy, yaw, (lx1 - lx0) / 2.0, (ly1 - ly0) / 2.0):
            return False
        e = world_aabb(wx, wy, yaw, (lx1 - lx0) / 2.0, (ly1 - ly0) / 2.0)
        if mine_hit(e[0], e[1], e[2], e[3], z0, z1):
            return False
        return clear.is_clear(e[0], e[1], e[2], e[3], z0, z1, 10.0, "%s %s" % (here, what))

    def put(key, lx0, lx1, ly0, ly1, z0, z1, mat, shadow=True):
        lx0, lx1 = sorted((lx0, lx1))
        ly0, ly1 = sorted((ly0, ly1))
        wx, wy = w((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        bt.add(key, CUBE, mat, xform(wx, wy, (z0 + z1) / 2.0, yaw,
                                    (lx1 - lx0) / 100.0, (ly1 - ly0) / 100.0, (z1 - z0) / 100.0), shadow)
        bump(key)
        mine_add(wx, wy, yaw, (lx1 - lx0) / 2.0, (ly1 - ly0) / 2.0, z0, z1)

    # Which side faces the road?
    facing = -hd
    if road_pts:
        best, bd = None, 1e18
        for (rx, ry) in road_pts:
            dx, dy = rx - x, ry - y
            lx, ly = ca * dx + sa * dy, -sa * dx + ca * dy
            dd = math.hypot(lx, ly)
            if dd < bd:
                bd, best = dd, (lx, ly)
        if best is not None:
            lx, ly = best
            if abs(lx) > abs(ly):
                facing = hw if lx > 0 else -hw
            else:
                facing = hd if ly > 0 else -hd
    front_is_y = abs(facing) == hd
    fsgn = 1.0 if facing > 0 else -1.0

    # Detached garage on a clear side of the house, door to the front.
    garage_side = None
    for side in (1.0, -1.0):
        if front_is_y:
            gcx, gcy = side * (hw + ring * 0.62), fsgn * (hd * 0.20)
            door = (0.0, fsgn)
        else:
            gcx, gcy = fsgn * (hw * 0.20), side * (hd + ring * 0.62)
            door = (fsgn, 0.0)
        wx, wy = w(gcx, gcy)
        gyaw = yaw + math.degrees(math.atan2(door[1], door[0]))
        if build_garage(bt, clear, rng, wx, wy, gyaw, here, grade=lawn_top):
            garage_side = (gcx, gcy, door)
            break
    if garage_side is None:
        log("note %s: no clear spot for a garage" % here)

    # Wall line on the road side, with a gate gap and a drive gap.
    wall_h = lawn_top + 55.0
    drive_lat = None
    if garage_side is not None:
        drive_lat = garage_side[0] if front_is_y else garage_side[1]
    gaps = [(-130.0, 130.0)]
    if drive_lat is not None:
        gaps.append((drive_lat - 190.0, drive_lat + 190.0))
    gaps.sort()

    def wall_runs(a0, a1):
        runs, cur = [], a0
        for (g0, g1) in gaps:
            if g1 <= cur or g0 >= a1:
                continue
            if g0 > cur:
                runs.append((cur, g0))
            cur = max(cur, g1)
        if cur < a1:
            runs.append((cur, a1))
        return runs

    def pier_at(u, along_y):
        if along_y:
            ok = check(u - 20.0, u + 20.0, fy - 20.0, fy + 20.0, lawn_top - 40.0, wall_h + 30.0, "pier")
            if ok:
                put("pier", u - 20.0, u + 20.0, fy - 20.0, fy + 20.0, lawn_top - 40.0, wall_h + 30.0,
                    M["white"])
                put("piercap", u - 24.0, u + 24.0, fy - 24.0, fy + 24.0, wall_h + 30.0, wall_h + 36.0,
                    M["stonedark"])
        else:
            ok = check(fx - 20.0, fx + 20.0, u - 20.0, u + 20.0, lawn_top - 40.0, wall_h + 30.0, "pier")
            if ok:
                put("pier", fx - 20.0, fx + 20.0, u - 20.0, u + 20.0, lawn_top - 40.0, wall_h + 30.0,
                    M["white"])
                put("piercap", fx - 24.0, fx + 24.0, u - 24.0, u + 24.0, wall_h + 30.0, wall_h + 36.0,
                    M["stonedark"])
        return ok

    wall_off = ring + 60.0
    fy = fsgn * (hd + wall_off) if front_is_y else 0.0
    fx = fsgn * (hw + wall_off) if not front_is_y else 0.0
    pier_us = [-155.0, 155.0] + ([(drive_lat - 215.0), (drive_lat + 215.0)] if drive_lat is not None else [])
    for u in pier_us:
        if pier_at(u, front_is_y) and abs(abs(u) - 155.0) < 1.0:
            # A small lantern on each gate pier (emissive lens, no light actor).
            if front_is_y:
                if check(u - 6.0, u + 6.0, fy + 19.0, fy + 33.0, wall_h + 36.0, wall_h + 52.0, "gate lamp"):
                    put("gate_lamp", u - 5.0, u + 5.0, fy + 20.0, fy + 30.0, wall_h + 36.0, wall_h + 52.0,
                        M["dark"])
                    put("gate_lens", u - 3.0, u + 3.0, fy + 30.0, fy + 32.0, wall_h + 40.0, wall_h + 50.0,
                        M["glow"], False)
            else:
                if check(fx + 19.0, fx + 33.0, u - 6.0, u + 6.0, wall_h + 36.0, wall_h + 52.0, "gate lamp"):
                    put("gate_lamp", fx + 20.0, fx + 30.0, u - 5.0, u + 5.0, wall_h + 36.0, wall_h + 52.0,
                        M["dark"])
                    put("gate_lens", fx + 30.0, fx + 32.0, u - 3.0, u + 3.0, wall_h + 40.0, wall_h + 50.0,
                        M["glow"], False)
    if front_is_y:
        for (a0, a1) in wall_runs(-hw - ring, hw + ring):
            if check(a0, a1, fy - 19.0, fy + 19.0, lawn_top - 40.0, wall_h + 4.0, "wall"):
                put("wall", a0, a1, fy - 15.0, fy + 15.0, lawn_top - 40.0, wall_h, M["stone"])
                put("wallcap", a0, a1, fy - 19.0, fy + 19.0, wall_h, wall_h + 4.0, M["stonedark"])
    else:
        for (a0, a1) in wall_runs(-hd - ring, hd + ring):
            if check(fx - 19.0, fx + 19.0, a0, a1, lawn_top - 40.0, wall_h + 4.0, "wall"):
                put("wall", fx - 15.0, fx + 15.0, a0, a1, lawn_top - 40.0, wall_h, M["stone"])
                put("wallcap", fx - 19.0, fx + 19.0, a0, a1, wall_h, wall_h + 4.0, M["stonedark"])

    # Paved path from the gate to the house.
    for (p0, p1) in split_seg(facing + fsgn * 60.0, 0.0, 200.0):
        q0, q1 = sorted((p0, p1))
        if q1 - q0 < 50.0:
            continue
        if front_is_y:
            if check(-75.0, 75.0, q0, q1, lawn_top - 26.0, lawn_top + 0.5, "path"):
                put("path", -75.0, 75.0, q0, q1, lawn_top - 26.0, lawn_top + 0.5, M["pavelight"])
                bump("paths")
        else:
            if check(q0, q1, -75.0, 75.0, lawn_top - 26.0, lawn_top + 0.5, "path"):
                put("path", q0, q1, -75.0, 75.0, lawn_top - 26.0, lawn_top + 0.5, M["pavelight"])
                bump("paths")

    # Drive from the garage door through the wall gap to the plot edge.
    if drive_lat is not None:
        if front_is_y:
            dd0 = garage_side[1] + fsgn * 340.0
            dd1 = fsgn * (hd + wall_off + 15.0)
        else:
            dd0 = garage_side[0] + fsgn * 340.0
            dd1 = fsgn * (hw + wall_off + 15.0)
        a, b = sorted((dd0, dd1))
        for (p0, p1) in split_seg(a, b, 250.0):
            if front_is_y:
                if check(drive_lat - 160.0, drive_lat + 160.0, p0, p1, lawn_top - 26.0, lawn_top + 0.5, "drive"):
                    put("drive", drive_lat - 160.0, drive_lat + 160.0, p0, p1, lawn_top - 26.0, lawn_top + 0.5,
                        M["pave"])
                    bump("drives")
            else:
                if check(p0, p1, drive_lat - 160.0, drive_lat + 160.0, lawn_top - 26.0, lawn_top + 0.5, "drive"):
                    put("drive", p0, p1, drive_lat - 160.0, drive_lat + 160.0, lawn_top - 26.0, lawn_top + 0.5,
                        M["pave"])
                    bump("drives")

    # Foundation beds on the flanks.
    bed_top = lawn_top + 14.0
    bed_xs = []
    for sgn in (-1.0, 1.0):
        bx = sgn * (hw + 120.0)
        if check(bx - 100.0, bx + 100.0, -hd + 100.0, hd - 100.0, lawn_top - 26.0, bed_top + 120.0, "bedline"):
            put("bedline", bx - 65.0, bx + 65.0, -hd + 100.0, hd - 100.0, lawn_top - 26.0, bed_top, M["soil"])
            bed_xs.append(bx)

    # Trees.
    planted = 0
    for (sx, sy) in (w(-hw - 430.0, hd + 430.0), w(hw + 430.0, hd + 430.0), w(-hw - 460.0, -hd - 160.0)):
        if planted >= 2:
            break
        gz = dry_ground(clear, sx, sy)
        if gz is None or abs(gz - lawn_top) > 120.0:
            continue
        if mine_hit(sx - 160.0, sx + 160.0, sy - 160.0, sy + 160.0, gz, gz + 700.0):
            continue
        if clear.is_clear(sx - 160.0, sx + 160.0, sy - 160.0, sy + 160.0, gz, gz + 700.0, 10.0,
                          "%s tree" % here):
            tree(bt, rng, sx, sy, gz, rng.uniform(0.8, 1.1))
            MINE.append((sx - 160.0, sx + 160.0, sy - 160.0, sy + 160.0, gz + 150.0, gz + 700.0))
            planted += 1

    # Lawn ring in short segments, skipping every claimed corridor.
    lawn_ok = 0
    outer = ring + 40.0
    strips = [(-hw - outer, -hw - 60.0, -hd - outer, hd + outer),
              (hw + 60.0, hw + outer, -hd - outer, hd + outer),
              (-hw - 60.0, hw + 60.0, -hd - outer, -hd - 60.0),
              (-hw - 60.0, hw + 60.0, hd + 60.0, hd + outer)]
    for (a0, a1, b0, b1) in strips:
        for (p0, p1, q0, q1) in split_rect(a0, a1, b0, b1, 300.0):
            if check(p0, p1, q0, q1, lawn_top - 26.0, lawn_top, "lawn"):
                put("lawn", p0, p1, q0, q1, lawn_top - 26.0, lawn_top, M["lawn"])
                lawn_ok += 1
    if lawn_ok == 0:
        log("skip %s: no lawn segment clear" % here)
        return False

    # Shrubs on the bedlines.
    for bx in bed_xs:
        for k in range(max(2, int((2.0 * hd - 200.0) // 260.0))):
            ly = -hd + 220.0 + k * 260.0
            if ly > hd - 220.0:
                break
            sx, sy = w(bx, ly)
            gz = dry_ground(clear, sx, sy)
            if gz is None:
                continue
            shrub(bt, rng, sx, sy, max(gz, lawn_top) - 4.0, rng.uniform(0.8, 1.1))
    bump("gardens")
    log("garden at %.0f,%.0f: %d lawn segments, %d trees, wall+gate, path%s"
        % (x, y, lawn_ok, planted, ", garage+drive" if garage_side is not None else ""))
    return True


def build_garage(bt, clear, rng, cx, cy, yaw, here, grade=None):
    """A real two-car garage: stone walls, ribbed dark door under a lit sconce, side door, coping, flat roof."""
    W, D, H = 700.0, 680.0, 330.0
    e = world_aabb(cx, cy, yaw, D / 2.0 + 16.0, W / 2.0 + 16.0)
    if not corners_in_area(cx, cy, yaw, D / 2.0 + 16.0, W / 2.0 + 16.0):
        return False
    gz = level_top(clear, [(cx + dx, cy + dy) for dx in (-D / 2.0, 0.0, D / 2.0)
                           for dy in (-W / 2.0, 0.0, W / 2.0)])
    if gz is None:
        return False
    if mine_hit(e[0], e[1], e[2], e[3], gz - 5.0, gz + H + 80.0):
        return False
    if not clear.is_clear(e[0], e[1], e[2], e[3], gz - 5.0, gz + H + 80.0, 20.0, "%s garage" % here):
        return False
    base = max(gz + 2.0, grade if grade is not None else gz + 2.0)
    top = base + H
    w, _, _ = frame(cx, cy, yaw)

    def put(key, lx0, lx1, ly0, ly1, z0, z1, mat, shadow=True):
        lx0, lx1 = sorted((lx0, lx1))
        ly0, ly1 = sorted((ly0, ly1))
        if lx1 - lx0 < 0.5 or ly1 - ly0 < 0.5 or z1 - z0 < 0.5:
            return
        wx, wy = w((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        bt.add(key, CUBE, mat, xform(wx, wy, (z0 + z1) / 2.0, yaw,
                                    (lx1 - lx0) / 100.0, (ly1 - ly0) / 100.0, (z1 - z0) / 100.0), shadow)
        bump(key)

    hd, hw = D / 2.0, W / 2.0
    put("g_plinth", -hd - 10.0, hd + 10.0, -hw - 10.0, hw + 10.0, gz - 2.0, base, M["concrete"])
    put("g_floor", -hd, hd, -hw, hw, base, base + 4.0, M["concrete"])
    # side and back walls
    put("g_wall", -hd, hd, -hw, -hw + 10.0, base, top, M["white"])
    put("g_wall", -hd, hd, hw - 10.0, hw, base, top, M["white"])
    put("g_wall", -hd, -hd + 10.0, -hw + 10.0, hw - 10.0, base, top, M["white"])
    # front wall round a 520 x 240 door
    put("g_wall", hd - 10.0, hd, -hw + 10.0, -260.0, base, top, M["white"])
    put("g_wall", hd - 10.0, hd, 260.0, hw - 10.0, base, top, M["white"])
    put("g_lintel", hd - 10.0, hd, -260.0, 260.0, base + 240.0, top, M["white"])
    # door: five dark slats in a stone surround, recessed
    for k in range(5):
        z0 = base + 6.0 + k * 46.0
        put("g_door", hd - 18.0, hd - 6.0, -245.0, 245.0, z0, z0 + 42.0, M["dark"])
    put("g_handle", hd - 4.0, hd - 1.0, -30.0, 30.0, base + 20.0, base + 24.0, M["steel"])
    put("g_plaque", hd, hd + 2.5, -hw + 45.0, -hw + 85.0, base + 170.0, base + 200.0, M["stonedark"])
    put("g_plaque_num", hd + 2.5, hd + 3.0, -hw + 55.0, -hw + 75.0, base + 178.0, base + 192.0, M["white"])
    put("g_frame", hd - 4.0, hd + 2.0, -262.0, -250.0, base, base + 246.0, M["stonedark"])
    put("g_frame", hd - 4.0, hd + 2.0, 250.0, 262.0, base, base + 246.0, M["stonedark"])
    put("g_frame", hd - 4.0, hd + 2.0, -262.0, 262.0, base + 240.0, base + 246.0, M["stonedark"])
    # side door and window
    put("g_sdoor", -hd + 4.0, -hd - 2.0, 120.0, 210.0, base, base + 210.0, M["glass"])
    put("g_sdoor_frame", -hd + 6.0, -hd - 4.0, 112.0, 118.0, base, base + 214.0, M["stonedark"])
    put("g_sdoor_frame", -hd + 6.0, -hd - 4.0, 212.0, 218.0, base, base + 214.0, M["stonedark"])
    put("g_win", hd - 300.0, hd - 120.0, hw - 4.0, hw + 2.0, base + 120.0, base + 210.0, M["glass"])
    # corner pilasters, fascia band, roof and coping
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            put("g_pilaster", sx * (hd - 6.0), sx * (hd + 2.0), sy * (hw - 6.0), sy * (hw + 2.0),
                base, top + 6.0, M["stone"])
    put("g_fascia", hd - 2.0, hd + 2.0, -hw, hw, top - 26.0, top - 6.0, M["dark"])
    # a shadow reveal round the walls at mid height, 1 cm proud
    put("g_reveal", -hd - 1.0, hd + 1.0, -hw - 1.0, -hw, base + 150.0, base + 153.0, M["stonedark"])
    put("g_reveal", -hd - 1.0, hd + 1.0, hw, hw + 1.0, base + 150.0, base + 153.0, M["stonedark"])
    put("g_reveal", -hd - 1.0, -hd, -hw, hw, base + 150.0, base + 153.0, M["stonedark"])
    put("g_roof", -hd - 8.0, hd + 8.0, -hw - 8.0, hw + 8.0, top, top + 10.0, M["dark"])
    put("g_coping", -hd - 12.0, hd + 12.0, -hw - 12.0, hw + 12.0, top + 9.5, top + 17.0, M["white"])
    # lit sconce over the door (emissive lens, no light actor)
    put("g_sconce", hd + 2.0, hd + 12.0, -22.0, 22.0, base + 268.0, base + 280.0, M["dark"])
    put("g_lens", hd + 12.0, hd + 14.0, -16.0, 16.0, base + 269.0, base + 279.0, M["glow"], False)
    mine_add(cx, cy, yaw, hd + 12.0, hw + 12.0, gz - 5.0, base + H + 80.0)
    bump("garages")
    return True


# ------------------------------------------------------------------ lamps
def lamp(bt, clear, x, y, g):
    """One 6 m lane lamp: pole, arm, head and a glow lens (no light actor)."""
    if mine_hit(x - 40.0, x + 40.0, y - 40.0, y + 40.0, g, g + 640.0):
        return False
    if not in_area(x, y) or not in_area(x + 190.0, y):
        return False
    if not clear.is_clear(x - 40.0, x + 190.0, y - 40.0, y + 40.0, g, g + 640.0, 10.0,
                          "lamp at %.0f,%.0f" % (x, y)):
        return False
    bt.add("pole", CYL, M["dark"], xform(x, y, g + 300.0, 0.0, 0.18, 0.18, 6.0), True)
    bt.add("arm", CUBE, M["dark"], xform(x + 70.0, y, g + 590.0, 0.0, 1.6, 0.12, 0.12), True)
    bt.add("head", CUBE, M["dark"], xform(x + 140.0, y, g + 585.0, 0.0, 0.7, 0.3, 0.18), True)
    bt.add("lens", CUBE, M["glow"], xform(x + 140.0, y, g + 574.0, 0.0, 0.55, 0.22, 0.08), False)
    bump("lamps")
    MINE.append((x - 40.0, x + 40.0, y - 40.0, y + 40.0, g, g + 640.0))
    return True


# ------------------------------------------------------------------ hamlet lanes
def build_hamlet(bt, clear, streets, ends, circles):
    """Link every cul-de-sac / stub tip to a street (or to an already linked node).

    Returns (road points, lamp points): road points are slice centres for aiming gardens and lamps,
    lamp points are just off the kerb so a lamp never stands in a lane."""
    nodes = [(x, y) for (x, y) in circles] + [(x, y) for (x, y) in ends]
    if not nodes:
        log("no stub ends or circles found: no lanes")
        return [], []
    circle_set = set((round(x), round(y)) for (x, y) in circles)
    links = []
    for (nx, ny) in nodes:
        cands = streets.candidates(nx, ny)[:3]
        if cands:
            links.append({"a": (nx, ny), "targets": cands, "kind": "street", "len": cands[0][3]})
    # Drop duplicate links (same midpoint).
    uniq = []
    for l in sorted(links, key=lambda q: q["len"]):
        bpt = l["b"] if "b" in l else l["targets"][0][0]
        mid = ((l["a"][0] + bpt[0]) / 2.0, (l["a"][1] + bpt[1]) / 2.0)
        if all(math.hypot(mid[0] - ((m["a"][0] + (m["b"] if "b" in m else m["targets"][0][0])[0]) / 2.0),
                          mid[1] - ((m["a"][1] + (m["b"] if "b" in m else m["targets"][0][0])[1]) / 2.0)) > 1200.0
               for m in uniq):
            uniq.append(l)
    road_pts = []
    lamp_pts = []
    node_links = {}
    built_links = 0

    def try_link(l):
        nonlocal built_links
        if l["kind"] == "street":
            ax, ay = l["a"]
            for ((bx, by), (ex, ey), top, _d) in l["targets"]:
                ramp = sidewalk_top(clear, (bx, by), (ex, ey), top)
                plan = plan_link(clear, ax, ay, bx, by, 450.0, "lane", ramp_to=ramp)
                good = [p for p in plan if p is not None]
                if not plan or len(good) < max(1, len(plan) // 2):
                    log("lane %.0f,%.0f -> street %.0f,%.0f: only %d/%d slices clear"
                        % (ax, ay, bx, by, len(good), len(plan)))
                    continue
                for p in good:
                    build_road_slice(bt, clear, p)
                    road_pts.append((p["cx"], p["cy"]))
                    ca, sa = math.cos(math.radians(p["ang"])), math.sin(math.radians(p["ang"]))
                    for sgn in (-1.0, 1.0):
                        lamp_pts.append((p["cx"] - sa * sgn * (p["width"] / 2.0 + 120.0),
                                         p["cy"] + ca * sgn * (p["width"] / 2.0 + 120.0)))
                built_links += 1
                bump("links")
                for key in ((round(ax), round(ay)), (round(bx), round(by))):
                    node_links[key] = node_links.get(key, 0) + 1
                log("lane %.0f,%.0f -> street %.0f,%.0f: %d/%d slices"
                    % (ax, ay, bx, by, len(good), len(plan)))
                build_apron(bt, clear, (bx, by), (ex, ey), top)
                return True
            bump("lane_skipped")
            return False
        ax, ay = l["a"]
        bx, by = l["b"]
        plan = plan_link(clear, ax, ay, bx, by, 450.0, "lane")
        good = [p for p in plan if p is not None]
        if not plan or len(good) < max(1, len(plan) // 2):
            log("lane %.0f,%.0f -> %.0f,%.0f: only %d/%d slices clear, skipped"
                % (ax, ay, bx, by, len(good), len(plan)))
            bump("lane_skipped")
            return False
        for p in good:
            build_road_slice(bt, clear, p)
            road_pts.append((p["cx"], p["cy"]))
            ca, sa = math.cos(math.radians(p["ang"])), math.sin(math.radians(p["ang"]))
            for sgn in (-1.0, 1.0):
                lamp_pts.append((p["cx"] - sa * sgn * (p["width"] / 2.0 + 120.0),
                                 p["cy"] + ca * sgn * (p["width"] / 2.0 + 120.0)))
        built_links += 1
        bump("links")
        for key in ((round(ax), round(ay)), (round(bx), round(by))):
            node_links[key] = node_links.get(key, 0) + 1
        log("lane %.0f,%.0f -> %.0f,%.0f (node): %d/%d slices"
            % (ax, ay, bx, by, len(good), len(plan)))
        return True

    for l in uniq[:40]:
        try_link(l)
    # Second pass: any node still unconnected links to the nearest connected node.
    connected = [p for p in nodes if node_links.get((round(p[0]), round(p[1])), 0) >= 1]
    for (nx, ny) in nodes:
        if node_links.get((round(nx), round(ny)), 0) >= 1 or not connected:
            continue
        near = min(connected, key=lambda p: math.hypot(p[0] - nx, p[1] - ny))
        if math.hypot(near[0] - nx, near[1] - ny) < 12000.0:
            try_link({"a": (nx, ny), "b": near, "edge": None, "top": None, "kind": "node",
                      "len": math.hypot(near[0] - nx, near[1] - ny)})
    # Junction squares where two links meet.
    for (nx, ny) in nodes:
        if node_links.get((round(nx), round(ny)), 0) >= 2 and (round(nx), round(ny)) not in circle_set:
            if build_junction(bt, clear, nx, ny, "junction at %.0f,%.0f" % (nx, ny)):
                road_pts.append((nx, ny))
    # Turning pads past dead tips that have no circle.
    for (ex, ey) in ends:
        if any(math.hypot(ex - cx, ey - cy) < 900.0 for (cx, cy) in circles):
            continue
        if node_links.get((round(ex), round(ey)), 0) >= 1:
            continue
        # The pad centre sits 650 cm past the tip, open toward it.
        px, py = ex + 650.0, ey
        ang = math.degrees(math.atan2(ey - py, ex - px))
        build_pad(bt, clear, px, py, ang, 1, "turning pad at %.0f,%.0f" % (px, py))
    log("hamlet: %d links built" % built_links)
    return road_pts, lamp_pts


# ------------------------------------------------------------------ main
def main():
    ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    load_assets()

    doomed = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in doomed:
        try:
            ea.destroy_actor(a)
        except Exception as e:  # noqa: BLE001
            log("destroy %s failed: %s" % (a.get_actor_label(), e))
    log("removed %d old %s actors" % (len(doomed), P))
    bump("removed", len(doomed))

    clear = CC.Clearance(own_prefix=P, log=log)
    bt = Batch()
    rng = random.Random(24013)

    stub_boxes = discover_stubs(ea)
    ends, circles = stub_ends(stub_boxes)
    nodes = list(circles) + list(ends)
    anchors = discover_houses(ea, nodes)
    if not anchors:
        anchors = blob_houses(clear, nodes)
    streets = Streets(ea, clear)

    road_pts, lamp_pts = build_hamlet(bt, clear, streets, ends, circles)
    for (x0, x1, y0, y1, _top) in streets.rects:
        for xx in (x0, x1):
            for yy in (y0, y1):
                if in_area(xx, yy):
                    road_pts.append((xx, yy))

    for g in anchors:
        try:
            plot(bt, clear, rng, g, road_pts)
        except Exception:  # noqa: BLE001 - one bad plot never stops the run
            log("plot at %.0f,%.0f failed: %s"
                % (g["x"], g["y"], traceback.format_exc(limit=3).replace("\n", " | ")))
            bump("plot_failed")

    placed = 0
    seen = []
    for (lx, ly) in lamp_pts:
        if any(math.hypot(lx - sx, ly - sy) < 2400.0 for (sx, sy) in seen):
            continue
        gz = dry_ground(clear, lx, ly)
        if gz is None:
            continue
        if lamp(bt, clear, lx, ly, gz):
            placed += 1
            seen.append((lx, ly))
    log("lamps: %d placed" % placed)

    n_act, n_inst = bt.flush()
    log("built: %d actors, %d instances" % (n_act, n_inst))
    for key in sorted(COUNT):
        log("count %s: %d" % (key, COUNT[key]))
    log("done")


try:
    main()
except Exception:  # noqa: BLE001 - the log must always land next to the script
    L.append(traceback.format_exc())
    print(traceback.format_exc())
finally:
    try:
        with open(LOG_PATH, "w", encoding="utf-8") as f:
            f.write("\n".join(L) + "\n")
    except Exception as e:  # noqa: BLE001
        print("log write failed: %s" % e)
