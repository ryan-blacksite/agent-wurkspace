"""Make /Game/Interact/M_PlaceGhost, the faint outline a held item shows where it will land (AWK-29).

Run inside the Unreal editor on the PC:
    py "Scripts/interact_ghost_material.py"

Unlit and translucent: mostly clear in the middle, a soft pale-blue glow at the edges (a Fresnel
rim), so it reads as an outline of the item rather than a second copy. Safe to run again.
"""
import unreal

PATH = "/Game/Interact"
NAME = "M_PlaceGhost"

assets = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.MaterialEditingLibrary
full = f"{PATH}/{NAME}"

if unreal.EditorAssetLibrary.does_asset_exist(full):
    mat = unreal.EditorAssetLibrary.load_asset(full)
    lib.delete_all_material_expressions(mat)
else:
    mat = assets.create_asset(NAME, PATH, unreal.Material, unreal.MaterialFactoryNew())

mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
mat.set_editor_property("two_sided", False)

fresnel = lib.create_material_expression(mat, unreal.MaterialExpressionFresnel, -700, 0)
fresnel.set_editor_property("exponent", 2.5)
fresnel.set_editor_property("base_reflect_fraction", 0.0)

# Opacity: 0.10 across the face, up to about 0.65 at the rim.
rim_op = lib.create_material_expression(mat, unreal.MaterialExpressionMultiply, -450, 120)
rim_op.set_editor_property("const_b", 0.55)
lib.connect_material_expressions(fresnel, "", rim_op, "A")
op = lib.create_material_expression(mat, unreal.MaterialExpressionAdd, -250, 120)
op.set_editor_property("const_b", 0.10)
lib.connect_material_expressions(rim_op, "", op, "A")
lib.connect_material_property(op, "", unreal.MaterialProperty.MP_OPACITY)

# Colour: pale blue-white, brighter at the rim.
tint = lib.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -700, -200)
tint.set_editor_property("constant", unreal.LinearColor(0.75, 0.9, 1.0, 1.0))
glow = lib.create_material_expression(mat, unreal.MaterialExpressionAdd, -450, -80)
glow.set_editor_property("const_b", 0.35)
lib.connect_material_expressions(fresnel, "", glow, "A")
col = lib.create_material_expression(mat, unreal.MaterialExpressionMultiply, -250, -150)
lib.connect_material_expressions(tint, "", col, "A")
lib.connect_material_expressions(glow, "", col, "B")
lib.connect_material_property(col, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)

lib.recompile_material(mat)
unreal.EditorAssetLibrary.save_asset(full, only_if_is_dirty=False)
unreal.log(f"MCPGHOST made {full}")
