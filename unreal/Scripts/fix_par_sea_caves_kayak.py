"""par_sea_caves_kayak (SWARM.md job 863, label prefix pskyx_, folder City/Paradise/SeaCaveKayak).

Ryan's request, word for word (SWARM.md job table row 863): "Rideable sea cave kayak
trail along the cliffs: kayak launch, a marked water route through lit sea caves, a beach
bar at the end (rideable)".

Governing section (SWARM.md, "Passes on 790-834 and paradise layer 9 (838-880, Dec 13)"),
word for word in substance: 861-880 are add-only hangouts for every family, with the same
rules as 739-758: own prefix and folder, city_clear.Clearance before every piece, stand on
clear.ground(x, y), skip and log where that finds nothing, invented names, no people, no
real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's
pieces. The rideable ones (861 cascade pools, 863 sea caves kayak, 865 bay view ferris,
868 canyon bridges, 873 climbing towers) must be usable by the user. Anything in the bay
stays clear of every boat lane. Every RULES.md pass holds. No final pass.

What it builds (label prefix pskyx_, folder City/Paradise/SeaCaveKayak; engine shapes and
existing materials and meshes only, no new assets): one sea cave kayak trail on the rocky
far-coast shore where the hills drop toward the water (found at run time, nothing guessed
in advance). Local frame: origin at the launch deck centre, +lx toward the bay (the tower),
+ly along the shore, lz up from the deck top. The trail runs about 90 m along the shore:
  - launch cove (lx -1500..500, ly -1100..1100): a stone plinth and paver deck, a gear hut
    with an open counter front and a lit invented-name sign (GROTTO RUN), an A-frame rack
    with four kayaks (hull, cockpit well and rim, seat, foot braces, bungees, toggles), a
    standing rack with three paddleboards (rail band, traction pad, fin, leash), a paddle
    bin with spare paddles, a life-vest rail, a sand ramp with stone edging down toward the
    water, a floating dock on drum floats (cleats, life ring, swim ladder, dock light),
    an entry pylon sign, palms, a bench, planter beds and bollard path lamps;
  - a marked water route seaward of the shore (lx RLX, probed 14 m past the waterline) from
    the launch dock to the beach landing: one glowing amber marker buoy either side of
    the line every ~9 m, each floating on the traced water surface;
  - two lit sea caves on the route (SMUGGLER'S ARCH, GLOW GROTTO): rock-arch tunnels over
    the water route, each ~16 m long and ~6 m wide inside, built from real lumpy
    SM_Terrx_Rock boulders (walls rising from below the waterline, cap rocks spanning the
    top with small sky gaps), an emissive teal glow strip along both inner walls just over
    the waterline, one warm shadowless point light per cave, and a lit name plate on the
    entry cap facing incoming paddlers;
  - a beach bar at the end (SMUGGLER'S REST) on a dry shore flat: a stone deck, a bar
    counter with a foot rail under a steel-post canopy, a glazed back bar with lit shelves
    and bottles, stools on the customer side, a lit name sign, two umbrella tables, a fire
    table lounge, loungers, a swim ladder and sand steps into the water at the landing,
    palms, planters, tiki torches, festoon lights and warm shadowless lights.
Rideable: the route is a continuous marked water line a paddler can follow from the launch
dock, through both caves, to the beach landing (buoys both sides, caves wide enough to
paddle through, walkable launch and landing). Handover for job 290: the centreline is
written at run time to unreal/Content/Rides/pskyx_ride_1.json (points in cm along the
middle of the route, width, top and exit), and an actor labelled pskyx_ride_1 tagged
WurkRide stands at the launch dock end (the par_lagoon_slides.py recipe).
Invented names only, no people, no real brands, no browns (grey composite deck, white,
brushed steel, black metal, teal and cream canvas, stone greys). Repeated parts are
instanced (one ISM actor per part). Point lights cast no shadows (capped at 8); the rest
of the glow is emissive.

Where (found at run time, nothing guessed in advance): far-coast hill-ring spokes, every
12 deg from -36 to 180 at radii 44000..56000 cm, facing the bay (the tower). Spokes within
26 deg of the ship-channel heading (HC 40, the shipping lane) are excluded. Every
candidate must pass, in order: outside the port search box, outside the River Walk
keep-out at every footprint sample (rw_keepout.py), at least 3000 cm from every other
job's shore/water pieces (beaches, piers, boardwalk, marina, port, water taxis, barges,
islands, lighthouse, cliff bars, hot springs, lookouts and the other cave/cliff/water
jobs, by actor position), a dry level launch flat, hills rising inland behind it (a cliff
check), water probed seaward within reach, wet water under each cave arch with footing
ground near the water level on both walls, a dry level beach flat at the trail end, no
route sample inside the shipping lane, and city_clear boxes for the launch, both caves
and the beach (the whole channel reach may lie inside city_clear's bay water rectangles,
so the Clearance runs with allow_water=True on the channel_mansions.py precedent: the
far coast is dry land inside the same rectangles; every footprint is still checked over
its full height, and only the caves, buoys, dock and ladders deliberately stand over
water). Anything failing a test, or blocked by Clearance, is skipped and logged; the
first candidate that passes every check is built and claimed, the rest are logged. If no
candidate passes, nothing is built.

Safety: the ONLY actors ever destroyed are pskyx_* from a previous run of this script
(destroyed after every material and mesh has loaded, so a missing asset leaves the old
build intact). Nothing existing is moved, hidden, re-materialled or deleted; nothing is
hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_sea_caves_kayak.py"
Log: par_sea_caves_kayak.txt next to this script. Never saves. Safe to re-run.
Units are centimetres, z is up. Bay water surface z -3750 (tower_city_bay.py / RULES.md).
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

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else None
if HERE and HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import rw_keepout as RWK  # noqa: E402

P = "pskyx_"
FOLDER = "City/Paradise/SeaCaveKayak"
RIDES_DIR = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides")) if HERE else None

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

# ------------------------------------------------------------------ site search constants
WATER_Z = -3750.0            # bay water surface (tower_city_bay.py / RULES.md)
MIN_DRY_Z = WATER_Z + 8.0    # a traced sample at or below this is water, not shore
HC = 40.0                    # ship-channel heading, degrees (city_ocean.py)
CHANNEL_EXCL = 26.0          # deg around HC excluded: the shipping lane and its falloff
HW, HF = 12.0, 10.0          # channel half width + falloff (city_ocean.py)
R0 = 40000.0                 # channel starts here (city_ocean.py)
HEADINGS = tuple(float(h) for h in range(-36, 181, 12))
RADII = (44000.0, 50000.0, 56000.0)
PORT_BOX = (9000.0, 25000.0, 11000.0, 33000.0)   # port search water, grown
KEEP_OFF = 3000.0            # cm from another job's shore/water pieces

# Other jobs whose pieces share this coast or water; stay KEEP_OFF clear of all of them.
# (Flat beach trays sit under city_clear's surface threshold, and boats move, so these are
# checked by actor position on top of the Clearance boxes.)
OTHER_PREFIXES = (
    "bchbx_", "bchnx_", "bchex_", "bchfx_", "bchcx_", "bchrx_", "hbcx_",
    "pbwx_", "marx_", "portx_", "pwtx_", "pwtsx_", "pbgx_", "pisx_",
    "plhx_", "plhbx_", "pcbx_", "phsx_", "phspx_", "phlx_", "potx_",
    "pzlx_", "pzipx_", "pcgx_", "pwdx_", "plvx_", "ptkhx_", "pfcx_",
    "pcix_", "pfltx_", "pfspx_", "pspfx_", "pspix_", "pmbwx_", "ppacx_",
    "ppscx_", "pfhx_", "pwfhx_", "pmrsx_", "pfmkx_", "pboax_", "pjzbx_",
    "pscmx_", "phsbx_", "ptpx_", "pkyx_", "pbiox_", "pcdx_", "padx_",
    "ptkx_", "prvrx_", "porx_", "pkbx_", "pbvx_", "pmbx_",
)

# Trail layout in the local frame (origin at the launch deck centre, +lx toward the bay).
LAUNCH_LX0, LAUNCH_LX1 = -1500.0, 500.0
LAUNCH_LY0, LAUNCH_LY1 = -1100.0, 1100.0
LAUNCH_RANGE = 300.0       # max traced-ground spread under the launch deck (cm)
CAVE_LEN, CAVE_HALF_W = 1600.0, 1100.0   # cave corridor box (ly x lx half extents)
CAVE_LYS = (2600.0, 5400.0)              # cave centres along the route
ROUTE_PAST = 1400.0        # route line sits this far past the probed waterline (cm)
BEACH_LY = 8000.0          # beach bar centre along the route
BEACH_W, BEACH_D = 3400.0, 2600.0        # beach deck footprint (lx x ly)
BEACH_RANGE = 350.0        # max traced-ground spread under the beach deck (cm)
BUOY_EVERY = 900.0         # buoy pairs every ~9 m along the route
BUOY_SIDE = 350.0          # buoys float this far either side of the route line

TRAIL_NAME = "GROTTO RUN"
CAVE_NAMES = ("SMUGGLER'S ARCH", "GLOW GROTTO")
BAR_NAME = "SMUGGLER'S REST"

# Existing materials only, first choice first. Every path below was checked under
# unreal/Content/ on this branch. A key with no loadable path stops the run before
# anything is destroyed (RULES checklist item 8).
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonedark": ["/Game/City/Plazas/M_PLZ_StoneDark"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "pavers": ["/Game/City/RealBuildings/M_RB_Pavers"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "sand": ["/Game/Bay/M_Bay_Sand"],
    "water": ["/Game/City/Plazas/M_PLZ_Water"],
    "poolwater": ["/Game/City/Paradise/SkyPools/M_Pskx_PoolWater"],
    "glowteal": ["/Game/City/Paradise/SkyPools/M_Pskx_GlowTeal"],
    "glowcool": ["/Game/City/Signage/M_SGN_GlowCool"],
    "glowwarm": ["/Game/City/Signage/M_SGN_GlowWarm"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "bulbamber": ["/Game/City/StreetLife/M_Lifex_BulbAmber"],
    "lampglow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Furniture/M_Furn_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "teal": ["/Game/City/StreetLife/M_Lifex_AwningTeal"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "gelwhite": ["/Game/Bay/BoatsDetail/M_Boatd_GelWhite"],
    "flame": ["/Game/Materials/CEO/M_CEO_Flame"],
    "rock": ["/Game/Bay/MI_Bay_Rock"],
    "stonewhite": ["/Game/Bay/MI_Bay_StoneWhite"],
    "boatwhite": ["/Game/Bay/M_Bay_BoatWhite"],
    "hullblue": ["/Game/City/Traffic/M_Traf_Paint_blue"],
    "hullred": ["/Game/City/Traffic/M_Traf_Paint_red"],
    "hullpearl": ["/Game/City/Traffic/M_Traf_Paint_perla"],
    "hullgreen": ["/Game/City/Traffic/M_Traf_Paint_green"],
    "rope": ["/Game/City/StreetLife/M_Lifex_Wire"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "bark": ["/Game/City/StreetLife/M_Lifex_Bark"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "black": ["/Game/City/StreetLife/M_Lifex_Black"],
    "extblack": ["/Game/Materials/Exterior/M_Ext_Black"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"   # ~1 m strap-leaf shrub, pivot at the soil
PALM_H = [950.0]   # SM_ext_palm height at scale 1 (read from its bounds in load_materials)
ROCKS = ("/Game/Bay/TerrainDetail/SM_Terrx_Rock1", "/Game/Bay/TerrainDetail/SM_Terrx_Rock2")
STONES = tuple("/Game/Bay/SeawallDetail/SM_Wallx_Stone%d" % i for i in range(6))
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

M = {}
LOG = []
COUNT = {}
SKIPPED = []
OTHER_PTS = []   # (x, y) positions of other jobs' shore/water actors
TEXTS = []       # (label, text, x, y, z, yaw, size)
LIGHTS = []      # (label, x, y, z, candela, radius, (r, g, b))
RIDE = None      # (label, json dict) written at the end of a successful run


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials and meshes only; anything missing stops the run before any destroy."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log("material %s: first choice missing, using %s" % (key, path))
                break
        else:
            raise RuntimeError("no existing material for '%s' (tried %s)" % (key, ", ".join(paths)))
    for path in (PALM, SHRUB, TEXT_MAT) + ROCKS + STONES:
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError("required asset missing: %s" % path)
        if path == PALM:
            try:
                bb = unreal.load_asset(path).get_bounding_box()
                PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
            except Exception as e:  # noqa: BLE001
                log("note: palm bounds not read (%s); assuming %.0f cm" % (e, PALM_H[0]))
    log("materials: %d existing assets loaded, none created; palm (%.0f cm at scale 1), "
        "shrub, rocks, stones and text material present" % (len(M), PALM_H[0]))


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pskyx_ actor to clean up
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
        base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
        if base is not None and base.get_path_name() not in _flagged:   # Map Check: ISM use flagged
            _flagged.add(base.get_path_name())
            try:
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log("note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    return a


NO_SHADOW = ("glow", "bulb", "lamp", "water", "glass", "flame", "lit", "foam", "spark")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError("material key %r is not in MATS" % mk)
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
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        if mk is None:
            self.q.setdefault((label, mesh, None), []).append(xform(x, y, z, yaw, pitch, roll, sx, sy, sz))
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        TEXTS.append((label, text, x, y, z, yaw, size, rgb))
        bump("signs")

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        LIGHTS.append((label, x, y, z, intensity, radius, rgb))
        bump("lights")

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = mk is None or not any(w in mk for w in NO_SHADOW)
            tag = mk if mk is not None else "kit"
            ism_actor("%s_%s_%s" % (label, tag, mesh.rsplit("/", 1)[-1]), mesh,
                      None if mk is None else M[mk], ts, shadow)
            n += len(ts)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        self.q = {}


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx toward the bay, ly along the shore, lz up from oz.
    box() takes lx, ly, z0 (bottom), z1 (top), sx (along x), sy (along y)."""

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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw + yaw, 0.0, 0.0)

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


def rect_corners(cx, cy, w, d, yaw):
    """Corners of a w (local x) by d (local y) rectangle centred at cx, cy turned yaw degrees."""
    out = []
    for sx in (-w / 2.0, w / 2.0):
        for sy in (-d / 2.0, d / 2.0):
            out.append(rel(cx, cy, yaw, sx, sy))
    return out


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw."""
    pts = rect_corners(cx, cy, w, d, yaw)
    return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


# ------------------------------------------------------------------ other jobs' pieces
def collect_other_points():
    """Positions of every shore/water actor from the other jobs listed above."""
    del OTHER_PTS[:]
    try:
        actors = ea.get_all_level_actors()
    except Exception as e:  # noqa: BLE001
        log("other pieces: could not list level actors (%s); continuing without them" % e)
        return
    for a in actors:
        try:
            label = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if not label.startswith(OTHER_PREFIXES):
            continue
        try:
            loc = a.get_actor_location()
        except Exception:  # noqa: BLE001
            continue
        OTHER_PTS.append((loc.x, loc.y))
    log("other pieces: %d shore/water actor positions collected" % len(OTHER_PTS))


def near_other(x, y):
    """True when (x, y) is closer than KEEP_OFF to another job's shore/water piece."""
    for (ox, oy) in OTHER_PTS:
        if math.hypot(x - ox, y - oy) < KEEP_OFF:
            return True
    return False


def in_shipping_lane(x, y):
    if math.hypot(x, y) < R0:
        return False
    d = abs((math.degrees(math.atan2(y, x)) - HC + 180.0) % 360.0 - 180.0)
    return d <= HW + HF


# ------------------------------------------------------------------ small builders
def palm(f, rng, lx, ly, z0, h):
    """A palm: the real SM_ext_palm mesh scaled to h (pivot at the base), else a slim
    trunk with a leaf-card crown. The rng draws are the same either way."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    top = z0 + h - 60.0
    if True:
        try:
            x, y = f.world(lx, ly)
            f.b.mesh("palm", PALM, None, x, y, f.oz + z0, la, 0.0, 0.0, sx=h / PALM_H[0])
            bump("palms")
            return
        except Exception:  # noqa: BLE001
            pass
    segs, sh = 7, (h - 60.0) / 7.0
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        x, y = x + dx, y + dy
    for k in range(9):
        a = k * 360.0 / 9.0 + rng.uniform(-8.0, 8.0)
        f.ell("palm_leaf", "leaf", x, y, top + 30.0, 120.0, 26.0, 8.0, yaw=a)
    bump("palms")


def planter_bed(f, rng, lx, ly, z0, length, width):
    """A long low stone planter (hollow walls, coping lip, soil) with shrubs and flowers."""
    t = 16.0
    f.box("bed_wall", "stone", lx, ly - (width - t) / 2.0, z0 - 2.0, z0 + 40.0, length, t)
    f.box("bed_wall", "stone", lx, ly + (width - t) / 2.0, z0 - 2.0, z0 + 40.0, length, t)
    f.box("bed_wall", "stone", lx - (length - t) / 2.0, ly, z0 - 2.0, z0 + 40.0, t, width - 2.0 * t)
    f.box("bed_wall", "stone", lx + (length - t) / 2.0, ly, z0 - 2.0, z0 + 40.0, t, width - 2.0 * t)
    f.box("bed_lip", "limestone", lx, ly, z0 + 40.0, z0 + 44.0, length + 8.0, width + 8.0)
    f.box("bed_soil", "soil", lx, ly, z0 + 30.0, z0 + 40.0, length - 2.0 * t - 2.0, width - 2.0 * t - 2.0)
    n = max(2, int(length / 90.0))
    for i in range(n):
        x = lx - length / 2.0 + 45.0 + (length - 90.0) * i / max(1, n - 1)
        f.mesh("bed_shrub", SHRUB, None, x, ly, z0 + 40.0, yaw=rng.uniform(0.0, 360.0), sx=0.55)
        if i % 2 == 0:
            f.ell("bed_flower", "bulbamber", x + 16.0, ly - width * 0.18, z0 + 58.0, 11.0, 10.0, 8.0)
    bump("planter beds")


def bollard(f, lx, ly, light=False):
    """A low stone path light: base, glowing lens ring, cap (no two tops share a height)."""
    f.cyl("bollard_base", "stone", lx, ly, -14.0, 48.0, 16.0)
    f.cyl("bollard_glow", "lampglow", lx, ly, 48.0, 54.0, 13.0)
    f.cyl("bollard_cap", "darkmetal", lx, ly, 53.0, 60.0, 17.0)
    if light:
        f.light("bollard_light", lx, ly, 78.0, 250.0, 600.0, (255, 210, 160))
    bump("bollards")


def festoon(f, p0, p1, sag=55.0):
    """One sagging festoon wire between two frame points (lx, ly, z): wire segments and bulbs."""
    w0 = f.world(p0[0], p0[1])
    w1 = f.world(p1[0], p1[1])
    z0, z1 = f.oz + p0[2], f.oz + p1[2]
    span = math.hypot(w1[0] - w0[0], w1[1] - w0[1])
    sag = min(sag, span * 0.08)
    n = max(4, int(math.ceil(span / 260.0)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((w0[0] + (w1[0] - w0[0]) * t, w0[1] + (w1[1] - w0[1]) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, hl))
        f.b.box("festoon_wire", "rope", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0,
                (a[2] + c[2]) / 2.0, math.hypot(hl, dz), 1.2, 1.2, yaw, pitch)
        bump("festoon spans")
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("festoon_holder", "darkmetal", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        f.b.ell("festoon_bulb", "bulb" if i % 3 else "bulbamber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
        bump("festoon bulbs")


def bench(f, lx, ly, facing):
    """A pale stone-slat bench 190 long with a low back, facing `facing` degrees (0 = +lx)."""
    bf = f.sub(lx, ly, yaw=facing)
    for k in range(3):
        bf.box("bench_slat", "limestone", 0.0, -30.0 + 30.0 * k, 42.0, 48.0, 190.0, 24.0)
    for k in range(2):
        bf.boxc("bench_back", "limestone", -24.0 - 5.0 * k, 0.0, 62.0 + 16.0 * k, 190.0, 5.0, 22.0, pitch=-10.0)
    for a in (-80.0, 80.0):
        bf.box("bench_leg", "darkmetal", a, 0.0, 0.0, 42.0, 8.0, 78.0)
        bf.box("bench_backpost", "darkmetal", a, -28.0, 42.0, 84.0, 6.0, 6.0)
    bump("benches")


def umbrella(f, lx, ly, mk="cream"):
    """A parasol: weighted base, steel pole, fabric cone canopy, finial ball."""
    f.cyl("umb_base", "darkmetal", lx, ly, 0.0, 9.0, 26.0)
    f.cyl("umb_pole", "steel", lx, ly, 9.0, 245.0, 2.5)
    f.cone("umb_canopy", mk, lx, ly, 245.0, 305.0, 145.0)
    f.ell("umb_finial", "brass", lx, ly, 309.0, 5.0, 5.0, 5.0)
    bump("umbrellas")


def stool(f, lx, ly, seat_mk="cream"):
    """A round bar stool: weighted disc foot, steel column, footrest ring, cushion seat."""
    f.cyl("stool_base", "black", lx, ly, 0.0, 5.0, 27.0)
    f.cyl("stool_hub", "darkmetal", lx, ly, 5.0, 9.0, 17.0)
    f.cyl("stool_post", "steel", lx, ly, 9.0, 66.0, 3.5)
    f.cyl("stool_ring", "steel", lx, ly, 30.0, 33.0, 14.0)
    f.cyl("stool_seatbase", "black", lx, ly, 66.0, 70.0, 21.0)
    f.cyl("stool_seat", seat_mk, lx, ly, 70.0, 78.0, 33.0)
    bump("stools")


def lounger(f, lx, ly, yaw):
    """A poolside lounger facing yaw (feet toward yaw, backrest at the far end)."""
    lf = f.sub(lx, ly, yaw)
    for u in (-68.0, 68.0):
        for v in (-24.0, 24.0):
            lf.box("lounger_leg", "black", u, v, 0.0, 30.0, 6.0, 6.0)
    lf.box("lounger_frame", "darkmetal", 0.0, 0.0, 30.0, 38.0, 176.0, 64.0)
    lf.box("lounger_pad", "cream", 0.0, 0.0, 38.0, 48.0, 168.0, 58.0)
    lf.box("lounger_back0", "cream", -82.0, 0.0, 38.0, 52.0, 14.0, 58.0)
    lf.box("lounger_back1", "cream", -90.0, 0.0, 52.0, 86.0, 14.0, 58.0)
    lf.box("lounger_towel", "teal", 30.0, 0.0, 48.0, 51.0, 100.0, 40.0)
    bump("loungers")


def tiki_torch(f, lx, ly, z0):
    """A tiki torch: dark base, pale shaft with brass bands, cup, flame and glow."""
    f.cyl("torch_base", "darkmetal", lx, ly, z0 - 2.0, z0 + 5.0, 12.0)
    f.cyl("torch_shaft", "cream", lx, ly, z0 + 5.0, z0 + 155.0, 2.6)
    f.cyl("torch_band", "brass", lx, ly, z0 + 150.0, z0 + 157.0, 3.2)
    f.cyl("torch_cup", "brass", lx, ly, z0 + 155.0, z0 + 167.0, 5.0)
    f.ell("torch_flame", "flame", lx, ly, z0 + 185.0, 4.0, 4.0, 18.0)
    f.ell("torch_glow", "glowwarm", lx, ly, z0 + 178.0, 9.0, 9.0, 12.0)
    bump("tiki torches")


def kayak_hull(f, lx, ly, zc, yaw, hull_mk):
    """A sit-on-top kayak lying level: tapered hull, recessed dark cockpit inside a
    raised coaming rim, seat with backrest, foot braces, deck bungees, toggles."""
    bf = f.sub(lx, ly, yaw=yaw)
    bf.ell("kayak_hull", hull_mk, -30.0, 0.0, zc, 200.0, 31.0, 20.0)
    bf.ell("kayak_bow", hull_mk, 172.0, 0.0, zc + 3.0, 58.0, 19.0, 13.0)
    bf.ell("kayak_stern", hull_mk, -202.0, 0.0, zc + 2.0, 48.0, 21.0, 12.0)
    bf.ell("kayak_cockpit", "black", -10.0, 0.0, zc + 20.0, 62.0, 18.0, 5.0)
    for sy in (-19.0, 19.0):
        bf.box("kayak_rim", "black", -10.0, sy, zc + 24.0, zc + 27.0, 127.0, 5.0)
    for sx in (-76.0, 56.0):
        bf.box("kayak_rim", "black", sx, 0.0, zc + 24.0, zc + 27.0, 5.0, 43.0)
    bf.box("kayak_seat", "black", -42.0, 0.0, zc + 22.0, zc + 26.0, 42.0, 30.0)
    bf.boxc("kayak_backrest", "black", -64.0, 0.0, zc + 30.0, 5.0, 28.0, 14.0, pitch=-14.0)
    for sy in (-13.0, 13.0):
        bf.box("kayak_foot", "darkmetal", 40.0, sy, zc + 14.0, zc + 20.0, 8.0, 4.0)
    for k in range(3):
        bf.box("kayak_bungee", "rope", 110.0 + 16.0 * k, 0.0, zc + 15.0, zc + 16.5, 2.0, 34.0)
    bf.box("kayak_toggle", "rope", 224.0, 0.0, zc + 3.0, zc + 9.0, 9.0, 10.0)
    bf.box("kayak_toggle", "rope", -244.0, 0.0, zc + 3.0, zc + 9.0, 9.0, 10.0)
    bump("kayaks")


def paddle(f, lx, ly, z0, lean, yaw, axis="y"):
    """A spare paddle leaning on a rack or wall: the shaft runs from the blade at the
    bottom to the T grip at the top, all three colinear so nothing floats. Axis picks
    the lean plane so the top rests on the rack, never through it."""
    bf = f.sub(lx, ly, yaw=yaw)
    ln = 220.0
    off = math.sin(math.radians(lean))
    if axis == "x":
        bf.rod("paddle_shaft", "steel", off * ln / 2.0, 0.0, z0 + ln / 2.0, ln, 2.5, pitch=lean)
        bf.box("paddle_blade", "cream", 0.0, 0.0, z0 + 2.0, z0 + 44.0, 46.0, 4.0, pitch=lean)
        bf.box("paddle_grip", "black", off * ln, 0.0, z0 + ln - 8.0, z0 + ln + 4.0, 4.0, 16.0,
               pitch=lean)
    else:
        bf.rod("paddle_shaft", "steel", 0.0, off * ln / 2.0, z0 + ln / 2.0, ln, 2.5, roll=lean)
        bf.box("paddle_blade", "cream", 0.0, 0.0, z0 + 2.0, z0 + 44.0, 4.0, 46.0, roll=lean)
        bf.box("paddle_grip", "black", 0.0, off * ln, z0 + ln - 8.0, z0 + ln + 4.0, 16.0, 4.0,
               roll=lean)
    bump("paddles")


def swim_ladder(f, lx, ly, top_z, bot_z, yaw=0.0):
    """A steel swim ladder: two rails with tie rods into the deck/piles and round rungs."""
    lf = f.sub(lx, ly, yaw=yaw)
    for sy in (-30.0, 30.0):
        lf.cyl("ladder_rail", "steel", 0.0, sy, bot_z, top_z + 70.0, 3.5)
    z = bot_z + 30.0
    while z < top_z + 40.0:
        lf.rod("ladder_rung", "steel", 0.0, 0.0, z, 60.0, 2.5, roll=90.0)
        z += 38.0
    bump("swim ladders")


# ------------------------------------------------------------------ launch cove
def build_launch(f, rng, clear, water_dist):
    """The launch deck: plinth, pavers, gear hut, kayak and board racks, vest rail, sand
    ramp with stone edging down toward the water, floating dock, entry sign, dressing.
    water_dist is the probed distance from the origin to the waterline along +lx. Ramp
    slab bottoms are traced to the ground so nothing floats; the ramp stops at the water."""
    w, d = LAUNCH_LX1 - LAUNCH_LX0, LAUNCH_LY1 - LAUNCH_LY0
    cx, cy = (LAUNCH_LX0 + LAUNCH_LX1) / 2.0, (LAUNCH_LY0 + LAUNCH_LY1) / 2.0
    # stone plinth from below the lowest ground, cap, paver field with a darker border
    f.box("launch_plinth", "stone", cx, cy, -120.0, -8.0, w + 200.0, d + 200.0)
    f.box("launch_cap", "stonedark", cx, cy, -8.0, -4.0, w + 208.0, d + 208.0)
    nx, ny = 6, 7
    for i in range(nx):
        for j in range(ny):
            x0 = LAUNCH_LX0 + w * i / nx
            y0 = LAUNCH_LY0 + d * j / ny
            mk = "stone" if (i in (0, nx - 1) or j in (0, ny - 1)) else "pavers"
            f.box("launch_paver", mk, x0 + w / nx / 2.0, y0 + d / ny / 2.0, -4.0, 0.0,
                  w / nx - 6.0, d / ny - 6.0)
    # pale coping round the deck edge, 4 cm proud of the paving
    f.box("launch_coping", "limestone", cx, LAUNCH_LY0 + 15.0, -12.0, 4.0, w, 30.0)
    f.box("launch_coping", "limestone", cx, LAUNCH_LY1 - 15.0, -12.0, 4.0, w, 30.0)
    f.box("launch_coping", "limestone", LAUNCH_LX0 + 15.0, cy, -12.0, 4.0, 30.0, d - 60.0)
    bump("launch deck")
    # gear hut at local (-950, -450): four posts on base plates, slatted roof with a
    # gutter, open counter front, glazed lit back wall, vest shelf, paddles on the wall
    h = f.sub(-950.0, -450.0, z=0.0)
    for sx in (-260.0, 260.0):
        for sy in (-180.0, 180.0):
            h.box("hut_post", "darkmetal", sx, sy, 0.0, 270.0, 16.0, 16.0)
            h.box("hut_foot", "darkmetal", sx, sy, 0.0, 4.0, 26.0, 26.0)
    # back wall: solid base and header with a warm-lit glazed band between steel
    # mullions. The back wall butts between the side walls (never past them, so no
    # coplanar faces), the shelves hang off battens on its face (see below).
    h.box("hut_back_base", "white", 0.0, 192.0, 0.0, 90.0, 528.0, 16.0)
    h.box("hut_back_head", "white", 0.0, 192.0, 228.0, 256.0, 528.0, 16.0)
    for sx in (-258.0, -129.0, 0.0, 129.0, 258.0):
        h.box("hut_mullion", "darkmetal", sx, 192.0, 90.0, 228.0, 8.0, 14.0)
    h.box("hut_glass", "glass", 0.0, 193.0, 90.0, 227.0, 528.0, 4.0)
    h.box("hut_glow", "warm", 0.0, 197.0, 94.0, 224.0, 520.0, 2.0)
    for sx in (-272.0, 272.0):
        h.box("hut_side", "white", sx, 10.0, 0.0, 250.0, 16.0, 370.0)
        h.box("hut_side_cap", "limestone", sx, 10.0, 250.0, 256.0, 22.0, 382.0)
    # slatted roof: the beam rests on the side caps (butted, no gap), slats butt on
    # the beam, front and back fascias cover the slat ends, the gutter hangs on the
    # front fascia with a downspout to the deck, and the LED sits 1.5 cm off the fascia
    h.box("hut_roof_beam", "darkmetal", 0.0, 0.0, 256.0, 270.0, 640.0, 460.0)
    sx = -304.0
    while sx <= 304.0:
        h.box("hut_slat", "concrete", sx, 0.0, 270.0, 276.0, 44.0, 500.0)
        bump("hut slats")
        sx += 76.0
    h.box("hut_fascia", "darkmetal", 0.0, -247.0, 256.0, 276.0, 640.0, 6.0)
    h.box("hut_fascia", "darkmetal", 0.0, 247.0, 256.0, 276.0, 640.0, 6.0)
    h.box("hut_gutter", "darkmetal", 0.0, -253.0, 244.0, 256.0, 636.0, 10.0)
    h.cyl("hut_downspout", "darkmetal", 312.0, -253.0, 0.0, 244.0, 4.0)
    h.box("hut_led", "glowwarm", 0.0, -252.5, 260.0, 266.0, 600.0, 2.0)
    h.light("hut_light", 0.0, 0.0, 240.0, 500.0, 1300.0)
    h.box("hut_counter", "darkmetal", 0.0, -140.0, 10.0, 100.0, 460.0, 60.0)
    h.box("hut_counter_kick", "black", 0.0, -140.0, 0.0, 10.0, 444.0, 52.0)
    h.box("hut_counter_top", "limestone", 0.0, -140.0, 100.0, 106.0, 500.0, 96.0)
    h.box("hut_counter_nose", "limestone", 0.0, -186.0, 98.0, 104.0, 500.0, 6.0)
    for k in range(3):
        h.box("hut_forms", "white", -120.0, -140.0, 106.0 + 1.2 * k, 107.2 + 1.2 * k, 26.0, 20.0)
    h.rod("hut_rail", "steel", 0.0, -202.0, 26.0, 440.0, 2.5, pitch=90.0)
    for sx in (-220.0, 220.0):       # rail posts stand on the deck, the rail rests on them
        h.box("hut_rail_post", "darkmetal", sx, -202.0, 0.0, 26.0, 4.0, 4.0)
    for sz0, vm in ((140.0, "teal"), (180.0, "cream"), (220.0, "navy")):
        # shelves cantilever off battens on the back-wall face (floating shelves would
        # read as a bug up close); vests sit on the shelf, not past its edge
        h.box("hut_shelf", "darkmetal", 0.0, 167.0, sz0 - 2.0, sz0 + 1.0, 460.0, 30.0)
        for sx in (-230.0, 0.0, 230.0):
            h.box("hut_shelf_batten", "darkmetal", sx, 182.0, 90.0, 228.0, 6.0, 4.0)
        vx = -190.0
        while vx <= 190.0:
            h.box("folded_vest", vm, vx, 167.0, sz0 + 1.0, sz0 + 13.0, 52.0, 34.0)
            h.box("folded_vest_strap", "black", vx, 167.0, sz0 + 13.0, sz0 + 14.0, 6.0, 36.0)
            bump("folded vests")
            vx += 68.0
    h.box("paddle_rail", "steel", 287.0, 10.0, 148.0, 152.0, 4.0, 340.0)
    for k in range(4):
        paddle(h, 298.0, -120.0 + 70.0 * k, 0.0, 9.0, 90.0)
    h.box("hut_sign_panel", "black", 0.0, -242.0, 200.0, 250.0, 480.0, 6.0)
    h.box("hut_sign_sill", "glowwarm", 0.0, -243.0, 192.0, 200.0, 470.0, 8.0)
    for sx in (-180.0, 180.0):       # the sign stands on two posts, the lit sill caps them
        h.box("hut_sign_post", "darkmetal", sx, -242.0, 0.0, 200.0, 8.0, 8.0)
    h.text("hut_sign", TRAIL_NAME, 0.0, -246.0, 225.0, 26.0, (255, 226, 180), yaw=-90.0)
    bump("gear hut")
    # A-frame kayak rack with four kayaks, and a standing board rack with three SUPs
    r = f.sub(-150.0, -700.0)
    hulls = ("hullblue", "hullred", "hullpearl", "hullgreen")
    for ax in (-260.0, 260.0):
        for sgn in (-1.0, 1.0):      # A-frame legs splay outward (roll, not yaw)
            r.box("rack_leg", "darkmetal", ax, sgn * 48.0, 0.0, 196.0, 12.0, 12.0, roll=sgn * 10.0)
            r.box("rack_foot", "darkmetal", ax, sgn * 64.0, 0.0, 3.0, 18.0, 36.0)
        r.box("rack_apex", "darkmetal", ax, 0.0, 190.0, 200.0, 14.0, 140.0)
        r.box("rack_cross", "darkmetal", ax, 0.0, 60.0, 68.0, 12.0, 120.0)
    for rz in (70.0, 150.0):
        for sy in (-22.0, 22.0):
            r.box("rack_rail", "darkmetal", 0.0, sy, rz - 4.0, rz + 4.0, 620.0, 10.0)
    for k, hm in enumerate(hulls):
        kayak_hull(r, -150.0 + 100.0 * k, -55.0 if k % 2 == 0 else 55.0,
                   92.0 if k < 2 else 172.0, 90.0 if k % 2 == 0 else -90.0, hm)
    b2 = f.sub(-150.0, 450.0)
    boards = ("teal", "cream", "hullblue")
    b2.box("boards_base", "darkmetal", 0.0, 0.0, 0.0, 30.0, 480.0, 90.0)
    b2.box("boards_back", "darkmetal", 0.0, 42.0, 30.0, 320.0, 480.0, 12.0)
    for k, bm in enumerate(boards):
        bx = -160.0 + 160.0 * k
        bf = b2.sub(bx, 8.0)
        bf.box("board", bm, 0.0, 0.0, 30.0, 340.0, 80.0, 11.0, roll=10.0)
        bf.box("board_rail", "white", 0.0, 0.0, 32.0, 338.0, 76.0, 13.0, roll=10.0)
        bf.box("board_pad", "black", 0.0, -6.5, 200.0, 282.0, 58.0, 2.0, roll=10.0)
        bf.box("board_fin", "black", 0.0, 10.0, 30.0, 60.0, 3.0, 24.0, roll=10.0)
        bf.box("board_leash", "rope", 0.0, -8.0, 40.0, 44.0, 3.0, 3.0)
        bump("paddleboards")
    b2.box("paddle_bin", "darkmetal", 300.0, 0.0, 0.0, 70.0, 70.0, 70.0)
    for k in range(3):
        paddle(b2, 288.0 + 12.0 * k, -12.0 + 12.0 * k, 40.0, 14.0, 90.0)
    bump("racks")
    # life-vest rail by the dock root
    v = f.sub(300.0, -300.0)
    for sx in (-90.0, 90.0):
        v.cyl("vest_post", "steel", sx, 0.0, 0.0, 150.0, 4.0)
    v.rod("vest_rail", "steel", 0.0, 0.0, 148.0, 190.0, 3.0, roll=90.0)
    for k, vm in enumerate(("teal", "cream", "navy", "hullred")):
        v.box("hang_vest", vm, -68.0 + 45.0 * k, 0.0, 100.0, 148.0, 34.0, 10.0)
    bump("vest rails")
    # sand ramp from the deck edge (+lx) down toward the water: each slab steps down
    # 40 cm and its bottom is traced 60 cm into the ground, so nothing floats or is
    # buried; real riprap stones edge both sides; the ramp stops at the waterline
    step_z = -20.0
    lx = LAUNCH_LX1 + 200.0
    water_lz = WATER_Z - f.oz
    n_slab = 0
    while lx < water_dist + 400.0 and step_z > water_lz + 40.0 and n_slab < 30:
        wx, wy = f.world(lx + 200.0, 0.0)
        try:
            gz = clear.ground(wx, wy)
        except Exception:  # noqa: BLE001
            gz = None
        if gz is None:
            log("ramp: no ground traced at lx %.0f, ramp stops" % lx)
            break
        bot = min(step_z - 90.0, gz - 60.0 - f.oz)
        f.box("ramp_sand", "sand", lx + 200.0, 0.0, bot, step_z, 400.0, 700.0)
        for sgn in (-1.0, 1.0):
            f.mesh("ramp_stone%d" % (n_slab % 6), STONES[n_slab % 6], "rock",
                   lx + 200.0, sgn * 380.0, step_z - 30.0,
                   yaw=rng.uniform(0.0, 360.0), sx=1.0, sy=0.9, sz=0.8)
        step_z -= 40.0
        lx += 400.0
        n_slab += 1
        bump("ramp slabs")
        if gz <= MIN_DRY_Z:
            break   # reached the water
    # floating dock past the waterline: deck on drum floats, shore piles with rope
    # wraps, cleats, life ring on a post, swim ladder, dock light
    dock_lx0 = water_dist + 200.0
    dock_lx1 = water_dist + 1400.0
    dwz = -3750.0 + 60.0 - f.oz   # dock deck top 60 cm over the water, in frame lz
    f.box("dock_deck", "concrete", (dock_lx0 + dock_lx1) / 2.0, 0.0, dwz - 14.0, dwz, 1200.0, 300.0)
    for ex in (dock_lx0 + 150.0, dock_lx1 - 150.0):
        for ey in (-120.0, 120.0):
            f.cyl("dock_drum", "black", ex, ey, dwz - 70.0, dwz - 14.0, 45.0)
    for ey in (-140.0, 140.0):
        f.cyl("dock_pile", "darkmetal", dock_lx0 + 60.0, ey, dwz - 500.0, dwz + 110.0, 14.0)
        f.cyl("dock_wrap", "rope", dock_lx0 + 60.0, ey, dwz + 20.0, dwz + 60.0, 16.0)
        f.box("dock_cleat", "steel", dock_lx1 - 200.0, ey, dwz, dwz + 14.0, 30.0, 8.0)
    f.cyl("dock_ring_post", "darkmetal", dock_lx1 - 350.0, -100.0, dwz, dwz + 110.0, 4.0)
    f.cyl("dock_ring", "gelwhite", dock_lx1 - 350.0, -100.0, dwz + 110.0, dwz + 120.0, 42.0)
    f.box("dock_ring_strap", "hullred", dock_lx1 - 350.0, -100.0, dwz + 120.0, dwz + 123.0, 86.0, 12.0)
    f.box("dock_ring_strap", "hullred", dock_lx1 - 350.0, -100.0, dwz + 120.0, dwz + 123.0, 12.0, 86.0)
    swim_ladder(f, dock_lx1 - 80.0, 100.0, dwz, dwz - 260.0, yaw=0.0)
    f.cyl("dock_light_post", "darkmetal", dock_lx1 - 100.0, -110.0, dwz, dwz + 190.0, 4.0)
    f.ell("dock_light_globe", "bulb", dock_lx1 - 100.0, -110.0, dwz + 205.0, 9.0, 9.0, 11.0)
    f.light("dock_light", dock_lx1 - 100.0, -110.0, dwz + 205.0, 260.0, 700.0, (255, 210, 160))
    bump("floating dock")
    # entry pylon sign at the deck's shore corner: panel faces the trail (-ly), the
    # text sits 1 cm off its face and the trim butts the panel (no overlaps, no gaps)
    ex, ey = LAUNCH_LX0 + 200.0, LAUNCH_LY0 + 120.0
    f.box("entry_pylon", "stone", ex, ey, 0.0, 300.0, 60.0, 60.0)
    f.box("entry_panel", "black", ex, ey, 300.0, 400.0, 420.0, 10.0)
    f.box("entry_trim", "glowwarm", ex, ey - 7.0, 294.0, 300.0, 400.0, 4.0)
    f.text("entry_sign", TRAIL_NAME, ex, ey - 6.0, 350.0,
           24.0, (255, 238, 210), yaw=-90.0)
    f.text("entry_sub", "SEA CAVE KAYAK TRAIL", ex, ey - 6.0, 322.0,
           12.0, (255, 238, 210), yaw=-90.0)
    bump("entry sign")
    # dressing: bench facing the water, planter beds, bollards, palms
    bench(f, -500.0, 850.0, 0.0)
    planter_bed(f, rng, -1100.0, 850.0, 0.0, 420.0, 120.0)
    planter_bed(f, rng, 100.0, -900.0, 0.0, 420.0, 120.0)
    for (bx, by, li) in ((-1400.0, -1000.0, False), (-1400.0, 1000.0, True),
                         (400.0, 1000.0, False), (400.0, -1000.0, False)):
        bollard(f, bx, by, light=li)
    palm(f, rng, -1250.0, 0.0, 0.0, 850.0)
    palm(f, rng, 250.0, 950.0, 0.0, 780.0)


# ------------------------------------------------------------------ sea caves
def build_cave(f, rng, name, k, rclx, rcly, water_z):
    """One rock-arch sea cave tunnel over the water route (route runs along ly through
    (rclx, rcly)): boulder walls rising from below the waterline, cap rocks spanning the
    top, pile-mounted glow strips and a warm light inside, a lit name plate on the entry
    cap facing incoming paddlers. k numbers the cave (deterministic seed, unique lights)."""
    wz = water_z - f.oz   # water surface in frame lz
    # wall boulders: two rows either side of the 600 cm water channel, feet sunk below
    # the waterline, tops 300-700 over it; caps span the top with small sky gaps
    seed = random.Random(86300 + k)
    for side in (-1.0, 1.0):
        ly = rcly - CAVE_LEN / 2.0
        j = 0
        while ly <= rcly + CAVE_LEN / 2.0:
            base_lx = rclx + side * (550.0 + seed.uniform(0.0, 220.0))
            h = seed.uniform(550.0, 950.0)
            f.mesh("cave_wall%d" % (j % 2), ROCKS[j % 2], "rock", base_lx,
                   ly + seed.uniform(-40.0, 40.0), wz - 250.0 + h * 0.45,
                   yaw=seed.uniform(0.0, 360.0), pitch=seed.uniform(-8.0, 8.0),
                   roll=seed.uniform(-8.0, 8.0),
                   sx=seed.uniform(2.2, 3.4), sy=seed.uniform(1.8, 2.8), sz=h / 100.0)
            if seed.random() < 0.5:
                f.mesh("cave_nest%d" % ((j + 1) % 2), ROCKS[(j + 1) % 2], "rock",
                       base_lx + side * seed.uniform(-40.0, 40.0), ly + seed.uniform(-60.0, 60.0),
                       wz - 250.0 + h * 0.95, yaw=seed.uniform(0.0, 360.0),
                       sx=seed.uniform(1.0, 1.6), sy=seed.uniform(0.9, 1.4),
                       sz=seed.uniform(0.8, 1.4))
            ly += seed.uniform(300.0, 380.0)
            j += 1
    # cap rocks: four wide spans across the channel, tops ~750-950 over the water
    for j in range(4):
        ly = rcly - CAVE_LEN / 2.0 + 200.0 + j * (CAVE_LEN - 400.0) / 3.0
        f.mesh("cave_cap%d" % (j % 2), ROCKS[j % 2], "rock", rclx + seed.uniform(-60.0, 60.0),
               ly, wz + seed.uniform(700.0, 800.0), yaw=seed.uniform(-12.0, 12.0) + 90.0,
               sx=seed.uniform(5.5, 7.0), sy=seed.uniform(2.2, 3.0), sz=seed.uniform(1.6, 2.4))
    bump("sea cave rocks")
    # glow strips along both inner walls, each 400 cm run carried by two steel piles
    # standing in the shallows (no floating faces), with a warm strip over the teal one
    for side in (-1.0, 1.0):
        ly = rcly - CAVE_LEN / 2.0 + 100.0
        while ly + 400.0 <= rcly + CAVE_LEN / 2.0 - 100.0 + 1.0:
            for ey in (ly, ly + 400.0):
                f.cyl("cave_pile", "darkmetal", rclx + side * 340.0, ey, wz - 100.0, wz + 208.0, 8.0)
            f.box("cave_glow", "glowcool", rclx + side * 340.0, ly + 200.0, wz + 120.0, wz + 132.0,
                  8.0, 400.0)
            f.box("cave_glow_warm", "glowwarm", rclx + side * 340.0, ly + 200.0, wz + 200.0, wz + 208.0,
                  5.0, 400.0)
            ly += 400.0
    # foam flecks where the walls meet the water
    for _ in range(10):
        px = rclx + rng.uniform(-320.0, 320.0)
        py = rcly + rng.uniform(-CAVE_LEN / 2.0, CAVE_LEN / 2.0)
        f.ell("cave_foam", "gelwhite", px, py, wz + 2.0, rng.uniform(30.0, 70.0),
              rng.uniform(20.0, 45.0), 3.0, yaw=rng.uniform(0.0, 180.0))
    # one warm light per cave, hung in the gap between the middle caps
    f.light("cave_light_%d" % k, rclx, rcly, wz + 620.0, 700.0, 1600.0, (255, 205, 150))
    # lit name plate on the entry cap face: the panel is thin in ly, so its faces look
    # along the route; the text faces incoming paddlers (-ly) 1 cm off the entry face,
    # and two steel hangers tie the panel up into the cap rock (no floating sign)
    ply = rcly - CAVE_LEN / 2.0 + 60.0
    f.box("cave_sign", "black", rclx, ply, wz + 420.0, wz + 500.0, 420.0, 10.0)
    f.box("cave_sign_trim", "glowwarm", rclx, ply - 7.0, wz + 414.0, wz + 420.0, 400.0, 4.0)
    for hx in (-150.0, 150.0):
        f.box("cave_sign_hanger", "darkmetal", rclx + hx, ply, wz + 500.0, wz + 590.0, 6.0, 6.0)
    f.text("cave_sign", name, rclx, ply - 6.0, wz + 460.0,
           20.0, (255, 238, 210), yaw=-90.0)
    bump("sea caves")


def build_buoy(f, lx, ly, water_z, side):
    """One glowing route marker buoy floating on the traced water surface."""
    wz = water_z - f.oz
    f.ell("buoy_float", "hullred" if side > 0 else "navy", lx, ly, wz + 6.0, 55.0, 55.0, 30.0)
    f.cyl("buoy_mast", "darkmetal", lx, ly, wz + 20.0, wz + 170.0, 5.0)
    f.ell("buoy_lamp", "bulbamber", lx, ly, wz + 190.0, 14.0, 14.0, 17.0)
    f.cone("buoy_top", "darkmetal", lx, ly, wz + 205.0, wz + 235.0, 10.0)
    bump("route buoys")


# ------------------------------------------------------------------ beach bar
def build_beach_bar(f, rng, clear, beach_water):
    """The beach bar at the trail end (SMUGGLER'S REST): stone deck, canopy bar with a
    counter and back bar, stools, umbrella tables, fire table lounge, loungers, a sand
    landing with traced bottoms and a swim ladder into the probed water, palms,
    planters, tiki torches, pole-mounted festoons, lights. beach_water is the probed
    distance from the beach centre to the waterline along +lx."""
    w, d = BEACH_W, BEACH_D
    f.box("bar_plinth", "stone", 0.0, 0.0, -120.0, -8.0, w + 200.0, d + 200.0)
    f.box("bar_cap", "stonedark", 0.0, 0.0, -8.0, -4.0, w + 208.0, d + 208.0)
    nx, ny = 8, 6
    for i in range(nx):
        for j in range(ny):
            x0 = -w / 2.0 + w * i / nx
            y0 = -d / 2.0 + d * j / ny
            mk = "stone" if (i in (0, nx - 1) or j in (0, ny - 1)) else "sand"
            f.box("bar_ground", mk, x0 + w / nx / 2.0, y0 + d / ny / 2.0, -4.0, 0.0,
                  w / nx - 6.0, d / ny - 6.0)
    f.box("bar_coping", "limestone", 0.0, -d / 2.0 + 15.0, -12.0, 4.0, w, 30.0)
    f.box("bar_coping", "limestone", 0.0, d / 2.0 - 15.0, -12.0, 4.0, w, 30.0)
    bump("beach deck")
    # bar under a steel-post canopy, front facing the landing (+lx): stone counter with
    # a foot rail, glazed back bar with lit bottle shelves, stools on the customer side
    b1 = f.sub(-500.0, -400.0, 0.0, 0.0)
    for sx in (-620.0, 620.0):
        for sy in (-340.0, 340.0):
            b1.cyl("bar_post", "steel", sx, sy, 0.0, 300.0, 7.0)
            b1.cyl("bar_post_foot", "darkmetal", sx, sy, 0.0, 6.0, 18.0)
    b1.box("bar_canopy", "cream", 0.0, 0.0, 300.0, 312.0, 1500.0, 860.0)
    b1.box("bar_canopy_trim", "teal", 0.0, 0.0, 312.0, 318.0, 1540.0, 900.0)
    b1.box("bar_valance", "cream", 750.0, 0.0, 252.0, 300.0, 8.0, 1500.0)
    b1.box("bar_valance_glow", "glowwarm", 756.0, 0.0, 248.0, 252.0, 2.0, 1440.0)
    b1.box("bar_counter", "stone", 180.0, 0.0, 0.0, 108.0, 70.0, 1400.0)
    for k in range(16):
        b1.box("bar_fin", "darkmetal", 217.0, -660.0 + 88.0 * k, 20.0, 100.0, 4.0, 6.0)
    b1.box("bar_top", "limestone", 180.0, 0.0, 108.0, 116.0, 110.0, 1480.0)
    b1.rod("bar_footrail", "brass", 262.0, 0.0, 30.0, 1300.0, 4.0, roll=90.0)
    for sy in (-520.0, -170.0, 170.0, 520.0):
        b1.rod("bar_rail_post", "brass", 238.0, sy, 30.0, 54.0, 3.0, pitch=90.0)
    b1.box("back_cabinet", "darkmetal", -320.0, 0.0, 0.0, 210.0, 60.0, 1300.0)
    b1.box("back_top", "limestone", -320.0, 0.0, 210.0, 218.0, 76.0, 1340.0)
    # shelves protrude from the cabinet face with bottles in front of a glass panel
    # mounted 1 cm off the cabinet (the old shelves and bottles sat inside the solid
    # cabinet, and the glass and mullions floated with nothing under them)
    for zv in (110.0, 160.0):
        b1.box("back_shelf", "darkmetal", -272.0, 0.0, zv, zv + 5.0, 50.0, 1240.0)
        b1.box("back_strip", "glowwarm", -280.0, 0.0, zv - 6.0, zv - 3.0, 2.0, 1220.0)
        for i in range(11):
            by = -540.0 + 108.0 * i + rng.uniform(-6.0, 6.0)
            b1.cyl("back_bottle", "bottle", -272.0, by, zv + 5.0, zv + 35.0, 7.0)
            bump("back bar bottles")
    b1.box("back_glass", "glass", -289.0, 0.0, 96.0, 208.0, 3.0, 1280.0)
    for sy in (-620.0, -310.0, 0.0, 310.0, 620.0):
        b1.box("back_mullion", "darkmetal", -289.0, sy, 96.0, 218.0, 5.0, 8.0)
    for i, sx in enumerate((-480.0, -160.0, 160.0, 480.0)):
        stool(b1, 330.0, sx, "teal" if i % 2 else "cream")
    b1.light("bar_light", 0.0, 0.0, 260.0, 500.0, 1300.0, (255, 214, 170))
    # the valance faces +lx, so the name faces +lx too, 2 cm off its face
    b1.text("bar_sign", BAR_NAME, 758.0, 0.0, 276.0, 40.0, (255, 226, 180), yaw=0.0)
    bump("beach bar")
    # umbrella tables, fire table lounge, loungers
    for (tx, ty, tm) in ((700.0, -800.0, "cream"), (700.0, 800.0, "teal")):
        t = f.sub(tx, ty)
        t.cyl("table_foot", "darkmetal", 0.0, 0.0, 0.0, 6.0, 40.0)
        t.cyl("table_ped", "steel", 0.0, 0.0, 6.0, 72.0, 4.0)
        t.cyl("table_top", "limestone", 0.0, 0.0, 72.0, 78.0, 55.0)
        for a_deg in (30.0, 150.0, 270.0):
            a = math.radians(a_deg)
            stool(t, 95.0 * math.cos(a), 95.0 * math.sin(a))
        umbrella(t, 0.0, 0.0, mk=tm)
        bump("tables")
    g = f.sub(900.0, 0.0)
    g.cyl("fire_base", "stone", 0.0, 0.0, 0.0, 46.0, 70.0)
    g.cyl("fire_coals", "extblack", 0.0, 0.0, 46.0, 54.0, 55.0)
    g.ell("fire_flame", "flame", 0.0, 0.0, 90.0, 22.0, 22.0, 45.0)
    g.ell("fire_glow", "glowwarm", 0.0, 0.0, 70.0, 60.0, 60.0, 14.0)
    for k, a_deg in enumerate((45.0, 135.0, 225.0, 315.0)):
        a = math.radians(a_deg)
        lounger(g, 220.0 * math.cos(a), 220.0 * math.sin(a), yaw=a_deg + 180.0)
    g.light("fire_light", 0.0, 0.0, 140.0, 320.0, 900.0, (255, 190, 130))
    lounger(f, -100.0, 950.0, yaw=180.0)
    lounger(f, -100.0, -950.0, yaw=180.0)
    # landing: a sand ramp from the deck's +lx edge down into the probed water, slab
    # bottoms traced 60 cm into the ground so nothing floats; the ramp stops at the water
    step_z = -20.0
    lx = BEACH_W / 2.0 + 200.0
    water_lz = WATER_Z - f.oz
    n_slab = 0
    while lx < beach_water + 400.0 and step_z > water_lz + 40.0 and n_slab < 30:
        wx, wy = f.world(lx + 200.0, 0.0)
        try:
            gz = clear.ground(wx, wy)
        except Exception:  # noqa: BLE001
            gz = None
        if gz is None:
            log("landing: no ground traced at lx %.0f, landing stops" % lx)
            break
        bot = min(step_z - 90.0, gz - 60.0 - f.oz)
        f.box("land_sand", "sand", lx + 200.0, 0.0, bot, step_z, 400.0, 700.0)
        step_z -= 40.0
        lx += 400.0
        n_slab += 1
        bump("landing slabs")
        if gz <= MIN_DRY_Z:
            break   # reached the water
    wlz = WATER_Z - f.oz             # the swim ladder drops 1 m under the water
    swim_ladder(f, BEACH_W / 2.0 + 120.0, 250.0, 0.0, wlz - 100.0, yaw=0.0)
    # dressing: palms (clear of the torches), planters, torches, pole-mounted festoons
    palm(f, rng, -1400.0, -1050.0, 0.0, 820.0)
    palm(f, rng, -1400.0, 1050.0, 0.0, 760.0)
    planter_bed(f, rng, -BEACH_W / 2.0 + 300.0, 0.0, 0.0, 120.0, 700.0)
    for (tx, ty) in ((BEACH_W / 2.0 - 150.0, -BEACH_D / 2.0 + 150.0),
                     (BEACH_W / 2.0 - 150.0, BEACH_D / 2.0 - 150.0),
                     (-BEACH_W / 2.0 + 150.0, -BEACH_D / 2.0 + 150.0),
                     (-BEACH_W / 2.0 + 150.0, BEACH_D / 2.0 - 150.0)):
        tiki_torch(f, tx, ty, 0.0)
    # festoon wires hang between steel poles (corner poles + a centre mast), never
    # floating: every endpoint sits on a pole top. Poles stand 60 cm inside the
    # torches so the two never share a spot.
    for (px, py) in ((BEACH_W / 2.0 - 210.0, -BEACH_D / 2.0 + 210.0),
                     (BEACH_W / 2.0 - 210.0, BEACH_D / 2.0 - 210.0),
                     (-BEACH_W / 2.0 + 210.0, -BEACH_D / 2.0 + 210.0),
                     (-BEACH_W / 2.0 + 210.0, BEACH_D / 2.0 - 210.0)):
        f.cyl("festoon_pole", "darkmetal", px, py, 0.0, 430.0, 5.0)
        f.cyl("festoon_pole_foot", "darkmetal", px, py, 0.0, 8.0, 16.0)
    f.cyl("festoon_mast", "darkmetal", 0.0, 0.0, 0.0, 390.0, 6.0)
    f.cyl("festoon_mast_foot", "darkmetal", 0.0, 0.0, 0.0, 8.0, 18.0)
    bump("festoon poles")
    festoon(f, (-BEACH_W / 2.0 + 210.0, -BEACH_D / 2.0 + 210.0, 430.0),
            (0.0, 0.0, 390.0))
    festoon(f, (0.0, 0.0, 390.0), (-BEACH_W / 2.0 + 210.0, BEACH_D / 2.0 - 210.0, 430.0))
    festoon(f, (BEACH_W / 2.0 - 210.0, -BEACH_D / 2.0 + 210.0, 430.0),
            (BEACH_W / 2.0 - 210.0, BEACH_D / 2.0 - 210.0, 430.0))
    # freestanding sign: the panel is thin in lx, so its faces look along +-lx; the
    # text faces -lx (toward the trail) 1 cm off the panel face, the trim butts it
    sx = -BEACH_W / 2.0 + 100.0
    f.box("bar_sign_post", "darkmetal", sx, 0.0, 0.0, 340.0, 12.0, 12.0)
    f.box("bar_sign", "black", sx, 0.0, 340.0, 420.0, 8.0, 520.0)
    f.box("bar_sign_trim", "glowwarm", sx - 6.0, 0.0, 334.0, 340.0, 4.0, 520.0)
    f.text("bar_sign", BAR_NAME, sx - 5.0, 0.0, 380.0, 22.0, (255, 226, 180), yaw=180.0)
    f.light("bar_sign_light", sx - 40.0, 0.0, 380.0, 220.0, 700.0, (255, 210, 160))


# ------------------------------------------------------------------ site search
def ground_ok(clear, x, y):
    """Traced ground z at x, y, or None on no hit."""
    try:
        return clear.ground(x, y)
    except Exception:  # noqa: BLE001
        return None


def check_candidate(clear, cx, cy, yaw):
    """(True, info) when a trail centred at cx, cy (frame yaw) fits, else (False, reason)."""
    f_pts = [rel(cx, cy, yaw, lx, ly) for lx in (LAUNCH_LX0, LAUNCH_LX1)
             for ly in (LAUNCH_LY0, LAUNCH_LY1)]
    # River Walk keep-out and other jobs' pieces over the whole trail extent
    trail_pts = list(f_pts)
    for cly in CAVE_LYS:
        trail_pts += [rel(cx, cy, yaw, CAVE_HALF_W, cly), rel(cx, cy, yaw, -CAVE_HALF_W, cly)]
    for (blx, bly) in ((-BEACH_W / 2.0, -BEACH_D / 2.0), (BEACH_W / 2.0, BEACH_D / 2.0),
                       (0.0, 0.0)):
        trail_pts.append(rel(cx, cy, yaw, blx, bly + BEACH_LY))
    for (x, y) in trail_pts:
        if RWK.rw_keepout(x, y):
            return False, "inside the River Walk keep-out at (%.0f, %.0f)" % (x, y)
        if near_other(x, y):
            return False, "too close to another job's piece at (%.0f, %.0f)" % (x, y)
        if in_shipping_lane(x, y):
            return False, "inside the shipping lane at (%.0f, %.0f)" % (x, y)
    if rects_overlap(rect_bounds(cx, cy, 12000.0, 12000.0, yaw),
                     (PORT_BOX[0], PORT_BOX[1], PORT_BOX[2], PORT_BOX[3])):
        return False, "trail box touches the port search water"
    # launch flat: dry and level
    zs = []
    for i in range(5):
        for j in range(4):
            lx = LAUNCH_LX0 + (LAUNCH_LX1 - LAUNCH_LX0) * i / 4.0
            ly = LAUNCH_LY0 + (LAUNCH_LY1 - LAUNCH_LY0) * j / 3.0
            z = ground_ok(clear, *rel(cx, cy, yaw, lx, ly))
            if z is None:
                return False, "no ground traced under the launch at (%.0f, %.0f)" % rel(cx, cy, yaw, lx, ly)
            if z <= MIN_DRY_Z:
                return False, "launch sample at/below water (%.0f)" % z
            zs.append(z)
    if max(zs) - min(zs) > LAUNCH_RANGE:
        return False, "launch ground range %.0f too steep" % (max(zs) - min(zs))
    deck = max(zs) + 14.0
    if deck - WATER_Z > 600.0:
        # the ramp and dock below assume the deck stands no more than 6 m over the water
        return False, "launch deck %.0f cm over the water, too high" % (deck - WATER_Z)
    # cliff check: the hill rises inland (-lx) behind the launch
    rzs = []
    for ly in (-800.0, -267.0, 267.0, 800.0):
        z = ground_ok(clear, *rel(cx, cy, yaw, -2300.0, ly))
        if z is None:
            return False, "no ground traced inland at ly %.0f" % ly
        rzs.append(z)
    if sum(rzs) / len(rzs) < deck + 400.0:
        return False, "no cliff behind the launch (inland avg %.0f, deck %.0f)" % (sum(rzs) / len(rzs), deck)
    # water probed seaward (+lx) within reach of the launch
    water_dist = None
    lx = 600.0
    while lx <= 4000.0:
        z = ground_ok(clear, *rel(cx, cy, yaw, lx, 0.0))
        if z is not None and z <= MIN_DRY_Z:
            water_dist = lx
            break
        lx += 200.0
    if water_dist is None:
        return False, "no water probed seaward of the launch"
    rlx = water_dist + ROUTE_PAST
    # dock corridor samples (ramp + dock run past the launch deck edge): keep-out,
    # other jobs and the lane apply here exactly as on the deck
    lx = LAUNCH_LX1 + 200.0
    while lx <= water_dist + 1600.0:
        x, y = rel(cx, cy, yaw, lx, 0.0)
        if RWK.rw_keepout(x, y):
            return False, "dock corridor inside the River Walk keep-out at lx %.0f" % lx
        if near_other(x, y):
            return False, "dock corridor too close to another job's piece at lx %.0f" % lx
        if in_shipping_lane(x, y):
            return False, "dock corridor inside the shipping lane at lx %.0f" % lx
        lx += 400.0
    # cave spots: wet water under the arch, footing ground near the water level both sides
    for cly in CAVE_LYS:
        zc = ground_ok(clear, *rel(cx, cy, yaw, rlx, cly))
        if zc is None:
            return False, "no ground traced under cave at ly %.0f" % cly
        if zc > MIN_DRY_Z:
            return False, "cave at ly %.0f is not over water (%.0f)" % (cly, zc)
        for side in (-1.0, 1.0):
            for dy in (-700.0, 700.0):
                zf = ground_ok(clear, *rel(cx, cy, yaw, rlx + side * 650.0, cly + dy))
                if zf is None:
                    return False, "no footing ground at cave ly %.0f side %d" % (cly, side)
                if not (WATER_Z - 400.0 <= zf <= WATER_Z + 500.0):
                    return False, "cave footing too high/low at ly %.0f (%.0f)" % (cly, zf)
    # route samples: traced (water or shore), never in the shipping lane. The mids
    # between the groups are sampled too, so the water line never crosses a keep-out
    # or another job's piece between two checked groups.
    ly = 0.0
    while ly <= BEACH_LY:
        x, y = rel(cx, cy, yaw, rlx, ly)
        if in_shipping_lane(x, y):
            return False, "route enters the shipping lane at ly %.0f" % ly
        if RWK.rw_keepout(x, y):
            return False, "route inside the River Walk keep-out at ly %.0f" % ly
        if near_other(x, y):
            return False, "route too close to another job's piece at ly %.0f" % ly
        z = ground_ok(clear, x, y)
        if z is None:
            return False, "no ground traced on the route at ly %.0f" % ly
        ly += 500.0
    # beach flat: dry and level, water within reach seaward
    bzs = []
    for i in range(5):
        for j in range(4):
            lx = -BEACH_W / 2.0 + BEACH_W * i / 4.0
            ly = BEACH_LY - BEACH_D / 2.0 + BEACH_D * j / 3.0
            z = ground_ok(clear, *rel(cx, cy, yaw, lx, ly))
            if z is None:
                return False, "no ground traced under the beach bar at (%.0f, %.0f)" % rel(cx, cy, yaw, lx, ly)
            if z <= MIN_DRY_Z:
                return False, "beach bar sample at/below water (%.0f)" % z
            bzs.append(z)
    if max(bzs) - min(bzs) > BEACH_RANGE:
        return False, "beach ground range %.0f too steep" % (max(bzs) - min(bzs))
    beach_top = max(bzs) + 14.0
    if beach_top - WATER_Z > 600.0:
        # the landing ramp below assumes the deck stands no more than 6 m over the water
        return False, "beach deck %.0f cm over the water, too high" % (beach_top - WATER_Z)
    beach_water = None
    blx = BEACH_W / 2.0
    while blx <= BEACH_W / 2.0 + 3600.0:
        z = ground_ok(clear, *rel(cx, cy, yaw, blx, BEACH_LY))
        if z is not None and z <= MIN_DRY_Z:
            beach_water = blx
            break
        blx += 200.0
    if beach_water is None:
        return False, "no water probed seaward of the beach bar"
    # landing corridor samples (ramp runs past the beach deck edge)
    lx = BEACH_W / 2.0 + 200.0
    while lx <= beach_water + 400.0:
        x, y = rel(cx, cy, yaw, lx, BEACH_LY)
        if RWK.rw_keepout(x, y):
            return False, "landing corridor inside the River Walk keep-out at lx %.0f" % lx
        if near_other(x, y):
            return False, "landing corridor too close to another job's piece at lx %.0f" % lx
        if in_shipping_lane(x, y):
            return False, "landing corridor inside the shipping lane at lx %.0f" % lx
        lx += 400.0
    # Clearance boxes for the launch (deck, ramp and dock corridor), both caves and the
    # beach (deck and landing ramp). allow_water is on: the far coast sits inside the bay
    # water rectangles (the channel_mansions.py precedent); every footprint is still
    # checked over its full height, and only the caves, buoys, dock and ladders stand
    # over water. The z0 reaches the water surface so a moored boat in the dock or
    # landing blocks the site instead of being built through.
    launch_box = rect_bounds(*rel(cx, cy, yaw, (LAUNCH_LX0 - 200.0 + water_dist + 1600.0) / 2.0, 0.0),
                             water_dist + 1600.0 - (LAUNCH_LX0 - 200.0),
                             LAUNCH_LY1 - LAUNCH_LY0 + 400.0, yaw)
    if not clear.is_clear(launch_box[0], launch_box[1], launch_box[2], launch_box[3],
                          min(deck - 200.0, WATER_Z + 50.0), deck + 900.0, what="launch deck"):
        return False, "launch deck blocked (see skip line above)"
    cave_boxes = []
    for cly in CAVE_LYS:
        wx, wy = rel(cx, cy, yaw, rlx, cly)
        qx0, qx1, qy0, qy1 = rect_bounds(wx, wy, 2 * CAVE_HALF_W + 400.0, CAVE_LEN + 400.0, yaw)
        if not clear.is_clear(qx0, qx1, qy0, qy1, WATER_Z - 500.0, WATER_Z + 1400.0,
                              what="cave at ly %.0f" % cly):
            return False, "cave at ly %.0f blocked (see skip line above)" % cly
        cave_boxes.append((qx0, qx1, qy0, qy1))
    bx, by = rel(cx, cy, yaw, 0.0, BEACH_LY)
    beach_box = rect_bounds(*rel(cx, cy, yaw, (-BEACH_W / 2.0 - 200.0 + beach_water + 400.0) / 2.0,
                                 BEACH_LY),
                            beach_water + 400.0 - (-BEACH_W / 2.0 - 200.0),
                            BEACH_D + 400.0, yaw)
    if not clear.is_clear(beach_box[0], beach_box[1], beach_box[2], beach_box[3],
                          min(beach_top - 200.0, WATER_Z + 50.0), beach_top + 900.0, what="beach bar"):
        return False, "beach bar blocked (see skip line above)"
    info = {"deck": deck, "water_dist": water_dist, "rlx": rlx, "beach_top": beach_top,
            "beach_water": beach_water, "launch_box": launch_box, "cave_boxes": cave_boxes,
            "beach_box": beach_box}
    return True, info


def find_site(clear):
    """The first spoke that passes every check, or None."""
    tried = 0
    for head in HEADINGS:
        if abs((head - HC + 180.0) % 360.0 - 180.0) < CHANNEL_EXCL:
            continue
        r = math.radians(head)
        for rad in RADII:
            cx, cy = rad * math.cos(r), rad * math.sin(r)
            if PORT_BOX[0] <= cx <= PORT_BOX[1] and PORT_BOX[2] <= cy <= PORT_BOX[3]:
                continue
            yaw = math.degrees(math.atan2(-cy, -cx))   # local +lx points at the bay
            tried += 1
            ok, info = check_candidate(clear, cx, cy, yaw)
            if ok:
                log("site: heading %.0f radius %.0f centre (%.0f, %.0f) yaw %.1f, deck %.0f, "
                    "water %.0f cm seaward, route lx %.0f" %
                    (head, rad, cx, cy, yaw, info["deck"], info["water_dist"], info["rlx"]))
                bump("candidates_tried", tried)
                return cx, cy, yaw, info
            log("site candidate heading %.0f radius %.0f: refused, %s; next" % (head, rad, info))
    bump("candidates_tried", tried)
    return None


# ------------------------------------------------------------------ spawn texts, lights, rides
def spawn_texts():
    text_mat = None
    if eal.does_asset_exist(TEXT_MAT):
        text_mat = unreal.load_asset(TEXT_MAT)
    else:
        log("text material %s missing: signs use the default text material" % TEXT_MAT)
    n = 0
    for i, (label, text, x, y, z, yaw, size, rgb) in enumerate(TEXTS):
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(float(x), float(y), float(z)),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)))
            a.set_actor_label(P + "%02d_%s" % (i, label))
            a.set_folder_path(FOLDER + "/Signs")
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
                log("text %s: alignment not set (%s)" % (label, e))
            if text_mat is not None:
                c.set_editor_property("text_material", text_mat)
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            n += 1
        except Exception as e:  # noqa: BLE001
            log("text %s not made: %s" % (label, e))
    log("texts: %d lit invented-name signs" % n)


def spawn_lights():
    n = 0
    for (label, x, y, z, cd, radius, color) in LIGHTS:
        try:
            lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(float(x), float(y), float(z)))
            lamp.set_actor_label(P + label)
            lamp.set_folder_path(FOLDER + "/Lights")
            c = lamp.point_light_component
            try:
                c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            except Exception:  # noqa: BLE001
                pass
            c.set_editor_property("intensity", float(cd))
            c.set_editor_property("attenuation_radius", float(radius))
            c.set_editor_property("light_color", unreal.Color(r=int(color[0]), g=int(color[1]),
                                                              b=int(color[2]), a=255))
            c.set_editor_property("cast_shadows", False)
            n += 1
        except Exception as e:  # noqa: BLE001
            log("light %s failed: %s" % (label, e))
    log("lights: %d warm point lights (no shadows)" % n)


def ride_mark(label, x, y, z):
    """The WurkRide actor for job 290 at the trail start: found by label too."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Rides")
    try:
        a.set_editor_property("tags", list(a.tags) + [unreal.Name("WurkRide")])
        log("ride mark %s tagged WurkRide at (%.0f, %.0f, %.0f)" % (P + label, x, y, z))
    except Exception as e:  # noqa: BLE001
        log("ride mark %s at (%.0f, %.0f, %.0f) (tag not set: %s; find it by label)" % (P + label, x, y, z, e))
    bump("ride marks")


def write_ride():
    """Write the kayak route centreline for job 290's ride system."""
    if RIDE is None or RIDES_DIR is None:
        log("ride: none built, no json written")
        return
    label, js = RIDE
    os.makedirs(RIDES_DIR, exist_ok=True)
    path = os.path.join(RIDES_DIR, label + ".json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(js, fh, indent=1)
    log("ride json: %s (%s, %d points, width %.0f)" % (path, js["kind"], len(js["points"]), js["width"]))


# ------------------------------------------------------------------ run
def run():
    load_materials()              # before anything is destroyed: a missing asset stops the run intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed %d old %s* actors (no other actor touched)" % (len(gone), P))
    # allow_water: the far coast sits inside the bay water rectangles (the
    # channel_mansions.py precedent); every footprint is still checked over its full
    # height, and only the caves, buoys, dock and ladders stand over water.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    collect_other_points()
    rng = random.Random(863)
    found = find_site(clear)
    if found is None:
        log("no site fits: nothing built")
        return
    cx, cy, yaw, info = found
    deck, rlx = info["deck"], info["rlx"]
    f = Frame(Batch(), cx, cy, deck, yaw)
    # --- launch cove
    build_launch(f, rng, clear, info["water_dist"])
    lb = info["launch_box"]
    clear.claim(lb[0], lb[1], lb[2], lb[3], min(deck - 200.0, WATER_Z + 50.0), deck + 900.0)
    # --- sea caves (pieces stand over the water, feet sunk below the waterline)
    for k, cly in enumerate(CAVE_LYS):
        wx, wy = rel(cx, cy, yaw, rlx, cly)
        cf = Frame(f.b, wx, wy, deck, yaw)
        build_cave(cf, rng, CAVE_NAMES[k], k, 0.0, 0.0, WATER_Z)
        qb = info["cave_boxes"][k]
        clear.claim(qb[0], qb[1], qb[2], qb[3], WATER_Z - 500.0, WATER_Z + 1400.0)
    # --- route buoys from the launch dock to the beach landing (each buoy checked on
    # its own small box; one blocked buoy is skipped and logged, the route goes on)
    dock_end = rel(cx, cy, yaw, info["water_dist"] + 1400.0, 0.0)
    land_end = rel(cx, cy, yaw, rlx, BEACH_LY - 400.0)
    n_buoys, ly = 0, BUOY_EVERY
    while ly < BEACH_LY - 400.0:
        for sgn in (1.0, -1.0):
            bx, by = rel(cx, cy, yaw, rlx + sgn * BUOY_SIDE, ly)
            if RWK.rw_keepout(bx, by) or near_other(bx, by) or in_shipping_lane(bx, by):
                log("skip buoy at ly %.0f side %d: keep-out, another job, or the lane" % (ly, sgn))
                continue
            if not clear.is_clear(bx - 150.0, bx + 150.0, by - 150.0, by + 150.0,
                                  WATER_Z - 200.0, WATER_Z + 400.0,
                                  what="buoy at ly %.0f" % ly):
                continue
            wz = ground_ok(clear, bx, by)
            if wz is None:
                log("skip buoy at ly %.0f: no ground traced under it" % ly)
                continue
            if wz > MIN_DRY_Z:
                log("skip buoy at ly %.0f: dry ground under it (%.0f), not water" % (ly, wz))
                continue
            bf = Frame(f.b, bx, by, deck, yaw)
            build_buoy(bf, 0.0, 0.0, wz, sgn)
            clear.claim(bx - 150.0, bx + 150.0, by - 150.0, by + 150.0, WATER_Z - 200.0, WATER_Z + 400.0)
            n_buoys += 1
        ly += BUOY_EVERY
    log("route buoys: %d glowing markers from the launch dock to the landing" % n_buoys)
    # --- beach bar at the trail end
    bx, by = rel(cx, cy, yaw, 0.0, BEACH_LY)
    bf = Frame(f.b, bx, by, info["beach_top"], yaw)
    build_beach_bar(bf, rng, clear, info["beach_water"])
    bb = info["beach_box"]
    clear.claim(bb[0], bb[1], bb[2], bb[3],
                min(info["beach_top"] - 200.0, WATER_Z + 50.0), info["beach_top"] + 900.0)
    # --- ride handover for job 290: centreline from the launch dock through both caves
    # to the beach landing, floating just over the water
    pts = [[round(dock_end[0], 1), round(dock_end[1], 1), round(WATER_Z + 60.0, 1)]]
    ly = BUOY_EVERY / 2.0
    while ly < BEACH_LY - 400.0:
        px, py = rel(cx, cy, yaw, rlx, ly)
        pts.append([round(px, 1), round(py, 1), round(WATER_Z + 60.0, 1)])
        ly += 500.0
    pts.append([round(land_end[0], 1), round(land_end[1], 1), round(WATER_Z + 60.0, 1)])
    global RIDE
    RIDE = ("pskyx_ride_1",
            {"job": "par_sea_caves_kayak", "ride": P + "ride_1", "prefix": P, "n": 1,
             "kind": "kayak", "type": "kayak", "name": TRAIL_NAME,
             "width": 600.0, "width_cm": 600.0,
             "top": pts[0], "exit": pts[-1], "points": pts})
    ride_mark("ride_1", dock_end[0], dock_end[1], WATER_Z + 60.0)
    f.b.flush()
    spawn_texts()
    spawn_lights()
    try:
        write_ride()
    except Exception as e:  # noqa: BLE001
        log("FAILED writing ride json: %s\n%s" % (e, traceback.format_exc()[-1500:]))
        SKIPPED.append("ride json (error)")
    log("placed: " + (", ".join("%s %d" % (k, v) for k, v in sorted(COUNT.items())) or "none"))
    log("trail: launch cove, 2 lit sea caves, %d route buoys, beach bar; ride json: %s" %
        (n_buoys, "yes" if RIDE is not None else "no"))
    log("skipped: " + (", ".join(SKIPPED) or "none") + "; spots not clear: %d" % clear.skipped)
    log("nothing hidden, no existing actor moved or removed; only %s* actors from the previous run destroyed" % P)


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2600:])
try:
    if HERE:
        with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
            fh.write("\n".join(LOG) + "\n")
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
