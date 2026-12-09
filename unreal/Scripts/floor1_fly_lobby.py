"""Hang the FLY logo in Reception, behind the front desk (Ryan's pick, after it came off his office wall).

Reception opens straight onto the hall behind the desk, so the logo goes on a slim, freestanding matte-black wall
standing just behind the receptionist's chair, facing the entrance. It reuses the parked brand_FLY_0 pieces (the
official logo from unreal/SourceArt/Branding, see the README there): the black panel becomes the feature wall and the
logo plane turns to face west. A warm spotlight from above picks it out. Safe to run again.
Heights updated Dec 9 for the 3.8 m storeys (walls to 380, ceiling items and lights +25).
Dec 9: floor1_reception_flip.py turns the whole desk around to face the hall and moves this wall to x -1212 on the
reception side. Run that script after this one.
"""
import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
L = []

WALL_X = -1078.0          # wall centre; the chair reaches x -1092, the hall starts at -1060
Y0, Z_TOP, T = -195.0, 270.0, 10.0
WIDTH = 250.0
LIGHT_SHIFT = 25.0        # Dec 9 height change (tower_levels.py): lights at 240+ moved up this much

panel, logo = acts.get("brand_FLY_0_panel"), acts.get("brand_FLY_0_logo")
if not panel or not logo:
    raise RuntimeError("brand_FLY_0 pieces not found")

panel.set_actor_location(unreal.Vector(WALL_X, Y0, Z_TOP / 2), False, False)
panel.set_actor_rotation(unreal.Rotator(0, 0, 0), False)
panel.set_actor_scale3d(unreal.Vector(T / 100.0, WIDTH / 100.0, Z_TOP / 100.0))

# The logo faced east (+X) on Ryan's west wall at yaw -90; turning it 180 makes it face west, toward the entrance.
r = logo.get_actor_rotation()
logo.set_actor_rotation(unreal.Rotator(roll=r.roll, pitch=r.pitch, yaw=90.0), False)
logo.set_actor_location(unreal.Vector(WALL_X - T / 2 - 0.6, Y0, 192.0), False, False)   # clears the desk monitor

for a in (panel, logo):
    a.set_actor_hidden_in_game(False)
    a.set_is_temporarily_hidden_in_editor(False)
    a.set_folder_path("Floor1/Branding")

old = acts.get("fly_lobby_spot")
if old:
    eas.destroy_actor(old)
spot = eas.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(WALL_X - 150.0, Y0, 300.0 + LIGHT_SHIFT),
                                  unreal.Rotator(0, -50, 0))
spot.set_actor_label("fly_lobby_spot")
spot.set_folder_path("Floor1/Branding")
c = spot.spot_light_component
c.set_intensity(18.0)
c.set_intensity_units(unreal.LightUnits.CANDELAS)
c.set_light_color(unreal.LinearColor(1.0, 0.86, 0.7, 1.0))
c.set_editor_property("outer_cone_angle", 34.0)
c.set_editor_property("inner_cone_angle", 18.0)
c.set_editor_property("attenuation_radius", 600.0)

lr = logo.get_actor_rotation()
L.append("logo rot p%.0f y%.0f r%.0f" % (lr.pitch, lr.yaw, lr.roll))
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
unreal.log("MCPFLYLOBBY " + " | ".join(L) + " | saved")
