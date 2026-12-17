"""twin_g_s_mouths: one small piece of Ryan's twin towers.

Ryan (Dec 15, after the one-script podium crashed the GPU twice): "Rebuild towers in pieces."

Builds: parking, south lot (B-S1), the two garage mouths, their blue P signs and the ramps down to B1.

Label prefix TWIN_GSM_ (on start it destroys only the actors with that prefix), folder City/Twin/ParkingS/Mouths.
Same geometry and look as the earlier big scripts: twin_parts.py replays their builders and keeps this slice.
It only loads the twin materials (run twin_m_materials first). Logs its piece count. Nothing is saved.
Run it after: twin_g_s_b1.

Run:  py "Scripts/twin_g_s_mouths.py"     Log: twin_g_s_mouths.txt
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
