"""out_ship (swarm job 11): the cargo ship in the bay becomes a real-looking container ship.

Ryan (Dec 9): "there's still a lot of work to be done ... details are good in some places and absolute dog shit in
other places. All you gotta do is look around."  SWARM.md job 11: the cargo ship is boxes; the bridge is a plain white
box. Replace it with a shaped hull (raked bow, flared bow, rounded stern, dark hull with a red boot-top at the
waterline), a stacked accommodation block with window bands, bridge wings and a funnel, deck cranes, and container
stacks with varied colours and ribbed sides.

Run in the live editor (no save step here: whoever reviews the result saves it):
    py "Scripts/out_ship.py"
Safe to re-run: destroys every shipx_* actor first, then rebuilds.
Removes (first run only, read first for position and heading): bay_ship_hull, bay_ship_bridge, bay_ship_cont_*
(all made by tower_city_bay.py). Nothing else is touched. On a re-run those are already gone: the pose is then read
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

Frame. The ship is built in its own frame: lx forward (bow at +lx), ly left, z up from the water surface (z -3750). The
meshes sit at the ship centre. The old ship had its bridge at its local +x end, so to keep the look from the office
(accommodation on the same end) the new ship is turned 180 deg about the old heading: the hull line is the same, the
bow points the other way. Set TURN = 0.0 to put the bow on the old +x end instead.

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
TURN = 180.0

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
    for j in range(len(LV)):
        pts = []
        for t in TS:
            pts.append((lev_x(j, t), -lev_w(j, t), lev_z(j, t), t))
        for t in reversed(TS[:-1]):
            pts.append((lev_x(j, t), lev_w(j, t), lev_z(j, t), t))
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
    windows(g, x0, x1, hy, z0 - ZD + ZD, z1, 330.0, 360.0, sides="f", z_in=(30.0, 30.0), margin=60.0)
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
    # lifeboats on the third deck, one a side, with their cradles
    for sgn in (-1.0, 1.0):
        ya, yb = (1760.0, 1990.0) if sgn > 0 else (-1990.0, -1760.0)
        g.box("orange", -9500.0, -8500.0, ya, yb, ZD + 700.0, ZD + 900.0)
        g.box("dark", -9500.0, -8500.0, ya, yb, ZD + 660.0, ZD + 700.0)
        for lx in (-9450.0, -8550.0):
            g.box("dark", lx - 20.0, lx + 20.0, (1750.0 if sgn > 0 else -1760.0), (1760.0 if sgn > 0 else -1750.0) + 0.0,
                  ZD + 640.0, ZD + 700.0)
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
    "hatch": ("M_ShipX_Hatch", (0.17, 0.065, 0.05), 0.7, 0.0),
    "crane": ("M_ShipX_Crane", (0.55, 0.57, 0.58), 0.5, 0.1),
    "rail": ("M_ShipX_Rail", (0.60, 0.61, 0.63), 0.35, 0.8),
    "steel": ("M_ShipX_Steel", (0.20, 0.21, 0.22), 0.5, 0.6),
    "white2": ("M_ShipX_MastWhite", (0.78, 0.79, 0.80), 0.5, 0.0),
}
CONT_COLOURS = {   # name: (colour, weight)
    "red": ((0.30, 0.03, 0.025), 5), "blue": ((0.03, 0.08, 0.22), 5), "orange": ((0.55, 0.20, 0.03), 3),
    "green": ((0.03, 0.20, 0.07), 3), "grey": ((0.33, 0.35, 0.36), 3), "white": ((0.68, 0.70, 0.70), 2),
    "yellow": ((0.60, 0.45, 0.03), 2), "teal": ((0.02, 0.25, 0.28), 2), "brown": ((0.17, 0.07, 0.04), 3),
    "navy": ((0.02, 0.03, 0.10), 3), "cream": ((0.55, 0.50, 0.38), 1), "rust": ((0.28, 0.09, 0.04), 2),
}


def flat_material(name, rgb, rough, metal):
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
    try:
        m.set_editor_property("two_sided", True)
    except Exception:  # noqa: BLE001
        log(f"{name}: could not set two_sided")
    mel.recompile_material(m)
    return m


def make_materials():
    mats = {}
    for key, (name, rgb, rough, metal) in MAT_SPECS.items():
        mats[key] = flat_material(name, rgb, rough, metal)
    for key, (rgb, _) in CONT_COLOURS.items():
        mats["c_" + key] = flat_material("M_ShipX_Cont_" + key.capitalize(), rgb, 0.55, 0.25)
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
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


class Parts:
    def __init__(self, ship):
        self.sh, self.q = ship, {}

    def add(self, key, mesh, mat, t):
        self.q.setdefault(key, (mesh, mat, []))[2].append(t)

    def xf(self, lx, ly, z, lyaw, sx, sy, sz, pitch=0.0):
        wx, wy = self.sh.w(lx, ly)
        return unreal.Transform(unreal.Vector(wx, wy, WZ + z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=self.sh.yaw + lyaw),
                                unreal.Vector(sx, sy, sz))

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
    BAYS, PITCH, START = 13, 1250.0, -5600.0
    ROW_P, NROWS = 264.0, 15
    stats = {"stacks": 0, "boxes": 0}
    for b in range(BAYS):
        c = START + PITCH * b + CL / 2
        hw = min(deck_half(c - CL / 2), deck_half(c + CL / 2))
        prof = math.sin(math.pi * (b + 0.5) / BAYS)
        cap = 4 if b < 2 else 6
        hatch_w = 0.0
        row_runs = {}
        for r in range(NROWS):
            ly = (r - (NROWS - 1) / 2.0) * ROW_P
            if abs(ly) + CW / 2 > hw - 160.0:
                continue
            hatch_w = max(hatch_w, abs(ly) + CW / 2 + 40.0)
            if rng.random() < 0.04:
                continue
            h = int(round(2.0 + 3.6 * prof - abs(r - 7) * 0.12 + rng.uniform(-1.4, 1.4)))
            h = max(2, min(cap, h))
            base = pick_colour(rng)
            split = rng.random() < 0.28
            stats["stacks"] += 1
            for k in range(h):
                zc = ZD + 225.0 + k * CH + CH / 2
                col = base if rng.random() < 0.55 else pick_colour(rng)
                if split:
                    for off in (-307.0, 307.0):
                        cc = base if rng.random() < 0.5 else pick_colour(rng)
                        P.add("cont_" + cc, mesh_path_cont(cont_mesh), mats["c_" + cc],
                              P.xf(c + off, ly, zc, 0.0, 0.487, 1.0, 1.0))
                        stats["boxes"] += 1
                else:
                    P.add("cont_" + col, mesh_path_cont(cont_mesh), mats["c_" + col], P.xf(c, ly, zc, 0.0, 1.0, 1.0, 1.0))
                    stats["boxes"] += 1
        # hatch cover under the bay
        if hatch_w > 0.0:
            P.box("hatch", mats["hatch"], c - CL / 2 - 12.0, c + CL / 2 + 12.0, -hatch_w, hatch_w, ZD, ZD + 220.0)
    log(f"containers: {stats['boxes']} boxes in {stats['stacks']} stacks, {BAYS} bays")


def mesh_path_cont(sm):
    return sm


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
            yaw = 0.0 if hd > 0 else 180.0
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
            P.cyl("bollard", mats["steel"], lx, sgn * hw, z, z + 70.0, 18.0)
            P.cyl("bollard", mats["steel"], lx, sgn * hw, z + 70.0, z + 80.0, 26.0)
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


# ------------------------------------------------------------------ pose and clearing
def read_pose(acts):
    for lab in ("bay_ship_hull", PREFIX + "_hull"):
        for a in acts:
            if a.get_actor_label() == lab:
                loc = a.get_actor_location()
                rot = a.get_actor_rotation()
                yaw = rot.yaw
                if lab.startswith(PREFIX):
                    yaw -= TURN
                return (loc.x, loc.y, yaw), lab
    return None, None


def clear_actors(acts):
    pat = re.compile(r"^bay_ship_(hull|bridge|cont_.*)$")
    mine = [a for a in acts if a.get_actor_label().startswith(PREFIX + "_")]
    old = [a for a in acts if pat.match(a.get_actor_label())]
    for a in mine + old:
        eas.destroy_actor(a)
    return len(mine), [a.get_actor_label() for a in old]


def mesh_actor(sm, label, mat_by_slot, pose):
    x, y, z, yaw = pose
    a = eas.spawn_actor_from_object(sm, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    for i, m in enumerate(mat_by_slot):
        a.static_mesh_component.set_material(i, m)
    a.static_mesh_component.set_editor_property("cast_shadow", True)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    try:
        a.static_mesh_component.set_mobility(unreal.ComponentMobility.STATIC)
    except Exception:  # noqa: BLE001
        pass
    return a


def main():
    acts = list(eas.get_all_level_actors())
    pose, src = read_pose(acts)
    first_run = src == "bay_ship_hull"
    if pose is None:
        raise RuntimeError("no bay_ship_hull and no shipx_hull found: the bay (tower_city_bay.py) must be built first")
    log(f"pose read from {src}: centre ({pose[0]:.0f}, {pose[1]:.0f}), old heading {pose[2]:.1f} deg")
    n_mine, old = clear_actors(acts)
    log(f"destroyed {n_mine} shipx_ actors (earlier run) and {len(old)} old ship actors: "
        f"{', '.join(old[:3])}{' ...' if len(old) > 3 else ''}")
    if not old:
        log("old ship actors were already gone (re-run): fine")
    sx, sy, oyaw = pose
    yaw = oyaw + TURN
    ship = Ship(sx, sy, yaw)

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
    build_rails(P, mats)
    build_cranes(P, mats)
    build_bollards(P, mats)
    counts = P.flush()
    for key in sorted(counts):
        log(f"actor {PREFIX}_{key}: {counts[key]} instances")
    log(f"made 2 mesh actors and {len(counts)} instanced actors ({sum(counts.values())} instances); "
        f"first run: {first_run}")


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
