"""cleanup3_fix_6: built pieces stranded on bare hillside with no road

Ryan (Dec 15): "pieces stranded on bare hillsides with no road to them" ... remove junk level actors that cannot be
snapped onto ground or connected to a road.

Seven built groups stand on unbuilt hillside 107 to 168 m from the nearest road piece, and 21 to 70 m above or below
it (slopes of 15 to 60 %), so a road or path to them would be a staircase up a bare hill:
  R0  cmpx_ beer garden with the prmnx_ stalls on it    x -74230..-69430, y  99600..104400   1,200 pieces
  R1  lakx_ parking garage and its cars                 x -49480..-46180, y 100350..103650   1,630 pieces
  R2  hlkx_ bar                                         x -32660..-31410, y 101670..103670
  R3  hlkx_ bar                                         x  -8660..-7410,  y 101860..103470
  R4  hlkx_ bar                                         x -20660..-19410, y 101860..103470
  R5  hlkx_ bar                                         x -36630..-35020, y 105230..106480
  R7  musl_ cafe                                        x  74720..75750,  y -68950..-68050
Each group is removed: every piece of the listed label families (cleanup3_data.py: STRANDED) whose centre is inside
the group's box as the survey saw it (grown 1 m), with its lights and plants. The same families' pieces anywhere
else (the other hlkx_ bars, lakx_, musl_, cmpx_ sites) are not touched.

This is the one cleanup3 script that takes out whole venues. If you would rather give one a road, drop its line
from STRANDED before running. Each removal is logged (label, class, x, y, z) and added to the undo list. Safe to
re-run. Nothing is saved.

Run in the editor (directly, not through run_batch.ps1):
    py "Scripts/cleanup3_fix_6.py"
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


def body(fix):
    for uid, prefixes, box in D.STRANDED:
        rect = (box[0] - 100.0, box[1] + 100.0, box[2] - 100.0, box[3] + 100.0)
        z0 = box[4] - 800.0
        z1 = box[5] + 2000.0
        fix.remove_region(uid, tuple(prefixes), rect, "stranded on bare hillside, no road within 80 m",
                          pred=lambda label, e, _a=z0, _b=z1: _a <= e[2] <= _b)


L.run(L.Fix("cleanup3_fix_6", os.path.join(HERE, "cleanup3_fix_6.txt"), "cl3f6_"), body)
