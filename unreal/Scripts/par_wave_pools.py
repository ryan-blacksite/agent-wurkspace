"""par_wave_pools (SWARM.md job 637, label prefix pwvx_, folder City/Paradise/WavePools).
Photoreal pass (job 676): same prefix pwvx_, same folder, edits this script in place.

Ryan's request, word for word (SWARM.md row 637): "Wave-pool beaches in the apartment podiums
(rideable): a sloped sand beach into a wave pool, a wave machine house, lifeguard towers,
cabanas, a beach bar"

SWARM.md job 676, word for word: "Photoreal pass on par_wave_pools.py (job 637) by a different
AI family from its author (Muse Ember; Muse Spark and Muse Ember are one family, so not a Muse
worker), edits that script"

Governing text (SWARM.md "Passes on 550-592 and paradise layer 3 (593-649, Dec 13)", word for
word): "630-649 are new add-only hangouts for every family. Same rules as 550-569 and 573-592:
your own prefix and folder, city_clear.Clearance before every piece, stand on clear.ground(x, y),
skip and log where that finds nothing, invented names, no people, no real brands, no browns on
furniture, never Ryan's tower, clear of every earlier job's pieces. 637 wave pools must be
rideable: a walkable sand slope into the water and a wave house, inside the apartment podiums
next to the amenity decks without moving them. ... Every RULES.md pass holds. No final pass."

And Ryan's apartment rule (top of SWARM.md): "Apartments can't be normal apartments... they have
to be fucking awesome to explore and have absurd amenities like lagunas/wave pools with beaches
and water parks (that the user can actually go on)... And everything beautiful! LFG"

What it builds (label prefix pwvx_, folder City/Paradise/WavePools):
one wave pool per apartment district (northwest, neighborhoods, uptown, gardens), each on its
own stone podium deck inside an apartment block, next to the amenity decks job 291-299 built:
  - a rectangular wave pool: open basin (tiled floor, tiled walls, open water sheet below deck
    level, coping ring sunk into the wall tops, never a slab over the water), an underwater
    ledge along the walls, solid entry steps through a gap in the east wall;
  - a sloped sand beach running down into the water (one continuous walkable sand wedge from
    the north deck, a darker wet band at the waterline, foam strips on the surface, stone side
    curbs);
  - a wave machine house on the deep (south) wall: render housing with a dark cap, three
    louvred grille vents with steel bars and water jets into the pool, cooling fins, a name
    plate, a lit service window;
  - two glazed lifeguard towers (slanted braced legs, warm cabin behind glass, front balcony
    and rail, roof, flag, ladder) watching the water from the beach corner and the south deck;
  - a cabana row of curtained cabanas with daybeds on the east deck facing the pool
    (four, three on the smallest podium);
  - a beach bar (fluted counter, stone top, LED strip, stools, back bar with lit bottle
    shelves, post canopy with hanging lanterns, lit invented-name sign, menu board);
  - loungers with umbrellas along the beach deck, two canopy daybeds, bistro sets by the bar,
    palms (real SM_ext_palm scaled, built fallback otherwise), hollow shrub planter beds,
    tiki torches, path lamps and bollards, festoon lights over the bar court, a lit entry
    sign and a shadowless wash light over the water.

Where (checked at run time, nothing guessed): candidate spots are generated on a lattice
inside the blocks of district_plan.theme_blocks() for the four apartment districts, keeping
each footprint and its plinth rim at least 12 m inside the block line (sidewalks and crossings
stay clear). Spots nearest an existing amenity-job pool deck are tried first: the script
collects the instance centres of every "water" actor belonging to another job's amen_* prefix
and ranks spots by distance to the nearest one, so each wave pool joins a podium amenity deck
that is already there. If the level has no amenity water yet, the ranking falls back to the
most interior spots. Every spot passes city_clear.Clearance (ground traced with
clear.ground(x, y), ground range at most 300 cm, footprint and plinth rim clear up to full
height) and is claimed before building. The podium deck is built as stone-and-paver strips
round the open basin shaft, so the basin floor, walls and water show and nothing is sealed
under a solid slab; the sand slope butts the side curbs and a back curb. A district where no
spot fits at any of the three sizes is logged and skipped.

Safety: the only actors ever destroyed are pwvx_* from a previous run of this script
(destroyed after every material and kit mesh has loaded, so a missing asset leaves the old
build intact). Nothing existing is moved, hidden, re-materialled or deleted; nothing is
hidden by this job. Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and
material), signs are lit TextRender actors, lights are shadowless point lights, and there
are no people.

Dec 13 photoreal pass (job 676). What changed (every wave pool stays where it was):
- No engine primitives left: every box, cylinder, cone and sphere is now a real generated
  mesh (chamfered sections, 24-sided turned parts, a UV sphere), built once and instanced.
  Nothing is scaled across its thickness, so a 1 cm rail stays 1 cm.
- The cabana, bar, lifeguard tower, lounger, umbrella, daybed, bistro set, lamp, bollard and
  tiki torch are real prop meshes now (frames, slats, flutes, turned bases, canopies with a
  real drape and valance, glass panes with a warm interior behind them), not stacks of cubes.
- The sand beach is one continuous wedge with a smooth slope (the old three pitched slabs had
  coplanar overlaps at their joints) and the wet band follows its real top line.
- The basin gets pool tile on its floor and walls, a proper coping with a chamfered edge, and
  the real pool-water, beach-sand and wet-sand materials from the project's beach and pool
  kits; the umbrellas and cushions use the fabric materials made for them.
- Brass (a bronze-brown) is gone: hardware is brushed steel.
- Fixed: Batch.rollback indexed its counts tuple wrongly (it deleted the wrong queued pieces);
  the festoon bulbs intersected their holders; the palm fallback passed Frame.ell a pitch it did
  not take (a run-stopping TypeError on any machine without the leaf mesh); the beach curbs
  floated over the sand slope (they cap the side walls now); the sand slabs' wet band was
  pitched against its slope.

Run in the live editor (PC session only, after the apartment districts and their amenity
jobs in PC order):
    py "Scripts/par_wave_pools.py"
Log: par_wave_pools.txt next to this script. Safe to re-run (destroys only pwvx_* first).
Model: SubQ Savant 1.4 Free (photoreal pass 676; original build was Muse Ember 1.1 Free)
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

P = "pwvx_"
FOLDER = "City/Paradise/WavePools"
ASSETS = "/Game/City/Paradise/WavePools"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
PB = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"

# Existing materials only, first choice first. A key with nothing loadable stops the run
# before anything is destroyed (RULES checklist item 8). Every path was verified under
# unreal/Content/ on this branch.
MATS = {
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "pavers_light": [PB + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "render": [RB + "M_RBT_Render", SF + "MI_SF_StoneLight"],
    "glass": [SF + "MI_SF_Glass", "/Game/City/Paradise/SkyPools/M_Pskx_Glass"],
    "glass_teal": ["/Game/Bay/MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "warm_glass": ["/Game/City/Shops/M_SHOP_WarmGlass", SG + "M_SGN_GlowWarm"],
    "warm_glow": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "awning_red": [LX + "M_Lifex_AwningRed", LX + "M_Lifex_AwningTeal"],
    "umbrella": ["/Game/City/Hangout/Business/M_HBZX_Umbrella", LX + "M_Lifex_UmbCream"],
    "cushion": ["/Game/City/Hangout/RiverWalk/M_Hrwx_CushionCream", LX + "M_Lifex_UmbCream"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "bark": [LX + "MI_Lifex_BarkDark", PB + "MI_ParkX_BarkDark"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "leaf": [PB + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "box_leaf": [PB + "MI_ParkX_Leaf_shrub_a", LX + "M_Lifex_LeafA"],
    "flower_red": [LX + "M_Lifex_FlowerRed", LX + "M_Lifex_FruitRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold", LX + "M_Lifex_FruitYellow"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "candle": [LX + "M_Lifex_Candle", LX + "M_Lifex_BulbWarm"],
    "flame": ["/Game/Materials/CEO/M_CEO_Flame", SG + "M_SGN_GlowWarm"],
    "water": ["/Game/City/Paradise/SkyPools/M_Pskx_PoolWater", PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "pool_tile": ["/Game/City/Hangout/Downtown/M_Hrtx_PoolTile", PL + "M_PLZ_White"],
    "pool_floor": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "sand": ["/Game/City/Hangout/BeachClub/M_Hbcx_Sand", "/Game/Bay/M_Bay_Sand", SF + "MI_SF_Sand"],
    "sand_wet": ["/Game/City/Hangout/BeachClub/M_Hbcx_SandWet", RB + "M_RB_PathGranite"],
    "foam": ["/Game/City/Hangout/BeachClub/M_Hbcx_TowelWhite", PL + "M_PLZ_White"],
    "jet": [PL + "M_PLZ_Jet", PL + "M_PLZ_Water"],
}

# Real kit meshes (loaded before anything is destroyed; a missing mesh only switches its
# builder to the built fallback). Paths verified under unreal/Content/.
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",        # pivot at the base, ~9.5 m at scale 1
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",      # ~1 m strap-leaf shrub, pivot at the soil
    "leaf": "/Game/City/StreetLife/SM_Lifex_LeafA",    # crossed leaf card for fallback crowns
}
REAL = {}          # mesh key -> loaded StaticMesh (only the ones that exist)
PALM_H = [950.0]   # SM_ext_palm height at scale 1 (read from its bounds when it loads)

# Invented names only (never a real business). Pools take them in order per district.
DISTRICTS = [
    ("northwest", ["SURGE BAY", "TIDELINE POOL", "BREAKER DECK"]),
    ("neighborhoods", ["CORAL SURGE", "THE WAVE POOL", "PALM BREAK BAY"]),
    ("uptown", ["SKY SURGE", "TIERED TIDELINE", "AERIE WAVE DECK"]),
    ("gardens", ["FERNWAVE POOL", "CANOPY SURGE", "THE LONG BREAK"]),
]
BAR_NAMES = ["THE WAVE BAR", "TIDE BAR", "SHORE BREAK BAR", "CURRENT BAR"]
AMEN_PREFIXES = ("amnwx_", "amnbx_", "amgdx_", "amhlx_", "amesx_", "amlkx_", "amupx_", "amdtx_",
                 "amwpx_", "amcpx_", "amfsx_", "ammkx_", "ammux_", "amcix_", "amrsx_", "amolx_",
                 "amtpx_", "amspx_")

LOG = []
COUNT = {}
SKIPPED = []
M = {}
POOL_PTS = []      # existing amenity-job water instance centres (world x, y), for spot ranking
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0          # deck top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
INSET = 1200.0         # every footprint stays this far inside its block line (sidewalk + walking width clear)
CHECK_H = 1000.0       # clearance height over the deck (lifeguard flagpoles are the tallest piece)
WATER_TOP = -25.0      # open water surface, local z (deck top is 0)
POOL_FLOOR = -150.0    # basin floor top
WALL_T = 40.0          # basin wall thickness
WALL_TOP = 10.0        # basin wall top (coping sits sunk into it)


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run
    before anything is destroyed (RULES checklist item 8)."""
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


def load_real_meshes():
    """The real kit meshes that exist (loaded before anything is destroyed, like the
    materials). A missing mesh is logged once here and its builder uses the fallback."""
    for key, path in MESH_PATHS.items():
        sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
        if sm is None:
            log(f"  note: real mesh {key} missing ({path}): built piece used instead")
            continue
        REAL[key] = sm
        if key == "palm":
            try:
                bb = sm.get_bounding_box()
                PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
            except Exception as e:  # noqa: BLE001
                log(f"  note: palm bounds not read ({e}); assuming {PALM_H[0]:.0f} cm")
    log(f"real meshes: {len(REAL)} of {len(MESH_PATHS)} loaded"
        + (f"; palm {PALM_H[0]:.0f} cm tall at scale 1" if "palm" in REAL else ""))


def discover_amen_pools():
    """Instance centres of every other job's amenity "water" actors, so spots nearest an
    existing podium pool deck are tried first. Read-only; if the amenity jobs have not run
    in this level yet, the list is empty and spots fall back to the most interior first."""
    pts = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(AMEN_PREFIXES) or "water" not in label.lower():
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            try:
                n = c.get_instance_count()
            except Exception:  # noqa: BLE001
                continue
            for i in range(n):
                try:
                    p = c.get_instance_transform(i, True).transform_location(unreal.Vector(0.0, 0.0, 0.0))
                except Exception:  # noqa: BLE001
                    continue
                pts.append((p.x, p.y))
    if len(pts) > 400:                       # subsample: ranking only needs the neighbourhoods of pools
        step = int(math.ceil(len(pts) / 400.0))
        pts = pts[::step]
    POOL_PTS.extend(pts)
    log(f"amenity pool decks found in level: {len(POOL_PTS)} water instance centres"
        + (" (spots nearest one are tried first)" if pts else "; none found, interior spots first"))


# ------------------------------------------------------------------ raw mesh builder
# The raw-mesh machinery of city_rooftops.py / amen_downtown.py, copied here (nothing is
# imported across jobs): every piece is a real mesh built once from raw triangles, each
# carrying one material. Local frame: base at z 0, centred on x 0, y 0 unless a builder says
# otherwise.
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
    """Raw mesh data. Each triangle keeps how it should face: ("away", point) for convex parts,
    ("out" / "in", axis point) for the walls of round parts round a vertical axis, ("dir",
    vector) for flat faces. oriented() turns every triangle to match, so the builders below
    need not care about winding."""

    def __init__(self):
        self.v, self.uv, self.t = [], [], []

    def _vert(self, p, uv=(0.0, 0.0)):
        self.v.append(tuple(float(c) for c in p))
        self.uv.append(uv)
        return len(self.v) - 1

    def quad(self, ps, face):
        i = [self._vert(p, u) for p, u in zip(ps, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))]
        self.t += [(i[0], i[1], i[2], face), (i[0], i[2], i[3], face)]

    def tri(self, ps, face):
        i = [self._vert(p) for p in ps]
        self.t.append((i[0], i[1], i[2], face))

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
        """A box with every edge chamfered by e (hard edges: each face, strip and corner has its
        own vertices)."""
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        if min(sx, sy, sz) <= 0.0:
            return self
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
        """A smooth round wall through prof [(z, r)] bottom to top; top/bottom caps on request.
        inner: the wall faces the axis."""
        rows = []
        for (z, r) in prof:
            rows.append([self._vert((cx + r * math.cos(2 * math.pi * j / n),
                                    cy + r * math.sin(2 * math.pi * j / n), z),
                                   (j / float(n), z / 100.0)) for j in range(n + 1)])
        face = ("in" if inner else "out", (cx, cy, 0.0))
        for i in range(len(rows) - 1):
            r0, r1 = prof[i][1], prof[i + 1][1]
            if r0 < 0.01 and r1 < 0.01:      # a zero-radius ring on both sides: nothing to draw
                continue
            for j in range(n):
                a, b, c, d = rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]
                if r0 < 0.01:               # the bottom ring is a pole: one real triangle, not two
                    self.t.append((a, c, d, face))
                elif r1 < 0.01:             # the top ring is a pole
                    self.t.append((a, b, c, face))
                else:
                    self.t += [(a, b, c, face), (a, c, d, face)]
        for cap, (z, r), up in ((top, prof[-1], 1.0), (bottom, prof[0], -1.0)):
            if cap and r > 0.01:
                self.disc(cx, cy, z, r, n, up)
        return self

    def cyl(self, cx, cy, z0, z1, r, n=24, top=True, bottom=False):
        return self.lathe(cx, cy, [(z0, r), (z1, r)], n, top, bottom)

    def disc(self, cx, cy, z, r, n=24, up=1.0):
        c = self._vert((cx, cy, z))
        rim = [self._vert((cx + r * math.cos(2 * math.pi * j / n),
                           cy + r * math.sin(2 * math.pi * j / n), z)) for j in range(n)]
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


MESHES = {}
MCACHE = {}


def mesh_asset(name, md):
    """A static mesh asset ASSETS/name from an MD (street_life.build_mesh's recipe with MD's
    facing rule). Re-runs reuse the asset already there."""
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
    MESHES[name] = sm
    return sm


def _dim(v):
    return int(round(v * 10.0))


def box_mesh(sx, sy, sz):
    """A chamfered box mesh at the real size (cached at 1 mm; no chamfer is ever scaled)."""
    sx, sy, sz = round(sx, 1), round(sy, 1), round(sz, 1)
    key = ("box", sx, sy, sz)
    sm = MCACHE.get(key)
    if sm is None:
        e = min(1.6, 0.16 * min(sx, sy, sz))
        sm = mesh_asset(f"SM_Pwvx_Bx_{_dim(sx)}_{_dim(sy)}_{_dim(sz)}",
                        MD().box(-sx / 2.0, sx / 2.0, -sy / 2.0, sy / 2.0, -sz / 2.0, sz / 2.0, e))
        MCACHE[key] = sm
    return sm


def unit_mesh(kind, n=24):
    """A 100 cm round part turned once: cylinder (r 50, 100 tall), cone (base r 50, 100 tall)
    or sphere (r 50). Instances scale it; round parts scale cleanly."""
    key = (kind, n)
    sm = MCACHE.get(key)
    if sm is None:
        if kind == "cyl":
            md = MD().cyl(0.0, 0.0, -50.0, 50.0, 50.0, n, top=True, bottom=True)
        elif kind == "cone":
            md = MD().lathe(0.0, 0.0, [(-50.0, 50.0), (50.0, 0.0)], n, top=False, bottom=True)
        else:
            prof = []
            for k in range(n + 1):
                z = -50.0 + 100.0 * k / n
                prof.append((z, math.sqrt(max(0.0, 2500.0 - z * z))))
            md = MD().lathe(0.0, 0.0, prof, n, top=False, bottom=False)
        sm = mesh_asset(f"SM_Pwvx_{kind.capitalize()}{n}", md)
        MCACHE[key] = sm
    return sm


def md_loft_x(prof, x0, x1):
    """A closed y-z profile extruded along x from x0 to x1 (a wedge, a ramp, a berm)."""
    md = MD()
    n = len(prof)
    area = sum(prof[i][0] * prof[(i + 1) % n][1] - prof[(i + 1) % n][0] * prof[i][1] for i in range(n))
    for i in range(n):
        y0, z0 = prof[i]
        y1, z1 = prof[(i + 1) % n]
        dy, dz = y1 - y0, z1 - z0
        nrm = (0.0, -dz, dy) if area < 0.0 else (0.0, dz, -dy)
        md.quad([(x0, y0, z0), (x0, y1, z1), (x1, y1, z1), (x1, y0, z0)], ("dir", nrm))
    cy = sum(p[0] for p in prof) / n
    cz = sum(p[1] for p in prof) / n
    for x, d in ((x0, -1.0), (x1, 1.0)):
        for i in range(n):
            y0, z0 = prof[i]
            y1, z1 = prof[(i + 1) % n]
            md.tri([(x, cy, cz), (x, y0, z0), (x, y1, z1)], ("dir", (d, 0.0, 0.0)))
    return md


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pwvx_ actor to clean up
    a.set_folder_path(FOLDER)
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "lit", "water", "jet", "bulb", "lantern", "wire", "sign", "uplight",
             "flame", "foam", "candle", "warm", "glass")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A wave pool builds into its own Batch, merged only
    if its spot checks out, so a failed pool leaves nothing behind."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, sm, mk, t):
        if mk is None:       # a real kit mesh keeps its own slot materials
            mk = "-"
        elif mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, sm, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, box_mesh(sx, sy, sz), mk, xform(x, y, z, yaw, pitch, roll, 1.0, 1.0, 1.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        n = 32 if max(r, ry) > 45.0 else 24
        self._put(label, unit_mesh("cyl", n), mk,
                  xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cone centred on x, y, z, apex up, its axis along local z before the turn."""
        if r < 0.3 or length < 0.3:
            return
        self._put(label, unit_mesh("cone", 24), mk,
                  xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, unit_mesh("sphere", 20), mk,
                  xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (its own size/pivot, scale factors about that pivot)."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, unreal.load_asset(mesh), mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def mesh_at(self, label, sm, mk, x, y, z, yaw=0.0):
        """One instance of an already-built mesh, unscaled (a prop batch placed in a frame)."""
        self._put(label, sm, mk, xform(x, y, z, yaw, 0.0, 0.0, 1.0, 1.0, 1.0))

    def prop(self, name, x, y, z, yaw=0.0, mats=None):
        """Every part of a composite prop at (x, y, z), turned yaw; mats overrides a part's
        material key by part name (cabana canopy and curtain colours)."""
        mats = mats or {}
        for part, md, mk in prop_parts(name):
            sm = MCACHE.get(("prop", name, part))
            if sm is None:
                sm = mesh_asset("SM_Pwvx_" + "".join(w.capitalize() for w in (name + "_" + part).split("_")), md)
                MCACHE[("prop", name, part)] = sm
            self._put(part, sm, mats.get(part, mk), xform(x, y, z, yaw, 0.0, 0.0, 1.0, 1.0, 1.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def snapshot(self):
        return ({k: len(v) for k, v in self.q.items()}, len(self.texts), len(self.lights))

    def rollback(self, snap):
        counts, nt, nl = snap
        for k in [k for k in self.q if k not in counts]:
            del self.q[k]
        for k, n in counts.items():
            del self.q[k][n:]
        del self.texts[nt:]
        del self.lights[nl:]

    def flush(self):
        n = 0
        for (label, sm, mk), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][2], kv[0][1].get_name())):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{sm.get_name()}", sm, None if mk == "-" else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_USED_LABELS = set()


def uniq(label):
    """A label that is unique in the run (a re-run destroys all pwvx_ actors first, so per-run is enough)."""
    n, k = label, 2
    while n in _USED_LABELS:
        n = f"{label}_{k}"
        k += 1
    _USED_LABELS.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the facade's outward normal)."""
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
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + uniq(label))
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
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz.
    box() takes lx, ly, z0 (bottom), z1 (top), sx (along x), sy (along y)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def at(self, lx, ly):
        """World (x, y) of a frame-local point (alias of world(), for the slope builders)."""
        return self.world(lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def cone(self, label, mk, lx, ly, zc, length, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + zc, length, r, self.yaw)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def bar(self, label, mk, lx0, ly0, z0, lx1, ly1, z1, thick):
        """A straight square beam between two local points (for rails, legs, braces)."""
        x0, y0 = self.world(lx0, ly0)
        x1, y1 = self.world(lx1, ly1)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        # positive pitch raises local +x (fix2_arts_life precedent): the old negated pitch
        # tilted every bar against its own slope
        pitch = math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz > 0 else -90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, self.oz + (z0 + z1) / 2.0,
                   ln, thick, thick, yaw, pitch)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def mesh(self, label, mesh, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def prop(self, name, lx, ly, z=0.0, yaw=0.0, mats=None):
        x, y = self.world(lx, ly)
        self.b.prop(name, x, y, self.oz + z, self.yaw + yaw, mats)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ composite props
# Every prop is built in its own local frame (x forward, y left, z up from its base) and
# instanced; the mesh is made once however many times the prop is placed.
PROP_BUILDERS = {}


def prop(name):
    def reg(fn):
        PROP_BUILDERS[name] = fn
        return fn
    return reg


PROP_CACHE = {}


def prop_parts(name):
    if name not in PROP_CACHE:
        PROP_CACHE[name] = PROP_BUILDERS[name]()
    return PROP_CACHE[name]


@prop("lounger")
def _p_lounger():
    """A poolside chaise: a slim steel frame on four tapered legs, a slatted seat, a reclined
    slatted back hinged at the rear, armrests, a mattress and a folded towel."""
    frame = MD()
    for sy in (-30.0, 30.0):
        frame.box(-105.0, 105.0, sy - 2.5, sy + 2.5, 20.0, 25.0, 0.6)
    for sx in (-88.0, 88.0):
        for sy in (-27.0, 27.0):
            frame.box(sx - 2.5, sx + 2.5, sy - 2.5, sy + 2.5, 0.0, 20.0, 0.5)
    x = -92.0
    while x <= 96.0:
        frame.box(x - 3.0, x + 3.0, -28.0, 28.0, 25.0, 28.5, 0.4)
        x += 16.0
    for sy in (-34.0, 34.0):
        frame.box(-52.0, 42.0, sy - 2.0, sy + 2.0, 47.0, 51.0, 0.5)
        frame.box(-50.0, -46.0, sy - 2.0, sy + 2.0, 25.0, 47.0, 0.4)
        frame.box(38.0, 42.0, sy - 2.0, sy + 2.0, 25.0, 47.0, 0.4)
    back = MD()
    back.box(-62.0, 0.0, -28.0, 28.0, 0.0, 4.0, 0.6)
    for k in range(4):
        back.box(-60.0 + 2.0 * k, -20.0 + 2.0 * k, -27.0, 27.0, 4.0 + 4.0 * k, 6.5 + 4.0 * k, 0.3)
    frame.add(back, (-52.0, 0.0, 25.0), pitch=36.0)
    pad = MD().box(-100.0, 90.0, -26.0, 26.0, 28.5, 40.0, 3.0)
    cush = MD().box(-58.0, 0.0, -24.0, 24.0, 0.0, 9.0, 2.0)
    pad.add(cush, (-52.0, 0.0, 40.0), pitch=36.0)
    towel = MD().box(58.0, 92.0, -19.0, 19.0, 40.0, 44.0, 1.0)
    return [("frame", frame, "dark_metal"), ("pad", pad, "cushion"), ("towel", towel, "flower_white")]


@prop("umbrella")
def _p_umbrella():
    """A parasol: a heavy turned base, a steel pole, a sixteen-rib fabric canopy and a finial."""
    base = MD().lathe(0.0, 0.0, [(0.0, 28.0), (7.0, 28.0), (9.0, 24.0), (11.0, 8.0)], 20, top=True, bottom=True)
    pole = MD().cyl(0.0, 0.0, 10.0, 250.0, 3.0, 12, top=False)
    canopy = MD().lathe(0.0, 0.0, [(226.0, 176.0), (236.0, 150.0), (245.0, 112.0),
                                  (252.0, 70.0), (257.0, 34.0), (260.0, 8.0)], 16, top=False, bottom=True)
    for k in range(16):
        a = 2.0 * math.pi * k / 16.0
        canopy.bar((0.0, 0.0, 259.0), (176.0 * math.cos(a), 176.0 * math.sin(a), 227.0), 1.6)
    finial = MD().lathe(0.0, 0.0, [(259.0, 4.0), (264.0, 4.0), (270.0, 2.0), (274.0, 0.0)], 10, top=False)
    return [("base", base, "black"), ("pole", pole, "steel"), ("canopy", canopy, "umbrella"),
            ("finial", finial, "steel")]


@prop("cabana")
def _p_cabana():
    """A curtained cabana: a stone pad, a steel frame with louvred back and side walls, four
    posts, a fabric roof with a valance, a curtain run on a rod, and a daybed with pillows."""
    pad = MD().box(-150.0, 150.0, -170.0, 170.0, -2.0, 6.0, 2.0)
    frame = MD()
    for sx in (-135.0, 135.0):
        for sy in (-155.0, 155.0):
            frame.box(sx - 5.0, sx + 5.0, sy - 5.0, sy + 5.0, 6.0, 256.0, 0.8)
    x = -130.0
    while x <= -100.0:
        frame.box(x - 2.0, x + 2.0, -155.0, 155.0, 6.0, 240.0, 0.4)
        x += 10.0
    for sy in (-155.0, 155.0):
        x = -94.0
        while x <= -8.0:
            frame.box(x - 2.0, x + 2.0, sy - 8.0, sy + 8.0, 6.0, 240.0, 0.4)
            x += 12.0
    for sy in (-155.0, 155.0):
        frame.box(-140.0, 140.0, sy - 3.0, sy + 3.0, 240.0, 256.0, 0.4)
    frame.box(-140.0, -136.0, -155.0, 155.0, 240.0, 256.0, 0.4)
    frame.box(136.0, 140.0, -155.0, 155.0, 240.0, 256.0, 0.4)
    roof = MD().box(-168.0, 168.0, -188.0, 188.0, 256.0, 266.0, 2.0)
    roof.box(-46.0, 46.0, -62.0, 62.0, 266.0, 278.0, 1.5)
    valance = MD()
    valance.box(160.0, 168.0, -188.0, 188.0, 224.0, 256.0, 0.6)
    valance.box(-168.0, -160.0, -188.0, 188.0, 224.0, 256.0, 0.6)
    valance.box(-168.0, 168.0, -188.0, -180.0, 224.0, 256.0, 0.6)
    valance.box(-168.0, 168.0, 180.0, 188.0, 224.0, 256.0, 0.6)
    curtain = MD()
    for k in range(7):
        yy = -138.0 + 46.0 * k
        curtain.box(118.0 + (5.0 if k % 2 else 0.0), 127.0, yy - 11.0, yy + 11.0, 108.0, 252.0, 0.8)
    rod = MD().bar((118.0, -160.0, 254.0), (118.0, 160.0, 254.0), 4.0)
    bed_base = MD().box(-105.0, 55.0, -105.0, 105.0, 6.0, 34.0, 2.0)
    bed_pad = MD().box(-100.0, 50.0, -100.0, 100.0, 34.0, 50.0, 3.0)
    bed_bolster = MD().box(-92.0, -64.0, -92.0, 92.0, 50.0, 68.0, 7.0)
    bed_pillow = MD()
    for sy in (-46.0, 46.0):
        bed_pillow.box(-58.0, -22.0, sy - 26.0, sy + 26.0, 50.0, 60.0, 3.0)
    bed_towel = MD().box(18.0, 44.0, -30.0, 30.0, 50.0, 54.0, 1.0)
    return [("pad", pad, "stone"), ("frame", frame, "dark_metal"), ("roof", roof, "awning_cream"),
            ("valance", valance, "awning_cream"), ("curtain", curtain, "awning_cream"), ("rod", rod, "steel"),
            ("bed_base", bed_base, "dark_metal"), ("bed_pad", bed_pad, "cushion"),
            ("bed_bolster", bed_bolster, "cushion"), ("bed_pillow", bed_pillow, "flower_white"),
            ("bed_towel", bed_towel, "flower_gold")]


@prop("daybed")
def _p_daybed():
    """A canopy daybed: a low platform, a thick mattress, a bolster and pillows, a folded
    towel, four posts and a fabric canopy with a valance."""
    base = MD().box(-110.0, 110.0, -100.0, 100.0, 0.0, 34.0, 2.0)
    pad = MD().box(-105.0, 105.0, -95.0, 95.0, 34.0, 52.0, 4.0)
    bolster = MD().box(-96.0, -68.0, -88.0, 88.0, 52.0, 70.0, 7.0)
    pillows = MD()
    for sy in (-44.0, 44.0):
        pillows.box(-62.0, -26.0, sy - 25.0, sy + 25.0, 52.0, 62.0, 3.0)
    towel = MD().box(20.0, 46.0, -30.0, 30.0, 52.0, 56.0, 1.0)
    posts = MD()
    for sx in (-112.0, 112.0):
        for sy in (-100.0, 100.0):
            posts.box(sx - 4.0, sx + 4.0, sy - 4.0, sy + 4.0, 0.0, 250.0, 0.5)
    canopy = MD().box(-120.0, 120.0, -108.0, 108.0, 250.0, 262.0, 1.5)
    valance = MD()
    valance.box(116.0, 124.0, -108.0, 108.0, 222.0, 250.0, 0.5)
    valance.box(-124.0, -116.0, -108.0, 108.0, 222.0, 250.0, 0.5)
    valance.box(-124.0, 124.0, -108.0, -100.0, 222.0, 250.0, 0.5)
    valance.box(-124.0, 124.0, 100.0, 108.0, 222.0, 250.0, 0.5)
    return [("base", base, "dark_metal"), ("pad", pad, "cushion"), ("bolster", bolster, "cushion"),
            ("pillows", pillows, "flower_white"), ("towel", towel, "flower_gold"),
            ("posts", posts, "dark_metal"), ("canopy", canopy, "awning_cream"), ("valance", valance, "awning_cream")]


@prop("bar")
def _p_bar():
    """The beach bar: a fluted counter with a stone top and LED strip, a steel footrail, four
    stools, a back cabinet with lit bottle shelves, a post canopy with valances and hanging
    lanterns, a name panel and a menu board."""
    body = MD()
    body.box(-58.0, -48.0, -186.0, 186.0, -2.0, 10.0, 1.0)
    body.box(-55.0, 12.0, -180.0, 180.0, 10.0, 100.0, 2.0)
    body.box(-60.0, 16.0, -184.0, 184.0, 96.0, 100.0, 1.0)
    flutes = MD()
    yy = -172.0
    while yy <= 172.0:
        flutes.box(11.5, 15.5, yy - 2.0, yy + 2.0, 14.0, 96.0, 0.4)
        yy += 10.0
    flutes.box(11.5, 17.5, -180.0, 180.0, 12.0, 16.0, 0.6)
    top = MD().box(-64.0, 40.0, -196.0, 196.0, 100.0, 109.0, 2.0)
    led = MD().box(29.0, 33.0, -176.0, 176.0, 96.0, 99.0, 0.3)
    rail = MD()
    rail.bar((54.0, -150.0, 19.0), (54.0, 150.0, 19.0), 4.0)
    for sy in (-120.0, -40.0, 40.0, 120.0):
        rail.bar((54.0, sy, 19.0), (38.0, sy, 19.0), 3.0)
    stool_metal = MD()
    stool_seat = MD()
    for sy in (-135.0, -45.0, 45.0, 135.0):
        stool_metal.lathe(70.0, sy, [(0.0, 21.0), (4.0, 21.0), (5.0, 17.0)], 16, top=True)
        stool_metal.cyl(70.0, sy, 4.0, 67.0, 3.5, 12, top=False)
        stool_metal.tube(70.0, sy, 26.0, 30.0, 17.0, 14.5, 20)
        stool_seat.cyl(70.0, sy, 67.0, 77.0, 21.0, 24)
    back = MD()
    back.box(-330.0, -290.0, -180.0, 180.0, 0.0, 120.0, 2.0)
    back.box(-292.0, -286.0, -190.0, 190.0, 120.0, 330.0, 1.0)
    shelves = MD()
    strips = MD()
    for z in (150.0, 210.0, 270.0):
        shelves.box(-286.0, -252.0, -180.0, 180.0, z, z + 6.0, 0.5)
        strips.box(-286.0, -282.0, -176.0, 176.0, z - 4.0, z - 2.0, 0.3)
    bottles_a, bottles_b = MD(), MD()
    for row, z in enumerate((156.0, 216.0, 276.0)):
        for i in range(9):
            yy = -160.0 + 40.0 * i + (4.0 if row % 2 else 0.0)
            tgt = bottles_a if (i + row) % 2 else bottles_b
            tgt.lathe(-264.0, yy, [(z, 4.0), (z + 20.0, 4.0), (z + 24.0, 3.2),
                                   (z + 29.0, 1.4), (z + 32.0, 1.2)], 10, top=True)
    posts = MD()
    for sx in (-260.0, 110.0):
        for sy in (-230.0, 230.0):
            posts.box(sx - 7.0, sx + 7.0, sy - 7.0, sy + 7.0, 0.0, 330.0, 0.8)
    roof = MD().box(-310.0, 160.0, -270.0, 270.0, 330.0, 342.0, 2.0)
    valance = MD()
    valance.box(152.0, 160.0, -270.0, 270.0, 300.0, 330.0, 0.6)
    valance.box(-310.0, -302.0, -270.0, 270.0, 300.0, 330.0, 0.6)
    valance.box(-310.0, 160.0, -270.0, -262.0, 300.0, 330.0, 0.6)
    valance.box(-310.0, 160.0, 262.0, 270.0, 300.0, 330.0, 0.6)
    cap = MD().box(-100.0, -40.0, -30.0, 30.0, 342.0, 356.0, 1.0)
    cords = MD()
    lanterns = MD()
    for i, (lxv, lyv) in enumerate(((-160.0, -120.0), (-160.0, 120.0), (20.0, 0.0))):
        cords.cyl(lxv, lyv, 300.0, 331.0, 1.0, 6, top=False)
        lanterns.lathe(lxv, lyv, [(276.0, 5.0), (280.0, 12.0), (292.0, 13.0), (300.0, 4.0)], 12, top=False)
    sign = MD().box(-284.0, -276.0, -160.0, 160.0, 342.0, 420.0, 1.0)
    menu = MD().box(128.0, 136.0, -200.0, -80.0, 120.0, 220.0, 0.8)
    for my in (-190.0, -90.0):
        menu.box(128.0, 136.0, my - 4.0, my + 4.0, 0.0, 120.0, 0.3)
    return [("body", body, "render"), ("flutes", flutes, "dark_metal"), ("top", top, "stone_white"),
            ("led", led, "warm_glow"), ("rail", rail, "steel"), ("stool_metal", stool_metal, "steel"),
            ("stool_seat", stool_seat, "cushion"), ("back", back, "render"), ("shelves", shelves, "dark_metal"),
            ("strips", strips, "warm_glow"), ("bottles_a", bottles_a, "glass_teal"),
            ("bottles_b", bottles_b, "flower_gold"), ("posts", posts, "dark_metal"), ("roof", roof, "awning_cream"),
            ("valance", valance, "awning_cream"), ("cap", cap, "dark_metal"), ("cords", cords, "wire"),
            ("lanterns", lanterns, "warm_glow"), ("sign", sign, "dark_metal"), ("menu", menu, "black")]


@prop("tower")
def _p_tower():
    """A lifeguard tower: four slanted braced legs, a floor, a cabin with a warm interior behind
    front glass, a mullioned front, a balcony rail, an overhanging roof and a ladder."""
    legs = MD()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            legs.bar((sx * 160.0, sy * 160.0, 0.0), (sx * 108.0, sy * 108.0, 330.0), 13.0)
    braces = MD()
    for sy in (-1.0, 1.0):
        braces.bar((-145.0, sy * 145.0, 70.0), (120.0, sy * 120.0, 230.0), 6.0)
        braces.bar((145.0, sy * 145.0, 70.0), (-120.0, sy * 120.0, 230.0), 6.0)
    braces.bar((-140.0, -140.0, 150.0), (-140.0, 140.0, 150.0), 6.0)
    braces.bar((130.0, -130.0, 150.0), (130.0, 130.0, 150.0), 6.0)
    floor = MD().box(-175.0, 175.0, -175.0, 175.0, 330.0, 348.0, 2.0)
    walls = MD()
    walls.box(-170.0, -140.0, -170.0, 170.0, 348.0, 600.0, 1.0)
    walls.box(-140.0, 150.0, -170.0, -140.0, 348.0, 600.0, 1.0)
    walls.box(-140.0, 150.0, 140.0, 170.0, 348.0, 600.0, 1.0)
    walls.box(-140.0, 160.0, -170.0, 170.0, 580.0, 600.0, 1.0)
    walls.box(-140.0, 160.0, -170.0, 170.0, 348.0, 380.0, 1.0)
    inner = MD().box(-120.0, 130.0, -130.0, 130.0, 380.0, 560.0, 2.0)
    glass = MD()
    for sy0, sy1 in ((-150.0, -50.0), (-50.0, 50.0), (50.0, 150.0)):
        glass.box(158.0, 161.0, sy0 + 2.0, sy1 - 2.0, 381.0, 579.0, 0.2)
    mullions = MD()
    for sy in (-50.0, 50.0):
        mullions.box(161.0, 167.0, sy - 3.0, sy + 3.0, 380.0, 580.0, 0.4)
    sign = MD().box(161.0, 167.0, -150.0, 150.0, 368.0, 432.0, 0.6)
    rail = MD()
    for sy in (-160.0, 160.0):
        rail.box(188.0, 194.0, sy - 4.0, sy + 4.0, 346.0, 438.0, 0.4)
    rail.box(188.0, 194.0, -160.0, 160.0, 430.0, 438.0, 0.4)
    rail.box(170.0, 198.0, -160.0, 160.0, 338.0, 346.0, 0.5)
    roof = MD().box(-210.0, 210.0, -210.0, 210.0, 600.0, 622.0, 2.0)
    roof.box(-150.0, 150.0, -150.0, 150.0, 622.0, 632.0, 1.0)
    ladder = MD()
    for sy in (-40.0, 40.0):
        ladder.box(-178.0, -172.0, sy - 3.0, sy + 3.0, 0.0, 344.0, 0.4)
    for k in range(7):
        ladder.box(-178.0, -172.0, -44.0, 44.0, 30.0 + 45.0 * k, 36.0 + 45.0 * k, 0.5)
    return [("legs", legs, "stone_white"), ("braces", braces, "stone_white"), ("floor", floor, "dark_metal"),
            ("walls", walls, "render"), ("inner", inner, "warm_glass"), ("glass", glass, "glass"),
            ("mullions", mullions, "dark_metal"), ("sign", sign, "dark_metal"), ("rail", rail, "dark_metal"),
            ("roof", roof, "render"), ("ladder", ladder, "steel")]


@prop("bistro")
def _p_bistro():
    """A round cafe table with two chairs facing it."""
    table_top = MD().lathe(0.0, 0.0, [(72.0, 38.0), (76.0, 38.0), (77.0, 34.0)], 24, top=True, bottom=True)
    table_stem = MD().cyl(0.0, 0.0, 3.0, 72.0, 3.0, 12, top=False)
    table_base = MD().lathe(0.0, 0.0, [(0.0, 24.0), (3.0, 24.0), (4.0, 20.0)], 20, top=True)
    chair = MD()
    for dx in (-1.0, 1.0):
        cf = MD()
        cf.box(-21.0, 21.0, -21.0, 21.0, 44.0, 48.0, 2.0)
        cf.box(-25.0, -21.0, -20.0, 20.0, 48.0, 88.0, 1.0)
        for sx in (-18.0, 18.0):
            for sy in (-18.0, 18.0):
                cf.box(sx - 2.0, sx + 2.0, sy - 2.0, sy + 2.0, 0.0, 44.0, 0.4)
        chair.add(cf, (dx * 62.0, 0.0, 0.0), yaw=180.0 if dx > 0 else 0.0)
    return [("table_top", table_top, "stone_white"), ("table_stem", table_stem, "black"),
            ("table_base", table_base, "black"), ("chairs", chair, "dark_metal")]


@prop("lamp")
def _p_lamp():
    """A slim path light: a turned base plate, a tapered pole and a lantern head with a glowing
    lens and a cap."""
    base = MD().lathe(0.0, 0.0, [(0.0, 18.0), (9.0, 18.0), (11.0, 14.0), (13.0, 6.0)], 20, top=True)
    pole = MD().lathe(0.0, 0.0, [(13.0, 5.0), (200.0, 3.6), (377.0, 3.0)], 12, top=False)
    head = MD()
    head.box(-12.0, 12.0, -12.0, 12.0, 376.0, 380.0, 0.5)
    head.box(-12.0, 12.0, -12.0, 12.0, 412.0, 416.0, 0.5)
    for sx in (-11.0, 11.0):
        for sy in (-11.0, 11.0):
            head.box(sx - 1.5, sx + 1.5, sy - 1.5, sy + 1.5, 380.0, 412.0, 0.3)
    lens = MD().cyl(0.0, 0.0, 381.0, 411.0, 8.5, 12, top=False)
    cap = MD().lathe(0.0, 0.0, [(416.0, 15.0), (422.0, 10.0), (428.0, 3.0), (430.0, 0.0)], 10, top=False)
    return [("base", base, "dark_metal"), ("pole", pole, "dark_metal"), ("head", head, "steel"),
            ("lens", lens, "warm_glow"), ("cap", cap, "dark_metal")]


@prop("bollard")
def _p_bollard():
    """A black path bollard with a glowing head band and a cap."""
    body = MD().lathe(0.0, 0.0, [(0.0, 12.0), (3.0, 12.0), (5.0, 10.0), (58.0, 10.0), (62.0, 12.0),
                                (66.0, 12.0)], 20, top=True, bottom=True)
    band = MD().cyl(0.0, 0.0, 50.0, 58.0, 10.6, 20, top=False)
    cap = MD().lathe(0.0, 0.0, [(66.2, 10.0), (68.0, 7.0), (71.0, 0.0)], 12, top=False)
    return [("body", body, "black"), ("band", band, "warm_glow"), ("cap", cap, "black")]


@prop("torch")
def _p_torch():
    """A tiki torch: a weighted base, a pale shaft with steel bands, a cup, a flame and a glow."""
    base = MD().lathe(0.0, 0.0, [(0.0, 13.0), (4.0, 13.0), (6.0, 9.0)], 16, top=True)
    shaft = MD().cyl(0.0, 0.0, 6.0, 150.0, 2.6, 10, top=False)
    band = MD().cyl(0.0, 0.0, 150.0, 157.0, 3.3, 12, top=True)
    cup = MD().lathe(0.0, 0.0, [(157.0, 5.0), (161.0, 7.0), (165.0, 7.0), (168.0, 5.0)], 14, top=False)
    flame = MD().lathe(0.0, 0.0, [(168.0, 0.0), (174.0, 4.0), (180.0, 3.0), (188.0, 0.0)], 10, top=False)
    glow = MD().lathe(0.0, 0.0, [(176.0, 0.0), (179.0, 6.0), (182.0, 0.0)], 8, top=False)
    return [("base", base, "dark_metal"), ("shaft", shaft, "awning_cream"), ("band", band, "steel"),
            ("cup", cup, "steel"), ("flame", flame, "flame"), ("glow", glow, "warm_glow")]


# ------------------------------------------------------------------ ground, sites, plinths
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def half_extents(w, d, yaw):
    r = math.radians(yaw)
    return (abs(math.cos(r)) * w + abs(math.sin(r)) * d) / 2.0, (abs(math.sin(r)) * w + abs(math.cos(r)) * d) / 2.0


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=4):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no ground."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_site(clear, spots, w, d, h, what, slope, max_tries):
    """The first spot (cx, cy, yaw, block) where a w x d footprint (turned yaw) and its plinth
    rim stand on ground that varies by no more than slope and nothing is in the way up to h
    above the base. None (logged) if none of the first max_tries spots fits."""
    reasons = {}
    tries = 0
    for (cx, cy, yaw, block) in spots:
        if tries >= max_tries:
            break
        tries += 1
        gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
        if gs is None:
            why = "no ground"
        elif gs[1] - gs[0] > slope:
            why = f"ground varies more than {slope:.0f} cm"
        else:
            mn, mx = gs
            base = mx + Z_STEP
            x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
            why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + h)
            if why is None:
                return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": h,
                        "yaw": yaw, "block": block}
            why = f"blocked by {why}"
        reasons[why] = reasons.get(why, 0) + 1
    detail = "; ".join(f"{k} ({v} spots)" for k, v in sorted(reasons.items())) or "no spot"
    log(f"skip {what}: tried {tries} spots: {detail}")
    return None


def claim_site(clear, s, margin=0.0):
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * (RIM + margin), s["d"] + 2 * (RIM + margin), s["yaw"])
    clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


def site_frame(b, s):
    return Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])


def strip(f, label, mk, x0, x1, y0, y1, z0, z1):
    """One axis-aligned box in frame-local coords from (x0, y0) to (x1, y1), z0 to z1."""
    if x1 - x0 < 0.5 or y1 - y0 < 0.5 or z1 - z0 < 0.5:
        return
    f.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, z0, z1, x1 - x0, y1 - y0)


# ------------------------------------------------------------------ wave pool layout
# Local coords, deck top = frame oz (z 0). Pool inner faces: x0..x1 (west..east),
# y0 (south, wave house side)..y1 (north, beach side). The beach slopes from y1
# (in the water) up to beach_top (on the north deck).
def layout(w, d):
    pw = w * 0.52
    pd = d * 0.405
    x0 = -w / 2.0 + 300.0
    x1 = x0 + pw
    y0 = -d / 2.0 + 700.0
    y1 = y0 + pd
    beach_top = y1 + (d * 0.262)
    return {"x0": x0, "x1": x1, "y0": y0, "y1": y1, "beach_top": beach_top,
            "pcx": (x0 + x1) / 2.0, "pcy": (y0 + y1) / 2.0}


def zt(L, y):
    """Sand slope top line: -70 at the pool's north edge rising to +40 at beach_top."""
    t = (y - L["y1"]) / max(1.0, L["beach_top"] - L["y1"])
    return -70.0 + t * 110.0


def waterline_y(L):
    """y where the sand top meets the water surface (the sand is 1 cm into it)."""
    t = (WATER_TOP + 1.0 + 70.0) / 110.0
    return L["y1"] + t * (L["beach_top"] - L["y1"])


def platform(f, s, L):
    """The wave pool's podium: stone plinth strips and a paver deck built as four strips
    round the open basin shaft (hole = pool walls + beach), so the basin, sand slope and
    water are never sealed under a solid slab. The stone rim (RIM past the footprint)
    shows round the pavers. Deck top is the frame's z 0."""
    w, d = s["w"], s["d"]
    zb = s["mn"] - PLINTH_BELOW - s["base"]     # plinth bottom, local z (negative)
    hx0, hx1 = L["x0"] - WALL_T, L["x1"] + WALL_T
    hy0, hy1 = L["y0"] - WALL_T, L["beach_top"] + 40.0
    ow, od = w + 2 * RIM, d + 2 * RIM
    # stone plinth strips (to just under the pavers, top -12)
    strip(f, "plinth_s", "stone", -ow / 2.0, ow / 2.0, -od / 2.0, hy0, zb, -12.0)
    strip(f, "plinth_n", "stone", -ow / 2.0, ow / 2.0, hy1, od / 2.0, zb, -12.0)
    strip(f, "plinth_w", "stone", -ow / 2.0, hx0, hy0, hy1, zb, -12.0)
    strip(f, "plinth_e", "stone", hx1, ow / 2.0, hy0, hy1, zb, -12.0)
    # paver deck slabs (top at deck level 0), inside the footprint only
    strip(f, "deck_s", "pavers", -w / 2.0, w / 2.0, -d / 2.0, hy0, -12.0, 0.0)
    strip(f, "deck_n", "pavers", -w / 2.0, w / 2.0, hy1, d / 2.0, -12.0, 0.0)
    strip(f, "deck_w", "pavers", -w / 2.0, hx0, hy0, hy1, -12.0, 0.0)
    strip(f, "deck_e", "pavers", hx1, w / 2.0, hy0, hy1, -12.0, 0.0)
    # a chamfered stone fascia under the pavers all round the deck (its top 12 cm under
    # the walking surface: no lip to trip on, and no coplanar top to flicker)
    ex, ey = w / 2.0, d / 2.0
    for (x0, x1, y0, y1) in ((-ex, ex, -ey, -ey + 26.0), (-ex, ex, ey - 26.0, ey),
                            (-ex, -ex + 26.0, -ey + 26.0, ey - 26.0), (ex - 26.0, ex, -ey + 26.0, ey - 26.0)):
        strip(f, "deck_fascia", "stone_white", x0, x1, y0, y1, -24.0, -11.0)
    bump("podium decks")


def wave_pool(f, L, rng):
    """Basin floor, walls, open water, coping, underwater ledges and the east entry steps,
    plus the beach curbs and back curb. The north side stays open: the sand slope runs
    down into the water there."""
    x0, x1, y0, y1 = L["x0"], L["x1"], L["y0"], L["y1"]
    cx = (x0 + x1) / 2.0
    # basin floor under the pool and the foot of the beach slope
    strip(f, "pool_floor", "pool_tile", x0 - WALL_T - 20.0, x1 + WALL_T + 20.0,
          y0 - WALL_T - 20.0, y1 + 220.0, POOL_FLOOR - 20.0, POOL_FLOOR)
    # south wall (wave house side) and west wall, full height from under the floor
    f.box("pool_wall_s", "pool_tile", cx, y0 - WALL_T / 2.0, POOL_FLOOR, WALL_TOP,
          (x1 - x0) + 2 * WALL_T, WALL_T)
    f.box("pool_wall_w", "pool_tile", x0 - WALL_T / 2.0, (y0 + y1) / 2.0, POOL_FLOOR, WALL_TOP,
          WALL_T, y1 - y0)
    # east wall in two runs round the entry-steps gap
    g0, g1 = L["pcy"] - 170.0, L["pcy"] + 170.0
    f.box("pool_wall_e0", "pool_tile", x1 + WALL_T / 2.0, (y0 + g0) / 2.0, POOL_FLOOR, WALL_TOP,
          WALL_T, g0 - y0)
    f.box("pool_wall_e1", "pool_tile", x1 + WALL_T / 2.0, (g1 + y1) / 2.0, POOL_FLOOR, WALL_TOP,
          WALL_T, y1 - g1)
    # coping sunk 2 into the wall tops (top +8, above the deck, butting edge to edge)
    f.box("pool_coping_s", "stone_white", cx, y0 - WALL_T / 2.0, WALL_TOP - 2.0, WALL_TOP + 8.0,
          (x1 - x0) + 2 * WALL_T, WALL_T + 16.0)
    f.box("pool_coping_w", "stone_white", x0 - WALL_T / 2.0, ((y0 + 8.0) + y1) / 2.0, WALL_TOP - 2.0, WALL_TOP + 8.0,
          WALL_T + 16.0, y1 - (y0 + 8.0))
    # the east runs stop at the entry gap (the steps come up through it)
    f.box("pool_coping_e0", "stone_white", x1 + WALL_T / 2.0, ((y0 + 8.0) + g0) / 2.0, WALL_TOP - 2.0,
          WALL_TOP + 8.0, WALL_T + 16.0, g0 - (y0 + 8.0))
    f.box("pool_coping_e1", "stone_white", x1 + WALL_T / 2.0, (g1 + y1) / 2.0, WALL_TOP - 2.0, WALL_TOP + 8.0,
          WALL_T + 16.0, y1 - g1)
    # open water: a volume sitting on the basin floor, surface below deck level, running
    # under the sand slope to just past the waterline so no gap shows at the sand edge
    wly = waterline_y(L)
    # inset 2 cm from the walls: a water face never sits in the wall's own plane
    f.box("pool_water", "water", cx, (y0 + 2.0 + wly + 40.0) / 2.0, POOL_FLOOR + 2.0, WATER_TOP,
          (x1 - x0) - 4.0, (wly + 40.0) - (y0 + 2.0))
    # underwater ledges along the south, west and east walls (visible under the surface)
    f.box("pool_ledge_s", "pool_tile", cx, y0 + 40.0, -84.0, -60.0, (x1 - x0) - 60.0, 80.0)
    f.box("pool_ledge_w", "pool_tile", x0 + 40.0, L["pcy"], -84.0, -60.0, 80.0, (y1 - y0) - 140.0)
    f.box("pool_ledge_e0", "pool_tile", x1 - 40.0, (y0 + g0) / 2.0, -84.0, -60.0, 80.0, (g0 - y0) - 140.0)
    f.box("pool_ledge_e1", "pool_tile", x1 - 40.0, (g1 + y1) / 2.0, -84.0, -60.0, 80.0, (y1 - g1) - 140.0)
    # solid entry steps through the east gap: treads from the basin floor up past the waterline
    # (the top one butts the coping's underside, never shares its plane)
    for k, top in enumerate((-8.0, -38.0, -68.0, -98.0, -128.0)):
        f.box("pool_step", "stone_white", x1 + 20.0 - 40.0 * k, L["pcy"], POOL_FLOOR, top, 40.0, 320.0)
    # beach side curbs on top of the shaft walls, and the back curb retaining the sand top
    f.box("beach_curb_w", "stone_white", x0 - 8.0, (y1 + L["beach_top"]) / 2.0, WALL_TOP - 2.0, 14.0,
          32.0, L["beach_top"] - y1)
    f.box("beach_curb_e", "stone_white", x1 + 8.0, (y1 + L["beach_top"]) / 2.0, WALL_TOP - 2.0, 14.0,
          32.0, L["beach_top"] - y1)
    f.box("beach_curb_back", "stone_white", cx, L["beach_top"] + 17.5, -10.0, 42.0,
          (x1 - x0) + 16.0, 45.0)
    bump("wave pool basins")


def sand_beach(f, L, rng):
    """The walkable sand slope: one continuous wedge from the north deck down under the
    water (a smooth slope line, no coplanar slab joints), a darker wet band lying on the
    slope at the waterline, and foam strips floating at the surface."""
    x0, x1, y1 = L["x0"], L["x1"], L["y1"]
    cx, wdt = (x0 + x1) / 2.0, (x1 - x0)
    bot = POOL_FLOOR - 10.0
    run = L["beach_top"] - y1
    # the wedge in its own local frame: x across the beach (centred), y from the pool edge
    # (0) to the back of the beach (run), z the basin height below the deck top (0)
    prof = [(0.0, bot), (0.0, zt(L, y1))]
    n = 6
    for k in range(1, n + 1):
        yy = run * k / n
        prof.append((yy, zt(L, y1 + yy)))
    prof += [(run, bot)]
    key = ("beach", _dim(wdt), _dim(run), _dim(bot), _dim(zt(L, y1)), _dim(zt(L, L["beach_top"])))
    sm = MCACHE.get(key)
    if sm is None:
        sm = mesh_asset("SM_Pwvx_Beach_" + "_".join(str(k) for k in key[1:]),
                        md_loft_x(prof, -wdt / 2.0 + 2.0, wdt / 2.0 - 2.0))
        MCACHE[key] = sm
    bx, by = f.at(cx, y1)
    f.b.mesh_at("beach_sand", sm, "sand", bx, by, f.oz, f.yaw)
    bump("beach wedges")
    # wet band hugging the slope just above the waterline (a thin pitched plate, 1 cm proud)
    wy0, wy1 = waterline_y(L) + 80.0, waterline_y(L) + 460.0
    if wy1 > L["beach_top"] - 80.0:
        wy1 = L["beach_top"] - 80.0
    if wy1 - wy0 > 60.0:
        z_hi, z_lo = zt(L, wy1), zt(L, wy0)
        wx, wy = f.at(cx, (wy0 + wy1) / 2.0)
        f.b.box("beach_wet", "sand_wet", wx, wy, f.oz + (z_hi + z_lo) / 2.0 + 0.5,
                math.hypot(wy1 - wy0, z_hi - z_lo) + 8.0, wdt - 70.0, 2.0,
                yaw=f.yaw + 90.0, pitch=math.degrees(math.atan2(z_hi - z_lo, wy1 - wy0)))
        bump("wet bands")
    # foam strips floating at the waterline
    for i in range(5):
        fx = x0 + 260.0 + (wdt - 520.0) * i / 4.0 + rng.uniform(-30.0, 30.0)
        fy = waterline_y(L) + 30.0 + rng.uniform(-20.0, 20.0)
        f.box("beach_foam", "foam", fx, fy, WATER_TOP - 1.0, WATER_TOP + 2.0,
              200.0, 22.0, yaw=rng.uniform(-8.0, 8.0))
    bump("surf foam")


def wave_machine(f, L):
    """The wave generator on the deep (south) wall: housing behind the wall on the south
    deck, three louvred grille vents in its face over the water, jets into the pool, a cap,
    cooling fins, a lit service window and a name plate on the deck face."""
    x0, x1, y0 = L["x0"], L["x1"], L["y0"]
    cx = (x0 + x1) / 2.0
    hy1 = y0 - WALL_T                       # housing front face (butts the wall's back face)
    hy0 = hy1 - 260.0                       # housing back face
    f.box("wave_house", "render", cx, (hy0 + hy1) / 2.0, 0.0, 260.0, 1500.0, 260.0)
    f.box("wave_house_plinth", "stone", cx, (hy0 + hy1) / 2.0, -2.0, 12.0, 1560.0, 320.0)
    f.box("wave_cap", "dark_metal", cx, (hy0 + hy1) / 2.0, 260.0, 276.0, 1540.0, 300.0)
    f.box("wave_cap_fascia", "steel", cx, (hy0 + hy1) / 2.0, 268.0, 276.0, 1552.0, 312.0)
    for dx in (-420.0, 0.0, 420.0):
        f.box("wave_vent", "black", cx + dx, y0 + 2.0, -120.0, 0.0, 300.0, 12.0)
        for v in range(5):  # grille bars across each vent mouth, proud of the wall face
            f.box("wave_grille", "steel", cx + dx - 120.0 + 60.0 * v, y0 + 10.0, -120.0, 0.0, 10.0, 8.0)
        f.box("wave_jet", "jet", cx + dx, y0 + 60.0, WATER_TOP - 30.0, WATER_TOP - 8.0, 240.0, 60.0)
    for dx in (-600.0, -450.0, -300.0, 300.0, 450.0, 600.0):   # cooling fins on the deck face
        f.box("wave_fin", "dark_metal", cx + dx, hy0 - 4.0, 20.0, 250.0, 12.0, 8.0)
    f.box("wave_plate", "dark_metal", cx, hy0 - 4.0, 110.0, 190.0, 340.0, 8.0)
    f.text("wave_plate", "SWELL-9", cx, hy0 - 10.0, 150.0, 64.0, (190, 240, 255), yaw=-90.0)
    # lit service window on the house's south face, and a door with a step on the west
    f.box("wave_window", "warm_glass", cx + 300.0, hy0 - 5.0, 120.0, 220.0, 300.0, 6.0)
    f.box("wave_window_trim", "steel", cx + 300.0, hy0 - 7.0, 112.0, 120.0, 316.0, 10.0)
    f.box("wave_window_trim", "steel", cx + 300.0, hy0 - 7.0, 220.0, 228.0, 316.0, 10.0)
    f.box("wave_door", "dark_metal", cx - 750.0 - 6.0, (hy0 + hy1) / 2.0, 12.0, 212.0, 12.0, 96.0)
    f.box("wave_door_step", "stone", cx - 750.0 - 40.0, (hy0 + hy1) / 2.0, -2.0, 10.0, 80.0, 140.0)
    bump("wave machine houses")


def cabana(f, lx, ly, dyaw, canopy_mk, curtain_mk):
    """A curtained cabana facing +lx of its frame (see _p_cabana)."""
    f.prop("cabana", lx, ly, 0.0, dyaw, mats={"roof": canopy_mk, "valance": canopy_mk, "curtain": curtain_mk})
    f.light("cabana_light", lx, ly, 220.0, 180.0, 700.0)
    bump("cabanas")


def lifeguard_tower(f, lx, ly, off):
    """A lifeguard tower (see _p_tower), its cabin front facing off."""
    f.prop("tower", lx, ly, 0.0, off)
    t = f.sub(lx, ly, off)
    t.text("tower_sign", "LIFEGUARD", 169.0, 0.0, 400.0, 52.0, (255, 90, 80), yaw=0.0)
    t.light("tower_light", 0.0, 0.0, 560.0, 320.0, 900.0)
    bump("lifeguard towers")


def beach_bar(f, rng, lx, ly, name, off):
    """The beach bar (see _p_bar), its counter front facing off (toward the pool)."""
    f.prop("bar", lx, ly, 0.0, off)
    s = f.sub(lx, ly, off)
    s.text("bar_sign", name, -273.0, 0.0, 381.0, 40.0, (255, 200, 140), yaw=0.0)
    s.text("menu_text", "SWELL MENU", 137.5, -140.0, 200.0, 18.0, (255, 226, 170), yaw=0.0)
    s.light("bar_light", -160.0, -120.0, 282.0, 420.0, 1100.0)
    bump("beach bars")


def daybed(f, lx, ly, yaw, canopy_mk):
    """A canopy daybed (see _p_daybed) facing yaw."""
    f.prop("daybed", lx, ly, 0.0, yaw, mats={"canopy": canopy_mk, "valance": canopy_mk})
    bump("daybeds")


def lounger(f, lx, ly, yaw):
    """A poolside chaise (see _p_lounger); the sitter's feet point along +lx."""
    f.prop("lounger", lx, ly, 0.0, yaw)
    bump("loungers")


def umbrella(f, lx, ly, mk):
    """A parasol (see _p_umbrella) with the given canopy material."""
    f.prop("umbrella", lx, ly, 0.0, 0.0, mats={"canopy": mk})
    bump("umbrellas")


def palm(f, rng, lx, ly, z0, h, uplight=True, light=False):
    """A palm with an uplight: the real SM_ext_palm mesh scaled to h above the soil when
    it loads, else a slim ringed trunk with a slight lean and a leaf-card crown. The rng
    draws are the same either way, so every later jittered piece lands where it landed."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    fronds = [(k * 360.0 / 9.0 + rng.uniform(-8.0, 8.0), rng.uniform(-30.0, 30.0)) for k in range(9)]
    if "palm" in REAL:               # pivot at the base; bounds height set the scale at load
        s = h / PALM_H[0]
        f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, z0, yaw=la, sx=s)
        bump("palms real")
        if uplight:
            f.cyl("palm_uplight", "bulb_warm", lx, ly, z0, z0 + 5.0, 18.0)
            f.ell("palm_uplight_glow", "warm_glow", lx, ly, z0 + 14.0, 24.0, 24.0, 10.0)
        if light:
            f.light("palm_light", lx, ly, z0 + 120.0, 200.0, 700.0)
        bump("palms")
        return
    segs, sh = 7, (h - 60.0) / 7.0
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "palm_bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    for a, tilt in fronds:  # leaf-card crown, no smooth blobs
        if "leaf" in REAL:
            f.mesh("palm_leaf", MESH_PATHS["leaf"], None, x, y, top + 30.0, yaw=a, pitch=tilt, sx=2.6)
        else:
            f.ell("palm_leaf", "leaf", x, y, top + 30.0, 120.0, 26.0, 8.0, yaw=a, pitch=tilt)
    f.ell("palm_nuts", "flower_gold", x, y, top, 22.0, 22.0, 22.0)
    if uplight:
        f.cyl("palm_uplight", "bulb_warm", lx, ly, z0, z0 + 5.0, 18.0)
        f.ell("palm_uplight_glow", "warm_glow", lx, ly, z0 + 14.0, 24.0, 24.0, 10.0)
    if light:
        f.light("palm_light", lx, ly, z0 + 120.0, 200.0, 700.0)
    bump("palms")


def planter_bed(f, rng, lx, ly, length, width):
    """A long low stone planter with clipped shrubs and a flower edge (length along lx)."""
    h, t = 40.0, 16.0
    x0, x1, y0, y1 = lx - length / 2.0, lx + length / 2.0, ly - width / 2.0, ly + width / 2.0
    for i, (a0, a1, b0, b1) in enumerate(((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1),
                                         (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t))):
        f.box("bed_wall", "stone", (a0 + a1) / 2.0, (b0 + b1) / 2.0, -2.0, h, a1 - a0, b1 - b0)
        if i < 2:
            f.box("bed_cap", "stone_white", (a0 + a1) / 2.0, (b0 + b1) / 2.0, h, h + 4.0,
                  a1 - a0 + 4.0, b1 - b0)
        else:
            f.box("bed_cap", "stone_white", (a0 + a1) / 2.0, (b0 + b1) / 2.0, h, h + 4.0,
                  a1 - a0, b1 - b0 - 4.0)
    f.box("bed_soil", "soil", lx, ly, h - 6.0, h, length - 2 * t, width - 2 * t)
    n = max(2, int(length / 90.0))
    for i in range(n):
        x = lx - length / 2.0 + 60.0 + (length - 120.0) * i / max(1, n - 1)
        if "shrub" in REAL:
            f.mesh("bed_shrub", MESH_PATHS["shrub"], None, x, ly, h,
                   yaw=float((int(x * 3) + int(ly * 7)) % 360), sx=0.55)
        else:
            f.ell("bed_shrub", "box_leaf", x, ly, h + 28.0, 28.0, width * 0.22, 28.0)
        if i % 2 == 0:
            f.ell("bed_flower", "flower_red", x + 16.0, ly - width * 0.18, h + 22.0, 11.0, 10.0, 8.0)
    bump("planter beds")


def lamp_post(f, lx, ly, h=420.0, light=False):
    """A slim path light (see _p_lamp), its head at h."""
    s = h / 420.0
    f.prop("lamp", lx, ly, 0.0, 0.0)
    if abs(s - 1.0) > 0.02:
        log(f"  note: lamp height {h:.0f} cm is the 420 cm prop's; the head sits at 420")
    if light:
        f.light("path_light", lx, ly, 360.0, 260.0, 650.0, (255, 210, 160))
    bump("path lamps")


def bollard(f, lx, ly):
    """A black path bollard with a glowing head band (see _p_bollard)."""
    f.prop("bollard", lx, ly, 0.0, 0.0)
    bump("bollards")


def tiki_torch(f, lx, ly, light=False):
    """A tiki torch (see _p_torch)."""
    f.prop("torch", lx, ly, 0.0, 0.0)
    if light:
        f.light("torch_light", lx, ly, 190.0, 170.0, 520.0, (255, 172, 96))
    bump("tiki torches")


def festoon(f, p0, p1, sag=55.0):
    """One sagging festoon wire between two frame points (lx, ly, z): wire segments and bulbs."""
    w0 = f.world(p0[0], p0[1])
    w1 = f.world(p1[0], p1[1])
    z0, z1 = f.oz + p0[2], f.oz + p1[2]
    span = math.hypot(w1[0] - w0[0], w1[1] - w0[1])
    sag = min(sag, span * 0.08)
    n = max(4, int(math.ceil(span / 260.0)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((w0[0] + (w1[0] - w0[0]) * t, w0[1] + (w1[1] - w0[1]) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        # positive pitch raises local +x (the wire's own direction)
        f.b.box("festoon_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
                math.degrees(math.atan2(dz, hl)))
        bump("festoon spans")
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("festoon_holder", "black", p[0], p[1], p[2] - 4.5, 4.0, 1.5)
        f.b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.5,
                4.0, 4.0, 5.0)
        bump("festoon bulbs")


def bistro_set(f, rng, lx, ly):
    """A round cafe table with two chairs facing it (see _p_bistro)."""
    f.prop("bistro", lx, ly, 0.0, 0.0)
    bump("bistro sets")


def entry_sign(f, name, ex, ey):
    """The wave pool's entrance sign on the north deck: two stone pillars, a panel and a lit
    invented name readable from both the entry walk (north) and the deck (south)."""
    for sx in (ex - 330.0, ex + 330.0):
        f.box("sign_pillar", "stone", sx, ey, -2.0, 300.0, 60.0, 60.0)
        f.box("sign_pillar_cap", "stone_white", sx, ey, 300.0, 312.0, 72.0, 72.0)
    f.box("sign_panel", "dark_metal", ex, ey, 210.0, 290.0, 600.0, 30.0)
    f.box("sign_cap", "stone_white", ex, ey, 290.0, 300.0, 740.0, 44.0)
    f.text("park_sign", name, ex, ey + 20.0, 250.0, 54.0, (255, 236, 200), yaw=90.0)
    f.text("park_sign_b", name, ex, ey - 20.0, 250.0, 54.0, (255, 236, 200), yaw=-90.0)
    f.light("sign_light", ex, ey, 250.0, 300.0, 800.0)
    bump("entry signs")


def steps_down(f, clear, s, what):
    """Stone steps from the deck's north edge (at the entry walk) down to the traced ground
    when the deck stands more than 25 cm proud there."""
    entry_x = s["entry_x"]
    edge = s["d"] / 2.0 + RIM
    gz = None
    n = run = 0
    foot = edge + 120.0
    for _ in range(6):                        # foot of the flight <-> its length, until they agree
        x, y = f.world(entry_x, foot)
        g = clear.ground(x, y)
        if g is None:
            log(f"  steps at {what}: no ground outside the deck, none built")
            return 0
        if gz is not None and abs(g - gz) < 2.0:
            gz = min(g, gz)
            break
        gz = g if gz is None else min(g, gz)
        drop = s["base"] - gz
        if drop < 25.0:
            return 0
        n = int(math.ceil(drop / 17.0))
        run = 34.0 * (n - 1)
        foot = edge + run + 17.0
    drop = s["base"] - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n > 24:
        log(f"  steps at {what}: ground falls {drop:.0f} cm in front, more than 24 risers; not joined, skipped")
        SKIPPED.append(what)
        return 0
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    zlo = gz
    for k in range(5):
        x, y = f.world(entry_x, edge + run * k / 4.0)
        g = clear.ground(x, y)
        if g is not None:
            zlo = min(zlo, g)
    x0, x1, y0, y1 = rect_bounds(*f.world(entry_x, edge + run / 2.0 + 2.0), 940.0, run + 76.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, zlo - 30.0, s["base"], margin=0.0, what=what):
        return 0
    for k in range(n - 1):
        cly = edge + 17.0 + 34.0 * k
        top = -rise * (k + 1)
        f.box("step_tread", "stone_light", entry_x, cly, zlo - s["base"] - 30.0, top, 900.0, 34.0)
    for sgn in (-1.0, 1.0):
        f.box("step_cheek", "stone", entry_x + sgn * 470.0, edge + run / 2.0,
              zlo - s["base"] - 30.0, 8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, zlo - 30.0, s["base"])
    bump("step flights down from podium")
    return n


# ------------------------------------------------------------------ the wave pool
def build_pool(b, clear, s, rng, name, bar_name):
    """Everything in one wave-pool podium (local coords, deck top = frame oz). Fronts face
    the pool centre, so every seat looks at the water whatever yaw the podium was built at.
    East-deck zoning (south to north): a daybed, the beach bar with its festoon court, two
    bistro sets flanking it, then the cabana row; the north-east daybed sits clear of the
    beach lifeguard tower."""
    f = site_frame(b, s)
    L = layout(s["w"], s["d"])
    s["entry_x"] = L["pcx"]
    pcx, pcy = L["pcx"], L["pcy"]

    def face(px, py):
        return math.degrees(math.atan2(pcy - py, pcx - px)) - f.yaw

    build = Batch()
    bf = Frame(build, f.ox, f.oy, f.oz, f.yaw)
    platform(bf, s, L)
    wave_pool(bf, L, rng)
    sand_beach(bf, L, rng)
    wave_machine(bf, L)
    # lifeguard towers: beach north-east corner, and the south-west deck corner
    lifeguard_tower(bf, L["x1"] + 330.0, L["beach_top"] - 80.0,
                    face(L["x1"] + 330.0, L["beach_top"] - 80.0))
    lifeguard_tower(bf, -s["w"] / 2.0 + 380.0, -s["d"] / 2.0 + 380.0,
                    face(-s["w"] / 2.0 + 380.0, -s["d"] / 2.0 + 380.0))
    # beach bar on the south-east deck, front facing the pool
    bar_x, bar_y = L["x1"] + 1200.0, L["y0"] + 380.0
    beach_bar(bf, rng, bar_x, bar_y, bar_name, face(bar_x, bar_y))
    # cabana row along the north-east deck edge, fronts facing the pool
    cab_x = s["w"] / 2.0 - 380.0
    cab_hi, cab_lo = L["beach_top"] - 150.0, L["y0"] + 1050.0
    n_cab = 4 if s["d"] >= 3900.0 else 3   # at the smallest size four roofs would touch
    for i in range(n_cab):
        cyv = cab_hi - i * (cab_hi - cab_lo) / max(1, n_cab - 1)
        cabana(bf, cab_x, cyv, face(cab_x, cyv),
               "awning_cream" if i % 2 == 0 else "awning_teal",
               "awning_cream" if i % 2 else "awning_teal")
    # daybeds: north-east deck (clear of the lifeguard tower) and south-east deck
    daybed(bf, L["x1"] + 850.0, L["beach_top"] + 180.0, face(L["x1"] + 850.0, L["beach_top"] + 180.0), "awning_cream")
    daybed(bf, L["x1"] + 650.0, L["y0"] - 280.0, face(L["x1"] + 650.0, L["y0"] - 280.0), "awning_teal")
    # bistro sets flanking the bar court, clear of the daybeds and cabanas
    bistro_set(bf, rng, L["x1"] + 620.0, L["y0"] + 1450.0)
    bistro_set(bf, rng, L["x1"] + 350.0, L["y0"] + 150.0)
    # loungers along the north deck facing the water, umbrellas behind every other one
    for i, lx in enumerate((L["x0"] + 450.0, L["x0"] + 1250.0, L["x0"] + 2050.0, L["x1"] - 700.0)):
        ly = L["beach_top"] + 330.0
        lounger(bf, lx, ly, face(lx, ly))
        if i % 2 == 0:
            umbrella(bf, lx + 190.0, min(ly + 240.0, s["d"] / 2.0 - 200.0),
                     "awning_red" if i % 4 == 0 else "umbrella")
    # palms: deck corners with uplights (the south-west one clear of its lifeguard tower),
    # and two in the sand flanking the slope
    palm(bf, rng, -s["w"] / 2.0 + 170.0, L["pcy"] + 900.0, 0.0, rng.uniform(650.0, 850.0), light=True)
    palm(bf, rng, s["w"] / 2.0 - 250.0, -s["d"] / 2.0 + 250.0, 0.0, rng.uniform(650.0, 850.0))
    palm(bf, rng, -s["w"] / 2.0 + 250.0, s["d"] / 2.0 - 250.0, 0.0, rng.uniform(650.0, 850.0))
    palm(bf, rng, s["w"] / 2.0 - 250.0, s["d"] / 2.0 - 250.0, 0.0, rng.uniform(650.0, 850.0))
    by = L["beach_top"] - 260.0
    bz = zt(L, by)
    palm(bf, rng, L["x0"] + 280.0, by, bz - 3.0, rng.uniform(600.0, 800.0))
    palm(bf, rng, L["x1"] - 280.0, by, bz - 3.0, rng.uniform(600.0, 800.0))
    # planter beds: north deck east end, and the west deck strip (turned along y)
    planter_bed(bf, rng, L["x1"] - 100.0, s["d"] / 2.0 - 300.0, 520.0, 130.0)
    pb2 = bf.sub(-s["w"] / 2.0 + 160.0, L["pcy"], 90.0)
    planter_bed(pb2, rng, 0.0, 0.0, 520.0, 130.0)
    # tiki torches along the beach top, path lamps and entry bollards on the north deck
    for i, tx in enumerate((L["x0"] + 300.0, L["pcx"] - 600.0, L["pcx"] + 600.0, L["x1"] - 300.0)):
        tiki_torch(bf, tx, L["beach_top"] + 120.0, light=(i == 1))
    lamp_post(bf, L["x0"] + 200.0, s["d"] / 2.0 - 220.0, light=True)
    lamp_post(bf, L["x1"] - 200.0, s["d"] / 2.0 - 220.0)
    for bx in (L["pcx"] - 420.0, L["pcx"], L["pcx"] + 420.0):
        bollard(bf, bx, s["d"] / 2.0 - 160.0)
    # festoon wires over the bar court: four poles, wires round all sides
    pole_tops = []
    fcx, fcy = min(bar_x + 150.0, s["w"] / 2.0 - 560.0), bar_y
    for px, py in ((fcx - 520.0, fcy - 480.0), (fcx - 520.0, fcy + 480.0),
                   (fcx + 520.0, fcy - 480.0), (fcx + 520.0, fcy + 480.0)):
        bf.cyl("festoon_pole", "dark_metal", px, py, 0.0, 5.0, 12.0)
        bf.cyl("festoon_pole", "dark_metal", px, py, 5.0, 320.0, 4.0)
        pole_tops.append((px, py, 314.0))
        bump("festoon poles")
    for p0, p1 in ((pole_tops[0], pole_tops[1]), (pole_tops[2], pole_tops[3]),
                   (pole_tops[0], pole_tops[2]), (pole_tops[1], pole_tops[3])):
        festoon(bf, p0, p1)
    entry_sign(bf, name, L["pcx"], s["d"] / 2.0 - 180.0)
    bf.light("deck_wash", pcx, pcy, 320.0, 380.0, 1300.0, (190, 225, 255))
    bf.light("beach_wash", pcx, L["beach_top"] - 200.0, 300.0, 300.0, 1200.0)
    bump("wave pools built")
    # entry steps down from the north edge of the podium (checked and claimed inside)
    steps_down(bf, clear, s, f"wave pool '{name}' steps")
    b.merge(build)


# ------------------------------------------------------------------ spot search
def gen_spots(blocks, w, d, kind):
    """Candidate centres (cx, cy, yaw, block) inside each block for a w x d footprint, on a
    6 m lattice, keeping the footprint and its plinth rim at least INSET inside the block
    line. The front (+x local, the beach/bar side) faces the nearest block edge. Sorted
    nearest an existing amenity pool deck first (buckets of 30 m), then most interior, with
    a seeded shuffle breaking ties, so a re-run picks the same spots."""
    rng = random.Random(OP.seed("par_wave_pools-" + kind))
    spots = []
    step = 600.0
    for block in blocks:
        x0, x1, y0, y1 = OP.block(block)
        reach = max(w, d) / 2.0 + RIM + INSET
        cx = x0 + reach
        while cx <= x1 - reach:
            cy = y0 + reach
            while cy <= y1 - reach:
                edges = ((x1 - cx, 0.0), (y1 - cy, 90.0), (cx - x0, 180.0), (cy - y0, 270.0))   # east, north, west, south
                edge_dist, yaw = min(edges)
                hx, hy = half_extents(w + 2 * RIM, d + 2 * RIM, yaw)
                if cx - hx >= x0 + INSET and cx + hx <= x1 - INSET and cy - hy >= y0 + INSET and cy + hy <= y1 - INSET:
                    if POOL_PTS:
                        near = min(math.hypot(cx - px, cy - py) for (px, py) in POOL_PTS)
                    else:
                        near = 0.0
                    spots.append((cx, cy, yaw, block, edge_dist, rng.random(), near))
                cy += step
            cx += step
    spots.sort(key=lambda s: (int(s[6] // 3000.0), -int(s[4] // 1200.0), s[5]))
    return [(s[0], s[1], s[2], s[3]) for s in spots]


# ------------------------------------------------------------------ run
def build_place(batch, clear, blocks, names, kind, built_n):
    """Find and build one wave pool in this district into batch (its own Batch first, merged
    on success). Sizes fall back in steps; every failed search is logged by find_site."""
    sizes = [(5000.0, 4200.0), (4600.0, 3900.0), (4200.0, 3600.0)]
    for (w, d) in sizes:
        spots = gen_spots(blocks, w, d, kind)
        s = find_site(clear, spots, w, d, CHECK_H, f"wave pool {kind} {w / 100:.0f} x {d / 100:.0f} m", 300.0, 220)
        if s is None:
            continue
        local = Batch()
        rng = random.Random(OP.seed(f"par_wave_pools-{s['block']}-{s['cx']:.0f}-{s['cy']:.0f}"))
        nm = names.pop() if names else "THE WAVE POOL"
        bar_nm = BAR_NAMES[built_n % len(BAR_NAMES)]
        try:
            build_pool(local, clear, s, rng, nm, bar_nm)
            claim_site(clear, s)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED wave pool '{nm}' on {s['block']}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"wave pool {kind} '{nm}' (error)")
            clear.claim(*rect_bounds(s["cx"], s["cy"], s["w"] + 2 * RIM, s["d"] + 2 * RIM, s["yaw"]),
                        s["mn"] - PLINTH_BELOW, s["base"] + s["h"])
            return False
        batch.merge(local)
        log(f"  wave pool '{nm}' + '{bar_nm}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) "
            f"yaw {s['yaw']:.0f} ({w / 100:.0f} x {d / 100:.0f} m)")
        return True
    SKIPPED.append(f"wave pool {kind} (no clear spot)")
    return False


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    load_real_meshes()          # likewise: a missing kit mesh only loses its upgrade (built fallback), never the build
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    clear = CC.Clearance(own_prefix=P, log=log)
    discover_amen_pools()
    batch = Batch()
    built_n = 0
    for (kind, names) in DISTRICTS:
        blocks = DP.theme_blocks(kind)
        log(f"district {kind}: blocks {', '.join(blocks)}")
        pool_names = list(names)
        random.Random(OP.seed("par_wave_pools-names-" + kind)).shuffle(pool_names)
        try:
            ok = build_place(batch, clear, blocks, pool_names, kind, built_n)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED searching for a wave pool in {kind}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"wave pool {kind} (search error)")
            ok = False
        if not ok:
            log(f"no wave pool built in {kind} this round (see skip lines above)")
        else:
            built_n += 1
    batch.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
