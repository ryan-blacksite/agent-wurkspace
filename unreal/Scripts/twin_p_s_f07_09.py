"""twin_p_s_f07_09: one small piece of Ryan's twin towers.

Ryan (Dec 15, after the one-script podium crashed the GPU twice): "Rebuild towers in pieces."

Builds: podium, south lot (B-S1), storeys 7-9: the top two mall floors and the first apartment floor.

Label prefix TWIN_PS07_ (on start it destroys only the actors with that prefix), folder City/Twin/PodiumS/f07_09.
Same geometry and look as the earlier big scripts: twin_parts.py replays their builders and keeps this slice.
It only loads the twin materials (run twin_m_materials first). Logs its piece count. Nothing is saved.
Run it after: twin_p_s_f04_06.

Run:  py "Scripts/twin_p_s_f07_09.py"     Log: twin_p_s_f07_09.txt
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
