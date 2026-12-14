"""1049. par_boardwalk_arcades (label prefix pbwax_, folder City/Paradise/BoardwalkArcades).

SWARM.md table row 1049, word for word:
    "Boardwalk arcades: a wooden boardwalk with arcades, ice cream stands and a carousel | `pbwax_` | `City/Paradise/BoardwalkArcades` |  | open"

Ryan's utopia rule (Dec 13), word for word: "We need to remember this needs to be utopia.
Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!).
Dubai + Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with
places to hang out and enjoy the ambiance of that place while talking to others. This is a
virtual world!" A boardwalk pier with arcades, ice cream stands, benches and a carousel --
places people gather, queue, play and sit -- is exactly that kind of piece.

What it builds and where (runtime-checked, nothing guessed in advance): one new pier
boardwalk east off the bay's west beach deck (the boardwalk deck of tower_city_bay.py /
out_promenade.py, x 5600..6500, deck top about z -3699, the same shore the beach jobs
build on, land side). The pier is a new piece east of the deck edge (x 6500) over the bay
water (z -3750), so it cuts no beach; the bay rail at x 6485 crosses the pier root exactly
as it crosses the two existing bay piers (the PC opens a gate there; this script touches
nothing existing). Local frame: origin at (6500, cy) on the deck edge, +lx east over the
water, +ly north along the shore, lz up from the traced deck top. The centre cy is found
at run time along the west deck (south stretch first), each candidate fully checked
(root ground traced flat at deck height, rw_keepout sampled over the footprint, hard
exclusion rectangles for the two bay piers, the marina, the port search water, the three
par_island_clubs islands, the four par_party_barges and the preferred footprint of the
job 392 boardwalk pier, the city_ocean ship channel test, and city_clear boxes for the
stem, the head and the carousel) before anything is queued; the first candidate that
passes every check wins and is claimed, the rest are logged and skipped. If no candidate
passes, nothing is built. city_clear is created with allow_water=True (the pier floats
over the bay, like jobs 29, 392 and 632); real obstacles still block.

Pieces (all inside the checked stem/head boxes):
  - pier deck: wooden planks (new weathered-wood M_Pbwax materials in this job's folder,
    two tones hashed per plank segment) on a dark substrate with steel edge fascia,
    transverse and edge beams and steel piles run down to the traced seabed.
    Stem lx 0..2600 (26 m out), 10 m wide; head lx 2600..5400, 26 m across.
  - railings: posts with top and mid rails along both stem edges (segmented around the
    stalls) and round the whole head; globe lamps along the rail.
  - entry sign at the root: two posts, a panel and a lit strip, "ARCADE PIER" both faces.
  - six prize-game / skill stalls lining the stem (STAR TOSS, DUCK DIP, POP THE STARS,
    CAN KNOCKDOWN, PRIZE WHEEL, HOOK A DUCK): counter with a stone top, prize shelves
    with wrapped prize boxes and balls, hanging prizes, a striped canopy, a lit name
    sign and game props. Skill games with prizes only; no gambling wording anywhere.
  - two covered arcade pavilions on the head ("STARGAZER ARCADE" south, "MOONLIGHT
    ARCADE" north): stone floor, back wall, pergola slat roof, lit name sign facing the
    carousel, and six arcade cabinets each (body, glowing marquee and screen, control
    panel, stool), fronts facing the head centre.
  - two ice cream stands at the head's east corners ("SCOOP HARBOR" south, "SUNDAE
    SHORES" north): back cabinet with shelves, menu board, a freezer display with pastel
    tubs, a soft-serve machine, counter with foot rail and stools on the customer side,
    pergola roof and a lit name sign facing the centre walkway.
  - carousel at the head centre ("THE SEABREEZE GALLOPER" sign): platform with an entry
    step and a rail ring with a west gap, a mirrored centre column, crown and glow
    rings, a teal cone canopy with a coral-and-white valance and perimeter bulbs, and
    eight painted horses on poles (bodies, arched necks, galloping legs, manes, tails,
    saddles), staggered in height. A ticket booth ("TICKETS") with a rope queue lane
    stands beside its entry. Static, like every other ride piece in these scripts.
  - dressing: benches facing the pavilions and the water, two palm planters flanking
    the east walkway, string lights across the stem and the head walkway, and seven
    warm shadowless point lights.
Invented names only, no people, no real brands. Instanced: one ISM actor per
part+material. New materials go in /Game/City/Paradise/BoardwalkArcades; the only reused
meshes are the engine basic shapes, re-checked at run time before any of this job's own
old actors are destroyed, so a missing asset leaves the old build intact.
Safety: the ONLY actors ever destroyed are pbwax_* from a previous run of this script;
nothing existing is moved, hidden, re-materialled or deleted, and nothing is hidden.

Run in the live editor (PC session only):
    py "Scripts/par_boardwalk_arcades.py"
Log: par_boardwalk_arcades.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Bay water z -3750, west deck top about z -3699 (traced at run time).
Model: Muse Ember 1.1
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
import rw_keepout as RWK  # noqa: E402

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pbwax_"
FOLDER = "City/Paradise/BoardwalkArcades"
GAME = "/Game/City/Paradise/BoardwalkArcades"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt" if "__file__" in globals() else None

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

WZ = -3750.0                # bay water surface (tower_city_bay.WZ)
ROOT_X = 6500.0             # west deck water edge: coping east face, existing piers start here
WEST_DECK_Y = (-9900.0, 6500.0)
DECK_G_HI = (-3715.0, -3685.0)   # traced root ground must sit in this band (beach_bayfront recipe)

STEM_LX1 = 2600.0           # stem runs lx 0..2600 off the deck edge
HEAD_LX1 = 5400.0           # head east edge: world x 11900
STEM_HALF = 500.0
HEAD_HALF = 1300.0
CAR_LX = 4100.0             # carousel centre on the head
CAR_R = 520.0               # carousel platform radius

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
    print("[pbwax] " + str(msg))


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
        raise RuntimeError(f"mesh for {label} did not load")
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_editor_subsystem(unreal.SubobjectDataSubsystem)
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
            raise ValueError(f"pbwax part {key} mixes meshes")
        if e[1] is not mat:
            raise ValueError(f"pbwax part {key} mixes materials")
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
    """Local frame: lx east over the water, ly north along the shore, lz up from the traced deck top."""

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
        """A round bar between local points p0 and p1 (cylinder axis recipe of out_park.py)."""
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


# ------------------------------------------------------------------ materials (all own, this job's folder)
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
    specs = [
        ("wood_a", "M_Pbwax_WoodA", (0.42, 0.32, 0.22), 0.9, 0.0, 0.0),
        ("wood_b", "M_Pbwax_WoodB", (0.34, 0.26, 0.18), 0.9, 0.0, 0.0),
        ("wood_dark", "M_Pbwax_WoodDark", (0.10, 0.09, 0.08), 0.95, 0.0, 0.0),
        ("steel", "M_Pbwax_Steel", (0.55, 0.57, 0.60), 0.35, 0.9, 0.0),
        ("darkmetal", "M_Pbwax_DarkMetal", (0.12, 0.13, 0.15), 0.5, 0.6, 0.0),
        ("black", "M_Pbwax_Black", (0.05, 0.05, 0.06), 0.7, 0.1, 0.0),
        ("white", "M_Pbwax_White", (0.92, 0.92, 0.90), 0.6, 0.0, 0.0),
        ("cream", "M_Pbwax_Cream", (0.88, 0.82, 0.68), 0.7, 0.0, 0.0),
        ("stone", "M_Pbwax_Stone", (0.62, 0.61, 0.58), 0.85, 0.0, 0.0),
        ("teal", "M_Pbwax_TealCanvas", (0.08, 0.42, 0.42), 0.8, 0.0, 0.0),
        ("coral", "M_Pbwax_Coral", (0.62, 0.20, 0.12), 0.75, 0.0, 0.0),
        ("glass", "M_Pbwax_GlassTeal", (0.35, 0.65, 0.68), 0.15, 0.2, 0.0),
        ("mirror", "M_Pbwax_Mirror", (0.75, 0.80, 0.85), 0.12, 0.95, 0.0),
        ("glowwarm", "M_Pbwax_GlowWarm", (1.0, 0.72, 0.42), 0.5, 0.0, 2.2),
        ("bulb", "M_Pbwax_BulbWarm", (1.0, 0.80, 0.55), 0.4, 0.0, 3.0),
        ("screen_cyan", "M_Pbwax_ScreenCyan", (0.20, 0.70, 0.80), 0.4, 0.0, 1.6),
        ("screen_pink", "M_Pbwax_ScreenPink", (0.80, 0.25, 0.55), 0.4, 0.0, 1.6),
        ("pink", "M_Pbwax_PastelPink", (0.92, 0.62, 0.68), 0.6, 0.0, 0.0),
        ("mint", "M_Pbwax_PastelMint", (0.55, 0.85, 0.65), 0.6, 0.0, 0.0),
        ("yellow", "M_Pbwax_PastelYellow", (0.95, 0.82, 0.45), 0.6, 0.0, 0.0),
        ("leaf", "M_Pbwax_Leaf", (0.16, 0.42, 0.18), 0.9, 0.0, 0.0),
        ("leaf_dark", "M_Pbwax_LeafDark", (0.10, 0.30, 0.13), 0.9, 0.0, 0.0),
        ("bark", "M_Pbwax_Bark", (0.32, 0.26, 0.20), 0.95, 0.0, 0.0),
        ("soil", "M_Pbwax_Soil", (0.16, 0.12, 0.09), 1.0, 0.0, 0.0),
        ("gel_white", "M_Pbwax_GelWhite", (0.90, 0.90, 0.88), 0.35, 0.0, 0.0),
        ("gel_grey", "M_Pbwax_GelGrey", (0.45, 0.48, 0.52), 0.4, 0.0, 0.0),
    ]
    for key, name, rgb, rough, metal, emit in specs:
        MAT[key] = make_mat(name, rgb, rough=rough, metal=metal, emit=emit)
        bump("materials_made")
    log(f"materials: {len(specs)} made in {GAME}")


# ------------------------------------------------------------------ seabed (piles)
def _trace_floor(x, y):
    """Floor height with the water surface actors ignored (the par_island_clubs recipe)."""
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


# ------------------------------------------------------------------ site search
# Hard exclusion rectangles (x0, x1, y0, y1), each expanded past the built piece it
# protects: the two bay piers (tower_city_bay.py), the marina (city_marina.py bounds),
# the port search water (district_plan.PORT_SEARCH), the three day-club islands
# (par_island_clubs.py) and the four party barges (par_party_barges.py), plus the
# preferred footprint of the job 392 boardwalk pier. city_clear still checks every real
# obstacle box on top of these.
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
    ("job 392 boardwalk pier preferred", 6500.0, 13000.0, 1900.0, 4900.0),
]

CANDIDATE_BASES = (-6500.0, -2600.0, -1200.0, 3800.0, -7200.0, 1000.0, -3500.0, 3400.0)
CANDIDATE_OFFSETS = (0.0, 600.0, -600.0, 1200.0, -1200.0, 2000.0, -2000.0, 3000.0, -3000.0)


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def footprint_points(cy):
    """Sample points over the stem and head (keep-out and ship-channel tests)."""
    pts = []
    for lx in (100.0, 900.0, 1700.0, 2500.0):
        for ly in (-STEM_HALF, 0.0, STEM_HALF):
            pts.append((ROOT_X + lx, cy + ly))
    for lx in (2700.0, 3600.0, 4500.0, 5350.0):
        for ly in (-HEAD_HALF, -650.0, 0.0, 650.0, HEAD_HALF):
            pts.append((ROOT_X + lx, cy + ly))
    return pts


def check_candidate(cy):
    """(True, deck_top) when a pier centred at cy fits, else (False, reason)."""
    if cy - HEAD_HALF < -8800.0 or cy + HEAD_HALF > 5400.0:
        return False, "head runs off the west deck / into the marina stretch"
    # Root ground: flat, dry boardwalk deck at the traced height (never a guessed z).
    samples = [(6200.0, cy), (6300.0, cy - 300.0), (6300.0, cy + 300.0),
               (6150.0, cy - 450.0), (6150.0, cy + 450.0)]
    zs = []
    for (x, y) in samples:
        z = CLEAR.ground(x, y, -3400.0)   # trace from just above the deck, never from the sky
        if z is None:
            return False, f"no ground traced at ({x:.0f}, {y:.0f})"
        zs.append(z)
    glo, ghi = min(zs), max(zs)
    if ghi - glo > 5.0 or not (DECK_G_HI[0] <= ghi <= DECK_G_HI[1]):
        return False, f"root ground {glo:.1f}..{ghi:.1f} is not the flat boardwalk deck"
    top = ghi
    # River Walk keep-out over the whole footprint.
    for (x, y) in footprint_points(cy):
        why = RWK.rw_keepout_why(x, y)
        if why:
            return False, f"inside the River Walk keep-out ({'+'.join(why)}) at ({x:.0f}, {y:.0f})"
    # Ship channel (city_ocean.py): refuse any sample far out inside the widened wedge.
    for (x, y) in footprint_points(cy):
        if math.hypot(x, y) >= 36000.0:
            d = abs(math.degrees(math.atan2(y, x)) - 40.0)
            if d <= 32.0:
                return False, f"inside the north-east ship channel wedge at ({x:.0f}, {y:.0f})"
    # Hard exclusions for the other jobs' built pieces and waters.
    stem_rect = (ROOT_X, ROOT_X + STEM_LX1, cy - STEM_HALF, cy + STEM_HALF)
    head_rect = (ROOT_X + STEM_LX1, ROOT_X + HEAD_LX1, cy - HEAD_HALF, cy + HEAD_HALF)
    for (name, x0, x1, y0, y1) in EXCL_RECTS:
        if rects_overlap(stem_rect, (x0, x1, y0, y1)) or rects_overlap(head_rect, (x0, x1, y0, y1)):
            return False, f"footprint touches {name}"
    # city_clear boxes: the pieces that butt the coping are checked edge-on (margin 0);
    # inset copies with the usual 50 cm margin catch anything standing close alongside.
    checks = [
        ("stem footprint", ROOT_X, ROOT_X + STEM_LX1, cy - STEM_HALF, cy + STEM_HALF,
         top - 700.0, top + 400.0, 0.0),
        ("head footprint", ROOT_X + STEM_LX1, ROOT_X + HEAD_LX1, cy - HEAD_HALF, cy + HEAD_HALF,
         top - 700.0, top + 650.0, 0.0),
        ("stem near-miss", ROOT_X + 60.0, ROOT_X + STEM_LX1 - 60.0, cy - STEM_HALF + 60.0, cy + STEM_HALF - 60.0,
         top - 700.0, top + 400.0, 50.0),
        ("head near-miss", ROOT_X + STEM_LX1 + 60.0, ROOT_X + HEAD_LX1 - 60.0, cy - HEAD_HALF + 60.0, cy + HEAD_HALF - 60.0,
         top - 700.0, top + 650.0, 50.0),
        ("carousel", ROOT_X + CAR_LX - 700.0, ROOT_X + CAR_LX + 700.0, cy - 700.0, cy + 700.0,
         top, top + 650.0, 50.0),
        ("entry sign", ROOT_X + 80.0, ROOT_X + 180.0, cy - 560.0, cy + 560.0,
         top, top + 420.0, 50.0),
    ]
    for (what, x0, x1, y0, y1, z0, z1, margin) in checks:
        if not CLEAR.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what=f"candidate y {cy:.0f} {what}"):
            return False, f"{what} blocked (see skip line above)"
    return True, top


def find_site():
    """The first candidate centre along the west deck that passes every check, or None."""
    seen = set()
    tried = 0
    done = False
    for base in CANDIDATE_BASES:
        if done:
            break
        for off in CANDIDATE_OFFSETS:
            cy = base + off
            if cy in seen or not (-7500.0 <= cy <= 4100.0):
                continue
            seen.add(cy)
            tried += 1
            if tried > 40:
                done = True
                break
            ok, info = check_candidate(cy)
            if ok:
                log(f"site: pier centre y {cy:.0f} (base {base:.0f} offset {off:+.0f}), "
                    f"root x {ROOT_X:.0f}, head east x {ROOT_X + HEAD_LX1:.0f}, traced deck top {info:.2f}")
                bump("candidates_tried", tried)
                return cy, info
            bump("candidates_rejected")
            log(f"site candidate y {cy:.0f}: refused, {info}; next")
    bump("candidates_tried", tried)
    return None


# ------------------------------------------------------------------ the pier deck
def plank_field(f, lx0, lx1, ly0, ly1, seg_len):
    """Wooden deck planks with 2 cm gaps over the dark substrate, butt-jointed every seg_len."""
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
            # Tone hashed per plank segment, so no single dark plank line runs the pier.
            key = "plank_b" if (i * 37 + seg_i * 17) % 11 < 2 else "plank_a"
            f.boxr(key, "wood_a" if key == "plank_a" else "wood_b",
                   sx0 + 1.0, sx1 - 1.0, y0, y0 + width, -9.0, 0.0, shadow=False)
            bump("planks")


def pile(f, lx, ly):
    """One steel pile from the traced seabed up to the substrate underside."""
    wx, wy = f.pt(lx, ly)
    zb = seabed_at(wx, wy)
    f.cylv("pile", "steel", lx, ly, zb - 60.0 - f.oz, -34.0, 24.0)
    bump("piles")


def build_deck(f):
    # Substrates inset 8 cm from the edges so the fascia faces are single surfaces,
    # edge to edge at lx 2600, then wooden planks over them.
    f.boxr("substrate", "wood_dark", 0.0, STEM_LX1, -STEM_HALF + 8.0, STEM_HALF - 8.0, -34.0, -9.0, shadow=False)
    f.boxr("substrate", "wood_dark", STEM_LX1, HEAD_LX1 - 8.0, -HEAD_HALF + 8.0, HEAD_HALF - 8.0, -34.0, -9.0,
           shadow=False)
    plank_field(f, 0.0, STEM_LX1, -STEM_HALF, STEM_HALF, 650.0)
    plank_field(f, STEM_LX1, HEAD_LX1, -HEAD_HALF, HEAD_HALF, 700.0)
    # Steel edge fascia framing the plank ends.
    for (lx0, lx1, ly0, ly1) in (
            (0.0, STEM_LX1, -STEM_HALF, -STEM_HALF + 8.0),
            (0.0, STEM_LX1, STEM_HALF - 8.0, STEM_HALF),
            (STEM_LX1, HEAD_LX1, -HEAD_HALF, -HEAD_HALF + 8.0),
            (STEM_LX1, HEAD_LX1, HEAD_HALF - 8.0, HEAD_HALF),
            (HEAD_LX1 - 8.0, HEAD_LX1, -HEAD_HALF, HEAD_HALF)):
        f.boxr("fascia", "darkmetal", lx0, lx1, ly0, ly1, -34.0, -9.0)
    # Transverse and edge support beams under the substrate (tops touching its underside
    # at lz -34), carried on piles to the traced seabed.
    for side in (-1.0, 1.0):
        f.boxr("beam_edge", "darkmetal", 0.0, STEM_LX1, side * 470.0 - 25.0, side * 470.0 + 25.0,
               -115.0, -34.0)
        f.boxr("beam_edge", "darkmetal", STEM_LX1, HEAD_LX1 - 8.0, side * 1245.0 - 25.0, side * 1245.0 + 25.0,
               -115.0, -34.0)
    f.boxr("beam_edge", "darkmetal", HEAD_LX1 - 80.0, HEAD_LX1 - 30.0, -HEAD_HALF, HEAD_HALF,
           -115.0, -34.0)
    for lx in (300.0, 850.0, 1400.0, 1950.0, 2500.0):
        f.boxr("beam", "darkmetal", lx - 25.0, lx + 25.0, -470.0, 470.0, -115.0, -34.0)
        for ly in (-420.0, 420.0):
            pile(f, lx, ly)
    for lx in (3000.0, 3600.0, 4200.0, 4800.0, 5300.0):
        f.boxr("beam", "darkmetal", lx - 25.0, lx + 25.0, -1245.0, 1245.0, -115.0, -34.0)
        for ly in (-1100.0, 1100.0):
            pile(f, lx, ly)
    for ly in (-1100.0, -550.0, 0.0, 550.0, 1100.0):
        pile(f, 5350.0, ly)
    log(f"deck: wooden planks, stem 0..{STEM_LX1:.0f} x {2 * STEM_HALF:.0f}, "
        f"head {STEM_LX1:.0f}..{HEAD_LX1:.0f} x {2 * HEAD_HALF:.0f}, piles to the traced seabed")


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
    # Stem rails segmented around the six stalls (centres lx 550/1350/2150, cheeks
    # at centre +-350, 100 cm gaps between stalls): the stall back closes the edge
    # behind its bay and the rail butts its side cheeks in the gaps.
    for ly in (-STEM_HALF + 15.0, STEM_HALF - 15.0):
        for (x0, x1) in ((0.0, 195.0), (905.0, 995.0), (1705.0, 1795.0), (2505.0, STEM_LX1)):
            rail_x(f, x0, x1, ly)
    rail_x(f, STEM_LX1, HEAD_LX1, -HEAD_HALF + 40.0)
    rail_x(f, STEM_LX1, HEAD_LX1, HEAD_HALF - 40.0)
    rail_y(f, -HEAD_HALF, HEAD_HALF, HEAD_LX1 - 45.0)
    # The head's west edge either side of the stem (the stem junction itself stays open).
    rail_y(f, -HEAD_HALF, -STEM_HALF, STEM_LX1 + 15.0)
    rail_y(f, STEM_HALF, HEAD_HALF, STEM_LX1 + 15.0)
    bump("railings")
    log("railings: both stem edges (segmented at the stalls) and round the whole head")


def pier_lamp(f, lx, ly):
    f.cylv("lamp_base", "darkmetal", lx, ly, 0.0, 14.0, 17.0)
    f.cylv("lamp_post", "black", lx, ly, 14.0, 306.0, 6.0)
    f.cylv("lamp_collar", "darkmetal", lx, ly, 298.0, 310.0, 9.0)
    f.ell("lamp_globe", "bulb", lx, ly, 322.0, 17.0, 17.0, 19.0, shadow=False)
    f.cylv("lamp_cap", "darkmetal", lx, ly, 338.0, 344.0, 23.0)
    f.cone("lamp_finial", "darkmetal", lx, ly, 356.0, 13.0, 24.0)
    bump("lamps")


def build_lamps(f):
    for lx in (950.0, 1750.0, 2550.0):
        for side in (-1.0, 1.0):
            pier_lamp(f, lx, side * (STEM_HALF - 45.0))
    for ly in (-1000.0, -500.0, 0.0, 500.0, 1000.0):
        pier_lamp(f, HEAD_LX1 - 80.0, ly)
    log("lamps along the rail: stem stall gaps and the head east edge (globe lamps, emissive)")


def string_light(f, p0, p1, sag=38.0, n=8):
    """A sagging cable between local points with a bulb at every joint."""
    prev = None
    for i in range(n + 1):
        t = i / float(n)
        lx = p0[0] + (p1[0] - p0[0]) * t
        ly = p0[1] + (p1[1] - p0[1]) * t
        z = p0[2] + (p1[2] - p0[2]) * t - sag * math.sin(math.pi * t)
        pt = (lx, ly, z)
        if prev is not None:
            f.seg("string_cable", "black", prev, pt, 1.6, shadow=False)
        f.ell("string_bulb", "bulb", lx, ly, z - 12.0, 7.0, 7.0, 9.0, shadow=False)
        prev = pt
    bump("string_lights")


def build_string_lights(f):
    for lx in (950.0, 1750.0, 2550.0):
        string_light(f, (lx, -STEM_HALF + 45.0, 305.0), (lx, STEM_HALF - 45.0, 305.0))
    # Two poles flank the head east walkway; the string runs between their tops.
    for side in (-1.0, 1.0):
        f.cylv("string_pole", "black", 4750.0, side * 430.0, 0.0, 292.0, 6.0)
        f.cylv("string_pole_base", "darkmetal", 4750.0, side * 430.0, 0.0, 14.0, 16.0)
        f.ell("string_pole_ball", "bulb", 4750.0, side * 430.0, 300.0, 10.0, 10.0, 10.0, shadow=False)
    string_light(f, (4750.0, -430.0, 292.0), (4750.0, 430.0, 292.0), sag=42.0)
    log("string lights: across the stem at the stall gaps, and across the head east walkway")


# ------------------------------------------------------------------ entry sign
def build_entry_sign(f):
    for side in (-1.0, 1.0):
        f.cylv("sign_base", "darkmetal", 120.0, side * 430.0, 0.0, 12.0, 20.0)
        f.cylv("sign_post", "white", 120.0, side * 430.0, 0.0, 360.0, 9.0)
    f.boxr("sign_panel", "black", 105.0, 145.0, -540.0, 540.0, 295.0, 390.0)
    f.boxr("sign_trim", "coral", 102.0, 148.0, -540.0, 540.0, 390.0, 398.0)
    f.boxr("sign_led", "glowwarm", 100.0, 106.0, -520.0, 520.0, 302.0, 308.0, shadow=False)
    f.boxr("sign_led", "glowwarm", 144.0, 150.0, -520.0, 520.0, 302.0, 308.0, shadow=False)
    add_text(f, "entry_w", "ARCADE PIER", 102.0, 0.0, 342.0, 180.0, 54.0)
    add_text(f, "entry_e", "ARCADE PIER", 148.0, 0.0, 342.0, 0.0, 54.0)
    bump("entry_signs")
    log("entry sign at the pier root: posts, panel, lit strip, ARCADE PIER on both faces")


# ------------------------------------------------------------------ prize stalls (stem)
def prize_row(f, lx_c, ly, z_top, ak):
    """A row of wrapped prize boxes and prize balls on a shelf whose top is z_top."""
    mats = ("white", "teal", "coral", "white")
    for i, off in enumerate((-210.0, -105.0, 0.0, 105.0, 210.0)):
        lx = lx_c + off
        if i % 2 == 0:
            f.boxc(f"prize_box_{ak}", ak, lx, ly, z_top + 17.0, 40.0, 32.0, 34.0)
            f.boxc("prize_ribbon", "white", lx, ly, z_top + 17.0, 44.0, 9.0, 38.0, shadow=False)
        else:
            f.ell(f"prize_ball_{mats[i % 4]}", mats[i % 4], lx, ly, z_top + 15.0,
                  16.0, 16.0, 15.0, shadow=False)
    bump("prize_rows")


def stall(f, side, lx_c, name, ak):
    """One prize stall at lx_c on side (-1 south / +1 north), front facing the walkway centre."""
    s = side
    ly_back = s * 480.0
    f.boxr("stall_floor", "stone", lx_c - 350.0, lx_c + 350.0,
           min(s * 300.0, s * 495.0), max(s * 300.0, s * 495.0), 0.0, 4.0, shadow=False)
    f.boxr("stall_back", "cream", lx_c - 350.0, lx_c + 350.0,
           min(ly_back - s * 5.0, ly_back + s * 5.0), max(ly_back - s * 5.0, ly_back + s * 5.0), 4.0, 250.0)
    for off in (-340.0, -170.0, 0.0, 170.0, 340.0):
        f.boxc("stall_batten", "darkmetal", lx_c + off, s * 472.0, 127.0, 10.0, 6.0, 246.0)
    for off in (-345.0, 345.0):
        f.boxr("stall_side", "cream", lx_c + off - 5.0, lx_c + off + 5.0,
               min(s * 310.0, s * 480.0), max(s * 310.0, s * 480.0), 4.0, 250.0)
    # Canopy corner posts standing on the floor (front pair past the counter ends,
    # rear pair just inside the back wall), tops embedded in the canopy stripes.
    for off in (-338.0, 338.0):
        f.cylv("stall_post", "darkmetal", lx_c + off, s * 318.0, 4.0, 258.0, 4.5)
        f.cylv("stall_post", "darkmetal", lx_c + off, s * 460.0, 4.0, 284.0, 4.5)
    # Counter: dark plinth set back, stone top overhanging toward the walkway.
    f.boxr("stall_plinth", "black", lx_c - 330.0, lx_c + 330.0,
           min(s * 345.0, s * 395.0), max(s * 345.0, s * 395.0), 4.0, 102.0)
    f.boxr("stall_top", "stone", lx_c - 340.0, lx_c + 340.0,
           min(s * 315.0, s * 400.0), max(s * 315.0, s * 400.0), 102.0, 112.0)
    f.boxr("stall_led", "glowwarm", lx_c - 330.0, lx_c + 330.0,
           min(s * 318.0, s * 324.0), max(s * 318.0, s * 324.0), 112.0, 117.0, shadow=False)
    # Prize shelves on the back wall, above counter height so the prizes show.
    for z_top in (128.0, 184.0):
        f.boxr("stall_shelf", "white", lx_c - 300.0, lx_c + 300.0,
               min(s * 435.0, s * 470.0), max(s * 435.0, s * 470.0), z_top - 5.0, z_top)
        prize_row(f, lx_c, s * 450.0, z_top, ak)
    # Hanging prizes under the canopy front.
    for off in (-210.0, 0.0, 210.0):
        f.seg("stall_string", "black", (lx_c + off, s * 350.0, 262.0), (lx_c + off, s * 350.0, 224.0),
              1.6, shadow=False)
        f.ell("stall_hangprize", ak, lx_c + off, s * 350.0, 206.0, 17.0, 17.0, 18.0, shadow=False)
    # Game props on the counter: a bottle trio (with necks) and a stack of rings.
    for off in (-180.0, -120.0, -60.0):
        f.cylv("bottle_glass", "glass", lx_c + off, s * 355.0, 112.0, 140.0, 6.0)
        f.cylv("bottle_glass", "glass", lx_c + off, s * 355.0, 140.0, 149.0, 2.3)
    for i in range(3):
        f.cylv("ring_stack", "darkmetal", lx_c + 170.0, s * 355.0, 112.0 + i * 7.0, 119.0 + i * 7.0, 21.0)
    # Striped canopy sloped down toward the walkway, with a valance along the front edge.
    roll = s * math.degrees(math.atan2(30.0, 210.0))
    for i, off in enumerate((-300.0, -200.0, -100.0, 0.0, 100.0, 200.0, 300.0)):
        mat_key = ak if i % 2 == 0 else "white"
        key = f"stall_canopy_{ak}" if i % 2 == 0 else "stall_canopy_white"
        f.boxc(key, mat_key, lx_c + off, s * 395.0, 272.0, 95.0, 230.0, 7.0, roll=roll)
    f.boxr(f"stall_valance_{ak}", ak, lx_c - 350.0, lx_c + 350.0,
           min(s * 288.0, s * 298.0), max(s * 288.0, s * 298.0), 228.0, 258.0)
    # Name sign over the counter, facing the walkway centre, hung from the canopy.
    f.boxr("stall_sign", "black", lx_c - 260.0, lx_c + 260.0,
           min(s * 312.0, s * 320.0), max(s * 312.0, s * 320.0), 192.0, 246.0)
    for off in (-200.0, 200.0):
        f.seg("stall_sign_rod", "steel", (lx_c + off, s * 316.0, 246.0), (lx_c + off, s * 340.0, 258.0),
              2.5, shadow=False)
    add_text(f, "stall", name, lx_c, s * 308.0, 219.0, -s * 90.0, 36.0)
    # Lanterns hanging from the canopy front corners on short cords.
    for off in (-320.0, 320.0):
        f.seg("stall_lantern_cord", "black", (lx_c + off, s * 320.0, 258.0), (lx_c + off, s * 320.0, 232.0),
              1.6, shadow=False)
        f.ell("stall_lantern", "bulb", lx_c + off, s * 320.0, 218.0, 11.0, 11.0, 13.0, shadow=False)
    bump("stalls")
    log(f"stall {name}: centre lx {lx_c:.0f}, side {'north' if s > 0 else 'south'}, prizes, canopy, sign")


def build_stalls(f):
    plans = (
        (-1.0, 550.0, "STAR TOSS", "coral"),
        (-1.0, 1350.0, "DUCK DIP", "teal"),
        (-1.0, 2150.0, "POP THE STARS", "coral"),
        (1.0, 550.0, "CAN KNOCKDOWN", "teal"),
        (1.0, 1350.0, "PRIZE WHEEL", "coral"),
        (1.0, 2150.0, "HOOK A DUCK", "teal"),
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


# ------------------------------------------------------------------ arcade pavilions (head)
def stool_at(f, lx, ly):
    f.cylv("stool_base", "darkmetal", lx, ly, 0.0, 6.0, 18.0)
    f.cylv("stool_post", "darkmetal", lx, ly, 6.0, 68.0, 4.0)
    f.cylv("stool_footring", "darkmetal", lx, ly, 20.0, 23.0, 19.0)
    f.cylv("stool_seat", "white", lx, ly, 68.0, 76.0, 22.0)


def arcade_pavilion(f, side, name):
    """A covered open-front arcade pavilion, lx 2850..3650, its front facing the head centre."""
    s = side
    lx0, lx1 = 2850.0, 3650.0
    f.boxr("arc_floor", "stone", lx0, lx1, min(s * 680.0, s * 1230.0), max(s * 680.0, s * 1230.0),
           0.0, 5.0, shadow=False)
    f.boxr("arc_back", "cream", lx0, lx1, min(s * 1210.0, s * 1225.0), max(s * 1210.0, s * 1225.0),
           5.0, 292.0)
    for (ex, ey) in ((lx0 + 20.0, s * 700.0), (lx1 - 20.0, s * 700.0),
                     (lx0 + 20.0, s * 1190.0), (lx1 - 20.0, s * 1190.0)):
        f.cylv("arc_post", "steel", ex, ey, 5.0, 292.0, 7.0)
        f.cylv("arc_post_flange", "darkmetal", ex, ey, 5.0, 12.0, 13.0)
    # Six arcade cabinets against the back wall, fronts facing the head centre.
    for i in range(6):
        cx = 2900.0 + i * 135.0
        scr = "screen_cyan" if i % 2 == 0 else "screen_pink"
        body_key = "arc_cabinet_a" if i % 2 == 0 else "arc_cabinet_b"
        body_mat = "black" if i % 2 == 0 else "darkmetal"
        f.boxr(body_key, body_mat, cx - 50.0, cx + 50.0, min(s * 1080.0, s * 1180.0),
               max(s * 1080.0, s * 1180.0), 4.0, 150.0)
        # Glowing marquee band and screen on the front (centre-facing) face.
        f.boxr(f"arc_marquee_{scr}", scr, cx - 46.0, cx + 46.0, min(s * 1068.0, s * 1082.0),
               max(s * 1068.0, s * 1082.0), 150.0, 174.0, shadow=False)
        f.boxr(f"arc_screen_{scr}", scr, cx - 38.0, cx + 38.0, min(s * 1070.0, s * 1080.0),
               max(s * 1070.0, s * 1080.0), 98.0, 146.0, shadow=False)
        # Sloped control panel sticking toward the player, with a joystick ball, and a stool.
        f.boxr("arc_panel", "stone", cx - 44.0, cx + 44.0, min(s * 1032.0, s * 1080.0),
               max(s * 1032.0, s * 1080.0), 86.0, 96.0)
        f.cylv("arc_joy_post", "darkmetal", cx - 20.0, s * 1052.0, 96.0, 108.0, 2.5)
        f.ell("arc_joy_ball", "coral", cx - 20.0, s * 1052.0, 112.0, 6.0, 6.0, 6.0, shadow=False)
        f.boxc("arc_buttons", "white", cx + 18.0, s * 1052.0, 98.0, 30.0, 24.0, 5.0, shadow=False)
        stool_at(f, cx, s * 985.0)
    # Prize shelf high on the back wall above the cabinets.
    f.boxr("arc_shelf", "white", lx0 + 60.0, lx1 - 60.0, min(s * 1165.0, s * 1205.0),
           max(s * 1165.0, s * 1205.0), 208.0, 214.0)
    for i, lx in enumerate((2980.0, 3130.0, 3280.0, 3430.0, 3580.0)):
        ak = "coral" if i % 2 == 0 else "teal"
        f.boxc(f"arc_prize_{ak}", ak, lx, s * 1185.0, 231.0, 44.0, 34.0, 34.0, shadow=False)
    # Pergola roof: front/back beams and slats running front-to-back.
    f.boxr("arc_beam", "steel", lx0 + 10.0, lx1 - 10.0, min(s * 685.0, s * 715.0),
           max(s * 685.0, s * 715.0), 282.0, 292.0)
    f.boxr("arc_beam", "steel", lx0 + 10.0, lx1 - 10.0, min(s * 1175.0, s * 1205.0),
           max(s * 1175.0, s * 1205.0), 282.0, 292.0)
    x = lx0 + 25.0
    while x < lx1 - 25.0:
        f.boxr("arc_roof", "white", x, x + 36.0, min(s * 685.0, s * 1225.0),
               max(s * 685.0, s * 1225.0), 292.0, 300.0)
        x += 48.0
    f.boxr("arc_led", "glowwarm", lx0 + 40.0, lx1 - 40.0, min(s * 688.0, s * 708.0),
           max(s * 688.0, s * 708.0), 276.0, 282.0, shadow=False)
    # Name sign hung on the front beam, facing the head centre.
    f.boxr("arc_sign", "black", 2950.0, 3550.0, min(s * 682.0, s * 692.0), max(s * 682.0, s * 692.0),
           222.0, 282.0)
    for lx in (3080.0, 3420.0):
        f.boxr("arc_sign_rod", "steel", lx - 3.0, lx + 3.0, min(s * 687.0, s * 693.0),
               max(s * 687.0, s * 693.0), 262.0, 292.0)
    add_text(f, "arcade", name, 3250.0, s * 678.0, 252.0, -s * 90.0, 38.0)
    # Prize balls hanging from the front beam.
    for lx in (2980.0, 3250.0, 3520.0):
        f.seg("arc_cord", "black", (lx, s * 720.0, 282.0), (lx, s * 720.0, 252.0), 1.6, shadow=False)
        f.ell("arc_hangprize", "coral", lx, s * 720.0, 238.0, 14.0, 14.0, 15.0, shadow=False)
    bump("arcade_pavilions")
    log(f"arcade pavilion {name}: {'north' if s > 0 else 'south'} head side, 6 cabinets, pergola, sign")


# ------------------------------------------------------------------ ice cream stands (head east)
def ice_stand(f, side, name):
    """An ice cream stand, lx 4650..5250 on side -1/+1, its front facing west to the walkway."""
    s = side
    lx0, lx1 = 4650.0, 5250.0
    f.boxr("ice_floor", "stone", lx0, lx1, min(s * 700.0, s * 1230.0), max(s * 700.0, s * 1230.0),
           0.0, 5.0, shadow=False)
    # Back cabinet on the east edge, with shelves and tubs on its west face.
    f.boxr("ice_back", "white", 5140.0, 5250.0, min(s * 720.0, s * 1210.0), max(s * 720.0, s * 1210.0),
           5.0, 205.0)
    # Shelves with tubs on the cabinet's west face, clear of the soft-serve machine
    # (which stands at the far end of the cabinet, ly s*1085..1185).
    for z_top in (132.0, 172.0):
        f.boxr("ice_shelf", "white", 5095.0, 5140.0, min(s * 750.0, s * 1030.0),
               max(s * 750.0, s * 1030.0), z_top - 5.0, z_top)
        for i, ly in enumerate((s * 780.0, s * 855.0, s * 930.0, s * 1005.0)):
            mk = ("pink", "mint", "yellow", "white")[i % 4]
            f.cylv(f"ice_tub_{mk}", mk, 5117.0, ly, z_top, z_top + 22.0, 19.0)
    # Soft-serve machine standing behind the counter, hopper on top.
    f.boxr("ice_machine", "steel", 5050.0, 5140.0, min(s * 1085.0, s * 1185.0),
           max(s * 1085.0, s * 1185.0), 5.0, 145.0)
    f.cylv("ice_hopper", "steel", 5095.0, s * 1135.0, 145.0, 188.0, 30.0)
    f.seg("ice_nozzle", "darkmetal", (5080.0, s * 1135.0, 140.0), (5060.0, s * 1135.0, 108.0), 5.0)
    f.cone("ice_cone", "cream", 5060.0, s * 1135.0, 96.0, 13.0, 24.0)
    # Menu stand on the counter at its far end, printed lines facing the customers.
    f.boxr("ice_menu", "cream", 4752.0, 4762.0, min(s * 1120.0, s * 1200.0),
           max(s * 1120.0, s * 1200.0), 132.0, 202.0, shadow=False)
    for ly in (s * 1132.0, s * 1188.0):
        f.cylv("ice_menu_leg", "darkmetal", 4757.0, ly, 110.0, 132.0, 3.0)
    for i, zc in enumerate((186.0, 168.0, 150.0)):
        f.boxr("ice_menu_line", "black", 4748.0, 4752.0, min(s * 1132.0, s * 1188.0 - i * 12.0),
               max(s * 1132.0, s * 1188.0 - i * 12.0), zc - 3.0, zc + 3.0, shadow=False)
    # Freezer display with pastel tubs under a glass top, west of the machine.
    f.boxr("ice_freezer", "white", 4830.0, 5000.0, min(s * 790.0, s * 1030.0),
           max(s * 790.0, s * 1030.0), 5.0, 92.0)
    f.boxr("ice_freezer_glass", "glass", 4822.0, 5008.0, min(s * 782.0, s * 1038.0),
           max(s * 782.0, s * 1038.0), 92.0, 100.0, shadow=False)
    for i, ly in enumerate((s * 855.0, s * 950.0, s * 1045.0)):
        mk = ("pink", "mint", "yellow")[i]
        f.ell(f"ice_display_{mk}", mk, 4915.0, ly, 109.0, 36.0, 40.0, 12.0, shadow=False)
    # Counter with a stone top; stools and a foot rail on the customer (west) side.
    f.boxr("ice_counter", "teal", 4700.0, 4780.0, min(s * 730.0, s * 1200.0),
           max(s * 730.0, s * 1200.0), 5.0, 100.0)
    f.boxr("ice_top", "stone", 4690.0, 4800.0, min(s * 720.0, s * 1210.0),
           max(s * 720.0, s * 1210.0), 100.0, 110.0)
    f.seg("ice_footrail", "steel", (4658.0, s * 790.0, 28.0), (4658.0, s * 1140.0, 28.0), 4.0)
    for ly in (s * 820.0, s * 965.0, s * 1110.0):
        stool_at(f, 4605.0, ly)
    # Counter props: cups, a napkin box and a sauce bottle trio.
    for ly in (s * 760.0, s * 795.0):
        f.cylv("ice_cup", "white", 4740.0, ly, 110.0, 126.0, 11.0)
    f.boxc("ice_napkins", "white", 4740.0, s * 965.0, 124.0, 30.0, 24.0, 26.0)
    for ly in (s * 855.0, s * 895.0, s * 935.0):
        f.cylv("ice_sauce", "coral", 4740.0, ly, 110.0, 136.0, 6.0)
        f.cylv("ice_sauce", "coral", 4740.0, ly, 136.0, 146.0, 2.4)
    # Pergola: corner posts, beams, slatted roof, LED strip, lit name sign facing west.
    for px in (4675.0, 5220.0):
        for py in (s * 735.0, s * 1195.0):
            f.cylv("ice_post", "steel", px, py, 5.0, 292.0, 6.0)
    f.boxr("ice_beam", "steel", 4665.0, 5240.0, min(s * 725.0, s * 755.0), max(s * 725.0, s * 755.0),
           282.0, 292.0)
    f.boxr("ice_beam", "steel", 4665.0, 5240.0, min(s * 1175.0, s * 1205.0),
           max(s * 1175.0, s * 1205.0), 282.0, 292.0)
    x = 4680.0
    while x < 5230.0:
        f.boxr("ice_roof", "cream", x, x + 36.0, min(s * 715.0, s * 1215.0),
               max(s * 715.0, s * 1215.0), 292.0, 300.0)
        x += 48.0
    f.boxr("ice_led", "glowwarm", 4660.0, 4668.0, min(s * 750.0, s * 1180.0),
           max(s * 750.0, s * 1180.0), 276.0, 282.0, shadow=False)
    f.boxr("ice_sign", "black", 4638.0, 4648.0, min(s * 760.0, s * 1160.0),
           max(s * 760.0, s * 1160.0), 224.0, 282.0)
    for ly in (s * 840.0, s * 1080.0):
        f.boxr("ice_sign_rod", "steel", 4643.0, 4649.0, ly - 3.0, ly + 3.0, 262.0, 292.0)
    add_text(f, "ice", name, 4630.0, s * 960.0, 253.0, 180.0, 34.0)
    bump("ice_stands")
    log(f"ice cream stand {name}: {'north' if s > 0 else 'south'} head east corner, counter, freezer, sign")


def build_head_shops(f):
    plans = (
        ("arcade_pavilion", -1.0, "STARGAZER ARCADE"),
        ("arcade_pavilion", 1.0, "MOONLIGHT ARCADE"),
        ("ice_stand", -1.0, "SCOOP HARBOR"),
        ("ice_stand", 1.0, "SUNDAE SHORES"),
    )
    builders = {"arcade_pavilion": arcade_pavilion, "ice_stand": ice_stand}
    for (bk, side, name) in plans:
        snap = f.b.snapshot()
        n_texts = len(TEXTS)
        cnt_before = dict(CNT)
        try:
            builders[bk](f, side, name)
        except Exception:  # noqa: BLE001
            f.b.rollback(snap)
            del TEXTS[n_texts:]
            CNT.clear()
            CNT.update(cnt_before)
            log(f"shop {name}: builder failed, its pieces were dropped:\n" + traceback.format_exc()[-1200:])
            continue


# ------------------------------------------------------------------ carousel
def horse(f, hx, hy, yaw_deg, lift, body_key, body_mat, ak):
    """One carousel horse at (hx, hy) in pier-local coords, facing its tangent (yaw_deg)."""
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
    for v in (8.0, -8.0):
        f.seg(body_key + "_ear", body_mat, hp(86.0, v, 234.0), hp(78.0, v, 252.0), 5.0)
        f.ell("horse_eye", "black", *hp(112.0, v * 2.0, 228.0), 4.0, 2.0, 3.0, dyaw=yaw_deg, shadow=False)
    f.seg("horse_mane", "black", hp(86.0, 4.0, 230.0), hp(38.0, 4.0, 182.0), 9.0)
    f.seg("horse_mane", "black", hp(100.0, 0.0, 238.0), hp(88.0, 0.0, 222.0), 7.0)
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
    f.boxc(f"horse_blanket_{ak}", ak, *hp(-2.0, 0.0, 172.0), 82.0, 66.0, 12.0, dyaw=yaw_deg)
    f.boxc("horse_saddle", "black", *hp(-2.0, 0.0, 184.0), 58.0, 44.0, 16.0, dyaw=yaw_deg)


def build_carousel(f):
    cx = CAR_LX
    f.cylv("car_platform", "black", cx, 0.0, 0.0, 20.0, CAR_R)
    f.cylv("car_top", "wood_b", cx, 0.0, 20.0, 26.0, CAR_R - 22.0)
    f.boxr("car_step", "stone", cx - CAR_R - 70.0, cx - CAR_R, -170.0, 170.0, 0.0, 13.0)
    # Mirrored centre: white core, mirror panels and mullions round it.
    f.cylv("car_core", "white", cx, 0.0, 26.0, 240.0, 88.0)
    for k in range(8):
        a = math.radians(k * 45.0)
        px, py = cx + 105.0 * math.cos(a), 105.0 * math.sin(a)
        f.boxc("car_mirror", "mirror", px, py, 150.0, 12.0, 80.0, 170.0, dyaw=math.degrees(a))
        ma = math.radians(k * 45.0 + 22.5)
        f.boxc("car_mullion", "darkmetal", cx + 105.0 * math.cos(ma), 105.0 * math.sin(ma),
               145.0, 16.0, 10.0, 190.0, dyaw=math.degrees(ma))
    f.cylv("car_glowring", "glowwarm", cx, 0.0, 228.0, 238.0, 142.0)
    f.cylv("car_crown", "coral", cx, 0.0, 238.0, 272.0, 140.0)
    # Canopy: teal cone, radial arms under it, a hanging valance ring and perimeter bulbs.
    f.cone("car_canopy", "teal", cx, 0.0, 357.0, 600.0, 170.0)
    for k in range(8):
        a = math.radians(k * 45.0 + 22.5)
        f.seg("car_arm", "steel", (cx, 0.0, 262.0),
              (cx + 575.0 * math.cos(a), 575.0 * math.sin(a), 277.0), 4.0)
    for k in range(16):
        a = math.radians(k * 22.5)
        key = "car_valance_coral" if k % 2 == 0 else "car_valance_white"
        mat_key = "coral" if k % 2 == 0 else "white"
        f.boxc(key, mat_key, cx + 595.0 * math.cos(a), 595.0 * math.sin(a), 258.0,
               8.0, 120.0, 30.0, dyaw=math.degrees(a))
    for k in range(12):
        a = math.radians(k * 30.0)
        f.ell("car_bulb", "bulb", cx + 602.0 * math.cos(a), 602.0 * math.sin(a), 248.0,
              9.0, 9.0, 9.0, shadow=False)
    f.cylv("car_finial_post", "steel", cx, 0.0, 442.0, 460.0, 5.0)
    f.ell("car_finial", "coral", cx, 0.0, 454.0, 15.0, 15.0, 15.0)
    # Horses and their poles, with crank arms back to the column.
    for k in range(8):
        a_deg = k * 45.0 + 10.0
        a = math.radians(a_deg)
        hx, hy = cx + 360.0 * math.cos(a), 360.0 * math.sin(a)
        lift = 22.0 * math.sin(math.radians(k * 90.0))
        body_key = "horse_w" if k % 2 == 0 else "horse_g"
        body_mat = "gel_white" if k % 2 == 0 else "gel_grey"
        ak = "coral" if k % 2 == 0 else "teal"
        f.cylv("car_pole", "steel", hx, hy, 26.0, 248.0, 7.0)
        f.seg("car_crank", "steel", (hx, hy, 248.0), (cx, 0.0, 256.0), 5.0)
        horse(f, hx, hy, a_deg + 90.0, lift, body_key, body_mat, ak)
        bump("carousel_horses")
    # Platform rail ring with a gap on the west (entry) side.
    rail_angles = [k * 15.0 for k in range(24) if not (160.0 < k * 15.0 < 200.0)]
    tops = []
    for a_deg in rail_angles:
        a = math.radians(a_deg)
        px, py = cx + 520.0 * math.cos(a), 520.0 * math.sin(a)
        if a_deg not in (150.0, 210.0):
            f.cylv("car_rail_post", "steel", px, py, 0.0, 126.0, 3.5)
        tops.append((a_deg, px, py))
    for i in range(len(tops)):
        a0, x0, y0 = tops[i]
        a1, x1, y1 = tops[(i + 1) % len(tops)]
        gap = (a1 - a0) % 360.0
        if gap > 20.0:
            continue
        f.seg("car_rail_top", "steel", (x0, y0, 126.0), (x1, y1, 126.0), 3.0)
        f.seg("car_rail_mid", "steel", (x0, y0, 76.0), (x1, y1, 76.0), 2.5)
    # Name sign arched over the west entry gap on two posts, readable from both sides.
    for ly in (-260.0, 260.0):
        f.cylv("car_sign_post", "white", cx - 450.0, ly, 0.0, 285.0, 7.0)
    f.boxr("car_sign", "black", cx - 462.0, cx - 438.0, -310.0, 310.0, 215.0, 285.0)
    f.boxr("car_sign_trim", "coral", cx - 466.0, cx - 434.0, -310.0, 310.0, 285.0, 293.0)
    add_text(f, "carousel_w", "THE SEABREEZE GALLOPER", cx - 467.0, 0.0, 250.0, 180.0, 36.0)
    add_text(f, "carousel_e", "THE SEABREEZE GALLOPER", cx - 433.0, 0.0, 250.0, 0.0, 36.0)
    bump("carousels")
    log(f"carousel: centre lx {cx:.0f}, platform r {CAR_R:.0f}, 8 horses on poles, cone canopy, "
        f"entry step and west rail gap, name sign facing the ride")


def build_ticket_booth(f):
    """Ticket booth south-west of the carousel entry, with a rope queue lane to the step."""
    f.boxr("booth_floor", "stone", 3380.0, 3620.0, -460.0, -220.0, 0.0, 4.0, shadow=False)
    f.boxr("booth_back", "white", 3605.0, 3615.0, -460.0, -220.0, 4.0, 230.0)
    f.boxr("booth_side", "white", 3380.0, 3620.0, -460.0, -450.0, 4.0, 230.0)
    f.boxr("booth_side", "white", 3380.0, 3620.0, -230.0, -220.0, 4.0, 230.0)
    # West front: lower panel, glass band, and a lit TICKETS band above it.
    f.boxr("booth_front_low", "teal", 3380.0, 3390.0, -450.0, -230.0, 4.0, 104.0)
    f.boxr("booth_glass", "glass", 3380.0, 3390.0, -430.0, -250.0, 108.0, 178.0, shadow=False)
    f.boxr("booth_sign", "black", 3372.0, 3382.0, -430.0, -250.0, 182.0, 224.0)
    f.boxr("booth_counter", "stone", 3365.0, 3400.0, -440.0, -240.0, 100.0, 110.0)
    for (px, py) in ((3395.0, -445.0), (3395.0, -235.0), (3600.0, -445.0), (3600.0, -235.0)):
        f.cylv("booth_post", "steel", px, py, 4.0, 230.0, 5.0)
    f.boxr("booth_roof", "coral", 3360.0, 3640.0, -480.0, -200.0, 230.0, 242.0)
    f.boxr("booth_led", "glowwarm", 3355.0, 3365.0, -440.0, -240.0, 218.0, 224.0, shadow=False)
    f.cylv("booth_jar", "glass", 3385.0, -300.0, 110.0, 132.0, 12.0)
    add_text(f, "tickets", "TICKETS", 3368.0, -340.0, 203.0, 180.0, 32.0)
    # Rope queue: posts from the booth west then north to the entry step, sagging ropes.
    queue_posts = [(3300.0, -340.0), (3300.0, -120.0), (3420.0, -60.0)]
    for (px, py) in queue_posts:
        f.cylv("queue_post", "darkmetal", px, py, 0.0, 92.0, 4.0)
        f.ell("queue_ball", "steel", px, py, 96.0, 7.0, 7.0, 7.0, shadow=False)
        f.cylv("queue_base", "darkmetal", px, py, 0.0, 8.0, 14.0)
    for i in range(len(queue_posts) - 1):
        (x0, y0) = queue_posts[i]
        (x1, y1) = queue_posts[i + 1]
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        f.seg("queue_rope", "coral", (x0, y0, 88.0), (mx, my, 72.0), 3.0)
        f.seg("queue_rope", "coral", (mx, my, 72.0), (x1, y1, 88.0), 3.0)
    bump("ticket_booths")
    log("ticket booth: west of the carousel entry, glass front, TICKETS sign, rope queue to the step")


# ------------------------------------------------------------------ furniture
def bench(f, lx, ly, dyaw):
    """A slatted bench facing dyaw (0 = east over the water), local u forward, v left."""
    d = math.radians(dyaw)

    def at(u, v, z):
        return (lx + math.cos(d) * u - math.sin(d) * v, ly + math.sin(d) * u + math.cos(d) * v, z)

    for (u, v, z, sx, sy, sz, mk) in (
            (0.0, 0.0, 46.0, 48.0, 180.0, 6.0, "white"),
            (-26.0, 0.0, 66.0, 6.0, 180.0, 16.0, "white"),
            (-26.0, 0.0, 84.0, 6.0, 180.0, 16.0, "white")):
        px, py, _pz = at(u, v, z)
        f.boxc("bench_slat", mk, px, py, z, sx, sy, sz, dyaw=dyaw)
    for sg in (-1.0, 1.0):
        for (u, z, sz) in ((18.0, 23.0, 46.0), (-26.0, 42.0, 84.0)):
            px, py, _pz = at(u, sg * 78.0, z)
            f.boxc("bench_leg", "black", px, py, z, 8.0, 8.0, sz, dyaw=dyaw)
    bump("benches")


def planter(f, lx, ly):
    """A stone planter with soil, one primitive palm and shrubs, flanking the east walkway."""
    for (lx0, lx1, ly0, ly1) in (
            (lx - 120.0, lx + 120.0, ly - 120.0, ly - 108.0),
            (lx - 120.0, lx + 120.0, ly + 108.0, ly + 120.0),
            (lx - 120.0, lx - 108.0, ly - 108.0, ly + 108.0),
            (lx + 108.0, lx + 120.0, ly - 108.0, ly + 108.0)):
        f.boxr("planter_wall", "stone", lx0, lx1, ly0, ly1, 0.0, 52.0)
    f.boxr("planter_cap", "stone", lx - 128.0, lx + 128.0, ly + 108.0, ly + 128.0, 52.0, 58.0)
    f.boxr("planter_cap", "stone", lx - 128.0, lx + 128.0, ly - 128.0, ly - 108.0, 52.0, 58.0)
    f.boxr("planter_soil", "soil", lx - 108.0, lx + 108.0, ly - 108.0, ly + 108.0, 42.0, 50.0, shadow=False)
    # Trunk leaning a little, crown of frond bars with flattened leaf ellipsoids.
    lean = 30.0 if ly > 0 else -30.0
    f.seg("palm_trunk", "bark", (lx, ly, 50.0), (lx + lean, ly, 330.0), 13.0)
    f.cylv("palm_trunk_ring", "bark", lx + lean * 0.5, ly, 180.0, 196.0, 15.0)
    for k in range(9):
        a = math.radians(k * 40.0 + (15.0 if ly > 0 else 35.0))
        ex, ey = lx + lean + 250.0 * math.cos(a), ly + 250.0 * math.sin(a)
        mx, my = lx + lean + 130.0 * math.cos(a), ly + 130.0 * math.sin(a)
        f.seg("palm_frond", "leaf", (lx + lean, ly, 332.0), (ex, ey, 258.0), 5.0, shadow=False)
        f.ell("palm_leaf", "leaf", mx, my, 312.0, 120.0, 26.0, 10.0,
              dyaw=math.degrees(a), shadow=False)
    for off in (-70.0, 70.0):
        f.ell("planter_shrub", "leaf_dark", lx + off, ly + off * 0.4, 78.0, 52.0, 48.0, 36.0, shadow=False)
    bump("planters")


def build_furniture(f):
    snap = f.b.snapshot()
    nv = len(TEXTS)
    cnt_before = dict(CNT)
    try:
        bench(f, 3250.0, -600.0, 90.0)     # facing north, toward the carousel from the south pavilion
        bench(f, 3250.0, 600.0, 270.0)     # facing south, toward the carousel from the north pavilion
        bench(f, 5180.0, -330.0, 0.0)      # facing east over the water between the ice stands
        bench(f, 5180.0, 330.0, 0.0)
        planter(f, 4750.0, -570.0)
        planter(f, 4750.0, 570.0)
    except Exception:  # noqa: BLE001
        f.b.rollback(snap)
        del TEXTS[nv:]
        CNT.clear()
        CNT.update(cnt_before)
        log("furniture: builder failed, its pieces were dropped:\n" + traceback.format_exc()[-1200:])
        return
    log("furniture: 4 benches (2 facing the carousel, 2 facing the water), 2 palm planters")


def build_lights_queue(f):
    add_light(f, "entry", 300.0, 0.0, 300.0, 70.0, 1100.0)
    add_light(f, "midstem", 1700.0, 0.0, 300.0, 60.0, 1000.0)
    add_light(f, "carousel", CAR_LX, 0.0, 300.0, 80.0, 1200.0)
    add_light(f, "arcade_s", 3250.0, -950.0, 255.0, 55.0, 900.0)
    add_light(f, "arcade_n", 3250.0, 950.0, 255.0, 55.0, 900.0)
    add_light(f, "ice_s", 4950.0, -950.0, 255.0, 50.0, 850.0)
    add_light(f, "ice_n", 4950.0, 950.0, 255.0, 50.0, 850.0)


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
def guarded(f, fn, what):
    snap = f.b.snapshot()
    n_texts = len(TEXTS)
    cnt_before = dict(CNT)
    try:
        fn(f)
    except Exception:  # noqa: BLE001
        f.b.rollback(snap)
        del TEXTS[n_texts:]
        CNT.clear()
        CNT.update(cnt_before)
        log(f"{what}: builder failed, its pieces were dropped:\n" + traceback.format_exc()[-1200:])


def run():
    global WORLD, WATER_IGNORE, CLEAR
    log("par_boardwalk_arcades: start (prefix %s, folder %s)" % (P, FOLDER))

    # Verify every engine shape exists before touching the level, so a missing mesh
    # leaves a previous build of this job intact (RULES.md checklist 8).
    missing = []
    for path, what in ((CUBE, "cube"), (CYL, "cylinder"), (SPHERE, "sphere"), (CONE, "cone")):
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
    site = find_site()
    if site is None:
        log("NO SITE: no candidate centre along the west deck passed every check; nothing built")
        return False
    cy, top = site
    CLEAR.claim(ROOT_X, ROOT_X + STEM_LX1, cy - STEM_HALF, cy + STEM_HALF, top - 700.0, top + 400.0)
    CLEAR.claim(ROOT_X + STEM_LX1, ROOT_X + HEAD_LX1, cy - HEAD_HALF, cy + HEAD_HALF, top - 700.0, top + 650.0)
    log(f"site claimed: stem x {ROOT_X:.0f}..{ROOT_X + STEM_LX1:.0f} y {cy - STEM_HALF:.0f}..{cy + STEM_HALF:.0f}; "
        f"head x {ROOT_X + STEM_LX1:.0f}..{ROOT_X + HEAD_LX1:.0f} y {cy - HEAD_HALF:.0f}..{cy + HEAD_HALF:.0f}")

    bt = Batch()
    f = Frame(bt, ROOT_X, cy, top, 0.0)
    guarded(f, build_deck, "deck")
    guarded(f, build_railings, "railings")
    guarded(f, build_lamps, "lamps")
    guarded(f, build_string_lights, "string lights")
    guarded(f, build_entry_sign, "entry sign")
    build_stalls(f)
    build_head_shops(f)
    guarded(f, build_carousel, "carousel")
    guarded(f, build_ticket_booth, "ticket booth")
    build_furniture(f)
    build_lights_queue(f)

    actors, instances = bt.flush()
    bump("ism_actors", actors)
    bump("instances", instances)
    spawn_texts()
    spawn_lights()
    log(f"par_boardwalk_arcades: done: site centre y {cy:.0f}, deck top {top:.2f}, "
        f"{actors} ISM actors, {instances} instances, {len(TEXTS)} signs, {len(LIGHTS)} lights, "
        f"{CLEAR.skipped} is_clear refusals during the site search")
    log(f"counts: {dict(sorted(CNT.items()))}")
    log("nothing hidden, nothing moved, nothing removed except pbwax_* actors from the previous run; "
        "the bay rail still crosses the pier root as it crosses the two bay piers (PC opens a gate)")
    return True


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
    try:
        unreal.log("PBWAX FAILED\n" + traceback.format_exc()[-2500:])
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
