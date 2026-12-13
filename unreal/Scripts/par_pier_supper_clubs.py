"""879 par_pier_supper_clubs (label prefix ppscx_, folder City/Paradise/PierSupperClubs).

SWARM.md table row 879, word for word:
    "Pier supper clubs: a long glass dining room at the end of a pier with a terrace
    and a small stage | `ppscx_` | `City/Paradise/PierSupperClubs` | | open"

Governing section "### Passes on 790-834 and paradise layer 9 (838-880, Dec 13)",
word for word in substance: "861-880 are add-only hangouts for every family, with
the same rules as 739-758: own prefix and folder, `city_clear.Clearance` before
every piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing,
invented names, no people, no real brands, no browns on furniture, never Ryan's
tower, clear of every earlier job's pieces. ... Anything in the bay stays clear of
every boat lane. Every RULES.md pass holds. No final pass." Plus the City
build-out rules in RULES.md (additions only; one `Clearance` at the start, check
before placing, claim after; stand on traced ground; never save; destroy only your
own prefix) and Ryan's Dec 13 utopia rule, word for word: "We need to remember this
needs to be utopia. Tons of places to hang out like clubs, bars, pubs, lounges
rooftop views (like Athens!). Dubai + Vegas + Miami + bougie Chicago + Rodeo drive
+ Hawaii paradise ... all loaded with places to hang out and enjoy the ambiance of
that place while talking to others. This is a virtual world!" A bougie
Chicago-style supper club you walk out over the water to -- glass dining room,
piano lounge, terrace tables, a small sunset stage -- is exactly that layer.

What it builds and where (runtime-checked, nothing guessed in advance): ONE pier
running east (+x) off the west boardwalk (tower_city_bay shore deck x 5600..6500,
boardwalk top -3700), out over open bay water (WATER_A: x >= 6500). Stem lx 0..4500
(45 m, 7 m wide), rectangular head lx 4500..6900 (24 m, 22 m across), deck top PT
1 cm proud of the boardwalk (-3699, never coplanar). Local frame: origin
(ROOT_X=6500, cy), yaw 0, +lx east over the water, +ly north along the shore,
lz up from PT.
  - root landing butting the boardwalk edge, entry sign ("GILDED PIER / SUPPER
    CLUB", both faces)
  - a long glass dining room on the head (18 x 11 m): stone floor, cream stone
    end walls (west wall with an open double doorway onto the stem walk), full
    height glass fronts with slim black mullions on stone kerbs, header band with
    a lit name band, deep roof slab with coping
  - piano lounge inside at the east end: black grand piano (body, propped lid,
    keys, legs, pedals) on a stone riser with a brass nosing, bench; bar along
    the north wall (counter with stone top, LED, foot rail, stools, back cabinet
    with mirror, lit shelves, necked bottles, menu boards, pendants); four booths
    along the south glass; four round centre tables with chairs; candles, warm
    pendants, two shadowless warm lights
  - terrace round the pavilion: three umbrella tables south, a fire table with
    glass guard and lounge chairs north, planters, string lights on poles,
    litter bins, benches
  - a small stage on the east terrace: stone riser, white backdrop with black
    frame and lit name, two speaker stacks, mic stand, warm wash light
  - steel rails round stem and head (east end rails run beside the stage, the
    backdrop closes the middle), globe lamps with festoon strings, bollards,
    eight shadowless warm point lights
The pier centre cy is found at run time from a candidate sweep of the west deck
(y -2100..-100 first, then fallbacks): a candidate is refused, with the reason
logged, when the traced boardwalk ground at the root is not flat at coping
height, any footprint sample is not open water (traced floor must read the
seabed, never anything solid above it), is inside the River Walk keep-out or the
ship-channel wedge, touches a hard exclusion (both bay piers, both oyster-bar
decks, both water-taxi docks, the marina field, the port search water, the three
day-club islands, the four party barges), or city_clear reports any pier box
blocked (allow_water=True: the coarse bay-water rectangle is waived, real
obstacles are not). The first candidate that passes every check wins and is
claimed; if none passes, nothing is built. The boardwalk rail still crosses the
pier root exactly as it crosses the bay piers (the PC opens a gate there; this
script touches nothing existing).

Materials: grey composite decking (no brown wood anywhere), white, cream stone,
black steel, brushed steel, brass, teal glass, navy fabric, warm lamps, ember
glow. New flat materials go in /Game/City/Paradise/PierSupperClubs; every reused
mesh/material path was verified under unreal/Content/ on this branch and is
re-checked at run time before any ppscx_* actor is destroyed, so a missing asset
leaves a previous build intact. Instanced: one ISM actor per part+material.
Safety: the ONLY actors ever destroyed are ppscx_* from a previous run of this
script; nothing existing is moved, hidden, re-materialled or deleted, and nothing
is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_pier_supper_clubs.py"
Log: par_pier_supper_clubs.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Bay water surface WZ -3750 (tower_city_bay.WZ).
Model: Muse Spark 1.3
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

P = "ppscx_"
FOLDER = "City/Paradise/PierSupperClubs"
GAME = "/Game/City/Paradise/PierSupperClubs"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt" if "__file__" in globals() else None

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = -3750.0                  # bay water surface (tower_city_bay.WZ)
BOARD_TOP = -3700.0           # boardwalk / bay pier deck top
PT = BOARD_TOP + 1.0          # this pier's deck top: 1 cm proud, never coplanar
ROOT_X = 6500.0               # water edge; the pier starts here and runs east
ROOT_BAND = (-3710.0, -3690.0)  # traced boardwalk top must sit in this band
WEST_DECK_Y = (-9900.0, 6500.0)  # boardwalk deck y range (par_boardwalk recipe)

STEM_LX1 = 4500.0             # stem runs lx 0..4500 off the boardwalk
STEM_HALF = 350.0             # stem half width (7 m)
HEAD_LX1 = 6900.0             # head east edge (world x 13400 at most)
HEAD_HALF = 1100.0            # head half width (22 m across)

# Dining room block (local): pavilion lx 4700..6500, ly -550..550.
DIN = (4700.0, 6500.0, -550.0, 550.0)
# Stage block (local): riser lx 6550..6880, ly -400..400.
STAGE = (6550.0, 6880.0, -400.0, 400.0)

CLUB_NAME = "GILDED PIER"
CLUB_SUB = "SUPPER CLUB"

# Candidate pier centres (world y) along the west boardwalk, tried in order: the
# open stretch between the oyster-B band (ends y -3750) and the pier-1 band
# (starts y 1100), kept clear of SOLSTICE CAY's south corner (y -3200 at
# x >= 11950, so cy stays above -2100 for the 22 m head), then fallbacks the
# checks judge on the day.
CANDIDATES = (-1400.0, -1100.0, -1700.0, -800.0, -2000.0, -500.0, -200.0,
              -2100.0, -100.0, -2400.0, -2600.0, 200.0, 500.0, 3400.0,
              3800.0, -5500.0, -6000.0, -6500.0, -7000.0, 4200.0)

# Hard exclusion rectangles (world x0, x1, y0, y1): the two existing bay piers,
# the two oyster-bar decks past their tips, the two water-taxi docks, the marina
# field, the port search water, the three day-club islands and the four party
# barges. Built siblings (boardwalk/ferris/carousel/food piers) stay the job of
# the runtime Clearance checks.
EXCL_RECTS = [
    ("bay pier1 deck", 6300.0, 10900.0, 1200.0, 2200.0),
    ("bay pier2 deck", 6300.0, 10200.0, -4800.0, -3800.0),
    ("oyster bar A (poysx)", 11170.0, 13370.0, 1100.0, 2300.0),
    ("oyster bar B (poysx)", 10400.0, 12200.0, -4850.0, -3750.0),
    ("water taxi harbour dock", 7100.0, 10100.0, 3100.0, 6100.0),
    ("water taxi bayfront dock", 6700.0, 9700.0, -9100.0, -6100.0),
    ("marina field", 6200.0, 17700.0, 5400.0, 12100.0),
    ("port search water", 11700.0, 22300.0, 13700.0, 30300.0),
    ("SOLSTICE CAY island", 11950.0, 18050.0, -7800.0, -3200.0),
    ("PALMIRA CAY island", 16950.0, 23050.0, -3800.0, 800.0),
    ("CORALINE CAY island", 18450.0, 24550.0, 1200.0, 5800.0),
    ("NEON TIDE barge", 19900.0, 24100.0, 1300.0, 3700.0),
    ("VELVET CURRENT barge", 18400.0, 22600.0, -4700.0, -2300.0),
    ("GOLDEN WAKE barge", 19900.0, 24100.0, -8700.0, -6300.0),
    ("HARBOUR LIGHT barge", 18400.0, 22600.0, 4300.0, 6700.0),
]

# Reused assets (every path verified under unreal/Content/ on this branch).
REUSED = {
    "white": "/Game/City/Plazas/M_PLZ_White",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "darkmetal": "/Game/City/Furniture/M_Furn_DarkMetal",
    "black": "/Game/Materials/Exterior/M_Ext_Black",
    "stone": "/Game/Bay/MI_Bay_StoneWhite",
    "glass": "/Game/Bay/MI_Bay_GlassTeal",
    "brass": "/Game/City/Storefronts/M_SF_BrassGold",
    "palestone": "/Game/City/Storefronts/M_SF_PaleStone",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "glowwarm": "/Game/City/Signage/M_SGN_GlowWarm",
    "cream": "/Game/City/StreetLife/M_Lifex_UmbCream",
    "navy": "/Game/City/StreetLife/M_Lifex_UmbNavy",
    "candle": "/Game/City/StreetLife/M_Lifex_Candle",
    "counterglow": "/Game/City/StreetLife/M_Lifex_CounterGlow",
    "bottle": "/Game/City/Storefronts/M_SF_Bottle",
    "leaf": "/Game/City/StreetLife/M_Lifex_LeafA",
    "soil": "/Game/City/Furniture/M_Furn_Soil",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

L = []
CNT = {}
TEXTS = []            # (label, text, x, y, z, yaw, size)
LIGHTS = []           # (label, x, y, z, intensity, radius)
MAT = {}
WORLD = None
WATER_IGNORE = []
CLEAR = None
SEABED_CACHE = {}


def log(msg):
    L.append(str(msg))
    print("[ppscx] " + str(msg))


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
    pts = [frame_pt(ox, oy, yaw, lx, ly) for lx in (lx0, lx1) for ly in (ly0, ly1)]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), max(xs), min(ys), max(ys), z0, z1)


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for m_ in comp.get_materials():
        if m_ is not None:
            mel.set_base_material_usage(m_.get_base_material(),
                                        unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances per part key (one mesh + one material per key)."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        e = self.q.setdefault(key, [mesh, mat, [], shadow])
        if e[0] is not mesh and e[0] != mesh:
            raise ValueError("ppscx part %s mixes meshes" % key)
        if e[1] is not mat:
            raise ValueError("ppscx part %s mixes materials" % key)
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
    """Local frame: origin (ROOT_X, cy), yaw 0, +lx east over the water,
    +ly north along the shore, lz up from the pier deck top PT."""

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
        if min(sx, sy, sz) < 0.5:
            bump("degenerate_skipped")
            return
        x, y = self.pt(lx, ly)
        self.b.add(key, CUBE, MAT[mat_key],
                   xform(x, y, self.oz + lz, yaw=self.yaw + dyaw, pitch=pitch, roll=roll,
                         sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0), shadow)

    def cylv(self, key, mat_key, lx, ly, lz0, lz1, r):
        if lz1 - lz0 < 0.5 or r < 0.5:
            bump("degenerate_skipped")
            return
        x, y = self.pt(lx, ly)
        self.b.add(key, CYL, MAT[mat_key],
                   xform(x, y, self.oz + (lz0 + lz1) / 2.0, yaw=self.yaw,
                         sx=r / 50.0, sy=r / 50.0, sz=abs(lz1 - lz0) / 100.0))

    def ell(self, key, mat_key, lx, ly, lz, rx, ry, rz, dyaw=0.0, shadow=True):
        x, y = self.pt(lx, ly)
        self.b.add(key, SPHERE, MAT[mat_key],
                   xform(x, y, self.oz + lz, yaw=self.yaw + dyaw,
                         sx=2.0 * rx / 100.0, sy=2.0 * ry / 100.0, sz=2.0 * rz / 100.0), shadow)

    def seg(self, key, mat_key, p0, p1, r, shadow=True):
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
    """face_deg: 0 = +lx (east, out over the water), 90 = +ly (north),
    180 = -lx (west, back toward the boardwalk), -90 = -ly (south)."""
    x, y = f.pt(lx, ly)
    TEXTS.append(("%02d_%s" % (len(TEXTS), label), text, x, y, f.oz + lz, f.yaw + face_deg, size))
    bump("signs")


def add_light(f, label, lx, ly, lz, intensity, radius):
    x, y = f.pt(lx, ly)
    LIGHTS.append((label, x, y, f.oz + lz, intensity, radius))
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
    # Grey composite decking in two close tones (no saturated brown anywhere),
    # dark substrate, warm ember glow for the fire table.
    MAT["deck_a"] = make_mat("M_Ppscx_DeckA", (0.40, 0.41, 0.43), rough=0.85)
    MAT["deck_b"] = make_mat("M_Ppscx_DeckB", (0.30, 0.31, 0.33), rough=0.85)
    MAT["deck_dark"] = make_mat("M_Ppscx_DeckDark", (0.09, 0.09, 0.10), rough=0.9, metal=0.2)
    MAT["ember"] = make_mat("M_Ppscx_Ember", (0.85, 0.30, 0.08), rough=0.5, emit=1.6)
    bump("materials_made", 4)
    log("materials: %d reused from main, 4 made in %s" % (CNT.get("materials_reused", 0), GAME))


# ------------------------------------------------------------------ text/lights
def spawn_texts():
    n = 0
    for label, words, x, y, z, yaw, size in TEXTS:
        try:
            a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                           unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", words)
            except Exception:  # noqa: BLE001
                c.set_text(words)
            c.set_editor_property("world_size", float(size))
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as ex:  # noqa: BLE001
                log("text alignment not set for %s: %s" % (label, ex))
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
                try:
                    c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
                except Exception as ex:  # noqa: BLE001
                    log("text material not set for %s: %s" % (label, ex))
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Text")
            n += 1
        except Exception as ex:  # noqa: BLE001
            log("text %s not made: %s" % (label, ex))
    log("texts: %d" % n)


def spawn_lights():
    n = 0
    for label, x, y, z, inten, rad in LIGHTS:
        try:
            a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            c = a.point_light_component
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            c.set_editor_property("intensity", float(inten))
            c.set_editor_property("attenuation_radius", float(rad))
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("temperature", 2700.0)
            c.set_editor_property("cast_shadows", False)
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Lights")
            n += 1
        except Exception as ex:  # noqa: BLE001
            log("light %s not made: %s" % (label, ex))
    log("lights: %d" % n)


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
    pts = []
    for lx in (100.0, 1200.0, 2300.0, 3400.0, 4450.0):
        for ly in (-STEM_HALF, 0.0, STEM_HALF):
            pts.append((ROOT_X + lx, cy + ly))
    for lx in (4600.0, 5300.0, 6000.0, 6600.0, 6850.0):
        for ly in (-HEAD_HALF, -550.0, 0.0, 550.0, HEAD_HALF):
            pts.append((ROOT_X + lx, cy + ly))
    return pts


def check_candidate(cy):
    """(True, gz) when a pier centred at cy fits, else (False, reason)."""
    if cy - STEM_HALF < WEST_DECK_Y[0] or cy + STEM_HALF > WEST_DECK_Y[1]:
        return False, "pier root runs off the west deck"
    # Root ground: flat boardwalk at coping height (never a guessed z).
    samples = [(6200.0, cy - 250.0), (6200.0, cy + 250.0),
               (6350.0, cy - 250.0), (6350.0, cy + 250.0)]
    zs = []
    for (x, y) in samples:
        z = CLEAR.ground(x, y, -3400.0)
        if z is None:
            return False, "no ground traced at (%.0f, %.0f)" % (x, y)
        zs.append(z)
    glo, ghi = min(zs), max(zs)
    if ghi - glo > 6.0 or not (ROOT_BAND[0] <= ghi <= ROOT_BAND[1]):
        return False, "root ground %.1f..%.1f is not the flat boardwalk" % (glo, ghi)
    gz = ghi
    # Open water under the pier: the traced floor must sit at bay-floor depth,
    # never on an island, a barge, the slab or dry land.
    for (wx, wy) in ((7500.0, cy), (9000.0, cy), (11000.0, cy), (12500.0, cy),
                     (11000.0, cy - 800.0), (11000.0, cy + 800.0),
                     (12500.0, cy - 800.0), (12500.0, cy + 800.0)):
        zb = _trace_floor(wx, wy)
        if zb is not None and zb > WZ - 20.0:
            return False, "not open water at (%.0f, %.0f): traced floor %.0f" % (wx, wy, zb)
    # River Walk keep-out over the whole footprint.
    if RWK is not None:
        for (x, y) in footprint_points(cy):
            why = RWK.rw_keepout_why(x, y)
            if why:
                return False, "inside the River Walk keep-out (%s) at (%.0f, %.0f)" % (
                    "+".join(why), x, y)
    # Ship channel (city_ocean.py: heading 40 deg): refuse any far-out sample
    # inside the widened wedge. This pier never gets near it.
    for (x, y) in footprint_points(cy):
        if math.hypot(x, y) >= 36000.0:
            d = abs(math.degrees(math.atan2(y, x)) - 40.0)
            if d <= 32.0:
                return False, "inside the north-east ship channel wedge at (%.0f, %.0f)" % (x, y)
    # Hard exclusions for the neighbouring jobs' built pieces and waters.
    stem_rect = (ROOT_X, ROOT_X + STEM_LX1, cy - STEM_HALF, cy + STEM_HALF)
    head_rect = (ROOT_X + STEM_LX1, ROOT_X + HEAD_LX1, cy - HEAD_HALF, cy + HEAD_HALF)
    for (name, x0, x1, y0, y1) in EXCL_RECTS:
        if rects_overlap(stem_rect, (x0, x1, y0, y1)) or rects_overlap(head_rect, (x0, x1, y0, y1)):
            return False, "footprint touches %s" % name
    # city_clear boxes (allow_water=True: the coarse bay-water rectangle is
    # waived, real obstacles are not). Edge-on at margin 0 plus inset copies at
    # the usual 50 cm, plus each destination piece.
    checks = [
        ("stem footprint", 0.0, STEM_LX1, -STEM_HALF, STEM_HALF, WZ - 300.0, PT + 400.0, 0.0),
        ("head footprint", STEM_LX1, HEAD_LX1, -HEAD_HALF, HEAD_HALF, WZ - 300.0, PT + 520.0, 0.0),
        ("stem near-miss", 60.0, STEM_LX1 - 60.0, -STEM_HALF + 60.0, STEM_HALF - 60.0,
         WZ - 300.0, PT + 400.0, 50.0),
        ("head near-miss", STEM_LX1 + 60.0, HEAD_LX1 - 60.0, -HEAD_HALF + 60.0, HEAD_HALF - 60.0,
         WZ - 300.0, PT + 520.0, 50.0),
        ("dining room", DIN[0] - 50.0, DIN[1] + 50.0, DIN[2] - 100.0, DIN[3] + 100.0,
         PT, PT + 430.0, 50.0),
        ("stage", STAGE[0] - 20.0, STAGE[1] + 20.0, STAGE[2] - 100.0, STAGE[3] + 100.0,
         PT, PT + 340.0, 50.0),
        ("entry sign", 60.0, 240.0, -320.0, 320.0, gz - 200.0, gz + 420.0, 50.0),
    ]
    for (what, lx0, lx1, ly0, ly1, z0, z1, margin) in checks:
        b = world_aabb(ROOT_X, cy, 0.0, lx0, lx1, ly0, ly1, z0, z1)
        if not CLEAR.is_clear(b[0], b[1], b[2], b[3], b[4], b[5], margin=margin,
                              what="candidate y %.0f %s" % (cy, what)):
            return False, "%s blocked (see skip line above)" % what
    return True, gz


def claim_pier(cy, gz):
    def claim(lx0, lx1, ly0, ly1, z0, z1):
        b = world_aabb(ROOT_X, cy, 0.0, lx0, lx1, ly0, ly1, z0, z1)
        CLEAR.claim(b[0], b[1], b[2], b[3], b[4], b[5])
    claim(0.0, STEM_LX1, -STEM_HALF, STEM_HALF, WZ - 800.0, PT + 410.0)
    claim(STEM_LX1, HEAD_LX1, -HEAD_HALF, HEAD_HALF, WZ - 800.0, PT + 470.0)
    claim(DIN[0] - 50.0, DIN[1] + 50.0, DIN[2] - 100.0, DIN[3] + 100.0, PT, PT + 430.0)
    claim(STAGE[0] - 20.0, STAGE[1] + 20.0, STAGE[2] - 100.0, STAGE[3] + 100.0, PT, PT + 340.0)
    claim(0.0, 240.0, -STEM_HALF, STEM_HALF, gz - 200.0, gz + 420.0)


# ------------------------------------------------------------------ deck
def _plank_tone(row_i, seg_i):
    return "deck_b" if (row_i * 37 + seg_i * 17) % 11 < 2 else "deck_a"


def plank_field(f, lx0, lx1, ly0, ly1, top_lz, seg_len):
    """Deck planks: ~30 cm boards on a 30 cm pitch, 2 cm gaps, butt-jointed
    every seg_len along lx with the joint staggered per row."""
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


def build_deck(f):
    # Stem substrate + edge fascia (inset 8 cm so fascia faces stay single).
    f.boxr("substrate", "deck_dark", 0.0, STEM_LX1, -STEM_HALF + 8.0, STEM_HALF - 8.0,
           -34.0, -9.0, shadow=False)
    for (ly0, ly1) in ((-STEM_HALF, -STEM_HALF + 8.0), (STEM_HALF - 8.0, STEM_HALF)):
        f.boxr("fascia", "deck_dark", 0.0, STEM_LX1, ly0, ly1, -34.0, -9.0)
    # Head substrate + fascia (west edge, long edges, east end).
    f.boxr("substrate_head", "deck_dark", STEM_LX1, HEAD_LX1 - 8.0,
           -HEAD_HALF + 8.0, HEAD_HALF - 8.0, -34.0, -9.0, shadow=False)
    for (lx0, lx1, ly0, ly1) in (
            (STEM_LX1, HEAD_LX1, -HEAD_HALF, -HEAD_HALF + 8.0),
            (STEM_LX1, HEAD_LX1, HEAD_HALF - 8.0, HEAD_HALF),
            (HEAD_LX1 - 8.0, HEAD_LX1, -HEAD_HALF, HEAD_HALF)):
        f.boxr("fascia_head", "deck_dark", lx0, lx1, ly0, ly1, -34.0, -9.0)
    # Beams: stem transverses + edges, head transverses + edges. Beam tops touch
    # the substrate underside (-34).
    for lx in (600.0, 1500.0, 2400.0, 3300.0, 4100.0):
        f.boxr("beam", "darkmetal", lx - 25.0, lx + 25.0, -285.0, 285.0, -115.0, -34.0)
        for ly in (-255.0, 255.0):
            pile(f, lx, ly)
    for side in (-1.0, 1.0):
        f.boxr("beam_edge", "darkmetal", 0.0, STEM_LX1, side * 320.0 - 25.0, side * 320.0 + 25.0,
               -115.0, -34.0)
    for lx in (600.0, 2400.0, 4100.0):
        for ly in (-320.0, 320.0):
            pile(f, lx, ly)
    for lx in (4900.0, 5700.0, 6500.0):
        f.boxr("beam_head", "darkmetal", lx - 25.0, lx + 25.0, -950.0, 950.0, -115.0, -34.0)
    for side in (-1.0, 1.0):
        f.boxr("beam_edge_head", "darkmetal", STEM_LX1, HEAD_LX1,
               side * 1035.0 - 25.0, side * 1035.0 + 25.0, -115.0, -34.0)
    f.boxr("beam_edge_head", "darkmetal", HEAD_LX1 - 80.0, HEAD_LX1 - 30.0,
           -HEAD_HALF, HEAD_HALF, -115.0, -34.0)
    for (ly0, ly1) in ((-HEAD_HALF, -STEM_HALF), (STEM_HALF, HEAD_HALF)):
        f.boxr("beam_edge_head", "darkmetal", STEM_LX1 + 25.0, STEM_LX1 + 75.0, ly0, ly1,
               -115.0, -34.0)
    for lx in (4900.0, 5700.0, 6500.0):
        for ly in (-900.0, 900.0, -1035.0, 1035.0):
            pile(f, lx, ly)
    for ly in (-1035.0, -900.0, -450.0, 0.0, 450.0, 900.0, 1035.0):
        pile(f, 6850.0, ly)
    # Planks: stem and head at the plateau.
    plank_field(f, 0.0, STEM_LX1, -STEM_HALF, STEM_HALF, 0.0, 900.0)
    plank_field(f, STEM_LX1, HEAD_LX1, -HEAD_HALF, HEAD_HALF, 0.0, 560.0)
    log("deck: stem lx 0..%.0f x %.0f, head %.0f..%.0f x %.0f, piles to traced seabed" % (
        STEM_LX1, 2 * STEM_HALF, STEM_LX1, HEAD_LX1, 2 * HEAD_HALF))


# ------------------------------------------------------------------ rails/lamps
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
    # Stem rails run the whole stem; the root stays open onto the boardwalk.
    for ly in (-STEM_HALF + 15.0, STEM_HALF - 15.0):
        rail_x(f, 60.0, STEM_LX1, ly)
    # Head rails inset 25 cm from the long edges and the west edge either side
    # of the stem junction. The east end rails run beside the stage; the
    # backdrop wall closes the middle behind it.
    rail_x(f, STEM_LX1, HEAD_LX1, -HEAD_HALF + 25.0)
    rail_x(f, STEM_LX1, HEAD_LX1, HEAD_HALF - 25.0)
    rail_y(f, -HEAD_HALF + 25.0, -STEM_HALF, STEM_LX1 + 45.0)
    rail_y(f, STEM_HALF, HEAD_HALF - 25.0, STEM_LX1 + 45.0)
    rail_y(f, -HEAD_HALF + 25.0, STAGE[2] - 125.0, HEAD_LX1 - 45.0)
    rail_y(f, STAGE[3] + 125.0, HEAD_HALF - 25.0, HEAD_LX1 - 45.0)
    bump("railings")
    log("railings: both stem edges, both head long edges, east end beside the stage")


def pier_lamp(f, lx, ly):
    f.cylv("lamp_base", "darkmetal", lx, ly, 0.0, 14.0, 17.0)
    f.cylv("lamp_post", "black", lx, ly, 14.0, 306.0, 6.0)
    f.cylv("lamp_collar", "darkmetal", lx, ly, 298.0, 310.0, 9.0)
    f.ell("lamp_globe", "bulb", lx, ly, 322.0, 17.0, 17.0, 19.0, shadow=False)
    f.cylv("lamp_cap", "darkmetal", lx, ly, 338.0, 344.0, 23.0)
    bump("lamps")


def bollard(f, lx, ly):
    f.cylv("bollard_base", "darkmetal", lx, ly, 0.0, 10.0, 13.0)
    f.cylv("bollard_post", "black", lx, ly, 10.0, 52.0, 8.0)
    f.ell("bollard_globe", "bulb", lx, ly, 60.0, 9.0, 9.0, 10.0, shadow=False)
    bump("bollards")


def festoon(f, lx, half=335.0):
    pts = [(lx, -half, 300.0), (lx, -half / 2.0, 278.0), (lx, 0.0, 270.0),
           (lx, half / 2.0, 278.0), (lx, half, 300.0)]
    for p0, p1 in zip(pts, pts[1:]):
        f.seg("festoon_wire", "black", p0, p1, 1.6, shadow=False)
    for (bx, by, bz) in pts[1:-1]:
        f.ell("festoon_bulb", "bulb", bx, by, bz - 5.0, 5.0, 5.0, 6.0, shadow=False)
    bump("festoons")


def build_lamps(f):
    for lx in (1500.0, 3000.0):
        for side in (-1.0, 1.0):
            pier_lamp(f, lx, side * (STEM_HALF - 45.0))
        festoon(f, lx, half=STEM_HALF - 15.0)
    for (lx, ly) in ((4560.0, -800.0), (4560.0, 800.0), (6780.0, -800.0), (6780.0, 800.0)):
        pier_lamp(f, lx, ly)
    bollard(f, 4520.0, -420.0)
    bollard(f, 4520.0, 420.0)
    bollard(f, 4600.0, -620.0)
    bollard(f, 4600.0, 620.0)
    add_light(f, "stem_a", 1500.0, 0.0, 320.0, 600.0, 1300.0)
    add_light(f, "stem_b", 3000.0, 0.0, 320.0, 600.0, 1300.0)
    add_light(f, "head_w", 4550.0, 0.0, 320.0, 800.0, 1600.0)
    log("lamps: globe posts on stem and head, festoons, 4 bollards, 3 lights (5 more inside)")


# ------------------------------------------------------------------ entry sign
def build_entry_sign(f, gz_lz):
    for side in (-1.0, 1.0):
        f.cylv("sign_base", "darkmetal", 150.0, side * 290.0, gz_lz, gz_lz + 12.0, 20.0)
        f.cylv("sign_post", "white", 150.0, side * 290.0, gz_lz, gz_lz + 360.0, 9.0)
    f.boxr("sign_panel", "black", 135.0, 175.0, -320.0, 320.0, gz_lz + 295.0, gz_lz + 390.0)
    f.boxr("sign_trim", "brass", 132.0, 178.0, -320.0, 320.0, gz_lz + 390.0, gz_lz + 398.0)
    f.boxr("sign_led", "glowwarm", 130.0, 136.0, -300.0, 300.0, gz_lz + 300.0, gz_lz + 307.0,
           shadow=False)
    f.boxr("sign_led", "glowwarm", 174.0, 180.0, -300.0, 300.0, gz_lz + 300.0, gz_lz + 307.0,
           shadow=False)
    add_text(f, "entry_land", CLUB_NAME, 132.0, 0.0, gz_lz + 342.0, 180.0, 44.0)
    add_text(f, "entry_pier", CLUB_NAME, 178.0, 0.0, gz_lz + 342.0, 0.0, 44.0)
    bump("entry_signs")
    log("entry sign at the pier root: posts, panel, brass trim, lit strips, name on both faces")


# ------------------------------------------------------------------ dining room shell
def build_dining_shell(f):
    x0, x1, y0, y1 = DIN
    # Floor slab (top lz 12) with a dark nosing round its edge.
    f.boxr("din_floor", "stone", x0, x1, y0, y1, 0.0, 12.0)
    f.boxr("din_nosing", "deck_dark", x0 - 6.0, x1 + 6.0, y0 - 6.0, y0, 0.0, 12.0, shadow=False)
    f.boxr("din_nosing", "deck_dark", x0 - 6.0, x1 + 6.0, y1, y1 + 6.0, 0.0, 12.0, shadow=False)
    # End walls, cream stone, full height. The west wall leaves a 160 cm double
    # doorway in the middle (ly -80..80) onto the stem walk.
    f.boxr("din_wall_w", "white", x0, x0 + 80.0, y0, -80.0, 0.0, 380.0)
    f.boxr("din_wall_w", "white", x0, x0 + 80.0, 80.0, y1, 0.0, 380.0)
    f.boxr("din_door_head", "white", x0, x0 + 80.0, -80.0, 80.0, 300.0, 380.0)
    # Open door leaves, glass, slid back against the inner wall faces.
    for side in (-1.0, 1.0):
        f.boxr("din_door_leaf", "glass", x0 + 82.0, x0 + 88.0, side * 84.0, side * (84.0 + 76.0),
               12.0, 292.0, shadow=False)
        f.boxr("din_door_pull", "brass", x0 + 89.0, x0 + 93.0, side * 150.0, side * 154.0,
               130.0, 170.0, shadow=False)
    # Threshold butting the floor edge to edge (same top, never stacked).
    f.boxr("din_threshold", "stone", x0 - 60.0, x0, -80.0, 80.0, 0.0, 12.0, shadow=False)
    # East end wall, solid, with a brass picture rail.
    f.boxr("din_wall_e", "white", x1 - 80.0, x1, y0, y1, 0.0, 380.0)
    f.boxr("din_rail_e", "brass", x1 - 84.0, x1 - 80.0, y0 + 20.0, y1 - 20.0, 240.0, 248.0,
           shadow=False)
    # Glass fronts: stone kerb, glass panes, slim black mullions, header band
    # with a warm LED line under it.
    for side in (-1.0, 1.0):
        f.boxr("din_kerb", "stone", x0, x1,
               min(side * 544.0, side * 550.0), max(side * 544.0, side * 550.0), 0.0, 40.0)
        f.boxr("din_glass", "glass", x0 + 80.0, x1 - 80.0,
               min(side * 544.0, side * 550.0), max(side * 544.0, side * 550.0),
               40.0, 340.0, shadow=False)
        n = max(1, int(round((x1 - x0 - 160.0) / 150.0)))
        for i in range(n + 1):
            lx = x0 + 80.0 + (x1 - x0 - 160.0) * i / n
            f.boxr("din_mullion", "black", lx - 6.0, lx + 6.0,
                   min(side * 542.0, side * 552.0), max(side * 542.0, side * 552.0),
                   40.0, 340.0)
        f.boxr("din_header", "black", x0, x1,
               min(side * 538.0, side * 556.0), max(side * 538.0, side * 556.0),
               340.0, 380.0)
        f.boxr("din_led", "glowwarm", x0 + 20.0, x1 - 20.0,
               min(side * 536.0, side * 540.0), max(side * 536.0, side * 540.0),
               340.0, 346.0, shadow=False)
    # Roof slab with overhangs, dark fascia, pale coping on top.
    f.boxr("din_roof", "white", x0 - 50.0, x1 + 50.0, y0 - 100.0, y1 + 100.0, 380.0, 408.0)
    f.boxr("din_fascia", "black", x0 - 42.0, x1 + 42.0, y0 - 100.0, y0 - 92.0, 380.0, 408.0)
    f.boxr("din_fascia", "black", x0 - 42.0, x1 + 42.0, y1 + 92.0, y1 + 100.0, 380.0, 408.0)
    f.boxr("din_fascia", "black", x0 - 50.0, x0 - 42.0, y0 - 100.0, y1 + 100.0, 380.0, 408.0)
    f.boxr("din_fascia", "black", x1 + 42.0, x1 + 50.0, y0 - 100.0, y1 + 100.0, 380.0, 408.0)
    f.boxr("din_coping", "palestone", x0 - 30.0, x1 + 30.0, y0 - 80.0, y1 + 80.0, 408.0, 416.0,
           shadow=False)
    # Lit name on the west fascia (pier approach), the east fascia (over water)
    # and the south fascia (terrace side).
    add_text(f, "din_west", CLUB_NAME, x0 - 52.0, 0.0, 360.0, 180.0, 44.0)
    add_text(f, "din_east", CLUB_NAME, x1 + 52.0, 0.0, 360.0, 0.0, 44.0)
    add_text(f, "din_south", CLUB_SUB, (x0 + x1) / 2.0, y1 + 102.0, 394.0, -90.0, 36.0)
    bump("dining_shells")
    log("dining shell lx %.0f..%.0f: floor, end walls with open doorway, glass fronts, roof, name" % (
        x0, x1))


# ------------------------------------------------------------------ piano lounge + bar + seating
def grand_piano(f, lx_c, ly_c, fz=12.0):
    """A black grand piano on a stone riser with a brass nosing, facing west."""
    f.boxr("piano_riser", "stone", lx_c - 10.0, lx_c + 310.0, ly_c - 190.0, ly_c + 190.0,
           fz, fz + 30.0)
    f.boxr("piano_nosing", "brass", lx_c - 10.0, lx_c - 2.0, ly_c - 190.0, ly_c + 190.0,
           fz + 24.0, fz + 30.0, shadow=False)
    rz = fz + 30.0
    for (dx, dy) in ((40.0, -60.0), (40.0, 60.0), (260.0, 0.0)):
        f.cylv("piano_leg", "black", lx_c + dx, ly_c + dy, rz, rz + 62.0, 6.0)
    # Body: main block plus a tapered tail toward the east, butting edge to edge.
    f.boxr("piano_body", "black", lx_c, lx_c + 210.0, ly_c - 75.0, ly_c + 75.0, rz + 62.0, rz + 88.0)
    f.boxc("piano_tail", "black", lx_c + 250.0, ly_c, rz + 75.0, 80.0, 110.0, 26.0, dyaw=0.0)
    f.boxr("piano_rim", "black", lx_c - 4.0, lx_c + 214.0, ly_c - 79.0, ly_c - 75.0,
           rz + 62.0, rz + 88.0, shadow=False)
    f.boxr("piano_rim", "black", lx_c - 4.0, lx_c + 214.0, ly_c + 75.0, ly_c + 79.0,
           rz + 62.0, rz + 88.0, shadow=False)
    # Keys on the west face: white bed plus black sharps.
    f.boxr("piano_keybed", "white", lx_c - 34.0, lx_c, ly_c - 61.0, ly_c + 61.0,
           rz + 62.0, rz + 70.0)
    for i in range(14):
        ly = ly_c - 56.0 + i * 8.6
        f.boxr("piano_sharp", "black", lx_c - 30.0, lx_c - 12.0, ly, ly + 4.6,
               rz + 70.0, rz + 74.0, shadow=False)
    # Lid propped open on a stick, pedals, bench.
    f.boxc("piano_lid", "black", lx_c + 115.0, ly_c, rz + 118.0, 230.0, 160.0, 4.0,
           pitch=24.0, shadow=False)
    f.seg("piano_stick", "brass", (lx_c + 150.0, ly_c + 40.0, rz + 88.0),
          (lx_c + 185.0, ly_c + 40.0, rz + 150.0), 2.0, shadow=False)
    f.boxr("piano_pedal", "brass", lx_c + 10.0, lx_c + 40.0, ly_c - 15.0, ly_c + 15.0,
           rz + 2.0, rz + 10.0, shadow=False)
    f.boxr("bench_seat", "black", lx_c - 110.0, lx_c - 50.0, ly_c - 28.0, ly_c + 28.0,
           rz + 46.0, rz + 56.0)
    for (dx, dy) in ((-104.0, -22.0), (-104.0, 22.0), (-56.0, -22.0), (-56.0, 22.0)):
        f.boxr("bench_leg", "black", lx_c + dx - 3.0, lx_c + dx + 3.0, ly_c + dy - 3.0,
               ly_c + dy + 3.0, rz, rz + 46.0)
    bump("pianos")
    log("grand piano on a riser at lx %.0f, facing the room" % lx_c)


def bottle_row(f, key, lx0, lx1, ly, z, count, mat_key="bottle"):
    for i in range(count):
        lx = lx0 + (lx1 - lx0) * i / max(1, count - 1)
        f.cylv(key, mat_key, lx, ly, z, z + 26.0, 5.0)
        f.cylv(key, mat_key, lx, ly, z + 26.0, z + 34.0, 2.0)


def build_bar(f):
    x0, x1 = 4950.0, 5850.0
    # Back cabinet against the north wall with mirror strips between the shelf
    # heights, lit shelves with necked bottles, and menu boards proud of the
    # cabinet end faces.
    f.boxr("bar_cabinet", "black", x0, x1, 420.0, 540.0, 12.0, 250.0)
    for (mz0, mz1) in ((122.0, 158.0), (167.0, 203.0)):
        f.boxr("bar_mirror", "glass", x0 + 60.0, x1 - 60.0, 416.0, 420.0, mz0, mz1,
               shadow=False)
    for z_top in (120.0, 165.0, 210.0):
        f.boxr("bar_shelf", "white", x0 + 40.0, x1 - 40.0, 380.0, 420.0, z_top - 5.0, z_top)
        bottle_row(f, "bar_bottle", x0 + 90.0, x1 - 90.0, 400.0, z_top, 8)
    # Vertical light bars on the cabinet face, clear of the shelf ends.
    for (ex0, ex1) in ((x0 + 10.0, x0 + 34.0), (x1 - 34.0, x1 - 10.0)):
        f.boxr("bar_shelf_led", "glowwarm", ex0, ex1, 412.0, 420.0, 115.0, 220.0,
               shadow=False)
    f.boxr("bar_menu", "black", x0 - 6.0, x0 - 2.0, 440.0, 520.0, 130.0, 220.0)
    f.boxr("bar_menu_glow", "counterglow", x0 - 6.0, x0 - 4.0, 448.0, 512.0, 138.0, 212.0,
           shadow=False)
    f.boxr("bar_menu", "black", x1 + 2.0, x1 + 6.0, 440.0, 520.0, 130.0, 220.0)
    f.boxr("bar_menu_glow", "counterglow", x1 + 4.0, x1 + 6.0, 448.0, 512.0, 138.0, 212.0,
           shadow=False)
    # Counter with a stone top, LED under the front beam, brass foot rail on
    # brackets, four drum stools on the room side.
    f.boxr("bar_body", "black", x0 + 50.0, x1 - 50.0, 180.0, 330.0, 12.0, 105.0)
    f.boxr("bar_top", "palestone", x0 + 30.0, x1 - 30.0, 160.0, 350.0, 105.0, 115.0)
    f.boxr("bar_led", "glowwarm", x0 + 40.0, x1 - 40.0, 174.0, 180.0, 88.0, 95.0, shadow=False)
    f.seg("bar_footrail", "brass", (x0 + 60.0, 150.0, 42.0), (x1 - 60.0, 150.0, 42.0), 2.5)
    for lx in (x0 + 120.0, x1 - 120.0):
        f.boxr("bar_bracket", "brass", lx - 4.0, lx + 4.0, 150.0, 182.0, 30.0, 42.0, shadow=False)
    for i, lx in enumerate((x0 + 170.0, x0 + 420.0, x1 - 420.0, x1 - 170.0)):
        f.cylv("stool_post", "darkmetal", lx, 90.0, 12.0, 62.0, 4.0)
        f.cylv("stool_seat", "navy", lx, 90.0, 62.0, 76.0, 22.0)
        f.cylv("stool_ring", "steel", lx, 90.0, 30.0, 34.0, 16.0)
    bump("stools", 4)
    # Counter props: bowls and glasses.
    f.cylv("bar_bowl", "white", x0 + 200.0, 255.0, 115.0, 123.0, 20.0)
    f.ell("bar_fruit", "candle", x0 + 200.0, 255.0, 127.0, 14.0, 14.0, 8.0, shadow=False)
    for i, lx in enumerate((x0 + 350.0, x0 + 430.0, x0 + 510.0)):
        f.cylv("bar_glass", "glass", lx, 255.0, 115.0, 131.0, 6.0)
    # Pendant row over the counter.
    for lx in (x0 + 200.0, (x0 + x1) / 2.0, x1 - 200.0):
        pendant(f, lx, 255.0, 380.0)
    add_light(f, "bar", (x0 + x1) / 2.0, 300.0, 300.0, 1200.0, 1500.0)
    bump("bars")
    log("bar lx %.0f..%.0f: cabinet, mirror, lit shelves, counter, stools, pendants" % (x0, x1))


def pendant(f, lx, ly, ceil_lz, drop=120.0):
    f.cylv("pendant_cord", "black", lx, ly, ceil_lz - drop, ceil_lz, 1.2)
    f.cylv("pendant_shade", "black", lx, ly, ceil_lz - drop - 22.0, ceil_lz - drop, 14.0)
    f.ell("pendant_bulb", "bulb", lx, ly, ceil_lz - drop - 28.0, 6.0, 6.0, 7.0, shadow=False)
    bump("pendants")


def dining_chair(f, lx, ly, face):
    """A dining chair facing face (deg, local): seat, back, cushion, four legs."""
    rad = math.radians(face)
    dx, dy = math.sin(rad), math.cos(rad)
    f.boxc("chair_seat", "darkmetal", lx, ly, 57.0, 46.0, 46.0, 7.0, dyaw=face)
    f.boxc("chair_cushion", "navy", lx, ly, 63.0, 42.0, 42.0, 5.0, dyaw=face, shadow=False)
    bx, by = lx - dx * 21.0, ly - dy * 21.0
    f.boxc("chair_back", "darkmetal", bx, by, 88.0, 44.0, 6.0, 55.0, dyaw=face)
    f.boxc("chair_back_pad", "navy", bx + dx * 4.0, by + dy * 4.0, 92.0, 38.0, 4.0, 45.0,
           dyaw=face, shadow=False)
    for (ox, oy) in ((-18.0, -18.0), (18.0, -18.0), (-18.0, 18.0), (18.0, 18.0)):
        c, s = math.cos(rad), math.sin(rad)
        f.boxr("chair_leg", "darkmetal", lx + c * ox - s * oy - 3.0, lx + c * ox - s * oy + 3.0,
               ly + s * ox + c * oy - 3.0, ly + s * ox + c * oy + 3.0, 12.0, 54.0)
    bump("chairs")


def candle_set(f, lx, ly, z):
    f.cylv("candle_holder", "brass", lx, ly, z, z + 4.0, 7.0)
    f.cylv("candle_stick", "candle", lx, ly, z + 4.0, z + 16.0, 3.0)
    f.ell("candle_flame", "bulb", lx, ly, z + 20.0, 2.5, 2.5, 3.5, shadow=False)
    bump("candles")


def round_table(f, lx, ly, fz=12.0):
    f.cylv("table_base", "darkmetal", lx, ly, fz, fz + 6.0, 30.0)
    f.cylv("table_ped", "darkmetal", lx, ly, fz + 6.0, fz + 66.0, 5.0)
    f.cylv("table_top", "palestone", lx, ly, fz + 66.0, fz + 72.0, 62.0)
    candle_set(f, lx, ly, fz + 72.0)
    for i, deg in enumerate((20.0, 140.0, 260.0)):
        rad = math.radians(deg)
        dining_chair(f, lx + math.sin(rad) * 105.0, ly + math.cos(rad) * 105.0,
                     face=(deg + 180.0) % 360.0)
    pendant(f, lx, ly, 380.0, drop=200.0)
    bump("tables")


def booth(f, lx_c):
    """One booth against the south glass: bench, table, pendant."""
    f.boxr("booth_base", "darkmetal", lx_c - 110.0, lx_c + 110.0, 330.0, 470.0, 12.0, 45.0)
    f.boxr("booth_seat", "navy", lx_c - 110.0, lx_c + 110.0, 330.0, 470.0, 45.0, 55.0)
    f.boxr("booth_back", "navy", lx_c - 110.0, lx_c + 110.0, 470.0, 500.0, 55.0, 140.0)
    f.boxr("booth_back_panel", "darkmetal", lx_c - 110.0, lx_c + 110.0, 500.0, 508.0, 12.0, 140.0)
    f.boxr("booth_table_top", "palestone", lx_c - 100.0, lx_c + 100.0, 200.0, 300.0, 72.0, 78.0)
    f.boxr("booth_table_ped", "darkmetal", lx_c - 12.0, lx_c + 12.0, 230.0, 270.0, 12.0, 72.0)
    f.boxr("booth_table_base", "darkmetal", lx_c - 50.0, lx_c + 50.0, 220.0, 280.0, 12.0, 18.0)
    candle_set(f, lx_c, 250.0, 78.0)
    dining_chair(f, lx_c - 60.0, 130.0, face=0.0)
    dining_chair(f, lx_c + 60.0, 130.0, face=0.0)
    pendant(f, lx_c, 250.0, 380.0, drop=190.0)
    bump("booths")


def build_interior(f):
    grand_piano(f, 6080.0, -80.0)
    build_bar(f)
    for lx_c in (5000.0, 5330.0, 5660.0, 5990.0):
        booth(f, lx_c)
    round_table(f, 5230.0, -140.0)
    round_table(f, 5230.0, 140.0)
    round_table(f, 5650.0, -140.0)
    round_table(f, 5650.0, 140.0)
    add_light(f, "dining", 5440.0, 0.0, 330.0, 1400.0, 1700.0)
    log("interior: piano lounge, bar, 4 booths, 4 centre tables, candles, pendants")


# ------------------------------------------------------------------ terrace
def umbrella_table(f, lx, ly):
    f.cylv("out_table_base", "darkmetal", lx, ly, 0.0, 6.0, 28.0)
    f.cylv("out_table_ped", "darkmetal", lx, ly, 6.0, 66.0, 5.0)
    f.cylv("out_table_top", "stone", lx, ly, 66.0, 72.0, 58.0)
    candle_set(f, lx, ly, 72.0)
    dining_chair(f, lx - 100.0, ly, face=90.0)
    dining_chair(f, lx + 100.0, ly, face=-90.0)
    # Umbrella on its own pole behind the table, clear of chairs.
    f.cylv("umb_pole", "darkmetal", lx, ly + 150.0, 0.0, 250.0, 4.0)
    f.cylv("umb_canopy", "cream", lx, ly + 150.0, 248.0, 258.0, 155.0)
    f.ell("umb_finial", "brass", lx, ly + 150.0, 262.0, 5.0, 5.0, 6.0, shadow=False)
    bump("umbrella_tables")


def lounge_chair(f, lx, ly, face):
    rad = math.radians(face)
    dx, dy = math.sin(rad), math.cos(rad)
    f.boxc("lounge_seat", "navy", lx, ly, 32.0, 60.0, 60.0, 12.0, dyaw=face)
    f.boxc("lounge_back", "navy", lx - dx * 32.0, ly - dy * 32.0, 58.0, 60.0, 12.0, 55.0,
           dyaw=face, pitch=-22.0)
    for (ox, oy) in ((-24.0, -24.0), (24.0, -24.0), (-24.0, 24.0), (24.0, 24.0)):
        c, s = math.cos(rad), math.sin(rad)
        f.boxr("lounge_leg", "darkmetal", lx + c * ox - s * oy - 3.0, lx + c * ox - s * oy + 3.0,
               ly + s * ox + c * oy - 3.0, ly + s * ox + c * oy + 3.0, 0.0, 28.0)
    bump("lounge_chairs")


def planter(f, lx, ly):
    f.boxr("planter_box", "concrete", lx - 60.0, lx + 60.0, ly - 60.0, ly + 60.0, 0.0, 55.0)
    f.boxr("planter_soil", "soil", lx - 52.0, lx + 52.0, ly - 52.0, ly + 52.0, 46.0, 53.0,
           shadow=False)
    f.ell("shrub", "leaf", lx, ly, 95.0, 42.0, 42.0, 40.0)
    f.ell("shrub", "leaf", lx - 18.0, ly + 10.0, 128.0, 28.0, 28.0, 26.0, shadow=False)
    f.ell("shrub", "leaf", lx + 20.0, ly - 8.0, 122.0, 24.0, 24.0, 22.0, shadow=False)
    bump("planters")


def litter_bin(f, lx, ly):
    f.cylv("bin_body", "darkmetal", lx, ly, 0.0, 78.0, 26.0)
    f.cylv("bin_rim", "steel", lx, ly, 78.0, 86.0, 28.0)
    f.boxr("bin_slot", "black", lx - 26.0, lx + 26.0, ly - 4.0, ly + 4.0, 58.0, 70.0, shadow=False)
    bump("bins")


def bench(f, lx, ly, face):
    """A stone-and-steel bench facing face (deg, local)."""
    rad = math.radians(face)
    dx, dy = math.sin(rad), math.cos(rad)
    c, s = math.cos(rad), math.sin(rad)
    f.boxc("bench_seat", "stone", lx, ly, 48.0, 200.0, 55.0, 10.0, dyaw=face)
    bx, by = lx - dx * 28.0, ly - dy * 28.0
    f.boxc("bench_back", "stone", bx, by, 80.0, 200.0, 10.0, 60.0, dyaw=face)
    for off in (-80.0, 80.0):
        px, py = lx + c * off, ly + s * off
        f.boxr("bench_leg", "darkmetal", px - 6.0, px + 6.0, py - 6.0, py + 6.0, 0.0, 44.0)
    bump("benches")


def string_lights(f, corners, height=300.0):
    """Catenary bulb strings round a pole ring (corners: [(lx, ly)])."""
    for (lx, ly) in corners:
        f.cylv("string_pole", "darkmetal", lx, ly, 0.0, height, 4.0)
        f.ell("string_cap", "brass", lx, ly, height + 4.0, 5.0, 5.0, 5.0, shadow=False)
    ring = corners + [corners[0]]
    for (x0, y0), (x1, y1) in zip(ring, ring[1:]):
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        f.seg("string_wire", "black", (x0, y0, height), (mx, my, height - 28.0), 1.4, shadow=False)
        f.seg("string_wire", "black", (mx, my, height - 28.0), (x1, y1, height), 1.4, shadow=False)
        for t in (0.25, 0.5, 0.75):
            bx = x0 + (x1 - x0) * t
            by = y0 + (y1 - y0) * t
            bz = height - 28.0 * (1.0 - abs(t - 0.5) * 2.0) - 8.0
            f.ell("string_bulb", "bulb", bx, by, bz, 4.5, 4.5, 5.5, shadow=False)
    bump("string_rings")


def build_terrace(f):
    # South terrace: three umbrella tables with chairs.
    for (lx, ly) in ((5000.0, 830.0), (5600.0, 830.0), (6200.0, 830.0)):
        umbrella_table(f, lx, ly)
    string_lights(f, [(4720.0, 680.0), (6480.0, 680.0), (6480.0, 1000.0), (4720.0, 1000.0)])
    add_light(f, "terrace_s", 5600.0, 830.0, 290.0, 900.0, 1500.0)
    # North terrace: fire table with a glass guard, four lounge chairs.
    f.boxr("fire_base", "stone", 5500.0, 5720.0, -890.0, -780.0, 0.0, 45.0)
    f.boxr("fire_trim", "brass", 5500.0, 5720.0, -890.0, -884.0, 45.0, 50.0, shadow=False)
    f.boxr("fire_trim", "brass", 5500.0, 5720.0, -786.0, -780.0, 45.0, 50.0, shadow=False)
    f.boxr("fire_ember", "ember", 5520.0, 5700.0, -876.0, -794.0, 45.0, 55.0, shadow=False)
    for (gx0, gx1, gy0, gy1) in ((5514.0, 5706.0, -882.0, -878.0), (5514.0, 5706.0, -792.0, -788.0),
                                 (5514.0, 5518.0, -882.0, -788.0), (5702.0, 5706.0, -882.0, -788.0)):
        f.boxr("fire_glass", "glass", gx0, gx1, gy0, gy1, 45.0, 95.0, shadow=False)
    for (lx, ly, face) in ((5330.0, -835.0, 90.0), (5890.0, -835.0, -90.0),
                           (5610.0, -680.0, 180.0), (5610.0, -990.0, 0.0)):
        lounge_chair(f, lx, ly, face)
    add_light(f, "fire", 5610.0, -835.0, 160.0, 700.0, 1100.0)
    # Dressing: planters at the head corners and stem, bins, benches facing west.
    for (lx, ly) in ((4580.0, -980.0), (4580.0, 980.0), (6820.0, -980.0), (6820.0, 980.0),
                     (1200.0, -250.0), (1200.0, 250.0)):
        planter(f, lx, ly)
    litter_bin(f, 4520.0, -520.0)
    litter_bin(f, 4520.0, 520.0)
    bench(f, 2400.0, -220.0, 180.0)
    bench(f, 2400.0, 220.0, 0.0)
    log("terrace: 3 umbrella tables, string lights, fire table, loungers, planters, bins, benches")


# ------------------------------------------------------------------ stage
def build_stage(f):
    x0, x1, y0, y1 = STAGE
    cx = (x0 + x1) / 2.0
    # Riser with a dark skirt nosing.
    f.boxr("stage_riser", "stone", x0, x1, y0, y1, 0.0, 40.0)
    f.boxr("stage_skirt", "black", x0, x0 + 8.0, y0, y1, 0.0, 40.0, shadow=False)
    f.boxr("stage_skirt", "black", x1 - 8.0, x1, y0, y1, 0.0, 40.0, shadow=False)
    f.boxr("stage_skirt", "black", x0, x1, y0, y0 + 8.0, 0.0, 40.0, shadow=False)
    f.boxr("stage_skirt", "black", x0, x1, y1 - 8.0, y1, 0.0, 40.0, shadow=False)
    f.boxr("stage_nosing", "brass", x0, x0 + 10.0, y0, y1, 34.0, 40.0, shadow=False)
    # Backdrop at the east edge: white wall, black frame, lit name facing west.
    f.boxr("stage_back", "white", x1 - 40.0, x1, y0, y1, 40.0, 300.0)
    for side in (-1.0, 1.0):
        f.boxr("stage_frame", "black", x1 - 48.0, x1 - 40.0,
               min(side * 388.0, side * 400.0), max(side * 388.0, side * 400.0),
               40.0, 300.0)
    f.boxr("stage_frame", "black", x1 - 48.0, x1 - 40.0, y0 + 12.0, y1 - 12.0, 292.0, 300.0)
    f.boxr("stage_band", "glowwarm", x1 - 46.0, x1 - 40.0, y0 + 40.0, y1 - 40.0, 240.0, 256.0,
           shadow=False)
    add_text(f, "stage_name", CLUB_NAME, x1 - 50.0, 0.0, 170.0, 180.0, 40.0)
    # Speaker stacks on the stage corners: two boxes each with a grille inset.
    for side in (-1.0, 1.0):
        ly = side * 330.0
        f.boxr("stage_speaker", "black", x0 + 20.0, x0 + 100.0, ly - 40.0, ly + 40.0, 40.0, 190.0)
        f.boxr("stage_speaker", "black", x0 + 20.0, x0 + 100.0, ly - 35.0, ly + 35.0, 190.0, 260.0)
        f.boxr("stage_grille", "deck_dark", x0 + 18.0, x0 + 22.0, ly - 32.0, ly + 32.0,
               60.0, 170.0, shadow=False)
    # Mic stand centre stage: base, pole, boom, capsule.
    f.cylv("mic_base", "darkmetal", cx, 0.0, 40.0, 46.0, 16.0)
    f.cylv("mic_pole", "darkmetal", cx, 0.0, 46.0, 190.0, 2.5)
    f.seg("mic_boom", "darkmetal", (cx, 0.0, 190.0), (cx - 70.0, 0.0, 215.0), 2.0)
    f.ell("mic_head", "black", cx - 76.0, 0.0, 216.0, 6.0, 6.0, 8.0, shadow=False)
    add_light(f, "stage", cx, 0.0, 290.0, 1000.0, 1400.0)
    bump("stages")
    log("stage lx %.0f..%.0f: riser, backdrop with lit name, speakers, mic stand" % (x0, x1))


# ------------------------------------------------------------------ run
def build_section(name, fn, f):
    snap = f.b.snapshot()
    n_texts = len(TEXTS)
    n_lights = len(LIGHTS)
    cnt_before = dict(CNT)
    try:
        fn(f)
        return True
    except Exception:  # noqa: BLE001
        f.b.rollback(snap)
        del TEXTS[n_texts:]
        del LIGHTS[n_lights:]
        CNT.clear()
        CNT.update(cnt_before)
        log("%s: builder failed, its pieces were dropped:\n%s" % (name, traceback.format_exc()[-1200:]))
        return False


def run():
    global CLEAR, WORLD, WATER_IGNORE
    build_materials()
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    WATER_IGNORE = [a for a in eas.get_all_level_actors() if "water" in a.get_actor_label().lower()]
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    if RWK is None:
        log("rw_keepout not importable: keep-out checks skipped (shipping wedge still checked)")
    cy = gz = None
    for cand in CANDIDATES:
        ok, out = check_candidate(cand)
        if ok:
            cy, gz = cand, out
            log("pier centre y %.0f: root boardwalk top %.1f, all checks passed" % (cy, gz))
            break
        log("candidate y %.0f refused: %s" % (cand, out))
    if cy is None:
        log("no pier centre passed; nothing built")
        return False
    claim_pier(cy, gz)
    bt = Batch()
    f = Frame(bt, ROOT_X, cy, PT, yaw=0.0)
    gz_lz = gz - PT  # boardwalk top in deck-local height (about -1)
    build_deck(f)
    build_railings(f)
    build_entry_sign(f, gz_lz)
    build_lamps(f)
    ok_all = True
    ok_all &= build_section("dining shell", build_dining_shell, f)
    ok_all &= build_section("interior", build_interior, f)
    ok_all &= build_section("terrace", build_terrace, f)
    ok_all &= build_section("stage", build_stage, f)
    actors, instances = bt.flush()
    spawn_texts()
    spawn_lights()
    log("built: pier at y %.0f (stem 45 m + 24x22 m head), glass dining room, piano lounge, "
        "bar, booths, terrace, stage, entry sign; %d ISM actors, %d instances, %d texts, %d lights" % (
            cy, actors, instances, len(TEXTS), len(LIGHTS)))
    log("note: the boardwalk rail still crosses the pier root at x ~6485; "
        "the PC opens a gate there (bay-pier precedent), this script touches nothing existing")
    if not ok_all:
        log("WARNING: one or more sections were dropped (see above); the pier stands without them")
    return True


def main():
    try:
        # Re-check every reused asset before touching the old build, so a
        # missing asset leaves the previous build standing.
        missing = [p for p in list(REUSED.values()) + [CUBE, CYL, SPHERE, TEXT_MAT]
                   if not unreal.EditorAssetLibrary.does_asset_exist(p)]
        if missing:
            log("missing assets, old build left intact: %s" % ", ".join(missing))
            raise RuntimeError("missing assets: %s" % ", ".join(missing))
        for a in eas.get_all_level_actors():
            if a.get_actor_label().startswith(P):
                eas.destroy_actor(a)
        log("removed previous %s actors" % P)
        ok = run()
        log("counts: %s" % (", ".join("%s %d" % kv for kv in sorted(CNT.items())) or "none"))
        log("skipped by clearance: %d" % (CLEAR.skipped if CLEAR else 0))
        log("DONE" if ok else "DONE (nothing built)")
    except Exception:
        log("ERROR:\n" + traceback.format_exc())
        print("[ppscx] ERROR\n" + traceback.format_exc())
    finally:
        if LOG_PATH:
            try:
                with open(LOG_PATH, "w") as fh:
                    fh.write("\n".join(L) + "\n")
            except Exception as ex:  # noqa: BLE001
                print("[ppscx] log not written: %s" % ex)


main()
