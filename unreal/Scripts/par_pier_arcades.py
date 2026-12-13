"""756 par_pier_arcades (label prefix ppacx_, folder City/Paradise/PierArcades).

SWARM.md table row 756, word for word:
    "Pier arcades and rides: a pier with an arcade hall, a small drop tower,
    games stalls, a bar at the end | `ppacx_` | `City/Paradise/PierArcades` | | open"

Governing section "### Passes on 662-711 and paradise layer 6 (717-758, Dec 13)",
word for word in substance: "739-758 are add-only hangouts for every family, with
the same rules as 697-716: own prefix and folder, `city_clear.Clearance` before
every piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing,
invented names, no people, no real brands, no browns on furniture, never Ryan's
tower, clear of every earlier job's pieces. ... Anything in the bay stays clear of
every boat lane. Every RULES.md pass holds. No final pass." Plus the City
build-out rules in RULES.md (additions only; one `Clearance` at the start, check
before placing, claim after; stand on traced ground; never save; destroy only
your own prefix) and Ryan's Dec 13 utopia rule, word for word: "We need to
remember this needs to be utopia. Tons of places to hang out like clubs, bars,
pubs, lounges rooftop views (like Athens!). Dubai + Vegas + Miami + bougie
Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out
and enjoy the ambiance of that place while talking to others. This is a
virtual world!" A pier arcade hall you can walk into, prize stalls, a drop
tower to queue for and a bar at the end of the pier is exactly that layer.

What it builds and where (runtime-checked, nothing guessed in advance): ONE
pier off the east pad's west waterfront (bay_slab_e, x 24000..40000,
y -10000..12000 - the Neon District pad of jobs 42-44, the same face the two
sunset piers of job 639 run west from), on the open north stretch of that face.
Stem lx 0..3000 (30 m out over the water), 10 m wide; rectangular head
lx 3000..5800, 24 m across; deck top PT 140 cm over the bay water (z -3750),
the par_sunset_piers / par_overwater_dining deck height. The centre cy is found
at run time from a fixed candidate list along the face (y 10400 first, then
11000, 9800, 11400, 9200, 8600, then two southern fallbacks); a candidate is
refused, with the reason logged, when the traced root ground on the waterfront
walk is not flat at coping height, the traced floor under stem/head is not open
water, any footprint sample is inside the River Walk keep-out or the north-east
ship-channel wedge, the stem/head rectangle touches the canal-mouth corridor,
the three par_island_clubs islands, the four par_party_barges, the port search
water, or the preferred footprints of job 639's two piers, or city_clear reports
the stem, head, hall, drop tower, bar or entry-sign box blocked
(allow_water=True, the over-water precedent: the coarse bay-water plan
rectangle is waived, real obstacles are not). The first candidate that passes
every check wins and is claimed; if none passes, nothing is built.
Local frame (the par_sunset_piers recipe): origin at (24000, cy) on the slab's
west face, yaw 180, +lx west over the water, +ly south along the shore (world
-y), lz up from the deck top PT.

Layout on the pier (all inside the checked stem/head boxes):
  - deck: grey composite planks (new M_Ppacx deck materials in this job's
    folder - no brown wood) on a dark substrate with steel edge fascia,
    transverse and edge beams and steel piles run down to the traced seabed;
    a root landing at traced walk height with four steps up to the plateau.
  - six prize-game stalls lining the stem (RING TOSS, DUCK POND, BALLOON POP
    south side, TIN CAN ALLEY, PRIZE WHEEL, HOOK A DUCK north side; skill games
    with prizes only, no gambling wording), fronts facing the centre walkway:
    counter with a stone top, prize shelves with wrapped prize boxes and balls,
    hanging prizes, a striped sloped canopy on corner posts, a lit name sign
    and game props (bottles with necks, ring stacks) on the counter. The stem
    rails are segmented around the stall bays so no rail runs through a stall.
  - arcade hall on the head's north side ("TIDELINE ARCADE"): a walk-in hall
    16 x 7 m, stone floor, white back/end walls with exterior battens, a full
    glass front (kick panel, panes seated on it, dark mullions, header band)
    with an open double-width doorway in the middle, a lit name sign over the
    glass, a flat roof slab with parapet, coping and set-back plant. Inside,
    seen through the glass: two facing rows of arcade cabinets (17 a row;
    bodies, glowing screens, marquee strips, control panels, coin doors) with
    a shared standing aisle between them, a prize counter with shelves of
    prizes at the east end, and warm/cool interior light.
  - small drop tower ("PELICAN DROP") at the head's south-west: tapered
    four-post lattice (18.3 m to the cap) with ring frames, alternating face
    braces, footings, a centre mast, a ten-seat carriage parked at loading
    height (seats, backs, harnesses, footboards), a crown sign facing the
    plaza, a square fence with a gate on the plaza side, a queue pen with
    rails, an operator booth with a window to the tower, and bollard lights.
  - bar at the far (west) end of the head, offset north ("LAST LIGHT BAR"):
    back cabinet with a teal lit panel, bottle shelves with necked bottles and
    a menu board, a counter with a stone top, stools and a foot rail on the
    customer (plaza) side, counter props, a slatted pergola roof on four posts
    (the west posts stand clear of the cabinet, the east posts flange through
    the counter top), an LED strip under the front beam and a lit name sign
    facing the plaza.
  - dressing: entry sign at the root ("GLOW PIER" on both faces), globe lamps
    along the rails with festoon strings across the stem, four benches on the
    real ParkX slat meshes facing out over the water, two palm planters at the
    head's west corners, litter bins, bollard lights and eight warm/cool
    shadowless point lights.
Invented names only, no people, no real brands, no browns (grey composite deck,
white, steel, dark metal, teal/coral canvas, glowing cabinet screens).
Instanced: one ISM actor per part+material. New materials (deck tones, coral,
four cabinet-screen glows) go in /Game/City/Paradise/PierArcades; every reused
mesh/material path was verified under unreal/Content/ on this branch and is
re-checked at run time before any ppacx_* actor is destroyed, so a missing
asset leaves a previous build intact.
Safety: the ONLY actors ever destroyed are ppacx_* from a previous run of this
script; nothing existing is moved, hidden, re-materialled or deleted, and
nothing is hidden by this job. The waterfront rail round the east pad's edge
still crosses the pier root exactly as it crosses the bay piers and job 639's
piers (the PC opens a gate there; this script touches nothing existing).

Run in the live editor (PC session only):
    py "Scripts/par_pier_arcades.py"
Log: par_pier_arcades.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Bay water z -3750 (tower_city_bay.WZ); pier deck top
140 cm over it. Root walk top traced at run time (band -3726..-3712).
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

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "ppacx_"
FOLDER = "City/Paradise/PierArcades"
GAME = "/Game/City/Paradise/PierArcades"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt" if "__file__" in globals() else None

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

WZ = -3750.0                 # bay water surface (tower_city_bay.WZ)
PT = WZ + 140.0              # pier deck top: 1.4 m over the water
ROOT_X = 24000.0             # east pad slab west face; the pier starts here and runs west
PAD_Y = (-10000.0, 12000.0)  # bay_slab_e y range (root landing must land on it)
ROOT_G_BAND = (-3726.0, -3712.0)   # traced walk/coping top band (sunset piers recipe)

STEM_HALF = 500.0            # stem half width (10 m stem)
STEM_LX1 = 3000.0            # stem runs lx 0..3000 off the slab face
HEAD_LX1 = 5800.0            # head west edge: world x 18200 at most
HEAD_HALF = 1200.0           # head half width (24 m across)

PIER_NAME = "GLOW PIER"
HALL_NAME = "TIDELINE ARCADE"
DROP_NAME = "PELICAN DROP"
BAR_NAME = "LAST LIGHT BAR"

# Arcade hall footprint (local): lx 3300..4900, ly -1150 (back, north) .. -450
# (glass front facing the plaza). Drop tower centre (local) on the head's
# south-west; bar at the west end offset north (lx 4950..5700, ly -650..-50).
HALL = (3300.0, 4900.0, -1150.0, -450.0)
DROP_C = (4900.0, 750.0)
DROP_TOP_Z = 1750.0

# Candidate pier centres (world y) along the east pad's west waterfront, tried
# in order: the open north stretch first (clear of job 639's pier at y 8200 and
# the HARBOUR LIGHT barge at y 4300..6700), then fallback centres that the
# exclusions / Clearance will judge on the day.
CANDIDATES = (10400.0, 11000.0, 9800.0, 11400.0, 9200.0, 8600.0, -9100.0, -5500.0)

# Hard exclusion rectangles (world x0, x1, y0, y1): the canal mouth west of the
# pad, the three par_island_clubs islands and four par_party_barges (job 639's
# expanded set), the port search water, and job 639's two sunset piers at their
# preferred centres (stem+platform, expanded).
EXCL_RECTS = [
    ("canal mouth", 18500.0, 24250.0, -2100.0, 2100.0),
    ("SOLSTICE CAY island", 11950.0, 18050.0, -7800.0, -3200.0),
    ("PALMIRA CAY island", 16950.0, 23050.0, -3800.0, 800.0),
    ("CORALINE CAY island", 18450.0, 24550.0, 1200.0, 5800.0),
    ("NEON TIDE barge", 19900.0, 24100.0, 1300.0, 3700.0),
    ("VELVET CURRENT barge", 18400.0, 22600.0, -4700.0, -2300.0),
    ("GOLDEN WAKE barge", 19900.0, 24100.0, -8700.0, -6300.0),
    ("HARBOUR LIGHT barge", 18400.0, 22600.0, 4300.0, 6700.0),
    ("port search water", 11700.0, 22300.0, 13700.0, 30300.0),
    ("job 639 sunset pier north preferred", 19000.0, 24250.0, 7400.0, 9000.0),
    ("job 639 sunset pier south preferred", 19000.0, 24250.0, -6300.0, -4700.0),
]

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
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "benchslat": "/Game/Bay/ParkDetail/M_ParkX_BenchSlat",
    "benchmetal": "/Game/Bay/ParkDetail/M_ParkX_BlackMetal",
    "paint_graphite": "/Game/City/Traffic/M_Traf_Paint_graphite",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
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
    print("[ppacx] " + str(msg))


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
            raise ValueError(f"ppacx part {key} mixes meshes")
        if e[1] is not mat:
            raise ValueError(f"ppacx part {key} mixes materials")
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
    """Local frame: lx west over the water (world -x), ly south along the shore
    (world -y), lz up from the plateau deck top PT. Built at yaw 180."""

    def __init__(self, bt, ox, oy, oz, yaw=180.0):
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


def add_text(f, label, text, lx, ly, lz, face_deg, size):
    """face_deg is the local direction the lettering faces: 0 = +lx (west, out
    over the water), 90 = +ly (south along the shore), 180 = -lx (back toward
    the pad / plaza), -90 = -ly (north along the shore)."""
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
    # Grey composite decking (no saturated brown: the city no-browns rule), two
    # close tones hashed per plank segment so no stripe runs the pier's length.
    MAT["deck_a"] = make_mat("M_Ppacx_DeckA", (0.33, 0.34, 0.35), rough=0.85)
    MAT["deck_b"] = make_mat("M_Ppacx_DeckB", (0.24, 0.25, 0.27), rough=0.85)
    MAT["deck_dark"] = make_mat("M_Ppacx_DeckDark", (0.08, 0.08, 0.09), rough=0.9, metal=0.2)
    MAT["coral"] = make_mat("M_Ppacx_Coral", (0.52, 0.15, 0.10), rough=0.6)
    # Cabinet screen glows (emissive, so the hall reads lit through its glass).
    MAT["scr_teal"] = make_mat("M_Ppacx_ScreenTeal", (0.10, 0.50, 0.55), rough=0.4, emit=1.4)
    MAT["scr_pink"] = make_mat("M_Ppacx_ScreenPink", (0.55, 0.15, 0.35), rough=0.4, emit=1.4)
    MAT["scr_amber"] = make_mat("M_Ppacx_ScreenAmber", (0.60, 0.35, 0.08), rough=0.4, emit=1.3)
    MAT["scr_cool"] = make_mat("M_Ppacx_ScreenCool", (0.35, 0.45, 0.60), rough=0.4, emit=1.2)
    bump("materials_made", 8)
    log(f"materials: {CNT.get('materials_reused', 0)} reused from main, 8 made in {GAME}")


# ------------------------------------------------------------------ seabed (piles)
def _trace_floor(x, y):
    """Floor height with the water surface actors ignored (the par_boardwalk recipe)."""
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


def pile(f, lx, ly, top_lz=-34.0):
    """One steel pile from the traced seabed up to a substrate underside at top_lz."""
    wx, wy = f.pt(lx, ly)
    zb = seabed_at(wx, wy)
    f.cylv("pile", "steel", lx, ly, zb - 60.0 - f.oz, top_lz, 24.0)
    bump("piles")


# ------------------------------------------------------------------ site search
def footprint_points(cy):
    """Sample points over the stem and head (keep-out and ship-channel tests)."""
    pts = []
    for lx in (100.0, 900.0, 1700.0, 2500.0, 2950.0):
        for ly in (-STEM_HALF, 0.0, STEM_HALF):
            pts.append((ROOT_X - lx, cy - ly))
    for lx in (3100.0, 3900.0, 4700.0, 5500.0, 5750.0):
        for ly in (-HEAD_HALF, -600.0, 0.0, 600.0, HEAD_HALF):
            pts.append((ROOT_X - lx, cy - ly))
    return pts


def check_candidate(cy):
    """(True, gz) when a pier centred at cy fits, else (False, reason). gz is the
    traced root-landing top on the waterfront walk (the steps rise from there)."""
    if cy - STEM_HALF < PAD_Y[0] + 100.0 or cy + STEM_HALF > PAD_Y[1] - 100.0:
        return False, "pier root runs off the east pad"
    # Root ground: flat, dry waterfront walk at coping height (never a guessed z).
    samples = [(24250.0, cy - 250.0), (24250.0, cy + 250.0),
               (24450.0, cy - 250.0), (24450.0, cy + 250.0)]
    zs = []
    for (x, y) in samples:
        z = CLEAR.ground(x, y, -3400.0)   # trace from just above the walk, never from the sky
        if z is None:
            return False, f"no ground traced at ({x:.0f}, {y:.0f})"
        zs.append(z)
    glo, ghi = min(zs), max(zs)
    if ghi - glo > 6.0 or not (ROOT_G_BAND[0] <= ghi <= ROOT_G_BAND[1]):
        return False, f"root ground {glo:.1f}..{ghi:.1f} is not the flat waterfront walk"
    gz = ghi
    # Open water under the pier: the traced floor must sit at bay-floor depth,
    # never on an island, a barge, the slab or dry land.
    for (wx, wy) in ((22500.0, cy), (21000.0, cy), (ROOT_X - 3600.0, cy),
                     (ROOT_X - HEAD_LX1 + 300.0, cy),
                     (ROOT_X - 4500.0, cy - 800.0), (ROOT_X - 4500.0, cy + 800.0)):
        zb = _trace_floor(wx, wy)
        if zb is not None and zb > WZ - 20.0:
            return False, f"not open water at ({wx:.0f}, {wy:.0f}): traced floor {zb:.0f}"
    # River Walk keep-out over the whole footprint.
    if RWK is not None:
        for (x, y) in footprint_points(cy):
            why = RWK.rw_keepout_why(x, y)
            if why:
                return False, f"inside the River Walk keep-out ({'+'.join(why)}) at ({x:.0f}, {y:.0f})"
    # Ship channel (city_ocean.py: heading 40 deg, half width 12 + falloff 10,
    # ramp from 40000 cm): refuse any sample far out inside the widened wedge.
    for (x, y) in footprint_points(cy):
        if math.hypot(x, y) >= 36000.0:
            d = abs(math.degrees(math.atan2(y, x)) - 40.0)
            if d <= 32.0:
                return False, f"inside the north-east ship channel wedge at ({x:.0f}, {y:.0f})"
    # Hard exclusions for the neighbouring jobs' built pieces and waters.
    stem_rect = (ROOT_X - STEM_LX1, ROOT_X, cy - STEM_HALF, cy + STEM_HALF)
    head_rect = (ROOT_X - HEAD_LX1, ROOT_X - STEM_LX1, cy - HEAD_HALF, cy + HEAD_HALF)
    for (name, x0, x1, y0, y1) in EXCL_RECTS:
        if rects_overlap(stem_rect, (x0, x1, y0, y1)) or rects_overlap(head_rect, (x0, x1, y0, y1)):
            return False, f"footprint touches {name}"
    # city_clear boxes (allow_water=True, made in run): footprints checked
    # edge-on (margin 0: the root butts the slab face at x 24000 exactly) and
    # inset copies at the usual 50 cm margin, plus each destination piece.
    checks = [
        ("stem footprint", 0.0, STEM_LX1, -STEM_HALF, STEM_HALF, WZ - 300.0, PT + 400.0, 0.0),
        ("head footprint", STEM_LX1, HEAD_LX1, -HEAD_HALF, HEAD_HALF, WZ - 300.0, PT + 520.0, 0.0),
        ("stem near-miss", 60.0, STEM_LX1 - 60.0, -STEM_HALF + 60.0, STEM_HALF - 60.0,
         WZ - 300.0, PT + 400.0, 50.0),
        ("head near-miss", STEM_LX1 + 60.0, HEAD_LX1 - 60.0, -HEAD_HALF + 60.0, HEAD_HALF - 60.0,
         WZ - 300.0, PT + 520.0, 50.0),
        ("arcade hall", HALL[0] - 20.0, HALL[1] + 20.0, HALL[2] - 20.0, HALL[3] + 20.0,
         PT, PT + 480.0, 50.0),
        ("drop tower", 4380.0, 5480.0, 330.0, 1170.0, PT, PT + 1950.0, 50.0),
        ("end bar", 4900.0, 5720.0, -680.0, -20.0, PT, PT + 330.0, 50.0),
        ("entry sign", 90.0, 150.0, -280.0, 280.0, gz - 200.0, gz + 410.0, 50.0),
    ]
    for (what, lx0, lx1, ly0, ly1, z0, z1, margin) in checks:
        b = world_aabb(ROOT_X, cy, 180.0, lx0, lx1, ly0, ly1, z0, z1)
        if not CLEAR.is_clear(b[0], b[1], b[2], b[3], b[4], b[5], margin=margin,
                              what=f"candidate y {cy:.0f} {what}"):
            return False, f"{what} blocked (see skip line above)"
    return True, gz


def claim_pier(cy, gz):
    """Claim the stem, head and destination boxes so later checks (this run's
    next candidate, and any later script's) never land inside this pier."""
    def claim(lx0, lx1, ly0, ly1, z0, z1):
        b = world_aabb(ROOT_X, cy, 180.0, lx0, lx1, ly0, ly1, z0, z1)
        CLEAR.claim(b[0], b[1], b[2], b[3], b[4], b[5])
    claim(0.0, STEM_LX1, -STEM_HALF, STEM_HALF, WZ - 800.0, PT + 410.0)
    claim(STEM_LX1, HEAD_LX1, -HEAD_HALF, HEAD_HALF, WZ - 800.0, PT + 470.0)
    claim(HALL[0] - 20.0, HALL[1] + 20.0, HALL[2] - 20.0, HALL[3] + 20.0, PT, PT + 480.0)
    claim(4380.0, 5480.0, 330.0, 1170.0, PT, PT + 1900.0)
    claim(4900.0, 5720.0, -680.0, -20.0, PT, PT + 330.0)
    claim(0.0, 160.0, -STEM_HALF, STEM_HALF, gz - 200.0, gz + 410.0)


# ------------------------------------------------------------------ deck planks
def _plank_tone(row_i, seg_i):
    return "deck_b" if (row_i * 37 + seg_i * 17) % 11 < 2 else "deck_a"


def plank_field(f, lx0, lx1, ly0, ly1, top_lz, seg_len):
    """Deck planks: ~30 cm boards on a 30 cm pitch (rows along ly), 2 cm gaps,
    butt-jointed every seg_len along lx with the joint staggered per row."""
    span = ly1 - ly0
    n = max(1, int(round(span / 30.0)))
    step = span / n
    width = step - 2.0
    seg_i_len = int(seg_len)
    for i in range(n):
        y0 = ly0 + i * step + 1.0
        offset = (i * 137) % seg_i_len
        first = float(seg_len - offset) if offset else float(seg_len)
        cur = lx0
        seg_i = 0
        flen = first
        while cur < lx1 - 1.0:
            end = min(lx1, cur + flen)
            if end - (cur + 1.0) > 4.0:
                tone = _plank_tone(i, seg_i)
                f.boxr("plank_" + tone, tone, cur + 1.0, end - 1.0, y0, y0 + width,
                       top_lz - 9.0, top_lz, shadow=False)
                bump("planks")
            cur = end
            seg_i += 1
            flen = float(seg_len)


# ------------------------------------------------------------------ the pier deck
def build_deck(f, gz_pt):
    """Root landing at traced walk height gz_pt (lz, negative), four steps up
    to the plateau at lz 0, stem+head substrates/fascia/beams/piles, planks."""
    rise = -gz_pt                      # total rise from the root landing to the plateau
    # Root + step-zone substrate (touching the slab face at lx 0, over the water).
    f.boxr("substrate_root", "deck_dark", 0.0, 640.0, -STEM_HALF + 8.0, STEM_HALF - 8.0,
           gz_pt - 34.0, gz_pt - 9.0, shadow=False)
    for (ly0, ly1) in ((-STEM_HALF, -STEM_HALF + 8.0), (STEM_HALF - 8.0, STEM_HALF)):
        f.boxr("fascia_root", "deck_dark", 0.0, 640.0, ly0, ly1, gz_pt - 34.0, gz_pt - 9.0)
    # Solid steps with stepped side cheeks flush with the deck edges, each
    # tread butt-jointed to the next and to the stem planks.
    for i in range(1, 5):
        top_i = gz_pt + i * rise / 4.0
        lx0 = 500.0 + (i - 1) * 35.0
        f.boxr("step", "deck_b", lx0, lx0 + 35.0, -STEM_HALF + 18.0, STEM_HALF - 18.0,
               gz_pt - 9.0, top_i)
        for (ly0, ly1) in ((-STEM_HALF, -STEM_HALF + 18.0), (STEM_HALF - 18.0, STEM_HALF)):
            f.boxr("step_cheek", "deck_dark", lx0, lx0 + 35.0, ly0, ly1, gz_pt - 9.0, top_i)
        bump("steps")
    # Stem substrate + edge fascia (inset 8 cm so fascia faces are single surfaces).
    f.boxr("substrate", "deck_dark", 640.0, STEM_LX1, -STEM_HALF + 8.0, STEM_HALF - 8.0,
           -34.0, -9.0, shadow=False)
    for (ly0, ly1) in ((-STEM_HALF, -STEM_HALF + 8.0), (STEM_HALF - 8.0, STEM_HALF)):
        f.boxr("fascia", "deck_dark", 640.0, STEM_LX1, ly0, ly1, -34.0, -9.0)
    # Head substrate + fascia (west edge, long edges, exposed east segments).
    f.boxr("substrate_head", "deck_dark", STEM_LX1, HEAD_LX1 - 8.0, -HEAD_HALF + 8.0, HEAD_HALF - 8.0,
           -34.0, -9.0, shadow=False)
    for (lx0, lx1, ly0, ly1) in (
            (STEM_LX1, HEAD_LX1, -HEAD_HALF, -HEAD_HALF + 8.0),
            (STEM_LX1, HEAD_LX1, HEAD_HALF - 8.0, HEAD_HALF),
            (HEAD_LX1 - 8.0, HEAD_LX1, -HEAD_HALF, HEAD_HALF)):
        f.boxr("fascia_head", "deck_dark", lx0, lx1, ly0, ly1, -34.0, -9.0)
    # Beams and piles: root, step zone, stem transverses + edges, head transverses
    # + long edges + west/east edges. Beam tops touch the substrate underside (-34).
    for lx in (150.0, 450.0):
        f.boxr("beam_root", "darkmetal", lx - 25.0, lx + 25.0, -420.0, 420.0, gz_pt - 115.0, gz_pt - 34.0)
        for ly in (-400.0, 400.0):
            pile(f, lx, ly, gz_pt - 34.0)
    for lx in (900.0, 1450.0, 2000.0, 2550.0):
        f.boxr("beam", "darkmetal", lx - 25.0, lx + 25.0, -435.0, 435.0, -115.0, -34.0)
        for ly in (-405.0, 405.0):
            pile(f, lx, ly)
    for side in (-1.0, 1.0):
        f.boxr("beam_edge", "darkmetal", 640.0, STEM_LX1, side * 470.0 - 25.0, side * 470.0 + 25.0,
               -115.0, -34.0)
    for lx in (900.0, 1450.0, 2000.0, 2550.0):
        for ly in (-470.0, 470.0):
            pile(f, lx, ly)
    for lx in (3350.0, 3950.0, 4550.0, 5150.0):
        f.boxr("beam_head", "darkmetal", lx - 25.0, lx + 25.0, -1050.0, 1050.0, -115.0, -34.0)
    for side in (-1.0, 1.0):
        f.boxr("beam_edge_head", "darkmetal", STEM_LX1, HEAD_LX1, side * 1135.0 - 25.0, side * 1135.0 + 25.0,
               -115.0, -34.0)
    f.boxr("beam_edge_head", "darkmetal", HEAD_LX1 - 80.0, HEAD_LX1 - 30.0, -HEAD_HALF, HEAD_HALF,
           -115.0, -34.0)
    for (ly0, ly1) in ((-HEAD_HALF, -STEM_HALF), (STEM_HALF, HEAD_HALF)):
        f.boxr("beam_edge_head", "darkmetal", STEM_LX1 + 25.0, STEM_LX1 + 75.0, ly0, ly1,
               -115.0, -34.0)
    for lx in (3350.0, 3950.0, 4550.0, 5150.0):
        for ly in (-1000.0, 1000.0, -1135.0, 1135.0):
            pile(f, lx, ly)
    for ly in (-1135.0, -1000.0, -500.0, 0.0, 500.0, 1000.0, 1135.0):
        pile(f, 5750.0, ly)
    # Planks: root landing at walk height, then stem and head at the plateau.
    plank_field(f, 0.0, 500.0, -STEM_HALF, STEM_HALF, gz_pt, 500.0)
    plank_field(f, 640.0, STEM_LX1, -STEM_HALF, STEM_HALF, 0.0, 900.0)
    plank_field(f, STEM_LX1, HEAD_LX1, -HEAD_HALF, HEAD_HALF, 0.0, 560.0)
    log(f"deck: root landing lx 0..500 at traced walk top, 4 steps up {rise:.0f} cm, "
        f"stem lx 640..{STEM_LX1:.0f} x {2 * STEM_HALF:.0f}, head {STEM_LX1:.0f}..{HEAD_LX1:.0f} x "
        f"{2 * HEAD_HALF:.0f}, top lz 0, piles to the traced seabed")


# ------------------------------------------------------------------ rails and lamps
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


def build_railings(f):
    # Stem rails segmented around the six stalls (centres lx 700/1600/2500,
    # bays centre +-350): the stall back closes the edge behind its bay.
    for ly in (-STEM_HALF + 15.0, STEM_HALF - 15.0):
        for (x0, x1) in ((0.0, 350.0), (1050.0, 1250.0), (1950.0, 2150.0), (2850.0, STEM_LX1)):
            rail_x(f, x0, x1, ly)
    # Head rails inset 25 cm from the long edges (the hall back wall and the
    # drop-tower fence stand close behind them), west edge, and the east edge
    # either side of the stem junction.
    rail_x(f, STEM_LX1, HEAD_LX1, -HEAD_HALF + 25.0)
    rail_x(f, STEM_LX1, HEAD_LX1, HEAD_HALF - 25.0)
    rail_y(f, -HEAD_HALF, HEAD_HALF, HEAD_LX1 - 45.0)
    rail_y(f, -HEAD_HALF, -STEM_HALF, STEM_LX1 + 45.0)
    rail_y(f, STEM_HALF, HEAD_HALF, STEM_LX1 + 45.0)
    bump("railings")
    log("railings: both stem edges (segmented round the stalls) and round the whole head")


def pier_lamp(f, lx, ly):
    f.cylv("lamp_base", "darkmetal", lx, ly, 0.0, 14.0, 17.0)
    f.cylv("lamp_post", "black", lx, ly, 14.0, 306.0, 6.0)
    f.cylv("lamp_collar", "darkmetal", lx, ly, 298.0, 310.0, 9.0)
    f.ell("lamp_globe", "bulb", lx, ly, 322.0, 17.0, 17.0, 19.0, shadow=False)
    f.cylv("lamp_cap", "darkmetal", lx, ly, 338.0, 344.0, 23.0)
    f.cone("lamp_finial", "darkmetal", lx, ly, 356.0, 13.0, 24.0)
    bump("lamps")


def bollard(f, lx, ly):
    f.cylv("bollard_base", "darkmetal", lx, ly, 0.0, 10.0, 13.0)
    f.cylv("bollard_post", "black", lx, ly, 10.0, 52.0, 8.0)
    f.ell("bollard_globe", "bulb", lx, ly, 60.0, 9.0, 9.0, 10.0, shadow=False)
    bump("bollards")


def build_lamps(f):
    # Stem lamps stand in the gaps between the stalls, just inside the rails,
    # with festoon strings across the stem between each pair.
    for lx in (1150.0, 2050.0):
        for side in (-1.0, 1.0):
            pier_lamp(f, lx, side * (STEM_HALF - 45.0))
        pts = [(lx, -455.0, 300.0), (lx, -227.5, 278.0), (lx, 0.0, 270.0),
               (lx, 227.5, 278.0), (lx, 455.0, 300.0)]
        for p0, p1 in zip(pts, pts[1:]):
            f.seg("festoon_wire", "black", p0, p1, 1.6, shadow=False)
        for (bx, by, bz) in pts[1:-1]:
            f.ell("festoon_bulb", "bulb", bx, by, bz - 7.0, 5.0, 5.0, 6.0, shadow=False)
        bump("festoons")
    # Head lamps: the two east corners, the west rim south of the bar and the
    # north-west corner (clear of both corner planters and the bar cabinet).
    pier_lamp(f, 3140.0, -1080.0)
    pier_lamp(f, 3140.0, 1080.0)
    pier_lamp(f, 5600.0, 300.0)
    pier_lamp(f, 5600.0, -950.0)
    # Bollard lights at the hall front and the drop-tower queue pen mouth.
    bollard(f, 3350.0, -380.0)
    bollard(f, 4850.0, -380.0)
    bollard(f, 4700.0, 100.0)
    bollard(f, 5100.0, 100.0)
    log("lamps: globe posts in the stem gaps and on the head, festoons across the stem, 4 bollards")


# ------------------------------------------------------------------ entry sign
def build_entry_sign(f, gz_pt):
    for side in (-1.0, 1.0):
        f.cylv("sign_base", "darkmetal", 120.0, side * 240.0, gz_pt, gz_pt + 12.0, 20.0)
        f.cylv("sign_post", "white", 120.0, side * 240.0, gz_pt, gz_pt + 360.0, 9.0)
    f.boxr("sign_panel", "black", 105.0, 145.0, -270.0, 270.0, gz_pt + 295.0, gz_pt + 390.0)
    f.boxr("sign_trim", "white", 102.0, 148.0, -270.0, 270.0, gz_pt + 390.0, gz_pt + 398.0)
    f.boxr("sign_led", "glowwarm", 100.0, 106.0, -250.0, 250.0, gz_pt + 300.0, gz_pt + 307.0, shadow=False)
    f.boxr("sign_led", "glowwarm", 144.0, 150.0, -250.0, 250.0, gz_pt + 300.0, gz_pt + 307.0, shadow=False)
    add_text(f, "entry_land", PIER_NAME, 102.0, 0.0, gz_pt + 342.0, 180.0, 54.0)
    add_text(f, "entry_pier", PIER_NAME, 148.0, 0.0, gz_pt + 342.0, 0.0, 54.0)
    bump("entry_signs")
    log(f"entry sign at the pier root: posts, panel, lit strip, {PIER_NAME} on both faces")


# ------------------------------------------------------------------ prize stalls
def prize_row(f, lx_c, ly, z_top, ak):
    """A row of wrapped prize boxes and prize balls on a shelf whose top is z_top."""
    mats = ("white", "teal", "coral", "white")
    for i, off in enumerate((-240.0, -120.0, 0.0, 120.0, 240.0)):
        lx = lx_c + off
        if i % 2 == 0:
            f.boxc(f"prize_box_{ak}", ak, lx, ly, z_top + 19.0, 44.0, 36.0, 38.0)
            f.boxc("prize_ribbon", "white", lx, ly, z_top + 19.0, 48.0, 10.0, 42.0, shadow=False)
        else:
            f.ell(f"prize_ball_{mats[i % 4]}", mats[i % 4], lx, ly, z_top + 17.0,
                  18.0, 18.0, 17.0, shadow=False)
    bump("prize_rows")


def stall(f, side, lx_c, name, ak):
    """One prize-game stall at lx_c on side (-1 north / +1 south), front
    facing the walkway centre. Stem half width is 500 (back at +-500)."""
    s = side
    ly_back = s * 495.0
    # Floor mat, back wall with battens, side cheeks.
    f.boxr("stall_floor", "stone", lx_c - 350.0, lx_c + 350.0,
           min(s * 300.0, s * 500.0), max(s * 300.0, s * 500.0), 0.0, 4.0, shadow=False)
    f.boxr("stall_back", "white", lx_c - 350.0, lx_c + 350.0,
           min(ly_back - s * 5.0, ly_back + s * 5.0), max(ly_back - s * 5.0, ly_back + s * 5.0), 4.0, 250.0)
    for off in (-340.0, -170.0, 0.0, 170.0, 340.0):
        f.boxc("stall_batten", "darkmetal", lx_c + off, s * 482.0, 127.0, 10.0, 6.0, 246.0)
    for off in (-345.0, 345.0):
        f.boxr("stall_side", "white", lx_c + off - 5.0, lx_c + off + 5.0,
               min(s * 310.0, s * 490.0), max(s * 310.0, s * 490.0), 4.0, 250.0)
    # Canopy corner posts: front posts on the floor at the counter corners,
    # rear posts just inside the back wall, clear of the shelves and battens.
    for off in (-338.0, 338.0):
        f.cylv("stall_post", "darkmetal", lx_c + off, s * 330.0, 4.0, 256.0, 4.5)
        f.cylv("stall_post", "darkmetal", lx_c + off, s * 470.0, 4.0, 282.0, 4.5)
    # Counter: dark plinth set back, stone top overhanging toward the walkway.
    f.boxr("stall_plinth", "black", lx_c - 330.0, lx_c + 330.0,
           min(s * 340.0, s * 380.0), max(s * 340.0, s * 380.0), 4.0, 102.0)
    f.boxr("stall_top", "stone", lx_c - 340.0, lx_c + 340.0,
           min(s * 305.0, s * 385.0), max(s * 305.0, s * 385.0), 102.0, 112.0)
    f.boxr("stall_led", "glowwarm", lx_c - 330.0, lx_c + 330.0,
           min(s * 308.0, s * 314.0), max(s * 308.0, s * 314.0), 112.0, 117.0, shadow=False)
    # Prize shelves on the back wall, above counter height so the prizes show.
    for z_top in (128.0, 184.0):
        f.boxr("stall_shelf", "white", lx_c - 310.0, lx_c + 310.0,
               min(s * 450.0, s * 490.0), max(s * 450.0, s * 490.0), z_top - 5.0, z_top)
        prize_row(f, lx_c, s * 468.0, z_top, ak)
    # Hanging prizes under the canopy front.
    for off in (-210.0, 0.0, 210.0):
        f.seg("stall_string", "black", (lx_c + off, s * 355.0, 260.0), (lx_c + off, s * 355.0, 222.0),
              1.6, shadow=False)
        f.ell("stall_hangprize", ak, lx_c + off, s * 355.0, 204.0, 17.0, 17.0, 18.0, shadow=False)
    # Game props on the counter: a bottle trio (with necks) and a ring stack.
    for off in (-180.0, -120.0, -60.0):
        f.cylv("bottle_glass", "glass", lx_c + off, s * 350.0, 112.0, 140.0, 6.0)
        f.cylv("bottle_glass", "glass", lx_c + off, s * 350.0, 140.0, 149.0, 2.3)
    for i in range(3):
        f.cylv("ring_stack", "darkmetal", lx_c + 170.0, s * 350.0, 112.0 + i * 7.0, 119.0 + i * 7.0, 21.0)
    # Striped canopy sloped down toward the walkway, with a front valance.
    roll = s * math.degrees(math.atan2(30.0, 210.0))
    for i, off in enumerate((-300.0, -200.0, -100.0, 0.0, 100.0, 200.0, 300.0)):
        mat_key = ak if i % 2 == 0 else "white"
        key = f"stall_canopy_{ak}" if i % 2 == 0 else "stall_canopy_white"
        f.boxc(key, mat_key, lx_c + off, s * 395.0, 270.0, 95.0, 250.0, 7.0, roll=roll)
    f.boxr(f"stall_valance_{ak}", ak, lx_c - 350.0, lx_c + 350.0,
           min(s * 268.0, s * 278.0), max(s * 268.0, s * 278.0), 228.0, 258.0)
    # Name sign over the counter, facing the walkway centre, hung from the canopy.
    f.boxr("stall_sign", "black", lx_c - 260.0, lx_c + 260.0,
           min(s * 295.0, s * 303.0), max(s * 295.0, s * 303.0), 192.0, 246.0)
    for off in (-200.0, 200.0):
        f.seg("stall_sign_rod", "steel", (lx_c + off, s * 299.0, 246.0), (lx_c + off, s * 325.0, 257.0),
              2.5, shadow=False)
    add_text(f, "stall", name, lx_c, s * 290.0, 219.0, -s * 90.0, 36.0)
    # Lanterns hanging from the canopy front corners on short cords.
    for off in (-320.0, 320.0):
        f.seg("stall_lantern_cord", "black", (lx_c + off, s * 330.0, 258.0), (lx_c + off, s * 330.0, 230.0),
              1.6, shadow=False)
        f.ell("stall_lantern", "bulb", lx_c + off, s * 330.0, 216.0, 11.0, 11.0, 13.0, shadow=False)
    bump("stalls")
    log(f"stall {name}: centre lx {lx_c:.0f}, side {'south' if s > 0 else 'north'}, prizes, canopy, sign")


def build_stalls(f):
    plans = (
        (1.0, 700.0, "RING TOSS", "coral"),
        (1.0, 1600.0, "DUCK POND", "teal"),
        (1.0, 2500.0, "BALLOON POP", "coral"),
        (-1.0, 700.0, "TIN CAN ALLEY", "teal"),
        (-1.0, 1600.0, "PRIZE WHEEL", "coral"),
        (-1.0, 2500.0, "HOOK A DUCK", "teal"),
    )
    for (side, lx_c, name, ak) in plans:
        snap = f.b.snapshot()
        n_texts = len(TEXTS)
        cnt_before = dict(CNT)
        try:
            stall(f, side, lx_c, name, ak)
        except Exception:  # noqa: BLE001
            f.b.rollback(snap)
            del TEXTS[n_texts:]
            CNT.clear()
            CNT.update(cnt_before)
            log(f"stall {name}: builder failed, its pieces were dropped:\n" + traceback.format_exc()[-1200:])
            continue


# ------------------------------------------------------------------ arcade hall
SCR_KEYS = ("scr_teal", "scr_pink", "scr_amber", "scr_cool")
CAB_BODIES = ("white", "black", "coral", "teal")


def cabinet(f, lx, ly, face, idx):
    """One arcade cabinet at (lx, ly) facing +ly (face +1) or -ly (face -1).
    Body 68 wide (lx) x 80 deep, 164 tall on the hall floor top (z 11);
    screen, marquee and control panel on the front face."""
    body_k = CAB_BODIES[idx % 4]
    scr_k = SCR_KEYS[(idx * 7) % 4]
    f.boxc(f"cabbody_{body_k}", body_k, lx, ly, 93.0, 68.0, 80.0, 164.0)
    front = ly + face * 40.0
    # Screen proud of the front face, marquee strip above it, control panel
    # ledge below it, coin door low on the face. All seated touching the body.
    f.boxc(f"cabscreen_{scr_k}", scr_k, lx, front + face * 3.0, 128.0, 52.0, 6.0, 56.0, shadow=False)
    f.boxc(f"cabmarq_{body_k}", body_k, lx, front + face * 8.0, 168.0, 60.0, 16.0, 16.0, shadow=False)
    f.boxc(f"cabmarqglow_{scr_k}", scr_k, lx, front + face * 17.0, 168.0, 52.0, 3.0, 10.0, shadow=False)
    f.boxc("cabpanel", "black", lx, front + face * 16.0, 102.0, 56.0, 32.0, 8.0, shadow=False)
    f.boxc("cabcoin", "darkmetal", lx, front + face * 3.0, 48.0, 24.0, 6.0, 30.0, shadow=False)
    bump("cabinets")


def build_hall(f):
    """The walk-in arcade hall on the head's north side: glass front facing the
    plaza (+ly), two facing cabinet rows inside, prize counter at the east end."""
    hx0, hx1, hy0, hy1 = HALL     # ly hy0=-1150 back wall outer, hy1=-450 front line
    # Stone floor slab on the deck, dark interior floor on top of it.
    f.boxr("hall_floor", "stone", hx0, hx1, hy0, hy1, 0.0, 6.0, shadow=False)
    f.boxr("hall_floor_in", "deck_dark", hx0 + 14.0, hx1 - 14.0, hy0 + 14.0, hy1 - 14.0,
           6.0, 11.0, shadow=False)
    # Back wall (north) and end walls; exterior battens on the back face.
    f.boxr("hall_back", "white", hx0, hx1, hy0, hy0 + 14.0, 6.0, 380.0)
    for lx in range(int(hx0 + 150.0), int(hx1 - 100.0), 300):
        f.boxr("hall_batten", "darkmetal", float(lx), float(lx) + 10.0, hy0 - 8.0, hy0, 20.0, 360.0)
    f.boxr("hall_end_w", "white", hx0, hx0 + 14.0, hy0, hy1, 6.0, 380.0)
    f.boxr("hall_end_e", "white", hx1 - 14.0, hx1, hy0, hy1, 6.0, 380.0)
    # Teal accent panel on the back wall's inner face, above the cabinet row.
    f.boxr("hall_panel", "teal", hx0 + 100.0, hx1 - 100.0, hy0 + 14.0, hy0 + 22.0,
           190.0, 320.0, shadow=False)
    # Glass front on the ly = hy1 line: kick panel, panes seated on it (door
    # gap lx 4000..4200 left open), mullion bars, header band above.
    f.boxr("hall_kick", "darkmetal", hx0, hx1, hy1 - 8.0, hy1 + 6.0, 6.0, 55.0)
    for (gx0, gx1) in ((hx0, 4000.0), (4200.0, hx1)):
        f.boxr("hall_glass", "glass", gx0, gx1, hy1 - 5.0, hy1 + 1.0, 55.0, 335.0, shadow=False)
    for lx in (3500.0, 3700.0, 3900.0, 4000.0, 4200.0, 4400.0, 4600.0, 4800.0):
        f.boxc("hall_mullion", "darkmetal", lx, hy1 - 2.0, 197.5, 10.0, 22.0, 285.0)
    f.boxr("hall_header", "darkmetal", hx0, hx1, hy1 - 12.0, hy1 + 12.0, 335.0, 380.0)
    f.boxr("hall_threshold", "darkmetal", 4000.0, 4200.0, hy1 - 30.0, hy1 + 30.0, 6.0, 12.0, shadow=False)
    # Lit name sign proud of the front face, hung from the header underside.
    f.boxr("hall_sign", "black", 3550.0, 4650.0, hy1 + 10.0, hy1 + 22.0, 250.0, 330.0)
    for lx in (3700.0, 4500.0):
        f.seg("hall_sign_rod", "steel", (lx, hy1 + 16.0, 330.0), (lx, hy1 + 6.0, 345.0), 2.5, shadow=False)
    add_text(f, "hall_sign", HALL_NAME, 4100.0, hy1 + 28.0, 290.0, 90.0, 52.0)
    f.boxr("hall_led", "glowwarm", hx0 + 50.0, hx1 - 50.0, hy1 + 12.0, hy1 + 20.0, 335.0, 342.0, shadow=False)
    # Two facing cabinet rows: against the back wall facing the plaza (+ly),
    # and an island row facing the back wall (-ly), sharing the middle aisle.
    idx = 0
    for i in range(17):
        lx = 3400.0 + i * 76.0
        cabinet(f, lx, -1090.0, +1, idx)
        idx += 1
    for i in range(17):
        lx = 3400.0 + i * 76.0
        cabinet(f, lx, -780.0, -1, idx)
        idx += 1
    # Prize counter at the east end: body, stone top overhanging west, sign on
    # its west face, prize shelves on the east wall above it.
    f.boxr("prize_counter", "black", 4720.0, 4880.0, -1080.0, -620.0, 11.0, 105.0)
    f.boxr("prize_top", "stone", 4700.0, 4886.0, -1100.0, -600.0, 105.0, 115.0)
    f.boxr("prize_sign", "black", 4708.0, 4720.0, -1000.0, -700.0, 55.0, 95.0)
    add_text(f, "prize_sign", "PRIZES", 4702.0, -850.0, 75.0, 180.0, 26.0)
    for z_top in (155.0, 200.0):
        f.boxr("prize_shelf", "white", 4830.0, 4886.0, -1050.0, -650.0, z_top - 5.0, z_top)
        for j, ly in enumerate((-1000.0, -885.0, -770.0, -665.0)):
            ak = ("coral", "teal")[j % 2]
            if j % 2 == 0:
                f.boxc(f"prize_box_{ak}", ak, 4848.0, ly, z_top + 19.0, 36.0, 44.0, 38.0)
                f.boxc("prize_ribbon", "white", 4848.0, ly, z_top + 19.0, 40.0, 10.0, 42.0, shadow=False)
            else:
                f.ell(f"prize_ball_{ak}", ak, 4848.0, ly, z_top + 17.0, 18.0, 18.0, 17.0, shadow=False)
    # Counter props on the prize top: a small stack of prize boxes.
    f.boxc("prize_box_coral", "coral", 4780.0, -900.0, 134.0, 44.0, 44.0, 38.0)
    f.boxc("prize_ribbon", "white", 4780.0, -900.0, 134.0, 48.0, 12.0, 42.0, shadow=False)
    # Roof: slab, parapet strips (ends between front/back, no corner overlap),
    # dark coping on top, set-back plant.
    f.boxr("hall_roof", "concrete", hx0 - 12.0, hx1 + 12.0,
           hy0 - 12.0, hy1 + 12.0, 380.0, 396.0)
    f.boxr("hall_parapet_f", "white", hx0 - 12.0, hx1 + 12.0, hy1 - 12.0, hy1 + 12.0, 396.0, 440.0)
    f.boxr("hall_parapet_b", "white", hx0 - 12.0, hx1 + 12.0, hy0 - 12.0, hy0 + 12.0, 396.0, 440.0)
    for (px0, px1) in ((hx0 - 12.0, hx0 + 12.0), (hx1 - 12.0, hx1 + 12.0)):
        f.boxr("hall_parapet_e", "white", px0, px1, hy0 + 12.0, hy1 - 12.0, 396.0, 440.0)
    f.boxr("hall_coping_f", "darkmetal", hx0 - 16.0, hx1 + 16.0, hy1 - 16.0, hy1 + 16.0, 440.0, 448.0)
    f.boxr("hall_coping_b", "darkmetal", hx0 - 16.0, hx1 + 16.0, hy0 - 16.0, hy0 + 16.0, 440.0, 448.0)
    for (px0, px1) in ((hx0 - 16.0, hx0 + 16.0), (hx1 - 16.0, hx1 + 16.0)):
        f.boxr("hall_coping_e", "darkmetal", px0, px1, hy0 + 16.0, hy1 - 16.0, 440.0, 448.0)
    f.boxr("hall_hvac", "darkmetal", 4350.0, 4650.0, -1000.0, -800.0, 396.0, 465.0)
    f.cylv("hall_vent", "steel", 3450.0, -1000.0, 396.0, 460.0, 35.0)
    bump("halls")
    log(f"hall {HALL_NAME}: glass front with open doorway, 34 cabinets in two facing rows, "
        f"prize counter, parapet roof with plant")


# ------------------------------------------------------------------ drop tower
def queue_rail(f, lx0, ly0, lx1, ly1):
    """One straight queue rail: posts, top and mid round rails."""
    n = max(1, int(round(math.hypot(lx1 - lx0, ly1 - ly0) / 200.0)))
    for i in range(n + 1):
        f.cylv("queue_post", "darkmetal", lx0 + (lx1 - lx0) * i / n, ly0 + (ly1 - ly0) * i / n, 0.0, 95.0, 4.0)
    f.seg("queue_top", "steel", (lx0, ly0, 92.0), (lx1, ly1, 92.0), 3.2)
    f.seg("queue_mid", "steel", (lx0, ly0, 52.0), (lx1, ly1, 52.0), 2.6)
    bump("queue_rails")


def build_drop(f):
    cx, cy = DROP_C
    f.cylv("drop_pad", "concrete", cx, cy, 0.0, 12.0, 400.0)
    # Centre mast the carriage sleeve rides on.
    f.cylv("drop_mast", "steel", cx, cy, 12.0, DROP_TOP_Z, 55.0)
    # Four tapered corner posts, ring frames and alternating face braces.
    base_half, top_half = 210.0, 115.0
    corners = [(-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)]

    def corner_pt(sx, sy, z):
        h = base_half + (top_half - base_half) * (z / DROP_TOP_Z)
        return (cx + sx * h, cy + sy * h, z)

    for (sx, sy) in corners:
        f.seg("drop_post", "steel", corner_pt(sx, sy, 12.0), corner_pt(sx, sy, DROP_TOP_Z), 18.0)
        f.cylv("drop_foot", "darkmetal", cx + sx * base_half, cy + sy * base_half, 12.0, 38.0, 32.0)
    for z in (400.0, 800.0, 1200.0, 1600.0):
        h = base_half + (top_half - base_half) * (z / DROP_TOP_Z)
        f.boxr("drop_ring", "steel", cx - h, cx + h, cy - h - 9.0, cy - h + 9.0, z - 9.0, z + 9.0)
        f.boxr("drop_ring", "steel", cx - h, cx + h, cy + h - 9.0, cy + h + 9.0, z - 9.0, z + 9.0)
        f.boxr("drop_ring", "steel", cx - h - 9.0, cx - h + 9.0, cy - h, cy + h, z - 9.0, z + 9.0)
        f.boxr("drop_ring", "steel", cx + h - 9.0, cx + h + 9.0, cy - h, cy + h, z - 9.0, z + 9.0)
    levels = [12.0, 400.0, 800.0, 1200.0, 1600.0, DROP_TOP_Z]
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
            f.seg("drop_brace", "steel", p0, p1, 5.5)
    f.boxr("drop_cap_trim", "darkmetal", cx - top_half - 50.0, cx + top_half + 50.0,
           cy - top_half - 50.0, cy + top_half + 50.0, DROP_TOP_Z - 8.0, DROP_TOP_Z)
    f.boxr("drop_cap", "coral", cx - top_half - 40.0, cx + top_half + 40.0,
           cy - top_half - 40.0, cy + top_half + 40.0, DROP_TOP_Z, DROP_TOP_Z + 80.0)
    f.ell("drop_finial", "bulb", cx, cy, DROP_TOP_Z + 95.0, 16.0, 16.0, 19.0, shadow=False)
    # Crown sign on the plaza (north, -ly) face, hung from the cap.
    f.boxr("drop_sign", "black", cx - 310.0, cx + 310.0, cy - 222.0, cy - 206.0, 1520.0, 1700.0)
    for lx in (cx - 220.0, cx + 220.0):
        tx = cx + (lx - cx) * 0.64
        f.seg("drop_sign_arm", "steel", (lx, cy - 214.0, 1700.0), (tx, cy - 140.0, DROP_TOP_Z + 5.0), 4.0)
    add_text(f, "drop_sign", DROP_NAME, cx, cy - 230.0, 1610.0, -90.0, 52.0)
    # Carriage parked at loading height: sleeve on the mast, collar, ten seats.
    f.cylv("drop_carriage", "darkmetal", cx, cy, 140.0, 430.0, 150.0)
    f.cylv("drop_collar", "coral", cx, cy, 415.0, 460.0, 205.0)
    for k in range(10):
        ang = math.radians(36.0 * k + 27.0)
        ca, sa = math.cos(ang), math.sin(ang)
        sx_, sy_ = cx + 265.0 * ca, cy + 265.0 * sa
        yaw_local = math.degrees(ang)      # facing outward
        f.boxc("drop_seat", "paint_graphite", sx_, sy_, 190.0, 56.0, 100.0, 10.0, dyaw=yaw_local)
        bx = sx_ - 32.0 * ca
        by = sy_ - 32.0 * sa
        f.boxc("drop_back", "coral", bx, by, 255.0, 10.0, 100.0, 120.0, dyaw=yaw_local)
        f.seg("drop_harness", "steel", (cx + 175.0 * ca, cy + 175.0 * sa, 445.0),
              (sx_ + 28.0 * ca, sy_ + 28.0 * sa, 400.0), 3.5, shadow=False)
        fx = sx_ + 42.0 * ca
        fy = sy_ + 42.0 * sa
        f.boxc("drop_footboard", "darkmetal", fx, fy, 130.0, 34.0, 92.0, 8.0, dyaw=yaw_local)
    # Square fence (half 370) with a gate gap on the plaza (north) side.
    fh = 370.0
    fx0, fx1, fy0, fy1 = cx - fh, cx + fh, cy - fh, cy + fh
    def fence_posts():
        pts = []
        n = 8
        for i in range(n + 1):   # north side, skipping the gate span cx+-100
            lx = fx0 + (fx1 - fx0) * i / n
            if cx - 100.0 < lx < cx + 100.0:
                continue
            pts.append((lx, fy0))
        for i in range(1, n):    # east/west sides (corners already added)
            ly = fy0 + (fy1 - fy0) * i / n
            pts.append((fx0, ly))
            pts.append((fx1, ly))
        for i in range(n + 1):   # south side
            pts.append((fx0 + (fx1 - fx0) * i / n, fy1))
        return pts
    for (px_, py_) in fence_posts():
        f.cylv("fence_post", "darkmetal", px_, py_, 0.0, 105.0, 4.5)
        bump("fence_posts")
    for px_ in (cx - 100.0, cx + 100.0):   # gate jamb posts at the gap edges
        f.cylv("fence_post", "darkmetal", px_, fy0, 0.0, 105.0, 4.5)
        bump("fence_posts")
    for (z0_, z1_, kk) in ((96.0, 103.0, "fence_top"), (52.0, 58.0, "fence_mid")):
        f.boxr(kk, "steel", fx0, fx1, fy1 - 4.0, fy1 + 4.0, z0_, z1_)                    # south
        f.boxr(kk, "steel", fx0 - 4.0, fx0 + 4.0, fy0 + 4.0, fy1 - 4.0, z0_, z1_)         # west, between rails
        f.boxr(kk, "steel", fx1 - 4.0, fx1 + 4.0, fy0 + 4.0, fy1 - 4.0, z0_, z1_)         # east, between rails
        f.boxr(kk, "steel", fx0, cx - 100.0, fy0 - 4.0, fy0 + 4.0, z0_, z1_)             # north W of gate
        f.boxr(kk, "steel", cx + 100.0, fx1, fy0 - 4.0, fy0 + 4.0, z0_, z1_)             # north E of gate
    # Queue pen north of the gate: side rails with short cross stubs at the
    # plaza end, leaving the entry open between them.
    queue_rail(f, cx - 150.0, fy0, cx - 150.0, 150.0)
    queue_rail(f, cx + 150.0, fy0, cx + 150.0, 150.0)
    queue_rail(f, cx - 150.0, 150.0, cx - 70.0, 150.0)
    queue_rail(f, cx + 70.0, 150.0, cx + 150.0, 150.0)
    # Operator booth north-east of the fence, window and sign facing the tower.
    bx, by = 5350.0, 250.0
    f.boxr("booth_body", "white", bx - 110.0, bx + 110.0, by - 110.0, by + 110.0, 0.0, 250.0)
    f.boxr("booth_base", "darkmetal", bx - 118.0, bx + 118.0, by - 118.0, by + 118.0, 0.0, 14.0)
    f.boxr("booth_roof", "darkmetal", bx - 135.0, bx + 135.0, by - 135.0, by + 135.0, 250.0, 262.0)
    f.boxr("booth_glass", "glass", bx - 118.0, bx - 110.0, by - 80.0, by + 80.0, 130.0, 220.0, shadow=False)
    f.boxr("booth_sign", "black", bx - 130.0, bx - 118.0, by - 90.0, by + 90.0, 196.0, 248.0)
    add_text(f, "booth_sign", "OPERATOR", bx - 136.0, by, 222.0, 180.0, 30.0)
    bump("drop_towers")
    log(f"drop tower {DROP_NAME}: lattice tower to {DROP_TOP_Z / 100.0:.1f} m, ten-seat carriage "
        f"parked low, fenced pad with plaza gate, queue pen, operator booth")


# ------------------------------------------------------------------ the end bar
def stool_at(f, lx, ly):
    f.cylv("stool_base", "darkmetal", lx, ly, 0.0, 6.0, 18.0)
    f.cylv("stool_post", "darkmetal", lx, ly, 6.0, 68.0, 4.0)
    f.cylv("stool_footring", "darkmetal", lx, ly, 20.0, 23.0, 19.0)
    f.cylv("stool_seat", "white", lx, ly, 68.0, 76.0, 22.0)


def build_bar(f):
    """Bar at the west end of the head, offset north: back cabinet against the
    west rim, counter facing the plaza (-lx), stools and foot rail on the
    customer side, slatted pergola, lit sign."""
    # Stone floor mat across the bar bay.
    f.boxr("bar_floor", "stone", 4950.0, 5700.0, -650.0, -50.0, 0.0, 4.0, shadow=False)
    # Back cabinet with a teal lit panel on its plaza face.
    f.boxr("bar_back", "white", 5450.0, 5650.0, -620.0, -80.0, 4.0, 205.0)
    f.boxr("bar_back_panel", "teal", 5442.0, 5450.0, -600.0, -100.0, 120.0, 200.0, shadow=False)
    # Bottle shelves on the cabinet face, menu board at their south end.
    for z_top in (138.0, 178.0):
        f.boxr("bar_shelf", "white", 5425.0, 5450.0, -580.0, -200.0, z_top - 5.0, z_top)
        for ly in range(-560, -209, 55):
            f.cylv("bottle_glass", "glass", 5435.0, float(ly), z_top, z_top + 28.0, 6.0)
            f.cylv("bottle_glass", "glass", 5435.0, float(ly), z_top + 28.0, z_top + 37.0, 2.3)
    f.boxr("bar_menu", "white", 5434.0, 5442.0, -190.0, -90.0, 118.0, 192.0, shadow=False)
    for i, zc in enumerate((168.0, 150.0, 132.0)):
        f.boxr("bar_menu_line", "black", 5426.0, 5434.0, -175.0, -115.0 - i * 20.0, zc - 3.0, zc + 3.0, shadow=False)
    # Counter: black body, stone top overhanging both faces.
    f.boxr("bar_counter", "black", 5050.0, 5140.0, -600.0, -80.0, 4.0, 100.0)
    f.boxr("bar_top", "stone", 5035.0, 5160.0, -620.0, -60.0, 100.0, 110.0)
    # Customers stand on the plaza side (-lx) of the counter: stools, a foot
    # rail between them and the counter body, bracketed to it.
    f.seg("bar_footrail", "steel", (5005.0, -530.0, 28.0), (5005.0, -130.0, 28.0), 4.0)
    for ly in (-480.0, -320.0, -160.0):
        stool_at(f, 4940.0, ly)
        f.seg("bar_rail_bracket", "steel", (5035.0, ly, 28.0), (5005.0, ly, 28.0), 3.0)
    # Counter props on the stone top: bottles with necks, napkin box, cups.
    for ly in (-500.0, -180.0):
        f.cylv("bottle_glass", "glass", 5100.0, ly, 110.0, 138.0, 6.0)
        f.cylv("bottle_glass", "glass", 5100.0, ly, 138.0, 147.0, 2.3)
    f.boxc("bar_napkins", "white", 5080.0, -330.0, 122.0, 34.0, 24.0, 24.0)
    for ly in (-260.0, -235.0):
        f.cylv("bar_cup", "white", 5090.0, ly, 110.0, 124.0, 7.0)
    # Pergola: east posts flange through the counter top, west posts stand on
    # the floor clear of the cabinet (lx 5680, cabinet ends 5650).
    for ly in (-580.0, -100.0):
        f.cylv("bar_post", "steel", 5060.0, ly, 4.0, 290.0, 6.0)
        f.cylv("bar_post_flange", "steel", 5060.0, ly, 110.0, 115.0, 11.0)
        f.cylv("bar_post", "steel", 5680.0, ly, 4.0, 290.0, 6.0)
        f.cylv("bar_post_base", "darkmetal", 5680.0, ly, 4.0, 16.0, 14.0)
    f.boxr("bar_beam", "steel", 5030.0, 5060.0, -620.0, -60.0, 282.0, 292.0)
    f.boxr("bar_beam", "steel", 5650.0, 5680.0, -620.0, -60.0, 282.0, 292.0)
    x = 5030.0
    while x < 5650.0:
        f.boxr("bar_roof", "white", x, min(x + 36.0, 5680.0), -640.0, -40.0, 292.0, 300.0)
        x += 45.0
    # LED strip under the front (east) beam, sign hung below it facing the plaza.
    f.boxr("bar_led", "glowwarm", 5032.0, 5058.0, -560.0, -120.0, 276.0, 282.0, shadow=False)
    f.boxr("bar_sign", "black", 5012.0, 5024.0, -520.0, -180.0, 224.0, 282.0)
    for ly in (-460.0, -240.0):
        f.seg("bar_sign_rod", "steel", (5018.0, ly, 282.0), (5045.0, ly, 288.0), 2.5, shadow=False)
    add_text(f, "bar_sign", BAR_NAME, 5006.0, -350.0, 253.0, 180.0, 30.0)
    bump("bars")
    log(f"bar {BAR_NAME}: west end of the head, counter with 3 stools, bottle shelves, pergola, sign")


# ------------------------------------------------------------------ furniture
def bench(f, lx, ly, dyaw):
    """A bench facing dyaw (local degrees from +lx; 0 = west over the water) on
    the real ParkX slat/bar meshes (the par_boardwalk bench recipe)."""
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
    """A stone planter (walls, coping caps, soil) with shrubs, and a palm."""
    half = size / 2.0
    t = 14.0
    for (lx0, lx1, ly0, ly1) in (
            (lx - half, lx + half, ly - half, ly - half + t),
            (lx - half, lx + half, ly + half - t, ly + half),
            (lx - half, lx - half + t, ly - half + t, ly + half - t),
            (lx + half - t, lx + half, ly - half + t, ly + half - t)):
        f.boxr("planter_wall", "stone", lx0, lx1, ly0, ly1, 0.0, 52.0)
    for (lx0, lx1, ly0, ly1) in (
            (lx - half - 8.0, lx + half + 8.0, ly + half - t, ly + half + 8.0),
            (lx - half - 8.0, lx + half + 8.0, ly - half - 8.0, ly - half + t),
            (lx - half - 8.0, lx - half + t, ly - half + t, ly + half - t),
            (lx + half - t, lx + half + 8.0, ly - half + t, ly + half - t)):
        f.boxr("planter_cap", "stone", lx0, lx1, ly0, ly1, 52.0, 58.0)
    f.boxr("planter_soil", "soil", lx - half + t, lx + half - t, ly - half + t, ly + half - t,
           42.0, 50.0, shadow=False)
    yaw = float(int(abs(lx) * 7 + abs(ly) * 13) % 360)
    if with_palm:
        wx, wy = f.pt(lx, ly)
        f.b.add("palm", PALM, None, xform(wx, wy, f.oz + 50.0, yaw=f.yaw + yaw, sx=0.95, sy=0.95, sz=0.95))
    for off in (-0.22 * size, 0.22 * size):
        sx_, sy_ = f.pt(lx + off, ly)
        f.b.add("shrub", SHRUB, None, xform(sx_, sy_, f.oz + 50.0, yaw=f.yaw + yaw + off, sx=0.8, sy=0.8, sz=0.8))
    bump("planters")


def build_furniture(f):
    # Benches facing out over the water: west rim south of the bar, two on the
    # south edge, one on the north edge east of the hall.
    bench(f, 5500.0, 650.0, 0.0)
    bench(f, 3600.0, 1050.0, 90.0)
    bench(f, 4200.0, 1050.0, 90.0)
    bench(f, 5200.0, -1050.0, -90.0)
    # Litter bins beside the benches (clear of the corner planters).
    for (lx, ly) in ((3750.0, 1020.0), (4350.0, 1020.0), (5480.0, 790.0), (5050.0, -1020.0)):
        f.cylv("bin", "darkmetal", lx, ly, 0.0, 68.0, 24.0)
        f.cylv("bin_rim", "black", lx, ly, 68.0, 74.0, 26.0)
        bump("bins")
    # Palm planters at the head's west corners.
    planter(f, 5450.0, 950.0, 240.0, with_palm=True)
    planter(f, 5450.0, -950.0, 240.0, with_palm=True)
    log("furniture: 4 benches facing the water, 4 bins, 2 palm planters at the west corners")


# ------------------------------------------------------------------ one pier
def try_build(name, bt, fn):
    """Run one builder with snapshot/rollback so a failure drops only its pieces."""
    snap = bt.snapshot()
    n_texts, n_lights = len(TEXTS), len(LIGHTS)
    cnt_before = dict(CNT)
    try:
        fn()
    except Exception:  # noqa: BLE001
        bt.rollback(snap)
        del TEXTS[n_texts:]
        del LIGHTS[n_lights:]
        CNT.clear()
        CNT.update(cnt_before)
        bump("builders_failed")
        log(f"{name}: builder failed, its pieces were dropped:\n" + traceback.format_exc()[-1200:])
        return False
    return True


def build_pier(bt, cy, gz):
    """Queue the whole pier into the batch (each major builder rolls back alone)."""
    gz_pt = gz - PT
    f = Frame(bt, ROOT_X, cy, PT, 180.0)
    build_deck(f, gz_pt)
    build_railings(f)
    build_lamps(f)
    build_entry_sign(f, gz_pt)
    build_stalls(f)
    try_build("arcade hall", bt, lambda: build_hall(f))
    try_build("drop tower", bt, lambda: build_drop(f))
    try_build("end bar", bt, lambda: build_bar(f))
    build_furniture(f)
    add_light(f, "entry", 300.0, 0.0, gz_pt + 280.0, 70.0, 1100.0)
    add_light(f, "stem", 1600.0, 0.0, 300.0, 60.0, 1100.0)
    add_light(f, "hall_front", 4100.0, -380.0, 280.0, 60.0, 1100.0)
    add_light(f, "hall_interior", 4100.0, -800.0, 320.0, 70.0, 1300.0, color=(200, 220, 255))
    add_light(f, "bar", 5300.0, -350.0, 240.0, 55.0, 900.0)
    add_light(f, "drop_queue", DROP_C[0], 250.0, 300.0, 50.0, 900.0)
    add_light(f, "head_south", 3900.0, 900.0, 250.0, 50.0, 1000.0)
    add_light(f, "head_west", 5500.0, 400.0, 250.0, 50.0, 1000.0)
    bump("piers_queued")
    log(f"pier {PIER_NAME} queued at centre y {cy:.0f}: root top traced {gz:.1f}, "
        f"steps up {-gz_pt:.0f} cm, hall {HALL_NAME}, tower {DROP_NAME}, bar {BAR_NAME}")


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
    global WORLD, WATER_IGNORE, CLEAR
    log("par_pier_arcades: start (prefix %s, folder %s)" % (P, FOLDER))

    # Verify every reused asset exists before touching the level, so a missing
    # mesh or material leaves a previous build of this job intact (checklist 8).
    missing = []
    for key, path in REUSED.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path) or unreal.load_asset(path) is None:
            missing.append(f"{key}: {path}")
    for path, what in ((PALM, "palm mesh"), (SHRUB, "shrub mesh"), (BENCH_SEAT, "bench seat mesh"),
                       (BENCH_BACK, "bench back mesh"), (BENCH_BAR, "bench bar mesh"),
                       (CUBE, "cube"), (CYL, "cylinder"), (SPHERE, "sphere"), (CONE, "cone")):
        if not unreal.EditorAssetLibrary.does_asset_exist(path) or unreal.load_asset(path) is None:
            missing.append(f"{what}: {path}")
    if missing:
        raise RuntimeError("missing assets on main (RULES.md checklist 8): " + ", ".join(missing))

    # Idempotent cleanup: only this job's own prefix is ever destroyed.
    prior = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        eas.destroy_actor(a)
    log(f"destroyed {len(prior)} old {P}* actors (only {P}* actors are ever destroyed; nothing is hidden)")

    build_materials()

    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    WATER_IGNORE = [a for a in eas.get_all_level_actors() if "water" in a.get_actor_label().lower()]
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    bt = Batch()
    built = []          # (cy, pier name)
    for cy in CANDIDATES:
        ok, info = check_candidate(cy)
        if not ok:
            bump("candidates_rejected")
            log(f"site candidate y {cy:.0f}: refused, {info}; next")
            continue
        snap = bt.snapshot()
        n_texts, n_lights = len(TEXTS), len(LIGHTS)
        cnt_before = dict(CNT)
        try:
            build_pier(bt, cy, info)
        except Exception:  # noqa: BLE001
            bt.rollback(snap)
            del TEXTS[n_texts:]
            del LIGHTS[n_lights:]
            CNT.clear()
            CNT.update(cnt_before)
            bump("piers_failed")
            log(f"pier at y {cy:.0f}: builder failed, its pieces were dropped:\n" + traceback.format_exc()[-1200:])
            continue
        claim_pier(cy, info)
        built.append((cy, PIER_NAME))
        bump("piers_built")
        log(f"pier {PIER_NAME} built: centre y {cy:.0f}, root x {ROOT_X:.0f}, "
            f"head west x {ROOT_X - HEAD_LX1:.0f}, deck top {PT:.0f}, root top traced {info:.2f}")
        break           # one pier: the first candidate that passes every check wins

    actors, instances = bt.flush()
    bump("ism_actors", actors)
    bump("instances", instances)
    spawn_texts()
    spawn_lights()
    if not built:
        log("ERROR: no pier built - every candidate centre along the east pad's west waterfront "
            "was refused (see skip lines above)")
    log(f"par_pier_arcades: done: {len(built)} pier(s) built "
        f"({', '.join('%s y %.0f' % (n, c) for c, n in built) or 'none'}), "
        f"{actors} ISM actors, {instances} instances, {len(TEXTS)} signs, {len(LIGHTS)} lights, "
        f"{CLEAR.skipped} is_clear refusals during the site search")
    log(f"counts: {dict(sorted(CNT.items()))}")
    log("nothing hidden, nothing moved, nothing removed except ppacx_* actors from the previous run; "
        "any waterfront rail at the slab edge still crosses the pier root as it crosses the bay "
        "piers (PC opens a gate)")
    return bool(built)


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
    try:
        unreal.log("PPACX FAILED\n" + traceback.format_exc()[-2500:])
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
