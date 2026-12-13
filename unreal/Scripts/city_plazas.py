"""city_plazas: plazas and pocket parks on the free block corners, and the AXIS median (job 25 of the office swarm).

SWARM.md job 25, word for word:
"Plazas and pocket parks: stone paving a step above the sidewalk, planters with real trees and low shrubs, a water
feature or two (shallow reflecting pool, jets), seating walls, light bollards, a sculpture in steel or stone on the
bigger ones. **Where:** the front corners of every block where the corner is clear (a 20-35 m square at the street
corner, inside the block line), and the AXIS boulevard's central median west of the Paseo. Not on growth blocks
(job 30)."

What it does (prefix plzx_, folder City/Plazas, materials in /Game/City/Plazas):
- Additions only. Destroys only its own plzx_ actors at the start. Removes: nothing. Never saves.
- For every block that is not a growth block, at each of its four corners it tries a 35, 30, 25 then 20 m square set
  inside the block line, and keeps the largest one city_clear says is clear (a podium or tower makes it shrink or
  skip, and the skip is logged). Everything it builds there stays inside that square.
- The square (Dec 12 photoreal pass):
  - Paving one step above the sidewalk: a herringbone stone field with real joints (the Paseo's world-mapped paver,
    M_Lifex_PaverField), split into bays by flush dark bluestone bands, inside a 40 cm pale granite kerb that forms
    the step on every side.
  - Planters along the two inner edges: hollow precast concrete walls with an overhanging coping, soil set below
    the rim, low shrubs and a few white flowering clumps, and a real tree in each (root flare, forked trunk, limbs,
    twigs and leaf-card clusters, the street-tree kit of street_life.py), sized to the planter with the crown
    allowed a short overhang past the inner edge high above the paving (that airspace is checked clear and claimed).
  - Seating walls: honed concrete with an overhanging stone seat and a warm LED line in the shadow under it.
  - Light bollards along the two street edges: base plate, dark body, a recessed glowing band and a cap.
  - On 30 and 35 m squares, a reflecting pool (stone walls, granite coping, dark slate floor, still dark water,
    an LED line under the coping, steel nozzles and translucent water jets with splash rings), or on some 35 m
    squares a polished steel sculpture of two interlocking rings on a granite plinth with a shadow gap.
  - On 20 and 25 m squares, a central tree planter with two slatted benches facing the street corner.
- The AXIS boulevard's planted central median between the Paseo and the west avenue (the AXIS is a normal cross street
  in city_grid, so the median is this job's to make): herringbone paving inside granite kerbs, a lawn bed with low
  clipped shrubs, slim columnar trees, light bollards and two benches per segment, and a long reflecting pool with jets
  on the first segment. It stops 12 m short of every avenue crossing, which job 32 owns, and leaves the carriageway
  6.5 m clear each side.
- Every height is a downward trace, never a guess; every square and median segment is checked with Clearance before
  it is built and claimed after. Everything is instanced: one actor per part across the whole city.
- No browns: pale and dark stone, concrete, dark and polished metal, graphite slats, glass-clear water and greens.
- Reuses assets already on main (street_life.py and out_park.py made them): the paver, band and planter concrete
  materials, the bark and leaf instances and the trunk, limb and leaf-cluster meshes, the kerb and lawn materials.
  A missing one is logged and replaced by a plain material; without the tree meshes, trees and shrubs are skipped.

Run in the live editor (PC session only):
    py "Scripts/city_plazas.py"
Log: city_plazas.txt next to this script.

Dec 13 re-pass (pass_city_plazas_r, same prefix and folder, nothing moved): bench legs now run into the seat
slats (they floated 0.65 cm below them), and the inner-edge planters on 20/25 m squares now grow their documented
tree (fit_height used to return None there, leaving shrubs only; the crown may overhang the paving up to 60 cm
past the inner line at 2.5 m and up, inside the checked and claimed clear airspace).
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
import city_plan as CP  # noqa: E402
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "plzx_"
FOLDER = "City/Plazas"
ASSETS = "/Game/City/Plazas"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
LIFE = "/Game/City/StreetLife"          # street_life.py's kit (on main)
PARK = "/Game/Bay/ParkDetail"           # out_park.py's kit (on main)

STEP = 15.0                     # plaza paving one step (15 cm) above the sidewalk
SIZES = (3500.0, 3000.0, 2500.0, 2000.0)
CLEAR_H = 800.0                 # clear height checked above the paving for the whole square
AXIS_CLEAR = 1200.0             # keep 12 m off every avenue crossing on the AXIS
AXIS_W = 300.0                  # AXIS median half width (6 m median)
EDGE = 40.0                     # granite kerb round the square (the step)
PROUD = 0.5                     # the bands stand this far over the field (never coplanar)
KERB_UP = 1.0                   # the granite kerb stands 1 cm proud of the field, 0.5 cm above the bands

L = []
placed = {}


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


_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)             # labelled first: a failure below still leaves a plzx_ actor to clean up
    a.set_folder_path(FOLDER)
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
    comp.set_editor_property("cast_shadow", bool(shadow))
    # root must match the static ISM, or PIE aborts the attach
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Instances queued by part key: one mesh and one material per key, one ISM actor per key at flush."""

    def __init__(self):
        self.q = {}

    def _add(self, key, mesh, mat, t, shadow=True):
        e = self.q.setdefault(key, [mesh, mat, [], shadow])
        if e[0] != mesh or e[1] is not mat:
            raise ValueError(f"part {key} mixes meshes or materials")
        e[2].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll), shadow)

    def slab(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
        sx, sy, sz = abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)
        if sx < 0.01 or sy < 0.01 or sz < 0.01:
            return
        self.box(key, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, sx, sy, sz, shadow=shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.01:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def raw(self, key, mesh, mat, t, shadow=True):
        self._add(key, mesh, mat, t, shadow)

    def seg(self, key, p0, p1, r, mesh, mat):
        """A z-up, 100 cm tall, 50 cm radius mesh stretched from p0 (its bottom) to p1 (its top)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._add(key, mesh, mat, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2, yaw, pitch,
                                        r / 50.0, r / 50.0, ln / 100.0))

    def flush(self):
        n = 0
        for key in sorted(self.q):
            mesh, mat, ts, shadow = self.q[key]
            ism_actor(key, mesh, [mat], ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


def local(x, y, yaw, lx, ly):
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (along yaw), ly left, lz up from oz."""

    def __init__(self, b, ox, oy, oz, yaw):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, pitch=0.0, dyaw=0.0, shadow=True):
        x, y = local(self.ox, self.oy, self.yaw, lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + dyaw, pitch, shadow=shadow)

    def cyl(self, key, mat, lx, ly, z0, z1, r, shadow=True):
        x, y = local(self.ox, self.oy, self.yaw, lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r, shadow)


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None, opacity=None):
    """Makes (or rebuilds) /Game/City/Plazas/<name>; emit is an emissive multiplier, opacity makes it translucent."""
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
    if opacity is not None:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        m.set_editor_property("two_sided", True)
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


def reuse(path, fallback, what):
    """An asset already on main, or the fallback (made now) when it is missing."""
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        a = unreal.load_asset(path)
        if a is not None:
            return a
    log(f"  note: {path} is missing: {what} uses a plain material")
    return fallback()


def build_materials():
    M = {
        "stone": make_mat("M_PLZ_Stone", (0.72, 0.72, 0.70), 0.72),             # pale honed stone
        "stone2": make_mat("M_PLZ_StoneDark", (0.30, 0.31, 0.32), 0.55),        # dark granite
        "soil": make_mat("M_PLZ_Soil", (0.028, 0.028, 0.029), 0.95),
        "dark": make_mat("M_PLZ_DarkMetal", (0.045, 0.047, 0.050), 0.40, 0.85),
        "black": make_mat("M_PLZ_Black", (0.012, 0.012, 0.014), 0.50, 0.30),    # pool floor, shadow gaps
        "steel": make_mat("M_PLZ_Steel", (0.62, 0.64, 0.66), 0.08, 1.0),        # polished stainless
        "slat": make_mat("M_PLZ_Composite", (0.055, 0.058, 0.062), 0.55),       # graphite composite slats
        "water": make_mat("M_PLZ_Water", (0.010, 0.032, 0.042), 0.03),
        "jet": make_mat("M_PLZ_Jet", (0.80, 0.90, 0.96), 0.10, 0.0, emit=0.25, opacity=0.38),
        "spray": make_mat("M_PLZ_Spray", (0.90, 0.95, 0.98), 0.20, 0.0, emit=0.15, opacity=0.18),
        "glow": make_mat("M_PLZ_Glow", (1.00, 0.88, 0.66), 0.40, 0.0, emit=1.7),
    }
    M["field"] = reuse(f"{LIFE}/M_Lifex_PaverField", lambda: M["stone"], "the paving field")
    M["band"] = reuse(f"{LIFE}/M_Lifex_PaverBand", lambda: M["stone2"], "the paving bands")
    M["kerb"] = reuse(f"{PARK}/MI_ParkX_Kerb", lambda: M["stone"], "the granite kerb")
    M["concrete"] = reuse(f"{LIFE}/M_Lifex_PlanterConcrete",
                          lambda: make_mat("M_PLZ_Concrete", (0.56, 0.56, 0.56), 0.85), "the planter concrete")
    M["grass"] = reuse(f"{PARK}/MI_ParkX_Grass",
                       lambda: make_mat("M_PLZ_Lawn", (0.050, 0.120, 0.040), 0.90), "the median lawn")
    return M


def tree_kit():
    """The street-tree kit on main (street_life.py): meshes and bark / leaf instances, or None when any is missing."""
    paths = {"flare": f"{LIFE}/SM_Lifex_Flare", "trunk": f"{LIFE}/SM_Lifex_Trunk", "limb": f"{LIFE}/SM_Lifex_Limb",
             "leafA": f"{LIFE}/SM_Lifex_LeafA", "leafB": f"{LIFE}/SM_Lifex_LeafB",
             "bark": f"{LIFE}/MI_Lifex_BarkDark"}
    for k in ("s0", "s1", "s2", "s3", "shrub_a", "shrub_c", "bloomw"):
        paths["leaf_" + k] = f"{LIFE}/MI_Lifex_Leaf_{k}"
    kit = {}
    for k, p in paths.items():
        a = unreal.load_asset(p) if unreal.EditorAssetLibrary.does_asset_exist(p) else None
        if a is None:
            log(f"  note: {p} is missing: no trees or shrubs this run")
            return None
        kit[k] = a
    kit["rho_trunk"], kit["rho_limb"] = 0.80, 0.62    # the taper street_life.py built the trunk and limb meshes with
    return kit


# ------------------------------------------------------------------ ground
STREET_RISE = 150.0       # highest ground above street level (CP.G) a piece may stand on, cm


def ground_at(clear, x, y):
    """Ground height at (x, y) from city_clear (a downward trace)."""
    z = clear.ground(x, y)
    # Dec 11: west of x ~-43000 the coast terrain (bay_coast_terrain) covers the grid's edge, up to 24 m above the
    # street, and pieces were landing on the hillside. Street pieces belong at street level: no ground up there.
    if z is not None and z > CP.G + STREET_RISE:
        return None
    return z


def seed_of(x, y):
    return (int(round(x)) * 73856093) ^ (int(round(y)) * 19349663) ^ 2525


# ------------------------------------------------------------------ plants
PLAZA_SP = dict(crown=0.34, rz=0.30, fork=(0.34, 0.42), scaf=(4, 5), n=95)     # a rounded small plaza tree
MEDIAN_SP = dict(crown=0.22, rz=0.36, fork=(0.28, 0.34), scaf=(4, 5), n=80)    # slim and columnar
TREE_MAX_H = 600.0          # tallest tree: its crown stays under the square's clear height
LEAF_R = 106.0              # reach of a leaf cluster past its centre at the largest scale (64 cm x 1.5 x 1.1)


def crown_reach(H, sp):
    """How far a tree of height H can reach sideways from its foot (lean, crown and the leaf clusters on it)."""
    return H * (0.025 + 1.03 * sp["crown"]) + LEAF_R * math.sqrt(H / 900.0) + 4.0


def fit_height(reach, sp, lo=380.0, rng=None):
    """A tree height (random up to TREE_MAX_H) whose crown stays within reach cm of its foot, or None if too small."""
    want = rng.uniform(0.88, 1.0) * TREE_MAX_H if rng else TREE_MAX_H
    H = want
    while H > lo and crown_reach(H, sp) > reach:
        H -= 10.0
    return H if crown_reach(H, sp) <= reach else None


def _add(p, v, k=1.0):
    return (p[0] + v[0] * k, p[1] + v[1] * k, p[2] + v[2] * k)


def _lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t)


def chain(b, kit, key, mesh, pts, r0, rho):
    """Limb pieces through pts, radius shrinking by rho per piece (the mesh tapers by the same ratio), each piece
    run 3 % past its end so the joints close."""
    r = r0
    for i in range(len(pts) - 1):
        b.seg(key, pts[i], _lerp(pts[i], pts[i + 1], 1.03), r, mesh, kit["bark"])
        r *= rho


def tree(b, kit, x, y, g, rng, sp, H, lk):
    """One tree with its foot at (x, y, g) (street_life.py's tree): root flare, forked leaning trunk, scaffold limbs
    with sub-limbs and twigs, and leaf clusters on the twigs and through the crown. crown_reach bounds it."""
    R = H * sp["crown"] * rng.uniform(0.92, 1.08)
    Rz = H * sp["rz"]
    zc = g + H - Rz
    az = rng.uniform(0.0, 2.0 * math.pi)
    fork_h = H * rng.uniform(*sp["fork"])
    lean = fork_h * math.tan(math.radians(rng.uniform(0.8, 3.2)))
    F = (x + math.cos(az) * lean, y + math.sin(az) * lean, g + fork_h)
    cx, cy = F[0], F[1]
    rb = H * 0.0215 * rng.uniform(0.86, 1.14)
    b.seg("tree_flare", (x, y, g - 10.0), (x, y, g + 60.0), rb * 0.98, kit["flare"], kit["bark"])
    mid = (x + (F[0] - x) * 0.5 + rng.uniform(-1, 1) * H * 0.008, y + (F[1] - y) * 0.5 + rng.uniform(-1, 1) * H * 0.008,
           g + fork_h * 0.5)
    chain(b, kit, "tree_trunk", kit["trunk"], [(x, y, g + 55.0), mid, F], rb, kit["rho_trunk"])
    r_fork = rb * kit["rho_trunk"] ** 2
    clusters = []

    def clamp_in(p):
        q = ((p[0] - cx) / R, (p[1] - cy) / R, (p[2] - zc) / Rz)
        d = math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2])
        if d <= 0.95:
            return p
        f = 0.95 / d
        return (cx + q[0] * f * R, cy + q[1] * f * R, zc + q[2] * f * Rz)

    ns = rng.randint(*sp["scaf"])
    a0 = rng.uniform(0.0, 2.0 * math.pi)
    rl_ = kit["rho_limb"]
    for i in range(ns):
        a = a0 + 2.0 * math.pi * i / ns + rng.uniform(-0.4, 0.4)
        h = rng.uniform(0.55, 0.9)
        tz = zc + Rz * rng.uniform(0.0, 0.85) * math.sqrt(max(0.05, 1.0 - h * h))
        tip = (cx + math.cos(a) * R * h, cy + math.sin(a) * R * h, tz)
        ln = math.sqrt((tip[0] - F[0]) ** 2 + (tip[1] - F[1]) ** 2 + (tip[2] - F[2]) ** 2)
        p1 = _add(_lerp(F, tip, 0.38), (rng.uniform(-1, 1) * ln * 0.07, rng.uniform(-1, 1) * ln * 0.07, ln * 0.06))
        p2 = _add(_lerp(F, tip, 0.72), (rng.uniform(-1, 1) * ln * 0.06, rng.uniform(-1, 1) * ln * 0.06, ln * 0.02))
        pts = [F, clamp_in(p1), clamp_in(p2), tip]
        rs = max(r_fork * rng.uniform(0.62, 0.78), 3.0)
        chain(b, kit, "tree_limb", kit["limb"], pts, rs, rl_)
        clusters.append((tip[0], tip[1], tip[2] + 10.0, rng.uniform(1.0, 1.3)))
        for _s in range(rng.randint(2, 4)):                    # sub-limbs
            t = rng.uniform(0.45, 0.85)
            seg_i = min(2, int(t * 3.0))
            st = _lerp(pts[seg_i], pts[seg_i + 1], t * 3.0 - seg_i)
            out = (st[0] - cx, st[1] - cy, 0.0)
            ol = math.hypot(out[0], out[1]) or 1.0
            rd = (rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.7)
            rdl = math.sqrt(rd[0] ** 2 + rd[1] ** 2 + rd[2] ** 2) or 1.0
            ln2 = rng.uniform(0.22, 0.4) * R
            d = (out[0] / ol * 0.6 + rd[0] / rdl * 0.8, out[1] / ol * 0.6 + rd[1] / rdl * 0.8, rd[2] / rdl * 0.8 + 0.1)
            dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) or 1.0
            end = clamp_in(_add(st, d, ln2 / dl))
            m1 = clamp_in(_add(_lerp(st, end, 0.5), (rng.uniform(-1, 1) * ln2 * 0.1, rng.uniform(-1, 1) * ln2 * 0.1,
                                                     ln2 * 0.05)))
            rr = max(rs * (rl_ ** (seg_i + 1)) * 0.6, 2.4)
            chain(b, kit, "tree_limb", kit["limb"], [st, m1, end], rr, rl_)
            for _k in range(rng.randint(1, 2)):               # twigs carrying the clusters
                tl = rng.uniform(45.0, 90.0)
                td = (rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.5)
                tdl = math.sqrt(td[0] ** 2 + td[1] ** 2 + td[2] ** 2) or 1.0
                te = clamp_in(_add(end, td, tl / tdl))
                chain(b, kit, "tree_limb", kit["limb"], [end, te], max(rr * 0.5, 1.8), rl_)
                clusters.append((te[0], te[1], te[2] + 8.0, rng.uniform(0.85, 1.2)))
    guard = 0          # fill the crown: clusters through the shell of the ellipsoid, fewer underneath
    while len(clusters) < sp["n"] and guard < 4000:
        guard += 1
        d = (rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))
        dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
        if dl < 1e-3:
            continue
        rf = rng.uniform(0.62, 1.0) ** 0.35
        p = (cx + d[0] / dl * R * rf * 0.95, cy + d[1] / dl * R * rf * 0.95, zc + d[2] / dl * Rz * rf * 0.95)
        if p[2] < zc - Rz * 0.55 and rng.random() < 0.8:
            continue
        clusters.append((p[0], p[1], p[2], rng.uniform(1.0, 1.5)))
    sz = math.sqrt(H / 900.0)
    for (px, py, pz, s) in clusters:
        s = s * sz
        ab = "A" if rng.random() < 0.5 else "B"
        b.raw(f"leaf_{lk}_{ab}", kit["leaf" + ab], kit["leaf_" + lk],
              xform(px, py, pz, rng.uniform(0.0, 360.0), rng.uniform(-22.0, 22.0), s, s * rng.uniform(0.9, 1.1),
                    s * rng.uniform(0.62, 0.86), roll=rng.uniform(-22.0, 22.0)))
    count("trees")
    return len(clusters)


def clump(b, kit, rng, lk, x, y, z, s, sz):
    """A leaf-card clump (about 100 cm * s across) of leaf instance lk: low shrubs and flowering accents."""
    ab = "A" if rng.random() < 0.5 else "B"
    b.raw(f"leaf_{lk}_{ab}", kit["leaf" + ab], kit["leaf_" + lk],
          xform(x, y, z, rng.uniform(0, 360), rng.uniform(-14, 14), s, s * rng.uniform(0.9, 1.1), sz,
                roll=rng.uniform(-14, 14)), shadow=False)


# ------------------------------------------------------------------ the pieces (world-axis rectangles)
def planter(b, M, kit, rng, x0, x1, y0, y1, top, tree_sp=None, reach=None):
    """A hollow precast concrete planter on the paving (top = paving top): 10 cm walls 55 cm high, a coping of four
    6 cm rails overhanging 3 cm outside and 1 cm inside, soil 14 cm below the coping top, low shrubs with a few white
    flowering clumps, and a tree in the middle when tree_sp is given (sized so its crown reach stays within reach)."""
    H, wt, cw, ch, ov = 55.0, 10.0, 14.0, 6.0, 3.0
    zb, zw = top - 0.5, top + H - ch + 0.5           # walls from 0.5 cm into the paving to 0.5 cm into the coping
    b.slab("planter_wall", M["concrete"], x0, x1, y0, y0 + wt, zb, zw)
    b.slab("planter_wall", M["concrete"], x0, x1, y1 - wt, y1, zb, zw)
    b.slab("planter_wall", M["concrete"], x0, x0 + wt, y0 + wt, y1 - wt, zb, zw)
    b.slab("planter_wall", M["concrete"], x1 - wt, x1, y0 + wt, y1 - wt, zb, zw)
    zc0, zc1 = top + H - ch, top + H
    b.slab("planter_cope", M["stone"], x0 - ov, x1 + ov, y0 - ov, y0 - ov + cw, zc0, zc1)
    b.slab("planter_cope", M["stone"], x0 - ov, x1 + ov, y1 + ov - cw, y1 + ov, zc0, zc1)
    b.slab("planter_cope", M["stone"], x0 - ov, x0 - ov + cw, y0 - ov + cw, y1 + ov - cw, zc0, zc1)
    b.slab("planter_cope", M["stone"], x1 + ov - cw, x1 + ov, y0 - ov + cw, y1 + ov - cw, zc0, zc1)
    soil = top + H - 14.0
    b.slab("planter_soil", M["soil"], x0 + wt - 0.5, x1 - wt + 0.5, y0 + wt - 0.5, y1 - wt + 0.5, top + 2.0, soil,
           shadow=False)
    count("planters")
    if kit is None:
        return
    ix0, ix1, iy0, iy1 = x0 + wt + 22.0, x1 - wt - 22.0, y0 + wt + 22.0, y1 - wt - 22.0
    long_x = (ix1 - ix0) >= (iy1 - iy0)
    n = max(2, int(max(ix1 - ix0, iy1 - iy0) / 55.0))
    for i in range(n):
        t = (i + 0.5) / n
        for row in (-1.0, 1.0):
            if long_x:
                px, py = ix0 + (ix1 - ix0) * t, (iy0 + iy1) / 2.0 + row * (iy1 - iy0) * 0.28
            else:
                px, py = (ix0 + ix1) / 2.0 + row * (ix1 - ix0) * 0.28, iy0 + (iy1 - iy0) * t
            s = rng.uniform(0.40, 0.55)
            clump(b, kit, rng, "shrub_a" if rng.random() < 0.75 else "shrub_c", px + rng.uniform(-5, 5),
                  py + rng.uniform(-5, 5), soil + rng.uniform(10.0, 16.0), s, s * rng.uniform(0.7, 0.85))
    for _ in range(max(1, n // 3)):
        s = rng.uniform(0.28, 0.36)
        clump(b, kit, rng, "bloomw", rng.uniform(ix0, ix1), rng.uniform(iy0, iy1), soil + rng.uniform(24.0, 30.0), s,
              s * 0.8)
    if tree_sp is not None:
        Ht = fit_height(reach, tree_sp, rng=rng)
        if Ht is None:
            log(f"  planter at {(x0 + x1) / 2:.0f},{(y0 + y1) / 2:.0f}: no room for a tree's crown")
        else:
            tree(b, kit, (x0 + x1) / 2.0, (y0 + y1) / 2.0, soil, rng, tree_sp, Ht, rng.choice(("s0", "s1", "s2", "s3")))


def seatwall(b, M, x0, x1, y0, y1, top):
    """A honed concrete seat wall with an overhanging pale stone seat (3.5 cm each side) and a warm LED line in the
    shadow under the overhang on both long faces."""
    long_x = (x1 - x0) >= (y1 - y0)
    b.slab("seat_body", M["concrete"], x0, x1, y0, y1, top - 0.5, top + 40.5)
    o = 3.5
    b.slab("seat_cap", M["stone"], x0 - o, x1 + o, y0 - o, y1 + o, top + 40.0, top + 46.0)
    for s in (-1.0, 1.0):
        if long_x:
            yf = y1 if s > 0 else y0
            b.slab("seat_led", M["glow"], x0 + 4.0, x1 - 4.0, yf - s * 0.5, yf + s * 1.0, top + 37.0, top + 38.5,
                   shadow=False)
        else:
            xf = x1 if s > 0 else x0
            b.slab("seat_led", M["glow"], xf - s * 0.5, xf + s * 1.0, y0 + 4.0, y1 - 4.0, top + 37.0, top + 38.5,
                   shadow=False)
    count("seatwalls")


def bollard(b, M, x, y, top):
    """A light bollard: steel base plate, dark body, a recessed glowing band under an overhanging cap."""
    b.cyl("bollard_plate", M["dark"], x, y, top - 0.5, top + 1.5, 11.0)
    b.cyl("bollard_body", M["dark"], x, y, top + 1.0, top + 84.0, 7.5)
    b.cyl("bollard_glow", M["glow"], x, y, top + 83.5, top + 91.5, 6.6, shadow=False)
    b.cyl("bollard_cap", M["dark"], x, y, top + 91.0, top + 96.0, 8.5)
    count("bollards")


def bench(b, M, x, y, top, yaw):
    """A slatted bench (graphite composite slats on a black steel sled frame), seat facing yaw."""
    f = Frame(b, x, y, top, yaw)
    for dx in (-18.0, -9.0, 0.0, 9.0, 18.0):
        f.box("bench_slat", M["slat"], dx, 0.0, 45.5, 7.5, 190.0, 2.2)
    for z in (60.0, 70.0, 80.0):
        f.box("bench_slat", M["slat"], -24.0 - (z - 60.0) * 0.17, 0.0, z, 2.0, 190.0, 7.0, pitch=10.0)
    for s_ in (-86.0, 86.0):
        f.box("bench_frame", M["black"], 20.0, s_, 22.35, 3.0, 3.5, 45.2)   # legs run 0.25 cm into the
        f.box("bench_frame", M["black"], -20.0, s_, 22.35, 3.0, 3.5, 45.2)  # paving and 0.55 cm into the seat
        f.box("bench_frame", M["black"], -28.0, s_, 62.0, 3.0, 3.5, 36.0, pitch=10.0)
        f.box("bench_frame", M["black"], 0.0, s_, 42.0, 44.0, 2.5, 3.0)     # rails 0.5 cm inside the legs' sides
        f.box("bench_frame", M["black"], 6.0, s_, 63.0, 44.0, 2.5, 2.5)
        f.box("bench_frame", M["black"], 22.0, s_, 54.0, 2.5, 3.5, 20.0)
    f.box("bench_frame", M["black"], -20.0, 0.0, 8.0, 2.0, 172.0, 3.0)   # 0.5 cm inside the legs' faces
    count("benches")


def pool(b, M, x0, x1, y0, y1, top, jets):
    """A reflecting pool: pale stone walls (30 cm) to 42 cm, a dark granite coping 40 cm wide overhanging 5 cm each
    way, a dark slate floor, still dark water 12 cm under the coping top, an LED line in the shadow under the coping,
    and jets [(x, y, height)]: a steel nozzle, a translucent water column with a spray sheath, a falling crown and a
    splash ring on the water."""
    wt, cw, ov = 30.0, 40.0, 5.0
    zw = top + 42.5
    b.slab("pool_wall", M["stone"], x0, x1, y0, y0 + wt, top - 0.5, zw)
    b.slab("pool_wall", M["stone"], x0, x1, y1 - wt, y1, top - 0.5, zw)
    b.slab("pool_wall", M["stone"], x0, x0 + wt, y0 + wt, y1 - wt, top - 0.5, zw)
    b.slab("pool_wall", M["stone"], x1 - wt, x1, y0 + wt, y1 - wt, top - 0.5, zw)
    zc0, zc1 = top + 42.0, top + 47.0
    b.slab("pool_cope", M["stone2"], x0 - ov, x1 + ov, y0 - ov, y0 - ov + cw, zc0, zc1)
    b.slab("pool_cope", M["stone2"], x0 - ov, x1 + ov, y1 + ov - cw, y1 + ov, zc0, zc1)
    b.slab("pool_cope", M["stone2"], x0 - ov, x0 - ov + cw, y0 - ov + cw, y1 + ov - cw, zc0, zc1)
    b.slab("pool_cope", M["stone2"], x1 + ov - cw, x1 + ov, y0 - ov + cw, y1 + ov - cw, zc0, zc1)
    ix0, ix1, iy0, iy1 = x0 + wt, x1 - wt, y0 + wt, y1 - wt
    b.slab("pool_floor", M["black"], ix0 - 0.5, ix1 + 0.5, iy0 - 0.5, iy1 + 0.5, top - 1.5, top + 6.0)
    wz = top + 35.0
    b.slab("pool_water", M["water"], ix0 - 0.5, ix1 + 0.5, iy0 - 0.5, iy1 + 0.5, wz - 1.0, wz, shadow=False)
    zl0, zl1 = top + 38.5, top + 40.0                  # LED line on the inner wall faces, under the coping lip
    b.slab("pool_led", M["glow"], ix0 + 2.0, ix1 - 2.0, iy0 - 0.5, iy0 + 1.0, zl0, zl1, shadow=False)
    b.slab("pool_led", M["glow"], ix0 + 2.0, ix1 - 2.0, iy1 - 1.0, iy1 + 0.5, zl0, zl1, shadow=False)
    b.slab("pool_led", M["glow"], ix0 - 0.5, ix0 + 1.0, iy0 + 2.0, iy1 - 2.0, zl0, zl1, shadow=False)
    b.slab("pool_led", M["glow"], ix1 - 1.0, ix1 + 0.5, iy0 + 2.0, iy1 - 2.0, zl0, zl1, shadow=False)
    for (jx, jy, h) in jets:
        b.cyl("jet_nozzle", M["steel"], jx, jy, top + 6.0 - 0.5, wz + 1.5, 4.0)
        b.cyl("jet_splash", M["spray"], jx, jy, wz + 0.6, wz + 2.6, 16.0, shadow=False)
        b.cyl("jet_core", M["jet"], jx, jy, wz + 1.5, wz + 1.5 + h, 2.0, shadow=False)
        b.cyl("jet_sheath", M["spray"], jx, jy, wz + 1.5 + h * 0.45, wz + 1.5 + h, 4.5, shadow=False)
        b.ell("jet_crown", M["spray"], jx, jy, wz + 1.5 + h, 11.0, 11.0, 7.0, shadow=False)
    count("pools")


def rings(b, M, x, y, z, yaw, rng):
    """Two upright polished steel rings at different turns and sizes, interlocking, standing on z: each ring is 32
    short square sections of a 14 cm bar, every one tangent to the circle and run 4 % long so the joints close;
    every other section is 1 cm thinner across the ring so no two flat faces lie in one plane at a joint."""
    for R, dyaw in ((118.0, 0.0), (96.0, 62.0 + rng.uniform(-8.0, 8.0))):
        n = 32
        zc = z + R + 7.0 - 1.5                       # each ring sinks 1.5 cm into the plinth
        a = math.radians(yaw + dyaw)
        for i in range(n):
            th = 2.0 * math.pi * (i + 0.5) / n
            lx, lz = R * math.cos(th), R * math.sin(th)
            b.box("sculpt_ring", M["steel"], x + math.cos(a) * lx, y + math.sin(a) * lx, zc + lz,
                  2.0 * math.pi * R / n * 1.04, 14.0 - (i % 2), 14.0, yaw + dyaw, math.degrees(th) + 90.0)


# ------------------------------------------------------------------ plaza
def plaza_corner(block, bx0, bx1, by0, by1, cx, cy, sx, sy, clear, b, M, kit):
    S = None
    for cand in SIZES:
        xr0, xr1 = sorted((cx, cx + sx * cand))
        yr0, yr1 = sorted((cy, cy + sy * cand))
        g = ground_at(clear, (xr0 + xr1) / 2.0, (yr0 + yr1) / 2.0)
        if g is None or g > CP.G + 500.0:      # a roof, not the lot: the corner is under a building
            continue
        if clear.blocked_by(xr0, xr1, yr0, yr1, g + 5.0, g + CLEAR_H, margin=50.0) is None:
            S = cand
            break
    if S is None:
        log(f"skip corner {block} ({cx:.0f},{cy:.0f}): no clear 20 m square")
        return

    xr0, xr1 = sorted((cx, cx + sx * S))
    yr0, yr1 = sorted((cy, cy + sy * S))
    gx, gy = (xr0 + xr1) / 2.0, (yr0 + yr1) / 2.0
    g = ground_at(clear, gx, gy)
    if g is None:
        log(f"skip corner {block} ({cx:.0f},{cy:.0f}): no ground")
        return
    if not clear.is_clear(xr0, xr1, yr0, yr1, g + 5.0, g + CLEAR_H, margin=50.0, what=f"plaza {block}"):
        return
    clear.claim(xr0, xr1, yr0, yr1, g - 50.0, g + CLEAR_H)

    side_x = ground_at(clear, cx - sx * 150.0, cy)
    side_y = ground_at(clear, cx, cy - sy * 150.0)
    sides = [v for v in (side_x, side_y) if v is not None]
    base = max(sides) if sides else g + 17.0
    top = max(base + STEP, g + 30.0)
    rng = random.Random(seed_of(cx, cy))

    def W(u0, u1, v0, v1):
        """World rectangle (x0, x1, y0, y1) of a square-local one: u along x, v along y, from the street corner."""
        xa, xb = cx + sx * u0, cx + sx * u1
        ya, yb = cy + sy * v0, cy + sy * v1
        return min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb)

    def pt(u, v):
        return cx + sx * u, cy + sy * v

    def slab(key, mat, u0, u1, v0, v1, z0, z1, shadow=True):
        x0, x1, y0, y1 = W(u0, u1, v0, v1)
        b.slab(key, mat, x0, x1, y0, y1, z0, z1, shadow)

    # the platform: the field (one stone body down to the ground, herringbone on top) in a granite kerb, the step
    slab("pave_field", M["field"], EDGE, S - EDGE, EDGE, S - EDGE, g - 5.0, top, shadow=False)
    slab("pave_kerb", M["kerb"], 0.0, S, 0.0, EDGE, g - 5.0, top + KERB_UP)
    slab("pave_kerb", M["kerb"], 0.0, S, S - EDGE, S, g - 5.0, top + KERB_UP)
    slab("pave_kerb", M["kerb"], 0.0, EDGE, EDGE, S - EDGE, g - 5.0, top + KERB_UP)
    slab("pave_kerb", M["kerb"], S - EDGE, S, EDGE, S - EDGE, g - 5.0, top + KERB_UP)
    # flush bluestone bands: continuous along u, broken along v between them, so no two band tops overlap
    nb = int(round(S / 600.0))
    bw = 28.0                # 28 cm keeps band edges off the planter wall lines at every square size
    cuts = [EDGE + (S - 2.0 * EDGE) * k / nb for k in range(1, nb)]
    for v in cuts:          # each band runs 1 cm into the kerb, so its ends never lie on the field's sides
        slab("pave_band", M["band"], EDGE - 1.0, S - EDGE + 1.0, v - bw / 2.0, v + bw / 2.0, top - 1.0, top + PROUD,
             shadow=False)
    vb = [EDGE - 1.0] + cuts + [S - EDGE + 1.0]
    for u in cuts:
        for k in range(len(vb) - 1):
            v0 = vb[k] + (bw / 2.0 if k > 0 else 0.0)
            v1 = vb[k + 1] - (bw / 2.0 if k < len(vb) - 2 else 0.0)
            slab("pave_band", M["band"], u - bw / 2.0, u + bw / 2.0, v0, v1, top - 1.0, top + PROUD, shadow=False)

    # the feature: a pool or (some 35 m squares) the steel rings; on the smaller squares a tree planter and benches
    feature = None
    h = 0.17 * S
    if S >= 3000.0:
        feature = "sculpture" if (S >= 3500.0 and rng.random() < 0.45) else "pool"
        if feature == "pool":
            x0, x1, y0, y1 = W(0.5 * S - h, 0.5 * S + h, 0.5 * S - h, 0.5 * S + h)
            mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            d = (x1 - x0) * 0.24
            jets = [(mx, my, 150.0)] + [(mx + d * math.cos(k * math.pi / 4.0), my + d * math.sin(k * math.pi / 4.0),
                                         70.0 + 20.0 * (k % 2)) for k in range(8)]
            pool(b, M, x0, x1, y0, y1, top, jets)
        else:
            p = 0.12 * S
            x0, x1, y0, y1 = W(0.5 * S - p, 0.5 * S + p, 0.5 * S - p, 0.5 * S + p)
            b.slab("sculpt_gap", M["black"], x0 + 3.0, x1 - 3.0, y0 + 3.0, y1 - 3.0, top - 0.5, top + 4.0,
                   shadow=False)
            b.slab("sculpt_plinth", M["stone2"], x0, x1, y0, y1, top + 4.0, top + 50.0)
            mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            rings(b, M, mx, my, top + 50.0, rng.uniform(0.0, 180.0), rng)
            count("sculptures")
    else:
        p = 0.12 * S
        x0, x1, y0, y1 = W(0.5 * S - p, 0.5 * S + p, 0.5 * S - p, 0.5 * S + p)
        planter(b, M, kit, rng, x0, x1, y0, y1, top, PLAZA_SP, 0.5 * S - EDGE - 10.0)
        # two benches on the planter's street sides, facing the street corner (their backs to the planter)
        for (u, v) in ((0.5 * S - p - 70.0, 0.5 * S), (0.5 * S, 0.5 * S - p - 70.0)):
            bx, by = pt(u, v)
            face = (-sx, 0.0) if v == 0.5 * S else (0.0, -sy)
            bench(b, M, bx, by, top, math.degrees(math.atan2(face[1], face[0])))

    # planters with trees along the two inner edges
    pl = max(260.0, min(380.0, 0.12 * S))
    v1 = S - EDGE - 20.0
    v0 = v1 - pl
    for uu in (0.22 * S, 0.50 * S, 0.78 * S):
        u0, u1 = uu - 0.09 * S, uu + 0.09 * S
        x0, x1, y0, y1 = W(u0, u1, v0, v1)
        # reach runs to 60 cm past the inner square line: the crown may overhang the paving at 2.5 m and up
        # (that airspace is checked clear and claimed), so even the smallest square grows its documented tree
        planter(b, M, kit, rng, x0, x1, y0, y1, top, PLAZA_SP, (S - (v0 + v1) / 2.0) + 60.0)
    u1 = S - EDGE - 20.0
    u0 = u1 - pl
    for vv in (0.30 * S, 0.58 * S):
        a0, a1 = vv - 0.09 * S, vv + 0.09 * S
        if a1 > v0 - 60.0:
            a1 = v0 - 60.0
        x0, x1, y0, y1 = W(u0, u1, a0, a1)
        planter(b, M, kit, rng, x0, x1, y0, y1, top, PLAZA_SP, (S - (u0 + u1) / 2.0) + 60.0)

    # seating walls in front of the planters, clear of the feature
    sw = v0 - 110.0
    for a0, a1 in ((0.30 * S, 0.44 * S), (0.56 * S, 0.70 * S)):
        x0, x1, y0, y1 = W(a0, a1, sw - 22.0, sw + 22.0)
        seatwall(b, M, x0, x1, y0, y1, top)
    sw = u0 - 110.0
    for a0, a1 in ((0.20 * S, 0.34 * S),):
        x0, x1, y0, y1 = W(sw - 22.0, sw + 22.0, a0, a1)
        seatwall(b, M, x0, x1, y0, y1, top)

    # light bollards along the two street edges, just inside the kerb
    for t in (0.12, 0.28, 0.44, 0.60, 0.76, 0.92):
        bollard(b, M, *pt(EDGE + 50.0, t * S), top)
        bollard(b, M, *pt(t * S, EDGE + 50.0), top)

    count("plazas")
    log(f"plaza {block} corner ({cx:.0f},{cy:.0f}): {S / 100:.0f} m square, top {top:.0f}"
        + (f", {feature}" if feature else ", tree planter and benches"))


# ------------------------------------------------------------------ AXIS median
AXIS_GAPS = [(-16330.0, -7330.0), (-28330.0, -19330.0), (-40330.0, -31330.0), (-52330.0, -43330.0)]


def axis_segment(clear, b, M, kit, x0, x1, rng, with_pool):
    g = ground_at(clear, (x0 + x1) / 2.0, 0.0)
    if g is None:
        log(f"skip AXIS median {x0:.0f}..{x1:.0f}: no ground")
        return
    top = g + 17.0
    if not clear.is_clear(x0, x1, -AXIS_W, AXIS_W, g + 5.0, g + 700.0, margin=60.0,
                          what=f"AXIS median {x0:.0f}..{x1:.0f}"):
        return
    clear.claim(x0, x1, -AXIS_W, AXIS_W, g - 50.0, g + 700.0)

    kw = 25.0
    b.slab("med_pave", M["field"], x0, x1, -AXIS_W + kw, AXIS_W - kw, g - 2.0, top, shadow=False)
    for s in (-1.0, 1.0):
        y0, y1 = sorted((s * (AXIS_W - kw), s * AXIS_W))
        b.slab("med_kerb", M["kerb"], x0, x1, y0, y1, g - 2.0, top + 2.0)
    bed = 190.0                                        # the lawn bed, 3.8 m wide, with a granite edge
    px0 = px1 = None
    if with_pool and (x1 - x0) > 4000.0:
        mid = (x0 + x1) / 2.0
        px0, px1 = mid - 600.0, mid + 600.0
        jets = [(mid + k * 240.0, 0.0, 125.0 if k == 0 else 80.0) for k in (-2, -1, 0, 1, 2)]
        pool(b, M, px0, px1, -bed, bed, top, jets)
        count("median_pools")
        spans = ((x0 + 30.0, px0 - 40.0), (px1 + 40.0, x1 - 30.0))
    else:
        spans = ((x0 + 30.0, x1 - 30.0),)
    for a, c in spans:
        b.slab("med_edge", M["stone2"], a, c, -bed - 8.0, -bed, top - 0.5, top + 4.0)
        b.slab("med_edge", M["stone2"], a, c, bed, bed + 8.0, top - 0.5, top + 4.0)
        b.slab("med_edge", M["stone2"], a - 8.0, a, -bed - 8.0, bed + 8.0, top - 0.5, top + 4.0)
        b.slab("med_edge", M["stone2"], c, c + 8.0, -bed - 8.0, bed + 8.0, top - 0.5, top + 4.0)
        b.slab("med_lawn", M["grass"], a, c, -bed, bed, top - 0.5, top + 2.0, shadow=False)
        if kit is not None:                            # low clipped shrubs along both edges of the bed
            n = int((c - a) / 70.0)
            for i in range(n):
                xx = a + (i + 0.5) * (c - a) / n
                for s in (-1.0, 1.0):
                    sc = rng.uniform(0.42, 0.52)
                    clump(b, kit, rng, "shrub_a", xx + rng.uniform(-6, 6), s * (bed - 34.0), top + 2.0 + 14.0,
                          sc, sc * 0.62)

    start, end = x0 + 500.0, x1 - 500.0
    x = start + rng.uniform(0.0, 300.0)
    x_bench = x + 750.0           # halfway between the first two trees, 510 cm past the first pair of bollards
    i = 0
    while x < end - 100.0:
        if px0 is None or x < px0 - 350.0 or x > px1 + 350.0:
            if kit is not None:
                H = fit_height(AXIS_W - 20.0, MEDIAN_SP, rng=rng)
                if H is not None:
                    tree(b, kit, x, 0.0, top + 2.0, rng, MEDIAN_SP, H, rng.choice(("s0", "s1", "s2", "s3")))
        if i % 2 == 0:
            bx = x + 240.0
            if bx < end and (px0 is None or bx < px0 - 120.0 or bx > px1 + 120.0):
                for s in (-1.0, 1.0):
                    bollard(b, M, bx, s * (AXIS_W - 55.0), top)
        x += 1500.0
        i += 1

    # two benches back to back across the lawn, on the paving strips, halfway between the first two trees (their
    # 190 cm length stays 400 cm clear of the bollards at +240 and +3240), facing the carriageway
    if x_bench + 100.0 < end and (px0 is None or x_bench < px0 - 200.0 or x_bench > px1 + 200.0):
        for s in (-1.0, 1.0):
            bench(b, M, x_bench, s * (bed + 8.0 + 40.0), top, 90.0 if s > 0 else 270.0)

    count("median_segments")
    log(f"AXIS median {x0:.0f}..{x1:.0f}: {((x1 - x0) / 100.0):.0f} m" + (", with pool" if px0 else ""))


def build_axis(clear, b, M, kit, rng):
    for i, (g0, g1) in enumerate(AXIS_GAPS):
        x0 = g0 + AXIS_CLEAR
        x1 = g1 - AXIS_CLEAR
        if x1 - x0 < 1200.0:
            continue
        axis_segment(clear, b, M, kit, x0, x1, rng, with_pool=(i == 0))


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    M = build_materials()
    kit = tree_kit()
    b = Batch()
    rng = random.Random(2525)

    for block in CP.blocks():
        if CP.ZONE.get(block) == "growth":
            log(f"skip block {block}: growth block, job 30")
            continue
        x0, x1, y0, y1 = CP.block(block)
        corners = (
            (x0, y0, +1, +1), (x1, y0, -1, +1),   # south-west, south-east (inward x, inward y)
            (x0, y1, +1, -1), (x1, y1, -1, -1),   # north-west, north-east
        )
        for (cx, cy, sx, sy) in corners:
            plaza_corner(block, x0, x1, y0, y1, cx, cy, sx, sy, clear, b, M, kit)

    build_axis(clear, b, M, kit, rng)
    b.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
