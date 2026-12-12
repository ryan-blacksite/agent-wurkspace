"""city_rooftops: rooftop detail on the existing towers and real buildings (job 33 of the office swarm).

SWARM.md job 33, word for word:
"Rooftop detail on the existing towers: rooftop plant (HVAC units, ducts, cooling towers behind louvred screens),
water tanks, antennas and masts, window-cleaning cranes, aviation warning lights on the tallest, a helipad on one or
two, a rooftop terrace with planters on a few. **Where:** the roofs of the generated towers and the hq_kit /
bldg_types / enterable buildings, found with `Clearance.ground()` from above. Keep 4 m clear around any roof stair or
hatch. **Not on Ryan's tower.**"

What it does (prefix rtopx_, folder City/Rooftops, materials in /Game/City/Rooftops):
- Additions only. Destroys only its own rtopx_ actors first. Removes: nothing.
- city_towers (job 16) already finished every generated tower roof: parapet, louvred plant penthouse, rooftop plant,
  a window-cleaning crane, lanterns / fins / masts, and aircraft warning lights on the corners of every tower over
  80 m. So this job works on the roofs that only have a few plant boxes: the hq_kit (hqk_), bldg_types (bldk_) and
  enterable (entx_) buildings. Aviation lights on the tallest are already there (towers), so none are added.
- Scans the downtown grid on a 10 m lattice with a downward trace that also reports what it hit. A point counts as a
  roof when the hit is the roof slab of one of those buildings (the "rooftop" key: not a terrace deck, lawn, pergola
  or pavilion on it), at least 8 m above the street, and flat around it (six of eight neighbours at the same height).
  The trace looks past World Partition HLOD stand-ins and hidden actors. Ryan's tower is excluded by the clearance
  check's protected area.
- On those roofs it places, deterministically per point, HVAC units, ducts, cooling towers behind louvre fins, water
  tanks, antennas and masts, window-cleaning cranes (roofs over 40 m), terraces with planters, and a helipad on the
  highest one or two roofs with room. Every spot is checked at roof level with a 4 m margin through
  city_clear.Clearance(own_prefix="rtopx_"), so it stays clear of stairs, hatches and the existing plant, checked at
  its real yaw, checked to sit wholly on the roof slab, and claims its own boxes so nothing piles up.
- Photoreal pass (Dec 12): every piece is a mesh built here at run time (in memory, never saved): chamfered HVAC
  cabinets with coil faces and guarded fans, louvred cooling towers on steel, a water tank on a braced stand with a
  caged ladder, ducts on stands, a BMU crane with a truss jib and cradle, lattice antenna masts with panels, a
  helipad deck with markings and green edge lights, and terrace planters with pavers and slatted screens planted
  with the pack shrub (SM_ext_shrub). No engine cubes, cylinders or spheres, no people, no logos; greys, galvanised
  steel, white and black only.
- Parapets with coping are already on every roof it dresses (building_kit, building_types and city_enterable build
  them), so it adds none.
- Instanced: one actor per part across the whole city.

Run in the live editor (PC session only):
    py "Scripts/city_rooftops.py"
Log: city_rooftops.txt next to this script.
"""
import math
import os
import random
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_plan as CP  # noqa: E402
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "rtopx_"
FOLDER = "City/Rooftops"
ASSETS = "/Game/City/Rooftops"

STEP = 1000.0            # scan lattice (10 m)
ROOF_MIN = 800.0         # a roof must be at least this far above street G
ROOF_PREFIXES = ("hqk_", "bldk_", "entx_")   # roofs this job dresses (towx_ roofs are already finished)
# the roof slab itself: building_kit.plate() and city_enterable batch it under the key "rooftop"; a hit on a terrace
# deck, lawn, pergola or pavilion roof (job 23's, also bldk_) is not roof, so nothing lands on top of those
ROOF_SURFACE = re.compile(r"_rooftop(_\d+)?$")
CRANE_MIN = 4000.0       # window-cleaning cranes only on roofs this far above the street
FLAT_TOL = 60.0          # neighbours count as the same roof within this
FLAT_R = 320.0           # neighbour sampling radius
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 400.0           # keep 4 m clear of any roof stair or hatch
SEED = 3333

L = []
placed = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms):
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    def __init__(self):
        self.q = {}

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, s=1.0):
        self.q.setdefault((key, sm), (mat, []))[1].append(xform(x, y, z, yaw, s))

    def flush(self):
        n = 0
        for (key, mesh), (mat, ts) in self.q.items():
            ism_actor(key, mesh, [mat], ts)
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
    # check first: load_asset on a missing path logs "Failed to find object" on every first run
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
    """Flat PBR materials, all greys, whites and blacks (no browns), plus the two warning-light colours."""
    return {
        "concrete": make_mat("M_Roof_Concrete", (0.58, 0.58, 0.58), 0.85, 0.0),    # ballast blocks, pavers
        "planter": make_mat("M_Roof_Planter", (0.50, 0.50, 0.49), 0.80, 0.0),      # honed precast planters
        "paint": make_mat("M_Roof_Paint", (0.62, 0.63, 0.64), 0.42, 0.25),         # factory-painted plant cabinets
        "frp": make_mat("M_Roof_FRP", (0.68, 0.69, 0.68), 0.55, 0.0),              # cooling tower casing
        "galv": make_mat("M_Roof_Galv", (0.56, 0.57, 0.59), 0.38, 1.0),            # galvanized steel
        "dark": make_mat("M_Roof_DarkMetal", (0.045, 0.047, 0.050), 0.40, 0.85),   # coils, louvres, frames
        "black": make_mat("M_Roof_Black", (0.012, 0.012, 0.014), 0.50, 0.30),      # fans, guards, insulation
        "white": make_mat("M_Roof_White", (0.78, 0.78, 0.77), 0.45, 0.0),          # crane, pad markings, panels
        "composite": make_mat("M_Roof_Composite", (0.40, 0.41, 0.42), 0.55, 0.0),  # bench slats (no wood)
        "soil": make_mat("M_Roof_Soil", (0.025, 0.025, 0.026), 0.95, 0.0),
        "pad": make_mat("M_Roof_PadDeck", (0.10, 0.10, 0.11), 0.80, 0.0),          # helipad non-slip deck
        "red": make_mat("M_Roof_RedLight", (0.75, 0.04, 0.03), 0.40, 0.0, emit=2.6),
        "green": make_mat("M_Roof_PadLight", (0.06, 0.70, 0.14), 0.40, 0.0, emit=3.0),
    }


# ------------------------------------------------------------------ generated meshes (no engine primitives)
# Every roof piece is a real mesh built once from raw triangles (the static mesh description recipe of
# street_life.build_mesh, copied here: nothing is imported across jobs): chamfered cabinets that catch a line of light
# on every edge, louvre blades, fan shrouds with wire guards, lathed tanks and stacks, trusses and ladders. Each mesh
# carries one material; a piece is a few meshes placed with one transform.
FLIP = True      # triangle winding of the generated meshes (as street_life.py)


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

        def P(x, y, z):
            return (o[0] + x, o[1] + y, o[2] + z)
        for s in (-1.0, 1.0):
            self.quad([P(s * a, -B, -C), P(s * a, B, -C), P(s * a, B, C), P(s * a, -B, C)], face)
            self.quad([P(-A, s * b, -C), P(A, s * b, -C), P(A, s * b, C), P(-A, s * b, C)], face)
            self.quad([P(-A, -B, s * c), P(A, -B, s * c), P(A, B, s * c), P(-A, B, s * c)], face)
        if e <= 0.0:
            return self
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                self.quad([P(s1 * a, s2 * B, -C), P(s1 * A, s2 * b, -C),
                           P(s1 * A, s2 * b, C), P(s1 * a, s2 * B, C)], face)
                self.quad([P(s1 * a, -B, s2 * C), P(s1 * A, -B, s2 * c),
                           P(s1 * A, B, s2 * c), P(s1 * a, B, s2 * C)], face)
                self.quad([P(-A, s1 * b, s2 * C), P(-A, s1 * B, s2 * c),
                           P(A, s1 * B, s2 * c), P(A, s1 * b, s2 * C)], face)
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                for s3 in (-1.0, 1.0):
                    i = [self._vert(P(s1 * a, s2 * B, s3 * C)), self._vert(P(s1 * A, s2 * b, s3 * C)),
                         self._vert(P(s1 * A, s2 * B, s3 * c))]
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

    def annulus(self, cx, cy, z, ro, ri, n=48, up=1.0):
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            self.quad([(cx + ri * c0, cy + ri * s0, z), (cx + ro * c0, cy + ro * s0, z),
                       (cx + ro * c1, cy + ro * s1, z), (cx + ri * c1, cy + ri * s1, z)], ("dir", (0.0, 0.0, up)))
        return self

    def tube(self, cx, cy, z0, z1, ro, ri, n=24):
        """A hollow round wall (a fan shroud, a hoop): outside, inside, top and bottom rims."""
        self.lathe(cx, cy, [(z0, ro), (z1, ro)], n, top=False)
        self.lathe(cx, cy, [(z0, ri), (z1, ri)], n, top=False, inner=True)
        self.annulus(cx, cy, z1, ro, ri, n, 1.0)
        self.annulus(cx, cy, z0, ro, ri, n, -1.0)
        return self

    def ring_bars(self, cx, cy, z, r, w, n=24):
        """A wire ring of n straight bars (fan guards, ladder cage hoops)."""
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1.04) / n
            self.bar((cx + r * math.cos(a0), cy + r * math.sin(a0), z),
                     (cx + r * math.cos(a1), cy + r * math.sin(a1), z), w)
        return self


def mesh_asset(name, md):
    """A static mesh asset ASSETS/name from an MD (recipe of street_life.build_mesh, with MD's facing rule)."""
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


def louvre_panel(w, h, n, depth=8.0, tilt=40.0):
    """A louvre grille in the y-z plane facing +x, centred on y 0, z 0..h: a frame and n blades tilted down-out."""
    md = MD()
    f = 4.0
    md.box(-depth / 2, depth / 2, -w / 2, -w / 2 + f, 0.0, h, 0.6)
    md.box(-depth / 2, depth / 2, w / 2 - f, w / 2, 0.0, h, 0.6)
    md.box(-depth / 2, depth / 2, -w / 2, w / 2, 0.0, f, 0.6)
    md.box(-depth / 2, depth / 2, -w / 2, w / 2, h - f, h, 0.6)
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    step = (h - 2 * f) / n
    for i in range(n):
        z = f + (i + 0.5) * step
        md.prism((0.0, -w / 2 + f, z), (0.0, w / 2 - f, z), (c * depth * 0.55, 0.0, -s * depth * 0.55),
                 (s * 0.4, 0.0, c * 0.4))
    return md


def fan_guard(r, z, w=0.8, rings=3, spokes=8):
    md = MD()
    for k in range(1, rings + 1):
        md.ring_bars(0.0, 0.0, z, r * k / rings, w, 12 + 8 * k)
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        md.bar((0.0, 0.0, z), (r * math.cos(a), r * math.sin(a), z), w)
    return md


def fan_rotor(r, z, blades=5):
    md = MD()
    md.cyl(0.0, 0.0, z - 3.0, z + 3.0, r * 0.18, 16, True, True)
    for k in range(blades):
        a = 360.0 * k / blades
        blade = MD().prism((r * 0.15, 0.0, 0.0), (r * 0.95, 0.0, 0.0), (0.0, r * 0.16, r * 0.06), (0.0, -0.25, 0.65))
        md.add(blade, (0.0, 0.0, z), yaw=a)
    return md


def ladder(z0, z1, wid=45.0, cage_from=None, ext=100.0):
    """A ladder in the y-z plane at x 0: two rails (running ext past the top as grab rails), rungs every 30 cm, a hoop
    cage (behind it, +x) from cage_from up."""
    md = MD()
    for sy in (-wid / 2, wid / 2):
        md.box(-2.0, 2.0, sy - 3.0, sy + 3.0, z0, z1 + ext, 0.4)
    z = z0 + 30.0
    while z < z1:
        md.bar((0.0, -wid / 2, z), (0.0, wid / 2, z), 2.2)
        z += 30.0
    if cage_from is not None:
        z = cage_from
        while z <= z1 + ext - 10.0:
            for k in range(8):                                  # a hoop: half circle behind the ladder
                a0, a1 = math.pi * k / 8, math.pi * (k + 1) / 8
                r = 36.0
                md.bar((r * math.sin(a0), r * math.cos(a0), z), (r * math.sin(a1), r * math.cos(a1), z), 1.6)
            z += 75.0
        for a in (0.25, 0.5, 0.75):                             # vertical cage straps
            sx, sy = 36.0 * math.sin(math.pi * a), 36.0 * math.cos(math.pi * a)
            md.box(sx - 1.0, sx + 1.0, sy - 2.0, sy + 2.0, cage_from, z1 + ext - 10.0, 0.3)
    return md


def handrail(pts, z, h=107.0, post_step=150.0):
    """Posts and a top and a mid rail along a polyline at deck level z."""
    md = MD()
    for (p0, p1) in zip(pts[:-1], pts[1:]):
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(1, int(ln // post_step))
        for i in range(n + 1):
            t = i / float(n)
            x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
            md.box(x - 2.0, x + 2.0, y - 2.0, y + 2.0, z, z + h, 0.4)
        for hz in (h, h * 0.5):
            md.bar((p0[0], p0[1], z + hz), (p1[0], p1[1], z + hz), 3.5)
    return md


# ---- the pieces' meshes (local frame: x along the piece, base at z 0, centred on x 0, y 0)
def m_hvac():
    """Packaged rooftop unit, 240 x 160 x 119 cm: a painted chamfered cabinet with panel seams and handles on galvanized
    skids, condenser coils behind louvre grilles on the back half, two fans in shrouds under wire guards on top,
    insulated refrigerant lines out of the front end down into the roof."""
    cab = MD().box(-118, 118, -78, 78, 10, 105, 2.0).box(-120, 120, -80, 80, 105, 109, 1.5)
    for sy in (-1.0, 1.0):
        for x in (-80.0, -20.0):                                # access panel seams (proud cover strips)
            cab.box(x - 1.0, x + 1.0, sy * 78.0 - 0.6, sy * 78.0 + 0.6, 14, 101, 0.3)
        for x in (-95.0, -45.0):                                # panel handles
            cab.bar((x, sy * 79.5, 52.0), (x + 14.0, sy * 79.5, 52.0), 2.0)
    skid = MD()
    for sy in (-60.0, 60.0):
        skid.box(-120, 120, sy - 6.0, sy + 6.0, 0, 10, 0.8)
    coil = MD()
    for sy in (-1.0, 1.0):
        coil.add(louvre_panel(110.0, 82.0, 12), (56.0, sy * 79.0, 18.0), yaw=90.0 * sy)
    coil.add(louvre_panel(148.0, 82.0, 12), (119.0, 0.0, 18.0))
    fan = MD()
    for fx in (28.0, 88.0):
        fan.tube(fx, 0.0, 109.0, 119.0, 36.0, 33.0)
        fan.add(fan_guard(33.0, 119.5), (fx, 0.0, 0.0))
        fan.add(fan_rotor(30.0, 113.0), (fx, 0.0, 0.0))
    for sy in (-14.0, 14.0):                                    # insulated lines out of the front end, down to the roof
        fan.bar((-118.0, sy, 40.0), (-136.0, sy, 40.0), 5.0)
        fan.bar((-136.0, sy, 42.5), (-136.0, sy, 2.0), 5.0)
        fan.box(-142, -130, sy - 6.0, sy + 6.0, 0, 3, 0.5)       # pipe support block
    return [("hvac_cabinet", cab, "paint"), ("hvac_skid", skid, "galv"), ("hvac_coil", coil, "dark"),
            ("hvac_fan", fan, "black")]


def m_cooling():
    """Induced-draft cooling tower, 306 x 306 x 336 cm: galvanized legs and base beams, an FRP basin, inlet louvres on
    all four sides, a ribbed FRP casing with corner posts, a top deck with a flared fan stack, a guard over the fan, a
    ladder up one side and a handrail round the deck."""
    body = MD().box(-150, 150, -150, 150, 42, 80, 1.5).box(-150, 150, -150, 150, 172, 260, 1.5)
    body.box(-153, 153, -153, 153, 260, 266, 1.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            body.box(sx * 150 - 6, sx * 150 + 6, sy * 150 - 6, sy * 150 + 6, 42, 260, 1.0)
    for k in range(-2, 3):                                      # casing ribs, 50 cm apart, on all four faces
        c = k * 50.0
        for s in (-1.0, 1.0):
            body.box(s * 150 - 1.2, s * 150 + 1.2, c - 2.0, c + 2.0, 174, 258, 0.4)
            body.box(c - 2.0, c + 2.0, s * 150 - 1.2, s * 150 + 1.2, 174, 258, 0.4)
    body.lathe(0.0, 0.0, [(266.0, 118.0), (290.0, 112.0), (318.0, 114.0), (336.0, 122.0)], 32, top=False)
    body.lathe(0.0, 0.0, [(266.0, 115.0), (290.0, 109.0), (318.0, 111.0), (336.0, 119.0)], 32, top=False, inner=True)
    body.annulus(0.0, 0.0, 336.0, 122.0, 119.0, 32)
    louv = MD()
    for k in range(4):
        louv.add(louvre_panel(276.0, 90.0, 9, depth=10.0), _apply(_rot(90.0 * k), (151.0, 0.0, 82.0)), yaw=90.0 * k)
    steel = MD()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            steel.box(sx * 140 - 6, sx * 140 + 6, sy * 140 - 6, sy * 140 + 6, 0, 30, 0.6)
    for s in (-1.0, 1.0):
        steel.box(-150, 150, s * 140 - 6, s * 140 + 6, 30, 42, 0.6)
        steel.box(s * 140 - 6, s * 140 + 6, -150, 150, 30, 42, 0.6)
    steel.add(fan_guard(116.0, 337.0, w=1.2, rings=4, spokes=12))
    steel.add(ladder(0.0, 266.0, cage_from=None), (160.0, 90.0, 0.0))
    steel.add(handrail([(-150, -150), (150, -150), (150, 150), (-150, 150), (-150, -150)], 266.0))
    rotor = fan_rotor(108.0, 300.0, blades=6)
    return [("cool_body", body, "frp"), ("cool_louvre", louv, "dark"), ("cool_steel", steel, "galv"),
            ("cool_fan", rotor, "black")]


def m_tank():
    """Water tank, r 95, 372 cm tall: a steel shell with a domed top, three hoops, a manway and a vent; on a steel stand
    with a ring beam and cross bracing; a caged ladder up the side."""
    shell = MD()
    prof = [(122.0, 95.0), (330.0, 95.0)]
    for k in range(1, 7):                                       # elliptical dome, 42 cm rise
        a = math.pi / 2 * k / 6
        prof.append((330.0 + 42.0 * math.sin(a), 95.0 * math.cos(a) if k < 6 else 0.0))
    shell.lathe(0.0, 0.0, prof[:-1], 32, top=False, bottom=True)
    shell.disc(0.0, 0.0, prof[-2][0], prof[-2][1], 32, 1.0)
    for z in (170.0, 230.0, 290.0):
        shell.tube(0.0, 0.0, z, z + 5.0, 97.0, 94.0, 32)
    shell.cyl(0.0, 0.0, 368.0, 378.0, 22.0, 20)
    shell.cyl(40.0, 30.0, 360.0, 384.0, 5.0, 12)
    shell.bar((40.0, 30.0, 384.0), (40.0, 44.0, 392.0), 9.0)
    shell.bar((40.0, 44.0, 392.0), (40.0, 52.0, 380.0), 9.0)
    stand = MD()
    corners = [(-62.0, -62.0), (62.0, -62.0), (62.0, 62.0), (-62.0, 62.0)]
    for (x, y) in corners:
        stand.box(x - 7, x + 7, y - 7, y + 7, 4, 122, 0.8)
        stand.box(x - 15, x + 15, y - 15, y + 15, 0, 4, 0.6)
    for i in range(4):
        (x0, y0), (x1, y1) = corners[i], corners[(i + 1) % 4]
        stand.bar((x0, y0, 10.0), (x1, y1, 112.0), 5.0)
        stand.bar((x1, y1, 10.0), (x0, y0, 112.0), 5.0)
        stand.bar((x0, y0, 116.0), (x1, y1, 116.0), 10.0)
    stand.add(ladder(0.0, 330.0, cage_from=210.0, ext=60.0), (108.0, 0.0, 0.0))
    return [("tank_shell", shell, "galv"), ("tank_stand", stand, "dark")]


def m_duct(ln):
    """Rectangular duct run ln long, 80 x 70: galvanized sections with flanges every 120 cm, a riser down into the roof
    at one end and an exhaust riser with a rain hood at the other, on dark strut stands."""
    duct = MD()
    n = max(2, int(round(ln / 120.0)))
    step = ln / n
    for i in range(n):
        x0 = -ln / 2 + i * step
        duct.box(x0 + 0.5, x0 + step - 0.5, -40, 40, 40, 110, 1.0)
    for i in range(n + 1):
        x = -ln / 2 + i * step
        duct.box(x - 2.0, x + 2.0, -43, 43, 37, 113, 0.6)
    duct.box(-ln / 2 - 80, -ln / 2, -40, 40, 0, 110, 1.0)            # riser down into the roof
    duct.box(-ln / 2 - 83, -ln / 2 + 3, -43, 43, 0, 4, 0.6)           # its curb
    duct.box(ln / 2, ln / 2 + 80, -40, 40, 40, 150, 1.0)             # exhaust riser
    duct.box(ln / 2 - 15, ln / 2 + 95, -55, 55, 168, 176, 1.0)       # rain hood
    for sx in (ln / 2 + 4, ln / 2 + 76):
        for sy in (-36.0, 36.0):
            duct.box(sx - 2.0, sx + 2.0, sy - 2.0, sy + 2.0, 150, 168, 0.3)
    supp = MD()
    m = max(2, int(ln // 180.0) + 1)
    for i in range(m):
        x = -ln / 2 + 40.0 + (ln - 80.0) * i / (m - 1)
        for sy in (-48.0, 48.0):
            supp.box(x - 2.0, x + 2.0, sy - 2.0, sy + 2.0, 4, 40, 0.3)
            supp.box(x - 10, x + 10, sy - 10, sy + 10, 0, 4, 0.5)
        supp.box(x - 2.5, x + 2.5, -52, 52, 34, 39.5, 0.3)
    return [(f"duct_{int(ln)}", duct, "galv"), (f"duct_stand_{int(ln)}", supp, "dark")]


def m_antenna(h):
    """Telecom mast h tall: a ballast frame with four concrete blocks, a tapered galvanized pole, a triangular head
    frame with three sector panels, a small dish, and a red aviation light on top."""
    mast = MD().box(-60, 60, -60, 60, 0, 10, 1.0)
    mast.lathe(0.0, 0.0, [(10.0, 9.0), (h * 0.6, 7.0), (h, 5.0)], 16, top=True)
    for k in range(3):
        a0, a1 = math.radians(90 + 120 * k), math.radians(90 + 120 * (k + 1))
        for z in (h * 0.72, h * 0.86):
            mast.bar((36 * math.cos(a0), 36 * math.sin(a0), z), (36 * math.cos(a1), 36 * math.sin(a1), z), 4.0)
            mast.bar((0.0, 0.0, z), (36 * math.cos(a0), 36 * math.sin(a0), z), 3.0)
    mast.bar((0.0, 0.0, h * 0.5), (28.0, 0.0, h * 0.5), 4.0)
    mast.cyl(0.0, 0.0, h, h + 6.0, 7.0, 12)
    ballast = MD()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            ballast.box(sx * 38 - 18, sx * 38 + 18, sy * 38 - 18, sy * 38 + 18, 10, 26, 1.5)
    panels = MD()
    for k in range(3):
        a = 90 + 120 * k + 60
        panels.add(MD().box(-6, 6, -15, 15, -70, 70, 2.0), _apply(_rot(a), (42.0, 0.0, h * 0.79)), yaw=a)
    dish = MD().lathe(0.0, 0.0, [(0.0, 30.0), (4.0, 29.0), (9.0, 22.0), (12.0, 0.0)], 24, top=False, bottom=True)
    panels.add(dish, (30.0, 0.0, h * 0.5), pitch=90.0)
    light = MD().lathe(0.0, 0.0, [(h + 6.0, 6.0), (h + 12.0, 6.5), (h + 18.0, 4.0), (h + 20.0, 0.0)], 16, top=False)
    return [(f"ant_mast_{int(h)}", mast, "galv"), ("ant_ballast", ballast, "concrete"),
            (f"ant_panel_{int(h)}", panels, "white"), (f"ant_light_{int(h)}", light, "red")]


def m_crane():
    """Building maintenance unit (window-cleaning crane): a slewing base, a white mast, a triangular truss jib with a
    counterweight on its tail, and a cradle with rails hanging from two cables at the tip."""
    white = MD().lathe(0.0, 0.0, [(40.0, 20.0), (600.0, 17.0)], 20, top=True)
    for y in (-22.0, 22.0):
        white.bar((-250.0, y, 600.0), (600.0, y, 600.0), 7.0)
    white.bar((-250.0, 0.0, 660.0), (600.0, 0.0, 660.0), 7.0)
    x = -250.0
    while x < 600.0:
        for y in (-22.0, 22.0):
            white.bar((x, y, 600.0), (x + 50.0, 0.0, 660.0), 4.0)
            white.bar((x + 50.0, 0.0, 660.0), (x + 100.0, y, 600.0), 4.0)
        white.bar((x, -22.0, 600.0), (x, 22.0, 600.0), 3.5)
        x += 100.0
    cradle = MD().box(-120, 120, -35, 35, 0, 6, 1.0)             # the cradle, hung at x 560
    for y in (-33.0, 33.0):
        cradle.box(-120, 120, y - 1.5, y + 1.5, 6, 21, 0.3)      # toe boards
        cradle.bar((-118.0, y, 106.0), (118.0, y, 106.0), 4.0)
        cradle.bar((-118.0, y, 56.0), (118.0, y, 56.0), 3.0)
        for cx in (-118.0, -40.0, 40.0, 118.0):
            cradle.box(cx - 2, cx + 2, y - 2, y + 2, 6, 108, 0.3)
    for cx in (-118.0, 118.0):
        cradle.bar((cx, -33.0, 106.0), (cx, 33.0, 106.0), 4.0)
    white.add(cradle, (560.0, 0.0, 230.0))
    dark = MD().box(-70, 70, -70, 70, 0, 40, 2.0)
    dark.box(-245, -135, -35, 35, 604, 674, 2.0)                 # counterweight on the tail
    for cx in (440.0, 680.0):
        dark.bar((cx, 0.0, 345.0), (cx, 0.0, 598.0), 1.6)        # cables
    dark.box(520, 600, -6, 6, 588, 600, 0.5)                     # trolley under the jib
    return [("crane_white", white, "white"), ("crane_dark", dark, "dark")]


def m_terrace():
    """A small roof terrace 440 cm square: precast pavers with open joints, four planters with a coping
    and soil (the shrubs are the level's strap-leaf shrub mesh), and a bench of composite slats on a black frame."""
    pave = MD()
    for i in range(4):
        for j in range(4):
            x0, y0 = -220.0 + i * 110.0, -220.0 + j * 110.0
            pave.box(x0 + 1.0, x0 + 109.0, y0 + 1.0, y0 + 109.0, 0.0, 5.0, 0.6)
    pots, soil = MD(), MD()
    for (lx, ly) in ((-170.0, -170.0), (170.0, -170.0), (170.0, 170.0), (-170.0, 170.0)):
        pots.box(lx - 30, lx + 30, ly - 30, ly + 30, 5, 56, 1.0)
        pots.box(lx - 33, lx + 33, ly - 33, ly - 27, 56, 61, 0.8)          # coping, four rails butted at the corners
        pots.box(lx - 33, lx + 33, ly + 27, ly + 33, 56, 61, 0.8)
        pots.box(lx - 33, lx - 27, ly - 27, ly + 27, 56, 61, 0.8)
        pots.box(lx + 27, lx + 33, ly - 27, ly + 27, 56, 61, 0.8)
        soil.box(lx - 27, lx + 27, ly - 27, ly + 27, 53, 58.5, 0.3)
    slats, frame = MD(), MD()
    for k in range(5):
        y = -38.0 + k * 9.0
        slats.box(-100, 100, y, y + 7.0, 42, 45, 0.6)
    for k in range(3):
        z = 58.0 + k * 10.0
        slats.box(-100, 100, -44, -41, z, z + 7.0, 0.6)
    for x in (-85.0, 85.0):
        frame.box(x - 2.5, x + 2.5, -40, 8, 5, 42, 0.4)
        frame.box(x - 2.5, x + 2.5, -46, -41, 5, 88, 0.4)
    return [("terr_pavers", pave, "concrete"), ("terr_planter", pots, "planter"), ("terr_soil", soil, "soil"),
            ("terr_slats", slats, "composite"), ("terr_frame", frame, "black")]


def m_helipad():
    """Helipad, r 600: a non-slip deck with a chamfered edge, a white perimeter line, a touchdown ring and an H, and 12
    green perimeter lights."""
    deck = MD().lathe(0.0, 0.0, [(0.0, 596.0), (2.0, 600.0), (8.0, 600.0), (10.0, 597.0)], 64, top=True)
    mark = MD().annulus(0.0, 0.0, 10.3, 575.0, 545.0, 64).annulus(0.0, 0.0, 10.3, 330.0, 300.0, 48)
    mark.box(-160, -100, -180, 180, 10.0, 10.6, 0.0).box(100, 160, -180, 180, 10.0, 10.6, 0.0)
    mark.box(-100, 100, -30, 30, 10.0, 10.6, 0.0)
    lights = MD()
    for a in range(12):
        ang = math.radians(a * 30.0)
        lights.lathe(587.0 * math.cos(ang), 587.0 * math.sin(ang), [(10.0, 7.0), (14.0, 6.5), (17.0, 3.0), (18.0, 0.0)],
                     12, top=False)
    return [("pad_deck", deck, "pad"), ("pad_mark", mark, "white"), ("pad_light", lights, "green")]


def build_meshes():
    """Every roof piece's meshes, as {piece: [(part key, mesh, material key)]}."""
    out = {}
    specs = [("hvac", m_hvac()), ("cooling", m_cooling()), ("tank", m_tank()), ("crane", m_crane()),
             ("terrace", m_terrace()), ("helipad", m_helipad())]
    specs += [(f"duct{int(ln)}", m_duct(ln)) for ln in DUCT_LENGTHS]
    specs += [(f"ant{int(h)}", m_antenna(h)) for h in ANT_HEIGHTS]
    for piece, parts in specs:
        out[piece] = []
        for key, md, mk in parts:
            name = "SM_Roof_" + "".join(w.capitalize() for w in key.split("_"))
            if name not in MESH_TRIS:
                MESHES[name] = mesh_asset(name, md)
            out[piece].append((key, MESHES[name], mk))
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))
    return out


MESHES = {}
DUCT_LENGTHS = (360.0, 480.0, 600.0)
ANT_HEIGHTS = (700.0, 850.0, 1000.0)
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"     # the level's ~1 m strap-leaf shrub, pivot at the soil


# ------------------------------------------------------------------ ground
_IGN = []


def hidden_actors():
    """Actors the roof traces look through: every actor whose meshes are all hidden (jobs hide old buildings and keep
    their collision on). Our own are all destroyed before the scan."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): the same downward complex trace as Clearance.ground(), past World
    Partition's HLOD stand-ins (the first hit over the city was the HLOD landscape proxy at z 0, 38 m over the streets)
    and hidden actors; this job's own pieces are all destroyed at the start and only spawned at the end."""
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


def is_roof(label):
    """A roof slab this job dresses (see ROOF_SURFACE): not a tower's, not a deck, pergola or pavilion on it."""
    return label.startswith(ROOF_PREFIXES) and ROOF_SURFACE.search(label) is not None


def supported(clear, x, y, z, r):
    """True when the roof under a piece of radius r is all at height z: 8 samples on the rim and 4 halfway in, each
    within FLAT_TOL and on the roof slab. Stops a piece hanging off a stair headhouse, a narrow roof or onto a terrace
    deck (the scan only samples at FLAT_R)."""
    for k in range(12):
        rr = r if k < 8 else r * 0.5
        a = math.radians(k * 45.0 if k < 8 else (k - 8) * 90.0 + 45.0)
        zn, who = roof_at(clear, x + rr * math.cos(a), y + rr * math.sin(a))
        if zn is None or abs(zn - z) > FLAT_TOL or not is_roof(who):
            return False
    return True


def seed_of(x, y):
    return (int(round(x)) * 73856093) ^ (int(round(y)) * 19349663) ^ SEED


# ------------------------------------------------------------------ roof pieces
# (piece, half-extents along its own x and y, height): the box each is checked and claimed with, at its yaw
PIECES = {
    "hvac": (145.0, 85.0, 125.0),
    "cooling": (175.0, 160.0, 380.0),
    "tank": (150.0, 100.0, 400.0),
    "terrace": (225.0, 225.0, 140.0),
    "duct360": (315.0, 60.0, 180.0),
    "duct480": (375.0, 60.0, 180.0),
    "duct600": (435.0, 60.0, 180.0),
    "crane": (700.0, 75.0, 680.0),
    "helipad": (605.0, 605.0, 20.0),
}
for _h in ANT_HEIGHTS:
    PIECES[f"ant{int(_h)}"] = (65.0, 65.0, _h + 25.0)


def footprint(kind, x, y, yaw):
    """World box (x0, x1, y0, y1) of a piece at yaw (a multiple of 90: roof plant lines up with the building)."""
    hx, hy, _h = PIECES[kind]
    if int(round(yaw / 90.0)) % 2:
        hx, hy = hy, hx
    if kind == "crane":                                       # the jib runs out along +x only; the tail is short
        r = _apply(_rot(yaw), (1.0, 0.0, 0.0))
        xs = [x + r[0] * -260.0, x + r[0] * 690.0]
        ys = [y + r[1] * -260.0, y + r[1] * 690.0]
        return (min(xs) - 75.0, max(xs) + 75.0, min(ys) - 75.0, max(ys) + 75.0)
    return (x - hx, x + hx, y - hy, y + hy)


# the helipad deck is 20 cm, but city_clear drops any box thinner than SURFACE_H (40 cm) as ground, so its claim
# would vanish and later plant could land through the deck: it checks and claims the 2.2 m of headroom over it
CLAIM_H = {"helipad": 220.0}


def claim_h(kind):
    """Height a piece is checked and claimed with: its own, the CLAIM_H headroom, never under SURFACE_H."""
    return max(PIECES[kind][2], CLAIM_H.get(kind, 0.0), CC.SURFACE_H + 1.0)


def place(b, clear, MS, kind, x, y, z, yaw, rng, support_r=None):
    """Check the piece's box at roof level (4 m margin: stairs, hatches, the plant already there), check the roof is
    flat under it, then place its meshes and claim the box. False when it doesn't fit."""
    x0, x1, y0, y1 = footprint(kind, x, y, yaw)
    h = claim_h(kind)
    if not clear.is_clear(x0, x1, y0, y1, z + 1.0, z + h, margin=MARGIN,
                          what=f"{kind} on roof at ({x:.0f},{y:.0f},{z:.0f})"):
        return False
    r = support_r if support_r is not None else math.hypot(x1 - x0, y1 - y0) / 2.0
    if not supported(clear, x, y, z, r):
        return False
    for key, sm, mk in MS[kind]:
        b.mesh(key, sm, MAT[mk], x, y, z, yaw)
    if kind == "terrace" and SHRUB_OK[0]:                     # a shrub in every planter
        for (lx, ly) in ((-170.0, -170.0), (170.0, -170.0), (170.0, 170.0), (-170.0, 170.0)):
            wx, wy = local(x, y, yaw, lx, ly)
            b.mesh("terr_shrub", SHRUB, None, wx, wy, z + 58.5, rng.uniform(0.0, 360.0), rng.uniform(0.48, 0.58))
    clear.claim(x0, x1, y0, y1, z + 1.0, z + h)
    name = "antenna" if kind.startswith("ant") else ("duct" if kind.startswith("duct") else kind)
    placed[name] = placed.get(name, 0) + 1
    return True


MAT = {}


# ------------------------------------------------------------------ scan
def scan(clear):
    x0, x1 = -55330.0, -7330.0
    y0, y1 = -37500.0, 25500.0
    cand = []
    nx = int((x1 - x0) / STEP)
    ny = int((y1 - y0) / STEP)
    for i in range(nx):
        x = x0 + (i + 0.5) * STEP
        for j in range(ny):
            y = y0 + (j + 0.5) * STEP
            z, who = roof_at(clear, x, y)
            if z is None or z < CP.G + ROOF_MIN or not is_roof(who):
                continue
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))[0]
                if zn is not None and abs(zn - z) <= FLAT_TOL:
                    good += 1
            if good >= FLAT_NEED:
                cand.append((z, x, y))
    cand.sort(key=lambda c: (-c[0], c[1], c[2]))
    log(f"roof candidates: {len(cand)} flat points on {', '.join(ROOF_PREFIXES)} roofs")
    return cand


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    MAT.update(build_materials())
    SHRUB_OK[0] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not SHRUB_OK[0]:
        log(f"{SHRUB} not found: the terrace planters get soil only")
    MS = build_meshes()
    b = Batch()
    cand = scan(clear)
    # a helipad on the highest one or two roofs with room (at least 100 m apart)
    pads = []
    for (z, x, y) in cand:
        if len(pads) >= 2:
            break
        if any(math.hypot(x - px, y - py) < 10000.0 for px, py in pads):
            continue
        if place(b, clear, MS, "helipad", x, y, z, 0.0, random.Random(seed_of(x, y)), support_r=650.0):
            pads.append((x, y))
            log(f"helipad on roof at ({x:.0f},{y:.0f},{z:.0f})")
    if not pads:
        log("no flat roof with room for a helipad")

    pad_r = PIECES["helipad"][0] + MARGIN                # the pad's own point and its 4 m apron take no plant
    for (z, x, y) in cand:
        if any(abs(x - px) <= pad_r and abs(y - py) <= pad_r for px, py in pads):
            continue
        rng = random.Random(seed_of(x, y))
        yaw = 90.0 * rng.randrange(4)                 # plant lines up with the building (the grid is axis-aligned)
        table = [("hvac", 3), ("duct", 2), ("cooling", 1), ("tank", 2), ("terrace", 1), ("ant", 1)]
        if z - CP.G >= CRANE_MIN:
            table.append(("crane", 1))
        r = rng.uniform(0.0, sum(w for _, w in table))
        kind = table[-1][0]
        for k, w in table:
            r -= w
            if r <= 0.0:
                kind = k
                break
        if kind == "duct":
            kind = f"duct{int(rng.choice(DUCT_LENGTHS))}"
        elif kind == "ant":
            kind = f"ant{int(rng.choice(ANT_HEIGHTS))}"
        place(b, clear, MS, kind, x, y, z, yaw, rng, support_r=300.0 if kind == "crane" else None)

    b.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"skipped {clear.skipped} spots that were not clear")


SHRUB_OK = [False]


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass

