"""Fix the floor-9 desk chair's five-star base and put the chair back everywhere it was (Dec 8, Ryan).

Run inside the Unreal editor on the PC, with WurkitOffice open, after exporting the props from Blender:
    blender --background --factory-startup --python blender/bridget/floor9_props_build.py -- <outdir>
    py "Scripts/floor9_chair_base_fix.py" <outdir>

Ryan likes the chair itself; only its base was broken (legs at random angles, casters loose on the floor,
gas lift not meeting the seat). The Blender build now computes every leg, caster and the gas lift
directly. This re-imports SM_f9_task_chair from <outdir>, keeping each slot's project material, and
puts it back on the floor-9 open desks and the floors 2 to 8 desks where floor9_chairs_kit.py (since
removed) had swapped in the kit chair. Those spots turn 90 degrees back, since the kit chair faces +Y.
Floor 10's own kit chairs are left alone. Safe to run again. Saves the mesh and the level's actors.
"""
import os
import sys

import unreal

LEVEL = "/Game/Maps/Floor1"
PROPS = "/Game/FurnitureHQ/bsl_floor9"
NAME = "SM_f9_task_chair"
KIT = "/Game/FurnitureHQ/kt_furn_chair_task/kt_furn_chair_task/StaticMeshes/kt_furn_chair_task"
FOLDERS = ("Floor9/OpenDesks", "Exterior/WarmFloors")

out_dir = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("F9_FBX_DIR", "")
fbx = os.path.join(out_dir, NAME + ".fbx")
if not os.path.isfile(fbx):
    raise RuntimeError(f"{fbx} not found: export the props from Blender first")

# Keep each slot's project material across the re-import.
old = unreal.load_asset(f"{PROPS}/{NAME}")
keep = {str(m.material_slot_name).lower(): m.material_interface for m in old.static_materials} if old else {}

task = unreal.AssetImportTask()
task.filename, task.destination_path, task.destination_name = fbx, PROPS, NAME
task.automated, task.replace_existing, task.save = True, True, False
opts = unreal.FbxImportUI()
opts.import_materials = opts.import_textures = False
opts.static_mesh_import_data.combine_meshes = True
opts.static_mesh_import_data.auto_generate_collision = True
task.options = opts
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

sm = unreal.load_asset(f"{PROPS}/{NAME}")
slots = []
for i, m in enumerate(sm.static_materials):
    n = str(m.material_slot_name).lower()
    key = next((k for k in keep if n.startswith(k.rstrip("0123456789_")) or k.startswith(n)), None)
    if key is None:
        raise RuntimeError(f"{NAME}: no material kept for slot {n} (had {sorted(keep)})")
    sm.set_material(i, keep[key])
    slots.append(n)
unreal.EditorAssetLibrary.save_loaded_asset(sm, False)

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if world is None or world.get_path_name().split(".")[0] != LEVEL:
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LEVEL)

kit = unreal.load_asset(KIT)
restored = 0
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if not isinstance(a, unreal.StaticMeshActor) or a.static_mesh_component.static_mesh != kit:
        continue
    if not str(a.get_folder_path()).startswith(FOLDERS):
        continue
    a.modify()
    a.static_mesh_component.set_static_mesh(sm)
    a.static_mesh_component.set_editor_property("override_materials", [])
    r = a.get_actor_rotation()
    a.set_actor_rotation(unreal.Rotator(roll=r.roll, pitch=r.pitch, yaw=r.yaw + 90.0), False)
    restored += 1

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)
b = sm.get_bounding_box()
unreal.log(f"MCPBASE {NAME} re-imported (slots {slots}, "
           f"{b.max.x - b.min.x:.0f}x{b.max.y - b.min.y:.0f}x{b.max.z - b.min.z:.0f} cm); "
           f"{restored} chairs put back; saved")
