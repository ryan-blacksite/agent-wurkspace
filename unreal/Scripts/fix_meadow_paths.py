"""fix_meadow_paths (SWARM.md row 1154 of the office swarm): West meadow park paths.

SWARM.md row 1154, word for word:
"West meadow (medium). Where: the open meadow west of the River Walk, x -5000..35000,
y -100000..-42000, with one terraced bar alone near (11500, -54500). Wrong: about 30 hectares
of empty grass between downtown and the coast, and the one venue has no path to it. Do: lay a
park path network on the ground: a 5 m main walk from the River Walk edge near (8000, -40000)
to the bar and on to the coast at (15000, -103000), side loops, lamps every 15 m, benches,
picnic lawns and four small pavilions with seating. Done: from (-6000, -70000, 8000) looking
+x the paths are visible and the bar is joined to the River Walk. Add-only, own prefix
(RULES.md): never delete, move, hide or edit another job's actors or materials; check each
spot with `city_clear` and stand pieces on `clear.ground()`."

What it builds (label prefix fmdpx_, folder City/Fix/Meadow/Paths, additions only: it destroys
only its own fmdpx_ actors at the start, hides and edits nothing else, and never saves):
- Main walk, 5 m wide (pale stone centre with dark granite edge strips), from the River Walk
  edge at (8000, -40000) through the terraced bar at (11500, -54500) to the coast at
  (15000, -103000). Built as short 4 m slabs, each traced to the ground with
  city_clear.Clearance.ground() and checked with is_clear() before it is queued, so the walk
  follows the meadow and stops clear of the bar's own structure while still reaching it.
- Four side loops (gravel-centred, 3 m wide): a west loop from (8500, -46000) round to
  (12500, -68000); an east loop from the bar to (13500, -77000); a south-west loop from
  (12500, -68000) to (14200, -87000); and a coast loop from (14200, -87000) to the coast end
  of the main walk. Short spurs (2.5 m) join each pavilion to its nearest path.
- Path lamps every 15 m along every walk and loop (alternating sides, 80 cm off the edge):
  dark pole, glowing globe, no light actors. Benches every 45 m on the main walk and every
  90 m on the loops, backs away from the path.
- Six picnic lawns of mown green beside the walks (cell slabs traced to the ground, each cell
  checked and claimed), each with two picnic tables.
- Four small open pavilions with seating (stone floor cells, six columns standing on traced
  ground, flat roof with a dark fascia band, hanging globes, two benches and a picnic table
  inside), each claimed after building: P1 south-east of the bar at (14500, -58500), joined by
  a spur from the main walk; P2 inside the west loop at (3500, -61500); P3 inside the east
  loop at (18500, -66500); P4 in the south-west meadow at (7500, -96500), joined by a spur
  from the main walk's coast reach.

New materials only, in /Game/City/Fix/Meadow/Paths (M_Fmdp_*). Pieces are engine Cube /
Cylinder / Sphere instances gathered into one ISM actor per part (Batch), so the whole
network is a few dozen actors. city_clear runs with allow_water=True because its bay-water
rectangle (x > 6500, y > -60000) covers dry meadow and the bar land here; every piece is
still traced to real ground and skipped (and logged) when there is no ground or the spot is
blocked. No piece is placed by a guessed height.

Run in the live editor (PC session only):
    py "Scripts/fix_meadow_paths.py"
Log: fix_meadow_paths.txt next to this script. Safe to re-run: it destroys every fmdpx_
actor first, then rebuilds.
"""

import math
import os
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

P = "fmdpx_"
FOLDER = "City/Fix/Meadow/Paths"
ASSETS = "/Game/City/Fix/Meadow/Paths"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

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


def ism_actor(label, sm, mat, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)             # labelled first: a failure below still leaves an fmdpx_ actor to clean up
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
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

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, shadow=True):
        """A cube centred at (x, y, z), sx along its yaw direction, sy across, sz up (all cm)."""
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, 0.0, sx / 100.0, sy / 100.0, sz / 100.0), shadow)

    def slab(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
        """An axis-aligned slab between two corners (x/y order either way)."""
        self.box(key, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                 abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), shadow=shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def sphere(self, key, mat, x, y, z, r, shadow=False):
        s = r * 2.0 / 100.0
        self._add(key, SPHERE, mat, xform(x, y, z, 0.0, 0.0, s, s, s), shadow)

    def flush(self):
        n = 0
        for key in sorted(self.q):
            mesh, mat, ts, shadow = self.q[key]
            ism_actor(key, mesh, mat, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log("instanced %d pieces in %d actors" % (n, k))
        return n


# ------------------------------------------------------------------ materials (own only)
def make_mat(name, rgb, rough=0.6, metal=0.0, emit=None):
    """Makes (or rebuilds) one plain material of this job under /Game/City/Fix/Meadow/Paths."""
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


def build_materials():
    return {
        "path_main": make_mat("M_Fmdp_PathPale", (0.62, 0.60, 0.55), 0.85),
        "gravel": make_mat("M_Fmdp_Gravel", (0.52, 0.48, 0.41), 0.95),
        "edge": make_mat("M_Fmdp_EdgeGranite", (0.16, 0.17, 0.18), 0.70),
        "lawn": make_mat("M_Fmdp_LawnGreen", (0.07, 0.22, 0.05), 0.95),
        "stone": make_mat("M_Fmdp_Stone", (0.58, 0.58, 0.55), 0.80),
        "white": make_mat("M_Fmdp_White", (0.78, 0.78, 0.75), 0.55),
        "slate": make_mat("M_Fmdp_RoofSlate", (0.13, 0.15, 0.17), 0.60, 0.10),
        "wood": make_mat("M_Fmdp_WoodSlat", (0.38, 0.24, 0.12), 0.80),
        "dark": make_mat("M_Fmdp_DarkMetal", (0.045, 0.047, 0.050), 0.45, 0.85),
        "glow": make_mat("M_Fmdp_LampGlow", (1.00, 0.82, 0.55), 0.40, 0.0, emit=2.2),
    }


# ------------------------------------------------------------------ layout
BAR = (11500.0, -54500.0)
MAIN = [(8000.0, -40000.0), (8500.0, -46000.0), (10000.0, -51000.0), BAR,
        (12000.0, -60000.0), (12500.0, -68000.0), (13500.0, -77000.0), (14200.0, -87000.0),
        (15000.0, -103000.0)]
LOOP_WEST = [(8500.0, -46000.0), (2500.0, -51000.0), (-500.0, -59000.0), (1500.0, -66000.0),
             (7000.0, -70000.0), (12500.0, -68000.0)]
LOOP_EAST = [BAR, (18000.0, -56000.0), (21500.0, -64000.0), (20000.0, -73000.0), (13500.0, -77000.0)]
LOOP_SW = [(12500.0, -68000.0), (5000.0, -72000.0), (1500.0, -80000.0), (4000.0, -88000.0),
           (9500.0, -91000.0), (14200.0, -87000.0)]
LOOP_COAST = [(14200.0, -87000.0), (19500.0, -90000.0), (21000.0, -96000.0), (18000.0, -101000.0),
              (15000.0, -103000.0)]

# (name, centre x, centre y, half width x, half width y)
LAWNS = [("lawn entry", 6000.0, -44000.0, 700.0, 550.0),
         ("lawn bar east", 15000.0, -62000.0, 700.0, 550.0),
         ("lawn mid west", 10200.0, -73000.0, 700.0, 550.0),
         ("lawn mid east", 17000.0, -80000.0, 700.0, 550.0),
         ("lawn south west", 11500.0, -93000.0, 700.0, 550.0),
         ("lawn coast loop", 17500.0, -94500.0, 800.0, 600.0)]
PAVILIONS = [("pavilion bar", 14500.0, -58500.0, 450.0, 350.0),
             ("pavilion west loop", 3500.0, -61500.0, 450.0, 350.0),
             ("pavilion east loop", 18500.0, -66500.0, 450.0, 350.0),
             ("pavilion south west", 7500.0, -96500.0, 450.0, 350.0)]
SPURS = [[(11800.0, -58500.0), (14050.0, -58500.0)],
         [(200.0, -61500.0), (3050.0, -61500.0)],
         [(21000.0, -66500.0), (18950.0, -66500.0)],
         [(14675.0, -96500.0), (7950.0, -96500.0)]]

# (points, width cm, kind) -- kind is "main", "loop" or "spur"
PATHS = [(MAIN, 500.0, "main"),
         (LOOP_WEST, 300.0, "loop"),
         (LOOP_EAST, 300.0, "loop"),
         (LOOP_SW, 300.0, "loop"),
         (LOOP_COAST, 300.0, "loop")] + [(s, 250.0, "spur") for s in SPURS]


def seg_len(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def samples(pts, step):
    """Yields (x, y, yaw_deg, dx, dy) every `step` cm along a polyline, starting half a step in."""
    segs = []
    total = 0.0
    for a, b in zip(pts, pts[1:]):
        ln = seg_len(a, b)
        if ln > 1e-6:
            segs.append((a, b, ln, total))
            total += ln
    d = step * 0.5
    i = 0
    while d < total:
        while i < len(segs) - 1 and d > segs[i][3] + segs[i][2]:
            i += 1
        a, b, ln, d0 = segs[i]
        t = (d - d0) / ln
        yield (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t,
               math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])),
               (b[0] - a[0]) / ln, (b[1] - a[1]) / ln)
        d += step


def ground_at(clear, x, y):
    """Traced ground top at (x, y) or None. No height is ever guessed (city_clear.ground)."""
    return clear.ground(x, y)


# ------------------------------------------------------------------ paths
def build_path(b, M, clear, pts, width, kind, what):
    """One walk as short slabs on traced ground: pale/gravel centre, dark edge strips butted to it.
    Each slab is checked with is_clear first; a blocked slab (the bar itself, a tree) is skipped
    and logged, so the walk reaches a venue and stops clear of it. Paths are not claimed: lamps
    and benches beside them check their own spots."""
    centre_key = "path_main" if kind == "main" else ("path_loop" if kind == "loop" else "path_spur")
    centre_mat = M["path_main"] if kind == "main" else M["gravel"]
    edge_w = 30.0
    centre_w = width - 2.0 * edge_w
    step = 400.0
    built = 0
    for a, bb in zip(pts, pts[1:]):
        ln = seg_len(a, bb)
        if ln < 1e-6:
            continue
        yaw = math.degrees(math.atan2(bb[1] - a[1], bb[0] - a[0]))
        dx, dy = (bb[0] - a[0]) / ln, (bb[1] - a[1]) / ln
        px, py = -dy, dx
        n = max(1, int(math.ceil(ln / step)))
        sl = ln / n
        for i in range(n):
            t = (i + 0.5) / n
            cx, cy = a[0] + (bb[0] - a[0]) * t, a[1] + (bb[1] - a[1]) * t
            g = ground_at(clear, cx, cy)
            if g is None:
                count("path_no_ground")
                continue
            ex = abs(dx) * (sl / 2.0 + 4.0) + abs(px) * (width / 2.0)
            ey = abs(dy) * (sl / 2.0 + 4.0) + abs(py) * (width / 2.0)
            if not clear.is_clear(cx - ex, cx + ex, cy - ey, cy + ey, g - 40.0, g + 90.0,
                                  what="%s slab at %.0f, %.0f" % (what, cx, cy)):
                continue
            top = g + 6.0
            b.box(centre_key, centre_mat, cx, cy, top - 7.0, sl + 8.0, centre_w, 14.0, yaw, shadow=False)
            for s in (-1.0, 1.0):
                ox, oy = cx + px * s * (centre_w / 2.0 + edge_w / 2.0), cy + py * s * (centre_w / 2.0 + edge_w / 2.0)
                b.box(centre_key + "_edge", M["edge"], ox, oy, top - 7.0, sl + 8.0, edge_w, 14.0, yaw, shadow=False)
            built += 1
    count("path_slabs_" + kind, built)
    log("%s: %d slabs built" % (what, built))
    return built


# ------------------------------------------------------------------ furniture
def bench_box_ok(clear, x, y, base, yaw, half_len, half_dep, what):
    r = math.radians(yaw)
    dx, dy = math.cos(r), math.sin(r)
    px, py = -dy, dx
    ex = abs(dx) * half_len + abs(px) * half_dep
    ey = abs(dy) * half_len + abs(py) * half_dep
    return clear.is_clear(x - ex, x + ex, y - ey, y + ey, base + 18.0, base + 140.0, what=what)


def bench(b, M, clear, x, y, yaw, back_sign, what, base_g=None):
    """A slatted park bench, 210 cm long, seat 50 cm up, back slats on the back_sign side.
    Stands on traced ground (or on base_g, a pavilion floor top)."""
    g = base_g if base_g is not None else ground_at(clear, x, y)
    if g is None:
        count("bench_no_ground")
        return False
    if not bench_box_ok(clear, x, y, g, yaw, 115.0, 70.0, what):
        return False
    r = math.radians(yaw)
    dx, dy = math.cos(r), math.sin(r)
    px, py = -dy * back_sign, dx * back_sign
    for e in (-75.0, 75.0):
        b.box("bench_foot", M["dark"], x + dx * e, y + dy * e, g + 22.5, 30.0, 50.0, 45.0, yaw)
    for off in (-30.0, 0.0, 30.0):
        ox, oy = -dy * off, dx * off
        b.box("bench_slat", M["wood"], x + ox, y + oy, g + 47.5, 210.0, 26.0, 5.0, yaw)
    for e in (-80.0, 80.0):
        b.box("bench_back_post", M["dark"], x + dx * e + px * 32.0, y + dy * e + py * 32.0,
              g + 45.0, 8.0, 8.0, 90.0, yaw)
    for hz in (72.0, 90.0):
        b.box("bench_back_slat", M["wood"], x + px * 34.0, y + py * 34.0, g + hz, 210.0, 4.0, 10.0, yaw)
    count("benches")
    return True


def picnic_table(b, M, clear, x, y, yaw, what, base_g=None):
    """A picnic table: wood top 190x95 at 74 cm, two side benches. Stands on traced ground."""
    g = base_g if base_g is not None else ground_at(clear, x, y)
    if g is None:
        count("table_no_ground")
        return False
    if not bench_box_ok(clear, x, y, g, yaw, 105.0, 95.0, what):
        return False
    r = math.radians(yaw)
    dx, dy = math.cos(r), math.sin(r)
    px, py = -dy, dx
    b.box("table_top", M["wood"], x, y, g + 74.0, 190.0, 95.0, 6.0, yaw)
    for e in (-70.0, 70.0):
        b.box("table_leg", M["dark"], x + dx * e, y + dy * e, g + 35.5, 10.0, 80.0, 71.0, yaw)
    for s in (-1.0, 1.0):
        b.box("table_seat", M["wood"], x + px * s * 68.0, y + py * s * 68.0, g + 45.0, 190.0, 28.0, 5.0, yaw)
    count("picnic_tables")
    return True


def lamp(b, M, clear, x, y, what):
    """One path lamp: flared base, 3.5 m dark pole, glowing globe. Emissive only, no light actor."""
    g = ground_at(clear, x, y)
    if g is None:
        count("lamp_no_ground")
        return False
    if not clear.is_clear(x - 40.0, x + 40.0, y - 40.0, y + 40.0, g - 20.0, g + 430.0, what=what):
        return False
    b.cyl("lamp_base", M["dark"], x, y, g, g + 25.0, 18.0)
    b.cyl("lamp_pole", M["dark"], x, y, g + 25.0, g + 350.0, 6.0)
    b.sphere("lamp_globe", M["glow"], x, y, g + 368.0, 17.0)
    b.cyl("lamp_cap", M["dark"], x, y, g + 380.0, g + 392.0, 9.0)
    count("lamps")
    return True


def furniture_along_paths(b, M, clear):
    """Lamps every 15 m on every walk (alternating sides); benches every 45 m on the main
    walk and every 90 m on the loops, backs away from the path. Junction duplicates are
    dropped (no second lamp within 9 m of one already placed)."""
    lamp_pts = []
    for pts, width, kind in PATHS:
        for i, (x, y, yaw, dx, dy) in enumerate(samples(pts, 1500.0)):
            side = 1.0 if i % 2 == 0 else -1.0
            px, py = -dy, dx
            lx, ly = x + px * side * (width / 2.0 + 80.0), y + py * side * (width / 2.0 + 80.0)
            if any(math.hypot(lx - qx, ly - qy) < 900.0 for qx, qy in lamp_pts):
                continue
            if lamp(b, M, clear, lx, ly, "lamp at %.0f, %.0f" % (lx, ly)):
                lamp_pts.append((lx, ly))
    for pts, width, kind in PATHS:
        if kind == "spur":
            continue
        step = 4500.0 if kind == "main" else 9000.0
        for i, (x, y, yaw, dx, dy) in enumerate(samples(pts, step)):
            side = 1.0 if i % 2 == 0 else -1.0
            px, py = -dy, dx
            bx, by = x + px * side * (width / 2.0 + 130.0), y + py * side * (width / 2.0 + 130.0)
            bench(b, M, clear, bx, by, yaw, side, "bench at %.0f, %.0f" % (bx, by))


# ------------------------------------------------------------------ lawns and pavilions
def lawn(b, M, clear, cx, cy, hw, hh, what):
    """A picnic lawn: mown-green cell slabs on traced ground (each cell checked and claimed low),
    with two picnic tables. Returns True when at least half the cells were built."""
    nx = max(1, int(math.ceil(2.0 * hw / 500.0)))
    ny = max(1, int(math.ceil(2.0 * hh / 500.0)))
    cw, ch = 2.0 * hw / nx, 2.0 * hh / ny
    built = 0
    for i in range(nx):
        for j in range(ny):
            x0, x1 = cx - hw + i * cw, cx - hw + (i + 1) * cw
            y0, y1 = cy - hh + j * ch, cy - hh + (j + 1) * ch
            g = ground_at(clear, (x0 + x1) / 2.0, (y0 + y1) / 2.0)
            if g is None:
                count("lawn_no_ground")
                continue
            if not clear.is_clear(x0, x1, y0, y1, g - 30.0, g + 60.0, what="%s cell" % what):
                continue
            b.slab("lawn", M["lawn"], x0, x1, y0, y1, g - 8.0, g + 4.0, shadow=False)
            clear.claim(x0, x1, y0, y1, g - 20.0, g + 16.0)
            built += 1
    built_any = built >= (nx * ny) / 2.0
    count("lawn_cells", built)
    if built_any:
        count("lawns")
        for k, (tx, ty, yaw) in enumerate([(cx - hw * 0.35, cy, 0.0), (cx + hw * 0.35, cy, 90.0)]):
            tg = ground_at(clear, tx, ty)
            if tg is not None:
                picnic_table(b, M, clear, tx, ty, yaw, "%s picnic table %d" % (what, k), base_g=tg + 4.0)
    log("%s: %d of %d lawn cells built" % (what, built, nx * ny))
    return built_any


def pavilion(b, M, clear, cx, cy, hw, hh, what):
    """A small open pavilion: stone floor cells on traced ground, six columns (each from its own
    traced ground up to one roof level), a flat slate roof over a white ceiling with a dark fascia
    band, three hanging globes, two benches and a picnic table. Checked as a whole, claimed after."""
    gs = []
    for sx, sy in [(cx - hw, cy - hh), (cx + hw, cy - hh), (cx - hw, cy + hh), (cx + hw, cy + hh), (cx, cy)]:
        g = ground_at(clear, sx, sy)
        if g is None:
            count("pavilion_no_ground")
            return False
        gs.append(g)
    gmin = min(gs)
    if not clear.is_clear(cx - hw, cx + hw, cy - hh, cy + hh, gmin - 30.0, gmin + 560.0, what=what):
        return False
    # floor cells following the ground
    nx = max(1, int(math.ceil(2.0 * hw / 450.0)))
    ny = max(1, int(math.ceil(2.0 * hh / 450.0)))
    cw, ch = 2.0 * hw / nx, 2.0 * hh / ny
    floor_top = {}
    for i in range(nx):
        for j in range(ny):
            x0, x1 = cx - hw + i * cw, cx - hw + (i + 1) * cw
            y0, y1 = cy - hh + j * ch, cy - hh + (j + 1) * ch
            g = ground_at(clear, (x0 + x1) / 2.0, (y0 + y1) / 2.0)
            if g is None:
                continue
            b.slab("pav_floor", M["stone"], x0, x1, y0, y1, g - 8.0, g + 8.0, shadow=False)
            floor_top[(i, j)] = g + 8.0
    # columns, then one roof level off the highest column foot
    col_xy = [(cx - hw + 60.0, cy - hh + 60.0), (cx + hw - 60.0, cy - hh + 60.0),
              (cx - hw + 60.0, cy + hh - 60.0), (cx + hw - 60.0, cy + hh - 60.0),
              (cx, cy - hh + 60.0), (cx, cy + hh - 60.0)]
    col_g = []
    for px_, py_ in col_xy:
        g = ground_at(clear, px_, py_)
        col_g.append(gmin if g is None else g)
    roof_z = max(col_g) + 340.0
    for (px_, py_), g in zip(col_xy, col_g):
        h = roof_z - g
        if h > 10.0:
            b.box("pav_col", M["white"], px_, py_, g + h / 2.0, 36.0, 36.0, h)
    # ceiling, roof slab, fascia band 2 cm proud of the roof edge
    b.box("pav_ceiling", M["white"], cx, cy, roof_z - 6.0, 2.0 * hw + 80.0, 2.0 * hh + 80.0, 12.0)
    b.box("pav_roof", M["slate"], cx, cy, roof_z + 11.0, 2.0 * hw + 120.0, 2.0 * hh + 120.0, 22.0)
    b.box("pav_fascia_n", M["dark"], cx, cy + hh + 58.0, roof_z + 4.0, 2.0 * hw + 124.0, 8.0, 36.0)
    b.box("pav_fascia_s", M["dark"], cx, cy - hh - 58.0, roof_z + 4.0, 2.0 * hw + 124.0, 8.0, 36.0)
    b.box("pav_fascia_w", M["dark"], cx - hw - 58.0, cy, roof_z + 4.0, 8.0, 2.0 * hh + 124.0, 36.0)
    b.box("pav_fascia_e", M["dark"], cx + hw + 58.0, cy, roof_z + 4.0, 8.0, 2.0 * hh + 124.0, 36.0)
    # hanging globes under the ceiling
    for gx in (cx - hw * 0.5, cx, cx + hw * 0.5):
        b.cyl("pav_globe_rod", M["dark"], gx, cy, roof_z - 38.0, roof_z - 12.0, 3.0, shadow=False)
        b.sphere("pav_globe", M["glow"], gx, cy, roof_z - 52.0, 15.0)
    # seating on the floor (traced ground + floor thickness), before the claim
    bench(b, M, clear, cx, cy - hh + 150.0, 0.0, -1.0, what + " bench S", base_g=gmin + 8.0)
    bench(b, M, clear, cx, cy + hh - 150.0, 0.0, 1.0, what + " bench N", base_g=gmin + 8.0)
    picnic_table(b, M, clear, cx, cy, 0.0, what + " table", base_g=gmin + 8.0)
    clear.claim(cx - hw, cx + hw, cy - hh, cy + hh, gmin - 30.0, roof_z + 60.0)
    count("pavilions")
    log("%s: built (floor %d cells, roof_z %.0f)" % (what, len(floor_top), roof_z))
    return True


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
    # allow_water: city_clear's bay rectangle (x > 6500, y > -60000) covers dry meadow and the
    # bar land in this job's area. Every piece is still traced to real ground with ground()
    # and skipped when there is none or the spot is blocked.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    total_len = 0.0
    for pts, width, kind in PATHS:
        total_len += sum(seg_len(a, bb) for a, bb in zip(pts, pts[1:]))
    log("path network: %d walks, %.0f m of path (main %.0f m)" %
        (len(PATHS), total_len / 100.0, sum(seg_len(a, bb) for a, bb in zip(MAIN, MAIN[1:])) / 100.0))

    names = ["main walk", "west loop", "east loop", "south-west loop", "coast loop"] + \
            ["pavilion spur %d" % (i + 1) for i in range(len(SPURS))]
    for (pts, width, kind), what in zip(PATHS, names):
        build_path(b, M, clear, pts, width, kind, what)

    furniture_along_paths(b, M, clear)

    for what, cx, cy, hw, hh in LAWNS:
        lawn(b, M, clear, cx, cy, hw, hh, what)
    for what, cx, cy, hw, hh in PAVILIONS:
        pavilion(b, M, clear, cx, cy, hw, hh, what)

    n = b.flush()
    log("placed: %s" % ", ".join("%s %d" % kv for kv in sorted(placed.items())))
    log("done: %d instances; skipped %d blocked spots, cleared %d vegetation" % (n, clear.skipped, clear.cleared))
    log("check: the main walk joins the River Walk edge (8000, -40000) to the bar (11500, -54500) "
        "and on to the coast (15000, -103000); from (-6000, -70000, 8000) looking +x the main walk, "
        "west and south-west loops, lawns and pavilion P2/P4 read across the meadow")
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
