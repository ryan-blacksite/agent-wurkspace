"""cl_ep_sw_street: job 230 of the office swarm. Cleanup: Neon pad (east pad).

Ryan's request (unreal/Jobs/CLEANUP_NOTES.md, "East pad: Street ends at nothing on the
south-west corner"), word for word:
    "Where: about x 23500..26000, y -10500. ... The pad street stops at the pad's edge
    with a zebra crossing and then plain paving. It joins no other road."
    "Done looks like: The street joins a road off the pad, or ends in a finished
    turning place."

What this script builds and where: Gate Avenue (job 42's tie off the pad's south edge,
x 25800..27800, whose raised zebra table sits exactly at the pad edge) ends in a stub
at y -12800 on bay_ground_south, where held job 48 was meant to carry it on. This script
finishes that dead end as a proper turning circle on the flat ground south of the stub:
an asphalt bulb (centre 26800, -14200, r 1400) tangent to the stub's south edge, a full
granite kerb ring with a flared opening at the stub mouth, two raised concrete corner
islands narrowing the throat the way real traffic-calming build-outs do, a white stop
bar across the throat, a white edge-line ring, a centre manhole, a footway annulus round
the bulb tying into the stub's footways, and two street lamps on the annulus. It joins
no new road (job 48's ground is held and empty); the street ends in a finished turning
place instead.

Levels: everything is derived from the stub as measured at run time (asphalt probes on
the stub carriageway give A; bulb asphalt top A + 0.6, walk/kerb tops A + 15.6, so the
bulb butts the stub with hairline joints and sits 0.6 cm proud of any older paving,
which keeps coplanar faces apart). If the Gate Avenue tie is not in the level, or the
stub no longer ends at y -12800 (job 48 or anyone tied it on), or the bulb site is not
flat empty ground, the script logs that and builds nothing.

Label prefix cl230x_, folder City/Cleanup/EastPad. Destroys only its own cl230x_* actors
on a re-run, never anything else. Hides nothing. Clearance: one city_clear.Clearance
with allow_water=True (the pad stands inside the bay water rectangle). Every piece is
clearance-checked and claimed against the stub rects; bulb strips, islands, kerb ring
and stop bar are all-or-nothing (one blocked piece aborts the bulb, nothing half built).

Run in the live editor (the PC session only, as RULES.md says):
    py "Scripts/cl_ep_sw_street.py"
Log: cl_ep_sw_street.txt next to this script.
Dev aid: CL230X_PLAN=1 python3 cl_ep_sw_street.py prints the planned geometry (no Unreal).
"""

import math
import os
import sys
import traceback

try:
    import unreal
except ImportError:  # only for CL230X_PLAN=1 outside the editor
    unreal = None

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

P = "cl230x_"
FOLDER = "City/Cleanup/EastPad"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
PLAN_ONLY = os.environ.get("CL230X_PLAN") == "1"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
MATS = {"asph": "/Game/City/Grid/MI_Grid_Asphalt_Junction",
        "granite": "/Game/City/Grid/MI_Grid_Granite",
        "walk": "/Game/City/Grid/MI_Grid_WalkY",
        "white": "/Game/City/Grid/MI_Grid_PaintWhite",
        "iron": "/Game/City/Grid/MI_Grid_Manhole",
        "pole": "/Game/City/Traffic/M_Traf_Pole",
        "lens": "/Game/City/Traffic/M_Traf_Lens"}
MESHES = {"disc": "/Game/City/Grid/Meshes/SM_Grid_Disc",
          "pole": "/Game/City/Traffic/SM_Traf_Pole"}

# ------------------------------------------------------------------ Gate Avenue stub, job 42's numbers (cm)
Y_END = -12800.0                   # stub's south edge (PAD - TIE_RUN - STUB_L)
# Stub rects already in the level (carriageway x 26300..27300, kerbs, footways). My
# walk-height pieces must butt these, never overlap them in plan.
STUB_RECTS = [(26300.0, 27300.0, Y_END, -12000.0),   # carriageway
              (26275.0, 26300.0, Y_END, -12000.0),   # west kerb
              (27300.0, 27325.0, Y_END, -12000.0),   # east kerb
              (25830.0, 26275.0, Y_END, -12000.0),   # west footway
              (27325.0, 27770.0, Y_END, -12000.0)]   # east footway

# ------------------------------------------------------------------ the turning circle (cm)
BX, BY, BR = 26800.0, -14200.0, 1400.0   # bulb centre and radius (tangent to Y_END)
RING_IN, RING_OUT = 1400.0, 1425.0       # granite kerb ring
WALK_IN, WALK_OUT = 1425.0, 1625.0      # footway annulus
PAINT_R0, PAINT_R1 = 1200.0, 1215.0     # white edge-line ring
NSEG = 24
ISL_W = (26130.0, 26450.0)              # west corner island x span
ISL_E = (27150.0, 27470.0)              # east corner island x span (outer faces meet the kerb ring)
ISL_Y = (-12920.0, -12790.0)            # islands y span (10 cm onto the stub mouth)
BAR = (26460.0, 27140.0, -12845.0, -12805.0)  # white stop bar across the throat
LAMPS = [(25288.0, -14001.0, 1.0), (28312.0, -14001.0, -1.0)]  # x, y, arm dir x
# (annulus seg centres: the ring flank mid-points, so a footway seg is under each lamp)
LAMP_TOP = 850.0                        # head height over the bulb asphalt
LAMP_REACH = 190.0

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem) if unreal else None
L = []


def log(msg):
    L.append(str(msg))
    print("CL230X", msg)


def plan_overlap(r, s):
    """Plan overlap depths (ox, oy) of two rects; touching edges give 0."""
    ox = min(r[1], s[1]) - max(r[0], s[0])
    oy = min(r[3], s[3]) - max(r[2], s[2])
    return ox, oy


def overlaps(r, s, tol=0.5):
    ox, oy = plan_overlap(r, s)
    return ox > tol and oy > tol


# ------------------------------------------------------------------ instancing (job 42's Batch)
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


class Batch:
    """Instances queued by part key; each key becomes one actor with one
    InstancedStaticMeshComponent (cl230x_<key>)."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        self.q.setdefault(key, (mesh, mat, [], shadow))[2].append(t)

    def box(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True, yaw=0.0):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05:
            return
        self.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, yaw,
                                       (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0), shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        if z1 - z0 < 0.05:
            return
        self.add(key, CYL, mat, xform(x, y, (z0 + z1) / 2, 0.0, r / 50.0, r / 50.0, (z1 - z0) / 100.0), shadow)

    def beam(self, key, mat, p0, p1, w, h):
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        d = math.hypot(dx, dy)
        ln = math.sqrt(d * d + dz * dz)
        yaw = math.degrees(math.atan2(dy, dx)) if d > 0.01 else 0.0
        pitch = math.degrees(math.atan2(dz, d)) if d > 0.01 else 90.0
        self.add(key, CUBE, mat, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2, yaw,
                                       ln / 100.0, w / 100.0, h / 100.0, pitch=pitch))

    def flush(self):
        so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        n = 0
        for key in sorted(self.q):
            mesh, mat, ts, shadow = self.q[key]
            a = EAS.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
            root = so.k2_gather_subobject_data_for_instance(a)[0]
            res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                                    new_class=unreal.InstancedStaticMeshComponent,
                                                                    blueprint_context=None))
            handle = res[0] if isinstance(res, tuple) else res
            comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
            comp.set_static_mesh(unreal.load_asset(mesh) if isinstance(mesh, str) else mesh)
            comp.set_material(0, mat)
            comp.set_editor_property("cast_shadow", bool(shadow))
            a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
            for _m in comp.get_materials():
                if _m is not None:
                    unreal.MaterialEditingLibrary.set_base_material_usage(
                        _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            comp.set_mobility(unreal.ComponentMobility.STATIC)
            comp.add_instances(list(ts), False, True)
            a.set_actor_label(P + key)
            a.set_folder_path(FOLDER)
            n += len(ts)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        self.q = {}


# ------------------------------------------------------------------ geometry (pure numbers, no Unreal)
def bulb_strips():
    """Chord strips paving the disc, y -15600..-12800 in 25 cm steps, butting the stub
    edge. Each strip takes the chord at its wide end (nearest the centre), so strips
    never bite into the disc; the overshoot past the circle stays under r 1424.7 and
    hides under the kerb ring (band r 1400..1425), and the last strips fill the wide
    stub mouth they butt into."""
    out = []
    for j in range(112):
        y0 = -15600.0 + 25.0 * j
        h0 = math.sqrt(max(0.0, BR * BR - (y0 - BY) ** 2))
        h1 = math.sqrt(max(0.0, BR * BR - (y0 + 25.0 - BY) ** 2))
        if max(h0, h1) < 10.0:
            continue
        out.append((BX - max(h0, h1), BX + max(h0, h1), y0, y0 + 25.0))
    return out


def ring_seg(k, r_mid, width, length=None):
    """Kerb/paint/walk arc segment k (of NSEG): rect + yaw. Angle from north."""
    a = math.radians(7.5 + 15.0 * k)
    cx = BX + r_mid * math.sin(a)
    cy = BY + r_mid * math.cos(a)
    ln = length or (2.0 * r_mid * math.sin(math.radians(7.5)))
    return (cx - ln / 2, cx + ln / 2, cy - width / 2, cy + width / 2, -math.degrees(a))


def plan():
    """All arc pieces as unrotated bounding rects + yaw (the in-level instances are
    rotated; the rects are conservative for overlap tests)."""
    return {"strips": bulb_strips(),
            "ring": [ring_seg(k, (RING_IN + RING_OUT) / 2, RING_OUT - RING_IN, 369.0) for k in range(NSEG)],
            "walk": [ring_seg(k, (WALK_IN + WALK_OUT) / 2, WALK_OUT - WALK_IN, 370.0) for k in range(NSEG)],
            "paint": [ring_seg(k, (PAINT_R0 + PAINT_R1) / 2, PAINT_R1 - PAINT_R0, 315.0)
                      for k in range(NSEG)]}


# ------------------------------------------------------------------ run
def load_assets():
    meshes, mats, missing = {}, {}, []
    for k, p in MESHES.items():
        a = unreal.load_asset(p)
        if a is None:
            missing.append(p)
        meshes[k] = a
    for k, p in MATS.items():
        a = unreal.load_asset(p)
        if a is None:
            missing.append(p)
        mats[k] = a
    if missing:
        raise RuntimeError("missing assets (all should be on main): " + ", ".join(missing))
    log("assets: %d meshes and %d materials loaded" % (len(meshes), len(mats)))
    return meshes, mats


def street_lamp(B, m, mats, x, y, dx, sw, asph):
    """Job 42's street lamp: base plate, tapered pole, collar, curved arm, flat head."""
    pole, lens = mats["pole"], mats["lens"]
    top = asph + LAMP_TOP
    yaw = 0.0 if dx >= 0 else 180.0
    B.box("lamp_base", pole, x - 38, x + 38, y - 38, y + 38, sw - 1.0, sw + 8.0)
    B.add("lamp_pole", m["pole"], pole, xform(x, y, (sw + top) / 2.0, 0.0, 15.0 / 50.0, 15.0 / 50.0,
                                              (top - sw) / 100.0))
    B.cyl("lamp_collar", pole, x, y, top - 90.0, top - 68.0, 11.5)
    pts = []
    for i in range(5):
        s = i / 4.0
        pts.append((x + dx * LAMP_REACH * s, y, top - 40.0 + 74.0 * (1.0 - (1.0 - s) ** 2)))
    for p0, p1 in zip(pts[:-1], pts[1:]):
        B.beam("lamp_arm", pole, p0, p1, 8.0, 9.0)
    hx, hy, hz = pts[-1]
    B.add("lamp_housing", CUBE, pole, xform(hx, hy, hz + 6.0, yaw, 1.50, 0.46, 0.14))
    B.add("lamp_lens", CUBE, lens, xform(hx, hy, hz - 1.5, yaw, 1.30, 0.34, 0.03), False)


def run():
    if PLAN_ONLY:
        g = plan()
        print("PLAN strips=%d ring=%d walk=%d paint=%d" % (len(g["strips"]), len(g["ring"]),
                                                           len(g["walk"]), len(g["paint"])))
        print("PLAN bulb x %.0f..%.0f y %.0f..%.0f" % (BX - BR, BX + BR, BY - BR, BY + BR))
        print("PLAN islands W %s E %s y %s" % (ISL_W, ISL_E, ISL_Y))
        print("PLAN bar %s lamps %s" % (BAR, LAMPS))
        for k in (0, 5, 6, 11, 12, 17, 18, 23):
            print("PLAN ring[%d] %s" % (k, [round(v, 1) for v in g["ring"][k]]))
        return

    import city_clear as CC
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    # --- the stub must be in the level: flat asphalt probes on its carriageway ...
    asph_pts = [(26500.0, -12400.0), (26800.0, -12400.0), (27100.0, -12400.0),
                (26500.0, -12200.0), (27100.0, -12200.0)]
    ag = [clear.ground(x, y) for x, y in asph_pts]
    if any(g is None for g in ag) or max(ag) - min(ag) > 3.0:
        log("Gate Avenue stub not found (carriageway probes %s): the tie is not in the level; "
            "nothing built" % ", ".join("none" if g is None else "%.1f" % g for g in ag))
        return
    A = sum(ag) / len(ag)
    if abs(A - -3798.6) > 12.0:
        log("stub carriageway at %.1f, not the Gate Avenue stub height (-3798.6): nothing built" % A)
        return
    # ... with footways 15 cm over it on both sides ...
    wg = [clear.ground(26050.0, -12400.0), clear.ground(27550.0, -12400.0)]
    if any(g is None or abs(g - (A + 15.0)) > 4.0 for g in wg):
        log("stub footways missing (probes %s): Gate Avenue is not as built; nothing built"
            % ", ".join("none" if g is None else "%.1f" % g for g in wg))
        return
    # ... the ground south of the stub must still be empty (bare ground reads ~0.7 cm
    # under the asphalt, so height alone cannot tell them apart: ask for obstacles) ...
    eg = [clear.ground(26600.0, -12950.0), clear.ground(26800.0, -12950.0), clear.ground(27000.0, -12950.0)]
    if any(g is None or abs(g - A) > 30.0 for g in eg):
        log("no flat ground south of y %.0f (probes %s); nothing built"
            % (Y_END, ", ".join("none" if g is None else "%.1f" % g for g in eg)))
        return
    if not clear.is_clear(26300.0, 27300.0, -13600.0, -12900.0, A, A + 300.0, margin=0.0,
                          what="south continuation check"):
        log("something stands where the road would continue south (job 48 tied it on, or it is "
            "obstructed): nothing built")
        return
    # --- the bulb site must be flat empty ground at the stub's base height ...
    sg = []
    for ix in range(4):
        for iy in range(4):
            sg.append(clear.ground(25700.0 + ix * 760.0, -13100.0 + iy * -760.0))
    if any(g is None for g in sg) or max(sg) - min(sg) > 10.0 or abs(sum(sg) / len(sg) - A) > 30.0:
        log("bulb site is not flat empty ground (probes %s); nothing built"
            % ", ".join("none" if g is None else "%.1f" % g for g in sg))
        return
    RD_TOP, WALK_TOP = A + 0.6, A + 15.6
    KERB_TOP = WALK_TOP + 0.6  # kerb ring stands 6 mm proud of the walks and islands (a real
    # kerb upstand; it keeps every chord-joint nib overlap off coplanar faces)
    log("stub asphalt %.2f; bulb asphalt %.2f; walk/island tops %.2f; kerb top %.2f"
        % (A, RD_TOP, WALK_TOP, KERB_TOP))

    meshes, mats = load_assets()
    g = plan()
    placed = []  # (rect, top, what) mine, for the no-coplanar-overlap rule

    def mine_ok(r, top, what):
        for pr, ptop, pwhat in placed:
            if abs(top - ptop) < 0.5 and overlaps(r, pr):
                log("skip %s: overlaps my own %s" % (what, pwhat))
                return False
        return True

    def stub_ok(r, top, z0, z1, what, exempt=False):
        if exempt or (z1 - z0) <= 3.0:  # paint sits into the surface by design
            return True
        for s in STUB_RECTS:
            if overlaps(r, s):
                log("skip %s: overlaps the stub" % what)
                return False
        return True

    def ok(r, z0, z1, top, what, critical=True, exempt_stub=False, exempt_mine=False, margin=5.0):
        if not stub_ok(r, top, z0, z1, what, exempt_stub):
            return False
        if not exempt_mine and not mine_ok(r, top, what):
            return False
        if not clear.is_clear(r[0], r[1], r[2], r[3], z0, z1, margin=margin, what=what):
            if critical:
                log("CRITICAL %s blocked: aborting the bulb" % what)
            return False
        return True

    B = Batch()
    # --- bulb asphalt strips + corner islands + stop bar (critical, all or nothing) ...
    crit = True
    for j, r in enumerate(g["strips"]):
        if not ok(r, RD_TOP - 100.0, RD_TOP + 200.0, RD_TOP, "bulb strip %d" % j):
            crit = False
    islands = [(ISL_W[0], ISL_W[1], ISL_Y[0], ISL_Y[1], "west island"),
               (ISL_E[0], ISL_E[1], ISL_Y[0], ISL_Y[1], "east island")]
    for r0, r1, r2, r3, what in islands:
        # margin 0: the islands butt the stub kerbs by design, and a grown query would read
        # those kerbs as blockers.
        if not ok((r0, r1, r2, r3), WALK_TOP, WALK_TOP, "corner " + what, exempt_stub=True, margin=0.0):
            crit = False
    br = BAR
    if not ok((br[0], br[1], br[2], br[3]), RD_TOP + 1.1, RD_TOP + 1.1, "stop bar"):
        crit = False
    if not crit:
        log("bulb blocked: nothing built (the dead end is left as it is)")
        return
    # --- every check passed: now destroy my own old actors and build ...
    mine = [a for a in EAS.get_all_level_actors() if a.get_actor_label().startswith(P)]
    log("first run: %s; destroyed %d old %s* actors (only my own)" % (not mine, len(mine), P))
    for a in mine:
        EAS.destroy_actor(a)
    for r in g["strips"]:
        B.box("asphalt", mats["asph"], r[0], r[1], r[2], r[3], RD_TOP - 100.0, RD_TOP)
        placed.append((r, RD_TOP, "bulb strip"))
    for r0, r1, r2, r3, what in islands:
        B.box("island", mats["walk"], r0, r1, r2, r3, RD_TOP - 100.0, WALK_TOP)
        placed.append(((r0, r1, r2, r3), WALK_TOP, what))
    B.box("paint_white", mats["white"], br[0], br[1], br[2], br[3], RD_TOP - 0.2, RD_TOP + 1.1, shadow=False)
    placed.append(((br[0], br[1], br[2], br[3]), RD_TOP + 1.1, "stop bar"))
    log("bulb: %d asphalt strips, 2 corner islands, stop bar" % len(g["strips"]))

    # --- granite kerb ring (critical: a gap reads as unfinished) ...
    ring_placed = 0
    for k, s in enumerate(g["ring"]):
        r = (s[0], s[1], s[2], s[3])
        if not ok(r, RD_TOP - 30.0, KERB_TOP + 200.0, KERB_TOP, "kerb seg %d" % k):
            log("bulb blocked at kerb seg %d: nothing built" % k)
            return
    for k, s in enumerate(g["ring"]):
        B.box("kerb", mats["granite"], s[0], s[1], s[2], s[3], RD_TOP - 30.0, KERB_TOP, yaw=s[4])
        placed.append(((s[0], s[1], s[2], s[3]), KERB_TOP, "kerb seg %d" % k))
        ring_placed += 1
    log("kerb ring: %d of %d segments" % (ring_placed, NSEG))

    # --- footway annulus (best effort: skipped segs stay dirt verge) ...
    walk_segs = []
    for k, s in enumerate(g["walk"]):
        r = (s[0], s[1], s[2], s[3])
        if not ok(r, RD_TOP - 30.0, WALK_TOP + 200.0, WALK_TOP, "walk seg %d" % k, critical=False):
            continue
        B.box("walk", mats["walk"], s[0], s[1], s[2], s[3], RD_TOP - 30.0, WALK_TOP, yaw=s[4])
        placed.append((r, WALK_TOP, "walk seg %d" % k))
        walk_segs.append(r)
    log("footway annulus: %d of %d segments" % (len(walk_segs), NSEG))

    # --- white edge-line ring (best effort) ...
    npaint = 0
    for k, s in enumerate(g["paint"]):
        r = (s[0], s[1], s[2], s[3])
        if not ok(r, RD_TOP - 0.2, RD_TOP + 1.1, RD_TOP + 1.1, "edge paint %d" % k, critical=False):
            continue
        B.box("paint_white", mats["white"], s[0], s[1], s[2], s[3], RD_TOP - 0.2, RD_TOP + 1.1,
              shadow=False, yaw=s[4])
        placed.append((r, RD_TOP + 1.1, "edge paint %d" % k))
        npaint += 1
    log("edge-line ring: %d of %d segments" % (npaint, NSEG))

    # --- centre manhole (a 3D disc mesh sitting into the asphalt, not a flat box, so the
    # box-top rule does not apply; exempt from the my-own overlap check) ...
    if ok((BX - 50, BX + 50, BY - 50, BY + 50), RD_TOP, RD_TOP + 100.0, RD_TOP + 0.35,
          "centre manhole", critical=False, exempt_mine=True):
        B.add("manhole", meshes["disc"], mats["iron"],
              xform(BX, BY, RD_TOP + 0.35, 31.0, 0.7, 0.7, 3.0), False)
        log("centre manhole placed")

    # --- two street lamps on the annulus (only where a walk seg was placed) ...
    nlamps = 0
    for x, y, dx in LAMPS:
        if not any(r[0] < x < r[1] and r[2] < y < r[3] for r in walk_segs):
            log("skip lamp at %.0f,%.0f: no footway under it" % (x, y))
            continue
        if not ok((x - 40, x + 40, y - 40, y + 40), WALK_TOP + 0.5, RD_TOP + LAMP_TOP + 30.0,
                  WALK_TOP + 8.0, "lamp at %.0f,%.0f" % (x, y), critical=False):
            continue
        street_lamp(B, meshes, mats, x, y, dx, WALK_TOP, RD_TOP)
        nlamps += 1
    log("lamps: %d of %d" % (nlamps, len(LAMPS)))

    B.flush()
    log("done: Gate Avenue stub ends in a turning circle at %.0f,%.0f r %.0f "
        "(if job 48 later ties the avenue south, rework this bulb)" % (BX, BY, BR))
    log("skipped %d spots that were not clear" % clear.skipped)


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
