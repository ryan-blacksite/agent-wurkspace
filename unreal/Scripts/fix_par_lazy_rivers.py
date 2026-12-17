"""par_lazy_rivers: lazy rivers looping round the apartment towers' pool decks (job 553 of the office swarm).

SWARM.md job table, row 553, word for word:
"Lazy rivers that loop round the absurd apartment towers' pool decks: a winding channel with bridges,
floating tubes, a swim-up bar, palms" | `plrx_` | `City/Paradise/LazyRivers` | open

Governing text, SWARM.md "Utopia nights out (550-569, Dec 13): add-only", word for word (the part that binds
this job): "553 joins the apartment pool decks from the amenity jobs and never moves them."
And the apartment rule it rides on (top of SWARM.md): "Apartments can't be normal apartments... they have to
be fucking awesome to explore and have absurd amenities like lagunas/wave pools with beaches and water parks
(that the user can actually go on). all the ridiculous amenities of the top societies in the world. And
everything beautiful! LFG". Apartment amenities rules (290-299) also hold: additions only, city_clear checking,
the city's water material, tiled or stone pool edges, steps and ledges you can see under the surface, never
water hidden inside a solid deck; and for every lazy river its centreline is written to
unreal/Content/Rides/<prefix>ride_<n>.json with an actor labelled <prefix>ride_<n> tagged WurkRide at the entry.

What it builds (label prefix plrx_, folder City/Paradise/LazyRivers; existing project materials and kit meshes
only, no new assets, nothing hidden, nothing removed but its own plrx_ actors):
One winding lazy-river loop per apartment district - northwest, neighborhoods, uptown, gardens - each loop
running round a pool-deck island, on its own stone plinth at ground level in a district block:

  1. a winding channel: 64 short segments round a three-lobe modulated ellipse (channel 380 cm wide), pale
     tiled bed, open water (the city's pool water) with its surface 68 cm over the deck, stone inner and
     outer walls, pale coping sunk into both wall tops; entry steps over the outer wall at the south point
     (the outer wall and coping are left out over that opening) and submerged steps down into the water;
  2. the pool-deck island inside the loop: a paver deck with a swim-up bar on its north edge (counter across
     the inner wall line, back shelf with bottles on the island side, stools standing in the water on the
     channel side, pendant globes), a pergola lounge over two loungers at its west end, a fire pit, one
     palm in a planter at its north-east corner and a shrub-and-flower bed along its east edge;
  3. two footbridges over the channel (pale decks on posts, glass rails, steps up at both ends, butted to
     the decks), floating inflatable tubes segmented round a ring on the water and a stack by the entry,
     outer-deck loungers facing the water with an umbrella, a cafe set and a bench on the west deck, a
     lifeguard stand, festoon string lights on poles over the loop, lantern bollards, corner planters with
     palms, and a lit entrance name sign;
  4. a ride record per loop for job 290: plrx_ride_<n>.json (centreline points in cm at float height, channel
     width, top and exit at the entry steps) and a plrx_ride_<n> actor tagged WurkRide at the entry.

Where: candidate spots are generated on a lattice inside the blocks of district_plan.theme_blocks() for the
four apartment districts (northwest mid-rise apartments, neighborhoods resort apartments, uptown luxury
towers, gardens terrace apartments), keeping each footprint and its plinth rim at least 12 m inside the block
line. Spots nearest an existing amenity-job pool deck are tried first: at run time the script collects the
instance centres of every "water" actor belonging to another job's amen_* prefix (the pool decks jobs
291-299 and 360-368 built) and ranks spots by distance to the nearest one, so each loop joins a pool deck
that is already there. If the level has no amenity water yet, the ranking falls back to the most interior
spots. Every spot passes city_clear.Clearance (ground traced, ground range at most 300 cm, footprint and
plinth rim clear up to full height) and is claimed before building. Downtown roofs are not used: a loop
needs a 40 m x 30 m footprint and amen_downtown.py already rules out lazy rivers on the small downtown
roofs. A district where no spot fits at any of the three sizes is logged and skipped.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with plrx_, and nothing else. It
  never moves, rotates, rescales, re-materials, hides, deletes or edits any actor it did not make. Its
  "Removes" is nothing and it hides nothing. Existing amenity pool decks are joined, never touched.
- Every footprint stays inside its block, at least 12 m inside the block line, so streets, sidewalks,
  crossings, doors and the tram line are never touched. The plinth stands from under the lowest ground of
  its footprint and rim to a cap above the highest, so nothing floats or sinks; the channel is an open ring
  of bed, walls and water standing on that deck (never water sealed inside a solid slab).
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and material). Lights cast
  no shadows. No people, no real brands, no browns: whites, light greys, glass, brushed and black metal,
  brass trim; colour only in fabric, cushions, tubes, bottles, flowers and the water.
- A loop whose builder fails is logged with its traceback and its queued pieces are dropped; other loops build.

Photoreal pass (job 596, edits this script in place, same plrx_ prefix and folder; every placement
kept, no piece moved, nothing hidden or removed but plrx_ actors):
- the lantern posts are the Bay's real SM_LampX_* cast parts (anchor plate, cast flare, tapered pole,
  collar, cap) under a lit glass globe with a warm bulb core and the cast cap (was a built globe post);
- the festoon poles stand on real SM_LampX anchor plates with the real tapered SM_LampX_Pole;
- the swim-up bar: its stools are the real SM_f9_stool_back kit stools standing on the channel bed
  facing the counter (the built fallback stools now stand on the bed top too, not buried in it), its
  back-bar bottles are the CEO kit bottle meshes (wine, gin, champagne), the counter gains three real
  wine and rocks glasses at the water edge (an addition at the bar's own spot), its foot rail is the
  real chamfered SM_ParkX_Bar brass on the water side, and each pendant gains a lit glass globe over
  its warm core;
- the bridge glass-rail tops and posts, the entry handrail posts, the bar beam and posts and the
  pergola posts and beams are the real chamfered SM_ParkX_Bar steel instead of plain boxes;
- the bench seat and back slats are the real SM_ParkX_SlatSeat/SlatBack composite slats on the
  unchanged black steel frames, and the fire-pit stools are the real kit stools facing the pit;
- the corner and island planters are the real 100 cm SM_Prom_Planter stone planters scaled to their
  bed with the soil surface just under the rim (plants now start 8 cm higher than the old built walls);
- the "bulb" and "candle" materials no longer cast shadows (Map Check: no shadows a light doesn't need).
Every material stays an existing textured asset from main; no new material is made. Each real-mesh
upgrade falls back to the old built piece if its mesh is missing at run time, so a missing kit mesh
only loses its upgrade, never the build.

Run in the live editor (PC session only, after the apartment districts and their amenity jobs in PC order):
    py "Scripts/par_lazy_rivers.py"
Log: par_lazy_rivers.txt next to this script. Safe to re-run (destroys only plrx_* first).
Model: Muse Ember 1.1 Free (job 553 original), Qwen4-35B-A3B (job 596 photoreal pass)
Fix (SWARM.md job 1194 `use_existing_rides`, the "Everything works" contract of rows 1162-1196):
the rides this script builds are now tagged for the ride system. The last section of this
copy gives every WurkRide marker its `ride:<id>`, adds a typed WurkRideStation where riders
start and finish and WurkRideCar cars, and turns the centreline this script writes to
Content/Rides into a WurkRidePoint chain every 2-5 m (`i:<n>`, banked on the curves). Row 1194
has no label prefix of its own (its prefix column is "-"), so the fix works inside this
script's own prefix and puts its new actors in City/Attractions/Use/Rides. Nothing is moved,
hidden or deleted and the build above is unchanged: geometry, materials, sizes and placements
are exactly as before. Its log lands next to this copy (fix_<script>.txt).
Model: SubQ Savant 1.4.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "plrx_"
FOLDER = "City/Paradise/LazyRivers"
RIDES_DIR = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides"))

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first (each path checked under unreal/Content/ on this branch). A key
# with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "stone_cream": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "plinth": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "deck": ["/Game/City/RealBuildings/M_RB_Pavers", LX + "M_Lifex_PaverField"],
    "basin_wall": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "basin_floor": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/RealBuildings/M_RB_PathGranite"],
    "coping": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "glow": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "uplight": [LX + "M_Lifex_UplightLens", "/Game/City/Signage/M_SGN_GlowWarm"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Stone"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "pool_water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "white_panel": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "awning_navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_AwningTeal"],
    "awning_red": [LX + "M_Lifex_AwningRed", SF + "MI_SF_AwningRed"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "leaf": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "bark": [LX + "MI_Lifex_BarkDark", LX + "M_Lifex_Bark"],
    "frond": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed", LX + "M_Lifex_FruitRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold", LX + "M_Lifex_FruitYellow"],
    "tube_teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_FruitGreen"],
    "tube_coral": [LX + "M_Lifex_AwningRed", LX + "M_Lifex_FruitRed"],
    "tube_sun": [LX + "M_Lifex_FruitYellow", LX + "M_Lifex_FlowerGold"],
    "tube_navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_AwningTeal"],
    "candle": [LX + "M_Lifex_Candle", LX + "M_Lifex_BulbWarm"],
    "bottle_amber": [LX + "M_Lifex_FruitYellow", "/Game/City/Signage/M_SGN_GlowWarm"],
    "bottle_green": [LX + "M_Lifex_FruitGreen", LX + "M_Lifex_LeafA"],
    "bottle_clear": [SF + "MI_SF_Panel_upper", SF + "MI_SF_Glass"],
}

# Real kit meshes (paths checked under unreal/Content/): the exterior palm and shrub, pivots at their bases
# the way amen_waterpark.py places them. Heights at scale 1 are read from their bounds in load_meshes.
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
    # Photoreal pass (job 596): real kit meshes for the props (every path checked under
    # unreal/Content/ on this branch). Lamp parts: anchor plate 16 tall, cast flare 34, tapered pole
    # 800, collar 22, cap 6.8, pivots at their bottoms (the heights bay_lamps_detail.py documents).
    "lamp_base": "/Game/Bay/LampsDetail/SM_LampX_Base",
    "lamp_foot": "/Game/Bay/LampsDetail/SM_LampX_Foot",
    "lamp_pole": "/Game/Bay/LampsDetail/SM_LampX_Pole",
    "lamp_collar": "/Game/Bay/LampsDetail/SM_LampX_Collar",
    "lamp_cap": "/Game/Bay/LampsDetail/SM_LampX_Cap",
    # SM_f9_stool_back faces +x at yaw 0, pivot at the floor (as the amenity jobs place it).
    "stool": "/Game/FurnitureHQ/bsl_floor9/SM_f9_stool_back",
    # SM_ParkX_SlatSeat is 180 long (y) x 9 deep x 4 thick, SlatBack 180 x 3 x 8, both centred;
    # SM_ParkX_Bar is a 100 cm chamfered steel bar, 100 cm tall, centred (out_park.py / amen jobs).
    "slat_seat": "/Game/Bay/ParkDetail/SM_ParkX_SlatSeat",
    "slat_back": "/Game/Bay/ParkDetail/SM_ParkX_SlatBack",
    "bar": "/Game/Bay/ParkDetail/SM_ParkX_Bar",
    # The 100 cm stone planter, centred, about 100 tall at scale 1 (par_tide_pools.py scales it the same way).
    "planter": "/Game/Bay/PromenadeDetail/SM_Prom_Planter",
    # CEO kit bottles and glasses at scale 1, pivots at their bases (par_tide_pools.py uses them).
    "bottle_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_wine",
    "bottle_gin": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_gin",
    "bottle_champagne": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_champagne",
    "glass_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_glass_wine",
    "glass_rocks": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_glass_rocks",
}
BOTTLE_KITS = ("bottle_wine", "bottle_gin", "bottle_champagne")
GLASS_KITS = ("glass_wine", "glass_rocks")
LAMP_PARTS = ("lamp_base", "lamp_foot", "lamp_pole", "lamp_collar", "lamp_cap")
REAL = {}              # mesh key -> True, only the kit meshes that loaded
PALM_H = [950.0]       # SM_ext_palm height at scale 1 (from its bounds when it loads)
SHRUB_H = [100.0]      # SM_ext_shrub height at scale 1 (from its bounds when it loads)

CUSHIONS = ("awning_cream", "awning_teal", "awning_navy")
TUBES = ("tube_teal", "tube_coral", "tube_sun", "tube_navy")
DISTRICTS = [
    ("northwest", ["The Meander", "Lagoon Drift", "Slowwater Loop"]),
    ("neighborhoods", ["Coral Current", "The Ribbon Drift", "Palmwater Loop"]),
    ("uptown", ["Aerie Drift", "The Long Float", "Meridian Meander"]),
    ("gardens", ["Fernwater Loop", "The Lazy Ribbon", "Canopy Current"]),
]
AMEN_PREFIXES = ("amnwx_", "amnbx_", "amgdx_", "amhlx_", "amesx_", "amlkx_", "amupx_", "amdtx_",
                 "amwpx_", "amcpx_", "amfsx_", "ammkx_", "ammux_", "amcix_", "amrsx_", "amolx_",
                 "amtpx_", "amspx_")

LOG = []
COUNT = {}
SKIPPED = []
RIDES = []          # (ride label, json dict) written at the end of a successful run
M = {}              # material key -> loaded existing material (load_materials)
POOL_PTS = []       # existing amenity-job water instance centres (world x, y), for spot ranking
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0          # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
INSET = 1200.0         # every footprint stays this far inside its block line (sidewalk + walking width clear)
CHECK_H = 750.0        # clearance height over the deck (palm crowns are the tallest piece)
CHAN = 380.0           # lazy-river channel width (cm)
WALL = 60.0            # channel wall thickness
WALL_H = 90.0          # channel wall height over the deck
WL = 68.0              # water surface over the deck (bed top is at 12)


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before anything
    is destroyed (RULES checklist item 8)."""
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


def load_meshes():
    """The real kit meshes that exist (loaded before anything is destroyed, like the materials). A missing
    mesh is logged once here and its builder falls back to a built piece, so a missing mesh only loses its
    upgrade, never the build."""
    for key, path in MESH_PATHS.items():
        if not eal.does_asset_exist(path):
            log(f"  note: real mesh {key} missing ({path}): built piece used instead")
            continue
        REAL[key] = True
        if key not in ("palm", "shrub"):   # only the plants need their scale-1 height read
            continue
        try:
            bb = unreal.load_asset(path).get_bounding_box()
            h = max(bb.max.z - bb.min.z, 1.0)
            if key == "palm":
                PALM_H[0] = h
            else:
                SHRUB_H[0] = h
        except Exception as e:  # noqa: BLE001
            log(f"  note: {key} bounds not read ({e}); assuming the default height")
    log(f"real meshes: {len(REAL)} of {len(MESH_PATHS)} loaded"
        + (f"; palm {PALM_H[0]:.0f} cm, shrub {SHRUB_H[0]:.0f} cm tall at scale 1" if REAL else ""))


def discover_amen_pools():
    """Instance centres of every other job's amenity "water" actors, so spots nearest an existing pool deck
    are tried first. Read-only; if the amenity jobs have not run in this level yet, the list is empty and
    spots fall back to the most interior first."""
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen", "glass", "bulb", "candle")   # material keys that never cast


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A loop builds into its own Batch, merged only if it succeeds."""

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
        """One instance of a real kit mesh (its own size/pivot, scale factors about that pivot)."""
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

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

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


_USED_LABELS = set()


def uniq(label):
    """A label unique in the run (a re-run destroys all plrx_ actors first, so per-run is enough)."""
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


def ride_mark(label, x, y, z):
    """The WurkRide actor for job 290 at a lazy-river entry: found by label too."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Rides")
    try:
        a.set_editor_property("tags", list(a.tags) + [unreal.Name("WurkRide")])
        log(f"  ride mark {P + label} tagged WurkRide at ({x:.0f},{y:.0f},{z:.0f})")
    except Exception as e:  # noqa: BLE001
        log(f"  ride mark {P + label} at ({x:.0f},{y:.0f},{z:.0f}) (tag not set: {e}; find it by label)")
    bump("ride marks")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top) unless named *c."""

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

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """An instance of a real kit mesh at a local spot, turned with the frame."""
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def bar(self, label, mk, lx, ly, zc, length, thick, along="x"):
        """A rail, post or beam from the real chamfered SM_ParkX_Bar steel (100 cm cube, centred)
        when it loads, else a box of the same size. zc is the piece centre; along is "x", "y" or "z"."""
        if length < thick:
            return
        if "bar" in REAL:
            yaw, pitch = {"x": (0.0, 90.0), "y": (90.0, 90.0), "z": (0.0, 0.0)}[along]
            self.mesh(label, MESH_PATHS["bar"], mk, lx, ly, zc, yaw, pitch, 0.0,
                      thick / 100.0, thick / 100.0, length / 100.0)
        elif along == "x":
            self.boxc(label, mk, lx, ly, zc, length, thick, thick)
        elif along == "y":
            self.boxc(label, mk, lx, ly, zc, thick, length, thick)
        else:
            self.boxc(label, mk, lx, ly, zc, thick, thick, length)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more (lx, ly in this frame's coords)."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def at3(self, lx, ly, lz):
        x, y = self.world(lx, ly)
        return x, y, self.oz + lz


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
    """The first spot (cx, cy, yaw, block) where a w x d footprint (turned yaw) and its plinth rim stand on
    ground that varies by no more than slope and nothing is in the way up to h above the base. None (logged)
    if none of the first max_tries spots fits."""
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


def plinth(f, s):
    """A stone plinth from under the lowest ground up to the base, with a 6 cm proud cap course on top.
    The cap top is local z 0.5 in the site frame: the deck everything stands on."""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    f.box("plinth", "plinth", 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -6.0, w, d)
    f.box("plinth_cap", "plinth_cap", 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


def steps_down(f, clear, s, side_y, width, lx=0.0, what="steps"):
    """Steps from the plinth edge at local y = side_y (the -y or +y face) down to the ground in front, when the
    base stands more than 25 cm above it. Treads 34 cm, risers up to 17 cm. More than 24 risers: logged and
    skipped (a flight built here could not meet the ground at a walkable pitch)."""
    sgn = -1.0 if side_y < 0 else 1.0
    edge = sgn * (s["d"] / 2.0 + RIM)
    gz = None
    n = run = 0
    foot = edge + sgn * 120.0
    for _ in range(6):                        # foot of the flight <-> its length, until they agree
        x, y = f.world(lx, foot)
        g = clear.ground(x, y)
        if g is None:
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
        foot = edge + sgn * (run + 17.0)
    drop = s["base"] - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n > 24:
        log(f"  {what}: ground falls {drop:.0f} cm in front, more than 24 risers; not joined, skipped")
        SKIPPED.append(what)
        return 0
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    zlo = gz                                  # lowest ground under the flight: treads and cheeks go down past it
    for k in range(5):
        x, y = f.world(lx, edge + sgn * run * k / 4.0)
        g = clear.ground(x, y)
        if g is not None:
            zlo = min(zlo, g)
    x0, x1, y0, y1 = rect_bounds(*f.world(lx, edge + sgn * (run / 2.0 + 2.0)), width + 40.0, run - 4.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, zlo - 30.0, s["base"], margin=0.0, what=what):
        return 0
    for k in range(n - 1):                    # tread k stands (k + 1) risers below the base; the last one is the ground
        ly = edge + sgn * (34.0 * k + 17.0)
        f.box("step", "plinth_cap", lx, ly, zlo - s["base"] - 30.0, -rise * (k + 1), width, 34.0)
    for sx in (-1.0, 1.0):                    # cheek walls
        f.box("step_cheek", "plinth", lx + sx * (width / 2.0 + 20.0), edge + sgn * run / 2.0, zlo - s["base"] - 30.0,
              8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, zlo - 30.0, s["base"])
    bump("step flights down from plinth")
    return n


def gen_spots(blocks, w, d, kind):
    """Candidate centres (cx, cy, yaw, block) inside each block for a w x d footprint, on a 6 m lattice, keeping
    the footprint and its plinth rim at least INSET inside the block line. The front (+x local) faces the nearest
    block edge. Sorted nearest an existing amenity pool deck first (buckets of 30 m), then most interior, with a
    seeded shuffle breaking ties, so a re-run picks the same spots."""
    rng = random.Random(OP.seed("par_lazy_rivers-" + kind))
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


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def rect_ring(f, label, mk, x0, x1, y0, y1, z0, z1, t):
    """Four walls round a rectangle in frame-local coords: the two along x full length, the two along y inset,
    so corners butt instead of overlapping (no coplanar faces)."""
    f.box(label, mk, (x0 + x1) / 2.0, y0 + t / 2.0, z0, z1, x1 - x0, t)
    f.box(label, mk, (x0 + x1) / 2.0, y1 - t / 2.0, z0, z1, x1 - x0, t)
    f.box(label, mk, x0 + t / 2.0, (y0 + y1) / 2.0, z0, z1, t, (y1 - y0) - 2.0 * t)
    f.box(label, mk, x1 - t / 2.0, (y0 + y1) / 2.0, z0, z1, t, (y1 - y0) - 2.0 * t)


def palm(f, rng, lx, ly, z0, h, uplight=True):
    """A palm: the real SM_ext_palm mesh scaled to h when it loads (consuming the fallback's exact rng draws,
    so layouts stay put), else a slim ringed trunk with a crown of drooping fronds."""
    if "palm" in REAL:
        rng.uniform(-4.0, 4.0)         # the fallback's lean draw (the mesh stands straight)
        la = rng.uniform(0.0, 360.0)   # ...and its lean direction becomes the mesh's turn
        for k in range(10):            # the fallback's per-frond draws, consumed to keep the layout
            rng.uniform(-8.0, 8.0)
            rng.uniform(320.0, 400.0)
            if k % 3 == 0:
                rng.uniform(-5.0, 30.0)
            else:
                rng.uniform(5.0, 30.0)
            rng.uniform(25.0, 40.0)
            rng.uniform(-12.0, 12.0)
        s = h / PALM_H[0]
        f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, z0, yaw=la, sx=s, sy=s, sz=s)
        if uplight:
            f.cyl("palm_uplight", "uplight", lx, ly, z0 - 1.0, z0 + 4.0, 18.0)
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
    for k in range(10):
        a = k * 36.0 + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(320.0, 400.0)
        p = rng.uniform(-5.0, 30.0) if k % 3 == 0 else -rng.uniform(5.0, 30.0)
        p2 = p - rng.uniform(25.0, 40.0)
        l1, l2 = ln * 0.52, ln * 0.52
        rl = rng.uniform(-12.0, 12.0)
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, top + 36.0 + math.sin(math.radians(p)) * l1 / 2.0, l1, 32.0, 2.5,
               yaw=a, pitch=p, roll=rl)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 36.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0, l2, 20.0, 2.5,
               yaw=a, pitch=p2, roll=rl)
    if uplight:
        f.cyl("palm_uplight", "uplight", lx, ly, z0 - 1.0, z0 + 4.0, 18.0)
    bump("palms")


def shrub(f, lx, ly, z0, h=95.0, yaw=0.0):
    """A clipped shrub: the real SM_ext_shrub mesh scaled to h when it loads, else three layered leaf
    ellipsoids (never one smooth ball)."""
    if "shrub" in REAL:
        s = h / SHRUB_H[0]
        f.mesh("shrub", MESH_PATHS["shrub"], None, lx, ly, z0, yaw=yaw, sx=s, sy=s, sz=s)
    else:
        f.ell("shrub", "leaf", lx, ly, z0 + h * 0.42, h * 0.55, h * 0.5, h * 0.45)
        f.ell("shrub", "leaf", lx + h * 0.3, ly + h * 0.18, z0 + h * 0.62, h * 0.36, h * 0.34, h * 0.32)
        f.ell("shrub", "leaf", lx - h * 0.32, ly - h * 0.15, z0 + h * 0.6, h * 0.34, h * 0.36, h * 0.3)
    bump("shrubs")


def planter(f, lx, ly, yaw, length, width, kind="shrub", rng=None, z0=0.0):
    """A stone planter along local x: the real 100 cm SM_Prom_Planter scaled to the bed with its soil
    surface just under the rim when it loads, else a hollow stone box (foot, walled body and lip).
    kind 'palm' grows a palm from its soil, 'shrub' a row of shrubs. z0 raises it onto a deck."""
    pf = f.sub(lx, ly, yaw, z=z0)
    if "planter" in REAL:
        pf.mesh("planter", MESH_PATHS["planter"], "planter", 0.0, 0.0, 27.5,
                sx=length / 100.0, sy=width / 100.0, sz=0.55)     # 55 tall, 0..55 about its base
        pf.box("planter_soil", "soil", 0.0, 0.0, 44.0, 50.0, length - 16.0, width - 16.0)
        soil = 50.0
    else:
        rect_ring(pf, "planter_wall", "planter", -length / 2.0, length / 2.0, -width / 2.0, width / 2.0,
                  -2.0, 42.0, 10.0)
        rect_ring(pf, "planter_lip", "plinth_cap", -length / 2.0 - 5.0, length / 2.0 + 5.0,
                  -width / 2.0 - 5.0, width / 2.0 + 5.0, 42.0, 50.0, 12.0)
        pf.box("planter_soil", "soil", 0.0, 0.0, 34.0, 42.0, length - 16.0, width - 16.0)
        soil = 42.0
    if kind == "palm":
        palm(pf, rng or random.Random(7), 0.0, 0.0, soil, 620.0, uplight=False)
    else:
        n = max(2, int(length / 85.0))
        flowers = ("flower_white", "flower_red", "flower_gold")
        for i in range(n):
            x = -length / 2.0 + 40.0 + (length - 80.0) * i / max(1, n - 1)
            shrub(pf, x, 0.0, soil, h=88.0, yaw=(x * 7.0) % 360.0)
            if i % 2 == 0:      # a flower head at each shrub's south shoulder
                pf.ell("planter_flower", flowers[i % 3], x + 16.0, -width * 0.3, soil + 70.0, 13.0, 11.0, 9.0)
    bump("planters")


def lounger(f, lx, ly, z0, face_yaw, cushion="awning_cream"):
    """A pool lounger 176 long: feet toward +lx of its frame, stepped reclined back at -lx, a towel."""
    lf = f.sub(lx, ly, face_yaw, z=z0)
    for u in (-68.0, 68.0):
        for v in (-24.0, 24.0):
            lf.box("lounger_leg", "black", u, v, 0.0, 30.0, 6.0, 6.0)
    lf.box("lounger_frame", "black", 0.0, 0.0, 30.0, 38.0, 176.0, 64.0)
    lf.box("lounger_pad", cushion, 6.0, 0.0, 38.0, 48.0, 164.0, 58.0)
    lf.box("lounger_back", cushion, -82.0, 0.0, 38.0, 66.0, 14.0, 58.0)     # stepped back, lower step
    lf.box("lounger_back", cushion, -90.0, 0.0, 66.0, 94.0, 14.0, 58.0)     # stepped back, upper step
    lf.box("lounger_towel", "white_panel", 34.0, 0.0, 48.0, 51.0, 100.0, 40.0)
    bump("loungers")


def umbrella(f, lx, ly, z0, mk="umbrella"):
    """A parasol: weighted base, slim pole, cone canopy and a finial ball."""
    f.cyl("umb_base", "black", lx, ly, z0, z0 + 9.0, 26.0)
    f.cyl("umb_pole", "black", lx, ly, z0 + 9.0, z0 + 242.0, 2.5)
    f.cone("umb_canopy", mk, lx, ly, z0 + 242.0, z0 + 296.0, 145.0)
    f.ell("umb_finial", "black", lx, ly, z0 + 300.0, 5.0, 5.0, 5.0)
    bump("umbrellas")


def bench(f, lx, ly, z0, face_yaw):
    """A park bench 180 long facing face_yaw: the real SM_ParkX_SlatSeat/SlatBack composite slats on
    black steel frames, feet on the deck (built slats when the kit is absent)."""
    bf = f.sub(lx, ly, face_yaw + 180.0, z=z0)      # in bf, the sitter faces -x, the back is at +x
    for k in range(3):
        if "slat_seat" in REAL:
            bf.mesh("bench_seat", MESH_PATHS["slat_seat"], "steel", -16.0 + k * 13.0, 0.0, 44.0)
        else:
            bf.box("bench_seat", "steel", -16.0 + k * 13.0, 0.0, 42.0, 46.0, 10.0, 180.0)
    for k in range(2):
        if "slat_back" in REAL:
            bf.mesh("bench_back", MESH_PATHS["slat_back"], "steel", 21.0, 0.0, 62.0 + k * 14.0)
        else:
            bf.box("bench_back", "steel", 21.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-78.0, 78.0):
        bf.box("bench_leg", "black", -14.0, sy, 0.0, 42.0, 7.0, 7.0)
        bf.box("bench_post", "black", 28.0, sy, 0.0, 82.0, 7.0, 7.0)     # behind the back slats
        bf.box("bench_rail", "black", 0.0, sy, 38.0, 44.0, 52.0, 6.0)
    bump("benches")


def cafe_set(f, lx, ly, z0, chairs=2):
    """A round cafe table with cups and a candle, chairs facing it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 37.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for dx, dy in ((14.0, -11.0), (-15.0, 10.0)):
        f.cyl("cafe_saucer", "table_top", lx + dx, ly + dy, z0 + 75.0, z0 + 76.0, 6.5)
        f.cyl("cafe_cup", "white_panel", lx + dx, ly + dy, z0 + 76.0, z0 + 81.0, 4.0)
    f.cyl("cafe_candle", "candle", lx + 8.0, ly + 14.0, z0 + 75.0, z0 + 83.0, 3.2)
    for k in range(chairs):
        a = k * 360.0 / max(1, chairs) + 35.0
        cx, cy = rel(lx, ly, a, 64.0, 0.0)
        cf = f.sub(cx, cy, a + 180.0, z=z0)          # each chair faces the table centre
        cf.box("cafe_chair_seat", "black", 0.0, 0.0, 0.0, 44.0, 42.0, 42.0)
        cf.box("cafe_chair_back", "black", -20.0, 0.0, 44.0, 86.0, 3.0, 40.0)
        for dx, dy in ((-17.0, -17.0), (-17.0, 17.0), (17.0, -17.0), (17.0, 17.0)):
            cf.box("cafe_chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    bump("cafe sets")


def side_table(f, lx, ly, z0):
    f.cyl("side_top", "table_top", lx, ly, z0 + 52.0, z0 + 56.0, 30.0)
    f.cyl("side_stem", "black", lx, ly, z0 + 3.0, z0 + 52.0, 3.0)
    f.cyl("side_foot", "black", lx, ly, z0, z0 + 4.0, 20.0)
    f.cyl("side_glass", "bottle_clear", lx + 9.0, ly - 6.0, z0 + 56.0, z0 + 68.0, 3.5)
    bump("side tables")


def lifeguard(f, lx, ly, z0, face_yaw):
    """A lifeguard stand facing face_yaw: splayed white legs, a shaded high seat, a red rescue board."""
    gf = f.sub(lx, ly, face_yaw, z=z0)
    for sx, sy in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):
        gf.box("guard_leg", "white_panel", sx * 62.0, sy * 48.0, 0.0, 258.0, 11.0, 11.0)
    gf.box("guard_floor", "white_panel", 0.0, 0.0, 258.0, 270.0, 210.0, 160.0)
    gf.box("guard_back", "white_panel", -100.0, 0.0, 270.0, 412.0, 11.0, 160.0)
    gf.box("guard_seat", "awning_navy", -58.0, 0.0, 296.0, 312.0, 58.0, 118.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            gf.box("guard_roof_post", "white_panel", sx * 108.0, sy * 72.0, 270.0, 414.0, 8.0, 8.0)
    gf.box("guard_roof", "awning_cream", 0.0, 0.0, 414.0, 426.0, 256.0, 204.0)
    gf.box("guard_board", "awning_red", 58.0, -38.0, 120.0, 240.0, 7.0, 44.0)
    bump("lifeguard stands")


def bottles(bf, rng, lx, ly, z0, length, n=7):
    """A row of bottles on a back-bar shelf, along local y: the CEO kit bottle meshes when they
    load, else built cylinders with lit-look materials."""
    mks = ("bottle_amber", "bottle_green", "bottle_clear")
    for i in range(n):
        y = -length / 2.0 + length * (i + 0.5) / n
        if all(k in REAL for k in BOTTLE_KITS):
            bf.mesh("bottle", MESH_PATHS[BOTTLE_KITS[i % 3]], None, lx, ly + y, z0)
        else:
            bf.cyl("bottle", rng.choice(mks), lx, ly + y, z0, z0 + rng.uniform(24.0, 32.0), 3.2)
    bump("bottles")


def swim_up_bar(f, rng, lx, ly, z0, yaw, width, name):
    """A swim-up bar across the island's inner wall: stone counter, pale top overhanging the water side,
    a back-bar shelf with bottles on the island side, stools standing in the water, pendant globes on a beam.
    z0 is the island deck top (10 over the plinth deck); the water surface WL sits 58 above z0."""
    bf = f.sub(lx, ly, yaw, z=z0)
    bf.box("bar_body", "stone_cream", 0.0, 0.0, -10.0, 96.0, 92.0, width)
    bf.box("bar_top", "table_top", 6.0, 0.0, 96.0, 104.0, 122.0, width + 24.0)
    bf.box("bar_plinth", "black", -2.0, 0.0, -10.0, 2.0, 80.0, width - 8.0)
    bf.box("bar_shelf", "dark_metal", -72.0, 0.0, 52.0, 60.0, 28.0, width - 60.0)
    bottles(bf, rng, -72.0, 0.0, 60.0, width - 90.0, n=max(4, int(width // 150.0)))
    bf.text("bar_name", name, 50.0, 0.0, 84.0, 24.0, (255, 238, 205))   # 4 cm in front of the counter face
    # brass foot rail on the water side, above the stools: the real chamfered SM_ParkX_Bar steel
    bf.bar("bar_footrail", "brass", 62.0, 0.0, 32.0, width - 40.0, 5.0, along="y")
    # real wine and rocks glasses at the counter's water edge (addition at the bar's own spot)
    if all(k in REAL for k in GLASS_KITS):
        for i, u in enumerate((-width * 0.3, 0.0, width * 0.3)):
            bf.mesh("bar_glass", MESH_PATHS[GLASS_KITS[i % 2]], None, 40.0, u, 104.0)
        bump("counter glasses")
    for i in range(max(2, int(width // 150.0))):
        u = -width / 2.0 + width * (i + 0.5) / max(2, int(width // 150.0))
        if "stool" in REAL:   # the real kit stool stands on the channel bed (top at local z 2), facing the counter
            bf.mesh("bar_stool", MESH_PATHS["stool"], None, 132.0, u, 2.0, yaw=180.0)
        else:                 # built stool: foot disc on the bed top, stem and seat above the water
            bf.cyl("bar_stool_seat", "dark_metal", 132.0, u, 74.0, 84.0, 22.0)
            bf.cyl("bar_stool_stem", "steel", 132.0, u, 8.0, 74.0, 3.0)
            bf.cyl("bar_stool_foot", "dark_metal", 132.0, u, 2.0, 8.0, 16.0)    # foot disc on the channel bed
    for sgn in (-1.0, 1.0):                       # posts on the island side carry the pendant beam
        bf.bar("bar_post", "dark_metal", -70.0, sgn * (width / 2.0 - 16.0), 121.0, 262.0, 13.0, along="z")
    bf.bar("bar_beam", "dark_metal", -70.0, 0.0, 258.0, width - 20.0, 13.0, along="y")
    for i in range(3):
        u = -width / 3.0 + i * width / 3.0
        bf.cyl("bar_pendant_rod", "black", -70.0, u, 140.0, 252.0, 2.0)
        bf.ell("bar_pendant", "bulb", -70.0, u, 128.0, 10.0, 10.0, 12.0)
        bf.ell("bar_pendant_glass", "glass", -70.0, u, 128.0, 12.5, 12.5, 14.5)   # lit glass globe over the core
    bf.light("bar_light", 20.0, 0.0, 200.0, 320.0, 850.0)
    bump("swim-up bars")


def fire_pit(f, lx, ly, z0):
    """A stone fire-pit bowl with glowing coals and three round stools facing it (the real kit
    stools when they load, else built stools)."""
    for k in range(10):
        a = k * 36.0
        cx, cy = rel(lx, ly, a, 56.0, 0.0)
        f.boxc("pit_stone", "plinth", cx, cy, z0 + 18.0, 64.0, 16.0, 36.0, yaw=a + 90.0)
    f.cyl("pit_bowl", "black", lx, ly, z0 + 2.0, z0 + 14.0, 46.0)
    f.cyl("pit_coals", "glow", lx, ly, z0 + 14.0, z0 + 22.0, 38.0)
    for k in range(3):
        a = k * 120.0 + 40.0
        cx, cy = rel(lx, ly, a, 118.0, 0.0)
        if "stool" in REAL:   # the kit stool faces +x: turned to face the pit
            sf = f.sub(cx, cy, a + 180.0, z=z0)
            sf.mesh("pit_stool", MESH_PATHS["stool"], None, 0.0, 0.0, 0.0)
        else:
            f.cyl("pit_stool_seat", "dark_metal", cx, cy, z0 + 62.0, z0 + 70.0, 26.0)
            f.cyl("pit_stool_stem", "black", cx, cy, z0 + 4.0, z0 + 62.0, 4.0)
            f.cyl("pit_stool_foot", "black", cx, cy, z0, z0 + 4.0, 18.0)
    f.light("pit_light", lx, ly, z0 + 110.0, 260.0, 700.0, rgb=(255, 190, 120))
    bump("fire pits")


def pergola(f, lx, ly, z0, yaw, w, d):
    """A black-metal pergola: four posts, side beams and top slats; posts and beams are the real
    chamfered SM_ParkX_Bar steel when it loads, else boxes."""
    pf = f.sub(lx, ly, yaw, z=z0)
    for sx, sy in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):
        pf.bar("perg_post", "black", sx * (w / 2.0 - 8.0), sy * (d / 2.0 - 8.0), 125.0, 250.0, 14.0, along="z")
    for sy in (-1.0, 1.0):
        pf.bar("perg_beam", "black", 0.0, sy * (d / 2.0 - 8.0), 256.0, w + 24.0, 12.0, along="x")
    n = max(3, int(w // 130.0))
    for i in range(n):
        x = -w / 2.0 + w * (i + 0.5) / n
        pf.box("perg_slat", "awning_cream", x, 0.0, 262.0, 268.0, 16.0, d + 20.0)
    bump("pergolas")


def floating_tube(f, lx, ly, zc, mk, yaw0=0.0):
    """An inflatable tube: ten squashed spheres round a ring, sunk so its belly sits in the water."""
    for k in range(10):
        a = yaw0 + k * 36.0 + 18.0
        cx, cy = rel(lx, ly, a, 60.0, 0.0)
        f.ell("tube", mk, cx, cy, zc, 36.0, 34.0, 22.0, yaw=a)
    bump("floating tubes")


def festoon(b, p0, p1, sag=55.0, step=270.0):
    """A sagging festoon wire with warm bulbs between two world points (hangs above head height)."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        hl = math.hypot(c[0] - a[0], c[1] - a[1])
        if hl < 0.5:
            continue
        b.box("festoon_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, c[2] - a[2]), 1.4, 1.4, math.degrees(math.atan2(c[1] - a[1], c[0] - a[0])),
              -math.degrees(math.atan2(c[2] - a[2], hl)), 0.0)
    for p in pts[1:-1]:
        b.cyl("festoon_drop", "black", p[0], p[1], p[2] - 6.0, 6.0, 1.6)
        b.ell("festoon_bulb", "bulb", p[0], p[1], p[2] - 10.0, 4.2, 4.2, 5.8, yaw=0.0)
    bump("festoon spans")


def entrance_sign(f, name, lx, ly, yaw):
    """A lit entrance name sign on two stone posts: dark board with a brass edge, lettering on both faces
    just in front of each face (never inside the board)."""
    sf = f.sub(lx, ly, yaw)
    size = 30.0
    width = min(1150.0, max(430.0, len(name) * size * 0.74 + 110.0))
    for sgn in (-1.0, 1.0):
        sf.box("sign_post", "stone_white", 0.0, sgn * (width / 2.0 - 18.0), 0.0, 215.0, 17.0, 17.0)
    for sgn in (-1.0, 1.0):
        sf.box("sign_board", "dark_metal", sgn * 7.0, 0.0, 128.0, 212.0, 7.0, width)
        sf.box("sign_edge", "brass", sgn * 12.0, 0.0, 204.0, 212.0, 3.0, width)
        sf.text("sign_text", name, sgn * 16.0, 0.0, 170.0, size, (255, 238, 205),
                yaw=0.0 if sgn > 0 else 180.0)
    bump("entrance signs")


def lantern_post(f, lx, ly, z0):
    """A path lantern: the Bay's real SM_LampX_* cast parts (anchor plate, cast flare, tapered pole,
    collar, cap) under a lit glass globe with a warm bulb core; the old built globe post when the
    kit is absent. Overall top about z0+203, as before."""
    if all(k in REAL for k in LAMP_PARTS):
        f.mesh("lantern_base", MESH_PATHS["lamp_base"], "black", lx, ly, z0)
        f.mesh("lantern_foot", MESH_PATHS["lamp_foot"], "black", lx, ly, z0 + 16.0)
        f.mesh("lantern_pole", MESH_PATHS["lamp_pole"], "black", lx, ly, z0 + 10.0, sz=140.0 / 800.0)
        f.mesh("lantern_collar", MESH_PATHS["lamp_collar"], "black", lx, ly, z0 + 150.0)
        f.ell("lantern_glass", "glass", lx, ly, z0 + 182.0, 11.0, 11.0, 13.0)
        f.ell("lantern_core", "bulb", lx, ly, z0 + 182.0, 5.5, 5.5, 7.0)
        f.mesh("lantern_cap", MESH_PATHS["lamp_cap"], "black", lx, ly, z0 + 196.0)
        bump("lanterns")
        return
    f.cyl("lantern_base", "black", lx, ly, z0, z0 + 6.0, 14.0)
    f.cyl("lantern_pole", "black", lx, ly, z0 + 6.0, z0 + 168.0, 3.0)
    f.ell("lantern_globe", "bulb", lx, ly, z0 + 178.0, 11.0, 11.0, 12.0)
    f.cone("lantern_cap", "black", lx, ly, z0 + 186.0, z0 + 200.0, 17.0)
    bump("lanterns")


# ------------------------------------------------------------------ the lazy river loop
def loop_points(w, d, phase, n=64):
    """Centreline points (lx, ly) of the winding loop: an ellipse modulated by three broad lobes, so the
    channel bulges and narrows round the island instead of running as a perfect oval. Base semi-axes keep
    the outer coping at least 260 cm inside the footprint at the worst bulge."""
    rx = w / 2.0 - 850.0
    ry = d / 2.0 - 850.0
    pts = []
    for i in range(n):
        t = 2.0 * math.pi * i / n
        s = 1.0 + 0.06 * math.sin(3.0 * t + phase) + 0.03 * math.sin(6.0 * t + 2.0 * phase)
        pts.append((rx * math.cos(t) * s, ry * math.sin(t) * s))
    return pts


def loop_at(pts, theta_deg):
    """(lx, ly, outward yaw degrees) at the centreline point nearest theta_deg (0 = +x, 90 = +y)."""
    n = len(pts)
    i = int(round((theta_deg % 360.0) / 360.0 * n)) % n
    x, y = pts[i]
    return x, y, math.degrees(math.atan2(y, x))


def build_loop(b, clear, s, rng, name, ride_n):
    """One lazy-river loop on its own plinth: winding channel round a pool-deck island with a swim-up bar,
    two bridges, floating tubes, deck furniture, festoon lights and a name sign. Records its centreline."""
    f = site_frame(b, s)
    w, d = s["w"], s["d"]
    plinth(f, s)
    phase = rng.uniform(0.0, 6.28)
    pts = loop_points(w, d, phase)
    nseg = len(pts)
    # channel: bed, open water, inner and outer stone walls, coping sunk into both wall tops. The outer
    # wall and coping are left out over the two segments at the south point, where the entry steps cross.
    for i in range(nseg):
        ax, ay = pts[i]
        bx, by = pts[(i + 1) % nseg]
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        yaw = math.degrees(math.atan2(by - ay, bx - ax))
        seg = math.hypot(bx - ax, by - ay) + 16.0   # 8 cm past each joint: joints closed, minimal overlap
        ang = math.degrees(math.atan2(my, mx)) % 360.0
        entry_seg = abs((ang - 270.0 + 180.0) % 360.0 - 180.0) < 7.0
        f.boxc("river_bed", "basin_floor", mx, my, 6.0, seg, CHAN + 2 * WALL, 12.0, yaw=yaw)
        f.boxc("river_water", "pool_water", mx, my, (12.0 + WL) / 2.0, seg, CHAN, WL - 12.0, yaw=yaw)
        nx, ny = -(by - ay), (bx - ax)
        nl = math.hypot(nx, ny) or 1.0
        nx, ny = nx / nl, ny / nl
        if nx * mx + ny * my < 0:
            nx, ny = -nx, -ny                     # outward, away from the island
        for sgn in (-1.0, 1.0):
            if sgn > 0 and entry_seg:
                continue                          # the entry steps cross the outer wall here
            off = CHAN / 2.0 + WALL / 2.0
            f.boxc("river_wall", "basin_wall", mx + nx * sgn * off, my + ny * sgn * off,
                   WALL_H / 2.0, seg, WALL, WALL_H, yaw=yaw)
            coff = CHAN / 2.0 + WALL + 22.0
            f.boxc("river_coping", "coping", mx + nx * sgn * coff, my + ny * sgn * coff,
                   WALL_H + 3.0, seg, 92.0, 6.0, yaw=yaw)
    bump("channel segments", nseg)
    # entry steps at the south point (theta 270): up from the outer deck to the wall top, then down into
    # the water. Frame +lx points outward (away from the island), so steps descend as lx grows outside.
    ex, ey, eyaw = loop_at(pts, 270.0)
    ef = f.sub(ex, ey, yaw=eyaw)
    # outside steps butt the outer wall face (radial CHAN/2 + WALL) and each other, descending outward
    for off, top in ((CHAN / 2.0 + WALL + 22.0, 86.0), (CHAN / 2.0 + WALL + 66.0, 58.0),
                     (CHAN / 2.0 + WALL + 110.0, 30.0)):
        ef.box("entry_step", "plinth_cap", off, 0.0, 0.5, top, 44.0, 250.0)
    # inside steps butt the wall's inner face (radial CHAN/2), descending into the water
    for off, top in ((CHAN / 2.0 - 22.0, 62.0), (CHAN / 2.0 - 66.0, 40.0)):
        ef.box("entry_step_dn", "basin_floor", off, 0.0, 12.0, top, 44.0, 250.0)
    for sgn in (-1.0, 1.0):                       # handrail posts flanking the entry, up over the wall
        ef.bar("entry_rail_post", "steel", CHAN / 2.0 + WALL + 110.0, sgn * 132.0, 74.0, 88.0, 5.0, along="z")
        ef.bar("entry_rail_post", "steel", CHAN / 2.0 + WALL + 22.0, sgn * 132.0, 130.0, 88.0, 5.0, along="z")
        ef.bar("entry_rail_post", "steel", CHAN / 2.0 - 22.0, sgn * 132.0, 106.0, 88.0, 5.0, along="z")
    bump("entry steps")
    # the pool-deck island: a paver deck inside the inner wall, kept to the rectangle inscribed in the
    # loop's narrowest inner edge so its corners never reach the water
    rx0, ry0 = w / 2.0 - 850.0, d / 2.0 - 850.0
    ihx = 0.68 * (rx0 * 0.91 - CHAN / 2.0 - WALL)
    ihy = 0.68 * (ry0 * 0.91 - CHAN / 2.0 - WALL)
    f.box("island_deck", "deck", 0.0, 0.0, 0.5, 10.0, 2 * ihx, 2 * ihy)
    # swim-up bar on the island's north edge, counter across the inner wall line at theta 90
    bx, by, byaw = loop_at(pts, 90.0)
    bar_w = min(1150.0, max(700.0, 2 * ihy))
    swim_up_bar(f, rng, bx, by - (CHAN / 2.0 + WALL / 2.0), 10.0, byaw, bar_w, "DRIFT BAR")
    # the island is a long deck (~16 x 7 m at the largest size), so its pieces run along it in a row:
    # pergola lounge at the west end, fire pit east of centre, one palm planter at the north-east corner
    # and a shrub bed along the east edge, each clear of the next at every size
    perg_x, perg_w = -ihx * 0.52, min(640.0, ihx * 0.78)
    perg_d = min(430.0, ihy * 1.2)
    pergola(f, perg_x, 0.0, 10.0, 0.0, perg_w, perg_d)
    lounger(f, perg_x, -perg_d * 0.24, 10.0, 0.0, rng.choice(CUSHIONS))
    lounger(f, perg_x, perg_d * 0.24, 10.0, 0.0, "awning_teal")
    side_table(f, perg_x + perg_w / 2.0 - 90.0, 0.0, 10.0)
    fire_pit(f, ihx * 0.34, -ihy * 0.28, 10.0)
    palm_planter = min(300.0, ihx * 0.34, ihy * 0.72)
    planter(f, ihx * 0.6, ihy * 0.42, 0.0, palm_planter, palm_planter, kind="palm", rng=rng, z0=10.0)
    planter(f, ihx - 62.0, -ihy * 0.15, 90.0, min(480.0, ihy * 1.25), 100.0, kind="shrub", z0=10.0)
    # two footbridges over the channel, decks butted to their end steps, glass rails both sides
    for th in (35.0, 215.0):
        px, py, pyaw = loop_at(pts, th)
        bf = f.sub(px, py, yaw=pyaw)
        deck_top = WALL_H + 24.0
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                bf.box("bridge_post", "stone_cream", sx * (CHAN / 2.0 + 190.0), sy * 105.0, 0.5, WALL_H + 14.0, 30.0, 30.0)
        bf.box("bridge_deck", "table_top", 0.0, 0.0, WALL_H + 14.0, deck_top, CHAN + 560.0, 260.0)
        for sy in (-1.0, 1.0):
            ly_r = sy * 124.0
            bf.box("bridge_glass", "glass", 0.0, ly_r, deck_top, deck_top + 78.0, CHAN + 420.0, 3.0)
            bf.bar("bridge_rail_top", "steel", 0.0, ly_r, deck_top + 81.0, CHAN + 460.0, 7.0, along="x")
            for k in range(5):
                lx_r = -(CHAN / 2.0 + 190.0) + (CHAN + 380.0) * k / 4.0
                bf.bar("bridge_rail_post", "steel", lx_r, ly_r, deck_top + 42.0, 84.0, 6.0, along="z")
        for sx in (-1.0, 1.0):                    # steps descend outward from each deck end, butted to it
            end = CHAN / 2.0 + 280.0
            for k, top in enumerate((86.0, 58.0, 30.0)):
                bf.box("bridge_step", "plinth_cap", sx * (end + 22.0 + 44.0 * k), 0.0, 0.5, top, 44.0, 220.0)
        bump("footbridges")
    # floating tubes on the water, clear of the bridges, the bar stools and the entry
    for j, th in enumerate((8.0, 125.0, 168.0, 305.0, 332.0)):
        tx, ty, _tyaw = loop_at(pts, th)
        floating_tube(f, tx, ty, WL + 4.0, TUBES[j % len(TUBES)], yaw0=th)
    # a stack of tubes by the entry steps on the outer deck, clear of the steps and the coping
    stack_mks = ("tube_coral", "tube_teal")
    for k in range(2):
        floating_tube(f, ex + 430.0, ey - 530.0, 0.5 + 24.0 + k * 38.0, stack_mks[k], yaw0=20.0 * k)
    # outer-deck loungers facing the water, an umbrella beside one, a cafe set and bench on the west
    # deck, and the lifeguard stand watching the east straight
    for j, th in enumerate((150.0, 330.0)):
        lx2, ly2, nyaw = loop_at(pts, th)
        ox, oy = rel(lx2, ly2, nyaw, CHAN / 2.0 + WALL + 190.0, 0.0)
        face = nyaw + 180.0                       # feet toward the channel, back to the outer deck
        lounger(f, ox, oy, 0.5, face, CUSHIONS[j % len(CUSHIONS)])
        tx2, ty2 = rel(ox, oy, nyaw + 90.0, 0.0, 185.0)
        if j == 0:
            umbrella(f, tx2, ty2, 0.5, "umbrella")
    cx2, cy2, cyaw = loop_at(pts, 168.0)   # clear of the west festoon pole at the deck midpoint
    cafe_set(f, *rel(cx2, cy2, cyaw, CHAN / 2.0 + WALL + 230.0, 0.0), 0.5, chairs=2)
    bx2, by2, byaw2 = loop_at(pts, 222.0)
    bench(f, *rel(bx2, by2, byaw2, CHAN / 2.0 + WALL + 230.0, 0.0), 0.5, byaw2 + 180.0)
    gx, gy, gyaw = loop_at(pts, 12.0)
    lifeguard(f, *rel(gx, gy, gyaw, CHAN / 2.0 + WALL + 280.0, 0.0), 0.5, gyaw + 180.0)
    # lanterns round the outer deck and on the island, corner planters with palms
    for th in (65.0, 125.0, 195.0, 305.0):
        lx3, ly3, nyaw3 = loop_at(pts, th)
        ox, oy = rel(lx3, ly3, nyaw3, CHAN / 2.0 + WALL + 130.0, 0.0)
        lantern_post(f, ox, oy, 0.5)
    lantern_post(f, ihx * 0.02, -ihy * 0.62, 10.0)
    lantern_post(f, -ihx * 0.3, ihy * 0.74, 10.0)
    for sx, sy in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):
        planter(f, sx * (w / 2.0 - 480.0), sy * (d / 2.0 - 480.0), 0.0, 520.0, 520.0, kind="palm", rng=rng)
    # festoon poles at the four edge midpoints of the outer deck (clear of the corner planters and the
    # channel), wires forming a diamond over the loop: they pass over the water and clear every palm crown
    tops = []
    for px2, py2 in ((w / 2.0 - 300.0, 0.0), (0.0, d / 2.0 - 300.0), (-(w / 2.0 - 300.0), 0.0), (0.0, -(d / 2.0 - 300.0))):
        if "lamp_base" in REAL and "lamp_pole" in REAL:
            f.mesh("festoon_pole_base", MESH_PATHS["lamp_base"], "black", px2, py2, 0.5)
            f.mesh("festoon_pole", MESH_PATHS["lamp_pole"], "black", px2, py2, 10.0, sz=370.0 / 800.0)
        else:
            f.cyl("festoon_pole_base", "black", px2, py2, 0.5, 6.0, 13.0)
            f.cyl("festoon_pole", "black", px2, py2, 6.0, 380.0, 4.5)
        tops.append(f.at3(px2, py2, 380.0))
        bump("festoon poles")
    for i in range(4):
        festoon(b, tops[i], tops[(i + 1) % 4])
    # entrance sign on the south deck east of the entry steps, facing out over the plinth edge; steps
    # down to the ground beside the entry
    entrance_sign(f, name.upper(), w / 2.0 - 1500.0, -(d / 2.0 - 320.0), -90.0)
    steps_down(f, clear, s, -1.0, 420.0, lx=650.0, what=f"{name} plinth steps")
    f.light("loop_light", 0.0, 0.0, 430.0, 500.0, 1500.0, rgb=(190, 225, 255))
    # ride centreline for job 290: the full loop at float height, starting and ending at the entry steps
    world = [f.world(px, py) + (f.oz + WL,) for (px, py) in pts]
    entry = f.world(ex, ey) + (f.oz + WL,)
    loop = [entry] + world + [entry]
    RIDES.append((f"ride_{ride_n}", {"job": "par_lazy_rivers", "ride": f"{P}ride_{ride_n}",
                                    "kind": "lazy_river", "width": CHAN,
                                    "points": [[round(v, 1) for v in p] for p in loop],
                                    "top": [round(v, 1) for v in entry],
                                    "exit": [round(v, 1) for v in entry]}))
    ride_mark(f"ride_{ride_n}", entry[0], entry[1], entry[2] + 120.0)
    bump("lazy river loops")
    log(f"  lazy river '{name}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f} "
        f"({w / 100:.0f} x {d / 100:.0f} m)")


# ------------------------------------------------------------------ run
def build_place(b, clear, blocks, names, kind, ride_n):
    """Find and build one lazy-river loop in this district into batch b (its own Batch first, merged on
    success). Sizes fall back in steps; every failed search is logged by find_site."""
    sizes = [(4800.0, 3400.0), (4400.0, 3200.0), (4000.0, 2900.0)]
    for (w, d) in sizes:
        spots = gen_spots(blocks, w, d, kind)
        s = find_site(clear, spots, w, d, CHECK_H, f"lazy river {kind} {w / 100:.0f} x {d / 100:.0f} m", 300.0, 220)
        if s is None:
            continue
        local = Batch()
        rng = random.Random(OP.seed(f"par_lazy_rivers-{s['block']}-{s['cx']:.0f}-{s['cy']:.0f}"))
        nm = names.pop() if names else "The Meander"
        rides_before = len(RIDES)
        try:
            build_loop(local, clear, s, rng, nm, ride_n)
            claim_site(clear, s)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED lazy river '{nm}' on {s['block']}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"lazy river {kind} '{nm}' (error)")
            del RIDES[rides_before:]   # drop any ride entry from the failed builder
            clear.claim(*rect_bounds(s["cx"], s["cy"], s["w"] + 2 * RIM, s["d"] + 2 * RIM, s["yaw"]),
                        s["mn"] - PLINTH_BELOW, s["base"] + s["h"])
            return False
        b.merge(local)
        return True
    SKIPPED.append(f"lazy river {kind} (no clear spot)")
    return False


def write_rides():
    """Write the ride centrelines for job 290 (the one data file this section asks for)."""
    if not RIDES:
        log("rides: none built, no json written")
        return
    os.makedirs(RIDES_DIR, exist_ok=True)
    for label, js in RIDES:
        path = os.path.join(RIDES_DIR, label.replace("ride_", P + "ride_") + ".json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(js, fh, indent=1)
        log(f"ride json: {path} ({js['kind']}, {len(js['points'])} points, width {js['width']})")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    load_meshes()               # likewise: a missing kit mesh only loses its upgrade (built fallback), never the build
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    clear = CC.Clearance(own_prefix=P, log=log)
    discover_amen_pools()
    batch = Batch()
    ride_n = 0
    for (kind, names) in DISTRICTS:
        blocks = DP.theme_blocks(kind)
        log(f"district {kind}: blocks {', '.join(blocks)}")
        pool_names = list(names)
        random.Random(OP.seed("par_lazy_rivers-names-" + kind)).shuffle(pool_names)
        try:
            ok = build_place(batch, clear, blocks, pool_names, kind, ride_n)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED searching for a lazy river in {kind}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"lazy river {kind} (search error)")
            ok = False
        if not ok:
            log(f"no lazy river built in {kind} this round (see skip lines above)")
        else:
            ride_n += 1
    batch.flush()
    try:
        write_rides()
    except Exception as e:  # noqa: BLE001
        log(f"FAILED writing ride json: {e}\n{traceback.format_exc()[-1500:]}")
        SKIPPED.append("ride json (error)")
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


# ======================================================================================
# use_existing_rides (SWARM.md job 1194): finish this script's rides to the
# "Everything works" contract (SWARM.md rows 1162-1196).
#
# The build above is unchanged and keeps every WurkRide marker it always made. This last
# step gives each ride the contract's tags so the ride system can run it: `ride:<id>` on
# every ride actor, a typed WurkRideStation where riders start and finish, WurkRideCar
# cars, and a WurkRidePoint chain every 2-5 m along the centreline this script wrote to
# Content/Rides (<prefix>trk_<ride>_<0000>, tag `i:<n>`, banked on the curves). Row 1194
# has no prefix of its own, so the new actors keep this script's own prefix and live in
# City/Attractions/Use/Rides. Nothing is moved, hidden or deleted.
# ======================================================================================

def _urf_ride_contract():
    """Tag this script's rides to the contract, reading the Rides json this run wrote."""
    import json
    import math
    import re

    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    use_folder = "City/Attractions/Use/Rides"
    rdir = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides")) if HERE else None
    stem = P.rstrip("_")

    def _clean(p):
        try:
            if p is None or len(p) < 3:
                return None
            return [float(p[0]), float(p[1]), float(p[2])]
        except Exception:  # noqa: BLE001
            return None

    def _ride_points(js):
        pts = []
        for p in js.get("points") or []:
            v = _clean(p)
            if v is not None:
                pts.append(v)
        if len(pts) < 2:
            pts = [v for v in (_clean(js.get("top")), _clean(js.get("exit"))) if v is not None]
        return pts

    def _merge(a, extra):
        try:
            cur = [str(t) for t in a.tags]
        except Exception:  # noqa: BLE001
            cur = []
        tags = cur + [t for t in extra if t not in cur]
        try:
            a.set_editor_property("tags", [unreal.Name(t) for t in tags])
        except Exception as ex:  # noqa: BLE001
            log("  contract: tags not set on %s (%s)" % (a.get_actor_label(), ex))

    # the Rides json files this script wrote (its own prefix only)
    data = []
    if rdir and os.path.isdir(rdir):
        for fn in sorted(os.listdir(rdir)):
            if not (fn.endswith(".json") and fn.startswith(stem)):
                continue
            try:
                with open(os.path.join(rdir, fn), encoding="utf-8") as fh:
                    js = json.load(fh)
            except Exception as ex:  # noqa: BLE001
                log("  contract: %s not readable (%s)" % (fn, ex))
                continue
            if isinstance(js, dict):
                data.append((fn[:-5], js))

    # one ride per WurkRide marker in the level, its json matched by the ride number
    marks = []
    for a in eas.get_all_level_actors():
        lab = a.get_actor_label()
        if not lab.startswith(P):
            continue
        suf = lab[len(P):]
        try:
            tags = [str(t) for t in a.tags]
        except Exception:  # noqa: BLE001
            tags = []
        if "WurkRide" in tags or re.match(r"^ride_\d+$", suf):
            marks.append((suf, a))
    rides, used = [], set()
    for suf, a in marks:
        num = suf.rsplit("_", 1)[-1]
        pick = None
        for jn, js in data:
            if jn not in used and jn.rsplit("_", 1)[-1] == num:
                pick = (jn, js)
                break
        if pick:
            used.add(pick[0])
        rides.append((suf, a, pick[1] if pick else None))
    for jn, js in data:
        if jn not in used:
            rides.append(("ride_" + jn.rsplit("_", 1)[-1], None, js))

    seen = set()
    n_ride = n_act = 0
    for ref, mark, js in rides:
        ref = re.sub(r"[^A-Za-z0-9_]", "_", ref)
        while ref in seen:
            ref += "_b"
        seen.add(ref)
        ride_id = "ride:" + P + ref
        kind = str((js or {}).get("kind") or (js or {}).get("type") or "").lower()
        rtype = "cable" if ("zip" in kind or "gondola" in kind or "cable" in kind) else "track"
        nm = str((js or {}).get("name") or "").lower()
        slide = (js is not None and rtype == "track" and kind not in (
            "lazy_river", "lazy_canal", "lazy_river_bars", "moat_apartments", "kayak",
            "standing_wave", "climb")
            and not any(w in nm for w in ("lazy", "river", "canal", "moat", "kayak", "wave")))
        if mark is not None:
            _merge(mark, ["WurkRide", ride_id])
        pts = _ride_points(js) if js else []
        top = pts[0] if pts else None
        if top is None and mark is not None:
            try:
                loc = mark.get_actor_location()
                top = [loc.x, loc.y, loc.z]
            except Exception:  # noqa: BLE001
                top = None
        if top is not None:
            # the station: a box where you press E to ride and get off, typed
            try:
                st = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(top[0], top[1], top[2]))
                st.set_actor_label(P + "ride_station_" + ref)
                st.set_folder_path(use_folder)
                tags = ["WurkRideStation", "type:" + rtype, ride_id]
                if slide:
                    tags.append("slide")
                _merge(st, tags)
                n_act += 1
            except Exception as ex:  # noqa: BLE001
                log("  contract: station not made for %s (%s)" % (ref, ex))
            if rtype == "cable" and len(pts) >= 2:
                try:
                    st2 = eas.spawn_actor_from_class(unreal.Actor,
                                                     unreal.Vector(pts[-1][0], pts[-1][1], pts[-1][2]))
                    st2.set_actor_label(P + "ride_station_" + ref + "_end")
                    st2.set_folder_path(use_folder)
                    _merge(st2, ["WurkRideStation", "type:cable", ride_id])
                    n_act += 1
                except Exception as ex:  # noqa: BLE001
                    log("  contract: end station not made for %s (%s)" % (ref, ex))
            # the cars
            try:
                car = eas.spawn_actor_from_class(unreal.Actor,
                                                 unreal.Vector(top[0], top[1], top[2] + 30.0))
                car.set_actor_label(P + "ride_car_" + ref + "_1")
                car.set_folder_path(use_folder)
                _merge(car, ["WurkRideCar", "car:1", "seat:0", ride_id])
                n_act += 1
            except Exception as ex:  # noqa: BLE001
                log("  contract: car not made for %s (%s)" % (ref, ex))
        # the path: a WurkRidePoint every 2-5 m, closer than 5 m everywhere
        if len(pts) >= 2:
            step = 350.0
            path = [pts[0]]
            since = 0.0
            for a_, b_ in zip(pts, pts[1:]):
                seg = math.sqrt(sum((b_[k] - a_[k]) ** 2 for k in range(3)))
                if seg < 1e-6:
                    continue
                travelled = 0.0
                while since + (seg - travelled) >= step:
                    need = step - since
                    travelled += need
                    f = travelled / seg
                    path.append([a_[0] + (b_[0] - a_[0]) * f, a_[1] + (b_[1] - a_[1]) * f,
                                 a_[2] + (b_[2] - a_[2]) * f])
                    since = 0.0
                since += seg - travelled
            last_d = math.sqrt(sum((path[-1][k] - pts[-1][k]) ** 2 for k in range(3)))
            if last_d > 100.0:
                path.append(pts[-1])
            for i, q in enumerate(path):
                pv = path[max(0, i - 1)]
                nx = path[min(len(path) - 1, i + 1)]
                dx, dy, dz = nx[0] - pv[0], nx[1] - pv[1], nx[2] - pv[2]
                dh = math.sqrt(dx * dx + dy * dy)
                yaw = math.degrees(math.atan2(dy, dx)) if dh > 1e-6 else 0.0
                pitch = math.degrees(math.atan2(dz, dh)) if dh > 1e-6 else 0.0
                roll = 0.0
                if 0 < i < len(path) - 1:
                    ax, ay = q[0] - pv[0], q[1] - pv[1]
                    bx, by = nx[0] - q[0], nx[1] - q[1]
                    da = math.degrees(math.atan2(ay, ax))
                    db = math.degrees(math.atan2(by, bx))
                    turn = (db - da + 180.0) % 360.0 - 180.0
                    run = max(1.0, (math.sqrt(ax * ax + ay * ay) + math.sqrt(bx * bx + by * by)) / 2.0)
                    roll = max(-30.0, min(30.0, -turn / run * 120.0))
                try:
                    pa = eas.spawn_actor_from_class(
                        unreal.Actor, unreal.Vector(q[0], q[1], q[2]),
                        unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
                    pa.set_actor_label(P + "trk_" + ref + "_%04d" % i)
                    pa.set_folder_path(use_folder)
                    _merge(pa, ["WurkRidePoint", "i:%d" % i, ride_id])
                    n_act += 1
                except Exception as ex:  # noqa: BLE001
                    log("  contract: point %d of %s not made (%s)" % (i, ref, ex))
        n_ride += 1
    log("ride contract: %d rides finished (%d new ride actors: stations, cars, track points; "
        "every WurkRide marker carries its ride id)" % (n_ride, n_act))


try:
    _urf_ride_contract()
except Exception:  # noqa: BLE001
    log("ride contract fix FAILED:\n" + traceback.format_exc()[-2000:])
try:
    _lp = globals().get("LOG_PATH")
    _log = globals().get("LOG")
    if not isinstance(_log, list):
        _log = globals().get("L")
    if not _lp and isinstance(globals().get("LOG"), str):
        _lp = globals().get("LOG")            # scripts that keep the log path in LOG
    if not _lp and HERE:
        _lp = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
    if _lp and isinstance(_log, list):
        with open(_lp, "w", encoding="utf-8") as _fh:
            _fh.write("\n".join(_log) + "\n")
except Exception:  # noqa: BLE001
    pass
