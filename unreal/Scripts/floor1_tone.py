"""Recolour Floor1's stone floor and wall paint in place, without rerunning floor1_finish.py (AWK-12).

floor1_finish.py builds these materials; rerunning all of it also re-glazes walls and has left duplicate
window pieces before. This only changes the base colour of the two materials and saves them:
    py "Scripts/floor1_tone.py"
Keep the colours here in step with floor1_finish.py.
"""
import unreal

COLOURS = {
    "/Game/Materials/M_Floor_Stone": (0.07, 0.065, 0.06),
    "/Game/Materials/M_Wall_Paint": (0.11, 0.10, 0.095),
}

mel = unreal.MaterialEditingLibrary
for path, rgb in COLOURS.items():
    mat = unreal.load_asset(path)
    if mat is None:
        unreal.log_error(f"floor1_tone: {path} not found; run floor1_finish.py first")
        continue
    node = mel.get_material_property_input_node(mat, unreal.MaterialProperty.MP_BASE_COLOR)
    nodes = [node] if isinstance(node, unreal.MaterialExpressionConstant3Vector) else []
    if not nodes:
        unreal.log_error(f"floor1_tone: {path} base colour is not a plain colour node ({node}); rerun floor1_finish.py")
    for n in nodes:
        n.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
    mel.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat, False)
    unreal.log(f"floor1_tone: {path} -> {rgb} ({len(nodes)} colour nodes)")
