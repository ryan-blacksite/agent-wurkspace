"""hang_estates: hangout layer for The Estates (job 284 of the office swarm).

SWARM.md job 284, word for word:
"Hangout layer (add-only): The Estates: country club terrace bar, an estate park pavilion lounge, poolside
cabanas (never inside a mansion lot)"
Label prefix hesx_, folder City/Hangout/Estates, needs job 193 (r3_estates) in the PC run order.

Ryan (Dec 13), the utopia rule at the top of SWARM.md: "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas + Miami +
bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and enjoy the ambiance
of that place while talking to others. This is a virtual world!" Then: "That doesn't mean change a lot ...
just add that stuff in everywhere."

Hangout-layer rules for every job (SWARM.md, "Hangout layer (265-289)"), as they apply here:
- Additions only. Destroy only hesx_ first. Never destroy, move or hide another job's actors. Removes: nothing.
- Each place is somewhere you'd want to sit and talk: seating clusters, a bar with a back-bar and lit bottles,
  warm light (string lights, point lights, fire pits), shade (pergolas, umbrellas, cabana canopies), planting
  (planter boxes with the pack shrub, palms), and a lit name sign with an invented name. Every piece is a mesh
  generated here at run time (the MD/chamfered-box/lathe machinery of hang_rooftops.py and city_rooftops.py,
  copied under this job's own names); no engine cubes/Spheres as furniture, no people, no real brands, no
  browns on facades or furniture (pale limestone, whites, slate and cream fabric, black metal, brass).
- Find space with city_clear.Clearance(own_prefix="hesx_"): only the country-club block (flanks of the
  clubhouse, and the strip south of the putting green), the estate-park block (lawn quadrants and the fountain
  plaza edge) and the gatehouse block (the lawn east of the east lodge, outside the gate mansion's lot) are
  ever tried. The five mansion blocks are never built on, and no piece goes inside a mansion lot: the pool
  cabanas stand by a new club pool on the club's west lawn, not by any mansion pool. Every deck footprint is
  ground-sampled, must be clear up to its furniture height, and is claimed before it is built; a blocked or
  steep candidate is skipped and logged, and the place falls back to a shifted candidate on the same block.
  A district with no room logs that and ends cleanly.
- Aim for 6 to 12 places: seven are attempted here. No final pass (Ryan's hold).

Where each block is (nothing guessed):
- The three usable blocks are identified by replaying r3_estates.assign_uses() exactly (same THEMES shares,
  same outskirts_plan.seed) on district_plan.theme_blocks("estates") (H-K x N8-N9, eight 90 m blocks): the
  country_club block (forced nearest the district centre), the estate_park block and the gatehouse block.
  That prediction only chooses which block to try; every placement still passes Clearance, so a wrong
  prediction loses a place instead of building through something.
- Club block (r3_estates.build_club, frame facing south): clubhouse footprint x +/-2100, y +700..+2300 and
  its plinth x +/-2250, terrace x +/-2000, y -120..+680, parking cars y -980..-420, putting green
  x +/-1700, y -3300..-1100, green lamps y -3450. Free ground: the east and west lawn flanks beside the
  plinth, and the strip south of the green.
- Park block (r3_estates.build_park): fountain plaza 2600 x 2600 at the block centre, lawn quadrants beyond
  the hedges at +/-1560. The pavilion and tea terraces stand on the SE and NW lawn quadrants, clear of the
  hedges; the fountain lounge stands on the plaza paving itself, each piece ground-traced and checked.
- Gatehouse block (r3_estates.build_gatehouse): the gate mansion lot is x +/-1700, y -1250..+2850; the east
  lodge stands at x +1050..+1950, y -3400..-2600 with the entry wall at y -4035. The lodge lounge stands on
  the lawn east of that lodge, outside the mansion lot.

What it builds (7 places max, all on low stone decks following the ground: top 30 cm above the highest
sampled ground, never more than 100 cm above the lowest, so no edge needs a rail; one stone step at the
entry side):
1. HARROW TERRACE BAR - club east flank deck: bar with back-bar and lit bottles shaded by umbrellas at its
   ends, six stools, a fire-pit lounge, two dining tables with umbrellas, planters, a palm, string lights.
2. POOL CABANAS - club west flank deck: a raised pool with perimeter coping round open water, two curtained
   cabanas facing it, loungers and umbrellas, a small drinks counter, string lights over the water.
3. THE GREEN LOUNGE - south of the putting green: benches facing the green, a fire-pit lounge, a drinks
   counter at the west end, a dining table, planters, a palm, string lights.
4. PAVILION LOUNGE - park SE lawn quadrant: a slatted pergola pavilion over a fire-pit lounge, a bar
   counter at its east edge, a dining table, planters, a palm, string lights.
5. GARDEN TEA TERRACE - park NW lawn quadrant: three dining tables with chairs and umbrellas, a small
   drinks counter, a bench, a lounge-chair pair, planters, a palm, string lights.
6. FOUNTAIN TERRACE - park fountain plaza south edge (no deck: furniture on the plaza paving): sofa facing
   the fountain across a fire pit, lounge chairs, a dining table, planters and a lit sign.
7. LODGE GARDEN LOUNGE - gatehouse block lawn east of the east lodge: fire-pit lounge, a bar counter, a
   dining table, a bench facing into the garden, planters, a palm, string lights.

Run in the live editor (PC session only, after job 193 r3_estates):
    py "Scripts/hang_estates.py"
Log: hang_estates.txt next to this script.
Model: Muse Ember 1.1 Free

Photoreal pass (pass_hang_estates, job 466) by Muse Spark 1.3 Contributor: same prefix (hesx_),
same folder, same seven places at the same spots; ground sampling and Clearance checks kept, no piece
moved past its already-claimed box, no new lights. What changed: (1) bar and plaza sign poles now stand
just outside the sign panel ends (the panels were wider than the pole spacing, so the poles clipped the
panel); (2) fountain-plaza planter claim boxes now match the planters' rotated footprint (they were
transposed: claimed long-in-x for every rotation); (3) run() resets the log, counts and light/wire
budgets so a second run in the same editor session rebuilds identically instead of skipping its lights;
(4) bar counters get a warm LED slot under the stone top and the back-bar shelves get brass front rails;
(5) umbrella canopies get a hanging valance lip; pergola posts get steel base plates; sign panels get
brass cap rails. No browns, no people, no new footprints.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "hesx_"
FOLDER = "City/Hangout/Estates"
ASSETS = "/Game/City/Hangout/Estates"
THEME = "estates"

DECK_LIFT = 30.0         # a deck top sits this far above the highest sampled ground (cm)
DECK_SLOPE = 70.0        # ground may vary at most this much under a deck (top ends <=100 cm over the lowest)
DECK_CHECK_H = 450.0     # clearance height over a deck: pergola, sign and festoon-pole tops (~320) plus margin
MAX_LIGHTS = 30          # shadowless point lights, budget for the whole job
SEED = 28411

PALM = "/Game/Exterior/Props/SM_ext_palm"      # on main: unreal/Content/Exterior/Props/SM_ext_palm.uasset
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"    # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset

# Places in build order. candidates are (dx, dy, w, d) relative to the block centre, tried in order with the
# same size; the first that ground-samples flat and passes Clearance wins. dx/dy are world offsets.
PLACES = [
    {"key": "terrace_bar", "name": "HARROW TERRACE BAR", "block": "country_club", "step": "W",
     "candidates": [(3250.0, 600.0, 1800.0, 2400.0), (3250.0, 1100.0, 1800.0, 2400.0),
                    (3200.0, 100.0, 1800.0, 2400.0)]},
    {"key": "pool_cabanas", "name": "POOL CABANAS", "block": "country_club", "step": "S",
     "candidates": [(-3250.0, 600.0, 1900.0, 2600.0), (-3250.0, 200.0, 1900.0, 2600.0),
                    (-3200.0, 1000.0, 1900.0, 2600.0)]},
    {"key": "green_lounge", "name": "THE GREEN LOUNGE", "block": "country_club", "step": "S",
     "candidates": [(0.0, -3950.0, 2600.0, 800.0), (400.0, -3900.0, 2600.0, 800.0),
                    (-400.0, -3900.0, 2600.0, 800.0)]},
    {"key": "pavilion", "name": "PAVILION LOUNGE", "block": "estate_park", "step": "S",
     "candidates": [(2850.0, -2700.0, 2200.0, 1800.0), (2750.0, -2600.0, 2200.0, 1800.0),
                    (2850.0, -2500.0, 2200.0, 1800.0)]},
    {"key": "tea_terrace", "name": "GARDEN TEA TERRACE", "block": "estate_park", "step": "S",
     "candidates": [(-2850.0, 2700.0, 2000.0, 1600.0), (-2750.0, 2600.0, 2000.0, 1600.0),
                    (-2850.0, 2500.0, 2000.0, 1600.0)]},
    {"key": "lodge_lounge", "name": "LODGE GARDEN LOUNGE", "block": "gatehouse", "step": "S",
     "candidates": [(3100.0, -3000.0, 1800.0, 1600.0), (3050.0, -2800.0, 1800.0, 1600.0),
                    (3000.0, -3200.0, 1800.0, 1600.0)]},
]

L = []
placed = {}
LIGHTS = [0]
WIRE_N = [0]
CUR_SPAWNED = []         # light/text actors made by the place currently building (rolled back on failure)


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
NO_SHADOW_MATS = ("glass", "water", "glow", "flame", "coal", "bulb", "bottle")


def ism_actor(label, sm, mat_list, transforms, no_shadow=False):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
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
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    if no_shadow:
        try:
            comp.set_editor_property("cast_shadow", False)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {label}: cast_shadow not set ({e})")
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """One InstancedStaticMeshComponent actor per (part, mesh): transforms queued, flushed once at the end."""

    def __init__(self):
        self.q = {}

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, s=1.0, no_shadow=False):
        ent = self.q.setdefault((key, sm, no_shadow), (mat, []))
        ent[1].append(xform(x, y, z, yaw, s))

    def merge(self, other):
        for k, ts in other.q.items():
            ent = self.q.setdefault(k, (ts[0], []))
            ent[1].extend(ts[1])

    def flush(self):
        n = 0
        for (key, sm, no_shadow), (mat, ts) in self.q.items():
            ism_actor(key, sm, [mat], ts, no_shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


def local(x, y, yaw, lx, ly):
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


def yaw_to(ax, ay, bx, by):
    """Yaw (deg) that faces from (ax, ay) toward (bx, by): local +x along the way."""
    return math.degrees(math.atan2(by - ay, bx - ax))


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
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


MAT = {}
MAT_OK = {}


def build_materials():
    specs = {
        "stone": ("M_Hesx_Limestone", (0.68, 0.65, 0.59), 0.62, 0.0, None),
        "stone_mid": ("M_Hesx_StoneMid", (0.50, 0.49, 0.46), 0.68, 0.0, None),
        "dark_stone": ("M_Hesx_DarkStone", (0.07, 0.07, 0.075), 0.35, 0.0, None),
        "white": ("M_Hesx_White", (0.82, 0.82, 0.80), 0.45, 0.0, None),
        "black_metal": ("M_Hesx_BlackMetal", (0.030, 0.030, 0.035), 0.40, 0.85, None),
        "steel": ("M_Hesx_Steel", (0.56, 0.56, 0.57), 0.32, 1.0, None),
        "brass": ("M_Hesx_Brass", (0.55, 0.40, 0.16), 0.35, 1.0, None),
        "fabric": ("M_Hesx_FabricCream", (0.72, 0.69, 0.62), 0.92, 0.0, None),
        "canvas": ("M_Hesx_CanvasCream", (0.80, 0.77, 0.69), 0.90, 0.0, None),
        "slate": ("M_Hesx_FabricSlate", (0.24, 0.27, 0.31), 0.90, 0.0, None),
        "fabric_white": ("M_Hesx_FabricWhite", (0.84, 0.83, 0.81), 0.85, 0.0, None),
        "soil": ("M_Hesx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, None),
        "tile": ("M_Hesx_PoolTile", (0.28, 0.52, 0.56), 0.25, 0.0, None),
        "water": ("M_Hesx_PoolWater", (0.015, 0.17, 0.25), 0.06, 0.0, 0.5),
        "glow": ("M_Hesx_GlowWarm", (1.00, 0.62, 0.28), 0.40, 0.0, 3.0),
        "flame": ("M_Hesx_Flame", (1.00, 0.40, 0.06), 0.40, 0.0, 4.0),
        "coal": ("M_Hesx_Coal", (0.50, 0.12, 0.02), 0.80, 0.0, 1.2),
        "bottle_amber": ("M_Hesx_BottleAmber", (0.35, 0.16, 0.03), 0.15, 0.0, 0.4),
        "bottle_green": ("M_Hesx_BottleGreen", (0.05, 0.20, 0.08), 0.15, 0.0, 0.4),
        "bottle_clear": ("M_Hesx_BottleClear", (0.50, 0.55, 0.55), 0.10, 0.0, 0.3),
    }
    for key, (name, rgb, rough, metal, emit) in specs.items():
        MAT[key] = make_mat(name, rgb, rough, metal, emit)
        MAT_OK[key] = True
    MAT_OK["palm"] = unreal.EditorAssetLibrary.does_asset_exist(PALM)
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not MAT_OK["palm"]:
        log(f"{PALM} not found: no palms")
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: planters get soil only")


# ------------------------------------------------------------------ generated meshes (no engine primitives)
# The raw-mesh machinery of hang_rooftops.py / city_rooftops.py, copied here (nothing is imported across jobs):
# every furniture piece is a real mesh built once from raw triangles, chamfered boxes, lathes and bars, each
# carrying one material; a piece is a few meshes placed with one transform. Local frame: base at z 0, centred
# on x 0, y 0; seating local forward is +x (the sitter faces +x, the backrest is on the -x side).
FLIP = True      # triangle winding of the generated meshes (as hang_rooftops.py)


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _norm(a):
    ln = math.sqrt(_dot(a, a)) or 1.0
    return (a[0] / ln, a[1] / ln, a[2] / ln)


def _rot(yaw=0.0, pitch=0.0, roll=0.0):
    """3x3 rotation (roll about x, then pitch about y, then yaw about z), degrees."""
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    rz = ((cy, -sy, 0.0), (sy, cy, 0.0), (0.0, 0.0, 1.0))
    ry = ((cp, 0.0, sp), (0.0, 1.0, 0.0), (-sp, 0.0, cp))
    rx = ((1.0, 0.0, 0.0), (0.0, cr, -sr), (0.0, sr, cr))

    def mul(a, b):
        return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    return mul(rz, mul(ry, rx))


def _apply(m, p):
    return (m[0][0] * p[0] + m[0][1] * p[1] + m[0][2] * p[2],
            m[1][0] * p[0] + m[1][1] * p[1] + m[1][2] * p[2],
            m[2][0] * p[0] + m[2][1] * p[1] + m[2][2] * p[2])


class MD:
    """Raw mesh data. Each triangle keeps how it should face: ("away", point) for convex parts, ("out" / "in", axis
    point) for the walls of round parts round a vertical axis, ("dir", vector) for flat faces. build() turns every
    triangle to match, so the builders below need not care about winding."""

    def __init__(self):
        self.v, self.uv, self.t = [], [], []

    def _vert(self, p, uv=(0.0, 0.0)):
        self.v.append(tuple(float(c) for c in p))
        self.uv.append(uv)
        return len(self.v) - 1

    def quad(self, ps, face):
        i = [self._vert(p, u) for p, u in zip(ps, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))]
        self.t += [(i[0], i[1], i[2], face), (i[0], i[2], i[3], face)]

    def add(self, other, off=(0.0, 0.0, 0.0), yaw=0.0, pitch=0.0, roll=0.0):
        """Copy another MD in, rotated (degrees) and moved."""
        m = _rot(yaw, pitch, roll)
        base = len(self.v)
        for p, u in zip(other.v, other.uv):
            q = _apply(m, p)
            self._vert((q[0] + off[0], q[1] + off[1], q[2] + off[2]), u)
        for a, b, c, (mode, ref) in other.t:
            if mode == "dir":
                ref2 = _apply(m, ref)
            else:
                q = _apply(m, ref)
                ref2 = (q[0] + off[0], q[1] + off[1], q[2] + off[2])
            if mode in ("out", "in") and (abs(pitch) > 1e-6 or abs(roll) > 1e-6):
                mode = "away" if mode == "out" else mode    # only yaw keeps an axis vertical; tipped round parts are
            self.t.append((a + base, b + base, c + base, (mode, ref2)))    # closed and convex enough for "away"
        return self

    # -- convex parts
    def box(self, x0, x1, y0, y1, z0, z1, e=1.0):
        """A box with every edge chamfered by e (hard edges: each face, strip and corner has its own vertices)."""
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        e = max(0.0, min(e, sx / 2.2, sy / 2.2, sz / 2.2))
        a, b, c = sx / 2.0, sy / 2.0, sz / 2.0
        A, B, C = a - e, b - e, c - e
        o = ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0)
        face = ("away", o)

        def Pp(x, y, z):
            return (o[0] + x, o[1] + y, o[2] + z)
        for s in (-1.0, 1.0):
            self.quad([Pp(s * a, -B, -C), Pp(s * a, B, -C), Pp(s * a, B, C), Pp(s * a, -B, C)], face)
            self.quad([Pp(-A, s * b, -C), Pp(A, s * b, -C), Pp(A, s * b, C), Pp(-A, s * b, C)], face)
            self.quad([Pp(-A, -B, s * c), Pp(A, -B, s * c), Pp(A, B, s * c), Pp(-A, B, s * c)], face)
        if e <= 0.0:
            return self
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                self.quad([Pp(s1 * a, s2 * B, -C), Pp(s1 * A, s2 * b, -C),
                           Pp(s1 * A, s2 * b, C), Pp(s1 * a, s2 * B, C)], face)
                self.quad([Pp(s1 * a, -B, s2 * C), Pp(s1 * A, -B, s2 * c),
                           Pp(s1 * A, B, s2 * c), Pp(s1 * a, B, s2 * C)], face)
                self.quad([Pp(-A, s1 * b, s2 * C), Pp(-A, s1 * B, s2 * c),
                           Pp(A, s1 * B, s2 * c), Pp(A, s1 * b, s2 * C)], face)
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                for s3 in (-1.0, 1.0):
                    i = [self._vert(Pp(s1 * a, s2 * B, s3 * C)), self._vert(Pp(s1 * A, s2 * b, s3 * C)),
                         self._vert(Pp(s1 * A, s2 * B, s3 * c))]
                    self.t.append((i[0], i[1], i[2], face))
        return self

    def bar(self, p0, p1, w, h=None, up=(0.0, 0.0, 1.0)):
        """A straight bar of w x h section from p0 to p1 (a strut, a rail, a rung, a cable)."""
        h = w if h is None else h
        d = _norm(_sub(p1, p0))
        s = _cross(d, up)
        if _dot(s, s) < 1e-6:
            s = _cross(d, (1.0, 0.0, 0.0))
        s = _norm(s)
        t = _cross(s, d)
        return self.prism(p0, p1, (s[0] * w / 2, s[1] * w / 2, s[2] * w / 2),
                          (t[0] * h / 2, t[1] * h / 2, t[2] * h / 2))

    def prism(self, p0, p1, sv, tv):
        """A four-sided prism along p0 -> p1 whose section has half-axes sv and tv (tilted blades use this)."""
        mid = ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0)
        face = ("away", mid)

        def corner(p, i, j):
            return (p[0] + i * sv[0] + j * tv[0], p[1] + i * sv[1] + j * tv[1], p[2] + i * sv[2] + j * tv[2])
        ring = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        for k in range(4):
            i0, j0 = ring[k]
            i1, j1 = ring[(k + 1) % 4]
            self.quad([corner(p0, i0, j0), corner(p0, i1, j1), corner(p1, i1, j1), corner(p1, i0, j0)], face)
        self.quad([corner(p0, i, j) for i, j in ring], face)
        self.quad([corner(p1, i, j) for i, j in ring], face)
        return self

    # -- round parts round a vertical axis at (cx, cy)
    def lathe(self, cx, cy, prof, n=24, top=True, bottom=False, inner=False):
        """A smooth round wall through prof [(z, r)] bottom to top; top/bottom caps on request. inner: the wall faces
        the axis (the inside of a stack or a shroud)."""
        rows = []
        for (z, r) in prof:
            rows.append([self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z),
                                    (j / float(n), z / 100.0)) for j in range(n + 1)])
        face = ("in" if inner else "out", (cx, cy, 0.0))
        for i in range(len(rows) - 1):
            for j in range(n):
                a, b, c, d = rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]
                self.t += [(a, b, c, face), (a, c, d, face)]
        for cap, (z, r), up in ((top, prof[-1], 1.0), (bottom, prof[0], -1.0)):
            if cap and r > 0.01:
                self.disc(cx, cy, z, r, n, up)
        return self

    def cyl(self, cx, cy, z0, z1, r, n=24, top=True, bottom=False):
        return self.lathe(cx, cy, [(z0, r), (z1, r)], n, top, bottom)

    def disc(self, cx, cy, z, r, n=24, up=1.0):
        c = self._vert((cx, cy, z))
        rim = [self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z))
               for j in range(n)]
        for j in range(n):
            self.t.append((c, rim[j], rim[(j + 1) % n], ("dir", (0.0, 0.0, up))))
        return self

    def tube(self, cx, cy, z0, z1, ro, ri, n=24):
        """A hollow round wall (a stool footring, a fire-pit rim): outside, inside, top and bottom rims."""
        self.lathe(cx, cy, [(z0, ro), (z1, ro)], n, top=False)
        self.lathe(cx, cy, [(z0, ri), (z1, ri)], n, top=False, inner=True)
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            self.quad([(cx + ri * c0, cy + ri * s0, z1), (cx + ro * c0, cy + ro * s0, z1),
                       (cx + ro * c1, cy + ro * s1, z1), (cx + ri * c1, cy + ri * s1, z1)], ("dir", (0.0, 0.0, 1.0)))
            self.quad([(cx + ri * c0, cy + ri * s0, z0), (cx + ro * c0, cy + ro * s0, z0),
                       (cx + ro * c1, cy + ro * s1, z0), (cx + ri * c1, cy + ri * s1, z0)], ("dir", (0.0, 0.0, -1.0)))
        return self


def oriented(md):
    """Every triangle of md as (a, b, c) with cross(b - a, c - a) pointing the way its facing rule says."""
    out = []
    for a, b, c, (mode, ref) in md.t:
        pa, pb, pc = md.v[a], md.v[b], md.v[c]
        n = _cross(_sub(pb, pa), _sub(pc, pa))
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        if mode == "dir":
            want = ref
        elif mode in ("out", "in"):
            want = (cen[0] - ref[0], cen[1] - ref[1], 0.0)
            if mode == "in":
                want = (-want[0], -want[1], 0.0)
        else:
            want = _sub(cen, ref)
        out.append((a, b, c) if _dot(n, want) >= 0.0 else (a, c, b))
    return out


MESH_TRIS = {}
MESHES = {}


def mesh_asset(name, md):
    """A static mesh asset ASSETS/name from an MD (hang_rooftops.mesh_asset, with MD's facing rule)."""
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError(f"could not create mesh {path}")
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(md.v))
    d.reserve_new_vertex_instances(len(md.v))
    d.reserve_new_triangles(len(md.t))
    vi = []
    for (x, y, z), (u, v) in zip(md.v, md.uv):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in oriented(md):
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    for _ in range(max(1, sm.get_num_sections(0)) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    MESH_TRIS[name] = len(md.t)
    return sm


def mesh_of(key, md):
    """The cached SM_Hesx_<Key> asset for a part key."""
    name = "SM_Hesx_" + "".join(w.capitalize() for w in key.split("_"))
    if name not in MESHES:
        MESHES[name] = mesh_asset(name, md)
    return MESHES[name]


# ---- furniture meshes (local frame: base z 0, centred x/y, seating faces +x)
def tilted_box(sx, sy, sz):
    """A box centred on the origin, size sx x sy x sz (pitched by the caller via MD.add, for back cushions)."""
    return MD().box(-sx / 2, sx / 2, -sy / 2, sy / 2, -sz / 2, sz / 2, min(2.0, sx / 4.0))


def m_sofa():
    frame = MD()
    frame.box(-42, 40, -105, 105, 14, 36, 2.0)                       # base
    frame.box(-42, -28, -105, 105, 36, 80, 2.0)                       # back frame
    for sy in (-1.0, 1.0):
        frame.box(-42, 42, (95 if sy > 0 else -105), (105 if sy > 0 else -95), 36, 64, 1.5)   # arms
    steel = MD()
    for sx in (-34.0, 32.0):
        for sy in (-92.0, 92.0):
            steel.box(sx - 3, sx + 3, sy - 3, sy + 3, 0, 14, 0.6)
    fabric = MD()
    for sy in (-51.5, 51.5):                                          # two seat cushions
        fabric.box(-28, 38, sy - 48, sy + 48, 36, 51, 3.0)
        fabric.add(tilted_box(14, 92, 42), (-23, sy, 60), pitch=-12.0)   # back cushions, leaning back
    return [("sofa_frame", frame, "black_metal"), ("sofa_steel", steel, "steel"), ("sofa_fabric", fabric, "fabric")]


def m_lounge_chair():
    frame = MD()
    frame.box(-45, 45, -42, 42, 16, 34, 2.0)                          # seat frame
    for sy in (-42, 42):
        frame.box(-32, 30, sy - 3 if sy < 0 else sy - 3, sy + 3, 34, 58, 1.2)   # arms (sy-3..sy+3 both sides)
    frame.add(MD().box(-4, 4, -42, 42, -33, 33, 1.5), (-36, 0, 62), pitch=-38.0)  # back shell, tilted
    steel = MD()
    for sx in (-36.0, 36.0):
        for sy in (-34.0, 34.0):
            steel.box(sx - 3, sx + 3, sy - 3, sy + 3, 0, 16, 0.6)
    fabric = MD()
    fabric.box(-18, 44, -38, 38, 34, 48, 3.0)                         # seat cushion
    fabric.add(tilted_box(11, 76, 56), (-27, 0, 63), pitch=-38.0)   # back cushion
    return [("chair_frame", frame, "black_metal"), ("chair_steel", steel, "steel"), ("chair_fabric", fabric, "slate")]


def m_coffee_table():
    top = MD().box(-62, 62, -31, 31, 40, 46, 1.5)
    legs = MD()
    legs.box(-54, 54, -24, 24, 12, 16, 0.6)                           # lower shelf
    for sx in (-50.0, 50.0):
        for sy in (-20.0, 20.0):
            legs.box(sx - 2.5, sx + 2.5, sy - 2.5, sy + 2.5, 0, 40, 0.4)
    return [("ctable_top", top, "stone"), ("ctable_frame", legs, "black_metal")]


def m_side_table():
    top = MD().cyl(0.0, 0.0, 52, 57, 30, 24)
    stem = MD().cyl(0.0, 0.0, 6, 52, 4, 16).cyl(0.0, 0.0, 0, 6, 19, 24)
    return [("stable_top", top, "stone"), ("stable_stem", stem, "black_metal")]


def m_dining_table():
    top = MD().cyl(0.0, 0.0, 72, 78, 58, 32)
    ped = MD().lathe(0.0, 0.0, [(0.0, 27.0), (5.0, 27.0), (8.0, 12.0), (62.0, 9.0), (70.0, 14.0)], 24, top=True)
    return [("dtable_top", top, "white"), ("dtable_ped", ped, "black_metal")]


def m_dining_chair():
    fabric = MD()
    fabric.box(-22, 22, -22, 22, 44, 50, 2.5)                         # seat
    fabric.add(tilted_box(8, 42, 50), (-25, 0, 72), pitch=-10.0)  # backrest
    steel = MD()
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            steel.box(sx - 2, sx + 2, sy - 2, sy + 2, 0, 44, 0.4)
    return [("dchair_fabric", fabric, "slate"), ("dchair_steel", steel, "steel")]


def m_stool():
    metal = MD()
    metal.cyl(0.0, 0.0, 7, 76, 4.5, 16)                              # stem, base to seat underside
    metal.cyl(0.0, 0.0, 0, 7, 24, 24)                                 # base disc
    metal.tube(0.0, 0.0, 27, 31, 18, 15.5, 24)                        # footring
    for a in (0.0, 90.0, 180.0, 270.0):                               # spokes tying the ring to the stem
        r = math.radians(a)
        metal.bar((0.0, 0.0, 29.0), (16 * math.cos(r), 16 * math.sin(r), 29.0), 3.0)
    seat = MD().cyl(0.0, 0.0, 76, 84, 21, 24)
    back = MD()
    back.add(tilted_box(6, 40, 24), (-20, 0, 95), pitch=-8.0)         # low backrest on the -x side
    back.bar((-19.0, -14.0, 84.0), (-21.0, -12.0, 92.0), 3.0)         # its two supports from the seat edge
    back.bar((-19.0, 14.0, 84.0), (-21.0, 12.0, 92.0), 3.0)
    return [("stool_metal", metal, "black_metal"), ("stool_seat", seat, "fabric"), ("stool_back", back, "black_metal")]


def m_bar_counter(ln):
    body = MD()
    body.box(-35, 35, -ln / 2, ln / 2, 8, 104, 2.0)                   # dark-metal body
    body.box(-30, 30, -ln / 2 + 6, ln / 2 - 6, 0, 8, 0.8)             # kick recess
    fins = MD()
    y = -ln / 2 + 24
    while y <= ln / 2 - 24:                                           # vertical fins proud of the front (+x)
        fins.box(35, 40, y - 3, y + 3, 10, 100, 0.6)
        y += 18.0
    fins.box(38, 44, -ln / 2 + 10, ln / 2 - 10, 22, 27, 0.8)           # footrail
    top = MD().box(-46, 46, -ln / 2 - 6, ln / 2 + 6, 104, 111, 1.5)   # stone top, overhang both faces
    led = MD().box(34.0, 37.5, -ln / 2 + 8, ln / 2 - 8, 94, 99, 0.4)   # warm slot under the top's front lip
    return [(f"bar_body{int(ln)}", body, "black_metal"), (f"bar_fins{int(ln)}", fins, "steel"),
            (f"bar_top{int(ln)}", top, "stone"), (f"bar_led{int(ln)}", led, "glow")]


def m_back_bar(ln):
    frame = MD()
    for sy in (-1.0, 1.0):                                            # end panels
        frame.box(-20, 20, sy * (ln / 2 - 5) - 5, sy * (ln / 2 - 5) + 5, 0, 212, 1.5)
    frame.box(-20, -16, -ln / 2, ln / 2, 0, 212, 0.8)                 # back panel
    frame.box(-20, 20, -ln / 2, ln / 2, 206, 214, 1.2)                # top
    shelves = MD()
    for z in (58, 108, 158):                                          # three bottle shelves
        shelves.box(-16, 17, -ln / 2 + 6, ln / 2 - 6, z, z + 4, 0.6)
    rails = MD()
    for z in (58, 108, 158):                                          # brass label rail on each shelf front
        rails.box(17, 20, -ln / 2 + 6, ln / 2 - 6, z, z + 4, 0.5)
    strip = MD().box(14, 17, -ln / 2 + 10, ln / 2 - 10, 196, 199, 0.5)   # warm strip under the top
    return [(f"back_frame{int(ln)}", frame, "black_metal"), (f"back_shelf{int(ln)}", shelves, "dark_stone"),
            (f"back_rail{int(ln)}", rails, "brass"), (f"back_strip{int(ln)}", strip, "glow")]


def m_bottle():
    prof = [(0.0, 4.2), (20.0, 4.2), (24.0, 3.4), (29.0, 1.5), (32.0, 1.3)]
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), None)]   # material set per batch below


def m_pergola(span_y, span_x):
    posts = MD()
    plates = MD()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            posts.box(sx * span_x / 2 - 7, sx * span_x / 2 + 7, sy * span_y / 2 - 7, sy * span_y / 2 + 7, 0, 282, 1.2)
            plates.box(sx * span_x / 2 - 10, sx * span_x / 2 + 10, sy * span_y / 2 - 10,
                       sy * span_y / 2 + 10, 0, 6, 0.5)               # steel base plate under each post
    beams = MD()
    for sy in (-1.0, 1.0):                                            # front/back beams along x (full width)
        beams.box(-span_x / 2 - 10, span_x / 2 + 10, sy * span_y / 2 - 8, sy * span_y / 2 + 8, 272, 290, 1.2)
    for sx in (-1.0, 1.0):                                            # side beams along y, butted between the front/back
        beams.box(sx * span_x / 2 - 8, sx * span_x / 2 + 8, -span_y / 2 + 8, span_y / 2 - 8, 272, 290, 1.2)
    slats = MD()
    x = -span_x / 2 - 6
    while x <= span_x / 2 + 6:                                        # slats across x, gaps between
        slats.box(x, x + 9, -span_y / 2 - 14, span_y / 2 + 14, 290, 298, 0.8)
        x += 34.0
    return [(f"perg_post{int(span_x)}x{int(span_y)}", posts, "black_metal"),
            (f"perg_base{int(span_x)}x{int(span_y)}", plates, "steel"),
            (f"perg_beam{int(span_x)}x{int(span_y)}", beams, "black_metal"),
            (f"perg_slat{int(span_x)}x{int(span_y)}", slats, "dark_stone")]


def m_umbrella():
    base = MD().cyl(0.0, 0.0, 0, 10, 27, 24)
    pole = MD().cyl(0.0, 0.0, 8, 240, 3.2, 12)
    canopy = MD().lathe(0.0, 0.0, [(214.0, 178.5), (230.0, 176.0), (242.0, 122.0), (252.0, 62.0),
                                    (260.0, 10.0)], 12, top=True)   # short valance lip hanging off the edge
    canopy.cyl(0.0, 0.0, 258, 270, 2.2, 8)
    return [("umb_base", base, "dark_stone"), ("umb_pole", pole, "steel"), ("umb_canopy", canopy, "canvas")]


def m_planter_long(ln=240):
    stone = MD().box(-ln / 2, ln / 2, -27, 27, 0, 52, 2.0)
    cope = MD()
    cope.box(-ln / 2 - 3, ln / 2 + 3, -33, -27, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, ln / 2 + 3, 27, 33, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, -ln / 2 + 3, -27, 27, 52, 58, 0.8)
    cope.box(ln / 2 - 3, ln / 2 + 3, -27, 27, 52, 58, 0.8)
    soil = MD().box(-ln / 2 + 4, ln / 2 - 4, -23, 23, 48, 54, 0.5)
    return [("planter_stone", stone, "stone_mid"), ("planter_cope", cope, "stone"),
            ("planter_soil", soil, "soil")]


def m_planter_box(s=95):
    stone = MD().box(-s / 2, s / 2, -s / 2, s / 2, 0, 52, 2.0)
    cope = MD()
    cope.box(-s / 2 - 3, s / 2 + 3, -s / 2 - 3, -s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, s / 2 + 3, s / 2 - 3, s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, -s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    cope.box(s / 2 - 3, s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    soil = MD().box(-s / 2 + 5, s / 2 - 5, -s / 2 + 5, s / 2 - 5, 48, 54, 0.5)
    return [("pbox_stone", stone, "stone_mid"), ("pbox_cope", cope, "stone"), ("pbox_soil", soil, "soil")]


def m_fire_pit():
    bowl = MD().lathe(0.0, 0.0, [(0.0, 32.0), (8.0, 36.0), (30.0, 52.0), (40.0, 58.0)], 28, top=False, bottom=True)
    rim = MD().tube(0.0, 0.0, 38, 44, 62, 55, 28)                     # brass rim
    coals = MD().cyl(0.0, 0.0, 18, 34, 54, 24)                        # fills the bowl, plugs the see-through ring
    logs = MD()
    for a in (15.0, 75.0, 135.0):
        r = math.radians(a)
        logs.bar((-34 * math.cos(r), -34 * math.sin(r), 36.0), (34 * math.cos(r), 34 * math.sin(r), 38.0), 9.0)
    flame = MD().lathe(0.0, 0.0, [(34.0, 24.0), (46.0, 15.0), (62.0, 7.0), (78.0, 1.5)], 16, top=False)
    return [("fire_bowl", bowl, "black_metal"), ("fire_rim", rim, "brass"), ("fire_coal", coals, "coal"),
            ("fire_logs", logs, "dark_stone"), ("fire_flame", flame, "flame")]


def m_lounger():
    frame = MD()
    frame.box(-92, 92, -32, 32, 22, 30, 1.2)                          # white frame deck
    for sx in (-78.0, 78.0):
        for sy in (-26.0, 26.0):
            frame.box(sx - 4, sx + 4, sy - 4, sy + 4, 0, 22, 0.6)
    fabric = MD()
    fabric.box(-90, 90, -29, 29, 30, 39, 2.5)                         # mattress
    fabric.add(tilted_box(58, 54, 9), (-66, 0, 54), pitch=-32.0)  # raised head section
    fabric.box(-88, -62, -17, 17, 39, 47, 2.5)                        # pillow, flat at the head end
    return [("lounge_frame", frame, "white"), ("lounge_fabric", fabric, "fabric_white")]


def m_cabana():
    posts = MD()
    for sx in (-112.0, 112.0):
        for sy in (-86.0, 86.0):
            posts.box(sx - 4, sx + 4, sy - 4, sy + 4, 0, 232, 0.8)
    roof = MD().box(-128, 128, -102, 102, 232, 240, 3.0)
    curtains = MD()
    curtains.box(-114, -110, -86, 86, 24, 230, 0.5)                   # back curtain (-x)
    curtains.box(-114, 40, 82, 86, 24, 230, 0.5)                      # side curtain (+y, partial)
    bed = MD()
    bed.box(-98, 98, -72, 72, 18, 30, 1.5)                            # daybed base
    matt = MD().box(-94, 94, -68, 68, 30, 43, 3.0)
    matt.box(-92, -58, -30, -4, 43, 52, 2.5)                          # pillows at the head (-x)
    matt.box(-92, -58, 4, 30, 43, 52, 2.5)
    return [("cab_post", posts, "black_metal"), ("cab_roof", roof, "canvas"),
            ("cab_curtain", curtains, "slate"), ("cab_bed", bed, "white"), ("cab_matt", matt, "fabric")]


def m_bench(ln=200):
    top = MD().box(-20, 20, -ln / 2, ln / 2, 42, 49, 1.5)
    legs = MD()
    for sy in (-1.0, 1.0):
        legs.box(-16, 16, sy * (ln / 2 - 22) - 7, sy * (ln / 2 - 22) + 7, 0, 42, 1.0)
    return [("bench_top", top, "stone"), ("bench_leg", legs, "black_metal")]


def m_sign_panel(ln):
    panel = MD().box(-3, 3, -ln / 2, ln / 2, -32, 64, 0.8)
    rails = MD()
    rails.box(-4.5, 4.5, -ln / 2 - 4, ln / 2 + 4, 58, 66, 0.5)        # brass cap rail over the panel top
    rails.box(-4.5, 4.5, -ln / 2 - 4, ln / 2 + 4, -38, -30, 0.5)      # and under its bottom edge
    return [(f"sign{int(ln)}", panel, "dark_stone"), (f"signrail{int(ln)}", rails, "brass")]


def m_festoon_pole():
    return [("fpole", MD().cyl(0.0, 0.0, 0, 6, 16, 16).cyl(0.0, 0.0, 6, 312, 3.6, 12).cyl(0.0, 0.0, 306, 318, 6, 12), "black_metal")]


def m_bulb():
    bulb = MD().lathe(0.0, 0.0, [(0.0, 1.2), (3.0, 4.4), (7.0, 4.8), (11.0, 2.6), (13.0, 1.2)], 10, top=False)
    return [("bulb", bulb, "glow")]


def m_pool(w=1300, d=620):
    """Raised pool: perimeter walls in pale stone, tiled inner faces, wide coping strips round an open centre,
    water slab top below the coping (the water shows; nothing is buried in a solid deck)."""
    t = 26.0
    walls = MD()
    walls.box(-w / 2, w / 2, -d / 2, -d / 2 + t, 0, 42, 1.5)
    walls.box(-w / 2, w / 2, d / 2 - t, d / 2, 0, 42, 1.5)
    walls.box(-w / 2, -w / 2 + t, -d / 2 + t, d / 2 - t, 0, 42, 1.5)
    walls.box(w / 2 - t, w / 2, -d / 2 + t, d / 2 - t, 0, 42, 1.5)
    inner = MD()
    it = 3.0
    inner.box(-w / 2 + t, w / 2 - t, -d / 2 + t, -d / 2 + t + it, 0, 42, 0.3)
    inner.box(-w / 2 + t, w / 2 - t, d / 2 - t - it, d / 2 - t, 0, 42, 0.3)
    inner.box(-w / 2 + t, -w / 2 + t + it, -d / 2 + t, d / 2 - t, 0, 42, 0.3)
    inner.box(w / 2 - t - it, w / 2 - t, -d / 2 + t, d / 2 - t, 0, 42, 0.3)
    coping = MD()
    cw = 40.0
    coping.box(-w / 2 - 6, w / 2 + 6, -d / 2 - 6, -d / 2 - 6 + cw, 42, 49, 1.2)
    coping.box(-w / 2 - 6, w / 2 + 6, d / 2 + 6 - cw, d / 2 + 6, 42, 49, 1.2)
    coping.box(-w / 2 - 6, -w / 2 - 6 + cw, -d / 2 + cw, d / 2 - cw, 42, 49, 1.2)
    coping.box(w / 2 + 6 - cw, w / 2 + 6, -d / 2 + cw, d / 2 - cw, 42, 49, 1.2)
    water = MD().box(-w / 2 + t + it, w / 2 - t - it, -d / 2 + t + it, d / 2 - t - it, 4, 34, 0.5)
    floor = MD().box(-w / 2 + t + it, w / 2 - t - it, -d / 2 + t + it, d / 2 - t - it, 0, 4, 0.3)
    ladder = MD()
    for sx in (-1.0, 1.0):                                            # grab rails at the east end, over the coping
        ladder.bar((w / 2 - t - 14, sx * 24, 30.0), (w / 2 - t - 14, sx * 24, 78.0), 3.2)
        ladder.bar((w / 2 - t - 14, sx * 24, 78.0), (w / 2 - 4, sx * 24, 78.0), 3.2)
        ladder.bar((w / 2 - 4, sx * 24, 78.0), (w / 2 - 4, sx * 24, 44.0), 3.2)
    for z in (38.0, 56.0):
        ladder.bar((w / 2 - t - 14, -24, z), (w / 2 - t - 14, 24, z), 2.6)
    return [("pool_wall", walls, "stone_mid"), ("pool_inner", inner, "tile"), ("pool_cope", coping, "stone"),
            ("pool_water", water, "water"), ("pool_floor", floor, "tile"), ("pool_ladder", ladder, "steel")]


PARTS = {}


def build_pieces():
    """Every piece's meshes, as {piece: [(part key, mesh, material key)]}; bottle parts carry no material here
    (they are queued per colour at the back bars)."""
    specs = {
        "sofa": m_sofa(), "lounge_chair": m_lounge_chair(), "coffee_table": m_coffee_table(),
        "side_table": m_side_table(), "dining_table": m_dining_table(), "dining_chair": m_dining_chair(),
        "stool": m_stool(), "umbrella": m_umbrella(), "planter_long": m_planter_long(),
        "planter_box": m_planter_box(), "fire_pit": m_fire_pit(), "lounger": m_lounger(),
        "cabana": m_cabana(), "bench": m_bench(), "festoon_pole": m_festoon_pole(), "bulb": m_bulb(),
        "pool": m_pool(),
    }
    for ln in (400.0, 600.0, 800.0):
        specs[f"bar{int(ln)}"] = m_bar_counter(ln)
        specs[f"backbar{int(ln)}"] = m_back_bar(ln)
    for (sx, sy) in ((1200.0, 1100.0),):
        specs[f"pergola{int(sx)}x{int(sy)}"] = m_pergola(sy, sx)
    for ln in (420.0, 600.0):
        specs[f"sign{int(ln)}"] = m_sign_panel(ln)
    bottle_md = m_bottle()[0][1]
    specs["bottle"] = [("bottle", bottle_md, None)]
    for piece, parts in specs.items():
        PARTS[piece] = []
        for key, md, mk in parts:
            sm = mesh_of(key, md)
            PARTS[piece].append((key, sm, mk))
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))
    return PARTS


def m_deck(w, d):
    """Pavers (110 cm module, 2 cm joints, 5 cm thick) and a dark border strip, for a w x d deck."""
    pave = MD()
    nx = max(1, int(round(w / 110.0)))
    ny = max(1, int(round(d / 110.0)))
    pw, pd = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            x0, y0 = -w / 2 + i * pw, -d / 2 + j * pd
            pave.box(x0 + 1, x0 + pw - 1, y0 + 1, y0 + pd - 1, 0, 5, 0.4)
    border = MD()
    bw = 22.0
    border.box(-w / 2, w / 2, -d / 2, -d / 2 + bw, 0, 6, 0.5)
    border.box(-w / 2, w / 2, d / 2 - bw, d / 2, 0, 6, 0.5)
    border.box(-w / 2, -w / 2 + bw, -d / 2 + bw, d / 2 - bw, 0, 6, 0.5)
    border.box(w / 2 - bw, w / 2, -d / 2 + bw, d / 2 - bw, 0, 6, 0.5)
    return [(f"deck_pave{int(w)}x{int(d)}", pave, "stone"), (f"deck_bord{int(w)}x{int(d)}", border, "dark_stone")]


def deck_meshes(w, d):
    out = []
    for key, md, mk in m_deck(w, d):
        out.append((key, mesh_of(key, md), mk))
    return out


def box_mesh(key, w, d, h):
    """A plain chamfered stone block mesh (slabs and steps), base at z 0."""
    return mesh_of(key, MD().box(-w / 2, w / 2, -d / 2, d / 2, 0, h, min(1.5, h / 3.0)))


def place(b, piece, x, y, z, yaw=0.0, s=1.0):
    """Queue every part of a piece at (x, y, z) with the piece's yaw. Bottle colour is handled separately."""
    for key, sm, mk in PARTS[piece]:
        mat = MAT[mk] if mk else None
        b.mesh(key, sm, mat, x, y, z, yaw, s, no_shadow=(mk in NO_SHADOW_MATS if mk else False))
    count(piece)


def place_shrub(b, x, y, z, s):
    if MAT_OK.get("shrub"):
        b.mesh("shrub", SHRUB, None, x, y, z,
               random.Random(int(x * 3 + y * 7 + z) & 0x7FFFFFFF).uniform(0, 360), s)
        count("shrub")


def place_palm(b, x, y, z, s):
    if MAT_OK.get("palm"):
        b.mesh("palm", PALM, None, x, y, z,
               random.Random(int(x * 5 + y * 11) & 0x7FFFFFFF).uniform(0, 360), s)
        count("palm")


BOTTLE_MATS = ("bottle_amber", "bottle_green", "bottle_clear")


def bottles_on_shelf(b, cx, cy, z, yaw, ln, shelf_z, rng):
    """A row of lit bottles on one back-bar shelf. The shelf runs along local y; front faces local +x."""
    n = max(4, int(ln // 55))
    sm = PARTS["bottle"][0][1]
    for i in range(n):
        ly = -ln / 2 + 40 + (ln - 80) * (i + 0.5) / n + rng.uniform(-6, 6)
        wx, wy = local(cx, cy, yaw, 2, ly)
        mk = BOTTLE_MATS[rng.randrange(3)]
        # key carries the colour so each colour flushes as its own ISM actor (one material per actor)
        b.mesh(f"bottle_{mk}", sm, MAT[mk], wx, wy, z + shelf_z + 4, yaw, rng.uniform(0.9, 1.1), no_shadow=True)
    count("bottle_row", n)


# ------------------------------------------------------------------ lights and text
def point_light(label, x, y, z, cd, radius, temp=2700.0):
    if LIGHTS[0] >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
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
        CUR_SPAWNED.append(a)
        LIGHTS[0] += 1
        count("light")
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")


def spawn_text(label, text, x, y, z, yaw, size):
    """Lit name lettering just off a sign panel's face (yaw = the way the text faces, its outward normal)."""
    try:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", text)
        except Exception:  # noqa: BLE001
            c.set_text(text)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=214, b=160, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log(f"  text alignment not set for {label}: {e}")
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Text")
        CUR_SPAWNED.append(a)
        count("sign_text")
    except Exception as e:  # noqa: BLE001
        log(f"text {label} not made: {e}")


def flush_wire(b, wires, cx, cy, z):
    if not wires.t:
        return
    WIRE_N[0] += 1
    name = f"SM_Hesx_Wire{WIRE_N[0]}"
    sm = mesh_asset(name, wires)
    MESHES[name] = sm
    b.mesh(f"wire{WIRE_N[0]}", sm, MAT["black_metal"], cx, cy, z, 0.0, 1.0, no_shadow=True)
    count("wire_run")


# ------------------------------------------------------------------ shared place pieces
def put(b, piece, cx, cy, z, lx, ly, yaw=0.0, s=1.0):
    place(b, piece, cx + lx, cy + ly, z, yaw, s)


def planter_row(b, cx, cy, z, lx0, ly0, lx1, ly1, n, rng):
    """Long planters from (lx0, ly0) to (lx1, ly1) (axis-aligned runs), shrubs on the soil."""
    dx, dy = lx1 - lx0, ly1 - ly0
    for i in range(n):
        t = (i + 0.5) / n
        x, y = lx0 + dx * t, ly0 + dy * t
        yaw = 0.0 if abs(dy) < 1 else 90.0
        put(b, "planter_long", cx, cy, z, x, y, yaw)
        offs = []
        ln = math.hypot(dx, dy) / n
        for k in range(3):
            offs.append(-ln / 2 + 40 + (ln - 80) * (k + 0.5) / 3)
        for off in offs:
            wx, wy = local(cx + x, cy + y, yaw, off, 0)
            place_shrub(b, wx, wy, z + 54, rng.uniform(0.48, 0.60))


def dining_set(b, cx, cy, z, tx, ty, angles, umbrella_l=None):
    put(b, "dining_table", cx, cy, z, tx, ty, 0.0)
    for a in angles:
        chx, chy = local(tx, ty, 0.0, 108 * math.cos(math.radians(a)), 108 * math.sin(math.radians(a)))
        put(b, "dining_chair", cx, cy, z, chx, chy, a + 180.0)
    if umbrella_l is not None:
        put(b, "umbrella", cx, cy, z, umbrella_l[0], umbrella_l[1], 0.0)


def palm_box(b, cx, cy, z, lx, ly):
    put(b, "planter_box", cx, cy, z, lx, ly, 0.0)
    place_palm(b, cx + lx, cy + ly, z + 52, 0.55)


def bar_run(b, cx, cy, z, bx, by, fwd_yaw, ln, idx, name, rng):
    """A bar station in deck-local coords: back-bar with lit bottles behind the counter, stools in front of it
    (they face the bar), and its sign hung between two festoon poles in the working gap, facing into the deck.
    fwd_yaw is the way the counter front faces (into the seating). Bar length ln runs across the front."""
    r = math.radians(fwd_yaw)
    fx, fy = math.cos(r), math.sin(r)          # front direction
    px, py = -math.sin(r), math.cos(r)         # along the bar front (left)
    backx, backy = bx - fx * 145, by - fy * 145     # 90 cm working gap behind the counter
    put(b, f"backbar{int(ln)}", cx, cy, z, backx, backy, fwd_yaw)
    put(b, f"bar{int(ln)}", cx, cy, z, bx, by, fwd_yaw)
    n_stool = {400: 3, 600: 4, 800: 6}[int(ln)]
    for i in range(n_stool):
        lat = (i - (n_stool - 1) / 2.0) * 130.0
        put(b, "stool", cx, cy, z, bx + fx * 125 + px * lat, by + fy * 125 + py * lat, fwd_yaw + 180.0)
    for sz_ in (62, 112, 162):
        bottles_on_shelf(b, cx + backx, cy + backy, z, fwd_yaw, ln, sz_, rng)
    signx, signy = bx - fx * 75, by - fy * 75
    for lat in (-ln / 2 - 30.0, ln / 2 + 30.0):   # poles stand just outside the panel ends, clear of it
        put(b, "festoon_pole", cx, cy, z, signx + px * lat, signy + py * lat, 0.0)
    put(b, "sign420", cx, cy, z + 248, signx, signy, fwd_yaw)
    size = 36.0 if len(name) <= 16 else 30.0
    spawn_text(f"sign{idx}", name, cx + signx + fx * 6, cy + signy + fy * 6, z + 264, fwd_yaw, size)
    point_light(f"bar{idx}", cx + bx + fx * 150, cy + by + fy * 150, z + 220, 70.0, 800.0, 2700.0)
    count("bar_station")


def string_lights(b, cx, cy, z, runs):
    """Sagging bulb wires between (lx, ly, lz) points in deck-local coords (lz above the deck top). The caller
    places the festoon poles (or pergola posts) the runs hang from; pole tops are at lz 312."""
    wires = MD()
    for run in runs:
        for p0, p1 in zip(run[:-1], run[1:]):
            steps = max(4, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 60.0))
            prev = p0
            for i in range(1, steps + 1):
                t = i / float(steps)
                p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                     p0[2] + (p1[2] - p0[2]) * t - 55 * 4 * t * (1 - t))
                wires.bar(prev, p, 1.1)
                if i < steps:
                    b.mesh("bulb", PARTS["bulb"][0][1], MAT["glow"], cx + p[0], cy + p[1], z + p[2] - 13,
                           0.0, 1.0, no_shadow=True)
                    count("bulb")
                prev = p
    flush_wire(b, wires, cx, cy, z)


def corner_poles(b, cx, cy, z, pts):
    """Festoon poles at deck-local pts [(lx, ly)], returning their wire anchor points [(lx, ly, 312)]."""
    out = []
    for (lx, ly) in pts:
        put(b, "festoon_pole", cx, cy, z, lx, ly, 0.0)
        out.append((lx, ly, 312.0))
    return out


def fire_lounge(b, cx, cy, z, fx, fy, sofa_l, chair_ls, idx):
    """A fire pit with a sofa and lounge chairs facing it. sofa_l is its deck-local centre; chair_ls are centres.
    Facing is computed, so every seat looks at the fire."""
    put(b, "fire_pit", cx, cy, z, fx, fy, 0.0)
    put(b, "sofa", cx, cy, z, sofa_l[0], sofa_l[1], yaw_to(sofa_l[0], sofa_l[1], fx, fy))
    put(b, "coffee_table", cx, cy, z, (sofa_l[0] + fx) / 2.0, (sofa_l[1] + fy) / 2.0,
        yaw_to(sofa_l[0], sofa_l[1], fx, fy))
    for (lx, ly) in chair_ls:
        put(b, "lounge_chair", cx, cy, z, lx, ly, yaw_to(lx, ly, fx, fy))
    point_light(f"fire{idx}", cx + fx, cy + fy, z + 110, 65.0, 700.0, 2200.0)


# ------------------------------------------------------------------ decks on the ground
def sample_deck(clear, cx, cy, w, d):
    """(mn, mx) ground over a grid inset 120 cm inside a w x d deck, or None if any sample finds no ground."""
    nx = max(3, int(round(w / 550.0)) + 1)
    ny = max(3, int(round(d / 550.0)) + 1)
    zs = []
    for i in range(nx):
        for j in range(ny):
            lx = -w / 2 + 120 + (w - 240) * i / float(nx - 1)
            ly = -d / 2 + 120 + (d - 240) * j / float(ny - 1)
            gz = clear.ground(cx + lx, cy + ly)
            if gz is None:
                return None
            zs.append(gz)
    return min(zs), max(zs)


def validate_deck(clear, cx, cy, w, d, what):
    """A buildable deck site at (cx, cy): ground everywhere, varying by at most DECK_SLOPE, and clear up to
    DECK_CHECK_H over the footprint. Returns the site dict (already claimed) or None (logged)."""
    gs = sample_deck(clear, cx, cy, w, d)
    if gs is None:
        log(f"skip {what} deck at ({cx:.0f},{cy:.0f}): no ground under part of it")
        return None
    mn, mx = gs
    if mx - mn > DECK_SLOPE:
        log(f"skip {what} deck at ({cx:.0f},{cy:.0f}): ground varies {mx - mn:.0f} cm (max {DECK_SLOPE:.0f})")
        return None
    top = mx + DECK_LIFT
    if not clear.is_clear(cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, mn - 70.0, top + DECK_CHECK_H,
                          margin=25.0, what=f"{what} deck ({cx:.0f},{cy:.0f})"):
        return None
    clear.claim(cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, mn - 70.0, top + DECK_CHECK_H)
    return {"cx": cx, "cy": cy, "w": w, "d": d, "mn": mn, "mx": mx, "top": top}


def build_deck(b, clear, site, step_side):
    """Pavers and a stone slab under one deck (slab from below the lowest ground to under the pavers, so no
    edge floats on the slope), plus one stone step on the entry side. Returns the paver top z."""
    cx, cy, w, d, mn, top = site["cx"], site["cy"], site["w"], site["d"], site["mn"], site["top"]
    for key, sm, mk in deck_meshes(w, d):
        b.mesh(key, sm, MAT[mk], cx, cy, top - 5, 0.0, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    thick = (top - 5) - (mn - 60.0)
    slab = box_mesh(f"slab{int(w)}x{int(d)}x{int(thick)}", w, d, thick)
    b.mesh(f"slab{int(w)}x{int(d)}x{int(thick)}", slab, MAT["stone_mid"], cx, cy, mn - 60.0, 0.0, 1.0)
    count("deck")
    if step_side == "S":
        sx, sy, sw, sd = cx, cy - d / 2 - 25.0, 400.0, 50.0
    elif step_side == "N":
        sx, sy, sw, sd = cx, cy + d / 2 + 25.0, 400.0, 50.0
    elif step_side == "E":
        sx, sy, sw, sd = cx + w / 2 + 25.0, cy, 50.0, 400.0
    else:
        sx, sy, sw, sd = cx - w / 2 - 25.0, cy, 50.0, 400.0
    gz = clear.ground(sx, sy)
    if gz is None or gz >= top - 10.0:
        log(f"  deck step {step_side} at ({sx:.0f},{sy:.0f}): no step needed or no ground")
    elif not clear.is_clear(sx - sw / 2, sx + sw / 2, sy - sd / 2, sy + sd / 2, gz - 10.0, top,
                            margin=10.0, what=f"deck step {step_side} at ({sx:.0f},{sy:.0f})"):
        pass            # is_clear logged it; the deck stands without a step
    else:
        step_top = top - 15.0
        step_h = step_top - (gz - 15.0)
        key = f"step{int(sw)}x{int(sd)}x{int(step_h)}"
        sm = box_mesh(key, sw, sd, step_h)
        b.mesh(key, sm, MAT["stone"], sx, sy, gz - 15.0, 0.0, 1.0)
        count("deck_step")
    return top


# ------------------------------------------------------------------ the places (deck-local: lx east, ly north)
def build_terrace_bar(b, clear, site, idx, name, rng):
    """Club east flank: bar along the north edge facing south into the deck, umbrellas shading its ends
    (no pergola over the bar: the sign poles would pierce its slats)."""
    cx, cy, z = site["cx"], site["cy"], build_deck(b, clear, site, "W")
    bar_run(b, cx, cy, z, -200, 880, -90.0, 800.0, idx, name, rng)
    put(b, "umbrella", cx, cy, z, -700, 880, 0.0)
    put(b, "umbrella", cx, cy, z, 300, 880, 0.0)
    fire_lounge(b, cx, cy, z, 350, -150, (350, -430), [(50, -60), (650, -60)], idx)
    put(b, "side_table", cx, cy, z, 90, -430, 0.0)
    put(b, "side_table", cx, cy, z, 610, -430, 0.0)
    dining_set(b, cx, cy, z, -550, 250, (40.0, 140.0, 220.0, 320.0), (-750, 450))
    dining_set(b, cx, cy, z, -550, -450, (40.0, 140.0, 220.0, 320.0), (-750, -650))
    put(b, "bench", cx, cy, z, 720, -750, 180.0)
    planter_row(b, cx, cy, z, -700, -1095, 700, -1095, 3, rng)
    planter_row(b, cx, cy, z, 800, -1000, 800, 600, 3, rng)
    palm_box(b, cx, cy, z, 680, 750)
    nw, ne, se, sw = corner_poles(b, cx, cy, z, [(-780, 1050), (780, 1050), (780, -1050), (-780, -1050)])
    string_lights(b, cx, cy, z, [[nw, ne], [ne, se], [se, sw], [sw, nw]])
    point_light(f"lounge{idx}", cx, cy, z + 210, 45.0, 900.0, 2700.0)
    return True


def build_pool_cabanas(b, clear, site, idx, name, rng):
    """Club west flank: raised pool with open water, curtained cabanas facing it, loungers, a drinks counter."""
    cx, cy, z = site["cx"], site["cy"], build_deck(b, clear, site, "S")
    put(b, "pool", cx, cy, z, -100, 350, 0.0)
    put(b, "cabana", cx, cy, z, -500, -180, 90.0)
    put(b, "cabana", cx, cy, z, 200, -180, 90.0)
    for lx in (-500, 0, 500):                       # loungers north of the pool, heads north, feet to the water
        put(b, "lounger", cx, cy, z, lx, 940, -90.0)
    for lx in (-250, 250):
        put(b, "side_table", cx, cy, z, lx, 940, 0.0)
        put(b, "umbrella", cx, cy, z, lx, 1080, 0.0)
    for ly in (180, 520):                           # loungers east of the pool, heads east
        put(b, "lounger", cx, cy, z, 720, ly, 180.0)
    put(b, "side_table", cx, cy, z, 720, 350, 0.0)
    bar_run(b, cx, cy, z, 700, -650, 180.0, 400.0, idx, name, rng)
    dining_set(b, cx, cy, z, -650, -900, (90.0, 270.0), (-820, -1050))
    planter_row(b, cx, cy, z, -845, -1100, -845, -200, 2, rng)
    palm_box(b, cx, cy, z, -800, 1100)
    nw, ne, sw, se = corner_poles(b, cx, cy, z, [(-820, 770), (620, 770), (-820, -70), (620, -70)])
    string_lights(b, cx, cy, z, [[nw, ne], [sw, se], [nw, se]])
    point_light(f"pool{idx}a", cx - 480, cy + 350, z + 260, 55.0, 900.0, 2800.0)
    point_light(f"pool{idx}b", cx + 280, cy + 350, z + 260, 55.0, 900.0, 2800.0)
    return True


def build_green_lounge(b, clear, site, idx, name, rng):
    """South of the putting green: benches facing the green (north), a fire lounge, a bar at the west end."""
    cx, cy, z = site["cx"], site["cy"], build_deck(b, clear, site, "S")
    put(b, "bench", cx, cy, z, 0, 260, 90.0)
    put(b, "bench", cx, cy, z, -800, 260, 90.0)
    bar_run(b, cx, cy, z, -1050, 0, 0.0, 600.0, idx, name, rng)
    fire_lounge(b, cx, cy, z, 200, 30, (200, -260), [(-140, 120), (540, 120)], idx)
    put(b, "side_table", cx, cy, z, 40, -260, 0.0)
    put(b, "side_table", cx, cy, z, 360, -260, 0.0)
    dining_set(b, cx, cy, z, 950, -50, (90.0, 180.0, 270.0), (1050, -80))
    planter_row(b, cx, cy, z, -600, -350, 800, -350, 3, rng)
    palm_box(b, cx, cy, z, 1050, -280)
    nw, ne, se = corner_poles(b, cx, cy, z, [(-1200, 350), (1150, 300), (1150, -300)])
    string_lights(b, cx, cy, z, [[nw, ne], [ne, se]])
    return True


def build_pavilion(b, clear, site, idx, name, rng):
    """Park SE lawn quadrant: a slatted pergola pavilion over the fire lounge, with the bar counter just
    east of it (outside the pergola, so its sign poles stand clear of the slats)."""
    cx, cy, z = site["cx"], site["cy"], build_deck(b, clear, site, "S")
    put(b, "pergola1200x1100", cx, cy, z, -350, 0, 0.0)
    fire_lounge(b, cx, cy, z, -100, 0, (-450, 0), [(-100, 350), (-100, -350)], idx)
    put(b, "side_table", cx, cy, z, -450, 190, 0.0)
    put(b, "side_table", cx, cy, z, -450, -190, 0.0)
    bar_run(b, cx, cy, z, 650, 0, 180.0, 600.0, idx, name, rng)
    dining_set(b, cx, cy, z, -750, -550, (40.0, 220.0), (-650, -700))
    put(b, "bench", cx, cy, z, -100, 780, -90.0)
    planter_row(b, cx, cy, z, -800, -800, 800, -800, 3, rng)
    planter_row(b, cx, cy, z, 1000, -600, 1000, 600, 2, rng)
    palm_box(b, cx, cy, z, 850, 550)
    nw, ne, se, sw = corner_poles(b, cx, cy, z, [(-950, 750), (950, 750), (950, -750), (-1020, -850)])
    string_lights(b, cx, cy, z, [[nw, ne], [ne, se], [se, sw], [sw, nw]])
    point_light(f"pavilion{idx}", cx - 100, cy, z + 240, 50.0, 900.0, 2700.0)
    return True


def build_tea_terrace(b, clear, site, idx, name, rng):
    """Park NW lawn quadrant: dining tables with umbrellas, a small bar on the north edge, garden seating."""
    cx, cy, z = site["cx"], site["cy"], build_deck(b, clear, site, "S")
    dining_set(b, cx, cy, z, -450, 250, (40.0, 140.0, 220.0, 320.0), (-650, 450))
    dining_set(b, cx, cy, z, 350, -250, (40.0, 140.0, 220.0, 320.0), (550, -450))
    dining_set(b, cx, cy, z, 100, 450, (0.0, 180.0))
    bar_run(b, cx, cy, z, 500, 560, -90.0, 400.0, idx, name, rng)
    put(b, "bench", cx, cy, z, -880, 0, 0.0)
    put(b, "lounge_chair", cx, cy, z, -700, -500, 20.0)
    put(b, "lounge_chair", cx, cy, z, -700, -250, -20.0)
    put(b, "side_table", cx, cy, z, -730, -375, 0.0)
    planter_row(b, cx, cy, z, -700, -700, 700, -700, 3, rng)
    planter_row(b, cx, cy, z, 900, -500, 900, -100, 2, rng)
    palm_box(b, cx, cy, z, 820, 180)
    nw, ne, se, sw = corner_poles(b, cx, cy, z, [(-850, 650), (850, 650), (850, -650), (-850, -650)])
    string_lights(b, cx, cy, z, [[nw, ne], [ne, se], [se, sw], [sw, nw]])
    point_light(f"tea{idx}", cx, cy, z + 200, 40.0, 850.0, 2700.0)
    return True


def build_lodge_lounge(b, clear, site, idx, name, rng):
    """Gatehouse block, lawn east of the east lodge (outside the gate mansion lot): fire lounge and bar."""
    cx, cy, z = site["cx"], site["cy"], build_deck(b, clear, site, "S")
    fire_lounge(b, cx, cy, z, 0, 100, (0, -200), [(-350, 180), (350, 180)], idx)
    put(b, "side_table", cx, cy, z, -170, -200, 0.0)
    put(b, "side_table", cx, cy, z, 170, -200, 0.0)
    bar_run(b, cx, cy, z, 650, 100, 180.0, 600.0, idx, name, rng)
    dining_set(b, cx, cy, z, -550, 450, (40.0, 140.0, 220.0, 320.0), (-700, 600))
    put(b, "bench", cx, cy, z, -200, 680, -90.0)
    planter_row(b, cx, cy, z, -700, -700, 700, -700, 3, rng)
    planter_row(b, cx, cy, z, -800, -300, -800, 500, 2, rng)
    palm_box(b, cx, cy, z, 650, -600)
    nw, ne, se, sw = corner_poles(b, cx, cy, z, [(-870, 740), (800, 650), (800, -650), (-800, -650)])
    string_lights(b, cx, cy, z, [[nw, ne], [ne, se], [se, sw], [sw, nw]])
    return True


BUILDERS = {
    "terrace_bar": build_terrace_bar, "pool_cabanas": build_pool_cabanas, "green_lounge": build_green_lounge,
    "pavilion": build_pavilion, "tea_terrace": build_tea_terrace, "lodge_lounge": build_lodge_lounge,
}

# ------------------------------------------------------------------ fountain plaza lounge (no deck)
def plaza_spot(clear, wx, wy, hx, hy, yaw, h, what):
    """Ground z at (wx, wy) when an hx x hy footprint there (turned yaw) stands clear up to h (then claimed),
    else None. Footprints that butt do not block each other: the check uses margin 0."""
    gz = clear.ground(wx, wy)
    if gz is None:
        log(f"skip {what}: no ground")
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, hx, hy, yaw)
    if not clear.is_clear(x0, x1, y0, y1, gz - 10.0, gz + h, margin=0.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, gz - 10.0, gz + h)
    return gz


def build_fountain_plaza(b, clear, pcx, pcy, rot, idx, name, rng):
    """A lounge cluster on the park plaza paving at one edge, looking at the fountain. Local coords are the
    south-edge layout (sofa south, fountain north), rotated by rot around the park centre. Each piece stands
    on its own traced plaza ground. Returns True only when the core (sofa, fire, a chair) all fitted."""
    def at(lx, ly):
        return local(pcx, pcy, rot, lx, ly)

    def putp(piece, lx, ly, yaw, hx, hy, h, what):
        wx, wy = at(lx, ly)
        gz = plaza_spot(clear, wx, wy, hx, hy, rot, h, what)
        if gz is None:
            return None
        # 1.5 cm into the traced top: legs that land off the plaza's raised cross bands (2.5 cm proud of the
        # paving) must not float, and legs on the band sink invisibly instead
        place(b, piece, wx, wy, gz - 1.5, yaw + rot)
        return gz

    sofa_ok = putp("sofa", 0, -1080, 90.0, 230, 90, 95, "plaza sofa") is not None
    fire_gz = putp("fire_pit", 0, -760, 0.0, 140, 140, 85, "plaza fire")
    chairs = 0
    for (lx, ly, yaw) in ((-380, -820, 10.0), (380, -820, 170.0)):
        chairs += putp("lounge_chair", lx, ly, yaw, 110, 110, 105, "plaza chair") is not None
    if not (sofa_ok and fire_gz is not None and chairs > 0):
        log(f"skip fountain plaza (rot {rot:.0f}): core pieces did not fit")
        return False
    putp("coffee_table", 0, -980, 0.0, 140, 80, 50, "plaza coffee table")
    putp("side_table", -220, -1080, 0.0, 70, 70, 60, "plaza side table")
    putp("side_table", 220, -1080, 0.0, 70, 70, 60, "plaza side table")
    putp("dining_table", 850, -350, 0.0, 130, 130, 80, "plaza dining table")
    putp("dining_chair", 850, -242, -90.0, 60, 60, 95, "plaza dining chair")
    putp("dining_chair", 850, -458, 90.0, 60, 60, 95, "plaza dining chair")
    for sgn in (-1.0, 1.0):
        wx, wy = at(700 * sgn, -1180)
        # planter_long runs 240 on its local y; turned by rot its long side lies along x when |sin rot| ~ 1
        phx, phy = (270.0, 80.0) if abs(math.sin(math.radians(rot))) > 0.5 else (80.0, 270.0)
        gz = plaza_spot(clear, wx, wy, phx, phy, rot, 60, "plaza planter")
        if gz is not None:
            place(b, "planter_long", wx, wy, gz - 1.5, rot)
            for off in (-70, 0, 70):
                sx_, sy_ = local(wx, wy, rot, off, 0)
                place_shrub(b, sx_, sy_, gz + 54, rng.uniform(0.48, 0.60))
    # sign between two festoon poles on the plaza edge behind the sofa, facing out over the park walk
    pole_gzs = []
    for sgn in (-1.0, 1.0):
        wx, wy = at(330 * sgn, -1220)   # poles stand just outside the 600 cm panel ends, clear of it
        gz = plaza_spot(clear, wx, wy, 40, 40, rot, 320, "plaza sign pole")
        if gz is not None:
            place(b, "festoon_pole", wx, wy, gz - 1.5, rot)
            pole_gzs.append(gz)
    if len(pole_gzs) == 2:
        gz = (pole_gzs[0] + pole_gzs[1]) / 2.0
        wx, wy = at(0, -1220)
        place(b, "sign600", wx, wy, gz + 248, rot + 90.0)
        # text 6 cm past the panel face on its outward side (local -y in the south-edge layout, rotated)
        ox, oy = local(0.0, 0.0, rot, 0.0, -6.0)
        spawn_text(f"sign{idx}", name, wx + ox, wy + oy, gz + 264, rot - 90.0, 40.0)
    # the fire light goes in only now the core is known good (a failed cluster leaves no light actors behind)
    wx, wy = at(0, -760)
    point_light(f"plaza{idx}", wx, wy, (fire_gz or 0.0) + 110, 55.0, 750.0, 2400.0)
    return True


# ------------------------------------------------------------------ block identification (r3_estates.assign_uses replayed)
def assign_uses(blocks, centre):
    """r3_estates.assign_uses, copied: whole blocks per THEMES share (each use at least one), placed by the
    seeded shuffle; the club forced nearest the centre, the gatehouse on the N8 block nearest the centre's x."""
    mix = DP.THEMES[THEME]
    n = len(blocks)
    exact = {k: v * n for k, v in mix.items() if v > 0}
    counts = {k: max(1, int(math.floor(x))) for k, x in exact.items()}
    while sum(counts.values()) > n:
        k = max((k for k in counts if counts[k] > 1), key=lambda k: counts[k] - exact[k])
        counts[k] -= 1
    while sum(counts.values()) < n:
        k = max(counts, key=lambda k: exact[k] - counts[k])
        counts[k] += 1
    uses = []
    for k in mix:
        uses += [k] * counts.get(k, 0)
    random.Random(OP.seed(THEME + "-uses")).shuffle(uses)
    out = dict(zip(sorted(blocks, key=OP.seed), uses))

    def inner(bl):
        x0, x1, y0, y1 = OP.block(bl)
        return (x0 + x1) / 2.0, (y0 + y1) / 2.0
    club = min(blocks, key=lambda bl: math.hypot(inner(bl)[0] - centre[0], inner(bl)[1] - centre[1]))
    if out.get(club) != "country_club":
        other = next(bl for bl in out if out[bl] == "country_club")
        out[club], out[other] = "country_club", out[club]
    n8 = [bl for bl in blocks if bl.endswith("-N8")]
    gate = min(n8, key=lambda bl: abs(inner(bl)[0] - centre[0]))
    if out.get(gate) != "gatehouse" and gate != club:
        other = next(bl for bl in out if out[bl] == "gatehouse")
        out[gate], out[other] = "gatehouse", out[gate]
    return out, counts


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def rollback_spawned():
    for a in CUR_SPAWNED:
        try:
            ea.destroy_actor(a)
        except Exception:  # noqa: BLE001
            pass
    CUR_SPAWNED.clear()


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    del L[:]                 # a second run in the same editor session starts its log, counts and budgets fresh
    placed.clear()
    LIGHTS[0] = 0
    WIRE_N[0] = 0
    CUR_SPAWNED.clear()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    build_materials()
    build_pieces()

    blocks = DP.theme_blocks(THEME)
    centre = DP.DISTRICTS[THEME]["centre"]
    uses, counts = assign_uses(blocks, centre)
    log("predicted r3_estates uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in sorted(blocks, key=OP.seed)))
    key_block = {}
    for use in ("country_club", "estate_park", "gatehouse"):
        found = [bl for bl in blocks if uses.get(bl) == use]
        key_block[use] = found[0] if found else None
        log(f"  {use}: {key_block[use] or 'NOT FOUND (its places will be skipped)'}")

    batch = Batch()
    built = []
    skipped = []
    idx = 0
    for spec in PLACES:
        idx += 1
        block = key_block.get(spec["block"])
        if block is None:
            log(f"skip {spec['name']}: no {spec['block']} block predicted")
            skipped.append(spec["name"])
            continue
        bcx, bcy = block_centre(block)
        site = None
        for (dx, dy, w, d) in spec["candidates"]:
            cx, cy = bcx + dx, bcy + dy
            # keep the deck inside the block's buildable square: 3000 (half inner) + EDGE_KEEP - 60 line keep
            if (abs(cx - bcx) + w / 2 > 4440.0 or abs(cy - bcy) + d / 2 > 4440.0):
                log(f"skip {spec['name']} candidate ({cx:.0f},{cy:.0f}) {w:.0f}x{d:.0f}: outside the block")
                continue
            site = validate_deck(clear, cx, cy, w, d, spec["name"])
            if site is not None:
                break
        if site is None:
            log(f"skip {spec['name']}: no clear flat deck on {block}")
            skipped.append(spec["name"])
            continue
        rng = random.Random(SEED + idx * 131)
        local_b = Batch()
        CUR_SPAWNED.clear()
        try:
            BUILDERS[spec["key"]](local_b, clear, site, idx, spec["name"], rng)
        except Exception as e:  # noqa: BLE001
            rollback_spawned()
            log(f"FAILED {spec['name']} on {block} (its pieces dropped): {e}\n{traceback.format_exc()[-1500:]}")
            skipped.append(spec["name"])
            continue
        CUR_SPAWNED.clear()
        batch.merge(local_b)
        count(f"place_{spec['key']}")
        built.append(spec["name"])
        log(f"place: '{spec['name']}' ({spec['key']}) on {block} deck {site['w'] / 100:.0f} x {site['d'] / 100:.0f} m "
            f"at ({site['cx']:.0f},{site['cy']:.0f}), top z {site['top']:.0f} "
            f"(ground {site['mn']:.0f}..{site['mx']:.0f})")

    # Fountain plaza lounge on the estate park block (no deck; per-piece checks, first edge that fits)
    idx += 1
    park_block = key_block.get("estate_park")
    if park_block is None:
        log("skip FOUNTAIN TERRACE: no estate_park block predicted")
        skipped.append("FOUNTAIN TERRACE")
    else:
        pcx, pcy = block_centre(park_block)
        done = False
        for rot in (0.0, 180.0, -90.0, 90.0):
            rng = random.Random(SEED + idx * 131 + int(rot) % 360)
            local_b = Batch()
            CUR_SPAWNED.clear()
            try:
                ok = build_fountain_plaza(local_b, clear, pcx, pcy, rot, idx, "FOUNTAIN TERRACE", rng)
            except Exception as e:  # noqa: BLE001
                rollback_spawned()
                log(f"FAILED FOUNTAIN TERRACE (rot {rot:.0f}) on {park_block} (its pieces dropped): {e}\n"
                    f"{traceback.format_exc()[-1500:]}")
                ok = False
            if ok:
                CUR_SPAWNED.clear()
                batch.merge(local_b)
                count("place_fountain_plaza")
                built.append("FOUNTAIN TERRACE")
                log(f"place: 'FOUNTAIN TERRACE' (fountain_plaza, rot {rot:.0f}) on {park_block} plaza "
                    f"at ({pcx:.0f},{pcy:.0f})")
                done = True
                break
            rollback_spawned()
        if not done:
            skipped.append("FOUNTAIN TERRACE")

    batch.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"places built: {len(built)} of 7 attempted: {', '.join(built) or 'none'}")
    log(f"places skipped: {', '.join(skipped) or 'none'}; spots not clear: {clear.skipped}; lights: {LIGHTS[0]}")
    if not built:
        log("hang_estates: no room found in The Estates - nothing built (ends cleanly)")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
