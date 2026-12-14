"""par_rooftop_dj_decks: Rooftop clubs on the Strip and the Neon District (job 635 of the office swarm).
Photoreal pass (job 674): same prefix pdjx_, same folder City/Paradise/RooftopDJ, edits this script in place.

SWARM.md job 635, word for word:
"| 635 | `par_rooftop_dj_decks` | Rooftop clubs on the Strip and the Neon District: a raised DJ booth, a lit dance
floor, lounge sofas, a long bar, glass windbreaks, beam lights | `pdjx_` | `City/Paradise/RooftopDJ` |  | open |"

SWARM.md job 674 (this pass), word for word:
"| 674 | `pass_par_rooftop_dj_decks` | Photoreal pass on par_rooftop_dj_decks.py (job 635) by a different AI family
from its author (Muse Spark; Muse Spark and Muse Ember are one family, so not a Muse worker), edits that script |
`pdjx_` | `City/Paradise/RooftopDJ` |  | open |"

The pass rule that binds this job (SWARM.md, "Detail and props (94-111)"):
"These edit the named script in place (same prefix, same folder): real meshes instead of engine cubes, real
thickness and materials, lit glass, no browns, no people. Keep what it places where it places it unless something is
plainly wrong; log any move."

Governing text for the original job (SWARM.md, "Passes on 550-592 and paradise layer 3 (593-649, Dec 13)"), word for
word:
"630-649 are new add-only hangouts for every family. Same rules as 550-569 and 573-592: your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing,
invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's
pieces. 637 wave pools must be rideable: a walkable sand slope into the water and a wave house, inside the apartment
podiums next to the amenity decks without moving them. 638 and 649 stay clear of every boat lane. 642 bridges only
towers that stand as a pair already; build the bridge, never a tower. 645 goes on the Strip's open ground only. Every
RULES.md pass holds. No final pass."

What it builds (label prefix pdjx_, folder City/Paradise/RooftopDJ):
- Up to four rooftop DJ clubs: two on Strip hotel roofs (osoux_ slabs in the south district, rows S4/S5) and two
  on Neon District tower roofs (bxet_ slabs on the east pad blocks SW/SE/NW, never the NE globe block). Roofs are
  found at run time with a downward trace the way city_rooftops.py / hang_strip.py / hang_neon.py do: a flat slab
  at least 14 m over the lot/street, 6 of 8 neighbours level within 60 cm, and the club footprint's inset corners
  plus centre traced level on the same host actor at the one height. One club per roof plane, club centres at
  least 80 m apart per area.
- Each club on a 22 x 16 m paver deck (dark sub-slab, pale pavers, dark border, all tops offset so nothing is
  coplanar): glass windbreaks round the edge (posts, shoe, glass panes, steel top rail, south gate gap for the
  roof stair); a lit dance floor in the middle (pale tiles with emissive grout seams, dark edge with an LED
  nosing strip); a raised DJ booth at the north end (25 cm riser deck, counter with a lit front panel, two
  platters and a mixer, back glow wall with the club's lit invented name, speaker stacks angled in at both
  front corners, stools behind the counter); a long bar along the east side (stone deck pad, counter with brass
  footrail and lit strip, back bar with lit bottle shelves, taps, stools, menu board, lit fascia name facing the
  floor); lounge sofas west of the floor (sofa pairs facing in over coffee tables on a rug, lounge chairs facing
  the floor); four truss posts with cross beams and moving-head cans with emissive lenses over the floor
  (beam-light rig); planters with shrubs, festoon strings with warm bulbs over the deck, two low warm point
  lights per club (no shadows, capped). Invented names only, no people, no real brands, no browns.
- Additions only. Destroys only its own pdjx_ actors at the start (re-running is safe). Removes: nothing, hides
  nothing. Instanced: one ISM actor per part. Point lights cast no shadows and are capped.

Dec 13 photoreal pass (job 674). What changed (same places, same layout):
- No engine primitives left: every scaled engine cube/cylinder/sphere/cone is now a real generated static mesh
  (raw triangles built here, one material each) with a real profile and thickness, in the same place and at the
  same size unless noted. A paver is a paver with a joint, a glass pane is 3 cm of glass in a steel shoe with a
  capped top rail, a counter has a bullnose top and a fluted base, a platter has a rim and a groove.
- Stale asset paths fixed: the seven /Game/City/Storefronts/MI_SF_* materials no longer exist at that path (they
  live under /Game/City/Storefronts/MI/), so load_materials() raised on the first run and built nothing. Every
  path is now checked against unreal/Content/ on this branch.
- Bugs fixed: the planter's "neon toe strip" was a 114 cm tall fin (box() takes z0, z1, not z0, height) and is now
  a 2 cm lit reveal under the planter; the speaker cones, dust caps and status strip sat inside the cabinet (they
  were centred on y -56 and -60, cabinet face -50) and now sit proud of the baffle; the speaker plinths were sunk 4 cm into the DJ
  riser and now stand on it; the DJ riser's neon nosing and the back-wall glow were coplanar with the faces they
  sat on and now stand proud; the bar's fascia neon was buried inside the roof slab and now sits on the fascia
  below it; the bar back glow ran through its own shelves; the dance-floor edge and plinth shared their side
  planes; the deck pavers overlapped the deck border; the lounge sofas faced away from the dance floor (they now
  face it, same spots); the dance-floor seam strips crossed each other at the grid nodes.
- Look: glass is real glass with a lit under-rail strip, the bottle wall is lit, the dance-floor seams are lit,
  the truss is a real box truss with chords and diagonals, fabrics are matte, stone has a bullnose, metal has a
  chamfer. No browns (no wood, terracotta or bronze; the gold is a metal accent), no people.
- Moved or re-seated (all logged at run time as PASS_MOVES): the dance-floor assembly now sits on the deck (its
  plinth used to sink 6 cm into the pavers), the sofa pair is turned 180 degrees to face the dance floor, the
  lounge chair is 45 cm south so its back clears the windbreak, the bar posts are on the pad corners, and the gate
  sign posts are behind their panel. The speaker drivers/strip, the planter's lit toe and the DJ glow were brought
  out of the surfaces they were buried in, and the DJ glow was narrowed to fit between its posts.

Run in the live editor (PC session only, after jobs 36 out_south, 43 bayx_east_towers and 69 neon_globe):
    py "Scripts/par_rooftop_dj_decks.py"
Log: par_rooftop_dj_decks.txt next to this script. Safe to re-run.
"""

import json
import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "pdjx_"
FOLDER = "City/Paradise/RooftopDJ"
ASSETS = "/Game/City/Paradise/RooftopDJ"

PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/MI/"
SFR = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
SH = "/Game/City/Shops/"
# Existing materials only, first choice first (reuse before making new ones). Every path checked under
# unreal/Content/ on this branch: the MI_SF_* instances live in the MI/ subfolder, not in Storefronts/.
MATS = {
    "deck": [PLZ + "M_PLZ_Concrete"],
    "deck_dark": [PLZ + "M_PLZ_Black"],
    "pave": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonewhite": [PLZ + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "warmglass": [SH + "M_SHOP_WarmGlass", SG + "M_SGN_GlowWarm"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "glow_cool": [SG + "M_SGN_GlowCool"],
    "neon_pink": [SF + "MI_SF_NeonPink"],
    "neon_cyan": [SF + "MI_SF_NeonCyan"],
    "neon_amber": [SF + "MI_SF_NeonAmber"],
    "uplight": [LX + "M_Lifex_UplightLens"],
    "litwarm": [SH + "M_SHOP_Glow", SG + "M_SGN_GlowWarm"],
    "bottle": [SF + "MI_SF_Bottle", SF + "MI_SF_Glass"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_teal": [LX + "M_Lifex_AwningTeal"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [SH + "M_SHOP_Soil", LX + "M_Lifex_Soil"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
}
MESHES_EXT = {
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MAT = SFR + "M_SF_Text"
TEXT_NEON = SFR + "M_SF_TextNeon"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")

CLUB_NAMES = ["SKYLINE PULSE", "MIRAGE DECK", "NEON ALTITUDE", "AFTERGLOW ROOF"]
DJ_NAMES = ["DJ VELVET SKY", "DJ PALM STATIC", "DJ LUMEN", "DJ NIGHT DRIVE"]
BAR_NAMES = ["THE STATIC BAR", "HI-HAT & TONIC", "THE GLOW POUR", "VOLUME LOUNGE"]
NEONS = ["neon_cyan", "neon_pink", "neon_amber", "glow_cool"]

SITE_W, SITE_D = 2200.0, 1600.0   # one club deck, 22 x 16 m
CHECK_H = 700.0                   # clearance height over the roof (truss top is deck + ~465)
ROOF_MARGIN = 400.0               # keep 4 m clear of roof plant, parapets, cores, hatches
ROOF_MIN_UP = 1400.0              # roof at least 14 m above the lot/street
FLAT_TOL = 60.0
MIN_SEP = 8000.0                  # club centres at least 80 m apart per area
MAX_CLUBS = 4
MAX_LIGHTS = 8                    # capped across all clubs; the rest of the light is emissive
PASS_MOVES = [
    "dance floor raised 6 cm so its plinth sits on the pavers (it was sunk into them)",
    "sofa pair turned 180 degrees to face the dance floor (same spots)",
    "bar support posts moved off the counter and back bar to the pad corners (x +-120 -> +-170, y +-450 -> +-530)",
    "speaker drivers and status strip now sit proud of the baffle (were buried inside it)",
    "planter neon toe was a 114 cm fin: now a 2 cm lit reveal under the planter",
    "lounge chair moved 45 cm south so its back is clear of the glass windbreak",
    "gate sign posts set 10 cm behind the panel (they ran through it)",
    "DJ glow panel narrowed to fit between the back-wall posts (it ran through them)",
]

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials and meshes only. A key with nothing loadable stops the run
    before anything is destroyed (RULES.md checklist item 8)."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log(f"material {key}: first choice missing, using {path}")
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    for key, path in MESHES_EXT.items():
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError(f"required mesh missing: {key} {path}")
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing materials and {len(MESHES_EXT)} existing meshes loaded, none created")


# ------------------------------------------------------------------ raw mesh machinery
# The raw-mesh machinery of city_rooftops.py / par_sky_pools.py, copied here (nothing is imported across jobs):
# every piece is a real mesh built once from raw triangles, each carrying one material. Local frame: base at
# z 0, centred on x 0, y 0 unless a builder says otherwise.
FLIP = True


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _norm(a):
    ln = math.sqrt(_dot(a, a)) or 1.0
    return (a[0] / ln, a[1] / ln, a[2] / ln)


def _rot(yaw=0.0, pitch=0.0, roll=0.0):
    """3x3 rotation (roll about x, then pitch about y, then yaw about z), degrees."""
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    rz = ((cy, -sy, 0.0), (sy, cy, 0.0), (0.0, 0.0, 1.0))
    ry = ((cp, 0.0, sp), (0.0, 1.0, 0.0), (-sp, 0.0, cp))
    rx = ((1.0, 0.0, 0.0), (0.0, cr, -sr), (0.0, sr, cr))

    def mul(a, b):
        return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    return mul(rz, mul(ry, rx))


def _apply(m, p):
    return (m[0][0] * p[0] + m[0][1] * p[1] + m[0][2] * p[2],
            m[1][0] * p[0] + m[1][1] * p[1] + m[1][2] * p[2],
            m[2][0] * p[0] + m[2][1] * p[1] + m[2][2] * p[2])


class MD:
    """Raw mesh data. Each triangle keeps how it should face: ("away", point) for convex parts, ("out" / "in",
    axis point) for the walls of round parts round a vertical axis, ("dir", vector) for flat faces. oriented()
    turns every triangle to match, so the builders below need not care about winding."""

    def __init__(self):
        self.v, self.uv, self.t = [], [], []

    def _vert(self, p, uv=(0.0, 0.0)):
        self.v.append(tuple(float(c) for c in p))
        self.uv.append(uv)
        return len(self.v) - 1

    def quad(self, ps, face):
        i = [self._vert(p, u) for p, u in zip(ps, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))]
        self.t += [(i[0], i[1], i[2], face), (i[0], i[2], i[3], face)]

    def add(self, other, off=(0.0, 0.0, 0.0), yaw=0.0, pitch=0.0, roll=0.0):
        """Copy another MD in, rotated (degrees) and moved."""
        m = _rot(yaw, pitch, roll)
        base = len(self.v)
        for p, u in zip(other.v, other.uv):
            q = _apply(m, p)
            self._vert((q[0] + off[0], q[1] + off[1], q[2] + off[2]), u)
        for a, b, c, (mode, ref) in other.t:
            if mode == "dir":
                ref2 = _apply(m, ref)
            else:
                q = _apply(m, ref)
                ref2 = (q[0] + off[0], q[1] + off[1], q[2] + off[2])
            if mode in ("out", "in") and (abs(pitch) > 1e-6 or abs(roll) > 1e-6):
                mode = "away" if mode == "out" else mode
            self.t.append((a + base, b + base, c + base, (mode, ref2)))
        return self

    def box(self, x0, x1, y0, y1, z0, z1, e=1.0):
        """A box with every edge chamfered by e (hard edges: each face, strip and corner has its own vertices)."""
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        e = max(0.0, min(e, sx / 2.2, sy / 2.2, sz / 2.2))
        a, b, c = sx / 2.0, sy / 2.0, sz / 2.0
        A, B, C = a - e, b - e, c - e
        o = ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0)
        face = ("away", o)

        def Pp(x, y, z):
            return (o[0] + x, o[1] + y, o[2] + z)
        for s in (-1.0, 1.0):
            self.quad([Pp(s * a, -B, -C), Pp(s * a, B, -C), Pp(s * a, B, C), Pp(s * a, -B, C)], face)
            self.quad([Pp(-A, s * b, -C), Pp(A, s * b, -C), Pp(A, s * b, C), Pp(-A, s * b, C)], face)
            self.quad([Pp(-A, -B, s * c), Pp(A, -B, s * c), Pp(A, B, s * c), Pp(-A, B, s * c)], face)
        if e <= 0.0:
            return self
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                self.quad([Pp(s1 * a, s2 * B, -C), Pp(s1 * A, s2 * b, -C),
                           Pp(s1 * A, s2 * b, C), Pp(s1 * a, s2 * B, C)], face)
                self.quad([Pp(s1 * a, -B, s2 * C), Pp(s1 * A, -B, s2 * c),
                           Pp(s1 * A, B, s2 * c), Pp(s1 * a, B, s2 * C)], face)
                self.quad([Pp(-A, s1 * b, s2 * C), Pp(-A, s1 * B, s2 * c),
                           Pp(A, s1 * B, s2 * c), Pp(A, s1 * b, s2 * C)], face)
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                for s3 in (-1.0, 1.0):
                    i = [self._vert(Pp(s1 * a, s2 * B, s3 * C)), self._vert(Pp(s1 * A, s2 * b, s3 * C)),
                         self._vert(Pp(s1 * A, s2 * B, s3 * c))]
                    self.t.append((i[0], i[1], i[2], face))
        return self

    def bar(self, p0, p1, w, h=None, up=(0.0, 0.0, 1.0)):
        """A straight bar of w x h section from p0 to p1 (a strut, a rail, a rung, a cable)."""
        h = w if h is None else h
        d = _norm(_sub(p1, p0))
        s = _cross(d, up)
        if _dot(s, s) < 1e-6:
            s = _cross(d, (1.0, 0.0, 0.0))
        s = _norm(s)
        t = _cross(s, d)
        return self.prism(p0, p1, (s[0] * w / 2, s[1] * w / 2, s[2] * w / 2),
                          (t[0] * h / 2, t[1] * h / 2, t[2] * h / 2))

    def prism(self, p0, p1, sv, tv):
        """A four-sided prism along p0 -> p1 whose section has half-axes sv and tv."""
        mid = ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0)
        face = ("away", mid)

        def corner(p, i, j):
            return (p[0] + i * sv[0] + j * tv[0], p[1] + i * sv[1] + j * tv[1], p[2] + i * sv[2] + j * tv[2])
        ring = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        for k in range(4):
            i0, j0 = ring[k]
            i1, j1 = ring[(k + 1) % 4]
            self.quad([corner(p0, i0, j0), corner(p0, i1, j1), corner(p1, i1, j1), corner(p1, i0, j0)], face)
        self.quad([corner(p0, i, j) for i, j in ring], face)
        self.quad([corner(p1, i, j) for i, j in ring], face)
        return self

    def lathe(self, cx, cy, prof, n=24, top=True, bottom=False, inner=False):
        """A smooth round wall through prof [(z, r)] bottom to top; top/bottom caps on request. inner: the wall
        faces the axis."""
        rows = []
        for (z, r) in prof:
            rows.append([self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z),
                                    (j / float(n), z / 100.0)) for j in range(n + 1)])
        face = ("in" if inner else "out", (cx, cy, 0.0))
        for i in range(len(rows) - 1):
            for j in range(n):
                a, b, c, d = rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]
                self.t += [(a, b, c, face), (a, c, d, face)]
        for cap, (z, r), up in ((top, prof[-1], 1.0), (bottom, prof[0], -1.0)):
            if cap and r > 0.01:
                self.disc(cx, cy, z, r, n, up)
        return self

    def cyl(self, cx, cy, z0, z1, r, n=24, top=True, bottom=False):
        return self.lathe(cx, cy, [(z0, r), (z1, r)], n, top, bottom)

    def disc(self, cx, cy, z, r, n=24, up=1.0):
        c = self._vert((cx, cy, z))
        rim = [self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z))
               for j in range(n)]
        for j in range(n):
            self.t.append((c, rim[j], rim[(j + 1) % n], ("dir", (0.0, 0.0, up))))
        return self

    def tube(self, cx, cy, z0, z1, ro, ri, n=24):
        """A hollow round wall (a stool footring, a light housing): outside, inside, top and bottom rims."""
        self.lathe(cx, cy, [(z0, ro), (z1, ro)], n, top=False)
        self.lathe(cx, cy, [(z0, ri), (z1, ri)], n, top=False, inner=True)
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            self.quad([(cx + ri * c0, cy + ri * s0, z1), (cx + ro * c0, cy + ro * s0, z1),
                       (cx + ro * c1, cy + ro * s1, z1), (cx + ri * c1, cy + ri * s1, z1)], ("dir", (0.0, 0.0, 1.0)))
            self.quad([(cx + ri * c0, cy + ri * s0, z0), (cx + ro * c0, cy + ro * s0, z0),
                       (cx + ro * c1, cy + ro * s1, z0), (cx + ri * c1, cy + ri * s1, z0)], ("dir", (0.0, 0.0, -1.0)))
        return self

    def disc_y(self, cy, cz, r, depth, r2, n=20):
        """A round driver facing -y: outer ring at y = cy, recessed ring at cy - depth, closed at the back."""
        ang = [2.0 * math.pi * j / n for j in range(n)]
        ring0 = [self._vert((r * math.cos(a), cy, cz + r * math.sin(a))) for a in ang]
        ring1 = [self._vert((r2 * math.cos(a), cy - depth, cz + r2 * math.sin(a))) for a in ang]
        mid = (0.0, cy - depth / 2.0, cz)
        for j in range(n):
            k = (j + 1) % n
            self.t += [(ring0[j], ring0[k], ring1[k], ("away", mid)),
                       (ring0[j], ring1[k], ring1[j], ("away", mid))]
        c = self._vert((0.0, cy - depth, cz))
        for j in range(n):
            k = (j + 1) % n
            self.t.append((c, ring1[k], ring1[j], ("dir", (0.0, -1.0, 0.0))))
        return self


def oriented(md):
    """Every triangle of md as (a, b, c) with cross(b - a, c - a) pointing the way its facing rule says."""
    out = []
    for a, b, c, (mode, ref) in md.t:
        pa, pb, pc = md.v[a], md.v[b], md.v[c]
        n = _cross(_sub(pb, pa), _sub(pc, pa))
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        if mode == "dir":
            want = ref
        elif mode in ("out", "in"):
            want = (cen[0] - ref[0], cen[1] - ref[1], 0.0)
            if mode == "in":
                want = (-want[0], -want[1], 0.0)
        else:
            want = _sub(cen, ref)
        out.append((a, b, c) if _dot(n, want) >= 0.0 else (a, c, b))
    return out


# ------------------------------------------------------------------ parts (one real mesh per material)
PARTS = {}     # name -> (MD, material key)
MESHES = {}    # name -> created StaticMesh
EXT_PARTS = {"shrub_ext": ("shrub", MESHES_EXT["shrub"])}   # existing project mesh, used as-is


def reg(name, md, mk):
    PARTS[name] = (md, mk)


def strip(x_half=50.0, y_half=1.0, z0=0.0, z1=1.0):
    """A unit-length strip along x, centred: scale x for the length."""
    return MD().box(-x_half, x_half, -y_half, y_half, z0, z1, 0.0)


def build_parts():
    """Every piece of a club as a real mesh. Dimensions are cm; z 0 is the base unless noted."""
    hw, hd, bw = SITE_W / 2.0, SITE_D / 2.0, 22.0

    # ---- deck: sub-slab, 22 cm border, running-bond pavers with joints
    reg("deck_sub", MD().box(-hw + 2, hw - 2, -hd + 2, hd - 2, 0, 6, 0.5), "deck_dark")
    border = MD()
    border.box(-hw, hw, hd - bw, hd, 6, 13, 0.5)
    border.box(-hw, hw, -hd, -hd + bw, 6, 13, 0.5)
    border.box(-hw, -hw + bw, -hd + bw, hd - bw, 6, 13, 0.5)
    border.box(hw - bw, hw, -hd + bw, hd - bw, 6, 13, 0.5)
    reg("deck_border", border, "deck_dark")
    pav = MD()
    x0, x1, y0, y1 = -hw + bw, hw - bw, -hd + bw, hd - bw
    row = 0
    y = y0
    while y < y1 - 1.0:
        h = min(45.0, y1 - y)
        off = 45.0 if row % 2 else 0.0
        x = x0 - off
        while x < x1 - 1.0:
            a, c = max(x0, x), min(x1, x + 90.0)
            if c - a > 5.0 and h > 5.0:
                pav.box(a + 0.5, c - 0.5, y + 0.5, y + h - 0.5, 6, 12, 0.0)
            x += 90.0
        y += 45.0
        row += 1
    reg("deck_pave", pav, "pave")

    # ---- glass windbreak: U-shoe, post, 3 cm glass, capped steel top rail, warm under-rail strip
    shoe = MD()
    shoe.box(-50, 50, -4, 4, 0, 3, 0.4)
    shoe.box(-50, 50, -4, -1.6, 3, 13, 0.4)
    shoe.box(-50, 50, 1.6, 4, 3, 13, 0.4)
    reg("rail_shoe", shoe, "darkmetal")
    reg("rail_post", MD().box(-3, 3, -3, 3, 0, 112, 0.8).box(-6, 6, -6, 6, 0, 2, 0.5), "darkmetal")
    reg("rail_glass", MD().box(-50, 50, -1.5, 1.5, 0, 101, 0.0), "glass")
    reg("rail_top", MD().box(-50, 50, -4.5, 4.5, 0, 7, 2.0), "steel")
    reg("rail_led", MD().box(-50, 50, -3, 3, 0, 1.5, 0.0), "bulb_warm")
    reg("gate_cap", MD().box(-5, 5, -5, 5, 0, 8, 1.0), "bulb_warm")

    # ---- dance floor: black rim frame with LED nosing, dark plinth, pale tiles, lit seams
    W, D, t = 1000.0, 800.0, 40.0
    edge = MD()
    edge.box(-W / 2 - t, W / 2 + t, -D / 2 - t, -D / 2, 0, 24, 1.5)
    edge.box(-W / 2 - t, W / 2 + t, D / 2, D / 2 + t, 0, 24, 1.5)
    edge.box(-W / 2 - t, -W / 2, -D / 2, D / 2, 0, 24, 1.5)
    edge.box(W / 2, W / 2 + t, -D / 2, D / 2, 0, 24, 1.5)
    reg("dfl_edge", edge, "black")
    reg("dfl_plinth", MD().box(-W / 2 - 2, W / 2 + 2, -D / 2 - 2, D / 2 + 2, 0, 20, 0.5), "darkmetal")
    reg("dfl_tile", MD().box(-98, 98, -98, 98, 0, 2, 0.6), "stonewhite")
    reg("dfl_seam", strip(1.0, 50.0, 0, 0.5), "bulb_warm")
    reg("dfl_nose", strip(50.0, 0.6, 0, 12.0), "glow_warm")

    # ---- DJ booth
    reg("dj_riser", MD().box(-600, 600, -160, 160, 0, 25, 1.5), "deck")
    reg("dj_riser_nose", strip(50.0, 1.0, 0, 5.0), "neon_cyan")
    reg("dj_base", MD().box(-400, 400, -40, 40, 0, 100, 1.0), "black")
    reg("dj_top", MD().box(-430, 430, -55, 55, 0, 10, 3.0), "stonewhite")
    reg("dj_front", strip(50.0, 1.0, 0, 50.0), "glow_warm")
    reg("dj_mixer", MD().box(-50, 50, -40, 40, 0, 20, 1.0), "darkmetal")
    reg("dj_knob", MD().lathe(0, 0, [(0, 2.5), (2, 2.5), (3, 1.8)], 10), "brass")
    reg("dj_fader", MD().box(-3, 3, -1, 1, 0, 1.2, 0.0), "black")
    reg("dj_platter", MD().lathe(0, 0, [(0, 17), (2, 17), (3, 14), (3, 10), (5, 10), (5, 4), (6, 4)], 28),
        "darkmetal")
    reg("dj_label", MD().lathe(0, 0, [(0, 5.5), (1, 5.5)], 20), "bulb_amber")
    reg("dj_wall_post", MD().box(-7, 7, -7, 7, 0, 320, 0.8), "black")
    reg("dj_wall", MD().box(-600, 600, -6, 6, 0, 320, 1.0), "black")
    reg("dj_wall_cap", MD().box(-620, 620, -15, 15, 0, 10, 2.0), "brass")
    reg("dj_glow", MD().box(-540, 540, -1, 1, 0, 240, 0.0), "warmglass")
    reg("dj_stool_seat", MD().lathe(0, 0, [(0, 24), (6, 24), (8, 22), (10, 16)], 20), "fabric_navy")
    reg("dj_stool_post", MD().cyl(0, 0, 0, 68, 3.5, 12), "steel")
    reg("dj_stool_foot", MD().lathe(0, 0, [(0, 16), (1.5, 16), (2.0, 13)], 20), "steel")

    # ---- speaker stack (drivers face local -y)
    reg("spk_plinth", MD().box(-75, 75, -65, 65, 0, 4, 1.0), "darkmetal")
    reg("spk_cab", MD().box(-65, 65, -50, 50, 0, 210, 2.0), "black")
    reg("spk_cone", MD().disc_y(-50.0, 0.0, 30.0, 7.0, 24.0), "darkmetal")
    reg("spk_dust", MD().disc_y(-57.0, 0.0, 12.0, 5.0, 5.0), "black")
    reg("spk_strip", MD().box(-50, 50, -1, 1, 0, 10, 0.0), "glow_warm")

    # ---- long bar
    reg("bar_pad", MD().box(-180, 180, -550, 550, 0, 8, 1.0), "stone")
    reg("bar_post", MD().box(-8, 8, -8, 8, 0, 312, 0.6), "black")
    reg("bar_collar", MD().box(-11, 11, -11, 11, 0, 12, 0.5), "brass")
    reg("bar_roof", MD().box(-210, 210, -600, 600, 0, 16, 1.0), "darkmetal")
    base = MD().box(-40, 40, -500, 500, 0, 104, 1.0)
    for i in range(20):               # reeded counter front
        y = -475.0 + i * 50.0
        base.box(-41.0, -40.0, y - 1.0, y + 1.0, 6.0, 98.0, 0.2)
    reg("bar_base", base, "darkmetal")
    reg("bar_top", MD().box(-55, 55, -540, 540, 0, 10, 3.0), "stonewhite")
    reg("bar_led", MD().box(-4, 4, -50, 50, 0, 6, 0.0), "bulb_warm")
    reg("bar_rail", MD().box(-2, 2, -50, 50, 0, 4, 2.0), "brass")
    reg("bar_rail_post", MD().cyl(0, 0, 0, 88, 2.0, 10), "brass")
    reg("bar_stool_seat", MD().lathe(0, 0, [(0, 24), (6, 24), (8, 22), (10, 16)], 20), "fabric_teal")
    reg("bar_stool_post", MD().cyl(0, 0, 0, 78, 3.5, 12), "steel")
    reg("bar_stool_foot", MD().lathe(0, 0, [(0, 16), (1.5, 16), (2.0, 13)], 20), "steel")
    reg("bar_tap", MD().cyl(0, 0, 0, 26, 2.4, 12), "brass")
    reg("bar_tap_head", MD().box(-4, 4, -4, 4, 0, 12, 1.0), "black")
    reg("back_glow", MD().box(-3, 3, -400, 400, 0, 200, 0.0), "litwarm")
    reg("back_shelf", MD().box(-30, 30, -400, 400, 0, 6, 1.0), "darkmetal")
    reg("back_bottle", MD().lathe(0, 0, [(0, 4.2), (1, 4.6), (13, 4.6), (16, 2.6), (17, 1.6), (23, 1.6)], 14),
        "bottle")
    reg("bar_menu_leg", MD().box(-5, 5, -5, 5, 0, 150, 0.6), "darkmetal")
    reg("bar_menu", MD().box(-150, 150, -4, 4, 0, 110, 1.0), "black")
    reg("bar_fascia", MD().box(-5, 5, -500, 500, 0, 70, 0.8), "black")
    reg("bar_fascia_neon", MD().box(-1, 1, -50, 50, 0, 4, 0.0), "neon_pink")
    reg("bar_pendant_rod", MD().cyl(0, 0, 0, 40, 0.9, 8), "black")
    reg("bar_pendant", MD().lathe(0, 0, [(0, 10), (5, 10), (9, 6), (11, 3), (12, 1.5)], 16, top=True), "bulb_warm")

    # ---- beam-light truss rig
    reg("rig_post", MD().box(-9, 9, -9, 9, 0, 420, 0.8), "black")
    reg("rig_foot", MD().box(-22, 22, -22, 22, 0, 14, 1.0), "darkmetal")
    reg("rig_collar", MD().box(-12, 12, -12, 12, 0, 12, 0.6), "brass")

    def truss_md(length, w, h, step=55.0):
        md = MD()
        half = length / 2.0
        n = max(2, int(round(length / step)))
        st = length / n
        for sy in (-w / 2.0, w / 2.0):
            md.bar((-half, sy, 0.0), (half, sy, 0.0), 4.0)
            md.bar((-half, sy, h), (half, sy, h), 4.0)
            for i in range(n):
                x0, x1 = -half + i * st, -half + (i + 1) * st
                if i % 2:
                    md.bar((x0, sy, 0.0), (x1, sy, h), 3.0, up=(0.0, 1.0, 0.0))
                else:
                    md.bar((x0, sy, h), (x1, sy, 0.0), 3.0, up=(0.0, 1.0, 0.0))
                md.bar((x1, sy, 0.0), (x1, sy, h), 3.0, up=(0.0, 1.0, 0.0))
        for i in range(0, n + 1, 2):
            x = -half + i * st
            md.bar((x, -w / 2.0, 0.0), (x, w / 2.0, 0.0), 3.0)
            md.bar((x, -w / 2.0, h), (x, w / 2.0, h), 3.0)
        return md
    reg("rig_beam_x", truss_md(1320.0, 30.0, 30.0), "black")
    reg("rig_beam_y", truss_md(1120.0, 30.0, 30.0), "black")
    reg("rig_head_base", MD().box(-13, 13, -13, 13, 0, 6, 0.8), "darkmetal")
    reg("rig_head_arm", MD().box(-2.5, 2.5, -2.5, 2.5, 0, 22, 0.4), "darkmetal")
    reg("rig_can", MD().lathe(0, 0, [(0, 9), (14, 9), (16, 7), (16, 2)], 18), "black")
    reg("rig_lens", MD().disc(0, 0, 0, 8.0, 18, -1.0), "neon_cyan")
    reg("rig_glow", MD().disc(0, 0, 0, 12.0, 18, -1.0), "uplight")

    # ---- lounge
    reg("sofa_base", MD().box(-110, 110, -42, 42, 0, 45, 3.0), "black")
    reg("sofa_arm", MD().box(-12, 12, -30, 42, 45, 70, 3.0), "black")
    reg("sofa_back", MD().box(-110, 110, -42, -24, 45, 105, 3.0), "black")
    reg("sofa_cushion", MD().box(-100, 100, -24, 36, 0, 18, 4.0), "fabric_cream")
    reg("sofa_backpad", MD().box(-100, 100, -4, 4, 0, 42, 3.0), "fabric_cream")
    reg("sofa_pillow", MD().box(-20, 20, -6, 6, 0, 36, 5.0), "fabric_navy")
    reg("rug", MD().box(-170, 170, -120, 120, 0, 0.5, 0.2), "fabric_navy")
    reg("rug_inner", MD().box(-158, 158, -108, 108, 0, 0.6, 0.2), "fabric_sage")
    reg("ctab_top", MD().box(-65, 65, -32, 32, 0, 6, 1.0), "stonewhite")
    reg("ctab_leg", MD().box(-3, 3, -3, 3, 0, 36, 0.5), "darkmetal")
    reg("ctab_glass", MD().lathe(0, 0, [(0, 7), (2, 7), (3, 6), (10, 6), (12, 4)], 16), "glass")
    reg("chair_leg", MD().box(-3, 3, -3, 3, 0, 30, 0.5), "darkmetal")
    reg("chair_rail", MD().box(-89, 89, -2.5, 2.5, 0, 6, 0.5), "steel")
    reg("chair_deck", MD().box(-75, 75, -29, 29, 0, 6, 1.0), "black")
    reg("chair_pad", MD().box(-71, 71, -26, 26, 0, 7, 2.0), "fabric_cream")
    reg("chair_backpost", MD().box(-2.5, 2.5, -2.5, 2.5, 0, 30, 0.4), "steel")
    reg("chair_backslat", MD().box(-15, 15, -26, 26, 0, 5, 0.6), "black")
    reg("chair_backpad", MD().box(-13, 13, -23, 23, 0, 3, 0.8), "fabric_cream")
    reg("chair_pillow", MD().box(-13, 13, -22, 22, 0, 12, 3.0), "fabric_navy")

    # ---- planter: dark plinth, lit reveal, stone body, soil
    reg("plant_plinth", MD().box(-58, 58, -58, 58, 0, 4, 0.5), "deck_dark")
    reg("plant_neon", MD().box(-59, 59, -59, 59, 0, 2, 0.0), "neon_cyan")
    reg("plant_wall", MD().box(-60, 60, -60, 60, 0, 36, 2.0), "planter")
    reg("plant_soil", MD().box(-48, 48, -48, 48, 0, 5, 0.5), "soil")

    # ---- festoon, gate sign
    reg("fest_post", MD().box(-4, 4, -4, 4, 0, 310, 0.8), "black")
    reg("fest_cap", MD().box(-6, 6, -6, 6, 0, 6, 0.5), "brass")
    reg("fest_wire", MD().box(-50, 50, -0.5, 0.5, -0.5, 0.5, 0.0), "black")
    reg("fest_holder", MD().cyl(0, 0, 0, 3.5, 1.2, 8), "black")
    reg("fest_bulb", MD().lathe(0, 0, [(0, 1.2), (2, 3.2), (4, 3.6), (6, 3.0), (7, 1.5), (8, 1.2)], 12), "bulb_warm")
    reg("gate_sign_leg", MD().box(-5, 5, -5, 5, 0, 70, 0.6), "darkmetal")
    reg("gate_sign", MD().box(-180, 180, -4, 4, 0, 58, 1.0), "black")
    reg("gate_neon", MD().box(-180, 180, -1, 1, 0, 4, 0.0), "neon_cyan")


def mesh_asset(name):
    """Create (or rebuild) ASSETS/name from PARTS[name]'s MD. The material comes from the ISM component."""
    md = PARTS[name][0]
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError(f"could not create mesh {path}")
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(md.v))
    d.reserve_new_vertex_instances(len(md.v))
    d.reserve_new_triangles(len(md.t))
    vi = []
    for (x, y, z), (u, v) in zip(md.v, md.uv):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in oriented(md):
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    for _ in range(max(1, sm.get_num_sections(0)) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    MESHES[name] = sm
    return sm


def build_meshes():
    build_parts()
    tris = sum(len(md.t) for md, _mk in PARTS.values())
    for name in PARTS:
        mesh_asset(name)
    for key, (_mk, path) in EXT_PARTS.items():
        sm = unreal.load_asset(path)
        if sm is None:
            raise RuntimeError(f"existing mesh did not load: {path}")
        MESHES[key] = sm
    log(f"meshes: {len(PARTS)} real meshes built in {ASSETS} ({tris} triangles) plus "
        f"{len(EXT_PARTS)} existing project meshes; no engine primitives")


# ------------------------------------------------------------------ transforms / instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            try:
                base = _m.get_base_material()
            except Exception:  # noqa: BLE001
                continue
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "neon", "uplight", "warmglass", "litwarm", "bottle")


class Batch:
    """Queues instances by (part label, mesh, material), plus text signs and lights.
    flush() makes one ISM actor per queue. A club builds into its own Batch, merged
    only when the whole club succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def part(self, label, key, x, y, z, yaw=0.0, pitch=0.0, roll=0.0,
             sx=1.0, sy=1.0, sz=1.0, mk=None):
        if key in PARTS:
            mk = mk or PARTS[key][1]
        elif key in EXT_PARTS:
            mk = mk or EXT_PARTS[key][0]
        else:
            raise KeyError(f"part {key!r} is not in PARTS")
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, key, mk), []).append(
            xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, key, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{key}", MESHES[key], M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_text_mat = [None, True, False]  # (asset, use_neon_first, tried)


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    if not _text_mat[2]:
        _text_mat[2] = True
        neon_first = _text_mat[1]
        for path in ((TEXT_NEON, TEXT_MAT) if neon_first else (TEXT_MAT, TEXT_NEON)):
            if eal.does_asset_exist(path):
                _text_mat[0] = unreal.load_asset(path)
                if _text_mat[0] is not None:
                    break
    if _text_mat[0] is not None:
        try:
            c.set_editor_property("text_material", _text_mat[0])
        except Exception:  # noqa: BLE001
            pass
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (+x at yaw 0), ly left (+y at yaw 0), z up from oz."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def part(self, label, key, lx, ly, z, yaw=0.0, pitch=0.0, roll=0.0,
             sx=1.0, sy=1.0, sz=1.0, mk=None):
        x, y = self.world(lx, ly)
        self.b.part(label, key, x, y, self.oz + z, self.yaw + yaw, pitch, roll, sx, sy, sz, mk)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def world_bbox(cx, cy, yaw, w, d):
    """(x0, x1, y0, y1) of a w x d footprint centred at cx, cy and turned by yaw."""
    r = math.radians(yaw)
    ex = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    ey = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - ex, cx + ex, cy - ey, cy + ey


# ------------------------------------------------------------------ small parts
def shrub_at(f, rng, lx, ly, z0, scale=0.8):
    x, y = f.world(lx, ly)
    f.b.part("shrub", "shrub_ext", x, y, f.oz + z0, yaw=rng.uniform(0.0, 360.0),
             sx=scale * rng.uniform(0.9, 1.15), sy=scale * rng.uniform(0.9, 1.15),
             sz=scale * rng.uniform(0.9, 1.15), mk="shrub")
    bump("shrubs")


def planter_box(f, rng, lx, ly, z0, neon):
    """A low stone planter on a dark plinth with a lit reveal, soil and a shrub."""
    f.part("plant_plinth", "plant_plinth", lx, ly, z0)
    f.part("plant_neon", "plant_neon", lx, ly, z0 + 4.0, mk=neon)
    f.part("plant_wall", "plant_wall", lx, ly, z0 + 6.0)
    f.part("plant_soil", "plant_soil", lx, ly, z0 + 42.0)
    shrub_at(f, rng, lx, ly, z0 + 47.0, scale=rng.uniform(0.7, 0.95))
    bump("planters")


def sofa(f, lx, ly, z0, yaw):
    """A low lounge sofa: dark frame and arms, cream seat and back pads, navy and sage pillows."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.part("sofa_base", "sofa_base", 0.0, 0.0, 0.0)
    for sx in (-98.0, 98.0):
        sf.part("sofa_arm", "sofa_arm", sx, 0.0, 45.0)
    sf.part("sofa_back", "sofa_back", 0.0, 0.0, 0.0)
    sf.part("sofa_cushion", "sofa_cushion", 0.0, 0.0, 45.0)
    sf.part("sofa_backpad", "sofa_backpad", 0.0, -16.0, 63.0)
    sf.part("sofa_pillow", "sofa_pillow", -70.0, -10.0, 63.0)
    sf.part("sofa_pillow", "sofa_pillow", 70.0, -10.0, 63.0, yaw=0.0, mk="fabric_sage")
    bump("sofas")


def coffee_table(f, lx, ly, z0):
    f.part("rug", "rug", lx, ly, z0)
    f.part("rug_inner", "rug_inner", lx, ly, z0 + 0.5)
    f.part("ctab_top", "ctab_top", lx, ly, z0 + 36.0)
    for sx in (-52.0, 52.0):
        for sy in (-22.0, 22.0):
            f.part("ctab_leg", "ctab_leg", lx + sx, ly + sy, z0)
    f.part("ctab_glass", "ctab_glass", lx, ly, z0 + 42.0)
    bump("coffee tables")


def lounge_chair(f, lx, ly, z0, yaw):
    """A low sling lounge chair facing local +x."""
    lf = f.sub(lx, ly, yaw, z0)
    for sx in (-72.0, 72.0):
        for sy in (-26.0, 26.0):
            lf.part("chair_leg", "chair_leg", sx, sy, 0.0)
    for sy in (-26.0, 26.0):
        lf.part("chair_rail", "chair_rail", 0.0, sy, 28.0)
    lf.part("chair_deck", "chair_deck", 18.0, 0.0, 32.0)
    lf.part("chair_pad", "chair_pad", 22.0, 0.0, 38.0)
    for sx, sz in ((-62.0, 48.0), (-84.0, 62.0), (-106.0, 76.0)):
        for sy in (-26.0, 26.0):
            lf.part("chair_backpost", "chair_backpost", sx, sy, 30.0, sz=(sz + 5.0 - 30.0) / 30.0)
        lf.part("chair_backslat", "chair_backslat", sx, 0.0, sz)
        lf.part("chair_backpad", "chair_backpad", sx, 0.0, sz + 5.0)
    lf.part("chair_pillow", "chair_pillow", -106.0, 0.0, 84.0)
    bump("lounge chairs")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=60.0, step=65.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.part("fest_wire", "fest_wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
               yaw=math.degrees(math.atan2(dy, dx)), pitch=math.degrees(math.atan2(dz, hl)),
               sx=math.hypot(hl, dz) / 100.0)
    for i, p in enumerate(pts[1:-1]):
        b.part("fest_holder", "fest_holder", p[0], p[1], p[2] - 2.0)
        b.part("fest_bulb", "fest_bulb", p[0], p[1], p[2] - 9.0,
               mk="bulb_warm" if i % 3 else "bulb_amber")
    bump("festoon spans")


# ------------------------------------------------------------------ club pieces
def dance_floor(f, lx, ly, neon):
    """The lit dance floor: black rim with an LED nosing, dark plinth, pale tiles with emissive
    seams. 1000 x 800 cm of tiles inside a 1080 x 880 rim."""
    df = f.sub(lx, ly, 0.0)
    W, D, t = 1000.0, 800.0, 40.0
    df.part("dfl_edge", "dfl_edge", 0.0, 0.0, 0.0)
    df.part("dfl_plinth", "dfl_plinth", 0.0, 0.0, 0.0)
    for i in range(5):
        for j in range(4):
            df.part("dfl_tile", "dfl_tile", -400.0 + i * 200.0, -300.0 + j * 200.0, 20.0)
    for j in (1, 2, 3):
        df.part("dfl_seam", "dfl_seam", 0.0, -400.0 + j * 200.0, 22.0, yaw=90.0, sy=9.96, mk=neon)
    for i in (1, 2, 3, 4):
        for (a, c) in ((-398.0, -201.0), (-199.0, -1.0), (1.0, 199.0), (201.0, 398.0)):
            df.part("dfl_seam", "dfl_seam", -500.0 + i * 200.0, (a + c) / 2.0, 22.0,
                    sy=(c - a) / 100.0, mk="bulb_warm")
    df.part("dfl_nose", "dfl_nose", 0.0, D / 2 + t + 0.6, 8.0, sx=(W + 2 * t) / 100.0)
    df.part("dfl_nose", "dfl_nose", 0.0, -D / 2 - t - 0.6, 8.0, sx=(W + 2 * t) / 100.0)
    df.part("dfl_nose", "dfl_nose", W / 2 + t + 0.6, 0.0, 8.0, yaw=90.0, sx=(D + 2 * t) / 100.0)
    df.part("dfl_nose", "dfl_nose", -W / 2 - t - 0.6, 0.0, 8.0, yaw=90.0, sx=(D + 2 * t) / 100.0)
    bump("dance floors")


def speaker_stack(f, lx, ly, yaw, z=0.0):
    """A speaker stack angled to face the dance floor: dark cabinet, cone drivers on the baffle,
    a glowing status strip. yaw turns the front toward the floor."""
    sf = f.sub(lx, ly, yaw, z)
    sf.part("spk_plinth", "spk_plinth", 0.0, 0.0, 0.0)
    sf.part("spk_cab", "spk_cab", 0.0, 0.0, 4.0)
    for zi in (60.0, 115.0, 165.0):
        sf.part("spk_cone", "spk_cone", 0.0, 0.0, zi)
        sf.part("spk_dust", "spk_dust", 0.0, 0.0, zi)
    sf.part("spk_strip", "spk_strip", 0.0, -51.0, 190.0)
    bump("speaker stacks")


def dj_booth(f, lx, ly, dj_name, neon):
    """The raised DJ booth at the north end: 25 cm riser, counter with a lit front panel,
    two platters and a mixer, back glow wall with the DJ's lit name, speaker stacks."""
    jf = f.sub(lx, ly, 0.0)
    jf.part("dj_riser", "dj_riser", 0.0, 0.0, 0.0)
    jf.part("dj_riser_nose", "dj_riser_nose", 0.0, -161.0, 20.0, sx=12.0, mk=neon)
    jf.part("dj_base", "dj_base", 0.0, -50.0, 25.0)
    jf.part("dj_top", "dj_top", 0.0, -50.0, 125.0)
    jf.part("dj_front", "dj_front", 0.0, -91.0, 55.0, sx=7.4)
    jf.part("dj_mixer", "dj_mixer", 0.0, -50.0, 135.0)
    for i in range(4):
        jf.part("dj_knob", "dj_knob", -30.0 + i * 20.0, -50.0, 155.0)
    for sx in (-15.0, 15.0):
        jf.part("dj_fader", "dj_fader", sx, -50.0, 155.0)
    for sx in (-180.0, 180.0):
        jf.part("dj_platter", "dj_platter", sx, -50.0, 135.0)
        jf.part("dj_label", "dj_label", sx, -50.0, 141.0)
    for px in (-560.0, 560.0):
        jf.part("dj_wall_post", "dj_wall_post", px, 140.0, 25.0)
    jf.part("dj_wall", "dj_wall", 0.0, 146.0, 25.0)
    jf.part("dj_glow", "dj_glow", 0.0, 139.5, 75.0)
    jf.text("dj_name", dj_name, 0.0, 130.0, 215.0, 30.0, (255, 236, 205), yaw=270.0)
    jf.part("dj_wall_cap", "dj_wall_cap", 0.0, 140.0, 345.0)
    jf.light("dj_light", 0.0, 0.0, 315.0, 50.0, 1000.0)
    speaker_stack(jf, -500.0, -100.0, 55.0, z=25.0)
    speaker_stack(jf, 500.0, -100.0, 305.0, z=25.0)
    for sx in (-250.0, 250.0):
        jf.part("dj_stool_seat", "dj_stool_seat", sx, 80.0, 93.0)
        jf.part("dj_stool_post", "dj_stool_post", sx, 80.0, 25.0)
        jf.part("dj_stool_foot", "dj_stool_foot", sx, 80.0, 25.0)
    bump("DJ booths")


def long_bar(f, lx, ly, bar_name, neon):
    """The long bar along the east side, long axis along y: stone deck pad, counter with
    stools and brass rail facing the floor (west), back bar with lit bottles and taps,
    a menu board, and a lit fascia name facing the dancers."""
    bf = f.sub(lx, ly, 0.0)
    bf.part("bar_pad", "bar_pad", 0.0, 0.0, 0.0)
    for px in (-170.0, 170.0):        # pad corners: clear of the counter (x -165..-55), the back bar and the stools
        for py in (-530.0, 530.0):
            bf.part("bar_post", "bar_post", px, py, 8.0)
            bf.part("bar_collar", "bar_collar", px, py, 300.0)
    bf.part("bar_roof", "bar_roof", 0.0, 0.0, 320.0)
    bf.part("bar_base", "bar_base", -110.0, 0.0, 8.0)
    bf.part("bar_top", "bar_top", -110.0, 0.0, 112.0)
    bf.part("bar_led", "bar_led", -152.0, 0.0, 106.0, sy=10.0)
    for sy in range(-450, 451, 150):
        bf.part("bar_rail_post", "bar_rail_post", -160.0, float(sy), 8.0)
    bf.part("bar_rail", "bar_rail", -160.0, 0.0, 96.0, sy=10.0)
    for i in range(4):
        sy = -375.0 + i * 250.0
        bf.part("bar_stool_seat", "bar_stool_seat", -200.0, sy, 86.0)
        bf.part("bar_stool_post", "bar_stool_post", -200.0, sy, 8.0)
        bf.part("bar_stool_foot", "bar_stool_foot", -200.0, sy, 8.0)
    for i in range(3):
        sy = -150.0 + i * 150.0
        bf.part("bar_tap", "bar_tap", -110.0, sy, 122.0)
        bf.part("bar_tap_head", "bar_tap_head", -110.0, sy, 148.0)
    bf.part("back_glow", "back_glow", 153.5, 0.0, 60.0)
    for zi in (130.0, 195.0):
        bf.part("back_shelf", "back_shelf", 120.0, 0.0, zi)
        for i in range(10):
            sy = -351.0 + i * 78.0 + (20.0 if int(zi) % 2 else 0.0)
            mk = "bottle" if (i + int(zi)) % 3 else "glass"
            bf.part("back_bottle", "back_bottle", 120.0, sy, zi + 6.0, mk=mk)
    for mx in (-100.0, 100.0):
        bf.part("bar_menu_leg", "bar_menu_leg", mx, 600.0, 0.0)
    bf.part("bar_menu", "bar_menu", 0.0, 600.0, 150.0)
    bf.text("bar_menu_t", "BEER WINE SPRITZ", 0.0, 594.0, 205.0, 14.0, (255, 236, 205), yaw=270.0)
    bf.part("bar_fascia", "bar_fascia", -196.0, 0.0, 250.0)
    bf.text("bar_name", bar_name, -203.0, 0.0, 285.0, 22.0, (255, 236, 205), yaw=180.0)
    bf.part("bar_fascia_neon", "bar_fascia_neon", -201.5, 0.0, 314.0, sy=10.0, mk=neon)
    for sx in (-100.0, 100.0):
        for sy in (-400.0, 0.0, 400.0):
            bf.part("bar_pendant_rod", "bar_pendant_rod", sx, sy, 280.0)
            bf.part("bar_pendant", "bar_pendant", sx, sy, 268.0)
    bf.light("bar_light", -50.0, 0.0, 270.0, 50.0, 1000.0)
    bump("long bars")


def beam_rig(f, lx, ly, neon):
    """Four truss posts with real box-truss cross beams over the dance floor and moving-head
    cans with emissive lenses (the beam lights; the glow is emissive, plus the club lights)."""
    rf = f.sub(lx, ly, 0.0)
    for px in (-650.0, 650.0):
        for py in (-550.0, 550.0):
            rf.part("rig_post", "rig_post", px, py, 0.0)
            rf.part("rig_foot", "rig_foot", px, py, 0.0)
            rf.part("rig_collar", "rig_collar", px, py, 400.0)
    for py in (-550.0, 550.0):
        rf.part("rig_beam_x", "rig_beam_x", 0.0, py, 420.0)
    for px in (-650.0, 650.0):
        rf.part("rig_beam_y", "rig_beam_y", px, 0.0, 420.0, yaw=90.0)
    for px in (-350.0, 0.0, 350.0):
        for py in (-550.0, 550.0):
            rf.part("rig_head_base", "rig_head_base", px, py, 414.0)
            for sy in (-10.0, 10.0):
                rf.part("rig_head_arm", "rig_head_arm", px, py + sy, 392.0)
            rf.part("rig_can", "rig_can", px, py, 392.0)
            rf.part("rig_lens", "rig_lens", px, py, 391.5, mk=neon)
            rf.part("rig_glow", "rig_glow", px, py, 388.5)
    rf.light("rig_light", 0.0, 0.0, 380.0, 55.0, 1300.0)
    bump("beam rigs")


# ------------------------------------------------------------------ one club
def build_club(b, cx, cy, gz, yaw, name, dj_name, bar_name, neon, rng):
    """The whole club on its deck: windbreaks, dance floor, DJ booth, bar, lounges, rig."""
    f = Frame(b, cx, cy, gz, yaw)

    # deck
    f.part("deck_sub", "deck_sub", 0.0, 0.0, 0.0)
    f.part("deck_pave", "deck_pave", 0.0, 0.0, 0.0)
    f.part("deck_border", "deck_border", 0.0, 0.0, 0.0)

    # glass windbreaks round the deck edge; south side has a 150 cm gate gap (roof-stair access)
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    inset = 12.0
    rhw, rhd = hw - inset, hd - inset
    gw = 75.0
    runs = [
        ((rhw, -rhd), (rhw, rhd)),
        ((-rhw, rhd), (rhw, rhd)),
        ((-rhw, -rhd), (-rhw, rhd)),
        ((-rhw, -rhd), (-gw, -rhd)),
        ((gw, -rhd), (rhw, -rhd)),
    ]
    seen_posts = set()

    def put_post(px, py):
        key = (round(px), round(py))
        if key not in seen_posts:
            f.part("rail_post", "rail_post", px, py, 13.0)
            seen_posts.add(key)

    for p0, p1 in runs:
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        if ln < 1.0:
            continue
        n = max(1, int(round(ln / 145.0)))
        pts = [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n) for i in range(n + 1)]
        for (px, py) in pts:
            put_post(px, py)
        ya = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        for a2, c2 in zip(pts[:-1], pts[1:]):
            mx, my = (a2[0] + c2[0]) / 2.0, (a2[1] + c2[1]) / 2.0
            seg = math.hypot(c2[0] - a2[0], c2[1] - a2[1]) - 8.0
            if seg < 4.0:
                continue
            f.part("rail_shoe", "rail_shoe", mx, my, 13.0, yaw=ya, sx=seg / 100.0)
            f.part("rail_glass", "rail_glass", mx, my, 18.0, yaw=ya, sx=seg / 100.0)
            f.part("rail_led", "rail_led", mx, my, 117.5, yaw=ya, sx=seg / 100.0)
            f.part("rail_top", "rail_top", mx, my, 119.0, yaw=ya, sx=seg / 100.0)
    for gx in (-gw, gw):
        f.part("gate_cap", "gate_cap", gx, -rhd, 125.0)

    dz = 12.0  # furniture stands on the paver tops
    # Verified gaps (club-local rects): dance x -541..541, y -561..321; DJ riser
    # y 400..720, x -600..600; bar pad x 700..1060, y -650..450; rig posts x +-650.
    # Nothing overlaps; walkways stay clear between the pieces.
    dance_floor(f.sub(0.0, -120.0, 0.0, dz), 0.0, 0.0, neon)
    dj_booth(f.sub(0.0, 560.0, 0.0, dz), 0.0, 0.0, dj_name, neon)
    long_bar(f.sub(880.0, -100.0, 0.0, dz), 0.0, 0.0, bar_name, neon)
    beam_rig(f.sub(0.0, -120.0, 0.0, dz), 0.0, 0.0, neon)

    # lounge cluster west of the floor: sofas facing the floor (east), coffee table between
    sofa(f, -870.0, 80.0, dz, 270.0)
    sofa(f, -870.0, -370.0, dz, 270.0)
    coffee_table(f, -690.0, -145.0, dz)
    # one more chair in the free north-west corner, facing the dance floor (south)
    lounge_chair(f, -700.0, 640.0, dz, 270.0)

    # planters: north-west and south-west corners plus the free south-east corner
    planter_box(f, rng, -950.0, 680.0, dz, neon)
    planter_box(f, rng, -950.0, -700.0, dz, neon)
    planter_box(f, rng, 950.0, -700.0, dz, neon)

    # festoon strings over the deck between four slim posts
    for (px, py) in ((-1000.0, 600.0), (1000.0, 600.0), (-1000.0, -600.0), (1000.0, -600.0)):
        f.part("fest_post", "fest_post", px, py, 12.0)
        f.part("fest_cap", "fest_cap", px, py, 318.0)
    wx0, wy0 = f.world(-1000.0, 600.0)
    wx1, wy1 = f.world(1000.0, 600.0)
    festoon(b, wx0, wy0, gz + dz + 310.0, wx1, wy1, gz + dz + 310.0)
    wx2, wy2 = f.world(-1000.0, -600.0)
    wx3, wy3 = f.world(1000.0, -600.0)
    festoon(b, wx2, wy2, gz + dz + 310.0, wx3, wy3, gz + dz + 310.0)

    # lit club name over the DJ wall is the main sign; one more small deck sign by the gate
    for sx in (100.0, 400.0):
        f.part("gate_sign_leg", "gate_sign_leg", sx, -rhd + 20.0, 0.0)
    f.part("gate_sign", "gate_sign", 250.0, -rhd + 30.0, dz)
    f.text("club_name", name, 250.0, -rhd + 24.0, dz + 29.0, 22.0, (255, 236, 205), yaw=270.0)
    f.part("gate_neon", "gate_neon", 250.0, -rhd + 30.0, dz + 60.0)
    f.light("club_light", 0.0, -100.0, dz + 300.0, 50.0, 1100.0)
    bump("clubs", 1)


# ------------------------------------------------------------------ roof finding
_IGN = []


def roof_at(clear, x, y, ignore):
    """(top z, actor label) under x, y, looking past HLOD stand-ins, hidden actors and own prefix."""
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                    unreal.Vector(x, y, -20000.0),
                                                    unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                    True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label() or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def support_ok(clear, prefix, cx, cy, yaw, z, host_label):
    """Dense trace grid over the club deck plus a 2 m ring: every sample must land on the
    same host roof actor at the one height, so parapet tops and slab edges reject."""
    pts = []
    ap = 200.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    for i in range(9):
        t = i / 8.0
        pts.append((-hw - ap + (SITE_W + 2 * ap) * t, -hd - ap))
        pts.append((-hw - ap + (SITE_W + 2 * ap) * t, hd + ap))
        pts.append((-hw - ap, -hd - ap + (SITE_D + 2 * ap) * t))
        pts.append((hw + ap, -hd - ap + (SITE_D + 2 * ap) * t))
    lx = -hw + 100.0
    while lx <= hw - 99.0:
        ly = -hd + 100.0
        while ly <= hd - 99.0:
            pts.append((lx, ly))
            ly += 250.0
        lx += 250.0
    ignore = list(_IGN)
    for (gx, gy) in pts:
        wx, wy = rel(cx, cy, yaw, gx, gy)
        zn, who = roof_at(clear, wx, wy, ignore)
        if zn is None or abs(zn - z) > FLAT_TOL or who != host_label:
            return False, (wx, wy, zn, who)
    return True, None


def scan_strip(clear):
    """Flat free osoux_ hotel roofs over the Strip rows S4/S5."""
    cands = []
    base_ignore = list(_IGN)
    for y0, y1 in ((OP.ROWS_OUT["S4"][0], OP.ROWS_OUT["S4"][1]),
                   (OP.ROWS_OUT["S5"][0], OP.ROWS_OUT["S5"][1])):
        x = -52330.0
        while x < -7330.0:
            y = float(y0) + 1500.0
            while y < float(y1) - 1000.0:
                z, who = roof_at(clear, x, y, list(base_ignore))
                if z is not None and z >= CP.G + ROOF_MIN_UP and who.startswith("osoux_"):
                    good = 0
                    for k in range(8):
                        a = math.radians(k * 45.0)
                        zn, w2 = roof_at(clear, x + 320.0 * math.cos(a), y + 320.0 * math.sin(a),
                                         list(base_ignore))
                        if zn is not None and abs(zn - z) <= FLAT_TOL and w2 == who:
                            good += 1
                    if good >= 6:
                        cands.append((z, x, y, who))
                y += 1500.0
            x += 1500.0
    cands.sort(key=lambda c: (-c[0], c[1], c[2]))
    log(f"strip roof candidates: {len(cands)} flat osoux_ points at least 14 m up")
    return cands


def scan_neon(clear, blocks, lot_z):
    """Flat free bxet_ tower roofs on the east pad (never the NE globe block)."""
    cands = []
    base_ignore = list(_IGN)
    for b in blocks:
        if b["name"] not in ("SW", "SE", "NW"):
            continue
        x = b["x0"] + 2000.0
        while x < b["x1"] - 2000.0:
            y = b["y0"] + 2000.0
            while y < b["y1"] - 2000.0:
                z, who = roof_at(clear, x, y, list(base_ignore))
                if z is not None and z >= lot_z + ROOF_MIN_UP and who.startswith("bxet_"):
                    good = 0
                    for k in range(8):
                        a = math.radians(k * 45.0)
                        zn, w2 = roof_at(clear, x + 320.0 * math.cos(a), y + 320.0 * math.sin(a),
                                         list(base_ignore))
                        if zn is not None and abs(zn - z) <= FLAT_TOL and w2 == who:
                            good += 1
                    if good >= 6:
                        cands.append((z, x, y, who))
                y += 1000.0
            x += 1000.0
    cands.sort(key=lambda c: (-c[0], c[1], c[2]))
    log(f"neon roof candidates: {len(cands)} flat bxet_ points at least 14 m over the lot")
    return cands


def pick_spots(clear, cands, yaw_fn, want):
    """Centre-out validation of roof candidates into club spots. Returns [(z, x, y, host)]."""
    picks = []
    for (z, x, y, who) in cands:
        if len(picks) >= want:
            break
        if any(math.hypot(x - px, y - py) < MIN_SEP for _, px, py, _ in picks):
            continue
        yaw = yaw_fn(x, y)
        ok, _bad = support_ok(clear, None, x, y, yaw, z, who)
        if not ok:
            continue
        bx0, bx1, by0, by1 = world_bbox(x, y, yaw, SITE_W, SITE_D)
        if not clear.is_clear(bx0, bx1, by0, by1, z + 1.0, z + CHECK_H,
                              margin=ROOF_MARGIN, what=f"rooftop club at ({x:.0f},{y:.0f},{z:.0f})"):
            continue
        picks.append((z, x, y, who))
    return picks


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    build_meshes()              # real meshes in the job folder, before anything is destroyed
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    log("pass moves: " + "; ".join(PASS_MOVES))

    global _IGN
    _IGN = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]

    try:
        with open(BLOCKS_JSON, encoding="utf-8") as fh:
            data = json.load(fh)
        blocks = data["blocks"]
        lot_z = float(data.get("levels", {}).get("lot_top", -3720.0))
    except Exception as e:  # noqa: BLE001
        log(f"neon blocks not loaded ({e}): neon clubs skipped")
        blocks, lot_z = [], -3720.0

    # The whole east pad sits inside city_clear's coarse bay-water rectangle, so the
    # clearance needs allow_water=True the way hang_neon.py uses it; the Strip has no
    # water and is unaffected.
    clear = CC.Clearance(own_prefix=P, allow_water=True, log=log)
    batch = Batch()
    built = []  # (area, cx, cy, z)

    # --- Strip clubs (Vegas look): face the boulevard (view +y on S4, -y on S5) ---
    try:
        strip_cands = scan_strip(clear)
    except Exception as e:  # noqa: BLE001
        log(f"strip roof scan failed ({e}): no strip clubs")
        strip_cands = []

    def strip_yaw(x, y):
        return 0.0 if y < -48000.0 else 180.0

    strip_picks = pick_spots(clear, strip_cands, strip_yaw, 2)
    for idx, (rz, rx, ry, _who) in enumerate(strip_picks):
        yaw = strip_yaw(rx, ry)
        name, dj, bar, neon = CLUB_NAMES[idx], DJ_NAMES[idx], BAR_NAMES[idx], NEONS[idx]
        rng = random.Random(63500 + idx)
        local = Batch()
        try:
            build_club(local, rx, ry, rz, yaw, name, dj, bar, neon, rng)
        except Exception as e:  # noqa: BLE001
            log(f"club FAILED on strip roof at ({rx:.0f},{ry:.0f}): {e}\n{traceback.format_exc()[-1200:]}")
            continue
        bx0, bx1, by0, by1 = world_bbox(rx, ry, yaw, SITE_W, SITE_D)
        clear.claim(bx0, bx1, by0, by1, rz + 1.0, rz + CHECK_H)
        batch.merge(local)
        built.append(("strip", rx, ry, rz))
        log(f"built {name} on strip roof at ({rx:.0f},{ry:.0f},{rz:.0f}) yaw {yaw:.0f}")

    # --- Neon clubs (teal/pink look): face the district centre (32000, 1000) ---
    def neon_yaw(x, y):
        return math.degrees(math.atan2(1000.0 - y, 32000.0 - x)) - 90.0

    try:
        neon_cands = scan_neon(clear, blocks, lot_z) if blocks else []
    except Exception as e:  # noqa: BLE001
        log(f"neon roof scan failed ({e}): no neon clubs")
        neon_cands = []
    neon_picks = [p for p in pick_spots(clear, neon_cands, neon_yaw, 2)
                  if all(math.hypot(p[1] - bx, p[2] - by) >= MIN_SEP for _, bx, by, _ in built)]
    for k, (rz, rx, ry, _who) in enumerate(neon_picks):
        idx = len(built)
        if idx >= MAX_CLUBS:
            break
        yaw = neon_yaw(rx, ry)
        name, dj, bar, neon = CLUB_NAMES[idx], DJ_NAMES[idx], BAR_NAMES[idx], NEONS[idx]
        rng = random.Random(63500 + idx)
        local = Batch()
        try:
            build_club(local, rx, ry, rz, yaw, name, dj, bar, neon, rng)
        except Exception as e:  # noqa: BLE001
            log(f"club FAILED on neon roof at ({rx:.0f},{ry:.0f}): {e}\n{traceback.format_exc()[-1200:]}")
            continue
        bx0, bx1, by0, by1 = world_bbox(rx, ry, yaw, SITE_W, SITE_D)
        clear.claim(bx0, bx1, by0, by1, rz + 1.0, rz + CHECK_H)
        batch.merge(local)
        built.append(("neon", rx, ry, rz))
        log(f"built {name} on neon roof at ({rx:.0f},{ry:.0f},{rz:.0f}) yaw {yaw:.0f}")

    batch.flush()
    log(f"clubs built: {len(built)}/{MAX_CLUBS} " +
        (", ".join(f"{CLUB_NAMES[i]} ({a} {x:.0f},{y:.0f})" for i, (a, x, y, _z) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log("ERROR: fewer than 2 clubs built; job 635 asks for rooftop clubs on the Strip AND the Neon District")
    if not built:
        log("ERROR: no club built at all")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
