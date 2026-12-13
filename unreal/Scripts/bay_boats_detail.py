"""Bay boats, detail pass: the ten small boats in the bay become real motor yachts and day cruisers.

Derek's job (Ryan, Dec 9): "I'd like to focus on more details. ... the boats in the water?"
Replaces the bay_boat0..9 actors from tower_city_bay.py (same ten places, same yaw and length).

Photoreal pass (job 107, `pass_bay_boats_detail_r2`, Wave 2 layer 3 "detail and props"; the Dec 13 re-issue note:
this job's earlier claim never handed in). Same label prefix boatd_, same folder Bay/BoatsDetail, same ten places,
same yaw and length. What the pass changes:
- proportions: beam eases off past 15 m (a 26 m yacht at a third of its length is 8.7 m wide, half again a real one)
  and the hull is taller (a 26 m hull only 2.6 m from keel to deck reads as a toy; real ones are about 4 m).
- no browns: the teak cockpit and swim platform are a light grey composite with dark caulk lines.
- real meshes instead of engine cubes for every visible part: round stainless rail tubes and tapered stanchions,
  horn cleats, capsule fenders, a radar dome, whip antennas, a horn, a searchlight, a helm wheel, a swim ladder,
  an anchor, a rounded roof/hardtop slab and cushion seats.
- lit glass: the cabin glass is translucent tinted glass with a warm lit panel behind every window (the salon
  showing through), warm light strips under the roof and hardtop overhangs, red/green bow navigation lights, a
  white mast light and blue underwater lights at the transom.
- the hull gets a rub rail along the sheer and curved dark hull glazing that follows the hull surface.
- the cockpit gets an L-sofa with cushions, a table, a wet bar with a sink and faucet, and composite decking.
- the flybridge gets a helm console with a wheel and a screen, a cushioned seat, a rounded hardtop and its own rail.

Materials (made here, in /Game/Bay/BoatsDetail): glossy gel coat white / grey / navy, tinted glass, lit tinted
glass, stainless, matte antifouling, light grey composite, matte black trim, soft grey cushions, warm glow, salon
light and navigation light colours.

The six committed boat meshes (SM_Boatd_HullBottom/Stripe/Topsides/Deck/Cabin/CabinGlass) and the gel coat / glass /
stainless / antifoul materials keep their names: city_marina.py, bayx_north_life.py and bayx_east_life.py load them
by path. New meshes and materials are added beside them; nothing is deleted.

The cargo ship is left alone.

Run in the live editor (no save step here: whoever reviews the result saves it):
    py "Scripts/bay_boats_detail.py"
Safe to re-run: destroys every boatd_* actor first, removes only bay_boat<digit>_* actors (job 1's documented
removes), then rebuilds. Every boat's box is checked with city_clear.Clearance (own prefix boatd_, allow_water=True)
before it is placed; a spot that is not clear is skipped and logged.
Writes bay_boats_detail.txt next to this file: what was removed, what was made, any error (traceback).

Everything is instanced: one actor per part and material for all ten boats (about 60 actors), not per boat.

How the meshes are made. The hull and cabin are skinned from rings of points into static meshes with a mesh
description (the way tower_city_bay.py builds its terrain). The detail parts (rails, posts, cleats, fenders, dome,
wheel, ladder, anchor, window frames, lit panels) are turned/extruded in local centimetres and built the same way.
The script then reads the deck mesh back and compares its winding with the engine cube: if the deck faces down,
every hull mesh is rebuilt the other way round. If that whole path raises, the fallback is the hull as stacked
GeometryScript extrude slices (flare in steps, no sheer) and a box cabin; the log says which one ran.

Units are cm, z is up. Water surface z -3750. Boat i at (x, y) with yaw in degrees, bow along +x turned by yaw.
The unit hull is 100 long (transom at x 0, bow tip at x 100), 33 wide at the deck, 100 tall at the stern (keel z 0,
waterline z 20, deck z 100, rising to 130 at the bow). Each boat scales it: x = length/100, y = beam/33,
z = height/100. The unit cabin is 100 long (back at x 0), 100 wide, 100 tall.
"""
import math
import os
import random
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
CUBE = "/Engine/BasicShapes/Cube"
FLIP = True                  # triangle winding of the generated meshes (the bay lamps' path, PC-tested)
PREFIX = "boatd"
FOLDER = "Bay/BoatsDetail"
WZ = -3750.0                 # water surface
GAME = "/Game/Bay"
ASSETS = GAME + "/BoatsDetail"   # every asset this script makes lives here
D = {}                       # the detail meshes, filled by make_detail_meshes()

# material key: (asset name, base colour, roughness, metallic, emissive strength, opacity, fallback material)
MAT_SPECS = {
    "white": ("M_Boatd_GelWhite", (0.80, 0.81, 0.82), 0.12, 0.0, 0.0, 1.0, GAME + "/M_Bay_BoatWhite"),
    "grey": ("M_Boatd_GelGrey", (0.30, 0.32, 0.35), 0.14, 0.0, 0.0, 1.0, GAME + "/MI_Bay_Concrete"),
    "navy": ("M_Boatd_GelNavy", (0.02, 0.05, 0.13), 0.12, 0.0, 0.0, 1.0, GAME + "/M_Bay_ShipHull"),
    "glass": ("M_Boatd_Glass", (0.02, 0.035, 0.06), 0.04, 0.3, 0.0, 1.0, GAME + "/M_Bay_BoatGlass"),
    "glass_lit": ("M_Boatd_GlassLit", (0.02, 0.03, 0.05), 0.04, 0.0, 0.0, 0.55, GAME + "/M_Bay_BoatGlass"),
    "hull_glass": ("M_Boatd_HullGlass", (0.008, 0.012, 0.02), 0.05, 0.4, 0.0, 1.0, GAME + "/M_Bay_BoatGlass"),
    "steel": ("M_Boatd_Stainless", (0.62, 0.63, 0.65), 0.18, 1.0, 0.0, 1.0, GAME + "/M_Bay_Steel"),
    "antifoul": ("M_Boatd_Antifoul", (0.012, 0.016, 0.03), 0.55, 0.0, 0.0, 1.0, GAME + "/M_Bay_BoatGlass"),
    "composite": ("M_Boatd_Composite", (0.30, 0.31, 0.32), 0.42, 0.0, 0.0, 1.0, GAME + "/MI_Bay_Concrete"),
    "black": ("M_Boatd_BlackTrim", (0.012, 0.013, 0.014), 0.32, 0.2, 0.0, 1.0, GAME + "/M_Bay_Trim"),
    "fabric": ("M_Boatd_Cushion", (0.52, 0.53, 0.55), 0.80, 0.0, 0.0, 1.0, GAME + "/MI_Bay_ConcreteWhite"),
    "glow": ("M_Boatd_Glow", (1.0, 0.72, 0.42), 0.40, 0.0, 3.5, 1.0, GAME + "/M_Bay_BoatWhite"),
    "salonlight": ("M_Boatd_SalonLight", (1.0, 0.78, 0.50), 0.40, 0.0, 2.6, 1.0, GAME + "/M_Bay_BoatWhite"),
    "nav_red": ("M_Boatd_NavRed", (0.90, 0.02, 0.02), 0.30, 0.0, 8.0, 1.0, GAME + "/M_Bay_BoatWhite"),
    "nav_green": ("M_Boatd_NavGreen", (0.02, 0.85, 0.08), 0.30, 0.0, 8.0, 1.0, GAME + "/M_Bay_BoatWhite"),
    "nav_white": ("M_Boatd_NavWhite", (1.0, 1.0, 0.95), 0.30, 0.0, 6.0, 1.0, GAME + "/M_Bay_BoatWhite"),
    "underwater": ("M_Boatd_Underwater", (0.15, 0.45, 1.0), 0.30, 0.0, 5.0, 1.0, GAME + "/M_Bay_BoatWhite"),
}
STRIPE = {"white": "navy", "grey": "white", "navy": "white"}     # boot stripe colour for each hull colour

# (x, y, yaw deg, length cm), same places as tower_city_bay.py boats()
BOATS = [(7000, 2000, 0, 1300), (7900, 1400, 0, 900), (8800, 2000, 0, 1100),
         (7300, -4500, 0, 1500), (8400, -3800, 0, 800), (9300, -4700, 0, 1000),
         (10500, 6900, 90, 1200), (13000, 3500, 40, 2200), (16500, -2500, 75, 1800), (19000, 11000, 20, 2600)]
COLOURS = ["white", "grey", "white", "navy", "white", "white", "navy", "grey", "white", "white"]
SWIM_PLATFORM = {0, 1, 2, 3}
FLY_MIN = 1800.0             # boats this long or longer get a flybridge and hardtop
RAKE = 25.0                  # box-cabin fallback windscreen rake, degrees (top leans back toward the stern)
FLY_RAKE = 35.0              # flybridge screen rake

LOG = []


def log(msg):
    LOG.append(str(msg))
    print("[boatd] " + str(msg))


# ------------------------------------------------------------------ boat frame
def to_world(x, y, yaw, lx, ly):
    """Boat-local (lx forward, ly to port) to world, for a boat at (x, y) with yaw."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return x + c * lx - s * ly, y + s * lx + c * ly


def xform(wx, wy, z, yaw, sx, sy, sz, pitch=0.0):
    return unreal.Transform(unreal.Vector(wx, wy, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ unit hull shape
HW = 16.5                    # half beam of the unit outline at the deck (33 wide)
TAPER_AT = 70.0              # the bow taper starts 70 units from the transom: the front 30% converges
SHEER = 30.0                 # how far the deck line rises at the bow tip, in unit-hull z
SHEER_FROM = 0.30            # the aft 30% of the deck is level (cockpit), the sheer starts there
Z_WL = 20.0                  # waterline on the unit hull: a fifth of the hull is below the water

# rings of the unit hull, keel to deck: (z, width factor, x of the bow tip, share of the sheer this ring takes).
LEVELS = [
    (0.0, 0.50, 86.0, 0.0),      # 0 keel
    (20.0, 0.86, 92.0, 0.0),     # 1 waterline
    (27.0, 0.875, 93.2, 0.0),    # 2 top of the antifouling
    (30.0, 0.88, 93.7, 0.0),     # 3 bottom of the boot stripe
    (36.0, 0.89, 94.6, 0.0),     # 4 top of the boot stripe
    (68.0, 0.935, 97.6, 0.5),    # 5 mid topsides
    (100.0, 1.0, 100.0, 1.0),    # 6 deck line
]


def outline_half(x):
    """Half width of the unit outline at x (0 transom .. 100 bow tip): parallel sides, then a rounded
    ellipse-shaped taper that ends in a narrow rounded bow."""
    if x <= TAPER_AT:
        return HW
    return HW * math.cos(math.asin(min(1.0, (x - TAPER_AT) / (100.0 - TAPER_AT))))


def half_beam(t, beam):
    """Half the deck beam at t (0 = transom, 1 = bow tip)."""
    return 0.5 * beam * outline_half(100.0 * t) / HW


def sheer_frac(t):
    """0 over the level aft deck, rising smoothly to 1 at the bow tip."""
    return max(0.0, (t - SHEER_FROM) / (1.0 - SHEER_FROM)) ** 2


def _level_at(z, idx):
    """Interpolate LEVELS[idx] at unit height z (0..100)."""
    pts = [(lv[0], lv[idx]) for lv in LEVELS]
    if z <= pts[0][0]:
        return pts[0][1]
    for (z0, v0), (z1, v1) in zip(pts, pts[1:]):
        if z <= z1:
            return v0 + (v1 - v0) * (z - z0) / max(1e-6, z1 - z0)
    return pts[-1][1]


def hull_point(t, h, side=1.0):
    """Point on the unit hull surface: t 0 transom..1 bow tip, h 0 keel..1 deck, side +1 port / -1 starboard."""
    z = 100.0 * h
    x = t * _level_at(z, 2)
    y = side * outline_half(100.0 * t) * _level_at(z, 1)
    return (x, y, z + _level_at(z, 3) * SHEER * sheer_frac(t))


def hull_to_boat(boat, length, beam, hgt, z_keel, t, h, side=1.0, out=0.0):
    """A point on the unit hull surface in the boat's own frame (lx forward, ly to port, world z), pushed out
    sideways by out cm: for parts that must sit exactly on the flared hull (portholes)."""
    ux, uy, uz = hull_point(t, h, side)
    return (-length / 2 + ux * length / 100.0, uy * beam / 33.0 + side * out, z_keel + uz * hgt / 100.0)


def outline_pts():
    """Deck outline of the unit hull as (x, y): 39 points, from the starboard transom corner (0, -HW) forward along
    the starboard side, round the bow tip (index 19) and back along the port side to (0, HW). Point j (0..18) on the
    starboard side mirrors point 38 - j on the port side."""
    back = [10.0 * i for i in range(8)]                                  # 0 .. 70
    angles = [(math.pi / 2) * k / 12 for k in range(1, 12)]              # 11 steps round the bow
    bow = [(TAPER_AT + 30.0 * math.sin(a), HW * math.cos(a)) for a in angles]
    right = [(x, -HW) for x in back] + [(x, -y) for x, y in bow] + [(100.0, 0.0)]
    left = [(x, y) for x, y in reversed(bow)] + [(x, HW) for x in reversed(back)]
    return right + left


OUTLINE = outline_pts()
N_SIDE = 19                  # index of the bow tip in OUTLINE


def ring(k, sheer):
    z, s, tip, f = LEVELS[k]
    return [(x * tip / 100.0, y * s, z + f * sheer * sheer_frac(x / 100.0)) for x, y in OUTLINE]


# ------------------------------------------------------------------ triangle soup for the lofted hull and cabin
class Geo:
    """Collects vertices and triangles. A triangle (a, b, c) faces the way (b - a) x (c - a) points.
    Triangles that share vertices shade smooth across the joint; faces with their own vertices get a hard edge."""

    def __init__(self):
        self.v, self.t = [], []

    def add(self, p):
        self.v.append((float(p[0]), float(p[1]), float(p[2])))
        return len(self.v) - 1

    def poly(self, pts):
        """A flat convex face with its own vertices, as a fan."""
        i = [self.add(p) for p in pts]
        for k in range(1, len(i) - 1):
            self.t.append((i[0], i[k], i[k + 1]))

    def skin(self, rings):
        """An open strip between rings (lowest first, points running stern -> bow -> stern anticlockwise seen from
        above): faces outward, smooth along and across."""
        idx = [[self.add(p) for p in r] for r in rings]
        for i in range(len(rings) - 1):
            for j in range(len(rings[0]) - 1):
                a, b, c, d = idx[i][j], idx[i][j + 1], idx[i + 1][j + 1], idx[i + 1][j]
                self.t.extend([(a, b, c), (a, c, d)])

    def cover(self, pts, up=True):
        """A surface across a mirrored outline (OUTLINE order), in strips from the transom to the bow tip."""
        i = [self.add(p) for p in pts]
        tris = []
        for j in range(N_SIDE - 1):
            r0, r1, l0, l1 = i[j], i[j + 1], i[2 * N_SIDE - j], i[2 * N_SIDE - j - 1]
            tris.extend([(r0, r1, l1), (r0, l1, l0)])
        tris.append((i[N_SIDE - 1], i[N_SIDE], i[N_SIDE + 1]))
        self.t.extend(tris if up else [(a, c, b) for a, b, c in tris])


def transom(g, k0, k1):
    """The flat stern face between rings k0 and k1 (facing aft)."""
    for k in range(k0, k1):
        (z0, s0, _, _), (z1, s1, _, _) = LEVELS[k], LEVELS[k + 1]
        g.poly([(0.0, HW * s0, z0), (0.0, -HW * s0, z0), (0.0, -HW * s1, z1), (0.0, HW * s1, z1)])


def hull_geos(sheer):
    """The four parts of the unit hull: antifouling, boot stripe, topsides (hull colour), deck."""
    bottom, stripe, top, deck = Geo(), Geo(), Geo(), Geo()
    bottom.skin([ring(0, sheer), ring(1, sheer), ring(2, sheer)])
    bottom.cover(ring(0, sheer), up=False)
    transom(bottom, 0, 2)
    stripe.skin([ring(3, sheer), ring(4, sheer)])
    transom(stripe, 3, 4)
    top.skin([ring(2, sheer), ring(3, sheer)])
    top.skin([ring(4, sheer), ring(5, sheer), ring(6, sheer)])
    transom(top, 2, 3)
    transom(top, 4, 6)
    deck.cover(ring(6, sheer), up=True)
    return {"bottom": bottom, "stripe": stripe, "top": top, "deck": deck}


# unit cabin, side view (x, z): back wall, roof, raked windscreen, low trunk front
CAB_FRONT_Z = 42.0           # the windscreen starts this high on the front
CAB_ROOF_X0, CAB_ROOF_X1 = 3.0, 80.0   # the roof runs from x 3 to x 80; the windscreen from (100, 42) to (80, 100)
CAB_LEAN = 4.0               # each side leans in by 4 units from the base to the roof (tumblehome)
GLASS_OUT = 0.8             # glass sits this far proud of the cabin face


def cab_half(z):
    return 50.0 - CAB_LEAN * z / 100.0


def screen_x(z):
    """x of the windscreen face at height z."""
    return 100.0 - (100.0 - CAB_ROOF_X1) * (z - CAB_FRONT_Z) / (100.0 - CAB_FRONT_Z)


def cabin_panes():
    """The three side panes a side, as (back edge x at w0, back edge x at w1, front edge x at w0, front edge x at
    w1), plus the z range w0..w1 they share (unit cabin space)."""
    w0, w1 = 52.0, 90.0
    front = lambda z: screen_x(z) - 6.0  # noqa: E731
    return [(8.0, 8.0, 34.0, 34.0), (37.0, 37.0, 63.0, 63.0), (66.0, 66.0, front(w0), front(w1))], w0, w1


def cabin_geos():
    """The unit cabin shell and its glass (windscreen and three panes a side)."""
    cab, glass = Geo(), Geo()
    prof = [(0.0, 0.0), (100.0, 0.0), (100.0, CAB_FRONT_Z), (CAB_ROOF_X1, 100.0), (CAB_ROOF_X0, 100.0)]
    cab.poly([(x, -cab_half(z), z) for x, z in prof])                        # starboard side
    cab.poly([(x, cab_half(z), z) for x, z in reversed(prof)])               # port side
    h0, h1, hf = cab_half(0.0), cab_half(100.0), cab_half(CAB_FRONT_Z)
    cab.poly([(0.0, h0, 0.0), (0.0, -h0, 0.0), (CAB_ROOF_X0, -h1, 100.0), (CAB_ROOF_X0, h1, 100.0)])       # back
    cab.poly([(CAB_ROOF_X0, -h1, 100.0), (CAB_ROOF_X1, -h1, 100.0), (CAB_ROOF_X1, h1, 100.0),
              (CAB_ROOF_X0, h1, 100.0)])
    cab.poly([(100.0, -hf, CAB_FRONT_Z), (100.0, hf, CAB_FRONT_Z), (CAB_ROOF_X1, h1, 100.0),
              (CAB_ROOF_X1, -h1, 100.0)])
    cab.poly([(100.0, -h0, 0.0), (100.0, h0, 0.0), (100.0, hf, CAB_FRONT_Z), (100.0, -hf, CAB_FRONT_Z)])

    # windscreen glass: the middle of the raked face, pushed out along the face normal
    run, rise = 100.0 - CAB_ROOF_X1, 100.0 - CAB_FRONT_Z
    ln = math.hypot(run, rise)
    nx, nz = rise / ln, run / ln
    z0, z1 = CAB_FRONT_Z + 0.12 * rise, CAB_FRONT_Z + 0.90 * rise
    p0 = (screen_x(z0) + GLASS_OUT * nx, z0 + GLASS_OUT * nz)
    p1 = (screen_x(z1) + GLASS_OUT * nx, z1 + GLASS_OUT * nz)
    y0, y1 = cab_half(z0) - 3.0, cab_half(z1) - 3.0
    glass.poly([(p0[0], -y0, p0[1]), (p0[0], y0, p0[1]), (p1[0], y1, p1[1]), (p1[0], -y1, p1[1])])
    # side windows: three panes a side, the front pane raked with the windscreen
    panes, w0, w1 = cabin_panes()
    for xa0, xa1, xb0, xb1 in panes:                 # back edge x at w0 / w1, front edge x at w0 / w1
        ya, yb = cab_half(w0) + GLASS_OUT, cab_half(w1) + GLASS_OUT
        glass.poly([(xa0, -ya, w0), (xb0, -ya, w0), (xb1, -yb, w1), (xa1, -yb, w1)])
        glass.poly([(xa1, yb, w1), (xb1, yb, w1), (xb0, ya, w0), (xa0, ya, w0)])
    # aft salon doors on the back wall (the cockpit side)
    glass.poly([(0.9, 40.0, 8.0), (0.9, -40.0, 8.0), (0.9, -37.0, 82.0), (0.9, 37.0, 82.0)])
    return {"cabin": cab, "cabglass": glass}


MESH_NAMES = {"bottom": "SM_Boatd_HullBottom", "stripe": "SM_Boatd_HullStripe", "top": "SM_Boatd_HullTopsides",
              "deck": "SM_Boatd_HullDeck", "cabin": "SM_Boatd_Cabin", "cabglass": "SM_Boatd_CabinGlass"}


# ------------------------------------------------------------------ closed parts (the bay lamps' recipe)
def _vsub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _norm(a):
    ln = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]) or 1.0
    return (a[0] / ln, a[1] / ln, a[2] / ln)


class Part:
    """One closed surface: verts, uvs (world-scaled, 1 tile per metre), triangles."""

    def __init__(self):
        self.v, self.uv, self.t = [], [], []

    def outward(self):
        """Turn every triangle round if the closed surface's signed volume is negative."""
        vol = 0.0
        for a, b, c in self.t:
            pa, pb, pc = self.v[a], self.v[b], self.v[c]
            vol += (pa[0] * (pb[1] * pc[2] - pb[2] * pc[1]) - pa[1] * (pb[0] * pc[2] - pb[2] * pc[0])
                    + pa[2] * (pb[0] * pc[1] - pb[1] * pc[0]))
        if vol < 0.0:
            self.t = [(a, c, b) for a, b, c in self.t]
        return self


def _fix_each_face(p, centre):
    """Chamfer-box faces are built in mixed order: turn each triangle away from the box centre."""
    t2 = []
    for a, b, c in p.t:
        pa, pb, pc = p.v[a], p.v[b], p.v[c]
        n = _cross(_vsub(pb, pa), _vsub(pc, pa))
        m = ((pa[0] + pb[0] + pc[0]) / 3.0 - centre[0], (pa[1] + pb[1] + pc[1]) / 3.0 - centre[1],
             (pa[2] + pb[2] + pc[2]) / 3.0 - centre[2])
        t2.append((a, b, c) if n[0] * m[0] + n[1] * m[1] + n[2] * m[2] >= 0.0 else (a, c, b))
    p.t = t2
    return p


def cb_part(sx, sy, sz, e, cx=0.0, cy=0.0, cz=0.0):
    """A box sx x sy x sz centred on (cx, cy, cz), every edge chamfered by e: hard edges that catch a thin line
    of light instead of a razor-sharp engine cube edge."""
    p = Part()
    a, b, c = sx / 2.0, sy / 2.0, sz / 2.0
    A, B, C = a - e, b - e, c - e

    def poly(ps):
        i = len(p.v)
        n = _norm(_cross(_vsub(ps[1], ps[0]), _vsub(ps[2], ps[0])))
        for q in ps:
            p.v.append((q[0] + cx, q[1] + cy, q[2] + cz))
            ax = max(range(3), key=lambda k: abs(n[k]))
            u, w = [q[k] for k in range(3) if k != ax]
            p.uv.append((u / 100.0, w / 100.0))
        for k in range(1, len(ps) - 1):
            p.t.append((i, i + k, i + k + 1))

    for s in (-1.0, 1.0):
        poly([(s * a, -B, -C), (s * a, B, -C), (s * a, B, C), (s * a, -B, C)])
        poly([(-A, s * b, -C), (A, s * b, -C), (A, s * b, C), (-A, s * b, C)])
        poly([(-A, -B, s * c), (A, -B, s * c), (A, B, s * c), (-A, B, s * c)])
    for s1 in (-1.0, 1.0):
        for s2 in (-1.0, 1.0):
            poly([(s1 * a, s2 * B, -C), (s1 * A, s2 * b, -C), (s1 * A, s2 * b, C), (s1 * a, s2 * B, C)])
            poly([(s1 * a, -B, s2 * C), (s1 * A, -B, s2 * c), (s1 * A, B, s2 * c), (s1 * a, B, s2 * C)])
            poly([(-A, s1 * b, s2 * C), (-A, s1 * B, s2 * c), (A, s1 * B, s2 * c), (A, s1 * b, s2 * C)])
    for s1 in (-1.0, 1.0):
        for s2 in (-1.0, 1.0):
            for s3 in (-1.0, 1.0):
                poly([(s1 * a, s2 * B, s3 * C), (s1 * A, s2 * b, s3 * C), (s1 * A, s2 * B, s3 * c)])
    return _fix_each_face(p, (cx, cy, cz))


def lathe_part(rings, sides=20, cx=0.0, cy=0.0, cz=0.0):
    """A turned body round the z axis through (cx, cy): rings [(z, r)] bottom to top, flat caps at both ends."""
    p = Part()
    s_acc = [0.0]
    for i in range(1, len(rings)):
        s_acc.append(s_acc[-1] + math.hypot(rings[i][0] - rings[i - 1][0], rings[i][1] - rings[i - 1][1]))
    for i, (z, r) in enumerate(rings):
        for j in range(sides + 1):
            a = 2.0 * math.pi * (j % sides) / sides
            p.v.append((cx + r * math.cos(a), cy + r * math.sin(a), cz + z))
            p.uv.append((j / float(sides) * 2.0 * math.pi * r / 100.0, s_acc[i] / 100.0))
    w = sides + 1
    for i in range(len(rings) - 1):
        for j in range(sides):
            a, b = i * w + j, i * w + j + 1
            p.t.append((a, b, b + w))
            p.t.append((a, b + w, a + w))
    for end, (z, r) in ((0, rings[0]), (1, rings[-1])):
        if r <= 0.05:               # a ring at the axis: a cap would be a fan of zero-area triangles
            continue
        c = len(p.v)
        p.v.append((cx, cy, cz + z))
        p.uv.append((0.0, 0.0))
        ring0 = 0 if end == 0 else (len(rings) - 1) * w
        for j in range(sides):
            a, b = ring0 + j, ring0 + j + 1
            p.t.append((c, b, a) if end == 0 else (c, a, b))
    return p.outward()


def lathe_x(rings, sides=12):
    """A turned body along the x axis: rings [(x, r)] from the back to the front, flat caps at both ends."""
    p = Part()
    w = sides + 1
    for x, r in rings:
        for j in range(sides + 1):
            a = 2.0 * math.pi * (j % sides) / sides
            p.v.append((x, r * math.cos(a), r * math.sin(a)))
            p.uv.append((0.0, 0.0))
    for i in range(len(rings) - 1):
        for j in range(sides):
            a, b = i * w + j, i * w + j + 1
            p.t.append((a, b, b + w))
            p.t.append((a, b + w, a + w))
    for end, ring0 in ((0, 0), (1, len(rings) - 1)):
        c = len(p.v)
        p.v.append((rings[ring0][0], 0.0, 0.0))
        p.uv.append((0.0, 0.0))
        for j in range(sides):
            a, b = ring0 * w + j, ring0 * w + j + 1
            p.t.append((c, b, a) if end == 0 else (c, a, b))
    return p.outward()


def tube_part(pts, r, sides=12):
    """A round tube of radius r along the polyline pts, capped at both ends. Frames are carried by parallel
    transport, so the tube never twists (city_furniture's recipe)."""
    p = Part()
    n = len(pts)
    tans = []
    for i in range(n):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, n - 1)]
        tans.append(_norm(_vsub(b, a)))
    up = (0.0, 0.0, 1.0) if abs(tans[0][2]) < 0.9 else (1.0, 0.0, 0.0)
    nrm = _norm(_cross(up, tans[0]))
    s_acc = 0.0
    for i in range(n):
        t = tans[i]
        if i > 0:
            s_acc += math.dist(pts[i], pts[i - 1])
            d = nrm[0] * t[0] + nrm[1] * t[1] + nrm[2] * t[2]
            nrm = _norm((nrm[0] - d * t[0], nrm[1] - d * t[1], nrm[2] - d * t[2]))
        bi = _cross(t, nrm)
        for j in range(sides + 1):
            a = 2.0 * math.pi * (j % sides) / sides
            ca, sa = math.cos(a), math.sin(a)
            p.v.append((pts[i][0] + r * (ca * nrm[0] + sa * bi[0]),
                        pts[i][1] + r * (ca * nrm[1] + sa * bi[1]),
                        pts[i][2] + r * (ca * nrm[2] + sa * bi[2])))
            p.uv.append((j / float(sides) * 2.0 * math.pi * r / 100.0, s_acc / 100.0))
    w = sides + 1
    for i in range(n - 1):
        for j in range(sides):
            a, b = i * w + j, i * w + j + 1
            p.t.append((a, b, b + w))
            p.t.append((a, b + w, a + w))
    for end in (0, 1):
        c = len(p.v)
        p.v.append(pts[0] if end == 0 else pts[-1])
        p.uv.append((0.0, 0.0))
        ring0 = 0 if end == 0 else (n - 1) * w
        for j in range(sides):
            a, b = ring0 + j, ring0 + j + 1
            p.t.append((c, b, a) if end == 0 else (c, a, b))
    return p.outward()


def sphere_part(r, seg=10, rings=6):
    """A uv sphere of radius r with proper pole fans (no degenerate triangles)."""
    p = Part()
    top = len(p.v)
    p.v.append((0.0, 0.0, r))
    p.uv.append((0.0, 0.0))
    bottom = len(p.v)
    p.v.append((0.0, 0.0, -r))
    p.uv.append((0.0, 0.0))
    start = len(p.v)
    for i in range(1, rings):
        phi = math.pi * i / rings
        z, rr = r * math.cos(phi), r * math.sin(phi)
        for j in range(seg):
            a = 2.0 * math.pi * j / seg
            p.v.append((rr * math.cos(a), rr * math.sin(a), z))
            p.uv.append((0.0, 0.0))
    for j in range(seg):
        p.t.append((top, start + j, start + (j + 1) % seg))
    for i in range(rings - 2):
        for j in range(seg):
            a = start + i * seg + j
            b = start + i * seg + (j + 1) % seg
            c = start + (i + 1) * seg + (j + 1) % seg
            d = start + (i + 1) * seg + j
            p.t.extend([(a, b, c), (a, c, d)])
    last = start + (rings - 2) * seg
    for j in range(seg):
        p.t.append((bottom, last + (j + 1) % seg, last + j))
    return p.outward()


def torus_part(R, r, seg=20, sides=8):
    """A torus in the yz plane (a wheel rim facing +x)."""
    p = Part()
    for i in range(seg):
        a = 2.0 * math.pi * i / seg
        ca, sa = math.cos(a), math.sin(a)
        for j in range(sides):
            b = 2.0 * math.pi * j / sides
            rr = R + r * math.cos(b)
            p.v.append((r * math.sin(b), rr * ca, rr * sa))
            p.uv.append((0.0, 0.0))
    for i in range(seg):
        for j in range(sides):
            a = i * sides + j
            b = i * sides + (j + 1) % sides
            c = ((i + 1) % seg) * sides + (j + 1) % sides
            d = ((i + 1) % seg) * sides + j
            p.t.extend([(a, b, c), (a, c, d)])
    return p.outward()


def quad_part(pts):
    """One flat quad with its own vertices (glow panels, window backs)."""
    p = Part()
    for q in pts:
        p.v.append(q)
        p.uv.append((0.0, 0.0))
    p.t.extend([(0, 1, 2), (0, 2, 3)])
    return p


# ------------------------------------------------------------------ mesh assets
def build_mesh(name, geo, flip):
    """A static mesh asset in ASSETS from a Geo (one material slot; the material is set on the component)."""
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError("could not create " + path)
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(geo.v))
    d.reserve_new_vertex_instances(len(geo.v))
    d.reserve_new_triangles(len(geo.t))
    vi = []
    for x, y, z in geo.v:
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(0.0, 0.0), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "boatd")
    for a, b, c in geo.t:
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if flip else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    # one material slot per section/group (stand-in material: the components carry the real ones as
    # overrides). Without slots Map Check warns 'More overridden materials' on every actor using the mesh.
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def build_part_mesh(name, parts):
    """A static mesh asset in ASSETS from closed Part surfaces (the bay lamps' recipe, same mesh-description path
    as build_mesh and the same FLIP winding). One section, one stand-in material slot."""
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError("could not create " + path)
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    nv = sum(len(q.v) for q in parts)
    d.reserve_new_vertices(nv)
    d.reserve_new_vertex_instances(nv)
    d.reserve_new_triangles(sum(len(q.t) for q in parts))
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "boatd")
    for q in parts:
        vi = []
        for (x, y, z), (u, v) in zip(q.v, q.uv):
            vid = d.create_vertex()
            d.set_vertex_position(vid, unreal.Vector(x, y, z))
            ins = d.create_vertex_instance(vid)
            d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
            vi.append(ins)
        for a, b, c in q.t:
            d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    for _ in range(max(sm.get_num_sections(0), 1) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def facing(mesh, top_only):
    """(winding sign of the triangles seen from above, mean normal z) of a built mesh. top_only: just the triangles
    in the top 0.01 of the mesh (for the engine cube)."""
    res = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(mesh, 0, 0)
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


def loft_meshes():
    """Build the six unit meshes, check which way the deck faces against the engine cube and rebuild flipped if it
    faces down. Returns the mesh dict for build_boat."""
    geos = hull_geos(SHEER)
    geos.update(cabin_geos())
    flip = True                                    # what tower_city_bay.py found right for this build path
    built = {k: build_mesh(MESH_NAMES[k], g, flip) for k, g in geos.items()}
    try:
        want, _ = facing(unreal.load_asset(CUBE), True)
        got, nz = facing(built["deck"], False)
        if got != want:
            flip = not flip
            built = {k: build_mesh(MESH_NAMES[k], g, flip) for k, g in geos.items()}
            got, nz = facing(built["deck"], False)
            log(f"deck faced down: rebuilt every mesh with the winding flipped (flip={flip})")
        log(f"winding check: deck {'matches' if got == want else 'DOES NOT MATCH'} the engine cube, "
            f"mean deck normal z {nz:.2f} (want close to +1)")
        if nz < 0.5:
            log("WARNING: the deck normals do not point up; the hull may shade wrong")
    except Exception:  # noqa: BLE001
        log("winding check skipped (could not read the mesh back), kept flip=True:\n" + traceback.format_exc())
    for k, g in geos.items():
        log(f"made {ASSETS}/{MESH_NAMES[k]}: {len(g.v)} vertices, {len(g.t)} triangles")
    built.update({"mode": "loft", "sheer": SHEER, "lift": 0.0})
    return built


def gs_mesh(name, slices):
    """Fallback: stacked GeometryScript extrude slices (z0, z1, width factor, bow tip x) as one static mesh."""
    path = f"{ASSETS}/{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        sm = unreal.load_asset(path)
        if isinstance(sm, unreal.StaticMesh):
            return sm
    dm = unreal.DynamicMesh()
    for z0, z1, s, tip in slices:
        poly = [unreal.Vector2D(x * tip / 100.0, y * s) for x, y in OUTLINE]
        unreal.GeometryScript_Primitives.append_simple_extrude_polygon(
            dm, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(location=unreal.Vector(0.0, 0.0, z0)),
            poly, z1 - z0, 0, True)
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    res = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, opts)
    sm = res[0] if isinstance(res, (tuple, list)) else res
    if not isinstance(sm, unreal.StaticMesh):
        raise RuntimeError("could not create " + path)
    return sm


def slice_meshes():
    """Fallback hull: flare in five steps, antifouling, boot stripe, a white deck 0.3 units proud. No sheer, and the
    cabin is built from boxes."""
    built = {
        "bottom": gs_mesh("SM_Boatd_HullBottom_GS", [(0.0, 27.0, 0.80, 90.0)]),
        "stripe": gs_mesh("SM_Boatd_HullStripe_GS", [(30.0, 36.0, 0.885, 94.0)]),
        "top": gs_mesh("SM_Boatd_HullTopsides_GS", [(27.0, 30.0, 0.877, 93.4), (36.0, 52.0, 0.90, 95.5),
                                                    (52.0, 68.0, 0.925, 97.0), (68.0, 84.0, 0.955, 98.5),
                                                    (84.0, 100.0, 1.0, 100.0)]),
        "deck": gs_mesh("SM_Boatd_HullDeck_GS", [(99.3, 100.3, 0.985, 98.5)]),
        "cabin": None, "cabglass": None, "mode": "slices", "sheer": 0.0, "lift": 0.3,
    }
    log("made the four _GS hull meshes from stacked extrude slices")
    return built


def hull_band(t0, t1, h0, h1, side, steps=8, offset=0.7):
    """A curved patch on the hull surface (unit hull space), offset outward, as a quad strip."""
    p = Part()
    rows = []
    for h in (h0, h1):
        row = []
        for k in range(steps + 1):
            t = t0 + (t1 - t0) * k / steps
            x, y, z = hull_point(t, h, side)
            row.append((x, y + side * offset, z))
        rows.append(row)
    if side > 0:
        rows.reverse()
    for r0, r1 in zip(rows, rows[1:]):
        for j in range(steps):
            i = len(p.v)
            for q in (r0[j], r0[j + 1], r1[j + 1], r1[j]):
                p.v.append(q)
                p.uv.append((0.0, 0.0))
            p.t.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])
    return p


def salon_parts():
    """Warm lit panels just behind the cabin glass (between the cabin wall and the glass), one per pane and for
    the windscreen: the salon showing through the lit glass."""
    parts = []
    panes, w0, w1 = cabin_panes()
    for xa0, xa1, xb0, xb1 in panes:
        for side in (-1, 1):
            ya = side * (cab_half(w0) + 0.30)
            yb = side * (cab_half(w1) + 0.30)
            m = 1.8
            parts.append(quad_part([(xa0 + m, ya, w0 + m), (xb0 - 2 * m, ya, w0 + m),
                                    (xb1 - 2 * m, yb, w1 - m), (xa1 + m, yb, w1 - m)]))
    run, rise = 100.0 - CAB_ROOF_X1, 100.0 - CAB_FRONT_Z
    ln = math.hypot(run, rise)
    nx, nz = rise / ln, run / ln
    z0, z1 = CAB_FRONT_Z + 0.16 * rise, CAB_FRONT_Z + 0.86 * rise
    p0 = (screen_x(z0) + 0.30 * nx, z0 + 0.30 * nz)
    p1 = (screen_x(z1) + 0.30 * nx, z1 + 0.30 * nz)
    y0, y1 = cab_half(z0) - 4.0, cab_half(z1) - 4.0
    parts.append(quad_part([(p0[0], -y0, p0[1]), (p0[0], y0, p0[1]), (p1[0], y1, p1[1]), (p1[0], -y1, p1[1])]))
    # the aft salon doors
    parts.append(quad_part([(0.45, 36.0, 10.0), (0.45, -36.0, 10.0), (0.45, -34.0, 80.0), (0.45, 34.0, 80.0)]))
    return parts


def cabin_trim_parts():
    """Black frames round every cabin pane and the windscreen, and two wipers on the windscreen (unit cabin space)."""
    parts = []
    panes, w0, w1 = cabin_panes()
    ya, yb = cab_half(w0) + GLASS_OUT, cab_half(w1) + GLASS_OUT
    for xa0, xa1, xb0, xb1 in panes:
        for side in (-1, 1):
            y0, y1 = side * ya, side * yb
            pts = [(xa0, y0, w0), (xb0, y0, w0), (xb1, y1, w1), (xa1, y1, w1)]
            for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)):
                parts.append(tube_part([pts[i], pts[j]], 0.45, 6))
    run, rise = 100.0 - CAB_ROOF_X1, 100.0 - CAB_FRONT_Z
    ln = math.hypot(run, rise)
    nx, nz = rise / ln, run / ln
    z0, z1 = CAB_FRONT_Z + 0.12 * rise, CAB_FRONT_Z + 0.90 * rise
    p0 = (screen_x(z0) + GLASS_OUT * nx, z0 + GLASS_OUT * nz)
    p1 = (screen_x(z1) + GLASS_OUT * nx, z1 + GLASS_OUT * nz)
    y0, y1 = cab_half(z0) - 3.0, cab_half(z1) - 3.0
    for a, b in (((p0[0], -y0, p0[1]), (p0[0], y0, p0[1])), ((p0[0], y0, p0[1]), (p1[0], y1, p1[1])),
                 ((p1[0], y1, p1[1]), (p1[0], -y1, p1[1])), ((p1[0], -y1, p1[1]), (p0[0], -y0, p0[1]))):
        parts.append(tube_part([a, b], 0.45, 6))
    for sgn in (-1, 1):
        a = (p0[0] + 1.2, sgn * 0.50 * y0, p0[1] + 1.5)
        b = (p1[0] + 0.8, sgn * 0.72 * y1, p1[1] - 3.0)
        parts.append(tube_part([a, b], 0.30, 5))
    # aft salon door frame and its centre mullion
    for a, b in (((0.9, -40.0, 8.0), (0.9, 40.0, 8.0)), ((0.9, -37.0, 82.0), (0.9, 37.0, 82.0)),
                 ((0.9, -40.0, 8.0), (0.9, -37.0, 82.0)), ((0.9, 40.0, 8.0), (0.9, 37.0, 82.0)),
                 ((0.9, 0.0, 8.0), (0.9, 0.0, 82.0))):
        parts.append(tube_part([a, b], 0.45, 6))
    return parts


def make_detail_meshes():
    """Every detail mesh, built once in /Game/Bay/BoatsDetail and instanced on the boats."""
    m = {}
    # round rail tube: unit length along +x, unit radius
    m["tube"] = build_part_mesh("SM_Boatd_Tube", [tube_part([(0.0, 0.0, 0.0), (100.0, 0.0, 0.0)], 1.0, 10)])
    # tapered stanchion: unit height along +z, unit radius at the base
    m["post"] = build_part_mesh("SM_Boatd_Post", [lathe_part(
        [(0.0, 1.0), (1.5, 1.0), (6.0, 0.95), (50.0, 0.82), (96.0, 0.72), (100.0, 0.68)], 10)])
    # rounded slab, 100 x 100 in plan, 10 thick
    m["slab"] = build_part_mesh("SM_Boatd_Slab", [cb_part(100.0, 100.0, 10.0, 2.2)])
    # horn cleat: base plate, two posts, a bar with turned-down horns
    m["cleat"] = build_part_mesh("SM_Boatd_Cleat", [
        cb_part(70.0, 16.0, 3.0, 0.7, 0.0, 0.0, 1.5),
        cb_part(9.0, 9.0, 13.0, 0.8, -22.0, 0.0, 9.0),
        cb_part(9.0, 9.0, 13.0, 0.8, 22.0, 0.0, 9.0),
        tube_part([(-30.0, 0.0, 16.0), (-22.0, 0.0, 17.5), (0.0, 0.0, 18.0), (22.0, 0.0, 17.5),
                   (30.0, 0.0, 16.0)], 3.0, 8),
    ])
    # fender: capsule along +z, unit height, unit radius
    m["fender"] = build_part_mesh("SM_Boatd_Fender", [lathe_part(
        [(0.0, 0.30), (3.0, 0.72), (8.0, 0.96), (15.0, 1.0), (85.0, 1.0), (92.0, 0.96), (97.0, 0.72),
         (100.0, 0.30)], 10)])
    # radar dome: plinth and a shallow dome, 100 across
    m["dome"] = build_part_mesh("SM_Boatd_Dome", [
        lathe_part([(0.0, 44.0), (0.0, 50.0), (4.0, 50.0), (8.0, 46.0)], 18),
        lathe_part([(8.0, 46.0), (14.0, 45.0), (20.0, 41.0), (26.0, 35.0), (31.0, 27.0), (34.0, 17.0),
                    (35.5, 8.0), (36.0, 0.0)], 18),
    ])
    # whip antenna: base and a tapered whip, unit height
    m["antenna"] = build_part_mesh("SM_Boatd_Antenna", [
        lathe_part([(0.0, 3.0), (4.0, 3.0), (5.0, 2.2), (6.0, 1.4)], 8),
        lathe_part([(6.0, 1.2), (40.0, 0.9), (75.0, 0.55), (100.0, 0.25)], 6),
    ])
    # horn: a trumpet along +x
    m["horn"] = build_part_mesh("SM_Boatd_Horn", [lathe_x(
        [(0.0, 2.5), (6.0, 3.0), (40.0, 4.0), (75.0, 6.0), (95.0, 9.0), (100.0, 10.0)], 10)])
    # small lens (bulb) and flat disc (light panels)
    m["lens"] = build_part_mesh("SM_Boatd_Lens", [sphere_part(50.0, 10, 5)])
    m["disc"] = build_part_mesh("SM_Boatd_Disc", [lathe_part([(0.0, 50.0), (2.0, 50.0)], 14)])
    # helm wheel: rim, three spokes, hub, in the yz plane facing +x
    wheel = [torus_part(50.0, 4.0, 20, 6)]
    for ang in (90.0, 210.0, 330.0):
        a = math.radians(ang)
        wheel.append(tube_part([(0.0, 0.0, 0.0), (0.0, 46.0 * math.cos(a), 46.0 * math.sin(a))], 2.4, 6))
    wheel.append(lathe_x([(-7.0, 12.0), (7.0, 12.0)], 10))
    m["wheel"] = build_part_mesh("SM_Boatd_Wheel", wheel)
    # swim ladder: two rails and four steps, unit height, 40 wide
    lad = [tube_part([(0.0, -20.0, 0.0), (0.0, -20.0, 100.0)], 1.5, 6),
           tube_part([(0.0, 20.0, 0.0), (0.0, 20.0, 100.0)], 1.5, 6)]
    for z in (10.0, 36.0, 62.0, 88.0):
        lad.append(tube_part([(0.0, -20.0, z), (0.0, 20.0, z)], 1.2, 6))
    m["ladder"] = build_part_mesh("SM_Boatd_Ladder", lad)
    # anchor: shank, stock, two flukes, ring, unit height
    anchor = [cb_part(6.0, 6.0, 62.0, 1.5, 0.0, 0.0, 40.0),
              tube_part([(0.0, -32.0, 72.0), (0.0, 32.0, 72.0)], 2.5, 6),
              cb_part(5.0, 26.0, 5.0, 1.2, 0.0, 0.0, 90.0),
              quad_part([(-30.0, 0.0, 10.0), (0.0, 0.0, 34.0), (0.0, 0.0, 4.0), (-20.0, 0.0, 0.0)]),
              quad_part([(30.0, 0.0, 10.0), (20.0, 0.0, 0.0), (0.0, 0.0, 4.0), (0.0, 0.0, 34.0)])]
    m["anchor"] = build_part_mesh("SM_Boatd_Anchor", anchor)
    # window frames and wipers in unit cabin space
    m["cabintrim"] = build_part_mesh("SM_Boatd_CabinTrim", cabin_trim_parts())
    # warm lit panels behind the glass
    m["salon"] = build_part_mesh("SM_Boatd_Salon", salon_parts())
    # hull glazing and rub rail follow the hull surface
    glaz, rub = [], []
    for side in (-1, 1):
        glaz.append(hull_band(0.20, 0.40, 0.58, 0.68, side, offset=0.05))
        glaz.append(hull_band(0.48, 0.66, 0.58, 0.68, side, offset=0.05))
        rub.append(hull_band(0.0, 1.0, 0.90, 0.93, side, steps=24, offset=0.06))
        rub.append(hull_band(0.0, 1.0, 0.31, 0.33, side, steps=24, offset=0.04))
    m["hullglass"] = build_part_mesh("SM_Boatd_HullGlazing", glaz)
    m["rubrail"] = build_part_mesh("SM_Boatd_RubRail", rub)
    log("detail meshes: " + ", ".join(sorted(m)))
    return m


# ------------------------------------------------------------------ materials
def flat_material(name, rgb, rough, metal, glow=0.0, opacity=1.0):
    """A plain material in ASSETS: base colour, roughness, metallic, an optional emissive and opacity.
    Rebuilt on every run. Two sided, so a face that ends up wound the wrong way still draws."""
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    else:
        mel.delete_all_material_expressions(m)
    if m is None:
        raise RuntimeError("could not create material " + path)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    for row, (value, prop) in enumerate(((rough, MP.MP_ROUGHNESS), (metal, MP.MP_METALLIC))):
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200 + 100 * row)
        e.set_editor_property("r", float(value))
        mel.connect_material_property(e, "", prop)
    if glow > 0.0:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 400)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * glow, rgb[1] * glow, rgb[2] * glow, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    if opacity < 1.0:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 600)
        e.set_editor_property("r", float(opacity))
        mel.connect_material_property(e, "", MP.MP_OPACITY)
    try:
        m.set_editor_property("two_sided", True)
    except Exception:  # noqa: BLE001
        log(f"{name}: could not set two_sided (not needed if the winding check passes)")
    mel.recompile_material(m)
    return m


def make_materials():
    mats = {}
    for key, (name, rgb, rough, metal, glow, opacity, fallback) in MAT_SPECS.items():
        try:
            mats[key] = flat_material(name, rgb, rough, metal, glow, opacity)
            log(f"material {ASSETS}/{name}: colour {rgb}, roughness {rough}, metallic {metal}"
                + (f", glow {glow}" if glow else "") + (f", opacity {opacity}" if opacity < 1.0 else ""))
        except Exception:  # noqa: BLE001
            log(f"could not make {name}, using {fallback}:\n" + traceback.format_exc())
            mats[key] = unreal.load_asset(fallback) if fallback else None
        if mats[key] is None:
            raise RuntimeError(f"no material for {key}: neither {name} nor {fallback}")
    return mats


# ------------------------------------------------------------------ instancing
class Parts:
    """Queues instances by part, material, mesh and shadow flag, then turns each queue into one ISM actor."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        qk = (key, mat.get_name() if mat is not None else "", mesh if isinstance(mesh, str) else mesh.get_name(),
              shadow)
        self.q.setdefault(qk, (mesh, mat, [], shadow))[2].append(t)

    def flush(self):
        counts = {}
        names = {}
        for qk in self.q:
            names.setdefault(qk[0], []).append(qk)
        used = {}
        for qk, (mesh, mat, ts, shadow) in self.q.items():
            key = qk[0] if len(names[qk[0]]) == 1 else f"{qk[0]}_{qk[1]}"
            n = used.get(key, 0)
            used[key] = n + 1
            if n:
                key = f"{key}_{n}"                 # never two actors with the same label
            ism_actor(f"{PREFIX}_{key}", mesh, mat, ts, shadow)
            counts[key] = counts.get(key, 0) + len(ts)
        self.q = {}
        return counts


_sds = [None]


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent). mesh: asset or path."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                             new_class=unreal.InstancedStaticMeshComponent,
                                                             blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(),
                                                                  unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


# ------------------------------------------------------------------ boat parts
def lpart(P, key, mesh, mat, boat, lx, ly, z, sx, sy, sz, pitch=0.0, roll=0.0, dyaw=0.0, shadow=True):
    """One detail mesh instance in the boat's frame: position (lx, ly, z), scale, extra pitch/roll/yaw."""
    wx, wy = to_world(boat[0], boat[1], boat[2], lx, ly)
    P.add(key, mesh, mat, unreal.Transform(unreal.Vector(wx, wy, z),
                                          unreal.Rotator(roll=roll, pitch=pitch, yaw=boat[2] + dyaw),
                                          unreal.Vector(sx, sy, sz)), shadow)


def lbox(P, key, mat, boat, lx0, lx1, ly0, ly1, z0, z1):
    """An axis-aligned box in the boat's frame, placed and turned with the boat (fallback cabin only)."""
    x, y, yaw = boat
    cx, cy = to_world(x, y, yaw, (lx0 + lx1) / 2, (ly0 + ly1) / 2)
    P.add(key, CUBE, mat, xform(cx, cy, (z0 + z1) / 2, yaw, abs(lx1 - lx0) / 100, abs(ly1 - ly0) / 100,
                               abs(z1 - z0) / 100))


def lslab_at(P, key, mat, boat, lx, ly, z, w, d, h, pitch=0.0, shadow=True):
    """A rounded slab: w along the boat, d across it, h thick, centred on (lx, ly, z)."""
    lpart(P, key, D["slab"], mat, boat, lx, ly, z, w / 100.0, d / 100.0, h / 10.0, pitch=pitch, shadow=shadow)


def lslab(P, key, mat, boat, lx, ly, z0, z1, w, d, shadow=True):
    lslab_at(P, key, mat, boat, lx, ly, (z0 + z1) / 2, w, d, z1 - z0, shadow=shadow)


def ltube(P, key, mat, boat, a, b, r, shadow=True):
    """A round tube from boat-local point a to b (each (lx, ly, z))."""
    (lx0, ly0, z0), (lx1, ly1, z1) = a, b
    wx, wy = to_world(boat[0], boat[1], boat[2], lx0, ly0)
    run, rise = math.hypot(lx1 - lx0, ly1 - ly0), z1 - z0
    ln = math.hypot(run, rise)
    yaw = boat[2] + math.degrees(math.atan2(ly1 - ly0, lx1 - lx0))
    pitch = math.degrees(math.atan2(rise, run))
    P.add(key, D["tube"], mat, unreal.Transform(unreal.Vector(wx, wy, z0),
                                               unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw),
                                               unreal.Vector((ln + 0.5) / 100.0, r, r)), shadow)


def lpost(P, key, mat, boat, lx, ly, z0, z1, r, shadow=True):
    """A tapered round post standing from z0 to z1 at a boat-local point."""
    wx, wy = to_world(boat[0], boat[1], boat[2], lx, ly)
    P.add(key, D["post"], mat, unreal.Transform(unreal.Vector(wx, wy, z0), unreal.Rotator(roll=0.0, pitch=0.0,
                                                                                        yaw=0.0),
                                               unreal.Vector(r, r, (z1 - z0) / 100.0)), shadow)


def ldisc(P, key, mat, boat, lx, ly, z, d, pitch=0.0, dyaw=0.0, roll=0.0, shadow=True):
    """A flat disc facing +z (or turned by pitch/roll/dyaw), d across and 2 units thick, its base face at z."""
    lpart(P, key, D["disc"], mat, boat, lx, ly, z, d / 100.0, d / 100.0, 1.0, pitch=pitch, roll=roll, dyaw=dyaw,
          shadow=shadow)


def llens(P, key, mat, boat, lx, ly, z, d, shadow=False):
    """A small round lens, d across."""
    lpart(P, key, D["lens"], mat, boat, lx, ly, z, d / 100.0, d / 100.0, d / 100.0, shadow=shadow)


def lcleat(P, key, mat, boat, lx, ly, z, s):
    lpart(P, key, D["cleat"], mat, boat, lx, ly, z, s, s, s)


def lfender(P, key, mat, boat, lx, ly, z_bottom, r, h):
    lpart(P, key, D["fender"], mat, boat, lx, ly, z_bottom, r, r, h / 100.0)


def lladder(P, key, mat, boat, lx, ly, z_top, h):
    lpart(P, key, D["ladder"], mat, boat, lx, ly, z_top - h, 0.6, 1.0, h / 100.0)


def panel(P, key, mat, boat, cx, cz, thick, width, length, pitch):
    """A flat panel standing in the boat's frame: centre at local x cx and world z cz, thin in x, `length` tall,
    tilted by pitch (positive pitch on a +x facing actor tilts its front up, so the top leans back)."""
    x, y, yaw = boat
    wx, wy = to_world(x, y, yaw, cx, 0.0)
    P.add(key, CUBE, mat, xform(wx, wy, cz, yaw, thick / 100, width / 100, length / 100, pitch))


def raked_panel(P, key, mat, boat, foot_x, foot_z, thick, width, length, rake):
    """A panel whose bottom edge is at local x foot_x, world z foot_z, leaning back toward the stern by rake."""
    r = math.radians(rake)
    panel(P, key, mat, boat, foot_x - 0.5 * length * math.sin(r), foot_z + 0.5 * length * math.cos(r),
          thick, width, length, rake)


# ------------------------------------------------------------------ proportions
def beam_of(length):
    """Beam: a third of the length up to 15 m, easing to length / 4.2 at 26 m. A 26 m yacht at a third of its
    length would be 8.7 m wide, half again a real one (about 6.2 m)."""
    if length <= 1500.0:
        return length / 3.0
    return length / (3.0 + 1.2 * min(1.0, (length - 1500.0) / 1100.0))


def hull_height(length):
    """Keel to the deck line at the stern. 13% of the length, capped at 3.6 m: a 26 m hull stands about 2.7 m out
    of the water at the stern and 3.7 m at the bow, as a real one does."""
    return min(360.0, max(90.0, 0.13 * length))


# ------------------------------------------------------------------ one boat
def build_boat(P, rng, i, boat, length, colour, swim, mats, G):
    x, y, yaw = boat
    B = beam_of(length)
    Hh = hull_height(length)
    z_keel = WZ - Hh * Z_WL / 100.0                     # a fifth of the hull below the water
    deck_z = lambda t: z_keel + Hh * (100.0 + G["lift"] + G["sheer"] * sheer_frac(t)) / 100.0  # noqa: E731
    lx_at = lambda t: -length / 2 + t * length  # noqa: E731
    zd = deck_z(0.0)                                    # the level aft deck
    fly = length >= FLY_MIN
    white, steel = mats["white"], mats["steel"]
    rail_h = min(100.0, max(60.0, 0.05 * length))

    # ---- hull: the four committed unit meshes on one transform, plus the rub rail and hull glazing
    hx, hy = to_world(x, y, yaw, -length / 2, 0.0)
    ht = xform(hx, hy, z_keel, yaw, length / 100, B / 33, Hh / 100)
    P.add("hull_bottom", G["bottom"], mats["antifoul"], ht)
    P.add(f"hull_stripe_{STRIPE[colour]}", G["stripe"], mats[STRIPE[colour]], ht)
    P.add(f"hull_topsides_{colour}", G["top"], mats[colour], ht)
    P.add("hull_deck", G["deck"], white, ht)
    P.add("hull_rubrail", D["rubrail"], mats["black"], ht)
    P.add("hull_glazing", D["hullglass"], mats["hull_glass"], ht)

    # ---- cockpit: composite sole with caulk lines, L-sofa, table, wet bar
    ck0, ck1 = lx_at(0.015), lx_at(0.25)
    chw_ck = 0.44 * B
    lslab(P, "cockpit_caulk", mats["black"], boat, (ck0 + ck1) / 2, 0.0, zd + 0.2, zd + 0.9, ck1 - ck0, 2 * chw_ck)
    planks = 5
    pw = 2 * chw_ck / planks
    for k in range(planks):
        lslab(P, "cockpit_deck", mats["composite"], boat, (ck0 + ck1) / 2, -chw_ck + pw * (k + 0.5),
              zd + 0.9, zd + 1.3, ck1 - ck0 - 2.0, pw - 1.6)
    sx0, sx1 = lx_at(0.02), lx_at(0.085)
    sy = 0.34 * B
    lslab(P, "cockpit_sofa_base", white, boat, (sx0 + sx1) / 2, 0.0, zd + 1.2, zd + 28, sx1 - sx0, 2 * sy)
    lslab(P, "cockpit_sofa_cushion", mats["fabric"], boat, (sx0 + sx1) / 2, 0.0, zd + 27.5, zd + 40,
          sx1 - sx0 - 2, 2 * sy - 2)
    lslab(P, "cockpit_sofa_back", mats["fabric"], boat, sx0 + 3.5, 0.0, zd + 39.5, zd + 58, 5, 2 * sy - 4)
    rx0, rx1 = lx_at(0.085), lx_at(0.21)
    ry0, ry1 = 0.20 * B, 0.34 * B
    lslab(P, "cockpit_sofa_base", white, boat, (rx0 + rx1) / 2, (ry0 + ry1) / 2, zd + 1.2, zd + 28,
          rx1 - rx0, ry1 - ry0)
    lslab(P, "cockpit_sofa_cushion", mats["fabric"], boat, (rx0 + rx1) / 2, (ry0 + ry1) / 2, zd + 27.5, zd + 40,
          rx1 - rx0 - 2, ry1 - ry0 - 2)
    lslab(P, "cockpit_sofa_back", mats["fabric"], boat, (rx0 + rx1) / 2, ry1 - 2.5, zd + 39.5, zd + 58,
          rx1 - rx0 - 4, 5)
    tx, ty = lx_at(0.145), -0.02 * B
    tw = min(90.0, max(45.0, 0.035 * length))
    lpost(P, "cockpit_table_post", steel, boat, tx, ty, zd + 1.2, zd + 56, 3.5)
    lslab(P, "cockpit_table_top", mats["composite"], boat, tx, ty, zd + 55.5, zd + 62, tw, 0.64 * tw)
    bx0, bx1 = lx_at(0.20), lx_at(0.245)
    by0, by1 = -0.36 * B, -0.14 * B
    lslab(P, "cockpit_bar", white, boat, (bx0 + bx1) / 2, (by0 + by1) / 2, zd + 1.2, zd + 84,
          bx1 - bx0, by1 - by0)
    lslab(P, "cockpit_bar_top", mats["composite"], boat, (bx0 + bx1) / 2, (by0 + by1) / 2, zd + 83.5, zd + 88,
          bx1 - bx0 + 3, by1 - by0 + 3)
    ldisc(P, "cockpit_sink", steel, boat, (bx0 + bx1) / 2 - 10, (by0 + by1) / 2, zd + 87.5, 20)
    ltube(P, "cockpit_faucet", steel, boat, ((bx0 + bx1) / 2 + 15, (by0 + by1) / 2, zd + 88),
          ((bx0 + bx1) / 2 + 15, (by0 + by1) / 2, zd + 112), 1.1)

    # ---- cabin: unit shell, glass, black frames, lit panels behind the glass
    ch = max(140.0, 0.11 * length)
    cx1 = length / 2 - 0.35 * length                    # cabin front, local x
    cab_len = length * (0.30 + rng.uniform(-0.03, 0.03))
    cx0 = cx1 - cab_len                                 # cabin back
    chw = 0.30 * B
    zc = deck_z((cx0 + length / 2) / length) - 2.0      # cabin base, just under the deck at its back
    roof_front = cx0 + (CAB_ROOF_X1 + 4.0) / 100.0 * cab_len     # roof slab front: a brow over the windscreen
    if G["cabin"] is not None:
        wx, wy = to_world(x, y, yaw, cx0, 0.0)
        ct = xform(wx, wy, zc, yaw, cab_len / 100, 2 * chw / 100, ch / 100)
        P.add("cabin", G["cabin"], white, ct)
        P.add("cabin_glass", G["cabglass"], mats["glass_lit"], ct)
        P.add("cabin_trim", D["cabintrim"], mats["black"], ct)
        P.add("cabin_lit", D["salon"], mats["salonlight"], ct, shadow=False)
    else:                                               # box cabin, glass band and a raked panel (fallback)
        lbox(P, "cabin", white, boat, cx0, cx1, -chw, chw, zc, zc + 0.96 * ch)
        lbox(P, "cabin_glass", mats["glass_lit"], boat, cx0 - 1.5, cx1 + 1.5, -chw - 1.5, chw + 1.5,
             zc + 0.50 * ch, zc + 0.90 * ch)
        raked_panel(P, "cabin_screen", mats["glass_lit"], boat,
                    cx1 + 2.0 + 0.42 * ch * math.sin(math.radians(RAKE)), zc + 0.52 * ch, 1.5, 1.7 * chw,
                    0.42 * ch, RAKE)
        roof_front = cx1 + 3.0

    # ---- roof slab, posts, warm strip under the overhang
    roof_back = cx0 - (0.30 if fly else 0.10) * cab_len
    z_roof0, z_roof1 = zc + 0.965 * ch, zc + 1.03 * ch
    lslab(P, "roof", white, boat, (roof_back + roof_front) / 2, 0.0, z_roof0, z_roof1,
          roof_front - roof_back, 2.08 * chw)
    lslab(P, "roof_glow", mats["glow"], boat, roof_back + 0.06 * cab_len, 0.0, z_roof0 - 1.5, z_roof0 - 0.4,
          0.10 * cab_len, 1.5 * chw, shadow=False)
    for sgn in (-1, 1):
        lpost(P, "roof_post", steel, boat, roof_back + 0.04 * cab_len, sgn * 0.95 * chw, zd - 1, z_roof0 + 1,
              2.0 if fly else 1.3)

    # ---- flybridge (18 m and up): console, wheel, screen, seat, hardtop, rail
    mast_x, mast_z = (roof_back + roof_front) / 2, z_roof1
    if fly:
        zf = z_roof1
        lslab(P, "fly_console", white, boat, cx0 + 0.60 * cab_len, 0.0, zf - 0.5, zf + 26, 0.13 * cab_len,
              0.60 * chw)
        lslab(P, "fly_dash", mats["black"], boat, cx0 + 0.63 * cab_len, 0.0, zf + 25.5, zf + 31,
              0.10 * cab_len, 0.52 * chw)
        lpart(P, "fly_wheel", D["wheel"], steel, boat, cx0 + 0.66 * cab_len, 0.0, zf + 50, 0.4, 0.4, 0.4)
        lslab_at(P, "fly_screen", mats["glass"], boat, cx0 + 0.73 * cab_len, 0.0, zf + 0.12 * ch, 2.0,
                 1.7 * chw, 0.30 * ch, pitch=FLY_RAKE)
        lslab(P, "fly_seat_base", white, boat, cx0 + 0.42 * cab_len, 0.0, zf - 0.5, zf + 26, 0.10 * cab_len,
              0.55 * chw)
        lslab(P, "fly_seat_cushion", mats["fabric"], boat, cx0 + 0.42 * cab_len, 0.0, zf + 25.5, zf + 36,
              0.10 * cab_len, 0.53 * chw)
        lslab(P, "fly_seat_back", mats["fabric"], boat, cx0 + 0.37 * cab_len, 0.0, zf + 35.5, zf + 60, 5,
              0.53 * chw)
        zt0, zt1 = zf + 0.70 * ch, zf + 0.75 * ch
        lslab(P, "hardtop", white, boat, cx0 + 0.36 * cab_len, 0.0, zt0, zt1, 0.78 * cab_len, 2.0 * chw)
        lslab(P, "hardtop_glow", mats["glow"], boat, cx0 + 0.36 * cab_len, 0.0, zt0 - 1.4, zt0 - 0.4,
              0.55 * cab_len, 1.5 * chw, shadow=False)
        for fx in (0.06, 0.60):
            for sgn in (-1, 1):
                lpost(P, "hardtop_post", steel, boat, cx0 + fx * cab_len, sgn * 0.88 * chw, zf - 0.5, zt0 + 1, 2.4)
        fr0, fr1 = cx0 - 0.02 * cab_len, cx0 + 0.50 * cab_len
        fh = 0.98 * chw
        for sgn in (-1, 1):
            for h in (45.0, 90.0):
                ltube(P, "fly_rail", steel, boat, (fr0, sgn * fh, zf + h), (fr1, sgn * fh, zf + h), 1.1)
            for fx in (0.0, 0.5, 1.0):
                lpost(P, "fly_rail_post", steel, boat, fr0 + fx * (fr1 - fr0), sgn * fh, zf - 1, zf + 90, 1.0)
        for h in (45.0, 90.0):
            ltube(P, "fly_rail", steel, boat, (fr0, -fh, zf + h), (fr0, fh, zf + h), 1.1)
        mast_x, mast_z = cx0 + 0.36 * cab_len, zt1

    # ---- mast cluster: dome, antennas, horn, searchlight, white light
    lpost(P, "mast", steel, boat, mast_x, 0.0, mast_z - 1, mast_z + 55, 1.2)
    ldisc(P, "mast_plate", steel, boat, mast_x, 0.0, mast_z + 54.5, 30.0)
    lpart(P, "radar_dome", D["dome"], white, boat, mast_x, 0.0, mast_z + 55, 0.5, 0.5, 0.5)
    lpart(P, "mast_antenna", D["antenna"], steel, boat, mast_x - 18, 0.0, mast_z - 0.5, 1.0, 1.0, 0.85)
    lpart(P, "mast_antenna", D["antenna"], steel, boat, mast_x + 18, 0.0, mast_z - 0.5, 1.0, 1.0, 0.65)
    lpart(P, "mast_horn", D["horn"], white, boat, mast_x, 0.0, mast_z + 36, 0.3, 0.3, 0.3)
    ldisc(P, "searchlight", steel, boat, mast_x + 2, 0.0, mast_z + 44, 14.0, pitch=-90.0)
    ldisc(P, "searchlight_lens", mats["nav_white"], boat, mast_x + 3, 0.0, mast_z + 44, 11.0, pitch=-90.0,
          shadow=False)
    llens(P, "nav_white", mats["nav_white"], boat, mast_x, 0.0, mast_z + 74, 5.0)

    # ---- rails: round tube on tapered stanchions, following the sheer, closing in a pulpit at the bow
    pulpit_t = 0.985
    for sgn in (-1, 1):
        feet = [(lx_at(t), sgn * 0.90 * half_beam(t, B), deck_z(t))
                for t in (0.28, 0.36, 0.45, 0.54, 0.63, 0.72, 0.81, 0.90)]
        for lx, ly, z in feet:
            lpost(P, "rail_post", steel, boat, lx, ly, z - 1, z + rail_h, 1.4)
        feet.append((lx_at(pulpit_t), 0.0, deck_z(pulpit_t)))
        for (lx0, ly0, z0), (lx1, ly1, z1) in zip(feet, feet[1:]):
            ltube(P, "rail", steel, boat, (lx0, ly0, z0 + rail_h), (lx1, ly1, z1 + rail_h), 1.4)
            ltube(P, "rail_mid", steel, boat, (lx0, ly0, z0 + 0.5 * rail_h), (lx1, ly1, z1 + 0.5 * rail_h), 1.0)
    lpost(P, "rail_post", steel, boat, lx_at(pulpit_t), 0.0, deck_z(pulpit_t) - 1, deck_z(pulpit_t) + rail_h, 1.4)

    # ---- portholes on the bow section of the hull, exactly on the flared surface
    for sgn in (-1, 1):
        for t in (0.70, 0.82):
            px, py, pz = hull_to_boat(boat, length, B, Hh, z_keel, t, 0.76, sgn, out=1.0)
            ldisc(P, "porthole", steel, boat, px, py, pz, 16.0, roll=-sgn * 90.0)
            px, py, pz = hull_to_boat(boat, length, B, Hh, z_keel, t, 0.76, sgn, out=1.8)
            ldisc(P, "porthole_glass", mats["hull_glass"], boat, px, py, pz, 11.0, roll=-sgn * 90.0,
                  shadow=False)
    ltube(P, "transom_trim", steel, boat, (-length / 2 - 0.5, -0.42 * B, zd + 1.0),
          (-length / 2 - 0.5, 0.42 * B, zd + 1.0), 1.2)

    # ---- bow: navigation lights on the pulpit, sun pad, hatch, windlass, anchor
    for sgn, key in ((1, "nav_red"), (-1, "nav_green")):
        llens(P, key, mats[key], boat, lx_at(0.945), sgn * 0.90 * half_beam(0.945, B),
              deck_z(0.945) + rail_h * 0.85, 6.0)
    if length >= 1000:
        p0, p1 = cx1 + 0.04 * length, length / 2 - 0.15 * length
        for k in range(2):
            a, b = p0 + (p1 - p0) * k / 2, p0 + (p1 - p0) * (k + 1) / 2
            t = ((a + b) / 2 + length / 2) / length
            lslab(P, "bow_sunpad", mats["fabric"], boat, (a + b) / 2, 0.0, deck_z(t) - 1, deck_z(t) + 9,
                  b - a - 2, 0.45 * B)
    ldisc(P, "bow_hatch", mats["hull_glass"], boat, lx_at(0.86), 0.0, deck_z(0.86) + 1.2, 55.0, shadow=False)
    lpost(P, "windlass", steel, boat, lx_at(0.94), 0.0, deck_z(0.94), deck_z(0.94) + 16, 7.0)
    ldisc(P, "windlass_top", steel, boat, lx_at(0.94), 0.0, deck_z(0.94) + 15.5, 16.0)
    anchor_s = min(0.7, max(0.35, 0.0002 * length))
    lpart(P, "anchor", D["anchor"], steel, boat, length / 2 - 12, 0.0, deck_z(0.965) - 36,
          anchor_s, anchor_s, anchor_s)

    # ---- cleats, fenders and their lines
    for sgn in (-1, 1):
        for t in (0.10, 0.90):
            lcleat(P, "cleat", steel, boat, lx_at(t), sgn * (half_beam(t, B) - 6.0), deck_z(t) - 0.5, 0.36)
    fr = max(7.0, 0.004 * length)
    fh = min(90.0, max(50.0, 0.04 * length))
    for sgn in (-1, 1):
        for t in (0.28, 0.52, 0.76):
            ly = sgn * (half_beam(t, B) + fr + 2.0)
            ztop = WZ + 25.0 + fh
            lfender(P, "fender", mats["fabric"], boat, lx_at(t), ly, ztop - fh, fr, fh)
            ltube(P, "fender_line", mats["black"], boat,
                  (lx_at(t), sgn * half_beam(t, B) * 0.92, deck_z(t) + rail_h * 0.8), (lx_at(t), ly, ztop), 0.4)

    # ---- stern: white light, underwater lights, swim platform and ladder
    lpost(P, "stern_light_post", steel, boat, -length / 2 + 2, -0.44 * B, zd, zd + 16, 0.7)
    llens(P, "nav_white", mats["nav_white"], boat, -length / 2 + 2, -0.44 * B, zd + 17, 4.5)
    for sgn in (-1, 1):
        ldisc(P, "underwater", mats["underwater"], boat, -length / 2 - 1.0, sgn * 0.18 * B, WZ - 15.0, 8.0,
              pitch=90.0, shadow=False)
    if swim:
        pz = WZ + 0.10 * Hh
        lslab(P, "swim", white, boat, -length / 2 - 12, 0.0, pz - 10, pz, 55, 0.52 * B)
        lslab(P, "swim_deck", mats["composite"], boat, -length / 2 - 12, 0.0, pz - 0.2, pz + 1.2, 51, 0.46 * B)
        for sgn in (-1, 1):
            ltube(P, "swim_strut", steel, boat, (-length / 2 + 8, sgn * 0.16 * B, WZ + 0.05 * Hh),
                  (-length / 2 - 30, sgn * 0.16 * B, pz - 8), 1.2)
        lladder(P, "swim_ladder", steel, boat, -length / 2 - 38, -0.18 * B, pz + 1, 150.0)


# ------------------------------------------------------------------ old boats and clearance
def clear_old():
    """Destroy every boatd_ actor, then every bay_boat<digit>_ actor (and nothing else)."""
    acts = eas.get_all_level_actors()
    mine = [a for a in acts if a.get_actor_label().startswith(PREFIX + "_")]
    pat = re.compile(r"^bay_boat\d+_")
    old = [a for a in acts if pat.match(a.get_actor_label())]
    for a in mine + old:
        eas.destroy_actor(a)
    return len(mine), len(old)


def hull_aabb(x, y, yaw, length, beam, aft=0.0):
    """Plan-view box that holds the boat's rectangle (conservative for the pointed bow); aft pads the stern end."""
    pts = [to_world(x, y, yaw, lx, ly) for lx in (-length / 2 - aft, length / 2) for ly in (-beam / 2, beam / 2)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys)


PIER_MARGIN = 40.0           # cm between a hull and a pier or dock edge


def pier_boxes():
    """Plan-view bounds (xmin, xmax, ymin, ymax, label) of every bay_pier* and bay_dock* actor. Read only."""
    boxes = []
    for a in eas.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith("bay_pier") or lab.startswith("bay_dock"):
            origin, extent = a.get_actor_bounds(False)
            boxes.append((origin.x - extent.x, origin.x + extent.x, origin.y - extent.y, origin.y + extent.y, lab))
    return boxes


def clear_of_piers(x, y, yaw, length, beam, boxes, aft=0.0):
    """Shift the boat sideways (its own port or starboard, the smaller shift first, 10 cm steps) until its footprint
    is PIER_MARGIN clear of every pier or dock box. Returns (x, y, shift_cm, hit_label or None)."""
    if not boxes:
        return x, y, 0.0, None
    hit_label = None
    for step in range(0, 4001, 10):
        for sgn in ((1,) if step == 0 else (1, -1)):
            ly = sgn * step
            wx, wy = to_world(x, y, yaw, 0.0, ly)
            ax0, ax1, ay0, ay1 = hull_aabb(wx, wy, yaw, length, beam, aft)
            blocked = None
            for bx0, bx1, by0, by1, lab in boxes:
                if (ax1 > bx0 - PIER_MARGIN and ax0 < bx1 + PIER_MARGIN
                        and ay1 > by0 - PIER_MARGIN and ay0 < by1 + PIER_MARGIN):
                    blocked = lab
                    break
            if blocked is None:
                return wx, wy, float(ly), hit_label
            hit_label = hit_label or blocked
    raise RuntimeError(f"no clear spot within 40 m of ({x}, {y})")


def main():
    mine, old = clear_old()
    log(f"destroyed {mine} boatd_ actors (earlier run) and {old} bay_boat actors")
    if old == 0 and mine == 0:
        raise RuntimeError("no bay_boat<digit>_ actors found on a first run: the bay (tower_city_bay.py) must be built first")

    mats = make_materials()
    D.update(make_detail_meshes())

    try:
        G = loft_meshes()
    except Exception:  # noqa: BLE001
        log("LOFT FAILED, falling back to stacked extrude slices and a box cabin:\n" + traceback.format_exc())
        G = slice_meshes()
    log(f"hull and cabin meshes: {G['mode']}")

    boxes = pier_boxes()
    log(f"pier and dock boxes read: {len(boxes)} ({', '.join(b[4] for b in boxes) or 'none'})")
    clear = CC.Clearance(own_prefix=PREFIX + "_", log=log, allow_water=True)
    placed = []
    for i, (x, y, yaw, length) in enumerate(BOATS):
        B = beam_of(length)
        Hh = hull_height(length)
        aft = 50.0 if i in SWIM_PLATFORM else 0.0          # the swim platform reaches past the transom
        wx, wy, shift, hit = clear_of_piers(x, y, yaw, length, B, boxes, aft)
        if shift:
            log(f"boat {i} moved {shift:+.0f} cm sideways from ({x}, {y}) to ({wx:.0f}, {wy:.0f}) to clear {hit}")
        ax0, ax1, ay0, ay1 = hull_aabb(wx, wy, yaw, length, B, aft)
        z0, z1 = WZ - 0.35 * Hh, WZ + 2.0 * Hh + 200.0
        if not clear.is_clear(ax0, ax1, ay0, ay1, z0, z1, margin=0.0, what=f"boat {i}"):
            continue
        clear.claim(ax0, ax1, ay0, ay1, z0, z1)
        placed.append((i, wx, wy, yaw, length))
        log(f"boat {i} clear at ({wx:.0f}, {wy:.0f}) yaw {yaw}, length {length} cm, beam {B:.0f} cm, "
            f"hull height {Hh:.0f} cm")
    if not placed:
        raise RuntimeError("no boat spot was clear: nothing built")

    P = Parts()
    rng = random.Random(9)
    for i, x, y, yaw, length in placed:
        build_boat(P, rng, i, (x, y, yaw), length, COLOURS[i], i in SWIM_PLATFORM, mats, G)
        log(f"boat {i} at ({x:.0f}, {y:.0f}) yaw {yaw}, length {length} cm, beam {beam_of(length):.0f} cm, "
            f"hull height {hull_height(length):.0f} cm, {COLOURS[i]} hull with a {STRIPE[COLOURS[i]]} boot stripe, "
            f"swim platform {'yes' if i in SWIM_PLATFORM else 'no'}, flybridge "
            f"{'yes' if length >= FLY_MIN else 'no'}")
    counts = P.flush()
    for key in sorted(counts):
        log(f"actor {PREFIX}_{key}: {counts[key]} instances")
    log(f"made {len(counts)} actors ({sum(counts.values())} instances) for {len(placed)} boats; "
        f"the cargo ship is untouched")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts",
                         "bay_boats_detail")

try:
    main()
except Exception:  # noqa: BLE001
    LOG.append("ERROR:\n" + traceback.format_exc())
    print("[boatd] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(LOG) + "\n")
