"""Job 359, r3_seams: patch the seams where ring 3 meets ring 2.

Ryan (Dec 12): "Be careful they don't destroy any of the city that's already built that we like."

SWARM.md job table, row 359, word for word:
"Where ring 3's roads meet ring 2's edge roads: patch gaps, steps and overlaps with kerb, sidewalk, lamp and
planting pieces"

SWARM.md, "Ring 3 life (349-359, Dec 13): add-only", the part that binds this job, word for word:
"359 `r3_seams` works like 187 `r2_seams`: new pieces only, matching `ring3_roads_r.py`/`ring2_roads.py`.
Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family)."
And, for the whole ring 3 life layer: "Stand everything on `clear.ground(x, y)`, and where that finds nothing
or only water, skip the spot and log it (ring 3's landscape is unchecked). Stay off asphalt except parked and
moving cars (357); keep kerbs, crossings and building doors clear. Stay inside your district's blocks from
`outskirts_plan.DISTRICTS_RING3` (357-359 cover all of ring 3). Invented names only, no real brands, no people,
no browns on furniture."

What it builds (label prefix r3sm_, folder City/Ring3/Seams; additions only: at the start it destroys only its
own r3sm_ actors, it moves, hides, rescales or re-materials nothing else, and it makes no new assets):
- Walks the 34 places where a ring 3 street (job 190, r3rdx_) ends on a ring 2 edge road (job 112, r2rdx_):
  18 avenues meeting ring 2's north / south edge roads (9 north, 9 south) and 16 cross streets meeting ring 2's
  west edge road. They are computed from the plans (every contact between a RING3_AVENUES / RING3_CROSS_STREETS
  rect and a RING2_AVENUES / RING2_CROSS_STREETS rect), not guessed. (r2_seams deduped its contacts on the seam
  coordinate alone, which collapses parallel mouths sharing one seam line -- nine north avenues read as one;
  the dedupe key here carries the ring 3 street's own name too, so each mouth is walked once.)
- At each seam it measures both sides with city_clear.Clearance and logs what it finds: ring 2's footway top,
  ring 3's sidewalk top at the mouth, their step, and the nearest existing lamp and tree on each corner. A
  ground sample that finds nothing, or only a big water plane (ring 3's land is unchecked), counts as no
  ground: the spot is skipped and logged.
- Kerb gap: ring3_roads_r starts its kerb 1.8 m (WEDGE) in from the tie, because its ramp climbs back up to ring
  2's continuous footway. So on both sides of every ring 3 mouth the kerb line is missing for 1.8 m and the
  ramp falls away beside the sidewalk edge. The patch lays a granite kerb along that edge (from the mouth line
  to ring 3's kerb), its top following ring 3's sidewalk pitch, so the kerb line runs unbroken from ring 2's
  footway to ring 3's street.
- Step: where ring 2's footway and ring 3's sidewalk are not level (they should be: ring 3 ties to ring 2's
  footway height, but the two were traced separately), a granite threshold band covers the step on the lower
  side and the step is logged. Where they are level (the normal case) it logs the step and builds nothing.
- Lamps and planting: at each seam corner, a lamp and/or a street tree (out_roads' / street_traffic's own
  builders, copied below under this prefix, with their SM_Traf_* meshes and materials, at ring3_roads_r's lamp
  height, reach and tree sizes) only where the nearest existing one is further than a normal spacing; two
  lamps or trees closer than a spacing are logged as an overlap and left alone.
- Everything is checked with Clearance before it is placed and claimed after: nothing is placed on a blocked
  spot; a spot it cannot patch is skipped and logged with the reason.

Rules this script keeps:
- Additions only. Its "Removes" is nothing, it hides nothing, and the only actors it destroys are its own
  r3sm_ ones from an earlier run, so running twice gives the same result.
- Pieces that butt existing footways are checked with margin 0 (they touch by design); lamps and trees with
  margin 10. The kerb sits on ring 3's own ramp and kerb backing, so those two labels are the only ones its
  check lets through, like ring3_roads_r's own checks.
- It stays on the seam: the mouth span of each tie and ring 2's footway a few metres either side. It never
  puts a pole, tree or kerb in a carriageway, on a crossing or inside a district block (a lamp head overhangs
  the gutter, as every street lamp here does).

Works like job 187 (`r2_seams.py` on main), which this script reuses under its own prefix; never edit another
job's script.

Run in the live editor (PC session only, after ring2_roads.py and ring3_roads_r.py have run):
    py "Scripts/r3_seams.py"
Log: r3_seams.txt next to this script.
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
import outskirts_plan as OP  # noqa: E402

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "r3sm_"
FOLDER = "City/Ring3/Seams"
GRID = "/Game/City/Grid"
TRAF = "/Game/City/Traffic"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

# ---- the streets' cross-section (city_grid.py / out_roads.py), relative to the local asphalt top
REVEAL = 15.0               # kerb / sidewalk top above the asphalt
SIDEWALK = CP.SIDEWALK      # 500
KERB_W = 25.0
WEDGE = 180.0              # ring3_roads_r's ramp at a tie: its kerb starts this far in
CHEEK_DEEP = 45.0          # the kerb's body reaches this far down (into the ramp, out of sight)
LAMP_TOP = 850.0
LAMP_REACH = 190.0
LAMP_KEEP = 1500.0          # a corner lamp is added only when no lamp is this close
TREE_KEEP = 700.0           # a corner tree is added only when no tree is this close
LAMP_OVERLAP = 300.0        # two lamps closer than this are an overlap (logged, never moved)
TREE_OVERLAP = 300.0
STEP_MIN = 2.0             # a step smaller than this is flush
STEP_MAX = 100.0           # a step bigger than this is not a sidewalk seam: skip the corner
STEP_WARN = 40.0           # a step bigger than this is a wall, not a ramp: logged as such
SP_PLANE = dict(H=(600, 900), crown=0.36, rz=0.28, fork_abs=250.0, scaf=(4, 5), n=95, bark="bark_dark")
SP_COL = dict(H=(720, 900), crown=0.22, rz=0.34, fork_abs=250.0, scaf=(4, 5), n=80, bark="bark_dark")

L = []
counts = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    counts[key] = counts.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def median(xs):
    xs = sorted(xs)
    n = len(xs)
    if not n:
        return None
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2.0


# ------------------------------------------------------------------ instancing (out_roads.ism_actor)
_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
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
    try:      # flag ISM use on the base material, or Map Check warns it is missing (ring3_roads_r does this)
        for _m in comp.get_materials():
            if _m is not None:
                unreal.MaterialEditingLibrary.set_base_material_usage(
                    _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    except Exception as e:  # noqa: BLE001
        log(f"note: material usage flag not set ({e})")
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    comp.set_mobility(unreal.ComponentMobility.STATIC)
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

    addk = add

    def box(self, key, x0, x1, y0, y1, z0, z1, mat, shadow=True):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05:
            return
        self.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0,
                                      (x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100), shadow)

    def cyl(self, key, x, y, z0, z1, r, mat, mesh=CYL):
        self.add(key, mesh, mat, xform(x, y, (z0 + z1) / 2, 0.0, r / 50, r / 50, (z1 - z0) / 100))

    def flush(self):
        n = 0
        for key, (mesh, mat, ts, shadow) in sorted(self.q.items()):
            ism_actor(key, mesh, [mat], ts, shadow)
            n += len(ts)
            bump("inst_" + key, len(ts))
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


# ------------------------------------------------------------------ assets (made by city_grid.py / street_traffic.py)
def load_assets():
    missing = []

    def need(path):
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        return a

    M = {k: need(f"{GRID}/{n}") for k, n in (("granite", "MI_Grid_Granite"),)}
    M.update({k: need(f"{TRAF}/{n}") for k, n in (
        ("pole", "M_Traf_Pole"), ("lens", "M_Traf_Lens"), ("grate", "M_Traf_Grate"),
        ("bark_dark", "MI_Traf_BarkDark"), ("leaf_s0", "MI_Traf_Leaf_s0"), ("leaf_s1", "MI_Traf_Leaf_s1"),
        ("leaf_s2", "MI_Traf_Leaf_s2"), ("leaf_s3", "MI_Traf_Leaf_s3"))})
    S = {k: need(f"{TRAF}/{n}") for k, n in (
        ("pole", "SM_Traf_Pole"), ("flare", "SM_Traf_Flare"), ("trunk", "SM_Traf_Trunk"),
        ("limb", "SM_Traf_Limb"), ("leafA", "SM_Traf_LeafA"), ("leafB", "SM_Traf_LeafB"))}
    S["rho_trunk"], S["rho_limb"] = 0.80, 0.62
    if missing:
        raise RuntimeError("missing assets (run city_grid.py and street_traffic.py first): " + ", ".join(missing))
    return M, S


# ------------------------------------------------------------------ the seam plan
class Street:
    """One street rect of the plan: axis, centre line, half carriageway (kerb face)."""

    def __init__(self, name, rect):
        x0, x1, y0, y1 = rect
        self.name, self.rect = name, rect
        self.ax = "y" if (y1 - y0) > (x1 - x0) else "x"   # 'y': runs along y (avenue); 'x': along x (cross street)
        self.c = (x0 + x1) / 2.0 if self.ax == "y" else (y0 + y1) / 2.0
        wid = (x1 - x0) if self.ax == "y" else (y1 - y0)
        self.hc = wid / 2.0 - SIDEWALK
        self.a0, self.a1 = (y0, y1) if self.ax == "y" else (x0, x1)

    def U(self):
        return (1.0, 0.0) if self.ax == "x" else (0.0, 1.0)

    def xy(self, s, v):
        return (s, self.c + v) if self.ax == "x" else (self.c + v, s)


RING2 = ([Street(f"r2_ave{i}", r) for i, r in enumerate(OP.RING2_AVENUES)]
         + [Street(f"r2_cross{i}", r) for i, r in enumerate(OP.RING2_CROSS_STREETS)])
RING3 = ([Street(f"r3_ave{i}", r) for i, r in enumerate(OP.RING3_AVENUES)]
         + [Street(f"r3_cross{i}", r) for i, r in enumerate(OP.RING3_CROSS_STREETS)])


def _contact(a, b, tol=1.0):
    x0, x1 = max(a[0], b[0]), min(a[1], b[1])
    y0, y1 = max(a[2], b[2]), min(a[3], b[3])
    if x1 < x0 - tol or y1 < y0 - tol:
        return None
    return (x0, x1, y0, y1)


def find_seams():
    """Every place a ring 3 street meets a ring 2 street: one record per mouth, in the ring 3 street's frame.

    record: st (the ring 3 Street), s (the seam's coordinate along st), sign (the direction from the seam into
    ring 3 along st: +1 toward +s, -1 toward -s), v0/v1 (the mouth span across, relative to st.c), r2 (the
    ring 2 street first contacted at that mouth). One mouth is normally contacted twice (with the ring 2 street
    that runs on along the same line, and with ring 2's edge road it ends on); the dedupe key carries st's name
    as well as the seam line and span, so parallel mouths on one seam line (the nine north avenues at y 85500,
    say) stay nine seams, while the two contacts at one mouth collapse to one."""
    out, seen = [], set()
    for s1 in RING2:
        for s2 in RING3:
            c = _contact(s1.rect, s2.rect)
            if c is None:
                continue
            cx0, cx1, cy0, cy1 = c
            if s2.ax == "y":
                v0, v1, seam = cx0 - s2.c, cx1 - s2.c, cy0
            else:
                v0, v1, seam = cy0 - s2.c, cy1 - s2.c, cx0
            if v1 - v0 < 200.0:
                continue
            key = (s2.name, round(seam), round(v0), round(v1))
            if key in seen:
                continue
            seen.add(key)
            sign = 1.0 if seam <= (s2.a0 + s2.a1) / 2.0 else -1.0
            out.append(dict(st=s2, s=seam, sign=sign, v0=v0, v1=v1, r2=s1.name))
    out.sort(key=lambda d: (d["st"].ax, d["st"].c, d["s"], d["v0"]))
    return out


# ------------------------------------------------------------------ reading what is already in the level
def instances_of(prefix, words):
    """[(label, x, y)] of every instance (or component centre) of an actor whose label starts with prefix and
    holds one of words."""
    out = []
    for a in eas.get_all_level_actors():
        lab = a.get_actor_label()
        low = lab.lower()
        if prefix and not lab.startswith(prefix):
            continue
        if not any(w in low for w in words):
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible():
                continue
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                for i in range(c.get_instance_count()):
                    t = c.get_instance_transform(i, True)
                    out.append((lab, t.translation.x, t.translation.y))
            else:
                o = unreal.SystemLibrary.get_component_bounds(c)[0]
                out.append((lab, o.x, o.y))
    return out


def nearest(pts, x, y):
    best, who = None, None
    for lab, px, py in pts:
        d = math.hypot(px - x, py - y)
        if best is None or d < best:
            best, who = d, lab
    return best, who


def piece_near(pts, st, seam, v_target, a0, a1):
    """True when a listed piece stands within 1.5 m of v_target (across) and a0..a1 (along, into ring 3)."""
    for _lab, px, py in pts:
        v = (px - st.c) if st.ax == "y" else (py - st.c)
        s = py if st.ax == "y" else px
        if abs(v - v_target) <= 150.0 and a0 <= (s - seam["s"]) * seam["sign"] <= a1:
            return True
    return False


# ------------------------------------------------------------------ water (ring3_roads_r's rule: no ground, or only water, counts as no ground)
WATER = []      # (x0, x1, y0, y1, top z) of the big water planes, found once at run time


def find_water():
    """The level's big water planes (the bay's, kilometres across), so a ground sample that lands on one counts
    as water, not land: nobody has checked that the landscape reaches ring 3 (ring3_roads_r.find_water)."""
    out = []
    for a in eas.get_all_level_actors():
        if "water" not in a.get_actor_label().lower():
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible():
                continue
            o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
            if e.x > 5000.0 and e.y > 5000.0:          # the bay's planes, not a fountain basin
                out.append((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z + e.z))
    return out


def water_at(x, y, z):
    return any(w[0] <= x <= w[1] and w[2] <= y <= w[3] and abs(z - w[4]) < 50.0 for w in WATER)


def ground_at(clear, x, y):
    """clear.ground(x, y), or None where that finds nothing or only water."""
    g = clear.ground(x, y)
    if g is None or water_at(x, y, g):
        return None
    return g


# ------------------------------------------------------------------ measuring the seam
def measure(clear, st, s, v):
    x, y = st.xy(s, v)
    return ground_at(clear, x, y)


def footway_top(clear, seam):
    """Ring 2's footway top at the mouth (median of samples across it), and its spread."""
    st, sign = seam["st"], seam["sign"]
    s = seam["s"] - sign * 15.0          # 15 cm into ring 2's base course, clear of lamps and trees
    hs = [measure(clear, st, s, v) for v in (-800.0, -400.0, 0.0, 400.0, 800.0)]
    hs = [h for h in hs if h is not None]
    if not hs:
        return None, 0.0
    return median(hs), max(hs) - min(hs)


def walk_top(clear, seam, sg):
    """Ring 3's sidewalk top at the mouth: (height at the seam line, pitch along the street)."""
    st, sign = seam["st"], seam["sign"]
    hs = []
    for along in (30.0, 330.0):
        s = seam["s"] + sign * along
        vals = [measure(clear, st, s, v) for v in (sg * 1120.0, sg * 1250.0, sg * 1400.0)]
        vals = [h for h in vals if h is not None]
        if not vals:
            return None, 0.0
        hs.append((along, median(vals)))
    (a0, h0), (a1, h1) = hs
    slope = max(-0.12, min(0.12, (h1 - h0) / (a1 - a0)))
    return h0 - slope * a0, slope


# ------------------------------------------------------------------ pitched pieces
def pitched_box(B, key, mat, p0, p1, width, thick, shadow=True):
    """A cube whose top face runs from p0 to p1 (3D, the top's centre line) and is `width` across (horizontal,
    perpendicular to p0->p1), `thick` deep under it. The top is exact at both ends."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    horiz = math.hypot(dx, dy)
    if horiz < 1e-3 or thick < 0.05:
        return
    hx, hy = dx / horiz, dy / horiz
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, horiz))
    th = math.radians(pitch)
    ln = math.sqrt(horiz * horiz + dz * dz)
    cx = (p0[0] + p1[0]) / 2.0 + (thick / 2.0) * math.sin(th) * hx
    cy = (p0[1] + p1[1]) / 2.0 + (thick / 2.0) * math.sin(th) * hy
    cz = (p0[2] + p1[2]) / 2.0 - (thick / 2.0) * math.cos(th)
    B.add(key, CUBE, mat, xform(cx, cy, cz, yaw, ln / 100.0, width / 100.0, thick / 100.0, pitch=pitch), shadow)


# ------------------------------------------------------------------ the patches
CHEEK_OK = ("r3rdx_asph_ramp", "r3rdx_kerb_back")   # what the kerb is meant to sit on (ring3_roads_r's labels)


def seam_blocked(clear, box, allowed):
    """blocked_by (margin 0), except boxes whose label starts with `allowed`: the ramp and backing this kerb
    continues. Anything else (a lamp, a tree, a building) still blocks. Like ring3_roads_r's own checks."""
    why = clear.blocked_by(*box, margin=0.0)
    if why is None or not str(why).startswith(allowed):
        return why
    for i in clear._hits(box, 0.0):
        b, who = clear.boxes[i]
        if b is None or str(who).startswith(allowed):
            continue
        return who
    return None


def kerb_cheek(B, M, clear, st, sg, sa, sb, top):
    """The missing kerb on one side of a mouth: a granite body along sa..sb at the kerb line, `top(s)` its top.
    Returns True when built."""
    if abs(sb - sa) < 0.5:
        return False
    va = sg * st.hc
    vb = sg * (st.hc + KERB_W)
    vc = (va + vb) / 2.0
    p0 = st.xy(sa, vc) + (top(sa),)
    p1 = st.xy(sb, vc) + (top(sb),)
    # the checked/claimed box is the kerb's full footprint (both ends, both faces), not just its centre line:
    # a centre-line box has no width across a straight street and would miss anything at the kerb's edges
    pts = [st.xy(s, v) for s in (sa, sb) for v in (va, vb)]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    z0 = min(top(sa), top(sb)) - CHEEK_DEEP
    z1 = max(top(sa), top(sb))
    why = seam_blocked(clear, (x0, x1, y0, y1, z0, z1), CHEEK_OK)
    if why:
        log(f"  kerb {sg:+.0f}: skip: blocked by {why}")
        return False
    clear.claim(x0, x1, y0, y1, z0, z1)
    pitched_box(B, "cheek", M["granite"], p0, p1, KERB_W, z1 - z0)
    bump("kerb_m", abs(sb - sa) / 100.0)
    return True


def threshold_band(B, M, clear, seam, sg, h1, h2):
    """A granite band over the step between the two sidewalks, on the lower side, its top just over the higher
    surface. Skips when a lamp, tree or building is in it."""
    st, sign = seam["st"], seam["sign"]
    off = (-sign if h1 < h2 else sign) * 40.0     # 40 cm onto the lower side
    sa, sb = sorted((seam["s"], seam["s"] + off))
    p0, p1 = st.xy(sa, sg * (st.hc + KERB_W)), st.xy(sb, sg * (st.hc + 470.0))
    x0, x1 = sorted((p0[0], p1[0]))
    y0, y1 = sorted((p0[1], p1[1]))
    z0, z1 = min(h1, h2) + 0.1, max(h1, h2) + 0.6   # top 0.6 cm over the higher surface, so the two never share a height
    if not clear.is_clear(x0, x1, y0, y1, z0, z1, margin=0.0, what=f"threshold {sg:+.0f}"):
        return False
    clear.claim(x0, x1, y0, y1, z0, z1)
    B.box("threshold", x0, x1, y0, y1, z0, z1, M["granite"])
    return True


# ------------------------------------------------------------------ lamps and trees (out_roads.py's builders)
def _add(p, v, k=1.0):
    return (p[0] + v[0] * k, p[1] + v[1] * k, p[2] + v[2] * k)


def _lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t)


def chain(bt, key, mesh, pts, r0, rho, mat):
    r = r0
    for i in range(len(pts) - 1):
        p0, p1 = pts[i], pts[i + 1]
        chain_seg(bt, key, mesh, p0, _lerp(p0, p1, 1.03), r, mat)
        r *= rho


def chain_seg(bt, key, mesh, p0, p1, r, mat):
    """One z-up, 100 cm tall mesh stretched from p0 (bottom) to p1 (top) (out_roads.Batch.seg)."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1e-6:
        return
    pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
    yaw = math.degrees(math.atan2(dy, dx))
    bt.add(key, mesh, mat, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2,
                                 yaw, r / 50, r / 50, ln / 100, pitch=pitch))


def build_lamp(bt, bx, by, dx, dy, zg, mats, meshes):
    """out_roads.build_lamp: a tapered pole, curved arm, flat LED head with a glowing underside; zg = asphalt top."""
    pole, lens = mats["pole"], mats["lens"]
    top = zg + LAMP_TOP
    yaw = math.degrees(math.atan2(dy, dx))
    bt.box("lamp_base", bx - 38, bx + 38, by - 38, by + 38, zg + REVEAL - 12.0, zg + REVEAL + 6.0, pole)
    bt.add("lamp_pole", meshes["pole"], pole, xform(bx, by, (zg + top) / 2.0, 0.0, 15.0 / 50.0, 15.0 / 50.0,
                                                    (top - zg) / 100.0))
    bt.cyl("lamp_collar", bx, by, top - 90.0, top - 68.0, 11.5, pole)
    pts = []
    for i in range(5):
        t = i / 4.0
        pts.append((bx + dx * LAMP_REACH * t, by + dy * LAMP_REACH * t, top - 40.0 + 74.0 * (1.0 - (1.0 - t) ** 2)))
    for p0, p1 in zip(pts[:-1], pts[1:]):
        beam_seg(bt, "lamp_arm", p0, p1, 8.0, 9.0, pole)
    hx, hy, hz = pts[-1]
    bt.add("lamp_housing", CUBE, pole, xform(hx, hy, hz + 6.0, yaw, 1.50, 0.46, 0.14))
    # cooling fins on the housing top, as ring3_roads_r's designed head has them (120 x 3.5 x 4.5 cm, at +-14/0
    # across): seated 0.05 cm into the housing top (centre hz+6+9.2, half-height 2.25), so they never share a
    # height with it and never float
    for off in (-14.0, 0.0, 14.0):
        bt.add("lamp_fin", CUBE, pole, xform(hx - dy * off, hy + dx * off, hz + 15.2, yaw, 1.20, 0.035, 0.045))
    bt.add("lamp_lens", CUBE, lens, xform(hx, hy, hz - 1.5, yaw, 1.30, 0.34, 0.03), False)


def beam_seg(bt, key, p0, p1, w, h, mat):
    """out_roads.Batch.beam: a cube beam from p0 to p1, w wide and h tall, lengthened by w so the joints of the
    curved lamp arm overlap closed instead of opening a wedge gap on the outside of each bend."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    d = math.hypot(dx, dy)
    ln = math.sqrt(d * d + dz * dz)
    yaw = math.degrees(math.atan2(dy, dx)) if d > 0.01 else 0.0
    pitch = math.degrees(math.atan2(dz, d)) if d > 0.01 else 90.0
    bt.add(key, CUBE, mat, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2, yaw,
                                (ln + w) / 100, w / 100, h / 100, pitch=pitch))


def build_tree_core(bt, mats, meshes, x, y, g, rng, sp, H, lk):
    """out_roads.build_tree_core (street_traffic.py), unchanged: root flare, forked leaning trunk, scaffold limbs,
    sub-limbs and twigs, leaf clusters on the twigs and through the crown."""
    R = H * sp["crown"] * rng.uniform(0.92, 1.08)
    Rz = H * sp["rz"]
    zc = g + H - Rz
    az = rng.uniform(0.0, 2.0 * math.pi)
    fork_h = sp["fork_abs"] * rng.uniform(0.92, 1.15)
    lean = fork_h * math.tan(math.radians(rng.uniform(0.8, 3.2)))
    F = (x + math.cos(az) * lean, y + math.sin(az) * lean, g + fork_h)
    cx, cy = F[0], F[1]
    rb = H * 0.0215 * rng.uniform(0.86, 1.14)
    bark = mats[sp["bark"]]
    kb = sp["bark"]
    chain_seg(bt, "tree_flare_" + kb, meshes["flare"], (x, y, g - 10.0), (x, y, g + 60.0), rb * 0.98, bark)
    mid = (x + (F[0] - x) * 0.5 + rng.uniform(-1, 1) * H * 0.008,
           y + (F[1] - y) * 0.5 + rng.uniform(-1, 1) * H * 0.008, g + fork_h * 0.5)
    chain(bt, "tree_trunk_" + kb, meshes["trunk"], [(x, y, g + 55.0), mid, F], rb, meshes["rho_trunk"], bark)
    r_fork = rb * meshes["rho_trunk"] ** 2
    clusters = []

    def clamp_in(p):
        q = ((p[0] - cx) / R, (p[1] - cy) / R, (p[2] - zc) / Rz)
        d = math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2])
        if d <= 0.95:
            return p
        f = 0.95 / d
        return (cx + q[0] * f * R, cy + q[1] * f * R, zc + q[2] * f * Rz)

    ns = rng.randint(*sp["scaf"])
    a0 = rng.uniform(0.0, 2.0 * math.pi)
    for i in range(ns):
        a = a0 + 2.0 * math.pi * i / ns + rng.uniform(-0.4, 0.4)
        h = rng.uniform(0.55, 0.9)
        tz = zc + Rz * rng.uniform(0.0, 0.85) * math.sqrt(max(0.05, 1.0 - h * h))
        tip = (cx + math.cos(a) * R * h, cy + math.sin(a) * R * h, tz)
        ln = math.sqrt((tip[0] - F[0]) ** 2 + (tip[1] - F[1]) ** 2 + (tip[2] - F[2]) ** 2)
        p1 = _add(_lerp(F, tip, 0.38), (rng.uniform(-1, 1) * ln * 0.07, rng.uniform(-1, 1) * ln * 0.07, ln * 0.06))
        p2 = _add(_lerp(F, tip, 0.72), (rng.uniform(-1, 1) * ln * 0.06, rng.uniform(-1, 1) * ln * 0.06, ln * 0.02))
        pts = [F, p1, p2, tip]
        rs = max(r_fork * rng.uniform(0.62, 0.78), 3.0)
        chain(bt, "tree_limb_" + kb, meshes["limb"], pts, rs, meshes["rho_limb"], bark)
        clusters.append((tip[0], tip[1], tip[2] + 10.0, rng.uniform(1.0, 1.3)))
        for _s in range(rng.randint(2, 4)):
            t = rng.uniform(0.45, 0.85)
            seg_i = min(2, int(t * 3.0))
            st = _lerp(pts[seg_i], pts[seg_i + 1], t * 3.0 - seg_i)
            out = (st[0] - cx, st[1] - cy, 0.0)
            ol = math.hypot(out[0], out[1]) or 1.0
            rd = (rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.7)
            rl = math.sqrt(rd[0] ** 2 + rd[1] ** 2 + rd[2] ** 2) or 1.0
            ln2 = rng.uniform(0.22, 0.4) * R
            d = (out[0] / ol * 0.6 + rd[0] / rl * 0.8, out[1] / ol * 0.6 + rd[1] / rl * 0.8, rd[2] / rl * 0.8 + 0.1)
            dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) or 1.0
            end = clamp_in(_add(st, d, ln2 / dl))
            m1 = _add(_lerp(st, end, 0.5), (rng.uniform(-1, 1) * ln2 * 0.1, rng.uniform(-1, 1) * ln2 * 0.1, ln2 * 0.05))
            rr = max(rs * (meshes["rho_limb"] ** (seg_i + 1)) * 0.6, 2.4)
            chain(bt, "tree_limb_" + kb, meshes["limb"], [st, m1, end], rr, meshes["rho_limb"], bark)
            for _k in range(rng.randint(1, 2)):
                tl = rng.uniform(45.0, 90.0)
                td = (rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.5)
                tdl = math.sqrt(td[0] ** 2 + td[1] ** 2 + td[2] ** 2) or 1.0
                te = clamp_in(_add(end, td, tl / tdl))
                chain(bt, "tree_limb_" + kb, meshes["limb"], [end, te], max(rr * 0.5, 1.8), meshes["rho_limb"], bark)
                clusters.append((te[0], te[1], te[2] + 8.0, rng.uniform(0.85, 1.2)))
    guard = 0
    while len(clusters) < sp["n"] and guard < 4000:
        guard += 1
        d = (rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))
        dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
        if dl < 1e-3:
            continue
        rf = rng.uniform(0.62, 1.0) ** 0.35
        p = (cx + d[0] / dl * R * rf, cy + d[1] / dl * R * rf, zc + d[2] / dl * Rz * rf)
        if p[2] < zc - Rz * 0.55 and rng.random() < 0.8:
            continue
        clusters.append((p[0], p[1], p[2], rng.uniform(1.0, 1.5)))
    sz = math.sqrt(H / 900.0)
    for (px, py, pz, sc) in clusters:
        sc = sc * sz
        mesh = meshes["leafA"] if rng.random() < 0.5 else meshes["leafB"]
        tag = "A" if mesh is meshes["leafA"] else "B"
        bt.addk("tree_leaf_%s_%s" % (lk, tag), mesh, mats["leaf_" + lk],
                xform(px, py, pz, rng.uniform(0.0, 360.0), sc, sc * rng.uniform(0.9, 1.1),
                      sc * rng.uniform(0.62, 0.86), pitch=rng.uniform(-22.0, 22.0), roll=rng.uniform(-22.0, 22.0)))
    return len(clusters), rb, fork_h


def place_lamp(B, M, S_, clear, x, y, dx, dy, tag):
    g = ground_at(clear, x, y)
    if g is None:
        log(f"  lamp {tag}: no ground at ({x:.0f}, {y:.0f})")
        return
    zg = g - REVEAL
    # the checked/claimed box covers the pole and the whole head: the housing is 150 cm long centred LAMP_REACH
    # from the pole, so its box runs 80 cm either way from that centre along (dx, dy) (40 cm across), tip included
    hx, hy = x + dx * LAMP_REACH, y + dy * LAMP_REACH
    pts = [(x - 40, y - 40), (x + 40, y + 40)]
    for hl in (-80.0, 80.0):
        for hw in (-40.0, 40.0):
            pts.append((hx + dx * hl - dy * hw, hy + dy * hl + dx * hw))
    box = (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts),
           g + 1.0, zg + LAMP_TOP + 60.0)
    why = clear.blocked_by(*box, margin=10.0)
    if why:
        log(f"  lamp {tag}: skip at ({x:.0f}, {y:.0f}): blocked by {why}")
        return
    clear.claim(*box)
    build_lamp(B, x, y, dx, dy, zg, M, S_)
    bump("lamps")
    log(f"  lamp {tag}: placed at ({x:.0f}, {y:.0f}) on z {g:.0f}")


def place_tree(B, M, S_, clear, x, y, seed, tag, along=None):
    rng = random.Random(seed)
    sp = SP_COL if rng.random() < 0.28 else SP_PLANE
    H = rng.uniform(*sp["H"])
    lk = rng.choice(("s0", "s1", "s2", "s3"))
    g = ground_at(clear, x, y)
    if g is None:
        log(f"  tree {tag}: no ground at ({x:.0f}, {y:.0f})")
        return
    R = H * sp["crown"] * 1.12
    trunk = (x - 60, x + 60, y - 60, y + 60, g + 1.0, g + sp["fork_abs"])
    crown = (x - R, x + R, y - R, y + R, g + sp["fork_abs"], g + H + 20.0)
    why = clear.blocked_by(*trunk, margin=10.0) or clear.blocked_by(*crown, margin=10.0)
    if why:
        log(f"  tree {tag}: skip at ({x:.0f}, {y:.0f}): blocked by {why}")
        return
    clear.claim(*trunk)
    clear.claim(*crown)
    build_tree_core(B, M, S_, x, y, g, rng, sp, H, lk)
    # the grate plate, 1.5 cm proud of the pavers: pitched along the sidewalk (`along` is the street's unit
    # direction there) so its edges sit on the walk on a grade instead of floating downhill / burying uphill
    ga = gb = None
    if along is not None:
        ga = ground_at(clear, x - along[0] * 60.0, y - along[1] * 60.0)
        gb = ground_at(clear, x + along[0] * 60.0, y + along[1] * 60.0)
    if ga is not None and gb is not None:
        pitched_box(B, "tree_grate", M["grate"],
                    (x - along[0] * 60.0, y - along[1] * 60.0, ga + 1.5),
                    (x + along[0] * 60.0, y + along[1] * 60.0, gb + 1.5), 120.0, 4.0)
    else:
        B.box("tree_grate", x - 60.0, x + 60.0, y - 60.0, y + 60.0, g - 2.5, g + 1.5, M["grate"])
    bump("trees")
    log(f"  tree {tag}: placed at ({x:.0f}, {y:.0f}) on z {g:.0f}, h {H:.0f}")


def dress_corner(B, M, S_, clear, seam, sg, h1, lamps, trees, idx):
    """A lamp and/or a tree on a bare seam corner, only when nothing normal-spaced is near; overlaps logged."""
    st = seam["st"]
    lx, ly = st.xy(seam["s"] - seam["sign"] * 435.0, sg * (st.hc + 65.0))     # ring 2's lamp line
    tx, ty = st.xy(seam["s"] + seam["sign"] * 250.0, sg * (st.hc + 150.0))    # ring 3's tree line, its bare first 10 m
    dl, wl = nearest(lamps, lx, ly)
    dt, wt = nearest(trees, tx, ty)
    if dl is not None and dl < LAMP_OVERLAP:
        log(f"  overlap: lamps {dl:.0f} cm apart near ({lx:.0f}, {ly:.0f}): {wl} beside the seam (left alone)")
    elif dl is None or dl > LAMP_KEEP:
        gl = ground_at(clear, lx, ly)
        if gl is not None and abs(gl - h1) <= 30.0:
            place_lamp(B, M, S_, clear, lx, ly, -seam["sign"] * st.U()[0], -seam["sign"] * st.U()[1],
                       f"{idx}{sg:+.0f}")
        else:
            log(f"  lamp {idx}{sg:+.0f}: no level ring 2 footway at the lamp spot "
                f"(ground {gl if gl is None else round(gl)}, ring 2 footway {h1:.0f}), skipped")
    else:
        log(f"  lamp {idx}{sg:+.0f}: nearest lamp {dl:.0f} cm ({wl}), no gap")
    if dt is not None and dt < TREE_OVERLAP:
        log(f"  overlap: trees {dt:.0f} cm apart near ({tx:.0f}, {ty:.0f}): {wt} beside the seam (left alone)")
    elif dt is None or dt > TREE_KEEP:
        gt = ground_at(clear, tx, ty)
        if gt is not None and abs(gt - h1) <= 30.0:
            place_tree(B, M, S_, clear, tx, ty, OP.seed(f"seam:{idx}:{sg:+.0f}"), f"{idx}{sg:+.0f}",
                       along=(seam["sign"] * st.U()[0], seam["sign"] * st.U()[1]))
        else:
            log(f"  tree {idx}{sg:+.0f}: no level sidewalk at the tree spot "
                f"(ground {gt if gt is None else round(gt)}, ring 2 footway {h1:.0f}), skipped")
    else:
        log(f"  tree {idx}{sg:+.0f}: nearest tree {dt:.0f} cm ({wt}), no gap")


# ------------------------------------------------------------------ run
def district_at(x, y):
    """Which district's blocks hold x, y (outskirts_plan.DISTRICTS, rings 1-3), or None."""
    for name, d in OP.DISTRICTS.items():
        for c in d["cols"]:
            for r in d["rows"]:
                b = OP.block(f"{c}-{r}")
                if b[0] <= x <= b[1] and b[2] <= y <= b[3]:
                    return name
    return None


def run():
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P} actors")
    M, S_ = load_assets()
    WATER[:] = find_water()
    log(f"water planes found: {len(WATER)} (a ground sample on one counts as no ground)")
    clear = CC.Clearance(P, log=log, allow_water=False, clear_vegetation=False)
    seams = find_seams()
    log(f"seams between ring 2 and ring 3: {len(seams)}")
    log("note: ring 2's kerb stands full height across each mouth (a continuous footway entry); this job is "
        "additions only, so it is logged, not dropped")
    r3_pts = instances_of("r3rdx_", ("asph", "walk", "kerb"))
    lamps = instances_of("", ("lamp_pole",))
    trees = instances_of("", ("tree_trunk", "palm_trunk"))
    log(f"existing pieces read: {len(r3_pts)} ring 3 road instances, {len(lamps)} lamp poles, {len(trees)} tree trunks")
    B = Batch()
    for idx, seam in enumerate(seams):
        st = seam["st"]
        x, y = st.xy(seam["s"], 0.0)
        ux, uy = st.U()
        # +sign*U runs from the seam into ring 3, -sign*U into ring 2 (north avenues: +y/-y; south avenues
        # and west cross streets are reversed, so the sign has to be in here)
        ix_, iy_ = -seam["sign"] * ux, -seam["sign"] * uy
        log(f"seam {idx + 1:02d} {st.name} at ({x:.0f}, {y:.0f}) (ring 2 {seam['r2']}); districts either side: "
            f"ring 2 {district_at(x + ix_ * 3500.0, y + iy_ * 3500.0) or '-'}, "
            f"ring 3 {district_at(x - ix_ * 3500.0, y - iy_ * 3500.0) or '-'}")
        built = False
        for px, py in r3_pts:
            v = (px - st.c) if st.ax == "y" else (py - st.c)
            s = py if st.ax == "y" else px
            if seam["v0"] - 100.0 <= v <= seam["v1"] + 100.0 and -500.0 <= (s - seam["s"]) * seam["sign"] <= 10000.0:
                built = True
                break
        if not built:
            log("  ring 3 street not built at the mouth (stopped end?), skipped")
            continue
        h1, spread1 = footway_top(clear, seam)
        if h1 is None:
            log("  no ring 2 footway (or only water) at the mouth, skipped")
            continue
        if spread1 > 10.0:
            log(f"  ring 2 footway heights spread {spread1:.0f} cm across the mouth (junction should be level)")
        for sg in (-1, 1):
            h2, slope = walk_top(clear, seam, sg)
            if h2 is None:
                log(f"  corner {sg:+.0f}: no ring 3 sidewalk height (no ground, or only water), skipped")
                continue
            step = h2 - h1
            log(f"  corner {sg:+.0f}: ring 2 footway {h1:.0f}, ring 3 sidewalk {h2:.0f} at the mouth "
                f"(pitch {slope * 100:+.1f}%), step {step:+.0f} cm")
            if abs(step) > STEP_MAX:
                log(f"  corner {sg:+.0f}: step over {STEP_MAX:.0f} cm is not a sidewalk seam, skipped")
                continue

            def top(s, h2=h2, slope=slope, sign=seam["sign"], s0=seam["s"]):
                return h2 + slope * ((s - s0) * sign)

            if piece_near(r3_pts, st, seam, sg * st.hc, 100.0, 3000.0):
                if kerb_cheek(B, M, clear, st, sg, seam["s"], seam["s"] + seam["sign"] * WEDGE, top):
                    bump("kerbs")
            else:
                log(f"  kerb {sg:+.0f}: ring 3's kerb is not there past the ramp, skipped")
            if abs(step) > STEP_MIN:
                if threshold_band(B, M, clear, seam, sg, h1, h2):
                    bump("thresholds")
                    if abs(step) > STEP_WARN:
                        log(f"  corner {sg:+.0f}: step {step:+.0f} cm is a wall, not a ramp: threshold band only")
                else:
                    log(f"  corner {sg:+.0f}: threshold band blocked")
            dress_corner(B, M, S_, clear, seam, sg, h1, lamps, trees, idx + 1)
    B.flush()
    log("counts: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items()) if not k.startswith("inst_")))


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
