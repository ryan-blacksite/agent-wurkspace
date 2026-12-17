"""twin_b_mall: one small piece of Ryan's twin towers.

Ryan (Dec 15, after the one-script podium crashed the GPU twice): "Rebuild towers in pieces."

Builds: the mall bridge over the AXIS (two decks, storeys 4-5) between the two podiums.

Label prefix TWIN_BMALL_ (on start it destroys only the actors with that prefix), folder City/Twin/Bridges/Mall.
Same geometry and look as the earlier big scripts: twin_parts.py replays their builders and keeps this slice.
It only loads the twin materials (run twin_m_materials first). Logs its piece count. Nothing is saved.
Run it after: twin_t_s_f64_68.

Run:  py "Scripts/twin_b_mall.py"     Log: twin_b_mall.txt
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
