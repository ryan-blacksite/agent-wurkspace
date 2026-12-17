"""cleanup3_fix_5: traffic buried in the hill north-west of downtown

Ryan (Dec 15): half-sunk props ... remove junk level actors that cannot be snapped onto ground or connected to a road.

The streets at the north-west corner of the downtown grid (x -51100..-36500, y 21000..25100, and a few spots further
south) run into the hill that was kept (Jobs/CLEANUP_NOTES.md). The trafx_ cars and street lamps on them are up to
10.8 m inside the hill: roofs and lamp heads stick out of the slope. There is no street to put them on, so the ones
1.5 m or more under are removed (the 21 cars only 0.6 to 1.1 m under are left: that is a grading fix, not junk).
At each of the 17 car spots and 5 lamp spots listed (cleanup3_data.py: BURIED_CARS, BURIED_LAMPS),
every trafx_ car part within 2.6 m whose bottom is measured 50 cm or more under the ground when the script runs, and
every part of a street lamp whose pole is 1 m or more under the ground. Cars and lamps standing on open street are
not touched, and nothing inside the walkway loop blocks is.

Each removal is logged (label, class, x, y, z) and added to the undo list. Safe to re-run. Nothing is saved.

Run in the editor (directly, not through run_batch.ps1):
    py "Scripts/cleanup3_fix_5.py"
"""
import importlib
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else \
    "C:/Projects/wurkit/bridget/agent-wurkspace/unreal/Scripts"
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import cleanup2_lib as L2
import cleanup3_lib as L
import cleanup3_data as D

importlib.reload(L2)
importlib.reload(L)
importlib.reload(D)

CAR_PART = re.compile(r"^trafx_(trim|body|glass|tyre|rim|head|tail|plate|badge)(_|$)")
CAR_R = 260.0
LAMP_R = 200.0


def near(spots, x, y, r):
    for sx, sy in spots:
        if abs(sx - x) <= r and abs(sy - y) <= r and math.hypot(sx - x, sy - y) <= r:
            return (sx, sy)
    return None


def body(fix):
    # lamps: which of the listed poles are really in the ground
    dead = []
    a = fix.actor("trafx_lamp_pole")
    if a is not None:
        for c in fix.ism_comps(a) or []:
            for e in fix.boxes(c):
                if e is None:
                    continue
                s = near(D.BURIED_LAMPS, e[0], e[1], 40.0)
                if s is None:
                    continue
                g = fix.ground_z(e[0], e[1], e[3] + 3000.0)
                if g is not None and g - e[2] >= 100.0:
                    dead.append(s)
                else:
                    fix.log("  lamp at %d, %d: pole is not in the ground any more: left alone" % s)
    n_car = n_lamp = 0
    for label, lst in fix.by_label.items():
        is_car = bool(CAR_PART.match(label))
        is_lamp = label.startswith("trafx_lamp_")
        if not is_car and not is_lamp:
            continue
        for a in lst:
            for c in fix.ism_comps(a) or []:
                for i, e in enumerate(fix.boxes(c)):
                    if e is None:
                        continue
                    if is_lamp:
                        s = near(dead, e[0], e[1], LAMP_R)
                        if s is not None and fix.plan_instance(a, c, i, "street lamp at %d, %d buried in the hill" % s):
                            n_lamp += 1
                        continue
                    s = near(D.BURIED_CARS, e[0], e[1], CAR_R)
                    if s is None:
                        continue
                    g = fix.ground_z(e[0], e[1], e[3] + 3000.0)
                    if g is None or g - e[2] < 50.0:
                        continue
                    if fix.plan_instance(a, c, i, "car at %d, %d buried %.0f cm in the hill" % (s[0], s[1], g - e[2])):
                        n_car += 1
    fix.log("  buried traffic: %d car parts and %d lamp parts to remove (%d of %d lamps still buried)" % (
        n_car, n_lamp, len(dead), len(D.BURIED_LAMPS)))


L.run(L.Fix("cleanup3_fix_5", os.path.join(HERE, "cleanup3_fix_5.txt"), "cl3f5_"), body)
