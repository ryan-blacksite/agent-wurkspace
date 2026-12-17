"""amen_resort_r (SWARM.md job table, row 365, label prefix amrsx_, folder City/Amenities/Resort):
Lagoon Resort hotels and villas amenities (re-issued Dec 13 12:50 UTC: the earlier claim never
handed in, so this script starts fresh from main; there is no earlier amrsx_ draft to fix).

SWARM.md job table, row 365, word for word:
"| 365 | `amen_resort_r` | Apartment amenities (add-only): Lagoon Resort hotels and villas:
swim-up bars, private plunge pools at the villas, a slide tower from a hotel terrace into the
lagoon | `amrsx_` | `City/Amenities/Resort` | 198 (PC order |
open (re-issued Dec 13 12:50 UTC: the earlier claim never handed in) |"

Ryan's apartment rule, word for word (SWARM.md, top of file, Dec 13): "Apartments can't be normal
apartments... they have to be fucking awesome to explore and have absurd amenities like
lagunas/wave pools with beaches and water parks (that the user can actually go on). all the
ridiculous amenities of the top societies in the world. And everything beautiful! LFG"
(Ryan, Dec 13: "beaches ... with all kinds of nice beach side pools with bars in the pools".)

Governing rules (SWARM.md "Apartment amenities (290-299, 360-368, Dec 13)" and "Hangout layer"):
every rule of the hangout layer holds (additions only, destroy only your own prefix first,
city_clear.Clearance, no people, no real brands, logs, self-review passes, no final pass):
- Water that reads as water: the city's water material, tiled or stone pool edges, steps and
  ledges under the surface, sand beaches sloping into the water, wet-edge darkening. Never water
  hidden inside a solid deck (see fix 264: basins are walls round open water, never a slab over it).
- The amenities of the richest places: swim-up bars, private plunge pools, a slide tower with
  stairs to the top and a splash lagoon at the exit, cabanas, daybeds, fire pits, palms,
  lifeguard stands, beach-club lounges. Bright slide colours on a steel tower.
- Rides (for job 290): for the slide, its centreline is written to
  unreal/Content/Rides/amrsx_<n>.json (points in cm along the middle of the flume, flume width,
  top and exit points), and an actor labelled amrsx_ride_<n> with the tag WurkRide is put at the
  top of the slide. Making it rideable is the PC's job 290.

Where (checked at run time, nothing guessed): the fourteen resort blocks of
district_plan.theme_blocks("resort") (outskirts_plan DISTRICTS_RING3 "resort": columns E-K,
rows S9-S10). The script runs after job 198 (r3_resort, PC order), whose hotels, lagoon, cabana
rows, beach club, villas and parking already dress the district: it traces a 250 cm grid over
each block's buildable square (15 m EDGE_KEEP inside the block line) and keeps only points on a
trusted dry surface (resort paving/deck/lawn/plinth/lot/ground/landscape - never water or pool
surfaces, the lagoon, roofs, walls, glass, furniture, planting or lamps). For each planned piece
it tries grid centres nearest the block centre first (blocks nearest the district centre first,
rotated per piece so the park spreads), requiring every grid point under the plinth to be dry
and level (ground range at most 200 cm on the ungraded ring-3 land), then checks the whole box
with city_clear.Clearance.is_clear before building, and claims it after. A piece that fits
nowhere is logged and skipped; a district with no room logs that and ends cleanly.

What it builds (up to 9 places, each logged where it went or why not):
  1-3 SWIM-UP BARS ("THE PEARL DIVE", "SALT & STATIC", "THE WET EDGE"): an open-water pool
      with a bar-counter island rising from the pool floor, stools standing in the water on
      both sides, a back-bar on the deck with lit bottle shelves, a shade sail over deck
      seating, palms, loungers, a lit sign.
  4-7 VILLA PLUNGE COURTS ("VILLA ALBA", "VILLA NERISSA", "VILLA MARISOL", "VILLA CIELO"):
      a walled garden court with a gate opening, a private open-water plunge pool with entry
      steps and an underwater bench ledge, two loungers, a bistro set with an umbrella, an
      outdoor shower, a palm, a lit sign.
  8-9 SLIDE TOWERS ("TERRACE DROP", "LAGOON PLUNGE"): a steel slide tower with switchback
      stairs, a railed top platform beside a pergola-shaded hotel-terrace deck with loungers,
      one bright helical flume running down into its own open splash lagoon with a sand edge,
      queue rails, a lifeguard stand, palms, a lit sign. (Each a ride: centreline json +
      WurkRide actor.)

Every piece stands on its own stone plinth from under the lowest traced ground to a paved deck,
so nothing floats or sinks and no resort pool, lagoon, roof or furniture is ever covered: pool
basins are raised open basins on the deck (tiled floor on the deck top, four walls round open
water, coping ring - never a slab over the water), sand sits on the deck as an apron with a wet
band at the basin wall.

Safety: the only actors destroyed are amrsx_* from a previous run of this script (destroyed
after materials are loaded, so a missing material leaves the old build intact). Nothing
existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job. Repeated
parts are instanced (one InstancedStaticMeshComponent actor per part and material), signs are
lit TextRender actors, lights are shadowless point lights, and there are no people.

PHOTOREAL PASS 494 note: same prefix amrsx_, same folder, same piece centres and footprints,
same slide centreline points (the ride jsons are unchanged). What the pass fixed and raised:
- Plainly wrong, fixed: every pool basin sat BELOW the deck top inside the solid plinth deck,
  so the deck slab covered all the water. Basins are now open raised basins on the deck
  (tiled floor on the deck top, stone walls round open water, coping on the wall tops: the
  amen_estates pattern), centres and footprints unchanged, heights only. The counter island,
  its in-water stools and the underwater bench ledges now stand on the basin floor; the
  splash foam sits on the new water surface; the flume exits (centreline z 70) now drop
  18 cm into the splash water.
- Pool entry steps marched the wrong way (deepest tread at the deck edge, shallowest in mid
  pool, at all three pools). Rebuilt as interior steps down from the coping plus exterior
  steps up the outside wall, at the same pool edges; bench ledges moved flush to the pool
  walls they sit on; a steel pool ladder added at the swim-up and villa pools.
- Slide towers: the switchback stairs ran 4.8 m per flight and swung 5.6 m west through the
  terrace pergola roof. Flights now rise 1.5 m (2.4 m runs, staying beside the tower legs).
  The hotel terrace deck overlapped both splash pools (its stone, posts and roof crossed the
  basins); the terrace moved 600 cm north, clear of both pools and of the stair band (logged
  move; tower, flume path, queue rails and lifeguard spots unchanged). The first tower's sand
  apron ran 50 cm past the deck edge; it now stops at the deck. Platform floor is now dark
  steel with a slide-colour nosing, the legs gained diagonal braces, and the flume gained lip
  rails on its side walls.
- Real detail instead of blocks: hollow planters (walls, lip ring, recessed soil); loungers
  with a sloped segmented cushion back, lumbar pillow and side rails (was a stepped block
  back); slatted cafe chairs with back posts; parasol hubs and under-canopy ribs; stool
  underside discs and foot rings; glasses on the bar tops; back-bar bottles are now glass /
  blue / teal with necks under a lit shelf strip (they used to glow like bulbs); framed glass
  villa gates in the opening; the lifeguard GUARD text now sits on a fascia board under its
  canopy (it floated in mid-air); direct palms stand on stone-and-soil discs; the shade sail
  is now a plane through its four pole tops on base discs (it floated off the poles); the
  festoon helper, written but never called, now strings festoon lights over the swim-up cafe
  seating and the villa bistro corner.
- Datum fixes: villa gate text sat on the lintel face (now 4 cm in front) and its globe
  lanterns floated 2 cm over the gate posts; sign posts now run to the top of their panels.
  Villa loungers turned to face their pool. The outdoor shower's solid water column is now
  thin falling strands over a splash disc. Wet-sand band is dark grey now (no browns), and
  the unused fabric_navy / slide_sun materials are dropped. No people, no real brands.
Model: Muse Ember 1.1 Free (photoreal pass 494 on amen_resort_r.py, job 365, by Muse Spark;
the pass is by a different family as SWARM.md asks).

Run in the live editor (PC session only, after job 198 r3_resort):
    py "Scripts/amen_resort_r.py"
Log: amen_resort_r.txt next to this script. Safe to re-run (destroys only amrsx_* first).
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
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "amrsx_"
FOLDER = "City/Amenities/Resort"
GAME = "/Game/City/Amenities/Resort"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

INNER_HALF = 3000.0      # buildable square half-size: 90 m block less OP.EDGE_KEEP (1500) a side
RIM = 100.0              # plinth rim past the footprint, each side (checked and claimed too)
GRID = 250.0             # pre-scan grid pitch (cm)
MAX_RANGE = 200.0        # max ground height range under a plinth (cm, ring-3 land is ungraded)
WARM = (255, 205, 150)
MAX_LIGHTS = 30

L = []
CNT = {}
TEXTS = []               # (label, text, x, y, z, yaw, size) spawned after the flush
LIGHTS = []              # (label, x, y, z, candela, radius, (r, g, b))
RIDES = []               # (n, name, width, [(x, y, z), ...]) written to Content/Rides + ride actors
M = {}
SKIPPED = []


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def tf(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def loc_xy(x, y, yaw, lx, ly):
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(label if label.startswith(P) else P + label)   # first: a failure below is still cleaned up
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m_ in enumerate(mat_list or []):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            base = _m.get_base_material()
            if base is not None:
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by (material key, mesh, shadow) in world space and flushes to ISM actors."""

    def __init__(self):
        self.q = {}

    def add(self, mk, mesh, t, shadow=True):
        e = self.q.setdefault((mk, mesh, shadow), [])
        e.append(t)

    def snapshot(self):
        return {k: len(v) for k, v in self.q.items()}

    def rollback(self, snap):
        for k in list(self.q):
            if k not in snap:
                del self.q[k]
            else:
                del self.q[k][snap[k]:]

    def box(self, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        """A box centred at (x, y, z), sizes in cm, never a zero-size piece."""
        if min(sx, sy, sz) < 0.5:
            return
        self.add(mk, CUBE, tf(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0), shadow)

    def cyl(self, mk, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.3:
            return
        self.add(mk, CYL, tf(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def sph(self, mk, x, y, z, rx, ry, rz, yaw=0.0, shadow=False):
        if min(rx, ry, rz) < 0.3:
            return
        self.add(mk, SPHERE, tf(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def cone(self, mk, x, y, z, r, h, yaw=0.0, shadow=True):
        if h < 0.5 or r < 0.3:
            return
        self.add(mk, CONE, tf(x, y, z, yaw, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def mesh(self, path, x, y, z, yaw=0.0, s=1.0, sy=None, sz=None, shadow=True):
        """An existing mesh with its own materials (mk None): palms and shrubs."""
        self.add(None, path, tf(x, y, z, yaw, 0.0, 0.0, s, s if sy is None else sy,
                                s if sz is None else sz), shadow)

    def bar(self, mk, x0, y0, z0, x1, y1, z1, thick, shadow=True):
        """A square-section bar from one world point to another (rails, braces)."""
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        horiz = math.hypot(dx, dy)
        ln = math.hypot(horiz, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx)) if horiz > 0.01 else 0.0
        pitch = -math.degrees(math.atan2(dz, horiz)) if horiz > 0.01 else (90.0 if dz < 0 else -90.0)
        self.box(mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                 ln, thick, thick, yaw=yaw, pitch=pitch, shadow=shadow)

    def flush(self):
        n = 0
        for (mk, mesh, shadow) in sorted(self.q, key=lambda k: (str(k[0]), k[1], k[2])):
            ts = self.q[(mk, mesh, shadow)]
            if not ts:
                continue
            short = mesh.split("/")[-1].replace("SM_", "")
            label = f"{mk or 'own'}_{short}" + ("" if shadow else "_ns")
            ism_actor(P + label, mesh, [M[mk]] if mk else [], ts, shadow)
            n += len(ts)
        k = len([1 for v in self.q.values() if v])
        self.q = {}
        return k, n


B = Batch()


# ------------------------------------------------------------------ materials
# reused materials (each checked with does_asset_exist before anything is destroyed) and the new
# ones made in GAME. Every reused path below was verified under unreal/Content/ on this branch.
REUSE = {
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "stone_light": "/Game/City/Storefronts/MI/MI_SF_StoneLight",
    "stone_white": "/Game/City/Storefronts/MI/MI_SF_PaleStone",
    "paver": "/Game/City/RealBuildings/M_RB_Pavers",
    "sand": "/Game/Bay/M_Bay_Sand",
    "water": "/Game/City/Plazas/M_PLZ_Water",
    "pool_floor": "/Game/City/Plazas/M_PLZ_White",
    "black": "/Game/City/StreetLife/M_Lifex_Black",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "brass": "/Game/City/Storefronts/MI/MI_SF_BrassGold",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "bulb_amber": "/Game/City/StreetLife/M_Lifex_BulbAmber",
    "table_top": "/Game/City/StreetLife/M_Lifex_TableTop",
    "glass": "/Game/City/Storefronts/MI/MI_SF_Glass",
}
NEW_MATS = {             # key: (asset name, rgb linear, rough, metal, emissive gain)
    "fabric_cream": ("M_Amrsx_FabricCream", (0.80, 0.78, 0.72), 0.90, 0.0, 0.0),
    "fabric_teal": ("M_Amrsx_FabricTeal", (0.02, 0.25, 0.27), 0.88, 0.0, 0.0),
    "cushion_white": ("M_Amrsx_CushionWhite", (0.83, 0.82, 0.79), 0.92, 0.0, 0.0),
    "cushion_teal": ("M_Amrsx_CushionTeal", (0.02, 0.20, 0.22), 0.92, 0.0, 0.0),
    "towel_white": ("M_Amrsx_TowelWhite", (0.86, 0.85, 0.82), 0.95, 0.0, 0.0),
    "dark_panel": ("M_Amrsx_DarkPanel", (0.018, 0.022, 0.028), 0.45, 0.2, 0.0),
    "white_paint": ("M_Amrsx_WhitePaint", (0.76, 0.76, 0.75), 0.55, 0.0, 0.0),
    "grey_base": ("M_Amrsx_GreyBase", (0.30, 0.30, 0.31), 0.80, 0.0, 0.0),
    "sand_wet": ("M_Amrsx_SandWet", (0.16, 0.17, 0.17), 0.45, 0.0, 0.0),
    "foam": ("M_Amrsx_Foam", (0.88, 0.90, 0.90), 0.95, 0.0, 0.0),
    "led_warm": ("M_Amrsx_LedWarm", (1.0, 0.62, 0.30), 0.40, 0.0, 6.0),
    "slide_coral": ("M_Amrsx_SlideCoral", (0.55, 0.06, 0.04), 0.35, 0.0, 0.15),
    "slide_blue": ("M_Amrsx_SlideBlue", (0.01, 0.12, 0.35), 0.35, 0.0, 0.15),
    "slide_teal": ("M_Amrsx_SlideTeal", (0.0, 0.28, 0.26), 0.35, 0.0, 0.15),
}


def make_mat(name, rgb, rough, metal, emit):
    path = f"{GAME}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: material {name}: used_with_instanced_static_meshes not set ({e})")
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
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


def load_materials():
    """Reuse first, make the rest in GAME. Runs before anything is destroyed: a missing reused
    asset stops the run with the previous build intact (RULES checklist item 8)."""
    for key, path in REUSE.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError(f"missing existing material (should be on main): {path}")
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError(f"existing material would not load: {path}")
        M[key] = mat
    for key, (name, rgb, rough, metal, emit) in NEW_MATS.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    for path, what in ((PALM, "palm mesh"), (SHRUB, "shrub mesh"), (CONE, "engine cone")):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing {what} (should be on main): {path}")
    log(f"materials: {len(REUSE)} reused from main, {len(NEW_MATS)} made in {GAME}")


# ------------------------------------------------------------------ local frame
class Frame:
    """A piece frame: lx forward (the way the piece faces), ly left, lz up from the deck top (oz)."""

    def __init__(self, cx, cy, oz, yaw):
        self.cx, self.cy, self.oz, self.yaw = float(cx), float(cy), float(oz), float(yaw)

    def at(self, lx, ly):
        return loc_xy(self.cx, self.cy, self.yaw, lx, ly)

    def at3(self, lx, ly, lz):
        x, y = self.at(lx, ly)
        return x, y, self.oz + lz

    def sub(self, lx, ly, dyaw=0.0, dz=0.0):
        x, y = self.at(lx, ly)
        return Frame(x, y, self.oz + dz, self.yaw + dyaw)

    def box(self, mk, lx, ly, z0, sx, sy, sz, dyaw=0.0, shadow=True, pitch=0.0, roll=0.0):
        """A box from local z0 up sz, centred at (lx, ly), sx along the frame's forward, sy across."""
        if min(sx, sy, sz) < 0.5:
            return
        x, y = self.at(lx, ly)
        B.box(mk, x, y, self.oz + z0 + sz / 2.0, sx, sy, sz, yaw=self.yaw + dyaw,
              pitch=pitch, roll=roll, shadow=shadow)

    def cyl(self, mk, lx, ly, z0, z1, r, shadow=True):
        x, y = self.at(lx, ly)
        B.cyl(mk, x, y, self.oz + z0, self.oz + z1, r, shadow)

    def sph(self, mk, lx, ly, zc, rx, ry, rz, dyaw=0.0, shadow=False):
        x, y = self.at(lx, ly)
        B.sph(mk, x, y, self.oz + zc, rx, ry, rz, yaw=self.yaw + dyaw, shadow=shadow)

    def cone(self, mk, lx, ly, zc, r, h, dyaw=0.0, shadow=True):
        x, y = self.at(lx, ly)
        B.cone(mk, x, y, self.oz + zc, r, h, yaw=self.yaw + dyaw, shadow=shadow)

    def palm(self, lx, ly, yaw_deg, s=0.9, z0=0.0):
        x, y = self.at(lx, ly)
        B.mesh(PALM, x, y, self.oz + z0, yaw=yaw_deg, s=s)
        bump("palms")

    def shrub(self, lx, ly, yaw_deg, s=1.3, z0=0.0):
        x, y = self.at(lx, ly)
        B.mesh(SHRUB, x, y, self.oz + z0, yaw=yaw_deg, s=s)
        bump("shrubs")

    def text(self, label, txt, lx, ly, lz, size, dyaw=0.0):
        x, y = self.at(lx, ly)
        TEXTS.append((label, txt, x, y, self.oz + lz, self.yaw + dyaw, size))

    def light(self, label, lx, ly, lz, cd, radius, color=WARM):
        x, y = self.at(lx, ly)
        LIGHTS.append((label, x, y, self.oz + lz, cd, radius, color))


# ------------------------------------------------------------------ festoon wires (world space)
def festoon(p0, p1, sag=60.0, step=260.0):
    """A sagging wire with warm bulbs between two world points (hangs above head height)."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        hl = math.hypot(c[0] - a[0], c[1] - a[1])
        if hl < 0.5:
            continue
        B.box("black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, c[2] - a[2]), 1.2, 1.2, math.degrees(math.atan2(c[1] - a[1], c[0] - a[0])),
              -math.degrees(math.atan2(c[2] - a[2], hl)), 0.0, False)
    for p in pts[1:-1]:
        B.cyl("black", p[0], p[1], p[2] - 8.0, p[2] - 3.0, 1.5, False)
        B.sph("bulb", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


def string_poles(f, corners, pole_h=320.0):
    """Poles at the (lx, ly) corners with sagging festoon wires looped corner to corner."""
    tops = []
    for (lx, ly) in corners:
        f.cyl("black", lx, ly, 0.0, 5.0, 12.0)
        f.cyl("black", lx, ly, 5.0, pole_h, 4.0)
        bump("string poles")
        tops.append(f.at3(lx, ly, pole_h - 6.0))
    for i in range(len(tops)):
        festoon(tops[i], tops[(i + 1) % len(tops)], sag=min(38.0, math.dist(tops[i], tops[(i + 1) % len(tops)]) * 0.045))


# ------------------------------------------------------------------ shared pieces (all in a Frame)
def planter(f, lx, ly, dyaw, kind):
    """A hollow stone planter 180 long (v) x 64 deep (u): base slab, four walls, a lip ring and
    soil recessed below the lip; kind 'palm' or 'shrub' (plants stand on the soil top, z 44)."""
    pf = f.sub(lx, ly, dyaw)
    pf.box("planter", 0.0, 0.0, 0.0, 64.0, 180.0, 6.0)
    for sgn in (-1.0, 1.0):
        pf.box("planter", sgn * 26.0, 0.0, 6.0, 12.0, 180.0, 38.0)
        pf.box("planter", 0.0, sgn * 84.0, 6.0, 40.0, 12.0, 38.0)
        pf.box("planter", sgn * 30.0, 0.0, 44.0, 16.0, 192.0, 6.0)
        pf.box("planter", 0.0, sgn * 88.0, 44.0, 44.0, 16.0, 6.0)
    pf.box("soil", 0.0, 0.0, 38.0, 40.0, 156.0, 6.0, shadow=False)
    if kind == "palm":
        pf.palm(0.0, 0.0, yaw_deg=pf.yaw + 35.0, s=0.9, z0=44.0)
    else:
        for v, yd in ((-55.0, 20.0), (0.0, 140.0), (55.0, 260.0)):
            pf.shrub(0.0, v, yaw_deg=pf.yaw + yd, s=1.25, z0=44.0)
    bump("planters")


def lantern(f, lx, ly):
    f.cyl("black", lx, ly, 0.0, 6.0, 14.0)
    f.cyl("black", lx, ly, 6.0, 170.0, 3.0)
    f.sph("bulb", lx, ly, 178.0, 11.0, 11.0, 12.0)
    f.cone("black", lx, ly, 194.0, 16.0, 13.0)
    bump("lanterns")


def umbrella(f, lx, ly, mk):
    """A parasol: weighted base, white pole, steel hub and under-canopy ribs, a cone canopy
    and a finial ball."""
    f.cyl("grey_base", lx, ly, 0.0, 9.0, 26.0)
    f.cyl("white_paint", lx, ly, 9.0, 245.0, 2.5)
    f.cyl("steel", lx, ly, 236.0, 254.0, 6.0)
    f.cone(mk, lx, ly, 257.0, 145.0, 55.0)
    hub = f.at3(lx, ly, 250.0)
    for k in range(8):
        a = math.radians(45.0 * k)
        rim = f.at3(lx + 138.0 * math.cos(a), ly + 138.0 * math.sin(a), 231.0)
        B.bar("steel", hub[0], hub[1], hub[2], rim[0], rim[1], rim[2], 3.0)
    f.sph("white_paint", lx, ly, 288.0, 5.0, 5.0, 5.0)
    bump("umbrellas")


def lounger(f, lx, ly, dyaw, cushion="cushion_white"):
    """A pool lounger 176 long: dark frame with steel side rails, a cushion pad, a sloped
    segmented cushion back (negative pitch raises the head end), a lumbar pillow and a towel.
    The seat cushion ends where the back springs; the pillow sits on it against the back."""
    lf = f.sub(lx, ly, dyaw)
    for u in (-68.0, 68.0):
        for v in (-24.0, 24.0):
            lf.box("black", u, v, 0.0, 6.0, 6.0, 30.0)
    lf.box("dark_panel", 0.0, 0.0, 30.0, 176.0, 64.0, 8.0)
    for sgn in (-1.0, 1.0):
        lf.box("steel", 10.0, sgn * 31.0, 30.0, 160.0, 4.0, 10.0)
    lf.box(cushion, 22.0, 0.0, 38.0, 124.0, 58.0, 10.0)
    for (bx, bz) in ((-52.0, 52.5), (-77.0, 69.5), (-97.0, 84.0)):
        lf.box(cushion, bx, 0.0, bz, 34.0, 58.0, 8.0, pitch=-35.0)
    lf.box(cushion, -48.0, 0.0, 48.0, 24.0, 48.0, 10.0)
    lf.box("towel_white", 30.0, 0.0, 48.0, 100.0, 40.0, 3.0, shadow=False)
    bump("loungers")


def cafe_set(f, lx, ly, umbrella_mk=None):
    """A round cafe table with two chairs facing it; optionally an umbrella on the table."""
    f.cyl("black", lx, ly, 0.0, 3.0, 24.0)
    f.cyl("black", lx, ly, 3.0, 72.0, 3.0)
    f.cyl("steel", lx, ly, 68.0, 72.0, 30.0)
    f.cyl("table_top", lx, ly, 72.0, 76.0, 38.0)
    for sgn, dyaw in ((1.0, 180.0), (-1.0, 0.0)):
        cf = f.sub(lx + sgn * 62.0, ly, dyaw)
        for sv in (-13.0, 0.0, 13.0):
            cf.box("dark_panel", 0.0, sv, 42.0, 42.0, 11.0, 3.0)
        for sgn2 in (-1.0, 1.0):
            cf.box("black", -20.0, sgn2 * 18.0, 44.0, 4.0, 4.0, 42.0)
        cf.box("dark_panel", -20.0, 0.0, 58.0, 4.0, 40.0, 9.0)
        cf.box("dark_panel", -20.0, 0.0, 74.0, 4.0, 40.0, 10.0)
        for u in (-18.0, 18.0):
            for v in (-18.0, 18.0):
                cf.box("black", u, v, 0.0, 3.0, 3.0, 44.0)
    bump("cafe tables")
    if umbrella_mk:
        f.cyl("black", lx, ly, 76.0, 250.0, 2.5)
        f.cyl("steel", lx, ly, 248.0, 264.0, 5.0)
        f.cone(umbrella_mk, lx, ly, 262.0, 140.0, 50.0)
        hub = f.at3(lx, ly, 258.0)
        for k in range(8):
            a = math.radians(45.0 * k)
            rim = f.at3(lx + 126.0 * math.cos(a), ly + 126.0 * math.sin(a), 240.0)
            B.bar("steel", hub[0], hub[1], hub[2], rim[0], rim[1], rim[2], 3.0)
        f.sph("black", lx, ly, 290.0, 4.0, 4.0, 4.0)
        bump("umbrellas")


def bar_counter(f, lx, length):
    """A bar counter along ly at lx, front facing +lx: recessed plinth, fluted front, stone
    top, LED strip under the lip and a brass foot rail."""
    f.box("black", lx - 6.0, 0.0, 0.0, 60.0, length - 10.0, 10.0)
    f.box("dark_panel", lx, 0.0, 10.0, 74.0, length, 92.0)
    f.box("stone_white", lx, 0.0, 102.0, 104.0, length + 28.0, 7.0)
    ly = -length / 2.0 + 20.0
    while ly <= length / 2.0 - 20.0:
        f.box("black", lx + 40.0, ly, 16.0, 6.0, 9.0, 76.0)
        ly += 22.0
    f.box("led_warm", lx + 44.0, 0.0, 94.0, 4.0, length - 16.0, 4.0, shadow=False)
    f.box("brass", lx + 58.0, 0.0, 26.0, 5.0, length - 40.0, 5.0, shadow=False)
    for by in (-length / 2.0 + 60.0, 0.0, length / 2.0 - 60.0):
        f.box("brass", lx + 48.0, by, 26.0, 24.0, 5.0, 5.0, shadow=False)
    for gy in (-length / 3.0, 0.0, length / 3.0):
        f.cyl("glass", lx - 18.0, gy, 109.0, 118.0, 4.0, shadow=False)
        f.cyl("glass", lx - 18.0, gy + 18.0, 109.0, 116.0, 3.5, shadow=False)
    bump("bar counters")


def stool(f, lx, ly, seat_mk="fabric_cream", base_z=0.0, seat_z=68.0):
    """A bar stool: foot disc, stem, a square foot ring, an underside disc and a round seat
    (base_z/seat_z for stools in water)."""
    f.cyl("steel", lx, ly, base_z, base_z + 4.0, 13.0 if base_z else 16.0)
    f.cyl("steel", lx, ly, base_z + 4.0, seat_z, 4.0)
    if seat_z - base_z >= 50.0:
        ring = [f.at3(lx + dx, ly + dy, seat_z - 26.0)
                for (dx, dy) in ((16.0, 16.0), (-16.0, 16.0), (-16.0, -16.0), (16.0, -16.0))]
        for a, c in zip(ring, ring[1:] + ring[:1]):
            B.bar("steel", a[0], a[1], a[2], c[0], c[1], c[2], 3.0)
    f.cyl("steel", lx, ly, seat_z - 4.0, seat_z, 15.0)
    f.cyl(seat_mk, lx, ly, seat_z, seat_z + 8.0, 22.0)
    bump("stools")


def sign_corner(f, name, lx, ly, size=28.0, z_panel=205.0):
    """A lit name sign on two posts at a deck corner, blade facing +lx, text on both faces
    just in front of the blade (never inside it)."""
    plen = min(760.0, max(330.0, len(name) * size * 0.72 + 90.0))
    for sgn in (-1.0, 1.0):
        f.box("black", lx - 6.0, ly + sgn * (plen / 2.0 - 20.0), 0.0, 10.0, 10.0, z_panel + 42.0)
    f.box("dark_panel", lx, ly, z_panel - 42.0, 8.0, plen, 84.0)
    f.box("led_warm", lx + 5.0, ly, z_panel - 46.0, 2.0, plen - 24.0, 4.0, shadow=False)
    f.text("sign_" + name[:12].replace(" ", "_").lower(), name, lx + 8.0, ly, z_panel, size)
    f.text("sign_" + name[:12].replace(" ", "_").lower() + "_b", name, lx - 13.0, ly, z_panel, size, dyaw=180.0)


def shade_sail(f, lx, ly, dyaw, w=700.0, d=560.0, h=300.0):
    """Four poles on base discs and a tensioned canvas shade sail over seating. The four pole
    tops (h, h+40, h+80, h+120) lie in one plane, so the sail is that plane through the mean
    height h+60 (pitch from the 40 cm rise along u, roll from the 80 cm rise along v), its
    corners reaching 20 cm past the poles."""
    sf = f.sub(lx, ly, dyaw)
    hw, hd = w / 2.0, d / 2.0
    for u, v, ph in ((-hw, -hd, h), (hw, -hd, h + 40.0), (-hw, hd, h + 80.0), (hw, hd, h + 120.0)):
        sf.cyl("dark_panel", u, v, 0.0, 4.0, 12.0)
        sf.cyl("steel", u, v, 4.0, ph, 5.0)
    x0, y0 = sf.at(-hw, -hd)
    x1, y1 = sf.at(hw, hd)
    B.box("fabric_cream", (x0 + x1) / 2.0, (y0 + y1) / 2.0, sf.oz + h + 60.0, w + 40.0, d + 40.0, 5.0,
          yaw=sf.yaw, pitch=-math.degrees(math.atan2(40.0, w)),
          roll=-math.degrees(math.atan2(80.0, d)))
    bump("shade sails")


def lifeguard(f, lx, ly, dyaw):
    """A tall lifeguard chair facing +u: splayed legs, ladder rungs, seat, back, canopy."""
    gf = f.sub(lx, ly, dyaw)
    for u, v in ((-70.0, -60.0), (70.0, -60.0), (-70.0, 60.0), (70.0, 60.0)):
        p0 = gf.at3(u * 1.35, v * 1.35, 0.0)
        p1 = gf.at3(u, v, 265.0)
        B.bar("white_paint", p0[0], p0[1], p0[2], p1[0], p1[1], p1[2], 9.0)
    for z in (70.0, 130.0, 190.0):
        p0 = gf.at3(0.0, -81.0, z)
        p1 = gf.at3(0.0, 81.0, z)
        B.bar("white_paint", p0[0], p0[1], p0[2], p1[0], p1[1], p1[2], 4.0)
    gf.box("white_paint", 0.0, 0.0, 265.0, 170.0, 150.0, 10.0)
    gf.box("slide_coral", 0.0, 0.0, 275.0, 150.0, 130.0, 12.0)
    gf.box("white_paint", -80.0, 0.0, 287.0, 10.0, 150.0, 70.0)
    gf.box("slide_coral", -72.0, 0.0, 300.0, 8.0, 120.0, 44.0)
    for u in (-85.0, 85.0):
        for v in (-75.0, 75.0):
            gf.cyl("white_paint", u, v, 275.0, 430.0, 4.0)
    gf.box("fabric_teal", 0.0, 0.0, 430.0, 260.0, 240.0, 6.0)
    gf.box("dark_panel", 86.0, 0.0, 392.0, 6.0, 170.0, 44.0)
    gf.text("guard_" + str(int(lx)) + "_" + str(int(ly)), "GUARD", 96.0, 0.0, 414.0, 22.0)
    bump("lifeguard stands")


# ------------------------------------------------------------------ water basins (never a slab over the water)
def pool_rect(f, lx, ly, w, d, wall_h=80.0, water_top=52.0, floor_z=1.0):
    """An open raised rectangular pool on the deck: tiled floor on the deck top, four stone
    walls round open water (water top 52 above the deck), and a coping ring on the wall tops
    (top 87 above the deck). The basin sits on the deck so the water is never hidden inside
    the solid plinth deck."""
    f.box("pool_floor", lx, ly, floor_z, w, d, 8.0)
    f.box("stone", lx - w / 2.0 + 10.0, ly, floor_z, 20.0, d, wall_h)
    f.box("stone", lx + w / 2.0 - 10.0, ly, floor_z, 20.0, d, wall_h)
    f.box("stone", lx, ly - d / 2.0 + 10.0, floor_z, w - 40.0, 20.0, wall_h)
    f.box("stone", lx, ly + d / 2.0 + 10.0, floor_z, w - 40.0, 20.0, wall_h)
    f.box("water", lx, ly, floor_z + 8.5, w - 40.0, d - 40.0, water_top - floor_z - 8.5, shadow=False)
    top = floor_z + wall_h - 1.0   # coping sunk 1 cm into the wall tops: no gap, no coplanar face
    f.box("stone_white", lx - w / 2.0 - 10.0, ly, top, 60.0, d + 80.0, 7.0)
    f.box("stone_white", lx + w / 2.0 + 10.0, ly, top, 60.0, d + 80.0, 7.0)
    f.box("stone_white", lx, ly - d / 2.0 - 10.0, top, w - 40.0, 60.0, 7.0)
    f.box("stone_white", lx, ly + d / 2.0 + 10.0, top, w - 40.0, 60.0, 7.0)
    bump("pools")


def pool_steps(f, lx, ly, dyaw, n=3):
    """Interior entry steps down into a raised pool: solid treads from the basin floor (top
    63, 45, 27) marching in the dyaw direction from (lx, ly), the top tread just inside the
    pool edge under the coping."""
    sf = f.sub(lx, ly, dyaw)
    for i in range(n):
        top = 63.0 - 18.0 * i
        sf.box("stone_white", 0.0, i * 46.0, 9.0, 190.0, 46.0, top - 9.0)
    bump("pool steps")


def pool_ext_steps(f, lx, ly, dyaw, n=2):
    """Exterior steps up the outside of a raised pool wall: solid blocks from the deck
    (tops 58, 29) marching away from the pool in the dyaw direction from (lx, ly), the top
    block just outside the pool wall."""
    sf = f.sub(lx, ly, dyaw)
    for i in range(n):
        top = 58.0 - 29.0 * i
        sf.box("stone_white", 0.0, i * 46.0, 0.0, 190.0, 46.0, top)
    bump("pool ext steps")


def pool_ladder(f, lx1, lx2, ly):
    """A steel pool ladder against the inside wall at ly: two rails from the basin floor to
    a grab bar above the coping, with two rungs under the water surface."""
    for lx in (lx1, lx2):
        f.cyl("steel", lx, ly, 4.0, 92.0, 3.0)
    for rz in (20.0, 40.0):
        a = f.at3(lx1, ly, rz)
        c = f.at3(lx2, ly, rz)
        B.bar("steel", a[0], a[1], a[2], c[0], c[1], c[2], 4.0)
    a = f.at3(lx1, ly, 92.0)
    c = f.at3(lx2, ly, 92.0)
    B.bar("steel", a[0], a[1], a[2], c[0], c[1], c[2], 5.0)
    bump("pool ladders")


# ------------------------------------------------------------------ ride recording (for job 290)
_ride = None  # {"width": cm, "pts": [(x, y, z)]}


def begin_ride(width):
    global _ride
    _ride = {"width": float(width), "pts": []}


def ride_point(x, y, z):
    if _ride is not None:
        _ride["pts"].append((float(x), float(y), float(z)))


def end_ride(name):
    global _ride
    if _ride is None or len(_ride["pts"]) < 2:
        _ride = None
        return
    RIDES.append((len(RIDES) + 1, name, _ride["width"], list(_ride["pts"])))
    _ride = None


def flume(f, local_pts, width, color_mk, wall_h=70.0):
    """An open slide flume through local-frame points [(lx, ly, lz)]: a floor slab, two side
    walls and a thin water strip, every segment closed end to end. World points are recorded
    for the ride json."""
    pts = [f.at3(lx, ly, lz) for (lx, ly, lz) in local_pts]
    for p in pts:
        ride_point(p[0], p[1], p[2])
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        horiz = math.hypot(dx, dy)
        if horiz < 1.0:
            continue
        ln = math.hypot(horiz, dz) + 30.0
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.atan2(dz, horiz))
        mx, my, mz = (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0
        # floor slab under the centreline
        B.box(color_mk, mx, my, mz - 8.0, ln, width, 12.0, yaw=yaw, pitch=pitch)
        # side walls standing on the floor edges (sunk 10 into the floor so joints stay closed)
        r = math.radians(yaw)
        px, py = -math.sin(r), math.cos(r)
        for sgn in (-1.0, 1.0):
            wx = mx + px * sgn * (width / 2.0 - 5.0)
            wy = my + py * sgn * (width / 2.0 - 5.0)
            B.box(color_mk, wx, wy, mz + wall_h / 2.0 - 10.0, ln, 10.0, wall_h,
                  yaw=yaw, pitch=pitch)
            B.box(color_mk, wx, wy, mz + wall_h - 7.5, ln, 16.0, 5.0,
                  yaw=yaw, pitch=pitch)
        # a thin water strip running down the middle of the chute
        B.box("water", mx, my, mz + 1.0, ln - 10.0, width - 44.0, 2.5, yaw=yaw, pitch=pitch,
              shadow=False)
    bump("flume segments", len(pts) - 1)


def flume_legs(f, local_pts, every=4, leg_mk="steel", min_h=260.0, skip=None):
    """Steel support legs from flume points down to the deck (never inside the splash pool)."""
    for i in range(0, len(local_pts), every):
        lx, ly, lz = local_pts[i]
        if lz < min_h:
            continue
        if skip is not None and skip[0] < lx < skip[1] and skip[2] < ly < skip[3]:
            continue
        f.cyl(leg_mk, lx, ly, 0.0, lz - 14.0, 9.0)
        f.box(leg_mk, lx, ly, 0.0, 60.0, 60.0, 10.0)
    bump("flume legs")


# ------------------------------------------------------------------ the pieces (deck top is local z 0)
def build_swimup(f, bar_name):
    """A swim-up bar: an open-water pool with a bar-counter island rising from the pool
    floor, stools standing in the water on both sides, a back-bar with lit bottle shelves
    on the deck, a shade sail over deck seating, palms, loungers and a lit sign."""
    # the pool: a raised open basin, water top 52 above the deck
    pool_rect(f, 0.0, -300.0, 2500.0, 1500.0)
    # underwater bench ledge flush along the north wall (under the surface)
    f.box("pool_floor", 0.0, -1000.0, 9.0, 2400.0, 60.0, 32.0)
    # entry steps at the east end: up the outside wall, down inside to the basin floor
    pool_ext_steps(f, 1273.0, -300.0, -90.0, n=2)
    pool_steps(f, 1207.0, -300.0, 90.0, n=3)
    pool_ladder(f, -820.0, -780.0, 405.0)
    # the counter island: a sub-frame on the basin floor so it rises from the water
    cf = f.sub(0.0, -300.0, 0.0, dz=9.0)
    bar_counter(cf, 0.0, 900.0)
    # stools standing in the water on both sides of the island (seat just under the surface)
    for i, off in enumerate((-300.0, -100.0, 100.0, 300.0)):
        stool(f, -110.0, -300.0 + off, seat_mk="fabric_teal" if i % 2 else "fabric_cream",
              base_z=9.0, seat_z=38.0)
        stool(f, 110.0, -300.0 + off, seat_mk="fabric_cream" if i % 2 else "fabric_teal",
              base_z=9.0, seat_z=38.0)
    # the back-bar on the deck behind the pool: counter, bottle shelves, lit bottles.
    # Turned 90 degrees so it runs along x, clear of the pool's north wall.
    bf = f.sub(0.0, -1350.0, 90.0)
    bar_counter(bf, -60.0, 900.0)
    bf.box("dark_panel", -280.0, 0.0, 0.0, 50.0, 900.0, 240.0)
    bf.box("stone_white", -280.0, 0.0, 240.0, 70.0, 920.0, 8.0)
    for sh in (90.0, 150.0, 210.0):
        bf.box("dark_panel", -252.0, 0.0, sh, 40.0, 880.0, 5.0)
        bf.box("led_warm", -230.0, 0.0, sh - 4.0, 4.0, 880.0, 3.0, shadow=False)
        for bi, by in enumerate(range(-400, 401, 80)):
            bottle_mk = ("glass", "slide_blue", "fabric_teal")[bi % 3]
            bf.cyl(bottle_mk, -252.0, by, sh + 5.0, sh + 33.0, 4.5, shadow=False)
            bf.cyl(bottle_mk, -252.0, by, sh + 33.0, sh + 41.0, 2.0, shadow=False)
    bump("back-bar shelves")
    for sy in (-300.0, -100.0, 100.0, 300.0):
        stool(bf, 20.0, sy, seat_mk="fabric_teal")
    # shade sail over deck tables on the south side
    shade_sail(f, 0.0, 900.0, 0.0)
    cafe_set(f, -400.0, 900.0)
    cafe_set(f, 400.0, 900.0)
    string_poles(f, [(-800.0, 500.0), (800.0, 500.0), (800.0, 1400.0), (-800.0, 1400.0)])
    # loungers facing the pool on the north deck
    lounger(f, -900.0, -1500.0, 90.0)
    lounger(f, -500.0, -1500.0, 90.0, cushion="cushion_teal")
    umbrella(f, -700.0, -1650.0, "fabric_cream")
    # palms and planters round the deck
    for i, (lx, ly) in enumerate(((-1700.0, 1200.0), (1700.0, 1200.0), (-1700.0, -1200.0), (1700.0, -1200.0))):
        if i % 2 == 0:
            f.cyl("planter", lx, ly, 0.0, 3.0, 48.0)
            f.cyl("soil", lx, ly, 3.0, 6.0, 40.0, shadow=False)
            x, y = f.at(lx, ly)
            B.mesh(PALM, x, y, f.oz + 6.0, yaw=f.yaw + 25.0 * i, s=1.0)
            bump("palms")
        else:
            planter(f, lx, ly, 0.0, "shrub")
    for ly in (1400.0, -1400.0):
        lantern(f, 1900.0, ly)
        lantern(f, -1900.0, ly)
    sign_corner(f, bar_name, 1900.0, 900.0, size=30.0)
    f.light("light_bar", 0.0, -300.0, 320.0, 60.0, 1800.0)
    f.light("light_backbar", 0.0, -1350.0, 300.0, 45.0, 1300.0)


def build_villa(f, villa_name):
    """A villa plunge court: garden walls with a gate opening, a private open-water plunge
    pool with steps and a bench ledge, loungers, a bistro set with an umbrella, an outdoor
    shower, a palm and a lit sign."""
    # garden walls 240 high with a 600 gate opening centred on the south side
    f.box("stone_white", 0.0, -1500.0 + 10.0, 0.0, 3600.0, 20.0, 240.0)          # north wall, full length
    f.box("stone_white", -1800.0 + 10.0, 0.0, 0.0, 20.0, 2960.0, 240.0)          # west wall, inset to butt the north/south walls
    f.box("stone_white", 1800.0 - 10.0, 0.0, 0.0, 20.0, 2960.0, 240.0)           # east wall, inset to butt the north/south walls
    for sx in (-1.0, 1.0):                                                        # south wall, split round the gate
        f.box("stone_white", sx * 1050.0, 1500.0 - 10.0, 0.0, 1500.0, 20.0, 240.0)
    f.box("stone", 0.0, -1500.0 + 10.0, 240.0, 3600.0, 30.0, 6.0)                  # wall coping caps
    f.box("stone", -1800.0 + 10.0, 0.0, 240.0, 30.0, 2960.0, 6.0)
    f.box("stone", 1800.0 - 10.0, 0.0, 240.0, 30.0, 2960.0, 6.0)
    for sx in (-1.0, 1.0):
        f.box("stone", sx * 1050.0, 1500.0 - 10.0, 240.0, 1500.0, 30.0, 6.0)
    f.box("dark_panel", 0.0, 1500.0, 190.0, 340.0, 24.0, 50.0)                   # gate lintel sign band
    f.text("gate_" + villa_name[:8].replace(" ", "_").lower(), villa_name, 0.0, 1516.0, 215.0, 26.0,
           dyaw=90.0)
    for sx in (-1.0, 1.0):                                                        # gate posts with lantern caps
        f.box("stone", sx * 160.0, 1500.0, 0.0, 40.0, 40.0, 260.0)
        f.sph("bulb", sx * 160.0, 1500.0, 269.0, 9.0, 9.0, 10.0)
    for sx in (-1.0, 1.0):                                                        # closed framed glass gates
        for gz in (30.0, 110.0, 190.0):
            f.box("black", sx * 75.0, 1490.0, gz, 130.0, 5.0, 8.0)
        for gx in (15.0, 75.0, 135.0):
            f.box("black", sx * gx, 1490.0, 20.0, 6.0, 5.0, 180.0)
        f.box("glass", sx * 75.0, 1490.0, 40.0, 120.0, 2.0, 150.0, shadow=False)
    bump("garden walls")
    # the plunge pool: a raised open basin with steps and a bench ledge under the surface
    pool_rect(f, -500.0, -400.0, 1300.0, 900.0)
    pool_ext_steps(f, -500.0, 73.0, 0.0, n=2)
    pool_steps(f, -500.0, 7.0, 180.0, n=3)
    pool_ladder(f, -820.0, -780.0, 15.0)
    f.box("pool_floor", -500.0, -800.0, 9.0, 1200.0, 60.0, 32.0)
    # two loungers facing the pool
    lounger(f, -900.0, 500.0, 90.0)
    lounger(f, -900.0, 900.0, 90.0, cushion="cushion_teal")
    umbrella(f, -900.0, 700.0, "fabric_teal")
    # bistro set with an umbrella on the east side
    cafe_set(f, 900.0, -800.0, umbrella_mk="fabric_cream")
    # outdoor shower in the north-east corner: pole, head arm, shower disc, drain grate
    sf = f.sub(1300.0, -1100.0, 0.0)
    sf.cyl("steel", 0.0, 0.0, 0.0, 230.0, 5.0)
    sf.box("steel", 0.0, 60.0, 224.0, 8.0, 130.0, 8.0)
    sf.cyl("steel", 0.0, 120.0, 200.0, 224.0, 8.0)
    for (ox, oy) in ((0.0, 0.0), (10.0, 0.0), (-10.0, 0.0), (0.0, 10.0), (0.0, -10.0)):
        sf.cyl("water", ox, 120.0 + oy, 9.0, 199.0, 2.2, shadow=False)
    sf.cyl("water", 0.0, 120.0, 4.0, 9.0, 20.0, shadow=False)
    sf.box("stone", 0.0, 120.0, 0.0, 120.0, 120.0, 4.0)
    bump("outdoor showers")
    # palm, shrubs, lanterns
    f.cyl("planter", -1300.0, -1100.0, 0.0, 3.0, 48.0)
    f.cyl("soil", -1300.0, -1100.0, 3.0, 6.0, 40.0, shadow=False)
    f.palm(-1300.0, -1100.0, yaw_deg=f.yaw + 40.0, s=1.0, z0=6.0)
    planter(f, 1300.0, 1100.0, 0.0, "shrub")
    planter(f, -1300.0, 1100.0, 90.0, "shrub")
    lantern(f, 300.0, 1100.0)
    lantern(f, -300.0, 1100.0)
    string_poles(f, [(500.0, -1200.0), (1400.0, -1200.0), (1400.0, -300.0), (500.0, -300.0)])
    sign_corner(f, villa_name, 1500.0, 1100.0, size=24.0)
    f.light("light_villa", -500.0, -400.0, 300.0, 50.0, 1500.0, color=(190, 225, 255))


def slide_tower(f, name, height, radius, turns, direction, color_mk):
    """A steel slide tower beside a pergola-shaded hotel-terrace deck: legs, switchback
    stairs, a railed top platform and a helical flume running down into its own open
    splash lagoon with a sand edge. The flume centreline is recorded for the ride json."""
    # legs and cross braces
    for lx, ly in ((-260.0, -260.0), (260.0, -260.0), (-260.0, 260.0), (260.0, 260.0)):
        f.cyl("steel", lx, ly, 0.0, height, 14.0)
        f.box("steel", lx, ly, 0.0, 70.0, 70.0, 12.0)
    for z in (height * 0.35, height * 0.7):
        for ly in (-260.0, 260.0):
            p0 = f.at3(-260.0, ly, z)
            p1 = f.at3(260.0, ly, z)
            B.bar("steel", p0[0], p0[1], p0[2], p1[0], p1[1], p1[2], 8.0)
        for lx in (-260.0, 260.0):
            p0 = f.at3(lx, -260.0, z)
            p1 = f.at3(lx, 260.0, z)
            B.bar("steel", p0[0], p0[1], p0[2], p1[0], p1[1], p1[2], 8.0)
    for (ax, ay, bx, by, za, zb) in ((-260.0, -260.0, 260.0, -260.0, 0.12, 0.35),
                                     (260.0, 260.0, -260.0, 260.0, 0.12, 0.35),
                                     (-260.0, 260.0, -260.0, -260.0, 0.47, 0.70),
                                     (260.0, -260.0, 260.0, 260.0, 0.47, 0.70)):
        p0 = f.at3(ax, ay, height * za)
        p1 = f.at3(bx, by, height * zb)
        B.bar("steel", p0[0], p0[1], p0[2], p1[0], p1[1], p1[2], 6.0)
    bump("tower frames")
    # stairs: switchback flights outside the legs on the -ly side (flights alternate
    # direction, so the run stays beside the tower and clear of the helix and the legs)
    tread = 30.0
    sx, sdir, z = 200.0, -1.0, 0.0
    while z < height - 10.0:
        rise = min(150.0, height - z)
        steps = max(2, int(round(rise / 19.0)))
        for i in range(steps):
            f.box("steel", sx + sdir * (i + 0.5) * tread, -370.0, z + (i + 1) * rise / steps - 12.0,
                  tread + 4.0, 150.0, 10.0)
        for ly in (-445.0, -295.0):                                     # side rails along the flight
            p0 = f.at3(sx, ly, z + 100.0)
            p1 = f.at3(sx + sdir * steps * tread, ly, z + rise + 100.0)
            B.bar("steel", p0[0], p0[1], p0[2], p1[0], p1[1], p1[2], 5.0)
            for bt in (0.25, 0.5, 0.75):                                # balusters, tread slope to rail
                f.cyl("steel", sx + sdir * steps * tread * bt, ly,
                      z + rise * bt - 5.0, z + 100.0 + rise * bt + 2.0, 2.5)
        sx += sdir * (steps * tread + 85.0)
        z += rise
        if z < height - 10.0:                                           # landing before the next flight
            f.box("steel", sx, -370.0, z - 8.0, 170.0, 170.0, 8.0)
            sdir *= -1.0
    f.box("steel", sx, -370.0, z - 10.0, 170.0, 170.0, 8.0)             # top landing, 2 cm under the platform top
    ex2 = max(-320.0, min(320.0, sx))
    if abs(sx - ex2) > 10.0:
        f.box("steel", ex2, -350.0, z - 10.0, 170.0, 130.0, 8.0)        # side step onto the platform edge
    bump("tower stairs")
    # top platform with railing: back and +ly side closed, -ly side split round the stair
    # step (a gap where climbers step on), +lx side open where the flume leaves
    f.box("steel", 0.0, 0.0, height - 8.0, 640.0, 640.0, 8.0)
    f.box("dark_panel", 0.0, 0.0, height, 640.0, 640.0, 4.0, shadow=False)
    f.box(color_mk, 305.0, 0.0, height + 4.0, 30.0, 220.0, 3.0, shadow=False)

    def rail_run(x0, y0, x1, y1):
        ln = math.hypot(x1 - x0, y1 - y0)
        if ln < 100.0:
            return
        p0 = f.at3(x0, y0, height + 110.0)
        p1 = f.at3(x1, y1, height + 110.0)
        B.bar("steel", p0[0], p0[1], p0[2], p1[0], p1[1], p1[2], 5.0)
        p0 = f.at3(x0, y0, height + 55.0)
        p1 = f.at3(x1, y1, height + 55.0)
        B.bar("steel", p0[0], p0[1], p0[2], p1[0], p1[1], p1[2], 3.0)
        n = max(2, int(ln / 128.0) + 1)
        for i in range(n):
            t = i / (n - 1)
            f.cyl("steel", x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, height, height + 110.0, 3.0)
        bump("platform rails")

    rail_run(-320.0, 320.0, -320.0, -320.0)       # -lx (back) edge
    rail_run(-320.0, 320.0, 320.0, 320.0)        # +ly side
    rail_run(-320.0, -320.0, ex2 - 110.0, -320.0)  # -ly side, left of the step
    rail_run(ex2 + 110.0, -320.0, 320.0, -320.0)  # -ly side, right of the step
    # the hotel-terrace deck beside the tower: a raised stone terrace with a pergola,
    # loungers and planters (the terrace the slide leaves from). tf_ stands on the
    # terrace top (deck + 66), so loungers and planters sit on it, not inside it.
    tf_ = f.sub(-1150.0, 600.0, 0.0, dz=66.0)
    tf_.box("stone", 0.0, 0.0, -66.0, 900.0, 1100.0, 60.0)
    tf_.box("stone_light", 0.0, 0.0, -6.0, 920.0, 1120.0, 6.0)
    for px in (-400.0, 400.0):
        for py in (-500.0, 500.0):
            tf_.cyl("white_paint", px, py, 0.0, 264.0, 7.0)
    for py in (-500.0, -250.0, 0.0, 250.0, 500.0):
        p0 = tf_.at3(-450.0, py, 264.0)
        p1 = tf_.at3(450.0, py, 264.0)
        B.bar("white_paint", p0[0], p0[1], p0[2], p1[0], p1[1], p1[2], 12.0)
    tf_.box("fabric_teal", 0.0, 0.0, 270.0, 940.0, 1140.0, 4.0, shadow=False)
    lounger(tf_, -150.0, -250.0, 90.0)
    lounger(tf_, -150.0, 250.0, 90.0, cushion="cushion_teal")
    planter(tf_, 300.0, -350.0, 0.0, "shrub")
    planter(tf_, 300.0, 350.0, 0.0, "shrub")
    tf_.light("light_terrace", 0.0, 0.0, 300.0, 45.0, 1200.0)
    bump("terrace decks")
    # the flume path in tower-local coords, from the platform edge round the helix
    begin_ride(130.0)
    pts = [(320.0, 0.0, height - 6.0)]   # connector from the platform edge to the helix
    n = int(turns * 36.0)
    a0 = 0.0
    for i in range(n + 1):
        t = i / n
        ang = a0 + direction * t * turns * 2.0 * math.pi
        pts.append((radius * math.cos(ang), radius * math.sin(ang),
                    height - 6.0 - t * (height - 120.0)))
    ex, ey = pts[-1][0], pts[-1][1]      # unwind tangentially into the lagoon
    tang = a0 + direction * turns * 2.0 * math.pi + direction * math.pi / 2.0
    for k in (1, 2):
        pts.append((ex + math.cos(tang) * k * 500.0, ey + math.sin(tang) * k * 500.0,
                    110.0 - k * 20.0))
    flume(f, pts, 130.0, color_mk)
    # splash lagoon at the flume exit (legs skip the lagoon rect: the basin sits on the deck there)
    ex, ey, _ez = pts[-1]
    flume_legs(f, pts, skip=(ex - 700.0, ex + 700.0, ey - 600.0, ey + 600.0))
    end_ride(name)
    pool_rect(f, ex, ey, 1300.0, 1100.0)
    sand_hi = ey - 550.0
    sand_lo = max(ey - 1350.0, -2280.0)
    if sand_hi > sand_lo:
        f.box("sand", ex, (sand_lo + sand_hi) / 2.0, 0.5, 1300.0, sand_hi - sand_lo, 5.5, shadow=False)
    f.box("sand_wet", ex, ey - 650.0, 6.5, 1300.0, 200.0, 2.5, shadow=False)
    f.box("foam", ex, ey, 52.0, 500.0, 300.0, 3.0, shadow=False)
    pool_ext_steps(f, ex + 673.0, ey, -90.0, n=2)
    pool_steps(f, ex + 607.0, ey, 90.0, n=3)
    # queue rails at the stair foot: posts with two rails each side
    for i in range(5):
        for ly in (-420.0, -140.0):
            f.cyl("steel", 400.0 + i * 260.0, ly, 0.0, 100.0, 3.5)
    for i in range(4):
        for ly in (-420.0, -140.0):
            for rz in (60.0, 100.0):
                p0 = f.at3(400.0 + i * 260.0, ly, rz)
                p1 = f.at3(400.0 + (i + 1) * 260.0, ly, rz)
                B.bar("steel", p0[0], p0[1], p0[2], p1[0], p1[1], p1[2], 4.0)
    bump("queue rails")
    lifeguard(f, ex - 1100.0, ey, 90.0)
    for i, (lx, ly) in enumerate(((ex + 1000.0, ey + 800.0), (ex - 1000.0, ey - 800.0))):
        f.cyl("planter", lx, ly, 0.0, 3.0, 48.0)
        f.cyl("soil", lx, ly, 3.0, 6.0, 40.0, shadow=False)
        x, y = f.at(lx, ly)
        B.mesh(PALM, x, y, f.oz + 6.0, yaw=f.yaw + 30.0 * i, s=1.0)
        bump("palms")
    sign_corner(f, name, 200.0, 800.0, size=26.0)
    f.light("light_" + name[:8].replace(" ", "_").lower(), 0.0, 0.0, height + 260.0, 50.0, 1500.0)
    bump("slide towers")


# (name, builder, footprint w x d along the piece frame, clear height, yaw mode)
PLACES = [
    ("swimup_pearl", lambda f: build_swimup(f, "THE PEARL DIVE"), 4600.0, 3400.0, 900.0, "centre"),
    ("swimup_salt", lambda f: build_swimup(f, "SALT & STATIC"), 4600.0, 3400.0, 900.0, "centre"),
    ("swimup_edge", lambda f: build_swimup(f, "THE WET EDGE"), 4600.0, 3400.0, 900.0, "centre"),
    ("villa_alba", lambda f: build_villa(f, "VILLA ALBA"), 3800.0, 3200.0, 700.0, "centre"),
    ("villa_nerissa", lambda f: build_villa(f, "VILLA NERISSA"), 3800.0, 3200.0, 700.0, "centre"),
    ("villa_marisol", lambda f: build_villa(f, "VILLA MARISOL"), 3800.0, 3200.0, 700.0, "centre"),
    ("villa_cielo", lambda f: build_villa(f, "VILLA CIELO"), 3800.0, 3200.0, 700.0, "centre"),
]

TOWERS = [
    ("terrace_drop", "TERRACE DROP", 1200.0, 700.0, 1.5, 1.0, "slide_teal"),
    ("lagoon_plunge", "LAGOON PLUNGE", 1100.0, 650.0, 1.25, -1.0, "slide_coral"),
]


# ------------------------------------------------------------------ ground scan and spot search
# a traced point is a buildable surface only if its actor label names ground and nothing else
GROUND_WORDS = ("deck", "paving", "pave", "sand", "lawn", "court", "plinth", "pad", "lot", "ground",
                "landscape", "terrain", "walk", "plaza", "floor", "slab", "boardwalk", "stone",
                "marble", "inlay")
BLOCK_WORDS = ("water", "pool", "lagoon", "roof", "podium", "glass", "umb", "cabana", "canopy", "pergola",
               "wall", "rail", "sign", "house", "gar_slab", "rt_deck", "htl_", "villa_body",
               "villa_core", "bc_house", "sofa", "chair", "lounger", "daybed", "table", "bench",
               "fire", "fountain", "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower", "topiary",
               "bar_counter", "bar_top", "bar_back", "counter", "int_floor", "lobby_floor",
               "pod_floor", "jet")


_world = [None]


def trace_point(x, y, ignore):
    """(z, actor label) of the first hit straight down at (x, y), past HLOD stand-ins; (None, '') on no hit."""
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


def is_dry(label):
    """True when a traced hit names a surface a piece may stand on (never water, pools, the
    lagoon, a roof, or furniture)."""
    if label == "landscape":
        return True
    low = label.lower()
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in GROUND_WORDS)


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The cardinal yaw facing the district centre (r3_resort's convention), degrees."""
    cx, cy = block_centre(block)
    tx, ty = DP.DISTRICTS["resort"]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def aabb_half(w, d, yaw):
    """Axis-aligned half extents of a w x d rectangle turned by a cardinal yaw."""
    if int(round(yaw)) % 180 == 90:
        return d / 2.0, w / 2.0
    return w / 2.0, d / 2.0


def offs_list():
    return [i * GRID for i in range(-12, 13)]


def scan_blocks(blocks, ignore):
    """Trace the GRID over every block's buildable square once: {block: {(ix, iy): (z, dry)}} in
    block-centre offsets, plus each block's lowest dry z."""
    cache, min_dry = {}, {}
    offs = offs_list()
    for block in blocks:
        cx, cy = block_centre(block)
        pts, zs = {}, []
        for ix in offs:
            for iy in offs:
                z, label = trace_point(cx + ix, cy + iy, list(ignore))
                dry = z is not None and is_dry(label)
                pts[(ix, iy)] = (z, dry)
                if dry:
                    zs.append(z)
        cache[block] = pts
        min_dry[block] = min(zs) if zs else None
        log(f"scan {block}: {len(zs)} of {len(pts)} grid points on dry buildable ground"
            + (f", lowest dry z {min(zs):.0f}" if zs else ", no dry ground"))
    return cache, min_dry


def find_spot(clear, cache, block_order, w, d, h, yaw_mode):
    """The first (block, cx, cy, yaw, mn, mx, aabb) where the plinth is dry, level and clear,
    or (None, tally) with the reasons nothing fitted."""
    tally = {}
    ew, ed = w + 2 * RIM, d + 2 * RIM
    for block in block_order:
        yaw = 180.0 if yaw_mode == "west" else front_yaw(block)
        ahw, ahd = aabb_half(ew, ed, yaw)
        lim_x, lim_y = INNER_HALF - 100.0 - ahw, INNER_HALF - 100.0 - ahd
        if lim_x < 0 or lim_y < 0:
            tally["footprint too big for the buildable square"] = tally.get(
                "footprint too big for the buildable square", 0) + 1
            continue
        cxb, cyb = block_centre(block)
        pts = cache[block]
        centres = [(ix, iy) for ix in offs_list() if abs(ix) <= lim_x for iy in offs_list() if abs(iy) <= lim_y]
        centres.sort(key=lambda p: (p[0] * p[0] + p[1] * p[1], p[0], p[1]))
        for ix, iy in centres:
            zs, bad = [], None
            for (jx, jy), (z, dry) in pts.items():
                if abs(jx - ix) <= ahw and abs(jy - iy) <= ahd:
                    if z is None:
                        bad = "no ground under the plinth"
                        break
                    if not dry:
                        bad = "water, pool, roof or furniture under the plinth"
                        break
                    zs.append(z)
            if bad:
                tally[bad] = tally.get(bad, 0) + 1
                continue
            if len(zs) < 8:
                tally["too few ground samples"] = tally.get("too few ground samples", 0) + 1
                continue
            mn, mx = min(zs), max(zs)
            if mx - mn > MAX_RANGE:
                key = "ground varies over 200 cm"
                tally[key] = tally.get(key, 0) + 1
                continue
            x0, x1, y0, y1 = cxb + ix - ahw, cxb + ix + ahw, cyb + iy - ahd, cyb + iy + ahd
            why = clear.blocked_by(x0, x1, y0, y1, mn - 120.0, mx + 20.0 + h, margin=120.0)
            if why is not None:
                key = f"blocked by {why}"
                tally[key] = tally.get(key, 0) + 1
                continue
            # cross-check the scan against city_clear's own ground trace at the centre and inset
            # corners before trusting the spot (stand on clear.ground, never on a guessed height)
            agree = True
            for dx, dy in ((0.0, 0.0), (ahw - 200.0, ahd - 200.0), (-(ahw - 200.0), ahd - 200.0),
                           (ahw - 200.0, -(ahd - 200.0)), (-(ahw - 200.0), -(ahd - 200.0))):
                gz = clear.ground(cxb + ix + dx, cyb + iy + dy)
                if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
                    agree = False
                    break
            if not agree:
                key = "city_clear ground disagrees with the scan"
                tally[key] = tally.get(key, 0) + 1
                continue
            return ({"block": block, "cx": cxb + ix, "cy": cyb + iy, "yaw": yaw, "mn": mn, "mx": mx,
                     "aabb": (x0, x1, y0, y1)}), tally
    return None, tally


# ------------------------------------------------------------------ platforms
def platform(cx, cy, yaw, w, d, mn, mx):
    """The piece's own stone plinth and paved deck. Returns the deck-top z to build on."""
    B.box("stone", cx, cy, (mn - 100.0 + mx + 14.0) / 2.0, w + 2 * RIM, d + 2 * RIM,
          mx + 14.0 - (mn - 100.0), yaw)
    B.box("stone_light", cx, cy, mx + 17.0, w + 2 * RIM + 8.0, d + 2 * RIM + 8.0, 6.0, yaw)
    B.box("paver", cx, cy, mx + 24.5, w, d, 8.0, yaw)
    return mx + 28.5


def snapshot_all():
    return (B.snapshot(), len(TEXTS), len(LIGHTS), len(RIDES), dict(CNT))


def rollback_all(snap):
    bs, nt, nl, nr, cnt = snap
    B.rollback(bs)
    del TEXTS[nt:]
    del LIGHTS[nl:]
    del RIDES[nr:]
    CNT.clear()
    CNT.update(cnt)


# ------------------------------------------------------------------ signs, lights and rides (spawned after the flush)
_used_text = set()
_used_light = set()


def uniq(seen, label):
    n, k = label, 2
    while n in seen:
        n = f"{label}_{k}"
        k += 1
    seen.add(n)
    return n


def spawn_texts():
    mat = unreal.load_asset(TEXT_MAT)
    if mat is None:
        log(f"  note: text material {TEXT_MAT} missing: signs use the default text material")
    for (label, txt, x, y, z, yaw, size) in TEXTS:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", txt)
        except Exception:  # noqa: BLE001
            c.set_text(txt)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=226, b=180, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log(f"  text alignment not set for {label}: {e}")
        if mat is not None:
            try:
                c.set_editor_property("text_material", mat)
            except Exception as e:  # noqa: BLE001
                log(f"  text material not set for {label}: {e}")
        try:
            c.set_editor_property("cast_shadow", False)
        except Exception:  # noqa: BLE001
            pass
        a.set_actor_label(P + uniq(_used_text, label))
        a.set_folder_path(FOLDER + "/Signs")
        bump("signs")


def spawn_lights():
    for (label, x, y, z, cd, radius, color) in LIGHTS:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        try:
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        except Exception:  # noqa: BLE001
            pass
        c.set_editor_property("intensity", float(cd))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(P + uniq(_used_light, label))
        a.set_folder_path(FOLDER + "/Lights")
        bump("lights")


def spawn_rides():
    """Write one centreline json per slide and put a WurkRide actor at each top."""
    rides_dir = os.path.join(os.path.dirname(HERE), "Content", "Rides")
    try:
        os.makedirs(rides_dir, exist_ok=True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: could not make {rides_dir} ({e}): ride jsons skipped, actors still placed")
        rides_dir = None
    for (n, name, width, pts) in RIDES:
        top, exit_ = pts[0], pts[-1]
        if rides_dir is not None:
            path = os.path.join(rides_dir, f"{P}{n}.json")
            try:
                with open(path, "w", encoding="utf-8") as fh:
                    json.dump({"label": f"{P}ride_{n}", "name": name, "width": width,
                               "top": list(top), "exit": list(exit_),
                               "points": [list(p) for p in pts]}, fh)
            except Exception as e:  # noqa: BLE001
                log(f"  note: could not write {path} ({e})")
        a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(top[0], top[1], top[2] + 120.0))
        a.set_actor_label(f"{P}ride_{n}")
        a.set_folder_path(FOLDER + "/Rides")
        try:
            a.set_editor_property("tags", list(a.tags) + [unreal.Name("WurkRide")])
        except Exception as e:  # noqa: BLE001
            log(f"  note: WurkRide tag not set on {P}ride_{n} ({e})")
        bump("ride actors")
        log(f"ride {P}ride_{n} ({name}): {len(pts)} centreline points, width {width:.0f} cm, "
            f"top ({top[0]:.0f},{top[1]:.0f},{top[2]:.0f})")


# ------------------------------------------------------------------ run
def build_place(clear, cache, block_order, idx, name, builder, w, d, h, yaw_mode):
    rotated = block_order[idx % len(block_order):] + block_order[:idx % len(block_order)]
    spot, tally = find_spot(clear, cache, rotated, w, d, h, yaw_mode)
    if spot is None:
        detail = "; ".join(f"{k} ({v})" for k, v in sorted(tally.items(), key=lambda kv: -kv[1])[:4]) or "no candidate"
        log(f"skip {name}: no clear level spot in the resort blocks: {detail}")
        SKIPPED.append(name)
        return False
    x0, x1, y0, y1 = spot["aabb"]
    if not clear.is_clear(x0, x1, y0, y1, spot["mn"] - 120.0, spot["mx"] + 20.0 + h, margin=120.0,
                          what=f"{name} on {spot['block']}"):
        SKIPPED.append(name)
        return False
    if len(LIGHTS) >= MAX_LIGHTS:
        log(f"skip {name}: light budget ({MAX_LIGHTS}) reached")
        SKIPPED.append(name)
        return False
    snap = snapshot_all()
    try:
        deck_top = platform(spot["cx"], spot["cy"], spot["yaw"], w, d, spot["mn"], spot["mx"])
        builder(Frame(spot["cx"], spot["cy"], deck_top, spot["yaw"]))
    except Exception as e:  # noqa: BLE001
        rollback_all(snap)
        log(f"FAILED building {name} on {spot['block']}, its pieces dropped: {e}\n"
            f"{traceback.format_exc()[-1500:]}")
        SKIPPED.append(name)
        return False
    clear.claim(x0, x1, y0, y1, spot["mn"] - 120.0, spot["mx"] + 20.0 + h)
    bump("places")
    log(f"built {name} on {spot['block']} at ({spot['cx']:.0f},{spot['cy']:.0f}), deck z {deck_top:.0f}, "
        f"yaw {spot['yaw']:.0f}, ground {spot['mn']:.0f}..{spot['mx']:.0f}")
    return True


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)     # the only actors this script ever destroys are its own amrsx_*
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    clear = CC.Clearance(own_prefix=P, log=log)
    own_now = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]

    blocks = DP.theme_blocks("resort")
    centre = DP.DISTRICTS["resort"]["centre"]
    block_order = sorted(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                                            block_centre(bl)[1] - centre[1]))
    log(f"resort blocks ({len(blocks)}), centre-out order: {', '.join(block_order)}")
    if not blocks:
        log("no resort blocks in district_plan: nothing built")
        return
    cache, _min_dry = scan_blocks(blocks, own_now)

    idx = 0
    for (name, builder, w, d, h, yaw_mode) in PLACES:
        build_place(clear, cache, block_order, idx, name, builder, w, d, h, yaw_mode)
        idx += 1
    for (key, name, height, radius, turns, direction, color_mk) in TOWERS:
        def _builder(f, _n=name, _h=height, _r=radius, _t=turns, _d=direction, _c=color_mk):
            slide_tower(f, _n, _h, _r, _t, _d, _c)
        build_place(clear, cache, block_order, idx, "tower_" + key, _builder, 4600.0, 4600.0,
                    height + 400.0, "centre")
        idx += 1

    actors, pieces = B.flush()
    log(f"instanced {pieces} pieces in {actors} actors")
    spawn_texts()
    spawn_lights()
    spawn_rides()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(CNT.items())) or "nothing"))
    log("skipped pieces: " + (", ".join(SKIPPED) or "none")
        + f"; clearance-rejected final checks: {clear.skipped}")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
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
