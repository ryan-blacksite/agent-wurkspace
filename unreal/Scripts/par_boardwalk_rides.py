"""660 par_boardwalk_rides (label prefix pbrdx_, folder City/Paradise/BoardwalkRides).

SWARM.md table row 660, word for word:
    "A boardwalk ride strip on the east beach (rideable): a small roller coaster,
    a swing ride, a drop tower, game stalls, a candy kiosk | pbrdx_ |
    City/Paradise/BoardwalkRides | | open"

Governing text, in substance: the "City build-out" rules in RULES.md (additions
only; every spot checked with Scripts/city_clear.py before anything is placed
and claimed after; stand on clear.ground(x, y), never a guessed height; skip
and log where that finds nothing; one script, never saves, destroy only your
own prefix), the "Outside cleanup" look (the good side of the city: whites,
light greys, glass, brushed and dark metal, no browns, real proportions,
invented names, no people, no real brands), the Wave 2 rules (jobs 80-111:
the same build-out rules, seams first) and Ryan's Dec 13 utopia rule, word
for word: "We need to remember this needs to be utopia. Tons of places to hang
out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai +
Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded
with places to hang out and enjoy the ambiance of that place while talking to
others. This is a virtual world!" A ride strip with a boardwalk, stalls to
gather at and a candy kiosk is exactly that layer. No final pass yet (Dec 13:
no final passes on the city).

What it builds and where (runtime-checked, nothing guessed in advance): ONE
boardwalk ride strip, 95 m along the shore x 38 m deep, on a stone plinth
terrace: a grey-composite boardwalk along the front with a rail, globe lamps
and festoon strings; a small steel roller coaster (oval circuit with lift
hill, dip and camelback, paired supports, station platform with canopy and a
three-car train standing at it); a chair swing ride (tapered lattice mast,
lit crown, twelve chained chairs, fenced pad and queue rails); a drop tower
(lattice tower with ring frames and cross bracing, a twelve-seat carriage
parked low, fenced pad, operator booth); six prize-game stalls (skill games
only, no gambling wording) facing the boardwalk; a candy kiosk with a glass
display case; a ticket booth and an entry arch ("EAST BEACH RIDES"); benches
facing the water, planters with palms and shrubs, bollard lights, bins and
warm shadowless point lights. Invented names only: TIDELINE COASTER, SKY
SWING, SKYDROP, SUGAR TWIST and the stall names. Static pieces, like every
other ride in these scripts (the PC animates rideable motion later; job 660
says "(rideable)" in the same sense as the other ride jobs).

Site search, in order, first fit wins and is claimed (the rest are logged and
skipped; if nothing passes, nothing is built):
  1. the east pad's west and east waterfronts (bay_slab_e, x 24000..40000,
     y -10000..12000, the Neon District pad of jobs 42-44): strips running
     inland from the slab faces at y 6500/-6500/8500/-8500, ground traced in
     the slab/walk band. The pad's blocks are built out, so these are expected
     to be refused by city_clear - the checks, not hope, decide.
  2. the east far coast: radial spokes from the tower at theta -42..+6 deg
     (the due-east segment of the far-coast ring of tower_city_bay.py), each
     walked outward to its water-to-dry-land shoreline crossing. A candidate
     must trace dry land (over bay water z -3750) under the whole footprint
     with a ground spread of at most 600 cm (the plinth is a stone terrace
     built down past the lowest sample, the beach_far_coast.py precedent),
     stay at least 30 m from every coast house instance already in the level,
     clear the north-east ship-channel wedge, the east/north pads, the bay
     islands and barges of par_boardwalk.py, Bay Drive (cl_bay_drive.py's
     road rect) and the River Walk keep-out (rw_keepout.py), and pass
     city_clear boxes for the whole strip and for each ride, stall row, kiosk
     and arch before anything is queued.
Local frame: origin at the centre of the boardwalk front edge, +lx inland
(away from the water), +ly along the shore, lz up from the plinth top (traced
ground maximum + 6..8 cm). On sand segments the strip top is sampled per
segment from clear.ground(), never guessed.

Safety: the ONLY actors ever destroyed are pbrdx_* from a previous run of
this script (after every reused asset path has been verified, so a missing
asset leaves the old build intact). Nothing existing is moved, hidden,
re-materialled or deleted; nothing is hidden by this job. Every box is
checked with city_clear.Clearance(own_prefix="pbrdx_", allow_water=True)
before it is built; real dry ground is verified by the sampling above, so
allow_water only waives city_clear's coarse bay-water plan rectangles (the
beach_far_coast.py / cl_bay_drive.py precedent for dry land inside them).
Instanced: one ISM actor per part+material. New flat materials (grey deck
tones, coral train/carriage accent, candy pink) go in this job's own folder,
/Game/Jobs/par_boardwalk_rides (merge gate 5); every reused mesh/material path
was verified under unreal/Content/ on this branch.

Photoreal pass (job 695 `pass_par_boardwalk_rides`, edits this script in place,
same pbrdx_ prefix and actor folder; every placement kept unless listed here):
- new assets moved from /Game/City/Paradise/BoardwalkRides to
  /Game/Jobs/par_boardwalk_rides (merge gate rule 5/7).
- the boardwalk lamps are the bay's real tapered pole set (SM_LampX_Base, Foot,
  Pole, Collar, Cap in M_Bay_LampPole) under the lit globe, not stacked cylinders;
  the bollards use the same real pole and a real lathed bulb.
- every festoon, arch, crown-rim, drop-tower finial and bollard bulb is the kit's
  lathed SM_Hbcx_Bulb instead of a scaled sphere.
- the two boardwalk cafe tables and their four chairs are the downtown kit's real
  SM_Hrtx_DtableTop / DtablePed / DchairFabric / DchairSteel on the same centres;
  the cups sit on the real table top (78), not the old box top (80).
- the swing ride's flat cone canopy is the kit's lathed 12-sided SM_Hbcx_Canopy,
  scaled to the same 11 m diameter; its base is seated on the crown.
- the booth and ticket windows and the candy display case are real 3 cm glass
  SM_Pskx_Pane panes in SM_Pskx_Mullion frames with a warm interior glow strip
  (the old single glass boxes read as one flat sheet); the candy counter's
  bottles are the real SM_Pskx_Bottle.
- the coaster's running rails are round steel tube (cylinder segments) on the
  existing spine box with cross ties and a chain-lift run; the station gets
  boarding stanchions with a belt and a tactile edge strip.
- stall, booth and kiosk sign boards are the kit's real SM_Hbcx_SignPanel plate;
  the ticket lettering moved from 16 cm off the old box to 6 cm off the plate.
- the stall, candy and ticket signs and the stall lanterns were half buried in
  their valance/roof boxes; they now hang under them (their lettering moved with
  them), and the arch bulbs, which floated above the beam, hang under it.
- the drop tower gets brake fins, a haul cable and a top pulley block; the
  swing mast gets steel band collars.
- the entry arch posts are the kit's turned SM_Hbcx_Post and its beam is a real
  sign plate; the coral and candy materials are brightened (the old coral read
  brown at dusk).
No browns, no people, invented names unchanged. There is no coaster-rail,
swing-seat or drop-carriage mesh in Content (checked), so those assembled
pieces keep their primitive construction, tightened as above.

Run in the live editor (PC session only):
    py "Scripts/par_boardwalk_rides.py"
Log: par_boardwalk_rides.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Bay water z -3750 (tower_city_bay.WZ).
Model: Muse Ember 1.1 Free (job 660 original); pass by SubQ Savant 1.4 Free (job 695)
"""

import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else None
if HERE and HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pbrdx_"
FOLDER = "City/Paradise/BoardwalkRides"
GAME = "/Game/Jobs/par_boardwalk_rides"   # new assets only ever go in this job's own folder (merge gate 5)
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt" if "__file__" in globals() else None

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

WZ = -3750.0                 # bay water surface (tower_city_bay.WZ)

# Strip footprint in local cm: lx inland from the boardwalk front edge,
# ly along the shore. 95 m x 38 m.
LX1 = 3800.0
HALF = 4750.0
COAST_C = (3000.0, -2600.0)  # roller coaster oval centre (lx, ly)
COAST_A = 1500.0             # oval radius along ly
COAST_B = 550.0              # oval radius along lx
SWING_C = (1900.0, 300.0)
DROP_C = (2100.0, 2450.0)
MAX_SPREAD_FAR = 600.0
PAD_BAND = (-3770.0, -3680.0)
HOUSE_KEEP = 3000.0

# Reused assets (every path verified under unreal/Content/ on this branch).
# Nothing from the tower/office folders is ever named here (merge gate rule 4).
REUSED = {
    "white": "/Game/City/Plazas/M_PLZ_White",
    "steel": "/Game/City/Plazas/M_PLZ_Steel",
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "black": "/Game/City/Plazas/M_PLZ_Black",
    "darkmetal": "/Game/City/Plazas/M_PLZ_DarkMetal",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
    "glass": "/Game/Bay/MI_Bay_GlassTeal",
    "soil": "/Game/City/Plazas/M_PLZ_Soil",
    "teal": "/Game/City/StreetLife/M_Lifex_AwningTeal",
    "redawn": "/Game/City/Storefronts/M_SF_AwningRed",
    "glowwhite": "/Game/City/Signage/M_SGN_GlowWhite",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "benchslat": "/Game/City/Plazas/M_PLZ_Concrete",
    "benchmetal": "/Game/Bay/ParkDetail/M_ParkX_BlackMetal",
    "sand": "/Game/Bay/M_Bay_Sand",
    "pave": "/Game/Bay/MI_Bay_PaveLight",
    "paint_blue": "/Game/City/Traffic/M_Traf_Paint_blue",
    "paint_red": "/Game/City/Traffic/M_Traf_Paint_red",
    "paint_white": "/Game/City/Traffic/M_Traf_Paint_white",
    "paint_graphite": "/Game/City/Traffic/M_Traf_Paint_graphite",
    # Real kit materials for the real kit meshes added by this pass.
    "lamp_pole": "/Game/Bay/M_Bay_LampPole",
    "cushion": "/Game/City/Hangout/Downtown/M_Hrtx_FabricLight",
    "canvas_teal": "/Game/City/Hangout/BeachClub/M_Hbcx_CanvasTeal",
    "canvas_white": "/Game/City/Hangout/BeachClub/M_Hbcx_CanvasWhite",
    "ledwarm": "/Game/City/Paradise/SkyPools/M_Pskx_GlowWarm",
    "poolglass": "/Game/City/Paradise/SkyPools/M_Pskx_Glass",
    "whitestone": "/Game/City/Paradise/SkyPools/M_Pskx_WhiteStone",
    "bottleclear": "/Game/City/Paradise/SkyPools/M_Pskx_BottleClear",
}
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
BENCH_SEAT = "/Game/Bay/ParkDetail/SM_ParkX_SlatSeat"    # 180 long y, 9 deep x, 4 thick z, centred
BENCH_BACK = "/Game/Bay/ParkDetail/SM_ParkX_SlatBack"    # 180 long y, 3 deep x, 8 tall z, centred
BENCH_BAR = "/Game/Bay/ParkDetail/SM_ParkX_Bar"          # 100 x 100 x 100 chamfered bar, centred
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Real kit meshes (existing assets only; sizes from the builders that make them:
# hang_beach_club.py, par_infinity_pools.py, par_palm_courtyards.py).
BEACH = "/Game/City/Hangout/BeachClub/"
SKY = "/Game/City/Paradise/SkyPools/"
DOWN = "/Game/City/Hangout/Downtown/"
LAMPS = "/Game/Bay/LampsDetail/"
MESHES = {
    "bulb": BEACH + "SM_Hbcx_Bulb",            # lathed festoon bulb, 7 x 12, centred
    "canopy": BEACH + "SM_Hbcx_Canopy",        # lathed 12-sided umbrella canopy, r 220, 40 tall, pivot base
    "signpanel": BEACH + "SM_Hbcx_SignPanel",  # 4 thick x 500 long x 35 tall plate, centred
    "post": BEACH + "SM_Hbcx_Post",            # lathed post, 100 tall, pivot at its base
    "disc": BEACH + "SM_Hbcx_Disc",            # lathed disc, 92 across, 7 tall, pivot at its base
    "cushion_sq": BEACH + "SM_Hbcx_CushionSq", # chamfered 30 x 30 x 10 cushion
    "pane": SKY + "SM_Pskx_Pane",              # glass 100 long x 3 thick x 100 tall, centred
    "mullion": SKY + "SM_Pskx_Mullion",        # 10 x 8 cm section, 100 tall, centred
    "led": SKY + "SM_Pskx_Led",                # 100 long lit strip
    "bottle": SKY + "SM_Pskx_Bottle",          # 32 cm lathed bottle, pivot at the base
    "lamp_base": LAMPS + "SM_LampX_Base",      # 90 x 90 plate, 16 tall, pivot base
    "lamp_foot": LAMPS + "SM_LampX_Foot",      # 34 tall flare, pivot base
    "lamp_pole": LAMPS + "SM_LampX_Pole",      # 800 tall tapered pole, pivot base
    "lamp_collar": LAMPS + "SM_LampX_Collar",  # 22 tall collar
    "lamp_cap": LAMPS + "SM_LampX_Cap",        # 6.8 tall cap
    "table_top": DOWN + "SM_Hrtx_DtableTop",   # round cafe top r 58, top at z 78
    "table_ped": DOWN + "SM_Hrtx_DtablePed",
    "chair_fabric": DOWN + "SM_Hrtx_DchairFabric",  # cafe chair, base z 0, faces +x
    "chair_steel": DOWN + "SM_Hrtx_DchairSteel",
    "planter_stone": SKY + "SM_Pskx_PlanterStone",  # 95 cm square, 52 tall
    "planter_cope": SKY + "SM_Pskx_PlanterCope",
    "planter_soil": SKY + "SM_Pskx_PlanterSoil",
}

L = []
CNT = {}
TEXTS = []                  # (label, text, x, y, z, yaw, size)
LIGHTS = []                 # (label, x, y, z, candela, radius, (r, g, b))
MAT = {}
CLEAR = None
HOUSE_PTS = []

# Hard exclusion rectangles (world x0, x1, y0, y1) for a far-coast candidate:
# the two bay pads, Bay Drive's road strip (cl_bay_drive.py), and the bay
# islands/barges of par_boardwalk.py / par_sunset_piers.py (expanded past the
# built pieces), the port search water and the River Walk site.
EXCL_RECTS = [
    ("east pad (Neon District)", 24000.0, 40000.0, -10000.0, 12000.0),
    ("north pad (Marina)", -4000.0, 9000.0, 24000.0, 40000.0),
    ("Bay Drive road", 10900.0, 24000.0, -11900.0, -10300.0),
    ("River Walk site", -3290.0, 20000.0, -40000.0, -12400.0),
    ("SOLSTICE CAY island", 11950.0, 18050.0, -7800.0, -3200.0),
    ("PALMIRA CAY island", 16950.0, 23050.0, -3800.0, 800.0),
    ("CORALINE CAY island", 18450.0, 24550.0, 1200.0, 5800.0),
    ("NEON TIDE barge", 19900.0, 24100.0, 1300.0, 3700.0),
    ("VELVET CURRENT barge", 18400.0, 22600.0, -4700.0, -2300.0),
    ("GOLDEN WAKE barge", 19900.0, 24100.0, -8700.0, -6300.0),
    ("HARBOUR LIGHT barge", 18400.0, 22600.0, 4300.0, 6700.0),
    ("port search water", 11700.0, 22300.0, 13700.0, 30300.0),
]

# East-pad waterfront candidates first (origin on a slab face, lx inland):
# (kind, ox, oy, yaw, label). Bay water lies west and east of the pad.
PAD_CANDIDATES = [
    ("pad", 24000.0, 6500.0, 0.0, "east pad west waterfront y6500"),
    ("pad", 24000.0, -6500.0, 0.0, "east pad west waterfront y-6500"),
    ("pad", 40000.0, 6500.0, 180.0, "east pad east waterfront y6500"),
    ("pad", 40000.0, -6500.0, 180.0, "east pad east waterfront y-6500"),
    ("pad", 24000.0, 8500.0, 0.0, "east pad west waterfront y8500"),
    ("pad", 24000.0, -8500.0, 0.0, "east pad west waterfront y-8500"),
]
FAR_THETAS = (0.0, 6.0, -6.0, -12.0, -18.0, -24.0, -30.0, -36.0, -42.0)


def log(msg):
    L.append(str(msg))
    print("[pbrdx] " + str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def frame_pt(ox, oy, yaw, lx, ly):
    c = math.cos(math.radians(yaw))
    s = math.sin(math.radians(yaw))
    return (ox + c * lx - s * ly, oy + s * lx + c * ly)


def world_aabb(ox, oy, yaw, lx0, lx1, ly0, ly1, z0, z1):
    """Axis-aligned world box of a local rectangle (4 corners), for checks/claims."""
    pts = [frame_pt(ox, oy, yaw, lx, ly) for lx in (lx0, lx1) for ly in (ly0, ly1)]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), max(xs), min(ys), max(ys), z0, z1)


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
        so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    for m_ in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if m_ is not None:
            mel.set_base_material_usage(m_.get_base_material(),
                                        unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by part key (one mesh + one material per key) and flushes to ISM actors."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        e = self.q.setdefault(key, [mesh, mat, [], shadow])
        if e[0] is not mesh and e[0] != mesh:
            raise ValueError(f"pbrdx part {key} mixes meshes")
        if e[1] is not mat:
            raise ValueError(f"pbrdx part {key} mixes materials")
        e[2].append(t)

    def snapshot(self):
        return {k: len(v[2]) for k, v in self.q.items()}

    def rollback(self, snap):
        for k in list(self.q):
            if k not in snap:
                del self.q[k]
            else:
                del self.q[k][2][snap[k]:]

    def flush(self):
        actors = instances = 0
        for key in sorted(self.q):
            mesh, mat, ts, shadow = self.q[key]
            if not ts:
                continue
            ism_actor(P + key, mesh, mat, ts, shadow)
            actors += 1
            instances += len(ts)
            log(f"actor {P}{key}: {len(ts)} instances")
        self.q = {}
        return actors, instances


class Frame:
    """Local frame: lx inland from the boardwalk front edge, ly along the shore,
    lz up from the plinth top (oz). Yaw turns the whole strip to the shore."""

    def __init__(self, bt, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = bt, ox, oy, oz, yaw
        self.c = math.cos(math.radians(yaw))
        self.s = math.sin(math.radians(yaw))

    def pt(self, lx, ly):
        return (self.ox + self.c * lx - self.s * ly,
                self.oy + self.s * lx + self.c * ly)

    def pt3(self, lx, ly, lz):
        x, y = self.pt(lx, ly)
        return (x, y, self.oz + lz)

    def boxr(self, key, mat_key, lx0, lx1, ly0, ly1, lz0, lz1, shadow=True):
        """A box from local ranges (centre placed through the frame, yaw kept)."""
        lx0, lx1 = sorted((lx0, lx1))
        ly0, ly1 = sorted((ly0, ly1))
        lz0, lz1 = sorted((lz0, lz1))
        sx, sy, sz = lx1 - lx0, ly1 - ly0, lz1 - lz0
        if min(sx, sy, sz) < 0.5:
            bump("degenerate_skipped")
            return
        x, y = self.pt((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        self.b.add(key, CUBE, MAT[mat_key],
                   xform(x, y, self.oz + (lz0 + lz1) / 2.0, yaw=self.yaw,
                         sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0), shadow)

    def boxc(self, key, mat_key, lx, ly, lz, sx, sy, sz, dyaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        """A box centred at a local point; sizes along the frame axes turned by dyaw."""
        if min(sx, sy, sz) < 0.5:
            bump("degenerate_skipped")
            return
        x, y = self.pt(lx, ly)
        self.b.add(key, CUBE, MAT[mat_key],
                   xform(x, y, self.oz + lz, yaw=self.yaw + dyaw, pitch=pitch, roll=roll,
                         sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0), shadow)

    def cylv(self, key, mat_key, lx, ly, lz0, lz1, r):
        """A vertical cylinder from lz0 to lz1 at (lx, ly), radius r."""
        if lz1 - lz0 < 0.5 or r < 0.5:
            bump("degenerate_skipped")
            return
        x, y = self.pt(lx, ly)
        self.b.add(key, CYL, MAT[mat_key],
                   xform(x, y, self.oz + (lz0 + lz1) / 2.0, yaw=self.yaw,
                         sx=r / 50.0, sy=r / 50.0, sz=abs(lz1 - lz0) / 100.0))

    def ell(self, key, mat_key, lx, ly, lz, rx, ry, rz, dyaw=0.0, shadow=True):
        """An ellipsoid (engine sphere scaled) centred at a local point."""
        x, y = self.pt(lx, ly)
        self.b.add(key, SPHERE, MAT[mat_key],
                   xform(x, y, self.oz + lz, yaw=self.yaw + dyaw,
                         sx=2.0 * rx / 100.0, sy=2.0 * ry / 100.0, sz=2.0 * rz / 100.0), shadow)

    def cone(self, key, mat_key, lx, ly, lz, r, h):
        """An engine cone centred at a local point (base down, apex up)."""
        x, y = self.pt(lx, ly)
        self.b.add(key, CONE, MAT[mat_key],
                   xform(x, y, self.oz + lz, yaw=self.yaw,
                         sx=2.0 * r / 100.0, sy=2.0 * r / 100.0, sz=h / 100.0))

    def seg(self, key, mat_key, p0, p1, r, shadow=True):
        """A round bar between local points p0 and p1 (the out_park.py cylinder recipe)."""
        a = self.pt3(*p0)
        b = self.pt3(*p1)
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r < 0.4:
            bump("degenerate_skipped")
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.b.add(key, CYL, MAT[mat_key],
                   xform((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                         yaw=yaw, pitch=pitch, sx=r / 50.0, sy=r / 50.0, sz=ln / 100.0), shadow)

    def segbox(self, key, mat_key, p0, p1, width, thick, elong=16.0, shadow=True):
        """A box bar between local points p0 and p1, length along the segment
        (the amen_hillside slide recipe: positive pitch rises along +x)."""
        a = self.pt3(*p0)
        b = self.pt3(*p1)
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        horiz = math.hypot(dx, dy)
        ln = math.sqrt(horiz * horiz + dz * dz)
        if ln < 1.0 or min(width, thick) < 0.5:
            bump("degenerate_skipped")
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, horiz)) if horiz > 0.01 else (90.0 if dz > 0 else -90.0)
        self.b.add(key, CUBE, MAT[mat_key],
                   xform((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                         yaw=yaw, pitch=pitch, sx=(ln + elong) / 100.0,
                         sy=width / 100.0, sz=thick / 100.0), shadow)

    def mesh(self, key, mesh, mat_key, lx, ly, lz, yaw=0.0, pitch=0.0, roll=0.0,
             s=1.0, sx=None, sy=None, sz=None, shadow=True):
        """A real kit mesh at a local point (its pivot as the kit builder documents).
        One mesh + one material per key, like every other Batch part."""
        sx = s if sx is None else sx
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        x, y = self.pt(lx, ly)
        self.b.add(key, mesh, MAT[mat_key] if mat_key else None,
                   xform(x, y, self.oz + lz, yaw=self.yaw + yaw, pitch=pitch, roll=roll,
                         sx=sx, sy=sy, sz=sz), shadow)


def add_text(f, label, text, lx, ly, lz, face_deg, size):
    """face_deg is the local direction the lettering faces: 0 = +lx (inland),
    90 = +ly (along shore), 180 = -lx (toward the boardwalk/water), -90 = -ly."""
    x, y = f.pt(lx, ly)
    TEXTS.append(("%02d_%s" % (len(TEXTS), label), text, x, y, f.oz + lz, f.yaw + face_deg, size))
    bump("signs")


def add_light(f, label, lx, ly, lz, cd, radius, color=(255, 205, 150)):
    x, y = f.pt(lx, ly)
    LIGHTS.append((label, x, y, f.oz + lz, cd, radius, color))
    bump("lights")


# ------------------------------------------------------------------ materials
_pos = [0]


def _node(mat, cls):
    _pos[0] += 1
    return mel.create_material_expression(mat, cls, -1200 + (_pos[0] % 10) * 140, (_pos[0] // 10) * 120)


def _const3(mat, rgb):
    e = _node(mat, unreal.MaterialExpressionConstant3Vector)
    e.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    return e


def _const(mat, value):
    e = _node(mat, unreal.MaterialExpressionConstant)
    e.set_editor_property("r", float(value))
    return e


def make_mat(name, rgb, rough=0.8, metal=0.0, emit=0.0):
    """A flat material in this job's folder, loaded if it exists (the beach_bayfront recipe)."""
    path = f"{GAME}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log(f"material {name}: used_with_instanced_static_meshes not set ({ex})")
    mel.connect_material_property(_const3(m, rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(_const3(m, (rgb[0] * emit, rgb[1] * emit, rgb[2] * emit)), "",
                                      MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    for key, path in REUSED.items():
        MAT[key] = unreal.load_asset(path)
        bump("materials_reused")
    MAT["deck_a"] = make_mat("M_Pbrdx_DeckA", (0.32, 0.33, 0.34), rough=0.85)
    MAT["deck_b"] = make_mat("M_Pbrdx_DeckB", (0.24, 0.25, 0.27), rough=0.85)
    MAT["deck_dark"] = make_mat("M_Pbrdx_DeckDark", (0.07, 0.07, 0.08), rough=0.9, metal=0.2)
    # Bright coral, not the old dark brick tone that read brown at dusk.
    MAT["coral"] = make_mat("M_Pbrdx_Coral", (0.80, 0.22, 0.16), rough=0.45)
    MAT["pink"] = make_mat("M_Pbrdx_CandyPink", (0.80, 0.30, 0.46), rough=0.5)
    # Frosted lit glass for display cases and windows (emissive, so it reads lit at night).
    MAT["litglass"] = make_mat("M_Pbrdx_LitGlass", (0.58, 0.70, 0.72), rough=0.16, emit=0.55)
    bump("materials_made", 6)
    log(f"materials: {CNT.get('materials_reused', 0)} reused from main, 6 made in {GAME}")


# ------------------------------------------------------------------ site search
def collect_house_pts():
    """Coast-house instance points already in the level (jobs 13/51), so a far-
    coast candidate never lands on a village (the beach_far_coast.py recipe)."""
    pts = []
    prefixes = ("promx_house_", "promx_garage_", "bay_coast_coast_house", "coastx_")
    for a in eas.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(prefixes):
            continue
        try:
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
        except Exception:  # noqa: BLE001
            continue
        for c in comps:
            try:
                if isinstance(c, unreal.InstancedStaticMeshComponent):
                    for i in range(c.get_instance_count()):
                        t = c.get_instance_transform(i, True)
                        pts.append((float(t.translation.x), float(t.translation.y)))
                else:
                    o = a.get_actor_location()
                    pts.append((float(o.x), float(o.y)))
            except Exception:  # noqa: BLE001
                continue
    return pts


def far_candidates():
    """East far-coast candidate origins: for each spoke theta, the radii where
    traced ground crosses from bay water to dry land and stays dry inland."""
    out = []
    for theta in FAR_THETAS:
        ca = math.cos(math.radians(theta))
        sa = math.sin(math.radians(theta))
        rs = []
        zs = []
        r = 26000.0
        while r <= 76000.0:
            rs.append(r)
            # Trace from just over the coast's head height, never from the sky
            # (RULES checklist 3): a sky trace can stop on a roof or a slab.
            zs.append(CLEAR.ground(r * ca, r * sa, WZ + 2000.0))
            r += 1500.0

        def dry(z):
            return z is not None and z > WZ + 60.0

        found = 0
        i = 1
        while i < len(zs) and found < 2:
            if dry(zs[i]) and not dry(zs[i - 1]) and zs[i] is not None and zs[i] <= WZ + 1500.0:
                before = zs[max(0, i - 4):i]
                after = zs[i:i + 5]
                if sum(1 for z in before if not dry(z)) >= min(3, len(before)) and \
                        sum(1 for z in after if dry(z)) >= 4:
                    out.append(("far", rs[i] * ca, rs[i] * sa, theta,
                                f"far coast theta {theta:.0f} r {rs[i]:.0f}"))
                    found += 1
                    i += 8
                    continue
            i += 1
        if not found:
            log(f"far coast spoke {theta:.0f}: no water-to-dry-land crossing found")
    return out


def footprint_points(cand):
    """Sample points over the strip footprint (local grid -> world)."""
    _kind, ox, oy, yaw, _label = cand
    pts = []
    for lx in (150.0, 1000.0, 2000.0, 2900.0, 3650.0):
        for ly in (-4600.0, -2300.0, 0.0, 2300.0, 4600.0):
            pts.append(frame_pt(ox, oy, yaw, lx, ly))
    return pts


def check_candidate(cand):
    """(True, deck_top, glo, ghi) when a strip at cand fits, else (False, reason)."""
    kind, ox, oy, yaw, label = cand
    pts = footprint_points(cand)
    z_top = -3400.0 if kind == "pad" else WZ + 2000.0
    zs = []
    for (x, y) in pts:
        z = CLEAR.ground(x, y, z_top)
        if z is None:
            return False, f"no ground traced at ({x:.0f}, {y:.0f})"
        zs.append(z)
    glo, ghi = min(zs), max(zs)
    if kind == "pad":
        if glo < PAD_BAND[0] or ghi > PAD_BAND[1] or ghi - glo > 80.0:
            return False, f"ground {glo:.1f}..{ghi:.1f} is not the flat east-pad slab/walk"
        deck = ghi + 8.0
    else:
        if glo <= WZ + 60.0:
            return False, f"ground reaches z {glo:.1f}, not dry land over the water {WZ:.0f}"
        if ghi - glo > MAX_SPREAD_FAR:
            return False, f"ground spread {ghi - glo:.0f} cm is too steep for one terrace"
        deck = ghi + 6.0
        if deck - WZ < 100.0:
            return False, "terrace top would sit too close over the water"
        # Coast houses: keep the whole footprint clear of the villages.
        for (x, y) in pts:
            for (hx, hy) in HOUSE_PTS:
                if math.hypot(x - hx, y - hy) < HOUSE_KEEP:
                    return False, f"footprint sample {HOUSE_KEEP:.0f} cm or less from a coast house"
        # Ship channel wedge (city_ocean.py: heading 40 deg, ramp from 40000 cm):
        # refuse any far-coast sample inside the widened wedge (par_boardwalk test).
        for (x, y) in pts:
            if math.hypot(x, y) >= 36000.0:
                d = abs(math.degrees(math.atan2(y, x)) - 40.0)
                if d <= 32.0:
                    return False, f"inside the north-east ship channel wedge at ({x:.0f}, {y:.0f})"
    # River Walk keep-out over the whole footprint.
    if RWK is not None:
        for (x, y) in pts:
            why = RWK.rw_keepout_why(x, y)
            if why:
                return False, f"inside the River Walk keep-out ({'+'.join(why)}) at ({x:.0f}, {y:.0f})"
    # Hard exclusions (far-coast candidates only: pad candidates stand on the
    # east pad by design, rectangles the pads themselves sit inside).
    strip_aabb = world_aabb(ox, oy, yaw, 0.0, LX1, -HALF, HALF, deck - 300.0, deck + 2850.0)
    if kind == "far":
        for (name, x0, x1, y0, y1) in EXCL_RECTS:
            if rects_overlap(strip_aabb, (x0, x1, y0, y1)):
                return False, f"footprint touches {name}"
    # city_clear boxes: whole strip (margin 0, so a house/tree on the edge
    # counts) and an inset copy at the usual 50 cm margin, plus each ride,
    # the stall row, the candy/ticket corner and the entry arch.
    checks = [
        ("strip footprint", 0.0, LX1, -HALF, HALF, deck - 300.0, deck + 2850.0, 0.0),
        ("strip inset", 60.0, LX1 - 60.0, -HALF + 60.0, HALF - 60.0, deck - 250.0, deck + 2800.0, 50.0),
        ("coaster", 2300.0, 3700.0, -4250.0, -950.0, deck, deck + 1150.0, 50.0),
        ("swing ride", 750.0, 3050.0, -850.0, 1450.0, deck, deck + 2150.0, 50.0),
        ("drop tower", 1300.0, 2900.0, 1650.0, 3250.0, deck, deck + 2850.0, 50.0),
        ("stall row", 750.0, 1300.0, -4450.0, 2500.0, deck, deck + 320.0, 50.0),
        ("candy and tickets", 450.0, 1500.0, 3400.0, HALF, deck, deck + 350.0, 50.0),
        ("entry arch", 50.0, 650.0, 4600.0, HALF, deck, deck + 500.0, 50.0),
    ]
    for (what, lx0, lx1, ly0, ly1, z0, z1, margin) in checks:
        b = world_aabb(ox, oy, yaw, lx0, lx1, ly0, ly1, z0, z1)
        if not CLEAR.is_clear(b[0], b[1], b[2], b[3], b[4], b[5], margin=margin,
                              what=f"{label} {what}"):
            return False, f"{what} blocked (see skip line above)"
    return True, deck, glo, ghi


def claim_strip(cand, deck):
    kind, ox, oy, yaw, _label = cand
    lx0 = -760.0 if kind == "far" else 0.0     # the beach apron in front is this job's too
    b = world_aabb(ox, oy, yaw, lx0, LX1, -HALF, HALF, deck - 300.0, deck + 2850.0)
    CLEAR.claim(b[0], b[1], b[2], b[3], b[4], b[5])


# ------------------------------------------------------------------ the terrace deck
def _plank_tone(row_i, seg_i):
    return "deck_b" if (row_i * 37 + seg_i * 17) % 11 < 2 else "deck_a"


def build_deck(f, glo, kind):
    base_lz = (glo - 180.0) - f.oz
    # Stone plinth terrace: top at lz -34, under the substrate (no coplanar tops).
    f.boxr("plinth", "concrete", -10.0, LX1 + 10.0, -HALF - 10.0, HALF + 10.0, base_lz, -34.0)
    # Coping course on the beach face and a dark shadow reveal, so the plinth
    # reads as built stonework instead of one poured block.
    f.boxr("plinth_coping", "stone", -16.0, -10.0, -HALF - 6.0, HALF + 6.0, -46.0, -34.0)
    f.boxr("plinth_shadow", "deck_dark", -11.0, -9.0, -HALF, HALF, -120.0, -110.0, shadow=False)
    # Dark substrate, inset 8 cm, with steel fascia on the front and ends.
    f.boxr("substrate", "deck_dark", 8.0, LX1 - 8.0, -HALF + 8.0, HALF - 8.0, -34.0, -9.0, shadow=False)
    f.boxr("fascia_front", "deck_dark", 0.0, 8.0, -HALF, HALF, -34.0, -9.0)
    f.boxr("fascia_back", "deck_dark", LX1 - 8.0, LX1, -HALF, HALF, -34.0, -9.0)
    for ly0, ly1 in ((-HALF, -HALF + 8.0), (HALF - 8.0, HALF)):
        f.boxr("fascia_end", "deck_dark", 8.0, LX1 - 8.0, ly0, ly1, -34.0, -9.0)
    # Boardwalk planks lx 0..700: 28 cm boards on a 30 cm pitch (rows along lx),
    # butt-jointed every 900 cm along ly with the joint staggered per row.
    for j in range(23):
        x0 = j * 30.0 + 1.0
        offset = (j * 137) % 900
        first = 900.0 - offset if offset else 900.0
        cur = -HALF
        seg_i = 0
        flen = first
        while cur < HALF - 1.0:
            end = min(HALF, cur + flen)
            if end - (cur + 1.0) > 4.0:
                tone = _plank_tone(j + 40, seg_i)
                f.boxr("plank_" + tone, tone, x0, x0 + 28.0, cur + 1.0, end - 1.0, -9.0, 0.0, shadow=False)
                bump("planks")
            cur = end
            seg_i += 1
            flen = 900.0
    # Last edge board: the 23 rows above end at lx 689, leaving 11 cm of
    # substrate bare before the paving starts at 702.
    f.boxr("plank_edge", "deck_b", 690.0, 700.0, -HALF, HALF, -9.0, 0.0, shadow=False)
    bump("planks")
    # Midway paving slabs lx 700..3800, segments along ly with 2 cm gaps.
    ly = -HALF
    seg_i = 0
    while ly < HALF - 1.0:
        end = min(HALF, ly + 500.0)
        tone = "pave" if (seg_i * 37) % 9 < 4 else "concrete"
        f.boxr("paving_" + tone, tone, 702.0, LX1 - 2.0, ly + 1.0, end - 1.0, -8.0, 0.0, shadow=False)
        bump("paving_slabs")
        ly = end
        seg_i += 1
    # Sand beach in front of a far-coast terrace (lx -750..-12), each segment
    # following its own traced ground, never over the plinth top.
    if kind == "far":
        ly = -HALF
        while ly < HALF - 1.0:
            end = min(HALF, ly + 475.0)
            wx, wy = f.pt(-380.0, (ly + end) / 2.0)
            gz = CLEAR.ground(wx, wy, f.oz + 500.0)   # just above the strip, never from the sky
            if gz is None:
                bump("sand_skipped_no_ground")
            elif gz + 3.0 > f.oz - 25.0:
                bump("sand_skipped_high")
            else:
                b = world_aabb(f.ox, f.oy, f.yaw, -750.0, -12.0, ly + 1.0, end - 1.0,
                               gz - 35.0, gz + 3.0)
                if not CLEAR.is_clear(b[0], b[1], b[2], b[3], b[4], b[5], margin=0.0,
                                      what=f"beach apron ly {ly:.0f}..{end:.0f}"):
                    bump("sand_skipped_blocked")
                else:
                    f.boxr("sand", "sand", -750.0, -12.0, ly + 1.0, end - 1.0,
                           (gz - 35.0) - f.oz, (gz + 3.0) - f.oz, shadow=False)
                    bump("sand_segments")
            ly = end
    log(f"deck: plinth terrace lx -10..{LX1 + 10:.0f} x ly {2 * HALF:.0f} from lz {base_lz:.0f} "
        f"to -34, boardwalk planks lx 0..700, midway paving lx 700..{LX1:.0f}, top lz 0")


# ------------------------------------------------------------------ rails, lamps, fences
def rail_x(f, lx0, lx1, ly):
    n = max(1, int(round((lx1 - lx0) / 180.0)))
    for i in range(n + 1):
        f.mesh("rail_post", MESHES["post"], "steel", lx0 + (lx1 - lx0) * i / n, ly, 0.0,
               sx=0.9, sy=0.9, sz=1.05)
    f.boxr("rail_top", "steel", lx0, lx1, ly - 3.5, ly + 3.5, 105.0, 112.0)
    f.boxr("rail_mid", "steel", lx0, lx1, ly - 3.0, ly + 3.0, 55.0, 61.0)
    bump("rail_posts", n + 1)


def rail_y(f, ly0, ly1, lx):
    n = max(1, int(round((ly1 - ly0) / 180.0)))
    for i in range(n + 1):
        f.mesh("rail_post", MESHES["post"], "steel", lx, ly0 + (ly1 - ly0) * i / n, 0.0,
               sx=0.9, sy=0.9, sz=1.05)
    f.boxr("rail_top", "steel", lx - 3.5, lx + 3.5, ly0, ly1, 105.0, 112.0)
    f.boxr("rail_mid", "steel", lx - 3.0, lx + 3.0, ly0, ly1, 55.0, 61.0)
    bump("rail_posts", n + 1)


def ring_fence(f, cx, cy, r, gap_deg=180.0, gap_half=30.0):
    """Posts and two chord rails on a circle, open across the gap sector."""
    kept = []
    for k in range(24):
        deg = 15.0 * k
        d = abs((deg - gap_deg + 180.0) % 360.0 - 180.0)
        if d <= gap_half:
            continue
        a = math.radians(deg)
        pt = (cx + r * math.cos(a), cy + r * math.sin(a))
        kept.append((deg, pt))
        f.mesh("fence_post", MESHES["post"], "darkmetal", pt[0], pt[1], 0.0, sx=0.9, sy=0.9, sz=1.0)
        bump("fence_posts")
    for (d0, p0), (d1, p1) in zip(kept, kept[1:]):
        if d1 - d0 > 16.0:
            continue
        f.seg("fence_rail", "steel", (p0[0], p0[1], 96.0), (p1[0], p1[1], 96.0), 3.2)
        f.seg("fence_rail", "steel", (p0[0], p0[1], 54.0), (p1[0], p1[1], 54.0), 2.6)


def boardwalk_lamp(f, lx, ly):
    """The bay's real tapered pole set (SM_LampX_* in M_Bay_LampPole) under the
    lit globe, the amen_campus.py recipe."""
    f.mesh("lamp_base", MESHES["lamp_base"], "lamp_pole", lx, ly, 0.0)
    f.mesh("lamp_foot", MESHES["lamp_foot"], "lamp_pole", lx, ly, 10.0)
    f.mesh("lamp_post", MESHES["lamp_pole"], "lamp_pole", lx, ly, 14.0, sz=(300.0 - 14.0) / 800.0)
    f.mesh("lamp_collar", MESHES["lamp_collar"], "lamp_pole", lx, ly, 300.0)
    f.ell("lamp_globe", "bulb", lx, ly, 339.0, 17.0, 17.0, 19.0, shadow=False)
    f.mesh("lamp_cap", MESHES["lamp_cap"], "lamp_pole", lx, ly, 356.0, s=2.6)
    bump("lamps")


def build_railings_lamps(f):
    # Front (boardwalk) rail along lx 45, open at the entry gap ly 3550..4750.
    rail_y(f, -HALF, 3550.0, 45.0)
    # Back rail along the landward edge, and the two end rails (the south end
    # rail stops at the entry arch, lx 700..3800).
    rail_y(f, -HALF, HALF, LX1 - 45.0)
    rail_x(f, 45.0, LX1 - 45.0, -HALF + 45.0)
    rail_x(f, 700.0, LX1 - 45.0, HALF - 45.0)
    bump("railings")
    lamp_lys = [-4275.0 + 950.0 * i for i in range(10)]
    for ly in lamp_lys:
        boardwalk_lamp(f, 120.0, ly)
    # Festoon strings between consecutive boardwalk lamps (sagging wire + bulbs).
    for ly0, ly1 in zip(lamp_lys, lamp_lys[1:]):
        pts = [(120.0, ly0, 300.0),
               (120.0, ly0 + (ly1 - ly0) * 0.33, 276.0),
               (120.0, ly0 + (ly1 - ly0) * 0.66, 276.0),
               (120.0, ly1, 300.0)]
        for p0, p1 in zip(pts, pts[1:]):
            f.seg("festoon_wire", "black", p0, p1, 1.5, shadow=False)
        for (bx, by, bz) in pts[1:-1]:
            f.mesh("festoon_bulb", MESHES["bulb"], "bulb", bx, by, bz - 6.0, s=0.8, shadow=False)
        bump("festoons")
    log("rails: boardwalk front (entry gap at the south end), back and ends; "
        "10 globe lamps with festoon strings along the boardwalk")


# ------------------------------------------------------------------ furniture
def bench(f, lx, ly, dyaw):
    """A bench facing dyaw (local degrees from +lx; 180 faces the water) on the
    real ParkX slat/bar meshes (the par_boardwalk bench recipe)."""
    d = math.radians(dyaw)

    def at(u, v, z):
        return (lx + math.cos(d) * u - math.sin(d) * v, ly + math.sin(d) * u + math.cos(d) * v, z)

    def add(key, mesh, mat, u, v, z, sx=1.0, sy=1.0, sz=1.0):
        px, py, _pz = at(u, v, z)
        wx, wy = f.pt(px, py)
        f.b.add(key, mesh, mat, xform(wx, wy, f.oz + z, yaw=f.yaw + dyaw, sx=sx, sy=sy, sz=sz))

    for k in range(5):
        add("bench_slat", BENCH_SEAT, MAT["benchslat"], -20.0 + k * 10.5, 0.0, 46.0)
    for k in range(2):
        add("bench_slat_back", BENCH_BACK, MAT["benchslat"], -26.0, 0.0, 64.0 + k * 11.0)
    for sg in (-1.0, 1.0):
        add("bench_frame", BENCH_BAR, MAT["benchmetal"], 22.0, sg * 80.0, 22.0, 0.04, 0.05, 0.44)
        add("bench_frame", BENCH_BAR, MAT["benchmetal"], -26.0, sg * 80.0, 39.0, 0.04, 0.05, 0.78)
        add("bench_frame", BENCH_BAR, MAT["benchmetal"], -2.0, sg * 80.0, 42.0, 0.52, 0.04, 0.04)
    add("bench_frame", BENCH_BAR, MAT["benchmetal"], -26.0, 0.0, 76.0, 0.035, 1.68, 0.04)
    bump("benches")


def planter(f, lx, ly, size, with_palm):
    """A real kit stone planter (SM_Pskx_PlanterStone / Cope / Soil) at the old
    footprint, with shrubs, and a palm."""
    sxy = size / 95.0                  # the kit pot is 95 cm square at scale 1
    f.mesh("planter_pot", MESHES["planter_stone"], "whitestone", lx, ly, 0.0,
           sx=sxy, sy=sxy, sz=1.0)
    f.mesh("planter_cope", MESHES["planter_cope"], "stone", lx, ly, 0.0,
           sx=sxy, sy=sxy, sz=1.0)
    f.mesh("planter_soil", MESHES["planter_soil"], "soil", lx, ly, 0.0,
           sx=sxy, sy=sxy, sz=1.0)
    yaw = float(int(abs(lx) * 7 + abs(ly) * 13) % 360)
    if with_palm:
        wx, wy = f.pt(lx, ly)
        f.b.add("palm", PALM, None, xform(wx, wy, f.oz + 52.0, yaw=f.yaw + yaw, sx=0.95, sy=0.95, sz=0.95))
    for off in (-0.22 * size, 0.22 * size):
        sx_, sy_ = f.pt(lx + off, ly)
        f.b.add("shrub", SHRUB, None, xform(sx_, sy_, f.oz + 52.0, yaw=f.yaw + yaw + off, sx=0.8, sy=0.8, sz=0.8))
    bump("planters")


def queue_rail(f, lx0, ly0, lx1, ly1):
    """One straight queue rail: posts, top and mid round rails."""
    n = max(1, int(round(math.hypot(lx1 - lx0, ly1 - ly0) / 200.0)))
    for i in range(n + 1):
        f.mesh("queue_post", MESHES["post"], "darkmetal", lx0 + (lx1 - lx0) * i / n,
               ly0 + (ly1 - ly0) * i / n, 0.0, sx=0.8, sy=0.8, sz=0.95)
    f.seg("queue_top", "steel", (lx0, ly0, 92.0), (lx1, ly1, 92.0), 3.2)
    f.seg("queue_mid", "steel", (lx0, ly0, 52.0), (lx1, ly1, 52.0), 2.6)
    bump("queue_rails")


def bollard(f, lx, ly):
    f.mesh("bollard_base", MESHES["lamp_base"], "lamp_pole", lx, ly, 0.0, s=0.55)
    f.mesh("bollard_post", MESHES["lamp_pole"], "lamp_pole", lx, ly, 6.0, sz=0.06)
    f.mesh("bollard_globe", MESHES["bulb"], "bulb", lx, ly, 57.0, s=1.5, shadow=False)
    bump("bollards")


def build_furniture(f):
    for ly in (-4200.0, -1800.0, 1800.0, 3300.0):
        bench(f, 330.0, ly, 180.0)          # facing the water (-lx)
        f.cylv("bin", "darkmetal", 330.0, ly + 260.0, 0.0, 68.0, 24.0)
        f.cylv("bin_rim", "black", 330.0, ly + 260.0, 68.0, 74.0, 26.0)
        f.mesh("bin_lid", MESHES["disc"], "darkmetal", 330.0, ly + 260.0, 74.0, s=0.55)
        bump("bins")
    for ly in (-3900.0, -2800.0, -1700.0, -600.0, 650.0, 1600.0, 2700.0, 3800.0):
        bollard(f, 760.0, ly)
    planter(f, 650.0, -4500.0, 260.0, with_palm=True)
    planter(f, 1600.0, 4450.0, 260.0, with_palm=False)
    planter(f, 3450.0, -4450.0, 260.0, with_palm=True)
    planter(f, 3450.0, 4450.0, 260.0, with_palm=False)
    # Two cafe tables with pairs of chairs on the boardwalk by the candy kiosk:
    # the downtown kit's real table top / pedestal / chair meshes on the same centres.
    for (tx_, ty_) in ((620.0, 3400.0), (620.0, 4200.0)):
        f.mesh("cafe_pedestal", MESHES["table_ped"], "darkmetal", tx_, ty_, 0.0)
        f.mesh("cafe_top", MESHES["table_top"], "white", tx_, ty_, 0.0)
        f.cylv("cafe_cup", "white", tx_ + 18.0, ty_ + 12.0, 78.0, 89.0, 5.0)
        for (dx, dy, dyaw) in ((-95.0, 0.0, 0.0), (95.0, 0.0, 180.0)):
            f.mesh("cafe_chair_steel", MESHES["chair_steel"], "darkmetal", tx_ + dx, ty_ + dy, 0.0, yaw=dyaw)
            f.mesh("cafe_chair_fabric", MESHES["chair_fabric"], "cushion", tx_ + dx, ty_ + dy, 0.0, yaw=dyaw)
        bump("cafe_tables")
    log("furniture: 4 water-facing benches with bins, 8 bollard lights, 4 planters (2 palms), "
        "2 boardwalk cafe tables with chairs by the candy kiosk")


# ------------------------------------------------------------------ roller coaster
COAST_PROFILE = ((0.00, 180.0), (0.08, 180.0), (0.18, 520.0), (0.30, 980.0),
                 (0.38, 620.0), (0.48, 300.0), (0.58, 660.0), (0.68, 320.0),
                 (0.80, 540.0), (0.90, 260.0), (1.00, 180.0))


def coast_z(u):
    """Track centreline height at loop fraction u (smoothstep between controls)."""
    u = u % 1.0
    for (u0, z0), (u1, z1) in zip(COAST_PROFILE, COAST_PROFILE[1:]):
        if u0 <= u <= u1:
            t = (u - u0) / (u1 - u0) if u1 > u0 else 0.0
            t = t * t * (3.0 - 2.0 * t)
            return z0 + (z1 - z0) * t
    return COAST_PROFILE[-1][1]


def coast_pt(theta):
    """Local track point at oval angle theta (station at theta = pi)."""
    lx = COAST_C[0] + COAST_B * math.cos(theta)
    ly = COAST_C[1] + COAST_A * math.sin(theta)
    u = ((theta - math.pi) % (2.0 * math.pi)) / (2.0 * math.pi)
    return (lx, ly, coast_z(u))


def coaster_car(f, centre_theta, car_idx):
    """One three-bench coaster car standing on the flat station segment."""
    p = coast_pt(centre_theta)
    q0 = coast_pt(centre_theta - 0.18)
    q1 = coast_pt(centre_theta + 0.18)
    dx, dy, dz = q1[0] - q0[0], q1[1] - q0[1], q1[2] - q0[2]
    horiz = math.hypot(dx, dy)
    yaw_local = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, horiz)) if horiz > 0.01 else 0.0
    tx, ty = (dx / horiz, dy / horiz) if horiz > 0.01 else (0.0, 1.0)

    def at(off, side, z):
        # off along the tangent, side across it (left), z absolute local.
        return (p[0] + tx * off - ty * side, p[1] + ty * off + tx * side, z)

    body_z = p[2] + 58.0
    bx, by, _bz = at(0.0, 0.0, body_z)
    f.boxc(f"car{car_idx}_body", "coral", bx, by, body_z, 480.0, 150.0, 64.0,
           dyaw=yaw_local, pitch=pitch)
    f.boxc(f"car{car_idx}_nose", "coral", *at(245.0, 0.0, body_z - 12.0), 110.0, 140.0, 44.0,
           dyaw=yaw_local, pitch=pitch)
    for off in (-150.0, 30.0, 170.0):
        sx_, sy_, _sz = at(off, 0.0, body_z + 28.0)
        f.boxc(f"car{car_idx}_seat", "black", sx_, sy_, body_z + 28.0, 52.0, 124.0, 14.0,
               dyaw=yaw_local, pitch=pitch)
        f.mesh("car_cushion", MESHES["cushion_sq"], "cushion", sx_, sy_, body_z + 35.0,
               yaw=yaw_local, pitch=pitch, sx=1.7, sy=4.1, sz=0.6)
        f.seg("car_lapbar", "steel", at(off + 26.0, -46.0, body_z + 46.0),
              at(off + 26.0, 46.0, body_z + 46.0), 3.0, shadow=False)
        bx2, by2, _bz2 = at(off - 34.0, 0.0, body_z + 62.0)
        f.boxc(f"car{car_idx}_back", "paint_graphite", bx2, by2, body_z + 62.0, 14.0, 124.0, 78.0,
               dyaw=yaw_local, pitch=pitch - 14.0)
        for side in (-42.0, 42.0):
            hx, hy, _hz = at(off - 30.0, side, body_z + 108.0)
            f.boxc(f"car{car_idx}_head", "coral", hx, hy, body_z + 108.0, 16.0, 30.0, 30.0,
                   dyaw=yaw_local, pitch=pitch - 14.0)
    for off in (-160.0, 160.0):
        wx_, wy_, _wz = at(off, 0.0, p[2] + 16.0)
        f.boxc(f"car{car_idx}_bogie", "darkmetal", wx_, wy_, p[2] + 16.0, 96.0, 118.0, 26.0,
               dyaw=yaw_local, pitch=pitch)
    bump("coaster_cars")


def build_coaster(f):
    n = 56
    pts = [coast_pt(math.pi + 2.0 * math.pi * i / n) for i in range(n)]
    for i in range(n):
        p0 = pts[i]
        p1 = pts[(i + 1) % n]
        f.segbox("track_deck", "darkmetal", p0, p1, 110.0, 14.0)
        # Paired round running rails (real steel tube) offset across the deck,
        # cross ties on the spine, and a chain-lift line up the ascent.
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        hl = math.hypot(dx, dy) or 1.0
        px, py = -dy / hl, dx / hl
        for sgn in (-1.0, 1.0):
            a = (p0[0] + sgn * 35.0 * px, p0[1] + sgn * 35.0 * py, p0[2] + 14.0)
            b = (p1[0] + sgn * 35.0 * px, p1[1] + sgn * 35.0 * py, p1[2] + 14.0)
            f.seg("track_rail", "steel", a, b, 7.0)
        mx, my = (p0[0] + p1[0]) / 2.0, (p1[1] + p0[1]) / 2.0
        f.boxc("track_tie", "darkmetal", mx, my, (p0[2] + p1[2]) / 2.0 + 9.0,
               110.0, 9.0, 5.0, dyaw=math.degrees(math.atan2(dy, dx)) + 90.0)
        if p1[2] - p0[2] > 3.0:
            f.seg("track_chain", "darkmetal", (p0[0], p0[1], p0[2] + 10.0),
                  (p1[0], p1[1], p1[2] + 10.0), 2.2, shadow=False)
        bump("track_segments")
    # Paired support columns with footings and a cross brace every 4th joint.
    for i in range(0, n, 4):
        p0 = pts[i]
        p1 = pts[(i + 1) % n]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        hl = math.hypot(dx, dy) or 1.0
        px, py = -dy / hl, dx / hl
        feet = []
        for sgn in (-1.0, 1.0):
            fx, fy = p0[0] + sgn * 48.0 * px, p0[1] + sgn * 48.0 * py
            feet.append((fx, fy))
            f.boxc("support_foot", "concrete", fx, fy, 9.0, 96.0, 96.0, 18.0,
                   dyaw=math.degrees(math.atan2(dy, dx)))
            f.cylv("support_col", "white", fx, fy, 18.0, p0[2] - 7.0, 11.0)
        zm = (18.0 + p0[2] - 7.0) / 2.0
        f.seg("support_brace", "steel", (feet[0][0], feet[0][1], zm), (feet[1][0], feet[1][1], zm), 5.0)
        bump("support_pairs")
    # Station platform beside the low (front) side of the oval, with steps at
    # both ends, a canopy on posts and the lit name sign facing the midway.
    f.boxr("station_platform", "stone", 2150.0, 2360.0, -3350.0, -1850.0, 0.0, 185.0)
    f.boxr("station_edge", "paint_white", 2330.0, 2360.0, -3350.0, -1850.0, 185.0, 188.0, shadow=False)
    f.boxr("station_tactile", "paint_white", 2336.0, 2346.0, -3340.0, -1860.0, 188.0, 188.6, shadow=False)
    # Boarding stanchions and a red belt along the platform's west side.
    for g_ly in (-3300.0, -2900.0, -2500.0, -2100.0):
        f.mesh("station_gate_post", MESHES["mullion"], "steel", 2165.0, g_ly, 185.0, sz=0.95)
    f.seg("station_gate_belt", "redawn", (2165.0, -3300.0, 270.0), (2165.0, -2100.0, 270.0), 2.0,
          shadow=False)
    # Steps down at both platform ends: south ly -3650..-3350, north mirror.
    for (ly0, ly1, top) in ((-3500.0, -3350.0, 124.0), (-3650.0, -3500.0, 62.0),
                            (-1850.0, -1700.0, 124.0), (-1700.0, -1550.0, 62.0)):
        f.boxr("station_step", "stone", 2150.0, 2360.0, ly0, ly1, 0.0, top)
    for ly in (-3250.0, -1950.0):
        f.mesh("station_post", MESHES["post"], "steel", 2200.0, ly, 185.0,
               sx=1.3, sy=1.3, sz=2.45)
        f.mesh("station_post", MESHES["post"], "steel", 2345.0, ly, 185.0,
               sx=1.3, sy=1.3, sz=2.45)
    f.boxr("station_roof", "white", 2120.0, 2440.0, -3350.0, -1850.0, 430.0, 442.0)
    f.boxr("station_fascia", "steel", 2120.0, 2128.0, -3350.0, -1850.0, 418.0, 430.0)
    f.mesh("station_sign", MESHES["signpanel"], "black", 2112.0, -2600.0, 384.0,
           sx=4.0, sy=1.8, sz=2.63)
    f.seg("station_sign_rod", "steel", (2112.0, -2900.0, 430.0), (2120.0, -2900.0, 442.0), 2.5, shadow=False)
    f.seg("station_sign_rod", "steel", (2112.0, -2300.0, 430.0), (2120.0, -2300.0, 442.0), 2.5, shadow=False)
    add_text(f, "coaster_sign", "TIDELINE COASTER", 2100.0, -2600.0, 384.0, 180.0, 46.0)
    # The three-car train stands on the station segment (theta pi, +-0.35 rad).
    for k, dtheta in enumerate((-0.36, 0.0, 0.36)):
        coaster_car(f, math.pi + dtheta, k)
    # Queue switchback in front of the platform.
    queue_rail(f, 1750.0, -3250.0, 1750.0, -1950.0)
    queue_rail(f, 1950.0, -3250.0, 1950.0, -2350.0)
    queue_rail(f, 1750.0, -2600.0, 1950.0, -2600.0)
    bump("coasters")
    log("coaster TIDELINE COASTER: oval 30 x 11 m, lift hill to 9.8 m, station platform "
        "with canopy and sign, three-car train at the station, queue rails")


# ------------------------------------------------------------------ swing ride
def build_swing(f):
    cx, cy = SWING_C
    f.cylv("swing_pad", "concrete", cx, cy, 0.0, 12.0, 1050.0)
    # Mast legs splayed from the pad to the crown column, with cross braces.
    leg_base = []
    leg_top = []
    for k in range(4):
        a = math.radians(45.0 + 90.0 * k)
        leg_base.append((cx + 520.0 * math.cos(a), cy + 520.0 * math.sin(a), 12.0))
        leg_top.append((cx + 130.0 * math.cos(a), cy + 130.0 * math.sin(a), 1500.0))
        f.seg("swing_leg", "steel", leg_base[-1], leg_top[-1], 13.0)
        f.cylv("swing_foot", "darkmetal", leg_base[-1][0], leg_base[-1][1], 12.0, 34.0, 30.0)
    for k in range(4):
        b0 = leg_base[k]
        b1 = leg_base[(k + 1) % 4]
        t0 = leg_top[k]
        t1 = leg_top[(k + 1) % 4]
        m0 = tuple(b0[i] + (t0[i] - b0[i]) * 0.45 for i in range(3))
        m1 = tuple(b1[i] + (t1[i] - b1[i]) * 0.45 for i in range(3))
        f.seg("swing_brace", "steel", m0, m1, 6.0)
        f.seg("swing_brace", "steel", m0, t1, 5.0)
    f.cylv("swing_mast", "white", cx, cy, 12.0, 1750.0, 55.0)
    for zb in (500.0, 800.0, 1100.0, 1400.0):
        f.cylv("swing_band", "steel", cx, cy, zb, zb + 10.0, 58.0)
    f.cylv("swing_crown", "coral", cx, cy, 1680.0, 1725.0, 480.0)
    # The kit's lathed 12-sided canopy seated on the crown (same 11 m diameter
    # as the old cone; it is a real canopy profile, 102 tall instead of 240).
    f.mesh("swing_canopy", MESHES["canopy"], "canvas_teal", cx, cy, 1725.0, s=2.55)
    f.mesh("swing_finial", MESHES["bulb"], "bulb", cx, cy, 1832.0, s=3.0, shadow=False)
    for k in range(12):
        a = math.radians(30.0 * k)
        f.mesh("swing_rim_bulb", MESHES["bulb"], "bulb", cx + 486.0 * math.cos(a),
               cy + 486.0 * math.sin(a), 1702.0, s=1.0, shadow=False)
    # Twelve chained chairs at rest: chains from the crown rim down-out to the
    # chair tops, chairs facing their tangent.
    chair_paints = ("paint_blue", "paint_red", "paint_white", "coral")
    for k in range(12):
        ang = math.radians(15.0 + 30.0 * k)
        ca, sa = math.cos(ang), math.sin(ang)
        top = (cx + 850.0 * ca, cy + 850.0 * sa)
        tangent_yaw = math.degrees(ang) - 90.0     # clockwise travel, seen from above
        trad = math.radians(tangent_yaw)
        tx_, ty_ = math.cos(trad), math.sin(trad)
        px_, py_ = -math.sin(trad), math.cos(trad)
        # Chains land on the backrest top corners (chairs hang at loading height).
        bx = top[0] - 34.0 * tx_
        by = top[1] - 34.0 * ty_
        for sgn in (-1.0, 1.0):
            f.seg("swing_chain", "darkmetal", (cx + 460.0 * ca, cy + 460.0 * sa, 1720.0),
                  (bx + sgn * 50.0 * px_, by + sgn * 50.0 * py_, 325.0), 3.0, shadow=False)
        mk = chair_paints[k % 4]
        f.boxc(f"swing_seat_{mk}", mk, top[0], top[1], 210.0, 58.0, 112.0, 10.0, dyaw=tangent_yaw)
        f.mesh("swing_cushion", MESHES["cushion_sq"], "cushion", top[0], top[1], 215.0,
               yaw=tangent_yaw, sx=1.9, sy=3.7, sz=0.6)
        f.boxc(f"swing_back_{mk}", mk, bx, by, 262.0, 10.0, 112.0, 118.0, dyaw=tangent_yaw)
        # Lap bar across the front of the seat.
        fx = top[0] + 38.0 * tx_
        fy = top[1] + 38.0 * ty_
        f.seg("swing_lapbar", "steel", (fx - 50.0 * px_, fy - 50.0 * py_, 252.0),
              (fx + 50.0 * px_, fy + 50.0 * py_, 252.0), 3.5, shadow=False)
    # Name sign on the mast, below the chains' swing, facing the boardwalk.
    f.boxr("swing_sign", "black", cx - 190.0, cx - 174.0, cy - 270.0, cy + 270.0, 1080.0, 1300.0)
    for (ly, ey) in ((cy - 200.0, cy - 38.0), (cy + 200.0, cy + 38.0)):
        f.seg("swing_sign_arm", "steel", (cx - 174.0, ly, 1190.0), (cx - 33.0, ey, 1190.0), 4.0)
    add_text(f, "swing_sign", "SKY SWING", cx - 196.0, cy, 1190.0, 180.0, 52.0)
    ring_fence(f, cx, cy, 1050.0)
    queue_rail(f, 700.0, cy - 200.0, 850.0, cy - 200.0)
    queue_rail(f, 700.0, cy + 200.0, 850.0, cy + 200.0)
    bump("swing_rides")
    log("swing ride SKY SWING: lattice mast to 17.5 m, lit crown, 12 chained chairs at "
        "rest, fenced pad with a front entry gap and queue rails")


# ------------------------------------------------------------------ drop tower
def build_drop(f):
    cx, cy = DROP_C
    f.cylv("drop_pad", "concrete", cx, cy, 0.0, 12.0, 680.0)
    # Four tapered corner posts, ring frames and alternating face braces.
    base_half, top_half, top_z = 240.0, 130.0, 2650.0
    corners = [(-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)]

    def corner_pt(sx, sy, z):
        h = base_half + (top_half - base_half) * (z / top_z)
        return (cx + sx * h, cy + sy * h, z)

    for (sx, sy) in corners:
        f.seg("drop_post", "steel", corner_pt(sx, sy, 12.0), corner_pt(sx, sy, top_z), 20.0)
        f.cylv("drop_foot", "darkmetal", cx + sx * base_half, cy + sy * base_half, 12.0, 40.0, 36.0)
    for z in (450.0, 900.0, 1350.0, 1800.0, 2250.0):
        h = base_half + (top_half - base_half) * (z / top_z)
        f.boxr("drop_ring_lx", "steel", cx - h, cx + h, cy - h - 9.0, cy - h + 9.0, z - 9.0, z + 9.0)
        f.boxr("drop_ring_lx", "steel", cx - h, cx + h, cy + h - 9.0, cy + h + 9.0, z - 9.0, z + 9.0)
        f.boxr("drop_ring_ly", "steel", cx - h - 9.0, cx - h + 9.0, cy - h, cy + h, z - 9.0, z + 9.0)
        f.boxr("drop_ring_ly", "steel", cx + h - 9.0, cx + h + 9.0, cy - h, cy + h, z - 9.0, z + 9.0)
    levels = [12.0, 450.0, 900.0, 1350.0, 1800.0, 2250.0, top_z]
    for li in range(len(levels) - 1):
        z0, z1 = levels[li], levels[li + 1]
        for fi in range(4):
            a0 = corners[fi]
            a1 = corners[(fi + 1) % 4]
            if li % 2 == 0:
                p0 = corner_pt(a0[0], a0[1], z0)
                p1 = corner_pt(a1[0], a1[1], z1)
            else:
                p0 = corner_pt(a1[0], a1[1], z0)
                p1 = corner_pt(a0[0], a0[1], z1)
            f.seg("drop_brace", "steel", p0, p1, 6.0)
    f.boxr("drop_cap", "coral", cx - top_half - 40.0, cx + top_half + 40.0,
           cy - top_half - 40.0, cy + top_half + 40.0, top_z, top_z + 80.0)
    f.mesh("drop_finial", MESHES["bulb"], "bulb", cx, cy, top_z + 95.0, s=2.4, shadow=False)
    # Haul cable from the cap pulley down to the carriage, and the brake fin
    # stack on the boardwalk face of the tower.
    f.mesh("drop_pulley", MESHES["mullion"], "steel", cx, cy, top_z - 40.0, sz=0.4)
    f.seg("drop_cable", "darkmetal", (cx, cy, top_z - 20.0), (cx, cy, 560.0), 1.8, shadow=False)
    for k in range(8):
        zz = 380.0 + k * 250.0
        h = base_half + (top_half - base_half) * (zz / top_z)
        f.boxr("drop_brakefin", "steel", cx - h - 20.0, cx - h - 2.0,
               cy - 26.0, cy + 26.0, zz, zz + 12.0)
    # Crown sign facing the boardwalk, hung from the cap's front face.
    f.boxr("drop_sign", "black", cx - 205.0, cx - 189.0, cy - 310.0, cy + 310.0, 2380.0, 2600.0)
    for ly in (cy - 220.0, cy + 220.0):
        f.seg("drop_sign_arm", "steel", (cx - 189.0, ly, 2540.0), (cx - 150.0, ly, top_z + 30.0), 4.0)
    add_text(f, "drop_sign", "SKYDROP", cx - 211.0, cy, 2490.0, 180.0, 58.0)
    # Carriage parked at loading height: central sleeve on the tower, seats out.
    f.cylv("drop_carriage", "darkmetal", cx, cy, 170.0, 520.0, 170.0)
    f.cylv("drop_collar", "coral", cx, cy, 500.0, 550.0, 230.0)
    for k in range(12):
        ang = math.radians(30.0 * k + 15.0)
        ca, sa = math.cos(ang), math.sin(ang)
        sx_, sy_ = cx + 300.0 * ca, cy + 300.0 * sa
        yaw_local = math.degrees(ang)      # facing outward
        f.boxc("drop_seat", "paint_graphite", sx_, sy_, 215.0, 56.0, 104.0, 10.0, dyaw=yaw_local)
        f.mesh("drop_cushion", MESHES["cushion_sq"], "cushion", sx_, sy_, 220.0,
               yaw=yaw_local, sx=1.9, sy=3.5, sz=0.5)
        bx = sx_ - 32.0 * ca
        by = sy_ - 32.0 * sa
        f.boxc("drop_back", "coral", bx, by, 280.0, 10.0, 104.0, 130.0, dyaw=yaw_local)
        # Overhead harness bar from the carriage collar down over the seat back
        # (it used to stop 2.5 m above the seats).
        f.seg("drop_harness", "steel", (cx + 190.0 * ca, cy + 190.0 * sa, 540.0),
              (sx_ + 30.0 * ca, sy_ + 30.0 * sa, 350.0), 3.5, shadow=False)
        # Foot board under the seat.
        fx = sx_ + 42.0 * ca
        fy = sy_ + 42.0 * sa
        f.boxc("drop_footboard", "darkmetal", fx, fy, 150.0, 34.0, 96.0, 8.0, dyaw=yaw_local)
    ring_fence(f, cx, cy, 680.0)
    # Operator booth between the fence and the boardwalk, window to the tower.
    bx, by = 1300.0, cy
    f.boxr("booth_body", "white", bx - 110.0, bx + 110.0, by - 110.0, by + 110.0, 0.0, 250.0)
    f.boxr("booth_roof", "darkmetal", bx - 135.0, bx + 135.0, by - 135.0, by + 135.0, 250.0, 262.0)
    # Real 3 cm glass panes in mullion frames on both faces, with a warm
    # interior strip behind the west (boardwalk) window.
    for gx in (bx - 111.0, bx + 111.0):
        f.mesh("booth_glass", MESHES["pane"], "poolglass", gx, by, 175.0,
               yaw=90.0, sx=1.6, sz=0.9, shadow=False)
        for gy in (by - 80.0, by, by + 80.0):
            f.mesh("booth_mullion", MESHES["mullion"], "steel", gx, gy, 175.0, sz=0.9)
    f.mesh("booth_glow", MESHES["led"], "ledwarm", bx - 40.0, by, 200.0,
           yaw=90.0, sx=1.4, shadow=False)
    f.mesh("booth_sign", MESHES["signpanel"], "black", bx - 124.0, by, 222.0,
           sy=0.38, sz=1.49)
    for sy_ in (-70.0, 70.0):
        f.seg("booth_sign_rod", "steel", (bx - 122.0, by + sy_, 222.0),
              (bx - 110.0, by + sy_, 222.0), 2.0, shadow=False)
    add_text(f, "booth_sign", "OPERATOR", bx - 129.0, by, 222.0, 180.0, 34.0)
    bump("drop_towers")
    log("drop tower SKYDROP: lattice tower to 26.5 m with ring frames and braces, "
        "12-seat carriage parked low, fenced pad, operator booth")


# ------------------------------------------------------------------ game stalls and candy kiosk
def game_stall(f, ly_c, name, accent):
    """One prize stall centred ly_c, front facing the boardwalk (-lx)."""
    f.boxr("stall_floor", "stone", 820.0, 1260.0, ly_c - 350.0, ly_c + 350.0, 0.0, 4.0, shadow=False)
    f.boxr("stall_back", "white", 1230.0, 1255.0, ly_c - 350.0, ly_c + 350.0, 4.0, 250.0)
    for off in (-320.0, -160.0, 0.0, 160.0, 320.0):
        f.boxc("stall_batten", "darkmetal", 1227.0, ly_c + off, 127.0, 6.0, 10.0, 246.0)
    for off in (-345.0, 345.0):
        f.boxr("stall_side", "white", 830.0, 1240.0, ly_c + off - 5.0, ly_c + off + 5.0, 4.0, 250.0)
    for off in (-330.0, 330.0):
        f.mesh("stall_post", MESHES["post"], "darkmetal", 875.0, ly_c + off, 4.0,
               sx=0.9, sy=0.9, sz=2.78)
        f.mesh("stall_post", MESHES["post"], "darkmetal", 1205.0, ly_c + off, 4.0,
               sx=0.9, sy=0.9, sz=2.78)
    f.boxr("stall_plinth", "black", 900.0, 965.0, ly_c - 330.0, ly_c + 330.0, 4.0, 102.0)
    f.boxr("stall_counter", "stone", 855.0, 975.0, ly_c - 340.0, ly_c + 340.0, 102.0, 112.0)
    f.seg("stall_counter_nose", "stone", (855.0, ly_c - 340.0, 106.0), (855.0, ly_c + 340.0, 106.0), 5.0)
    f.mesh("stall_led", MESHES["led"], "ledwarm", 861.0, ly_c, 114.5, yaw=90.0, sx=6.6, shadow=False)
    f.seg("stall_footrail", "steel", (845.0, ly_c - 320.0, 18.0), (845.0, ly_c + 320.0, 18.0), 3.0)
    # Prize shelves on the back wall with wrapped prize boxes and balls.
    for z_top in (128.0, 184.0):
        f.boxr("stall_shelf", "white", 1180.0, 1230.0, ly_c - 310.0, ly_c + 310.0, z_top - 5.0, z_top)
        f.mesh("stall_shelf_led", MESHES["led"], "ledwarm", 1225.0, ly_c, z_top - 6.5,
               yaw=90.0, sx=6.2, shadow=False)
        for i, off in enumerate((-240.0, -120.0, 0.0, 120.0, 240.0)):
            if i % 2 == 0:
                f.boxc(f"prize_box_{accent}", accent, 1204.0, ly_c + off, z_top + 19.0, 36.0, 44.0, 38.0)
                f.boxc("prize_ribbon", "white", 1204.0, ly_c + off, z_top + 19.0, 40.0, 10.0, 42.0, shadow=False)
            else:
                f.ell(f"prize_ball_{accent}", accent, 1204.0, ly_c + off, z_top + 17.0,
                      18.0, 18.0, 17.0, shadow=False)
    # Counter props: ring stack and a bottle trio with necks.
    for i in range(3):
        f.cylv("ring_stack", "darkmetal", 930.0, ly_c - 180.0, 112.0 + i * 7.0, 119.0 + i * 7.0, 21.0)
    for off in (-60.0, 0.0, 60.0):
        f.mesh("bottle_glass", MESHES["bottle"], "bottleclear", 930.0, ly_c + 120.0 + off, 112.0)
    # Flat striped canopy with a front valance, on the corner posts.
    for i, off in enumerate((-300.0, -200.0, -100.0, 0.0, 100.0, 200.0, 300.0)):
        mk = accent if i % 2 == 0 else "white"
        f.boxr(f"stall_canopy_{mk}", mk, 840.0, 1270.0, ly_c + off - 47.0, ly_c + off + 47.0, 278.0, 286.0)
    f.boxr(f"stall_valance_{accent}", accent, 840.0, 852.0, ly_c - 350.0, ly_c + 350.0, 228.0, 278.0)
    # The sign hangs under the valance and the lanterns under its edge: both
    # were buried in the old valance box.
    f.mesh("stall_sign", MESHES["signpanel"], "black", 846.0, ly_c, 201.0,
           sx=4.0, sy=1.04, sz=1.54)
    for off in (-200.0, 200.0):
        f.seg("stall_sign_rod", "steel", (854.0, ly_c + off, 228.0), (858.0, ly_c + off, 278.0), 2.5, shadow=False)
    add_text(f, "stall", name, 832.0, ly_c, 201.0, 180.0, 34.0)
    for off in (-320.0, 320.0):
        f.seg("stall_lantern_cord", "black", (855.0, ly_c + off, 278.0), (855.0, ly_c + off, 222.0), 1.6, shadow=False)
        f.mesh("stall_lantern", MESHES["bulb"], "bulb", 855.0, ly_c + off, 216.0, s=1.1, shadow=False)
    bump("stalls")
    log(f"game stall {name}: centre ly {ly_c:.0f}, counter, prize shelves, striped canopy, sign")


def build_stalls(f):
    plans = (
        (-4000.0, "RING TOSS", "redawn"),
        (-3200.0, "DUCK POND", "teal"),
        (-2400.0, "BALLOON POP", "redawn"),
        (-1600.0, "TIN CAN ALLEY", "teal"),
        (1400.0, "HOOK A DUCK", "redawn"),
        (2200.0, "RING STACK", "teal"),
    )
    for (ly_c, name, accent) in plans:
        snap = f.b.snapshot()
        n_texts = len(TEXTS)
        cnt_before = dict(CNT)
        try:
            game_stall(f, ly_c, name, accent)
        except Exception:  # noqa: BLE001
            f.b.rollback(snap)
            del TEXTS[n_texts:]
            CNT.clear()
            CNT.update(cnt_before)
            log(f"stall {name}: builder failed, its pieces were dropped:\n" + traceback.format_exc()[-1200:])
            continue


def build_candy(f):
    """Candy kiosk facing the boardwalk (-lx) at the south end, with a glass
    display case of candy jars on the counter."""
    cy = 3850.0
    f.boxr("candy_floor", "stone", 850.0, 1450.0, cy - 350.0, cy + 350.0, 0.0, 4.0, shadow=False)
    f.boxr("candy_back", "pink", 1380.0, 1450.0, cy - 350.0, cy + 350.0, 4.0, 205.0)
    for z_top in (138.0, 178.0):
        f.boxr("candy_shelf", "white", 1330.0, 1380.0, cy - 310.0, cy + 310.0, z_top - 5.0, z_top)
        for i, off in enumerate(range(-260, 261, 52)):
            mk = ("pink", "white", "coral")[i % 3]
            key = ("jar_pink", "jar_white", "jar_coral")[i % 3]
            f.cylv(key, mk, 1355.0, cy + off, z_top, z_top + 24.0, 11.0)
            f.cylv(key, mk, 1355.0, cy + off, z_top + 24.0, z_top + 30.0, 12.0)
    f.boxr("candy_menu", "white", 1372.0, 1380.0, cy - 300.0, cy - 60.0, 118.0, 192.0, shadow=False)
    for i, zc in enumerate((168.0, 150.0, 132.0)):
        f.boxr("candy_menu_line", "black", 1368.0, 1372.0, cy - 275.0, cy - 85.0 - i * 30.0, zc - 3.0, zc + 3.0, shadow=False)
    f.boxr("candy_counter", "black", 900.0, 990.0, cy - 330.0, cy + 330.0, 4.0, 102.0)
    f.boxr("candy_top", "stone", 885.0, 1005.0, cy - 340.0, cy + 340.0, 102.0, 112.0)
    f.seg("candy_counter_nose", "stone", (885.0, cy - 340.0, 106.0), (885.0, cy + 340.0, 106.0), 5.0)
    f.seg("candy_footrail", "steel", (876.0, cy - 320.0, 18.0), (876.0, cy + 320.0, 18.0), 3.0)
    # Glass display case on the counter: front and top panes, jars inside on
    # the counter top, a mid shelf with more jars.
    f.mesh("case_front", MESHES["pane"], "poolglass", 904.0, cy, 142.0,
           yaw=90.0, sx=6.0, sz=0.6, shadow=False)
    for off in (-300.0, -150.0, 0.0, 150.0, 300.0):
        f.mesh("case_mullion", MESHES["mullion"], "steel", 904.0, cy + off, 142.0, sz=0.6)
    f.boxr("case_top", "litglass", 900.0, 985.0, cy - 300.0, cy + 300.0, 164.0, 172.0, shadow=False)
    f.mesh("case_led", MESHES["led"], "ledwarm", 925.0, cy, 160.0, yaw=90.0, sx=5.8, shadow=False)
    f.boxr("case_shelf", "white", 920.0, 980.0, cy - 290.0, cy + 290.0, 138.0, 143.0, shadow=False)
    for i, off in enumerate(range(-240, 241, 60)):
        mk = ("coral", "pink", "teal", "white")[i % 4]
        key = ("jar_coral", "jar_pink", "jar_teal", "jar_white")[i % 4]
        f.cylv(key, mk, 950.0, cy + off, 112.0, 136.0, 15.0)
        f.cylv(key, mk, 950.0, cy + off + 30.0, 143.0, 162.0, 12.0)
    for lx in (870.0, 1360.0):
        for off in (-320.0, 320.0):
            f.mesh("candy_post", MESHES["post"], "steel", lx, cy + off, 4.0,
                   sx=1.2, sy=1.2, sz=2.88)
    for i, off in enumerate((-300.0, -200.0, -100.0, 0.0, 100.0, 200.0, 300.0)):
        mk = "pink" if i % 2 == 0 else "canvas_white"
        key = "candy_roof_pink" if mk == "pink" else "candy_roof_white"
        f.boxr(key, mk, 830.0, 1470.0, cy + off - 47.0, cy + off + 47.0, 292.0, 300.0)
    f.boxr("candy_valance", "pink", 830.0, 842.0, cy - 350.0, cy + 350.0, 242.0, 292.0)
    f.mesh("candy_roof_led", MESHES["led"], "ledwarm", 1000.0, cy, 290.5, yaw=90.0, sx=6.6, shadow=False)
    f.mesh("candy_sign", MESHES["signpanel"], "black", 836.0, cy, 215.0,
           sx=4.0, sy=0.96, sz=1.54)
    for off in (-180.0, 180.0):
        f.seg("candy_sign_rod", "steel", (844.0, cy + off, 242.0), (850.0, cy + off, 292.0), 2.5, shadow=False)
    add_text(f, "candy_sign", "SUGAR TWIST", 822.0, cy, 215.0, 180.0, 38.0)
    bump("candy_kiosks")
    log("candy kiosk SUGAR TWIST: glass display case with candy jars, back-bar shelves, striped canopy, sign")


# ------------------------------------------------------------------ entry arch and ticket booth
def build_entry(f):
    # Arch across the boardwalk at the strip's south end, over the rail gap.
    for lx in (80.0, 570.0):
        f.mesh("arch_base", MESHES["lamp_base"], "lamp_pole", lx, 4745.0, 0.0, s=0.45)
        f.mesh("arch_post", MESHES["post"], "white", lx, 4745.0, 6.0,
               sx=2.0, sy=2.0, sz=3.94)
    f.mesh("arch_beam", MESHES["signpanel"], "coral", 325.0, 4724.0, 430.0,
           yaw=90.0, sx=14.0, sy=1.06, sz=1.71)
    f.mesh("arch_led", MESHES["led"], "glowwhite", 325.0, 4710.0, 396.0,
           yaw=90.0, sx=4.6, shadow=False)
    f.mesh("arch_panel", MESHES["signpanel"], "black", 325.0, 4746.0, 365.0,
           yaw=90.0, sx=3.0, sy=0.94, sz=2.0)
    f.mesh("arch_panel", MESHES["signpanel"], "black", 325.0, 4694.0, 365.0,
           yaw=90.0, sx=3.0, sy=0.94, sz=2.0)
    add_text(f, "arch_north", "EAST BEACH RIDES", 325.0, 4684.0, 365.0, -90.0, 44.0)
    add_text(f, "arch_south", "EAST BEACH RIDES", 325.0, 4756.0, 365.0, 90.0, 44.0)
    for lx in (180.0, 330.0, 480.0):
        # Hanging under the beam in the gap between the two face panels (the
        # old bulbs floated 6 cm above the beam's top).
        f.mesh("arch_bulb", MESHES["bulb"], "bulb", lx, 4724.0, 390.0, s=1.3, shadow=False)
    # Ticket booth on the boardwalk at the entry, windows to the walkway.
    bx, by = 650.0, 4550.0
    f.boxr("ticket_body", "white", bx - 130.0, bx + 130.0, by - 180.0, by + 180.0, 0.0, 240.0)
    f.boxr("ticket_roof", "coral", bx - 160.0, bx + 160.0, by - 210.0, by + 210.0, 240.0, 256.0)
    # Real panes in mullion frames on the west and south windows, lit inside.
    f.mesh("ticket_glass", MESHES["pane"], "poolglass", bx - 131.0, by, 165.0,
           yaw=90.0, sx=2.4, sz=0.9, shadow=False)
    for off in (-120.0, -40.0, 40.0, 120.0):
        f.mesh("ticket_mullion", MESHES["mullion"], "steel", bx - 131.0, by + off, 165.0, sz=0.9)
    f.mesh("ticket_glass", MESHES["pane"], "poolglass", bx, by - 181.0, 165.0,
           sx=2.4, sz=0.9, shadow=False)
    for off in (-120.0, -40.0, 40.0, 120.0):
        f.mesh("ticket_mullion", MESHES["mullion"], "steel", bx + off, by - 181.0, 165.0, sz=0.9)
    f.mesh("ticket_glow", MESHES["led"], "ledwarm", bx, by - 120.0, 205.0, sx=2.2, shadow=False)
    f.mesh("ticket_sign", MESHES["signpanel"], "black", bx - 148.0, by, 214.0,
           sx=3.0, sy=0.6, sz=1.49)
    add_text(f, "ticket_sign", "TICKETS", bx - 160.0, by, 214.0, 180.0, 40.0)
    bump("entry_arches")
    bump("ticket_booths")
    log("entry: arch EAST BEACH RIDES over the boardwalk gap at the south end, ticket booth beside it")


# ------------------------------------------------------------------ one strip
def build_strip(bt, cand, deck, glo):
    kind, ox, oy, yaw, label = cand
    f = Frame(bt, ox, oy, deck, yaw)
    build_deck(f, glo, kind)
    build_railings_lamps(f)
    build_coaster(f)
    build_swing(f)
    build_drop(f)
    build_stalls(f)
    build_candy(f)
    build_entry(f)
    build_furniture(f)
    add_light(f, "coaster_station", 2200.0, -2600.0, 380.0, 70.0, 1200.0)
    add_light(f, "swing_centre", SWING_C[0], SWING_C[1], 1500.0, 80.0, 1600.0)
    add_light(f, "drop_mid", DROP_C[0], DROP_C[1], 1400.0, 70.0, 1400.0)
    add_light(f, "candy", 1150.0, 3850.0, 250.0, 55.0, 1000.0)
    add_light(f, "entry", 325.0, 4500.0, 320.0, 60.0, 1100.0)
    add_light(f, "midway_north", 800.0, -4000.0, 260.0, 50.0, 1100.0)
    add_light(f, "midway_mid", 800.0, 0.0, 260.0, 50.0, 1100.0)
    add_light(f, "midway_south", 800.0, 3000.0, 260.0, 50.0, 1100.0)
    bump("strips_queued")
    log(f"strip queued at {label}: origin ({ox:.0f}, {oy:.0f}) yaw {yaw:.0f}, "
        f"deck top traced {deck:.1f}, lowest ground {glo:.1f}")


# ------------------------------------------------------------------ spawn texts and lights
def spawn_texts():
    text_mat = None
    if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
        text_mat = unreal.load_asset(TEXT_MAT)
    else:
        log(f"text material {TEXT_MAT} missing: signs use the default text material")
    n = 0
    for (label, text, x, y, z, yaw, size) in TEXTS:
        try:
            a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(float(x), float(y), float(z)),
                                           unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)))
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Signs")
            c = a.text_render
            try:
                c.set_editor_property("text", text)
            except Exception:  # noqa: BLE001
                c.set_text(text)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", unreal.Color(r=255, g=238, b=210, a=255))
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as ex:  # noqa: BLE001
                log(f"text {label}: alignment not set ({ex})")
            if text_mat is not None:
                c.set_editor_property("text_material", text_mat)
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            n += 1
        except Exception as ex:  # noqa: BLE001
            log(f"text {label} not made: {ex}")
    log(f"texts: {n} lit invented-name signs")


def spawn_lights():
    n = 0
    for (label, x, y, z, cd, radius, color) in LIGHTS:
        try:
            lamp = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(float(x), float(y), float(z)))
            lamp.set_actor_label(P + label)
            lamp.set_folder_path(FOLDER + "/Lights")
            c = lamp.point_light_component
            try:
                c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            except Exception:  # noqa: BLE001
                pass
            c.set_editor_property("intensity", float(cd))
            c.set_editor_property("attenuation_radius", float(radius))
            c.set_editor_property("light_color",
                                  unreal.Color(r=int(color[0]), g=int(color[1]), b=int(color[2]), a=255))
            c.set_editor_property("cast_shadows", False)
            n += 1
        except Exception as ex:  # noqa: BLE001
            log(f"light {label} failed: {ex}")
    log(f"lights: {n} warm point lights (no shadows)")


# ------------------------------------------------------------------ run
def run():
    global CLEAR, HOUSE_PTS
    log("par_boardwalk_rides: start (prefix %s, folder %s)" % (P, FOLDER))
    log("pass 695: real kit meshes for lamps, bulbs, planters, cafe furniture, glass panes, "
        "mullions, LEDs, signs, canopy and posts; stall/candy/ticket signs and stall lanterns "
        "moved under their valances; arch bulbs moved under the beam; new assets in " + GAME)

    # Verify every reused asset exists before touching the level, so a missing
    # mesh or material leaves a previous build of this job intact (RULES.md 8).
    missing = []
    for key, path in REUSED.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path) or unreal.load_asset(path) is None:
            missing.append(f"{key}: {path}")
    for path, what in ((PALM, "palm mesh"), (SHRUB, "shrub mesh"), (BENCH_SEAT, "bench seat mesh"),
                       (BENCH_BACK, "bench back mesh"), (BENCH_BAR, "bench bar mesh"),
                       (CUBE, "cube"), (CYL, "cylinder"), (SPHERE, "sphere"), (CONE, "cone")):
        if not unreal.EditorAssetLibrary.does_asset_exist(path) or unreal.load_asset(path) is None:
            missing.append(f"{what}: {path}")
    for key, path in MESHES.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path) or unreal.load_asset(path) is None:
            missing.append(f"kit mesh {key}: {path}")
    if missing:
        raise RuntimeError("missing assets on main (RULES.md checklist 8): " + ", ".join(missing))

    # Idempotent cleanup: only this job's own prefix is ever destroyed.
    prior = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        eas.destroy_actor(a)
    log(f"destroyed {len(prior)} old {P}* actors (only {P}* actors are ever destroyed; nothing is hidden)")

    build_materials()

    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    HOUSE_PTS = collect_house_pts()
    log(f"coast house instance points in level: {len(HOUSE_PTS)}")

    candidates = list(PAD_CANDIDATES) + far_candidates()
    log(f"site candidates: {len(PAD_CANDIDATES)} east-pad waterfront + "
        f"{len(candidates) - len(PAD_CANDIDATES)} far-coast crossings, tried in order")

    bt = Batch()
    built_label = None
    tried = 0
    for cand in candidates:
        tried += 1
        res = check_candidate(cand)
        if not res[0]:
            bump("candidates_rejected")
            log(f"site candidate {cand[4]}: refused, {res[1]}; next")
            continue
        deck, glo, ghi = res[1], res[2], res[3]
        snap = bt.snapshot()
        n_texts, n_lights = len(TEXTS), len(LIGHTS)
        cnt_before = dict(CNT)
        try:
            build_strip(bt, cand, deck, glo)
        except Exception:  # noqa: BLE001
            bt.rollback(snap)
            del TEXTS[n_texts:]
            del LIGHTS[n_lights:]
            CNT.clear()
            CNT.update(cnt_before)
            bump("strips_failed")
            log(f"strip at {cand[4]}: builder failed, its pieces were dropped:\n"
                + traceback.format_exc()[-1200:])
            continue
        claim_strip(cand, deck)
        built_label = cand[4]
        bump("strips_built")
        log(f"strip built at {cand[4]}: origin ({cand[1]:.0f}, {cand[2]:.0f}) yaw {cand[3]:.0f}, "
            f"deck top {deck:.1f}, traced ground {glo:.1f}..{ghi:.1f}")
        break

    actors, instances = bt.flush()
    bump("ism_actors", actors)
    bump("instances", instances)
    spawn_texts()
    spawn_lights()
    if built_label is None:
        log("ERROR: no ride strip built - every candidate site was refused (see skip lines above); "
            f"tried {tried} candidates, {CLEAR.skipped} is_clear refusals during the search")
    log(f"par_boardwalk_rides: done: {'built at ' + built_label if built_label else 'nothing built'} "
        f"({tried} candidates tried), {actors} ISM actors, {instances} instances, "
        f"{len(TEXTS)} signs, {len(LIGHTS)} lights, {CLEAR.skipped} is_clear refusals")
    log(f"counts: {dict(sorted(CNT.items()))}")
    log("nothing hidden, nothing moved, nothing removed except pbrdx_* actors from the previous run; "
        "nothing saved")
    return built_label is not None


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
    try:
        unreal.log("PBRDX FAILED\n" + traceback.format_exc()[-2500:])
    except Exception:  # noqa: BLE001
        pass
    raise
finally:
    if LOG_PATH:
        try:
            with open(LOG_PATH, "w", encoding="utf-8") as _f:
                _f.write("\n".join(L) + "\n")
        except Exception:  # noqa: BLE001
            pass
