"""Makes the test level: saves a copy of Floor1 as L_Downtown_CitySample_Test. Never saves Floor1 itself.
Stops if the test level already exists."""
import os
import traceback

import unreal

SRC, DST = "/Game/Maps/Floor1", "/Game/Maps/L_Downtown_CitySample_Test"
OUT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "citysample")
os.makedirs(OUT, exist_ok=True)


def names():
    return sorted(a.get_actor_label() for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors())


def run():
    if unreal.EditorAssetLibrary.does_asset_exist(DST):
        return "already exists: " + DST
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if not ues.get_editor_world().get_path_name().startswith(SRC + "."):
        les.load_level(SRC)
    before = names()
    ok = unreal.EditorLoadingAndSavingUtils.save_map(ues.get_editor_world(), DST)
    les.load_level(DST)
    world = ues.get_editor_world().get_path_name()
    after = names()
    return "saved=%s world=%s actors before=%d after=%d same_labels=%s" % (ok, world, len(before), len(after), before == after)


try:
    msg = run()
except Exception:
    msg = traceback.format_exc()
open(OUT + "/make_level.done", "w").write(msg)
if os.environ.get("CITYSAMPLE_QUIT") == "1":
    unreal.SystemLibrary.quit_editor()
