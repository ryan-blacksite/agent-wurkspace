"""cleanup3_fix_4: sunken promenade houses in the north-east bay, and the water-taxi stop buried in the east shore

Ryan (Dec 15): "floating pads in the water" (the villa and garden pads he saw in the water) ... remove junk level
actors that cannot be snapped onto ground or connected to a road.

1. Old promenade pieces (promx_ houses, cars, bins, planters, garden stones and hedges) at the north-east bay shore,
   x 27000..36500, y 34800..42600, still stand at the old sea-floor height (-4800..-3690) after the shore was
   regraded: house roofs level with the water, cars and garden pads under it or under the new ground. The street
   they stood on is gone, and the new shore already has its own houses, so they cannot be raised into place.
   Removed: every promx_house / car / bin / planter / garden piece in that rectangle whose top is below -3680
   (water is at -3750), and any promx_house there buried 3 m or more in the ground. Promenade pieces on the
   new ground are not touched.
2. The fourth water-taxi stop (pwtx_, x 41340..43890, y 19860..22260, about 535 pieces) lies 1 to 2.8 m under the
   regraded east shore with only canopies and lamp tops sticking out. A dock cannot be put on dry ground, so every
   pwtx_ piece inside that box is removed, but only if the ground there is measured above the dock deck when the
   script runs. The other three stops are not touched.

Pieces are chosen by label family and position when the script runs, each one logged (label, class, x, y, z) and
added to the undo list. Safe to re-run. Nothing is saved.

Run in the editor (directly, not through run_batch.ps1):
    py "Scripts/cleanup3_fix_4.py"
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else \
    "C:/Projects/wurkit/bridget/agent-wurkspace/unreal/Scripts"
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import cleanup2_lib as L2
import cleanup3_lib as L

importlib.reload(L2)
importlib.reload(L)

PROM_RECT = (27000.0, 36500.0, 34800.0, 42600.0)
PROM_FAMILIES = ("promx_house", "promx_car", "promx_bin", "promx_planter", "promx_garden")
PROM_TOP = -3680.0
TAXI_RECT = (41280.0, 43950.0, 19800.0, 22320.0)
TAXI_DECK = -3705.0


def body(fix):
    def sunken(label, e):
        if e[3] < PROM_TOP:
            return True
        if label.startswith("promx_house"):
            g = fix.ground_z(e[0], e[1], e[3] + 3000.0)
            return g is not None and g - e[2] >= 300.0
        return False

    fix.remove_region("promenade", PROM_FAMILIES, PROM_RECT,
                      "old promenade piece left at sea-floor height, in the water or under the regraded shore",
                      pred=sunken)

    high = 0
    n = 0
    for ix in range(5):
        for iy in range(5):
            x = TAXI_RECT[0] + 150.0 + (TAXI_RECT[1] - TAXI_RECT[0] - 300.0) * ix / 4.0
            y = TAXI_RECT[2] + 150.0 + (TAXI_RECT[3] - TAXI_RECT[2] - 300.0) * iy / 4.0
            g = fix.ground_z(x, y, 3000.0)
            n += 1
            if g is not None and g > TAXI_DECK + 15.0:
                high += 1
    if high >= 20:
        fix.remove_region("taxi stop 4", ("pwtx_",), TAXI_RECT,
                          "water-taxi stop buried in the regraded east shore (ground above its deck at %d of %d "
                          "points)" % (high, n))
    else:
        fix.log("  taxi stop 4: the ground is above the deck at only %d of %d points: left alone, needs a look" % (
            high, n))
        fix.skipped += 1


L.run(L.Fix("cleanup3_fix_4", os.path.join(HERE, "cleanup3_fix_4.txt"), "cl3f4_"), body)
