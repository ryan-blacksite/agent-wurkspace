"""Tag Floor1's contract actors so the app can find them at runtime (AWK-17).

Run inside the Unreal editor on the PC, with WurkitOffice open:
    py "Scripts/tag_contract_actors.py"

Actor labels (office_kori, light_kori, room_kitchen, floor_1, stairs, elevator) only exist in
the editor. A packaged app finds actors by tag, so this copies each contract label onto the
actor as a tag. It also makes every light_<agent_id> Movable, because only a Movable light can
change brightness while the app runs. Safe to run again. Saves the level.
"""
import re

import unreal

LEVEL = "/Game/Maps/Floor1"
CONTRACT = re.compile(r"^(office_|room_|light_|person_|floor_)[A-Za-z0-9_]+$|^(elevator|stairs)$")

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LEVEL)

tagged, movable = 0, 0
for a in actors.get_all_level_actors():
    label = a.get_actor_label()
    if not CONTRACT.match(label):
        continue
    tags = list(a.tags)
    if unreal.Name(label) not in tags:
        a.tags = tags + [unreal.Name(label)]
        tagged += 1
    if label.startswith("light_"):
        for light in a.get_components_by_class(unreal.LightComponent):
            if light.mobility != unreal.ComponentMobility.MOVABLE:
                light.set_mobility(unreal.ComponentMobility.MOVABLE)
                movable += 1

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
unreal.log(f"tag_contract_actors: tagged {tagged} actors, made {movable} lights Movable, level saved")
