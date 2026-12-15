"""twin_a_parking: the underground garage of Ryan's twin towers, its four ramps and the blue P signs.

Ryan (Dec 15, in words): "Parking underground only: blue P signs at ramp entrances at the street corners."

What it builds, under and on each lot (label prefix TWIN_PARK_, folder City/Twin/Parking):
- Two garage mouths per lot, at the far street corners: the open ground-floor bay at the far end of the podium's
  east face and of its west face (twin_a_podium.py leaves them open). Each has a dark drive apron, a barrier arm,
  a ticket post and a second arm on the way out.
- Blue P signs at every mouth: a lit blue header over the opening ("P  PARKING"), a blue blade sign standing out
  from the facade with a white P on both sides, and a 4 m blue P totem at the corner of the lot, facing both
  ways along the avenue. Twelve signs, four mouths.
- Behind each mouth the cars turn toward the AXIS and go down a real ramp (16 %, 6.6 m wide, 25 m long) in a
  well in the ground floor (guard walls round it, lit side walls, a height sign where the floor closes over
  it), down to basement B1.
- Basements B1 and B2 under the whole podium (86 x 72 m each, floors 4 m and 7.6 m below the ground floor):
  retaining walls, floor slabs, columns, lit ceilings, about 200 marked bays a level with parked cars in about
  half of them, a ramp from B1 down to B2, and the lift core carried down with lift doors on both levels, so the
  garage joins the towers through real doors. No parking anywhere above ground.

ONE THING THIS SCRIPT DOES NOT DO: the lots' own ground pad (gridx_lot_pad, a 1 cm sheet at z -3800..-3799,
job 2's actor) still lies across the two ramp wells, so until it is opened the ramps are covered 19 cm below
the floor and each well reads as a shallow paved recess. RULES.md rule 2 forbids changing another job's actor,
so opening it is left to twin_b_padcut.py, which is NOT in twin_order.txt and needs Ryan's OK.

On start it destroys only TWIN_PARK_ actors. Run after twin_a_podium.py. Nothing outside the lots is touched;
nothing is saved.

Run:  py "Scripts/twin_a_parking.py"     Log: twin_a_parking.txt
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

P = K.ROOT + "PARK_"
F = K.F
XC, Z0 = K.XC, K.Z0
PX0, PX1, PV0, PV1 = K.PX0, K.PX1, K.PV0, K.PV1
VA, VB = K.RAMP_VA, K.RAMP_VB                       # head of the ramp; where the ground floor closes over it
D0, D1 = K.RAMP_D0, K.RAMP_D1
ZB1, ZB2 = Z0 - K.B_DEPTH[0], Z0 - K.B_DEPTH[1]     # floor tops of B1 and B2
VE = VA - K.B_DEPTH[0] / K.RAMP_SLOPE               # foot of the entrance ramps, on B1
ZCEIL = Z0 - 50.0                                   # underside of B1's ceiling (it hangs just under the lot pad)
ZPIT = ZB2 - 30.0                                   # underside of the B2 slab
CORE = (XC - 700.0, XC + 700.0, 3300.0, 4500.0)     # the lift core, as in twin_a_podium.py
SPINES = [PV0 + j * K.BV for j in (1, 3, 5, 7)]     # the column rows; bays stand back to back along them
AISLES = [1660.0] + [PV0 + j * K.BV for j in (2, 4, 6)] + [8010.0]
BAY_X0, BAY_X1, BAY_W, BAY_L = PX0 + 900.0, PX1 - 900.0, 260.0, 490.0
IN_RAMP = (XC - 1200.0, XC + 1050.0, 8300.0, 8860.0)     # the ramp from B1 down to B2 (a hole in the B1 slab)
PAINT = ["white", "white", "charcoal", "charcoal", "steel", "steel", "red", "cloth_navy", "cloth_tan", "frame_matte"]
WHITE = (255, 255, 255)
CARS = [0]
SIGNS = [0]


class Side:
    """The east or west side of a podium: d is measured in from that face."""

    def __init__(self, key):
        self.key = key
        self.xf = PX0 if key == "W" else PX1
        self.sx = 1.0 if key == "W" else -1.0

    def x(self, d):
        return self.xf + self.sx * d

    def xx(self, d0, d1):
        a, c = self.x(d0), self.x(d1)
        return (a, c) if a <= c else (c, a)


def sb(b, tag, mk, lot, sd, d0, d1, v0, v1, z0, z1):
    x0, x1 = sd.xx(d0, d1)
    b.uv(tag, mk, lot, x0, x1, v0, v1, z0, z1)


def ptext(b, tag, text, x, y, z, yaw, size):
    b.text(tag, text, x, y, z, yaw, size, WHITE)
    if text == "P":
        SIGNS[0] += 1


# ------------------------------------------------------------------ a garage mouth, its signs and its ramp
def mouth(b, lot, sd):
    t = f"{lot.name}{sd.key}"
    s = lot.s
    face = K.lot_faces(lot, PX0, PX1, PV0, PV1)[sd.key]
    yaw_out = K.face_yaw(face)
    # the drive apron: dark asphalt from the lot edge through the mouth
    sb(b, t + "_apron", "asphalt", lot, sd, -100.0, 8.0, VA + 24.0, PV1 - 24.0, Z0 - 1.5, Z0 - 0.7)
    sb(b, t + "_apron", "asphalt", lot, sd, 8.0, 792.0, VA + 2.0, PV1 - 16.0, Z0, Z0 + 0.8)
    sb(b, t + "_apron_line", "line_yellow", lot, sd, -100.0, 400.0, VA + 405.0, VA + 417.0, Z0 + 0.8, Z0 + 1.3)
    sb(b, t + "_apron_stop", "line_white", lot, sd, 100.0, 130.0, VA + 30.0, VA + 400.0, Z0 + 0.8, Z0 + 1.3)
    # barrier arms (in on the AXIS-side lane, out on the far lane), ticket post
    sb(b, t + "_barrier_post", "frame", lot, sd, 40.0, 62.0, VA + 40.0, VA + 62.0, Z0, Z0 + 105.0)
    sb(b, t + "_barrier_arm", "white", lot, sd, 47.0, 55.0, VA + 62.0, VA + 380.0, Z0 + 92.0, Z0 + 100.0)
    sb(b, t + "_barrier_post", "frame", lot, sd, 40.0, 62.0, PV1 - 80.0, PV1 - 58.0, Z0, Z0 + 105.0)
    sb(b, t + "_barrier_arm", "white", lot, sd, 47.0, 55.0, PV1 - 380.0, PV1 - 80.0, Z0 + 92.0, Z0 + 100.0)
    for k in range(3):
        sb(b, t + "_barrier_band", "red", lot, sd, 46.0, 56.0, VA + 110.0 + k * 100.0, VA + 140.0 + k * 100.0,
           Z0 + 91.0, Z0 + 101.0)
        sb(b, t + "_barrier_band", "red", lot, sd, 46.0, 56.0, PV1 - 340.0 + k * 100.0, PV1 - 310.0 + k * 100.0,
           Z0 + 91.0, Z0 + 101.0)
    sb(b, t + "_ticket", "charcoal", lot, sd, 70.0, 92.0, VA + 392.0, VA + 430.0, Z0, Z0 + 122.0)
    sb(b, t + "_ticket_screen", "screen", lot, sd, 68.0, 70.0, VA + 398.0, VA + 424.0, Z0 + 88.0, Z0 + 112.0)

    # ---- the blue P signs
    m0, m1 = lot.yy(VA, PV1)                     # the mouth bay along the face
    mid = (m0 + m1) / 2.0
    zh = F(2) - 150.0
    K.fbox(b, t + "_p_header", "sign_blue", face, m0 + 40.0, m1 - 40.0, 12.0, 22.0, zh, zh + 100.0)
    K.fbox(b, t + "_p_header_trim", "glow_white", face, m0 + 40.0, m1 - 40.0, 12.0, 23.0, zh - 4.0, zh)
    # (seen from the street the P stands left of the word: on the west face left is -y, on the east face +y)
    x, y = K.face_point(face, mid - sd.sx * 250.0, 24.0)
    ptext(b, t + "_p", "P", x, y, zh + 50.0, yaw_out, 84.0)
    x, y = K.face_point(face, mid + sd.sx * 60.0, 24.0)
    ptext(b, t + "_p", "PARKING", x, y, zh + 50.0, yaw_out, 56.0)
    # the blade sign at the mouth's AXIS-side post, a P on both sides
    ab = lot.y(VA)
    K.fbox(b, t + "_p_blade_arm", "frame", face, ab - 4.0, ab + 4.0, 14.0, 98.0, F(2) + 152.0, F(2) + 160.0)
    K.fbox(b, t + "_p_blade", "sign_blue", face, ab - 5.0, ab + 5.0, 22.0, 98.0, F(2) + 30.0, F(2) + 152.0)
    for sy, yaw in ((1.0, 90.0), (-1.0, -90.0)):
        x, y = K.face_point(face, ab + sy * 6.5, 60.0)
        ptext(b, t + "_p", "P", x, y, F(2) + 92.0, yaw, 72.0)
    # the totem at the corner of the lot, facing both ways along the avenue
    v0, v1 = PV1 - 46.0, PV1 - 16.0
    sb(b, t + "_p_totem", "frame", lot, sd, -78.0, -22.0, v0, v1, Z0 - 1.5, Z0 + 400.0)
    sb(b, t + "_p_totem_field", "sign_blue", lot, sd, -75.0, -25.0, v0 - 1.5, v1 + 1.5, Z0 + 262.0, Z0 + 392.0)
    sb(b, t + "_p_totem_cap", "glow_white", lot, sd, -78.0, -22.0, v0, v1, Z0 + 400.0, Z0 + 404.0)
    ty0, ty1 = lot.yy(v0 - 2.5, v1 + 2.5)
    ptext(b, t + "_p", "P", sd.x(-50.0), ty1, Z0 + 330.0, 90.0, 60.0)
    ptext(b, t + "_p", "P", sd.x(-50.0), ty0, Z0 + 330.0, -90.0, 60.0)

    # ---- the ramp well and the ramp down to B1
    xm = sd.x((D0 + D1) / 2.0)
    ang = math.degrees(math.atan(K.RAMP_SLOPE))
    run = VA - VE
    ln = math.hypot(run, K.B_DEPTH[0])
    ymid = lot.y((VA + VE) / 2.0)
    zmid = Z0 - K.B_DEPTH[0] / 2.0
    # yaw 90 points the slab's long axis along +y; a positive pitch lifts its +y end (the head, on lot N)
    b.rbox(t + "_ramp", "asphalt", xm, ymid, zmid - 12.7, ln, D1 - D0, 25.0, yaw=90.0, pitch=s * ang)
    b.rbox(t + "_ramp_line", "line_yellow", xm, ymid, zmid + 0.7, ln - 60.0, 10.0, 1.0, yaw=90.0, pitch=s * ang)
    sb(b, t + "_ramp_wall", "core", lot, sd, D1, D1 + 30.0, VE, VA + 20.0, ZB1, Z0 - 21.0)
    sb(b, t + "_ramp_wall", "core", lot, sd, D0 - 30.0, D0, VE, VA + 20.0, ZB1, Z0 - 21.0)
    sb(b, t + "_ramp_wall", "core", lot, sd, D0, D1, VA, VA + 20.0, ZB1, Z0 - 21.0)
    for d0, d1 in ((D0, D0 + 2.0), (D1 - 2.0, D1)):
        sb(b, t + "_ramp_light", "glow_white", lot, sd, d0, d1, VB, VA, Z0 - 70.0, Z0 - 64.0)
        sb(b, t + "_ramp_light", "glow_white", lot, sd, d0, d1, VE + 100.0, VB - 100.0, ZB1 + 230.0, ZB1 + 236.0)
    # guard walls round the well at ground level (open at its head, where the cars turn in)
    sb(b, t + "_well_guard", "frame_matte", lot, sd, D1, D1 + 30.0, VB - 30.0, VA, Z0, Z0 + 110.0)
    sb(b, t + "_well_guard", "frame_matte", lot, sd, D0 - 30.0, D0, VB - 30.0, VA, Z0, Z0 + 110.0)
    sb(b, t + "_well_guard", "frame_matte", lot, sd, D0, D1, VB - 30.0, VB, Z0, Z0 + 110.0)
    sb(b, t + "_well_guard_glow", "glow", lot, sd, D0 - 30.0, D1 + 30.0, VB - 30.0, VB, Z0 + 110.0, Z0 + 113.0)
    sb(b, t + "_well_header", "sign_blue", lot, sd, D0, D1, VB, VB + 3.0, Z0 + 20.0, Z0 + 100.0)
    b.text(t + "_height", "MAX 2.0 m", xm, lot.y(VB + 5.0), Z0 + 60.0, lot.yaw_far, 46.0, WHITE)
    b.light(t + "_ramp", xm, lot.y(VE + 300.0), ZB1 + 260.0, 700.0, 2200.0, (235, 240, 255))
    b.no_collision(t + "_ramp_line", t + "_apron_line", t + "_apron_stop")


# ------------------------------------------------------------------ the basements
def car(b, x, y, z, rng):
    """A simple parked car, its length along y."""
    mk = rng.choice(PAINT)
    w, ln = rng.uniform(86.0, 92.0), rng.uniform(205.0, 228.0)
    nose = rng.choice([-1.0, 1.0])
    b.bx("car_body", mk, x - w, x + w, y - ln, y + ln, z + 26.0, z + 82.0)
    c0, c1 = sorted((y - nose * (ln - 45.0), y + nose * (ln - 150.0)))
    b.bx("car_cabin", "glass", x - w + 7.0, x + w - 7.0, c0, c1, z + 82.0, z + 128.0)
    b.bx("car_roof", mk, x - w + 12.0, x + w - 12.0, c0 + 22.0, c1 - 22.0, z + 128.0, z + 132.0)
    for dx in (-(w - 9.0), w - 9.0):
        for dy in (-(ln - 68.0), ln - 68.0):
            b.rod("car_wheel", "cloth_black", x + dx, y + dy, z + 32.0, 20.0, 32.0, pitch=90.0)
    for dx in (-(w - 22.0), w - 22.0):
        yl = y + nose * ln
        b.bx("car_lamp", "glow_white", x + dx - 12.0, x + dx + 12.0, min(yl, yl + nose), max(yl, yl + nose), z + 58.0,
             z + 68.0)
    CARS[0] += 1


def in_core(x, v, m):
    return CORE[0] - m < x < CORE[1] + m and CORE[2] - m < v < CORE[3] + m


def basements(b, lot, rng):
    t = lot.name
    s = lot.s
    wells = K.ramp_wells(lot)
    y0, y1 = lot.yy(PV0 + 30.0, PV1 - 30.0)
    # retaining walls, slabs, B1's ceiling under the ground floor (open over the two ramp wells)
    b.uv(t + "_b_wall", "core", lot, PX0, PX1, PV0, PV0 + 30.0, ZPIT, Z0 - 21.0)
    b.uv(t + "_b_wall", "core", lot, PX0, PX1, PV1 - 30.0, PV1, ZPIT, Z0 - 21.0)
    b.uv(t + "_b_wall", "core", lot, PX0, PX0 + 30.0, PV0 + 30.0, PV1 - 30.0, ZPIT, Z0 - 21.0)
    b.uv(t + "_b_wall", "core", lot, PX1 - 30.0, PX1, PV0 + 30.0, PV1 - 30.0, ZPIT, Z0 - 21.0)
    iy0, iy1 = lot.yy(IN_RAMP[2], IN_RAMP[3])
    K.rect_minus(b, t + "_b_slab", "slab", PX0 + 30.0, PX1 - 30.0, y0, y1, ZB1 - 30.0, ZB1,
                 [(IN_RAMP[0], IN_RAMP[1], iy0, iy1)])
    b.bx(t + "_b_slab", "slab", PX0 + 30.0, PX1 - 30.0, y0, y1, ZPIT, ZB2)
    K.rect_minus(b, t + "_b_soffit", "soffit", PX0 + 30.0, PX1 - 30.0, y0, y1, ZCEIL, Z0 - 21.0, wells)
    # the lift core carried down, with lift doors on both levels
    b.uv(t + "_b_core", "core", lot, CORE[0], CORE[1], CORE[2], CORE[2] + 30.0, ZB2, ZCEIL)
    b.uv(t + "_b_core", "core", lot, CORE[0], CORE[1], CORE[3] - 30.0, CORE[3], ZB2, ZCEIL)
    b.uv(t + "_b_core", "core", lot, CORE[0], CORE[0] + 30.0, CORE[2] + 30.0, CORE[3] - 30.0, ZB2, ZCEIL)
    b.uv(t + "_b_core", "core", lot, CORE[1] - 30.0, CORE[1], CORE[2] + 30.0, CORE[3] - 30.0, ZB2, ZCEIL)
    for name, zf in (("B1", ZB1), ("B2", ZB2)):
        for dx in (-450.0, -150.0, 150.0, 450.0):
            b.uv(t + "_b_liftdoor", "steel", lot, XC + dx - 55.0, XC + dx + 55.0, CORE[2] - 4.0, CORE[2], zf + 1.0,
                 zf + 221.0)
            b.uv(t + "_b_liftlamp", "glow_white", lot, XC + dx - 30.0, XC + dx + 30.0, CORE[2] - 3.0, CORE[2],
                 zf + 232.0, zf + 238.0)
        b.uv(t + "_b_liftsign", "sign_blue", lot, XC - 120.0, XC + 120.0, CORE[2] - 3.0, CORE[2], zf + 246.0, zf + 300.0)
        b.text(t + "_level", name + "  LIFTS", XC, lot.y(CORE[2] - 5.0), zf + 273.0, lot.yaw_axis, 34.0, WHITE)
    # columns on the spine rows, through both levels
    for v in SPINES:
        for k in range(1, K.NBX):
            x = PX0 + k * (PX1 - PX0) / K.NBX
            if in_core(x, v, 60.0):
                continue
            b.uv(t + "_b_column", "frame_matte", lot, x - 35.0, x + 35.0, v - 35.0, v + 35.0, ZB2, ZCEIL)
    # the ramp from B1 down to B2, along the far wall, with guard walls on B1
    drop = ZB1 - ZB2
    lnr = math.hypot(IN_RAMP[1] - IN_RAMP[0], drop)
    b.rbox(t + "_b_ramp", "asphalt", (IN_RAMP[0] + IN_RAMP[1]) / 2.0, lot.y((IN_RAMP[2] + IN_RAMP[3]) / 2.0),
           (ZB1 + ZB2) / 2.0 - 12.7, lnr, IN_RAMP[3] - IN_RAMP[2], 25.0, yaw=0.0,
           pitch=-math.degrees(math.atan2(drop, IN_RAMP[1] - IN_RAMP[0])))
    b.uv(t + "_b_guard", "frame_matte", lot, IN_RAMP[0], IN_RAMP[1] + 20.0, IN_RAMP[2] - 20.0, IN_RAMP[2], ZB1, ZB1 + 100.0)
    b.uv(t + "_b_guard", "frame_matte", lot, IN_RAMP[1], IN_RAMP[1] + 20.0, IN_RAMP[2], IN_RAMP[3], ZB1, ZB1 + 100.0)
    b.text(t + "_level", "B2", IN_RAMP[0] + 200.0, lot.y(IN_RAMP[2] - 22.0), ZB1 + 60.0, lot.yaw_axis, 60.0, WHITE)
    # each level: marked bays back to back along the spines, parked cars, ceiling lights over the aisles
    nb = int((BAY_X1 - BAY_X0) / BAY_W)
    for li, (zf, zc, fill) in enumerate(((ZB1, ZCEIL, 0.55), (ZB2, ZB1 - 30.0, 0.4))):
        for v in SPINES:
            b.uv(t + "_b_line", "line_white", lot, BAY_X0, BAY_X0 + nb * BAY_W, v - 5.0, v + 5.0, zf, zf + 0.6)
            for i in range(nb + 1):
                x = BAY_X0 + i * BAY_W
                if in_core(x, v, 520.0):
                    continue
                b.uv(t + "_b_line", "line_white", lot, x - 5.0, x + 5.0, v - BAY_L, v + BAY_L, zf, zf + 0.6)
            for i in range(nb):
                x = BAY_X0 + (i + 0.5) * BAY_W
                for sv in (-1.0, 1.0):
                    vc = v + sv * 265.0
                    if in_core(x, vc, 400.0) or rng.random() > fill:
                        continue
                    car(b, x, lot.y(vc), zf, rng)
        for v in AISLES:
            x = PX0 + 400.0
            while x < PX1 - 800.0:
                over_well = li == 0 and any(w[0] - 300.0 < x + 250.0 < w[1] + 300.0 for w in wells) and v > VB - 200.0
                in_ramp = v > IN_RAMP[2] - 400.0 and IN_RAMP[0] - 300.0 < x + 250.0 < IN_RAMP[1] + 300.0
                if not over_well and not (li == 1 and in_ramp):
                    b.uv(t + "_b_ceiling", "ceil", lot, x, x + 500.0, v - 8.0, v + 8.0, zc - 6.0, zc - 1.0)
                x += 800.0
        for x in (XC - 2400.0, XC + 2400.0):
            b.light(t + "_b", x, lot.y(4800.0), zc - 60.0, 800.0, 3600.0, (235, 240, 255))
    b.no_collision(t + "_b_line", t + "_b_ceiling")


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    K.materials()
    K.destroy_own(P)
    b = K.Batch(P, "Parking")
    for lot in K.LOTS:
        rng = random.Random(9100 + (1 if lot.s > 0 else 2))
        for key in ("W", "E"):
            mouth(b, lot, Side(key))
        basements(b, lot, rng)
    for tag in ("car_lamp", "car_wheel"):
        b.no_collision(tag)
    b.flush()
    K.log(f"twin_a_parking: 4 garage mouths with 12 blue P signs ({SIGNS[0]} lit P faces), ramps from z {Z0:.0f} down to B1 at z "
          f"{ZB1:.0f}, B2 at z {ZB2:.0f}, {CARS[0]} parked cars; counts {K.COUNT}")
    K.log("note: the lot pads (gridx_lot_pad, z -3800..-3799) still cover the two ramp wells of each lot; "
          "twin_b_padcut.py opens them and needs Ryan's OK (it is not in twin_order.txt)")


try:
    run()
except Exception:  # noqa: BLE001
    K.log("ERROR\n" + traceback.format_exc())
K.write_log(__file__)
