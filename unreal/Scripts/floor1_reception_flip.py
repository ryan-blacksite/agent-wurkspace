"""Floor 10 (the Floor1 layout): turn the front desk to face the hall, and put the break-room plants by the TV.

Ryan (2026-12-08): "This top floor receptionist need to move to face the other direction so people coming in from
the elevator and the stairs go by them. These two plants need to be on each side of the TV."

- The receptionist sat on the hall side of the counter facing west, with their back to everyone coming off the
  elevator and up the stairs. The whole desk group turns 180 degrees in place (about x -1145, y -195): counter,
  monitor, chair, the black FLY feature wall and its logo, and the spotlight on the logo. The receptionist now faces
  east into the hall, and the FLY wall stands behind them on the reception side, logo facing the hall.
- The two floor planters that stood in front of the left lounge chair (furn_279, furn_296) move to either side of
  the floating TV console on the east wall.

Sets absolute positions, so it is safe to run again. Saves only the packages of the actors it moves, so other
unsaved editor work is left alone.   py "Scripts/floor1_reception_flip.py"
"""
import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
L = []

# label: (x, y, z or None to keep, yaw or None to keep)
DESK = {
    "furn_262_counter": (-1090.0, -195.0, None, None),                  # was x -1200
    "furn_263_kt.furn.chair.task": (-1165.0, -195.0, None, -90.0),      # was x -1125, yaw 90 (faced west)
    "furn_264_kt.furn.monitor.office": (-1105.0, -230.0, None, 90.0),   # was (-1185, -160), yaw -90
    "brand_FLY_0_panel": (-1212.0, -195.0, None, None),                 # was x -1078 (hall side)
    "brand_FLY_0_logo": (-1206.4, -195.0, None, -90.0),                 # east face of the panel, facing the hall
    "fly_lobby_spot": (-1062.0, -195.0, None, 180.0),                   # lights the logo from the hall side
}
TV_Y, TV_HALF, PLANT_HALF = 1060.0, 110.0, 44.0
GAP = 10.0
PLANTS = {
    "furn_279_kt.furn.planter.floor": (-790.0, TV_Y - TV_HALF - PLANT_HALF - GAP, None, None),
    "furn_296_kt.furn.planter.floor": (-790.0, TV_Y + TV_HALF + PLANT_HALF + GAP, None, None),
}

moved = []
for label, (x, y, z, yaw) in {**DESK, **PLANTS}.items():
    a = acts.get(label)
    if not a:
        L.append(f"{label} MISSING")
        continue
    loc = a.get_actor_location()
    a.set_actor_location(unreal.Vector(x, y, loc.z if z is None else z), False, False)
    if yaw is not None:
        r = a.get_actor_rotation()
        a.set_actor_rotation(unreal.Rotator(roll=r.roll, pitch=r.pitch, yaw=yaw), False)
    r = a.get_actor_rotation()
    L.append("%s (%.0f,%.0f,%.0f) p%.0f y%.0f r%.0f" % (label, x, y, a.get_actor_location().z, r.pitch, r.yaw, r.roll))
    moved.append(a)

pkgs = [a.get_package() for a in moved]
ok = unreal.EditorLoadingAndSavingUtils.save_packages(pkgs, False)   # moves made from Python aren't flagged dirty
L.append("saved %d packages: %s" % (len(pkgs), ok))
unreal.log("MCPRECEPFLIP " + " | ".join(L))
