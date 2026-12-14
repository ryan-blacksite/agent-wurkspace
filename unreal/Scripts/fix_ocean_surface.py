"""1159. fix_ocean_surface (prefix focsx_, folder City/Fix/Ocean/Surface).

SWARM.md row, word for word: "Ocean (high). Where: the open ocean west and south of the city
(everything outside the bay: x below -101000, and y below -104000). Wrong: the sea is a flat
matte blue sheet with no waves, reflections or shore foam, next to a bay that has real water. Do:
lay your own water sheets 2 cm above the flat blue using the same water material the bay uses
(read it from `bay_water_A`; do not edit that material), and add a soft white foam strip along
the south and west shore lines. Done: from (-75000, -99500, 1500) looking +x the ocean shows
waves and reflections like the bay, with no flicker."

What it builds and where: add-only, over the open ocean only (x below -101000, or y below
-104000; never inside the bay's water rectangles, never near the tower/office):
1. Water sheets: Plane tiles (20 m) laid 2 cm over the traced flat-blue surface, carrying the
   exact material instance read at run time off the `bay_water_A` actor (never edited; falls
   back to /Game/Bay/M_Bay_Water only if that actor is missing). Same waves and reflections as
   the bay, no flicker (2 cm above the old surface, sheets butt edge to edge, never overlap).
2. Shore foam: a soft white translucent strip (own M_Focsx_Foam in this job's folder) along the
   real waterline, found at run time from a ground-trace grid: water cells next to land cells.
   Foam sits 4 cm over the water (2 cm over the sheets), strips butt edge to edge.
Every tile/strip is checked with city_clear (skipped and logged when blocked) and stood on
clear.ground(); tiles whose ground is land or void are skipped, so islands and hills stay dry.

Run in the live editor:
    py "Scripts/fix_ocean_surface.py"
Safe to re-run: destroys every focsx_* actor first, then rebuilds. Writes fix_ocean_surface.txt
next to this file. No save step here: whoever reviews the result saves it.

Units are cm, z is up.
"""

import os
import sys
import traceback

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import unreal

import city_clear

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

PREFIX = "focsx_"
FOLDER = "City/Fix/Ocean/Surface"
ASSETS = "/Game/City/Fix/Ocean/Surface"
PLANE = "/Engine/BasicShapes/Plane"

BAY_WATER_ACTOR = "bay_water_A"          # read-only: we copy its material, never edit it
BAY_WATER_FALLBACK = "/Game/Bay/M_Bay_Water"

# Ocean = x below -101000, or y below -104000. Two non-overlapping patches (cm):
WEST = (-190000.0, -101000.0, -104000.0, 60000.0)    # x0, x1, y0, y1: the west sea
SOUTH = (-190000.0, 80000.0, -190000.0, -104000.0)   # x0, x1, y0, y1: the south sea
TILE = 20000.0                                       # water sheet size (20 m)
EDGE = 100.0                 # clearance is checked on the tile shrunk by EDGE; the full tile is claimed
Z_LO, Z_HI = -6000.0, -2000.0  # check band: hulls/masts overlap it; thin water planes do not

STEP = 5000.0                # shore-scan grid (5 m)
FOAM_W = 1500.0              # foam strip width across the waterline (15 m)
WATER_TOL = 80.0             # ground this close to WZ is water; higher is land
FOAM_TOL = 150.0             # foam centre must be this close to WZ or the strip is skipped

LINES = []


def log(s):
    print(s)
    LINES.append(s)


# ------------------------------------------------------------------ materials
def new_material(name):
    m = unreal.load_asset("%s/%s" % (ASSETS, name)) or tools.create_asset(
        name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def read_bay_water_material():
    """The material instance on the bay_water_A actor (read-only)."""
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    a = acts.get(BAY_WATER_ACTOR)
    if a is not None:
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            try:
                m = c.get_material(0)
            except Exception:  # noqa: BLE001
                m = None
            if m is not None:
                log("water material: read off actor %s (%s)" % (BAY_WATER_ACTOR, m.get_name()))
                return m
        log("water material: actor %s has no static-mesh material; using fallback" % BAY_WATER_ACTOR)
    else:
        log("water material: actor %s not found; using fallback" % BAY_WATER_ACTOR)
    m = unreal.load_asset(BAY_WATER_FALLBACK)
    if m is None:
        raise RuntimeError("bay water material missing: no %s actor and no %s"
                           % (BAY_WATER_ACTOR, BAY_WATER_FALLBACK))
    log("water material: fallback %s" % BAY_WATER_FALLBACK)
    return m


def make_foam_material():
    """Soft white shore foam: two-sided translucent, flat opacity, no textures."""
    m = new_material("M_Focsx_Foam")
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(0.93, 0.96, 0.97, 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    o = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 150)
    o.set_editor_property("r", 0.5)
    mel.connect_material_property(o, "", MP.MP_OPACITY)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 300)
    r.set_editor_property("r", 0.4)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    log("foam material: rebuilt %s/M_Focsx_Foam" % ASSETS)
    return m


# ------------------------------------------------------------------ actors
def place_sheet(ix, iy, x0, x1, y0, y1, z, mat):
    a = eas.spawn_actor_from_object(unreal.load_asset(PLANE),
                                    unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, z),
                                    unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100.0, (y1 - y0) / 100.0, 1.0))
    a.static_mesh_component.set_material(0, mat)
    a.static_mesh_component.set_editor_property("cast_shadow", False)
    a.set_actor_label("%ssheet_%02d_%02d" % (PREFIX, ix, iy))
    a.set_folder_path(FOLDER)
    return a


def place_foam(n, cx, cy, z, along_y, mat):
    a = eas.spawn_actor_from_object(unreal.load_asset(PLANE),
                                    unreal.Vector(cx, cy, z),
                                    unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    if along_y:
        sx, sy = FOAM_W / 100.0, STEP / 100.0
    else:
        sx, sy = STEP / 100.0, FOAM_W / 100.0
    a.set_actor_scale3d(unreal.Vector(sx, sy, 1.0))
    a.static_mesh_component.set_material(0, mat)
    a.static_mesh_component.set_editor_property("cast_shadow", False)
    a.set_actor_label("%sfoam_%04d" % (PREFIX, n))
    a.set_folder_path(FOLDER)
    return a


# ------------------------------------------------------------------ run
def median(vals):
    s = sorted(vals)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


def find_water_z(clear):
    """Trace the open ocean at a few far-offshore points; the median hit is the flat blue."""
    probes = [(-150000.0, -140000.0), (-150000.0, -40000.0), (-150000.0, 30000.0),
              (-120000.0, -150000.0), (-40000.0, -150000.0), (40000.0, -140000.0)]
    hits = []
    for (x, y) in probes:
        g = clear.ground(x, y)
        log("probe ground(%d, %d) = %s" % (x, y, "void" if g is None else "%.1f" % g))
        if g is not None:
            hits.append(g)
    if not hits:
        log("no probe hit; falling back to bay water level -3750.0")
        return -3750.0
    wz = median(hits)
    log("ocean surface WZ = %.1f from %d probes" % (wz, len(hits)))
    return wz


def tiles(rect):
    x0, x1, y0, y1 = rect
    out, ix = [], 0
    x = x0
    while x < x1:
        xn = min(x + TILE, x1)
        out.append((ix, x, xn))
        x, ix = xn, ix + 1
    return out


def main():
    log("fix_ocean_surface: start (prefix %s, folder %s)" % (PREFIX, FOLDER))
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    removed = 0
    for label, a in list(acts.items()):
        if label.startswith(PREFIX):
            try:
                eas.destroy_actor(a)
                removed += 1
            except Exception as ex:  # noqa: BLE001
                log("destroy failed for %s: %s" % (label, ex))
    log("fix_ocean_surface: removed %d actors with prefix %s" % (removed, PREFIX))

    water_mat = read_bay_water_material()
    foam_mat = make_foam_material()

    clear = city_clear.Clearance(own_prefix=PREFIX, log=log)

    wz = find_water_z(clear)
    sheet_z = wz + 2.0      # our sheets: 2 cm over the flat blue (no flicker)
    foam_z = wz + 4.0       # foam: 2 cm over the sheets (no flicker)

    # ---- water sheets over both ocean patches
    placed, skipped, dry = 0, 0, 0
    for rect in (WEST, SOUTH):
        x0, x1, y0, y1 = rect
        for ix, xa, xb in tiles(rect):
            for iy in range(int((y1 - y0) / TILE) + 1):
                ya, yb = y0 + iy * TILE, min(y0 + (iy + 1) * TILE, y1)
                if ya >= yb:
                    break
                what = "sheet x %.0f..%.0f, y %.0f..%.0f" % (xa, xb, ya, yb)
                g = clear.ground((xa + xb) / 2, (ya + yb) / 2)
                if g is None or abs(g - wz) > WATER_TOL:
                    dry += 1
                    log("skip %s: %s (leaving land/void alone)" %
                        (what, "void" if g is None else "ground %.1f" % g))
                    continue
                if not clear.is_clear(xa + EDGE, xb - EDGE, ya + EDGE, yb - EDGE,
                                      sheet_z - 100.0, sheet_z + 500.0, what=what):
                    skipped += 1
                    continue
                place_sheet(ix, iy, xa, xb, ya, yb, sheet_z, water_mat)
                clear.claim(xa, xb, ya, yb, sheet_z - 100.0, sheet_z + 500.0)
                placed += 1
    log("fix_ocean_surface: placed %d water sheets at z %.1f; %d blocked, %d land/void" %
        (placed, sheet_z, skipped, dry))

    # ---- shore foam: water cells next to land cells on the trace grid
    xs, ys = [], []
    for rect in (WEST, SOUTH):
        x0, x1, y0, y1 = rect
        xs += [x0 + STEP / 2 + i * STEP for i in range(int((x1 - x0) / STEP))]
        ys += [y0 + STEP / 2 + i * STEP for i in range(int((y1 - y0) / STEP))]
    xs, ys = sorted(set(xs)), sorted(set(ys))
    grid = {}
    for x in xs:
        for y in ys:
            if not ((x < -101000.0) or (y < -104000.0)):
                continue
            g = clear.ground(x, y)
            if g is None:
                continue
            grid[(round(x), round(y))] = g
    log("foam scan: %d trace hits over the ocean patches" % len(grid))

    def kind(g):
        if abs(g - wz) <= WATER_TOL:
            return "water"
        if g > wz + WATER_TOL:
            return "land"
        return "void"

    foam_n, foam_skip = 0, 0
    for (ix, iy), g in sorted(grid.items()):
        if kind(g) != "water":
            continue
        # first land neighbour sets the strip side (water side keeps the foam)
        side = None
        for dx, dy, along_y in ((STEP, 0.0, True), (-STEP, 0.0, True),
                                (0.0, STEP, False), (0.0, -STEP, False)):
            ng = grid.get((round(ix + dx), round(iy + dy)))
            if ng is not None and kind(ng) == "land":
                side = (dx / 2.0, dy / 2.0, along_y)
                break
        if side is None:
            continue
        cx, cy = ix + side[0], iy + side[1]
        g0 = clear.ground(cx, cy)
        if g0 is None or abs(g0 - wz) > FOAM_TOL:
            foam_skip += 1
            continue
        what = "foam %d at (%.0f, %.0f)" % (foam_n, cx, cy)
        if not clear.is_clear(cx - FOAM_W, cx + FOAM_W, cy - FOAM_W, cy + FOAM_W,
                              foam_z - 50.0, foam_z + 300.0, what=what):
            foam_skip += 1
            continue
        place_foam(foam_n, cx, cy, foam_z, side[2], foam_mat)
        foam_n += 1
    log("fix_ocean_surface: placed %d foam strips at z %.1f; %d skipped" % (foam_n, foam_z, foam_skip))


try:
    main()
except Exception:  # noqa: BLE001
    log("fix_ocean_surface FAILED:\n" + traceback.format_exc())
finally:
    with open(os.path.splitext(__file__)[0] + ".txt", "w") as f:
        f.write("\n".join(LINES) + "\n")
