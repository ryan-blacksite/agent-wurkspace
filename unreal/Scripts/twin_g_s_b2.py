"""twin_g_s_b2: one small piece of Ryan's twin towers.

Ryan (Dec 15, after the one-script podium crashed the GPU twice): "Rebuild towers in pieces."

Builds: parking, south lot (B-S1), basement B2: slab, walls, columns, bays, parked cars, the ramp from B1.

Label prefix TWIN_GSB2_ (on start it destroys only the actors with that prefix), folder City/Twin/ParkingS/B2.
Same geometry and look as the earlier big scripts: twin_parts.py replays their builders and keeps this slice.
It only loads the twin materials (run twin_m_materials first). Logs its piece count. Nothing is saved.
Run it after: twin_g_n_mouths.

Run:  py "Scripts/twin_g_s_b2.py"     Log: twin_g_s_b2.txt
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
