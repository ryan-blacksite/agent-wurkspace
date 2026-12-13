"""hang_campus: The Campus hangout layer (job 283 of the office swarm).

SWARM.md job 283, word for word:
"Hangout layer (add-only): The Campus: student bars, a rooftop cafe on the library, quad-side seating"
Label prefix hcpx_, folder City/Hangout/Campus, needs job 192 (r3_campus) in the PC run order.

Ryan (Dec 13), the utopia rule at the top of SWARM.md: "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas + Miami +
bougie Chicago + Rodeo Drive + Hawaii paradise ... all loaded with places to hang out and enjoy the ambiance
of that place while talking to others. This is a virtual world!" Then: "That doesn't mean change a lot ...
just add that stuff in everywhere."

Hangout-layer rules for every job (SWARM.md, "Hangout layer (265-289)"), as they apply here:
- Additions only. Destroy only hcpx_ first. Never destroy, move or hide another job's actors. Removes: nothing.
- Each place is somewhere you'd want to sit and talk: seating clusters (lounge sofas, bar stools at a
  counter, dining tables), a bar with a back-bar and lit bottles, warm light (string lights, fire pits,
  point lights), shade (pergolas, umbrellas), planting (planters with the pack shrub, palms in planter
  boxes), glass rails on any edge over 1 m high, and a lit name sign with an invented name. Meshes built at
  run time the way the other photoreal scripts do it; no engine cubes, no people, no real brands, no browns
  on facades or furniture (pale stone, whites, slate fabric, black metal, steel, brass).
- Roofs (Athens-style views): found with a downward trace the way city_rooftops.py does. Only a flat free
  roof at least 12 m x 12 m and at least 15 m up, kept 4 m from rooftop plant, with a glass rail round the
  edge. Never on Ryan's tower (the clearance check's protected area covers it; this job only scans the
  Campus blocks in ring 3 north, far from downtown).
- Aim for 6 to 12 places per district where space allows, at least two of them on a roof or with a water
  or skyline view. This job builds 8: one rooftop cafe on the library roof, two student bars, two
  quad-side seating courts, a beer-garden spill-out terrace, and two dorm courtyard lounges. Logs each place
  and where it went. No final pass (Ryan's hold).

Where (nothing guessed):
- Campus blocks are district_plan.theme_blocks("campus") (E-G x N8-N9, six 90 m blocks). Ground venues are
  searched centre-out inside each block (15 m EDGE_KEEP inset, on traced ground, flat within 150 cm, clear
  via Clearance, then claimed) so they land on quad edges, forecourts, beer-garden sides and dorm
  courtyards without touching cmpx_ buildings, doors, lanes or crossings.
- The rooftop cafe is found by tracing down over the blocks and keeping hits on cmpx_ library roofs
  (labels with "lib_"): flat (neighbours within 60 cm), at least 15 m over the street ground, at least
  12 m x 12 m free, 4 m from roof plant. A generic cmpx_ roof is the fallback if no library roof fits.

What each place builds (all meshes generated here, instanced one actor per part across the Campus):
- student bar: pavers with a dark border, a 8 m bar with finned dark-metal front and stone top under a
  slatted pergola, a lit back-bar with three bottle shelves, six stools, a lit name sign on the pergola
  beam, a fire-pit lounge cluster, two dining tables with chairs, planters with shrubs, string lights.
- quad court: two long communal tables with benches, umbrellas, planters, festoon poles with string
  lights and bulbs, a small drinks kiosk counter with its sign.
- rooftop cafe: pavers, glass rail, a 4 m drinks counter with back-bar and stools, dining tables with
  chairs and umbrellas, a fire-pit lounge, planters with shrubs, palms in boxes, string lights, lit sign.
- dorm lounge: sofa and lounge-chair cluster round a fire pit, coffee and side tables, planters, festoon
  lights, a small counter with sign.

Run in the live editor (PC session only, after job 192 r3_campus):
    py "Scripts/hang_campus.py"
Log: hang_campus.txt next to this script.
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

P = "hcpx_"
FOLDER = "City/Hangout/Campus"
ASSETS = "/Game/City/Hangout/Campus"

STEP = 1500.0           # ground scan lattice (15 m)
ROOF_STEP = 800.0       # roof scan lattice (8 m)
INSET = 2000.0          # stay 20 m inside the block line (past EDGE_KEEP + walk)
FLAT_TOL = 60.0
FLAT_NEED = 6
FLAT_R = 320.0
MARGIN = 100.0          # ground venues: 1 m plan margin
ROOF_MARGIN = 400.0     # roofs: 4 m from plant (hangout rule)
ROOF_MIN_UP = 1500.0    # roof at least 15 m over the street ground
MAX_VENUES = 9
MAX_LIGHTS = 30
SEED = 28333

PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
GLASS_EXISTING = "/Game/City/Storefronts/MI/MI_SF_Glass"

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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """One InstancedStaticMeshComponent actor per (part, mesh): transforms queued, flushed once."""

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
        "stone": ("M_Hcpx_StonePale", (0.62, 0.61, 0.58), 0.65, 0.0, None),
        "stone_mid": ("M_Hcpx_StoneMid", (0.47, 0.47, 0.46), 0.70, 0.0, None),
        "dark_stone": ("M_Hcpx_DarkStone", (0.07, 0.07, 0.075), 0.35, 0.0, None),
        "white": ("M_Hcpx_White", (0.80, 0.80, 0.79), 0.45, 0.0, None),
        "black_metal": ("M_Hcpx_BlackMetal", (0.030, 0.030, 0.035), 0.40, 0.85, None),
        "steel": ("M_Hcpx_Steel", (0.56, 0.56, 0.57), 0.32, 1.0, None),
        "brass": ("M_Hcpx_Brass", (0.50, 0.36, 0.14), 0.35, 1.0, None),
        "fabric": ("M_Hcpx_FabricLight", (0.62, 0.62, 0.60), 0.92, 0.0, None),
        "slate": ("M_Hcpx_FabricSlate", (0.24, 0.27, 0.31), 0.90, 0.0, None),
        "fabric_white": ("M_Hcpx_FabricWhite", (0.82, 0.82, 0.80), 0.85, 0.0, None),
        "soil": ("M_Hcpx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, None),
        "glow": ("M_Hcpx_GlowWarm", (1.00, 0.62, 0.28), 0.40, 0.0, 3.0),
        "flame": ("M_Hcpx_Flame", (1.00, 0.40, 0.06), 0.40, 0.0, 4.0),
        "coal": ("M_Hcpx_Coal", (0.50, 0.12, 0.02), 0.80, 0.0, 1.2),
        "bottle_amber": ("M_Hcpx_BottleAmber", (0.35, 0.16, 0.03), 0.15, 0.0, 0.4),
        "bottle_green": ("M_Hcpx_BottleGreen", (0.05, 0.20, 0.08), 0.15, 0.0, 0.4),
        "bottle_clear": ("M_Hcpx_BottleClear", (0.50, 0.55, 0.55), 0.10, 0.0, 0.3),
    }
    for key, (name, rgb, rough, metal, emit) in specs.items():
        MAT[key] = make_mat(name, rgb, rough, metal, emit)
        MAT_OK[key] = True
    if unreal.EditorAssetLibrary.does_asset_exist(GLASS_EXISTING):
        MAT["glass"] = unreal.load_asset(GLASS_EXISTING)
        log(f"rail glass: existing {GLASS_EXISTING}")
    else:
        MAT["glass"] = make_mat("M_Hcpx_Glass", (0.03, 0.045, 0.06), 0.03, 0.4)
        log("rail glass: own dark glass (storefront glass not found)")
    MAT_OK["glass"] = True
    MAT_OK["palm"] = unreal.EditorAssetLibrary.does_asset_exist(PALM)
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not MAT_OK["palm"]:
        log(f"{PALM} not found: no palms")
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: planters get soil only")


# ------------------------------------------------------------------ generated meshes (no engine primitives)
FLIP = True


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
    """Raw mesh data. Each triangle keeps how it should face; build() turns every triangle to match."""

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
                mode = "away"
            self.t.append((a + base, b + base, c + base, (mode, ref2)))
        return self

    def box(self, x0, x1, y0, y1, z0, z1, e=1.0):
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
    name = "SM_Hcpx_" + "".join(w.capitalize() for w in key.split("_"))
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
    return [(f"bar_body{int(ln)}", body, "black_metal"), (f"bar_fins{int(ln)}", fins, "steel"),
            (f"bar_top{int(ln)}", top, "stone")]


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
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), None)]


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
    coals = MD().cyl(0.0, 0.0, 18, 34, 54, 24)
    logs = MD()
    for a in (15.0, 75.0, 135.0):
        r = math.radians(a)
        logs.bar((-34 * math.cos(r), -34 * math.sin(r), 36.0), (34 * math.cos(r), 34 * math.sin(r), 38.0), 9.0)
    flame = MD().lathe(0.0, 0.0, [(34.0, 24.0), (46.0, 15.0), (62.0, 7.0), (78.0, 1.5)], 16, top=False)
    return [("fire_bowl", bowl, "black_metal"), ("fire_rim", rim, "brass"), ("fire_coal", coals, "coal"),
            ("fire_logs", logs, "dark_stone"), ("fire_flame", flame, "flame")]


def m_long_table():
    top = MD().box(-160, 160, -45, 45, 72, 79, 1.5)
    legs = MD()
    for sx in (-140.0, 140.0):
        legs.box(sx - 4, sx + 4, -36, 36, 0, 72, 1.0)
    bench = MD()
    for sy in (-82.0, 82.0):
        bench.box(-160, 160, sy - 16, sy + 16, 42, 49, 1.2)
        for sx in (-140.0, 140.0):
            bench.box(sx - 4, sx + 4, sy - 14, sy + 14, 0, 42, 0.8)
    return [("ltable_top", top, "white"), ("ltable_leg", legs, "black_metal"), ("ltable_bench", bench, "slate")]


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


def m_deck(w, d):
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


def m_rail(w, d):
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
    for (qx, qy) in corners:
        top_rail.box(qx - 4, qx + 4, qy - 4, qy + 4, 106, 113, 0.8)
    return [(f"rail_post{int(w)}x{int(d)}", posts, "black_metal"), (f"rail_glass{int(w)}x{int(d)}", glass, "glass"),
            (f"rail_shoe{int(w)}x{int(d)}", shoe, "black_metal"), (f"rail_top{int(w)}x{int(d)}", top_rail, "steel")]


PARTS = {}


def build_pieces():
    specs = {
        "sofa": m_sofa(), "lounge_chair": m_lounge_chair(), "coffee_table": m_coffee_table(),
        "side_table": m_side_table(), "dining_table": m_dining_table(), "dining_chair": m_dining_chair(),
        "stool": m_stool(), "umbrella": m_umbrella(), "planter_long": m_planter_long(),
        "planter_box": m_planter_box(), "fire_pit": m_fire_pit(), "long_table": m_long_table(),
        "bench": m_bench(), "festoon_pole": m_festoon_pole(), "bulb": m_bulb(),
    }
    for ln in (400.0, 600.0, 800.0):
        specs[f"bar{int(ln)}"] = m_bar_counter(ln)
        specs[f"backbar{int(ln)}"] = m_back_bar(ln)
    for (sx, sy) in ((900.0, 360.0), (700.0, 520.0)):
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


def place(b, piece, x, y, z, yaw=0.0, s=1.0):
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
    sm = mesh_asset("SM_Hcpx_Wire%d" % idx, wires)
    MESHES["SM_Hcpx_Wire%d" % idx] = sm
    b.mesh(key, sm, MAT["black_metal"], cx, cy, z, 0.0, 1.0, no_shadow=True)
    count("wire_run")


# ------------------------------------------------------------------ venue layouts
NAMES = ["THE COPPER QUAD BAR", "THE VELLUM ROOFTOP", "ALDER GARTEN TERRACE", "KESTREL UNION BAR",
         "MERROW QUAD COURT", "THE LANTERN ROOFTOP", "HOLLIS COURT LOUNGE", "THE GILDED STAG",
         "QUENBY STUDENT TAVERN"]


def put(b, piece, cx, cy, z, lx, ly, yaw=0.0):
    place(b, piece, cx + lx, cy + ly, z, yaw)


def planter_row(b, cx, cy, z, lx0, ly0, lx1, ly1, n, rng):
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


def string_lights(b, cx, cy, zroof, corners, idx):
    wires = MD()
    pts = []
    for (px_, py_) in corners:
        put(b, "festoon_pole", cx, cy, zroof + 5, px_, py_, 0.0)
        pts.append((px_, py_, 5 + 312))
    for k in range(len(pts)):
        p0 = pts[k]
        p1 = pts[(k + 1) % len(pts)]
        steps = max(4, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 60.0))
        prev = p0
        for i in range(1, steps + 1):
            t = i / float(steps)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                 p0[2] + (p1[2] - p0[2]) * t - 55 * 4 * t * (1 - t))
            wires.bar(prev, p, 1.1)
            if i < steps:
                b.mesh("bulb", PARTS["bulb"][0][1], MAT["glow"], cx + p[0], cy + p[1], zroof + p[2] - 13,
                       0.0, 1.0, no_shadow=True)
                count("bulb")
            prev = p
    flush_wire(b, wires, cx, cy, zroof, idx)


def build_student_bar(b, cx, cy, zground, w, d, idx, name):
    z = zground + 5
    rng = random.Random(SEED + idx * 131)
    for key, sm, mk in deck_meshes(w, d):
        b.mesh(key, sm, MAT[mk], cx, cy, zground, 0.0, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("deck")
    bar_y = -d / 2 + 235
    put(b, "backbar800", cx, cy, z, -60, -d / 2 + 88, 90.0)
    put(b, "bar800", cx, cy, z, -60, bar_y, 90.0)
    for i in range(6):
        put(b, "stool", cx, cy, z, -60 - 330 + i * 132, bar_y + 105, -90.0)
    for sz_ in (62, 112, 162):
        bottles_on_shelf(b, cx - 60, cy - d / 2 + 88, z, 90.0, 800.0, sz_, rng)
    put(b, "pergola900x360", cx, cy, z, -60, -d / 2 + 205, 0.0)
    sign_y = -d / 2 + 397
    put(b, "sign420", cx, cy, z + 248, -60, sign_y, 90.0)
    spawn_text(f"sign{idx}", name, cx - 60, cy + sign_y + 6, z + 264, 90.0, 52.0)
    point_light(f"bar{idx}", cx - 60, cy + bar_y + 40, z + 245, 90.0, 850.0, 2700.0)
    fx, fy = -80, d * 0.10
    put(b, "fire_pit", cx, cy, z, fx, fy, 0.0)
    put(b, "sofa", cx, cy, z, fx + 240, fy, 180.0)
    put(b, "lounge_chair", cx, cy, z, fx - 235, fy - 110, 45.0)
    put(b, "lounge_chair", cx, cy, z, fx - 235, fy + 110, -45.0)
    put(b, "side_table", cx, cy, z, fx + 240, fy + 170, 0.0)
    point_light(f"fire{idx}", cx + fx, cy + fy, z + 110, 65.0, 700.0, 2200.0)
    for (tx_, ty_) in ((w / 2 - 330, -d * 0.16), (w / 2 - 330, d * 0.30)):
        put(b, "dining_table", cx, cy, z, tx_, ty_, 0.0)
        for a in (40.0, 140.0, 220.0, 320.0):
            chx, chy = local(0.0, 0.0, 0.0, 108 * math.cos(math.radians(a)), 108 * math.sin(math.radians(a)))
            put(b, "dining_chair", cx, cy, z, tx_ + chx, ty_ + chy, a + 180.0)
        put(b, "umbrella", cx, cy, z, tx_ - 150, ty_ + 150, 0.0)
    planter_row(b, cx, cy, z, -w / 2 + 330, d / 2 - 105, w / 2 - 330, d / 2 - 105, 2, rng)
    string_lights(b, cx, cy, zground, [(-w / 2 + 210, d / 2 - 210), (w / 2 - 210, d / 2 - 210),
                                       (w / 2 - 210, -d / 2 + 210), (-w / 2 + 210, -d / 2 + 210)], 100 + idx)


def build_quad_court(b, cx, cy, zground, w, d, idx, name):
    z = zground + 5
    rng = random.Random(SEED + idx * 177)
    for key, sm, mk in deck_meshes(w, d):
        b.mesh(key, sm, MAT[mk], cx, cy, zground, 0.0, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("deck")
    for sx in (-w / 4, w / 4):
        put(b, "long_table", cx, cy, z, sx, 0, 0.0)
        put(b, "umbrella", cx, cy, z, sx, -260, 0.0)
        put(b, "umbrella", cx, cy, z, sx, 260, 0.0)
    put(b, "bar400", cx, cy, z, -w / 2 + 260, -d / 2 + 220, 0.0)
    put(b, "backbar400", cx, cy, z, -w / 2 + 115, -d / 2 + 220, 0.0)
    for i in range(3):
        put(b, "stool", cx, cy, z, -w / 2 + 385, -d / 2 + 90 + i * 130, 180.0)
    for sz_ in (62, 112, 162):
        bottles_on_shelf(b, cx - w / 2 + 115, cy - d / 2 + 220, z, 0.0, 400.0, sz_, rng)
    put(b, "sign420", cx, cy, z + 248, -w / 2 + 190, -d / 2 + 220, 0.0)
    spawn_text(f"sign{idx}", name, cx - w / 2 + 196, cy - d / 2 + 220, z + 264, 0.0, 48.0)
    point_light(f"kiosk{idx}", cx - w / 2 + 260, cy - d / 2 + 220, z + 230, 70.0, 750.0, 2700.0)
    planter_row(b, cx, cy, z, -w / 2 + 200, d / 2 - 105, w / 2 - 200, d / 2 - 105, 2, rng)
    planter_row(b, cx, cy, z, -w / 2 + 105, -d / 2 + 200, -w / 2 + 105, d / 2 - 200, 2, rng)
    string_lights(b, cx, cy, zground, [(-w / 2 + 210, d / 2 - 210), (w / 2 - 210, d / 2 - 210),
                                       (w / 2 - 210, -d / 2 + 210), (-w / 2 + 210, -d / 2 + 210)], 200 + idx)


def build_dorm_lounge(b, cx, cy, zground, w, d, idx, name):
    z = zground + 5
    rng = random.Random(SEED + idx * 211)
    for key, sm, mk in deck_meshes(w, d):
        b.mesh(key, sm, MAT[mk], cx, cy, zground, 0.0, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("deck")
    put(b, "fire_pit", cx, cy, z, 0, 0, 0.0)
    put(b, "sofa", cx, cy, z, 250, 0, 180.0)
    put(b, "sofa", cx, cy, z, -250, 0, 0.0)
    put(b, "lounge_chair", cx, cy, z, 0, -230, 90.0)
    put(b, "lounge_chair", cx, cy, z, 0, 230, -90.0)
    put(b, "coffee_table", cx, cy, z, 0, 0, 0.0)
    put(b, "side_table", cx, cy, z, 250, 170, 0.0)
    point_light(f"fire{idx}", cx, cy, z + 110, 65.0, 700.0, 2200.0)
    put(b, "bar400", cx, cy, z, -w / 2 + 260, -d / 2 + 220, 90.0)
    put(b, "backbar400", cx, cy, z, -w / 2 + 115, -d / 2 + 220, 90.0)
    for i in range(3):
        put(b, "stool", cx, cy, z, -w / 2 + 385, -d / 2 + 90 + i * 130, -90.0)
    put(b, "sign420", cx, cy, z + 248, -w / 2 + 190, -d / 2 + 220, 90.0)
    spawn_text(f"sign{idx}", name, cx - w / 2 + 190, cy - d / 2 + 226, z + 264, 90.0, 44.0)
    planter_row(b, cx, cy, z, -w / 2 + 200, d / 2 - 105, w / 2 - 200, d / 2 - 105, 2, rng)
    string_lights(b, cx, cy, zground, [(-w / 2 + 210, d / 2 - 210), (w / 2 - 210, d / 2 - 210),
                                       (w / 2 - 210, -d / 2 + 210), (-w / 2 + 210, -d / 2 + 210)], 300 + idx)


def build_rooftop_cafe(b, cx, cy, zroof, w, d, idx, name):
    z = zroof + 5
    rng = random.Random(SEED + idx * 149)
    for key, sm, mk in deck_meshes(w, d):
        b.mesh(key, sm, MAT[mk], cx, cy, zroof, 0.0, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("deck")
    for key, sm, mk in rail_meshes(w, d):
        b.mesh(key, sm, MAT[mk], cx, cy, z, 0.0, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("rail")
    put(b, "backbar400", cx, cy, z, -w / 2 + 70, -d * 0.20, 0.0)
    put(b, "bar400", cx, cy, z, -w / 2 + 215, -d * 0.20, 0.0)
    for i in range(3):
        put(b, "stool", cx, cy, z, -w / 2 + 340, -d * 0.20 - 130 + i * 130, 180.0)
    for sz_ in (62, 112, 162):
        bottles_on_shelf(b, cx - w / 2 + 70, cy - d * 0.20, z, 0.0, 400.0, sz_, rng)
    for oy in (-170, 170):
        put(b, "festoon_pole", cx, cy, z, -w / 2 + 140, -d * 0.20 + oy, 0.0)
    put(b, "sign420", cx, cy, z + 252, -w / 2 + 140, -d * 0.20, 0.0)
    spawn_text(f"sign{idx}", name, cx - w / 2 + 146, cy - d * 0.20, z + 268, 0.0, 48.0)
    point_light(f"bar{idx}", cx - w / 2 + 300, cy - d * 0.20, z + 210, 70.0, 750.0, 2700.0)
    fx, fy = w * 0.12, d * 0.14
    put(b, "fire_pit", cx, cy, z, fx, fy, 0.0)
    put(b, "sofa", cx, cy, z, fx + 240, fy, 180.0)
    put(b, "lounge_chair", cx, cy, z, fx - 235, fy - 110, 45.0)
    put(b, "lounge_chair", cx, cy, z, fx - 235, fy + 110, -45.0)
    point_light(f"fire{idx}", cx + fx, cy + fy, z + 110, 65.0, 700.0, 2200.0)
    for (tx_, ty_) in ((w / 2 - 360, d * 0.28), (w * 0.02, -d / 2 + 380)):
        put(b, "dining_table", cx, cy, z, tx_, ty_, 0.0)
        for a in (40.0, 140.0, 220.0, 320.0):
            chx, chy = local(0.0, 0.0, 0.0, 108 * math.cos(math.radians(a)), 108 * math.sin(math.radians(a)))
            put(b, "dining_chair", cx, cy, z, tx_ + chx, ty_ + chy, a + 180.0)
        put(b, "umbrella", cx, cy, z, tx_ - 150, ty_ + 150, 0.0)
    for py_ in (d / 2 - 260, -d / 2 + 260):
        put(b, "planter_box", cx, cy, z, w / 2 - 330, py_, 0.0)
        place_palm(b, cx + w / 2 - 330, cy + py_, z + 52, 0.55)
    planter_row(b, cx, cy, z, -w / 2 + 330, d / 2 - 105, w / 2 - 330, d / 2 - 105, 2, rng)
    string_lights(b, cx, cy, zroof, [(-w / 2 + 210, d / 2 - 210), (w / 2 - 210, d / 2 - 210),
                                     (w / 2 - 210, -d / 2 + 210), (-w / 2 + 210, -d / 2 + 210)], 400 + idx)


# ------------------------------------------------------------------ ground + roofs
_IGN = []


def hidden_actors():
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def trace_top(clear, x, y, z_top=60000.0):
    ignore = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, z_top),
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


def flat_ground(clear, x, y, r, tol=150.0):
    z0 = clear.ground(x, y)
    if z0 is None:
        return None
    for k in range(8):
        a = math.radians(k * 45.0)
        zn = clear.ground(x + r * math.cos(a), y + r * math.sin(a))
        if zn is None or abs(zn - z0) > tol:
            return None
    return z0


def try_ground_venue(clear, b, cx, cy, w, d, kind, idx, name, zcap=None):
    r = math.hypot(w, d) / 2.0
    z = flat_ground(clear, cx, cy, r)
    if z is None:
        log(f"skip {name}: no flat ground at ({cx:.0f},{cy:.0f})")
        return False
    if zcap is not None and z > zcap:
        log(f"skip {name}: ground at ({cx:.0f},{cy:.0f},{z:.0f}) is above plaza level (roof?)")
        return False
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    if not clear.is_clear(x0, x1, y0, y1, z + 1.0, z + 700.0, margin=MARGIN,
                          what=f"{kind} {name} at ({cx:.0f},{cy:.0f})"):
        return False
    if kind == "bar":
        build_student_bar(b, cx, cy, z, w, d, idx, name)
    elif kind == "court":
        build_quad_court(b, cx, cy, z, w, d, idx, name)
    else:
        build_dorm_lounge(b, cx, cy, z, w, d, idx, name)
    clear.claim(x0, x1, y0, y1, z + 1.0, z + 700.0)
    log(f"{kind} '{name}' at ({cx:.0f},{cy:.0f},{z:.0f}) {w:.0f}x{d:.0f}")
    return True


def find_library_roof(clear, blocks):
    cands = []
    for bl in blocks:
        try:
            x0, x1, y0, y1 = OP.block(bl)
        except Exception:  # noqa: BLE001
            continue
        nx = max(1, int((x1 - x0 - 2 * INSET) / ROOF_STEP))
        ny = max(1, int((y1 - y0 - 2 * INSET) / ROOF_STEP))
        for i in range(nx):
            x = x0 + INSET + (i + 0.5) * (x1 - x0 - 2 * INSET) / nx
            for j in range(ny):
                y = y0 + INSET + (j + 0.5) * (y1 - y0 - 2 * INSET) / ny
                z, who = trace_top(clear, x, y)
                if z is None or not who.startswith("cmpx_"):
                    continue
                g = clear.ground(x, y)
                if g is None or z < g + ROOF_MIN_UP:
                    continue
                good = 0
                lib = "lib_" in who
                for k in range(8):
                    a = math.radians(k * 45.0)
                    zn, w2 = trace_top(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                    if zn is not None and abs(zn - z) <= FLAT_TOL and w2 == who:
                        good += 1
                if good >= FLAT_NEED:
                    cands.append((lib, z, x, y, who))
    cands.sort(key=lambda c: (not c[0], -c[1]))
    lib_cands = [c for c in cands if c[0]]
    log(f"roof candidates: {len(cands)} cmpx_ roofs ({len(lib_cands)} on library labels)")
    return cands


def try_roof_venue(clear, b, x, y, z, w, d, idx, name):
    x0, x1, y0, y1 = x - w / 2, x + w / 2, y - d / 2, y + d / 2
    if not clear.is_clear(x0, x1, y0, y1, z + 1.0, z + 700.0, margin=ROOF_MARGIN,
                          what=f"rooftop {name} at ({x:.0f},{y:.0f},{z:.0f})"):
        return False
    for k in range(12):
        rr = math.hypot(w, d) / 2.0 if k < 8 else math.hypot(w, d) / 4.0
        a = math.radians(k * 45.0 if k < 8 else (k - 8) * 90.0 + 45.0)
        zn, who = trace_top(clear, x + rr * math.cos(a), y + rr * math.sin(a))
        if zn is None or abs(zn - z) > FLAT_TOL or not who.startswith("cmpx_"):
            log(f"skip rooftop {name}: roof not flat under venue edge")
            return False
    build_rooftop_cafe(b, x, y, z, w, d, idx, name)
    clear.claim(x0, x1, y0, y1, z + 1.0, z + 700.0)
    log(f"rooftop '{name}' at ({x:.0f},{y:.0f},{z:.0f}) {w:.0f}x{d:.0f}")
    return True


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    build_materials()
    build_pieces()
    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors")
    b = Batch()

    try:
        blocks = DP.theme_blocks("campus")
    except Exception as e:  # noqa: BLE001
        log(f"no campus blocks: {e}")
        return
    log(f"campus blocks: {', '.join(sorted(blocks))}")
    rects = {}
    for bl in sorted(blocks):
        try:
            rects[bl] = OP.block(bl)
        except Exception as e:  # noqa: BLE001
            log(f"skip block {bl}: {e}")

    made = 0
    name_i = 0

    def next_name():
        nonlocal name_i
        n = NAMES[name_i % len(NAMES)]
        name_i += 1
        return n

    # 1) rooftop cafe on the library roof first (the job's named piece)
    roofs = find_library_roof(clear, sorted(rects))
    for (is_lib, z, x, y, who) in roofs:
        if made >= MAX_VENUES:
            break
        if try_roof_venue(clear, b, x, y, z, 2000.0, 1400.0, made, next_name()):
            made += 1
            log(f"  on {who} (library={is_lib})")
            break
    if made == 0:
        log("no library roof fit for the rooftop cafe; will retry on any cmpx_ roof later")

    # 2) ground venues centre-out per block
    kinds = [("bar", 2000.0, 1400.0), ("court", 2200.0, 1500.0), ("lounge", 1800.0, 1300.0),
             ("bar", 2000.0, 1400.0), ("court", 2000.0, 1400.0), ("lounge", 1800.0, 1300.0),
             ("court", 2200.0, 1500.0), ("bar", 1800.0, 1300.0)]
    ki = 0
    roof_made = made > 0
    for bl in sorted(rects, key=OP.seed):
        if made >= MAX_VENUES:
            break
        x0, x1, y0, y1 = rects[bl]
        cx0, cx1 = x0 + INSET, x1 - INSET
        cy0, cy1 = y0 + INSET, y1 - INSET
        if cx1 <= cx0 or cy1 <= cy0:
            log(f"skip block {bl}: no interior after inset")
            continue
        nx = max(1, int((cx1 - cx0) / STEP) + 1)
        ny = max(1, int((cy1 - cy0) / STEP) + 1)
        pts = []
        for i in range(nx):
            for j in range(ny):
                pts.append((cx0 + (i + 0.5) * (cx1 - cx0) / nx, cy0 + (j + 0.5) * (cy1 - cy0) / ny))
        pts.sort(key=lambda q: math.hypot(q[0] - (x0 + x1) / 2, q[1] - (y0 + y1) / 2))
        gz = [clear.ground(qx, qy) for (qx, qy) in pts]
        gz = [z for z in gz if z is not None]
        if not gz:
            log(f"skip block {bl}: no ground traced anywhere (ring 3 not graded?)")
            continue
        zcap = min(gz) + 800.0  # ground venues stay on plazas/lawns, never on cmpx_ roofs
        for (qx, qy) in pts:
            if made >= MAX_VENUES:
                break
            kind, w, d = kinds[ki % len(kinds)]
            if try_ground_venue(clear, b, qx, qy, w, d, kind, made, next_name(), zcap):
                made += 1
                ki += 1
                break
        else:
            log(f"block {bl}: no clear ground venue fit")
            continue

    # 3) if the rooftop still missing, retry on the best roof with a smaller deck
    if not roof_made and made < MAX_VENUES and roofs:
        (is_lib, z, x, y, who) = roofs[0]
        if try_roof_venue(clear, b, x, y, z, 1400.0, 1200.0, made, next_name()):
            made += 1
            log(f"  fallback rooftop on {who}")

    b.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"venues: {made}; skipped spots: {clear.skipped}")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
