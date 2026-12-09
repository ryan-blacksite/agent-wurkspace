"""Tower step 1: the main floor becomes floor 10 (Ryan, Dec 8: "We need to move the main floor up to the tenth floor
and build the building").

Rather than lift the ~1,270 floor actors 9 storeys, this drops the world under them: the landscape, the height fog
and the sky atmosphere's ground go down 9 x 320 cm. The main floor stays at z 0, so every floor1_*.py script and
layout/floor1.json keep working as they are. Floor n sits at z -(10 - n) * 320; the ground floor (1) is at -2880.

Also removes what only existed because the ground used to sit at the floor-10 level:
- stairs_ground_patch (the LandscapeCircleHeightPatch that dug the stair hole into the ground, #84);
- stairs_down_wall_w_low (the wall that hid that dug-out ground's slope under the mid landing).

Dec 9: storeys are 380 cm and the lobby is two storeys tall (tower_levels.py), so the ground goes to zf(1), -3800.
The drop is now to a target: the world moves by whatever is left between where the landscape is and where it should be.

Run inside the editor with WurkitOffice open:  py "Scripts/tower_drop_ground.py"
Safe to run again: it moves nothing once the landscape is at its target.
"""
import importlib
import os
import sys

import unreal

sys.path.insert(0, os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts"))
import tower_levels as TL  # noqa: E402
importlib.reload(TL)

OLD_LAND_Z = 100.0           # the landscape's actor z before any drop (the ground was at the main floor)
TARGET_LAND_Z = OLD_LAND_Z + TL.GROUND

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
L = []
touched = []


DROP = 0.0


def down(a):
    a.modify()
    p = a.get_actor_location()
    a.set_actor_location(unreal.Vector(p.x, p.y, p.z - DROP), False, False)
    touched.append(a)


def run():
    every = ea.get_all_level_actors()
    for label in ("stairs_ground_patch", "stairs_down_wall_w_low"):
        for a in [a for a in every if a.get_actor_label() == label]:
            ea.destroy_actor(a)
            L.append(f"removed {label}")
    every = ea.get_all_level_actors()
    global DROP
    land = next(a for a in every if isinstance(a, unreal.Landscape))
    DROP = land.get_actor_location().z - TARGET_LAND_Z
    if abs(DROP) < 1:
        L.append(f"world already at its target (landscape z {land.get_actor_location().z:.0f})")
        return
    proxies = [a for a in every if isinstance(a, unreal.LandscapeStreamingProxy)]
    down(land)
    for p in proxies:
        down(p)
    for a in every:
        if isinstance(a, unreal.ExponentialHeightFog):
            down(a)
        elif isinstance(a, unreal.SkyAtmosphere):
            a.modify()
            c = a.get_component_by_class(unreal.SkyAtmosphereComponent)
            c.set_editor_property("transform_mode", unreal.SkyAtmosphereTransformMode.PLANET_TOP_AT_COMPONENT_TRANSFORM)
            down(a)
        elif isinstance(a, unreal.PlayerStart) and a.get_actor_location().z < -1000:
            down(a)
    L.append(f"dropped landscape + {len(proxies)} proxies, fog and sky by {DROP:.0f}")


def save():
    pkgs, seen = [], set()
    for a in touched:
        n = a.get_outermost().get_name()
        if n not in seen:
            seen.add(n)
            pkgs.append(a.get_outermost())
    for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        if p.get_name() not in seen:
            seen.add(p.get_name())
            pkgs.append(p)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages(pkgs, True) if pkgs else True
    L.append(f"saved {len(pkgs)}: {ok}")


def check():
    hits = []
    for x, y in ((-3000, 0), (0, -3000), (6000, 6000), (-1200, 250)):
        h = unreal.SystemLibrary.line_trace_single(unreal.EditorLevelLibrary.get_editor_world(), unreal.Vector(x, y, -1000),
                                                   unreal.Vector(x, y, -8000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, [], unreal.DrawDebugTrace.NONE, True)
        hits.append(f"({x},{y}) {h.to_tuple()[4].z:.0f}" if h else f"({x},{y}) none")
    L.append("ground at " + ", ".join(hits))


try:
    run()
    save()
    check()
except Exception as e:   # noqa: BLE001 - report into the log the MCP reads
    L.append(f"FAILED: {e}")
unreal.log("MCPDROP " + " | ".join(L))
