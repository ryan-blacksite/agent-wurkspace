"""hang_fashion: Fashion Row hangouts (job 285 of the office swarm).

SWARM.md job 285, word for word:
"Hangout layer (add-only): Fashion Row: champagne bars, rooftop terraces on the flagships, boutique cafe patios"
Label prefix hfsx_, folder City/Hangout/Fashion, needs jobs 194 (r3_fashion) and 200 (its fix) in the PC run
order.

Ryan (Dec 13), the utopia rule: this city is a utopia with tons of places to hang out, added in everywhere;
nothing built is torn out, moved or hidden. Fashion Row's theme is Rodeo Drive polish: pale stone, whites,
glass, black metal and brushed steel (no browns), champagne-gold warmth only in the light, invented names.

Hangout-layer rules (SWARM.md 265-289), as they apply here:
- Additions only. This script destroys only hfsx_ actors (its own, at the start). It never destroys, moves,
  hides or re-materials another job's actor. Removes: nothing.
- Every place is somewhere to sit and talk: a bar with a finned counter, a back-bar with lit bottle shelves and
  stools, a lit name sign; lounge sofas and chairs round a fire pit; dining tables with chairs; pergolas,
  umbrellas and festoon string lights for shade and warm light; stone planters with shrubs and palms; small
  shadowless warm point lights. All furniture is meshes built here at run time (the raw-mesh recipe of
  street_life.py / hang_rooftops.py, under this job's own prefix); no engine primitives, no people, no real
  brands.
- Ground places are found, never guessed: inside the Fashion Row blocks (district_plan.theme_blocks
  ("fashion"), J-K x N1-N7) a lattice of candidate spots is checked with city_clear.Clearance(own_prefix=
  "hfsx_") - nine ground samples (real land, no water, at most 60 cm of fall across the patio), a trace at the
  centre (not a roof, not a lawn), the street reference height of the block, and is_clear with a 150 cm margin
  so 3 m+ of walking room stays round every neighbouring building, tree and door. The first spot that passes
  in each block takes one patio; the box is then claimed. A patio is at most ~85 cm above the ground at its
  downhill edge, so no rail is needed on the ground deck.
- Roof places (the flagships, the design hotel, the gallery pavilion r3_fashion built): found the way
  city_rooftops.py finds roofs - a downward trace past HLOD stand-ins and hidden actors. A roof point counts
  only on an fshx_ roof surface (terrace deck, crown, gallery roof or boutique coping), at least 15 m above
  the traced street height round its own block, flat among its neighbours. A venue is accepted only when a
  dense trace grid over it (and its rail line) all lands on that roof at the one height, and the 4 m-margin
  clearance check passes, so it stands clear of the rooftop plant, bars, topiary and pergolas already there.
  The lounge then sits on the existing terrace surface inside its existing glass rail - no new deck, no second
  rail. At most three roof lounges, one per roof plane (block + height).
- Aim 6 to 12 places: up to eight ground patios (one per suitable block, alternating champagne bar and lounge
  terrace) plus up to three roof lounges. A district with no room logs that and ends cleanly.

Run in the live editor (PC session only, after jobs 194/200 have run):
    py "Scripts/hang_fashion.py"
Log: hang_fashion.txt next to this script.

Photoreal pass 467 (Dec 13, a different-family worker): edits this script in place, same prefix and
folder. Nothing moves: every venue keeps the place and size the base script gives it. The pass adds
lit glass (reused project glass MI_SF_Glass / M_RB_Glass, own translucent fallback), glass wind guards
on the fire pits, table lanterns and glassware on the bar and table tops, a lit counter-front strip on
the bars, and fixes the fire-pit coals (they poked through the bowl wall). No browns, no people.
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

P = "hfsx_"
FOLDER = "City/Hangout/Fashion"
ASSETS = "/Game/City/Hangout/Fashion"

STEP = 600.0             # roof-scan lattice (6 m)
ROOF_MIN = 1500.0        # a roof must be at least this far above the block's street height (15 m)
FLAT_TOL = 60.0          # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN_ROOF = 400.0      # keep 4 m clear of rooftop plant, bars, topiary and hatches
MARGIN_GROUND = 150.0    # keep 1.5 m clear of buildings, trees and doors on the ground (3 m walking room)
MAX_GROUND = 8
MAX_ROOF = 3
MAX_LIGHTS = 30          # shadowless point lights, budget for the whole job
SEED = 28577
WATER_Z = -3750.0

PALM = "/Game/Exterior/Props/SM_ext_palm"      # on main: unreal/Content/Exterior/Props/SM_ext_palm.uasset
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"    # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset
# fshx_ parts that are a roof surface a lounge may stand on (r3_fashion's labels)
ROOF_WORDS = ("ter_deck", "flg_crown", "htl_crown", "gal_roof", "btq_coping", "btq_cornice")
# topmost hits that mean "this spot is a roof or a building, not ground"
NOT_GROUND_PREFIXES = ("towx_", "hqk_", "bldk_", "entx_", "rtopx_")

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
NO_SHADOW_MATS = ("glass", "glow", "flame", "coal", "bulb", "bottle")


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
        # the material is part of the queue key: the same mesh in three bottle colours stays three queues
        ent = self.q.setdefault((key, sm, no_shadow, id(mat)), (mat, []))
        ent[1].append(xform(x, y, z, yaw, s))

    def merge(self, other):
        for k, (mat, ts) in other.q.items():
            if k in self.q:
                self.q[k][1].extend(ts)
            else:
                self.q[k] = (mat, list(ts))

    def flush(self):
        n = 0
        for (key, sm, no_shadow, _mat_id), (mat, ts) in self.q.items():
            ism_actor(key, sm, [mat], ts, no_shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


def local(x, y, yaw, lx, ly):
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


def is_water_z(z):
    return z is None or abs(z - WATER_Z) <= 5.0


# ------------------------------------------------------------------ materials (own, in ASSETS)
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None, opacity=None):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    if opacity is not None:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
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
    if opacity is not None:
        o = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 450)
        o.set_editor_property("r", float(opacity))
        mel.connect_material_property(o, "", MP.MP_OPACITY)
    mel.recompile_material(m)
    return m


MAT = {}
MAT_OK = {}

GLASS = [None]       # lit glass for glassware, lantern chimneys and fire-pit wind guards
GLASS_CANDIDATES = ("/Game/City/Storefronts/MI/MI_SF_Glass", "/Game/City/RealBuildings/M_RB_Glass",
                    "/Game/City/Shops/M_SHOP_Glass")


def resolve_glass():
    """Reuse a project glass material (the photoreal-pass recipe); only make our own when none exists."""
    for path in GLASS_CANDIDATES:
        m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if m is not None:
            GLASS[0] = m
            MAT["glass"] = m
            unreal.MaterialEditingLibrary.set_base_material_usage(
                m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            log(f"glass: reusing project material {path}")
            return
    GLASS[0] = make_mat("M_Hfsx_GlassLit", (0.55, 0.62, 0.65), 0.08, 0.0, 0.35, opacity=0.35)
    MAT["glass"] = GLASS[0]
    log("glass: no project glass found, made M_Hfsx_GlassLit (translucent, opacity 0.35)")


def build_materials():
    specs = {
        "stone": ("M_Hfsx_StonePale", (0.62, 0.61, 0.58), 0.65, 0.0, None),
        "stone_mid": ("M_Hfsx_StoneMid", (0.47, 0.47, 0.46), 0.70, 0.0, None),
        "dark_stone": ("M_Hfsx_DarkStone", (0.07, 0.07, 0.075), 0.35, 0.0, None),
        "white": ("M_Hfsx_White", (0.80, 0.80, 0.79), 0.45, 0.0, None),
        "black_metal": ("M_Hfsx_BlackMetal", (0.030, 0.030, 0.035), 0.40, 0.85, None),
        "steel": ("M_Hfsx_Steel", (0.56, 0.56, 0.57), 0.32, 1.0, None),
        "fabric": ("M_Hfsx_FabricLight", (0.62, 0.62, 0.60), 0.92, 0.0, None),
        "slate": ("M_Hfsx_FabricSlate", (0.24, 0.27, 0.31), 0.90, 0.0, None),
        "fabric_white": ("M_Hfsx_FabricWhite", (0.82, 0.82, 0.80), 0.85, 0.0, None),
        "soil": ("M_Hfsx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, None),
        "glow": ("M_Hfsx_GlowWarm", (1.00, 0.62, 0.28), 0.40, 0.0, 3.0),
        "flame": ("M_Hfsx_Flame", (1.00, 0.40, 0.06), 0.40, 0.0, 4.0),
        "coal": ("M_Hfsx_Coal", (0.50, 0.12, 0.02), 0.80, 0.0, 1.2),
        "bottle_amber": ("M_Hfsx_BottleAmber", (0.55, 0.36, 0.12), 0.15, 0.0, 0.6),
        "bottle_green": ("M_Hfsx_BottleGreen", (0.05, 0.20, 0.08), 0.15, 0.0, 0.4),
        "bottle_clear": ("M_Hfsx_BottleClear", (0.50, 0.55, 0.55), 0.10, 0.0, 0.3),
    }
    for key, (name, rgb, rough, metal, emit) in specs.items():
        MAT[key] = make_mat(name, rgb, rough, metal, emit)
        MAT_OK[key] = True
    MAT_OK["palm"] = unreal.EditorAssetLibrary.does_asset_exist(PALM)
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    resolve_glass()
    if not MAT_OK["palm"]:
        log(f"{PALM} not found: no palms")
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: planters get soil only")


# ------------------------------------------------------------------ generated meshes (no engine primitives)
# The raw-mesh machinery of street_life.py / city_rooftops.py / hang_rooftops.py, copied here under this job's
# own prefix: every furniture piece is a real mesh built once from raw triangles, chamfered boxes, lathes and
# bars, each carrying one material; a piece is a few meshes placed with one transform. Local frame: base at
# z 0, centred on x 0, y 0; seating local forward is +x (the sitter faces +x, the backrest is on the -x side).
FLIP = True      # triangle winding of the generated meshes (as street_life.py / city_rooftops.py)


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
    """Raw mesh data (street_life.py's recipe): each triangle keeps how it should face and build() turns it."""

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
                mode = "away" if mode == "out" else mode
            self.t.append((a + base, b + base, c + base, (mode, ref2)))
        return self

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

    def lathe(self, cx, cy, prof, n=24, top=True, bottom=False, inner=False):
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
    name = "SM_Hfsx_" + "".join(w.capitalize() for w in key.split("_"))
    if name not in MESHES:
        MESHES[name] = mesh_asset(name, md)
    return MESHES[name]


# ---- furniture meshes (local frame: base z 0, centred x/y, seating faces +x)
def tilted_box(sx, sy, sz):
    return MD().box(-sx / 2, sx / 2, -sy / 2, sy / 2, -sz / 2, sz / 2, min(2.0, sx / 4.0))


def m_sofa():
    frame = MD()
    frame.box(-42, 40, -105, 105, 14, 36, 2.0)
    frame.box(-42, -28, -105, 105, 36, 80, 2.0)
    for sy in (-1.0, 1.0):
        frame.box(-42, 42, (95 if sy > 0 else -105), (105 if sy > 0 else -95), 36, 64, 1.5)
    steel = MD()
    for sx in (-34.0, 32.0):
        for sy in (-92.0, 92.0):
            steel.box(sx - 3, sx + 3, sy - 3, sy + 3, 0, 14, 0.6)
    fabric = MD()
    for sy in (-51.5, 51.5):
        fabric.box(-28, 38, sy - 48, sy + 48, 36, 51, 3.0)
        fabric.add(tilted_box(14, 92, 42), (-23, sy, 60), pitch=-12.0)
    return [("sofa_frame", frame, "black_metal"), ("sofa_steel", steel, "steel"), ("sofa_fabric", fabric, "fabric")]


def m_lounge_chair():
    frame = MD()
    frame.box(-45, 45, -42, 42, 16, 34, 2.0)
    for sy in (-42, 42):
        frame.box(-32, 30, sy - 3, sy + 3, 34, 58, 1.2)
    frame.add(MD().box(-4, 4, -42, 42, -33, 33, 1.5), (-36, 0, 62), pitch=-38.0)
    steel = MD()
    for sx in (-36.0, 36.0):
        for sy in (-34.0, 34.0):
            steel.box(sx - 3, sx + 3, sy - 3, sy + 3, 0, 16, 0.6)
    fabric = MD()
    fabric.box(-18, 44, -38, 38, 34, 48, 3.0)
    fabric.add(tilted_box(11, 76, 56), (-27, 0, 63), pitch=-38.0)
    return [("chair_frame", frame, "black_metal"), ("chair_steel", steel, "steel"), ("chair_fabric", fabric, "slate")]


def m_coffee_table():
    top = MD().box(-62, 62, -31, 31, 40, 46, 1.5)
    legs = MD()
    legs.box(-54, 54, -24, 24, 12, 16, 0.6)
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
    fabric.box(-22, 22, -22, 22, 44, 50, 2.5)
    fabric.add(tilted_box(8, 42, 50), (-25, 0, 72), pitch=-10.0)
    steel = MD()
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            steel.box(sx - 2, sx + 2, sy - 2, sy + 2, 0, 44, 0.4)
    return [("dchair_fabric", fabric, "slate"), ("dchair_steel", steel, "steel")]


def m_stool():
    metal = MD()
    metal.cyl(0.0, 0.0, 7, 76, 4.5, 16)
    metal.cyl(0.0, 0.0, 0, 7, 24, 24)
    metal.tube(0.0, 0.0, 27, 31, 18, 15.5, 24)
    for a in (0.0, 90.0, 180.0, 270.0):
        r = math.radians(a)
        metal.bar((0.0, 0.0, 29.0), (16 * math.cos(r), 16 * math.sin(r), 29.0), 3.0)
    seat = MD().cyl(0.0, 0.0, 76, 84, 21, 24)
    back = MD()
    back.add(tilted_box(6, 40, 24), (-20, 0, 95), pitch=-8.0)
    back.bar((-19.0, -14.0, 84.0), (-21.0, -12.0, 92.0), 3.0)
    back.bar((-19.0, 14.0, 84.0), (-21.0, 12.0, 92.0), 3.0)
    return [("stool_metal", metal, "black_metal"), ("stool_seat", seat, "fabric"), ("stool_back", back, "black_metal")]


def m_bar_counter(ln):
    body = MD()
    body.box(-35, 35, -ln / 2, ln / 2, 8, 104, 2.0)
    body.box(-30, 30, -ln / 2 + 6, ln / 2 - 6, 0, 8, 0.8)
    fins = MD()
    y = -ln / 2 + 24
    while y <= ln / 2 - 24:
        fins.box(35, 40, y - 3, y + 3, 10, 100, 0.6)
        y += 18.0
    fins.box(38, 44, -ln / 2 + 10, ln / 2 - 10, 22, 27, 0.8)
    top = MD().box(-46, 46, -ln / 2 - 6, ln / 2 + 6, 104, 111, 1.5)
    # pass 467: a lit counter-front strip under the top overhang (proud of the steel fins)
    glowst = MD().box(40, 43, -ln / 2 + 10, ln / 2 - 10, 94, 100, 0.4)
    return [(f"bar_body{int(ln)}", body, "black_metal"), (f"bar_fins{int(ln)}", fins, "steel"),
            (f"bar_top{int(ln)}", top, "stone"), (f"bar_glow{int(ln)}", glowst, "glow")]


def m_back_bar(ln):
    frame = MD()
    for sy in (-1.0, 1.0):
        frame.box(-20, 20, sy * (ln / 2 - 5) - 5, sy * (ln / 2 - 5) + 5, 0, 212, 1.5)
    frame.box(-20, -16, -ln / 2, ln / 2, 0, 212, 0.8)
    frame.box(-20, 20, -ln / 2, ln / 2, 206, 214, 1.2)
    shelves = MD()
    for z in (58, 108, 158):
        shelves.box(-16, 17, -ln / 2 + 6, ln / 2 - 6, z, z + 4, 0.6)
    strip = MD().box(14, 17, -ln / 2 + 10, ln / 2 - 10, 196, 199, 0.5)
    return [(f"back_frame{int(ln)}", frame, "black_metal"), (f"back_shelf{int(ln)}", shelves, "dark_stone"),
            (f"back_strip{int(ln)}", strip, "glow")]


def m_bottle():
    prof = [(0.0, 4.2), (20.0, 4.2), (24.0, 3.4), (29.0, 1.5), (32.0, 1.3)]
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), "bottle_clear")]


def m_pergola(span_y, span_x):
    posts = MD()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            posts.box(sx * span_x / 2 - 7, sx * span_x / 2 + 7, sy * span_y / 2 - 7, sy * span_y / 2 + 7, 0, 282, 1.2)
    beams = MD()
    for sy in (-1.0, 1.0):
        beams.box(-span_x / 2 - 10, span_x / 2 + 10, sy * span_y / 2 - 8, sy * span_y / 2 + 8, 272, 290, 1.2)
    for sx in (-1.0, 1.0):
        beams.box(sx * span_x / 2 - 8, sx * span_x / 2 + 8, -span_y / 2 + 8, span_y / 2 - 8, 272, 290, 1.2)
    slats = MD()
    x = -span_x / 2 - 6
    while x <= span_x / 2 + 6:
        slats.box(x, x + 9, -span_y / 2 - 14, span_y / 2 + 14, 290, 298, 0.8)
        x += 34.0
    return [(f"perg_post{int(span_x)}x{int(span_y)}", posts, "black_metal"),
            (f"perg_beam{int(span_x)}x{int(span_y)}", beams, "black_metal"),
            (f"perg_slat{int(span_x)}x{int(span_y)}", slats, "dark_stone")]


def m_umbrella():
    base = MD().cyl(0.0, 0.0, 0, 10, 27, 24)
    pole = MD().cyl(0.0, 0.0, 8, 240, 3.2, 12)
    canopy = MD().lathe(0.0, 0.0, [(230.0, 176.0), (242.0, 122.0), (252.0, 62.0), (260.0, 10.0)], 12, top=True)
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
    rim = MD().tube(0.0, 0.0, 38, 44, 62, 55, 28)
    # pass 467: coals were r54 and poked through the bowl wall (bowl r ~43 at z 18); r40 sits inside it
    coals = MD().cyl(0.0, 0.0, 16, 32, 40, 24)
    logs = MD()
    for a in (15.0, 75.0, 135.0):
        r = math.radians(a)
        logs.bar((-34 * math.cos(r), -34 * math.sin(r), 36.0), (34 * math.cos(r), 34 * math.sin(r), 38.0), 9.0)
    flame = MD().lathe(0.0, 0.0, [(34.0, 24.0), (46.0, 15.0), (62.0, 7.0), (78.0, 1.5)], 16, top=False)
    return [("fire_bowl", bowl, "black_metal"), ("fire_rim", rim, "steel"), ("fire_coal", coals, "coal"),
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
    return [("fpole", MD().cyl(0.0, 0.0, 0, 6, 16, 16).cyl(0.0, 0.0, 6, 312, 3.6, 12).cyl(0.0, 0.0, 306, 318, 6, 12),
             "black_metal")]


def m_bulb():
    bulb = MD().lathe(0.0, 0.0, [(0.0, 1.2), (3.0, 4.4), (7.0, 4.8), (11.0, 2.6), (13.0, 1.2)], 10, top=False)
    return [("bulb", bulb, "glow")]


def m_tumbler():
    """A heavy-base whisky tumbler, foot at z 0, with a pour inside (pass 467: bar/table glassware)."""
    glass = MD().lathe(0.0, 0.0, [(0.0, 3.4), (0.8, 3.6), (8.5, 4.0), (9.5, 3.8)], 14, top=False, bottom=True)
    pour = MD().cyl(0.0, 0.0, 1.2, 4.5, 3.0, 14)
    return [("tumbler", glass, "glass"), ("tumbler_pour", pour, "bottle_amber")]


def m_coupe():
    """A champagne coupe: foot, stem and wide bowl with a pale pour (pass 467)."""
    stem = MD().lathe(0.0, 0.0, [(0.0, 4.4), (1.0, 4.4), (1.5, 1.0), (10.0, 0.9), (11.0, 2.6)], 12,
                      top=False, bottom=True)
    bowl = MD().lathe(0.0, 0.0, [(11.0, 2.4), (12.5, 5.2), (14.5, 6.0)], 12, top=False)
    pour = MD().lathe(0.0, 0.0, [(11.6, 2.2), (12.6, 4.6), (13.4, 5.4)], 12, top=False)
    return [("coupe_stem", stem, "glass"), ("coupe_bowl", bowl, "glass"), ("coupe_pour", pour, "bottle_clear")]


def m_table_lantern():
    """A small table lantern: dark base, warm core, lit-glass chimney, dark cap (pass 467)."""
    base = MD().cyl(0.0, 0.0, 0, 3, 6.5, 16).cyl(0.0, 0.0, 3, 5, 2.0, 10)
    core = MD().cyl(0.0, 0.0, 5, 16, 2.6, 10)
    chim = MD().lathe(0.0, 0.0, [(5.0, 4.6), (17.0, 3.8), (19.0, 3.2)], 12, top=False)
    cap = MD().cyl(0.0, 0.0, 19, 21, 3.6, 12)
    return [("tlant_base", base, "black_metal"), ("tlant_core", core, "glow"),
            ("tlant_chim", chim, "glass"), ("tlant_cap", cap, "black_metal")]


def m_wind_guard():
    """An open glass cylinder round the fire-pit flame, standing on the rim (pass 467)."""
    return [("wind_guard", MD().tube(0.0, 0.0, 42.0, 82.0, 72.0, 69.5, 28), "glass")]


def m_deck(w, d):
    """Pavers (110 cm module, 2 cm joints, 5 cm thick) and a dark border strip, for a w x d patio."""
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


PARTS = {}


def build_pieces():
    specs = {
        "sofa": m_sofa(), "lounge_chair": m_lounge_chair(), "coffee_table": m_coffee_table(),
        "side_table": m_side_table(), "dining_table": m_dining_table(), "dining_chair": m_dining_chair(),
        "stool": m_stool(), "umbrella": m_umbrella(), "planter_long": m_planter_long(),
        "planter_box": m_planter_box(), "fire_pit": m_fire_pit(),
        "bench": m_bench(), "festoon_pole": m_festoon_pole(), "bulb": m_bulb(),
        "tumbler": m_tumbler(), "coupe": m_coupe(), "table_lantern": m_table_lantern(),
        "wind_guard": m_wind_guard(),
    }
    for ln in (400.0, 600.0, 800.0):
        specs[f"bar{int(ln)}"] = m_bar_counter(ln)
        specs[f"backbar{int(ln)}"] = m_back_bar(ln)
    for (sx, sy) in ((900.0, 360.0), (700.0, 520.0)):
        specs[f"pergola{int(sx)}x{int(sy)}"] = m_pergola(sy, sx)
    for ln in (420.0, 600.0):
        specs[f"sign{int(ln)}"] = m_sign_panel(ln)
    specs["bottle"] = [("bottle", m_bottle()[0][1], "bottle_clear")]
    for piece, parts in specs.items():
        PARTS[piece] = []
        for key, md, mk in parts:
            PARTS[piece].append((key, mesh_of(key, md), mk))
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))
    return PARTS


def deck_meshes(w, d):
    return [(key, mesh_of(key, md), mk) for key, md, mk in m_deck(w, d)]


def place(b, piece, x, y, z, yaw=0.0, s=1.0):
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
        b.mesh("bottle", sm, MAT[mk], wx, wy, z + shelf_z + 4, yaw, rng.uniform(0.9, 1.1), no_shadow=True)
    count("bottle_row", n)


# ------------------------------------------------------------------ lights and text
# Pass 467: point lights and name texts spawn actors at once, while venue geometry waits in a Batch
# that is dropped when a venue fails. Queue them per venue and flush only on success, so a failed
# attempt leaves no orphan lights or texts behind.
_DEFER = None


def flush_deferred():
    global _DEFER
    ops = _DEFER if _DEFER is not None else []
    _DEFER = None
    for op in ops:
        if op[0] == "light":
            _, label, x, y, z, cd, radius, temp = op
            point_light(label, x, y, z, cd, radius, temp)
        else:
            _, label, text, x, y, z, yaw, size = op
            spawn_text(label, text, x, y, z, yaw, size)


def point_light(label, x, y, z, cd, radius, temp=2700.0):
    if _DEFER is not None:
        _DEFER.append(("light", label, x, y, z, cd, radius, temp))
        return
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


def spawn_text(label, text, x, y, z, yaw, size):
    """Lit name lettering just off a sign panel's face (yaw = the way the text faces, its outward normal)."""
    if _DEFER is not None:
        _DEFER.append(("text", label, text, x, y, z, yaw, size))
        return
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
        count("sign_text")
    except Exception as e:  # noqa: BLE001
        log(f"text {label} not made: {e}")


def flush_wire(b, wires, cx, cy, z, idx):
    if not wires.t:
        return
    key = f"wire{idx}"
    sm = mesh_asset("SM_Hfsx_Wire%d" % idx, wires)
    MESHES["SM_Hfsx_Wire%d" % idx] = sm
    b.mesh(key, sm, MAT["black_metal"], cx, cy, z, 0.0, 1.0, no_shadow=True)
    count("wire_run")


def string_lights(b, cx, cy, base_z, idx, runs):
    """Sagging festoon wires with bulbs between local points (lx, ly, lz above base_z), within one venue."""
    wires = MD()
    for p0, p1 in runs:
        steps = max(4, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 60.0))
        prev = p0
        for i in range(1, steps + 1):
            t = i / float(steps)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                 p0[2] + (p1[2] - p0[2]) * t - 55 * 4 * t * (1 - t))
            wires.bar(prev, p, 1.1)
            if i < steps:
                b.mesh("bulb", PARTS["bulb"][0][1], MAT["glow"], cx + p[0], cy + p[1], base_z + p[2] - 13,
                       0.0, 1.0, no_shadow=True)
                count("bulb")
            prev = p
    flush_wire(b, wires, cx, cy, base_z, idx)


NAMES = ["VELOURA CHAMPAGNE BAR", "THE GILDED SEAM TERRACE", "OPALINE BAR", "MAISON VELOURA ROOFTOP",
         "ATELIER LUMEN TERRACE", "NOIR ESSENTIEL LOUNGE", "VESPER CHAMPAGNE BAR", "THE VELVET RAIL CAFE",
         "CIEL COUTURE PATIO", "AURELLE ROOF BAR", "MARLOWE & GREY CAFE", "SEAM & SOLSTICE BAR"]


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
        ln = math.hypot(dx, dy) / n
        for k in range(3):
            off = -ln / 2 + 40 + (ln - 80) * (k + 0.5) / 3
            wx, wy = local(cx + x, cy + y, yaw, off, 0)
            place_shrub(b, wx, wy, z + 54, rng.uniform(0.48, 0.60))


def table_dressing(b, cx, cy, z, tx, ty, rng, top=78.0, r=44.0):
    """A table lantern and glassware on a table top at z + top (pass 467: no layout moves, just dressing)."""
    put(b, "table_lantern", cx, cy, z + top, tx, ty, rng.uniform(0, 360))
    for i in range(2):
        a = math.radians(rng.uniform(0, 360))
        rr = rng.uniform(0.55 * r, 0.9 * r)
        put(b, "tumbler" if i % 2 == 0 else "coupe", cx, cy, z + top,
            tx + rr * math.cos(a), ty + rr * math.sin(a), rng.uniform(0, 360))


def bar_dressing(b, cx, cy, z, bx, by, yaw, ln, rng):
    """Bottles and tumblers along the bar counter top (top at z + 111) (pass 467)."""
    sm = PARTS["bottle"][0][1]
    for i in range(3):
        ly = -ln / 2 + 90 + (ln - 180) * (i + 0.5) / 3 + rng.uniform(-14, 14)
        wx, wy = local(cx + bx, cy + by, yaw, 0, ly)
        b.mesh("bottle", sm, MAT[BOTTLE_MATS[i % 3]], wx, wy, z + 111, yaw,
               rng.uniform(0.9, 1.1), no_shadow=True)
        count("bottle_bar_top")
    for i in range(2):
        ly = -ln / 2 + 130 + (ln - 260) * (i + 0.5) / 2 + rng.uniform(-20, 20)
        wx, wy = local(cx + bx, cy + by, yaw, rng.uniform(-14, 14), ly)
        place(b, "tumbler", wx, wy, z + 111, rng.uniform(0, 360))


# ------------------------------------------------------------------ venue layouts (local frame, deck top = z)
def build_champagne(b, cx, cy, z, w, d, idx, name):
    """Champagne bar on a patio deck: back-bar and counter along the south edge under a pergola, stools,
    a fire-pit lounge, two dining tables, planters and string lights."""
    rng = random.Random(SEED + idx * 131)
    bar_y = -d / 2 + 235
    put(b, "backbar800", cx, cy, z, -60, -d / 2 + 88, 90.0)
    put(b, "bar800", cx, cy, z, -60, bar_y, 90.0)
    for i in range(6):
        put(b, "stool", cx, cy, z, -60 - 330 + i * 132, bar_y + 105, -90.0)
    for sz_ in (58, 108, 158):
        bottles_on_shelf(b, cx - 60, cy - d / 2 + 88, z, 90.0, 800.0, sz_, rng)
    bar_dressing(b, cx, cy, z, -60, bar_y, 90.0, 800.0, rng)
    # pergola over the bar; its name sign hangs on the front beam, facing into the venue (+y)
    put(b, "pergola900x360", cx, cy, z, -60, -d / 2 + 205, 0.0)
    sign_y = -d / 2 + 397
    put(b, "sign420", cx, cy, z + 248, -60, sign_y, 90.0)
    spawn_text(f"sign{idx}", name, cx - 60, cy + sign_y + 6, z + 264, 90.0, 52.0)
    point_light(f"bar{idx}", cx - 60, cy + bar_y + 40, z + 245, 90.0, 850.0, 2700.0)
    # fire-pit lounge at the centre-north, chairs facing the fire
    fx, fy = -80, d * 0.10
    put(b, "fire_pit", cx, cy, z, fx, fy, 0.0)
    put(b, "wind_guard", cx, cy, z, fx, fy, 0.0)
    put(b, "sofa", cx, cy, z, fx + 240, fy, 180.0)
    put(b, "lounge_chair", cx, cy, z, fx - 235, fy - 110, 45.0)
    put(b, "lounge_chair", cx, cy, z, fx - 235, fy + 110, -45.0)
    put(b, "side_table", cx, cy, z, fx + 240, fy + 170, 0.0)
    put(b, "side_table", cx, cy, z, fx - 120, fy + 205, 0.0)
    put(b, "table_lantern", cx, cy, z + 57, fx + 240, fy + 170, 0.0)
    put(b, "table_lantern", cx, cy, z + 57, fx - 120, fy + 205, 0.0)
    point_light(f"fire{idx}", cx + fx, cy + fy, z + 110, 65.0, 700.0, 2200.0)
    # dining tables on the east side, chairs facing in to the tables
    for (tx_, ty_) in ((w / 2 - 330, -d * 0.16), (w / 2 - 330, d * 0.30)):
        put(b, "dining_table", cx, cy, z, tx_, ty_, 0.0)
        table_dressing(b, cx, cy, z, tx_, ty_, rng)
        for a in (40.0, 140.0, 220.0, 320.0):
            chx, chy = local(tx_, ty_, 0.0, 108 * math.cos(math.radians(a)), 108 * math.sin(math.radians(a)))
            put(b, "dining_chair", cx, cy, z, chx, chy, a + 180.0)
        put(b, "umbrella", cx, cy, z, tx_ - 150, ty_ + 150, 0.0)
    planter_row(b, cx, cy, z, -w / 2 + 330, d / 2 - 105, w / 2 - 330, d / 2 - 105, 2, rng)
    planter_row(b, cx, cy, z, -w / 2 + 105, -d * 0.05, -w / 2 + 105, d / 2 - 330, 2, rng)
    # string lights: pergola front posts to festoon poles at the north corners, then pole to pole
    for (px_, py_) in ((-w / 2 + 210, d / 2 - 210), (w / 2 - 210, d / 2 - 210)):
        put(b, "festoon_pole", cx, cy, z, px_, py_, 0.0)
    p_a = (-60 - 450, -d / 2 + 385, 292)
    p_b = (-60 + 450, -d / 2 + 385, 292)
    p_nw = (-w / 2 + 210, d / 2 - 210, 312)
    p_ne = (w / 2 - 210, d / 2 - 210, 312)
    string_lights(b, cx, cy, z, idx, [(p_a, p_nw), (p_b, p_ne), (p_nw, p_ne)])
    point_light(f"lounge{idx}", cx + fx, cy + fy + 260, z + 200, 40.0, 800.0, 2700.0)


def build_lounge(b, cx, cy, z, w, d, idx, name):
    """Boutique lounge terrace: fire-pit cluster, a pergola corner lounge, a short drinks counter with its
    sign, a bench along the east edge, palms and planters, string lights."""
    rng = random.Random(SEED + idx * 149)
    put(b, "bench", cx, cy, z, w / 2 - 175, 0, 0.0)
    fx, fy = -w * 0.05, -d * 0.05
    put(b, "fire_pit", cx, cy, z, fx, fy, 0.0)
    put(b, "wind_guard", cx, cy, z, fx, fy, 0.0)
    put(b, "sofa", cx, cy, z, fx - 250, fy, 0.0)
    put(b, "lounge_chair", cx, cy, z, fx + 150, fy - 190, 135.0)
    put(b, "lounge_chair", cx, cy, z, fx + 150, fy + 190, -135.0)
    put(b, "coffee_table", cx, cy, z, fx - 140, fy, 0.0)
    table_dressing(b, cx, cy, z, fx - 140, fy, rng, top=46.0, r=20.0)
    point_light(f"fire{idx}", cx + fx, cy + fy, z + 110, 65.0, 700.0, 2200.0)
    # pergola shade over the north-west corner lounge
    put(b, "pergola700x520", cx, cy, z, -w / 2 + 470, d / 2 - 380, 0.0)
    put(b, "lounge_chair", cx, cy, z, -w / 2 + 380, d / 2 - 460, 90.0)
    put(b, "lounge_chair", cx, cy, z, -w / 2 + 560, d / 2 - 460, 90.0)
    put(b, "side_table", cx, cy, z, -w / 2 + 470, d / 2 - 300, 0.0)
    put(b, "table_lantern", cx, cy, z + 57, -w / 2 + 470, d / 2 - 300, 0.0)
    # short drinks counter at the south-west (90 cm working gap behind it), stools facing it, sign on two
    # festoon posts facing +x (into the venue)
    put(b, "backbar400", cx, cy, z, -w / 2 + 70, -d * 0.20, 0.0)
    put(b, "bar400", cx, cy, z, -w / 2 + 215, -d * 0.20, 0.0)
    bar_dressing(b, cx, cy, z, -w / 2 + 215, -d * 0.20, 0.0, 400.0, rng)
    for i in range(3):
        put(b, "stool", cx, cy, z, -w / 2 + 340, -d * 0.20 - 130 + i * 130, 180.0)
    for sz_ in (58, 108, 158):
        bottles_on_shelf(b, cx - w / 2 + 70, cy - d * 0.20, z, 0.0, 400.0, sz_, rng)
    for oy in (-170, 170):
        put(b, "festoon_pole", cx, cy, z, -w / 2 + 140, -d * 0.20 + oy, 0.0)
    put(b, "sign420", cx, cy, z + 252, -w / 2 + 140, -d * 0.20, 0.0)
    spawn_text(f"sign{idx}", name, cx - w / 2 + 146, cy - d * 0.20, z + 268, 0.0, 48.0)
    point_light(f"bar{idx}", cx - w / 2 + 300, cy - d * 0.20, z + 210, 70.0, 750.0, 2700.0)
    # palms in planter boxes at the north-east and south-east corners, clear of the bench
    for py_ in (d / 2 - 260, -d / 2 + 260):
        put(b, "planter_box", cx, cy, z, w / 2 - 330, py_, 0.0)
        place_palm(b, cx + w / 2 - 330, cy + py_, z + 52, 0.55)
    planter_row(b, cx, cy, z, -w / 2 + 330, d / 2 - 105, w / 2 - 330, d / 2 - 105, 2, rng)
    planter_row(b, cx, cy, z, -w / 2 + 330, -d / 2 + 105, w / 2 - 330, -d / 2 + 105, 2, rng)
    # string lights: festoon poles at the corners (the two bar posts double as south-west anchors)
    pole_pts = []
    for (px_, py_) in ((-w / 2 + 210, d / 2 - 210), (w / 2 - 210, d / 2 - 210),
                       (-w / 2 + 140, -d * 0.20 - 170), (-w / 2 + 210, -d / 2 + 210)):
        pole_pts.append((px_, py_, 312))
    for (px_, py_, _pz) in (pole_pts[0], pole_pts[1], pole_pts[3]):
        put(b, "festoon_pole", cx, cy, z, px_, py_, 0.0)
    runs = [(pole_pts[0], pole_pts[1]), (pole_pts[1], pole_pts[3]), (pole_pts[3], pole_pts[2])]
    string_lights(b, cx, cy, z, idx, runs)
    point_light(f"lounge{idx}", cx + fx, cy + fy, z + 190, 40.0, 800.0, 2700.0)


def build_roof_lounge(b, cx, cy, z, w, d, idx, name):
    """A champagne lounge on an existing fshx_ roof terrace surface (no new deck or rail: the terrace r3_fashion
    built already has both; this adds the bar, seating and planting in its clear middle)."""
    rng = random.Random(SEED + idx * 167)
    # champagne counter along the north edge: back-bar at the rail, stools facing it, sign on two posts
    put(b, "backbar600", cx, cy, z, 0, d / 2 - 88, 90.0)
    put(b, "bar600", cx, cy, z, 0, d / 2 - 235, 90.0)
    for i in range(4):
        put(b, "stool", cx, cy, z, -195 + i * 130, d / 2 - 340, 90.0)
    for sz_ in (58, 108, 158):
        bottles_on_shelf(b, cx, cy + d / 2 - 88, z, 90.0, 600.0, sz_, rng)
    bar_dressing(b, cx, cy, z, 0, d / 2 - 235, 90.0, 600.0, rng)
    for ox in (-260, 260):
        put(b, "festoon_pole", cx, cy, z, ox, d / 2 - 160, 0.0)
    put(b, "sign600", cx, cy, z + 252, 0, d / 2 - 160, 90.0)
    spawn_text(f"sign{idx}", name, cx, cy + d / 2 - 166, z + 268, -90.0, 48.0)
    point_light(f"bar{idx}", cx, cy + d / 2 - 300, z + 210, 70.0, 750.0, 2700.0)
    # fire-pit lounge centre-south-west, sofa facing east across the fire
    fx, fy = -250, -d * 0.18
    put(b, "fire_pit", cx, cy, z, fx, fy, 0.0)
    put(b, "wind_guard", cx, cy, z, fx, fy, 0.0)
    put(b, "sofa", cx, cy, z, fx - 240, fy, 0.0)
    put(b, "lounge_chair", cx, cy, z, fx + 230, fy - 185, 135.0)
    put(b, "lounge_chair", cx, cy, z, fx + 230, fy + 185, -135.0)
    put(b, "coffee_table", cx, cy, z, fx - 130, fy, 0.0)
    table_dressing(b, cx, cy, z, fx - 130, fy, rng, top=46.0, r=20.0)
    put(b, "side_table", cx, cy, z, fx - 240, fy + 175, 0.0)
    put(b, "table_lantern", cx, cy, z + 57, fx - 240, fy + 175, 0.0)
    point_light(f"fire{idx}", cx + fx, cy + fy, z + 110, 65.0, 700.0, 2200.0)
    # one dining table on the east side, chairs facing in, umbrella beside it
    tx_, ty_ = w / 2 - 350, 40
    put(b, "dining_table", cx, cy, z, tx_, ty_, 0.0)
    table_dressing(b, cx, cy, z, tx_, ty_, rng)
    for a in (40.0, 140.0, 220.0, 320.0):
        chx, chy = local(tx_, ty_, 0.0, 108 * math.cos(math.radians(a)), 108 * math.sin(math.radians(a)))
        put(b, "dining_chair", cx, cy, z, chx, chy, a + 180.0)
    put(b, "umbrella", cx, cy, z, tx_ + 150, ty_ - 180, 0.0)
    # palms in planter boxes at the south corners, planters along the south edge
    for px_ in (-w / 2 + 330, w / 2 - 330):
        put(b, "planter_box", cx, cy, z, px_, -d / 2 + 250, 0.0)
        place_palm(b, cx + px_, cy - d / 2 + 250, z + 52, 0.55)
    planter_row(b, cx, cy, z, -w / 2 + 330, -d / 2 + 105, w / 2 - 330, -d / 2 + 105, 2, rng)
    # string lights: south corner poles to the two bar-sign posts
    p_sw = (-w / 2 + 210, -d / 2 + 210, 312)
    p_se = (w / 2 - 210, -d / 2 + 210, 312)
    for (px_, py_, _pz) in (p_sw, p_se):
        put(b, "festoon_pole", cx, cy, z, px_, py_, 0.0)
    p_bw = (-260, d / 2 - 160, 312)
    p_be = (260, d / 2 - 160, 312)
    string_lights(b, cx, cy, z, idx, [(p_sw, p_se), (p_se, p_be), (p_sw, p_bw)])


# ------------------------------------------------------------------ traces and blocks
_IGN = []

BLOCKS = []      # (name, x0, x1, y0, y1)


def block_of(x, y):
    for name, x0, x1, y0, y1 in BLOCKS:
        if x0 <= x <= x1 and y0 <= y <= y1:
            return name
    return None


def block_centre(name):
    x0, x1, y0, y1 = OP.block(name)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def hidden_actors():
    """Actors the roof traces look through: every actor whose meshes are all hidden. Ours are destroyed first."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def trace_down(clear, x, y):
    """(top z, label of the actor hit) under (x, y): a downward complex trace past HLOD stand-ins and the hidden
    actors in _IGN (the way city_rooftops.py traces). Our own pieces are destroyed before the scan."""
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


def is_roof_label(label):
    return label.startswith("fshx_") and any(w in label for w in ROOF_WORDS)


def is_building_label(label):
    """A topmost hit that is a roof or a building, so the spot under it is not open ground."""
    if label.startswith(NOT_GROUND_PREFIXES):
        return True
    return is_roof_label(label) or label.startswith(
        ("fshx_flg_", "fshx_htl_", "fshx_gal_", "fshx_btq_", "fshx_gar_"))


_REFS = {}


def street_ref(clear, block):
    """The block's street height: the highest traced ground just inside its block line (cached per block)."""
    if block in _REFS:
        return _REFS[block]
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hx, hy = (x1 - x0) / 2.0 - 700.0, (y1 - y0) / 2.0 - 700.0
    zs = []
    for (lx, ly) in ((hx, hy), (-hx, hy), (hx, -hy), (-hx, -hy), (hx, 0.0), (-hx, 0.0), (0.0, hy), (0.0, -hy)):
        z = clear.ground(cx + lx, cy + ly)
        if not is_water_z(z):
            zs.append(z)
    ref = max(zs) if len(zs) >= 3 else None
    _REFS[block] = ref
    log(f"  {block}: street reference height {ref if ref is None else round(ref)} "
        f"from {len(zs)} samples just inside the block line")
    return ref


# ------------------------------------------------------------------ ground places
def find_ground(clear, block, w, d):
    """The first clear flat spot for a w x d patio deck in this block, centre-out. Returns
    (cx, cy, mn, mx) or None (logged). Every check is a real trace / clearance check, nothing guessed."""
    ref = street_ref(clear, block)
    if ref is None:
        log(f"  {block}: no street height traced (no land?) - no patio")
        return None
    cx, cy = block_centre(block)
    offs = []
    step = 600.0
    n = int(2700.0 / step)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            offs.append((math.hypot(i * step, j * step), i * step, j * step))
    offs.sort()
    for _dist, lx, ly in offs:
        px, py = cx + lx, cy + ly
        zc, who = trace_down(clear, px, py)
        if zc is None or is_building_label(who) or "lawn" in who.lower():
            continue
        zs = []
        ok = True
        # samples on the deck edges and corners too, so mn is the lowest ground the deck edge stands on
        for ox in (-w / 2, 0.0, w / 2):
            for oy in (-d / 2, 0.0, d / 2):
                z = clear.ground(px + ox, py + oy)
                if is_water_z(z):
                    ok = False
                    break
                zs.append(z)
            if not ok:
                break
        if not ok or not zs:
            continue
        mn, mx = min(zs), max(zs)
        if mx - mn > 60.0 or abs(mx - ref) > 700.0:
            continue
        if clear.blocked_by(px - w / 2, px + w / 2, py - d / 2, py + d / 2,
                            mn - 60.0, mx + 360.0, margin=MARGIN_GROUND) is not None:
            continue
        if not clear.is_clear(px - w / 2, px + w / 2, py - d / 2, py + d / 2,
                              mn - 60.0, mx + 360.0, margin=MARGIN_GROUND,
                              what=f"patio on {block}"):
            continue
        return px, py, mn, mx
    log(f"  {block}: no clear flat patio spot (buildings, planting or slope everywhere) - skipped")
    return None


def build_ground_place(b, clear, block, kind, w, d, idx, name):
    spot = find_ground(clear, block, w, d)
    if spot is None:
        return False
    cx, cy, mn, mx = spot
    deck_top = mx + 25.0
    clear.claim(cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, mn - 60.0, deck_top + 360.0)
    lb = Batch()
    # stone plinth from under the lowest sampled ground to just under the pavers, then the paver deck on it
    ph = (deck_top - 4.0) - (mn - 60.0)
    plinth_md = MD().box(-w / 2, w / 2, -d / 2, d / 2, 0.0, ph, 2.0)
    plinth_key = f"plinth{int(w)}x{int(d)}x{int(ph)}"
    plinth_sm = mesh_asset("SM_Hfsx_" + plinth_key, plinth_md)
    lb.mesh(plinth_key, plinth_sm, MAT["stone_mid"], cx, cy, mn - 60.0, 0.0, 1.0)
    for key, sm, mk in deck_meshes(w, d):
        lb.mesh(key, sm, MAT[mk], cx, cy, deck_top - 5.0, 0.0, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("deck")
    global _DEFER
    _DEFER = []
    try:
        if kind == "champagne":
            build_champagne(lb, cx, cy, deck_top, w, d, idx, name)
        else:
            build_lounge(lb, cx, cy, deck_top, w, d, idx, name)
    except Exception:
        _DEFER = None
        raise
    flush_deferred()
    b.merge(lb)
    count(f"venue_{kind}")
    log(f"place {idx}: '{name}' ({kind} patio, {w / 100:.0f} x {d / 100:.0f} m) on {block} at ({cx:.0f},{cy:.0f}), "
        f"deck top {deck_top:.0f} (ground {mn:.0f}..{mx:.0f})")
    return True


# ------------------------------------------------------------------ roof places
def scan_roofs(clear):
    """Flat fshx_ roof points in the Fashion blocks, clustered by (block, height). Returns clusters with a
    bounding box (expanded by one lattice step: a flat point's roof extends past the sample)."""
    clusters = {}
    x_lo = min(b[1] for b in BLOCKS)
    x_hi = max(b[2] for b in BLOCKS)
    y_lo = min(b[3] for b in BLOCKS)
    y_hi = max(b[4] for b in BLOCKS)
    nx = int((x_hi - x_lo) / STEP)
    ny = int((y_hi - y_lo) / STEP)
    for i in range(nx):
        x = x_lo + (i + 0.5) * STEP
        for j in range(ny):
            y = y_lo + (j + 0.5) * STEP
            blk = block_of(x, y)
            if blk is None:
                continue
            ref = street_ref(clear, blk)
            if ref is None:
                continue
            z, who = trace_down(clear, x, y)
            if z is None or z < ref + ROOF_MIN or not is_roof_label(who):
                continue
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = trace_down(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                if zn is not None and abs(zn - z) <= FLAT_TOL and is_roof_label(wn) \
                        and block_of(x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a)) == blk:
                    good += 1
            if good < FLAT_NEED:
                continue
            ckey = (blk, int(round(z / 100.0)))
            c = clusters.setdefault(ckey, {"block": blk, "label": who, "zs": [], "pts": []})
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
    out.sort(key=lambda c: (-c["z"], c["block"], c["label"]))
    log(f"roof clusters: {len(out)} flat fshx_ roof planes at least 15 m over their block's street height")
    for c in out[:40]:
        bb = c["bbox"]
        log(f"  roof on {c['block']} [{c['label']}] z {c['z']:.0f}, "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")
    return out


def support_ok(clear, blk, cx, cy, z, w, d):
    """Dense trace grid over the venue and its perimeter: every sample must land on an fshx_ roof surface in
    the same block at the one height, so the lounge stands wholly on that flat roof."""
    pts = []
    xs = []
    x = cx - w / 2 + 75.0
    while x <= cx + w / 2 - 74.0:
        xs.append(x)
        x += 150.0
    ys = []
    y = cy - d / 2 + 75.0
    while y <= cy + d / 2 - 74.0:
        ys.append(y)
        y += 150.0
    for gx in xs:
        for gy in ys:
            pts.append((gx, gy))
    nxx = max(2, int(w / 150.0))
    nyy = max(2, int(d / 150.0))
    for i in range(nxx + 1):
        pts.append((cx - w / 2 + 20.0 + (w - 40.0) * i / nxx, cy - d / 2 + 20.0))
        pts.append((cx - w / 2 + 20.0 + (w - 40.0) * i / nxx, cy + d / 2 - 20.0))
    for j in range(nyy + 1):
        pts.append((cx - w / 2 + 20.0, cy - d / 2 + 20.0 + (d - 40.0) * j / nyy))
        pts.append((cx + w / 2 - 20.0, cy - d / 2 + 20.0 + (d - 40.0) * j / nyy))
    for (gx, gy) in pts:
        zn, who = trace_down(clear, gx, gy)
        if zn is None or abs(zn - z) > FLAT_TOL or not is_roof_label(who) or block_of(gx, gy) != blk:
            return False
    return True


def try_roof_venue(clear, cluster, w, d, tries=24):
    """Search nearest-to-a-flat-point first inside the traced flat area. Returns (cx, cy, z_at_spot)."""
    bb = cluster["bbox"]
    cx0, cx1 = bb[0] + w / 2, bb[1] - w / 2
    cy0, cy1 = bb[2] + d / 2, bb[3] - d / 2
    if cx1 < cx0 or cy1 < cy0:
        return None
    # nearest first to a traced flat point, not to the bbox centre: a cluster round a block's street wall has
    # the open court at its bbox centre, and centre-out candidates there would waste every try off-roof
    cands = []
    gx = cx0
    while gx <= cx1 + 1:
        gy = cy0
        while gy <= cy1 + 1:
            near = min(math.hypot(gx - px, gy - py) for (px, py) in cluster["pts"])
            cands.append((near, gx, gy))
            gy += 250.0
        gx += 250.0
    cands.sort()
    for _dist, gx, gy in cands[:tries + 40]:
        if clear.blocked_by(gx - w / 2, gx + w / 2, gy - d / 2, gy + d / 2,
                            cluster["z"] + 1.0, cluster["z"] + 400.0, margin=MARGIN_ROOF) is not None:
            continue
        if not clear.is_clear(gx - w / 2, gx + w / 2, gy - d / 2, gy + d / 2,
                              cluster["z"] + 1.0, cluster["z"] + 400.0, margin=MARGIN_ROOF,
                              what=f"roof lounge on {cluster['block']}"):
            continue
        if not support_ok(clear, cluster["block"], gx, gy, cluster["z"], w, d):
            continue
        z_spot, _who = trace_down(clear, gx, gy)
        if z_spot is None or abs(z_spot - cluster["z"]) > FLAT_TOL:
            continue
        return gx, gy, z_spot
    return None


def build_roof_place(b, clear, cluster, idx, name):
    for (w, d) in ((1600.0, 1400.0), (1400.0, 1600.0), (1400.0, 1200.0), (1200.0, 1400.0)):
        spot = try_roof_venue(clear, cluster, w, d)
        if not spot:
            continue
        cx, cy, z_spot = spot
        clear.claim(cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, z_spot + 1.0, z_spot + 400.0)
        lb = Batch()
        global _DEFER
        _DEFER = []
        try:
            build_roof_lounge(lb, cx, cy, z_spot + 0.5, w, d, idx, name)
        except Exception:
            _DEFER = None
            raise
        flush_deferred()
        b.merge(lb)
        count("venue_roof_lounge")
        log(f"place {idx}: '{name}' (roof lounge, {w / 100:.0f} x {d / 100:.0f} m) on the {cluster['block']} roof "
            f"[{cluster['label']}] at ({cx:.0f},{cy:.0f},{z_spot:.0f})")
        return True
    return False


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    log("photoreal pass 467: lit glass, wind guards, lanterns/glassware, lit bar fronts; coals fix; "
        "lights/texts deferred per venue")

    build_materials()
    build_pieces()
    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")

    blocks = DP.theme_blocks("fashion")
    BLOCKS[:] = [(name,) + OP.block(name) for name in blocks]
    log(f"Fashion Row blocks: {', '.join(blocks)}")

    b = Batch()
    idx = 0
    serial = 0     # label/wire number per attempt, so a failed build never leaves a duplicate sign label
    # ground patios first: one per block that has a clear flat spot, champagne and lounge alternating
    for block in sorted(blocks, key=OP.seed):
        if idx >= MAX_GROUND:
            break
        kind = "champagne" if idx % 2 == 0 else "lounge"
        # failed attempts must not consume a name or flip the kind for the next block
        name = NAMES[idx % len(NAMES)]
        serial += 1
        w, d = (1900.0, 1500.0) if kind == "champagne" else (1800.0, 1500.0)
        try:
            ok = build_ground_place(b, clear, block, kind, w, d, serial, name)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED ground place on {block} ({kind}), nothing from it merged: {e}\n"
                f"{traceback.format_exc()[-1500:]}")
            ok = False
        if ok:
            idx += 1
    log(f"ground places built: {idx}")

    # then roof lounges on the flagships / hotel / gallery roofs r3_fashion built, where a clear flat
    # patch remains inside the existing terrace rail
    roofs = 0
    if idx < MAX_GROUND + MAX_ROOF:
        for cluster in scan_roofs(clear):
            if roofs >= MAX_ROOF or idx >= MAX_GROUND + MAX_ROOF:
                break
            name = NAMES[idx % len(NAMES)]
            serial += 1
            try:
                ok = build_roof_place(b, clear, cluster, serial, name)
            except Exception as e:  # noqa: BLE001
                log(f"FAILED roof lounge on {cluster['block']}, nothing from it merged: {e}\n"
                    f"{traceback.format_exc()[-1500:]}")
                ok = False
            if ok:
                idx += 1
                roofs += 1
            else:
                log(f"no validated 12 m+ clear spot on the {cluster['block']} roof: skipped")

    b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"places built: {idx} ({idx - roofs} ground patios, {roofs} roof lounges; target 6 to 12)")
    log(f"lights used: {LIGHTS[0]} of {MAX_LIGHTS}; spots not clear: {clear.skipped}")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
