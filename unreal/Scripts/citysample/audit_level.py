"""Read-only: lists every actor (label, class, place) in one level, to compare Floor1 with the test level. Saves nothing.
Set CITYSAMPLE_LEVEL to the level name. Output: Saved/citysample/audit_<level>.json."""
import json
import os
import traceback

import unreal

OUT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "citysample")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
LEVEL = os.environ.get("CITYSAMPLE_LEVEL", "Floor1")
out = {}
try:
    for m in ("/Game/Maps/" + LEVEL,):
        les.load_level(m)
        rows = []
        for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
            p = a.get_actor_location()
            rows.append([a.get_actor_label(), a.get_class().get_name(), round(p.x), round(p.y), round(p.z)])
        out[m.split("/")[-1]] = rows
    json.dump(out, open(OUT + "/audit_%s.json" % LEVEL, "w"))
    open(OUT + "/audit_%s.done" % LEVEL, "w").write("ok")
except Exception:
    open(OUT + "/audit_%s.done" % LEVEL, "w").write(traceback.format_exc())
if os.environ.get("CITYSAMPLE_QUIT") == "1":
    unreal.SystemLibrary.quit_editor()
