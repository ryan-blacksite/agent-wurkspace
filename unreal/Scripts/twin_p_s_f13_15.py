"""twin_p_s_f13_15: one small piece of Ryan's twin towers.

Ryan (Dec 15, after the one-script podium crashed the GPU twice): "Rebuild towers in pieces."

Builds: podium, south lot (B-S1), storeys 13-14 and the roof deck (the floor of storey 15) with its parapet and
glass rail.

Label prefix TWIN_PS13_ (on start it destroys only the actors with that prefix), folder City/Twin/PodiumS/f13_15.
Same geometry and look as the earlier big scripts: twin_parts.py replays their builders and keeps this slice.
It only loads the twin materials (run twin_m_materials first). Logs its piece count. Nothing is saved.
Run it after: twin_p_s_f10_12.

Run:  py "Scripts/twin_p_s_f13_15.py"     Log: twin_p_s_f13_15.txt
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
