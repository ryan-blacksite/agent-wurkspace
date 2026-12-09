"""Set prop_13_desk (green glass dish) on the CEO hearth ledge in front of the black vase:
centre (658, 940), bottom on the hearth top z 40 (the vase stands at the same height).
The built-in's collision is one box, so a trace can't find the ledge; 40 comes from the
build script (HEARTH = 0.40) and matches the vase. Saves only this actor."""
import unreal, os
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
a = [x for x in eas.get_all_level_actors() if x.get_actor_label()=="prop_13_desk"][0]
X, Y, BOT = 658.0, 940.0, 40.0
o,e = a.get_actor_bounds(False)
p = a.get_actor_location()
a.modify()
a.set_actor_location(unreal.Vector(p.x+(X-o.x), p.y+(Y-o.y), p.z+(BOT-(o.z-e.z))), False, False)
ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package()], False)
o2,e2=a.get_actor_bounds(False)
msg="MCPDISH2 c=(%.1f,%.1f) x=%.1f..%.1f bot=%.2f saved=%s"%(o2.x,o2.y,o2.x-e2.x,o2.x+e2.x,o2.z-e2.z,ok)
unreal.log(msg); open(os.path.join(os.path.dirname(__file__),"dish_fix2.txt"),"w").write(msg)
