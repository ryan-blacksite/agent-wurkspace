"""Floor 1: solid elevator walls and a door on Ryan's office (Ryan, Dec 7).

1. Elevator: "the 4 walls of the elevator need to be solid." PR #65 turned the whole hall-side
   wall of Kori's office (wall_solid_0) to glass, but its far end is the elevator shaft's side.
   This rebuilds it: solid painted wall over the shaft (y -1350..-1135, label wall_solid_0 again)
   and framed glass over the hall (wall_glass_20, y -1135..-685; floor1_frosted_band.py bands it).
2. Ryan's office: "needs a door that can open and close. If it can't be made then it needs to be
   there, just opened so I can get in and out." Nothing in the project opens doors in play yet,
   so this hangs a glass door leaf (wall_glass_14_door) in the doorway of the Taylor/Ryan glass
   wall, hinged on its left post and swung 90 degrees open into Ryan's office.
Then run floor1_frosted_band.py. Safe to run again.
Heights updated Dec 9 for the 3.8 m storeys (walls to 380, ceiling items and lights +25).
"""
import math
import unreal

CUBE = "/Engine/BasicShapes/Cube"
GLASS_MAT = "/Game/Materials/M_Glass"
FRAME_MAT = "/Game/Materials/M_Frame"
PAINT_MAT = "/Game/Materials/M_Wall_Paint"
SHAFT_END = -1135.0          # elevator shaft runs y -1350..-1135 beside Kori's office (x -725)
# Dec 9 height change (tower_levels.py): storeys 320 -> 380, ceiling at 345, walls run up into the roof slab to 380
WALL_TOP = 380.0             # was 320
RAISE = 60.0                 # glass reaching the old ceiling keeps its bottom and grows this much
CEIL_SHIFT = 25.0            # pieces at the ceiling (the glass head) moved up this much

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assets = unreal.EditorAssetLibrary
log = []


def spawn(label, mat, folder, x, y, z, sx, sy, sz, yaw, shadows=True):
    a = actors.spawn_actor_from_object(assets.load_asset(CUBE), unreal.Vector(x, y, z),
                                       unreal.Rotator(pitch=0.0, yaw=yaw, roll=0.0))
    a.set_actor_label(label)
    a.set_actor_scale3d(unreal.Vector(sx, sy, sz))
    a.set_folder_path(folder)
    c = a.static_mesh_component
    c.set_material(0, assets.load_asset(mat))
    c.set_editor_property("cast_shadow", shadows)
    return a


def elevator_wall(by_label):
    if "wall_solid_0" in by_label:
        log.append("elevator: wall_solid_0 already there")
        return
    old = [a for k, a in by_label.items() if k.startswith("wall_glass_20_")]
    if not old:
        log.append("elevator: wall_glass_20 MISSING")
        return
    x, y0, y1 = -725.0, -1350.0, -685.0
    for a in old:
        actors.destroy_actor(a)
    spawn("wall_solid_0", PAINT_MAT, "Floor1/Walls/Solid", x, (y0 + SHAFT_END) / 2, WALL_TOP / 2,
          (SHAFT_END - y0) / 100.0, 0.15, WALL_TOP / 100.0, 90.0)
    # glass over the hall part, built like the other office glass (two panes, mid post)
    g, f, folder = GLASS_MAT, FRAME_MAT, "Floor1/Walls/Glass"
    a0, a1 = SHAFT_END, y1
    mid = (a0 + a1) / 2
    for half, (u0, u1) in (("a", (a0, mid)), ("b", (mid, a1))):
        c, ln = (u0 + u1) / 2, (u1 - u0) / 100.0
        spawn(f"wall_glass_20_pane_{half}", g, folder, x, c, 158.5 + RAISE / 2, ln, 0.02, 3.07 + RAISE / 100.0, 90.0,
              False)
        spawn(f"wall_glass_20_sill_{half}", f, folder, x, c, 2.5, ln, 0.08, 0.05, 90.0)
    spawn("wall_glass_20_head", f, folder, x, mid, 316.0 + CEIL_SHIFT, (a1 - a0) / 100.0, 0.08, 0.08, 90.0)
    spawn("wall_glass_20_end0", f, folder, x, a0 + 2.5, WALL_TOP / 2, 0.05, 0.09, WALL_TOP / 100.0, 90.0)
    spawn("wall_glass_20_end1", f, folder, x, a1 - 2.5, WALL_TOP / 2, 0.05, 0.09, WALL_TOP / 100.0, 90.0)
    spawn("wall_glass_20_post1", f, folder, x, mid, WALL_TOP / 2, 0.05, 0.09, WALL_TOP / 100.0, 90.0)
    log.append(f"elevator: solid x {x:.0f} y {y0:.0f}..{SHAFT_END:.0f}, glass y {a0:.0f}..{a1:.0f}")


def ceo_door(by_label):
    if "wall_glass_14_door" in by_label:
        log.append("ceo door: already there")
        return
    p0 = by_label["wall_glass_14_dpost0"].get_actor_location()
    p1 = by_label["wall_glass_14_dpost1"].get_actor_location()
    dx, dy = p1.x - p0.x, p1.y - p0.y
    gap = math.hypot(dx, dy)
    ux, uy = dx / gap, dy / gap
    # Ryan's office is on the left of the wall's run (Taylor's on the right): open toward it
    nx, ny = -uy, ux
    post = 5.0                                   # half a door post
    width = gap - 2 * post - 2.0                 # leaf width, 1 cm clear of each post
    hinge_x, hinge_y = p0.x + ux * post + nx * 2.0, p0.y + uy * post + ny * 2.0
    cx, cy = hinge_x + nx * width / 2, hinge_y + ny * width / 2
    yaw = math.degrees(math.atan2(ny, nx))
    d = spawn("wall_glass_14_door", GLASS_MAT, "Floor1/Walls/Glass", cx, cy, 122.5,
              width / 100.0, 0.03, 2.35, yaw, False)
    d.set_editor_property("tags", [unreal.Name("door_open")])
    log.append(f"ceo door: {width:.0f} cm leaf hinged at ({hinge_x:.0f},{hinge_y:.0f}), open at yaw {yaw:.0f}")


def main():
    by_label = {a.get_actor_label(): a for a in actors.get_all_level_actors()}
    elevator_wall(by_label)
    ceo_door(by_label)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log.append("saved")


try:
    main()
except Exception:
    import traceback
    log.append(traceback.format_exc())
unreal.log("MCPELEV " + " | ".join(log))
