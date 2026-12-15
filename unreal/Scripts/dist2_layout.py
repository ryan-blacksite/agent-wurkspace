"""District 2 layout: pure data, no Unreal calls. Units cm, z up, +x east, +y north. Ground zero G = -3800 (street level
of the old town); heights below are absolute z unless named *_rel (metres above G).
Run `python dist2_layout.py` to print the table and write ../../DISTRICT2_LAYOUT.json."""
import json, math, os

G = -3800.0
STOREY = 380.0
PAD_TOP = 13600.0                       # plateau fill top: 174 m above G
PAD_BOTTOM = 8200.0                     # fill slab bottom (lowest terrain under the pad is about 148 m above G)
X0, X1, Y0, Y1 = -160000.0, -112000.0, 124000.0, 160000.0     # pad 480 m x 360 m
MARGIN, LOT, ST = 1500.0, 9000.0, 3000.0
AVE_X = [X0 + MARGIN + LOT + ST / 2 + 12000.0 * i for i in range(3)]   # N-S streets (Ave_1..3)
MAIN_Y = Y0 + MARGIN + LOT + ST / 2                                      # E-W street, between row 0 and row 1
CROSS_Y = Y0 + MARGIN + 2 * LOT + ST + ST / 2 + 0.0 * 1                  # E-W street, between row 1 and row 2
CROSS_Y = Y0 + MARGIN + 2 * LOT + ST + ST / 2

FLOORS = [24, 28, 22, 30, 26, 20, 29, 25, 27, 21, 23, 30]


def lots():
    out = []
    for r in range(3):
        for c in range(4):
            n = r * 4 + c + 1
            x = X0 + MARGIN + c * (LOT + ST)
            y = Y0 + MARGIN + r * (LOT + ST)
            f = FLOORS[n - 1]
            out.append(dict(name="DIST2_Lot_%02d" % n, n=n, row=r, col=c, x0=x, x1=x + LOT, y0=y, y1=y + LOT,
                            floors=f, height=f * STOREY, top_z=PAD_TOP + f * STOREY))
    return out


def streets():
    s = []
    for i, x in enumerate(AVE_X):
        s.append(dict(name="DIST2_Street_Ave_%d" % (i + 1), x0=x - ST / 2, x1=x + ST / 2, y0=Y0, y1=Y1, z=PAD_TOP))
    s.append(dict(name="DIST2_Street_Main", x0=X0, x1=X1, y0=MAIN_Y - ST / 2, y1=MAIN_Y + ST / 2, z=PAD_TOP))
    s.append(dict(name="DIST2_Street_Cross", x0=X0, x1=X1, y0=CROSS_Y - ST / 2, y1=CROSS_Y + ST / 2, z=PAD_TOP))
    s.append(dict(name="DIST2_Street_Main_Ext", x0=X0 - 30000.0, x1=X0, y0=MAIN_Y - ST / 2, y1=MAIN_Y + ST / 2, z=PAD_TOP,
                  note="street continues west into the distance on fill, 300 m, then fades to the horizon with lamps"))
    return s


def tram_path():
    """Elevated tram: deck centre line, 10 m above street. West terminus, east along Main, 90-degree curve (radius 40 m)
    north at Ave_2, then north to the pad edge. Pillars every 25 m on the street axis, on a curved pillar at the bend."""
    z = PAD_TOP + 1000.0
    xa, r = AVE_X[1], 4000.0
    pts = [(X0 + 1000.0, MAIN_Y, z), (xa - r, MAIN_Y, z)]
    for k in range(1, 9):                      # arc from heading east to heading north, centre (xa - r, MAIN_Y + r)
        t = k / 8 * math.pi / 2
        pts.append((xa - r + r * math.sin(t), MAIN_Y + r - r * math.cos(t), z))
    pts.append((xa, Y1 - 1000.0, z))
    return pts


def skybridges():
    """(name, lotA, lotB, floor, axis). Both ends open into a real corridor on that floor of both towers."""
    spec = [(1, 2, 8), (1, 2, 16), (2, 3, 12), (3, 4, 8), (3, 4, 16), (5, 6, 8), (5, 6, 16), (7, 8, 12), (9, 10, 8),
            (9, 10, 16), (10, 11, 12), (2, 6, 10), (3, 7, 14), (6, 10, 10), (7, 11, 14)]
    L = {l["n"]: l for l in lots()}
    out = []
    for i, (a, b, f) in enumerate(spec):
        A, B = L[a], L[b]
        lvl = "L1" if f <= 10 else ("L2" if f >= 14 else "Mid")
        if A["row"] == B["row"]:
            x0, x1 = A["x1"], B["x0"]
            y = (A["y0"] + A["y1"]) / 2 + (-1800.0 if f % 8 == 0 and f == 16 else 1800.0 if f == 8 else 0.0)
            out.append(dict(name="DIST2_Skybridge_%s_%02d" % (lvl, i + 1), a=A["name"], b=B["name"], floor=f,
                            z=PAD_TOP + f * STOREY, x0=x0, x1=x1, y0=y - 300.0, y1=y + 300.0,
                            door_a=A["name"] + "_SkyDoor_F%d_E" % f, door_b=B["name"] + "_SkyDoor_F%d_W" % f))
        else:
            y0, y1 = A["y1"], B["y0"]
            x = (A["x0"] + A["x1"]) / 2 + 1800.0
            out.append(dict(name="DIST2_Skybridge_%s_%02d" % (lvl, i + 1), a=A["name"], b=B["name"], floor=f,
                            z=PAD_TOP + f * STOREY, x0=x - 300.0, x1=x + 300.0, y0=y0, y1=y1,
                            door_a=A["name"] + "_SkyDoor_F%d_N" % f, door_b=B["name"] + "_SkyDoor_F%d_S" % f))
    return out


def club_stairs():
    """Velvet jazz club in the basement under lot 06 and lot 07: wide lit stairs from the Main Street sidewalk down to
    club level B1 (6 m below street), 8 m wide, 1:2 slope, gold-railed glass balustrade."""
    L = {l["n"]: l for l in lots()}
    out = []
    for i, n in enumerate((6, 7)):
        l = L[n]
        cx = (l["x0"] + l["x1"]) / 2
        out.append(dict(name="DIST2_ClubStair_%02d" % (i + 1), lot=l["name"], x0=cx - 400.0, x1=cx + 400.0,
                        y_top=l["y0"], y_bottom=l["y0"] + 1200.0, z_top=PAD_TOP, z_bottom=PAD_TOP - 600.0,
                        entrance="street door at the stair top on the Main Street sidewalk; club door at the foot"))
    return out


def parking_ramps():
    """Underground parking P1..P3 (4 m storeys, 12 m below street) under the whole pad; no surface lots anywhere.
    Two-lane ramps run down the street, offset 7 m from the axis so the tram pillar line stays clear."""
    return [
        dict(name="DIST2_ParkingRamp_01", x=AVE_X[0] + 700.0, y_top=Y0 + 500.0, dir="north", length=4000.0, depth=-1200.0),
        dict(name="DIST2_ParkingRamp_02", x=AVE_X[2] + 700.0, y_top=Y0 + 500.0, dir="north", length=4000.0, depth=-1200.0),
        dict(name="DIST2_ParkingRamp_03", x=AVE_X[1] + 700.0, y_top=Y1 - 500.0, dir="south", length=4000.0, depth=-1200.0),
    ]


def connector():
    """Gentle road from the town's north edge up to the pad east gate; 7.7% average, 10% never exceeded.
    z_rel_m is metres above G."""
    pts = [(-93000.0, 111000.0), (-105000.0, 111000.0), (-105000.0, CROSS_Y), (X1, CROSS_Y)]
    out, s = [], 0.0
    for i, p in enumerate(pts):
        if i:
            s += math.dist(p, pts[i - 1])
        out.append((p[0], p[1], s))
    z0, z1 = 131.0, (PAD_TOP - G) / 100.0
    return [dict(x=x, y=y, s_m=s / 100.0, z=G + (z0 + (z1 - z0) * s / out[-1][2]) * 100.0) for x, y, s in out]


def build():
    return dict(units="cm", G=G, storey=STOREY, pad=dict(x0=X0, x1=X1, y0=Y0, y1=Y1, top=PAD_TOP, bottom=PAD_BOTTOM),
                lots=lots(), streets=streets(), tram=tram_path(), skybridges=skybridges(), club_stairs=club_stairs(),
                parking_ramps=parking_ramps(), connector=connector())


if __name__ == "__main__":
    d = build()
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "DISTRICT2_LAYOUT.json")
    json.dump(d, open(path, "w"), indent=1)
    cn = d["connector"]
    for a, b in zip(cn, cn[1:]):
        g = (b["z"] - a["z"]) / (math.dist((a["x"], a["y"]), (b["x"], b["y"])) or 1)
        print("connector leg grade %.1f%%" % (g * 100))
    print(len(d["lots"]), "lots,", len(d["skybridges"]), "skybridges")
