"""Floor 1, run once (2026-12-07): Taylor's office as a reception desk: desk set back toward the west wall, guest chairs gone, plant in the
south-east corner, and a waiting sofa with cushions and a side table against the east window."""
import unreal

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ml = unreal.MathLibrary
every = ea.get_all_level_actors()
by = {a.get_actor_label(): a for a in every}
L = []

# room: x 1050..1500 (west wall face ~1058, east window ~1486), y -30..790
DESK_SET = ["furn_209_kt.furn.desk.standard", "furn_210_kt.furn.chair.task", "furn_211_kt.furn.monitor.office",
            "furn_212_kt.furn.lamp.desk", "prop_12_desk"]
SHIFT = unreal.Vector(-88.0, 30.0, 0.0)      # desk front ends at x~1210, Taylor's chair ~45 cm off the west wall
GUESTS = ["furn_213_kt.furn.chair.guest", "furn_214_kt.furn.chair.guest"]
PLANT = "furn_219_kt.furn.planter.floor"

missing = [k for k in DESK_SET + GUESTS + [PLANT, "furn_215_kt.furn.rug.office", "furn_217_kt.furn.bin.waste"] if k not in by]
if missing:
    raise RuntimeError("taylor_reception: missing " + ", ".join(missing))


def move(label, loc):
    a = by[label]
    a.modify()
    a.set_actor_location(loc, False, False)
    L.append(f"moved {label} -> {loc.x:.0f},{loc.y:.0f}")


for k in DESK_SET:
    move(k, by[k].get_actor_location() + SHIFT)
move("furn_215_kt.furn.rug.office", unreal.Vector(1175.0, 290.0, by["furn_215_kt.furn.rug.office"].get_actor_location().z))
move("furn_217_kt.furn.bin.waste", unreal.Vector(1150.0, 392.0, 0.0))
move(PLANT, unreal.Vector(1442.0, 743.0, 0.0))      # south-east corner: east window and the glass wall to Ryan's office
for k in GUESTS:
    ea.destroy_actor(by[k])
    L.append(f"removed {k}")

# waiting sofa: a copy of a lounge sofa (black leather), back to the east window, facing the room (front is local +Y)
src = sorted([a for a in every if a.get_actor_label().endswith("kt.furn.sofa.lounge")], key=lambda a: a.get_actor_label())[0]
b = src.static_mesh_component.static_mesh.get_bounding_box()
depth_back = -b.min.y                                   # origin to the back edge, sofa-local
yaw = 90.0                                              # local +Y -> world -X
sofa_loc = unreal.Vector(1484.0 - depth_back, 400.0, 0.0)
sofa = ea.duplicate_actor(src)
sofa.set_actor_location_and_rotation(sofa_loc, unreal.Rotator(0.0, 0.0, yaw), False, False)
sofa.set_actor_label("furn_300_kt.furn.sofa.lounge")
sofa.set_folder_path(src.get_folder_path())
L.append(f"sofa from {src.get_actor_label()} bbox x {b.min.x:.0f}..{b.max.x:.0f} y {b.min.y:.0f}..{b.max.y:.0f} at {sofa_loc.x:.0f},{sofa_loc.y:.0f}")

# its cushions: copy the source sofa's cushions, same place relative to the sofa
inv = src.get_actor_transform()
n = 0
for a in every:
    if a.get_actor_label().startswith("cushion_") and a.get_actor_location().distance(src.get_actor_location()) < 150:
        rel = ml.make_relative_transform(a.get_actor_transform(), inv)
        world = ml.compose_transforms(rel, sofa.get_actor_transform())
        c = ea.duplicate_actor(a)
        c.set_actor_transform(world, False, False)
        c.set_actor_label(f"cushion_taylor_{n}")
        n += 1
L.append(f"cushions copied: {n}")

# side table at the sofa's south end, matching the one by the bookshelf
tsrc = by["furn_218_kt.furn.table.side"]
half_len = max(abs(b.min.x), abs(b.max.x))
t = ea.duplicate_actor(tsrc)
t.set_actor_location(unreal.Vector(1484.0 - 30.0, 400.0 + half_len + 32.0, 0.0), False, False)
t.set_actor_label("furn_301_kt.furn.table.side")
L.append(f"side table at {t.get_actor_location().x:.0f},{t.get_actor_location().y:.0f}")

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
L.append("saved")
open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
