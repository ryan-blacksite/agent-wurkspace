"""twin_p_n_f01_03: one small piece of Ryan's twin towers.

Ryan (Dec 15, after the one-script podium crashed the GPU twice): "Rebuild towers in pieces."

Builds: podium, north lot (B-N1), storeys 1-3: the paved lot base, ground floor, shopfronts and doorways, shop
unit walls, entrance portal, court escalators.

Label prefix TWIN_PN01_ (on start it destroys only the actors with that prefix), folder City/Twin/PodiumN/f01_03.
Same geometry and look as the earlier big scripts: twin_parts.py replays their builders and keeps this slice.
It only loads the twin materials (run twin_m_materials first). Logs its piece count. Nothing is saved.
Run it after: twin_m_materials.

Run:  py "Scripts/twin_p_n_f01_03.py"     Log: twin_p_n_f01_03.txt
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
