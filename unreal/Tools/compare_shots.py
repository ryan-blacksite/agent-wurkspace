"""Compare a batch's fixed screenshots with the last good set. Exit 1 when any spot changed a lot.

    python unreal/Tools/compare_shots.py <new shots folder> <good shots folder>

Each spot gets a score: the share of pixels whose colour moved by more than 40 (of 255) after both images are
shrunk to 320x180. New buildings in a city shot move a few percent; a missing district or a checkered office
moves far more. Over 25% is flagged.
"""
import os, sys
from PIL import Image, ImageChops

LIMIT = 0.25


def score(a, b):
    a = Image.open(a).convert("L").resize((320, 180))
    b = Image.open(b).convert("L").resize((320, 180))
    d = ImageChops.difference(a, b).point(lambda v: 255 if v > 40 else 0)
    return sum(1 for v in d.getdata() if v) / (320 * 180)


def main(new, good):
    if not os.path.isdir(good):
        print("no good set yet; this batch's shots become it")
        return 0
    flagged = 0
    for f in sorted(os.listdir(new)):
        if not f.endswith(".png"):
            continue
        g = os.path.join(good, f)
        if not os.path.exists(g):
            print("%-14s new spot" % f)
            continue
        s = score(os.path.join(new, f), g)
        big = s > LIMIT
        flagged |= big
        print("%-14s %5.1f%% changed%s" % (f, 100 * s, "  <-- BIG CHANGE" if big else ""))
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
