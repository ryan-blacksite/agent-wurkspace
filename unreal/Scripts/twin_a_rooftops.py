"""twin_a_rooftops: the amenity decks, the rooftop lounges and the roofs of Ryan's twin towers.

Ryan (Dec 15, in words): "podium roofs (floors 15-18) are amenity decks with pools, cabanas, planters, loungers ...
the top 2-3 floors are a glassy lit rooftop lounge with planters and a rooftop pool on one ... every bridge and
stair joins a real door."

What it builds, on each tower (label prefix TWIN_ROOF_, folder City/Twin/Rooftops):
- The podium roof deck (the floor of storey 15, 53 m up): a real doorway from the shoulder's lift lobby out onto
  the deck; a 38 x 7 m pool in a raised teak deck with a 20 m wide stair, glass rails, loungers and umbrellas on
  the pool deck; eight cabanas with daybeds; a pool bar; palms in steel planters along the far rail; loungers
  and palms down both side strips.
- The shoulder roof deck (the floor of storey 18, 65 m up): doorways from the tower's east and west faces; a
  28 m lap pool in a raised teak deck on the west side; cabanas, sofas and a fire table on the east side; dining
  tables along the far side; benches and planters over the plaza.
- The rooftop lounge, storeys 66-68, behind the clear glass: a sky bar with a lit back bar and sofa groups
  (storey 66, where the top skybridge comes in), a restaurant (67), a club floor with a lit dance floor, DJ
  booth and neon (68); planters at the glass on every floor.
- The flat roof (258 m up), reached by the lifts: on the NORTH tower the rooftop pool, 42 x 5 m in a raised
  teak deck along the far edge, with two stairs, glass rails and loungers; on the SOUTH tower a roof garden under
  a timber pergola with dining tables. Both have a roof bar, sofas, loungers and palms on the AXIS side.
The pools stand in raised decks (1.2 m, 0.9 m on the roof) because the slabs under them are real floors with
rooms below. Nothing here cuts the towers: twin_tower.py leaves the door openings, this script frames them.
On start it destroys only TWIN_ROOF_ actors. Run after twin_a_podium.py and the tower scripts. Nothing is saved.

Run:  py "Scripts/twin_a_rooftops.py"     Log: twin_a_rooftops.txt
"""
import importlib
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

P = K.ROOT + "ROOF_"
F = K.F
XC, SLAB = K.XC, K.SLAB
CORE = (XC - 700.0, XC + 700.0, 3300.0, 4500.0)      # the lift core, x0 x1 v0 v1 (as in twin_tower.py)
WARM = (255, 226, 190)


# ------------------------------------------------------------------ furniture (all axis-aligned, so both lots
# mirror cleanly; x, y are world, z is the floor the piece stands on)
def pl(b, tag, lot, x0, x1, v0, v1, z, h=55.0, rng=None, tree=False):
    y0, y1 = lot.yy(v0, v1)
    K.planter(b, tag, x0, x1, y0, y1, z, h, rng, tree)


def lounger(b, x, y, z, head=1.0, pad="white"):
    """A sun lounger lying along x, its raised back at the +x end (head=1) or the -x end (head=-1)."""
    b.bx("lounger_frame", "teak", x - 100.0, x + 100.0, y - 33.0, y + 33.0, z + 18.0, z + 24.0)
    for dx in (-88.0, 88.0):
        for dy in (-28.0, 28.0):
            b.bx("lounger_leg", "frame", x + dx - 2.5, x + dx + 2.5, y + dy - 2.5, y + dy + 2.5, z, z + 18.0)
    xa, xb = sorted((x - head * 97.0, x + head * 36.0))
    b.bx("lounger_pad", pad, xa, xb, y - 31.0, y + 31.0, z + 24.0, z + 31.0)
    b.rbox("lounger_back", pad, x + head * 64.0, y, z + 46.0, 70.0, 62.0, 7.0, yaw=0.0, pitch=head * 34.0)


def umbrella(b, x, y, z, mk="cream"):
    b.cyl("umbrella_pole", "steel", x, y, z, z + 250.0, 2.5)
    b.cyl("umbrella_base", "frame", x, y, z, z + 6.0, 20.0)
    b.bx("umbrella", mk, x - 140.0, x + 140.0, y - 140.0, y + 140.0, z + 250.0, z + 255.0)


def side_table(b, x, y, z):
    b.cyl("sidetable", "white", x, y, z + 40.0, z + 43.0, 20.0)
    b.cyl("sidetable_stem", "frame", x, y, z, z + 40.0, 3.0)


def cabana(b, x, y, z, w=320.0):
    """A cabana: four black posts, a white roof with a warm line under it, corner drapes, a daybed."""
    h = w / 2.0
    for dx in (-h, h):
        for dy in (-h, h):
            b.bx("cabana_post", "frame", x + dx - 5.0, x + dx + 5.0, y + dy - 5.0, y + dy + 5.0, z, z + 270.0)
            sx, sy = (1.0 if dx < 0 else -1.0), (1.0 if dy < 0 else -1.0)
            xa, xb = sorted((x + dx + sx * 6.0, x + dx + sx * 60.0))
            b.bx("cabana_drape", "white", xa, xb, y + dy - 1.5, y + dy + 1.5, z + 12.0, z + 268.0)
            ya, yb = sorted((y + dy + sy * 6.0, y + dy + sy * 60.0))
            b.bx("cabana_drape", "white", x + dx - 1.5, x + dx + 1.5, ya, yb, z + 12.0, z + 268.0)
    b.bx("cabana_roof", "white", x - h - 18.0, x + h + 18.0, y - h - 18.0, y + h + 18.0, z + 270.0, z + 280.0)
    b.bx("cabana_glow", "glow", x - h + 20.0, x + h - 20.0, y - 2.0, y + 2.0, z + 266.0, z + 270.0)
    b.bx("cabana_bed", "charcoal", x - 100.0, x + 100.0, y - 80.0, y + 80.0, z, z + 32.0)
    b.bx("cabana_mattress", "cream", x - 97.0, x + 97.0, y - 77.0, y + 77.0, z + 32.0, z + 44.0)
    for dy in (-45.0, 0.0, 45.0):
        b.bx("cabana_cushion", "white", x + 62.0, x + 92.0, y + dy - 18.0, y + dy + 18.0, z + 44.0, z + 58.0)


def sofa_group(b, x, y, z, mk="charcoal"):
    """Two sofas facing each other across a low table with a candle."""
    for sy in (-1.0, 1.0):
        yc = y + sy * 112.0
        b.bx("sofa_seat", mk, x - 100.0, x + 100.0, yc - 42.0, yc + 42.0, z, z + 40.0)
        ya, yb = sorted((yc + sy * 26.0, yc + sy * 44.0))
        b.bx("sofa_back", mk, x - 100.0, x + 100.0, ya, yb, z + 40.0, z + 76.0)
        for dx in (-100.0, 88.0):
            b.bx("sofa_arm", mk, x + dx, x + dx + 12.0, yc - 42.0, yc + 42.0, z + 40.0, z + 58.0)
        for dx in (-50.0, 50.0):
            ca, cb = sorted((yc - sy * 8.0, yc + sy * 24.0))
            b.bx("sofa_cushion", "cream", x + dx - 22.0, x + dx + 22.0, ca, cb, z + 40.0, z + 52.0)
    b.bx("lowtable", "floor_dark", x - 55.0, x + 55.0, y - 30.0, y + 30.0, z + 28.0, z + 34.0)
    b.bx("lowtable_leg", "frame", x - 45.0, x + 45.0, y - 4.0, y + 4.0, z, z + 28.0)
    b.cyl("lowtable_candle", "glow", x, y, z + 34.0, z + 44.0, 3.5)


def table4(b, x, y, z):
    """A round dining table with four chairs."""
    b.cyl("table_top", "white", x, y, z + 71.0, z + 75.0, 45.0)
    b.cyl("table_stem", "frame", x, y, z + 3.0, z + 71.0, 4.0)
    b.cyl("table_base", "frame", x, y, z, z + 3.0, 22.0)
    b.cyl("table_candle", "glow", x, y, z + 75.0, z + 83.0, 3.0)
    for dx, dy in ((78.0, 0.0), (-78.0, 0.0), (0.0, 78.0), (0.0, -78.0)):
        cx, cy = x + dx, y + dy
        b.bx("chair_seat", "charcoal", cx - 20.0, cx + 20.0, cy - 20.0, cy + 20.0, z + 42.0, z + 46.0)
        b.cyl("chair_leg", "frame", cx, cy, z, z + 42.0, 3.0)
        b.cyl("chair_foot", "frame", cx, cy, z, z + 2.0, 17.0)
        ux, uy = (1.0 if dx > 0 else (-1.0 if dx < 0 else 0.0)), (1.0 if dy > 0 else (-1.0 if dy < 0 else 0.0))
        bx_, by_ = cx + ux * 19.0, cy + uy * 19.0
        b.bx("chair_back", "charcoal", bx_ - (1.5 if ux else 20.0), bx_ + (1.5 if ux else 20.0),
             by_ - (1.5 if uy else 20.0), by_ + (1.5 if uy else 20.0), z + 46.0, z + 88.0)


def bar(b, lot, x0, x1, v0, v1, z, stools_v, neon="glow", name=None, name_v=None, name_yaw=0.0):
    """A bar counter (x0..x1, v0..v1) with a glowing base and a row of stools along v = stools_v."""
    y0, y1 = lot.yy(v0, v1)
    b.bx("bar", "charcoal", x0, x1, y0, y1, z, z + 108.0)
    b.bx("bar_top", "white", x0 - 6.0, x1 + 6.0, y0 - 6.0, y1 + 6.0, z + 108.0, z + 113.0)
    b.bx("bar_glow", neon, x0 - 1.5, x1 + 1.5, y0 - 1.5, y1 + 1.5, z + 6.0, z + 12.0)
    n = max(2, int((x1 - x0) / 75.0))
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        b.cyl("stool", "frame", x, lot.y(stools_v), z, z + 74.0, 3.5)
        b.cyl("stool_seat", "cream", x, lot.y(stools_v), z + 74.0, z + 80.0, 17.0)
        if i % 3 == 0:
            b.cyl("bar_bottle", "bottle", x, (y0 + y1) / 2.0, z + 113.0, z + 141.0, 4.0)
    if name:
        b.text("bar", name, (x0 + x1) / 2.0, lot.y(name_v), z + 62.0, name_yaw, 30.0, WARM)


def pool(b, lot, tag, plat, basin, z, h):
    """A pool in a raised teak deck: plat and basin are (x0, x1, v0, v1); the deck top is z + h."""
    px0, px1, pv0, pv1 = plat
    bx0, bx1, bv0, bv1 = basin
    y0, y1 = lot.yy(pv0, pv1)
    by0, by1 = lot.yy(bv0, bv1)
    K.rect_minus(b, tag + "_deck", "teak", px0, px1, y0, y1, z, z + h, [(bx0, bx1, by0, by1)])
    K.rect_minus(b, tag + "_coping", "white", bx0 - 25.0, bx1 + 25.0, by0 - 25.0, by1 + 25.0, z + h, z + h + 3.0,
                 [(bx0, bx1, by0, by1)])
    b.bx(tag + "_floor", "tile", bx0, bx1, by0, by1, z, z + 8.0)
    b.bx(tag + "_lining", "tile", bx0, bx1, by0, by0 + 3.0, z + 8.0, z + h)
    b.bx(tag + "_lining", "tile", bx0, bx1, by1 - 3.0, by1, z + 8.0, z + h)
    b.bx(tag + "_lining", "tile", bx0, bx0 + 3.0, by0 + 3.0, by1 - 3.0, z + 8.0, z + h)
    b.bx(tag + "_lining", "tile", bx1 - 3.0, bx1, by0 + 3.0, by1 - 3.0, z + 8.0, z + h)
    b.bx(tag + "_water", "water", bx0 + 3.0, bx1 - 3.0, by0 + 3.0, by1 - 3.0, z + 8.0, z + h - 9.0)
    b.bx(tag + "_light", "pool_light", bx0 + 20.0, bx1 - 20.0, by0 + 3.0, by0 + 6.0, z + 24.0, z + 32.0)
    b.bx(tag + "_light", "pool_light", bx0 + 20.0, bx1 - 20.0, by1 - 6.0, by1 - 3.0, z + 24.0, z + 32.0)
    b.bx(tag + "_baseglow", "glow", px0 - 0.8, px1 + 0.8, y0 - 0.8, y1 + 0.8, z + 3.0, z + 6.0)
    b.no_collision(tag + "_water")


def plat_rails(b, lot, tag, plat, z, gaps=None):
    """Glass rails round a raised deck (top z); gaps is {"v0" or "v1": [(x0, x1), ...]} where stairs come up."""
    gaps = gaps or {}
    x0, x1, v0, v1 = plat
    for key, v in (("v0", v0), ("v1", v1)):
        y = lot.y(v)
        for a, c in K.spans(x0, x1, gaps.get(key, [])):
            K.glass_rail(b, tag, a, c, y, y, z)
    ya, yb = lot.yy(v0, v1)
    for x in (x0, x1):
        K.glass_rail(b, tag, x, x, ya, yb, z)


def deck_door(b, tag, face, a0, a1, n):
    """Frame the door opening twin_tower.py leaves in a balcony storey: glass cheeks across the balcony, a black
    frame at the glass line, a threshold and a lit canopy."""
    z, zt = F(n), F(n + 1) - 45.0
    for a in (a0, a1):
        K.fbox(b, tag + "_cheek", "glass_rail", face, a - 2.0, a + 2.0, -K.BALC - 1.0, -1.0, z, zt)
        K.fbox(b, tag + "_frame", "frame", face, a - 8.0, a + 8.0, -K.BALC - 8.0, -K.BALC + 8.0, z, zt)
    K.fbox(b, tag + "_frame", "frame", face, a0 - 8.0, a1 + 8.0, -K.BALC - 8.0, -K.BALC + 8.0, zt - 14.0, zt)
    K.fbox(b, tag + "_threshold", "steel", face, a0, a1, -K.BALC - 6.0, 6.0, z - 0.4, z + 0.8)
    K.fbox(b, tag + "_canopy", "frame", face, a0 - 40.0, a1 + 40.0, 6.0, 110.0, z + 290.0, z + 302.0)
    K.fbox(b, tag + "_canopyglow", "glow", face, a0, a1, 30.0, 40.0, z + 286.0, z + 290.0)


# ------------------------------------------------------------------ the podium roof deck (floor of storey 15)
def podium_deck(b, lot, rng):
    t = lot.name
    s = lot.s
    z = F(K.POD_TOP)
    face = K.lot_faces(lot, K.SX0, K.SX1, K.SV0, K.SV1)["far"]
    deck_door(b, t + "_poddoor", face, K.DECK_DOOR_X[0], K.DECK_DOOR_X[1], K.POD_TOP)
    b.text(t + "_deck", "POOL DECK", XC, lot.y(K.SV1) + s * 8.0, z + 330.0, lot.yaw_far, 40.0, WARM)
    # the pool in its raised deck, the wide stair up from the door side
    h = 120.0
    plat = (XC - 2200.0, XC + 2200.0, 7400.0, 8600.0)
    pool(b, lot, t + "_podpool", plat, (XC - 1900.0, XC + 1900.0, 7650.0, 8350.0), z, h)
    K.stair(b, t + "_podpool_stair", XC, lot.y(7400.0 - 240.0), z, z + h, s, 2000.0, mk="teak", going=30.0, cross="x")
    plat_rails(b, lot, t + "_podpool_rail", plat, z + h, {"v0": [(XC - 1000.0, XC + 1000.0)]})
    for i in range(11):
        x = XC - 1750.0 + i * 350.0
        lounger(b, x, lot.y(8480.0), z + h)
        if i % 2 == 0:
            side_table(b, x + 150.0, lot.y(8480.0), z + h)
    for dx in (1300.0, 1650.0, 2000.0):
        for sx in (-1.0, 1.0):
            lounger(b, XC + sx * dx, lot.y(7520.0), z + h, head=sx)
    for sx in (-1.0, 1.0):
        umbrella(b, XC + sx * 1475.0, lot.y(7520.0), z + h)
        umbrella(b, XC + sx * 1825.0, lot.y(7520.0), z + h, "charcoal")
    # cabanas either side of the pool deck
    for dx in (2800.0, 3500.0):
        for v in (7700.0, 8300.0):
            for sx in (-1.0, 1.0):
                cabana(b, XC + sx * dx, lot.y(v), z)
    # the pool bar, east of the stair
    bar(b, lot, XC + 1300.0, XC + 2100.0, 6950.0, 7010.0, z, 7075.0, "neon_cyan", "POOL BAR", 6950.0 - 2.0,
        lot.yaw_axis)
    # palms along the far rail, palms and loungers down both side strips
    x = K.PX0 + 250.0
    while x < K.PX1 - 400.0:
        pl(b, t + "_deck_planter", lot, x, x + 260.0, 8680.0, 8800.0, z, 60.0, rng, tree=True)
        x += 800.0
    for sx in (-1.0, 1.0):
        xm = XC + sx * 4100.0
        i = 0
        v = 1800.0
        while v < 6500.0:
            if i % 3 == 0:
                pl(b, t + "_deck_planter", lot, xm - 100.0, xm + 100.0, v - 100.0, v + 100.0, z, 60.0, rng, tree=True)
            else:
                lounger(b, xm, lot.y(v - 50.0), z, head=-sx)
                lounger(b, xm, lot.y(v + 50.0), z, head=-sx)
                if i % 3 == 1:
                    umbrella(b, xm + sx * 130.0, lot.y(v + 160.0), z)
            v += 470.0
            i += 1
    for sx in (-1.0, 1.0):
        b.light(t + "_poddeck", XC + sx * 1100.0, lot.y(8000.0), z + 520.0, 1400.0, 3200.0, (200, 235, 255))


# ------------------------------------------------------------------ the shoulder roof deck (floor of storey 18)
def shoulder_deck(b, lot, rng):
    t = lot.name
    s = lot.s
    z = F(K.SH_TOP)
    faces = K.lot_faces(lot, K.TX0, K.TX1, K.TV0, K.TV1)
    a0, a1 = lot.yy(K.SH_DOOR_V[0], K.SH_DOOR_V[1])
    for key in ("E", "W"):
        deck_door(b, t + "_shdoor", faces[key], a0, a1, K.SH_TOP)
    # west side: the lap pool, its stair at the far end
    h = 120.0
    plat = (XC - 3650.0, XC - 2850.0, 2300.0, 5700.0)
    pool(b, lot, t + "_lappool", plat, (XC - 3500.0, XC - 3000.0, 2500.0, 5500.0), z, h)
    K.stair(b, t + "_lappool_stair", XC - 3250.0, lot.y(5700.0 + 240.0), z, z + h, -s, 700.0, mk="teak", going=30.0,
            cross="x")
    plat_rails(b, lot, t + "_lappool_rail", plat, z + h, {"v1": [(XC - 3600.0, XC - 2900.0)]})
    for x in (XC - 3400.0, XC - 3050.0, XC - 2700.0):
        lounger(b, x, lot.y(6350.0), z)
    umbrella(b, XC - 3225.0, lot.y(6350.0), z)
    # east side: cabanas, sofas, a fire table, planters along the rail
    for v in (2500.0, 3150.0, 4650.0, 5300.0):
        cabana(b, XC + 3350.0, lot.y(v), z, 300.0)
    for v in (1900.0, 5950.0):
        sofa_group(b, XC + 3100.0, lot.y(v), z, "cream")
    b.bx(t + "_firetable", "charcoal", XC + 3130.0, XC + 3270.0, lot.y(3900.0) - 45.0, lot.y(3900.0) + 45.0, z, z + 42.0)
    b.bx(t + "_firetable_glow", "neon_amber", XC + 3145.0, XC + 3255.0, lot.y(3900.0) - 12.0, lot.y(3900.0) + 12.0,
         z + 42.0, z + 47.0)
    v = 1700.0
    i = 0
    while v < 6400.0:
        if not (K.SH_DOOR_V[0] - 250.0 < v < K.SH_DOOR_V[1] + 50.0):
            pl(b, t + "_sh_planter", lot, XC + 3640.0, XC + 3760.0, v, v + 380.0, z, 55.0, rng, tree=(i % 2 == 0))
        v += 600.0
        i += 1
    # far side: dining tables, palms along the rail
    for i in range(9):
        for v in (6050.0, 6380.0):
            table4(b, XC - 2000.0 + i * 500.0, lot.y(v), z)
    x = XC - 2300.0
    while x < XC + 2300.0:
        pl(b, t + "_sh_planter", lot, x, x + 240.0, 6560.0, 6650.0, z, 55.0, rng, tree=True)
        x += 900.0
    # AXIS side, over the plaza: benches and planters
    for i in range(6):
        x = XC - 2000.0 + i * 800.0
        yb = lot.y(1830.0)
        b.bx("bench", "teak", x - 100.0, x + 100.0, yb - 24.0, yb + 24.0, z + 40.0, z + 47.0)
        b.bx("bench_leg", "frame", x - 90.0, x - 80.0, yb - 20.0, yb + 20.0, z, z + 40.0)
        b.bx("bench_leg", "frame", x + 80.0, x + 90.0, yb - 20.0, yb + 20.0, z, z + 40.0)
        pl(b, t + "_sh_planter", lot, x + 250.0, x + 550.0, 1560.0, 1660.0, z, 50.0, rng)
    b.light(t + "_shdeck", XC - 3250.0, lot.y(4000.0), z + 480.0, 1100.0, 2800.0, (200, 235, 255))
    b.light(t + "_shdeck", XC + 3250.0, lot.y(4000.0), z + 480.0, 1100.0, 2600.0)


# ------------------------------------------------------------------ the rooftop lounge, storeys 66-68
def lounge(b, lot, rng):
    t = lot.name
    s = lot.s
    yaw_far = lot.yaw_far
    for n in range(K.LOUNGE0, K.TOP + 1):
        z = F(n)
        zc = F(n + 1) - SLAB
        for sx in (-1.0, 1.0):
            for v0 in (2160.0, 5400.0):
                xa, xb = sorted((XC + sx * 2420.0, XC + sx * 2540.0))
                pl(b, t + "_lounge_planter", lot, xa, xb, v0, v0 + 240.0, z, 60.0, rng)
        b.light(t + "_lounge", XC, lot.y(5100.0), z + 250.0, 900.0, 2600.0)
    # storey 66: the sky bar (the top skybridge comes in on the AXIS side; the way to the lifts stays clear)
    z = F(K.LOUNGE0)
    bar(b, lot, XC - 600.0, XC + 600.0, 4620.0, 4690.0, z, 4755.0, "neon_amber", "SKY BAR", 4690.0 + 2.0, yaw_far)
    b.uv(t + "_backbar", "warm", lot, XC - 600.0, XC + 600.0, CORE[3], CORE[3] + 5.0, z + 120.0, z + 270.0)
    for zs in (150.0, 200.0, 250.0):
        b.uv(t + "_backbar_shelf", "frame", lot, XC - 600.0, XC + 600.0, CORE[3] + 5.0, CORE[3] + 24.0, z + zs, z + zs + 3.0)
        for i in range(20):
            x = XC - 570.0 + i * 60.0 + rng.uniform(-8.0, 8.0)
            b.uv(t + "_backbar_bottle", "bottle", lot, x - 4.0, x + 4.0, CORE[3] + 9.0, CORE[3] + 17.0, z + zs + 3.0,
                 z + zs + 3.0 + rng.uniform(22.0, 30.0))
    for sx in (-1.0, 1.0):
        sofa_group(b, XC + sx * 1500.0, lot.y(2800.0), z)
        sofa_group(b, XC + sx * 1500.0, lot.y(5000.0), z, "cream")
        sofa_group(b, XC + sx * 1900.0, lot.y(3900.0), z)
        pl(b, t + "_lounge_planter", lot, XC + sx * 560.0 - 60.0, XC + sx * 560.0 + 60.0, 2160.0, 2400.0, z, 60.0, rng)
    b.text(t + "_lounge", "THE TWINS  SKY LOUNGE", XC, lot.y(CORE[2]) - s * 6.0, z + 290.0, lot.yaw_axis, 34.0, WARM)
    # storey 67: the restaurant
    z = F(K.LOUNGE0 + 1)
    for dx in (-2000.0, -1500.0, -1000.0, 1000.0, 1500.0, 2000.0):
        for v in (2750.0, 3300.0, 4500.0, 5050.0):
            table4(b, XC + dx, lot.y(v), z)
    for dx in (-500.0, 0.0, 500.0):
        for v in (2750.0, 5050.0):
            table4(b, XC + dx, lot.y(v), z)
    bar(b, lot, XC - 450.0, XC + 450.0, 4600.0, 4660.0, z, 4725.0, "glow", "EMBER  ROOFTOP DINING", 4660.0 + 2.0, yaw_far)
    # storey 68: the club floor
    z = F(K.TOP)
    zc = F(K.TOP + 1) - SLAB
    b.uv(t + "_club_floor", "neon_violet", lot, XC - 2200.0, XC - 1000.0, 3000.0, 4800.0, z, z + 1.5)
    b.uv(t + "_club_booth", "charcoal", lot, XC - 2290.0, XC - 2230.0, 3600.0, 4200.0, z, z + 110.0)
    b.uv(t + "_club_screen", "screen", lot, XC - 2294.0, XC - 2290.0, 3300.0, 4500.0, z + 120.0, z + 300.0)
    for i, v in enumerate((2600.0, 3200.0, 3800.0, 4400.0, 5000.0)):
        b.uv(t + "_club_neon", "neon_pink" if i % 2 else "neon_cyan", lot, XC - 2300.0, XC - 800.0, v - 4.0, v + 4.0,
             zc - 12.0, zc - 6.0)
    bar(b, lot, XC + 1000.0, XC + 2000.0, 4900.0, 4960.0, z, 4835.0, "neon_pink", "ZENITH", 4900.0 - 2.0, lot.yaw_axis)
    for dx, v in ((900.0, 2700.0), (1700.0, 2700.0), (-600.0, 2700.0), (-600.0, 5100.0), (1500.0, 3800.0)):
        sofa_group(b, XC + dx, lot.y(v), z)
    b.no_collision(t + "_club_neon", t + "_club_floor")


# ------------------------------------------------------------------ the flat roof
def roof(b, lot, rng):
    t = lot.name
    s = lot.s
    z = F(K.TOP + 1)
    north = s > 0
    # AXIS side: the roof bar, sofas, loungers, palms (the lift doors open on this side)
    bar(b, lot, XC + 1000.0, XC + 2000.0, 2500.0, 2560.0, z, 2625.0, "neon_amber", "ROOF BAR", 2500.0 - 2.0, lot.yaw_axis)
    for dx in (-1900.0, -1100.0):
        sofa_group(b, XC + dx, lot.y(2750.0), z, "cream")
    for sx in (-1.0, 1.0):
        for v in (3700.0, 4100.0):
            lounger(b, XC + sx * 1700.0, lot.y(v), z, head=-sx)
        umbrella(b, XC + sx * 1850.0, lot.y(3900.0), z)
        xa, xb = sorted((XC + sx * 2380.0, XC + sx * 2500.0))
        for v0 in (2200.0, 3200.0, 4200.0):
            pl(b, t + "_roof_planter", lot, xa, xb, v0, v0 + 400.0, z, 60.0, rng, tree=True)
    x = XC - 2000.0
    while x < XC + 700.0:
        pl(b, t + "_roof_planter", lot, x, x + 300.0, 2180.0, 2280.0, z, 55.0, rng)
        x += 700.0
    name = "SKY POOL" if north else "SKY GARDEN"
    b.text(t + "_roof", name, XC, lot.y(CORE[2]) - s * 6.0, z + 275.0, lot.yaw_axis, 46.0, WARM)
    if north:
        # the rooftop pool along the far edge, two stairs up either side of the lift core
        h = 90.0
        plat = (XC - 2350.0, XC + 2350.0, 4750.0, 5600.0)
        pool(b, lot, t + "_roofpool", plat, (XC - 2100.0, XC + 2100.0, 4950.0, 5450.0), z, h)
        for sx in (-1.0, 1.0):
            K.stair(b, t + "_roofpool_stair", XC + sx * 1500.0, lot.y(4750.0 - 180.0), z, z + h, s, 800.0, mk="teak",
                    going=30.0, cross="x")
        plat_rails(b, lot, t + "_roofpool_rail", plat, z + h,
                   {"v0": [(XC - 1900.0, XC - 1100.0), (XC + 1100.0, XC + 1900.0)]})
        for dx in (-800.0, -400.0, 0.0, 400.0, 800.0):
            lounger(b, XC + dx, lot.y(4850.0), z + h)
        for sx in (-1.0, 1.0):
            b.light(t + "_roofpool", XC + sx * 1100.0, lot.y(5200.0), z + 420.0, 1200.0, 2800.0, (200, 235, 255))
    else:
        # the roof garden: a timber pergola over dining tables, hedges round it
        x0, x1, v0, v1 = XC - 1800.0, XC + 1800.0, 4800.0, 5500.0
        for i in range(5):
            x = x0 + i * (x1 - x0) / 4.0
            for v in (v0, v1):
                b.uv(t + "_pergola_post", "frame", lot, x - 6.0, x + 6.0, v - 6.0, v + 6.0, z, z + 270.0)
            b.uv(t + "_pergola_beam", "frame", lot, x - 5.0, x + 5.0, v0 - 30.0, v1 + 30.0, z + 270.0, z + 285.0)
        x = x0 - 20.0
        while x <= x1 + 20.0:
            b.uv(t + "_pergola_slat", "teak", lot, x - 3.0, x + 3.0, v0 - 40.0, v1 + 40.0, z + 285.0, z + 297.0)
            x += 60.0
        for v in (v0, v1):
            b.uv(t + "_pergola_glow", "glow", lot, x0, x1, v - 1.5, v + 1.5, z + 264.0, z + 268.0)
        for i in range(7):
            table4(b, x0 + 300.0 + i * 500.0, lot.y(5150.0), z)
        for xa in (x0 - 420.0, x1 + 120.0):
            pl(b, t + "_roof_planter", lot, xa, xa + 300.0, 4800.0, 5500.0, z, 60.0, rng, tree=True)
        b.light(t + "_roofgarden", XC, lot.y(5150.0), z + 240.0, 1000.0, 2600.0)
    b.no_collision(t + "_pergola_glow")


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    K.materials()
    K.destroy_own(P)
    b = K.Batch(P, "Rooftops")
    for lot in K.LOTS:
        rng = random.Random(8100 + (1 if lot.s > 0 else 2))
        podium_deck(b, lot, rng)
        shoulder_deck(b, lot, rng)
        lounge(b, lot, rng)
        roof(b, lot, rng)
    for tag in ("umbrella", "umbrella_pole", "cabana_drape", "cabana_glow", "lowtable_candle", "table_candle",
                "bar_bottle", "sofa_cushion", "cabana_cushion"):
        b.no_collision(tag)
    b.flush()
    K.log(f"twin_a_rooftops: podium decks at z {F(K.POD_TOP):.0f}, shoulder decks at z {F(K.SH_TOP):.0f}, lounges "
          f"storeys {K.LOUNGE0}-{K.TOP}, roofs at z {F(K.TOP + 1):.0f} (pool on the north tower); counts {K.COUNT}")


try:
    run()
except Exception:  # noqa: BLE001
    K.log("ERROR\n" + traceback.format_exc())
K.write_log(__file__)
