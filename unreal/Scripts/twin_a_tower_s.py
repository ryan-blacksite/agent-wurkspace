"""twin_a_tower_s: tower 2 of Ryan's twin towers, on the south lot (block B-S1), built by twin_tower.build().

Ryan (Dec 15, in words): "two tall rectangular towers, one per lot ... black steel frame, dark blue-black glass,
strong vertical mullion grid, recessed balconies on every apartment floor, warm interior light, flat roofs ...
Towers rise 40+ floors (taller than neighbours); the top 2-3 floors are a glassy lit rooftop lounge."

Builds the shoulder (storeys 15-17) and the tower (storeys 18-68, 258 m) on the south podium: see twin_tower.py.
Label prefix TWIN_TWS_, folder City/Twin/TowerS. On start it destroys only TWIN_TWS_ actors. Run after
twin_a_podium.py (which makes the materials). Nothing is saved.

Run:  py "Scripts/twin_a_tower_s.py"     Log: twin_a_tower_s.txt
"""
import importlib
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import twin_kit as K  # noqa: E402
importlib.reload(K)
import twin_tower as T  # noqa: E402
importlib.reload(T)

P = K.ROOT + "TWS_"


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    K.materials()
    K.destroy_own(P)
    b = K.Batch(P, "TowerS")
    T.build(b, K.LOT_S, random.Random(5202))
    b.flush()
    K.log(f"twin_a_tower_s: done; counts {K.COUNT}")


try:
    run()
except Exception:  # noqa: BLE001
    K.log("ERROR\n" + traceback.format_exc())
K.write_log(__file__)
