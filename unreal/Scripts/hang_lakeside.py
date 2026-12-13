"""hang_lakeside: Lakeside hangouts (job 282 of the office swarm).

SWARM.md job 282, word for word:
"Hangout layer (add-only): Lakeside: lake deck bars, a floating lounge, the boathouse club terrace"
Label prefix hlkx_, folder City/Hangout/Lakeside, needs job 191 (r3_lakeside) in the PC run order.

Ryan (Dec 13), the utopia rule at the top of SWARM.md: "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas + Miami + bougie
Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and enjoy the ambiance of that
place while talking to others. This is a virtual world!" Then: "That doesn't mean change a lot ... just add that
stuff in everywhere."

Hangout-layer rules for every job (SWARM.md, "Hangout layer (265-289)"), as they apply here:
- Additions only. Destroy only hlkx_ first. Never destroy, move or hide another job's actors. Removes: nothing.
- Each place is somewhere you'd want to sit and talk: seating clusters, a bar with a back-bar and lit bottles,
  warm light (string lights, lanterns, fire pits, point lights), shade (pergolas, umbrellas), planting (palms in
  planter boxes, shrub planters), glass rails on any edge over 1 m high, and a lit name sign with an invented
  name. Meshes built at run time the way the other photoreal scripts do it; no engine cubes, no people, no real
  brands, no browns on facades (pale stone, whites, slate fabric, black metal, steel, brass).
- Aim for 6 to 12 places per district, at least two of them on a roof or with a water or skyline view: every
  place here faces or floats on the water. Logs each place and where it went. No final pass (Ryan's hold).

Where the places go (nothing guessed):
- The district is district_plan.theme_blocks("lakeside") (A-D x N8-N9, eight 90 m blocks round centre
  (-30000, 96000)). The block uses are recomputed with r3_lakeside's own assign_uses/shore_fix logic (same seeds),
  so this job knows which block holds a lake, the restaurant, the boathouse club, the lofts and the park.
- Lake deck bars: on the lit promenade band of lake / restaurant / loft blocks, facing the water.
- Floating lounge: on the lake water itself (the probe must hit lakx_ water), off the planted island, joined to
  it by a short gangway; deck on float drums and piles, glass rail with a gate gap at the gangway.
- Boathouse club terrace: a ground terrace on the boathouse block facing the harbour/dock, plus a smaller dock
  bar on the same block facing the dock.
- Park pavilion: an open lounge pavilion in the estate park block.
Every candidate is traced (clear.ground / a water probe) and passes clear.is_clear before anything is built, then
claimed, so nothing lands in lanes, doors, stairs, other venues or the district's own buildings.

Run in the live editor (PC session only, after job 191 r3_lakeside):
    py "Scripts/hang_lakeside.py"
Log: hang_lakeside.txt next to this script.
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

P = "hlkx_"
FOLDER = "City/Hangout/Lakeside"
ASSETS = "/Game/City/Hangout/Lakeside"
THEME = "lakeside"

PALM = "/Game/Exterior/Props/SM_ext_palm"      # on main: unreal/Content/Exterior/Props/SM_ext_palm.uasset
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"    # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset
GLASS_EXISTING = "/Game/City/Storefronts/MI/MI_SF_Glass"   # on main, used as rail_glass by many jobs

MAX_VENUES = 10          # hangout rule: 6 to 12 places per district
MAX_LIGHTS = 30          # shadowless point lights, budget for the whole job
MARGIN = 100.0           # clearance margin round a venue (cm)
SEED = 28233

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
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(),
                                                                  unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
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
        "stone": ("M_Hlkx_StonePale", (0.62, 0.61, 0.58), 0.65, 0.0, None),
        "stone_mid": ("M_Hlkx_StoneMid", (0.47, 0.47, 0.46), 0.70, 0.0, None),
        "dark_stone": ("M_Hlkx_DarkStone", (0.07, 0.07, 0.075), 0.35, 0.0, None),
        "white": ("M_Hlkx_White", (0.80, 0.80, 0.79), 0.45, 0.0, None),
        "black_metal": ("M_Hlkx_BlackMetal", (0.030, 0.030, 0.035), 0.40, 0.85, None),
        "steel": ("M_Hlkx_Steel", (0.56, 0.56, 0.57), 0.32, 1.0, None),
        "brass": ("M_Hlkx_Brass", (0.50, 0.36, 0.14), 0.35, 1.0, None),
        "fabric": ("M_Hlkx_FabricLight", (0.62, 0.62, 0.60), 0.92, 0.0, None),
        "slate": ("M_Hlkx_FabricSlate", (0.24, 0.27, 0.31), 0.90, 0.0, None),
        "fabric_white": ("M_Hlkx_FabricWhite", (0.82, 0.82, 0.80), 0.85, 0.0, None),
        "soil": ("M_Hlkx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, None),
        "tile": ("M_Hlkx_PoolTile", (0.30, 0.52, 0.58), 0.25, 0.0, None),
        "water": ("M_Hlkx_PoolWater", (0.015, 0.16, 0.24), 0.06, 0.0, 0.5),
        "glow": ("M_Hlkx_GlowWarm", (1.00, 0.62, 0.28), 0.40, 0.0, 3.0),
        "flame": ("M_Hlkx_Flame", (1.00, 0.40, 0.06), 0.40, 0.0, 4.0),
        "coal": ("M_Hlkx_Coal", (0.50, 0.12, 0.02), 0.80, 0.0, 1.2),
        "bottle_amber": ("M_Hlkx_BottleAmber", (0.35, 0.16, 0.03), 0.15, 0.0, 0.4),
        "bottle_green": ("M_Hlkx_BottleGreen", (0.05, 0.20, 0.08), 0.15, 0.0, 0.4),
        "bottle_clear": ("M_Hlkx_BottleClear", (0.50, 0.55, 0.55), 0.10, 0.0, 0.3),
    }
    for key, (name, rgb, rough, metal, emit) in specs.items():
        MAT[key] = make_mat(name, rgb, rough, metal, emit)
        MAT_OK[key] = True
    if unreal.EditorAssetLibrary.does_asset_exist(GLASS_EXISTING):
        MAT["glass"] = unreal.load_asset(GLASS_EXISTING)
        log(f"rail glass: existing {GLASS_EXISTING}")
    else:
        MAT["glass"] = make_mat("M_Hlkx_Glass", (0.03, 0.045, 0.06), 0.03, 0.4)
        log("rail glass: own dark glass (storefront glass not found)")
    MAT_OK["glass"] = True
    MAT_OK["palm"] = unreal.EditorAssetLibrary.does_asset_exist(PALM)
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not MAT_OK["palm"]:
        log(f"{PALM} not found: no palms")
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: planters get soil only")


# ------------------------------------------------------------------ generated meshes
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
    """Raw mesh data. Each triangle keeps how it should face: ("away", point) for convex parts, ("out" / "in",
    axis point) for the walls of round parts round a vertical axis, ("dir", vector) for flat faces."""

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
        """A four-sided prism along p0 -> p1 whose section has half-axes sv and tv."""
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
        """A smooth round wall through prof [(z, r)] bottom to top; caps on request. inner: faces the axis."""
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
    """A static mesh asset ASSETS/name from an MD (city_rooftops.mesh_asset, with MD's facing rule)."""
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
    """The cached SM_Hlkx_<Key> asset for a part key."""
    name = "SM_Hlkx_" + "".join(w.capitalize() for w in key.split("_"))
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
    return [("sofa_frame", frame, "black_metal"), ("sofa_steel", steel, "steel"),
            ("sofa_fabric", fabric, "fabric")]


def m_lounge_chair():
    frame = MD()
    frame.box(-45, 45, -42, 42, 16, 34, 2.0)                          # seat frame
    for sy in (-42, 42):
        frame.box(-32, 30, sy - 3 if sy < 0 else sy - 3, sy + 3, 34, 58, 1.2)   # arms
    frame.add(MD().box(-4, 4, -42, 42, -33, 33, 1.5), (-36, 0, 62), pitch=-38.0)  # back shell, tilted
    steel = MD()
    for sx in (-36.0, 36.0):
        for sy in (-34.0, 34.0):
            steel.box(sx - 3, sx + 3, sy - 3, sy + 3, 0, 16, 0.6)
    fabric = MD()
    fabric.box(-18, 44, -38, 38, 34, 48, 3.0)                         # seat cushion
    fabric.add(tilted_box(11, 76, 56), (-27, 0, 63), pitch=-38.0)   # back cushion
    return [("chair_frame", frame, "black_metal"), ("chair_steel", steel, "steel"),
            ("chair_fabric", fabric, "slate")]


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
    return [("stool_metal", metal, "black_metal"), ("stool_seat", seat, "fabric"),
            ("stool_back", back, "black_metal")]


def m_bar_counter(ln):
    body = MD()
    body.box(-35, 35, -ln / 2, ln / 2, 8, 104, 2.0)                   # dark-metal body
    body.box(-30, 30, -ln / 2 + 6, ln / 2 - 6, 0, 8, 0.8)             # kick recess
    fins = MD()
    y = -ln / 2 + 24
    while y <= ln / 2 - 24:                                           # vertical fins proud of the front (+x)
        fins.box(35, 40, y - 3, y + 3, 10, 100, 0.6)
        y += 18.0
    fins.box(38, 44, -ln / 2 + 10, ln / 2 + 10, 22, 27, 0.8)           # footrail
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
    strip = MD().box(14, 17, -ln / 2 + 10, ln / 2 - 10, 196, 199, 0.5)   # warm strip under the top
    return [(f"back_frame{int(ln)}", frame, "black_metal"), (f"back_shelf{int(ln)}", shelves, "dark_stone"),
            (f"back_strip{int(ln)}", strip, "glow")]


def m_bottle():
    prof = [(0.0, 4.2), (20.0, 4.2), (24.0, 3.4), (29.0, 1.5), (32.0, 1.3)]
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), None)]   # material set per batch below


def m_pergola(span_y, span_x):
    posts = MD()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            posts.box(sx * span_x / 2 - 7, sx * span_x / 2 + 7, sy * span_y / 2 - 7, sy * span_y / 2 + 7, 0, 282, 1.2)
    beams = MD()
    for sy in (-1.0, 1.0):                                            # front/back beams along x (full width)
        beams.box(-span_x / 2 - 10, span_x / 2 + 10, sy * span_y / 2 - 8, sy * span_y / 2 + 8, 272, 290, 1.2)
    for sx in (-1.0, 1.0):                                            # side beams along y, butted between
        beams.box(sx * span_x / 2 - 8, sx * span_x / 2 + 8, -span_y / 2 + 8, span_y / 2 - 8, 272, 290, 1.2)
    slats = MD()
    x = -span_x / 2 - 6
    while x <= span_x / 2 + 6:                                        # slats across x, gaps between
        slats.box(x, x + 9, -span_y / 2 - 14, span_y / 2 + 14, 290, 298, 0.8)
        x += 34.0
    return [(f"perg_post{int(span_x)}x{int(span_y)}", posts, "black_metal"),
            (f"perg_beam{int(span_x)}x{int(span_y)}", beams, "black_metal"),
            (f"perg_slat{int(span_x)}x{int(span_y)}", slats, "dark_stone")]


def m_umbrella():
    base = MD().cyl(0.0, 0.0, 0, 10, 27, 24)
    pole = MD().cyl(0.0, 0.0, 8, 240, 3.2, 12)
    canopy = MD().lathe(0.0, 0.0, [(230.0, 176.0), (242.0, 122.0), (252.0, 62.0), (260.0, 10.0)], 24, top=True)
    canopy.cyl(0.0, 0.0, 258, 270, 2.2, 8)
    return [("umb_base", base, "dark_stone"), ("umb_pole", pole, "steel"),
            ("umb_canopy", canopy, "fabric_white")]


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
    return [("cab_post", posts, "black_metal"), ("cab_roof", roof, "fabric_white"),
            ("cab_curtain", curtains, "slate"), ("cab_bed", bed, "white"), ("cab_matt", matt, "fabric")]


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


def m_railrun(L):
    """One straight glass-rail run along local y, length L: posts, shoe, top rail and glass. Ends are left 4 cm
    short of the run ends so runs meeting at a corner never share a post (no coincident instances)."""
    posts, shoe, top_rail, glass = MD(), MD(), MD(), MD()
    n = max(2, int(round(L / 145.0)) + 1)
    for i in range(n):
        y = -L / 2 + 4 + (L - 8) * i / (n - 1)
        posts.box(-3, 3, y - 3, y + 3, 0, 112, 0.6)
    shoe.box(-4, 4, -L / 2 + 4, L / 2 - 4, 0, 13, 0.5)
    top_rail.box(-4.5, 4.5, -L / 2 + 4, L / 2 - 4, 106, 113, 0.8)
    glass.box(-0.7, 0.7, -L / 2 + 4, L / 2 - 4, 13, 106, 0.3)
    return [(f"rrun_post{int(L)}", posts, "black_metal"), (f"rrun_glass{int(L)}", glass, "glass"),
            (f"rrun_shoe{int(L)}", shoe, "black_metal"), (f"rrun_top{int(L)}", top_rail, "steel")]


def m_railcap():
    return [("rrun_cap", MD().box(-4, 4, -4, 4, 106, 113, 0.8), "steel")]


def m_pavilion(w, d):
    """An open lounge pavilion: four chunky posts, a flat roof slab with a dark fascia and a warm soffit."""
    posts = MD()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            posts.box(sx * (w / 2 - 60) - 9, sx * (w / 2 - 60) + 9,
                      sy * (d / 2 - 60) - 9, sy * (d / 2 - 60) + 9, 0, 300, 1.5)
    roof = MD().box(-w / 2 - 40, w / 2 + 40, -d / 2 - 40, d / 2 + 40, 300, 322, 2.0)
    fascia = MD()
    fascia.box(-w / 2 - 44, w / 2 + 44, -d / 2 - 44, -d / 2 - 36, 296, 330, 1.0)
    fascia.box(-w / 2 - 44, w / 2 + 44, d / 2 + 36, d / 2 + 44, 296, 330, 1.0)
    fascia.box(-w / 2 - 44, -w / 2 - 36, -d / 2 - 36, d / 2 + 36, 296, 330, 1.0)
    fascia.box(w / 2 + 36, w / 2 + 44, -d / 2 - 36, d / 2 + 36, 296, 330, 1.0)
    soffit = MD().box(-w / 2 + 60, w / 2 - 60, -d / 2 + 60, d / 2 - 60, 296, 300, 0.5)
    return [(f"pav_post{int(w)}x{int(d)}", posts, "black_metal"),
            (f"pav_roof{int(w)}x{int(d)}", roof, "fabric_white"),
            (f"pav_fascia{int(w)}x{int(d)}", fascia, "dark_stone"),
            (f"pav_soffit{int(w)}x{int(d)}", soffit, "glow")]


def m_float_drum():
    """A float drum under a floating deck: a capped steel drum, dark, 96 cm across, 100 tall."""
    return [("float_drum", MD().lathe(0.0, 0.0, [(-60.0, 48.0), (40.0, 48.0)], 20, top=True, bottom=True),
             "dark_stone")]


def m_float_pile():
    """A mooring pile: a dark round pile from deep water up past the deck."""
    return [("float_pile", MD().cyl(0.0, 0.0, -160.0, 60.0, 14.0, 16), "black_metal")]


def m_gangway(L):
    """A gangway plank L long, 150 wide: deck, side curbs and a slight crown, for the island link."""
    deck = MD().box(-L / 2, L / 2, -75, 75, 40, 45, 0.8)
    curb = MD()
    curb.box(-L / 2, L / 2, -79, -71, 45, 58, 0.5)
    curb.box(-L / 2, L / 2, 71, 79, 45, 58, 0.5)
    return [(f"gang_deck{int(L)}", deck, "stone"), (f"gang_curb{int(L)}", curb, "steel")]


def m_dockpost():
    """A short dock post with a warm lamp head, for gangway and deck corners over water."""
    post = MD().cyl(0.0, 0.0, 0, 118, 5.0, 12)
    head = MD().box(-11, 11, -11, 11, 118, 132, 0.8)
    lamp = MD().box(-8, 8, -8, 8, 104, 118, 0.4)
    return [("dock_post", post, "black_metal"), ("dock_head", head, "black_metal"), ("dock_lamp", lamp, "glow")]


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
        "float_drum": m_float_drum(), "float_pile": m_float_pile(), "dockpost": m_dockpost(),
        "railcap": m_railcap(),
    }
    for ln in (400.0, 600.0, 800.0):
        specs[f"bar{int(ln)}"] = m_bar_counter(ln)
        specs[f"backbar{int(ln)}"] = m_back_bar(ln)
    for (sx, sy) in ((900.0, 360.0), (700.0, 520.0)):
        specs[f"pergola{int(sx)}x{int(sy)}"] = m_pergola(sy, sx)
    for ln in (420.0, 600.0):
        specs[f"sign{int(ln)}"] = m_sign_panel(ln)
    for (w, d) in ((1300.0, 1100.0),):
        specs[f"pavilion{int(w)}x{int(d)}"] = m_pavilion(w, d)
    bottle_md = m_bottle()[0][1]
    specs["bottle"] = [("bottle", bottle_md, None)]
    for piece, parts in specs.items():
        PARTS[piece] = []
        for key, md, mk in parts:
            sm = mesh_of(key, md)
            PARTS[piece].append((key, sm, mk))
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))
    return PARTS


def deck_meshes(w, d):
    out = []
    for key, md, mk in m_deck(w, d):
        out.append((key, mesh_of(key, md), mk))
    return out


def railrun_meshes(L):
    out = []
    for key, md, mk in m_railrun(L):
        out.append((key, mesh_of(key, md), mk))
    return out


def gangway_meshes(L):
    out = []
    for key, md, mk in m_gangway(L):
        out.append((key, mesh_of(key, md), mk))
    return out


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
        b.mesh("bottle", sm, MAT[mk], wx, wy, z + shelf_z + 4, yaw, rng.uniform(0.9, 1.1), no_shadow=True)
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
        LIGHTS[0] += 1
        count("light")
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")


def spawn_text(label, text, x, y, z, yaw, size):
    """Lit name lettering just off a sign panel's face (yaw is the way the text faces, its outward normal)."""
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
    sm = mesh_asset("SM_Hlkx_Wire%d" % idx, wires)
    MESHES["SM_Hlkx_Wire%d" % idx] = sm
    b.mesh(key, sm, MAT["black_metal"], cx, cy, z, 0.0, 1.0, no_shadow=True)
    count("wire_run")


# ------------------------------------------------------------------ venue frame helpers
# Local venue frame: rect centred on (0, 0), w along local x, d along local y. The view (+x) faces the water.
# Venues sit axis-aligned (vyaw in 0/90/180/270) so clearance boxes stay exact. Deck top is z+5 on land
# (pavers 0..5 over the ground) and z+45 afloat (deck on float drums over the water).

def RV(lx, ly, vyaw):
    """A venue-local offset turned by the venue yaw, still relative (add the centre to place it)."""
    r = math.radians(vyaw)
    return math.cos(r) * lx - math.sin(r) * ly, math.sin(r) * lx + math.cos(r) * ly


def put(b, piece, cx, cy, z, vyaw, lx, ly, pyaw=0.0, s=1.0):
    """Place a piece at a venue-local spot: the offset and the piece yaw turn with the venue."""
    rx, ry = RV(lx, ly, vyaw)
    place(b, piece, cx + rx, cy + ry, z, pyaw + vyaw, s)


def planter_row(b, cx, cy, z, vyaw, lx0, ly0, lx1, ly1, n, rng):
    """Long planters from one venue-local spot to another (axis-aligned runs), shrubs on the soil."""
    dx, dy = lx1 - lx0, ly1 - ly0
    for i in range(n):
        t = (i + 0.5) / n
        x, y = lx0 + dx * t, ly0 + dy * t
        pyaw = 0.0 if abs(dy) < 1 else 90.0
        put(b, "planter_long", cx, cy, z, vyaw, x, y, pyaw)
        ln = math.hypot(dx, dy) / n
        for k in range(3):
            off = -ln / 2 + 40 + (ln - 80) * (k + 0.5) / 3
            wx, wy = local(cx + RV(x, y, vyaw)[0], cy + RV(x, y, vyaw)[1], pyaw + vyaw, off, 0)
            place_shrub(b, wx, wy, z + 54, rng.uniform(0.48, 0.60))


def rail_runs(b, cx, cy, z, vyaw, w, d, gap=None):
    """Glass rail round a w x d deck, inset 12 cm from the deck edge. gap ("E"/"W"/"N"/"S") leaves a 170 cm
    gate opening centred on that side (the entry, or the gangway side afloat); other sides run corner to corner
    with 12 cm corner clearance so no two posts coincide."""
    hw, hd = w / 2 - 12, d / 2 - 12
    # sides in venue-local coords: (centre, along-axis, length)
    sides = {"E": ((hw, 0.0), "y", d - 24), "W": ((-hw, 0.0), "y", d - 24),
             "N": ((0.0, hd), "x", w - 24), "S": ((0.0, -hd), "x", w - 24)}
    for side, ((sx, sy), axis, ln) in sides.items():
        runs = []
        if side == gap:
            half = 85.0
            if axis == "y":
                runs = [((sx, sy - half - (ln / 2 - half) / 2), ln / 2 - half),
                        ((sx, sy + half + (ln / 2 - half) / 2), ln / 2 - half)]
            else:
                runs = [((sx - half - (ln / 2 - half) / 2, sy), ln / 2 - half),
                        ((sx + half + (ln / 2 - half) / 2, sy), ln / 2 - half)]
        else:
            runs = [((sx, sy), ln)]
        for (rx, ry), rl in runs:
            if rl < 60.0:
                continue
            for key, sm, mk in railrun_meshes(rl):
                wx, wy = RV(rx, ry, vyaw)
                yaw = vyaw if axis == "y" else vyaw + 90.0
                b.mesh(key, sm, MAT[mk], cx + wx, cy + wy, z, yaw, 1.0,
                       no_shadow=(mk in NO_SHADOW_MATS))
            count("rail_run")
    for qx, qy in ((hw, hd), (-hw, hd), (hw, -hd), (-hw, -hd)):   # corner caps butt the runs edge to edge
        put(b, "railcap", cx, cy, z, vyaw, qx, qy, 0.0)
    count("rail")


def wire_runs(b, wires, bulbs, cx, cy, zbase, vyaw, runs, rng):
    """Festoon wire runs between venue-local points (lx, ly, lz); bulbs hang under each span. The sag curve is
    built in the venue frame, then every point is turned by the venue yaw (rotations preserve the curve)."""
    for p0, p1 in runs:
        steps = max(4, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 60.0))
        prev = None
        for i in range(0, steps + 1):
            t = i / float(steps)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                 p0[2] + (p1[2] - p0[2]) * t - 55 * 4 * t * (1 - t))
            pr = RV(p[0], p[1], vyaw) + (p[2],)
            if prev is not None:
                wires.bar(prev, pr, 1.1)
            if 0 < i < steps:
                bulbs.append((cx + pr[0], cy + pr[1], zbase + pr[2] - 13))
            prev = pr


def hang_bulbs(b, bulbs):
    sm = PARTS["bulb"][0][1]
    for (x, y, z) in bulbs:
        b.mesh("bulb", sm, MAT["glow"], x, y, z, 0.0, 1.0, no_shadow=True)
    count("bulb", len(bulbs))


# ------------------------------------------------------------------ venue layouts
NAMES = ["THE STILLWATER DECK", "MIRRORLAKE BAR", "THE LANTERN DOCK", "ONDINE LOUNGE", "NORTH SHORE CLUB",
         "THE QUIET RIPPLE", "PALLADIAN TERRACE", "THE BLUE REED", "KEEL & LANTERN", "HERON LIGHT BAR"]


def build_deckbar(b, cx, cy, zground, w, d, vyaw, idx, name):
    """A lake deck bar: bar with back-bar and lit bottles, pergola lounge, fire-pit cluster, dining tables with
    umbrellas, planters, string lights. The view (+x) faces the water; the gate (-x) opens to the promenade."""
    z = zground + 5
    rng = random.Random(SEED + idx * 131)
    for key, sm, mk in deck_meshes(w, d):
        b.mesh(key, sm, MAT[mk], cx, cy, zground, vyaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("deck")
    rail_runs(b, cx, cy, z, vyaw, w, d, gap="W")
    # bar along the south edge: back-bar against the rail, counter in front, stools facing it (-y)
    bar_y = -d / 2 + 235
    put(b, "backbar800", cx, cy, z, vyaw, -60, -d / 2 + 88, 90.0)
    put(b, "bar800", cx, cy, z, vyaw, -60, bar_y, 90.0)
    for i in range(6):
        put(b, "stool", cx, cy, z, vyaw, -60 - 330 + i * 132, bar_y + 105, -90.0)
    wx, wy = cx + RV(-60, bar_y - 147, vyaw)[0], cy + RV(-60, bar_y - 147, vyaw)[1]
    bottles_on_shelf(b, wx, wy, z, 90.0 + vyaw, 800.0, 62, rng)
    wx, wy = cx + RV(-60, bar_y - 147, vyaw)[0], cy + RV(-60, bar_y - 147, vyaw)[1]
    bottles_on_shelf(b, wx, wy, z, 90.0 + vyaw, 800.0, 112, rng)
    wx, wy = cx + RV(-60, bar_y - 147, vyaw)[0], cy + RV(-60, bar_y - 147, vyaw)[1]
    bottles_on_shelf(b, wx, wy, z, 90.0 + vyaw, 800.0, 162, rng)
    # pergola over the bar, sign on its front beam facing into the venue (+y)
    put(b, "pergola900x360", cx, cy, z, vyaw, -60, -d / 2 + 205, 0.0)
    sign_y = -d / 2 + 397
    put(b, "sign420", cx, cy, z + 248, vyaw, -60, sign_y, 90.0)
    tx, ty = RV(-60, sign_y + 6, vyaw)
    spawn_text(f"sign{idx}", name, cx + tx, cy + ty, z + 264, 90.0 + vyaw, 52.0)
    lx, ly = RV(-60, bar_y + 40, vyaw)
    point_light(f"bar{idx}", cx + lx, cy + ly, z + 245, 90.0, 850.0, 2700.0)
    # fire-pit lounge at the centre-north, sofa facing the fire
    fx, fy = -80, d * 0.10
    put(b, "fire_pit", cx, cy, z, vyaw, fx, fy, 0.0)
    put(b, "sofa", cx, cy, z, vyaw, fx + 240, fy, 180.0)
    put(b, "lounge_chair", cx, cy, z, vyaw, fx - 235, fy - 110, 45.0)
    put(b, "lounge_chair", cx, cy, z, vyaw, fx - 235, fy + 110, -45.0)
    put(b, "side_table", cx, cy, z, vyaw, fx + 240, fy + 170, 0.0)
    put(b, "side_table", cx, cy, z, vyaw, fx - 120, fy + 205, 0.0)
    lx, ly = RV(fx, fy, vyaw)
    point_light(f"fire{idx}", cx + lx, cy + ly, z + 110, 65.0, 700.0, 2200.0)
    # dining tables on the east side, chairs facing the tables
    for (tx_, ty_) in ((w / 2 - 330, -d * 0.16), (w / 2 - 330, d * 0.30)):
        put(b, "dining_table", cx, cy, z, vyaw, tx_, ty_, 0.0)
        for a in (40.0, 140.0, 220.0, 320.0):
            chx, chy = local(tx_, ty_, 0.0, 108 * math.cos(math.radians(a)), 108 * math.sin(math.radians(a)))
            put(b, "dining_chair", cx, cy, z, vyaw, chx, chy, a + 180.0)
        put(b, "umbrella", cx, cy, z, vyaw, tx_ - 150, ty_ + 150, 0.0)
    # planters along the north and west rails
    planter_row(b, cx, cy, z, vyaw, -w / 2 + 330, d / 2 - 105, w / 2 - 330, d / 2 - 105, 2, rng)
    planter_row(b, cx, cy, z, vyaw, -w / 2 + 105, -d * 0.05, -w / 2 + 105, d / 2 - 330, 2, rng)
    # string lights: pergola front corners to festoon poles at the north corners, then pole to pole
    for (px_, py_) in ((-w / 2 + 210, d / 2 - 210), (w / 2 - 210, d / 2 - 210)):
        put(b, "festoon_pole", cx, cy, z, vyaw, px_, py_, 0.0)
    wires, bulbs = MD(), []
    p_a = (-60 - 450, -d / 2 + 385, 5 + 292)
    p_b = (-60 + 450, -d / 2 + 385, 5 + 292)
    p_nw = (-w / 2 + 210, d / 2 - 210, 5 + 312)
    p_ne = (w / 2 - 210, d / 2 - 210, 5 + 312)
    wire_runs(b, wires, bulbs, cx, cy, zground, vyaw, ((p_a, p_nw), (p_b, p_ne), (p_nw, p_ne)), rng)
    flush_wire(b, wires, cx, cy, zground, idx)
    hang_bulbs(b, bulbs)
    lx, ly = RV(fx, fy + 260, vyaw)
    point_light(f"lounge{idx}", cx + lx, cy + ly, z + 200, 40.0, 800.0, 2700.0)


def build_terrace(b, cx, cy, zground, w, d, vyaw, idx, name):
    """A bigger view terrace (boathouse club terrace, floating lounge fit-out): bench on the view rail, fire-pit
    cluster, pergola lounge, drinks counter with sign, palms, string lights."""
    z = zground + 5
    rng = random.Random(SEED + idx * 149)
    for key, sm, mk in deck_meshes(w, d):
        b.mesh(key, sm, MAT[mk], cx, cy, zground, vyaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("deck")
    rail_runs(b, cx, cy, z, vyaw, w, d, gap="W")
    # bench along the east rail, facing the view (+x)
    put(b, "bench", cx, cy, z, vyaw, w / 2 - 175, 0, 0.0)
    # fire-pit cluster centre-west, sofa facing east across the fire toward the view
    fx, fy = -w * 0.05, -d * 0.05
    put(b, "fire_pit", cx, cy, z, vyaw, fx, fy, 0.0)
    put(b, "sofa", cx, cy, z, vyaw, fx - 250, fy, 0.0)
    put(b, "lounge_chair", cx, cy, z, vyaw, fx + 150, fy - 190, 135.0)
    put(b, "lounge_chair", cx, cy, z, vyaw, fx + 150, fy + 190, -135.0)
    put(b, "coffee_table", cx, cy, z, vyaw, fx - 140, fy, 0.0)
    lx, ly = RV(fx, fy, vyaw)
    point_light(f"fire{idx}", cx + lx, cy + ly, z + 110, 65.0, 700.0, 2200.0)
    # pergola shade over the north-west corner lounge
    put(b, "pergola700x520", cx, cy, z, vyaw, -w / 2 + 470, d / 2 - 380, 0.0)
    put(b, "lounge_chair", cx, cy, z, vyaw, -w / 2 + 380, d / 2 - 460, 90.0)
    put(b, "lounge_chair", cx, cy, z, vyaw, -w / 2 + 560, d / 2 - 460, 90.0)
    put(b, "side_table", cx, cy, z, vyaw, -w / 2 + 470, d / 2 - 300, 0.0)
    # short drinks counter at the south-west, stools facing it, sign above on two festoon posts
    put(b, "backbar400", cx, cy, z, vyaw, -w / 2 + 70, -d * 0.20, 0.0)
    put(b, "bar400", cx, cy, z, vyaw, -w / 2 + 215, -d * 0.20, 0.0)
    for i in range(3):
        put(b, "stool", cx, cy, z, vyaw, -w / 2 + 340, -d * 0.20 - 130 + i * 130, 180.0)
    wx, wy = RV(-w / 2 + 70, -d * 0.20, vyaw)
    for sz_ in (62, 112, 162):
        bottles_on_shelf(b, cx + wx, cy + wy, z, 0.0 + vyaw, 400.0, sz_, rng)
    for oy in (-170, 170):
        put(b, "festoon_pole", cx, cy, z, vyaw, -w / 2 + 140, -d * 0.20 + oy, 0.0)
    put(b, "sign420", cx, cy, z + 252, vyaw, -w / 2 + 140, -d * 0.20, 0.0)
    tx, ty = RV(-w / 2 + 146, -d * 0.20, vyaw)
    spawn_text(f"sign{idx}", name, cx + tx, cy + ty, z + 268, 0.0 + vyaw, 48.0)
    lx, ly = RV(-w / 2 + 300, -d * 0.20, vyaw)
    point_light(f"bar{idx}", cx + lx, cy + ly, z + 210, 70.0, 750.0, 2700.0)
    # palms in planter boxes at the north-east and south-east corners, clear of the bench
    for py_ in (d / 2 - 260, -d / 2 + 260):
        put(b, "planter_box", cx, cy, z, vyaw, w / 2 - 330, py_, 0.0)
        sx, sy = RV(w / 2 - 330, py_, vyaw)
        place_palm(b, cx + sx, cy + sy, z + 52, 0.55)
    planter_row(b, cx, cy, z, vyaw, -w / 2 + 330, d / 2 - 105, w / 2 - 330, d / 2 - 105, 2, rng)
    planter_row(b, cx, cy, z, vyaw, -w / 2 + 330, -d / 2 + 105, w / 2 - 330, -d / 2 + 105, 2, rng)
    # string lights: festoon poles at three corners plus the bar posts, runs between
    pole_pts = [(-w / 2 + 210, d / 2 - 210, 5 + 312), (w / 2 - 210, d / 2 - 210, 5 + 312),
                (-w / 2 + 140, -d * 0.20 - 170, 5 + 312), (-w / 2 + 210, -d / 2 + 210, 5 + 312)]
    for (px_, py_, _pz) in (pole_pts[0], pole_pts[1], pole_pts[3]):
        put(b, "festoon_pole", cx, cy, z, vyaw, px_, py_, 0.0)
    wires, bulbs = MD(), []
    wire_runs(b, wires, bulbs, cx, cy, zground, vyaw,
              ((pole_pts[0], pole_pts[1]), (pole_pts[1], pole_pts[3]), (pole_pts[3], pole_pts[2])), rng)
    flush_wire(b, wires, cx, cy, zground, idx)
    hang_bulbs(b, bulbs)
    lx, ly = RV(fx, fy, vyaw)
    point_light(f"lounge{idx}", cx + lx, cy + ly, z + 190, 40.0, 800.0, 2700.0)


def build_float(b, cx, cy, zwater, w, d, vyaw, idx, name, gang_L):
    """A floating lounge: the terrace fit-out on a deck carried by float drums and mooring piles, joined to the
    lake island by a gangway on the -x side (the rail leaves a gate gap there)."""
    z = zwater + 45
    rng = random.Random(SEED + idx * 167)
    for key, sm, mk in deck_meshes(w, d):
        b.mesh(key, sm, MAT[mk], cx, cy, zwater + 40, vyaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("deck")
    # floats and piles under the deck (venue frame origin at the water level)
    for gx in (-w / 4, 0.0, w / 4):
        for gy in (-d / 4, d / 4):
            put(b, "float_drum", cx, cy, zwater, vyaw, gx, gy, 0.0)
    for qx, qy in ((-w / 2 + 100, -d / 2 + 100), (w / 2 - 100, -d / 2 + 100),
                   (-w / 2 + 100, d / 2 - 100), (w / 2 - 100, d / 2 - 100)):
        # pile tops sit 10 cm under the deck (deck base +40): no stub pokes through the pavers
        put(b, "float_pile", cx, cy, zwater - 25.0, vyaw, qx, qy, 0.0)
    # gangway to the island: plank butts the deck edge exactly (no overlap, so no coplanar flicker
    # with the pavers), piles and lamp posts along it
    for key, sm, mk in gangway_meshes(gang_L):
        gx, gy = RV(-w / 2 - gang_L / 2, 0.0, vyaw)
        b.mesh(key, sm, MAT[mk], cx + gx, cy + gy, zwater, vyaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("gangway")
    for t in (0.35, 0.75):
        gx, gy = RV(-w / 2 + 100 - gang_L * t, 0.0, vyaw)
        put(b, "float_pile", cx + gx, cy + gy, zwater - 20, vyaw, 0.0, 0.0, 0.0)
    for t in (0.15, 0.9):
        gx, gy = RV(-w / 2 + 100 - gang_L * t, 85.0, vyaw)
        put(b, "dockpost", cx + gx, cy + gy, zwater - 10, vyaw, 0.0, 0.0, 0.0)
    rail_runs(b, cx, cy, z, vyaw, w, d, gap="W")
    # fit-out: the terrace layout, turned so the bench faces the open water (+x, away from the island)
    put(b, "bench", cx, cy, z, vyaw, w / 2 - 175, 0, 0.0)
    fx, fy = -w * 0.05, -d * 0.05
    put(b, "fire_pit", cx, cy, z, vyaw, fx, fy, 0.0)
    put(b, "sofa", cx, cy, z, vyaw, fx - 250, fy, 0.0)
    put(b, "lounge_chair", cx, cy, z, vyaw, fx + 150, fy - 190, 135.0)
    put(b, "lounge_chair", cx, cy, z, vyaw, fx + 150, fy + 190, -135.0)
    put(b, "coffee_table", cx, cy, z, vyaw, fx - 140, fy, 0.0)
    lx, ly = RV(fx, fy, vyaw)
    point_light(f"fire{idx}", cx + lx, cy + ly, z + 110, 65.0, 700.0, 2200.0)
    put(b, "cabana", cx, cy, z, vyaw, -w / 2 + 330, d / 2 - 330, 0.0)
    put(b, "lounger", cx, cy, z, vyaw, -w / 2 + 330, -d / 2 + 300, 90.0)
    put(b, "side_table", cx, cy, z, vyaw, -w / 2 + 330, -d / 2 + 480, 0.0)
    put(b, "backbar600", cx, cy, z, vyaw, w / 2 - 82, -d * 0.22, 180.0)
    put(b, "bar600", cx, cy, z, vyaw, w / 2 - 240, -d * 0.22, 180.0)
    for i in range(4):
        put(b, "stool", cx, cy, z, vyaw, w / 2 - 355, -d * 0.22 - 195 + i * 130, 0.0)
    wx, wy = RV(w / 2 - 82, -d * 0.22, vyaw)
    for sz_ in (62, 112, 162):
        bottles_on_shelf(b, cx + wx, cy + wy, z, 180.0 + vyaw, 600.0, sz_, rng)
    for oy in (-260, 260):
        put(b, "festoon_pole", cx, cy, z, vyaw, w / 2 - 160, -d * 0.22 + oy, 0.0)
    put(b, "sign600", cx, cy, z + 252, vyaw, w / 2 - 160, -d * 0.22, 0.0)
    tx, ty = RV(w / 2 - 166, -d * 0.22, vyaw)
    spawn_text(f"sign{idx}", name, cx + tx, cy + ty, z + 268, 180.0 + vyaw, 48.0)
    lx, ly = RV(w / 2 - 320, -d * 0.22, vyaw)
    point_light(f"poolbar{idx}", cx + lx, cy + ly, z + 220, 70.0, 800.0, 2800.0)
    for py_ in (d / 2 - 260, -d / 2 + 260):
        put(b, "planter_box", cx, cy, z, vyaw, -w / 2 + 330, py_, 0.0)
        sx, sy = RV(-w / 2 + 330, py_, vyaw)
        place_palm(b, cx + sx, cy + sy, z + 52, 0.55)
    wires, bulbs = MD(), []
    pole_pts = [(-w / 2 + 300, d / 2 - 300, 5 + 312), (w / 2 - 300, d / 2 - 300, 5 + 312),
                (-w / 2 + 300, -d / 2 + 300, 5 + 312), (w / 2 - 300, -d / 2 + 300, 5 + 312)]
    for (px_, py_, _pz) in pole_pts:
        put(b, "festoon_pole", cx, cy, z, vyaw, px_, py_, 0.0)
    wire_runs(b, wires, bulbs, cx, cy, zwater + 40, vyaw,
              ((pole_pts[0], pole_pts[1]), (pole_pts[2], pole_pts[3]), (pole_pts[0], pole_pts[2])), rng)
    flush_wire(b, wires, cx, cy, zwater + 40, idx)
    hang_bulbs(b, bulbs)


def build_pavilion(b, cx, cy, zground, w, d, vyaw, idx, name):
    """An open lounge pavilion in the park: post-and-roof shelter, lounge set, dining tables, sign on the
    fascia, warm soffit light, planters and palms round it."""
    z = zground + 5
    rng = random.Random(SEED + idx * 173)
    for key, sm, mk in deck_meshes(w, d):
        b.mesh(key, sm, MAT[mk], cx, cy, zground, vyaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("deck")
    put(b, f"pavilion{int(w)}x{int(d)}", cx, cy, z, vyaw, 0.0, 0.0, 0.0)
    put(b, "sofa", cx, cy, z, vyaw, -220, 0, 0.0)
    put(b, "lounge_chair", cx, cy, z, vyaw, 60, -190, 135.0)
    put(b, "lounge_chair", cx, cy, z, vyaw, 60, 190, -135.0)
    put(b, "coffee_table", cx, cy, z, vyaw, -110, 0, 0.0)
    put(b, "dining_table", cx, cy, z, vyaw, 330, -180, 0.0)
    for a in (40.0, 140.0, 220.0, 320.0):
        chx, chy = local(330, -180, 0.0, 108 * math.cos(math.radians(a)), 108 * math.sin(math.radians(a)))
        put(b, "dining_chair", cx, cy, z, vyaw, chx, chy, a + 180.0)
    put(b, "dining_table", cx, cy, z, vyaw, 330, 220, 0.0)
    for a in (40.0, 140.0, 220.0, 320.0):
        chx, chy = local(330, 220, 0.0, 108 * math.cos(math.radians(a)), 108 * math.sin(math.radians(a)))
        put(b, "dining_chair", cx, cy, z, vyaw, chx, chy, a + 180.0)
    tx, ty = RV(w / 2 + 50, 0.0, vyaw)
    spawn_text(f"sign{idx}", name, cx + tx, cy + ty, z + 313, 0.0 + vyaw, 44.0)
    lx, ly = RV(0, 0, vyaw)
    point_light(f"pav{idx}", cx + lx, cy + ly, z + 280, 60.0, 900.0, 2700.0)
    for (px_, py_) in ((-w / 2 + 170, -d / 2 + 170), (w / 2 - 170, d / 2 - 170)):
        put(b, "planter_box", cx, cy, z, vyaw, px_, py_, 0.0)
        sx, sy = RV(px_, py_, vyaw)
        place_palm(b, cx + sx, cy + sy, z + 52, 0.5)
    planter_row(b, cx, cy, z, vyaw, -w / 2 + 120, d / 2 - 100, w / 2 - 120, d / 2 - 100, 2, rng)


# ------------------------------------------------------------------ the district (r3_lakeside's own logic, read-only)
HALF = 9000.0 / 2.0                  # the block line
PAVE_LINE = HALF - 3.0               # pavement edge, just inside job 190's sidewalk
INNER_HALF = (9000.0 - 2.0 * OP.EDGE_KEEP) / 2.0   # the buildable square half side
LAKE_RX = 2720.0                     # build_lake's fixed lake radius (r3_lakeside.py)


def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def neighbours(block):
    c, r = block.split("-")
    cols = OP.DISTRICTS_RING3[THEME]["cols"]
    rows = OP.DISTRICTS_RING3[THEME]["rows"]
    out = []
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        i, j = cols.index(c) + di, rows.index(r) + dj
        if 0 <= i < len(cols) and 0 <= j < len(rows):
            out.append(f"{cols[i]}-{rows[j]}")
    return out


def toward_yaw(block, other):
    cx, cy = block_inner(block)
    tx, ty = block_inner(other)
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def front_yaw(block):
    """The side of the block facing the district centre: its outward yaw (0 east, 90 north, 180 west, -90 south)."""
    cx, cy = block_inner(block)
    tx, ty = DP.DISTRICTS[THEME]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def shore_yaw(block, uses):
    lakes = [n for n in neighbours(block) if uses.get(n) == "lake"]
    if lakes:
        return toward_yaw(block, min(lakes, key=OP.seed))
    return front_yaw(block)


def shore_fix(uses):
    """Pull the lakes together (at least two share a street) and the restaurant and boathouse next to a lake."""
    lakes = [b for b in sorted(uses, key=OP.seed) if uses[b] == "lake"]
    if len(lakes) >= 2 and not any(uses[n] == "lake" for n in neighbours(lakes[0])):
        for n in neighbours(lakes[0]):
            other = next((l for l in lakes[1:] if l != n), None)
            if other is not None:
                uses[n], uses[other] = uses[other], uses[n]
                break
    for kind in ("lakeside_restaurant", "boathouse_club"):
        mine = [b for b in sorted(uses, key=OP.seed) if uses[b] == kind]
        if not mine or any(uses[n] == "lake" for n in neighbours(mine[0])):
            continue
        for lk in [b for b in sorted(uses, key=OP.seed) if uses[b] == "lake"]:
            spot = next((n for n in neighbours(lk) if uses[n] not in ("lake", kind)), None)
            if spot is not None:
                uses[spot], uses[mine[0]] = uses[mine[0]], uses[spot]
                break


def assign_uses(blocks):
    """Whole blocks per use from THEMES (each use with a share above zero gets one at least; the rest by largest
    remainder), placed by a fixed seed so a re-run gives the same district, then pulled together along the shore."""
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
    shore_fix(out)
    return out, counts


# ------------------------------------------------------------------ finding spots
_IGN = []


def hidden_actors():
    """Actors the probes look through: every actor whose meshes are all hidden. Our own are destroyed first."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def probe(clear, x, y):
    """(top z, label of the actor hit) under (x, y): the same downward complex trace as Clearance.ground(),
    past World Partition HLOD stand-ins and hidden actors; this job's own pieces are all destroyed at the start."""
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


def snap4(yaw):
    """The nearest of 0/90/180/270 to yaw (venues stay axis-aligned so clearance boxes stay exact)."""
    return (round(((yaw % 360.0) / 90.0)) % 4) * 90.0


def yaw_to(frmx, frmy, tox, toy):
    return math.degrees(math.atan2(toy - frmy, tox - frmx))


def extents(w, d, vyaw):
    """(half-x, half-y) of a w x d venue turned by an axis-aligned yaw."""
    if vyaw in (90.0, 270.0):
        return d / 2, w / 2
    return w / 2, d / 2


def try_land(clear, cx, cy, z, w, d, vyaw, what):
    """Validate a land venue box and claim it. Returns True when the spot was claimed for building."""
    hx, hy = extents(w, d, vyaw)
    if not clear.is_clear(cx - hx, cx + hx, cy - hy, cy + hy, z - 60.0, z + 500.0, margin=MARGIN, what=what):
        return False
    clear.claim(cx - hx, cx + hx, cy - hy, cy + hy, z - 60.0, z + 500.0)
    return True


def find_land_spot(clear, bx, by, rm, w, d, tx, ty, what):
    """A clear promenade-band spot on a ring of radius rm round (bx, by), venue +x facing (tx, ty)."""
    for k in range(18):
        a = math.radians(k * 20.0 + 10.0)
        cx, cy = bx + rm * math.cos(a), by + rm * math.sin(a)
        z = clear.ground(cx, cy)
        if z is None:
            continue
        vyaw = snap4(yaw_to(cx, cy, tx, ty))
        hx, hy = extents(w, d, vyaw)
        if max(hx, hy) > rm - 200.0:
            continue
        if try_land(clear, cx, cy, z, w, d, vyaw, f"{what} (ring {k})"):
            return cx, cy, z, vyaw
    return None


def find_float_spot(clear, bx, by, w, d, what):
    """A floating spot on the lake: the probe must hit lakx_ water, the venue box (plus gangway) clear."""
    for k in range(18):
        a = math.radians(k * 20.0)
        cx, cy = bx + 1700.0 * math.cos(a), by + 1700.0 * math.sin(a)
        z, who = probe(clear, cx, cy)
        if z is None or "water" not in who.lower():
            continue
        vyaw = snap4(yaw_to(cx, cy, bx, by) + 180.0)   # +x faces away from the island, gangway (-x) to it
        hx, hy = extents(w, d, vyaw)
        gang = (1700.0 - hx) - 600.0 + 200.0           # deck edge to the island rim (r 600) plus 200 overlap
        if gang < 250.0:
            continue
        # the gangway leaves the -x side only: extend the checked box past it on that side alone
        x0, x1, y0, y1 = cx - hx, cx + hx, cy - hy, cy + hy
        if vyaw == 0.0:
            x0 -= gang
        elif vyaw == 180.0:
            x1 += gang
        elif vyaw == 90.0:
            y0 -= gang
        else:
            y1 += gang
        if not clear.is_clear(x0, x1, y0, y1, z - 200.0, z + 500.0, margin=MARGIN, what=f"{what} (ring {k})"):
            continue
        clear.claim(x0, x1, y0, y1, z - 200.0, z + 500.0)
        return cx, cy, z, vyaw, gang
    return None


# ------------------------------------------------------------------ run
def run():
    build_materials()               # before anything is destroyed: creating the kit never touches the level
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    blocks = DP.theme_blocks(THEME)
    uses, counts = assign_uses(blocks)
    log("theme counts: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    log("uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in sorted(blocks, key=OP.seed)))
    build_pieces()

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"probes look through {len(_IGN)} hidden actors (and HLOD stand-ins)")

    # venue slots per block use (at most MAX_VENUES total, in block seed order)
    slots = []
    for block in sorted(blocks, key=OP.seed):
        use = uses[block]
        if use == "lake":
            slots += [("float", block), ("deckbar", block)]
        elif use == "lakeside_restaurant":
            slots += [("deckbar", block)]
        elif use == "boathouse_club":
            slots += [("clubterrace", block), ("deckbar", block)]
        elif use == "lake_lofts":
            slots += [("deckbar", block)]
        elif use == "park":
            slots += [("pavilion", block)]
    slots = slots[:MAX_VENUES]

    # Venue footprints keep the narrow side radial: the promenade bands are only ~1350-1670 cm wide
    # (block line 4500 to band inner 3144/2824), so w (the radial depth once +x faces the target) stays small.
    SIZES = {"deckbar": [(1250.0, 1600.0), (1100.0, 1400.0)],
             "clubterrace": [(1250.0, 2000.0), (1150.0, 1800.0)],
             "float": [(1900.0, 1400.0)],
             "pavilion": [(1300.0, 1100.0)]}
    BUILDERS = {"deckbar": build_deckbar, "clubterrace": build_terrace, "pavilion": build_pavilion}

    b = Batch()
    venues = 0
    for kind, block in slots:
        if venues >= MAX_VENUES:
            break
        bx, by = block_inner(block)
        yaw_bh = shore_yaw(block, uses)
        if uses[block] == "lake":
            tx, ty = bx, by                                    # face the lake itself from its own band
        elif uses[block] == "boathouse_club" and kind == "clubterrace":
            tx, ty = bx + math.cos(math.radians(yaw_bh)) * 1000.0, \
                by + math.sin(math.radians(yaw_bh)) * 1000.0  # face the harbour
        elif uses[block] == "boathouse_club":
            bx0, by0 = block_inner(block)                   # face the dock instead of the boat hall
            tx, ty = local(bx0, by0, yaw_bh, 1600.0, 2270.0)
        else:
            lakes = [n for n in neighbours(block) if uses.get(n) == "lake"]
            if lakes:
                tx, ty = block_inner(min(lakes, key=OP.seed))  # face the neighbouring lake
            else:
                tx, ty = bx + math.cos(math.radians(yaw_bh)) * 1000.0, \
                    by + math.sin(math.radians(yaw_bh)) * 1000.0
        name = NAMES[venues % len(NAMES)]
        done = False
        try:
            if kind == "float":
                for (w, d) in SIZES[kind]:
                    spot = find_float_spot(clear, bx, by, w, d, f"floating lounge {block}")
                    if spot:
                        cx, cy, z, vyaw, gang = spot
                        venues += 1
                        build_float(b, cx, cy, z, w, d, vyaw, venues, name, gang)
                        count("venue_float")
                        log(f"venue {venues}: '{name}' (floating lounge, {w / 100:.0f} x {d / 100:.0f} m) "
                            f"on the lake on {block} at ({cx:.0f},{cy:.0f},{z:.0f}), gangway {gang:.0f} cm")
                        done = True
                        break
                if not done:
                    log(f"skip floating lounge on {block}: no clear water spot off the island")
            elif kind == "pavilion":
                for (w, d) in SIZES[kind]:
                    spot = None
                    for rm in (2500.0, 3200.0, 1500.0):
                        spot = find_land_spot(clear, bx, by, rm, w, d, bx, by, f"park pavilion {block}")
                        if spot:
                            break
                    if spot:
                        cx, cy, z, vyaw = spot
                        venues += 1
                        build_pavilion(b, cx, cy, z, w, d, vyaw, venues, name)
                        count("venue_pavilion")
                        log(f"venue {venues}: '{name}' (park pavilion, {w / 100:.0f} x {d / 100:.0f} m) "
                            f"in the park on {block} at ({cx:.0f},{cy:.0f},{z:.0f})")
                        done = True
                        break
                if not done:
                    log(f"skip park pavilion on {block}: no clear spot in the park")
            else:
                rm = 3700.0 if uses[block] == "lake" else 3850.0   # band middle, clear of the lake rim / building
                for (w, d) in SIZES[kind]:
                    spot = find_land_spot(clear, bx, by, rm, w, d, tx, ty, f"{kind} {block}")
                    if spot:
                        cx, cy, z, vyaw = spot
                        venues += 1
                        BUILDERS[kind](b, cx, cy, z, w, d, vyaw, venues, name)
                        count(f"venue_{kind}")
                        log(f"venue {venues}: '{name}' ({kind}, {w / 100:.0f} x {d / 100:.0f} m) on {block} "
                            f"at ({cx:.0f},{cy:.0f},{z:.0f}) facing ({tx:.0f},{ty:.0f})")
                        done = True
                        break
                if not done:
                    log(f"skip {kind} on {block}: no clear promenade spot")
        except Exception as e:  # noqa: BLE001
            log(f"FAILED {kind} on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")

    b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"venues built: {venues} (target 6 to 10; deck bars, floating lounges and club terraces on the water)")


try:
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
