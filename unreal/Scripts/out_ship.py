"""out_ship (swarm job 11): the cargo ship in the bay becomes a real-looking container ship.

Ryan (Dec 9): "there's still a lot of work to be done ... details are good in some places and absolute dog shit in
other places. All you gotta do is look around."  SWARM.md job 11: the cargo ship is boxes; the bridge is a plain white
box. Replace it with a shaped hull (raked bow, flared bow, rounded stern, dark hull with a red boot-top at the
waterline), a stacked accommodation block with window bands, bridge wings and a funnel, deck cranes, and container
stacks with varied colours and ribbed sides.

Run in the live editor (no save step here: whoever reviews the result saves it):
    py "Scripts/out_ship.py"
Safe to re-run: destroys every shipx_* actor first, then rebuilds.
Old bay_ship_* actors are only read for position and heading on a first run and are never destroyed.
Nothing else is touched. On a re-run those are already gone: the pose is then read
from shipx_hull. Writes out_ship.txt next to this file (what was removed, what was made, any error).

What it builds (label prefix shipx_, folder Bay/ShipDetail, assets in /Game/Bay/ShipDetail):
- shipx_hull: ONE generated mesh, skinned from 8 cross-section levels. Raked bow (stem leans forward ~12 m from the
  waterline to the deck), flare that grows toward the bow, sheer that lifts the bow deck 3 m, a flat transom with
  rounded corners and a counter stern. Slots: antifouling (dark oxide), boot-top (red band from 1.5 m under the water
  to 3 m above it), topsides (dark navy), deck (weathered green-grey).
- shipx_house: ONE generated mesh: six stacked decks, the deck edges as dark ledges, window bands (dark glass panes
  with mullion gaps, a few cm proud of the wall), a wheelhouse with continuous front glazing and bridge wings, an
  oval funnel (red, white band, black top), lifeboats, radar mast.
- shipx_cont_*: containers, one ISM actor per colour. One generated container mesh (12.2 m, corrugated long sides),
  13 bays x 15 rows on hatch covers, up to 6 tiers, 30 cm gaps between bays, 20 cm between rows, some bays split into
  two 20 ft boxes, a few stacks missing.
- shipx_hatch, shipx_rail_post, shipx_rail, shipx_crane_*, shipx_bollard, shipx_mast: instanced parts (railings round
  the whole deck edge, four deck cranes, bollards, a foremast).

Placement (fix round 1). The old ship sat at (60000, 42000), under the level's landscape hills. The script now line-traces
the landscape over a grid (1000 cm) inside water A and B, drops cells that are above z -3770, outside the water, near the
piers / docks, the moored boats or the far-shore slabs, then searches candidate centres and headings for the biggest ship
(full 327 m, else a scaled-down coastal feeder, down to about 118 m) whose hull footprint plus 20 m clearance lies on
open water, preferring spots in view from the office (floor 10, looking out +x/+y; eye point in OFFICE). The chosen
spot, size and the trace figures are logged.

Round 2: scale capped at 0.75 (245 m); 60 m of open water wanted each side and 80 m clear of every tower (bay_b<n>_*),
pier and dock footprint. The hull mesh also carries plate seams, frame lines, rust and runoff streaks, hawse pipes with
anchors, draft marks and the invented name "AURELIA STAR" on both bows and the transom; shipx_foam is a waterline foam
strip, stern turbulence and a small bow wave (a masked foam material, so it draws like an opaque one).

Round 4 (photoreal pass, Dec 13): keeps the Round 1-3 placement and every piece where it is (no moves).
Real-ship upgrades only: lit accommodation glass (warm emissive), navigation lights (masthead, side, stern)
and warm deck-flood strips as emissive meshes (no light actors), shaped lifeboats with canopies instead of
plain boxes, double-bitt mooring bollards with cap plates, hatch covers in weathered grey-green steel
(the old hatch brown is gone), and container colours with no browns (brown / rust / cream boxes replaced by
slate, silver and charcoal). Old bay_ship_* actors are read for pose but never destroyed (additions-only pass:
only shipx_* is destroyed, at the start).

Frame. The ship is built in its own frame: lx forward (bow at +lx), ly left, z up from the water surface (z -3750). The
meshes sit at the ship centre. The heading is chosen by the placement search (broadside to the office where the water allows).

Units are cm, z is up. Water surface z -3750.
"""
import math
import os
import random
import re
import traceback

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
CUBE, CYL = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder"
PREFIX = "shipx"
FOLDER = "Bay/ShipDetail"
GAME = "/Game/Bay"
ASSETS = GAME + "/ShipDetail"
WZ = -3750.0
DEFAULT_POSE = (60000.0, 42000.0, 28.0)      # centre x, y, yaw of the old ship (used only if nothing can be read)
S = 1.0                      # ship scale: 1.0 = 327 m; smaller for a coastal feeder (set by the placement)
OFFICE = (0.0, 0.0, -400.0)          # eye point in the office (level coordinates)

LOG = []


def log(msg):
    LOG.append(str(msg))
    print("[shipx] " + str(msg))


# ------------------------------------------------------------------ hull definition (ship frame)
B = 2200.0                   # half beam at the deck amidships (44 m beam)
ZD = 1800.0                  # deck height above the water (18 m)
SHEER = 320.0                # bow deck lift
SHEER_FROM = 0.86
# (z above water, width factor, bow flare, sheer share, stern x, bow x)
LV = [
    (-1100.0, 0.42, 0.00, 0.00, -13300.0, 13200.0),
    (-700.0, 0.70, 0.00, 0.00, -14300.0, 14300.0),
    (-300.0, 0.88, 0.00, 0.00, -15200.0, 15250.0),
    (-150.0, 0.925, 0.01, 0.00, -15400.0, 15450.0),     # bottom of the boot-top band
    (300.0, 0.965, 0.03, 0.00, -15650.0, 15800.0),      # top of the boot-top band
    (900.0, 0.985, 0.06, 0.45, -15850.0, 16150.0),
    (1400.0, 0.995, 0.09, 0.80, -15950.0, 16400.0),
    (ZD, 1.0, 0.12, 1.00, -16000.0, 16700.0),           # deck edge
]
STRIP_SLOT = ["antifoul", "antifoul", "antifoul", "boot", "topside", "topside", "topside"]
TOP = len(LV) - 1
TS = ([0.0, 0.02, 0.045, 0.075, 0.105, 0.14] + [0.14 + 0.52 * k / 13.0 for k in range(1, 14)]
      + [0.66 + 0.34 * math.sin(math.pi / 2 * k / 16.0) for k in range(1, 17)])
TS[-1] = 1.0


def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def shape(t):
    """0..1 width along the hull: flat transom at 58% beam with a rounded corner, parallel body, pointed bow."""
    if t < 0.14:
        return 0.58 + 0.42 * math.sin(math.pi / 2 * t / 0.14)
    if t <= 0.66:
        return 1.0
    u = (t - 0.66) / 0.34
    return max(0.0, 1.0 - u ** 2.4) ** 0.6


def lev_x(j, t):
    return LV[j][4] + t * (LV[j][5] - LV[j][4])


def lev_w(j, t, inset=0.0):
    w = B * LV[j][1] * shape(t) * (1.0 + LV[j][2] * sstep(0.55, 1.0, t))
    return max(0.0, w - inset) if w > 0.0 else 0.0


def lev_z(j, t):
    return LV[j][0] + LV[j][3] * SHEER * sstep(SHEER_FROM, 1.0, t) ** 1.6


def deck_t(lx):
    return max(0.0, min(1.0, (lx - LV[TOP][4]) / (LV[TOP][5] - LV[TOP][4])))


def deck_half(lx, inset=0.0):
    return lev_w(TOP, deck_t(lx), inset)


def deck_z(lx):
    return lev_z(TOP, deck_t(lx))


# ------------------------------------------------------------------ mesh building
class Geo:
    """Triangles for build_mesh, by material slot (insertion order = slot order). A triangle (a, b, c) faces the way
    (b - a) x (c - a) points."""

    def __init__(self):
        self.v, self.uv, self.g = [], [], {}

    def add(self, p, uv=(0.0, 0.0)):
        self.v.append((float(p[0]), float(p[1]), float(p[2])))
        self.uv.append(uv)
        return len(self.v) - 1

    def tris(self, slot, lst):
        self.g.setdefault(slot, []).extend(lst)

    def quad(self, slot, a, b, c, d):
        i = [self.add(p, uv) for p, uv in zip((a, b, c, d), ((0, 0), (1, 0), (1, 1), (0, 1)))]
        self.tris(slot, [(i[0], i[1], i[2]), (i[0], i[2], i[3])])

    def box(self, slot, x0, x1, y0, y1, z0, z1):
        p = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            self.quad(slot, *(p[q] for q in f))

    def face(self, slot, side, fixed, u0, u1, z0, z1):
        """A vertical quad facing outward. side f (+x), b (-x), s (starboard, -y), p (port, +y). fixed is the x or y of
        the face, u0..u1 runs along y for f/b and along x for s/p."""
        if side == "f":
            q = ((fixed, u0, z0), (fixed, u1, z0), (fixed, u1, z1), (fixed, u0, z1))
        elif side == "b":
            q = ((fixed, u1, z0), (fixed, u0, z0), (fixed, u0, z1), (fixed, u1, z1))
        elif side == "s":
            q = ((u0, fixed, z0), (u1, fixed, z0), (u1, fixed, z1), (u0, fixed, z1))
        else:
            q = ((u1, fixed, z0), (u0, fixed, z0), (u0, fixed, z1), (u1, fixed, z1))
        self.quad(slot, *q)


def build_mesh(name, geo, flip):
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError("could not create " + path)
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(geo.v))
    d.reserve_new_vertex_instances(len(geo.v))
    d.reserve_new_triangles(sum(len(t) for t in geo.g.values()))
    vi = []
    for (x, y, z), (u, v) in zip(geo.v, geo.uv):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
        vi.append(ins)
    for slot, tris in geo.g.items():
        pg = d.create_polygon_group()
        d.set_polygon_group_material_slot_name(pg, slot)
        for a, b, c in tris:
            d.create_triangle(pg, [vi[a], vi[c], vi[b]] if flip else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    # one material slot per section/group (stand-in material: the components carry the real ones as
    # overrides). Without slots Map Check warns 'More overridden materials' on every actor using the mesh.
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def facing(mesh, section, top_only):
    """(sign of the triangle winding seen from above, mean normal z) of one section of a built mesh."""
    res = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(mesh, 0, section)
    v, t, n = res[0], res[1], res[2]
    zmax = max(p.z for p in v)
    s = 0.0
    for i in range(0, len(t), 3):
        p, q, r = v[t[i]], v[t[i + 1]], v[t[i + 2]]
        if top_only and min(p.z, q.z, r.z) < zmax - 0.01:
            continue
        s += (q.x - p.x) * (r.y - p.y) - (q.y - p.y) * (r.x - p.x)
    nz = sum(p.z for p in n) / max(1, len(n))
    return (1 if s > 0 else -1), nz


# ------------------------------------------------------------------ hull geometry
def hull_geo():
    g = Geo()
    M = len(TS)
    rings = []
    PL = []
    for j in range(len(LV)):
        pts = []
        for t in TS:
            pts.append((lev_x(j, t), -lev_w(j, t), lev_z(j, t), t))
        for t in reversed(TS[:-1]):
            pts.append((lev_x(j, t), lev_w(j, t), lev_z(j, t), t))
        PL.append(pts)
        rings.append([g.add(p[:3], (p[3], p[2] / 2000.0)) for p in pts])
    n = len(rings[0])
    for i in range(len(LV) - 1):
        out = []
        for j in range(n):
            a, b, c, d = rings[i][j], rings[i][(j + 1) % n], rings[i + 1][(j + 1) % n], rings[i + 1][j]
            out.extend([(a, b, c), (a, c, d)])
        g.tris(STRIP_SLOT[i], out)
    # flat bottom (faces down)
    r0 = rings[0]
    cx = sum(g.v[i][0] for i in r0) / n
    cz = g.v[r0[0]][2]
    ci = g.add((cx, 0.0, cz))
    g.tris("antifoul", [(ci, r0[(j + 1) % n], r0[j]) for j in range(n)])
    # deck (faces up), strips from the transom to the bow tip
    top_s = [g.add((lev_x(TOP, t), -lev_w(TOP, t), lev_z(TOP, t)), (t, 0.0)) for t in TS]
    top_p = [g.add((lev_x(TOP, t), lev_w(TOP, t), lev_z(TOP, t)), (t, 1.0)) for t in TS]
    dk = []
    for k in range(M - 2):
        dk.extend([(top_s[k], top_s[k + 1], top_p[k + 1]), (top_s[k], top_p[k + 1], top_p[k])])
    dk.append((top_s[M - 2], top_s[M - 1], top_p[M - 2]))
    g.tris("deck", dk)
    hull_details(g, PL)
    return g


# ------------------------------------------------------------------ hull surface detail (seams, rust, hawse pipes, marks, names)
FONT = {
    "A": [" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "U": ["#   #"] * 6 + [" ### "],
    "R": ["#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"],
    "E": ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"],
    "L": ["#    "] * 6 + ["#####"],
    "I": ["#####"] + ["  #  "] * 5 + ["#####"],
    "S": [" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "],
    "T": ["#####"] + ["  #  "] * 6,
    "0": [" ### ", "#   #", "#  ##", "# # #", "##  #", "#   #", " ### "],
    "1": ["  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "],
    "2": [" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"],
    "3": ["#### ", "    #", "    #", " ### ", "    #", "    #", "#### "],
    "4": ["   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "],
    " ": ["     "] * 7,
}
SHIP_NAME = "AURELIA STAR"          # invented name


def hull_y(x, z):
    """Half width of the hull surface at ship-frame x and height z (no sheer; fine for z below ~1800 aft of the bow rise)."""
    z = max(LV[0][0], min(LV[TOP][0], z))
    i = 0
    while i < TOP - 1 and z > LV[i + 1][0]:
        i += 1
    f = (z - LV[i][0]) / (LV[i + 1][0] - LV[i][0])
    w = []
    for lvl in (i, i + 1):
        t = max(0.0, min(1.0, (x - LV[lvl][4]) / (LV[lvl][5] - LV[lvl][4])))
        w.append(lev_w(lvl, t))
    return (1.0 - f) * w[0] + f * w[1]


def stern_x(z):
    z = max(LV[0][0], min(LV[TOP][0], z))
    i = 0
    while i < TOP - 1 and z > LV[i + 1][0]:
        i += 1
    f = (z - LV[i][0]) / (LV[i + 1][0] - LV[i][0])
    return (1.0 - f) * LV[i][4] + f * LV[i + 1][4]


def side_y(x, z, off):
    """Half width just outside the hull side at (x, z). The offset is measured along the plan normal, so it stays off the
    surface where the side turns toward the bow or the stern corner (a y-only offset sinks in there)."""
    sl = (hull_y(x + 20.0, z) - hull_y(x - 20.0, z)) / 40.0
    return hull_y(x, z) + off * math.sqrt(1.0 + sl * sl)


def plan_normal(a, b):
    """Outward plan normal of a ring segment a -> b (rings run starboard stern-to-bow, then port bow-to-stern)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy) or 1.0
    return dy / ln, -dx / ln


def side_text(g, slot, text, side, x0, z0, px, py, off=4.0):
    """Block letters on the hull side, readable from outside: starboard reads toward the bow, port toward the stern."""
    sg = -1.0 if side == "s" else 1.0
    dirx = 1.0 if side == "s" else -1.0
    cx = x0
    for ch in text:
        rows = FONT[ch]
        for r, row in enumerate(rows):
            zt = z0 + (6 - r) * py
            for c, v in enumerate(row):
                if v != "#":
                    continue
                xa, xb = cx + dirx * c * px, cx + dirx * (c + 1) * px
                pts = []
                for (xx, zz) in ((xa, zt), (xb, zt), (xb, zt + py), (xa, zt + py)):
                    pts.append((xx, sg * side_y(xx, zz, off), zz))
                g.quad(slot, *pts)
        cx += dirx * 6 * px


def stern_text(g, slot, text, z0, px, py, off=3.0):
    """Block letters on the transom, readable from astern (reading toward -y)."""
    total = len(text) * 6 * px - px
    y = total / 2.0
    for ch in text:
        for r, row in enumerate(FONT[ch]):
            zt = z0 + (6 - r) * py
            for c, v in enumerate(row):
                if v != "#":
                    continue
                ya, yb = y - c * px, y - (c + 1) * px
                pts = [(stern_x(zz) - off, yy, zz) for (yy, zz) in ((ya, zt), (yb, zt), (yb, zt + py), (ya, zt + py))]
                g.quad(slot, *pts)
        y -= 6 * px


def surf_strip(g, slot, side, xa, xb, za, zb, wa, wb, off=2.5):
    """A thin quad on the hull side from (x +- wa at za, the lower edge) to (x +- wb at zb), outward-facing."""
    sg = -1.0 if side == "s" else 1.0
    nseg = max(1, int(math.ceil(abs(zb - za) / 120.0)))       # short pieces: a straight chord would cut into the hull
    for k in range(nseg):
        f0, f1 = k / nseg, (k + 1) / nseg
        x0, x1 = xa + (xb - xa) * f0, xa + (xb - xa) * f1
        w0, w1 = wa + (wb - wa) * f0, wa + (wb - wa) * f1
        z0, z1 = za + (zb - za) * f0, za + (zb - za) * f1
        lo = [(x0 - w0, z0), (x0 + w0, z0)]
        hi = [(x1 + w1, z1), (x1 - w1, z1)]
        pts = [(x, sg * side_y(x, z, off), z) for (x, z) in lo + hi]
        if side == "p":
            pts = [pts[1], pts[0], pts[3], pts[2]]
        g.quad(slot, *pts)


def hull_details(g, PL):
    rng = random.Random(23)
    M = len(TS)
    n = len(PL[0])
    # horizontal plate seams: thin lighter lines following every ring, at 3 heights
    for zt in (600.0, 1100.0, 1650.0):
        i = 3
        while i < TOP - 1 and zt > LV[i + 1][0]:
            i += 1
        f = (zt - LV[i][0]) / (LV[i + 1][0] - LV[i][0])
        f0, f1 = f - 0.012, f + 0.012

        def pt(j, ff, nrm):
            a, b = PL[i][j], PL[i + 1][j]
            return (a[0] + (b[0] - a[0]) * ff + nrm[0] * 3.0, a[1] + (b[1] - a[1]) * ff + nrm[1] * 3.0, a[2] + (b[2] - a[2]) * ff)
        for j in range(n - 1):
            if j == M - 1:
                continue                                   # the bow tip joins both sides
            nrm = plan_normal(PL[i][j], PL[i][j + 1])
            ia = [g.add(pt(j, f0, nrm)), g.add(pt(j + 1, f0, nrm)), g.add(pt(j + 1, f1, nrm)), g.add(pt(j, f1, nrm))]
            g.tris("seam", [(ia[0], ia[1], ia[2]), (ia[0], ia[2], ia[3])])
    # vertical frame lines every ring station of the parallel body, then every other one round the bow
    cols = list(range(5, 20)) + [21, 23, 25, 27]
    def frame_pt(i, j, along):
        a, b, p = PL[i][j - 1], PL[i][j + 1], PL[i][j]
        nx, ny = plan_normal(a, b)
        tx, ty = -ny, nx                                   # ring direction
        return (p[0] + tx * along + nx * 3.0, p[1] + ty * along + ny * 3.0, p[2])
    for k in cols:
        for j in (k, n - 1 - k):
            for i in range(4, TOP):
                g.quad("seam", frame_pt(i, j, -6.0), frame_pt(i, j, 6.0), frame_pt(i + 1, j, 6.0), frame_pt(i + 1, j, -6.0))
    # rust and runoff streaks under scuppers (random along the side) and under the hawse pipes
    top = ZD - 80.0
    for side in ("s", "p"):
        for _ in range(16):
            x = rng.uniform(-12500.0, 11500.0)
            ln = rng.uniform(250.0, 850.0)
            surf_strip(g, "rust", side, x, x + rng.uniform(-8.0, 8.0), top - ln, top, rng.uniform(14.0, 26.0), rng.uniform(5.0, 9.0))
        for x in (12950.0, 13060.0):
            surf_strip(g, "rust", side, x, x, 380.0, 1060.0, 55.0, 24.0, 2.8)
    # hawse pipes with anchors at the bow
    for side in ("s", "p"):
        sg = -1.0 if side == "s" else 1.0
        hx, hz = 13000.0, 1060.0
        yin = hull_y(hx + 90.0, hz) - 12.0
        yout = hull_y(hx - 90.0, hz) + 55.0
        a, b = sorted((sg * yin, sg * yout))
        g.box("steel", hx - 90.0, hx + 90.0, a, b, hz - 90.0, hz + 90.0)
        fixed = sg * (yout + 1.0)
        g.face("dark", side, fixed, hx - 55.0, hx + 55.0, hz - 55.0, hz + 55.0)
        ys = hull_y(hx - 160.0, hz - 150.0) + 22.0
        a2, b2 = sorted((sg * (ys - 14.0), sg * (ys + 30.0)))
        g.box("steel", hx - 18.0, hx + 18.0, a2, b2, hz - 340.0, hz - 90.0)               # shank
        g.box("steel", hx - 130.0, hx + 130.0, a2, b2, hz - 400.0, hz - 335.0)            # flukes
        g.box("steel", hx - 70.0, hx + 70.0, a2, b2, hz - 120.0, hz - 90.0)               # stock
    # draft marks at the bow and stern: the number is the draft in metres (keel -11 m), digits 56 cm tall
    for side in ("s", "p"):
        for x0 in (-13500.0, 12150.0):
            for m in range(10, 15):
                z0 = m * 100.0 - 1100.0 - 28.0
                side_text(g, "paint", str(m), side, x0, z0, 8.0, 8.0, 3.5)
    # the name, white, on both bows and across the stern
    side_text(g, "paint", SHIP_NAME, "s", 1500.0, 1150.0, 36.0, 36.0)
    side_text(g, "paint", SHIP_NAME, "p", 4600.0, 1150.0, 36.0, 36.0)
    stern_text(g, "paint", SHIP_NAME, 1100.0, 20.0, 20.0)


# ------------------------------------------------------------------ foam: waterline strip, stern turbulence, bow wave
def wl_pt(t):
    """Waterline (z 0) point at station t: (x, half width)."""
    f = (0.0 - LV[3][0]) / (LV[4][0] - LV[3][0])
    return ((1 - f) * lev_x(3, t) + f * lev_x(4, t), (1 - f) * lev_w(3, t) + f * lev_w(4, t))


def foam_geo():
    """One thin mesh just over the water (z +6..+10 cm). u runs along the strip, v is 0 at the hull and 1 at the outer
    edge: the foam material fades out with v and breaks up with noise."""
    g = Geo()
    ZF = 6.0
    wl = [wl_pt(t) for t in TS]
    for sg in (-1.0, 1.0):
        ins, outs = [], []
        for k, (x, w) in enumerate(wl):
            wid = 90.0 + 90.0 * min(1.0, w / 600.0) + 25.0 * sstep(0.7, 1.0, TS[k])
            ins.append(g.add((x, sg * max(0.0, w - 8.0), ZF), (k, 0.0)))
            outs.append(g.add((x, sg * (w + wid), ZF), (k, 1.0)))
        out = []
        for k in range(len(TS) - 1):
            if sg < 0:
                out.extend([(ins[k], outs[k], outs[k + 1]), (ins[k], outs[k + 1], ins[k + 1])])
            else:
                out.extend([(ins[k], ins[k + 1], outs[k + 1]), (ins[k], outs[k + 1], outs[k])])
        g.tris("foam", out)
    # stern turbulence: a trapezoid behind the transom, 14 m long
    x0, w0 = wl[0]
    zt = ZF + 1.5                                          # not coplanar with the waterline strip
    quad = [(x0 + 5.0, -w0, zt), (x0 + 5.0, w0, zt), (x0 - 1400.0, w0 * 1.5, zt), (x0 - 1400.0, -w0 * 1.5, zt)]
    i = [g.add(p, uv) for p, uv in zip(quad, ((0, 0), (0, 0), (0, 1), (0, 1)))]
    g.tris("foam", [(i[0], i[2], i[3]), (i[0], i[1], i[2])])
    # bow wave: a foam sheet curling up the stem and falling away to the sides over 18 m
    xs = wl[-1][0]
    for sg in (-1.0, 1.0):
        rows = []
        for k in range(11):
            x = xs - 180.0 * k
            hw = wl_pt(max(0.0, min(1.0, (x - wl[0][0]) / (wl[-1][0] - wl[0][0]))))[1]
            h = 150.0 * math.exp(-k / 3.2)
            ins = g.add((x, sg * side_y(x, 10.0 + h, 6.0), 10.0 + h), (k, 0.0))    # on the raked, flared stem at that height
            outs = g.add((x, sg * (hw + 140.0 + 60.0 * k), 10.0), (k, 1.0))
            rows.append((ins, outs))
        out = []
        for k in range(10):
            a, b = rows[k], rows[k + 1]
            if sg > 0:
                out.extend([(a[0], a[1], b[1]), (a[0], b[1], b[0])])
            else:
                out.extend([(a[0], b[0], b[1]), (a[0], b[1], a[1])])
        g.tris("foam", out)
    return g


# ------------------------------------------------------------------ container mesh
CL, CW, CH = 1220.0, 244.0, 260.0


def container_geo():
    g = Geo()
    n = 48
    rib = 5.0
    hx, hy, hz = CL / 2, CW / 2, CH / 2
    pts = []
    for i in range(2 * n + 1):
        pts.append((-hx + i * CL / (2 * n), hy - (rib if i % 2 else 0.0)))
    for i in range(2 * n):
        (xa, ya), (xb, yb) = pts[i], pts[i + 1]
        g.quad("body", (xa, -ya, -hz), (xb, -yb, -hz), (xb, -yb, hz), (xa, -ya, hz))    # starboard (-y)
        g.quad("body", (xb, yb, -hz), (xa, ya, -hz), (xa, ya, hz), (xb, yb, hz))        # port (+y)
    g.quad("body", (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz))          # roof
    g.quad("body", (hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz), (hx, -hy, hz))          # front end
    g.quad("body", (-hx, hy, -hz), (-hx, -hy, -hz), (-hx, -hy, hz), (-hx, hy, hz))      # back end
    return g


# ------------------------------------------------------------------ house, funnel, lifeboats
DECKS = [  # z0, z1, x0, x1, half width
    (0.0, 320.0, -10500.0, -7200.0, 1750.0),
    (320.0, 620.0, -10500.0, -7200.0, 1750.0),
    (620.0, 920.0, -10500.0, -7200.0, 1750.0),
    (920.0, 1220.0, -10300.0, -7300.0, 1650.0),
    (1220.0, 1520.0, -10300.0, -7300.0, 1650.0),
    (1520.0, 1820.0, -10300.0, -7300.0, 1650.0),
]
WH = (1820.0, 2120.0, -9300.0, -7150.0, 1500.0)      # wheelhouse


def windows(g, x0, x1, hy, z0, z1, pane, pitch, sides="fbsp", z_in=(90.0, 70.0), margin=150.0, off=5.0, slot="glass"):
    zz0, zz1 = ZD + z0 + z_in[0], ZD + z1 - z_in[1]
    for side in sides:
        if side in "fb":
            lo, hi = -(hy - margin), hy - margin
            fixed = x1 + off if side == "f" else x0 - off
        else:
            lo, hi = x0 + margin, x1 - margin
            fixed = -(hy + off) if side == "s" else hy + off
        n = max(1, int((hi - lo + (pitch - pane)) // pitch))
        used = n * pitch - (pitch - pane)
        start = lo + (hi - lo - used) / 2.0
        for k in range(n):
            a = start + k * pitch
            g.face(slot, side, fixed, a, a + pane, zz0, zz1)


def house_geo():
    g = Geo()
    for (z0, z1, x0, x1, hy) in DECKS:
        g.box("white", x0, x1, -hy, hy, ZD + z0, ZD + z1 - 25.0)
        g.box("dark", x0 - 15.0, x1 + 15.0, -hy - 15.0, hy + 15.0, ZD + z1 - 25.0, ZD + z1)
        windows(g, x0, x1, hy, z0, z1, 230.0, 280.0)
    z0, z1, x0, x1, hy = WH
    g.box("white", x0, x1, -hy, hy, ZD + z0, ZD + z1)
    windows(g, x0, x1, hy, z0, z1, 330.0, 360.0, sides="f", z_in=(30.0, 30.0), margin=60.0)
    windows(g, x0, x1, hy, z0, z1, 200.0, 250.0, sides="sp", z_in=(30.0, 30.0), margin=200.0)
    windows(g, x0, x1, hy, z0, z1, 250.0, 300.0, sides="b", z_in=(30.0, 30.0), margin=300.0)
    # bridge wings
    for sgn in (-1.0, 1.0):
        ya, yb = (hy, 2150.0) if sgn > 0 else (-2150.0, -hy)
        g.box("white", -8900.0, -7850.0, ya, yb, ZD + 1860.0, ZD + 2090.0)
        g.box("dark", -8920.0, -7830.0, ya, yb, ZD + 1840.0, ZD + 1860.0)
        g.face("glass", "f", -7850.0 + 5.0, ya + 30.0, yb - 30.0, ZD + 1900.0, ZD + 2050.0)
        g.face("glass", "s" if sgn < 0 else "p", sgn * 2150.0 + sgn * 5.0, -8800.0, -7950.0, ZD + 1900.0, ZD + 2050.0)
    g.box("dark", -9400.0, -7050.0, -1600.0, 1600.0, ZD + 2120.0, ZD + 2160.0)          # roof
    g.box("white", -8540.0, -8460.0, -40.0, 40.0, ZD + 2160.0, ZD + 2800.0)              # radar mast
    g.box("dark", -8620.0, -8380.0, -170.0, 170.0, ZD + 2800.0, ZD + 2850.0)             # radar bar
    g.box("white", -9000.0, -8960.0, -20.0, 20.0, ZD + 2160.0, ZD + 2600.0)
    g.box("dark", -9150.0, -8850.0, -60.0, 60.0, ZD + 2600.0, ZD + 2630.0)
    # lifeboats on the third deck, one a side: a shaped boat (orange hull, white canopy) in its cradle
    for sgn in (-1.0, 1.0):
        ya, yb = (1760.0, 1990.0) if sgn > 0 else (-1990.0, -1760.0)
        yc = (ya + yb) / 2.0
        g.box("dark", -9520.0, -8480.0, ya - 10.0, yb + 10.0, ZD + 640.0, ZD + 680.0)          # cradle bed
        g.box("orange", -9480.0, -8520.0, yc - 95.0, yc + 95.0, ZD + 680.0, ZD + 830.0)        # hull
        g.box("orange", -9360.0, -8640.0, yc - 70.0, yc + 70.0, ZD + 830.0, ZD + 880.0)        # tapered top strake
        g.box("white", -9400.0, -8600.0, yc - 78.0, yc + 78.0, ZD + 880.0, ZD + 940.0)         # canopy
        for lx in (-9450.0, -8550.0):
            g.box("dark", lx - 20.0, lx + 20.0, (1750.0 if sgn > 0 else -1760.0), (1760.0 if sgn > 0 else -1750.0) + 0.0,
                  ZD + 620.0, ZD + 680.0)
    # funnel: oval, tilted back at the top; red, white band, black top
    fx, rx, ry = -9750.0, 480.0, 680.0
    lv = [(1220.0, 1.0, 0.0, "red"), (2050.0, 0.97, -40.0, "red"), (2060.0, 0.97, -40.0, "white"), (2350.0, 0.95, -100.0, "white"),
          (2360.0, 0.95, -100.0, "black"), (2900.0, 0.92, -190.0, "black")]
    nn = 28
    rr = []
    for (z, s, dx, slot) in lv:
        rr.append([g.add((fx + dx + rx * s * math.cos(2 * math.pi * k / nn), ry * s * math.sin(2 * math.pi * k / nn), ZD + z),
                         (k / nn, z / 3000.0)) for k in range(nn)])
    for i in range(len(lv) - 1):
        out = []
        for k in range(nn):
            a, b, c, d = rr[i][k], rr[i][(k + 1) % nn], rr[i + 1][(k + 1) % nn], rr[i + 1][k]
            out.extend([(a, b, c), (a, c, d)])
        g.tris(lv[i + 1][3], out)
    top = rr[-1]
    ci = g.add((fx - 190.0, 0.0, ZD + 2900.0))
    g.tris("dark", [(ci, top[k], top[(k + 1) % nn]) for k in range(nn)])
    return g


# ------------------------------------------------------------------ materials
MAT_SPECS = {   # key: (asset name, base colour, roughness, metallic)
    "antifoul": ("M_ShipX_Antifoul", (0.09, 0.012, 0.010), 0.75, 0.0),
    "boot": ("M_ShipX_BootTop", (0.34, 0.025, 0.018), 0.45, 0.0),
    "topside": ("M_ShipX_Topsides", (0.014, 0.020, 0.034), 0.32, 0.0),
    "deck": ("M_ShipX_Deck", (0.11, 0.14, 0.115), 0.85, 0.0),
    "white": ("M_ShipX_HouseWhite", (0.74, 0.76, 0.77), 0.5, 0.0),
    "glass": ("M_ShipX_Glass", (0.008, 0.018, 0.03), 0.04, 0.4),
    "dark": ("M_ShipX_DarkTrim", (0.03, 0.03, 0.035), 0.6, 0.0),
    "orange": ("M_ShipX_Orange", (0.65, 0.17, 0.02), 0.4, 0.0),
    "red": ("M_ShipX_FunnelRed", (0.30, 0.025, 0.02), 0.45, 0.0),
    "black": ("M_ShipX_FunnelBlack", (0.012, 0.012, 0.014), 0.5, 0.0),
    "hatch": ("M_ShipX_Hatch", (0.16, 0.18, 0.17), 0.7, 0.0),
    "crane": ("M_ShipX_Crane", (0.55, 0.57, 0.58), 0.5, 0.1),
    "rail": ("M_ShipX_Rail", (0.60, 0.61, 0.63), 0.35, 0.8),
    "steel": ("M_ShipX_Steel", (0.20, 0.21, 0.22), 0.5, 0.6),
    "seam": ("M_ShipX_PlateSeam", (0.040, 0.050, 0.068), 0.45, 0.0),
    "rust": ("M_ShipX_Rust", (0.075, 0.036, 0.020), 0.85, 0.0),
    "paint": ("M_ShipX_HullWhite", (0.80, 0.81, 0.80), 0.5, 0.0),
    "white2": ("M_ShipX_MastWhite", (0.78, 0.79, 0.80), 0.5, 0.0),
}
# Emissive terms (warm lit glass, navigation and deck lights). No browns anywhere on the ship.
EMIT = {
    "glass": (1.45, 1.02, 0.58),
    "navwhite": (6.0, 6.0, 6.0),
    "navred": (5.0, 0.25, 0.18),
    "navgreen": (0.25, 5.0, 1.2),
    "deckwarm": (2.6, 1.85, 1.05),
}
CONT_COLOURS = {   # name: (colour, weight); no browns (no brown, rust, cream, tan)
    "red": ((0.30, 0.03, 0.025), 5), "blue": ((0.03, 0.08, 0.22), 5), "orange": ((0.55, 0.20, 0.03), 3),
    "green": ((0.03, 0.20, 0.07), 3), "grey": ((0.33, 0.35, 0.36), 3), "white": ((0.68, 0.70, 0.70), 2),
    "yellow": ((0.60, 0.45, 0.03), 2), "teal": ((0.02, 0.25, 0.28), 2),
    "navy": ((0.02, 0.03, 0.10), 3), "slate": ((0.09, 0.11, 0.14), 3), "silver": ((0.55, 0.57, 0.60), 3),
    "charcoal": ((0.08, 0.09, 0.10), 3),
}


def flat_material(name, rgb, rough, metal, emit=None):
    mel = unreal.MaterialEditingLibrary
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    else:
        mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    for row, (value, prop) in enumerate(((rough, unreal.MaterialProperty.MP_ROUGHNESS), (metal, unreal.MaterialProperty.MP_METALLIC))):
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200 + 100 * row)
        e.set_editor_property("r", float(value))
        mel.connect_material_property(e, "", prop)
    if emit is not None:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 400)
        e.set_editor_property("constant", unreal.LinearColor(emit[0], emit[1], emit[2], 1.0))
        mel.connect_material_property(e, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    try:
        m.set_editor_property("two_sided", True)
    except Exception:  # noqa: BLE001
        log(f"{name}: could not set two_sided")
    mel.recompile_material(m)
    return m


def foam_material():
    """Masked (so it draws like an opaque material): the mask is 1 - v (v = 0 at the hull) plus world noise, so the foam is
    solid at the hull and breaks into patches toward the outer edge. Falls back to a plain pale material."""
    name = "M_ShipX_Foam"
    mel = unreal.MaterialEditingLibrary
    try:
        path = f"{ASSETS}/{name}"
        m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if m is None:
            m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
        else:
            mel.delete_all_material_expressions(m)
        mk = mel.create_material_expression
        col = mk(m, unreal.MaterialExpressionConstant3Vector, -900, 0)
        col.set_editor_property("constant", unreal.LinearColor(0.72, 0.76, 0.78, 1.0))
        mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
        rough = mk(m, unreal.MaterialExpressionConstant, -900, 150)
        rough.set_editor_property("r", 0.9)
        mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
        tc = mk(m, unreal.MaterialExpressionTextureCoordinate, -1200, 300)
        cm = mk(m, unreal.MaterialExpressionComponentMask, -1000, 300)
        for k, v in (("r", False), ("g", True), ("b", False), ("a", False)):
            cm.set_editor_property(k, v)
        mel.connect_material_expressions(tc, "", cm, "")
        one = mk(m, unreal.MaterialExpressionOneMinus, -800, 300)
        mel.connect_material_expressions(cm, "", one, "")
        nz = mk(m, unreal.MaterialExpressionNoise, -1000, 500)
        nz.set_editor_property("scale", 0.02)
        nz.set_editor_property("levels", 3)
        nz.set_editor_property("output_min", 0.0)
        nz.set_editor_property("output_max", 1.0)
        mul = mk(m, unreal.MaterialExpressionMultiply, -800, 500)
        k06 = mk(m, unreal.MaterialExpressionConstant, -1000, 650)
        k06.set_editor_property("r", 0.7)
        mel.connect_material_expressions(nz, "", mul, "A")
        mel.connect_material_expressions(k06, "", mul, "B")
        add = mk(m, unreal.MaterialExpressionAdd, -600, 400)
        mel.connect_material_expressions(one, "", add, "A")
        mel.connect_material_expressions(mul, "", add, "B")
        sub = mk(m, unreal.MaterialExpressionSubtract, -400, 400)
        k02 = mk(m, unreal.MaterialExpressionConstant, -600, 560)
        k02.set_editor_property("r", 0.25)
        mel.connect_material_expressions(add, "", sub, "A")
        mel.connect_material_expressions(k02, "", sub, "B")
        mel.connect_material_property(sub, "", unreal.MaterialProperty.MP_OPACITY_MASK)
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
        m.set_editor_property("two_sided", True)
        mel.recompile_material(m)
        log("foam material: masked, fades with v and breaks up with noise")
        return m
    except Exception:  # noqa: BLE001
        log("foam material graph failed, using a plain pale material:\n" + traceback.format_exc())
        m = flat_material(name, (0.72, 0.76, 0.78), 0.9, 0.0)
        try:   # an earlier run may have left the asset masked; with no mask input it could vanish
            m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)
            mel.recompile_material(m)
        except Exception:  # noqa: BLE001
            log("foam fallback: could not set the blend mode to opaque")
        return m


def make_materials():
    mats = {}
    for key, (name, rgb, rough, metal) in MAT_SPECS.items():
        mats[key] = flat_material(name, rgb, rough, metal, emit=EMIT.get(key))
    for key, (rgb, _) in CONT_COLOURS.items():
        mats["c_" + key] = flat_material("M_ShipX_Cont_" + key.capitalize(), rgb, 0.55, 0.25)
    mats["navwhite"] = flat_material("M_ShipX_NavWhite", (0.90, 0.90, 0.90), 0.4, 0.0, emit=EMIT["navwhite"])
    mats["navred"] = flat_material("M_ShipX_NavRed", (0.55, 0.05, 0.04), 0.4, 0.0, emit=EMIT["navred"])
    mats["navgreen"] = flat_material("M_ShipX_NavGreen", (0.04, 0.45, 0.18), 0.4, 0.0, emit=EMIT["navgreen"])
    mats["deckwarm"] = flat_material("M_ShipX_DeckWarm", (0.55, 0.48, 0.36), 0.5, 0.0, emit=EMIT["deckwarm"])
    mats["foam"] = foam_material()
    log(f"made {len(mats)} materials in {ASSETS}")
    return mats


# ------------------------------------------------------------------ placing
class Ship:
    def __init__(self, x, y, yaw):
        self.x, self.y, self.yaw = x, y, yaw
        self.c, self.s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def w(self, lx, ly):
        return self.x + self.c * lx - self.s * ly, self.y + self.s * lx + self.c * ly


_sds = [None]


def ism_actor(label, mesh, mat, transforms):
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                                             blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", True)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


class Parts:
    def __init__(self, ship):
        self.sh, self.q, self.k = ship, {}, 1.0

    def add(self, key, mesh, mat, t):
        self.q.setdefault(key, (mesh, mat, []))[2].append(t)

    def xf(self, lx, ly, z, lyaw, sx, sy, sz, pitch=0.0):
        k = self.k
        wx, wy = self.sh.w(lx * k, ly * k)
        return unreal.Transform(unreal.Vector(wx, wy, WZ + z * k), unreal.Rotator(roll=0.0, pitch=pitch, yaw=self.sh.yaw + lyaw),
                                unreal.Vector(sx * k, sy * k, sz * k))

    def box(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        self.add(key, CUBE, mat, self.xf((lx0 + lx1) / 2, (ly0 + ly1) / 2, (z0 + z1) / 2, 0.0,
                                         abs(lx1 - lx0) / 100, abs(ly1 - ly0) / 100, abs(z1 - z0) / 100))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        self.add(key, CYL, mat, self.xf(lx, ly, (z0 + z1) / 2, 0.0, r / 50, r / 50, (z1 - z0) / 100))

    def beam(self, key, mat, p0, p1, thick):
        """A box from local point p0 to p1 (lx, ly, z), thick x thick in section."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        hz = math.hypot(dx, dy)
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, hz))
        self.add(key, CUBE, mat, self.xf((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2, yaw,
                                         ln / 100, thick / 100, thick / 100, pitch))

    def flush(self):
        counts = {}
        for key, (mesh, mat, ts) in self.q.items():
            ism_actor(f"{PREFIX}_{key}", mesh, mat, ts)
            counts[key] = len(ts)
        self.q = {}
        return counts


def pick_colour(rng):
    names = list(CONT_COLOURS)
    return rng.choices(names, weights=[CONT_COLOURS[n][1] for n in names])[0]


def build_containers(P, mats, cont_mesh, rng):
    """Positions here are in the scaled ship frame (P.k = 1): containers keep their real size at any ship scale."""
    k0 = P.k
    P.k = 1.0
    PITCH, START = 1250.0, S * -5600.0
    BAYS = max(3, int((S * 10650.0 - START) // PITCH))
    ROW_P = 264.0
    zd = ZD * S
    stats = {"stacks": 0, "boxes": 0}
    for b in range(BAYS):
        c = START + PITCH * b + CL / 2
        hw = min(deck_half((c - CL / 2) / S), deck_half((c + CL / 2) / S)) * S
        nrows = int((2 * (hw - 160.0 * S)) // ROW_P)
        if nrows % 2 == 0:
            nrows -= 1
        prof = math.sin(math.pi * (b + 0.5) / BAYS)
        cap = (4 if b < 2 else 6) if S > 0.8 else max(2, int(round(6 * S)) + 1)
        hatch_w = 0.0
        for r in range(max(0, nrows)):
            ly = (r - (nrows - 1) / 2.0) * ROW_P
            hatch_w = max(hatch_w, abs(ly) + CW / 2 + 40.0)
            if rng.random() < 0.04:
                continue
            h = int(round(2.0 + 3.6 * prof * min(1.0, S + 0.2) - abs(r - (nrows - 1) / 2.0) * 0.12 + rng.uniform(-1.4, 1.4)))
            h = max(2, min(cap, h))
            base = pick_colour(rng)
            split = rng.random() < 0.28
            stats["stacks"] += 1
            for k in range(h):
                zc = zd + 225.0 * S + k * CH + CH / 2
                col = base if rng.random() < 0.55 else pick_colour(rng)
                if split:
                    for off in (-307.0, 307.0):
                        cc = base if rng.random() < 0.5 else pick_colour(rng)
                        P.add("cont_" + cc, cont_mesh, mats["c_" + cc], P.xf(c + off, ly, zc, 0.0, 0.487, 1.0, 1.0))
                        stats["boxes"] += 1
                else:
                    P.add("cont_" + col, cont_mesh, mats["c_" + col], P.xf(c, ly, zc, 0.0, 1.0, 1.0, 1.0))
                    stats["boxes"] += 1
        if hatch_w > 0.0:
            P.box("hatch", mats["hatch"], c - CL / 2 - 12.0, c + CL / 2 + 12.0, -hatch_w, hatch_w, zd, zd + 220.0 * S)
    P.k = k0
    log(f"containers: {stats['boxes']} boxes in {stats['stacks']} stacks, {BAYS} bays")


def build_rails(P, mats):
    pts = []
    for t in TS:
        pts.append((lev_x(TOP, t), -lev_w(TOP, t, 55.0), lev_z(TOP, t)))
    for t in reversed(TS[:-1]):
        pts.append((lev_x(TOP, t), lev_w(TOP, t, 55.0), lev_z(TOP, t)))
    pts.append(pts[0])
    # resample every ~300 cm along the polyline
    out = [pts[0]]
    carry = 0.0
    step = 300.0
    for a, b in zip(pts, pts[1:]):
        seg = math.dist(a, b)
        if seg < 1e-6:
            continue
        d = step - carry
        while d <= seg:
            f = d / seg
            out.append(tuple(a[i] + (b[i] - a[i]) * f for i in range(3)))
            d += step
        carry = seg - (d - step)
    if math.dist(out[-1], pts[-1]) > 50.0:
        out.append(pts[-1])
    for p in out[:-1]:
        P.cyl("rail_post", mats["rail"], p[0], p[1], p[2], p[2] + 110.0, 2.2)
    for p, q in zip(out, out[1:]):
        P.beam("rail", mats["rail"], (p[0], p[1], p[2] + 108.0), (q[0], q[1], q[2] + 108.0), 3.5)
        P.beam("rail", mats["rail"], (p[0], p[1], p[2] + 55.0), (q[0], q[1], q[2] + 55.0), 3.0)
    log(f"railings: {len(out) - 1} posts, {2 * (len(out) - 1)} rails")


def build_cranes(P, mats):
    crane = mats["crane"]
    n = 0
    for bx, hd in ((-6350.0, 1.0), (11100.0, -1.0)):
        for by in (-1000.0, 1000.0):
            z0 = ZD
            P.box("crane_body", crane, bx - 150, bx + 150, by - 150, by + 150, z0, z0 + 600.0)
            P.cyl("crane_col", crane, bx, by, z0 + 600.0, z0 + 1700.0, 90.0)
            P.box("crane_body", crane, bx - 110 + hd * 40, bx + 110 + hd * 40, by + (200 if by > 0 else -200) - 100,
                  by + (200 if by > 0 else -200) + 100, z0 + 1250.0, z0 + 1470.0)
            pv = (bx, by, z0 + 1700.0)
            pitch = 38.0
            tip = (bx + hd * 2600.0 * math.cos(math.radians(pitch)), by, pv[2] + 2600.0 * math.sin(math.radians(pitch)))
            P.beam("crane_boom", crane, pv, tip, 90.0)
            P.beam("crane_boom", crane, pv, (bx - hd * 520.0, by, pv[2] + 60.0), 70.0)
            P.box("crane_body", mats["steel"], bx - hd * 560.0 - 80, bx - hd * 560.0 + 80, by - 90, by + 90, pv[2] - 60.0, pv[2] + 140.0)
            P.cyl("crane_line", mats["dark"], tip[0], tip[1], tip[2] - 1000.0, tip[2], 3.0)
            P.box("crane_body", mats["steel"], tip[0] - 25, tip[0] + 25, tip[1] - 25, tip[1] + 25, tip[2] - 1060.0, tip[2] - 1000.0)
            n += 1
    log(f"deck cranes: {n}")


def build_bollards(P, mats):
    n = 0
    for lx in (-15000.0, -13800.0, -12400.0, 12300.0, 13000.0, 13800.0, 14600.0):
        hw = deck_half(lx, 140.0)
        if hw < 40.0:
            continue
        z = deck_z(lx)
        for sgn in (-1.0, 1.0):
            # double-bitt mooring bollard: two posts, a cap plate and a base plate
            for off in (-32.0, 32.0):
                P.cyl("bollard", mats["steel"], lx + off, sgn * hw, z, z + 70.0, 18.0)
            P.box("bollard", mats["steel"], lx - 55.0, lx + 55.0, sgn * hw - 26.0, sgn * hw + 26.0, z + 70.0, z + 82.0)
            P.box("bollard", mats["steel"], lx - 60.0, lx + 60.0, sgn * hw - 30.0, sgn * hw + 30.0, z, z + 8.0)
            n += 2
    # foremast
    mx = 13300.0
    z = deck_z(mx)
    P.cyl("mast", mats["white2"], mx, 0.0, z, z + 1500.0, 22.0)
    P.box("mast", mats["white2"], mx - 15, mx + 15, -140, 140, z + 1200.0, z + 1230.0)
    P.box("mast", mats["dark"], mx - 18, mx + 18, -30, 30, z + 1500.0, z + 1540.0)
    # windlass and a forecastle box
    z2 = deck_z(14000.0)
    P.box("fore", mats["steel"], 13700.0, 14300.0, -260, 260, z2, z2 + 150.0)
    P.cyl("fore", mats["steel"], 14000.0, -140.0, z2 + 150.0, z2 + 230.0, 45.0)
    P.cyl("fore", mats["steel"], 14000.0, 140.0, z2 + 150.0, z2 + 230.0, 45.0)
    log(f"bollards: {n}, foremast and windlass")


def build_navlights(P, mats):
    """Navigation lights and warm deck floods: small emissive meshes only, no light actors. Same spots at any scale."""
    # masthead lights: a white fixture capping the foremast, one on the radar-mast top
    mx = 13300.0
    mz = deck_z(mx)
    P.box("navmast", mats["navwhite"], mx - 25.0, mx + 25.0, -25.0, 25.0, mz + 1540.0, mz + 1600.0)
    P.box("navmast", mats["navwhite"], -8560.0, -8440.0, -60.0, 60.0, ZD + 2850.0, ZD + 2910.0)
    # side lights on the bridge-wing tips: port red (+y), starboard green (-y), sitting on the wing roofs
    for sgn, mat in ((-1.0, mats["navgreen"]), (1.0, mats["navred"])):
        P.box("navside", mat, -7950.0, -7800.0, sgn * 2150.0 - 40.0, sgn * 2150.0 + 40.0, ZD + 2090.0, ZD + 2150.0)
    # stern light straddling the transom face
    sx = stern_x(150.0)
    P.box("navstern", mats["navwhite"], sx - 15.0, sx + 25.0, -15.0, 15.0, 120.0, 180.0)
    # warm deck floods: three strips on the deckhouse front, between the window bands and the ledge
    for i in range(3):
        P.box("deckflood", mats["deckwarm"], -7315.0, -7285.0, -1200.0 + 1200.0 * i, -1050.0 + 1200.0 * i,
              ZD + 1755.0, ZD + 1785.0)
    log("navigation lights: 2 masthead, 2 side, 1 stern; 3 warm deck floods")


# ------------------------------------------------------------------ placement
WATER_A = (6500.0, 400000.0, -9000.0, 400000.0)       # x0, x1, y0, y1 (tower_city_bay.py)
WATER_B = (-2500.0, 6500.0, 6500.0, 400000.0)
FAR_SLABS = [(24000.0, 40000.0, -10000.0, 12000.0), (-4000.0, 9000.0, 24000.0, 40000.0)]    # FAR_E, FAR_N
BOAT_SPOTS = [(7000, 2000, 1300), (7900, 1400, 900), (8800, 2000, 1100), (7300, -4500, 1500), (8400, -3800, 800),
              (9300, -4700, 1000), (10500, 6900, 1200), (13000, 3500, 2200), (16500, -2500, 1800), (19000, 11000, 2600)]
GX0, GX1, GY0, GY1, GSTEP = -2500.0, 50000.0, -9000.0, 50000.0, 1000.0
CLEAR = 2000.0               # 20 m ahead and astern of the hull
LAND_MAX = -3770.0           # ground must be below this over the whole footprint
SCALES = [0.75, 0.65, 0.52, 0.43, 0.36]      # capped at 0.75 (245 m): the inlet is narrow
SIDE_CLEAR = 3000.0          # open water wanted each side of the hull (30 m)
OBST_CLEAR = 2500.0          # 25 m from pier / dock footprints and from towers that reach the water
TOWER_REACH = GSTEP          # a tower "reaches the water" if open water lies within one grid cell of its bounds
FALLBACK = (15500.0, 19000.0, 15)   # the round-1 spot (looked right in the editor) if nothing else fits
FALLBACK_SCALE = 0.6


def in_rect(x, y, r, m=0.0):
    return r[0] - m <= x <= r[1] + m and r[2] - m <= y <= r[3] + m


def cell(x, y):
    return int(round((x - GX0) / GSTEP)), int(round((y - GY0) / GSTEP))


def ground_grid(acts):
    """Line-trace the landscape on a grid. Returns (heights dict (ix, iy) -> z, trace count)."""
    world = unreal.EditorLevelLibrary.get_editor_world()
    ign = [a for a in acts if a.get_actor_label().startswith(("bay_", "boatd_", PREFIX + "_")) or "HLOD" in a.get_class().get_name()]
    TT = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
    nx, ny = int((GX1 - GX0) / GSTEP) + 1, int((GY1 - GY0) / GSTEP) + 1
    H, n = {}, 0
    for ix in range(nx):
        for iy in range(ny):
            x, y = GX0 + ix * GSTEP, GY0 + iy * GSTEP
            if not (in_rect(x, y, WATER_A, 1500.0) or in_rect(x, y, WATER_B, 1500.0)):
                continue
            res = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 60000), unreal.Vector(x, y, -20000), TT, False,
                                                          ign, unreal.DrawDebugTrace.NONE, True)
            hit = res[1] if isinstance(res, tuple) else res
            n += 1
            z = -3800.0
            if hit is not None:
                z = hit.to_tuple()[4].z
            H[(ix, iy)] = z
    return H, n


def pier_boxes(acts):
    """Plan-view bounds of every pier, dock and tower / building (bay_b<digits>_*) actor: (x0, x1, y0, y1, label, kind)."""
    out = []
    bpat = re.compile(r"^bay_b\d+_")
    for a in acts:
        lab = a.get_actor_label()
        kind = "pier" if lab.startswith(("bay_pier", "bay_dock")) else ("tower" if bpat.match(lab) else None)
        if kind:
            o, e = a.get_actor_bounds(False)
            out.append((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, lab, kind))
    return out


def near_water(H, box, reach):
    """Does any traced cell within reach of this plan box have ground below LAND_MAX?"""
    bx0, bx1, by0, by1 = box[:4]
    ix0, iy0 = cell(bx0 - reach, by0 - reach)
    ix1, iy1 = cell(bx1 + reach, by1 + reach)
    for ix in range(ix0, ix1 + 1):
        for iy in range(iy0, iy1 + 1):
            z = H.get((ix, iy))
            if z is not None and z < LAND_MAX and in_rect(GX0 + ix * GSTEP, GY0 + iy * GSTEP, box, reach):
                return True
    return False


def water_ok(H, piers):
    """Cells the hull (plus clearance) may cover. Returns (ok, raw, obstacles): raw is plain open water (ground low, not
    under a pier / dock / slab footprint), used by the fallback and the view check."""
    obst = [b for b in piers if b[5] == "pier" or near_water(H, b, TOWER_REACH)]
    ok, raw = {}, {}
    for (ix, iy), z in H.items():
        x, y = GX0 + ix * GSTEP, GY0 + iy * GSTEP
        good = z < LAND_MAX and not any(in_rect(x, y, r, 600.0) for r in FAR_SLABS)
        if good:
            good = not any(b[0] <= x <= b[1] and b[2] <= y <= b[3] for b in piers if b[5] == "pier")
        raw[(ix, iy)] = good
        if good:
            if any(in_rect(x, y, r, 600.0 + OBST_CLEAR) for r in FAR_SLABS):
                good = False
        if good:
            for b in obst:
                if b[0] - OBST_CLEAR <= x <= b[1] + OBST_CLEAR and b[2] - OBST_CLEAR <= y <= b[3] + OBST_CLEAR:
                    good = False
                    break
        if good:
            for bx, by, ln in BOAT_SPOTS:
                if math.hypot(x - bx, y - by) < ln * 0.75 + 1500.0:
                    good = False
                    break
        ok[(ix, iy)] = good
    return ok, raw, obst


def sight_clear(H, x, y, zs):
    """Is the line from the office to the ship above every traced ground sample on the way?"""
    n = 30
    for k in range(1, n):
        f = k / n
        px, py = OFFICE[0] + (x - OFFICE[0]) * f, OFFICE[1] + (y - OFFICE[1]) * f
        z = H.get(cell(px, py))
        if z is not None and z > OFFICE[2] + (zs - OFFICE[2]) * f:
            return False
    return True


def footprint(sc, side, ahead):
    """Sample points (lx, ly) over the hull rectangle at scale sc plus side / ahead-astern clearance."""
    lx0, lx1 = LV[TOP][4] * sc - ahead, LV[TOP][5] * sc + ahead
    hb = B * sc + side
    pts = []
    lx = lx0
    while True:
        ly = -hb
        while ly < hb:
            pts.append((lx, ly))
            ly += GSTEP
        pts.append((lx, hb))
        if lx >= lx1:
            break
        lx = min(lx1, lx + GSTEP)
    return pts


def fits(mask, pts, cx, cy, yaw):
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return all(mask.get(cell(cx + c * lx - s_ * ly, cy + s_ * lx + c * ly), False) for lx, ly in pts)


def side_water(raw, cx, cy, sc, yaw):
    """Seen from the office: fraction of open water just left and just right of the ship's outline (0..1 each)."""
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    b0 = math.atan2(cy - OFFICE[1], cx - OFFICE[0])
    rel = []
    for lx in (LV[TOP][4] * sc, LV[TOP][5] * sc):
        for ly in (-B * sc, B * sc):
            wx, wy = cx + c * lx - s_ * ly, cy + s_ * lx + c * ly
            a = math.atan2(wy - OFFICE[1], wx - OFFICE[0]) - b0
            rel.append(math.atan2(math.sin(a), math.cos(a)))
    d = math.hypot(cx - OFFICE[0], cy - OFFICE[1])
    out = []
    for edge, sgn in ((min(rel), -1.0), (max(rel), 1.0)):
        hits = tot = 0
        for da in (4.0, 9.0):
            a = b0 + edge + sgn * math.radians(da)
            for f in (0.8, 0.9, 1.0, 1.1, 1.25):
                tot += 1
                hits += raw.get(cell(OFFICE[0] + math.cos(a) * d * f, OFFICE[1] + math.sin(a) * d * f), False)
        out.append(hits / tot)
    return out


def find_spot(H, ok, raw):
    """Biggest scale that fits, then the best view among its candidates. Returns (scale, x, y, yaw, score, n_fit, sides)."""
    for sc in SCALES:
        pts = footprint(sc, SIDE_CLEAR, CLEAR)
        best, nfit = None, 0
        for cx in range(int(GX0), int(GX1) + 1, 2000):
            for cy in range(int(GY0), int(GY1) + 1, 2000):
                if not ok.get(cell(cx, cy), False):
                    continue
                for yaw in range(0, 360, 15):
                    if not fits(ok, pts, cx, cy, yaw):
                        continue
                    if not sight_clear(H, cx, cy, WZ + (ZD + 2000.0) * sc):
                        continue
                    nfit += 1
                    d = math.hypot(cx - OFFICE[0], cy - OFFICE[1])
                    bearing = math.degrees(math.atan2(cy - OFFICE[1], cx - OFFICE[0]))
                    t1 = abs(bearing - 45.0) / 45.0
                    t2 = max(0.0, (d - 40000.0) / 30000.0) + 2.0 * max(0.0, (22000.0 - d) / 22000.0)
                    t3 = abs(math.cos(math.radians(yaw - bearing)))
                    sides = side_water(raw, cx, cy, sc, yaw)
                    t4 = (1.0 - sides[0]) + (1.0 - sides[1])    # open water visible left and right of the ship
                    score = t1 + t2 + 0.5 * t3 + 1.0 * t4
                    if best is None or score < best[4]:
                        best = (sc, cx, cy, yaw, score, sides)
        log(f"scale {sc:.2f} (ship {(LV[TOP][5] - LV[TOP][4]) * sc / 100:.0f} m): {nfit} fitting (spot, heading) candidates")
        if best is not None:
            return best[:5] + (nfit, best[5])
    return None


def fallback_spot(raw):
    """The round-1 spot at the largest scale whose bare hull rectangle is all open water, else FALLBACK_SCALE."""
    fx, fy, fyaw = FALLBACK
    for sc in SCALES:
        if fits(raw, footprint(sc, 0.0, 0.0), fx, fy, fyaw):
            return sc, fx, fy, fyaw, True
    return FALLBACK_SCALE, fx, fy, fyaw, fits(raw, footprint(FALLBACK_SCALE, 0.0, 0.0), fx, fy, fyaw)


def clear_actors(acts):
    """Destroy only this run's own shipx_* actors. Old bay_ship_* actors are read for pose but never destroyed
    (additions-only photoreal pass)."""
    pat = re.compile(r"^bay_ship_(hull|bridge|cont_.*)$")
    mine = [a for a in acts if a.get_actor_label().startswith(PREFIX + "_")]
    old = [a for a in acts if pat.match(a.get_actor_label())]
    old_pose = None
    for a in old:
        if a.get_actor_label() == "bay_ship_hull":
            loc = a.get_actor_location()
            old_pose = (loc.x, loc.y, a.get_actor_rotation().yaw)
    for a in mine:
        eas.destroy_actor(a)
    return len(mine), [a.get_actor_label() for a in old], old_pose


def mesh_actor(sm, label, mat_by_slot, pose, shadow=True):
    x, y, z, yaw = pose
    a = eas.spawn_actor_from_object(sm, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    for i, m in enumerate(mat_by_slot):
        a.static_mesh_component.set_material(i, m)
    a.static_mesh_component.set_editor_property("cast_shadow", shadow)
    a.set_actor_scale3d(unreal.Vector(S, S, S))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    try:
        a.static_mesh_component.set_mobility(unreal.ComponentMobility.STATIC)
    except Exception:  # noqa: BLE001
        pass
    return a


def main():
    global S
    acts = list(eas.get_all_level_actors())
    had_mine = any(a.get_actor_label().startswith(PREFIX + "_") for a in acts)
    n_mine, old, old_pose = clear_actors(acts)
    if not old and not had_mine:
        log("WARNING: no old bay_ship_* actors found and no earlier shipx_* run; continuing")
    log(f"destroyed {n_mine} shipx_ actors (earlier run); read {len(old)} old ship actors (left in place)")
    if old_pose:
        log(f"old ship was at ({old_pose[0]:.0f}, {old_pose[1]:.0f}) heading {old_pose[2]:.1f}: left in place (never destroyed)")
    if old:
        log(f"left {len(old)} old ship actors in place: {', '.join(old[:3])}{' ...' if len(old) > 3 else ''}")
    acts = list(eas.get_all_level_actors())
    H, ntr = ground_grid(acts)
    zs = sorted(H.values())
    piers = pier_boxes(acts)
    ok, raw, obst = water_ok(H, piers)
    n_pier = sum(1 for b in piers if b[5] == "pier")
    n_tow = sum(1 for b in obst if b[5] == "tower")
    log(f"traces: {ntr} line traces (z 60000 -> -20000, step {GSTEP:.0f} cm, x {GX0:.0f}..{GX1:.0f}, y {GY0:.0f}..{GY1:.0f}, "
        f"inside water A and B only); ground z min {zs[0]:.0f} median {zs[len(zs) // 2]:.0f} max {zs[-1]:.0f}; "
        f"{sum(1 for v in raw.values() if v)} cells are plain open water, {sum(1 for v in ok.values() if v)} usable "
        f"({OBST_CLEAR / 100:.0f} m clear of {n_pier} pier/dock footprints and of {n_tow} of {len(piers) - n_pier} tower footprints "
        f"(the ones reaching the water), {len(BOAT_SPOTS)} boats, 2 far-shore slabs); "
        f"wanted: {SIDE_CLEAR / 100:.0f} m each side, {CLEAR / 100:.0f} m ahead and astern")
    spot = find_spot(H, ok, raw)
    if spot is not None:
        S, sx, sy, yaw, score, nfit, sides = spot
        how = f"view score {score:.2f}; {nfit} candidates fit at this scale"
    else:
        S, sx, sy, yaw, hull_ok = fallback_spot(raw)
        sides = side_water(raw, sx, sy, S, yaw)
        how = "FALLBACK (no searched spot fits)"
        log(f"WARNING: no searched spot fits any scale {SCALES}; using the round-1 spot ({sx:.0f}, {sy:.0f}) heading {yaw} at scale "
            f"{S:.2f}" + ("" if hull_ok else ": its bare hull rectangle still touches land or a pier, check it in the editor"))
    ship = Ship(sx, sy, yaw)
    log(f"CHOSEN: centre ({sx:.0f}, {sy:.0f}), heading {yaw} deg, scale {S:.2f} = {(LV[TOP][5] - LV[TOP][4]) * S / 100:.0f} m long, "
        f"{2 * B * S / 100:.0f} m beam; {how}; distance from office {math.hypot(sx - OFFICE[0], sy - OFFICE[1]) / 100:.0f} m; "
        f"open water seen left / right of the ship {sides[0]:.0%} / {sides[1]:.0%}")

    mats = make_materials()

    flip = True
    hg = hull_geo()
    hull = build_mesh("SM_ShipX_Hull", hg, flip)
    try:
        sec = list(hg.g.keys()).index("deck")
        want, _ = facing(unreal.load_asset(CUBE), 0, True)
        got, nz = facing(hull, sec, False)
        if got != want:
            flip = not flip
            hull = build_mesh("SM_ShipX_Hull", hg, flip)
            got, nz = facing(hull, sec, False)
            log(f"deck faced down: rebuilt with the winding flipped (flip={flip})")
        log(f"winding check: deck {'matches' if got == want else 'DOES NOT MATCH'} the engine cube, mean deck normal z {nz:.2f}")
    except Exception:  # noqa: BLE001
        log("winding check skipped, kept flip=True:\n" + traceback.format_exc())
    hgk = list(hg.g.keys())
    log(f"hull mesh: {len(hg.v)} vertices, {sum(len(t) for t in hg.g.values())} triangles, slots {hgk}")
    mesh_actor(hull, PREFIX + "_hull", [mats[k] for k in hgk], (sx, sy, WZ, yaw))

    fg = foam_geo()
    foam = build_mesh("SM_ShipX_Foam", fg, flip)
    log(f"foam mesh: {len(fg.v)} vertices (waterline strip, stern turbulence, bow wave)")
    mesh_actor(foam, PREFIX + "_foam", [mats["foam"]], (sx, sy, WZ, yaw), shadow=False)

    hog = house_geo()
    house = build_mesh("SM_ShipX_House", hog, flip)
    hok = list(hog.g.keys())
    log(f"house mesh: {len(hog.v)} vertices, {sum(len(t) for t in hog.g.values())} triangles, slots {hok}")
    mesh_actor(house, PREFIX + "_house", [mats[k] for k in hok], (sx, sy, WZ, yaw))

    cg = container_geo()
    cont = build_mesh("SM_ShipX_Container", cg, flip)
    log(f"container mesh: {len(cg.v)} vertices, {sum(len(t) for t in cg.g.values())} triangles")

    P = Parts(ship)
    rng = random.Random(11)
    build_containers(P, mats, cont, rng)
    P.k = S
    build_rails(P, mats)
    build_cranes(P, mats)
    build_bollards(P, mats)
    build_navlights(P, mats)
    counts = P.flush()
    for key in sorted(counts):
        log(f"actor {PREFIX}_{key}: {counts[key]} instances")
    log(f"made 2 mesh actors and {len(counts)} instanced actors ({sum(counts.values())} instances); "
        f"scale {S:.2f}")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts", "out_ship")

try:
    main()
except Exception:  # noqa: BLE001
    LOG.append("ERROR:\n" + traceback.format_exc())
    print("[shipx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(LOG) + "\n")
