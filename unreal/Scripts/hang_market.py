"""hang_market: Night Market hangouts in the Night Market district (job 286 of the office swarm).

SWARM.md job 286, word for word:
"Hangout layer (add-only): Night Market: bar stalls, a rooftop beer terrace, lantern-lit seating courts"
Label prefix hmkx_, folder City/Hangout/Market, needs job 195 (r3_market) in the PC run order.

Ryan (Dec 13), the utopia rule at the top of SWARM.md: "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas + Miami + bougie
Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and enjoy the ambiance of that
place while talking to others. This is a virtual world!" Then: "That doesn't mean change a lot ... just add
that stuff in everywhere."

Hangout-layer rules for every job (SWARM.md, "Hangout layer (265-289)"), as they apply here:
- Additions only. Destroy only hmkx_ first. Never destroy, move or hide another job's actors. Removes: nothing.
- Each place is somewhere you'd want to sit and talk: seating clusters, a bar with a back-bar and lit bottles,
  warm light (lantern strings, paper lanterns, fire pit, point lights with no shadows), shade (pergolas,
  umbrellas, stall canopies), planting (planters with the pack shrub, palms in planter boxes), a glass rail on
  any roof edge, and a lit name sign with an invented name. Meshes built at run time the way the other
  photoreal scripts do it; no engine cubes, no people, no real brands, no browns on facades or furniture
  (pale stone, whites, slate fabric, black metal, steel, muted canopy reds and teals).
- Roofs: found with a downward trace the way hang_rooftops.py / city_rooftops.py do it. Only a flat free roof
  at least 12 m x 12 m and at least 15 m over street datum G (CP.G), kept 4 m clear of rooftop plant
  (bulkheads, roof boxes, signs, garage screens), with a glass rail round the edge. Never on Ryan's tower.
- Aim for 6 to 12 places, at least two of them on a roof or with a view (the rooftop beer terrace plus, where
  a second roof validates, a rooftop lantern court). Logs each place and where it went. No final pass.

Where the places go (nothing guessed):
- The Night Market blocks are district_plan.theme_blocks("market") (ring 3 west south, J-K x S1-S4, job 195).
  One ground venue per block at most, searched centre/quarter points inside the block's EDGE_KEEP inner area:
  a w x d footprint must stand on land (clear.ground, never water) varying by at most 150 cm, pass
  Clearance.is_clear over the whole footprint and its full height, then be claimed before anything is built.
  Ground venues sit on a stone plinth skirt from under the lowest sampled ground, so nothing floats.
  Kinds cycle stalls / court / beer garden by block order, sizes step down 2.8 m to 1.8 m.
- Roofs are the market district's own flat slabs only: loft parapet caps (mktx_loft_parapet, the solid slab
  r3_market puts on each loft row) and the parking garage's top deck (mktx_gar_slab). A venue is accepted
  only when a dense trace grid over the whole venue lands on that slab at the one height, and the 4 m
  clearance check passes (the slab itself never blocks: the check starts 1 cm over its top).
- All venues are axis-aligned (yaw 0), matching the market blocks and their roofs.

What each place builds (all meshes generated here, instanced one actor per part across the district):
- bar-stall cluster: three market stalls (posts, striped-look canopy in muted red/teal, counter with crates
  of goods, hanging name board, downlights) facing a court of communal long tables with benches, lantern
  strings on poles between the stalls, planters, a lit cluster sign, warm point lights.
- lantern-lit seating court: pavers on a plinth, a pergola lounge (sofa, coffee table, lounge chairs around
  a fire pit), a stocked bar with six stools along the south edge, two dining tables with chairs and
  umbrellas, planters with shrubs, paper-lantern strings from the pergola and corner poles, its name sign.
- beer garden: a serving bar with three beer taps, back-bar bottles and stools at the west end, rows of
  communal long tables with benches, festoon and lantern strings, planters, sign over the bar.
- rooftop beer terrace: the same beer bar (taps, bottles, stools) and long tables on a railed deck over a
  market loft or garage roof, palms in planter boxes, lantern strings, sign, warm lights.
- rooftop court (second roof only): the seating-court layout on a railed roof deck.

Photoreal pass (job 471, edits this script in place; same venues in the same places except where noted):
bottles now batch per material (the batch key ignored material, so every back-bar bottle took the first
bottle colour queued); the stall canopy pitch sign is fixed so its front edge is low and the posts meet
its underside (it was raised, floating the front posts and poking the back ones through), and the canopy
is built as alternating canvas stripes; benches sit 85 cm from long-table centres (was 130, a 65 cm gap
from the table edge); the beer-garden sign gantry stands in front of the stools instead of through the
counter, and its palm boxes clear the east table ends at the smallest size; the rooftop beer's east
table is staggered south, clear of the fire pit (at the smallest roof the pit overlapped the table);
umbrella canopies get an inner liner so they read from below; dining-table pedestals reach their tops,
the back-bar light strip touches its top, tap drip necks reach their trays, stall rear shelves meet the
back posts, stool back supports start on the seat rim; sign lettering is sized to fit its boards/panels.

Run in the live editor (PC session only, after job 195 r3_market):
    py "Scripts/hang_market.py"
Log: hang_market.txt next to this script.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "hmkx_"
FOLDER = "City/Hangout/Market"
ASSETS = "/Game/City/Hangout/Market"

RIM = 150.0              # a ground venue's plinth runs this far past its footprint (cm)
FLAT_TOL = 150.0         # max ground variation under a ground venue (cm); courts are small, plinths skirt it
ROOF_MIN = 1500.0        # a roof must be at least this far over street datum G (15 m, hangout rule)
ROOF_FLAT_TOL = 60.0     # roof samples count as the one slab within this (cm)
ROOF_FLAT_R = 320.0      # neighbour sampling radius for the flat test (cm)
ROOF_FLAT_NEED = 6       # of the 8 neighbours
STEP = 600.0             # roof scan lattice (6 m)
MARGIN = 400.0           # keep 4 m clear of rooftop plant, signs and garage screens
MAX_ROOF = 2             # one beer terrace plus, where it validates, one rooftop court
MAX_LIGHTS = 30          # shadowless point lights, budget for the whole job
SEED = 28641

PALM = "/Game/Exterior/Props/SM_ext_palm"      # on main: unreal/Content/Exterior/Props/SM_ext_palm.uasset
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"    # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset
GLASS_EXISTING = "/Game/City/Storefronts/MI/MI_SF_Glass"   # on main, used as rail glass by many jobs

L = []
placed = {}
LIGHTS = [0]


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
_flagged = set()
NO_SHADOW_MATS = ("glass", "glow", "lantern", "flame", "coal", "bulb", "bottle", "wire")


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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """One InstancedStaticMeshComponent actor per (part, mesh, material): transforms, signs and lights are
    queued and only flushed when the venue that queued them has built cleanly (merge() folds a finished
    venue's batch into the run's batch)."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, s=1.0, no_shadow=False):
        # the material is part of the key: one key can be queued in several colours (back-bar bottles),
        # and without it every piece after the first would silently take the first colour queued
        mtag = mat.get_path_name() if mat is not None else ""
        ent = self.q.setdefault((key, sm, no_shadow, mtag), (mat, []))
        ent[1].append(xform(x, y, z, yaw, s))

    def text(self, label, text, x, y, z, yaw, size):
        self.texts.append((f"{label}_{len(self.texts)}", text, x, y, z, yaw, size))

    def light(self, label, x, y, z, cd, radius, temp=2700.0):
        self.lights.append((f"{label}_{len(self.lights)}", x, y, z, cd, radius, temp))

    def merge(self, other):
        for k, ts in other.q.items():
            ent = self.q.setdefault(k, ts)
            if ent is not ts:
                ent[1].extend(ts[1])
        for t in other.texts:
            self.texts.append((f"{t[0]}_m{len(self.texts)}",) + t[1:])
        for li in other.lights:
            self.lights.append((f"{li[0]}_m{len(self.lights)}",) + li[1:])

    def flush(self):
        n = 0
        for (key, sm, no_shadow, _mtag), (mat, ts) in self.q.items():
            ism_actor(key, sm, [mat], ts, no_shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        k = len(self.q)
        nt, nl = len(self.texts), len(self.lights)
        self.q, self.texts, self.lights = {}, [], []
        log(f"instanced {n} pieces in {k} actors; {nt} signs; {nl} lights queued")
        return n


def local(x, y, yaw, lx, ly):
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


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
        "stone": ("M_Hmkx_StonePale", (0.62, 0.61, 0.58), 0.65, 0.0, None),
        "stone_mid": ("M_Hmkx_StoneMid", (0.47, 0.47, 0.46), 0.70, 0.0, None),
        "dark_stone": ("M_Hmkx_DarkStone", (0.07, 0.07, 0.075), 0.35, 0.0, None),
        "white": ("M_Hmkx_White", (0.80, 0.80, 0.79), 0.45, 0.0, None),
        "black_metal": ("M_Hmkx_BlackMetal", (0.030, 0.030, 0.035), 0.40, 0.85, None),
        "steel": ("M_Hmkx_Steel", (0.56, 0.56, 0.57), 0.32, 1.0, None),
        "brass": ("M_Hmkx_Brass", (0.50, 0.36, 0.14), 0.35, 1.0, None),
        "fabric": ("M_Hmkx_FabricLight", (0.62, 0.62, 0.60), 0.92, 0.0, None),
        "slate": ("M_Hmkx_FabricSlate", (0.24, 0.27, 0.31), 0.90, 0.0, None),
        "fabric_white": ("M_Hmkx_FabricWhite", (0.82, 0.82, 0.80), 0.85, 0.0, None),
        "canopy_red": ("M_Hmkx_CanopyRed", (0.38, 0.09, 0.07), 0.62, 0.0, None),
        "canopy_teal": ("M_Hmkx_CanopyTeal", (0.05, 0.30, 0.32), 0.62, 0.0, None),
        "soil": ("M_Hmkx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, None),
        "leaf": ("M_Hmkx_LeafGoods", (0.14, 0.28, 0.09), 0.90, 0.0, None),
        "goods_red": ("M_Hmkx_GoodsRed", (0.45, 0.12, 0.08), 0.55, 0.0, None),
        "glow": ("M_Hmkx_GlowWarm", (1.00, 0.62, 0.28), 0.40, 0.0, 3.0),
        "lantern": ("M_Hmkx_PaperLantern", (1.00, 0.55, 0.18), 0.55, 0.0, 2.2),
        "flame": ("M_Hmkx_Flame", (1.00, 0.40, 0.06), 0.40, 0.0, 4.0),
        "coal": ("M_Hmkx_Coal", (0.50, 0.12, 0.02), 0.80, 0.0, 1.2),
        "bottle_amber": ("M_Hmkx_BottleAmber", (0.35, 0.16, 0.03), 0.15, 0.0, 0.4),
        "bottle_green": ("M_Hmkx_BottleGreen", (0.05, 0.20, 0.08), 0.15, 0.0, 0.4),
        "bottle_clear": ("M_Hmkx_BottleClear", (0.50, 0.55, 0.55), 0.10, 0.0, 0.3),
    }
    for key, (name, rgb, rough, metal, emit) in specs.items():
        MAT[key] = make_mat(name, rgb, rough, metal, emit)
        MAT_OK[key] = True
    if unreal.EditorAssetLibrary.does_asset_exist(GLASS_EXISTING):
        MAT["glass"] = unreal.load_asset(GLASS_EXISTING)
        log(f"rail glass: existing {GLASS_EXISTING}")
    else:
        MAT["glass"] = make_mat("M_Hmkx_Glass", (0.03, 0.045, 0.06), 0.03, 0.4)
        log("rail glass: own dark glass (storefront glass not found)")
    MAT_OK["glass"] = True
    MAT_OK["palm"] = unreal.EditorAssetLibrary.does_asset_exist(PALM)
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not MAT_OK["palm"]:
        log(f"{PALM} not found: no palms")
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: planters get soil only")


# ------------------------------------------------------------------ generated meshes (no engine primitives)
# The raw-mesh machinery of hang_rooftops.py / city_rooftops.py, copied here (nothing is imported across jobs):
# every piece is a real mesh built once from raw triangles, chamfered boxes, lathes and bars, each carrying one
# material; a piece is a few meshes placed with one transform. Local frame: base at z 0, centred on x 0, y 0;
# seating local forward is +x (the sitter faces +x, the backrest is on the -x side); a stall's front is +x.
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
                    i = [self._vert(Pp(s1 * a, s2 * B, s3 * C)), self._vert(Pp(s1 * A, s2 * B, s3 * C)),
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
    """The cached SM_Hmkx_<Key> asset for a part key."""
    name = "SM_Hmkx_" + "".join(w.capitalize() for w in key.split("_"))
    if name not in MESHES:
        MESHES[name] = mesh_asset(name, md)
    return MESHES[name]


# ---- furniture meshes (local frame: base z 0, centred x/y, seating faces +x, a bar's front is +x)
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
        frame.box(-32, 30, sy - 3, sy + 3, 34, 58, 1.2)               # arms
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
    ped = MD().lathe(0.0, 0.0, [(0.0, 27.0), (5.0, 27.0), (8.0, 12.0), (66.0, 9.0), (72.0, 14.0)], 24, top=True)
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


def m_long_table():
    """A communal beer-hall table, 300 cm along local x, with trestle ends (benches are placed beside it)."""
    top = MD().box(-150, 150, -45, 45, 72, 79, 1.5)
    frame = MD()
    for sx in (-120.0, 120.0):
        frame.box(sx - 6, sx + 6, -38, 38, 0, 72, 1.2)                # trestle panel
        frame.box(sx - 14, sx + 14, -44, 44, 0, 10, 0.8)              # foot
    frame.box(-120, 120, -4, 4, 30, 38, 0.6)                          # stretcher
    return [("ltable_top", top, "stone"), ("ltable_frame", frame, "black_metal")]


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
    back.bar((-16.0, -12.0, 84.0), (-21.0, -12.0, 92.0), 3.0)         # its two supports from the seat top (rim r21)
    back.bar((-16.0, 12.0, 84.0), (-21.0, 12.0, 92.0), 3.0)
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
    return [(f"bar_body{int(ln)}", body, "black_metal"), (f"bar_fins{int(ln)}", fins, "steel"),
            (f"bar_top{int(ln)}", top, "stone")]


def m_back_bar(ln):
    frame = MD()
    for sy in (-1.0, 1.0):                                            # end panels
        frame.box(-20, 20, sy * (ln / 2 - 5) - 5, sy * (ln / 2 - 5) + 5, 0, 212, 1.5)
    frame.box(-20, -16, -ln / 2, ln / 2, 0, 212, 0.8)                 # back panel
    frame.box(-20, 20, -ln / 2, ln / 2, 206, 214, 1.2)                # top
    shelves = MD()
    for z in (58, 108, 158):                                          # three bottle shelves
        shelves.box(-16, 17, -ln / 2 + 6, ln / 2 - 6, z, z + 4, 0.6)
    strip = MD().box(14, 17, -ln / 2 + 10, ln / 2 - 10, 202, 206, 0.5)   # warm strip under the top (touches its underside)
    return [(f"back_frame{int(ln)}", frame, "black_metal"), (f"back_shelf{int(ln)}", shelves, "dark_stone"),
            (f"back_strip{int(ln)}", strip, "glow")]


def m_bottle():
    prof = [(0.0, 4.2), (20.0, 4.2), (24.0, 3.4), (29.0, 1.5), (32.0, 1.3)]
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), None)]   # material set per batch below


def m_beer_taps():
    """Three tap towers for a beer bar top: a shared plinth, three columns with gooseneck spouts and handles.
    Placed on the bar top (z 111) along local y, spouts toward +x (the bar front)."""
    steel = MD()
    steel.box(-7, 7, -90, 90, 0, 5, 0.5)                              # plinth
    for i, y in enumerate((-60.0, 0.0, 60.0)):
        steel.cyl(0.0, y, 5, 34, 4.0, 12)                             # column
        steel.bar((0.0, y, 34.0), (17.0, y, 30.0), 4.5)               # gooseneck toward the front
        steel.cyl(17.0, y, 27, 34, 2.6, 8)                            # nozzle over the drip side
        steel.box(15, 19, y - 2, y + 2, 3, 27, 0.5)                   # neck down to the drip tray (tray top z 3)
    handles = MD()
    for i, y in enumerate((-60.0, 0.0, 60.0)):
        handles.box(-4, 4, y - 4, y + 4, 34, 52, 0.6)                 # tap handle sticks
        handles.box(-6, 6, y - 5, y + 5, 52, 58 - (i % 2) * 4, 0.8)   # paddles
    tray = MD().box(8, 30, -96, 96, 0, 3, 0.5)
    return [("tap_steel", steel, "steel"), ("tap_handle", handles, "black_metal"), ("tap_tray", tray, "dark_stone")]


def m_pergola(sx_, sy_):
    """A pergola sx_ (local x) by sy_ (local y): four posts on the corners, beams and slats on top."""
    posts = MD()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            posts.box(sx * sx_ / 2 - 7, sx * sx_ / 2 + 7, sy * sy_ / 2 - 7, sy * sy_ / 2 + 7, 0, 282, 1.2)
    beams = MD()
    for sy in (-1.0, 1.0):                                            # front/back beams along x (full width)
        beams.box(-sx_ / 2 - 10, sx_ / 2 + 10, sy * sy_ / 2 - 8, sy * sy_ / 2 + 8, 272, 290, 1.2)
    for sx in (-1.0, 1.0):                                            # side beams along y, butted between the front/back
        beams.box(sx * sx_ / 2 - 8, sx * sx_ / 2 + 8, -sy_ / 2 + 8, sy_ / 2 - 8, 272, 290, 1.2)
    slats = MD()
    x = -sx_ / 2 - 6
    while x <= sx_ / 2 + 6:                                           # slats across x, gaps between
        slats.box(x, x + 9, -sy_ / 2 - 14, sy_ / 2 + 14, 290, 298, 0.8)
        x += 34.0
    return [(f"perg_post{int(sx_)}x{int(sy_)}", posts, "black_metal"),
            (f"perg_beam{int(sx_)}x{int(sy_)}", beams, "black_metal"),
            (f"perg_slat{int(sx_)}x{int(sy_)}", slats, "dark_stone")]


def m_umbrella():
    base = MD().cyl(0.0, 0.0, 0, 10, 27, 24)
    pole = MD().cyl(0.0, 0.0, 8, 240, 3.2, 12)
    canopy = MD().lathe(0.0, 0.0, [(230.0, 176.0), (242.0, 122.0), (252.0, 62.0), (260.0, 10.0)], 12, top=True)
    canopy.lathe(0.0, 0.0, [(231.0, 174.0), (243.0, 120.0), (253.0, 60.0), (261.0, 8.0)], 12, top=False, inner=True)  # liner, seen from below
    canopy.cyl(0.0, 0.0, 258, 270, 2.2, 8)
    return [("umb_base", base, "dark_stone"), ("umb_pole", pole, "steel"), ("umb_canopy", canopy, "fabric_white")]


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


def m_bench(ln=200):
    top = MD().box(-20, 20, -ln / 2, ln / 2, 42, 49, 1.5)
    legs = MD()
    for sy in (-1.0, 1.0):
        legs.box(-16, 16, sy * (ln / 2 - 22) - 7, sy * (ln / 2 - 22) + 7, 0, 42, 1.0)
    return [("bench_top", top, "stone"), ("bench_leg", legs, "black_metal")]


def m_sign_panel(ln):
    return [(f"sign{int(ln)}", MD().box(-3, 3, -ln / 2, ln / 2, -32, 64, 0.8), "dark_stone")]


def m_festoon_pole():
    return [("fpole", MD().cyl(0.0, 0.0, 0, 6, 16, 16).cyl(0.0, 0.0, 6, 312, 3.6, 12).cyl(0.0, 0.0, 306, 318, 6, 12), "black_metal")]


def m_bulb():
    bulb = MD().lathe(0.0, 0.0, [(0.0, 1.2), (3.0, 4.4), (7.0, 4.8), (11.0, 2.6), (13.0, 1.2)], 10, top=False)
    return [("bulb", bulb, "glow")]


def m_paper_lantern():
    """A glowing paper lantern, 52 cm across and 44 cm tall, base at its bottom (hung by its top cap)."""
    prof = [(0.0, 3.0), (5.0, 17.0), (15.0, 25.0), (27.0, 26.0), (37.0, 19.0), (43.0, 4.0)]
    body = MD().lathe(0.0, 0.0, prof, 18, top=False)
    caps = MD()
    caps.cyl(0.0, 0.0, 41, 47, 6.0, 12)                               # top cap (hangs from here)
    caps.cyl(0.0, 0.0, 0, 5, 6.0, 12)                                 # foot cap
    return [("paper_body", body, "lantern"), ("paper_cap", caps, "brass")]


def m_stall(canopy_mk):
    """A 3.8 m market bar stall, front (+x) toward the court: four posts, a sloped canopy with a valance,
    a stone-topped counter with crates of goods, a back shelf, a hanging name board and downlights.
    The canopy is pitched +3 degrees (front edge low; positive pitch tips local +x down): front posts meet
    its underside at z 274, back posts at z 290, so no post pokes through or floats short of the canopy."""
    posts = MD()
    for sx, sy, top in ((-150.0, -180.0, 290.0), (-150.0, 180.0, 290.0),
                        (150.0, -180.0, 274.0), (150.0, 180.0, 274.0)):
        posts.box(sx - 4, sx + 4, sy - 4, sy + 4, 0, top, 0.8)
    # canopy in seven 60 cm canvas stripes (colour, white, colour ...), pitched +3 degrees so the front
    # (+x) edge is low: underside at the front posts (x 150) is z 274, at the back posts (x -150) z 290
    canopy_parts = []
    for seg in range(7):
        y0 = -210.0 + seg * 60.0
        seg_md = MD()
        seg_md.add(MD().box(-170, 170, y0, y0 + 60.0, -2, 2, 0.5), (0.0, 0.0, 284.0), pitch=3.0)
        canopy_parts.append((f"stall_cstripe{seg}", seg_md, canopy_mk if seg % 2 == 0 else "fabric_white"))
    valance = MD()
    valance.box(168, 172, -208, 208, 236, 272, 0.5)                   # front valance meets the canopy edge (underside 273)
    counter = MD()
    counter.box(-60, 105, -185, 185, 88, 96, 1.0)                     # stone top slab
    counter.box(92, 102, -185, 185, 0, 88, 0.8)                       # front panel (dark metal below)
    counter.box(-58, -50, -185, 185, 0, 88, 0.8)                      # back panel
    for sy in (-1.0, 1.0):
        counter.box(-60, 105, sy * 181 - 4, sy * 181 + 4, 0, 88, 0.8)  # end panels
    shelf = MD()
    shelf.box(-149, -95, -180, 180, 128, 134, 0.6)                    # rear shelf (meets the back posts at x -150)
    shelf.box(-149, -95, -180, 180, 96, 102, 0.6)                     # lower shelf
    crates = MD()
    for i, u in enumerate((-120.0, 0.0, 120.0)):
        crates.box(-30, 55, u - 42, u + 42, 96, 122, 0.8)             # crate on the counter
        crates.box(-128, -102, u - 34, u + 34, 134, 156, 0.6)         # crate on the rear shelf
    goods = MD()
    for i, u in enumerate((-120.0, 0.0, 120.0)):
        goods.lathe(12.0, u, [(116.0, 20.0), (128.0, 27.0), (138.0, 18.0)], 12, top=True)
        goods.lathe(-115.0, u, [(150.0, 15.0), (160.0, 20.0), (168.0, 12.0)], 12, top=True)
    board = MD()
    board.box(166, 170, -120, 120, 176, 232, 0.6)                     # hanging name board below the valance
    for sy in (-90.0, 90.0):
        board.box(166, 170, sy - 3, sy + 3, 232, 240, 0.4)            # hanger straps up to the valance bottom (236)
    glow = MD()
    glow.box(-40, 40, -170, 170, 274, 278, 0.4)                       # warm strip hung just under the canopy centre
    for sy in (-150.0, 150.0):
        glow.box(-3, 3, sy - 3, sy + 3, 278, 283, 0.4)                # hangers meeting the canopy underside (282 at x 0)
    return [("stall_post", posts, "black_metal")] + canopy_parts + [
            ("stall_valance", valance, canopy_mk),
            ("stall_counter", counter, "dark_stone"),
            ("stall_shelf", shelf, "stone"),
            ("stall_crate", crates, "stone_mid"),
            ("stall_goods", goods, "leaf"),
            ("stall_board", board, "dark_stone"),
            ("stall_glow", glow, "glow")]


def m_deck(w, d):
    """Pavers (110 cm module, 2 cm joints, 5 cm thick) and a dark border strip, for a w x d venue."""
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


def m_plinth_skirt(w, d, h):
    """A solid stone plinth under a ground venue's deck: top at z 0, down h. h is a multiple of 10."""
    md = MD().box(-w / 2, w / 2, -d / 2, d / 2, -h, 0, 1.5)
    return [(f"skirt{int(w)}x{int(d)}x{int(h)}", md, "stone_mid")]


def m_rail(w, d):
    """Glass rail round a w x d deck, inset 12 cm from the deck edge: posts, glass panes, shoe and top rail.
    Built from z 0 (placed on the paver tops). Corner posts are placed once."""
    inset = 12.0
    hw, hd = w / 2 - inset, d / 2 - inset
    corners = [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]
    sides = []
    for k in range(4):
        p0, p1 = corners[k], corners[(k + 1) % 4]
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(2, int(round(ln / 145.0)) + 1)
        pts = [(p0[0] + (p1[0] - p0[0]) * i / (n - 1), p0[1] + (p1[1] - p0[1]) * i / (n - 1)) for i in range(n - 1)]
        sides.append((p0, p1, pts))
    posts, shoe, top_rail = MD(), MD(), MD()
    glass = MD()
    placed_posts = set()
    for p0, p1, pts in sides:
        allpts = pts + [p1]
        for (x, y) in allpts:
            key = (round(x), round(y))
            if key not in placed_posts:
                posts.box(x - 3, x + 3, y - 3, y + 3, 0, 112, 0.6)
                placed_posts.add(key)
        for a, b in zip(allpts[:-1], allpts[1:]):
            # shoe + top rail + glass between consecutive posts (butt edge to edge, 1 cm gaps at the posts)
            horiz = abs(b[0] - a[0]) > abs(b[1] - a[1])
            if horiz:
                x0, x1 = min(a[0], b[0]) + 4, max(a[0], b[0]) - 4
                shoe.box(x0, x1, a[1] - 4, a[1] + 4, 0, 13, 0.5)
                top_rail.box(x0, x1, a[1] - 4.5, a[1] + 4.5, 106, 113, 0.8)
                glass.box(x0, x1, a[1] - 0.7, a[1] + 0.7, 13, 106, 0.3)
            else:
                y0, y1 = min(a[1], b[1]) + 4, max(a[1], b[1]) - 4
                shoe.box(a[0] - 4, a[0] + 4, y0, y1, 0, 13, 0.5)
                top_rail.box(a[0] - 4.5, a[0] + 4.5, y0, y1, 106, 113, 0.8)
                glass.box(a[0] - 0.7, a[0] + 0.7, y0, y1, 13, 106, 0.3)
    for (qx, qy) in corners:                                          # corner caps butt the rail segments edge to edge
        top_rail.box(qx - 4, qx + 4, qy - 4, qy + 4, 106, 113, 0.8)
    return [(f"rail_post{int(w)}x{int(d)}", posts, "black_metal"), (f"rail_glass{int(w)}x{int(d)}", glass, "glass"),
            (f"rail_shoe{int(w)}x{int(d)}", shoe, "black_metal"), (f"rail_top{int(w)}x{int(d)}", top_rail, "steel")]


PARTS = {}


def build_pieces():
    """Every piece's meshes, as {piece: [(part key, mesh, material key)]}; bottle parts carry no material here
    (they are queued per colour at the back bars); stall canopy parts are queued per colour at the stalls."""
    specs = {
        "sofa": m_sofa(), "lounge_chair": m_lounge_chair(), "coffee_table": m_coffee_table(),
        "side_table": m_side_table(), "dining_table": m_dining_table(), "dining_chair": m_dining_chair(),
        "long_table": m_long_table(), "stool": m_stool(), "umbrella": m_umbrella(),
        "planter_long": m_planter_long(), "planter_box": m_planter_box(), "fire_pit": m_fire_pit(),
        "bench": m_bench(), "festoon_pole": m_festoon_pole(), "bulb": m_bulb(),
        "paper_lantern": m_paper_lantern(), "beer_taps": m_beer_taps(),
    }
    for ln in (400.0, 600.0, 800.0):
        specs[f"bar{int(ln)}"] = m_bar_counter(ln)
        specs[f"backbar{int(ln)}"] = m_back_bar(ln)
    for (sx, sy) in ((1000.0, 700.0), (900.0, 620.0)):
        specs[f"pergola{int(sx)}x{int(sy)}"] = m_pergola(sx, sy)
    for ln in (420.0, 600.0):
        specs[f"sign{int(ln)}"] = m_sign_panel(ln)
    bottle_md = m_bottle()[0][1]
    specs["bottle"] = [("bottle", bottle_md, None)]
    for piece, parts in specs.items():
        PARTS[piece] = []
        for key, md, mk in parts:
            sm = mesh_of(key, md)
            PARTS[piece].append((key, sm, mk))
    # stalls: canopy parts get their own keys per colour so red and teal stalls instance separately
    for cmk, tag in (("canopy_red", "R"), ("canopy_teal", "T")):
        PARTS[f"stall_s{tag}"] = []
        for key, md, mk in m_stall(cmk):
            PARTS[f"stall_s{tag}"].append((key + tag, mesh_of(key + tag, md), mk))
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))
    return PARTS


def deck_meshes(w, d):
    out = []
    for key, md, mk in m_deck(w, d):
        out.append((key, mesh_of(key, md), mk))
    return out


def rail_meshes(w, d):
    out = []
    for key, md, mk in m_rail(w, d):
        out.append((key, mesh_of(key, md), mk))
    return out


def skirt_meshes(w, d, h):
    return [(key, mesh_of(key, md), mk) for key, md, mk in m_plinth_skirt(w, d, h)]


def place(b, piece, x, y, z, yaw=0.0, s=1.0):
    """Queue every part of a piece at (x, y, z) with the piece's yaw."""
    for key, sm, mk in PARTS[piece]:
        mat = MAT[mk] if mk else None
        b.mesh(key, sm, mat, x, y, z, yaw, s, no_shadow=(mk in NO_SHADOW_MATS if mk else False))
    count(piece)


def place_shrub(b, x, y, z, s):
    if MAT_OK.get("shrub"):
        b.mesh("shrub", SHRUB, None, x, y, z, random.Random(int(x * 3 + y * 7 + z) & 0x7FFFFFFF).uniform(0, 360), s)
        count("shrub")


def place_palm(b, x, y, z, s):
    if MAT_OK.get("palm"):
        b.mesh("palm", PALM, None, x, y, z, random.Random(int(x * 5 + y * 11) & 0x7FFFFFFF).uniform(0, 360), s)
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
        b.mesh("bottle", sm, MAT[mk], wx, wy, z + shelf_z + 4, yaw, rng.uniform(0.9, 1.1), no_shadow=True)
    count("bottle_row", n)


# ------------------------------------------------------------------ lights and text (flushed from the batch)
def light_now(label, x, y, z, cd, radius, temp=2700.0):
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
        LIGHTS[0] += 1
        count("light")
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")


def text_now(label, text, x, y, z, yaw, size):
    """Lit name lettering (yaw = the way the text faces, its outward normal)."""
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
        a.set_folder_path(FOLDER + "/Signs")
        count("sign_text")
    except Exception as e:  # noqa: BLE001
        log(f"text {label} not made: {e}")


_wire_n = [0]


def flush_wire(b, wires, cx, cy, z, tag):
    """One wire mesh for a venue's strings, placed at the venue origin (cx, cy, z); points were built in
    venue-local coordinates relative to that origin."""
    if not wires.t:
        return
    _wire_n[0] += 1
    idx = _wire_n[0]
    key = f"wire{tag}{idx}"
    sm = mesh_asset("SM_Hmkx_" + "".join(w.capitalize() for w in key.split("_")), wires)
    b.mesh(key, sm, MAT["black_metal"], cx, cy, z, 0.0, 1.0, no_shadow=True)
    count("wire_run")


# ------------------------------------------------------------------ venue layouts
# Local venue frame: rect centred on (0, 0), w along x, d along y, axis-aligned (yaw 0 venues only, matching
# the market blocks). Deck top is z+5 over the base z (pavers 0..5 on a plinth skirt or on the roof slab).
NAMES_COURT = ["LANTERN COURT", "THE FIREFLY COURT", "MOONPAPER TERRACE", "STARLANTERN COURT"]
NAMES_BEER = ["THE COPPER TAP", "HOPTAIL BEER GARDEN", "THE BRASS TAPROOM", "COPPERWORKS BEER GARDEN"]
NAMES_ROOF = ["THE ROOFTOP TAPROOM", "LANTERN SKY BEER TERRACE", "THE HIGH LANTERN"]
NAMES_STALLS = ["THE LANTERN STALLS", "SKEWER & SMOKE STALLS", "THE NIGHT BITES COURT", "EMBER ROW STALLS"]
STALL_NAMES = ["Saffron Smoke", "The Jade Steam Pot", "Cinder Noodle Bar", "Pomelo Night Stand",
               "The Gilded Bao", "Salt Lantern Kitchen", "Chili Blossom Bar", "The Paper Crane Stall"]


def put(b, piece, cx, cy, z, lx, ly, yaw=0.0, s=1.0):
    place(b, piece, cx + lx, cy + ly, z, yaw, s)


def planter_row(b, cx, cy, z, lx0, ly0, lx1, ly1, n, rng):
    """Long planters (240 cm each) from (lx0, ly0) to (lx1, ly1) (axis-aligned runs), shrubs on the soil.
    The count follows the run length so planters butt with small gaps, whatever n the caller asked for."""
    dx, dy = lx1 - lx0, ly1 - ly0
    n = max(1, int(round(math.hypot(dx, dy) / 255.0)))
    for i in range(n):
        t = (i + 0.5) / n
        x, y = lx0 + dx * t, ly0 + dy * t
        yaw = 0.0 if abs(dy) < 1 else 90.0
        put(b, "planter_long", cx, cy, z, x, y, yaw)
        ln = math.hypot(dx, dy) / n
        for k in range(3):
            off = -ln / 2 + 40 + (ln - 80) * (k + 0.5) / 3
            wx, wy = local(cx + x, cy + y, yaw, off, 0)
            place_shrub(b, wx, wy, z + 54, rng.uniform(0.48, 0.60))


def lantern_run_at(b, wires, cx, cy, zbase, p0, p1):
    """A sagging run with paper lanterns hung from the wire (cap at the wire, body below) and small warm
    bulbs between them. Points are venue-local over deck top."""
    steps = max(5, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 95.0))
    prev = p0
    for i in range(1, steps + 1):
        t = i / float(steps)
        p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
             p0[2] + (p1[2] - p0[2]) * t - 55 * 4 * t * (1 - t))
        wires.bar(prev, p, 1.1)
        if 0 < i < steps:
            if i % 2 == 1:
                place(b, "paper_lantern", cx + p[0], cy + p[1], zbase + p[2] - 47, 0.0)
            else:
                b.mesh("bulb", PARTS["bulb"][0][1], MAT["glow"],
                       cx + p[0], cy + p[1], zbase + p[2] - 13, 0.0, 1.0, no_shadow=True)
                count("bulb")
        prev = p


def bulb_run_at(b, wires, cx, cy, zbase, p0, p1):
    """A sagging run carrying only small warm bulbs (festoon lights). Points are venue-local over deck top."""
    steps = max(4, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 60.0))
    prev = p0
    for i in range(1, steps + 1):
        t = i / float(steps)
        p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
             p0[2] + (p1[2] - p0[2]) * t - 55 * 4 * t * (1 - t))
        wires.bar(prev, p, 1.1)
        if i < steps:
            b.mesh("bulb", PARTS["bulb"][0][1], MAT["glow"],
                   cx + p[0], cy + p[1], zbase + p[2] - 13, 0.0, 1.0, no_shadow=True)
            count("bulb")
        prev = p


def deck_and_rail(b, cx, cy, zbase, w, d, idx, roof, skirt_h=None):
    """Deck pavers on the base, a stone plinth skirt under ground venues or a glass rail on roofs."""
    z = zbase + 5
    for key, sm, mk in deck_meshes(w, d):
        b.mesh(key, sm, MAT[mk], cx, cy, zbase, 0.0, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("deck")
    if roof:
        for key, sm, mk in rail_meshes(w, d):
            b.mesh(key, sm, MAT[mk], cx, cy, z, 0.0, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
        count("rail")
    elif skirt_h:
        for key, sm, mk in skirt_meshes(w + 2 * RIM, d + 2 * RIM, skirt_h):
            b.mesh(key, sm, MAT[mk], cx, cy, zbase, 0.0, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
        count("plinth")
    return z


def stocked_bar(b, cx, cy, z, lx, ly, yaw, ln, idx, rng, stools=6):
    """Back-bar + counter + taps + stools at venue-local (lx, ly) with the counter turned `yaw`
    (its front faces local +x of that turn). Back-bar sits 112 cm behind the counter centre."""
    ccx, ccy = cx + lx, cy + ly
    bk_x, bk_y = local(ccx, ccy, yaw, -112, 0)
    place(b, f"backbar{int(ln)}", bk_x, bk_y, z, yaw)
    place(b, f"bar{int(ln)}", ccx, ccy, z, yaw)
    # three tap towers on the counter top (top slab z 104..111, 92 cm deep): centred on the counter,
    # spouts toward the front (+x local); the towers' 180 cm span fits every bar length used here
    place(b, "beer_taps", ccx, ccy, z + 111, yaw)
    count("beer_tap_tower")
    # stools on the front side, facing the bar (-x local), spaced along the length
    span = ln - 140
    for i in range(stools):
        off = -span / 2 + (span * i / max(1, stools - 1)) if stools > 1 else 0.0
        sx_, sy_ = local(ccx, ccy, yaw, 105, off)
        place(b, "stool", sx_, sy_, z, yaw + 180.0)
    for sz_ in (62, 112, 162):
        bottles_on_shelf(b, bk_x, bk_y, z, yaw, ln, sz_, rng)
    b.light(f"bar{idx}", *local(ccx, ccy, yaw, 60, 0), z + 230, 80.0, 820.0, 2700.0)


def build_court(b, cx, cy, zbase, w, d, idx, name, roof=False, skirt_h=None):
    """Lantern-lit seating court: pergola lounge with a fire pit, a stocked bar along the south edge,
    two dining tables, planters and paper-lantern strings. Works on the ground (plinth) or on a roof (rail)."""
    z = deck_and_rail(b, cx, cy, zbase, w, d, idx, roof, skirt_h)
    rng = random.Random(SEED + idx * 131)
    # bar along the south edge: counter turned so its front faces +y into the court (yaw 90)
    stocked_bar(b, cx, cy, z, -w * 0.08, -d / 2 + 240, 90.0, 600.0, idx, rng, stools=5)
    # pergola lounge centre-north: sofa faces +x toward the fire pit, chairs angled in
    pgx, pgy = -w * 0.16, d * 0.10
    put(b, "pergola1000x700", cx, cy, z, pgx, pgy, 0.0)
    fx, fy = pgx + 330, pgy
    put(b, "fire_pit", cx, cy, z, fx, fy, 0.0)
    put(b, "sofa", cx, cy, z, fx - 260, fy, 0.0)
    put(b, "lounge_chair", cx, cy, z, fx + 210, fy - 215, 135.0)
    put(b, "lounge_chair", cx, cy, z, fx + 210, fy + 215, -135.0)
    put(b, "coffee_table", cx, cy, z, fx - 150, fy, 0.0)
    put(b, "side_table", cx, cy, z, fx - 260, fy + 185, 0.0)
    put(b, "side_table", cx, cy, z, fx + 120, fy + 300, 0.0)
    b.light(f"fire{idx}", cx + fx, cy + fy, z + 115, 60.0, 720.0, 2200.0)
    # sign as a fascia board on the pergola's south edge: slat ends at local y -364, so the panel back
    # (-367 + 3) sits flush on them; panel length along x, face -y toward the bar
    put(b, "sign420", cx, cy, z + 248, pgx, pgy - 367, 90.0)
    b.text(f"sign{idx}", name, cx + pgx, cy + pgy - 367 - 6, z + 264, -90.0, 36.0)
    # dining tables east side, chairs facing the tables, an umbrella beside each
    for (tx_, ty_) in ((w / 2 - 320, -d * 0.18), (w / 2 - 320, d * 0.28)):
        put(b, "dining_table", cx, cy, z, tx_, ty_, 0.0)
        for a in (40.0, 140.0, 220.0, 320.0):
            chx, chy = local(tx_, ty_, 0.0, 95 * math.cos(math.radians(a)), 95 * math.sin(math.radians(a)))
            put(b, "dining_chair", cx, cy, z, chx, chy, a + 180.0)
        put(b, "umbrella", cx, cy, z, tx_ - 175, ty_ + 175, 0.0)
    # planters along the north edge and east edge (clear of dining tables)
    planter_row(b, cx, cy, z, -w / 2 + 330, d / 2 - 110, -w * 0.12, d / 2 - 110, 2, rng)
    planter_row(b, cx, cy, z, w / 2 - 110, -d * 0.34, w / 2 - 110, d * 0.10, 2, rng)
    # festoon corner poles and lantern strings: pergola tops to poles, pole to pole along the north
    pole_pts = []
    for (px_, py_) in ((-w / 2 + 215, d / 2 - 215), (w / 2 - 215, d / 2 - 215),
                       (w / 2 - 215, -d / 2 + 215), (-w / 2 + 215, -d / 2 + 215)):
        put(b, "festoon_pole", cx, cy, z, px_, py_, 0.0)
        pole_pts.append((px_, py_, 5 + 312))
    wires = MD()
    pa = (pgx - 500, pgy - 350, 5 + 292)   # pergola south-west post top
    pb = (pgx + 500, pgy - 350, 5 + 292)   # pergola south-east post top
    lantern_run_at(b, wires, cx, cy, zbase, pa, pole_pts[3])
    lantern_run_at(b, wires, cx, cy, zbase, pb, pole_pts[2])
    lantern_run_at(b, wires, cx, cy, zbase, pole_pts[0], pole_pts[1])
    bulb_run_at(b, wires, cx, cy, zbase, pole_pts[1], pole_pts[2])
    flush_wire(b, wires, cx, cy, zbase, f"c{idx}")
    b.light(f"court{idx}", cx + pgx, cy + pgy, z + 250, 45.0, 900.0, 2700.0)


def build_stalls(b, cx, cy, zbase, w, d, idx, name, roof=False, skirt_h=None):
    """Bar-stall cluster: three named market stalls along the north edge facing south over communal
    long tables, lantern strings between their front poles, planters and a lit cluster sign."""
    z = deck_and_rail(b, cx, cy, zbase, w, d, idx, roof, skirt_h)
    rng = random.Random(SEED + idx * 149)
    stall_y = d / 2 - 330
    tags = ("R", "T", "R")
    for i, sx_ in enumerate((-820.0, 0.0, 820.0)):
        put(b, f"stall_s{tags[i]}", cx, cy, z, sx_, stall_y, -90.0)   # front (+x local) faces -y, the court
        # name board is on the stall front (local +x face at lx 170): world offset turned -90
        wx, wy = local(cx + sx_, cy + stall_y, -90.0, 173, 0)
        b.text(f"stall{idx}_{i}", STALL_NAMES[(idx * 3 + i) % len(STALL_NAMES)],
               wx, wy, z + 204, -90.0, 19.0)
        b.light(f"stall{idx}_{i}", cx + sx_, cy + stall_y - 190, z + 245, 45.0, 620.0, 2700.0)
    # communal long tables in two rows facing the stalls (tables run along x, benches on both long sides:
    # a bench turned 90 degrees runs its 200 cm along x, beside the table's 90 cm depth)
    for row_y in (120.0, -330.0):
        for tx_ in (-620.0, 120.0):
            put(b, "long_table", cx, cy, z, tx_, row_y, 0.0)
            for sgn in (-1.0, 1.0):
                put(b, "bench", cx, cy, z, tx_, row_y + sgn * 85, 90.0)
    # poles at the court corners and between the stalls; lantern strings along the stall frontage and zigzag south
    pole_pts = []
    for (px_, py_) in ((-w / 2 + 215, -d / 2 + 215), (w / 2 - 215, -d / 2 + 215),
                       (-w / 2 + 215, stall_y - 260), (w / 2 - 215, stall_y - 260)):
        put(b, "festoon_pole", cx, cy, z, px_, py_, 0.0)
        pole_pts.append((px_, py_, 5 + 312))
    wires = MD()
    lantern_run_at(b, wires, cx, cy, zbase, pole_pts[2], pole_pts[3])
    lantern_run_at(b, wires, cx, cy, zbase, pole_pts[2], pole_pts[0])
    lantern_run_at(b, wires, cx, cy, zbase, pole_pts[3], pole_pts[1])
    bulb_run_at(b, wires, cx, cy, zbase, pole_pts[0], pole_pts[1])
    flush_wire(b, wires, cx, cy, zbase, f"s{idx}")
    # planters along the south edge with shrubs; a palm planter box at each south corner
    planter_row(b, cx, cy, z, -w / 2 + 330, -d / 2 + 115, w / 2 - 330, -d / 2 + 115, 3, rng)
    for px_ in (-w / 2 + 330, w / 2 - 330):
        put(b, "planter_box", cx, cy, z, px_, -d / 2 + 290, 0.0)
        place_palm(b, cx + px_, cy - d / 2 + 290, z + 52, 0.55)
    # cluster sign between two poles at the south entrance, facing +y into the court
    for ox in (-300, 300):
        put(b, "festoon_pole", cx, cy, z, ox, -d / 2 + 300, 0.0)
    put(b, "sign600", cx, cy, z + 252, 0, -d / 2 + 300, 90.0)
    b.text(f"sign{idx}", name, cx, cy - d / 2 + 300 + 6, z + 268, 90.0, 36.0)
    b.light(f"court{idx}", cx, cy, z + 240, 50.0, 950.0, 2700.0)


def build_beer_garden(b, cx, cy, zbase, w, d, idx, name, roof=False, skirt_h=None):
    """Beer garden: stocked serving bar (taps, bottles, stools) at the west end facing east, rows of
    communal long tables with benches, lantern and bulb strings, planters, sign over the bar."""
    z = deck_and_rail(b, cx, cy, zbase, w, d, idx, roof, skirt_h)
    rng = random.Random(SEED + idx * 167)
    # serving bar along the west edge, front facing +x into the garden; counter line -w/2+260 puts the
    # back-bar's back at -w/2+128, clear of the deck edge, with the working gap behind the counter
    stocked_bar(b, cx, cy, z, -w / 2 + 260, 0.0, 0.0, 800.0, idx, rng, stools=6)
    # sign gantry in front of the stools (stools end at -w/2+386): poles at -w/2+430 meet the panel ends,
    # panel face +x into the garden; the poles stand clear of the counter top (was through it at +250)
    for oy in (-300, 300):
        put(b, "festoon_pole", cx, cy, z, -w / 2 + 430, oy, 0.0)
    put(b, "sign600", cx, cy, z + 252, -w / 2 + 430, 0, 0.0)
    b.text(f"sign{idx}", name, cx - w / 2 + 430 + 6, cy, z + 268, 0.0, 36.0)
    # communal tables: two columns east of the bar (tables run along x, benches on both long sides)
    for tx_ in (-120.0, 620.0):
        for ty_ in (-560.0, 0.0, 560.0):
            put(b, "long_table", cx, cy, z, tx_, ty_, 0.0)
            for sgn in (-1.0, 1.0):
                put(b, "bench", cx, cy, z, tx_, ty_ + sgn * 85, 90.0)
    # umbrellas standing at the east ends of two tables (clear of the table tops and the palm boxes)
    put(b, "umbrella", cx, cy, z, 90, -560, 0.0)
    put(b, "umbrella", cx, cy, z, 830, 0.0, 0.0)
    # planters along the east edge, palms in boxes at the NE/SE corners (x w/2-215: clear of the east
    # tables' ends and of the planter row at the smallest size, where w/2-330 met the table tops)
    planter_row(b, cx, cy, z, w / 2 - 115, -d * 0.30, w / 2 - 115, d * 0.30, 3, rng)
    for py_ in (d / 2 - 330, -d / 2 + 330):
        put(b, "planter_box", cx, cy, z, w / 2 - 215, py_, 0.0)
        place_palm(b, cx + w / 2 - 215, cy + py_, z + 52, 0.55)
    # strings: bar sign poles to corner poles, along the east edge, zigzag over the tables
    pole_pts = []
    for (px_, py_) in ((w / 2 - 215, d / 2 - 215), (w / 2 - 215, -d / 2 + 215),
                       (-w / 2 + 250, d / 2 - 215), (-w / 2 + 250, -d / 2 + 215)):
        put(b, "festoon_pole", cx, cy, z, px_, py_, 0.0)
        pole_pts.append((px_, py_, 5 + 312))
    wires = MD()
    lantern_run_at(b, wires, cx, cy, zbase, (-w / 2 + 430, -300, 5 + 312), pole_pts[3])
    lantern_run_at(b, wires, cx, cy, zbase, (-w / 2 + 430, 300, 5 + 312), pole_pts[2])
    lantern_run_at(b, wires, cx, cy, zbase, pole_pts[2], pole_pts[0])
    lantern_run_at(b, wires, cx, cy, zbase, pole_pts[3], pole_pts[1])
    bulb_run_at(b, wires, cx, cy, zbase, pole_pts[0], pole_pts[1])
    flush_wire(b, wires, cx, cy, zbase, f"b{idx}")
    b.light(f"garden{idx}", cx - 100, cy, z + 250, 55.0, 1000.0, 2700.0)


def build_roof_beer(b, cx, cy, zroof, w, d, idx, name):
    """Rooftop beer terrace: stocked beer bar along the south edge under lantern strings, long communal
    tables, planters with palms, glass rail round the deck (hangout rule: rail on every roof edge)."""
    zbase = zroof
    z = deck_and_rail(b, cx, cy, zbase, w, d, idx, True, None)
    rng = random.Random(SEED + idx * 181)
    stocked_bar(b, cx, cy, z, -w * 0.06, -d / 2 + 240, 90.0, 800.0, idx, rng, stools=6)
    # sign gantry just in front of the stools (stools end at -d/2+369): two poles the panel ends meet,
    # panel spanning x -300..300, face +y into the terrace
    for ox in (-300, 300):
        put(b, "festoon_pole", cx, cy, z, -w * 0.06 + ox, -d / 2 + 470, 0.0)
    put(b, "sign600", cx, cy, z + 252, -w * 0.06, -d / 2 + 470, 90.0)
    b.text(f"sign{idx}", name, cx - w * 0.06, cy - d / 2 + 470 + 6, z + 268, 90.0, 36.0)
    # two communal long tables with benches on both long sides (benches turned 90 to run along x); the
    # east table is staggered south, clear of the fire-pit lounge (both on one row overlapped the pit
    # at the smallest roof size)
    for (tx_, ty_) in ((-w * 0.22, d * 0.14), (w * 0.20, -d * 0.18)):
        put(b, "long_table", cx, cy, z, tx_, ty_, 0.0)
        for sgn in (-1.0, 1.0):
            put(b, "bench", cx, cy, z, tx_, ty_ + sgn * 85, 90.0)
    put(b, "umbrella", cx, cy, z, -w * 0.22 + 210, d * 0.14, 0.0)
    put(b, "umbrella", cx, cy, z, w * 0.20 + 210, -d * 0.18, 0.0)
    # fire pit lounge at the east end, sofa facing west across it
    fx, fy = w / 2 - 560, d * 0.10
    put(b, "fire_pit", cx, cy, z, fx, fy, 0.0)
    put(b, "sofa", cx, cy, z, fx + 260, fy, 180.0)
    put(b, "lounge_chair", cx, cy, z, fx - 230, fy + 200, 180.0 + 40.0)
    put(b, "side_table", cx, cy, z, fx + 160, fy + 230, 0.0)
    b.light(f"fire{idx}", cx + fx, cy + fy, z + 115, 55.0, 700.0, 2200.0)
    # palms in planter boxes at the north corners, shrubs along the north rail
    for px_ in (-w / 2 + 330, w / 2 - 330):
        put(b, "planter_box", cx, cy, z, px_, d / 2 - 330, 0.0)
        place_palm(b, cx + px_, cy + d / 2 - 330, z + 52, 0.55)
    planter_row(b, cx, cy, z, -w / 2 + 330, d / 2 - 115, w / 2 - 330, d / 2 - 115, 3, rng)
    # lantern strings: sign poles to corner poles, along the north rail
    pole_pts = []
    for (px_, py_) in ((-w / 2 + 215, d / 2 - 215), (w / 2 - 215, d / 2 - 215),
                       (-w / 2 + 215, -d / 2 + 215), (w / 2 - 215, -d / 2 + 215)):
        put(b, "festoon_pole", cx, cy, z, px_, py_, 0.0)
        pole_pts.append((px_, py_, 5 + 312))
    wires = MD()
    lantern_run_at(b, wires, cx, cy, zbase, (-w * 0.06 - 300, -d / 2 + 470, 5 + 312), pole_pts[2])
    lantern_run_at(b, wires, cx, cy, zbase, (-w * 0.06 + 300, -d / 2 + 470, 5 + 312), pole_pts[3])
    lantern_run_at(b, wires, cx, cy, zbase, pole_pts[0], pole_pts[1])
    bulb_run_at(b, wires, cx, cy, zbase, pole_pts[1], pole_pts[3])
    flush_wire(b, wires, cx, cy, zbase, f"r{idx}")
    b.light(f"terrace{idx}", cx, cy + d * 0.1, z + 250, 50.0, 950.0, 2700.0)


BUILDERS = {"court": build_court, "stalls": build_stalls, "beer_garden": build_beer_garden}
GROUND_SIZES = {
    "court": [(2200.0, 1800.0), (2000.0, 1600.0), (1800.0, 1400.0)],
    "stalls": [(2600.0, 2100.0), (2400.0, 1900.0), (2100.0, 1700.0)],
    "beer_garden": [(2800.0, 2200.0), (2500.0, 2000.0), (2200.0, 1800.0)],
}
KIND_CYCLE = ["stalls", "court", "beer_garden", "stalls", "court", "beer_garden", "stalls", "court"]


# ------------------------------------------------------------------ ground finding (r3_market's land rules)
def land(clear, x, y, z_top=60000.0):
    """Top z of the land at x, y: clear.ground, but None over water (ring 3 land is not all checked)."""
    z = clear.ground(x, y, z_top)
    if z is None or abs(z - CP.WATER_Z) <= 5.0:
        return None
    return z


def sample_ground(clear, cx, cy, w, d, n=5):
    """(lowest, highest) land over an n x n grid across a w x d axis-aligned rect, or None if any sample
    has no land."""
    zs = []
    for i in range(n):
        for j in range(n):
            x = cx + (i / (n - 1.0) - 0.5) * w
            y = cy + (j / (n - 1.0) - 0.5) * d
            z = land(clear, x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def try_ground_venue(clear, b_main, block, kind, idx):
    """Find one spot for a ground venue of `kind` on `block` (centre-out quarter points, sizes stepping
    down), validate it whole, claim it, build it into a scratch batch and merge on success.
    Returns ((cx, cy, zbase, w, d), name) or None (logged)."""
    x0, x1, y0, y1 = OP.block(block)
    bcx, bcy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    names = {"court": NAMES_COURT, "stalls": NAMES_STALLS, "beer_garden": NAMES_BEER}[kind]
    name = names[idx % len(names)]
    cands = [(0.0, 0.0), (-1800.0, -1800.0), (1800.0, -1800.0), (-1800.0, 1800.0), (1800.0, 1800.0),
             (-3000.0, 0.0), (3000.0, 0.0), (0.0, -3000.0), (0.0, 3000.0),
             (-3000.0, -3000.0), (3000.0, -3000.0), (-3000.0, 3000.0), (3000.0, 3000.0)]
    for (w, d) in GROUND_SIZES[kind]:
        for (ox, oy) in cands:
            cx, cy = bcx + ox, bcy + oy
            # the venue (with its plinth rim) stays EDGE_KEEP inside the block line
            if (cx - w / 2 - RIM < x0 + OP.EDGE_KEEP or cx + w / 2 + RIM > x1 - OP.EDGE_KEEP
                    or cy - d / 2 - RIM < y0 + OP.EDGE_KEEP or cy + d / 2 + RIM > y1 - OP.EDGE_KEEP):
                continue
            gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM)
            if gs is None:
                continue
            mn, mx = gs
            if mx - mn > FLAT_TOL:
                continue
            zbase = mx + 20.0
            why = clear.blocked_by(cx - w / 2 - RIM, cx + w / 2 + RIM, cy - d / 2 - RIM, cy + d / 2 + RIM,
                                   mn - 100.0, zbase + 380.0, margin=50.0)
            if why is not None:
                continue
            # whole spot validated: claim it, then build into a scratch batch (a failed build drops cleanly)
            clear.claim(cx - w / 2 - RIM, cx + w / 2 + RIM, cy - d / 2 - RIM, cy + d / 2 + RIM,
                        mn - 100.0, zbase + 380.0)
            vb = Batch()
            skirt_h = float(int(round((zbase - (mn - 100.0)) / 10.0)) * 10.0)
            BUILDERS[kind](vb, cx, cy, zbase, w, d, idx, name, False, skirt_h)
            b_main.merge(vb)
            log(f"venue {idx}: '{name}' ({kind}, {w / 100:.0f} x {d / 100:.0f} m) on block {block} "
                f"at ({cx:.0f},{cy:.0f}), plinth base z {zbase:.0f} (ground {mn:.0f}..{mx:.0f})")
            return (cx, cy, zbase, w, d), name
    log(f"no clear flat spot for a {kind} venue on block {block} at any size: skipped")
    return None


# ------------------------------------------------------------------ roof finding (hang_rooftops.py's method)
_IGN = []


def hidden_actors():
    """Actors the roof traces look through: every actor whose meshes are all hidden (jobs hide old buildings and
    keep their collision on). Our own are all destroyed before the scan."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): the same downward complex trace as Clearance.ground(), past
    World Partition HLOD stand-ins and hidden actors; this job's own pieces are all destroyed at the start."""
    ignore = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label() or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def roof_class(label):
    """'slab' for a market-district roof slab we may stand a venue on (loft parapet cap or garage top deck)."""
    if label.startswith("mktx_") and ("parapet" in label or "_gar_slab_" in label):
        return "slab"
    return None


def host_match(who, cluster):
    return roof_class(who) == "slab" and who[:5] == cluster["label"][:5]


def scan_roofs(clear, blocks):
    """Flat slab points over the market blocks, clustered by (host label, height). Search area is the union
    bbox of the market blocks only (this job's area)."""
    rects = [OP.block(bl) for bl in blocks]
    x0 = min(r[0] for r in rects)
    x1 = max(r[1] for r in rects)
    y0 = min(r[2] for r in rects)
    y1 = max(r[3] for r in rects)
    clusters = {}
    nx = int((x1 - x0) / STEP)
    ny = int((y1 - y0) / STEP)
    for i in range(nx):
        x = x0 + (i + 0.5) * STEP
        for j in range(ny):
            y = y0 + (j + 0.5) * STEP
            z, who = roof_at(clear, x, y)
            if z is None or z < CP.G + ROOF_MIN:
                continue
            if roof_class(who) is None:
                continue
            probe = {"kind": "slab", "label": who}
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = roof_at(clear, x + ROOF_FLAT_R * math.cos(a), y + ROOF_FLAT_R * math.sin(a))
                if zn is not None and abs(zn - z) <= ROOF_FLAT_TOL and host_match(wn, probe):
                    good += 1
            if good < ROOF_FLAT_NEED:
                continue
            ckey = (who, int(round(z / 100.0)))
            c = clusters.setdefault(ckey, {"label": who, "zs": [], "pts": []})
            c["zs"].append(z)
            c["pts"].append((x, y))
    out = []
    for c in clusters.values():
        xs = [p[0] for p in c["pts"]]
        ys = [p[1] for p in c["pts"]]
        zs = sorted(c["zs"])
        c["z"] = zs[len(zs) // 2]
        c["bbox"] = (min(xs) - STEP, max(xs) + STEP, min(ys) - STEP, max(ys) + STEP)
        c["npts"] = len(c["pts"])
        out.append(c)
    out.sort(key=lambda c: (-c["z"], c["label"]))
    log(f"roof clusters: {len(out)} flat market slab planes (>=15 m over street datum)")
    for c in out[:40]:
        bb = c["bbox"]
        log(f"  roof {c['label']} z {c['z']:.0f} ({(c['z'] - CP.G) / 100:.0f} m over G), "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")
    return out


def support_ok(clear, cluster, cx, cy, z, w, d):
    """Dense trace grid over the venue: every sample must land on a market slab at the one height, so a
    venue never straddles a slab edge, a bulkhead or a neighbouring roof."""
    pts = []
    xs = []
    x = cx - w / 2 + 75
    while x <= cx + w / 2 - 74:
        xs.append(x)
        x += 150.0
    ys = []
    y = cy - d / 2 + 75
    while y <= cy + d / 2 - 74:
        ys.append(y)
        y += 150.0
    for gx in xs:
        for gy in ys:
            pts.append((gx, gy))
    nxx = max(2, int(w / 150.0))
    nyy = max(2, int(d / 150.0))
    for i in range(nxx + 1):
        pts.append((cx - w / 2 + 20 + (w - 40) * i / nxx, cy - d / 2 + 20))
        pts.append((cx - w / 2 + 20 + (w - 40) * i / nxx, cy + d / 2 - 20))
    for j in range(nyy + 1):
        pts.append((cx - w / 2 + 20, cy - d / 2 + 20 + (d - 40) * j / nyy))
        pts.append((cx + w / 2 - 20, cy - d / 2 + 20 + (d - 40) * j / nyy))
    for (gx, gy) in pts:
        zn, who = roof_at(clear, gx, gy)
        if zn is None or abs(zn - z) > ROOF_FLAT_TOL or not host_match(who, cluster):
            return False, (gx, gy, zn, who)
    return True, None


def try_roof_venue(clear, cluster, w, d, tries=40):
    """Search centre-out inside the traced flat area for one validated spot. Returns (cx, cy) or None."""
    bb = cluster["bbox"]
    cx0, cx1 = bb[0] + w / 2, bb[1] - w / 2
    cy0, cy1 = bb[2] + d / 2, bb[3] - d / 2
    if cx1 < cx0 or cy1 < cy0:
        return None
    mx, my = (bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2
    cands = []
    gx = cx0
    while gx <= cx1 + 1:
        gy = cy0
        while gy <= cy1 + 1:
            cands.append((math.hypot(gx - mx, gy - my), gx, gy))
            gy += 250.0
        gx += 250.0
    cands.sort()
    tried = 0
    for _dist, gx, gy in cands:
        if tried >= tries:
            break
        tried += 1
        why = clear.blocked_by(gx - w / 2, gx + w / 2, gy - d / 2, gy + d / 2,
                               cluster["z"] + 1, cluster["z"] + 400, margin=MARGIN)
        if why is not None:
            continue
        ok, _bad = support_ok(clear, cluster, gx, gy, cluster["z"], w, d)
        if not ok:
            continue
        return gx, gy
    return None


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    build_materials()
    build_pieces()
    b = Batch()

    blocks = sorted(DP.theme_blocks("market"))
    log(f"market blocks ({len(blocks)}): {', '.join(blocks)}")

    venues = 0
    # ground venues: one per block at most, kinds cycling stalls / court / beer garden
    for bi, block in enumerate(blocks):
        kind = KIND_CYCLE[bi % len(KIND_CYCLE)]
        venues += 1
        try:
            got = try_ground_venue(clear, b, block, kind, venues)
        except Exception as e:  # noqa: BLE001
            log(f"venue on {block} failed ({e}); its queued pieces were dropped, continuing")
            got = None
        if got:
            count(f"venue_{kind}")
        else:
            venues -= 1

    # roof venues: a beer terrace first, then a lantern court where a second slab validates
    clusters = scan_roofs(clear, blocks)
    roof_plan = [("roof_beer", [(2600.0, 1800.0), (2300.0, 1600.0), (2000.0, 1400.0)]),
                 ("court", [(2200.0, 1800.0), (1900.0, 1500.0)])]
    roofs_built = 0
    for cluster in clusters:
        if roofs_built >= MAX_ROOF:
            break
        kind_pref, sizes = roof_plan[min(roofs_built, len(roof_plan) - 1)]
        found = None
        for (w, d) in sizes:
            for (ww, dd) in ((w, d), (d, w)):
                if ww < 1200 or dd < 1200:
                    continue
                spot = try_roof_venue(clear, cluster, ww, dd)
                if spot:
                    found = (kind_pref, spot[0], spot[1], ww, dd)
                    break
            if found:
                break
        if not found:
            log(f"no validated 12 m+ spot on roof {cluster['label']} at z {cluster['z']:.0f}: skipped")
            continue
        kind_pref, cx, cy, w_used, d_used = found
        venues += 1
        roofs_built += 1
        clear.claim(cx - w_used / 2, cx + w_used / 2, cy - d_used / 2, cy + d_used / 2,
                    cluster["z"] + 1, cluster["z"] + 400)
        vb = Batch()
        try:
            if kind_pref == "roof_beer":
                name = NAMES_ROOF[(roofs_built - 1) % len(NAMES_ROOF)]
                build_roof_beer(vb, cx, cy, cluster["z"], w_used, d_used, venues, name)
            else:
                name = NAMES_COURT[(venues - 1) % len(NAMES_COURT)]
                build_court(vb, cx, cy, cluster["z"], w_used, d_used, venues, name, roof=True)
        except Exception as e:  # noqa: BLE001
            log(f"roof venue on {cluster['label']} failed ({e}); its queued pieces were dropped")
            venues -= 1
            roofs_built -= 1
            continue
        b.merge(vb)
        count(f"venue_{kind_pref}")
        log(f"venue {venues}: '{name}' ({kind_pref}, {w_used / 100:.0f} x {d_used / 100:.0f} m) on {cluster['label']} "
            f"roof at ({cx:.0f},{cy:.0f},{cluster['z']:.0f}), {(cluster['z'] - CP.G) / 100:.0f} m over street datum")

    b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"venues built: {venues} (target 6 to 12; ground venues one per market block at most, "
        f"{roofs_built} on roofs)")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
