"""twin_g_n_b1: one small piece of Ryan's twin towers.

Ryan (Dec 15, after the one-script podium crashed the GPU twice): "Rebuild towers in pieces."

Builds: parking, north lot (B-N1), basement B1 on top of B2: slab, walls, columns, bays, parked cars, ceiling.

Label prefix TWIN_GNB1_ (on start it destroys only the actors with that prefix), folder City/Twin/ParkingN/B1.
Same geometry and look as the earlier big scripts: twin_parts.py replays their builders and keeps this slice.
It only loads the twin materials (run twin_m_materials first). Logs its piece count. Nothing is saved.
Run it after: twin_g_n_b2.

Run:  py "Scripts/twin_g_n_b1.py"     Log: twin_g_n_b1.txt
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import twin_parts as TP  # noqa: E402
importlib.reload(TP)

TP.run_part(__file__)
