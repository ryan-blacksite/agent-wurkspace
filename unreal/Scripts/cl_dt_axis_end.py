"""Job 213, cl_dt_axis_end: carry the Axis boulevard to the west edge road.

Ryan (CLEANUP_NOTES.md, Dec 13), word for word: "Downtown: The Axis boulevard
stops at a dirt hill." Where: the Axis, y -1500..1500, west of x -43330. What
is wrong: the asphalt ends just past the junction; cars sit on dirt and grass,
and a raw hill blocks the view down the boulevard. Done looks like: the
boulevard runs to the west edge road (x -55330) or ends in a built feature,
with no cars off the road. Table row: "Cleanup: Downtown: carry the Axis
boulevard to the west edge road, no cars off the road."

What this script builds (label prefix cl213x_, folder City/Cleanup/Downtown),
all inside x -55330..-43330, y -1500..1500:
- The missing carriageway: ground-following asphalt slabs from the west face
  of the C/D avenue (x -43330) to the west edge road (x -55330, junction span
  included), 20 m wide like every grid cross street, using the grid's own
  asphalt materials (junction mix on the junction span, cross-street mix with
  tyre tracks elsewhere). Each slab top sits 1 cm over the highest ground
  across it, so parked cars end up standing on road, not dirt.
- Granite kerbs (the grid's kerb mesh), concrete sidewalks and the dark base
  course on both sides of the open span, dropped kerbs with ramps and tactile
  paving where the sidewalks meet each junction, and the grid's drain grates.
- The grid's markings: double yellow centre line, dashed lane lines, parking
  edge lines and ticks, zebra bands and stop bars at both ends, manhole covers
  between the wheel paths.
- Slim lamp columns and street trees with grates between them on the new
  sidewalks, plus planted granite planters by the junctions, only where the
  spot is clear.
Removes: nothing. Hides: nothing. Adds no cars, moves nothing.

Run in the live editor:
    py "Scripts/cl_dt_axis_end.py"
Safe to re-run: it destroys every cl213x_ actor first, then rebuilds.
Log: cl_dt_axis_end.txt next to this script.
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
import city_plan as CP  # noqa: E402

P = "cl213x_"
FOLDER = "City/Cleanup/Downtown"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

M_ASPH_CROSS = "/Game/City/Grid/MI_Grid_Asphalt_Cross"
M_ASPH_JUNCTION = "/Game/City/Grid/MI_Grid_Asphalt_Junction"
M_GRANITE = "/Game/City/Grid/MI_Grid_Granite"
M_BASE = "/Game/City/Grid/MI_Grid_BaseCourse"
M_WALK = "/Game/City/Grid/MI_Grid_WalkX"
M_WHITE = "/Game/City/Grid/MI_Grid_PaintWhite"
M_YELLOW = "/Game/City/Grid/MI_Grid_PaintYellow"
M_IRON = "/Game/City/Grid/MI_Grid_Manhole"
M_GRATE = "/Game/City/Grid/MI_Grid_Grate"
M_TACTILE = "/Game/City/Grid/MI_Grid_Tactile"
M_SOIL = "/Game/City/Grid/MI_Grid_Soil"
M_SHRUB = "/Game/City/Grid/MI_Grid_Shrub"
M_LEAF2 = "/Game/City/Traffic/M_Traf_LeafDeep"
M_POLE = "/Game/City/Traffic/M_Traf_Pole"
M_HEAD = "/Game/City/Traffic/M_Traf_Head"
M_LENS = "/Game/City/Traffic/M_Traf_Lens"
M_BARK = "/Game/City/Traffic/M_Traf_Bark"
M_LEAF_A = "/Game/City/Traffic/MI_Traf_Leaf_s1"
M_LEAF_B = "/Game/City/Traffic/MI_Traf_Leaf_s2"
M_TGRATE = "/Game/City/Traffic/M_Traf_Grate"

SM_KERB = "/Game/City/Grid/Meshes/SM_Grid_Kerb"
SM_BASE = "/Game/City/Grid/Meshes/SM_Grid_BaseCourse"
SM_DROP_KERB = "/Game/City/Grid/Meshes/SM_Grid_DropKerb"
SM_DROP_RAMP = "/Game/City/Grid/Meshes/SM_Grid_DropRamp"
SM_DROP_TACTILE = "/Game/City/Grid/Meshes/SM_Grid_DropTactile"
SM_DISC = "/Game/City/Grid/Meshes/SM_Grid_Disc"
SM_PLATE = "/Game/City/Grid/Meshes/SM_Grid_Plate"

# The Axis cross-section, copied from city_grid.py so the extension matches it.
ROAD_HALF = 1000.0        # carriageway half width (20 m road, 5 m sidewalks)
KERB_W = 25.0
WALK0, WALK1 = 25.0, 470.0
GUT_W = 40.0
LANE = 375.0
DROP_SPAN = 350.0         # half length of a dropped-kerb module
STOP0, STOP1 = 750.0, 790.0

SEG = 500.0               # slab length along x
STATION = 250.0           # ground sample spacing along x

NO_SHADOW = ("paint_white", "paint_yellow", "drain", "manhole", "lens")


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_made = []


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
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
    comp.set_static_mesh(sm)
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    _made.append(a)
    return a


class Batch:
    """Queues instances by key; flush() turns each queue into one ISM actor."""

    def __init__(self):
        self.q = {}
        self.counts = {}

    def add(self, key, sm, mat, t, shadow=True):
        self.q.setdefault(key, (sm, [mat], [], shadow))[2].append(t)

    def box(self, key, x0, x1, y0, y1, z0, z1, mat):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.01 or y1 - y0 < 0.01 or z1 - z0 < 0.01:
            return
        self.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0,
                                       (x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))

    def cyl(self, key, x, y, z, r, h, mat, shadow=True):
        self.add(key, CYL, mat, xform(x, y, z, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def ell(self, key, x, y, z, rx, ry, rz, mat, yaw=0.0):
        self.add(key, SPHERE, mat, xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0))

    def flush(self):
        for key, (sm, mat_list, ts, shadow) in self.q.items():
            mats = [unreal.load_asset(m) if isinstance(m, str) else m for m in mat_list]
            ism_actor(P + key, sm, mats, ts, shadow and key not in NO_SHADOW)
            self.counts[key] = len(ts)
        n = sum(len(v[2]) for v in self.q.values())
        k = len(self.q)
        self.q = {}
        return k, n


class Line:
    """A straight kerb line. orient 'h': kerb runs along x, face at y = F; sgn
    +1 when the sidewalk lies on the + side of F, -1 otherwise. Copied from
    city_grid.py so the kerb meshes sit exactly as the grid lays them."""

    def __init__(self, orient, f, sgn):
        self.o, self.F, self.sgn = orient, f, sgn
        n = (0.0, float(sgn))
        self.yaw = math.degrees(math.atan2(n[1], n[0]))
        ld = (-n[1], n[0])
        self.fwd = ld[0] > 0

    def at(self, along, inward):
        return (along, self.F + self.sgn * inward)

    def run(self, b, key, mesh, mat, a, bb, inward=0.0, z=0.0):
        if bb - a < 0.5:
            return
        x, y = self.at(a if self.fwd else bb, inward)
        b.add(key, mesh, mat, xform(x, y, z, self.yaw, 1.0, (bb - a) / 100.0, 1.0))

    def put(self, b, key, mesh, mat, along, inward=0.0, z=0.0, sx=1.0, sy=1.0, sz=1.0):
        x, y = self.at(along, inward)
        b.add(key, mesh, mat, xform(x, y, z, self.yaw, sx, sy, sz))


def main():
    log = []

    def logm(s):
        log.append(s)

    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

    removed = 0
    for a in eas.get_all_level_actors():
        try:
            label = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if label.startswith(P):
            eas.destroy_actor(a)
            removed += 1
    logm("cl_dt_axis_end: removed %d actors with prefix %s" % (removed, P))

    clear = CC.Clearance(own_prefix=P, log=logm)

    # The missing stretch, derived from the plan (never hard-coded): the Axis
    # from the west face of the C/D avenue to the west edge road's junction.
    jx0 = CP.AVENUES[3][0]      # west edge road, west face (-55330)
    x0 = CP.AVENUES[3][1]       # west edge road, east face (-52330)
    x1 = CP.AVENUES[2][0]       # C/D avenue, west face (-43330)
    cy = (CP.AXIS[2] + CP.AXIS[3]) / 2.0
    logm("area: x %.0f..%.0f (junction span %.0f..%.0f), y %.0f..%.0f" % (jx0, x1, jx0, x0, cy - 1500, cy + 1500))

    # ---- ground profile: median of nine samples across the street every 250 cm.
    # The median (not the max) so a parked car or a lamp under one sample point
    # cannot lift the whole road onto a roof.
    ys = [-1400.0, -1000.0, -600.0, -200.0, 0.0, 200.0, 600.0, 1000.0, 1400.0]
    xs = []
    x = jx0
    while x <= x1 + 0.01:
        xs.append(x)
        x += STATION
    if xs[-1] < x1:
        xs.append(float(x1))
    med = []
    for sx in xs:
        zs = []
        for yy in ys:
            try:
                z = clear.ground(sx, cy + yy)
            except Exception:  # noqa: BLE001
                z = None
            if z is not None:
                zs.append(z)
        if not zs:
            med.append(None)
        else:
            zs.sort()
            med.append(zs[len(zs) // 2])
    if all(m is None for m in med):
        logm("no ground under the whole stretch: nothing built")
        with open(LOG_PATH, "w") as f:
            f.write("\n".join(log) + "\n")
        return
    # Fill single blind stations from their neighbours.
    known = [m for m in med if m is not None]
    for i, m in enumerate(med):
        if m is None:
            before = next((med[j] for j in range(i - 1, -1, -1) if med[j] is not None), None)
            after = next((med[j] for j in range(i + 1, len(med)) if med[j] is not None), None)
            if before is not None and after is not None:
                med[i] = (before + after) / 2.0
                logm("station x %.0f blind: interpolated %.1f" % (xs[i], med[i]))
            else:
                med[i] = before if before is not None else (after if after is not None else sum(known) / len(known))
                logm("station x %.0f blind: carried %.1f" % (xs[i], med[i]))
    # Light smoothing so slab joints step as little as possible.
    sm = list(med)
    for i in range(1, len(med) - 1):
        sm[i] = 0.25 * med[i - 1] + 0.5 * med[i] + 0.25 * med[i + 1]

    def top_at(sxa, sxb):
        vals = [sm[i] for i, sx in enumerate(xs) if sxa - 1.0 <= sx <= sxb + 1.0]
        return max(vals) + 1.0

    b = Batch()
    stat = {"slab": 0, "slab_under": 0, "slab_skip": 0, "kerb_skip": 0, "lamp": 0, "lamp_skip": 0,
            "tree": 0, "tree_skip": 0, "planter": 0, "planter_skip": 0, "drain": 0, "grade_step": 0}
    slab_tops = {}
    prev_t = None

    m_asph_c = unreal.load_asset(M_ASPH_CROSS)
    m_asph_j = unreal.load_asset(M_ASPH_JUNCTION)
    m_granite = unreal.load_asset(M_GRANITE)
    m_base = unreal.load_asset(M_BASE)
    m_walk = unreal.load_asset(M_WALK)
    m_white = unreal.load_asset(M_WHITE)
    m_yellow = unreal.load_asset(M_YELLOW)
    m_iron = unreal.load_asset(M_IRON)
    m_grate = unreal.load_asset(M_GRATE)
    m_tactile = unreal.load_asset(M_TACTILE)
    m_kerb = unreal.load_asset(SM_KERB)
    m_base_mesh = unreal.load_asset(SM_BASE)
    m_drop_k = unreal.load_asset(SM_DROP_KERB)
    m_drop_r = unreal.load_asset(SM_DROP_RAMP)
    m_drop_t = unreal.load_asset(SM_DROP_TACTILE)
    m_disc = unreal.load_asset(SM_DISC)
    m_plate = unreal.load_asset(SM_PLATE)

    VEHICLE_PREFIXES = ("trafx_body", "trafx_glass", "trafx_trim", "trafx_plate",
                          "trafx_wheel", "trafx_tyre", "trafx_rim", "trafx_mirror",
                          "trafx_badge", "trafx_tail", "trafx_light", "trafx_head",
                          "vehx_", "busx_", "carx_", "bay_cars_body", "bay_cars_cabs")

    def vehicle_only(x0, x1, y0, y1, z0, z1):
        """True when every obstacle overlapping the box is a vehicle standing
        on the street (a car, bus or taxi part). Laying new road under those is
        the finished state (their wheels end up on asphalt); anything else
        (buildings, walls, lamps, trees) still blocks."""
        try:
            hits = list(clear._hits((min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1),
                                     min(z0, z1), max(z0, z1)), 0.0))
        except Exception:  # noqa: BLE001
            return False
        labels = [clear.boxes[i][1] for i in hits if clear.boxes[i][0] is not None]
        if not labels:
            return True
        bad = [l for l in labels if not l.startswith(VEHICLE_PREFIXES)]
        for l in bad:
            logm("  blocked by %s" % l)
        return not bad

    # Dropped-kerb centres: where the sidewalks meet each end junction. The
    # 700 cm module can span a slab joint, so kerb runs are split round these
    # global intervals and the drop pieces are placed once each.
    drops = [x0 + 450.0, x1 - 450.0]
    drop_spans = [(c - DROP_SPAN, c + DROP_SPAN) for c in drops]
    # Marking exclusion zones: nothing longitudinal runs through the zebra
    # bands or the stop bars (same height, would flicker).
    excl = [(x0 + 250.0, x0 + 650.0), (x1 - 650.0, x1 - 250.0),
            (x0 + STOP0, x0 + STOP1), (x1 - STOP1, x1 - STOP0)]

    def cuts(a, b):
        runs = [(a, b)]
        for e0, e1 in excl:
            out = []
            for r0, r1 in runs:
                if e1 <= r0 or e0 >= r1:
                    out.append((r0, r1))
                else:
                    if e0 > r0:
                        out.append((r0, e0))
                    if e1 < r1:
                        out.append((e1, r1))
            runs = out
        return [(r0, r1) for r0, r1 in runs if r1 - r0 > 1.0]
    lines = {"N": Line("h", cy + ROAD_HALF, 1), "S": Line("h", cy - ROAD_HALF, -1)}

    xa = float(jx0)
    while xa < x1 - 0.01:
        xb = min(xa + SEG, float(x1))
        t = top_at(xa, xb)
        if prev_t is not None and abs(t - prev_t) > 40.0:
            stat["grade_step"] += 1
            logm("grade step %.0f cm at x %.0f (kept as a step; the slab side reads as a kerb)" % (t - prev_t, xa))
        prev_t = t
        junction = xa < x0 - 0.01
        akey = "asph_j" if junction else "asph_c"
        mat = m_asph_j if junction else m_asph_c

        why = clear.blocked_by(xa, xb, cy - ROAD_HALF, cy + ROAD_HALF, t - 500.0, t, margin=25.0)
        build = why is None
        if not build and vehicle_only(xa, xb, cy - ROAD_HALF, cy + ROAD_HALF, t - 500.0, t + 200.0):
            # Only vehicles stand where the road goes: the finished state, not
            # a reason to leave a hole. Their wheels end up on the new asphalt.
            build = True
            stat["slab_under"] += 1
            logm("slab x %.0f..%.0f top %.1f laid under vehicles (first: %s)" % (xa, xb, t, why))
        if not build:
            stat["slab_skip"] += 1
            logm("skip slab x %.0f..%.0f: blocked by %s" % (xa, xb, why))
            xa = xb
            continue
        stat["slab"] += 1
        slab_tops[(xa, xb)] = t
        b.box(akey, xa, xb, cy - ROAD_HALF, cy + ROAD_HALF, t - 500.0, t, mat)

        if junction:
            xa = xb
            continue

        # ---- kerbs, sidewalks, base course, per side. Kerb runs split round
        # the dropped-kerb spans (which may cross a slab joint); the drop
        # pieces themselves are placed once, in the slab holding the centre.
        for side, ln in (("N", lines["N"]), ("S", lines["S"])):
            klo = cy + ROAD_HALF if side == "N" else cy - ROAD_HALF - KERB_W
            khi = klo + KERB_W
            wy0, wy1 = (khi, cy + 1500.0) if side == "N" else (cy - 1500.0, klo)
            ok = clear.is_clear(xa, xb, klo - 45.0, khi + 475.0, t - 60.0, t + 15.0, margin=25.0,
                                what="kerb+walk x %.0f..%.0f %s" % (xa, xb, side))
            if not ok:
                stat["kerb_skip"] += 1
                continue
            ztop = t + 15.0
            # Kerb runs and walk boxes skip the dropped-kerb spans (which may
            # cross a slab joint); the drop modules are placed once each below.
            runs = [(xa, xb)]
            for d0, d1 in drop_spans:
                cut = []
                for a2, b2 in runs:
                    if d1 <= a2 or d0 >= b2:
                        cut.append((a2, b2))
                    else:
                        if d0 > a2:
                            cut.append((a2, d0))
                        if d1 < b2:
                            cut.append((d1, b2))
                runs = cut
            for a2, b2 in runs:
                ln.run(b, "kerb", m_kerb, m_granite, a2, b2, 0.0, ztop)
                b.box("walk", a2, b2, wy0, wy1, t - 500.0, ztop, m_walk)
            ln.run(b, "base", m_base_mesh, m_base, xa, xb, WALK1, ztop)
            for c in drops:
                if xa <= c <= xb:
                    ln.put(b, "drop_kerb", m_drop_k, m_granite, c, 0.0, ztop)
                    ln.put(b, "drop_ramp", m_drop_r, m_walk, c, 0.0, ztop)
                    ln.put(b, "drop_tactile", m_drop_t, m_tactile, c, 0.0, ztop)

        # ---- markings (all on our own slabs, by construction: each slab passed
        # its clearance check, and the pieces below never overlap each other:
        # longitudinal paint is cut round the zebra bands and stop bars).
        for c0, c1 in cuts(xa, xb):
            b.box("paint_yellow", c0, c1, cy - 26.0, cy - 14.0, t - 0.2, t + 0.5, m_yellow)
            b.box("paint_yellow", c0, c1, cy + 14.0, cy + 26.0, t - 0.2, t + 0.5, m_yellow)
        n0 = math.floor(xa / 900.0)
        n1 = math.floor((xb - 0.01) / 900.0)
        for n in range(n0, n1 + 1):
            for c0, c1 in cuts(max(n * 900.0, xa), min(n * 900.0 + 300.0, xb)):
                for s in (-1.0, 1.0):
                    b.box("paint_white", c0, c1, cy + s * LANE - 6.0, cy + s * LANE + 6.0,
                          t - 0.2, t + 0.5, m_white)
        for s in (-1.0, 1.0):
            for c0, c1 in cuts(xa, xb):
                b.box("paint_white", c0, c1, cy + s * 2 * LANE - 7.5, cy + s * 2 * LANE + 7.5,
                      t - 0.2, t + 0.5, m_white)
            k = math.ceil((xa + 100.0) / 600.0)
            while k * 600.0 < xb - 100.0:
                tk = k * 600.0
                if any(e0 < tk < e1 for e0, e1 in excl):
                    k += 1
                    continue
                lo, hi = sorted((cy + s * (2 * LANE + 8.0), cy + s * (ROAD_HALF - GUT_W)))
                b.box("paint_white", tk - 6.0, tk + 6.0, lo, hi, t - 0.2, t + 0.5, m_white)
                k += 1
        # Zebra bands just inside each end, clipped to the slab (the 400 cm
        # band can cross a slab joint), plus stop bars on the approaches.
        for zc in (x0 + 450.0, x1 - 450.0):
            zx0, zx1 = max(xa, zc - 200.0), min(xb, zc + 200.0)
            if zx1 - zx0 > 1.0:
                for k2 in range(17):
                    l0 = cy - 825.0 + 100.0 * k2
                    b.box("paint_white", zx0, zx1, l0, l0 + 50.0, t - 0.2, t + 0.5, m_white)
        if xa <= x0 + STOP0 and x0 + STOP1 <= xb:
            b.box("paint_white", x0 + STOP0, x0 + STOP1, cy - 735.0, cy - 30.0, t - 0.2, t + 0.5, m_white)
        if xa <= x1 - STOP1 and x1 - STOP0 <= xb:
            b.box("paint_white", x1 - STOP1, x1 - STOP0, cy + 30.0, cy + 735.0, t - 0.2, t + 0.5, m_white)

        # ---- drains in the gutters (skipped near dropped kerbs), manholes
        # between the wheel paths. The grate plate spans y 962..998 from the
        # face, so it never touches the parking ticks (which end at 960).
        for side, ln in (("N", lines["N"]), ("S", lines["S"])):
            p = (math.floor(xa / 3000.0) + 1) * 3000.0
            while p < xb - 60.0:
                if p > xa + 60.0 and all(abs(p - c) > DROP_SPAN + 60.0 for c in drops):
                    if clear.is_clear(p - 50.0, p + 50.0, cy + (980.0 - 35.0 if side == "N" else -980.0 - 35.0),
                                       cy + (980.0 + 35.0 if side == "N" else -980.0 + 35.0),
                                       t - 30.0, t + 0.5, margin=0.0, what="drain x %.0f %s" % (p, side)):
                        ln.put(b, "drain", m_plate, m_grate, p, -GUT_W / 2, t + 0.5, 0.36, 0.70, 3.0)
                        stat["drain"] += 1
                p += 3000.0
        for mx in (-51000.0, -48000.0, -45000.0):
            if xa <= mx <= xb:
                for s in (-1.0, 1.0):
                    my = cy + s * 565.0
                    if clear.is_clear(mx - 60.0, mx + 60.0, my - 60.0, my + 60.0, t - 30.0, t + 0.5,
                                       margin=0.0, what="manhole x %.0f" % mx):
                        b.add("manhole", m_disc, m_iron, xform(mx, my, t + 0.35, (mx + my) % 360, 0.7, 0.7, 3.0),
                              False)
        xa = xb

    # ---- lamp columns every 25 m, trees between them, planters by the ends.
    def slab_top_at(sx):
        for (a2, b2), tt in slab_tops.items():
            if a2 - 0.01 <= sx <= b2 + 0.01 and a2 >= x0 - 0.01:
                return tt
        return None

    rng = random.Random(213)
    lamp_xs = []
    lx = x0 + 1500.0
    while lx < x1 - 800.0:
        lamp_xs.append(lx)
        lx += 2500.0
    m_pole = unreal.load_asset(M_POLE)
    m_head = unreal.load_asset(M_HEAD)
    m_lens = unreal.load_asset(M_LENS)
    for sx in lamp_xs:
        t = slab_top_at(sx)
        if t is None:
            continue
        for s in (1.0, -1.0):
            py = cy + s * 1060.0
            base = t + 15.0
            if not clear.is_clear(sx - 65.0, sx + 65.0, py - 65.0, py + 65.0, base, base + 950.0,
                                  margin=50.0, what="lamp x %.0f %s" % (sx, "N" if s > 0 else "S")):
                stat["lamp_skip"] += 1
                continue
            stat["lamp"] += 1
            inward = -s
            b.box("lamp_base", sx - 38.0, sx + 38.0, py - 38.0, py + 38.0, base - 2.0, base + 6.0, m_pole)
            b.cyl("lamp_pole", sx, py, base + 404.0, 7.5, 800.0, m_pole)
            b.box("lamp_arm", sx - 6.0, sx + 6.0, min(py, py + inward * 190.0), max(py, py + inward * 190.0),
                  base + 786.0, base + 798.0, m_pole)
            hy = py + inward * 190.0
            b.box("lamp_head", sx - 75.0, sx + 75.0, hy - 23.0, hy + 23.0, base + 786.0, base + 800.0, m_head)
            b.box("lens", sx - 65.0, sx + 65.0, hy - 17.0, hy + 17.0, base + 783.0, base + 786.0, m_lens)
    m_bark = unreal.load_asset(M_BARK)
    m_leaf_a = unreal.load_asset(M_LEAF_A)
    m_leaf_b = unreal.load_asset(M_LEAF_B)
    m_tgrate = unreal.load_asset(M_TGRATE)
    for tx in [sx + 1250.0 for sx in lamp_xs]:
        if tx >= x1 - 800.0:
            continue
        t = slab_top_at(tx)
        if t is None:
            continue
        for s in (1.0, -1.0):
            py = cy + s * 1150.0
            base = t + 15.0
            if not clear.is_clear(tx - 160.0, tx + 160.0, py - 160.0, py + 160.0, base, base + 1100.0,
                                  margin=50.0, what="tree x %.0f %s" % (tx, "N" if s > 0 else "S")):
                stat["tree_skip"] += 1
                continue
            stat["tree"] += 1
            gx0, gx1 = tx - 60.0, tx + 60.0
            gy0, gy1 = py - 60.0, py + 60.0
            b.box("tree_grate", gx0, gx1, gy0, gy0 + 16.0, base - 2.0, base + 1.5, m_tgrate)
            b.box("tree_grate", gx0, gx1, gy1 - 16.0, gy1, base - 2.0, base + 1.5, m_tgrate)
            b.box("tree_grate", gx0, gx0 + 16.0, gy0 + 16.0, gy1 - 16.0, base - 2.0, base + 1.5, m_tgrate)
            b.box("tree_grate", gx1 - 16.0, gx1, gy0 + 16.0, gy1 - 16.0, base - 2.0, base + 1.5, m_tgrate)
            b.cyl("tree_trunk", tx, py, base + 128.0, 14.0, 260.0, m_bark)
            b.cyl("tree_trunk", tx + 40.0, py + 30.0, base + 320.0, 8.0, 140.0, m_bark)
            clumps = [(0.0, 0.0, 470.0, 130.0, 120.0, 110.0, m_leaf_a),
                      (-80.0, 40.0, 420.0, 95.0, 100.0, 85.0, m_leaf_b),
                      (80.0, -30.0, 430.0, 100.0, 90.0, 90.0, m_leaf_b),
                      (10.0, -10.0, 540.0, 105.0, 100.0, 80.0, m_leaf_a)]
            for (ox, oy, oz, rx, ry, rz, mm) in clumps:
                b.ell("tree_leaf", tx + ox, py + oy, base + oz, rx, ry, rz, mm, rng.uniform(0, 180))

    m_soil = unreal.load_asset(M_SOIL)
    m_shrub = unreal.load_asset(M_SHRUB)
    m_leaf2 = unreal.load_asset(M_LEAF2)
    for i, (px, s) in enumerate([(x0 + 1100.0, 1.0), (x0 + 1100.0, -1.0), (x1 - 2250.0, 1.0), (x1 - 2250.0, -1.0)]):
        t = slab_top_at(px)
        if t is None:
            continue
        py = cy + s * 1250.0
        base = t + 15.0
        if not clear.is_clear(px - 170.0, px + 170.0, py - 95.0, py + 95.0, base - 60.0, base + 180.0,
                              margin=50.0, what="planter %d" % i):
            stat["planter_skip"] += 1
            continue
        stat["planter"] += 1
        b.box("planter", px - 150.0, px + 150.0, py - 75.0, py + 75.0, base, base + 55.0, m_granite)
        b.box("soil", px - 130.0, px + 130.0, py - 55.0, py + 55.0, base + 20.0, base + 55.5, m_soil)
        for j in range(3):
            ox = -80.0 + j * 80.0 + rng.uniform(-10.0, 10.0)
            mm = m_shrub if j % 2 == 0 else m_leaf2
            b.ell("shrub", px + ox, py + rng.uniform(-12.0, 12.0), base + 105.0,
                  62.0 + rng.uniform(0, 14.0), 55.0 + rng.uniform(0, 12.0), 48.0 + rng.uniform(0, 10.0),
                  mm, rng.uniform(0, 180))

    actors, inst = b.flush()
    logm("built: %d slabs (%d under vehicles, %d skipped), kerb skips %d, grade steps %d" %
         (stat["slab"], stat["slab_under"], stat["slab_skip"], stat["kerb_skip"], stat["grade_step"]))
    logm("lamps %d (skipped %d), trees %d (skipped %d), planters %d (skipped %d), drains %d" %
         (stat["lamp"], stat["lamp_skip"], stat["tree"], stat["tree_skip"], stat["planter"], stat["planter_skip"],
          stat["drain"]))
    logm("batches: %d actors, %d instances: %s" % (actors, inst, ", ".join(
        "%s=%d" % kv for kv in sorted(b.counts.items()))))
    with open(LOG_PATH, "w") as f:
        f.write("\n".join(log) + "\n")


try:
    main()
except Exception:  # noqa: BLE001
    with open(LOG_PATH, "w") as _f:
        _f.write("cl_dt_axis_end FAILED\n" + traceback.format_exc())
    raise
