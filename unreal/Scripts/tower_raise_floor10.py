"""Raise floor 10's ceiling by 60 cm (Ryan, Dec 9: "Raise the ceiling on every floor by about 2 feet").

Floor 10 (the main floor) was built by layout/build_floor.py and ~30 floor1_*.py scripts, all with 3.2 m walls. Rather
than rebuild it, this edits the live level once, inside the tower footprint above the floor:
- anything that starts at 280 cm or higher (glass heads, Taylor's and the CEO office ceilings, the roof stair housing)
  moves up 60 cm;
- anything that reaches 300 cm but starts lower (walls, glass, curtain wall, slat walls, built-ins, transoms) keeps its
  bottom and grows 60 cm taller;
- every light at 240 cm or higher moves up 60 cm;
- the elevator front (SM_elevator_front, with the door opening in it) is not stretched; tower_elevator.py adds a band
  over it instead.
The tower's own actors (tower_*, lift_*, f9_*, ext_*, lobby_*, stairs_down_*, stairs_f9_*) are left for their scripts
to rebuild, and floor1_stairs_floor9.py remakes the up flights for the taller storey.

Run once, before the other tower scripts:  py "Scripts/tower_raise_floor10.py"
It checks wall_solid_stairwell_header first: if its top is already at 380 it does nothing.
Note: re-running an older floor1_*.py script afterwards rebuilds its pieces at the old 3.2 m height.
"""
import unreal

RAISE = 60.0
OLD_TOP = 320.0
SKIP = ("tower_", "lift_", "f9_", "ext_", "lobby_", "stairs_down_", "stairs_f9_")
KEEP = ("elevator",)              # not stretched (an opening in the mesh)
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
L = []
touched = []


def inside(x, y):
    return abs(x) < 1600 and abs(y) < 1450


def move(a, dz):
    a.modify()
    p = a.get_actor_location()
    a.set_actor_location(unreal.Vector(p.x, p.y, p.z + dz), False, False)
    touched.append(a)


def stretch(a, z0, z1):
    """Grow a static mesh actor so its bounds run z0 .. z1 + RAISE, bottom kept."""
    a.modify()
    s = a.get_actor_scale3d()
    p = a.get_actor_location()
    k = (z1 - z0 + RAISE) / (z1 - z0)
    rot = a.get_actor_rotation()
    if abs(rot.pitch) > 1 or abs(rot.roll) > 1:
        raise RuntimeError(f"{a.get_actor_label()} is tilted; stretch would shear it")
    a.set_actor_scale3d(unreal.Vector(s.x, s.y, s.z * k))
    # the pivot's height above the bottom scales with the mesh
    a.set_actor_location(unreal.Vector(p.x, p.y, z0 + (p.z - z0) * k), False, False)
    touched.append(a)


def run():
    every = ea.get_all_level_actors()
    by = {a.get_actor_label(): a for a in every}
    mark = by.get("wall_solid_stairwell_header")
    if mark is None:
        raise RuntimeError("wall_solid_stairwell_header missing: is Floor1 open?")
    o, e = mark.get_actor_bounds(False)
    if o.z + e.z > OLD_TOP + RAISE / 2:
        L.append(f"already raised (stairwell header top {o.z + e.z:.0f})")
        return
    moved = stretched = lit = 0
    skipped = []
    for a in every:
        lab = a.get_actor_label()
        if lab.startswith(SKIP):
            continue
        if isinstance(a, unreal.Light):
            p = a.get_actor_location()
            if inside(p.x, p.y) and 240 <= p.z < 1500:
                move(a, RAISE)
                lit += 1
            continue
        if not isinstance(a, unreal.StaticMeshActor):
            o, e = a.get_actor_bounds(False)
            if inside(o.x, o.y) and e.x < 1600 and o.z + e.z >= 300 and o.z - e.z > -40 and o.z - e.z < 1500:
                skipped.append(f"{lab}:{type(a).__name__}")
            continue
        o, e = a.get_actor_bounds(False)
        if not inside(o.x, o.y) or e.x > 1600 or e.y > 1500:
            continue
        z0, z1 = o.z - e.z, o.z + e.z
        if z0 < -40 or z0 > 1500:
            continue
        if z0 >= 280:
            move(a, RAISE)
            moved += 1
        elif z1 >= 300:
            if lab in KEEP:
                continue
            stretch(a, z0, z1)
            stretched += 1
    L.append(f"moved {moved}, stretched {stretched}, lights {lit}")
    if skipped:
        L.append(f"left alone (not meshes): {skipped}")
    save()


def save():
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
unreal.log("MCPRAISE " + " | ".join(L))
