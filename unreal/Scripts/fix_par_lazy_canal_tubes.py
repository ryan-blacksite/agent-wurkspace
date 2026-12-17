"""par_lazy_canal_tubes: a rideable lazy canal for tubes through the resort gardens (job 778).

SWARM.md job table, row 778, word for word:
"| 778 | `par_lazy_canal_tubes` | Rideable lazy canal for tubes winding through the resort gardens past swim-up bars
(rideable: continuous loop the user can float) | `plctx_` | `City/Paradise/LazyCanalTubes` |  | open |"

Governing text, SWARM.md "Passes on 712-751 and paradise layer 7 (759-796, Dec 13)", word for word (the part
that binds this job): "777-796 are add-only hangouts for every family, with the same rules as 739-758: own
prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where
that finds nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear
of every earlier job's pieces. The rideable ones (778 lazy canal tubes, ...) must be usable by the user."

Rides rule it follows (SWARM.md apartment amenities, rides for job 290): "for every slide or lazy river, write
its centreline to `unreal/Content/Rides/<prefix><n>.json` (points in cm along the middle of the water channel,
tube or flume width, `top` and `exit` points), and put an actor labelled `<prefix>ride_<n>` with the tag
`WurkRide` at the top of the slide."

What it builds (label prefix plctx_, folder City/Paradise/LazyCanalTubes; existing project materials and kit
meshes only, no new assets, nothing hidden, nothing removed but its own plctx_ actors). Up to two canals, each
an elongated closed loop in one Lagoon Resort block (district_plan.theme_blocks("resort")), on its own stone
plinth:

  1. the canal: a capsule loop (two straights with a gentle sine wind, semicircular ends) built from short
     segments - pale tiled bed, open water (the city's pool water) 64 cm over the deck, stone inner and outer
     walls, pale coping sunk into both wall tops; wall and coping left out at the entry bay on the south
     straight and behind each swim-up bar, the bar body taking their place there;
  2. a garden island inside the loop: a lawn deck with a stone edging ring and crossing paver paths round a
     small ring fountain,
     long shrub planters along both edges, four palm planters, a fire pit at the east end, a cafe set at the
     west end and benches facing the water;
  3. two swim-up bars on the OUTER bank, one on each straight, built into the outer wall line: stone counter
     with a pale top overhanging the water, brass foot rail on brackets, stools standing in the water on the
     channel bed, a back-bar cabinet and shelf with bottles behind a 1 m bartender strip, a cream canopy on
     posts over the back bar, pendant globes, a lit name on the counter face toward the canal;
  4. the ride itself, usable end to end: entry steps over the outer wall at the south point (stone cheeks
     flanking the bay, outside steps down to the deck, submerged steps into the water, handrail posts),
     floating inflatable tubes segmented round a ring on the water - two of them offset toward the island as
     they pass the bar stools - a stack of tubes by the entry, and a ride record for job 290
     (plctx_ride_<n>.json: the full centreline at float height, channel width, top and exit at the entry,
     plus a plctx_ride_<n> actor tagged WurkRide at the entry);
  5. the resort setting round it: two footbridges at the loop's ends (pale decks on posts, glass rails,
     steps down at both ends butted to the decks, joining the garden island to both outer banks), loungers
     and an umbrella on the long decks, a bench and a cafe set, a lifeguard stand, lantern posts, corner
     palm planters, festoon string lights on poles over the loop, steps down from the plinth and a lit
     entrance name sign.

Where: candidate spots are generated on a lattice inside the blocks of district_plan.theme_blocks("resort")
(the Lagoon Resort, ring 3 southwest), keeping each footprint and its plinth rim at least 12 m inside the
block line. Spots nearest existing resort water are tried first: at run time the script collects the instance
centres of every "water" actor belonging to the resort and amenity prefixes around it (rsrx_, amrsx_, amwpx_,
hrsx_, bchrx_, rsrl_) and ranks spots by distance to the nearest one, so each canal joins the resort's
existing pools and lagoon rather than landing in a random corner. If no such water is in the level yet, the
ranking falls back to the most interior spots. Every spot passes city_clear.Clearance (ground traced, ground
range at most 300 cm, footprint and plinth rim clear up to full height) and is claimed before the next canal
is searched. This is deliberately a different piece from job 553's par_lazy_rivers (plrx_): those oval loops
round apartment pool decks in other districts; this canal is a long garden loop in the resort blocks with its
bars on the outer bank, and its clearance check keeps it clear of every plrx_ loop already built.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with plctx_, and nothing else. It
  never moves, rotates, rescales, re-materials, hides, deletes or edits any actor it did not make. Its
  "Removes" is nothing and it hides nothing.
- Every footprint stays inside its resort block, at least 12 m inside the block line, so streets, sidewalks,
  crossings, doors and the tram line are never touched, and never on Ryan's tower (city_clear's protected
  area blocks every placement there). The plinth stands from under the lowest ground of its footprint and rim
  to a cap above the highest, so nothing floats or sinks; the canal is an open ring of bed, walls and water
  standing on that deck (never water sealed inside a solid slab).
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and material). Lights cast
  no shadows. No people, no real brands, no browns: whites, light greys, glass, brushed and black metal,
  brass trim; colour only in fabric, cushions, tubes, bottles, flowers and the water.
- A canal whose builder fails is logged with its traceback and its queued pieces are dropped; the other
  canal still builds.

Run in the live editor (PC session only, after ring 3 roads and the resort district):
    py "Scripts/par_lazy_canal_tubes.py"
Log: par_lazy_canal_tubes.txt next to this script. Ride data: Content/Rides/plctx_ride_<n>.json, written by
the run. Safe to re-run (destroys only plctx_* first).
Model: Muse Ember 1.1 Free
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

P = "plctx_"
FOLDER = "City/Paradise/LazyCanalTubes"
RIDES_DIR = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides"))

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PB = "/Game/Bay/ParkDetail/"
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
    "lawn": [PB + "MI_ParkX_Grass", "/Game/Bay/MI_Bay_Lawn"],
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
    "jet": ["/Game/City/Plazas/M_PLZ_Jet"],
    "bottle_amber": [LX + "M_Lifex_FruitYellow", "/Game/City/Signage/M_SGN_GlowWarm"],
    "bottle_green": [LX + "M_Lifex_FruitGreen", LX + "M_Lifex_LeafA"],
    "bottle_clear": [SF + "MI_SF_Panel_upper", SF + "MI_SF_Glass"],
}

# Real kit meshes (paths checked under unreal/Content/): the exterior palm and shrub, pivots at their bases
# the way the amenity scripts place them. Heights at scale 1 are read from their bounds in load_meshes.
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
REAL = {}              # mesh key -> True, only the kit meshes that loaded
PALM_H = [950.0]       # SM_ext_palm height at scale 1 (from its bounds when it loads)
SHRUB_H = [100.0]      # SM_ext_shrub height at scale 1 (from its bounds when it loads)

TUBES = ("tube_teal", "tube_coral", "tube_sun", "tube_navy")
# (canal name, north-bar name, south-bar name) per canal, in build order.
CANALS = [
    ("The Long Drift", "Drift Bar", "Tide Bar"),
    ("Palmwater Loop", "Palm Bar", "Lagoon Bar"),
]
# Existing resort/amenity water, used only to rank candidate spots (nearest first).
WATER_PREFIXES = ("rsrx_", "amrsx_", "amwpx_", "hrsx_", "bchrx_", "rsrl_")

LOG = []
COUNT = {}
SKIPPED = []
RIDES = []          # (ride label, json dict) written at the end of a successful run
M = {}              # material key -> loaded existing material (load_materials)
POOL_PTS = []       # existing resort water instance centres (world x, y), for spot ranking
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
CHAN = 360.0           # canal width (cm)
WALL = 60.0            # canal wall thickness
WALL_H = 90.0          # canal wall height over the deck
WL = 64.0              # water surface over the deck (bed top is at 12)
WIG = 70.0             # how far each straight winds sideways, mid-straight (cm)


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


def discover_resort_water():
    """Instance centres of every resort/amenity "water" actor already in the level, so spots nearest one are
    tried first. Read-only; if none is in the level yet, the list is empty and spots fall back to the most
    interior first. (plrx_ lazy rivers are not in the list: their water is not joined, only avoided.)"""
    pts = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(WATER_PREFIXES) or "water" not in label.lower():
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
    log(f"resort water found in level: {len(POOL_PTS)} water instance centres"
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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen", "glass")   # material keys that never cast


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A canal builds into its own Batch, merged only if it succeeds."""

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
    """A label unique in the run (a re-run destroys all plctx_ actors first, so per-run is enough)."""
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
    """The WurkRide actor for job 290 at a canal entry: found by label too."""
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
    """Candidate centres (cx, cy, yaw, block) inside each resort block for a w x d footprint, on a 6 m lattice,
    keeping the footprint and its plinth rim at least INSET inside the block line. The front (+x local) faces
    the nearest block edge. Sorted nearest existing resort water first (buckets of 30 m), then most interior,
    with a seeded shuffle breaking ties, so a re-run picks the same spots."""
    rng = random.Random(OP.seed("par_lazy_canal_tubes-" + kind))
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
    """A hollow stone planter (foot, walled body and lip round visible soil) along local x. kind 'palm'
    grows a palm from its soil, 'shrub' a row of shrubs. z0 raises it onto a deck (the garden lawn)."""
    pf = f.sub(lx, ly, yaw, z=z0)
    rect_ring(pf, "planter_wall", "planter", -length / 2.0, length / 2.0, -width / 2.0, width / 2.0,
              -2.0, 42.0, 10.0)
    rect_ring(pf, "planter_lip", "plinth_cap", -length / 2.0 - 5.0, length / 2.0 + 5.0,
              -width / 2.0 - 5.0, width / 2.0 + 5.0, 42.0, 50.0, 12.0)
    pf.box("planter_soil", "soil", 0.0, 0.0, 34.0, 42.0, length - 16.0, width - 16.0)
    if kind == "palm":
        palm(pf, rng or random.Random(7), 0.0, 0.0, 42.0, 620.0, uplight=False)
    else:
        n = max(2, int(length / 85.0))
        flowers = ("flower_white", "flower_red", "flower_gold")
        for i in range(n):
            x = -length / 2.0 + 40.0 + (length - 80.0) * i / max(1, n - 1)
            shrub(pf, x, 0.0, 42.0, h=88.0, yaw=(x * 7.0) % 360.0)
            if i % 2 == 0:      # a flower head at each shrub's south shoulder
                pf.ell("planter_flower", flowers[i % 3], x + 16.0, -width * 0.3, 112.0, 13.0, 11.0, 9.0)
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
    """A park bench 180 long facing face_yaw: steel slats on black frames, feet on the deck."""
    bf = f.sub(lx, ly, face_yaw + 180.0, z=z0)      # in bf, the sitter faces -x, the back is at +x
    for k in range(3):
        bf.box("bench_seat", "steel", -16.0 + k * 13.0, 0.0, 42.0, 46.0, 10.0, 180.0)
    for k in range(2):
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


def bottles(bf, rng, lx, z0, length, n=7):
    """A row of lit-look bottles on a back-bar shelf, along bf's local y."""
    mks = ("bottle_amber", "bottle_green", "bottle_clear")
    for i in range(n):
        y = -length / 2.0 + length * (i + 0.5) / n
        bf.cyl("bottle", rng.choice(mks), lx, y, z0, z0 + rng.uniform(24.0, 32.0), 3.2)
    bump("bottles")


def swim_up_bar(f, rng, cx, cy, outward_yaw, width, name):
    """A swim-up bar built into the outer wall line at a straight's centre point (cx, cy): the stone counter
    takes the wall's place, its pale top overhangs the water, stools stand in the water on the channel bed,
    and behind the counter a 1 m bartender strip, a back-bar cabinet and bottle shelf, posts and a cream
    canopy, and pendant globes over the back bar. bf +lx points outward (away from the canal), so the water
    is at -lx and the name faces -lx (yaw 180 in bf). Deck top is local z 0.5; the water surface WL is 64."""
    bf0 = f.sub(cx, cy, yaw=outward_yaw, z=0.0)                    # at the centreline point, +lx outward
    bf = bf0.sub(CHAN / 2.0 + WALL / 2.0, 0.0)                     # counter centre on the wall line
    bf.box("bar_body", "stone_cream", 0.0, 0.0, -10.0, 94.0, 110.0, width)
    bf.box("bar_top", "table_top", -15.0, 0.0, 94.0, 103.0, 150.0, width + 24.0)
    bf.box("bar_plinth", "black", 0.0, 0.0, -10.0, 4.0, 96.0, width - 16.0)
    bf.box("bar_cabinet", "stone_cream", 175.0, 0.0, -10.0, 38.0, 40.0, width - 80.0)
    bf.box("bar_shelf", "dark_metal", 170.0, 0.0, 52.0, 60.0, 28.0, width - 60.0)
    for u in (-width / 3.0, 0.0, width / 3.0):
        bf.box("bar_shelf_leg", "dark_metal", 170.0, u, 38.0, 52.0, 6.0, 6.0)
    bottles(bf, rng, 170.0, 60.0, width - 90.0, n=max(4, int(width // 140.0)))
    bf.text("bar_name", name, -59.0, 0.0, 76.0, 24.0, (255, 238, 205), yaw=180.0)  # 4 cm in front of the face
    # brass foot rail over the water, on brackets off the counter face
    bf.box("bar_footrail", "brass", -62.0, 0.0, 28.0, 32.0, 5.0, width - 40.0)
    for u in (-width / 2.0 + 90.0, 0.0, width / 2.0 - 90.0):
        bf.box("bar_rail_bracket", "brass", -58.0, u, 28.0, 32.0, 14.0, 5.0)
    # stools standing in the water (radial 90 from the centreline), seats just at the surface
    for i in range(max(3, int(width // 170.0))):
        u = -width / 2.0 + width * (i + 0.5) / max(3, int(width // 170.0))
        bf.cyl("bar_stool_seat", "dark_metal", -120.0, u, 56.0, 66.0, 22.0)
        bf.cyl("bar_stool_stem", "steel", -120.0, u, 18.0, 56.0, 3.0)
        bf.cyl("bar_stool_foot", "dark_metal", -120.0, u, 12.0, 18.0, 16.0)    # foot disc on the channel bed
    # canopy posts on the back-bar cabinet, the canopy over the bartender strip, pendants at its front edge
    for sgn in (-1.0, 1.0):
        bf.box("bar_post", "dark_metal", 170.0, sgn * (width / 2.0 - 16.0), -10.0, 236.0, 13.0, 13.0)
    bf.box("bar_canopy", "awning_cream", 140.0, 0.0, 236.0, 244.0, 130.0, width - 20.0)
    bf.box("bar_canopy_edge", "dark_metal", 75.0, 0.0, 228.0, 236.0, 6.0, width - 20.0)   # front fascia
    for i in range(3):
        u = -width / 3.0 + i * width / 3.0
        bf.cyl("bar_pendant_rod", "black", 75.0, u, 150.0, 236.0, 2.0)
        bf.ell("bar_pendant", "bulb", 75.0, u, 138.0, 10.0, 10.0, 12.0)
    bf.light("bar_light", 20.0, 0.0, 200.0, 320.0, 850.0)
    bump("swim-up bars")


def fire_pit(f, lx, ly, z0):
    """A stone fire-pit bowl with glowing coals and three round stools facing it."""
    for k in range(10):
        a = k * 36.0
        cx, cy = rel(lx, ly, a, 56.0, 0.0)
        f.boxc("pit_stone", "plinth", cx, cy, z0 + 18.0, 64.0, 16.0, 36.0, yaw=a + 90.0)
    f.cyl("pit_bowl", "black", lx, ly, z0 + 2.0, z0 + 14.0, 46.0)
    f.cyl("pit_coals", "glow", lx, ly, z0 + 14.0, z0 + 22.0, 38.0)
    for k in range(3):
        a = k * 120.0 + 40.0
        cx, cy = rel(lx, ly, a, 118.0, 0.0)
        f.cyl("pit_stool_seat", "dark_metal", cx, cy, z0 + 62.0, z0 + 70.0, 26.0)
        f.cyl("pit_stool_stem", "black", cx, cy, z0 + 4.0, z0 + 62.0, 4.0)
        f.cyl("pit_stool_foot", "black", cx, cy, z0, z0 + 4.0, 18.0)
    f.light("pit_light", lx, ly, z0 + 110.0, 260.0, 700.0, rgb=(255, 190, 120))
    bump("fire pits")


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
    f.cyl("lantern_base", "black", lx, ly, z0, z0 + 6.0, 14.0)
    f.cyl("lantern_pole", "black", lx, ly, z0 + 6.0, z0 + 168.0, 3.0)
    f.ell("lantern_globe", "bulb", lx, ly, z0 + 178.0, 11.0, 11.0, 12.0)
    f.cone("lantern_cap", "black", lx, ly, z0 + 186.0, z0 + 200.0, 17.0)
    bump("lanterns")


# ------------------------------------------------------------------ the canal loop
def canal_geometry(w, d, rng):
    """Centreline of one canal: a capsule loop - two straights (each winding sideways with a sine that is
    zero at its ends, so the joints stay closed) joined by semicircular ends. Returns (points, sx, ry,
    phase_n, phase_s): sx is the half-length of each straight, ry the straight's distance from the centre."""
    ry = d / 2.0 - 850.0
    sx = w / 2.0 - ry - 450.0
    phase_n = rng.uniform(0.0, 6.28)
    phase_s = rng.uniform(0.0, 6.28)
    ns, ne = 18, 14                      # segments per straight / per end cap
    pts = []
    for i in range(ns + 1):              # north straight, west to east, both corner points included
        t = i / float(ns)
        pts.append((-sx + 2.0 * sx * t, ry + WIG * math.sin(2.0 * math.pi * t + phase_n) * math.sin(math.pi * t)))
    for j in range(1, ne):               # east cap, north to south (j = ne is the south straight's start)
        a = math.pi / 2.0 - math.pi * j / ne
        r = ry + 40.0 * math.sin(math.pi * j / ne)
        pts.append((sx + r * math.cos(a), r * math.sin(a)))
    for k in range(0, ns + 1):           # south straight, east to west, both corner points included
        t = k / float(ns)
        pts.append((sx - 2.0 * sx * t, -ry - WIG * math.sin(2.0 * math.pi * t + phase_s) * math.sin(math.pi * t)))
    for j in range(1, ne):               # west cap, south to north (j = ne is the north straight's start)
        a = -math.pi / 2.0 - math.pi * j / ne
        r = ry + 40.0 * math.sin(math.pi * j / ne)
        pts.append((-sx + r * math.cos(a), r * math.sin(a)))
    return pts, sx, ry, phase_n, phase_s


def north_y(geom, x):
    _, sx, ry, phase_n, _ = geom
    t = min(1.0, max(0.0, (x + sx) / (2.0 * sx)))
    return ry + WIG * math.sin(2.0 * math.pi * t + phase_n) * math.sin(math.pi * t)


def south_y(geom, x):
    _, sx, ry, _, phase_s = geom
    t = min(1.0, max(0.0, (sx - x) / (2.0 * sx)))
    return -ry - WIG * math.sin(2.0 * math.pi * t + phase_s) * math.sin(math.pi * t)


def build_canal(b, clear, s, rng, name, bar_n_name, bar_s_name, ride_n):
    """One lazy canal on its own plinth: a winding capsule loop round a garden island, two outer-bank
    swim-up bars, entry steps and tubes, two end bridges, garden planting and deck furniture. Records its
    centreline for job 290."""
    f = site_frame(b, s)
    w, d = s["w"], s["d"]
    plinth(f, s)
    geom = canal_geometry(w, d, rng)
    pts, sx, ry, _, _ = geom
    nseg = len(pts)
    # Bar centres on the straights (nearest straight points to +-0.3*sx), the entry point (south straight
    # midpoint) and the loop's end points, found from the geometry rather than fixed indices: straight
    # points lie within |x| <= sx at |y| > 0.8*ry, cap points lie outside that box.
    north_idx = [i for i, (px, py) in enumerate(pts) if py > 0.8 * ry and abs(px) <= sx + 1.0]
    south_idx = [i for i, (px, py) in enumerate(pts) if py < -0.8 * ry and abs(px) <= sx + 1.0]
    bar_n_i = min(north_idx, key=lambda i: abs(pts[i][0] - 0.3 * sx))
    bar_s_i = min(south_idx, key=lambda i: abs(pts[i][0] + 0.3 * sx))
    bar_n_x = pts[bar_n_i][0]
    bar_s_x = pts[bar_s_i][0]
    entry_i = min(south_idx, key=lambda i: abs(pts[i][0]))
    ex, ey = pts[entry_i]
    east_i = max(range(nseg), key=lambda i: pts[i][0])
    west_i = min(range(nseg), key=lambda i: pts[i][0])
    bar_w = min(1000.0, max(760.0, w * 0.18))
    bar_open = bar_w / 2.0 - 120.0         # wall opening left for a bar: the bar body overlaps both stubs
    # channel: bed, open water, inner and outer stone walls, coping sunk into both wall tops. The outer
    # wall and coping are left out over the entry bay and behind each swim-up bar (the bar body, which is
    # wider than the opening left, takes their place there).
    for i in range(nseg):
        ax, ay = pts[i]
        bx, by = pts[(i + 1) % nseg]
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        yaw = math.degrees(math.atan2(by - ay, bx - ax))
        seg = math.hypot(bx - ax, by - ay) + 12.0   # 6 cm past each joint: joints closed, minimal overlap
        f.boxc("canal_bed", "basin_floor", mx, my, 6.0, seg, CHAN + 2 * WALL + 40.0, 12.0, yaw=yaw)
        f.boxc("canal_water", "pool_water", mx, my, (12.0 + WL) / 2.0, seg, CHAN, WL - 12.0, yaw=yaw)
        nx, ny = -(by - ay), (bx - ax)
        nl = math.hypot(nx, ny) or 1.0
        nx, ny = nx / nl, ny / nl
        if nx * mx + ny * my < 0:
            nx, ny = -nx, -ny                     # outward, away from the garden island
        on_north = my > 0.8 * ry
        on_south = my < -0.8 * ry
        entry_seg = on_south and abs(mx) < 120.0
        bar_seg = (on_north and abs(mx - bar_n_x) < bar_open) or (on_south and abs(mx - bar_s_x) < bar_open)
        for sgn in (-1.0, 1.0):
            if sgn > 0 and (entry_seg or bar_seg):
                continue                          # the entry bay / a bar body crosses the outer wall here
            off = CHAN / 2.0 + WALL / 2.0
            f.boxc("canal_wall", "basin_wall", mx + nx * sgn * off, my + ny * sgn * off,
                   WALL_H / 2.0, seg, WALL, WALL_H, yaw=yaw)
            coff = CHAN / 2.0 + WALL + 22.0
            f.boxc("canal_coping", "coping", mx + nx * sgn * coff, my + ny * sgn * coff,
                   WALL_H + 3.0, seg, 92.0, 6.0, yaw=yaw)
    bump("channel segments", nseg)
    # swim-up bars on the outer bank, one on each straight, counters parallel to the canal's local tangent
    # there (the straights wind, so a fixed axis-aligned counter would drift off the channel at its ends)
    def bar_outward(i):
        ax, ay = pts[i]
        bx, by = pts[(i + 1) % nseg]
        nx, ny = -(by - ay), (bx - ax)
        if nx * ax + ny * ay < 0:
            nx, ny = -nx, -ny                     # outward, away from the garden island
        return math.degrees(math.atan2(ny, nx))

    swim_up_bar(f, rng, bar_n_x, north_y(geom, bar_n_x), bar_outward(bar_n_i), bar_w, bar_n_name.upper())
    swim_up_bar(f, rng, bar_s_x, south_y(geom, bar_s_x), bar_outward(bar_s_i), bar_w, bar_s_name.upper())
    # entry bay at the south straight's midpoint: outside steps butt the outer wall face and descend over
    # the deck, inside steps descend into the water, stone cheeks back the opening's sides, rail posts flank.
    # Frame +lx points outward (south, away from the island).
    ef = f.sub(ex, ey, yaw=bar_outward(entry_i))
    for off, top in ((CHAN / 2.0 + WALL + 22.0, 86.0), (CHAN / 2.0 + WALL + 66.0, 58.0),
                     (CHAN / 2.0 + WALL + 110.0, 30.0)):
        ef.box("entry_step", "plinth_cap", off, 0.0, 0.5, top, 44.0, 250.0)
    for off, top in ((CHAN / 2.0 - 22.0, 62.0), (CHAN / 2.0 - 66.0, 40.0)):
        ef.box("entry_step_dn", "basin_floor", off, 0.0, 12.0, top, 44.0, 250.0)
    for sgn in (-1.0, 1.0):                       # cheeks: flat-topped stone sides of the entry bay
        ef.box("entry_cheek", "basin_wall", CHAN / 2.0, sgn * 152.0, 0.5, 72.0, CHAN + 2 * WALL - 60.0, 34.0)
    for sgn in (-1.0, 1.0):                       # handrail posts flanking the entry, up over the wall
        ef.box("entry_rail_post", "steel", CHAN / 2.0 + WALL + 110.0, sgn * 120.0, 30.0, 118.0, 5.0, 5.0)
        ef.box("entry_rail_post", "steel", CHAN / 2.0 + WALL + 22.0, sgn * 120.0, 86.0, 174.0, 5.0, 5.0)
        ef.box("entry_rail_post", "steel", CHAN / 2.0 - 22.0, sgn * 120.0, 62.0, 150.0, 5.0, 5.0)
    bump("entry bays")
    # the garden island: a lawn deck inside the inner wall, sized to the inscribed rectangle that clears the
    # inner coping at the loop's narrowest (the straights), with paths round a ring fountain at its centre
    inner_r = ry - CHAN / 2.0 - WALL
    ihx = sx + 0.55 * inner_r
    ihy = 0.62 * inner_r
    f.box("garden_lawn", "lawn", 0.0, 0.0, 0.5, 9.0, 2 * ihx, 2 * ihy)
    rect_ring(f, "garden_edge", "coping", -ihx - 7.0, ihx + 7.0, -ihy - 7.0, ihy + 7.0, 0.5, 12.0, 14.0)
    fr = min(260.0, ihy - 80.0)                    # fountain ring radius; path ends and ring clear the lawn edge
    f.box("garden_path", "deck", (fr + 18.0 + ihx) / 2.0, 0.0, 9.0, 9.6, ihx - fr - 18.0, 170.0)
    f.box("garden_path", "deck", -(fr + 18.0 + ihx) / 2.0, 0.0, 9.0, 9.6, ihx - fr - 18.0, 170.0)
    f.box("garden_path", "deck", 0.0, (fr + 18.0 + ihy) / 2.0, 9.0, 9.6, 170.0, ihy - fr - 18.0)
    f.box("garden_path", "deck", 0.0, -(fr + 18.0 + ihy) / 2.0, 9.0, 9.6, 170.0, ihy - fr - 18.0)
    for k in range(12):                            # fountain: ring of stone segments round open water
        a = k * 30.0
        cx, cy = rel(0.0, 0.0, a, fr, 0.0)
        f.boxc("fountain_ring", "basin_wall", cx, cy, 9.0 + 21.5, 2.0 * math.pi * fr / 12.0 + 8.0, 36.0, 43.0,
               yaw=a + 90.0)
    f.cyl("fountain_water", "pool_water", 0.0, 0.0, 30.0, 46.0, fr - 22.0)
    f.cyl("fountain_pedestal", "basin_wall", 0.0, 0.0, 9.0, 76.0, 28.0)
    f.cone("fountain_jet", "jet", 0.0, 0.0, 76.0, 118.0, 24.0)
    f.ell("fountain_splash", "jet", 0.0, 0.0, 122.0, 30.0, 30.0, 10.0)
    bump("garden fountains")
    # long shrub planters along both lawn edges, palm planters inboard of them, fire pit and cafe set at the
    # garden's east and west ends (on the paths, clear of the palm planters at every size)
    plen = min(2400.0, 2 * ihx - 700.0)
    planter(f, 0.0, ihy - 85.0, 0.0, plen, 110.0, kind="shrub", z0=9.0)
    planter(f, 0.0, -(ihy - 85.0), 0.0, plen, 110.0, kind="shrub", z0=9.0)
    psize = min(300.0, ihy * 0.62)
    for pxs in (-1.0, 1.0):
        for pys in (-1.0, 1.0):
            planter(f, pxs * (ihx - 390.0), pys * ihy * 0.60, 0.0, psize, psize, kind="palm", rng=rng, z0=9.0)
    fire_pit(f, ihx * 0.62, 0.0, 9.6)
    cafe_set(f, -ihx * 0.62, 0.0, 9.6, chairs=2)
    if ihy >= 340.0:                               # room for benches clear of the edge planters
        bench(f, -ihx * 0.48, ihy - 205.0, 9.0, 90.0)
        bench(f, ihx * 0.48, -(ihy - 205.0), 9.0, -90.0)
    # two footbridges over the channel at the loop's ends, decks butted to their end steps, glass rails
    for th, idx in ((0.0, east_i), (180.0, west_i)):
        px, py = pts[idx]
        bf = f.sub(px, py, yaw=th)
        deck_top = WALL_H + 24.0
        for sx_ in (-1.0, 1.0):
            for sy_ in (-1.0, 1.0):
                bf.box("bridge_post", "stone_cream", sx_ * (CHAN / 2.0 + 190.0), sy_ * 105.0, 0.5, WALL_H + 14.0,
                       30.0, 30.0)
        bf.box("bridge_deck", "table_top", 0.0, 0.0, WALL_H + 14.0, deck_top, CHAN + 560.0, 260.0)
        for sy_ in (-1.0, 1.0):
            ly_r = sy_ * 124.0
            bf.box("bridge_glass", "glass", 0.0, ly_r, deck_top, deck_top + 78.0, CHAN + 420.0, 3.0)
            bf.box("bridge_rail_top", "steel", 0.0, ly_r, deck_top + 78.0, deck_top + 84.0, CHAN + 460.0, 7.0)
            for k in range(5):
                lx_r = -(CHAN / 2.0 + 190.0) + (CHAN + 380.0) * k / 4.0
                bf.box("bridge_rail_post", "steel", lx_r, ly_r, deck_top, deck_top + 84.0, 6.0, 6.0)
        for sx_ in (-1.0, 1.0):                    # steps descend outward from each deck end, butted to it
            end = CHAN / 2.0 + 280.0
            for k, top in enumerate((86.0, 58.0, 30.0)):
                bf.box("bridge_step", "plinth_cap", sx_ * (end + 22.0 + 44.0 * k), 0.0, 0.5, top, 44.0, 220.0)
        bump("footbridges")
    # floating tubes on the water: two passing each bar (offset toward the island, clear of the stools) and
    # four more clear of the bars, the bridges and the entry
    tube_spots = [(north_idx[3], 0.0), (north_idx[16], 0.0), (south_idx[2], 0.0), (south_idx[15], 0.0),
                  (bar_n_i, -60.0), (bar_s_i, -60.0)]
    for j, (ti, inward) in enumerate(tube_spots):
        tx, ty = pts[ti]
        if inward:
            tl = math.hypot(tx, ty) or 1.0
            tx += tx / tl * inward                # toward the island (origin) by 60 cm, clear of the stools
            ty += ty / tl * inward
        floating_tube(f, tx, ty, WL + 4.0, TUBES[j % len(TUBES)], yaw0=ti * 37.0)
    # a stack of tubes by the entry steps on the south deck, clear of the steps, cheeks and south bar
    stack_x = sx * 0.28
    for k in range(2):
        floating_tube(f, stack_x, south_y(geom, stack_x) - 430.0, 20.5 + k * 36.0,
                      ("tube_coral", "tube_teal")[k], yaw0=20.0 * k)
    # outer-deck furniture: loungers facing the water at the straights' ends (an umbrella by one), a bench
    # on the north deck west of its bar, a cafe set on the south-east deck, the lifeguard stand watching the
    # south straight west of the entry
    lx_n = -sx * 0.92
    lounger(f, lx_n, north_y(geom, lx_n) + 430.0, 0.5, -90.0, "awning_cream")
    umbrella(f, lx_n + 185.0, north_y(geom, lx_n) + 430.0, 0.5, "umbrella")
    bench(f, -sx * 0.55, north_y(geom, -sx * 0.55) + 430.0, 0.5, -90.0)
    lx_s = sx * 0.92
    lounger(f, lx_s, south_y(geom, lx_s) - 430.0, 0.5, 90.0, "awning_teal")
    cafe_set(f, sx + 450.0, -(ry + 430.0), 0.5, chairs=2)
    lifeguard(f, -sx * 0.75, south_y(geom, -sx * 0.75) - 430.0, 0.5, 90.0)
    # lanterns round the outer deck and on the garden, corner palm planters
    for px_, py_ in ((sx + 650.0, ry + 430.0), (-(sx + 650.0), ry + 430.0),
                     (sx + 650.0, -(ry + 430.0)), (-(sx + 650.0), -(ry + 430.0))):
        lantern_post(f, px_, py_, 0.5)
    lantern_post(f, ihx * 0.30, 0.0, 9.6)
    lantern_post(f, -ihx * 0.30, 0.0, 9.6)
    for pxs in (-1.0, 1.0):
        for pys in (-1.0, 1.0):
            planter(f, pxs * (w / 2.0 - 360.0), pys * (d / 2.0 - 360.0), 0.0, 460.0, 460.0,
                    kind="palm", rng=rng, z0=0.5)
    # festoon poles at the four edge midpoints of the plinth, wires forming a diamond over the loop: they
    # pass over the water and over the bars' canopies (244) and clear every palm crown top (~750 at the
    # garden, clear of the wires' plan lines; the wires sag to 325 over the channel and decks)
    tops = []
    for px_, py_ in ((w / 2.0 - 300.0, 0.0), (0.0, d / 2.0 - 300.0), (-(w / 2.0 - 300.0), 0.0),
                     (0.0, -(d / 2.0 - 300.0))):
        f.cyl("festoon_pole_base", "black", px_, py_, 0.5, 6.0, 13.0)
        f.cyl("festoon_pole", "black", px_, py_, 6.0, 380.0, 4.5)
        tops.append(f.at3(px_, py_, 380.0))
        bump("festoon poles")
    for i in range(4):
        festoon(b, tops[i], tops[(i + 1) % 4])
    # entrance sign on the south deck east of the entry, facing out over the plinth edge; steps down to the
    # ground beside the entry
    entrance_sign(f, name.upper(), min(sx * 0.75, w / 2.0 - 900.0), -(d / 2.0 - 320.0), -90.0)
    steps_down(f, clear, s, -1.0, 420.0, lx=650.0, what=f"{name} plinth steps")
    f.light("canal_light", 0.0, 0.0, 430.0, 500.0, 1500.0, rgb=(190, 225, 255))
    # ride centreline for job 290: the full loop at float height, starting and ending at the entry bay
    world = [f.world(px, py) + (f.oz + WL,) for (px, py) in pts]
    entry = f.world(ex, ey) + (f.oz + WL,)
    loop = [entry] + world + [entry]
    RIDES.append((f"ride_{ride_n}", {"job": "par_lazy_canal_tubes", "ride": f"{P}ride_{ride_n}",
                                    "label": f"{P}ride_{ride_n}", "kind": "lazy_canal", "width": CHAN,
                                    "points": [[round(v, 1) for v in p] for p in loop],
                                    "top": [round(v, 1) for v in entry],
                                    "exit": [round(v, 1) for v in entry]}))
    ride_mark(f"ride_{ride_n}", entry[0], entry[1], entry[2] + 120.0)
    bump("lazy canals")
    log(f"  lazy canal '{name}' (bars {bar_n_name} / {bar_s_name}) on {s['block']} at "
        f"({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f} ({w / 100:.0f} x {d / 100:.0f} m)")


# ------------------------------------------------------------------ run
def build_place(b, clear, blocks, kind, ride_n):
    """Find and build one lazy canal in the resort into batch b (its own Batch first, merged on success).
    Sizes fall back in steps; every failed search is logged by find_site."""
    sizes = [(5800.0, 3600.0), (5200.0, 3300.0), (4600.0, 3000.0)]
    for (w, d) in sizes:
        spots = gen_spots(blocks, w, d, kind)
        s = find_site(clear, spots, w, d, CHECK_H, f"lazy canal {kind} {w / 100:.0f} x {d / 100:.0f} m", 300.0, 220)
        if s is None:
            continue
        local = Batch()
        rng = random.Random(OP.seed(f"par_lazy_canal_tubes-{s['block']}-{s['cx']:.0f}-{s['cy']:.0f}"))
        nm, bar_n, bar_s = CANALS[ride_n % len(CANALS)]
        rides_before = len(RIDES)
        try:
            build_canal(local, clear, s, rng, nm, bar_n, bar_s, ride_n)
            claim_site(clear, s)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED lazy canal '{nm}' on {s['block']}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"lazy canal '{nm}' (error)")
            del RIDES[rides_before:]   # drop any ride entry from the failed builder
            clear.claim(*rect_bounds(s["cx"], s["cy"], s["w"] + 2 * RIM, s["d"] + 2 * RIM, s["yaw"]),
                        s["mn"] - PLINTH_BELOW, s["base"] + s["h"])
            return False
        b.merge(local)
        return True
    SKIPPED.append(f"lazy canal {kind} (no clear spot)")
    return False


def write_rides():
    """Write the ride centrelines for job 290 (the one data file this job asks for)."""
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
    discover_resort_water()
    batch = Batch()
    blocks = DP.theme_blocks("resort")
    log(f"district resort: blocks {', '.join(blocks)}")
    ride_n = 0
    for attempt in range(len(CANALS)):
        try:
            ok = build_place(batch, clear, blocks, f"canal{attempt}", ride_n)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED searching for lazy canal {attempt}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"lazy canal {attempt} (search error)")
            ok = False
        if not ok:
            log(f"no lazy canal built on attempt {attempt} (see skip lines above)")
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
