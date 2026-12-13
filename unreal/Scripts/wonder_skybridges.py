"""Job 327, wonder_skybridges: glass sky bridges between the downtown towers, each one a lounge bar with views.

SWARM.md job 327, word for word:
"Downtown: 3 to 5 glass sky bridges between neighbouring towers, each with a lounge bar and views (Dubai look)"

What it builds and where (label prefix wsbx_, folder City/Wonders/SkyBridges):
- 3 to 5 enclosed sky bridges between neighbouring towers of the business district (the downtown grid of
  city_plan). A pair qualifies when the two facing walls are 25 to 60 m apart at bridge height and both towers are
  taller than 120 m. The bridge sits at 60 to 75 percent of the shorter tower's height. Only when fewer than three
  pairs pass that exact test (towers set back with height, so their walls at bridge height are further apart than
  their plan) the 25-60 m is measured at the street instead, and the log says so.
- Each bridge is a steel truss under a glass tube: a stone deck, an arched glass tube on steel mullions and ribs,
  a dark portal frame at each tower wall (flush, no gap), a lounge with sofas, lounge chairs, coffee tables and rugs,
  a backlit bar with a quartz top, stools, bottles and pendants, planters, warm emissive edge lines and a few warm,
  shadowless point lights. Invented names only, no people, no brands, no browns.
- Towers are found at run time from the actors already in the level (towx_ generated towers, hqk_ / bldk_ real
  buildings, entx_ enterable towers), grouped by city_plan block. Wall positions come from line traces at bridge
  height, never from a guess, so the tube meets the real facade at every height it spans.
- Additions only: the only actors destroyed are its own wsbx_ ones at the start (idempotent re-run). Every bridge
  corridor is checked with city_clear.Clearance before anything is placed; a blocked corridor is skipped and logged.
  Nothing existing is moved, hidden, re-materialed or deleted.

Photoreal pass pass_wonder_skybridges_r (SubQ Savant 1.4 Free; base script by SubQ Savant): same prefix, folder,
tower pairs, bridge count and every piece's place; nothing moved, no new footprints, all detail inside the volumes
the script already checks and claims. Changes: (a) the palette moves to the city's brushed steel, black metal,
limestone, black marble, teal linen and warm bulb materials (no brown: the planter soil is black stone); (b) real
project meshes for the lounge rug, the chairs, the bar stools, the hanging globes and the planter planting, sat on
the floor or hung from the ceiling by their own bounds, not a guessed pivot; (c) the glazing gets a framed read:
sill channel, head channel, a transom at mid height, mullion caps and a warm cove inside the sill; (d) the arch gets
a ridge wash, downlights and a finer rib rhythm; (e) the truss gets gusset plates at its nodes; (f) the bar is
upgraded: fluted front, marble top with a nosing, mirror back, lit glass shelves, varied glassware, a tap tower,
an ice well, and globe pendants; (g) the lounge gets its real sofa and armchairs, table decor and a floor lamp; (h) the
towers' portals get steel entry plates, jambs, a header band and a lit exit sign, and the name plaque a frame and
a lit backing. No people, no brands.

Units are centimetres, z up. Run in the live editor (PC session only):
    py "Scripts/wonder_skybridges.py"
Log: wonder_skybridges.txt next to this script.
"""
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

P = "wsbx_"
FOLDER = "City/Wonders/SkyBridges"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# Real project meshes on main (all verified under unreal/Content on this branch), for the pieces that read best as
# a real object rather than a primitive. Their own bounds place them, so no pivot is guessed.
MESH_RUG = "/Game/Floors89/V2/SM_F89V2_rug_round"
MESH_GLOBE = "/Game/Floors89/V2/SM_F89V2_globe_pendant"
MESH_SOFA = "/Game/FurnitureHQ/kt_furn_sofa_lounge/kt_furn_sofa_lounge/StaticMeshes/kt_furn_sofa_lounge"
MESH_ARMCHAIR = "/Game/FurnitureHQ/kt_furn_armchair_lounge/StaticMeshes/kt_furn_armchair_lounge"
MESH_STOOL = "/Game/FurnitureHQ/bsl_floor9/SM_f9_stool_back"
MESH_SHRUB = "/Game/Exterior/Props/SM_ext_shrub"

G = CP.G

# ------------------------------------------------------------------ the bridge section (cm, local to the deck)
HW = 450.0                 # half width of the tube (9 m across inside)
FLOOR_T = 30.0             # deck slab
TRUSS_H = 190.0            # steel truss depth under the deck
SIDE_H = 250.0             # glass side wall top (above the deck)
ARCH_H = 290.0             # elliptical arch rise above the side walls
TOP_H = SIDE_H + 8.0 + ARCH_H    # 548: the crown of the glass at the ridge
BAY = 260.0                # mullion spacing along the bridge
ARCH_SEGS = 12             # glass facets round the arch

# ------------------------------------------------------------------ pair search
MAX_BRIDGES = 5
MIN_BRIDGES = 3
MIN_BASE_GAP = 1200.0       # the plan gap between the towers' bounds must leave a corridor to check
MAX_BASE_GAP = 9000.0
MIN_LAT = 2200.0           # lateral overlap of the two towers at the bridge line
MIN_GAP = 2500.0           # facing walls at bridge height: 25 m ...
MAX_GAP = 6000.0           # ... to 60 m
MAX_SPAN = 9000.0          # the widest span still accepted when towers set back with height (see choose_pairs)
MIN_TOWER_H = 12000.0      # both towers taller than 120 m
PROBE_Z0, PROBE_Z1, PROBE_STEP = -185.0, 545.0, 40.0   # wall probes through the whole bridge section
EMBED = 30.0              # the tube ends run this far into each tower, so no gap can open at any height

TOWER_PREFIXES = ("towx_", "hqk_", "bldk_", "entx_")

NAMES = ("AURORA WALK", "HALCYON SPAN", "SOLSTICE LINK", "MERIDIAN CROSSING", "VANTAGE WAY")

# Existing project materials only (all verified under unreal/Content on this branch); no new materials needed.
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
    """Stable 0..1 hash (FNV-1a), so every run makes the same choices for the same pair."""
    h = 2166136261
    for ch in text:
        h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    return h / 0xFFFFFFFF


# ------------------------------------------------------------------ instancing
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
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    for m_ in comp.get_materials():                                   # flag ISM use, or Map Check warns
        if m_ is not None:
            mel.set_base_material_usage(m_.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


_BB = {}


def mesh_bounds(sm):
    """The static mesh's local bounding box (cached); a path is loaded once."""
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
    """Queues instances by (part, mesh, material); flush turns each queue into one ISM actor."""

    def __init__(self):
        self.q = {}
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
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) "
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
        names = {}
        for (key, mesh, mname), (mat, ts) in self.q.items():
            names[key] = names.get(key, 0) + 1
            label = key if names[key] == 1 else f"{key}_{mname}"
            ism_actor(label, mesh, mat, ts, shadow=not ("Glass" in mname or "Glow" in mname))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} ISM actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}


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
def block_patterns():
    out = {}
    for b in CP.blocks():
        forms = sorted({b.lower(), b.lower().replace("-", ""), b.lower().replace("-", "_")})
        out[b] = [re.compile(r"(?<![a-z0-9])" + re.escape(f) + r"(?![a-z0-9])") for f in forms]
    return out


def scan_towers():
    """One entry per city_plan block that carries a tower: every part's world bounds, the union box and the labels.
    trust_traces: city_towers' towx_ meshes are the facade itself and have collision; building_kit's entx_/hqk_/
    bldk_ outer skin actors have no collision, so for those the facade comes from the parts present at that height."""
    pats = block_patterns()
    groups = {}
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(TOWER_PREFIXES):
            continue
        low = label.lower()
        block = None
        for b, ps in pats.items():
            if any(p.search(low) for p in ps):
                block = b
                break
        if block is None:            # e.g. towx_beacons (instanced across the whole city)
            continue
        try:
            org, ext = a.get_actor_bounds(False)
        except Exception as ex:      # noqa: BLE001
            log(f"tower scan: bounds failed for {label}: {ex}")
            continue
        box = (org.x - ext.x, org.x + ext.x, org.y - ext.y, org.y + ext.y, org.z - ext.z, org.z + ext.z)
        g = groups.setdefault(block, {"parts": [], "labels": set()})
        g["parts"].append((label, box))
        g["labels"].add(label)
    towers = []
    for block in sorted(groups):
        g = groups[block]
        box = (min(p[1][0] for p in g["parts"]), max(p[1][1] for p in g["parts"]),
               min(p[1][2] for p in g["parts"]), max(p[1][3] for p in g["parts"]),
               min(p[1][4] for p in g["parts"]), max(p[1][5] for p in g["parts"]))
        towers.append({"block": block, "box": box, "labels": g["labels"], "parts": g["parts"],
                       "trust_traces": any(lab.startswith("towx_") for lab in g["labels"])})
    return towers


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


def tower_wall(clear, tower, z, axis, lower, gx, gy, ignore):
    """The tower's outermost wall at height z: the outer edge of every part present at z (its facade), refined by a
    line trace for the generated towx_ towers, whose skin has collision. lower: the tower on the lower side."""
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


def probe_at(clear, axis, left, right, deck, ignore):
    """Walls of the two towers over the whole bridge section at this deck height:
    (facade gap, wall_lo, wall_hi, (left spread, right spread), lateral centre) or None."""
    l_lo, l_hi = tower_lateral(left, deck, axis)
    r_lo, r_hi = tower_lateral(right, deck, axis)
    ov0, ov1 = max(l_lo, r_lo), min(l_hi, r_hi)
    if ov1 - ov0 < 1100.0:
        return None            # the two towers do not overlap enough across the bridge at this height
    lat = (ov0 + ov1) / 2.0
    if axis == "x":
        gx, gy = (left["box"][1] + right["box"][0]) / 2.0, lat
    else:
        gx, gy = lat, (left["box"][3] + right["box"][1]) / 2.0
    wls, wrs = [], []
    dz = PROBE_Z0
    while dz <= PROBE_Z1 + 0.1:
        z = deck + dz
        for t in (left, right):
            lo, hi = tower_lateral(t, z, axis)
            if not (lo + 50.0 <= lat - HW and lat + HW <= hi - 50.0):
                return None      # the tube's full width would not land on this tower at this height
        wls.append(tower_wall(clear, left, z, axis, True, gx, gy, ignore))
        wrs.append(tower_wall(clear, right, z, axis, False, gx, gy, ignore))
        dz += PROBE_STEP
    lf, rf = max(wls), min(wrs)
    return rf - lf, lf - EMBED, rf + EMBED, (max(wls) - min(wls), max(wrs) - min(wrs)), lat


def probe_pair(clear, cand):
    """Wall positions at bridge height from real traces. None when the pair can never carry a bridge; a dict with
    `strict` True when the walls at bridge height are the 25 to 60 m the job asks for. It tries the 60, 67.5 and
    75 percent heights and keeps the first one inside 25-60 m, else the tightest span."""
    base_gap, axis, left, right, lat0, lat1 = cand
    lat = (lat0 + lat1) / 2.0
    lb, rb = left["box"], right["box"]
    gx, gy = ((lb[1] + rb[0]) / 2.0, lat) if axis == "x" else (lat, (lb[3] + rb[1]) / 2.0)
    gz = clear.ground(gx, gy, z_top=G + 500.0)
    if gz is None or not (G - 100.0 <= gz <= G + 100.0):
        gz = G
    h_lo = lb[5] - gz
    h_hi = rb[5] - gz
    if h_lo <= MIN_TOWER_H or h_hi <= MIN_TOWER_H:
        return None
    ignore = own_actors()
    base = 0.60 + 0.15 * hash01(left["block"] + "|" + right["block"])
    best = None
    for frac in (base, 0.60, 0.675, 0.75):
        deck = gz + frac * min(h_lo, h_hi)
        got = probe_at(clear, axis, left, right, deck, ignore)
        if got is None:
            continue
        gap, wall_lo, wall_hi, spread, lat = got
        if gap < MIN_GAP or gap > MAX_SPAN:
            continue       # too narrow to fit the tube, or long enough that it is no longer a neighbouring pair
        cand_ = {"axis": axis, "left": left, "right": right, "lat": lat, "ground": gz, "deck": deck,
                 "wall_lo": wall_lo, "wall_hi": wall_hi, "gap": gap, "frac": frac, "h_lo": h_lo, "h_hi": h_hi,
                 "base_gap": base_gap, "strict": gap <= MAX_GAP, "spread": spread}
        if cand_["strict"]:
            return cand_
        if best is None or gap < best["gap"]:
            best = cand_
    return best


def boxes_overlap(a, b, margin=0.0):
    return (a[0] - margin < b[1] and b[0] - margin < a[1] and a[2] - margin < b[3] and b[2] - margin < a[3]
            and a[4] < b[5] and b[4] < a[5])


def choose_pairs(clear, towers, allow_wide=False):
    """Best non-overlapping tower pairs. Strict pass: walls 25-60 m apart at bridge height. With allow_wide (only
    when the strict pass finds fewer than MIN_BRIDGES) a pair whose plan gaps are 25-60 m counts too, even when the
    towers set back with height: the span at bridge height is then longer than the gap at the street."""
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
                cands.append(probed)
    cands.sort(key=lambda c: (not c["strict"], abs(c["gap"] - 4200.0), -min(c["h_lo"], c["h_hi"]),
                              c["left"]["block"], c["right"]["block"]))
    chosen = []
    used = set()
    boxes = []
    for c in cands:
        if len(chosen) >= MAX_BRIDGES:
            break
        if c["left"]["block"] in used or c["right"]["block"] in used:
            continue
        box = (c["wall_lo"] - 100.0, c["wall_hi"] + 100.0,
               c["lat"] - HW - 100.0, c["lat"] + HW + 100.0, c["deck"] - TRUSS_H - 60.0, c["deck"] + TOP_H + 60.0)
        if c["axis"] == "y":
            box = (c["lat"] - HW - 100.0, c["lat"] + HW + 100.0,
                   c["wall_lo"] - 100.0, c["wall_hi"] + 100.0, c["deck"] - TRUSS_H - 60.0, c["deck"] + TOP_H + 60.0)
        if any(boxes_overlap(box, other) for other in boxes):
            continue
        chosen.append(c)
        used.add(c["left"]["block"])
        used.add(c["right"]["block"])
        boxes.append(box)
    return chosen


# ------------------------------------------------------------------ interior furniture
def lounge_chair(g, M, lx, ly, face, mat):
    """A real lounge armchair (project mesh, faces +x) turned by `face`, with a drink table beside it."""
    c = g.sub(lx, ly, face)
    c.mesh("armchair", MESH_ARMCHAIR, [mat], 0.0, 0.0, 2.0, 0.0, 1.0, "floor")
    ty = 40.0 if ly >= 0.0 else -40.0          # the table goes on the outside of the pair, never between them
    c.cyl("chair_table_base", M["steel"], -16.0, ty, 2.0, 4.0, 15.0)
    c.cyl("chair_table_stem", M["steel"], -16.0, ty, 4.0, 50.0, 2.0)
    c.cyl("chair_table_top", M["marble"], -16.0, ty, 50.0, 53.0, 15.0)
    c.cyl("chair_drink_base", M["steel"], -16.0, ty, 53.0, 54.0, 5.0)
    c.cyl("chair_drink", M["glass"], -16.0, ty, 54.0, 64.0, 3.5)


def side_table(g, M, lx, ly, h=55.0, r=28.0):
    g.cyl("table_base", M["dark"], lx, ly, 2.0, 5.0, r * 0.7)
    g.cyl("table_stem", M["steel"], lx, ly, 5.0, h - 4.0, 3.0)
    g.cyl("table_collar", M["steel"], lx, ly, h - 6.0, h - 4.0, 5.0)
    g.cyl("table_top", M["marble"], lx, ly, h - 4.0, h, r)
    g.cyl("table_candle_base", M["black"], lx, ly, h, h + 1.0, 5.0)
    g.cyl("table_candle", M["glow"], lx, ly, h + 1.0, h + 8.0, 3.0)


def sofa_group(g, M):
    """A real three-seat sofa facing the tube's centre, a coffee table in front of it, on a round rug."""
    g.mesh("rug", MESH_RUG, [M["green"]], 16.0, 0.0, 2.0, 0.0, 1.0, "floor")
    # kt_furn_sofa_lounge: 210 x 90 x 90, pivot at the floor, its seat faces +y at yaw 0, so -90 faces this frame +x
    g.mesh("sofa", MESH_SOFA, [M["fabric"]], 0.0, 0.0, 2.0, -90.0, 1.0, "floor")
    # coffee table: marble top, dark apron, four legs, a low shelf and a styled top
    g.slab("coffee_table", M["marble"], 90.0, 148.0, -70.0, 70.0, 36.0, 40.0)
    g.slab("coffee_table_apron", M["dark"], 96.0, 142.0, -64.0, 64.0, 30.0, 36.0)
    for sx in (98.0, 138.0):
        for sy in (-60.0, 60.0):
            g.slab("coffee_table_leg", M["steel"], sx - 2.0, sx + 2.0, sy - 2.0, sy + 2.0, 2.0, 30.0)
    g.slab("coffee_table_shelf", M["dark"], 96.0, 142.0, -58.0, 58.0, 12.0, 15.0)
    g.slab("coffee_book", M["green"], 104.0, 126.0, -40.0, 4.0, 40.0, 44.0)
    g.slab("coffee_book2", M["quartz"], 106.0, 122.0, -34.0, -2.0, 44.0, 47.0)
    g.cyl("coffee_bowl", M["quartz"], 132.0, 36.0, 40.0, 48.0, 10.0)
    g.cyl("coffee_candle", M["glow"], 132.0, 36.0, 48.0, 54.0, 3.0)
    # a floor lamp at the end of the sofa
    g.cyl("lamp_base", M["dark"], -78.0, 132.0, 2.0, 6.0, 18.0)
    g.cyl("lamp_stem", M["steel"], -78.0, 132.0, 6.0, 150.0, 2.0)
    g.cyl("lamp_glow", M["glow"], -78.0, 132.0, 150.0, 152.0, 12.0)
    g.cyl("lamp_shade", M["fabric"], -78.0, 132.0, 152.0, 182.0, 16.0)


def stool(g, M, lx, ly):
    """A real bar stool (project mesh) on the deck."""
    g.mesh("stool", MESH_STOOL, [M["leather"]], lx, ly, 2.0, 0.0, 1.0, "floor")


def planter(g, M, lx, ly, w=90.0, d=60.0, h=52.0):
    """A limestone planter with a steel cap, dark soil and real shrubs."""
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


def pendant(g, M, lx, ly, z_top):
    """A paper globe on a cord, hung from the track by its top."""
    g.mesh("pendant", MESH_GLOBE, None, lx, ly, z_top, 0.0, 0.55, "top")


def bar_fitout(g, M, length, side):
    """A marble-topped bar with a fluted lit front, back bar, glassware, taps, stools and globe pendants."""
    x0, x1 = -length / 2.0, length / 2.0
    y_front = side * (HW - 200.0)      # the customer side
    y_back = side * (HW - 130.0)       # toward the glass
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
    for k in range(4):
        fx = x0 + 12.0 + k * (length - 24.0) / 3.0
        g.slab("bar_footrail_bracket", M["steel"], fx - 2.0, fx + 2.0,
               min(y_front, y_front - side * 26.0), max(y_front, y_front - side * 26.0), 23.0, 25.0)
    # back bar against the glass: cabinet, top, mirror, lit shelves, bottles and glassware
    g.slab("backbar_cabinet", M["dark"], x0, x1, side * (HW - 80.0), side * (HW - 52.0), 2.0, 92.0)
    g.slab("backbar_top", M["marble"], x0 - 2.0, x1 + 2.0, side * (HW - 86.0), side * (HW - 46.0), 92.0, 98.0)
    g.slab("backbar_mirror", M["glass_dark"], x0 + 2.0, x1 - 2.0, side * (HW - 60.0), side * (HW - 57.0),
           98.0, 182.0)
    g.slab("backbar_panel", M["black"], x0, x1, side * (HW - 56.0), side * (HW - 53.0), 98.0, 184.0)
    for zs in (128.0, 176.0):
        g.slab("backbar_shelf", M["steel"], x0, x1, side * (HW - 76.0), side * (HW - 60.0), zs, zs + 3.0)
        g.slab("backbar_led", M["strip"], x0, x1, side * (HW - 74.0), side * (HW - 72.0), zs - 1.5, zs - 0.5)
        for k in range(max(3, int(length / 90.0))):
            bx = x0 + 20.0 + k * (length - 40.0) / max(1, int(length / 90.0) - 1)
            key = ("glass", "green", "glass_dark")[(k + int(zs)) % 3]
            g.cyl("bottle", M[key], bx, side * (HW - 68.0), zs + 3.0, zs + 30.0, 3.4)
            g.cyl("bottle_neck", M[key], bx, side * (HW - 68.0), zs + 30.0, zs + 39.0, 1.3)
            if k % 2 == 0:
                g.cyl("glassware", M["glass"], bx + 12.0, side * (HW - 66.0), zs + 3.0, zs + 15.0, 2.6)
    # taps and an ice well on the bar top
    for tx in (x0 + 70.0, 0.0, x1 - 70.0):
        g.cyl("tap_base", M["steel"], tx, y_front + side * 30.0, 108.0, 112.0, 4.0)
        g.cyl("tap_column", M["steel"], tx, y_front + side * 30.0, 112.0, 132.0, 2.0)
        g.box("tap_handle", M["dark"], tx, y_front + side * 30.0, 138.0, 3.0, 3.0, 14.0, pitch=25.0)
    iw0, iw1 = sorted((y_front + side * 22.0, y_front + side * 52.0))
    g.slab("ice_well", M["black"], 46.0, 114.0, iw0 + 4.0, iw1 - 4.0, 108.2, 108.5)
    for yy0, yy1 in ((iw0, iw0 + 4.0), (iw1 - 4.0, iw1)):
        g.slab("ice_well_rim", M["steel"], 40.0, 120.0, yy0, yy1, 108.0, 108.6)
    for xx0, xx1 in ((40.0, 46.0), (114.0, 120.0)):
        g.slab("ice_well_rim", M["steel"], xx0, xx1, iw0 + 4.0, iw1 - 4.0, 108.0, 108.6)
    # a light track over the bar, hung from the arch, carrying the pendants and their stools
    y_track = (y_front + y_back) / 2.0
    arch_z = SIDE_H + 8.0 + ARCH_H * math.sqrt(max(0.0, 1.0 - (y_track / HW) ** 2))
    g.slab("bar_light_track", M["steel"], x0, x1, y_track - 3.0, y_track + 3.0, 296.0, 300.0)
    n_st = max(2, int(length / 170.0))
    for k in range(n_st + 1):
        rx = x0 + 20.0 + k * (length - 40.0) / max(1, n_st)
        g.cyl("bar_track_rod", M["steel"], rx, y_track, 300.0, arch_z, 1.2)
    for k in range(n_st):
        stool(g, M, x0 + 30.0 + k * (length - 60.0) / max(1, n_st - 1), y_front - side * 60.0)
    n_pd = max(2, int(length / 240.0))
    for k in range(n_pd):
        pendant(g, M, x0 + 20.0 + k * (length - 40.0) / max(1, n_pd - 1), y_track, 296.0)


# ------------------------------------------------------------------ one bridge
def build_bridge(b, M, pair, name, idx):
    axis = pair["axis"]
    yaw = 0.0 if axis == "x" else 90.0
    wall_lo, wall_hi = pair["wall_lo"], pair["wall_hi"]
    span = wall_hi - wall_lo
    f = Frame(b, wall_lo, pair["lat"], pair["deck"], yaw)
    n_bays = max(2, int(round(span / BAY)))
    bay = span / n_bays

    # ---- deck: slab, edge beams, paving with joints, threshold plates at the walls
    f.slab("floor_slab", M["concrete"], 0.0, span, -HW + 20.0, HW - 20.0, -FLOOR_T, 0.0)
    for s in (-1.0, 1.0):
        f.slab("edge_beam", M["dark"], 0.0, span, s * (HW - 20.0), s * HW, -50.0, 0.0)
    f.slab("paving", M["stone"], 40.0, span - 40.0, -HW + 12.0, HW - 12.0, -2.0, 2.0)
    for i in range(1, int((span - 80.0) / 250.0) + 1):
        x = 40.0 + i * 250.0
        if x < span - 44.0:
            f.slab("paving_joint", M["dark"], x - 0.5, x + 0.5, -HW + 12.0, HW - 12.0, 1.6, 2.4)
    for s in (-1.0, 1.0):
        f.slab("paving_joint", M["dark"], 40.0, span - 40.0, s * (HW - 14.0), s * (HW - 12.0), 1.6, 2.4)
    f.slab("threshold", M["dark"], 0.0, 40.0, -HW + 12.0, HW - 12.0, -2.0, 2.2)
    f.slab("threshold", M["dark"], span - 40.0, span, -HW + 12.0, HW - 12.0, -2.0, 2.2)
    for x0, x1 in ((4.0, 36.0), (span - 36.0, span - 4.0)):
        f.slab("entry_plate", M["steel"], x0, x1, -HW + 12.0, HW - 12.0, 2.2, 2.6)

    # ---- deck edge: stone fascia, a black reveal, a soffit band under the lip
    for s in (-1.0, 1.0):
        f.slab("deck_fascia", M["stone_light"], 0.0, span, s * HW, s * (HW + 4.0), -48.0, 0.0)
        f.slab("deck_reveal", M["black"], 0.0, span, s * (HW + 4.0), s * (HW + 7.0), -40.0, -8.0)
        f.slab("soffit_band", M["dark"], 20.0, span - 20.0, s * (HW - 34.0), s * (HW - 14.0), -60.0, -52.0)

    # ---- side walls: stone sill with a warm cove, two glass bands, a steel transom, mullion caps
    zt = (14.0 + SIDE_H) / 2.0
    for s in (-1.0, 1.0):
        f.slab("sill", M["stone_light"], 0.0, span, s * (HW - 12.0), s * HW, 0.0, 8.0)
        f.slab("sill_trim", M["dark"], 0.0, span, s * (HW - 12.0), s * (HW - 4.0), 8.0, 14.0)
        f.slab("sill_cove", M["glow"], 8.0, span - 8.0, s * (HW - 13.0), s * (HW - 12.0), 2.4, 3.2)
        f.slab("midrail", M["steel"], 0.0, span, s * (HW - 10.0), s * (HW - 2.0), SIDE_H, SIDE_H + 8.0)
        f.slab("eave", M["steel"], 0.0, span, s * (HW - 2.0), s * (HW + 2.0), SIDE_H, SIDE_H + 12.0)
        f.slab("transom", M["dark"], 0.0, span, s * (HW - 8.0), s * (HW - 2.0), zt - 3.0, zt + 3.0)
        for i in range(n_bays):
            f.slab("side_glass", M["glass"], i * bay + 4.0, (i + 1) * bay - 4.0,
                   s * (HW - 6.0), s * (HW - 3.0), 14.0, zt - 3.0)
            f.slab("side_glass_up", M["skylight"], i * bay + 4.0, (i + 1) * bay - 4.0,
                   s * (HW - 6.0), s * (HW - 3.0), zt + 3.0, SIDE_H)
        for i in range(n_bays + 1):
            x = i * bay
            f.slab("mullion", M["steel"], max(0.0, x - 4.0), min(span, x + 4.0),
                   s * (HW - 10.0), s * (HW - 2.0), 14.0, SIDE_H)
            f.slab("mullion_cap", M["black"], max(0.0, x - 2.0), min(span, x + 2.0),
                   s * (HW - 12.0), s * (HW - 10.0), 14.0, SIDE_H)

    # ---- the glass arch: 12 elliptical facets, long ribs at the joints, transverse ribs every 2 bays
    for seg in range(ARCH_SEGS):
        a0 = math.pi * seg / ARCH_SEGS
        a1 = math.pi * (seg + 1) / ARCH_SEGS
        am = (a0 + a1) / 2.0
        chord = math.hypot(HW * (math.cos(a1) - math.cos(a0)), ARCH_H * (math.sin(a1) - math.sin(a0)))
        y = HW * math.cos(am)
        z = SIDE_H + 8.0 + ARCH_H * math.sin(am)
        roll = math.degrees(am) - 90.0
        for i in range(n_bays):
            f.box("arch_glass", M["glass"], (i + 0.5) * bay, y, z, bay - 8.0, chord - 3.0, 2.0,
                  roll=roll)
        ry = (HW + 4.0) * math.cos(am)
        rz = SIDE_H + 8.0 + (ARCH_H + 4.0) * math.sin(am)
        for i in range(0, n_bays + 1):
            f.box("arch_rib", M["steel"], i * bay, ry, rz, 8.0, chord, 3.0, roll=roll)
    for k in range(ARCH_SEGS + 1):
        a = math.pi * k / ARCH_SEGS
        y = (HW + 7.0) * math.cos(a)
        z = SIDE_H + 8.0 + (ARCH_H + 7.0) * math.sin(a)
        f.box("arch_spine", M["steel"], span / 2.0, y, z, span, 8.0, 10.0, roll=math.degrees(a) - 90.0)
    f.slab("ridge_cap", M["steel"], 0.0, span, -6.0, 6.0, TOP_H + 12.0, TOP_H + 19.0)
    f.slab("ridge_glow", M["glow"], 8.0, span - 8.0, -3.0, 3.0, TOP_H - 6.0, TOP_H - 2.0)
    for sy in (-1.0, 1.0):
        f.slab("ridge_wash", M["strip"], 8.0, span - 8.0, sy * 18.0, sy * 15.0, TOP_H - 9.0, TOP_H - 7.0)
    for i in range(0, n_bays, 2):
        x = (i + 0.5) * bay
        f.cyl("downlight_trim", M["dark"], x, 0.0, TOP_H - 16.0, TOP_H - 10.0, 7.0)
        f.cyl("downlight", M["glow"], x, 0.0, TOP_H - 18.0, TOP_H - 16.0, 5.0)

    # ---- portals: a dark frame flush inside each tower wall, with a warm edge line
    for end in (0.0, span):
        xa, xb = (end + 4.0, end + 20.0) if end == 0.0 else (end - 20.0, end - 4.0)
        for s in (-1.0, 1.0):
            f.slab("portal_post", M["dark"], xa, xb, s * (HW - 20.0), s * (HW - 8.0), 0.0, SIDE_H)
        for seg in range(ARCH_SEGS):
            a0 = math.pi * seg / ARCH_SEGS
            a1 = math.pi * (seg + 1) / ARCH_SEGS
            am = (a0 + a1) / 2.0
            chord = math.hypot(HW * (math.cos(a1) - math.cos(a0)),
                               ARCH_H * (math.sin(a1) - math.sin(a0)))
            y = HW * math.cos(am)
            z = SIDE_H + 8.0 + ARCH_H * math.sin(am)
            roll = math.degrees(am) - 90.0
            f.box("portal_arch", M["dark"], (xa + xb) / 2.0, y, z, abs(xb - xa), chord, 8.0, roll=roll)
            xi0, xi1 = (end + 18.0, end + 22.0) if end == 0.0 else (end - 22.0, end - 18.0)
            f.box("portal_glow", M["glow"], (xi0 + xi1) / 2.0, y, z, 4.0, chord - 4.0, 4.0, roll=roll)
        # jambs, push plates, a header band and a lit exit sign over each door
        for s in (-1.0, 1.0):
            f.slab("portal_jamb", M["steel"], xa, xb, s * (HW - 8.0), s * (HW - 4.0), 0.0, SIDE_H - 8.0)
        f.slab("portal_header", M["dark"], xa, xb, -HW + 8.0, HW - 8.0, SIDE_H - 8.0, SIDE_H)
        f.slab("portal_sign", M["glow_white"], (xa + xb) / 2.0 - 22.0, (xa + xb) / 2.0 + 22.0,
               -10.0, 10.0, SIDE_H + 1.0, SIDE_H + 15.0)

    # ---- the steel truss under the deck: panels of two bays, alternating diagonals
    nodes = list(range(0, n_bays + 1, 2))
    if nodes[-1] != n_bays:
        nodes.append(n_bays)
    for s in (-1.0, 1.0):
        f.slab("truss_chord", M["steel"], 0.0, span, s * (HW - 38.0), s * (HW - 18.0),
               -TRUSS_H, -TRUSS_H + 30.0)
        for i in nodes:
            x = min(span - 9.0, max(9.0, i * bay))
            f.slab("truss_post", M["steel"], x - 9.0, x + 9.0, s * (HW - 34.0), s * (HW - 16.0),
                   -TRUSS_H + 30.0, -50.0)
            f.slab("truss_gusset", M["dark"], x - 14.0, x + 14.0, s * (HW - 42.0), s * (HW - 38.0),
                   -TRUSS_H + 24.0, -TRUSS_H + 46.0)
        rise = TRUSS_H - 80.0
        for k in range(len(nodes) - 1):
            run = (nodes[k + 1] - nodes[k]) * bay
            pitch = math.degrees(math.atan2(rise, run))
            ln = math.hypot(run, rise)
            cx = min(span - ln / 2.0, max(ln / 2.0, (nodes[k] + nodes[k + 1]) / 2.0 * bay))
            f.box("truss_diag", M["steel"], cx, s * (HW - 26.0),
                  -TRUSS_H + 30.0 + rise / 2.0, ln, 14.0, 14.0, pitch=(1.0 if k % 2 == 0 else -1.0) * pitch)
        f.slab("truss_glow", M["glow"], 8.0, span - 8.0, s * (HW - 20.0), s * (HW - 17.0),
               -TRUSS_H + 10.0, -TRUSS_H + 14.0)
    for i in range(n_bays + 1):
        x = min(span - 7.0, max(7.0, i * bay))
        f.slab("cross_beam", M["steel"], x - 7.0, x + 7.0, -HW + 38.0, HW - 38.0, -70.0, -FLOOR_T)
        if i % 2 == 0:
            f.slab("cross_brace", M["steel"], x - 7.0, x + 7.0, -HW + 38.0, HW - 38.0,
                   -TRUSS_H + 10.0, -TRUSS_H + 24.0)

    # ---- warm lines along the deck edge
    for s in (-1.0, 1.0):
        f.slab("edge_glow", M["glow"], 44.0, span - 44.0, s * (HW - 50.0), s * (HW - 46.0), 1.6, 6.0)

    # ---- the lounge bar
    side = 1.0 if hash01(name) < 0.5 else -1.0
    bar_len = min(700.0, span * 0.34)
    bar_fitout(f.sub(span / 2.0, 0.0, 0.0), M, bar_len, side)
    lounge_side = -side
    face = side * 90.0
    n_groups = 2 if span < 3500.0 else (3 if span < 6000.0 else 4)
    for k in range(n_groups):
        gx = span * (0.18 + 0.64 * k / max(1, n_groups - 1))
        g = f.sub(gx, lounge_side * (HW - 165.0), face)
        if k % 2 == 0:
            sofa_group(g, M)
        else:
            for s in (-1.0, 1.0):
                lounge_chair(g, M, 6.0, s * 86.0, 0.0, M["leather"] if s > 0 else M["fabric"])
            side_table(g, M, 6.0, 0.0)
    for ex in (190.0, span - 190.0):
        for py in (-HW + 90.0, HW - 90.0):
            planter(f, M, ex, py)
    ax0, ax1 = span / 2.0 - 250.0, span / 2.0 + 250.0
    for z0, z1 in ((300.0, 310.0), (350.0, 360.0)):
        f.slab("name_frame", M["dark"], ax0, ax1, side * (HW - 106.0), side * (HW - 102.0), z0, z1)
    for x0, x1 in ((ax0, ax0 + 10.0), (ax1 - 10.0, ax1)):
        f.slab("name_frame", M["dark"], x0, x1, side * (HW - 106.0), side * (HW - 102.0), 310.0, 350.0)
    f.slab("name_back", M["glow"], ax0 + 10.0, ax1 - 10.0, side * (HW - 105.5), side * (HW - 104.5), 310.0, 350.0)
    tx, ty = f.w(span / 2.0, side * (HW - 108.0))
    text_actor(f"name_{idx}", name, tx, ty, pair["deck"] + 330.0, f.yaw - 90.0 * side, 34.0,
               unreal.Color(r=255, g=232, b=196, a=255))
    count("bridge")
    count("bay", n_bays)
    log(f"bridge {name}: {pair['left']['block']} to {pair['right']['block']} ({axis}), span {span / 100.0:.1f} m, "
        f"deck z {pair['deck']:.0f} ({pair['frac'] * 100.0:.0f}% of the shorter tower), walls "
        f"{wall_lo:.0f}..{wall_hi:.0f} (facade gap {pair['gap'] / 100.0:.1f} m, probe spread "
        f"{pair['spread'][0]:.0f}/{pair['spread'][1]:.0f} cm), {n_bays} bays")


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
    log(f"materials: {len(out)} existing project materials loaded, no new ones")
    return out


def corridor_box(pair):
    """The clear-air corridor strictly between the two towers' bounds, through the bridge's height."""
    axis, lat = pair["axis"], pair["lat"]
    lo, hi = pair["left"]["box"], pair["right"]["box"]
    if axis == "x":
        return (lo[1] + 300.0, hi[0] - 300.0, lat - HW - 100.0, lat + HW + 100.0,
                pair["deck"] - TRUSS_H - 60.0, pair["deck"] + TOP_H + 60.0)
    return (lat - HW - 100.0, lat + HW + 100.0, lo[3] + 300.0, hi[1] - 300.0,
            pair["deck"] - TRUSS_H - 60.0, pair["deck"] + TOP_H + 60.0)


def run():
    gone = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            gone += 1
    log(f"removed {gone} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    towers = scan_towers()
    tall = 0
    for t in towers:
        h = t["box"][5] - G
        if h >= MIN_TOWER_H:
            tall += 1
    log(f"towers found: {len(towers)} in the downtown grid ({tall} taller than {MIN_TOWER_H / 100.0:.0f} m)")

    pairs = choose_pairs(clear, towers)
    if len(pairs) < MIN_BRIDGES:
        log(f"strict pair search found {len(pairs)} (job wants {MIN_BRIDGES} to {MAX_BRIDGES}): retrying with the "
            f"25-60 m measured at the street, because these towers set back with height")
        pairs = choose_pairs(clear, towers, allow_wide=True)
    if len(pairs) < MIN_BRIDGES:
        log(f"only {len(pairs)} bridge pairs qualify (job wants {MIN_BRIDGES} to {MAX_BRIDGES})")
    if not pairs:
        log("no tower pair qualifies: nothing built")
        return

    M = load_materials()
    b = Batch()
    built = 0
    for i, pair in enumerate(pairs):
        name = NAMES[i % len(NAMES)]
        cb = corridor_box(pair)
        if not clear.is_clear(cb[0], cb[1], cb[2], cb[3], cb[4], cb[5],
                              what=f"bridge {name} ({pair['left']['block']}-{pair['right']['block']})"):
            continue
        build_bridge(b, M, pair, name, i)
        clear.claim(pair["wall_lo"] - 100.0, pair["wall_hi"] + 100.0,
                    pair["lat"] - HW - 100.0, pair["lat"] + HW + 100.0,
                    pair["deck"] - TRUSS_H - 60.0, pair["deck"] + TOP_H + 60.0)
        mid = (pair["wall_lo"] + pair["wall_hi"]) / 2.0
        for k in range(4):
            along = mid + (1.0 if k % 2 else -1.0) * min(600.0, pair["gap"] * 0.2)
            across = (1.0 if k // 2 else -1.0) * (HW - 200.0)
            x, y = (along, pair["lat"] + across) if pair["axis"] == "x" else (pair["lat"] + across, along)
            point_light(f"light_{i}_{k}", x, y, pair["deck"] + 330.0, 1600.0, 1200.0)
        for k in range(2):
            across = (1.0 if k else -1.0) * (HW - 220.0)
            x, y = (mid, pair["lat"] + across) if pair["axis"] == "x" else (pair["lat"] + across, mid)
            point_light(f"light_{i}_low{k}", x, y, pair["deck"] + 150.0, 900.0, 900.0)
        built += 1
    b.flush()
    log(f"built {built} sky bridges, {COUNT.get('instances', 0)} instanced pieces, {COUNT.get('light', 0)} lights")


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
    unreal.log("WONDERSKYBRIDGES " + " | ".join(L)[-1500:])


main()
