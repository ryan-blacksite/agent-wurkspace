"""par_floating_spas (SWARM.md job 748, label prefix pfspx_, folder City/Paradise/FloatingSpas):
Floating spa platforms in the calm coves: decks with plunge pools, saunas, loungers, a gangway to shore.

Ryan's request (SWARM.md job table row 748, word for word): "Floating spa platforms in the calm
coves: decks with plunge pools, saunas, loungers, a gangway to shore".

Governing sections (SWARM.md): the Dec 13 utopia rule (add places to hang out, never tear out what
is built), the City build-out rules (RULES.md: additions only, every spot checked with
city_clear.py, stay in your job's places, scripts only) and the "Passes on 662-711 and paradise
layer 6 (717-758, Dec 13)" section for 739-758: own prefix and folder, city_clear.Clearance before
every piece, stand on clear.ground(x, y), skip and log where that finds nothing, invented names,
no people, no real brands, no browns on furniture, never Ryan's tower, clear of every earlier
job's pieces, and anything in the bay stays clear of every boat lane. No final pass.

What it builds and where (found at run time, nothing guessed in advance): up to four floating spa
platforms, one in each of four calm bay coves, each moored just off its shore so a gangway can
reach dry land:
  A "MAREN COVE SPA"      off the NW bank (west shore of water B, face x -2500), yaw 0;
  B "ALDER BANK SPA"      off the north bank (south shore of water B, face y 6500), yaw 90;
  C "CALDERA COVE SPA"    off the west bank (west shore of water A, face x 6500, south of the
                          marina), yaw 0;
  D "NORTHLIGHT SPA"      off the north pad's south face (slab N, face y 24000), yaw -90.
Each platform is a 16 m (shore-normal) x 22 m planked deck floating 60 cm over the traced bay
water (WZ -3750, tower_city_bay.WZ) on dark pontoon drums, with dark edge fascia, mooring piles
outside the four corners run down to the traced bed with lines to deck cleats, and a glass-and-
steel rail round all four edges (open only at the gangway and at the swim ladder):
  - a glass-fronted sauna cabin at the rear-left (dark grey weathered timber-look walls with pale
    battens, two bench tiers and a stone heater glimpsed through the glass, dark roof with a vent
    stack, the platform's lit invented name on its front header);
  - a steam cabin at the rear-right (pale stone walls, glazed front, bench tier, bucket and
    steam wisps inside);
  - two rectangular plunge pools at the front corners (stone walls and coping round open water:
    the left one cold, with ice discs on the surface; the right one warm, with steam wisps and a
    warm LED strip in the water), each with entry steps on its rear side and a ladder rail on its
    walkway side;
  - a slatted pergola over three loungers facing the water, with side tables, drinks and books;
  - a rain shower and towel bench in the centre walkway, palm planters at the four corners,
    bollard lanterns at the gangway root and the swim ladder, festoon strings under the pergola,
    and warm shadowless point lights.
Access is an inclined steel gangway (cleated tread plate on stringers, vertical handrail posts
with top and mid rails) from the deck's rear edge to a traced dry shore landing: the tread top
meets the deck top at the deck end and rests on the shore at the landing end, so the slope is
whatever the traced heights make it (a candidate whose landing drop is outside -40..180 cm is
refused). As on the bay piers and the marina gangway, the shore rail still runs across the
gangway head; this script touches nothing existing, so the PC opens a gate there.

Siting, checked for every candidate before anything is queued (preferred centre first, then
offsets along the shore and offshore, nearest first; the first passing candidate wins a cove):
traced water (the hit actor's label names water, within 80 cm of WZ) at the centre, the inset
deck corners and the edge midpoints; the traced bed under the centre not above the water (dry
land or another deck under the platform refuses it); dry shore (a traced hit that names ground
and nothing else) level enough at the three gangway landing samples; the River Walk keep-out
(rw_keepout.py), the ship-channel lane (city_ocean.py's heading, as par_swim_platforms.py checks
it), the marina and port rectangles, the neighbouring floating jobs' hard exclusion rectangles
(island clubs, party barges, overwater dining, lagoon villas, swim platforms, floating cinema,
water taxis, bay piers, boat spots, sunset piers and the far-shore slabs), and this run's other
spas (4.5 m centre spacing) all refused; and every clearance box passing city_clear.Clearance
(allow_water=True, as every over-water bay job from 29 on does, so the coarse bay-water plan
rectangles do not block but every real obstacle does): the deck box with the usual 50 cm margin,
the gangway box over the water checked edge-on at the shore face with margin 0 (the
par_sunset_piers root pattern), and the gangway's shore landing plate checked edge-on with
margin 0 at plate height, so a shore-rail post standing in the plate is caught and that offset
is refused. All boxes are checked first and claimed together after the platform is built into
its own batch (the fix-job lesson: a claim made before a later check can block the job's own
next piece). A cove with no passing candidate is logged and skipped, and the run ends cleanly.

Helpers read and reused: city_clear.py (Clearance for every box; allow_water=True as above),
rw_keepout.py (rw_keepout on every candidate point), and the builders of par_float_spas.py
(Batch/Frame instancing, lounger, palm planter, festoon and bollard pieces, TextRender signs,
shadowless lights, water/shore traces and the check-then-claim-together habit), par_swim_
platforms.py (bay siting: water rects, shipping lane, marina/port exclusions, floor trace) and
par_sunset_piers.py (edge-on shore boxes at margin 0). Every material and mesh path reused was
checked under unreal/Content/ on this branch; new assets: none (existing materials and the
project's real palm mesh only, with a built fallback if that mesh is missing at run time).

Safety: the ONLY actors ever destroyed are pfspx_* from a previous run of this script (destroyed
after every material/mesh is loaded, so a missing asset leaves the old build intact). Nothing
existing is moved, rotated, rescaled, re-materialled, hidden or deleted; nothing is hidden by
this job. No people, no real brands.

Run in the live editor (PC session only):  py "Scripts/par_floating_spas.py"
Log: par_floating_spas.txt next to this script. Never saves. Safe to re-run (destroys only
pfspx_* first). Units are cm, z is up.
Model: Muse Ember 1.1 Free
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
import rw_keepout as RWK  # noqa: E402

P = "pfspx_"
FOLDER = "City/Paradise/FloatingSpas"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
SFMI = "/Game/City/Storefronts/MI/"
SGT = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. Every path was checked against unreal/Content on
# this branch. A key with no loadable path stops the run before anything is destroyed (item 8).
MATS = {
    "timber_light": [RB + "M_RBT_TimberLight", LX + "M_Lifex_WoodLight"],
    "timber": [RB + "M_RBT_Timber", LX + "M_Lifex_WoodLight"],
    "timber_dark": [RB + "M_RBT_Timber", LX + "M_Lifex_WoodDark"],   # cool dark grey (city_bldg_types)
    "deck_base": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "stone_white": [SFMI + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", SFMI + "MI_SF_BlackStone"],
    "white_panel": [PLZ + "M_PLZ_White", SFMI + "MI_SF_PaleStone"],
    "white_paint": [SFMI + "MI_SF_PaintCream", PLZ + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", SFMI + "MI_SF_BlackMetal"],
    "dark_metal": [SFMI + "MI_SF_BlackMetal", PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "glass": [SFMI + "MI_SF_Glass", RB + "M_RB_LobbySheen"],
    "water": [PLZ + "M_PLZ_Water"],
    "steam": [PLZ + "M_PLZ_Jet", PLZ + "M_PLZ_Water"],
    "table_top": [LX + "M_Lifex_TableTop", SFMI + "MI_SF_PaleStone"],
    "fabric_cream": [LX + "M_Lifex_UmbCream", SFMI + "MI_SF_AwningCream"],
    "fabric_teal": [LX + "M_Lifex_AwningTeal", SFMI + "MI_SF_AwningGreen"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy", SFMI + "MI_SF_PaintNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage", SFMI + "MI_SF_PaintGreen"],
    "fabric_coral": [LX + "M_Lifex_AwningRed", LX + "M_Lifex_FlowerRed"],
    "cushion_white": [SFMI + "MI_SF_PaintCream", PLZ + "M_PLZ_White"],
    "towel_white": [SFMI + "MI_SF_PaintCream", LX + "M_Lifex_UmbCream"],
    "planter": [LX + "M_Lifex_PlanterStone", SFMI + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "leaf": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "bark": [LX + "MI_Lifex_BarkDark", LX + "M_Lifex_Bark"],
    "bulb": [LX + "M_Lifex_BulbWarm", SGT + "M_SGN_GlowWarm"],
    "glow": [SGT + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "jar_clear": [SFMI + "MI_SF_Glass", SFMI + "MI_SF_Panel_upper"],
}
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
}
REAL = {}              # mesh key -> True, only the kit meshes that loaded
PALM_H = [950.0]       # SM_ext_palm height at scale 1 (from its bounds when it loads)

ACCENTS = ("fabric_teal", "fabric_navy", "fabric_sage", "fabric_coral")

WZ = -3750.0             # bay water surface (tower_city_bay.WZ)
DECK_TOP = 60.0          # deck top over the water
DECK_LX, DECK_LY = 1600.0, 2200.0   # platform size (lx shore-normal, ly along shore)
CHECK_TOP = 800.0        # clearance height over the water (palm crowns are tallest, at +784)
GANG_W = 160.0           # gangway tread width
GANG_BASE_GAP = 900.0    # preferred gap from the deck rear edge to the shore face
GANG_LAND_IN = 200.0     # how far the tread plate rests inland past the shore face
MIN_GAP, MAX_GAP = 500.0, 1800.0
MAX_LIGHTS = 16
MIN_SPACING = 4500.0     # centre-to-centre between this run's platforms

# Four planned coves: name, spa name, preferred centre, yaw (local +lx faces the water, -lx lands
# the gangway on shore), offshore unit vector, along-shore centre limits (keeping the 22 m deck
# inside the shore stretch), along axis ('y' when the shore runs along world y, else 'x').
SITES = (
    ("NW bank cove", "MAREN COVE SPA", -800.0, 19500.0, 0.0, (1.0, 0.0), (8000.0, 22500.0), "y"),
    ("north bank cove", "ALDER BANK SPA", 5200.0, 8200.0, 90.0, (0.0, 1.0), (-1200.0, 5400.0), "x"),
    ("west bank cove", "CALDERA COVE SPA", 8200.0, 4300.0, 0.0, (1.0, 0.0), (-7000.0, 4400.0), "y"),
    ("north pad south cove", "NORTHLIGHT SPA", 5200.0, 22300.0, -90.0, (0.0, -1.0), (-1300.0, 7600.0), "x"),
)
ALONG_SEQ = (0.0, 300.0, -300.0, 600.0, -600.0, 900.0, -900.0, 1200.0, -1200.0,
             1500.0, -1500.0, 1800.0, -1800.0, 2100.0, -2100.0, 2400.0, -2400.0,
             2700.0, -2700.0, 3000.0, -3000.0)
OFF_SEQ = (0.0, 300.0, -300.0, 600.0, -600.0)

# Keep-outs other jobs own (rect x0, x1, y0, y1, cm): the deck and gangway-over-water boxes must
# not touch them (the gangway landing plate on the shore itself is checked separately). Rectangles
# are the neighbouring jobs' own siting rectangles, widened where their scripts widen them.
EXCL = (
    ("city_marina (job 29)", 6400.0, 17600.0, 5500.0, 12100.0),
    ("port_entry search (job 61)", 9000.0, 25000.0, 11000.0, 33000.0),
    ("par_island_clubs A", 12500.0, 18500.0, -8000.0, -3000.0),
    ("par_island_clubs B/C", 16000.0, 25500.0, -5000.0, 7000.0),
    ("par_party_barges", 18500.0, 24000.0, -9000.0, 7000.0),
    ("par_overwater_dining B", 1500.0, 3500.0, 8000.0, 11000.0),
    ("par_lagoon_villas preferred lagoon", -1200.0, 5200.0, 10800.0, 17200.0),
    ("par_floating_cinema field", 10500.0, 17500.0, -3500.0, 3500.0),
    ("par_sunset_piers north", 19500.0, 24100.0, 7300.0, 9100.0),
    ("par_sunset_piers south", 19500.0, 24100.0, -6400.0, -4600.0),
    ("water taxi north", 6300.0, 9300.0, 14500.0, 17500.0),
    ("water taxi bayfront", 6700.0, 9700.0, -9100.0, -6100.0),
    ("bay pier 1", 6300.0, 10900.0, 1200.0, 2200.0),
    ("bay pier 2", 6300.0, 10200.0, -4800.0, -3800.0),
    ("swim platform west 1", 7400.0, 8800.0, -7600.0, -5800.0),
    ("swim platform west 2", 7400.0, 8800.0, -3400.0, -1600.0),
    ("swim platform west 3", 7400.0, 8800.0, 800.0, 2600.0),
    ("swim platform south 1", 8800.0, 10500.0, -8100.0, -6800.0),
    ("swim platform south 2", 13700.0, 15400.0, -8100.0, -6800.0),
    ("swim platform south 3", 18600.0, 20300.0, -8100.0, -6800.0),
    ("boat spot 13000,3500", 11500.0, 14500.0, 2000.0, 5000.0),
    ("boat spot 16500,-2500", 15000.0, 18000.0, -4000.0, -1000.0),
    ("boat spot 19000,11000", 17500.0, 20500.0, 9500.0, 12500.0),
    ("east pad slab (job 43)", 24000.0, 40000.0, -10000.0, 12000.0),
    ("north pad slab (job 46)", -4000.0, 9000.0, 24000.0, 40000.0),
)

# city_ocean.py's ship channel (cited, not imported: that script builds on import).
HC, HW, HF, R0 = 40.0, 12.0, 10.0, 40000.0

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0}
M = {}
_world = [None]
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

# A traced point is a buildable shore only if its actor label names ground and nothing else
# (as par_float_spas.py reads landing ground; the gangway plate rests on it).
GROUND_WORDS = ("deck", "paving", "pave", "paver", "sand", "beach", "lawn", "court", "plinth", "pad",
                "lot", "ground", "landscape", "terrain", "walk", "plaza", "floor", "slab",
                "boardwalk", "stone", "marble", "inlay", "coping")
BLOCK_WORDS = ("water", "roof", "podium", "glass", "umb", "cabana", "canopy", "pergola", "pavilion",
               "gazebo", "wall", "rail", "sign", "house", "gar_slab", "rt_deck", "htl_", "villa_body",
               "villa_core", "bc_house", "sofa", "chair", "lounger", "daybed", "table", "bench",
               "fire", "fountain", "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower", "topiary", "planter",
               "bar_counter", "bar_top", "bar_back", "counter", "tub", "slide", "flume", "river",
               "lagoon_water", "pool_water")


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ loading (before any destroy)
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
    for path in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh (should be on main): {path}")
    log(f"materials: {len(M)} existing assets loaded, none created")


def load_meshes():
    """The real kit meshes that exist. A missing one is logged and its builder falls back to a
    built piece, so a missing mesh only loses its upgrade, never the build."""
    for key, path in MESH_PATHS.items():
        if not eal.does_asset_exist(path):
            log(f"  note: real mesh {key} missing ({path}): built piece used instead")
            continue
        REAL[key] = True
        try:
            bb = unreal.load_asset(path).get_bounding_box()
            PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {key} bounds not read ({e}); assuming the default height")
    log(f"real meshes: {len(REAL)} of {len(MESH_PATHS)} loaded"
        + (f"; palm {PALM_H[0]:.0f} cm tall at scale 1" if REAL else ""))


# ------------------------------------------------------------------ traces and keep-outs
def trace_point(x, y, ignore):
    """(z, actor label) of the first hit straight down at (x, y), past HLOD stand-ins, or
    (None, '') on no hit. Starts at the sky; the hit actor is what the caller judges."""
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(_world[0], unreal.Vector(x, y, 60000.0),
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
        if actor is not None and ("HLOD" in actor.get_actor_label()
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        if actor is not None and actor.get_class().get_name().startswith("Landscape"):
            return t[5].z, "landscape"
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def floor_z(x, y, water_z):
    """Traced bed just below the water surface (the trace starts under the water, so the water
    sheet itself is never the hit). None on no hit."""
    r = unreal.SystemLibrary.line_trace_single(
        _world[0], unreal.Vector(x, y, water_z - 5.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


def is_shore(label):
    """True when a traced hit names a shore the gangway plate may rest on (never water/furniture)."""
    if label == "landscape":
        return True
    low = label.lower()
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in GROUND_WORDS)


def keepout(x, y):
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def in_shipping_lane(x, y):
    """city_ocean.py's channel: heading 40 deg, half width 12 deg + 10 deg falloff, from 400 m out."""
    if math.hypot(x, y) < R0:
        return False
    d = abs((math.degrees(math.atan2(y, x)) - HC + 180.0) % 360.0 - 180.0)
    return d <= HW + HF


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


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
    a.set_actor_label(P + label)   # first: a failure below is still cleaned up on the next run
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
    if mat is not None:      # None keeps the mesh's own slot materials (the real kit meshes)
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    try:
        slot_mats = comp.get_materials()          # Map Check: ISM use flagged on each base material
    except Exception:  # noqa: BLE001
        slot_mats = [mat] if mat is not None else []
    for slot_mat in slot_mats:
        base = slot_mat.get_base_material() if slot_mat is not None and hasattr(slot_mat, "get_base_material") else None
        if base is None or base.get_path_name() in _flagged:
            continue
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "steam", "water", "jar")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go
    with them. flush() makes one ISM actor per queue. A platform builds into its own Batch, merged
    only if it succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is None:       # a real kit mesh keeps its own slot materials
            mk = "-"
        elif mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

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
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      None if mk == "-" else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). Yaw is the way the sign faces (+lx of the deck)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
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
    except Exception as e:  # noqa: BLE001
        log(f"  text horizontal alignment not set for {label}: {e}")
    try:
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text vertical alignment not set for {label}: {e}")
    mat = unreal.load_asset(TEXT_MAT)
    if mat is not None:
        try:
            c.set_editor_property("text_material", mat)
        except Exception as e:  # noqa: BLE001
            log(f"  note: text material not set for {label}: {e}")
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
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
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
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (out over the water, away from shore), ly left along the shore,
    z up from oz (the platform deck top). Parts take z0..z1 (bottom and top) unless named *c."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def at3(self, lx, ly, lz):
        x, y = self.world(lx, ly)
        return x, y, self.oz + lz

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.world(a, bb) for a in (lx0, lx1) for bb in (ly0, ly1)]
        return (min(p[0] for p in pts), max(p[0] for p in pts),
                min(p[1] for p in pts), max(p[1] for p in pts))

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

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def mesh(self, label, mesh, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def rope(self, label, mk, p, q, r):
        """A round rod from local point p to local point q (both (lx, ly, lz)), turned with the span."""
        a = self.at3(*p)
        c = self.at3(*q)
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.b.cyl(label, mk, (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                   ln, r, yaw, pitch, 0.0)
        bump("ropes")


# ------------------------------------------------------------------ small parts (all in a Frame)
def palm(f, rng, lx, ly, z0, h, uplight=True):
    """A palm: the real SM_ext_palm mesh scaled to h when it loads, else a slim trunk with a
    small ellipsoid crown head (the fallback only loses the fronds)."""
    if "palm" in REAL:
        s = h / PALM_H[0]
        f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, z0, yaw=rng.uniform(0.0, 360.0), sx=s, sy=s, sz=s)
        if uplight:
            f.cyl("palm_uplight", "glow", lx, ly, z0 - 1.0, z0 + 4.0, 16.0)
        bump("palms")
        return
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    segs = 6
    sh = (h - 50.0) / segs
    x, y = lx, ly
    for k in range(segs):
        r = 20.0 - k * 1.2
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        f.cyl("palm_ring", "bark", x + dx, y + dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh, r + 2.5)
        x, y = x + dx, y + dy
    top = z0 + h - 50.0
    f.ell("palm_head", "bark", x, y, top + 18.0, 32.0, 32.0, 50.0)
    f.ell("palm_crown", "leaf", x, y, top + 55.0, 150.0, 150.0, 55.0)
    if uplight:
        f.cyl("palm_uplight", "glow", lx, ly, z0 - 1.0, z0 + 4.0, 16.0)
    bump("palms")


def palm_planter(f, rng, lx, ly):
    """A square stone planter with soil and a palm, on the deck."""
    f.box("planter_lip", "planter", lx, ly, 0.0, 12.0, 84.0, 84.0)
    f.box("planter_body", "stone_white", lx, ly, 8.0, 58.0, 72.0, 72.0)
    f.box("planter_soil", "soil", lx, ly, 58.0, 66.0, 58.0, 58.0)
    palm(f, rng, lx, ly, 64.0, 600.0)
    bump("palm planters")


def lounger(f, lx, ly, cushion):
    """A pool lounger 176 long: feet toward +lx, stepped reclined back at -lx, a towel on the pad."""
    for u in (-68.0, 68.0):
        for v in (-24.0, 24.0):
            f.box("lounger_leg", "black", lx + u, ly + v, 0.0, 26.0, 6.0, 6.0)
    f.box("lounger_frame", "black", lx, ly, 26.0, 34.0, 176.0, 64.0)
    f.box("lounger_pad", cushion, lx + 6.0, ly, 34.0, 44.0, 164.0, 58.0)
    f.box("lounger_back", cushion, lx - 80.0, ly, 34.0, 62.0, 16.0, 58.0)
    f.box("lounger_back", cushion, lx - 94.0, ly, 58.0, 88.0, 12.0, 58.0)
    f.box("lounger_towel", "towel_white", lx + 34.0, ly, 44.0, 47.0, 100.0, 40.0)
    bump("loungers")


def side_table(f, lx, ly):
    """A small pedestal side table at dining height, with two drinks and a book."""
    f.cyl("side_table_foot", "black", lx, ly, 0.0, 6.0, 14.0)
    f.cyl("side_table_stem", "black", lx, ly, 6.0, 52.0, 3.0)
    f.cyl("side_table_top", "table_top", lx, ly, 52.0, 58.0, 26.0)
    f.cyl("side_table_glass", "jar_clear", lx - 10.0, ly + 8.0, 58.0, 70.0, 3.5)
    f.cyl("side_table_glass", "jar_clear", lx + 8.0, ly - 10.0, 58.0, 68.0, 3.5)
    f.box("side_table_book", "fabric_navy", lx + 2.0, ly + 2.0, 58.0, 62.0, 26.0, 20.0)
    bump("side tables")


def festoon(f, p0, p1, sag=45.0):
    """A sagging festoon wire with warm bulbs between two frame-local points (lx, ly, lz)."""
    w0 = f.at3(*p0)
    w1 = f.at3(*p1)
    ln = math.hypot(w1[0] - w0[0], w1[1] - w0[1])
    n = max(4, int(math.ceil(ln / 260.0)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((w0[0] + (w1[0] - w0[0]) * t, w0[1] + (w1[1] - w0[1]) * t,
                    w0[2] + (w1[2] - w0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        hl = math.hypot(c[0] - a[0], c[1] - a[1])
        if hl < 0.5:
            continue
        f.b.box("festoon_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                math.hypot(hl, c[2] - a[2]), 1.4, 1.4, math.degrees(math.atan2(c[1] - a[1], c[0] - a[0])),
                -math.degrees(math.atan2(c[2] - a[2], hl)), 0.0)
    for p in pts[1:-1]:
        f.b.cyl("festoon_drop", "wire", p[0], p[1], p[2] - 6.0, 6.0, 1.6)
        f.b.ell("festoon_bulb", "bulb", p[0], p[1], p[2] - 11.0, 4.2, 4.2, 5.8, yaw=0.0)
    bump("festoon spans")


def bollard(f, lx, ly):
    """A short deck bollard lantern: steel post, warm globe, black cap."""
    f.cyl("bollard_base", "black", lx, ly, 0.0, 8.0, 13.0)
    f.cyl("bollard_post", "steel", lx, ly, 8.0, 78.0, 4.5)
    f.ell("bollard_globe", "bulb", lx, ly, 88.0, 10.0, 10.0, 12.0)
    f.cone("bollard_cap", "black", lx, ly, 96.0, 110.0, 15.0)
    bump("bollard lanterns")


# ------------------------------------------------------------------ the two cabins
def _cabin_shell(f, cy, wall_mk, trim_mk):
    """Rear and side walls of a cabin centred (lx -520, ly cy), sized to butt with no overlaps:
    the rear wall (lx -730..-710, ly cy+/-278) runs full width, the side walls (lx -710..-320,
    outer faces cy +/-278, inner faces cy +/-258) butt its inner face and end at the glazed
    front, and the floor (lx -730..-310, ly cy +/-280, top z 14) carries every wall. Battens
    stand proud outside the rear and side faces."""
    f.box("cabin_plinth", "stone_dark", -520.0, cy, 0.0, 8.0, 440.0, 580.0)
    f.box("cabin_floor", "timber_dark", -520.0, cy, 8.0, 14.0, 420.0, 560.0)
    f.box("cabin_rear_wall", wall_mk, -720.0, cy, 14.0, 250.0, 20.0, 556.0)
    for sgn in (-1.0, 1.0):
        f.box("cabin_side_wall", wall_mk, -515.0, cy + sgn * 268.0, 14.0, 250.0, 390.0, 20.0)
    for k in range(8):                      # battens on the rear face (outer face lx -730)
        by = cy - 245.0 + k * 70.0
        f.box("cabin_batten", trim_mk, -733.0, by, 18.0, 246.0, 6.0, 12.0)
    for sgn in (-1.0, 1.0):                 # battens on the side faces (outer faces cy +/-278)
        for k in range(7):
            bx = -690.0 + k * 57.0
            f.box("cabin_batten", trim_mk, bx, cy + sgn * 281.0, 18.0, 246.0, 12.0, 6.0)


def _cabin_front(f, cy, sill_mk, post_mk):
    """Glazed front on the +lx face (front plane lx -332..-310) of a cabin centred ly cy: sill
    and header between the side walls' inner faces (ly cy +/-258), six posts at rel
    -251,-155,-50,50,155,251 (corner posts touch the side walls), glass butted between sill,
    header and posts in the outer bays and a glass door in the centre bay. Interior bits are
    built by the caller."""

    def post(rel_ly):
        f.box("cabin_front_post", post_mk, -320.0, cy + rel_ly, 34.0, 224.0, 16.0, 14.0)

    for r_ in (-251.0, -155.0, -50.0, 50.0, 155.0, 251.0):
        post(r_)
    f.box("cabin_sill", sill_mk, -321.0, cy, 14.0, 34.0, 22.0, 516.0)
    f.box("cabin_header", post_mk, -321.0, cy, 224.0, 250.0, 22.0, 516.0)
    # bays between post centres; post faces are 7 cm either side of each centre line, so each
    # glass panel is butted to its posts (bay width - 14) and to sill top / header bottom
    for a_, b_ in ((-251.0, -155.0), (-155.0, -50.0), (50.0, 155.0), (155.0, 251.0)):
        mid = cy + (a_ + b_) / 2.0
        f.box("cabin_glass", "glass", -320.0, mid, 34.0, 224.0, 4.0, (b_ - a_) - 14.0)
    # centre door bay (posts at +/-50, opening 86 wide): glass door, rails, handle on mounts
    f.box("cabin_door_glass", "glass", -320.0, cy, 38.0, 220.0, 4.0, 80.0)
    f.box("cabin_door_rail", post_mk, -320.0, cy, 34.0, 44.0, 10.0, 100.0)
    f.box("cabin_door_rail", post_mk, -320.0, cy, 212.0, 222.0, 10.0, 100.0)
    f.cyl("cabin_door_handle", "steel", -311.0, cy + 32.0, 92.0, 132.0, 2.5)
    for hz in (98.0, 126.0):
        f.rope("cabin_handle_mount", "steel", (-318.0, cy + 32.0, hz), (-311.0, cy + 32.0, hz), 1.2)


def _cabin_roof(f, cy, roof_mk):
    """Flat roof slab overhanging the cabin walls by 20 cm, black fascia all round, raised cap."""
    f.box("cabin_roof", roof_mk, -520.0, cy, 250.0, 262.0, 460.0, 600.0)
    f.box("cabin_fascia", "black", -746.0, cy, 240.0, 262.0, 8.0, 600.0)
    f.box("cabin_fascia", "black", -294.0, cy, 240.0, 262.0, 8.0, 600.0)
    for sgn in (-1.0, 1.0):
        f.box("cabin_fascia", "black", -520.0, cy + sgn * 296.0, 240.0, 262.0, 444.0, 8.0)
    f.box("cabin_roofcap", "dark_metal", -520.0, cy, 262.0, 270.0, 300.0, 380.0)


def sauna(f, rng, name):
    """The glass-fronted sauna at the rear-left, centred (-520,-650): pale timber walls, two
    bench tiers and a stone heater inside, vent stack on the roof, lit name on the front header."""
    _cabin_shell(f, -650.0, "timber", "timber_light")
    _cabin_front(f, -650.0, "timber_dark", "dark_metal")
    # interior: backrest slats on the rear wall, two bench tiers and their supports
    for zc in (132.0, 158.0, 184.0):
        f.box("sauna_backrest", "timber_light", -707.0, -650.0, zc - 7.0, zc + 7.0, 6.0, 500.0)
    f.box("sauna_bench_upper", "timber_light", -660.0, -650.0, 105.0, 113.0, 60.0, 500.0)
    f.box("sauna_bench_lower", "timber_light", -595.0, -650.0, 58.0, 66.0, 60.0, 500.0)
    for py in (-830.0, -470.0):
        f.box("sauna_bench_support", "timber_dark", -660.0, py, 14.0, 105.0, 44.0, 14.0)
        f.box("sauna_bench_support", "timber_dark", -595.0, py, 14.0, 58.0, 44.0, 14.0)
    # heater with stones beside the door, flue up through the roof cap area
    f.box("sauna_heater", "dark_metal", -360.0, -450.0, 14.0, 78.0, 55.0, 55.0)
    for dx, dy in ((-12.0, -10.0), (12.0, -8.0), (0.0, 12.0), (-10.0, 14.0), (14.0, 12.0)):
        f.ell("sauna_heater_stone", "stone_dark", -360.0 + dx, -450.0 + dy, 86.0, 15.0, 13.0, 11.0)
    f.cyl("sauna_flue", "steel", -360.0, -450.0, 78.0, 250.0, 6.0)
    _cabin_roof(f, -650.0, "white_panel")
    f.cyl("sauna_vent", "steel", -620.0, -560.0, 270.0, 312.0, 10.0)
    f.cyl("sauna_vent_cap", "dark_metal", -620.0, -560.0, 312.0, 320.0, 16.0)
    # wall lantern beside the door (on the rel +251 post's front face, lx -312) and the name board
    f.box("sauna_lantern", "glow", -308.0, -399.0, 196.0, 218.0, 8.0, 12.0)
    f.box("sauna_name_board", "dark_metal", -307.0, -650.0, 228.0, 248.0, 6.0, 380.0)
    size = min(16.0, 340.0 / max(1.0, len(name) * 0.72))
    f.text("sauna_name", name, -300.0, -650.0, 238.0, size, (255, 238, 205))
    f.light("sauna_light", -260.0, -399.0, 205.0, 110.0, 1100.0)
    bump("saunas")


def steam_cabin(f, rng):
    """The steam cabin at the rear-right, centred (-520,650): pale stone walls with dark battens,
    glazed front, one bench tier, a steel bucket and steam wisps inside, white roof."""
    _cabin_shell(f, 650.0, "stone_white", "dark_metal")
    _cabin_front(f, 650.0, "stone_dark", "dark_metal")
    for zc in (120.0, 148.0):
        f.box("steam_backrest", "timber_light", -707.0, 650.0, zc - 7.0, zc + 7.0, 6.0, 500.0)
    f.box("steam_bench", "timber_light", -645.0, 650.0, 70.0, 78.0, 95.0, 500.0)
    for py in (470.0, 830.0):
        f.box("steam_bench_support", "dark_metal", -645.0, py, 14.0, 70.0, 60.0, 14.0)
    # bucket with a ladle resting across it, beside the bench end
    f.cyl("steam_bucket", "steel", -420.0, 480.0, 14.0, 36.0, 15.0)
    f.rope("steam_ladle", "steel", (-442.0, 468.0, 52.0), (-408.0, 494.0, 36.0), 1.8)
    # steam wisps inside, just behind the glass
    for dx, dy, rx in ((-420.0, 700.0, 70.0), (-500.0, 580.0, 55.0), (-380.0, 820.0, 45.0)):
        f.ell("steam_wisp", "steam", dx, dy, 150.0, rx, rx * 0.7, 9.0)
    _cabin_roof(f, 650.0, "white_panel")
    f.cyl("steam_vent", "steel", -620.0, 740.0, 270.0, 306.0, 9.0)
    f.cyl("steam_vent_cap", "dark_metal", -620.0, 740.0, 306.0, 314.0, 15.0)
    f.box("steam_glow_strip", "glow", -307.0, 650.0, 228.0, 244.0, 6.0, 300.0)
    f.light("steam_light", -280.0, 650.0, 200.0, 80.0, 900.0)
    bump("steam cabins")


# ------------------------------------------------------------------ plunge pools, shower, bench
def plunge_pool(f, cx, cy, warm, tag):
    """One rectangular plunge pool, outer 560 x 640 at (cx, cy): stone walls and coping round open
    water (top 23 cm below the coping top), basin floor below, entry steps on the rear (-lx) side
    and a ladder on the walkway (+ly toward the deck centre) side. warm pools get steam wisps and
    a warm LED strip at the waterline; cold pools get ice discs on the surface."""
    f.box(f"{tag}_wall", "stone_white", cx, cy - 311.0, 0.0, 78.0, 560.0, 18.0)
    f.box(f"{tag}_wall", "stone_white", cx, cy + 311.0, 0.0, 78.0, 560.0, 18.0)
    f.box(f"{tag}_wall", "stone_white", cx - 271.0, cy, 0.0, 78.0, 18.0, 604.0)
    f.box(f"{tag}_wall", "stone_white", cx + 271.0, cy, 0.0, 78.0, 18.0, 604.0)
    f.box(f"{tag}_coping", "white_panel", cx, cy - 325.0, 78.0, 88.0, 592.0, 34.0)
    f.box(f"{tag}_coping", "white_panel", cx, cy + 325.0, 78.0, 88.0, 592.0, 34.0)
    f.box(f"{tag}_coping", "white_panel", cx - 286.0, cy, 78.0, 88.0, 34.0, 616.0)
    f.box(f"{tag}_coping", "white_panel", cx + 286.0, cy, 78.0, 88.0, 34.0, 616.0)
    f.box(f"{tag}_floor", "stone_dark", cx, cy, 28.0, 38.0, 524.0, 604.0)
    f.box(f"{tag}_water", "water", cx, cy, 55.0, 65.0, 524.0, 604.0)
    # entry steps on the rear side, butted under the coping (coping outer face at cx-303)
    f.box(f"{tag}_step_low", "timber_dark", cx - 372.0, cy, 0.0, 32.0, 50.0, 150.0)
    f.box(f"{tag}_step_high", "timber_dark", cx - 325.0, cy, 32.0, 62.0, 44.0, 150.0)
    # ladder on the side facing the deck centre walkway (sign of cy): rails stand on the deck
    # outside that coping (outer face 342 from centre), rungs between them along lx
    side = -1.0 if cy < 0 else 1.0
    ly_r = cy + side * 365.0
    for lx_r in (cx - 35.0, cx + 35.0):
        f.cyl(f"{tag}_ladder_rail", "steel", lx_r, ly_r, 0.0, 108.0, 2.6)
    for zc in (24.0, 54.0, 84.0):
        f.rod(f"{tag}_ladder_rung", "steel", cx, ly_r, zc, 76.0, 2.2, pitch=90.0)
    if warm:
        f.box(f"{tag}_led", "glow", cx, cy - 300.5, 68.0, 71.5, 520.0, 3.0)
        f.box(f"{tag}_led", "glow", cx, cy + 300.5, 68.0, 71.5, 520.0, 3.0)
        for dx, dy, rx in ((0.0, 0.0, 110.0), (-90.0, 110.0, 75.0), (100.0, -120.0, 65.0)):
            f.ell(f"{tag}_steam", "steam", cx + dx, cy + dy, 80.0, rx, rx * 0.7, 6.0)
    else:
        for dx, dy in ((-90.0, -70.0), (60.0, 40.0), (110.0, -90.0), (-40.0, 90.0)):
            f.ell(f"{tag}_ice", "towel_white", cx + dx, cy + dy, 66.0, 22.0, 15.0, 2.5)
    bump("plunge pools")


def rain_shower(f, lx, ly):
    """An outdoor rain shower in the centre walkway: steel post, arm over a dark drip pad, head disc."""
    f.cyl("shower_pad", "stone_dark", lx, ly, 0.0, 3.0, 52.0)
    f.cyl("shower_post", "steel", lx - 40.0, ly, 0.0, 232.0, 4.0)
    f.box("shower_base", "dark_metal", lx - 40.0, ly, 0.0, 10.0, 26.0, 26.0)
    f.rod("shower_arm", "steel", lx - 20.0, ly, 230.0, 48.0, 3.0, pitch=90.0)
    f.cyl("shower_head", "dark_metal", lx + 2.0, ly, 222.0, 232.0, 16.0)
    bump("rain showers")


def towel_bench(f, lx, ly):
    """A stone towel bench along the deck edge: seat on legs, rolled towels and a folded stack."""
    for dx in (-18.0, 18.0):
        for dy in (-110.0, 110.0):
            f.box("towel_bench_leg", "dark_metal", lx + dx, ly + dy, 0.0, 42.0, 8.0, 8.0)
    f.box("towel_bench_seat", "stone_white", lx, ly, 42.0, 50.0, 52.0, 260.0)
    for dy in (-80.0, -8.0, 40.0):
        f.rod("towel_roll", "towel_white", lx, ly + dy, 60.0, 64.0, 10.0, roll=90.0)
    for k in range(3):
        f.box("towel_stack", "towel_white", lx, ly + 95.0, 50.0 + k * 8.0, 57.0 + k * 8.0, 40.0, 44.0)
    bump("towel benches")


# ------------------------------------------------------------------ deck rails
def deck_rails(f):
    """Glass-and-steel rails on the front (+lx), side and rear (-lx) edges: posts every ~170 cm,
    a glass panel in a steel shoe between posts, and a top rail butted to the posts. Openings
    only where they must be: the centre of the front edge (swim ladder, posts at ly +/-100), the
    centre of the rear edge (gangway, posts at ly +/-100), and the corner bays of the front and
    rear edges (glassless, top rail only, so the mooring lines pass through under the rail).
    Corner posts are shared between edges (placed once)."""
    placed = set()
    hx, hy = DECK_LX / 2.0 - 10.0, DECK_LY / 2.0 - 10.0     # rail lines: lx +/-790, ly +/-1090

    def post(lx, ly):
        key = (round(lx), round(ly))
        if key in placed:
            return
        placed.add(key)
        f.cyl("deck_rail_post", "steel", lx, ly, 0.0, 105.0, 3.0)
        bump("rail posts")

    def run(along_x, fixed, stations, skip=None, corner_open=False):
        # along_x True: the edge runs along lx at ly=fixed; else along ly at lx=fixed.
        # skip=(lo, hi) leaves the bay whose midpoint falls in lo..hi open (ladder/gangway gaps).
        # corner_open leaves the end bays glassless (top rail only): the mooring lines from the
        # corner piles to their deck cleats pass through those openings, under the top rail.
        for s in stations:
            if along_x:
                post(s, fixed)
            else:
                post(fixed, s)
        for a_, b_ in zip(stations, stations[1:]):
            mid = (a_ + b_) / 2.0
            if skip is not None and skip[0] <= mid <= skip[1]:
                continue
            gap = b_ - a_
            open_bay = corner_open and (a_ == stations[0] or b_ == stations[-1])
            if along_x:
                if not open_bay:
                    f.box("deck_rail_shoe", "steel", mid, fixed, 4.0, 18.0, gap - 6.0, 6.0)
                    f.box("deck_rail_glass", "glass", mid, fixed, 18.0, 92.0, gap - 6.0, 4.0)
                f.box("deck_rail_top", "steel", mid, fixed, 100.0, 107.0, gap, 7.0)
            else:
                if not open_bay:
                    f.box("deck_rail_shoe", "steel", fixed, mid, 4.0, 18.0, 6.0, gap - 6.0)
                    f.box("deck_rail_glass", "glass", fixed, mid, 18.0, 92.0, 4.0, gap - 6.0)
                f.box("deck_rail_top", "steel", fixed, mid, 100.0, 107.0, 7.0, gap)
            bump("rail bays")

    front_st = [-1090.0, -910.0, -740.0, -570.0, -400.0, -230.0, -100.0,
                100.0, 230.0, 400.0, 570.0, 740.0, 910.0, 1090.0]
    side_st = [-790.0, -610.0, -440.0, -270.0, -100.0, 100.0, 270.0, 440.0, 610.0, 790.0]
    run(False, hx, front_st, skip=(-100.0, 100.0), corner_open=True)   # front: ladder gap + mooring openings
    run(True, hy, side_st)                            # left side, no gap
    run(True, -hy, side_st)                           # right side, no gap
    run(False, -hx, front_st, skip=(-100.0, 100.0), corner_open=True)  # rear: gangway gap + mooring openings
    bump("deck rails")


# ------------------------------------------------------------------ the gangway
def gangway(f, gap, landing_z):
    """An inclined steel gangway from the deck rear edge (lx -800, deck top) to the shore landing
    (lx -800-gap-200 at the traced landing height): a cleated tread plate on two stringers with
    handrails both sides, resting on a hinge plate on the deck. Positive pitch raises local +x
    (fix job 152), and +lx here runs from the shore up to the deck, so the plate pitch is
    atan2(deck_top - landing, run). The gangway spans (no piles), so no bed trace is needed."""
    rear_lx = -800.0
    shore_lx = rear_lx - gap
    end_lx = shore_lx - GANG_LAND_IN
    land_rel = landing_z - f.oz
    run = rear_lx - end_lx
    drop = 0.0 - land_rel                    # deck tread top (rel 0) minus landing height
    slope_len = math.hypot(run, drop)
    pitch = math.degrees(math.atan2(drop, run))
    mid_lx = (rear_lx + end_lx) / 2.0
    mid_z = land_rel / 2.0
    # hinge plate on the deck at the root, its outer face flush with the deck edge
    f.box("gang_hinge", "dark_metal", -770.0, 0.0, 0.0, 3.0, 60.0, GANG_W + 10.0)
    # tread plate: centreline from (end_lx, land_rel) to (rear_lx, 0); ends butt the shore
    # (bottom buried 3 cm) and the hinge plate (top flush at deck +3)
    f.boxc("gang_slab", "dark_metal", mid_lx, 0.0, mid_z, slope_len, GANG_W, 6.0, pitch=pitch)
    # cleats across the tread every ~28 cm along the slope, sitting on the plate surface
    n = max(3, int(run // 28.0))
    for i in range(1, n + 1):
        t = i / float(n + 1)
        lx_i = end_lx + run * t
        z_i = land_rel + drop * t + 5.0
        f.boxc("gang_cleat", "steel", lx_i, 0.0, z_i, 5.0, GANG_W - 10.0, 4.0, pitch=pitch)
    # stringers under the plate, as rods between the slope ends at ly +/-70 (tops embedded in
    # the plate underside at slope -3)
    for sgn in (-1.0, 1.0):
        f.rope("gang_stringer", "dark_metal", (end_lx + 10.0, sgn * 70.0, land_rel - 6.0),
               (rear_lx - 10.0, sgn * 70.0, -6.0), 4.0)
    # handrail posts standing on the plate (ly +/-74, inside its 160 width) at five stations,
    # rails roped between their tops
    for sgn in (-1.0, 1.0):
        tops = []
        mids = []
        for t in (0.06, 0.28, 0.5, 0.72, 0.94):
            lx_i = end_lx + run * t
            base = land_rel + drop * t + 1.0     # embedded 2 cm into the plate top (+3)
            f.cyl("gang_rail_post", "steel", lx_i, sgn * 74.0, base, base + 102.0, 2.6)
            tops.append((lx_i, sgn * 74.0, base + 100.0))
            mids.append((lx_i, sgn * 74.0, base + 55.0))
        for pts, r_, tag in ((tops, 2.4, "gang_rail_top"), (mids, 1.8, "gang_rail_mid")):
            for a_, b_ in zip(pts, pts[1:]):
                f.rope(tag, "steel", a_, b_, r_)
    bump("gangways")
    return shore_lx, end_lx


# ------------------------------------------------------------------ one whole platform
def build_platform(b, cx, cy, yaw, gap, landing_z, name, accent, rng, bed_of):
    """Queue one floating spa platform into batch b. Frame: +lx out over the water (away from
    shore), -lx toward the gangway shore, oz = deck top (WZ + DECK_TOP). bed_of(lx, ly) returns
    the traced bed height relative to the deck top at a deck-local point (for mooring piles)."""
    oz = WZ + DECK_TOP
    f = Frame(b, cx, cy, oz, yaw)
    # pontoon drums and cross beams under the deck (tops butt the deck base slab at z -16)
    for py in (-700.0, 0.0, 700.0):
        f.rod("pontoon", "black", 0.0, py, -68.0, 1440.0, 48.0, pitch=90.0)
    for px in (-600.0, 0.0, 600.0):
        f.box("deck_beam", "timber_dark", px, 0.0, -44.0, -16.0, 60.0, 1500.0)
    f.box("deck_base", "deck_base", 0.0, 0.0, -16.0, -8.0, DECK_LX - 40.0, DECK_LY - 40.0)
    # planked top: rows along lx over the dark base, each row in butt-jointed board lengths with
    # 4 cm shadow gaps, alternating weathered-pale shades, joints staggered between the thirds
    for k in range(17):
        ly = -1000.0 + k * 125.0
        mk = "timber_light" if k % 3 else "timber"
        shift = ((k % 3) - 1) * 150.0
        joints = [-780.0, -260.0 + shift, 260.0 + shift, 780.0]
        for ja, jb in zip(joints, joints[1:]):
            f.box("deck_plank", mk, (ja + jb) / 2.0, ly, -8.0, 0.0, (jb - ja) - 4.0, 121.0)
    # edge fascia proud of the planks all round (front/back run full width, sides butt between)
    f.box("deck_fascia", "timber_dark", 792.0, 0.0, -14.0, 2.0, 16.0, DECK_LY)
    f.box("deck_fascia", "timber_dark", -792.0, 0.0, -14.0, 2.0, 16.0, DECK_LY)
    for sgn in (-1.0, 1.0):
        f.box("deck_fascia", "timber_dark", 0.0, sgn * 1092.0, -14.0, 2.0, DECK_LX - 32.0, 16.0)
    # mooring piles outside the four corners down to the traced bed, caps, cleats and lines
    for sx, sy in ((950.0, 1230.0), (950.0, -1230.0), (-950.0, -1230.0), (-950.0, 1230.0)):
        bed = bed_of(sx, sy)
        f.cyl("moor_pile", "steel", sx, sy, bed, 85.0, 10.0)
        f.cyl("moor_pile_cap", "white_panel", sx, sy, 85.0, 94.0, 14.0)
        # cleats on the deck inside all four edges, clear of the cabins, plunge pools, planters
        ix, iy = (760.0 if sx > 0 else -760.0), (900.0 if sy > 0 else -900.0)
        f.box("moor_cleat", "steel", ix, iy, 0.0, 9.0, 34.0, 12.0, yaw=-45.0 if sx * sy > 0 else 45.0)
        f.rope("moor_line", "wire", (sx, sy, 82.0), (ix, iy, 10.0), 1.6)
    # entry runner from the gangway hinge plate (face at lx -740) toward the deck centre
    f.box("entry_runner", accent, -570.0, 0.0, 0.0, 1.6, 340.0, 200.0)
    f.box("entry_runner_inlay", "fabric_cream", -570.0, 0.0, 1.6, 2.2, 280.0, 150.0)
    # the two cabins at the rear corners, gangway gap between them at the centre
    sauna(f, rng, name)
    steam_cabin(f, rng)
    # pergola over the lounger row: four posts (front pair at lx -10, in the clear deck between
    # the lounger backs and the plunge pools' entry steps whose rear faces sit at lx 23), beams,
    # timber slats, festoon strings front/rear
    for px in (-260.0, -10.0):
        for py in (-560.0, 560.0):
            f.box("perg_post_foot", "black", px, py, 0.0, 8.0, 26.0, 26.0)
            f.box("perg_post", "white_paint", px, py, 0.0, 245.0, 14.0, 14.0)
    f.box("perg_beam", "white_paint", -260.0, 0.0, 245.0, 260.0, 14.0, 1160.0)
    f.box("perg_beam", "white_paint", -10.0, 0.0, 245.0, 260.0, 14.0, 1160.0)
    for k in range(15):
        ly = -560.0 + k * 80.0
        f.box("perg_slat", "timber_light", -60.0, ly, 260.0, 266.0, 450.0, 16.0)
    festoon(f, (-10.0, -560.0, 238.0), (-10.0, 560.0, 238.0), sag=50.0)
    festoon(f, (-260.0, -560.0, 238.0), (-260.0, 560.0, 238.0), sag=50.0)
    # three loungers facing the water under the pergola, side tables between and beside them
    lounger(f, -60.0, -360.0, "cushion_white")
    lounger(f, -60.0, 0.0, accent)
    lounger(f, -60.0, 360.0, "cushion_white")
    side_table(f, -50.0, -180.0)
    side_table(f, -50.0, 180.0)
    side_table(f, -50.0, 540.0)
    # front row: cold plunge left, warm plunge right, rain shower between them in the walkway
    plunge_pool(f, 420.0, -620.0, False, "plunge_cold")
    plunge_pool(f, 420.0, 620.0, True, "plunge_warm")
    rain_shower(f, 560.0, 0.0)
    towel_bench(f, -80.0, -950.0)
    # swim ladder off the front edge in the front rail gap, with a wet pad on the deck
    f.box("ladder_pad", "black", 755.0, 0.0, 0.0, 1.8, 90.0, 110.0)
    for sgn in (-1.0, 1.0):
        f.cyl("ladder_rail", "steel", 806.0, sgn * 35.0, -120.0, 62.0, 2.6)
        f.rope("ladder_grab", "steel", (806.0, sgn * 35.0, 62.0), (755.0, sgn * 35.0, 96.0), 2.4)
    for z in (-20.0, -52.0, -84.0, -116.0):
        f.box("ladder_rung", "steel", 806.0, 0.0, z - 3.0, z + 3.0, 6.0, 76.0)
    # palm planters at the four corners (inboard of the rails, clear of the plunge pools)
    palm_planter(f, rng, 740.0, -1020.0)
    palm_planter(f, rng, 740.0, 1020.0)
    palm_planter(f, rng, -740.0, -1020.0)
    palm_planter(f, rng, -740.0, 1020.0)
    # rails round front and sides and rear (gaps at ladder and gangway), bollards, name board
    deck_rails(f)
    bollard(f, -760.0, 175.0)
    bollard(f, -760.0, -175.0)
    bollard(f, 750.0, 175.0)
    bollard(f, 750.0, -175.0)
    f.box("front_name_board", "dark_metal", 804.0, 0.0, -12.0, 44.0, 8.0, 520.0)
    size = min(20.0, 480.0 / max(1.0, len(name) * 0.72))
    f.text("front_name", name, 811.0, 0.0, 16.0, size, (255, 238, 205))
    f.light("deck_light", -60.0, 0.0, 300.0, 150.0, 1500.0)
    # the gangway to shore (always: siting only accepts candidates where it can land)
    gangway(f, gap, landing_z)
    bump("spa platforms")


# ------------------------------------------------------------------ siting
def platform_boxes(cx, cy, yaw, gap):
    """(deck_box, gangway_box, landing_box) in world AABBs. The deck box covers the outside
    mooring piles; the gangway box covers the span over the water up to the shore face; the
    landing box covers only the tread plate's shore strip (200 cm inland of the face)."""
    f = Frame(None, cx, cy, 0.0, yaw)
    deck_box = f.aabb(-1100.0, 1100.0, -1400.0, 1400.0)
    shore_lx = -DECK_LX / 2.0 - gap
    gang_box = f.aabb(shore_lx, -DECK_LX / 2.0 + 20.0, -95.0, 95.0)
    land_box = f.aabb(shore_lx - GANG_LAND_IN, shore_lx + 5.0, -80.0, 80.0)
    return deck_box, gang_box, land_box


def try_candidate(clear, cx, cy, yaw, gap, built_centres):
    """Probe one candidate centre. Returns (landing_z, why): (z, "") on success, (None, reason)
    on refusal. A gangway landing on dry shore is required: no landing, no spa."""
    f = Frame(None, cx, cy, 0.0, yaw)
    local_pts = [(0.0, 0.0), (650.0, 900.0), (650.0, -900.0), (-650.0, 900.0), (-650.0, -900.0),
                 (650.0, 0.0), (-650.0, 0.0), (0.0, 900.0), (0.0, -900.0)]
    samples = [f.world(lx, ly) for (lx, ly) in local_pts]
    zs = []
    for (x, y) in samples:
        z, label = trace_point(x, y, [])
        if z is None:
            return None, f"no ground traced at ({x:.0f},{y:.0f})"
        if "water" not in label.lower():
            return None, f"not water at ({x:.0f},{y:.0f}): hits {label or 'nothing'}"
        if abs(z - WZ) > 80.0:
            return None, f"traced water z {z:.0f} is not the bay level {WZ:.0f} at ({x:.0f},{y:.0f})"
        zs.append(z)
    if max(zs) - min(zs) > 80.0:
        return None, f"water levels disagree ({min(zs):.0f}..{max(zs):.0f})"
    bed = floor_z(cx, cy, WZ)
    if bed is not None and bed > WZ - 5.0:
        return None, f"bed traced at {bed:.0f} is above the water at the centre (dry land or another deck)"
    deck_box, gang_box, land_box = platform_boxes(cx, cy, yaw, gap)
    # keep-outs over the deck, gangway span and landing strip
    shore_lx = -DECK_LX / 2.0 - gap
    probe = samples + [f.world(shore_lx, 0.0), f.world(shore_lx - GANG_LAND_IN, 0.0),
                       f.world(-DECK_LX / 2.0 - 200.0, 0.0)]
    for (px, py) in probe:
        if keepout(px, py):
            return None, f"inside the River Walk keep-out at ({px:.0f},{py:.0f})"
        if in_shipping_lane(px, py):
            return None, f"inside the ship-channel lane at ({px:.0f},{py:.0f})"
        if math.hypot(px, py) >= 36000.0:
            d = abs((math.degrees(math.atan2(py, px)) - HC + 180.0) % 360.0 - 180.0)
            if d <= 32.0:
                return None, f"inside the ship-channel wedge at ({px:.0f},{py:.0f})"
    for (bx, by) in built_centres:
        if math.hypot(cx - bx, cy - by) < MIN_SPACING:
            return None, "too close to another floating spa this run"
    for (nm, ex0, ex1, ey0, ey1) in EXCL:
        rect = (ex0, ex1, ey0, ey1)
        if rects_overlap(deck_box, rect):
            return None, f"deck overlaps {nm}"
        if rects_overlap(gang_box, rect):
            return None, f"gangway span overlaps {nm}"
    # the landing: dry shore at the plate end and both plate edges, near-level, near deck height
    endl = (shore_lx - GANG_LAND_IN, 0.0)
    lzs = []
    for s in (-110.0, 0.0, 110.0):
        x, y = f.world(endl[0], endl[1] + s)
        z, label = trace_point(x, y, [])
        if z is None or not is_shore(label):
            return None, f"gangway landing at ({x:.0f},{y:.0f}) is not dry shore: hits {label or 'nothing'}"
        if keepout(x, y):
            return None, f"gangway landing inside the River Walk keep-out at ({x:.0f},{y:.0f})"
        lzs.append(z)
    if max(lzs) - min(lzs) > 60.0:
        return None, f"gangway landing ground is not level ({min(lzs):.0f}..{max(lzs):.0f})"
    landing_z = lzs[1]
    drop = (WZ + DECK_TOP) - landing_z
    if not (-40.0 <= drop <= 180.0):
        return None, f"gangway landing drop {drop:.0f} cm outside -40..180"
    why = clear.blocked_by(*deck_box, WZ - 1100.0, WZ + CHECK_TOP, margin=50.0)
    if why is not None:
        return None, f"deck box blocked by {why}"
    gz0 = min(landing_z, WZ + DECK_TOP) - 140.0
    gz1 = max(landing_z, WZ + DECK_TOP) + 190.0
    why = clear.blocked_by(*gang_box, gz0, gz1, margin=0.0)
    if why is not None:
        return None, f"gangway box blocked by {why}"
    why = clear.blocked_by(*land_box, landing_z - 12.0, landing_z + 14.0, margin=0.0)
    if why is not None:
        return None, f"gangway landing plate blocked by {why}"
    return landing_z, ""


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    load_meshes()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)     # the only actors this script ever destroys are its own pfspx_*
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    # allow_water=True: this job floats, like jobs 29/372/397/398. It waives only the coarse
    # bay-water plan rectangles; the traced water, bed and dry-shore checks above are the real
    # water protection, and every real obstacle still blocks in is_clear.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    merged = Batch()
    built = 0
    built_centres = []
    for (site_name, name, pcx, pcy, yaw, (ox, oy), (alo, ahi), along_axis) in SITES:
        accent = ACCENTS[built % len(ACCENTS)]
        placed = False
        for along in ALONG_SEQ:
            if placed:
                break
            for off in OFF_SEQ:
                gap = GANG_BASE_GAP + off
                if not (MIN_GAP <= gap <= MAX_GAP):
                    continue
                if along_axis == "y":
                    cx, cy = pcx + ox * off, pcy + along
                    centre_along = cy
                else:
                    cx, cy = pcx + along, pcy + oy * off
                    centre_along = cx
                if not (alo <= centre_along <= ahi):
                    continue    # deck would run off the end of this site's shore stretch
                landing_z, why = try_candidate(clear, cx, cy, yaw, gap, built_centres)
                if why:
                    log(f"skip '{name}' ({site_name}) candidate ({cx:.0f},{cy:.0f}) "
                        f"gap {gap:.0f}: {why}")
                    continue
                deck_box, gang_box, land_box = platform_boxes(cx, cy, yaw, gap)
                dz0, dz1 = WZ - 1100.0, WZ + CHECK_TOP
                gz0 = min(landing_z, WZ + DECK_TOP) - 140.0
                gz1 = max(landing_z, WZ + DECK_TOP) + 190.0
                if not clear.is_clear(*deck_box, dz0, dz1, margin=50.0,
                                      what=f"'{name}' spa deck at ({cx:.0f},{cy:.0f})"):
                    continue
                if not clear.is_clear(*gang_box, gz0, gz1, margin=0.0,
                                      what=f"'{name}' gangway span"):
                    continue
                if not clear.is_clear(*land_box, landing_z - 12.0, landing_z + 14.0, margin=0.0,
                                      what=f"'{name}' gangway landing plate"):
                    continue

                def bed_of(lx, ly, _cx=cx, _cy=cy, _yaw=yaw):
                    """Traced bed relative to the deck top at a deck-local point: the pile bottoms
                    run 15 cm into the traced bed, clamped so a deep trace cannot make a silly pile."""
                    wx, wy = rel(_cx, _cy, _yaw, lx, ly)
                    fz = floor_z(wx, wy, WZ)
                    if fz is None:
                        return -400.0
                    return max(min(fz - (WZ + DECK_TOP) - 15.0, -140.0), -1150.0)

                rng = random.Random(748000 + int(abs(cx)) + int(abs(cy)) + built)
                sb = Batch()
                try:
                    build_platform(sb, cx, cy, yaw, gap, landing_z, name, accent, rng, bed_of)
                except Exception as e:  # noqa: BLE001
                    log(f"FAILED building '{name}', its pieces dropped: {e}\n{traceback.format_exc()[-1500:]}")
                    placed = True     # a builder fault is not a spot fault: do not retry elsewhere
                    break
                merged.merge(sb)
                clear.claim(*deck_box, dz0, dz1)
                clear.claim(*gang_box, gz0, gz1)
                clear.claim(*land_box, landing_z - 12.0, landing_z + 14.0)
                built += 1
                built_centres.append((cx, cy))
                placed = True
                log(f"built '{name}' ({site_name}: sauna + steam cabin + 2 plunge pools + "
                    f"3 loungers + gangway) at ({cx:.0f},{cy:.0f}), yaw {yaw:.0f}, "
                    f"water z {WZ:.0f}, deck top {WZ + DECK_TOP:.0f}, "
                    f"gangway {gap + GANG_LAND_IN:.0f} cm to shore z {landing_z:.0f}")
                break
        if not placed:
            log(f"skip '{name}': no clear floating spa spot with a gangway landing in the {site_name}")

    pieces = merged.flush()
    log(f"built {built} floating spa platform(s), {pieces} instanced pieces total")
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log(f"clearance-rejected final checks: {clear.skipped}")
    log("nothing hidden, no existing actor moved or removed; only pfspx_* actors from the previous run destroyed")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG) + "\n")
except Exception:  # noqa: BLE001
    pass
