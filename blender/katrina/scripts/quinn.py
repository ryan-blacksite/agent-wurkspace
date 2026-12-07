"""Quinn's office decor: still-lake watercolor and slow-brewing teapot.

Run inside Blender:
    blender --background --python-exit-code 1 --python scripts/quinn.py
"""

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_KATRINA = os.path.dirname(_HERE)
if _KATRINA not in sys.path:
    sys.path.insert(0, _KATRINA)

import blender_pieces  # noqa: E402

PIECES = [
    "kt.decor.quinn.watercolor",
    "kt.decor.quinn.teapot",
]

if __name__ == "__main__":
    raise SystemExit(blender_pieces.main(PIECES))
