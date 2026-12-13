"""hang_sports_r: hangout layer for the Sports Quarter, ring 2 southwest (job 277 of the office swarm).

SWARM.md job table, row 277, word for word:
"| 277 | `hang_sports_r` | Hangout layer (add-only): Sports Quarter: sports bar patios, a rooftop watch lounge with a beer garden by the stadium | `hspx_` | `City/Hangout/Sports` | 114, 252 (PC order | open (re-issued Dec 13 12:50 UTC: the earlier claim never handed in) |"

SWARM.md, "Hangout layer (265-289, Dec 13): add-only", the parts that bind this job, word for word:
"Ryan's design rule (top of this file): a utopia loaded with places to hang out, added in everywhere, nothing torn
out. One job per district, plus downtown rooftops and a bay beach club. Each script is
`unreal/Scripts/hang_<key>.py`."
"Rules for every hangout job:
- **Additions only.** Destroy only your own prefix first. Never destroy, move or hide another job's actors. Find
space with `city_clear.Clearance(own_prefix="<prefix>")`: empty lots, plaza edges, wide sidewalks (keep at least
3 m of clear walking width), waterfronts and roofs. Keep clear of lanes, crossings, doors, stairs, the tram line and
the River Walk walkways. A district with no room logs that and ends cleanly.
- **Each place is somewhere you'd want to sit and talk:** seating clusters (lounge sofas, bar stools at a counter,
dining tables), a bar with a back-bar and lit bottles, warm light (string lights, lanterns, uplights, fire pits),
shade (umbrellas, pergolas, awnings), planting (palms, planters), glass rails on any edge over 1 m high, and a lit
name sign with an invented name. Meshes built at run time the way the other photoreal scripts do it; no engine
cubes, no people, no real brands, no browns on facades.
- **Roofs** (Athens-style views): find them with a downward trace the way `city_rooftops.py` does. Use a flat free
roof at least 12 m x 12 m and at least 15 m up, keep 4 m from rooftop plant (`rtopx_`), cranes, helipads and
hatches, and put a glass rail round the edge. Never on Ryan's tower (the clearance check's protected area).
- **Mix the looks** by district theme ...
- Aim for 6 to 12 places per district where space allows, at least two of them on a roof or with a water or skyline
view. Log each place and where it went.
- Self-review passes per `RULES.md` before handing in. No final pass (Ryan's hold)."

Ryan (Dec 13, top of SWARM.md), word for word: "We need to remember this needs to be utopia. Tons of places to hang
out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas + Miami + bougie Chicago + Rodeo
drive + Hawaii paradise ... all loaded with places to hang out and enjoy the ambiance of that place while talking
to others. This is a virtual world!"

The Sports Quarter's own brief (SWARM.md 114, built by r2_sports.py, prefix sptx_): "one stadium (oval bowl, tiered
seats, roof ring, floodlight masts, lit concourse), sports bar rows with big lit screens and patios, a rec centre
with glass gym fronts, practice fields with real line markings and fences, an aquatic centre with a glass hall over
the pools." This job matches that look: dark metal, steel, glass, pale stone, team-colour cloth (invented teams
only), warm light, green planting. No browns anywhere.

What it builds (label prefix hspx_, folder City/Hangout/Sports): up to 10 hangout places in the Sports Quarter
blocks (E-I x S7-S8, outskirts_plan.DISTRICTS_RING2["sports"], centre (-84000, -85500)), each found at run time
with city_clear.Clearance and skipped (logged) when the spot is blocked, steep, wet or has no ground:
- sports bar patios (ground, up to 5): a stone deck, a freestanding big-screen wall with a stepped bezel and a lit
  face, a bar with back-bar shelves and bottles, stools and barrel tables, dining tables with umbrellas, a lounge
  sofa set, team banners, festoon lights, planters.
- rooftop watch lounges (roofs, up to 2): only on a flat free roof found by a downward trace the way
  city_rooftops.py finds roofs - a 14 m x 12 m footprint traced flat on an sptx_ slab at least 15 m above the
  streets around its block, checked with a 4 m clearance margin. Glass rails on every open edge, a big screen,
  a bar with stools, lounge sofas facing the screen and the view, a fire pit, planters, festoon lights.
- beer gardens by the stadium (ground, up to 3): a big stone deck, long beer tables with benches, a bar with a
  back-bar, two fire pits with chairs round them, team banners, a freestanding lit name sign, festoon posts and
  sagging festoon spans, planters, warm lights.
Ground candidates are tried in a fixed priority order per block (gardens first on stadium, park and practice-field
blocks, then bar patios everywhere). Every footprint stays inside its Sports Quarter block, stands on
clear.ground() (the deck top sits 2 cm above the highest sampled ground, with a stone skirt closing the low
side), is checked with is_clear() and claimed after. A district with no room logs that and ends cleanly.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with hspx_, and nothing else. It hides
  nothing (this job lists no hide-not-delete actors) and never moves, rotates, rescales or re-materials another
  job's actor.
- Every piece it places is a mesh built here at run time in memory (the MD/chamfered-box recipe of
  city_rooftops.py and street_life.py, assets SM_Hspx_* in /Game/City/Hangout/Sports), placed by instancing: one
  InstancedStaticMeshComponent actor per part across the district. No engine shape is left: even the 1 cm
  festoon wire between two bulb points is a generated drum mesh (photoreal pass, below), never a visible block.
- Materials are existing assets only, loaded before anything is destroyed, so a missing material stops the run
  with the old hspx_ build intact. No people, no real brands, invented names and invented teams only, no browns.
- Real point lights are few (two or three per place) and cast no shadows; bulbs, coals, glow strips, screen faces
  and lantern glass are emissive materials.

Run in the live editor (PC session only, after jobs 114 r2_sports and 252 cl_sports_boxes, in PC order):
    py "Scripts/hang_sports_r.py"
Log: hang_sports_r.txt next to this script.
Model: Muse Spark 1.3

Photoreal pass (job 480 `pass_hang_sports`, Dec 13; edits this script in place, same hspx_ prefix, same folder,
same places found the same way, same seeds - the script on main is hang_sports_r.py): the festoon wire's engine
cylinder is now a generated drum mesh; the lit screen face sits recessed 2 cm behind a stepped frame bezel
instead of as a slab proud of the bezel; planter lips are hollow stone coping round visible soil instead of
solid slabs burying it (and the canopy rim is closed); bottle glass no longer casts shadows. Fixes for pieces
plainly floating or overlapping: festoon bulbs hung 2 cm below their holders; the lantern head floated 4 cm
over its pole with its corner posts clear of the pole top; glass rail panels stopped 2 cm short of the top
rail; the stool foot ring floated inside the splayed legs and its back posts started outside the seat; the
counter stone body floated 10 cm at the bartender side and its foot-rail brackets started in front of the
stone between the front slats; name and team lettering floated 3-6 cm off its boards; the under-crown glow
strip hung 1 cm below the back-bar crown. Moves, all logged in the hand-in: the first beer-garden fire pit's
side chairs turned to face it (they faced away); the rooftop south planter bed moved east clear of the bar
back-bar upright it embedded in; the beer-garden end planter beds moved inboard clear of the banner posts
they buried; the beer-garden lantern moved out of the back-bar shelves its pole rose through; the rooftop
side glass rails inset 10 cm so their shoes no longer hang off the deck edge; the rooftop long planter bed
moved north off the deck edge and out of the glass rail; beer-garden benches moved from under the table
ends to its sides and the two outer beer tables dropped (their tops overlapped the next tables' by 90 cm).
Unused bark/screen-white materials dropped; the bump() counter no longer double-counts a first call.
"""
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "hspx_"
FOLDER = "City/Hangout/Sports"
ASSETS = "/Game/City/Hangout/Sports"
THEME = "sports"
MAX_PLACES = 10

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
SG = "/Game/City/Signage/"
SH = "/Game/City/Shops/"

# Existing materials only. Every path was checked against unreal/Content on this branch. A key with nothing
# loadable stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "stone": [SF + "MI_SF_Stone"],
    "stone_white": [SF + "MI_SF_PaleStone"],
    "pavers": [LX + "M_Lifex_PaverField"],
    "table_top": [LX + "M_Lifex_TableTop"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "screen": [SG + "M_SGN_GlowCool"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "sofa_grey": ["/Game/Materials/Lobby/M_Lobby_SofaGrey"],
    "fabric_grey": ["/Game/Floors89/V2/M_F89V2_FabricGrey"],
    "cream_cloth": [LX + "M_Lifex_UmbCream"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "leaf_shrub": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "umb_cream": [LX + "M_Lifex_UmbCream"],
    "umb_navy": [LX + "M_Lifex_UmbNavy"],
    "awning_red": [LX + "M_Lifex_AwningRed"],
    "awning_teal": [LX + "M_Lifex_AwningTeal"],
    "awning_gold": [LX + "M_Lifex_AwningGold"],
    "awning_sage": [LX + "M_Lifex_UmbSage"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern"],
    "bottle": [SF + "MI_SF_Bottle"],
}

NAMES = {
    "bar": ["The Full Whistle", "Extra Time Tavern", "The Corner Flag", "Stoppage Time Bar",
            "The Terrace Taproom", "Ninety Minutes", "The Away End", "Sudden Death Social",
            "The Hat-Trick House", "Matchday & Malt"],
    "roof": ["The Skybox Lounge", "Top Corner Terrace", "The Floodlight Club", "Aerial View Rooms",
             "The Commentary Box", "High Press Rooftop"],
    "garden": ["The Fan Meadow", "Tailgate Gardens", "The Supporters Yard", "Pitchside Park Bar",
               "The Grandstand Garden", "Victory Lawn"],
}
_NAME_I = {"bar": 0, "roof": 0, "garden": 0}

# Invented teams only (never a real club). a: banner cloth, b: umbrella cloth, c: trim.
TEAMS = [
    {"name": "NORTH DOCK UNITED", "a": "umb_navy", "b": "umb_cream", "c": "steel"},
    {"name": "SALT YARD FC", "a": "awning_red", "b": "umb_cream", "c": "brass"},
    {"name": "MERIDIAN ROVERS", "a": "awning_teal", "b": "umb_cream", "c": "steel"},
    {"name": "COPPERGATE CITY", "a": "awning_gold", "b": "umb_navy", "c": "brass"},
    {"name": "STORMWALL XI", "a": "awning_sage", "b": "umb_cream", "c": "steel"},
    {"name": "IRONWORKS ATHLETIC", "a": "umb_navy", "b": "awning_red", "c": "brass"},
]
_TEAM_I = [0]


def next_name(kind):
    i = _NAME_I[kind]
    _NAME_I[kind] += 1
    lst = NAMES[kind]
    if i < len(lst):
        return lst[i]
    return "%s No. %d" % (lst[i % len(lst)], i // len(lst) + 1)


def next_team():
    t = TEAMS[_TEAM_I[0] % len(TEAMS)]
    _TEAM_I[0] += 1
    return t


# ================================================================== shared kit
LOG = []
COUNT = {}
SKIPPED = []
PLACES = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

CYL = "/Engine/BasicShapes/Cylinder"
DISTRICT = None        # (x0, x1, y0, y1) of the Sports Quarter blocks, set in run()


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before anything is destroyed."""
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
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ generated meshes (city_rooftops MD recipe)
FLIP = True      # triangle winding of the generated meshes (as street_life.py / city_rooftops.py)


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
    """Raw mesh data (copied from city_rooftops.py): every triangle keeps how it should face, so the builders
    below need not care about winding. Local frame: x forward (the guest's front), y left, z up from the floor."""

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
        """A box with every edge chamfered by e (hard edges catch a thin line of light)."""
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        e = max(0.0, min(e, sx / 2.2, sy / 2.2, sz / 2.2))
        a, b, c = sx / 2.0, sy / 2.0, sz / 2.0
        A, B, C = a - e, b - e, c - e
        o = ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0)
        face = ("away", o)

        def P(x, y, z):
            return (o[0] + x, o[1] + y, o[2] + z)
        for s in (-1.0, 1.0):
            self.quad([P(s * a, -B, -C), P(s * a, B, -C), P(s * a, B, C), P(s * a, -B, C)], face)
            self.quad([P(-A, s * b, -C), P(A, s * b, -C), P(A, s * b, C), P(-A, s * b, C)], face)
            self.quad([P(-A, -B, s * c), P(A, -B, s * c), P(A, B, s * c), P(-A, B, s * c)], face)
        if e <= 0.0:
            return self
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                self.quad([P(s1 * a, s2 * B, -C), P(s1 * A, s2 * b, -C),
                           P(s1 * A, s2 * b, C), P(s1 * a, s2 * B, C)], face)
                self.quad([P(s1 * a, -B, s2 * C), P(s1 * A, -B, s2 * c),
                           P(s1 * A, B, s2 * c), P(s1 * a, B, s2 * C)], face)
                self.quad([P(-A, s1 * b, s2 * C), P(-A, s1 * B, s2 * c),
                           P(A, s1 * B, s2 * c), P(A, s1 * b, s2 * C)], face)
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                for s3 in (-1.0, 1.0):
                    i = [self._vert(P(s1 * a, s2 * B, s3 * C)), self._vert(P(s1 * A, s2 * b, s3 * C)),
                         self._vert(P(s1 * A, s2 * B, s3 * c))]
                    self.t.append((i[0], i[1], i[2], face))
        return self

    def bar(self, p0, p1, w, h=None, up=(0.0, 0.0, 1.0)):
        """A straight bar of w x h section from p0 to p1 (a strut, a rail, a leg)."""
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
        """A smooth round wall through prof [(z, r)] bottom to top; top/bottom caps on request."""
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

    def annulus(self, cx, cy, z, ro, ri, n=48, up=1.0):
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            self.quad([(cx + ri * c0, cy + ri * s0, z), (cx + ro * c0, cy + ro * s0, z),
                       (cx + ro * c1, cy + ro * s1, z), (cx + ri * c1, cy + ri * s1, z)], ("dir", (0.0, 0.0, up)))
        return self

    def ring_bars(self, cx, cy, z, r, w, n=24):
        """A wire ring of n straight bars (a stool foot ring, a fire-pit grate rim)."""
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1.04) / n
            self.bar((cx + r * math.cos(a0), cy + r * math.sin(a0), z),
                     (cx + r * math.cos(a1), cy + r * math.sin(a1), z), w)
        return self


def _spheroid(md, cx, cy, cz, rx, rz, n=14, steps=6):
    """A squashed sphere (a shrub blob, a cushion mass, coals) round a vertical axis, closed top and bottom."""
    prof = []
    for i in range(steps + 1):
        t = -1.0 + 2.0 * i / steps
        prof.append((cz + rz * t, max(0.8, rx * math.sqrt(max(0.0, 1.0 - t * t)))))
    return md.lathe(cx, cy, prof, n, top=True, bottom=True)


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


MESHES = {}            # key -> (static mesh asset, material key)


def mesh_asset(key, md, mk):
    """The static mesh asset ASSETS/SM_Hspx_<key> from an MD (city_rooftops' recipe, one material slot)."""
    name = "SM_Hspx_" + key
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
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
    MESHES[key] = (sm, mk)
    return sm


def _box(md, x0, x1, y0, y1, z0, z1, e=1.5):
    return md.box(x0, x1, y0, y1, z0, z1, e)


def _sofa(width):
    """(body, cushions, pillows, legs) MDs for a lounge sofa (width 210) or armchair (width 104), facing +x.
    Side faces step in 1-2 cm course to course (base, arms, back), so no two faces are coplanar."""
    hw = width / 2.0
    body = MD()
    _box(body, -42, 42, -(hw - 1), hw - 1, 12, 42, 3)                       # seat base
    _box(body, -45, 40, hw - 23, hw, 12, 68, 3)                            # arms, 1 cm wider than the base
    _box(body, -45, 40, -hw, -(hw - 23), 12, 68, 3)
    _box(body, -48, -28, -hw - 1, hw + 1, 12, 92, 3)                        # back, 1 cm wider still
    _box(body, -50, -30, -hw - 1, hw + 1, 84, 98, 4)                        # top roll over the back
    cush = MD()
    inner = hw - 25
    if width > 150:
        _box(cush, -26, 38, -inner, -4, 40, 53, 4)
        _box(cush, -26, 38, 4, inner, 40, 53, 4)
        backs = (-42.0, 42.0)
        backw = 38.0
    else:
        _box(cush, -26, 38, -inner, inner, 40, 53, 4)
        backs = (0.0,)
        backw = 22.0
    bc = MD().box(-9, 9, -backw, backw, -23, 23, 4)
    for by in backs:
        cush.add(bc, (-19, by, 70), pitch=-13.0)
    pil = MD()
    pc = MD().box(-6, 6, -19, 19, -19, 19, 5)
    pil.add(pc, (-6, -inner + 22, 62), yaw=18.0, pitch=-18.0)
    if width > 150:
        pil.add(pc, (-6, inner - 22, 62), yaw=-15.0, pitch=-18.0)
    legs = MD()
    for sx in (-32.0, 32.0):
        for sy in (-(hw - 17), hw - 17):
            legs.cyl(sx, sy, 0, 14, 3.5, 12, top=True, bottom=True)
    return body, cush, pil, legs


def build_meshes():
    """Every hangout mesh, built once (SM_Hspx_*). Local frame: +x is the way the piece faces, base at z 0."""
    # lounge seating
    for kind, width in (("sofa", 210.0), ("arm", 104.0)):
        body, cush, pil, legs = _sofa(width)
        mesh_asset(f"{kind}_body", body, "sofa_grey")
        mesh_asset(f"{kind}_cush", cush, "fabric_grey")
        mesh_asset(f"{kind}_pillow", pil, "cream_cloth")
        mesh_asset(f"{kind}_legs", legs, "dark_metal")
    # coffee table: pale stone top, dark legs and shelf
    t = MD()
    _box(t, -32, 32, -62, 62, 40, 46, 2)
    mesh_asset("coffee_top", t, "stone_white")
    t = MD()
    for sx in (-26.0, 26.0):
        for sy in (-52.0, 52.0):
            _box(t, sx - 2.5, sx + 2.5, sy - 2.5, sy + 2.5, 0, 41, 0.8)
    _box(t, -26, 26, -52, 52, 10, 14, 1.0)
    mesh_asset("coffee_legs", t, "dark_metal")
    # dining table: stone disc top on a turned dark pedestal
    t = MD()
    t.lathe(0, 0, [(62, 44), (68, 57), (73, 58)], 28, top=True, bottom=True)
    mesh_asset("dining_top", t, "table_top")
    t = MD()
    t.lathe(0, 0, [(0, 30), (5, 30), (10, 12), (58, 9), (64, 20)], 20, top=True, bottom=True)
    mesh_asset("dining_base", t, "dark_metal")
    # bistro chair, facing +x: dark frame, grey seat pad
    t = MD()
    _box(t, -22, 22, -21, 21, 44, 48, 1.5)
    for sx, sy in ((-19, -17), (-19, 17), (19, -17), (19, 17)):
        top = (-21, sy * 16 / 17.0, 88) if sx < 0 else (17, sy * 16 / 17.0, 46)
        t.bar((sx, sy, 0), top, 3.0)
    _box(t, -24, -21, -19, 19, 66, 75, 1.0)
    _box(t, -24, -21, -19, 19, 80, 89, 1.0)
    mesh_asset("chair_frame", t, "dark_metal")
    t = MD()
    _box(t, -19, 19, -18, 18, 47, 52, 2)
    mesh_asset("chair_pad", t, "fabric_grey")
    # bar counters (stone body, pale top, dark panelled front, brass foot rail), per length
    for L in (700, 500, 300):
        t = MD()
        # photoreal fix: the stone body started at z10, floating over the bartender side (only the front
        # base plate reached the floor); it now stands 2 cm off the deck on the dark plinth plate
        _box(t, -35, 35, -L / 2, L / 2, 2, 102, 2)
        mesh_asset(f"counter{L}_stone", t, "stone")
        t = MD()
        _box(t, -48, 48, -L / 2 - 15, L / 2 + 15, 100, 109, 2)
        mesh_asset(f"counter{L}_top", t, "stone_white")
        t = MD()
        _box(t, 30, 37, -L / 2 + 10, L / 2 - 10, 0, 14, 1.0)
        y = -L / 2 + 60
        while y <= L / 2 - 55:
            _box(t, 34, 37.5, y - 3, y + 3, 20, 94, 0.8)
            y += 100.0
        mesh_asset(f"counter{L}_dark", t, "dark_metal")
        t = MD()
        t.bar((52, -L / 2 + 30, 24), (52, L / 2 - 30, 24), 3.5)
        for yy in (-L / 4, 0.0, L / 4):
            # photoreal fix: brackets started at the slat face (x37), floating in the gaps between slats;
            # they now start inside the stone front (x35) so every bracket is anchored
            t.bar((33, yy, 24), (52, yy, 24), 2.5)
        mesh_asset(f"counter{L}_brass", t, "brass")
    # back-bars: dark uprights and back panel, pale shelves (tops at 71/121/171/221)
    for L in (700, 500, 300):
        t = MD()
        for sy in (-1.0, 1.0):
            y = sy * (L / 2 - 25)
            _box(t, -16, 16, y - 6, y + 6, 0, 232, 1.5)
        _box(t, -19, -16, -L / 2, L / 2, 30, 232, 1.0)
        _box(t, -22, 22, -L / 2 - 8, L / 2 + 8, 228, 240, 2)
        mesh_asset(f"backbar{L}_dark", t, "dark_metal")
        t = MD()
        for z in (66, 116, 166, 216):
            _box(t, -15, 17, -L / 2 + 16, L / 2 - 16, z, z + 5, 1.0)
        mesh_asset(f"backbar{L}_shelf", t, "stone_white")
    # bar stool: fabric seat, splayed dark legs, foot ring, low back (faces +x, backrest at -x)
    t = MD()
    t.lathe(0, 0, [(44, 20), (54, 21), (60, 17)], 20, top=True, bottom=True)
    mesh_asset("stool_seat", t, "fabric_grey")
    t = MD()
    for sx, sy in ((-14, -14), (-14, 14), (14, -14), (14, 14)):
        t.bar((sx * 19 / 14.0, sy * 19 / 14.0, 0), (sx, sy, 47), 3.0)
    # photoreal fix: the foot ring was a 36 cm circle floating inside the splayed legs (23.9 cm radius at
    # z20); at r23.5 its bars meet the legs, and the back posts now start inside the seat's underside
    t.ring_bars(0, 0, 20, 23.5, 2.0, 20)
    for sy in (-14.0, 14.0):
        t.bar((-12, sy * 11 / 14.0, 44), (-20, sy * 13 / 14.0, 92), 2.8)
    _box(t, -23, -19, -16, 16, 82, 94, 1.5)
    mesh_asset("stool_frame", t, "dark_metal")
    # barrel table: round stone top on a dark drum (standing height 110)
    t = MD()
    t.lathe(0, 0, [(100, 40), (106, 46), (110, 46)], 24, top=True, bottom=True)
    mesh_asset("barrel_top", t, "table_top")
    t = MD()
    t.lathe(0, 0, [(0, 34), (6, 34), (96, 26), (100, 26)], 20, top=True, bottom=True)
    mesh_asset("barrel_drum", t, "dark_metal")
    # long beer table: pale top 300 x 90 on dark trestles; benches to match
    t = MD()
    _box(t, -45, 45, -150, 150, 72, 79, 2)
    mesh_asset("longtable_top", t, "table_top")
    t = MD()
    for sy in (-110.0, 110.0):
        _box(t, -34, 34, sy - 5, sy + 5, 0, 73, 1.5)
        _box(t, -40, 40, sy - 4, sy + 4, 60, 66, 1.0)
    _box(t, -30, 30, -110, 110, 44, 50, 1.5)
    mesh_asset("longtable_legs", t, "dark_metal")
    t = MD()
    _box(t, -22, 22, -150, 150, 44, 50, 2)
    mesh_asset("bench_top", t, "table_top")
    t = MD()
    for sy in (-110.0, 110.0):
        _box(t, -16, 16, sy - 4, sy + 4, 0, 45, 1.5)
    mesh_asset("bench_legs", t, "dark_metal")
    # big screen wall: black back box, stepped dark bezel, lit face recessed 2 cm, warm strip on top
    for W, H in ((660, 440), (440, 300)):
        t = MD()
        _box(t, -14, 0, -W / 2 - 14, W / 2 + 14, -14, H + 14, 2)
        mesh_asset(f"screen{W}_back", t, "black")
        t = MD()
        _box(t, 0, 12, -W / 2 - 8, W / 2 + 8, -8, H + 8, 1.5)
        # photoreal pass: the bezel step is now a frame of four bars round the face (inner edges 2 cm
        # over the face edges), so the lit face at x17-20 sits recessed 2 cm behind the frame front (x22)
        # instead of a slab stuck 4 cm proud of a solid bezel block
        _box(t, 12, 22, -W / 2 - 2, -W / 2 + 10, -2, H + 2, 1.0)
        _box(t, 12, 22, W / 2 - 10, W / 2 + 2, -2, H + 2, 1.0)
        _box(t, 12, 22, -W / 2 + 10, W / 2 - 10, -2, 10, 1.0)
        _box(t, 12, 22, -W / 2 + 10, W / 2 - 10, H - 10, H + 2, 1.0)
        mesh_asset(f"screen{W}_bezel", t, "dark_metal")
        t = MD()
        t.box(17, 20, -W / 2 + 8, W / 2 - 8, 8, H - 8, 0.4)
        mesh_asset(f"screen{W}_face", t, "screen")
        t = MD()
        t.box(20, 24, -W / 2 + 8, W / 2 - 8, H + 2, H + 8, 0.4)
        mesh_asset(f"screen{W}_strip", t, "glow_warm")
    # screen posts: two dark columns carrying the screen wall (per screen width)
    for W in (660, 440):
        t = MD()
        for sy in (-(W / 2 - 40), W / 2 - 40):
            _box(t, -16, 16, sy - 16, sy + 16, 0, 470 if W == 660 else 330, 2)
            t.cyl(0, sy, 0, 4, 30, 14, top=True, bottom=True)
        mesh_asset(f"screen{W}_posts", t, "dark_metal")
    # team banner: two slim posts with brass finials, a crossbar and a hanging team-colour cloth
    for mk in ("umb_navy", "awning_red", "awning_teal", "awning_gold", "awning_sage", "umb_cream"):
        t = MD()
        for sy in (-90.0, 90.0):
            _box(t, -5, 5, sy - 5, sy + 5, 0, 330, 1.0)
            t.cyl(0, sy, 330, 344, 7, 10, top=True, bottom=True)
        t.bar((-4, -90, 318), (-4, 90, 318), 4.0)
        mesh_asset(f"banner_posts_{mk}", t, "dark_metal")
        t = MD()
        # photoreal fix: the cloth stopped 4 cm below the crossbar (z316-320); it now reaches into the bar
        t.box(-2, 2, -78, 78, 120, 319, 0.4)
        mesh_asset(f"banner_cloth_{mk}", t, mk)
        t = MD()
        t.box(-3, 3, -78, 78, 106, 121, 0.4)
        mesh_asset(f"banner_hem_{mk}", t, "brass")
    # market umbrellas: weighted base, pole and finial (dark), octagonal canopy per colour
    t = MD()
    t.lathe(0, 0, [(0, 34), (6, 34), (10, 20)], 20, top=True, bottom=True)   # base r34: proud of a dining foot (r30)
    t.cyl(0, 0, 0, 252, 2.6, 12, top=True, bottom=True)
    t.lathe(0, 0, [(250, 4), (264, 4), (270, 1)], 12, top=True, bottom=False)
    mesh_asset("umb_pole", t, "dark_metal")
    for mk in ("umb_cream", "umb_navy"):
        t = MD()
        t.lathe(0, 0, [(226, 158), (238, 92), (248, 22), (254, 3)], 8, top=True, bottom=False)
        t.lathe(0, 0, [(225, 157), (237, 91), (247, 21), (253, 3)], 8, top=True, bottom=False, inner=True)
        # photoreal pass: close the 1 cm slit between the outer and inner canopy shells at the rim
        t.lathe(0, 0, [(225, 157), (226, 158)], 8, top=False, bottom=False)
        mesh_asset(f"umb_canopy_{mk}", t, mk)
    # planters: square (90), long (240 x 70), each stone body + hollow coping rim, soil, shrub, flowers
    t = MD()
    t.box(-45, 45, -45, 45, 0, 52, 2)
    # photoreal fix: the lip was a solid 100 x 100 slab burying the soil (and its top face read as stone);
    # the coping is now four rim pieces round an open top, with the soil visible 3 cm below the rim
    _box(t, -50, 50, 40, 50, 50, 60, 1.2)
    _box(t, -50, 50, -50, -40, 50, 60, 1.2)
    _box(t, 40, 50, -40, 40, 50, 60, 1.2)
    _box(t, -50, -40, -40, 40, 50, 60, 1.2)
    mesh_asset("planter_sq_stone", t, "planter")
    t = MD()
    t.box(-39, 39, -39, 39, 52, 57, 1)
    mesh_asset("planter_sq_soil", t, "soil")
    t = MD()
    _spheroid(t, 0, 0, 84, 34, 30)
    _spheroid(t, 18, 14, 74, 24, 22)
    _spheroid(t, -18, -14, 74, 24, 22)
    mesh_asset("planter_sq_shrub", t, "leaf_shrub")
    for mk in ("flower_w", "flower_r"):
        t = MD()
        offs = [(24, 20, 104), (-20, 14, 108), (6, -26, 106)] if mk == "flower_w" else \
            [(-24, -16, 102), (20, -14, 108), (-6, 26, 104)]
        for (x, y, z) in offs:
            _spheroid(t, x, y, z, 8, 7, n=10, steps=4)
        mesh_asset(mk, t, "flower_white" if mk == "flower_w" else "flower_red")
    t = MD()
    t.box(-35, 35, -120, 120, 0, 48, 2)
    # photoreal fix: as the square planter - hollow coping rim pieces instead of a solid slab over the soil
    _box(t, 30, 40, -126, 126, 46, 56, 1.2)
    _box(t, -40, -30, -126, 126, 46, 56, 1.2)
    _box(t, -30, 30, 114, 126, 46, 56, 1.2)
    _box(t, -30, 30, -126, -114, 46, 56, 1.2)
    mesh_asset("planter_long_stone", t, "planter")
    t = MD()
    t.box(-29, 29, -113, 113, 48, 53, 1)
    mesh_asset("planter_long_soil", t, "soil")
    t = MD()
    for yy in (-80, -28, 28, 80):
        _spheroid(t, 0, yy, 78, 30, 26)
    mesh_asset("planter_long_shrub", t, "leaf_shrub")
    # fire pit: stone ring (outer wall, rim annulus, inner wall), dark ash disc, glowing coals, grate
    t = MD()
    t.lathe(0, 0, [(0, 56), (44, 56), (50, 50)], 20, top=False, bottom=True)
    t.annulus(0, 0, 50, 50, 40, 20, up=1.0)
    t.lathe(0, 0, [(14, 40), (50, 40)], 20, top=False, bottom=False, inner=True)
    mesh_asset("firepit_stone", t, "stone")
    t = MD()
    t.disc(0, 0, 32, 41, 20, up=1.0)
    mesh_asset("firepit_ash", t, "black")
    t = MD()
    for (x, y, z) in ((0, 0, 40), (16, 10, 37), (-14, 12, 37), (10, -16, 38), (-16, -10, 38), (2, 20, 36),
                      (-4, -20, 36)):
        _spheroid(t, x, y, z, 13, 8, n=12, steps=4)
    mesh_asset("firepit_coals", t, "bulb_amber")
    t = MD()
    for yy in (-22, 0, 22):
        t.bar((-44, yy, 50), (44, yy, 50), 2.5)
    t.ring_bars(0, 0, 50, 46, 2.0, 24)
    mesh_asset("firepit_grate", t, "dark_metal")
    # lantern post: turned dark pole with framed glass lantern and cap; festoon post with a bulb finial
    t = MD()
    t.lathe(0, 0, [(0, 17), (6, 17), (10, 8), (292, 5.5), (300, 8)], 16, top=True, bottom=True)
    # photoreal fix: the lantern head floated (glass bottom at z304, pole top disc at z300 r8 clear of the
    # corner posts at r15.6); a centre stem now ties the pole top into the glass
    t.cyl(0, 0, 290, 312, 3.2, 12, top=True, bottom=True)
    for sx in (-11.0, 11.0):
        for sy in (-11.0, 11.0):
            _box(t, sx - 1.5, sx + 1.5, sy - 1.5, sy + 1.5, 302, 338, 0.6)
    t.lathe(0, 0, [(334, 26), (344, 18), (356, 2)], 16, top=True, bottom=False)
    t.disc(0, 0, 334, 26, 16, up=-1.0)                                        # the cap's soffit plate, facing down
    _spheroid(t, 0, 0, 360, 5, 6, n=10, steps=4)
    mesh_asset("lantern_post", t, "dark_metal")
    t = MD()
    t.box(-12, 12, -12, 12, 304, 336, 2)
    mesh_asset("lantern_glass", t, "lantern")
    t = MD()
    t.lathe(0, 0, [(0, 14), (5, 14), (9, 6), (408, 4.5), (416, 7)], 14, top=True, bottom=True)
    mesh_asset("festoon_post", t, "dark_metal")
    # festoon bulb and holder (bulb hangs below its origin); a finial bulb that sits on a post top
    t = MD()
    t.lathe(0, 0, [(-17, 1), (-13, 3.8), (-6, 4.2), (0, 2.2)], 12, top=True, bottom=True)
    mesh_asset("bulb", t, "bulb_warm")
    t = MD()
    t.lathe(0, 0, [(0, 1.5), (6, 4.5), (12, 4.0), (16, 1.5)], 12, top=True, bottom=True)
    mesh_asset("finial_bulb", t, "bulb_warm")
    t = MD()
    t.cyl(0, 0, -4, 2, 1.7, 10, top=True, bottom=True)
    mesh_asset("bulb_holder", t, "dark_metal")
    # tabletop dressing: bottle, goblet, candle on its dish
    t = MD()
    t.lathe(0, 0, [(0, 4.3), (15, 4.3), (19, 3.6), (26, 1.5), (29, 1.5), (31, 2.0)], 14, top=True, bottom=True)
    mesh_asset("bottle", t, "bottle")
    t = MD()
    t.lathe(0, 0, [(0, 3.6), (2, 3.6), (4, 1.2), (10, 1.2), (13, 2.2), (24, 4.8)], 14, top=True, bottom=True)
    mesh_asset("goblet", t, "glass")
    t = MD()
    t.lathe(0, 0, [(0, 6), (3, 6), (5, 4)], 14, top=True, bottom=True)
    mesh_asset("candle_dish", t, "dark_metal")
    t = MD()
    t.lathe(0, 0, [(4, 3.6), (10, 3.2)], 12, top=True, bottom=True)
    mesh_asset("candle", t, "bulb_amber")
    # name signs: black board with a brass bottom edge (centred on its origin), per length; a freestanding post pair
    for L in (560, 400):
        t = MD()
        t.box(-4, 4, -L / 2, L / 2, -28, 28, 2)
        mesh_asset(f"sign{L}_board", t, "black")
        t = MD()
        # photoreal fix: the brass band's bottom face was coplanar with the board's (flicker from below);
        # it now stops 1 cm short, leaving a black reveal under the band
        t.box(-4.6, 4.6, -L / 2, L / 2, -27, -20, 1.0)
        mesh_asset(f"sign{L}_brass", t, "brass")
    t = MD()
    for sy in (-140.0, 140.0):
        _box(t, -5, 5, sy - 5, sy + 5, 0, 150, 1.5)
        t.cyl(0, sy, 0, 3, 11, 12, top=True, bottom=True)
    _box(t, -6, 6, -152, 152, 138, 150, 1.5)
    mesh_asset("signpost_dark", t, "dark_metal")
    # glass rail segment, 275 cm along y: dark posts and shoe, steel top rail, glass panel
    t = MD()
    for yy in (-128.0, 128.0):
        _box(t, -4, 4, yy - 4, yy + 4, 0, 110, 1.0)
    _box(t, -5, 5, -137, 137, 0, 16, 1.0)
    mesh_asset("rail_dark", t, "dark_metal")
    t = MD()
    _box(t, -6, 6, -140, 140, 104, 112, 1.5)
    mesh_asset("rail_top", t, "steel")
    t = MD()
    # photoreal fix: the panel stopped at z102, 2 cm short of the top rail (z104-112); it now runs into the rail
    t.box(-1, 1, -132, 132, 14, 106, 0.4)
    mesh_asset("rail_glass", t, "glass")
    t = MD()
    _box(t, -5, 5, -5, 5, 0, 112, 1.5)
    mesh_asset("rail_post", t, "dark_metal")
    # decks: one stone slab mesh per place footprint (top at local z 0, 10 cm thick) plus the skirt strip
    for (w, d) in ((1800, 1200), (1400, 1200), (2200, 1600)):
        t = MD()
        t.box(-w / 2, w / 2, -d / 2, d / 2, -10, 0, 1.5)
        mesh_asset(f"deck{w}_{d}", t, "pavers")
    t = MD()
    t.box(-5, 5, -50, 50, -50, 17, 1.0)
    mesh_asset("skirt", t, "stone")
    # glow strip (a 100 cm chamfered strip, scaled along its length by instances)
    t = MD()
    t.box(-50, 50, -2, 2, -1, 1, 0.4)
    mesh_asset("strip_glow", t, "bulb_warm")
    # festoon wire drum: a generated 100 cm round bar centred on the origin (photoreal pass: replaces the
    # engine Cylinder, same centre, diameter and length the seg() transforms assumed)
    t = MD()
    t.cyl(0, 0, -50, 50, 50, 14, top=True, bottom=True)
    mesh_asset("wire_drum", t, "wire")
    log(f"meshes: {len(MESHES)} built in {ASSETS} (SM_Hspx_*)")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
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


NO_SHADOW = ("glow", "glass", "bulb", "lantern", "screen", "wire", "candle", "flower", "bottle")


class Batch:
    """Queues instances of the generated meshes (key -> mesh and material), plus festoon wire segments, the text
    signs and the point lights that go with them. flush() makes one ISM actor per part across the district."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def mesh(self, key, x, y, z, yaw=0.0, sx=1.0, sy=1.0, sz=1.0):
        if key not in MESHES:
            raise KeyError(f"mesh key {key!r} was not built")
        sm, mk = MESHES[key]
        self.q.setdefault((key, sm, mk), []).append(xform(x, y, z, yaw, 0.0, 0.0, sx, sy, sz))

    def seg(self, label, mk, p0, p1, r):
        """A 1 cm festoon wire: the generated wire drum (100 cm across and tall, centred) stretched between
        two world points - no engine shape (photoreal pass; r2_oldtown_life's fix 166 pattern)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.2:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        sm = MESHES["wire_drum"][0] if "wire_drum" in MESHES else CYL
        self.q.setdefault((label, sm, mk), []).append(
            xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                  yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: kv[0][0]):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(label, mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []
        return n


_TEXT_N = [0]
_LIGHT_N = [0]


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its front is local +x)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz (the deck top). Parts are placed by mesh origin."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def mesh(self, key, lx, ly, z=0.0, yaw=0.0, sx=1.0, sy=1.0, sz=1.0):
        x, y = self.world(lx, ly)
        self.b.mesh(key, x, y, self.oz + z, self.yaw + yaw, sx, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        _TEXT_N[0] += 1
        self.b.text(f"sign_{_TEXT_N[0]}_{label}", text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        _LIGHT_N[0] += 1
        self.b.light(f"light_{_LIGHT_N[0]}", x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ small pieces (all in a Frame, z from the deck)
def put_all(f, keys, lx=0.0, ly=0.0, z=0.0, yaw=0.0, sx=1.0, sy=1.0, sz=1.0):
    """Place every mesh of a multi-material piece at one spot."""
    for k in keys:
        f.mesh(k, lx, ly, z, yaw, sx, sy, sz)


def sofa_set(f, lx, ly, yaw):
    """A two-seat lounge sofa facing local +x of its turn, with cushions, throw pillows and legs."""
    sf = f.sub(lx, ly, yaw)
    put_all(sf, ("sofa_body", "sofa_cush", "sofa_pillow", "sofa_legs"))
    bump("sofas")


def armchair_set(f, lx, ly, yaw):
    sf = f.sub(lx, ly, yaw)
    put_all(sf, ("arm_body", "arm_cush", "arm_pillow", "arm_legs"))
    bump("armchairs")


def coffee_table_set(f, lx, ly, yaw):
    tf = f.sub(lx, ly, yaw)
    put_all(tf, ("coffee_top", "coffee_legs"))
    bump("coffee tables")


def chair_set(f, lx, ly, yaw):
    cf = f.sub(lx, ly, yaw)
    put_all(cf, ("chair_frame", "chair_pad"))
    bump("bistro chairs")


def dining_set(f, lx, ly, yaw, rng, umbrella=None):
    """A round dining table (stone disc on a turned pedestal) with a candle, a bottle and goblets on top, three
    bistro chairs facing it, and an umbrella over the middle if asked."""
    tf = f.sub(lx, ly, yaw)
    put_all(tf, ("dining_top", "dining_base"))
    put_all(tf, ("candle_dish", "candle"), 18, 12, 73)
    tf.mesh("bottle", -14, -18, 73, yaw=rng.uniform(0, 360))
    tf.mesh("goblet", 16, -20, 73)
    tf.mesh("goblet", -6, 22, 73)
    for a in (90.0, 210.0, 330.0):
        aa = a + rng.uniform(-8, 8)
        cx, cy = rel(0, 0, aa, 82, 0)
        chair_set(tf, cx, cy, aa + 180.0)
    if umbrella:
        put_all(tf, ("umb_pole", f"umb_canopy_{umbrella}"))
    bump("dining tables")
    return tf


def lounge_set(f, lx, ly, yaw):
    """Sofa facing +x, a stone coffee table in front of it, and an armchair facing the sofa."""
    lf = f.sub(lx, ly, yaw)
    sofa_set(lf, 0, 0, 0)
    coffee_table_set(lf, 118, 0, 0)
    armchair_set(lf, 238, 0, 180.0)
    bump("lounge clusters")


def bar_set(f, lx, ly, yaw, L, name, rng):
    """A sports bar counter: a stone counter with a pale top, dark panelled front and brass foot rail; stools
    along it; a back-bar behind with pale shelves of bottles, glow strips under the shelves and the lit name
    board over it. Local +x is the guest side (the counter front faces +x)."""
    bf = f.sub(lx, ly, yaw)
    put_all(bf, (f"counter{L}_stone", f"counter{L}_top", f"counter{L}_dark", f"counter{L}_brass"))
    n_stool = max(2, int(L // 150))
    for i in range(n_stool):
        sy = -L / 2 + 90 + (L - 180) * i / max(1, n_stool - 1)
        put_all(bf, ("stool_seat", "stool_frame"), 128, sy, 0, yaw=180.0 + rng.uniform(-6, 6))
    bb = bf.sub(-185, 0, 0)
    put_all(bb, (f"backbar{L}_dark", f"backbar{L}_shelf"))
    for shelf_top in (71, 121, 171, 221):
        nb = max(3, int(L // 85))
        for i in range(nb):
            by = -L / 2 + 60 + (L - 120) * i / max(1, nb - 1) + rng.uniform(-9, 9)
            bb.mesh("bottle", 2, by, shelf_top, yaw=rng.uniform(0, 360))
        bb.mesh("strip_glow", 15, 0, shelf_top - 6, yaw=90.0, sx=(L - 60) / 100.0)
    bb.mesh("strip_glow", 18, 0, 227, yaw=90.0, sx=(L - 40) / 100.0)   # top touches the crown underside (z228)
    sign_len = 560 if L >= 500 else 400
    put_all(bb, (f"sign{sign_len}_board", f"sign{sign_len}_brass"), 10, 0, 264)
    # photoreal fix: lettering floated 3 cm off the board face (x14); it now sits 0.6 cm proud of it
    bb.text("bar_name", name, 14.6, 0, 264, 20 if sign_len == 560 else 17, (255, 224, 182))
    put_all(bf, ("bottle",), -6, -L / 5, 109)
    bf.mesh("goblet", 14, L / 6, 109)
    bf.mesh("goblet", -12, L / 4, 109)
    bump("bars")
    return bf


def screen_wall(f, lx, ly, yaw, W, H):
    """A freestanding big-screen wall: dark posts on feet, a black back box, a stepped bezel and a lit face
    with a warm strip over it. Local +x is the viewing side."""
    sf = f.sub(lx, ly, yaw)
    put_all(sf, (f"screen{W}_posts", f"screen{W}_back", f"screen{W}_bezel",
                 f"screen{W}_face", f"screen{W}_strip"), 0, 0, 0)
    bump("big screens")


def banner_set(f, lx, ly, yaw, team):
    """A team banner: dark posts with brass finials, a crossbar and a hanging team-colour cloth with a hem."""
    bf = f.sub(lx, ly, yaw)
    put_all(bf, (f"banner_posts_{team['a']}", f"banner_cloth_{team['a']}", f"banner_hem_{team['a']}"))
    # photoreal fix: team lettering floated 6 cm in front of the cloth (face x2); now 0.6 cm proud of it
    bf.text("banner_team", team["name"], 2.6, 0, 216, 7, (245, 240, 228))
    bump("team banners")


def barrel_set(f, lx, ly, yaw, rng):
    """A standing barrel table with a bottle and two goblets on top."""
    tf = f.sub(lx, ly, yaw)
    put_all(tf, ("barrel_top", "barrel_drum"))
    tf.mesh("bottle", 8, -10, 110, yaw=rng.uniform(0, 360))
    tf.mesh("goblet", -12, 12, 110)
    tf.mesh("goblet", 14, 14, 110)
    bump("barrel tables")


def longtable_set(f, lx, ly, yaw, rng):
    """A long beer table (3 m) with benches both sides, bottles and goblets along the top."""
    tf = f.sub(lx, ly, yaw)
    put_all(tf, ("longtable_top", "longtable_legs"))
    # photoreal fix: benches were offset +-85 along the table's long axis (local y), tucked under its ends
    # and colliding with neighbouring tables; they belong on its sides (local x), parallel to the top
    put_all(tf, ("bench_top", "bench_legs"), 85, 0, 0)
    put_all(tf, ("bench_top", "bench_legs"), -85, 0, 0)
    for by in (-100, -30, 40, 105):
        tf.mesh("bottle", rng.uniform(-14, 14), by, 79, yaw=rng.uniform(0, 360))
    for by in (-65, 5, 72):
        tf.mesh("goblet", rng.uniform(-16, 16), by, 79)
    bump("beer tables")


def planter_set(f, lx, ly, yaw, kind, rng):
    """A stone planter: square with a clipped shrub and flowers, or long with a shrub row."""
    pf = f.sub(lx, ly, yaw + rng.uniform(-10, 10))
    if kind == "square":
        put_all(pf, ("planter_sq_stone", "planter_sq_soil", "planter_sq_shrub", "flower_w", "flower_r"))
    else:
        put_all(pf, ("planter_long_stone", "planter_long_soil", "planter_long_shrub"))
    bump("planters")


def firepit_set(f, lx, ly, yaw):
    """A stone fire pit with ash, glowing coals and a grate; a small warm light over the coals."""
    pf = f.sub(lx, ly, yaw)
    put_all(pf, ("firepit_stone", "firepit_ash", "firepit_coals", "firepit_grate"))
    pf.light(0, 0, 95, 130, 520, (255, 170, 100))
    bump("fire pits")


def lantern_set(f, lx, ly, yaw=0.0):
    pf = f.sub(lx, ly, yaw)
    put_all(pf, ("lantern_post", "lantern_glass"))
    bump("lanterns")


def festoon_post_set(f, lx, ly):
    """A slim festoon pole with a glowing finial bulb on its top; returns the attach point in f's local coords."""
    pf = f.sub(lx, ly, 0.0)
    put_all(pf, ("festoon_post",))
    pf.mesh("finial_bulb", 0, 0, 414)
    bump("festoon posts")
    return lx, ly, 420.0


def festoon(b, f, x0, y0, wz0, x1, y1, wz1, sag=60.0, step=240.0):
    """A sagging wire with warm bulbs between two local points of f at WORLD heights wz0/wz1. The span hangs
    inside a venue footprint that was already checked and claimed as a whole, so no separate check is made."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    wz0 + (wz1 - wz0) * t - sag * 4.0 * t * (1.0 - t)))
    wpts = [f.world(px, py) + (pz,) for px, py, pz in pts]
    for a, c in zip(wpts, wpts[1:]):
        b.seg("festoon_wire", "wire", a, c, 0.5)
    yaw = math.degrees(math.atan2(wpts[-1][1] - wpts[0][1], wpts[-1][0] - wpts[0][0]))
    for p in wpts[1:-1]:
        b.mesh("bulb_holder", p[0], p[1], p[2], yaw)
        # photoreal fix: the bulb (profile top at its origin) hung 2 cm below the holder's underside;
        # its neck now rises 1 cm into the holder sleeve
        b.mesh("bulb", p[0], p[1], p[2] + 1, yaw)
    bump("festoon spans")


def deck_set(f, w, d):
    """One stone deck slab (top at f's z 0) with a stone skirt round the edge, 1 cm proud of the slab faces,
    closing the gap to lower ground. No two top faces are coplanar with the ground."""
    f.mesh(f"deck{w}_{d}", 0, 0, 0)
    f.mesh("skirt", w / 2 - 4, 0, -24, sy=d / 100.0)
    f.mesh("skirt", -(w / 2 - 4), 0, -24, sy=d / 100.0)
    f.mesh("skirt", 0, d / 2 - 4, -24, yaw=90.0, sy=w / 100.0)
    f.mesh("skirt", 0, -(d / 2 - 4), -24, yaw=90.0, sy=w / 100.0)
    bump("decks")


def signpost_set(f, lx, ly, yaw, name):
    """A freestanding lit name sign: two dark posts, a black board with a brass edge and warm lettering."""
    sf = f.sub(lx, ly, yaw)
    put_all(sf, ("signpost_dark",))
    put_all(sf, ("sign400_board", "sign400_brass"), 0, 0, 172)
    # photoreal fix: lettering floated 5 cm off the board face (x4); now 0.6 cm proud of it
    sf.text("venue_name", name, 4.6, 0, 172, 17, (255, 224, 182))
    bump("name signs")


def glass_rail_run(f, lx0, ly0, lx1, ly1):
    """Glass rail segments along one straight deck edge from local (lx0, ly0) to (lx1, ly1): dark posts and shoe,
    a steel top rail and a glass panel running from the shoe into the rail (112 cm overall). The segment mesh
    runs along its local y, so a segment turned to the edge direction takes yaw = edge angle - 90."""
    length = math.hypot(lx1 - lx0, ly1 - ly0)
    n = max(1, int(round(length / 275.0)))
    seg = length / n
    yaw = math.degrees(math.atan2(ly1 - ly0, lx1 - lx0)) - 90.0
    for i in range(n):
        t = (i + 0.5) / n
        put_all(f, ("rail_dark", "rail_top", "rail_glass"),
                lx0 + (lx1 - lx0) * t, ly0 + (ly1 - ly0) * t, 0, yaw=yaw, sy=seg / 275.0)
    bump("glass rail segments", n)


# ------------------------------------------------------------------ the places
def sports_bar(f, name, team, rng):
    """An 18 m x 12 m sports bar patio: a big-screen wall, a bar with stools and back-bar, barrel tables, dining
    tables with umbrellas, a lounge set, team banners, festoon lights and planters."""
    deck_set(f, 1800, 1200)
    screen_wall(f, -700, 0, 0, 660, 440)
    banner_set(f, -700, -480, 0, team)
    banner_set(f, -700, 480, 0, team)
    bar_set(f, -260, -330, 90.0, 500, name, rng)
    barrel_set(f, -80, 260, 0, rng)
    barrel_set(f, 140, 260, 0, rng)
    dining_set(f, 330, -320, 0, rng, umbrella=team["b"] if team["b"] in ("umb_cream", "umb_navy") else "umb_cream")
    dining_set(f, 330, 40, 0, rng, umbrella="umb_cream")
    lounge_set(f, 560, 330, 180.0)
    planter_set(f, -830, -380, 0, "long", rng)
    planter_set(f, -830, 380, 0, "long", rng)
    planter_set(f, 830, -520, 90.0, "square", rng)
    planter_set(f, 830, 520, 90.0, "square", rng)
    lantern_set(f, 830, 0)
    p_w = festoon_post_set(f, -830, -540)
    p_e = festoon_post_set(f, 700, -540)
    festoon(f.b, f, p_w[0], p_w[1], f.oz + p_w[2], p_e[0], p_e[1], f.oz + p_e[2], sag=90)
    festoon(f.b, f, p_w[0], p_w[1], f.oz + p_w[2], -700, 0, f.oz + 450, sag=70)
    festoon(f.b, f, p_e[0], p_e[1], f.oz + p_e[2], -700, 0, f.oz + 450, sag=70)
    festoon(f.b, f, p_e[0], p_e[1], f.oz + p_e[2], 830, 0, f.oz + 360, sag=40)
    f.light(-260, -330, 240, 380, 950)
    f.light(330, -140, 235, 380, 950)
    bump("sports bar patios")


def roof_lounge(f, name, team, rng):
    """A 14 m x 12 m rooftop watch lounge: glass rails on every open edge, a big screen, a bar with stools, two
    lounge sets facing the screen and the view, a fire pit with chairs, planters and festoon lights."""
    deck_set(f, 1400, 1200)
    # photoreal fix: the side rails ran at y +-600, the deck edge itself, so half their shoe hung off the
    # slab over the roof below; all three runs now inset to the same 675 x 590 rectangle
    glass_rail_run(f, 675, -590, 675, 590)            # view edge
    glass_rail_run(f, -675, 590, 675, 590)            # sides
    glass_rail_run(f, -675, -590, 675, -590)
    for sy in (-590, 590):
        f.mesh("rail_post", 675, sy, 0)
    screen_wall(f, -480, 0, 0, 440, 300)
    banner_set(f, -480, -420, 0, team)
    banner_set(f, -480, 420, 0, team)
    bar_set(f, -40, -380, 90.0, 300, name, rng)
    lounge_set(f, 180, 250, 180.0)
    sofa_set(f, 430, -260, 180.0)
    coffee_table_set(f, 312, -260, 0)
    firepit_set(f, 430, 320, 0)
    armchair_set(f, 300, 320, 0)
    armchair_set(f, 430, 190, 90.0)
    armchair_set(f, 430, 450, -90.0)
    # photoreal move: the south bed sat at (60, -520), embedded in the bar back-bar's south upright
    # (back-bar at y-565, x-165/85); it now stands clear of the bar and the back-bar alike
    planter_set(f, 330, -500, 0, "square", rng)
    planter_set(f, 60, 520, 0, "square", rng)
    # photoreal move: this long bed at (-620, -500) hung 26 cm off the deck's south edge and through the
    # side glass rail (its rotated footprint reaches y-624); at y-420 it stands clear of rail and edge
    planter_set(f, -620, -420, 0, "long", rng)
    q_w = festoon_post_set(f, 620, -520)
    q_e = festoon_post_set(f, 620, 300)
    festoon(f.b, f, q_w[0], q_w[1], f.oz + q_w[2], q_e[0], q_e[1], f.oz + q_e[2], sag=70)
    festoon(f.b, f, q_w[0], q_w[1], f.oz + q_w[2], -480, 0, f.oz + 310, sag=70)
    festoon(f.b, f, q_e[0], q_e[1], f.oz + q_e[2], -480, 0, f.oz + 310, sag=70)
    f.light(180, 250, 235, 340, 900)
    f.light(-40, -380, 210, 240, 700)
    bump("rooftop watch lounges")


def beer_garden(f, name, team, rng):
    """A 22 m x 16 m beer garden: long beer tables with benches, a bar with a back-bar, two fire pits with
    chairs, team banners, a freestanding name sign, festoon posts and spans, planters and warm lights."""
    deck_set(f, 2200, 1600)
    bar_set(f, -830, 0, 0, 700, name, rng)
    # photoreal fix: outer tables at ly +-630 overlapped the +-420 tables' tops by 90 cm (3 m tops on a
    # 2.1 m pitch); the garden keeps the three tables on a 4.2 m pitch and the ends stay open circulation
    for ly in (-420, 0, 420):
        longtable_set(f, -80, ly, 0, rng)
    firepit_set(f, 640, -480, 0)
    armchair_set(f, 510, -480, 0)
    # photoreal fix: this pit's side chairs faced away from the fire (the second pit's were correct);
    # the north chair now faces south and the south chair north, into the pit
    armchair_set(f, 640, -350, -90.0)
    armchair_set(f, 640, -610, 90.0)
    firepit_set(f, 640, 480, 0)
    armchair_set(f, 510, 480, 0)
    armchair_set(f, 640, 350, 90.0)
    armchair_set(f, 640, 610, -90.0)
    banner_set(f, -1030, -560, 0, team)
    banner_set(f, -1030, 560, 0, team)
    banner_set(f, 1030, -560, 180.0, team)
    banner_set(f, 1030, 560, 180.0, team)
    signpost_set(f, 850, 0, 90.0, name)
    # photoreal move: the end beds at x +-1000 buried the banner posts at (+-1030, +-470/650); inset to
    # +-860 they stand clear of the banners, the back-bar and the festoon posts alike
    for sx in (-860, -340, 340, 860):
        planter_set(f, sx, -660, 0, "long", rng)
        planter_set(f, sx, 660, 0, "long", rng)
    # photoreal move: the lantern stood at (-1000, 0) inside the back-bar shelves (x-1030..-998) its pole
    # rose through; it now stands on the guest side between the counter stools and the beer tables
    lantern_set(f, -700, 0)
    p_sw = festoon_post_set(f, -1030, -730)
    p_nw = festoon_post_set(f, -1030, 730)
    p_se = festoon_post_set(f, 1030, -730)
    p_ne = festoon_post_set(f, 1030, 730)
    festoon(f.b, f, p_sw[0], p_sw[1], f.oz + p_sw[2], p_se[0], p_se[1], f.oz + p_se[2], sag=110)
    festoon(f.b, f, p_nw[0], p_nw[1], f.oz + p_nw[2], p_ne[0], p_ne[1], f.oz + p_ne[2], sag=110)
    festoon(f.b, f, p_sw[0], p_sw[1], f.oz + p_sw[2], p_nw[0], p_nw[1], f.oz + p_nw[2], sag=110)
    festoon(f.b, f, p_se[0], p_se[1], f.oz + p_se[2], p_ne[0], p_ne[1], f.oz + p_ne[2], sag=110)
    festoon(f.b, f, p_sw[0], p_sw[1], f.oz + p_sw[2], p_ne[0], p_ne[1], f.oz + p_ne[2], sag=130)
    festoon(f.b, f, p_nw[0], p_nw[1], f.oz + p_nw[2], p_se[0], p_se[1], f.oz + p_se[2], sag=130)
    f.light(-830, 0, 250, 420, 1100)
    f.light(-80, 0, 235, 420, 1100)
    f.light(640, 0, 235, 340, 900)
    bump("beer gardens")


BUILDERS = {"bar": sports_bar, "roof": roof_lounge, "garden": beer_garden}
FOOT = {"bar": (1800.0, 1200.0, 640.0), "roof": (1400.0, 1200.0, 640.0), "garden": (2200.0, 1600.0, 640.0)}


# ------------------------------------------------------------------ ground, lots, roofs
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The side of the block facing the district centre: its outward yaw (0 east, 90 north, 180 west, -90 south)."""
    cx, cy = block_inner(block)
    tx, ty = DP.DISTRICTS[THEME]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def sports_uses(blocks):
    """The same whole-block use split r2_sports.py makes (same seeds), so this script knows which block is open."""
    mix = DP.THEMES[THEME]
    n = len(blocks)
    exact = {k: v * n for k, v in mix.items() if v > 0}
    counts = {k: max(1, int(math.floor(x))) for k, x in exact.items()}
    while sum(counts.values()) > n:
        k = max((k for k in counts if counts[k] > 1), key=lambda k: counts[k] - exact[k])
        counts[k] -= 1
    while sum(counts.values()) < n:
        k = max(counts, key=lambda k: exact[k] - counts[k])
        counts[k] += 1
    uses = []
    for k in mix:
        uses += [k] * counts.get(k, 0)
    random.Random(OP.seed(THEME + "-uses")).shuffle(uses)
    return dict(zip(sorted(blocks, key=OP.seed), uses))


def district_bounds(blocks):
    rs = [OP.block(bl) for bl in blocks]
    return (min(r[0] for r in rs), max(r[1] for r in rs), min(r[2] for r in rs), max(r[3] for r in rs))


def in_block(x0, x1, y0, y1, block, keep=40.0):
    bx0, bx1, by0, by1 = OP.block(block)
    return x0 >= bx0 + keep and x1 <= bx1 - keep and y0 >= by0 + keep and y1 <= by1 - keep


def try_ground(b, clear, kind, wx, wy, yaw, block, what, rng):
    """One ground venue at (wx, wy) turned yaw, when the ground across its footprint varies by no more than
    55 cm, the footprint sits inside its block, and Clearance says it is clear up to its full height. The deck
    top is the highest sampled ground + 2 cm; the 74 cm skirt closes the low side. Returns True when placed."""
    w, d, h = FOOT[kind]
    zs = []
    for ox, oy in ((0.0, 0.0), (-(w / 2 - 150), -(d / 2 - 150)), (w / 2 - 150, -(d / 2 - 150)),
                   (w / 2 - 150, d / 2 - 150), (-(w / 2 - 150), d / 2 - 150)):
        x, y = rel(wx, wy, yaw, ox, oy)
        z = clear.ground(x, y)
        if z is None:
            log(f"skip {what}: no ground")
            SKIPPED.append(what)
            return False
        zs.append(z)
    span = max(zs) - min(zs)
    if span > 55.0:
        log(f"skip {what}: ground varies {span:.0f} cm")
        SKIPPED.append(what)
        return False
    zt = max(zs)
    x0, x1, y0, y1 = rect_bounds(wx, wy, w, d, yaw)
    if not in_block(x0, x1, y0, y1, block):
        log(f"skip {what}: footprint leaves block {block}")
        SKIPPED.append(what)
        return False
    if not clear.is_clear(x0, x1, y0, y1, zt - 45.0, zt + 2.0 + h, margin=50.0, what=what):
        SKIPPED.append(what)
        return False
    clear.claim(x0, x1, y0, y1, zt - 45.0, zt + 2.0 + h)
    name = next_name(kind)
    team = next_team()
    local = Batch()
    try:
        BUILDERS[kind](Frame(local, wx, wy, zt + 2.0, yaw), name, team, rng)
    except Exception as e:  # noqa: BLE001
        log(f"FAILED building {what} ({name}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        SKIPPED.append(what)
        return False
    b.merge(local)
    PLACES.append(f"{kind} '{name}' ({team['name']}) on {block} at ({wx:.0f}, {wy:.0f}) yaw {yaw:.0f}")
    log(f"placed {kind} '{name}' on {block} at ({wx:.0f}, {wy:.0f}) yaw {yaw:.0f}, ground {min(zs):.0f}..{zt:.0f}")
    bump("places")
    return True


# ------------------------------------------------------------------ roofs (city_rooftops' trace, Sports Quarter only)
_IGN = []
ROOF_MIN_UP = 1500.0     # a roof must be at least this far above the lowest street ground around its block
ROOF_MARGIN = 400.0      # keep 4 m clear of parapets, plant, hatches and stairs on the roof


def hidden_actors():
    """Actors the roof traces look through: every actor whose meshes are all hidden (their collision stays)."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): a downward complex trace past HLOD stand-ins and hidden
    actors (city_rooftops' roof_at). Our own pieces are destroyed before the scan and spawned at the end."""
    ignore = list(_IGN)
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


def block_of(x, y, blocks):
    for bl in blocks:
        x0, x1, y0, y1 = OP.block(bl)
        if x0 <= x <= x1 and y0 <= y <= y1:
            return bl
    return None


def block_street_min(clear, block):
    """Lowest clear.ground() on a ring 20 m outside a block (the streets round it), or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hx, hy = (x1 - x0) / 2.0 + 2000.0, (y1 - y0) / 2.0 + 2000.0
    zs = []
    for ox, oy in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy), (0, -hy), (0, hy), (-hx, 0), (hx, 0)):
        z = clear.ground(cx + ox, cy + oy)
        if z is not None:
            zs.append(z)
    return min(zs) if zs else None


def roof_support(clear, cx, cy, yaw, w, d):
    """The highest flat top z over a w x d footprint at (cx, cy) turned yaw, when a 5 x 5 trace grid over it is
    all on one flat sptx_ slab within 25 cm. None otherwise (a pitched or tiered top fails as soon as two
    samples differ)."""
    lo = hi = None
    for i in range(5):
        for j in range(5):
            x, y = rel(cx, cy, yaw, -w / 2 + w * i / 4.0, -d / 2 + d * j / 4.0)
            z, who = roof_at(clear, x, y)
            if z is None or not who.startswith("sptx_"):
                return None
            lo = z if lo is None else min(lo, z)
            hi = z if hi is None else max(hi, z)
            if hi - lo > 25.0:
                return None
    return hi


def try_roof(b, clear, blocks, street_min, placed_centres):
    """Find one rooftop watch lounge spot: scan the Sports Quarter on a 15 m lattice for high sptx_ hits, then
    try the points nearest their block centre first (a flat deck is centred on its block; tiered stadium stands
    at its edges fail the flat support trace). Returns True when one fitted."""
    w, d, h = FOOT["roof"]
    x0, x1, y0, y1 = DISTRICT
    cx_t, cy_t = DP.DISTRICTS[THEME]["centre"]
    step = 1500.0
    nx = int((x1 - x0 - 2000) / step)
    ny = int((y1 - y0 - 2000) / step)
    pts = []
    for i in range(nx):
        for j in range(ny):
            x = x0 + 1000 + (i + 0.5) * step
            y = y0 + 1000 + (j + 0.5) * step
            z, who = roof_at(clear, x, y)
            if z is None or not who.startswith("sptx_"):
                continue
            bl = block_of(x, y, blocks)
            if bl is None:
                continue
            gmin = street_min.get(bl)
            if gmin is None or z - gmin < ROOF_MIN_UP:
                continue
            if any(math.hypot(x - px, y - py) < 1700.0 for px, py in placed_centres):
                continue
            bcx, bcy = block_inner(bl)
            pts.append((math.hypot(x - bcx, y - bcy), x, y, bl))
    pts.sort()
    log(f"roof scan: {len(pts)} lattice points on high sptx_ tops (before the flat-footprint trace)")
    for _dist, x, y, bl in pts[:80]:
        gmin = street_min.get(bl)
        yaw = math.degrees(math.atan2(cy_t - y, cx_t - x))
        rz = roof_support(clear, x, y, yaw, w, d)
        if rz is None:
            continue
        bx0, bx1, by0, by1 = rect_bounds(x, y, w, d, yaw)
        if not clear.is_clear(bx0, bx1, by0, by1, rz + 1.0, rz + h, margin=ROOF_MARGIN,
                              what=f"rooftop watch lounge on {bl}"):
            continue
        clear.claim(bx0 - ROOF_MARGIN, bx1 + ROOF_MARGIN, by0 - ROOF_MARGIN, by1 + ROOF_MARGIN,
                    rz + 1.0, rz + h)
        name = next_name("roof")
        team = next_team()
        local = Batch()
        rng = random.Random(OP.seed(bl) + 277)
        try:
            roof_lounge(Frame(local, x, y, rz + 8.0, yaw), name, team, rng)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED building rooftop watch lounge on {bl} ({name}), nothing kept: {e}\n"
                f"{traceback.format_exc()[-1200:]}")
            return False
        b.merge(local)
        placed_centres.append((x, y))
        PLACES.append(f"roof '{name}' ({team['name']}) on {bl} at ({x:.0f}, {y:.0f}) z {rz:.0f} yaw {yaw:.0f}")
        log(f"placed rooftop watch lounge '{name}' on {bl} at ({x:.0f}, {y:.0f}) roof z {rz:.0f} "
            f"({rz - gmin:.0f} cm over the streets), yaw {yaw:.0f}")
        bump("places")
        return True
    log("no (further) flat free Sports Quarter roof at least 14 m x 12 m and 15 m up fitted a watch lounge")
    return False


# ------------------------------------------------------------------ candidates
def ground_candidates(block, use):
    """Fixed candidate spots for one block, in the order they are tried: (kind, x, y, yaw)."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    tx, ty = DP.DISTRICTS[THEME]["centre"]
    spots = []

    def toward(x, y, kind):
        spots.append((kind, x, y, math.degrees(math.atan2(ty - y, tx - x))))

    if use in ("stadium", "park", "practice_fields"):
        toward(cx, cy, "garden")
        for sx, sy in ((1800, 1800), (-1800, -1800), (1800, -1800), (-1800, 1800)):
            toward(cx + sx, cy + sy, "garden")
        for sx, sy in ((2600, 0), (-2600, 0), (0, 2600), (0, -2600)):
            toward(cx + sx, cy + sy, "bar")
    elif use == "sports_bar_row":
        toward(cx, cy, "bar")
        for sx, sy in ((1800, 1800), (-1800, -1800), (1800, -1800), (-1800, 1800)):
            toward(cx + sx, cy + sy, "bar")
        toward(cx, cy, "garden")
    else:
        toward(cx, cy, "bar")
        for sx, sy in ((1800, 1800), (-1800, -1800), (1800, -1800), (-1800, 1800)):
            toward(cx + sx, cy + sy, "bar")
        for sx, sy in ((2600, 2600), (-2600, -2600)):
            toward(cx + sx, cy + sy, "garden")
    # the forecourt band on the front side, where a bar, hall or deck frontage leaves room
    if use in ("sports_bar_row", "rec_center", "aquatic_center", "parking"):
        for u in (-1600, 1600):
            x, y = rel(cx, cy, fy, 3300, u)
            spots.append(("bar", x, y, fy))
    # generic quarters on every block, last resort
    for sx, sy in ((-2400, 2400), (2400, -2400), (-2400, -2400), (2400, 2400)):
        toward(cx + sx, cy + sy, "bar")
    # drop near-duplicates (same kind within 150 cm), keeping the first (highest priority)
    out = []
    for s in spots:
        if any(s[0] == o[0] and math.hypot(s[1] - o[1], s[2] - o[2]) < 150.0 for o in out):
            continue
        out.append(s)
    return out


# ------------------------------------------------------------------ run
def run():
    global DISTRICT
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    build_meshes()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    blocks = DP.theme_blocks(THEME)
    DISTRICT = district_bounds(blocks)
    log(f"Sports Quarter district bounds (blocks E-I x S7-S8): {DISTRICT}")
    clear = CC.Clearance(own_prefix=P, log=log)
    uses = sports_uses(blocks)
    log("uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in sorted(blocks, key=OP.seed)))

    batch = Batch()

    # rooftop watch lounges first (the skyline view places), at most two, on trace-found flat roofs
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    street_min = {bl: block_street_min(clear, bl) for bl in blocks}
    roof_centres = []
    for _ in range(2):
        if len(PLACES) >= MAX_PLACES:
            break
        if not try_roof(batch, clear, blocks, street_min, roof_centres):
            break

    # beer gardens next (the stadium gathering places), on stadium, park and practice-field blocks first
    for block in sorted(blocks, key=OP.seed):
        if len(PLACES) >= MAX_PLACES:
            break
        if uses[block] not in ("stadium", "park", "practice_fields"):
            continue
        rng = random.Random(OP.seed(block) + 277)
        for kind, wx, wy, yaw in ground_candidates(block, uses[block]):
            if len(PLACES) >= MAX_PLACES or kind != "garden":
                continue
            if sum(1 for p in PLACES if p.startswith("garden")) >= 3:
                break
            try_ground(batch, clear, kind, wx, wy, yaw, block,
                       f"{kind} place on {block} at ({wx:.0f}, {wy:.0f})", rng)

    # sports bar patios everywhere after that, block by block in seed order
    for block in sorted(blocks, key=OP.seed):
        if len(PLACES) >= MAX_PLACES:
            break
        rng = random.Random(OP.seed(block) + 277)
        for kind, wx, wy, yaw in ground_candidates(block, uses[block]):
            if len(PLACES) >= MAX_PLACES:
                break
            if kind == "garden" and sum(1 for p in PLACES if p.startswith("garden")) >= 3:
                continue
            try_ground(batch, clear, kind, wx, wy, yaw, block,
                       f"{kind} place on {block} at ({wx:.0f}, {wy:.0f})", rng)

    batch.flush()
    log("places: " + ("; ".join(PLACES) if PLACES else "none - no clear spot in the Sports Quarter, district left as built"))
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped spots: " + (", ".join(SKIPPED[:40]) or "none") + f" ({len(SKIPPED)} total)"
        f"; spots not clear: {clear.skipped}")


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
