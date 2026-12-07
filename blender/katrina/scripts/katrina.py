"""Katrina's office decor: checklist, QA stamp and bug plush.

Run inside Blender:
    blender --background --python-exit-code 1 --python scripts/katrina.py
"""

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_KATRINA = os.path.dirname(_HERE)
if _KATRINA not in sys.path:
    sys.path.insert(0, _KATRINA)

import blender_pieces  # noqa: E402

PIECES = [
    "kt.decor.katrina.checklist",
    "kt.decor.katrina.stamp",
    "kt.decor.katrina.bugplush",
]

if __name__ == "__main__":
    raise SystemExit(blender_pieces.main(PIECES))
