"""Save every Floor1 change made from Python, including ones the editor doesn't track (AWK-12).

Setting a material or a light's mobility from Python (set_material, set_mobility) changes the
actor in memory but doesn't mark its package dirty, so save_dirty_packages skips it and the
change is lost on the next level load. Run this straight after a script that dresses the level
(floor1_finish.py, tag_contract_actors.py) and before anything reloads Floor1:
    py "Scripts/mark_and_save.py"
It marks each static mesh and light actor (and its components) as modified, then saves.
"""
import unreal

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
marked = 0
for a in actors:
    comps = list(a.get_components_by_class(unreal.StaticMeshComponent)) + list(a.get_components_by_class(unreal.LightComponent))
    if not comps:
        continue
    a.modify()
    for c in comps:
        c.modify()
    marked += 1
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
left = len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()) + len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages())
unreal.log(f"mark_and_save: marked {marked} actors, saved, {left} packages still unsaved")
