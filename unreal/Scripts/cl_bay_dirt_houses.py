"""cl_bay_dirt_houses: cleanup job 225 of the office swarm.

CLEANUP_NOTES.md, word for word:
"### Bay: Houses east of the neon pad sit on bare dirt
- **Where:** x 38500..50500, y -23000..-13000. Shot `05_east_pad_top.jpg`.
- **What's wrong:** The houses stand on raw dirt. Their short roads end in small circles that connect to nothing.
- **Done looks like:** The houses have gardens round them, and their road joins a street."

What it builds (label prefix cl225x_, folder City/Cleanup/Bay; engine shapes and
existing project materials only, no new assets, nothing hidden, nothing moved):
- Gardens round every house found in the rect: lawn panels edging the walls,
  soil beds with multi-blob shrubs along the fronts, one or two small trees,
  a low stone garden wall with a gate gap on the road side, and a paved path
  from the gate to the house.
- Hamlet roads that join a street: the stub ends (cul-de-sac circles) found at
  run time are linked into a chain, the chain is carried north to South Quay
  Street (the east pad's south edge street, y -10000..-8000) up a short ramp,
  dead ends without a circle get a 12 m turning pad, and every built length
  gets kerbs, centre dashes, grass verges and lane lamps. Joints between links
  get a junction square. The tie corridor x 38000..39500, y -13000..-8000 is
  the only ground outside the hamlet rect this touches. Where the ground is
  dry land inside the bay water plane's coarse plan rectangle the run uses
  allow_water=True and checks every spot against the real water surface
  itself (a trace hitting the water plane means water; dirt at -3800 is land).

Rules kept (City cleanup 209-262 + City build-out rules in RULES.md):
- Additions only. Destroys only actors whose label starts with cl225x_.
  Hides nothing. Never touches another script's actors.
- One city_clear.Clearance(own_prefix="cl225x_", allow_water=True); every
  piece (or 10 m road slice) is is_clear-checked before it is placed, and my
  own boxes are tracked exact (butt joints pass, overlaps never land), so a
  re-run's slices and segments never double up. Anything not clear, with no
  ground, on water, or too steep is skipped and logged.
- Everything stays inside x 38300..50700, y -23700..-12300 and stands on
  clear.ground(x, y). No light actors (emissive lens boxes only), no people,
  no real brands, no browns.
- Repeated parts are instanced (one ISM actor per part key and material).

Run in the live editor (PC session only):
    py "Scripts/cl_bay_dirt_houses.py"
Log: cl_bay_dirt_houses.txt next to this script.
"""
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

P = "cl225x_"
FOLDER = "City/Cleanup/Bay"
LOG_PATH = os.path.splitext(__file__)[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = -3750.0            # bay water surface (city_plan.py)
RX = (38300.0, 50700.0)  # work area (the note's rect plus a margin)
RY = (-23700.0, -12300.0)
HOUSE_RX = (38500.0, 50500.0)
HOUSE_RY = (-23000.0, -13000.0)
STREET_EDGE_Y = -10010.0  # South Quay Street's south edge (rect y -10000..-8000)
STREET_X0, STREET_X1 = 38500.0, 39400.0  # its east end, nearest the hamlet
RAMP_TOP = -3735.5      # street link climbs to the pad asphalt (levels.asphalt_top)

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

HOUSE_WORDS = ("house", "villa", "cottage", "bungalow", "home", "resid", "manor")
ROAD_WORDS = ("road", "street", "avenue", "lane", "asphalt", "drive", "circle",
               "cul", "turning", "court", "close")

L = []
COUNT = {}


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


_sds = [None]
_flagged = set()
M = {}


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
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
        blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
        so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    try:
        base = mat.get_base_material()
        if base is not None and base.get_path_name() not in _flagged:
            _flagged.add(base.get_path_name())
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


# ------------------------------------------------------------------ ground
def dry_ground(clear, x, y):
    """clear.ground, but only when the hit is not the bay water plane itself.

    The hamlet dirt sits near -3800, below the water surface, yet it is dry
    land (the water planes only cover the bay); a trace that hits the water
    plane reads within 5 cm of WZ and is rejected here."""
    try:
        z = clear.ground(x, y)
    except Exception:  # noqa: BLE001 - a failed trace only loses this sample
        return None
    if z is None:
        return None
    if abs(z - WZ) <= 5.0:
        return None
    return z


def level_top(clear, pts):
    """Shared level for ground points: the max once roof hits are thrown out.

    A sample more than 400 cm from the median is a roof or a pit, not the
    plot grade; without three agreeing samples there is no safe level."""
    zs = sample_grounds(clear, pts)
    if zs is None or len(zs) < 3:
        return None
    s = sorted(zs)
    med = s[len(s) // 2]
    filt = [z for z in zs if abs(z - med) <= 400.0]
    if len(filt) < 3:
        return None
    if max(filt) - min(filt) > 260.0:
        return None
    return max(filt)


def sample_grounds(clear, pts):
    zs = []
    for (x, y) in pts:
        z = dry_ground(clear, x, y)
        if z is None:
            return None
        zs.append(z)
    return zs


# ------------------------------------------------------------------ discovery
def in_rect(x, y, rx, ry, m=0.0):
    return rx[0] - m <= x <= rx[1] + m and ry[0] - m <= y <= ry[1] + m


def discover_houses(ea):
    """House anchors in the note's rect: x, y, yaw, footprint w/d from the instances."""
    found = []
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith(P):
            continue
        low = lab.lower()
        try:
            comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
        except Exception:  # noqa: BLE001
            continue
        if not comps:
            continue
        for c in comps:
            try:
                sm = c.static_mesh
                if sm is None:
                    continue
                bb = sm.get_bounding_box()
                ex = (bb.max.x - bb.min.x) / 2.0
                ey = (bb.max.y - bb.min.y) / 2.0
                if ex <= 0.0 or ey <= 0.0:
                    continue
                mn = sm.get_name().lower()
                n = c.get_instance_count()
            except Exception:  # noqa: BLE001
                continue
            for i in range(n):
                try:
                    t = c.get_instance_transform(i, True)
                    x, y = t.translation.x, t.translation.y
                    if not in_rect(x, y, HOUSE_RX, HOUSE_RY, 800.0):
                        continue
                    w = 2.0 * ex * abs(t.scale3d.x)
                    d = 2.0 * ey * abs(t.scale3d.y)
                    h = (bb.max.z - bb.min.z) * abs(t.scale3d.z)
                    if not (400.0 <= w <= 3200.0 and 400.0 <= d <= 3200.0
                            and 150.0 <= h <= 2500.0):
                        continue
                    if not (any(k in low for k in HOUSE_WORDS)
                            or any(k in mn for k in HOUSE_WORDS)):
                        continue
                    yaw = t.rotation.rotator().yaw
                    found.append({"x": x, "y": y, "yaw": yaw, "w": w, "d": d,
                                  "label": lab})
                except Exception:  # noqa: BLE001 - one bad instance never stops the scan
                    continue
    # De-duplicate: one anchor per house (several part actors can share a spot).
    anchors = []
    for f in found:
        if all(math.hypot(f["x"] - g["x"], f["y"] - g["y"]) > 800.0 for g in anchors):
            anchors.append(f)
    # Keep the biggest footprint per cluster (the house body, not a porch bit).
    for g in anchors:
        same = [f for f in found
                if math.hypot(f["x"] - g["x"], f["y"] - g["y"]) <= 800.0]
        big = max(same, key=lambda f: f["w"] * f["d"])
        g.update(x=big["x"], y=big["y"], yaw=big["yaw"], w=big["w"],
                 d=big["d"], label=big["label"])
    log("houses: %d anchors in x 38500..50500, y -23000..-13000" % len(anchors))
    for g in anchors:
        log("  house at %.0f,%.0f yaw %.0f footprint %.0fx%.0f (%s)"
            % (g["x"], g["y"], g["yaw"], g["w"], g["d"], g["label"]))
        bump("house_anchors")
    return anchors


def discover_stubs(ea):
    """Flat paving boxes (road stubs, drives, turning circles) in and round the hamlet."""
    boxes = []
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith(P) or not any(k in lab.lower() for k in ROAD_WORDS):
            continue
        try:
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
        except Exception:  # noqa: BLE001
            continue
        for c in comps:
            try:
                if isinstance(c, unreal.InstancedStaticMeshComponent):
                    sm = c.static_mesh
                    if sm is None:
                        continue
                    bb = sm.get_bounding_box()
                    lo, hi = bb.min, bb.max
                    corners = [unreal.Vector(v[0], v[1], v[2])
                               for v in ((lo.x, lo.y, lo.z), (lo.x, lo.y, hi.z),
                                         (lo.x, hi.y, lo.z), (lo.x, hi.y, hi.z),
                                         (hi.x, lo.y, lo.z), (hi.x, lo.y, hi.z),
                                         (hi.x, hi.y, lo.z), (hi.x, hi.y, hi.z))]
                    for i in range(c.get_instance_count()):
                        t = c.get_instance_transform(i, True)
                        pts = [t.transform_location(p) for p in corners]
                        b = (min(p.x for p in pts), max(p.x for p in pts),
                             min(p.y for p in pts), max(p.y for p in pts),
                             min(p.z for p in pts), max(p.z for p in pts))
                        if b[5] - b[4] > 60.0:
                            continue
                        cx, cy = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
                        if in_rect(cx, cy, RX, RY, 3000.0):
                            boxes.append(b)
                else:
                    o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                    b = (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y,
                         o.z - e.z, o.z + e.z)
                    if b[5] - b[4] > 60.0:
                        continue
                    cx, cy = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
                    if in_rect(cx, cy, RX, RY, 3000.0):
                        boxes.append(b)
            except Exception:  # noqa: BLE001 - one bad component never stops the scan
                continue
    log("stubs: %d flat paving boxes in/round the hamlet" % len(boxes))
    bump("stub_boxes", len(boxes))
    return boxes


def blob_scan(clear, anchors):
    """Fallback when no labelled house is found: cluster blocked plan cells into footprints."""
    if anchors:
        return anchors
    log("no labelled houses found; falling back to blocked-cell scan")
    cells = []
    gx = RX[0] + 250.0
    while gx <= RX[1]:
        gy = RY[0] + 250.0
        while gy <= RY[1]:
            gz = dry_ground(clear, gx, gy)
            if gz is not None and abs(gz - WZ) > 5.0:
                if clear.blocked_by(gx - 150.0, gx + 150.0, gy - 150.0,
                                    gy + 150.0, gz, gz + 900.0, 10.0) is not None:
                    # A thin trunk reads clear low down; a house wall does not.
                    if clear.blocked_by(gx - 50.0, gx + 50.0, gy - 50.0,
                                        gy + 50.0, gz, gz + 200.0, 0.0) is not None:
                        cells.append((gx, gy, gz))
            gy += 500.0
        gx += 500.0
    blobs = []
    for (cx, cy, cz) in cells:
        for b in blobs:
            if math.hypot(cx - b["x"], cy - b["y"]) < 1800.0:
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
        if 400.0 <= w <= 3200.0 and 400.0 <= d <= 3200.0 and len(b["pts"]) >= 2:
            if in_rect(b["x"], b["y"], HOUSE_RX, HOUSE_RY, 800.0):
                out.append({"x": b["x"], "y": b["y"], "yaw": 0.0, "w": w,
                            "d": d, "label": "blob-scan"})
    log("blob scan: %d footprints" % len(out))
    bump("house_anchors", len(out))
    return out


# ------------------------------------------------------------------ roads
def slice_top(clear, cx, cy, ang, length, width):
    """Level top for a road slice: shared grade over its corners and centre, +4."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    pts = []
    for lx in (-length / 2.0, 0.0, length / 2.0):
        for ly in (-width / 2.0, 0.0, width / 2.0):
            pts.append((cx + ca * lx - sa * ly, cy + sa * lx + ca * ly))
    base = level_top(clear, pts)
    if base is None:
        return None
    return base + 4.0


def claim_box(cx, cy, ang, lx0, lx1, ly0, ly1, z0, z1):
    """Remember one of my own boxes (exact, unpadded).

    clear.claim is not used for same-run neighbours: Clearance grows every
    check by its margin, so a claimed butt joint would read as blocked and
    every neighbour after the first would be skipped. My own boxes are kept
    exact here instead: touching at a face is fine, sharing volume is not."""
    ca, sa = abs(math.cos(math.radians(ang))), abs(math.sin(math.radians(ang)))
    ex = (lx1 - lx0) / 2.0 * ca + (ly1 - ly0) / 2.0 * sa
    ey = (lx1 - lx0) / 2.0 * sa + (ly1 - ly0) / 2.0 * ca
    MINE.append((cx - ex, cx + ex, cy - ey, cy + ey, min(z0, z1),
                 max(z0, z1)))


MINE = []


def mine_hit(x0, x1, y0, y1, z0, z1):
    """True when the exact box shares volume with one of my own boxes."""
    for b in MINE:
        if (x0 < b[1] and b[0] < x1 and y0 < b[3] and b[2] < y1
                and z0 < b[5] and b[4] < z1):
            return True
    return False


def road_slice_ok(clear, cx, cy, ang, length, width, what):
    top = slice_top(clear, cx, cy, ang, length, width)
    if top is None:
        log("skip %s at %.0f,%.0f: no dry level ground" % (what, cx, cy))
        bump("road_skipped")
        return None
    ca, sa = abs(math.cos(math.radians(ang))), abs(math.sin(math.radians(ang)))
    ex = length / 2.0 * ca + width / 2.0 * sa + 60.0
    ey = length / 2.0 * sa + width / 2.0 * ca + 60.0
    if not clear.is_clear(cx - ex, cx + ex, cy - ey, cy + ey, top - 60.0,
                           top + 600.0, 30.0, what):
        bump("road_skipped")
        return None
    mex = length / 2.0 * ca + width / 2.0 * sa
    mey = length / 2.0 * sa + width / 2.0 * ca
    if mine_hit(cx - mex, cx + mex, cy - mey, cy + mey, top - 60.0,
                top + 600.0):
        log("skip %s at %.0f,%.0f: overlaps my own road" % (what, cx, cy))
        bump("road_skipped")
        return None
    return top


def build_road_slice(bt, clear, cx, cy, ang, length, width, top):
    """Asphalt + kerbs + centre dash + verges for one checked slice. Claims its box."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def w(lx, ly):
        return cx + ca * lx - sa * ly, cy + sa * lx + ca * ly

    def abox(key, lx0, lx1, ly0, ly1, z0, z1, mat, shadow=True):
        lx0, lx1 = sorted((lx0, lx1))
        ly0, ly1 = sorted((ly0, ly1))
        if lx1 - lx0 < 1.0 or ly1 - ly0 < 1.0 or z1 - z0 < 1.0:
            return
        wx, wy = w((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        bt.add(key, CUBE, mat,
               xform(wx, wy, (z0 + z1) / 2.0, ang,
                     (lx1 - lx0) / 100.0, (ly1 - ly0) / 100.0,
                     (z1 - z0) / 100.0), shadow)
        bump(key)

    hw = width / 2.0
    # Asphalt bed (buried 30 cm so no dirt shows through at the edges).
    abox("road", -length / 2.0, length / 2.0, -hw, hw, top - 30.0, top,
         M["asphalt"])
    # Kerbs: 15 cm wide, 15 cm proud (tops differ so shared faces never coincide).
    abox("kerb_l", -length / 2.0, length / 2.0, -hw - 15.0, -hw, top - 12.0,
         top + 15.0, M["concrete"])
    abox("kerb_r", -length / 2.0, length / 2.0, hw, hw + 15.0, top - 12.0,
         top + 14.0, M["concrete"])
    # Centre dash: one 300 x 15 cm mark floating 0.5 cm over the asphalt.
    abox("dash", -150.0, 150.0, -7.5, 7.5, top + 0.5, top + 1.5, M["white"],
         False)
    claim_box(cx, cy, ang, -length / 2.0, length / 2.0,
              -hw - 15.0, hw + 15.0, top - 60.0, top + 600.0)
    bump("road_slices")
    # Grass verges each side where the dirt beside the kerb is clear.
    for sgn, key in ((-1.0, "verge_l"), (1.0, "verge_r")):
        vx, vy = w(0.0, sgn * (hw + 15.0 + 75.0))
        vzs = sample_grounds(clear, [(vx - 200.0 * ca, vy - 200.0 * sa),
                                     (vx, vy),
                                     (vx + 200.0 * ca, vy + 200.0 * sa)])
        if vzs is None or max(vzs) - min(vzs) > 120.0:
            continue
        vtop = max(vzs) + 3.0
        if vtop > top + 13.0:
            continue
        vca, vsa = abs(ca), abs(sa)
        vex = length / 2.0 * vca + 75.0 * vsa
        vey = length / 2.0 * vsa + 75.0 * vca
        if mine_hit(vx - vex, vx + vex, vy - vey, vy + vey, vtop - 40.0,
                    vtop + 120.0):
            continue
        if not clear.is_clear(vx - vex, vx + vex, vy - vey, vy + vey,
                              vtop - 40.0, vtop + 120.0, 10.0,
                              "verge at %.0f,%.0f" % (vx, vy)):
            continue
        abox("verge", -length / 2.0, length / 2.0,
             sgn * (hw + 15.0), sgn * (hw + 165.0),
             vtop - 24.0, vtop, M["lawn"])
        claim_box(vx, vy, ang, -length / 2.0, length / 2.0,
                  -75.0, 75.0, vtop - 40.0, vtop + 120.0)
        bump("verges")
    return top


def chain_links(points):
    """Nearest-neighbour chain through points; returns (links, visit order)."""
    if len(points) < 2:
        return [], []
    todo = [tuple(p) for p in points]
    chain = [todo.pop(0)]
    while todo:
        nxt = min(todo, key=lambda p: math.hypot(p[0] - chain[-1][0],
                                                 p[1] - chain[-1][1]))
        todo.remove(nxt)
        chain.append(nxt)
    return list(zip(chain[:-1], chain[1:])), chain


def build_link(bt, clear, ax, ay, bx, by, width, what, ramp_to=None,
               nodes=None):
    """Straight asphalt link in ~800 cm butt-jointed slices.

    ramp_to: when set, slice tops ramp from the start level to ramp_to (the
    street tie); the ramp is refused past a 400 cm rise. With a ramp there is
    no dogleg: blocked slices are skipped and logged. Returns (built, total)."""
    dist = math.hypot(bx - ax, by - ay)
    if dist < 400.0:
        return 0, 0
    ang = math.degrees(math.atan2(by - ay, bx - ax))
    n = max(1, int(round(dist / 800.0)))
    tops = []
    if ramp_to is not None:
        raw = []
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            cx = ax + (bx - ax) * (t0 + t1) / 2.0
            cy = ay + (by - ay) * (t0 + t1) / 2.0
            raw.append(slice_top(clear, cx, cy, ang, dist / n, width))
        if raw[0] is None:
            log("skip %s ramp: no start level" % what)
            return 0, n
        if abs(raw[0] - ramp_to) > 400.0:
            log("skip %s ramp: rise %.0f cm too steep"
                % (what, ramp_to - raw[0]))
            return 0, n
        tops = [raw[0] + (ramp_to - raw[0]) * (k + 0.5) / n
                if raw[k] is not None else None for k in range(n)]
        for k in range(n):
            if tops[k] is None:
                log("skip %s ramp slice %d/%d: no level ground"
                    % (what, k + 1, n))
                bump("road_skipped")
                continue
            t0, t1 = k / n, (k + 1) / n
            cx = ax + (bx - ax) * (t0 + t1) / 2.0
            cy = ay + (by - ay) * (t0 + t1) / 2.0
            ca = abs(math.cos(math.radians(ang)))
            sa = abs(math.sin(math.radians(ang)))
            ex = (dist / n) / 2.0 * ca + width / 2.0 * sa + 60.0
            ey = (dist / n) / 2.0 * sa + width / 2.0 * ca + 60.0
            if not clear.is_clear(cx - ex, cx + ex, cy - ey, cy + ey,
                                  tops[k] - 60.0, tops[k] + 600.0, 30.0,
                                  "%s ramp slice %d/%d" % (what, k + 1, n)):
                tops[k] = None
                bump("road_skipped")
    else:
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            cx = ax + (bx - ax) * (t0 + t1) / 2.0
            cy = ay + (by - ay) * (t0 + t1) / 2.0
            tops.append(road_slice_ok(clear, cx, cy, ang, dist / n, width,
                                      "%s slice %d/%d" % (what, k + 1, n)))
    total = n
    built = 0
    for k in range(n):
        if tops[k] is None:
            continue
        t0, t1 = k / n, (k + 1) / n
        cx = ax + (bx - ax) * (t0 + t1) / 2.0
        cy = ay + (by - ay) * (t0 + t1) / 2.0
        build_road_slice(bt, clear, cx, cy, ang, dist / n, width, tops[k])
        built += 1
    if built < n and ramp_to is None:
        # One dogleg attempt past the blockage: midpoint pushed 900 cm aside.
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        pa = math.radians(ang + 90.0)
        for sgn in (1.0, -1.0):
            px = mx + math.cos(pa) * 900.0 * sgn
            py = my + math.sin(pa) * 900.0 * sgn
            if dry_ground(clear, px, py) is None:
                continue
            legs = [(ax, ay, px, py), (px, py, bx, by)]
            leg_tops = []
            ok = True
            for (sx, sy, exx, ey) in legs:
                a2 = math.degrees(math.atan2(ey - sy, exx - sx))
                dd = math.hypot(exx - sx, ey - sy)
                nn = max(1, int(round(dd / 800.0)))
                ts = []
                for k in range(nn):
                    t0, t1 = k / nn, (k + 1) / nn
                    cx = sx + (exx - sx) * (t0 + t1) / 2.0
                    cy = sy + (ey - sy) * (t0 + t1) / 2.0
                    ts.append(road_slice_ok(clear, cx, cy, a2, dd / nn,
                                            width, "%s dogleg" % what))
                leg_tops.append((a2, dd, nn, ts, sx, sy, exx, ey))
                if all(t is None for t in ts):
                    ok = False
                    break
            if not ok:
                continue
            for (a2, dd, nn, ts, sx, sy, exx, ey) in leg_tops:
                for k in range(nn):
                    if ts[k] is None:
                        continue
                    t0, t1 = k / nn, (k + 1) / nn
                    cx = sx + (exx - sx) * (t0 + t1) / 2.0
                    cy = sy + (ey - sy) * (t0 + t1) / 2.0
                    build_road_slice(bt, clear, cx, cy, a2, dd / nn, width,
                                     ts[k])
                    built += 1
            total += sum(nn for (_, _, nn, _, _, _, _, _) in leg_tops)
            if nodes is not None:
                nodes.append((px, py))
            break
    return built, total


def build_junction(bt, clear, cx, cy, what):
    """700 cm asphalt square over a link joint, a touch above the link tops."""
    pts = [(cx + dx, cy + dy) for dx in (-350.0, 0.0, 350.0)
           for dy in (-350.0, 0.0, 350.0)]
    base = level_top(clear, pts)
    if base is None:
        log("skip %s: no level ground" % what)
        return False
    top = base + 5.0
    if not clear.is_clear(cx - 410.0, cx + 410.0, cy - 410.0, cy + 410.0,
                           top - 60.0, top + 400.0, 30.0, what):
        return False
    bt.add("junction", CUBE, M["asphalt"],
           xform(cx, cy, top - 15.0, 0.0, 7.0, 7.0, 0.3), True)
    bump("junctions")
    # No mine check: the square is meant to lap over the link ends. Its top
    # sits above theirs, so no two faces coincide.
    MINE.append((cx - 350.0, cx + 350.0, cy - 350.0, cy + 350.0, top - 60.0,
                 top + 400.0))
    return True


def build_pad(bt, clear, cx, cy, ang, open_side, what):
    """12 x 12 m turning pad, kerbed on three sides, open toward the road."""
    top = slice_top(clear, cx, cy, ang, 1200.0, 1200.0)
    if top is None:
        log("skip %s: no dry level ground" % what)
        return False
    if not clear.is_clear(cx - 700.0, cx + 700.0, cy - 700.0, cy + 700.0,
                            top - 60.0, top + 400.0, 30.0, what):
        return False
    if mine_hit(cx - 615.0, cx + 615.0, cy - 615.0, cy + 615.0, top - 60.0,
                top + 400.0):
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
        bt.add(key, CUBE, mat,
               xform(wx, wy, (z0 + z1) / 2.0, ang,
                     (lx1 - lx0) / 100.0, (ly1 - ly0) / 100.0,
                     (z1 - z0) / 100.0), shadow)
        bump(key)

    abox("pad", -600.0, 600.0, -600.0, 600.0, top - 30.0, top, M["asphalt"])
    # Kerb ring, each side's top staggered so corners never share a face.
    sides = [("padk_n", 0, -600.0, 600.0, -615.0, -600.0, top + 15.0),
             ("padk_s", 2, -600.0, 600.0, 600.0, 615.0, top + 14.0),
             ("padk_w", 3, -615.0, -600.0, -600.0, 600.0, top + 13.0),
             ("padk_e", 1, 600.0, 615.0, -600.0, 600.0, top + 12.0)]
    for key, side, a0, a1, b0, b1, zt in sides:
        if side == open_side:
            continue
        abox(key, a0, a1, b0, b1, top - 12.0, zt, M["concrete"])
    claim_box(cx, cy, ang, -615.0, 615.0, -615.0, 615.0,
              top - 60.0, top + 400.0)
    bump("pads")
    log("pad: 12 m turning place at %.0f,%.0f (open side %d)" % (cx, cy, open_side))
    return True


def stub_ends(boxes):
    """Open tips of the stub paving boxes: ends list + existing circle centres.

    Near-square boxes under 20 x 20 m are the cul-de-sac circles themselves:
    they already turn cars, so they emit no tips and only mark their centres
    so no pad is doubled onto them."""
    ends = []
    circles = []
    for b in boxes:
        cx, cy = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
        if not in_rect(cx, cy, HOUSE_RX, HOUSE_RY, 1500.0):
            continue
        w, d = b[1] - b[0], b[3] - b[2]
        if max(w, d) / max(min(w, d), 1.0) < 1.6 and w * d < 4000000.0:
            circles.append((cx, cy))
            continue
        along_x = w >= d
        for sgn in (-1.0, 1.0):
            if along_x:
                ex, ey = cx + sgn * w / 2.0, cy
            else:
                ex, ey = cx, cy + sgn * d / 2.0
            # Open when no other stub box continues past the tip.
            ox = ex + (sgn * 900.0 if along_x else 0.0)
            oy = ey + (sgn * 900.0 if not along_x else 0.0)
            blocked = any(o[0] - 300.0 < ox < o[1] + 300.0
                          and o[2] - 300.0 < oy < o[3] + 300.0
                          for o in boxes if o is not b)
            if not blocked:
                back = 180.0 if (along_x and sgn > 0) else 0.0
                if not along_x:
                    back = 270.0 if sgn > 0 else 90.0
                ends.append((ex, ey, back))
    # De-duplicate tips within 600 cm.
    uniq = []
    for e in ends:
        if all(math.hypot(e[0] - u[0], e[1] - u[1]) > 600.0 for u in uniq):
            uniq.append(e)
    log("stub ends: %d open tips, %d existing circles" % (len(uniq),
                                                          len(circles)))
    return uniq, circles


# ------------------------------------------------------------------ gardens
LEAF_KEYS = ("leafA", "leafB", "leafC", "shrub")


def shrub(bt, rng, x, y, g, s=1.0):
    """One uneven shrub: a soil ring and 3-5 leaf blobs in mixed greens, never a ball."""
    bt.add("bed", CUBE, M["soil"],
           xform(x, y, g + 8.0, rng.uniform(0, 90), 1.7 * s, 1.7 * s, 0.32), True)
    bump("beds")
    n = rng.randint(3, 5)
    for k in range(n):
        lk = LEAF_KEYS[(k + rng.randint(0, 3)) % len(LEAF_KEYS)]
        bx = x + rng.uniform(-45, 45) * s
        by = y + rng.uniform(-45, 45) * s
        bw = rng.uniform(55, 110) * s
        bh = rng.uniform(45, 85) * s
        bt.add("shrub_" + lk, SPHERE, M[lk],
               xform(bx, by, g + 16.0 + bh * 0.45 + k * 8.0,
                     rng.uniform(0, 180), bw / 100.0, bw / 100.0 * rng.uniform(0.8, 1.1),
                     bh / 100.0), True)
        bump("shrubs")


def tree(bt, rng, x, y, g, s=1.0):
    """One small garden tree: flared trunk, forked stem, 4-6 leaf blobs in mixed greens."""
    h = rng.uniform(380, 520) * s
    bt.add("troots", CYL, M["stonedark"],
           xform(x, y, g + 25.0, 0.0, 0.55 * s, 0.55 * s, 0.5), True)
    bt.add("trunk", CYL, M["stonedark"],
           xform(x, y, g + h * 0.30, rng.uniform(0, 360), 0.34 * s, 0.34 * s,
                 h * 0.60 / 100.0), True)
    bump("trees")
    bump("trunks", 2)
    for k in range(rng.randint(4, 6)):
        lk = LEAF_KEYS[rng.randint(0, 3)]
        bx = x + rng.uniform(-110, 110) * s
        by = y + rng.uniform(-110, 110) * s
        bw = rng.uniform(120, 220) * s
        bt.add("crown_" + lk, SPHERE, M[lk],
               xform(bx, by, g + h * rng.uniform(0.62, 1.02),
                     rng.uniform(0, 180), bw / 100.0,
                     bw / 100.0 * rng.uniform(0.75, 1.0),
                     bw / 100.0 * rng.uniform(0.6, 0.8)), True)
        bump("crowns")


def garden(bt, clear, rng, g, road_pts):
    """Lawn ring, foundation beds, trees, road-side wall with gate, path and drive.

    Build order keeps every top honest: the path and drive go in first as
    pavers 0.5 cm proud of the coming lawn, then the wall, the bedlines and
    the trees; the lawn is laid last in <= 300 cm segments, so each segment
    butts or skips the claimed corridors instead of overlapping them."""
    x, y, yaw = g["x"], g["y"], g["yaw"]
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    hw, hd = g["w"] / 2.0, g["d"] / 2.0
    here = "garden at %.0f,%.0f" % (x, y)

    def w(lx, ly):
        return x + ca * lx - sa * ly, y + sa * lx + ca * ly

    # Plot grade from the ring where the lawn will sit.
    ring = [w(lx, ly) for lx in (-hw - 750.0, hw + 750.0)
            for ly in (-hd - 750.0, hd + 750.0)]
    ring += [w(0.0, -hd - 750.0), w(0.0, hd + 750.0)]
    base = level_top(clear, ring)
    if base is None:
        log("skip %s: no level dry ground round the house" % here)
        return False
    lawn_top = base + 4.0

    def check(lx0, lx1, ly0, ly1, z0, z1, what):
        lx0, lx1 = sorted((lx0, lx1))
        ly0, ly1 = sorted((ly0, ly1))
        if lx1 - lx0 < 1.0 or ly1 - ly0 < 1.0 or z1 - z0 < 1.0:
            return None
        wx, wy = w((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        ca2, sa2 = abs(ca), abs(sa)
        ex = (lx1 - lx0) / 2.0 * ca2 + (ly1 - ly0) / 2.0 * sa2
        ey = (lx1 - lx0) / 2.0 * sa2 + (ly1 - ly0) / 2.0 * ca2
        if mine_hit(wx - ex, wx + ex, wy - ey, wy + ey, z0, z1):
            return None
        if not clear.is_clear(wx - ex, wx + ex, wy - ey, wy + ey, z0, z1,
                              10.0, "%s %s" % (here, what)):
            return None
        return (wx, wy, ex, ey)

    def put(key, lx0, lx1, ly0, ly1, z0, z1, mat, shadow=True):
        lx0, lx1 = sorted((lx0, lx1))
        ly0, ly1 = sorted((ly0, ly1))
        wx, wy = w((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        bt.add(key, CUBE, mat,
               xform(wx, wy, (z0 + z1) / 2.0, yaw,
                     (lx1 - lx0) / 100.0, (ly1 - ly0) / 100.0,
                     (z1 - z0) / 100.0), shadow)
        bump(key)
        claim_box(wx, wy, yaw, lx0, lx1, ly0, ly1, z0, z1)

    # Which side faces the road? Nearest built/stub road point.
    facing = -hd  # default: local -y (the promenade front)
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

    # 1. Garden wall on the road side with a 200 cm gate gap, plus returns.
    wall_h = lawn_top + 55.0
    if front_is_y:
        fy = facing + (60.0 if facing > 0 else -60.0) + (750.0 if facing > 0 else -750.0)
        for (a0, a1) in ((-hw - 750.0, -100.0), (100.0, hw + 750.0)):
            if check(a0, a1, fy - 15.0, fy + 15.0, lawn_top - 40.0, wall_h,
                     "wall"):
                put("wall", a0, a1, fy - 15.0, fy + 15.0, lawn_top - 40.0,
                    wall_h, M["stone"])
                put("wallcap", a0 - 4.0, a1 + 4.0, fy - 19.0, fy + 19.0,
                    wall_h, wall_h + 4.0, M["stonedark"])
        for sgn in (-1.0, 1.0):
            if check(sgn * (hw + 735.0), sgn * (hw + 765.0),
                     min(fy, facing), max(fy, facing), lawn_top - 40.0,
                     wall_h, "wall return"):
                put("wallret", sgn * (hw + 735.0), sgn * (hw + 765.0),
                    min(fy, facing), max(fy, facing), lawn_top - 40.0,
                    wall_h, M["stone"])
    else:
        fx = facing + (60.0 if facing > 0 else -60.0) + (750.0 if facing > 0 else -750.0)
        for (a0, a1) in ((-hd - 750.0, -100.0), (100.0, hd + 750.0)):
            if check(fx - 15.0, fx + 15.0, a0, a1, lawn_top - 40.0, wall_h,
                     "wall"):
                put("wall", fx - 15.0, fx + 15.0, a0, a1, lawn_top - 40.0,
                    wall_h, M["stone"])
                put("wallcap", fx - 19.0, fx + 19.0, a0 - 4.0, a1 + 4.0,
                    wall_h, wall_h + 4.0, M["stonedark"])
        for sgn in (-1.0, 1.0):
            if check(min(fx, facing), max(fx, facing),
                     sgn * (hd + 735.0), sgn * (hd + 765.0), lawn_top - 40.0,
                     wall_h, "wall return"):
                put("wallret", min(fx, facing), max(fx, facing),
                    sgn * (hd + 735.0), sgn * (hd + 765.0), lawn_top - 40.0,
                    wall_h, M["stone"])

    # 2. Paved path: gate to the house wall, in short local segments sitting
    # 0.5 cm proud of the coming lawn.
    if front_is_y:
        for (p0, p1) in split_seg(fy, facing, 200.0):
            q0, q1 = sorted((p0, p1))
            if q1 - q0 < 50.0:
                continue
            if check(-75.0, 75.0, q0, q1, lawn_top - 26.0, lawn_top + 0.5,
                     "path"):
                put("path", -75.0, 75.0, q0, q1, lawn_top - 26.0,
                    lawn_top + 0.5, M["pavelight"])
                bump("paths")
    else:
        for (p0, p1) in split_seg(fx, facing, 200.0):
            q0, q1 = sorted((p0, p1))
            if q1 - q0 < 50.0:
                continue
            if check(q0, q1, -75.0, 75.0, lawn_top - 26.0, lawn_top + 0.5,
                     "path"):
                put("path", q0, q1, -75.0, 75.0, lawn_top - 26.0,
                    lawn_top + 0.5, M["pavelight"])
                bump("paths")

    # 3. Drive apron: 300 cm wide outside the bedline, toward the plot edge.
    dlx = (hw + 560.0) if rng.random() < 0.5 else -(hw + 560.0)
    if check(dlx - 150.0, dlx + 150.0, -hd - 650.0, -hd - 50.0,
             lawn_top - 26.0, lawn_top + 0.5, "drive"):
        put("drive", dlx - 150.0, dlx + 150.0, -hd - 650.0, -hd - 50.0,
            lawn_top - 26.0, lawn_top + 0.5, M["pave"])
        bump("drives")

    # 4. Foundation bedlines along the two flanks (buried bases; the lawn
    # skips their corridors later).
    bed_top = lawn_top + 14.0
    bed_xs = []
    for sgn in (-1.0, 1.0):
        bx = sgn * (hw + 130.0)
        if check(bx - 70.0, bx + 70.0, -hd + 100.0, hd - 100.0,
                 lawn_top - 26.0, bed_top + 120.0, "bedline"):
            put("bedline", bx - 70.0, bx + 70.0, -hd + 100.0, hd - 100.0,
                lawn_top - 26.0, bed_top, M["soil"])
            bed_xs.append(bx)

    # 5. Trees: trunk zone checked low (house, wall, path and drive claims
    # still catch it); only the canopy is claimed, so lawn butts the trunk.
    planted = 0
    for (sx, sy) in (w(-hw - 480.0, hd + 480.0), w(hw + 480.0, hd + 480.0),
                     w(-hw - 520.0, -hd - 200.0)):
        if planted >= 2:
            break
        gz = dry_ground(clear, sx, sy)
        if gz is None or abs(gz - lawn_top) > 120.0:
            continue
        if mine_hit(sx - 160.0, sx + 160.0, sy - 160.0, sy + 160.0, gz,
                    gz + 700.0):
            continue
        if clear.is_clear(sx - 160.0, sx + 160.0, sy - 160.0, sy + 160.0,
                          gz, gz + 700.0, 10.0, "%s tree" % here):
            tree(bt, rng, sx, sy, gz, rng.uniform(0.8, 1.1))
            MINE.append((sx - 160.0, sx + 160.0, sy - 160.0, sy + 160.0,
                         gz + 150.0, gz + 700.0))
            planted += 1
    if planted == 0:
        log("note %s: no tree spot clear" % here)

    # 6. Lawn ring in short segments: each butts the walls and skips every
    # claimed corridor (path, drive, wall, beds, canopies) on its own.
    lawn_ok = 0
    strips = [(-hw - 750.0, -hw - 60.0, -hd - 750.0, hd + 750.0),
              (hw + 60.0, hw + 750.0, -hd - 750.0, hd + 750.0),
              (-hw - 60.0, hw + 60.0, -hd - 750.0, -hd - 60.0),
              (-hw - 60.0, hw + 60.0, hd + 60.0, hd + 750.0)]
    for (a0, a1, b0, b1) in strips:
        for (p0, p1, q0, q1) in split_rect(a0, a1, b0, b1, 300.0):
            if check(p0, p1, q0, q1, lawn_top - 26.0, lawn_top, "lawn"):
                put("lawn", p0, p1, q0, q1, lawn_top - 26.0, lawn_top,
                    M["lawn"])
                lawn_ok += 1
    if lawn_ok == 0:
        log("skip %s: no lawn segment clear" % here)
        return False

    # 7. Shrubs on the bedlines (their corridors are claimed; blobs read as
    # uneven planting, never balls).
    for bx in bed_xs:
        for k in range(max(2, int((2.0 * hd - 200.0) // 260.0))):
            ly = -hd + 220.0 + k * 260.0
            if ly > hd - 220.0:
                break
            sx, sy = w(bx, ly)
            gz = dry_ground(clear, sx, sy)
            if gz is None:
                continue
            shrub(bt, rng, sx, sy, max(gz, lawn_top) - 4.0,
                  rng.uniform(0.8, 1.1))
    bump("gardens")
    log("garden at %.0f,%.0f: %d lawn segments, %d trees, wall+gate, path"
        % (x, y, lawn_ok, planted))
    return True


def split_seg(a, b, step):
    """Split a 1-D span into <= step pieces covering it exactly."""
    n = max(1, int(math.ceil(abs(b - a) / step)))
    return [(a + (b - a) * k / n, a + (b - a) * (k + 1) / n)
            for k in range(n)]


def split_rect(a0, a1, b0, b1, step):
    """Split a local rect along its long axis into <= step pieces."""
    if (a1 - a0) >= (b1 - b0):
        return [(p0, p1, b0, b1) for (p0, p1) in split_seg(a0, a1, step)]
    return [(a0, a1, q0, q1) for (q0, q1) in split_seg(b0, b1, step)]


# ------------------------------------------------------------------ lamps
def lamp(bt, clear, x, y, g):
    """One 6 m lane lamp: pole, arm, head and a glow lens (no light actor)."""
    if mine_hit(x - 40.0, x + 40.0, y - 40.0, y + 40.0, g, g + 640.0):
        return False
    if not clear.is_clear(x - 40.0, x + 40.0, y - 40.0, y + 40.0, g,
                           g + 640.0, 10.0, "lamp at %.0f,%.0f" % (x, y)):
        return False
    bt.add("pole", CYL, M["dark"],
           xform(x, y, g + 300.0, 0.0, 0.18, 0.18, 6.0), True)
    bt.add("arm", CUBE, M["dark"],
           xform(x + 70.0, y, g + 590.0, 0.0, 1.6, 0.12, 0.12), True)
    bt.add("head", CUBE, M["dark"],
           xform(x + 140.0, y, g + 585.0, 0.0, 0.7, 0.3, 0.18), True)
    bt.add("lens", CUBE, M["glow"],
           xform(x + 140.0, y, g + 574.0, 0.0, 0.55, 0.22, 0.08), False)
    bump("lamps")
    MINE.append((x - 40.0, x + 40.0, y - 40.0, y + 40.0, g, g + 640.0))
    return True


# ------------------------------------------------------------------ main
def main():
    ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    load_assets()

    doomed = [a for a in ea.get_all_level_actors()
              if a.get_actor_label().startswith(P)]
    for a in doomed:
        try:
            ea.destroy_actor(a)
        except Exception as e:  # noqa: BLE001
            log("destroy %s failed: %s" % (a.get_actor_label(), e))
    log("removed %d old %s actors" % (len(doomed), P))
    bump("removed", len(doomed))

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    bt = Batch()
    rng = random.Random(22513)

    anchors = discover_houses(ea)
    anchors = blob_scan(clear, anchors)
    stub_boxes = discover_stubs(ea)
    ends, circles = stub_ends(stub_boxes)

    road_pts = []
    nodes = []

    # 1. Link the stub ends into a chain, then carry the chain to South Quay
    #    Street. Fall back to a hamlet spine when no stubs are found.
    if len(ends) >= 1:
        pts = [(e[0], e[1]) for e in ends]
        # Street tie: the chain's north tip, clamped to the street's east end,
        # stopping at the street's south edge (the asphalt starts at y -10000).
        top = max(pts, key=lambda p: p[1])
        tie = (min(max(top[0], STREET_X0), STREET_X1), STREET_EDGE_Y)
        pts.append(tie)
        links, order = chain_links(pts)
        for (ax, ay), (bx, by) in links:
            ramp = RAMP_TOP if (bx, by) == tie else None
            built, total = build_link(bt, clear, ax, ay, bx, by, 450.0,
                                       "hamlet link", ramp_to=ramp,
                                       nodes=nodes)
            log("link %.0f,%.0f -> %.0f,%.0f: %d/%d slices built"
                % (ax, ay, bx, by, built, total))
            bump("links")
            bump("link_slices", built)
            steps = max(2, int(math.hypot(bx - ax, by - ay) // 400.0))
            for k in range(steps + 1):
                road_pts.append((ax + (bx - ax) * k / steps,
                                 ay + (by - ay) * k / steps))
        # Junction squares over the interior chain nodes and dogleg pivots.
        for (jx, jy) in order[1:-1] + nodes:
            if build_junction(bt, clear, jx, jy,
                              "junction at %.0f,%.0f" % (jx, jy)):
                road_pts.append((jx, jy))
        # Turning pads past dead stub ends that have no circle yet. The pad
        # centre sits 650 cm past the tip (local +x faces the road with
        # ang=back), so the pad butts the stub instead of doubling its circle.
        for (ex, ey, back) in ends:
            if any(math.hypot(ex - cx, ey - cy) < 900.0 for (cx, cy) in circles):
                log("no pad at %.0f,%.0f: its circle already turns cars"
                    % (ex, ey))
                continue
            br = math.radians(back + 180.0)
            px, py = ex + math.cos(br) * 650.0, ey + math.sin(br) * 650.0
            build_pad(bt, clear, px, py, back, 1,
                      "turning pad at %.0f,%.0f" % (px, py))
    else:
        log("no stub ends found; probing a hamlet spine instead")
        best = None
        for yc in range(-22000, -13999, 2000):
            cx = (RX[0] + RX[1]) / 2.0
            top = slice_top(clear, cx, float(yc), 0.0, RX[1] - RX[0], 450.0)
            if top is None:
                continue
            ex = (RX[1] - RX[0]) / 2.0 + 60.0
            ey = 225.0 + 60.0
            # Score: fraction of 1 km slices clear.
            n, ok = 0, 0
            xx = RX[0]
            while xx < RX[1]:
                n += 1
                if clear.blocked_by(xx, xx + 1000.0, float(yc) - ey,
                                    float(yc) + ey, top - 60.0, top + 600.0,
                                    30.0) is None:
                    ok += 1
                xx += 1000.0
            if best is None or ok > best[0]:
                best = (ok, n, yc)
        if best is not None:
            yc = float(best[2])
            log("spine: y %d (%d/%d km slices clear)" % (yc, best[0], best[1]))
            xx = RX[0] + 400.0
            while xx < RX[1] - 300.0:
                top = road_slice_ok(clear, xx, yc, 0.0, 800.0, 450.0,
                                    "spine slice")
                if top is not None:
                    build_road_slice(bt, clear, xx, yc, 0.0, 800.0, 450.0,
                                     top)
                    road_pts.append((xx, yc))
                xx += 800.0
            tx = min(max((RX[0] + RX[1]) / 2.0, STREET_X0), STREET_X1)
            built, total = build_link(bt, clear, tx, yc, tx, STREET_EDGE_Y,
                                      450.0, "street link", ramp_to=RAMP_TOP)
            log("street link x %.0f: %d/%d slices" % (tx, built, total))
            build_junction(bt, clear, tx, yc, "junction at %.0f,%.0f" % (tx, yc))

    for b in stub_boxes:
        road_pts.append(((b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0))

    # 2. Gardens round every house.
    for g in anchors:
        try:
            garden(bt, clear, rng, g, road_pts)
        except Exception:  # noqa: BLE001 - one bad garden never stops the run
            log("garden at %.0f,%.0f failed: %s"
                % (g["x"], g["y"], traceback.format_exc(limit=3).replace("\n", " | ")))
            bump("garden_failed")

    # 3. Lamps along the built road points, every ~25 m where clear,
    # alternating sides.
    placed = 0
    for k, (lx, ly) in enumerate(road_pts):
        if k % 6 != 0:
            continue
        sgn = 1.0 if (k // 6) % 2 == 0 else -1.0
        gz = dry_ground(clear, lx + 400.0, ly + sgn * 300.0)
        if gz is None:
            continue
        if lamp(bt, clear, lx + 400.0, ly + sgn * 300.0, gz):
            placed += 1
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
