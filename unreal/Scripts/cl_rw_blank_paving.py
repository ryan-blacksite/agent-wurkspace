"""cl_rw_blank_paving: cleanup job 233 of the office swarm.

SWARM.md job 233, word for word:
"Cleanup: River Walk: fill the blank paving east of the ring"

CLEANUP_NOTES.md heading "River Walk: Blank white paving east of the ring", word for word:
- Where: x 20000..30000, y -28000..-10600. Shots 04_harbor_south_top.jpg, 05_east_pad_top.jpg.
- What's wrong: A large flat sheet of plain paving has nothing on it, and it ends in a ragged edge against the grass.
- Done looks like: The area has buildings, planting or a road, and no large blank sheet is left.

What it builds (label prefix cl233x_, folder City/Cleanup/RiverWalk, no new assets outside
/Game/City/Cleanup/RiverWalk fallbacks; additions only: destroys only its own cl233x_ actors at
the start, hides nothing, never saves):
- A garden court on the blank sheet west of the future Gate Avenue (x 20500..24800,
  y -22000..-16300): a hedge-and-tree edge facing the ring walk, two lawn panels with edging,
  cross paver walks with dark bands, thirteen real trees (StreetLife trunk/limb/leaf kit), clipped
  hedge beds, stone benches, glowing bollards, and a small glass cafe pavilion with a terrace.
- A tree-lined north walk (x 21800..25000, y -12300..-10700): a paver walk, two rows of eight
  trees, hedge lines, benches and bollards.
- A south meadow (x 22000..24800, y -27700..-26000): two lawn panels, a path, five loose trees.
- An east verge (x 28800..29700, y -22000..-16300): a clipped hedge with five trees.
- The future street corridors of the held jobs 48/49 (bayx_south_streets.py: west walk
  x 21000..21500, Gate Avenue x 25300..28300, Tidewater y -15800..-12800, Lantern Street
  y -25500..-22500) are kept clear with margin, plus 50 cm off RW_SITE (x 20000) and the rock
  apron (y -10600), so that grid can still land later.

Every piece is traced to the ground (bay_ground_south top about z -3799.3) and skipped when the
ground is missing, wet, or off the plane; every group is checked with city_clear.Clearance
(allow_water, since city_clear's bay rectangle covers x > 6500 dry land) and claimed after.
No browns: pale stone, concrete, dark metal, glass and greens. No light actors (emissive only).

Run in the live editor (PC session only):
    py "Scripts/cl_rw_blank_paving.py"
Log: cl_rw_blank_paving.txt next to this script.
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "cl233x_"
FOLDER = "City/Cleanup/RiverWalk"
ASSETS = "/Game/City/Cleanup/RiverWalk"
LIFE = "/Game/City/StreetLife"        # street_life.py's kit (on main)
PARK = "/Game/Bay/ParkDetail"         # out_park.py's kit (on main)
BAY = "/Game/Bay"                     # tower_city_bay.py's kit (on main)
TRAF = "/Game/City/Traffic"           # street_traffic.py's kit (on main)
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"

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
    a.set_actor_label(P + label)             # labelled first: a failure below still leaves a cl233x_ actor to clean up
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
            raise ValueError("part %s mixes meshes or materials" % key)
        e[2].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll), shadow)

    def slab(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
        sx, sy, sz = abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            return
        self.box(key, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, sx, sy, sz, shadow=shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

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
        log("instanced %d pieces in %d actors" % (n, k))
        return n


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    """Makes (or rebuilds) a plain fallback material under /Game/City/Cleanup/RiverWalk."""
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log("  note: %s: used_with_instanced_static_meshes not set (%s)" % (name, e))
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


def reuse(path, fallback, what):
    """An asset already on main, or a plain fallback (made now) when it is missing."""
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        a = unreal.load_asset(path)
        if a is not None:
            return a
    log("  note: %s is missing: %s uses a plain material" % (path, what))
    return fallback()


def build_materials():
    stone = lambda: make_mat("M_CL233_Stone", (0.62, 0.62, 0.60), 0.75)  # noqa: E731
    dark = lambda: make_mat("M_CL233_DarkMetal", (0.045, 0.047, 0.050), 0.40, 0.85)  # noqa: E731
    M = {
        "stone": make_mat("M_CL233_Stone", (0.62, 0.62, 0.60), 0.75),
        "dark": make_mat("M_CL233_DarkMetal", (0.045, 0.047, 0.050), 0.40, 0.85),
        "glow": make_mat("M_CL233_Glow", (1.00, 0.86, 0.62), 0.40, 0.0, emit=1.7),
        "glass": make_mat("M_CL233_Glass", (0.30, 0.42, 0.50), 0.08, 0.4),
    }
    M["field"] = reuse("%s/M_Lifex_PaverField" % LIFE, stone, "the walk paving")
    M["band"] = reuse("%s/M_Lifex_PaverBand" % LIFE, dark, "the paving bands")
    M["concrete"] = reuse("%s/M_Lifex_PlanterConcrete" % LIFE, stone, "the concrete")
    M["seat"] = reuse("%s/M_Lifex_PlanterStone" % LIFE, stone, "the bench seats")
    M["grass"] = reuse("%s/MI_ParkX_Grass" % PARK,
                       lambda: make_mat("M_CL233_Lawn", (0.050, 0.120, 0.040), 0.90), "the lawns")  # noqa: E731
    M["mulch"] = reuse("%s/MI_ParkX_Mulch" % PARK,
                       lambda: make_mat("M_CL233_Mulch", (0.10, 0.085, 0.070), 0.95), "the beds")  # noqa: E731
    M["black"] = reuse("%s/M_Lifex_Black" % LIFE, dark, "the poles")
    M["lamp"] = reuse("%s/M_Lifex_LampGlow" % LIFE, M["glow"], "the bollard bands")
    M["counter"] = reuse("%s/M_Lifex_CounterGlow" % LIFE, M["glow"], "the pavilion counter")
    M["white"] = reuse("%s/MI_Bay_ConcreteWhite" % BAY, stone, "the pavilion columns")
    M["glass"] = reuse("%s/MI_Bay_GlassBlue" % BAY,
                       lambda: reuse("%s/M_Traf_Glass" % TRAF, M["glass"], "the pavilion glass"),  # noqa: E731
                       "the pavilion glass")
    return M


def tree_kit():
    """The street-tree kit on main (street_life.py): meshes and bark / leaf instances, or None when any is missing."""
    paths = {"trunk": "%s/SM_Lifex_Trunk" % LIFE, "limb": "%s/SM_Lifex_Limb" % LIFE,
             "leafA": "%s/SM_Lifex_LeafA" % LIFE, "leafB": "%s/SM_Lifex_LeafB" % LIFE,
             "bark": "%s/M_Lifex_Bark" % LIFE,
             "leaf_s0": "%s/MI_Lifex_Leaf_s0" % LIFE, "leaf_s1": "%s/MI_Lifex_Leaf_s1" % LIFE,
             "leaf_s2": "%s/MI_Lifex_Leaf_s2" % LIFE, "leaf_s3": "%s/MI_Lifex_Leaf_s3" % LIFE,
             "shrub_a": "%s/MI_Lifex_Leaf_shrub_a" % LIFE, "shrub_c": "%s/MI_Lifex_Leaf_shrub_c" % LIFE}
    kit = {}
    for k, p in paths.items():
        a = unreal.load_asset(p) if unreal.EditorAssetLibrary.does_asset_exist(p) else None
        if a is None:
            log("  note: %s is missing: no trees or shrubs this run" % p)
            return None
        kit[k] = a
    return kit


# ------------------------------------------------------------------ ground
PLANE = -3799.3          # bay_ground_south top (bayx_south_streets.py GZ)
GLO = PLANE - 60.0       # dry ground must read within 60 cm under the plane ...
GHI = PLANE + 60.0       # ... and never up at water height (-3750)


def ground_at(clear, x, y):
    """Traced ground at (x, y), or None when missing, wet, or off the plane. Traces start just above the site."""
    z = clear.ground(x, y, 2000.0)
    if z is None or z < GLO or z > GHI:
        return None
    return z


def zone_ok(clear, x0, x1, y0, y1, what):
    """The median dry ground over a zone grid, or None when under 70 % of the samples read dry."""
    zs = []
    n = 0
    xs = max(2, int((x1 - x0) / 500.0) + 1)
    ys = max(2, int((y1 - y0) / 500.0) + 1)
    for i in range(xs):
        for j in range(ys):
            n += 1
            g = ground_at(clear, x0 + (x1 - x0) * i / max(1, xs - 1), y0 + (y1 - y0) * j / max(1, ys - 1))
            if g is not None:
                zs.append(g)
    if len(zs) < 0.7 * n:
        log("skip %s: only %d of %d ground samples read dry (%.0f%%)" % (what, len(zs), n, 100.0 * len(zs) / n))
        return None
    zs.sort()
    return zs[len(zs) // 2]


# ------------------------------------------------------------------ pieces
def path_run(b, M, clear, x0, x1, y0, y1, g, what):
    """A paver walk slab with a dark band along each long side. Checked but not claimed: later pieces
    stand on or beside it, and the layout keeps them clear of each other. Returns True when built."""
    if not clear.is_clear(x0, x1, y0, y1, g - 30.0, g + 60.0, what=what):
        return False
    wide_x = (x1 - x0) >= (y1 - y0)
    b.slab("walk_field", M["field"], x0, x1, y0, y1, g - 8.0, g + 4.0)
    if wide_x:
        for yy0, yy1 in ((y0, y0 + 30.0), (y1 - 30.0, y1)):
            b.slab("walk_band", M["band"], x0, x1, yy0, yy1, g - 8.0, g + 4.5)
    else:
        for xx0, xx1 in ((x0, x0 + 30.0), (x1 - 30.0, x1)):
            b.slab("walk_band", M["band"], xx0, xx1, y0, y1, g - 8.0, g + 4.5)
    count("paths")
    return True


def lawn_panel(b, M, clear, x0, x1, y0, y1, g, what):
    """A lawn panel 3 cm over the sheet with a concrete edge standing 11 cm proud of it. Claims only
    its slab: trees, benches and bollards check from above it and may stand on it."""
    if not clear.is_clear(x0, x1, y0, y1, g - 30.0, g + 120.0, what=what):
        return False
    b.slab("lawn", M["grass"], x0 + 15.0, x1 - 15.0, y0 + 15.0, y1 - 15.0, g - 7.0, g + 3.0)
    b.slab("lawn_edge_n", M["concrete"], x0, x1, y0, y0 + 15.0, g - 7.0, g + 14.0)
    b.slab("lawn_edge_s", M["concrete"], x0, x1, y1 - 15.0, y1, g - 7.0, g + 14.0)
    b.slab("lawn_edge_w", M["concrete"], x0, x0 + 15.0, y0, y1, g - 7.0, g + 14.0)
    b.slab("lawn_edge_e", M["concrete"], x1 - 15.0, x1, y0, y1, g - 7.0, g + 14.0)
    clear.claim(x0, x1, y0, y1, g - 30.0, g + 20.0)
    count("lawns")
    return True


def hedge_run(b, M, clear, kit, x0, x1, y0, y1, g, what, hedge_h=90.0):
    """A clipped hedge in a mulch bed: bed top 6 cm over the sheet, hedge 70-90 cm over the bed.
    Checked from above the ground pieces and not claimed: the layout keeps trunks and furniture
    clear of it."""
    if kit is None:
        log("skip %s: no shrub kit" % what)
        return False
    if not clear.is_clear(x0, x1, y0, y1, g + 20.0, g + hedge_h + 120.0, what=what):
        return False
    mat = kit["shrub_a"] if (abs(x0 + y0) % 2.0) < 1.0 else kit["shrub_c"]
    b.slab("hedge_bed", M["mulch"], x0, x1, y0, y1, g - 7.0, g + 6.0)
    b.slab("hedge", mat, x0 + 20.0, x1 - 20.0, y0 + 20.0, y1 - 20.0, g + 6.0, g + 6.0 + hedge_h)
    count("hedges")
    return True


def tree(b, kit, clear, x, y, g, rng, H, what):
    """One small park tree: a leaning two-segment trunk, scaffold limbs, leaf-card clusters through the crown.
    The check starts above the ground pieces (paths, lawns) the tree may stand in; the claims are a slim
    trunk column and the crown airspace from the fork up, so furniture fits under the canopy."""
    if kit is None:
        log("skip %s: no tree kit" % what)
        return False
    R = H * 0.34
    fork = g + H * 0.42
    crown_top = g + H + 120.0
    if not clear.is_clear(x - R - 60.0, x + R + 60.0, y - R - 60.0, y + R + 60.0, g + 20.0, crown_top, what=what):
        return False
    az = rng.uniform(0.0, 2.0 * math.pi)
    lean = H * 0.035
    fx, fy = x + math.cos(az) * lean, y + math.sin(az) * lean
    rb = max(H * 0.0215, 9.0)
    mx, my = (x + fx) / 2.0 + rng.uniform(-8.0, 8.0), (y + fy) / 2.0 + rng.uniform(-8.0, 8.0)
    b.seg("trunk", (x, y, g - 5.0), (mx, my, g + H * 0.22), rb, kit["trunk"], kit["bark"])
    b.seg("trunk", (mx, my, g + H * 0.22), (fx, fy, fork), rb * 0.80, kit["trunk"], kit["bark"])
    a0 = rng.uniform(0.0, 2.0 * math.pi)
    lk = rng.choice(["s0", "s1", "s2", "s3"])
    leafm = kit["leaf_" + lk]
    for _ in range(5):
        a = a0 + 2.0 * math.pi * _ / 5 + rng.uniform(-0.3, 0.3)
        h = rng.uniform(0.55, 0.95)
        tip = (fx + math.cos(a) * R * h, fy + math.sin(a) * R * h, fork + (H * 0.58) * rng.uniform(0.35, 1.0))
        b.seg("limb", (fx, fy, fork), tip, max(rb * 0.55, 3.0), kit["limb"], kit["bark"])
        tag = "A" if rng.random() < 0.5 else "B"
        mesh = kit["leafA"] if tag == "A" else kit["leafB"]
        s = rng.uniform(1.6, 2.4)
        b.raw("leaf_%s_%s" % (lk, tag), mesh, leafm,
              xform(tip[0], tip[1], tip[2] + 10.0, rng.uniform(0.0, 360.0), 0.0, s, s * rng.uniform(0.9, 1.1),
                    s * rng.uniform(0.62, 0.86), rng.uniform(0.0, 360.0)))
        count("leaf_clusters")
    for _ in range(8):
        d = (rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1) * 0.7)
        dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) or 1.0
        rf = rng.uniform(0.45, 0.95)
        px, py = fx + d[0] / dl * R * rf, fy + d[1] / dl * R * rf
        pz = fork + H * 0.30 + d[2] / dl * H * 0.24 * rf
        tag = "A" if rng.random() < 0.5 else "B"
        mesh = kit["leafA"] if tag == "A" else kit["leafB"]
        s = rng.uniform(1.4, 2.2)
        b.raw("leaf_%s_%s" % (lk, tag), mesh, leafm,
              xform(px, py, pz, rng.uniform(0.0, 360.0), 0.0, s, s * rng.uniform(0.9, 1.1),
                    s * rng.uniform(0.62, 0.86), rng.uniform(0.0, 360.0)))
        count("leaf_clusters")
    clear.claim(x - 80.0, x + 80.0, y - 80.0, y + 80.0, g - 30.0, crown_top)
    clear.claim(x - R - 60.0, x + R + 60.0, y - R - 60.0, y + R + 60.0, fork, crown_top)
    count("trees")
    return True


def mulch_pit(b, M, x, y, g, r):
    """A mulch disc round a tree foot (built after the tree's claim, inside it: no check needed)."""
    b.cyl("pit", M["mulch"], x, y, g - 7.0, g + 6.0, r)
    count("pits")


def bench(b, M, clear, x, y, g, yaw, what):
    """A stone-slat bench on concrete feet: 210 cm long, seat 45 cm up. The check starts above the
    ground pieces so benches may stand on lawns and terraces; not claimed, as nothing is built
    after them that could land on them."""
    x0, x1, y0, y1 = x - 140.0, x + 140.0, y - 60.0, y + 60.0
    if yaw % 180.0 != 0.0:
        x0, x1, y0, y1 = x - 60.0, x + 60.0, y - 140.0, y + 140.0
    if not clear.is_clear(x0, x1, y0, y1, g + 20.0, g + 120.0, what=what):
        return False
    r = math.radians(yaw)
    dx, dy = math.cos(r), math.sin(r)
    px, py = -dy, dx
    for e in (-75.0, 75.0):
        b.box("bench_foot", M["concrete"], x + dx * e, y + dy * e, g + 22.5, 30.0, 50.0, 45.0, yaw)
    for i, off in enumerate((-32.0, 0.0, 32.0)):
        b.box("bench_slat_%d" % i, M["seat"], x + px * off, y + py * off, g + 47.5, 210.0, 28.0, 5.0, yaw)
    count("benches")
    return True


def bollard(b, M, clear, x, y, g, what):
    """A dark bollard, 90 cm, with a recessed glowing band (emissive only, no light actor).
    The check starts above the ground pieces so bollards may stand beside walks; not claimed,
    as nothing is built after them that could land on them."""
    if not clear.is_clear(x - 30.0, x + 30.0, y - 30.0, y + 30.0, g + 20.0, g + 150.0, what=what):
        return False
    b.cyl("bollard_body", M["black"], x, y, g, g + 90.0, 9.0)
    b.cyl("bollard_base", M["black"], x, y, g, g + 6.0, 13.0)
    b.cyl("bollard_band", M["lamp"], x, y, g + 62.0, g + 78.0, 9.4, shadow=False)
    b.cyl("bollard_cap", M["black"], x, y, g + 90.0, g + 94.0, 10.0)
    count("bollards")
    return True


def pavilion(b, M, clear, x0, x1, y0, y1, g, what):
    """A small glass cafe pavilion: white columns, flat roof with a dark fascia lipped 1 cm past the
    slab edge, glazed bays with mullions, a counter with a glowing front, tables and stools; an open
    terrace on the south side."""
    H = 390.0
    if not clear.is_clear(x0, x1, y0, y1, g - 30.0, g + H + 120.0, what=what):
        return False
    if not clear.is_clear(x0, x1, y0 - 250.0, y0, g - 30.0, g + 120.0, what=what + " terrace"):
        return False
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    # floor, columns, roof
    b.slab("pav_floor", M["seat"], x0, x1, y0, y1, g - 7.0, g + 6.0)
    for px in (x0 + 40.0, cx, x1 - 40.0):
        for py in (y0 + 40.0, y1 - 40.0):
            b.box("pav_col", M["white"], px, py, g + 178.0, 40.0, 40.0, 344.0)
    b.slab("pav_roof", M["white"], x0 - 60.0, x1 + 60.0, y0 - 60.0, y1 + 60.0, g + 350.0, g + 375.0)
    b.slab("pav_fascia_n", M["black"], x0 - 61.0, x1 + 61.0, y0 - 61.0, y0 - 40.0, g + 349.0, g + 390.0)
    b.slab("pav_fascia_s", M["black"], x0 - 61.0, x1 + 61.0, y1 + 40.0, y1 + 61.0, g + 349.0, g + 390.0)
    b.slab("pav_fascia_w", M["black"], x0 - 61.0, x0 - 40.0, y0 - 40.0, y1 + 40.0, g + 349.0, g + 390.0)
    b.slab("pav_fascia_e", M["black"], x1 + 40.0, x1 + 61.0, y0 - 40.0, y1 + 40.0, g + 349.0, g + 390.0)
    b.box("pav_sign", M["counter"], cx, y0 - 37.5, g + 370.0, (x1 - x0) - 200.0, 4.0, 12.0, shadow=False)
    # glazed bays with mullions on the north, west and east faces (south face stays open to the terrace):
    # mullions stand 3 cm proud of the glass on both sides, so no faces are coplanar
    for px in frange(x0 + 115.0, x1 - 40.0, 150.0):
        b.box("pav_mull_n", M["black"], px, y0 + 40.0, g + 178.0, 12.0, 16.0, 344.0)
    b.slab("pav_glass_n", M["glass"], x0 + 40.0, x1 - 40.0, y0 + 34.0, y0 + 44.0, g + 6.0, g + 350.0, shadow=False)
    for py in frange(y0 + 190.0, y1 - 40.0, 150.0):
        b.box("pav_mull_w", M["black"], x0 + 40.0, py, g + 178.0, 16.0, 12.0, 344.0)
        b.box("pav_mull_e", M["black"], x1 - 40.0, py, g + 178.0, 16.0, 12.0, 344.0)
    b.slab("pav_glass_w", M["glass"], x0 + 34.0, x0 + 44.0, y0 + 40.0, y1 - 40.0, g + 6.0, g + 350.0, shadow=False)
    b.slab("pav_glass_e", M["glass"], x1 - 44.0, x1 - 34.0, y0 + 40.0, y1 - 40.0, g + 6.0, g + 350.0, shadow=False)
    # back bar: counter with a glowing front, shelves on the rear wall
    b.box("pav_counter", M["concrete"], cx, y1 - 160.0, g + 56.0, 500.0, 70.0, 100.0)
    b.box("pav_counter_glow", M["counter"], cx, y1 - 122.0, g + 56.0, 500.0, 3.0, 60.0, shadow=False)
    b.box("pav_backbar", M["concrete"], cx, y1 - 70.0, g + 130.0, 500.0, 40.0, 248.0)
    for sz in (150.0, 230.0):
        b.box("pav_shelf", M["black"], cx, y1 - 92.0, g + sz, 460.0, 30.0, 6.0)
    # tables and stools
    for tx in (cx - 260.0, cx + 260.0):
        b.cyl("pav_table_ped", M["black"], tx, cy - 40.0, g + 6.0, g + 72.0, 5.0)
        b.cyl("pav_table_top", M["seat"], tx, cy - 40.0, g + 72.0, g + 77.0, 55.0)
        for sa in (0.0, 120.0, 240.0):
            sx = tx + math.cos(math.radians(sa)) * 110.0
            sy = cy - 40.0 + math.sin(math.radians(sa)) * 110.0
            b.cyl("pav_stool", M["concrete"], sx, sy, g + 6.0, g + 48.0, 20.0)
    # terrace on the south side: pavers with a band on the outer edge
    b.slab("pav_terrace", M["field"], x0, x1, y0 - 250.0, y0, g - 8.0, g + 4.0)
    b.slab("pav_terrace_band", M["band"], x0, x1, y0 - 250.0, y0 - 220.0, g - 8.0, g + 4.5)
    clear.claim(x0, x1, y0, y1, g - 30.0, g + H + 120.0)
    clear.claim(x0, x1, y0 - 250.0, y0, g - 30.0, g + 20.0)
    count("pavilions")
    return True


def frange(a, b, step):
    v = a
    while v <= b + 0.01:
        yield v
        v += step


# ------------------------------------------------------------------ run
def run():
    b = Batch()
    n_removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            n_removed += 1
    log("removed %d old %s actors" % (n_removed, P))

    M = build_materials()
    kit = tree_kit()
    # city_clear's bay rectangle covers x > 6500, but this lot is dry land: allow_water, and every
    # spot is traced to the plane (PLANE) and skipped when wet, missing, or off it.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    rng = random.Random(233)

    # ---- A. garden court: x 20500..24800, y -22000..-16300 (the west edge strip faces the ring;
    # the future west walk x 21000..21500 stays clear of it)
    g = zone_ok(clear, 20500.0, 24800.0, -22000.0, -16300.0, "garden court")
    if g is not None:
        hedge_run(b, M, clear, kit, 20600.0, 20900.0, -21800.0, -16500.0, g, "court west edge hedge")
        for i, ty in enumerate([-21500.0, -20600.0, -19700.0, -18800.0, -17900.0, -17000.0]):
            if tree(b, kit, clear, 20750.0, ty, g, rng, rng.uniform(620.0, 900.0), "court west edge tree %d" % i):
                mulch_pit(b, M, 20750.0, ty, g, 120.0)
        path_run(b, M, clear, 23200.0, 23500.0, -22000.0, -16300.0, g, "court N-S walk")
        path_run(b, M, clear, 22000.0, 23150.0, -19300.0, -19000.0, g, "court E-W walk W")
        path_run(b, M, clear, 23550.0, 24800.0, -19300.0, -19000.0, g, "court E-W walk E")
        lawn_panel(b, M, clear, 22200.0, 23100.0, -21800.0, -19500.0, g, "court west lawn")
        lawn_panel(b, M, clear, 23600.0, 24700.0, -17200.0, -16500.0, g, "court east lawn")
        hedge_run(b, M, clear, kit, 22100.0, 23100.0, -21800.0, -21680.0, g, "court west hedge N")
        hedge_run(b, M, clear, kit, 22100.0, 23100.0, -16420.0, -16300.0, g, "court west hedge S")
        hedge_run(b, M, clear, kit, 23600.0, 24700.0, -21800.0, -21680.0, g, "court east hedge N")
        if pavilion(b, M, clear, 23600.0, 24800.0, -18600.0, -17800.0, g, "court pavilion"):
            bench(b, M, clear, 23900.0, -18740.0, g, 0.0, "pavilion terrace bench W")
            bench(b, M, clear, 24500.0, -18740.0, g, 0.0, "pavilion terrace bench E")
        for i, (tx, ty) in enumerate([(22450.0, -21200.0), (22450.0, -20200.0), (22450.0, -18100.0),
                                      (22700.0, -17200.0), (24150.0, -21200.0), (24150.0, -20200.0),
                                      (24150.0, -17000.0)]):
            if tree(b, kit, clear, tx, ty, g, rng, rng.uniform(620.0, 950.0), "court tree %d" % i):
                mulch_pit(b, M, tx, ty, g, 120.0)
        for i, (bx, by, yaw) in enumerate([(23100.0, -20100.0, 90.0), (23600.0, -20600.0, 90.0),
                                           (22750.0, -19450.0, 0.0), (24100.0, -19150.0, 0.0)]):
            bench(b, M, clear, bx, by, g, yaw, "court bench %d" % i)
        for i, (lx, ly) in enumerate([(23200.0, -21400.0), (23500.0, -21400.0), (23200.0, -20000.0),
                                      (23500.0, -20000.0), (23200.0, -16700.0), (23500.0, -16700.0),
                                      (22400.0, -18920.0), (24400.0, -18920.0)]):
            bollard(b, M, clear, lx, ly, g, "court bollard %d" % i)

    # ---- B. north walk: x 21800..25000, y -12300..-10700
    g = zone_ok(clear, 21800.0, 25000.0, -12300.0, -10700.0, "north walk")
    if g is not None:
        path_run(b, M, clear, 21800.0, 25000.0, -11700.0, -11100.0, g, "north walk")
        hedge_run(b, M, clear, kit, 21800.0, 25000.0, -12000.0, -11900.0, g, "north hedge W", hedge_h=70.0)
        hedge_run(b, M, clear, kit, 21800.0, 25000.0, -11000.0, -10900.0, g, "north hedge E", hedge_h=70.0)
        for i, tx in enumerate([22200.0, 23100.0, 24000.0, 24900.0]):
            if tree(b, kit, clear, tx, -12150.0, g, rng, rng.uniform(600.0, 850.0), "north row N %d" % i):
                mulch_pit(b, M, tx, -12150.0, g, 110.0)
            if tree(b, kit, clear, tx, -10850.0, g, rng, rng.uniform(600.0, 850.0), "north row S %d" % i):
                mulch_pit(b, M, tx, -10850.0, g, 110.0)
        for i, (bx, by) in enumerate([(22650.0, -11400.0), (23550.0, -11400.0), (24450.0, -11400.0)]):
            bench(b, M, clear, bx, by, g, 0.0, "north bench %d" % i)
        for i, (lx, ly) in enumerate([(22000.0, -11700.0), (22000.0, -11100.0), (23400.0, -11700.0),
                                      (23400.0, -11100.0), (24700.0, -11700.0), (24700.0, -11100.0)]):
            bollard(b, M, clear, lx, ly, g, "north bollard %d" % i)

    # ---- D. south meadow: x 22000..24800, y -27700..-26000
    g = zone_ok(clear, 22000.0, 24800.0, -27700.0, -26000.0, "south meadow")
    if g is not None:
        path_run(b, M, clear, 22200.0, 24600.0, -26900.0, -26600.0, g, "meadow path")
        lawn_panel(b, M, clear, 22200.0, 24600.0, -27500.0, -26950.0, g, "meadow lawn S")
        lawn_panel(b, M, clear, 22200.0, 24600.0, -26550.0, -26200.0, g, "meadow lawn N")
        for i, (tx, ty) in enumerate([(22500.0, -27200.0), (23300.0, -27300.0), (24100.0, -27200.0),
                                      (22800.0, -26400.0), (23800.0, -26400.0)]):
            if tree(b, kit, clear, tx, ty, g, rng, rng.uniform(650.0, 800.0), "meadow tree %d" % i):
                mulch_pit(b, M, tx, ty, g, 120.0)
        bench(b, M, clear, 23200.0, -26440.0, g, 0.0, "meadow bench W")
        bench(b, M, clear, 24200.0, -26440.0, g, 0.0, "meadow bench E")

    # ---- C. east verge: x 28800..29700, y -22000..-16300
    g = zone_ok(clear, 28800.0, 29700.0, -22000.0, -16300.0, "east verge")
    if g is not None:
        hedge_run(b, M, clear, kit, 28830.0, 28980.0, -21800.0, -16500.0, g, "verge hedge")
        for i, ty in enumerate([-21500.0, -20000.0, -19000.0, -18000.0, -16800.0]):
            if tree(b, kit, clear, 29420.0, ty, g, rng, rng.uniform(600.0, 700.0), "verge tree %d" % i):
                mulch_pit(b, M, 29420.0, ty, g, 110.0)

    n = b.flush()
    log("placed: %s" % ", ".join("%s %d" % kv for kv in sorted(placed.items())))
    log("done: %d instances; skipped %d blocked spots, cleared %d vegetation" % (n, clear.skipped, clear.cleared))
    with open(os.path.splitext(__file__)[0] + ".txt", "w") as f:
        f.write("\n".join(L) + "\n")


try:
    run()
except Exception:
    msg = traceback.format_exc()
    try:
        log("ERROR:\n%s" % msg)
        with open(os.path.splitext(__file__)[0] + ".txt", "w") as f:
            f.write("\n".join(L) + "\n")
    except Exception:
        pass
    raise
