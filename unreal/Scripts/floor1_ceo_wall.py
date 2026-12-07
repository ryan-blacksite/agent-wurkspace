"""Make the wall between Ryan's office and Taylor's office solid instead of glass (Ryan, Dec 7).

The layout (layout/floor1.json) still lists those two walls as glass, and floor1_finish.py glazes them.
This turns the panels of those two walls into painted wall at interior-wall thickness, thickens their
dark frame pieces so they still wrap the wall edges, and leaves the connecting door as it is.
Safe to run again. Run after floor1_finish.py:
    py "Scripts/floor1_ceo_wall.py"
then it saves the level itself (with the same mark-and-save step as Scripts/mark_and_save.py).
"""
import json
import math
import os
import re

import unreal

PAINT = "/Game/Materials/M_Wall_Paint"
WALL_T = 0.15      # interior solid wall thickness (scale Y of the 1 m cube)
FRAME_T = 0.17     # frame pieces sit just proud of the wall so the line stays clean
TOL = 25.0         # cm from the wall's centre line
ROOMS = ("office_ryan", "office_taylor")

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def repo_dir():
    project = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
    return os.path.normpath(os.path.join(project, ".."))


def shared_walls(layout):
    """Glass walls whose both ends lie on the outline of Ryan's and of Taylor's office."""
    polys = {r["id"]: r["poly"] for r in layout["rooms"] if r["id"] in ROOMS}

    def on_outline(p, poly):
        for i in range(len(poly)):
            a, b = poly[i], poly[(i + 1) % len(poly)]
            if dist_to_segment(p, a, b) < 0.05:
                return True
        return False

    out = []
    for w in layout["walls"]:
        if w["kind"] != "glass":
            continue
        if all(on_outline(w["a"], polys[r]) and on_outline(w["b"], polys[r]) for r in ROOMS):
            out.append(w)
    return out


def dist_to_segment(p, a, b):
    ax, ay, bx, by, px, py = a[0], a[1], b[0], b[1], p[0], p[1]
    dx, dy = bx - ax, by - ay
    t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def main():
    layout = json.load(open(os.path.join(repo_dir(), "layout", "floor1.json")))
    walls = shared_walls(layout)
    # Layout (x, y) in metres -> UE (X = y * 100, Y = x * 100), as in the other floor1 scripts.
    segs = [((w["a"][1] * 100, w["a"][0] * 100), (w["b"][1] * 100, w["b"][0] * 100)) for w in walls]
    paint = unreal.load_asset(PAINT)
    changed = []
    for a in eas.get_all_level_actors():
        label = a.get_actor_label()
        m = re.match(r"^wall_glass_\d+_(.+)$", label)
        if not m:
            continue
        loc = a.get_actor_location()
        if not any(dist_to_segment((loc.x, loc.y), s0, s1) < TOL for s0, s1 in segs):
            continue
        part = m.group(1)
        if part == "door":
            continue
        comp = a.get_component_by_class(unreal.StaticMeshComponent)
        a.modify()
        comp.modify()
        s = a.get_actor_scale3d()
        if part.startswith("pane") or part == "transom":
            comp.set_material(0, paint)
            a.set_actor_scale3d(unreal.Vector(s.x, WALL_T, s.z))
        else:   # end posts, door posts, head, sills
            a.set_actor_scale3d(unreal.Vector(s.x, FRAME_T, s.z))
        changed.append(label)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log(f"floor1_ceo_wall: {len(walls)} walls, {len(changed)} pieces made solid: {sorted(changed)}")


main()
