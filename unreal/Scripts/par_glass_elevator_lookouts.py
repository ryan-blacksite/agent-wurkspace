"""par_glass_elevator_lookouts: glass elevator lookouts (job 1052).

SWARM.md job table, row 1052, word for word:
"| 1052 | `par_glass_elevator_lookouts` | Glass elevator lookouts: outdoor glass lifts up tower faces to lookout bars | `pgelx_` | `City/Paradise/GlassLookouts` |  | open |"

What it builds (label prefix pgelx_, folder City/Paradise/GlassLookouts, own
materials under /Game/City/Paradise/GlassLookouts, engine shapes only): up to
three outdoor glass elevators, each running up one flat tower face from a
ground-level boarding lobby to a lookout bar deck high on the same face.
- Tower search: the same downtown blocks job 393 (par_observation_decks) and
  job 943 (par_glass_sky_decks) dress -- towx_ generated towers first, then
  hqk_/bldk_/entx_ real buildings -- grouped by city_plan block. Ryan's tower
  is never a candidate (Clearance's protected area covers it) and the landmark
  supertall on district_plan.OBS_TOWER_BLOCK is skipped (job 62 crowned it).
  One elevator per tower, at most three.
- Each face is probed the way par_glass_sky_decks does: horizontal traces from
  outside the tower at five heights through the deck section and five points
  across the deck width (for real buildings whose skin has no collision, the
  outermost part present at that height). A spot qualifies only when every
  probe hits that tower's own actors and the wall spread over all twenty-five
  probes is at most 60 cm, so the shaft meets one flat piece of facade. The
  shaft below is checked too: probes at two lower heights across the shaft
  width must land on the same tower within 80 cm of the deck wall plane, so
  the shaft never crosses a wider podium or a neighbour. The whole shaft (from
  60 cm off the wall face to the shaft front), the lobby and the deck corridor
  are checked with city_clear.Clearance(own_prefix="pgelx_") before anything
  is queued. A wall segment another job already dressed, or a neighbour tower
  in the way, rejects the spot, logged.
- Each site: a glass boarding lobby at the tower base (glass walls, canopy
  with a lit invented name, queue rails, planters); a glass shaft up the face
  (full-height corner posts, ring beams every 6 m, glass panels, two guide
  rails, a glass cabin parked at the top station with a bench and a lit
  strip, a cable up to a machine housing); and a lookout bar deck at the top
  (pavers over a dark sub-slab, deep fascia with a glow line and the lit
  invented name, glass balustrade, a bar against the wall with lit bottle
  shelves and three stools, an entry portal from the shaft, two chaise
  loungers facing the view, lounge chairs, planters). Warm shadowless point
  lights (lobby, cabin, bar, view). Cabins stand still; the PC animates later.
- Additions only. Destroys only its own pgelx_ actors at the start (re-running
  is safe). Removes: nothing. Hides: nothing. Instanced: one ISM actor per
  part and material. No people, no real brands. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_glass_elevator_lookouts.py"
Log: par_glass_elevator_lookouts.txt next to this script.
Model: Muse Spark 1.3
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
import district_plan as DP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pgelx_"
FOLDER = "City/Paradise/GlassLookouts"
ASSETS = "/Game/City/Paradise/GlassLookouts"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

G = CP.G

# ------------------------------------------------------------------ site size (cm, local: +x out from the wall, +y along it)
SHAFT_BACK = 100.0     # shaft back glass plane off the wall face
SHAFT_FRONT = 360.0    # shaft front glass plane off the wall face
SHAFT_HW = 170.0       # shaft half width (3.4 m cabs)
SEG = 600.0            # shaft ring/panel segment height
LOB_D0, LOB_D1 = 100.0, 620.0   # lobby depth off the wall
LOB_HW = 300.0         # lobby half width
LOB_H = 340.0          # lobby wall height
DECK_PROTRUDE = 700.0  # deck tip off the wall face
DECK_EMBED = 100.0     # deck slab runs this far back into the wall face
DECK_HW = 500.0        # deck half width (10 m decks)
RAIL_H = 110.0
MIN_TOWER_H = 10000.0  # tall towers only (100 m+)
MIN_DECK_H = 4000.0    # lookout bars at least 40 m up
MAX_SITES = 3
MIN_SITES = 2
SPREAD_MAX = 60.0      # deck probes must agree within this (one flat facade)
SHAFT_TOL = 80.0       # lower shaft probes must meet the same wall plane within this
PROBE_DZ = (-320.0, -120.0, 0.0, 120.0, 310.0)
PROBE_LAT = (-420.0, -210.0, 0.0, 210.0, 420.0)
SHAFT_LAT = (-230.0, -115.0, 0.0, 115.0, 230.0)
FRACS = (0.62, 0.58, 0.66, 0.54, 0.70)
FACES = ((1, 0), (0, 1), (0, -1), (-1, 0))   # bay side first
MAX_LIGHTS = 12

NAMES = ("SKYLIFT", "CLOUDLIFT", "HIGHLINE")

TOWER_PREFIXES = ("towx_", "hqk_", "bldk_", "entx_")

L = []
COUNT = {}
LIGHTS = [0]
SHRUB_OK = [False]


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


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
        raise RuntimeError("mesh for %s did not load" % label)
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    for _m in comp.get_materials():                                  # flag ISM use, or Map Check warns
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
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

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, s=1.0):
        self._add(key, sm, mat, xform(x, y, z, yaw, 0.0, 0.0, s, s, s))

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if abs(sx) < 0.4 or abs(sy) < 0.4 or abs(sz) < 0.4:
            if self.warned < 20:
                log("WARNING: degenerate box %s at (%.0f,%.0f,%.0f) %.1fx%.1fx%.1f, skipped"
                    % (key, x, y, z, sx, sy, sz))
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
        names = {}
        used = set()
        for (key, mesh, mname), (mat, ts) in self.q.items():
            names[key] = names.get(key, 0) + 1
            safe = re.sub(r"[^A-Za-z0-9_]", "_", mname)
            label = key if names[key] == 1 else "%s_%s" % (key, safe)
            base, n = label, 2
            while label in used:
                label = "%s_%d" % (base, n)
                n += 1
            used.add(label)
            ism_actor(label, mesh, mat, ts, shadow=("Glow" not in mesh and "glow" not in mname.lower()))
        n = sum(len(ts) for _m, ts in self.q.values())
        log("instanced %d pieces in %d ISM actors" % (n, len(self.q)))
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +x out from the tower wall, +y along the facade, oz an absolute z."""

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


# ------------------------------------------------------------------ materials (all our own, under ASSETS)
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None, two_sided=False):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log("  note: %s: used_with_instanced_static_meshes not set (%s)" % (name, e))
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    try:
        m.set_editor_property("two_sided", bool(two_sided))
    except Exception as e:  # noqa: BLE001
        log("  note: %s: two_sided not set (%s)" % (name, e))
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


MAT = {}


def build_materials():
    specs = {
        "glass": ("M_Pgelx_Glass", (0.05, 0.09, 0.12), 0.08, 0.6, 0.25, True),
        "steel": ("M_Pgelx_Steel", (0.56, 0.56, 0.58), 0.32, 1.0, None, False),
        "dark": ("M_Pgelx_DarkMetal", (0.09, 0.09, 0.10), 0.55, 0.2, None, False),
        "black": ("M_Pgelx_BlackMetal", (0.035, 0.035, 0.040), 0.40, 0.85, None, False),
        "stone": ("M_Pgelx_Stone", (0.78, 0.77, 0.74), 0.40, 0.0, None, False),
        "concrete": ("M_Pgelx_Concrete", (0.55, 0.55, 0.54), 0.80, 0.0, None, False),
        "fabric": ("M_Pgelx_FabricCream", (0.80, 0.79, 0.75), 0.92, 0.0, None, False),
        "slate": ("M_Pgelx_FabricSlate", (0.22, 0.26, 0.31), 0.92, 0.0, None, False),
        "glow": ("M_Pgelx_GlowWarm", (1.00, 0.60, 0.28), 0.40, 0.0, 3.0, False),
        "glow_white": ("M_Pgelx_GlowWhite", (0.90, 0.95, 1.00), 0.40, 0.0, 2.0, False),
        "bottle": ("M_Pgelx_Bottle", (0.06, 0.25, 0.28), 0.15, 0.0, 0.4, False),
        "leaf": ("M_Pgelx_Leaf", (0.10, 0.30, 0.12), 0.90, 0.0, None, False),
        "soil": ("M_Pgelx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, None, False),
    }
    for key, (name, rgb, rough, metal, emit, two) in specs.items():
        MAT[key] = make_mat(name, rgb, rough, metal, emit, two)
    SHRUB_OK[0] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not SHRUB_OK[0]:
        log("%s not found: planters get leaf-coloured shrubs instead" % SHRUB)
    log("materials: %d own materials under %s" % (len(specs), ASSETS))


# ------------------------------------------------------------------ towers already in the level
def block_patterns():
    out = {}
    for b in CP.blocks():
        forms = sorted({b.lower(), b.lower().replace("-", ""), b.lower().replace("-", "_")})
        out[b] = [re.compile(r"(?<![a-z0-9])" + re.escape(f) + r"(?![a-z0-9)") for f in forms]
    return out


def scan_towers():
    """One entry per city_plan block carrying a tower: every part's world bounds, the union box and the labels."""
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
        if block is None:
            continue
        try:
            org, ext = a.get_actor_bounds(False)
        except Exception as ex:  # noqa: BLE001
            log("tower scan: bounds failed for %s: %s" % (label, ex))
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
    towers.sort(key=lambda t: (-(t["box"][5] - G), t["block"]))
    return towers


def trace_in(clear, x, y, z, dx, dy, dist):
    """First hit from (x, y, z) along (dx, dy): (point, actor label) or None."""
    r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, z),
                                               unreal.Vector(x + dx * dist, y + dy * dist, z),
                                               unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                               unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    a = t[9] if len(t) > 9 else None
    if a is not None and not isinstance(a, unreal.Actor):
        a = next((v for v in t if isinstance(v, unreal.Actor)), None)
    return t[5], (a.get_actor_label() if a is not None else "")


def lateral_range(tower, z, axisdx):
    """The tower's lateral extent (across the face) at height z, from the parts present there."""
    li = 2 if axisdx != 0 else 0
    lo = hi = None
    for _lab, box in tower["parts"]:
        if box[4] <= z <= box[5]:
            lo = box[li] if lo is None else min(lo, box[li])
            hi = box[li + 1] if hi is None else max(hi, box[li + 1])
    if lo is None:
        lo, hi = tower["box"][li], tower["box"][li + 1]
        return lo, hi, False
    return lo, hi, True


def wall_coord_bounds(tower, z, lat, dx, dy):
    """Outermost facade coordinate along the face axis from the parts present at (z, lat), or None."""
    ai = 0 if dx != 0 else 2
    li = 2 if dx != 0 else 0
    best = None
    for _lab, box in tower["parts"]:
        if box[4] <= z <= box[5] and box[li] - 1.0 <= lat <= box[li + 1] + 1.0:
            v = box[ai + 1] if (dx > 0 or dy > 0) else box[ai]
            if best is None or (v > best if (dx > 0 or dy > 0) else v < best):
                best = v
    return best


def probe_face(clear, tower, dx, dy, deck_z):
    """Flat-wall check at the deck section: (wall, lat_c) or (None, reason)."""
    box = tower["box"]
    tower_h = box[5] - G
    if tower_h - (deck_z - G) < 900.0:
        return None, "too close to the roof"
    ai = 0 if dx != 0 else 2
    extent = box[ai + 1] - box[ai]
    lo, hi, present = lateral_range(tower, deck_z, dx)
    if not present or hi - lo < 2 * DECK_HW + 400.0:
        return None, "no %.0f m facade at deck height (%.0f m present)" % (2 * DECK_HW / 100, (hi - lo) / 100)
    lat_c = (lo + hi) / 2.0
    if dx > 0:
        sx, sy = box[1] + 1800.0, lat_c
    elif dx < 0:
        sx, sy = box[0] - 1800.0, lat_c
    elif dy > 0:
        sx, sy = lat_c, box[3] + 1800.0
    else:
        sx, sy = lat_c, box[2] - 1800.0
    dist = extent + 3600.0
    coords = []
    for dz in PROBE_DZ:
        z = deck_z + dz
        for dlat in PROBE_LAT:
            lat = lat_c + dlat
            if dx != 0:
                px, py = sx, lat
            else:
                px, py = lat, sy
            if tower["trust_traces"]:
                hit = trace_in(clear, px, py, z, -dx, -dy, dist)
                if hit is None:
                    return None, "no wall trace at z %.0f, lat %.0f" % (z, dlat)
                pt, lab = hit
                if lab not in tower["labels"]:
                    return None, "trace hit %s instead of this tower at z %.0f, lat %.0f" % (lab or "unnamed", z, dlat)
                coords.append(pt.x if dx != 0 else pt.y)
            else:
                v = wall_coord_bounds(tower, z, lat, dx, dy)
                if v is None:
                    return None, "no part bounds at z %.0f, lat %.0f" % (z, dlat)
                coords.append(v)
    spread = max(coords) - min(coords)
    if spread > SPREAD_MAX:
        return None, "wall spread %.0f cm over the deck section (not one flat facade)" % spread
    wall = max(coords) if (dx > 0 or dy > 0) else min(coords)
    return (wall, lat_c, spread), ""


def shaft_wall_ok(clear, tower, dx, dy, wall, lat_c, deck_z):
    """The shaft below must meet the same wall plane: probes at two lower heights across the shaft width."""
    span = deck_z - G
    for frac in (0.55, 0.80):
        z = deck_z - frac * span
        if z < G + 300.0:
            continue
        for dlat in SHAFT_LAT:
            lat = lat_c + dlat
            if tower["trust_traces"]:
                box = tower["box"]
                ai = 0 if dx != 0 else 2
                extent = box[ai + 1] - box[ai]
                if dx > 0:
                    px, py = box[1] + 1800.0, lat
                elif dx < 0:
                    px, py = box[0] - 1800.0, lat
                elif dy > 0:
                    px, py = lat, box[3] + 1800.0
                else:
                    px, py = lat, box[2] - 1800.0
                hit = trace_in(clear, px, py, z, -dx, -dy, extent + 3600.0)
                if hit is None:
                    return False, "no shaft wall trace at z %.0f" % z
                pt, lab = hit
                if lab not in tower["labels"]:
                    return False, "%s crosses the shaft at z %.0f" % (lab or "something", z)
                v = pt.x if dx != 0 else pt.y
            else:
                v = wall_coord_bounds(tower, z, lat, dx, dy)
                if v is None:
                    return False, "no shaft wall bounds at z %.0f" % z
            off = v - wall if (dx > 0 or dy > 0) else wall - v
            if abs(off) > SHAFT_TOL:
                return False, "shaft wall steps %.0f cm at z %.0f (podium or setback)" % (off, z)
    return True, ""


def rect_box(cand, lx0, lx1, ly0, ly1, z0, z1):
    """World AABB of a local-frame rectangle (yaw is axis-aligned here, but the corners are exact anyway)."""
    r = math.radians(cand["yaw"])
    c, s = math.cos(r), math.sin(r)

    def pt(lx, ly):
        return cand["ox"] + c * lx - s * ly, cand["oy"] + s * lx + c * ly

    xs, ys = [], []
    for lx in (lx0, lx1):
        for ly in (ly0, ly1):
            x, y = pt(lx, ly)
            xs.append(x)
            ys.append(y)
    return (min(xs), max(xs), min(ys), max(ys), z0, z1)


# ------------------------------------------------------------------ furniture (local frames)
def stool(f, lx, ly):
    """Bar stool facing -x, toward the bar; low back on the +x side."""
    f.cyl("stool_base", MAT["steel"], lx, ly, 0.0, 4.0, 22.0)
    f.cyl("stool_stem", MAT["steel"], lx, ly, 4.0, 74.0, 3.0)
    f.cyl("stool_ring", MAT["steel"], lx, ly, 29.0, 31.5, 17.0)
    f.cyl("stool_seat", MAT["black"], lx, ly, 74.0, 82.0, 21.0)
    f.box("stool_back", MAT["black"], lx + 20.0, ly, 96.0, 5.0, 40.0, 24.0)
    for sy in (-14.0, 14.0):
        f.box("stool_backpost", MAT["steel"], lx + 20.0, ly + sy, 80.0, 4.0, 4.0, 8.0)


def side_table(f, lx, ly):
    f.cyl("table_base", MAT["dark"], lx, ly, 0.0, 5.0, 20.0)
    f.cyl("table_stem", MAT["dark"], lx, ly, 5.0, 50.0, 3.5)
    f.cyl("table_top", MAT["stone"], lx, ly, 50.0, 55.0, 30.0)
    f.cyl("table_candle", MAT["glow"], lx, ly, 55.0, 58.0, 2.2)


def lounger(f, lx, ly):
    """Chaise lounger facing +x (out over the view): frame, mattress, head cushion, pillow, throw."""
    g = f.sub(lx, ly, 0.0)
    g.box("lounge_frame", MAT["fabric"], 0.0, 0.0, 24.0, 184.0, 64.0, 8.0)
    for sx in (-78.0, 78.0):
        for sy in (-26.0, 26.0):
            g.box("lounge_leg", MAT["steel"], sx, sy, 10.0, 8.0, 8.0, 20.0)
    g.box("lounge_mattress", MAT["fabric"], -56.0, 0.0, 32.5, 56.0, 58.0, 9.0)
    g.box("lounge_mattress", MAT["fabric"], 33.0, 0.0, 32.5, 118.0, 58.0, 9.0)
    g.box("lounge_head", MAT["fabric"], -62.0, 0.0, 54.0, 62.0, 54.0, 9.0, pitch=-30.0)
    g.box("lounge_pillow", MAT["slate"], -76.0, 0.0, 66.0, 26.0, 34.0, 8.0, pitch=-30.0)
    g.box("lounge_throw", MAT["slate"], 55.0, 4.0, 39.5, 52.0, 38.0, 5.0)


def lounge_chair(f, lx, ly):
    """Upholstered lounge chair facing +x, back tall on the -x side."""
    g = f.sub(lx, ly, 0.0)
    g.box("chair_plinth", MAT["dark"], -2.0, 0.0, 5.0, 68.0, 64.0, 10.0)
    g.box("chair_seat", MAT["fabric"], 4.0, 0.0, 26.0, 68.0, 72.0, 32.0)
    g.box("chair_back", MAT["fabric"], -36.0, 0.0, 49.0, 16.0, 76.0, 78.0)
    g.box("chair_cushion", MAT["slate"], -22.0, 0.0, 61.0, 8.0, 56.0, 38.0)
    for s in (-1.0, 1.0):
        g.box("chair_arm", MAT["fabric"], -4.0, s * 40.0, 35.0, 78.0, 16.0, 50.0)


def planter_long(f, lx, ly, seed):
    """Stone planter 320 long along local x, shrubs on the soil."""
    x0, x1, y0, y1 = lx - 160.0, lx + 160.0, ly - 29.0, ly + 29.0
    f.slab("planter_wall", MAT["stone"], x0, x1, y0, y0 + 6.0, 0.0, 52.0)
    f.slab("planter_wall", MAT["stone"], x0, x1, y1 - 6.0, y1, 0.0, 52.0)
    f.slab("planter_wall", MAT["stone"], x0, x0 + 6.0, y0 + 6.0, y1 - 6.0, 0.0, 52.0)
    f.slab("planter_wall", MAT["stone"], x1 - 6.0, x1, y0 + 6.0, y1 - 6.0, 0.0, 52.0)
    f.slab("planter_soil", MAT["soil"], x0 + 6.0, x1 - 6.0, y0 + 6.0, y1 - 6.0, 46.0, 53.0)
    f.slab("planter_cope", MAT["concrete"], x0 - 3.0, x1 + 3.0, y0 - 3.0, y0 + 3.0, 52.0, 58.0)
    f.slab("planter_cope", MAT["concrete"], x0 - 3.0, x1 + 3.0, y1 - 3.0, y1 + 3.0, 52.0, 58.0)
    for k, dx in enumerate((-110.0, -55.0, 0.0, 55.0, 110.0)):
        wx, wy = f.w(lx + dx, ly)
        if SHRUB_OK[0]:
            s = 0.42 + 0.04 * ((seed + k * 3) % 3)
            f.b.mesh("shrub", SHRUB, None, wx, wy, f.oz + 53.0, float((seed * 37 + k * 83) % 360), s)
            count("shrub")
        else:
            f.ell("planter_shrub", MAT["leaf"], lx + dx, ly, 66.0, 28.0, 17.0, 14.0)


# ------------------------------------------------------------------ lights and text
def point_light(label, x, y, z, cd, radius, temp=2700.0):
    if LIGHTS[0] >= MAX_LIGHTS:
        log("  light budget used up: %s skipped" % label)
        return
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        c.set_editor_property("intensity", float(cd))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("use_temperature", True)
        c.set_editor_property("temperature", float(temp))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Lights")
        LIGHTS[0] += 1
        count("light")
    except Exception as e:  # noqa: BLE001
        log("  light %s not made: %s" % (label, e))


def spawn_text(label, text, x, y, z, yaw, size):
    """Lit lettering just off a face (yaw = the way the text faces, its outward normal)."""
    try:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", text)
        except Exception:  # noqa: BLE001
            c.set_text(text)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=222, b=178, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log("  text alignment not set for %s: %s" % (label, e))
        if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
            c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
        try:
            c.set_editor_property("cast_shadow", False)
        except Exception:  # noqa: BLE001
            pass
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Text")
        count("sign_text")
    except Exception as e:  # noqa: BLE001
        log("  text %s not made: %s" % (label, e))


# ------------------------------------------------------------------ one site: lobby, shaft, cabin
def build_lobby(b, cand, g, idx, name):
    f = Frame(b, cand["ox"], cand["oy"], g, cand["yaw"])
    # floor: concrete slab with a proud stone border course
    f.slab("lobby_floor", MAT["concrete"], LOB_D0, LOB_D1, -LOB_HW, LOB_HW, -8.0, 0.0)
    f.slab("lobby_border", MAT["stone"], LOB_D0, LOB_D1, -LOB_HW, -LOB_HW + 18.0, -0.7, 1.5)
    f.slab("lobby_border", MAT["stone"], LOB_D0, LOB_D1, LOB_HW - 18.0, LOB_HW, -0.7, 1.5)
    f.slab("lobby_border", MAT["stone"], LOB_D1 - 18.0, LOB_D1, -LOB_HW + 18.0, LOB_HW - 18.0, -0.7, 1.5)
    # corner posts and head beams; back stays open to the tower wall
    for lx in (LOB_D0, LOB_D1):
        for s in (-1.0, 1.0):
            f.box("lobby_post", MAT["steel"], lx, s * LOB_HW, LOB_H / 2.0, 12.0, 12.0, LOB_H)
    for s in (-1.0, 1.0):
        f.slab("lobby_head", MAT["dark"], LOB_D0, LOB_D1, s * LOB_HW - 6.0, s * LOB_HW + 6.0,
               LOB_H - 14.0, LOB_H)
    f.slab("lobby_head", MAT["dark"], LOB_D1 - 6.0, LOB_D1 + 6.0, -LOB_HW - 6.0, LOB_HW + 6.0,
           LOB_H - 14.0, LOB_H)
    # side glass walls
    for s in (-1.0, 1.0):
        f.slab("lobby_glass", MAT["glass"], LOB_D0 + 6.0, LOB_D1 - 6.0, s * LOB_HW - 1.5, s * LOB_HW + 1.5,
               6.0, LOB_H - 14.0)
    # front glass with a centre door gap, head panel over the door, stone threshold
    for s in (-1.0, 1.0):
        f.slab("lobby_glass", MAT["glass"], LOB_D1 - 1.5, LOB_D1 + 1.5, s * 60.0, s * LOB_HW - 6.0,
               6.0, LOB_H - 14.0)
    f.slab("lobby_glass", MAT["glass"], LOB_D1 - 1.5, LOB_D1 + 1.5, -60.0, 60.0, 240.0, LOB_H - 14.0)
    f.slab("lobby_threshold", MAT["stone"], LOB_D1 - 30.0, LOB_D1 + 30.0, -60.0, 60.0, 0.0, 2.0)
    # canopy slab, deep front fascia with a glow line, lit name on the fascia face
    f.slab("lobby_canopy", MAT["dark"], 60.0, 680.0, -360.0, 360.0, LOB_H, LOB_H + 18.0)
    f.slab("lobby_fascia", MAT["dark"], 656.0, 684.0, -360.0, 360.0, LOB_H - 42.0, LOB_H + 18.0)
    f.slab("lobby_fascia_glow", MAT["glow"], 684.0, 687.0, -330.0, 330.0, LOB_H - 34.0, LOB_H - 26.0)
    tx, ty = f.w(693.0, 0.0)
    spawn_text("lobbysign%d" % idx, name, tx, ty, g + LOB_H - 8.0, cand["yaw"], 30.0)
    # queue rails: two lanes running out onto the plaza
    for ly in (-120.0, 120.0):
        for lx in (760.0, 1000.0, 1240.0, 1480.0):
            f.box("queue_post", MAT["steel"], lx, ly, 47.0, 5.0, 5.0, 94.0)
        f.box("queue_rail", MAT["steel"], 1120.0, ly, 95.0, 760.0, 4.0, 4.0)
        f.box("queue_rail", MAT["steel"], 1120.0, ly, 55.0, 760.0, 4.0, 4.0)
    count("queue_lane", 2)
    # planters flanking the entry
    for s in (-1.0, 1.0):
        planter_long(f, 700.0, s * 440.0, idx * 11 + (1 if s > 0 else 0))
        count("planter")
    # warm light over the lobby, no shadows
    lx, ly = f.w(360.0, 0.0)
    point_light("lobbylight%d" % idx, lx, ly, g + 300.0, 800.0, 1100.0)
    count("lobby")


def build_shaft(b, cand, g, idx):
    f = Frame(b, cand["ox"], cand["oy"], cand["deck_z"], cand["yaw"])
    lo = g - cand["deck_z"]
    h = -lo
    # four full-height corner posts
    for lx in (SHAFT_BACK, SHAFT_FRONT):
        for s in (-1.0, 1.0):
            f.box("shaft_post", MAT["steel"], lx, s * SHAFT_HW, (lo + 420.0) / 2.0, 14.0, 14.0,
                  420.0 - lo)
    # ring beams every SEG up the shaft, on all four faces
    z = lo + SEG
    while z < 300.0:
        f.slab("shaft_ring", MAT["dark"], SHAFT_BACK - 7.0, SHAFT_BACK + 7.0,
               -SHAFT_HW - 7.0, SHAFT_HW + 7.0, z - 7.0, z + 7.0)
        f.slab("shaft_ring", MAT["dark"], SHAFT_FRONT - 7.0, SHAFT_FRONT + 7.0,
               -SHAFT_HW - 7.0, SHAFT_HW + 7.0, z - 7.0, z + 7.0)
        for s in (-1.0, 1.0):
            f.slab("shaft_ring", MAT["dark"], SHAFT_BACK, SHAFT_FRONT,
                   s * SHAFT_HW - 7.0, s * SHAFT_HW + 7.0, z - 7.0, z + 7.0)
        z += SEG
    count("shaft_ring_level", int(h / SEG))
    # glass panels per segment: back, both sides, front (front open at lobby door and deck entry)
    z0 = lo
    while z0 < 300.0:
        z1 = min(z0 + SEG, 320.0)
        f.slab("shaft_glass", MAT["glass"], SHAFT_BACK - 1.5, SHAFT_BACK + 1.5,
               -SHAFT_HW + 7.0, SHAFT_HW - 7.0, z0 + 8.0, z1 - 8.0)
        for s in (-1.0, 1.0):
            f.slab("shaft_glass", MAT["glass"], SHAFT_BACK + 7.0, SHAFT_FRONT - 7.0,
                   s * SHAFT_HW - 1.5, s * SHAFT_HW + 1.5, z0 + 8.0, z1 - 8.0)
        front_open = (z0 < lo + 300.0) or (z0 + SEG > -260.0)
        if not front_open:
            f.slab("shaft_glass", MAT["glass"], SHAFT_FRONT - 1.5, SHAFT_FRONT + 1.5,
                   -SHAFT_HW + 7.0, SHAFT_HW - 7.0, z0 + 8.0, z1 - 8.0)
        else:
            # head beam over the opening, glass to either side of the doorway
            f.slab("shaft_head", MAT["dark"], SHAFT_FRONT - 7.0, SHAFT_FRONT + 7.0,
                   -SHAFT_HW - 7.0, SHAFT_HW + 7.0, z1 - 60.0, z1 - 8.0)
            for s in (-1.0, 1.0):
                lo_side = 120.0 if (z0 + SEG > -260.0) else 132.0
                f.slab("shaft_glass", MAT["glass"], SHAFT_FRONT - 1.5, SHAFT_FRONT + 1.5,
                       s * lo_side, s * (SHAFT_HW - 7.0), z0 + 8.0, z1 - 60.0)
        z0 = z1
    count("shaft_glass_segment")
    # running light lines up both front corners
    z = lo + 300.0
    while z < 300.0:
        for s in (-1.0, 1.0):
            f.box("shaft_strip", MAT["glow"], SHAFT_FRONT + 4.0, s * (SHAFT_HW + 4.0), z + 150.0,
                  5.0, 5.0, 260.0)
        z += SEG
    # guide rails the cabin runs on, with wall ties back into the facade
    for s in (-1.0, 1.0):
        f.box("shaft_rail", MAT["steel"], 130.0, s * 110.0, (lo + 300.0) / 2.0, 10.0, 10.0, 300.0 - lo)
    z = lo + SEG
    while z < 300.0:
        for s in (-1.0, 1.0):
            f.box("shaft_tie", MAT["dark"], 50.0, s * SHAFT_HW, z, 100.0, 10.0, 10.0)
            f.box("shaft_tie", MAT["dark"], 50.0, s * 110.0, z, 100.0, 8.0, 8.0)
        z += SEG
    # machine housing on top, motor drum, cable down to the cabin roof
    f.slab("shaft_machine", MAT["dark"], 90.0, 370.0, -180.0, 180.0, 320.0, 520.0)
    f.slab("shaft_machine_glow", MAT["glow_white"], 90.0, 370.0, -180.0, 180.0, 322.0, 330.0)
    f.cyl("shaft_drum", MAT["steel"], 230.0, 0.0, 520.0, 560.0, 55.0)
    f.box("shaft_cable", MAT["black"], 230.0, 0.0, (282.0 + 520.0) / 2.0, 6.0, 6.0, 520.0 - 282.0)
    count("shaft")


def build_cabin(b, cand):
    f = Frame(b, cand["ox"], cand["oy"], cand["deck_z"], cand["yaw"])
    cx0, cx1, cy = 140.0, 320.0, 110.0
    # floor, roof, lit strip under the roof edge
    f.slab("cabin_floor", MAT["dark"], cx0, cx1, -cy, cy, 0.0, 12.0)
    f.slab("cabin_roof", MAT["dark"], cx0 - 6.0, cx1 + 6.0, -cy - 6.0, cy + 6.0, 262.0, 282.0)
    f.slab("cabin_strip", MAT["glow"], cx0, cx1, -cy, cy, 250.0, 258.0)
    for lx in (cx0, cx1):
        for s in (-1.0, 1.0):
            f.box("cabin_post", MAT["steel"], lx, s * cy, 137.0, 10.0, 10.0, 250.0)
    # glass walls; the front has a centre doorway onto the deck with a head panel over it
    f.slab("cabin_glass", MAT["glass"], cx0 - 1.5, cx0 + 1.5, -cy, cy, 12.0, 262.0)
    for s in (-1.0, 1.0):
        f.slab("cabin_glass", MAT["glass"], cx0, cx1, s * cy - 1.5, s * cy + 1.5, 12.0, 262.0)
        f.slab("cabin_glass", MAT["glass"], cx1 - 1.5, cx1 + 1.5, s * 60.0, s * cy, 12.0, 262.0)
    f.slab("cabin_glass", MAT["glass"], cx1 - 1.5, cx1 + 1.5, -60.0, 60.0, 236.0, 262.0)
    # bench along the back, cushion, warm cabin light
    f.box("cabin_bench", MAT["dark"], cx0 + 30.0, 0.0, 45.0, 56.0, 180.0, 18.0)
    f.box("cabin_cushion", MAT["fabric"], cx0 + 30.0, 0.0, 58.0, 60.0, 184.0, 12.0)
    lx, ly = f.w((cx0 + cx1) / 2.0, 0.0)
    point_light("cabinlight", lx, ly, cand["deck_z"] + 230.0, 500.0, 700.0)
    count("cabin")


# ------------------------------------------------------------------ one site: lookout bar deck
def build_deck(b, cand, idx, name):
    f = Frame(b, cand["ox"], cand["oy"], cand["deck_z"], cand["yaw"])
    seed = idx * 131 + 7
    # sub-slab in three pieces round the shaft footprint, fascia with a glow line
    f.slab("deck_sub", MAT["dark"], -DECK_EMBED, SHAFT_FRONT + 20.0, -DECK_HW, -SHAFT_HW - 20.0,
           -26.0, -12.0)
    f.slab("deck_sub", MAT["dark"], -DECK_EMBED, SHAFT_FRONT + 20.0, SHAFT_HW + 20.0, DECK_HW,
           -26.0, -12.0)
    f.slab("deck_sub", MAT["dark"], SHAFT_FRONT + 20.0, DECK_PROTRUDE, -DECK_HW, DECK_HW, -26.0, -12.0)
    for s in (-1.0, 1.0):
        f.slab("deck_fascia_side", MAT["dark"], -DECK_EMBED, DECK_PROTRUDE, s * DECK_HW - 14.0,
               s * DECK_HW, -58.0, -6.0)
        gy0, gy1 = (s * DECK_HW, s * DECK_HW + 3.0) if s > 0 else (s * DECK_HW - 3.0, s * DECK_HW)
        f.slab("deck_fascia_glow", MAT["glow"], 0.0, DECK_PROTRUDE - 20.0, gy0, gy1, -46.0, -38.0)
    f.slab("deck_fascia_front", MAT["dark"], DECK_PROTRUDE, DECK_PROTRUDE + 14.0, -DECK_HW, DECK_HW,
           -92.0, -6.0)
    f.slab("deck_fascia_glow", MAT["glow"], DECK_PROTRUDE + 14.0, DECK_PROTRUDE + 17.0,
           -DECK_HW + 50.0, DECK_HW - 50.0, -80.0, -72.0)
    tx, ty = f.w(DECK_PROTRUDE + 23.0, 0.0)
    spawn_text("decksign%d" % idx, name, tx, ty, cand["deck_z"] - 49.0, cand["yaw"], 26.0)
    # pavers in running bond, skipping the shaft footprint with a gap
    f.slab("deck_border", MAT["stone"], -20.0, -2.0, -DECK_HW, DECK_HW, -0.7, 0.5)
    for s in (-1.0, 1.0):
        lo_y, hi_y = (s * DECK_HW - 18.0, s * DECK_HW) if s > 0 else (-DECK_HW, -DECK_HW + 18.0)
        f.slab("deck_border", MAT["stone"], -20.0, DECK_PROTRUDE, lo_y, hi_y, -0.7, 0.5)
    row = 0
    y = -DECK_HW + 18.0
    while y < DECK_HW - 18.0:
        y1 = min(DECK_HW - 18.0, y + 60.0)
        x = -2.0 - (61.0 if row % 2 else 0.0)
        while x < DECK_PROTRUDE:
            x0 = max(-2.0, x)
            x1 = min(DECK_PROTRUDE, x + 120.0)
            in_shaft = x0 < SHAFT_FRONT + 28.0 and y < SHAFT_HW + 28.0 and y1 > -SHAFT_HW - 28.0
            if x1 - x0 > 10.0 and y1 - y > 10.0 and not in_shaft:
                f.slab("deck_paver", MAT["concrete"], x0 + 1.0, x1 - 1.0, y + 1.0, y1 - 1.0, -6.0, 0.0)
            x += 122.0
        y += 62.0
        row += 1
    count("deck_paver_row", row)
    # portal frame where the shaft front opens onto the deck
    for s in (-1.0, 1.0):
        f.box("deck_portal_post", MAT["dark"], SHAFT_FRONT + 7.0, s * 127.0, 125.0, 14.0, 14.0, 250.0)
    f.slab("deck_portal_head", MAT["dark"], SHAFT_FRONT, SHAFT_FRONT + 14.0, -134.0, 134.0,
           236.0, 250.0)
    f.slab("deck_portal_threshold", MAT["dark"], SHAFT_FRONT - 20.0, SHAFT_FRONT + 60.0, -120.0,
           120.0, 0.0, 2.0)
    # glass balustrade: side rails embedded into the wall, front rail butted between them
    rail_y = DECK_HW - 14.0
    for s in (-1.0, 1.0):
        yy = s * rail_y
        xs = [-50.0]
        n = 6
        for i in range(1, n):
            xs.append(-50.0 + (DECK_PROTRUDE - 14.0 + 50.0) * i / n)
        xs.append(DECK_PROTRUDE - 14.0)
        for px in xs:
            f.box("deck_rail_post", MAT["steel"], px, yy, (RAIL_H - 8.0) / 2.0, 6.0, 6.0, RAIL_H + 8.0)
        f.slab("deck_rail_shoe", MAT["dark"], xs[0], xs[-1] + 3.0, yy - 4.0, yy + 4.0, -8.0, 12.0)
        f.slab("deck_rail_top", MAT["steel"], xs[0] - 3.0, xs[-1] + 3.0, yy - 4.0, yy + 4.0,
               RAIL_H - 8.0, RAIL_H)
        for a, bnd in zip(xs[:-1], xs[1:]):
            f.slab("deck_rail_glass", MAT["glass"], a + 3.2, bnd - 3.2, yy - 0.7, yy + 0.7,
                   12.0, RAIL_H - 8.0)
    fx = DECK_PROTRUDE - 14.0
    ys = []
    n = 8
    for i in range(n + 1):
        ys.append(-rail_y + 2.0 * rail_y * i / n)
    for py in ys[1:-1]:
        f.box("deck_rail_post", MAT["steel"], fx, py, (RAIL_H - 3.0) / 2.0, 6.0, 6.0, RAIL_H + 3.0)
    f.slab("deck_rail_shoe", MAT["dark"], fx - 4.0, fx + 4.0, -rail_y + 4.0, rail_y - 4.0, -3.0, 12.0)
    f.slab("deck_rail_top", MAT["steel"], fx - 4.0, fx + 4.0, -rail_y + 4.0, rail_y - 4.0,
           RAIL_H - 8.0, RAIL_H)
    for a, bnd in zip(ys[:-1], ys[1:]):
        f.slab("deck_rail_glass", MAT["glass"], fx - 0.7, fx + 0.7, a + 3.2, bnd - 3.2,
               12.0, RAIL_H - 8.0)
    # bar against the wall under a slatted shade screen
    f.slab("deck_backbar", MAT["dark"], 12.0, 64.0, -350.0, 350.0, 0.0, 92.0)
    f.slab("deck_backbar_top", MAT["stone"], 6.0, 76.0, -362.0, 362.0, 92.0, 99.0)
    f.slab("deck_backbar_panel", MAT["black"], 8.0, 13.0, -350.0, 350.0, 99.0, 190.0)
    for zs in (126.0, 164.0):
        f.slab("deck_backbar_shelf", MAT["glow_white"], 16.0, 44.0, -330.0, 330.0, zs, zs + 3.0)
        nb = 16
        for k in range(nb):
            by = -310.0 + k * (620.0 / (nb - 1))
            f.cyl("deck_bottle", MAT["bottle"], 30.0, by, zs + 3.0, zs + 27.0, 3.4)
            f.cyl("deck_bottle_neck", MAT["bottle"], 30.0, by, zs + 27.0, zs + 34.0, 1.3)
            count("deck_bottle")
    f.slab("deck_backbar_strip", MAT["glow"], 40.0, 48.0, -330.0, 330.0, 184.0, 187.0)
    f.slab("deck_bar_kick", MAT["black"], 215.0, 268.0, -240.0, 240.0, 0.0, 8.0)
    f.slab("deck_bar_body", MAT["dark"], 205.0, 275.0, -252.0, 252.0, 8.0, 104.0)
    f.slab("deck_bar_top", MAT["stone"], 192.0, 288.0, -266.0, 266.0, 104.0, 111.0)
    f.slab("deck_bar_glow", MAT["glow"], 275.0, 278.0, -230.0, 230.0, 36.0, 90.0)
    f.box("deck_footrail", MAT["steel"], 302.0, 0.0, 26.0, 5.0, 480.0, 4.0)
    for k in range(3):
        f.box("deck_footrail_bracket", MAT["steel"], 291.0, -160.0 + k * 160.0, 25.0, 22.0, 4.0, 4.0)
    for k in range(3):
        stool(f, 350.0, -160.0 + k * 160.0)
    count("deck_bar_stool", 3)
    f.slab("deck_shade_frame_f", MAT["dark"], 350.0, 362.0, -330.0, 330.0, 296.0, 304.0)
    f.slab("deck_shade_frame_b", MAT["dark"], -40.0, -28.0, -330.0, 330.0, 296.0, 304.0)
    for sy in (-330.0, 330.0):
        f.slab("deck_shade_frame_s", MAT["dark"], -40.0, 362.0, sy - 6.0 if sy < 0 else sy,
               sy if sy < 0 else sy + 6.0, 296.0, 304.0)
    yy = -310.0
    while yy <= 310.0:
        f.slab("deck_shade_slat", MAT["steel"], -30.0, 350.0, yy - 3.0, yy + 3.0, 278.0, 288.0)
        yy += 80.0
    f.slab("deck_shade_glow", MAT["glow"], 200.0, 350.0, -300.0, 300.0, 292.0, 296.0)
    # loungers facing the view, lounge chairs, planters along the rails
    f.slab("deck_rug", MAT["slate"], 460.0, 660.0, -365.0, 365.0, 0.3, 1.5)
    for ly in (-215.0, 215.0):
        lounger(f, 560.0, ly)
        count("deck_lounger")
    side_table(f, 560.0, 0.0)
    count("deck_side_table")
    for ly in (-300.0, 300.0):
        lounge_chair(f, 440.0, ly)
        count("deck_lounge_chair")
    side_table(f, 440.0, 0.0)
    count("deck_side_table")
    for s in (-1.0, 1.0):
        planter_long(f, 300.0, s * 437.0, seed + (1 if s > 0 else 0))
        count("deck_planter")
    # warm light, no shadows
    lx, ly = f.w(270.0, 0.0)
    point_light("deckbarlight%d" % idx, lx, ly, cand["deck_z"] + 240.0, 900.0, 950.0)
    lx, ly = f.w(620.0, 0.0)
    point_light("deckviewlight%d" % idx, lx, ly, cand["deck_z"] + 230.0, 700.0, 1050.0)
    count("lookout_deck")
    log("lookout %s: block %s, out (%+d,%+d), floor z %.0f (%.0f%% of %.0f m tower), wall spread %.0f cm, "
        "traced=%s" % (name, cand["block"], cand["dx"], cand["dy"], cand["deck_z"],
                       cand["frac"] * 100, cand["tower_h"] / 100, cand["spread"], cand["trust"]))


# ------------------------------------------------------------------ run
def run():
    build_materials()

    gone = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            gone += 1
    log("removed %d old %s* actors" % (gone, P))

    clear = CC.Clearance(own_prefix=P, log=log)
    towers = scan_towers()
    skip_block = DP.OBS_TOWER_BLOCK
    tall = [t for t in towers if t["box"][5] - G >= MIN_TOWER_H]
    log("towers found: %d on downtown blocks (%d at least %.0f m tall); "
        "skipping the landmark block %s (job 62's crown)" % (len(towers), len(tall), MIN_TOWER_H / 100,
                                                              skip_block))
    for t in tall[:16]:
        log("  tower %s: %.0f m, traces=%s" % (t["block"], (t["box"][5] - G) / 100,
                                               "yes" if t["trust_traces"] else "bounds"))

    b = Batch()
    built = []          # (cand, ground)
    used = set()

    def try_towers(pool, tier):
        for tower in pool:
            if len(built) >= MAX_SITES:
                return
            if tower["block"] in used or tower["block"] == skip_block:
                continue
            done = False
            last_why = "no height tried clears the minimum deck height"
            for (dx, dy) in FACES:
                if done:
                    break
                for frac in FRACS:
                    deck_z = G + frac * (tower["box"][5] - G)
                    if deck_z - G < MIN_DECK_H:
                        continue
                    res, why = probe_face(clear, tower, dx, dy, deck_z)
                    if res is None:
                        last_why = "face (%+d,%+d) at %.0f%%: %s" % (dx, dy, frac * 100, why)
                        continue
                    wall, lat_c, spread = res
                    ok, why2 = shaft_wall_ok(clear, tower, dx, dy, wall, lat_c, deck_z)
                    if not ok:
                        last_why = "face (%+d,%+d) at %.0f%%: %s" % (dx, dy, frac * 100, why2)
                        continue
                    yaw = math.degrees(math.atan2(dy, dx))
                    if dx != 0:
                        ox, oy = wall, lat_c
                    else:
                        ox, oy = lat_c, wall
                    cand = {"block": tower["block"], "dx": dx, "dy": dy, "yaw": yaw, "ox": ox,
                            "oy": oy, "deck_z": deck_z, "frac": frac, "wall": wall,
                            "lat_c": lat_c, "spread": spread, "tower_h": tower["box"][5] - G,
                            "trust": tower["trust_traces"]}
                    r = math.radians(yaw)
                    gx = ox + math.cos(r) * 360.0
                    gy = oy + math.sin(r) * 360.0
                    g = clear.ground(gx, gy)
                    if g is None:
                        last_why = "face (%+d,%+d) at %.0f%%: no ground under the lobby" % (dx, dy,
                                                                                            frac * 100)
                        continue
                    if deck_z - g < 2000.0:
                        last_why = "face (%+d,%+d) at %.0f%%: shaft under 20 m" % (dx, dy, frac * 100)
                        continue
                    lobby = rect_box(cand, 60.0, 1600.0, -520.0, 520.0, g, g + LOB_H + 120.0)
                    shaft = rect_box(cand, 60.0, SHAFT_FRONT + 40.0, -(SHAFT_HW + 90.0),
                                     SHAFT_HW + 90.0, g, deck_z + 560.0)
                    deck = rect_box(cand, 130.0, DECK_PROTRUDE + 80.0, -(DECK_HW + 80.0),
                                    DECK_HW + 80.0, deck_z - 340.0, deck_z + 330.0)
                    what = "glass lift on %s (%+d,%+d) at %.0f%%" % (cand["block"], dx, dy, frac * 100)
                    if not clear.is_clear(lobby[0], lobby[1], lobby[2], lobby[3], lobby[4], lobby[5],
                                          what="lobby of " + what):
                        last_why = "face (%+d,%+d) at %.0f%%: lobby blocked" % (dx, dy, frac * 100)
                        clear.rollback()
                        continue
                    if not clear.is_clear(shaft[0], shaft[1], shaft[2], shaft[3], shaft[4], shaft[5],
                                          what="shaft of " + what):
                        last_why = "face (%+d,%+d) at %.0f%%: shaft blocked" % (dx, dy, frac * 100)
                        clear.rollback()
                        continue
                    if not clear.is_clear(deck[0], deck[1], deck[2], deck[3], deck[4], deck[5],
                                          what="lookout deck of " + what):
                        last_why = "face (%+d,%+d) at %.0f%%: deck blocked" % (dx, dy, frac * 100)
                        clear.rollback()
                        continue
                    idx = len(built)
                    build_lobby(b, cand, g, idx, NAMES[idx % len(NAMES)])
                    build_shaft(b, cand, g, idx)
                    build_cabin(b, cand)
                    build_deck(b, cand, idx, NAMES[idx % len(NAMES)])
                    clear.claim(lobby[0], lobby[1], lobby[2], lobby[3], lobby[4], lobby[5])
                    clear.claim(shaft[0], shaft[1], shaft[2], shaft[3], shaft[4], shaft[5])
                    clear.claim(deck[0], deck[1], deck[2], deck[3], deck[4], deck[5])
                    built.append((cand, g))
                    used.add(tower["block"])
                    done = True
                    break
            if not done:
                log("  %s: no flat clear wall found on %s (%.0f m); last try %s"
                    % (tier, tower["block"], (tower["box"][5] - G) / 100, last_why))

    try_towers([t for t in tall if t["trust_traces"]], "traced towers")
    if len(built) < MIN_SITES:
        log("traced-tower pass built %d: trying the real buildings (bounds walls) for the rest" % len(built))
        try_towers([t for t in tall if not t["trust_traces"]], "bounds towers")

    b.flush()
    log("built %d glass elevator lookouts on %s, %d instanced pieces, %d lights, %d signs; skipped %d blocked checks"
        % (len(built), [c[0]["block"] for c in built], COUNT.get("instances", 0), COUNT.get("light", 0),
           COUNT.get("sign_text", 0), clear.skipped))
    if len(built) < MIN_SITES:
        log("WARNING: only %d lookouts built (job wants %d to %d); see the skip lines above for why each candidate failed"
            % (len(built), MIN_SITES, MAX_SITES))


def main():
    try:
        run()
    except Exception as e:  # noqa: BLE001
        log("FAILED: %s\n%s" % (e, traceback.format_exc()))
    try:
        with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
            fh.write("\n".join(L) + "\n")
    except Exception:  # noqa: BLE001
        pass
    unreal.log("PARGLASSELEVATORLOOKOUTS " + " | ".join(L)[-1500:])


main()
