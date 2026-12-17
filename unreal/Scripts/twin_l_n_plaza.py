"""twin_l_n_plaza: one small piece of Ryan's twin towers.

Ryan (Dec 15, after the one-script podium crashed the GPU twice): "Rebuild towers in pieces."

Builds: ground life, north lot (B-N1), the plaza: terraces, stairs, mirror pools, seating, the court crowd,
lights.

Label prefix TWIN_LNPL_ (on start it destroys only the actors with that prefix), folder City/Twin/LifeN/Plaza.
Same geometry and look as the earlier big scripts: twin_parts.py replays their builders and keeps this slice.
It only loads the twin materials (run twin_m_materials first). Logs its piece count. Nothing is saved.
Run it after: twin_g_s_mouths.

Run:  py "Scripts/twin_l_n_plaza.py"     Log: twin_l_n_plaza.txt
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
