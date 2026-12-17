"""twin_a_podium: the two podiums and the plaza base of Ryan's twin towers (blocks B-N1 and B-S1).

Ryan (Dec 15, in words): "Each sits on a wider podium that fills its lot; podium roofs (floors 15-18) are amenity
decks ... Ground floors 1-3: glass storefronts with clubs, bars, restaurants ... a sunken plaza with wide stairs
between them; escalators into the podium. Floors 4-8 mall, then apartments ... black steel frame, dark blue-black
glass, strong vertical mullion grid, recessed balconies on every apartment floor, warm interior light ... much
bigger than the buildings that were there, using the full lot size ... no fake facades (real floors behind the
glass)."

What it builds, per lot (label prefix TWIN_POD_, folder City/Twin/Podium):
- A paved base over the whole 90 x 90 m lot (top 1.5 cm under the ground floor, 1.5 cm over the sidewalks).
- The podium, 88 x 74 m and 14 storeys (53 m): it fills the lot but for a 1 m margin and the 15 m plaza strip on
  the AXIS boulevard side. Real floor slabs at every storey, 80 interior columns, the lift core with doors at
  every floor, ceiling lights.
- Storeys 1-3: black posts on an 8 m grid, clear shop glass, a band at each floor, and a real open doorway under a
  lit canopy into every shop unit (the units' side and back walls are built; their fit-out is twin_a_life.py).
  The AXIS face has a 24 m wide, two-storey entrance portal with a pair of escalators rising from the plaza court
  straight into the mall at storey 3, and the east and west faces leave a garage mouth open at the far corner
  (twin_a_parking.py builds the ramps).
- Storeys 4-8, the mall: glass with the vertical fin grid, lit ceilings, an atrium with scissor escalators from
  the ground floor to storey 8, and openings where the mall bridge (storeys 4-5, AXIS face) and the walkway link
  (storey 5, east face) come in (twin_a_skybridges.py), so both land on real mall floors.
- Storeys 9-14, apartments: the glass line set back 1.8 m behind glass balustrades (a recessed balcony on every
  floor), dividing walls between apartments, warm lit rooms.
- The podium roof (the floor of storey 15): a paved amenity deck with a parapet and glass rail
  (twin_a_rooftops.py furnishes it; the tower's shoulder stands on it).

On start it destroys only TWIN_POD_ actors. It rewrites the twin materials in /Game/Jobs/twin (run it first).
Nothing outside the two lots is touched; nothing is saved.

Run:  py "Scripts/twin_a_podium.py"     Log: twin_a_podium.txt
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

P = K.ROOT + "POD_"
PART = "Podium"
F = K.F
XC, Z0, ST, SLAB = K.XC, K.Z0, K.ST, K.SLAB
PX0, PX1, PV0, PV1 = K.PX0, K.PX1, K.PV0, K.PV1
NBX, NBV = K.NBX, K.NBV
BX = (PX1 - PX0) / NBX
BV = (PV1 - PV0) / NBV
CORE = (XC - 700.0, XC + 700.0, 3300.0, 4500.0)      # x0 x1 v0 v1, outer faces of the lift core
ATRIUM = (XC - 329.0, XC + 329.0, 2300.0, 2700.0)
HALL = (XC - 1178.0, XC + 1178.0, PV0, 2200.0)       # the two-storey entrance hall behind the portal
UNIT_D = K.UNIT_D


def hole(lot, x0, x1, v0, v1):
    y0, y1 = lot.yy(v0, v1)
    return (x0, x1, y0, y1)


def in_rect(x, v, r, m=0.0):
    return r[0] - m < x < r[1] + m and r[2] - m < v < r[3] + m


def build_lot(b, lot, rng):
    t = lot.name
    s = lot.s
    # ---- base and ground floor
    # (both leave the two garage ramp wells open: twin_a_parking.py builds the ramps and the basements)
    wells = K.ramp_wells(lot)
    ly0, ly1 = lot.yy(0.0, K.LOT_D)
    K.rect_minus(b, t + "_base", "pave", K.LOT_X0, K.LOT_X1, ly0, ly1, Z0 - 19.0, Z0 - 1.5, wells)
    fy0, fy1 = lot.yy(PV0 + 8.0, PV1 - 8.0)
    K.rect_minus(b, t + "_floor", "floor_pale", PX0 + 8.0, PX1 - 8.0, fy0, fy1, Z0 - 1.5, Z0, wells)

    # ---- slabs, storeys 2..15
    core_hole = hole(lot, CORE[0] + 30.0, CORE[1] - 30.0, CORE[2] + 30.0, CORE[3] - 30.0)
    y0, y1 = lot.yy(PV0 + 8.0, PV1 - 8.0)
    for n in range(2, K.POD_TOP + 1):
        holes = [core_hole]
        if n <= 8:
            holes.append(hole(lot, *ATRIUM))
        if n == 2:
            holes.append(hole(lot, HALL[0], HALL[1], PV0, HALL[3]))
        if n == 3:
            holes.append(hole(lot, XC - 170.0, XC + 170.0, PV0, 2030.0))
        if n == K.POD_TOP:
            K.rect_minus(b, t + "_roofdeck", "pave_pale", PX0 + 8.0, PX1 - 8.0, y0, y1, F(n) - 40.0, F(n), holes)
        else:
            K.rect_minus(b, t + "_slab", "floor_pale" if n <= 8 else "slab", PX0 + 8.0, PX1 - 8.0, y0, y1,
                         F(n) - SLAB, F(n), holes)

    # ---- lift core (to the podium roof; the tower script carries it on up)
    zt = F(K.POD_TOP) - 40.0
    b.uv(t + "_core", "core", lot, CORE[0], CORE[1], CORE[2], CORE[2] + 30.0, Z0, zt)
    b.uv(t + "_core", "core", lot, CORE[0], CORE[1], CORE[3] - 30.0, CORE[3], Z0, zt)
    b.uv(t + "_core", "core", lot, CORE[0], CORE[0] + 30.0, CORE[2] + 30.0, CORE[3] - 30.0, Z0, zt)
    b.uv(t + "_core", "core", lot, CORE[1] - 30.0, CORE[1], CORE[2] + 30.0, CORE[3] - 30.0, Z0, zt)
    for n in range(1, K.POD_TOP):
        for dx in (-450.0, -150.0, 150.0, 450.0):
            b.uv(t + "_liftdoor", "steel", lot, XC + dx - 55.0, XC + dx + 55.0, CORE[2] - 4.0, CORE[2], F(n) + 1.0, F(n) + 221.0)
            b.uv(t + "_liftlamp", "glow_white", lot, XC + dx - 30.0, XC + dx + 30.0, CORE[2] - 3.0, CORE[2],
                 F(n) + 232.0, F(n) + 238.0)

    # ---- interior columns on the bay grid
    for k in range(1, NBX):
        for j in range(1, NBV):
            x, v = PX0 + k * BX, PV0 + j * BV
            if in_rect(x, v, CORE, 40.0) or in_rect(x, v, ATRIUM, 40.0):
                continue
            z_from = F(3) if in_rect(x, v, HALL, 40.0) else Z0
            b.uv(t + "_column", "frame_matte", lot, x - 30.0, x + 30.0, v - 30.0, v + 30.0, z_from, F(K.POD_TOP) - 40.0)

    # ---- ceiling lights, storeys 1-8 (the apartments above are lit room by room by the curtain wall)
    for n in range(1, 9):
        zc = F(n + 1) - SLAB
        for k in range(NBX):
            for j in range(NBV):
                x, v = PX0 + (k + 0.5) * BX, PV0 + (j + 0.5) * BV
                if in_rect(x, v, CORE, 260.0) or in_rect(x, v, ATRIUM, 30.0):
                    continue
                if n == 1 and in_rect(x, v, HALL, 0.0):
                    continue
                if n == 2 and abs(x - XC) < 420.0 and v < 2100.0:
                    continue          # the court escalators come up through the storey-3 floor here
                b.uv(t + "_ceiling", "ceil", lot, x - 250.0, x + 250.0, v - 12.0, v + 12.0, zc - 5.0, zc - 1.0)

    # ---- ground-floor shop units: side walls at the bay lines, back walls 16 m in
    zu = F(2) - SLAB
    for k in range(2, NBX - 1):
        x = PX0 + k * BX
        b.uv(t + "_unitwall", "frame_matte", lot, x - 10.0, x + 10.0, PV1 - UNIT_D, PV1 - 14.0, Z0, zu)
        if k in (5, 6):
            continue
        top = F(3) - SLAB if k in (4, 7) else zu
        b.uv(t + "_unitwall", "frame_matte", lot, x - 10.0, x + 10.0, PV0 + 14.0, PV0 + UNIT_D, Z0, top)
    for j in range(2, NBV - 1):
        v = PV0 + j * BV
        w0 = K.RAMP_D1 + 30.0 if j == K.RAMP_BAY - 1 else 14.0     # this wall stops short of the garage ramp well
        b.uv(t + "_unitwall", "frame_matte", lot, PX0 + w0, PX0 + UNIT_D, v - 10.0, v + 10.0, Z0, zu)
        b.uv(t + "_unitwall", "frame_matte", lot, PX1 - UNIT_D, PX1 - w0, v - 10.0, v + 10.0, Z0, zu)
    b.uv(t + "_unitback", "core", lot, PX0 + UNIT_D, XC - 1200.0, PV0 + UNIT_D, PV0 + UNIT_D + 20.0, Z0, zu)
    b.uv(t + "_unitback", "core", lot, XC + 1200.0, PX1 - UNIT_D, PV0 + UNIT_D, PV0 + UNIT_D + 20.0, Z0, zu)
    b.uv(t + "_unitback", "core", lot, PX0 + UNIT_D, PX1 - UNIT_D, PV1 - UNIT_D - 20.0, PV1 - UNIT_D, Z0, zu)
    b.uv(t + "_unitback", "core", lot, PX0 + UNIT_D, PX0 + UNIT_D + 20.0, PV0 + UNIT_D + 20.0, PV1 - UNIT_D - 20.0, Z0, zu)
    b.uv(t + "_unitback", "core", lot, PX1 - UNIT_D - 20.0, PX1 - UNIT_D, PV0 + UNIT_D + 20.0, PV1 - UNIT_D - 20.0, Z0, zu)

    # ---- facades
    faces = K.lot_faces(lot, PX0, PX1, PV0, PV1)
    ramp_bay = K.vbay(lot, K.RAMP_BAY, NBV)
    side_doors = {K.vbay(lot, k, NBV) for k in K.SIDE_DOORS}
    K.storefront(b, t + "_shop_axis", faces["axis"], NBX, doors=set(K.AXIS_DOORS), gaps={4: 2, 5: 2, 6: 2})
    K.storefront(b, t + "_shop_far", faces["far"], NBX, doors=set(K.FAR_DOORS))
    K.storefront(b, t + "_shop_e", faces["E"], NBV, doors=side_doors, gaps={ramp_bay: 1})
    K.storefront(b, t + "_shop_w", faces["W"], NBV, doors=side_doors, gaps={ramp_bay: 1})
    link = lot.yy(K.LINK_V0, K.LINK_V1)
    opens = {"axis": [(K.MALL_BR_X[0], K.MALL_BR_X[1], K.MALL_BR_F0, K.MALL_BR_F1)],
             "E": [(link[0], link[1], 5, 5)], "W": [], "far": []}
    for key, face in faces.items():
        K.curtain(b, f"{t}_mall_{key}", face, K.MALL0, K.MALL1, "flush", rng, openings=opens[key],
                  glass="glass_bridge", lit="office", p_lit=0.85, room=800.0)
        K.curtain(b, f"{t}_apt_{key}", face, K.APT0, K.POD_TOP - 1, "balcony", rng, lit="apt", p_lit=0.5)
        a0, a1 = face[3], face[4]
        zp = F(K.POD_TOP)
        K.fbox(b, t + "_parapet", "frame", face, a0, a1, -10.0, 6.0, zp - 45.0, zp + 30.0)
        cut = [(K.SX0, K.SX1)] if key == "axis" else []
        for s0, s1 in K.spans(a0, a1, cut):
            K.fbox(b, t + "_deckrail", "glass_rail", face, s0, s1, -7.0, -4.0, zp + 30.0, zp + 128.0)
            K.fbox(b, t + "_deckrailcap", "steel", face, s0, s1, -9.0, -2.0, zp + 128.0, zp + 133.0)
    ya, yf = lot.y(PV0), lot.y(PV1)
    for x in (PX0, PX1):
        for y in (ya, yf):
            b.bx(t + "_corner", "frame", x - 20.0, x + 20.0, y - 20.0, y + 20.0, Z0, F(K.POD_TOP) + 30.0)

    # ---- escalators: plaza court to the mall at storey 3, through the portal
    for dx in (-80.0, 80.0):
        K.escalator(b, t + "_court_esc", XC + dx, lot.y(700.0), Z0, 0.0, s, 2.0 * ST)
    K.glass_rail(b, t + "_hallrail", HALL[0], XC - 170.0, lot.y(HALL[3]), lot.y(HALL[3]), F(2))
    K.glass_rail(b, t + "_hallrail", XC + 170.0, HALL[1], lot.y(HALL[3]), lot.y(HALL[3]), F(2))
    ye0, ye1 = lot.yy(PV0 + 10.0, 2030.0)
    for x in (XC - 174.0, XC + 174.0):
        K.glass_rail(b, t + "_hallrail", x, x, ye0, ye1, F(3))
    # ---- atrium: scissor escalators from the ground floor to storey 8, glass rails on the long sides
    for n in range(1, 8):
        east = (n % 2 == 1)
        K.escalator(b, t + "_atrium_esc", ATRIUM[0] if east else ATRIUM[1], lot.y(2400.0), F(n),
                    1.0 if east else -1.0, 0.0, ST)
        K.escalator(b, t + "_atrium_esc", ATRIUM[1] if east else ATRIUM[0], lot.y(2600.0), F(n),
                    -1.0 if east else 1.0, 0.0, ST)
    for n in range(2, 9):
        for v in (ATRIUM[2] - 4.0, ATRIUM[3] + 4.0):
            K.glass_rail(b, t + "_atriumrail", ATRIUM[0], ATRIUM[1], lot.y(v), lot.y(v), F(n))
    b.no_collision(t + "_ceiling")


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    K.materials(rebuild=True)
    K.destroy_own(P)
    b = K.Batch(P, PART)
    for lot in K.LOTS:
        build_lot(b, lot, random.Random(4100 + (1 if lot.s > 0 else 2)))
    b.flush()
    K.log(f"twin_a_podium: two podiums, {K.POD_TOP - 1} storeys each, roof deck at z {F(K.POD_TOP):.0f} "
          f"({(F(K.POD_TOP) - Z0) / 100.0:.0f} m); counts {K.COUNT}")


try:
    run()
except Exception:  # noqa: BLE001
    K.log("ERROR\n" + traceback.format_exc())
K.write_log(__file__)
