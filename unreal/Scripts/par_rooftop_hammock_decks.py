"""par_rooftop_hammock_decks: rooftop hammock decks on the resort towers (job 878 of the office swarm).

SWARM.md job table, row 878, word for word:
"| 878 | `par_rooftop_hammock_decks` | Rooftop hammock decks on the resort towers: rows of hammocks under shade frames, a smoothie bar, sea views | `prhdx_` | `City/Paradise/RooftopHammocks` |  | open |"

Rules that govern it (SWARM.md, "Passes on 790-834 and paradise layer 9 (838-880, Dec 13)", plus the
hangout/amenity rules they inherit): additions only, your own prefix and folder, `city_clear.Clearance`
before every piece, stand on `clear.ground(x, y)` / the traced roof, skip and log where that finds nothing
usable, invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every
earlier job's pieces. Every RULES.md pass holds. No final pass.

What it builds (prefix prhdx_, folder City/Paradise/RooftopHammocks, meshes and three own materials in
/Game/City/Paradise/RooftopHammocks, everything else existing materials):
- Up to 6 hammock decks, one per resort roof plane, at least 45 m apart centre to centre. Each venue: a
  plank deck on a dark sub-slab with a stone border course (pale composite boards: the no-browns rule wins
  over a timber finish), a glass balustrade round the edge with a gate gap in the west rail, two rows of
  hammocks (white-steel A-frame stands, teal slings sagging between them, rope strops, a head pillow) each
  under its own shade sail on white posts, a smoothie bar along one edge (dark finned counter, stone top,
  bottles on the counter, glass cups, stools where the deck allows, a lit "SMOOTHIE BAR" board on the counter face, a lit invented-name board behind the bar), long planters
  invented-name board behind the bar), long planters with shrubs and palm planter boxes where they fit, festoon poles with
  sagging string-light wires and warm bulbs round the deck, and two shadowless warm point lights. All meshes
  generated here at run time (the city_rooftops.py raw-mesh machinery copied in, nothing imported across
  jobs); no engine primitives.
- Where the roofs are (nothing guessed): a 5 m lattice of downward traces past World Partition HLOD
  stand-ins and hidden actors, over every block of the Lagoon Resort district
  (district_plan.theme_blocks("resort")). A point counts only on a resort roof slab: an rsrx_ actor whose
  label names a roof (htl_roof_deck, bc_house_roof, podium_roof ...) but no dressed top (no pool, bar,
  cabana, rail, mast, hvac, pergola or furniture word), at least 8 m over street datum G, flat against its
  eight neighbours, grouped into connected planes per host actor. The hotel wings' side roofs (rail ring and
  two topiary only) and the beach-club clubhouse roof (bare) validate; the central wing's pool-club roof,
  the villa pergola roofs, the podium roof and the garage garden only validate where a whole deck truly fits
  clear of their pieces, otherwise they are skipped and logged.
- A roof plane another job has already dressed is skipped whole: any hangout, amenity, night-light, paradise
  or city_rooftops piece (their prefixes are read from the Clearance scan) within 4 m of a candidate spot
  rejects it, and the deck's own clearance margin plus the dense support grid keep plant, parapets, rails and
  furniture clear. A spot is searched centre-out and accepted only when a dense trace grid over the whole
  deck plus a ring outside it lands on that one host slab at the one height, and the deck box stands clear.
  The validated box is claimed before anything is built. Everything not validated is skipped and logged.
- Additions only. Destroys only its own prhdx_ actors at the start (re-running is safe). Removes: nothing,
  hides nothing. Instanced: one actor per part across the whole job.

Run in the live editor (PC session only):
    py "Scripts/par_rooftop_hammock_decks.py"
Log: par_rooftop_hammock_decks.txt next to this script.
Model: Muse Spark 1.3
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "prhdx_"
FOLDER = "City/Paradise/RooftopHammocks"
ASSETS = "/Game/City/Paradise/RooftopHammocks"

HOST = "rsrx_"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"            # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset
PALM = "/Game/Exterior/Props/SM_ext_palm"              # on main: unreal/Content/Exterior/Props/SM_ext_palm.uasset
GLASS_EXISTING = "/Game/City/Storefronts/MI/MI_SF_Glass"  # on main, used as rail glass by many jobs

# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
STEP = 500.0             # scan lattice (5 m)
ROOF_MIN = 800.0         # a roof must be at least this far above street datum G (8 m)
FLAT_TOL = 60.0          # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 50.0            # clearance margin round the deck box (the resort roofs already wear a rail)
RING = 60.0              # support-grid ring outside the deck that must also land on the slab
CHECK_H = 380.0          # clearance height over the deck (festoon pole top is deck + 340)
MAX_VENUES = 6
MAX_LIGHTS = 18          # two or three per venue
MIN_SEP = 4500.0         # venues at least 45 m apart centre to centre
SEED = 87813

# an rsrx_ roof slab this job may stand a venue on (never a dressed top or furniture part)
ROOF_WORD = re.compile(r"roof")
ROOF_DENY = ("pool", "bar", "cabana", "lounger", "rail", "mast", "hvac", "grille", "pergola",
             "chair", "table", "sofa", "bed", "umbrella", "slat", "beam", "post", "vent", "pipe",
             "screen", "sign", "light", "glass", "mull", "win", "lamp", "wire", "bulb", "plant",
             "topiary", "palm", "fountain", "counter", "stool", "shelf", "bottle", "deck_",
             "terrace", "cabana", "gazebo", "sofa", "fire", "dj", "stage", "garden", "lounge")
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
    "nl332x_", "nl333x_", "nl334x_", "nl335x_", "nl336x_", "nl337x_", "nl338x_", "nr3lx_",
)
DressedBox = []          # filled in run(): [(box, label)] for those prefixes, from the Clearance scan

# (deck w along x, deck d along y, variant): largest first; the search falls back down the list
SIZES = [(1100.0, 800.0, "full"), (950.0, 700.0, "mid"), (800.0, 600.0, "compact")]
NAMES = ["SWAY DECK", "HAMMOCK & HONEY", "THE SWAY LOFT", "CLOUD SWAY", "DRIFT DECK", "SEA SWAY CLUB"]

L = []
placed = {}
LIGHTS = [0]
SKIPPED = [0]


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, n) + n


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
    "steel": [SF + "MI_SF_Steel", SF + "MI_SF_Bronze"],
    "brass": [SF + "MI_SF_BrassGold", SF + "MI_SF_Bronze"],
    "glass": [GLASS_EXISTING],
    "fabric_white": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "slate": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "bottle": [SF + "MI_SF_Bottle", LX + "M_Lifex_Bronze"],
    "glow": [LX + "M_Lifex_BulbWarm", SF + "MI_SF_AwningCream"],
}
M = {}
MAT_OK = {}
NO_SHADOW_MATS = ("glass", "water", "glow")


def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    """One of this job's own flat PBR materials in ASSETS (deck boards, sail cloth, hammock cloth)."""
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
    M["plank"] = make_mat("M_Prhdx_Deck", (0.55, 0.54, 0.50), 0.72, 0.0)
    M["sail"] = make_mat("M_Prhdx_Sail", (0.88, 0.85, 0.78), 0.90, 0.0)
    M["hammock"] = make_mat("M_Prhdx_Hammock", (0.16, 0.44, 0.46), 0.85, 0.0)
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    MAT_OK["palm"] = unreal.EditorAssetLibrary.does_asset_exist(PALM)
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: planters get soil only")
    if not MAT_OK["palm"]:
        log(f"{PALM} not found: no palms in the planter boxes")
    log(f"materials: {len(M)} loaded ({len(MATS)} existing, 3 own in {ASSETS})")


# ------------------------------------------------------------------ generated meshes (no engine primitives)
# The raw-mesh machinery of city_rooftops.py, copied in (nothing is imported across jobs): every piece is
# a real mesh built once from raw triangles, each carrying one material. Local frame: base at z 0,
# centred on x 0, y 0 unless a builder says otherwise.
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
    """Raw mesh data. Each triangle keeps how it should face: ("away", point) for convex parts, ("out" /
    "in", axis point) for the walls of round parts round a vertical axis, ("dir", vector) for flat faces.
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

    def tube(self, cx, cy, z0, z1, ro, ri, n=24):
        """A hollow round wall: outside, inside, top and bottom rims."""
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
    """The cached SM_Prhdx_<Key> asset for a part key."""
    name = "SM_Prhdx_" + "".join(w.capitalize() for w in key.split("_") if w)
    if name not in MESHES:
        MESHES[name] = mesh_asset(name, md)
    return MESHES[name]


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
                        log(f"  note: ISM usage not flagged on {_m.get_name()}: {e}")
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
    """Plank deck for a w x d venue: pale composite boards (16 cm wide, 1.5 cm gaps, staggered end joints,
    tops z 6) over a dark sub-slab (z 0..2, seen through the gaps), and a stone border course round the
    edge (tops z 7, 1 cm proud of the boards). Placed with its base on the roof slab + 1 cm."""
    sub = MD().box(-w / 2, w / 2, -d / 2, d / 2, 0, 2, 0.5)
    boards = MD()
    bw = 22.0
    x0, x1 = -w / 2 + bw + 2, w / 2 - bw - 2
    y = -d / 2 + bw + 2
    row = 0
    while y + 16.0 <= d / 2 - bw - 1:
        x = x0 - (row % 3) * 70.0
        while x < x1:
            seg_end = min(x + 250.0 + (row % 2) * 50.0, x1)
            if seg_end - max(x, x0) > 30.0:
                boards.box(max(x, x0) + 0.75, seg_end - 0.75, y + 0.75, y + 15.25, 1, 6, 0.3)
            x = seg_end
        y += 17.5
        row += 1
    bord = MD()
    bord.box(-w / 2, w / 2, -d / 2, -d / 2 + bw, 0, 7, 0.5)
    bord.box(-w / 2, w / 2, d / 2 - bw, d / 2, 0, 7, 0.5)
    bord.box(-w / 2, -w / 2 + bw, -d / 2 + bw, d / 2 - bw, 0, 7, 0.5)
    bord.box(w / 2 - bw, w / 2, -d / 2 + bw, d / 2 - bw, 0, 7, 0.5)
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
                glass.box(x0, x1, a[1] - 0.7, a[1] + 0.7, 13, 106, 0.3)
            else:
                y0, y1 = min(a[1], b[1]) + 4, max(a[1], b[1]) - 4
                if y1 - y0 < 4:
                    continue
                shoe.box(a[0] - 4, a[0] + 4, y0, y1, 0, 13, 0.5)
                top_rail.box(a[0] - 4.5, a[0] + 4.5, y0, y1, 106, 113, 0.8)
                glass.box(a[0] - 0.7, a[0] + 0.7, y0, y1, 13, 106, 0.3)
    for gy in (-gw, gw):                                            # gate posts with warm cap lights
        caps.box(-hw - 5, -hw + 5, gy - 5, gy + 5, 112, 120, 0.8)
    tag = f"{int(w)}x{int(d)}"
    return [(f"rail_post{tag}", posts, "black_metal"), (f"rail_glass{tag}", glass, "glass"),
            (f"rail_shoe{tag}", shoe, "black_metal"), (f"rail_top{tag}", top_rail, "steel"),
            (f"rail_cap{tag}", caps, "glow")]


def m_hammock(hl):
    """A hammock along local x, total stand length hl: two white-steel A-frame ends (splayed legs with
    foot bars), rope strops from each apex, and a teal sling sagging between them in seven tilted
    segments with a head pillow at the -x end."""
    steel, cloth, rope, pillow = MD(), MD(), MD(), MD()
    hx = hl / 2.0
    for ex in (-hx, hx):
        steel.bar((ex, -58.0, 2.0), (ex, 0.0, 148.0), 9.0)
        steel.bar((ex, 58.0, 2.0), (ex, 0.0, 148.0), 9.0)
        steel.bar((ex, -70.0, 4.0), (ex, 70.0, 4.0), 8.0)          # ground crossbar tying the leg pair
        steel.box(ex - 6, ex + 6, -6, 6, 140, 156, 1.2)              # apex cap the strops tie to
    fx = hx - 25.0
    for sx in (-1.0, 1.0):
        rope.bar((sx * hx, 0.0, 146.0), (sx * fx, 0.0, 128.0), 3.0)
    nseg = 7
    for i in range(nseg):
        t0, t1 = i / float(nseg), (i + 1) / float(nseg)
        xa, xb = -fx + 2 * fx * t0, -fx + 2 * fx * t1
        za = 62.0 + 66.0 * (2 * t0 - 1.0) ** 2
        zb = 62.0 + 66.0 * (2 * t1 - 1.0) ** 2
        sl = math.hypot(xb - xa, zb - za)
        seg = MD().box(-sl / 2 - 1, sl / 2 + 1, -54, 54, -2.5, 2.5, 0.4)
        cloth.add(seg, off=((xa + xb) / 2.0, 0.0, (za + zb) / 2.0),
                  pitch=math.degrees(math.atan2(zb - za, xb - xa)))
    pt = 0.12                                          # pillow rides the sling near the -x end
    px = -fx + 2 * fx * pt
    pz = 62.0 + 66.0 * (2 * pt - 1.0) ** 2 + 9.0
    pillow.box(px - 22, px + 22, -32, 32, pz - 7, pz + 5, 2.0)
    tag = f"{int(hl)}"
    return [(f"ham_stand{tag}", steel, "steel"), (f"ham_sling{tag}", cloth, "hammock"),
            (f"ham_rope{tag}", rope, "black_metal"), (f"ham_pillow{tag}", pillow, "fabric_white")]


def m_sail(span, depth, hs=230.0, hn=270.0):
    """A shade sail: four white posts (the north pair taller so the panel slopes up to the north) and a
    warm-white cloth panel resting on the post tops, with steel battens under its low and high edges."""
    posts = MD()
    for sx in (-span / 2.0, span / 2.0):
        for sy, h in ((-depth / 2.0, hs), (depth / 2.0, hn)):
            posts.cyl(sx, sy, 0, h, 7, 12)
            posts.cyl(sx, sy, h - 4, h + 4, 10, 12)
    cloth = MD()
    cloth.box(-span / 2 - 20, span / 2 + 20, -depth / 2 - 20, depth / 2 + 20, -3, 3, 0.5)
    sail = MD()
    slope = math.degrees(math.atan2(hn - hs, depth))
    sail.add(cloth, off=(0.0, 0.0, (hn + hs) / 2.0), pitch=slope)
    trim = MD()
    trim.box(-span / 2 - 22, span / 2 + 22, -depth / 2 - 22, -depth / 2 - 16, -9, -3, 0.5)
    trim.box(-span / 2 - 22, span / 2 + 22, depth / 2 + 16, depth / 2 + 22, -9, -3, 0.5)
    trimmer = MD()
    trimmer.add(trim, off=(0.0, 0.0, (hn + hs) / 2.0), pitch=slope)
    tag = f"{int(span)}x{int(depth)}x{int(hs)}x{int(hn)}"
    return [(f"sail_post{tag}", posts, "fabric_white"), (f"sail_cloth{tag}", sail, "sail"),
            (f"sail_trim{tag}", trimmer, "steel")]


def m_counter(ln=400):
    """Smoothie bar counter, length along local x, front (stool side) facing +y: dark finned body, stone top."""
    body = MD()
    body.box(-ln / 2, ln / 2, -32, 32, 0, 104, 2.0)
    body.box(-ln / 2 + 14, ln / 2 - 14, -24, 24, 0, 8, 0.8)          # kick recess
    fins = MD()
    x = -ln / 2 + 20
    while x <= ln / 2 - 20:                                           # vertical fins proud of the front (+y)
        fins.box(x - 3, x + 3, 32, 37, 10, 100, 0.6)
        x += 24.0
    top = MD().box(-ln / 2 - 12, ln / 2 + 12, -44, 44, 104, 112, 1.5)
    return [("counter_body", body, "black_metal"), ("counter_fins", fins, "steel"),
            ("counter_top", top, "stone_light")]


def m_stool():
    """Bar stool; the seat faces local +x (backrest on the -x side). Placed turned to face the counter."""
    metal = MD()
    metal.cyl(0.0, 0.0, 7, 76, 4.5, 16)
    metal.cyl(0.0, 0.0, 0, 7, 24, 24)
    metal.tube(0.0, 0.0, 27, 31, 18, 15.5, 24)
    for a in (0.0, 90.0, 180.0, 270.0):
        r = math.radians(a)
        metal.bar((0.0, 0.0, 29.0), (16 * math.cos(r), 16 * math.sin(r), 29.0), 3.0)
    seat = MD().cyl(0.0, 0.0, 76, 84, 21, 24)
    back = MD()
    back.box(-22, -18, -14, 14, 90, 106, 1.2)
    back.bar((-19.0, -12.0, 84.0), (-20.0, -12.0, 92.0), 3.0)
    back.bar((-19.0, 12.0, 84.0), (-20.0, 12.0, 92.0), 3.0)
    return [("stool_metal", metal, "steel"), ("stool_seat", seat, "slate"), ("stool_back", back, "black_metal")]


def m_bottle():
    prof = [(0.0, 4.2), (20.0, 4.2), (24.0, 3.4), (29.0, 1.5), (32.0, 1.3)]
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), "bottle")]


def m_cup():
    """A small smoothie cup: clear glass tumbler with a pale smoothie inside."""
    glass = MD().tube(0.0, 0.0, 0, 14, 6.5, 5.0, 12)
    glass.disc(0.0, 0.0, 0, 6.5, 12)
    fill = MD().cyl(0.0, 0.0, 1, 10, 4.6, 12)
    return [("cup_glass", glass, "glass"), ("cup_fill", fill, "fabric_white")]


def m_planter_long(ln=240):
    """Long planter, length along x: stone box, coping strips round the rim (butted at the corners), soil."""
    stone = MD().box(-ln / 2, ln / 2, -27, 27, 0, 52, 2.0)
    cope = MD()
    cope.box(-ln / 2 - 3, ln / 2 + 3, -33, -27, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, ln / 2 + 3, 27, 33, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, -ln / 2 + 3, -27, 27, 52, 58, 0.8)
    cope.box(ln / 2 - 3, ln / 2 + 3, -27, 27, 52, 58, 0.8)
    soil = MD().box(-ln / 2 + 4, ln / 2 - 4, -23, 23, 48, 54, 0.5)
    return [("planter_stone", stone, "stone_mid"), ("planter_cope", cope, "stone_light"),
            ("planter_soil", soil, "soil")]


def m_planter_box(s=95):
    stone = MD().box(-s / 2, s / 2, -s / 2, s / 2, 0, 52, 2.0)
    cope = MD()
    cope.box(-s / 2 - 3, s / 2 + 3, -s / 2 - 3, s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, s / 2 + 3, s / 2 - 3, s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, -s / 2 + 3, -s / 2 - 3, s / 2 - 3, 52, 58, 0.8)
    cope.box(s / 2 - 3, s / 2 + 3, -s / 2 - 3, s / 2 - 3, 52, 58, 0.8)
    soil = MD().box(-s / 2 + 5, s / 2 - 5, -s / 2 + 5, s / 2 - 5, 48, 54, 0.5)
    return [("pbox_stone", stone, "stone_mid"), ("pbox_cope", cope, "stone_light"), ("pbox_soil", soil, "soil")]


def m_festoon_pole(h=340.0):
    base = MD().cyl(0.0, 0.0, 0, 6, 16, 16)
    base.cyl(0.0, 0.0, 6, h - 6, 3.6, 12)
    base.cyl(0.0, 0.0, h - 6, h + 6, 6, 12)
    return [("fpole", base, "black_metal")]


def m_bulb():
    bulb = MD().lathe(0.0, 0.0, [(0.0, 1.2), (3.0, 4.4), (7.0, 4.8), (11.0, 2.6), (13.0, 1.2)], 10, top=False)
    return [("bulb", bulb, "glow")]


def m_sign_panel(ln=400):
    """Sign panel, length along local y, faces local +-x; placed at yaw 90 so the face looks +y (north)."""
    return [(f"sign{int(ln)}", MD().box(-3, 3, -ln / 2, ln / 2, -32, 64, 0.8), "dark_stone")]


def m_sign_upright():
    """A slim post rising from the deck to carry the bar sign panel."""
    return [("sign_upright", MD().box(-9, 9, -9, 9, 0, 190, 1.0), "black_metal")]


def m_barboard(bl):
    """The smoothie bar's name board, hung on the counter's front face."""
    return [(f"barboard{int(bl)}", MD().box(-bl / 2 + 40, bl / 2 - 40, -3, 3, 0, 36, 0.8), "dark_stone")]


PARTS = {}


def build_pieces():
    specs = {
        "counter": m_counter(), "stool": m_stool(), "bottle": m_bottle(), "cup": m_cup(),
        "planter_long": m_planter_long(), "planter_box": m_planter_box(),
        "festoon_pole": m_festoon_pole(), "bulb": m_bulb(), "sign_panel": m_sign_panel(400),
        "sign_small": m_sign_panel(300), "sign_upright": m_sign_upright(),
    }
    for piece, parts in specs.items():
        PARTS[piece] = [(k, mesh_of(k, md), mk) for k, md, mk in parts]
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))
    return PARTS


SIZE_PARTS = {}


def size_parts(w, d, variant, lay):
    """Per-size parts (deck, rail, hammocks, the two staggered sails, the bar board) for a w x d venue."""
    key = (w, d, variant)
    if key not in SIZE_PARTS:
        hl = HL_BY_VARIANT[variant]
        if variant == "compact":
            sail_specs = (("sail_lo", 170.0, 300.0, 220.0, 260.0), ("sail_hi", 170.0, 300.0, 300.0, 340.0))
        else:
            span = {"full": 880.0, "mid": 660.0}[variant]
            sail_specs = (("sail_lo", span, 260.0, 220.0, 260.0), ("sail_hi", span, 260.0, 300.0, 340.0))
        out = {}
        parts = [("deck", m_deck(w, d)), ("rail", m_rail(w, d)), ("hammock", m_hammock(hl)),
                 ("barboard", m_barboard(lay["bar_len"]))]
        for skey, sspan, sdepth, hs, hn in sail_specs:
            parts.append((skey, m_sail(sspan, sdepth, hs, hn)))
        for piece, mparts in parts:
            out[piece] = [(k, mesh_of(k, md), mk) for k, md, mk in mparts]
        SIZE_PARTS[key] = out
    return SIZE_PARTS[key]


def place(b, piece, x, y, z, yaw=0.0, s=1.0):
    """Queue every part of a piece at (x, y, z) with the piece's yaw."""
    for key, sm, mk in PARTS[piece]:
        b.mesh(key, sm, M[mk], x, y, z, yaw, s, no_shadow=(mk in NO_SHADOW_MATS))
    count(piece)


def place_parts(b, parts, x, y, z, yaw=0.0):
    for key, sm, mk in parts:
        b.mesh(key, sm, M[mk], x, y, z, yaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("part_group")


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
# base + 6 over the base 1 cm over the slab); furniture stands on the board tops. Every freestanding
# piece's footprint rect carries its z range, and two rects only conflict when they overlap in plan AND
# in height, so the shade sails pass over the planting and the bar board hangs on the counter face.
# A deck where the pieces would crowd or touch at the same height is rejected before any spot search.
# Coordinates below were worked out per tier against the resort roofs (1100x800 clubhouse slabs,
# 1240x990 hotel wing slabs with a rail ring and two topiary) and the validator re-checks every one.
HL_BY_VARIANT = {"full": 320.0, "mid": 320.0, "compact": 300.0}
SAIL_Z = {"lo": (215.0, 280.0), "hi": (295.0, 355.0)}   # mesh z bands of the low / high sails


def _collect():
    rects = []

    def rect(name, lx, hx, ly, hy, z0=0.0, z1=200.0):
        rects.append((name, lx, hx, ly, hy, z0, z1))

    def check(hw, hd):
        for (name, lx, hx, ly, hy, _z0, _z1) in rects:
            if lx < -hw + 26.0 or hx > hw - 26.0 or ly < -hd + 26.0 or hy > hd - 26.0:
                return None, f"{name} leaves the deck"
        for i in range(len(rects)):
            for j in range(i + 1, len(rects)):
                a, b = rects[i], rects[j]
                if a[5] < b[6] and b[5] < a[6] and a[1] < b[2] and b[1] < a[2] \
                        and a[3] < b[4] and b[3] < a[4]:
                    return None, f"{a[0]} overlaps {b[0]}"
        return True, ""

    return rects, rect, check


def _bar_bits(rect, bar_len, bar_cy):
    """Smoothie bar along the south edge: counter rect plus the sign assembly rising just behind it."""
    rect("bar_counter", -bar_len / 2, bar_len / 2, bar_cy - 50.0, bar_cy + 50.0, 0.0, 112.0)
    panel = bar_len - 80.0
    rect("bar_sign", -panel / 2, panel / 2, bar_cy + 61.0, bar_cy + 79.0, 0.0, 260.0)
    return panel


def _row_sails(rect, x0, x1, rows_y):
    """One shade sail per hammock row, the north row flying higher so neighbours never share a height."""
    for ri, ry in enumerate(rows_y):
        z0, z1 = SAIL_Z["hi" if ri else "lo"]
        rect(f"sail{ri}", x0 - 20.0, x1 + 20.0, ry - 150.0, ry + 150.0, z0, z1 + 15.0)
        for sx in (x0, x1):
            for sy in (ry - 130.0, ry + 130.0):
                rect(f"sailpost{ri}_{int(sx)}_{int(sy)}", sx - 9.0, sx + 9.0, sy - 9.0, sy + 9.0,
                     0.0, z1 + 15.0)


def venue_layout(w, d, variant):
    """Local (venue-frame) layout for a w x d deck. Returns (layout dict, "") or (None, reason)."""
    hw, hd = w / 2.0, d / 2.0
    rects, rect, check = _collect()
    hl = HL_BY_VARIANT[variant]
    hammocks, planters, palm_boxes = [], [], []
    if variant == "full":
        # 1100 x 800: bar south with stools, two rows of two hammocks, long planters north, palms east
        bar_len, bar_cy = 480.0, -hd + 110.0
        panel = _bar_bits(rect, bar_len, bar_cy)
        for i, sox in enumerate((-bar_len / 2 + 90.0, 0.0, bar_len / 2 - 90.0)):
            rect(f"stool{i}", sox - 32.0, sox + 32.0, bar_cy + 118.0, bar_cy + 182.0, 0.0, 106.0)
        rows_y, x0, x1 = [-20.0, 170.0], -hw + 130.0, hw - 90.0
        span = x1 - x0
        for ri, ry in enumerate(rows_y):
            for ci, cx in enumerate((x0 + span * 0.25, x0 + span * 0.75)):
                rect(f"ham{ri}x{ci}", cx - hl / 2 - 15.0, cx + hl / 2 + 15.0, ry - 75.0, ry + 75.0,
                     0.0, 160.0)
                hammocks.append((cx, ry))
        _row_sails(rect, x0, x1, rows_y)
        for px in (-180.0, 180.0):
            rect(f"planter_{int(px)}", px - 120.0, px + 120.0, hd - 130.0, hd - 40.0, 0.0, 130.0)
            planters.append((px, hd - 85.0))
        for sx, sy in ((hw - 80.0, hd - 180.0), (hw - 80.0, -(hd - 180.0))):
            rect(f"palmbox_{int(sx)}_{int(sy)}", sx - 48.0, sx + 48.0, sy - 48.0, sy + 48.0, 0.0, 130.0)
            palm_boxes.append((sx, sy))
        cols = None
    elif variant == "mid":
        # 950 x 700: stand-up bar south, two rows of one hammock, palm boxes flanking the bar
        bar_len, bar_cy = 480.0, -hd + 110.0
        panel = _bar_bits(rect, bar_len, bar_cy)
        rows_y, x0, x1 = [0.0, 160.0], -hw + 160.0, hw - 130.0
        for ri, ry in enumerate(rows_y):
            cx = (x0 + x1) / 2.0
            rect(f"ham{ri}", cx - hl / 2 - 15.0, cx + hl / 2 + 15.0, ry - 75.0, ry + 75.0, 0.0, 160.0)
            hammocks.append((cx, ry))
        _row_sails(rect, x0, x1, rows_y)
        for sx in (340.0, -340.0):
            rect(f"palmbox_{int(sx)}", sx - 48.0, sx + 48.0, bar_cy - 48.0, bar_cy + 48.0, 0.0, 130.0)
            palm_boxes.append((sx, bar_cy))
        cols = None
    else:
        # 800 x 600 (compact): stand-up bar south, two columns of one hammock along y, palms east
        bar_len, bar_cy = 380.0, -hd + 110.0
        panel = _bar_bits(rect, bar_len, bar_cy)
        rows_y, x0, x1 = None, None, None
        cols, col_y = [-140.0, 30.0], 50.0
        for ci, cx in enumerate(cols):
            rect(f"hamc{ci}", cx - 75.0, cx + 75.0, col_y - hl / 2 - 15.0, col_y + hl / 2 + 15.0,
                 0.0, 160.0)
            hammocks.append((cx, col_y))
        for ci, cx in enumerate(cols):
            z0, z1 = SAIL_Z["hi" if ci else "lo"]
            rect(f"csail{ci}", cx - 105.0, cx + 105.0, col_y - 170.0, col_y + 170.0, z0, z1 + 15.0)
            for sx in (cx - 85.0, cx + 85.0):
                for sy in (col_y - 150.0, col_y + 150.0):
                    rect(f"csailpost{ci}_{int(sx)}_{int(sy)}", sx - 9.0, sx + 9.0, sy - 9.0, sy + 9.0,
                         0.0, z1 + 15.0)
        for sx, sy in ((290.0, 95.0), (290.0, -85.0)):
            rect(f"palmbox_{int(sx)}_{int(sy)}", sx - 48.0, sx + 48.0, sy - 48.0, sy + 48.0, 0.0, 130.0)
            palm_boxes.append((sx, sy))
    poles = [(-hw + 60.0, -hd + 60.0), (hw - 60.0, -hd + 60.0),
             (hw - 60.0, hd - 60.0), (-hw + 60.0, hd - 60.0)]
    for i, (px, py) in enumerate(poles):
        rect(f"pole{i}", px - 9.0, px + 9.0, py - 9.0, py + 9.0, 0.0, 350.0)
    ok, why = check(hw, hd)
    if not ok:
        return None, why
    return {
        "hl": hl, "bar_len": bar_len, "bar_cy": bar_cy, "stools": variant == "full",
        "sign_panel": panel, "rows_y": rows_y, "row_x0": x0, "row_x1": x1,
        "cols": cols, "col_y": col_y if variant == "compact" else None,
        "hammocks": hammocks, "planters": planters, "palm_boxes": palm_boxes, "poles": poles,
    }, ""


def build_venue(b, cx, cy, zroof, w, d, variant, vyaw, idx, name, rng):
    """Queue one hammock deck's meshes into b and return its (texts, lights), or None when the layout
    is rejected (nothing queued in that case)."""
    lay, why = venue_layout(w, d, variant)
    if lay is None:
        log(f"  venue {idx} layout rejected ({why})")
        SKIPPED[0] += 1
        return None
    zb = zroof + 1.0                       # 1 cm over the slab: no new surface coplanar with it
    zdeck = zb + 6.0                       # board tops; furniture stands here
    sp = size_parts(w, d, variant, lay)
    for key, sm, mk in sp["deck"]:
        b.mesh(key, sm, M[mk], cx, cy, zb, vyaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("deck")
    for key, sm, mk in sp["rail"]:
        b.mesh(key, sm, M[mk], cx, cy, zb + 7.0, vyaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("rail")

    def put(piece, lx, ly, lyaw=0.0, s=1.0, z=None):
        wx, wy = local(cx, cy, vyaw, lx, ly)
        place(b, piece, wx, wy, zdeck if z is None else z, vyaw + lyaw, s)

    def put_parts(piece, parts, lx, ly, lyaw=0.0, z=None):
        wx, wy = local(cx, cy, vyaw, lx, ly)
        place_parts(b, parts, wx, wy, zdeck if z is None else z, vyaw + lyaw)

    # hammocks under their shade sails (the north sail flies higher; columns run along y)
    if lay["cols"] is None:
        for (hx, hy) in lay["hammocks"]:
            put_parts("hammock", sp["hammock"], hx, hy)
            count("hammock")
        for ri, ry in enumerate(lay["rows_y"]):
            put_parts("sail_hi" if ri else "sail_lo", sp["sail_hi" if ri else "sail_lo"],
                       (lay["row_x0"] + lay["row_x1"]) / 2.0, ry)
            count("shade_sail")
    else:
        for ci, (hx, hy) in enumerate(lay["hammocks"]):
            put_parts("hammock", sp["hammock"], hx, hy, 90.0)
            count("hammock")
        for ci, cx in enumerate(lay["cols"]):
            put_parts("sail_hi" if ci else "sail_lo", sp["sail_hi" if ci else "sail_lo"],
                       cx, lay["col_y"])
            count("shade_sail")
    # smoothie bar: counter, bottles and cups on top, stools where the deck allows
    put("counter", 0.0, lay["bar_cy"])
    sm_bottle = PARTS["bottle"][0][1]
    for boff in (-160.0, -80.0, 0.0, 80.0, 160.0):
        if abs(boff) > lay["bar_len"] / 2 - 30.0:
            continue
        wx, wy = local(cx, cy, vyaw, boff, lay["bar_cy"] - 10.0)
        b.mesh("bottle", sm_bottle, M["bottle"], wx, wy, zdeck + 112.0, vyaw, 1.0, no_shadow=True)
        count("bottle")
    sm_cup_glass, sm_cup_fill = PARTS["cup"][0][1], PARTS["cup"][1][1]
    for coff in (-40.0, 0.0, 40.0):
        wx, wy = local(cx, cy, vyaw, coff, lay["bar_cy"] + 15.0)
        b.mesh("cup_glass", sm_cup_glass, M["glass"], wx, wy, zdeck + 112.0, vyaw, 1.0, no_shadow=True)
        b.mesh("cup_fill", sm_cup_fill, M["fabric_white"], wx, wy, zdeck + 112.0, vyaw, 1.0, no_shadow=True)
        count("cup")
    if lay["stools"]:
        for sox in (-lay["bar_len"] / 2 + 90.0, 0.0, lay["bar_len"] / 2 - 90.0):
            put("stool", sox, lay["bar_cy"] + 150.0, -90.0)
    # name board rising behind the bar on two slim uprights, and the bar's own front board
    panel = lay["sign_panel"]
    for sox in (-panel / 2 + 20.0, panel / 2 - 20.0):
        put("sign_upright", sox, lay["bar_cy"] + 70.0)
    put("sign_small" if variant == "compact" else "sign_panel",
        0.0, lay["bar_cy"] + 70.0, 90.0, z=zdeck + 222.0)
    put_parts("barboard", sp["barboard"], 0.0, lay["bar_cy"] + 40.0, 0.0, z=zdeck + 60.0)
    count("venue")
    # planters with shrubs; palms in the planter boxes
    for (px, py) in lay["planters"]:
        put("planter_long", px, py)
        for off in (-70.0, 0.0, 70.0):
            wx, wy = local(cx, cy, vyaw, px + off, py)
            place_shrub(b, wx, wy, zdeck + 54, rng.uniform(0.48, 0.60), rng)
    for (px, py) in lay["palm_boxes"]:
        put("planter_box", px, py)
        wx, wy = local(cx, cy, vyaw, px, py)
        place_palm(b, wx, wy, zdeck + 52, 0.55, rng)
    # festoon poles at the deck corners, wire runs down each side, warm bulbs on the wires
    for (px, py) in lay["poles"]:
        put("festoon_pole", px, py)
    pole_tops = [(px, py, 340.0) for (px, py) in lay["poles"]]   # over the venue base zb
    spans = [(pole_tops[0], pole_tops[3]), (pole_tops[1], pole_tops[2])]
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
        sm = mesh_of(wkey, wires)
        b.mesh(wkey, sm, M["black_metal"], cx, cy, zb, vyaw, 1.0, no_shadow=True)
        count("wire_run")
    texts = []
    tx, ty = local(cx, cy, vyaw, 0.0, lay["bar_cy"] + 76.0)
    texts.append((f"sign{idx}", name, tx, ty, zdeck + 238.0, vyaw + 90.0, 42.0))
    bx, by = local(cx, cy, vyaw, 0.0, lay["bar_cy"] + 44.0)
    texts.append((f"barboard{idx}", "SMOOTHIE BAR", bx, by, zdeck + 78.0, vyaw + 90.0, 20.0))
    lights = []
    for sx in (-w / 2 + 60.0, w / 2 - 60.0):           # hanging lamps under the side wire runs
        lx1, ly1 = local(cx, cy, vyaw, sx, 0.0)
        lights.append((f"side{sx:.0f}_{idx}", lx1, ly1, zdeck + 300.0, 45.0, 950.0, 2700.0))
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
    past World Partition HLOD stand-ins and hidden actors; this job's own pieces are all destroyed at the
    start and only spawned at the end."""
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


def is_roof_candidate(label):
    """A resort roof slab this job may stand a venue on (never a dressed top or furniture part)."""
    if not label.startswith(HOST):
        return False
    core = label[len(HOST):].lower()
    if ROOF_WORD.search(core) is None:
        return False
    return not any(w in core for w in ROOF_DENY)


def scan_rects():
    """[(zone name, (x0, x1, y0, y1))]: every block of the Lagoon Resort district."""
    return [(f"resort:{bl}", OP.block(bl)) for bl in DP.theme_blocks("resort")]


def scan_rect(clear, zone, rect):
    """Flat resort-roof points in one rect, grouped into connected planes (same slab actor, same height)."""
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
        if bw < 700.0 or bh < 500.0:
            continue
        out.append({"label": pts[comp[0]][3], "z": zmed, "bbox": bb, "area": bw * bh, "npts": len(comp),
                    "zone": zone})
    return out


def footprint_aabb(cx, cy, w, d, yaw):
    fw, fd = (d, w) if int(round(yaw / 90.0)) % 2 else (w, d)
    return (cx - fw / 2, cx + fw / 2, cy - fd / 2, cy + fd / 2)


def dressed_near(x0, x1, y0, y1, z):
    """A dressed-roof piece (hang_/amen_/night_/par_/rtopx_) within 4 m of the footprint, or None."""
    for (box, label) in DressedBox:
        if box[0] < x1 + 400.0 and x0 - 400.0 < box[1] and box[2] < y1 + 400.0 and y0 - 400.0 < box[3] \
                and box[4] < z + CHECK_H and z < box[5]:
            return label
    return None


def support_ok(clear, cluster, cx, cy, w, d, yaw):
    """Dense trace grid over the venue plus a ring outside it: every sample must land on this host
    slab at the one height, so parapet tops, plant bases, rails and slab edges also reject."""
    pts = []
    ap = RING
    for i in range(9):
        t = i / 8.0
        pts.append((-w / 2 - ap + (w + 2 * ap) * t, -d / 2 - ap))
        pts.append((-w / 2 - ap + (w + 2 * ap) * t, d / 2 + ap))
        pts.append((-w / 2 - ap, -d / 2 - ap + (d + 2 * ap) * t))
        pts.append((w / 2 + ap, -d / 2 - ap + (d + 2 * ap) * t))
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


def try_spot(clear, cluster, w, d, variant, yaw):
    """Centre-out search inside the traced roof plane for one validated venue spot. Returns (cx, cy)
    or None. The grid is fine (40 cm) because the hotel wing roofs only fit a deck in a narrow band
    clear of their rail rings and topiary; is_clear prefilters cheaply and only the first passes pay
    for the dense support grid."""
    if venue_layout(w, d, variant)[1] != "":
        return None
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
            gy += 40.0
        gx += 40.0
    cands.sort()
    z = cluster["z"]
    checked = 0
    for _dist, gx, gy in cands:
        x0f, x1f, y0f, y1f = footprint_aabb(gx, gy, w, d, yaw)
        if not clear.is_clear(x0f, x1f, y0f, y1f, z + 1, z + CHECK_H, margin=MARGIN):
            continue
        if dressed_near(x0f, x1f, y0f, y1f, z) is not None:
            continue
        checked += 1
        if checked > 25:
            return None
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
    log(f"roof planes: {len(clusters)} flat resort roof slabs at least 8 m over datum; largest:")
    for c in clusters[:25]:
        bb = c["bbox"]
        log(f"  {c['zone']} {c['label']} z {c['z']:.0f}, "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")
    if not clusters:
        log("no flat resort roof slabs in the level: nothing built")
        return

    # layout sanity per size, once: a size whose pieces overlap is never searched for
    layout_ok = {}
    for (w, d, variant) in SIZES:
        _lay, why = venue_layout(w, d, variant)
        layout_ok[(w, d, variant)] = why == ""
        log(f"deck {w:.0f} x {d:.0f} cm ({variant}) layout: {'ok' if why == '' else 'rejected (' + why + ')'}")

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
        for (w, d, variant) in SIZES:
            if not layout_ok[(w, d, variant)]:
                continue
            for vyaw in (0.0, 90.0):
                spot = try_spot(clear, c, w, d, variant, vyaw)
                if spot:
                    found = (w, d, variant, vyaw, spot[0], spot[1])
                    break
            if found:
                break
        if not found:
            log(f"no validated hammock spot on {c['label']} ({c['zone']}, z {c['z']:.0f}): skipped")
            SKIPPED[0] += 1
            continue
        w, d, variant, vyaw, gx, gy = found
        used_labels.add(c["label"])
        validated.append({"cluster": c, "w": w, "d": d, "variant": variant, "yaw": vyaw, "cx": gx, "cy": gy})
        log(f"validated spot: {c['label']} ({c['zone']}) at ({gx:.0f},{gy:.0f}) z {c['z']:.0f}, "
            f"{w / 100:.0f} x {d / 100:.0f} m ({variant}), yaw {vyaw:.0f}")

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
            got = build_venue(vb, v["cx"], v["cy"], c["z"], v["w"], v["d"], v["variant"], v["yaw"], built,
                              name, rng)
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
            f"{v['w'] / 100:.0f} x {v['d'] / 100:.0f} m ({v['variant']}), yaw {v['yaw']:.0f}: "
            f"{len(vb.q)} part groups queued")
    if built:
        b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"venues built: {built} (target up to {MAX_VENUES} hammock decks on resort roofs)")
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
