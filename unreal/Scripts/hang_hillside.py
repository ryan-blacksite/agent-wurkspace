"""hang_hillside: Hillside hangout layer (job 280 of the office swarm).

SWARM.md job 280, word for word:
"Hangout layer (add-only): Hillside: lookout lounges, vineyard terrace bars, an infinity pool club with the view"
Label prefix hhlx_, folder City/Hangout/Hillside, needs job 117 (r2_hillside) and 251 (cl_hill_empty) in the PC run order.

Ryan (Dec 13), the utopia rule at the top of SWARM.md: "We need to remember this needs to be utopia. Tons of places
to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas + Miami + bougie Chicago +
Rodeo drive + Hawaii paradise ... all loaded with places to hang out and enjoy the ambiance of that place while
talking to others. This is a virtual world!" Then: "That doesn't mean change a lot ... just add that stuff in
everywhere."

What it builds and where: hangout places only, inside the Hillside district's ten blocks (ring 2 northwest,
E-I x N6-N7, outskirts_plan.DISTRICTS_RING2["hillside"]). Every place is a small outdoor venue on a stone terrace
against a block edge, in the setback band the district buildings keep inside their block line:
- lookout lounge: a view lounge with a bar and lit back-bar, stools, fire-pit seating, dining and high tables, a
  brass telescope at the glass rail, palms and planters, festoon lights and a lit name sign.
- vineyard terrace bar: a tasting bar under a pergola, stools, a wine wall with lit bottles, a high tasting
  table, lounge chairs and vine-trellis rows along the terrace edge.
- infinity pool club: a raised infinity pool whose water runs to the view edge (no coping on that side, a slim
  weir lip and a lit line under it), a swim-up bar with stools in the water, a deck bar, loungers, cabanas,
  umbrellas, palms, festoon lights over the water.
- terrace / garden lounge: a bar, pergola shade, fire-pit or garden seating, tables, planting and lights.
Each place stands on its own plinth from the lowest ground under it (stone retaining wall with a cap course and
piers on the downhill faces, as the Hillside district does), so nothing floats or is buried. Each block gets one
place, matched to what job 117 built there (a lookout lounge by the lookout, a vine bar by the vineyard, a pool
club by the villas, a garden lounge by the park), up to 10 places.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with hhlx_, and nothing else. It never
  moves, hides or deletes anything it did not make. Removes: nothing.
- Every footprint is checked with city_clear.Clearance (own prefix hhlx_) before it is placed and claimed after.
  Anything not clear is skipped and logged. The plinth stays at least 3 m inside the block line, so ring-2
  sidewalks, kerbs, crossings and building doors stay clear.
- Meshes are generated at run time from raw triangles (MD below, the city_rooftops.py / hang_rooftops.py way):
  no engine cubes. Materials are existing project assets, reused, none created. Palms and shrubs are the
  project's own SM_ext_palm / SM_ext_shrub.
- No people, no real brands; invented names only. No final pass (Ryan's hold).
- Roof venues (the hangout rule's 12 m x 12 m flat free roof, 15 m up): the district has none that passes; the
  run probes the highest roof and logs why, and every place instead has a glass-rail view edge.

Photoreal pass (pass_hang_hillside, same prefix and folder, no placement changes except the sign
lettering noted below): turned-venue planter shrubs now offset in the venue's world frame (they sat
beside the planter, floating, on north/south/west edges); pool water starts 0.5 cm over the floor
instead of coplanar with it; the pool liner stops 1 cm under the wall top; the cap ring overlaps 1 cm
into the plinth instead of meeting it face to face; sign posts run 4 cm into the panel; bottles sit on
the shelf tops; sign lettering moved to the panel's optical centre (+16 cm, still on the panel).

Run in the live editor (PC session only, after job 117 and 251):
    py "Scripts/hang_hillside.py"
Log: hang_hillside.txt next to this script.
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

P = "hhlx_"
FOLDER = "City/Hangout/Hillside"
ASSETS = "/Game/City/Hangout/Hillside"

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

RIM = 100.0             # the plinth runs this far past the venue on every side (cm)
Z_STEP = 20.0           # plinth top sits this far above the highest ground under it
PLINTH_BELOW = 100.0    # plinth starts this far under the lowest ground, so nothing floats
SLOPE_MAX = 1200.0      # ground spread under a venue (2x OP.SLOPE_BUILD, the Hillside district's own limit)
SLOPE_POOL = 1800.0     # the pool club terraces harder: a tall stone podium is its look
MAX_LIGHTS = 30        # shadowless point lights for the whole job
MAX_VENUES = 10        # one per Hillside block; the hangout rule's 6 to 12
SEED = 28013

PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"

# Existing materials only, first choice first. Every path below exists under unreal/Content on this branch
# (RULES checklist item 8); a key with nothing loadable stops the run before anything is destroyed.
MATS = {
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stone_dark": ["/Game/City/Plazas/M_PLZ_StoneDark", "/Game/City/Plazas/M_PLZ_Stone"],
    "white": ["/Game/City/Plazas/M_PLZ_White"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "dark_metal": ["/Game/City/Plazas/M_PLZ_DarkMetal", "/Game/City/Storefronts/M_SF_BlackMetal"],
    "black_metal": ["/Game/City/Storefronts/M_SF_BlackMetal", "/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/Plazas/M_PLZ_Steel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold", "/Game/City/Plazas/M_PLZ_Steel"],
    "glass": ["/Game/City/Storefronts/MI/MI_SF_Glass", "/Game/City/Storefronts/M_SF_Glass"],
    "water": ["/Game/City/Plazas/M_PLZ_Water"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow", "/Game/City/Plazas/M_PLZ_Glow"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm", "/Game/City/StreetLife/M_Lifex_LampGlow"],
    "ember": ["/Game/City/StreetLife/M_Lifex_Candle", "/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_LeafA", "/Game/City/StreetLife/M_Lifex_Leaf"],
    "bark": ["/Game/City/StreetLife/M_Lifex_Bark"],
    "fabric": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "slate": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "wire": ["/Game/City/StreetLife/M_Lifex_Wire"],
    "lawn": ["/Game/City/RealBuildings/M_RBT_Lawn"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite", "/Game/City/Plazas/M_PLZ_Stone"],
}

M = {}
LOG = []
COUNT = {}
LIGHTS = [0]


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log(f"material {key}: first choice missing, using {path}")
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
NO_SHADOW_MATS = ("glass", "water", "glow", "bulb", "ember")


def ism_actor(label, sm, mat_list, transforms, no_shadow=False):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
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
    try:
        comp.set_editor_property("cast_shadow", not no_shadow)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {label}: cast_shadow not set ({e})")
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    for _m in comp.get_materials():                                   # flag ISM use, or Map Check warns
        if _m is not None:
            try:
                mel.set_base_material_usage(_m.get_base_material(),
                                            unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log(f"  note: ISM usage not flagged on {_m.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (part key, mesh, material key), then makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0,
             no_shadow=False):
        self.q.setdefault((key, sm, mat, no_shadow), []).append(
            xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def box(self, key, mk, x, y, zc, sx, sy, sz, yaw=0.0, no_shadow=False):
        """A chamfered unit box scaled to sx x sy x sz, centred at x, y, zc."""
        if min(sx, sy, sz) < 0.5:
            return
        self.mesh(key, U["box"], M[mk], x, y, zc, yaw, sx / 100.0, sy / 100.0, sz / 100.0, no_shadow=no_shadow)

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)

    def flush(self):
        n = 0
        for (key, sm, mat, no_shadow), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][3])):
            mk = next((k for k, v in M.items() if v is mat), "")
            ism_actor(f"{key}_{mk}" if mk else key, sm, [mat], ts, no_shadow)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        self.q = {}


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw, n=4):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no ground."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


# ------------------------------------------------------------------ raw mesh data (city_rooftops.py / hang_rooftops.py machinery, copied)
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
    """Raw mesh data. Each triangle keeps how it should face: ("away", point) for convex parts, ("out"/"in", axis
    point) for walls of round parts round a vertical axis, ("dir", vector) for flat faces. build() turns every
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
                mode = "away" if mode == "out" else mode   # only yaw keeps an axis vertical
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
        """A smooth round wall through prof [(z, r)] bottom to top; top/bottom caps on request."""
        rows = []
        for (z, r) in prof:
            rows.append([self._vert((cx + r * math.cos(2 * math.pi * j / n),
                                     cy + r * math.sin(2 * math.pi * j / n), z),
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
                       (cx + ro * c1, cy + ro * s1, z1), (cx + ri * c1, cy + ri * s1, z1)],
                      ("dir", (0.0, 0.0, 1.0)))
            self.quad([(cx + ri * c0, cy + ri * s0, z0), (cx + ro * c0, cy + ro * s0, z0),
                       (cx + ro * c1, cy + ro * s1, z0), (cx + ri * c1, cy + ri * s1, z0)],
                      ("dir", (0.0, 0.0, -1.0)))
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
U = {}
PARTS = {}
FLIP = True


def mesh_asset(name, md):
    """A static mesh asset ASSETS/name from an MD (city_rooftops.mesh_asset, with MD's facing rule)."""
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if sm is None:
        tools = unreal.AssetToolsHelpers.get_asset_tools()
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
    """The cached SM_Hhlx_<Key> asset for a part key."""
    name = "SM_Hhlx_" + "".join(w.capitalize() for w in key.split("_"))
    if name not in MESHES:
        MESHES[name] = mesh_asset(name, md)
    return MESHES[name]


def unit_meshes():
    """The two shared unit primitives every structural piece is an instance of: a chamfered 1 m box and a 1 m
    round column (radius 50, axis z), both centred on the origin."""
    U["box"] = mesh_of("unit_box", MD().box(-50, 50, -50, 50, -50, 50, 1.2))
    U["cyl"] = mesh_of("unit_cyl", MD().cyl(0.0, 0.0, -50.0, 50.0, 50.0, 24, top=True, bottom=True))


# ------------------------------------------------------------------ furniture meshes (base z 0, centred, seating faces +x)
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
    return [("chair_frame", frame, "black_metal"), ("chair_steel", steel, "steel"),
            ("chair_fabric", fabric, "slate")]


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
    return [("stool_metal", metal, "black_metal"), ("stool_seat", seat, "fabric"),
            ("stool_back", back, "black_metal")]


def m_high_table():
    top = MD().cyl(0.0, 0.0, 100, 106, 45, 28)
    stem = MD().cyl(0.0, 0.0, 6, 100, 5, 16).cyl(0.0, 0.0, 0, 6, 22, 24)
    return [("htable_top", top, "white"), ("htable_stem", stem, "black_metal")]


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
    return [(f"back_frame{int(ln)}", frame, "black_metal"), (f"back_shelf{int(ln)}", shelves, "stone_dark"),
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
            (f"perg_slat{int(span_x)}x{int(span_y)}", slats, "stone_dark")]


def m_umbrella():
    base = MD().cyl(0.0, 0.0, 0, 10, 27, 24)
    pole = MD().cyl(0.0, 0.0, 8, 240, 3.2, 12)
    canopy = MD().lathe(0.0, 0.0, [(230.0, 176.0), (242.0, 122.0), (252.0, 62.0), (260.0, 10.0)], 12, top=True)
    canopy.cyl(0.0, 0.0, 258, 270, 2.2, 8)
    return [("umb_base", base, "stone_dark"), ("umb_pole", pole, "steel"), ("umb_canopy", canopy, "fabric")]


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
    bowl = MD().lathe(0.0, 0.0, [(0.0, 32.0), (8.0, 36.0), (30.0, 52.0), (40.0, 58.0)], 28, top=False,
                      bottom=True)
    rim = MD().tube(0.0, 0.0, 38, 44, 62, 55, 28)
    coals = MD().cyl(0.0, 0.0, 18, 34, 54, 24)
    logs = MD()
    for a in (15.0, 75.0, 135.0):
        r = math.radians(a)
        logs.bar((-34 * math.cos(r), -34 * math.sin(r), 36.0), (34 * math.cos(r), 34 * math.sin(r), 38.0), 9.0)
    flame = MD().lathe(0.0, 0.0, [(34.0, 24.0), (46.0, 15.0), (62.0, 7.0), (78.0, 1.5)], 16, top=False)
    return [("fire_bowl", bowl, "black_metal"), ("fire_rim", rim, "brass"), ("fire_coal", coals, "ember"),
            ("fire_logs", logs, "stone_dark"), ("fire_flame", flame, "glow")]


def m_lounger():
    frame = MD()
    frame.box(-92, 92, -32, 32, 22, 30, 1.2)
    for sx in (-78.0, 78.0):
        for sy in (-26.0, 26.0):
            frame.box(sx - 4, sx + 4, sy - 4, sy + 4, 0, 22, 0.6)
    fabric = MD()
    fabric.box(-90, 90, -29, 29, 30, 39, 2.5)
    fabric.add(tilted_box(58, 54, 9), (-66, 0, 54), pitch=-32.0)
    fabric.box(-88, -62, -17, 17, 39, 47, 2.5)
    return [("lounge_frame", frame, "white"), ("lounge_fabric", fabric, "fabric")]


def m_cabana():
    posts = MD()
    for sx in (-112.0, 112.0):
        for sy in (-86.0, 86.0):
            posts.box(sx - 4, sx + 4, sy - 4, sy + 4, 0, 232, 0.8)
    roof = MD().box(-128, 128, -102, 102, 232, 240, 3.0)
    curtains = MD()
    curtains.box(-114, -110, -86, 86, 24, 230, 0.5)
    curtains.box(-114, 40, 82, 86, 24, 230, 0.5)
    bed = MD()
    bed.box(-98, 98, -72, 72, 18, 30, 1.5)
    matt = MD().box(-94, 94, -68, 68, 30, 43, 3.0)
    matt.box(-92, -58, -30, -4, 43, 52, 2.5)
    matt.box(-92, -58, 4, 30, 43, 52, 2.5)
    return [("cab_post", posts, "black_metal"), ("cab_roof", roof, "fabric"),
            ("cab_curtain", curtains, "slate"), ("cab_bed", bed, "white"), ("cab_matt", matt, "fabric")]


def m_bench(ln=200):
    top = MD().box(-20, 20, -ln / 2, ln / 2, 42, 49, 1.5)
    legs = MD()
    for sy in (-1.0, 1.0):
        legs.box(-16, 16, sy * (ln / 2 - 22) - 7, sy * (ln / 2 - 22) + 7, 0, 42, 1.0)
    return [("bench_top", top, "stone"), ("bench_leg", legs, "black_metal")]


def m_sign_panel(ln):
    return [(f"sign{int(ln)}", MD().box(-3, 3, -ln / 2, ln / 2, -32, 64, 0.8), "dark_metal")]


def m_festoon_pole():
    return [("fpole", MD().cyl(0.0, 0.0, 0, 6, 16, 16).cyl(0.0, 0.0, 6, 312, 3.6, 12)
            .cyl(0.0, 0.0, 306, 318, 6, 12), "black_metal")]


def m_bulb():
    bulb = MD().lathe(0.0, 0.0, [(0.0, 1.2), (3.0, 4.4), (7.0, 4.8), (11.0, 2.6), (13.0, 1.2)], 10, top=False)
    return [("bulb", bulb, "glow")]


def m_telescope():
    base = MD().cyl(0.0, 0.0, 0, 8, 26, 24)
    post = MD().cyl(0.0, 0.0, 8, 128, 4.0, 16)
    yoke = MD().box(-8, 8, -8, 8, 128, 148, 1.0)
    tube = MD()
    tube.add(MD().cyl(0.0, 0.0, -62, 62, 11, 20), (0.0, 0.0, 138.0), pitch=58.0)
    tube.add(MD().cyl(0.0, 0.0, 62, 84, 13, 20), (0.0, 0.0, 138.0), pitch=58.0)
    return [("tel_base", base, "black_metal"), ("tel_post", post, "black_metal"),
            ("tel_yoke", yoke, "black_metal"), ("tel_tube", tube, "brass")]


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
    return [(f"deck_pave{int(w)}x{int(d)}", pave, "stone"), (f"deck_bord{int(w)}x{int(d)}", border, "stone_dark")]


def m_rail(w, d, gap_side=None, gap=320.0, gap_off=0.0):
    """Glass rail round a w x d deck, inset 12 cm: posts, glass panes, shoe and top rail. gap_side (0 south,
    1 east, 2 north, 3 west) leaves a gate of `gap` cm centred gap_off cm along that side."""
    inset = 12.0
    hw, hd = w / 2 - inset, d / 2 - inset
    corners = [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]
    runs = []
    for k in range(4):
        p0, p1 = corners[k], corners[(k + 1) % 4]
        if gap_side == k:
            ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            t0 = max(0.04, min(0.96, 0.5 + (gap_off - gap / 2.0) / ln))
            t1 = max(0.04, min(0.96, 0.5 + (gap_off + gap / 2.0) / ln))
            if t1 - t0 > 0.02:
                q0 = (p0[0] + (p1[0] - p0[0]) * t0, p0[1] + (p1[1] - p0[1]) * t0)
                q1 = (p0[0] + (p1[0] - p0[0]) * t1, p0[1] + (p1[1] - p0[1]) * t1)
                runs.append((p0, q0))
                runs.append((q1, p1))
                continue
        runs.append((p0, p1))
    posts, shoe, top_rail, glass = MD(), MD(), MD(), MD()
    placed_posts = set()
    for p0, p1 in runs:
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(2, int(round(ln / 145.0)) + 1)
        allpts = [(p0[0] + (p1[0] - p0[0]) * i / (n - 1), p0[1] + (p1[1] - p0[1]) * i / (n - 1))
                  for i in range(n)]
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
    tag = f"{int(w)}x{int(d)}g{gap_side}{int(gap_off)}"
    return [(f"rail_post{tag}", posts, "black_metal"), (f"rail_glass{tag}", glass, "glass"),
            (f"rail_shoe{tag}", shoe, "black_metal"), (f"rail_top{tag}", top_rail, "steel")]


def m_pool_inf(w=950, d=520):
    """Infinity pool: walls and coping on three sides, water running to the east (+x) edge over a slim weir lip
    with a lit line under it (no coping on the view side)."""
    t = 26.0
    walls = MD()
    walls.box(-w / 2, w / 2, -d / 2, -d / 2 + t, 0, 42, 1.5)
    walls.box(-w / 2, w / 2, d / 2 - t, d / 2, 0, 42, 1.5)
    walls.box(-w / 2, -w / 2 + t, -d / 2 + t, d / 2 - t, 0, 42, 1.5)
    walls.box(w / 2 - t, w / 2, -d / 2 + t, d / 2 - t, 0, 30, 1.5)      # east wall: 4 cm under the water top
    inner = MD()
    it = 3.0
    inner.box(-w / 2 + t, w / 2 - t, -d / 2 + t, -d / 2 + t + it, 0, 41.0, 0.3)
    inner.box(-w / 2 + t, w / 2 - t, d / 2 - t - it, d / 2 - t, 0, 41.0, 0.3)
    inner.box(-w / 2 + t, -w / 2 + t + it, -d / 2 + t, d / 2 - t, 0, 41.0, 0.3)
    coping = MD()
    cw = 40.0
    coping.box(-w / 2 - 6, w / 2 + 6, -d / 2 - 6, -d / 2 - 6 + cw, 42, 49, 1.2)
    coping.box(-w / 2 - 6, w / 2 + 6, d / 2 + 6 - cw, d / 2 + 6, 42, 49, 1.2)
    coping.box(-w / 2 - 6, -w / 2 - 6 + cw, -d / 2 + cw, d / 2 - cw, 42, 49, 1.2)
    water = MD().box(-w / 2 + t + it, w / 2 - 8, -d / 2 + t + it, d / 2 - t - it, 4.5, 34, 0.5)
    floor = MD().box(-w / 2 + t + it, w / 2 - t, -d / 2 + t + it, d / 2 - t - it, 0, 4, 0.3)
    weir = MD().box(w / 2 - 8, w / 2 + 2, -d / 2 - 6, d / 2 + 6, 26, 31, 0.8)
    lit = MD().box(w / 2 + 2, w / 2 + 6, -d / 2 + 10, d / 2 - 10, 27, 29, 0.4)
    return [("inf_wall", walls, "stone"), ("inf_inner", inner, "concrete"), ("inf_cope", coping, "stone"),
            ("inf_water", water, "water"), ("inf_floor", floor, "concrete"), ("inf_weir", weir, "stone"),
            ("inf_lit", lit, "glow")]


def build_pieces():
    """Every piece's meshes, as {piece: [(part key, mesh, material key)]}; bottle parts carry no material here."""
    unit_meshes()
    specs = {
        "sofa": m_sofa(), "lounge_chair": m_lounge_chair(), "coffee_table": m_coffee_table(),
        "side_table": m_side_table(), "dining_table": m_dining_table(), "dining_chair": m_dining_chair(),
        "stool": m_stool(), "high_table": m_high_table(), "umbrella": m_umbrella(),
        "planter_long": m_planter_long(), "planter_box": m_planter_box(), "fire_pit": m_fire_pit(),
        "lounger": m_lounger(), "cabana": m_cabana(), "bench": m_bench(), "festoon_pole": m_festoon_pole(),
        "bulb": m_bulb(), "telescope": m_telescope(), "inf_pool": m_pool_inf(),
        "cypress": [("cypress_leaf", MD().lathe(0.0, 0.0, [(0.0, 34.0), (18.0, 30.0), (55.0, 18.0),
                                                          (82.0, 8.0), (100.0, 0.5)], 12, top=True,
                                                bottom=True), "leaf"),
                    ("cypress_trunk", MD().cyl(0.0, 0.0, 0.0, 14.0, 5.0, 10), "bark")],
    }
    for ln in (400.0, 600.0):
        specs[f"bar{int(ln)}"] = m_bar_counter(ln)
        specs[f"backbar{int(ln)}"] = m_back_bar(ln)
    for (sx, sy) in ((900.0, 360.0), (700.0, 520.0)):
        specs[f"pergola{int(sx)}x{int(sy)}"] = m_pergola(sy, sx)
    for ln in (420.0, 600.0):
        specs[f"sign{int(ln)}"] = m_sign_panel(ln)
    specs["bottle"] = m_bottle()
    for piece, parts in specs.items():
        PARTS[piece] = []
        for key, md, mk in parts:
            sm = mesh_of(key, md)
            PARTS[piece].append((key, sm, mk))
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))


def place(b, piece, x, y, z, yaw=0.0, s=1.0):
    """Queue every part of a piece at (x, y, z) with the piece's yaw."""
    for key, sm, mk in PARTS[piece]:
        b.mesh(key, sm, M[mk] if mk else None, x, y, z, yaw, s,
               no_shadow=(mk in NO_SHADOW_MATS if mk else False))
    bump(piece)


BOTTLE_MATS = ("bulb", "leaf", "glass")
BOTTLE_BASE_LIFT = 0.1    # bottles sit on the shelf top, not 0.5 cm above it


def bottles(v, lx, ly, piece_yaw, ln, shelf_top, rng):
    """A row of lit bottles on one back-bar shelf. shelf_top is the shelf's top z over the deck."""
    sm = PARTS["bottle"][0][1]
    wx, wy = v.world(lx, ly)
    wyaw = v.yaw + piece_yaw
    n = max(4, int(ln // 55))
    for i in range(n):
        lyy = -ln / 2 + 40 + (ln - 80) * (i + 0.5) / n + rng.uniform(-6, 6)
        bx, by = rel(wx, wy, wyaw, 2.0, lyy)
        mk = BOTTLE_MATS[rng.randrange(3)]
        v.b.mesh("bottle", sm, M[mk], bx, by, v.z0 + shelf_top + BOTTLE_BASE_LIFT, wyaw,
                 rng.uniform(0.9, 1.1), no_shadow=True)
        bump("bottle")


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
        bump("light")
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
        a.set_folder_path(FOLDER + "/Signs")
        bump("sign_text")
    except Exception as e:  # noqa: BLE001
        log(f"text {label} not made: {e}")


# ------------------------------------------------------------------ the venue frame
class Venue:
    """One hangout place on its own terrace. Local frame: +x is the view/front, +y is left, z world."""

    def __init__(self, b, site, dep, wid, kind, idx, name):
        self.b = b
        self.cx, self.cy = site["cx"], site["cy"]
        self.base, self.mn = site["base"], site["mn"]
        self.dep, self.wid = dep, wid
        self.yaw = site["yaw"]
        self.z0 = self.base + 5.5
        self.kind, self.idx, self.name = kind, idx, name
        self.rng = random.Random(SEED + idx * 97)

    def world(self, lx, ly):
        return rel(self.cx, self.cy, self.yaw, lx, ly)

    def put(self, piece, lx, ly, yaw=0.0, s=1.0, z=None):
        x, y = self.world(lx, ly)
        place(self.b, piece, x, y, self.z0 if z is None else z, self.yaw + yaw, s)

    def box(self, key, mk, lx, ly, z0, z1, sx, sy, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.box(key, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw)

    def rod(self, key, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0):
        x, y = self.world(lx, ly)
        self.b.mesh(key, U["cyl"], M[mk], x, y, zc, self.yaw + yaw, r / 50.0, r / 50.0, length / 100.0,
                    pitch=pitch)

    def light(self, label, lx, ly, zc, cd, radius, rgb_temp=2700.0):
        x, y = self.world(lx, ly)
        point_light(label, x, y, zc, cd, radius, rgb_temp)

    def sign(self, text, lx, ly, zc, face_yaw, size=48.0, panel_ln=420.0):
        """A lit name on a dark panel standing on two posts; face_yaw is the panel's facing in the venue frame."""
        half = panel_ln / 2.0 - 40.0
        for oy in (-half, half):
            px, py = rel(lx, ly, face_yaw, 0.0, oy)
            self.box("sign_post", "dark_metal", px, py, self.z0, zc - 28.0, 12.0, 12.0)
        self.put(f"sign{int(panel_ln)}", lx, ly, face_yaw, z=zc)
        wx, wy = self.world(lx, ly)
        fyaw = self.yaw + face_yaw
        fx, fy = math.cos(math.radians(fyaw)), math.sin(math.radians(fyaw))
        spawn_text(f"sign_{self.kind}_{self.idx}", text, wx + fx * 8.0, wy + fy * 8.0, zc + 16.0, fyaw,
                   size)

    def palm(self, lx, ly, z, s=0.55):
        x, y = self.world(lx, ly)
        if PALM_OK[0]:
            self.b.mesh("palm", PALM_MESH[0], None, x, y, z, self.rng.uniform(0, 360), s)
            bump("palm")

    def shrub(self, lx, ly, z, s=0.5):
        x, y = self.world(lx, ly)
        if SHRUB_OK[0]:
            self.b.mesh("shrub", SHRUB_MESH[0], None, x, y, z, self.rng.uniform(0, 360), s)
            bump("shrub")

    def festoon(self, pts, z_top=312.0):
        """Poles at pts (local) and sagging lit wires between consecutive points (a repeated point closes the
        loop and places no second pole)."""
        seen = set()
        for (lx, ly) in pts:
            key = (round(lx), round(ly))
            if key in seen:
                continue
            seen.add(key)
            self.put("festoon_pole", lx, ly)
        wires = MD()
        for (p0, p1) in zip(pts[:-1], pts[1:]):
            a = (p0[0], p0[1], z_top)
            c = (p1[0], p1[1], z_top)
            steps = max(4, int(math.hypot(c[0] - a[0], c[1] - a[1]) / 60.0))
            prev = a
            for i in range(1, steps + 1):
                t = i / float(steps)
                p = (a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t,
                     a[2] + (c[2] - a[2]) * t - 55.0 * 4.0 * t * (1.0 - t))
                wires.bar(prev, p, 1.1)
                if i < steps:
                    wx, wy = self.world(p[0], p[1])
                    self.b.mesh("festoon_bulb", PARTS["bulb"][0][1], M["bulb"], wx, wy, self.z0 + p[2] - 13.0,
                                0.0, no_shadow=True)
                    bump("bulb")
                prev = p
        if wires.t:
            key = f"wire{self.idx}"
            sm = mesh_asset("SM_Hhlx_Wire%d" % self.idx, wires)
            MESHES["SM_Hhlx_Wire%d" % self.idx] = sm
            self.b.mesh(key, sm, M["wire"], self.cx, self.cy, self.z0, self.yaw, no_shadow=True)
            bump("wire_run")


PALM_MESH = [None]
SHRUB_MESH = [None]
PALM_OK = [False]
SHRUB_OK = [False]


# ------------------------------------------------------------------ venue shell
def build_shell(v, gap_side=1, gap_off=0.0):
    """The stone terrace (retaining plinth, cap ring, piers), the paver deck and the glass rail with a gate."""
    hx, hy = (v.dep + 2 * RIM) / 2.0, (v.wid + 2 * RIM) / 2.0
    v.box("plinth", "stone", 0.0, 0.0, v.mn - PLINTH_BELOW, v.base - 6.0, 2 * hx, 2 * hy)
    # cap ring, outside the deck: four strips, butted
    ox, oy = hx + 8.0, hy + 8.0
    v.box("plinth_cap_n", "granite", 0.0, (v.wid / 2.0 + oy) / 2.0, v.base - 7.0, v.base + 0.5,
          2 * ox, oy - v.wid / 2.0)
    v.box("plinth_cap_s", "granite", 0.0, -(v.wid / 2.0 + oy) / 2.0, v.base - 7.0, v.base + 0.5,
          2 * ox, oy - v.wid / 2.0)
    v.box("plinth_cap_e", "granite", (v.dep / 2.0 + ox) / 2.0, 0.0, v.base - 7.0, v.base + 0.5,
          ox - v.dep / 2.0, v.wid)
    v.box("plinth_cap_w", "granite", -(v.dep / 2.0 + ox) / 2.0, 0.0, v.base - 7.0, v.base + 0.5,
          ox - v.dep / 2.0, v.wid)
    # piers on every face of the retaining wall
    for side in range(4):
        if side in (0, 2):
            yy = hy if side == 0 else -hy
            ln = 2 * hx
            n = max(2, int(ln / 450))
            for i in range(n):
                v.box("plinth_pier", "stone_dark", -hx + ln * (i + 0.5) / n, yy,
                      v.mn - PLINTH_BELOW, v.base - 6.0, 35.0, 20.0)
        else:
            xx = hx if side == 3 else -hx
            ln = 2 * hy
            n = max(2, int(ln / 450))
            for i in range(n):
                v.box("plinth_pier", "stone_dark", xx, -hy + ln * (i + 0.5) / n,
                      v.mn - PLINTH_BELOW, v.base - 6.0, 20.0, 35.0)
    for key, md, mk in m_deck(v.dep, v.wid):
        sm = mesh_of(key, md)
        x, y = v.world(0.0, 0.0)
        v.b.mesh(key, sm, M[mk], x, y, v.base + 0.5, v.yaw, no_shadow=(mk in NO_SHADOW_MATS))
    bump("deck")
    for key, md, mk in m_rail(v.dep, v.wid, gap_side, 320.0, gap_off):
        sm = mesh_of(key, md)
        x, y = v.world(0.0, 0.0)
        v.b.mesh(key, sm, M[mk], x, y, v.z0, v.yaw, no_shadow=(mk in NO_SHADOW_MATS))
    bump("rail")


def planter_row(v, lx0, ly0, lx1, ly1, n):
    """Long planters from (lx0, ly0) to (lx1, ly1) (axis-aligned runs) with shrubs on the soil."""
    dx, dy = lx1 - lx0, ly1 - ly0
    for i in range(n):
        t = (i + 0.5) / n
        x, y = lx0 + dx * t, ly0 + dy * t
        yaw = 0.0 if abs(dy) < 1 else 90.0
        v.put("planter_long", x, y, yaw)
        ln = math.hypot(dx, dy) / n
        for k in range(3):
            off = -ln / 2 + 40 + (ln - 80) * (k + 0.5) / 3
            wx, wy = v.world(x, y)
            sx, sy = rel(wx, wy, v.yaw + yaw, off, 0.0)
            if SHRUB_OK[0]:
                v.b.mesh("shrub", SHRUB_MESH[0], None, sx, sy, v.z0 + 54.0, 0.0,
                         v.rng.uniform(0.42, 0.55))
                bump("shrub")


def vine_row(v, lx, ly, ln, n_posts=5):
    """A trellis row along local x: dark posts, two wires and leaf clusters (the project's shrub mesh)."""
    for k in range(n_posts):
        px = -ln / 2 + ln * k / (n_posts - 1.0)
        v.box("vine_post", "black_metal", lx + px, ly, v.z0, v.z0 + 190.0, 10.0, 10.0)
    v.rod("vine_wire", "wire", lx, ly, v.z0 + 150.0, ln, 1.6, pitch=90.0)
    v.rod("vine_wire", "wire", lx, ly, v.z0 + 185.0, ln, 1.6, pitch=90.0)
    n = int(ln / 90.0)
    for k in range(n):
        px = -ln / 2 + (k + 0.5) * ln / n
        wx, wy = v.world(lx + px, ly)
        if SHRUB_OK[0]:
            v.b.mesh("shrub", SHRUB_MESH[0], None, wx, wy, v.z0 + v.rng.uniform(90.0, 150.0),
                     v.rng.uniform(0, 360), v.rng.uniform(0.32, 0.45))
            bump("shrub")
    bump("vine row")


# ------------------------------------------------------------------ venue kinds
def build_lookout(v, name):
    """A lookout lounge: bar and lit back-bar west, fire-pit seating centre, telescope at the view rail."""
    build_shell(v, gap_side=0, gap_off=300.0)
    w, d = v.dep, v.wid
    rng = v.rng
    # bar along the west side, front +x
    v.put("backbar600", -w / 2 + 75, 0.0)
    v.put("bar600", -w / 2 + 215, 0.0)
    for ly in (-130.0, 0.0, 130.0):
        v.put("stool", -w / 2 + 345, ly, 180.0)
    for sz in (62.0, 112.0, 162.0):
        bottles(v, -w / 2 + 75, 0.0, 0.0, 600.0, sz, rng)
    v.put("pergola900x360", -w / 2 + 300, 0.0, 90.0)
    v.sign(name, -w / 2 + 90.0, -500.0, v.z0 + 240.0, 0.0, size=46.0, panel_ln=420.0)
    # fire-pit lounge
    v.put("fire_pit", 180.0, 0.0)
    v.put("sofa", -100.0, 0.0, 0.0)
    v.put("coffee_table", 20.0, 0.0)
    v.put("lounge_chair", 300.0, 170.0, 180.0)
    v.put("lounge_chair", 300.0, -170.0, 180.0)
    v.put("side_table", 20.0, 210.0)
    v.put("side_table", 180.0, -210.0)
    # bench and telescopes at the view edge
    v.put("bench", w / 2 - 120, 0.0)
    for ly in (-380.0, 380.0):
        v.put("telescope", w / 2 - 130, ly, 20.0 if ly > 0 else -20.0)
    # dining and high table
    v.put("dining_table", 300.0, 430.0)
    for a in (40.0, 140.0, 220.0, 320.0):
        chx, chy = rel(300.0, 430.0, 0.0, 108 * math.cos(math.radians(a)),
                       108 * math.sin(math.radians(a)))
        v.put("dining_chair", chx, chy, a + 180.0)
    v.put("high_table", 350.0, -400.0)
    v.put("stool", 350.0, -280.0, 270.0)
    v.put("stool", 350.0, -520.0, 90.0)
    # planting and festoon lights
    planter_row(v, -400.0, d / 2 - 80.0, 500.0, d / 2 - 80.0, 3)
    planter_row(v, -400.0, -d / 2 + 80.0, 500.0, -d / 2 + 80.0, 3)
    for (px, py) in ((-500.0, d / 2 - 80.0), (-500.0, -d / 2 + 80.0)):
        v.put("planter_box", px, py)
        v.palm(px, py, v.z0 + 52.0, 0.5)
    v.festoon([(-270.0, -d / 2 + 290.0), (-270.0, d / 2 - 290.0), (450.0, d / 2 - 290.0),
               (450.0, -d / 2 + 290.0), (-270.0, -d / 2 + 290.0)])
    v.light(f"lookout_bar{v.idx}", -w / 2 + 360, 0.0, v.z0 + 245.0, 90.0, 900.0)
    v.light(f"lookout_fire{v.idx}", 180.0, 0.0, v.z0 + 120.0, 65.0, 750.0, 2200.0)
    v.light(f"lookout_deck{v.idx}", 420.0, -300.0, v.z0 + 260.0, 45.0, 900.0)


def build_vineyard(v, name):
    """A vineyard terrace bar: tasting bar and wine wall, pergola, high table, lounge chairs, vine rows."""
    build_shell(v, gap_side=1, gap_off=400.0)
    w, d = v.dep, v.wid
    rng = v.rng
    # bar along the north edge, front -y
    v.put("backbar400", 0.0, d / 2 - 75, 270.0)
    v.put("bar400", 0.0, d / 2 - 215, 270.0)
    for lx in (-130.0, 0.0, 130.0):
        v.put("stool", lx, d / 2 - 345, 90.0)
    for sz in (62.0, 112.0, 162.0):
        bottles(v, 0.0, d / 2 - 75, 270.0, 400.0, sz, rng)
    # pergola shade over the tasting tables
    v.put("pergola700x520", -100.0, -150.0)
    v.put("high_table", 300.0, 0.0)
    for ly in (-150.0, 0.0, 150.0):
        v.put("stool", 180.0, ly, 0.0)
    # lounge pair
    v.put("lounge_chair", -430.0, -320.0, 0.0)
    v.put("side_table", -300.0, -320.0)
    # wine wall on the west rail with bottles, stools in front
    v.put("backbar400", -w / 2 + 75, 0.0, 0.0)
    for sz in (62.0, 112.0, 162.0):
        bottles(v, -w / 2 + 75, 0.0, 0.0, 400.0, sz, rng)
    v.put("stool", -w / 2 + 205, -120.0, 180.0)
    v.put("stool", -w / 2 + 205, 120.0, 180.0)
    # vine rows along the south terrace
    vine_row(v, 0.0, -d / 2 + 200.0, w - 200.0, n_posts=4)
    vine_row(v, 0.0, -d / 2 + 320.0, w - 200.0, n_posts=4)
    # planting and the name sign
    for ly in (-700.0, 700.0):
        v.put("planter_box", 470.0, ly)
        v.palm(470.0, ly, v.z0 + 52.0, 0.5)
    planter_row(v, w / 2 - 105.0, -300.0, w / 2 - 105.0, 300.0, 2)
    v.sign(name, -w / 2 + 40.0, -500.0, v.z0 + 240.0, 0.0, size=44.0, panel_ln=420.0)
    v.festoon([(-400.0, -d / 2 + 300.0), (400.0, -d / 2 + 300.0)])
    v.light(f"vine_bar{v.idx}", 0.0, d / 2 - 330.0, v.z0 + 240.0, 85.0, 850.0)
    v.light(f"vine_wall{v.idx}", -w / 2 + 260.0, 0.0, v.z0 + 220.0, 55.0, 700.0)
    v.light(f"vine_lounge{v.idx}", -350.0, -230.0, v.z0 + 200.0, 40.0, 650.0)


def build_pool(v, name):
    """The infinity pool club: pool at the view edge, swim-up bar, deck bar, loungers, cabanas, umbrellas."""
    build_shell(v, gap_side=0, gap_off=0.0)
    w, d = v.dep, v.wid
    rng = v.rng
    # the pool, its infinity edge toward +x (the view)
    v.put("inf_pool", 100.0, 100.0)
    # swim-up bar in the pool's west end, stools in the water (on the pool floor, z0 + 4)
    v.put("bar400", -250.0, 100.0)
    for ly in (-40.0, 100.0, 240.0):
        v.put("stool", -140.0, ly, 180.0, z=v.z0 + 4.0)
    # deck bar along the north rail, front -y
    v.put("backbar600", 300.0, d / 2 - 80.0, 270.0)
    v.put("bar600", 300.0, d / 2 - 215.0, 270.0)
    for lx in (170.0, 300.0, 430.0):
        v.put("stool", lx, d / 2 - 345.0, 90.0)
    for sz in (62.0, 112.0, 162.0):
        bottles(v, 300.0, d / 2 - 80.0, 270.0, 600.0, sz, rng)
    # loungers along the south side, side tables and umbrellas
    for i in range(4):
        lx = -200.0 + i * 200.0
        v.put("lounger", lx, -750.0, 90.0)
        if i < 3:
            v.put("side_table", lx + 100.0, -750.0)
    for lx in (-300.0, 100.0, 500.0):
        v.put("umbrella", lx, -920.0)
    # cabanas at the west end
    v.put("cabana", -w / 2 + 160.0, -600.0)
    v.put("cabana", -w / 2 + 160.0, 600.0)
    # high table east of the pool
    v.put("high_table", 680.0, -350.0)
    v.put("stool", 680.0, -230.0, 270.0)
    v.put("stool", 680.0, -470.0, 90.0)
    # planting
    for ly in (-700.0, 0.0, 700.0):
        v.put("planter_box", 700.0, ly)
        v.palm(700.0, ly, v.z0 + 52.0, 0.5)
    planter_row(v, -300.0, -d / 2 + 105.0, 500.0, -d / 2 + 105.0, 3)
    # sign at the entry (west), facing into the club
    v.sign(name, -w / 2 + 60.0, 0.0, v.z0 + 250.0, 0.0, size=48.0, panel_ln=600.0)
    v.festoon([(-350.0, 450.0), (550.0, 450.0), (550.0, -450.0), (-350.0, -450.0), (-350.0, 450.0)])
    v.light(f"pool_water{v.idx}", 100.0, 100.0, v.z0 + 260.0, 70.0, 1100.0, 2800.0)
    v.light(f"pool_bar{v.idx}", 300.0, d / 2 - 330.0, v.z0 + 230.0, 80.0, 850.0)
    v.light(f"pool_lounge{v.idx}", -300.0, -750.0, v.z0 + 220.0, 45.0, 800.0)


def build_terrace(v, name, garden=False):
    """A terrace lounge: bar with lit back-bar, pergola, fire-pit or garden seating, tables and planting."""
    build_shell(v, gap_side=1, gap_off=-300.0)
    w, d = v.dep, v.wid
    rng = v.rng
    # bar along the west rail, front +x
    v.put("backbar400", -w / 2 + 75.0, 0.0)
    v.put("bar400", -w / 2 + 215.0, 0.0)
    for ly in (-130.0, 0.0, 130.0):
        v.put("stool", -w / 2 + 345.0, ly, 180.0)
    for sz in (62.0, 112.0, 162.0):
        bottles(v, -w / 2 + 75.0, 0.0, 0.0, 400.0, sz, rng)
    v.put("pergola700x520", 150.0, 150.0)
    if garden:
        v.put("bench", 450.0, 0.0, 90.0)
        v.put("high_table", 300.0, 150.0)
        for ly in (30.0, 270.0):
            v.put("stool", 180.0, ly, 0.0)
        v.put("planter_box", 0.0, -d / 2 + 200.0)
        v.palm(0.0, -d / 2 + 200.0, v.z0 + 52.0, 0.55)
        v.box("garden_lawn", "lawn", 0.0, -450.0, v.z0, v.z0 + 8.0, 900.0, 250.0)
        v.put("cypress", 200.0, -450.0, s=4.0)
        v.put("cypress", -250.0, -450.0, s=3.5)
    else:
        v.put("fire_pit", 100.0, -300.0)
        v.put("sofa", -100.0, -300.0)
        v.put("lounge_chair", 300.0, -180.0, 180.0)
        v.put("lounge_chair", 300.0, -420.0, 180.0)
        v.put("side_table", 100.0, -450.0)
        v.put("side_table", 250.0, -300.0)
        v.put("dining_table", 350.0, 450.0)
        for a in (40.0, 140.0, 220.0, 320.0):
            chx, chy = rel(350.0, 450.0, 0.0, 108 * math.cos(math.radians(a)),
                           108 * math.sin(math.radians(a)))
            v.put("dining_chair", chx, chy, a + 180.0)
    planter_row(v, -300.0, d / 2 - 105.0, 300.0, d / 2 - 105.0, 2)
    planter_row(v, -300.0, -d / 2 + 105.0, 300.0, -d / 2 + 105.0, 2)
    for (px, py) in ((-w / 2 + 130.0, d / 2 - 260.0), (-w / 2 + 130.0, -d / 2 + 260.0)):
        v.put("planter_box", px, py)
        v.palm(px, py, v.z0 + 52.0, 0.5)
    v.sign(name, -w / 2 + 40.0, -400.0, v.z0 + 240.0, 0.0, size=44.0, panel_ln=420.0)
    v.festoon([(-300.0, -d / 2 + 220.0), (-300.0, d / 2 - 220.0), (500.0, d / 2 - 220.0),
               (500.0, -d / 2 + 220.0), (-300.0, -d / 2 + 220.0)])
    v.light(f"terrace_bar{v.idx}", -w / 2 + 360.0, 0.0, v.z0 + 240.0, 85.0, 850.0)
    v.light(f"terrace_mid{v.idx}", 150.0, 150.0, v.z0 + 260.0, 55.0, 900.0)
    if not garden:
        v.light(f"terrace_fire{v.idx}", 100.0, -300.0, v.z0 + 110.0, 55.0, 700.0, 2200.0)


BUILDERS = {"lookout": build_lookout, "vineyard": build_vineyard, "pool": build_pool,
            "terrace": build_terrace, "garden": lambda v, n: build_terrace(v, n, garden=True)}

SIZES = {
    "lookout": (1300.0, 1700.0),
    "vineyard": (1200.0, 1600.0),
    "pool": (1600.0, 2200.0),
    "terrace": (1200.0, 1500.0),
    "garden": (1200.0, 1600.0),
}

NAMES = {
    "lookout": ["Vetta Sky Lounge", "Cima Lookout", "Alta Vista Terrace"],
    "vineyard": ["Poggio Vine Bar", "Uva Alta Terrace", "Cima Vineyard Club"],
    "pool": ["Cielo Infinity Club", "Mirto Pool Terrace", "La Piscina Alta"],
    "terrace": ["Belvedere Terrace", "Olivar Sunset Bar", "Prado Garden Lounge", "Lumen Hill Club",
                "Monte Alto Bar"],
    "garden": ["Giardino Alta", "Cypress Court Lounge", "Terrazza Verde"],
}


# ------------------------------------------------------------------ roof probe (the hangout rule's roof venues)
_IGN = []


def hidden_actors():
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y), past HLOD stand-ins and hidden actors."""
    ignore = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                   unreal.DrawDebugTrace.NONE, True)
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


def roof_probe(clear):
    """The hangout rule allows a roof venue only on a flat free roof at least 12 m x 12 m and 15 m up. Probe the
    highest roof the district shows (the lookout) and log the result, so skipping roof venues is a measurement."""
    pts = [((bx[0] + bx[1]) / 2.0, (bx[2] + bx[3]) / 2.0) for bx, who in clear.boxes
           if bx is not None and who.startswith("hilx_lookout_")]
    if not pts:
        log("roof check: no lookout roof found; no roof venue")
        return
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    z, who = roof_at(clear, cx, cy)
    if z is None:
        log("roof check: no roof under the lookout centre; no roof venue")
        return
    g = clear.ground(cx, cy)
    h = None if g is None else z - g
    flat, worst = True, 0.0
    for i in range(5):
        for j in range(5):
            zn, _wn = roof_at(clear, cx + (i - 2) * 300.0, cy + (j - 2) * 300.0)
            if zn is None:
                flat = False
                continue
            worst = max(worst, abs(zn - z))
    if worst > 60.0:
        flat = False
    flat_s = "flat" if flat else f"not flat (worst 12 m sample {worst:.0f} cm off)"
    verdict = "a roof venue is allowed" if flat and h is not None and h >= 1500 \
        else "no roof venue (needs 12 x 12 m flat, 15 m up)"
    log(f"roof check: {who or 'roof'} at z {z:.0f}, {0 if h is None else h / 100.0:.1f} m over the ground, "
        f"{flat_s} within 12 m: {verdict}")


# ------------------------------------------------------------------ blocks, siting, run
EDGES = [("east", 0.0, 1.0, 0.0), ("north", 90.0, 0.0, 1.0),
         ("south", 270.0, 0.0, -1.0), ("west", 180.0, -1.0, 0.0)]


def survey_blocks(clear):
    """What job 117 built in each Hillside block, read from the clearance boxes' actor labels (per instance),
    so the hangout place can match it (a lounge by the lookout, a vine bar by the vineyard, a pool by villas)."""
    tags = {bn: {} for bn in DP.theme_blocks("hillside")}
    rects = {bn: OP.block(bn) for bn in tags}
    for box, who in clear.boxes:
        if box is None or not who.startswith("hilx_"):
            continue
        cx, cy = (box[0] + box[1]) / 2.0, (box[2] + box[3]) / 2.0
        for bn, (bx0, bx1, by0, by1) in rects.items():
            if bx0 <= cx <= bx1 and by0 <= cy <= by1:
                for word, tag in (("lookout_", "lookout"), ("vine_post", "vineyard"), ("taste_", "vineyard"),
                                  ("hotel_body", "hotel"), ("villa_body", "villa"), ("fountain_", "park")):
                    if word in who:
                        tags[bn][tag] = tags[bn].get(tag, 0) + 1
                break
    for bn in sorted(tags):
        log(f"block {bn}: job 117 built {tags[bn] or 'nothing it can see'}")
    return tags


def kind_order(tags, villa_n):
    """The kinds to try in a block, best match first; a second kind is the fallback when the first won't site."""
    if tags.get("lookout"):
        return ["lookout", "terrace"]
    if tags.get("vineyard"):
        return ["vineyard", "terrace"]
    if tags.get("hotel"):
        return ["terrace", "garden"]
    if tags.get("park"):
        return ["garden", "pool", "terrace"]
    if tags.get("villa"):
        villa_n[0] += 1
        return ["pool", "terrace"] if villa_n[0] % 2 == 1 else ["terrace", "pool"]
    return ["terrace", "garden"]


def try_site(clear, block, kind):
    """The first clear spot for this kind round a block edge, or None (logged with the reasons)."""
    w, d = SIZES[kind]
    h = 420.0
    slope = SLOPE_POOL if kind == "pool" else SLOPE_MAX
    bx0, bx1, by0, by1 = OP.block(block)
    reasons = {}
    for (ename, yaw, nx, ny) in EDGES:
        off = w / 2.0 + 400.0        # plinth 3 m inside the block line: a walking strip stays clear along it
        for t in (0.30, 0.50, 0.70):
            if nx != 0.0:
                ex = bx1 if nx > 0 else bx0
                ey = by0 + (by1 - by0) * t
            else:
                ey = by1 if ny > 0 else by0
                ex = bx0 + (bx1 - bx0) * t
            cx, cy = ex - nx * off, ey - ny * off
            x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
            if not (x0 >= bx0 + 40 and x1 <= bx1 - 40 and y0 >= by0 + 40 and y1 <= by1 - 40):
                reasons["outside the block"] = reasons.get("outside the block", 0) + 1
                continue
            gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
            if gs is None:
                reasons["no ground"] = reasons.get("no ground", 0) + 1
                continue
            if gs[1] - gs[0] > slope:
                reasons[f"ground varies over {slope:.0f} cm"] = reasons.get(f"ground varies over {slope:.0f} cm", 0) + 1
                continue
            mn, mx = gs
            base = mx + Z_STEP
            why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + h, margin=100.0)
            if why is not None:
                reasons[f"blocked by {why}"] = reasons.get(f"blocked by {why}", 0) + 1
                continue
            return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "yaw": yaw, "edge": ename,
                    "h": h}
    log(f"skip {block} ({kind}): " + "; ".join(f"{k} ({n} spots)" for k, n in sorted(reasons.items())))
    return None


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (own prefix only)")
    load_materials()
    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    PALM_OK[0] = eal.does_asset_exist(PALM)
    SHRUB_OK[0] = eal.does_asset_exist(SHRUB)
    PALM_MESH[0] = unreal.load_asset(PALM) if PALM_OK[0] else None
    SHRUB_MESH[0] = unreal.load_asset(SHRUB) if SHRUB_OK[0] else None
    if not PALM_OK[0]:
        log(f"{PALM} not found: no palms")
    if not SHRUB_OK[0]:
        log(f"{SHRUB} not found: planters get soil only")
    build_pieces()
    roof_probe(clear)
    tags = survey_blocks(clear)
    blocks = sorted(DP.theme_blocks("hillside"))
    log(f"district hillside: {len(blocks)} blocks: {', '.join(blocks)}")
    name_pool = {k: list(ns) for k, ns in NAMES.items()}
    villa_n = [0]
    whole = Batch()
    venues = 0
    kinds_built = {}
    for bn in blocks:
        if venues >= MAX_VENUES:
            break
        for kind in kind_order(tags.get(bn, {}), villa_n):
            s = try_site(clear, bn, kind)
            if s is None:
                continue
            w, d = SIZES[kind]
            idx = venues + 1
            names_left = name_pool.get(kind) or []
            name = names_left.pop(0) if names_left else f"{kind.title()} {idx}"
            x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], w + 2 * RIM, d + 2 * RIM, s["yaw"])
            if not clear.is_clear(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"], margin=100.0,
                                  what=f"{kind} on {bn}"):
                continue
            b = Batch()
            v = Venue(b, s, w, d, kind, idx, name)
            try:
                BUILDERS[kind](v, name)
            except Exception:  # noqa: BLE001
                log(f"place {idx} ({kind}) on {bn} failed:\n{traceback.format_exc()}")
                continue
            whole.merge(b)
            clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])
            venues += 1
            kinds_built[kind] = kinds_built.get(kind, 0) + 1
            log(f"place {idx}: '{name}' ({kind}) on block {bn}, {s['edge']} edge at "
                f"({s['cx']:.0f},{s['cy']:.0f}), terrace top {s['base']:.0f}, plinth from {s['mn']:.0f} "
                f"({(s['base'] - s['mn']) / 100.0:.1f} m of retaining wall), view facing {s['yaw']:.0f} deg")
            break
    whole.flush()
    log(f"places built: {venues} ({kinds_built})")
    log("counts: " + ", ".join(f"{k} {n}" for k, n in sorted(COUNT.items())))
    log(f"clearance skips: {clear.skipped}")


try:
    run()
except Exception:  # noqa: BLE001
    log(traceback.format_exc())
    raise
finally:
    try:
        with open(os.path.splitext(__file__)[0] + ".txt", "w", encoding="utf-8") as _f:
            _f.write("\n".join(LOG) + "\n")
    except Exception:  # noqa: BLE001
        pass
