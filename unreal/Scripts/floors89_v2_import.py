"""Import the floors 8/9 v2 architecture pieces into /Game/Floors89/V2 and set their materials.

The FBX files come from blender/bridget/f89v2_arch_build.py; set F89V2_FBX to the folder it exported to.
Material slots are matched by the slot-name prefix the Blender script gives them.
"""
import os
import unreal

FBX = os.environ.get("F89V2_FBX", "")
DEST = "/Game/Floors89/V2"
MS = "/Game/Fab/Megascans/Surfaces"
M = {
    "oak": f"{MS}/Clean_Wood_Planks_te4ldacl/Medium/te4ldacl_tier_2/Materials/MI_te4ldacl",
    "concrete": f"{MS}/Concrete_Slab_segnfcga/Medium/segnfcga_tier_2/Materials/MI_segnfcga",
    "stone_white": f"{DEST}/M_F89V2_StoneWhite",
    "stone": f"{MS}/Black_Galaxy_Granite_thflcb3v/Medium/thflcb3v_tier_2/Materials/MI_thflcb3v",
    "fabric": f"{MS}/Furniture_Fabric_sjfvbjpc/Medium/sjfvbjpc_tier_2/Materials/MI_sjfvbjpc",
    "rug": f"{MS}/Fabric_Generic_Jute_Plain_Weave_xjviejd/Medium/xjviejd_tier_2/Materials/MI_xjviejd",
    "moss": f"{MS}/Forest_Moss_tjjoabyr/Medium/tjjoabyr_tier_2/Materials/MI_tjjoabyr",
    "glass": "/Game/Materials/M_Glass",
    "frame": f"{DEST}/M_F89V2_BlackMetal",
    "metal": f"{DEST}/M_F89V2_BlackMetal",
    "wire": f"{DEST}/M_F89V2_BlackMetal",
    "felt": "/Game/Floors89/M_F8X_Charcoal",
    "paper": f"{DEST}/M_F89V2_Paper",
    "led": f"{DEST}/M_F89V2_LED",
    "soil": f"{DEST}/M_F89V2_Soil",
    "panel": f"{DEST}/M_F89V2_PanelWhite",
}
PIECES = ["f9_pod", "f8_arch_bay", "f8_moss_wall", "f8_recp_counter", "f8_tree_bench", "ceil_slats", "ceil_slat_led",
          "ceil_beams_lobby", "planter_wood", "planter_conc", "planter_conc_sq", "column_conc", "coffee_counter",
          "rug_round", "globe_pendant", "ring_light", "stool_hourglass", "stool_drum"]


def import_piece(name):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    t = unreal.AssetImportTask()
    t.filename = os.path.join(FBX, f"{name}.fbx")
    t.destination_path, t.destination_name = DEST, f"SM_F89V2_{name}"
    t.automated, t.replace_existing, t.save = True, True, True
    ui = unreal.FbxImportUI()
    ui.import_mesh, ui.import_materials, ui.import_textures, ui.import_animations = True, False, False, False
    ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    ui.static_mesh_import_data.combine_meshes = True
    ui.static_mesh_import_data.auto_generate_collision = True
    t.options = ui
    tools.import_asset_tasks([t])
    mesh = unreal.load_asset(f"{DEST}/SM_F89V2_{name}")
    if mesh is None:
        raise RuntimeError(f"f89v2: {name}.fbx did not import")
    keys = sorted(M, key=len, reverse=True)   # stone_white before stone
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        slot = str(sm.get_editor_property("material_slot_name"))
        for k in keys:
            if slot.startswith(k):
                mesh.set_material(i, unreal.load_asset(M[k]))
                break
        else:
            unreal.log_warning(f"f89v2: {name} slot {slot} has no material")
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    return mesh


def main():
    if not FBX:
        raise RuntimeError("set F89V2_FBX to the f89v2_arch_build.py export folder")
    for p in PIECES:
        m = import_piece(p)
        b = m.get_bounding_box()
        unreal.log(f"F89V2 import {p}: {b.max - b.min}")


main()
