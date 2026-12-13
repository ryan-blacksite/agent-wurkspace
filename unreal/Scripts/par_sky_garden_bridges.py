"""Job 911, par_sky_garden_bridges: sky garden bridges linking the twin towers.

SWARM.md job 911, word for word:
"Sky garden bridges linking the twin towers: a planted bridge with a lounge and bar, walkable from both towers"

SWARM.md governing text (Dec 13 paradise-wave rules, e.g. "Passes on 550-592 and paradise layer 3"):
new add-only hangouts: your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)` where a piece stands on the ground (these bridges hang between towers, so the corridor
is checked clear in the air instead), skip and log where nothing qualifies, invented names, no people, no
real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces. Every
RULES.md pass holds. No final pass. City build-out rules (Dec 11, jobs 24-33) hold too: additions only,
destroy only your own prefix, Clearance before every piece, stay in your job's places, scripts only.

What it builds and where (label prefix psgbx_, folder City/Paradise/SkyGardenBridges):
- Up to two open-air planted sky garden bridges between pairs of downtown towers (city_plan grid blocks,
  towx_/hqk_/bldk_/entx_ actors), picked from the best qualifying pairs city-wide.
- A pair qualifies when the two towers' facing facades at bridge height are 25-60 m apart (strict pass)
  and both towers are taller than 110 m. Bridge deck at 50-75% of the shorter tower's height. If fewer
  than two strict pairs exist, a logged fallback pass accepts pairs whose plan gap at the street is
  25-60 m even when the towers set back with height (span at bridge height up to 90 m), the same
  fallback jobs 327/642/751 use.
- Each bridge, distinct from job 642's enclosed lounge tubes and job 751's glass-bottom footbridges: an
  open garden deck (8.4 m wide) with a central stone walk, deep planted beds on both sides (limestone
  retaining walls, black soil, real shrubs and small multi-stem trees), glass balustrades with steel
  handrails, a steel pergola trellis overhead with slats, vine cover and hanging baskets, and a widened
  planted lounge terrace at mid-span with a marble-top bar, fluted lit front, back bar with mirror, lit
  shelves, bottles, stools and globe pendants on one side, real sofa and armchair lounge groups with
  coffee and side tables on a rug on the other, limestone planters with shrubs, warm shadowless point
  lights and an invented garden name. Trellis arches with vines mark both ends; a steel threshold plate
  at each end meets the tower wall with no gap and no poke-through, so the bridge is walkable from both
  towers.
- Towers are found at run time from actors already in the level, grouped by city_plan block, facades
  from the parts present at bridge height refined by line traces for towx_ towers (the proven job
  327/642/751 method). No tower is built, moved, re-materialled or edited here.
- Clear of earlier work: every bridge corridor is checked with city_clear.Clearance before anything is
  placed and claimed after; a corridor that overlaps an existing wsbx_ (job 327), pskx_ (job 369),
  pgsbx_ (job 642) or pgbbx_ (job 751) bridge or pool box is skipped and logged, and no tower block is
  used twice by this job.

Safety: additions only. The only actors destroyed are this job's own psgbx_* actors at the start
(idempotent re-run). Materials and project meshes are load-checked BEFORE that destroy, so a missing
asset stops the run with the old bridges still standing. Nothing existing is moved, hidden,
re-materialled or deleted; Ryan's tower is never a candidate (it is not a city_plan block and
Clearance protects its plaza anyway).

Units are centimetres, z up. Run in the live editor (PC session only):
    py "Scripts/par_sky_garden_bridges.py"
Log: par_sky_garden_bridges.txt next to this script.
Model: Muse Spark 1.3
"""
import hashlib
import math
import os
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary

P = "psgbx_"
FOLDER = "City/Paradise/SkyGardenBridges"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# Real project meshes on main (every path verified under unreal/Content on this branch).
MESH_RUG = "/Game/Floors89/V2/SM_F89V2_rug_round"
MESH_GLOBE = "/Game/Floors89/V2/SM_F89V2_globe_pendant"
MESH_SOFA = "/Game/FurnitureHQ/kt_furn_sofa_lounge/kt_furn_sofa_lounge/StaticMeshes/kt_furn_sofa_lounge"
MESH_ARMCHAIR = "/Game/FurnitureHQ/kt_furn_armchair_lounge/StaticMeshes/kt_furn_armchair_lounge"
MESH_STOOL = "/Game/FurnitureHQ/bsl_floor9/SM_f9_stool_back"
MESH_SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
PROJECT_MESHES = (MESH_RUG, MESH_GLOBE, MESH_SOFA, MESH_ARMCHAIR, MESH_STOOL, MESH_SHRUB)

G = CP.G

# ------------------------------------------------------------------ the garden deck section (cm, local to the deck)
HW = 420.0               # half width of the garden deck (8.4 m across outside)
WALK_HW = 176.0          # half width of the central stone walk (3.5 m across)
BED_IN = 176.0           # planting beds run |ly| BED_IN..BED_OUT on both sides
BED_OUT = 372.0
BED_H = 56.0             # retaining wall height (soil sits just under the cap)
RAIL_TOP = 120.0         # glass balustrade handrail height (above the deck)
PERGOLA_H = 300.0        # pergola cross-beam height (above the deck)
ROOF_TOP = 400.0         # top of vines/canopy (above the deck, for clearance)
TRUSS_H = 170.0          # steel girder depth under the deck
BAY = 300.0              # pergola post / mullion spacing along the bridge
POD_HALF = 660.0         # half width of the widened mid lounge terrace
POD_LEN = 1500.0         # lounge terrace length along the bridge
BAR_LEN = 520.0          # bar counter length

# ------------------------------------------------------------------ pair search
MAX_BRIDGES = 2
MIN_BRIDGES_WIDE = 2     # below this many strict pairs, the logged wide fallback runs
MIN_BASE_GAP = 800.0     # plan gap between the towers' bounds must leave a corridor to check
MAX_BASE_GAP = 12000.0
MIN_LAT = 2000.0         # lateral overlap of the two towers at the bridge line
MIN_GAP = 2400.0         # facing walls at bridge height: 24 m ...
MAX_GAP = 6000.0         # ... to 60 m (strict)
MAX_SPAN = 9000.0        # widest span accepted by the wide fallback
MIN_TOWER_H = 11000.0    # both towers taller than 110 m
EMBED = 20.0             # bridge ends run this far into each tower wall, so no gap can open

DT_PREFIXES = ("towx_", "hqk_", "bldk_", "entx_")
# Earlier bridges/pools this job must stay clear of (jobs 327, 369, 642, 751).
EARLIER_BRIDGE_PREFIXES = ("wsbx_", "pskx_", "pgsbx_", "pgbbx_")

NAMES = ("THE HANGING GARDEN", "SKYFERN LOUNGE")

# Existing project materials only (all verified under unreal/Content on this branch); no new materials.
MAT_PATHS = {
    "glass": "/Game/City/Storefronts/MI/MI_SF_Glass",
    "glass_dark": "/Game/City/Enterable/M_Enterable_LobbyGlass",
    "skylight": "/Game/City/Rooftops/M_Roof_Glass",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "dark": "/Game/City/Storefronts/M_SF_BlackMetal",
    "black": "/Game/Materials/Eli/M_Eli_MatteBlack",
    "stone": "/Game/City/StreetLife/M_Lifex_PaverField",
    "stone_light": "/Game/City/RealBuildings/M_RBT_Limestone",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
    "glow": "/Game/City/Signage/M_SGN_GlowWarm",
    "glow_white": "/Game/City/Signage/M_SGN_GlowWhite",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "strip": "/Game/Materials/Exterior/M_Ext_WarmStrip",
    "leaf": "/Game/City/Plazas/M_PLZ_LeafA",
    "leaf2": "/Game/City/Plazas/M_PLZ_LeafB",
    "soil": "/Game/City/Plazas/M_PLZ_Black",
    "fabric": "/Game/City/Furniture/M_Furn_White",
    "leather": "/Game/City/Furniture/M_Furn_Black",
    "green": "/Game/Art/Gallery/Materials/MI_Linen_teal",
    "quartz": "/Game/City/Plazas/M_PLZ_White",
    "marble": "/Game/Materials/Exterior/M_Ext_BlackMarble",
}

L = []
COUNT = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def hash01(text):
    """Stable 0..1 hash, so every run makes the same choices for the same pair."""
    return int(hashlib.md5(text.encode("utf-8")).hexdigest()[:8], 16) / 0xFFFFFFFF


# ------------------------------------------------------------------ instancing (the proven job 327/642/751 pattern)
_sds = [None]


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_editor_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m in enumerate(mat if isinstance(mat, (list, tuple)) else ([mat] if mat is not None else [])):
        if m is not None:
            comp.set_material(i, m)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for m_ in comp.get_materials():
        if m_ is not None:
            mel.set_base_material_usage(m_.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


_BB = {}


def mesh_bounds(sm):
    """The static mesh's local bounding box (cached); a path is loaded once and must exist."""
    if isinstance(sm, str):
        bb = _BB.get(sm)
        if bb is None:
            a = unreal.load_asset(sm)
            if a is None:
                raise RuntimeError(f"mesh {sm} did not load")
            bb = a.get_bounding_box()
            _BB[sm] = bb
        return bb
    return sm.get_bounding_box()


class Batch:
    """Queues instances by (part, mesh, material); flush turns each queue into one ISM actor.

    One Batch per bridge, tagged, so a bridge that fails part-way never flushes half its pieces and actor
    labels stay unique across bridges."""

    def __init__(self, tag):
        self.q = {}
        self.tag = tag
        self.warned = 0

    @staticmethod
    def _mname(mat):
        mats = mat if isinstance(mat, (list, tuple)) else (mat,)
        return "-".join(m.get_name() if m is not None else "-" for m in mats)

    def _add(self, key, mesh, mat, t):
        self.q.setdefault((key, mesh, self._mname(mat)), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if abs(sx) < 0.4 or abs(sy) < 0.4 or abs(sz) < 0.4:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key}{self.tag} at ({x:.0f},{y:.0f},{z:.0f}) "
                    f"{sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, key, mat, x, y, z0, z1, r):
        h = abs(z1 - z0)
        if h < 0.4 or r < 0.4:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.4 or ry < 0.4 or rz < 0.4:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, key, sm, mats, x, y, z, yaw=0.0, s=1.0, anchor="floor"):
        """A real project mesh at (x, y, z). anchor floor/top/centre puts its lowest/highest/middle point on z,
        so an asset's pivot never has to be guessed. s is one scale or (sx, sy, sz)."""
        bb = mesh_bounds(sm)
        sx, sy, sz = s if isinstance(s, (tuple, list)) else (s, s, s)
        if anchor == "floor":
            dz = -bb.min.z * sz
        elif anchor == "top":
            dz = -bb.max.z * sz
        else:
            dz = -(bb.min.z + bb.max.z) / 2.0 * sz
        if abs(sx) < 0.01 or abs(sy) < 0.01 or abs(sz) < 0.01:
            return
        self._add(key, sm, mats, xform(x, y, z + dz, yaw, 0.0, 0.0, sx, sy, sz))

    def flush(self):
        n = 0
        seen = {}
        for (key, mesh, mname), (mat, ts) in self.q.items():
            seen[key] = seen.get(key, 0) + 1
            label = f"{key}{self.tag}" if seen[key] == 1 else f"{key}{self.tag}_{mname}"
            ism_actor(label, mesh, mat, ts, shadow=not ("Glass" in mname or "Glow" in mname))
            n += len(ts)
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +x forward along the bridge, +y to its left, z up from oz; yaw is its world heading."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, lz0, lz1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (lz0 + lz1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(lz1 - lz0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def mesh(self, key, sm, mats, lx, ly, lz, yaw=0.0, s=1.0, anchor="floor"):
        x, y = self.w(lx, ly)
        self.b.mesh(key, sm, mats, x, y, self.oz + lz, self.yaw + yaw, s, anchor)


# ------------------------------------------------------------------ towers already in the level
def actor_box(a):
    org, ext = a.get_actor_bounds(False)
    return (org.x - ext.x, org.x + ext.x, org.y - ext.y, org.y + ext.y, org.z - ext.z, org.z + ext.z)


def is_hidden_actor(a):
    comps = a.get_components_by_class(unreal.StaticMeshComponent)
    return bool(comps) and not any(c.is_visible() for c in comps)


def block_patterns(blocks):
    out = {}
    for b in blocks:
        forms = sorted({b.lower(), b.lower().replace("-", ""), b.lower().replace("-", "_")})
        out[b] = [re.compile(r"(?<![a-z0-9])" + re.escape(f) + r"(?![a-z0-9])") for f in forms]
    return out


def scan_towers():
    """One entry per downtown block that carries a tower: towx_/hqk_/bldk_/entx_ actors grouped by the
    block named in the label (downtown only)."""
    towers = []
    pats = block_patterns(CP.blocks())
    groups = {}
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(DT_PREFIXES) or is_hidden_actor(a):
            continue
        low = label.lower()
        block = None
        for b, ps in pats.items():
            if any(p.search(low) for p in ps):
                block = b
                break
        if block is None:
            continue
        try:
            box = actor_box(a)
        except Exception as ex:  # noqa: BLE001
            log(f"tower scan: bounds failed for {label}: {ex}")
            continue
        g = groups.setdefault(block, {"parts": [], "labels": set()})
        g["parts"].append((label, box))
        g["labels"].add(label)
    for block in sorted(groups):
        g = groups[block]
        box = (min(p[1][0] for p in g["parts"]), max(p[1][1] for p in g["parts"]),
               min(p[1][2] for p in g["parts"]), max(p[1][3] for p in g["parts"]),
               min(p[1][4] for p in g["parts"]), max(p[1][5] for p in g["parts"]))
        towers.append({"block": block, "box": box, "labels": g["labels"],
                       "parts": g["parts"], "rect": CP.block(block),
                       "trust_traces": any(lab.startswith("towx_") for lab in g["labels"])})
    return towers


def earlier_bridge_boxes():
    """Bounds of every earlier skybridge/sky-pool actor, so a new bridge never lands on one."""
    out = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(EARLIER_BRIDGE_PREFIXES) or is_hidden_actor(a):
            continue
        try:
            out.append((label, actor_box(a)))
        except Exception:  # noqa: BLE001
            continue
    return out


def facing_candidate(t1, t2):
    """(gap, axis, left, right, lat0, lat1) when the two towers face each other across a street, else None."""
    x0, x1, y0, y1 = t1["box"][:4]
    X0, X1, Y0, Y1 = t2["box"][:4]
    best = None
    ov = min(y1, Y1) - max(y0, Y0)
    if ov >= MIN_LAT:
        if x1 <= X0:
            gap, left, right = X0 - x1, t1, t2
        elif X1 <= x0:
            gap, left, right = x0 - X1, t2, t1
        else:
            gap = None
        if gap is not None and MIN_BASE_GAP <= gap <= MAX_BASE_GAP:
            best = (gap, "x", left, right, max(y0, Y0), min(y1, Y1))
    ov = min(x1, X1) - max(x0, X0)
    if ov >= MIN_LAT:
        if y1 <= Y0:
            gap, left, right = Y0 - y1, t1, t2
        elif Y1 <= y0:
            gap, right, left = y0 - Y1, t1, t2
        else:
            gap = None
        if gap is not None and MIN_BASE_GAP <= gap <= MAX_BASE_GAP:
            if best is None or gap < best[0]:
                best = (gap, "y", left, right, max(x0, X0), min(x1, X1))
    return best


def own_actors():
    return [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]


def trace_wall(clear, x, y, z, dx, dy, dist, ignore):
    """First hit from (x, y, z) along (dx, dy): (point, actor label) or None."""
    r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, z),
                                               unreal.Vector(x + dx * dist, y + dy * dist, z),
                                               unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                               unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    a = t[9] if len(t) > 9 else None
    return t[5], (a.get_actor_label() if a is not None else "")


def tower_wall_dt(clear, tower, z, axis, lower, gx, gy, ignore):
    """Downtown facade at height z: the outer edge of every part present at z, refined by a trace for
    towx_ towers (whose skin has collision)."""
    idx = 0 if axis == "x" else 2
    wall = None
    for _, box in tower["parts"]:
        if box[4] <= z <= box[5]:
            v = box[idx + 1] if lower else box[idx]
            wall = v if wall is None else (max(wall, v) if lower else min(wall, v))
    if wall is None:
        wall = tower["box"][idx + 1] if lower else tower["box"][idx]
    if tower["trust_traces"]:
        dx, dy = (-1.0, 0.0) if axis == "x" else (0.0, -1.0)
        if not lower:
            dx, dy = -dx, -dy
        hit = trace_wall(clear, gx, gy, z, dx, dy, 15000.0, ignore)
        if hit is not None and hit[1] in tower["labels"]:
            return hit[0].x if axis == "x" else hit[0].y
    return wall


def tower_lateral(tower, z, axis):
    """The tower's lateral extent (across the bridge) at height z, from the parts present there."""
    li = 2 if axis == "x" else 0
    lo = hi = None
    for _, box in tower["parts"]:
        if box[4] <= z <= box[5]:
            lo = box[li] if lo is None else min(lo, box[li])
            hi = box[li + 1] if hi is None else max(hi, box[li + 1])
    if lo is None:
        lo, hi = tower["box"][li], tower["box"][li + 1]
    return lo, hi


def probe_at(clear, axis, left, right, deck, lat, gx0, gy0, ignore):
    """Walls of the two towers over the whole bridge section at this deck height and lateral line:
    (facade gap, wall_lo, wall_hi, (left spread, right spread)) or None when a flat portal would not meet
    both facades cleanly."""
    walls = []
    spreads = []
    for tower, lower in ((left, True), (right, False)):
        l_lo, l_hi = tower_lateral(tower, deck, axis)
        if not (l_lo + 50.0 <= lat - HW and lat + HW <= l_hi - 50.0):
            return None      # the deck's full width would not land on this tower at this height
        per_z = []
        dz = -20.0
        while dz <= 320.0 + 0.1:
            z = deck + dz
            lo, hi = tower_lateral(tower, z, axis)
            if not (lo + 50.0 <= lat - HW and lat + HW <= hi - 50.0):
                return None
            if axis == "x":
                gx, gy = gx0, lat
            else:
                gx, gy = lat, gy0
            per_z.append(tower_wall_dt(clear, tower, z, axis, lower, gx, gy, ignore))
            dz += 40.0
        walls.append(max(per_z) if lower else min(per_z))
        spreads.append(max(per_z) - min(per_z))
    lf, rf = walls
    return rf - lf, lf - EMBED, rf + EMBED, (spreads[0], spreads[1])


def probe_pair(clear, cand):
    """Wall positions at bridge height from real parts/traces. None when the pair can never carry a bridge;
    a dict with `strict` True when the walls at bridge height are the 24-60 m the job asks for."""
    base_gap, axis, left, right = cand[:4]
    lat0, lat1 = cand[4], cand[5]
    lb, rb = left["box"], right["box"]
    if axis == "x":
        gx0, gy0 = (lb[1] + rb[0]) / 2.0, (lat0 + lat1) / 2.0
    else:
        gx0, gy0 = (lat0 + lat1) / 2.0, (lb[3] + rb[1]) / 2.0
    gz_box = min(lb[4], rb[4])
    gz = clear.ground(gx0, gy0, z_top=G + 2000.0)
    if gz is None or not (gz_box - 3000.0 <= gz <= gz_box + 1500.0):
        gz = gz_box                      # street trace found nothing usable here; the towers' own bases stand
    h_lo, h_hi = lb[5] - gz, rb[5] - gz
    if h_lo <= MIN_TOWER_H or h_hi <= MIN_TOWER_H:
        return None
    ignore = own_actors()
    l_l0, l_l1 = tower_lateral(left, gz + 0.55 * min(h_lo, h_hi), axis)
    r_l0, r_l1 = tower_lateral(right, gz + 0.55 * min(h_lo, h_hi), axis)
    ov0, ov1 = max(l_l0, r_l0, lat0), min(l_l1, r_l1, lat1)
    if ov1 - ov0 < 2 * HW + 200.0:
        return None
    lats = [(ov0 + ov1) / 2.0]
    base = 0.52 + 0.16 * hash01(left["block"] + "|" + right["block"])
    fracs = []
    for f in (base, 0.55, 0.65, 0.75):
        if all(abs(f - v) > 0.01 for v in fracs):
            fracs.append(f)
    best = None
    for frac in fracs:
        deck = gz + frac * min(h_lo, h_hi)
        for lat in lats:
            got = probe_at(clear, axis, left, right, deck, lat, gx0, gy0, ignore)
            if got is None:
                continue
            gap, wall_lo, wall_hi, spread = got
            if gap < MIN_GAP or gap > MAX_SPAN:
                continue
            cand_ = {"axis": axis, "left": left, "right": right, "lat": lat, "ground": gz, "deck": deck,
                     "wall_lo": wall_lo, "wall_hi": wall_hi, "gap": gap, "frac": frac,
                     "h_lo": h_lo, "h_hi": h_hi, "base_gap": base_gap, "strict": gap <= MAX_GAP,
                     "spread": spread}
            if cand_["strict"]:
                return cand_
            if best is None or gap < best["gap"]:
                best = cand_
    return best


def boxes_overlap(a, b, margin=0.0):
    return (a[0] - margin < b[1] and b[0] - margin < a[1] and a[2] - margin < b[3] and b[2] - margin < a[3]
            and a[4] < b[5] and b[4] < a[5])


def corridor_plan_box(pair):
    """Wall-to-wall plan+z box of the finished bridge (for overlap tests against earlier bridges)."""
    hw = POD_HALF + 100.0
    if pair["axis"] == "x":
        return (pair["wall_lo"], pair["wall_hi"], pair["lat"] - hw, pair["lat"] + hw,
                pair["deck"] - TRUSS_H - 60.0, pair["deck"] + ROOF_TOP + 60.0)
    return (pair["lat"] - hw, pair["lat"] + hw,
            pair["wall_lo"], pair["wall_hi"], pair["deck"] - TRUSS_H - 60.0, pair["deck"] + ROOF_TOP + 60.0)


def hits_earlier_bridge(pair, earlier):
    box = corridor_plan_box(pair)
    for label, eb in earlier:
        if boxes_overlap(box, eb, margin=100.0):
            return label
    return None


def twin_score(pair):
    """Relative height difference of the two towers: 0 for true twins, higher when they differ."""
    if max(pair["h_lo"], pair["h_hi"]) <= 0.0:
        return 1.0
    return abs(pair["h_lo"] - pair["h_hi"]) / max(pair["h_lo"], pair["h_hi"])


def choose_pairs(clear, towers, earlier, allow_wide=False):
    """Best non-overlapping tower pairs. Strict pass: walls 24-60 m apart at bridge height. With allow_wide
    (only when the strict pass finds fewer than MIN_BRIDGES_WIDE) a pair whose plan gaps are 24-60 m counts
    too, even when the towers set back with height: the span at bridge height is then longer than the gap
    at the street."""
    cands = []
    for i, t1 in enumerate(towers):
        for t2 in towers[i + 1:]:
            cand = facing_candidate(t1, t2)
            if cand is None:
                continue
            if allow_wide and not (MIN_GAP <= cand[0] <= MAX_GAP):
                continue
            probed = probe_pair(clear, cand)
            if probed is not None and (probed["strict"] or allow_wide):
                if hits_earlier_bridge(probed, earlier):
                    continue
                cands.append(probed)
    cands.sort(key=lambda c: (not c["strict"], abs(c["gap"] - 4200.0), twin_score(c),
                              -min(c["h_lo"], c["h_hi"]), c["left"]["block"], c["right"]["block"]))
    chosen = []
    used = set()
    boxes = []
    for c in cands:
        if len(chosen) >= MAX_BRIDGES:
            break
        if c["left"]["block"] in used or c["right"]["block"] in used:
            continue
        box = corridor_plan_box(c)
        if any(boxes_overlap(box, other) for other in boxes):
            continue
        chosen.append(c)
        used.add(c["left"]["block"])
        used.add(c["right"]["block"])
        boxes.append(box)
    return chosen


# ------------------------------------------------------------------ garden and lounge pieces
def side_table(g, M, lx, ly, h=55.0, r=28.0):
    g.cyl("table_base", M["dark"], lx, ly, 2.0, 5.0, r * 0.7)
    g.cyl("table_stem", M["steel"], lx, ly, 5.0, h - 4.0, 3.0)
    g.cyl("table_top", M["marble"], lx, ly, h - 4.0, h, r)
    g.cyl("table_candle_base", M["black"], lx, ly, h, h + 1.0, 5.0)
    g.cyl("table_candle", M["glow"], lx, ly, h + 1.0, h + 8.0, 3.0)


def lounge_chair(g, M, lx, ly, yaw, mat):
    """A real lounge armchair with a drink table on its outer side."""
    c = g.sub(lx, ly, yaw)
    c.mesh("armchair", MESH_ARMCHAIR, [mat], 0.0, 0.0, 2.0, 0.0, 1.0, "floor")
    ty = 46.0
    c.cyl("chair_table_base", M["steel"], -14.0, ty, 2.0, 4.5, 15.0)
    c.cyl("chair_table_stem", M["steel"], -14.0, ty, 4.5, 52.0, 2.0)
    c.cyl("chair_table_top", M["marble"], -14.0, ty, 52.0, 55.0, 15.0)
    c.cyl("chair_drink_glass", M["glass"], -14.0, ty, 55.0, 66.0, 3.5)


def sofa_group(g, M):
    """A real three-seat sofa facing the bar side, a coffee table in front of it, on a round rug."""
    g.mesh("rug", MESH_RUG, [M["green"]], 16.0, 0.0, 2.0, 0.0, 1.0, "floor")
    # kt_furn_sofa_lounge: 210 x 90 x 90, pivot at the floor, its seat faces +y at yaw 0, so -90 faces +x
    g.mesh("sofa", MESH_SOFA, [M["fabric"]], 0.0, 0.0, 2.0, -90.0, 1.0, "floor")
    g.slab("coffee_table", M["marble"], 90.0, 148.0, -70.0, 70.0, 36.0, 40.0)
    g.slab("coffee_table_apron", M["dark"], 96.0, 142.0, -64.0, 64.0, 30.0, 36.0)
    for sx in (98.0, 138.0):
        for sy in (-60.0, 60.0):
            g.slab("coffee_table_leg", M["steel"], sx - 2.0, sx + 2.0, sy - 2.0, sy + 2.0, 2.0, 30.0)
    g.slab("coffee_table_shelf", M["dark"], 96.0, 142.0, -58.0, 58.0, 12.0, 15.0)
    g.slab("coffee_book", M["green"], 104.0, 126.0, -40.0, 4.0, 40.0, 44.0)
    g.cyl("coffee_bowl", M["quartz"], 132.0, 36.0, 40.0, 48.0, 10.0)
    g.cyl("coffee_candle", M["glow"], 132.0, 36.0, 48.0, 54.0, 3.0)
    g.cyl("lamp_base", M["dark"], -78.0, 132.0, 2.0, 6.0, 18.0)
    g.cyl("lamp_stem", M["steel"], -78.0, 132.0, 6.0, 150.0, 2.0)
    g.cyl("lamp_glow", M["glow"], -78.0, 132.0, 150.0, 152.0, 12.0)
    g.cyl("lamp_shade", M["fabric"], -78.0, 132.0, 152.0, 182.0, 16.0)


def planter(g, M, lx, ly, w=120.0, d=60.0, h=52.0):
    """A limestone planter with a steel cap, black soil and real shrubs."""
    g.slab("planter_front", M["stone_light"], lx - w / 2.0, lx + w / 2.0, ly - d / 2.0, ly - d / 2.0 + 5.0, 2.0, h)
    g.slab("planter_back", M["stone_light"], lx - w / 2.0, lx + w / 2.0, ly + d / 2.0 - 5.0, ly + d / 2.0, 2.0, h)
    for s in (-1.0, 1.0):
        xa = lx - w / 2.0 if s < 0 else lx + w / 2.0 - 5.0
        g.slab("planter_side", M["stone_light"], xa, xa + 5.0, ly - d / 2.0 + 5.0, ly + d / 2.0 - 5.0, 2.0, h)
    for d0, d1 in ((ly - d / 2.0, ly - d / 2.0 + 6.0), (ly + d / 2.0 - 6.0, ly + d / 2.0)):
        g.slab("planter_cap", M["steel"], lx - w / 2.0, lx + w / 2.0, d0, d1, h, h + 3.0)
    for x0, x1 in ((lx - w / 2.0, lx - w / 2.0 + 6.0), (lx + w / 2.0 - 6.0, lx + w / 2.0)):
        g.slab("planter_cap", M["steel"], x0, x1, ly - d / 2.0 + 6.0, ly + d / 2.0 - 6.0, h, h + 3.0)
    g.slab("planter_soil", M["soil"], lx - w / 2.0 + 5.0, lx + w / 2.0 - 5.0,
           ly - d / 2.0 + 5.0, ly + d / 2.0 - 5.0, 2.0, h - 4.0)
    for i, dx in enumerate((-w / 3.0, 0.0, w / 3.0)):
        g.mesh("planter_shrub", MESH_SHRUB, [M["leaf"] if i % 2 else M["leaf2"]],
               lx + dx, ly, h - 4.0, 40.0 * i, 0.55, "floor")


def bed_shrub(g, M, lx, ly, seed, big=False):
    """One garden shrub in a bed: a real shrub mesh over black soil with a leaf crown behind it."""
    s = 0.55 + 0.25 * hash01(seed)
    g.mesh("bed_shrub", MESH_SHRUB, [M["leaf"] if hash01(seed + "a") < 0.5 else M["leaf2"]],
           lx, ly, BED_H - 6.0, 30.0 * hash01(seed + "r"), s, "floor")
    if big or hash01(seed + "c") < 0.4:
        g.ell("bed_crown", M["leaf2"] if hash01(seed + "a") < 0.5 else M["leaf"],
              lx + 20.0, ly - 10.0, BED_H + 46.0, 42.0, 34.0, 40.0, 20.0 * hash01(seed + "w"))


def bed_tree(g, M, lx, ly, seed):
    """A small multi-stem garden tree in a bed: dark stems, two-part leaf crown, shrubs at its feet."""
    for k, off in enumerate((-16.0, 14.0)):
        g.cyl("tree_stem", M["dark"], lx + off, ly + (10.0 if k else -12.0), BED_H - 4.0, BED_H + 148.0, 5.0)
    g.ell("tree_crown_low", M["leaf"], lx, ly, BED_H + 168.0, 78.0, 64.0, 52.0, 30.0 * hash01(seed + "t"))
    g.ell("tree_crown_top", M["leaf2"], lx + 18.0, ly + 8.0, BED_H + 214.0, 56.0, 48.0, 44.0,
          40.0 * hash01(seed + "u"))
    g.mesh("tree_foot", MESH_SHRUB, [M["leaf2"]], lx - 34.0, ly + 22.0, BED_H - 6.0,
           120.0 * hash01(seed + "v"), 0.45, "floor")


def bar_fitout(g, M, length, side):
    """A marble-top bar against one terrace side: fluted lit front, back bar with mirror, lit shelves,
    bottles and glassware, taps, stools and globe pendants on a track."""
    x0, x1 = -length / 2.0, length / 2.0
    y_front = side * 150.0            # the customer side
    y_back = side * 220.0             # toward the glass; bartender gap runs to the back bar
    g.slab("bar_body", M["stone"], x0, x1, min(y_front, y_back), max(y_front, y_back), 2.0, 102.0)
    n_f = max(6, int(length / 16.0))
    for k in range(n_f):
        fx = x0 + 5.0 + k * (length - 10.0) / max(1, n_f - 1)
        g.slab("bar_flute", M["dark"], fx - 2.5, fx + 2.5, y_front - side * 4.0, y_front, 8.0, 96.0)
    g.slab("bar_front_glow", M["glow"], x0 + 4.0, x1 - 4.0, y_front - side * 1.5, y_front - side * 0.5, 34.0, 92.0)
    g.slab("bar_top", M["marble"], x0 - 6.0, x1 + 6.0, min(y_front, y_back) - 8.0,
           max(y_front, y_back) + 8.0, 102.0, 108.0)
    g.slab("bar_nosing", M["marble"], x0 - 6.0, x1 + 6.0, y_front - side * 10.0,
           y_front - side * 4.0, 108.0, 110.0)
    g.slab("bar_footrail", M["steel"], x0 + 4.0, x1 - 4.0, y_front - side * 26.0 - 2.0,
           y_front - side * 26.0 + 2.0, 22.0, 26.0)
    # back bar: cabinet, top, mirror, lit shelves, bottles and glassware
    y_bb0, y_bb1 = side * 315.0, side * 345.0
    g.slab("backbar_cabinet", M["dark"], x0, x1, min(y_bb0, y_bb1), max(y_bb0, y_bb1), 2.0, 92.0)
    g.slab("backbar_top", M["marble"], x0 - 2.0, x1 + 2.0, y_bb0 - side * 6.0, y_bb1 + side * 2.0, 92.0, 98.0)
    g.slab("backbar_mirror", M["glass_dark"], x0 + 2.0, x1 - 2.0, side * 378.0, side * 381.0, 98.0, 182.0)
    g.slab("backbar_panel", M["black"], x0, x1, side * 384.0, side * 387.0, 98.0, 184.0)
    for zs in (128.0, 176.0):
        g.slab("backbar_shelf", M["steel"], x0, x1, side * 366.0, side * 382.0, zs, zs + 3.0)
        g.slab("backbar_led", M["strip"], x0, x1, side * 383.0, side * 385.0, zs - 1.5, zs - 0.5)
        n_b = max(3, int(length / 90.0))
        for k in range(n_b):
            bx = x0 + 20.0 + k * (length - 40.0) / max(1, n_b - 1)
            key = ("glass", "green", "glass_dark")[(k + int(zs)) % 3]
            g.cyl("bottle", M[key], bx, side * 374.0, zs + 3.0, zs + 30.0, 3.4)
            g.cyl("bottle_neck", M[key], bx, side * 374.0, zs + 30.0, zs + 39.0, 1.3)
            if k % 2 == 0:
                g.cyl("glassware", M["glass"], bx + 12.0, side * 376.0, zs + 3.0, zs + 15.0, 2.6)
    # taps on the bar top
    for tx in (x0 + 70.0, 0.0, x1 - 70.0):
        g.cyl("tap_base", M["steel"], tx, y_front + side * 30.0, 108.0, 112.0, 4.0)
        g.cyl("tap_column", M["steel"], tx, y_front + side * 30.0, 112.0, 132.0, 2.0)
        g.box("tap_handle", M["dark"], tx, y_front + side * 30.0, 138.0, 3.0, 3.0, 14.0, pitch=25.0)
    # a light track over the bar, hung from the terrace canopy, carrying the pendants;
    # stools on the customer side
    y_track = side * 262.0
    g.slab("bar_light_track", M["steel"], x0, x1, y_track - 3.0, y_track + 3.0, 318.0, 321.0)
    n_st = max(2, int(length / 170.0))
    for k in range(n_st + 1):
        rx = x0 + 20.0 + k * (length - 40.0) / max(1, n_st)
        g.cyl("bar_track_rod", M["steel"], rx, y_track, 321.0, 327.0, 1.2)
    for k in range(n_st):
        sx = x0 + 30.0 + k * (length - 60.0) / max(1, n_st - 1)
        g.mesh("stool", MESH_STOOL, [M["leather"]], sx, y_front - side * 58.0, 2.0, 0.0, 1.0, "floor")
    n_pd = max(2, int(length / 240.0))
    for k in range(n_pd):
        px = x0 + 20.0 + k * (length - 40.0) / max(1, n_pd - 1)
        g.mesh("pendant", MESH_GLOBE, None, px, y_track, 318.0, 0.0, 0.55, "top")


# ------------------------------------------------------------------ one bridge
def build_bridge(b, M, pair, name, idx):
    """Queue one bridge into batch b. Returns (label, text, x, y, z, yaw, size, color) for the name sign."""
    axis = pair["axis"]
    yaw = 0.0 if axis == "x" else 90.0
    wall_lo, wall_hi = pair["wall_lo"], pair["wall_hi"]
    span = wall_hi - wall_lo
    f = Frame(b, wall_lo, pair["lat"], pair["deck"], yaw)
    n_bays = max(4, int(round(span / BAY)))
    bay = span / n_bays
    seed = f"{name}|{pair['left']['block']}-{pair['right']['block']}"
    layout = hash01(seed + "|layout")
    side = 1.0 if hash01(seed + "|side") < 0.5 else -1.0
    mid = span / 2.0
    # Snap the terrace to bay joints so the beds and rails stop cleanly at its faces.
    # npod is even so the terrace centres on mid-span.
    npod = max(4, int(round(POD_LEN / bay)))
    if npod % 2 == 1:
        npod += 1
    k0 = max(1, min(int(round((mid - npod * bay / 2.0) / bay)), n_bays - npod - 1))
    while (k0 + npod) * bay > span - bay:
        k0 -= 1
    k0 = max(1, k0)          # the fit above always holds for spans >= 24 m; never snap off the bridge
    px0, px1 = k0 * bay, (k0 + npod) * bay
    pod_hw = POD_HALF

    def in_pod(x0, x1):
        """True when the span interval [x0, x1] lies inside the terrace (beds stop there)."""
        return x0 >= px0 - 1.0 and x1 <= px1 + 1.0

    # ---- deck slab, central walk, edge strips, joints
    f.slab("deck_slab", M["concrete"], 0.0, span, -HW + 20.0, HW - 20.0, -30.0, 0.0)
    f.slab("walk", M["stone"], 0.0, span, -WALK_HW, WALK_HW, -2.0, 2.0)
    for s in (-1.0, 1.0):
        f.slab("edge_strip", M["stone"], 0.0, span, s * BED_OUT, s * (HW - 16.0), -2.0, 2.0)
        f.slab("edge_joint", M["dark"], 0.0, span, s * (HW - 18.0), s * (HW - 16.0), 1.6, 2.4)
    for i in range(1, int((span - 80.0) / 250.0) + 1):
        x = 40.0 + i * 250.0
        if x < span - 44.0:
            f.slab("walk_joint", M["dark"], x - 0.5, x + 0.5, -WALK_HW, WALK_HW, 1.6, 2.4)
    # steel threshold plates at both ends, meeting the tower walls: walkable from both towers
    for x0, x1 in ((0.0, 44.0), (span - 44.0, span)):
        f.slab("entry_plate", M["steel"], x0, x1, -WALK_HW, WALK_HW, 2.2, 3.4)

    # ---- planting beds: limestone retaining walls, soil, shrubs and small trees (stopping at the terrace)
    for i in range(n_bays):
        bx0, bx1 = i * bay, (i + 1) * bay
        if in_pod(bx0, bx1):
            continue
        for s in (-1.0, 1.0):
            f.slab("bed_wall_out", M["stone_light"], bx0, bx1, s * (BED_OUT - 6.0), s * BED_OUT, 0.0, BED_H)
            f.slab("bed_wall_in", M["stone_light"], bx0, bx1, s * BED_IN, s * (BED_IN + 6.0), 0.0, BED_H)
            f.slab("bed_cap_out", M["steel"], bx0, bx1, s * (BED_OUT - 6.0), s * BED_OUT, BED_H, BED_H + 3.0)
            f.slab("bed_cap_in", M["steel"], bx0, bx1, s * BED_IN, s * (BED_IN + 6.0), BED_H, BED_H + 3.0)
            f.slab("bed_soil", M["soil"], bx0 + 1.0, bx1 - 1.0, s * (BED_IN + 6.0), s * (BED_OUT - 6.0),
                   2.0, BED_H - 6.0)
            f.slab("bed_cove", M["glow"], bx0 + 4.0, bx1 - 4.0, s * (BED_IN + 6.0), s * (BED_IN + 8.0),
                   BED_H - 5.5, BED_H - 4.5)
    # bed end caps at every joint outside the terrace, so each bed reads as its own planter
    for i in range(n_bays + 1):
        x = i * bay
        if px0 < x < px1:
            continue
        for s in (-1.0, 1.0):
            f.slab("bed_end", M["stone_light"], max(0.0, x - 3.0), min(span, x + 3.0),
                   s * BED_IN, s * BED_OUT, 0.0, BED_H)
    # shrubs along the beds, staggered side to side; small trees at mid-bay, clear of the pergola joints
    for i in range(n_bays):
        bx0, bx1 = i * bay, (i + 1) * bay
        if in_pod(bx0, bx1):
            continue
        cx = (bx0 + bx1) / 2.0
        for s in (-1.0, 1.0):
            off = 0.0 if (i % 2 == 0) == (s > 0) else bay / 4.0
            bed_shrub(f.sub(bx0 + bay / 4.0 + off, s * (BED_IN + BED_OUT) / 2.0), M, 0.0, 0.0,
                      f"{seed}|shrub|{i}|{s}", big=(i % 3 == 0))
        if i % 2 == 1:
            s = 1.0 if (i // 2) % 2 == 0 else -1.0
            bed_tree(f.sub(cx, s * (BED_IN + BED_OUT) / 2.0), M, 0.0, 0.0, f"{seed}|tree|{i}")

    # ---- glass balustrades: base shoe, glass, steel handrail, posts at every joint (stopping at the terrace)
    for s in (-1.0, 1.0):
        for i in range(n_bays):
            bx0, bx1 = i * bay, (i + 1) * bay
            if in_pod(bx0, bx1):
                continue
            f.slab("rail_shoe", M["steel"], bx0, bx1, s * (HW - 16.0), s * (HW - 8.0), 2.0, 10.0)
            f.slab("rail_glass", M["glass"], bx0 + 2.0, bx1 - 2.0, s * (HW - 14.0), s * (HW - 11.0),
                   10.0, RAIL_TOP - 8.0)
            f.slab("rail_top", M["steel"], bx0, bx1, s * (HW - 18.0), s * (HW - 6.0),
                   RAIL_TOP - 8.0, RAIL_TOP)
        for i in range(n_bays + 1):
            x = min(span - 4.0, max(4.0, i * bay))
            if px0 < x < px1:
                continue
            f.slab("rail_post", M["steel"], x - 3.0, x + 3.0, s * (HW - 16.0), s * (HW - 8.0), 2.0, RAIL_TOP)

    # ---- pergola trellis: posts on the edge strips, cross beams, purlins, slats, vine cover,
    # hanging baskets (outside the terrace; the terrace gets its own canopy below)
    for i in range(n_bays + 1):
        x = min(span - 6.0, max(6.0, i * bay))
        if px0 < x < px1:
            continue
        for s in (-1.0, 1.0):
            f.slab("pergola_post", M["steel"], x - 6.0, x + 6.0, s * (HW - 44.0), s * (HW - 32.0),
                   0.0, PERGOLA_H)
            f.slab("pergola_foot", M["dark"], x - 9.0, x + 9.0, s * (HW - 47.0), s * (HW - 29.0),
                   0.0, 8.0)
        f.slab("pergola_beam", M["steel"], x - 7.0, x + 7.0, -(HW - 28.0), HW - 28.0,
               PERGOLA_H, PERGOLA_H + 16.0)
    for ly in (0.0, -140.0, 140.0, -280.0, 280.0):
        for i in range(n_bays):
            bx0, bx1 = i * bay, (i + 1) * bay
            if in_pod(bx0, bx1):
                continue
            f.slab("pergola_purlin", M["steel"], bx0, bx1, ly - 4.0, ly + 4.0,
                   PERGOLA_H + 16.0, PERGOLA_H + 24.0)
    x = 30.0
    while x < span - 20.0:
        if not (px0 - 10.0 < x < px1 + 10.0):
            f.slab("pergola_slat", M["dark"], x - 3.0, x + 3.0, -300.0, 300.0,
                   PERGOLA_H + 24.0, PERGOLA_H + 30.0)
        x += 60.0
    for i in range(n_bays):
        cx = (i + 0.5) * bay
        if px0 - bay / 2.0 < cx < px1 + bay / 2.0:
            continue
        for s in (-1.0, 1.0):
            if hash01(f"{seed}|vine|{i}|{s}") < 0.35:
                continue
            f.ell("vine", M["leaf"] if (i % 2 == 0) == (s > 0) else M["leaf2"], cx, s * 280.0,
                  PERGOLA_H + 44.0, 62.0, 44.0, 30.0, 25.0 * hash01(f"{seed}|vw|{i}|{s}"))
            if hash01(f"{seed}|vine2|{i}|{s}") < 0.5:
                f.ell("vine_hang", M["leaf2"], cx + 40.0, s * 250.0, PERGOLA_H - 6.0,
                      30.0, 26.0, 42.0, 0.0)
    for i in range(1, n_bays, 3):
        cx = i * bay + bay / 2.0
        if px0 - bay / 2.0 < cx < px1 + bay / 2.0:
            continue
        s = 1.0 if (i % 2 == 0) == (layout < 0.5) else -1.0
        g = f.sub(cx, s * 140.0)
        g.cyl("basket_rod", M["steel"], 0.0, 0.0, PERGOLA_H - 36.0, PERGOLA_H + 16.0, 1.2)
        g.cyl("basket_pot", M["black"], 0.0, 0.0, PERGOLA_H - 62.0, PERGOLA_H - 36.0, 16.0)
        g.mesh("basket_plant", MESH_SHRUB, [M["leaf"]], 0.0, 0.0, PERGOLA_H - 62.0, 40.0 * i, 0.35, "floor")

    # ---- deck edge: stone fascia outside, black reveal
    for s in (-1.0, 1.0):
        for rx0, rx1 in ((0.0, px0), (px1, span)):
            f.slab("deck_fascia", M["stone_light"], rx0, rx1, s * HW, s * (HW + 6.0), -52.0, 0.0)
            f.slab("deck_reveal", M["black"], rx0, rx1, s * (HW + 6.0), s * (HW + 9.0), -44.0, -12.0)

    # ---- trellis arches at both ends: posts, a top beam with vines, a lit name-side glow
    for end in (0.0, span):
        xa, xb = (6.0, 26.0) if end == 0.0 else (span - 26.0, span - 6.0)
        for s in (-1.0, 1.0):
            f.slab("arch_post", M["steel"], xa, xb, s * (HW - 44.0), s * (HW - 32.0), 0.0, PERGOLA_H + 40.0)
            f.slab("arch_foot", M["dark"], xa - 3.0, xb + 3.0, s * (HW - 47.0), s * (HW - 29.0), 0.0, 8.0)
        f.slab("arch_beam", M["steel"], xa - 6.0, xb + 6.0, -(HW - 28.0), HW - 28.0,
               PERGOLA_H + 24.0, PERGOLA_H + 40.0)
        f.ell("arch_vine", M["leaf"], (xa + xb) / 2.0, -(HW - 60.0), PERGOLA_H + 58.0, 70.0, 50.0, 32.0, 15.0)
        f.ell("arch_vine2", M["leaf2"], (xa + xb) / 2.0, HW - 60.0, PERGOLA_H + 58.0, 70.0, 50.0, 32.0, -15.0)
        sx0, sx1 = (26.0, 32.0) if end == 0.0 else (span - 32.0, span - 26.0)
        f.slab("arch_glow", M["glow"], sx0, sx1, -WALK_HW + 20.0, WALK_HW - 20.0, 320.0, 326.0)

    # ---- under-deck girders: deep edge beams, bottom chords, posts, alternating diagonals, cross beams
    for s in (-1.0, 1.0):
        f.slab("girder", M["steel"], 0.0, span, s * (HW - 64.0), s * (HW - 36.0), -TRUSS_H, -56.0)
        f.slab("girder_chord", M["dark"], 0.0, span, s * (HW - 60.0), s * (HW - 40.0), -TRUSS_H, -156.0)
        f.slab("girder_glow", M["glow"], 24.0, span - 24.0, s * (HW - 36.0), s * (HW - 32.0), -170.0, -166.0)
        for i in range(n_bays + 1):
            x = min(span - 9.0, max(9.0, i * bay))
            f.slab("girder_post", M["steel"], x - 9.0, x + 9.0, s * (HW - 60.0), s * (HW - 40.0), -156.0, -56.0)
        rise = TRUSS_H - 70.0
        for k in range(n_bays):
            run = bay
            pitch = math.degrees(math.atan2(rise, run))
            ln = math.hypot(run, rise)
            cx = min(span - ln / 2.0, max(ln / 2.0, (k + 0.5) * bay))
            f.box("girder_diag", M["steel"], cx, s * (HW - 50.0), -156.0 + rise / 2.0,
                  ln, 14.0, 14.0, pitch=(1.0 if k % 2 == 0 else -1.0) * pitch)
    for i in range(n_bays + 1):
        x = min(span - 7.0, max(7.0, i * bay))
        f.slab("cross_beam", M["steel"], x - 7.0, x + 7.0, -HW + 40.0, HW - 40.0, -112.0, -68.0)

    # ---- the lounge terrace at mid-span: a wider planted terrace with the bar on one side and
    # sofas on the other. Beds and rails stop at its faces (built per-bay above); its outer glass,
    # step glass at each face (open across the middle so walkers pass through), corner posts and a
    # flat trellis canopy over the widened sides enclose it.
    for s in (-1.0, 1.0):
        f.slab("pod_slab", M["concrete"], px0, px1, s * (HW - 20.0), s * pod_hw, -30.0, 0.0)
        f.slab("pod_paving", M["stone"], px0 + 8.0, px1 - 8.0, s * (HW - 12.0), s * (pod_hw - 12.0), -2.0, 2.0)
        f.slab("pod_pave_joint", M["dark"], px0 + 8.0, px1 - 8.0, s * (pod_hw - 14.0), s * (pod_hw - 12.0),
               1.6, 2.4)
        f.slab("pod_fascia", M["stone_light"], px0, px1, s * pod_hw, s * (pod_hw + 6.0), -52.0, 0.0)
        f.slab("pod_reveal", M["black"], px0, px1, s * (pod_hw + 6.0), s * (pod_hw + 9.0), -44.0, -12.0)
        f.slab("pod_shoe", M["steel"], px0 + 4.0, px1 - 4.0, s * (pod_hw - 16.0), s * (pod_hw - 8.0), 2.0, 10.0)
        f.slab("pod_glass", M["glass"], px0 + 6.0, px1 - 6.0, s * (pod_hw - 14.0), s * (pod_hw - 11.0),
               10.0, RAIL_TOP - 8.0)
        f.slab("pod_rail_top", M["steel"], px0 + 4.0, px1 - 4.0, s * (pod_hw - 18.0), s * (pod_hw - 6.0),
               RAIL_TOP - 8.0, RAIL_TOP)
        # step faces where the terrace meets the garden deck: glass from the deck rail out to the
        # terrace glass, open across the middle (|ly| < HW) so walkers pass through
        for ex in (px0, px1):
            f.slab("pod_step_glass", M["glass"], ex - 2.0, ex + 2.0,
                   s * (HW - 14.0), s * (pod_hw - 11.0), 10.0, RAIL_TOP - 8.0)
            f.slab("pod_step_post", M["steel"], ex - 4.0, ex + 4.0,
                   s * (HW - 18.0), s * (HW - 10.0), 2.0, RAIL_TOP)
            f.slab("pod_step_post", M["steel"], ex - 4.0, ex + 4.0,
                   s * (pod_hw - 18.0), s * (pod_hw - 10.0), 2.0, RAIL_TOP)
        # flat trellis canopy over the widened sides, steel edge beams, corner posts, vine cover
        f.slab("pod_canopy_edge", M["steel"], px0 - 8.0, px1 + 8.0,
               s * (pod_hw - 8.0), s * pod_hw, PERGOLA_H + 8.0, PERGOLA_H + 22.0)
        f.slab("pod_canopy_beam", M["steel"], px0 - 8.0, px1 + 8.0,
               s * (HW - 4.0), s * (HW + 4.0), PERGOLA_H + 8.0, PERGOLA_H + 22.0)
        for cx in (px0 + 10.0, px1 - 10.0):
            f.slab("pod_post", M["steel"], cx - 5.0, cx + 5.0,
                   s * (pod_hw - 13.0), s * (pod_hw - 5.0), 0.0, PERGOLA_H + 8.0)
        for gx in (px0 + 120.0, (px0 + px1) / 2.0, px1 - 120.0):
            if hash01(f"{seed}|podvine|{gx:.0f}|{s}") < 0.3:
                continue
            f.ell("pod_vine", M["leaf"] if gx < mid else M["leaf2"], gx, s * (pod_hw - 90.0),
                  PERGOLA_H + 44.0, 70.0, 52.0, 30.0, 20.0)
        # canopy slats over the widened sides only (the middle keeps the walk open to the sky)
        sx = px0 + 30.0
        while sx < px1 - 20.0:
            f.slab("pod_slat", M["dark"], sx - 3.0, sx + 3.0, s * (HW + 10.0), s * (pod_hw - 10.0),
                   PERGOLA_H + 22.0, PERGOLA_H + 28.0)
            sx += 90.0
        for gx in (px0 + 60.0, px1 - 60.0):
            f.slab("pod_mullion", M["steel"], gx - 4.0, gx + 4.0, s * (pod_hw - 16.0), s * (pod_hw - 8.0),
                   10.0, RAIL_TOP)
    # the terrace cove light and its corner planters
    for s in (-1.0, 1.0):
        f.slab("pod_cove", M["glow"], px0 + 8.0, px1 - 8.0, s * (pod_hw - 20.0), s * (pod_hw - 18.0),
               2.4, 3.2)

    # bar along one terrace side (tucked inside the terrace glass), lounge seating on the other
    g_bar = f.sub(mid, side * 150.0)
    bar_fitout(g_bar, M, BAR_LEN, 1.0)
    g_lounge = f.sub(mid, -side * 300.0)
    sofa_group(g_lounge, M)
    lounge_chair(f.sub(mid - 340.0, -side * 300.0), M, 0.0, 0.0, 90.0 if side > 0 else -90.0, M["leather"])
    lounge_chair(f.sub(mid + 340.0, -side * 300.0), M, 0.0, 0.0, -90.0 if side > 0 else 90.0, M["leather"])
    side_table(f.sub(mid, -side * 300.0), M, 210.0, -side * 40.0)
    planter(f.sub(mid, 0.0), M, px0 - mid + 110.0, side * (pod_hw - 90.0), 150.0, 60.0, 52.0)
    planter(f.sub(mid, 0.0), M, px1 - mid - 110.0, side * (pod_hw - 90.0), 150.0, 60.0, 52.0)
    planter(f.sub(mid, 0.0), M, px0 - mid + 110.0, -side * (pod_hw - 200.0), 130.0, 60.0, 52.0)
    planter(f.sub(mid, 0.0), M, px1 - mid - 110.0, -side * (pod_hw - 200.0), 130.0, 60.0, 52.0)
    # globe pendants over the terrace on two tracks hung from the tube pergola line
    g_pod = f.sub(mid, 0.0)
    for s in (-1.0, 1.0):
        g_pod.slab("pod_light_track", M["steel"], px0 - mid + 80.0, px1 - mid - 80.0,
                   s * 130.0 - 3.0, s * 130.0 + 3.0, PERGOLA_H - 12.0, PERGOLA_H - 9.0)
        for lx in (px0 - mid + 220.0, px1 - mid - 220.0):
            g_pod.cyl("pod_track_rod", M["steel"], lx, s * 130.0, PERGOLA_H - 9.0, PERGOLA_H - 3.0, 1.2)
            g_pod.mesh("pod_pendant", MESH_GLOBE, None, lx, s * 130.0, PERGOLA_H - 12.0, 0.0, 0.55, "top")

    # the name sign hangs over the terrace, facing along the bridge so walkers from both towers read it
    wx, wy = f.w(mid, 0.0)
    text_yaw = yaw + (90.0 if layout < 0.5 else -90.0)
    text_info = (f"name_{idx}", name, wx, wy, pair["deck"] + 240.0, text_yaw, 90.0,
                 unreal.Color(r=255, g=214, b=170, a=255))
    return text_info


def point_light(label, x, y, z, cd, radius, color=(255, 214, 170)):
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    c.set_editor_property("intensity", cd)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    count("light")


def text_actor(label, text, x, y, z, yaw, size, color):
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", color)
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Text")
    count("text")


# ------------------------------------------------------------------ run
def load_materials():
    out = {}
    for key, path in MAT_PATHS.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError(f"material {path} does not exist")
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError(f"material {path} did not load")
        out[key] = mat
    for path in PROJECT_MESHES:
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError(f"mesh {path} does not exist")
        mesh_bounds(path)
    log(f"materials: {len(out)} existing project materials and {len(PROJECT_MESHES)} project meshes loaded, none created")
    return out


def corridor_box(pair):
    """The clear-air corridor strictly between the two towers' bounds, through the bridge's height.
    It covers the widened lounge terrace (POD_HALF), not just the garden deck."""
    axis, lat = pair["axis"], pair["lat"]
    lo, hi = pair["left"]["box"], pair["right"]["box"]
    if axis == "x":
        return (lo[1] + 300.0, hi[0] - 300.0, lat - POD_HALF - 100.0, lat + POD_HALF + 100.0,
                pair["deck"] - TRUSS_H - 60.0, pair["deck"] + ROOF_TOP + 60.0 + 30.0)
    return (lat - POD_HALF - 100.0, lat + POD_HALF + 100.0, lo[3] + 300.0, hi[1] - 300.0,
            pair["deck"] - TRUSS_H - 60.0, pair["deck"] + ROOF_TOP + 60.0 + 30.0)


def run():
    # Load-check every asset BEFORE destroying anything of ours: a missing path stops the run clean.
    M = load_materials()

    gone = 0
    for a in [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]:
        ea.destroy_actor(a)
        gone += 1
    log(f"removed {gone} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    towers = scan_towers()
    earlier = earlier_bridge_boxes()
    log(f"towers found: {len(towers)} downtown tower blocks; "
        f"{len(earlier)} earlier wsbx_/pskx_/pgsbx_/pgbbx_ bridge/pool actors kept clear of")

    pairs = choose_pairs(clear, towers, earlier)
    if len(pairs) < MIN_BRIDGES_WIDE:
        log(f"strict pair search found {len(pairs)} (wants {MIN_BRIDGES_WIDE} to {MAX_BRIDGES}): retrying with "
            f"the 24-60 m plan gap, because some towers set back with height")
        pairs = choose_pairs(clear, towers, earlier, allow_wide=True)
    if not pairs:
        log("no tower pair qualifies downtown: nothing built")
        return

    built = 0
    for i, pair in enumerate(pairs):
        name = NAMES[i % len(NAMES)]
        cb = corridor_box(pair)
        if cb[1] - cb[0] < 1000.0 or cb[3] - cb[2] < 1000.0:
            log(f"skip bridge {name} ({pair['left']['block']}-{pair['right']['block']}): "
                f"corridor between tower bounds too narrow to check ({cb[0]:.0f}..{cb[1]:.0f} / {cb[2]:.0f}..{cb[3]:.0f})")
            continue
        if not clear.is_clear(cb[0], cb[1], cb[2], cb[3], cb[4], cb[5],
                              what=f"bridge {name} ({pair['left']['block']}-{pair['right']['block']})"):
            continue
        b = Batch(f"_{i}")
        text_info = build_bridge(b, M, pair, name, i)
        b.flush()
        text_actor(*text_info)
        claim_box = corridor_plan_box(pair)     # axis-aware: wall-to-wall along the bridge, lat across it
        clear.claim(claim_box[0] - 50.0, claim_box[1] + 50.0, claim_box[2] - 50.0, claim_box[3] + 50.0,
                    claim_box[4] - 50.0, claim_box[5] + 50.0)
        mid = (pair["wall_lo"] + pair["wall_hi"]) / 2.0
        for k in range(2):
            along = mid + (1.0 if k else -1.0) * min(500.0, pair["gap"] * 0.2)
            across = (1.0 if k else -1.0) * (WALK_HW - 56.0)
            x, y = (along, pair["lat"] + across) if pair["axis"] == "x" else (pair["lat"] + across, along)
            point_light(f"light_{i}_{k}", x, y, pair["deck"] + 260.0, 1400.0, 1100.0)
        for k in range(2):
            across = (1.0 if k else -1.0) * (POD_HALF - 150.0)
            x, y = (mid, pair["lat"] + across) if pair["axis"] == "x" else (pair["lat"] + across, mid)
            point_light(f"light_{i}_pod{k}", x, y, pair["deck"] + 200.0, 900.0, 900.0)
        built += 1
    log(f"built {built} sky garden bridges ({COUNT.get('instances', 0)} instanced pieces in "
        f"{COUNT.get('ism_actors', 0)} ISM actors, {COUNT.get('light', 0)} lights, {COUNT.get('text', 0)} name texts); "
        f"clearance skipped {clear.skipped} blocked spot(s)")


def main():
    try:
        run()
    except Exception as e:  # noqa: BLE001
        log(f"FAILED: {e}\n{traceback.format_exc()}")
    try:
        with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
            fh.write("\n".join(L) + "\n")
    except Exception:  # noqa: BLE001
        pass
    unreal.log("PAR_SKY_GARDEN_BRIDGES " + " | ".join(L)[-1500:])


main()
