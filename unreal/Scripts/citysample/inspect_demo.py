"""Read-only look inside Epic's demo level: its PCG actors in order, their graphs, parameters and whether output is
already there. Run in Epic's own CitySample project. Saves nothing. Output: C:/EpicSamples/out/" + os.environ.get("CITYSAMPLE_OUT", "inspect") + ".json."""
import collections
import json
import os
import traceback

import unreal

OUT = "C:/EpicSamples/out"
os.makedirs(OUT, exist_ok=True)
LEVEL = os.environ.get("CITYSAMPLE_DEMO", "/CitySamplePCG/Levels/L_CitySamplePCG_Demo")
try:
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not les.load_level(LEVEL):
        raise RuntimeError('could not load ' + LEVEL)
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    out = dict(level=LEVEL, actors=len(acts), classes=collections.Counter(a.get_class().get_name() for a in acts).most_common(40),
               folders=collections.Counter(str(a.get_folder_path()) for a in acts).most_common(60), pcg=[], splines=[], cameras=[])
    for a in acts:
        o, e = a.get_actor_bounds(False)
        base = dict(label=a.get_actor_label(), cls=a.get_class().get_name(), folder=str(a.get_folder_path()),
                    loc=[round(v) for v in a.get_actor_location().to_tuple()], origin=[round(v) for v in o.to_tuple()], ext=[round(v) for v in e.to_tuple()])
        for c in a.get_components_by_class(unreal.PCGComponent):
            r = dict(base, comp=c.get_name(), tags=[str(t) for t in a.tags])
            for p in ("generation_trigger", "is_component_partitioned", "activated", "seed", "generated"):
                try:
                    r[p] = str(c.get_editor_property(p))
                except Exception as x:
                    r[p] = "?" + str(x)[:60]
            try:
                r["graph"] = c.get_graph().get_path_name()
            except Exception as x:
                r["graph"] = "?" + str(x)[:80]
            out["pcg"].append(r)
        for c in a.get_components_by_class(unreal.SplineComponent):
            if a.get_components_by_class(unreal.PCGComponent) or "uide" in base["folder"]:
                n = c.get_number_of_spline_points()
                out["splines"].append(dict(base, tags=[str(t) for t in a.tags], ctags=[str(t) for t in c.component_tags], closed=c.is_closed_loop(),
                                           pts=[[round(v) for v in c.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD).to_tuple()] for i in range(min(n, 40))]))
        if isinstance(a, unreal.CameraActor):
            out["cameras"].append(dict(base, rot=str(a.get_actor_rotation())))
    json.dump(out, open(OUT + "/" + os.environ.get("CITYSAMPLE_OUT", "inspect") + ".json", "w"), indent=1)
    msg = "ok"
except Exception:
    msg = traceback.format_exc()
open(OUT + "/" + os.environ.get("CITYSAMPLE_OUT", "inspect") + ".done", "w").write(msg)
if os.environ.get("CITYSAMPLE_QUIT") == "1":
    unreal.SystemLibrary.quit_editor()
