"""Floor 10 (level Floor1): polished grey marble tile floor in the CEO office (2026-12-09).

Ryan: "Can we make the floor like this? I don't like the brownish floor it has now." His reference, as described
to me: large-format polished grey marble tiles, a warm mid-grey with soft white and darker veining, high gloss
with clear reflections, thin tight grout lines.

- M_CEO_MarbleFloor: the procedural marble from floor1_ceo_office.py (world-position noise, domain-warped and
  sheared veins), in a warm mid-grey with soft white drifts, white veins, darker grey veins and hairlines.
  - The floor is laid in 120 cm square tiles, centred on the room. Each tile reads its stone from a different
    patch, so the veins break at the joints like real cut tiles, and each tile's tone shifts slightly.
  - Thin grout lines, 3 mm, mid-dark grey.
  - Roughness 0.05 on the stone for the high-gloss reflections; the grout is matte.
- office_ryan (the CEO office floor slab, x 600..1500, y 465..1350) gets the new material in place of the shared
  M_Floor_Wood. The other offices keep theirs.
Run:  py "Scripts/floor1_ceo_floor.py". Saves the material and the floor slab only. Safe to run again.
"""
import os

import unreal

_here = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts")
_src = open(os.path.join(_here, "floor1_ceo_office.py"), encoding="utf-8-sig").read()
_helpers = _src[:_src.index("def walnut_dark():")]
# the same marble, but read through the tiles: each tile looks at its own patch of stone
_helpers = _helpers.replace("    wp = node(m, unreal.MaterialExpressionWorldPosition, -3000, 0)\n",
                            "    wp = tile_pos(m)\n")
assert "wp = tile_pos(m)" in _helpers
exec(compile(_helpers, "floor1_ceo_office.py", "exec"))

T = 120.0                       # tile size, cm
ORIGIN = (1050.0 - T / 2, 907.5 - T / 2)   # a tile centred on the room centre (1050, 907.5)
GROUT = 0.15                    # half width, cm: 3 mm lines
FLOOR = "office_ryan"
HASH = ("float2 t = floor((WP.xy - float2({ox}, {oy})) / {T});"
        "float h1 = frac(sin(dot(t, float2(12.9898, 78.233))) * 43758.5453);"
        "float h2 = frac(sin(dot(t, float2(39.346, 11.135))) * 24634.6345);")


def custom(m, code, out, x, y):
    cu = node(m, unreal.MaterialExpressionCustom, x, y)
    cu.set_editor_property("output_type", out)
    cu.set_editor_property("code", code)
    ci = unreal.CustomInput()
    ci.set_editor_property("input_name", "WP")
    cu.set_editor_property("inputs", [ci])
    mel.connect_material_expressions(node(m, unreal.MaterialExpressionWorldPosition, x - 250, y), "", cu, "WP")
    return cu


def tile_pos(m):
    """World position, moved by a different random offset in each tile."""
    h = HASH.format(ox=ORIGIN[0], oy=ORIGIN[1], T=T)
    return custom(m, h + "return WP + float3(h1 * 4000.0, h2 * 4000.0, 0.0);",
                  unreal.CustomMaterialOutputType.CMOT_FLOAT3, -3200, 0)


def marble_floor():
    m = marble("M_CEO_MarbleFloor", (0.15, 0.156, 0.168), (0.21, 0.217, 0.23),   # reads warm mid-grey under the 2900K lights
               [(0.003, 10.0, 2.0, 0.40, (0.50, 0.50, 0.50), 0.0),        # soft white drifts
                (0.004, 70.0, 4.0, 0.55, (0.62, 0.62, 0.62), 0.0),        # white veins
                (0.006, 80.0, 3.0, 0.40, (0.07, 0.07, 0.072), 0.0),       # darker grey veins
                (0.02, 110.0, 3.0, 0.25, (0.38, 0.38, 0.38), 0.0)], 0.05)  # hairlines
    stone = mel.get_material_property_input_node(m, MP.MP_BASE_COLOR)
    h = HASH.format(ox=ORIGIN[0], oy=ORIGIN[1], T=T)
    tint = custom(m, h + "return 0.93 + 0.12 * h1;", unreal.CustomMaterialOutputType.CMOT_FLOAT1, -700, 1300)
    grout = custom(m, ("float2 f = frac((WP.xy - float2({ox}, {oy})) / {T}) * {T};"
                       "float d = min(min(f.x, {T} - f.x), min(f.y, {T} - f.y));"
                       "return saturate(1.0 - (d - {g}) / {g});").format(ox=ORIGIN[0], oy=ORIGIN[1], T=T, g=GROUT),
                   unreal.CustomMaterialOutputType.CMOT_FLOAT1, -700, 1500)
    toned = op(m, unreal.MaterialExpressionMultiply, stone, tint, -200, 1300)
    col = lerp(m, toned, vec(m, (0.08, 0.08, 0.08), -200, 1450), grout, 0, 1300)
    rgh = lerp(m, const(m, 0.05, -200, 1600), const(m, 0.6, -200, 1680), grout, 0, 1600)
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(rgh, "", MP.MP_ROUGHNESS)
    return finish(m)


def run():
    m = marble_floor()
    L.append("material ok")
    got = [a for a in ea.get_all_level_actors() if a.get_actor_label() == FLOOR]
    if len(got) != 1:
        raise RuntimeError(f"ceo floor: expected one {FLOOR}, found {len(got)}")
    a = got[0]
    a.modify()
    a.static_mesh_component.set_material(0, m)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package()], False)
    L.append(f"{FLOOR} -> {m.get_name()}, saved ok={ok} ({a.get_package().get_name()})")


try:
    run()
except Exception:
    import traceback
    L.append(traceback.format_exc())
unreal.log("MCPCEOFLOOR " + " | ".join(L))
open(unreal.Paths.project_saved_dir() + "ceo_floor.txt", "w").write(" | ".join(L) + "\nDONE\n")
