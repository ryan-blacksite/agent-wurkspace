"""Give floor 10 (the main floor) the same ceiling as floors 1-9 (Ryan, Dec 9: "make sure floor 10 has the new taller
ceiling like the other floors" and "put a proper roof on the building above it").

tower_raise_floor10.py lifted floor 10's ceiling pieces and lights 60 cm, to the top of its new 380 cm walls. Floors 1-9
have their ceiling 345 cm up, under a 35 cm slab, and tower_roof.py now puts the same slab (the roof) over floor 10. So
this moves floor 10's ceiling-hung pieces and high lights back down 35 cm, under the new ceiling (net +25 on the old
3.2 m floor):
- static meshes inside the footprint that start at 340 or higher and end by 400 (the CEO and Taylor room ceilings and
  their downlight panels, the glass wall heads) move down 35;
- lights inside the footprint at 300 or higher (all the ones the raise lifted) move down 35.
Walls, glass and slats keep their 380 tops; they run up into the roof slab. The tower's own actors and the rooftop stair
housing (stairs_*) are not touched: the roof deck stays at 380.

Run once, after tower_raise_floor10.py:   py "Scripts/tower_floor10_ceiling.py"
It checks ceoo_ceiling first: if its top is already under 350 it does nothing.
"""
import unreal

DROP = 35.0
SKIP = ("tower_", "lift_", "f9_", "ext_", "lobby_", "roof_", "stairs_")
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
L = []
touched = []


def inside(x, y):
    return abs(x) < 1600 and abs(y) < 1450


def move(a):
    a.modify()
    p = a.get_actor_location()
    a.set_actor_location(unreal.Vector(p.x, p.y, p.z - DROP), False, False)
    touched.append(a)


def run():
    every = ea.get_all_level_actors()
    mark = next((a for a in every if a.get_actor_label() == "ceoo_ceiling"), None)
    if mark is None:
        raise RuntimeError("ceoo_ceiling missing: is Floor1 open?")
    o, e = mark.get_actor_bounds(False)
    if o.z + e.z < 350:
        L.append(f"already done (ceoo_ceiling top {o.z + e.z:.0f})")
        return
    meshes, lights, names = 0, 0, []
    for a in every:
        lab = a.get_actor_label()
        if lab.startswith(SKIP) or str(a.get_folder_path()).startswith("Floor1/Parked"):
            continue
        if isinstance(a, unreal.Light):
            p = a.get_actor_location()
            if inside(p.x, p.y) and 300 <= p.z < 700:
                move(a)
                lights += 1
            continue
        if not isinstance(a, unreal.StaticMeshActor):
            continue
        o, e = a.get_actor_bounds(False)
        if not inside(o.x, o.y) or e.x > 1600 or e.y > 1500:
            continue
        z0, z1 = o.z - e.z, o.z + e.z
        if z0 >= 340 and z1 <= 400:
            move(a)
            meshes += 1
            names.append(lab)
    L.append(f"meshes {meshes}, lights {lights}")
    L.append("meshes: " + ", ".join(sorted(names)[:80]))
    pkgs, seen = [], set()
    for a in touched:
        n = a.get_outermost().get_name()
        if n not in seen:
            seen.add(n)
            pkgs.append(a.get_outermost())
    ok = unreal.EditorLoadingAndSavingUtils.save_packages(pkgs, True) if pkgs else True
    L.append(f"saved {len(pkgs)}: {ok}")


try:
    run()
except Exception as ex:   # noqa: BLE001 - report into the log the MCP reads
    import traceback
    L.append(f"FAILED: {ex} {traceback.format_exc()[-500:]}")
unreal.log("MCPCEIL10 " + " | ".join(L))
