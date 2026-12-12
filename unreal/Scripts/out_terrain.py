"""out_terrain: photoreal hills (Landscape material + scrub scatter).

Ryan (outdoor quality pass, Dec 9): "there's still a lot of work to be done ... details are good in some places
and absolute dog shit in other places." The Landscape (hills round the bay) reads as a cartoon: saturated green,
blotchy noise, the same everywhere, no rock, no dry grass, no change with slope or height. The bar is photoreal,
Mediterranean / Dubai-adjacent coastal hills: dry golden-green grass, olive scrub, pale limestone on steep
slopes, darker green in gullies and near the water.

What it does (job out_terrain, label prefix `terrx_`, actor folder `Bay/TerrainDetail`, assets in
/Game/Bay/TerrainDetail):
 1. Finds every Landscape actor and logs its current `landscape_material`. That material is never edited. The old
    path is written to `out_terrain_restore.json` (kept across re-runs: the first run's value wins, so the file
    always holds the original, never our own material). A new material `M_Terrx_Landscape` is built (fully
    procedural: no UVs, no textures) and assigned to the landscape's `landscape_material`.
       Layers: dry grass (muted golden-olive, two tones + a golden patch tone), lush darker grass (low ground near
       the water, and in gullies where the medium noise is low), pale limestone (slopes steeper than about 35 deg,
       from VertexNormalWS z, with horizontal bedding bands). Height from WorldPosition z. Noise at four scales: a
       macro field (about 330 m), a medium one (about 33 m) and two detail scales (about 80 cm and 14 cm). All
       noise reads the 3D world position, so a steep face is never stretched (this stands in for triplanar
       projection). Roughness 0.85-0.95, metallic 0.
 2. Scatter: downward line traces (landscape hits only) on a jittered grid over the landscape bounds, skipping the
    city plateau (x -55330..25200, y -37500..25500) and ground within 30 m (height) of the water (z -3750).
    Olive scrub bushes (2 faceted leaf clusters per bush, three olive tones) on gentle slopes, in drifts; pale
    rock outcrops on steep slopes. Instanced: up to 8 `terrx_*` actors (ISM components), under ~40k
    instances in total.
 3. The visible hills are the static-mesh actors `bay_coast_terrain*`: they get the same material on every slot
    (old slot materials recorded under "meshes" in the restore file) and the scatter traces them (complex) too.
    The material also has a low-strength micro normal from the 14 cm noise.
 Log: `out_terrain.txt` next to this script. Nothing is saved here.

To undo: set each landscape's `landscape_material` back to the path in `out_terrain_restore.json`, delete the
`terrx_` actors.

Run in the live editor:
    py "Scripts/out_terrain.py"
Safe to re-run: destroys every `terrx_` actor first, then rebuilds.
"""
import json
import math
import os
import random
import time
import traceback

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "terrx_"
FOLDER = "Bay/TerrainDetail"
ASSETS = "/Game/Bay/TerrainDetail"
MAT_NAME = "M_Terrx_Landscape"
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
RESTORE = os.path.join(HERE, "out_terrain_restore.json")

WATER_Z = -3750.0
SCRUB_MIN_Z = -3700.0                    # no scrub on ground lower than this (just above the water)
COAST_PREFIX = "bay_coast_terrain"       # the static-mesh hills round the bay
PLATEAU = (-55330.0, 25200.0, -37500.0, 25500.0)   # x0, x1, y0, y1: the city, no scatter
ATTEMPTS = 60000                         # trace attempts
MAX_BUSHES = 15000                       # each bush is 2 instances
MAX_ROCKS = 3500
TIME_BUDGET = 420.0                      # seconds of tracing, then stop with what we have
ROCK_SLOPE_DEG = 33.0                    # rocks only on ground steeper than this
BUSH_SLOPE_DEG = 30.0                    # bushes only on ground gentler than this (fade from 20)
SEED = 77
MICRO_STRENGTH = 1.5                    # micro normal strength (0 = flat)
FLIP = True

L = []
touched = []


def log(s):
    L.append(str(s))
    unreal.log("out_terrain: " + str(s))


def write_log():
    try:
        with open(LOG, "w", encoding="utf-8") as f:
            f.write("\n".join(L) + "\n")
    except Exception as e:  # noqa: BLE001
        unreal.log_warning("out_terrain: could not write log: %s" % e)


def lin(r, g, b):
    """sRGB 0-255 to linear colour tuple."""
    def c(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (c(r), c(g), c(b))


# ------------------------------------------------------------------ material graph helpers
def material(name):
    m = unreal.load_asset("%s/%s" % (ASSETS, name)) or tools.create_asset(
        name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s/%s" % (ASSETS, name))
    mel.delete_all_material_expressions(m)
    return m


def node(m, cls, x, y, **props):
    n = mel.create_material_expression(m, cls, x, y)
    for k, v in props.items():
        n.set_editor_property(k, v)
    return n


def const(m, v, x, y):
    return node(m, unreal.MaterialExpressionConstant, x, y, r=float(v))


def vec(m, rgb, x, y):
    return node(m, unreal.MaterialExpressionConstant3Vector, x, y,
                constant=unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))


def link(a, b, pin):
    if not mel.connect_material_expressions(a, "", b, pin):
        raise RuntimeError("material pin %r did not connect" % pin)


def op(m, cls, a, b, x, y, pa="A", pb="B"):
    n = node(m, cls, x, y)
    link(a, n, pa)
    link(b, n, pb)
    return n


def one(m, cls, src, x, y):
    n = node(m, cls, x, y)
    link(src, n, "")
    return n


def lerp(m, a, b, alpha, x, y):
    n = node(m, unreal.MaterialExpressionLinearInterpolate, x, y)
    link(a, n, "A")
    link(b, n, "B")
    link(alpha, n, "Alpha")
    return n


def noise(m, pos, x, y, scale, levels, lo=0.0, hi=1.0):
    n = node(m, unreal.MaterialExpressionNoise, x, y, scale=scale, levels=levels, output_min=lo, output_max=hi,
             turbulence=False, quality=2, noise_function=unreal.NoiseFunction.NOISEFUNCTION_GRADIENT_ALU)
    link(pos, n, "World Position")      # the pin is named "World Position"
    return n


def build_landscape_material():
    m = material(MAT_NAME)
    wp = node(m, unreal.MaterialExpressionWorldPosition, -3600, 0)
    pz = node(m, unreal.MaterialExpressionComponentMask, -3400, 0, r=False, g=False, b=True, a=False)
    link(wp, pz, "")
    vn = node(m, unreal.MaterialExpressionVertexNormalWS, -3600, 300)
    nz = node(m, unreal.MaterialExpressionComponentMask, -3400, 300, r=False, g=False, b=True, a=False)
    link(vn, nz, "")

    # bedding: squash z so noise varies fast vertically and slowly sideways, giving horizontal bands
    pos_s = op(m, unreal.MaterialExpressionMultiply, wp, vec(m, (1.0, 1.0, 6.0), -3400, 600), -3200, 600)

    macro = noise(m, wp, -3000, -400, 0.00003, 3)        # about 330 m
    mid = noise(m, wp, -3000, -150, 0.0003, 2)           # about 33 m
    d1 = noise(m, wp, -3000, 100, 0.012, 2)              # about 80 cm
    d2 = noise(m, wp, -3000, 350, 0.07, 1)               # about 14 cm
    strata = noise(m, pos_s, -3000, 600, 0.004, 2)

    # --- dry grass: muted golden olive, two tones, golden patches on the macro field
    ga = vec(m, lin(120, 118, 70), -2600, -500)
    gb = vec(m, lin(95, 105, 55), -2600, -400)
    gold = vec(m, lin(140, 126, 76), -2600, -300)
    g1 = lerp(m, ga, gb, mid, -2300, -450)
    gpatch = op(m, unreal.MaterialExpressionMultiply, macro, const(m, 0.7, -2500, -200), -2300, -250)
    g2 = lerp(m, g1, gold, gpatch, -2050, -400)
    # brightness from the two detail scales, 0.82 .. 1.15
    bd = lerp(m, d1, d2, const(m, 0.4, -2300, 50), -2050, 50)
    bright = lerp(m, const(m, 0.82, -2050, 150), const(m, 1.15, -2050, 220), bd, -1850, 100)
    grass = op(m, unreal.MaterialExpressionMultiply, g2, bright, -1650, -400)

    # --- lush darker grass: low ground by the water and gullies
    la = vec(m, lin(60, 80, 40), -2600, -700)
    lb = vec(m, lin(72, 92, 46), -2600, -600)
    lush_c = op(m, unreal.MaterialExpressionMultiply, lerp(m, la, lb, mid, -2300, -650), bright, -1650, -650)

    # --- limestone: pale, bedded, mottled
    ra = vec(m, lin(170, 160, 140), -2600, 800)
    rb = vec(m, lin(148, 138, 120), -2600, 900)
    rc = vec(m, lin(190, 180, 160), -2600, 1000)
    r1 = lerp(m, ra, rb, strata, -2300, 850)
    r2 = lerp(m, r1, rc, op(m, unreal.MaterialExpressionMultiply, d1, const(m, 0.6, -2500, 1100), -2300, 1100),
              -2050, 900)
    rbright = lerp(m, const(m, 0.86, -2050, 1050), const(m, 1.08, -2050, 1120), d2, -1850, 1050)
    rock_c = op(m, unreal.MaterialExpressionMultiply, r2, rbright, -1650, 900)

    # --- masks
    # slope: rock where nz (cos of slope) is low; 0 above 0.87 (29 deg), full below 0.77 (40 deg), half at ~35 deg
    wob = op(m, unreal.MaterialExpressionMultiply,
             op(m, unreal.MaterialExpressionSubtract, mid, const(m, 0.5, -2500, 1250), -2300, 1250),
             const(m, 0.10, -2300, 1330), -2100, 1250)
    nzn = op(m, unreal.MaterialExpressionAdd, nz, wob, -1900, 1250)
    rock_m = one(m, unreal.MaterialExpressionSaturate,
                 op(m, unreal.MaterialExpressionMultiply,
                    op(m, unreal.MaterialExpressionSubtract, const(m, 0.87, -1900, 1350), nzn, -1700, 1300),
                    const(m, 10.0, -1700, 1400), -1500, 1300), -1300, 1300)
    # lush: z below -600 fades in to full at -2000; plus gullies (medium noise below 0.5)
    hgt = op(m, unreal.MaterialExpressionMultiply,
             op(m, unreal.MaterialExpressionSubtract, const(m, -600.0, -2500, 1500), pz, -2300, 1500),
             const(m, 1.0 / 1400.0, -2300, 1580), -2100, 1500)
    gully = op(m, unreal.MaterialExpressionMultiply,
               op(m, unreal.MaterialExpressionSubtract, const(m, 0.5, -2300, 1700), mid, -2100, 1700),
               const(m, 0.5, -2100, 1780), -1900, 1700)
    lush_m = one(m, unreal.MaterialExpressionSaturate,
                 op(m, unreal.MaterialExpressionAdd, hgt, gully, -1700, 1600), -1500, 1600)

    base = lerp(m, grass, lush_c, lush_m, -1200, -100)
    base = lerp(m, base, rock_c, rock_m, -950, 0)
    rough = lerp(m, const(m, 0.85, -950, 300), const(m, 0.95, -950, 380), d1, -750, 330)

    mel.connect_material_property(base, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(rough, "", MP.MP_ROUGHNESS)
    try:
        # micro relief: a height-to-normal from the 14 cm noise, taken by finite difference (two extra samples
        # 3 cm apart in x and y). Low strength; tangent-space, and the noise has no direction, so it behaves on
        # both the landscape and the coast mesh.
        def shifted(dx, dy, y):
            return noise(m, op(m, unreal.MaterialExpressionAdd, wp, vec(m, (dx, dy, 0.0), -3400, y), -3200, y),
                         -3000, y, 0.07, 1)
        hx = shifted(3.0, 0.0, 1900)
        hy = shifted(0.0, 3.0, 2100)
        gx = op(m, unreal.MaterialExpressionMultiply, op(m, unreal.MaterialExpressionSubtract, hx, d2, -2700, 1900),
                const(m, -MICRO_STRENGTH, -2700, 1980), -2500, 1900)
        gy = op(m, unreal.MaterialExpressionMultiply, op(m, unreal.MaterialExpressionSubtract, hy, d2, -2700, 2100),
                const(m, -MICRO_STRENGTH, -2700, 2180), -2500, 2100)
        xy = op(m, unreal.MaterialExpressionAppendVector, gx, gy, -2300, 2000)
        xyz = op(m, unreal.MaterialExpressionAppendVector, xy, const(m, 1.0, -2300, 2100), -2100, 2000)
        nrm = one(m, unreal.MaterialExpressionNormalize, xyz, -1900, 2000)
        if not mel.connect_material_property(nrm, "", MP.MP_NORMAL):
            log("micro normal did not connect to the Normal input")
    except Exception as e:  # noqa: BLE001
        log("micro normal skipped: %s" % e)
    mel.connect_material_property(const(m, 0.0, -950, 500), "", MP.MP_METALLIC)
    try:
        mel.connect_material_property(const(m, 0.25, -950, 600), "", MP.MP_SPECULAR)
    except Exception as e:  # noqa: BLE001
        log("specular not set (%s)" % e)
    mel.recompile_material(m)
    return m


def make_material(name, rgb, rough, vary=None):
    """Plain constant-colour material for the scatter. vary=(lo, hi): per-instance brightness."""
    m = unreal.load_asset("%s/%s" % (ASSETS, name)) or tools.create_asset(name, ASSETS, unreal.Material,
                                                                          unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s/%s" % (ASSETS, name))
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log("%s: used_with_instanced_static_meshes not set (%s)" % (name, e))
    col = vec(m, rgb, -700, 0)
    out = col
    if vary is not None:
        try:
            rnd = node(m, unreal.MaterialExpressionPerInstanceRandom, -700, 200)
            lp = node(m, unreal.MaterialExpressionLinearInterpolate, -500, 200,
                      const_a=float(vary[0]), const_b=float(vary[1]))
            mul = node(m, unreal.MaterialExpressionMultiply, -300, 0)
            link(rnd, lp, "Alpha")
            link(col, mul, "A")
            link(lp, mul, "B")
            out = mul
        except Exception as e:  # noqa: BLE001
            log("%s: no per-instance brightness, flat colour used (%s)" % (name, e))
            out = col
    mel.connect_material_property(out, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(m, rough, -300, 300), "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    return m


# ------------------------------------------------------------------ meshes
def blob_mesh_data(seed, lo=0.66, hi=1.10, squash=1.0):
    """A faceted, lumpy ball about 50 cm in radius (icosahedron split once, flat faces); z scaled by squash."""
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
        k = 50.0 * r_.uniform(lo, hi)
        lumpy.append((p[0] * k, p[1] * k, p[2] * k * squash))
    verts, tris = [], []
    for a, b, c in small:
        n = len(verts)
        verts += [lumpy[a], lumpy[b], lumpy[c]]
        tris.append((n, n + 1, n + 2))
    return verts, tris


def build_mesh(name, verts, tris):
    """Static mesh asset ASSETS/name from raw triangles (same recipe as bay_trees_detail). Every triangle is
    turned to face away from the mesh centre (0, 0, 0)."""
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
        if nrm[0] * cen[0] + nrm[1] * cen[1] + nrm[2] * cen[2] < 0.0:
            b, c = c, b
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    # one material slot per section/group (stand-in material: the components carry the real ones as
    # overrides). Without slots Map Check warns 'More overridden materials' on every actor using the mesh.
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


# ------------------------------------------------------------------ actors
_sds = [None]


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    try:
        comp.set_editor_property("instance_end_cull_distance", 400000)     # 4 km
    except Exception as e:  # noqa: BLE001
        log("%s: cull distance not set (%s)" % (label, e))
    try:
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    except Exception as e:  # noqa: BLE001
        log("%s: collision not disabled (%s)" % (label, e))
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    touched.append(a)
    return a


def clear_previous():
    n = 0
    for a in eas.get_all_level_actors():
        try:
            if a.get_actor_label().startswith(P):
                eas.destroy_actor(a)
                n += 1
        except Exception as e:  # noqa: BLE001
            log("could not destroy an actor: %s" % e)
    return n


# ------------------------------------------------------------------ landscape
def proxy_class():
    return getattr(unreal, "LandscapeProxy", None) or unreal.Landscape


def find_landscapes():
    out = []
    cls = proxy_class()
    for a in eas.get_all_level_actors():
        try:
            if isinstance(a, cls):
                out.append(a)
        except Exception:  # noqa: BLE001
            pass
    return out


def path_of(asset):
    if asset is None:
        return None
    try:
        return asset.get_path_name()
    except Exception:  # noqa: BLE001
        return str(asset)


def is_coast(a):
    try:
        return a.get_actor_label().startswith(COAST_PREFIX)
    except Exception:  # noqa: BLE001
        return False


def slot_count(comp):
    """Number of material slots: the component's count, else the static mesh asset's static_materials."""
    n = 0
    try:
        n = int(comp.get_num_materials())
    except Exception as e:  # noqa: BLE001
        log("get_num_materials failed: %s" % e)
    if n <= 0:
        try:
            n = len(comp.static_mesh.static_materials)
        except Exception as e:  # noqa: BLE001
            log("static_materials (attribute) failed: %s" % e)
    if n <= 0:
        try:
            n = len(comp.static_mesh.get_editor_property("static_materials"))
        except Exception as e:  # noqa: BLE001
            log("static_materials (editor property) failed: %s" % e)
    return n


def mesh_slots(a):
    comp = a.static_mesh_component
    n = slot_count(comp)
    if n <= 0:
        log("%s: no material slots found by any method, assuming 1 (index 0)" % a.get_actor_label())
        n = 1
    return comp, [comp.get_material(i) for i in range(n)]


def find_coast():
    """Log every bay_coast_terrain* actor (and any other big static-mesh actor in the Bay folders, log only);
    return the bay_coast_terrain* ones."""
    out = []
    for a in eas.get_all_level_actors():
        try:
            if not isinstance(a, unreal.StaticMeshActor):
                continue
            label = a.get_actor_label()
            coast = label.startswith(COAST_PREFIX)
            folder = str(a.get_folder_path())
            o, e = a.get_actor_bounds(False)
            big = max(e.x, e.y) > 15000.0
            if not coast and not (big and folder.startswith("Bay")):
                continue
            comp, slots = mesh_slots(a)
            sm = comp.static_mesh
            log("%s %s folder=%s mesh=%s centre=(%.0f, %.0f, %.0f) half-extent=(%.0f, %.0f, %.0f) slots=%s"
                % ("COAST" if coast else "candidate (not changed)", label, folder, path_of(sm), o.x, o.y, o.z,
                   e.x, e.y, e.z, ["%d:%s" % (i, path_of(m_)) for i, m_ in enumerate(slots)]))
            if coast:
                out.append(a)
        except Exception as ex:  # noqa: BLE001
            log("actor scan error: %s" % ex)
    return out


def assign_coast(coast, mat):
    """Put mat on every slot of the coast terrain meshes; old slot materials are recorded (first run wins)."""
    data = {"new_material": path_of(mat), "landscapes": {}}
    if os.path.exists(RESTORE):
        try:
            with open(RESTORE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:  # noqa: BLE001
            log("restore file unreadable (%s)" % e)
    meshes = data.setdefault("meshes", {})
    for a in coast:
        label = a.get_actor_label()
        try:
            comp, slots = mesh_slots(a)
            old = [path_of(m_) for m_ in slots]
            prev = meshes.get(label)
            if prev is None or len(prev) != len(old):
                meshes[label] = [None if (p and MAT_NAME in p) else p for p in old]
            else:
                for i, p in enumerate(old):
                    if p and MAT_NAME not in p and p != prev[i]:
                        prev[i] = p
            for i in range(len(slots)):
                comp.set_material(i, mat)
                log("coast %s slot %d: old %s -> new %s (now reads %s)"
                    % (label, i, old[i], path_of(mat), path_of(comp.get_material(i))))
        except Exception as e:  # noqa: BLE001
            log("coast %s: FAILED to set material: %s" % (label, e))
    try:
        with open(RESTORE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception as e:  # noqa: BLE001
        log("could not write restore file: %s" % e)


def assign_material(landscapes, mat):
    """Log each landscape's old material, write the restore file (first run's values win), assign ours."""
    restore = {}
    keep = {}
    if os.path.exists(RESTORE):
        try:
            with open(RESTORE, "r", encoding="utf-8") as f:
                keep = json.load(f)
            restore = keep.get("landscapes", {})
        except Exception as e:  # noqa: BLE001
            log("restore file unreadable, rewriting (%s)" % e)
    new_path = path_of(mat)
    for a in landscapes:
        label = a.get_actor_label()
        try:
            old = a.get_editor_property("landscape_material")
        except Exception as e:  # noqa: BLE001
            log("landscape %s: cannot read landscape_material (%s)" % (label, e))
            continue
        old_path = path_of(old)
        log("landscape %s (%s): current material %s" % (label, type(a).__name__, old_path))
        is_ours = bool(old_path) and MAT_NAME in old_path
        if label not in restore:
            restore[label] = None if is_ours else old_path
        elif not is_ours and old_path != restore[label]:
            log("landscape %s: material changed since last run (%s -> %s), restore entry updated"
                % (label, restore[label], old_path))
            restore[label] = old_path
        try:
            a.set_editor_property("landscape_material", mat)
            try:
                a.post_edit_change()
            except Exception:  # noqa: BLE001
                pass
            log("landscape %s: material set to %s" % (label, new_path))
        except Exception as e:  # noqa: BLE001
            log("landscape %s: FAILED to set material: %s" % (label, e))
    try:
        with open(RESTORE, "w", encoding="utf-8") as f:
            json.dump(dict(keep, new_material=new_path, landscapes=restore), f, indent=2)
        log("restore file: %s" % RESTORE)
    except Exception as e:  # noqa: BLE001
        log("could not write restore file: %s" % e)


# ------------------------------------------------------------------ scatter
def _h2(ix, iy, seed):
    n = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def vnoise(x, y, seed=0):
    ix, iy = math.floor(x), math.floor(y)
    tx, ty = x - ix, y - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    return ((_h2(ix, iy, seed) * (1 - tx) + _h2(ix + 1, iy, seed) * tx) * (1 - ty)
            + (_h2(ix, iy + 1, seed) * (1 - tx) + _h2(ix + 1, iy + 1, seed) * tx) * ty)


def get_world():
    for fn in (lambda: unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(),
               lambda: unreal.EditorLevelLibrary.get_editor_world()):
        try:
            w = fn()
            if w:
                return w
        except Exception:  # noqa: BLE001
            pass
    return None


TRACE_DIAG = {}


def make_tracer(world):
    cls = proxy_class()

    diag = {"other": 0, "logged": 0, "complex": 0, "simple": 0, "land": 0, "coast": 0}
    TRACE_DIAG.update(diag)

    def one(x, y, complex_):
        r = unreal.SystemLibrary.line_trace_single(
            world, unreal.Vector(x, y, 30000.0), unreal.Vector(x, y, -15000.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, complex_, [], unreal.DrawDebugTrace.NONE, True)
        if isinstance(r, tuple):
            ok, hit = r[0], r[-1]
        else:
            ok, hit = True, r
        if not ok or hit is None:
            return None
        t = hit.to_tuple()
        return t if t[0] else None

    def trace(x, y):
        """(z, nx, ny, nz) of the ground under (x, y), or None. Complex trace first, simple if that hits nothing."""
        t = one(x, y, True)
        mode = "complex"
        if t is None:
            t = one(x, y, False)
            mode = "simple"
        if t is None:
            return None
        actor = t[9] if len(t) > 9 else None
        land = actor is not None and isinstance(actor, cls)
        coast = actor is not None and not land and is_coast(actor)
        if not (land or coast):
            TRACE_DIAG["other"] += 1
            if TRACE_DIAG["logged"] < 5:
                TRACE_DIAG["logged"] += 1
                try:
                    lab = actor.get_actor_label()
                except Exception:  # noqa: BLE001
                    lab = None
                log("non-ground hit (%s) at (%.0f, %.0f): actor %r class %s, z %.0f"
                    % (mode, x, y, lab, type(actor).__name__, t[5].z))
            return None                 # a building, boat or prop: not ground
        TRACE_DIAG[mode] += 1
        TRACE_DIAG["land" if land else "coast"] += 1
        p, n = t[5], t[7]
        return p.z, n.x, n.y, n.z
    return trace


def landscape_bounds(landscapes):
    x0 = y0 = 1e30
    x1 = y1 = -1e30
    for a in landscapes:
        try:
            o, e = a.get_actor_bounds(False)
            x0, x1 = min(x0, o.x - e.x), max(x1, o.x + e.x)
            y0, y1 = min(y0, o.y - e.y), max(y1, o.y + e.y)
        except Exception as ex:  # noqa: BLE001
            log("bounds of %s failed (%s)" % (a.get_actor_label(), ex))
    if x1 < x0:
        log("no landscape bounds, using +-60000")
        return -60000.0, 60000.0, -60000.0, 60000.0
    return x0, x1, y0, y1


def in_plateau(x, y):
    return PLATEAU[0] <= x <= PLATEAU[1] and PLATEAU[2] <= y <= PLATEAU[3]


def scatter(landscapes, assets):
    world = get_world()
    if world is None:
        log("SCATTER SKIPPED: no editor world")
        return None
    trace = make_tracer(world)
    x0, x1, y0, y1 = landscape_bounds(landscapes)
    area = (x1 - x0) * (y1 - y0) - max(0.0, min(x1, PLATEAU[1]) - max(x0, PLATEAU[0])) * \
        max(0.0, min(y1, PLATEAU[3]) - max(y0, PLATEAU[2]))
    step = math.sqrt(max(area, 1.0) / ATTEMPTS)
    log("landscape bounds x %.0f..%.0f y %.0f..%.0f, grid step %.0f cm" % (x0, x1, y0, y1, step))
    rng = random.Random(SEED)
    bush_t = [[] for _ in range(6)]      # index = tone * 2 + mesh
    rock_t = [[], []]
    nb = nr = tried = hits = 0
    errs = 0
    stats = {"plateau": 0, "nohit": 0, "water": 0, "z_min": 1e9, "z_max": -1e9}
    t_start = time.time()
    gx = int((x1 - x0) / step) + 1
    gy = int((y1 - y0) / step) + 1
    cells = [(i, j) for i in range(gx) for j in range(gy)]
    rng.shuffle(cells)                   # so a time/instance cap thins the whole landscape evenly
    for (i, j) in cells:
        if nb >= MAX_BUSHES and nr >= MAX_ROCKS:
            break
        if time.time() - t_start > TIME_BUDGET:
            log("trace time budget reached after %d tries" % tried)
            break
        x = x0 + (i + rng.random()) * step
        y = y0 + (j + rng.random()) * step
        if in_plateau(x, y):
            stats["plateau"] += 1
            continue
        tried += 1
        try:
            h = trace(x, y)
        except Exception as e:  # noqa: BLE001
            errs += 1
            if errs <= 3:
                log("line trace failed: %s" % e)
            if errs >= 50 and hits == 0:
                log("SCATTER ABORTED: 50 trace errors, none succeeded")
                return None
            continue
        if h is None:
            stats["nohit"] += 1
            if tried >= 300 and hits == 0:
                log("SCATTER ABORTED: 300 traces, no landscape hit")
                return None
            continue
        hits += 1
        z, nx_, ny_, nz = h
        stats["z_min"], stats["z_max"] = min(stats["z_min"], z), max(stats["z_max"], z)
        if z < SCRUB_MIN_Z:
            stats["water"] += 1
            continue
        slope = math.degrees(math.acos(max(-1.0, min(1.0, nz))))
        drift = vnoise(x / 6000.0, y / 6000.0, 3)             # drifts of scrub about 60 m across
        fine = vnoise(x / 900.0, y / 900.0, 9)
        alt = 1.0 - max(0.0, min(1.0, (z - 6500.0) / 3000.0))  # thin out above 65 m
        if slope < BUSH_SLOPE_DEG and nb < MAX_BUSHES:
            fall = 1.0 - max(0.0, (slope - 20.0) / (BUSH_SLOPE_DEG - 20.0))
            dens = max(0.0, (drift - 0.30) / 0.70) * (0.55 + 0.45 * fine) * fall * alt
            if rng.random() < dens * 0.95:
                w = rng.uniform(110.0, 260.0)
                tone = rng.choices((0, 1, 2), (0.45, 0.35, 0.20))[0]
                mesh = rng.randint(0, 1)
                yaw = rng.uniform(0.0, 360.0)
                for k in range(2):
                    ox, oy = (0.0, 0.0) if k == 0 else (rng.uniform(-0.45, 0.45) * w, rng.uniform(-0.45, 0.45) * w)
                    ww = w * (1.0 if k == 0 else rng.uniform(0.55, 0.8))
                    hh = ww * rng.uniform(0.55, 0.85)
                    bush_t[tone * 2 + mesh].append(
                        xform(x + ox, y + oy, z + hh * 0.12, yaw + k * 70.0, ww / 100.0,
                              ww * rng.uniform(0.85, 1.1) / 100.0, hh / 100.0,
                              pitch=rng.uniform(-6, 6), roll=rng.uniform(-6, 6)))
                nb += 1
                continue
        if slope >= ROCK_SLOPE_DEG and nr < MAX_ROCKS:
            if rng.random() < 0.22 * (0.5 + 0.5 * vnoise(x / 3000.0, y / 3000.0, 5)):
                w = rng.uniform(220.0, 700.0)
                # lean the rock part-way to the ground normal
                tilt_x = math.degrees(math.atan2(ny_, max(nz, 0.2))) * 0.5
                tilt_y = -math.degrees(math.atan2(nx_, max(nz, 0.2))) * 0.5
                rock_t[rng.randint(0, 1)].append(
                    xform(x, y, z + w * 0.05, rng.uniform(0.0, 360.0), w / 100.0 * rng.uniform(0.8, 1.25),
                          w / 100.0 * rng.uniform(0.7, 1.1), w / 100.0 * rng.uniform(0.45, 0.8),
                          pitch=tilt_y + rng.uniform(-8, 8), roll=tilt_x + rng.uniform(-8, 8)))
                nr += 1
    log("traces tried %d, landscape hits %d, plateau skipped %d, no hit %d, near water %d, errors %d"
        % (tried, hits, stats["plateau"], stats["nohit"], stats["water"], errs))
    log("trace diagnostics: %s" % TRACE_DIAG)
    if hits:
        log("ground z seen %.0f .. %.0f" % (stats["z_min"], stats["z_max"]))
    total = 0
    tone_names = ("a", "b", "c")
    for idx, ts in enumerate(bush_t):
        if ts:
            tone, mesh = divmod(idx, 2)
            ism_actor("%sbush_%s%d" % (P, tone_names[tone], mesh + 1), assets["bush%d" % mesh],
                      assets["bush_mat%d" % tone], ts, shadow=False)
            total += len(ts)
    for idx, ts in enumerate(rock_t):
        if ts:
            ism_actor("%srock_%d" % (P, idx + 1), assets["rock%d" % idx], assets["rock_mat"], ts, shadow=True)
            total += len(ts)
    log("scatter: %d bushes, %d rocks, %d instances total" % (nb, nr, total))
    return total


# ------------------------------------------------------------------ main
def main():
    log("destroyed %d old terrx_ actors" % clear_previous())
    landscapes = find_landscapes()
    if not landscapes:
        raise RuntimeError("no Landscape actor found in the level")
    log("%d landscape actor(s): %s" % (len(landscapes), ", ".join(a.get_actor_label() for a in landscapes)))

    mat = build_landscape_material()
    log("material %s built" % path_of(mat))
    assign_material(landscapes, mat)
    coast = find_coast()
    if coast:
        assign_coast(coast, mat)
    else:
        log("no bay_coast_terrain* static-mesh actor found")
    landscapes = landscapes + coast         # bounds for the scatter cover both

    assets = {}
    try:
        assets["bush_mat0"] = make_material("M_Terrx_Olive1", lin(88, 96, 58), 0.9, (0.8, 1.2))
        assets["bush_mat1"] = make_material("M_Terrx_Olive2", lin(106, 108, 66), 0.9, (0.8, 1.2))
        assets["bush_mat2"] = make_material("M_Terrx_Olive3", lin(72, 84, 50), 0.9, (0.8, 1.2))
        assets["rock_mat"] = make_material("M_Terrx_Limestone", lin(170, 160, 140), 0.9, (0.85, 1.1))
        for key, name, seed, kw in (("bush0", "SM_Terrx_Bush1", 31, dict(lo=0.62, hi=1.12)),
                                    ("bush1", "SM_Terrx_Bush2", 32, dict(lo=0.62, hi=1.12)),
                                    ("rock0", "SM_Terrx_Rock1", 41, dict(lo=0.55, hi=1.2, squash=0.9)),
                                    ("rock1", "SM_Terrx_Rock2", 42, dict(lo=0.5, hi=1.25, squash=0.8))):
            verts, tris = blob_mesh_data(seed, **kw)
            assets[key] = build_mesh(name, verts, tris)
            log("mesh %s: %d triangles" % (name, len(tris)))
    except Exception:  # noqa: BLE001
        log("SCATTER ASSETS FAILED, no scatter:\n" + traceback.format_exc())
        return
    scatter(landscapes, assets)


try:
    main()
    log("done. Nothing saved: review, then save the level and /Game/Bay/TerrainDetail.")
except Exception:  # noqa: BLE001
    log("ERROR:\n" + traceback.format_exc())
    write_log()
    raise
write_log()
