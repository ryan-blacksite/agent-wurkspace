"""par_cliff_pools: infinity-edge cliff pools on the hills facing the bay (job 592).

SWARM.md job table, row 592, word for word:
"| 592 | `par_cliff_pools` | Infinity-edge cliff pools on the hills facing the bay: a pool whose edge drops
away, a stone deck, loungers, a pool bar, lights in the water | `pcpx_` | `City/Paradise/CliffPools` |  | open |"

SWARM.md, "### More utopia (573-592, Dec 13): add-only", word for word (the part that governs this job):
"Ryan (Dec 13): "Apartments can't be normal apartments... absurd amenities like lagunas/wave pools with beaches
and water parks (that the user can actually go on)... And everything beautiful!" Same rules as 550-569:
additions only, your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing usable. Invented names, no people, no real brands,
no browns on furniture, never Ryan's tower, never inside another job's footprint, clear of every earlier
hangout and paradise job's pieces. ... Every RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang out
like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

Photoreal pass (job 629, `pass_par_cliff_pools`, edits this script in place, same prefix `pcpx_` and folder
`City/Paradise/CliffPools`; the job 592 original is by Muse Ember, this pass by a different AI family): keeps
every placement of job 592 unless plainly wrong, and takes the pieces that would not pass for a photo up close
to the bar. No engine primitives are left: every box and cylinder is now a generated StaticMesh of its real
size in centimetres with chamfered edges (the par_sky_pools.py job 424 recipe, copied into this script --
raw-triangle meshes built once under the job's own asset folder /Game/City/Paradise/CliffPools and instanced
at scale 1, so no thickness is ever stretched by a scale, and a re-run loads them instead of rebuilding). The
only engine shape left is the small Sphere the festoon bulbs are (as in the merged par_cliff_diving pass).
The pool furniture is the real sky-pools kit instead of assembled engine shapes: the SM_Pskx_ chaise lounger
(steel frame deck, mattress, hinged raised back), the SM_Pskx_ parasol (stone base, steel pole, sixteen-panel
canopy), the SM_Pskx_ round side table and the SM_Pskx_ lathed bottle; the underwater floor lights are the
SM_Pskx_ glow puck. Placements moved (logged at the calls): the folded towel now lies on the kit lounger's
mattress (z 39..42), and the towels on the kit side table moved up onto its taller top (z 57..63); the kit
bottle and puck sit on the same counter and floor spots as the cylinders they replace. The frameless glass
balustrades keep their build (steel shoe, 4 cm glass, dark top clamp) on the existing glass material, lit
from within by the underwater lights and the pool's cool light; the real palm, shrub and round planter meshes
of job 592 stay. No browns, no people, invented names unchanged.

What it builds (label prefix pcpx_, folder City/Paradise/CliffPools; generated real-profile meshes, existing
materials and existing real Content meshes only -- this script commits no assets and never saves a level):
up to 4 infinity-edge cliff pools on the far-coast hills facing the bay, each on a level stone podium cut
into the slope:
- a 26 m x 33 m stone deck (ashlar-faced plinth, granite cap course and individual pavers with joints,
  built as strips round the open basin shaft so the water is never buried in a solid slab), a back
  parapet with a gated entrance gap and lit piers, frameless glass rails on the front and side edges;
- a 24 m x 12 m basin with a pale tiled floor, submerged entry steps, a submerged bench ledge, dark wet
  waterline bands, limestone coping on the back and sides, underwater lights (wall lenses and floor
  uplights under the surface, plus a cool point light over the water), a steel ladder, and at the front
  (+lx, downhill) edge no coping at all: the water runs to a frameless glass edge panel with a steel shoe
  and top clamp and a weir channel in the rim, so the pool edge drops away over the slope to the bay;
- a pool bar at the back edge under a pergola whose front posts stand in the water: a two-level counter
  (deck-side top for the bartender, lower slab over the water), three submerged swim-up stools facing it,
  a back bar with three shelves of necked bottles and glow strips, a brass foot rail in the water, an ice
  bucket and glasses;
- three sun loungers facing the view with side tables and an umbrella, round planters with a real palm at
  the front corners and real shrubs at the back and side decks, a planted bed behind the loungers, festoon
  strings across the pool and over the loungers, bollard lights, a lit invented-name sign on the back-bar
  panel, and warm shadowless night lights.

Where (found at run time, nothing guessed in advance): the far-coast hill ring round the bay
(tower_city_bay.coast(): polar arc -44..184 deg), radial spokes every 10 deg from -37 deg at radii
47000/53000/59000/65000 cm, facing the bay and the city (the origin), headings within 26 deg of the
ship-channel heading excluded (the shipping lane, HC 40 deg in city_ocean.py). Those radii sit between
the 44000..62000 cm bands cliff bars (383) and cliff diving (396) used, and the headings are offset from
their 12 deg spokes, so the pools do not land on the earlier hill jobs; city_clear is the real guard in
any case. Every candidate must pass, in order: River Walk keep-out (rw_keepout.py) at centre and all
four footprint corners, outside the port search box (district_plan.PORT_SEARCH grown by 3 km), at least
170 m from a pool already built this run, dry traced ground at every one of 40 footprint samples, ground
falling toward the bay (back-to-front average drop 150..1050 cm, at most 750 cm across any row, at most
1050 cm anywhere under the deck), the front samples at least 200 cm below the level deck, the deck at
least 450 cm over the bay water, and a real cliff drop: ground 12 m past the front rail at least 300 cm
below the deck (or water/no ground) on at least two of three sample lines. The footprint is then checked
with city_clear.Clearance.is_clear and claimed; anything failing a test is skipped and logged.
The whole reach lies inside (or beside) city_clear's bay-water plan rectangles, so the Clearance is made
with allow_water=True (the par_cliff_bars / par_hot_springs precedent: the shore hills are dry land
inside that rectangle). The dry-ground sampling above is the real water guard.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pcpx_, and nothing else.
  It never moves, rotates, rescales, re-materials, hides or deletes anything it did not make. Its
  "Removes" is nothing; it hides nothing. Materials and meshes are all loaded and checked before
  anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for that site
  and claimed afterwards. Repeated parts are instanced (one ISM actor per part, mesh and material).
  Deck heights come from traced ground only (`clear.ground`), never a guessed height; the deck top sits
  20 cm over the highest sampled ground, so its back edge is walkable from the uphill slope.
- Generated mesh assets (SM_Pcpx_*) are created only under the job's own folder
  /Game/City/Paradise/CliffPools at run time and loaded when present; nothing outside that folder is
  written, no level is ever saved, and no asset outside Content is touched.
- Units are centimetres, z is up. No people, no real brands, invented names only, no browns (bark and
  planter soil only, inside planters). Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_cliff_pools.py"
Log: par_cliff_pools.txt next to this script. Safe to re-run: same sites, same pieces.
Model: Qwen4 35B A3B (job 629 photoreal pass; job 592 original by Muse Ember 1.1 Free)
"""
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402 -- import-safe, no Unreal calls
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "pcpx_"
FOLDER = "City/Paradise/CliffPools"

WATER_Z = -3750.0
HC = 40.0                    # ship-channel heading, degrees (city_ocean.py)
BAY_HEADINGS = tuple(float(h) for h in range(-37, 176, 10))
BAY_RADII = (47000.0, 53000.0, 59000.0, 65000.0)
CHANNEL_EXCL = 26.0          # deg around HC excluded (12 deg cut + 10 deg falloff + margin)
PORT_BOX = (DP.PORT_SEARCH[0] - 3000.0, DP.PORT_SEARCH[1] + 3000.0,
            DP.PORT_SEARCH[2] - 3000.0, DP.PORT_SEARCH[3] + 3000.0)
MAXB = 4
MIN_SPACING = 17000.0        # cm between built pool centres

LX0, LX1 = -1500.0, 1100.0   # deck footprint along the view direction (+lx faces the bay)
LYH = 1650.0                 # deck half-width along the shore (ly)
SAMPLE_LX = (-1400.0, -1050.0, -700.0, -350.0, 0.0, 350.0, 700.0, 1050.0)
SAMPLE_LY = (-1500.0, -750.0, 0.0, 750.0, 1500.0)
FOUND_BELOW = 150.0          # plinth starts this far under the lowest sampled ground
DECK_STEP = 20.0             # deck top sits this far over the highest sampled ground
FALL_MIN, FALL_MAX = 150.0, 1050.0
ROW_SPREAD_MAX = 750.0
RANGE_MAX = 1050.0
FRONT_BELOW = 200.0          # front samples at least this far under the deck
MIN_OVER_WATER = 450.0       # deck this far over the bay water surface, at least
CHECK_TOP = 900.0            # claim/check this far over the deck (palms, pergola, festoon)

# Deck strips are built round this hole (the basin walls' outer faces, drawn 1 cm inside them so the
# plinth laps into the walls and no two faces are coplanar).
HOLE_LX0, HOLE_LX1 = -363.0, 849.0
HOLE_LY = 1213.0
FLOOR_TOP = -145.0          # basin floor top, local z (deck top is local 0 in every Frame below)
WATER_BOT, WATER_TOP = -32.0, -24.0

NAMES = ["ALTHEA EDGE", "SELENE POOL", "PETRA MIRROR", "THALASSA EDGE"]

# Existing materials only, first choice first. Every path below was checked under unreal/Content on this
# branch. A key with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "basin": ["/Game/City/Plazas/M_PLZ_White"],
    "wetstone": ["/Game/City/Plazas/M_PLZ_StoneDark"],
    "glass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "black": ["/Game/City/Storefronts/M_SF_Black"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "teal": ["/Game/City/StreetLife/M_Lifex_AwningTeal", "/Game/City/StreetLife/M_Lifex_UmbSage"],
    "water": ["/Game/City/Plazas/M_PLZ_Water"],
    "coollight": ["/Game/City/Signage/M_SGN_GlowCool", "/Game/City/Signage/M_SGN_GlowWhite"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"                      # ~1 m strap-leaf shrub, pivot at the soil
ROUND_PLANTER = "/Game/City/StreetLife/SM_Lifex_RoundPlanter"    # foot z 0, rim top z 50, r 61 at scale 1
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Real kit meshes reused from the sky-pools prop kit (par_sky_pools, job 424's photoreal pass): the pool
# furniture is the kit's real lathed and chamfered profiles instead of assembled engine shapes. Every path
# was checked under unreal/Content on this branch; a missing one stops the run before anything is destroyed.
KITS = {
    "lounge_frame": "/Game/City/Paradise/SkyPools/SM_Pskx_LoungeFrame",
    "lounge_fabric": "/Game/City/Paradise/SkyPools/SM_Pskx_LoungeFabric",
    "umb_base": "/Game/City/Paradise/SkyPools/SM_Pskx_UmbBase",
    "umb_pole": "/Game/City/Paradise/SkyPools/SM_Pskx_UmbPole",
    "umb_canopy": "/Game/City/Paradise/SkyPools/SM_Pskx_UmbCanopy",
    "stable_top": "/Game/City/Paradise/SkyPools/SM_Pskx_StableTop",
    "stable_stem": "/Game/City/Paradise/SkyPools/SM_Pskx_StableStem",
    "bottle": "/Game/City/Paradise/SkyPools/SM_Pskx_Bottle",
    "puck": "/Game/City/Paradise/SkyPools/SM_Pskx_Puck",
}

M = {}
LOG = []
COUNT = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

# The job's own asset folder: the generated SM_Pcpx_ meshes live here and nowhere else.
ASSETS = "/Game/City/Paradise/CliffPools"

CYL = "/Engine/BasicShapes/Cylinder"    # fallback for the (unused here) elliptical cylinders only
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials and meshes only; anything with no loadable path stops the run before any destroy."""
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
    for path in (PALM, SHRUB, ROUND_PLANTER, TEXT_MAT) + tuple(KITS.values()):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required asset missing: {path}")
    log(f"materials: {len(M)} existing assets loaded, none created; palm, shrub, planter, {len(KITS)} kit "
        f"meshes and text material present")


# ------------------------------------------------------------------ generated meshes (photoreal pass, job 629)
# Real profile meshes instead of engine primitives: every box and cylinder the script places becomes a
# generated StaticMesh of its real size in centimetres with chamfered edges, built once from raw triangles
# (the par_sky_pools.py job 424 recipe, copied here -- nothing is imported across jobs) and instanced at
# scale 1, so no thickness is stretched by a scale. Assets go under the job's own folder and are loaded
# when present, so a re-run does not rebuild them.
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


def oriented(md):
    """Every triangle of md as (a, b, c) with cross(b - a, c - a) pointing the way its facing rule says."""
    out = []
    for a, b, c, (mode, ref) in md.t:
        pa, pb, pc = md.v[a], md.v[b], md.v[c]
        n = _cross(_sub(pb, pa), _sub(pc, pa))
        cen = ((pa[0] + pb[0]) / 3.0, (pa[1] + pb[1]) / 3.0, (pa[2] + pb[2]) / 3.0)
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
GEN = {}


def mesh_asset(name, md):
    """A static mesh asset ASSETS/name from an MD (par_sky_pools' recipe with MD's facing rule)."""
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


def gen_box(sx, sy, sz):
    """Asset path of a chamfered box mesh of exactly sx x sy x sz cm, centred, built once per size."""
    key = ("b", round(sx, 1), round(sy, 1), round(sz, 1))
    if key in GEN:
        return GEN[key]
    e = min(0.8, min(sx, sy, sz) / 4.0)
    md = MD().box(-sx / 2.0, sx / 2.0, -sy / 2.0, sy / 2.0, -sz / 2.0, sz / 2.0, e)
    name = "SM_Pcpx_B%d_%d_%d" % (round(sx * 10), round(sy * 10), round(sz * 10))
    mesh_asset(name, md)
    GEN[key] = f"{ASSETS}/{name}"
    return GEN[key]


def gen_cyl(r, length):
    """Asset path of a lathed cylinder mesh of radius r and length cm along local z, centred."""
    key = ("c", round(r, 1), round(length, 1))
    if key in GEN:
        return GEN[key]
    n = 24 if r >= 4.0 else 16
    md = MD().cyl(0.0, 0.0, -length / 2.0, length / 2.0, r, n, top=True, bottom=True)
    name = "SM_Pcpx_C%d_%d" % (round(r * 10), round(length * 10))
    mesh_asset(name, md)
    GEN[key] = f"{ASSETS}/{name}"
    return GEN[key]


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pcpx_ actor to clean up next run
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
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged, or it warns
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "water", "bulb", "cool", "glass", "warm")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        """A box of real size: a generated chamfered mesh of exactly sx x sy x sz cm at scale 1 (job 629 --
        no engine cube, no stretched thickness)."""
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, gen_box(sx, sy, sz), mk, xform(x, y, z, yaw, pitch, roll, 1.0, 1.0, 1.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn: a generated lathed mesh
        at scale 1 (job 629). An ellipse (ry != r) keeps the engine cylinder, scaled in plan only."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        if abs(ry - r) < 0.05:
            self._put(label, gen_cyl(r, length), mk, xform(x, y, z, yaw, pitch, roll, 1.0, 1.0, 1.0))
        else:
            self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            ism_actor(f"{label}_{(mk or 'own')}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk is not None else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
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
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small point light, no shadows (Map Check: no shadows a light doesn't need)."""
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
    """A local offset (lx forward toward the bay, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (toward the bay), ly left, local z from the deck top (oz)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def mesh(self, label, mesh, mk, lx, ly, z, sx=1.0, sy=1.0, sz=1.0, yaw=0.0, pitch=0.0, roll=0.0):
        """One instance of a real mesh at (lx, ly, z local); the mesh's own pivot applies."""
        x, y = self.world(lx, ly)
        self.b._put(label, mesh, mk, xform(x, y, self.oz + z, self.yaw + yaw, pitch, roll, sx, sy, sz))

    def palm(self, label, lx, ly, z, s=0.85, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b._put(label, PALM, None, xform(x, y, self.oz + z, self.yaw + yaw, 0.0, 0.0, s, s, s))
        bump("palms")

    def shrub(self, label, lx, ly, z, s=0.9):
        """One real SM_ext_shrub at the soil; yaw is deterministic per spot."""
        yaw = float((int(lx * 7) + int(ly * 13)) % 360)
        self.mesh(label, SHRUB, None, lx, ly, z, s, s, s, yaw=yaw)
        bump("shrubs")

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ site search
def ang_diff(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def bay_candidates():
    """(x, y, yaw, label) on the far-coast hill ring. yaw faces the bay and the city (the origin)."""
    out = []
    for r in BAY_RADII:
        for h in BAY_HEADINGS:
            if ang_diff(h, HC) < CHANNEL_EXCL:
                continue    # the shipping lane and the channel coves
            a = math.radians(h)
            x, y = r * math.cos(a), r * math.sin(a)
            yaw = math.degrees(math.atan2(-y, -x))
            out.append((x, y, yaw, f"bay head{h:+.0f} r{r:.0f}"))
    return out


def dry(z):
    return z is not None and z > WATER_Z + 60.0


def evaluate(clear, cand, centres):
    """Full site test for one candidate. Returns a plan dict, or None (the skip reason is logged)."""
    x, y, yaw, label = cand
    corners = [rel(x, y, yaw, lx, ly) for lx in (LX0, LX1) for ly in (-LYH, LYH)]
    for (cx, cy) in [(x, y)] + corners:
        if RWK.rw_keepout(cx, cy):
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the River Walk keep-out")
            return None
        if PORT_BOX[0] <= cx <= PORT_BOX[1] and PORT_BOX[2] <= cy <= PORT_BOX[3]:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the port search box")
            return None
    for (bx, by) in centres:
        if math.hypot(x - bx, y - by) < MIN_SPACING:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): within {MIN_SPACING:.0f} cm of a cliff pool already built this run")
            return None
    zc = clear.ground(x, y)
    if not dry(zc):
        log(f"skip {label} at ({x:.0f}, {y:.0f}): centre ground {zc} is water or no ground")
        return None
    samples = {}
    misses = 0
    for lx in SAMPLE_LX:
        for ly in SAMPLE_LY:
            sx, sy = rel(x, y, yaw, lx, ly)
            z = clear.ground(sx, sy)
            samples[(lx, ly)] = z
            if not dry(z):
                misses += 1
    if misses:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): {misses}/{len(SAMPLE_LX) * len(SAMPLE_LY)} samples water or no ground")
        return None
    all_z = list(samples.values())
    deck = max(all_z) + DECK_STEP
    back_z = [samples[(lx, ly)] for lx in SAMPLE_LX[:3] for ly in SAMPLE_LY]
    front_z = [samples[(lx, ly)] for lx in SAMPLE_LX[-3:] for ly in SAMPLE_LY]
    fall = (sum(back_z) / len(back_z)) - (sum(front_z) / len(front_z))
    if not FALL_MIN <= fall <= FALL_MAX:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): back-to-front ground fall {fall:.0f} cm is not a bay-facing slope")
        return None
    spread = max(all_z) - min(all_z)
    if spread > RANGE_MAX:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground varies {spread:.0f} cm under the deck, too uneven for one level podium")
        return None
    row_spread = 0.0
    for lx in SAMPLE_LX:
        row = [samples[(lx, ly)] for ly in SAMPLE_LY]
        row_spread = max(row_spread, max(row) - min(row))
    if row_spread > ROW_SPREAD_MAX:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground varies {row_spread:.0f} cm across a row, the deck would twist into the hill")
        return None
    front_avg = sum(front_z) / len(front_z)
    if front_avg > deck - FRONT_BELOW:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): front ground only {deck - front_avg:.0f} cm under the deck, no cliff edge")
        return None
    if deck - WATER_Z < MIN_OVER_WATER:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): deck only {deck - WATER_Z:.0f} cm over the water, not a cliff pool")
        return None
    drops = 0
    for ly in (-1000.0, 0.0, 1000.0):
        sx, sy = rel(x, y, yaw, LX1 + 1200.0, ly)
        z = clear.ground(sx, sy)
        if z is None or z <= WATER_Z + 120.0 or z <= deck - 300.0:
            drops += 1
    if drops < 2:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): no cliff drop past the front rail ({drops}/3 lines fall away)")
        return None
    return {"x": x, "y": y, "yaw": yaw, "label": label, "deck": deck,
            "zlo": min(all_z) - FOUND_BELOW, "fall": fall, "spread": spread, "drops": drops}


# ------------------------------------------------------------------ small parts (local z from the deck top)
def deck_strips(ov):
    """The four deck strips (lx0, lx1, ly0, ly1) round the basin hole; ov grows the outer edge for a
    proud cap course and shrinks the hole by the same amount."""
    x0, x1, y0, y1 = LX0 - ov, LX1 + ov, -LYH - ov, LYH + ov
    h0, h1, hy = HOLE_LX0 + ov, HOLE_LX1 - ov, HOLE_LY - ov
    return [(x0, h0, y0, y1), (h1, x1, y0, y1), (h0, h1, hy, y1), (h0, h1, y0, -hy)]


def ashlar_face(f, tag, axis, fixed, direction, a0, a1, z0, z1):
    """Ashlar stone facing on a plinth face: coursed blocks (62 cm courses, ~168 cm long, joints
    showing the plinth behind) lapped 2 cm into the face and proud 3 cm of it, so the podium reads
    as built stonework up close instead of one stretched box face. axis 'x' is the front face
    (plane lx=fixed, running along ly); axis 'y' is a side face (plane ly=fixed, running along lx).
    direction is the outward sign. Returns the block count."""
    n = 0
    row = 0
    z = z0
    while z < z1 - 20.0:
        top = min(z + 62.0, z1)
        bh = min(58.0, top - z - 4.0)
        if bh >= 20.0:
            off = (row % 3) * 56.0
            a = a0 - off
            while a < a1:
                b = min(a + 168.0, a1)
                if b - a >= 36.0:
                    ac = (a + b) / 2.0
                    if axis == "x":
                        f.box(f"{tag}_ashlar", "stonelight", fixed + direction * 0.5, ac, z + 2.0, z + 2.0 + bh,
                              5.0, b - a - 3.0)
                    else:
                        f.box(f"{tag}_ashlar", "stonelight", ac, fixed + direction * 0.5, z + 2.0, z + 2.0 + bh,
                              b - a - 3.0, 5.0)
                    n += 1
                a += 168.0
        z = top
        row += 1
    return n


def build_shell(f, tag, plan):
    """Plinth, granite cap course and pavers round the open basin; back parapet and glass rails."""
    zlo_local = plan["zlo"] - plan["deck"]
    for (sx0, sx1, sy0, sy1) in deck_strips(0.0):
        f.box(f"{tag}_plinth", "stone", (sx0 + sx1) / 2.0, (sy0 + sy1) / 2.0, zlo_local, -30.0, sx1 - sx0, sy1 - sy0)
    for (sx0, sx1, sy0, sy1) in deck_strips(4.0):
        f.box(f"{tag}_cap", "granite", (sx0 + sx1) / 2.0, (sy0 + sy1) / 2.0, -30.0, -5.0, sx1 - sx0, sy1 - sy0)
    n_ash = ashlar_face(f, tag + "_ashf", "x", LX1, 1.0, -LYH, LYH, zlo_local, -30.0)
    for s in (1.0, -1.0):
        n_ash += ashlar_face(f, tag + "_ashs", "y", s * LYH, s, LX0, LX1, zlo_local, -30.0)
    bump("ashlar blocks", n_ash)
    for (sx0, sx1, sy0, sy1) in deck_strips(0.0):
        nx = max(1, int(round((sx1 - sx0) / 112.0)))
        ny = max(1, int(round((sy1 - sy0) / 112.0)))
        for i in range(nx):
            for j in range(ny):
                f.boxc(f"{tag}_paver", "stonelight", sx0 + (i + 0.5) * (sx1 - sx0) / nx,
                       sy0 + (j + 0.5) * (sy1 - sy0) / ny, -2.5,
                       (sx1 - sx0) / nx - 2.0, (sy1 - sy0) / ny - 2.0, 5.0)
    # Back parapet with a 500 cm gate gap, stone wall, limestone cap, lit piers flanking the gate.
    for s in (1.0, -1.0):
        ly0, ly1 = (250.0, LYH) if s > 0 else (-LYH, -250.0)
        f.box(f"{tag}_par_back", "stone", LX0 + 12.0, (ly0 + ly1) / 2.0, 0.0, 55.0, 24.0, ly1 - ly0)
        f.box(f"{tag}_parcap_back", "limestone", LX0 + 12.0, (ly0 + ly1) / 2.0, 55.0, 63.0, 32.0, ly1 - ly0)
        f.box(f"{tag}_pier", "stone", LX0 + 24.0, s * 280.0, 0.0, 190.0, 48.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", LX0 + 24.0, s * 280.0, 190.0, 200.0, 52.0, 64.0)
    # Glass rails: front edge full width, both sides back to the parapet (corners butt edge to edge).
    glass_rail_y(f, tag + "_rail_front", LX1 - 14.0, -LYH + 16.0, LYH - 16.0)
    for s in (1.0, -1.0):
        glass_rail_x(f, f"{tag}_rail_side", LX0 + 24.0, LX1 - 18.0, s * (LYH - 14.0))


def glass_rail_x(f, tag, lx0, lx1, ly, step=200.0):
    """Frameless glass balustrade along local x at ly: steel shoe, glass panel, dark posts, top clamp."""
    n = max(1, int(round((lx1 - lx0) / step)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, 0.0, 108.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", (lx0 + lx1) / 2.0, ly, 0.0, 12.0, abs(lx1 - lx0), 10.0)
    f.box(f"{tag}_glass", "glass", (lx0 + lx1) / 2.0, ly, 12.0, 105.0, abs(lx1 - lx0), 4.0)
    f.box(f"{tag}_clamp", "blackmetal", (lx0 + lx1) / 2.0, ly, 105.0, 112.0, abs(lx1 - lx0), 12.0)


def glass_rail_y(f, tag, lx, ly0, ly1, step=200.0):
    """Frameless glass balustrade along local y at lx."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, 0.0, 108.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, 0.0, 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_glass", "glass", lx, (ly0 + ly1) / 2.0, 12.0, 105.0, 4.0, abs(ly1 - ly0))
    f.box(f"{tag}_clamp", "blackmetal", lx, (ly0 + ly1) / 2.0, 105.0, 112.0, 12.0, abs(ly1 - ly0))


def build_basin(f, tag):
    """The open basin: tiled floor and walls, water slab, wet bands, coping on three sides, the glass
    infinity edge at the front, entry steps, bench ledge, ladder, underwater lights."""
    # Floor (spans under the walls to their outer faces) and walls, butted at the corners.
    f.box(f"{tag}_basin_floor", "basin", 243.0, 0.0, FLOOR_TOP - 25.0, FLOOR_TOP, 1214.0, 2428.0)
    f.box(f"{tag}_basin_wall_bk", "basin", -357.0, 0.0, FLOOR_TOP - 25.0, -2.0, 14.0, 2428.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_basin_wall_sd", "basin", 246.0, s * 1207.0, FLOOR_TOP - 25.0, -2.0, 1192.0, 14.0)
    # Water: a slab at the surface over the light floor, the city pools' way, so the floor, steps and
    # underwater lights read through it.
    f.box(f"{tag}_pool_water", "water", 246.0, 0.0, WATER_BOT, WATER_TOP, 1192.0, 2400.0)
    # Dark wet bands just proud of the inside faces, crossing the waterline.
    f.box(f"{tag}_wet_bk", "wetstone", -350.0, 0.0, -28.0, -12.0, 2.0, 2400.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_wet_sd", "wetstone", 246.0, s * 1200.0, -28.0, -12.0, 1192.0, 2.0)
    # Infinity edge (+lx front): frameless glass panel in place of the front wall, steel shoe at the
    # waterline and a top clamp, then weir slots in the rim deck behind it. No coping on this side.
    f.box(f"{tag}_inf_glass", "glass", 846.0, 0.0, FLOOR_TOP - 25.0, -8.0, 8.0, 2400.0)
    f.box(f"{tag}_inf_shoe", "steel", 846.0, 0.0, -34.0, -22.0, 16.0, 2400.0)
    f.box(f"{tag}_inf_clamp", "steel", 846.0, 0.0, -12.0, -8.0, 16.0, 2400.0)
    for i in range(6):
        f.box(f"{tag}_weir_slot", "darkstone", 900.0, -1000.0 + i * 400.0, -2.0, 1.0, 28.0, 300.0)
    # Coping on the back and sides, butted at the corners, 6 cm proud of the pavers.
    f.box(f"{tag}_coping_bk", "limestone", -375.0, 0.0, -2.0, 6.0, 80.0, 2530.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_coping_sd", "limestone", 253.5, s * 1205.0, -2.0, 6.0, 1177.0, 80.0)
    # Submerged entry steps at the back wall, treads stepping down into the water off the back deck.
    for k, top in enumerate((-18.0, -52.0, -86.0, -120.0)):
        f.box(f"{tag}_pool_step", "basin", -333.0 + k * 36.0, 0.0, FLOOR_TOP, top, 36.0, 600.0)
    # Submerged bench ledge along the back wall, right of the steps.
    f.box(f"{tag}_pool_ledge", "basin", -245.0, 800.0, FLOOR_TOP, -50.0, 210.0, 700.0)
    # Underwater lights: steel-rimmed lenses on the back and side walls under the surface, floor uplights.
    # The back-wall lenses sit beside the entry steps (ly -300..300) and clear of the bench ledge
    # (ly 450..1150), which would otherwise bury them.
    for ly in (-1050.0, -600.0, -350.0, 350.0):
        f.box(f"{tag}_uw_rim", "steel", -350.0, ly, -72.0, -60.0, 6.0, 36.0)
        f.box(f"{tag}_uw_lens", "coollight", -349.0, ly, -69.0, -63.0, 8.0, 28.0)
    for s in (1.0, -1.0):
        for lx in (-100.0, 300.0, 650.0):
            f.box(f"{tag}_uw_rim", "steel", lx, s * 1200.0, -72.0, -60.0, 36.0, 6.0)
            f.box(f"{tag}_uw_lens", "coollight", lx, s * 1199.0, -69.0, -63.0, 28.0, 8.0)
    # Photoreal pass (job 629): the floor uplights are the real SM_Pskx_ glow puck (lathed rim) instead
    # of a 2 cm engine cylinder; same spots on the basin floor.
    for lx in (0.0, 400.0):
        for ly in (-800.0, 0.0, 800.0):
            f.mesh(f"{tag}_uw_floor", KITS["puck"], "coollight", lx, ly, FLOOR_TOP)
    bump("underwater lights", 4 + 6 + 6)
    # Steel ladder on the +ly side wall near the front: rails out of the water, rungs, grab rails over
    # the coping down to footed posts on the side deck.
    for lx in (560.0, 640.0):
        f.cyl(f"{tag}_ladder_rail", "steel", lx, 1172.0, FLOOR_TOP - 1.0, 78.0, 2.6)
        f.rod(f"{tag}_ladder_grab", "steel", lx, 1213.0, 78.0, 86.0, 2.6, roll=90.0)
        f.cyl(f"{tag}_ladder_post", "steel", lx, 1256.0, 0.0, 78.0, 2.6)
        f.cyl(f"{tag}_ladder_foot", "steel", lx, 1256.0, 0.0, 3.0, 8.0)
    for z in (-110.0, -75.0, -40.0):
        f.rod(f"{tag}_ladder_rung", "steel", 600.0, 1172.0, z, 80.0, 2.0, pitch=90.0)
    bump("basins")


def pergola(f, tag, cx, cy, d, post_tops):
    """Posts (z0..z1 pairs per corner, in corner order), perimeter beams and open slats.
    post_tops: four (lx, ly, z0, z1) corner posts; the beams sit at their tops (280)."""
    for (lx, ly, z0, z1) in post_tops:
        f.box(f"{tag}_post", "blackmetal", lx, ly, z0, z1, 14.0, 14.0)
    # Front (+lx) and back beams along ly; side beams butt between their inner faces.
    f.box(f"{tag}_beam_f", "blackmetal", post_tops[2][0], cy, 280.0, 296.0, 16.0, d + 16.0)
    f.box(f"{tag}_beam_b", "blackmetal", post_tops[0][0], cy, 280.0, 296.0, 16.0, d + 16.0)
    side_len = abs(post_tops[2][0] - post_tops[0][0]) - 16.0
    for sy in (-1.0, 1.0):
        f.box(f"{tag}_beam_s", "blackmetal", cx, cy + sy * d / 2.0, 280.0, 296.0, side_len, 16.0)
    x = post_tops[0][0]
    while x <= post_tops[2][0] + 1.0:
        f.box(f"{tag}_slat", "darkmetal", x + 4.5, cy, 296.0, 304.0, 9.0, d + 16.0)
        x += 42.0
    f.box(f"{tag}_strip", "bulb", post_tops[2][0], cy, 273.0, 280.0, 6.0, d - 90.0)


def build_bar(f, tag):
    """The pool bar at the back edge: pergola (front posts in the water), two-level counter, submerged
    swim-up stools and foot rail, back bar with bottle shelves. The lit name sits on the back panel."""
    # Pergola over the bar: back posts on the deck, front posts standing in the basin.
    cy = -750.0
    pergola(f, tag + "_barpg", -645.0, cy, 740.0, [
        (-1120.0, -1120.0, 0.0, 280.0), (-1120.0, -380.0, 0.0, 280.0),
        (-170.0, -1120.0, FLOOR_TOP, 280.0), (-170.0, -380.0, FLOOR_TOP, 280.0)])
    # Deck-side counter cabinet and its high top; the bartender works between this and the back bar.
    f.box(f"{tag}_bar_cab", "blackmetal", -570.0, cy, 0.0, 98.0, 140.0, 600.0)
    f.box(f"{tag}_bar_cabpanel", "stonelight", -505.0, cy, 12.0, 86.0, 14.0, 540.0)
    f.box(f"{tag}_bar_top", "stonelight", -550.0, cy, 98.0, 106.0, 260.0, 660.0)
    # Step panel down to the low pool-side slab, which runs over the coping into the water on steel posts.
    f.box(f"{tag}_bar_step", "stone", -424.0, cy, 32.0, 98.0, 8.0, 540.0)
    f.box(f"{tag}_bar_sup", "blackmetal", -460.0, cy, 0.0, 32.0, 80.0, 540.0)
    for ly in (-980.0, -520.0):
        f.cyl(f"{tag}_bar_post", "steel", -260.0, ly, FLOOR_TOP, 24.0, 6.0)
    f.box(f"{tag}_bar_ptop", "stonelight", -325.0, cy, 24.0, 32.0, 210.0, 540.0)
    f.box(f"{tag}_bar_pstrip", "bulb", -226.0, cy, 22.0, 28.0, 6.0, 460.0)
    # Foot rail in the water on the swimmer side, tied back to the counter posts.
    f.rod(f"{tag}_footrail", "brass", -190.0, cy, -70.0, 540.0, 3.0, roll=90.0)
    for ly in (-980.0, -520.0):
        f.rod(f"{tag}_footrail_arm", "brass", -225.0, ly, -70.0, 80.0, 2.2, pitch=90.0)
    # Submerged swim-up stools facing the counter (-lx): base disc on the floor, post, foot disc, seat.
    for ly in (-900.0, -750.0, -600.0):
        f.cyl(f"{tag}_swim_base", "steel", -140.0, ly, FLOOR_TOP, FLOOR_TOP + 7.0, 18.0)
        f.cyl(f"{tag}_swim_post", "steel", -140.0, ly, FLOOR_TOP + 7.0, -38.0, 4.0)
        f.cyl(f"{tag}_swim_foot", "steel", -140.0, ly, -92.0, -88.0, 22.0)
        f.cyl(f"{tag}_swim_seat", "navy", -140.0, ly, -38.0, -30.0, 26.0)
    bump("swim-up stools", 3)
    # Drinks on the counters: bottles at the back of the high top, ice bucket and glasses on the pool slab.
    # Photoreal pass (job 629): the real SM_Pskx_ lathed bottle (body and neck in one mesh, 32 cm) instead
    # of a body cylinder plus a neck cylinder; same spots, base on the counter top at z 106.
    for ly in (-950.0, -800.0, -650.0):
        f.mesh(f"{tag}_ctop_bottle", KITS["bottle"], "bottle", -640.0, ly, 106.0)
    f.cyl(f"{tag}_ice_bucket", "steel", -300.0, -950.0, 32.0, 52.0, 16.0)
    f.cyl(f"{tag}_ice_rim", "steel", -300.0, -950.0, 48.0, 54.0, 17.5)
    for ly in (-560.0, -510.0):
        f.cyl(f"{tag}_drink", "warm", -300.0, ly, 32.0, 42.0, 4.0)
    # Back bar: dark panel on pilasters, three shelves with necked bottles, glow strips under the shelves.
    f.box(f"{tag}_bb_panel", "darkstone", -1100.0, cy, 0.0, 275.0, 8.0, 660.0)
    for ly in (-1060.0, -440.0):
        f.box(f"{tag}_bb_pilaster", "blackmetal", -1098.0, ly, 0.0, 275.0, 12.0, 12.0)
    for z in (60.0, 110.0, 160.0):
        f.box(f"{tag}_bb_shelf", "stonelight", -1076.0, cy, z, z + 5.0, 40.0, 560.0)
        f.box(f"{tag}_bb_strip", "bulb", -1059.0, cy, z - 6.0, z, 4.0, 500.0)
        for j in range(9):
            ly = -980.0 + j * 57.5
            # Photoreal pass (job 629): the real SM_Pskx_ lathed bottle instead of body + neck cylinders;
            # 32 cm tall, so it clears the next shelf (50 cm above) as the old pair did.
            f.mesh(f"{tag}_bb_bottle", KITS["bottle"], "bottle", -1076.0, ly, z + 5.0)
    f.box(f"{tag}_bb_topglow", "glow", -1096.0, cy, 262.0, 268.0, 4.0, 560.0)
    bump("pool bars")


def lounger(f, tag, lx, ly, ztop, yaw=0.0, mk="cream"):
    """A sun lounger facing local +x turned yaw. Photoreal pass (job 629): the real SM_Pskx_ chaise --
    a frame deck on four legs, a mattress, and a backrest hinged on the mattress that rises toward the
    head end (-x) -- instead of the old assembled engine boxes with a floating pitched back. Same spot;
    the kit footprint is 184 x 64 cm (was 190 x 70). The folded towel moves onto the kit mattress
    (top z 39, was 38): it now lies at z 39..42 toward the foot end."""
    f.mesh(f"{tag}_frame", KITS["lounge_frame"], "steel", lx, ly, ztop, yaw=yaw)
    f.mesh(f"{tag}_fabric", KITS["lounge_fabric"], mk, lx, ly, ztop, yaw=yaw)
    g = f.sub(lx, ly, yaw, ztop)
    g.box(f"{tag}_towel", "teal", 40.0, 0.0, 39.0, 42.0, 70.0, 50.0)
    bump("loungers")


def side_table(f, tag, lx, ly, ztop):
    """A round side table. Photoreal pass (job 629): the real SM_Pskx_ table -- stone top on a dark stem
    and base -- instead of three stacked engine cylinders. Same spot; the kit top is r 30 at z 52..57
    (was r 22 at 42..46), so anything standing on it moves up with the top."""
    f.mesh(f"{tag}_stem", KITS["stable_stem"], "blackmetal", lx, ly, ztop)
    f.mesh(f"{tag}_top", KITS["stable_top"], "stonelight", lx, ly, ztop)
    bump("side tables")


def umbrella(f, tag, lx, ly, ztop, mk):
    """A round poolside umbrella. Photoreal pass (job 629): the real SM_Pskx_ parasol -- stone base,
    steel pole and a lathed sixteen-panel canopy with its finial -- instead of eight flat engine panels
    meeting a cylinder hub. Same spot; the kit canopy reaches r 176 at z 230..260 (the old panels
    reached ~160 at z ~232) and the pole runs to z 240."""
    f.mesh(f"{tag}_base", KITS["umb_base"], "black", lx, ly, ztop)
    f.mesh(f"{tag}_pole", KITS["umb_pole"], "steel", lx, ly, ztop)
    f.mesh(f"{tag}_canopy", KITS["umb_canopy"], mk, lx, ly, ztop)
    bump("umbrellas")


def bollard(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_body", "black", lx, ly, ztop - 1.0, ztop + 70.0, 9.0)
    f.cyl(f"{tag}_glow", "bulb", lx, ly, ztop + 70.0, ztop + 84.0, 9.0)
    f.cyl(f"{tag}_cap", "black", lx, ly, ztop + 84.0, ztop + 90.0, 10.0)
    bump("bollards")


def palm_planter(f, tag, lx, ly, ztop):
    """A palm in the lathe-turned round planter scaled to r 95 (rim top z 78), soil disc just under
    the rim, the palm pivot sunk 2 cm into it; turn is deterministic per spot."""
    rs = 95.0 / 61.0
    f.mesh(f"{tag}_pot", ROUND_PLANTER, "planter", lx, ly, ztop, rs, rs, rs)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 72.0, ztop + 76.0, 87.0)
    f.palm(tag + "_palm", lx, ly, ztop + 74.0, 0.85, yaw=float((int(lx * 3) + int(ly * 7)) % 360))


def shrub_planter(f, tag, lx, ly, ztop, big=False):
    """One real SM_ext_shrub in the round planter scaled to r, soil disc just under the rim."""
    r = 85.0 if big else 58.0
    rs = r / 61.0
    rim = 50.0 * rs
    f.mesh(f"{tag}_pot", ROUND_PLANTER, "planter", lx, ly, ztop, rs, rs, rs)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + rim - 6.0, ztop + rim - 2.0, r - 10.0)
    f.shrub(f"{tag}_shrub", lx, ly, ztop + rim - 6.0, 1.02 if big else 0.78)
    bump("planters")


def planter_bed(f, tag, lx, ly, ztop, length_ly):
    """A long low stone planter behind the loungers: four walls (hollow, so the soil shows), soil
    below the rim, real shrubs along it."""
    w_lx = 120.0
    f.box(f"{tag}_wall_f", "planter", lx, ly + length_ly / 2.0 - 6.0, ztop, ztop + 50.0, w_lx, 12.0)
    f.box(f"{tag}_wall_b", "planter", lx, ly - length_ly / 2.0 + 6.0, ztop, ztop + 50.0, w_lx, 12.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_wall_s", "planter", lx + s * (w_lx / 2.0 - 6.0), ly, ztop, ztop + 50.0, 12.0, length_ly - 24.0)
    f.box(f"{tag}_soil", "soil", lx, ly, ztop + 36.0, ztop + 44.0, w_lx - 24.0, length_ly - 24.0)
    for i, off in enumerate((-350.0, -175.0, 0.0, 175.0, 350.0)):
        f.shrub(f"{tag}_shrub{i}", lx, ly + off, ztop + 42.0, 0.95)
    bump("planter beds")


def festoon(f, tag, p0, p1):
    """A sagging lit wire between two local points (lx, ly, z): dark segments overlapping at the
    joints and globe bulbs hanging on the wire, tops meeting it."""
    span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(span / 85.0))
    prev = None
    for i in range(n + 1):
        t = i / float(n)
        sag = 60.0 * 4.0 * t * (1.0 - t)
        p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, p0[2] + (p1[2] - p0[2]) * t - sag)
        if prev is not None:
            mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
            ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
            ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
            f.boxc(f"{tag}_wire", "blackmetal", mx, my, mz, ln + 18.0, 3.0, 3.0, yaw=ang)
        if 0 < i < n and i % 2 == 0:
            f.ell(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 7.0, 4.5, 4.5, 7.0)
        prev = p


def festoon_pole(f, tag, lx, ly, ztop, h=330.0):
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 10.0)
    f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + h, 4.5)
    f.boxc(f"{tag}_cap", "bulb", lx, ly, ztop + h + 4.0, 10.0, 10.0, 8.0)


def build_pool(b, tag, plan, name):
    """Queue one whole cliff pool for a passed candidate. Nothing is spawned until Batch.flush()."""
    f = Frame(b, plan["x"], plan["y"], plan["deck"], plan["yaw"])
    build_shell(f, tag, plan)
    build_basin(f, tag)
    build_bar(f, tag)
    # Loungers on the back deck facing the pool and the view, side tables, umbrella between the first two.
    for i, ly in enumerate((350.0, 700.0, 1050.0)):
        lounger(f, f"{tag}_lgr{i}", -1050.0, ly, 0.0, mk=("cream", "navy", "cream")[i])
    umbrella(f, tag + "_umb", -1050.0, 525.0, 0.0, "cream")
    side_table(f, tag + "_st1", -1050.0, 875.0, 0.0)
    # Photoreal pass (job 629) move: the folded towels move up onto the kit side table's taller top
    # (top surface z 57, was 46): they now sit at z 57..63, same spot.
    f.box(f"{tag}_towels", "cream", -1050.0, 875.0, 57.0, 63.0, 36.0, 28.0)
    # Planting: bed behind the loungers, round shrub planters at the back corners and mid side decks,
    # palm planters at the front corners inside the rails.
    planter_bed(f, tag + "_bed", -1380.0, 850.0, 0.0, 900.0)
    shrub_planter(f, tag + "_pbk_l", -1350.0, -1450.0, 0.0, big=True)
    shrub_planter(f, tag + "_pbk_r", -1350.0, 1450.0, 0.0, big=True)
    shrub_planter(f, tag + "_psd_l", 150.0, -1420.0, 0.0)
    shrub_planter(f, tag + "_psd_r", 150.0, 1420.0, 0.0)
    palm_planter(f, tag + "_pf_l", 950.0, -1350.0, 0.0)
    palm_planter(f, tag + "_pf_r", 950.0, 1350.0, 0.0)
    # Bollards at the gate and the front corners; festoon across the pool and over the loungers.
    bollard(f, tag + "_bol_g1", -1320.0, -230.0, 0.0)
    bollard(f, tag + "_bol_g2", -1320.0, 230.0, 0.0)
    bollard(f, tag + "_bol_f1", 950.0, -1520.0, 0.0)
    bollard(f, tag + "_bol_f2", 950.0, 1520.0, 0.0)
    festoon_pole(f, tag + "_fp1", 500.0, -1470.0, 0.0)
    festoon_pole(f, tag + "_fp2", 500.0, 1470.0, 0.0)
    festoon(f, tag + "_fest_pool", (500.0, -1470.0, 330.0), (500.0, 1470.0, 330.0))
    festoon_pole(f, tag + "_fp3", -1250.0, 1400.0, 0.0, h=320.0)
    festoon(f, tag + "_fest_deck", (-1120.0, -1120.0, 272.0), (-1250.0, 1400.0, 320.0))
    # Lit invented name on the back-bar panel, facing the deck and pool (+lx), clear of the top shelf.
    f.text(tag + "_sign", name, -1094.0, -750.0, 238.0, 36.0, (255, 214, 160))
    # Night lights: cool over the water (the underwater lenses' glow), warm at the bar and the loungers.
    f.light(f"{tag}_water_light", 250.0, 0.0, 120.0, 600.0, 1800.0, (205, 230, 255))
    f.light(f"{tag}_bar_light", -750.0, -750.0, 250.0, 900.0, 2400.0)
    f.light(f"{tag}_deck_light", -1050.0, 700.0, 280.0, 450.0, 2000.0)
    bump("pools")


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole reach sits inside city_clear's bay-water rectangles, so allow_water=True (the
    # par_cliff_bars / par_hot_springs precedent). Sites still need dry traced ground at every sample
    # and a real cliff drop; see evaluate().
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")

    b = Batch()
    built = 0
    centres = []
    cands = bay_candidates()
    log(f"candidates: {len(cands)} bay-facing sites (headings every 10 deg x {len(BAY_RADII)} radii, channel headings excluded)")

    for cand in cands:
        if built >= MAXB:
            break
        plan = evaluate(clear, cand, centres)
        if plan is None:
            continue
        tag = f"p{built:02d}_"
        name = NAMES[built % len(NAMES)]
        hx = math.hypot(LX1 - LX0, 2 * LYH) / 2.0 + 400.0   # rotated footprint bounding box, plus margin
        x0, x1 = plan["x"] - hx, plan["x"] + hx
        y0, y1 = plan["y"] - hx, plan["y"] + hx
        z0, z1 = plan["zlo"], plan["deck"] + CHECK_TOP
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0, what=f"{tag} {name} cliff pool ({cand[3]})"):
            continue
        build_pool(b, tag, plan, name)
        clear.claim(x0, x1, y0, y1, z0, z1)
        centres.append((plan["x"], plan["y"]))
        built += 1
        bump("built pools")
        log(f"built {name} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
            f"({cand[3]}; deck {plan['deck']:.0f}, {plan['deck'] - WATER_Z:.0f} cm over the water, "
            f"ground fall {plan['fall']:.0f} cm, range {plan['spread']:.0f} cm, {plan['drops']}/3 cliff lines)")

    b.flush()
    log(f"done: {built} cliff pools, {COUNT}")
    if not built:
        log("WARNING: no cliff site passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_CLIFF_POOLS DONE")
