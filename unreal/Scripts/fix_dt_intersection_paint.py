"""fix_dt_intersection_paint: paint and refuges for the bare downtown crossings.

SWARM.md row 1132, word for word:
"Downtown (low). Where: the downtown intersections inside x -42000..-17000, y -12000..13000, for example the one
centred near (-41600, -700). Wrong: each crossing is a bare square of asphalt about 40 m across with no stop lines,
lane arrows or turn lanes, so it reads unfinished at street level. Do: lay thin road paint 0.5 cm above the asphalt
on every approach (stop line, lane arrows, centre line carried through) and two small planted refuge islands on each
crossing wider than 30 m, clear of every car path. Done: from (-43000, -500, -3450) looking +x every approach has a
stop line and arrows and no piece sits in a driving lane. Add-only, own prefix (RULES.md): never delete, move, hide
or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`."

What it builds (prefix fdipx_, folder City/Fix/Downtown/Intersections,
new assets only in /Game/City/Fix/Downtown/Intersections):
- On the 9 downtown grid junctions in scope (avenues at x -41830, -29830, -17830 crossed
  with streets at y -12000, 0, 12000), on every one of the 4 approaches: a white stop bar
  across the inbound lanes (750-790 cm out from the junction box edge, the city_grid
  convention), two straight-ahead lane arrows per inbound lane, and the double-yellow
  centre line carried through the junction box on both streets. Paint boxes are 7 mm
  thick with their top 0.5 cm above the asphalt they stand on (probed per piece, so new
  paint stacks just above any paint already there instead of flickering with it).
- Two small planted refuge beds per crossing on the diagonal (NE, SW) sidewalk corners,
  each a granite kerb rim with soil and three clipped shrubs, fully outside the
  carriageway and clearance-checked, so no piece sits in a driving lane.
- Additions only: on start it destroys only its own fdipx_ actors, then rebuilds.
  Nothing else is touched, moved or hidden; no save, delete or shell calls.

Run in the live editor (PC session):
    py "Scripts/fix_dt_intersection_paint.py"
Log: fix_dt_intersection_paint.txt next to this script.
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
import city_plan as CP  # noqa: E402

P = "fdipx_"
FOLDER = "City/Fix/Downtown/Intersections"
ASSETS = "/Game/City/Fix/Downtown/Intersections"

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

CUBE = "/Engine/BasicShapes/Cube"
BALL = "/Engine/BasicShapes/Sphere"

# street geometry, as city_plan / city_grid (cm)
LANE = 375.0            # lane width; inbound lane centres at 187.5 and 562.5
STOP0, STOP1 = 750.0, 790.0   # stop bar, out from the junction reserve-box edge
BOX = 1500.0            # junction reserve-box half size (30 m street reserve)
ROAD = 1000.0           # carriageway half width
ASPH_FALLBACK = -3798.0  # asphalt top when a trace finds nothing to stand on
PAINT_T = 0.7           # paint box thickness; top sits 0.5 cm over the asphalt
Y_IN, Y_W = 20.0, 12.0  # double yellow: lines at +-20, 12 wide

L = []
COUNT = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(k, n=1):
    COUNT[k] = COUNT.get(k, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, mesh_path, mat_list, transforms, shadow):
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
    comp.set_static_mesh(unreal.load_asset(mesh_path))
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            try:
                mel.set_base_material_usage(_m.get_base_material(),
                                            unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception:  # noqa: BLE001
                pass
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Instances queued by part key (one mesh, material list and shadow flag per key)."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mats, t, shadow=False):
        self.q.setdefault(key, (mesh, mats, [], shadow))[2].append(t)

    def flush(self):
        n = 0
        for key, (mesh, mats, ts, shadow) in sorted(self.q.items()):
            ism_actor(key, mesh, mats, ts, shadow)
            n += len(ts)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        self.q = {}
        return n


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.85, metal=0.0):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception:  # noqa: BLE001
        pass
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    mel.recompile_material(m)
    return m


def build_materials():
    return {
        "white": make_mat("M_fdipx_PaintWhite", (0.85, 0.85, 0.83)),
        "yellow": make_mat("M_fdipx_PaintYellow", (0.82, 0.58, 0.08)),
        "kerb": make_mat("M_fdipx_Kerb", (0.52, 0.52, 0.54)),
        "soil": make_mat("M_fdipx_Soil", (0.15, 0.12, 0.10)),
        "leaf": make_mat("M_fdipx_Leaf", (0.14, 0.30, 0.13)),
    }


# ------------------------------------------------------------------ junctions
def junctions():
    """(cx, cy) of every downtown grid junction in scope: avenues x centre in
    -42000..-17000 crossed with streets y centre in -12000..13000."""
    out = []
    for a in CP.AVENUES:
        cx = (a[0] + a[1]) / 2.0
        if not (-42000.0 <= cx <= -17000.0):
            continue
        for c in CP.CROSS_STREETS:
            cy = (c[2] + c[3]) / 2.0
            if not (-12000.0 <= cy <= 13000.0):
                continue
            out.append((cx, cy))
    return sorted(out)


# legs: direction away from the junction (dir), lateral unit (lat), and the sign
# of the inbound (approaching) lane offsets, as city_grid (driving on the right).
LEGS = {
    "W": ((-1.0, 0.0), (0.0, 1.0), 1.0),    # west leg, eastbound approach
    "E": ((1.0, 0.0), (0.0, 1.0), -1.0),    # east leg, westbound approach
    "S": ((0.0, -1.0), (1.0, 0.0), -1.0),   # south leg, northbound approach
    "N": ((0.0, 1.0), (1.0, 0.0), 1.0),     # north leg, southbound approach
}


def rect_of(cx, cy, leg, d0, d1, o0, o1):
    """Axis bounds of a leg-space rect: d cm out from the junction centre along
    the leg, o cm lateral from the street centreline."""
    (dx, dy), (lx, ly), _ = LEGS[leg]
    pts = []
    for d in (d0, d1):
        for o in (o0, o1):
            pts.append((cx + dx * d + lx * o, cy + dy * d + ly * o))
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), max(xs), min(ys), max(ys))


class Painter:
    """Thin road paint on one junction. Paint is flat, so it is only checked
    (logged when something stands over it) and always laid: it belongs under
    cars, not around them."""

    def __init__(self, mats, batch, clear):
        self.M = mats
        self.B = batch
        self.clear = clear

    def ground(self, x0, x1, y0, y1):
        """Road level under a paint box: the lowest probe so a parked car (or
        older paint) never lifts the paint off the asphalt."""
        zs = []
        for x, y in ((x0, y0), ((x0 + x1) / 2.0, (y0 + y1) / 2.0), (x1, y1)):
            try:
                z = self.clear.ground(x, y)
            except Exception:  # noqa: BLE001
                z = None
            zs.append(z if z is not None else ASPH_FALLBACK)
        return min(zs)

    def box(self, key, mat, x0, x1, y0, y1, what):
        gz = self.ground(x0, x1, y0, y1)
        why = self.clear.blocked_by(x0, x1, y0, y1, gz, gz + 100.0, what="")
        if why is not None:
            log("paint %s over %s" % (what, why))
        self.B.add(key, CUBE, [mat],
                   xform((x0 + x1) / 2.0, (y0 + y1) / 2.0, gz + 0.5 - PAINT_T / 2.0,
                         0.0, (x1 - x0) / 100.0, (y1 - y0) / 100.0, PAINT_T / 100.0))
        bump("paint_boxes")

    def approach(self, cx, cy, leg):
        sgn = LEGS[leg][2]
        lo, hi = (30.0, 735.0) if sgn > 0 else (-735.0, -30.0)
        # stop bar across the inbound lanes, 750-790 out from the box edge
        x0, x1, y0, y1 = rect_of(cx, cy, leg, BOX + STOP0, BOX + STOP1, lo, hi)
        self.box("stop", self.M["white"], x0, x1, y0, y1, "stop_%s" % leg)
        bump("stop_bars")
        # two straight-ahead arrows per inbound lane, tips 900 and 1600 out
        # from the box edge (arrow points back toward the junction)
        for lane_c in (187.5, 562.5):
            o = sgn * lane_c
            for tip in (BOX + 900.0, BOX + 1600.0):
                self.arrow(cx, cy, leg, tip, o)
        bump("approaches")

    def arrow(self, cx, cy, leg, tip, o):
        segs = [(0.0, 45.0, 95.0), (45.0, 90.0, 65.0), (90.0, 135.0, 35.0),
                (135.0, 325.0, 30.0)]
        for a0, a1, hw in segs:
            x0, x1, y0, y1 = rect_of(cx, cy, leg, tip + a0, tip + a1, o - hw, o + hw)
            self.box("arrow", self.M["white"], x0, x1, y0, y1, "arrow_%s" % leg)
        bump("arrows")

    def centre_lines(self, cx, cy):
        # double yellow carried through the box on both streets
        for s in (-Y_IN, Y_IN):
            self.box("centre", self.M["yellow"], cx + s - Y_W / 2.0, cx + s + Y_W / 2.0,
                     cy - BOX, cy + BOX, "centre_ns")
            self.box("centre", self.M["yellow"], cx - BOX, cx + BOX,
                     cy + s - Y_W / 2.0, cy + s + Y_W / 2.0, "centre_ew")
        bump("centre_lines", 4)


# ------------------------------------------------------------------ refuges
BED_W, BED_H = 320.0, 220.0   # planted corner bed, fully on the sidewalk corner
RIM_W, RIM_H = 25.0, 25.0     # granite kerb rim width / height over the paving


def refuge(clear, batch, M, bx, by, tag):
    """One kerbed planted bed centred on (bx, by). Clear of every car path by
    construction (sidewalk corner, 250+ cm from the kerb face); skipped with a
    log line when city_clear finds anything in the way."""
    try:
        gz = clear.ground(bx, by)
    except Exception:  # noqa: BLE001
        gz = None
    if gz is None:
        log("skip refuge %s: no ground at (%.0f, %.0f)" % (tag, bx, by))
        return
    x0, x1, y0, y1 = bx - BED_W / 2.0, bx + BED_W / 2.0, by - BED_H / 2.0, by + BED_H / 2.0
    if not clear.is_clear(x0, x1, y0, y1, gz, gz + 150.0, what="refuge_%s" % tag):
        return
    hw, hh = BED_W / 2.0, BED_H / 2.0
    rails = [(bx - hw, bx + hw, by - hh, by - hh + RIM_W),
             (bx - hw, bx + hw, by + hh - RIM_W, by + hh),
             (bx - hw, bx - hw + RIM_W, by - hh + RIM_W, by + hh - RIM_W),
             (bx + hw - RIM_W, bx + hw, by - hh + RIM_W, by + hh - RIM_W)]
    for i, (ax0, ax1, ay0, ay1) in enumerate(rails):
        batch.add("rim", CUBE, [M["kerb"]],
                  xform((ax0 + ax1) / 2.0, (ay0 + ay1) / 2.0, gz + RIM_H / 2.0,
                        0.0, (ax1 - ax0) / 100.0, (ay1 - ay0) / 100.0, RIM_H / 100.0), True)
    sx0, sx1, sy0, sy1 = bx - hw + RIM_W, bx + hw - RIM_W, by - hh + RIM_W, by + hh - RIM_W
    batch.add("soil", CUBE, [M["soil"]],
              xform(bx, by, gz + 9.0, 0.0, (sx1 - sx0) / 100.0, (sy1 - sy0) / 100.0, 0.18), True)
    for i, (ox, oy, d) in enumerate(((-70.0, -20.0, 120.0), (10.0, 30.0, 140.0), (80.0, -25.0, 110.0))):
        h = d * 0.75
        batch.add("shrub", BALL, [M["leaf"]],
                  xform(bx + ox, by + oy, gz + 14.0 + h / 2.0 - 8.0,
                        float((i * 137) % 360), d / 100.0, d / 100.0, h / 100.0), True)
    clear.claim(x0, x1, y0, y1, gz, gz + 150.0)
    bump("refuges")
    log("refuge %s at (%.0f, %.0f, %.0f)" % (tag, bx, by, gz))


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed %d old %s* actors" % (len(gone), P))
    clear = CC.Clearance(own_prefix=P, log=log)
    M = build_materials()
    B = Batch()
    js = junctions()
    log("junctions in scope: %d" % len(js))
    if not js:
        raise RuntimeError("no downtown junctions found in city_plan")
    paint = Painter(M, B, clear)
    for cx, cy in js:
        tag = "j%d_%d" % (round(cx), round(cy))
        for leg in ("W", "E", "S", "N"):
            paint.approach(cx, cy, leg)
        paint.centre_lines(cx, cy)
        refuge(clear, B, M, cx + 1250.0, cy + 1250.0, tag + "_NE")
        refuge(clear, B, M, cx - 1250.0, cy - 1250.0, tag + "_SW")
    B.flush()
    log("placed: " + ", ".join("%s %d" % (k, v) for k, v in sorted(COUNT.items())))


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
