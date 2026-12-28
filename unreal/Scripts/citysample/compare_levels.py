"""Read-only: compares every actor and every instanced piece of the main level with the test level, so we can show that only the
block's own look-only pieces moved. Saves no level. Output: Saved/citysample/compare.json."""
import collections
import hashlib
import json
import os
import traceback

import unreal

OUT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "citysample")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def key(t):
    p, q, s = t.translation, t.rotation, t.scale3d
    return tuple(round(v, 1) for v in (p.x, p.y, p.z)) + tuple(round(v, 3) for v in (q.x, q.y, q.z, q.w, s.x, s.y, s.z))


def read(level):
    if not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level("/Game/Maps/" + level):
        raise RuntimeError(level)
    out, n = collections.defaultdict(list), 0
    for a in eas.get_all_level_actors():
        rows = [key(a.get_actor_transform()), bool(a.is_hidden_ed())]
        for c in sorted(a.get_components_by_class(unreal.StaticMeshComponent), key=lambda c: c.get_name()):
            m = c.get_editor_property("static_mesh")
            rows.append([m.get_path_name() if m else None, [x.get_path_name() if x else None for x in c.get_materials()]])
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                k = c.get_instance_count()
                rows += [key(c.get_instance_transform(i, True)) for i in range(k)]
                n += k
        out[a.get_actor_label()].append(hashlib.md5(repr(rows).encode()).hexdigest())
    return {k: sorted(v) for k, v in out.items()}, sum(map(len, out.values())), n


try:
    A, na, ia = read("Floor1")
    B, nb, ib = read("L_Downtown_CitySample_Test")
    parked = {r[1] for f in ("parked", "parked2") for r in json.load(open(OUT + "/build/%s.json" % f))["rows"]}
    changed = sorted(k for k in A if A[k] != B.get(k))
    added = sorted(k for k in B if k not in A)
    res = dict(main_actors=na, main_instances=ia, test_actors=nb, test_instances=ib, changed=changed, changed_but_not_on_our_list=[k for k in changed if k not in parked],
               added_not_ours=[k for k in added if not k.startswith("csx_")], added=len(added))
except Exception:
    res = dict(error=traceback.format_exc())
json.dump(res, open(OUT + "/compare.json", "w"), indent=1)
if os.environ.get("CITYSAMPLE_QUIT") == "1":
    unreal.SystemLibrary.quit_editor()
