"""654 par_carousels (label prefix pcarx_, folder City/Paradise/Carousels).

SWARM.md table row 654, word for word:
    "Carousels on the piers and plazas: a domed carousel with horses and benches,
    mirrored centre, bulb lights, a ticket booth | `pcarx_` |
    `City/Paradise/Carousels` |  | open"

Governing section "Paradise layer 4 (650-669, Dec 13): add-only", word for word in
substance: same rules as 630-649 -- your own prefix and folder,
city_clear.Clearance before every piece, stand on clear.ground(x, y), skip and log
where that finds nothing, invented names, no people, no real brands, no browns on
furniture, never Ryan's tower, clear of every earlier job's pieces. No final pass.
659/660 rideable rules do not apply to this job (a carousel here is static, like the
carousel in par_boardwalk.py job 392 and the wheel in par_ferris_wheel.py job 632).

Ryan's utopia rule (Dec 13), word for word: "We need to remember this needs to be
utopia. Tons of places to hang out like clubs, bars, pubs, lounges rooftop views
(like Athens!). Dubai + Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii
paradise ... all loaded with places to hang out and enjoy the ambiance of that
place while talking to others. This is a virtual world!" Two carousels -- places
people gather, queue, sit on benches and watch -- are exactly that kind of piece.

What it builds and where (runtime-checked, nothing guessed in advance):

1. PIER carousel ("THE GILDED GALLOPER", entry sign "MOONRISE PIER"): one new pier
   off the bay's west beach deck (the boardwalk deck of tower_city_bay.py /
   out_promenade.py, x 5600..6500, deck top about z -3699, the same shore jobs 271,
   318, 392 and 632 build on, land side). The pier is a new piece east of the deck
   edge (x 6500) over the bay water (z -3750), so it cuts no beach: the beach-club
   trays stand land-side west of the promenade walkway this pier butts against, and
   the bay rail at x 6485 crosses the pier root exactly as it crosses the two
   existing bay piers and the job 392/632 piers (the PC opens a gate; this script
   touches nothing existing). Local frame: origin at (6500, cy) on the deck edge,
   +lx east over the water, +ly north along the shore, lz up from the traced deck
   top. Stem lx 0..2400, 10 m wide; head lx 2400..5400, 34 m across. The centre cy
   is found at run time along the west deck, south stretch first, each candidate
   fully checked (root ground traced flat at deck height, rw_keepout sampled over
   the footprint, hard exclusion rectangles for the two bay piers, the marina, the
   port search water, the three par_island_clubs islands, the four
   par_party_barges, the preferred footprints of the job 392 boardwalk pier and the
   job 632 ferris pier, the city_ocean ship channel test, and city_clear boxes for
   the stem, the head, the carousel, the ticket booth and the entry sign) before
   anything is queued; the first candidate that passes every check wins and is
   claimed, the rest are logged and skipped. If no candidate passes, no pier is
   built (the plaza carousel below is still tried).

2. PLAZA carousel ("STARLIGHT GALLOPER"): one carousel on a paved pad in the
   interior of a ring 2 block (outskirts_plan.py DISTRICTS_RING2: gardens, oldtown,
   sports, wellness, techpark, blocks nearest each district centre first, 5 m-plus
   inside the block line -- the site is 32 x 32 m in a 90 x 90 m block). A block is
   accepted only when clear.ground() finds dry, usable ground at nine sample points
   over the pad (never water, spread at most 150 cm), no sample is inside the River
   Walk keep-out, and a city_clear box over the whole pad and carousel height is
   clear; the pad slab stands on the lowest traced ground. The first block that
   passes wins; every refused block is logged. If none passes, no plaza carousel is
   built and the log says so.

Each carousel (the pier one is 12.4 m across the platform, the plaza one 9 m):
   - platform with a stone apron disc under it, an entry step and a platform rail
     ring with a gap at the entry, and a name sign arched over the gap on two posts,
     readable from both sides;
   - a mirrored centre: eight mirror panels (new M_Pcarx_Mirror, metallic) round a
     white core between dark mullions, a warm glow ring and an accent crown ring;
   - a domed canopy: teal cone skirt, a squashed ellipsoid dome cap on its apex
     (its lower half hidden inside the solid cone), steel radial arms, an
     alternating accent-and-white valance ring and perimeter bulb lights, finial
     post and ball;
   - painted horses on steel poles with crank arms back to the hub, staggered in
     height (pier: 10 horses in 12 bays on a 500 cm orbit, plaza: 6 horses in 8
     bays on a 355 cm orbit, so nose-to-tail spacing clears a whole horse length),
     built the par_boardwalk job 392 way -- ellipsoidal bodies/chests/rumps, arched
     neck, head and muzzle, paired ears, painted eyes, mane, galloping legs with
     hooves, tail, saddle blanket in the accent colour and a black saddle;
   - two chariot benches facing the direction of travel in their own bays (seat,
     backrest, base and end panels), so no horse nose reaches into a bench;
   - a ticket booth beside the entry ("TICKETS" sign, glass front and sides,
     stone counter with bottles, back door, lit strip), a rope queue lane from the
     booth to the entry step, and benches and palm planters around the ride.
The pier also gets the full pier dressing of jobs 392/632 adapted to its size:
grey composite deck planks (new M_Pcarx deck materials in this job's folder, the
city_marina / par_boardwalk grey-composite precedent: no brown wood) on a dark
substrate, steel fascia, transverse and edge beams, steel piles to the traced
seabed, railings round the stem and head, and globe lamps along the rail. The
plaza gets a stone pad with a kerb ring (gap at its south entry), a grass apron
under the pad, bollard path lights at the pad corners, four ParkX benches facing
the ride and two palm planters. Warm shadowless point lights: four at the pier,
three at the plaza; the rest of the night glow is emissive.

Invented names only ("MOONRISE PIER", "THE GILDED GALLOPER", "STARLIGHT
GALLOPER", "TICKETS"), no people, no real brands, no browns (grey composite deck,
white, steel, dark metal, stone, teal and coral canvas, gelcoat horse bodies).
Instanced: one ISM actor per part and material. New materials go in
/Game/City/Paradise/Carousels; every reused mesh/material path was verified under
unreal/Content/ on this branch, and is re-checked at run time before any of this
job's own old actors are destroyed, so a missing asset leaves the old build intact.

Safety: the ONLY actors ever destroyed are pcarx_* from a previous run of this
script; nothing existing is moved, hidden, re-materialled or deleted, and nothing
is hidden. city_clear is created with own_prefix="pcarx_" and allow_water=True
(the pier floats over the bay, like jobs 29, 392 and 632; the coarse bay-water
rectangle is waived for the pier, real obstacles still block, and the plaza site
is rejected on traced ground that is water or below it).

Builders reused under the pcarx_ prefix (copied, as the other paradise scripts do,
because those scripts run on import): Batch/Frame instancing, materials, seabed
trace, site search, pier deck/rails/lamps, horse builder, ParkX benches and palm
planters from par_boardwalk.py (job 392, including its photoreal pass); the pier
root/deck checks and exclusion rectangles from par_ferris_wheel.py (job 632); the
block-interior site search (outskirts_plan blocks, nine-point ground trace,
dry-land test) from par_chess_plazas.py (job 567).

Run in the live editor (PC session only):
    py "Scripts/par_carousels.py"
Log: par_carousels.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Bay water z -3750, west deck top about z -3699 (traced).
Model: Muse Ember 1.1 Free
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
import outskirts_plan as OP  # noqa: E402
import rw_keepout as RWK  # noqa: E402

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pcarx_"
FOLDER = "City/Paradise/Carousels"
GAME = "/Game/City/Paradise/Carousels"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt" if "__file__" in globals() else None

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

WZ = -3750.0                 # bay water surface (tower_city_bay.WZ)
ROOT_X = 6500.0              # west deck water edge: coping east face, existing piers start here
WEST_DECK_Y = (-9900.0, 6500.0)
DECK_G_HI = (-3715.0, -3685.0)   # traced root ground must sit in this band

STEM_LX1 = 2400.0            # pier stem runs lx 0..2400 off the deck edge
HEAD_LX1 = 5400.0            # pier head east edge: world x 11900 at most
STEM_HALF = 500.0
HEAD_HALF = 1700.0
CAR_LX = 3800.0              # pier carousel centre, lx from the deck edge
PIER_NAME = "MOONRISE PIER"
PIER_CAR_NAME = "THE GILDED GALLOPER"
PLAZA_CAR_NAME = "STARLIGHT GALLOPER"

# Reused assets (every path verified under unreal/Content/ on this branch).
REUSED = {
    "white": "/Game/City/Plazas/M_PLZ_White",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "darkmetal": "/Game/City/Furniture/M_Furn_DarkMetal",
    "black": "/Game/Materials/Exterior/M_Ext_Black",
    "stone": "/Game/Bay/MI_Bay_StoneWhite",
    "glass": "/Game/Bay/MI_Bay_GlassTeal",
    "soil": "/Game/City/Furniture/M_Furn_Soil",
    "teal": "/Game/City/StreetLife/M_Lifex_AwningTeal",
    "glowwarm": "/Game/City/Signage/M_SGN_GlowWarm",
    "glowwhite": "/Game/City/Signage/M_SGN_GlowWhite",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "gelwhite": "/Game/Bay/BoatsDetail/M_Boatd_GelWhite",
    "gelgrey": "/Game/Bay/BoatsDetail/M_Boatd_GelGrey",
    "benchslat": "/Game/Bay/ParkDetail/M_ParkX_BenchSlat",
    "benchmetal": "/Game/Bay/ParkDetail/M_ParkX_BlackMetal",
    "grass": "/Game/Bay/ParkDetail/MI_ParkX_Grass",
}
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
BENCH_SEAT = "/Game/Bay/ParkDetail/SM_ParkX_SlatSeat"    # 180 long y, 9 deep x, 4 thick z, centred
BENCH_BACK = "/Game/Bay/ParkDetail/SM_ParkX_SlatBack"    # 180 long y, 3 deep x, 8 tall z, centred
BENCH_BAR = "/Game/Bay/ParkDetail/SM_ParkX_Bar"          # 100 x 100 x 100 chamfered bar, centred
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

L = []
CNT = {}
TEXTS = []                  # (label, text, x, y, z, yaw, size)
LIGHTS = []                 # (label, x, y, z, candela, radius, (r, g, b))
MAT = {}
WORLD = None
WATER_IGNORE = []
CLEAR = None
SEABED_CACHE = {}


def log(msg):
    L.append(str(msg))
    print("[pcarx] " + str(msg))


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
        self.warned = 0

    def add(self, key, mesh, mat, t, shadow=True):
        e = self.q.setdefault(key, [mesh, mat, [], shadow])
        if e[0] is not mesh and e[0] != mesh:
            raise ValueError("pcarx part %s mixes meshes" % key)
        if e[1] is not mat:
            raise ValueError("pcarx part %s mixes materials" % key)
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
    """Local frame: lx forward, ly left, lz up from oz. Yaw turns lx/ly in plan."""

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

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.pt(lx, ly)
        return Frame(self.b, x, y, self.oz + z, yaw=self.yaw + yaw)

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
    """A flat material in this job's folder, loaded if it exists."""
    path = "%s/%s" % (GAME, name)
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log("material %s: used_with_instanced_static_meshes not set (%s)" % (name, ex))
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
    MAT["deck_a"] = make_mat("M_Pcarx_DeckA", (0.30, 0.31, 0.32), rough=0.85)
    MAT["deck_b"] = make_mat("M_Pcarx_DeckB", (0.23, 0.24, 0.26), rough=0.85)
    MAT["deck_dark"] = make_mat("M_Pcarx_DeckDark", (0.07, 0.07, 0.08), rough=0.9, metal=0.2)
    MAT["coral"] = make_mat("M_Pcarx_Coral", (0.50, 0.13, 0.09), rough=0.75)
    MAT["mirror"] = make_mat("M_Pcarx_Mirror", (0.72, 0.80, 0.88), rough=0.18, metal=0.9, emit=0.25)
    bump("materials_made", 5)
    log("materials: %d reused from main, 5 made in %s" % (CNT.get("materials_reused", 0), GAME))


# ------------------------------------------------------------------ seabed (piles)
def _trace_floor(x, y):
    """Floor height with the water surface actors ignored."""
    r = unreal.SystemLibrary.line_trace_single(
        WORLD, unreal.Vector(x, y, -3000.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, WATER_IGNORE,
        unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


def seabed_at(x, y):
    """Traced seabed under a pile, cached per metre; falls back deep (and logs) off the bay floor."""
    key = (int(round(x / 100.0)), int(round(y / 100.0)))
    if key not in SEABED_CACHE:
        z = _trace_floor(x, y)
        if z is None or z > WZ - 20.0:
            bump("seabed_fallback")
            z = WZ - 800.0
        SEABED_CACHE[key] = z
    return SEABED_CACHE[key]


# ------------------------------------------------------------------ pier site search
EXCL_RECTS = [
    ("bay pier 1 deck", 6300.0, 10900.0, 1200.0, 2200.0),
    ("bay pier 2 deck", 6300.0, 10200.0, -4800.0, -3800.0),
    ("marina berths", 6200.0, 17700.0, 5400.0, 12100.0),
    ("port search water", 11700.0, 22300.0, 13700.0, 30300.0),
    ("SOLSTICE CAY island", 11950.0, 18050.0, -7800.0, -3200.0),
    ("PALMIRA CAY island", 16950.0, 23050.0, -3800.0, 800.0),
    ("CORALINE CAY island", 18450.0, 24550.0, 1200.0, 5800.0),
    ("NEON TIDE barge", 19900.0, 24100.0, 1300.0, 3700.0),
    ("VELVET CURRENT barge", 18400.0, 22600.0, -4700.0, -2300.0),
    ("GOLDEN WAKE barge", 19900.0, 24100.0, -8700.0, -6300.0),
    ("HARBOUR LIGHT barge", 18400.0, 22600.0, 4300.0, 6700.0),
    ("job 392 boardwalk pier preferred footprint", 6500.0, 13000.0, 1800.0, 5000.0),
    ("job 632 ferris pier preferred footprint", 6500.0, 11700.0, -3200.0, 400.0),
]

CANDIDATE_BASES = (-7600.0, -6800.0, 5400.0, -2400.0, 4600.0, -3200.0,
                   -8800.0, 1200.0, -5400.0, 2600.0, -6200.0, -1400.0)
CANDIDATE_OFFSETS = (0.0, 600.0, -600.0, 1200.0, -1200.0, 2000.0, -2000.0,
                     3000.0, -3000.0, 4200.0, -4200.0)


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def pier_footprint_points(cy):
    """Sample points over the stem and head (keep-out and ship-channel tests)."""
    pts = []
    for lx in (100.0, 800.0, 1600.0, 2350.0):
        for ly in (-STEM_HALF, 0.0, STEM_HALF):
            pts.append((ROOT_X + lx, cy + ly))
    for lx in (2500.0, 3200.0, 4000.0, 4800.0, 5350.0):
        for ly in (-HEAD_HALF, -850.0, 0.0, 850.0, HEAD_HALF):
            pts.append((ROOT_X + lx, cy + ly))
    return pts


def check_pier_candidate(cy):
    """(True, deck_top) when a pier centred at cy fits, else (False, reason)."""
    if cy - STEM_HALF < WEST_DECK_Y[0] or cy + STEM_HALF > WEST_DECK_Y[1]:
        return False, "pier root runs off the west deck"
    samples = [(6200.0, cy), (6300.0, cy - 250.0), (6300.0, cy + 250.0),
               (6150.0, cy - 450.0), (6150.0, cy + 450.0)]
    zs = []
    for (x, y) in samples:
        z = CLEAR.ground(x, y, -3400.0)   # trace from just above the deck, never from the sky
        if z is None:
            return False, "no ground traced at (%.0f, %.0f)" % (x, y)
        zs.append(z)
    glo, ghi = min(zs), max(zs)
    if ghi - glo > 5.0 or not (DECK_G_HI[0] <= ghi <= DECK_G_HI[1]):
        return False, "root ground %.1f..%.1f is not the flat boardwalk deck" % (glo, ghi)
    top = ghi
    for (x, y) in pier_footprint_points(cy):
        why = RWK.rw_keepout_why(x, y)
        if why:
            return False, "inside the River Walk keep-out (%s) at (%.0f, %.0f)" % ("+".join(why), x, y)
    for (x, y) in pier_footprint_points(cy):
        if math.hypot(x, y) >= 36000.0:
            d = abs(math.degrees(math.atan2(y, x)) - 40.0)
            if d <= 32.0:
                return False, "inside the north-east ship channel wedge at (%.0f, %.0f)" % (x, y)
    stem_rect = (ROOT_X, ROOT_X + STEM_LX1, cy - STEM_HALF, cy + STEM_HALF)
    head_rect = (ROOT_X + STEM_LX1, ROOT_X + HEAD_LX1, cy - HEAD_HALF, cy + HEAD_HALF)
    for (name, x0, x1, y0, y1) in EXCL_RECTS:
        if rects_overlap(stem_rect, (x0, x1, y0, y1)) or rects_overlap(head_rect, (x0, x1, y0, y1)):
            return False, "footprint touches %s" % name
    checks = [
        ("stem footprint", ROOT_X, ROOT_X + STEM_LX1, cy - STEM_HALF, cy + STEM_HALF,
         top - 700.0, top + 400.0, 0.0),
        ("head footprint", ROOT_X + STEM_LX1, ROOT_X + HEAD_LX1, cy - HEAD_HALF, cy + HEAD_HALF,
         top - 700.0, top + 800.0, 0.0),
        ("stem near-miss", ROOT_X + 60.0, ROOT_X + STEM_LX1 - 60.0,
         cy - STEM_HALF + 60.0, cy + STEM_HALF - 60.0, top - 700.0, top + 400.0, 50.0),
        ("head near-miss", ROOT_X + STEM_LX1 + 60.0, ROOT_X + HEAD_LX1 - 60.0,
         cy - HEAD_HALF + 60.0, cy + HEAD_HALF - 60.0, top - 700.0, top + 800.0, 50.0),
        ("carousel", ROOT_X + CAR_LX - 850.0, ROOT_X + CAR_LX + 850.0,
         cy - 850.0, cy + 850.0, top, top + 800.0, 50.0),
        ("ticket booth", ROOT_X + 2540.0, ROOT_X + 2860.0,
         cy + 740.0, cy + 1060.0, top, top + 320.0, 50.0),
        ("entry sign", ROOT_X + 80.0, ROOT_X + 180.0, cy - 470.0, cy + 470.0,
         top, top + 420.0, 50.0),
    ]
    for (what, x0, x1, y0, y1, z0, z1, margin) in checks:
        if not CLEAR.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what="pier candidate y %.0f %s" % (cy, what)):
            return False, "%s blocked (see skip line above)" % what
    return True, top


def find_pier_site():
    """The first candidate centre along the west deck that passes every check, or None."""
    seen = set()
    tried = 0
    for base in CANDIDATE_BASES:
        for off in CANDIDATE_OFFSETS:
            cy = base + off
            if cy in seen or not (-9000.0 <= cy <= 5600.0):
                continue
            seen.add(cy)
            tried += 1
            if tried > 48:
                break
            ok, info = check_pier_candidate(cy)
            if ok:
                log("pier site: centre y %.0f (base %.0f offset %+.0f), root x %.0f, "
                    "head east x %.0f, traced deck top %.2f"
                    % (cy, base, off, ROOT_X, ROOT_X + HEAD_LX1, info))
                bump("pier_candidates_tried", tried)
                return cy, info
            bump("pier_candidates_rejected")
            log("pier site candidate y %.0f: refused, %s; next" % (cy, info))
        if tried > 48:
            break
    bump("pier_candidates_tried", tried)
    log("pier site: no candidate passed every check; no pier carousel is built")
    return None


# ------------------------------------------------------------------ plaza site search
PAD_HALF = 1600.0            # 32 x 32 m pad in a 90 m block (block centre)
PLAZA_DISTRICTS = ("gardens", "oldtown", "sports", "wellness", "techpark")


def plaza_blocks_in_order():
    """Ring 2 blocks nearest each district centre first, districts in PLAZA_DISTRICTS order."""
    out = []
    for dist in PLAZA_DISTRICTS:
        try:
            names = OP.district_blocks(dist)
        except Exception as ex:  # noqa: BLE001
            log("plaza search: district %s unavailable (%s); skipped" % (dist, ex))
            continue
        rects = []
        for name in names:
            try:
                x0, x1, y0, y1 = OP.block(name)
            except Exception:  # noqa: BLE001
                continue
            rects.append((name, (x0 + x1) / 2.0, (y0 + y1) / 2.0))
        if not rects:
            continue
        mx = sum(r[1] for r in rects) / len(rects)
        my = sum(r[2] for r in rects) / len(rects)
        rects.sort(key=lambda r: (r[1] - mx) ** 2 + (r[2] - my) ** 2)
        for (name, cx, cy) in rects:
            out.append((dist, name, cx, cy))
    return out


def check_plaza_candidate(dist, name, cx, cy):
    """(True, (gmin, gmax, pad_top)) when a plaza pad centred at (cx, cy) fits."""
    pts = [(cx, cy), (cx - 1200.0, cy - 1200.0), (cx - 1200.0, cy + 1200.0),
           (cx + 1200.0, cy - 1200.0), (cx + 1200.0, cy + 1200.0),
           (cx - 1400.0, cy), (cx + 1400.0, cy), (cx, cy - 1400.0), (cx, cy + 1400.0),
           (cx - 1650.0, cy - 1650.0), (cx - 1650.0, cy + 1650.0),
           (cx + 1650.0, cy - 1650.0), (cx + 1650.0, cy + 1650.0)]
    zs = []
    for (x, y) in pts:
        z = CLEAR.ground(x, y)
        if z is None:
            return False, "no ground traced at (%.0f, %.0f)" % (x, y)
        if z <= WZ + 100.0:
            return False, "ground at (%.0f, %.0f) is at/below bay water (z %.1f)" % (x, y, z)
        zs.append(z)
    glo, ghi = min(zs), max(zs)
    if ghi - glo > 150.0:
        return False, "ground %.1f..%.1f varies %.0f cm over the pad (too steep for a level pad)" % (glo, ghi, ghi - glo)
    for (x, y) in pts:
        why = RWK.rw_keepout_why(x, y)
        if why:
            return False, "inside the River Walk keep-out (%s) at (%.0f, %.0f)" % ("+".join(why), x, y)
    if not CLEAR.is_clear(cx - PAD_HALF, cx + PAD_HALF, cy - PAD_HALF, cy + PAD_HALF,
                          glo - 120.0, ghi + 760.0, margin=50.0,
                          what="plaza block %s pad" % name):
        return False, "pad blocked (see skip line above)"
    # A tighter pass with the usual margin analogue: nothing may stand just inside the pad either.
    if not CLEAR.is_clear(cx - PAD_HALF + 60.0, cx + PAD_HALF - 60.0, cy - PAD_HALF + 60.0, cy + PAD_HALF - 60.0,
                          glo - 120.0, ghi + 760.0, margin=50.0,
                          what="plaza block %s pad inset" % name):
        return False, "pad inset blocked (see skip line above)"
    return True, (glo, ghi, ghi + 12.0)


def find_plaza_site():
    """The first ring 2 block centre that fits a level, clear, dry plaza pad, or None."""
    tried = 0
    for (dist, name, cx, cy) in plaza_blocks_in_order():
        tried += 1
        if tried > 30:
            break
        ok, info = check_plaza_candidate(dist, name, cx, cy)
        if ok:
            glo, ghi, pad_top = info
            log("plaza site: block %s (%s district) centre (%.0f, %.0f), traced ground %.1f..%.1f, pad top %.2f"
                % (name, dist, cx, cy, glo, ghi, pad_top))
            bump("plaza_candidates_tried", tried)
            return (dist, name, cx, cy, glo, ghi, pad_top)
        bump("plaza_candidates_rejected")
        log("plaza candidate %s (%s): refused, %s; next" % (name, dist, info))
    bump("plaza_candidates_tried", tried)
    log("plaza site: no block passed every check; no plaza carousel is built")
    return None


# ------------------------------------------------------------------ pier deck, rails, lamps
def plank_field(f, lx0, lx1, ly0, ly1, seg_len):
    """Deck planks with 2 cm gaps over the dark substrate, butt-jointed every seg_len."""
    span = ly1 - ly0
    n = max(1, int(round(span / 30.0)))
    step = span / n
    width = step - 2.0
    segs = []
    x = lx0
    while x < lx1 - 1.0:
        segs.append((x, min(lx1, x + seg_len)))
        x += seg_len
    for seg_i, (sx0, sx1) in enumerate(segs):
        for i in range(n):
            y0 = ly0 + i * step + 1.0
            key = "plank_b" if (i * 37 + seg_i * 17) % 11 < 2 else "plank_a"
            f.boxr(key, "deck_a" if key == "plank_a" else "deck_b",
                   sx0 + 1.0, sx1 - 1.0, y0, y0 + width, -9.0, 0.0, shadow=False)
            bump("planks")


def pile(f, lx, ly):
    """One steel pile from the traced seabed up to the substrate underside."""
    wx, wy = f.pt(lx, ly)
    zb = seabed_at(wx, wy)
    f.cylv("pile", "steel", lx, ly, zb - 60.0 - f.oz, -34.0, 24.0)
    bump("piles")


def build_pier_deck(f):
    f.boxr("substrate", "deck_dark", 0.0, STEM_LX1, -STEM_HALF + 8.0, STEM_HALF - 8.0, -34.0, -9.0, shadow=False)
    f.boxr("substrate", "deck_dark", STEM_LX1, HEAD_LX1 - 8.0, -HEAD_HALF + 8.0, HEAD_HALF - 8.0, -34.0, -9.0,
           shadow=False)
    plank_field(f, 0.0, STEM_LX1, -STEM_HALF, STEM_HALF, 650.0)
    plank_field(f, STEM_LX1, HEAD_LX1, -HEAD_HALF, HEAD_HALF, 560.0)
    for (lx0, lx1, ly0, ly1) in (
            (0.0, STEM_LX1, -STEM_HALF, -STEM_HALF + 8.0),
            (0.0, STEM_LX1, STEM_HALF - 8.0, STEM_HALF),
            (STEM_LX1, HEAD_LX1, -HEAD_HALF, -HEAD_HALF + 8.0),
            (STEM_LX1, HEAD_LX1, HEAD_HALF - 8.0, HEAD_HALF),
            (HEAD_LX1 - 8.0, HEAD_LX1, -HEAD_HALF, HEAD_HALF)):
        f.boxr("fascia", "deck_dark", lx0, lx1, ly0, ly1, -34.0, -9.0)
    for lx in (300.0, 850.0, 1400.0, 1950.0):
        f.boxr("beam", "darkmetal", lx - 25.0, lx + 25.0, -420.0, 420.0, -115.0, -34.0)
        for ly in (-380.0, 380.0):
            pile(f, lx, ly)
    for ly in (-1300.0, 1300.0):
        f.boxr("beam_long", "darkmetal", STEM_LX1, HEAD_LX1, ly - 25.0, ly + 25.0, -115.0, -34.0)
    for lx in (2750.0, 3400.0, 4050.0, 4700.0):
        f.boxr("beam", "darkmetal", lx - 25.0, lx + 25.0, -1300.0, 1300.0, -115.0, -34.0)
    for lx in (2750.0, 3400.0, 4050.0, 4700.0, 5300.0):
        for ly in (-1300.0, 1300.0):
            pile(f, lx, ly)
    for ly in (-650.0, 0.0, 650.0):
        pile(f, 5350.0, ly)
    for side in (-1.0, 1.0):
        f.boxr("beam_edge", "darkmetal", 0.0, STEM_LX1, side * 445.0 - 25.0, side * 445.0 + 25.0,
               -115.0, -34.0)
        f.boxr("beam_edge", "darkmetal", STEM_LX1, HEAD_LX1 - 8.0, side * 1445.0 - 25.0,
               side * 1445.0 + 25.0, -115.0, -34.0)
    f.boxr("beam_edge", "darkmetal", HEAD_LX1 - 80.0, HEAD_LX1 - 30.0, -HEAD_HALF, HEAD_HALF,
           -115.0, -34.0)
    f.boxr("beam_edge", "darkmetal", STEM_LX1 - 25.0, STEM_LX1 + 25.0,
           -(HEAD_HALF - 55.0), HEAD_HALF - 55.0, -115.0, -34.0)
    for lx in (300.0, 850.0, 1400.0, 1950.0):
        for ly in (-445.0, 445.0):
            pile(f, lx, ly)
    for lx in (2750.0, 3400.0, 4050.0, 4700.0, 5300.0):
        for ly in (-1445.0, 1445.0):
            pile(f, lx, ly)
    for ly in (-1445.0, 1445.0):
        pile(f, STEM_LX1, ly)
    log("pier deck: stem 0..%.0f x %.0f, head %.0f..%.0f x %.0f, top lz 0, piles to the traced seabed"
        % (STEM_LX1, 2 * STEM_HALF, STEM_LX1, HEAD_LX1, 2 * HEAD_HALF))


def rail_x(f, lx0, lx1, ly):
    n = max(1, int(round((lx1 - lx0) / 180.0)))
    for i in range(n + 1):
        f.cylv("rail_post", "steel", lx0 + (lx1 - lx0) * i / n, ly, 0.0, 105.0, 4.0)
    f.boxr("rail_top", "steel", lx0, lx1, ly - 3.5, ly + 3.5, 105.0, 112.0)
    f.boxr("rail_mid", "steel", lx0, lx1, ly - 3.0, ly + 3.0, 55.0, 61.0)
    bump("rail_posts", n + 1)


def rail_y(f, ly0, ly1, lx):
    n = max(1, int(round((ly1 - ly0) / 180.0)))
    for i in range(n + 1):
        f.cylv("rail_post", "steel", lx, ly0 + (ly1 - ly0) * i / n, 0.0, 105.0, 4.0)
    f.boxr("rail_top", "steel", lx - 3.5, lx + 3.5, ly0, ly1, 105.0, 112.0)
    f.boxr("rail_mid", "steel", lx - 3.0, lx + 3.0, ly0, ly1, 55.0, 61.0)
    bump("rail_posts", n + 1)


def build_pier_railings(f):
    for ly in (-STEM_HALF + 15.0, STEM_HALF - 15.0):
        rail_x(f, 0.0, STEM_LX1, ly)
    rail_x(f, STEM_LX1, HEAD_LX1, -HEAD_HALF + 40.0)
    rail_x(f, STEM_LX1, HEAD_LX1, HEAD_HALF - 40.0)
    rail_y(f, -HEAD_HALF, HEAD_HALF, HEAD_LX1 - 45.0)
    rail_y(f, -HEAD_HALF, -STEM_HALF, STEM_LX1 + 15.0)
    rail_y(f, STEM_HALF, HEAD_HALF, STEM_LX1 + 15.0)
    bump("railings")
    log("pier railings: both stem edges and round the whole head, west edge flanking the stem")


def pier_lamp(f, lx, ly):
    f.cylv("lamp_base", "darkmetal", lx, ly, 0.0, 14.0, 17.0)
    f.cylv("lamp_post", "black", lx, ly, 14.0, 306.0, 6.0)
    f.cylv("lamp_collar", "darkmetal", lx, ly, 298.0, 310.0, 9.0)
    f.ell("lamp_globe", "bulb", lx, ly, 322.0, 17.0, 17.0, 19.0, shadow=False)
    f.cylv("lamp_cap", "darkmetal", lx, ly, 338.0, 344.0, 23.0)
    f.cone("lamp_finial", "darkmetal", lx, ly, 356.0, 13.0, 24.0)
    bump("lamps")


def build_pier_lamps(f):
    for lx in (350.0, 1150.0, 1950.0):
        for side in (-1.0, 1.0):
            pier_lamp(f, lx, side * (STEM_HALF - 45.0))
    for ly in (-1300.0, -650.0, 0.0, 650.0, 1300.0):
        pier_lamp(f, HEAD_LX1 - 80.0, ly)
    for lx in (3000.0, 4600.0):
        for side in (-1.0, 1.0):
            pier_lamp(f, lx, side * (HEAD_HALF - 65.0))
    log("pier lamps along the rail: stem pairs, head east edge and head sides (globe lamps, emissive)")


def build_pier_entry_sign(f):
    for side in (-1.0, 1.0):
        f.cylv("sign_base", "darkmetal", 120.0, side * 380.0, 0.0, 12.0, 20.0)
        f.cylv("sign_post", "white", 120.0, side * 380.0, 0.0, 360.0, 9.0)
    f.boxr("sign_panel", "black", 105.0, 145.0, -440.0, 440.0, 295.0, 390.0)
    f.boxr("sign_trim", "white", 102.0, 148.0, -440.0, 440.0, 390.0, 398.0)
    f.boxr("sign_led", "glowwarm", 100.0, 106.0, -420.0, 420.0, 300.0, 307.0, shadow=False)
    f.boxr("sign_led", "glowwarm", 144.0, 150.0, -420.0, 420.0, 300.0, 307.0, shadow=False)
    add_text(f, "pier_entry_w", PIER_NAME, 102.0, 0.0, 342.0, 180.0, 48.0)
    add_text(f, "pier_entry_e", PIER_NAME, 148.0, 0.0, 342.0, 0.0, 48.0)
    bump("entry_signs")
    log("pier entry sign at the root: posts, panel, lit strip, %s on both faces" % PIER_NAME)


# ------------------------------------------------------------------ shared furniture
def bench(f, lx, ly, dyaw):
    """A modern bench facing dyaw (0 = +lx), on the real ParkX meshes (the out_park /
    par_boardwalk recipe): chamfered composite seat/back slats (180 cm long, mesh
    local y along the bench) on chamfered black bar frames. Local u forward, v left."""
    d = math.radians(dyaw)

    def at(u, v, z):
        return (lx + math.cos(d) * u - math.sin(d) * v, ly + math.sin(d) * u + math.cos(d) * v, z)

    def add(key, mesh, mat, u, v, z, sx=1.0, sy=1.0, sz=1.0):
        px, py, _pz = at(u, v, z)
        wx, wy = f.pt(px, py)
        f.b.add(key, mesh, mat, xform(wx, wy, f.oz + z, yaw=f.yaw + dyaw, sx=sx, sy=sy, sz=sz))

    for k in range(5):                       # seat slats, 9 cm wide, 1.5 cm gaps
        add("bench_slat", BENCH_SEAT, MAT["benchslat"], -20.0 + k * 10.5, 0.0, 46.0)
    for k in range(2):                       # back slats (own key: a different mesh)
        add("bench_slat_back", BENCH_BACK, MAT["benchslat"], -26.0, 0.0, 64.0 + k * 11.0)
    for sg in (-1.0, 1.0):
        add("bench_frame", BENCH_BAR, MAT["benchmetal"], 22.0, sg * 80.0, 22.0, 0.04, 0.05, 0.44)
        add("bench_frame", BENCH_BAR, MAT["benchmetal"], -26.0, sg * 80.0, 39.0, 0.04, 0.05, 0.78)
        add("bench_frame", BENCH_BAR, MAT["benchmetal"], -2.0, sg * 80.0, 42.0, 0.52, 0.04, 0.04)
    add("bench_frame", BENCH_BAR, MAT["benchmetal"], -26.0, 0.0, 76.0, 0.035, 1.68, 0.04)
    bump("benches")


def planter(f, lx, ly):
    """A stone planter with soil, one palm and two shrubs (the par_boardwalk recipe)."""
    for (lx0, lx1, ly0, ly1) in (
            (lx - 150.0, lx + 150.0, ly - 150.0, ly - 136.0),
            (lx - 150.0, lx + 150.0, ly + 136.0, ly + 150.0),
            (lx - 150.0, lx - 136.0, ly - 136.0, ly + 136.0),
            (lx + 136.0, lx + 150.0, ly - 136.0, ly + 136.0)):
        f.boxr("planter_wall", "stone", lx0, lx1, ly0, ly1, 0.0, 52.0)
    for (lx0, lx1, ly0, ly1) in (
            (lx - 158.0, lx + 158.0, ly + 136.0, ly + 158.0),
            (lx - 158.0, lx + 158.0, ly - 158.0, ly - 136.0),
            (lx - 158.0, lx - 136.0, ly - 136.0, ly + 136.0),
            (lx + 136.0, lx + 158.0, ly - 136.0, ly + 136.0)):
        f.boxr("planter_cap", "stone", lx0, lx1, ly0, ly1, 52.0, 58.0)
    f.boxr("planter_soil", "soil", lx - 136.0, lx + 136.0, ly - 136.0, ly + 136.0, 42.0, 50.0, shadow=False)
    yaw = float(int(abs(lx) * 7 + abs(ly) * 13) % 360)
    wx, wy = f.pt(lx, ly)
    f.b.add("palm", PALM, None, xform(wx, wy, f.oz + 50.0, yaw=yaw, sx=0.95, sy=0.95, sz=0.95))
    for off in (-75.0, 75.0):
        sx_, sy_ = f.pt(lx + off, ly)
        f.b.add("shrub", SHRUB, None, xform(sx_, sy_, f.oz + 50.0, yaw=yaw + off, sx=0.8, sy=0.8, sz=0.8))
    bump("planters")


def rope_lane(f, posts):
    """Sagging rope segments between consecutive (lx, ly) queue posts (each post a
    steel post on a dark base with a bulb cap), in frame f."""
    for (px, py) in posts:
        f.cylv("queue_post", "steel", px, py, 0.0, 90.0, 5.0)
        f.cylv("queue_base", "darkmetal", px, py, 0.0, 6.0, 13.0)
        f.cylv("queue_cap", "bulb", px, py, 90.0, 94.0, 6.0)
    for i in range(len(posts) - 1):
        (ax, ay), (bx, by) = posts[i], posts[i + 1]
        mid = ((ax + bx) / 2.0, (ay + by) / 2.0, 74.0)
        f.seg("queue_rope", "black", (ax, ay, 88.0), mid, 3.0, shadow=False)
        f.seg("queue_rope", "black", mid, (bx, by, 88.0), 3.0, shadow=False)
    bump("queue_lanes")


def bollard(f, lx, ly):
    """A slim dark path bollard with a warm glowing band under its cap (on the pad)."""
    f.cylv("bollard_body", "darkmetal", lx, ly, 0.0, 64.0, 8.0)
    f.cylv("bollard_band", "glowwarm", lx, ly, 64.0, 71.0, 7.4)
    f.cylv("bollard_cap", "darkmetal", lx, ly, 71.0, 76.0, 9.0)
    bump("bollards")


# ------------------------------------------------------------------ ticket booth
def build_ticket_booth(bf, tag):
    """A ticket booth in its own subframe bf: front faces local +lx, width along ly.
    Solid white body on a dark plinth, glass front and sides, stone counter with
    bottles, lit TICKETS sign over the front, back door. All heights local."""
    f = bf
    f.boxr("booth_plinth", "darkmetal", -164.0, 164.0, -164.0, 164.0, 0.0, 14.0)
    f.boxr("booth_body", "white", -130.0, 130.0, -160.0, 160.0, 0.0, 262.0)
    f.boxr("booth_cap", "white", -170.0, 170.0, -170.0, 170.0, 262.0, 274.0)
    f.boxr("booth_cap_led", "glowwarm", 150.0, 170.0, -160.0, 160.0, 256.0, 262.0, shadow=False)
    # Glass front (front face at +lx) with a stone counter ledge below it.
    f.boxr("booth_glass", "glass", 126.0, 134.0, -120.0, 120.0, 100.0, 220.0)
    f.boxr("booth_counter", "stone", 110.0, 152.0, -140.0, 140.0, 90.0, 102.0)
    f.boxr("booth_counter_led", "glowwarm", 148.0, 153.0, -140.0, 140.0, 84.0, 90.0, shadow=False)
    for ly in (-80.0, 0.0, 80.0):
        f.cylv("booth_bottle", "glass", 131.0, ly, 102.0, 130.0, 6.0)
        f.cylv("booth_bottle", "glass", 131.0, ly, 130.0, 139.0, 2.3)
    # Side glass panes and the back door.
    for side in (-1.0, 1.0):
        f.boxr("booth_side_glass", "glass", -70.0, 70.0,
               min(side * 156.0, side * 164.0), max(side * 156.0, side * 164.0), 110.0, 210.0)
        f.boxc("booth_side_post", "darkmetal", 0.0, side * 162.0, 160.0, 10.0, 8.0, 100.0)
    f.boxr("booth_door", "darkmetal", -134.0, -126.0, -45.0, 45.0, 10.0, 210.0)
    f.boxc("booth_door_handle", "steel", -138.0, 28.0, 105.0, 6.0, 6.0, 6.0)
    # Lit name sign over the front, with a warm strip seated under it.
    f.boxr("booth_sign", "black", 132.0, 142.0, -150.0, 150.0, 234.0, 268.0)
    f.boxr("booth_sign_led", "glowwarm", 138.0, 144.0, -140.0, 140.0, 228.0, 234.0, shadow=False)
    add_text(f, "booth_%s" % tag, "TICKETS", 146.0, 0.0, 251.0, 0.0, 30.0)
    bump("ticket_booths")
    log("ticket booth %s: body, glass front, counter with bottles, lit TICKETS sign" % tag)


# ------------------------------------------------------------------ the carousel horse
def horse(f, hx, hy, yaw_deg, lift, body_key, body_mat, ak):
    """One carousel horse at (hx, hy) in frame-f local coords, facing its tangent
    (yaw_deg). The par_boardwalk job 392 recipe with its photoreal-pass details."""
    ty = math.radians(yaw_deg)
    fx, fy = math.cos(ty), math.sin(ty)      # forward
    lx_, ly_ = -math.sin(ty), math.cos(ty)   # left

    def hp(u, v, w):
        return (hx + fx * u + lx_ * v, hy + fy * u + ly_ * v, w + lift)

    f.ell(body_key + "_body", body_mat, *hp(0.0, 0.0, 150.0), 78.0, 28.0, 34.0, dyaw=yaw_deg)
    f.ell(body_key + "_chest", body_mat, *hp(48.0, 0.0, 152.0), 34.0, 26.0, 32.0, dyaw=yaw_deg)
    f.ell(body_key + "_rump", body_mat, *hp(-48.0, 0.0, 154.0), 36.0, 27.0, 33.0, dyaw=yaw_deg)
    f.seg(body_key + "_neck", body_mat, hp(52.0, 0.0, 165.0), hp(92.0, 0.0, 212.0), 19.0)
    f.ell(body_key + "_head", body_mat, *hp(112.0, 0.0, 222.0), 38.0, 17.0, 21.0, dyaw=yaw_deg)
    f.seg(body_key + "_muzzle", body_mat, hp(98.0, 0.0, 214.0), hp(132.0, 0.0, 202.0), 12.0)
    # A pair of ears (the single centred ear read as a horn) and painted eyes.
    for v in (8.0, -8.0):
        f.seg(body_key + "_ear", body_mat, hp(86.0, v, 234.0), hp(78.0, v, 252.0), 5.0)
        f.ell("horse_eye", "black", *hp(112.0, v * 2.0, 228.0), 4.0, 2.0, 3.0, dyaw=yaw_deg, shadow=False)
    f.seg("horse_mane", "black", hp(86.0, 4.0, 230.0), hp(38.0, 4.0, 182.0), 9.0)
    f.seg("horse_mane", "black", hp(100.0, 0.0, 238.0), hp(88.0, 0.0, 222.0), 7.0)
    # Galloping legs: near pair reaching further than the far pair.
    for (v, fk, fh, bk, bh) in ((17.0, 72.0, 108.0, -72.0, -108.0),
                                (-17.0, 58.0, 88.0, -58.0, -90.0)):
        f.seg(body_key + "_leg", body_mat, hp(42.0, v, 132.0), hp(fk, v, 92.0), 11.0)
        f.seg(body_key + "_leg", body_mat, hp(fk, v, 92.0), hp(fh - 6.0, v, 78.0), 8.0)
        f.boxc("horse_hoof", "black", *hp(fh, v, 74.0), 26.0, 14.0, 12.0, dyaw=yaw_deg)
        f.seg(body_key + "_leg", body_mat, hp(-42.0, v, 132.0), hp(bk, v, 90.0), 11.0)
        f.seg(body_key + "_leg", body_mat, hp(bk, v, 90.0), hp(bh + 6.0, v, 76.0), 8.0)
        f.boxc("horse_hoof", "black", *hp(bh, v, 72.0), 26.0, 14.0, 12.0, dyaw=yaw_deg)
    f.seg("horse_tail", "black", hp(-72.0, 0.0, 168.0), hp(-104.0, 0.0, 138.0), 10.0)
    f.seg("horse_tail", "black", hp(-104.0, 0.0, 138.0), hp(-112.0, 0.0, 102.0), 7.0)
    f.boxc("horse_blanket_%s" % ak, ak, *hp(-2.0, 0.0, 172.0), 82.0, 66.0, 12.0, dyaw=yaw_deg)
    f.boxc("horse_saddle", "black", *hp(-2.0, 0.0, 184.0), 58.0, 44.0, 16.0, dyaw=yaw_deg)


def chariot_bench(f, ang_deg, orbit_r, ak, deck0, bench_w):
    """One bench seat facing the direction of travel (tangent, CCW) at angle ang_deg,
    in a bay of its own (no horse shares it): dark base on the platform top (deck0),
    accent seat and backrest cushion, accent end panels. Width (bench_w) runs
    radially, the way riders sit side by side."""
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    px, py = orbit_r * ca, orbit_r * sa
    fx, fy = -sa, ca                       # forward (tangent, CCW)
    dyaw = ang_deg + 90.0
    f.boxc("chariot_base", "darkmetal", px, py, deck0 + 22.0, 40.0, bench_w - 20.0, 44.0, dyaw=dyaw)
    f.boxc("chariot_seat", "gelwhite", px, py, deck0 + 50.0, 48.0, bench_w, 12.0, dyaw=dyaw)
    bx, by = px - fx * 24.0, py - fy * 24.0
    f.boxc("chariot_back", ak, bx, by, deck0 + 79.0, 10.0, bench_w, 58.0, dyaw=dyaw)
    f.boxc("chariot_backframe", "darkmetal", bx - fx * 6.0, by - fy * 6.0, deck0 + 79.0,
           4.0, bench_w, 62.0, dyaw=dyaw)
    for sg in (-1.0, 1.0):
        ex, ey = px + sg * (bench_w / 2.0 - 7.0) * ca, py + sg * (bench_w / 2.0 - 7.0) * sa
        f.boxc("chariot_end_%s" % ak, ak, ex, ey, deck0 + 68.0, 44.0, 10.0, 36.0, dyaw=dyaw)
    bump("chariot_benches")


def ang_diff(a, b):
    """Smallest absolute difference between angles a and b, degrees."""
    return abs((a - b + 180.0) % 360.0 - 180.0)


def build_carousel(cf, spec):
    """One domed carousel in frame cf (origin at the ride centre, on the ground the
    platform stands on). spec keys: platform_r, canopy_r, canopy_base, cone_h,
    dome_rx, dome_rz, core_r, mirror_r, mirror_z0, mirror_z1, bay_count, orbit_r,
    bench_angles (bay angles holding chariot benches instead of horses), bench_w,
    entry_deg (angle the entry step sits at), name, sign_size, tag, accent."""
    R = spec["platform_r"]
    canopy_r = spec["canopy_r"]
    base_z = spec["canopy_base"]
    deck0 = 26.0                       # platform top disc top
    ak = spec["accent"]
    ak2 = "teal" if ak == "coral" else "coral"
    # Stone apron disc under the platform (its top is 6 cm over the ground, never
    # coplanar with the platform side or top).
    cf.cylv("car_apron", "stone", 0.0, 0.0, 0.0, 6.0, R + 320.0)
    # Platform: dark cylinder with a lighter deck disc on top.
    cf.cylv("car_platform", "black", 0.0, 0.0, 0.0, 20.0, R)
    cf.cylv("car_top", "deck_b", 0.0, 0.0, 20.0, deck0, R - 22.0)
    # Entry step at entry_deg.
    ea = math.radians(spec["entry_deg"])
    ex, ey = math.cos(ea), math.sin(ea)
    sx_c, sy_c = (R + 35.0) * ex, (R + 35.0) * ey
    cf.boxc("car_step", "stone", sx_c, sy_c, 6.5, 70.0, 340.0, 13.0, dyaw=spec["entry_deg"])
    # Mirrored centre: white core, eight mirror panels with dark mullions between,
    # a glow ring and the accent crown above them.
    core_r = spec["core_r"]
    cf.cylv("car_core", "white", 0.0, 0.0, deck0, spec["mirror_z1"] + 30.0, core_r)
    mz0, mz1 = spec["mirror_z0"], spec["mirror_z1"]
    panel_w = 2.0 * math.pi * spec["mirror_r"] / 8.0 - 12.0
    for k in range(8):
        a_deg = k * 45.0
        a = math.radians(a_deg)
        px, py = spec["mirror_r"] * math.cos(a), spec["mirror_r"] * math.sin(a)
        cf.boxc("car_mirror", "mirror", px, py, (mz0 + mz1) / 2.0, 12.0, panel_w, mz1 - mz0,
                dyaw=a_deg + 90.0)
        ma = math.radians(a_deg + 22.5)
        cf.boxc("car_mullion", "darkmetal", (spec["mirror_r"]) * math.cos(ma),
                (spec["mirror_r"]) * math.sin(ma), (mz0 + mz1) / 2.0, 16.0, 10.0, mz1 - mz0 + 20.0,
                dyaw=a_deg + 22.5)
    cf.cylv("car_glowring", "glowwarm", 0.0, 0.0, mz1, mz1 + 12.0, spec["mirror_r"] + 18.0)
    cf.cylv("car_crown", ak, 0.0, 0.0, mz1 + 12.0, base_z - 32.0, spec["mirror_r"] + 14.0)
    cf.cylv("car_hub", "steel", 0.0, 0.0, base_z - 32.0, base_z, core_r - 20.0)
    # Domed canopy: teal cone skirt, ellipsoid dome cap on the apex (lower half
    # inside the solid cone), radial arms, valance ring, perimeter bulbs, finial.
    cone_h = spec["cone_h"]
    cf.cone("car_canopy", "teal", 0.0, 0.0, base_z + cone_h / 2.0, canopy_r, cone_h)
    apex_z = base_z + cone_h
    dome_cz = apex_z - 20.0
    cf.ell("car_dome", "teal", 0.0, 0.0, dome_cz, spec["dome_rx"], spec["dome_rx"], spec["dome_rz"])
    cf.cylv("car_valance_ring", "darkmetal", 0.0, 0.0, base_z - 13.0, base_z, canopy_r)
    for k in range(8):
        a = math.radians(k * 45.0 + 22.5)
        cf.seg("car_arm", "steel", (0.0, 0.0, base_z - 10.0),
               ((canopy_r - 25.0) * math.cos(a), (canopy_r - 25.0) * math.sin(a), base_z + 5.0), 5.0)
    val_w = 2.0 * math.pi * canopy_r / 16.0 - 30.0
    for k in range(16):
        a_deg = k * 22.5
        a = math.radians(a_deg)
        key = "car_valance_%s" % ak if k % 2 == 0 else "car_valance_white"
        mk = ak if k % 2 == 0 else "white"
        cf.boxc(key, mk, (canopy_r - 5.0) * math.cos(a), (canopy_r - 5.0) * math.sin(a),
                base_z - 28.0, 8.0, val_w, 30.0, dyaw=a_deg)
    for k in range(16):
        a = math.radians(k * 22.5)
        cf.ell("car_bulb", "bulb", (canopy_r + 10.0) * math.cos(a), (canopy_r + 10.0) * math.sin(a),
               base_z - 48.0, 10.0, 10.0, 10.0, shadow=False)
    dome_top = dome_cz + spec["dome_rz"]
    cf.cylv("car_finial_post", "steel", 0.0, 0.0, dome_top - 12.0, dome_top + 24.0, 6.0)
    cf.ell("car_finial", ak, 0.0, 0.0, dome_top + 38.0, 16.0, 16.0, 16.0)
    # Horses on poles with crank arms, staggered in height, in their own bays; the
    # bench bays hold chariot benches instead, so no horse nose reaches into a bench.
    n_bays = spec["bay_count"]
    step_deg = 360.0 / n_bays
    bench_angles = spec["bench_angles"]
    n = 0
    for k in range(n_bays):
        a_deg = k * step_deg + 10.0
        if any(ang_diff(a_deg, b_deg) < 1.0 for b_deg in bench_angles):
            continue
        a = math.radians(a_deg)
        hx, hy = spec["orbit_r"] * math.cos(a), spec["orbit_r"] * math.sin(a)
        lift = 22.0 * math.sin(math.radians(k * 90.0))
        body_key = "horse_w" if k % 2 == 0 else "horse_g"
        body_mat = "gelwhite" if k % 2 == 0 else "gelgrey"
        hak = ak if k % 2 == 0 else ak2
        cf.cylv("car_pole", "steel", hx, hy, deck0, base_z - 6.0, 7.0)
        cf.seg("car_crank", "steel", (hx, hy, base_z - 6.0), (0.0, 0.0, base_z - 14.0), 5.0)
        horse(cf, hx, hy, a_deg + 90.0, lift, body_key, body_mat, hak)
        bump("carousel_horses")
        n += 1
    n_benches = 0
    for i, b_deg in enumerate(bench_angles):
        chariot_bench(cf, b_deg, spec["orbit_r"], ak if i % 2 == 0 else ak2, deck0, spec["bench_w"])
        n_benches += 1
    # Platform rail ring with a gap at the entry: posts every 15 degrees outside
    # the gap, rails only between neighbouring posts (never across the gap).
    rail_r = R + 95.0
    tops = []
    for k in range(24):
        a_deg = k * 15.0
        if ang_diff(a_deg, spec["entry_deg"]) < 24.0:
            continue
        a = math.radians(a_deg)
        px, py = rail_r * math.cos(a), rail_r * math.sin(a)
        tops.append((a_deg, px, py))
    for (a_deg, px, py) in tops:
        if ang_diff(a_deg, spec["entry_deg"] + 30.0) < 1.0 or ang_diff(a_deg, spec["entry_deg"] - 30.0) < 1.0:
            continue  # the thicker sign posts stand on this spot (below); do not duplicate them
        cf.cylv("car_rail_post", "steel", px, py, 0.0, 126.0, 3.5)
    for i in range(len(tops)):
        a0, x0, y0 = tops[i]
        a1, x1, y1 = tops[(i + 1) % len(tops)]
        if (a1 - a0) % 360.0 > 20.0:
            continue
        cf.seg("car_rail_top", "steel", (x0, y0, 126.0), (x1, y1, 126.0), 3.0)
        cf.seg("car_rail_mid", "steel", (x0, y0, 76.0), (x1, y1, 76.0), 2.5)
    # Name sign arched over the entry gap on two posts at the rail ends (the rail
    # posts at entry+-30 deg, upgraded to thicker white posts), readable from both
    # sides: panel tangential at the entry angle, spanning post to post.
    pcx, pcy = rail_r * ex, rail_r * ey
    for sg in (-1.0, 1.0):
        sa = math.radians(spec["entry_deg"] + sg * 30.0)
        cf.cylv("car_sign_post", "white", rail_r * math.cos(sa), rail_r * math.sin(sa),
                0.0, 292.0, 7.0)
    panel_w = rail_r + 40.0                # chord between the +-30 deg posts, plus a small overhang
    cf.boxc("car_sign", "black", pcx, pcy, 254.0, 24.0, panel_w, 76.0, dyaw=spec["entry_deg"])
    cf.boxc("car_sign_trim", ak, pcx, pcy, 297.0, 28.0, panel_w, 10.0, dyaw=spec["entry_deg"])
    add_text(cf, "car_%s_out" % spec["tag"], spec["name"], pcx + 16.0 * ex, pcy + 16.0 * ey,
             254.0, spec["entry_deg"], spec["sign_size"])
    add_text(cf, "car_%s_in" % spec["tag"], spec["name"], pcx - 16.0 * ex, pcy - 16.0 * ey,
             254.0, spec["entry_deg"] + 180.0, spec["sign_size"])
    bump("carousels")
    log("carousel %s: platform r %.0f, %d horses on poles, %d chariot benches, mirrored "
        "centre, domed canopy with bulbs, entry at %.0f deg, sign %s"
        % (spec["tag"], R, n, n_benches, spec["entry_deg"], spec["name"]))


PIER_SPEC = {
    "platform_r": 620.0, "canopy_r": 690.0, "canopy_base": 335.0, "cone_h": 190.0,
    "dome_rx": 400.0, "dome_rz": 210.0, "core_r": 150.0, "mirror_r": 156.0,
    "mirror_z0": 70.0, "mirror_z1": 260.0, "bay_count": 12, "orbit_r": 500.0,
    "bench_angles": (100.0, 280.0), "bench_w": 180.0,
    "entry_deg": 180.0, "name": PIER_CAR_NAME, "sign_size": 30.0, "tag": "pier",
    "accent": "coral",
}
PLAZA_SPEC = {
    "platform_r": 450.0, "canopy_r": 520.0, "canopy_base": 305.0, "cone_h": 150.0,
    "dome_rx": 300.0, "dome_rz": 170.0, "core_r": 115.0, "mirror_r": 121.0,
    "mirror_z0": 60.0, "mirror_z1": 235.0, "bay_count": 8, "orbit_r": 355.0,
    "bench_angles": (10.0, 190.0), "bench_w": 160.0,
    "entry_deg": 270.0, "name": PLAZA_CAR_NAME, "sign_size": 28.0, "tag": "plaza",
    "accent": "teal",
}


# ------------------------------------------------------------------ pier site build
def build_pier_site(bt, cy, top):
    f = Frame(bt, ROOT_X, cy, top, 0.0)
    build_pier_deck(f)
    build_pier_railings(f)
    build_pier_lamps(f)
    build_pier_entry_sign(f)
    # The carousel, in its own frame centred on the head.
    cf = f.sub(CAR_LX, 0.0)
    build_carousel(cf, PIER_SPEC)
    # Ticket booth north of the entry path, front facing south (-ly in pier coords:
    # subframe yaw -90 puts local +lx to the south, local +ly to the east).
    bf = f.sub(2700.0, 900.0, yaw=-90.0)
    build_ticket_booth(bf, "pier")
    # Rope queue: south from the booth front, then east along the entry axis to the step.
    rope_lane(f, [(2540.0, 720.0), (2540.0, 350.0), (2540.0, 120.0)])
    rope_lane(f, [(2860.0, 720.0), (2860.0, 350.0), (2860.0, 180.0), (3080.0, 170.0)])
    rope_lane(f, [(2540.0, 120.0), (2750.0, -170.0), (3080.0, -170.0)])
    # Furniture on the head, clear of the carousel rail ring (r 715 about lx 3800).
    bench(f, 4950.0, -1200.0, 0.0)
    bench(f, 4950.0, 1200.0, 0.0)
    bench(f, 3800.0, -1450.0, 90.0)
    bench(f, 3800.0, 1450.0, 270.0)
    bench(f, 2750.0, -1200.0, 90.0)
    planter(f, 5050.0, -1450.0)
    planter(f, 5050.0, 1450.0)
    add_light(f, "pier_entry", 300.0, 0.0, 300.0, 70.0, 1100.0)
    add_light(f, "pier_carousel", CAR_LX, 0.0, 320.0, 90.0, 1300.0)
    add_light(f, "pier_booth", 2700.0, 900.0, 260.0, 55.0, 900.0)
    add_light(f, "pier_head", 5000.0, 0.0, 280.0, 55.0, 1000.0)
    log("pier carousel site built: centre y %.0f, deck top %.2f, carousel at lx %.0f"
        % (cy, top, CAR_LX))


# ------------------------------------------------------------------ plaza site build
def build_plaza_site(bt, site):
    (_dist, name, cx, cy, glo, ghi, pad_top) = site
    pf = Frame(bt, cx, cy, pad_top, 0.0)
    bottom_local = (glo - 100.0) - pad_top
    # Grass apron under the pad (top 3 cm below the pad top, edges buried in the
    # traced ground), then the stone pad slab standing on the lowest ground.
    pf.boxr("plaza_grass", "grass", -1750.0, 1750.0, -1750.0, 1750.0, bottom_local, -3.0, shadow=False)
    pf.boxr("plaza_pad", "stone", -PAD_HALF, PAD_HALF, -PAD_HALF, PAD_HALF, bottom_local + 20.0, 0.0, shadow=False)
    # Kerb ring on the pad edge (16 cm proud), with a gap at the south entry.
    pf.boxr("plaza_kerb", "deck_b", -PAD_HALF, PAD_HALF, PAD_HALF - 120.0, PAD_HALF, 0.0, 16.0)
    pf.boxr("plaza_kerb", "deck_b", -PAD_HALF, -220.0, -PAD_HALF, -PAD_HALF + 120.0, 0.0, 16.0)
    pf.boxr("plaza_kerb", "deck_b", 220.0, PAD_HALF, -PAD_HALF, -PAD_HALF + 120.0, 0.0, 16.0)
    for side in (-1.0, 1.0):
        pf.boxr("plaza_kerb", "deck_b", side * PAD_HALF - 120.0 if side > 0 else -PAD_HALF,
                PAD_HALF if side > 0 else side * PAD_HALF + 120.0,
                -PAD_HALF + 120.0, PAD_HALF - 120.0, 0.0, 16.0)
    # The carousel itself (its own stone apron disc is part of build_carousel).
    build_carousel(pf, PLAZA_SPEC)
    # Ticket booth south of the ride, front facing north (+ly: subframe yaw 90).
    bf = pf.sub(0.0, -1150.0, yaw=90.0)
    build_ticket_booth(bf, "plaza")
    # Straight rope queue from the booth front to the south entry step.
    rope_lane(pf, [(-180.0, -950.0), (-180.0, -750.0), (-180.0, -580.0)])
    rope_lane(pf, [(180.0, -950.0), (180.0, -750.0), (180.0, -580.0)])
    # Benches at the pad corners facing the ride, palm planters mid east/west edges,
    # bollards at the corners.
    for (bx, by) in ((-1250.0, -1250.0), (1250.0, -1250.0), (-1250.0, 1250.0), (1250.0, 1250.0)):
        bench(pf, bx, by, math.degrees(math.atan2(-by, -bx)))
    planter(pf, 1250.0, 0.0)
    planter(pf, -1250.0, 0.0)
    for (bx, by) in ((-1420.0, -1420.0), (1420.0, -1420.0), (-1420.0, 1420.0), (1420.0, 1420.0)):
        bollard(pf, bx, by)
    add_light(pf, "plaza_carousel", 0.0, 0.0, 300.0, 85.0, 1200.0)
    add_light(pf, "plaza_booth", 0.0, -1150.0, 250.0, 50.0, 850.0)
    add_light(pf, "plaza_north", 0.0, 1250.0, 220.0, 45.0, 900.0)
    log("plaza carousel site built on block %s: pad top %.2f, ground %.1f..%.1f"
        % (name, pad_top, glo, ghi))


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
    log("lights: %d warm/cool point lights (no shadows)" % n)


# ------------------------------------------------------------------ run
def run():
    global WORLD, WATER_IGNORE, CLEAR
    log("par_carousels: start (prefix %s, folder %s)" % (P, FOLDER))

    # Verify every reused asset exists before touching the level, so a missing mesh or
    # material leaves a previous build of this job intact (RULES.md checklist 8).
    missing = []
    for key, path in REUSED.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path) or unreal.load_asset(path) is None:
            missing.append("%s: %s" % (key, path))
    for path, what in ((PALM, "palm mesh"), (SHRUB, "shrub mesh"), (BENCH_SEAT, "bench seat mesh"),
                       (BENCH_BACK, "bench back mesh"), (BENCH_BAR, "bench bar mesh"),
                       (CUBE, "cube"), (CYL, "cylinder"), (SPHERE, "sphere"), (CONE, "cone")):
        if not unreal.EditorAssetLibrary.does_asset_exist(path) or unreal.load_asset(path) is None:
            missing.append("%s: %s" % (what, path))
    if missing:
        raise RuntimeError("missing assets on main (RULES.md checklist 8): " + ", ".join(missing))

    # Idempotent cleanup: only this job's own prefix is ever destroyed.
    prior = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        eas.destroy_actor(a)
    log("destroyed %d old %s* actors (only %s* actors are ever destroyed; nothing is hidden)" % (len(prior), P, P))

    build_materials()

    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    WATER_IGNORE = [a for a in eas.get_all_level_actors() if "water" in a.get_actor_label().lower()]
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    pier = find_pier_site()
    plaza = find_plaza_site()
    if pier is None and plaza is None:
        log("NO SITE: no pier candidate and no plaza block passed every check; nothing built")
        return False

    bt = Batch()
    built = []
    if pier is not None:
        cy, top = pier
        CLEAR.claim(ROOT_X, ROOT_X + STEM_LX1, cy - STEM_HALF, cy + STEM_HALF, top - 700.0, top + 400.0)
        CLEAR.claim(ROOT_X + STEM_LX1, ROOT_X + HEAD_LX1, cy - HEAD_HALF, cy + HEAD_HALF, top - 700.0, top + 800.0)
        log("pier site claimed: stem x %.0f..%.0f y %.0f..%.0f; head x %.0f..%.0f y %.0f..%.0f"
            % (ROOT_X, ROOT_X + STEM_LX1, cy - STEM_HALF, cy + STEM_HALF,
               ROOT_X + STEM_LX1, ROOT_X + HEAD_LX1, cy - HEAD_HALF, cy + HEAD_HALF))
        snap = bt.snapshot()
        n_texts, n_lights = len(TEXTS), len(LIGHTS)
        cnt_before = dict(CNT)
        try:
            build_pier_site(bt, cy, top)
            built.append("pier carousel at y %.0f" % cy)
        except Exception:  # noqa: BLE001
            bt.rollback(snap)
            del TEXTS[n_texts:]
            del LIGHTS[n_lights:]
            CNT.clear()
            CNT.update(cnt_before)
            log("pier site: builder failed, its pieces were dropped:\n" + traceback.format_exc()[-1500:])
    if plaza is not None:
        (_dist, name, cx, cy, glo, ghi, pad_top) = plaza
        CLEAR.claim(cx - PAD_HALF, cx + PAD_HALF, cy - PAD_HALF, cy + PAD_HALF, glo - 120.0, ghi + 760.0)
        log("plaza site claimed: block %s pad x %.0f..%.0f y %.0f..%.0f"
            % (name, cx - PAD_HALF, cx + PAD_HALF, cy - PAD_HALF, cy + PAD_HALF))
        snap = bt.snapshot()
        n_texts, n_lights = len(TEXTS), len(LIGHTS)
        cnt_before = dict(CNT)
        try:
            build_plaza_site(bt, plaza)
            built.append("plaza carousel on block %s" % name)
        except Exception:  # noqa: BLE001
            bt.rollback(snap)
            del TEXTS[n_texts:]
            del LIGHTS[n_lights:]
            CNT.clear()
            CNT.update(cnt_before)
            log("plaza site: builder failed, its pieces were dropped:\n" + traceback.format_exc()[-1500:])

    actors, instances = bt.flush()
    bump("ism_actors", actors)
    bump("instances", instances)
    spawn_texts()
    spawn_lights()
    if not built:
        log("par_carousels: NO SITE BUILT (both builders dropped their pieces); see failures above")
        return False
    log("par_carousels: done: built %s; %d ISM actors, %d instances, %d signs, %d lights, "
        "%d is_clear refusals during the site searches"
        % ("; ".join(built), actors, instances, len(TEXTS), len(LIGHTS), CLEAR.skipped))
    log("counts: %s" % (dict(sorted(CNT.items()))))
    log("nothing hidden, nothing moved, nothing removed except pcarx_* actors from the previous run; "
        "the bay rail still crosses the pier root as it crosses the two bay piers (PC opens a gate)")
    return True


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
    try:
        unreal.log("PCARX FAILED\n" + traceback.format_exc()[-2500:])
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
