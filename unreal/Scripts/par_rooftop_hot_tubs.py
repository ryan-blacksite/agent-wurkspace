"""par_rooftop_hot_tubs: hot tubs on the apartment roofs (job 644 of the office swarm).

Photoreal pass (pass_par_rooftop_hot_tubs, job 683, Qwen family — the author was Muse Ember; this script
edited in place, same prefix prhtx_, same folder). Nothing moved: every venue stays where the original
placed it, and every piece stays on its spot.
- Bugs: the lounger backrest was tilted the wrong way (raised at the foot end — the same bug
  pass_par_rooftop_cinemas fixed); the festoon wires were tied 6 cm below the pole tops (CHECK_H's comment
  says "deck + 324", the code said 318); the deck border course and the sub-slab filled the same space and
  shared a coplanar bottom face; the counter footrail floated 1 cm off its fins; the dressed-roof keep-out
  list was missing eleven newer paradise rooftop prefixes (hammock, karaoke, bbq, cinema-pool, tiki, wine,
  lounge-gardens-west, yoga, pool-club, tennis, greenhouse).
- RULES 5/7 (no coplanar contact faces): every base that stands on a surface now sinks 0.5 cm into it —
  furniture on the boards, rails on the border, the burner tray on the fire table, the counter top, stool
  seat and post, side-table top and stem, bench top, lounger deck, mattress, pillow, planter copings, gate
  caps, pole shafts, shrubs in the soil, the bottles on the counter — so nothing flickers at a contact.
- Photoreal: the deck boards' 3 cm gaps are now 1 cm (a tight high-end composite look); a warm LED strip
  hangs under the counter top's front overhang; a folded white towel on each lounger; a glass on each side
  table; the invisible kick-recess boxes buried inside the counter and fire-table bodies (dead geometry)
  are removed; the unused brass material entry is gone. No browns, no people, no moves.

SWARM.md job 644, word for word:
"Hot tubs on the apartment roofs: round sunken tubs, timber decks, glass balustrades, fire tables,
loungers, planters" | `prhtx_` | `City/Paradise/RooftopHotTubs`

Rules that govern it (SWARM.md, "Passes on 550-592 and paradise layer 3 (593-649, Dec 13)", plus the
hangout/amenity rules it inherits): additions only, your own prefix and folder, `city_clear.Clearance`
before every piece, stand on `clear.ground(x, y)` / the traced roof, skip and log where that finds
nothing usable, invented names, no people, no real brands, no browns on furniture, never Ryan's tower,
clear of every earlier job's pieces. Rooftop pools rule carried over: only flat free roofs at least
12 m x 12 m and at least 15 m up, found the way `city_rooftops.py` finds roofs, kept 4 m clear of
rooftop plant, cranes, helipads and hatches.

What it builds (prefix prhtx_, folder City/Paradise/RooftopHotTubs, meshes and three own materials in
/Game/City/Paradise/RooftopHotTubs, everything else existing materials):
- Up to eight hot-tub terraces, one per roof plane, at least 120 m apart centre to centre. Each venue
  (19x13 m down to 15x11 m, either orientation): a plank deck on a dark sub-slab with a stone border
  course (timber-pattern boards in pale grey composite: the no-browns rule wins over a brown timber
  finish), a glass balustrade round the edge with a gate gap in the west rail, two round sunken tubs
  (stone outer wall, tiled inner wall, wide stone rim, open water below the rim, tiled floor, an
  underwater bench ring, lit jet dots above the waterline and entry steps outside the rim), a stone
  fire table between the tubs, two loungers facing the view with a side table, a stone bench along
  the east rail, a drinks counter with stools along the south edge, long planters along the north
  rail and palm planter boxes at the east corners, festoon poles with sagging string-light wires and
  warm bulbs round the deck and over the tubs, a lit invented-name sign on posts over the counter,
  and three shadowless warm point lights. All meshes generated here at run time (the city_rooftops.py /
  amen_market_r.py raw-mesh machinery copied in, nothing imported across jobs); no engine primitives.
- Where the roofs are (nothing guessed): a 8 m lattice of downward traces past World Partition HLOD
  stand-ins and hidden actors, over the downtown grid (city_plan's x -55330..-7330, y -37500..25500)
  and every block in outskirts_plan.DISTRICTS (rings 1-3). A point counts only on a bare apartment
  roof slab: the real downtown buildings' own "_rooftop" slab (hqk_/bldk_/entx_, city_rooftops.py's
  rule), or a district apartment building's roof/slab surface (onorx_/onwx_/oswx_/resx_/upix_/nwix_/
  hdix_/gdnx_/hilx_/lakx_/cmpx_/fshx_/mktx_/musx_/cinx_/rsrx_ with a roof or slab word and no dressed
  top word), at least 15 m over street datum G, flat against its eight neighbours, grouped into
  connected planes per host actor. Generated towx_ towers are left out (their roofs are already
  finished by city_towers/city_rooftops, and their whole-tower boxes cover their own roofs); the bay
  pads are left out (they sit inside city_clear's protected WATER rectangles, so the clearance check
  rightly refuses them).
- A roof plane another job has already dressed is skipped whole: any hangout, amenity, night-light,
  paradise or city_rooftops piece (their prefixes are read from the Clearance scan) within 4 m of a
  candidate spot rejects it, and the 4 m Clearance margin itself keeps plant, parapets, cores and
  hatches clear. A spot is searched centre-out and accepted only when a dense trace grid over the
  whole deck plus a 2 m ring outside it lands on that one host slab at the one height. The validated
  box is claimed before anything is built. Everything not validated is skipped and logged.
- Additions only. Destroys only its own prhtx_ actors at the start (re-running is safe). Removes:
  nothing, hides nothing. Instanced: one actor per part across the whole job.

Run in the live editor (PC session only):
    py "Scripts/par_rooftop_hot_tubs.py"
Log: par_rooftop_hot_tubs.txt next to this script.
Model: Muse Ember 1.1 Free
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
import city_plan as CP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "prhtx_"
FOLDER = "City/Paradise/RooftopHotTubs"
ASSETS = "/Game/City/Paradise/RooftopHotTubs"

SHRUB = "/Game/Exterior/Props/SM_ext_shrub"            # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset
PALM = "/Game/Exterior/Props/SM_ext_palm"              # on main: unreal/Content/Exterior/Props/SM_ext_palm.uasset
GLASS_EXISTING = "/Game/City/Storefronts/MI/MI_SF_Glass"  # on main, used as rail glass by many jobs

# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
STEP = 800.0             # scan lattice (8 m)
ROOF_MIN = 1500.0        # a roof must be at least this far above street datum G (15 m)
FLAT_TOL = 60.0          # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 400.0           # keep 4 m clear of rooftop plant, parapets, cores and hatches
CHECK_H = 450.0          # clearance height over the deck (festoon pole top is deck + 324)
MAX_VENUES = 8
MAX_LIGHTS = 32          # three per venue (tubs, fire table, counter), plus headroom
MIN_SEP = 12000.0        # venues at least 120 m apart centre to centre
SEED = 64417

ROOF_SURFACE = re.compile(r"_rooftop(_\d+)?$")   # the real buildings' own roof slab (city_rooftops.py's rule)
REAL_PREFIXES = ("hqk_", "bldk_", "entx_")
# district apartment-building prefixes whose bare roof/slab may carry a venue
APART_PREFIXES = REAL_PREFIXES + (
    "onorx_", "onwx_", "oswx_", "resx_", "upix_", "nwix_", "hdix_",   # ring 1 apartments
    "gdnx_", "hilx_",                                                  # ring 2 terrace apartments / villas
    "lakx_", "cmpx_", "fshx_", "mktx_", "musx_", "cinx_", "rsrx_")     # ring 3 lofts, dorms, villas
# surfaces that are already a finished top (a dressed roof, a deck, furniture), never a bare roof slab
ROOF_EXCLUDE = ("terrace", "deck", "pool", "bar", "lounge", "cinema", "cabana", "pergola", "lawn",
                "plant", "glass", "rib", "edge", "parapet", "planter", "shrub", "light", "sign",
                "vent", "pipe", "rail", "canopy", "screen", "stage", "cafe", "halltop", "tub",
                "fire", "garden", "gym", "sauna", "spa")
ROOF_WORD = re.compile(r"(?:^|_)roof(?:_|$)|(?:^|_)slab(?:_|$)|topdeck")
# prefixes of jobs that dress roofs (hangout layer, amenities, night lights, paradise, wonders,
# city_rooftops): a venue never lands within 4 m of one of their pieces
DRESSED_PREFIXES = (
    "hrtx_", "hbzx_", "hrwx_", "hstx_", "hnex_", "hmrx_", "hbcx_", "hupx_", "hartx_", "hnwx_", "hnbx_",
    "hotx_", "hspx_", "hgdx_", "htpx_", "hhlx_", "hwlx_", "hlkx_", "hcpx_", "hesx_", "hfsx_", "hmkx_",
    "hmux_", "hcnx_", "hrsx_", "hr3rx_",
    "amrx_", "amnwx_", "amnbx_", "amgdx_", "amhlx_", "amesx_", "amlkx_", "amupx_", "amdtx_", "amwpx_",
    "amcpx_", "amfsx_", "ammkx_", "ammux_", "amcix_", "amrsx_", "amolx_", "amtpx_", "amspx_", "rtopx_",
    "pskx_", "ptrx_", "pisx_", "pbgx_", "phlx_", "pftx_", "pgax_", "pzlx_", "pskbx_", "pbdx_", "pcwx_",
    "pcbx_", "pmgx_", "pnmx_", "paqx_", "pirx_", "pgkx_", "pbwx_", "padx_", "pbfx_", "pbsx_", "pbvx_",
    "plhx_", "pawx_", "prgx_", "prcx_", "pssx_", "pscx_", "ptgx_", "pdvx_", "pwbx_", "pmbx_", "pplx_",
    "pclx_", "pjzx_", "ptkx_", "psfx_", "plrx_", "pcgx_", "plbx_", "prtx_", "pycx_", "pkrx_", "pbwlx_",
    "pcmx_", "pwnx_", "pbfpx_", "pfcx_", "pspx_", "pdgx_", "pchx_", "pbtx_", "porx_", "pstx_", "ppbx_",
    "psqx_", "pdcx_", "pfgx_", "prbx_", "ppcx_", "psgdx_", "plvx_", "pfhx_", "pcrx_", "plwx_", "ptcx_",
    "pdrx_", "pkbx_", "prkx_", "pcgdx_", "phpx_", "pcpx_", "pinfx_", "paqbx_", "phspx_", "pthx_",
    "pdjx_", "pmbwx_", "pwvx_", "pcix_", "pspix_", "pgmzx_", "poatx_", "pgsbx_", "picbx_", "pfnsx_",
    "psrfx_", "pwkx_", "pgrtx_", "pboax_", "wsbx_", "wwhx_", "wccx_", "wspx_", "wlax_", "obsx_", "pobx_",
    "prhdx_", "prkdx_", "prbqx_", "prcpx_", "prtkx_", "prwbx_", "prlwx_", "pyogx_", "pprcx_", "prtnx_", "prghx_",
    "nl332x_", "nl333x_", "nl334x_", "nl335x_", "nl336x_", "nl337x_", "nl338x_", "nr3lx_",
)
DressedBox = []          # filled in run(): [(box, label)] for those prefixes, from the Clearance scan

SIZES = [(1900.0, 1300.0), (1700.0, 1200.0), (1500.0, 1100.0)]   # deck (w along x, d along y), largest first
NAMES = ["STEAM AERIE", "SKYSOAK", "THE WARM LEDGE", "AERIE SOAK CLUB",
         "MOONSTEAM TERRACE", "THE HOT LEDGE", "CLOUDSOAK ROOF", "STEAM & STARS"]

L = []
placed = {}
LIGHTS = [0]
SKIPPED = [0]


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def local(x, y, yaw, lx, ly):
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


# ------------------------------------------------------------------ materials
SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
# Existing materials only, first choice first. Every path below was checked under unreal/Content on this
# branch. A key with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "stone": [SF + "MI_SF_Stone", PLZ + "M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_mid": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Stone"],
    "dark_stone": [PLZ + "M_PLZ_StoneDark", SF + "MI_SF_Stone"],
    "black_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", SF + "MI_SF_Steel"],
    "glass": [GLASS_EXISTING],
    "fabric_white": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "fabric": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "slate": [LX + "M_Lifex_Black", SF + "MI_SF_Black"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "bottle": [SF + "MI_SF_Bottle"],
    "glow": [LX + "M_Lifex_BulbWarm"],
    "flame": [LX + "M_Lifex_Candle", LX + "M_Lifex_BulbWarm"],
    "coal": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
}
M = {}
MAT_OK = {}
NO_SHADOW_MATS = ("glass", "water", "glow", "flame", "coal")


def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    """One of this job's own flat PBR materials in ASSETS (plank deck, tub tile, tub water)."""
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if unreal.EditorAssetLibrary.does_asset_exist(path):
                mat = unreal.load_asset(path)
                if mat is not None:
                    M[key] = mat
                    if i:
                        log(f"material {key}: first choice missing, using {path}")
                    break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    M["plank"] = make_mat("M_Prghtx_PlankDeck", (0.50, 0.50, 0.49), 0.72, 0.0)
    M["tile"] = make_mat("M_Prghtx_TubTile", (0.30, 0.50, 0.54), 0.18, 0.0)
    M["water"] = make_mat("M_Prghtx_TubWater", (0.02, 0.17, 0.24), 0.06, 0.0, 0.30)
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    MAT_OK["palm"] = unreal.EditorAssetLibrary.does_asset_exist(PALM)
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: planters get soil only")
    if not MAT_OK["palm"]:
        log(f"{PALM} not found: no palms in the planter boxes")
    log(f"materials: {len(M)} loaded ({len(MATS)} existing, 3 own in {ASSETS})")


# ------------------------------------------------------------------ generated meshes (no engine primitives)
# The raw-mesh machinery of city_rooftops.py / amen_market_r.py, copied here (nothing is imported across
# jobs): every piece is a real mesh built once from raw triangles, each carrying one material. Local
# frame: base at z 0, centred on x 0, y 0 unless a builder says otherwise.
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
    """Raw mesh data. Each triangle keeps how it should face: ("away", point) for convex parts, ("out" / "in",
    axis point) for the walls of round parts round a vertical axis, ("dir", vector) for flat faces.
    oriented() turns every triangle to match, so the builders below need not care about winding."""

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
                mode = "away" if mode == "out" else mode    # only yaw keeps an axis vertical; tipped round parts are
            self.t.append((a + base, b + base, c + base, (mode, ref2)))    # closed and convex enough for "away"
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
        faces the axis (the inside of a stack or a shroud)."""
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

    def annulus(self, cx, cy, z, ro, ri, n=24, up=1.0):
        """A flat ring (a rim): ro outside, ri inside, facing up or down."""
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            self.quad([(cx + ri * c0, cy + ri * s0, z), (cx + ro * c0, cy + ro * s0, z),
                       (cx + ro * c1, cy + ro * s1, z), (cx + ri * c1, cy + ri * s1, z)], ("dir", (0.0, 0.0, up)))
        return self

    def tube(self, cx, cy, z0, z1, ro, ri, n=24):
        """A hollow round wall (a tub rim, a fire-pit rim, a glass): outside, inside, top and bottom rims."""
        self.lathe(cx, cy, [(z0, ro), (z1, ro)], n, top=False)
        self.lathe(cx, cy, [(z0, ri), (z1, ri)], n, top=False, inner=True)
        self.annulus(cx, cy, z1, ro, ri, n, 1.0)
        self.annulus(cx, cy, z0, ro, ri, n, -1.0)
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


MESH_TRIS = {}
MESHES = {}


def mesh_asset(name, md):
    """A static mesh asset ASSETS/name from an MD (city_rooftops.mesh_asset, with MD's facing rule)."""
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
    MESH_TRIS[name] = len(md.t)
    return sm


def mesh_of(key, md):
    """The cached SM_Prghtx_<Key> asset for a part key."""
    name = "SM_Prghtx_" + "".join(w.capitalize() for w in key.split("_") if w)
    if name not in MESHES:
        MESHES[name] = mesh_asset(name, md)
    return MESHES[name]


def tilted_box(sx, sy, sz):
    """A box centred on the origin, size sx x sy x sz (pitched by the caller via MD.add, for back cushions)."""
    return MD().box(-sx / 2, sx / 2, -sy / 2, sy / 2, -sz / 2, sz / 2, min(2.0, sx / 4.0))


# ------------------------------------------------------------------ instancing
_sds = [None]
_flagged = set()
_actor_n = [0]


def ism_actor(label, sm, mat_list, transforms, no_shadow=False):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    _actor_n[0] += 1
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
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    if no_shadow:
        try:
            comp.set_editor_property("cast_shadow", False)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {label}: cast_shadow not set ({e})")
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    try:
        for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
            if _m is not None:
                b_ = _m.get_base_material()
                if b_ is not None and b_.get_path_name() not in _flagged:
                    _flagged.add(b_.get_path_name())
                    try:
                        mel.set_base_material_usage(b_, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                    except Exception as e:  # noqa: BLE001
                        log(f"  note: ISM usage not flagged on {b_.get_name()}: {e}")
                break
    except Exception:  # noqa: BLE001
        pass
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label + f"_{_actor_n[0]}")
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (part label, mesh, material asset), plus the text signs and lights with them."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, s=1.0, no_shadow=False):
        mk = mat.get_path_name() if mat is not None else "none"
        self.q.setdefault((key, sm, mk, no_shadow), (mat, []))[1].append(xform(x, y, z, yaw, s))

    def text(self, label, text, x, y, z, yaw, size):
        self.texts.append((label, text, x, y, z, yaw, size))

    def light(self, label, x, y, z, intensity, radius, temp=2700.0):
        self.lights.append((label, x, y, z, intensity, radius, temp))

    def merge(self, other):
        for k, (mat, ts) in other.q.items():
            self.q.setdefault(k, (mat, []))[1].extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (key, sm, _mk, ns), (mat, ts) in sorted(self.q.items(), key=lambda kv: str(kv[0])):
            ism_actor(key, sm, [mat], ts, ns)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []
        return n


def text_now(label, text, x, y, z, yaw, size):
    """Lit name lettering (yaw = the way the text faces, its outward normal), just off the sign panel face."""
    try:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", text)
        except Exception:  # noqa: BLE001
            c.set_text(text)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=214, b=160, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log(f"  text alignment not set for {label}: {e}")
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Signs")
        count("sign_text")
    except Exception as e:  # noqa: BLE001
        log(f"text {label} not made: {e}")


def light_now(label, x, y, z, intensity, radius, temp=2700.0):
    if LIGHTS[0] >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        c.set_editor_property("intensity", float(intensity))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("use_temperature", True)
        c.set_editor_property("temperature", float(temp))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Lights")
        LIGHTS[0] += 1
        count("light")
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")


# ------------------------------------------------------------------ piece meshes
def m_deck(w, d):
    """Plank deck for a w x d venue: pale composite boards (14.5 cm wide, 1 cm gaps, staggered end joints,
    tops z 6) over a dark sub-slab (z 0..2, seen through the gaps), and a stone border course round the
    edge (z 1.5..7, sunk 0.5 cm into the sub-slab so the two share no space or face; tops z 7, 1 cm proud
    of the boards). Placed with its base on the roof slab + 1 cm."""
    sub = MD().box(-w / 2, w / 2, -d / 2, d / 2, 0, 2, 0.5)
    boards = MD()
    bw = 22.0
    x0, x1 = -w / 2 + bw + 2, w / 2 - bw - 2
    y = -d / 2 + bw + 2
    row = 0
    while y + 15.0 <= d / 2 - bw - 1:
        x = x0 - (row % 3) * 70.0
        while x < x1:
            seg_end = min(x + 250.0 + (row % 2) * 50.0, x1)
            if seg_end - max(x, x0) > 30.0:
                boards.box(max(x, x0) + 0.75, seg_end - 0.75, y + 0.5, y + 15.0, 1, 6, 0.3)
            x = seg_end
        y += 15.5
        row += 1
    bord = MD()
    bord.box(-w / 2, w / 2, -d / 2, -d / 2 + bw, 1.5, 7, 0.5)
    bord.box(-w / 2, w / 2, d / 2 - bw, d / 2, 1.5, 7, 0.5)
    bord.box(-w / 2, -w / 2 + bw, -d / 2 + bw, d / 2 - bw, 1.5, 7, 0.5)
    bord.box(w / 2 - bw, w / 2, -d / 2 + bw, d / 2 - bw, 1.5, 7, 0.5)
    tag = f"{int(w)}x{int(d)}"
    return [(f"deck_sub{tag}", sub, "dark_stone"), (f"deck_board{tag}", boards, "plank"),
            (f"deck_bord{tag}", bord, "stone_light")]


def m_rail(w, d):
    """Glass balustrade round a w x d deck, inset 12 cm from the edge, placed on the border tops: posts, a
    shoe, glass panes and a steel top rail. The west edge (-x) has a 170 cm gate gap centred at y 0, with
    a warm cap light at each side of the gap."""
    inset = 12.0
    hw, hd = w / 2 - inset, d / 2 - inset
    gw = 85.0
    runs = [
        ((-hw, -hd), (-hw, -gw)), ((-hw, gw), (-hw, hd)),          # west, with the gate gap
        ((-hw, hd), (hw, hd)), ((hw, hd), (hw, -hd)), ((hw, -hd), (-hw, -hd)),
    ]
    posts, shoe, top_rail, glass, caps = MD(), MD(), MD(), MD(), MD()
    placed_posts = set()

    def put_post(x, y):
        key = (round(x), round(y))
        if key not in placed_posts:
            posts.box(x - 3, x + 3, y - 3, y + 3, 0, 112, 0.6)
            placed_posts.add(key)

    for p0, p1 in runs:
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        if ln < 1.0:
            continue
        n = max(1, int(round(ln / 145.0)))
        pts = [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n) for i in range(n + 1)]
        for (x, y) in pts:
            put_post(x, y)
        for a, b in zip(pts[:-1], pts[1:]):
            horiz = abs(b[0] - a[0]) > abs(b[1] - a[1])
            if horiz:
                x0, x1 = min(a[0], b[0]) + 4, max(a[0], b[0]) - 4
                if x1 - x0 < 4:
                    continue
                shoe.box(x0, x1, a[1] - 4, a[1] + 4, 0, 13, 0.5)
                top_rail.box(x0, x1, a[1] - 4.5, a[1] + 4.5, 106, 113, 0.8)
                glass.box(x0, x1, a[1] - 0.7, a[1] + 0.7, 12.5, 106.5, 0.3)   # 0.5 into the shoe and the rail
            else:
                y0, y1 = min(a[1], b[1]) + 4, max(a[1], b[1]) - 4
                if y1 - y0 < 4:
                    continue
                shoe.box(a[0] - 4, a[0] + 4, y0, y1, 0, 13, 0.5)
                top_rail.box(a[0] - 4.5, a[0] + 4.5, y0, y1, 106, 113, 0.8)
                glass.box(a[0] - 0.7, a[0] + 0.7, y0, y1, 12.5, 106.5, 0.3)
    for gy in (-gw, gw):                                            # gate posts with warm cap lights
        caps.box(-hw - 5, -hw + 5, gy - 5, gy + 5, 111.5, 120, 0.8)  # 0.5 onto the post top
    tag = f"{int(w)}x{int(d)}"
    return [(f"rail_post{tag}", posts, "black_metal"), (f"rail_glass{tag}", glass, "glass"),
            (f"rail_shoe{tag}", shoe, "black_metal"), (f"rail_top{tag}", top_rail, "steel"),
            (f"rail_cap{tag}", caps, "glow")]


def m_hot_tub(r):
    """A round sunken hot tub, outer radius r: low stone outer wall, tiled inner wall, a wide stone rim
    capping the wall at z 62, open water at z 42 below the rim, a tiled floor, an underwater bench ring
    (tops under the water), lit jet dots on the inner wall just above the waterline, and two entry
    treads outside the east rim. The water shows; the rim and deck never cover it."""
    outer = MD().lathe(0.0, 0.0, [(0.0, r), (52.0, r), (60.0, r - 6.0)], 28, top=False, bottom=True)
    inner = MD().lathe(0.0, 0.0, [(8.0, r - 24.0), (52.0, r - 24.0)], 28, top=False, inner=True)
    rim = MD().tube(0.0, 0.0, 52, 62, r, r - 24.0, 28)               # stone rim capping the wall
    water = MD().disc(0.0, 0.0, 42, r - 24.0, 28)                    # water surface below the rim
    waterwall = MD().lathe(0.0, 0.0, [(8.0, r - 24.0), (42.0, r - 24.0)], 28, top=False, inner=True)
    floor = MD().disc(0.0, 0.0, 8, r - 24.0, 28)
    bench = MD()
    jets = MD()
    for k in range(8):                                                # bench ring + jet dots, every 45 degrees
        a = math.radians(k * 45.0)
        bx, by = (r - 64.0) * math.cos(a), (r - 64.0) * math.sin(a)
        bench.add(MD().box(-34, 34, -28, 28, 14, 34, 1.0), (bx, by, 0.0), yaw=-k * 45.0)
        jx, jy = (r - 25.0) * math.cos(a), (r - 25.0) * math.sin(a)
        jets.add(MD().box(-5, 5, -2, 2, 44, 50, 0.4), (jx, jy, 0.0), yaw=-k * 45.0)
    steps = MD()
    steps.box(r + 4, r + 56, -42, 42, 0, 34, 1.0)                    # upper tread outside the rim, east side
    steps.box(r + 56, r + 102, -42, 42, 0, 17, 1.0)                  # lower tread
    tag = f"{int(r)}"
    return [(f"tub_outer{tag}", outer, "stone_mid"), (f"tub_inner{tag}", inner, "tile"),
            (f"tub_rim{tag}", rim, "stone_light"), (f"tub_water{tag}", water, "water"),
            (f"tub_wwall{tag}", waterwall, "tile"), (f"tub_floor{tag}", floor, "tile"),
            (f"tub_bench{tag}", bench, "tile"), (f"tub_jet{tag}", jets, "glow"),
            (f"tub_steps{tag}", steps, "stone_mid")]


def m_fire_table():
    """Stone fire table 216 (x) by 106 (y), top at z 72: dark stone body, pale stone top slab, a black
    burner tray inset in the top with glowing coals and a flame above them."""
    body = MD().box(-100, 100, -45, 45, 0, 62, 2.0)
    top = MD().box(-108, 108, -53, 53, 61.5, 72, 1.5)                # 0.5 onto the body
    tray = MD().box(-70, 70, -17, 17, 71.5, 76, 0.8)                  # 0.5 onto the top slab
    coals = MD().box(-62, 62, -11, 11, 75.5, 81, 0.5)                 # 0.5 onto the tray
    flame = MD()
    for fx in (-40.0, 0.0, 40.0):                                   # a row of burner flames along the tray
        flame.lathe(fx, 0.0, [(81.0, 10.0), (96.0, 6.5), (114.0, 3.0), (128.0, 1.0)], 12, top=False)
    return [("fire_body", body, "dark_stone"), ("fire_top", top, "stone_light"),
            ("fire_tray", tray, "black_metal"), ("fire_coal", coals, "coal"), ("fire_flame", flame, "flame")]


def m_lounger():
    """Sun lounger along local x, raised head at the -x end (the bather faces +x): white frame deck and
    legs, slate mattress with a raised head section, white pillow flat at the head end and a folded white
    towel at the foot end."""
    frame = MD()
    frame.box(-92, 92, -32, 32, 21.5, 30, 1.2)                        # 0.5 onto the legs
    for sx in (-78.0, 78.0):
        for sy in (-26.0, 26.0):
            frame.box(sx - 4, sx + 4, sy - 4, sy + 4, 0, 22, 0.6)
    fabric = MD()
    fabric.box(-90, 90, -29, 29, 29.5, 39, 2.5)                       # mattress, 0.5 onto the frame deck
    fabric.add(tilted_box(58, 54, 9), (-66, 0, 54), pitch=32.0)   # backrest, raised at the head (-x)
    pillow = MD()
    pillow.box(-88, -62, -17, 17, 38.5, 47, 2.5)                      # 0.5 onto the mattress
    towel = MD()
    towel.box(44, 78, -22, 22, 38.5, 43.5, 2.0)                       # folded towel at the foot end
    return [("lounge_frame", frame, "fabric_white"), ("lounge_fabric", fabric, "slate"),
            ("lounge_pillow", pillow, "fabric"), ("lounge_towel", towel, "fabric_white")]


def m_side_table():
    top = MD().cyl(0.0, 0.0, 51.5, 57, 30, 24)                        # 0.5 onto the stem
    stem = MD().cyl(0.0, 0.0, 5.5, 52, 4, 16).cyl(0.0, 0.0, 0, 6, 19, 24)
    glass = MD().tube(6.0, -4.0, 56.5, 66.5, 7.0, 5.8, 14)            # a glass on the table
    glass.disc(6.0, -4.0, 58.5, 5.8, 14)                              # its thick base inside
    return [("stable_top", top, "stone_light"), ("stable_stem", stem, "black_metal"),
            ("stable_glass", glass, "glass")]


def m_bench(ln=200):
    """Stone bench, length along y (sitters face +x): pale top on black metal legs."""
    top = MD().box(-20, 20, -ln / 2, ln / 2, 41.5, 49, 1.5)           # 0.5 onto the legs
    legs = MD()
    for sy in (-1.0, 1.0):
        legs.box(-16, 16, sy * (ln / 2 - 22) - 7, sy * (ln / 2 - 22) + 7, 0, 42, 1.0)
    return [("bench_top", top, "stone_light"), ("bench_leg", legs, "black_metal")]


def m_counter(ln=400):
    """Drinks counter, length along local x, front (footrail side) facing +y: dark finned body, stone top
    with a warm LED strip under its front overhang."""
    body = MD()
    body.box(-ln / 2, ln / 2, -32, 32, 0, 104, 2.0)
    fins = MD()
    x = -ln / 2 + 20
    while x <= ln / 2 - 20:                                           # vertical fins proud of the front (+y)
        fins.box(x - 3, x + 3, 31.5, 37, 10, 100, 0.6)               # 0.5 into the body face
        x += 24.0
    fins.box(-ln / 2 + 12, ln / 2 - 12, 36.5, 44, 25, 31, 0.8)       # footrail, into the fins
    top = MD().box(-ln / 2 - 12, ln / 2 + 12, -44, 44, 103.5, 112, 1.5)   # 0.5 onto the body
    led = MD().box(-ln / 2 + 12, ln / 2 - 12, 38, 42, 100, 104, 0.5)  # warm strip under the top's front edge
    return [("counter_body", body, "black_metal"), ("counter_fins", fins, "steel"), ("counter_top", top, "stone_light"),
            ("counter_led", led, "glow")]


def m_stool():
    """Bar stool; the seat faces local +x (backrest on the -x side). Placed turned to face the counter."""
    metal = MD()
    metal.cyl(0.0, 0.0, 6.5, 76, 4.5, 16)                            # 0.5 onto the base
    metal.cyl(0.0, 0.0, 0, 7, 24, 24)
    metal.tube(0.0, 0.0, 27, 31, 18, 15.5, 24)
    for a in (0.0, 90.0, 180.0, 270.0):
        r = math.radians(a)
        metal.bar((0.0, 0.0, 29.0), (16 * math.cos(r), 16 * math.sin(r), 29.0), 3.0)
    seat = MD().cyl(0.0, 0.0, 75.5, 84, 21, 24)                      # 0.5 onto the post
    back = MD()
    back.box(-22, -18, -14, 14, 90, 106, 1.2)
    back.bar((-19.0, -12.0, 83.5), (-20.0, -12.0, 92.0), 3.0)
    back.bar((-19.0, 12.0, 83.5), (-20.0, 12.0, 92.0), 3.0)
    return [("stool_metal", metal, "steel"), ("stool_seat", seat, "slate"), ("stool_back", back, "black_metal")]


def m_bottle():
    prof = [(0.0, 4.2), (20.0, 4.2), (24.0, 3.4), (29.0, 1.5), (32.0, 1.3)]
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), "bottle")]


def m_planter_long(ln=240):
    """Long planter, length along x: stone box, coping strips round the rim (butted at the corners,
    0.5 cm onto the box), soil."""
    stone = MD().box(-ln / 2, ln / 2, -27, 27, 0, 52, 2.0)
    cope = MD()
    cope.box(-ln / 2 - 3, ln / 2 + 3, -33, -27, 51.5, 58, 0.8)
    cope.box(-ln / 2 - 3, ln / 2 + 3, 27, 33, 51.5, 58, 0.8)
    cope.box(-ln / 2 - 3, -ln / 2 + 3, -27, 27, 51.5, 58, 0.8)
    cope.box(ln / 2 - 3, ln / 2 + 3, -27, 27, 51.5, 58, 0.8)
    soil = MD().box(-ln / 2 + 4, ln / 2 - 4, -23, 23, 48, 54, 0.5)
    return [("planter_stone", stone, "stone_mid"), ("planter_cope", cope, "stone_light"), ("planter_soil", soil, "soil")]


def m_planter_box(s=95):
    stone = MD().box(-s / 2, s / 2, -s / 2, s / 2, 0, 52, 2.0)
    cope = MD()
    cope.box(-s / 2 - 3, s / 2 + 3, -s / 2 - 3, -s / 2 + 3, 51.5, 58, 0.8)
    cope.box(-s / 2 - 3, s / 2 + 3, s / 2 - 3, s / 2 + 3, 51.5, 58, 0.8)
    cope.box(-s / 2 - 3, -s / 2 + 3, -s / 2 - 3, s / 2 - 3, 51.5, 58, 0.8)
    cope.box(s / 2 - 3, s / 2 + 3, -s / 2 - 3, s / 2 - 3, 51.5, 58, 0.8)
    soil = MD().box(-s / 2 + 5, s / 2 - 5, -s / 2 + 5, s / 2 - 5, 48, 54, 0.5)
    return [("pbox_stone", stone, "stone_mid"), ("pbox_cope", cope, "stone_light"), ("pbox_soil", soil, "soil")]


def m_festoon_pole():
    return [("fpole", MD().cyl(0.0, 0.0, 0, 6, 16, 16).cyl(0.0, 0.0, 5.5, 312, 3.6, 12).cyl(0.0, 0.0, 306, 318, 6, 12),
             "black_metal")]   # shaft 0.5 onto the base


def m_bulb():
    bulb = MD().lathe(0.0, 0.0, [(0.0, 1.2), (3.0, 4.4), (7.0, 4.8), (11.0, 2.6), (13.0, 1.2)], 10, top=False)
    return [("bulb", bulb, "glow")]


def m_sign_panel(ln=600):
    """Sign panel, length along local y, faces local +-x; placed at yaw 90 so the face looks +y (north)."""
    return [(f"sign{int(ln)}", MD().box(-3, 3, -ln / 2, ln / 2, -32, 64, 0.8), "dark_stone")]


PARTS = {}


def build_pieces():
    specs = {
        "fire_table": m_fire_table(), "lounger": m_lounger(), "side_table": m_side_table(),
        "bench": m_bench(), "counter": m_counter(), "stool": m_stool(), "bottle": m_bottle(),
        "planter_long": m_planter_long(), "planter_box": m_planter_box(),
        "festoon_pole": m_festoon_pole(), "bulb": m_bulb(), "sign_panel": m_sign_panel(),
    }
    for piece, parts in specs.items():
        PARTS[piece] = [(k, mesh_of(k, md), mk) for k, md, mk in parts]
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))
    return PARTS


SIZE_PARTS = {}


def size_parts(w, d):
    """Per-size parts (deck, rail) for a w x d venue, cached."""
    key = (w, d)
    if key not in SIZE_PARTS:
        out = {}
        for piece, parts in (("deck", m_deck(w, d)), ("rail", m_rail(w, d))):
            out[piece] = [(k, mesh_of(k, md), mk) for k, md, mk in parts]
        SIZE_PARTS[key] = out
    return SIZE_PARTS[key]


TUB_PARTS = {}


def tub_parts(r):
    key = int(round(r))
    if key not in TUB_PARTS:
        TUB_PARTS[key] = [(k, mesh_of(k, md), mk) for k, md, mk in m_hot_tub(float(key))]
    return TUB_PARTS[key]


def place(b, piece, x, y, z, yaw=0.0, s=1.0):
    """Queue every part of a piece at (x, y, z) with the piece's yaw."""
    for key, sm, mk in PARTS[piece]:
        b.mesh(key, sm, M[mk], x, y, z, yaw, s, no_shadow=(mk in NO_SHADOW_MATS))
    count(piece)


def place_parts(b, parts, x, y, z, yaw=0.0):
    for key, sm, mk in parts:
        b.mesh(key, sm, M[mk], x, y, z, yaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))


def place_shrub(b, x, y, z, s, rng):
    if MAT_OK.get("shrub"):
        b.mesh("shrub", SHRUB, None, x, y, z, rng.uniform(0, 360), s)
        count("shrub")


def place_palm(b, x, y, z, s, rng):
    if MAT_OK.get("palm"):
        b.mesh("palm", PALM, None, x, y, z, rng.uniform(0, 360), s)
        count("palm")


def sag_points(p0, p1, step=65.0):
    ln = math.sqrt(sum((p1[k] - p0[k]) ** 2 for k in range(3)))
    sag = min(45.0, ln * 0.04)
    n = max(2, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    return pts


def wire_run(wires, p0, p1):
    """Sagging wire segments between two pole tops (venue-local points, z over the venue base)."""
    for a, b in zip(sag_points(p0, p1)[:-1], sag_points(p0, p1)[1:]):
        wires.bar(a, b, 1.1)


# ------------------------------------------------------------------ venue layout
# Local venue frame: rect centred on (0, 0), w along x, d along y. Deck top is zroof + 7 (boards top at
# base + 6 over the base 1 cm over the slab); furniture stands on the board tops. Every top-level piece's
# footprint rect is checked for overlap and for staying inside the rail line, so a deck where the pieces
# would crowd or touch is rejected before any spot search.
TUB_A_R, TUB_B_R = 170.0, 150.0


def tub_centres(w, d):
    hw = w / 2.0
    return (-hw + 480.0, -d * 0.19, TUB_A_R), (-hw + 460.0, d * 0.21, TUB_B_R)


def venue_layout(w, d):
    """Local (venue-frame) layout for a w x d deck. Returns (layout dict, "") or (None, reason)."""
    hw, hd = w / 2.0, d / 2.0
    (ax, ay, ra), (bx, by, rb) = tub_centres(w, d)
    fire_cx = ax + ra + 320.0
    counter_cx = 10.0
    counter_cy = -hd + 140.0
    stool_offs = (60.0, 160.0)
    lounger_xs = hw - 430.0
    lounger_ys = (-d * 0.30, d * 0.30)
    sign_cx, sign_cy = counter_cx, -hd + 90.0
    poles = [(-hw + 215.0, -hd + 215.0), (hw - 215.0, -hd + 215.0),
             (hw - 215.0, hd - 215.0), (-hw + 215.0, hd - 215.0)]
    palm_boxes = [(hw - 150.0, hd - 330.0), (hw - 150.0, -hd + 330.0)]
    planters = []
    px = -hw + 330.0
    while px <= hw - 330.0:
        planters.append((px, hd - 115.0))
        px += 255.0
    rects = []

    def rect(name, lx, ly, hx, hy):
        if lx - hx < -hw + 26.0 or lx + hx > hw - 26.0 or ly - hy < -hd + 26.0 or ly + hy > hd - 26.0:
            rects.append((name, -10 ** 9, -10 ** 9 + 1, -10 ** 9, -10 ** 9 + 1))
            return
        rects.append((name, lx - hx, lx + hx, ly - hy, ly + hy))

    rect("tub_a", ax, ay, ra, ra)                       # rim circle as a square
    rect("tub_a_steps", ax + ra + 53.0, ay, 53.0, 42.0)
    rect("tub_b", bx, by, rb, rb)
    rect("tub_b_steps", bx + rb + 53.0, by, 53.0, 42.0)
    rect("fire_table", fire_cx, 10.0, 53.0, 108.0)      # turned 90 degrees: long side along y
    rect("counter", counter_cx, counter_cy, 212.0, 44.0)
    for i, sox in enumerate(stool_offs):
        rect(f"stool{i}", counter_cx + sox, counter_cy + 120.0, 30.0, 30.0)
    for i, ly_ in enumerate(lounger_ys):
        rect(f"lounger{i}", lounger_xs, ly_, 92.0, 32.0)
    rect("side_table", lounger_xs, 0.0, 32.0, 32.0)
    rect("bench", hw - 150.0, 0.0, 20.0, 100.0)
    for i, (px_, py_) in enumerate(palm_boxes):
        rect(f"palm_box{i}", px_, py_, 48.0, 48.0)
    for i, (px_, py_) in enumerate(planters):
        rect(f"planter{i}", px_, py_, 123.0, 33.0)
    for i, (px_, py_) in enumerate(poles):
        rect(f"pole{i}", px_, py_, 18.0, 18.0)
    rect("sign_panel", sign_cx, sign_cy, 282.0, 4.0)      # clear span between its posts (mesh ends embed in them)
    for i, sox in enumerate((-300.0, 300.0)):
        rect(f"sign_pole{i}", sign_cx + sox, sign_cy, 18.0, 18.0)
    for (name, x0, x1, y0, y1) in rects:
        if x0 <= -10 ** 9:                              # the sentinel rect: a piece would leave the deck
            return None, f"{name} leaves the deck"
    circles = {"tub_a": (ax, ay, ra), "tub_b": (bx, by, rb)}

    def overlaps(a, b):
        if {a[0], b[0]} == {"sign_panel", "counter"}:
            return False          # the panel hangs over the counter (different heights), by design
        ca, cb = circles.get(a[0]), circles.get(b[0])
        if ca and cb:
            return math.hypot(ca[0] - cb[0], ca[1] - cb[1]) < ca[2] + cb[2]
        if ca or cb:
            (cx_, cy_, r_), rect_ = (ca, b) if ca else (cb, a)
            dx = max(rect_[1] - cx_, 0.0, cx_ - rect_[2])
            dy = max(rect_[3] - cy_, 0.0, cy_ - rect_[4])
            return dx * dx + dy * dy < r_ * r_
        return a[1] < b[2] and b[1] < a[2] and a[3] < b[4] and b[3] < a[4]

    for i in range(len(rects)):
        for j in range(i + 1, len(rects)):
            if overlaps(rects[i], rects[j]):
                return None, f"{rects[i][0]} overlaps {rects[j][0]}"
    return {
        "tub_a": (ax, ay), "tub_b": (bx, by), "fire_cx": fire_cx,
        "counter_cx": counter_cx, "counter_cy": counter_cy, "stool_offs": stool_offs,
        "lounger_xs": lounger_xs, "lounger_ys": lounger_ys, "poles": poles,
        "palm_boxes": palm_boxes, "planters": planters,
        "sign_cx": sign_cx, "sign_cy": sign_cy,
    }, ""


def build_venue(b, cx, cy, zroof, w, d, vyaw, idx, name, rng):
    """Queue one hot-tub terrace's meshes into b and return its (texts, lights), or None when the layout
    is rejected (nothing queued in that case)."""
    lay, why = venue_layout(w, d)
    if lay is None:
        log(f"  venue {idx} layout rejected ({why})")
        SKIPPED[0] += 1
        return None
    zb = zroof + 1.0                       # 1 cm over the slab: no new surface coplanar with it
    zdeck = zb + 6.0                       # board tops; furniture stands here
    sp = size_parts(w, d)
    for key, sm, mk in sp["deck"]:
        b.mesh(key, sm, M[mk], cx, cy, zb, vyaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("deck")
    for key, sm, mk in sp["rail"]:
        b.mesh(key, sm, M[mk], cx, cy, zb + 6.5, vyaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))  # 0.5 onto the border
    count("rail")

    def put(piece, lx, ly, lyaw=0.0, s=1.0, z=None):
        wx, wy = local(cx, cy, vyaw, lx, ly)
        # every standing base sinks 0.5 cm into the boards: no coplanar contact faces (RULES 5/7)
        place(b, piece, wx, wy, zdeck - 0.5 if z is None else z, vyaw + lyaw, s)

    # the two sunken tubs, steps on their east sides (local +x of the tub mesh)
    for (lx, ly), r in ((lay["tub_a"], TUB_A_R), (lay["tub_b"], TUB_B_R)):
        wx, wy = local(cx, cy, vyaw, lx, ly)
        place_parts(b, tub_parts(r), wx, wy, zdeck - 0.5, vyaw)
        count("hot_tub")
    # fire table between the tubs and the loungers, long side along y
    put("fire_table", lay["fire_cx"], 10.0, 90.0)
    # drinks counter along the south edge, stools facing it (south), bottles on the stone top
    put("counter", lay["counter_cx"], lay["counter_cy"])
    for sox in lay["stool_offs"]:
        put("stool", lay["counter_cx"] + sox, lay["counter_cy"] + 120.0, -90.0)
    sm_bottle = PARTS["bottle"][0][1]
    for i, boff in enumerate((-140.0, -70.0, 0.0, 70.0, 140.0)):
        wx, wy = local(cx, cy, vyaw, lay["counter_cx"] + boff, lay["counter_cy"] - 10.0)
        b.mesh("bottle", sm_bottle, M["bottle"], wx, wy, zdeck + 111.5, vyaw, 1.0, no_shadow=True)  # 0.5 onto the top
        count("bottle")
    # loungers facing the view (+x local), a side table between them
    for ly_ in lay["lounger_ys"]:
        put("lounger", lay["lounger_xs"], ly_)
    put("side_table", lay["lounger_xs"], 0.0)
    # stone bench along the east rail
    put("bench", w / 2.0 - 150.0, 0.0)
    # planters along the north rail, shrubs on the soil; palms in the east-corner boxes
    for (px_, py_) in lay["planters"]:
        put("planter_long", px_, py_)
        for off in (-70.0, 0.0, 70.0):
            wx, wy = local(cx, cy, vyaw, px_ + off, py_)
            place_shrub(b, wx, wy, zdeck + 53.0, rng.uniform(0.48, 0.60), rng)   # 0.5 into the soil (top zdeck+53.5)
    for (px_, py_) in lay["palm_boxes"]:
        put("planter_box", px_, py_)
        wx, wy = local(cx, cy, vyaw, px_, py_)
        place_palm(b, wx, wy, zdeck + 52, 0.55, rng)
    # festoon corner poles, wires round the deck and diagonally over the tubs, warm bulbs on the wires
    for (px_, py_) in lay["poles"]:
        put("festoon_pole", px_, py_)
    pole_tops = [(px_, py_, 5.5 + 318.0) for (px_, py_) in lay["poles"]]   # pole tops over the venue base zb
    # (poles stand 0.5 cm into the boards, mesh top at 318: the wires tie at the tops, as CHECK_H's comment says)
    spans = [(pole_tops[0], pole_tops[1]), (pole_tops[1], pole_tops[2]),
             (pole_tops[2], pole_tops[3]), (pole_tops[3], pole_tops[0]),
             (pole_tops[0], pole_tops[2])]
    wires = MD()
    nbulb = 0
    for p0, p1 in spans:
        wire_run(wires, p0, p1)
        for (lx, ly, lz) in sag_points(p0, p1)[1:-1]:
            wx, wy = local(cx, cy, vyaw, lx, ly)
            b.mesh("bulb", PARTS["bulb"][0][1], M["glow"], wx, wy, zb + lz - 11.0, vyaw, 1.0, no_shadow=True)
            nbulb += 1
    count("bulb", nbulb)
    if wires.t:
        wkey = f"wire{idx}"
        sm = mesh_asset("SM_Prghtx_" + "".join(w.capitalize() for w in wkey.split("_")), wires)
        b.mesh(wkey, sm, M["black_metal"], cx, cy, zb, vyaw, 1.0, no_shadow=True)
        count("wire_run")
    # lit sign on posts over the counter, facing north into the deck
    for sox in (-300.0, 300.0):
        put("festoon_pole", lay["sign_cx"] + sox, lay["sign_cy"])
    put("sign_panel", lay["sign_cx"], lay["sign_cy"], 90.0, z=zdeck + 252.0)
    count("venue")
    texts = []
    tx, ty = local(cx, cy, vyaw, lay["sign_cx"], lay["sign_cy"] + 6.0)
    texts.append((f"sign{idx}", name, tx, ty, zdeck + 268.0, vyaw + 90.0, 42.0))
    lights = []
    lx1, ly1 = local(cx, cy, vyaw, lay["tub_a"][0] + 200.0, 0.0)
    lights.append((f"tubs{idx}", lx1, ly1, zdeck + 240.0, 55.0, 1000.0, 2700.0))
    fx, fy = local(cx, cy, vyaw, lay["fire_cx"], 10.0)
    lights.append((f"fire{idx}", fx, fy, zdeck + 170.0, 38.0, 750.0, 2200.0))
    lx2, ly2 = local(cx, cy, vyaw, lay["counter_cx"], lay["counter_cy"] + 60.0)
    lights.append((f"counter{idx}", lx2, ly2, zdeck + 230.0, 40.0, 850.0, 2700.0))
    return texts, lights


# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
_IGN = []


def hidden_actors():
    """Actors the roof traces look through: every actor whose meshes are all hidden (jobs hide old
    buildings and keep their collision on). Our own are all destroyed before the scan."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): the same downward complex trace as Clearance.ground(),
    past World Partition HLOD stand-ins and hidden actors; this job's own pieces are all destroyed at
    the start and only spawned at the end."""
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


def roof_prefix(label):
    for p in APART_PREFIXES:
        if label.startswith(p):
            return p
    return None


def is_roof_candidate(label):
    """A bare apartment roof slab this job may stand a venue on (never a dressed top or furniture part)."""
    p = roof_prefix(label)
    if p is None:
        return False
    if p in REAL_PREFIXES:
        return ROOF_SURFACE.search(label) is not None
    core = label[len(p):].lower()
    if any(w in core for w in ROOF_EXCLUDE):
        return False
    return ROOF_WORD.search(core) is not None


def scan_rects():
    """[(zone name, (x0, x1, y0, y1))]: the downtown grid, then every outskirts block (rings 1-3)."""
    out = [("downtown", (-55330.0, -7330.0, -37500.0, 25500.0))]
    for dist in sorted(OP.DISTRICTS):
        for bl in OP.district_blocks(dist):
            out.append((f"{dist}:{bl}", OP.block(bl)))
    return out


def scan_rect(clear, zone, rect):
    """Flat roof points in one rect, grouped into connected planes (same slab actor, same height)."""
    x0, x1, y0, y1 = rect
    pts = {}
    ni = int((x1 - x0) / STEP)
    nj = int((y1 - y0) / STEP)
    for i in range(ni):
        x = x0 + (i + 0.5) * STEP
        for j in range(nj):
            y = y0 + (j + 0.5) * STEP
            z, who = roof_at(clear, x, y)
            if z is None or z < CP.G + ROOF_MIN or not is_roof_candidate(who):
                continue
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                if zn is not None and wn == who and abs(zn - z) <= FLAT_TOL:
                    good += 1
            if good < FLAT_NEED:
                continue
            pts[(i, j)] = (x, y, z, who)
    seen = set()
    out = []
    for key0 in sorted(pts):
        if key0 in seen:
            continue
        stack = [key0]
        seen.add(key0)
        comp = []
        while stack:
            cur = stack.pop()
            comp.append(cur)
            ci, cj = cur
            x, y, z, who = pts[cur]
            for nb in ((ci + 1, cj), (ci - 1, cj), (ci, cj + 1), (ci, cj - 1)):
                if nb in seen or nb not in pts:
                    continue
                _nx, _ny, nz, nwho = pts[nb]
                if nwho == who and abs(nz - z) <= FLAT_TOL:
                    seen.add(nb)
                    stack.append(nb)
        xs = [pts[k][0] for k in comp]
        ys = [pts[k][1] for k in comp]
        zs = sorted(pts[k][2] for k in comp)
        zmed = zs[len(zs) // 2]
        bb = (min(xs) - STEP / 2, max(xs) + STEP / 2, min(ys) - STEP / 2, max(ys) + STEP / 2)
        bw, bh = bb[1] - bb[0], bb[3] - bb[2]
        if bw < 1700.0 or bh < 1300.0:
            continue
        out.append({"label": pts[comp[0]][3], "prefix": roof_prefix(pts[comp[0]][3]),
                    "z": zmed, "bbox": bb, "area": bw * bh, "npts": len(comp), "zone": zone})
    return out


def footprint_aabb(cx, cy, w, d, yaw):
    fw, fd = (d, w) if int(round(yaw / 90.0)) % 2 else (w, d)
    return (cx - fw / 2, cx + fw / 2, cy - fd / 2, cy + fd / 2)


def dressed_near(x0, x1, y0, y1, z):
    """A dressed-roof piece (hang_/amen_/night_/par_/rtopx_) within 4 m of the footprint, or None."""
    for (box, label) in DressedBox:
        if box[0] < x1 + MARGIN and x0 - MARGIN < box[1] and box[2] < y1 + MARGIN and y0 - MARGIN < box[3] \
                and box[4] < z + CHECK_H and z < box[5]:
            return label
    return None


def support_ok(clear, cluster, cx, cy, w, d, yaw):
    """Dense trace grid over the venue plus a 2 m ring outside it: every sample must land on this host
    slab at the one height, so parapet tops, plant bases and slab edges also reject."""
    pts = []
    ap = 200.0
    for i in range(9):
        t = i / 8.0
        pts.append((-w / 2 - ap + (w + 2 * ap) * t, -d / 2 - ap))
        pts.append((-w / 2 - ap + (w + 2 * ap) * t, d / 2 + ap))
        pts.append((-w / 2 - ap, -d / 2 - ap + (d + 2 * ap) * t))
        pts.append((w / 2 + ap, -d / 2 - ap + (d + 2 * ap) * t))
    nxx = max(2, int(w / 150.0))
    nyy = max(2, int(d / 150.0))
    for i in range(nxx + 1):
        pts.append((-w / 2 + 20 + (w - 40) * i / nxx, -d / 2 + 20))
        pts.append((-w / 2 + 20 + (w - 40) * i / nxx, d / 2 - 20))
    for j in range(nyy + 1):
        pts.append((-w / 2 + 20, -d / 2 + 20 + (d - 40) * j / nyy))
        pts.append((w / 2 - 20, -d / 2 + 20 + (d - 40) * j / nyy))
    lx = -w / 2 + 75
    while lx <= w / 2 - 74:
        ly = -d / 2 + 75
        while ly <= d / 2 - 74:
            pts.append((lx, ly))
            ly += 150.0
        lx += 150.0
    for (gx, gy) in pts:
        wx, wy = local(cx, cy, yaw, gx, gy)
        zn, who = roof_at(clear, wx, wy)
        if zn is None or abs(zn - cluster["z"]) > FLAT_TOL or who != cluster["label"] \
                or not is_roof_candidate(who):
            return False, (wx, wy, zn, who)
    return True, None


def try_spot(clear, cluster, w, d, yaw, tries=30):
    """Centre-out search inside the traced roof plane for one validated venue spot. Returns (cx, cy) or None."""
    bb = cluster["bbox"]
    fp = footprint_aabb(0.0, 0.0, w, d, yaw)
    fw, fd = fp[1] - fp[0], fp[3] - fp[2]
    cx0, cx1 = bb[0] + fw / 2, bb[1] - fw / 2
    cy0, cy1 = bb[2] + fd / 2, bb[3] - fd / 2
    if cx1 < cx0 or cy1 < cy0:
        return None
    mx, my = (bb[0] + bb[1]) / 2.0, (bb[2] + bb[3]) / 2.0
    cands = []
    gx = cx0
    while gx <= cx1 + 1:
        gy = cy0
        while gy <= cy1 + 1:
            cands.append((math.hypot(gx - mx, gy - my), gx, gy))
            gy += 250.0
        gx += 250.0
    cands.sort()
    z = cluster["z"]
    for _dist, gx, gy in cands[:tries]:
        x0f, x1f, y0f, y1f = footprint_aabb(gx, gy, w, d, yaw)
        if not clear.is_clear(x0f, x1f, y0f, y1f, z + 1, z + CHECK_H, margin=MARGIN):
            continue
        if dressed_near(x0f, x1f, y0f, y1f, z) is not None:
            continue
        ok, _bad = support_ok(clear, cluster, gx, gy, w, d, yaw)
        if ok:
            return gx, gy
    return None


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    build_materials()                      # fail fast (before anything is destroyed) on a missing asset
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    DressedBox.extend((box, who) for (box, who) in clear.boxes
                      if box is not None and who.startswith(DRESSED_PREFIXES))
    log(f"dressed-roof pieces to keep clear of: {len(DressedBox)}")
    build_pieces()

    clusters = []
    for (zone, rect) in scan_rects():
        clusters.extend(scan_rect(clear, zone, rect))
    clusters.sort(key=lambda c: (-c["area"], c["label"], c["zone"]))
    log(f"roof planes: {len(clusters)} flat apartment roof slabs at least 15 m over datum; largest:")
    for c in clusters[:25]:
        bb = c["bbox"]
        log(f"  {c['zone']} {c['label']} z {c['z']:.0f}, "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")
    if not clusters:
        log("no flat apartment roof slabs in the level: nothing built")
        return

    # layout sanity per size, once: a size whose pieces overlap is never searched for
    layout_ok = {}
    for (w, d) in SIZES:
        _lay, why = venue_layout(w, d)
        layout_ok[(w, d)] = why == ""
        log(f"deck {w:.0f} x {d:.0f} cm layout: {'ok' if why == '' else 'rejected (' + why + ')'}")

    validated = []
    used_labels = set()
    tried = 0
    for c in clusters:
        if len(validated) >= 12 or tried >= 60:
            break
        if c["label"] in used_labels:
            continue
        tried += 1
        found = None
        for (w, d) in SIZES:
            if not layout_ok[(w, d)]:
                continue
            for vyaw in (0.0, 90.0):
                spot = try_spot(clear, c, w, d, vyaw)
                if spot:
                    found = (w, d, vyaw, spot[0], spot[1])
                    break
            if found:
                break
        if not found:
            log(f"no validated hot-tub spot on {c['label']} ({c['zone']}, z {c['z']:.0f}): skipped")
            SKIPPED[0] += 1
            continue
        w, d, vyaw, gx, gy = found
        used_labels.add(c["label"])
        validated.append({"cluster": c, "w": w, "d": d, "yaw": vyaw, "cx": gx, "cy": gy})
        log(f"validated spot: {c['label']} ({c['zone']}) at ({gx:.0f},{gy:.0f}) z {c['z']:.0f}, "
            f"{w / 100:.0f} x {d / 100:.0f} m, yaw {vyaw:.0f}")
    log(f"validated spots: {len(validated)} (tried {tried} roof planes)")

    picks = []
    for v in validated:
        if len(picks) >= MAX_VENUES:
            break
        if any(math.hypot(v["cx"] - p["cx"], v["cy"] - p["cy"]) < MIN_SEP for p in picks):
            continue
        picks.append(v)

    b = Batch()
    built = 0
    for v in picks:
        c = v["cluster"]
        name = NAMES[built % len(NAMES)]
        x0, x1, y0, y1 = footprint_aabb(v["cx"], v["cy"], v["w"], v["d"], v["yaw"])
        clear.claim(x0, x1, y0, y1, c["z"] + 1, c["z"] + CHECK_H)
        vb = Batch()
        rng = random.Random(SEED + built * 977)
        saved_counts = dict(placed)
        try:
            got = build_venue(vb, v["cx"], v["cy"], c["z"], v["w"], v["d"], v["yaw"], built, name, rng)
        except Exception as e:  # noqa: BLE001
            log(f"venue on {c['label']} failed ({e}); its queued pieces were dropped\n"
                f"{traceback.format_exc()[-1200:]}")
            got = None
        if not got:
            placed.clear()
            placed.update(saved_counts)
            continue
        texts, lights = got
        vb.texts += texts
        vb.lights += lights
        b.merge(vb)
        built += 1
        log(f"venue {built}: '{name}' on {c['label']} roof ({c['zone']}) at "
            f"({v['cx']:.0f},{v['cy']:.0f}) z {c['z']:.0f}, "
            f"{v['w'] / 100:.0f} x {v['d'] / 100:.0f} m, yaw {v['yaw']:.0f}: "
            f"2 round sunken tubs, fire table, 2 loungers, drinks counter, planters, palms, festoon lights")
    if built:
        b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"venues built: {built} (target up to {MAX_VENUES} hot-tub terraces on apartment roofs)")
    log(f"skipped {SKIPPED[0]} roofs/spots that were not clear or not validated; "
        f"clearance skipped {clear.skipped} spot checks")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
