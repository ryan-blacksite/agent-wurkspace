"""Floor 1: smooth floor-lamp and desk-lamp meshes on every placed copy (2026-12-08).

Eli relayed Ryan: round props must not show flat faces; "Check the other round props too (bowls, bottles, glasses,
lamp shades, planters) and fix any that look faceted." Katrina's lamp shades had a jagged rim and visible facets up
close. blender/bridget/lamps_build.py rebuilds both lamps with the same footprint and pivot (192 segments, smooth
normals); this imports them and swaps the mesh on every actor that uses Katrina's kt_furn_lamp_floor / kt_furn_lamp_desk.
Katrina's assets are left untouched, so swapping back is just running the loop the other way.

Set LAMP_FBX to lamps_build's output folder, then:   py "Scripts/floor1_lamps.py"     Safe to run again.
"""
import os

import unreal

FBX = os.environ.get("LAMP_FBX", "")
DEST = "/Game/FurnitureHQ/bsl_lamps"
OLD = {"lamp_floor": "/Game/FurnitureHQ/kt_furn_lamp_floor/kt_furn_lamp_floor/StaticMeshes/kt_furn_lamp_floor",
       "lamp_desk": "/Game/FurnitureHQ/kt_furn_lamp_desk/kt_furn_lamp_desk/StaticMeshes/kt_furn_lamp_desk"}
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
L = []


def linen():
    """Off-white lampshade linen: matte, two-sided, a faint warm glow as if the bulb were on."""
    folder, name = "/Game/Materials/CEO", "M_Lamp_Linen"
    m = unreal.load_asset(f"{folder}/{name}") or tools.create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(0.80, 0.78, 0.74, 1))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", 0.92)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 300)
    e.set_editor_property("constant", unreal.LinearColor(0.30, 0.24, 0.16, 1))
    mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    m.set_editor_property("two_sided", True)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return m


def import_lamp(name, slots):
    t = unreal.AssetImportTask()
    t.filename = os.path.join(FBX, f"{name}.fbx")
    t.destination_path, t.destination_name = DEST, f"SM_{name}"
    t.automated, t.replace_existing, t.save = True, True, True
    ui = unreal.FbxImportUI()
    ui.import_mesh, ui.import_materials, ui.import_textures, ui.import_animations = True, False, False, False
    ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    ui.static_mesh_import_data.combine_meshes = True
    ui.static_mesh_import_data.auto_generate_collision = True
    ui.static_mesh_import_data.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    t.options = ui
    tools.import_asset_tasks([t])
    mesh = unreal.load_asset(f"{DEST}/SM_{name}")
    if mesh is None:
        raise RuntimeError(f"{name}.fbx did not import")
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        slot = str(sm.get_editor_property("material_slot_name"))
        for key, m in slots.items():
            if slot.startswith(key):
                mesh.set_material(i, m)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    return mesh


def run():
    if not FBX or not os.path.isdir(FBX):
        raise RuntimeError("set LAMP_FBX to the folder with lamps_build's .fbx files")
    black = unreal.load_asset("/Game/Materials/Eli/M_Eli_MatteBlack")
    led = unreal.load_asset("/Game/Materials/CEO/M_CEO_LED")
    lin = linen()
    slots = {"metal": black, "linen": lin, "inner": lin, "bulb": led}
    new = {k: import_lamp(k, slots) for k in OLD}
    old = {k: unreal.load_asset(p) for k, p in OLD.items()}
    n = {k: 0 for k in OLD}
    pkgs = []
    for a in ea.get_all_level_actors():
        if not isinstance(a, unreal.StaticMeshActor):
            continue
        c = a.static_mesh_component
        for k in OLD:
            if c.static_mesh in (old[k], new[k]):
                a.modify()
                c.set_static_mesh(new[k])
                c.set_editor_property("override_materials", [])     # drop Katrina's MI so the new slots show
                n[k] += 1
                pkgs.append(a.get_outermost())
    L.append(f"swapped {n}")
    # save only the lamp actors, not whatever else happens to be dirty in the editor
    ok = unreal.EditorLoadingAndSavingUtils.save_packages(pkgs, True)
    L.append(f"saved {len(pkgs)} actor packages: {ok}")


try:
    run()
except Exception:
    import traceback
    L.append(traceback.format_exc())
unreal.log("MCPLAMPS " + " | ".join(L))
