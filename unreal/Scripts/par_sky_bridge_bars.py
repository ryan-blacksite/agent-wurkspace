"""Job 1027, par_sky_bridge_bars: sky bridge bars between the downtown towers.

SWARM.md job 1027, word for word:
"Sky bridge bars: glass bridges between towers with bars and lounge seating in the middle"

What it builds and where (label prefix psbbx_, folder City/Paradise/SkyBridgeBars,
materials in /Game/City/Paradise/SkyBridgeBars):
- Up to three enclosed flat-roofed glass sky bridges between neighbouring downtown towers already
  standing in the level (towx_ generated towers, hqk_/bldk_ real buildings, entx_ enterable towers,
  grouped by city_plan block). A pair qualifies when both towers are over 100 m tall and their facing
  facades at bridge height are about 26 to 62 m apart (strict pass); the deck sits at 60 to 75 percent
  of the shorter tower. If fewer than three strict pairs exist, a logged fallback accepts pairs whose
  plan gap at the street is 26 to 62 m even when the towers set back with height (the same fallback
  job 327 uses). No tower is built, moved or edited; Ryan's tower is never touched (it is outside the
  downtown grid and a protected area to city_clear anyway).
- The middle of each bridge is the bar lounge (the point of this job, distinct from job 327's
  side bars and job 642's wall bars): a central island bar along the bridge axis with a fluted front
  on both faces, marble top, footrails, tap towers, bottles, glassware and globe pendants hung over
  it; three stools at each long side; a two-seat sofa on each side facing the island across a rug,
  with side tables; lounge chair pairs with side tables and rugs at both ends of the island facing
  it; stone planters with shrubs at the four corners of the middle zone. Walkways run round the
  island to dark steel portals flush in each tower wall.
- Structure: stone deck slab and paving on steel edge girders with cross beams and side diagonals
  under the deck, a low stone sill, framed glass side walls with mullions and a steel head beam,
  a glazed flat roof on longitudinal beams and rafters, warm emissive edge lines and a few warm
  shadowless point lights per bridge. Invented names only, no people, no brands, no browns (soil is
  black stone, cushions are cream and teal).
- Towers are found at run time from the actors already in the level. Facade positions come from the
  tower parts present at bridge height, refined by line traces for towx_ towers (whose skin has
  collision), the proven job 327 method; the tube ends embed into each wall so no gap can open.
- Additions only: the only actors destroyed are this job's own psbbx_ ones at the start (idempotent
  re-run). Every bridge corridor is checked with city_clear.Clearance before anything is placed and
  claimed after; a blocked corridor (an earlier job's bridge or pool, say) is skipped and logged.
  New materials are made fresh in this job's own folder; ones from an earlier run are reused as they
  stand. Nothing existing is moved, hidden, re-materialed or removed.

Units are centimetres, z up. Run in the live editor (PC session only):
    py "Scripts/par_sky_bridge_bars.py"
Log: par_sky_bridge_bars.txt next to this script.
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
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "psbbx_"
FOLDER = "City/Paradise/SkyBridgeBars"
ASSETS = "/Game/City/Paradise/SkyBridgeBars"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

G = CP.G

# ------------------------------------------------------------------ bridge section (cm, local to the deck top)
HW = 450.0                 # half width of the tube (9 m across outside)
FLOOR_T = 30.0             # deck slab thickness
GIRDER_BOT = -170.0        # underside of the edge girders below the deck
SILL_T = 40.0              # stone sill height above the paving
GLASS_T = 275.0            # top of the side glass
HEAD_T = 295.0             # top of the steel head beam
ROOF_T = 310.0             # top of the roof rafters
BAY = 260.0                # mullion / rafter spacing along the bridge
EMBED = 40.0               # tube ends run this far into each tower wall

MAX_BRIDGES = 3
MIN_BRIDGES = 3
MIN_BASE_GAP = 2000.0
MAX_BASE_GAP = 9000.0
MIN_LAT = 2200.0           # plan lateral overlap of the two towers
MIN_GAP = 2600.0           # facing facades at bridge height: 26 m ...
MAX_GAP = 6200.0           # ... to 62 m
MAX_SPAN = 9000.0          # widest span accepted by the fallback pass
MIN_TOWER_H = 10000.0      # both towers taller than 100 m
PROBE_OFFS = (-170.0, -85.0, 0.0, 85.0, 170.0, 295.0)

TOWER_PREFIXES = ("towx_", "hqk_", "bldk_", "entx_")

NAMES = ("AERIE BAR", "HALCYON SPAN BAR", "STRATOS SKY BAR")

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


# ------------------------------------------------------------------ own materials (this job's folder only)
def _mat_asset(name):
    path = f"{ASSETS}/{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        m = unreal.load_asset(path)
        if m is not None:
            return m, True
    m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    return m, False


def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    """Flat PBR material. An existing one from an earlier run is reused as it stands."""
    m, existed = _mat_asset(name)
    if existed:
        return m
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def make_glass(name, rgb, lo, hi, rough=0.03):
    """Two-sided translucent glass, Fresnel-weighted opacity (the house recipe)."""
    m, existed = _mat_asset(name)
    if existed:
        return m
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    for prop, val in (("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                      ("screen_space_reflections", False), ("allow_front_layer_translucency", False)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {name}: {prop} not set ({e})")
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    a = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    a.set_editor_property("r", float(lo))
    b = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    b.set_editor_property("r", float(hi))
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    mel.connect_material_expressions(a, "", lerp, "A")
    mel.connect_material_expressions(b, "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", MP.MP_OPACITY)
    for val, prop, y in ((rough, MP.MP_ROUGHNESS, 200), (0.0, MP.MP_METALLIC, 300), (0.9, MP.MP_SPECULAR, 100)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, y)
        k.set_editor_property("r", float(val))
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def build_materials():
    specs = {
        "paving": ("M_Psbbx_Paving", (0.55, 0.54, 0.52), 0.62, 0.0, None),
        "stone_light": ("M_Psbbx_Limestone", (0.78, 0.77, 0.74), 0.42, 0.0, None),
        "concrete": ("M_Psbbx_Concrete", (0.62, 0.62, 0.60), 0.70, 0.0, None),
        "steel": ("M_Psbbx_BrushedSteel", (0.56, 0.56, 0.58), 0.30, 1.0, None),
        "dark": ("M_Psbbx_DarkMetal", (0.040, 0.040, 0.045), 0.38, 0.85, None),
        "black": ("M_Psbbx_MatteBlack", (0.014, 0.014, 0.016), 0.50, 0.30, None),
        "marble": ("M_Psbbx_WhiteMarble", (0.82, 0.82, 0.80), 0.25, 0.0, None),
        "fabric": ("M_Psbbx_CreamFabric", (0.78, 0.76, 0.72), 0.90, 0.0, None),
        "teal": ("M_Psbbx_TealLinen", (0.05, 0.32, 0.34), 0.90, 0.0, None),
        "leather": ("M_Psbbx_BlackLeather", (0.08, 0.08, 0.09), 0.55, 0.0, None),
        "rug": ("M_Psbbx_RugTeal", (0.04, 0.22, 0.24), 0.95, 0.0, None),
        "soil": ("M_Psbbx_BlackStone", (0.030, 0.030, 0.030), 0.95, 0.0, None),
        "leaf": ("M_Psbbx_LeafA", (0.08, 0.28, 0.10), 0.80, 0.0, None),
        "leaf2": ("M_Psbbx_LeafB", (0.12, 0.36, 0.13), 0.80, 0.0, None),
        "glow": ("M_Psbbx_GlowWarm", (1.00, 0.62, 0.30), 0.40, 0.0, 3.2),
        "glow_white": ("M_Psbbx_GlowWhite", (0.95, 0.92, 0.85), 0.40, 0.0, 2.0),
        "bottle_green": ("M_Psbbx_BottleGreen", (0.05, 0.20, 0.08), 0.15, 0.0, 0.3),
        "bottle_blue": ("M_Psbbx_BottleBlue", (0.06, 0.15, 0.30), 0.15, 0.0, 0.3),
        "bottle_clear": ("M_Psbbx_BottleClear", (0.55, 0.60, 0.60), 0.10, 0.0, 0.2),
    }
    out = {}
    for key, (name, rgb, rough, metal, emit) in specs.items():
        out[key] = make_mat(name, rgb, rough, metal, emit)
    out["glass"] = make_glass("M_Psbbx_Glass", (0.55, 0.65, 0.65), 0.10, 0.72)
    log(f"materials: {len(out)} in {ASSETS} (this job's own)")
    return out


# ------------------------------------------------------------------ instancing (job 327's Batch, adapted)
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


# ------------------------------------------------------------------ towers already in the level
def block_patterns():
    out = {}
    for b in CP.blocks():
        forms = sorted({b.lower(), b.lower().replace("-", ""), b.lower().replace("-", "_")})
        out[b] = [re.compile(r"(?<![a-z0-9])" + re.escape(f) + r"(?![a-z0-9])") for f in forms]
    return out


def scan_towers():
    """One entry per city_plan block carrying a tower: every part's world bounds, the union box and labels."""
    pats = block_patterns()
    groups = {}
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(TOWER_PREFIXES) or label.startswith(P):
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
            org, ext = a.get_actor_bounds(False)
        except Exception as ex:  # noqa: BLE001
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
    """The tower's outermost wall at height z from its parts present there, refined by a line trace for
    the generated towx_ towers, whose skin has collision."""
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
    (facade gap, wall_lo, wall_hi, lateral centre) or None when the tube would not land on both."""
    l_lo, l_hi = tower_lateral(left, deck, axis)
    r_lo, r_hi = tower_lateral(right, deck, axis)
    ov0, ov1 = max(l_lo, r_lo), min(l_hi, r_hi)
    if ov1 - ov0 < 2.0 * HW + 200.0:
        return None
    lat = (ov0 + ov1) / 2.0
    if axis == "x":
        gx, gy = (left["box"][1] + right["box"][0]) / 2.0, lat
    else:
        gx, gy = lat, (left["box"][3] + right["box"][1]) / 2.0
    wls, wrs = [], []
    for dz in PROBE_OFFS:
        z = deck + dz
        for t in (left, right):
            lo, hi = tower_lateral(t, z, axis)
            if not (lo + 50.0 <= lat - HW and lat + HW <= hi - 50.0):
                return None
        wls.append(tower_wall(clear, left, z, axis, True, gx, gy, ignore))
        wrs.append(tower_wall(clear, right, z, axis, False, gx, gy, ignore))
    lf, rf = max(wls), min(wrs)
    return rf - lf, lf - EMBED, rf + EMBED, lat


def probe_pair(clear, cand):
    """Wall positions at bridge height. Strict when the facades are 26 to 62 m apart there; the caller
    may still accept the tightest wider span on the logged fallback pass."""
    base_gap, axis, left, right, lat0, lat1 = cand
    lat = (lat0 + lat1) / 2.0
    lb, rb = left["box"], right["box"]
    gx, gy = ((lb[1] + rb[0]) / 2.0, lat) if axis == "x" else (lat, (lb[3] + rb[1]) / 2.0)
    gz = clear.ground(gx, gy, z_top=G + 500.0)
    if gz is None or not (G - 100.0 <= gz <= G + 100.0):
        gz = G
    h_lo, h_hi = lb[5] - gz, rb[5] - gz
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
        gap, wall_lo, wall_hi, lat_c = got
        if gap < MIN_GAP or gap > MAX_SPAN:
            continue
        cand_ = {"axis": axis, "left": left, "right": right, "lat": lat_c, "ground": gz, "deck": deck,
                "wall_lo": wall_lo, "wall_hi": wall_hi, "gap": gap, "frac": frac,
                "h_lo": h_lo, "h_hi": h_hi, "base_gap": base_gap, "strict": gap <= MAX_GAP}
        if cand_["strict"]:
            return cand_
        if best is None or gap < best["gap"]:
            best = cand_
    return best


def boxes_overlap(a, b):
    return (a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]
            and a[4] < b[5] and b[4] < a[5])


def corridor_box(pair):
    """The clear-air corridor strictly between the two towers' bounds, through the bridge's height."""
    axis, lat = pair["axis"], pair["lat"]
    lo, hi = pair["left"]["box"], pair["right"]["box"]
    if axis == "x":
        return (lo[1] + 300.0, hi[0] - 300.0, lat - HW - 100.0, lat + HW + 100.0,
                pair["deck"] + GIRDER_BOT - 60.0, pair["deck"] + ROOF_T + 60.0)
    return (lat - HW - 100.0, lat + HW + 100.0, lo[3] + 300.0, hi[1] - 300.0,
            pair["deck"] + GIRDER_BOT - 60.0, pair["deck"] + ROOF_T + 60.0)


def choose_pairs(clear, towers, allow_wide=False):
    """Best non-overlapping tower pairs, no block used twice. Strict pass: facades 26 to 62 m apart at
    bridge height. With allow_wide (only when the strict pass finds fewer than MIN_BRIDGES) a pair
    whose plan gap at the street is 26 to 62 m counts too, even when the towers set back with height."""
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
    cands.sort(key=lambda c: (not c["strict"], abs(c["gap"] - 4400.0), -min(c["h_lo"], c["h_hi"]),
                              c["left"]["block"], c["right"]["block"]))
    chosen, used, boxes = [], set(), []
    for c in cands:
        if len(chosen) >= MAX_BRIDGES:
            break
        if c["left"]["block"] in used or c["right"]["block"] in used:
            continue
        box = (c["wall_lo"] - 100.0, c["wall_hi"] + 100.0,
               c["lat"] - HW - 100.0, c["lat"] + HW + 100.0, c["deck"] + GIRDER_BOT - 60.0, c["deck"] + ROOF_T + 60.0)
        if c["axis"] == "y":
            box = (c["lat"] - HW - 100.0, c["lat"] + HW + 100.0,
                   c["wall_lo"] - 100.0, c["wall_hi"] + 100.0, c["deck"] + GIRDER_BOT - 60.0, c["deck"] + ROOF_T + 60.0)
        if any(boxes_overlap(box, other) for other in boxes):
            continue
        chosen.append(c)
        used.add(c["left"]["block"])
        used.add(c["right"]["block"])
        boxes.append(box)
    return chosen


# ------------------------------------------------------------------ middle-zone furniture (built in bridge-local cm)
def stool(f, M, lx, ly, side):
    """A bar stool on the deck facing the island: the side away from the island carries its back."""
    f.cyl("stool_base", M["steel"], lx, ly, 2.0, 9.0, 19.0)
    f.cyl("stool_stem", M["steel"], lx, ly, 9.0, 74.0, 3.0)
    f.cyl("stool_footring", M["dark"], lx, ly, 30.0, 33.0, 14.0)
    f.cyl("stool_seat", M["leather"], lx, ly, 74.0, 84.0, 21.0)
    f.box("stool_back", M["dark"], lx, ly + side * 20.0, 96.0, 36.0, 5.0, 24.0)


def side_table(f, M, lx, ly):
    f.cyl("stable_base", M["dark"], lx, ly, 2.0, 6.0, 18.0)
    f.cyl("stable_stem", M["steel"], lx, ly, 6.0, 52.0, 3.0)
    f.cyl("stable_top", M["marble"], lx, ly, 52.0, 56.0, 26.0)
    f.cyl("stable_drink", M["bottle_clear"], lx, ly, 56.0, 66.0, 3.2)


def sofa(f, M, lx, ly, side):
    """A two-seat sofa facing the island (side +1 sits on the +y side facing -y, and the reverse):
    cream base and cushions, teal throw pillows, dark feet."""
    g = f.sub(lx, ly, -90.0 * side)     # local +x faces the island; local y runs along the bridge
    g.box("sofa_base", M["fabric"], -4.0, 0.0, 30.0, 88.0, 222.0, 32.0)
    g.box("sofa_back", M["fabric"], -40.0, 0.0, 74.0, 18.0, 222.0, 62.0)
    for s in (-1.0, 1.0):
        g.box("sofa_foot", M["dark"], -34.0, s * 98.0, 8.0, 10.0, 10.0, 14.0)
        g.box("sofa_foot", M["dark"], 26.0, s * 98.0, 8.0, 10.0, 10.0, 14.0)
        g.box("sofa_arm", M["fabric"], -4.0, s * 104.0, 44.0, 88.0, 16.0, 58.0)
        g.box("sofa_seat", M["fabric"], 2.0, s * 53.0, 52.0, 74.0, 98.0, 14.0)
        g.box("sofa_backcushion", M["teal"], -28.0, s * 53.0, 78.0, 16.0, 82.0, 38.0)
        g.box("sofa_pillow", M["teal"], -16.0, s * 78.0, 62.0, 22.0, 34.0, 34.0, yaw=s * 12.0)


def armchair(f, M, lx, ly, face_yaw):
    """A lounge armchair facing along the bridge (face_yaw 0 toward the island end, 180 away)."""
    g = f.sub(lx, ly, face_yaw)
    g.box("chair_base", M["leather"], -2.0, 0.0, 28.0, 80.0, 92.0, 30.0)
    g.box("chair_back", M["leather"], -36.0, 0.0, 72.0, 16.0, 92.0, 60.0)
    for s in (-1.0, 1.0):
        g.box("chair_foot", M["dark"], -30.0, s * 38.0, 7.0, 9.0, 9.0, 12.0)
        g.box("chair_foot", M["dark"], 24.0, s * 38.0, 7.0, 9.0, 9.0, 12.0)
        g.box("chair_arm", M["leather"], -2.0, s * 42.0, 42.0, 80.0, 14.0, 52.0)
    g.box("chair_seat", M["fabric"], 0.0, 0.0, 50.0, 68.0, 66.0, 13.0)
    g.box("chair_cushion", M["teal"], -26.0, 0.0, 76.0, 14.0, 60.0, 36.0)


def planter(f, M, lx, ly):
    f.slab("planter_body", M["stone_light"], lx - 55.0, lx + 55.0, ly - 35.0, ly + 35.0, 2.0, 48.0)
    f.slab("planter_cap", M["steel"], lx - 58.0, lx + 58.0, ly - 38.0, ly + 38.0, 48.0, 51.0)
    f.slab("planter_soil", M["soil"], lx - 48.0, lx + 48.0, ly - 28.0, ly + 28.0, 51.0, 54.0)
    for i, dx in enumerate((-32.0, 0.0, 32.0)):
        f.ell("planter_shrub", M["leaf"] if i % 2 else M["leaf2"], lx + dx, ly, 76.0, 30.0, 26.0, 34.0)


def island_bar(f, M, cx, bar_len):
    """The central island bar: fluted on both faces, marble top, footrails, taps, bottles, pendants."""
    x0, x1 = cx - bar_len / 2.0, cx + bar_len / 2.0
    f.slab("bar_kick", M["black"], x0 + 14.0, x1 - 14.0, -48.0, 48.0, 2.0, 12.0)
    f.slab("bar_body", M["dark"], x0, x1, -58.0, 58.0, 12.0, 104.0)
    n_f = max(8, int(bar_len / 18.0))
    for k in range(n_f):
        fx = x0 + 6.0 + k * (bar_len - 12.0) / max(1, n_f - 1)
        for s in (-1.0, 1.0):
            f.slab("bar_flute", M["steel"], fx - 2.5, fx + 2.5, s * 58.0, s * 62.0, 16.0, 98.0)
    for s in (-1.0, 1.0):
        f.slab("bar_glow", M["glow"], x0 + 8.0, x1 - 8.0, s * 62.0, s * 63.0, 30.0, 34.0)
        f.slab("bar_footrail", M["steel"], x0 + 10.0, x1 - 10.0, s * 90.0, s * 96.0, 27.0, 31.0)
        for bx in (x0 + 40.0, cx - bar_len * 0.25, cx, cx + bar_len * 0.25, x1 - 40.0):
            f.slab("bar_rail_bracket", M["steel"], bx - 2.0, bx + 2.0,
                   min(s * 62.0, s * 93.0), max(s * 62.0, s * 93.0), 28.0, 30.0)
    f.slab("bar_top", M["marble"], x0 - 8.0, x1 + 8.0, -70.0, 70.0, 104.0, 112.0)
    f.slab("bar_nosing", M["marble"], x0 - 8.0, x1 + 8.0, -70.0, -64.0, 112.0, 113.0)
    f.slab("bar_nosing", M["marble"], x0 - 8.0, x1 + 8.0, 64.0, 70.0, 112.0, 113.0)
    # ice well and dressing on the top
    f.slab("ice_well", M["black"], cx + 90.0, cx + 240.0, -30.0, 30.0, 112.0, 112.6)
    for yy in (-34.0, 30.0):
        f.slab("ice_rim", M["steel"], cx + 84.0, cx + 246.0, yy, yy + 4.0, 112.0, 112.8)
    for xx in (cx + 84.0, cx + 242.0):
        f.slab("ice_rim", M["steel"], xx, xx + 4.0, -34.0, 34.0, 112.0, 112.8)
    for tx in (cx - bar_len * 0.30, cx, cx + bar_len * 0.30):
        f.cyl("tap_base", M["steel"], tx, 0.0, 112.0, 117.0, 5.0)
        f.cyl("tap_column", M["steel"], tx, 0.0, 117.0, 140.0, 2.2)
        f.box("tap_handle", M["dark"], tx, 0.0, 147.0, 3.0, 3.0, 14.0, pitch=25.0)
    bottle_mats = (M["bottle_green"], M["bottle_blue"], M["bottle_clear"])
    nb = max(6, int(bar_len / 110.0))
    for k in range(nb):
        bx = x0 + 50.0 + k * (bar_len - 100.0) / max(1, nb - 1)
        for s in (-1.0, 1.0):
            by = s * 42.0
            f.cyl("bottle", bottle_mats[(k + (1 if s > 0 else 0)) % 3], bx, by, 112.0, 139.0, 3.4)
            f.cyl("bottle_neck", bottle_mats[(k + (1 if s > 0 else 0)) % 3], bx, by, 139.0, 148.0, 1.3)
            if k % 2 == 0:
                f.cyl("glassware", M["bottle_clear"], bx + 14.0, by - s * 16.0, 112.0, 123.0, 2.6)
    f.cyl("shaker", M["steel"], cx - bar_len * 0.18, -38.0, 112.0, 128.0, 4.0)
    for mx in (x0 + 26.0, x1 - 26.0):
        f.box("menu_card", M["glow_white"], mx, 0.0, 122.0, 2.0, 26.0, 20.0, pitch=18.0)
    # stools at both long sides, facing the island
    for s in (-1.0, 1.0):
        for sxf in (-0.30, 0.0, 0.30):
            stool(f, M, cx + sxf * bar_len, s * 150.0, s)
    # globe pendants hung from the roof beam over the island
    for pxf in (-0.30, 0.0, 0.30):
        px = cx + pxf * bar_len
        f.cyl("pendant_rod", M["dark"], px, 0.0, 212.0, HEAD_T, 1.3)
        f.ell("pendant_globe", M["glow"], px, 0.0, 195.0, 17.0, 17.0, 17.0)


# ------------------------------------------------------------------ one bridge
def build_bridge(b, M, pair, name, idx):
    axis = pair["axis"]
    yaw = 0.0 if axis == "x" else 90.0
    wall_lo, wall_hi = pair["wall_lo"], pair["wall_hi"]
    span = wall_hi - wall_lo
    f = Frame(b, wall_lo, pair["lat"], pair["deck"], yaw)
    n_bays = max(4, int(round(span / BAY)))
    bay = span / n_bays
    cx = span / 2.0
    bar_len = min(1300.0, max(850.0, span * 0.34))

    # ---- deck: slab, paving with joints, threshold and entry plates at the walls
    f.slab("floor_slab", M["concrete"], 0.0, span, -HW + 20.0, HW - 20.0, -FLOOR_T, 0.0)
    f.slab("paving", M["paving"], 40.0, span - 40.0, -HW + 12.0, HW - 12.0, 0.0, 2.0)
    for i in range(1, int((span - 80.0) / 250.0) + 1):
        x = 40.0 + i * 250.0
        if x < span - 44.0:
            f.slab("paving_joint", M["dark"], x - 0.5, x + 0.5, -HW + 12.0, HW - 12.0, 2.0, 2.4)
    for s in (-1.0, 1.0):
        f.slab("threshold", M["dark"], 0.0, 40.0, -HW + 12.0, HW - 12.0, 0.0, 2.4)
        f.slab("threshold", M["dark"], span - 40.0, span, -HW + 12.0, HW - 12.0, 0.0, 2.4)
        f.slab("entry_plate", M["steel"], 4.0, 36.0, -HW + 12.0, HW - 12.0, 2.4, 2.8)
        f.slab("entry_plate", M["steel"], span - 36.0, span - 4.0, -HW + 12.0, HW - 12.0, 2.4, 2.8)
        f.slab("edge_glow", M["glow"], 60.0, span - 60.0, s * (HW - 56.0), s * (HW - 52.0), 2.0, 5.0)

    # ---- under deck: edge girders, cross beams at the bay lines, side diagonals
    for s in (-1.0, 1.0):
        f.slab("edge_girder", M["steel"], 0.0, span, s * (HW - 48.0), s * (HW - 16.0), GIRDER_BOT, -FLOOR_T)
        f.slab("girder_glow", M["glow"], 10.0, span - 10.0, s * (HW - 18.0), s * (HW - 15.0),
               GIRDER_BOT + 12.0, GIRDER_BOT + 16.0)
    for i in range(n_bays + 1):
        x = min(span - 7.0, max(7.0, i * bay))
        f.slab("cross_beam", M["steel"], x - 7.0, x + 7.0, -HW + 48.0, HW - 48.0, -150.0, -FLOOR_T)
        f.slab("cross_brace", M["steel"], x - 7.0, x + 7.0, -HW + 48.0, HW - 48.0, GIRDER_BOT + 10.0, GIRDER_BOT + 24.0)
    rise = 100.0
    for s in (-1.0, 1.0):
        for i in range(n_bays):
            pitch = math.degrees(math.atan2(rise, bay))
            ln = math.hypot(bay, rise)
            ccx = min(span - ln / 2.0, max(ln / 2.0, (i + 0.5) * bay))
            f.box("girder_diag", M["steel"], ccx, s * (HW - 32.0), GIRDER_BOT + 30.0 + rise / 2.0,
                  ln, 12.0, 12.0, pitch=(1.0 if i % 2 == 0 else -1.0) * pitch)

    # ---- side walls: stone sill with a warm cove, framed glass, mullions, steel head beam
    for s in (-1.0, 1.0):
        f.slab("sill", M["stone_light"], 0.0, span, s * (HW - 14.0), s * HW, 0.0, SILL_T)
        f.slab("sill_trim", M["dark"], 0.0, span, s * (HW - 14.0), s * (HW - 6.0), SILL_T, SILL_T + 6.0)
        f.slab("sill_cove", M["glow"], 8.0, span - 8.0, s * (HW - 16.0), s * (HW - 14.0), 30.0, 33.0)
        f.slab("head_beam", M["steel"], 0.0, span, s * (HW - 12.0), s * (HW + 2.0), GLASS_T, HEAD_T)
        for i in range(n_bays):
            f.slab("side_glass", M["glass"], i * bay + 4.0, (i + 1) * bay - 4.0,
                   s * (HW - 7.0), s * (HW - 4.0), SILL_T + 6.0, GLASS_T)
        for i in range(n_bays + 1):
            x = i * bay
            f.slab("mullion", M["steel"], max(0.0, x - 5.0), min(span, x + 5.0),
                   s * (HW - 11.0), s * (HW - 3.0), SILL_T + 6.0, GLASS_T)
            f.slab("mullion_cap", M["black"], max(0.0, x - 2.5), min(span, x + 2.5),
                   s * (HW - 13.0), s * (HW - 11.0), SILL_T + 6.0, GLASS_T)

    # ---- glazed flat roof: longitudinal beams, rafters at the bay lines, glass panels between
    for ly in (-HW + 6.0, 0.0, HW - 6.0):
        f.slab("roof_beam", M["steel"], 0.0, span, ly - 6.0, ly + 6.0, HEAD_T, ROOF_T)
    for i in range(n_bays + 1):
        x = i * bay
        f.slab("rafter", M["steel"], max(0.0, x - 5.0), min(span, x + 5.0), -HW, HW, HEAD_T, ROOF_T - 4.0)
    for i in range(n_bays):
        f.slab("roof_glass", M["glass"], i * bay + 5.0, (i + 1) * bay - 5.0, -HW + 4.0, HW - 4.0,
               HEAD_T + 1.0, HEAD_T + 4.0)
    f.slab("roof_glow", M["glow"], 8.0, span - 8.0, -2.0, 2.0, HEAD_T - 6.0, HEAD_T - 3.0)

    # ---- portals: dark steel frames set in from each tower wall, with a lit strip
    for end in (0.0, span):
        xa, xb = (end + 150.0, end + 180.0) if end == 0.0 else (end - 180.0, end - 150.0)
        mxx = (xa + xb) / 2.0
        for s in (-1.0, 1.0):
            f.slab("portal_post", M["dark"], xa, xb, s * (HW - 96.0), s * (HW - 64.0), 0.0, HEAD_T)
            f.slab("portal_jamb", M["steel"], xa, xb, s * (HW - 64.0), s * (HW - 52.0), 0.0, HEAD_T - 8.0)
        f.slab("portal_header", M["dark"], xa, xb, -HW + 52.0, HW - 52.0, GLASS_T, HEAD_T)
        f.slab("portal_glow", M["glow"], xa, xb, -HW + 52.0, HW - 52.0, GLASS_T - 8.0, GLASS_T - 5.0)
        xi0, xi1 = (end + 180.0, end + 184.0) if end == 0.0 else (end - 184.0, end - 180.0)
        f.slab("portal_line", M["glow_white"], xi0, xi1, -HW + 60.0, HW - 60.0, 200.0, 206.0)
        f.slab("portal_sign", M["glow_white"], mxx - 24.0, mxx + 24.0, -11.0, 11.0, HEAD_T + 2.0, HEAD_T + 16.0)

    # ---- the middle: island bar, sofas facing it, chair pairs at its ends, corner planters
    island_bar(f, M, cx, bar_len)
    for s in (-1.0, 1.0):
        f.slab("sofa_rug", M["rug"], cx - 190.0, cx + 190.0, s * 300.0 - 110.0, s * 300.0 + 110.0, 2.0, 2.7)
        sofa(f, M, cx, s * 300.0, s)
        side_table(f, M, cx - 185.0, s * 300.0)
        side_table(f, M, cx + 185.0, s * 300.0)
    for e in (-1.0, 1.0):
        ex = cx + e * (bar_len / 2.0 + 230.0)
        f.slab("chair_rug", M["rug"], ex - 120.0, ex + 120.0, -300.0, 300.0, 2.0, 2.7)
        face = 180.0 if e > 0 else 0.0        # chairs at both ends look back at the island
        armchair(f, M, ex, 150.0, face)
        armchair(f, M, ex, -150.0, face)
        side_table(f, M, ex, 0.0)
        for s in (-1.0, 1.0):
            planter(f, M, ex + e * 60.0, s * (HW - 105.0))
    # name panel and text on the +y wall over the middle zone
    f.slab("name_back", M["dark"], cx - 280.0, cx + 280.0, HW - 26.0, HW - 16.0, 196.0, 246.0)
    f.slab("name_glow", M["glow"], cx - 270.0, cx + 270.0, HW - 17.0, HW - 16.0, 200.0, 242.0)
    tx, ty = f.w(cx, HW - 34.0)
    text_actor(f"name_{idx}", name, tx, ty, pair["deck"] + 221.0, f.yaw - 90.0, 36.0,
               unreal.Color(r=255, g=232, b=196, a=255))
    count("bridge")
    count("bay", n_bays)
    log(f"bridge {name}: {pair['left']['block']} to {pair['right']['block']} ({axis}), span {span / 100.0:.1f} m, "
        f"deck z {pair['deck']:.0f} ({pair['frac'] * 100.0:.0f}% of the shorter tower), facades "
        f"{wall_lo:.0f}..{wall_hi:.0f} (gap {pair['gap'] / 100.0:.1f} m), {n_bays} bays, "
        f"island bar {bar_len / 100.0:.1f} m at mid-span")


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
    """Build this job's own materials first (so a failure stops the run before anything is touched)."""
    return build_materials()


def run():
    M = load_materials()
    gone = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            gone += 1
    log(f"removed {gone} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    towers = scan_towers()
    tall = sum(1 for t in towers if t["box"][5] - G >= MIN_TOWER_H)
    log(f"towers found: {len(towers)} in the downtown grid ({tall} taller than {MIN_TOWER_H / 100.0:.0f} m)")

    pairs = choose_pairs(clear, towers)
    if len(pairs) < MIN_BRIDGES:
        log(f"strict pair search found {len(pairs)} (job wants up to {MAX_BRIDGES}): retrying with the "
            f"26-62 m measured at the street, because these towers set back with height")
        pairs = choose_pairs(clear, towers, allow_wide=True)
    if not pairs:
        log("no tower pair qualifies: nothing built")
        return

    b = Batch()
    built = 0
    for i, pair in enumerate(pairs):
        name = NAMES[i % len(NAMES)]
        cb = corridor_box(pair)
        if cb[0] >= cb[1] or cb[2] >= cb[3]:
            log(f"skip bridge {name}: no clear corridor between the tower bounds")
            continue
        if not clear.is_clear(cb[0], cb[1], cb[2], cb[3], cb[4], cb[5],
                              what=f"bridge {name} ({pair['left']['block']}-{pair['right']['block']})"):
            continue
        build_bridge(b, M, pair, name, i)
        clear.claim(pair["wall_lo"] - 100.0, pair["wall_hi"] + 100.0,
                    pair["lat"] - HW - 100.0, pair["lat"] + HW + 100.0,
                    pair["deck"] + GIRDER_BOT - 60.0, pair["deck"] + ROOF_T + 60.0)
        span = pair["wall_hi"] - pair["wall_lo"]
        mid = pair["wall_lo"] + span / 2.0
        half_bar = min(1300.0, max(850.0, span * 0.34)) / 2.0
        for k, along in enumerate((mid, mid - half_bar - 230.0, mid + half_bar + 230.0)):
            # along is the world coordinate along the bridge axis (x for x-axis pairs, y otherwise)
            if pair["axis"] == "x":
                x, y = along, pair["lat"]
            else:
                x, y = pair["lat"], along
            point_light(f"light_{i}_{k}", x, y, pair["deck"] + (225.0 if k == 0 else 205.0),
                        1700.0 if k == 0 else 1100.0, 1150.0)
        built += 1
    b.flush()
    log(f"built {built} sky bridge bars, {COUNT.get('instances', 0)} instanced pieces, "
        f"{COUNT.get('light', 0)} lights, {COUNT.get('text', 0)} name texts")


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
    unreal.log("SKYBRIDGEBARS " + " | ".join(L)[-1500:])


main()
