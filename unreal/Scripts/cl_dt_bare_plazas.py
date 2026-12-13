"""cl_dt_bare_plazas: dress the bare downtown plazas on B-S2, B-S3 and A-N3 (job 219 of the office swarm).

SWARM.md job table, row 219, word for word:
"Cleanup: Downtown: dress the bare plazas on B-S2, B-S3 and A-N3"

CLEANUP_NOTES.md heading "Downtown: Big bare plazas round the towers", word for word:
"Where: B-S2, B-S3 and the plaza on A-N3. ...
 What's wrong: Most of each block is one flat grey paved sheet with nothing on it.
 Done looks like: Each plaza has paving patterns, planting, seating and lights, so no large blank area is left."

SWARM.md, "City cleanup (209-262, Dec 13)", the rules that bind this job:
"Fix it at the source. ... Only if no script owns it, write `unreal/Scripts/cl_<slug>.py` with the job's own prefix and
folder. It must clear only its own prefix on a re-run and must never delete another script's actors."
"Positions in the notes are world x, y in cm. Check every placement against the ground with `city_clear`, as the other
city scripts do."
No script owns the dressing of these plazas (the paving under them is city_grid's lot pad), so this is a new
cl_<slug>.py.

Ryan's cleanup rule (SWARM.md): "Be careful they don't destroy any of the city that's already built that we like."

What it builds (label prefix cl219x_, folder City/Cleanup/Plazas, no new assets):
- Additions only. At the start it destroys only its own cl219x_ actors and rebuilds them, so a re-run gives the same
  result. It never moves, hides or edits anything else. Removes: nothing.
- For each block (B-S2 and B-S3 from city_plan, A-N3 from outskirts_plan, i.e. the Uptown lux-tower block at
  x -16330..-7330, y 25500..34500): it samples a 4 m grid of downward ground traces and city_clear spot checks inside
  the block line, keeps the open cells at the dominant plaza level, and finds the largest flat clear rectangles in
  them. A-N3 keeps 16 m inside its line, off job 35's dressed sidewalk band.
- On the largest rectangles it lays a plaza carpet: the field in the Paseo's herringbone paver (world-mapped, so the
  pattern keeps its real scale), a dark granite border, and a grid of dark paver bands in bays, each course at its own
  height so no two surfaces are coplanar. A candidate is dropped when the ground under it is planting (a lawn or
  hedge is never paved over).
- It dresses the carpets with features, each checked clear and claimed: a square reflecting pool with jets, an
  interlocking steel-ring sculpture on a granite plinth, tree groves, seating nooks (planter, two benches, bollards),
  a small lawn bed with a tree, and lamp posts. Every tree, shrub and flower is the street-tree kit (street_life.py's
  meshes and leaf instances). Benches, bollards and planters are city_plazas.py's builders, reused here under this
  job's prefix.
- Along the building edges it sets planters with trees wherever the strip is clear, so the plaza edge is planted, not
  bare.
- Everything stands on a traced height (or on the carpet it sits on), stays inside its block, and is skipped and
  logged when the spot is not clear. No people, no real brands, no browns, no lights that cast shadows (emissive
  lantern glass only).

Run in the live editor (PC session only):
    py "Scripts/cl_dt_bare_plazas.py"
Log: cl_dt_bare_plazas.txt next to this script.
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
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "cl219x_"
FOLDER = "City/Cleanup/Plazas"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PLZ = "/Game/City/Plazas"                 # city_plazas.py's kit (on main)
LIFE = "/Game/City/StreetLife"            # street_life.py's kit (on main)
PARK = "/Game/Bay/ParkDetail"             # out_park.py's kit (on main)

KEEP = 300.0            # inside the block line, clear of sidewalks and street furniture
CELL = 400.0            # survey grid (4 m)
CLEAR_H = 600.0         # clear height over an open cell / a planting feature
FLAT_TOL = 2.0          # a carpet is only laid where the plaza is this flat
TREE_MAX_H = 560.0      # tallest plaza tree
BORDER = 80.0           # granite border round a carpet
BAND_W = 24.0           # dark paver band width
BAND_GAP = 800.0        # band spacing (8 m bays)
MIN_CARPET = 6          # smallest carpet, in 4 m cells (96 m2)
MAX_CARPETS = 3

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
    a.set_actor_label(P + label)         # labelled first: a failure below still leaves a cl219x_ actor to clean up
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


# ------------------------------------------------------------------ assets
def ld(path):
    """An asset that must exist on main: a missing one stops the section with its path (RULES.md checklist 8)."""
    a = unreal.load_asset(path)
    if a is None:
        raise RuntimeError(f"missing asset {path}")
    return a


def build_materials():
    return {
        "field": ld(f"{LIFE}/M_Lifex_PaverField"),      # world-mapped herringbone, real scale on any slab size
        "band": ld(f"{LIFE}/M_Lifex_PaverBand"),
        "border": ld(f"{LIFE}/M_Lifex_PaverBorder"),
        "stone": ld(f"{PLZ}/M_PLZ_Stone"),
        "stone2": ld(f"{PLZ}/M_PLZ_StoneDark"),
        "concrete": ld(f"{LIFE}/M_Lifex_PlanterConcrete"),
        "soil": ld(f"{PLZ}/M_PLZ_Soil"),
        "dark": ld(f"{PLZ}/M_PLZ_DarkMetal"),
        "black": ld(f"{PLZ}/M_PLZ_Black"),
        "steel": ld(f"{PLZ}/M_PLZ_Steel"),
        "glow": ld(f"{PLZ}/M_PLZ_Glow"),
        "water": ld(f"{PLZ}/M_PLZ_Water"),
        "jet": ld(f"{PLZ}/M_PLZ_Jet"),
        "kerb": ld(f"{PARK}/MI_ParkX_Kerb"),
        "grass": ld(f"{PARK}/MI_ParkX_Grass"),
        "slat": ld(f"{PLZ}/M_PLZ_Stone"),
    }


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
def ground_at(clear, x, y):
    """Plaza ground at (x, y): a downward trace, rejected when it is a roof or hillside rather than the plaza."""
    z = clear.ground(x, y)
    if z is None or z < CP.G - 400.0 or z > CP.G + 600.0:
        return None
    return z


def flat_ground(clear, x0, x1, y0, y1, tol=3.0):
    """The highest ground under a footprint when it is flat within tol (cm) at 9 samples, else None."""
    pts = [(x, y) for x in (x0 + 30.0, (x0 + x1) / 2.0, x1 - 30.0) for y in (y0 + 30.0, (y0 + y1) / 2.0, y1 - 30.0)]
    zs = [ground_at(clear, x, y) for x, y in pts]
    if any(z is None for z in zs) or max(zs) - min(zs) > tol:
        return None
    return max(zs)


def surface_is_planting(clear, x, y, z):
    """True when the top surface at (x, y, z) is planting (grass, lawn, hedge, foliage): never pave over it."""
    ignore = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, z + 15.0),
                                              unreal.Vector(x, y, z - 15.0),
                                              unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                              unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return False
    t = h.to_tuple()
    names = []
    if len(t) > 9 and t[9] is not None:
        names.append(t[9].get_actor_label())
    if len(t) > 10 and t[10] is not None:
        c = t[10]
        names.append(c.get_name())
        try:
            m = c.get_material(0)
            if m is not None:
                names.append(m.get_name())
        except Exception:  # noqa: BLE001
            pass
    txt = " ".join(n.lower() for n in names if n)
    return any(w in txt for w in ("grass", "lawn", "hedge", "shrub", "foliage", "flower", "leaf"))


# ------------------------------------------------------------------ plants
PLAZA_SP = dict(crown=0.34, rz=0.30, fork=(0.34, 0.42), scaf=(4, 5), n=95)     # a rounded small plaza tree
LEAF_R = 106.0              # reach of a leaf cluster past its centre at the largest scale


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


# ------------------------------------------------------------------ the pieces
def planter(b, M, kit, rng, x0, x1, y0, y1, top, tree_sp=None, reach=None):
    """A hollow precast concrete planter on the paving (top = paving top): 10 cm walls 55 cm high, a coping of four
    6 cm rails overhanging 3 cm outside and 1 cm inside, soil 14 cm below the coping top, low shrubs with a few white
    flowering clumps, and a tree in the middle when tree_sp is given (sized so its crown reach stays within reach)."""
    H, wt, cw, ch, ov = 55.0, 10.0, 14.0, 6.0, 3.0
    zb, zw = top - 0.5, top + H - ch + 0.5            # walls from 0.5 cm into the paving to 0.5 cm into the coping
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


def bollard(b, M, x, y, top):
    """A light bollard: steel base plate, dark body, a recessed glowing band under an overhanging cap."""
    b.cyl("bollard_plate", M["dark"], x, y, top - 0.5, top + 1.5, 11.0)
    b.cyl("bollard_body", M["dark"], x, y, top + 1.0, top + 84.0, 7.5)
    b.cyl("bollard_glow", M["glow"], x, y, top + 83.5, top + 91.5, 6.6, shadow=False)
    b.cyl("bollard_cap", M["dark"], x, y, top + 91.0, top + 96.0, 8.5)
    count("bollards")


def bench(b, M, x, y, top, yaw):
    """A bench (pale stone slats on a black steel sled frame), seat facing yaw."""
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


def lamp(b, M, x, y, base):
    """A 4.3 m plaza lamp post: stepped dark base, slim pole, steel collar, a glass lantern in a dark frame with an
    emissive core (no shadow-casting light) and a domed cap with a finial."""
    h = 430.0
    b.cyl("lamp_base", M["dark"], x, y, base - 0.5, base + 5.0, 16.0)
    b.cyl("lamp_foot", M["dark"], x, y, base + 5.0, base + 26.5, 10.5)
    b.cyl("lamp_pole", M["dark"], x, y, base + 26.0, base + h - 60.0, 4.2)
    b.cyl("lamp_collar", M["steel"], x, y, base + h - 60.5, base + h - 54.0, 6.4)
    z0, z1 = base + h - 54.0, base + h - 6.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            b.box("lamp_post", M["dark"], x + sx * 8.0, y + sy * 8.0, (z0 + z1) / 2.0, 2.4, 2.4, z1 - z0 + 0.5,
                  yaw=45.0 * (1 + sx * sy))
    b.box("lamp_glass", M["glow"], x, y, (z0 + z1) / 2.0, 12.0, 12.0, z1 - z0 - 4.0, shadow=False)
    b.ell("lamp_cap", M["dark"], x, y, z1 + 2.0, 14.0, 14.0, 5.0)
    b.cyl("lamp_finial", M["steel"], x, y, z1 + 4.0, z1 + 15.0, 3.0)
    count("lamps")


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
        b.cyl("jet_splash", M["jet"], jx, jy, wz + 0.6, wz + 2.6, 16.0, shadow=False)
        b.cyl("jet_core", M["jet"], jx, jy, wz + 1.5, wz + 1.5 + h, 2.0, shadow=False)
        b.cyl("jet_sheath", M["jet"], jx, jy, wz + 1.5 + h * 0.45, wz + 1.5 + h, 4.5, shadow=False)
        b.ell("jet_crown", M["jet"], jx, jy, wz + 1.5 + h, 11.0, 11.0, 7.0, shadow=False)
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


def lawn_bed(b, M, kit, rng, x0, x1, y0, y1, top):
    """A small lawn: a granite kerb ring 3 cm proud, grass just inside it, low shrubs and one tree in the middle."""
    kw = 12.0
    b.slab("lawn_kerb", M["kerb"], x0, x1, y0, y0 + kw, top - 0.5, top + 3.0)
    b.slab("lawn_kerb", M["kerb"], x0, x1, y1 - kw, y1, top - 0.5, top + 3.0)
    b.slab("lawn_kerb", M["kerb"], x0, x0 + kw, y0 + kw, y1 - kw, top - 0.5, top + 3.0)
    b.slab("lawn_kerb", M["kerb"], x1 - kw, x1, y0 + kw, y1 - kw, top - 0.5, top + 3.0)
    b.slab("lawn_grass", M["grass"], x0 + kw, x1 - kw, y0 + kw, y1 - kw, top - 0.5, top + 1.5, shadow=False)
    count("lawns")
    if kit is None:
        return
    for _ in range(6):
        s = rng.uniform(0.40, 0.55)
        clump(b, kit, rng, "shrub_a", rng.uniform(x0 + kw + 20, x1 - kw - 20), rng.uniform(y0 + kw + 20, y1 - kw - 20),
              top + rng.uniform(6.0, 12.0), s, s * 0.7)
    H = fit_height(min(x1 - x0, y1 - y0) / 2.0 + 80.0, PLAZA_SP, rng=rng)
    if H is not None:
        tree(b, kit, (x0 + x1) / 2.0, (y0 + y1) / 2.0, top + 1.5, rng, PLAZA_SP, H,
             rng.choice(("s0", "s1", "s2", "s3")))


# ------------------------------------------------------------------ paving
def band_positions(a0, a1):
    n = max(1, int((a1 - a0) // BAND_GAP))
    return [a0 + (a1 - a0) * (k + 0.5) / n for k in range(n)]


def pave_carpet(b, M, x0, x1, y0, y1, gmax):
    """A plaza carpet: herringbone field inside a dark granite border, with a grid of dark paver bands in bays.
    Every course has its own top (field +0.6, bands +0.8, border +1.0 over the plaza), so nothing is coplanar."""
    zb = gmax - 3.0
    fx0, fx1, fy0, fy1 = x0 + BORDER, x1 - BORDER, y0 + BORDER, y1 - BORDER
    if fx1 - fx0 < 100.0 or fy1 - fy0 < 100.0:
        return None
    zf, zbd, zbo = gmax + 0.6, gmax + 0.8, gmax + 1.0
    b.slab("pz_field", M["field"], fx0, fx1, fy0, fy1, zb, zf, shadow=False)
    b.slab("pz_border", M["border"], x0, x1, y0, y0 + BORDER, zb, zbo, shadow=False)
    b.slab("pz_border", M["border"], x0, x1, y1 - BORDER, y1, zb, zbo, shadow=False)
    b.slab("pz_border", M["border"], x0, x0 + BORDER, y0 + BORDER, y1 - BORDER, zb, zbo, shadow=False)
    b.slab("pz_border", M["border"], x1 - BORDER, x1, y0 + BORDER, y1 - BORDER, zb, zbo, shadow=False)
    if fx1 - fx0 < 600.0 or fy1 - fy0 < 600.0:
        count("carpets")
        return zf
    xs = band_positions(fx0, fx1)
    ys = band_positions(fy0, fy1)
    for x in xs:                                    # bands along y, full length, at +0.8
        b.slab("pz_band", M["band"], x - BAND_W / 2, x + BAND_W / 2, fy0, fy1, zf - 0.2, zbd, shadow=False)
    edges = [fx0] + [v for x in xs for v in (x - BAND_W / 2, x + BAND_W / 2)] + [fx1]
    for y in ys:                                    # bands along x, butted between the long bands
        for k in range(0, len(edges), 2):
            a, c = edges[k], edges[k + 1]
            b.slab("pz_band", M["band"], a, c, y - BAND_W / 2, y + BAND_W / 2, zf - 0.2, zbd, shadow=False)
    count("carpets")
    return zf


# ------------------------------------------------------------------ features
FEAT = {                  # kind: (width, depth, height above its base, tallest piece included)
    "fountain": (600.0, 760.0, 260.0),
    "rings": (400.0, 520.0, 320.0),
    "grove": (520.0, 520.0, 700.0),
    "nook": (520.0, 560.0, 700.0),
    "lawn": (520.0, 520.0, 650.0),
    "lamp": (140.0, 140.0, 460.0),
}
KINDS = ["grove", "nook", "fountain", "lawn", "rings", "grove", "nook", "lamp", "lawn", "grove"]


def build_feature(clear, b, M, kit, rng, kind, cx, cy, base):
    """One feature, already checked clear: its box claimed, then its pieces. Returns True when built."""
    h = FEAT[kind][2]
    w, d = FEAT[kind][0], FEAT[kind][1]
    x0, x1, y0, y1 = cx - w / 2.0, cx + w / 2.0, cy - d / 2.0, cy + d / 2.0
    clear.claim(x0, x1, y0, y1, base - 5.0, base + h)
    if kind == "fountain":
        jets = [(cx, cy, 150.0)] + [(cx + 120.0 * math.cos(k * math.pi / 2.0), cy + 120.0 * math.sin(k * math.pi / 2.0),
                                     80.0) for k in range(4)]
        pool(b, M, cx - 230.0, cx + 230.0, cy - 230.0, cy + 230.0, base, jets)
        bench(b, M, cx, cy + 330.0, base, 270.0)
        bench(b, M, cx, cy - 330.0, base, 90.0)
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                bollard(b, M, cx + sx * 280.0, cy + sy * 280.0, base)
    elif kind == "rings":
        b.slab("sculpt_gap", M["black"], cx - 108.0, cx + 108.0, cy - 108.0, cy + 108.0, base - 0.5, base + 4.5,
               shadow=False)
        b.slab("sculpt_plinth", M["stone2"], cx - 110.0, cx + 110.0, cy - 110.0, cy + 110.0, base + 4.0, base + 50.0)
        rings(b, M, cx, cy, base + 50.0, rng.uniform(0.0, 180.0), rng)
        bench(b, M, cx, cy + 210.0, base, 270.0)
    elif kind == "grove":
        planter(b, M, kit, rng, cx - 160.0, cx + 160.0, cy - 160.0, cy + 160.0, base, PLAZA_SP, 230.0)
        bench(b, M, cx, cy + 230.0, base, 270.0)
        bench(b, M, cx, cy - 230.0, base, 90.0)
    elif kind == "nook":
        planter(b, M, kit, rng, cx - 150.0, cx + 150.0, cy - 150.0, cy + 150.0, base, PLAZA_SP, 220.0)
        bench(b, M, cx - 230.0, cy, base, 0.0)
        bench(b, M, cx + 230.0, cy, base, 180.0)
        bollard(b, M, cx, cy + 250.0, base)
        bollard(b, M, cx, cy - 250.0, base)
    elif kind == "lawn":
        lawn_bed(b, M, kit, rng, cx - 210.0, cx + 210.0, cy - 150.0, cy + 150.0, base)
        bench(b, M, cx, cy + 230.0, base, 270.0)
    else:
        lamp(b, M, cx, cy, base)
    count("feature_" + kind)
    return True


def try_features(clear, b, M, kit, rng, carpet, base, max_n, what):
    """Up to max_n features on a carpet, at a 7 m anchor grid, each checked clear first (skip and log otherwise)."""
    x0, x1, y0, y1 = carpet
    ax0, ax1 = x0 + 350.0, x1 - 350.0
    ay0, ay1 = y0 + 350.0, y1 - 350.0
    if ax1 - ax0 < 300.0 or ay1 - ay0 < 300.0:
        return 0
    nx = max(1, int((ax1 - ax0) // 700.0))
    ny = max(1, int((ay1 - ay0) // 700.0))
    pts = [(ax0 + (ax1 - ax0) * (i + 0.5) / nx, ay0 + (ay1 - ay0) * (j + 0.5) / ny)
           for i in range(nx) for j in range(ny)]
    rng.shuffle(pts)
    n = 0
    for (cx, cy) in pts:
        if n >= max_n:
            break
        kinds = KINDS[:]
        rng.shuffle(kinds)
        for kind in kinds:
            w, d, h = FEAT[kind]
            if cx - w / 2.0 < x0 or cx + w / 2.0 > x1 or cy - d / 2.0 < y0 or cy + d / 2.0 > y1:
                continue
            if not clear.is_clear(cx - w / 2.0, cx + w / 2.0, cy - d / 2.0, cy + d / 2.0, base + 2.0, base + h,
                                  what=f"{what} {kind}"):
                continue
            build_feature(clear, b, M, kit, rng, kind, cx, cy, base)
            n += 1
            break
    return n


# ------------------------------------------------------------------ layout
def survey(clear, x0, x1, y0, y1, keep):
    """Ground height and openness per 4 m cell inside the block line (keep cm in)."""
    ix0, iy0 = x0 + keep, y0 + keep
    nx = int((x1 - keep - ix0) // CELL)
    ny = int((y1 - keep - iy0) // CELL)
    gs = [[None] * nx for _ in range(ny)]
    op = [[False] * nx for _ in range(ny)]
    for j in range(ny):
        cy = iy0 + (j + 0.5) * CELL
        for i in range(nx):
            cx = ix0 + (i + 0.5) * CELL
            g = ground_at(clear, cx, cy)
            if g is None:
                continue
            gs[j][i] = g
            if clear.blocked_by(cx - CELL / 2.0, cx + CELL / 2.0, cy - CELL / 2.0, cy + CELL / 2.0, g + 5.0,
                                g + CLEAR_H) is None:
                op[j][i] = True
    return ix0, iy0, nx, ny, gs, op


def max_rect(mask):
    """Largest all-true rectangle: (area in cells, (i0, i1, j0, j1)) or (0, None)."""
    ny = len(mask)
    nx = len(mask[0]) if ny else 0
    best_area, best = 0, None
    heights = [0] * nx
    for j in range(ny):
        for i in range(nx):
            heights[i] = heights[i] + 1 if mask[j][i] else 0
        stack = []
        for i in range(nx + 1):
            h = heights[i] if i < nx else 0
            start = i
            while stack and stack[-1][1] >= h:
                s, hh = stack.pop()
                area = hh * (i - s)
                if area > best_area:
                    best_area, best = area, (s, i - 1, j - hh + 1, j)
                start = s
            stack.append((start, h))
    return best_area, best


def dress_block(clear, b, M, kit, rng, name, rect, keep):
    """Survey one block and dress its open plaza."""
    x0, x1, y0, y1 = rect
    log(f"{name}: block {x0:.0f}..{x1:.0f} x {y0:.0f}..{y1:.0f}, {keep:.0f} cm inside the block line")
    ix0, iy0, nx, ny, gs, op = survey(clear, x0, x1, y0, y1, keep)
    vals = [gs[j][i] for j in range(ny) for i in range(nx) if op[j][i]]
    if not vals:
        log(f"{name}: no open plaza cells: nothing to dress")
        return
    vals.sort()
    level = vals[len(vals) // 2]
    mask = [[op[j][i] and abs(gs[j][i] - level) <= FLAT_TOL for i in range(nx)] for j in range(ny)]
    open_cells = sum(1 for row in op for v in row if v)
    flat_cells = sum(1 for row in mask for v in row if v)
    log(f"{name}: {open_cells} open cells of {nx * ny}, {flat_cells} at the plaza level {level:.1f}")

    carpets = []
    for _k in range(MAX_CARPETS):
        area, r = max_rect(mask)
        if r is None or area < MIN_CARPET:
            break
        i0, i1, j0, j1 = r
        gvals = [gs[j][i] for j in range(j0, j1 + 1) for i in range(i0, i1 + 1)]
        if max(gvals) - min(gvals) > FLAT_TOL:
            log(f"{name}: carpet skipped: ground steps {min(gvals):.1f}..{max(gvals):.1f}")
        else:
            cx0, cx1 = ix0 + i0 * CELL, ix0 + (i1 + 1) * CELL
            cy0, cy1 = iy0 + j0 * CELL, iy0 + (j1 + 1) * CELL
            carpets.append((cx0, cx1, cy0, cy1, max(gvals)))
        for j in range(j0, j1 + 1):
            for i in range(i0, i1 + 1):
                mask[j][i] = False

    for n, (cx0, cx1, cy0, cy1, gmax) in enumerate(carpets):
        # the carpet is flat walkable surfacing (< 40 cm), so it is never claimed as an obstacle; but it is
        # checked like everything else before it is laid (the survey already tested every cell).
        if not clear.is_clear(cx0, cx1, cy0, cy1, gmax + 2.0, gmax + CLEAR_H, what=f"{name} carpet {n + 1}"):
            continue
        samples = [(cx0 + 150.0, cy0 + 150.0), (cx1 - 150.0, cy0 + 150.0), (cx0 + 150.0, cy1 - 150.0),
                   (cx1 - 150.0, cy1 - 150.0), ((cx0 + cx1) / 2.0, (cy0 + cy1) / 2.0)]
        soft = [p for p in samples if surface_is_planting(clear, p[0], p[1], gmax)]
        if soft:
            log(f"{name}: carpet {n + 1} skipped: planting on the ground at {len(soft)} of 5 samples")
            continue
        top = pave_carpet(b, M, cx0, cx1, cy0, cy1, gmax)
        if top is None:
            continue
        area = (cx1 - cx0) * (cy1 - cy0) / 10000.0
        log(f"{name}: carpet {n + 1} {cx0:.0f}..{cx1:.0f} x {cy0:.0f}..{cy1:.0f} ({area:.0f} m2), top {top:.1f}")
        max_feat = max(1, min(6, int(area / 250.0)))
        got = try_features(clear, b, M, kit, rng, (cx0, cx1, cy0, cy1), top, max_feat, f"{name} carpet {n + 1}")
        log(f"{name}: carpet {n + 1}: {got} features")
        for (lx, ly) in ((cx0 + 320.0, cy0 + 320.0), (cx1 - 320.0, cy0 + 320.0),
                         (cx0 + 320.0, cy1 - 320.0), (cx1 - 320.0, cy1 - 320.0)):
            if clear.is_clear(lx - 70.0, lx + 70.0, ly - 70.0, ly + 70.0, top + 2.0, top + 460.0,
                              what=f"{name} carpet {n + 1} corner lamp"):
                clear.claim(lx - 70.0, lx + 70.0, ly - 70.0, ly + 70.0, top - 5.0, top + 460.0)
                lamp(b, M, lx, ly, top)

    # planting along the building edges: open cells that touch something solid
    n_edge = 0
    for j in range(ny):
        for i in range(nx):
            if not op[j][i] or n_edge >= 10:
                continue
            near = (i == 0 or j == 0 or i == nx - 1 or j == ny - 1
                    or not op[j][i - 1] or not op[j][i + 1] or not op[j - 1][i] or not op[j + 1][i])
            if not near or (i * 3 + j * 5) % 4:
                continue
            px, py = ix0 + (i + 0.5) * CELL, iy0 + (j + 0.5) * CELL
            g = flat_ground(clear, px - 130.0, px + 130.0, py - 130.0, py + 130.0)
            if g is None:
                continue
            if not clear.is_clear(px - 130.0, px + 130.0, py - 130.0, py + 130.0, g + 2.0, g + 650.0,
                                  what=f"{name} edge planter"):
                continue
            # a tree's crown may overhang the planter, so its airspace is checked (and claimed) too
            crown = kit is not None and clear.is_clear(px - 230.0, px + 230.0, py - 230.0, py + 230.0, g + 180.0,
                                                       g + 650.0, what=f"{name} edge tree")
            clear.claim(px - 130.0, px + 130.0, py - 130.0, py + 130.0, g - 5.0, g + 650.0)
            if crown:
                clear.claim(px - 230.0, px + 230.0, py - 230.0, py + 230.0, g + 180.0, g + 650.0)
            planter(b, M, kit, rng, px - 130.0, px + 130.0, py - 130.0, py + 130.0, g,
                    PLAZA_SP if crown else None, 220.0)
            n_edge += 1
    log(f"{name}: {n_edge} edge planters")

    # lamps over the open cells the carpets and planters did not take, so no stretch of plaza is unlit
    n_lamp = 0
    for j in range(ny):
        for i in range(nx):
            if not op[j][i] or n_lamp >= 10:
                continue
            if (i * 2 + j * 3) % 7:
                continue
            px, py = ix0 + (i + 0.5) * CELL, iy0 + (j + 0.5) * CELL
            g = flat_ground(clear, px - 70.0, px + 70.0, py - 70.0, py + 70.0)
            if g is None:
                continue
            if not clear.is_clear(px - 70.0, px + 70.0, py - 70.0, py + 70.0, g + 2.0, g + 460.0,
                                  what=f"{name} lamp"):
                continue
            clear.claim(px - 70.0, px + 70.0, py - 70.0, py + 70.0, g - 5.0, g + 460.0)
            lamp(b, M, px, py, g)
            n_lamp += 1
    log(f"{name}: {n_lamp} lamps")


BLOCKS = [  # A-N3 is an Uptown block: its outer 15 m band is job 35's dressed sidewalk band, so keep off it
    ("B-S2", CP.block("B-S2"), KEEP),
    ("B-S3", CP.block("B-S3"), KEEP),
    ("A-N3", OP.block("A-N3"), 1600.0),
]


# ------------------------------------------------------------------ run
def run():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    M = build_materials()
    kit = tree_kit()
    b = Batch()
    rng = random.Random(21925)
    for name, rect, keep in BLOCKS:
        dress_block(clear, b, M, kit, rng, name, rect, keep)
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
