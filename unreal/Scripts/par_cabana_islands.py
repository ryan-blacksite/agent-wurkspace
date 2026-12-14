"""par_cabana_islands (SWARM.md job 638, label prefix pcix_, folder City/Paradise/CabanaIslands):
Floating cabana islands in the lagoons and lakes: round decks with shaded cabanas, a footbridge
or boat dock to each, loungers, a floating bar.

Ryan's request (SWARM.md job table row 638, word for word): "Floating cabana islands in the
lagoons and lakes: round decks with shaded cabanas, a footbridge or boat dock to each, loungers,
a floating bar".

Governing section (SWARM.md, "Passes on 550-592 and paradise layer 3 (593-649, Dec 13)"), where it
binds this job: 630-649 are new add-only hangouts for every family. Same rules as 550-569 and
573-592: your own prefix and folder, city_clear.Clearance before every piece, stand on
clear.ground(x, y), skip and log where that finds nothing, invented names, no people, no real
brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces. 638 and
649 stay clear of every boat lane. Every RULES.md pass holds. No final pass.

Photoreal pass (job 677, pass_par_cabana_islands): same prefix pcix_, same folder
City/Paradise/CabanaIslands, same island places. What changed:
- Real project meshes where they exist (each keeps its box-built fallback when the asset is
  missing): the loungers are SM_Pskx_LoungeFrame / SM_Pskx_LoungeFabric, the side tables
  SM_Pskx_StableStem / SM_Pskx_StableTop, the planters SM_Pskx_PlanterStone / PlanterCope /
  PlanterSoil, the bar bottles SM_Pskx_Bottle, the bar stools SM_Pskx_StoolMetal / StoolSeat /
  StoolBack and the festoon bulbs SM_Hbcx_Bulb, each skinned with an existing kit material.
- Lit glass: the back-bar glass has a warm lit strip behind it and a lit under-counter cove
  under the bar top; each cabana gets a lit ceiling cove and a glowing table lamp; the deck
  rim carries a warm edge light round the front arc; the swim ladder gets a lit tread.
- Real thickness: the bar trim butts the front panel (it floated 2 cm off), the back-bar
  shelves no longer run through the back glass, the foot-rail brackets reach the counter,
  the pendant rods hang from the roof beam, and the cabana daybeds get piping and a hem.
- Fixed, each plainly wrong and logged: the rear-left festoon pole rose through the floating
  bar's roof (moved to (-520,-640)); the rear palm planter stood in the back-bar glass
  (moved to (-640,500)); the twelve fire-ring stones overlapped each other (eleven now); the
  bar top ran through the canopy posts (trimmed 20 cm each side); the mooring piles stopped
  in the water instead of reaching the traced bed (traced now); the lounger back steps
  shared a plane (butted now); the cabana and bar fascia shared their tops with the roof
  slabs and crossed at the corners (dropped 1 cm and butted); the cabana-front parasols
  ran 42 cm into the cabana roofs (moved from lx 598 to 800, still shading the loungers);
  a rear mooring cleat sat under the fire bowl (rear cleats dropped, piles stay); the
  cabana ceiling ran through both beams (now between them); the palm uplight was inside
  the trunk (now a ring round it); the tender's outboard floated 7 cm behind the transom
  (now mounted on it); the bridge steps left the first tread up to 100 cm below the deck
  and floating over the shore (even risers, butted treads now).
- Siting: water is now sampled under the whole deck rim (eight points at r 880), not only
  5.5 m out, so no deck edge can hang over a shore.
- No people, no real brands, no browns on furniture: unchanged.

What it builds and where (found at run time, nothing guessed in advance): up to six floating
cabana islands, each an 18 m round deck floating on the water of an existing lagoon or lake -
the big water bodies already built by the Lagoside/Lagoon Resort/waterpark and lakeside amenity
jobs (their water rectangles are read from the level at run time and merged into bodies; a body
must be at least 27 m x 23 m to take an island). Each island is: a dark pontoon drum under a
white composite disc deck with a rubber rim and fender tyres, four mooring piles run down to the
traced bed (two with lines to deck cleats), a swim ladder and a glass-and-steel rail round the front
arc, two curtained cabanas (white posts, layered roof with black fascia, sheer curtains, daybed
with bolster/pillows/throw, ceiling fan, side table with a drink) facing out over the water with
a pair of loungers and a parasol in front of each, a floating bar at the rear-left (stone counter
with dark front panel and brass trim, back-bar glass with two shelves of bottles, canopy roof,
pendant globes, stools, foot rail, and the island's lit invented name on the counter front), a
centre lounge pair of loungers under a parasol, a fire-pit lounge with two sofas at the rear
right, lamp-lit festoon strings between four corner poles, palm planters, landing bollards, and
warm shadowless point lights. Access is a timber footbridge on piles to the nearest shore where
the gap is bridgeable (14 m or less, landing on dry traced ground with steps if the shore is
lower), and in every case a boat dock finger on the side of the deck with cleats, fenders and a
moored tender boat. Where the bridge cannot land, the dock is the way in, as the row allows
("a footbridge or boat dock to each").

Siting, checked for every island before anything is queued: the candidate must trace
water (the hit actor's label names water) at the centre and at eight rim points 8.8 m out, all
within 80 cm of one level - that level is the water surface the island floats on (deck top 55 cm
over it), with the dock end and tender berth also required to be over water; every clearance box
(island, dock and tender, and the bridge when there is one) passes
city_clear.Clearance.is_clear with the bay-water rectangles still protected, so no island can
land in the bay, on Ryan's tower or on another job's building, deck or boat; the River Walk
keep-out (rw_keepout.py), the marina and port exclusions and the ship-channel lane
(city_ocean.py's heading, as par_swim_platforms.py checks it) are all refused; islands keep
3 m clear of each other. A candidate that fails any check is logged and the next offset for
that water body is tried; a body with no passing candidate is logged and skipped, and the run
ends cleanly. The planted centre islands the lakeside and resort jobs already built read as
non-water in the traces, so no cabana island is ever queued over one.

Helpers read and reused: city_clear.py (Clearance for every box, ground traces; allow_water
stays off, so the bay rectangles in Protected still block), rw_keepout.py (rw_keepout on every
candidate), and the builders of par_cabana_rows.py (Batch/Frame instancing, frame-local cabana,
lounger, palm/shrub and festoon pieces, TextRender signs and shadowless lights), par_swim_platforms.py
(floating-deck and shipping-lane habits) and par_island_clubs.py / par_lagoon_villas.py (water
reconnaissance). Every material and mesh path reused was checked under unreal/Content/ on this
branch; new assets: none (existing materials and the project's real palm, shrub and SkyPools
kit meshes only, with built fallbacks if a real mesh is missing at run time).

Safety: the ONLY actors ever destroyed are pcix_* from a previous run of this script (destroyed
after every material/mesh is loaded, so a missing asset leaves the old build intact). Nothing
existing is moved, rotated, rescaled, re-materialled, hidden or deleted; nothing is hidden by
this job. No people, no real brands, no browns on furniture (white, grey, glass, dark metal and
steel furniture with colour only in fabric and cushions).

Run in the live editor (PC session only):  py "Scripts/par_cabana_islands.py"
Log: par_cabana_islands.txt next to this script. Never saves. Safe to re-run (destroys only
pcix_* first). Units are cm, z is up.
Model: SubQ Savant 1.4 Free (photoreal pass 677; base script by Muse Ember 1.1 Free)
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

P = "pcix_"
FOLDER = "City/Paradise/CabanaIslands"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
SFMI = "/Game/City/Storefronts/MI/"
SGT = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
SP = "/Game/City/Paradise/SkyPools/"
# Existing materials only, first choice first. Every path was checked against unreal/Content on
# this branch. A key with no loadable path stops the run before anything is destroyed (item 8).
MATS = {
    "deck": [RB + "M_RB_Pavers", LX + "M_Lifex_PaverField"],
    "deck_inlay": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "hull": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "stone_white": [SFMI + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "white_panel": [PLZ + "M_PLZ_White", SFMI + "MI_SF_PaleStone"],
    "white_paint": [SFMI + "MI_SF_PaintCream", PLZ + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", SFMI + "MI_SF_BlackMetal"],
    "dark_metal": [SFMI + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SFMI + "MI_SF_BrassGold"],
    "glass": [SFMI + "MI_SF_Glass", RB + "M_RB_LobbySheen"],
    "table_top": [LX + "M_Lifex_TableTop", SFMI + "MI_SF_PaleStone"],
    "curtain": [LX + "M_Lifex_UmbCream", SFMI + "MI_SF_DimCurtain", SFMI + "MI_SF_ClothA"],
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
    "bottle_amber": [SFMI + "MI_SF_Bottle", SFMI + "MI_SF_Glass"],
    "bottle_green": [LX + "M_Lifex_FruitGreen", LX + "M_Lifex_LeafA"],
    "bottle_clear": [SFMI + "MI_SF_Glass", SFMI + "MI_SF_Panel_upper"],
    # the SkyPools kit's own materials, for the real kit meshes (fallbacks are this script's)
    "kit_steel": [SP + "M_Pskx_Steel", LX + "M_Lifex_BrushedSteel"],
    "kit_fabric": [SP + "M_Pskx_Fabric", LX + "M_Lifex_UmbCream"],
    "kit_dark": [SP + "M_Pskx_DarkMetal", SFMI + "MI_SF_BlackMetal"],
    "kit_stone": [SP + "M_Pskx_WhiteStone", PLZ + "M_PLZ_White"],
    "kit_planter": [SP + "M_Pskx_PlanterStone", LX + "M_Lifex_PlanterStone"],
    "kit_soil": [SP + "M_Pskx_Soil", LX + "M_Lifex_Soil"],
    "kit_bottle": [SP + "M_Pskx_BottleBlue", SFMI + "MI_SF_Bottle"],
}
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
# Real project kit meshes (existing assets only), each with a box-built fallback. Their pivots and
# facings follow par_stargazing_decks.py (the same SkyPools kit): furniture pivots at the floor and
# faces +x at yaw 0; the bar stool faces the counter at yaw 180; the bottle sits on its base.
KIT_PATHS = {
    "lounge_frame": SP + "SM_Pskx_LoungeFrame",
    "lounge_fabric": SP + "SM_Pskx_LoungeFabric",
    "stable_stem": SP + "SM_Pskx_StableStem",
    "stable_top": SP + "SM_Pskx_StableTop",
    "planter_stone": SP + "SM_Pskx_PlanterStone",
    "planter_cope": SP + "SM_Pskx_PlanterCope",
    "planter_soil": SP + "SM_Pskx_PlanterSoil",
    "bottle": SP + "SM_Pskx_Bottle",
    "stool_metal": SP + "SM_Pskx_StoolMetal",
    "stool_seat": SP + "SM_Pskx_StoolSeat",
    "stool_back": SP + "SM_Pskx_StoolBack",
    "bulb": "/Game/City/Hangout/BeachClub/SM_Hbcx_Bulb",
}
KIT = {}               # mesh key -> the loaded StaticMesh (only the ones that exist)
REAL = {}              # mesh key -> True, only the kit meshes that loaded
PALM_H = [950.0]       # SM_ext_palm height at scale 1 (from its bounds when it loads)
SHRUB_H = [100.0]      # SM_ext_shrub height at scale 1 (from its bounds when it loads)

ISLAND_NAMES = ["The Shade Lagoon Bar", "Lantern Cay Bar", "The Floating Shade Bar",
                "Coral Lantern Bar", "The Stillwater Cabana Bar", "Palm Drift Bar",
                "The Slowwater Cabana Bar", "Lagoon Shade Bar"]
ACCENTS = ("fabric_teal", "fabric_navy", "fabric_sage", "fabric_coral")
BOTTLES = ("bottle_amber", "bottle_green", "bottle_clear")

# Water bodies are discovered from these earlier jobs' water actors (read-only): the Lakeside
# lake (lakx_), the Lagoon Resort lagoon (rsrx_), the waterpark (amwpx_), lakeside amenity
# floating decks (amlkx_), resort amenity lagoons (amrsx_), and their life/hangout layers.
# Bay-water jobs (pisx_, plvx_, pspfx_, pwtx_) are deliberately absent: 638 is lagoons and
# lakes, and the bay rectangles stay protected in Clearance anyway.
WATER_PREFIXES = ("lakx_", "rsrx_", "amwpx_", "amlkx_", "amrsx_", "rsrl_", "lakl_", "hrsx_")
MIN_BODY_W, MIN_BODY_D = 2700.0, 2300.0   # smallest water body that takes an 18 m island
MAX_ISLANDS = 6
MIN_SPACING = 3000.0                      # centre-to-centre between this run's islands

DECK_R = 900.0         # island deck radius (18 m round deck)
DECK_TOP = 55.0        # deck top over the traced water surface
CAB_W = 340.0          # cabana width along ly (as par_cabana_rows)
CHECK_TOP = 850.0      # clearance height over the water (palm crowns are the tallest piece)
MAX_BRIDGE = 1700.0    # longest footbridge extension past the deck edge (17 m)
MAX_LIGHTS = 20

# Keep-outs other jobs own (rect x0, x1, y0, y1, cm), as par_swim_platforms.py reads them.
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
# (as par_cabana_rows.py reads landing ground; the bridge steps down to it).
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
            if key == "palm":
                PALM_H[0] = h
            else:
                SHRUB_H[0] = h
        except Exception as e:  # noqa: BLE001
            log(f"  note: {key} bounds not read ({e}); assuming the default height")
    for key, path in KIT_PATHS.items():
        if not eal.does_asset_exist(path):
            log(f"  note: kit mesh {key} missing ({path}): box-built fallback used")
            continue
        sm = unreal.load_asset(path)
        if sm is None:
            log(f"  note: kit mesh {key} did not load ({path}): box-built fallback used")
            continue
        KIT[key] = sm
    log(f"real meshes: {len(REAL)} of {len(MESH_PATHS)} loaded"
        + (f"; palm {PALM_H[0]:.0f} cm, shrub {SHRUB_H[0]:.0f} cm tall at scale 1" if REAL else "")
        + f"; {len(KIT)} of {len(KIT_PATHS)} kit meshes loaded")


# ------------------------------------------------------------------ water reconnaissance (read-only)
def discover_bodies():
    """World rectangles of every other job's lagoon/lake water, merged into bodies. Read-only.
    Instanced water (the oval lake ellipsoids, the wide lagoon cylinders, waterpark sheets) is
    read instance by instance, as par_cabana_rows.py reads pools; subsampled past 800 instances
    since these rectangles are siting data only."""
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
                    a[2], a[3] = min(a[2], b[2]), max(a[2], b[3])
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
    """True when a traced hit names a shore a bridge may land on (never water or furniture)."""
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
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent).
    mesh is a path or an already loaded StaticMesh (the kit meshes load once, in load_meshes)."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bottle", "lens")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go
    with them. flush() makes one ISM actor per queue. An island builds into its own Batch, merged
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
        for (label, mesh, mk), ts in sorted(self.q.items(),
                                           key=lambda kv: (kv[0][0], str(kv[0][1]), str(kv[0][2]))):
            shadow = not any(w in mk for w in NO_SHADOW)
            short = mesh.rsplit('/', 1)[-1] if isinstance(mesh, str) else mesh.get_name()
            ism_actor(f"{label}_{mk}_{short}", mesh,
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
    """A lit TextRender sign (its own actor). Yaw is the way the sign faces (the counter's front)."""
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
    (the island deck top). Parts take z0..z1 (bottom and top) unless named *c (a centre height)."""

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

    def kit(self, label, key, mk, lx, ly, zc, yaw=0.0, s=1.0, sy=None, sz=None):
        """A real kit mesh (KIT[key]) at the frame point; a missing one draws nothing (its caller
        keeps a box-built fallback)."""
        if key not in KIT:
            return
        self.mesh(label, KIT[key], mk, lx, ly, zc, yaw=yaw, sx=s, sy=sy, sz=sz)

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
            f.cyl("palm_uplight", "glow", lx, ly, z0 - 1.0, z0 + 4.0, 26.0)   # a ring round the trunk, not inside it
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


def shrub(f, rng, lx, ly, z0, h=95.0):
    if "shrub" in REAL:
        s = h / SHRUB_H[0]
        f.mesh("shrub", MESH_PATHS["shrub"], None, lx, ly, z0, yaw=rng.uniform(0.0, 360.0), sx=s, sy=s, sz=s)
    else:
        f.ell("shrub", "leaf", lx, ly, z0 + h * 0.42, h * 0.55, h * 0.5, h * 0.45)
        f.ell("shrub", "leaf", lx + h * 0.3, ly + h * 0.18, z0 + h * 0.62, h * 0.36, h * 0.34, h * 0.32)
        f.ell("shrub", "leaf", lx - h * 0.32, ly - h * 0.15, z0 + h * 0.6, h * 0.34, h * 0.36, h * 0.3)
    bump("shrubs")


def palm_planter(f, rng, lx, ly):
    """A square stone planter with soil and a palm, on the deck: the SkyPools kit's stone,
    coping and soil when they exist (85 cm square, 52 cm tall at s 0.9), else box-built."""
    if all(k in KIT for k in ("planter_stone", "planter_cope", "planter_soil")):
        f.kit("planter_stone", "planter_stone", "kit_planter", lx, ly, 0.0, s=0.9)
        f.kit("planter_cope", "planter_cope", "kit_stone", lx, ly, 0.0, s=0.9)
        f.kit("planter_soil", "planter_soil", "kit_soil", lx, ly, 0.0, s=0.9)
        palm(f, rng, lx, ly, 49.0, 600.0)     # soil top at 0.9 x the kit's 54 cm
    else:
        f.box("planter_lip", "planter", lx, ly, 0.0, 12.0, 84.0, 84.0)
        f.box("planter_body", "stone_white", lx, ly, 8.0, 58.0, 72.0, 72.0)
        f.box("planter_soil", "soil", lx, ly, 58.0, 66.0, 58.0, 58.0)
        palm(f, rng, lx, ly, 64.0, 600.0)
    bump("palm planters")


def lounger(f, lx, ly, cushion):
    """A pool lounger 176 long: feet toward +lx, stepped reclined back at -lx, a towel on the pad
    (par_cabana_rows.py's lounger, at deck level). The SkyPools kit's frame and mattress when they
    exist (pivot at the floor, facing +x), the cushion material kept for colour."""
    if "lounge_frame" in KIT and "lounge_fabric" in KIT:
        f.kit("lounger_frame", "lounge_frame", "kit_steel", lx, ly, 0.0)
        f.kit("lounger_pad", "lounge_fabric", cushion if cushion in MATS else "kit_fabric", lx, ly, 0.0)
        f.box("lounger_towel", "towel_white", lx + 34.0, ly, 40.0, 43.0, 100.0, 40.0)
        f.box("lounger_towel_fold", "fabric_cream", lx + 34.0, ly, 43.0, 45.5, 96.0, 36.0)
        bump("loungers")
        return
    for u in (-68.0, 68.0):
        for v in (-24.0, 24.0):
            f.box("lounger_leg", "black", lx + u, ly + v, 0.0, 26.0, 6.0, 6.0)
    f.box("lounger_frame", "black", lx, ly, 26.0, 34.0, 176.0, 64.0)
    f.box("lounger_pad", cushion, lx + 6.0, ly, 34.0, 44.0, 164.0, 58.0)
    f.box("lounger_back", cushion, lx - 80.0, ly, 34.0, 62.0, 16.0, 58.0)
    f.box("lounger_back", cushion, lx - 92.0, ly, 62.0, 88.0, 14.0, 58.0)
    f.box("lounger_towel", "towel_white", lx + 34.0, ly, 44.0, 47.0, 100.0, 40.0)
    bump("loungers")


def umbrella(f, lx, ly, canopy_mk):
    """A parasol: weighted base, pole, fabric cone canopy with a rim band and finial."""
    f.cyl("umb_base", "black", lx, ly, 0.0, 10.0, 30.0)
    f.cyl("umb_pole", "steel", lx, ly, 8.0, 238.0, 3.5)
    f.cone("umb_canopy", canopy_mk, lx, ly, 230.0, 276.0, 132.0)
    f.cyl("umb_rim", "fabric_cream", lx, ly, 230.0, 237.0, 133.0)
    f.cyl("umb_finial", "steel", lx, ly, 274.0, 284.0, 3.0)
    bump("umbrellas")


def side_table(f, lx, ly):
    """A small pedestal side table at dining height, with two drinks and a book: the SkyPools kit's
    steel stem and stone top when they exist (top at 57 as par_stargazing_decks uses them)."""
    if "stable_stem" in KIT and "stable_top" in KIT:
        f.kit("side_table_stem", "stable_stem", "kit_dark", lx, ly, 0.0)
        f.kit("side_table_top", "stable_top", "kit_stone", lx, ly, 0.0)
        f.kit("side_table_bottle", "bottle", "kit_bottle", lx + 8.0, ly - 8.0, 57.0, s=0.8)
        f.cyl("side_table_glass", "bottle_clear", lx - 10.0, ly + 8.0, 57.0, 69.0, 3.5)
        f.box("side_table_book", "fabric_navy", lx + 2.0, ly + 2.0, 57.0, 61.0, 26.0, 20.0)
        bump("side tables")
        return
    f.cyl("side_table_foot", "black", lx, ly, 0.0, 6.0, 14.0)
    f.cyl("side_table_stem", "black", lx, ly, 6.0, 52.0, 3.0)
    f.cyl("side_table_top", "table_top", lx, ly, 52.0, 58.0, 26.0)
    f.cyl("side_table_glass", "bottle_clear", lx - 10.0, ly + 8.0, 58.0, 70.0, 3.5)
    f.cyl("side_table_glass", "bottle_clear", lx + 8.0, ly - 10.0, 58.0, 68.0, 3.5)
    f.box("side_table_book", "fabric_navy", lx + 2.0, ly + 2.0, 58.0, 62.0, 26.0, 20.0)
    bump("side tables")


def festoon(f, p0, p1, sag=45.0):
    """A sagging festoon wire with warm bulbs between two frame-local points (lx, ly, lz)."""
    b = f.b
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
        b.box("festoon_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, c[2] - a[2]), 1.4, 1.4, math.degrees(math.atan2(c[1] - a[1], c[0] - a[0])),
              -math.degrees(math.atan2(c[2] - a[2], hl)), 0.0)
    for p in pts[1:-1]:
        b.cyl("festoon_drop", "wire", p[0], p[1], p[2] - 6.0, 6.0, 1.6)
        if "bulb" in KIT:      # the BeachClub kit bulb, hung as par_stargazing_decks hangs it
            b.mesh("festoon_bulb", KIT["bulb"], "bulb", p[0], p[1], p[2] - 10.6, sx=1.1)
        else:
            b.ell("festoon_bulb", "bulb", p[0], p[1], p[2] - 11.0, 4.2, 4.2, 5.8, yaw=0.0)
    bump("festoon spans")


def bollard(f, lx, ly):
    """A short deck bollard lantern: steel post, warm globe, black cap."""
    f.cyl("bollard_base", "black", lx, ly, 0.0, 8.0, 13.0)
    f.cyl("bollard_post", "steel", lx, ly, 8.0, 78.0, 4.5)
    f.ell("bollard_globe", "bulb", lx, ly, 88.0, 10.0, 10.0, 12.0)
    f.cone("bollard_cap", "black", lx, ly, 96.0, 110.0, 15.0)
    bump("bollard lanterns")


def sofa(f, lx, ly, dyaw, cushion, accent):
    """A two-seat deck sofa facing local +lx after a dyaw turn: legs, base, back, arms,
    seat and back cushions and two throw pillows. Never brown."""
    sf = f.sub(lx, ly, dyaw)
    for u in (-35.0, 35.0):
        for v in (-85.0, 85.0):
            sf.box("sofa_leg", "black", u, v, 0.0, 14.0, 8.0, 8.0)
    sf.box("sofa_base", "white_panel", 0.0, 0.0, 14.0, 40.0, 95.0, 220.0)
    sf.box("sofa_seat", cushion, 6.0, 0.0, 40.0, 58.0, 82.0, 200.0)
    sf.box("sofa_back", "white_panel", -40.0, 0.0, 40.0, 102.0, 20.0, 220.0)
    sf.box("sofa_back_cushion", cushion, -27.0, 0.0, 58.0, 94.0, 9.0, 192.0)
    for sgn in (-1.0, 1.0):
        sf.box("sofa_arm", "white_panel", 0.0, sgn * 103.0, 40.0, 72.0, 95.0, 14.0)
        sf.boxc("sofa_pillow", accent, -18.0, sgn * 52.0, 74.0, 16.0, 56.0, 30.0)
    bump("sofas")


# ------------------------------------------------------------------ one cabana (par_cabana_rows look)
def cabana(f, rng, ly_c, accent, idx):
    """One curtained cabana centred at ly_c in frame f (f is already at the cabana's origin:
    posts at lx -250/+46, front opening toward +lx): posts, layered roof, curtains, daybed, fan."""
    for px in (-250.0, 46.0):
        for py in (-158.0, 158.0):
            f.boxc("cab_foot", "black", px, ly_c + py, 2.0, 22.0, 22.0, 4.0)
            f.box("cab_post", "white_paint", px, ly_c + py, 0.0, 262.0, 12.0, 12.0)
    f.box("cab_beam", "white_paint", 46.0, ly_c, 246.0, 262.0, 14.0, CAB_W)
    f.box("cab_beam", "white_paint", -250.0, ly_c, 246.0, 262.0, 14.0, CAB_W)
    # back curtain with vertical fold strips standing proud toward the daybed
    f.box("cab_back_curtain", "curtain", -252.0, ly_c, 8.0, 246.0, 4.0, 324.0)
    for k in range(8):
        fy = ly_c - 140.0 + k * 40.0
        f.box("cab_back_fold", "curtain", -246.0, fy, 12.0, 242.0, 6.0, 12.0)
    # side curtains with fold strips, just inside the side posts
    for sgn in (-1.0, 1.0):
        f.box("cab_side_curtain", "curtain", -100.0, ly_c + sgn * 160.0, 8.0, 246.0, 280.0, 3.0)
        for k in range(6):     # stops before the gathered front curtain at the corner
            fx = -220.0 + k * 40.0
            f.box("cab_side_fold", "curtain", fx, ly_c + sgn * 155.0, 12.0, 242.0, 12.0, 7.0)
    # gathered front curtains at the opening corners, with accent tie-back bands
    for sgn in (-1.0, 1.0):
        f.box("cab_front_curtain", "curtain", 30.0, ly_c + sgn * 140.0, 8.0, 246.0, 44.0, 36.0)
        f.box("cab_tieback", accent, 30.0, ly_c + sgn * 140.0, 108.0, 126.0, 48.0, 40.0)
        for k in range(3):
            f.box("cab_front_fold", "curtain", 54.0, ly_c + sgn * 140.0 + (k - 1) * 12.0, 12.0, 242.0, 4.0, 8.0)
    # front valance hanging from the front beam, fold strips on its front face
    f.box("cab_valance", accent, 52.0, ly_c, 214.0, 250.0, 3.0, 332.0)
    for k in range(9):
        fy = ly_c - 144.0 + k * 36.0
        f.box("cab_valance_fold", accent, 56.0, fy, 216.0, 248.0, 3.0, 10.0)
    # layered roof: recessed ceiling panel, slab, black fascia all round, raised cap
    f.box("cab_ceiling", "fabric_cream", -102.0, ly_c, 252.0, 260.0, 282.0, 330.0)   # between the beams
    f.box("cab_roof", "white_panel", -102.0, ly_c, 262.0, 276.0, 392.0, 384.0)
    # fascia tops 1 cm below the roof top (no coplanar faces) and the side runs butt the
    # front/back runs instead of crossing them at the corners
    f.box("cab_fascia", "black", 88.0, ly_c, 254.0, 275.0, 8.0, 384.0)
    f.box("cab_fascia", "black", -298.0, ly_c, 254.0, 275.0, 8.0, 384.0)
    for sgn in (-1.0, 1.0):
        f.box("cab_fascia", "black", -105.0, ly_c + sgn * 188.0, 254.0, 275.0, 378.0, 8.0)
    f.box("cab_roofcap", "white_panel", -102.0, ly_c, 276.0, 284.0, 260.0, 260.0)
    f.box("cab_roofcap", "dark_metal", -102.0, ly_c, 284.0, 288.0, 272.0, 272.0)
    # lit ceiling cove just inside the fascia on all four sides (runs kept apart at the corners)
    f.box("cab_cove", "glow", 82.0, ly_c, 253.0, 256.0, 2.0, 360.0)
    f.box("cab_cove", "glow", -286.0, ly_c, 253.0, 256.0, 2.0, 360.0)
    for sgn in (-1.0, 1.0):
        f.box("cab_cove", "glow", -102.0, ly_c + sgn * 181.0, 253.0, 256.0, 356.0, 2.0)
    # ceiling fan: downrod, hub and four pitched blades over the daybed
    fan0 = rng.uniform(0.0, 90.0)
    f.cyl("fan_rod", "black", -100.0, ly_c, 228.0, 254.0, 2.5)
    f.cyl("fan_hub", "dark_metal", -100.0, ly_c, 218.0, 232.0, 9.0)
    for k in range(4):
        a = fan0 + k * 90.0
        bx, by = rel(0.0, 0.0, a, 52.0, 0.0)
        f.boxc("fan_blade", "white_panel", -100.0 + bx, ly_c + by, 226.0, 84.0, 17.0, 2.5, yaw=a, pitch=8.0)
    # daybed: legs, frame, mattress, bolster, pillows, throw, towel roll and a book
    for px in (-215.0, -45.0):
        for py in (-70.0, 70.0):
            f.box("bed_leg", "black", px, ly_c + py, 0.0, 14.0, 8.0, 8.0)
    f.box("bed_frame", "white_panel", -130.0, ly_c, 14.0, 32.0, 230.0, 176.0)
    f.box("bed_mattress", "cushion_white", -130.0, ly_c, 32.0, 50.0, 218.0, 166.0)
    # piping round the mattress top edge (real cushion detail, not a flat slab)
    for sgn in (-1.0, 1.0):
        f.box("bed_piping", "fabric_cream", -130.0, ly_c + sgn * 82.0, 49.0, 51.0, 214.0, 2.0)
        f.box("bed_piping", "fabric_cream", -130.0 + sgn * 108.0, ly_c, 49.0, 51.0, 2.0, 162.0)
    f.box("bed_throw", accent, -45.0, ly_c, 50.0, 56.0, 54.0, 166.0)
    f.box("bed_throw_hem", "fabric_cream", -20.0, ly_c, 50.0, 53.0, 4.0, 166.0)
    f.rod("bed_bolster", "cushion_white", -205.0, ly_c, 62.0, 150.0, 12.0, roll=90.0)
    for sgn in (-1.0, 1.0):
        f.boxc("bed_pillow", accent, -222.0, ly_c + sgn * 42.0, 72.0, 18.0, 68.0, 44.0)
    f.boxc("bed_pillow_flat", "fabric_cream", -175.0, ly_c - 30.0, 56.0, 44.0, 62.0, 12.0)
    f.rod("bed_towel", "towel_white", -45.0, ly_c + 30.0, 56.0, 80.0, 6.0, roll=90.0)
    f.box("bed_book", "dark_metal", -120.0, ly_c + 48.0, 50.0, 57.0, 32.0, 24.0)
    f.box("bed_book_pages", "towel_white", -120.0, ly_c + 48.0, 57.0, 59.0, 28.0, 20.0)
    # side table beside the daybed's front corner, with a drink
    tx, ty = -30.0, ly_c + 115.0
    f.cyl("cab_table_foot", "black", tx, ty, 0.0, 6.0, 14.0)
    f.cyl("cab_table_stem", "black", tx, ty, 6.0, 50.0, 3.0)
    f.cyl("cab_table_top", "table_top", tx, ty, 50.0, 56.0, 24.0)
    f.cyl("cab_glass", "bottle_clear", tx + 10.0, ty - 8.0, 56.0, 68.0, 3.5)
    f.box("cab_book", "fabric_navy", tx + 8.0, ty + 10.0, 56.0, 60.0, 18.0, 12.0)
    # a small lit table lamp on the side table (brass stem, warm shade)
    f.cyl("cab_lamp_base", "brass", tx - 10.0, ty + 8.0, 56.0, 60.0, 5.0)
    f.cyl("cab_lamp_stem", "brass", tx - 10.0, ty + 8.0, 60.0, 78.0, 1.2)
    f.cyl("cab_lamp_shade", "glow", tx - 10.0, ty + 8.0, 78.0, 90.0, 7.5)
    bump("cabanas")


# ------------------------------------------------------------------ the floating bar
def floating_bar(f, rng, name):
    """The island's floating bar in frame f (f at the counter centre, facing +lx): stone counter
    with dark front panel, brass trim and the island's lit name, back-bar glass with two bottle
    shelves, canopy roof on black posts, pendant globes, stools and a foot rail."""
    f.box("bar_plinth", "black", 0.0, 0.0, 0.0, 8.0, 140.0, 410.0)
    f.box("bar_body", "stone_white", 0.0, 0.0, 8.0, 104.0, 150.0, 400.0)
    f.box("bar_front", "dark_metal", 80.0, 0.0, 16.0, 94.0, 10.0, 370.0)
    f.box("bar_trim", "brass", 86.5, 0.0, 96.0, 102.0, 3.0, 370.0)
    f.box("bar_top", "table_top", 5.0, 0.0, 104.0, 112.0, 200.0, 420.0)
    f.box("bar_underled", "glow", 85.5, 0.0, 90.0, 93.0, 1.0, 360.0)
    f.rod("bar_footrail", "brass", 118.0, 0.0, 30.0, 360.0, 2.5, roll=90.0)
    for dy in (-140.0, 0.0, 140.0):
        f.box("bar_rail_bracket", "brass", 95.5, dy, 27.0, 33.0, 41.0, 5.0)
    # back-bar: glass panel with a warm lit strip behind it, uprights, two bottle shelves
    f.box("back_glass", "glass", -222.0, 0.0, 40.0, 176.0, 4.0, 380.0)
    f.box("back_glow", "glow", -226.0, 0.0, 52.0, 168.0, 1.0, 360.0)
    for sgn in (-1.0, 1.0):
        f.box("back_upright", "black", -205.0, sgn * 190.0, 0.0, 190.0, 10.0, 10.0)
    for shelf_z in (68.0, 132.0):
        f.box("back_shelf", "steel", -200.0, 0.0, shelf_z, shelf_z + 6.0, 36.0, 400.0)
        for i in range(7):
            by = -180.0 + i * 60.0 + rng.uniform(-6.0, 6.0)
            bh = rng.uniform(26.0, 34.0)
            mk = BOTTLES[(i + int(shelf_z)) % len(BOTTLES)]
            if "bottle" in KIT:
                f.kit("back_bottle", "bottle", mk, -200.0, by, shelf_z + 6.0, s=0.9)
            else:
                f.cyl("back_bottle", mk, -200.0, by, shelf_z + 6.0, shelf_z + 6.0 + bh, 3.4)
                f.cyl("back_bottle_neck", mk, -200.0, by, shelf_z + 6.0 + bh, shelf_z + 14.0 + bh, 1.8)
    # canopy over the bar on black posts, layered roof
    for px in (-215.0, 75.0):
        for py in (-225.0, 225.0):
            f.box("bar_post", "black", px, py, 0.0, 262.0, 12.0, 12.0)
    f.box("bar_beam", "black", 69.0, 0.0, 246.0, 262.0, 12.0, 462.0)
    f.box("bar_roof", "white_panel", -70.0, 0.0, 262.0, 276.0, 360.0, 500.0)
    f.box("bar_fascia", "black", 104.0, 0.0, 254.0, 275.0, 8.0, 500.0)
    f.box("bar_fascia", "black", -244.0, 0.0, 254.0, 275.0, 8.0, 500.0)
    for sgn in (-1.0, 1.0):
        f.box("bar_fascia", "black", -70.0, sgn * 246.0, 254.0, 275.0, 340.0, 8.0)
    f.box("bar_roofcap", "white_panel", -70.0, 0.0, 276.0, 284.0, 240.0, 320.0)
    f.box("bar_roofcap", "dark_metal", -70.0, 0.0, 284.0, 288.0, 252.0, 332.0)
    # pendant globes over the counter, hung from the front beam (rod at its underside)
    for dy in (-140.0, 0.0, 140.0):
        f.cyl("bar_pendant_rod", "black", 69.0, dy, 196.0, 246.0, 1.6)
        f.ell("bar_pendant", "bulb", 69.0, dy, 188.0, 9.0, 9.0, 11.0)
    # stools on the deck in front of the counter: the SkyPools kit's three parts when they
    # exist (they face the counter at yaw 180), else the built stool
    for dy in (-150.0, 0.0, 150.0):
        if all(k in KIT for k in ("stool_metal", "stool_seat", "stool_back")):
            f.kit("bar_stool", "stool_metal", "kit_steel", 155.0, dy, 0.0, yaw=180.0)
            f.kit("bar_stool_seat", "stool_seat", "kit_fabric", 155.0, dy, 0.0, yaw=180.0)
            f.kit("bar_stool_back", "stool_back", "kit_dark", 155.0, dy, 0.0, yaw=180.0)
        else:
            f.cyl("bar_stool_foot", "dark_metal", 155.0, dy, 0.0, 8.0, 15.0)
            f.cyl("bar_stool_stem", "steel", 155.0, dy, 8.0, 64.0, 3.0)
            f.cyl("bar_stool_seat", "dark_metal", 155.0, dy, 64.0, 72.0, 21.0)
    # on the top: ice bucket, glasses, a till with a lit screen
    f.cyl("bar_bucket", "steel", 30.0, 150.0, 112.0, 132.0, 11.0)
    f.cyl("bar_bucket_rim", "steel", 30.0, 150.0, 132.0, 135.0, 12.0)
    f.cyl("bar_bucket_top", "dark_metal", 30.0, 150.0, 135.0, 136.0, 9.5)
    for i, dy in enumerate((-14.0, 0.0, 14.0)):
        f.cyl("bar_glass", "bottle_clear", 45.0, 100.0 + dy, 112.0, 122.0 + i, 3.2)
    f.box("bar_till", "dark_metal", -20.0, -160.0, 112.0, 134.0, 36.0, 30.0)
    f.box("bar_till_screen", "glow", -40.0, -160.0, 134.0, 160.0, 4.0, 34.0)
    # the island's name on the counter front, 6 cm in front of the front panel face (lx 85)
    size = min(22.0, 340.0 / max(1.0, len(name) * 0.72))
    f.text("bar_name", name, 91.0, 0.0, 56.0, size, (255, 238, 205))
    f.light("bar_light", 40.0, 0.0, 210.0, 180.0, 1300.0)
    bump("floating bars")


# ------------------------------------------------------------------ dock and tender
def tender(f, rng, lx, ly):
    """A small tender boat moored alongside the dock, built in frame f at its centre, bow toward
    local +lx (the dock finger runs along island +ly, so the tender is called with a 90 deg
    subframe). Layered hull, bench, console, outboard, gunwale caps and fenders."""
    f.box("tender_hull_bottom", "hull", 0.0, 0.0, -58.0, -28.0, 440.0, 170.0)
    f.box("tender_topsides", "white_panel", -10.0, 0.0, -28.0, 34.0, 430.0, 188.0)
    f.box("tender_stripe", "dark_metal", -12.0, 0.0, 2.0, 16.0, 434.0, 192.0)
    for sgn in (-1.0, 1.0):
        f.box("tender_bow", "white_panel", 218.0, sgn * 52.0, -20.0, 34.0, 150.0, 92.0, yaw=sgn * 30.0)
        f.box("tender_gunwale", "white_panel", -14.0, sgn * 97.0, 34.0, 42.0, 428.0, 8.0)
    f.box("tender_deck", "deck", -6.0, 0.0, 34.0, 44.0, 400.0, 150.0)
    f.box("tender_bench", "white_panel", -140.0, 0.0, 44.0, 86.0, 42.0, 150.0)
    f.box("tender_bench_cushion", "fabric_cream", -140.0, 0.0, 86.0, 96.0, 40.0, 140.0)
    f.box("tender_console", "dark_metal", 30.0, 0.0, 44.0, 124.0, 55.0, 80.0)
    f.box("tender_screen", "glass", 62.0, 0.0, 118.0, 150.0, 6.0, 84.0)
    f.box("tender_seat", "fabric_cream", -40.0, 0.0, 44.0, 66.0, 45.0, 110.0)
    f.box("tender_motor", "black", -238.0, 0.0, -30.0, 66.0, 42.0, 52.0)   # on the transom, not behind it
    f.box("tender_motor_top", "dark_metal", -238.0, 0.0, 66.0, 78.0, 46.0, 56.0)
    for px in (-150.0, 60.0):
        for sgn in (-1.0, 1.0):
            f.cyl("tender_fender", "white_panel", px, sgn * 104.0, -18.0, 30.0, 9.0)
    for sgn in (-1.0, 1.0):
        f.box("tender_nav", "bulb", 196.0, sgn * 78.0, 44.0, 52.0, 10.0, 8.0)
    f.cyl("tender_flag_pole", "steel", -200.0, 0.0, 44.0, 180.0, 2.0)
    f.box("tender_flag", "fabric_navy", -227.0, 0.0, 150.0, 178.0, 52.0, 3.0)
    bump("tenders")


def dock_and_tender(f, rng):
    """A boat dock finger off the deck's +ly side with piles, cleats and fenders, and a tender
    moored alongside on mooring lines - the boat access every island has, bridge or no bridge."""
    # dock deck from inside the deck disc (ly 790) out to ly 1290, top 1.5 cm over the island deck
    f.box("dock_deck", "deck", 150.0, 1040.0, -16.0, 1.5, 240.0, 500.0)
    f.box("dock_edge", "black", 150.0, 1040.0, -16.0, -4.0, 252.0, 500.0)
    for px in (55.0, 245.0):
        for py in (840.0, 1060.0, 1260.0):
            wx, wy = f.world(px, py)
            fz = floor_z(wx, wy, f.oz - DECK_TOP)
            bed = min((fz - f.oz) if fz is not None else -480.0, -160.0) - 20.0
            f.cyl("dock_pile", "steel", px, py, bed, -14.0, 9.0)
    for px, py in ((55.0, 900.0), (245.0, 900.0), (55.0, 1200.0), (245.0, 1200.0)):
        f.box("dock_cleat_base", "steel", px, py, 1.5, 8.0, 12.0, 34.0)
        f.box("dock_cleat_horn", "steel", px, py, 6.0, 12.0, 8.0, 40.0)
    for py in (960.0, 1140.0):
        for px in (24.0, 276.0):
            f.cyl("dock_fender", "black", px, py, -75.0, -8.0, 13.0)
    # tender alongside the dock's far (+lx) side, bow toward +ly
    tf = f.sub(430.0, 1060.0, 90.0, z=-18.0)
    tender(tf, rng, 0.0, 0.0)
    # mooring lines from the dock cleats down to the tender's gunwale
    f.rope("moor_line", "wire", (245.0, 900.0, 10.0), (345.0, 880.0, 26.0), 1.6)
    f.rope("moor_line", "wire", (245.0, 1200.0, 10.0), (345.0, 1210.0, 26.0), 1.6)
    bump("boat docks")


# ------------------------------------------------------------------ footbridge
def footbridge(f, water_z, ext, landing_z):
    """A plank footbridge from the deck's rear edge (-lx) toward the shore: segments butted edge
    to edge 3 cm over the island deck (so the root never flickers on the deck disc), pile pairs
    to the traced bed, steel rails both sides, and tread steps down to the landing ground."""
    deck_top_abs = water_z + DECK_TOP
    x = -860.0
    end = x - ext
    while x > end + 1.0:
        seg = min(250.0, x - end)
        f.box("bridge_deck", "deck", x - seg / 2.0, 0.0, -11.0, 3.0, seg, 260.0)
        x -= seg
    mid = (-860.0 + end) / 2.0
    for sgn in (-1.0, 1.0):
        f.box("bridge_stringer", "hull", mid, sgn * 112.0, -24.0, -11.0, ext + 40.0, 18.0)
        f.box("bridge_rail_top", "steel", mid, sgn * 124.0, 92.0, 97.0, ext + 40.0, 6.0)
        f.box("bridge_rail_mid", "steel", mid, sgn * 124.0, 52.0, 56.0, ext + 40.0, 4.0)
    px = -860.0 - 200.0
    while px > end + 60.0:
        wx, wy = f.world(px, 0.0)
        fz = floor_z(wx, wy, water_z)
        bed = (fz - f.oz) if fz is not None else -480.0
        bed = min(bed, -160.0)
        for sgn in (-1.0, 1.0):
            f.cyl("bridge_pile", "steel", px, sgn * 105.0, bed, -20.0, 8.0)
        px -= 400.0
    rp = -880.0
    while rp >= end - 20.0:
        for sgn in (-1.0, 1.0):
            f.cyl("bridge_rail_post", "steel", rp, sgn * 124.0, 3.0, 94.0, 2.4)
        rp -= 250.0
    # steps down to the traced shore ground at the landing: even risers, each tread's top one
    # riser above the one below, the last one riser above the landing (the old 2-step formula
    # left the first step up to 100 cm below the bridge and floating over the ground)
    drop = (deck_top_abs + 3.0) - landing_z
    if drop > 8.0:
        n = max(1, min(4, int(math.ceil(drop / 22.0))))   # at most 4 treads, inside the checked bridge box
        riser = drop / (n + 1.0)
        for i in range(n):
            top_abs = deck_top_abs + 3.0 - (i + 1) * riser
            top_rel = top_abs - f.oz
            lx = end - 45.0 - i * 72.0
            f.box("bridge_step", "stone_white", lx, 0.0, top_rel - (riser + 2.0), top_rel, 76.0, 260.0)
    bump("footbridges")


# ------------------------------------------------------------------ one whole island
def build_island(b, cx, cy, yaw, water_z, bridge_ext, landing_z, name, accent, rng):
    """Queue one floating cabana island into batch b. Frame: +lx out over the water (cabanas
    face it), -lx toward the bridge shore, +ly toward the boat dock, oz = deck top."""
    f = Frame(b, cx, cy, water_z + DECK_TOP, yaw)
    r = DECK_R
    # pontoon drum below the waterline with a rub band, rubber rim, white disc deck, paver inlay
    f.cyl("pontoon", "hull", 0.0, 0.0, -118.0, -10.0, r - 130.0)
    f.cyl("pontoon_rub", "dark_metal", 0.0, 0.0, -62.0, -46.0, r - 126.0)
    f.cyl("deck_rim", "black", 0.0, 0.0, -18.0, -7.0, r + 8.0)
    f.cyl("deck_disc", "deck", 0.0, 0.0, -8.0, 0.0, r)
    f.cyl("deck_inlay", "deck_inlay", 0.0, 0.0, 0.0, 0.7, r - 220.0)
    # fender tyres round the rim (clear of the bridge root, dock root and swim ladder)
    for a in (45.0, 90.0, 135.0, 225.0, 315.0):
        tx, ty = rel(0.0, 0.0, a, r + 4.0, 0.0)
        f.cyl("fender_tyre", "black", tx, ty, -78.0, -12.0, 15.0)
    # arrival runner from the bridge root to the centre lounge
    f.box("arrival_runner", accent, -410.0, 0.0, 0.0, 1.6, 650.0, 170.0)
    f.box("arrival_runner_inlay", "fabric_cream", -410.0, 0.0, 1.6, 2.2, 560.0, 120.0)
    # mooring piles through the deck at the four diagonals down to the traced bed, caps, cleats and lines
    for sx, sy in ((600.0, 600.0), (600.0, -600.0), (-600.0, 600.0), (-600.0, -600.0)):
        wx, wy = f.world(sx, sy)
        fz = floor_z(wx, wy, water_z)
        bed = min((fz - f.oz) if fz is not None else -460.0, -160.0) - 20.0
        f.cyl("moor_pile", "steel", sx, sy, bed, 92.0, 9.0)
        f.cyl("moor_pile_cap", "white_panel", sx, sy, 90.0, 99.0, 13.0)
        if sx < 0.0:
            continue    # the floating bar (-ly) and the fire pit (+ly) sit over these cleats' spots
        ix, iy = sx * 0.72, sy * 0.72
        f.box("moor_cleat", "steel", ix, iy, 0.0, 9.0, 12.0, 30.0, yaw=45.0 if sx * sy > 0 else -45.0)
        f.rope("moor_line", "wire", (sx, sy, 84.0), (ix, iy, 10.0), 1.6)
    # two curtained cabanas facing +lx, a lounger pair and parasol in front of each
    for i, ly_c in enumerate((230.0, -230.0)):
        cf = f.sub(420.0, ly_c)
        cabana(cf, rng, 0.0, accent, i)
        for sgn in (-1.0, 1.0):
            lounger(f, 680.0, ly_c + sgn * 42.0, "cushion_white" if (i + (sgn > 0)) % 2 else "fabric_cream")
        umbrella(f, 800.0, ly_c, accent)   # moved from 598: its canopy ran 42 cm into the cabana roof
    # centre lounge: two loungers and a parasol between them, side table at their feet, on a rug
    f.box("lounge_rug", "fabric_navy", -20.0, 0.0, 0.7, 1.0, 380.0, 320.0)
    f.box("lounge_rug_border", "fabric_cream", -20.0, 0.0, 1.0, 1.2, 368.0, 308.0)
    lounger(f, -20.0, 125.0, "cushion_white")
    lounger(f, -20.0, -125.0, "fabric_cream")
    umbrella(f, -118.0, 0.0, "fabric_cream")
    side_table(f, 78.0, 0.0)
    # floating bar at the rear-left, stools facing the centre lounge
    bf = f.sub(-420.0, -340.0)
    floating_bar(bf, rng, name)
    # fire-pit lounge at the rear-right: stone ring, steel bowl, glowing coals, two sofas
    fx, fy = -420.0, 420.0
    for k in range(11):        # 11 stones: 550 cm of stone round the 616 cm ring, so none overlap
        a = (360.0 / 11.0) * k + rng.uniform(-3.0, 3.0)
        px, py = rel(fx, fy, a, 98.0, 0.0)
        f.box("fire_stone", "stone_white", px, py, 0.0, 38.0, 50.0, 32.0, yaw=a + 90.0)
    f.cyl("fire_bowl", "black", fx, fy, 0.0, 26.0, 66.0)
    f.cyl("fire_rim", "steel", fx, fy, 26.0, 33.0, 70.0)
    f.cyl("fire_coal", "hull", fx, fy, 28.0, 34.0, 52.0)
    for k in range(7):
        a = math.radians(51.0 * k + 12.0)
        ex, ey = rel(fx, fy, 0.0, math.cos(a) * 34.0, math.sin(a) * 34.0)
        f.boxc("fire_ember", "bulb", ex, ey, 38.0, 24.0, 15.0, 7.0, yaw=51.0 * k)
    f.cone("fire_flame", "bulb", fx, fy, 34.0, 92.0, 20.0)
    f.cone("fire_flame_b", "bulb", fx + 7.0, fy - 5.0, 34.0, 66.0, 10.0)
    sofa(f, fx, fy - 245.0, 90.0, "fabric_cream", accent)
    sofa(f, fx, fy + 245.0, -90.0, "fabric_cream", accent)
    f.light("fire_light", fx, fy, 150.0, 120.0, 900.0, (255, 170, 100))
    # palm planters: rear edge and the dock side, kept inside the deck disc
    # (the rear one moved from (-660,180): it stood in the floating bar's back-bar glass)
    palm_planter(f, rng, -640.0, 500.0)
    palm_planter(f, rng, 170.0, 640.0)
    shrub(f, rng, -180.0, 560.0, 0.0, h=90.0)
    shrub(f, rng, 300.0, -560.0, 0.0, h=90.0)
    # festoon poles round the deck and strings edge to edge. The rear-left pole moved from
    # (-520,-520): its post rose through the floating bar's canopy roof. The diagonal string is
    # gone: it sagged into both cabana roofs.
    tops = []
    for sx, sy in ((520.0, 520.0), (520.0, -520.0), (-520.0, -640.0), (-520.0, 520.0)):
        f.cyl("festoon_base", "black", sx, sy, 0.0, 8.0, 14.0)
        f.cyl("festoon_pole", "black", sx, sy, 6.0, 332.0, 3.5)
        f.ell("festoon_finial", "brass", sx, sy, 338.0, 5.0, 5.0, 5.0)
        tops.append((sx, sy, 326.0))
    for i in range(4):
        festoon(f, tops[i], tops[(i + 1) % 4], sag=35.0)
    # landing bollards flanking the bridge root
    bollard(f, -795.0, 175.0)
    bollard(f, -795.0, -175.0)
    # front rail: posts and two rails along the front arc, gap at the swim ladder (angle 0)
    arc = []
    a = -55.0
    while a <= 55.1:
        if abs(a) > 9.0:
            arc.append(a)
        a += 11.5
    pts = []
    for adeg in arc:
        px, py = rel(0.0, 0.0, adeg, r - 48.0, 0.0)
        f.cyl("front_rail_post", "steel", px, py, 0.0, 96.0, 2.6)
        pts.append((px, py))
    runs = []
    run = []
    for adeg, p in zip(arc, pts):
        if run and abs(adeg) > 9.0 and abs(run[-1][0] - adeg) > 20.0:
            runs.append(run)
            run = []
        run.append((adeg, p))
    if run:
        runs.append(run)
    for run in runs:
        for (a0, p0), (a1, p1) in zip(run, run[1:]):
            f.rope("front_rail_top", "steel", (p0[0], p0[1], 93.0), (p1[0], p1[1], 93.0), 2.2)
            f.rope("front_rail_mid", "steel", (p0[0], p0[1], 52.0), (p1[0], p1[1], 52.0), 1.6)
            # warm LED strip on the deck face under the rail, one segment per rail bay
            e0 = rel(0.0, 0.0, a0, r + 1.0, 0.0)
            e1 = rel(0.0, 0.0, a1, r + 1.0, 0.0)
            el = math.hypot(e1[0] - e0[0], e1[1] - e0[1])
            f.box("deck_edge_led", "glow", (e0[0] + e1[0]) / 2.0, (e0[1] + e1[1]) / 2.0, -6.0, -3.0,
                  el - 2.0, 2.0, yaw=math.degrees(math.atan2(e1[1] - e0[1], e1[0] - e0[0])))
    # swim ladder at the front centre, down into the water, wet pad where swimmers step out
    for sgn in (-1.0, 1.0):
        f.cyl("ladder_rail", "steel", r + 6.0, sgn * 35.0, -130.0, 62.0, 2.6)
        f.rope("ladder_grab", "steel", (r + 6.0, sgn * 35.0, 62.0), (r - 46.0, sgn * 35.0, 96.0), 2.4)
    for z in (-20.0, -52.0, -84.0, -116.0):
        f.box("ladder_rung", "steel", r + 6.0, 0.0, z - 3.0, z + 3.0, 6.0, 76.0)
    f.box("ladder_pad", "black", r - 52.0, 0.0, 0.0, 1.8, 86.0, 96.0)
    f.box("ladder_glow", "glow", r - 52.0, 0.0, 1.8, 2.6, 78.0, 4.0)
    # centre warm light over the lounge
    f.light("deck_light", -40.0, 0.0, 300.0, 150.0, 1600.0)
    # boat dock and tender on the +ly side
    dock_and_tender(f, rng)
    # footbridge to the shore when one was cleared
    if bridge_ext > 0.0:
        footbridge(f, water_z, bridge_ext, landing_z)
    bump("islands")


# ------------------------------------------------------------------ siting
def snap_yaw(dx, dy, fallback):
    """Cardinal yaw facing direction (dx, dy): local +lx points that way."""
    if dx == 0.0 and dy == 0.0:
        return fallback
    if abs(dx) >= abs(dy):
        return 0.0 if dx >= 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def try_candidate(clear, body, cx, cy, yaw, built_centres):
    """Probe one candidate centre. Returns (water_z, bridge_ext, landing_z, why):
    (..., "") on success, (None, 0, None, reason) on refusal."""
    # water under the whole deck footprint: centre + eight rim points at r 880 (the deck is
    # r 900, so no edge can hang over a shore), one level
    samples = [(cx, cy)]
    for k in range(8):
        a = math.radians(45.0 * k)
        samples.append((cx + 880.0 * math.cos(a), cy + 880.0 * math.sin(a)))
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
    # keep-outs: River Walk, shipping lane, marina/port rectangles, this run's other islands
    f = Frame(None, cx, cy, water_z, yaw)
    if in_shipping_lane(cx, cy):
        return None, 0.0, None, "inside the ship-channel lane"
    for (px, py) in samples + [f.world(-DECK_R, 0.0), f.world(0.0, 1350.0), f.world(430.0, 1060.0)]:
        if keepout(px, py):
            return None, 0.0, None, f"inside the River Walk keep-out at ({px:.0f},{py:.0f})"
    # the boat dock and its tender float too: water under the dock end and the tender's berth
    for (lx, ly), what in (((150.0, 1290.0), "dock end"), ((430.0, 1060.0), "tender")):
        x, y = f.world(lx, ly)
        z, label = trace_point(x, y, [])
        if z is None or "water" not in label.lower():
            return None, 0.0, None, f"{what} would not be over water at ({x:.0f},{y:.0f}): hits {label or 'nothing'}"
    for (bx, by) in built_centres:
        if math.hypot(cx - bx, cy - by) < MIN_SPACING:
            return None, 0.0, None, "too close to another cabana island this run"
    island_box = f.aabb(-DECK_R - 60.0, DECK_R + 60.0, -DECK_R - 60.0, 1420.0)
    if rects_overlap(island_box, MARINA_EXCL):
        return None, 0.0, None, "overlaps the marina berths (job 29)"
    if rects_overlap(island_box, PORT_EXCL):
        return None, 0.0, None, "overlaps the port island search (job 61)"
    z0, z1 = water_z - 560.0, water_z + CHECK_TOP
    why = clear.blocked_by(*island_box, z0, z1, margin=50.0)
    if why is not None:
        return None, 0.0, None, f"island box blocked by {why}"
    # footbridge: opposite the cabana fronts, toward the nearest shore edge of this body.
    # Yaw is cardinal, so the bridge runs along one world axis.
    bridge_ext, landing_z, bridge_box = 0.0, None, None
    # endl is the bridge's landward end: 250 cm past the water body's edge, on the shore side.
    # The bridge is built from local lx -860, so ext = (centre-to-end distance) - 860.
    if yaw == 0.0:        # faces +x, bridge toward -x
        gap = (cx - DECK_R) - body["x0"]
        endl = (body["x0"] - 250.0, cy)
        bdir = (-1.0, 0.0)
    elif yaw == 180.0:    # faces -x, bridge toward +x
        gap = body["x1"] - (cx + DECK_R)
        endl = (body["x1"] + 250.0, cy)
        bdir = (1.0, 0.0)
    elif yaw == 90.0:     # faces +y, bridge toward -y
        gap = (cy - DECK_R) - body["y0"]
        endl = (cx, body["y0"] - 250.0)
        bdir = (0.0, -1.0)
    else:                 # faces -y, bridge toward +y
        gap = body["y1"] - (cy + DECK_R)
        endl = (cx, body["y1"] + 250.0)
        bdir = (0.0, 1.0)
    ext = gap + DECK_R + 250.0 - 860.0
    if gap >= -200.0 and 200.0 <= ext <= MAX_BRIDGE:
        # the landing must be dry shore, level enough for steps (same test at the centre and
        # at both bridge-edge offsets, in the direction across the bridge)
        perp = (bdir[1], bdir[0])
        lzs = []
        dry_ok = True
        for s in (-110.0, 0.0, 110.0):
            x, y = endl[0] + perp[0] * s, endl[1] + perp[1] * s
            z, label = trace_point(x, y, [])
            if z is None or not is_shore(label):
                dry_ok = False
                break
            lzs.append(z)
        if dry_ok:
            # the stair run continues 250 past the landing: same shore, same level there
            sx, sy = endl[0] + bdir[0] * 250.0, endl[1] + bdir[1] * 250.0
            z, label = trace_point(sx, sy, [])
            if z is None or not is_shore(label) or abs(z - lzs[1]) > 80.0:
                dry_ok = False
        if dry_ok:
            landing_z = lzs[1]
            drop = (water_z + DECK_TOP + 3.0) - landing_z
            if -10.0 <= drop <= 170.0:
                bridge_ext = ext
                bx0, bx1 = sorted((cx + bdir[0] * (DECK_R - 40.0), endl[0] + bdir[0] * 160.0))
                by0, by1 = sorted((cy + bdir[1] * (DECK_R - 40.0), endl[1] + bdir[1] * 160.0))
                if yaw in (0.0, 180.0):
                    bridge_box = (bx0, bx1, cy - 200.0, cy + 200.0)
                else:
                    bridge_box = (cx - 200.0, cx + 200.0, by0, by1)
                why = clear.blocked_by(*bridge_box, z0, water_z + 500.0, margin=50.0)
                if why is not None:
                    bridge_ext, landing_z, bridge_box = 0.0, None, None
    return water_z, bridge_ext, landing_z, ""


def island_boxes(cx, cy, yaw, water_z, bridge_ext):
    """(island_box, dock is inside it, bridge_box or None) in world AABBs for claim/is_clear."""
    f = Frame(None, cx, cy, water_z, yaw)
    island_box = f.aabb(-DECK_R - 60.0, DECK_R + 60.0, -DECK_R - 60.0, 1420.0)
    bridge_box = None
    if bridge_ext > 0.0:
        # 320 past the landing covers the widest stair run (4 treads, see footbridge)
        bridge_box = f.aabb(-860.0 - bridge_ext - 320.0, -DECK_R + 80.0, -200.0, 200.0)
    return island_box, bridge_box


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    load_meshes()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)     # the only actors this script ever destroys are its own pcix_*
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    clear = CC.Clearance(own_prefix=P, log=log)   # allow_water stays off: the bay still blocks
    discover_bodies()
    if not BODIES:
        log("no lagoon/lake water body large enough found in the level: nothing built")
        log("nothing hidden, no existing actor moved or removed; only pcix_* actors from the previous run destroyed")
        return

    names = ISLAND_NAMES[:]
    random.Random(638).shuffle(names)
    merged = Batch()
    built = 0
    built_centres = []
    offsets = [(0.0, 0.0), (0.35, 0.0), (-0.35, 0.0), (0.0, 0.35), (0.0, -0.35),
               (0.35, 0.35), (-0.35, -0.35), (0.35, -0.35), (-0.35, 0.35),
               (0.55, 0.0), (-0.55, 0.0), (0.0, 0.55), (0.0, -0.55),
               (0.55, 0.35), (-0.55, -0.35), (0.55, -0.35), (-0.55, 0.35)]
    for body in BODIES:
        if built >= MAX_ISLANDS:
            break
        bw, bd = body["x1"] - body["x0"], body["y1"] - body["y0"]
        slots = 2 if (bw >= 5200.0 and bd >= 4200.0) else 1
        bcx, bcy = (body["x0"] + body["x1"]) / 2.0, (body["y0"] + body["y1"]) / 2.0
        for slot in range(slots):
            if built >= MAX_ISLANDS:
                break
            name = names[built % len(names)]
            accent = ACCENTS[built % len(ACCENTS)]
            placed = False
            for fi, (fx, fy) in enumerate(offsets):
                span_x = max(0.0, bw / 2.0 - DECK_R - 350.0)
                span_y = max(0.0, bd / 2.0 - DECK_R - 350.0)
                # offsets are fractions of the usable span on each side of the body centre
                cx = bcx + fx * span_x
                cy = bcy + fy * span_y
                if slot == 1 and fi == 0:
                    continue    # second island on one body starts off-centre
                fallback = (0.0, 90.0, 180.0, -90.0)[built % 4]
                yaw = snap_yaw(bcx - cx, bcy - cy, fallback)
                water_z, bridge_ext, landing_z, why = try_candidate(
                    clear, body, cx, cy, yaw, built_centres)
                if why:
                    log(f"skip '{name}' on body at ({bcx:.0f},{bcy:.0f}) slot {slot + 1} "
                        f"candidate ({cx:.0f},{cy:.0f}): {why}")
                    continue
                island_box, bridge_box = island_boxes(cx, cy, yaw, water_z, bridge_ext)
                z0, z1 = water_z - 560.0, water_z + CHECK_TOP
                # final is_clear on every box first, then claim them together (fix-job lesson:
                # a claim made before a later check can block the job's own next piece)
                if not clear.is_clear(*island_box, z0, z1, margin=50.0,
                                      what=f"'{name}' island at ({cx:.0f},{cy:.0f})"):
                    continue
                if bridge_box is not None and not clear.is_clear(
                        *bridge_box, z0, water_z + 500.0, margin=50.0,
                        what=f"'{name}' footbridge"):
                    bridge_ext, landing_z, bridge_box = 0.0, None, None
                rng = random.Random(638000 + int(abs(cx)) + int(abs(cy)) + built)
                ib = Batch()
                try:
                    build_island(ib, cx, cy, yaw, water_z, bridge_ext,
                                   landing_z if landing_z is not None else water_z,
                                   name, accent, rng)
                except Exception as e:  # noqa: BLE001
                    log(f"FAILED building '{name}', its pieces dropped: {e}\n{traceback.format_exc()[-1500:]}")
                    placed = True     # a builder fault is not a spot fault: do not retry elsewhere
                    break
                merged.merge(ib)
                clear.claim(*island_box, z0, z1)
                if bridge_box is not None:
                    clear.claim(*bridge_box, z0, water_z + 500.0)
                built += 1
                built_centres.append((cx, cy))
                placed = True
                log(f"built '{name}' (2 cabanas + floating bar + "
                    f"{'footbridge' if bridge_ext > 0 else 'boat dock only'}) at ({cx:.0f},{cy:.0f}), "
                    f"yaw {yaw:.0f}, water z {water_z:.0f}, deck top {water_z + DECK_TOP:.0f}"
                    + (f", bridge {bridge_ext:.0f} cm to shore z {landing_z:.0f}" if bridge_ext > 0 else
                       ", no bridge landing (gap too long or shore not dry)"))
                break
            if not placed:
                log(f"skip '{name}': no clear cabana-island spot on the body at ({bcx:.0f},{bcy:.0f})")

    pieces = merged.flush()
    log(f"built {built} cabana island(s), {pieces} instanced pieces total")
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log(f"clearance-rejected final checks: {clear.skipped}")
    log("nothing hidden, no existing actor moved or removed; only pcix_* actors from the previous run destroyed")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG) + "\n")
except Exception:  # noqa: BLE001
    pass
