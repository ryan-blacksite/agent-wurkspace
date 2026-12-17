"""twin_shots: READ-ONLY. Moves the editor viewport camera over the twin-tower candidate lots and takes shots.

Top-down over blocks B-N1 and B-S1 (the two lots either side of the AXIS boulevard, inside the Meridian Belt
walkway loop, beside the supertall on C-N1), both together, the whole downtown grid, and three obliques.
Shots go to C:/Projects/wurkit/_runner/cleanup_shots/twin_*.png; twin_shots_done.txt is written at the end.
Same tick-callback pattern as _runner/lots_shots.py.   Run:  py "Scripts/twin_shots.py"
"""
import os

import unreal

D = "C:/Projects/wurkit/_runner/cleanup_shots"
os.makedirs(D, exist_ok=True)
# (name, camera location, pitch, yaw)
SH = [
    ("twin_downtown_wide", (-30000, 0, 52000), -90, 0),
    ("twin_both_lots", (-23830, 0, 11000), -90, 0),
    ("twin_lot_BN1", (-23830, 6000, 3500), -90, 0),
    ("twin_lot_BS1", (-23830, -6000, 3500), -90, 0),
    ("twin_axis_from_east", (-13500, 0, -300), -14, 180),
    ("twin_from_southeast", (-9000, -16000, 9000), -24, 146),
    ("twin_belt_junction", (-16200, -1700, -1500), -16, 160),
    ("twin_from_west_low", (-30500, 0, -3200), 4, 0),
]
st = {"i": 0, "w": 600}


def tick(dt):
    if st["w"] > 0:
        st["w"] -= 1
        return
    i = st["i"]
    if i >= 2 * len(SH):
        unreal.unregister_slate_post_tick_callback(h)
        with open(D + "/twin_shots_done.txt", "w") as f:
            f.write("done")
        return
    n, loc, p, yw = SH[i // 2]
    if i % 2 == 0:
        unreal.EditorLevelLibrary.set_level_viewport_camera_info(
            unreal.Vector(*loc), unreal.Rotator(roll=0, pitch=p, yaw=yw))
    else:
        unreal.SystemLibrary.execute_console_command(None, "HighResShot 1600x900 filename=%s/%s.png" % (D, n))
    st["i"] += 1
    st["w"] = 240


h = unreal.register_slate_post_tick_callback(tick)
