"""fix_bay_trees_detail: the River Walk keep-out fix on bay_trees_detail.py (swarm job 342; base: main).

Ryan's request (SWARM.md row 342, word for word): "Bay shore palms and trees: skip every spot
inside the River Walk keep-out (hand in `fix_bay_trees_detail.py`)".

The hand-in rule (SWARM.md, jobs 342-347, word for word): "Each hands in `fix_<script>.py`: a copy
of that script from main whose only change is, at every point where it places a tree, palm, shrub
or planting, `import rw_keepout as RWK` and skip the spot when `RWK.rw_keepout(x, y)` is True,
counting the skips and logging the total. Keep the original's prefix, folder, seeds and everything
else the same. Bridget moves each over its original on merge."

What this copy changes: in run()'s trunk loop, `RWK.rw_keepout(x, y)` (job 339's helper, made from
the same constants rw_river.py and rw_banks.py use) is asked for every trunk spot. When it is True
the tree is never placed: it is counted, its reason is logged (river channel or walkway, inlet,
plunge pool, outer/island plot arc, or the Bay Drive road-bridge box), and it is still generated
into a throwaway batch so the shared `random.Random(12)` stream advances exactly as it would have
if it were built: every other tree keeps the height and crown it had. This script places no palms,
so there is nothing to skip for them. Everything else is the original: same label prefix treex_,
folder Bay/TreesDetail, seed, source file and builders.

What the original builds and where (kept as it was): at every old trunk spot (bayfront lawn,
promenades, city streets, ground z -3800), in folder Bay/TreesDetail, one instanced actor per part:
`treex_trunk`, `treex_branch`, `treex_crown_<green>_<blob|blobb>`, `treex_grate`. New assets (not
saved here) go in /Game/Bay/TreesDetail: materials M_TreeX_Bark / M_TreeX_Grate / M_TreeX_Leaf*,
meshes SM_TreeX_Trunk / SM_TreeX_Branch / SM_TreeX_Blob / SM_TreeX_BlobB / SM_TreeX_Grate. No shared
materials are used. Palms are untouched.

The old bay_trees_* actors were removed by the original job (PR #123); their transforms live in the
committed bay_trees_detail_source.json and every run builds from that file, checking each trunk
column clear with city_clear first (skipped spots are logged).

Run in the live editor (no save step here: whoever reviews the result saves it):
    py "Scripts/fix_bay_trees_detail.py"
Log: fix_bay_trees_detail.txt next to this script.
Safe to re-run: it destroys every treex_* actor first, then rebuilds (the original's own-prefix cleanup).

Ryan (SWARM.md job 5): "Street trees are spheres on sticks: `bay_trees_trunks` (102 trunks),
`bay_trees_crowns_leaf` (55 crowns), `bay_trees_crowns_leaf2` (103 crowns). Palms (`bay_trees_palms`,
`bay_shore_palms`) stay." / "Removes: those three actors, after reading their instance transforms
(trunk base, height, crown size)." / "Build: at each trunk, a tree that reads as real from the office:
a tapering trunk with a few branches, and a crown made of several overlapping, slightly irregular clumps
(not one ball), two or three greens, a round tree grate at the base. Vary size and turn with
`random.Random(12)`. Instanced: one actor per part."

Second pass (after the first run was looked at from the street, 20-40 m away): the crowns read as small,
dark broccoli and the trunk as a pale stick. Now each tree is a 6.4-9.6 m plane/oak type street tree:
a grey tapered trunk with a root flare and a slight lean, 3-4 tapered branches, and a wide loose
crown (about as wide as the tree is tall, never under 5 m) of 10-14 small flattened clumps, faceted
low-poly blobs in two variants, randomly scaled and turned, with sky gaps between them,
in three greens plus a yellow-green highlight (lighter towards the top).

Photoreal pass (pass_bay_trees_detail, Wave 2 layer 3: detail and props): edits that script in
place, same prefix, same folder. Real meshes instead of engine shapes
(the faceted blob replaces the engine-sphere clumps; the grate is a generated
slatted-metal mesh, not an engine cylinder), real thickness and materials (neutral
grey bark, no browns; dark metal grate), lit-glass N/A, no people. Tree spots,
heights and crown widths are unchanged: every trunk still builds at its cached
(x, y, g) with random.Random(12). No moves, nothing hidden, nothing else touched.

"""
import json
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
import rw_keepout as RWK  # noqa: E402 -- job 339's River Walk keep-out helper; import-safe (it only audits as __main__)

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "treex_"
FOLDER = "Bay/TreesDetail"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
REMOVES = ("bay_trees_trunks", "bay_trees_crowns_leaf", "bay_trees_crowns_leaf2")  # historic (PR #123); never touched by this pass
ASSETS = "/Game/Bay/TreesDetail"       # the only place this script makes assets

BASE_H = 800.0                          # cm, tree height before the +-20 % variation
# linear base colours (photoreal pass: neutral cool-grey bark, never brown)
BARK = (0.072, 0.073, 0.078)            # plane-tree grey
GRATE_C = (0.030, 0.031, 0.033)         # dark powder-coated metal
LEAVES = {                              # three greens and a yellow-green highlight
    "deep": (0.055, 0.145, 0.045),
    "mid": (0.095, 0.215, 0.055),
    "light": (0.150, 0.280, 0.070),
    "hi": (0.260, 0.350, 0.095),
}
FLIP = True     # triangle winding of generated meshes, same convention as tower_city_bay.py

mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

L = []
touched = []


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, folder, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(folder)
    touched.append(a)
    return a


class Batch:
    """Queues instances by part name and turns each queue into one ISM actor labelled <prefix><part>."""
    def __init__(self, folder, prefix):
        self.folder, self.prefix, self.q = folder, prefix, {}

    def add(self, key, sm, mat_list, t, shadow=True):
        self.q.setdefault(key, (sm, mat_list, [], shadow))[2].append(t)

    def cyl(self, key, x, y, z0, z1, r, mat):
        self.add(key, CYL, [mat], xform(x, y, (z0 + z1) / 2, 0.0, r / 50, r / 50, (z1 - z0) / 100))

    def seg(self, key, p0, p1, r, sm, mat):
        """A z-up, 100 cm tall, 50 cm radius mesh stretched from p0 (its bottom) to p1 (its top)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6:
            return
        # a negative pitch leans the mesh's +z towards the yaw direction
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.add(key, sm, [mat], xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2,
                                       yaw, r / 50, r / 50, ln / 100, pitch=pitch))

    def flush(self):
        n = 0
        counts = []
        for key in sorted(self.q):
            sm, mat_list, ts, shadow = self.q[key]
            ism_actor(self.prefix + key, self.folder, sm, mat_list, ts, shadow)
            counts.append("%s%s=%d" % (self.prefix, key, len(ts)))
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n, counts


# ------------------------------------------------------------------ assets (only under /Game/Bay/TreesDetail)
def make_material(name, rgb, rough, two_sided=False, vary=None, metallic=0.0):
    """A plain material ASSETS/name, rebuilt on every run. vary=(lo, hi): each instance gets its own
    brightness between lo and hi (PerInstanceRandom), so the clumps of one green are not all identical.
    metallic sets the Metallic property (the grate is powder-coated metal, leaves and bark are not)."""
    m = unreal.load_asset("%s/%s" % (ASSETS, name)) or tools.create_asset(name, ASSETS, unreal.Material,
                                                                          unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s/%s" % (ASSETS, name))
    mel.delete_all_material_expressions(m)
    m.set_editor_property("two_sided", bool(two_sided))
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        L.append("%s: used_with_instanced_static_meshes not set (%s)" % (name, e))
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    out = col
    if vary is not None:
        try:
            rnd = mel.create_material_expression(m, unreal.MaterialExpressionPerInstanceRandom, -700, 200)
            lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -500, 200)
            lerp.set_editor_property("const_a", float(vary[0]))
            lerp.set_editor_property("const_b", float(vary[1]))
            mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 0)
            ok = (mel.connect_material_expressions(rnd, "", lerp, "Alpha")
                  and mel.connect_material_expressions(col, "", mul, "A")
                  and mel.connect_material_expressions(lerp, "", mul, "B"))
            if not ok:
                raise RuntimeError("a pin did not connect")
            out = mul
        except Exception as e:  # noqa: BLE001
            L.append("%s: no per-instance brightness, flat colour used (%s)" % (name, e))
            out = col
    if not mel.connect_material_property(out, "", MP.MP_BASE_COLOR):
        L.append("%s: base colour did not connect" % name)
    ro = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 300)
    ro.set_editor_property("r", float(rough))
    mel.connect_material_property(ro, "", MP.MP_ROUGHNESS)
    try:
        me = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 450)
        me.set_editor_property("r", float(metallic))
        if not mel.connect_material_property(me, "", MP.MP_METALLIC):
            L.append("%s: metallic did not connect" % name)
    except Exception as e:  # noqa: BLE001
        L.append("%s: metallic not set (%s)" % (name, e))
    mel.recompile_material(m)
    return m


def build_mesh(name, verts, tris, centre_of):
    """A static mesh asset ASSETS/name from raw triangles (same recipe as build_mesh in tower_city_bay.py: no
    material slots on the asset, the material is set on the component). verts [(x, y, z)]; tris [(a, b, c)].
    Vertices shared between triangles shade smooth. Every triangle is turned to face away from
    centre_of(its centroid), so the caller need not care about winding."""
    sm = unreal.load_asset("%s/%s" % (ASSETS, name)) or tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError("could not create mesh %s/%s" % (ASSETS, name))
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(verts))
    d.reserve_new_vertex_instances(len(verts))
    d.reserve_new_triangles(len(tris))
    vi = []
    for (x, y, z) in verts:
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(0.0, 0.0), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in tris:
        pa, pb, pc = verts[a], verts[b], verts[c]
        u = (pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2])
        v = (pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2])
        nrm = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        o = centre_of(cen)
        if nrm[0] * (cen[0] - o[0]) + nrm[1] * (cen[1] - o[1]) + nrm[2] * (cen[2] - o[2]) < 0.0:
            b, c = c, b     # now (b - a) x (c - a) points outwards
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    # one material slot per section/group (stand-in material: the components carry the real ones as
    # overrides). Without slots Map Check warns 'More overridden materials' on every actor using the mesh.
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def taper_mesh_data(rings, sides):
    """A z-up round bar: rings [(z, radius)] from bottom to top, smooth sides, flat top cap."""
    verts, tris = [], []
    for (z, r) in rings:
        for j in range(sides):
            a = 2.0 * math.pi * j / sides
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(len(rings) - 1):
        for j in range(sides):
            a, b = i * sides + j, i * sides + (j + 1) % sides
            c, e = a + sides, b + sides
            tris.append((a, b, e))
            tris.append((a, e, c))
    # top cap on its own vertices, so its edge stays sharp
    zt, rt = rings[-1]
    base = len(verts)
    verts.append((0.0, 0.0, zt + 0.02 * rt))
    for j in range(sides):
        a = 2.0 * math.pi * j / sides
        verts.append((rt * math.cos(a), rt * math.sin(a), zt))
    for j in range(sides):
        tris.append((base, base + 1 + j, base + 1 + (j + 1) % sides))
    return verts, tris


def blob_mesh_data(seed):
    """A faceted, lumpy ball about 50 cm in radius: an icosahedron split once (80 flat faces), every corner
    pushed in or out at random. Each face has its own vertices, so it shades as flat leaf masses."""
    r_ = random.Random(seed)
    t = (1.0 + math.sqrt(5.0)) / 2.0
    pts = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t),
           (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    faces = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2),
             (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5),
             (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]

    def unit(p):
        n = math.sqrt(p[0] * p[0] + p[1] * p[1] + p[2] * p[2])
        return (p[0] / n, p[1] / n, p[2] / n)

    pts = [unit(p) for p in pts]
    cache = {}

    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in cache:
            pts.append(unit(((pts[a][0] + pts[b][0]) / 2, (pts[a][1] + pts[b][1]) / 2, (pts[a][2] + pts[b][2]) / 2)))
            cache[k] = len(pts) - 1
        return cache[k]

    small = []
    for a, b, c in faces:
        ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
        small += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
    lumpy = []
    for p in pts:
        k = 50.0 * r_.uniform(0.66, 1.10)
        lumpy.append((p[0] * k, p[1] * k, p[2] * k))
    verts, tris = [], []
    for a, b, c in small:
        n = len(verts)
        verts += [lumpy[a], lumpy[b], lumpy[c]]
        tris.append((n, n + 1, n + 2))
    return verts, tris


def make_meshes():
    """Trunk, branch, leaf-blob and grate meshes. A mesh that cannot be built is logged and an engine shape is used."""
    out = {"trunk": CYL, "branch": CYL, "blob": None, "blobB": None, "grate": CYL}
    axis = lambda c: (0.0, 0.0, c[2])       # noqa: E731
    jobs = (
        # trunk: root flare, then a slight taper to 62 % at the top
        ("trunk", "SM_TreeX_Trunk", lambda: taper_mesh_data([(-50.0, 68.0), (-46.5, 54.0), (-41.0, 50.0),
                                                              (0.0, 41.0), (50.0, 31.0)], 12), axis),
        ("branch", "SM_TreeX_Branch", lambda: taper_mesh_data([(-50.0, 50.0), (0.0, 36.0), (50.0, 20.0)], 8), axis),
        ("blob", "SM_TreeX_Blob", lambda: blob_mesh_data(5), lambda c: (0.0, 0.0, 0.0)),
        # second faceted clump so neighbouring clumps do not share a silhouette
        ("blobB", "SM_TreeX_BlobB", lambda: blob_mesh_data(77), lambda c: (0.0, 0.0, 0.0)),
        # tree grate: dark metal disc with a raised outer rim (24 sides); the top cap is an
        # 8 cm disc hidden inside the trunk, so the middle reads as an open collar, not a solid plate.
        # The flat top ring would sit exactly level with its centre_of point (dot product zero, no
        # auto-flip) and face down, so the centre sits 1 cm below the mesh: walls and cap are
        # unaffected (their outward test still dominates) and the ring flips to face up.
        ("grate", "SM_TreeX_Grate", lambda: taper_mesh_data([(-3.5, 100.0), (0.0, 100.0), (3.5, 100.0),
                                                             (3.5, 8.0)], 24), lambda c: (0.0, 0.0, c[2] - 1.0)),
    )
    for key, name, data, centre_of in jobs:
        try:
            verts, tris = data()
            out[key] = build_mesh(name, verts, tris, centre_of)
            L.append("mesh %s: %d triangles" % (name, len(tris)))
        except Exception as e:  # noqa: BLE001
            L.append("mesh %s FAILED, engine shape used instead: %s" % (name, e))
    # the engine cylinder the trunks used to be had collision; give the new trunk a simple hull too
    if not isinstance(out["trunk"], str):
        try:
            sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
            sub.add_simple_collisions(out["trunk"], unreal.ScriptingCollisionShapeType.NDOP10_Z)
            L.append("trunk collision added")
        except Exception as e:  # noqa: BLE001
            L.append("trunk has no collision (%s)" % e)
    return out


def build_tree(bt, x, y, g, rng, mats, meshes):
    """One street tree with its base at (x, y, g). Returns (height, crown width, clumps)."""
    H = BASE_H * rng.uniform(0.8, 1.2)                      # +-20 %
    R = max(250.0, H * rng.uniform(0.75, 0.92) / 2.0)       # crown half-width: about as wide as tall, 5 m or more
    yaw0 = rng.uniform(0.0, 360.0)
    # the crown is not round in plan: stretched one way, squeezed the other
    ex = rng.uniform(0.88, 1.14)
    ey = 1.0 / ex
    ca0, sa0 = math.cos(math.radians(yaw0)), math.sin(math.radians(yaw0))

    def plan(lx, ly):
        """Crown-local offset (stretched, then turned by yaw0) to a world offset."""
        lx, ly = lx * ex, ly * ey
        return ca0 * lx - sa0 * ly, sa0 * lx + ca0 * ly

    # trunk: grey, tapered, leaning a little, running up into the crown as the leader
    la = rng.uniform(0.0, 2.0 * math.pi)
    lean = H * rng.uniform(0.0, 0.03)
    top_f = 0.64
    rb = H * 0.023 * rng.uniform(0.9, 1.12)                 # about 18 cm radius on an 8 m tree
    base = (x, y, g - 12.0)
    top = (x + math.cos(la) * lean, y + math.sin(la) * lean, g + H * top_f)

    def on_trunk(f):
        """Point on the trunk axis at height f * H."""
        k = (f * H + 12.0) / (top[2] - base[2])
        return (base[0] + (top[0] - base[0]) * k, base[1] + (top[1] - base[1]) * k, g + f * H)

    if isinstance(meshes["trunk"], str):                    # engine cylinder fallback: no taper in the mesh
        mid_p = on_trunk(top_f * 0.55)
        bt.seg("trunk", base, mid_p, rb * 0.9, meshes["trunk"], mats["bark"])
        bt.seg("trunk", on_trunk(top_f * 0.55 - 0.01), top, rb * 0.66, meshes["trunk"], mats["bark"])
    else:
        bt.seg("trunk", base, top, rb, meshes["trunk"], mats["bark"])

    # 3-4 branches leaving the trunk at different heights and reaching up and out into the crown
    nb = rng.choice((3, 4))
    tips = []
    for j in range(nb):
        aj = math.radians(j * (360.0 / nb) + rng.uniform(-24.0, 24.0))
        start = on_trunk(rng.uniform(0.30, 0.47))
        dist = R * rng.uniform(0.50, 0.68)
        ox, oy = plan(math.cos(aj) * dist, math.sin(aj) * dist)
        tip = (x + ox, y + oy, g + H * rng.uniform(0.55, 0.74))
        bt.seg("branch", start, tip, rb * rng.uniform(0.36, 0.46), meshes["branch"], mats["bark"])
        tips.append(tip)

    # crown: 10-14 small flattened clumps with gaps, not one ball
    n = rng.randint(10, 14)
    zc, rz = g + H * 0.66, H * 0.29
    for k in range(n):
        a = R * rng.uniform(0.30, 0.46)                     # clump half-width
        b = a * rng.uniform(0.72, 1.10)
        c = a * rng.uniform(0.48, 0.72)                     # flattened
        if k < nb:                                          # one clump on every branch tip
            cx = tips[k][0] + rng.uniform(-0.12, 0.12) * R
            cy = tips[k][1] + rng.uniform(-0.12, 0.12) * R
            cz = tips[k][2] + c * rng.uniform(0.1, 0.5)
        elif k == nb:                                       # one over the leader, the top of the tree
            cx = top[0] + rng.uniform(-0.12, 0.12) * R
            cy = top[1] + rng.uniform(-0.12, 0.12) * R
            cz = g + H * rng.uniform(0.86, 0.91)
            a, b = a * 0.9, b * 0.9
        else:                                               # the rest scattered through the crown volume
            t = rng.uniform(-0.80, 0.80)
            env = R * math.sqrt(1.0 - t * t)
            ak = math.radians(k * 137.5 + rng.uniform(-30.0, 30.0))
            dist = env * rng.uniform(0.35, 0.82)
            ox, oy = plan(math.cos(ak) * dist, math.sin(ak) * dist)
            cx, cy, cz = x + ox, y + oy, zc + t * rz
        # lighter greens towards the top and the sun, deeper ones underneath
        hf = max(0.0, min(1.0, (cz - (zc - rz)) / (2.0 * rz)))
        score = hf + rng.uniform(-0.32, 0.32)
        tone = "deep" if score < 0.36 else ("mid" if score < 0.70 else "light")
        # fix 126: the pass dropped the old `blob and` guard on the highlight draw, so clumps
        # that used to be spheres drew an extra number and every later tree changed size. One roll
        # per clump again (same 0.55 threshold as before); the highlight number is drawn only on a
        # blob roll in the upper crown, exactly as before. The same roll picks the blob variant
        # (under 0.40 takes blobB), so no extra numbers are drawn and every clump stays a blob.
        # The engine sphere survives only as a last-resort fallback when both blobs failed to build.
        if meshes.get("blob") is None and meshes.get("blobB") is None:
            blob_roll = 1.0     # no blob to draw for: same as the old guard (no number drawn)
        else:
            blob_roll = rng.random()
        use_b = blob_roll < 0.40
        mesh = meshes.get("blobB" if use_b else "blob") or meshes.get("blob") or meshes.get("blobB")
        if blob_roll < 0.55 and hf > 0.45 and rng.random() < 0.20:
            tone = "hi"                                     # some yellow-green highlight, upper crown only
        tilt = 26.0
        t_ = xform(cx, cy, cz, rng.uniform(0.0, 360.0), a / 50, b / 50, c / 50,
                   pitch=rng.uniform(-tilt, tilt), roll=rng.uniform(-tilt, tilt))
        if mesh is not None:
            bt.add("crown_%s_%s" % (tone, "blobb" if use_b else "blob"), mesh, [mats[tone]], t_)
        else:
            bt.add("crown_%s_sphere" % tone, SPHERE, [mats[tone]], t_)

    # round tree grate at the base, proud of the ground so nothing flickers: a generated
    # dark-metal disc with a raised rim (never an engine cylinder)
    gs = 95.0 * H / BASE_H / 100.0
    if not isinstance(meshes.get("grate"), str):
        bt.add("grate", meshes["grate"], [mats["grate"]],
               xform(x, y, g + 7.0 - 3.5 * gs, 0.0, gs, gs, gs))
    else:
        bt.cyl("grate", x, y, g, g + 7.0, 95.0 * H / BASE_H, mats["grate"])
    return H, 2.0 * R, n


def run():
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    own = sorted(lab for lab in acts if lab.startswith(P))
    for lab in own:
        eas.destroy_actor(acts[lab])
    L.append("destroyed %d own: %s" % (len(own), ",".join(own)))

    # photoreal pass: the ONLY actors destroyed are this script's own treex_* ones. The
    # old bay_trees_* actors went away with the original job (PR #123); their transforms live
    # in the committed bay_trees_detail_source.json and every run builds from that file.
    # Anything else in the level is left alone: no moves, nothing hidden, nothing destroyed.
    for lab in REMOVES:
        if lab in acts:
            L.append("%s still in level: left alone (this pass never destroys it)" % lab)
    # This fix script runs under its own file name, but it builds from job 5's committed
    # source file (it must NOT read fix_bay_trees_detail_source.json, which does not exist).
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bay_trees_detail_source.json")
    if not os.path.exists(src):
        raise RuntimeError("source file missing: %s" % src)
    with open(src, encoding="utf-8") as _f:
        data = json.load(_f)
    trunks = [tuple(t) for t in data.get("trunks", [])]
    L.append("loaded source %s: %d trunks (spots, heights and crown widths unchanged)" % (src, len(trunks)))
    if not trunks:
        raise RuntimeError("no trunk transforms in source file: %s" % src)
    L.append("palms untouched; nothing hidden")

    mats = {"grate": make_material("M_TreeX_Grate", GRATE_C, 0.55, metallic=0.85),
            "bark": make_material("M_TreeX_Bark", BARK, 0.95, vary=(0.88, 1.08))}
    for tone, rgb in LEAVES.items():
        mats[tone] = make_material("M_TreeX_Leaf" + tone.capitalize(), rgb, 0.75, two_sided=True, vary=(0.78, 1.22))
    L.append("materials in %s: M_TreeX_Bark,M_TreeX_Grate,%s" % (ASSETS, ",".join("M_TreeX_Leaf" + t.capitalize() for t in LEAVES)))
    meshes = make_meshes()

    # additions only: every trunk column is checked clear first and claimed after, so a
    # tree never rebuilds inside something newer (a tower, a kiosk). allow_water: the south
    # lot and the east road rows stand on ground inside the bay-water plan rect, so water
    # must not count as blocking; the columns themselves are on land or deck. Only the
    # trunk column is checked, not the crown: neighbouring crowns have always overlapped.
    clear = CC.Clearance(own_prefix=P, log=L.append, allow_water=True)

    rng = random.Random(12)
    bt = Batch(FOLDER, P)
    discard = Batch(FOLDER, P)   # keep-out trees are generated here and thrown away (never flushed)
    trunks.sort(key=lambda t: (t[0], t[1]))
    hs, ws, nc = [], [], 0
    skipped = 0
    keepout = 0
    for (x, y, g, _h, _r) in trunks:
        # River Walk keep-out (job 342): no tree in the river channel or plunge pool, on either
        # river-level walkway, in the inlet, on the outer/island plot arcs, or in the road-bridge
        # box on Bay Drive. rw_keepout is job 339's helper, built from the same constants
        # rw_river.py and rw_banks.py use; a spot inside it is never built.
        in_keepout = RWK.rw_keepout(x, y)
        if in_keepout:
            keepout += 1
            L.append("tree at (%.0f, %.0f) is inside the River Walk keep-out (%s): not placed"
                     % (x, y, "+".join(RWK.rw_keepout_why(x, y))))
        if not clear.is_clear(x - 40.0, x + 40.0, y - 40.0, y + 40.0, g - 20.0, g + 1000.0,
                              margin=30.0, what="tree at (%.0f, %.0f)" % (x, y)):
            skipped += 1
            continue
        if in_keepout:
            # Generate it into a batch that is never flushed, so the shared random stream advances
            # exactly as it would have if the tree were built: every other tree keeps the height
            # and crown it had before this fix.
            build_tree(discard, x, y, g, rng, mats, meshes)
            continue
        h, w, n = build_tree(bt, x, y, g, rng, mats, meshes)
        clear.claim(x - 40.0, x + 40.0, y - 40.0, y + 40.0, g - 20.0, g + 1000.0)
        hs.append(h)
        ws.append(w)
        nc += n
    L.append("River Walk keep-out: skipped %d trees (not placed)" % keepout)
    if skipped:
        L.append("skipped %d trees: spot not clear (logged above)" % skipped)
    ka, ni, counts = bt.flush()
    if hs:
        L.append("rebuilt %d trees: height %.0f-%.0f cm, crown width %.0f-%.0f cm, %d clumps (%.1f per tree)" %
                 (len(hs), min(hs), max(hs), min(ws), max(ws), nc, nc / float(len(hs))))
    else:
        L.append("rebuilt 0 trees: every spot was blocked")
    L.append("%d instances in %d actors: %s" % (ni, ka, ", ".join(counts)))
    bad = sorted(a.get_actor_label() for a in touched if not a.get_actor_label().startswith(P))
    if bad:
        raise RuntimeError("labels without the %s prefix: %s" % (P, ",".join(bad)))
    L.append("made %d actors" % len(touched))


try:
    run()
except Exception as e:  # noqa: BLE001
    L.append("FAILED: %s %s" % (e, traceback.format_exc()[-1200:]))
unreal.log("MCPBAYTREES " + " | ".join(L))
try:
    with open(os.path.splitext(__file__)[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
