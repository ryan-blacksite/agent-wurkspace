"""cl_nw_stray_trees: Cleanup job 247, Northwest stray tree and post line (office swarm).

SWARM.md job table, row 247, word for word:
"Cleanup: Northwest: remove or give a street to the stray tree and post line"
(label prefix cl247x_, folder City/Cleanup/Northwest)

CLEANUP_NOTES.md heading, word for word:
"Northwest: A stray line of trees and posts in open dirt"
- **Where:** about x -87500..-80000, y 40000. Shot `09_nw_ring2_top.jpg`.
- **What's wrong:** A row of trees and white posts stands alone, far from any street or building.
- **Done looks like:** The row lines a real street, or it is removed.

What this script does (the "give it a street" half of the done line; nothing existing is
removed, hidden, moved or edited -- the only actors destroyed are this job's own cl247x_
actors at the start of the run, so the removal half is not taken here):

- Finds the stray row at run time: trunk/flare and lamp/bollard-post instances in the
  search box around the notes' position (x -89000..-79000, y 36500..43500), clustered by
  y. The dominant east-west line (the most distinct x positions) is the row; its median
  y and every trunk/post x on it are logged.
- Builds the street the row is waiting for, on the G-N4 frontage between the two avenues
  (x -88330..-79330, the block width of G-N4, whose park edge trees these are). If the row
  sits within 26 m of the planned cross street south of N4 (outskirts_plan
  NEW_CROSS_STREETS, y 34500..37500, centre 36000) the street is built on that planned
  line and the north sidewalk is widened to the row; otherwise the street is centred
  1150 cm south of the row so the row stands on its north sidewalk.
- Cross-section follows job 34 (out_roads.py) at downtown scale: 20 m asphalt carriageway
  (MI_Grid_Asphalt_Cross), granite kerbs (25 cm, top 15 cm above asphalt), 5 m sidewalks
  (MI_Grid_WalkX) with base-course back strips, double yellow centre lines, dashed lane
  lines at +-375 cm, parking edge lines, and street lamps (street_traffic.py's
  SM_Traf_Pole builder) every 25 m on the south sidewalk. The north sidewalk's lamps are
  the row's own posts, so none are added there. Granite end walls close a built end that
  does not meet an existing street at an avenue.
- Like out_roads.py, the road follows the traced ground rather than assuming a height: ground is traced
  every 2.5 m at centre line, both kerb lines and both sidewalk backs, the profile is the
  lowest line above all of them no steeper than SLOPE_ROAD (10 %), pieces are pitched
  vertex to vertex, and a stretch needing more than 300 cm of fill, with no ground, or
  blocked is skipped and logged.
- Chunks (5 m) where job 34's street already stands (oroadx_/gridx_ asphalt, walk, kerb
  or junction pieces overlapping the chunk) are left alone and logged: this job only
  fills the missing stretch, so no surface is ever duplicated under another.
- The north sidewalk is built in segments between the row's trunks and posts (their
  grates/bases already stand there), each segment checked clear first; the row itself is
  never touched. Every other piece is checked with city_clear.Clearance.is_clear before
  it is queued (road surfaces are not claimed, as in out_roads.py; lamps are). Nothing is placed outside the G-N4 frontage strip
  x -88330..-79330 around the street.

Run in the live editor (PC session only):
    py "Scripts/cl_nw_stray_trees.py"
Log: cl_nw_stray_trees.txt next to this script.
"""
import bisect
import math
import os
import statistics
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

P = "cl247x_"
FOLDER = "City/Cleanup/Northwest"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"

GRID = "/Game/City/Grid"
TRAF = "/Game/City/Traffic"
# Existing materials only (checked under unreal/Content on this branch). A key with no
# loadable path stops the run before anything is destroyed.
MATS = {
    "asphalt": GRID + "/MI_Grid_Asphalt_Cross",
    "walk": GRID + "/MI_Grid_WalkX",
    "granite": GRID + "/MI_Grid_Granite",
    "base": GRID + "/MI_Grid_BaseCourse",
    "paint_white": GRID + "/MI_Grid_PaintWhite",
    "paint_yellow": GRID + "/MI_Grid_PaintYellow",
    "pole": TRAF + "/M_Traf_Pole",
    "lens": TRAF + "/M_Traf_Lens",
}
POLE_MESH = TRAF + "/SM_Traf_Pole"

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ML = unreal.MathLibrary
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

LOG = []
COUNT = {}
SKIPPED = []
M = {}

# ---- the job's ground: G-N4 frontage between the outer avenue and the F/G avenue
AX0, AX1 = -88330.0, -79330.0          # west and east ends of the built stretch (block lines)
PLANNED_CY = 36000.0                   # planned cross street south of N4 (y 34500..37500)
SEARCH = (-89000.0, -79000.0, 36500.0, 43500.0)   # notes: about x -87500..-80000, y 40000
HC = 1000.0                            # carriageway half width (kerb face), job 34's section
KERB_W = 25.0
WALK_W = 475.0                         # concrete walk width out from the kerb (25..500)
BACK_W = 25.0                          # base-course strip at the walk back
REVEAL = 15.0                          # kerb / walk top above the asphalt
K = 0.10                               # SLOPE_ROAD: steepest road grade
VSTEP = 250.0                          # ground sample / profile vertex spacing
CHUNK = 500.0                          # clearance is checked 5 m at a time
MAX_FILL = 300.0                       # most fill under a road before the stretch stops
PAINT_UP = 1.2                         # paint top above the asphalt (never the same height)
LAMP_TOP = 850.0
LAMP_REACH = 190.0
LAMP_IN = 65.0                         # pole centre in from the kerb face
LAMP_EVERY = 2500.0
NO_SHADOW = ("paint_white", "paint_yellow", "lamp_lens")

ROW_Y = None                           # median y of the stray row (cm, world)
ROW_OBS = []                           # [(x0, x1)] trunk/post intervals along the row
CY = None                              # street centre line y (world)
NORTH_BACK = None                      # north sidewalk back line y (world)


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def xform_axes(loc, X, Z, scale):
    """A transform at loc whose local x is X and local z is Z (both unit, orthogonal)."""
    rot = ML.make_rot_from_xz(unreal.Vector(*X), unreal.Vector(*Z))
    return unreal.Transform(unreal.Vector(*loc), rot, unreal.Vector(*scale))


def load_materials():
    """Existing materials and the lamp pole mesh only; stop before destroying anything if one is missing."""
    for key, path in MATS.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"missing material {key}: {path} (run city_grid.py / street_traffic.py first)")
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError(f"material {key} at {path} did not load")
        M[key] = mat
    if not eal.does_asset_exist(POLE_MESH) or unreal.load_asset(POLE_MESH) is None:
        raise RuntimeError(f"missing mesh: {POLE_MESH} (run street_traffic.py first)")
    log(f"materials: {len(M)} existing assets and the lamp pole mesh loaded, none created")


# ------------------------------------------------------------------ instancing (out_roads.py's pattern)
_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Instances queued by part key (one mesh, one material, one shadow flag per key); flush() spawns one actor each."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        self.q.setdefault(key, (mesh, mat, [], shadow))[2].append(t)

    def box(self, key, x0, x1, y0, y1, z0, z1, mat, shadow=True):
        if abs(x1 - x0) < 0.05 or abs(y1 - y0) < 0.05 or abs(z1 - z0) < 0.05:
            return
        self.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0,
                                       abs(x1 - x0) / 100, abs(y1 - y0) / 100, abs(z1 - z0) / 100), shadow)

    def cyl(self, key, x, y, z0, z1, r, mat, mesh=CYL):
        self.add(key, mesh, mat, xform(x, y, (z0 + z1) / 2, 0.0, r / 50, r / 50, (z1 - z0) / 100))

    def beam(self, key, p0, p1, w, h, mat):
        """A cube beam from p0 to p1, w wide and h tall (cross-section), straight in yaw and pitch."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        d = math.hypot(dx, dy)
        ln = math.sqrt(d * d + dz * dz)
        yaw = math.degrees(math.atan2(dy, dx)) if d > 0.01 else 0.0
        pitch = math.degrees(math.atan2(dz, d)) if d > 0.01 else 90.0
        self.add(key, CUBE, mat, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2, yaw,
                                       ln / 100, w / 100, h / 100, pitch=pitch))

    def flush(self):
        n = 0
        for key, (mesh, mat, ts, shadow) in sorted(self.q.items()):
            ism_actor(key, mesh, mat, ts, shadow and key not in NO_SHADOW)
            n += len(ts)
            bump("inst_" + key, len(ts))
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


def pbox(B, key, mat, xa, xb, ya, yb, za, zb, depth, gmin, shadow=True):
    """A cube from along xa to xb (top line from za to zb, pitched), across ya..yb, depth deep under its top.

    gmin is the lowest road ground over the piece; the box runs 20 cm under it so no edge floats."""
    if xb - xa < 0.05 or abs(yb - ya) < 0.05:
        return
    depth = max(depth, min(za, zb) - gmin + 20.0, 1.0)
    m = (zb - za) / (xb - xa)
    ln = math.sqrt((xb - xa) ** 2 + (zb - za) ** 2)
    L = math.sqrt(1.0 + m * m)
    X = (1.0 / L, 0.0, m / L)
    Z = (-m / L, 0.0, 1.0 / L)
    xm, ym, zm = (xa + xb) / 2.0, (ya + yb) / 2.0, (za + zb) / 2.0
    loc = (xm - Z[0] * depth / 2.0, ym, zm - Z[2] * depth / 2.0)
    B.add(key, CUBE, mat, xform_axes(loc, X, Z, (ln / 100.0, abs(yb - ya) / 100.0, depth / 100.0)), shadow)


def hidden(a):
    try:
        return bool(a.is_hidden_ed())
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ find the stray row
def discover_row():
    """The stray row's (median y, [(x0, x1)] trunk/post intervals) from the level, or None (logged).

    Counts trunk/flare and lamp-pole/post instance centres in the search box, clusters them
    by y (250 cm bins) and by x (250 cm), and takes the east-west line with the most
    distinct x positions. Nothing is moved or hidden: this only reads the level."""
    global ROW_Y, ROW_OBS
    pts = []                             # (x, y, is_tree, label)
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(P) or hidden(a):
            continue
        low = label.lower()
        lab_tree = "trunk" in low or "flare" in low
        lab_post = "lamp_pole" in low or "lamp_post" in low or "bollard" in low
        # (a lamp or tree built as plain actors may say it only in the mesh name: checked per component below)
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible():
                continue
            sm = c.static_mesh
            mname = sm.get_name().lower() if sm else ""
            is_tree = lab_tree or mname in ("sm_traf_trunk", "sm_traf_flare") or \
                ("trunk" in mname and "crown" not in mname)
            is_post = lab_post or ("lamp" in mname and "pole" in mname)
            if not (is_tree or is_post):
                continue
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                if sm is None:
                    continue
                for i in range(c.get_instance_count()):
                    t = c.get_instance_transform(i, True)
                    pt = t.transform_location(unreal.Vector(0.0, 0.0, 0.0))
                    if SEARCH[0] <= pt.x <= SEARCH[1] and SEARCH[2] <= pt.y <= SEARCH[3]:
                        pts.append((pt.x, pt.y, is_tree, label))
            else:
                o, _e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                if SEARCH[0] <= o.x <= SEARCH[1] and SEARCH[2] <= o.y <= SEARCH[3]:
                    pts.append((o.x, o.y, is_tree, label))
    if not pts:
        log(f"stray row: no tree trunks or lamp posts found in x {SEARCH[0]:.0f}..{SEARCH[1]:.0f}, "
            f"y {SEARCH[2]:.0f}..{SEARCH[3]:.0f}; nothing built")
        return None
    bins = {}
    for x, y, is_tree, label in pts:
        bins.setdefault(round(y / 250.0), []).append((x, y, is_tree, label))

    def clusters(members):
        """Distinct x positions (250 cm apart) in one y bin: [(cx, cy, is_tree, [labels])]."""
        out = []
        for x, y, is_tree, label in sorted(members):
            if out and x - out[-1][0] < 250.0:
                cx, cy, it, labs = out[-1]
                n = len(labs)
                out[-1] = ((cx * n + x) / (n + 1), (cy * n + y) / (n + 1), it or is_tree, labs + [label])
            else:
                out.append((x, y, is_tree, [label]))
        return out

    best = None
    for key, members in sorted(bins.items()):
        cl = clusters(members)
        span = cl[-1][0] - cl[0][0] if len(cl) > 1 else 0.0
        score = (len(cl), span, -abs(key * 250.0 - 40000.0))
        if best is None or score > best[0]:
            best = (score, cl)
    _score, cl = best
    span = cl[-1][0] - cl[0][0] if len(cl) > 1 else 0.0
    if len(cl) < 4 or span < 3000.0:
        log(f"stray row: strongest line in the search box has only {len(cl)} trunk/post positions "
            f"over {span:.0f} cm; no clear stray row, nothing built")
        return None
    ROW_Y = round(statistics.median(c[1] for c in cl) / 5.0) * 5.0
    ROW_OBS = []
    for cx, _cy, _it, _labs in cl:
        if ROW_OBS and cx - 90.0 <= ROW_OBS[-1][1]:
            ROW_OBS[-1] = (ROW_OBS[-1][0], cx + 90.0)
        else:
            ROW_OBS.append((cx - 90.0, cx + 90.0))
    trees = sum(1 for c in cl if c[2])
    ex = sorted({lab for c in cl for lab in c[3]})[:4]
    log(f"stray row: {len(cl)} positions ({trees} tree trunks, {len(cl) - trees} posts) at y {ROW_Y:.0f}, "
        f"x {cl[0][0]:.0f}..{cl[-1][0]:.0f} ({span / 100.0:.0f} m); from {', '.join(ex)}")
    log("stray row: kept in place; the street is built to line it (nothing hidden, moved or removed)")
    return ROW_Y


# ------------------------------------------------------------------ street already built by job 34?
def existing_street_boxes():
    """Plan boxes (x0, x1, y0, y1, label) of job 34 / downtown street pieces near this street.

    Only used to leave built chunks alone: a chunk these pieces already cover is skipped,
    so this job never lays a second surface over job 34's."""
    boxes = []
    ylo, yhi = CY - 3500.0, NORTH_BACK + 3500.0
    words = ("asph", "walk", "kerb", "base_course", "retaining", "corner", "fillet", "drop", "junc")
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(P) or hidden(a):
            continue
        if not label.startswith(("oroadx_", "gridx_")):
            continue
        if not any(w in label.lower() for w in words):
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible():
                continue
            sm = c.static_mesh
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                if sm is None:
                    continue
                bb = sm.get_bounding_box()
                lo, hi = bb.min, bb.max
                corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
                for i in range(c.get_instance_count()):
                    t = c.get_instance_transform(i, True)
                    pt = t.transform_location(unreal.Vector(0.0, 0.0, 0.0))
                    if not (AX0 - 3500.0 <= pt.x <= AX1 + 3500.0 and ylo <= pt.y <= yhi):
                        continue
                    ps = [t.transform_location(p) for p in corners]
                    boxes.append((min(p.x for p in ps), max(p.x for p in ps),
                                  min(p.y for p in ps), max(p.y for p in ps), label))
            else:
                o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                if AX0 - 3500.0 <= o.x <= AX1 + 3500.0 and ylo <= o.y <= yhi:
                    boxes.append((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, label))
    return boxes


def overlaps_existing(boxes, x0, x1, y0, y1, need_x=200.0, need_y=200.0):
    """Label of an existing street piece covering a good part of this rectangle, else None."""
    for bx0, bx1, by0, by1, label in boxes:
        if min(x1, bx1) - max(x0, bx0) >= need_x and min(y1, by1) - max(y0, by0) >= need_y:
            return label
    return None


# ------------------------------------------------------------------ ground profile (out_roads.py's method, one street)
class Profile:
    def __init__(self, clear):
        self.xs = [AX0 + VSTEP * i for i in range(int(round((AX1 - AX0) / VSTEP)) + 1)]
        self.valid = []
        self.Z = []
        self.GMIN = []
        F, gmin = [], []
        for x in self.xs:
            g = [clear.ground(x, CY), clear.ground(x, CY + HC), clear.ground(x, CY - HC),
                 clear.ground(x, CY - HC - WALK_W - BACK_W), clear.ground(x, NORTH_BACK)]
            if any(v is None for v in g):
                F.append(-1.0e9)      # no ground: the envelope carries the last good height across, valid stays False
                gmin.append(0.0)
                self.valid.append(False)
            else:
                F.append(max(g[0] + 2.0, g[1] + 2.0, g[2] + 2.0, g[3] - 13.0, g[4] - 13.0))
                gmin.append(min(g[0], g[1], g[2]))
                self.valid.append(True)
        E = list(F)
        for i in range(1, len(self.xs)):
            E[i] = max(E[i], E[i - 1] - K * VSTEP)
        for i in range(len(self.xs) - 2, -1, -1):
            E[i] = max(E[i], E[i + 1] - K * VSTEP)
        self.Z = E
        self.GMIN = gmin
        for i in range(len(self.xs)):
            if self.valid[i] and E[i] - gmin[i] > MAX_FILL:
                self.valid[i] = False
                log(f"  profile x {self.xs[i]:.0f}: street would need {E[i] - gmin[i]:.0f} cm of fill "
                    f"(most {MAX_FILL:.0f}); this stretch stops here")

    def _seg(self, x):
        i = bisect.bisect_right(self.xs, x) - 1
        return min(max(i, 0), len(self.xs) - 2)

    def z(self, x):
        """Asphalt top z at x, or None where the profile is broken."""
        i = self._seg(x)
        if not (self.valid[i] and self.valid[i + 1]):
            return None
        t = (x - self.xs[i]) / VSTEP
        return self.Z[i] + (self.Z[i + 1] - self.Z[i]) * t

    def gmin(self, xa, xb):
        """Lowest road ground over [xa, xb] from the samples in it (chunk depths and claims)."""
        vals = [self.GMIN[i] for i in range(len(self.xs)) if self.valid[i] and xa - 1 <= self.xs[i] <= xb + 1]
        return min(vals) if vals else 0.0

    def cuts(self, xa, xb):
        """[xa, ...profile vertices inside..., xb]: piece boundaries pitched vertex to vertex."""
        return [xa] + [x for x in self.xs if xa < x < xb] + [xb]

    def chunk_ok(self, xa, xb):
        return all(self.valid[i] for i in range(len(self.xs)) if xa - 1 <= self.xs[i] <= xb + 1)


# ------------------------------------------------------------------ lamps (street_traffic.py's builder, out_roads heights)
def build_lamp(B, bx, by, zg):
    """One street lamp: pole at (bx, by) on the sidewalk top (zg + REVEAL), head over the road toward +y."""
    pole, lens = M["pole"], M["lens"]
    top = zg + LAMP_TOP
    B.box("lamp_base", bx - 38, bx + 38, by - 38, by + 38, zg + REVEAL - 12.0, zg + REVEAL + 6.0, pole)
    B.add("lamp_pole", POLE_MESH, pole, xform(bx, by, (zg + top) / 2.0, 0.0, 15.0 / 50.0, 15.0 / 50.0,
                                              (top - zg) / 100.0))
    B.cyl("lamp_collar", bx, by, top - 90.0, top - 68.0, 11.5, pole)
    pts = []
    for i in range(5):
        s = i / 4.0
        pts.append((bx, by + LAMP_REACH * s, top - 40.0 + 74.0 * (1.0 - (1.0 - s) ** 2)))
    for p0, p1 in zip(pts[:-1], pts[1:]):
        B.beam("lamp_arm", p0, p1, 8.0, 9.0, pole)
    hx, hy, hz = pts[-1]
    B.add("lamp_housing", CUBE, pole, xform(hx, hy, hz + 6.0, 90.0, 1.50, 0.46, 0.14))
    B.add("lamp_lens", CUBE, lens, xform(hx, hy, hz - 1.5, 90.0, 1.30, 0.34, 0.03), False)


# ------------------------------------------------------------------ build
def run():
    global CY, NORTH_BACK
    load_materials()            # before anything is destroyed: a missing asset stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    if discover_row() is None:
        SKIPPED.append("no stray row found")
        return

    if abs(ROW_Y - PLANNED_CY) <= 2600.0:
        CY = PLANNED_CY
        why = "the row stands by the planned cross street, so the street takes that line"
    else:
        CY = ROW_Y - 1150.0
        why = "the row is not by the planned cross street, so the street is centred 1150 cm south of it"
    NORTH_BACK = max(CY + HC + KERB_W + WALK_W + BACK_W, ROW_Y + 75.0)
    log(f"street: centre y {CY:.0f} (row at y {ROW_Y:.0f}; {why}); north sidewalk back at y {NORTH_BACK:.0f}, "
        f"x {AX0:.0f}..{AX1:.0f}")

    clear = CC.Clearance(own_prefix=P, log=log)
    prof = Profile(clear)
    boxes = existing_street_boxes()
    log(f"existing street pieces near the line (oroadx_/gridx_): {len(boxes)} boxes")

    B = Batch()
    built_ranges = []          # (xa, xb) chunks whose carriageway this run built (lamps only stand on these)
    n_built = n_exist = n_skip = 0
    built_len = 0.0
    x = AX0
    while x < AX1 - 1.0:
        xa, xb = x, min(x + CHUNK, AX1)
        x = xb
        tag = f"chunk x {xa:.0f}..{xb:.0f}"
        if not prof.chunk_ok(xa, xb):
            n_skip += 1
            SKIPPED.append(tag + " (no ground, too steep or too much fill)")
            log(f"skip {tag}: profile broken (no ground, steeper than 10 % or over {MAX_FILL:.0f} cm of fill)")
            continue
        hit = overlaps_existing(boxes, xa, xb, CY - HC - KERB_W - WALK_W - BACK_W, NORTH_BACK)
        if hit:
            n_exist += 1
            log(f"skip {tag}: street already built there ({hit}); left alone")
            continue
        zlo = prof.gmin(xa, xb) - 20.0
        ztop = max(prof.z(xa), prof.z(xb))
        asph_top = ztop
        walk_top = ztop + REVEAL

        # checks first; only pieces that passed their own check are built. Like out_roads.py, the road
        # surfaces themselves are never claimed (a claimed strip would block the next chunk and the lamps
        # standing on the walk); lamps and end walls are claimed below.
        gm = prof.gmin(xa, xb)
        ok_asph = clear.is_clear(xa, xb, CY - HC, CY + HC, zlo, asph_top + 30.0, margin=25.0,
                                 what=tag + " carriageway")
        ok_sk = clear.is_clear(xa, xb, CY - HC - KERB_W, CY - HC, zlo, walk_top + 5.0, margin=0.0,
                               what=tag + " south kerb")
        ok_nk = clear.is_clear(xa, xb, CY + HC, CY + HC + KERB_W, zlo, walk_top + 5.0, margin=0.0,
                               what=tag + " north kerb")
        ok_sw = clear.is_clear(xa, xb, CY - HC - KERB_W - WALK_W - BACK_W, CY - HC - KERB_W, zlo,
                               walk_top + 5.0, margin=0.0, what=tag + " south sidewalk")
        # north sidewalk: segments between the row's trunks and posts (their grates stand in the gaps)
        nsegs = []
        cuts = sorted(set([xa] + [v for (o0, o1) in ROW_OBS for v in (o0, o1) if xa < v < xb] + [xb]))
        for s0, s1 in zip(cuts[:-1], cuts[1:]):
            if s1 - s0 < 50.0:
                continue
            if clear.is_clear(s0, s1, CY + HC + KERB_W, NORTH_BACK, zlo, walk_top + 5.0, margin=0.0,
                              what=f"{tag} north sidewalk {s0:.0f}..{s1:.0f}"):
                nsegs.append((s0, s1))
        blocked = not (ok_asph and ok_sk and ok_nk and ok_sw and len(nsegs) > 0)
        if blocked:
            n_skip += 1
            SKIPPED.append(tag + " (part blocked)")

        def strip(key, mat, sa, sb, ya, yb, up, shadow=True):
            """Pitched pieces vertex to vertex over [sa, sb] (profile z + up on top)."""
            pts = prof.cuts(sa, sb)
            for a, b in zip(pts[:-1], pts[1:]):
                za, zb = prof.z(a), prof.z(b)
                if za is None or zb is None:
                    continue
                pbox(B, key, mat, a, b, ya, yb, za + up, zb + up, 20.0, gm, shadow)

        # carriageway, kerbs, sidewalks and base-course backs (only the pieces that passed)
        if ok_asph:
            strip("asph_cross", M["asphalt"], xa, xb, CY - HC, CY + HC, 0.0)
            built_ranges.append((xa, xb))
        if ok_sk:
            strip("kerb", M["granite"], xa, xb, CY - HC - KERB_W, CY - HC, REVEAL)
        if ok_nk:
            strip("kerb", M["granite"], xa, xb, CY + HC, CY + HC + KERB_W, REVEAL)
        if ok_sw:
            strip("walk_x", M["walk"], xa, xb, CY - HC - KERB_W - WALK_W, CY - HC - KERB_W, REVEAL)
            strip("base_course", M["base"], xa, xb, CY - HC - KERB_W - WALK_W - BACK_W,
                  CY - HC - KERB_W - WALK_W, REVEAL)
        for s0, s1 in nsegs:
            strip("walk_x", M["walk"], s0, s1, CY + HC + KERB_W, NORTH_BACK - BACK_W, REVEAL)
            strip("base_course", M["base"], s0, s1, NORTH_BACK - BACK_W, NORTH_BACK, REVEAL)

        # markings on the carriageway (job 34's layout): double yellow, lane dashes, parking edge lines and bay ticks
        if ok_asph:
            strip("paint_yellow", M["paint_yellow"], xa, xb, CY - 26.0, CY - 14.0, PAINT_UP, False)
            strip("paint_yellow", M["paint_yellow"], xa, xb, CY + 14.0, CY + 26.0, PAINT_UP, False)
            for sg in (-1.0, 1.0):
                strip("paint_white", M["paint_white"], xa, xb, CY + sg * (HC - 47.5), CY + sg * (HC - 32.5),
                      PAINT_UP, False)
                d = AX0
                while d < xb:
                    d0, d1 = max(d, xa), min(d + 300.0, xb)
                    if d1 - d0 > 20.0:
                        strip("paint_white", M["paint_white"], d0, d1, CY + sg * 375.0 - 6.0,
                              CY + sg * 375.0 + 6.0, PAINT_UP, False)
                    d += 900.0
                t = AX0 + 300.0
                while t < xb:
                    t0, t1 = max(t, xa), min(t + 12.0, xb)
                    if t1 - t0 > 5.0:
                        ya, yb = sorted((CY + sg * 758.0, CY + sg * 960.0))
                        strip("paint_white", M["paint_white"], t0, t1, ya, yb, PAINT_UP, False)
                    t += 600.0

        if ok_asph or ok_sw or nsegs:
            n_built += 1
            built_len += xb - xa
            bump("chunks_built")
        if not blocked:
            bump("chunks_clean")

    # granite end walls where a built end meets no existing street (an avenue junction does the closing)
    for end_x, d, label in ((AX0, 1.0, "west"), (AX1, -1.0, "east")):
        z_e = prof.z(end_x + d * 30.0)
        if z_e is None:
            continue
        hit = overlaps_existing(boxes, end_x - d * 600.0 if d > 0 else end_x, end_x if d > 0 else end_x + 600.0,
                                CY - HC, CY + HC, need_x=100.0, need_y=200.0)
        if hit:
            log(f"{label} end: meets existing street ({hit}) at x {end_x:.0f}; no end wall")
            continue
        xa, xb = (end_x, end_x + 30.0) if d > 0 else (end_x - 30.0, end_x)
        gm = prof.gmin(min(xa, xb), max(xa, xb))
        y0, y1 = CY - HC - KERB_W - WALK_W - BACK_W, NORTH_BACK
        if not clear.is_clear(xa, xb, y0, y1, gm - 20.0, z_e + REVEAL + 20.0, margin=0.0, what=f"{label} end wall"):
            continue
        pbox(B, "end_wall", M["base"], xa, xb, y0, y1, z_e + REVEAL + 15.0,
             prof.z(xb if d > 0 else xa) + REVEAL + 15.0, 20.0, gm)
        clear.claim(xa, xb, y0, y1, gm - 20.0, z_e + REVEAL + 20.0)
        bump("end_walls")
        log(f"{label} end: granite end wall across the street at x {end_x:.0f} (no street meets it there)")

    # south lamps every 25 m on the chunks this run built (the north side keeps the row's own posts;
    # a stretch job 34 already built already has its lamps). Heads reach over the road.
    lx = AX0 + 1250.0
    while lx < AX1 - 1000.0:
        if not any(a <= lx < b for a, b in built_ranges):
            log(f"skip lamp x {lx:.0f}: no new carriageway under it (existing street or skipped chunk)")
            SKIPPED.append(f"lamp x {lx:.0f} (no new street there)")
            lx += LAMP_EVERY
            continue
        zg = prof.z(lx)
        if zg is None:
            log(f"skip lamp x {lx:.0f}: profile broken there")
            SKIPPED.append(f"lamp x {lx:.0f}")
            lx += LAMP_EVERY
            continue
        by = CY - HC - LAMP_IN
        box = (lx - 40.0, lx + 40.0, by - 40.0, by + LAMP_REACH + 40.0, zg + REVEAL + 1.0, zg + LAMP_TOP + 60.0)
        if clear.is_clear(*box, margin=10.0, what=f"lamp x {lx:.0f}"):
            clear.claim(*box)
            build_lamp(B, lx, by, zg)
            bump("lamps")
        else:
            SKIPPED.append(f"lamp x {lx:.0f} (blocked)")
        lx += LAMP_EVERY

    B.flush()
    bump("street_m", round(built_len / 100.0, 1))
    log(f"built: {n_built} chunks ({built_len / 100.0:.0f} m of street) along y {CY:.0f}, x {AX0:.0f}..{AX1:.0f}; "
        f"{n_exist} chunks already built by job 34 and left alone; {n_skip} chunks skipped")
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if n_built == 0 and n_exist == 0:
        log("WARNING: nothing built and no existing street found on this line; the row still stands in dirt. "
            "See the skips above (profile, blockers or the row's position).")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
