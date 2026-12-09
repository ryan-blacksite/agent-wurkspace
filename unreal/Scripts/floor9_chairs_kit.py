"""Swap every floor-9 style desk chair for the real kit task chair (Dec 8, Eli/Ryan).

Run inside the Unreal editor on the PC, with WurkitOffice open:
    py "Scripts/floor9_chairs_kit.py"

SM_f9_task_chair, built from primitives in blender/bridget/floor9_props_build.py, came out with a
scrambled five-star base (legs at random angles, casters loose on the floor) and box seat and back.
It sits at the floor-9 open desks and at the desks on floors 2 to 8 seen through the glass.
This puts kt_furn_chair_task in each spot instead: the textured chrome-base, black ribbed-leather
chair already used on floor 10. That mesh faces +Y and the old one faced +X, so yaw goes down 90.
Location, tags and folder are kept. floor9_build.py and tower_exterior.py now place the kit chair too.
Safe to run again: it only touches actors still using the old mesh. Saves only the level's actors.
"""
import unreal

LEVEL = "/Game/Maps/Floor1"
OLD = "/Game/FurnitureHQ/bsl_floor9/SM_f9_task_chair"
NEW = "/Game/FurnitureHQ/kt_furn_chair_task/kt_furn_chair_task/StaticMeshes/kt_furn_chair_task"
YAW_FIX = -90.0

old = unreal.load_asset(OLD)
new = unreal.load_asset(NEW)
if new is None:
    raise RuntimeError(f"{NEW} is missing")

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if world is None or world.get_path_name().split(".")[0] != LEVEL:
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LEVEL)

swapped = 0
by_folder = {}
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if not isinstance(a, unreal.StaticMeshActor):
        continue
    comp = a.static_mesh_component
    if old is None or comp.static_mesh != old:
        continue
    a.modify()
    comp.set_static_mesh(new)
    comp.set_editor_property("override_materials", [])
    r = a.get_actor_rotation()
    a.set_actor_rotation(unreal.Rotator(roll=r.roll, pitch=r.pitch, yaw=r.yaw + YAW_FIX), False)
    folder = str(a.get_folder_path()).split("/")[-1] if "WarmFloors" in str(a.get_folder_path()) else "Floor9"
    by_folder[folder] = by_folder.get(folder, 0) + 1
    swapped += 1

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)
unreal.log(f"MCPCHAIRS floor9_chairs_kit: swapped {swapped} chairs {by_folder}, level saved")
