"""twin_l_n_venues_axis: one small piece of Ryan's twin towers.

Ryan (Dec 15, after the one-script podium crashed the GPU twice): "Rebuild towers in pieces."

Builds: ground life, north lot (B-N1), the 8 venues behind the AXIS face, the club rope lines: signs, fit-out,
people.

Label prefix TWIN_LNVA_ (on start it destroys only the actors with that prefix), folder City/Twin/LifeN/venues_axis.
Same geometry and look as the earlier big scripts: twin_parts.py replays their builders and keeps this slice.
It only loads the twin materials (run twin_m_materials first). Logs its piece count. Nothing is saved.
Run it after: twin_l_n_plaza.

Run:  py "Scripts/twin_l_n_venues_axis.py"     Log: twin_l_n_venues_axis.txt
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
