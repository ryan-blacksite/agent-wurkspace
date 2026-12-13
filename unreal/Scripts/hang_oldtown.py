"""hang_oldtown: hangout layer for Old Town, ring 2 south (job 276 of the office swarm).

SWARM.md job table, row 276, word for word:
"| 276 | `hang_oldtown` | Hangout layer (add-only): Old Town: rooftop tavernas with views (Athens), wine bars and cafe
tables on the square | `hotx_` | `City/Hangout/OldTown` | 113, 249 (PC order) | open |"

SWARM.md, "Hangout layer (265-289, Dec 13): add-only", the parts that bind this job, word for word:
"Ryan's design rule (top of this file): a utopia loaded with places to hang out, added in everywhere, nothing torn
out. One job per district, plus downtown rooftops and a bay beach club. Each script is
`unreal/Scripts/hang_<key>.py`."
"Rules for every hangout job:
- **Additions only.** Destroy only your own prefix first. Never destroy, move or hide another job's actors. Find
  space with `city_clear.Clearance(own_prefix="<prefix>")`: empty lots, plaza edges, wide sidewalks (keep at least
  3 m of clear walking width), waterfronts and roofs. Keep clear of lanes, crossings, doors, stairs, the tram line
  and the River Walk walkways. A district with no room logs that and ends cleanly.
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

Old Town's own brief (SWARM.md 113, built by r2_oldtown.py, prefix otwx_): "stone and white-render three to five
storey buildings round cobbled squares, wine bar rows with lit awnings and terraces, bistro courts with trees and
string lights, small boutique hotels, a clock tower plaza at the district centre. Warm lit windows; stone, cream
render, dark metal; no browns on facades." This job matches that look: stone, cream and pale stone, dark metal,
brass, warm light, green planting. No browns anywhere.

What it builds (label prefix hotx_, folder City/Hangout/OldTown): up to 10 hangout places (at most two per block)
in the Old Town blocks (A-D x S7-S8, outskirts_plan.DISTRICTS_RING2["oldtown"], centre (-30000, -85500)), each
found at run time with city_clear.Clearance and skipped (logged) when the spot is blocked, steep, wet or has no
ground:
- rooftop tavernas (Athens-style, up to 2): only on a flat free roof found by a downward trace the way
  city_rooftops.py finds roofs - a 12 m x 11 m footprint traced flat on an otwx_ slab at least 15 m above the
  streets around its block, checked with a 4 m clearance margin. A flagged stone deck, a bar with back-bar
  shelves and bottles, stools, a pergola dining table, a lounge sofa facing the view, olive planters, festoon
  lights and a glass rail on the front and side edges. Old Town's houses have pitched slate roofs, so only a
  flat deck can pass; if none fits, that is logged, not forced.
- wine bars (16 m x 11 m stone decks): a counter with a pale stone top, panelled dark front, brass foot rail and
  bar stools; a back-bar with four lit shelves of bottles and a lit name board over it; a vine pergola with three
  dining tables; a lounge sofa and armchair; a stone fire pit with glowing coals and chairs round it; long stone
  planters with shrubs; festoon poles and sagging festoon spans; warm point lights.
- cafe terraces (12 m x 9 m stone decks): a vine pergola with two dining tables, a small bar counter with stools
  and a back-bar, an umbrella table, a lounge sofa and armchair, olive and stone planters, a freestanding lit name
  sign, festoon lights and a warm point light.
Ground candidates are tried in a fixed order per block (by its r2_oldtown use, the same whole-block split
r2_oldtown_life.py makes): the cobbled square round its fountain, the clock tower plaza round the tower, the wine
and bistro courts, the park plaza, the forecourt bands in front of the wine bars and hotel, then the block centre
and quarters. Every footprint stays inside its Old Town block, stands on clear.ground() (the deck top sits 2 cm
above the highest sampled ground, with a stone skirt closing the low side), is checked with is_clear() and claimed
after. A district with no room logs that and ends cleanly.

Photoreal pass (job 476, by SubQ Savant, a different family from the author):
- Fixed rel(): its y term added ly twice (sin(yaw) + cos(yaw)) instead of sin(yaw) * lx + cos(yaw) * ly, so every
  piece offset sideways inside a turned frame landed in the wrong place. All placements are now where the
  layout intends; no other script in the repo has that typo (r2_oldtown.py's rel is correct).
- The deck is now a structural slab under 1 m stone flags with tight joints (the old deck was four 8 m x 5.5 m
  slabs: it read as a block, not paving).
- Denser vine canopies with hanging stems, more olive branches and crown clusters, bushier planter shrubs,
  umbrella ribs under the canopy, a second bottle shape on the bar shelves, plates on the dining tables,
  charcoal logs in the fire pits, and a knee brace at each pergola post.
- Moved the roof taverna's pergola and dining table 50 cm along +y (y -150 to -100 in the deck frame): a bar stool
  ran into the pergola's south post. Bar stools pulled in from x 128 to x 100 (they stood 59 cm off the counter,
  too far to use) and scaled up 1.3 (a 60 cm seat under a 109 cm counter); the back-bar shelves re-spaced
  44 cm apart (top shelf at 193) so the top row of bottles no longer passes through the back-bar's top slab.
- At most two places per block: a stub run with nothing in the way took 7 of the 10 places on one block, so the
  layer now spreads over the district.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with hotx_, and nothing else. It hides
  nothing (this job lists no hide-not-delete actors) and never moves, rotates, rescale or re-materials another
  job's actor.
- Every piece it places is a mesh built here at run time in memory (the MD/chamfered-box recipe of
  city_rooftops.py and street_life.py, assets SM_Hotx_* in /Game/City/Hangout/OldTown), placed by instancing: one
  InstancedStaticMeshComponent actor per part across the whole district. The only engine shape left is the 1 cm
  festoon wire cylinder between two bulb points (r2_oldtown_life.py's fix 166 pattern), never a visible block.
- Materials are existing assets only, loaded before anything is destroyed, so a missing material stops the run
  with the old hotx_ build intact. No people, no real brands, invented names only, no browns.
- Real point lights are few (two or three per place) and cast no shadows; bulbs, coals, glow strips and
  lantern glass are emissive materials.

Run in the live editor (PC session only, after jobs 113 r2_oldtown and 249 cl_ot_empty, in PC order):
    py "Scripts/hang_oldtown.py"
Log: hang_oldtown.txt next to this script.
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

P = "hotx_"
FOLDER = "City/Hangout/OldTown"
ASSETS = "/Game/City/Hangout/OldTown"
THEME = "oldtown"
MAX_PLACES = 10
PER_BLOCK = 2          # at most this many hangout places on one block, so the layer spreads over the district

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"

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
    "sofa_grey": ["/Game/Materials/Lobby/M_Lobby_SofaGrey"],
    "fabric_grey": ["/Game/Floors89/V2/M_F89V2_FabricGrey"],
    "cream_cloth": [LX + "M_Lifex_UmbCream"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "leaf_shrub": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a"],
    "leaf_vine": [LX + "MI_Lifex_Leaf_shrub_c"],
    "bark": [LX + "MI_Lifex_BarkDark"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "umb_cream": [LX + "M_Lifex_UmbCream"],
    "umb_red": [SF + "MI_SF_AwningRed"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern"],
    "bottle": [SF + "MI_SF_Bottle"],
}

NAMES = {
    "roof": ["Aeolus Rooftop Taverna", "The Plaka Terrace", "Asteria Rooftop Tavern", "Kernos Wine Terrace",
             "The Acropolis View Rooms", "Melina Rooftop"],
    "wine": ["Vela & Vine", "The Stonepress", "Myrto Wine Rooms", "Cellar of Hours", "The Brass Decanter",
             "Sable & Citrus Wine Bar", "The Quiet Pour", "Harrow's Cellar", "Bottle & Bell Wine Rooms",
             "The Winter Press"],
    "cafe": ["Cafe Nereid", "The Morning Plinth", "Brass & Brioche", "Cafe Orsolin Terrace", "Larkspur Cafe",
             "The Ivory Cup Terrace", "Rowan & Rye Cafe", "Cafe Belvane", "The Gilded Spoon Terrace",
             "Petit Merrow Cafe"],
}
_NAME_I = {"roof": 0, "wine": 0, "cafe": 0}


def next_name(kind):
    i = _NAME_I[kind]
    _NAME_I[kind] += 1
    lst = NAMES[kind]
    if i < len(lst):
        return lst[i]
    return "%s No. %d" % (lst[i % len(lst)], i // len(lst) + 1)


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
DISTRICT = None        # (x0, x1, y0, y1) of the Old Town blocks, set in run()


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
    """The static mesh asset ASSETS/SM_Hotx_<key> from an MD (city_rooftops' recipe, one material slot)."""
    name = "SM_Hotx_" + key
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


def _sofa(width, kind):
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


def _pergola_md(w, d):
    """A dark-metal pergola w (x) by d (y), 282 cm tall: posts, main and cross beams, roof slats (each course
    overlaps the one under it by 2 cm, so no seat is coplanar)."""
    md = MD()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            x, y = sx * (w / 2.0 - 30), sy * (d / 2.0 - 30)
            _box(md, x - 6, x + 6, y - 6, y + 6, 0, 262, 1.5)
            md.bar((x - sx * 46, y, 230), (x, y, 257), 3.2)            # knee braces, both ways
            md.bar((x, y - sy * 46, 230), (x, y, 257), 3.2)
    for sx in (-1.0, 1.0):                                                   # main beams along y
        x = sx * (w / 2.0 - 30)
        _box(md, x - 7, x + 7, -d / 2.0 - 20, d / 2.0 + 20, 258, 276, 1.5)
    for sy in (-1.0, 1.0):                                                   # cross beams along x, under the mains
        y = sy * (d / 2.0 - 30)
        _box(md, -w / 2.0 - 20, w / 2.0 + 20, y - 7, y + 7, 252, 266, 1.5)
    n_slat = int((w - 40) // 60) + 1                                         # slats along x, symmetric, over the mains
    x0 = -(n_slat - 1) * 60.0 / 2.0
    for i in range(n_slat):
        x = x0 + i * 60.0
        _box(md, x - 5, x + 5, -d / 2.0 - 10, d / 2.0 + 10, 274, 282, 1.0)
    return md


def _vine_md(w, d, seed):
    """Leafy vine growth over a pergola top: many small leaf clusters of varied size, with a few stems hanging
    below the beams (a fixed pattern; instances turn it)."""
    md = MD()
    rng = random.Random(seed)
    for _ in range(26):
        x = rng.uniform(-w / 2.0 + 30, w / 2.0 - 30)
        y = rng.uniform(-d / 2.0 + 30, d / 2.0 - 30)
        _spheroid(md, x, y, 288 + rng.uniform(-6, 16), rng.uniform(26, 58), rng.uniform(10, 20), n=12, steps=4)
    for _ in range(7):
        x = rng.uniform(-w / 2.0 + 40, w / 2.0 - 40)
        y = rng.uniform(-d / 2.0 + 40, d / 2.0 - 40)
        z = rng.uniform(238, 262)
        md.bar((x, y, 288), (x + rng.uniform(-14, 14), y + rng.uniform(-14, 14), z), 1.6)
        _spheroid(md, x, y, z, rng.uniform(9, 18), rng.uniform(6, 11), n=10, steps=3)
    return md


def _olive_crown_md(variant):
    md = MD()
    blobs = ([(0, 0, 318, 88, 56), (58, 26, 288, 56, 40), (-52, -22, 292, 60, 42), (16, -56, 278, 52, 38),
              (-28, 52, 284, 54, 40), (72, -38, 302, 34, 26), (-70, 30, 306, 32, 24), (34, 66, 298, 30, 22)]
             if variant == 0 else
             [(6, -8, 312, 82, 52), (-56, 30, 290, 58, 42), (48, -34, 284, 54, 38), (-18, -52, 276, 50, 36),
              (34, 48, 280, 52, 38), (-66, -30, 304, 30, 22), (60, 40, 308, 28, 22), (-20, 68, 296, 30, 22)])
    for (x, y, z, rx, rz) in blobs:
        _spheroid(md, x, y, z, rx, rz)
    return md


def build_meshes():
    """Every hangout mesh, built once (SM_Hotx_*). Local frame: +x is the way the piece faces, base at z 0."""
    # lounge seating
    for kind, width in (("sofa", 210.0), ("arm", 104.0)):
        body, cush, pil, legs = _sofa(width, kind)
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
        _box(t, -35, 35, -L / 2, L / 2, 10, 102, 2)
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
            t.bar((37, yy, 24), (52, yy, 24), 2.5)
        mesh_asset(f"counter{L}_brass", t, "brass")
    # back-bars: dark uprights and back panel, pale shelves (tops at 61/105/149/193)
    for L in (700, 500, 300):
        t = MD()
        for sy in (-1.0, 1.0):
            y = sy * (L / 2 - 25)
            _box(t, -16, 16, y - 6, y + 6, 0, 232, 1.5)
        _box(t, -19, -16, -L / 2, L / 2, 30, 232, 1.0)
        _box(t, -22, 22, -L / 2 - 8, L / 2 + 8, 228, 240, 2)
        mesh_asset(f"backbar{L}_dark", t, "dark_metal")
        t = MD()
        for z in (56, 100, 144, 188):
            _box(t, -15, 17, -L / 2 + 32, L / 2 - 32, z, z + 5, 1.0)
        mesh_asset(f"backbar{L}_shelf", t, "stone_white")
    # bar stool: fabric seat, splayed dark legs, foot ring, low back (faces +x, backrest at -x)
    t = MD()
    t.lathe(0, 0, [(44, 20), (54, 21), (60, 17)], 20, top=True, bottom=True)
    mesh_asset("stool_seat", t, "fabric_grey")
    t = MD()
    for sx, sy in ((-14, -14), (-14, 14), (14, -14), (14, 14)):
        t.bar((sx * 19 / 14.0, sy * 19 / 14.0, 0), (sx, sy, 47), 3.0)
    t.ring_bars(0, 0, 20, 18, 2.0, 20)
    for sy in (-14.0, 14.0):
        t.bar((-16, sy, 44), (-20, sy * 13 / 14.0, 92), 2.8)
    _box(t, -23, -19, -16, 16, 82, 94, 1.5)
    mesh_asset("stool_frame", t, "dark_metal")
    # pergolas and their vines, per size
    for (w, d, seed) in ((700, 900, 11), (500, 700, 23)):
        mesh_asset(f"pergola{w}_{d}_dark", _pergola_md(w, d), "dark_metal")
        mesh_asset(f"pergola{w}_{d}_vine", _vine_md(w, d, seed), "leaf_vine")
    # market umbrellas: weighted base, pole, finial and ribs (dark), octagonal canopy per colour
    t = MD()
    t.lathe(0, 0, [(0, 34), (6, 34), (10, 20)], 20, top=True, bottom=True)   # base r34: proud of a dining foot (r30)
    t.cyl(0, 0, 0, 252, 2.6, 12, top=True, bottom=True)
    t.lathe(0, 0, [(250, 4), (264, 4), (270, 1)], 12, top=True, bottom=False)
    for k in range(8):
        a = 2 * math.pi * k / 8
        t.bar((0, 0, 246), (150 * math.cos(a), 150 * math.sin(a), 228), 1.6)
    mesh_asset("umb_pole", t, "dark_metal")
    t = MD()
    t.lathe(0, 0, [(226, 158), (238, 92), (248, 22), (254, 3)], 8, top=True, bottom=False)
    t.lathe(0, 0, [(225, 157), (237, 91), (247, 21), (253, 3)], 8, top=True, bottom=False, inner=True)
    mesh_asset("umb_canopy_cream", t, "umb_cream")
    mesh_asset("umb_canopy_red", t, "umb_red")
    # planters: square (90), long (240 x 70) and olive (110), each stone body + lip, soil, shrub, flowers
    t = MD()
    t.box(-45, 45, -45, 45, 0, 52, 2)
    t.box(-50, 50, -50, 50, 50, 60, 2)
    mesh_asset("planter_sq_stone", t, "planter")
    t = MD()
    t.box(-40, 40, -40, 40, 52, 57, 1)
    mesh_asset("planter_sq_soil", t, "soil")
    t = MD()
    _spheroid(t, 0, 0, 84, 34, 30)
    _spheroid(t, 18, 14, 74, 24, 22)
    _spheroid(t, -18, -14, 74, 24, 22)
    _spheroid(t, 12, -20, 86, 18, 16, n=10, steps=4)
    _spheroid(t, -14, 22, 88, 16, 14, n=10, steps=4)
    _spheroid(t, 26, -2, 92, 14, 13, n=10, steps=4)
    _spheroid(t, -24, 4, 82, 13, 12, n=10, steps=4)
    mesh_asset("planter_sq_shrub", t, "leaf_shrub")
    for key, mk, offs in (("flower_w", "flower_white", [(24, 20, 104), (-20, 14, 108), (6, -26, 106)]),
                          ("flower_r", "flower_red", [(-24, -16, 102), (20, -14, 108), (-6, 26, 104)])):
        t = MD()
        for (x, y, z) in offs:
            _spheroid(t, x, y, z, 8, 7, n=10, steps=4)
        mesh_asset(key, t, mk)
    t = MD()
    t.box(-35, 35, -120, 120, 0, 48, 2)
    t.box(-40, 40, -126, 126, 46, 56, 2)
    mesh_asset("planter_long_stone", t, "planter")
    t = MD()
    t.box(-30, 30, -114, 114, 48, 53, 1)
    mesh_asset("planter_long_soil", t, "soil")
    t = MD()
    for yy in (-80, -28, 28, 80):
        _spheroid(t, 0, yy, 78, 30, 26)
    for yy in (-54, 0, 54):
        _spheroid(t, 6, yy, 94, 20, 16, n=12, steps=4)
    mesh_asset("planter_long_shrub", t, "leaf_shrub")
    t = MD()
    t.box(-55, 55, -55, 55, 0, 58, 2)
    t.box(-60, 60, -60, 60, 56, 66, 2)
    mesh_asset("olive_planter_stone", t, "planter")
    t = MD()
    t.box(-49, 49, -49, 49, 58, 63, 1)
    mesh_asset("olive_planter_soil", t, "soil")
    t = MD()
    t.lathe(0, 0, [(56, 15), (95, 11), (150, 8), (215, 6)], 16, top=True, bottom=True)
    t.bar((0, 0, 200), (55, 20, 265), 7)
    t.bar((0, 0, 205), (-45, -25, 258), 6)
    t.bar((0, 0, 210), (10, -55, 272), 6)
    t.bar((0, 0, 208), (-20, 45, 282), 5)
    t.bar((40, 14, 250), (78, 34, 288), 3.5)
    t.bar((-34, -18, 245), (-66, -34, 278), 3.5)
    t.bar((8, -42, 255), (22, -70, 282), 3.2)
    t.bar((-12, 36, 258), (-30, 62, 286), 3.0)
    mesh_asset("olive_trunk", t, "bark")
    mesh_asset("olive_crown_a", _olive_crown_md(0), "leaf_shrub")
    mesh_asset("olive_crown_b", _olive_crown_md(1), "leaf_shrub")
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
    for a in (15, 75, 135):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        t.bar((-32 * ca, -32 * sa, 41), (32 * ca, 32 * sa, 37), 7.0)
    mesh_asset("firepit_logs", t, "black")
    t = MD()
    for yy in (-22, 0, 22):
        t.bar((-44, yy, 50), (44, yy, 50), 2.5)
    t.ring_bars(0, 0, 50, 46, 2.0, 24)
    mesh_asset("firepit_grate", t, "dark_metal")
    # lantern post: turned dark pole with framed glass lantern and cap; festoon post with a bulb finial
    t = MD()
    t.lathe(0, 0, [(0, 17), (6, 17), (10, 8), (292, 5.5), (300, 8)], 16, top=True, bottom=True)
    for sx in (-11.0, 11.0):
        for sy in (-11.0, 11.0):
            _box(t, sx - 1.5, sx + 1.5, sy - 1.5, sy + 1.5, 302, 338, 0.6)
    t.lathe(0, 0, [(334, 26), (344, 18), (356, 2)], 16, top=True, bottom=False)
    t.disc(0, 0, 334, 26, 16, up=-1.0)                                      # the cap's soffit plate, facing down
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
    # tabletop dressing: bottle (two shapes), goblet, plate, candle on its dish
    t = MD()
    t.lathe(0, 0, [(0, 4.3), (15, 4.3), (19, 3.6), (26, 1.5), (29, 1.5), (31, 2.0)], 14, top=True, bottom=True)
    mesh_asset("bottle", t, "bottle")
    t = MD()
    t.lathe(0, 0, [(0, 5.2), (10, 5.2), (14, 4.4), (22, 3.0), (26, 2.4), (28, 1.4)], 14, top=True, bottom=True)
    mesh_asset("bottle2", t, "bottle")
    t = MD()
    t.lathe(0, 0, [(0, 3.6), (2, 3.6), (4, 1.2), (10, 1.2), (13, 2.2), (24, 4.8)], 14, top=True, bottom=True)
    mesh_asset("goblet", t, "glass")
    t = MD()
    t.lathe(0, 0, [(2, 10), (3, 14), (5, 14), (5, 11), (3.5, 11)], 20, top=True, bottom=True)
    mesh_asset("plate", t, "stone_white")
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
        t.box(-4.6, 4.6, -L / 2, L / 2, -28, -20, 1.0)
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
    t.box(-1, 1, -132, 132, 14, 102, 0.4)
    mesh_asset("rail_glass", t, "glass")
    t = MD()
    _box(t, -5, 5, -5, 5, 0, 112, 1.5)
    mesh_asset("rail_post", t, "dark_metal")
    # deck: a structural slab and 1 m stone flags laid over it (tight joints show the slab), plus the stone skirt
    # strip that closes a deck's low side
    t = MD()
    t.box(-50, 50, -50, 50, -12, -2, 0.8)
    mesh_asset("deck_base", t, "stone")
    t = MD()
    t.box(-48, 48, -48, 48, -3, 0, 0.8)
    mesh_asset("flag", t, "pavers")
    t = MD()
    t.box(-5, 5, -50, 50, -50, 17, 1.0)
    mesh_asset("skirt", t, "stone")
    # glow strip (a 100 cm chamfered strip, scaled along its length by instances)
    t = MD()
    t.box(-50, 50, -2, 2, -1, 1, 0.4)
    mesh_asset("strip_glow", t, "bulb_warm")
    log(f"meshes: {len(MESHES)} built in {ASSETS} (SM_Hotx_*)")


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


NO_SHADOW = ("glow", "glass", "bulb", "lantern", "wire", "candle", "flower")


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
        """A 1 cm festoon wire: a thin engine cylinder stretched between two world points (the only engine
        shape used, and only as cable next to the bulbs; r2_oldtown_life's pattern)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.2:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.q.setdefault((label, CYL, mk), []).append(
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
        px, py = rel(0, 0, a, 40, 0)
        tf.mesh("plate", px, py, 73)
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
    """A wine bar: a stone counter with a pale top, dark panelled front and brass foot rail; stools along it; a
    back-bar behind with pale shelves of bottles, glow strips under the shelves and the lit name board over it.
    Local +x is the guest side (the counter front faces +x)."""
    bf = f.sub(lx, ly, yaw)
    put_all(bf, (f"counter{L}_stone", f"counter{L}_top", f"counter{L}_dark", f"counter{L}_brass"))
    n_stool = max(2, int(L // 150))
    for i in range(n_stool):
        sy = -L / 2 + 120 + (L - 240) * i / max(1, n_stool - 1)
        put_all(bf, ("stool_seat", "stool_frame"), 100, sy, 0, yaw=180.0 + rng.uniform(-6, 6), sz=1.3)
    bb = bf.sub(-185, 0, 0)
    put_all(bb, (f"backbar{L}_dark", f"backbar{L}_shelf"))
    for shelf_top in (61, 105, 149, 193):
        nb = max(3, int(L // 85))
        for i in range(nb):
            by = -L / 2 + 60 + (L - 120) * i / max(1, nb - 1) + rng.uniform(-9, 9)
            bb.mesh("bottle2" if i % 3 == 1 else "bottle", 2, by, shelf_top, yaw=rng.uniform(0, 360))
        bb.mesh("strip_glow", 15, 0, shelf_top - 6, yaw=90.0, sx=(L - 60) / 100.0)
    bb.mesh("strip_glow", 18, 0, 226, yaw=90.0, sx=(L - 40) / 100.0)
    sign_len = 560 if L >= 500 else 400
    put_all(bb, (f"sign{sign_len}_board", f"sign{sign_len}_brass"), 10, 0, 267)
    bb.text("bar_name", name, 17, 0, 267, 20 if sign_len == 560 else 17, (255, 224, 182))
    put_all(bf, ("bottle",), -6, -L / 5, 109)
    bf.mesh("goblet", 14, L / 6, 109)
    bf.mesh("goblet", -12, L / 4, 109)
    bump("bars")
    return bf


def pergola_set(f, lx, ly, yaw, w, d):
    pf = f.sub(lx, ly, yaw)
    put_all(pf, (f"pergola{w}_{d}_dark", f"pergola{w}_{d}_vine"))
    bump("pergolas")
    return pf


def planter_set(f, lx, ly, yaw, kind, rng):
    """A stone planter: square with a clipped shrub and flowers, long with a shrub row, or a big olive tree."""
    pf = f.sub(lx, ly, yaw + rng.uniform(-10, 10))
    if kind == "square":
        put_all(pf, ("planter_sq_stone", "planter_sq_soil", "planter_sq_shrub", "flower_w", "flower_r"))
    elif kind == "long":
        put_all(pf, ("planter_long_stone", "planter_long_soil", "planter_long_shrub"))
    else:
        crown = "olive_crown_a" if rng.random() < 0.5 else "olive_crown_b"
        s = rng.uniform(0.92, 1.08)
        put_all(pf, ("olive_planter_stone", "olive_planter_soil"))
        put_all(pf, ("olive_trunk", crown), 0, 0, 0, sx=s, sy=s, sz=s)
    bump("planters")


def firepit_set(f, lx, ly, yaw):
    """A stone fire pit with ash, glowing coals and a grate; a small warm light over the coals."""
    pf = f.sub(lx, ly, yaw)
    put_all(pf, ("firepit_stone", "firepit_ash", "firepit_coals", "firepit_logs", "firepit_grate"))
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


def festoon(b, f, x0, y0, wz0, x1, y1, wz1, sag=60.0, step=240.0, what="festoon lights"):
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
        b.mesh("bulb", p[0], p[1], p[2] - 2, yaw)
    bump("festoon spans")


def deck_set(f, w, d):
    """A stone terrace deck (top at f's z 0): a structural slab with 1 m stone flags laid over it (their joints
    show the slab), and a stone skirt round the edge, 1 cm proud of the flags, closing the gap to lower ground.
    Flags butt edge to edge; w and d are whole metres so the grid fits exactly."""
    nx, ny = int(round(w / 100.0)), int(round(d / 100.0))
    f.mesh("deck_base", 0, 0, 0, sx=w / 100.0, sy=d / 100.0)
    for i in range(nx):
        for j in range(ny):
            f.mesh("flag", -w / 2 + 100.0 * (i + 0.5), -d / 2 + 100.0 * (j + 0.5))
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
    sf.text("venue_name", name, 9, 0, 172, 17, (255, 224, 182))
    bump("name signs")


def glass_rail_run(f, lx0, ly0, lx1, ly1):
    """Glass rail segments along one straight deck edge from local (lx0, ly0) to (lx1, ly1): dark posts and shoe,
    a steel top rail, a glass panel 110 cm high. The segment mesh runs along its local y, so a segment turned to
    the edge direction takes yaw = edge angle - 90."""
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
def wine_bar(f, name, rng):
    """A 16 m x 11 m wine bar on a stone deck (see the module docstring for the layout)."""
    deck_set(f, 1600, 1100)
    bar_set(f, -360, 0, 0, 700, name, rng)
    pergola_set(f, 180, 0, 0, 700, 900)
    for ly in (-280, 0, 280):
        dining_set(f, 180, ly, 0, rng)
    lounge_set(f, 420, -330, 0)
    # fire-pit lounge on the front-right of the deck
    firepit_set(f, 600, 290, 0)
    armchair_set(f, 470, 290, 0)
    armchair_set(f, 600, 160, 90.0)
    armchair_set(f, 600, 420, -90.0)
    # planting: olives beside the back-bar, long planters along the front edge
    planter_set(f, -700, -440, 0, "olive", rng)
    planter_set(f, -700, 440, 0, "olive", rng)
    planter_set(f, 735, -30, 0, "long", rng)
    planter_set(f, 735, 320, 0, "long", rng)
    lantern_set(f, 700, -480)
    lantern_set(f, 700, 480)
    p_s = festoon_post_set(f, 750, -505)
    p_n = festoon_post_set(f, 750, 505)
    w_s = (500, -420, 262)
    w_n = (500, 420, 262)
    festoon(f.b, f, p_s[0], p_s[1], f.oz + p_s[2], w_s[0], w_s[1], f.oz + w_s[2], sag=55)
    festoon(f.b, f, p_n[0], p_n[1], f.oz + p_n[2], w_n[0], w_n[1], f.oz + w_n[2], sag=55)
    festoon(f.b, f, p_s[0], p_s[1], f.oz + p_s[2], p_n[0], p_n[1], f.oz + p_n[2], sag=85)
    festoon(f.b, f, w_s[0], w_s[1], f.oz + w_s[2], w_n[0], w_n[1], f.oz + w_n[2], sag=60)
    f.light(180, 0, 235, 420, 1050)
    f.light(-360, 0, 230, 300, 800)
    bump("wine bars")


def cafe_terrace(f, name, rng):
    """A 12 m x 9 m cafe terrace: vine pergola with dining tables, a small bar, an umbrella table, a lounge."""
    deck_set(f, 1200, 900)
    pergola_set(f, -60, 0, 0, 500, 700)
    dining_set(f, -60, -170, 0, rng)
    dining_set(f, -60, 170, 0, rng)
    bar_set(f, -370, -240, 0, 300, name, rng)
    dining_set(f, 360, 200, 0, rng, umbrella="cream")
    lounge_set(f, 280, -270, 0)
    planter_set(f, -480, 180, 0, "long", rng)
    planter_set(f, 520, -60, 0, "olive", rng)
    planter_set(f, 460, 330, 90.0, "square", rng)
    signpost_set(f, 550, 180, 0, name)
    p_s = festoon_post_set(f, 520, -390)
    p_n = festoon_post_set(f, 520, 390)
    festoon(f.b, f, p_s[0], p_s[1], f.oz + p_s[2], 160, -320, f.oz + 262, sag=55)
    festoon(f.b, f, p_n[0], p_n[1], f.oz + p_n[2], 160, 320, f.oz + 262, sag=55)
    festoon(f.b, f, p_s[0], p_s[1], f.oz + p_s[2], p_n[0], p_n[1], f.oz + p_n[2], sag=80)
    f.light(-60, 0, 235, 380, 950)
    f.light(-370, -240, 210, 220, 650)
    bump("cafe terraces")


def roof_taverna(f, name, rng):
    """A 12 m x 11 m rooftop taverna (Athens-style): glass rails on the front and side edges, a bar with stools,
    a pergola dining table, a lounge facing the view, olive planters in the front corners, festoon lights."""
    deck_set(f, 1200, 1100)
    glass_rail_run(f, 575, -550, 575, 550)         # front edge (the view side)
    glass_rail_run(f, -550, 535, 550, 535)         # side edges
    glass_rail_run(f, -550, -535, 550, -535)
    for sy in (-535, 535):
        f.mesh("rail_post", 575, sy, 0)
    bar_set(f, -360, 0, 0, 500, name, rng)
    pergola_set(f, 0, -100, 0, 500, 700)
    dining_set(f, 0, -100, 0, rng)
    sofa_set(f, 300, 180, 0)
    coffee_table_set(f, 418, 180, 0)
    armchair_set(f, 320, -20, 0)
    armchair_set(f, 320, 380, 0)
    # a cafe table at the front-left corner, chairs on its west, north and south sides (view side open)
    tf = f.sub(340, -360, 0)
    put_all(tf, ("dining_top", "dining_base", "umb_pole", "umb_canopy_red"))
    put_all(tf, ("candle_dish", "candle"), 18, 12, 73)
    chair_set(tf, -82, 0, 0)
    chair_set(tf, 0, 82, -90.0)
    chair_set(tf, 0, -82, 90.0)
    bump("roof cafe tables")
    planter_set(f, 505, -455, 0, "olive", rng)
    planter_set(f, 505, 455, 0, "olive", rng)
    planter_set(f, -520, -420, 0, "square", rng)
    planter_set(f, -520, 420, 0, "square", rng)
    lantern_set(f, 500, -300)
    lantern_set(f, 500, 300)
    festoon(f.b, f, 220, -420, f.oz + 262, 220, 220, f.oz + 262, sag=60)
    festoon(f.b, f, 220, 220, f.oz + 262, -523, 250, f.oz + 240, sag=75)
    festoon(f.b, f, 220, -420, f.oz + 262, -523, -250, f.oz + 240, sag=75)
    f.light(0, -100, 235, 380, 950)
    f.light(-360, 0, 210, 260, 750)
    bump("rooftop tavernas")


BUILDERS = {"wine": wine_bar, "cafe": cafe_terrace, "roof": roof_taverna}
FOOT = {"wine": (1600.0, 1100.0, 430.0), "cafe": (1200.0, 900.0, 430.0), "roof": (1200.0, 1100.0, 430.0)}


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


def oldtown_uses(blocks, centre):
    """The same whole-block use split r2_oldtown.py makes (same seeds), so this script knows which block is open."""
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
    out = dict(zip(sorted(blocks, key=OP.seed), uses))
    clock = min(blocks, key=lambda bl: math.hypot(block_inner(bl)[0] - centre[0], block_inner(bl)[1] - centre[1]))
    if out.get(clock) != "clock_tower":
        other = next(bl for bl in out if out[bl] == "clock_tower")
        out[clock], out[other] = out[other], out[clock]
    return out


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
    local = Batch()
    try:
        BUILDERS[kind](Frame(local, wx, wy, zt + 2.0, yaw), name, rng)
    except Exception as e:  # noqa: BLE001
        log(f"FAILED building {what} ({name}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        SKIPPED.append(what)
        return False
    b.merge(local)
    PLACES.append(f"{kind} '{name}' on {block} at ({wx:.0f}, {wy:.0f}) yaw {yaw:.0f}")
    log(f"placed {kind} '{name}' on {block} at ({wx:.0f}, {wy:.0f}) yaw {yaw:.0f}, ground {min(zs):.0f}..{zt:.0f}")
    bump("places")
    return True


# ------------------------------------------------------------------ roofs (city_rooftops' trace, Old Town only)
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
    all on one flat otwx_ slab within 25 cm. None otherwise (a pitched slate roof fails as soon as two samples
    differ)."""
    lo = hi = None
    for i in range(5):
        for j in range(5):
            x, y = rel(cx, cy, yaw, -w / 2 + w * i / 4.0, -d / 2 + d * j / 4.0)
            z, who = roof_at(clear, x, y)
            if z is None or not who.startswith("otwx_"):
                return None
            lo = z if lo is None else min(lo, z)
            hi = z if hi is None else max(hi, z)
            if hi - lo > 25.0:
                return None
    return hi


def try_roof(b, clear, blocks, street_min, placed_centres):
    """Find one rooftop taverna spot: scan Old Town on a 15 m lattice for high otwx_ hits, then try the points
    nearest their block centre first (a flat deck is centred on its block; pitched house roofs sit at its edges
    and fail the flat support trace). Returns True when one fitted."""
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
            if z is None or not who.startswith("otwx_"):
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
    log(f"roof scan: {len(pts)} lattice points on high otwx_ tops (before the flat-footprint trace)")
    for _dist, x, y, bl in pts[:80]:
        gmin = street_min.get(bl)
        yaw = math.degrees(math.atan2(cy_t - y, cx_t - x))
        rz = roof_support(clear, x, y, yaw, w, d)
        if rz is None:
            continue
        bx0, bx1, by0, by1 = rect_bounds(x, y, w, d, yaw)
        if not clear.is_clear(bx0, bx1, by0, by1, rz + 1.0, rz + h, margin=ROOF_MARGIN,
                              what=f"rooftop taverna on {bl}"):
            continue
        clear.claim(bx0 - ROOF_MARGIN, bx1 + ROOF_MARGIN, by0 - ROOF_MARGIN, by1 + ROOF_MARGIN,
                    rz + 1.0, rz + h)
        name = next_name("roof")
        local = Batch()
        rng = random.Random(OP.seed(bl) + 276)
        try:
            roof_taverna(Frame(local, x, y, rz + 8.0, yaw), name, rng)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED building rooftop taverna on {bl} ({name}), nothing kept: {e}\n"
                f"{traceback.format_exc()[-1200:]}")
            return False
        b.merge(local)
        placed_centres.append((x, y))
        PLACES.append(f"roof '{name}' on {bl} at ({x:.0f}, {y:.0f}) z {rz:.0f} yaw {yaw:.0f}")
        log(f"placed rooftop taverna '{name}' on {bl} at ({x:.0f}, {y:.0f}) roof z {rz:.0f} "
            f"({rz - gmin:.0f} cm over the streets), yaw {yaw:.0f}")
        bump("places")
        return True
    log("no (further) flat free Old Town roof at least 12 m x 11 m and 15 m up fitted a taverna (Old Town "
        "houses are pitched; only a flat deck can pass)")
    return False


# ------------------------------------------------------------------ candidates
def ground_candidates(block, use):
    """Fixed candidate spots for one block, in the order they are tried: (kind, x, y, yaw)."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    tx, ty = DP.DISTRICTS[THEME]["centre"]
    spots = []

    def ring(radius, angles, kind):
        for a in angles:
            x, y = rel(cx, cy, a, radius, 0)
            spots.append((kind, x, y, a + 180.0))

    def toward(x, y, kind):
        spots.append((kind, x, y, math.degrees(math.atan2(ty - y, tx - x))))

    if use == "square":
        ring(1950, (0, 90, 180, 270, 45, 135, 225, 315), "cafe")
        ring(2100, (45, 225, 135, 315), "wine")
    elif use == "clock_tower":
        ring(2150, (45, 135, 225, 315, 0, 90, 180, 270), "cafe")
        ring(2300, (90, 270), "wine")
    elif use in ("wine_bar_row", "bistro_court"):
        for lx, ly in ((0, 0), (1100, 1100), (-1100, -1100), (1100, -1100), (-1100, 1100)):
            x, y = rel(cx, cy, fy, lx, ly)
            toward(x, y, "wine" if (lx, ly) == (0, 0) else "cafe")
    elif use == "park":
        for sx, sy in ((1500, 1500), (-1500, -1500), (1500, -1500), (-1500, 1500), (0, 0)):
            toward(cx + sx, cy + sy, "cafe")
    else:
        toward(cx, cy, "cafe")
        for sx, sy in ((1600, 1600), (-1600, -1600), (1600, -1600), (-1600, 1600)):
            toward(cx + sx, cy + sy, "cafe")
    # the forecourt band on the front side, where a wine bar, bistro or hotel frontage leaves room
    if use in ("wine_bar_row", "bistro_court", "boutique_hotel", "parking"):
        for u in (-1600, 1600):
            x, y = rel(cx, cy, fy, 3800, u)
            spots.append(("cafe", x, y, fy))
    # generic quarters on every block, last resort
    for sx, sy in ((-1700, 1700), (1700, -1700), (-1700, -1700), (1700, 1700)):
        toward(cx + sx, cy + sy, "cafe")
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
    log("photoreal pass 476: rel() y term fixed (every turned frame); roof pergola and dining table 50 cm along +y; "
        "bar stools x 128 -> 100, 1.3x tall; back-bar shelves re-spaced")

    blocks = DP.theme_blocks(THEME)
    DISTRICT = district_bounds(blocks)
    log(f"Old Town district bounds (blocks A-D x S7-S8): {DISTRICT}")
    clear = CC.Clearance(own_prefix=P, log=log)
    uses = oldtown_uses(blocks, DP.DISTRICTS[THEME]["centre"])
    log("uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in sorted(blocks, key=OP.seed)))

    batch = Batch()

    # rooftop tavernas first (the Athens view places), at most two, on trace-found flat roofs
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    street_min = {bl: block_street_min(clear, bl) for bl in blocks}
    roof_centres = []
    for _ in range(2):
        if len(PLACES) >= MAX_PLACES:
            break
        if not try_roof(batch, clear, blocks, street_min, roof_centres):
            break

    # ground places, block by block in seed order, candidates in their fixed priority order
    for block in sorted(blocks, key=OP.seed):
        if len(PLACES) >= MAX_PLACES:
            break
        rng = random.Random(OP.seed(block) + 276)
        n_here = 0
        for kind, wx, wy, yaw in ground_candidates(block, uses[block]):
            if len(PLACES) >= MAX_PLACES or n_here >= PER_BLOCK:
                break
            if try_ground(batch, clear, kind, wx, wy, yaw, block,
                          f"{kind} place on {block} at ({wx:.0f}, {wy:.0f})", rng):
                n_here += 1

    batch.flush()
    log("places: " + ("; ".join(PLACES) if PLACES else "none - no clear spot in Old Town, district left as built"))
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
