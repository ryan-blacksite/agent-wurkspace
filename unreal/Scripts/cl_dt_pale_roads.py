"""Job 221, cl_dt_pale_roads: Downtown road surface is pale and blotchy.

Ryan (CLEANUP_NOTES.md, Dec 13): "Downtown: Road surface is pale and blotchy".
- Where: the Axis at x -8000..-20000 and the junction at x -17800, y -36000.
  Shots 13_dt_axis_street.jpg, 34_dt_south_edge_street.jpg.
- What's wrong: "The asphalt looks almost white, with pale cloud-shaped patches in the junctions."
- Done looks like: "The asphalt is dark grey with fine wear, and no pale blotches show."

What it builds and where: a thin dark-asphalt resurfacing veneer over every downtown grid
carriageway (all four avenues in city_plan.AVENUES, all six cross streets in
city_plan.CROSS_STREETS including the Axis, and all 24 junction boxes), inset to the
carriageway between the kerb faces so kerbs, gutters, sidewalks, paint, grates and
manholes keep showing. Tile tops sit 0.2 cm over the old asphalt top (-3798.0) and
0.3 cm under the paint tops, so no two surfaces are coplanar. The veneer uses three new
darker asphalt material instances (avenue / cross / junction) in
/Game/City/Cleanup/Roads with the macro brightness variation turned down, so the whole
grid reads as one even dark grey with fine wear and the junctions stop reading pale.

Run in the live editor (no save step: whoever reviews the result saves it):
    py "Scripts/cl_dt_pale_roads.py"
Safe to run again: it destroys every cl221x_* actor first, then rebuilds. Additions only:
it never destroys, moves, re-materials or edits any other actor, and hides nothing.
Log: cl_dt_pale_roads.txt next to this script.
"""

import math
import os
import sys
import traceback

import unreal

PROJECT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
try:
    _HERE = os.path.abspath(__file__)
except NameError:
    _HERE = os.path.join(PROJECT, "Scripts", "cl_dt_pale_roads.py")
HERE = os.path.dirname(_HERE)
sys.path.insert(0, HERE)

import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402

try:
    import importlib

    importlib.reload(CC)
    importlib.reload(CP)
except Exception:  # noqa: BLE001
    pass

LOG_PATH = os.path.splitext(_HERE)[0] + ".txt"

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []

P = "cl221x_"
FOLDER = "City/Cleanup/Roads"
GAME = "/Game/City/Cleanup/Roads"
GRID_GAME = "/Game/City/Grid"
CUBE = "/Engine/BasicShapes/Cube"

ASPH_TOP = -3798.0            # top of the city_grid asphalt slabs (city_grid.py)
V_BOT, V_TOP = ASPH_TOP - 1.0, ASPH_TOP + 0.2   # veneer: foot inside the old slab, top over it
PAINT_TOP = ASPH_TOP + 0.5    # city_grid paint tops: 0.3 cm over the veneer, still showing
FACE_IN = 5.0                 # veneer stops this far short of each kerb face (dodges the gutter lip)
SHRINK = 45.0                # clearance box is shrunk this far in plan (kerbs/gutters stay out of it)
TILE = 600.0                   # veneer tile length along the street (cm): short enough that a
JTILE = 500.0                  # skipped tile hugs its car or kerb; junction tiles use this step
MIN_TILE = 30.0


def log(s):
    L.append(s)


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
made = []


def ism_actor(label, sm, mat, transforms):
    """One actor carrying every instance of one mesh+material (an InstancedStaticMeshComponent)."""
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", True)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    made.append(a)
    return a


def make_dark_asphalt():
    """Three darker asphalt instances on M_Grid_Asphalt: avenue (tracks along y), cross
    (tracks along x) and junction (no tracks, macro nearly flat). Returns dict key -> MI."""
    parent = unreal.load_asset(GRID_GAME + "/M_Grid_Asphalt")
    if parent is None:
        raise RuntimeError("missing parent material " + GRID_GAME + "/M_Grid_Asphalt")
    micro = unreal.load_asset(GRID_GAME + "/T_Grid_Asphalt")
    micro_n = unreal.load_asset(GRID_GAME + "/T_Grid_Asphalt_N")
    macro = unreal.load_asset(GRID_GAME + "/T_Grid_Macro")
    for path in (GRID_GAME + "/T_Grid_Asphalt", GRID_GAME + "/T_Grid_Asphalt_N", GRID_GAME + "/T_Grid_Macro"):
        if unreal.load_asset(path) is None:
            raise RuntimeError("missing texture " + path)
    cfg = {
        "Ave": dict(TrackAxis=0.0, TrackCentre=-53830.0, TrackPitch=12000.0,
                    FadeCentre=-36000.0, FadeStart=1500.0, TrackDark=0.22,
                    MacroStrength=0.12),
        "Cross": dict(TrackAxis=1.0, TrackCentre=-36000.0, TrackPitch=12000.0,
                      FadeCentre=-53830.0, FadeStart=1500.0, TrackDark=0.22,
                      MacroStrength=0.12),
        "Junc": dict(TrackDark=0.0, MacroStrength=0.08),
    }
    out = {}
    for key, sc in cfg.items():
        name = "MI_Cl221_Asphalt" + key
        mi = unreal.load_asset(GAME + "/" + name)
        if mi is None:
            mi = tools.create_asset(name, GAME, unreal.MaterialInstanceConstant,
                                    unreal.MaterialInstanceConstantFactoryNew())
        mi.set_editor_property("parent", parent)
        scalars = dict(TileU=120.0, TileV=120.0, TileMacro=1800.0, RoughLo=0.32, RoughHi=0.55,
                       NormalStrength=1.0, TrackInner=0.0, TrackLane=375.0, TrackOuter=750.0,
                       TrackGauge=0.227, TrackWidth=0.09)
        scalars.update(sc)
        for k, v in scalars.items():
            mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
        mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(0.45, 0.45, 0.46, 1.0))
        mel.set_material_instance_texture_parameter_value(mi, "Micro", micro)
        mel.set_material_instance_texture_parameter_value(mi, "Normal", micro_n)
        mel.set_material_instance_texture_parameter_value(mi, "Macro", macro)
        mel.update_material_instance(mi)
        out[key] = mi
        log("material: " + GAME + "/" + name + " (parent M_Grid_Asphalt, tint 0.45, macro "
            + str(scalars["MacroStrength"]) + ", track dark " + str(scalars["TrackDark"]) + ")")
    return out


def removals():
    n = 0
    for a in list(ea.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            n += 1
    log("removals: %d own (%s*) actors destroyed" % (n, P))


def splits(a0, a1, step=TILE):
    """Split a0..a1 into nearly equal pieces none longer than step (no slivers)."""
    length = a1 - a0
    if length < MIN_TILE:
        return []
    n = max(1, int(math.ceil(length / step)))
    return [(a0 + length * i / n, a0 + length * (i + 1) / n) for i in range(n)]


def build(clear, mats):
    avs = sorted(CP.AVENUES, key=lambda r: r[0])
    crs = sorted(CP.CROSS_STREETS, key=lambda r: r[2])
    queues = {"Ave": [], "Cross": [], "Junc": []}
    band = 1000.0                # grid carriageway half width: kerb faces at centre +-1000 (city_grid.py)

    jobs = []
    for (ax0, ax1, _ay0, _ay1) in avs:
        cx = (ax0 + ax1) / 2
        for j in range(len(crs) - 1):
            g0, g1 = crs[j][3], crs[j + 1][2]
            for (y0, y1) in splits(g0, g1):
                jobs.append(("Ave", cx - band + FACE_IN, cx + band - FACE_IN, y0, y1))
    for (x0, x1, cy0, cy1) in crs:
        cy = (cy0 + cy1) / 2
        segs = [(avs[i][1], avs[i + 1][0]) for i in range(len(avs) - 1)] + [(avs[-1][1], x1)]
        if x0 < avs[0][0]:
            segs.insert(0, (x0, avs[0][0]))
        for (s0, s1) in segs:
            for (xa, xb) in splits(s0, s1):
                jobs.append(("Cross", xa, xb, cy - band + FACE_IN, cy + band - FACE_IN))
    for (ax0, ax1, _ay0, _ay1) in avs:
        cx = (ax0 + ax1) / 2
        for (_x0, _x1, cy0, cy1) in crs:
            cy = (cy0 + cy1) / 2
            for (xa, xb) in splits(cx - band + FACE_IN, cx + band - FACE_IN, JTILE):
                for (ya, yb) in splits(cy - band + FACE_IN, cy + band - FACE_IN, JTILE):
                    jobs.append(("Junc", xa, xb, ya, yb))

    n_ok = n_ground = n_blocked = 0
    skip_reasons = []
    for (key, x0, x1, y0, y1) in jobs:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        g = clear.ground(cx, cy)
        if g is None or g > ASPH_TOP + 4.0 or g < ASPH_TOP - 30.0:
            n_ground += 1
            if len(skip_reasons) < 8:
                skip_reasons.append("tile %s (%.0f, %.0f): ground %s, skipped"
                                    % (key, cx, cy, "none" if g is None else "%.1f" % g))
            continue
        q = (x0 + SHRINK, x1 - SHRINK, y0 + SHRINK, y1 - SHRINK, ASPH_TOP + 2.0, ASPH_TOP + 260.0)
        if q[0] >= q[1] or q[2] >= q[3]:
            n_blocked += 1
            continue
        if not clear.is_clear(q[0], q[1], q[2], q[3], q[4], q[5], margin=10.0,
                              what="%s veneer (%.0f, %.0f)" % (key, cx, cy)):
            n_blocked += 1
            continue
        clear.claim(x0, x1, y0, y1, V_BOT, V_TOP + 2.0)
        queues[key].append(xform((x0 + x1) / 2, (y0 + y1) / 2, (V_BOT + V_TOP) / 2,
                                 0.0, (x1 - x0) / 100, (y1 - y0) / 100, (V_TOP - V_BOT) / 100))
        n_ok += 1
    log("tiles: %d accepted, %d skipped (no road surface / buried: ground probe), %d skipped (blocked)"
        % (n_ok, n_ground, n_blocked))
    for s in skip_reasons:
        log("  skip: " + s)
    n_inst = 0
    for key, ts in queues.items():
        if not ts:
            log("actor %s%s: no tiles (everything skipped)" % (P, key.lower()))
            continue
        ism_actor(key.lower(), CUBE, mats[key], ts)
        n_inst += len(ts)
        log("actor %s%s: %d veneer tiles" % (P, key.lower(), len(ts)))
    log("built: %d actors, %d instances; veneer top %.1f (0.2 over asphalt, 0.3 under paint %.1f)"
        % (len(made), n_inst, V_TOP, PAINT_TOP))


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    removals()
    clear = CC.Clearance(own_prefix=P, log=log)
    mats = make_dark_asphalt()
    build(clear, mats)
    log("made %d actors" % len(made))


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
unreal.log("MCP221 " + " | ".join(L))
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
