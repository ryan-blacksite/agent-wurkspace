"""Move Floor 1's stairs into the break room's left corner (AWK-12).

Run inside the Unreal editor on the PC, with WurkitOffice open:
    Output Log, Python:  py "Scripts/floor1_stairs.py"
or through the Unreal MCP plugin's run-Python tool with the same path.

It reads ../layout/floor1.json (make_layout.py writes it) and:
  1. deletes the old stairs in front of the lift (every actor labelled stairs or stairs_*),
  2. builds the enclosed switchback from the stairs room's boxes, the stairwell partition
     (with its door at the hall end) and the stairs floor plate,
  3. trims room_kitchen to the smaller kitchen,
  4. saves the level.
Safe to run again: it clears what it made before rebuilding.

Layout metres to Unreal: UE X = layout y * 100, UE Y = layout x * 100, UE Z = z * 100.
That is how the rest of Floor1 was placed (office_kori sits at X -505, Y -1005).
Heights updated Dec 9 for the 3.8 m storeys (walls to 380, ceiling items and lights +25): the stairwell partition runs
to 3.8 m (floor1.json still says 3.2), and stair boxes that reached the old ceiling (the rail) are 0.6 m taller.
floor1_stairs_floor9.py rebuilds the up flights afterwards.
"""
import json
import os

import unreal

LEVEL = "/Game/Maps/Floor1"
FOLDER = "Floor1/Stairs"
CUBE = "/Engine/BasicShapes/Cube"   # 100 cm, pivot at the centre
OURS = ("stairs", "stairs_", "wall_solid_stairwell")
# Dec 9 height change (tower_levels.py): storeys 3.2 -> 3.8 m, walls run up into the roof slab to 3.8 m
WALL_TOP = 3.8                      # metres (was the layout's 3.2)
RAISE = 0.6                         # metres: pieces reaching the old ceiling keep their bottom and grow this much

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)


def ue(x, y, z=0.0):
    return unreal.Vector(y * 100.0, x * 100.0, z * 100.0)


def scale(sx, sy, sz):
    return unreal.Vector(sy, sx, sz)   # swap with the axes, cube is 1 m a side at scale 1


def layout():
    here = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                                         "..", "layout", "floor1.json"))
    with open(here) as f:
        return json.load(f)


def spawn(label, mesh, center, size, mat=None):
    a = actors.spawn_actor_from_object(mesh, ue(*center), unreal.Rotator(0, 0, 0))
    a.set_actor_label(label)
    a.set_actor_scale3d(scale(*size))
    a.set_folder_path(FOLDER)
    if mat is not None:
        a.static_mesh_component.set_material(0, mat)
    return a


def main():
    levels.load_level(LEVEL)
    L = layout()
    stairs = next(r for r in L["rooms"] if r["id"] == "stairs")
    kitchen = next(r for r in L["rooms"] if r["id"] == "kitchen")
    x0, y0, x1, y1 = stairs["rect"]
    partition = next(w for w in L["walls"]
                     if w["kind"] == "solid" and w.get("door") and w["a"][0] == w["b"][0] == x1)

    every = actors.get_all_level_actors()
    by_label = {a.get_actor_label(): a for a in every}
    old = [a for a in every if a.get_actor_label() == "stairs" or a.get_actor_label().startswith(OURS[1:])]
    for a in old:
        actors.destroy_actor(a)
    unreal.log(f"floor1_stairs: removed {len(old)} old stairs actors")

    cube = unreal.EditorAssetLibrary.load_asset(CUBE)
    plate = by_label.get("room_kitchen")
    if plate is None:
        raise RuntimeError("room_kitchen is missing from Floor1")
    pz, psz = plate.get_actor_location().z / 100.0, plate.get_actor_scale3d().z
    plate_mesh = plate.static_mesh_component.static_mesh

    # room plates: the new stairs room, and the kitchen trimmed to its new size
    spawn("stairs", plate_mesh, ((x0 + x1) / 2, (y0 + y1) / 2, pz), (x1 - x0, y1 - y0, psz))
    kx0, ky0, kx1, ky1 = kitchen["rect"]
    plate.set_actor_location(ue((kx0 + kx1) / 2, (ky0 + ky1) / 2, pz), False, False)
    plate.set_actor_scale3d(scale(kx1 - kx0, ky1 - ky0, psz))

    # the switchback: treads, landing and the glass between the flights
    for b in stairs["boxes"]:
        (cx, cy, cz), (sx, sy, sz) = b["center"], b["size"]
        if cz + sz / 2 >= 3.0 and cz - sz / 2 < 2.8:     # reached the old 3.2 m ceiling: bottom kept, RAISE taller
            cz, sz = cz + RAISE / 2, sz + RAISE
        spawn(b["name"], cube, (cx, cy, cz), (sx, sy, sz))

    # partition between the stairwell and the kitchen, doorway at the hall end
    (ax, ay), (_, by) = partition["a"], partition["b"]
    t, h = partition["thick"], WALL_TOP     # partition["height"] is the old 3.2 m
    d0, dw = partition["door"]
    lo, hi = min(ay, by), max(ay, by)
    for k, (s0, s1) in enumerate([(lo, lo + d0), (lo + d0 + dw, hi)]):
        if s1 - s0 > 0.01:
            spawn(f"wall_solid_stairwell_{k}", cube, (ax, (s0 + s1) / 2, h / 2), (t, s1 - s0, h))
    spawn("wall_solid_stairwell_header", cube, (ax, lo + d0 + dw / 2, (2.2 + h) / 2), (t, dw, h - 2.2))

    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log(f"floor1_stairs: stairs built in the break room corner ({len(stairs['boxes'])} pieces), level saved")


main()
