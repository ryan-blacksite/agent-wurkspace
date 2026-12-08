"""Floor 1, run once (2026-12-07): two facing couches in the main nook by Taylor's office.
The nook couch keeps its direction (facing the east window) and moves 61 cm back toward the front of the
building (west); a matching couch goes with its back to the window, facing it; the side table moves to the middle."""
import unreal

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ml = unreal.MathLibrary
every = ea.get_all_level_actors()
by = {a.get_actor_label(): a for a in every}
L = []

SOFA, TABLE = "furn_290_kt.furn.sofa.lounge", "furn_291_kt.furn.table.side"
ON_TABLE = ["furn_292_kt.decor.plant.small", "prop_31_table"]
WINDOW_FACE = 1484.0          # inside face of the east window
BACK = unreal.Vector(-61.0, 0.0, 0.0)
if "furn_302_kt.furn.sofa.lounge" in by:
    raise RuntimeError("nook_couches: already done (furn_302 exists), nothing changed")
missing = [k for k in [SOFA, TABLE] + ON_TABLE if k not in by]
if missing:
    raise RuntimeError("nook_couches: missing " + ", ".join(missing))

src = by[SOFA]
if abs(src.get_actor_rotation().yaw + 90.0) > 1.0:
    raise RuntimeError("nook_couches: nook couch is not facing the window any more, stopping")
cushions = [c for c in every if c.get_actor_label().startswith("cushion_")
            and c.get_actor_location().distance(src.get_actor_location()) < 150]
b = src.static_mesh_component.static_mesh.get_bounding_box()


def move(a, delta):
    a.modify()
    a.set_actor_location(a.get_actor_location() + delta, False, False)


# 1. the nook couch and its cushions slide back
for a in [src] + cushions:
    move(a, BACK)
L.append(f"moved {SOFA} and {len(cushions)} cushions to x {src.get_actor_location().x:.0f}")

# 2. a matching couch, back to the window, facing west (local front +Y -> world -X)
old_tf = src.get_actor_transform()
twin = ea.duplicate_actor(src)
twin.set_actor_location_and_rotation(unreal.Vector(WINDOW_FACE + b.min.y, src.get_actor_location().y, 0.0),
                                     unreal.Rotator(0.0, 0.0, 90.0), False, False)
twin.set_actor_label("furn_302_kt.furn.sofa.lounge")
for i, c in enumerate(cushions):
    rel = ml.make_relative_transform(c.get_actor_transform(), old_tf)
    d = ea.duplicate_actor(c)
    d.set_actor_transform(ml.compose_transforms(rel, twin.get_actor_transform()), False, False)
    d.set_actor_label(f"cushion_nook_{i}")
L.append(f"added furn_302 at {twin.get_actor_location().x:.0f},{twin.get_actor_location().y:.0f} with {len(cushions)} cushions")

# 3. side table (and the plant and bowl on it) to the middle of the gap
front_a = src.get_actor_location().x + b.max.y
front_b = twin.get_actor_location().x - b.max.y
t = by[TABLE]
dx = (front_a + front_b) / 2.0 - t.get_actor_location().x
for a in [t] + [by[k] for k in ON_TABLE]:
    move(a, unreal.Vector(dx, 0.0, 0.0))
L.append(f"couch fronts at x {front_a:.0f} and {front_b:.0f}; table centred at {t.get_actor_location().x:.0f}")

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
L.append("saved")
unreal.log("nook_couches: " + " | ".join(L))
