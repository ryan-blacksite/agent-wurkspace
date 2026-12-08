"""Rebuild only M_Eli_Marble from floor1_eli_builtin.py's marble(), without re-placing the built-in (2026-12-08).

    py "Scripts/floor1_eli_marble.py"
"""
import os

import unreal

_src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "floor1_eli_builtin.py")
_src = open(_src_path, encoding="utf-8").read()
exec(compile(_src[:_src.index("# ------------------------------------------------------------------ meshes")], _src_path, "exec"))
try:
    marble()
    unreal.log("MCPMARBLE rebuilt M_Eli_Marble")
except Exception:
    import traceback
    unreal.log("MCPMARBLE " + traceback.format_exc())
