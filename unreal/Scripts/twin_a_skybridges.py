"""twin_a_skybridges: the three glass bridges between Ryan's twin towers, and the links to the elevated walkway.

Ryan (Dec 15, in words): "Glass skybridges join them at three heights: a long one at the very top between the
rooftop lounges, one at mid height about floor 25, and a wide glass mall bridge at floors 3-5 over the street ...
Every bridge lands in a real entrance; nothing floats. Tie the mall bridge into the existing elevated walkway
loop."

What it builds (label prefix TWIN_BRG_, folder City/Twin/Bridges):
- The mall bridge: 24 m wide and 60 m long over the AXIS boulevard, from the north podium's face to the south
  podium's, with two walkable mall decks (storeys 4 and 5, an open well between them, kiosks, benches, planters,
  lit ceilings) under a flat roof. Ryan asked for storeys 3-5: the AXIS street lamps stand 8.9 m tall under the
  bridge and may not be moved, so the storey-3 zone is the bridge's truss and soffit (underside 10.4 m over the
  road, 1.6 m over the lamps) and the decks are storeys 4 and 5. Steel trusses with X bracing in both glass
  walls, carried on four black columns that stand in the plazas (on the lots, none in the road). Both ends open
  into the podiums' mall floors through full-width openings twin_a_podium.py leaves in the facades.
- The mid bridge at storey 25: a 6 m wide glass tube, 72 m from tower to tower, braced steel sides; each end runs
  through the recessed balcony into a doorway in the apartments' glass line (glass side walls, a door frame).
- The top bridge at storey 66, between the rooftop lounges: a 7 m wide tube of clear glass with a glass roof on
  steel ribs, lit edge lines, opening straight into both lounges.
- Two walkway links, one per podium, so the mall bridge, both malls and the Belt are one route: from a doorway
  in the east face of mall storey 5, a 4 m deck with glass rails over the sidewalk to the Meridian Belt's east
  leg, then a stile: seven steps up, a steel plate across the Belt's glass rail and planted bed (10 cm over the
  rail, clear of the shrubs), a landing and a nine-riser flight down onto the Belt's own paving, toward the AXIS
  junction. The Belt is NOT cut or changed: this script never touches pbltx_ actors; the landing posts and the
  flight stand on the Belt's deck, in a spot twin_survey.json shows empty (its benches are on the other side).
On start it destroys only TWIN_BRG_ actors. Run after twin_a_podium.py. Nothing is saved.

Run:  py "Scripts/twin_a_skybridges.py"     Log: twin_a_skybridges.txt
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

P = K.ROOT + "BRG_"
F = K.F
XC, Z0, ST, SLAB = K.XC, K.Z0, K.ST, K.SLAB
YP = K.AXIS_HALF + K.PV0                 # 3000: the podiums' AXIS faces are y +-3000
YT = K.AXIS_HALF + K.TV0                 # 3600: the towers' AXIS faces are y +-3600


def mall_bridge(b, rng):
    x0, x1 = K.MALL_BR_X
    z4, z5, z6 = F(4), F(5), F(6)
    ye = YP + 8.0                         # the decks butt the podium slabs, 8 cm inside the faces
    # decks: storey 4 whole, storey 5 with a long well, the roof
    b.bx("mall_deck", "floor_pale", x0 + 4.0, x1 - 4.0, -ye, ye, z4 - SLAB, z4)
    well = (XC - 300.0, XC + 300.0, -2400.0, 2400.0)
    K.rect_minus(b, "mall_deck", "floor_pale", x0 + 4.0, x1 - 4.0, -ye, ye, z5 - SLAB, z5, [well])
    K.glass_rail(b, "mall_wellrail", well[0], well[0], well[2], well[3], z5)
    K.glass_rail(b, "mall_wellrail", well[1], well[1], well[2], well[3], z5)
    K.glass_rail(b, "mall_wellrail", well[0], well[1], well[2], well[2], z5)
    K.glass_rail(b, "mall_wellrail", well[0], well[1], well[3], well[3], z5)
    yr = YP - 5.0
    b.bx("mall_roof", "frame_matte", x0 - 6.0, x1 + 6.0, -yr, yr, z6 - SLAB, z6)
    # soffit, cross beams and the two bearing lines on columns in the plazas
    b.bx("mall_soffit", "frame_matte", x0, x1, -yr, yr, z4 - 96.0, z4 - 90.0)
    y = -2700.0
    while y <= 2700.0:
        b.bx("mall_crossbeam", "frame", x0 + 4.0, x1 - 4.0, y - 15.0, y + 15.0, z4 - 90.0, z4 - SLAB)
        y += 600.0
    for sy in (-1.0, 1.0):
        yc = sy * 1750.0
        b.bx("mall_capbeam", "frame", x0, x1, yc - 40.0, yc + 40.0, z4 - 176.0, z4 - 96.0)
        for xc in (x0 + 50.0, x1 - 50.0):
            b.bx("mall_column", "frame", xc - 45.0, xc + 45.0, yc - 45.0, yc + 45.0, Z0 - 1.5, z4 - 176.0)
            b.bx("mall_columnbase", "frame_matte", xc - 65.0, xc + 65.0, yc - 65.0, yc + 65.0, Z0 - 1.5, Z0 + 28.0)
    # glass walls with trusses
    for sx, xw in ((-1.0, x0), (1.0, x1)):
        xi = xw - sx * 16.0               # truss line just inside the glass
        b.bx("mall_glass", "glass_bridge", xw - 2.0, xw + 2.0, -yr, yr, z4 + 22.0, z6 - 45.0)
        for z in (z4, z5, z6):
            b.bx("mall_band", "frame", xw - 6.0, xw + 6.0, -yr, yr, z - 45.0, z + 22.0)
        b.bx("mall_chord", "frame", xi - 16.0, xi + 16.0, -yr, yr, z4 - 90.0, z4 - 45.0)
        b.bx("mall_chord", "frame", xi - 16.0, xi + 16.0, -yr, yr, z6 - 90.0, z6 - 45.0)
        y = -2700.0
        while y <= 2700.0:
            b.bx("mall_post", "frame", xi - 15.0, xi + 15.0, y - 15.0, y + 15.0, z4 - 45.0, z6 - 90.0)
            if y < 2700.0:
                K.xbrace(b, "mall_brace", "frame", xi, y + 15.0, y + 585.0, z4 + 22.0, z6 - 90.0, 18.0)
            y += 600.0
        y = -yr + 200.0
        while y < yr - 1.0:
            b.bx("mall_mullion", "frame", xw + sx * 2.0, xw + sx * 14.0, y - 5.0, y + 5.0, z4 - 45.0, z6 + 22.0)
            y += 200.0
        b.bx("mall_roofline", "glow", xw + sx * 6.0, xw + sx * 9.0, -yr, yr, z6 + 24.0, z6 + 32.0)
    # ceilings, kiosks, benches, planters
    for zc in (z5 - SLAB, z6 - SLAB):
        y = -2700.0
        while y <= 2700.0:
            for xa, xb in ((x0 + 150.0, XC - 380.0), (XC + 380.0, x1 - 150.0)):
                b.bx("mall_ceiling", "ceil", xa, xb, y - 12.0, y + 12.0, zc - 5.0, zc - 1.0)
            y += 300.0
    names = ["JUICE + CO", "LUMEN", "PAPER KITE", "NOON", "FOLD", "SALT & ASH", "ORBIT", "VERA"]
    i = 0
    for z in (z4, z5):
        for yk in (-1950.0, -650.0, 650.0, 1950.0):
            for sx in (-1.0, 1.0):
                if z == z4 and sx > 0:
                    xk = XC                   # one row down the middle of the lower deck, under the well
                    if i % 2:
                        i += 1
                        continue
                else:
                    xk = XC + sx * 760.0
                b.bx("mall_kiosk", "charcoal", xk - 160.0, xk + 160.0, yk - 110.0, yk + 110.0, z, z + 105.0)
                b.bx("mall_kiosk_top", "white", xk - 170.0, xk + 170.0, yk - 120.0, yk + 120.0, z + 105.0, z + 110.0)
                b.bx("mall_kiosk_glow", "glow", xk - 162.0, xk + 162.0, yk - 112.0, yk + 112.0, z + 8.0, z + 14.0)
                for cx, cy in ((-150.0, -100.0), (150.0, -100.0), (-150.0, 100.0), (150.0, 100.0)):
                    b.bx("mall_kiosk_post", "frame", xk + cx - 4.0, xk + cx + 4.0, yk + cy - 4.0, yk + cy + 4.0,
                         z + 110.0, z + 250.0)
                b.bx("mall_kiosk_roof", "frame", xk - 175.0, xk + 175.0, yk - 125.0, yk + 125.0, z + 250.0, z + 262.0)
                b.bx("mall_kiosk_sign", "neon_cyan" if i % 3 == 0 else ("neon_amber" if i % 3 == 1 else "neon_pink"),
                     xk - 120.0, xk + 120.0, yk - 128.0, yk - 125.0, z + 222.0, z + 246.0)
                b.text("kiosk", names[i % len(names)], xk, yk - 130.0, z + 190.0, -90.0, 26.0)
                i += 1
        for yk in (-2550.0, -1300.0, 0.0, 1300.0, 2550.0):
            for sx in (-1.0, 1.0):
                xb = XC + sx * 1080.0
                b.bx("mall_bench", "teak", xb - 22.0, xb + 22.0, yk - 90.0, yk + 90.0, z + 38.0, z + 45.0)
                b.bx("mall_bench_leg", "frame", xb - 18.0, xb + 18.0, yk - 80.0, yk - 72.0, z, z + 38.0)
                b.bx("mall_bench_leg", "frame", xb - 18.0, xb + 18.0, yk + 72.0, yk + 80.0, z, z + 38.0)
                K.planter(b, "mall_planter", xb - 35.0, xb + 35.0, yk + 130.0, yk + 290.0, z, 50.0)
    for sx, yaw in ((-1.0, 180.0), (1.0, 0.0)):
        b.text("mall_name", "THE CROSSING", (x0 if sx < 0 else x1) + sx * 16.0, 0.0, z5 + 170.0, yaw, 230.0,
               (255, 226, 190))
    b.no_collision("mall_ceiling", "mall_brace")


def tube(b, tag, x0, x1, n, glass, glass_roof, rec):
    """A glass tube bridge at storey n between the two towers' AXIS faces (y -YT..YT). rec is how far the
    towers' glass line sits behind their faces at that storey (the balcony depth, or 0)."""
    z, zt = F(n), F(n + 1) - 45.0         # floor top, roof top (the door opening in the towers is this high)
    ye = YT + 8.0
    b.bx(tag + "_deck", "floor_dark", x0 + 3.0, x1 - 3.0, -ye, ye, z - SLAB, z)
    b.bx(tag + "_roof", glass if glass_roof else "frame_matte", x0, x1, -YT + 6.0, YT - 6.0, zt - 20.0, zt)
    for sx, xw in ((-1.0, x0), (1.0, x1)):
        b.bx(tag + "_glass", glass, xw - 2.0, xw + 2.0, -YT + 6.0, YT - 6.0, z, zt - 20.0)
        b.bx(tag + "_chord", "frame", xw - 14.0, xw + 14.0, -YT + 6.0, YT - 6.0, z - 78.0, z - SLAB)
        b.bx(tag + "_chord", "frame", xw - 10.0, xw + 10.0, -YT + 6.0, YT - 6.0, zt - 20.0, zt + 6.0)
        b.bx(tag + "_edgeline", "glow", xw - sx * 8.0, xw - sx * 4.0, -YT + 10.0, YT - 10.0, z + 0.6, z + 4.0)
        y = -YT + 100.0
        k = 0
        while y < YT - 50.0:
            b.bx(tag + "_rib", "frame", xw - 7.0, xw + 7.0, y - 7.0, y + 7.0, z - SLAB, zt - 20.0)
            if not glass_roof and k % 2 == 0 and y + 800.0 < YT - 50.0:
                K.xbrace(b, tag + "_brace", "frame", xw - sx * 9.0, y + 7.0, y + 793.0, z + 6.0, zt - 26.0, 12.0)
            y += 400.0
            k += 1
        # in a balcony storey the tower's glass line is behind its face: glass side walls out to the door frame
        for sy in (-1.0, 1.0) if rec > 0.0 else ():
            ya, yb = sorted((sy * YT, sy * (YT + rec + 1.0)))
            b.bx(tag + "_vestibule", glass, xw - 2.0, xw + 2.0, ya, yb, z, zt)
    y = -YT + 100.0
    while y < YT - 50.0:
        b.bx(tag + "_roofrib", "frame", x0, x1, y - 6.0, y + 6.0, zt - 8.0, zt + 6.0)
        y += 400.0
    b.bx(tag + "_ceilingline", "glow", (x0 + x1) / 2.0 - 6.0, (x0 + x1) / 2.0 + 6.0, -YT + 60.0, YT - 60.0,
         zt - 25.0, zt - 21.0)
    for sy in (-1.0, 1.0):
        yd = sy * (YT + rec + 3.0)
        b.bx(tag + "_doorframe", "frame", x0 - 8.0, x0 + 8.0, yd - 8.0, yd + 8.0, z, zt)
        b.bx(tag + "_doorframe", "frame", x1 - 8.0, x1 + 8.0, yd - 8.0, yd + 8.0, z, zt)
        b.bx(tag + "_doorframe", "frame", x0 - 8.0, x1 + 8.0, yd - 8.0, yd + 8.0, zt - 14.0, zt)
    b.bx(tag + "_underbeam", "frame", x0 + 20.0, x1 - 20.0, -YT + 6.0, -YT + 300.0, z - 140.0, z - 78.0)
    b.bx(tag + "_underbeam", "frame", x0 + 20.0, x1 - 20.0, YT - 300.0, YT - 6.0, z - 140.0, z - 78.0)
    b.no_collision(tag + "_brace")


def belt_link(b, lot):
    """Mall storey 5 (east door of the podium) onto the path of the Meridian Belt's east leg, by a stile: the
    Belt's glass rail (top z -2186) and planted bed (shrubs to z -2183, twin_survey.json) stay exactly as they
    are, the link climbs 1 m, crosses over them on a steel plate (underside z -2176) and comes down a flight
    onto the Belt's own paving."""
    t = "link_" + lot.name
    s = lot.s
    y0, y1 = lot.yy(K.LINK_V0, K.LINK_V1)
    va, vf = K.LINK_V0 + 80.0, K.LINK_V1 - 80.0          # the stile: 2.4 m wide, in the middle of the 4 m link
    c0, c1 = lot.yy(va, vf)
    ca, cf = lot.y(va), lot.y(vf)                         # its AXIS-side and far-side edges
    zf, zb = F(5), K.BELT_DECK_Z
    zo = zf + 100.0                                       # the crossing: over the Belt's rail and planting
    xa = K.PX1 - 8.0                                      # the podium slab's edge
    xe = K.BELT_EDGE_X                                    # west edge of the Belt's deck slab
    xu = xe - 260.0                                       # foot of the steps up
    xt = xe - 50.0                                        # head of the steps up
    xl0, xl1 = xe + 220.0, xe + 350.0                     # the landing, on the Belt's path beside the bed
    # the level deck from the mall door, on two girders (they clear the Belt's portal beams, top z -2408)
    b.bx(t + "_deck", "floor_pale", xa, xu, y0, y1, zf - 40.0, zf)
    b.bx(t + "_deck", "floor_pale", xu, xe - 2.0, c0, c1, zf - 40.0, zf)
    for y in (y0 + 14.0, y1 - 14.0):
        b.bx(t + "_girder", "frame", K.PX1, xe - 2.0, y - 14.0, y + 14.0, zf - 123.0, zf - 40.0)
    for y in (y0, y1):
        b.bx(t + "_post", "frame", K.PX1 + 40.0, K.PX1 + 70.0, y - 15.0, y + 15.0, Z0 - 1.5, zf - 123.0)
    # seven steps up, the plate across, the landing on four posts that stand on the Belt's paving
    K.stair(b, t + "_step", xu, (c0 + c1) / 2.0, zf, zo, 1.0, c1 - c0, mk="floor_pale", going=30.0, cross="y")
    b.bx(t + "_step", "floor_pale", xt, xe - 2.0, c0, c1, zf, zo - 16.0)
    b.bx(t + "_stile", "floor_dark", xt, xl1, c0, c1, zo - 16.0, zo)
    b.bx(t + "_stile_edge", "glow", xt, xl1, c0 + 2.0, c0 + 5.0, zo, zo + 1.2)
    b.bx(t + "_stile_edge", "glow", xt, xl1, c1 - 5.0, c1 - 2.0, zo, zo + 1.2)
    for x in (xl0 + 6.0, xl1 - 6.0):
        for v in (va + 6.0, vf - 6.0):
            y = lot.y(v)
            b.bx(t + "_landingpost", "frame", x - 4.0, x + 4.0, y - 4.0, y + 4.0, zb, zo - 16.0)
    # the flight down onto the Belt, toward the AXIS junction: nine risers, solid down to the Belt's paving
    run = K.stair(b, t + "_flight", (xl0 + xl1) / 2.0, lot.y(va - 252.0), zb, zo, s, xl1 - xl0, mk="floor_pale",
                  going=28.0, cross="x")
    ang = math.degrees(math.atan2(zo - zb, run))
    ln = math.hypot(run, zo - zb)
    ym, zm = lot.y(va - run / 2.0), (zb + zo) / 2.0
    for x in (xl0 + 3.0, xl1 - 3.0):
        b.rbox(t + "_flightrail", "steel", x, ym, zm + 105.0, ln, 5.0, 5.0, yaw=90.0 * s, pitch=ang)
        b.rbox(t + "_flightglass", "glass_rail", x, ym, zm + 56.0, ln, 3.0, 84.0, yaw=90.0 * s, pitch=ang)
        yb = lot.y(va - run)
        b.bx(t + "_flightpost", "frame", x - 3.0, x + 3.0, yb - 3.0, yb + 3.0, zb, zb + 112.0)
    # glass rails: the deck, the steps, the crossing and the landing
    for y in (y0, y1):
        K.glass_rail(b, t + "_rail", xa + 8.0, xu, y, y, zf)
    K.glass_rail(b, t + "_rail", xu, xu, y0, c0, zf)
    K.glass_rail(b, t + "_rail", xu, xu, c1, y1, zf)
    for y in (c0, c1):
        K.glass_rail(b, t + "_rail", xu, xt, y, y, zf, h=210.0)
    K.glass_rail(b, t + "_rail", xt, xl0, ca, ca, zo)
    K.glass_rail(b, t + "_rail", xt, xl1, cf, cf, zo)
    K.glass_rail(b, t + "_rail", xl1, xl1, c0, c1, zo)
    # a gate at the foot of the steps up, and a frame at the foot of the flight on the Belt
    for y in (c0, c1):
        b.bx(t + "_gatepost", "frame", xu - 14.0, xu, y - 7.0, y + 7.0, zf, zf + 330.0)
    b.bx(t + "_gatehead", "frame", xu - 14.0, xu, c0 - 7.0, c1 + 7.0, zf + 330.0, zf + 370.0)
    b.bx(t + "_gateglow", "glow", xu - 16.0, xu - 14.0, c0 + 20.0, c1 - 20.0, zf + 336.0, zf + 342.0)
    b.text(t, "MERIDIAN BELT", xu - 18.0, (c0 + c1) / 2.0, zf + 352.0, 180.0, 22.0, (255, 226, 190))
    yg = lot.y(va - run - 10.0)
    for x in (xl0 + 4.0, xl1 - 4.0):
        b.bx(t + "_beltpost", "frame", x - 4.0, x + 4.0, yg - 4.0, yg + 4.0, zb, zb + 250.0)
    b.bx(t + "_belthead", "frame", xl0, xl1, yg - 4.0, yg + 4.0, zb + 250.0, zb + 284.0)
    b.text(t, "THE CROSSING", (xl0 + xl1) / 2.0, yg - s * 6.0, zb + 267.0, lot.yaw_axis, 14.0, (255, 226, 190))
    # the door surround in the podium face
    b.bx(t + "_doorframe", "frame", K.PX1 - 10.0, K.PX1 + 10.0, y0 - 10.0, y0, zf, F(6) - 45.0)
    b.bx(t + "_doorframe", "frame", K.PX1 - 10.0, K.PX1 + 10.0, y1, y1 + 10.0, zf, F(6) - 45.0)
    b.bx(t + "_doorcanopy", "frame", K.PX1, K.PX1 + 90.0, y0 - 30.0, y1 + 30.0, zf + 290.0, zf + 302.0)
    b.text(t, "TO THE MERIDIAN BELT", K.PX1 - 30.0, (y0 + y1) / 2.0, zf + 262.0, 180.0, 20.0, (255, 226, 190))


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    K.materials()
    K.destroy_own(P)
    b = K.Batch(P, "Bridges")
    rng = random.Random(6100)
    mall_bridge(b, rng)
    tube(b, "mid", K.MID_BR_X[0], K.MID_BR_X[1], K.MID_BR_F, "glass_bridge", False, K.BALC)
    tube(b, "top", K.TOP_BR_X[0], K.TOP_BR_X[1], K.TOP_BR_F, "glass_shop", True, 0.0)
    for lot in K.LOTS:
        belt_link(b, lot)
    b.flush()
    K.log(f"twin_a_skybridges: mall bridge decks at z {F(4):.0f} and {F(5):.0f} (underside {F(4) - 96.0:.0f}, "
          f"street lamps top -2903); mid bridge deck z {F(K.MID_BR_F):.0f}; top bridge deck z {F(K.TOP_BR_F):.0f}; "
          f"walkway links cross the Belt rail at z {F(5) + 100.0:.0f} and land on its deck at z "
          f"{K.BELT_DECK_Z:.0f}; counts {K.COUNT}")


try:
    run()
except Exception:  # noqa: BLE001
    K.log("ERROR\n" + traceback.format_exc())
K.write_log(__file__)
