"""twin_tower: builds one of Ryan's twin towers on its podium (import it, don't run it; twin_a_tower_n.py and
twin_a_tower_s.py call build()).

Ryan (Dec 15, in words): "two tall rectangular towers, one per lot ... black steel frame, dark blue-black glass,
strong vertical mullion grid, recessed balconies on every apartment floor, warm interior light, flat roofs ...
Towers rise 40+ floors (taller than neighbours); the top 2-3 floors are a glassy lit rooftop lounge ... then
apartments, then offices, then rooftop lounges ... no fake facades (real floors behind the glass)."

What build() makes for a lot:
- The shoulder, storeys 15-17: a 76 x 52 m base of apartments on the podium roof; its own roof (the floor of
  storey 18) is the upper amenity deck, with a parapet and glass rail.
- The tower, storeys 18-68, 52 x 36 m, long side to the AXIS boulevard, 258 m to the flat roof (the tallest
  neighbour, towx_A_S1, is 244 m; the supertall stays far above at 600 m):
    storeys 18-40 apartments: glass set back 1.8 m behind glass balustrades, dividing walls, warm lit rooms;
    storeys 41-65 offices: flush dark glass, lit ceilings and walls;
    storeys 66-68 the rooftop lounge: clear glass, every ceiling lit, a glowing line above and below.
  A real slab at every storey, a ring of columns, the lift core with doors at every floor up to the roof, the
  2 m vertical fin grid running the whole height, black spandrels, corner posts, a parapet and glass rail on the
  flat roof (twin_a_rooftops.py furnishes the lounge, the decks and the roof).
- Door openings in the AXIS face for the two skybridges: storey 25 and storey 66 (twin_a_skybridges.py).
"""
import twin_kit as K

F = K.F
XC, ST, SLAB = K.XC, K.ST, K.SLAB
CORE = (XC - 700.0, XC + 700.0, 3300.0, 4500.0)


def _hole(lot, x0, x1, v0, v1):
    y0, y1 = lot.yy(v0, v1)
    return (x0, x1, y0, y1)


def _ring(b, tag, lot, x0, x1, v0, v1, z):
    """Parapet and glass rail round a rectangular roof whose floor top is z."""
    for key, face in K.lot_faces(lot, x0, x1, v0, v1).items():
        a0, a1 = face[3], face[4]
        K.fbox(b, tag + "_parapet", "frame", face, a0, a1, -10.0, 6.0, z - 45.0, z + 40.0)
        K.fbox(b, tag + "_rail", "glass_rail", face, a0, a1, -7.0, -4.0, z + 40.0, z + 140.0)
        K.fbox(b, tag + "_railcap", "steel", face, a0, a1, -9.0, -2.0, z + 140.0, z + 145.0)


def build(b, lot, rng):
    t = lot.name
    core_hole = _hole(lot, CORE[0] + 30.0, CORE[1] - 30.0, CORE[2] + 30.0, CORE[3] - 30.0)

    # ---------------------------------------------------------------- shoulder, storeys 15-17
    sy0, sy1 = lot.yy(K.SV0 + 8.0, K.SV1 - 8.0)
    for n in (16, 17):
        K.rect_minus(b, t + "_slab", "slab", K.SX0 + 8.0, K.SX1 - 8.0, sy0, sy1, F(n) - SLAB, F(n), [core_hole])
    K.rect_minus(b, t + "_shoulderdeck", "pave_pale", K.SX0 + 8.0, K.SX1 - 8.0, sy0, sy1, F(K.SH_TOP) - 40.0,
                 F(K.SH_TOP), [core_hole])
    # (a door opening in the far face at storey 15, out to the podium roof deck: twin_a_rooftops.py frames it)
    sh_open = {"far": [(K.DECK_DOOR_X[0], K.DECK_DOOR_X[1], K.POD_TOP, K.POD_TOP)]}
    for key, face in K.lot_faces(lot, K.SX0, K.SX1, K.SV0, K.SV1).items():
        K.curtain(b, f"{t}_sh_{key}", face, K.POD_TOP, K.SH_TOP - 1, "balcony", rng, openings=sh_open.get(key, ()),
                  lit="apt", p_lit=0.55)
    _ring(b, t + "_shoulder", lot, K.SX0, K.SX1, K.SV0, K.SV1, F(K.SH_TOP))
    for x in (K.SX0, K.SX1):
        for v in (K.SV0, K.SV1):
            y = lot.y(v)
            b.bx(t + "_corner", "frame", x - 20.0, x + 20.0, y - 20.0, y + 20.0, F(K.POD_TOP), F(K.SH_TOP) + 40.0)

    # ---------------------------------------------------------------- tower, storeys 18..TOP
    ty0, ty1 = lot.yy(K.TV0 + 8.0, K.TV1 - 8.0)
    for n in range(K.SH_TOP + 1, K.TOP + 1):
        mk = "floor_dark" if n >= K.LOUNGE0 else "slab"
        K.rect_minus(b, t + "_slab", mk, K.TX0 + 8.0, K.TX1 - 8.0, ty0, ty1, F(n) - SLAB, F(n), [core_hole])
    zr = F(K.TOP + 1)
    K.rect_minus(b, t + "_roof", "pave_pale", K.TX0 + 8.0, K.TX1 - 8.0, ty0, ty1, zr - 45.0, zr, [core_hole])

    faces = K.lot_faces(lot, K.TX0, K.TX1, K.TV0, K.TV1)
    opens = {"axis": [(K.MID_BR_X[0], K.MID_BR_X[1], K.MID_BR_F, K.MID_BR_F),
                      (K.TOP_BR_X[0], K.TOP_BR_X[1], K.TOP_BR_F, K.TOP_BR_F)], "far": [], "E": [], "W": []}
    # doors out to the shoulder's roof deck at storey 18, in the east and west faces
    dy0, dy1 = lot.yy(K.SH_DOOR_V[0], K.SH_DOOR_V[1])
    opens["E"].append((dy0, dy1, K.SH_TOP, K.SH_TOP))
    opens["W"].append((dy0, dy1, K.SH_TOP, K.SH_TOP))
    for key, face in faces.items():
        K.curtain(b, f"{t}_apt_{key}", face, K.SH_TOP, K.OFFICE0 - 1, "balcony", rng, openings=opens[key],
                  lit="apt", p_lit=0.5)
        K.curtain(b, f"{t}_office_{key}", face, K.OFFICE0, K.LOUNGE0 - 1, "flush", rng, lit="office", p_lit=0.7)
        K.curtain(b, f"{t}_lounge_{key}", face, K.LOUNGE0, K.TOP, "flush", rng, openings=opens[key],
                  glass="glass_shop", lit="lounge")
        a0, a1 = face[3], face[4]
        K.fbox(b, t + "_crownline", "glow", face, a0, a1, 5.0, 9.0, F(K.LOUNGE0) - 14.0, F(K.LOUNGE0) - 4.0)
        K.fbox(b, t + "_crownline", "glow", face, a0, a1, 6.0, 10.0, zr + 28.0, zr + 38.0)
    _ring(b, t + "_top", lot, K.TX0, K.TX1, K.TV0, K.TV1, zr)
    for x in (K.TX0, K.TX1):
        for v in (K.TV0, K.TV1):
            y = lot.y(v)
            b.bx(t + "_corner", "frame", x - 20.0, x + 20.0, y - 20.0, y + 20.0, F(K.SH_TOP), zr + 40.0)

    # columns: a ring 2.6 m inside the faces, from the podium roof to the tower roof
    xs = [K.TX0 + 260.0 + i * (K.TX1 - K.TX0 - 520.0) / 6.0 for i in range(7)]
    vs = [K.TV0 + 260.0 + j * (K.TV1 - K.TV0 - 520.0) / 4.0 for j in range(5)]
    for i, x in enumerate(xs):
        for j, v in enumerate(vs):
            if 0 < i < 6 and 0 < j < 4:
                continue
            if i == 3 and j == 0:
                continue          # the skybridges' doorways (storeys 25 and 66) are on this axis: keep them clear
            b.uv(t + "_column", "frame_matte", lot, x - 25.0, x + 25.0, v - 25.0, v + 25.0, F(K.POD_TOP), zr - 45.0)

    # lift core: from the podium roof to an overrun above the tower roof; doors at every floor and on the roof
    z0, z1 = F(K.POD_TOP) - 40.0, zr + 330.0
    b.uv(t + "_core", "core", lot, CORE[0], CORE[1], CORE[2], CORE[2] + 30.0, z0, z1)
    b.uv(t + "_core", "core", lot, CORE[0], CORE[1], CORE[3] - 30.0, CORE[3], z0, z1)
    b.uv(t + "_core", "core", lot, CORE[0], CORE[0] + 30.0, CORE[2] + 30.0, CORE[3] - 30.0, z0, z1)
    b.uv(t + "_core", "core", lot, CORE[1] - 30.0, CORE[1], CORE[2] + 30.0, CORE[3] - 30.0, z0, z1)
    b.uv(t + "_corecap", "frame", lot, CORE[0] - 20.0, CORE[1] + 20.0, CORE[2] - 20.0, CORE[3] + 20.0, z1, z1 + 25.0)
    b.uv(t + "_crownline", "glow", lot, CORE[0] - 22.0, CORE[1] + 22.0, CORE[2] - 23.0, CORE[2] - 20.0, z1 + 4.0, z1 + 16.0)
    for n in range(K.POD_TOP, K.TOP + 2):
        for dx in (-450.0, -150.0, 150.0, 450.0):
            b.uv(t + "_liftdoor", "steel", lot, XC + dx - 55.0, XC + dx + 55.0, CORE[2] - 4.0, CORE[2],
                 F(n) + 1.0, F(n) + 221.0)
            b.uv(t + "_liftlamp", "glow_white", lot, XC + dx - 30.0, XC + dx + 30.0, CORE[2] - 3.0, CORE[2],
                 F(n) + 232.0, F(n) + 238.0)
        if n <= K.TOP:
            zc = F(n + 1) - SLAB
            b.uv(t + "_lobbylight", "ceil", lot, XC - 520.0, XC + 520.0, CORE[2] - 190.0, CORE[2] - 160.0, zc - 5.0, zc - 1.0)
    b.no_collision(t + "_lobbylight")
    K.log(f"tower {t}: storeys {K.SH_TOP}-{K.TOP} on a {K.SH_TOP - K.POD_TOP}-storey shoulder; flat roof at z "
          f"{zr:.0f} ({(zr - K.Z0) / 100.0:.0f} m above the street)")
