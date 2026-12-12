"""Place the spot the office starts at when Ryan clicks his desk on the chat dashboard.

Run inside the Unreal editor on the PC, with WurkitOffice open:
    py "Scripts/launch_spawn_points.py"

The dashboard opens wurkitoffice://enter?spawn=ceo-desk. The WurkitLaunch plugin then moves the visitor
to the actor tagged WurkitSpawn + ceo-desk. This script places that actor: a Target Point beside Ryan's
desk chair (ceoo_chair) on the main floor, facing the way he faces when he sits, so he starts at his desk
looking out over his office.

If it lands somewhere awkward, change SIDE_CM / BACK_CM below (or move spawn_ceo_desk by hand; its tags
are what count) and save. Safe to run again: it replaces its own spot. Saves only the level's actors.
Test it with Play, then the console command:  Wurkit.GoTo ceo-desk
"""
import math

import unreal

LEVEL = "/Game/Maps/Floor1"          # the tower's main floor (floor 10)
FOLDER = "Floor1/Spawns"
CHAIR = "ceoo_chair"                  # Ryan's desk chair (floor1_ceo_office.py)
DESK = "ceoo_desk"
SPOTS = {
    # spot name : (label, side offset from the chair in cm, offset back from the desk in cm)
    "ceo-desk": ("spawn_ceo_desk", 95.0, 10.0),
}
SPAWN_TAG = unreal.Name("WurkitSpawn")
EYE_UP_CM = 100.0                     # centre of a standing visitor's capsule above the floor

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if world is None or world.get_path_name().split(".")[0] != LEVEL:
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LEVEL)

by_label = {a.get_actor_label(): a for a in actors.get_all_level_actors()}
chair, desk = by_label.get(CHAIR), by_label.get(DESK)
if chair is None or desk is None:
    raise RuntimeError(f"launch_spawn_points: {CHAIR} or {DESK} not found in {LEVEL}; nothing placed. "
                       "Tell Bridget the CEO desk's actor labels.")

c = chair.get_actor_location()
d = desk.get_actor_location()
chair_mid, chair_ext = chair.get_actor_bounds(False)
floor_z = chair_mid.z - chair_ext.z   # bottom of the chair's bounds (its pivot may already be at the floor)

# Ryan faces from his chair toward the desk (and the room beyond it).
fx, fy = d.x - c.x, d.y - c.y
n = math.hypot(fx, fy) or 1.0
fx, fy = fx / n, fy / n
yaw = math.degrees(math.atan2(fy, fx))
sx, sy = -fy, fx                      # the chair's side

placed = []
for name, (label, side_cm, back_cm) in SPOTS.items():
    old = by_label.get(label)
    if old is not None:
        actors.destroy_actor(old)
    loc = unreal.Vector(c.x + sx * side_cm - fx * back_cm, c.y + sy * side_cm - fy * back_cm, floor_z + EYE_UP_CM)
    spot = actors.spawn_actor_from_class(unreal.TargetPoint, loc, unreal.Rotator(0.0, 0.0, yaw))
    spot.set_actor_label(label)
    spot.set_folder_path(FOLDER)
    spot.tags = [SPAWN_TAG, unreal.Name(name)]
    placed.append(f"{label} at ({loc.x:.0f}, {loc.y:.0f}, {loc.z:.0f}) yaw {yaw:.0f}")

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)
unreal.log("MCPSPAWN launch_spawn_points: " + "; ".join(placed) + "; level saved")
