"""par_wave_rider_park (SWARM.md job 819, label prefix pwrpx_, folder City/Paradise/WaveRiderPark).

Ryan's request, word for word (SWARM.md row 819): "Rideable surf simulator park:
standing-wave rides with viewing bleachers, a cafe and a sun deck (rideable)".

Governing text (SWARM.md "Passes on 752-789 and paradise layer 8 (797-837, Dec 13)",
word for word): "797-817 are photoreal passes on done scripts, all written by Muse models,
so SubQ Savant or Quinn take them, never a Muse worker. 818-837 are add-only hangouts for
every family, with the same rules as 739-758: own prefix and folder, city_clear.Clearance
before every piece, stand on clear.ground(x, y), skip and log where that finds nothing,
invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear
of every earlier job's pieces. The rideable ones (819 wave rider park, 821 sky trams, 826
resort river rapids, 834 dune buggy park) must be usable by the user. Anything in the bay
stays clear of every boat lane. Every RULES.md pass holds. No final pass."

And the 739-758 rules it points at (SWARM.md "Passes on 662-711 and paradise layer 6
(717-758, Dec 13)", word for word): "739-758 are add-only hangouts for every family, with
the same rules as 697-716: own prefix and folder, city_clear.Clearance before every piece,
stand on clear.ground(x, y), skip and log where that finds nothing, invented names, no
people, no real brands, no browns on furniture, never Ryan's tower, clear of every earlier
job's pieces. ... Anything in the bay stays clear of every boat lane. Every RULES.md pass
holds. No final pass."

What it builds (label prefix pwrpx_, folder City/Paradise/WaveRiderPark; engine shapes and
existing project materials plus the real palm/shrub kit meshes only, no new assets, nothing
hidden): up to two standing-wave surf parks, each on its own stone podium deck with a paved
deck and a pale border band, each with a lit invented-name entry sign:
  - two side-by-side standing-wave lanes: a stepped ride bed (four solid steps from the lip
    down to a submerged toe apron, so riders can walk up to the lip), a smooth water sheet on
    every tread, foam at the lip and the toe, a white lip bar across both lanes, padded side
    bolsters on the outer and divider walls, and a pump house behind the lip with nozzle
    mouths, grille bars and water jets running out over the lip, cooling fins, a service door
    and a name plate;
  - an open catch basin at the foot of the lanes (tiled floor, stone walls, open water,
    coping sunk into the wall tops, underwater ledges, solid entry steps through a gap in the
    west wall, never a slab over the water);
  - four-tier viewing bleachers facing the lanes (bench seat on every tier, side steps, rails);
  - a cafe pavilion (fluted counter, stone top, stools, back bar with lit bottle shelves, post
    canopy with hanging lanterns, lit invented-name sign, menu board);
  - a sun deck with loungers and umbrellas, canopy daybeds and a bistro set;
  - palms (real SM_ext_palm scaled, built fallback otherwise), shrub planter beds, tiki
    torches, festoon lights over the cafe court, path lamps and bollards, a deck wash light.
  - rideable handover: one WurkRide-tagged actor at each lane lip plus a centreline json per
    lane in unreal/Content/Rides/ (points from the lip down the ride bed to the basin exit,
    lane width, top and exit), the way job 290's ride system expects it.

Where (checked at run time, nothing guessed): the fourteen resort blocks of
district_plan.theme_blocks("resort") (outskirts_plan DISTRICTS_RING3 "resort") and the dry
rim bands beyond the district's edge roads (the same south/west bands beach_resort.py uses).
Every candidate spot is traced (dry trusted surface only, never water, a pool, a roof, a road,
furniture or another job's footprint), level-checked, passed through Clearance.is_clear and
claimed after. A park that fits nowhere is logged and skipped; the run ends cleanly with what
fit. Nothing is built in the bay, so no boat lane is touched.

Safety: the only actors ever destroyed are pwrpx_* from a previous run of this script
(destroyed after every material and mesh has loaded, so a missing asset leaves the old build
intact). Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by
this job. Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and
material), signs are lit TextRender actors, lights are shadowless point lights, and there
are no people.

Run in the live editor (PC session only, after job 198 r3_resort):
    py "Scripts/par_wave_rider_park.py"
Log: par_wave_rider_park.txt next to this script. Safe to re-run (destroys only pwrpx_* first).
Model: Muse Spark 1.3 Contributor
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

P = "pwrpx_"
FOLDER = "City/Paradise/WaveRiderPark"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
PB = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"

# Existing materials only, first choice first. A key with nothing loadable stops the run
# before anything is destroyed (RULES checklist item 8). Every path was verified under
# unreal/Content/ on this branch.
MATS = {
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "pavers_light": [PB + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "render": [RB + "M_RBT_Render", SF + "MI_SF_StoneLight"],
    "glass": [SF + "MI_SF_Glass"],
    "glass_teal": ["/Game/Bay/MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "warm_glass": ["/Game/City/Shops/M_SHOP_WarmGlass", SG + "M_SGN_GlowWarm"],
    "warm_glow": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningGreen"],
    "awning_red": [LX + "M_Lifex_AwningRed", LX + "M_Lifex_AwningTeal"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "cushion": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "bark": [LX + "MI_Lifex_BarkDark", PB + "MI_ParkX_BarkDark"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "leaf": [PB + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "box_leaf": [PB + "MI_ParkX_Leaf_shrub_a", LX + "M_Lifex_LeafA"],
    "flower_red": [LX + "M_Lifex_FlowerRed", LX + "M_Lifex_FruitRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold", LX + "M_Lifex_FruitYellow"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flame": ["/Game/Materials/CEO/M_CEO_Flame", SG + "M_SGN_GlowWarm"],
    "water": [PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "pool_floor": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "foam": [PL + "M_PLZ_White", LX + "M_Lifex_UmbCream"],
    "jet": [PL + "M_PLZ_Jet", PL + "M_PLZ_Water"],
}

# Real kit meshes (each loaded before anything is destroyed; a missing mesh is logged once
# here and its builder falls back to a built piece). Paths verified under unreal/Content/.
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",        # pivot at the base, ~9.5 m at scale 1
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",      # ~1 m strap-leaf shrub, pivot at the soil
    "leaf": "/Game/City/StreetLife/SM_Lifex_LeafA",    # crossed leaf card for fallback crowns
}
REAL = {}          # mesh key -> loaded StaticMesh (only the ones that exist)
PALM_H = [950.0]   # SM_ext_palm height at scale 1 (read from its bounds when it loads)

# Invented names only (never a real business). Parks take them in order.
NAMES = ["RIDER'S BREAK", "STANDING SWELL"]
BAR_NAMES = ["THE RIDER BAR", "CURL BAR"]

LOG = []
COUNT = {}
SKIPPED = []
M = {}
RIDES = []         # (ride label, json dict) written at the end of a successful run
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

RIM = 150.0              # plinth runs this far past the footprint on every side (cm)
Z_STEP = 20.0            # deck top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0     # plinth starts this far under the lowest ground (cm)
INNER_HALF = 3000.0      # buildable square half-size: 90 m block less OP.EDGE_KEEP a side
GRID = 250.0             # ground-scan grid pitch (cm)
MAX_RANGE_BLOCK = 150.0  # max ground height range under a plinth inside the blocks (cm)
MAX_RANGE_RIM = 200.0    # max ground height range under a plinth on the rim bands (cm)
MARGIN = 100.0           # clearance margin round a plinth (cm)

PARK_W, PARK_D, PARK_H = 4600.0, 4000.0, 1100.0  # surf park footprint and claimed height

# The dry rim bands beyond the district's edge roads (same rects beach_resort.py uses).
SOUTH_BAND = (-136000.0, -56000.0, -128000.0, -122000.0)  # south of S10, faces south (-y)
WEST_BAND = (-146000.0, -140000.0, -118000.0, -98000.0)    # west of K, faces west (-x)

# Ring-3 road rects a park never touches (streets live here; parks keep 500 cm clear).
ROAD_RECTS = [
    (-139330.0, -7330.0, -121500.0, -118500.0),    # south edge road
    (-139330.0, -136330.0, -121500.0, 109500.0),   # outer (west) edge road
    (-127330.0, -124330.0, -121500.0, 109500.0),   # J-K avenue
    (-139330.0, -115330.0, -109500.0, -106500.0),  # cross street between S9 and S10
]

RIDES_DIR = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides"))


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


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
    log(f"materials: {len(M)} existing assets loaded, none created")


def load_real_meshes():
    """The real kit meshes that exist (loaded before anything is destroyed, like the
    materials). A missing mesh is logged once here and its builder uses the fallback."""
    for key, path in MESH_PATHS.items():
        sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
        if sm is None:
            log(f"  note: real mesh {key} missing ({path}): built piece used instead")
            continue
        REAL[key] = sm
        if key == "palm":
            try:
                bb = sm.get_bounding_box()
                PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
            except Exception as e:  # noqa: BLE001
                log(f"  note: palm bounds not read ({e}); assuming {PALM_H[0]:.0f} cm")
    log(f"real meshes: {len(REAL)} of {len(MESH_PATHS)} loaded"
        + (f"; palm {PALM_H[0]:.0f} cm tall at scale 1" if "palm" in REAL else ""))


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pwrpx_ actor to clean up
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "lit", "water", "jet", "bulb", "lantern", "wire", "sign", "uplight",
             "flame", "foam", "candle", "warm")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A park builds into its own Batch, merged only if
    its spot checks out, so a failed park leaves nothing behind."""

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
        """A cone centred on x, y, z, apex up, its axis along local z before the turn."""
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (its own size/pivot, scale factors about that pivot)."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def snapshot(self):
        return ({k: len(v) for k, v in self.q.items()}, len(self.texts), len(self.lights))

    def rollback(self, snap):
        counts, nt, nl = snap
        for k in [k for k in self.q if k not in counts]:
            del self.q[k]
        for k, n in counts.items():
            del self.q[k][snap[k]:]
        del self.texts[nt:]
        del self.lights[nl:]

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
    """A label that is unique in the run (a re-run destroys all pwrpx_ actors first, so per-run is enough)."""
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
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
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
    """The WurkRide actor for the ride system at a lane lip: found by label and by tag."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Rides")
    try:
        a.set_editor_property("tags", list(a.tags) + [unreal.Name("WurkRide")])
        log("  ride mark %s tagged WurkRide at (%.0f,%.0f,%.0f)" % (P + label, x, y, z))
    except Exception as e:  # noqa: BLE001
        log("  ride mark %s at (%.0f,%.0f,%.0f) (tag not set: %s; find it by label)" % (P + label, x, y, z, e))
    bump("ride marks")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz.
    box() takes lx, ly, z0 (bottom), z1 (top), sx (along x), sy (along y)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def at(self, lx, ly):
        """World (x, y) of a frame-local point (alias of world(), for the slope builders)."""
        return self.world(lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def cone(self, label, mk, lx, ly, zc, length, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + zc, length, r, self.yaw)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def bar(self, label, mk, lx0, ly0, z0, lx1, ly1, z1, thick):
        """A straight square beam between two local points (for rails, legs, braces)."""
        x0, y0 = self.world(lx0, ly0)
        x1, y1 = self.world(lx1, ly1)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        # positive pitch raises local +x (fix2_arts_life precedent): the old negated pitch
        # tilted every bar against its own slope
        pitch = math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz > 0 else -90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, self.oz + (z0 + z1) / 2.0,
                   ln, thick, thick, yaw, pitch)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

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
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


# ------------------------------------------------------------------ site layout
# Two standing-wave lanes along local x. Lane centres ly -420 / +420, each 660 wide
# (inner faces at |ly| 90 and 750). The lip is at lx 750 (top z 300), the toe at lx -650,
# then a submerged apron runs to lx -1000 into the catch basin (water top -25).
LANES = (-420.0, 420.0)
LANE_HALF = 330.0
LIP_X, LIP_Z = 750.0, 300.0
TOE_X = -650.0
NSTEPS = 12                                # twelve walkable treads from the lip down
STEP_RUN = (LIP_X - TOE_X) / NSTEPS        # tread depth along x (~117 cm)
STEP_DROP = (LIP_Z - 37.5) / (NSTEPS - 1)  # tread-to-tread drop (~24 cm)
APRON_X0, APRON_TOP = -1000.0, -50.0       # submerged toe apron (below the water)
WATER_TOP = -25.0      # open water surface in the catch basin
POOL_FLOOR = -150.0    # basin floor top
WALL_T = 40.0          # basin and lane wall thickness

# Catch-basin hole in the podium (walls included): the plinth and deck are built as four
# strips round it, so the basin floor, walls and water are never sealed under a slab.
BASIN = {"x0": -1680.0, "x1": -580.0, "y0": -880.0, "y1": 880.0}


def platform(b, cx, cy, yaw, w, d, mn, mx):
    """The park's own stone plinth (solid, from under the lowest ground) with a paved deck on
    top (deck top mx + Z_STEP), built as strips round the open catch-basin hole. A pale border
    band runs round the deck edge, 2 cm proud of it. Returns the deck top z."""
    deck = mx + Z_STEP
    hx0, hx1, hy0, hy1 = BASIN["x0"], BASIN["x1"], BASIN["y0"], BASIN["y1"]
    ow, od = w + 2 * RIM, d + 2 * RIM
    # Build through a frame so local coords land in world space.
    f = Frame(b, cx, cy, deck, yaw)
    pw, pd = w / 2.0, d / 2.0
    # frame-local extent of the build, from the plinth rim past the deck edge
    ex, ey = ow / 2.0, od / 2.0
    strips = [(-ex, ex, hy1, ey),      # north of the hole
              (-ex, ex, -ey, hy0),     # south of the hole
              (-ex, hx0, hy0, hy1),    # west of the hole
              (hx1, ex, hy0, hy1)]     # east of the hole
    for (sx0, sx1, sy0, sy1) in strips:
        if sx1 - sx0 < 0.5 or sy1 - sy0 < 0.5:
            continue
        f.box("plinth", "stone", (sx0 + sx1) / 2.0, (sy0 + sy1) / 2.0,
              (mn - PLINTH_BELOW) - deck, -12.0, sx1 - sx0, sy1 - sy0)
        # paver deck slabs sit inside the footprint only (the rim shows stone)
        dx0, dx1 = max(sx0, -pw), min(sx1, pw)
        dy0, dy1 = max(sy0, -pd), min(sy1, pd)
        if dx1 - dx0 > 0.5 and dy1 - dy0 > 0.5:
            f.box("deck", "pavers", (dx0 + dx1) / 2.0, (dy0 + dy1) / 2.0, -12.0, 0.0,
                  dx1 - dx0, dy1 - dy0)
    # border band: the north/south strips run full length, the east/west strips fit between
    # them, so neighbours butt edge to edge with no coplanar overlap
    for lx, ly, sx, sy in ((0.0, -(pd - 30.0), w, 60.0),
                           (0.0, pd - 30.0, w, 60.0),
                           (-(pw - 30.0), 0.0, 60.0, d - 120.0),
                           (pw - 30.0, 0.0, 60.0, d - 120.0)):
        wx, wy = rel(cx, cy, yaw, lx, ly)
        b.box("deck_band", "pavers_light", wx, wy, deck + 0.5, sx, sy, 3.0, yaw=yaw)
    bump("plinth")
    return deck


def lane_beds(f):
    """The two stepped ride beds: twelve walkable steps per lane from the lip down to a
    submerged toe apron, a water sheet on every tread, foam at the lip and the toe, and a
    white lip bar across both lanes. Steps butt with a 2 cm overlap; tops differ, so nothing
    is coplanar."""
    for lane in LANES:
        for k in range(NSTEPS):
            x1 = LIP_X - STEP_RUN * k
            x0 = x1 - STEP_RUN
            top = LIP_Z - STEP_DROP * k
            f.box("ride_step", "stone_white", (x0 + x1) / 2.0, lane, -160.0, top,
                  STEP_RUN + 2.0, 2 * LANE_HALF + 4.0)
            # water sheet lying on the tread, 1 cm proud of it
            f.box("ride_sheet", "water", (x0 + x1) / 2.0 + 5.0, lane, top + 0.5, top + 4.5,
                  STEP_RUN - 20.0, 2 * LANE_HALF - 20.0)
        # submerged toe apron running into the basin (its top sits below the water)
        f.box("ride_apron", "pool_floor", (APRON_X0 + TOE_X) / 2.0, lane, -170.0, APRON_TOP,
              TOE_X - APRON_X0 + 2.0, 2 * LANE_HALF + 4.0)
        # foam where the sheet breaks at the lip (sitting in the sheet) and at the toe
        f.box("ride_foam_lip", "foam", LIP_X - 60.0, lane, LIP_Z + 2.0, LIP_Z + 5.5,
              130.0, 2 * LANE_HALF - 60.0)
        f.box("ride_foam_toe", "foam", TOE_X - 120.0, lane, WATER_TOP - 1.0, WATER_TOP + 2.0,
              260.0, 2 * LANE_HALF - 60.0)
    # white lip bar across both lanes, butting the first treads (top 1 cm under them is
    # avoided: it stands 12 cm proud so riders see the lip edge)
    f.box("ride_lip", "stone_white", LIP_X + 20.0, 0.0, 288.0, 312.0, 44.0, 1620.0)
    bump("ride beds")


def lane_walls(f):
    """Outer and divider walls flanking the lanes, coping on top, padded bolsters facing the
    water, each bolster run broken every 300 cm so joints stay closed."""
    for wy in (-770.0, 0.0, 770.0):
        f.box("lane_wall", "stone_light", 50.0, wy, -160.0, 380.0, 1500.0, WALL_T)
        f.box("lane_coping", "stone_white", 50.0, wy, 378.0, 392.0, 1504.0, WALL_T + 16.0)
    for wy, faces in ((-750.0, (1.0,)), (750.0, (-1.0,)), (-90.0, (-1.0,)), (90.0, (1.0,))):
        for sgn in faces:
            cx = wy + sgn * 30.0
            x = -650.0
            while x < 100.0:   # pads run where the ride bed is low; the walls guard the top half
                seg = min(300.0, 100.0 - x)
                if seg > 60.0:
                    f.box("lane_pad", "cushion", x + seg / 2.0, cx, 60.0, 200.0, seg - 10.0, 56.0)
                x += 300.0
    bump("lane walls")


def pump_house(f, rng):
    """The wave generator behind the lip: render housing, nozzle mouths with grille bars and
    water jets running out over the lip, a cap, cooling fins, a service door and a name plate."""
    f.box("pump_house", "render", 975.0, 0.0, 0.0, 430.0, 350.0, 1680.0)
    f.box("pump_plinth", "stone", 975.0, 0.0, -2.0, 12.0, 370.0, 1700.0)
    f.box("pump_cap", "dark_metal", 975.0, 0.0, 428.0, 446.0, 370.0, 1700.0)
    for lane in LANES:
        for dx in (-140.0, 0.0, 140.0):
            f.box("pump_nozzle", "black", 794.0, lane + dx, 250.0, 310.0, 24.0, 90.0)
            for v in range(3):  # grille bars across each mouth, proud of the face
                f.box("pump_grille", "steel", 806.0, lane + dx - 30.0 + 30.0 * v, 258.0, 302.0, 8.0, 8.0)
            # water sheet shooting out over the lip bar (1 cm clear of its top)
            f.box("pump_jet", "jet", 745.0, lane + dx, 313.0, 319.0, 120.0, 64.0)
    for dx in (-150.0, -50.0, 50.0, 150.0):       # cooling fins on the back face
        f.box("pump_fin", "dark_metal", 975.0 + dx, 844.0, 20.0, 400.0, 8.0, 12.0)
    # panel-joint bands across the front face (clear of the nozzle mouths)
    for bz in (120.0, 240.0, 360.0):
        f.box("pump_band", "dark_metal", 799.0, 0.0, bz, bz + 8.0, 6.0, 1680.0)
    f.box("pump_plate", "dark_metal", 975.0, 845.0, 150.0, 230.0, 340.0, 8.0)
    f.text("pump_plate", "SWELL-9", 975.0, 851.0, 190.0, 56.0, (190, 240, 255), yaw=90.0)
    # service door on the south face, with a step on the deck
    f.box("pump_door", "dark_metal", 975.0, -845.0, 12.0, 212.0, 96.0, 12.0)
    f.box("pump_door_step", "stone", 975.0, -890.0, -2.0, 10.0, 140.0, 80.0)
    bump("pump houses")


def catch_basin(f):
    """Open catch basin at the foot of the lanes: tiled floor, stone walls (the west wall in
    two runs round a steps gap), open water, coping sunk into the wall tops, underwater
    ledges and solid entry steps. The east side stays open: the ride aprons run into it."""
    x0, x1, y0, y1 = BASIN["x0"] + WALL_T, BASIN["x1"], BASIN["y0"] + WALL_T, BASIN["y1"] - WALL_T
    cx = (x0 + x1) / 2.0
    f.box("basin_floor", "pool_floor", cx, 0.0, POOL_FLOOR - 20.0, POOL_FLOOR,
          (x1 - x0) + 2 * WALL_T, (y1 - y0) + 2 * WALL_T)
    f.box("basin_water", "water", cx, 0.0, POOL_FLOOR + 2.0, WATER_TOP, x1 - x0, y1 - y0)
    # south and north walls, full height from under the floor
    f.box("basin_wall_s", "stone_light", cx, y0 - WALL_T / 2.0, POOL_FLOOR - 20.0, 10.0,
          (x1 - x0) + 2 * WALL_T, WALL_T)
    f.box("basin_wall_n", "stone_light", cx, y1 + WALL_T / 2.0, POOL_FLOOR - 20.0, 10.0,
          (x1 - x0) + 2 * WALL_T, WALL_T)
    # west wall in two runs round the steps gap (ly -180..180)
    for (g0, g1) in ((y0, -180.0), (180.0, y1)):
        f.box("basin_wall_w", "stone_light", x0 - WALL_T / 2.0, (g0 + g1) / 2.0,
              POOL_FLOOR - 20.0, 10.0, WALL_T, g1 - g0)
    # coping sunk 2 into the wall tops (top +18, butting the deck edge)
    f.box("basin_coping_s", "stone_white", cx, y0 - WALL_T / 2.0, 8.0, 18.0,
          (x1 - x0) + 2 * WALL_T, WALL_T + 16.0)
    f.box("basin_coping_n", "stone_white", cx, y1 + WALL_T / 2.0, 8.0, 18.0,
          (x1 - x0) + 2 * WALL_T, WALL_T + 16.0)
    for (g0, g1) in ((y0, -180.0), (180.0, y1)):
        f.box("basin_coping_w", "stone_white", x0 - WALL_T / 2.0, (g0 + g1) / 2.0, 8.0, 18.0,
              WALL_T + 16.0, g1 - g0)
    # underwater ledges along the south, north and west walls (visible under the surface)
    f.box("basin_ledge_s", "pool_floor", cx, y0 + 40.0, -84.0, -60.0, (x1 - x0) - 60.0, 80.0)
    f.box("basin_ledge_n", "pool_floor", cx, y1 - 40.0, -84.0, -60.0, (x1 - x0) - 60.0, 80.0)
    f.box("basin_ledge_w0", "pool_floor", x0 + 40.0, (y0 - 180.0) / 2.0, -84.0, -60.0, 80.0, (-180.0 - y0) - 140.0)
    f.box("basin_ledge_w1", "pool_floor", x0 + 40.0, (180.0 + y1) / 2.0, -84.0, -60.0, 80.0, (y1 - 180.0) - 140.0)
    # white tile bands at the waterline on the inner wall faces (2 cm into the wall)
    f.box("basin_tile_s", "pool_floor", cx, y0 + 1.0, -45.0, -15.0, (x1 - x0) - 20.0, 6.0)
    f.box("basin_tile_n", "pool_floor", cx, y1 - 1.0, -45.0, -15.0, (x1 - x0) - 20.0, 6.0)
    f.box("basin_tile_w0", "pool_floor", x0 + 1.0, (y0 - 180.0) / 2.0, -45.0, -15.0, 6.0, (-180.0 - y0) - 148.0)
    f.box("basin_tile_w1", "pool_floor", x0 + 1.0, (180.0 + y1) / 2.0, -45.0, -15.0, 6.0, (y1 - 180.0) - 148.0)
    # solid entry steps through the west gap: a nosing tread proud of the deck on the
    # outer side, then solid treads stepping down eastward into the basin water
    for k, top in enumerate((2.0, -28.0, -58.0, -88.0, -118.0)):
        f.box("basin_step", "stone_white", -1690.0 + 60.0 * k, 0.0, POOL_FLOOR, top, 60.0, 320.0)
    bump("catch basins")


def bleachers(f):
    """Four-tier viewing bleachers south of the lanes, every seat facing the water: solid
    tiers, a bench seat slab on each, side steps and rails on the top tier."""
    for i in range(4):
        y1 = -1050.0 - 140.0 * i
        y0 = y1 - 140.0
        top = 60.0 * (i + 1)
        f.box("bleach_tier", "stone", -400.0, (y0 + y1) / 2.0, -160.0, top, 2000.0, 140.0)
        f.box("bleach_seat", "stone_white", -400.0, y1 - 55.0, top - 2.0, top + 8.0, 1960.0, 56.0)
        # seat back on every tier but the first, at the back of the tier (sitters face +y)
        if i > 0:
            f.box("bleach_back", "stone_white", -400.0, y0 + 12.0, top - 2.0, top + 46.0, 1960.0, 10.0)
    # side steps at both ends, clear of the tier ends, from the deck to the top tier
    for sx in (-1470.0, 670.0):
        for i in range(4):
            y1 = -1050.0 - 140.0 * i
            f.box("bleach_stair", "stone_light", sx, y1 - 70.0, -2.0, 60.0 * (i + 1), 120.0, 140.0)
    # rails: posts and a top rail along the back and both ends of the top tier
    for px in range(-1400, 601, 250):
        f.bar("bleach_rail_post", "dark_metal", float(px), -1590.0, 240.0, float(px), -1590.0, 340.0, 8.0)
    f.bar("bleach_rail_top", "dark_metal", -1400.0, -1590.0, 340.0, 600.0, -1590.0, 340.0, 8.0)
    for py in (-1050.0, -1590.0):
        for sy in (-1450.0, 650.0):
            f.bar("bleach_rail_post", "dark_metal", sy, py, 0.0 if py > -1100.0 else 240.0,
                  sy, py, 110.0 if py > -1100.0 else 340.0, 8.0)
    bump("bleachers")


def cafe(f, rng, cx, cy, yaw, name):
    """The cafe: stone pad, fluted counter with a stone top, stools, a back bar with lit bottle
    shelves, a post canopy with a fabric roof and hanging lanterns, a lit invented-name sign
    and a menu board. The counter front faces yaw."""
    c = f.sub(cx, cy, yaw)
    c.box("cafe_pad", "stone", 0.0, 0.0, -2.0, 6.0, 940.0, 740.0)
    c.box("cafe_base", "render", -55.0, 0.0, 4.0, 100.0, 66.0, 360.0)
    c.box("cafe_top", "stone_white", -48.0, 0.0, 98.0, 108.0, 92.0, 388.0)
    lyv = -170.0
    while lyv <= 170.0:
        c.box("cafe_fin", "dark_metal", -19.0, lyv, 10.0, 94.0, 4.0, 8.0)
        lyv += 22.0
    c.box("cafe_led", "warm_glow", -20.0, 0.0, 94.0, 96.0, 16.0, 330.0)
    for i in range(4):
        sy = -135.0 + 90.0 * i
        c.cyl("cafe_stool_base", "black", 60.0, sy, 4.0, 10.0, 20.0)
        c.cyl("cafe_stool_post", "steel", 60.0, sy, 8.0, 74.0, 3.0)
        c.cyl("cafe_stool_seat", "cushion", 60.0, sy, 72.0, 82.0, 20.0)
    c.box("cafe_back", "render", -360.0, 0.0, 4.0, 120.0, 60.0, 380.0)
    for z in (150.0, 210.0, 270.0):
        c.box("cafe_shelf", "dark_metal", -326.0, 0.0, z, z + 6.0, 44.0, 360.0)
        c.box("cafe_strip", "warm_glow", -326.0, 0.0, z - 4.0, z - 2.0, 40.0, 350.0)
        for i in range(9):
            by = -160.0 + 40.0 * i + rng.uniform(-4.0, 4.0)
            c.cyl("cafe_bottle", "flower_gold" if (i + int(z)) % 2 else "glass_teal",
                  -326.0, by, z + 6.0, z + 34.0, 7.0)
    c.box("cafe_panel", "dark_metal", -392.0, 0.0, 120.0, 330.0, 8.0, 380.0)
    for sx, sy in ((-260.0, -260.0), (-260.0, 260.0), (140.0, -260.0), (140.0, 260.0)):
        c.box("cafe_post", "dark_metal", sx, sy, 4.0, 336.0, 16.0, 16.0)
    c.box("cafe_roof", "awning_cream", -60.0, 0.0, 334.0, 348.0, 480.0, 580.0)
    c.box("cafe_valance_f", "awning_cream", 180.0, 0.0, 306.0, 336.0, 8.0, 580.0)
    c.box("cafe_valance_b", "awning_cream", -300.0, 0.0, 306.0, 336.0, 8.0, 580.0)
    for sgn in (-1.0, 1.0):
        c.box("cafe_valance_s", "awning_cream", -60.0, sgn * 286.0, 306.0, 336.0, 480.0, 8.0)
    for i, (lxv, lyv2) in enumerate(((-160.0, -120.0), (-160.0, 120.0), (20.0, 0.0))):
        c.cyl("cafe_cord", "wire", lxv, lyv2, 306.0, 337.0, 1.2)
        c.ell("cafe_lantern", "warm_glow", lxv, lyv2, 294.0, 11.0, 11.0, 13.0)
        if i == 0:
            c.light("cafe_light", lxv, lyv2, 288.0, 420.0, 1100.0)
    c.box("cafe_sign_panel", "dark_metal", -300.0, 0.0, 346.0, 426.0, 10.0, 340.0)
    c.text("cafe_sign", name, -293.0, 0.0, 387.0, 40.0, (255, 200, 140), yaw=0.0)
    c.box("menu_board", "black", 150.0, -160.0, 126.0, 226.0, 8.0, 120.0)
    for my in (-210.0, -110.0):
        c.box("menu_leg", "dark_metal", 150.0, my, 4.0, 128.0, 8.0, 8.0)
    c.text("menu_text", "RIDER MENU", 156.0, -160.0, 206.0, 18.0, (255, 226, 170), yaw=0.0)
    bump("cafes")


def daybed(f, lx, ly, yaw, canopy_mk):
    """A beach daybed: a low platform with a cushion pad, bolster pillows, a folded towel,
    four posts and a fabric canopy. Faces yaw."""
    d = f.sub(lx, ly, yaw)
    d.box("daybed_base", "dark_metal", 0.0, 0.0, 0.0, 36.0, 220.0, 200.0)
    d.box("daybed_pad", "cushion", 0.0, 0.0, 36.0, 52.0, 200.0, 180.0)
    d.box("daybed_bolster", "cushion", -80.0, 0.0, 52.0, 72.0, 24.0, 150.0)
    for sgn in (-1.0, 1.0):
        d.box("daybed_pillow", "flower_white", -52.0, sgn * 45.0, 52.0, 64.0, 30.0, 40.0)
    d.box("daybed_towel", "flower_gold", 50.0, 0.0, 52.0, 55.0, 70.0, 50.0)
    for sx in (-100.0, 100.0):
        for sy in (-90.0, 90.0):
            d.box("daybed_post", "dark_metal", sx, sy, 0.0, 250.0, 10.0, 10.0)
    d.box("daybed_canopy", canopy_mk, 0.0, 0.0, 250.0, 262.0, 240.0, 220.0)
    d.box("daybed_valance", canopy_mk, 110.0, 0.0, 226.0, 250.0, 6.0, 210.0)
    bump("daybeds")


def lounger(f, lx, ly, yaw):
    """A poolside lounger: a dark frame, a cushion pad, a stepped reclined back, a towel.
    The sitter's feet point along +lx of its frame."""
    lf = f.sub(lx, ly, yaw)
    for u in (-68.0, 68.0):
        for v in (-24.0, 24.0):
            lf.box("lounger_leg", "black", u, v, 0.0, 30.0, 6.0, 6.0)
    lf.box("lounger_frame", "dark_metal", 0.0, 0.0, 28.0, 38.0, 176.0, 64.0)
    lf.box("lounger_pad", "cushion", 0.0, 0.0, 36.0, 48.0, 168.0, 58.0)
    lf.box("lounger_back0", "cushion", -82.0, 0.0, 36.0, 52.0, 14.0, 58.0)
    lf.box("lounger_back1", "cushion", -90.0, 0.0, 50.0, 86.0, 14.0, 58.0)
    lf.box("lounger_towel", "flower_white", 30.0, 0.0, 46.0, 51.0, 100.0, 40.0)
    bump("loungers")


def umbrella(f, lx, ly, mk):
    """A parasol: a weighted base, a pole, a fabric cone canopy and a finial ball."""
    f.cyl("umb_base", "dark_metal", lx, ly, 0.0, 9.0, 26.0)
    f.cyl("umb_pole", "steel", lx, ly, 9.0, 245.0, 2.5)
    f.cone("umb_canopy", mk, lx, ly, 273.0, 60.0, 145.0)
    f.ell("umb_finial", "brass", lx, ly, 306.0, 5.0, 5.0, 5.0)
    bump("umbrellas")


def bistro_set(f, rng, lx, ly, yaw):
    """A round cafe table with two stools."""
    t = f.sub(lx, ly, yaw)
    t.cyl("bistro_base", "dark_metal", 0.0, 0.0, 0.0, 8.0, 24.0)
    t.cyl("bistro_post", "steel", 0.0, 0.0, 6.0, 72.0, 3.0)
    t.cyl("bistro_top", "table_top", 0.0, 0.0, 70.0, 78.0, 45.0)
    for sgn in (-1.0, 1.0):
        t.cyl("bistro_stool_base", "dark_metal", sgn * 90.0, 0.0, 0.0, 6.0, 18.0)
        t.cyl("bistro_stool_post", "steel", sgn * 90.0, 0.0, 4.0, 52.0, 3.0)
        t.cyl("bistro_stool_seat", "cushion", sgn * 90.0, 0.0, 50.0, 60.0, 18.0)
    bump("bistro sets")


def palm(f, rng, lx, ly, z0, h, uplight=True, light=False):
    """A palm with an uplight: the real SM_ext_palm mesh scaled to h above the soil when
    it loads, else a slim ringed trunk with a slight lean and a leaf-card crown. The rng
    draws are the same either way, so every later jittered piece lands where it landed."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    fronds = [(k * 360.0 / 9.0 + rng.uniform(-8.0, 8.0), rng.uniform(-30.0, 30.0)) for k in range(9)]
    if "palm" in REAL:               # pivot at the base; bounds height set the scale at load
        s = h / PALM_H[0]
        f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, z0, yaw=la, sx=s)
        bump("palms real")
        if uplight:
            f.cyl("palm_uplight", "bulb_warm", lx, ly, z0 + 2.0, z0 + 7.0, 18.0)
            f.ell("palm_uplight_glow", "warm_glow", lx, ly, z0 + 14.0, 24.0, 24.0, 10.0)
        if light:
            f.light("palm_light", lx, ly, z0 + 120.0, 200.0, 700.0)
        bump("palms")
        return
    segs, sh = 7, (h - 60.0) / 7.0
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "palm_bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    for a, tilt in fronds:  # leaf-card crown, no smooth blobs
        if "leaf" in REAL:
            f.mesh("palm_leaf", MESH_PATHS["leaf"], None, x, y, top + 30.0, yaw=a, pitch=tilt, sx=2.6)
        else:
            f.ell("palm_leaf", "leaf", x, y, top + 30.0, 120.0, 26.0, 8.0, yaw=a, pitch=tilt)
    f.ell("palm_nuts", "flower_gold", x, y, top, 22.0, 22.0, 22.0)
    if uplight:
        f.cyl("palm_uplight", "bulb_warm", lx, ly, z0 + 2.0, z0 + 7.0, 18.0)
        f.ell("palm_uplight_glow", "warm_glow", lx, ly, z0 + 14.0, 24.0, 24.0, 10.0)
    if light:
        f.light("palm_light", lx, ly, z0 + 120.0, 200.0, 700.0)
    bump("palms")


def planter_bed(f, rng, lx, ly, length, width):
    """A long low stone planter with clipped shrubs and a flower edge (length along lx)."""
    h, t = 40.0, 16.0
    x0, x1, y0, y1 = lx - length / 2.0, lx + length / 2.0, ly - width / 2.0, ly + width / 2.0
    for i, (a0, a1, b0, b1) in enumerate(((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1),
                                         (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t))):
        f.box("bed_wall", "stone", (a0 + a1) / 2.0, (b0 + b1) / 2.0, -2.0, h, a1 - a0, b1 - b0)
        if i < 2:
            f.box("bed_cap", "stone_white", (a0 + a1) / 2.0, (b0 + b1) / 2.0, h - 2.0, h + 2.0,
                  a1 - a0 + 4.0, b1 - b0)
        else:
            f.box("bed_cap", "stone_white", (a0 + a1) / 2.0, (b0 + b1) / 2.0, h - 2.0, h + 2.0,
                  a1 - a0, b1 - b0 - 4.0)
    f.box("bed_soil", "soil", lx, ly, h - 6.0, h, length - 2 * t, width - 2 * t)
    n = max(2, int(length / 90.0))
    for i in range(n):
        x = lx - length / 2.0 + 60.0 + (length - 120.0) * i / max(1, n - 1)
        if "shrub" in REAL:
            f.mesh("bed_shrub", MESH_PATHS["shrub"], None, x, ly, h,
                   yaw=float((int(x * 3) + int(ly * 7)) % 360), sx=0.55)
        else:
            f.ell("bed_shrub", "box_leaf", x, ly, h + 28.0, 28.0, width * 0.22, 28.0)
        if i % 2 == 0:
            f.ell("bed_flower", "flower_red", x + 16.0, ly - width * 0.18, h + 22.0, 11.0, 10.0, 8.0)
    bump("planter beds")


def tiki_torch(f, lx, ly, light=False):
    """A tiki torch: a slim pole, a cup, a flame card and a warm glow."""
    f.cyl("torch_pole", "bark", lx, ly, 0.0, 150.0, 3.5)
    f.cyl("torch_cup", "dark_metal", lx, ly, 148.0, 165.0, 7.0)
    f.ell("torch_flame", "flame", lx, ly, 175.0, 7.0, 7.0, 12.0)
    f.ell("torch_glow", "warm_glow", lx, ly, 175.0, 14.0, 14.0, 16.0)
    if light:
        f.light("torch_light", lx, ly, 182.0, 220.0, 800.0)
    bump("tiki torches")


def lamp_post(f, lx, ly, light=False):
    """A path lamp: a base, a slim pole, a warm head and a glow lens."""
    f.cyl("lamp_base", "dark_metal", lx, ly, 0.0, 12.0, 14.0)
    f.cyl("lamp_pole", "dark_metal", lx, ly, 10.0, 360.0, 5.0)
    f.box("lamp_head", "dark_metal", lx, ly, 358.0, 380.0, 40.0, 24.0)
    f.ell("lamp_glow", "warm_glow", lx, ly, 352.0, 16.0, 10.0, 8.0)
    if light:
        f.light("lamp_light", lx, ly, 348.0, 300.0, 1000.0)
    bump("lamps")


def bollard(f, lx, ly):
    """A low stone bollard with a dark cap."""
    f.cyl("bollard_body", "stone", lx, ly, 0.0, 80.0, 14.0)
    f.cyl("bollard_cap", "dark_metal", lx, ly, 78.0, 88.0, 15.0)
    bump("bollards")


def festoon(f, p0, p1):
    """One festoon wire between two pole tops (world-lx/ly tuples with z): two sagging bars
    and warm bulbs every ~150 cm along the dip."""
    (ax, ay, az), (bx, by, bz) = p0, p1
    dist = math.hypot(bx - ax, by - ay)
    n = max(2, int(dist / 150.0))
    pts = []
    for k in range(n + 1):
        t = k / n
        sag = 45.0 * math.sin(math.pi * t)
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, (az + (bz - az) * t) - sag))
    for (sx, sy, sz), (ex, ey, ez) in zip(pts, pts[1:]):
        wx0, wy0 = f.world(sx, sy)
        wx1, wy1 = f.world(ex, ey)
        dx, dy, dz = wx1 - wx0, wy1 - wy0, ez - sz
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5:
            continue
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz > 0 else -90.0)
        f.b.box("festoon_wire", "wire", (wx0 + wx1) / 2.0, (wy0 + wy1) / 2.0,
                f.oz + (sz + ez) / 2.0, ln, 2.0, 2.0, yaw, pitch)
    for (qx, qy, qz) in pts[1:-1]:
        f.ell("festoon_bulb", "bulb_warm", qx, qy, qz - 8.0, 5.0, 5.0, 6.0)
        f.ell("festoon_glow", "warm_glow", qx, qy, qz - 8.0, 9.0, 9.0, 10.0)
    bump("festoon wires")


def entry_sign(f, name):
    """The park entry sign on the east deck edge: two stone pillars, a panel and lit
    invented-name text facing east, washed by a shadowless light."""
    for sy in (-260.0, 260.0):
        f.box("sign_pillar", "stone", 2050.0, sy, 0.0, 420.0, 60.0, 60.0)
        f.box("sign_cap", "stone_white", 2050.0, sy, 418.0, 434.0, 76.0, 76.0)
    f.box("sign_panel", "dark_metal", 2050.0, 0.0, 180.0, 400.0, 24.0, 470.0)
    f.text("sign_name", name, 2064.0, 0.0, 330.0, 64.0, (255, 214, 150), yaw=0.0)
    f.text("sign_sub", "STANDING WAVE PARK", 2064.0, 0.0, 230.0, 30.0, (190, 225, 255), yaw=0.0)
    f.light("sign_wash", 2180.0, 0.0, 330.0, 350.0, 1100.0, (255, 214, 170))
    bump("entry signs")


def steps_down(b, clear, f, mn, deck, what):
    """Stone steps from the deck's +y edge down to the traced ground when the deck
    stands more than 25 cm proud there."""
    gx, gy = f.world(1400.0, PARK_D / 2.0 + 260.0)
    gz = clear.ground(gx, gy)
    if gz is None:
        log(f"  steps at {what}: no ground outside the deck, none built")
        return 0
    drop = deck - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n < 1 or n > 12 or drop / n > 17.5:
        log(f"  steps at {what}: drop {drop:.0f} cm too steep for {n} risers, none built")
        return 0
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    cxw, cyw = f.world(1400.0, PARK_D / 2.0 + run / 2.0 + 4.0)
    x0, x1, y0, y1 = rect_bounds(cxw, cyw, 980.0, run + 80.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, gz - 40.0, deck, margin=0.0, what=what):
        return 0
    for k in range(n - 1):
        cly = PARK_D / 2.0 + 17.0 + 34.0 * k
        top = -rise * (k + 1)
        f.box("step_tread", "stone_light", 1400.0, cly, gz - 40.0 - deck, top, 900.0, 34.0)
    for sgn in (-1.0, 1.0):
        f.box("step_cheek", "stone", 1400.0 + sgn * 470.0, PARK_D / 2.0 + run / 2.0,
              gz - 40.0 - deck, 8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, gz - 40.0, deck)
    bump("step flights")
    return n


# ------------------------------------------------------------------ the park
def build_park(f, rng, name, bar_name, ride_n0):
    """Everything in one wave rider park (local coords, deck top = frame oz). Seats and fronts
    face the lanes, so every seat looks at the riding whatever yaw the park was built at."""
    pcx, pcy = 0.0, 0.0  # between the lanes

    def face(px, py):
        return math.degrees(math.atan2(pcy - py, pcx - px)) - f.yaw

    lane_beds(f)
    lane_walls(f)
    pump_house(f, rng)
    catch_basin(f)
    bleachers(f)
    # cafe on the north-east deck, front facing the lanes
    cafe(f, rng, 1400.0, 1250.0, face(1400.0, 1250.0), bar_name)
    # sun deck on the north-west: loungers facing the lanes, daybeds, a bistro set
    for i, ux in enumerate((-1750.0, -1450.0, -1150.0, -850.0)):
        lounger(f, ux, 1500.0, face(ux, 1500.0))
        if i % 2 == 0:
            umbrella(f, ux + 150.0, 1700.0, "awning_red" if i % 4 == 0 else "umbrella")
    daybed(f, -1750.0, 1000.0, face(-1750.0, 1000.0), "awning_cream")
    daybed(f, -1150.0, 1000.0, face(-1150.0, 1000.0), "awning_teal")
    bistro_set(f, rng, -650.0, 1300.0, face(-650.0, 1300.0))
    # ride handover: one WurkRide mark per lane lip, plus the centreline jsons below
    ride_ids = []
    for li, lane in enumerate(LANES):
        tag = f"lane{li + 1}"
        top_w = f.world(LIP_X - 60.0, lane)
        ride_mark("ride_%d" % (ride_n0 + li), top_w[0], top_w[1], f.oz + LIP_Z + 30.0)
        pts = [[round(top_w[0], 1), round(top_w[1], 1), round(f.oz + LIP_Z + 60.0, 1)]]
        for k in range(0, NSTEPS, 3):
            top = LIP_Z - STEP_DROP * k
            wx, wy = f.world(LIP_X - STEP_RUN * k - STEP_RUN / 2.0, lane)
            pts.append([round(wx, 1), round(wy, 1), round(f.oz + top + 60.0, 1)])
        ex, ey = f.world(-1300.0, lane)
        pts.append([round(ex, 1), round(ey, 1), round(f.oz + WATER_TOP + 90.0, 1)])
        RIDES.append(("ride_%d" % (ride_n0 + li),
                      {"job": "par_wave_rider_park", "ride": "%sride_%d" % (P, ride_n0 + li),
                       "prefix": P, "n": ride_n0 + li, "kind": "standing_wave",
                       "type": "standing_wave", "name": "%s %s" % (name, tag),
                       "width": 2 * LANE_HALF, "width_cm": 2 * LANE_HALF,
                       "top": pts[0], "exit": pts[-1], "points": pts}))
        ride_ids.append(tag)
    log("  rides queued: %s" % ", ".join(ride_ids))
    # planting: corner palms with uplights, beds by the cafe, torches along the lanes
    palm(f, rng, -2100.0, -1850.0, 0.0, rng.uniform(650.0, 850.0), light=True)
    palm(f, rng, 2100.0, -1850.0, 0.0, rng.uniform(650.0, 850.0))
    palm(f, rng, -2100.0, 1850.0, 0.0, rng.uniform(650.0, 850.0))
    palm(f, rng, 2100.0, 1850.0, 0.0, rng.uniform(600.0, 800.0))
    palm(f, rng, -200.0, 1850.0, 0.0, rng.uniform(600.0, 800.0))
    planter_bed(f, rng, 1400.0, 700.0, 500.0, 130.0)
    planter_bed(f, rng, -1400.0, 700.0, 500.0, 130.0)
    planter_bed(f, rng, 0.0, -1850.0, 600.0, 130.0)
    planter_bed(f, rng, 2050.0, 430.0, 300.0, 110.0)
    planter_bed(f, rng, 2050.0, -430.0, 300.0, 110.0)
    for i, tx in enumerate(range(-500, 751, 250)):
        tiki_torch(f, float(tx), -950.0, light=(i == 2))
    lamp_post(f, 1900.0, 1500.0, light=True)
    lamp_post(f, -1900.0, -1900.0)
    for bx in (1400.0, 1700.0, 2000.0):
        bollard(f, bx, 1900.0)
    # festoon wires over the cafe court: four poles, wires round all sides
    pole_tops = []
    for px, py in ((800.0, 800.0), (800.0, 1700.0), (2000.0, 800.0), (2000.0, 1700.0)):
        f.cyl("festoon_pole", "dark_metal", px, py, 0.0, 5.0, 12.0)
        f.cyl("festoon_pole", "dark_metal", px, py, 3.0, 320.0, 4.0)
        pole_tops.append((px, py, 314.0))
        bump("festoon poles")
    for i in range(4):
        p0 = (pole_tops[i][0], pole_tops[i][1], pole_tops[i][2])
        p1 = (pole_tops[(i + 1) % 4][0], pole_tops[(i + 1) % 4][1], pole_tops[(i + 1) % 4][2])
        festoon(f, p0, p1)
    entry_sign(f, name)
    f.light("deck_wash", 0.0, 0.0, 420.0, 380.0, 1400.0, (190, 225, 255))
    bump("wave rider parks")


# ------------------------------------------------------------------ ground scan and spot search
GROUND_WORDS = ("deck", "paving", "pave", "sand", "lawn", "court", "plinth", "pad", "lot", "ground",
                "landscape", "terrain", "walk", "plaza", "floor", "slab", "boardwalk", "stone",
                "marble", "inlay", "grass")
BLOCK_WORDS = ("water", "pool", "lagoon", "roof", "podium", "glass", "umb", "cabana", "canopy", "pergola",
               "wall", "rail", "sign", "house", "gar_slab", "rt_deck", "htl_", "villa_body",
               "villa_core", "bc_house", "sofa", "chair", "lounger", "daybed", "table", "bench",
               "fire", "fountain", "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel",
               "slide", "flume", "wave", "surfl", "palm", "frond", "tree", "leaf", "shrub", "hedge",
               "bush", "flower", "topiary", "ride",
               "bar_counter", "bar_top", "bar_back", "counter", "road", "street", "avenue", "asphalt",
               "kerb", "curb", "lane", "junction", "crossing", "tram", "car_", "veh_",
               "rsrx_", "amwpx_", "bchrx_", "r3tr_", "grdx_", "shotx_")


_world = [None]


def trace_point(x, y, ignore):
    """(z, actor label) of the first hit straight down at (x, y), past HLOD stand-ins; (None, '') on no hit."""
    if _world[0] is None:
        _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(
            _world[0],
            unreal.Vector(x, y, 60000.0), unreal.Vector(x, y, -20000.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
            unreal.DrawDebugTrace.NONE, True)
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
    """True when a traced hit names a surface a park may stand on (never water, a roof, a
    road, furniture or another job's footprint)."""
    if label == "landscape":
        return True
    low = label.lower()
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in GROUND_WORDS)


def clear_of_roads(cx, cy, yaw, w, d):
    """True when the footprint plus its plinth rim keeps 500 cm clear of every ring-3 road rect."""
    x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM + 1000.0, d + 2 * RIM + 1000.0, yaw)
    for rx0, rx1, ry0, ry1 in ROAD_RECTS:
        if x0 < rx1 and rx0 < x1 and y0 < ry1 and ry0 < y1:
            return False
    return True


def try_spot(clear, cx, cy, yaw, w, d, h, max_range, what):
    """A spot check in two stages: 5 quick traces first, then the full grid under the plinth,
    then Clearance, then a cross-check against city_clear's own ground trace. Returns
    (mn, mx, aabb) or (None, reason)."""
    ahw = (w + 2 * RIM) / 2.0
    ahd = (d + 2 * RIM) / 2.0
    r = math.radians(yaw)
    # stage 1: centre and inset corners must all be dry (cheap reject before the full grid)
    quick = [(0.0, 0.0), (ahw - 200.0, ahd - 200.0), (-(ahw - 200.0), ahd - 200.0),
             (ahw - 200.0, -(ahd - 200.0)), (-(ahw - 200.0), -(ahd - 200.0))]
    qz = []
    for dx, dy in quick:
        wx = cx + math.cos(r) * dx - math.sin(r) * dy
        wy = cy + math.sin(r) * dx + math.cos(r) * dy
        z, label = trace_point(wx, wy, [])
        if z is None:
            return None, "no ground under the plinth"
        if not is_dry(label):
            return None, f"water, roof, road or furniture under the plinth ({label})"
        qz.append(z)
    if max(qz) - min(qz) > max_range + 100.0:
        return None, f"ground varies over {max_range:.0f} cm"
    # stage 2: the full grid under the footprint and its rim
    zs = []
    nx = max(3, int(round((w + 2 * RIM) / GRID)))
    ny = max(3, int(round((d + 2 * RIM) / GRID)))
    for i in range(nx + 1):
        for j in range(ny + 1):
            dx = -ahw + (w + 2 * RIM) * i / nx
            dy = -ahd + (d + 2 * RIM) * j / ny
            wx = cx + math.cos(r) * dx - math.sin(r) * dy
            wy = cy + math.sin(r) * dx + math.cos(r) * dy
            z, label = trace_point(wx, wy, [])
            if z is None:
                return None, "no ground under the plinth"
            if not is_dry(label):
                return None, f"water, roof, road or furniture under the plinth ({label})"
            zs.append(z)
    mn, mx = min(zs), max(zs)
    if mx - mn > max_range:
        return None, f"ground varies over {max_range:.0f} cm"
    x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
    why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW - 20.0, mx + Z_STEP + h, margin=MARGIN)
    if why is not None:
        return None, f"blocked by {why}"
    for dx, dy in quick:                       # stand on clear.ground, never on a guessed height
        wx = cx + math.cos(r) * dx - math.sin(r) * dy
        wy = cy + math.sin(r) * dx + math.cos(r) * dy
        gz = clear.ground(wx, wy)
        if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
            return None, "city_clear ground disagrees with the scan"
    return (mn, mx, (x0, x1, y0, y1)), None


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


def block_offsets(lim):
    """Candidate centres round a block centre, nearest first; wider when the footprint is small."""
    offs = [(0.0, 0.0)]
    for step in (500.0, 1000.0, 1500.0):
        if lim >= step:
            for dx, dy in ((step, 0.0), (-step, 0.0), (0.0, step), (0.0, -step),
                           (step, step), (-step, step), (step, -step), (-step, -step)):
                offs.append((dx, dy))
    return offs


def find_block_spot(clear, block_order, w, d, h, max_range, what):
    """The first clear dry level spot on the resort blocks, centre-out per block, or (None, tally)."""
    tally = {}
    for block in block_order:
        yaw = front_yaw(block)
        cxb, cyb = block_centre(block)
        lim = INNER_HALF - 100.0 - max(w, d) / 2.0 - RIM
        if lim < 0:
            tally["footprint too big for the buildable square"] = tally.get(
                "footprint too big for the buildable square", 0) + 1
            continue
        for dx, dy in block_offsets(lim):
            cx, cy = cxb + dx, cyb + dy
            got, reason = try_spot(clear, cx, cy, yaw, w, d, h, max_range, what)
            if got is not None:
                mn, mx, aabb = got
                return {"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                        "where": f"block {block}"}, tally
            tally[reason] = tally.get(reason, 0) + 1
    return None, tally


def find_rim_spot(clear, band, yaw, w, d, h, max_range, what):
    """The first clear dry level spot in a rim band (1000 cm candidate grid), or (None, tally)."""
    tally = {}
    x0, x1, y0, y1 = band
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * (w / 2.0 + RIM) + abs(math.sin(r)) * (d / 2.0 + RIM)
    hy = abs(math.sin(r)) * (w / 2.0 + RIM) + abs(math.cos(r)) * (d / 2.0 + RIM)
    gx0, gx1 = x0 + hx + 100.0, x1 - hx - 100.0
    gy0, gy1 = y0 + hy + 100.0, y1 - hy - 100.0
    if gx0 > gx1 or gy0 > gy1:
        return None, {"band too narrow for the footprint": 1}
    nx = max(1, int((gx1 - gx0) / 1000.0))
    ny = max(1, int((gy1 - gy0) / 1000.0))
    for i in range(nx + 1):
        for j in range(ny + 1):
            cx = gx0 + (gx1 - gx0) * i / max(1, nx)
            cy = gy0 + (gy1 - gy0) * j / max(1, ny)
            if not clear_of_roads(cx, cy, yaw, w, d):
                tally["too near a ring-3 road"] = tally.get("too near a ring-3 road", 0) + 1
                continue
            got, reason = try_spot(clear, cx, cy, yaw, w, d, h, max_range, what)
            if got is not None:
                mn, mx, aabb = got
                return {"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                        "where": f"rim band {band}"}, tally
            tally[reason] = tally.get(reason, 0) + 1
    return None, tally


def write_rides():
    """Write the lane centrelines for the ride system (the rideable handover for these lanes)."""
    if not RIDES:
        log("rides: none built, no json written")
        return
    os.makedirs(RIDES_DIR, exist_ok=True)
    for label, js in RIDES:
        path = os.path.join(RIDES_DIR, label.replace("ride_", P + "ride_") + ".json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(js, fh, indent=1)
        log("ride json: %s (%s, %d points, width %.0f)" % (path, js["kind"], len(js["points"]), js["width"]))


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    load_real_meshes()          # same: a missing mesh only switches builders to their fallback
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
    log(f"destroyed previous {P}* actors (this run only)")
    clear = CC.Clearance(own_prefix=P, log=log)
    blocks = DP.theme_blocks("resort")
    centre = DP.DISTRICTS["resort"]["centre"]
    block_order = sorted(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                                           block_centre(bl)[1] - centre[1]))
    log(f"resort blocks ({len(blocks)}), centre-out order: {', '.join(block_order)}")

    master = Batch()
    built = []
    tally_all = {}
    ride_n = 0
    for idx, (name, bar_name) in enumerate(zip(NAMES, BAR_NAMES)):
        rng = random.Random(1000 + idx)
        rim_first = idx >= 1
        tally = {}
        spot = None
        if rim_first:
            for band, yaw in ((SOUTH_BAND, -90.0), (WEST_BAND, 180.0)):
                spot, t2 = find_rim_spot(clear, band, yaw, PARK_W, PARK_D, PARK_H, MAX_RANGE_RIM, name)
                for k, v in t2.items():
                    tally[k] = tally.get(k, 0) + v
                if spot is not None:
                    break
            if spot is None:
                spot, t2 = find_block_spot(clear, block_order, PARK_W, PARK_D, PARK_H,
                                           MAX_RANGE_BLOCK, name)
                for k, v in t2.items():
                    tally[k] = tally.get(k, 0) + v
        else:
            spot, t2 = find_block_spot(clear, block_order, PARK_W, PARK_D, PARK_H,
                                       MAX_RANGE_BLOCK, name)
            for k, v in t2.items():
                tally[k] = tally.get(k, 0) + v
            if spot is None:
                for band, yaw in ((SOUTH_BAND, -90.0), (WEST_BAND, 180.0)):
                    spot, t2 = find_rim_spot(clear, band, yaw, PARK_W, PARK_D, PARK_H,
                                             MAX_RANGE_RIM, name)
                    for k, v in t2.items():
                        tally[k] = tally.get(k, 0) + v
                    if spot is not None:
                        break
        if spot is None:
            for k, v in tally.items():
                tally_all[k] = tally_all.get(k, 0) + v
            log(f"no spot for {name}: {tally}")
            SKIPPED.append(name)
            continue
        park = Batch()
        snap = park.snapshot()
        before = len(RIDES)
        try:
            deck = platform(park, spot["cx"], spot["cy"], spot["yaw"], PARK_W, PARK_D,
                            spot["mn"], spot["mx"])
            f = Frame(park, spot["cx"], spot["cy"], deck, spot["yaw"])
            build_park(f, rng, name, bar_name, ride_n)
            steps_down(park, clear, f, spot["mn"], deck, f"{name} steps")
        except Exception:
            park.rollback(snap)
            del RIDES[before:]
            for n in range(ride_n, ride_n + 2):   # only this park's marks (earlier parks keep theirs)
                for a in ea.get_all_level_actors():
                    if a.get_actor_label() == P + "ride_%d" % n:
                        ea.destroy_actor(a)
            log(f"builder failed for {name}, spot skipped\n{traceback.format_exc()}")
            SKIPPED.append(name)
            continue
        master.merge(park)
        x0, x1, y0, y1 = spot["aabb"]
        clear.claim(x0, x1, y0, y1, spot["mn"] - PLINTH_BELOW - 20.0, spot["mx"] + Z_STEP + PARK_H)
        built.append((name, spot))
        ride_n += 2
        log(f"built {name} ({PARK_W / 100:.0f}x{PARK_D / 100:.0f} m) at "
            f"({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f}, {spot['where']}, "
            f"ground {spot['mn']:.0f}..{spot['mx']:.0f}")
    master.flush()
    try:
        write_rides()
    except Exception as e:  # noqa: BLE001
        log("FAILED writing ride json: %s\n%s" % (e, traceback.format_exc()[-1500:]))
        SKIPPED.append("ride json (error)")
    log(f"parks built: {len(built)}; rides queued: {len(RIDES)}; skipped: {SKIPPED or 'none'}")
    for k in sorted(tally_all):
        log(f"  skip tally: {k}: {tally_all[k]}")
    log(f"counts: {COUNT}")
    log(f"clearance skips: {clear.skipped}; vegetation cleared: {clear.cleared}")
    log("nothing hidden, no existing actor moved or removed; "
        f"only {P}* actors from the previous run destroyed")


try:
    run()
except Exception:
    log("FATAL\n" + traceback.format_exc())
finally:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
        fh.write("\n".join(LOG) + "\n")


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
