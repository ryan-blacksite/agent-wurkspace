"""par_float_spas (SWARM.md job 665, label prefix pfltx_, folder City/Paradise/FloatSpas):
Floating spa decks in the lagoons: timber platforms with hot tubs, saunas, cold plunges, loungers,
a boardwalk to shore.

Ryan's request (SWARM.md job table row 665, word for word): "Floating spa decks in the lagoons:
timber platforms with hot tubs, saunas, cold plunges, loungers, a boardwalk to shore".

Governing sections (SWARM.md intro): the Dec 13 utopia rule (add hangout places, never tear out
what is built), the City build-out rules (RULES.md: additions only, every spot checked with
city_clear.py, stay in your job's places, scripts only) and the Outside cleanup look (whites,
greys, glass, brushed and dark metal; real proportions; invented names; no people). The Paradise
layer pattern: your own prefix and folder, Clearance before every piece, skip and log anything not
clear. The deck and sauna are weathered pale timber because the job asks for timber platforms;
all furniture stays white, grey, glass and dark metal (no browns on furniture).

What it builds and where (found at run time, nothing guessed in advance): up to four floating spa
decks, each an 18 m x 14 m planked timber platform floating on the water of an existing lagoon or
lake - the big water bodies already built by the Lakeside, Lagoon Resort, waterpark and lakeside /
resort amenity jobs (their water rectangles are read from the level at run time and merged into
bodies, as par_cabana_islands.py reads them; a body must be at least 30 m x 26 m). Each deck, on
dark pontoon drums under a planked timber top with dark edge fascia, mooring piles outside the
corners with lines to deck cleats, and warm bollard lanterns:
a glass-fronted sauna cabin at the rear-left (pale timber walls with battens, benches and a stone
heater glimpsed through the glass, dark roof with a vent, the deck's lit invented name on its
front), a tea counter at the rear-right (stone counter, back shelves with jars, canopy, stools),
a slatted pergola over a row of three loungers with side tables and festoon strings, two stave
hot tubs at the front corners (steel-banded timber staves, stone rims, steaming water, rolled
covers, entry steps, heater boxes), a rectangular cold plunge between them (stone walls and
coping, icy water surface, outside steps and a ladder), an outdoor rain shower beside the plunge,
a towel bench at the entry, and a swim ladder off the front edge. Access is a plank boardwalk on
piles with steel rails from the deck's rear edge to the nearest shore of the same water body,
landing on dry traced ground with steps down when the shore is lower. A candidate is only used
when that boardwalk can land (gap to the shore 0.5 m to 16.5 m past the deck edge, dry level
landing), because the row asks for a boardwalk to shore on every deck; otherwise the candidate
is logged and the next offset for that body is tried.

Siting, checked for every deck before anything is queued: traced water (the hit actor's label
names water) at the centre, the four inset deck corners and the four edge midpoints, all within
80 cm of one level - that level is the water surface the deck floats on (deck top 55 cm over it);
traced water just past the rear edge where the boardwalk starts; the River Walk keep-out
(rw_keepout.py), the ship-channel lane (city_ocean.py's heading, as par_swim_platforms.py checks
it), the marina and port exclusions, and this run's other spas (3.8 m centre spacing) all refused;
and every clearance box (deck with its outside mooring piles, and the boardwalk) passes
city_clear.Clearance.is_clear with the bay-water rectangles still protected, so no spa can land
in the bay, on Ryan's tower or on another job's building, deck or boat. After the checks pass,
all boxes are claimed together (deck first, boardwalk second - the fix-job lesson: a claim made
before a later check can block the job's own next piece). A body with no passing candidate is
logged and skipped, and the run ends cleanly.

Helpers read and reused: city_clear.py (Clearance for every box, ground/water traces; allow_water
stays off, so the bay rectangles in Protected still block), rw_keepout.py (rw_keepout on every
candidate point), and the builders of par_cabana_islands.py (Batch/Frame instancing, lounger,
palm/shrub, festoon and bollard pieces, TextRender signs, shadowless lights, water-body
reconnaissance and boardwalk siting) and par_day_spas.py (spa water and steam materials). Every
material and mesh path reused was checked under unreal/Content/ on this branch; new assets: none
(existing materials and the project's real palm/shrub meshes only, with built fallbacks if a real
mesh is missing at run time).

Safety: the ONLY actors ever destroyed are pfltx_* from a previous run of this script (destroyed
after every material/mesh is loaded, so a missing asset leaves the old build intact). Nothing
existing is moved, rotated, rescaled, re-materialled, hidden or deleted; nothing is hidden by
this job. No people, no real brands.

Run in the live editor (PC session only):  py "Scripts/par_float_spas.py"
Log: par_float_spas.txt next to this script. Never saves. Safe to re-run (destroys only
pfltx_* first). Units are cm, z is up.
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

P = "pfltx_"
FOLDER = "City/Paradise/FloatSpas"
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
    "timber_dark": [LX + "M_Lifex_WoodDark", RB + "M_RBT_Timber"],
    "deck_base": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "stone_white": [SFMI + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", SFMI + "MI_SF_BlackStone"],
    "white_panel": [PLZ + "M_PLZ_White", SFMI + "MI_SF_PaleStone"],
    "white_paint": [SFMI + "MI_SF_PaintCream", PLZ + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", SFMI + "MI_SF_BlackMetal"],
    "dark_metal": [SFMI + "MI_SF_BlackMetal", PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SFMI + "MI_SF_BrassGold"],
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
    "jar_amber": [SFMI + "MI_SF_Bottle", SFMI + "MI_SF_Glass"],
    "fruit": [LX + "M_Lifex_FruitGreen", LX + "M_Lifex_FruitRed"],
}
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
}
REAL = {}              # mesh key -> True, only the kit meshes that loaded
PALM_H = [950.0]       # SM_ext_palm height at scale 1 (from its bounds when it loads)

SPA_NAMES = ["Stillwater Float Spa", "Alba Lagoon Spa", "Casa Serena Float Spa",
             "The Plunge Raft Spa", "Lumeri Lagoon Spa", "Vela Calma Spa",
             "The Warmwater Spa", "Fern Drift Float Spa"]
ACCENTS = ("fabric_teal", "fabric_navy", "fabric_sage", "fabric_coral")
JARS = ("jar_clear", "jar_amber", "fruit")

# Water bodies are discovered from these earlier jobs' water actors (read-only): the Lakeside
# lake (lakx_), the Lagoon Resort lagoon (rsrx_), the waterpark (amwpx_), lakeside amenity
# floating decks (amlkx_), resort amenity lagoons (amrsx_), and their life/hangout layers.
# Bay-water jobs (pisx_, plvx_, pspfx_, pwtx_) are deliberately absent: 665 is lagoons, and the
# bay rectangles stay protected in Clearance anyway.
WATER_PREFIXES = ("lakx_", "rsrx_", "amwpx_", "amlkx_", "amrsx_", "rsrl_", "lakl_", "hrsx_")
MIN_BODY_W, MIN_BODY_D = 3000.0, 2600.0   # smallest water body that takes an 18 m x 14 m deck
MAX_SPAS = 4
MIN_SPACING = 3800.0                      # centre-to-centre between this run's spas

DECK_LX, DECK_LY = 1800.0, 1400.0         # platform size (lx forward, ly left)
DECK_TOP = 55.0                           # deck top over the traced water surface
CHECK_TOP = 780.0                         # clearance height over the water (palm crowns are tallest)
MAX_BOARDWALK = 1900.0                    # longest boardwalk past the deck edge (19 m)
MIN_BOARDWALK = 300.0                     # shortest boardwalk extension past the deck edge
MAX_LIGHTS = 16

# Keep-outs other jobs own (rect x0, x1, y0, y1, cm), as par_cabana_islands.py reads them.
MARINA_EXCL = (6500.0, 17600.0, 5600.0, 12100.0)    # city_marina (job 29)
PORT_EXCL = (9000.0, 25000.0, 11000.0, 33000.0)     # port_entry island search (job 61) + 3 m

# city_ocean.py's ship channel (cited, not imported: that script builds on import).
HC, HW, HF, R0 = 40.0, 12.0, 10.0, 40000.0

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0}
M = {}
BODIES = []            # {"x0","x1","y0","y1","label"} merged water-body rectangles
_world = [None]
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

# A traced point is a buildable shore only if its actor label names ground and nothing else
# (as par_cabana_islands.py reads landing ground; the boardwalk steps down to it).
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
            h = max(bb.max.z - bb.min.z, 1.0)
            PALM_H[0] = h
        except Exception as e:  # noqa: BLE001
            log(f"  note: {key} bounds not read ({e}); assuming the default height")
    log(f"real meshes: {len(REAL)} of {len(MESH_PATHS)} loaded"
        + (f"; palm {PALM_H[0]:.0f} cm tall at scale 1" if REAL else ""))


# ------------------------------------------------------------------ water reconnaissance (read-only)
def discover_bodies():
    """World rectangles of every other job's lagoon/lake water, merged into bodies. Read-only.
    Instanced water (the oval lake ellipsoids, the wide lagoon cylinders, waterpark sheets) is
    read instance by instance, as par_cabana_islands.py reads pools; subsampled past 800
    instances since these rectangles are siting data only."""
    rects = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(WATER_PREFIXES):
            continue
        if "water" not in label.lower():
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = c.static_mesh
            if sm is None or not c.is_visible():
                continue
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                bb = sm.get_bounding_box()
                lo, hi = bb.min, bb.max
                corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y)
                           for z in (lo.z, hi.z)]
                try:
                    n = c.get_instance_count()
                except Exception:  # noqa: BLE001
                    continue
                step = 1
                if n > 800:
                    step = int(math.ceil(n / 800.0))
                for i in range(0, n, step):
                    try:
                        t = c.get_instance_transform(i, True)
                        pts = [t.transform_location(p) for p in corners]
                    except Exception:  # noqa: BLE001
                        continue
                    rects.append((min(p.x for p in pts), max(p.x for p in pts),
                                  min(p.y for p in pts), max(p.y for p in pts), label))
            else:
                try:
                    o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                    rects.append((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, label))
                except Exception:  # noqa: BLE001
                    continue
    # merge rectangles that touch (grow 60 cm) into bodies: one body per lagoon/lake
    merged = []
    for r in rects:
        box = list(r)
        placed = False
        for m in merged:
            if (box[0] - 60.0 < m[1] and box[1] + 60.0 > m[0]
                    and box[2] - 60.0 < m[3] and box[3] + 60.0 > m[2]):
                m[0], m[1] = min(m[0], box[0]), max(m[1], box[1])
                m[2], m[3] = min(m[2], box[2]), max(m[3], box[3])
                placed = True
                break
        if not placed:
            merged.append(box)
    # a second pass: a rectangle can bridge two bodies that each touched it
    changed = True
    while changed:
        changed = False
        for i in range(len(merged)):
            for j in range(i + 1, len(merged)):
                a, b = merged[i], merged[j]
                if (a[0] - 60.0 < b[1] and b[0] - 60.0 < a[1]
                        and a[2] - 60.0 < b[3] and b[2] - 60.0 < a[3]):
                    a[0], a[1] = min(a[0], b[0]), max(a[1], b[1])
                    a[2], a[3] = min(a[2], b[2]), max(a[3], b[3])
                    del merged[j]
                    changed = True
                    break
            if changed:
                break
    for m in merged:
        if m[1] - m[0] >= MIN_BODY_W and m[3] - m[2] >= MIN_BODY_D:
            BODIES.append({"x0": m[0], "x1": m[1], "y0": m[2], "y1": m[3], "label": m[4]})
    BODIES.sort(key=lambda b: -((b["x1"] - b["x0"]) * (b["y1"] - b["y0"])))
    log(f"water reconnaissance: {len(rects)} water rectangles from {len(WATER_PREFIXES)} jobs' "
        f"prefixes; {len(BODIES)} bodies at least {MIN_BODY_W:.0f} x {MIN_BODY_D:.0f} cm:")
    for b in BODIES:
        log(f"  body ({(b['x0'] + b['x1']) / 2.0:.0f},{(b['y0'] + b['y1']) / 2.0:.0f}) "
            f"{b['x1'] - b['x0']:.0f} x {b['y1'] - b['y0']:.0f} cm, sample {b['label']}")


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def in_shipping_lane(x, y):
    """city_ocean.py's channel: heading 40 deg, half width 12 deg + 10 deg falloff, from 400 m out."""
    if math.hypot(x, y) < R0:
        return False
    d = abs((math.degrees(math.atan2(y, x)) - HC + 180.0) % 360.0 - 180.0)
    return d <= HW + HF


# ------------------------------------------------------------------ traces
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
    """True when a traced hit names a shore a boardwalk may land on (never water or furniture)."""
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
    with them. flush() makes one ISM actor per queue. A spa builds into its own Batch, merged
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
    """A local frame: lx forward (out over the water), ly left along the deck, z up from oz
    (the spa deck top). Parts take z0..z1 (bottom and top) unless named *c (a centre height)."""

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

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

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
    small ellipsoid crown head (the real mesh is on main; the fallback only loses the fronds)."""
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
    """A pool lounger 176 long: feet toward +lx, stepped reclined back at -lx, a towel on the pad
    (par_cabana_islands.py's lounger, at deck level)."""
    for u in (-68.0, 68.0):
        for v in (-24.0, 24.0):
            f.box("lounger_leg", "black", lx + u, ly + v, 0.0, 26.0, 6.0, 6.0)
    f.box("lounger_frame", "black", lx, ly, 26.0, 34.0, 176.0, 64.0)
    f.box("lounger_pad", cushion, lx + 6.0, ly, 34.0, 44.0, 164.0, 58.0)
    f.box("lounger_back", cushion, lx - 80.0, ly, 34.0, 62.0, 16.0, 58.0)
    f.box("lounger_back", cushion, lx - 92.0, ly, 58.0, 88.0, 14.0, 58.0)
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


# ------------------------------------------------------------------ the sauna cabin
def sauna(f, rng, name):
    """The glass-fronted sauna at the deck's rear-left, centred (-620,-400), footprint 380 x 420:
    pale timber walls with battens, a glazed front with a door, two bench tiers and a stone heater
    inside, a dark flat roof with a vent, the deck name lit on the front header."""
    # plinth and floor
    f.box("sauna_plinth", "stone_dark", -620.0, -400.0, 0.0, 8.0, 400.0, 440.0)
    f.box("sauna_floor", "timber_dark", -620.0, -400.0, 8.0, 14.0, 360.0, 380.0)
    # rear wall (lx -810 face) and side walls, with vertical battens standing proud outside
    f.box("sauna_rear_wall", "timber", -795.0, -400.0, 14.0, 250.0, 20.0, 420.0)
    for sgn in (-1.0, 1.0):
        f.box("sauna_side_wall", "timber", -620.0, -400.0 + sgn * 200.0, 14.0, 250.0, 380.0, 20.0)
    for k in range(8):                      # battens on the rear face
        by = -580.0 + k * 52.0
        f.box("sauna_batten", "timber_light", -808.0, by, 18.0, 246.0, 6.0, 12.0)
    for sgn in (-1.0, 1.0):                 # battens on the side faces
        for k in range(7):
            bx = -780.0 + k * 54.0
            f.box("sauna_batten", "timber_light", bx, -400.0 + sgn * 213.0, 18.0, 246.0, 12.0, 6.0)
    # glazed front (+lx face at -430): sill, header, posts, glass sections and a glass door
    fx = -440.0
    f.box("sauna_sill", "timber_dark", fx, -400.0, 14.0, 34.0, 22.0, 420.0)
    f.box("sauna_header", "dark_metal", fx, -400.0, 224.0, 250.0, 22.0, 420.0)
    for py in (-600.0, -445.0, -355.0, -200.0):
        f.box("sauna_front_post", "dark_metal", fx, py, 34.0, 224.0, 16.0, 14.0)
    f.box("sauna_glass", "glass", fx, -522.0, 38.0, 220.0, 4.0, 148.0)
    f.box("sauna_glass", "glass", fx, -278.0, 38.0, 220.0, 4.0, 148.0)
    f.box("sauna_door_glass", "glass", fx, -400.0, 38.0, 220.0, 4.0, 76.0)
    f.box("sauna_door_rail", "dark_metal", fx, -400.0, 34.0, 44.0, 10.0, 90.0)
    f.box("sauna_door_rail", "dark_metal", fx, -400.0, 212.0, 222.0, 10.0, 90.0)
    f.cyl("sauna_door_handle", "steel", -424.0, -368.0, 92.0, 132.0, 2.5)
    # interior: backrest slats on the rear wall, two bench tiers, supports, heater with stones
    for zc in (132.0, 158.0, 184.0):
        f.box("sauna_backrest", "timber_light", -780.0, -400.0, zc - 7.0, zc + 7.0, 6.0, 360.0)
    f.box("sauna_bench_upper", "timber_light", -750.0, -400.0, 105.0, 113.0, 60.0, 360.0)
    f.box("sauna_bench_lower", "timber_light", -685.0, -400.0, 58.0, 66.0, 60.0, 360.0)
    for py in (-560.0, -240.0):
        f.box("sauna_bench_support", "timber_dark", -750.0, py, 14.0, 105.0, 44.0, 14.0)
        f.box("sauna_bench_support", "timber_dark", -685.0, py, 14.0, 58.0, 44.0, 14.0)
    f.box("sauna_heater", "dark_metal", -480.0, -240.0, 14.0, 78.0, 55.0, 55.0)
    for dx, dy in ((-12.0, -10.0), (12.0, -8.0), (0.0, 12.0), (-10.0, 14.0), (14.0, 12.0)):
        f.ell("sauna_heater_stone", "stone_dark", -480.0 + dx, -240.0 + dy, 86.0, 15.0, 13.0, 11.0)
    f.cyl("sauna_flue", "steel", -480.0, -240.0, 78.0, 250.0, 6.0)
    # roof: slab, black fascia all round, raised cap and a vent stack
    f.box("sauna_roof", "white_panel", -620.0, -400.0, 250.0, 262.0, 440.0, 480.0)
    f.box("sauna_fascia", "black", -405.0, -400.0, 240.0, 262.0, 8.0, 480.0)
    f.box("sauna_fascia", "black", -845.0, -400.0, 240.0, 262.0, 8.0, 480.0)
    for sgn in (-1.0, 1.0):
        f.box("sauna_fascia", "black", -625.0, -400.0 + sgn * 236.0, 240.0, 262.0, 432.0, 8.0)
    f.box("sauna_roofcap", "dark_metal", -620.0, -400.0, 262.0, 270.0, 300.0, 340.0)
    f.cyl("sauna_vent", "steel", -700.0, -300.0, 270.0, 312.0, 10.0)
    f.cyl("sauna_vent_cap", "dark_metal", -700.0, -300.0, 312.0, 320.0, 16.0)
    # wall lantern beside the door and the deck's lit name on the header (face lx -429, text 7 cm out)
    f.box("sauna_lantern", "glow", -424.0, -200.0, 196.0, 218.0, 8.0, 18.0)
    f.box("sauna_name_board", "dark_metal", -426.0, -400.0, 228.0, 248.0, 6.0, 320.0)
    size = min(17.0, 300.0 / max(1.0, len(name) * 0.72))
    f.text("sauna_name", name, -419.0, -400.0, 238.0, size, (255, 238, 205))
    f.light("sauna_light", -405.0, -200.0, 205.0, 110.0, 1100.0)
    bump("saunas")


# ------------------------------------------------------------------ the tea counter
def tea_counter(f, rng, accent):
    """The tea and juice counter at the rear-right, centred (-620,420): stone counter facing +lx,
    back cabinet with two jar shelves under a canopy roof, stools in front, kettle and glasses on top."""
    f.box("tea_plinth", "black", -600.0, 420.0, 0.0, 8.0, 200.0, 420.0)
    f.box("tea_body", "stone_white", -600.0, 420.0, 8.0, 104.0, 170.0, 400.0)
    f.box("tea_front", "dark_metal", -510.0, 420.0, 16.0, 94.0, 10.0, 370.0)
    f.box("tea_trim", "brass", -503.0, 420.0, 96.0, 102.0, 3.0, 370.0)
    f.box("tea_top", "table_top", -595.0, 420.0, 104.0, 112.0, 210.0, 450.0)
    # back cabinet and shelves with jars, against the rear edge
    f.box("tea_cabinet", "white_panel", -775.0, 420.0, 0.0, 92.0, 55.0, 380.0)
    f.box("tea_cabinet_top", "table_top", -775.0, 420.0, 92.0, 98.0, 65.0, 390.0)
    for shelf_z in (140.0, 186.0):
        f.box("tea_shelf", "timber_light", -778.0, 420.0, shelf_z, shelf_z + 5.0, 36.0, 380.0)
        for i in range(6):
            jy = 260.0 + i * 64.0 + rng.uniform(-5.0, 5.0)
            mk = JARS[(i + int(shelf_z)) % len(JARS)]
            f.cyl("tea_jar", mk, -778.0, jy, shelf_z + 5.0, shelf_z + 27.0, 9.0)
            f.cyl("tea_jar_lid", "dark_metal", -778.0, jy, shelf_z + 27.0, shelf_z + 31.0, 9.5)
    # folded towels on the cabinet top
    for k in range(3):
        f.box("tea_towel_stack", "towel_white", -775.0, 300.0, 98.0 + k * 9.0, 106.0 + k * 9.0, 40.0, 52.0)
    # canopy on four posts (front pair rises from the counter top), layered roof
    for py in (245.0, 595.0):
        f.box("tea_post", "white_paint", -790.0, py, 0.0, 245.0, 12.0, 12.0)
        f.box("tea_post", "white_paint", -500.0, py, 112.0, 245.0, 12.0, 12.0)
    f.box("tea_beam", "white_paint", -506.0, 420.0, 230.0, 245.0, 12.0, 362.0)
    f.box("tea_roof", "white_panel", -655.0, 420.0, 245.0, 259.0, 350.0, 420.0)
    f.box("tea_fascia", "black", -485.0, 420.0, 237.0, 259.0, 8.0, 420.0)
    f.box("tea_fascia", "black", -825.0, 420.0, 237.0, 259.0, 8.0, 420.0)
    for sgn in (-1.0, 1.0):
        f.box("tea_fascia", "black", -655.0, 420.0 + sgn * 206.0, 237.0, 259.0, 332.0, 8.0)
    for dy in (320.0, 420.0, 520.0):
        f.cyl("tea_pendant_rod", "black", -540.0, dy, 190.0, 230.0, 1.6)
        f.ell("tea_pendant", "bulb", -540.0, dy, 182.0, 9.0, 9.0, 11.0)
    # on the counter: kettle, glasses, teapot; stools in front of the counter
    f.cyl("tea_kettle", "steel", -610.0, 320.0, 112.0, 132.0, 11.0)
    f.cyl("tea_kettle_lid", "dark_metal", -610.0, 320.0, 132.0, 138.0, 7.0)
    f.ell("tea_pot", accent, -620.0, 510.0, 122.0, 16.0, 16.0, 11.0)
    for i, dy in enumerate((380.0, 400.0, 420.0)):
        f.cyl("tea_glass", "jar_clear", -560.0, dy, 112.0, 122.0 + i, 3.2)
    for dy in (310.0, 420.0, 530.0):
        f.cyl("tea_stool_foot", "dark_metal", -420.0, dy, 0.0, 8.0, 15.0)
        f.cyl("tea_stool_stem", "steel", -420.0, dy, 8.0, 64.0, 3.0)
        f.cyl("tea_stool_seat", "dark_metal", -420.0, dy, 64.0, 72.0, 21.0)
    bump("tea counters")


# ------------------------------------------------------------------ hot tubs and the cold plunge
def _tub_ring(f, cx, cy, r, z0, z1, sx, sy, mk, label, n=16):
    """One butt-jointed ring of stave boxes round (cx, cy): boxes turned with the angle, sx radial."""
    for k in range(n):
        a = 360.0 * k / n
        px, py = rel(cx, cy, a, r, 0.0)
        f.box(label, mk, px, py, z0, z1, sx, sy, yaw=a)


def hot_tub(f, rng, cx, cy, r, accent, tag):
    """One stave hot tub at (cx, cy): timber stave walls with two steel bands, a stone rim ring,
    steaming water below the rim, a rolled cover at the back and entry steps on the deck side
    (-lx). Its heater box is placed clear of the neighbours by tub_heater()."""
    f.cyl(f"{tag}_plinth", "stone_dark", cx, cy, 0.0, 8.0, r + 12.0)
    _tub_ring(f, cx, cy, r, 8.0, 86.0, 14.0, max(20.0, 2.0 * r * math.tan(math.pi / 16.0) - 3.0),
              "timber", f"{tag}_stave")
    _tub_ring(f, cx, cy, r + 1.0, 24.0, 31.0, 18.0, max(20.0, 2.0 * (r + 1.0) * math.tan(math.pi / 16.0) - 1.0),
              "dark_metal", f"{tag}_band")
    _tub_ring(f, cx, cy, r + 1.0, 66.0, 73.0, 18.0, max(20.0, 2.0 * (r + 1.0) * math.tan(math.pi / 16.0) - 1.0),
              "dark_metal", f"{tag}_band")
    f.cyl(f"{tag}_liner", "stone_dark", cx, cy, 8.0, 58.0, r - 8.0)
    f.cyl(f"{tag}_water", "water", cx, cy, 62.0, 70.0, r - 12.0)
    _tub_ring(f, cx, cy, r, 86.0, 95.0, 26.0, max(20.0, 2.0 * r * math.tan(math.pi / 16.0) - 1.0),
              "white_panel", f"{tag}_rim")
    # rolled cover resting on the back rim (-lx side), axis along ly, bottom butting the rim top
    f.rod(f"{tag}_cover_roll", accent, cx - r + 16.0, cy, 112.0, 2.0 * r - 60.0, 17.0, roll=90.0)
    f.rod(f"{tag}_cover_strap", "dark_metal", cx - r + 16.0, cy - 40.0, 112.0, 10.0, 18.0, roll=90.0)
    f.rod(f"{tag}_cover_strap", "dark_metal", cx - r + 16.0, cy + 40.0, 112.0, 10.0, 18.0, roll=90.0)
    # entry steps on the -lx (deck) side, butted to the rim
    f.box(f"{tag}_step_low", "timber_dark", cx - r - 62.0, cy, 0.0, 34.0, 50.0, 110.0)
    f.box(f"{tag}_step_high", "timber_dark", cx - r - 28.0, cy, 34.0, 68.0, 36.0, 110.0)
    # steam: three very flat, wide wisps just over the water (no shadow)
    for dx, dy, rx in ((0.0, 0.0, r * 0.55), (-r * 0.3, r * 0.25, r * 0.4), (r * 0.25, -r * 0.3, r * 0.35)):
        f.ell(f"{tag}_steam", "steam", cx + dx, cy + dy, 84.0, rx, rx * 0.7, 7.0)
    bump("hot tubs")


def tub_heater(f, cx, cy, tub_cx, tub_cy, tub_r):
    """A heater box beside a tub with a pipe rod into the tub wall."""
    f.box("tub_heater", "dark_metal", cx, cy, 0.0, 62.0, 55.0, 55.0)
    f.box("tub_heater_top", "steel", cx, cy, 62.0, 68.0, 48.0, 48.0)
    f.cyl("tub_heater_stack", "steel", cx, cy, 68.0, 110.0, 6.0)
    # pipe from the heater top toward the nearest tub rim point
    a = math.degrees(math.atan2(cy - tub_cy, cx - tub_cx))
    ex, ey = rel(tub_cx, tub_cy, a, tub_r + 6.0, 0.0)
    f.rope("tub_heater_pipe", "steel", (cx, cy, 60.0), (ex, ey, 55.0), 4.0)
    bump("tub heaters")


def cold_plunge(f, rng):
    """The rectangular cold plunge at the front centre (520,40), outer 330 x 300: stone walls and
    coping round open icy water, entry steps on the deck side, a ladder on the +ly side wall."""
    cx, cy = 520.0, 40.0
    # walls: long pair (ly faces) full length, short pair butted between them
    f.box("plunge_wall", "stone_white", cx, cy - 141.0, 0.0, 78.0, 330.0, 18.0)
    f.box("plunge_wall", "stone_white", cx, cy + 141.0, 0.0, 78.0, 330.0, 18.0)
    f.box("plunge_wall", "stone_white", cx - 156.0, cy, 0.0, 78.0, 18.0, 264.0)
    f.box("plunge_wall", "stone_white", cx + 156.0, cy, 0.0, 78.0, 18.0, 264.0)
    # coping rim proud of the walls all round
    f.box("plunge_coping", "white_panel", cx, cy - 146.0, 78.0, 88.0, 352.0, 34.0)
    f.box("plunge_coping", "white_panel", cx, cy + 146.0, 78.0, 88.0, 352.0, 34.0)
    f.box("plunge_coping", "white_panel", cx - 161.0, cy, 78.0, 88.0, 34.0, 258.0)
    f.box("plunge_coping", "white_panel", cx + 161.0, cy, 78.0, 88.0, 34.0, 258.0)
    # basin floor and the icy water surface butted to the inner walls (top 13 cm below the coping)
    f.box("plunge_floor", "stone_dark", cx, cy, 28.0, 38.0, 294.0, 264.0)
    f.box("plunge_water", "water", cx, cy, 55.0, 65.0, 294.0, 264.0)
    for dx, dy in ((-90.0, -70.0), (60.0, 40.0), (110.0, -90.0), (-40.0, 90.0)):
        f.ell("plunge_ice", "towel_white", cx + dx, cy + dy, 66.0, 22.0, 15.0, 2.5)
    # entry steps on the -lx side, butted to the wall
    f.box("plunge_step_low", "timber_dark", cx - 236.0, cy, 0.0, 32.0, 48.0, 150.0)
    f.box("plunge_step_high", "timber_dark", cx - 190.0, cy, 32.0, 62.0, 44.0, 150.0)
    # ladder on the +ly side wall: two rails standing on the deck outside the coping, rungs between
    for lx_r in (cx - 35.0, cx + 35.0):
        f.cyl("plunge_ladder_rail", "steel", lx_r, cy + 172.0, 0.0, 108.0, 2.6)
    for zc in (24.0, 54.0, 84.0):
        f.rod("plunge_ladder_rung", "steel", cx, cy + 172.0, zc, 76.0, 2.2, pitch=90.0)
    bump("cold plunges")


def rain_shower(f, lx, ly):
    """An outdoor rain shower: steel post, arm over a dark drip pad, shower head disc."""
    f.cyl("shower_pad", "stone_dark", lx, ly, 0.0, 3.0, 52.0)
    f.cyl("shower_post", "steel", lx - 40.0, ly, 0.0, 232.0, 4.0)
    f.box("shower_base", "dark_metal", lx - 40.0, ly, 0.0, 10.0, 26.0, 26.0)
    f.rod("shower_arm", "steel", lx - 20.0, ly, 230.0, 48.0, 3.0, pitch=90.0)
    f.cyl("shower_head", "dark_metal", lx + 2.0, ly, 222.0, 232.0, 16.0)
    bump("rain showers")


def towel_bench(f, lx, ly):
    """The entry towel bench: stone seat on legs, rolled towels and a folded stack."""
    for dx in (-18.0, 18.0):
        for dy in (-110.0, 110.0):
            f.box("towel_bench_leg", "dark_metal", lx + dx, ly + dy, 0.0, 42.0, 8.0, 8.0)
    f.box("towel_bench_seat", "stone_white", lx, ly, 42.0, 50.0, 52.0, 260.0)
    for dy in (-80.0, 0.0, 80.0):
        f.rod("towel_roll", "towel_white", lx, ly + dy, 60.0, 64.0, 10.0, roll=90.0)
    for k in range(3):
        f.box("towel_stack", "towel_white", lx, ly + 112.0, 50.0 + k * 8.0, 57.0 + k * 8.0, 40.0, 44.0)
    bump("towel benches")


# ------------------------------------------------------------------ the boardwalk
def boardwalk(f, water_z, ext, landing_z):
    """A plank boardwalk from the deck's rear edge (-lx) to the shore: tread segments butted edge
    to edge 3 cm over the deck top (so the root never flickers on the deck), stringers, pile pairs
    to the traced bed, steel rails both sides with a globe on every other post, and tread steps
    down to the traced landing ground."""
    deck_top_abs = water_z + DECK_TOP
    x = -DECK_LX / 2.0
    end = x - ext
    k = 0
    while x > end + 1.0:
        seg = min(250.0, x - end)
        mk = "timber_light" if k % 3 else "timber"
        f.box("walk_tread", mk, x - seg / 2.0, 0.0, -11.0, 3.0, seg - 3.0, 230.0)
        x -= seg
        k += 1
    mid = (-DECK_LX / 2.0 + end) / 2.0
    for sgn in (-1.0, 1.0):
        f.box("walk_stringer", "timber_dark", mid, sgn * 100.0, -26.0, -11.0, ext + 30.0, 16.0)
        f.box("walk_rail_top", "steel", mid, sgn * 112.0, 92.0, 97.0, ext + 30.0, 6.0)
        f.box("walk_rail_mid", "steel", mid, sgn * 112.0, 52.0, 56.0, ext + 30.0, 4.0)
    px = -DECK_LX / 2.0 - 200.0
    while px > end + 60.0:
        wx, wy = f.world(px, 0.0)
        fz = floor_z(wx, wy, water_z)
        bed = (fz - f.oz) if fz is not None else -480.0
        bed = min(bed, -160.0)
        for sgn in (-1.0, 1.0):
            f.cyl("walk_pile", "steel", px, sgn * 95.0, bed, -18.0, 8.0)
        px -= 400.0
    rp = -DECK_LX / 2.0 - 20.0
    post_i = 0
    while rp >= end - 20.0:
        for sgn in (-1.0, 1.0):
            f.cyl("walk_rail_post", "steel", rp, sgn * 112.0, 3.0, 94.0, 2.4)
            if post_i % 2 == 0:
                f.ell("walk_post_globe", "bulb", rp, sgn * 112.0, 103.0, 7.0, 7.0, 8.0)
        rp -= 250.0
        post_i += 1
    # steps down to the traced shore ground at the landing (equal drops, last tread above ground)
    bridge_top = deck_top_abs + 3.0
    drop = bridge_top - landing_z
    if drop > 8.0:
        n = max(1, int(math.ceil(drop / 85.0)))
        for i in range(n):
            top_rel = (bridge_top - (i + 1) * drop / float(n + 1)) - f.oz
            lx_s = end - 41.0 - i * 82.0
            f.box("walk_step", "stone_white", lx_s, 0.0, top_rel - 38.0, top_rel, 82.0, 230.0)
    bump("boardwalks")


# ------------------------------------------------------------------ one whole spa deck
def build_spa(b, cx, cy, yaw, water_z, walk_ext, landing_z, name, accent, rng):
    """Queue one floating spa deck into batch b. Frame: +lx out over the water (tubs face it),
    -lx toward the boardwalk shore, oz = deck top."""
    f = Frame(b, cx, cy, water_z + DECK_TOP, yaw)
    hx = DECK_LX / 2.0
    # pontoon drums and cross beams under the deck (tops butt the deck base slab at z -16)
    for py in (-450.0, 450.0):
        f.rod("pontoon", "black", 0.0, py, -68.0, 1500.0, 52.0, pitch=90.0)
    for px in (-600.0, -200.0, 200.0, 600.0):
        f.box("deck_beam", "timber_dark", px, 0.0, -44.0, -16.0, 60.0, 1300.0)
    f.box("deck_base", "deck_base", 0.0, 0.0, -16.0, -8.0, DECK_LX - 40.0, DECK_LY - 40.0)
    # planked timber top: 11 plank rows along lx over the dark base, each row in three butt-jointed
    # board lengths (4 cm shadow gaps at the joints and row edges), alternating shades, joints
    # staggered row to row between the row thirds
    for k in range(11):
        ly = -620.0 + k * 124.0
        mk = "timber_light" if k % 3 else "timber"
        shift = (k % 3 - 1) * 146.0
        joints = [-880.0, -293.0 + shift, 293.0 + shift, 880.0]
        for ja, jb in zip(joints, joints[1:]):
            f.box("deck_plank", mk, (ja + jb) / 2.0, ly, -8.0, 0.0, (jb - ja) - 4.0, 120.0)
    # edge fascia proud of the planks all round
    f.box("deck_fascia", "timber_dark", 0.0, -692.0, -14.0, 2.0, DECK_LX, 16.0)
    f.box("deck_fascia", "timber_dark", 0.0, 692.0, -14.0, 2.0, DECK_LX, 16.0)
    f.box("deck_fascia", "timber_dark", -892.0, 0.0, -14.0, 2.0, 16.0, DECK_LY - 32.0)
    f.box("deck_fascia", "timber_dark", 892.0, 0.0, -14.0, 2.0, 16.0, DECK_LY - 32.0)
    # mooring piles outside the four corners, caps, deck cleats and lines to the piles
    # (the rear-left cleat sits inboard of the sauna plinth corner, clear of it)
    for sx, sy in ((990.0, 790.0), (990.0, -790.0), (-990.0, -790.0), (-990.0, 790.0)):
        f.cyl("moor_pile", "steel", sx, sy, -460.0, 85.0, 10.0)
        f.cyl("moor_pile_cap", "white_panel", sx, sy, 85.0, 94.0, 14.0)
        if sx < 0.0 and sy < 0.0:
            ix, iy = -690.0, -648.0
        else:
            ix, iy = 820.0 if sx > 0 else -820.0, 610.0 if sy > 0 else -610.0
        f.box("moor_cleat", "steel", ix, iy, 0.0, 9.0, 34.0, 12.0, yaw=-45.0 if sx * sy > 0 else 45.0)
        f.rope("moor_line", "wire", (sx, sy, 82.0), (ix, iy, 10.0), 1.6)
    # entry runner from the boardwalk root to the deck centre
    f.box("entry_runner", accent, -665.0, 0.0, 0.0, 1.6, 470.0, 200.0)
    f.box("entry_runner_inlay", "fabric_cream", -665.0, 0.0, 1.6, 2.2, 410.0, 150.0)
    # sauna rear-left and tea counter rear-right
    sauna(f, rng, name)
    tea_counter(f, rng, accent)
    towel_bench(f, -330.0, -150.0)
    # pergola over the lounger row: four posts, beams, timber slats, festoon strings front and rear
    for px in (-260.0, 160.0):
        for py in (-560.0, 560.0):
            f.box("perg_post_foot", "black", px, py, 0.0, 8.0, 26.0, 26.0)
            f.box("perg_post", "white_paint", px, py, 0.0, 245.0, 14.0, 14.0)
    f.box("perg_beam", "white_paint", -260.0, 0.0, 245.0, 260.0, 14.0, 1160.0)
    f.box("perg_beam", "white_paint", 160.0, 0.0, 245.0, 260.0, 14.0, 1160.0)
    for k in range(15):
        ly = -560.0 + k * 80.0
        f.box("perg_slat", "timber_light", -50.0, ly, 260.0, 266.0, 450.0, 16.0)
    festoon(f, (160.0, -560.0, 238.0), (160.0, 560.0, 238.0), sag=50.0)
    festoon(f, (-260.0, -560.0, 238.0), (-260.0, 560.0, 238.0), sag=50.0)
    # three loungers facing the water under the pergola, side tables between them
    lounger(f, -60.0, -420.0, "cushion_white")
    lounger(f, -60.0, 0.0, "fabric_cream")
    lounger(f, -60.0, 420.0, "cushion_white")
    side_table(f, -50.0, -210.0)
    side_table(f, -50.0, 210.0)
    side_table(f, -50.0, 560.0)
    # front row: two hot tubs and the cold plunge between them, heaters clear of their neighbours
    hot_tub(f, rng, 520.0, -400.0, 118.0, accent, "tuba")
    hot_tub(f, rng, 520.0, 450.0, 105.0, "fabric_cream", "tub_b")
    tub_heater(f, 480.0, -195.0, 520.0, -400.0, 118.0)
    tub_heater(f, 645.0, 258.0, 520.0, 450.0, 105.0)
    cold_plunge(f, rng)
    rain_shower(f, 280.0, 300.0)
    # swim ladder off the front edge in the gap between tub A and the plunge, with a wet pad
    f.box("ladder_pad", "black", 845.0, -190.0, 0.0, 1.8, 90.0, 110.0)
    for sgn in (-1.0, 1.0):
        f.cyl("ladder_rail", "steel", hx + 6.0, -190.0 + sgn * 35.0, -120.0, 62.0, 2.6)
        f.rope("ladder_grab", "steel", (hx + 6.0, -190.0 + sgn * 35.0, 62.0),
              (hx - 50.0, -190.0 + sgn * 35.0, 96.0), 2.4)
    for z in (-20.0, -52.0, -84.0, -116.0):
        f.box("ladder_rung", "steel", hx + 6.0, -190.0, z - 3.0, z + 3.0, 6.0, 76.0)
    # palm planters at the front corners and along the side edges
    palm_planter(f, rng, 760.0, -590.0)
    palm_planter(f, rng, 760.0, 590.0)
    palm_planter(f, rng, -60.0, -625.0)
    palm_planter(f, rng, -60.0, 625.0)
    # bollard lanterns flanking the boardwalk root and marking the front edge
    bollard(f, -860.0, 175.0)
    bollard(f, -860.0, -175.0)
    bollard(f, 860.0, 430.0)
    bollard(f, 860.0, -430.0)
    # warm light over the lounger row
    f.light("deck_light", -50.0, 0.0, 300.0, 150.0, 1500.0)
    # the boardwalk to shore (always: siting only accepts candidates where it can land)
    boardwalk(f, water_z, walk_ext, landing_z)
    bump("spa decks")


# ------------------------------------------------------------------ siting
def snap_yaw(dx, dy, fallback):
    """Cardinal yaw facing direction (dx, dy): local +lx points that way."""
    if dx == 0.0 and dy == 0.0:
        return fallback
    if abs(dx) >= abs(dy):
        return 0.0 if dx >= 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def deck_half_extents(yaw):
    """(half along world x, half along world y) of the deck for a cardinal yaw."""
    if yaw in (0.0, 180.0):
        return DECK_LX / 2.0, DECK_LY / 2.0
    return DECK_LY / 2.0, DECK_LX / 2.0


def try_candidate(clear, body, cx, cy, yaw, built_centres):
    """Probe one candidate centre. Returns (water_z, walk_ext, landing_z, why):
    (..., "") on success, (None, 0.0, None, reason) on refusal. A boardwalk to shore is
    required: no landing, no spa."""
    hx, hy = deck_half_extents(yaw)
    f = Frame(None, cx, cy, 0.0, yaw)
    # water under the whole deck: centre, inset corners and edge midpoints, one level;
    # plus the water just past the rear edge where the boardwalk starts. Points are in the
    # deck frame (lx half 900, ly half 700), inset 100 cm from the edges.
    local_pts = [(0.0, 0.0), (800.0, 600.0), (800.0, -600.0), (-800.0, 600.0), (-800.0, -600.0),
                 (800.0, 0.0), (-800.0, 0.0), (0.0, 600.0), (0.0, -600.0),
                 (-DECK_LX / 2.0 - 150.0, 0.0)]
    samples = [f.world(lx, ly) for (lx, ly) in local_pts]
    zs = []
    for (x, y) in samples:
        z, label = trace_point(x, y, [])
        if z is None:
            return None, 0.0, None, f"no ground traced at ({x:.0f},{y:.0f})"
        if "water" not in label.lower():
            return None, 0.0, None, f"not water at ({x:.0f},{y:.0f}): hits {label or 'nothing'}"
        zs.append(z)
    water_z = zs[0]
    if max(zs) - min(zs) > 80.0:
        return None, 0.0, None, f"water levels disagree ({min(zs):.0f}..{max(zs):.0f})"
    # keep-outs: River Walk, shipping lane, marina/port rectangles, this run's other spas
    if in_shipping_lane(cx, cy):
        return None, 0.0, None, "inside the ship-channel lane"
    probe = samples + [f.world(-DECK_LX / 2.0 - 400.0, 0.0)]
    for (px, py) in probe:
        if keepout(px, py):
            return None, 0.0, None, f"inside the River Walk keep-out at ({px:.0f},{py:.0f})"
    for (bx, by) in built_centres:
        if math.hypot(cx - bx, cy - by) < MIN_SPACING:
            return None, 0.0, None, "too close to another float spa this run"
    deck_box = f.aabb(-1100.0, 1100.0, -900.0, 900.0)
    if rects_overlap(deck_box, MARINA_EXCL):
        return None, 0.0, None, "overlaps the marina berths (job 29)"
    if rects_overlap(deck_box, PORT_EXCL):
        return None, 0.0, None, "overlaps the port island search (job 61)"
    z0, z1 = water_z - 560.0, water_z + CHECK_TOP
    why = clear.blocked_by(*deck_box, z0, z1, margin=50.0)
    if why is not None:
        return None, 0.0, None, f"deck box blocked by {why}"
    # boardwalk: behind the deck (-lx), toward the nearest shore edge of this body.
    # Yaw is cardinal, so the boardwalk runs along one world axis. The landing is the body
    # edge plus 250 cm of shore; ext is measured from the deck's rear edge.
    if yaw == 0.0:        # faces +x, boardwalk toward -x
        gap = (cx - hx) - body["x0"]
        endl = (body["x0"] - 250.0, cy)
        bdir = (-1.0, 0.0)
    elif yaw == 180.0:    # faces -x, boardwalk toward +x
        gap = body["x1"] - (cx + hx)
        endl = (body["x1"] + 250.0, cy)
        bdir = (1.0, 0.0)
    elif yaw == 90.0:     # faces +y, boardwalk toward -y
        gap = (cy - hy) - body["y0"]
        endl = (cx, body["y0"] - 250.0)
        bdir = (0.0, -1.0)
    else:                 # faces -y, boardwalk toward +y
        gap = body["y1"] - (cy + hy)
        endl = (cx, body["y1"] + 250.0)
        bdir = (0.0, 1.0)
    ext = gap + 250.0
    if not (gap >= 50.0 and MIN_BOARDWALK <= ext <= MAX_BOARDWALK):
        return None, 0.0, None, (f"no boardwalk landing: shore gap {gap:.0f} cm past the deck "
                                 f"edge (need {MIN_BOARDWALK - 250.0:.0f}..{MAX_BOARDWALK - 250.0:.0f} cm)")
    # the landing must be dry shore, level enough for steps (centre and both edge offsets)
    perp = (bdir[1], bdir[0])
    lzs = []
    for s in (-110.0, 0.0, 110.0):
        x, y = endl[0] + perp[0] * s, endl[1] + perp[1] * s
        z, label = trace_point(x, y, [])
        if z is None or not is_shore(label):
            return None, 0.0, None, f"boardwalk landing at ({x:.0f},{y:.0f}) is not dry shore: hits {label or 'nothing'}"
        lzs.append(z)
    landing_z = lzs[1]
    drop = (water_z + DECK_TOP + 3.0) - landing_z
    if not (-10.0 <= drop <= 170.0):
        return None, 0.0, None, f"boardwalk landing drop {drop:.0f} cm outside -10..170"
    # keep-out over the boardwalk landing and its last stretch
    for s in (-110.0, 0.0, 110.0):
        x, y = endl[0] + perp[0] * s, endl[1] + perp[1] * s
        if keepout(x, y):
            return None, 0.0, None, f"boardwalk landing inside the River Walk keep-out at ({x:.0f},{y:.0f})"
    walk_box = f.aabb(-DECK_LX / 2.0 - ext - 180.0, -DECK_LX / 2.0 + 80.0, -200.0, 200.0)
    why = clear.blocked_by(*walk_box, z0, water_z + 500.0, margin=50.0)
    if why is not None:
        return None, 0.0, None, f"boardwalk box blocked by {why}"
    return water_z, ext, landing_z, ""


def spa_boxes(cx, cy, yaw, walk_ext):
    """(deck_box, boardwalk_box) in world AABBs for claim/is_clear. The deck box covers the
    outside mooring piles; the boardwalk box covers the walk and its landing steps."""
    f = Frame(None, cx, cy, 0.0, yaw)
    deck_box = f.aabb(-1100.0, 1100.0, -900.0, 900.0)
    walk_box = f.aabb(-DECK_LX / 2.0 - walk_ext - 180.0, -DECK_LX / 2.0 + 80.0, -200.0, 200.0)
    return deck_box, walk_box


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    load_meshes()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)     # the only actors this script ever destroys are its own pfltx_*
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    clear = CC.Clearance(own_prefix=P, log=log)   # allow_water stays off: the bay still blocks
    discover_bodies()
    if not BODIES:
        log("no lagoon/lake water body large enough found in the level: nothing built")
        log("nothing hidden, no existing actor moved or removed; only pfltx_* actors from the previous run destroyed")
        return

    names = SPA_NAMES[:]
    random.Random(665).shuffle(names)
    merged = Batch()
    built = 0
    built_centres = []
    offsets = [(0.0, 0.0), (0.35, 0.0), (-0.35, 0.0), (0.0, 0.35), (0.0, -0.35),
               (0.35, 0.35), (-0.35, -0.35), (0.35, -0.35), (-0.35, 0.35),
               (0.55, 0.0), (-0.55, 0.0), (0.0, 0.55), (0.0, -0.55),
               (0.55, 0.35), (-0.55, -0.35), (0.55, -0.35), (-0.55, 0.35)]
    for body in BODIES:
        if built >= MAX_SPAS:
            break
        bw, bd = body["x1"] - body["x0"], body["y1"] - body["y0"]
        slots = 2 if (bw >= 5600.0 and bd >= 4400.0) else 1
        bcx, bcy = (body["x0"] + body["x1"]) / 2.0, (body["y0"] + body["y1"]) / 2.0
        for slot in range(slots):
            if built >= MAX_SPAS:
                break
            name = names[built % len(names)]
            accent = ACCENTS[built % len(ACCENTS)]
            placed = False
            for fi, (fx, fy) in enumerate(offsets):
                if slot == 1 and fi == 0:
                    continue    # second spa on one body starts off-centre
                fallback = (0.0, 90.0, 180.0, -90.0)[built % 4]
                # yaw from the offset direction (the deck faces the body centre), then the
                # usable span on each side of the centre from that yaw's half-extents
                yaw = snap_yaw(-fx, -fy, fallback)
                dhx, dhy = deck_half_extents(yaw)
                span_x = max(0.0, bw / 2.0 - dhx - 350.0)
                span_y = max(0.0, bd / 2.0 - dhy - 350.0)
                cx = bcx + fx * span_x
                cy = bcy + fy * span_y
                water_z, walk_ext, landing_z, why = try_candidate(
                    clear, body, cx, cy, yaw, built_centres)
                if why:
                    log(f"skip '{name}' on body at ({bcx:.0f},{bcy:.0f}) slot {slot + 1} "
                        f"candidate ({cx:.0f},{cy:.0f}): {why}")
                    continue
                deck_box, walk_box = spa_boxes(cx, cy, yaw, walk_ext)
                z0, z1 = water_z - 560.0, water_z + CHECK_TOP
                # final is_clear on every box first, then claim them together (fix-job lesson:
                # a claim made before a later check can block the job's own next piece)
                if not clear.is_clear(*deck_box, z0, z1, margin=50.0,
                                      what=f"'{name}' spa deck at ({cx:.0f},{cy:.0f})"):
                    continue
                if not clear.is_clear(*walk_box, z0, water_z + 500.0, margin=50.0,
                                      what=f"'{name}' boardwalk"):
                    continue
                rng = random.Random(665000 + int(abs(cx)) + int(abs(cy)) + built)
                sb = Batch()
                try:
                    build_spa(sb, cx, cy, yaw, water_z, walk_ext,
                              landing_z if landing_z is not None else water_z,
                              name, accent, rng)
                except Exception as e:  # noqa: BLE001
                    log(f"FAILED building '{name}', its pieces dropped: {e}\n{traceback.format_exc()[-1500:]}")
                    placed = True     # a builder fault is not a spot fault: do not retry elsewhere
                    break
                merged.merge(sb)
                clear.claim(*deck_box, z0, z1)
                clear.claim(*walk_box, z0, water_z + 500.0)
                built += 1
                built_centres.append((cx, cy))
                placed = True
                log(f"built '{name}' (sauna + tea counter + 2 hot tubs + cold plunge + 3 loungers) "
                    f"at ({cx:.0f},{cy:.0f}), yaw {yaw:.0f}, water z {water_z:.0f}, "
                    f"deck top {water_z + DECK_TOP:.0f}, boardwalk {walk_ext:.0f} cm to shore z {landing_z:.0f}")
                break
            if not placed:
                log(f"skip '{name}': no clear spa spot with a boardwalk landing on the body at ({bcx:.0f},{bcy:.0f})")

    pieces = merged.flush()
    log(f"built {built} float spa deck(s), {pieces} instanced pieces total")
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log(f"clearance-rejected final checks: {clear.skipped}")
    log("nothing hidden, no existing actor moved or removed; only pfltx_* actors from the previous run destroyed")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG) + "\n")
except Exception:  # noqa: BLE001
    pass
