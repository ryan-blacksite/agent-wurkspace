"""twin_r_s_roof: one small piece of Ryan's twin towers.

Ryan (Dec 15, after the one-script podium crashed the GPU twice): "Rebuild towers in pieces."

Builds: rooftops, south lot (B-S1), the flat roof: pergola garden, roof bar, sofas, palms.

Label prefix TWIN_RSRF_ (on start it destroys only the actors with that prefix), folder City/Twin/RooftopsS/roof.
Same geometry and look as the earlier big scripts: twin_parts.py replays their builders and keeps this slice.
It only loads the twin materials (run twin_m_materials first). Logs its piece count. Nothing is saved.
Run it after: twin_r_s_lounge.

Run:  py "Scripts/twin_r_s_roof.py"     Log: twin_r_s_roof.txt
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
