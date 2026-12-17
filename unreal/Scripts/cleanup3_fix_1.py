"""cleanup3_fix_1: the coast houses and vehicles cleanup2 had to leave hanging

Ryan (Dec 15): remove junk level actors that cannot be snapped onto ground or connected to a road.

Left over from cleanup2_fix_1 and cleanup2_fix_2 (see their logs):
- Coast house F47b (-46119, 17243) was skipped only because its neighbour's new plinth was under one corner. It is
  lowered onto the ground like the others, with its own plinth (cl3f1_F47b_plinth).
- Coast houses F57 (-52651, 16601) and F121 (-46694, 11642) hang over the new street grid (a sidewalk and a street
  crossing). Lowering them would put a house on a road, so those two house pieces are removed.
- 11 vehx vehicles (cars, a bus, a motorbike) hang 6 to 15 m in the air directly over another parked car. There is no
  free road under them, so every part of each is removed. Two more (F156, F160) are inside the walkway loop blocks
  and are left for the twin-tower job.

Touches only the pieces listed in cleanup3_data.py (HOUSE_LOWER, HOUSE_REMOVE, VEHICLES), each found again at the x, y
and height the survey saw, plus its own cl3f1_ plinth. Removals are logged with label, class and position, and added
to the undo list. Safe to re-run. Nothing is saved.
NOTE: removing a house piece renumbers the pieces after it in bay_coast_coast_house_a / _b, so do not re-run
cleanup2_fix_1.py after this (it would skip those houses and drop their plinths).

Run in the editor (directly, not through run_batch.ps1):
    py "Scripts/cleanup3_fix_1.py"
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
import cleanup3_data as D

importlib.reload(L2)
importlib.reload(L)
importlib.reload(D)

OWN = "cl3f1_"


def body(fix):
    fix.clear_own()
    # the neighbour's plinth and the other cleanup2 plinths are not "something in the way"
    for label in fix.by_label:
        if label.startswith("cl2f1_"):
            fix.see_through.add(label)
    for uid, label, cname, x, y in D.HOUSE_LOWER:
        a = fix.actor(label)
        c = fix.comp(a, cname) if a is not None else None
        i = fix.find(c, x, y) if c is not None else -1
        if i < 0:
            fix.log("  %s: no house piece at %d, %d: left alone" % (uid, x, y))
            fix.skipped += 1
            continue
        fix.settle_on_terrain(uid, [(label, cname, i, x, y)], rest="low",
                              plinth_material="/Game/City/Plazas/M_PLZ_Concrete", max_drop=3000.0)
    for uid, pieces in D.HOUSE_REMOVE:
        fix.remove_pieces(uid, pieces, "coast house hanging over a street, cannot be put down")
    for uid, pieces in D.VEHICLES:
        fix.remove_pieces(uid, pieces, "vehicle hanging in the air over another car")


L.run(L.Fix("cleanup3_fix_1", os.path.join(HERE, "cleanup3_fix_1.txt"), OWN), body)
