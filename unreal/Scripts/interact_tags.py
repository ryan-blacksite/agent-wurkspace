"""Tag the chairs and small decor the player can move (AWK-29).

Run inside the Unreal editor on the PC, with WurkitOffice open:
    py "Scripts/interact_tags.py"

The WurkitInteract plugin finds what it may move by actor tag, because labels and folders only
exist in the editor:
  WurkitChair   slides and turns along the floor when pushed, drifts home when left alone
  WurkitPickup  can be picked up and set down on a desk or shelf

Both kinds are made Movable. Everything else (desks, sofas, shelves, lamps, laptops) stays as is.
Parked pieces (Floor1/Parked) are left alone. Safe to run again: it clears its own tags first.
Saves only the level's actors.
"""
import re

import unreal

LEVEL = "/Game/Maps/Floor1"
CHAIR_TAG = unreal.Name("WurkitChair")
PICKUP_TAG = unreal.Name("WurkitPickup")

# Chairs and stools by mesh. Sofas and benches are big furniture and stay fixed.
CHAIR_MESH = re.compile(r"chair|stool", re.I)
NOT_CHAIR_MESH = re.compile(r"sofa|bench", re.I)

# Small decor by mesh name.
PICKUP_MESH = re.compile(
    r"^(vdkvbb2|vecsfd2qx|vdkvbea|vebrbcmqx|vf0pbfyoa)_tier_2$"   # Megascans books
    r"|^(tmrlegrhw|uirgdihiw)_tier_2$"                               # ceramic bowl, flower pot
    r"|^kt_furn_ceo_(vase_\w+|orb|armillary|glass_rocks|dish|glass_wine|pen_stand|decanter"
    r"|bottle_\w+|ice_bucket)$"
    r"|^kt_furn_eli_(vase_\w+|horse)$"
    r"|^kt_decor_plant_small$"
)
# Floor 9's cups, glasses, bottles and jugs are built from primitives, so they go by label.
PICKUP_LABEL = re.compile(
    r"^f9_(\w+_)?(cup|glass_cup|glass|bowl|milk|pitcher|bottle)\d*$"
)
MAX_PICKUP_CM = 45.0


def classify(actor):
    if not isinstance(actor, unreal.StaticMeshActor):
        return None
    if "Parked" in str(actor.get_folder_path()):
        return None
    mesh = actor.static_mesh_component.static_mesh
    mesh_name = mesh.get_name() if mesh else ""
    if CHAIR_MESH.search(mesh_name) and not NOT_CHAIR_MESH.search(mesh_name):
        return CHAIR_TAG
    if PICKUP_MESH.match(mesh_name) or PICKUP_LABEL.match(actor.get_actor_label()):
        _, extent = actor.get_actor_bounds(False)
        if max(extent.x, extent.y, extent.z) * 2.0 <= MAX_PICKUP_CM:
            return PICKUP_TAG
    return None


actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if world is None or world.get_path_name().split(".")[0] != LEVEL:
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LEVEL)

counts = {CHAIR_TAG: 0, PICKUP_TAG: 0}
changed = 0
for a in actors.get_all_level_actors():
    want = classify(a)
    old = list(a.tags)
    new = [t for t in old if t not in (CHAIR_TAG, PICKUP_TAG)]
    if want is not None:
        new.append(want)
        counts[want] += 1
    if new != old:
        a.modify()
        a.tags = new
        changed += 1
    if want is not None:
        comp = a.static_mesh_component
        if comp.mobility != unreal.ComponentMobility.MOVABLE:
            a.modify()
            comp.set_mobility(unreal.ComponentMobility.MOVABLE)
            changed += 1

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)
unreal.log(
    f"MCPTAGS interact_tags: {counts[CHAIR_TAG]} chairs, {counts[PICKUP_TAG]} pickups, "
    f"{changed} changes, level saved"
)
