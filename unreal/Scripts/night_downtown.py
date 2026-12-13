"""night_downtown: Night lights for Downtown (job 332 of the office swarm).

SWARM.md, table row 332, word for word:
"Night lights for Downtown: string lights over patios, uplit palms and trees, lit pool edges, lanterns, warm
window glow on hangout spots"
Label prefix nl332x_, folder City/Night/Downtown, no needs (PC run order).

SWARM.md, "Wonders and night lights (327-338)":
"Add only (never tear out, move or re-material a built piece), every spot checked with
Scripts/city_clear.py, real-looking pieces only, no real brands, the self-review passes and a cross-check
from another AI family. No final pass."
"- 332-338 night_<area>: lights for the hangout spots in that area: festoon strings between posts or
   buildings over patios and terraces, uplights at the foot of palms and trees, lit edges on pools and
   water features, lanterns on paths, and a warm emissive glow on windows of bars and restaurants that
   read flat at night. Area = the districts in district_plan.DISTRICTS named in the row (downtown =
   business; ...). Lights cast no shadows, and each job places at most 150 real light actors; the rest
   is emissive."

Downtown is the Business District (district_plan.DISTRICTS["business"]: "downtown grid as built
(city_plan)", centre (-30000, 0)). Everything here stays inside the downtown grid and the Paseo
promenade (city_plan: blocks A-D, y -37500..25500, Paseo walk x -7330..-5330), west of Ryan's tower,
which city_clear's protected rectangle keeps clear anyway.

What is already lit (read, not duplicated): street_life already runs festoon at 5.55 m over the Paseo
walk and the median, wraps palms and canopy trees in bulb helixes, and uplights every fourth promenade
palm (street_life.py, spot_up "palmup_<y>"); city_plazas already has bollard lanterns on the plaza
edges and the AXIS median, LED lines under seating walls and under reflecting-pool coping;
city_shops' cafes already have lit interiors behind recessed glass; hang_rooftops and amen_downtown
already put festoon strings and warm point lights on their roofs. So this job adds the missing night
layer and leaves all of that alone:

1. Plaza corners (job 25's ground): at each block corner it finds clear, two slim festoon poles (3.3 m)
   with a sagging bulb strand diagonally over the corner seating, and one lantern bollard at the inner
   point of the patch. Capped at 26 corners, each piece checked on its own.
2. Paseo cafe strip: a low festoon line (poles at x -6900, every 18 m through the lively core
   y -11700..11700, clear of the cross-street mouths) with bulb strands pole to pole over the cafe
   seating strip (street_life's cafe tables live at x -7230..-6450). A strand is only built when its
   whole airspace box is clear, so it never runs through an umbrella or a tree.
3. Uplights at the foot of palms and trees: flush in-ground uplight cans (steel rim, black can, warm
   domed lens) 1.5 m east of every Paseo promenade tree and median palm that is not in a crossing
   mouth (street_life's canopy trees get them all; its palms already have spot_up uplights on some),
   and on a sampled third of the trafx_ street trees downtown, found at run time from their
   tree_grate instances, the can offset away from the road on the sidewalk side.
4. Lit pool edges: the cope instances of the rooftop pools job 265 (hrtx_) and job 298 (amdtx_) built,
   found at run time; a warm emissive strip sits on each coping edge (butted corners, 0.3 cm clear of
   the coping top) where that edge is clear, with one shadowless point light over each lit pool.
5. Lanterns on cafe terraces (job 26's ground): its table_top instances are found at run time; a
   lantern bollard stands 175 cm from every third table toward the street side, only where the terrace
   is actually clear there (tables, chairs and planters block the rest).

Warm window glow: no pasted-on emissive panels. The cafe and shopfront glass downtown already has lit
interiors (city_shops recessed shopfronts, street_storefronts' lit panels), and covering glass from
outside would fake it; instead the cafe terraces get real lanterns in front of the glass, which is
the warm glow those fronts read by at night. Re-materialing another job's glass is also outside the
add-only rule.

Every fixture is a generated mesh built at run time the way hang_rooftops.py builds them (chamfered
boxes, lathes and bars from raw triangles, one ISM actor per part across the city); no engine shapes,
no people, no real brands, no browns (black metal, brushed steel, warm frosted glass). Existing
materials are reused where they are on main (street-life bulb/wire/lens/steel, storefront black metal
and warm strip, plaza glow), each with a plain-material fallback created in
/Game/City/Night/Downtown when the existing asset is missing. Real lights are warm shadowless
PointLights, at most 140 of them (the section caps the job at 150); the rest of the glow is emissive.
Pools are lit first, then plaza and Paseo festoon, then lanterns, then uplight points, so the budget
lands where people sit.

Run in the live editor (PC session only):
    py "Scripts/night_downtown.py"
Log: night_downtown.txt next to this script. Never saves. Safe to re-run: destroys every nl332x_*
actor first (its own prefix only; nothing is hidden, moved or removed).
Units are cm, z is up, +x toward the bay, +y north.
Model: Muse Ember 1.1 Free

Photoreal pass (job 500, SWARM.md "Detail and props (94-111)"): same prefix, folder and
placements, nothing moved or hidden. Fixes: pool coping strips now stretch along the edge
only (sy/sz unit scale; before, the 10 cm rail scaled up with edge length into a wide beam);
festoon cable meshes are shared per rounded span instead of one asset per strand; the bulb
glow is capped underneath. No engine cubes, no browns, no people, lit glass untouched.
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "nl332x_"
FOLDER = "City/Night/Downtown"
ASSETS = "/Game/City/Night/Downtown"

MAX_LIGHTS = 140            # section cap is 150 shadowless real lights; keep headroom
MAX_PLZA_CORNERS = 26       # plaza-corner festoon assemblies
MAX_POOLS = 14              # rooftop pools fitted with lit coping edges
MAX_STREET_UPLIGHTS = 120   # sampled street trees (electric cans are emissive even past this)
MAX_CAFE_BOLLARDS = 36
POLE_H = 329.0              # festoon pole top (finial ball top)
POLE_ATTACH = 310.0         # strand height at the pole
PASEO_X = -6900.0           # low festoon line over the Paseo cafe strip
PROM_X = -6100.0            # street_life promenade tree row
MED_X = (CP.PASEO_MEDIAN[0] + CP.PASEO_MEDIAN[1]) / 2.0
GZ_MIN, GZ_MAX = -4100.0, -3600.0   # downtown ground band: streets, sidewalks, plaza paving, pads

L = []
placed = {}
LIGHTS = [0]
rng = random.Random(33233)


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing (hang_marina.py pattern)
_sds = [None]
NO_SHADOW_KEYS = ("bulb", "wire", "strip", "lens", "frosted")


def ism_actor(label, sm, mat, transforms, shadow=True):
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
    if mat is not None:
        comp.set_material(0, mat)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (part, mesh, material) and turns each queue into one ISM actor at the end."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0, no_shadow=False):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, sm, mname, no_shadow), (mat, []))[1].append(
            xform(x, y, z, yaw, pitch, sx, sy, sz, roll))

    def flush(self):
        n = 0
        for (key, _sm, _mname, no_shadow), (mat, ts) in sorted(self.q.items(), key=lambda kv: kv[0][0]):
            ism_actor(key, _sm, mat, ts, shadow=not no_shadow)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


# ------------------------------------------------------------------ materials (reuse on main, else own)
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
# key: (existing asset on main or None, own fallback name, rgb, roughness, metallic, emissive multiplier)
MAT_SPEC = {
    "black_metal": ("/Game/City/Storefronts/MI/MI_SF_BlackMetal", "M_Nl332_BlackMetal", (0.020, 0.020, 0.022), 0.40, 0.85, None),
    "steel": ("/Game/City/StreetLife/M_Lifex_BrushedSteel", "M_Nl332_Steel", (0.56, 0.56, 0.57), 0.32, 1.0, None),
    "wire": ("/Game/City/StreetLife/M_Lifex_Wire", "M_Nl332_Wire", (0.020, 0.020, 0.020), 0.50, 0.0, None),
    "bulb": ("/Game/City/StreetLife/M_Lifex_BulbWarm", "M_Nl332_Bulb", (1.00, 0.78, 0.50), 0.40, 0.0, 12.0),
    "lens": ("/Game/City/StreetLife/M_Lifex_UplightLens", "M_Nl332_Lens", (1.00, 0.85, 0.65), 0.50, 0.0, 14.0),
    "strip": ("/Game/City/Storefronts/MI/MI_SF_WarmStrip", "M_Nl332_Strip", (1.00, 0.60, 0.28), 0.50, 0.0, 10.0),
    "frosted": ("/Game/City/Plazas/M_PLZ_Glow", "M_Nl332_Frosted", (1.00, 0.72, 0.42), 0.55, 0.0, 2.2),
    "can": ("/Game/City/StreetLife/M_Lifex_Black", "M_Nl332_CanBlack", (0.012, 0.012, 0.013), 0.40, 0.0, None),
}


def build_materials():
    for key, (existing, name, rgb, rough, metal, emit) in MAT_SPEC.items():
        if existing and unreal.EditorAssetLibrary.does_asset_exist(existing):
            MAT[key] = unreal.load_asset(existing)
        else:
            MAT[key] = make_mat(name, rgb, rough, metal, emit)
            log(f"material {key}: own {ASSETS}/{name}" + (f" (existing {existing} not found)" if existing else ""))
    log("materials: " + ", ".join(sorted(MAT)))


# ------------------------------------------------------------------ generated meshes (hang_rooftops pattern)
FLIP = True      # triangle winding of the generated meshes (as hang_rooftops.py / street_life.py)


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
    """Raw mesh data with a facing rule per triangle, as hang_rooftops.py; build() turns every triangle
    to match, so the builders below need not care about winding."""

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
        """A smooth round wall through prof [(z, r)] bottom to top; top/bottom caps on request."""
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
        """A hollow round wall (an uplight rim): outside, inside, top and bottom rims."""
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
    """The cached SM_Nl332_<Key> asset for a part key."""
    name = "SM_Nl332_" + "".join(w.capitalize() for w in key.split("_"))
    if name not in MESHES:
        MESHES[name] = mesh_asset(name, md)
    return MESHES[name]


# ---- fixture meshes (local frame: base at z 0, centred x/y; bulb origin at its socket top)
def m_pole():
    m = MD()
    m.lathe(0.0, 0.0, [(0.0, 17.0), (2.0, 17.0), (3.0, 11.0), (5.0, 6.0)], 20, top=False)
    m.cyl(0.0, 0.0, 3.0, 316.0, 3.4, 12)                       # tapered-look shaft (slim, 6.8 cm)
    m.cyl(0.0, 0.0, 296.0, 304.0, 5.4, 12)                     # collar under the attach point
    m.lathe(0.0, 0.0, [(316.0, 3.4), (320.0, 5.6), (325.0, 4.2), (329.0, 0.8)], 12, top=True)   # finial ball
    return [("fpole", m, "black_metal")]


def m_bulb():
    glow = MD().lathe(0.0, 0.0, [(-14.0, 1.4), (-11.0, 4.6), (-6.0, 5.2), (-2.0, 2.8), (0.0, 1.4)], 10,
                        top=True, bottom=True)   # capped tip: no see-through hole looking up at the bulb
    sock = MD().cyl(0.0, 0.0, -1.0, 5.0, 2.3, 10)
    return [("bulb_glow", glow, "bulb"), ("bulb_sock", sock, "can")]


def m_bollard():
    body = MD()
    body.lathe(0.0, 0.0, [(0.0, 16.0), (3.0, 16.0), (4.0, 11.0), (70.0, 9.0), (74.0, 12.0)], 20, top=False)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            body.box(sx * 12.0 - 1.5, sx * 12.0 + 1.5, sy * 12.0 - 1.5, sy * 12.0 + 1.5, 74.0, 108.0, 0.6)
    body.box(-16.0, 16.0, -16.0, 16.0, 108.0, 112.0, 1.2)      # cap slab overhanging the head
    body.cyl(0.0, 0.0, 112.0, 116.0, 3.0, 10)                  # cap knob
    frosted = MD().box(-12.0, 12.0, -12.0, 12.0, 77.0, 105.0, 2.0)
    return [("boll_body", body, "black_metal"), ("boll_frosted", frosted, "frosted")]


def m_uplight():
    rim = MD().tube(0.0, 0.0, 0.0, 2.4, 17.0, 12.5, 20)
    can = MD().cyl(0.0, 0.0, -7.0, 0.5, 12.5, 16)
    lens = MD().lathe(0.0, 0.0, [(0.4, 10.8), (1.4, 8.5), (2.0, 4.5)], 16, top=True)
    return [("up_rim", rim, "steel"), ("up_can", can, "can"), ("up_lens", lens, "lens")]


def m_pool_strip():
    # a narrow aluminium channel (rail) on the coping with the emissive strip proud of it
    rail = MD().box(-50.0, 50.0, -5.0, 5.0, -2.4, -0.4, 0.5)
    glow = MD().box(-50.0, 50.0, -4.0, 4.0, -1.4, 1.4, 0.6)
    return [("pool_rail", rail, "black_metal"), ("pool_strip", glow, "strip")]


PARTS = {}


def build_pieces():
    specs = {
        "pole": m_pole(), "bulb": m_bulb(),
        "bollard": m_bollard(), "uplight": m_uplight(), "pool_strip": m_pool_strip(),
    }
    for piece, parts in specs.items():
        PARTS[piece] = []
        for key, md, mk in parts:
            PARTS[piece].append((key, mesh_of(key, md), mk))
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))
    return PARTS


def place(b, piece, x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0):
    """Queue every part of a piece at (x, y, z). Unit-scaled parts (wire, strip) take sx along local x."""
    for key, sm, mk in PARTS[piece]:
        b.mesh(key, sm, MAT[mk], x, y, z, yaw, sx, sy, sz, pitch,
               no_shadow=(mk in NO_SHADOW_KEYS))
    count(piece)


# ------------------------------------------------------------------ real lights (shadowless, budgeted)
def point_light(label, x, y, z, intensity, radius, temp=2700.0):
    if LIGHTS[0] >= MAX_LIGHTS:
        count("lights_skipped_budget")
        return False
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        c.set_editor_property("intensity", float(intensity))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("use_temperature", True)
        c.set_editor_property("temperature", float(temp))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Lights")
        LIGHTS[0] += 1
        count("light")
        return True
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")
        return False


# ------------------------------------------------------------------ helpers
CROSS_Y = [(c[2], c[3]) for c in CP.CROSS_STREETS]


def in_cross_gap(y, margin=0.0):
    return any(g0 - margin < y < g1 + margin for g0, g1 in CROSS_Y)


def ground_ok(clear, x, y):
    """Traced ground in the downtown band, or None (the caller logs the skip when it matters)."""
    gz = clear.ground(x, y)
    if gz is None or not (GZ_MIN < gz < GZ_MAX):
        return None
    return gz


def instances_of(prefixes, needle):
    """(label, component, transforms) for ISM actors of the given prefixes whose label or mesh
    name contains needle. Used only to find existing pools, tree grates and cafe tables."""
    found = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(prefixes):
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            sm = c.static_mesh
            hay = f"{label} {sm.get_name() if sm else ''} {c.get_name()}".lower()
            if needle not in hay:
                continue
            ts = [c.get_instance_transform(i, True) for i in range(c.get_instance_count())]
            if ts:
                found.append((label, c, ts))
    return found


def outward(tx, ty):
    """Direction away from the nearest downtown street rectangle: (axis, sign)."""
    best = None
    rects = [(r, "x") for r in CP.AVENUES] + [(r, "y") for r in CP.CROSS_STREETS]
    for (x0, x1, y0, y1), axis in rects:
        dx = 0.0 if x0 <= tx <= x1 else min(abs(tx - x0), abs(tx - x1))
        dy = 0.0 if y0 <= ty <= y1 else min(abs(ty - y0), abs(ty - y1))
        d = math.hypot(dx, dy)
        if best is None or d < best[0]:
            best = (d, axis, (x0, x1, y0, y1))
    _d, axis, (x0, x1, y0, y1) = best
    if axis == "x":
        return ("x", 1.0 if tx >= (x0 + x1) / 2.0 else -1.0)
    return ("y", 1.0 if ty >= (y0 + y1) / 2.0 else -1.0)


# ------------------------------------------------------------------ fixture builders (all checked first)
SEQ = [0]


def seq(tag):
    SEQ[0] += 1
    return f"{tag}{SEQ[0]}"


def place_pole(b, clear, x, y, tag):
    gz = ground_ok(clear, x, y)
    if gz is None:
        log(f"skip pole {tag}: no downtown ground at ({x:.0f},{y:.0f})")
        count("pole_no_ground")
        return None
    if not clear.is_clear(x - 20, x + 20, y - 20, y + 20, gz + 1, gz + POLE_H, margin=25.0, what=f"pole {tag}"):
        count("pole_blocked")
        return None
    place(b, "pole", x, y, gz + 0.4)
    clear.claim(x - 20, x + 20, y - 20, y + 20, gz + 1, gz + POLE_H)
    return (x, y, gz)


def strand(b, clear, p_at, q_at, tag, light_intensity=22.0, light_radius=1200.0):
    """A sagging festoon strand between two attach points (x, y, z). Whole airspace checked first."""
    span = math.hypot(q_at[0] - p_at[0], q_at[1] - p_at[1])
    if span < 300.0:
        return False
    sag = min(60.0, span * 0.045)
    zmin = min(p_at[2], q_at[2]) - sag
    x0, x1 = min(p_at[0], q_at[0]) - 25, max(p_at[0], q_at[0]) + 25
    y0, y1 = min(p_at[1], q_at[1]) - 25, max(p_at[1], q_at[1]) + 25
    if not clear.is_clear(x0, x1, y0, y1, zmin - 25, max(p_at[2], q_at[2]) + 12, margin=15.0, what=f"strand {tag}"):
        count("strand_blocked")
        return False
    n = max(3, int(span / 58.0))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        x = p_at[0] + (q_at[0] - p_at[0]) * t
        y = p_at[1] + (q_at[1] - p_at[1]) * t
        z = p_at[2] + (q_at[2] - p_at[2]) * t - sag * (1.0 - (2 * t - 1) ** 2)
        pts.append((x, y, z))
    # the cable itself as exact MD bars between the bulb points (hang_rooftops' wire pattern:
    # no yaw/pitch sign to get wrong, joints land on the bulbs)
    wire_md = MD()
    for a_, b_ in zip(pts[:-1], pts[1:]):
        wire_md.bar((a_[0] - p_at[0], a_[1] - p_at[1], a_[2] - p_at[2]),
                    (b_[0] - p_at[0], b_[1] - p_at[1], b_[2] - p_at[2]), 1.4)
    # one shared cable mesh per rounded span (strands are direction-free in wire-local space,
    # sag and segment count are pure functions of span), not one asset per strand
    wire_key = f"wire_{int(round(span))}"
    b.mesh(wire_key, mesh_of(wire_key, wire_md), MAT["wire"], p_at[0], p_at[1], p_at[2], 0.0, no_shadow=True)
    count("wire_run")
    for (x, y, z) in pts[1:-1]:
        place(b, "bulb", x, y, z - 2.0, yaw=rng.uniform(0, 360))
    mx, my, mz = pts[n // 2]
    point_light(seq("strandlight_"), mx, my, mz - 45.0, light_intensity, light_radius)
    clear.claim(x0, x1, y0, y1, zmin - 25, max(p_at[2], q_at[2]) + 12)
    count("strand")
    return True


def bollard(b, clear, x, y, tag, light=True, intensity=16.0, radius=850.0):
    gz = ground_ok(clear, x, y)
    if gz is None:
        count("bollard_no_ground")
        return False
    if not clear.is_clear(x - 17, x + 17, y - 17, y + 17, gz + 1, gz + 117, margin=20.0, what=f"bollard {tag}"):
        count("bollard_blocked")
        return False
    place(b, "bollard", x, y, gz + 0.4)
    clear.claim(x - 17, x + 17, y - 17, y + 17, gz + 1, gz + 117)
    if light:
        point_light(seq("bollight_"), x, y, gz + 95.0, intensity, radius)
    return True


def uplight(b, clear, x, y, tag, light_at=None, intensity=10.0):
    gz = ground_ok(clear, x, y)
    if gz is None:
        count("uplight_no_ground")
        return False
    if not clear.is_clear(x - 19, x + 19, y - 19, y + 19, gz + 0.5, gz + 8, margin=30.0, what=f"uplight {tag}"):
        count("uplight_blocked")
        return False
    place(b, "uplight", x, y, gz + 0.4)
    if light_at is not None:
        # midway between can and trunk, clear of the bark, so the trunk side facing the can is lit
        tx, ty = light_at
        point_light(seq("uplight_"), (x + tx) / 2.0, (y + ty) / 2.0, gz + 130.0, intensity, 650.0)
    return True


# ------------------------------------------------------------------ zones
def zone_pools(b, clear):
    """Lit coping edges on the hrtx_/amdtx_ rooftop pools, found from their cope instances."""
    found = []
    for label, comp, ts in instances_of(("amdtx_", "hrtx_"), "pool_cope"):
        sm = comp.static_mesh
        if sm is None:
            continue
        bb = sm.get_bounding_box()
        w, d = bb.max.x - bb.min.x, bb.max.y - bb.min.y
        if w < 400.0 or d < 400.0:
            continue
        for t in ts:
            sc = t.scale3d
            if abs(sc.x - 1.0) > 0.05 or abs(sc.y - 1.0) > 0.05 or abs(sc.z - 1.0) > 0.05:
                count("pool_skipped_scale")
                continue
            found.append((label, t, w, d, bb.max.z))
    found.sort(key=lambda e: (e[0], e[1].translation.x, e[1].translation.y))
    log(f"pools found: {len(found)} cope instances (amdtx_/hrtx_)")
    built = 0
    for label, t, w, d, top_local in found:
        if built >= MAX_POOLS:
            break
        tr = t.translation
        yaw = t.rotation.rotator().yaw
        # four strip centres in pool-local space (coping is 46 cm wide, strip centred 23 cm in from
        # the outer edge); strip lengths butt 40 cm short of each corner so corners never overlap
        edges = []
        for sy in (-1.0, 1.0):
            edges.append((0.0, sy * (d / 2.0 - 23.0), w - 80.0, yaw, True))
        for sx in (-1.0, 1.0):
            edges.append((sx * (w / 2.0 - 23.0), 0.0, d - 80.0, yaw + 90.0, False))
        lit = 0
        for (lx, ly, ln, eyaw, local_along_x) in edges:
            if ln < 200.0:
                continue
            c_top = t.transform_location(unreal.Vector(lx, ly, top_local))
            # world AABB of the strip rectangle, from its four local corners (long axis in local space)
            hl = ln / 2.0
            if local_along_x:
                corners = [(lx - hl, ly - 4), (lx + hl, ly - 4), (lx + hl, ly + 4), (lx - hl, ly + 4)]
            else:
                corners = [(lx - 4, ly - hl), (lx - 4, ly + hl), (lx + 4, ly + hl), (lx + 4, ly - hl)]
            pts = [t.transform_location(unreal.Vector(cx, cy, top_local)) for cx, cy in corners]
            x0, x1 = min(p.x for p in pts) - 4, max(p.x for p in pts) + 4
            y0, y1 = min(p.y for p in pts) - 4, max(p.y for p in pts) + 4
            z0, z1 = c_top.z - 2.0, c_top.z + 4.0
            if not clear.is_clear(x0, x1, y0, y1, z0, z1, margin=12.0, what=f"pool edge {label}"):
                count("pool_edge_blocked")
                continue
            place(b, "pool_strip", c_top.x, c_top.y, c_top.z + 2.6, yaw=eyaw, sx=ln / 100.0,
                  sy=1.0, sz=1.0)   # stretch along the edge only: the rail stays 10 cm wide
            clear.claim(x0, x1, y0, y1, z0, z1)
            lit += 1
        if lit:
            built += 1
            point_light(seq("poollight_"), tr.x, tr.y, tr.z + 150.0, 18.0, 1100.0, temp=3000.0)
            count("pool_lit")
            log(f"pool lit: {label} at ({tr.x:.0f},{tr.y:.0f},{tr.z:.0f}) yaw {yaw:.0f}, {lit}/4 edges")
    log(f"pools lit: {built} (cap {MAX_POOLS})")


def zone_plazas(b, clear):
    """Festoon + lantern bollard at clear block corners (job 25's plaza ground)."""
    corners = 0
    tried = 0
    for name in CP.blocks():
        if CP.ZONE[name] == "growth":
            continue
        x0, x1, y0, y1 = CP.block(name)
        for (cx, cy, ix, iy) in ((x0, y0, 1.0, 1.0), (x0, y1, 1.0, -1.0), (x1, y0, -1.0, 1.0), (x1, y1, -1.0, -1.0)):
            if corners >= MAX_PLZA_CORNERS:
                break
            tried += 1
            ax, ay = cx + ix * 300.0, cy + iy * 1600.0      # pole near the x-street edge
            bx, by = cx + ix * 1600.0, cy + iy * 300.0      # pole near the y-street edge
            pa = place_pole(b, clear, ax, ay, f"plaza {name} ({cx:.0f},{cy:.0f}) A")
            pb = place_pole(b, clear, bx, by, f"plaza {name} ({cx:.0f},{cy:.0f}) B")
            if pa is None and pb is None:
                continue
            corners += 1
            if pa is not None and pb is not None:
                strand(b, clear, (pa[0], pa[1], pa[2] + POLE_ATTACH), (pb[0], pb[1], pb[2] + POLE_ATTACH),
                       f"plaza {name} ({cx:.0f},{cy:.0f})", light_intensity=20.0, light_radius=1100.0)
            bollard(b, clear, cx + ix * 1900.0, cy + iy * 1900.0, f"plaza {name} ({cx:.0f},{cy:.0f})")
            log(f"plaza corner {corners}: block {name} corner ({cx:.0f},{cy:.0f}), "
                f"poles {'A+B' if pa and pb else ('A only' if pa else 'B only')}")
        if corners >= MAX_PLZA_CORNERS:
            break
    log(f"plaza corners dressed: {corners} (tried {tried} corners before the cap)")


def zone_paseo_festoon(b, clear):
    """Low festoon line over the Paseo cafe seating strip, core stretch only."""
    poles = []
    y = -11700.0
    while y <= 11700.0 + 1:
        if not in_cross_gap(y, margin=600.0):
            poles.append((y, place_pole(b, clear, PASEO_X, y, f"paseo festoon y={y:.0f}")))
        y += 1800.0
    built = [(yy, p) for yy, p in poles if p is not None]
    strands = 0
    for (y1, p1), (y2, p2) in zip(built[:-1], built[1:]):
        if y2 - y1 > 3600.0:
            continue        # a gap of two or more missing poles: do not strand across a crossing mouth
        if strand(b, clear, (p1[0], p1[1], p1[2] + POLE_ATTACH), (p2[0], p2[1], p2[2] + POLE_ATTACH),
                  f"paseo y {y1:.0f}..{y2:.0f}", light_intensity=24.0, light_radius=1250.0):
            strands += 1
    log(f"paseo festoon: {len(built)} poles built of {len(poles)} tried, {strands} strands lit")


def zone_paseo_uplights(b, clear):
    """Uplight cans east of the promenade tree row and inside the median, clear of crossing mouths."""
    done = lit = 0
    # street_life's tree row: TREE_Y = 1500*k, palms on even k, canopy trees on odd k
    for k in range(-24, 17):
        y = 1500.0 * k
        if in_cross_gap(y, margin=350.0):
            continue
        is_canopy = (k % 2 != 0)
        if uplight(b, clear, PROM_X + 150.0, y, f"paseo promenade y={y:.0f}",
                   light_at=(PROM_X, y) if is_canopy else None):
            done += 1
            lit += 1 if is_canopy else 0
    for k in range(-24, 17):
        y = 1500.0 * k
        if in_cross_gap(y, margin=350.0):
            continue
        with_light = (k % 2 == 0)
        if uplight(b, clear, MED_X + 70.0, y, f"paseo median y={y:.0f}",
                   light_at=(MED_X, y) if with_light else None):
            done += 1
            lit += 1 if with_light else 0
    log(f"paseo uplights: {done} cans placed ({lit} on canopy trees or every-second median palm, "
        "point lights subject to the job budget; the rest emissive only)")


def zone_street_trees(b, clear):
    """Uplights on a sampled third of the trafx_ street trees, can on the sidewalk side."""
    trees = []
    for _label, _comp, ts in instances_of(("trafx_",), "grate"):
        for t in ts:
            tx, ty = t.translation.x, t.translation.y
            if -56000.0 <= tx <= -3200.0 and -38000.0 <= ty <= 26000.0:
                trees.append((round(tx), round(ty), tx, ty))
    trees = sorted(set(trees))
    log(f"street trees found downtown: {len(trees)} grate instances")
    sampled = trees[::3][:MAX_STREET_UPLIGHTS]
    done = 0
    for i, (_rx, _ry, tx, ty) in enumerate(sampled):
        axis, sign = outward(tx, ty)
        if axis == "x":
            ux, uy = tx + sign * 115.0, ty
        else:
            ux, uy = tx, ty + sign * 115.0
        if uplight(b, clear, ux, uy, f"street tree ({tx:.0f},{ty:.0f})",
                   light_at=(tx, ty) if i % 3 == 0 else None):
            done += 1
    log(f"street-tree uplights: {done} cans on {len(sampled)} sampled trees")


def zone_cafe_terraces(b, clear):
    """Lantern bollards on city_shops cafe terraces, found from its table tops."""
    tables = []
    for _label, _comp, ts in instances_of(("cafx_",), "table_top"):
        for t in ts:
            tables.append((t.translation.x, t.translation.y))
    tables.sort()
    log(f"cafe tables found: {len(tables)}")
    placed_pts = []
    done = 0
    for i, (tx, ty) in enumerate(tables):
        if done >= MAX_CAFE_BOLLARDS:
            break
        if i % 3 != 0:
            continue
        axis, sign = outward(tx, ty)
        if axis == "x":
            bx, by = tx + sign * 175.0, ty
        else:
            bx, by = tx, ty + sign * 175.0
        if any(math.hypot(bx - px, by - py) < 500.0 for px, py in placed_pts):
            continue
        if bollard(b, clear, bx, by, f"cafe terrace ({tx:.0f},{ty:.0f})", intensity=14.0, radius=800.0):
            placed_pts.append((bx, by))
            done += 1
    log(f"cafe terrace lanterns: {done} bollards")


# ------------------------------------------------------------------ run
def run():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (own prefix only)")

    clear = CC.Clearance(own_prefix=P, log=log)
    build_materials()
    build_pieces()
    b = Batch()

    zone_pools(b, clear)            # lit pool edges first (highest value per light)
    zone_plazas(b, clear)           # festoon over plaza-corner seating
    zone_paseo_festoon(b, clear)    # festoon over the Paseo cafe strip
    zone_cafe_terraces(b, clear)    # lanterns in front of lit cafe glass
    zone_paseo_uplights(b, clear)   # uplights at Paseo palms and trees
    zone_street_trees(b, clear)     # uplights at sampled street trees (emissive past the light budget)

    b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"real lights: {LIGHTS[0]} shadowless PointLights (cap {MAX_LIGHTS}, section cap 150); "
        "all other glow is emissive")
    log(f"clearance skipped {clear.skipped} blocked spots this run")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
