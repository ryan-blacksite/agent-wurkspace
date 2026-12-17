"""par_lazy_river_bars: a second rideable lazy river with floating bars and tube rental (job 1050).

SWARM.md job table, row 1050, word for word:
"| 1050 | `par_lazy_river_bars` | Lazy river bars (rideable): a second lazy river with floating bars and
tube rental the user can float | `plrbx_` | `City/Paradise/LazyRiverBars` |  | open |"

What it builds (label prefix plrbx_, folder City/Paradise/LazyRiverBars; new flat materials are made
only in /Game/City/Paradise/LazyRiverBars, other materials are existing project assets loaded read-only,
nothing hidden, nothing removed but its own plrbx_ actors). One second lazy river: an elongated closed
loop (two winding straights joined by semicircular ends) on its own stone plinth in a Lagoon Resort
block, deliberately different from job 553's par_lazy_rivers (plrx_ oval loops round apartment pool
decks) and job 778's par_lazy_canal_tubes (plctx_ garden canal with bank-side swim-up bars):

  1. the river: short segments round the loop - pale tiled bed, open water (the city's pool water)
     64 cm over the deck, stone inner and outer walls, pale coping sunk into both wall tops. The
     channel widens outward by about 360 cm into a bar bay on each straight (the outer wall, water
     and bed follow the widening; the inner wall and the float lane stay put), and the outer wall and
     coping are left out over the entry bay on the south straight;
  2. two FLOATING BARS moored in those widened bays: pontoon rafts riding on the water with the
     float lane kept clear on the island side - steel and painted pontoons at the waterline, a deck
     about 30 cm over the water, a serving counter with a marble top, brass foot rail and name on
     the lane face, a back shelf with bottles, glasses on the counter, stools standing in the water
     on the channel bed facing the counter, fenders on the lane face, mooring piles at the corners,
     a canopy on posts with pendant globes and a life ring;
  3. TUBE RENTAL on the south deck by the entry: an open-front kiosk (counter with a marble top,
     shelves of bottles at the back, a canopy on posts, a hanging TUBES board, a queue rail in front
     of the counter), two tube racks beside it with rings hanging on rails, a stack of spare tubes
     by the entry steps, floating tubes on the water all round the loop (offset toward the island
     as they pass the raft bars), and entry steps over the outer wall with submerged steps down
     into the water;
  4. the setting: a garden island inside the loop (lawn, stone edging, crossing paver paths round a
     ring fountain, shrub and palm planters, a fire pit, a cafe set, benches), two footbridges over
     the channel at the loop's ends, loungers with an umbrella, a bench, a lifeguard stand, lantern
     posts, corner palm planters, festoon string lights on poles over the loop, steps down from the
     plinth and a lit entrance name sign;
  5. the ride itself, usable end to end for job 290: the full centreline at float height is written
     to unreal/Content/Rides/plrbx_ride_0.json (channel width, top and exit at the entry bay) and a
     plrbx_ride_0 actor tagged WurkRide stands at the entry.

Where: candidate spots are generated on a lattice inside the blocks of
district_plan.theme_blocks("resort") (the Lagoon Resort, ring 3 southwest), keeping each footprint
and its plinth rim at least 12 m inside the block line. Spots nearest existing resort water are
tried first: at run time the script collects the instance centres of every "water" actor belonging
to the resort and amenity prefixes around it (rsrx_, amrsx_, amwpx_, hrsx_, bchrx_, rsrl_) and
ranks spots by distance to the nearest one. If no such water is in the level yet, the ranking falls
back to the most interior spots. Every spot passes city_clear.Clearance (ground traced, ground
range at most 300 cm, footprint and plinth rim clear up to full height, which also keeps the loop
clear of the plrx_ and plctx_ rivers and of Ryan's tower) and is claimed before building. A spot
where no size fits is logged and skipped.

Rules this script keeps:
- Additions only. At the start it removes only actors whose label starts with plrbx_, and nothing
  else. It never moves, rotates, rescales, re-materials, hides or edits any actor it did not make.
- Every footprint stays inside its resort block, at least 12 m inside the block line, so streets,
  sidewalks, crossings and doors are never touched. The plinth stands from under the lowest ground
  of its footprint and rim to a cap above the highest, so nothing floats or sinks; the river is an
  open ring of bed, walls and water standing on that deck (never water sealed inside a solid slab).
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and material).
  Lights cast no shadows. No people, no real brands, no browns on furniture: whites, light greys,
  glass, brushed and black metal, brass trim; colour only in fabric, cushions, tubes, bottles,
  flowers, hull paint and the water.
- If the builder fails it is logged with its traceback and its queued pieces are dropped.

Run in the live editor (PC session only, after ring 3 roads and the resort district):
    py "Scripts/par_lazy_river_bars.py"
Log: par_lazy_river_bars.txt next to this script. Ride data: Content/Rides/plrbx_ride_0.json, written
by the run. Safe to re-run (removes only plrbx_* actors first).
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

P = "plrbx_"
FOLDER = "City/Paradise/LazyRiverBars"
ASSETS = "/Game/City/Paradise/LazyRiverBars"
RIDES_DIR = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides"))

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PB = "/Game/Bay/ParkDetail/"
# key: (existing asset path or None, own material name, rgb, roughness, metallic, emissive).
# An existing asset that loads is used as-is; otherwise a flat material of the same look is made in
# ASSETS (this job's own folder). Each existing path below is one other finished scripts load.
MAT_SPEC = {
    "stone_white": (SF + "MI_SF_PaleStone", "M_Plrbx_StoneWhite", (0.82, 0.81, 0.78), 0.55, 0.0, 0.0),
    "stone_cream": (SF + "MI_SF_StoneLight", "M_Plrbx_StoneCream", (0.78, 0.75, 0.68), 0.6, 0.0, 0.0),
    "plinth": (SF + "MI_SF_Stone", "M_Plrbx_Plinth", (0.55, 0.55, 0.54), 0.7, 0.0, 0.0),
    "plinth_cap": ("/Game/City/RealBuildings/M_RB_PathGranite", "M_Plrbx_Granite", (0.42, 0.42, 0.43), 0.5, 0.0, 0.0),
    "deck": ("/Game/City/RealBuildings/M_RB_Pavers", "M_Plrbx_Deck", (0.62, 0.62, 0.61), 0.65, 0.0, 0.0),
    "basin_wall": ("/Game/City/Plazas/M_PLZ_White", "M_Plrbx_BasinWall", (0.85, 0.86, 0.86), 0.45, 0.0, 0.0),
    "basin_floor": ("/Game/City/Plazas/M_PLZ_Concrete", "M_Plrbx_BasinFloor", (0.70, 0.72, 0.72), 0.5, 0.0, 0.0),
    "coping": (SF + "MI_SF_PaleStone", "M_Plrbx_Coping", (0.84, 0.83, 0.80), 0.5, 0.0, 0.0),
    "black": (LX + "M_Lifex_Black", "M_Plrbx_Black", (0.02, 0.02, 0.02), 0.45, 0.2, 0.0),
    "dark_metal": (SF + "MI_SF_BlackMetal", "M_Plrbx_DarkMetal", (0.08, 0.09, 0.10), 0.4, 0.8, 0.0),
    "steel": (LX + "M_Lifex_BrushedSteel", "M_Plrbx_Steel", (0.62, 0.63, 0.64), 0.35, 0.9, 0.0),
    "brass": (SF + "MI_SF_BrassGold", "M_Plrbx_Brass", (0.72, 0.53, 0.18), 0.3, 1.0, 0.0),
    "glass": (SF + "MI_SF_Glass", "M_Plrbx_Glass", (0.10, 0.16, 0.20), 0.08, 0.2, 0.0),
    "table_top": (LX + "M_Lifex_TableTop", "M_Plrbx_TableTop", (0.80, 0.80, 0.79), 0.35, 0.0, 0.0),
    "bulb": (LX + "M_Lifex_BulbWarm", "M_Plrbx_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 8.0),
    "glow": ("/Game/City/Signage/M_SGN_GlowWarm", "M_Plrbx_Glow", (1.0, 0.62, 0.28), 0.5, 0.0, 6.0),
    "uplight": (LX + "M_Lifex_UplightLens", "M_Plrbx_Uplight", (1.0, 0.80, 0.55), 0.4, 0.0, 4.0),
    "planter": (LX + "M_Lifex_PlanterStone", "M_Plrbx_Planter", (0.58, 0.57, 0.55), 0.7, 0.0, 0.0),
    "soil": (LX + "M_Lifex_Soil", "M_Plrbx_Soil", (0.10, 0.08, 0.06), 0.95, 0.0, 0.0),
    "pool_water": ("/Game/City/Plazas/M_PLZ_Water", "M_Plrbx_PoolWater", (0.05, 0.32, 0.42), 0.08, 0.0, 0.0),
    "white_panel": ("/Game/City/Plazas/M_PLZ_White", "M_Plrbx_WhitePanel", (0.88, 0.88, 0.87), 0.5, 0.0, 0.0),
    "awning_cream": (SF + "MI_SF_AwningCream", "M_Plrbx_Cream", (0.88, 0.84, 0.72), 0.85, 0.0, 0.0),
    "awning_teal": (LX + "M_Lifex_AwningTeal", "M_Plrbx_Teal", (0.02, 0.32, 0.36), 0.85, 0.0, 0.0),
    "awning_navy": (LX + "M_Lifex_UmbNavy", "M_Plrbx_Navy", (0.03, 0.06, 0.16), 0.85, 0.0, 0.0),
    "awning_red": (LX + "M_Lifex_AwningRed", "M_Plrbx_Red", (0.55, 0.10, 0.08), 0.85, 0.0, 0.0),
    "umbrella": (LX + "M_Lifex_UmbCream", "M_Plrbx_Umbrella", (0.88, 0.84, 0.72), 0.85, 0.0, 0.0),
    "lawn": (PB + "MI_ParkX_Grass", "M_Plrbx_Lawn", (0.16, 0.34, 0.12), 0.9, 0.0, 0.0),
    "leaf": (LX + "M_Lifex_LeafA", "M_Plrbx_Leaf", (0.10, 0.28, 0.10), 0.8, 0.0, 0.0),
    "bark": (LX + "MI_Lifex_BarkDark", "M_Plrbx_Bark", (0.22, 0.17, 0.12), 0.9, 0.0, 0.0),
    "frond": (LX + "M_Lifex_LeafA", "M_Plrbx_Frond", (0.14, 0.36, 0.14), 0.8, 0.0, 0.0),
    "flower_white": (LX + "M_Lifex_FlowerWhite", "M_Plrbx_FlowerWhite", (0.92, 0.90, 0.84), 0.7, 0.0, 0.0),
    "flower_red": (LX + "M_Lifex_FlowerRed", "M_Plrbx_FlowerRed", (0.62, 0.12, 0.10), 0.7, 0.0, 0.0),
    "flower_gold": (LX + "M_Lifex_FlowerGold", "M_Plrbx_FlowerGold", (0.85, 0.62, 0.12), 0.7, 0.0, 0.0),
    "tube_teal": (LX + "M_Lifex_AwningTeal", "M_Plrbx_TubeTeal", (0.02, 0.45, 0.48), 0.35, 0.0, 0.0),
    "tube_coral": (LX + "M_Lifex_AwningRed", "M_Plrbx_TubeCoral", (0.85, 0.30, 0.20), 0.35, 0.0, 0.0),
    "tube_sun": (LX + "M_Lifex_FruitYellow", "M_Plrbx_TubeSun", (0.95, 0.72, 0.10), 0.35, 0.0, 0.0),
    "tube_navy": (LX + "M_Lifex_UmbNavy", "M_Plrbx_TubeNavy", (0.04, 0.10, 0.34), 0.35, 0.0, 0.0),
    "candle": (LX + "M_Lifex_Candle", "M_Plrbx_Candle", (1.0, 0.75, 0.45), 0.5, 0.0, 3.0),
    "jet": ("/Game/City/Plazas/M_PLZ_Jet", "M_Plrbx_Jet", (0.55, 0.75, 0.85), 0.15, 0.0, 0.5),
    "bottle_amber": (LX + "M_Lifex_FruitYellow", "M_Plrbx_BottleAmber", (0.70, 0.38, 0.06), 0.15, 0.0, 0.3),
    "bottle_green": (LX + "M_Lifex_FruitGreen", "M_Plrbx_BottleGreen", (0.08, 0.32, 0.14), 0.15, 0.0, 0.2),
    "bottle_clear": (SF + "MI_SF_Panel_upper", "M_Plrbx_BottleClear", (0.60, 0.68, 0.70), 0.1, 0.0, 0.0),
    "hull_navy": (None, "M_Plrbx_HullNavy", (0.015, 0.045, 0.15), 0.18, 0.0, 0.0),
    "hull_teal": (None, "M_Plrbx_HullTeal", (0.008, 0.16, 0.17), 0.18, 0.0, 0.0),
    "marble": (None, "M_Plrbx_MarbleWhite", (0.87, 0.87, 0.84), 0.14, 0.0, 0.0),
    "sign_panel": (None, "M_Plrbx_SignPanel", (0.03, 0.04, 0.06), 0.35, 0.2, 0.15),
}
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

TUBES = ("tube_teal", "tube_coral", "tube_sun", "tube_navy")
RIVER_NAME = "The Bar Drift"
BAR_N_NAME = "DRIFT RAFT"
BAR_S_NAME = "PONTOON BAR"
RENTAL_NAME = "TUBE RENTAL"
WATER_PREFIXES = ("rsrx_", "amrsx_", "amwpx_", "hrsx_", "bchrx_", "rsrl_")

LOG = []
COUNT = {}
SKIPPED = []
RIDES = []
M = {}
POOL_PTS = []
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

RIM = 150.0
Z_STEP = 20.0
PLINTH_BELOW = 100.0
INSET = 1200.0
CHECK_H = 750.0
CHAN = 380.0
WALL = 60.0
WALL_H = 90.0
WL = 64.0
WIG = 70.0
WIDEN_N = 360.0
WIDEN_S = 340.0
BAR_PLATEAU = 560.0
BAR_TAPER = 860.0


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def make_mat(name, rgb, rough, metal, emit):
    """One flat material in ASSETS (this job's folder), made only when it does not exist yet."""
    path = ASSETS + "/" + name
    if eal.does_asset_exist(path):
        m = unreal.load_asset(path)
        if m is not None:
            return m
    m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not make material " + path)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception:
        pass
    try:
        m.set_editor_property("two_sided", True)
    except Exception:
        pass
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
    """Load existing materials where they exist, make the flat own-folder ones where they do not.
    Runs before anything belonging to this job is touched."""
    reused = made = 0
    for key, spec in MAT_SPEC.items():
        path, name, rgb, rough, metal, emit = spec
        mat = None
        if path and eal.does_asset_exist(path):
            mat = unreal.load_asset(path)
        if mat is None:
            log("material " + key + ": making " + name + " in " + ASSETS)
            mat = make_mat(name, rgb, rough, metal, emit)
            made += 1
        else:
            reused += 1
        M[key] = mat
    log("materials: " + str(reused) + " existing loaded, " + str(made) + " made in " + ASSETS)


def discover_resort_water():
    """Instance centres of resort/amenity water already in the level, to rank spots nearest first."""
    pts = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(WATER_PREFIXES) or "water" not in label.lower():
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            try:
                n = c.get_instance_count()
            except Exception:
                continue
            for i in range(n):
                try:
                    p = c.get_instance_transform(i, True).transform_location(unreal.Vector(0.0, 0.0, 0.0))
                except Exception:
                    continue
                pts.append((p.x, p.y))
    if len(pts) > 400:
        step = int(math.ceil(len(pts) / 400.0))
        pts = pts[::step]
    POOL_PTS.extend(pts)
    log("resort water in level: " + str(len(POOL_PTS)) + " centres"
        + (" (spots nearest one first)" if pts else "; none, interior spots first"))


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError("mesh did not load for " + label + ": " + mesh)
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    try:
        slot_mats = comp.get_materials()
    except Exception:
        slot_mats = [mat] if mat is not None else []
    for slot_mat in slot_mats:
        if slot_mat is None:
            continue
        base = slot_mat.get_base_material() if hasattr(slot_mat, "get_base_material") else None
        if base is None or base.get_path_name() in _flagged:
            continue
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:
            log("  note: ISM usage flag not set on " + base.get_name() + ": " + str(e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "water", "jet", "glass", "bulb", "candle", "uplight")


class Batch:
    """Queues instances by (part label, mesh, material key), plus signs and lights."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is None:
            mk = "-"
        elif mk not in MAT_SPEC:
            raise KeyError("material key " + repr(mk) + " is not in MAT_SPEC")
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
            ism_actor(label + "_" + mk + "_" + mesh.rsplit("/", 1)[-1], mesh,
                      None if mk == "-" else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced " + str(n) + " pieces in " + str(len(self.q)) + " actors; "
            + str(len(self.texts)) + " signs; " + str(len(self.lights)) + " lights")
        self.q, self.texts, self.lights = {}, [], []


_USED_LABELS = set()


def uniq(label):
    n, k = label, 2
    while n in _USED_LABELS:
        n = label + "_" + str(k)
        k += 1
    _USED_LABELS.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:
        log("  text alignment not set for " + label + ": " + str(e))
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def ride_mark(label, x, y, z):
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Rides")
    try:
        a.set_editor_property("tags", list(a.tags) + [unreal.Name("WurkRide")])
        log("  ride mark " + P + label + " tagged WurkRide at (" + format(x, ".0f") + "," + format(y, ".0f") + "," + format(z, ".0f") + ")")
    except Exception as e:
        log("  ride mark " + P + label + " (tag not set: " + str(e) + "; find it by label)")
    bump("ride marks")


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """Local frame: lx forward, ly left, z up from oz. Parts take z0..z1 unless named *c."""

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
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def at3(self, lx, ly, lz):
        x, y = self.world(lx, ly)
        return x, y, self.oz + lz


def rect_bounds(cx, cy, w, d, yaw):
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def half_extents(w, d, yaw):
    r = math.radians(yaw)
    return (abs(math.cos(r)) * w + abs(math.sin(r)) * d) / 2.0, (abs(math.sin(r)) * w + abs(math.cos(r)) * d) / 2.0


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=4):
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
            why = "ground varies more than " + format(slope, ".0f") + " cm"
        else:
            mn, mx = gs
            base = mx + Z_STEP
            x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
            why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + h)
            if why is None:
                return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": h,
                        "yaw": yaw, "block": block}
            why = "blocked by " + why
        reasons[why] = reasons.get(why, 0) + 1
    detail = "; ".join(k + " (" + str(v) + " spots)" for k, v in sorted(reasons.items())) or "no spot"
    log("skip " + what + ": tried " + str(tries) + " spots: " + detail)
    return None


def claim_site(clear, s, margin=0.0):
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * (RIM + margin), s["d"] + 2 * (RIM + margin), s["yaw"])
    clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


def site_frame(b, s):
    return Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])


def plinth(f, s):
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    f.box("plinth", "plinth", 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -6.0, w, d)
    f.box("plinth_cap", "plinth_cap", 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


def steps_down(f, clear, s, side_y, width, lx=0.0, what="steps"):
    sgn = -1.0 if side_y < 0 else 1.0
    edge = sgn * (s["d"] / 2.0 + RIM)
    gz = None
    n = run = 0
    foot = edge + sgn * 120.0
    for _ in range(6):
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
        log("  " + what + ": ground falls " + format(drop, ".0f") + " cm, more than 24 risers; skipped")
        SKIPPED.append(what)
        return 0
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    zlo = gz
    for k in range(5):
        x, y = f.world(lx, edge + sgn * run * k / 4.0)
        g = clear.ground(x, y)
        if g is not None:
            zlo = min(zlo, g)
    x0, x1, y0, y1 = rect_bounds(*f.world(lx, edge + sgn * (run / 2.0 + 2.0)), width + 40.0, run - 4.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, zlo - 30.0, s["base"], margin=0.0, what=what):
        return 0
    for k in range(n - 1):
        ly = edge + sgn * (34.0 * k + 17.0)
        f.box("step", "plinth_cap", lx, ly, zlo - s["base"] - 30.0, -rise * (k + 1), width, 34.0)
    for sx in (-1.0, 1.0):
        f.box("step_cheek", "plinth", lx + sx * (width / 2.0 + 20.0), edge + sgn * run / 2.0, zlo - s["base"] - 30.0,
              8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, zlo - 30.0, s["base"])
    bump("step flights down from plinth")
    return n


def gen_spots(blocks, w, d, kind):
    rng = random.Random(OP.seed("par_lazy_river_bars-" + kind))
    spots = []
    step = 600.0
    for block in blocks:
        x0, x1, y0, y1 = OP.block(block)
        reach = max(w, d) / 2.0 + RIM + INSET
        cx = x0 + reach
        while cx <= x1 - reach:
            cy = y0 + reach
            while cy <= y1 - reach:
                edges = ((x1 - cx, 0.0), (y1 - cy, 90.0), (cx - x0, 180.0), (cy - y0, 270.0))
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


def rect_ring(f, label, mk, x0, x1, y0, y1, z0, z1, t):
    f.box(label, mk, (x0 + x1) / 2.0, y0 + t / 2.0, z0, z1, x1 - x0, t)
    f.box(label, mk, (x0 + x1) / 2.0, y1 - t / 2.0, z0, z1, x1 - x0, t)
    f.box(label, mk, x0 + t / 2.0, (y0 + y1) / 2.0, z0, z1, t, (y1 - y0) - 2.0 * t)
    f.box(label, mk, x1 - t / 2.0, (y0 + y1) / 2.0, z0, z1, t, (y1 - y0) - 2.0 * t)


def palm(f, rng, lx, ly, z0, h, uplight=True):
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
    f.ell("shrub", "leaf", lx, ly, z0 + h * 0.42, h * 0.55, h * 0.5, h * 0.45)
    f.ell("shrub", "leaf", lx + h * 0.3, ly + h * 0.18, z0 + h * 0.62, h * 0.36, h * 0.34, h * 0.32)
    f.ell("shrub", "leaf", lx - h * 0.32, ly - h * 0.15, z0 + h * 0.6, h * 0.34, h * 0.36, h * 0.3)
    bump("shrubs")


def planter(f, lx, ly, yaw, length, width, kind="shrub", rng=None, z0=0.0):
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
            if i % 2 == 0:
                pf.ell("planter_flower", flowers[i % 3], x + 16.0, -width * 0.3, 112.0, 13.0, 11.0, 9.0)
    bump("planters")


def lounger(f, lx, ly, z0, face_yaw, cushion="awning_cream"):
    lf = f.sub(lx, ly, face_yaw, z=z0)
    for u in (-68.0, 68.0):
        for v in (-24.0, 24.0):
            lf.box("lounger_leg", "black", u, v, 0.0, 30.0, 6.0, 6.0)
    lf.box("lounger_frame", "black", 0.0, 0.0, 30.0, 38.0, 176.0, 64.0)
    lf.box("lounger_pad", cushion, 6.0, 0.0, 38.0, 48.0, 164.0, 58.0)
    lf.box("lounger_back", cushion, -82.0, 0.0, 38.0, 66.0, 14.0, 58.0)
    lf.box("lounger_back", cushion, -90.0, 0.0, 66.0, 94.0, 14.0, 58.0)
    lf.box("lounger_towel", "white_panel", 34.0, 0.0, 48.0, 51.0, 100.0, 40.0)
    bump("loungers")


def umbrella(f, lx, ly, z0, mk="umbrella"):
    f.cyl("umb_base", "black", lx, ly, z0, z0 + 9.0, 26.0)
    f.cyl("umb_pole", "black", lx, ly, z0 + 9.0, z0 + 242.0, 2.5)
    f.cone("umb_canopy", mk, lx, ly, z0 + 242.0, z0 + 296.0, 145.0)
    f.ell("umb_finial", "black", lx, ly, z0 + 300.0, 5.0, 5.0, 5.0)
    bump("umbrellas")


def bench(f, lx, ly, z0, face_yaw):
    bf = f.sub(lx, ly, face_yaw + 180.0, z=z0)
    for k in range(3):
        bf.box("bench_seat", "steel", -16.0 + k * 13.0, 0.0, 42.0, 46.0, 10.0, 180.0)
    for k in range(2):
        bf.box("bench_back", "steel", 21.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-78.0, 78.0):
        bf.box("bench_leg", "black", -14.0, sy, 0.0, 42.0, 7.0, 7.0)
        bf.box("bench_post", "black", 28.0, sy, 0.0, 82.0, 7.0, 7.0)
        bf.box("bench_rail", "black", 0.0, sy, 38.0, 44.0, 52.0, 6.0)
    bump("benches")


def cafe_set(f, lx, ly, z0, chairs=2):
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
        cf = f.sub(cx, cy, a + 180.0, z=z0)
        cf.box("cafe_chair_seat", "black", 0.0, 0.0, 0.0, 44.0, 42.0, 42.0)
        cf.box("cafe_chair_back", "black", -20.0, 0.0, 44.0, 86.0, 3.0, 40.0)
        for dx, dy in ((-17.0, -17.0), (-17.0, 17.0), (17.0, -17.0), (17.0, 17.0)):
            cf.box("cafe_chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    bump("cafe sets")


def lifeguard(f, lx, ly, z0, face_yaw):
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
    mks = ("bottle_amber", "bottle_green", "bottle_clear")
    for i in range(n):
        y = -length / 2.0 + length * (i + 0.5) / n
        bf.cyl("bottle", rng.choice(mks), lx, y, z0, z0 + rng.uniform(24.0, 32.0), 3.2)
    bump("bottles")


def fire_pit(f, lx, ly, z0):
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
    for k in range(10):
        a = yaw0 + k * 36.0 + 18.0
        cx, cy = rel(lx, ly, a, 60.0, 0.0)
        f.ell("tube", mk, cx, cy, zc, 36.0, 34.0, 22.0, yaw=a)
    bump("floating tubes")


def tube_ring_xz(f, mk, cx, cy, cz, r=58.0):
    """A tube ring hanging in the lx-z plane (for the rental racks)."""
    for k in range(10):
        a = math.radians(k * 36.0 + 18.0)
        f.ell("tube_ring", mk, cx + r * math.cos(a), cy, cz + r * math.sin(a), 34.0, 22.0, 30.0, yaw=k * 36.0)
    bump("rack tubes")


def life_ring_yz(f, mk, cx, cy, cz, r=30.0):
    """A life ring in the ly-z plane at fixed lx (hung on a canopy post)."""
    for k in range(8):
        a = math.radians(k * 45.0 + 22.0)
        f.ell("life_ring", mk, cx, cy + r * math.cos(a), cz + r * math.sin(a), 15.0, 15.0, 15.0)
    bump("life rings")


def festoon(b, p0, p1, sag=55.0, step=270.0):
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


def floating_bar(f, rng, cx, cy, outward_yaw, length, width, widen, name, hull_mk, canvas_mk):
    """A floating bar raft moored in a widened bar bay at a straight's centre point (cx, cy).
    bf +lx points outward (away from the island), +ly along the channel. The raft sits against
    the bay's outer wall with its lane face near the normal channel edge, so the float lane on
    the island side stays open. Deck top is 94; the water surface WL is 64."""
    bf = f.sub(cx, cy, yaw=outward_yaw, z=0.0)
    rcx = CHAN / 2.0 + widen - width / 2.0 - 24.0
    deck_top = 94.0
    lane = rcx - width / 2.0
    cnt_len = length * 0.62
    for sgn in (-1.0, 1.0):
        bf.box("bar_pontoon", hull_mk, rcx + sgn * 115.0, 0.0, 14.0, 80.0, 66.0, length - 36.0)
    bf.box("bar_deck", "deck", rcx, 0.0, 80.0, deck_top, width, length)
    bf.box("bar_rub", "black", lane - 2.0, 0.0, 58.0, 82.0, 14.0, length - 20.0)
    bf.box("bar_deck_trim", "steel", lane + 10.0, 0.0, deck_top, deck_top + 6.0, 20.0, length - 16.0)
    bf.box("bar_body", "stone_cream", rcx + 6.0, 0.0, deck_top, deck_top + 76.0, 150.0, cnt_len)
    bf.box("bar_top", "marble", rcx, 0.0, deck_top + 76.0, deck_top + 86.0, 196.0, cnt_len + 28.0)
    bf.box("bar_plinth", "black", rcx + 6.0, 0.0, deck_top, deck_top + 10.0, 138.0, cnt_len - 8.0)
    face = rcx - 69.0
    bf.text("bar_name", name, face - 5.0, 0.0, deck_top + 52.0, 24.0, (255, 238, 205), yaw=180.0)
    bf.box("bar_shelf", "dark_metal", rcx + 118.0, 0.0, deck_top + 48.0, deck_top + 56.0, 26.0, length * 0.5 - 40.0)
    bottles(bf, rng, rcx + 118.0, deck_top + 56.0, length * 0.5 - 70.0, n=max(4, int(length // 180.0)))
    bf.box("bar_footrail", "brass", face - 24.0, 0.0, deck_top + 6.0, deck_top + 10.0, 5.0, cnt_len - 30.0)
    for u in (-cnt_len / 2.0 + 60.0, 0.0, cnt_len / 2.0 - 60.0):
        bf.box("bar_rail_bracket", "brass", face - 14.0, u, deck_top + 6.0, deck_top + 10.0, 20.0, 5.0)
    for i, u in enumerate((-length * 0.18, 0.0, length * 0.18)):
        bf.cyl("bar_glass", "bottle_clear", face - 12.0, u, deck_top + 86.0, deck_top + 98.0, 4.0)
    n_stool = max(3, int(cnt_len // 170.0))
    for i in range(n_stool):
        u = -cnt_len / 2.0 + cnt_len * (i + 0.5) / n_stool
        bf.cyl("bar_stool_seat", "dark_metal", lane - 62.0, u, 56.0, 66.0, 22.0)
        bf.cyl("bar_stool_stem", "steel", lane - 62.0, u, 18.0, 56.0, 3.0)
        bf.cyl("bar_stool_foot", "dark_metal", lane - 62.0, u, 12.0, 18.0, 16.0)
    for k in range(3):
        u = -length / 2.0 + length * (k + 0.5) / 3.0
        bf.cyl("bar_fender", "black", lane - 12.0, u, 36.0, 84.0, 9.0)
    for sx_ in (-1.0, 1.0):
        for sy_ in (-1.0, 1.0):
            bf.cyl("bar_pile", "dark_metal", rcx + sx_ * (width / 2.0 + 12.0), sy_ * (length / 2.0 + 18.0),
                   12.0, deck_top + 36.0, 7.0)
            bf.box("bar_post", "steel", rcx + sx_ * (width / 2.0 - 22.0), sy_ * (length / 2.0 - 28.0),
                   deck_top, deck_top + 208.0, 9.0, 9.0)
    bf.box("bar_canopy", canvas_mk, rcx, 0.0, deck_top + 208.0, deck_top + 218.0, width + 56.0, length + 36.0)
    bf.box("bar_fascia", "dark_metal", lane - 26.0, 0.0, deck_top + 196.0, deck_top + 208.0, 6.0, length + 36.0)
    for i in range(3):
        u = -cnt_len / 3.0 + i * cnt_len / 3.0
        bf.cyl("bar_pendant_rod", "black", rcx - 30.0, u, deck_top + 120.0, deck_top + 208.0, 2.0)
        bf.ell("bar_pendant", "bulb", rcx - 30.0, u, deck_top + 110.0, 10.0, 10.0, 12.0)
    life_ring_yz(bf, "tube_coral", lane + 8.0, length / 2.0 - 28.0, deck_top + 150.0, r=30.0)
    bf.light("bar_light", rcx, 0.0, deck_top + 170.0, 340.0, 900.0)
    bump("floating bars")


def tube_rack(f, cx, cy, mk_a, mk_b):
    """A steel rack with tube rings hanging on two rails, facing the channel (+ly)."""
    rf = f.sub(cx, cy, 0.0)
    for sgn in (-1.0, 1.0):
        rf.box("rack_upright", "steel", sgn * 190.0, 0.0, 7.0, 247.0, 10.0, 10.0)
        rf.box("rack_foot", "dark_metal", sgn * 190.0, 0.0, 7.0, 15.0, 60.0, 44.0)
    for zi, rail_z in enumerate((150.0, 228.0)):
        rf.box("rack_rail", "steel", 0.0, 0.0, rail_z - 4.0, rail_z + 4.0, 400.0, 6.0)
        for j, tx in enumerate((-130.0, 0.0, 130.0)):
            tube_ring_xz(rf, (mk_a, mk_b)[(zi + j) % 2], tx, 8.0, rail_z - 62.0, r=58.0)
    bump("tube racks")


def tube_rental(f, rng, cx, cy):
    """The tube rental kiosk on the south deck: +lx along the channel, +ly toward the water."""
    rf = f.sub(cx, cy, 0.0)
    rf.box("rental_floor", "plinth_cap", 0.0, 0.0, 0.5, 7.0, 760.0, 380.0)
    rf.box("rental_back", "stone_cream", 0.0, -170.0, 7.0, 237.0, 660.0, 14.0)
    for sgn in (-1.0, 1.0):
        rf.box("rental_side", "stone_cream", sgn * 323.0, -62.0, 7.0, 237.0, 14.0, 220.0)
    rf.box("rental_counter", "stone_cream", 0.0, 138.0, 7.0, 111.0, 660.0, 74.0)
    rf.box("rental_top", "marble", 0.0, 132.0, 111.0, 121.0, 740.0, 112.0)
    rf.box("rental_front", "dark_metal", 0.0, 179.0, 20.0, 104.0, 8.0, 600.0)
    rf.text("rental_name", RENTAL_NAME, 0.0, 188.0, 84.0, 26.0, (255, 238, 205), yaw=90.0)
    mks = ("bottle_amber", "bottle_green", "bottle_clear")
    for zi, shelf_z in enumerate((128.0, 178.0)):
        rf.box("rental_shelf", "dark_metal", 0.0, -148.0, shelf_z, shelf_z + 8.0, 560.0, 26.0)
        for i in range(9):
            rf.cyl("rental_bottle", mks[(i + zi) % 3], -240.0 + i * 60.0, -148.0,
                   shelf_z + 8.0, shelf_z + 8.0 + rng.uniform(24.0, 32.0), 3.4)
    for sgn in (-1.0, 1.0):
        rf.box("rental_post", "dark_metal", sgn * 330.0, 168.0, 7.0, 267.0, 11.0, 11.0)
    rf.box("rental_canopy", "awning_teal", 0.0, 10.0, 257.0, 269.0, 800.0, 470.0)
    rf.box("rental_fascia", "dark_metal", 0.0, 241.0, 245.0, 257.0, 800.0, 6.0)
    rf.box("rental_board", "sign_panel", 0.0, 168.0, 196.0, 236.0, 520.0, 8.0)
    rf.text("rental_board_text", "TUBES - FLOAT ALL DAY", 0.0, 176.0, 216.0, 17.0, (255, 238, 205), yaw=90.0)
    for i in range(3):
        u = -220.0 + i * 220.0
        rf.cyl("rental_pendant_rod", "black", u, 150.0, 170.0, 257.0, 2.0)
        rf.ell("rental_pendant", "bulb", u, 150.0, 160.0, 10.0, 10.0, 12.0)
    life_ring_yz(rf, "tube_sun", 314.0, 168.0, 170.0, r=30.0)
    qx = (-220.0, -70.0, 80.0, 230.0)
    for px in qx:
        rf.cyl("queue_post", "steel", px, 210.0, 7.0, 95.0, 3.5)
        rf.ell("queue_ball", "brass", px, 210.0, 99.0, 6.0, 6.0, 6.0)
    for a, bq in zip(qx, qx[1:]):
        rf.box("queue_rope", "awning_navy", (a + bq) / 2.0, 210.0, 84.0, 90.0, bq - a, 5.0)
    rf.light("rental_light", 0.0, 60.0, 210.0, 320.0, 850.0)
    bump("tube rental kiosks")


def canal_geometry(w, d, rng):
    ry = d / 2.0 - 850.0
    sx = w / 2.0 - ry - 450.0
    phase_n = rng.uniform(0.0, 6.28)
    phase_s = rng.uniform(0.0, 6.28)
    ns, ne = 18, 14
    pts = []
    for i in range(ns + 1):
        t = i / float(ns)
        pts.append((-sx + 2.0 * sx * t, ry + WIG * math.sin(2.0 * math.pi * t + phase_n) * math.sin(math.pi * t)))
    for j in range(1, ne):
        a = math.pi / 2.0 - math.pi * j / ne
        r = ry + 40.0 * math.sin(math.pi * j / ne)
        pts.append((sx + r * math.cos(a), r * math.sin(a)))
    for k in range(0, ns + 1):
        t = k / float(ns)
        pts.append((sx - 2.0 * sx * t, -ry - WIG * math.sin(2.0 * math.pi * t + phase_s) * math.sin(math.pi * t)))
    for j in range(1, ne):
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


def build_river(b, clear, s, rng):
    """The second lazy river on its plinth: widened bar bays with two floating raft bars, the
    tube rental kiosk and racks on the south deck, entry steps, tubes on the water, a garden
    island, two end bridges and deck furniture. Records its centreline for job 290."""
    f = site_frame(b, s)
    w, d = s["w"], s["d"]
    plinth(f, s)
    geom = canal_geometry(w, d, rng)
    pts, sx, ry, _, _ = geom
    nseg = len(pts)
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

    def widen_at(mx, my):
        for cx0, side, wm in ((bar_n_x, 1.0, WIDEN_N), (bar_s_x, -1.0, WIDEN_S)):
            if (side > 0 and my > 0.8 * ry) or (side < 0 and my < -0.8 * ry):
                dd = abs(mx - cx0)
                if dd < BAR_PLATEAU:
                    return wm
                if dd < BAR_TAPER:
                    t = (dd - BAR_PLATEAU) / (BAR_TAPER - BAR_PLATEAU)
                    return wm * (0.5 + 0.5 * math.cos(math.pi * t))
        return 0.0

    for i in range(nseg):
        ax, ay = pts[i]
        bx, by = pts[(i + 1) % nseg]
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        yaw = math.degrees(math.atan2(by - ay, bx - ax))
        seg = math.hypot(bx - ax, by - ay) + 12.0
        nx, ny = -(by - ay), (bx - ax)
        nl = math.hypot(nx, ny) or 1.0
        nx, ny = nx / nl, ny / nl
        if nx * mx + ny * my < 0:
            nx, ny = -nx, -ny
        widen = widen_at(mx, my)
        entry_seg = my < -0.8 * ry and abs(mx) < 120.0
        f.boxc("river_bed", "basin_floor", mx + nx * widen / 2.0, my + ny * widen / 2.0, 6.0,
               seg, CHAN + widen + 2 * WALL + 40.0, 12.0, yaw=yaw)
        f.boxc("river_water", "pool_water", mx + nx * widen / 2.0, my + ny * widen / 2.0, (12.0 + WL) / 2.0,
               seg, CHAN + widen, WL - 12.0, yaw=yaw)
        for sgn in (-1.0, 1.0):
            if sgn > 0 and entry_seg:
                continue
            off = CHAN / 2.0 + (widen if sgn > 0 else 0.0) + WALL / 2.0
            f.boxc("river_wall", "basin_wall", mx + nx * sgn * off, my + ny * sgn * off,
                   WALL_H / 2.0, seg, WALL, WALL_H, yaw=yaw)
            coff = CHAN / 2.0 + (widen if sgn > 0 else 0.0) + WALL + 22.0
            f.boxc("river_coping", "coping", mx + nx * sgn * coff, my + ny * sgn * coff,
                   WALL_H + 3.0, seg, 92.0, 6.0, yaw=yaw)
    bump("channel segments", nseg)

    def bar_outward(i):
        ax, ay = pts[i]
        bx, by = pts[(i + 1) % nseg]
        nx, ny = -(by - ay), (bx - ax)
        if nx * ax + ny * ay < 0:
            nx, ny = -nx, -ny
        return math.degrees(math.atan2(ny, nx))

    raft_n_len = min(1040.0, 2.0 * BAR_PLATEAU - 80.0)
    raft_s_len = min(920.0, 2.0 * BAR_PLATEAU - 200.0)
    floating_bar(f, rng, bar_n_x, north_y(geom, bar_n_x), bar_outward(bar_n_i),
                 raft_n_len, 340.0, WIDEN_N, BAR_N_NAME, "hull_navy", "awning_cream")
    floating_bar(f, rng, bar_s_x, south_y(geom, bar_s_x), bar_outward(bar_s_i),
                 raft_s_len, 320.0, WIDEN_S, BAR_S_NAME, "hull_teal", "awning_teal")
    ef = f.sub(ex, ey, yaw=bar_outward(entry_i))
    for off, top in ((CHAN / 2.0 + WALL + 22.0, 86.0), (CHAN / 2.0 + WALL + 66.0, 58.0),
                     (CHAN / 2.0 + WALL + 110.0, 30.0)):
        ef.box("entry_step", "plinth_cap", off, 0.0, 0.5, top, 44.0, 250.0)
    for off, top in ((CHAN / 2.0 - 22.0, 62.0), (CHAN / 2.0 - 66.0, 40.0)):
        ef.box("entry_step_dn", "basin_floor", off, 0.0, 12.0, top, 44.0, 250.0)
    for sgn in (-1.0, 1.0):
        ef.box("entry_cheek", "basin_wall", CHAN / 2.0, sgn * 152.0, 0.5, 72.0, CHAN + 2 * WALL - 60.0, 34.0)
    for sgn in (-1.0, 1.0):
        ef.box("entry_rail_post", "steel", CHAN / 2.0 + WALL + 110.0, sgn * 120.0, 30.0, 118.0, 5.0, 5.0)
        ef.box("entry_rail_post", "steel", CHAN / 2.0 + WALL + 22.0, sgn * 120.0, 86.0, 174.0, 5.0, 5.0)
        ef.box("entry_rail_post", "steel", CHAN / 2.0 - 22.0, sgn * 120.0, 62.0, 150.0, 5.0, 5.0)
    bump("entry bays")
    inner_r = ry - CHAN / 2.0 - WALL
    ihx = sx + 0.55 * inner_r
    ihy = 0.62 * inner_r
    f.box("garden_lawn", "lawn", 0.0, 0.0, 0.5, 9.0, 2 * ihx, 2 * ihy)
    rect_ring(f, "garden_edge", "coping", -ihx - 7.0, ihx + 7.0, -ihy - 7.0, ihy + 7.0, 0.5, 12.0, 14.0)
    fr = min(260.0, ihy - 80.0)
    f.box("garden_path", "deck", (fr + 18.0 + ihx) / 2.0, 0.0, 9.0, 9.6, ihx - fr - 18.0, 170.0)
    f.box("garden_path", "deck", -(fr + 18.0 + ihx) / 2.0, 0.0, 9.0, 9.6, ihx - fr - 18.0, 170.0)
    f.box("garden_path", "deck", 0.0, (fr + 18.0 + ihy) / 2.0, 9.0, 9.6, 170.0, ihy - fr - 18.0)
    f.box("garden_path", "deck", 0.0, -(fr + 18.0 + ihy) / 2.0, 9.0, 9.6, 170.0, ihy - fr - 18.0)
    for k in range(12):
        a = k * 30.0
        cx, cy = rel(0.0, 0.0, a, fr, 0.0)
        f.boxc("fountain_ring", "basin_wall", cx, cy, 9.0 + 21.5, 2.0 * math.pi * fr / 12.0 + 8.0, 36.0, 43.0,
               yaw=a + 90.0)
    f.cyl("fountain_water", "pool_water", 0.0, 0.0, 30.0, 46.0, fr - 22.0)
    f.cyl("fountain_pedestal", "basin_wall", 0.0, 0.0, 9.0, 76.0, 28.0)
    f.cone("fountain_jet", "jet", 0.0, 0.0, 76.0, 118.0, 24.0)
    f.ell("fountain_splash", "jet", 0.0, 0.0, 122.0, 30.0, 30.0, 10.0)
    bump("garden fountains")
    plen = min(2400.0, 2 * ihx - 700.0)
    planter(f, 0.0, ihy - 85.0, 0.0, plen, 110.0, kind="shrub", z0=9.0)
    planter(f, 0.0, -(ihy - 85.0), 0.0, plen, 110.0, kind="shrub", z0=9.0)
    psize = min(300.0, ihy * 0.62)
    for pxs in (-1.0, 1.0):
        for pys in (-1.0, 1.0):
            planter(f, pxs * (ihx - 390.0), pys * ihy * 0.60, 0.0, psize, psize, kind="palm", rng=rng, z0=9.0)
    fire_pit(f, ihx * 0.62, 0.0, 9.6)
    cafe_set(f, -ihx * 0.62, 0.0, 9.6, chairs=2)
    if ihy >= 340.0:
        bench(f, -ihx * 0.48, ihy - 205.0, 9.0, 90.0)
        bench(f, ihx * 0.48, -(ihy - 205.0), 9.0, -90.0)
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
        for sx_ in (-1.0, 1.0):
            end = CHAN / 2.0 + 280.0
            for k, top in enumerate((86.0, 58.0, 30.0)):
                bf.box("bridge_step", "plinth_cap", sx_ * (end + 22.0 + 44.0 * k), 0.0, 0.5, top, 44.0, 220.0)
        bump("footbridges")
    tube_spots = [(north_idx[3], 0.0), (north_idx[16], 0.0), (south_idx[2], 0.0), (south_idx[15], 0.0),
                  (bar_n_i, -70.0), (bar_s_i, -70.0)]
    for j, (ti, inward) in enumerate(tube_spots):
        tx, ty = pts[ti]
        if inward:
            tl = math.hypot(tx, ty) or 1.0
            tx += tx / tl * inward
            ty += ty / tl * inward
        floating_tube(f, tx, ty, WL + 4.0, TUBES[j % len(TUBES)], yaw0=ti * 37.0)
    stack_x = -sx * 0.62
    for k in range(2):
        floating_tube(f, stack_x, south_y(geom, stack_x) - 430.0, 20.5 + k * 36.0,
                      ("tube_coral", "tube_teal")[k], yaw0=20.0 * k)
    rental_x = sx * 0.55
    rental_y = south_y(geom, rental_x) - 540.0
    tube_rental(f, rng, rental_x, rental_y)
    rack_w_x = rental_x - 560.0
    rack_e_x = rental_x + 560.0
    tube_rack(f, rack_w_x, south_y(geom, rack_w_x) - 540.0, "tube_coral", "tube_teal")
    tube_rack(f, rack_e_x, south_y(geom, rack_e_x) - 540.0, "tube_sun", "tube_navy")
    lx_n = -sx * 0.92
    lounger(f, lx_n, north_y(geom, lx_n) + 430.0, 0.5, -90.0, "awning_cream")
    umbrella(f, lx_n + 185.0, north_y(geom, lx_n) + 430.0, 0.5, "umbrella")
    bench(f, -sx * 0.55, north_y(geom, -sx * 0.55) + 430.0, 0.5, -90.0)
    cafe_set(f, sx + 450.0, -(ry + 430.0), 0.5, chairs=2)
    lifeguard(f, -sx * 0.75, south_y(geom, -sx * 0.75) - 430.0, 0.5, 90.0)
    for px_, py_ in ((sx + 650.0, ry + 430.0), (-(sx + 650.0), ry + 430.0),
                     (sx + 650.0, -(ry + 430.0)), (-(sx + 650.0), -(ry + 430.0))):
        lantern_post(f, px_, py_, 0.5)
    lantern_post(f, ihx * 0.30, 0.0, 9.6)
    lantern_post(f, -ihx * 0.30, 0.0, 9.6)
    for pxs in (-1.0, 1.0):
        for pys in (-1.0, 1.0):
            planter(f, pxs * (w / 2.0 - 360.0), pys * (d / 2.0 - 360.0), 0.0, 460.0, 460.0,
                    kind="palm", rng=rng, z0=0.5)
    tops = []
    for px_, py_ in ((w / 2.0 - 300.0, 900.0), (w / 2.0 - 300.0, -900.0), (-(w / 2.0 - 300.0), -900.0),
                     (-(w / 2.0 - 300.0), 900.0)):
        f.cyl("festoon_pole_base", "black", px_, py_, 0.5, 6.0, 13.0)
        f.cyl("festoon_pole", "black", px_, py_, 6.0, 380.0, 4.5)
        tops.append(f.at3(px_, py_, 380.0))
        bump("festoon poles")
    for i in range(4):
        festoon(b, tops[i], tops[(i + 1) % 4])
    entrance_sign(f, RIVER_NAME.upper(), -650.0, -(d / 2.0 - 320.0), -90.0)
    steps_down(f, clear, s, -1.0, 420.0, lx=650.0, what=RIVER_NAME + " plinth steps")
    f.light("river_light", 0.0, 0.0, 430.0, 500.0, 1500.0, rgb=(190, 225, 255))
    world = [f.world(px, py) + (f.oz + WL,) for (px, py) in pts]
    entry = f.world(ex, ey) + (f.oz + WL,)
    loop = [entry] + world + [entry]
    RIDES.append(("ride_0", {"job": "par_lazy_river_bars", "ride": P + "ride_0",
                             "label": P + "ride_0", "kind": "lazy_river_bars", "width": CHAN,
                             "points": [[round(v, 1) for v in p] for p in loop],
                             "top": [round(v, 1) for v in entry],
                             "exit": [round(v, 1) for v in entry]}))
    ride_mark("ride_0", entry[0], entry[1], entry[2] + 120.0)
    bump("lazy river bars")
    log("  lazy river '" + RIVER_NAME + "' (floating bars " + BAR_N_NAME + " / " + BAR_S_NAME
        + ", tube rental) on " + s["block"] + " at (" + format(s["cx"], ".0f") + ","
        + format(s["cy"], ".0f") + ") yaw " + format(s["yaw"], ".0f")
        + " (" + format(w / 100, ".0f") + " x " + format(d / 100, ".0f") + " m)")


def build_place(b, clear, blocks):
    sizes = [(6000.0, 3800.0), (5400.0, 3500.0), (4800.0, 3200.0)]
    for (w, d) in sizes:
        spots = gen_spots(blocks, w, d, "river0")
        s = find_site(clear, spots, w, d, CHECK_H,
                      "lazy river bars " + format(w / 100, ".0f") + " x " + format(d / 100, ".0f") + " m",
                      300.0, 220)
        if s is None:
            continue
        local = Batch()
        rng = random.Random(OP.seed("par_lazy_river_bars-" + s["block"] + "-"
                                    + format(s["cx"], ".0f") + "-" + format(s["cy"], ".0f")))
        rides_before = len(RIDES)
        try:
            build_river(local, clear, s, rng)
            claim_site(clear, s)
        except Exception as e:
            log("FAILED lazy river '" + RIVER_NAME + "' on " + s["block"] + ": " + str(e)
                + "\n" + traceback.format_exc()[-1500:])
            SKIPPED.append("lazy river '" + RIVER_NAME + "' (error)")
            del RIDES[rides_before:]
            clear.claim(*rect_bounds(s["cx"], s["cy"], s["w"] + 2 * RIM, s["d"] + 2 * RIM, s["yaw"]),
                        s["mn"] - PLINTH_BELOW, s["base"] + s["h"])
            return False
        b.merge(local)
        return True
    SKIPPED.append("lazy river bars (no clear spot)")
    return False


def write_rides():
    if not RIDES:
        log("rides: none built, no json written")
        return
    os.makedirs(RIDES_DIR, exist_ok=True)
    for label, js in RIDES:
        path = os.path.join(RIDES_DIR, P + label + ".json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(js, fh, indent=1)
        log("ride json: " + path + " (" + js["kind"] + ", " + str(len(js["points"])) + " points, width "
            + str(js["width"]) + ")")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


def run():
    build_materials()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed " + str(len(gone)) + " old " + P + "* actors (no other actor touched)")
    clear = CC.Clearance(own_prefix=P, log=log)
    discover_resort_water()
    batch = Batch()
    blocks = DP.theme_blocks("resort")
    log("district resort: blocks " + ", ".join(blocks))
    try:
        ok = build_place(batch, clear, blocks)
    except Exception as e:
        log("FAILED searching for the lazy river: " + str(e) + "\n" + traceback.format_exc()[-1500:])
        SKIPPED.append("lazy river bars (search error)")
        ok = False
    if not ok:
        log("no lazy river built (see skip lines above)")
    batch.flush()
    try:
        write_rides()
    except Exception as e:
        log("FAILED writing ride json: " + str(e) + "\n" + traceback.format_exc()[-1500:])
        SKIPPED.append("ride json (error)")
    log("placed: " + ", ".join(k + " " + str(v) for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + "; spots not clear: " + str(clear.skipped))


try:
    run()
except Exception as e:
    log("FAILED: " + str(e) + "\n" + traceback.format_exc()[-2000:])
try:
    write_log()
except Exception:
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
