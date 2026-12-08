"""Floor 1, run once (2026-12-07): the nook couch goes back to the window (Ryan changed his mind on two couches).
Removes the second couch added by floor1_nook_couches.py and its cushions, then moves the original nook couch,
with its cushions, into that spot: back to the east window, facing the room."""
import unreal

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ml = unreal.MathLibrary
every = ea.get_all_level_actors()
by = {a.get_actor_label(): a for a in every}
L = []

SOFA, TWIN = "furn_290_kt.furn.sofa.lounge", "furn_302_kt.furn.sofa.lounge"
if TWIN not in by:
    raise RuntimeError("nook_window_couch: second couch not found (already done?), nothing changed")
src, twin = by[SOFA], by[TWIN]
target = twin.get_actor_transform()
cushions = [c for c in every if c.get_actor_label().startswith("cushion_") and not c.get_actor_label().startswith("cushion_nook_")
            and c.get_actor_location().distance(src.get_actor_location()) < 150]

for a in every:
    if a.get_actor_label().startswith("cushion_nook_"):
        L.append("removed " + a.get_actor_label())
        ea.destroy_actor(a)
ea.destroy_actor(twin)
L.append("removed " + TWIN)

old = src.get_actor_transform()
for c in cushions:
    rel = ml.make_relative_transform(c.get_actor_transform(), old)
    c.modify()
    c.set_actor_transform(ml.compose_transforms(rel, target), False, False)
src.modify()
src.set_actor_transform(target, False, False)
p = src.get_actor_location()
L.append(f"moved {SOFA} and {len(cushions)} cushions to {p.x:.0f},{p.y:.0f} yaw {src.get_actor_rotation().yaw:.0f}")

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
L.append("saved")
unreal.log("nook_window_couch: " + " | ".join(L))
