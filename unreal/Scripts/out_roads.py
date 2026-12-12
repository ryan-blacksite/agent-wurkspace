"""Job 34, out_roads: outskirts streets, the downtown grid carried out past the city edge.

Ryan (Dec 11): "Get all those agents working on shit in the city. I want to blast the fuck out of it to make it grow.
Don't tear anything down. Just add new shit where needed. Outskirts of the city to expand the city."

SWARM.md job 34, word for word: Every street in `NEW_AVENUES` and `NEW_CROSS_STREETS` (plus `PASEO_NORTH`
where it's dry land and clear): asphalt following the ground, kerbs, 5 m sidewalks, lane markings, zebra crossings
at the junctions, lamps every 25 m and street trees between them (reuse the part builders from `street_traffic.py` /
`city_grid.py`, new prefix). Where a new street meets an existing one, butt the asphalt edge to edge at the existing
height (no overlap, no step). Stop a street where it gets steeper than `SLOPE_ROAD` or runs into something; log where.

What it does (prefix oroadx_, folder City/Outskirts/Roads, new materials only in /Game/City/Outskirts/Roads):
- Additions only. Destroys only its own oroadx_ actors at the start; hides nothing, moves nothing.
- Builds every street in outskirts_plan.NEW_AVENUES and NEW_CROSS_STREETS, plus PASEO_NORTH, as ground-following
  roads: asphalt carriageway (reused MI_Grid_Asphalt_*), granite kerbs, 5 m concrete sidewalks (reused
  MI_Grid_WalkX/Y, MI_Grid_Granite), double-yellow centre lines, edge lines and lane dashes (reused
  MI_Grid_PaintYellow/White), zebra crossings + stop bars at built junctions, lamps every 25 m alternating sides
  and street trees between them (own simple builders under the oroadx_ prefix, in the look of street_traffic.py).
- The land is ungraded: each 10 m chunk is traced; a chunk is skipped and the run stops where the ground is
  missing (water), steeper than SLOPE_ROAD (10 %) along the road or too side-sloped, or blocked (Clearance).
  Junction boxes are flat slabs traced 3x3 first; runs butt edge to edge onto built junctions and onto existing
  downtown streets at the downtown asphalt height (-3798), only when the ground there is within 120 cm of it.
- Everything is instanced: one actor per part across the whole job.

Run in the live editor (PC session only):
    py "Scripts/out_roads.py"
Log: out_roads.txt next to this script.
"""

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
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "oroadx_"
FOLDER = "City/Outskirts/Roads"
ASSETS = "/Game/City/Outskirts/Roads"
GRID = "/Game/City/Grid"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

SEG = 1000.0          # road chunk marched at a time (cm)
SUBN = 5              # sub-slabs per chunk, each flat at its own ground height (no pitched pieces)
OV = 20.0             # each sub-slab runs this far under its neighbour so joints stay closed
HALF_ROAD = 1000.0    # carriageway half width (20 m, like the downtown grid)
KERB_W = 25.0
WALK_W = 500.0        # 5 m sidewalks
KERB_TOP = 15.0       # kerb / sidewalk top above the local asphalt top
LAMP_EVERY = 2500.0   # lamps every 25 m, alternating sides; one tree between two lamps
LAMP_IN = 1085.0      # lamp/tree line: 60 cm in from the kerb face onto the sidewalk
DT_ASPH = -3798.0     # downtown asphalt top: ties butt edge to edge at this height
TIE_TOL = 120.0       # ground at a tie must be within this of DT_ASPH or the run stops
JUNCTION_FLAT = 400.0 # a junction slab is flat; skip it if its ground varies more than this
X_SLOPE = 200.0       # stop a run where the ground differs more than this across the road

L = []
counts = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    counts[key] = counts.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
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
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(),
                                                                  unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """One actor per (part, mesh): box()/cyl()/ell() queue instances, flush() spawns the actors."""

    def __init__(self):
        self.q = {}

    def _add(self, key, mesh, mat, t, shadow=True):
        if (key, mesh) not in self.q:
            self.q[(key, mesh)] = (mat, [], shadow)
        self.q[(key, mesh)][1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, shadow=True):
        if min(sx, sy, sz) < 0.05:
            return
        self._add(key, CUBE, mat, xform(x, y, z, 0.0, sx / 100.0, sy / 100.0, sz / 100.0), shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.05 or r < 0.05:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def ell(self, key, mat, x, y, z, rx, ry, rz, shadow=True):
        if min(rx, ry, rz) < 0.05:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def flush(self):
        n = 0
        for (key, mesh), (mat, ts, shadow) in self.q.items():
            ism_actor(key, mesh, [mat], ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path)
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
    need = {
        "asph_ave": f"{GRID}/MI_Grid_Asphalt_Avenue",
        "asph_cross": f"{GRID}/MI_Grid_Asphalt_Cross",
        "asph_junction": f"{GRID}/MI_Grid_Asphalt_Junction",
        "walkx": f"{GRID}/MI_Grid_WalkX",
        "walky": f"{GRID}/MI_Grid_WalkY",
        "granite": f"{GRID}/MI_Grid_Granite",
        "paint_w": f"{GRID}/MI_Grid_PaintWhite",
        "paint_y": f"{GRID}/MI_Grid_PaintYellow",
    }
    mats = {}
    missing = []
    for key, path in need.items():
        m = unreal.load_asset(path)
        if m is None:
            missing.append(path)
        mats[key] = m
    if missing:
        raise RuntimeError(f"missing grid materials on this branch (fetch origin/main?): {missing}")
    mats["pole"] = make_mat("M_ORoad_Pole", (0.16, 0.16, 0.17), 0.45, 0.85)
    mats["head"] = make_mat("M_ORoad_Head", (0.05, 0.05, 0.055), 0.50, 0.60)
    mats["lens"] = make_mat("M_ORoad_Lens", (0.95, 0.82, 0.60), 0.40, 0.0, emit=3.0)
    mats["bark"] = make_mat("M_ORoad_Bark", (0.23, 0.22, 0.21), 0.90, 0.0)
    mats["leaf"] = make_mat("M_ORoad_Leaf", (0.075, 0.16, 0.07), 0.80, 0.0)
    mats["grate"] = make_mat("M_ORoad_Grate", (0.10, 0.10, 0.11), 0.60, 0.70)
    return mats


# ------------------------------------------------------------------ lamps and trees (own builders, in the look of street_traffic.py)
def lamp(batch, M, x, y, walk_top, toward_x):
    """Slim dark pole on the sidewalk, arm reaching over the road (+/-x when toward_x)."""
    s = 1.0 if toward_x > 0 else -1.0
    batch.box("lamp_base", M["pole"], x, y, walk_top + 3.0, 76.0, 76.0, 6.0)
    batch.cyl("lamp_pole_lo", M["pole"], x, y, walk_top, walk_top + 420.0, 11.0)
    batch.cyl("lamp_pole_hi", M["pole"], x, y, walk_top + 420.0, walk_top + 850.0, 7.5)
    batch.cyl("lamp_collar", M["pole"], x, y, walk_top + 760.0, walk_top + 782.0, 11.5)
    batch.box("lamp_arm", M["pole"], x + s * 95.0, y, walk_top + 830.0, 190.0, 12.0, 10.0)
    batch.box("lamp_head", M["head"], x + s * 190.0, y, walk_top + 836.0, 150.0, 46.0, 14.0)
    batch.box("lamp_lens", M["lens"], x + s * 190.0, y, walk_top + 828.0, 120.0, 34.0, 3.0, shadow=False)
    bump("lamps")


def tree(batch, M, rng, x, y, gnd):
    """Street tree: grate, clear trunk, three overlapping crowns (no ball-on-stick)."""
    h = rng.uniform(620.0, 900.0)
    batch.cyl("tree_grate", M["grate"], x, y, gnd, gnd + 6.0, 55.0)
    batch.cyl("tree_trunk", M["bark"], x, y, gnd, gnd + h * 0.60, rng.uniform(10.0, 15.0))
    batch.cyl("tree_limb", M["bark"], x + 8.0, y + 5.0, gnd + h * 0.40, gnd + h * 0.72, 6.0)
    for i in range(3):
        batch.ell("tree_crown", M["leaf"], x + rng.uniform(-70.0, 70.0), y + rng.uniform(-70.0, 70.0),
                  gnd + h * (0.60 + 0.15 * i), rng.uniform(95.0, 150.0), rng.uniform(95.0, 150.0),
                  rng.uniform(75.0, 120.0))
    bump("trees")


# ------------------------------------------------------------------ street and junction layout
def street_list():
    streets = []
    for i, a in enumerate(OP.NEW_AVENUES):
        streets.append({"id": f"AV{i}", "along": "y", "vc": (a[0] + a[1]) / 2.0, "hw": (a[1] - a[0]) / 2.0,
                        "a0": a[2], "a1": a[3], "x0": a[0], "x1": a[1], "y0": a[2], "y1": a[3]})
    for i, c in enumerate(OP.NEW_CROSS_STREETS):
        streets.append({"id": f"CS{i}", "along": "x", "vc": (c[2] + c[3]) / 2.0, "hw": (c[3] - c[2]) / 2.0,
                        "a0": c[0], "a1": c[1], "x0": c[0], "x1": c[1], "y0": c[2], "y1": c[3]})
    streets.append({"id": "PASEO_N", "along": "y", "vc": -4330.0, "hw": 1000.0,
                    "a0": 25500.0, "a1": 61500.0, "x0": -5330.0, "x1": -3330.0, "y0": 25500.0, "y1": 61500.0})
    return streets


def junction_list(streets):
    aves = [s for s in streets if s["along"] == "y" and s["id"] != "PASEO_N"]
    crosses = [s for s in streets if s["along"] == "x"]
    out = []
    for a in aves:
        for c in crosses:
            x0, x1 = max(a["x0"], c["x0"]), min(a["x1"], c["x1"])
            y0, y1 = max(a["y0"], c["y0"]), min(a["y1"], c["y1"])
            if x1 - x0 > 100.0 and y1 - y0 > 100.0:
                out.append({"rect": (x0, x1, y0, y1), "cx": (x0 + x1) / 2.0, "cy": (y0 + y1) / 2.0,
                            "ave": a["id"], "cross": c["id"], "built": False, "top": None})
    return out


EXIST_RECTS = None


def exist_rects():
    global EXIST_RECTS
    if EXIST_RECTS is None:
        EXIST_RECTS = list(CP.AVENUES) + list(CP.CROSS_STREETS) + [CP.PASEO_ROAD, CP.AXIS]
    return EXIST_RECTS


def tie_height(street, end):
    """DT_ASPH when this street end touches an existing downtown street across its full carriageway."""
    a = street["a0"] if end == "start" else street["a1"]
    vc = street["vc"]
    for (x0, x1, y0, y1) in exist_rects():
        touches = abs(x0 - a) <= 1.0 or abs(x1 - a) <= 1.0 or abs(y0 - a) <= 1.0 or abs(y1 - a) <= 1.0
        if not touches:
            continue
        if street["along"] == "y":
            # run end at y=a; the existing rect must span the carriageway in x and reach y=a
            if x0 <= vc - HALF_ROAD and vc + HALF_ROAD <= x1 and (abs(y0 - a) <= 1.0 or abs(y1 - a) <= 1.0):
                return DT_ASPH
        else:
            if y0 <= vc - HALF_ROAD and vc + HALF_ROAD <= y1 and (abs(x0 - a) <= 1.0 or abs(x1 - a) <= 1.0):
                return DT_ASPH
    return None


def gnd(clear, x, y):
    try:
        return clear.ground(x, y)
    except Exception:  # noqa: BLE001
        return None


def build_junction(clear, batch, M, j):
    x0, x1, y0, y1 = j["rect"]
    hs = []
    for fx in (0.0, 0.5, 1.0):
        for fy in (0.0, 0.5, 1.0):
            z = gnd(clear, x0 + (x1 - x0) * fx, y0 + (y1 - y0) * fy)
            if z is None:
                log(f"skip junction {j['ave']}x{j['cross']} at ({j['cx']:.0f},{j['cy']:.0f}): no ground (water?)")
                return False
            hs.append(z)
    if max(hs) - min(hs) > JUNCTION_FLAT:
        log(f"skip junction {j['ave']}x{j['cross']}: ground varies {max(hs) - min(hs):.0f} cm")
        return False
    jz = hs[4]
    if not clear.is_clear(x0, x1, y0, y1, jz - 250.0, jz + 1200.0, margin=0.0,
                           what=f"junction {j['ave']}x{j['cross']}"):
        return False
    cx, cy = j["cx"], j["cy"]
    batch.box("road_junction", M["asph_junction"], cx, cy, jz - 75.0, x1 - x0, y1 - y0, 150.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            batch.box("walk_corner", M["walkx"], cx + sx * 1250.0, cy + sy * 1250.0, jz + KERB_TOP - 30.0,
                      500.0, 500.0, 60.0)
    clear.claim(x0, x1, y0, y1, jz - 250.0, jz + 1200.0)
    j["built"] = True
    j["top"] = jz
    bump("junctions")
    return True


def put(batch, M, along, amid, alen, voff, wdt, zc, hgt, key, mat, shadow=True):
    """One flat box: amid = centre along the road, voff = across offset from the road centre."""
    if along == "y":
        batch.box(key, mat, voff, amid, zc, wdt, alen, hgt, shadow)
    else:
        batch.box(key, mat, amid, voff, zc, alen, wdt, hgt, shadow)


def av_point(street, a, v):
    return (v, a) if street["along"] == "y" else (a, v)


def run_bounds(street, junctions):
    """Split the street span at every junction rect it passes through."""
    bounds = []
    for j in junctions:
        x0, x1, y0, y1 = j["rect"]
        if street["along"] == "y":
            if x0 < street["vc"] < x1:
                lo, hi = max(y0, street["a0"]), min(y1, street["a1"])
                if hi > lo:
                    bounds.append((lo, hi, j))
        else:
            if y0 < street["vc"] < y1:
                lo, hi = max(x0, street["a0"]), min(x1, street["a1"])
                if hi > lo:
                    bounds.append((lo, hi, j))
    bounds.sort(key=lambda b: (b[0], b[1]))
    out = []
    cur_j = None
    pos = street["a0"]
    for lo, hi, j in bounds:
        if lo > pos + 1.0:
            out.append({"s0": pos, "s1": lo, "j0": cur_j, "j1": j})
        pos = hi
        cur_j = j
    if pos < street["a1"] - 1.0:
        out.append({"s0": pos, "s1": street["a1"], "j0": cur_j, "j1": None})
    return out


def slab_grounds(clear, street, amid, alen):
    """Ground at each sub-slab centre (road centre line) plus both road edges at the chunk middle."""
    n = SUBN
    step = alen / n
    gs = []
    for i in range(n):
        a = amid - alen / 2.0 + step * (i + 0.5)
        x, y = av_point(street, a, street["vc"])
        z = gnd(clear, x, y)
        if z is None:
            return None
        gs.append((a, z))
    a = amid
    xe0, ye0 = av_point(street, a, street["vc"] - HALF_ROAD - 400.0)
    xe1, ye1 = av_point(street, a, street["vc"] + HALF_ROAD + 400.0)
    e0, e1 = gnd(clear, xe0, ye0), gnd(clear, xe1, ye1)
    if e0 is None or e1 is None:
        return None
    return gs, e0, e1


def chunk_box(street, s, e, zmin, zmax):
    vc = street["vc"]
    w = HALF_ROAD + KERB_W + WALK_W + 100.0
    if street["along"] == "y":
        return (vc - w, vc + w, min(s, e), max(s, e), zmin, zmax)
    return (min(s, e), max(s, e), vc - w, vc + w, zmin, zmax)


def build_run(clear, batch, M, street, run, rng):
    along = street["along"]
    vc = street["vc"]
    s0, s1 = run["s0"], run["s1"]
    j0, j1 = run["j0"], run["j1"]
    asph_mat = M["asph_ave"] if along == "y" else M["asph_cross"]
    walk_mat = M["walky"] if along == "y" else M["walkx"]
    # tie heights at downtown ends; march outward from a tie so the butt joint is met first
    tie_s = tie_height(street, "start") if abs(s0 - street["a0"]) <= 1.0 else None
    tie_e = tie_height(street, "end") if abs(s1 - street["a1"]) <= 1.0 else None
    if tie_e is not None and tie_s is None:
        s0, s1 = s1, s0
        j0, j1 = j1, j0
        tie_s, tie_e = tie_e, tie_s
    tie0, tie1 = tie_s, tie_e
    if tie0 is not None:
        x, y = av_point(street, s0 + 50.0, vc)
        gz = gnd(clear, x, y)
        if gz is None or abs(gz - DT_ASPH) > TIE_TOL:
            log(f"stop {street['id']}: tie ground {gz} vs downtown {DT_ASPH:.0f}")
            return
    # march from s0
    a = s0
    start_top = j0["top"] if j0 is not None and j0["built"] else tie0
    first = True
    lamp_next = s0 + 1250.0
    lamp_side = 1.0
    last_lamp_a = None
    while a < s1 - 1.0:
        e = min(a + SEG, s1)
        if e - a < 400.0 and a > s0:
            e = s1
        amid = (a + e) / 2.0
        got = slab_grounds(clear, street, amid, e - a)
        if got is None:
            log(f"stop {street['id']} at {amid:.0f}: no ground (water or off the land)")
            return
        gs, e0, e1 = got
        tops = [z for _, z in gs]
        if max(tops) - min(tops) > OP.SLOPE_ROAD * (e - a):
            log(f"stop {street['id']} at {amid:.0f}: grade {max(tops) - min(tops):.0f} cm over {e - a:.0f} cm")
            return
        mid = sum(tops) / len(tops)
        if abs(e0 - mid) > X_SLOPE or abs(e1 - mid) > X_SLOPE:
            log(f"stop {street['id']} at {amid:.0f}: side slope ({e0 - mid:.0f}/{e1 - mid:.0f} cm)")
            return
        zmin, zmax = min(tops), max(tops)
        bx0, bx1, by0, by1, bz0, bz1 = chunk_box(street, a, e, zmin - 250.0, zmax + 1200.0)
        if not clear.is_clear(bx0, bx1, by0, by1, bz0, bz1, margin=0.0, what=f"{street['id']} at {amid:.0f}"):
            log(f"stop {street['id']} at {amid:.0f}: runs into something")
            return
        # place sub-slabs, each flat at its own ground height
        n = len(gs)
        step = (e - a) / n
        last_chunk = e >= s1 - 1.0
        for i, (sa, gz) in enumerate(gs):
            if first and i == 0 and start_top is not None:
                if abs(gz - start_top) <= 60.0:
                    gz = start_top
                    if abs(gz - gs[min(1, n - 1)][1]) > OP.SLOPE_ROAD * (e - a) + 60.0:
                        log(f"stop {street['id']} at {amid:.0f}: tie step too tall")
                        return
                else:
                    log(f"{street['id']} at {sa:.0f}: {abs(gz - start_top):.0f} cm step to junction/tie")
            if last_chunk and i == n - 1 and tie1 is not None and abs(gz - tie1) <= 60.0:
                gz = tie1
            slen = step + 2 * OV
            put(batch, M, along, sa, slen, vc, 2 * HALF_ROAD, gz - 75.0, 150.0, "road_asph", asph_mat)
            for sgn in (-1.0, 1.0):
                put(batch, M, along, sa, slen, vc + sgn * (HALF_ROAD + KERB_W / 2.0), KERB_W,
                    gz + KERB_TOP - 22.5, 45.0, "road_kerb", M["granite"])
                put(batch, M, along, sa, slen, vc + sgn * (HALF_ROAD + KERB_W + WALK_W / 2.0), WALK_W,
                    gz + KERB_TOP - 30.0, 60.0, "road_walk", walk_mat)
            for sgn in (-1.0, 1.0):
                put(batch, M, along, sa, slen, vc + sgn * 20.0, 12.0, gz + 0.15, 0.7,
                    "road_centre", M["paint_y"], shadow=False)
                put(batch, M, along, sa, slen, vc + sgn * (HALF_ROAD - 60.0), 12.0, gz + 0.15, 0.7,
                    "road_edge", M["paint_w"], shadow=False)
            bump("slabs")
        # one lane dash per lane per chunk, at the middle sub-slab's height so it sits on the asphalt
        dmid = gs[len(gs) // 2][1]
        put(batch, M, along, amid, 300.0, vc - 500.0, 14.0, dmid + 0.15, 0.7, "road_dash", M["paint_w"], shadow=False)
        put(batch, M, along, amid, 300.0, vc + 500.0, 14.0, dmid + 0.15, 0.7, "road_dash", M["paint_w"], shadow=False)
        # zebra + stop bar where the run leaves a built junction (before the chunk claim below)
        long_run = (s1 - s0) >= 1000.0
        if first and long_run and j0 is not None and j0["built"]:
            zebra(clear, batch, M, street, s0 + 450.0, 1.0)
            put(batch, M, along, s0 + 800.0, 40.0, vc, 2 * HALF_ROAD - 120.0, mid + 0.15, 0.7,
                "road_stop", M["paint_w"], shadow=False)
        if e >= s1 - 1.0 and long_run and j1 is not None and j1["built"]:
            zebra(clear, batch, M, street, s1 - 450.0, -1.0)
            put(batch, M, along, s1 - 800.0, 40.0, vc, 2 * HALF_ROAD - 120.0, mid + 0.15, 0.7,
                "road_stop", M["paint_w"], shadow=False)
        # lamps and trees (checked against other actors and earlier chunks, but not
        # claimed: they stand clear of each other by spacing, and a claim box crossing a
        # chunk boundary would stop the next chunk). Kept strictly inside [a, e] so the
        # next chunk's check never touches them.
        while lamp_next < e - 80.0:
            lamp_a = lamp_next
            lamp_next += LAMP_EVERY
            if lamp_a < a + 80.0:
                lamp_a = a + 80.0
            if lamp_a > e - 80.0:
                lamp_a = e - 80.0
            x, y = av_point(street, lamp_a, vc + lamp_side * LAMP_IN)
            xg, yg = av_point(street, lamp_a, vc)
            gz = gnd(clear, xg, yg)
            if gz is None:
                continue
            wt = gz + KERB_TOP
            if clear.is_clear(x - 60.0, x + 60.0, y - 60.0, y + 60.0, wt - 50.0, wt + 950.0, margin=0.0,
                              what=f"{street['id']} lamp at {lamp_a:.0f}"):
                toward = vc - (vc + lamp_side * LAMP_IN)
                if along == "y":
                    lamp(batch, M, x, y, wt, toward)
                else:
                    lamp_y(batch, M, x, y, wt, toward)
            if last_lamp_a is not None:
                ta = (last_lamp_a + lamp_a) / 2.0
                if a + 160.0 <= ta <= e - 160.0:
                    tx, ty = av_point(street, ta, vc - lamp_side * LAMP_IN)
                    txg, tyg = av_point(street, ta, vc)
                    tz = gnd(clear, txg, tyg)
                    if tz is not None and clear.is_clear(tx - 150.0, tx + 150.0, ty - 150.0, ty + 150.0,
                                                        tz, tz + 1100.0, margin=0.0,
                                                        what=f"{street['id']} tree at {ta:.0f}"):
                        tree(batch, M, rng, tx, ty, tz + KERB_TOP)
            last_lamp_a = lamp_a
            lamp_side = -lamp_side
        clear.claim(bx0, bx1, by0, by1, bz0, bz1)
        first = False
        a = e
    bump("runs")


def lamp_y(batch, M, x, y, walk_top, toward_y):
    """Lamp variant for cross streets: the arm reaches along +/-y instead of +/-x."""
    s = 1.0 if toward_y > 0 else -1.0
    batch.box("lamp_base", M["pole"], x, y, walk_top + 3.0, 76.0, 76.0, 6.0)
    batch.cyl("lamp_pole_lo", M["pole"], x, y, walk_top, walk_top + 420.0, 11.0)
    batch.cyl("lamp_pole_hi", M["pole"], x, y, walk_top + 420.0, walk_top + 850.0, 7.5)
    batch.cyl("lamp_collar", M["pole"], x, y, walk_top + 760.0, walk_top + 782.0, 11.5)
    batch.box("lamp_arm", M["pole"], x, y + s * 95.0, walk_top + 830.0, 12.0, 190.0, 10.0)
    batch.box("lamp_head", M["head"], x, y + s * 190.0, walk_top + 836.0, 46.0, 150.0, 14.0)
    batch.box("lamp_lens", M["lens"], x, y + s * 190.0, walk_top + 828.0, 34.0, 120.0, 3.0, shadow=False)
    bump("lamps")


def zebra(clear, batch, M, street, a, _dir):
    """Zebra bars across the carriageway at along-coordinate a; each bar at its own ground height."""
    along = street["along"]
    vc = street["vc"]
    n = 0
    for i in range(9):
        v = vc - 880.0 + i * 220.0
        x, y = av_point(street, a, v)
        gz = gnd(clear, x, y)
        if gz is None:
            continue
        if along == "y":
            x0, x1, y0, y1 = x - 30.0, x + 30.0, y - 150.0, y + 150.0
        else:
            x0, x1, y0, y1 = x - 150.0, x + 150.0, y - 30.0, y + 30.0
        if clear.is_clear(x0, x1, y0, y1, gz - 10.0, gz + 120.0, margin=0.0,
                           what=f"{street['id']} zebra bar"):
            if along == "y":
                batch.box("road_zebra", M["paint_w"], x, y, gz + 0.15, 60.0, 300.0, 0.7, shadow=False)
            else:
                batch.box("road_zebra", M["paint_w"], x, y, gz + 0.15, 300.0, 60.0, 0.7, shadow=False)
            n += 1
    if n:
        bump("zebras")


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    streets = street_list()
    junctions = junction_list(streets)
    log(f"streets: {len(streets)}, junctions: {len(junctions)}")
    clear = CC.Clearance(own_prefix=P, log=log)
    M = build_materials()
    batch = Batch()

    for j in junctions:
        try:
            build_junction(clear, batch, M, j)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED junction {j['ave']}x{j['cross']}: {e}\n{traceback.format_exc()[-800:]}")
    nb = sum(1 for j in junctions if j["built"])
    log(f"junctions built: {nb}/{len(junctions)}")

    for street in streets:
        rng = random.Random(OP.seed(street["id"]) + 3434)
        for r in run_bounds(street, junctions):
            if r["s1"] - r["s0"] < 400.0:
                log(f"skip {street['id']} run {r['s0']:.0f}..{r['s1']:.0f}: too short")
                continue
            try:
                build_run(clear, batch, M, street, r, rng)
            except Exception as e:  # noqa: BLE001
                log(f"FAILED {street['id']} run {r['s0']:.0f}..{r['s1']:.0f}: {e}\n{traceback.format_exc()[-800:]}")
    batch.flush()
    log("counts: " + (", ".join(f"{k} {v}" for k, v in sorted(counts.items())) or "nothing"))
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
