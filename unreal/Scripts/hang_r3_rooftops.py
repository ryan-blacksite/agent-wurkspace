"""hang_r3_rooftops: Athens-style rooftop lounges on ring 3's best roofs (job 377 of the office swarm).

SWARM.md job 377, word for word:
"Athens-style rooftop lounges on 6 to 10 ring 3 buildings with the best views: glass rails, daybeds, a bar,
planters, shade sails"
Label prefix hr3rx_, folder City/Hangouts/Ring3Rooftops, needs 191-198 (PC order).

SWARM.md, "Ring 3 nights and more paradise (376-385, Dec 13)" (the parts that bind this job), word for word:
"377 and 382 find roofs the way city_rooftops.py does, never Ryan's tower and never a roof another job already
dressed." ... "Additions only, your own prefix and folder, city_clear.Clearance before every piece, stand on
clear.ground(x, y), and where that finds nothing or only water, skip the spot and log it." ... "Never build on Ryan's
tower or inside another job's footprint; skip and log instead. 376-377 run after the PC has built 191-198 and stay
inside outskirts_plan.DISTRICTS_RING3; read each district's script first and match its look".

Ryan (Dec 13), the utopia rule at the top of SWARM.md: "We need to remember this needs to be utopia. Tons of places to
hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas + Miami + bougie Chicago + Rodeo
drive + Hawaii paradise ... all loaded with places to hang out and enjoy the ambiance of that place while talking to
others. This is a virtual world!" Then: "That doesn't mean change a lot ... just add that stuff in everywhere."

What it builds (label prefix hr3rx_, folder City/Hangouts/Ring3Rooftops): 6 to 10 rooftop lounges, one per free flat
roof, on the tallest ring 3 buildings first (best views), spread over the eight ring 3 districts (at most two per
district while the count is under six). Each lounge is a paved deck with a glass rail all round, a bar (finned dark
metal front, stone top, back bar with lit bottle shelves, stools, lit name sign), a fire-pit lounge (sofa, two chairs,
coffee table), two daybeds under a shade sail, long planters with shrubs, a palm in the corner planter boxes, festoon
string lights on four poles, and two warm point lights. Every piece is a real mesh generated here from raw
triangles (the furniture kit of hang_rooftops.py, reused under this job's prefix); no engine cubes.

Where the roofs are (nothing guessed):
- Ring 3 only: the blocks of outskirts_plan.DISTRICTS_RING3. Each 90 m block is sampled on a 6 m lattice; a point
  counts when the downward trace (past HLOD stand-ins and hidden actors, as city_rooftops.py does) lands on an actor
  of that district's own script (lakx_, cmpx_, estx_, fshx_, mktx_, musx_, cinx_, rsrx_) at least 15 m above street
  level and eight neighbours 3.2 m round it land on the same district's surface at the same height. Flat points are
  joined into roof planes, so two roofs of one instanced part never merge across a street.
- A spot is only used when the 2 m-clear venue box passes city_clear.Clearance (rooftop plant, parapets, cranes,
  hatches, another job's pieces), when a dense trace grid over the whole venue (and its rail line) lands on the same
  district's roof at the one height, and when no actor of another job sits over it (never a roof another job already
  dressed). Ryan's tower is the clearance's protected area, and the scan never leaves ring 3.
- Where the trace finds nothing or only water (z at the bay surface), the spot is skipped and logged.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with hr3rx_, and nothing else. It never
  moves, hides or deletes anything it did not make. Removes: nothing.
- Every venue box is checked with Clearance.is_clear before anything is placed there, and claimed after, so two
  lounges never share a spot.
- No two surfaces at the same height: the deck pavers sit 5 cm over the roof, the rail is inset 12 cm, and every
  piece stands on the paver tops.
- The venue's own furniture plan is checked for overlaps and against the rail line before it is queued; a plan that
  fails is logged and the venue skipped rather than built wrong.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and material).
- No people, no real brands, invented names only.

Run in the live editor (PC session only, after jobs 191-198):
    py "Scripts/hang_r3_rooftops.py"
Log: hang_r3_rooftops.txt next to this script.

Photoreal pass (job 439, pass_hang_r3_rooftops, by a different model family from the author): edits this
script in place, same prefix and folder, nothing moved. (1) P1 fix: ism_actor now loads asset-path strings,
so the palm/shrub instances no longer crash set_static_mesh the moment a venue builds. (2) Bar counter gains
a recessed emissive toe-kick under the front overhang (same footprint). (3) Back-bar shelves alternate lit
bottles with rocks-glass tumblers. (4) Shade-sail canopy built on an 8x8 grid for a smoother curve.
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

P = "hr3rx_"
FOLDER = "City/Hangouts/Ring3Rooftops"
ASSETS = "/Game/City/Hangouts/Ring3Rooftops"

STEP = 600.0             # scan lattice (6 m), as city_rooftops.py: a 13 m roof gets two columns of samples
ROOF_MIN = 1500.0        # a roof must be at least this far above street G (15 m: a view)
FLAT_TOL = 20.0          # traces on one flat face agree; a sloped or stepped roof does not
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 200.0           # keep 2 m clear of parapets, plant, hatches and other jobs' pieces
MAX_VENUES = 10          # the job row: 6 to 10 buildings
MIN_VENUES = 6
MAX_PER_DISTRICT = 2     # spread the lounges while the count is under MIN_VENUES
MAX_CLUSTERS = 40        # roof planes examined per run
TRIES = 8                # candidate centres tried per size
MAX_LIGHTS = 24          # shadowless point lights, budget for the whole job
SEED = 37713

# The eight ring 3 district scripts and their label prefixes (SWARM.md rows 191-198).
RING3 = {
    "lakeside": "lakx_",
    "campus": "cmpx_",
    "estates": "estx_",
    "fashion": "fshx_",
    "market": "mktx_",
    "music": "musx_",
    "cinema": "cinx_",
    "resort": "rsrx_",
}
PREFIX_THEME = {v: k for k, v in RING3.items()}

# Existing city materials only (all checked under unreal/Content). The new one (flame) is made under ASSETS.
EXISTING = {
    "glass": "/Game/City/Storefronts/MI/MI_SF_Glass",
    "black_metal": "/Game/City/Storefronts/MI/MI_SF_BlackMetal",
    "brass": "/Game/City/Storefronts/MI/MI_SF_BrassGold",
    "stone": "/Game/City/Storefronts/MI/MI_SF_PaleStone",
    "stone_mid": "/Game/City/Storefronts/MI/MI_SF_Stone",
    "bottle": "/Game/City/Storefronts/MI/MI_SF_Bottle",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "pavers": "/Game/City/StreetLife/M_Lifex_PaverField",
    "paver_border": "/Game/City/StreetLife/M_Lifex_PaverBorder",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
    "fabric": "/Game/City/StreetLife/M_Lifex_UmbCream",
    "sail": "/Game/City/StreetLife/M_Lifex_UmbSage",
    "cushion": "/Game/City/StreetLife/M_Lifex_UmbNavy",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbAmber",
    "back_glow": "/Game/City/StreetLife/M_Lifex_ShelfGlow",
    "wire": "/Game/City/StreetLife/M_Lifex_Wire",
}
NEW = {
    "flame": ("M_Hr3rx_Flame", (1.00, 0.40, 0.06), 0.40, 0.0, 4.0),
}

PALM = "/Game/Exterior/Props/SM_ext_palm"      # unreal/Content/Exterior/Props/SM_ext_palm.uasset
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"    # unreal/Content/Exterior/Props/SM_ext_shrub.uasset

L = []
placed = {}
LIGHTS = [0]
VY = [0.0]          # the venue yaw of the venue being planned (set per venue)
MAT = {}
MAT_OK = {}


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


def local(x, y, yaw, lx, ly):
    """A local offset (lx along +x, ly along +y) on an object at (x, y) turned yaw degrees."""
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


_sds = [None]


def ism_actor(label, sm, mat, transforms, no_shadow=False):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)   # palms/shrubs queue asset paths, like hang_rooftops.py
    if sm is None:
        raise RuntimeError(f"ism_actor {label}: mesh asset missing")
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
    if no_shadow:
        try:
            comp.set_editor_property("cast_shadow", False)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {label}: cast_shadow not set ({e})")
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            try:
                mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log(f"  note: ISM usage not flagged on {_m.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """One InstancedStaticMeshComponent actor per (part, mesh, material): transforms queued, flushed once."""

    def __init__(self):
        self.q = {}

    def mesh(self, key, sm, mk, x, y, z, yaw=0.0, s=1.0, no_shadow=False):
        ent = self.q.setdefault((key, sm, mk, no_shadow), [])
        ent.append(xform(x, y, z, yaw, s))

    def flush(self):
        n = 0
        for (key, sm, mk, no_shadow), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][2] or "")):
            ism_actor(f"{key}_{mk or 'own'}", sm, MAT.get(mk), ts, no_shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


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


def build_materials():
    for key, path in EXISTING.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError(f"existing material {path} for '{key}' not found")
        MAT[key] = unreal.load_asset(path)
    for key, (name, rgb, rough, metal, emit) in NEW.items():
        MAT[key] = make_mat(name, rgb, rough, metal, emit)
    MAT_OK["palm"] = unreal.EditorAssetLibrary.does_asset_exist(PALM)
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not MAT_OK["palm"]:
        log(f"{PALM} not found: no palms")
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: planters get soil only")
    log(f"materials: {len(EXISTING)} existing loaded, {len(NEW)} made under {ASSETS}")


# ------------------------------------------------------------------ generated meshes (no engine primitives)
# The raw-mesh machinery of city_rooftops.py / hang_rooftops.py, reused here under this job's prefix (nothing is
# imported across jobs): every furniture piece is a real mesh built once from raw triangles, chamfered boxes,
# lathes and bars, each carrying one material. Local frame: base at z 0, centred on x 0, y 0; seating forward is +x
# (the sitter faces +x, the backrest is on the -x side).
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
    axis point) for the walls of round parts round a vertical axis, ("dir", vector) for flat faces. build() turns
    every triangle to match, so the builders below need not care about winding."""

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
                mode = "away" if mode == "out" else mode    # only yaw keeps an axis vertical
            self.t.append((a + base, b + base, c + base, (mode, ref2)))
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

    # -- round parts round a vertical axis at (cx, cy)
    def lathe(self, cx, cy, prof, n=24, top=True, bottom=False, inner=False):
        """A smooth round wall through prof [(z, r)] bottom to top; top/bottom caps on request. inner: the wall
        faces the axis (the inside of a stack or a shroud)."""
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
    """The cached SM_Hr3rx_<Key> asset for a part key."""
    name = "SM_Hr3rx_" + "".join(w.capitalize() for w in key.split("_"))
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
    frame.box(-42, -28, -105, 105, 36, 80, 2.0)                      # back frame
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
    fabric.add(tilted_box(11, 76, 56), (-27, 0, 63), pitch=-38.0)     # back cushion
    return [("chair_frame", frame, "black_metal"), ("chair_steel", steel, "steel"), ("chair_fabric", fabric, "cushion")]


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
    kick = MD().box(30, 33, -ln / 2 + 10, ln / 2 - 10, 8, 11, 0.4)   # toe-kick glow under the front overhang
    top = MD().box(-46, 46, -ln / 2 - 6, ln / 2 + 6, 104, 111, 1.5)   # stone top, overhang both faces
    return [(f"bar_body{int(ln)}", body, "black_metal"), (f"bar_fins{int(ln)}", fins, "steel"),
            (f"bar_kick{int(ln)}", kick, "back_glow"), (f"bar_top{int(ln)}", top, "stone")]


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
    return [(f"back_frame{int(ln)}", frame, "black_metal"), (f"back_shelf{int(ln)}", shelves, "stone_mid"),
            (f"back_strip{int(ln)}", strip, "back_glow")]


def m_bottle():
    prof = [(0.0, 4.2), (20.0, 4.2), (24.0, 3.4), (29.0, 1.5), (32.0, 1.3)]
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), None)]   # material per batch


def m_tumbler():
    """A heavy-base rocks glass sharing the bottle shelves (closed top reads as glass at shelf distance)."""
    return [("tumbler", MD().lathe(0.0, 0.0, [(0.0, 3.8), (1.0, 3.9), (8.0, 4.2), (9.0, 4.0)], 12,
                                    top=True), None)]   # material per batch


def m_planter_long(ln=240):
    stone = MD().box(-ln / 2, ln / 2, -27, 27, 0, 52, 2.0)
    cope = MD()
    cope.box(-ln / 2 - 3, ln / 2 + 3, -33, -27, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, ln / 2 + 3, 27, 33, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, -ln / 2 + 3, -27, 27, 52, 58, 0.8)
    cope.box(ln / 2 - 3, ln / 2 + 3, -27, 27, 52, 58, 0.8)
    soil = MD().box(-ln / 2 + 4, ln / 2 - 4, -23, 23, 48, 54, 0.5)
    return [("planter_stone", stone, "planter"), ("planter_cope", cope, "stone"),
            ("planter_soil", soil, "soil")]


def m_planter_box(s=95):
    stone = MD().box(-s / 2, s / 2, -s / 2, s / 2, 0, 52, 2.0)
    cope = MD()
    cope.box(-s / 2 - 3, s / 2 + 3, -s / 2 - 3, -s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, s / 2 + 3, s / 2 - 3, s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, -s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    cope.box(s / 2 - 3, s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    soil = MD().box(-s / 2 + 5, s / 2 - 5, -s / 2 + 5, s / 2 - 5, 48, 54, 0.5)
    return [("pbox_stone", stone, "planter"), ("pbox_cope", cope, "stone"), ("pbox_soil", soil, "soil")]


def m_fire_pit():
    bowl = MD().lathe(0.0, 0.0, [(0.0, 32.0), (8.0, 36.0), (30.0, 52.0), (40.0, 58.0)], 28, top=False, bottom=True)
    rim = MD().tube(0.0, 0.0, 38, 44, 62, 55, 28)                     # brass rim
    coals = MD().cyl(0.0, 0.0, 18, 34, 54, 24)                        # fills the bowl, plugs the see-through ring
    logs = MD()
    for a in (15.0, 75.0, 135.0):
        r = math.radians(a)
        logs.bar((-34 * math.cos(r), -34 * math.sin(r), 36.0), (34 * math.cos(r), 34 * math.sin(r), 38.0), 9.0)
    flame = MD().lathe(0.0, 0.0, [(34.0, 24.0), (46.0, 15.0), (62.0, 7.0), (78.0, 1.5)], 16, top=False)
    return [("fire_bowl", bowl, "black_metal"), ("fire_rim", rim, "brass"), ("fire_coal", coals, "back_glow"),
            ("fire_logs", logs, "black_metal"), ("fire_flame", flame, "flame")]


def m_daybed():
    frame = MD()
    frame.box(-100, 100, -50, 50, 18, 30, 1.5)                        # base
    for sx in (-92.0, 92.0):
        for sy in (-42.0, 42.0):
            frame.box(sx - 3, sx + 3, sy - 3, sy + 3, 0, 18, 0.5)
    head = MD().box(-108, -96, -50, 50, 18, 118, 1.5)                 # headboard at the -x end
    matt = MD()
    matt.box(-96, 96, -46, 46, 30, 42, 3.0)                            # mattress
    matt.box(-94, -60, -30, -4, 42, 50, 2.0)                           # two pillows at the head
    matt.box(-94, -60, 4, 30, 42, 50, 2.0)
    return [("daybed_frame", frame, "black_metal"), ("daybed_head", head, "black_metal"),
            ("daybed_matt", matt, "fabric")]


def m_sail_post():
    return [("sail_post", MD().cyl(0.0, 0.0, 0, 300, 5, 12), "black_metal")]


def m_sail_canopy(sx, sy, n=8):
    """A tensioned fabric sail: a saddle patch, high at the four corners, sagging in the middle, 1 cm thick."""
    md = MD()

    def zz(x, y):
        return 290.0 - 45.0 * (1.0 - (2.0 * x / sx) ** 2) * (1.0 - (2.0 * y / sy) ** 2)

    def patch(off, up):
        for i in range(n):
            for j in range(n):
                x0, x1 = -sx / 2 + sx * i / n, -sx / 2 + sx * (i + 1) / n
                y0, y1 = -sy / 2 + sy * j / n, -sy / 2 + sy * (j + 1) / n
                md.quad([(x0, y0, zz(x0, y0) + off), (x1, y0, zz(x1, y0) + off),
                         (x1, y1, zz(x1, y1) + off), (x0, y1, zz(x0, y1) + off)], ("dir", (0.0, 0.0, up)))
    patch(0.0, 1.0)         # top face
    patch(-1.0, -1.0)       # underside, 1 cm below
    return [("sail_canopy", md, "sail")]


def m_bench(ln=200):
    top = MD().box(-20, 20, -ln / 2, ln / 2, 42, 49, 1.5)
    legs = MD()
    for sy in (-1.0, 1.0):
        legs.box(-16, 16, sy * (ln / 2 - 22) - 7, sy * (ln / 2 - 22) + 7, 0, 42, 1.0)
    return [("bench_top", top, "stone"), ("bench_leg", legs, "black_metal")]


def m_sign_panel(ln):
    return [(f"sign{int(ln)}", MD().box(-3, 3, -ln / 2, ln / 2, -32, 64, 0.8), "black_metal")]


def m_festoon_pole():
    return [("fpole", MD().cyl(0.0, 0.0, 0, 6, 16, 16).cyl(0.0, 0.0, 6, 312, 3.6, 12).cyl(0.0, 0.0, 306, 318, 6, 12),
             "black_metal")]


def m_bulb():
    bulb = MD().lathe(0.0, 0.0, [(0.0, 1.2), (3.0, 4.4), (7.0, 4.8), (11.0, 2.6), (13.0, 1.2)], 10, top=False)
    return [("bulb", bulb, "bulb")]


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
    return [(f"deck_pave{int(w)}x{int(d)}", pave, "pavers"), (f"deck_bord{int(w)}x{int(d)}", border, "paver_border")]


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
    for (qx, qy) in corners:                                          # corner caps butt the rail segments
        top_rail.box(qx - 4, qx + 4, qy - 4, qy + 4, 106, 113, 0.8)
    return [(f"rail_post{int(w)}x{int(d)}", posts, "black_metal"), (f"rail_glass{int(w)}x{int(d)}", glass, "glass"),
            (f"rail_shoe{int(w)}x{int(d)}", shoe, "black_metal"), (f"rail_top{int(w)}x{int(d)}", top_rail, "steel")]


PARTS = {}


def build_pieces():
    """Every piece's meshes, as {piece: [(part key, mesh, material key)]}; bottle parts carry no material here
    (they are queued per colour at the back bars)."""
    specs = {
        "sofa": m_sofa(), "lounge_chair": m_lounge_chair(), "coffee_table": m_coffee_table(),
        "side_table": m_side_table(), "stool": m_stool(), "planter_long": m_planter_long(),
        "planter_box": m_planter_box(), "fire_pit": m_fire_pit(), "daybed": m_daybed(),
        "sail_post": m_sail_post(), "festoon_pole": m_festoon_pole(), "bulb": m_bulb(), "bench": m_bench(),
    }
    for ln in (400.0, 600.0):
        specs[f"bar{int(ln)}"] = m_bar_counter(ln)
        specs[f"backbar{int(ln)}"] = m_back_bar(ln)
    specs["sign420"] = m_sign_panel(420)
    bottle_md = m_bottle()[0][1]
    specs["bottle"] = [("bottle", bottle_md, None)]
    tumbler_md = m_tumbler()[0][1]
    specs["tumbler"] = [("tumbler", tumbler_md, None)]
    for piece, parts in specs.items():
        PARTS[piece] = []
        for key, md, mk in parts:
            sm = mesh_of(key, md)
            PARTS[piece].append((key, sm, mk))
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))
    return PARTS


def deck_meshes(w, d):
    return [(key, mesh_of(key, md), mk) for key, md, mk in m_deck(w, d)]


def rail_meshes(w, d):
    return [(key, mesh_of(key, md), mk) for key, md, mk in m_rail(w, d)]


NO_SHADOW = ("glass", "bulb", "flame", "back_glow", "wire", "bottle")


def place(b, piece, x, y, z, yaw=0.0, s=1.0):
    """Queue every part of a piece at (x, y, z) with the piece's yaw."""
    for key, sm, mk in PARTS[piece]:
        b.mesh(key, sm, mk, x, y, z, yaw, s, no_shadow=(mk in NO_SHADOW if mk else False))
    count(piece)


def put(b, piece, cx, cy, z, lx, ly, yaw=0.0, s=1.0):
    """place() in the venue's local frame: (lx, ly) turned by the venue yaw, piece yaw added to it."""
    wx, wy = local(cx, cy, VY[0], lx, ly)
    place(b, piece, wx, wy, z, (VY[0] + yaw) % 360.0, s)


def place_shrub(b, x, y, z, s):
    if MAT_OK.get("shrub"):
        b.mesh("shrub", SHRUB, None, x, y, z, random.Random(int(x * 3 + y * 7 + z) & 0x7FFFFFFF).uniform(0, 360), s)
        count("shrub")


def place_palm(b, x, y, z, s):
    if MAT_OK.get("palm"):
        b.mesh("palm", PALM, None, x, y, z, random.Random(int(x * 5 + y * 11) & 0x7FFFFFFF).uniform(0, 360), s)
        count("palm")


def bottles_on_shelf(b, cx, cy, z, yaw, ln, shelf_z, rng):
    """Lit bottles and rocks glasses on one back-bar shelf. The shelf runs along local y; front faces local +x."""
    n = max(4, int(ln // 55))
    sm = PARTS["bottle"][0][1]
    tm = PARTS["tumbler"][0][1]
    for i in range(n):
        ly = -ln / 2 + 40 + (ln - 80) * (i + 0.5) / n + rng.uniform(-6, 6)
        wx, wy = local(cx, cy, yaw, 2, ly)
        if i % 3 == 2:
            b.mesh("tumbler", tm, "bottle", wx, wy, z + shelf_z + 4, yaw, 1.0, no_shadow=True)
            count("tumbler")
        else:
            b.mesh("bottle", sm, "bottle", wx, wy, z + shelf_z + 4, yaw, rng.uniform(0.9, 1.1), no_shadow=True)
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
        count("sign_text")
    except Exception as e:  # noqa: BLE001
        log(f"text {label} not made: {e}")


def flush_wire(b, wires, cx, cy, z, idx, yaw):
    if not wires.t:
        return
    key = f"wire{idx}"
    sm = mesh_of(key, wires)
    b.mesh(key, sm, "wire", cx, cy, z, yaw, no_shadow=True)
    count("wire_run")


# ------------------------------------------------------------------ venue layouts
# Local venue frame: rect centred on (0, 0), w along x, d along y; the view is +x (the venue yaw turns it toward
# the district centre). Deck top is z + 5 (pavers 0..5 over the roof); furniture stands on the paver tops.
NAMES = ["AETHER SKY BAR", "THE ATHENIAN TERRACE", "AZURE ROOF CLUB", "VELMONT ROOFTOP",
         "SOLSTICE LOUNGE", "MERIDIAN TERRACE", "AURELIA ROOF GARDEN", "ORO SKY BAR",
         "CASA ALTA LOUNGE", "ZENITH ROOF CLUB"]

# Half extents (x, y) of each piece at yaw 0, for the plan's overlap check (round pieces as squares).
FOOT = {
    "sofa": (45.0, 110.0), "lounge_chair": (50.0, 50.0), "coffee_table": (65.0, 35.0),
    "side_table": (32.0, 32.0), "stool": (26.0, 26.0), "bar400": (50.0, 210.0), "bar600": (50.0, 310.0),
    "backbar400": (22.0, 210.0), "backbar600": (22.0, 310.0), "fire_pit": (65.0, 65.0),
    "daybed": (112.0, 55.0), "sail_post": (6.0, 6.0), "bench": (20.0, 100.0),
    "festoon_pole": (18.0, 18.0), "planter_long": (125.0, 35.0), "planter_box": (50.0, 50.0),
}


class LayoutError(RuntimeError):
    pass


FIRE_X, FIRE_Y = 120.0, 90.0     # the fire-pit cluster's centre in the venue frame (the lounge light goes here)


def plan_lounge(plan, w, d, long_bar):
    """The furniture plan (local frame): bar along the south rail, daybeds under a shade sail on the east side,
    a fire-pit cluster in the middle, planters and palms on the north edge, festoon poles at the corners.
    Returns the anchors the sign, bottles and lights hang off."""
    hw, hd = w / 2.0, d / 2.0
    # -- bar, south-west: back bar against the south rail, counter in front, stools north of it, sign above it
    ln = 600.0 if long_bar else 400.0
    bx = -hw + (550.0 if long_bar else 450.0)
    by_back, by_bar = -hd + 160.0, -hd + 360.0
    plan.append((f"backbar{int(ln)}", bx, by_back, 90.0, 1.0))
    plan.append((f"bar{int(ln)}", bx, by_bar, 90.0, 1.0))
    n = 4 if long_bar else 3
    for i in range(n):
        plan.append(("stool", bx - (n - 1) * 66.0 + i * 132.0, by_bar + 130.0, -90.0, 1.0))
    # -- fire-pit lounge: sofa west of the fire facing it, coffee table between, two chairs east facing it
    fx, fy = FIRE_X, FIRE_Y
    plan.append(("fire_pit", fx, fy, 0.0, 1.0))
    plan.append(("sofa", fx - 300.0, fy, 0.0, 1.0))
    plan.append(("coffee_table", fx - 170.0, fy, 0.0, 1.0))
    plan.append(("lounge_chair", fx + 140.0, fy - 190.0, 180.0, 1.0))
    plan.append(("lounge_chair", fx + 140.0, fy + 190.0, 180.0, 1.0))
    if long_bar:
        # a second, quieter corner at the north-west: two chairs and a side table, a bench on the west rail
        plan.append(("lounge_chair", -hw + 300.0, hd - 500.0, 135.0, 1.0))
        plan.append(("lounge_chair", -hw + 470.0, hd - 380.0, -135.0, 1.0))
        plan.append(("side_table", -hw + 390.0, hd - 520.0, 0.0, 1.0))
        plan.append(("bench", -hw + 80.0, 0.0, 0.0, 1.0))
    # -- two daybeds on the east side, under a shade sail, with a side table between them
    for oy in (-180.0, 60.0):
        plan.append(("daybed", hw - 190.0, oy, 0.0, 1.0))
    plan.append(("side_table", hw - 190.0, -60.0, 0.0, 1.0))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            plan.append(("sail_post", hw - 190.0 + sx * 150.0, -60.0 + sy * 210.0, 0.0, 1.0))
    # -- planting: long planters on the north rail, a palm box at each north corner
    px0, px1 = -hw + 330.0, hw - 330.0
    for i in range(2):
        plan.append(("planter_long", px0 + (px1 - px0) * (i + 0.5) / 2.0, hd - 160.0, 0.0, 1.0))
    for sx in (-1.0, 1.0):
        plan.append(("planter_box", sx * (hw - 220.0), hd - 300.0, 0.0, 1.0))
    # -- festoon poles at the four corners, inside the rail
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            plan.append(("festoon_pole", sx * (hw - 140.0), sy * (hd - 140.0), 0.0, 1.0))
    return {"bar_x": bx, "bar_y": by_bar, "back_y": by_back, "bar_len": ln}


def plan_overlaps(plan, w, d):
    """Raise LayoutError if any two pieces overlap, or a piece pokes past the rail line."""
    rects = []
    lim_x, lim_y = w / 2.0 - 18.0, d / 2.0 - 18.0
    for piece, lx, ly, yaw, s in plan:
        if piece not in FOOT:
            raise LayoutError(f"no footprint for {piece}")
        hx, hy = FOOT[piece]
        hx, hy = hx * s, hy * s
        if int(round(yaw / 90.0)) % 2:
            hx, hy = hy, hx
        r = (lx - hx, lx + hx, ly - hy, ly + hy)
        if r[0] < -lim_x or r[1] > lim_x or r[2] < -lim_y or r[3] > lim_y:
            raise LayoutError(f"{piece} at ({lx:.0f},{ly:.0f}) pokes past the rail")
        for pr, ppiece in rects:
            if r[0] < pr[1] and pr[0] < r[1] and r[2] < pr[3] and pr[2] < r[3]:
                raise LayoutError(f"{piece} at ({lx:.0f},{ly:.0f}) overlaps {ppiece}")
        rects.append((r, piece))


def build_venue(b, cx, cy, zroof, w, d, idx, name):
    """One rooftop lounge. Raises LayoutError (the caller logs and skips it) before anything is queued."""
    z = zroof + 5.0
    long_bar = w >= 1600.0
    plan = []
    anchor = plan_lounge(plan, w, d, long_bar)
    plan_overlaps(plan, w, d)
    rng = random.Random(SEED + idx * 173)
    for key, sm, mk in deck_meshes(w, d):
        b.mesh(key, sm, mk, cx, cy, zroof, VY[0], no_shadow=(mk in NO_SHADOW))
    count("deck")
    for key, sm, mk in rail_meshes(w, d):
        b.mesh(key, sm, mk, cx, cy, z, VY[0], no_shadow=(mk in NO_SHADOW))
    count("rail")
    for piece, lx, ly, yaw, s in plan:
        put(b, piece, cx, cy, z, lx, ly, yaw, s)
    # shrubs in the long planters, a palm in every planter box
    for piece, lx, ly, yaw, s in plan:
        if piece == "planter_long":
            for off in (-70.0, 0.0, 70.0):
                wx, wy = local(cx, cy, VY[0], lx + off, ly)
                place_shrub(b, wx, wy, z + 54.0, rng.uniform(0.48, 0.60))
        elif piece == "planter_box":
            wx, wy = local(cx, cy, VY[0], lx, ly)
            place_palm(b, wx, wy, z + 54.0, 0.55)
    # bottles on the back-bar shelves
    bx, by_back, by_bar = anchor["bar_x"], anchor["back_y"], anchor["bar_y"]
    wx, wy = local(cx, cy, VY[0], bx, by_back)
    for sz in (62.0, 112.0, 162.0):
        bottles_on_shelf(b, wx, wy, z, (VY[0] + 90.0) % 360.0, anchor["bar_len"], sz, rng)
    # lit sign over the back bar (panel bottom 0.5 cm above the back bar's top at 214)
    sx, sy = local(cx, cy, VY[0], bx, by_back)
    place(b, "sign420", sx, sy, z + 246.5, (VY[0] + 90.0) % 360.0)
    tx, ty = local(cx, cy, VY[0], bx, by_back + 6.0)
    spawn_text(f"sign{idx}", name, tx, ty, z + 262.5, (VY[0] + 90.0) % 360.0, 48.0)
    # the shade sail's canopy over the daybeds (its posts are in the plan)
    sm = mesh_of("sail_canopy", m_sail_canopy(300.0, 420.0))
    sx, sy = local(cx, cy, VY[0], w / 2.0 - 190.0, -60.0)
    b.mesh("sail_canopy", sm, "sail", sx, sy, z, VY[0])
    count("shade_sail")
    # string lights: four runs round the corner poles (north, east, south and west edges)
    poles = [(-w / 2.0 + 140.0, d / 2.0 - 140.0), (w / 2.0 - 140.0, d / 2.0 - 140.0),
             (w / 2.0 - 140.0, -d / 2.0 + 140.0), (-w / 2.0 + 140.0, -d / 2.0 + 140.0)]
    wires = MD()

    def W(p):
        return (p[0], p[1], 5.0 + 312.0)
    for p0, p1 in ((poles[0], poles[1]), (poles[1], poles[2]), (poles[2], poles[3]), (poles[3], poles[0])):
        q0, q1 = W(p0), W(p1)
        steps = max(4, int(math.hypot(q1[0] - q0[0], q1[1] - q0[1]) / 60.0))
        prev = q0
        for i in range(1, steps + 1):
            t = i / float(steps)
            p = (q0[0] + (q1[0] - q0[0]) * t, q0[1] + (q1[1] - q0[1]) * t,
                 q0[2] + (q1[2] - q0[2]) * t - 55 * 4 * t * (1 - t))
            wires.bar(prev, p, 1.1)
            if i < steps:
                gx, gy = local(cx, cy, VY[0], p[0], p[1])
                b.mesh("bulb", PARTS["bulb"][0][1], "bulb", gx, gy, zroof + p[2] - 13, 0.0, 1.0, no_shadow=True)
                count("bulb")
            prev = p
    flush_wire(b, wires, cx, cy, zroof, idx, VY[0])
    # warm light: over the bar and over the fire lounge
    lx, ly = local(cx, cy, VY[0], bx, by_bar + 60.0)
    point_light(f"bar{idx}", lx, ly, z + 235.0, 70.0, 800.0, 2700.0)
    lx, ly = local(cx, cy, VY[0], FIRE_X, FIRE_Y)
    point_light(f"lounge{idx}", lx, ly, z + 200.0, 45.0, 800.0, 2700.0)


SIZES = [(1900.0, 1500.0), (1700.0, 1400.0), (1500.0, 1300.0), (1400.0, 1200.0), (1300.0, 1200.0)]


def view_yaw(cx, cy, theme):
    """The venue yaw that turns the local +x (the bar's and daybeds' view side) toward the district centre,
    snapped to the 90 degree grid the roofs are laid out on."""
    c = DP.DISTRICTS[theme]["centre"]
    dx, dy = c[0] - cx, c[1] - cy
    if math.hypot(dx, dy) < 200.0:
        return 0.0
    return (round(math.degrees(math.atan2(dy, dx)) / 90.0) * 90.0) % 360.0


# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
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


def scan(clear):
    """Flat roof points on the ring 3 blocks, joined into roof planes. Returns clusters sorted by height (best
    views first), each {prefix, label, z, bbox, npts}."""
    pts = {}
    for theme, prefix in RING3.items():
        for bname in OP.district_blocks(theme):
            bx0, bx1, by0, by1 = OP.block(bname)
            i0 = int(math.floor((bx0 - STEP / 2) / STEP)) + 1
            i1 = int(math.ceil((bx1 - STEP / 2) / STEP)) - 1
            j0 = int(math.floor((by0 - STEP / 2) / STEP)) + 1
            j1 = int(math.ceil((by1 - STEP / 2) / STEP)) - 1
            for i in range(i0, i1 + 1):
                x = i * STEP + STEP / 2
                for j in range(j0, j1 + 1):
                    if (i, j) in pts:
                        continue
                    y = j * STEP + STEP / 2
                    z, who = roof_at(clear, x, y)
                    if z is None or z < CP.G + ROOF_MIN or z <= CP.WATER_Z + 50.0:
                        continue
                    if not who.startswith(prefix):
                        continue
                    good = 0
                    for k in range(8):
                        a = math.radians(k * 45.0)
                        zn, wn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                        if zn is not None and abs(zn - z) <= FLAT_TOL and wn.startswith(prefix):
                            good += 1
                    if good >= FLAT_NEED:
                        pts[(i, j)] = (x, y, z, who, prefix)
    # join flat points into roof planes (4-neighbour lattice), never across a height step or a district change
    seen = set()
    clusters = []
    for key in sorted(pts):
        if key in seen:
            continue
        seen.add(key)
        stack, comp = [key], []
        while stack:
            k = stack.pop()
            comp.append(pts[k])
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nk = (k[0] + di, k[1] + dj)
                if nk in pts and nk not in seen and abs(pts[nk][2] - pts[k][2]) <= FLAT_TOL \
                        and pts[nk][4] == pts[k][4]:
                    seen.add(nk)
                    stack.append(nk)
        xs = [p[0] for p in comp]
        ys = [p[1] for p in comp]
        zs = sorted(p[2] for p in comp)
        clusters.append({"prefix": comp[0][4], "label": comp[0][3], "z": zs[len(zs) // 2],
                         "bbox": (min(xs) - STEP / 2, max(xs) + STEP / 2, min(ys) - STEP / 2, max(ys) + STEP / 2),
                         "npts": len(comp)})
    clusters.sort(key=lambda c: (-c["z"], c["label"]))
    log(f"roof planes: {len(clusters)} flat ring 3 roofs at least 15 m up")
    for c in clusters[:MAX_CLUSTERS]:
        bb = c["bbox"]
        log(f"  roof {c['label']} z {c['z']:.0f} ({(c['z'] - CP.G) / 100:.0f} m up), "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m, {c['npts']} flat points")
    return clusters


def venue_rect(cx, cy, w, d):
    """The world box of a w x d venue at the current venue yaw (the axis-aligned box of the turned rect)."""
    if int(round(VY[0] / 90.0)) % 2:
        w, d = d, w
    return cx - w / 2.0, cx + w / 2.0, cy - d / 2.0, cy + d / 2.0


def support_ok(clear, cluster, cx, cy, z, w, d):
    """Dense trace grid over the venue and its rail line: every sample on the same district's roof at one height."""
    x0, x1, y0, y1 = venue_rect(cx, cy, w, d)

    def steps(a, b, s):
        out, v = [], a
        while v <= b + 1e-6:
            out.append(v)
            v += s
        return out

    pts = [(gx, gy) for gx in steps(x0 + 75.0, x1 - 75.0, 150.0) for gy in steps(y0 + 75.0, y1 - 75.0, 150.0)]
    rw, rd = x1 - x0, y1 - y0
    nxx = max(2, int(rw / 150.0))
    nyy = max(2, int(rd / 150.0))
    for i in range(nxx + 1):
        pts.append((x0 + 20.0 + (rw - 40.0) * i / nxx, y0 + 20.0))
        pts.append((x0 + 20.0 + (rw - 40.0) * i / nxx, y1 - 20.0))
    for j in range(nyy + 1):
        pts.append((x0 + 20.0, y0 + 20.0 + (rd - 40.0) * j / nyy))
        pts.append((x1 - 20.0, y0 + 20.0 + (rd - 40.0) * j / nyy))
    for (gx, gy) in pts:
        zn, who = roof_at(clear, gx, gy)
        if zn is None or abs(zn - z) > FLAT_TOL or not who.startswith(cluster["prefix"]):
            return False, (gx, gy, zn, who)
    return True, None


DRESS = []      # (label, x, y, z) of every actor, taken once at the start


def snapshot_actors():
    DRESS.clear()
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        cls = a.get_class().get_name()
        if "HLOD" in label or cls.startswith("Landscape") or cls in ("WorldSettings", "WorldDataLayers"):
            continue
        try:
            loc = a.get_actor_location()
        except Exception:  # noqa: BLE001
            continue
        DRESS.append((label, loc.x, loc.y, loc.z))


def dressed_ok(cluster, x0, x1, y0, y1, z):
    """False when another job's actor sits over this box: its roof is already dressed (or planned). Only the host
    district's own actors are allowed."""
    for label, ax, ay, az in DRESS:
        if label.startswith(P) or label.startswith(cluster["prefix"]):
            continue
        if x0 - 100.0 <= ax <= x1 + 100.0 and y0 - 100.0 <= ay <= y1 + 100.0 and z - 50.0 <= az <= z + 400.0:
            return False, f"{label or '(unlabelled)'} at ({ax:.0f},{ay:.0f},{az:.0f})"
    return True, ""


def try_venue(clear, cluster, w, d, tries=TRIES):
    """Search centre-out inside the roof plane for one validated spot. Returns (cx, cy) or None."""
    bb = cluster["bbox"]
    cx0, cx1 = bb[0] + w / 2.0, bb[1] - w / 2.0
    cy0, cy1 = bb[2] + d / 2.0, bb[3] - d / 2.0
    if cx1 < cx0 or cy1 < cy0:
        return None
    mx, my = (bb[0] + bb[1]) / 2.0, (bb[2] + bb[3]) / 2.0
    cands = []
    gx = cx0
    while gx <= cx1 + 1:
        gy = cy0
        while gy <= cy1 + 1:
            cands.append((math.hypot(gx - mx, gy - my), gx, gy))
            gy += 250.0
        gx += 250.0
    cands.sort()
    for _dist, gx, gy in cands[:tries]:
        x0, x1, y0, y1 = venue_rect(gx, gy, w, d)
        if not clear.is_clear(x0, x1, y0, y1, cluster["z"] + 1.0, cluster["z"] + 400.0, margin=MARGIN):
            continue
        ok, _bad = support_ok(clear, cluster, gx, gy, cluster["z"], w, d)
        if not ok:
            continue
        ok, _who = dressed_ok(cluster, x0, x1, y0, y1, cluster["z"])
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
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    snapshot_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    build_materials()
    build_pieces()
    b = Batch()
    clusters = scan(clear)

    venues = 0
    per_theme = {}
    used = set()
    tried = set()
    for cap, need in ((MAX_PER_DISTRICT, MIN_VENUES), (99, MAX_VENUES)):
        for ci, cluster in enumerate(clusters[:MAX_CLUSTERS]):
            if venues >= need or venues >= MAX_VENUES:
                break
            if ci in used or ci in tried:
                continue
            theme = PREFIX_THEME.get(cluster["prefix"], "?")
            if per_theme.get(theme, 0) >= cap:
                continue
            tried.add(ci)
            bb = cluster["bbox"]
            if min(bb[1] - bb[0], bb[3] - bb[2]) < 1100.0:
                continue
            VY[0] = view_yaw((bb[0] + bb[1]) / 2.0, (bb[2] + bb[3]) / 2.0, theme)
            found = None
            for (w, d) in SIZES:
                for (ww, dd) in ((w, d), (d, w)):
                    spot = try_venue(clear, cluster, ww, dd)
                    if spot:
                        found = (spot[0], spot[1], ww, dd)
                        break
                if found:
                    break
            if not found:
                log(f"no validated 13 m+ spot on roof {cluster['label']} at z {cluster['z']:.0f}: skipped")
                continue
            cx, cy, w_used, d_used = found
            x0, x1, y0, y1 = venue_rect(cx, cy, w_used, d_used)
            if not clear.claim(x0, x1, y0, y1, cluster["z"] + 1.0, cluster["z"] + 400.0):
                log(f"roof at ({cx:.0f},{cy:.0f}) could not be claimed: skipped")
                continue
            venues += 1
            name = NAMES[(venues - 1) % len(NAMES)]
            try:
                build_venue(b, cx, cy, cluster["z"], w_used, d_used, venues, name)
            except LayoutError as e:
                log(f"venue {venues} '{name}' plan rejected ({e}): skipped")
                venues -= 1
                continue
            used.add(ci)
            per_theme[theme] = per_theme.get(theme, 0) + 1
            count("venue")
            log(f"venue {venues}: '{name}' ({w_used / 100:.0f} x {d_used / 100:.0f} m) on {cluster['label']} "
                f"roof at ({cx:.0f},{cy:.0f},{cluster['z']:.0f}), {(cluster['z'] - CP.G) / 100:.0f} m over the "
                f"street, {theme}, view yaw {VY[0]:.0f}")

    b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log("districts: " + (", ".join(f"{k} {v}" for k, v in sorted(per_theme.items())) or "none"))
    log(f"venues built: {venues} (job row: 6 to 10 ring 3 buildings); skipped spots not clear: {clear.skipped}")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
