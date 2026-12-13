"""632 par_ferris_wheel (label prefix pfwx_, folder City/Paradise/FerrisWheel).

SWARM.md table row 632, word for word:
    "An observation wheel on the pier: a tall steel wheel with closed glass cabins,
    LED rim lights, a boarding platform, a queue garden and a snack kiosk"

Governing section "Passes on 550-592 and paradise layer 3 (593-649, Dec 13)", word for word
in substance: same rules as 550-569 and 573-592: your own prefix and folder,
city_clear.Clearance before every piece, stand on clear.ground(x, y), skip and log where
that finds nothing, invented names, no people, no real brands, no browns on furniture,
never Ryan's tower, clear of every earlier job's pieces. No final pass.

Ryan's utopia rule (Dec 13), word for word: "We need to remember this needs to be utopia.
Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!).
Dubai + Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with
places to hang out and enjoy the ambiance of that place while talking to others. This is a
virtual world!"

What it builds and where (runtime-checked, nothing guessed in advance): one pier off the
bay's west beach deck (the boardwalk deck of tower_city_bay.py / out_promenade.py, x 5600..
6500, deck top about z -3699, the same shore jobs 271 and 318 build their beach clubs on,
land side). The pier is a new piece east of the deck edge (x 6500) over the bay water
(z -3750), so it cuts no beach: every beach-club tray of jobs 271 (hbcx_) and 318 (bchbx_)
stands land-side at x 5650..6100, west of the promenade walkway this pier butts against,
and the bay rail at x 6485 crosses the pier root exactly as it crosses the two existing
bay piers (the PC opens a gate; this script touches nothing existing). Local frame:
origin at (6500, cy) on the deck edge, +lx east over the water, +ly north along the
shore, lz up from the traced deck top. The centre cy is found at run time along the west
deck, each candidate fully checked (root ground traced flat at deck height, rw_keepout
sampled over the footprint, hard exclusion rectangles for the two bay piers, the marina,
the port search water, the three par_island_clubs islands and the four par_party_barges,
the city_ocean ship channel test, and city_clear boxes for the stem, the head, the wheel
disc and the entry sign) before anything is queued; the first candidate that passes every
check wins and is claimed, the rest are logged and skipped. If no candidate passes,
nothing is built. The wheel disc check keeps the tall wheel clear of the boardwalk pier
(pbwx_) and every other job's pieces at run time.

Pieces (all inside the claimed stem/head boxes):
  - pier deck: grey composite planks (new M_Pfwx deck materials in this job's folder, the
    city_marina grey-composite precedent: no brown wood) on a dark substrate with steel
    edge fascia, transverse and edge beams and steel piles run down to the traced seabed.
    Stem lx 0..2600 (26 m out), 10 m wide; T-head lx 2600..5200, 30 m across.
  - railings: posts with top and mid rails along both stem edges and round the whole head
    (and down the head's west edge either side of the stem); lamps along the rail
    (15 pier lamps: post, collar, globe, cap).
  - entry sign at the root: two posts, a panel and a lit strip, "SKY RIM PIER" on both faces.
  - observation wheel at lx 3900: 52 m rim (outer and inner chords with zigzag bracing and
    24 spokes), hub axle with lit caps on two A-frame supports with feet, pads, bolts and
    cross bracing, alternating warm/cool LED rim beads on the outer face, and 24 closed
    glass cabins hung upright from the rim (roof, floor, glass seated on the floor,
    mullions, warm interior glow, west-facing door), one stopped at the boarding point.
  - boarding platform under the wheel with steps and rope queues on both sides.
  - queue garden west of the wheel: three switchback rope lanes between clipped hedge
    beds, bollard lights, a ticket kiosk ("TICKETS") and a waiting canopy with two benches.
  - one snack kiosk ("SUGAR RIM") on the head's north side: stone floor, back cabinet with
    shelves and lit bottles, menu board, counter with foot rail and stools, slatted
    pergola roof, LED strip and a lit name sign.
  - dressing: four benches facing the water/centre, two palm planters at the head's east
    corners, seven warm/cool shadowless point lights.
Invented names only, no people, no real brands, no browns (grey composite deck, white,
steel, dark metal, stone). Instanced: one ISM actor per part+material.
New materials go in /Game/City/Paradise/FerrisWheel; every reused mesh/material path was
verified under unreal/Content/ on this branch, and is re-checked at run time before any
of this job's own old actors are destroyed, so a missing asset leaves the old build intact.
Safety: the ONLY actors ever destroyed are pfwx_* from a previous run of this script;
nothing existing is moved, hidden, re-materialled or deleted, and nothing is hidden.

Run in the live editor (PC session only):
    py "Scripts/par_ferris_wheel.py"
Log: par_ferris_wheel.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Bay water z -3750, west deck top about z -3699 (traced at run time).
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
import rw_keepout as RWK  # noqa: E402

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pfwx_"
FOLDER = "City/Paradise/FerrisWheel"
GAME = "/Game/City/Paradise/FerrisWheel"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt" if "__file__" in globals() else None

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

WZ = -3750.0                # bay water surface (tower_city_bay.WZ)
ROOT_X = 6500.0             # west deck water edge: coping east face, existing piers start here
WEST_DECK_Y = (-9900.0, 6500.0)
DECK_G_HI = (-3715.0, -3685.0)   # traced root ground must sit in this band

STEM_LX1 = 2600.0           # stem runs lx 0..2600 off the deck edge
HEAD_LX1 = 5200.0           # head east edge: world x 11700 at most
STEM_HALF = 500.0
HEAD_HALF = 1500.0
WHEEL_LX = 3900.0
WHEEL_R = 2600.0
WHEEL_HUB_Z = 3000.0
N_SEG = 48                 # rim truss segments per ring
N_CAB = 24                 # closed glass cabins
N_SPOKE = 24               # tension spokes (one ring set, in the wheel plane)

# Reused assets (every path verified under unreal/Content/ on this branch).
REUSED = {
    "white": "/Game/City/Plazas/M_PLZ_White",
    "steel": "/Game/City/Plazas/M_PLZ_Steel",
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "black": "/Game/City/Plazas/M_PLZ_Black",
    "darkmetal": "/Game/City/Plazas/M_PLZ_DarkMetal",
    "glass": "/Game/City/Furniture/M_Furn_Glass",
    "soil": "/Game/City/Furniture/M_Furn_Soil",
    "leaf": "/Game/City/StreetLife/M_Lifex_Leaf",
    "glowwhite": "/Game/City/Signage/M_SGN_GlowWhite",
    "glowwarm": "/Game/City/Signage/M_SGN_GlowWarm",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "benchslat": "/Game/Bay/ParkDetail/M_ParkX_BenchSlat",
    "benchmetal": "/Game/Bay/ParkDetail/M_ParkX_BlackMetal",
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
    print("[pfwx] " + str(msg))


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
            raise ValueError("pfwx part %s mixes meshes" % key)
        if e[1] is not mat:
            raise ValueError("pfwx part %s mixes materials" % key)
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

    def ybar(self, key, mat_key, lx, ly0, lz0, ly1, lz1, w, h, shadow=True):
        """A straight bar in a fixed-lx y-z plane: local y runs along the bar, roll turns it."""
        dy, dz = ly1 - ly0, lz1 - lz0
        ln = math.hypot(dy, dz)
        if ln < 0.5:
            bump("degenerate_skipped")
            return
        x, y = self.pt(lx, (ly0 + ly1) / 2.0)
        self.b.add(key, CUBE, MAT[mat_key],
                   xform(x, y, self.oz + (lz0 + lz1) / 2.0, yaw=self.yaw,
                         sx=w / 100.0, sy=ln / 100.0, sz=h / 100.0,
                         roll=math.degrees(math.atan2(dz, dy))), shadow)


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
    MAT["deck_a"] = make_mat("M_Pfwx_DeckA", (0.30, 0.31, 0.32), rough=0.85)
    MAT["deck_b"] = make_mat("M_Pfwx_DeckB", (0.23, 0.24, 0.26), rough=0.85)
    MAT["deck_dark"] = make_mat("M_Pfwx_DeckDark", (0.07, 0.07, 0.08), rough=0.9, metal=0.2)
    MAT["hedge"] = make_mat("M_Pfwx_Hedge", (0.10, 0.22, 0.10), rough=0.95)
    bump("materials_made", 4)
    log("materials: %d reused from main, 4 made in %s" % (CNT.get("materials_reused", 0), GAME))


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


# ------------------------------------------------------------------ site search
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
]

CANDIDATE_BASES = (-1400.0, 4200.0, -2200.0, 800.0, 2600.0, -5400.0, 3400.0,
                   -3000.0, 5400.0, -7600.0, -8200.0, 4800.0)
CANDIDATE_OFFSETS = (0.0, 600.0, -600.0, 1200.0, -1200.0, 2000.0, -2000.0,
                     3000.0, -3000.0, 4200.0, -4200.0)


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def footprint_points(cy):
    """Sample points over the stem and head (keep-out and ship-channel tests)."""
    pts = []
    for lx in (100.0, 800.0, 1600.0, 2400.0, 2580.0):
        for ly in (-STEM_HALF, 0.0, STEM_HALF):
            pts.append((ROOT_X + lx, cy + ly))
    for lx in (2700.0, 3400.0, 4200.0, 4900.0, 5150.0):
        for ly in (-HEAD_HALF, -750.0, 0.0, 750.0, HEAD_HALF):
            pts.append((ROOT_X + lx, cy + ly))
    return pts


def check_candidate(cy):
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
    for (x, y) in footprint_points(cy):
        why = RWK.rw_keepout_why(x, y)
        if why:
            return False, "inside the River Walk keep-out (%s) at (%.0f, %.0f)" % ("+".join(why), x, y)
    for (x, y) in footprint_points(cy):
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
         top - 700.0, top + 2100.0, 0.0),
        ("stem near-miss", ROOT_X + 60.0, ROOT_X + STEM_LX1 - 60.0,
         cy - STEM_HALF + 60.0, cy + STEM_HALF - 60.0, top - 700.0, top + 400.0, 50.0),
        ("head near-miss", ROOT_X + STEM_LX1 + 60.0, ROOT_X + HEAD_LX1 - 60.0,
         cy - HEAD_HALF + 60.0, cy + HEAD_HALF - 60.0, top - 700.0, top + 2100.0, 50.0),
        ("wheel disc", ROOT_X + WHEEL_LX - 400.0, ROOT_X + WHEEL_LX + 400.0,
         cy - WHEEL_R - 200.0, cy + WHEEL_R + 200.0,
         top, top + WHEEL_HUB_Z + WHEEL_R + 250.0, 50.0),
        ("entry sign", ROOT_X + 80.0, ROOT_X + 180.0, cy - 460.0, cy + 460.0,
         top, top + 420.0, 50.0),
    ]
    for (what, x0, x1, y0, y1, z0, z1, margin) in checks:
        if not CLEAR.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what="candidate y %.0f %s" % (cy, what)):
            return False, "%s blocked (see skip line above)" % what
    return True, top


def find_site():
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
            ok, info = check_candidate(cy)
            if ok:
                log("site: pier centre y %.0f (base %.0f offset %+.0f), "
                    "root x %.0f, head east x %.0f, traced deck top %.2f"
                    % (cy, base, off, ROOT_X, ROOT_X + HEAD_LX1, info))
                bump("candidates_tried", tried)
                return cy, info
            bump("candidates_rejected")
            log("site candidate y %.0f: refused, %s; next" % (cy, info))
        if tried > 48:
            break
    bump("candidates_tried", tried)
    return None


# ------------------------------------------------------------------ the pier deck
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


def build_deck(f):
    f.boxr("substrate", "deck_dark", 0.0, STEM_LX1, -STEM_HALF + 8.0, STEM_HALF - 8.0, -34.0, -9.0, shadow=False)
    f.boxr("substrate", "deck_dark", STEM_LX1, HEAD_LX1 - 8.0, -HEAD_HALF + 8.0, HEAD_HALF - 8.0, -34.0, -9.0,
           shadow=False)
    plank_field(f, 0.0, STEM_LX1, -STEM_HALF, STEM_HALF, 650.0)
    plank_field(f, STEM_LX1, HEAD_LX1, -HEAD_HALF, HEAD_HALF, 650.0)
    for (lx0, lx1, ly0, ly1) in (
            (0.0, STEM_LX1, -STEM_HALF, -STEM_HALF + 8.0),
            (0.0, STEM_LX1, STEM_HALF - 8.0, STEM_HALF),
            (STEM_LX1, HEAD_LX1, -HEAD_HALF, -HEAD_HALF + 8.0),
            (STEM_LX1, HEAD_LX1, HEAD_HALF - 8.0, HEAD_HALF),
            (HEAD_LX1 - 8.0, HEAD_LX1, -HEAD_HALF, HEAD_HALF)):
        f.boxr("fascia", "deck_dark", lx0, lx1, ly0, ly1, -34.0, -9.0)
    for lx in (300.0, 850.0, 1400.0, 1950.0, 2500.0):
        f.boxr("beam", "darkmetal", lx - 25.0, lx + 25.0, -420.0, 420.0, -115.0, -34.0)
        for ly in (-380.0, 380.0):
            pile(f, lx, ly)
    for ly in (-1300.0, 1300.0):
        f.boxr("beam_long", "darkmetal", STEM_LX1, HEAD_LX1, ly - 25.0, ly + 25.0, -115.0, -34.0)
    for lx in (2950.0, 3600.0, 4250.0, 4900.0):
        f.boxr("beam", "darkmetal", lx - 25.0, lx + 25.0, -1300.0, 1300.0, -115.0, -34.0)
    for lx in (2950.0, 3600.0, 4250.0, 4900.0, 5150.0):
        for ly in (-1300.0, 1300.0):
            pile(f, lx, ly)
    for ly in (-650.0, 0.0, 650.0):
        pile(f, 5150.0, ly)
    for side in (-1.0, 1.0):
        f.boxr("beam_edge", "darkmetal", 0.0, STEM_LX1, side * 445.0 - 25.0, side * 445.0 + 25.0,
               -115.0, -34.0)
        f.boxr("beam_edge", "darkmetal", STEM_LX1, HEAD_LX1 - 8.0, side * 1445.0 - 25.0,
               side * 1445.0 + 25.0, -115.0, -34.0)
    f.boxr("beam_edge", "darkmetal", HEAD_LX1 - 80.0, HEAD_LX1 - 30.0, -HEAD_HALF, HEAD_HALF,
           -115.0, -34.0)
    f.boxr("beam_edge", "darkmetal", STEM_LX1 - 25.0, STEM_LX1 + 25.0,
           -(HEAD_HALF - 55.0), HEAD_HALF - 55.0, -115.0, -34.0)
    for lx in (300.0, 850.0, 1400.0, 1950.0, 2500.0):
        for ly in (-445.0, 445.0):
            pile(f, lx, ly)
    for lx in (2950.0, 3600.0, 4250.0, 4900.0, 5150.0):
        for ly in (-1445.0, 1445.0):
            pile(f, lx, ly)
    for ly in (-1445.0, 1445.0):
        pile(f, STEM_LX1, ly)
    log("deck: stem 0..%.0f x %.0f, head %.0f..%.0f x %.0f, top lz 0, piles to the traced seabed"
        % (STEM_LX1, 2 * STEM_HALF, STEM_LX1, HEAD_LX1, 2 * HEAD_HALF))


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
    for ly in (-STEM_HALF + 15.0, STEM_HALF - 15.0):
        rail_x(f, 0.0, STEM_LX1, ly)
    rail_x(f, STEM_LX1, HEAD_LX1, -HEAD_HALF + 40.0)
    rail_x(f, STEM_LX1, HEAD_LX1, HEAD_HALF - 40.0)
    rail_y(f, -HEAD_HALF, HEAD_HALF, HEAD_LX1 - 45.0)
    rail_y(f, -HEAD_HALF, -STEM_HALF, STEM_LX1 + 15.0)
    rail_y(f, STEM_HALF, HEAD_HALF, STEM_LX1 + 15.0)
    bump("railings")
    log("railings: both stem edges and round the whole head, west edge flanking the stem")


def pier_lamp(f, lx, ly):
    f.cylv("lamp_base", "darkmetal", lx, ly, 0.0, 14.0, 17.0)
    f.cylv("lamp_post", "black", lx, ly, 14.0, 306.0, 6.0)
    f.cylv("lamp_collar", "darkmetal", lx, ly, 298.0, 310.0, 9.0)
    f.ell("lamp_globe", "bulb", lx, ly, 322.0, 17.0, 17.0, 19.0, shadow=False)
    f.cylv("lamp_cap", "darkmetal", lx, ly, 338.0, 344.0, 23.0)
    f.cone("lamp_finial", "darkmetal", lx, ly, 356.0, 13.0, 24.0)
    bump("lamps")


def build_lamps(f):
    for lx in (350.0, 1150.0, 1950.0):
        for side in (-1.0, 1.0):
            pier_lamp(f, lx, side * (STEM_HALF - 45.0))
    for ly in (-1300.0, -650.0, 0.0, 650.0, 1300.0):
        pier_lamp(f, HEAD_LX1 - 80.0, ly)
    for lx in (3300.0, 4500.0):
        for side in (-1.0, 1.0):
            pier_lamp(f, lx, side * (HEAD_HALF - 65.0))
    log("lamps along the rail: stem pairs, head east edge and head sides (globe lamps, emissive)")


# ------------------------------------------------------------------ entry sign
def build_entry_sign(f):
    for side in (-1.0, 1.0):
        f.cylv("sign_base", "darkmetal", 120.0, side * 380.0, 0.0, 12.0, 20.0)
        f.cylv("sign_post", "white", 120.0, side * 380.0, 0.0, 360.0, 9.0)
    f.boxr("sign_panel", "black", 105.0, 145.0, -440.0, 440.0, 295.0, 390.0)
    f.boxr("sign_trim", "white", 102.0, 148.0, -440.0, 440.0, 390.0, 398.0)
    f.boxr("sign_led", "glowwarm", 100.0, 106.0, -420.0, 420.0, 300.0, 307.0, shadow=False)
    f.boxr("sign_led", "glowwarm", 144.0, 150.0, -420.0, 420.0, 300.0, 307.0, shadow=False)
    add_text(f, "entry_w", "SKY RIM PIER", 102.0, 0.0, 342.0, 180.0, 56.0)
    add_text(f, "entry_e", "SKY RIM PIER", 148.0, 0.0, 342.0, 0.0, 56.0)
    bump("entry_signs")
    log("entry sign at the pier root: posts, panel, lit strip, SKY RIM PIER on both faces")


# ------------------------------------------------------------------ the wheel
def wheel_cabin(f, lx, ang_deg):
    a = math.radians(ang_deg)
    ry = WHEEL_R * math.cos(a)
    rz = WHEEL_HUB_Z + WHEEL_R * math.sin(a)
    f.cylv("cab_hanger", "steel", lx, ry, rz - 84.0, rz + 5.0, 8.0)
    f.boxc("cab_roof", "white", lx, ry, rz - 92.0, 190.0, 210.0, 16.0)
    f.boxc("cab_glass", "glass", lx, ry, rz - 176.0, 160.0, 180.0, 154.0)
    f.boxc("cab_glow", "glowwarm", lx, ry, rz - 175.0, 110.0, 130.0, 100.0, shadow=False)
    f.boxc("cab_floor", "white", lx, ry, rz - 260.0, 180.0, 200.0, 14.0)
    for dx in (-80.0, 80.0):
        for dy in (-90.0, 90.0):
            f.boxc("cab_post", "darkmetal", lx + dx, ry + dy, rz - 176.0, 12.0, 12.0, 154.0)
    for dy in (-45.0, 45.0):
        f.boxc("cab_mullion", "darkmetal", lx + 81.5, ry + dy, rz - 176.0, 3.0, 6.0, 154.0)
    for sg in (-1.0, 1.0):
        for dx in (-40.0, 0.0, 40.0):
            f.boxc("cab_mullion", "darkmetal", lx + dx, ry + sg * 91.5, rz - 176.0, 6.0, 3.0, 154.0)
    f.boxc("cab_door", "darkmetal", lx - 83.0, ry, rz - 179.0, 6.0, 95.0, 148.0)
    bump("wheel_cabins")


def build_wheel(f):
    lx = WHEEL_LX
    hub = WHEEL_HUB_Z
    for sx in (lx - 300.0, lx + 300.0):
        for sy in (-850.0, 850.0):
            f.boxr("sup_pad", "stone", sx - 180.0, sx + 180.0, sy - 180.0, sy + 180.0, 0.0, 35.0)
            f.boxr("sup_baseplate", "darkmetal", sx - 140.0, sx + 140.0, sy - 140.0, sy + 140.0, 35.0, 48.0)
            for bx in (-100.0, 100.0):
                for by in (-100.0, 100.0):
                    f.cylv("sup_bolt", "steel", sx + bx, sy + by, 48.0, 58.0, 4.0)
            f.ybar("sup_leg", "white", sx, sy, 40.0, 0.0, hub - 30.0, 90.0, 90.0)
        f.ybar("sup_leg_tie", "steel", sx, -590.0, 680.0, 590.0, 680.0, 40.0, 40.0)
        f.ybar("sup_xbrace", "steel", sx, -730.0, 250.0, 270.0, 1250.0, 28.0, 28.0)
        f.ybar("sup_xbrace", "steel", sx, 730.0, 250.0, -270.0, 1250.0, 28.0, 28.0)
        f.boxr("sup_bearing", "darkmetal", sx - 65.0, sx + 65.0, -75.0, 75.0, hub - 75.0, hub + 75.0)
    for sy in (-850.0, 850.0):
        f.boxr("sup_tiebeam", "darkmetal", lx - 300.0, lx + 300.0, sy - 35.0, sy + 35.0, 70.0, 130.0)
    f.seg("hub_axle", "white", (lx - 340.0, 0.0, hub), (lx + 340.0, 0.0, hub), 50.0)
    for sx in (lx - 370.0, lx + 370.0):
        f.seg("hub_disc", "steel", (sx - 30.0, 0.0, hub), (sx + 30.0, 0.0, hub), 80.0)
    f.seg("hub_light", "glowwarm", (lx - 55.0, 0.0, hub), (lx + 55.0, 0.0, hub), 58.0, shadow=False)
    for i in range(N_SEG):
        a0 = math.radians(360.0 * i / N_SEG)
        a1 = math.radians(360.0 * (i + 1) / N_SEG)
        f.ybar("rim_out", "white", lx,
               WHEEL_R * math.cos(a0), hub + WHEEL_R * math.sin(a0),
               WHEEL_R * math.cos(a1), hub + WHEEL_R * math.sin(a1), 40.0, 40.0)
        f.ybar("rim_in", "steel", lx,
               (WHEEL_R - 95.0) * math.cos(a0), hub + (WHEEL_R - 95.0) * math.sin(a0),
               (WHEEL_R - 95.0) * math.cos(a1), hub + (WHEEL_R - 95.0) * math.sin(a1), 24.0, 24.0)
        if i % 2 == 0:
            p, q = (WHEEL_R, a0), (WHEEL_R - 95.0, a1)
        else:
            p, q = (WHEEL_R - 95.0, a0), (WHEEL_R, a1)
        f.ybar("rim_brace", "steel", lx,
               p[0] * math.cos(p[1]), hub + p[0] * math.sin(p[1]),
               q[0] * math.cos(q[1]), hub + q[0] * math.sin(q[1]), 16.0, 16.0)
        if i % 4 == 0:
            f.ell("rim_light_warm", "glowwarm", lx, (WHEEL_R + 24.0) * math.cos(a0),
                  hub + (WHEEL_R + 24.0) * math.sin(a0), 10.0, 10.0, 10.0, shadow=False)
        elif i % 4 == 2:
            f.ell("rim_light_cool", "glowwhite", lx, (WHEEL_R + 24.0) * math.cos(a0),
                  hub + (WHEEL_R + 24.0) * math.sin(a0), 10.0, 10.0, 10.0, shadow=False)
    for k in range(N_SPOKE):
        a = math.radians(k * 360.0 / N_SPOKE)
        f.ybar("spoke", "white", lx,
               60.0 * math.cos(a), hub + 60.0 * math.sin(a),
               (WHEEL_R - 95.0) * math.cos(a), hub + (WHEEL_R - 95.0) * math.sin(a), 15.0, 15.0)
    for k in range(N_CAB):
        wheel_cabin(f, lx, -90.0 + k * 360.0 / N_CAB)
    f.boxr("board_deck", "stone", lx - 200.0, lx + 200.0, -300.0, 300.0, 0.0, 45.0)
    f.boxr("board_step", "stone", lx - 300.0, lx - 200.0, -200.0, 200.0, 0.0, 22.0)
    # Second step rises to just under the bottom cabin's floor (floor underside at
    # hub - rim - 267, so the top lands 3 cm below it, never touching or coplanar).
    f.boxr("board_step", "stone", lx - 200.0, lx - 110.0, -150.0, 150.0, 45.0, 130.0)
    for side in (-1.0, 1.0):
        pts = [(lx - 620.0, side * 250.0), (lx - 300.0, side * 300.0)]
        for (px, py) in pts:
            f.cylv("queue_post", "steel", px, py, 0.0, 90.0, 5.0)
            f.cylv("queue_base", "darkmetal", px, py, 0.0, 6.0, 13.0)
            f.cylv("queue_cap", "bulb", px, py, 90.0, 94.0, 6.0)
        mid = ((pts[0][0] + pts[1][0]) / 2.0, (pts[0][1] + pts[1][1]) / 2.0, 74.0)
        f.seg("queue_rope", "black", (pts[0][0], pts[0][1], 88.0), mid, 3.0, shadow=False)
        f.seg("queue_rope", "black", mid, (pts[1][0], pts[1][1], 88.0), 3.0, shadow=False)
    sx = lx - 310.0
    f.boxr("wheel_sign", "black", sx - 6.0, sx + 4.0, -600.0, 600.0, 280.0, 360.0)
    for side in (-1.0, 1.0):
        f.boxr("wheel_sign_mount", "steel", sx - 4.0, sx + 4.0, side * 600.0, side * 648.0, 312.0, 328.0)
    add_text(f, "wheel", "SKY RIM", sx - 10.0, 0.0, 320.0, 180.0, 56.0)
    bump("wheels")
    log("wheel: plane lx %.0f, rim r %.0f, hub %.0f over the deck, %d cabins, A-frame supports, boarding deck"
        % (lx, WHEEL_R, hub, N_CAB))


# ------------------------------------------------------------------ queue garden
def hedge_bed(f, lx0, lx1, ly0, ly1):
    f.boxr("hedge_soil", "soil", lx0, lx1, ly0, ly1, 0.0, 30.0, shadow=False)
    f.boxr("hedge_core", "hedge", lx0, lx1, ly0, ly1, 30.0, 78.0)
    f.boxr("hedge_trim", "leaf", lx0, lx1, ly0, ly1, 78.0, 86.0, shadow=False)
    bump("hedge_beds")


def bollard(f, lx, ly):
    f.cylv("bollard_body", "darkmetal", lx, ly, 0.0, 64.0, 8.0)
    f.cylv("bollard_band", "glowwarm", lx, ly, 64.0, 71.0, 7.4)
    f.cylv("bollard_cap", "darkmetal", lx, ly, 71.0, 76.0, 9.0)
    bump("bollards")


def build_queue_garden(f):
    runs = (
        ("qa", 2750.0, 3150.0, -1250.0),
        ("qb", 3150.0, 2750.0, -800.0),
        ("qc", 2750.0, 3150.0, -350.0),
    )
    for (_tag, x0, x1, y) in runs:
        n = max(1, int(abs(x1 - x0) // 200.0))
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            for dy in (-90.0, 90.0):
                f.cylv("q_post", "steel", x, y + dy, 0.0, 92.0, 3.5)
                f.cylv("q_base", "darkmetal", x, y + dy, 0.0, 3.0, 10.0)
                f.cylv("q_cap", "bulb", x, y + dy, 92.0, 96.0, 4.5)
        for dy in (-93.0, 87.0):
            f.boxr("q_rope", "glowwarm", min(x0, x1), max(x0, x1), y + dy, y + dy + 6.0,
                   78.0, 82.0, shadow=False)
        bump("queue_runs")
    hedge_bed(f, 2700.0, 3200.0, -1420.0, -1340.0)
    hedge_bed(f, 2700.0, 3200.0, -1040.0, -960.0)
    hedge_bed(f, 2700.0, 3200.0, -590.0, -510.0)
    hedge_bed(f, 2700.0, 3200.0, -140.0, -60.0)
    for (x, y) in ((2720.0, -1180.0), (3180.0, -880.0), (2720.0, -680.0), (3180.0, -280.0)):
        bollard(f, x, y)
    # Ticket kiosk beside the lanes (front faces the queue garden to the south).
    ox, oy = 2950.0, 150.0
    f.boxr("kiosk_body", "white", ox - 160.0, ox + 160.0, oy - 130.0, oy + 130.0, 0.0, 260.0)
    f.boxr("kiosk_plinth", "darkmetal", ox - 164.0, ox + 164.0, oy - 134.0, oy + 134.0, 0.0, 14.0)
    f.boxr("kiosk_cap", "white", ox - 170.0, ox + 170.0, oy - 140.0, oy + 140.0, 260.0, 272.0)
    f.boxr("kiosk_cap_led", "glowwarm", ox - 160.0, ox + 160.0, oy - 138.0, oy + 138.0,
           256.0, 260.0, shadow=False)
    f.boxr("kiosk_glass", "glass", ox - 130.0, ox + 130.0, oy - 126.0, oy - 118.0, 90.0, 230.0)
    f.boxr("kiosk_counter", "stone", ox - 130.0, ox + 130.0, oy - 126.0, oy - 100.0, 90.0, 100.0)
    f.boxr("kiosk_sign", "darkmetal", ox - 140.0, ox + 140.0, oy - 132.0, oy - 120.0, 232.0, 272.0)
    f.boxr("kiosk_led", "glowwarm", ox - 128.0, ox + 128.0, oy - 130.0, oy - 128.0, 238.0, 266.0,
           shadow=False)
    add_text(f, "tickets", "TICKETS", ox, oy - 134.0, 252.0, -90.0, 30.0)
    # Waiting canopy with two benches, east of the wheel supports (clear of their pads).
    cx, cyy = 4750.0, -800.0
    for lx in (-290.0, 290.0):
        for ly in (-190.0, 190.0):
            f.boxc("canopy_post", "steel", cx + lx, cyy + ly, 160.0, 10.0, 10.0, 320.0)
    f.boxr("canopy_roof", "white", cx - 320.0, cx + 320.0, cyy - 220.0, cyy + 220.0, 320.0, 336.0)
    f.boxr("canopy_fascia", "darkmetal", cx - 326.0, cx + 326.0, cyy - 226.0, cyy - 220.0, 312.0, 336.0)
    f.boxr("canopy_fascia", "darkmetal", cx - 326.0, cx + 326.0, cyy + 220.0, cyy + 226.0, 312.0, 336.0)
    f.boxr("canopy_led", "glowwarm", cx - 300.0, cx + 300.0, cyy - 200.0, cyy - 190.0, 316.0, 320.0,
           shadow=False)
    f.boxr("canopy_led", "glowwarm", cx - 300.0, cx + 300.0, cyy + 190.0, cyy + 200.0, 316.0, 320.0,
           shadow=False)
    f.boxr("canopy_bench_seat", "white", cx - 180.0, cx - 20.0, cyy - 30.0, cyy + 30.0, 44.0, 48.0)
    f.boxr("canopy_bench_seat", "white", cx + 20.0, cx + 180.0, cyy - 30.0, cyy + 30.0, 44.0, 48.0)
    for bx in (cx - 180.0, cx - 20.0, cx + 20.0, cx + 180.0):
        f.boxr("canopy_bench_leg", "darkmetal", bx - 4.0, bx + 4.0, cyy - 24.0, cyy + 24.0, 0.0, 44.0)
    bump("queue_gardens")
    log("queue garden: 3 rope lanes with hedge beds, bollards, ticket kiosk, waiting canopy")


# ------------------------------------------------------------------ snack kiosk
def stool_at(f, lx, ly):
    f.cylv("stool_base", "darkmetal", lx, ly, 0.0, 6.0, 18.0)
    f.cylv("stool_post", "darkmetal", lx, ly, 6.0, 68.0, 4.0)
    f.cylv("stool_footring", "darkmetal", lx, ly, 20.0, 23.0, 19.0)
    f.cylv("stool_seat", "white", lx, ly, 68.0, 76.0, 22.0)


def build_snack_kiosk(f):
    s = 1.0
    lx0, lx1 = 3750.0, 4450.0
    f.boxr("snack_floor", "stone", lx0, lx1, min(s * 790.0, s * 1230.0), max(s * 790.0, s * 1230.0),
           0.0, 5.0, shadow=False)
    f.boxr("snack_back", "white", lx0, lx1, min(s * 1130.0, s * 1210.0), max(s * 1130.0, s * 1210.0),
           5.0, 205.0)
    for z_top in (138.0, 178.0):
        f.boxr("snack_shelf", "white", lx0 + 40.0, lx1 - 40.0,
               min(s * 1105.0, s * 1130.0), max(s * 1105.0, s * 1130.0), z_top - 5.0, z_top)
        for i, lx in enumerate(range(int(lx0 + 80.0), int(lx1 - 70.0), 55)):
            mat_key = ("glass", "glowwarm", "white")[i % 3]
            key = ("bottle_glass", "bottle_warm", "bottle_white")[i % 3]
            f.cylv(key, mat_key, float(lx), s * 1116.0, z_top, z_top + 28.0, 6.0)
            f.cylv(key, mat_key, float(lx), s * 1116.0, z_top + 28.0, z_top + 37.0, 2.3)
    f.boxr("snack_menu", "white", lx0 + 60.0, lx0 + 300.0,
           min(s * 1122.0, s * 1130.0), max(s * 1122.0, s * 1130.0), 118.0, 192.0, shadow=False)
    for i, zc in enumerate((168.0, 150.0, 132.0)):
        f.boxr("snack_menu_line", "black", lx0 + 85.0, lx0 + 275.0 - i * 30.0,
               min(s * 1118.0, s * 1123.0), max(s * 1118.0, s * 1123.0), zc - 3.0, zc + 3.0, shadow=False)
    f.boxr("snack_counter", "black", lx0 + 20.0, lx1 - 20.0,
           min(s * 805.0, s * 875.0), max(s * 805.0, s * 875.0), 5.0, 100.0)
    f.boxr("snack_top", "stone", lx0 + 10.0, lx1 - 10.0,
           min(s * 795.0, s * 895.0), max(s * 795.0, s * 895.0), 100.0, 110.0)
    f.seg("snack_footrail", "steel", (lx0 + 40.0, s * 772.0, 28.0), (lx1 - 40.0, s * 772.0, 28.0), 4.0)
    for lx in (3880.0, 4080.0, 4280.0):
        stool_at(f, lx, s * 735.0)
        f.seg("snack_rail_bracket", "steel", (lx, s * 815.0, 28.0), (lx, s * 772.0, 28.0), 3.0)
    for lx in (3850.0, 4200.0):
        f.cylv("bottle_glass", "glass", lx, s * 845.0, 110.0, 138.0, 6.0)
        f.cylv("bottle_glass", "glass", lx, s * 845.0, 138.0, 147.0, 2.3)
    f.boxc("snack_napkins", "white", 4020.0, s * 845.0, 122.0, 34.0, 24.0, 24.0)
    for lx in (3780.0, 4420.0):
        for ly in (s * 830.0, s * 1180.0):
            f.cylv("snack_post", "steel", lx, ly, 5.0, 290.0, 6.0)
    for lx in (3780.0, 4420.0):
        f.cylv("snack_post_flange", "steel", lx, s * 830.0, 110.0, 115.0, 11.0)
        f.cylv("snack_post_flange", "steel", lx, s * 1180.0, 205.0, 211.0, 11.0)
    f.boxr("snack_beam", "steel", lx0 + 20.0, lx1 - 20.0,
           min(s * 815.0, s * 845.0), max(s * 815.0, s * 845.0), 282.0, 292.0)
    f.boxr("snack_beam", "steel", lx0 + 20.0, lx1 - 20.0,
           min(s * 1165.0, s * 1195.0), max(s * 1165.0, s * 1195.0), 282.0, 292.0)
    x = lx0 + 30.0
    while x < lx1 - 30.0:
        f.boxr("snack_roof", "white", x, x + 36.0, min(s * 800.0, s * 1210.0), max(s * 800.0, s * 1210.0),
               292.0, 300.0)
        x += 45.0
    f.boxr("snack_led", "glowwarm", lx0 + 40.0, lx1 - 40.0,
           min(s * 818.0, s * 838.0), max(s * 818.0, s * 838.0), 276.0, 282.0, shadow=False)
    f.boxr("snack_sign", "black", lx0 + 100.0, lx1 - 100.0,
           min(s * 798.0, s * 812.0), max(s * 798.0, s * 812.0), 224.0, 282.0)
    for lx in (3920.0, 4280.0):
        f.boxr("snack_sign_rod", "steel", lx - 3.0, lx + 3.0,
               min(s * 805.0, s * 830.0), max(s * 805.0, s * 830.0), 260.0, 292.0)
    add_text(f, "snack", "SUGAR RIM", 4100.0, s * 794.0, 253.0, -s * 90.0, 34.0)
    bump("snack_kiosks")
    log("snack kiosk SUGAR RIM: head north side, counter, stools, pergola, sign")


# ------------------------------------------------------------------ furniture
def planter(f, lx, ly):
    """A stone planter with soil, one palm and two shrubs."""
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


def bench(f, lx, ly, dyaw):
    """A modern bench facing dyaw (0 = east over the water), on the real ParkX meshes
    (the out_park.py bench recipe): chamfered composite seat/back slats (180 cm long,
    mesh local y along the bench) on chamfered black bar frames. Local u forward, v left."""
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


def build_furniture(f):
    bench(f, 4650.0, -1150.0, 90.0)
    bench(f, 4650.0, 850.0, 270.0)
    bench(f, 3100.0, 1100.0, 180.0)
    bench(f, 3400.0, -1300.0, 0.0)
    planter(f, 4950.0, -1280.0)
    planter(f, 4950.0, 1280.0)
    log("furniture: 4 benches, 2 palm planters at the head's east corners")


def build_lights_queue(f):
    add_light(f, "entry", 300.0, 0.0, 300.0, 70.0, 1100.0)
    add_light(f, "midstem", 1400.0, 0.0, 300.0, 60.0, 1000.0)
    add_light(f, "wheel", WHEEL_LX, 0.0, 1400.0, 60.0, 1200.0, color=(220, 235, 255))
    add_light(f, "queue", 2950.0, -800.0, 260.0, 55.0, 900.0)
    add_light(f, "snack", 4100.0, 1000.0, 240.0, 55.0, 900.0)
    add_light(f, "head_east", 4950.0, 0.0, 280.0, 55.0, 1000.0)
    add_light(f, "kiosk", 2950.0, 150.0, 260.0, 50.0, 800.0)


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
    log("par_ferris_wheel: start (prefix %s, folder %s)" % (P, FOLDER))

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

    prior = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        eas.destroy_actor(a)
    log("destroyed %d old %s* actors (only %s* actors are ever destroyed; nothing is hidden)" % (len(prior), P, P))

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
    CLEAR.claim(ROOT_X + STEM_LX1, ROOT_X + HEAD_LX1, cy - HEAD_HALF, cy + HEAD_HALF, top - 700.0, top + 1200.0)
    log("site claimed: stem x %.0f..%.0f y %.0f..%.0f; head x %.0f..%.0f y %.0f..%.0f"
        % (ROOT_X, ROOT_X + STEM_LX1, cy - STEM_HALF, cy + STEM_HALF,
           ROOT_X + STEM_LX1, ROOT_X + HEAD_LX1, cy - HEAD_HALF, cy + HEAD_HALF))

    bt = Batch()
    f = Frame(bt, ROOT_X, cy, top, 0.0)
    build_deck(f)
    build_railings(f)
    build_lamps(f)
    build_entry_sign(f)
    build_wheel(f)
    build_queue_garden(f)
    build_snack_kiosk(f)
    build_furniture(f)
    build_lights_queue(f)

    actors, instances = bt.flush()
    bump("ism_actors", actors)
    bump("instances", instances)
    spawn_texts()
    spawn_lights()
    log("par_ferris_wheel: done: site centre y %.0f, deck top %.2f, "
        "%d ISM actors, %d instances, %d signs, %d lights, "
        "%d is_clear refusals during the site search"
        % (cy, top, actors, instances, len(TEXTS), len(LIGHTS), CLEAR.skipped))
    log("counts: %s" % (dict(sorted(CNT.items()))))
    log("nothing hidden, nothing moved, nothing removed except pfwx_* actors from the previous run; "
        "the bay rail still crosses the pier root as it crosses the two bay piers (PC opens a gate)")
    return True


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
    try:
        unreal.log("PFWX FAILED\n" + traceback.format_exc()[-2500:])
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
