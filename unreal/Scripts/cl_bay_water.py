"""236. cl_bay_water (prefix cl236x_, folder City/Cleanup/Water).

Job (unreal/Jobs/SWARM.md table row, word for word): "Cleanup: Bay water: smooth waves and reflections,
no repeating streaks". From unreal/Jobs/CLEANUP_NOTES.md: "### Bay: Water has dark streaks - Where: the
bay off the marina, about x 5000..20000, y 5000..30000. - What's wrong: The water surface shows dark
streaky patches in a repeating pattern. - Done looks like: The water has smooth waves and reflections
with no repeating streaks."

What it builds and where: the streaks come from the bay water material (M_Bay_Water in tower_city_bay.py:
three small tiling normal-map scales plus a drifting whitecap term sampled from one tiling texture, which
reads as repeating dark/light streak patches in open water). This job may not touch that script, its actors
or its asset, so it fixes the noted area additions-only: a set of smooth-water sheets laid 2 cm over the
old surface (z -3748, old water z -3750, so no flicker) covering x 7300..20000, y 7000..30000 - inside the
noted area, inside WATER_A, 8 m+ clear of the west-bank foam band and clear of the boardwalk. Each sheet
carries a new procedural water material (M_Cl236_Water, made here in /Game/City/Cleanup/Water): long slow
sine swells (90 m / 42 m / 17 m, no textures so nothing can tile or streak), a deep-teal base matched to
the old open-water tone with only a 300 m-scale gentle variation (less than half a period across the whole
patch, so no repeating pattern), low roughness for sky reflections. Marina pontoons, moored boats/yachts,
the far-shore slabs and anything else in the way are skipped per tile and logged, so the old water still
shows round them.

Run in the live editor (no save step here: whoever reviews the result saves it):
    py "Scripts/cl_bay_water.py"
Safe to re-run: destroys every cl236x_* actor first, then rebuilds. Writes cl_bay_water.txt next to this file.

Units are cm, z is up. Water surface z -3750 (tower_city_bay.WZ).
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

PREFIX = "cl236x_"
FOLDER = "City/Cleanup/Water"
ASSETS = "/Game/City/Cleanup/Water"
PLANE = "/Engine/BasicShapes/Plane"

WZ = -3750.0            # old bay water surface
SHEET_Z = WZ + 2.0      # our sheets: 2 cm over the old water (no flicker, negligible step)
X0, X1 = 7300.0, 20000.0    # inside WATER_A (x >= 6500), 8 m+ off the west bank and its foam band
Y0, Y1 = 7000.0, 30000.0    # the noted stretch; far-shore slab tiles are skipped by clearance
NX, NY = 7, 12
EDGE = 60.0             # clearance is checked on the tile shrunk by EDGE; the full tile is claimed
Z_LO, Z_HI = -3760.0, -3700.0   # check band: hulls, pontoons, slabs overlap it; thin water planes do not

LINES = []


def log(s):
    print(s)
    LINES.append(s)


# ------------------------------------------------------------------ material graph helpers
_pos = [0]


def node(m, cls, props=None, **ins):
    _pos[0] += 1
    e = mel.create_material_expression(m, cls, -1400 + (_pos[0] % 12) * 130, (_pos[0] // 12) * 130)
    for k, v in (props or {}).items():
        e.set_editor_property(k, v)
    for pin, v in ins.items():
        if isinstance(v, (int, float)):
            c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
            c.set_editor_property("r", float(v))
            mel.connect_material_expressions(c, "", e, "" if pin in ("Input", "VectorInput") else pin)
        elif isinstance(v, tuple):
            mel.connect_material_expressions(v[0], v[1], e, "" if pin in ("Input", "VectorInput") else pin)
        else:
            mel.connect_material_expressions(v, "", e, "" if pin in ("Input", "VectorInput") else pin)
    return e


def const3(m, r, g, b):
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -1500, _pos[0] * 20)
    e.set_editor_property("constant", unreal.LinearColor(r, g, b, 1.0))
    _pos[0] += 1
    return e


def custom(m, code, out_n, **ins):
    """A Custom (HLSL) node. out_n = number of output floats; ins = named inputs."""
    e = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -700, _pos[0] * 20)
    _pos[0] += 1
    e.set_editor_property("code", code)
    e.set_editor_property("output_type", {1: unreal.CustomMaterialOutputType.CMOT_FLOAT1,
                                          2: unreal.CustomMaterialOutputType.CMOT_FLOAT2,
                                          3: unreal.CustomMaterialOutputType.CMOT_FLOAT3,
                                          4: unreal.CustomMaterialOutputType.CMOT_FLOAT4}[out_n])
    lst = []
    for k in ins:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", k)
        lst.append(ci)
    e.set_editor_property("inputs", lst)
    for k, v in ins.items():
        if isinstance(v, (int, float)):
            c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
            c.set_editor_property("r", float(v))
            v = c
        if isinstance(v, tuple):
            mel.connect_material_expressions(v[0], v[1], e, k)
        else:
            mel.connect_material_expressions(v, "", e, k)
    return e


def new_material(name, path=ASSETS):
    m = unreal.load_asset("%s/%s" % (path, name)) or tools.create_asset(
        name, path, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def make_water_material():
    """Smooth open water: procedural long swells, deep-teal base, glossy. No textures, so no tiling streaks."""
    m = new_material("M_Cl236_Water")
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    xy = node(m, unreal.MaterialExpressionComponentMask, {"r": True, "g": True, "b": False, "a": False},
              Input=wp)
    time = node(m, unreal.MaterialExpressionTime)
    wave = custom(m, """
float t = T;
float2 p = P;
float p1 = dot(p, float2(0.8660, 0.5000)) * 0.0006981 + t * 0.45;
float p2 = dot(p, float2(-0.3420, 0.9397)) * 0.0014960 + t * 0.70;
float p3 = dot(p, float2(0.6428, -0.7660)) * 0.0036650 + t * 1.05;
float2 g = float2(0.8660, 0.5000) * (14.0 * 0.0006981 * cos(p1))
         + float2(-0.3420, 0.9397) * (7.0 * 0.0014960 * cos(p2))
         + float2(0.6428, -0.7660) * (3.2 * 0.0036650 * cos(p3));
return float3(g.x, g.y, 1.0);
""", 3, P=xy, T=time)
    mel.connect_material_property(node(m, unreal.MaterialExpressionNormalize, VectorInput=wave), "",
                                  MP.MP_NORMAL)
    base = custom(m, """
float2 p = P;
float mottle = sin(p.x * 0.0002094 + 1.7) * sin(p.y * 0.0001676 - 0.6);
float k = mottle * 0.5 + 0.5;
float3 deep = float3(0.004, 0.028, 0.045);
float3 lift = float3(0.008, 0.044, 0.062);
return lerp(deep, lift, k * 0.55);
""", 3, P=xy)
    mel.connect_material_property(base, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(node(m, unreal.MaterialExpressionConstant, {"r": 0.05}), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(node(m, unreal.MaterialExpressionConstant, {"r": 0.8}), "", MP.MP_SPECULAR)
    mel.connect_material_property(const3(m, 0.0, 0.004, 0.006), "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


# ------------------------------------------------------------------ sheets
def place_sheet(ix, iy, x0, x1, y0, y1, mat):
    mesh = unreal.load_asset(PLANE)
    a = eas.spawn_actor_from_object(mesh, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, SHEET_Z),
                                    unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100.0, (y1 - y0) / 100.0, 1.0))
    a.static_mesh_component.set_material(0, mat)
    a.static_mesh_component.set_editor_property("cast_shadow", False)
    a.set_actor_label("%ssheet_%02d_%02d" % (PREFIX, ix, iy))
    a.set_folder_path(FOLDER)
    return a


def main():
    log("cl_bay_water: start (prefix %s, folder %s)" % (PREFIX, FOLDER))
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    removed = 0
    for label, a in list(acts.items()):
        if label.startswith(PREFIX):
            try:
                eas.destroy_actor(a)
                removed += 1
            except Exception as ex:  # noqa: BLE001
                log("destroy failed for %s: %s" % (label, ex))
    log("cl_bay_water: removed %d actors with prefix %s" % (removed, PREFIX))

    mat = make_water_material()
    log("cl_bay_water: rebuilt material %s/M_Cl236_Water" % ASSETS)

    clear = city_clear.Clearance(own_prefix=PREFIX, log=log, allow_water=True)

    dx, dy = (X1 - X0) / NX, (Y1 - Y0) / NY
    placed, skipped = 0, 0
    for ix in range(NX):
        for iy in range(NY):
            x0, x1 = X0 + ix * dx, X0 + (ix + 1) * dx
            y0, y1 = Y0 + iy * dy, Y0 + (iy + 1) * dy
            what = "sheet %d,%d (x %.0f..%.0f, y %.0f..%.0f)" % (ix, iy, x0, x1, y0, y1)
            if not clear.is_clear(x0 + EDGE, x1 - EDGE, y0 + EDGE, y1 - EDGE, Z_LO, Z_HI, what=what):
                skipped += 1
                continue
            place_sheet(ix, iy, x0, x1, y0, y1, mat)
            clear.claim(x0, x1, y0, y1, Z_LO, Z_HI)
            placed += 1
    log("cl_bay_water: placed %d smooth-water sheets at z %.1f over x %.0f..%.0f, y %.0f..%.0f; "
        "skipped %d blocked tiles (boats, pontoons, slabs left as they were)" % (
            placed, SHEET_Z, X0, X1, Y0, Y1, skipped))


try:
    main()
except Exception:  # noqa: BLE001
    log("cl_bay_water FAILED:\n" + traceback.format_exc())
finally:
    with open(os.path.splitext(__file__)[0] + ".txt", "w") as f:
        f.write("\n".join(LINES) + "\n")
