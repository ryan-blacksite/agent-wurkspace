"""28. city_vehicles (prefix vehx_, folder City/Vehicles).

Ryan (Dec 11): "It doesn't replace the good stuff we recently did, right? I want it to start building out empty areas."
Ryan (Dec 12): "We need to use MuseSpark."

Job (unreal/Jobs/SWARM.md, word for word): More cars driving in lanes and parked along the kerbs, plus city buses
at the shelters job 27 makes (place stops every ~250 m on the avenues and match them later if 27 isn't in yet),
taxis, delivery vans, a few motorbikes. Reuse the car part builders (bay_cars_detail.py) and add new bodies only
where needed, in the same look (whites, silvers, greys, blacks). Where: carriageways of the grid streets, cross
streets and avenues only, never on sidewalks, crossings or the Paseo; leave intersections clear. Gaps only: check
each car against trafx_ / carx_ with the clear check.

The Dec 12 photoreal pass (this version):
- Cars and taxis are street_traffic.py's photoreal family (/Game/City/Traffic): the SM_Traf body, glass and trim of
  its six kinds, its tyres and rims, lamps, plates and invented chrome badges, put together the way street_traffic.py
  and bayx_south_blocks.py do. Paint: whites, silvers, greys and blacks, with a few navy and dark blue; no browns (no
  sand, no champagne) and nothing loud. Taxis are white sedans, hatches and SUVs with a lit roof sign.
- The delivery vans, the 12 m city buses and the motorbikes are new meshes made here from raw triangles
  (/Game/City/Vehicles/SM_Vehx_*): lofted bodies with rounded sections, real wheel arches, flush glazing with black
  surrounds, bumpers, grilles, mirrors and lit head and tail lamps; the buses get glazed double doors on the kerb
  side, a lit destination sign, a graphite skirt and the roof cooling pod. Wheels are street_traffic.py's tyres and
  rims. One mesh per material, so each part is one instanced actor per material. Fleet vans (white) carry the Wurkit
  logo on both sides, the only real mark; no other badge, word or logo anywhere.
- No people: the motorbikes stand parked at the kerb, angled in the parking lane. Nobody rides.

Where, and the seams with the other jobs:
- Only on the downtown grid's carriageways (city_plan.AVENUES and CROSS_STREETS, axis included), driving on the
  right as street_traffic.py does (+y is a car's right): the moving ones centred in their lane (187.5 or 562.5 cm off
  the axis: the lane line is at 375 and the parking edge line at 750), buses only in the kerb-side lane, parked ones
  875 cm off the axis, facing the traffic on their side.
- Off the junctions and their markings: a moving vehicle's ends stay 8.2 m from the block line of every junction leg
  (the zebra is 2.5..6.5 m from it, the stop bar 7.5..7.9 m), a parked one's 10 m. Cross streets end at the Paseo
  promenade (x -7330): nothing within 10 m of that end, and nothing ever on the Paseo or its promenade.
- The tram runs elevated over the Paseo median and the outer edge roads (district_plan.TRAM_LOOP), so it has no
  tracks on these carriageways; job 34's outskirts streets, districts 35-39, job 48's lanes and the bay jobs are
  all outside the downtown grid. Nothing here reaches past a downtown kerb.
- The AXIS carries job 25's planted median (city_plazas.py: 6 m wide, 12 m short of every avenue and of the Paseo
  end), so on the AXIS the inner lanes are only used next to the junctions, outside the median and its margin;
  the kerb lanes, the parked rows and the stops are as on any street.
- Every vehicle is checked with city_clear (trafx_ / carx_ cars, job 27's shelters, lamps, anything) and claimed,
  stands on clear.ground() measured at its wheels (a reading off the road, such as another car's roof, skips it).
- Buses pull in at the kerb beside every job 27 shelter (city_furniture.shelter_pass's mid-block spots), front door
  at the shelter, or up to 6 m along when a street_traffic.py car is parked there (that car can't be moved from here;
  a stop with no room left is logged); their side crosses the parking edge line by about 28 cm, as a bus at a stop
  does. The stop's kerb is kept clear of this run's parked cars.

Run: py "Scripts/city_vehicles.py"
"""

import math
import os
import random
import sys
import traceback

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import unreal

import city_clear
import city_plan

PREFIX = "vehx_"
FOLDER = "City/Vehicles"
ASSETS = "/Game/City/Vehicles"
TRAF = "/Game/City/Traffic/"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
PLANE = "/Engine/BasicShapes/Plane"
LOGO_MAT = "/Game/Branding/M_Logo_Wurkit"
LOGO_ASPECT = 636.0 / 1041.0         # the Wurkit lockup's height / width (city_ads.py)

LOG_LINES = []


def log(msg):
    print(msg)
    LOG_LINES.append(str(msg))


rng = random.Random(28028)

PARTS = {}            # ISM key -> [Transform]
PLAN = []             # every vehicle placed: what it is, where, its footprint (read by the offline seam check)
COUNTS = {"car": 0, "taxi": 0, "van": 0, "bus": 0, "moto": 0, "skipped": 0, "off_road": 0, "median": 0}
CLEAR = None

# ------------------------------------------------------------------ the street section (city_grid.py's numbers)
ROAD_Z = city_plan.G + 2.0       # asphalt top
HALF = city_plan.STREET / 2.0 - city_plan.SIDEWALK   # axis to kerb face: 10 m
LANE_LINE = 375.0                # dashed lane line, off the axis
PARK_LINE = 750.0                # solid parking edge line
LANES = (187.5, 562.5)           # moving lane centres (inner, kerb side)
PARK_C = 875.0                   # parked row centre line
STOP_C = HALF - 150.0            # a bus at a stop: 1.5 m off the kerb face
JPAD_MOVE = 820.0                # moving vehicle ends from a junction's block line (zebra 250..650, stop bar 750..790)
JPAD_PARK = 1000.0               # parked
END_PAD = 1000.0                 # from a cross street's end at the Paseo promenade
JITTER = 15.0                    # lateral wander of a moving vehicle in its lane
ROAD_TOL = 8.0                   # a ground reading this close to the asphalt top is the road (the kerb is 15 up)
# city_plazas.py (job 25) plants a 6 m median down the AXIS on every stretch, stopping 12 m short of each end (its
# AXIS_W 300, AXIS_CLEAR 1200, checked with a 60 cm margin), so on the AXIS the inner lanes only exist near the ends
AXIS_Y = (city_plan.AXIS[2] + city_plan.AXIS[3]) / 2.0
MEDIAN_HW = 300.0 + 60.0         # half width the median's own clear check takes
MEDIAN_END = 1200.0 - 60.0       # how far from a stretch's ends the median (with its margin) starts

# ------------------------------------------------------------------ cars: street_traffic.py's types and paints
KINDS = {   # car-local cm, x forward: only the fields the assembly needs (street_traffic.py KINDS)
    "sedan": {"len": 430.0, "bw": 90.0, "ax": 130.0, "tw": 24.0, "wheel": "std", "wr": 33.0,
              "head": (213.0, 62.0, 8.0), "tail": (-214.5, 64.0, 8.0), "hy": 42.0, "lw": 30.0, "plate": (45.0, 48.0),
              "badge": (55.0, 62.0), "wm": None, "roof": (-20.0, 142.5)},
    "hatch": {"len": 392.0, "bw": 88.0, "ax": 122.0, "tw": 22.0, "wheel": "std", "wr": 31.0,
              "head": (194.0, 62.0, 8.0), "tail": (-195.0, 64.0, 10.0), "hy": 40.0, "lw": 28.0, "plate": (44.0, 46.0),
              "badge": (54.0, 62.0), "wm": None, "roof": (-60.0, 149.5)},
    "suv": {"len": 430.0, "bw": 90.0, "ax": 130.0, "tw": 24.0, "wheel": "std", "wr": 36.0,
            "head": (213.5, 72.0, 9.0), "tail": (-214.5, 76.0, 12.0), "hy": 42.0, "lw": 30.0, "plate": (50.0, 54.0),
            "badge": (62.0, 90.0), "wm": None, "roof": (-60.0, 171.0)},
    "coupe": {"len": 452.0, "bw": 99.0, "ax": 138.0, "tw": 28.0, "wheel": "lux", "wr": 34.0,
              "head": (224.0, 40.0, 6.0), "tail": (-224.5, 52.0, 8.0), "hy": 60.0, "lw": 46.0, "plate": (None, 46.0),
              "badge": (39.0, 59.0), "wm": 35.0, "roof": (-40.0, 120.5)},
    "gt": {"len": 480.0, "bw": 96.0, "ax": 148.0, "tw": 27.0, "wheel": "lux", "wr": 35.0,
           "head": (238.0, 52.0, 8.0), "tail": (-238.5, 62.0, 8.0), "hy": 60.0, "lw": 46.0, "plate": (None, 46.0),
           "badge": (50.0, 68.0), "wm": 38.0, "roof": (-55.0, 140.5)},
    "bigsuv": {"len": 514.0, "bw": 102.0, "ax": 164.0, "tw": 30.0, "wheel": "lux", "wr": 43.0,
               "head": (255.0, 62.0, 12.0), "tail": (-256.0, 90.0, 14.0), "hy": 64.0, "lw": 48.0,
               "plate": (None, 62.0), "badge": (62.0, 80.0), "wm": 50.0, "roof": (-60.0, 193.0)},
}
STD_KINDS = [("sedan", 45.0), ("hatch", 25.0), ("suv", 30.0)]
LUX_KINDS = [("coupe", 35.0), ("gt", 35.0), ("bigsuv", 30.0)]
TAXI_KINDS = [("sedan", 55.0), ("hatch", 15.0), ("suv", 30.0)]
LUX_SHARE = 0.22
# street_traffic.py's paints without the browns (champagne) and the loud ones (red, rosso, green)
PAINT_STD = [("white", 3.0), ("black", 3.0), ("silver", 3.0), ("graphite", 2.5), ("grey", 2.5), ("navy", 1.2),
             ("blue", 0.8)]
PAINT_LUX = [("perla", 2.5), ("nero", 3.0), ("grigio", 3.0), ("argento", 2.0), ("notte", 2.0)]
VAN_PAINT = [("white", 5.0), ("silver", 2.0), ("grey", 1.5), ("graphite", 1.2), ("black", 1.0)]
BUS_PAINT = [("white", 4.0), ("silver", 1.0)]
MOTO_PAINT = [("black", 3.0), ("white", 2.0), ("silver", 1.5), ("graphite", 2.0), ("navy", 1.0), ("blue", 0.8)]
FLEET_SHARE = 0.45               # white vans that are Wurkit fleet vans (logo on both sides)
BADGES = {"std": ["disc", "bar", "square"], "coupe": ["disc", "oval"], "gt": ["diamond", "twin"],
          "bigsuv": ["bar", "square"]}
WORDMARK = {"coupe": 6, "gt": 7, "bigsuv": 9}      # letters of the invented word mark (a chrome bar this long)

# what each vehicle needs on the road: ends from its centre (front, rear), half width with mirrors, height
# (bhw: the body's half width without the mirrors)
SPEC = {k: {"front": v["len"] / 2.0 + 2.0, "rear": v["len"] / 2.0 + 2.0, "hw": v["bw"] + 12.0, "bhw": v["bw"] + 1.0,
            "h": 200.0, "ax": v["ax"]} for k, v in KINDS.items()}
SPEC["van"] = {"front": 289.0, "rear": 289.0, "hw": 125.0, "bhw": 101.2, "h": 250.0, "ax": 165.0}
SPEC["bus"] = {"front": 625.0, "rear": 607.0, "hw": 141.0, "bhw": 128.5, "h": 298.0, "ax": 265.0}
SPEC["moto"] = {"front": 104.0, "rear": 107.0, "hw": 38.0, "bhw": 38.0, "h": 135.0, "ax": 72.0}
BUS_POD = (-122.0, 262.0, 82.0, 328.0)   # roof pod box: x0, x1, half width, top (checked on its own: trees overhang)


def wchoice(r, table):
    tot = sum(w for _, w in table)
    t = r.random() * tot
    for name, w in table:
        t -= w
        if t <= 0.0:
            return name
    return table[-1][0]


# ------------------------------------------------------------------ raw-triangle meshes (pure Python, no Unreal)
def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(u, v):
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def _dot(u, v):
    return u[0] * v[0] + u[1] * v[1] + u[2] * v[2]


def _norm(u):
    ln = math.sqrt(_dot(u, u))
    return (u[0] / ln, u[1] / ln, u[2] / ln)


class Mesh:
    """Triangles in vehicle-local cm (x forward, y right, z up from the ground), each tagged with the material it
    takes and wound so that its right-handed normal points out of the solid. Shared vertices shade smooth."""

    def __init__(self):
        self.v = []
        self.t = []

    def vert(self, p):
        self.v.append((float(p[0]), float(p[1]), float(p[2])))
        return len(self.v) - 1

    def tri(self, a, b, c, tag, inside):
        pa, pb, pc = self.v[a], self.v[b], self.v[c]
        n = _cross(_sub(pb, pa), _sub(pc, pa))
        if _dot(n, n) < 1e-10:
            return                                   # a sliver where clamped points meet: nothing to see
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        if _dot(n, _sub(cen, inside)) < 0.0:
            b, c = c, b
        self.t.append((a, b, c, tag))

    def split(self):
        """{tag: (verts, tris)}, one vertex list per tag."""
        out = {}
        for a, b, c, tag in self.t:
            vs, ts, remap = out.setdefault(tag, ([], [], {}))
            ids = []
            for i in (a, b, c):
                if i not in remap:
                    remap[i] = len(vs)
                    vs.append(self.v[i])
                ids.append(remap[i])
            ts.append(tuple(ids))
        return {tag: (vs, ts) for tag, (vs, ts, _) in out.items()}


def ring(hw, zb, zt, rb, rt, flank, topy, n):
    """A rounded-rectangle section in the y-z plane: half width hw, bottom zb, top zt, corner radii rb and rt, extra
    points on both flanks at the heights `flank` (squeezed in where the section is too low for them) and on the top
    at |y| in `topy`. Returns the points, right half bottom to top then the left half back down, and a label per
    point: ('b', i) bottom corner, ('f', k) flank, ('t', i) top corner, ('y', k) top."""
    rb, rt = max(rb, 0.5), max(rt, 0.5)
    lo, hi = zb + rb, zt - rt
    m = len(flank)
    right, lab = [], []
    for i in range(n + 1):
        a = -math.pi / 2.0 + (math.pi / 2.0) * i / n
        right.append((hw - rb + rb * math.cos(a), zb + rb + rb * math.sin(a)))
        lab.append(("b", i))
    for k, z in enumerate(sorted(flank)):
        right.append((hw, min(max(z, lo + 0.3 * (k + 1)), hi - 0.3 * (m - k))))
        lab.append(("f", k))
    for i in range(n + 1):
        a = (math.pi / 2.0) * i / n
        right.append((hw - rt + rt * math.cos(a), zt - rt + rt * math.sin(a)))
        lab.append(("t", i))
    for k, t in enumerate(sorted(topy, reverse=True)):
        right.append((max(min(t, hw - rt - 0.3 * (k + 1)), 0.3 * (len(topy) - k)), zt))
        lab.append(("y", k))
    left = [(-y, z) for (y, z) in reversed(right)]
    return right + left, lab + list(reversed(lab))


def _edge_kind(p, q, pz, qz, fz):
    """Which part of the section the edge p-q (labels) belongs to, and its flank band (0 below the first flank
    point .. len(flank) above the last)."""
    if p[0] == "b" and q[0] == "b":
        return ("bflat" if p == q == ("b", 0) else "barc"), -1
    if p[0] == "t" and q[0] == "t":
        return ("tflat" if p == q else "tarc"), -1
    if p[0] in "ty" and q[0] in "ty":
        return "tflat", -1
    zlo = min(pz, qz)
    return "flank", sum(1 for z in fz if z <= zlo + 1e-6)


def _zipper(mesh, A, B, tag_of, inside):
    """Triangulate between the lower row A and the upper row B ([(y, vid)] sorted by y, same two ends)."""
    common = set(round(y, 4) for y, _ in A[1:-1]) & set(round(y, 4) for y, _ in B[1:-1])
    ca = [0] + [i for i, (y, _) in enumerate(A) if 0 < i < len(A) - 1 and round(y, 4) in common] + [len(A) - 1]
    cb = [0] + [i for i, (y, _) in enumerate(B) if 0 < i < len(B) - 1 and round(y, 4) in common] + [len(B) - 1]
    for (a0, a1), (b0, b1) in zip(zip(ca, ca[1:]), zip(cb, cb[1:])):
        a, b = A[a0:a1 + 1], B[b0:b1 + 1]

        def par(row):
            w = row[-1][0] - row[0][0]
            return [((y - row[0][0]) / w if abs(w) > 1e-9 else i / max(1, len(row) - 1)) for i, (y, _) in
                    enumerate(row)]
        ta, tb = par(a), par(b)
        i = j = 0
        while i < len(a) - 1 or j < len(b) - 1:
            if j >= len(b) - 1 or (i < len(a) - 1 and ta[i + 1] <= tb[j + 1]):
                tri = (a[i][1], a[i + 1][1], b[j][1])
                i += 1
            else:
                tri = (a[i][1], b[j + 1][1], b[j][1])
                j += 1
            pts = [mesh.v[v] for v in tri]
            mesh.tri(tri[0], tri[1], tri[2], tag_of(sum(p[1] for p in pts) / 3.0, sum(p[2] for p in pts) / 3.0),
                     inside)


def loft(mesh, st, tagf, n=4, flank=(), topy=(), cap0=None, cap1=None, capy=(), crease=(), yc=0.0):
    """A body lofted along x through the stations st = [(x, hw, zb, zt, rb, rt)] (x rising), centred on y = yc.
    tagf(kind, band, x, y, z) tags the side faces (kind bflat/barc/flank/tarc/tflat, y from the centre line);
    cap0 / cap1 close the back and front ends (a tag, or a function of (y, z)), ruled across in rows so their
    faces can be tagged in bands; capy adds row points at those |y|. Stations in `crease` get a hard edge."""
    fz = sorted(flank)
    rings = [ring(s[1], s[2], s[3], s[4], s[5], fz, topy, n) for s in st]
    npt = len(rings[0][0])
    lab = rings[0][1]
    ids = []
    for i, s in enumerate(st):
        a = [mesh.vert((s[0], yc + y, z)) for (y, z) in rings[i][0]]
        b = [mesh.vert((s[0], yc + y, z)) for (y, z) in rings[i][0]] if i in crease else a
        ids.append((a, b))
    for i in range(len(st) - 1):
        A, B = ids[i][1], ids[i + 1][0]
        zc = (st[i][2] + st[i][3] + st[i + 1][2] + st[i + 1][3]) / 4.0
        for j in range(npt):
            j2 = (j + 1) % npt
            pa, pb = rings[i][0][j], rings[i][0][j2]
            kind, band = _edge_kind(lab[j], lab[j2], pa[1], pb[1], fz)
            q = [mesh.v[A[j]], mesh.v[A[j2]], mesh.v[B[j2]], mesh.v[B[j]]]
            xm, ym, zm = (sum(p[0] for p in q) / 4.0, sum(p[1] for p in q) / 4.0, sum(p[2] for p in q) / 4.0)
            tag = tagf(kind, band, xm, ym - yc, zm)
            inside = (xm, yc, zc)
            mesh.tri(A[j], A[j2], B[j2], tag, inside)
            mesh.tri(A[j], B[j2], B[j], tag, inside)
    for end, cap in ((0, cap0), (len(st) - 1, cap1)):
        if cap is None:
            continue
        s = st[end]
        sgn = -1.0 if end == 0 else 1.0
        pts = rings[end][0]
        half = len(pts) // 2
        rows = [i for i in range(half) if lab[i][0] != "y"]
        tops = sorted(set(round(abs(pts[i][0]), 4) for i in range(half) if lab[i][0] == "y"))
        cut = sorted(set(round(c, 4) for c in capy))
        inside = (s[0] - sgn * 5.0, yc, (s[2] + s[3]) / 2.0)
        tag_of = cap if callable(cap) else (lambda y, z, c=cap: c)
        prev = None
        for r_i, i in enumerate(rows):
            y, z = pts[i]
            if r_i == 0:
                ys = []                                # the bottom edge is one ring edge: no points on it
            elif r_i == len(rows) - 1:
                ys = [t for t in tops if t < y - 0.05]   # the top edge: the ring's own points only
            else:
                ys = [c for c in cut if c < y - 0.5]
            row = [(-y, mesh.vert((s[0], yc - y, z)))]
            row += [(-c, mesh.vert((s[0], yc - c, z))) for c in reversed(ys)]
            row += [(c, mesh.vert((s[0], yc + c, z))) for c in ys]
            row.append((y, mesh.vert((s[0], yc + y, z))))
            if prev is not None:
                _zipper(mesh, prev, row, lambda yy, zz: tag_of(yy - yc, zz), inside)
            prev = row
    return mesh


def rbox(mesh, x0, x1, y0, y1, z0, z1, r, tag, n=2):
    """A rounded box (corners rounded in the y-z section)."""
    r = min(r, (y1 - y0) / 2.0 - 0.1, (z1 - z0) / 2.0 - 0.1)
    hw = (y1 - y0) / 2.0
    st = [(x0, hw, z0, z1, r, r), (x1, hw, z0, z1, r, r)]
    return loft(mesh, st, lambda *a: tag, n=n, cap0=tag, cap1=tag, yc=(y0 + y1) / 2.0)


def tube(mesh, pts, r, tag, n=10, ru=None, ref=(0.0, 1.0, 0.0), caps=True):
    """A round (or, with ru, elliptical: ru across along `ref`, r the other way) tube along the polyline pts; r may
    be one radius or one per point."""
    rs = r if isinstance(r, (list, tuple)) else [r] * len(pts)
    m = len(pts)
    tans = []
    for i in range(m):
        a, b = pts[max(0, i - 1)], pts[min(m - 1, i + 1)]
        tans.append(_norm(_sub(b, a)))
    u = _cross(tans[0], _cross(ref, tans[0]))
    if _dot(u, u) < 1e-8:
        u = _cross(tans[0], _cross((0.0, 0.0, 1.0), tans[0]))
    u = _norm(u)
    rings_ = []
    for i in range(m):
        t = tans[i]
        u = _norm(_sub(u, tuple(_dot(u, t) * c for c in t)))
        v = _cross(t, u)
        ra, rv = (ru if ru is not None else rs[i]), rs[i]
        rings_.append([mesh.vert((pts[i][0] + ra * math.cos(2 * math.pi * k / n) * u[0] + rv * math.sin(
            2 * math.pi * k / n) * v[0], pts[i][1] + ra * math.cos(2 * math.pi * k / n) * u[1] + rv * math.sin(
            2 * math.pi * k / n) * v[1], pts[i][2] + ra * math.cos(2 * math.pi * k / n) * u[2] + rv * math.sin(
            2 * math.pi * k / n) * v[2])) for k in range(n)])
    for i in range(m - 1):
        mid = tuple((pts[i][c] + pts[i + 1][c]) / 2.0 for c in range(3))
        for k in range(n):
            k2 = (k + 1) % n
            a, b, c_, d = rings_[i][k], rings_[i][k2], rings_[i + 1][k2], rings_[i + 1][k]
            mesh.tri(a, b, c_, tag, mid)
            mesh.tri(a, c_, d, tag, mid)
    if caps:
        for i, sgn in ((0, 1.0), (m - 1, -1.0)):
            ctr = mesh.vert(pts[i])
            ins = tuple(pts[i][c] + sgn * tans[i][c] for c in range(3))
            ring_ = [mesh.vert(mesh.v[v]) for v in rings_[i]]
            for k in range(n):
                mesh.tri(ctr, ring_[k], ring_[(k + 1) % n], tag, ins)
    return mesh


def arc_pts(cx, cz, rad, a0, a1, n, y=0.0):
    """Points on a circle in the x-z plane (angles in degrees from +x towards +z)."""
    return [(cx + rad * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y,
             cz + rad * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _area2(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2.0


def earclip(poly):
    """Triangles (index triples) of a simple counter-clockwise polygon [(u, v)]."""
    def cr(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def inside(p, a, b, c):
        return cr(a, b, p) > 1e-9 and cr(b, c, p) > 1e-9 and cr(c, a, p) > 1e-9
    idx = list(range(len(poly)))
    out = []
    while len(idx) > 3:
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = poly[i0], poly[i1], poly[i2]
            if cr(a, b, c) <= 1e-9:
                continue
            if any(inside(poly[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            out.append((i0, i1, i2))
            idx.pop(k)
            break
        else:
            raise RuntimeError("ear clipping found no ear")
    out.append(tuple(idx))
    return out


def skirt_poly(x0, x1, z0, z1, arches, n=14):
    """The side outline (x, z) of a lower body panel from x0 to x1, z0..z1, with a wheel arch bitten out of its
    bottom edge at every (axle x, axle z, arch radius) in arches; counter-clockwise."""
    pts = [(x0, z0)]
    for (ax, az, ra) in sorted(arches):
        dx = math.sqrt(ra * ra - (z0 - az) ** 2)
        a0 = math.degrees(math.atan2(z0 - az, -dx))
        a1 = math.degrees(math.atan2(z0 - az, dx))
        a0 = a0 + 360.0 if a0 < 0 else a0          # from the arch's back foot, over the top, to its front foot
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            pts.append((ax + ra * math.cos(a), az + ra * math.sin(a)))
    pts += [(x1, z0), (x1, z1), (x0, z1)]
    if _area2(pts) < 0.0:
        pts.reverse()
    return pts


def prism(mesh, poly, y0, y1, tag_y1, tag_y0, tag_wall):
    """The polygon poly [(x, z)] (counter-clockwise) extruded across from y0 to y1. tag_wall(p, q) tags the wall on
    the edge p-q. Flat shaded."""
    tris = earclip(poly)
    ym = (y0 + y1) / 2.0
    for yy, tag in ((y1, tag_y1), (y0, tag_y0)):
        vid = [mesh.vert((x, yy, z)) for (x, z) in poly]
        for a, b, c in tris:
            p = [poly[a], poly[b], poly[c]]
            mesh.tri(vid[a], vid[b], vid[c], tag, (sum(q[0] for q in p) / 3.0, ym, sum(q[1] for q in p) / 3.0))
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        dx, dz = q[0] - p[0], q[1] - p[1]
        ln = math.hypot(dx, dz)
        ins = ((p[0] + q[0]) / 2.0 - dz / ln * 0.5, ym, (p[1] + q[1]) / 2.0 + dx / ln * 0.5)   # left of p->q
        a, b = mesh.vert((p[0], y0, p[1])), mesh.vert((q[0], y0, q[1]))
        c, d = mesh.vert((q[0], y1, q[1])), mesh.vert((p[0], y1, p[1]))
        tag = tag_wall(p, q)
        mesh.tri(a, b, c, tag, ins)
        mesh.tri(a, c, d, tag, ins)
    return mesh


def _in(v, lo, hi):
    return lo < v < hi


def two_tone(z_split):
    """Side tags for a bumper loft: black below z_split (and underneath), body colour above."""
    def tag(kind, band, x, y, z):
        if kind in ("bflat", "barc") or (kind == "flank" and band == 0):
            return "trim"
        return "paint"
    return tag


# ------------------------------------------------------------------ the delivery van (5.76 m with bumpers)
VAN = {"hw": 100.0, "axf": 175.0, "axr": -165.0, "wr": 36.0, "tw": 21.0, "arch": 42.0, "zs": 34.0, "zb": 82.0}


def van_mesh():
    m = Mesh()
    hw, zb = VAN["hw"], VAN["zb"]
    ws0, ws1 = 132.0, 226.0                       # windshield, top and base (x)
    def wz(x):                                   # the windshield line, for the stations on it
        return 234.0 + (130.0 - 234.0) * (x - ws0) / (ws1 - ws0)
    st = [(-280.0, 99.0, zb, 238.0, 1.5, 12.0), (-276.0, 100.0, zb, 245.0, 1.5, 14.0),
          (-266.0, hw, zb, 248.0, 1.5, 16.0), (66.0, hw, zb, 248.0, 1.5, 16.0), (69.0, hw, zb, 248.0, 1.5, 16.0),
          (72.0, hw, zb, 248.0, 1.5, 16.0), (110.0, hw, zb, 248.0, 1.5, 16.0), (124.0, hw, zb, 242.0, 1.5, 16.0),
          (ws0, hw, zb, wz(ws0), 1.5, 15.0), (ws0 + 3.0, hw, zb, wz(ws0 + 3.0), 1.5, 15.0),
          (ws1 - 3.0, 99.0, zb, wz(ws1 - 3.0), 1.5, 14.0), (ws1, 99.0, zb, 130.0, 1.5, 14.0),
          (250.0, 98.0, zb, 124.0, 1.5, 16.0), (270.0, 96.0, zb, 118.0, 1.5, 18.0), (278.0, 94.0, zb, 114.0, 1.5, 18.0),
          (280.0, 92.0, zb, 110.0, 1.5, 18.0)]
    flank = (137.0, 140.0, 226.0, 229.0)          # cab window: belt 140, top 226, 3 cm black surround

    def side(kind, band, x, y, z):
        if kind in ("bflat", "barc"):
            return "trim"                          # underside: the arch liners
        if kind == "flank":
            if _in(x, 72.0, ws1) and band == 2:
                return "glass"
            if _in(x, 69.0, ws1) and band in (1, 3):
                return "trim"
            if _in(x, 69.0, 72.0) and band in (1, 2, 3):
                return "trim"
            return "paint"
        if kind == "tflat" and _in(x, ws0, ws1):
            return "glass" if (_in(x, ws0 + 3.0, ws1 - 3.0) and abs(y) < 82.0) else "trim"
        return "paint"
    loft(m, st, side, n=4, flank=flank, topy=(82.0,), cap0="paint", cap1="paint", crease={0, 8, 11, 15})
    # lower body: black cladding with the wheel arches on both sides, a belly between them
    arches = [(VAN["axf"], VAN["wr"], VAN["arch"]), (VAN["axr"], VAN["wr"], VAN["arch"])]
    poly = skirt_poly(-280.0, 262.0, VAN["zs"], zb, arches)
    for s in (-1.0, 1.0):
        prism(m, poly, s * 78.0, s * (hw - 1.0), "trim", "trim", lambda p, q: "trim")
    rbox(m, -276.0, 258.0, -78.0, 78.0, VAN["zs"], zb, 1.0, "trim")
    # bumpers, grille, lamps
    loft(m, [(262.0, 99.0, 30.0, 84.0, 6.0, 6.0), (282.0, 98.0, 30.0, 84.0, 6.0, 6.0), (286.0, 95.0, 31.0, 83.0, 6.0, 6.0),
             (288.0, 91.0, 32.0, 82.0, 6.0, 6.0)], two_tone(64.0), n=2, flank=(64.0,), cap0="trim",
         cap1=lambda y, z: "trim" if z < 64.0 else "paint")     # black bumper, body-colour valance over it
    loft(m, [(-288.0, 95.0, 33.0, 59.0, 5.0, 5.0), (-286.0, 98.0, 32.0, 60.0, 5.0, 5.0),
             (-282.0, 99.5, 32.0, 60.0, 5.0, 5.0), (-270.0, 99.5, 32.0, 60.0, 5.0, 5.0)], lambda *a: "trim", n=2,
         cap0="trim", cap1="trim")
    rbox(m, 278.0, 282.0, -48.0, 48.0, 86.0, 106.0, 4.0, "trim")
    for s in (-1.0, 1.0):
        rbox(m, 278.0, 281.5, min(s * 55.0, s * 84.0), max(s * 55.0, s * 84.0), 90.0, 106.0, 5.0, "head")
        rbox(m, -281.5, -279.0, min(s * 84.0, s * 97.0), max(s * 84.0, s * 97.0), 96.0, 168.0, 3.0, "tail")
        rbox(m, -280.6, -279.6, min(s * 10.0, s * 78.0), max(s * 10.0, s * 78.0), 150.0, 212.0, 6.0, "glass")
        # rub strip along the side, mirrors on stalks
        rbox(m, -262.0, 236.0, min(s * 99.0, s * 101.2), max(s * 99.0, s * 101.2), 88.0, 95.0, 1.0, "trim")
        rbox(m, 198.0, 206.0, min(s * 99.0, s * 112.0), max(s * 99.0, s * 112.0), 150.0, 156.0, 2.0, "trim")
        rbox(m, 196.0, 208.0, min(s * 108.0, s * 124.0), max(s * 108.0, s * 124.0), 140.0, 178.0, 4.0, "trim")
    rbox(m, -280.4, -279.8, -0.6, 0.6, 84.0, 236.0, 0.25, "trim", n=1)     # the rear doors' split
    return m


# ------------------------------------------------------------------ the 12 m low-floor city bus
BUS = {"hw": 127.5, "axf": 320.0, "axr": -265.0, "wr": 48.0, "tw": 32.0, "arch": 56.0, "zs": 28.0, "zb": 108.0}
BUS_DOORS = ((452.0, 572.0), (-40.0, 80.0))       # glazed double doors on the kerb side (+y)


def bus_mesh():
    m = Mesh()
    hw, zb = BUS["hw"], BUS["zb"]
    xs = {-600.0: 116.0, -598.0: 121.0, -594.0: 125.0, -586.0: 127.3, -576.0: hw, 576.0: hw, 586.0: 127.3,
          592.0: 125.0, 597.0: 120.5, 600.0: 112.0}
    for d0, d1 in BUS_DOORS:
        for x in (d0 - 3.0, d0, (d0 + d1) / 2.0 - 1.0, (d0 + d1) / 2.0 + 1.0, d1, d1 + 3.0):
            xs.setdefault(x, hw)
    st = [(x, xs[x], zb, 300.0, 3.0, 22.0 if abs(x) > 590.0 else 20.0) for x in sorted(xs)]
    flank = (120.0, 262.0, 265.0)                 # glazing band 120..262 with a black head rail to 265

    def door(x, y):
        """'glass' / 'trim' / None for the kerb side's doors at x."""
        if y <= 0.0:
            return None
        for d0, d1 in BUS_DOORS:
            mid = (d0 + d1) / 2.0
            if _in(x, d0 - 3.0, d0) or _in(x, d1, d1 + 3.0) or _in(x, mid - 1.0, mid + 1.0):
                return "trim"
            if _in(x, d0, d1):
                return "glass"
        return None

    def side(kind, band, x, y, z):
        if kind in ("bflat", "barc"):
            return "trim"
        if kind == "flank":
            if band <= 1:
                d = door(x, y)
                if d is not None:
                    return d
            if band == 1 and _in(x, -560.0, 601.0):
                return "glass"
            if band == 2 and _in(x, -560.0, 601.0):
                return "trim"
        return "paint"

    def front(y, z):
        return "glass" if _in(z, 120.0, 262.0) else ("trim" if _in(z, 262.0, 265.0) else "paint")
    loft(m, st, side, n=4, flank=flank, cap0="paint", cap1=front, crease={0, len(st) - 1})
    # lower body: graphite skirt panels (the doors glazed to the floor), the wheel arches, a belly between
    cuts = sorted({-586.0, 586.0} | {x for d0, d1 in BUS_DOORS for x in (d0 - 3.0, d0, (d0 + d1) / 2.0 - 1.0,
                                                                          (d0 + d1) / 2.0 + 1.0, d1, d1 + 3.0)})
    arches = [(BUS["axf"], BUS["wr"], BUS["arch"]), (BUS["axr"], BUS["wr"], BUS["arch"])]
    for s in (-1.0, 1.0):
        for x0, x1 in zip(cuts, cuts[1:]):
            arc = [a for a in arches if x0 < a[0] - a[2] and a[0] + a[2] < x1]
            poly = skirt_poly(x0, x1, BUS["zs"], zb, arc)
            out = door((x0 + x1) / 2.0, s) or "paint"
            prism(m, poly, s * 106.0, s * (hw - 1.0), out, "trim", lambda p, q: "trim")
    rbox(m, -592.0, 592.0, -106.0, 106.0, BUS["zs"], zb, 1.0, "trim")
    # graphite rub strips low on the sides, broken by the arches and (kerb side) the doors
    for s in (-1.0, 1.0):
        stops = [(-586.0, BUS["axr"] - BUS["arch"] - 6.0), (BUS["axr"] + BUS["arch"] + 6.0, BUS["axf"] - BUS["arch"] - 6.0),
                 (BUS["axf"] + BUS["arch"] + 6.0, 584.0)]
        if s > 0:
            for d0, d1 in BUS_DOORS:
                stops = [p for a, b in stops for p in ((a, min(b, d0 - 6.0)), (max(a, d1 + 6.0), b)) if p[1] - p[0] > 20.0]
        for a, b in stops:
            rbox(m, a, b, min(s * (hw - 1.5), s * (hw + 0.8)), max(s * (hw - 1.5), s * (hw + 0.8)), 40.0, 54.0, 1.0,
                 "skirt")
    # front and rear aprons (plan-rounded; black bumper, body colour over it), lamps, destination sign, rear glass
    # and engine grille
    loft(m, [(584.0, 127.5, 24.0, 110.0, 6.0, 6.0), (600.0, 124.0, 24.0, 110.0, 6.0, 6.0),
             (604.0, 119.0, 25.0, 109.0, 6.0, 6.0), (606.0, 112.0, 26.0, 108.0, 6.0, 6.0)], two_tone(62.0), n=2,
         flank=(62.0,), cap0="trim", cap1=lambda y, z: "trim" if z < 62.0 else "paint")
    loft(m, [(-606.0, 112.0, 26.0, 108.0, 6.0, 6.0), (-604.0, 119.0, 25.0, 109.0, 6.0, 6.0),
             (-600.0, 124.0, 24.0, 110.0, 6.0, 6.0), (-584.0, 127.5, 24.0, 110.0, 6.0, 6.0)], two_tone(60.0), n=2,
         flank=(60.0,), cap0=lambda y, z: "trim" if z < 60.0 else "paint", cap1="trim")
    rbox(m, 599.0, 601.0, -76.0, 76.0, 266.0, 294.0, 3.0, "trim")
    rbox(m, 599.0, 601.8, -70.0, 70.0, 270.0, 290.0, 2.0, "lens")
    rbox(m, -601.0, -599.5, -92.0, 92.0, 205.0, 262.0, 8.0, "glass")
    rbox(m, -601.0, -599.6, -80.0, 80.0, 122.0, 190.0, 4.0, "trim")
    for s in (-1.0, 1.0):
        rbox(m, 605.0, 607.5, min(s * 78.0, s * 104.0), max(s * 78.0, s * 104.0), 84.0, 100.0, 5.0, "head")
        rbox(m, -601.5, -599.4, min(s * 96.0, s * 111.0), max(s * 96.0, s * 111.0), 116.0, 186.0, 3.0, "tail")
        # the mirrors on their arms ahead of the windscreen
        tube(m, [(596.0, s * 100.0, 270.0), (612.0, s * 122.0, 268.0), (618.0, s * 132.0, 254.0)], 1.8, "trim", n=8)
        rbox(m, 612.0, 624.0, min(s * 124.0, s * 140.0), max(s * 124.0, s * 140.0), 206.0, 252.0, 4.0, "trim")
    # roof cooling pod
    loft(m, [(-122.0, 70.0, 299.0, 324.0, 4.0, 10.0), (-112.0, 80.0, 299.0, 327.0, 4.0, 12.0),
             (252.0, 80.0, 299.0, 327.0, 4.0, 12.0), (262.0, 70.0, 299.0, 324.0, 4.0, 10.0)], lambda *a: "paint",
         n=3, cap0="paint", cap1="paint")
    return m


# ------------------------------------------------------------------ the motorbike (parked on its stand, no rider)
MOTO = {"axf": 72.0, "axr": -73.0, "wr": 31.0, "twf": 12.0, "twr": 17.0}


def moto_mesh():
    m = Mesh()
    p = lambda *a: "paint"           # noqa: E731
    loft(m, [(-22.0, 12.0, 74.0, 96.0, 6.0, 9.0), (-18.0, 14.0, 70.0, 102.0, 7.0, 11.0), (0.0, 16.0, 68.0, 106.0, 7.0, 12.0),
             (25.0, 15.0, 70.0, 104.0, 7.0, 12.0), (40.0, 11.0, 76.0, 98.0, 6.0, 9.0), (44.0, 8.0, 82.0, 94.0, 4.0, 6.0)],
         p, n=3, cap0="paint", cap1="paint")                                       # tank
    loft(m, [(-80.0, 11.0, 80.0, 92.0, 4.0, 6.0), (-70.0, 13.0, 76.0, 95.0, 5.0, 7.0), (-25.0, 14.0, 74.0, 97.0, 5.0, 7.0),
             (-15.0, 12.0, 78.0, 97.0, 5.0, 6.0)], lambda *a: "trim", n=3, cap0="trim", cap1="trim")   # seat
    loft(m, [(-105.0, 6.0, 84.0, 92.0, 3.0, 4.0), (-96.0, 9.0, 80.0, 95.0, 4.0, 5.0), (-75.0, 11.0, 76.0, 94.0, 5.0, 6.0)],
         p, n=3, cap0="paint", cap1="paint")                                       # tail
    rbox(m, -70.0, -25.0, -13.0, 13.0, 62.0, 78.0, 4.0, "paint")                    # side panels
    rbox(m, -18.0, 32.0, -17.0, 17.0, 30.0, 54.0, 6.0, "trim")                      # crankcase
    rbox(m, -6.0, 24.0, -11.0, 11.0, 52.0, 70.0, 3.0, "chrome")                     # barrel
    for zf in (55.0, 59.0, 63.0, 67.0):
        rbox(m, -8.0, 26.0, -13.5, 13.5, zf, zf + 1.4, 0.6, "chrome", n=1)         # its cooling fins
    tube(m, [(5.0, 16.0, 42.0), (5.0, 20.0, 42.0)], 12.0, "chrome", n=14)          # clutch cover
    tube(m, [(52.0, 0.0, 98.0), (10.0, 0.0, 90.0), (-20.0, 0.0, 72.0), (-24.0, 0.0, 48.0)], 3.5, "trim", n=8)
    tube(m, [(50.0, 0.0, 92.0), (34.0, 0.0, 46.0), (20.0, 0.0, 30.0)], 3.0, "trim", n=8)
    tube(m, [(48.0, 0.0, 90.0), (56.0, 0.0, 110.0)], 4.5, "trim", n=10)             # steering head
    rbox(m, 50.0, 60.0, -12.0, 12.0, 100.0, 106.0, 2.0, "trim")                     # top clamp
    for s in (-1.0, 1.0):
        tube(m, [(56.5, s * 8.0, 108.0), (64.5, s * 8.0, 70.0)], 2.6, "chrome", n=10)   # fork stanchions
        tube(m, [(64.5, s * 8.0, 72.0), (72.5, s * 8.0, 31.0)], 3.8, "trim", n=10)      # fork lowers
        tube(m, [(-24.0, s * 9.0, 44.0), (-73.0, s * 9.0, 31.0)], 3.0, "trim", n=8)     # swingarm
        tube(m, [(-50.0, s * 9.0, 40.0), (-30.0, s * 9.0, 76.0)], 2.5, "chrome", n=8)   # shock
        tube(m, [(52.0, s * 24.0, 110.0), (54.0, s * 28.0, 128.0)], 0.8, "trim", n=6)   # mirror stalk
        rbox(m, 52.0, 56.0, min(s * 24.0, s * 34.0), max(s * 24.0, s * 34.0), 126.0, 133.0, 2.0, "trim")
        tube(m, [(-10.0, s * 16.0, 38.0), (-10.0, s * 25.0, 38.0)], 1.5, "trim", n=6)   # footpegs
        tube(m, [(-12.0, s * 10.0, 34.0), (-16.0, s * 12.0, 0.6)], 1.8, "trim", n=6)    # centre stand
        tube(m, [(52.0, s * 30.0, 111.0), (52.5, s * 37.0, 112.0)], 2.2, "trim", n=8)   # grips
    tube(m, [(52.0, -32.0, 111.0), (50.0, -26.0, 110.0), (54.0, -12.0, 108.0), (54.0, 12.0, 108.0), (50.0, 26.0, 110.0),
             (52.0, 32.0, 111.0)], 1.6, "trim", n=8)                                # handlebar
    tube(m, [(60.0, 0.0, 94.0), (70.0, 0.0, 94.0)], 9.5, "trim", n=16)             # headlamp shell
    tube(m, [(69.5, 0.0, 94.0), (71.0, 0.0, 94.0)], 8.0, "head", n=16)             # headlamp
    tube(m, arc_pts(MOTO["axf"], MOTO["wr"], 36.0, 35.0, 145.0, 10), 2.0, "paint", n=10, ru=7.0)    # front guard
    tube(m, arc_pts(MOTO["axr"], MOTO["wr"], 36.0, 55.0, 125.0, 8), 2.0, "trim", n=10, ru=8.0)      # hugger
    tube(m, [(10.0, -14.0, 36.0), (-15.0, -16.0, 30.0), (-45.0, -17.0, 38.0)], 3.5, "chrome", n=10)  # exhaust
    tube(m, [(-45.0, -17.0, 38.0), (-60.0, -17.0, 42.0), (-92.0, -17.0, 51.0), (-96.0, -17.0, 52.0)],
         [4.0, 6.5, 6.0, 4.0], "chrome", n=14)                                     # silencer
    rbox(m, -107.0, -104.5, -6.0, 6.0, 86.0, 91.0, 1.5, "tail")
    return m


# ------------------------------------------------------------------ the taxi's roof sign
def taxi_sign_mesh():
    m = Mesh()
    rbox(m, -12.0, 12.0, -30.0, 30.0, 0.0, 3.0, 1.4, "trim")
    loft(m, [(-9.0, 26.0, 2.0, 15.0, 1.0, 5.0), (9.0, 26.0, 2.0, 15.0, 1.0, 5.0)], lambda *a: "lens", n=3,
         cap0="lens", cap1="lens")
    return m


GEN = {"Van": van_mesh, "Bus": bus_mesh, "Moto": moto_mesh, "TaxiSign": taxi_sign_mesh}


# ------------------------------------------------------------------ Unreal assets
def save_mesh(name, verts, tris):
    """A static mesh asset ASSETS/SM_Vehx_<name> from raw triangles, wound outward already (street_traffic.py's
    build_mesh winding: the description takes them as a, c, b)."""
    path = "%s/SM_Vehx_%s" % (ASSETS, name)
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    sm = unreal.load_asset(path) or tools.create_asset("SM_Vehx_" + name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError("could not create mesh " + path)
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(verts))
    d.reserve_new_vertex_instances(len(verts))
    d.reserve_new_triangles(len(tris))
    vi = []
    for (x, y, z) in verts:
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(0.0, 0.0), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in tris:
        d.create_triangle(pg, [vi[a], vi[c], vi[b]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    for _ in range(max(sm.get_num_sections(0), 1) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


MESHES = {}        # ISM key -> (mesh asset, material, casts shadow)
MATS = {}
GEN_MESH = {}      # (vehicle, tag) -> mesh asset


def load_assets():
    missing = []

    def need(path):
        a = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if a is None:
            missing.append(path)
        return a
    paints = sorted({n for t in (PAINT_STD, PAINT_LUX, VAN_PAINT, BUS_PAINT, MOTO_PAINT) for n, _ in t} | {"graphite"})
    for n in paints:
        MATS["paint_" + n] = need(TRAF + "M_Traf_Paint_" + n)
    for key, name in (("glass", "Glass"), ("trim", "Trim"), ("plate", "Plate"), ("chrome", "Chrome"),
                      ("head", "Head"), ("tail", "Tail"), ("lens", "Lens"), ("tyre", "Tyre"), ("rim_std", "Rim_std"),
                      ("rim_lux", "Rim_lux")):
        MATS[key] = need(TRAF + "M_Traf_" + name)
    car = {}
    for kind in KINDS:
        car[kind] = [need("%sSM_Traf_%s_%s" % (TRAF, part, kind)) for part in ("Body", "Glass", "Trim")]
    wheel = {w: (need(TRAF + "SM_Traf_Tyre_" + w), need(TRAF + "SM_Traf_Rim_" + w)) for w in ("std", "lux")}
    if missing:
        raise RuntimeError("street_traffic.py's assets are missing (run it first): " + ", ".join(missing[:8]))
    MATS["logo"] = unreal.load_asset(LOGO_MAT) if unreal.EditorAssetLibrary.does_asset_exist(LOGO_MAT) else None
    if MATS["logo"] is None:
        log("note: %s is missing: the fleet vans go without the logo" % LOGO_MAT)
    for kind in KINDS:
        for n in paints:
            MESHES["body_%s_%s" % (kind, n)] = (car[kind][0], MATS["paint_" + n], True)
        MESHES["glass_" + kind] = (car[kind][1], MATS["glass"], True)
        MESHES["trim_" + kind] = (car[kind][2], MATS["trim"], True)
    for w in ("std", "lux"):
        MESHES["tyre_" + w] = (wheel[w][0], MATS["tyre"], True)
        MESHES["rim_" + w] = (wheel[w][1], MATS["rim_" + w], False)
    cube, cyl = unreal.load_asset(CUBE), unreal.load_asset(CYL)
    MESHES["head"] = (cube, MATS["head"], False)
    MESHES["tail"] = (cube, MATS["tail"], False)
    MESHES["plate"] = (cube, MATS["plate"], False)
    MESHES["badge_cyl"] = (cyl, MATS["chrome"], False)
    MESHES["badge_cube"] = (cube, MATS["chrome"], False)
    if MATS["logo"] is not None:
        MESHES["logo"] = (unreal.load_asset(PLANE), MATS["logo"], False)
    # the generated vehicles: one mesh per material
    tag_mat = {"glass": "glass", "trim": "trim", "head": "head", "tail": "tail", "lens": "lens", "chrome": "chrome",
               "skirt": "paint_graphite"}
    made = []
    for name, fn in GEN.items():
        parts = fn().split()
        for tag, (vs, ts) in sorted(parts.items()):
            sm = save_mesh("%s_%s" % (name, tag), vs, ts)
            made.append("SM_Vehx_%s_%s (%d tris)" % (name, tag, len(ts)))
            GEN_MESH[(name, tag)] = sm
            if tag == "paint":
                for n in paints:
                    MESHES["%s_paint_%s" % (name.lower(), n)] = (sm, MATS["paint_" + n], True)
            else:
                MESHES["%s_%s" % (name.lower(), tag)] = (sm, MATS[tag_mat[tag]], tag not in ("head", "tail", "lens"))
    log("meshes made in %s: %s" % (ASSETS, ", ".join(made)))


def spawn_isms():
    so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for key in sorted(PARTS):
        mesh, mat, shadow = MESHES[key]
        a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
        a.set_actor_label(PREFIX + key)
        a.set_folder_path(FOLDER)
        root = so.k2_gather_subobject_data_for_instance(a)[0]
        res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                   new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
        handle = res[0] if isinstance(res, tuple) else res
        comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
        comp.set_static_mesh(mesh)
        comp.set_material(0, mat)
        if not shadow:
            comp.set_editor_property("cast_shadow", False)
        a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the ISM or PIE aborts
        comp.set_mobility(unreal.ComponentMobility.STATIC)
        comp.add_instances(list(PARTS[key]), False, True)


# ------------------------------------------------------------------ assembling a vehicle's parts
def put(key, v, lx, ly, lz, sx=1.0, sy=1.0, sz=1.0, pitch=0.0, roll=0.0, yaw=0.0):
    c, s = math.cos(math.radians(v["yaw"])), math.sin(math.radians(v["yaw"]))
    t = unreal.Transform(unreal.Vector(v["x"] + c * lx - s * ly, v["y"] + s * lx + c * ly, v["z"] + lz),
                         unreal.Rotator(roll=roll, pitch=pitch, yaw=v["yaw"] + yaw), unreal.Vector(sx, sy, sz))
    PARTS.setdefault(key, []).append(t)


def put_box(key, v, lx, ly, lz, L_, W_, H_, pitch=0.0, roll=0.0):
    put(key, v, lx, ly, lz, L_ / 100.0, W_ / 100.0, H_ / 100.0, pitch=pitch, roll=roll)


def wheel(v, w, lx, ly, wr, tw):
    put_box("tyre_" + w, v, lx, ly, wr, 2.0 * wr, tw, 2.0 * wr)
    put_box("rim_" + w, v, lx, ly, wr, 2.0 * wr, tw, 2.0 * wr)


def put_badge(shape, v, lx, lz):
    if shape in ("disc", "oval"):
        put_box("badge_cyl", v, lx, 0.0, lz, 8.0 if shape == "disc" else 12.0, 8.0 if shape == "disc" else 7.0, 1.2,
                pitch=90.0)
    elif shape == "diamond":
        put_box("badge_cube", v, lx, 0.0, lz, 1.2, 9.0, 9.0, roll=45.0)
    elif shape == "twin":
        for ly in (-3.5, 3.5):
            put_box("badge_cube", v, lx, ly, lz, 1.2, 2.4, 9.0)
    elif shape == "bar":
        put_box("badge_cube", v, lx, 0.0, lz, 1.2, 20.0, 3.0)
    else:
        put_box("badge_cube", v, lx, 0.0, lz, 1.2, 8.0, 8.0)


def build_car(v):
    kind = v["kind"]
    k = KINDS[kind]
    half, bw, ax, tw, wr = k["len"] / 2.0, k["bw"], k["ax"], k["tw"], k["wr"]
    put("body_%s_%s" % (kind, v["paint"]), v, 0.0, 0.0, 0.0)
    put("glass_" + kind, v, 0.0, 0.0, 0.0)
    put("trim_" + kind, v, 0.0, 0.0, 0.0)
    for s in (-1.0, 1.0):
        for lx in (-ax, ax):
            wheel(v, k["wheel"], lx, s * (bw + 1.0 - tw / 2.0), wr, tw)
    hx, hz, hh = k["head"]
    tx, tz, th = k["tail"]
    for ly in (-k["hy"], k["hy"]):
        put_box("head", v, hx, ly, hz, 6.0, k["lw"], hh)
        put_box("tail", v, tx, ly, tz, 4.0, k["lw"], th)
    zf, zr = k["plate"]
    if zf is not None:
        put_box("plate", v, half + 0.6, 0.0, zf, 1.2, 52.0, 11.0)
    put_box("plate", v, -half - 0.6, 0.0, zr, 1.2, 52.0, 11.0)
    bf, br = k["badge"]
    put_badge(v["badge"], v, half + 0.8, bf)
    put_badge(v["badge"], v, -half - 0.8, br)
    if k["wm"] is not None:
        put_box("badge_cube", v, -half - 0.7, 0.0, k["wm"], 1.0, 4.2 * WORDMARK[kind], 2.2)
    if v.get("taxi"):
        rx, rz = k["roof"]
        put("taxisign_trim", v, rx, 0.0, rz - 1.5)
        put("taxisign_lens", v, rx, 0.0, rz - 1.5)


def build_van(v):
    put("van_paint_" + v["paint"], v, 0.0, 0.0, 0.0)
    for tag in ("glass", "trim", "head", "tail"):
        put("van_" + tag, v, 0.0, 0.0, 0.0)
    for lx in (VAN["axf"], VAN["axr"]):
        for s in (-1.0, 1.0):
            wheel(v, "std", lx, s * (VAN["hw"] + 1.0 - VAN["tw"] / 2.0), VAN["wr"], VAN["tw"])
    put_box("plate", v, 288.6, 0.0, 57.0, 1.2, 52.0, 11.0)
    put_box("plate", v, -288.6, 0.0, 46.0, 1.2, 52.0, 11.0)
    if v.get("fleet") and "logo" in MESHES:
        w = 124.0
        for s in (-1.0, 1.0):           # the engine plane faces +z, image U along +x: roll 90 and yaw face - 90
            put("logo", v, -86.0, s * (VAN["hw"] + 0.7), 170.0, w / 100.0, w * LOGO_ASPECT / 100.0, 1.0,
                roll=90.0, yaw=0.0 if s > 0 else 180.0)


def build_bus(v):
    put("bus_paint_" + v["paint"], v, 0.0, 0.0, 0.0)
    for tag in ("skirt", "glass", "trim", "head", "tail", "lens"):
        put("bus_" + tag, v, 0.0, 0.0, 0.0)
    for lx in (BUS["axf"], BUS["axr"]):
        for s in (-1.0, 1.0):
            wheel(v, "std", lx, s * (BUS["hw"] + 1.0 - BUS["tw"] / 2.0), BUS["wr"], BUS["tw"])
    put_box("plate", v, 606.6, 0.0, 50.0, 1.2, 52.0, 11.0)
    put_box("plate", v, -606.6, 0.0, 52.0, 1.2, 52.0, 11.0)


def build_moto(v):
    put("moto_paint_" + v["paint"], v, 0.0, 0.0, 0.0)
    for tag in ("trim", "chrome", "head", "tail"):
        put("moto_" + tag, v, 0.0, 0.0, 0.0)
    wheel(v, "lux", MOTO["axf"], 0.0, MOTO["wr"], MOTO["twf"])
    wheel(v, "lux", MOTO["axr"], 0.0, MOTO["wr"], MOTO["twr"])


BUILD = {"car": build_car, "van": build_van, "bus": build_bus, "moto": build_moto}


# ------------------------------------------------------------------ picking vehicles
def pick_car(r, taxi=False):
    if taxi:
        kind = wchoice(r, TAXI_KINDS)
        return {"type": "car", "kind": kind, "paint": "white", "badge": r.choice(BADGES["std"]), "taxi": True}
    lux = r.random() < LUX_SHARE
    kind = wchoice(r, LUX_KINDS if lux else STD_KINDS)
    return {"type": "car", "kind": kind, "paint": wchoice(r, PAINT_LUX if lux else PAINT_STD),
            "badge": r.choice(BADGES[kind] if kind in BADGES else BADGES["std"])}


def pick_van(r):
    paint = wchoice(r, VAN_PAINT)
    return {"type": "van", "kind": "van", "paint": paint, "fleet": paint == "white" and r.random() < FLEET_SHARE}


def pick_bus(r):
    return {"type": "bus", "kind": "bus", "paint": wchoice(r, BUS_PAINT)}


def pick_moving(r, outer):
    x = r.random()
    if outer and x < 0.035 and COUNTS["bus"] < 34:
        return pick_bus(r)
    if x < 0.12 + (0.06 if outer else 0.0) and COUNTS["van"] < 90:
        return pick_van(r)
    if x < 0.30 and COUNTS["taxi"] < 90:
        return pick_car(r, taxi=True)
    return pick_car(r)


def pick_parked(r):
    x = r.random()
    if x < 0.12 and COUNTS["van"] < 90:
        return pick_van(r)
    if x < 0.15 and COUNTS["taxi"] < 90:
        return pick_car(r, taxi=True)
    return pick_car(r)


def spec(v):
    return SPEC[v["kind"]] if v["type"] == "car" else SPEC[v["type"]]


# ------------------------------------------------------------------ placing one vehicle
def footprint(x, y, yaw, front, rear, hw):
    """World corners of the rectangle -rear..front by -hw..hw around (x, y) at yaw."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return [(x + c * lx - s * ly, y + s * lx + c * ly) for lx, ly in ((front, hw), (front, -hw), (-rear, -hw),
                                                                      (-rear, hw))]


def bbox(pts):
    return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))


def road_height(x, y, yaw, sp, what):
    """The road under the vehicle, read with clear.ground() at its centre and wheels. A reading well above the
    asphalt is something over it (a tree's crown, a lamp head, another car: the clear check judges those), so only
    the readings at the road's height count; None (logged) when none is, or they disagree by more than 6 cm."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    ax, hy = min(sp["ax"], sp["front"] - 10.0, sp["rear"] - 10.0), min(sp["hw"] - 20.0, 80.0)
    zs = []
    for lx, ly in ((0.0, 0.0), (ax, hy), (ax, -hy), (-ax, hy), (-ax, -hy)):
        z = CLEAR.ground(x + c * lx - s * ly, y + s * lx + c * ly)
        if z is not None and abs(z - ROAD_Z) < ROAD_TOL:
            zs.append(z)
    if not zs or max(zs) - min(zs) > 6.0:
        log("skip %s: no road under it (ground read %s)" % (what, ", ".join("%.0f" % z for z in zs) or "nothing"))
        COUNTS["off_road"] += 1
        return None
    return max(zs)


def place(v, x, y, yaw, role, seg, margin, lane=None, quiet=False):
    """Check, build and claim one vehicle; quiet: don't log a blocked spot (the caller tries others)."""
    sp = spec(v)
    what = "%s %s (%s) at (%.0f, %.0f)" % (v["kind"], role, seg, x, y)
    z = ROAD_Z
    x0, x1, y0, y1 = bbox(footprint(x, y, yaw, sp["front"], sp["rear"], sp["hw"]))
    boxes = [(x0, x1, y0, y1, z, z + sp["h"])]
    if v["type"] == "bus":
        px0, px1, py0, py1 = bbox(footprint(x + math.cos(math.radians(yaw)) * (BUS_POD[0] + BUS_POD[1]) / 2.0,
                                            y + math.sin(math.radians(yaw)) * (BUS_POD[0] + BUS_POD[1]) / 2.0, yaw,
                                            (BUS_POD[1] - BUS_POD[0]) / 2.0, (BUS_POD[1] - BUS_POD[0]) / 2.0,
                                            BUS_POD[2]))
        boxes.append((px0, px1, py0, py1, z + sp["h"], z + BUS_POD[3]))
    for b in boxes:
        if not CLEAR.is_clear(b[0], b[1], b[2], b[3], b[4] + 4.0, b[5], margin=margin, what="" if quiet else what):
            if not quiet:
                COUNTS["skipped"] += 1
            return False
    z = road_height(x, y, yaw, sp, what)
    if z is None:
        return False
    boxes = [(b[0], b[1], b[2], b[3], b[4] - ROAD_Z + z, b[5] - ROAD_Z + z) for b in boxes]
    v.update(x=x, y=y, z=z, yaw=yaw)
    BUILD[v["type"]](v)
    for b in boxes:
        CLEAR.claim(*b)
    PLAN.append(dict(v, role=role, seg=seg, lane=lane, front=sp["front"], rear=sp["rear"], hw=sp["hw"], bhw=sp["bhw"],
                     h=sp["h"]))
    COUNTS["taxi" if v.get("taxi") else v["type"]] += 1
    return True


# ------------------------------------------------------------------ the streets
def segments():
    """Every stretch of carriageway between two junctions (or a junction and a dead end): axis 'y' (an avenue, the
    street centre at x = c) or 'x' (a cross street, y = c), s0..s1 along it, and the pad each end keeps."""
    avs = sorted(city_plan.AVENUES, key=lambda a: a[0])
    crs = sorted(city_plan.CROSS_STREETS, key=lambda c: c[2])
    out = []
    for ai, (x0, x1, y0, y1) in enumerate(avs):
        cuts = [c for c in crs if c[0] <= x0 and c[1] >= x1]
        for k in range(len(cuts) - 1):
            out.append({"axis": "y", "c": (x0 + x1) / 2.0, "s0": cuts[k][3], "s1": cuts[k + 1][2], "dead0": False,
                        "dead1": False, "name": "avenue %d block %d" % (ai, k)})
    for ci, (x0, x1, y0, y1) in enumerate(crs):
        cuts = [a for a in avs if a[2] <= y0 and a[3] >= y1]
        n0 = len(out)
        if cuts and cuts[0][0] > x0 + 1.0:
            out.append({"axis": "x", "c": (y0 + y1) / 2.0, "s0": x0, "s1": cuts[0][0], "dead0": True, "dead1": False,
                        "name": "cross %d west end" % ci})
        for k in range(len(cuts) - 1):
            out.append({"axis": "x", "c": (y0 + y1) / 2.0, "s0": cuts[k][1], "s1": cuts[k + 1][0], "dead0": False,
                        "dead1": False, "name": "cross %d block %d" % (ci, k)})
        if cuts and cuts[-1][1] < x1 - 1.0:
            out.append({"axis": "x", "c": (y0 + y1) / 2.0, "s0": cuts[-1][1], "s1": x1, "dead0": False, "dead1": True,
                        "name": "cross %d east end" % ci})
        for sg in out[n0:]:
            sg["median"] = abs(sg["c"] - AXIS_Y) < 1.0
    return out


def heading(seg, d):
    """yaw and the side of the axis (sign of the offset) of traffic going d (+1 up s, -1 down) on seg, driving on
    the right: +y is right of +x, so eastbound keeps the +y half and northbound the -x half."""
    if seg["axis"] == "x":
        return (0.0 if d > 0 else 180.0), (1.0 if d > 0 else -1.0)
    return (90.0 if d > 0 else 270.0), (-1.0 if d > 0 else 1.0)


def at(seg, s, off):
    return (s, seg["c"] + off) if seg["axis"] == "x" else (seg["c"] + off, s)


def span(seg, pad):
    lo = seg["s0"] + (END_PAD if seg["dead0"] else pad)
    hi = seg["s1"] - (END_PAD if seg["dead1"] else pad)
    return lo, hi


def on_median(seg, a, b):
    """True when a..b along an AXIS stretch overlaps city_plazas.py's median (its footprint plus its own margin);
    the inner lane's centre (187.5) is inside the median's half width, the kerb lane (562.5) is clear of it."""
    lo, hi = min(a, b), max(a, b)
    return hi > seg["s0"] + MEDIAN_END and lo < seg["s1"] - MEDIAN_END


def fill_lane(seg, d, li):
    """One moving lane of one stretch: sometimes a queue at the stop bar ahead (1.5-2.8 m gaps), then open road."""
    yaw, side = heading(seg, d)
    lo, hi = span(seg, JPAD_MOVE)
    room = hi - lo
    outer = li == 1
    u = rng.uniform(8.0, 60.0) if rng.random() < 0.45 else rng.uniform(1500.0, 4500.0)
    queue = rng.randint(1, 4) if u < 100.0 else 0
    while True:
        v = pick_moving(rng, outer)
        sp = spec(v)
        if u + sp["front"] + sp["rear"] > room:
            break
        uc = u + sp["front"]                                  # distance of its centre from the far end
        s = hi - uc if d > 0 else lo + uc
        x, y = at(seg, s, side * (LANES[li] + rng.uniform(-JITTER, JITTER)))
        if li == 0 and seg.get("median") and on_median(seg, s - max(sp["front"], sp["rear"]) - 30.0,
                                                     s + max(sp["front"], sp["rear"]) + 30.0):
            COUNTS["median"] += 1                             # the AXIS inner lane is under job 25's median here
        else:
            place(v, x, y, yaw + rng.uniform(-0.6, 0.6), "moving", seg["name"], 30.0, lane=(d, li))
        u += sp["front"] + sp["rear"]
        if queue > 1:
            queue -= 1
            u += rng.uniform(150.0, 280.0)
        else:
            queue = 0
            u += rng.uniform(1600.0, 5200.0)


def fill_kerb(seg, d):
    yaw, side = heading(seg, d)
    lo, hi = span(seg, JPAD_PARK)
    s = lo + rng.uniform(0.0, 500.0)
    while True:
        if rng.random() < 0.30:
            s += rng.uniform(500.0, 1000.0)                    # an empty bay
            continue
        v = pick_parked(rng)
        sp = spec(v)
        ln = sp["front"] + sp["rear"]
        if s + ln > hi:
            break
        sc = s + (sp["rear"] if d > 0 else sp["front"])
        x, y = at(seg, sc, side * (PARK_C + rng.uniform(-6.0, 6.0)))
        place(v, x, y, yaw + rng.uniform(-1.2, 1.2), "parked", seg["name"], 40.0)
        s += ln + rng.uniform(70.0, 220.0)


def shelter_stops():
    """Where job 27 (city_furniture.shelter_pass) puts its bus shelters: mid-block between the cross streets, the
    even gaps on each avenue's west sidewalk and the odd gaps on its east sidewalk."""
    cuts = sorted((c[2], c[3]) for c in city_plan.CROSS_STREETS)
    mids = [(cuts[i][1] + cuts[i + 1][0]) / 2.0 for i in range(len(cuts) - 1)]
    for (ax0, ax1, ay0, ay1) in city_plan.AVENUES:
        for k, y in enumerate(mids):
            if ay0 < y < ay1:
                yield (ax0 + ax1) / 2.0, y, k % 2 == 0


STOP_DOOR = (BUS_DOORS[0][0] + BUS_DOORS[0][1]) / 2.0    # the front door's centre, bus-local x


STOP_SLIDE = (0.0, -150.0, 150.0, -300.0, 300.0, -450.0, 450.0, -600.0, 600.0)   # door this far from the shelter


def build_bus_stops():
    """A bus pulled in at the kerb beside every job 27 shelter, front door at the shelter (or up to 6 m either way
    when a parked car holds the spot), heading with the traffic on that side; the stop's kerb (4 m behind the bus to
    3 m ahead) is kept clear of parked cars."""
    for xm, ym, west in shelter_stops():
        d = 1.0 if west else -1.0                 # the west kerb carries the northbound traffic
        yaw = 90.0 if west else 270.0
        xc = xm - STOP_C if west else xm + STOP_C
        name = "bus stop at (%.0f, %.0f)" % (xm + (-HALF if west else HALF), ym)
        bus = pick_bus(rng)
        yc = ym - d * STOP_DOOR                   # door at the shelter, unless a slide finds the room
        for k, slide in enumerate(STOP_SLIDE):
            if place(bus, xc, yc + slide, yaw, "stop", name, 20.0, quiet=k < len(STOP_SLIDE) - 1):
                yc += slide
                break
        k0 = xm - HALF if west else xm + PARK_LINE
        k1 = xm - PARK_LINE if west else xm + HALF
        s0, s1 = sorted((yc - d * (SPEC["bus"]["rear"] + 400.0), yc + d * (SPEC["bus"]["front"] + 300.0)))
        CLEAR.claim(k0, k1, s0, s1, ROAD_Z, ROAD_Z + 250.0)


def build_motos(target=12):
    """A few motorbikes parked in twos and threes, back wheel to the kerb, turned 30 degrees off square towards the
    traffic. Angled bikes overlap in plan boxes, so each group is checked and claimed as one box."""
    mrng = random.Random(28029)
    segs = segments()
    sp = SPEC["moto"]
    tries = 0
    while COUNTS["moto"] < target and tries < 60:
        tries += 1
        seg = mrng.choice(segs)
        d = mrng.choice((1.0, -1.0))
        yaw_t, side = heading(seg, d)
        lo, hi = span(seg, JPAD_PARK)
        n = mrng.randint(2, 3)
        if hi - lo < 300.0 + 115.0 * n:
            continue
        s0 = mrng.uniform(lo + 150.0, hi - 150.0 - 115.0 * (n - 1))
        ox, oy = (-side, 0.0) if seg["axis"] == "y" else (0.0, -side)      # from the kerb out into the road
        tx, ty = math.cos(math.radians(yaw_t)), math.sin(math.radians(yaw_t))
        c30, s30 = math.cos(math.radians(30.0)), math.sin(math.radians(30.0))
        yaw = math.degrees(math.atan2(oy * c30 + ty * s30, ox * c30 + tx * s30))
        off = HALF - 18.0 - sp["rear"] * c30 - sp["hw"] * s30              # back corner 18 cm off the kerb face
        name = seg["name"]
        bikes = [at(seg, s0 + d * i * 115.0, side * off) for i in range(n)]
        corners = [p for (x, y) in bikes for p in footprint(x, y, yaw, sp["front"], sp["rear"], sp["hw"])]
        x0, x1, y0, y1 = bbox(corners)
        if not CLEAR.is_clear(x0, x1, y0, y1, ROAD_Z + 4.0, ROAD_Z + sp["h"], margin=15.0,
                              what="%d motorbikes (%s) at (%.0f, %.0f)" % (n, name, bikes[0][0], bikes[0][1])):
            COUNTS["skipped"] += 1
            continue
        zs = [road_height(x, y, yaw, sp, "motorbike (%s) at (%.0f, %.0f)" % (name, x, y)) for (x, y) in bikes]
        if None in zs:
            continue
        z = max(zs)
        for (x, y), zb in zip(bikes, zs):
            v = {"type": "moto", "kind": "moto", "paint": wchoice(mrng, MOTO_PAINT), "x": x, "y": y, "z": zb,
                 "yaw": yaw}
            build_moto(v)
            PLAN.append(dict(v, role="parked", seg=name, lane=None, front=sp["front"], rear=sp["rear"], hw=sp["hw"],
                             bhw=sp["bhw"], h=sp["h"], group=tries))
            COUNTS["moto"] += 1
        CLEAR.claim(x0, x1, y0, y1, z, z + sp["h"])
    log("city_vehicles: %d motorbikes in %d tries" % (COUNTS["moto"], tries))


def build_traffic():
    for seg in segments():
        for d in (1.0, -1.0):
            for li in (0, 1):
                fill_lane(seg, d, li)


def build_parked():
    for seg in segments():
        for d in (1.0, -1.0):
            fill_kerb(seg, d)


def main():
    log("city_vehicles: start (prefix %s, folder %s)" % (PREFIX, FOLDER))
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    removed = 0
    for a in list(eas.get_all_level_actors()):
        label = a.get_actor_label()
        if label.startswith(PREFIX):
            try:
                eas.destroy_actor(a)
                removed += 1
            except Exception as ex:
                log("destroy failed for %s: %s" % (label, ex))
    log("city_vehicles: removed %d actors with prefix %s" % (removed, PREFIX))

    global CLEAR
    CLEAR = city_clear.Clearance(own_prefix=PREFIX, log=log)

    load_assets()
    build_bus_stops()
    build_motos()
    build_traffic()
    build_parked()
    spawn_isms()
    n_inst = sum(len(v) for v in PARTS.values())
    kinds = {}
    for p in PLAN:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    fleet = sum(1 for p in PLAN if p.get("fleet"))
    log("city_vehicles: done: %d part actors, %d instances, counts %s, by kind %s, %d fleet vans"
        % (len(PARTS), n_inst, dict(COUNTS), kinds, fleet))


try:
    main()
except Exception:
    log("city_vehicles ERROR:\n" + traceback.format_exc())
finally:
    txt = os.path.splitext(__file__)[0] + ".txt"
    with open(txt, "w") as fh:
        fh.write("\n".join(LOG_LINES) + "\n")
    print("city_vehicles: log wrote %s" % txt)
