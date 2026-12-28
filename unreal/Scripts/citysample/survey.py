"""Read-only: counts every piece (each instance of instanced meshes, each plain actor) standing on blocks A-N1 and
A-S1 and on the streets around them, by label. Saves nothing in the level. Output: SAVED/citysample/survey.json."""
import json
import os
import time
import traceback

import unreal

OUT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "citysample")
os.makedirs(OUT, exist_ok=True)
BOX = {"A-N1": (-16330, -7330, 1500, 10500), "A-S1": (-16330, -7330, -10500, -1500)}


def run():
    t0 = time.time()
    rows = {b: {} for b in BOX}
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    for a in actors:
        lab = a.get_actor_label()
        isms = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
        pts = []
        for c in isms:
            sm = c.static_mesh
            if not sm:
                continue
            bb = sm.get_bounds()
            n = c.get_instance_count()
            for i in range(n):
                t = c.get_instance_transform(i, True)
                t = t[1] if isinstance(t, tuple) else t
                p = t.transform_location(bb.origin)
                s = t.scale3d
                e = bb.box_extent
                r = t.rotation.rotator()
                yaw = abs(r.yaw) % 180
                ex, ey = abs(e.x * s.x), abs(e.y * s.y)
                if 45 < yaw < 135:
                    ex, ey = ey, ex
                pts.append((p.x, p.y, p.z, ex, ey, abs(e.z * s.z)))
        if not isms:
            o, e = a.get_actor_bounds(False)
            if e.x < 30000 and e.y < 30000:
                pts.append((o.x, o.y, o.z, e.x, e.y, e.z))
        total = len(pts)
        for b, (x0, x1, y0, y1) in BOX.items():
            hit = [p for p in pts if x0 < p[0] < x1 and y0 < p[1] < y1]
            cross = [p for p in pts if not (x0 < p[0] < x1 and y0 < p[1] < y1) and p[0] + p[3] > x0 and p[0] - p[3] < x1
                     and p[1] + p[4] > y0 and p[1] - p[4] < y1]
            if hit or cross:
                q = hit + cross
                rows[b][lab + "|" + a.get_path_name().split(".")[-1]] = dict(
                    folder=str(a.get_folder_path()), cls=a.get_class().get_name(), inside=len(hit), crossing=len(cross),
                    total=total, x=[round(min(p[0] - p[3] for p in q)), round(max(p[0] + p[3] for p in q))],
                    y=[round(min(p[1] - p[4] for p in q)), round(max(p[1] + p[4] for p in q))],
                    z=[round(min(p[2] - p[5] for p in q)), round(max(p[2] + p[5] for p in q))])
    json.dump(dict(actors=len(actors), seconds=round(time.time() - t0), rows=rows), open(OUT + "/survey.json", "w"))


try:
    run()
    open(OUT + "/survey.done", "w").write("ok")
except Exception:
    open(OUT + "/survey.done", "w").write(traceback.format_exc())

if os.environ.get('CITYSAMPLE_QUIT') == '1':
    unreal.SystemLibrary.quit_editor()
