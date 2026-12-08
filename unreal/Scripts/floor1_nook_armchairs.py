"""Floor 1, run once (2026-12-07): two single leather armchairs in the nook by Taylor's office, where the couch
stood, facing the couch on the window. The armchair mesh is built in Blender from the lounge sofa
(blender/bridget/armchair_build.py) and uses the sofa's black leather material."""
import unreal

import os
FBX = os.environ.get("ARMCHAIR_FBX", "")   # armchair.fbx from blender/bridget/armchair_build.py
DEST = "/Game/FurnitureHQ/kt_furn_armchair_lounge/StaticMeshes"
NAME = "kt_furn_armchair_lounge"
LEATHER = "/Game/Materials/Modern/MI_kt_furn_sofa_lounge_Modern"
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
L = []

by = {a.get_actor_label(): a for a in ea.get_all_level_actors()}
if "furn_303_kt.furn.armchair.lounge" in by:
    raise RuntimeError("nook_armchairs: already placed, nothing changed")

t = unreal.AssetImportTask()
t.filename, t.destination_path, t.destination_name = FBX, DEST, NAME
t.automated, t.replace_existing, t.save = True, True, True
ui = unreal.FbxImportUI()
ui.import_mesh, ui.import_materials, ui.import_textures, ui.import_animations = True, False, False, False
ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
ui.static_mesh_import_data.combine_meshes = True
ui.static_mesh_import_data.auto_generate_collision = True
t.options = ui
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
mesh = unreal.load_asset(f"{DEST}/{NAME}")
if not mesh:
    raise RuntimeError("nook_armchairs: import failed")
mesh.set_material(0, unreal.load_asset(LEATHER))
unreal.EditorAssetLibrary.save_loaded_asset(mesh)
b = mesh.get_bounding_box()
L.append(f"mesh bbox x {b.min.x:.0f}..{b.max.x:.0f} y {b.min.y:.0f}..{b.max.y:.0f} z {b.min.z:.0f}..{b.max.z:.0f}")

# where the couch stood (x 1239, centred on y -280), facing the couch on the window (local front +Y -> world +X)
sofa = by["furn_290_kt.furn.sofa.lounge"]
folder = sofa.get_folder_path()
for i, y in enumerate((-338.0, -222.0)):
    a = ea.spawn_actor_from_object(mesh, unreal.Vector(1239.0, y, 0.0), unreal.Rotator(0.0, 0.0, -90.0))
    a.set_actor_label(f"furn_{303 + i}_kt.furn.armchair.lounge")
    a.set_folder_path(folder)
    L.append(f"placed {a.get_actor_label()} at 1239,{y:.0f}")

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
L.append("saved")
unreal.log("nook_armchairs: " + " | ".join(L))
