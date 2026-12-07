"""Floor 1: real Megascans ceramics on desks and side tables, in place of the made-up personal decor.

Ryan wants generic, real-looking things in the building, not custom-built props. These are scanned objects from
the free Quixel Megascans collection on Fab (installed into /Game/Fab/Megascans/3D):
- Ceramic Bowl (tmrlegrhw)
- Ceramic Flower Pot (uirgdihiw)

Run in the Unreal editor on the PC, after floor1_modern.py:
    py "C:/Projects/wurkit/bridget/agent-wurkspace/unreal/Scripts/floor1_props.py"

Safe to run again: it clears its own "prop_" actors first. On each desk it picks the first free corner (no lamp,
monitor or other piece standing there) and alternates bowl and pot; each side table gets a bowl in the middle.
"""
import unreal

LEVEL = "/Game/Maps/Floor1"
FOLDER = "Floor1/Props"
LABEL = "prop_"
BOWL = "/Game/Fab/Megascans/3D/Ceramic_Bowl_tmrlegrhw/Medium/tmrlegrhw_tier_2/StaticMeshes/tmrlegrhw_tier_2"
POT = "/Game/Fab/Megascans/3D/Ceramic_Flower_Pot_uirgdihiw/Medium/uirgdihiw_tier_2/StaticMeshes/uirgdihiw_tier_2"
# Desk-local spots (cm from the desk centre, x along the desk's length), tried in order.
DESK_SPOTS = [(62.0, -18.0), (-62.0, -18.0), (62.0, 18.0), (-62.0, 18.0), (40.0, -22.0), (-40.0, -22.0)]
CLEAR = 14.0   # cm of free space needed around a spot

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)


def open_level():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world or world.get_path_name().split(".")[0] != LEVEL:
        levels.load_level(LEVEL)


def save_all():
    # Floor1 keeps one file per actor, so save every dirty package, not just the level.
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)


def top_of(a):
    o, e = a.get_actor_bounds(False)
    return o.z + e.z


def small_boxes(skip):
    """Bounds of the things that can stand on a desk: anything under 1.5 m across, except the desk itself."""
    boxes = []
    for a in actors.get_all_level_actors():
        if a in skip or not isinstance(a, unreal.StaticMeshActor):
            continue
        o, e = a.get_actor_bounds(False)
        if max(e.x, e.y) < 75.0:
            boxes.append((o, e))
    return boxes


def free(p, z, boxes):
    for o, e in boxes:
        if (abs(p.x - o.x) < e.x + CLEAR and abs(p.y - o.y) < e.y + CLEAR
                and o.z - e.z < z + 10.0 and o.z + e.z > z + 1.0):
            return False
    return True


def place(mesh, loc, yaw, label):
    a = actors.spawn_actor_from_object(mesh, loc, unreal.Rotator(0.0, 0.0, yaw))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def main():
    open_level()
    for a in actors.get_all_level_actors():
        if a.get_actor_label().startswith(LABEL):
            actors.destroy_actor(a)
    bowl, pot = unreal.load_asset(BOWL), unreal.load_asset(POT)
    desks, tables = [], []
    for a in actors.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.endswith("kt.furn.desk.standard"):
            desks.append(a)
        elif lab.endswith("kt.furn.table.side"):
            tables.append(a)
    boxes = small_boxes(set(desks) | set(tables))
    placed, skipped, n = 0, [], 0
    for d in sorted(desks, key=lambda a: a.get_actor_label()):
        z = top_of(d)
        tf = d.get_actor_transform()
        spot = None
        for lx, ly in DESK_SPOTS:
            p = unreal.MathLibrary.transform_location(tf, unreal.Vector(lx, ly, 0.0))
            if free(p, z, boxes):
                spot = p
                break
        if spot is None:
            skipped.append(d.get_actor_label())
            continue
        mesh = bowl if n % 2 == 0 else pot
        lift = 4.79 if mesh is bowl else 0.02    # the bowl's pivot is at its middle, the pot's at its base
        yaw = d.get_actor_rotation().yaw + (15.0 if n % 2 else -10.0)
        place(mesh, unreal.Vector(spot.x, spot.y, z + lift), yaw, f"{LABEL}{n:02d}_desk")
        n += 1
        placed += 1
    for t in sorted(tables, key=lambda a: a.get_actor_label()):
        o = t.get_actor_location()
        place(bowl, unreal.Vector(o.x, o.y, top_of(t) + 4.79), 20.0, f"{LABEL}{n:02d}_table")
        n += 1
        placed += 1
    save_all()
    unreal.log(f"floor1_props: {placed} ceramics placed, desks with no free corner: {skipped}")


main()
