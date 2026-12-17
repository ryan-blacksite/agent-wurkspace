"""twin_a_life: ground life and lights round Ryan's twin towers: the plaza court, the venues, seating, crowds.

Ryan (Dec 15, in words): "Ground floors 1-3: glass storefronts with clubs, bars, restaurants, outdoor seating,
crowds; a sunken plaza with wide stairs between them; escalators into the podium ... warm interior light."

What it builds, on each lot (label prefix TWIN_LIFE_, folder City/Twin/Life):
- The plaza between the towers (the 15 m strip of each lot on the AXIS boulevard side, either side of the street,
  under the mall bridge). The court in the middle stays at street level; two dining terraces stand 1.05 m above
  it, each with a 9.5 m wide stair down into the court and a 6 m stair to the shopfront walk, so the court reads
  as the sunken plaza between them. It can't be dug below the street: the lot pad, the ground slab and the
  street belong to other jobs and may not be cut. Dark paving bands, two mirror pools with jets flanking the
  court escalators, palms in steel planters along the street edge, benches, bollard lights, lamp posts.
- Outdoor seating: tables and chairs under square umbrellas on both terraces, a terrace bar on each, festoon
  lights over them.
- 19 venues per lot behind the podium's real doorways (clubs, bars, restaurants, cafes with invented names): a
  sign board with a lit name and a neon line over each door, and inside each unit a lit back wall, a bar counter
  with a glowing base, bottle shelves, tables and chairs; the clubs get a lit dance floor, a screen wall, neon
  on the ceilings of storeys 1-3, and a rope line outside.
- Crowds (Ryan asked for them): about 190 simple standing and seated figures per lot, in groups in the court, on
  the terraces, queueing at the club doors, inside the venues and on the mall bridge's lower deck.
- A tower name over each entrance portal, and a few warm point lights (no shadows) in the court and terraces.
On start it destroys only TWIN_LIFE_ actors. Run after twin_a_podium.py. Nothing outside the lots is touched
(the figures on the mall bridge stand on the bridge's own deck). Nothing is saved.

Run:  py "Scripts/twin_a_life.py"     Log: twin_a_life.txt
"""
import importlib
import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import twin_kit as K  # noqa: E402
importlib.reload(K)

P = K.ROOT + "LIFE_"
F = K.F
XC, Z0, ST, SLAB = K.XC, K.Z0, K.ST, K.SLAB
PX0, PX1, PV0, PV1 = K.PX0, K.PX1, K.PV0, K.PV1
DECK_H = 105.0
DV0, DV1 = 200.0, 1000.0                      # the terraces' v range
WEST = (K.LOT_X0 + 400.0, XC - 1500.0)        # terrace x ranges
EAST = (XC + 1500.0, K.LOT_X1 - 400.0)
CLOTH = ["cloth_navy", "cloth_black", "cloth_white", "cloth_red", "cloth_tan", "cloth_olive", "cloth_denim",
         "cloth_pink"]
SKIN = ["skin_a", "skin_b", "skin_c"]
NAMES = {
    "club": ["VELVET STATIC", "NOCTURNE", "HALO ROOM", "AFTERGLOW", "PRISM", "LOW ORBIT", "SUBLEVEL", "MIRAGE"],
    "bar": ["THE COPPER FOX", "NIGHTCAP", "BAR MERIDIAN", "SMOKE & RYE", "THE LONG POUR", "TONIC", "GILT", "ELEVEN"],
    "restaurant": ["BRASA NORTE", "OLIVE & EMBER", "SAFFRON TABLE", "MARLOWE'S", "CASA LUMA", "THE GRILL ROOM",
                   "NORI HOUSE", "TAVOLA", "EMBER & OAK", "LA TERRAZA"],
    "cafe": ["FIRST LIGHT", "CREMA", "DAILY RITUAL", "SLOW POUR", "MORNING STAR", "FLAT WHITE CLUB"],
}
NEON = {"club": "neon_pink", "bar": "neon_amber", "restaurant": "glow", "cafe": "neon_cyan"}
RGB = {"club": (255, 120, 200), "bar": (255, 190, 110), "restaurant": (255, 226, 190), "cafe": (170, 240, 255)}
PEOPLE = [0]


def person(b, x, y, z, yaw, rng, seated=False):
    """A simple figure: legs, torso, arms, head and hair, in mixed clothes. yaw is the way it faces."""
    r = math.radians(yaw)
    fx, fy = math.cos(r), math.sin(r)
    px, py = -fy, fx
    top = rng.choice(CLOTH)
    legs = rng.choice(["cloth_navy", "cloth_black", "cloth_denim", "cloth_tan"])
    skin = rng.choice(SKIN)
    h = rng.uniform(0.94, 1.06)
    if seated:
        hip = z + 46.0
        for s in (-1.0, 1.0):
            b.rbox("person_leg", legs, x + px * s * 9.0 + fx * 20.0, y + py * s * 9.0 + fy * 20.0, hip, 44.0, 13.0, 13.0, yaw=yaw)
            b.cyl("person_leg", legs, x + px * s * 9.0 + fx * 40.0, y + py * s * 9.0 + fy * 40.0, z, hip - 4.0, 6.0)
    else:
        hip = z + 86.0 * h
        for s in (-1.0, 1.0):
            b.cyl("person_leg", legs, x + px * s * 9.0, y + py * s * 9.0, z, hip, 7.0)
    sh = hip + 56.0 * h
    b.rbox("person_torso", top, x, y, (hip + sh) / 2.0, 20.0, 38.0, sh - hip, yaw=yaw)
    for s in (-1.0, 1.0):
        b.cyl("person_arm", top, x + px * s * 23.0, y + py * s * 23.0, sh - 56.0 * h, sh - 2.0, 5.0)
    b.cyl("person_neck", skin, x, y, sh, sh + 8.0, 5.0)
    b.ell("person_head", skin, x, y, sh + 18.0, 10.5, 10.5, 12.5)
    b.ell("person_hair", "hair", x - fx * 2.5, y - fy * 2.5, sh + 22.0, 11.0, 11.0, 10.5)
    PEOPLE[0] += 1


def group(b, x, y, z, n, rng):
    """n people standing in a loose ring, facing each other."""
    rad = 45.0 + 14.0 * n
    a0 = rng.uniform(0.0, 360.0)
    for i in range(n):
        a = math.radians(a0 + i * 360.0 / n + rng.uniform(-14.0, 14.0))
        person(b, x + math.cos(a) * rad, y + math.sin(a) * rad, z, math.degrees(a) + 180.0, rng)


def table_set(b, x, y, z, rng, umbrella=None, seated=0):
    """A round table with four chairs; an umbrella when a colour key is given; `seated` of the chairs are taken."""
    b.cyl("table_top", "white", x, y, z + 71.0, z + 75.0, 45.0)
    b.cyl("table_stem", "frame", x, y, z + 3.0, z + 71.0, 4.0)
    b.cyl("table_base", "frame", x, y, z, z + 3.0, 22.0)
    b.cyl("table_candle", "glow", x, y, z + 75.0, z + 83.0, 3.0)
    a0 = rng.uniform(0.0, 90.0)
    for i in range(4):
        a = a0 + i * 90.0
        r = math.radians(a)
        cx, cy = x + math.cos(r) * 78.0, y + math.sin(r) * 78.0
        b.rbox("chair_seat", "charcoal", cx, cy, z + 44.0, 40.0, 40.0, 4.0, yaw=a)
        b.rbox("chair_back", "charcoal", cx + math.cos(r) * 19.0, cy + math.sin(r) * 19.0, z + 66.0, 3.0, 40.0, 42.0, yaw=a)
        b.cyl("chair_leg", "frame", cx, cy, z, z + 42.0, 3.0)
        b.cyl("chair_foot", "frame", cx, cy, z, z + 2.0, 17.0)
        if i < seated:
            person(b, cx, cy, z, a + 180.0, rng, seated=True)
    if umbrella:
        b.cyl("umbrella_pole", "steel", x, y, z + 83.0, z + 262.0, 2.5)
        b.rbox("umbrella", umbrella, x, y, z + 262.0, 290.0, 290.0, 5.0, yaw=a0)


def lamp_post(b, x, y, z, h=420.0):
    b.cyl("lamp_post", "frame", x, y, z, z + h, 5.0)
    b.cyl("lamp_base", "frame", x, y, z, z + 20.0, 11.0)
    b.ell("lamp_globe", "glow", x, y, z + h + 16.0, 18.0, 18.0, 18.0)


def terrace(b, lot, x0, x1, court_dir, rng, name):
    """A raised dining terrace: court_dir is +1 when the court lies to its +x side."""
    t = lot.name
    zt = Z0 + DECK_H
    y0, y1 = lot.yy(DV0, DV1)
    b.bx(t + "_terrace", "pave_dark", x0, x1, y0, y1, Z0 - 1.5, zt - 3.0)
    b.bx(t + "_terrace_top", "pave_pale", x0, x1, y0, y1, zt - 3.0, zt)
    b.bx(t + "_terrace_glow", "glow", x0 - 0.6, x1 + 0.6, y0 - 0.6, y1 + 0.6, Z0 + 4.0, Z0 + 7.0)
    # the wide stair down into the court (the whole 8 m depth of the terrace)
    xe = x1 if court_dir > 0 else x0
    K.stair(b, t + "_courtstair", xe + court_dir * 7 * 32.0, (y0 + y1) / 2.0, Z0 - 1.5, zt, -court_dir, y1 - y0,
            mk="pave_pale", going=32.0, cross="y")
    # a 6 m stair toward the shopfront walk
    xm = (x0 + x1) / 2.0
    K.stair(b, t + "_walkstair", xm, lot.y(DV1 + 7 * 32.0), Z0 - 1.5, zt, -lot.s, 600.0, mk="pave_pale", going=32.0,
            cross="x")
    # edges: a planted wall on the street side, glass rails on the walk side (but for the stair) and the outer end
    ys0, ys1 = lot.yy(DV0, DV0 + 70.0)
    K.planter(b, t + "_terrace_planter", x0, x1, ys0, ys1, zt, 50.0)
    yw = lot.y(DV1) - lot.s * 4.0
    K.glass_rail(b, t + "_terrace_rail", x0, xm - 300.0, yw, yw, zt)
    K.glass_rail(b, t + "_terrace_rail", xm + 300.0, x1, yw, yw, zt)
    xo = (x0 if court_dir > 0 else x1) + court_dir * 4.0
    K.glass_rail(b, t + "_terrace_rail", xo, xo, min(lot.y(DV0 + 70.0), lot.y(DV1)), max(lot.y(DV0 + 70.0), lot.y(DV1)), zt)
    # tables under umbrellas, some taken
    cols = int((x1 - x0 - 800.0) / 330.0)
    for i in range(cols):
        for j in range(2):
            x = (x0 + 420.0 + i * 330.0) if court_dir > 0 else (x1 - 420.0 - i * 330.0)   # clear of the bar
            v = DV0 + 250.0 + j * 330.0
            if abs(x - xm) < 380.0 and j == 1:
                continue                                   # keep the head of the walk stair clear
            table_set(b, x, lot.y(v), zt, rng, umbrella=rng.choice(["cream", "cream", "charcoal", "red"]),
                      seated=rng.choice([0, 2, 2, 3, 4]))
    # the terrace bar at the outer end
    xb = (x0 + 150.0) if court_dir > 0 else (x1 - 150.0)
    yb0, yb1 = lot.yy(DV0 + 150.0, DV1 - 120.0)
    b.bx(t + "_tbar", "charcoal", xb - 35.0, xb + 35.0, yb0, yb1, zt, zt + 108.0)
    b.bx(t + "_tbar_top", "white", xb - 42.0, xb + 42.0, yb0 - 6.0, yb1 + 6.0, zt + 108.0, zt + 113.0)
    b.bx(t + "_tbar_glow", "glow", xb - 36.5, xb + 36.5, yb0 - 1.5, yb1 + 1.5, zt + 6.0, zt + 12.0)
    for k in range(5):
        ys = yb0 + (k + 0.5) * (yb1 - yb0) / 5.0
        b.cyl("stool", "frame", xb + court_dir * 75.0, ys, zt, zt + 74.0, 3.5)
        b.cyl("stool_seat", "cream", xb + court_dir * 75.0, ys, zt + 74.0, zt + 80.0, 17.0)
        if k % 2 == 0:
            person(b, xb + court_dir * 75.0, ys, zt + 34.0, 180.0 if court_dir > 0 else 0.0, rng, seated=True)
    b.text(t + "_terrace", name, xb + court_dir * 36.5, (yb0 + yb1) / 2.0, zt + 60.0, 0.0 if court_dir > 0 else 180.0,
           34.0, (255, 226, 190))
    # festoon lights on posts down both long sides
    for yv in (DV0 + 110.0, DV1 - 40.0):
        yy = lot.y(yv)
        x = x0 + 60.0
        while x <= x1 - 60.0:
            b.cyl("festoon_post", "frame", x, yy, zt, zt + 330.0, 4.0)
            x += (x1 - x0 - 120.0) / 4.0
        b.bx("festoon_wire", "charcoal", x0 + 60.0, x1 - 60.0, yy - 0.8, yy + 0.8, zt + 322.0, zt + 324.0)
        n = int((x1 - x0 - 120.0) / 70.0)
        for i in range(n + 1):
            b.ell("festoon_bulb", "glow", x0 + 60.0 + i * (x1 - x0 - 120.0) / n, yy, zt + 316.0, 4.5, 4.5, 6.0)
    b.light(t + "_terrace", xm, (y0 + y1) / 2.0, zt + 300.0, 900.0, 2200.0)


def plaza(b, lot, rng):
    t = lot.name
    s = lot.s
    zb = Z0 - 1.5                              # top of the lot's paved base
    # dark paving bands across the court
    for v in (60.0, 420.0, 780.0, 1140.0):
        y0, y1 = lot.yy(v, v + 30.0)
        b.bx(t + "_band", "pave_dark", XC - 1270.0, XC + 1270.0, y0, y1, zb, zb + 0.8)
    for x in (XC - 1270.0, XC + 1240.0):
        y0, y1 = lot.yy(0.0, 1500.0)
        b.bx(t + "_band", "pave_dark", x, x + 30.0, y0, y1, zb, zb + 0.9)
    # mirror pools flanking the court escalators
    for sx in (-1.0, 1.0):
        xa, xb = sorted((XC + sx * 330.0, XC + sx * 1050.0))
        y0, y1 = lot.yy(90.0, 520.0)
        K.rect_minus(b, t + "_pool_rim", "pave_dark", xa, xb, y0, y1, zb, zb + 32.0, [(xa + 25.0, xb - 25.0, y0 + 25.0, y1 - 25.0)])
        b.bx(t + "_pool_floor", "tile_dark", xa + 25.0, xb - 25.0, y0 + 25.0, y1 - 25.0, zb, zb + 6.0)
        b.bx(t + "_pool_water", "water", xa + 25.0, xb - 25.0, y0 + 25.0, y1 - 25.0, zb + 6.0, zb + 24.0)
        b.bx(t + "_pool_light", "pool_light", xa + 26.0, xb - 26.0, y0 + 26.0, y0 + 30.0, zb + 8.0, zb + 14.0)
        b.bx(t + "_pool_light", "pool_light", xa + 26.0, xb - 26.0, y1 - 30.0, y1 - 26.0, zb + 8.0, zb + 14.0)
        for i in range(7):
            xj = xa + 70.0 + i * (xb - xa - 140.0) / 6.0
            b.cyl(t + "_pool_jet", "white", xj, (y0 + y1) / 2.0, zb + 24.0, zb + 24.0 + rng.uniform(90.0, 170.0), 3.0)
        b.no_collision(t + "_pool_water", t + "_pool_jet")
    # palms in planters along the street edge, benches between them, bollard lights
    x = K.LOT_X0 + 250.0
    i = 0
    while x < K.LOT_X1 - 200.0:
        if abs(x - XC) > 1350.0 or i % 2 == 0:
            y0, y1 = lot.yy(40.0, 150.0)
            if abs(x - XC) > 1300.0:
                K.planter(b, t + "_street_planter", x - 110.0, x + 110.0, y0, y1, zb, 60.0, rng, tree=True)
        x += 560.0
        i += 1
    for sx in (-1.0, 1.0):
        for v in (640.0, 1000.0, 1330.0):
            xb_ = XC + sx * 1180.0
            y = lot.y(v)
            b.bx(t + "_bench", "teak", xb_ - 24.0, xb_ + 24.0, y - 100.0, y + 100.0, zb + 40.0, zb + 47.0)
            b.bx(t + "_bench_leg", "frame", xb_ - 20.0, xb_ + 20.0, y - 90.0, y - 80.0, zb, zb + 40.0)
            b.bx(t + "_bench_leg", "frame", xb_ - 20.0, xb_ + 20.0, y + 80.0, y + 90.0, zb, zb + 40.0)
        for v in (60.0, 300.0, 540.0, 780.0, 1020.0, 1260.0):
            xl = XC + sx * 1290.0
            b.cyl(t + "_bollard", "frame", xl, lot.y(v), zb, zb + 70.0, 6.0)
            b.cyl(t + "_bollard_glow", "glow", xl, lot.y(v), zb + 70.0, zb + 82.0, 6.5)
        lamp_post(b, XC + sx * 1400.0, lot.y(1420.0), zb)
        lamp_post(b, XC + sx * 1400.0, lot.y(60.0), zb)
    # terraces
    terrace(b, lot, WEST[0], WEST[1], 1.0, rng, "TERRACE WEST")
    terrace(b, lot, EAST[0], EAST[1], -1.0, rng, "TERRACE EAST")
    # the court crowd
    for _ in range(15):
        gx = XC + rng.uniform(-1150.0, 1150.0)
        gv = rng.uniform(680.0, 1400.0)
        if abs(gx - XC) < 260.0 and gv > 500.0:
            gx += 420.0 if gx >= XC else -420.0          # clear of the court escalators
        group(b, gx, lot.y(gv), zb, rng.choice([2, 2, 3, 3, 4, 5]), rng)
    for _ in range(10):
        gx = rng.choice([rng.uniform(K.LOT_X0 + 300.0, XC - 1300.0), rng.uniform(XC + 1300.0, K.LOT_X1 - 300.0)])
        if abs(abs(gx - XC) - 1600.0) < 260.0:
            continue                                      # the club rope lines stand there
        group(b, gx, lot.y(rng.uniform(1320.0, 1430.0)), zb, 2, rng)
    b.light(t + "_court", XC - 700.0, lot.y(800.0), zb + 520.0, 1500.0, 3000.0)
    b.light(t + "_court", XC + 700.0, lot.y(800.0), zb + 520.0, 1500.0, 3000.0)
    b.light(t + "_portal", XC, lot.y(1700.0), Z0 + 560.0, 1600.0, 2600.0)
    tower = "THE TWINS  NORTH" if s > 0 else "THE TWINS  SOUTH"
    b.text(t + "_tower", tower, XC, lot.y(PV0) - s * 20.0, F(3) - 12.0, lot.yaw_axis, 110.0, (255, 226, 190))


def venue(b, lot, face, m, kind, name, rng, queue=False):
    """Fit out the unit behind the doorway centred at m on this face, and put its sign over the door."""
    t = lot.name
    z = Z0
    neon = NEON[kind]
    yaw = K.face_yaw(face)
    # sign board over the door, lit name, neon line
    K.fbox(b, t + "_signboard", "charcoal", face, m - 270.0, m + 270.0, 12.0, 20.0, F(2) - 58.0, F(2) + 62.0)
    K.fbox(b, t + "_signline", neon, face, m - 250.0, m + 250.0, 20.0, 23.0, F(2) - 54.0, F(2) - 48.0)
    sx, sy = K.face_point(face, m, 24.0)
    b.text(t + "_venue", name, sx, sy, F(2) + 8.0, yaw, 58.0, RGB[kind])
    # inside: lit back wall, bar with a glowing base, bottle shelves
    back = "neon_violet" if kind == "club" else ("warm" if kind in ("bar", "restaurant") else "warm_soft")
    K.fbox(b, t + "_venue_back", back, face, m - 330.0, m + 330.0, -K.UNIT_D + 4.0, -K.UNIT_D + 8.0, z + 40.0, z + 300.0)
    K.fbox(b, t + "_venue_bar", "charcoal", face, m - 260.0, m + 260.0, -1320.0, -1260.0, z, z + 108.0)
    K.fbox(b, t + "_venue_bartop", "white", face, m - 268.0, m + 268.0, -1328.0, -1252.0, z + 108.0, z + 113.0)
    K.fbox(b, t + "_venue_barglow", neon, face, m - 261.5, m + 261.5, -1258.5, -1257.0, z + 6.0, z + 12.0)
    for zs in (150.0, 205.0):
        K.fbox(b, t + "_venue_shelf", "frame", face, m - 260.0, m + 260.0, -K.UNIT_D + 9.0, -K.UNIT_D + 30.0, z + zs, z + zs + 3.0)
        for i in range(9):
            a = m - 230.0 + i * 57.0 + rng.uniform(-8.0, 8.0)
            K.fbox(b, t + "_venue_bottle", "bottle", face, a - 4.0, a + 4.0, -K.UNIT_D + 13.0, -K.UNIT_D + 21.0,
                   z + zs + 3.0, z + zs + 3.0 + rng.uniform(22.0, 30.0))
    for i in range(4):
        a = m - 200.0 + i * 133.0
        px, py = K.face_point(face, a, -1205.0)
        b.cyl("stool", "frame", px, py, z, z + 74.0, 3.5)
        b.cyl("stool_seat", "cream", px, py, z + 74.0, z + 80.0, 17.0)
        if rng.random() < 0.5:
            person(b, px, py, z + 34.0, yaw + 180.0, rng, seated=True)
    if kind == "club":
        K.fbox(b, t + "_club_floor", "neon_violet", face, m - 220.0, m + 220.0, -980.0, -420.0, z, z + 1.5)
        K.fbox(b, t + "_club_screen", "screen", face, m + 300.0, m + 304.0, -1100.0, -500.0, z + 90.0, z + 290.0)
        for n in (1, 2, 3):
            zc = F(n + 1) - SLAB
            K.fbox(b, t + "_club_neon", "neon_pink" if n % 2 else "neon_cyan", face, m - 300.0, m + 300.0, -560.0, -552.0,
                   zc - 12.0, zc - 6.0)
            K.fbox(b, t + "_club_neon", "neon_violet", face, m - 300.0, m + 300.0, -160.0, -152.0, zc - 12.0, zc - 6.0)
        for _ in range(9):
            px, py = K.face_point(face, m + rng.uniform(-200.0, 200.0), rng.uniform(-950.0, -450.0))
            person(b, px, py, z + 1.5, rng.uniform(0.0, 360.0), rng)
    else:
        for i in range(3):
            px, py = K.face_point(face, m - 230.0 + i * 230.0, -rng.uniform(420.0, 800.0))
            table_set(b, px, py, z, rng, seated=rng.choice([0, 2, 3, 4]))
    if queue:
        # a rope line outside the club door: posts, a rope, a queue
        for sgn in (-1.0, 1.0):
            for d in (120.0, 275.0, 430.0):
                px, py = K.face_point(face, m + sgn * 110.0, d)
                b.cyl(t + "_rope_post", "brass", px, py, Z0 - 1.5, Z0 + 92.0, 3.0)
                b.cyl(t + "_rope_post", "brass", px, py, Z0 - 1.5, Z0 + 1.5, 13.0)
            K.fbox(b, t + "_rope", "red", face, m + sgn * 110.0 - 1.5, m + sgn * 110.0 + 1.5, 120.0, 430.0, Z0 + 80.0, Z0 + 84.0)
        K.fbox(b, t + "_carpet", "red", face, m - 95.0, m + 95.0, 20.0, 450.0, Z0 - 1.5, Z0 - 0.9)
        for i in range(7):
            px, py = K.face_point(face, m + rng.uniform(-50.0, 50.0), 150.0 + i * 45.0)
            person(b, px, py, Z0 - 0.9, yaw + 180.0 + rng.uniform(-25.0, 25.0), rng)
        px, py = K.face_point(face, m + 150.0, 70.0)
        person(b, px, py, Z0 - 1.5, yaw, rng)             # the doorman


def venues(b, lot, rng):
    faces = K.lot_faces(lot, PX0, PX1, PV0, PV1)
    used = {k: 0 for k in NAMES}
    off = 0 if lot.s > 0 else 4

    def pick(kind):
        name = NAMES[kind][(used[kind] + off) % len(NAMES[kind])]
        used[kind] += 1
        return name

    plan = [("axis", K.NBX, list(K.AXIS_DOORS), ["restaurant", "bar", "restaurant", "club", "club", "bar", "restaurant", "cafe"]),
            ("far", K.NBX, list(K.FAR_DOORS), ["restaurant", "cafe", "bar", "restaurant", "cafe"]),
            ("E", K.NBV, [K.vbay(lot, k, K.NBV) for k in K.SIDE_DOORS], ["bar", "restaurant", "club"]),
            ("W", K.NBV, [K.vbay(lot, k, K.NBV) for k in K.SIDE_DOORS], ["cafe", "restaurant", "bar"])]
    n = 0
    for key, nb, doors, kinds in plan:
        face = faces[key]
        step = (face[4] - face[3]) / nb
        for i, k in enumerate(doors):
            kind = kinds[i % len(kinds)]
            m = face[3] + (k + 0.5) * step
            venue(b, lot, face, m, kind, pick(kind), rng, queue=(key == "axis" and kind == "club"))
            n += 1
    return n


def bridge_crowd(b, rng):
    """People on the mall bridge's lower deck (twin_a_skybridges.py; its deck top is the floor of storey 4)."""
    z = F(4)
    for _ in range(12):
        group(b, XC + rng.uniform(200.0, 900.0), rng.uniform(-2500.0, 2500.0), z, rng.choice([2, 2, 3]), rng)


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    K.materials()
    K.destroy_own(P)
    b = K.Batch(P, "Life")
    nv = 0
    for lot in K.LOTS:
        rng = random.Random(7100 + (1 if lot.s > 0 else 2))
        plaza(b, lot, rng)
        nv += venues(b, lot, rng)
    bridge_crowd(b, random.Random(7300))
    for tag in ("person_leg", "person_torso", "person_arm", "person_neck", "person_head", "person_hair", "festoon_bulb",
                "festoon_wire", "table_candle", "umbrella", "umbrella_pole"):
        b.no_collision(tag)
    b.flush()
    K.log(f"twin_a_life: {nv} venues, {PEOPLE[0]} figures, two plazas with terraces; counts {K.COUNT}")


try:
    run()
except Exception:  # noqa: BLE001
    K.log("ERROR\n" + traceback.format_exc())
K.write_log(__file__)
