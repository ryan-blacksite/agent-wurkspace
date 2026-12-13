"""407. par_tide_pools (label prefix ptpx_, folder City/Paradise/TidePools).

Ryan (Dec 13, beaches/paradise), word for word: "Get some nice beaches with all kinds of
nice beach side pools with bars in the pools and seating area's and gazebos and cabanas
and that nice shit on the beaches." Ryan (Dec 13, utopia rule), word for word: "We need
to remember this needs to be utopia. Tons of places to hang out like clubs, bars, pubs,
lounges rooftop views (like Athens!). Dubai + Vegas + Miami + bougie Chicago + Rodeo
drive + Hawaii paradise ... all loaded with places to hang out and enjoy the ambiance of
that place while talking to others. This is a virtual world!"

SWARM.md table row 407, word for word:
    "Tide pool walks on the rocky stretches of coast: low boardwalks and stepping stones
    over the pools, rails, a small cafe deck | ptpx_ | City/Paradise/TidePools | | open"

Governing section "Island evenings (406-415, Dec 13): add-only", word for word in
substance: still Ryan's utopia rule, in new places only; additions only, own prefix and
folder, city_clear.Clearance before every piece, stand on clear.ground(x, y), and where
that finds nothing usable skip the spot and log it; invented names, no people, no real
brands, no browns on furniture; never build on Ryan's tower or inside another job's
footprint, skip and log instead; 407 stays off the River Walk keep-out (rw_keepout.py),
the shipping lanes, the port piers and the marina berths, and never cuts a beach built
by 318-323 or a pier from 392. Every RULES.md pass holds (bug pass, cleanup pass,
photoreal bar, cross-check by another AI family).

Photoreal pass (job 539, edits this script in place, same ptpx_ prefix and folder; every
placement kept unless listed here): the pool rims are the real lumpy SM_Terrx_Rock meshes
(instead of angular flat-coloured boxes), the stepping stones are real SM_Wallx_Stone
slabs, the lamps are the Bay's real SM_LampX_* cast parts (base plate, foot flare,
tapered pole, collar, cap) under a glass globe with a warm core, the rails and pergola
posts are the real 100 cm chamfered SM_ParkX_Bar, the stools are the real SM_f9_stool_back
kit stools, the cafe tables stand on real steel bar pedestals, the back-bar and counter
bottles/glasses are the CEO kit bottle and glass meshes, the corner beds are the real
100 cm SM_Prom_Planter stone planters, and the cafe back bar gains thin glass shelves and
a warm lit glass transom. Every flat-colour material this job used to make is replaced by
an existing textured material from main (bay rock, bay stone, concrete, shop and
warm glass), so no new material is made; the cafe floor is 100 cm paving tiles with 1 cm
joints over a dark base. Moves (all logged at the call):
- STARFISH COVE moves 160 cm north (pool centre ly -600 -> -440): its south rim rocks
  stood over the cafe floor and threshold.
- the shore rail is now cut into free segments round the pools: at lx 620 it ran
  straight through every pool ring.
- the pool name plates move from lz 120 to lz 160 on two short steel mount rods: the old
  plate ran through the rail's top rail, and the walk rails now stand on the plank top
  (their top rail moved from lz 112 to 127).
- the two cafe corner lamps move from lx 560 to lx 580: their globes and caps hit the
  pergola roof edge.
- the second cafe corner bed moves 20 cm west (420..540 -> 400..520): the pergola post
  stood inside it.
- the entry point light moves 1 m south of the sign panel (it sat inside the panel box).
No browns, no people, invented names unchanged.

What it builds and where (runtime-checked, nothing guessed in advance): one tide pool
walk on the rocky west-bank shore of the bay (the riprap/seawall edge at x 6500 from
tower_city_bay.py / out_seawall.py, riprap toe on y -9000..-6200). The walk sits on the
land-side boardwalk deck (x 5700..6420, deck top about z -3699 traced at run time), so
it never floats over bay water and never touches the seawall, the coping, the bay rail
or the water: a low grey-composite boardwalk, four rock-rimmed tide pools with open
water basins, stepping stones across each pool, rails along the walk and the shore
edge, a small cafe deck (SALTSPRAY) with a counter, stools, tables, a pergola and
string lights at the south end, an entry sign, globe lamps, shrubs in the rocks and
corner beds, and warm shadowless lights. Local frame: origin at (5700, cy) on the
traced deck, +lx east toward the water, +ly north along the shore, lz up from the deck
top. The centre cy is found at run time: candidates along the west deck, each fully
checked (root ground traced flat at deck height, rw_keepout sampled over the footprint,
hard exclusion of the two bay piers, runtime exclusion of the beach-club trays of jobs
271/318 whose thin sand sits under city_clear's surface threshold, and city_clear boxes
for the whole site and every group, with an inset margin-50 copy wherever a true box
runs near the coarse bay-water plan rectangle) before anything is queued; the first
candidate that passes every check wins and is claimed, the rest are logged and skipped.
If no candidate passes, nothing is built. Nothing here stands over open water, so the
Clearance runs with allow_water=False.

Pieces (all inside the checked site box):
  - boardwalk: grey composite planks (2 cm gaps, tops 9 cm over a dark base slab)
    with a steel edge fascia, lx 0..240, ly -700..+1500 (the cafe floor carries the
    walk at the south end).
  - four tide pools (STARFISH COVE, HERMIT REEF, ANEMONE GROTTO, PERIWINKLE POOL):
    a ring of 12 real rock boulders (varied size/height/turn, deterministic seed), an
    open basin inside (stone floor, dark wet band, open water slab below the rim,
    never water hidden in a solid deck), three stepping-stone slabs across the water,
    shell accents on the middle stone, shrubs tucked in the rocks, and a name plate
    above the walk rail facing the walk.
  - rails: real chamfered bar posts with top and mid rails along both walk edges and
    the free stretches of the shore edge.
  - cafe deck SALTSPRAY (lx 0..600, ly -1500..-700): paving-tiled floor with a flush
    threshold, east counter with a stone top, footrail and real stools, west back bar with
    glass shelves of bottles, a menu board, a slatted pergola with an LED strip, two
    tables with stools, two string-light wires with bulbs, corner shrub beds, and a
    lit name sign hung under the north beam.
  - entry sign at the north end (posts, panel, LED strip, TIDE POOLS both faces).
  - dressing: five globe lamps and five warm shadowless point lights.
Invented names only, no people, no real brands, no browns (grey composite deck, white,
steel, dark metal, teal canvas, stone greys). Instanced: one ISM actor per part.
No new materials: every material is an existing asset from main, and every reused
mesh/material path was verified under unreal/Content/ on this branch, and is re-checked
at run time before any of this job's own old actors are destroyed, so a missing asset
leaves the old build intact. Safety: the ONLY actors ever destroyed are ptpx_* from a
previous run of this script; nothing existing is moved, hidden, re-materialled or
deleted, and nothing is hidden.

Run in the live editor (PC session only):
    py "Scripts/par_tide_pools.py"
Log: par_tide_pools.txt next to this script. Never saves. Safe to re-run.
Units are centimetres, z is up. Bay water z -3750, west deck top about z -3699 (traced).
Model: Muse Spark 1.3 (job 407 original), SubQ Savant 1.4 Free (job 539 photoreal pass)
"""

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

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary

P = "ptpx_"
FOLDER = "City/Paradise/TidePools"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt" if "__file__" in globals() else None

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# Site frame: lx east toward the water (world x 5700..6420), ly north along the shore.
X0 = 5700.0
X1 = 6420.0
HALF_LEN = 1500.0            # site runs cy-1500..cy+1500 (30 m of rocky shore)
DECK_G_HI = (-3715.0, -3685.0)
WALK_LX0, WALK_LX1 = 0.0, 240.0
WALK_LY0, WALK_LY1 = -700.0, 1500.0
CAFE_LX0, CAFE_LX1 = 0.0, 600.0
CAFE_LY0, CAFE_LY1 = -1500.0, -700.0
SHORE_RAIL_LX = 620.0

# Reused materials (every path verified under unreal/Content/ on this branch).
REUSED = {
    "white": "/Game/City/Plazas/M_PLZ_White",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "darkmetal": "/Game/City/Furniture/M_Furn_DarkMetal",
    "black": "/Game/Materials/Exterior/M_Ext_Black",
    "stone": "/Game/Bay/MI_Bay_StoneWhite",
    "stonedark": "/Game/City/Plazas/M_PLZ_StoneDark",
    "rock": "/Game/Bay/MI_Bay_Rock",
    "composite": "/Game/City/Plazas/M_PLZ_Concrete",
    "shopglass": "/Game/City/Storefronts/M_SF_Glass",
    "warmglass": "/Game/City/Shops/M_SHOP_WarmGlass",
    "teal": "/Game/City/StreetLife/M_Lifex_AwningTeal",
    "glowwarm": "/Game/City/Signage/M_SGN_GlowWarm",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "gelwhite": "/Game/Bay/BoatsDetail/M_Boatd_GelWhite",
    "water": "/Game/City/Plazas/M_PLZ_Water",
}

# Real kit meshes for the photoreal pass (every path checked under unreal/Content/ on
# this branch, and re-checked at run time before anything is destroyed).
ROCKS = ("/Game/Bay/TerrainDetail/SM_Terrx_Rock1", "/Game/Bay/TerrainDetail/SM_Terrx_Rock2")
STONES = tuple("/Game/Bay/SeawallDetail/SM_Wallx_Stone%d" % i for i in range(6))
BAR = "/Game/Bay/ParkDetail/SM_ParkX_Bar"                  # 100 cm chamfered steel bar, centred
STOOL = "/Game/FurnitureHQ/bsl_floor9/SM_f9_stool_back"    # faces +x at yaw 0, pivot at the floor
SQUARE_PLANTER = "/Game/Bay/PromenadeDetail/SM_Prom_Planter"   # 100 cm stone planter, centred
LAMP = {
    "base": "/Game/Bay/LampsDetail/SM_LampX_Base",       # anchor plate, 16 tall
    "foot": "/Game/Bay/LampsDetail/SM_LampX_Foot",       # cast flare, 34 tall
    "pole": "/Game/Bay/LampsDetail/SM_LampX_Pole",       # tapered, 800 tall at scale 1
    "collar": "/Game/Bay/LampsDetail/SM_LampX_Collar",   # 22 tall
    "cap": "/Game/Bay/LampsDetail/SM_LampX_Cap",         # 6.8 tall
}
BOTTLES = {
    "bottle_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_wine",
    "bottle_gin": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_gin",
    "bottle_champagne": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_champagne",
}
GLASSES = {
    "glass_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_glass_wine",
    "glass_rocks": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_glass_rocks",
}
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
MESHES = tuple(ROCKS) + STONES + (BAR, STOOL, SQUARE_PLANTER, SHRUB) \
    + tuple(LAMP.values()) + tuple(BOTTLES.values()) + tuple(GLASSES.values())

# (full name, plate name, pool-centre lx, pool-centre ly, radius)
POOLS = (
    # STARFISH moved 160 cm north (was ly -600): its south rim rocks stood over the cafe floor.
    ("STARFISH COVE", "STARFISH", 500.0, -440.0, 165.0),
    ("HERMIT REEF", "HERMIT", 500.0, -50.0, 175.0),
    ("ANEMONE GROTTO", "ANEMONE", 500.0, 500.0, 170.0),
    ("PERIWINKLE POOL", "PERIWINKLE", 500.0, 1050.0, 160.0),
)

L = []
CNT = {}
TEXTS = []                  # (label, text, x, y, z, yaw, size)
LIGHTS = []                 # (label, x, y, z, candela, radius, (r, g, b))
MAT = {}
CLEAR = None


def log(msg):
    L.append(str(msg))
    print("[ptpx] " + str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


# ------------------------------------------------------------------ instancing
_sds = [None]
_flagged = set()


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError("mesh for %s did not load" % label)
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
        if m_ is None:
            continue
        base = m_.get_base_material()
        if base is None or base.get_path_name() in _flagged:
            continue
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as ex:  # noqa: BLE001
            log("note: ISM usage not flagged on %s: %s" % (base.get_name(), ex))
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
            raise ValueError("ptpx part %s mixes meshes" % key)
        if e[1] is not mat:
            raise ValueError("ptpx part %s mixes materials" % key)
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
            log("actor %s%s: %d instances" % (P, key, len(ts)))
        self.q = {}
        return actors, instances


class Frame:
    """Local frame: lx east toward the water, ly north along the shore, lz up from deck top."""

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

    def mesh(self, key, mesh, mat_key, lx, ly, lz, yaw=0.0, pitch=0.0, roll=0.0,
             sx=1.0, sy=None, sz=None, shadow=True):
        """One instance of a real kit mesh at a local point; its own pivot applies.
        mat_key None keeps the mesh's own materials."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.001:
            bump("degenerate_skipped")
            return
        x, y = self.pt(lx, ly)
        self.b.add(key, mesh, MAT[mat_key] if mat_key else None,
                   xform(x, y, self.oz + lz, yaw=self.yaw + yaw, pitch=pitch, roll=roll,
                         sx=sx, sy=sy, sz=sz), shadow)

    def seg(self, key, mat_key, p0, p1, r, shadow=True):
        """A round bar between local points p0 and p1 (negative pitch leans +z toward the yaw)."""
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


def add_text(f, label, text, lx, ly, lz, yaw, size):
    x, y = f.pt(lx, ly)
    TEXTS.append(("%02d_%s" % (len(TEXTS), label), text, x, y, f.oz + lz, f.yaw + yaw, size))
    bump("signs")


def add_light(f, label, lx, ly, lz, cd, radius, color=(255, 205, 150)):
    x, y = f.pt(lx, ly)
    LIGHTS.append((label, x, y, f.oz + lz, cd, radius, color))
    bump("lights")


# ------------------------------------------------------------------ materials
def build_materials():
    """Every material is an existing textured asset from main: the photoreal pass makes
    none (the old flat constant-colour materials read as blocks up close)."""
    for key, path in REUSED.items():
        MAT[key] = unreal.load_asset(path)
        bump("materials_reused")
    log("materials: %d reused from main, none made" % CNT.get("materials_reused", 0))


# ------------------------------------------------------------------ site search
# Hard exclusion rectangles (x0, x1, y0, y1): the two bay piers (tower_city_bay.py,
# same rects par_boardwalk.py refuses, expanded 100 cm past the built piece).
EXCL_RECTS = [
    ("bay pier 1 deck", 6200.0, 11000.0, 1100.0, 2300.0),
    ("bay pier 2 deck", 6200.0, 10300.0, -4900.0, -3700.0),
]

# Candidate centres sit in the three gaps between/around the piers so no group box
# can touch a pier rect: south of pier 2, between the piers, north of pier 1.
CANDIDATE_BASES = (-7400.0, -6800.0, -2000.0, -1400.0, -800.0, 4200.0, 4600.0)
CANDIDATE_OFFSETS = (0.0, 300.0, -300.0, 700.0, -700.0)

BEACH_BOUNDS = []  # (x0, x1, y0, y1, label): other jobs' beach trays, found at run time


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def collect_beach_trays():
    """World boxes of the beach-club trays of jobs 271/318 (hbcx_*, bchbx_*), expanded
    60 cm: their thin sand trays sit under city_clear's 40 cm surface threshold, so they
    would not block on their own (the beach_bayfront recipe notes this)."""
    del BEACH_BOUNDS[:]
    try:
        actors = eas.get_all_level_actors()
    except Exception as ex:  # noqa: BLE001
        log("beach trays: could not list level actors (%s); continuing without them" % ex)
        return
    for a in actors:
        try:
            label = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if not (label.startswith("hbcx_") or label.startswith("bchbx_")):
            continue
        try:
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
        except Exception:  # noqa: BLE001
            continue
        for c in comps:
            try:
                if not c.is_visible():
                    continue
                o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
            except Exception:  # noqa: BLE001
                continue
            BEACH_BOUNDS.append((o.x - e.x - 60.0, o.x + e.x + 60.0,
                                 o.y - e.y - 60.0, o.y + e.y + 60.0, label))
    log("beach trays: %d hbcx_/bchbx_ boxes collected as hard exclusions" % len(BEACH_BOUNDS))


def footprint_points(cy):
    """Sample points over the walk, pools and cafe (keep-out test); lx 760 covers
    the east overhang of the pool boulders past X1."""
    pts = []
    for ly in (-1500.0, -1000.0, -500.0, 0.0, 500.0, 1000.0, 1500.0):
        for lx in (60.0, 330.0, 600.0, 760.0):
            pts.append((X0 + lx, cy + ly))
    return pts


def check_candidate(cy):
    """(True, deck_top) when a walk centred at cy fits, else (False, reason)."""
    if cy - HALF_LEN < -9900.0 or cy + HALF_LEN > 6500.0:
        return False, "walk runs off the west deck"
    # Root ground: flat, dry boardwalk deck at the traced height (never a guessed z).
    samples = [(X0 + 60.0, cy), (X1 - 60.0, cy),
               (X0 + 60.0, cy - 1400.0), (X0 + 60.0, cy + 1400.0),
               (X1 - 60.0, cy - 1400.0), (X1 - 60.0, cy + 1400.0)]
    zs = []
    for (x, y) in samples:
        z = CLEAR.ground(x, y, -3400.0)  # trace from just above the deck, never from the sky
        if z is None:
            return False, "no ground traced at (%.0f, %.0f)" % (x, y)
        zs.append(z)
    glo, ghi = min(zs), max(zs)
    if ghi - glo > 6.0 or not (DECK_G_HI[0] <= ghi <= DECK_G_HI[1]):
        return False, "root ground %.1f..%.1f is not the flat boardwalk deck" % (glo, ghi)
    top = ghi
    # River Walk keep-out over the whole footprint.
    for (x, y) in footprint_points(cy):
        why = RWK.rw_keepout_why(x, y)
        if why:
            return False, "inside the River Walk keep-out (%s) at (%.0f, %.0f)" % ("+".join(why), x, y)
    # Hard exclusions: the two bay piers and the other beach jobs' trays.
    site_rect = (X0, X1, cy - HALF_LEN, cy + HALF_LEN)
    for (name, x0, x1, y0, y1) in EXCL_RECTS:
        if rects_overlap(site_rect, (x0, x1, y0, y1)):
            # The walk box (x 5700..5940) never reaches the piers (x0 6200); only an
            # east group (a pool, the cafe or the shore rail) can trigger this.
            return False, "footprint touches %s" % name
    for (x0, x1, y0, y1, label) in BEACH_BOUNDS:
        if rects_overlap(site_rect, (x0, x1, y0, y1)):
            return False, "footprint touches beach tray %s" % label
    # city_clear boxes: the whole site at margin 50, then every group on its own.
    # Pool boxes run near the coarse bay-water plan rectangle, so each pool is also
    # checked as an inset copy at margin 50 (the par_boardwalk edge-on recipe).
    if not CLEAR.is_clear(X0, X1, cy - HALF_LEN, cy + HALF_LEN, top - 100.0, top + 650.0,
                          margin=50.0, what="candidate y %.0f site footprint" % cy):
        return False, "site footprint blocked (see skip line above)"
    for (name, _plate, plx, ply, r) in POOLS:
        if not CLEAR.is_clear(X0 + plx - r - 120.0, X0 + plx + r + 120.0,
                              cy + ply - r - 120.0, cy + ply + r + 120.0,
                              top - 100.0, top + 200.0, margin=0.0,
                              what="candidate y %.0f %s" % (cy, name.lower())):
            return False, "pool %s blocked (see skip line above)" % name.lower()
        if not CLEAR.is_clear(X0 + plx - r - 60.0, X0 + plx + r + 60.0,
                              cy + ply - r - 60.0, cy + ply + r + 60.0,
                              top - 100.0, top + 200.0, margin=50.0,
                              what="candidate y %.0f %s near-miss" % (cy, name.lower())):
            return False, "pool %s near-miss blocked (see skip line above)" % name.lower()
    for (name, x0, x1, y0, y1) in [("cafe", X0 + CAFE_LX0, X0 + CAFE_LX1,
                                    cy + CAFE_LY0, cy + CAFE_LY1),
                                   ("walk", X0 + WALK_LX0, X0 + WALK_LX1,
                                    cy + WALK_LY0, cy + WALK_LY1)]:
        if not CLEAR.is_clear(x0, x1, y0, y1, top - 100.0, top + 500.0, margin=50.0,
                              what="candidate y %.0f %s" % (cy, name)):
            return False, "%s blocked (see skip line above)" % name
    return True, top


def find_site():
    """The first candidate centre along the west deck that passes every check, or None."""
    seen = set()
    tried = 0
    for base in CANDIDATE_BASES:
        for off in CANDIDATE_OFFSETS:
            cy = base + off
            if cy in seen or not (-9000.0 <= cy <= 6000.0):
                continue
            seen.add(cy)
            tried += 1
            ok, info = check_candidate(cy)
            if ok:
                log("site: walk centre y %.0f (base %.0f offset %+.0f), strip x %.0f..%.0f, "
                    "traced deck top %.2f" % (cy, base, off, X0, X1, info))
                bump("candidates_tried", tried)
                return cy, info
            bump("candidates_rejected")
            log("site candidate y %.0f: refused, %s; next" % (cy, info))
    bump("candidates_tried", tried)
    return None


# ------------------------------------------------------------------ boardwalk
def plank_field(f, lx0, lx1, ly0, ly1, seg_len, ztop):
    """Deck planks (tops at ztop) with 2 cm gaps over the dark base, butt-jointed every seg_len."""
    span = ly1 - ly0
    n = max(1, int(round(span / 30.0)))
    step = span / n
    width = step - 2.0
    segs = []
    x = lx0
    while x < lx1 - 1.0:
        segs.append((x, min(lx1, x + seg_len)))
        x += seg_len
    for (sx0, sx1) in segs:
        for i in range(n):
            y0 = ly0 + i * step + 1.0
            f.boxr("plank", "composite",
                   sx0 + 1.0, sx1 - 1.0, y0, y0 + width, ztop - 9.0, ztop, shadow=False)
            bump("planks")


def build_boardwalk(f):
    # A low platform on the deck paving (base slab 0..6, plank tops at 15): nothing
    # below the deck top is visible, and no new top is coplanar with the paving.
    # Fascia bands cover the base edges so fascia faces are single surfaces.
    f.boxr("base", "darkmetal", WALK_LX0, WALK_LX1, WALK_LY0, WALK_LY1, 0.0, 6.0, shadow=False)
    plank_field(f, WALK_LX0 + 8.0, WALK_LX1 - 8.0, WALK_LY0 + 8.0, WALK_LY1 - 8.0, 800.0, 15.0)
    for (lx0, lx1, ly0, ly1) in (
            (WALK_LX0, WALK_LX0 + 8.0, WALK_LY0, WALK_LY1),
            (WALK_LX1 - 8.0, WALK_LX1, WALK_LY0, WALK_LY1),
            (WALK_LX0, WALK_LX1, WALK_LY0, WALK_LY0 + 8.0),
            (WALK_LX0, WALK_LX1, WALK_LY1 - 8.0, WALK_LY1)):
        f.boxr("fascia", "darkmetal", lx0, lx1, ly0, ly1, 0.0, 15.0)
    log("boardwalk: lx %.0f..%.0f, ly %.0f..%.0f, plank top lz 15 on a 6 cm base" %
        (WALK_LX0, WALK_LX1, WALK_LY0, WALK_LY1))


def paving_field(f, lx0, lx1, ly0, ly1, tile, ztop, zbase):
    """Square paving tiles (tops at ztop, 1 cm joints down to the dark base at zbase)."""
    nx = max(1, int(round((lx1 - lx0) / tile)))
    ny = max(1, int(round((ly1 - ly0) / tile)))
    tw, th = (lx1 - lx0) / nx, (ly1 - ly0) / ny
    for i in range(nx):
        for j in range(ny):
            x0 = lx0 + i * tw + 0.5
            y0 = ly0 + j * th + 0.5
            f.boxr("paving", "stone", x0, x0 + tw - 1.0, y0, y0 + th - 1.0,
                   zbase, ztop, shadow=False)
            bump("paving tiles")


# ------------------------------------------------------------------ rails and lamps
def rail_y(f, ly0, ly1, lx, z0=0.0):
    """A post-and-rail run along ly at lx: real chamfered SM_ParkX_Bar posts (105 cm)
    with top and mid bars, standing on z0 (plank top for the walk rails, deck for the shore)."""
    n = max(1, int(round((ly1 - ly0) / 180.0)))
    for i in range(n + 1):
        f.mesh("rail_post", BAR, "steel", lx, ly0 + (ly1 - ly0) * i / n, z0 + 52.5,
               sx=0.045, sy=0.045, sz=1.05)
    mid, span = (ly0 + ly1) / 2.0, (ly1 - ly0) / 100.0
    f.mesh("rail_top", BAR, "steel", lx, mid, z0 + 108.5, sx=0.035, sy=span, sz=0.035)
    f.mesh("rail_mid", BAR, "steel", lx, mid, z0 + 58.0, sx=0.030, sy=span, sz=0.030)
    bump("rail_posts", n + 1)


def free_ranges(lo, hi, cuts, min_len=120.0):
    """Usable ranges in lo..hi with every cut removed (short leftovers dropped)."""
    segs = [(lo, hi)]
    for c0, c1 in sorted(cuts):
        nxt = []
        for s0, s1 in segs:
            if c1 <= s0 or c0 >= s1:
                nxt.append((s0, s1))
                continue
            if c0 > s0:
                nxt.append((s0, c0))
            if c1 < s1:
                nxt.append((c1, s1))
        segs = nxt
    return [(s0, s1) for s0, s1 in segs if s1 - s0 >= min_len]


def build_railings(f):
    rail_y(f, WALK_LY0, WALK_LY1, WALK_LX0 + 15.0, z0=15.0)
    rail_y(f, WALK_LY0, WALK_LY1, WALK_LX1 - 15.0, z0=15.0)
    # The shore rail used to run straight through every pool ring at lx 620: cut it
    # into the free stretches between pools (80 cm clear of each rim).
    cuts = [(pcy - r - 80.0, pcy + r + 80.0) for (_n, _p, _x, pcy, r) in POOLS]
    shore = free_ranges(CAFE_LY0, HALF_LEN, cuts)
    for ly0, ly1 in shore:
        rail_y(f, ly0, ly1, SHORE_RAIL_LX)
    bump("railings")
    log("railings: both walk edges (now standing on the plank top, top rail lz 127), and "
        "the shore edge in %d free stretches %s (cut round the pools: the old rail ran "
        "through every pool ring)" % (len(shore), shore))


POLE_TOP = 277.0


def pier_lamp(f, lx, ly, z0=0.0):
    """A globe lamp standing on z0 (walk planks or cafe floor) from the Bay's real
    SM_LampX_* parts: anchor plate, cast flare, tapered pole, collar, glass globe
    with a warm core, and the cast cap. Overall top z0+344, as before."""
    f.mesh("lamp_base", LAMP["base"], "black", lx, ly, z0)
    f.mesh("lamp_foot", LAMP["foot"], "black", lx, ly, z0 + 16.0)
    f.mesh("lamp_pole", LAMP["pole"], "black", lx, ly, z0 + 10.0, sz=(POLE_TOP - 10.0) / 800.0)
    f.mesh("lamp_collar", LAMP["collar"], "black", lx, ly, z0 + POLE_TOP)
    f.ell("lamp_globe", "shopglass", lx, ly, z0 + 318.0, 17.0, 17.0, 19.0, shadow=False)
    f.ell("lamp_core", "bulb", lx, ly, z0 + 318.0, 6.0, 6.0, 8.0, shadow=False)
    f.mesh("lamp_cap", LAMP["cap"], "black", lx, ly, z0 + 337.0)
    bump("lamps")


def build_lamps(f):
    for ly in (-500.0, 300.0, 1100.0):
        pier_lamp(f, WALK_LX0 + 45.0, ly, z0=15.0)
    for ly in (-1400.0, -800.0):
        # moved east from lx 560: the globe and cap hit the pergola roof edge
        pier_lamp(f, CAFE_LX1 - 20.0, ly, z0=7.0)
    log("lamps: 5 globe lamps along the walk and the cafe corners on real SM_LampX_* posts "
        "(cafe lamps at lx %.0f, moved 20 cm east of the pergola roof)" % (CAFE_LX1 - 20.0))


# ------------------------------------------------------------------ tide pools
def build_pool(f, name, plate, pcx, pcy, r, seed):
    """One rock-rimmed tide pool with an open water basin and stepping stones."""
    rng = random.Random(seed)
    # Open basin: pale stone floor on the deck, dark wet band, water slab below the rim.
    f.cylv("pool_floor", "stone", pcx, pcy, 0.0, 8.0, r - 40.0)
    f.cylv("pool_wetband", "stonedark", pcx, pcy, 8.0, 19.0, r - 30.0)
    f.cylv("pool_water", "water", pcx, pcy, 19.0, 27.0, r - 55.0)
    # Rock rim: 12 real lumpy SM_Terrx_Rock boulders round the circle (varied
    # size/height/turn, deterministic seed), with smaller rocks nested on top.
    n = 12
    for k in range(n):
        a = math.radians(k * 360.0 / n + rng.uniform(-6.0, 6.0))
        rr = r + rng.uniform(-14.0, 14.0)
        px, py = pcx + rr * math.cos(a), pcy + rr * math.sin(a)
        tang = math.degrees(a) + 90.0 + rng.uniform(-10.0, 10.0)
        h = rng.uniform(55.0, 88.0)
        mix = k % 2
        f.mesh("pool_rock%d" % mix, ROCKS[mix], "rock", px, py, h * 0.45,
               yaw=tang, pitch=rng.uniform(-8.0, 8.0), roll=rng.uniform(-8.0, 8.0),
               sx=rng.uniform(0.95, 1.25), sy=rng.uniform(0.65, 0.95), sz=h / 100.0)
        if rng.random() < 0.6:
            m2 = (k + 1) % 2
            f.mesh("pool_pebble%d" % m2, ROCKS[m2], "rock",
                   px + rng.uniform(-10.0, 10.0), py + rng.uniform(-10.0, 10.0), h * 0.9,
                   yaw=rng.uniform(0.0, 360.0), sx=rng.uniform(0.42, 0.68),
                   sy=rng.uniform(0.38, 0.62), sz=rng.uniform(0.22, 0.42))
    bump("pools")
    # Stepping stones across the water: three real stone slabs, tops above the water,
    # below the rim (24..40, as the old discs).
    for i, off in enumerate((-r + 100.0, 0.0, r - 100.0)):
        mi = i % len(STONES)
        f.mesh("pool_step%d" % mi, STONES[mi], "stone", pcx + off,
               pcy + rng.uniform(-14.0, 14.0), 32.0, yaw=rng.uniform(0.0, 360.0),
               sx=1.05 if i == 1 else 0.9, sy=0.75 if i == 1 else 0.66, sz=0.16)
        bump("steps")
    # Shell accents on the middle stone, shrubs tucked in the west rocks (on the
    # rock band at r, not the old spot 34 cm inside it over the water).
    f.ell("pool_shell", "gelwhite", pcx, pcy + 8.0, 46.0, 12.0, 9.0, 7.0, shadow=False)
    f.ell("pool_shell", "gelwhite", pcx + 22.0, pcy - 14.0, 45.0, 9.0, 7.0, 6.0, shadow=False)
    for (plx, ply) in ((pcx - r + 4.0, pcy - 60.0), (pcx - r + 4.0, pcy + 64.0)):
        f.ell("pool_soil", "stonedark", plx, ply, 50.0, 16.0, 16.0, 9.0)
        f.mesh("shrub", SHRUB, None, plx, ply, 55.0, yaw=rng.uniform(0.0, 360.0),
               sx=0.72, sy=0.72, sz=0.72)
        bump("shrubs")
    log("pool %s: rim shrubs on the rock band at r (were 34 cm inside it, over the water)" % name)
    # Name plate mounted above the walk's east rail on two short rods, facing the walk
    # (the rail now stands on the planks: top rail lz 120..127).
    f.boxc("pool_sign", "black", WALK_LX1 - 15.0, pcy, 160.0, 8.0, 200.0, 44.0)
    for dy in (-70.0, 70.0):
        f.boxc("pool_sign_rod", "steel", WALK_LX1 - 15.0, pcy + dy, 132.5, 3.0, 3.0, 11.0)
    add_text(f, "pool", plate, WALK_LX1 - 22.0, pcy, 160.0, 180.0, 12.0)
    log("pool %s: centre (%.0f, %.0f) r %.0f, open basin, 3 stepping stones, rail name plate" %
        (name, pcx, pcy, r))


def build_pools(f):
    for i, (name, plate, pcx, pcy, r) in enumerate(POOLS):
        snap = f.b.snapshot()
        n_texts = len(TEXTS)
        cnt_before = dict(CNT)
        try:
            build_pool(f, name, plate, pcx, pcy, r, 4070 + i)
        except Exception:  # noqa: BLE001
            f.b.rollback(snap)
            del TEXTS[n_texts:]
            CNT.clear()
            CNT.update(cnt_before)
            log("pool %s: builder failed, its pieces were dropped:\n" % name +
                traceback.format_exc()[-1200:])
            continue


# ------------------------------------------------------------------ cafe deck
def stool_at(f, lx, ly, yaw=0.0, z0=0.0):
    """The real SM_f9_stool_back kit stool (faces +x at yaw 0, pivot at the floor)."""
    f.mesh("stool", STOOL, None, lx, ly, z0, yaw=yaw)
    bump("stools")


def table_at(f, lx, ly, z0=0.0):
    f.mesh("table_foot", BAR, "darkmetal", lx, ly, z0 + 3.0, sx=0.52, sy=0.52, sz=0.06)
    f.mesh("table_ped", BAR, "steel", lx, ly, z0 + 39.0, sx=0.05, sy=0.05, sz=0.66)
    f.cylv("table_top", "stone", lx, ly, z0 + 72.0, z0 + 78.0, 55.0)
    for a_deg in (30.0, 150.0):
        a = math.radians(a_deg)
        stool_at(f, lx + 95.0 * math.cos(a), ly + 95.0 * math.sin(a), yaw=a_deg + 180.0, z0=z0)
    bump("tables")


def bottle_row(f, lx, ly0, ly1, z_top):
    """Real CEO bottle meshes along a shelf at fixed lx, standing on z_top."""
    keys = tuple(BOTTLES)
    i = 0
    ly = ly0 + 30.0
    while ly < ly1 - 20.0:
        k = keys[i % len(keys)]
        f.mesh(k, BOTTLES[k], None, lx, ly, z_top)
        i += 1
        ly += 55.0


def corner_bed(f, bx0, bx1, by0, by1):
    """The real 100 cm SM_Prom_Planter stone planter scaled to the bed, with a dark
    soil surface and one real shrub (was a ring of plain boxes and a blob)."""
    cx, cy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    f.mesh("bed_planter", SQUARE_PLANTER, "stone", cx, cy, 27.5,
           sx=(bx1 - bx0) / 100.0, sy=(by1 - by0) / 100.0, sz=0.55)
    f.cylv("bed_soil", "black", cx, cy, 48.0, 50.0, min(bx1 - bx0, by1 - by0) * 0.36)
    f.mesh("shrub", SHRUB, None, cx, cy, 49.0, yaw=20.0, sx=0.75, sy=0.75, sz=0.75)
    bump("beds")


def build_cafe(f):
    lx0, lx1, ly0, ly1 = CAFE_LX0, CAFE_LX1, CAFE_LY0, CAFE_LY1
    # Stone floor tray: a dark base with 100 cm paving tiles and 1 cm joints
    # (solid slab on the deck paving: no water inside, so no basin rule).
    f.boxr("cafe_floor", "stonedark", lx0, lx1, ly0, ly1, -30.0, 5.0, shadow=False)
    paving_field(f, lx0, lx1, ly0, ly1, 100.0, 7.0, 5.0)
    f.boxr("cafe_threshold", "darkmetal", lx0, lx1, ly1 - 8.0, ly1, 0.0, 15.0)
    # East counter with a stone top, real bar footrail and stools facing the pools.
    f.boxr("cafe_counter", "black", lx1 - 95.0, lx1 - 25.0, ly0 + 120.0, ly1 - 120.0, 17.0, 100.0)
    f.boxr("cafe_counter_kick", "darkmetal", lx1 - 85.0, lx1 - 35.0, ly0 + 130.0, ly1 - 130.0,
           7.0, 17.0)
    f.boxr("cafe_top", "stone", lx1 - 105.0, lx1 - 15.0, ly0 + 110.0, ly1 - 110.0, 100.0, 110.0)
    f.mesh("cafe_footrail", BAR, "steel", lx1 - 140.0, (ly0 + ly1) / 2.0, 30.0,
           yaw=90.0, pitch=90.0, sx=0.04, sy=0.04, sz=(ly1 - ly0 - 280.0) / 100.0)
    for ly in (ly0 + 200.0, ly0 + 400.0, ly0 + 600.0):
        f.mesh("cafe_footrail_post", BAR, "steel", lx1 - 140.0, ly, 18.5,
               sx=0.03, sy=0.03, sz=0.23)
    for k in range(4):
        # spread over the counter (the old fixed +750 put the last stool 70 cm past it)
        ly = ly0 + 150.0 + k * (ly1 - ly0 - 300.0) / 3.0
        stool_at(f, lx1 - 190.0, ly, z0=7.0)
    log("counter stools spread over the counter: the old last stool at ly0+750 stood 70 cm past its end")
    # Counter props: real bottles and glasses, a glass display case with a lit shelf, napkins.
    for i, ly in enumerate((ly0 + 220.0, ly0 + 640.0)):
        bk = ("bottle_wine", "bottle_gin")[i]
        gk = ("glass_wine", "glass_rocks")[i]
        f.mesh(bk, BOTTLES[bk], None, lx1 - 60.0, ly, 110.0)
        f.mesh(gk, GLASSES[gk], None, lx1 - 45.0, ly + 18.0, 110.0)
    f.boxr("cafe_napkins", "white", lx1 - 77.0, lx1 - 43.0, ly0 + 418.0, ly0 + 442.0,
           110.0, 134.0)
    # Display case: a dark metal base and top with 1.5 cm glass sides, a lit shelf inside.
    cx0, cx1 = lx1 - 95.0, lx1 - 35.0
    cy0, cy1 = ly0 + 480.0, ly0 + 620.0
    f.boxr("cafe_case_base", "darkmetal", cx0, cx1, cy0, cy1, 110.0, 114.0)
    f.boxr("cafe_case_glow", "warmglass", cx0 + 5.0, cx1 - 5.0, cy0 + 5.0, cy1 - 5.0,
           114.0, 118.0, shadow=False)
    for (gx0, gx1, gy0, gy1) in ((cx0, cx0 + 1.5, cy0, cy1), (cx1 - 1.5, cx1, cy0, cy1),
                                (cx0, cx1, cy0, cy0 + 1.5), (cx0, cx1, cy1 - 1.5, cy1)):
        f.boxr("cafe_case_glass", "shopglass", gx0, gx1, gy0, gy1, 114.0, 160.0, shadow=False)
    f.boxr("cafe_case_shelf", "shopglass", cx0 + 3.0, cx1 - 3.0, cy0 + 3.0, cy1 - 3.0,
           137.0, 139.0, shadow=False)
    f.boxr("cafe_case_top", "darkmetal", cx0, cx1, cy0, cy1, 160.0, 164.0)
    for k, ly in enumerate((ly0 + 510.0, ly0 + 550.0, ly0 + 590.0)):
        f.ell("cafe_pastry", "white", lx1 - 65.0, ly, 143.5, 9.0, 7.0, 4.0, shadow=False)
    # West back bar: cabinet on a recessed kick with a stone top, glass shelves with
    # real bottles, menu board, lit glass transom.
    f.boxr("cafe_back", "white", lx0 + 10.0, lx0 + 90.0, ly0 + 60.0, ly1 - 60.0, 17.0, 205.0)
    f.boxr("cafe_back_kick", "black", lx0 + 20.0, lx0 + 80.0, ly0 + 70.0, ly1 - 70.0, 7.0, 17.0)
    f.boxr("cafe_back_top", "stone", lx0 + 8.0, lx0 + 92.0, ly0 + 56.0, ly1 - 56.0, 205.0, 210.0)
    # Menu board on the cabinet's east face with printed lines; the shelves run in
    # two spans clear of it so nothing pierces the board.
    for z_top in (138.0, 178.0):
        # Glass shelves anchored in the cabinet and protruding from its east face;
        # bottles stand on the protruding part where they show.
        for (ry0, ry1) in ((ly0 + 80.0, ly0 + 180.0), (ly0 + 460.0, ly1 - 80.0)):
            f.boxr("cafe_shelf", "shopglass", lx0 + 70.0, lx0 + 130.0, ry0, ry1,
                   z_top - 2.0, z_top)
            bottle_row(f, lx0 + 110.0, ry0, ry1, z_top)
    f.boxr("cafe_menu", "white", lx0 + 92.0, lx0 + 100.0, ly0 + 200.0, ly0 + 440.0, 118.0, 192.0,
           shadow=False)
    for i, zc in enumerate((168.0, 150.0, 132.0)):
        f.boxc("cafe_menu_line", "black", lx0 + 102.0, ly0 + 320.0, zc,
               4.0, 180.0 - i * 30.0, 6.0, shadow=False)
    f.boxr("cafe_transom", "warmglass", lx0 + 12.0, lx0 + 16.0, ly0 + 60.0, ly1 - 60.0,
           210.0, 262.0, shadow=False)
    for ly in (ly0 + 140.0, ly0 + 330.0, ly0 + 520.0, ly0 + 710.0):
        f.boxc("cafe_transom_bar", "darkmetal", lx0 + 14.0, ly, 236.0, 5.0, 5.0, 52.0)
    # Pergola: real chamfered bar posts and beams, slatted roof, LED strip.
    for lx in (lx0 + 60.0, lx1 - 60.0):
        for ly in (ly0 + 60.0, ly1 - 60.0):
            f.mesh("cafe_post", BAR, "darkmetal", lx, ly, 144.5, sx=0.07, sy=0.07, sz=2.75)
    for ly in (ly0 + 60.0, ly1 - 60.0):
        f.mesh("cafe_beam", BAR, "steel", (lx0 + lx1) / 2.0, ly, 287.0,
               pitch=90.0, sx=0.10, sy=0.30, sz=(lx1 - lx0 - 80.0) / 100.0)
    n_roof = 10
    step = (lx1 - lx0 - 100.0 - 36.0) / (n_roof - 1)
    for i in range(n_roof):
        x0 = lx0 + 50.0 + i * step
        f.boxr("cafe_roof", "teal", x0, x0 + 36.0, ly0 + 40.0, ly1 - 40.0, 292.0, 295.0)
    f.boxr("cafe_led", "glowwarm", lx0 + 60.0, lx1 - 60.0, ly0 + 52.0, ly0 + 58.0, 280.0, 282.0,
           shadow=False)
    # Tables with stools clear of the counter stools and the back bar.
    table_at(f, 200.0, ly0 + 300.0, z0=7.0)
    table_at(f, 200.0, ly0 + 650.0, z0=7.0)
    # String lights: two wires across the pergola with warm bulbs, ends tied 2 cm
    # under the roof slats.
    for ly in (ly0 + 300.0, ly0 + 650.0):
        f.seg("cafe_wire", "black", (lx0 + 60.0, ly, 290.0),
              ((lx0 + lx1) / 2.0, ly + 60.0, 260.0), 1.6, shadow=False)
        f.seg("cafe_wire", "black", ((lx0 + lx1) / 2.0, ly + 60.0, 260.0),
              (lx1 - 60.0, ly, 290.0), 1.6, shadow=False)
        for k in range(1, 6):
            t = k / 6.0
            bx = (lx0 + 60.0) * (1.0 - t) + (lx1 - 60.0) * t
            f.ell("cafe_bulb", "bulb", bx, ly + 60.0 * math.sin(math.pi * t),
                  290.0 - 30.0 * math.sin(math.pi * t), 9.0, 9.0, 9.0, shadow=False)
        bump("cafe_wires", 2)
    # Corner shrub beds on the floor (clear of the pergola posts and stools). The
    # second bed moves 20 cm west (was 420..540): the pergola post stood inside it.
    corner_bed(f, 110.0, 230.0, ly0, ly0 + 120.0)
    log("corner bed at 420..540 moves 20 cm west to 400..520: the pergola post stood inside it")
    corner_bed(f, 400.0, 520.0, ly0, ly0 + 120.0)
    # Lit name sign hung under the north beam, facing the room (south).
    f.boxr("cafe_sign", "black", 300.0, 540.0, ly1 - 81.0, ly1 - 67.0, 224.0, 282.0)
    add_text(f, "cafe", "SALTSPRAY", 420.0, ly1 - 85.0, 253.0, -90.0, 26.0)
    bump("cafes")
    log("cafe SALTSPRAY: floor, counter + real stools, back bar with glass shelves, pergola, "
        "2 tables, string lights, sign")


# ------------------------------------------------------------------ entry sign
def build_entry_sign(f):
    # The walk's south entry runs through the cafe, so the sign stands over the walk
    # at the north end, clear of the last pool's rocks and the shore rail. It stands on
    # the plank top (z0 15), not sunk into the boardwalk.
    ly, z0 = HALF_LEN - 100.0, 15.0
    for lx in (WALK_LX0 + 45.0, WALK_LX1 - 45.0):
        f.mesh("sign_base", BAR, "darkmetal", lx, ly, z0 + 6.0, sx=0.4, sy=0.4, sz=0.12)
        f.mesh("sign_post", BAR, "white", lx, ly, z0 + 180.0, sx=0.10, sy=0.10, sz=3.6)
    f.boxr("sign_panel", "black", WALK_LX0 + 30.0, WALK_LX1 - 30.0, ly - 20.0, ly + 20.0,
           z0 + 295.0, z0 + 390.0)
    f.boxr("sign_trim", "white", WALK_LX0 + 30.0, WALK_LX1 - 30.0, ly - 20.0, ly + 20.0,
           z0 + 390.0, z0 + 398.0)
    f.boxr("sign_led", "glowwarm", WALK_LX0 + 40.0, WALK_LX1 - 40.0, ly - 22.0, ly - 16.0,
           z0 + 300.0, z0 + 307.0, shadow=False)
    # Panel faces run north-south (thin in ly): south face reads yaw -90, north face +90.
    add_text(f, "entry_s", "TIDE POOLS", (WALK_LX0 + WALK_LX1) / 2.0, ly - 24.0, z0 + 342.0, -90.0, 28.0)
    add_text(f, "entry_n", "TIDE POOLS", (WALK_LX0 + WALK_LX1) / 2.0, ly + 24.0, z0 + 342.0, 90.0, 28.0)
    bump("entry_signs")
    log("entry sign at the north end: posts, panel, lit strip, TIDE POOLS both faces")


def build_lights_queue(f):
    # The entry light moves 1 m south of the sign panel (it sat inside the panel box).
    add_light(f, "entry", (WALK_LX0 + WALK_LX1) / 2.0, HALF_LEN - 200.0, 330.0, 70.0, 1100.0)
    add_light(f, "midwalk", (WALK_LX0 + WALK_LX1) / 2.0, 400.0, 300.0, 60.0, 1000.0)
    add_light(f, "southwalk", (WALK_LX0 + WALK_LX1) / 2.0, -500.0, 300.0, 60.0, 1000.0)
    add_light(f, "cafe_n", (CAFE_LX0 + CAFE_LX1) / 2.0, CAFE_LY1 - 200.0, 240.0, 55.0, 900.0)
    add_light(f, "cafe_s", (CAFE_LX0 + CAFE_LX1) / 2.0, CAFE_LY0 + 200.0, 240.0, 55.0, 900.0)


# ------------------------------------------------------------------ spawn texts and lights
def spawn_texts():
    text_mat = None
    if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
        text_mat = unreal.load_asset(TEXT_MAT)
    else:
        log("text material %s missing: signs use the default text material" % TEXT_MAT)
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
                log("text %s: alignment not set (%s)" % (label, ex))
            if text_mat is not None:
                c.set_editor_property("text_material", text_mat)
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            n += 1
        except Exception as ex:  # noqa: BLE001
            log("text %s not made: %s" % (label, ex))
    log("texts: %d lit invented-name signs" % n)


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
            log("light %s failed: %s" % (label, ex))
    log("lights: %d warm point lights (no shadows)" % n)


# ------------------------------------------------------------------ run
def run():
    global CLEAR
    log("par_tide_pools: start (prefix %s, folder %s)" % (P, FOLDER))

    # Verify every reused asset exists before touching the level, so a missing mesh or
    # material leaves a previous build of this job intact (RULES.md checklist 8).
    missing = []
    for key, path in REUSED.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path) or unreal.load_asset(path) is None:
            missing.append("%s: %s" % (key, path))
    for path in MESHES:
        if not unreal.EditorAssetLibrary.does_asset_exist(path) or unreal.load_asset(path) is None:
            missing.append("mesh: %s" % path)
    for path, what in ((CUBE, "cube"), (CYL, "cylinder"), (SPHERE, "sphere")):
        if not unreal.EditorAssetLibrary.does_asset_exist(path) or unreal.load_asset(path) is None:
            missing.append("%s: %s" % (what, path))
    if missing:
        raise RuntimeError("missing assets on main (RULES.md checklist 8): " + ", ".join(missing))

    # Idempotent cleanup: only this job's own prefix is ever destroyed.
    prior = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        eas.destroy_actor(a)
    log("destroyed %d old %s* actors (only %s* actors are ever destroyed; nothing is hidden)" %
        (len(prior), P, P))

    build_materials()

    CLEAR = CC.Clearance(own_prefix=P, log=log)
    collect_beach_trays()
    site = find_site()
    if site is None:
        log("NO SITE: no candidate centre along the west deck passed every check; nothing built")
        return False
    cy, top = site
    # All group checks already passed inside check_candidate; claim the site once so
    # later jobs keep off it (the claim only blocks other jobs' Clearance scans).
    CLEAR.claim(X0, X1, cy - HALF_LEN, cy + HALF_LEN, top - 100.0, top + 650.0)
    log("site claimed: strip x %.0f..%.0f y %.0f..%.0f" % (X0, X1, cy - HALF_LEN, cy + HALF_LEN))

    bt = Batch()
    f = Frame(bt, X0, cy, top, 0.0)
    build_boardwalk(f)
    build_railings(f)
    build_lamps(f)
    build_pools(f)
    snap = bt.snapshot()
    n_texts = len(TEXTS)
    cnt_before = dict(CNT)
    try:
        build_cafe(f)
    except Exception:  # noqa: BLE001
        bt.rollback(snap)
        del TEXTS[n_texts:]
        CNT.clear()
        CNT.update(cnt_before)
        log("cafe SALTSPRAY: builder failed, its pieces were dropped:\n" + traceback.format_exc()[-1200:])
    build_entry_sign(f)
    build_lights_queue(f)

    actors, instances = bt.flush()
    bump("ism_actors", actors)
    bump("instances", instances)
    spawn_texts()
    spawn_lights()
    log("par_tide_pools: done: site centre y %.0f, deck top %.2f, %d ISM actors, %d instances, "
        "%d signs, %d lights, %d is_clear refusals during the site search" %
        (cy, top, actors, instances, len(TEXTS), len(LIGHTS), CLEAR.skipped))
    log("counts: %s" % dict(sorted(CNT.items())))
    log("nothing hidden, nothing moved, nothing removed except ptpx_* actors from the previous run")
    return True


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
    try:
        unreal.log("PTPX FAILED\n" + traceback.format_exc()[-2500:])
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
