"""1125 par_circus_tents (label prefix pctx_, folder City/Paradise/CircusTents).

SWARM.md table row 1125, word for word:
    "Circus tents: striped big-top tents with aerial rigs, a midway and a
    cocktail lounge | `pctx_` | `City/Paradise/CircusTents` |  | open"

Ryan's utopia rule (Dec 13), word for word: "We need to remember this needs to be
utopia. Tons of places to hang out like clubs, bars, pubs, lounges rooftop views
(like Athens!). Dubai + Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii
paradise ... all loaded with places to hang out and enjoy the ambiance of that
place while talking to others. This is a virtual world!" A circus ground with a
midway to gather on and a cocktail lounge to sit in is exactly that layer.

What it builds and where (runtime-checked, nothing guessed in advance): ONE
circus ground on a 64 x 64 m paved pad inside one 90 x 90 m city block
(outskirts_plan.py blocks, every ring, nearest each district centre first, then
the four quadrant offsets inside the block). A block is accepted only when
city_clear.Clearance.ground() finds dry, usable ground at thirteen sample points
over the pad (never water, spread at most 170 cm), no sample is inside the River
Walk keep-out, and a city_clear box over the whole pad and tent height is clear;
the pad slab stands on the lowest traced ground. The first candidate that passes
every check wins and is claimed, the rest are logged and skipped. If none passes,
nothing is built and the log says so.

On the pad (local frame: origin at the pad centre, +lx east, +ly north, lz up
from the traced pad top):

  - a MAIN BIG TOP ("STARLIGHT BIG TOP", 31 m across, wall 5.2 m, apex about
    11.4 m): alternating crimson-and-cream wall panels and a striped conical
    canvas roof of 24 pitched sectors with a valance ring, rim bulbs, guy ropes
    to ground stakes, a south entrance with open flaps and the name sign over
    it, and inside a king pole, a circular aerial rigging ring with four
    trapezes, two hanging silks, a ladder up the pole and a blue crash mat;
  - a SMALL BIG TOP ("LITTLE TOP", 19.6 m across) in teal-and-cream stripes to
    the north-east, entrance to the south-west, with its own silks and mat;
  - an outdoor AERIAL RIG on the lawn east of centre: two A-frame masts with a
    crossbar, two trapezes at working height, two silks, a trapeze platform and
    a crash mat, so the rigging reads from the midway;
  - a MIDWAY: a paved spine along the south half of the pad with transverse
    pavers, seven prize-game stalls in two rows facing each other across the
    walk (striped awnings, prize shelves, lit name signs, invented names only),
    lamp posts with festoon light strings between them, benches, bins and palm
    planters;
  - a COCKTAIL LOUNGE ("MIDWAY MOON LOUNGE") on a plank deck at the south-east
    corner: a back bar with shelves and bottles under a striped canopy, a lit
    hanging sign, three sofas round a fire pit, high tables with stools, palm
    planters and festoon lights;
  - the ground furniture: an entry arch ("STARLIGHT CIRCUS") over the south
    path with bulb trim, the path itself in alternating pavers, a ticket booth
    ("TICKETS") with a rope queue beside it, bollard path lights, and warm
    shadowless point lights at the tents, the midway, the rig and the lounge.

Invented names only, no people, no real brands. Instanced: one ISM actor per
part and material. New materials (crimson/cream/teal/gold canvas, grey deck
tones, teal velvet, crash-mat blue, fire glow) go in
/Game/City/Paradise/CircusTents; every reused mesh/material path was verified
under unreal/Content/ on this branch (the par_carousels.py set), and is
re-checked at run time before any of this job's own old actors are destroyed,
so a missing asset leaves the old build intact.

Safety: the ONLY actors ever destroyed are pctx_* from a previous run of this
script; nothing existing is moved, hidden, re-materialled or deleted, and
nothing is hidden. city_clear is created with own_prefix="pctx_" (no
allow_water: the pad is inland dry land, verified by the ground sampling).

Builders reused under the pctx_ prefix (copied, as the other paradise scripts
do, because those scripts run on import): Batch/Frame instancing, materials,
ParkX benches and palm planters, ticket booth and rope queue, the block-interior
site search (outskirts_plan blocks, thirteen-point ground trace, dry-land test)
from par_carousels.py (job 654).

Run in the live editor (PC session only):
    py "Scripts/par_circus_tents.py"
Log: par_circus_tents.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Bay water z -3750 (tower_city_bay.WZ).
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

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pctx_"
FOLDER = "City/Paradise/CircusTents"
GAME = "/Game/City/Paradise/CircusTents"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt" if "__file__" in globals() else None

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

WZ = -3750.0                 # bay water surface (tower_city_bay.WZ)

PAD_HALF = 3200.0            # 64 x 64 m pad inside a 90 m block
TENT_TOP = 1600.0            # clearance height over the highest ground sample
MAX_SPREAD = 170.0

CIRCUS_NAME = "STARLIGHT CIRCUS"
MAIN_NAME = "STARLIGHT BIG TOP"
SMALL_NAME = "LITTLE TOP"
LOUNGE_NAME = "MIDWAY MOON LOUNGE"

MAIN_C = (-1250.0, 950.0)    # main big top centre (local)
MAIN_R = 1550.0
MAIN_WALL = 520.0
MAIN_ROOF = 620.0
SMALL_C = (1850.0, 1550.0)   # small big top centre
SMALL_R = 980.0
SMALL_WALL = 420.0
SMALL_ROOF = 460.0

# Reused assets (every path verified under unreal/Content/ on this branch).
REUSED = {
    "white": "/Game/City/Plazas/M_PLZ_White",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "darkmetal": "/Game/City/Furniture/M_Furn_DarkMetal",
    "black": "/Game/Materials/Exterior/M_Ext_Black",
    "stone": "/Game/Bay/MI_Bay_StoneWhite",
    "glass": "/Game/Bay/MI_Bay_GlassTeal",
    "soil": "/Game/City/Furniture/M_Furn_Soil",
    "glowwarm": "/Game/City/Signage/M_SGN_GlowWarm",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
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
CLEAR = None

DISTRICT_ORDER = ("gardens", "oldtown", "sports", "wellness", "techpark",
                  "lakeside", "campus", "estates", "fashion", "market",
                  "music", "cinema", "resort", "north", "south", "west",
                  "northwest", "southwest", "hillside")


def log(msg):
    L.append(str(msg))
    print("[pctx] " + str(msg))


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

    def add(self, key, mesh, mat, t, shadow=True):
        e = self.q.setdefault(key, [mesh, mat, [], shadow])
        if e[0] is not mesh and e[0] != mesh:
            raise ValueError("pctx part %s mixes meshes" % key)
        if e[1] is not mat:
            raise ValueError("pctx part %s mixes materials" % key)
        e[2].append(t)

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


def ang_diff(a, b):
    """Smallest absolute difference between angles a and b, degrees."""
    return abs((a - b + 180.0) % 360.0 - 180.0)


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
    MAT["crimson"] = make_mat("M_Pctx_Crimson", (0.52, 0.07, 0.09), rough=0.82)
    MAT["cream"] = make_mat("M_Pctx_Cream", (0.90, 0.85, 0.71), rough=0.85)
    MAT["teal"] = make_mat("M_Pctx_Teal", (0.05, 0.33, 0.36), rough=0.82)
    MAT["gold"] = make_mat("M_Pctx_Gold", (0.70, 0.46, 0.13), rough=0.45, metal=0.35, emit=0.12)
    MAT["deck_a"] = make_mat("M_Pctx_DeckA", (0.34, 0.35, 0.36), rough=0.85)
    MAT["deck_b"] = make_mat("M_Pctx_DeckB", (0.25, 0.26, 0.28), rough=0.85)
    MAT["deck_dark"] = make_mat("M_Pctx_DeckDark", (0.10, 0.10, 0.11), rough=0.9, metal=0.15)
    MAT["velvet"] = make_mat("M_Pctx_Velvet", (0.05, 0.20, 0.22), rough=0.95)
    MAT["crashmat"] = make_mat("M_Pctx_CrashMat", (0.08, 0.17, 0.42), rough=0.9)
    MAT["fireglow"] = make_mat("M_Pctx_FireGlow", (1.00, 0.42, 0.10), rough=0.7, emit=2.5)
    bump("materials_made", 10)
    log("materials: %d reused from main, 10 made in %s" % (CNT.get("materials_reused", 0), GAME))


# ------------------------------------------------------------------ shared furniture
def bench(f, lx, ly, dyaw):
    """A modern bench facing dyaw (0 = +lx), on the real ParkX meshes (the out_park /
    par_carousels recipe): chamfered composite seat/back slats (180 cm long, mesh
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
    """A stone planter with soil, one palm and two shrubs (the par_carousels recipe)."""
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


def lamp_post(f, lx, ly, top=360.0):
    """A slim dark lamp post with a warm globe under a cap (empire of the midway)."""
    f.cylv("lamp_base", "darkmetal", lx, ly, 0.0, 14.0, 17.0)
    f.cylv("lamp_post", "black", lx, ly, 14.0, top - 54.0, 6.0)
    f.cylv("lamp_collar", "darkmetal", lx, ly, top - 62.0, top - 50.0, 9.0)
    f.ell("lamp_globe", "bulb", lx, ly, top - 38.0, 17.0, 17.0, 19.0, shadow=False)
    f.cylv("lamp_cap", "darkmetal", lx, ly, top - 20.0, top - 14.0, 23.0)
    f.cone("lamp_finial", "darkmetal", lx, ly, top - 2.0, 13.0, 24.0)
    bump("lamps")


def bollard(f, lx, ly):
    """A slim dark path bollard with a warm glowing band under its cap."""
    f.cylv("bollard_body", "darkmetal", lx, ly, 0.0, 64.0, 8.0)
    f.cylv("bollard_band", "glowwarm", lx, ly, 64.0, 71.0, 7.4)
    f.cylv("bollard_cap", "darkmetal", lx, ly, 71.0, 76.0, 9.0)
    bump("bollards")


def festoon(f, p0, p1, sag=90.0):
    """A sagging festoon wire between local points p0 and p1 with three bulbs."""
    ctrl = ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0 - sag)
    f.seg("festoon_wire", "black", p0, ctrl, 2.0, shadow=False)
    f.seg("festoon_wire", "black", ctrl, p1, 2.0, shadow=False)
    for t in (0.25, 0.5, 0.75):
        u = 1.0 - t
        px = u * u * p0[0] + 2.0 * u * t * ctrl[0] + t * t * p1[0]
        py = u * u * p0[1] + 2.0 * u * t * ctrl[1] + t * t * p1[1]
        pz = u * u * p0[2] + 2.0 * u * t * ctrl[2] + t * t * p1[2]
        f.ell("festoon_bulb", "bulb", px, py, pz - 10.0, 9.0, 9.0, 11.0, shadow=False)
    bump("festoons")


def queue_rope(f, posts):
    """Sagging rope segments between consecutive (lx, ly) queue posts."""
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


# ------------------------------------------------------------------ the big tops
def build_big_top(parent, cx, cy, radius, wall_h, roof_h, col_a, col_b, entrance_deg, name, panel_w, rig, tag):
    """One striped big-top tent in its own subframe at (cx, cy) on the pad.

    Alternating wall panels and pitched canvas roof sectors in col_a/col_b,
    a valance ring and rim bulbs, guy ropes to stakes, an entrance gap with
    posts, lintel and open flaps, and (rig=True) the interior aerial rig:
    king pole, rigging ring, trapezes, silks, ladder and crash mat."""
    cf = parent.sub(cx, cy)
    apex_z = wall_h + roof_h
    # Floor disc and centre rug (tops never coplanar: floor 10, rug 16).
    cf.cylv("tent_floor", "deck_dark", 0.0, 0.0, 0.0, 10.0, radius - 30.0)
    cf.cylv("tent_rug", col_a, 0.0, 0.0, 10.0, 17.0, radius * 0.42)
    # Wall panels: 36 tangential boards, skipping the entrance gap.
    n_wall = 36
    chord = 2.0 * math.pi * radius / n_wall + 10.0
    for k in range(n_wall):
        a_deg = k * 10.0 + 5.0
        if ang_diff(a_deg, entrance_deg) < 16.0:
            continue
        a = math.radians(a_deg)
        mk = col_a if k % 2 == 0 else col_b
        cf.boxc("tent_wall_" + mk, mk, radius * math.cos(a), radius * math.sin(a),
                wall_h / 2.0 + 8.0, 12.0, chord, wall_h, dyaw=a_deg)
        bump("tent_wall_panels")
    # Trim rings: steel at the wall top all round, dark at the foot (skipped
    # across the entrance threshold).
    for k in range(n_wall):
        a0 = math.radians(k * 10.0)
        a1 = math.radians(k * 10.0 + 10.0)
        p0 = ((radius + 8.0) * math.cos(a0), (radius + 8.0) * math.sin(a0))
        p1 = ((radius + 8.0) * math.cos(a1), (radius + 8.0) * math.sin(a1))
        cf.seg("tent_trim_top", "steel", (p0[0], p0[1], wall_h + 10.0), (p1[0], p1[1], wall_h + 10.0), 5.0)
        if ang_diff(k * 10.0 + 5.0, entrance_deg) >= 10.0:
            cf.seg("tent_trim_low", "darkmetal", (p0[0], p0[1], 18.0), (p1[0], p1[1], 18.0), 4.0)
    # Entrance: two posts, a lintel, and two canvas flaps tied open.
    ea = math.radians(entrance_deg)
    ex, ey = math.cos(ea), math.sin(ea)
    for sg in (-1.0, 1.0):
        pa = math.radians(entrance_deg + sg * 16.0)
        px, py = radius * math.cos(pa), radius * math.sin(pa)
        cf.cylv("tent_doorpost", "gold", px, py, 0.0, wall_h + 70.0, 9.0)
        fa = math.radians(entrance_deg + sg * 34.0)
        fx, fy = (radius + 150.0) * math.cos(fa), (radius + 150.0) * math.sin(fa)
        mk = col_a if sg < 0 else col_b
        cf.boxc("tent_flap_" + mk, mk, fx, fy, wall_h / 2.0 + 10.0, 10.0, 330.0, wall_h - 20.0,
                dyaw=entrance_deg + sg * 58.0)
    p_a = (radius * math.cos(math.radians(entrance_deg - 16.0)),
           radius * math.sin(math.radians(entrance_deg - 16.0)), wall_h + 62.0)
    p_b = (radius * math.cos(math.radians(entrance_deg + 16.0)),
           radius * math.sin(math.radians(entrance_deg + 16.0)), wall_h + 62.0)
    cf.seg("tent_lintel", "steel", p_a, p_b, 7.0)
    # Name sign hung across the entrance posts at the top of the opening
    # (bottom edge wall_h - 87, well over head height), readable both sides,
    # with hanger rods up to the post tops.
    sign_cx, sign_cy = (radius + 26.0) * ex, (radius + 26.0) * ey
    sign_z = wall_h - 35.0
    cf.boxc("tent_sign", "black", sign_cx, sign_cy, sign_z,
            22.0, panel_w, 104.0, dyaw=entrance_deg)
    cf.boxc("tent_sign_trim", "gold", sign_cx, sign_cy, sign_z + 57.0,
            26.0, panel_w, 10.0, dyaw=entrance_deg)
    tx_, ty_ = -ey, ex
    for sg in (-1.0, 1.0):
        pa = math.radians(entrance_deg + sg * 16.0)
        post_top = (radius * math.cos(pa), radius * math.sin(pa), wall_h + 62.0)
        corner = (sign_cx + sg * (panel_w / 2.0 - 30.0) * tx_, sign_cy + sg * (panel_w / 2.0 - 30.0) * ty_,
                  sign_z + 52.0)
        cf.seg("tent_sign_hanger", "steel", post_top, corner, 4.0)
    add_text(cf, "tent_%s_out" % tag, name, (radius + 42.0) * ex, (radius + 42.0) * ey,
             sign_z, entrance_deg, 40.0)
    add_text(cf, "tent_%s_in" % tag, name, (radius + 10.0) * ex, (radius + 10.0) * ey,
             sign_z, entrance_deg + 180.0, 40.0)
    # Striped conical roof: 24 pitched canvas sectors from rim to apex, a
    # valance ring and rim bulbs under the rim.
    rim_r = radius + 130.0
    rim_z = wall_h - 6.0
    n_roof = 24
    horiz = rim_r - 36.0
    dz = apex_z - rim_z
    slope_len = math.hypot(horiz, dz) + 50.0
    pitch = math.degrees(math.atan2(dz, horiz))
    mid_r = (rim_r + 36.0) / 2.0
    mid_z = (rim_z + apex_z) / 2.0
    sec_w = 2.0 * math.pi * rim_r / n_roof * 0.94
    for k in range(n_roof):
        a_deg = k * 15.0
        a = math.radians(a_deg)
        mk = col_a if k % 2 == 0 else col_b
        cf.boxc("tent_roof_" + mk, mk, mid_r * math.cos(a), mid_r * math.sin(a), mid_z,
                slope_len, sec_w, 10.0, dyaw=a_deg + 180.0, pitch=pitch)
        bump("tent_roof_sectors")
    val_w = 2.0 * math.pi * rim_r / n_roof - 24.0
    for k in range(n_roof):
        a_deg = k * 15.0
        a = math.radians(a_deg)
        mk = col_b if k % 2 == 0 else col_a
        cf.boxc("tent_valance_" + mk, mk, (rim_r - 2.0) * math.cos(a), (rim_r - 2.0) * math.sin(a),
                rim_z - 32.0, 8.0, val_w, 52.0, dyaw=a_deg)
        cf.ell("tent_rim_bulb", "bulb", (rim_r + 14.0) * math.cos(a), (rim_r + 14.0) * math.sin(a),
               rim_z - 14.0, 9.0, 9.0, 11.0, shadow=False)
    # Finial: post, gold ball and cap cone over the apex.
    cf.cylv("tent_finial_post", "steel", 0.0, 0.0, apex_z - 30.0, apex_z + 120.0, 10.0)
    cf.ell("tent_finial", "gold", 0.0, 0.0, apex_z + 138.0, 24.0, 24.0, 28.0)
    cf.cone("tent_finial_cap", "gold", 0.0, 0.0, apex_z + 185.0, 30.0, 80.0)
    # Guy ropes: from rim points down-out to ground stakes (skipped near the door).
    for k in range(8):
        a_deg = k * 45.0 + 10.0
        if ang_diff(a_deg, entrance_deg) < 24.0:
            continue
        a = math.radians(a_deg)
        rim_pt = ((rim_r - 20.0) * math.cos(a), (rim_r - 20.0) * math.sin(a), rim_z - 8.0)
        stk = ((radius + 330.0) * math.cos(a), (radius + 330.0) * math.sin(a))
        cf.seg("tent_guy", "darkmetal", rim_pt, (stk[0], stk[1], 40.0), 3.0)
        cf.cylv("tent_stake", "steel", stk[0], stk[1], 0.0, 48.0, 7.0)
        bump("tent_guys")
    # King pole and (for the rig tent) the interior aerial rig.
    cf.cylv("tent_kingpole", "steel", 0.0, 0.0, 10.0, apex_z - 40.0, 15.0)
    if rig:
        ring_r = min(650.0, radius * 0.42)
        ring_z = wall_h + 150.0
        bar_z = wall_h - 140.0
        # Rigging ring: steel polygon at ring_z, hung from the king pole head.
        for k in range(16):
            a0 = math.radians(k * 22.5)
            a1 = math.radians((k + 1) * 22.5)
            cf.seg("rig_ring", "steel",
                   (ring_r * math.cos(a0), ring_r * math.sin(a0), ring_z),
                   (ring_r * math.cos(a1), ring_r * math.sin(a1), ring_z), 5.0)
        for k in range(4):
            a_deg = k * 90.0 + 45.0
            a = math.radians(a_deg)
            ax, ay = ring_r * math.cos(a), ring_r * math.sin(a)
            cf.seg("rig_hanger", "steel", (ax, ay, ring_z), (ax * 0.25, ay * 0.25, apex_z - 60.0), 4.0)
            # Trapezes: two ropes down to a tangent bar.
            tx, ty = -math.sin(a), math.cos(a)
            e0 = (ax - tx * 160.0, ay - ty * 160.0, bar_z)
            e1 = (ax + tx * 160.0, ay + ty * 160.0, bar_z)
            cf.seg("rig_rope", "steel", (ax, ay, ring_z), e0, 3.0)
            cf.seg("rig_rope", "steel", (ax, ay, ring_z), e1, 3.0)
            cf.seg("rig_bar", "steel", e0, e1, 6.0)
            bump("trapezes")
        # Two silks hanging from opposite ring points, knotted at the foot.
        for (a_deg, mk) in ((0.0, "crimson"), (180.0, "teal")):
            a = math.radians(a_deg)
            sx, sy = ring_r * math.cos(a), ring_r * math.sin(a)
            cf.cylv("rig_silk_" + mk, mk, sx, sy, 180.0, ring_z, 9.0)
            cf.ell("rig_silk_knot", mk, sx, sy, 172.0, 16.0, 16.0, 20.0)
            bump("silks")
        # Crash mat with a velvet top pad under the ring (base on the tent floor).
        cf.boxc("rig_crashmat", "crashmat", 0.0, 0.0, 38.0, ring_r * 1.7, ring_r * 1.7, 56.0, dyaw=20.0)
        cf.boxc("rig_crashpad", "velvet", 0.0, 0.0, 73.0, ring_r * 1.5, ring_r * 1.5, 14.0, dyaw=20.0)
        # Ladder up the king pole on the entrance-left side.
        la = math.radians(entrance_deg + 140.0)
        lx_, ly_ = math.cos(la), math.sin(la)
        tx, ty = -ly_, lx_
        for sg in (-1.0, 1.0):
            cf.seg("rig_ladder_rail", "steel",
                   (120.0 * lx_ + sg * 35.0 * tx, 120.0 * ly_ + sg * 35.0 * ty, 12.0),
                   (55.0 * lx_ + sg * 35.0 * tx, 55.0 * ly_ + sg * 35.0 * ty, ring_z), 4.0)
        for i in range(7):
            t = (i + 1) / 8.0
            rr = 120.0 + (55.0 - 120.0) * t
            rz = 12.0 + (ring_z - 12.0) * t
            cf.boxc("rig_rung", "steel", rr * lx_, rr * ly_, rz, 8.0, 78.0, 6.0, dyaw=math.degrees(la))
        bump("rigs")
    bump("big_tops")
    log("big top %s: centre (%.0f, %.0f), r %.0f, wall %.0f, apex %.0f, stripes %s/%s, "
        "entrance %.0f deg, rig %s" % (tag, cx, cy, radius, wall_h, apex_z, col_a, col_b, entrance_deg, rig))


# ------------------------------------------------------------------ midway stalls
def build_stall(parent, lx, ly, yaw_deg, col_key, name, tag):
    """One prize-game stall in its own subframe: front faces local +lx.
    Solid body on a plinth, stone counter, prize shelf with prizes in front
    of a dark glass front, striped pitched awning on posts, lit name sign."""
    sf = parent.sub(lx, ly, yaw=yaw_deg)
    sf.boxr("stall_plinth", "darkmetal", -185.0, 185.0, -285.0, 285.0, 0.0, 18.0)
    sf.boxr("stall_body", "cream", -170.0, 150.0, -270.0, 270.0, 0.0, 235.0)
    sf.boxr("stall_counter", "stone", 150.0, 218.0, -270.0, 270.0, 88.0, 104.0)
    sf.boxr("stall_front", "black", 148.0, 158.0, -230.0, 230.0, 108.0, 198.0)
    sf.boxr("stall_glass", "glass", 158.0, 166.0, -230.0, 230.0, 108.0, 198.0)
    sf.boxr("stall_shelf", "gold", 160.0, 196.0, -240.0, 240.0, 140.0, 148.0)
    prize_mats = ("crimson", "teal", "gold", "cream")
    for i, py in enumerate((-150.0, -50.0, 50.0, 150.0)):
        mk = prize_mats[(i + len(name)) % 4]
        sf.ell("stall_prize_" + mk, mk, 178.0, py, 166.0, 15.0, 28.0, 18.0)
    for side in (-1.0, 1.0):
        sf.cylv("stall_post", "steel", 185.0, side * 258.0, 0.0, 258.0, 7.0)
        sf.seg("stall_strut", "steel", (185.0, side * 258.0, 252.0), (392.0, side * 258.0, 208.0), 4.0)
    # Striped awning: three pitched panels, front (+lx) edge low.
    panel_mats = (col_key, "cream", col_key)
    for j, yc in enumerate((-182.0, 0.0, 182.0)):
        mk = panel_mats[j]
        sf.boxc("stall_awning_" + mk, mk, 175.0, yc, 258.0, 430.0, 184.0, 8.0, pitch=-14.0)
    sf.boxr("stall_valance_" + col_key, col_key, 384.0, 394.0, -272.0, 272.0, 164.0, 206.0)
    sf.boxr("stall_sign", "black", 205.0, 218.0, -188.0, 188.0, 206.0, 252.0)
    sf.boxr("stall_sign_trim", "gold", 202.0, 220.0, -188.0, 188.0, 252.0, 260.0, shadow=False)
    add_text(sf, "stall_%s" % tag, name, 226.0, 0.0, 229.0, 0.0, 26.0)
    bump("stalls")
    log("stall %s: %s at (%.0f, %.0f) yaw %.0f" % (tag, name, lx, ly, yaw_deg))


# ------------------------------------------------------------------ ticket booth
def build_ticket_booth(parent, lx, ly, yaw_deg):
    """A ticket booth in its own subframe: front faces local +lx. White body,
    glass front, stone counter with bottles, lit TICKETS sign, back door."""
    bf = parent.sub(lx, ly, yaw=yaw_deg)
    bf.boxr("booth_plinth", "darkmetal", -165.0, 165.0, -165.0, 165.0, 0.0, 14.0)
    bf.boxr("booth_body", "white", -130.0, 130.0, -160.0, 160.0, 0.0, 262.0)
    bf.boxr("booth_cap", "white", -172.0, 172.0, -172.0, 172.0, 262.0, 275.0)
    bf.boxr("booth_cap_led", "glowwarm", 150.0, 172.0, -162.0, 162.0, 254.0, 262.0, shadow=False)
    bf.boxr("booth_glass", "glass", 126.0, 134.0, -120.0, 120.0, 102.0, 222.0)
    bf.boxr("booth_counter", "stone", 110.0, 155.0, -140.0, 140.0, 90.0, 103.0)
    for by in (-80.0, 0.0, 80.0):
        bf.cylv("booth_bottle", "glass", 131.0, by, 103.0, 131.0, 6.0)
        bf.cylv("booth_bottle", "glass", 131.0, by, 131.0, 140.0, 2.3)
    bf.boxr("booth_door", "darkmetal", -134.0, -126.0, -45.0, 45.0, 12.0, 212.0)
    bf.boxc("booth_door_handle", "steel", -138.0, 28.0, 105.0, 6.0, 6.0, 6.0)
    bf.boxr("booth_sign", "black", 132.0, 143.0, -150.0, 150.0, 232.0, 268.0)
    bf.boxr("booth_sign_led", "glowwarm", 139.0, 145.0, -140.0, 140.0, 226.0, 232.0, shadow=False)
    add_text(bf, "booth_tickets", "TICKETS", 150.0, 0.0, 250.0, 0.0, 30.0)
    bump("ticket_booths")
    log("ticket booth at (%.0f, %.0f) yaw %.0f: body, glass front, counter, lit TICKETS sign"
        % (lx, ly, yaw_deg))


# ------------------------------------------------------------------ outdoor aerial rig
def build_aerial_rig(parent):
    """The outdoor training rig east of centre: two A-frame masts, a crossbar
    at 7.4 m, two trapezes, two silks, a small platform and a crash mat."""
    f = parent.sub(1750.0, -120.0)
    apex_z = 740.0
    for mx in (-650.0, 650.0):
        for sg in (-1.0, 1.0):
            f.seg("aerial_leg", "steel", (mx, sg * 430.0, 10.0), (mx, 0.0, apex_z), 10.0)
            f.boxc("aerial_foot", "darkmetal", mx, sg * 430.0, 8.0, 95.0, 95.0, 16.0)
        # Cross brace between the legs at mid height (t = 0.45 up each leg).
        f.seg("aerial_brace", "steel", (mx, -236.0, 338.0), (mx, 236.0, 338.0), 5.0)
        # Back stay to a rear foot, so the mast reads as a tripod from the side.
        f.seg("aerial_stay", "steel", (mx, 0.0, apex_z - 40.0), (mx + (180.0 if mx < 0 else -180.0), 0.0, 10.0), 6.0)
        bump("aerial_masts")
    f.seg("aerial_bar", "steel", (-650.0, 0.0, apex_z), (650.0, 0.0, apex_z), 9.0)
    f.seg("aerial_bar_low", "steel", (-650.0, 0.0, 620.0), (650.0, 0.0, 620.0), 7.0)
    for mx in (-650.0, 650.0):
        f.seg("aerial_drop", "steel", (mx, 0.0, apex_z), (mx, 0.0, 620.0), 5.0)
    # Two trapezes on the crossbar.
    for bx in (-350.0, 250.0):
        for sg in (-1.0, 1.0):
            f.seg("aerial_rope", "steel", (bx + sg * 170.0, 0.0, apex_z - 4.0), (bx + sg * 170.0, 0.0, 365.0), 3.0)
        f.seg("aerial_trapeze", "steel", (bx - 170.0, 0.0, 365.0), (bx + 170.0, 0.0, 365.0), 6.0)
        bump("aerial_trapes")
    # Two silks on the lower bar.
    for (sx, mk) in ((-80.0, "teal"), (520.0, "crimson")):
        f.cylv("aerial_silk_" + mk, mk, sx, 0.0, 185.0, 620.0, 9.0)
        f.ell("aerial_silk_knot", mk, sx, 0.0, 178.0, 16.0, 16.0, 20.0)
        bump("aerial_silks")
    # Platform cantilevered east of the east mast, with diagonal braces and a ladder.
    f.boxc("aerial_platform", "darkmetal", 800.0, 0.0, 520.0, 260.0, 340.0, 14.0)
    f.seg("aerial_plat_brace", "steel", (650.0, 0.0, apex_z), (905.0, -140.0, 522.0), 5.0)
    f.seg("aerial_plat_brace", "steel", (650.0, 0.0, apex_z), (905.0, 140.0, 522.0), 5.0)
    for sg in (-1.0, 1.0):
        f.seg("aerial_ladder_rail", "steel", (905.0, sg * 120.0, 520.0), (1060.0, sg * 120.0, 10.0), 4.0)
    for i in range(6):
        t = (i + 1) / 7.0
        f.boxc("aerial_rung", "steel", 905.0 + 155.0 * t, 0.0, 520.0 - 510.0 * t, 60.0, 248.0, 6.0, pitch=-73.0)
    # Crash mat below the rig, with a hoop lying on it.
    f.boxc("aerial_mat", "crashmat", 0.0, 0.0, 26.0, 1750.0, 760.0, 52.0)
    f.boxc("aerial_matpad", "velvet", 0.0, 0.0, 58.0, 1600.0, 640.0, 12.0)
    for k in range(12):
        a0 = math.radians(k * 30.0)
        a1 = math.radians((k + 1) * 30.0)
        f.seg("aerial_hoop", "steel", (-450.0 + 130.0 * math.cos(a0), 300.0 + 130.0 * math.sin(a0), 69.0),
              (-450.0 + 130.0 * math.cos(a1), 300.0 + 130.0 * math.sin(a1), 69.0), 5.0)
    bump("aerial_rigs")
    log("outdoor aerial rig at (1750, -120): 2 A-frame masts, crossbar %.0f, 2 trapezes, 2 silks, mat"
        % apex_z)


# ------------------------------------------------------------------ cocktail lounge
def sofa(parent, lx, ly, yaw_deg):
    """A three-seat velvet sofa in its own subframe: front faces local +lx."""
    sf = parent.sub(lx, ly, yaw=yaw_deg)
    sf.boxr("sofa_base", "velvet", -45.0, 55.0, -112.0, 112.0, 18.0, 58.0)
    sf.boxr("sofa_cushion_gold", "gold", -35.0, 50.0, -100.0, -8.0, 58.0, 73.0)
    sf.boxr("sofa_cushion_velvet", "velvet", -35.0, 50.0, 8.0, 100.0, 58.0, 73.0)
    sf.boxr("sofa_back", "velvet", -62.0, -35.0, -112.0, 112.0, 58.0, 120.0)
    sf.boxr("sofa_backcushion", "gold", -38.0, -16.0, -100.0, 100.0, 72.0, 112.0)
    for (ay0, ay1) in ((-118.0, -100.0), (100.0, 118.0)):
        sf.boxr("sofa_arm", "velvet", -45.0, 55.0, ay0, ay1, 58.0, 94.0)
    bump("sofas")


def high_table(parent, lx, ly):
    """A cocktail high table: dark top disc on a steel post with a round foot."""
    parent.cylv("htable_foot", "darkmetal", lx, ly, 0.0, 10.0, 30.0)
    parent.cylv("htable_post", "steel", lx, ly, 10.0, 104.0, 6.0)
    parent.cylv("htable_top", "darkmetal", lx, ly, 104.0, 112.0, 46.0)
    for (ox, oy) in ((85.0, 0.0), (-85.0, 0.0), (0.0, 85.0)):
        parent.cylv("stool_seat", "gold", lx + ox, ly + oy, 62.0, 74.0, 23.0)
        parent.cylv("stool_leg", "steel", lx + ox, ly + oy, 0.0, 62.0, 5.0)
        parent.cylv("stool_foot", "darkmetal", lx + ox, ly + oy, 0.0, 8.0, 18.0)
    bump("high_tables")


def build_lounge(parent):
    """The cocktail lounge on its plank deck at the south-east corner:
    back bar with bottle shelves under a striped canopy, a hanging lit sign,
    sofas round a fire pit, high tables, planters and festoon lights."""
    f = parent
    # Deck: dark substrate, alternating grey planks across the width.
    f.boxr("lounge_deck_base", "deck_dark", 450.0, 3150.0, -3150.0, -2150.0, 0.0, 14.0, shadow=False)
    yy = -3150.0
    i = 0
    while yy < -2160.0:
        mk = "deck_a" if i % 2 == 0 else "deck_b"
        f.boxr("lounge_plank_" + mk, mk, 462.0, 3140.0, yy + 1.0, min(-2150.0, yy + 28.0), 14.0, 19.0, shadow=False)
        yy += 30.0
        i += 1
        bump("lounge_planks")
    # Warm light line along the deck's north (midway) edge.
    f.boxr("lounge_edge_led", "glowwarm", 450.0, 3150.0, -2164.0, -2150.0, 14.0, 21.0, shadow=False)
    # Back bar along the south edge.
    f.boxr("bar_body", "darkmetal", 750.0, 2850.0, -3060.0, -2820.0, 19.0, 125.0)
    f.boxr("bar_top", "stone", 730.0, 2870.0, -3080.0, -2800.0, 125.0, 138.0)
    f.boxr("bar_front_led", "gold", 750.0, 2850.0, -2820.0, -2811.0, 110.0, 120.0, shadow=False)
    for bx in (850.0, 1700.0, 2550.0):
        f.cylv("bar_post", "steel", bx, -3100.0, 19.0, 302.0, 7.0)
    f.boxr("bar_shelf_low", "gold", 780.0, 2820.0, -3128.0, -3092.0, 188.0, 197.0)
    f.boxr("bar_shelf_high", "steel", 780.0, 2820.0, -3128.0, -3092.0, 260.0, 269.0)
    bx = 900.0
    n = 0
    while bx <= 2760.0:
        for (bz0, _bz1) in ((197.0, 231.0), (269.0, 303.0)):
            f.cylv("bar_bottle", "glass", bx, -3110.0, bz0, bz0 + 34.0, 7.0)
            f.cylv("bar_bottle_neck", "glass", bx, -3110.0, bz0 + 34.0, bz0 + 48.0, 3.0)
        bx += 170.0
        n += 1
    bump("bar_bottles", n * 2)
    # Striped canopy over the bar: six pitched panels, front (north) edge low.
    for j in range(6):
        cxp = 950.0 + j * 360.0
        mk = "crimson" if j % 2 == 0 else "cream"
        f.boxc("lounge_canopy_" + mk, mk, cxp, -2900.0, 352.0, 560.0, 345.0, 8.0, dyaw=-90.0, pitch=-14.0)
    for (px, py) in ((780.0, -2650.0), (2820.0, -2650.0)):
        f.cylv("canopy_post", "steel", px, py, 19.0, 288.0, 8.0)
    # Hanging sign under the canopy front edge, facing the midway (north).
    f.boxr("lounge_sign", "black", 1150.0, 2450.0, -2652.0, -2632.0, 212.0, 278.0)
    f.boxr("lounge_sign_trim", "gold", 1150.0, 2450.0, -2652.0, -2632.0, 278.0, 287.0, shadow=False)
    for hx in (1250.0, 2350.0):
        f.cylv("lounge_sign_hanger", "steel", hx, -2642.0, 287.0, 292.0, 4.0)
    add_text(f, "lounge_sign", LOUNGE_NAME, 1800.0, -2624.0, 245.0, 90.0, 46.0)
    # Seating: three sofas round the fire pit, high tables by the bar.
    sofa(f, 850.0, -2520.0, 0.0)
    sofa(f, 2750.0, -2520.0, 180.0)
    sofa(f, 1800.0, -2280.0, -90.0)
    for (tx, ty) in ((650.0, -2750.0), (2950.0, -2750.0), (1100.0, -2250.0), (2500.0, -2250.0)):
        high_table(f, tx, ty)
    # Fire pit at the centre of the seating: stone ring, glow coals, crossed logs.
    f.cylv("fire_base", "darkmetal", 1800.0, -2520.0, 19.0, 64.0, 72.0)
    f.cylv("fire_rim", "steel", 1800.0, -2520.0, 64.0, 76.0, 79.0)
    f.ell("fire_glow", "fireglow", 1800.0, -2520.0, 80.0, 46.0, 46.0, 20.0, shadow=False)
    for ang in (20.0, 80.0, 140.0):
        a = math.radians(ang)
        f.seg("fire_log", "black", (1800.0 - 52.0 * math.cos(a), -2520.0 - 52.0 * math.sin(a), 76.0),
              (1800.0 + 52.0 * math.cos(a), -2520.0 + 52.0 * math.sin(a), 76.0), 7.0)
    for k in range(8):
        a = math.radians(k * 45.0 + 10.0)
        f.ell("fire_stone", "stone", 1800.0 + 105.0 * math.cos(a), -2520.0 + 105.0 * math.sin(a), 34.0,
              20.0, 16.0, 14.0)
    # Planters at the deck's west corners and festoon strings over the deck.
    planter(f, 580.0, -2900.0)
    planter(f, 3020.0, -2900.0)
    lamp_post(f, 550.0, -2250.0, top=310.0)
    lamp_post(f, 3050.0, -2250.0, top=310.0)
    festoon(f, (550.0, -2250.0, 292.0), (3050.0, -2250.0, 292.0), sag=110.0)
    festoon(f, (550.0, -2250.0, 292.0), (782.0, -2650.0, 272.0), sag=70.0)
    festoon(f, (3050.0, -2250.0, 292.0), (2818.0, -2650.0, 272.0), sag=70.0)
    add_light(f, "lounge_main", 1800.0, -2600.0, 300.0, 70.0, 1300.0)
    add_light(f, "lounge_bar", 1800.0, -2920.0, 250.0, 50.0, 950.0, color=(255, 190, 130))
    bump("lounges")
    log("cocktail lounge: deck 450..3150 x -3150..-2150, bar, canopy, sign %s, sofas, fire pit" % LOUNGE_NAME)


# ------------------------------------------------------------------ entry arch
def build_entry_arch(parent):
    """The entry arch over the south path: two white posts, a dark beam with
    gold trim and bulbs, STARLIGHT CIRCUS readable from both faces."""
    f = parent
    for px in (-1750.0, -1050.0):
        f.cylv("arch_base", "darkmetal", px, -3050.0, 0.0, 16.0, 26.0)
        f.cylv("arch_post", "white", px, -3050.0, 0.0, 400.0, 14.0)
        f.ell("arch_cap", "gold", px, -3050.0, 414.0, 20.0, 20.0, 20.0)
    f.boxr("arch_beam", "black", -1840.0, -960.0, -3088.0, -3012.0, 400.0, 472.0)
    f.boxr("arch_trim", "gold", -1840.0, -960.0, -3088.0, -3012.0, 472.0, 484.0, shadow=False)
    f.boxr("arch_led", "glowwarm", -1820.0, -980.0, -3096.0, -3088.0, 410.0, 420.0, shadow=False)
    f.boxr("arch_led", "glowwarm", -1820.0, -980.0, -3012.0, -3004.0, 410.0, 420.0, shadow=False)
    bx = -1780.0
    while bx <= -1020.0:
        f.ell("arch_bulb", "bulb", bx, -3102.0, 438.0, 10.0, 10.0, 12.0, shadow=False)
        f.ell("arch_bulb", "bulb", bx, -2998.0, 438.0, 10.0, 10.0, 12.0, shadow=False)
        bx += 130.0
    add_text(f, "arch_south", CIRCUS_NAME, -1400.0, -3106.0, 438.0, 270.0, 46.0)
    add_text(f, "arch_north", CIRCUS_NAME, -1400.0, -2994.0, 438.0, 90.0, 46.0)
    bump("entry_arches")
    log("entry arch at (-1400, -3050): posts, beam, bulbs, %s on both faces" % CIRCUS_NAME)


# ------------------------------------------------------------------ the whole ground
def build_site(bt, site):
    (_dist, name, cx, cy, glo, ghi, pad_top) = site
    pf = Frame(bt, cx, cy, pad_top, 0.0)
    bottom_local = (glo - 100.0) - pad_top
    # Grass apron under the pad, then the stone pad slab on the lowest ground.
    pf.boxr("site_grass", "grass", -3450.0, 3450.0, -3450.0, 3450.0, bottom_local, -4.0, shadow=False)
    pf.boxr("site_pad", "stone", -PAD_HALF, PAD_HALF, -PAD_HALF, PAD_HALF, bottom_local + 20.0, 0.0, shadow=False)
    # Kerb ring on the pad edge, with a gap at the south entry path.
    pf.boxr("site_kerb", "deck_b", -PAD_HALF, PAD_HALF, PAD_HALF - 120.0, PAD_HALF, 0.0, 16.0)
    pf.boxr("site_kerb", "deck_b", -PAD_HALF, -1780.0, -PAD_HALF, -PAD_HALF + 120.0, 0.0, 16.0)
    pf.boxr("site_kerb", "deck_b", -1020.0, PAD_HALF, -PAD_HALF, -PAD_HALF + 120.0, 0.0, 16.0)
    for side in (-1.0, 1.0):
        if side < 0:
            pf.boxr("site_kerb", "deck_b", -PAD_HALF, -PAD_HALF + 120.0, -PAD_HALF + 120.0, PAD_HALF - 120.0, 0.0, 16.0)
        else:
            pf.boxr("site_kerb", "deck_b", PAD_HALF - 120.0, PAD_HALF, -PAD_HALF + 120.0, PAD_HALF - 120.0, 0.0, 16.0)
    # Entry path from the arch (south edge) to the midway, alternating pavers.
    pf.boxr("path_base", "deck_dark", -1780.0, -1020.0, -3200.0, -2100.0, 0.0, 8.0, shadow=False)
    yy = -3200.0
    i = 0
    while yy < -2110.0:
        mk = "deck_a" if i % 2 == 0 else "deck_b"
        pf.boxr("path_strip_" + mk, mk, -1750.0, -1050.0, yy + 6.0, min(-2100.0, yy + 134.0), 8.0, 13.0, shadow=False)
        yy += 140.0
        i += 1
        bump("path_pavers")
    for by in (-3000.0, -2350.0):
        bollard(pf, -1860.0, by)
        bollard(pf, -940.0, by)
    # Stone aprons under the tents (tops 8 cm, tent floors stand at 10 cm over them).
    pf.cylv("tent_apron_main", "stone", MAIN_C[0], MAIN_C[1], 0.0, 8.0, MAIN_R + 260.0)
    pf.cylv("tent_apron_small", "stone", SMALL_C[0], SMALL_C[1], 0.0, 8.0, SMALL_R + 240.0)
    # The two big tops and the outdoor rig.
    build_big_top(pf, MAIN_C[0], MAIN_C[1], MAIN_R, MAIN_WALL, MAIN_ROOF, "crimson", "cream",
                  270.0, MAIN_NAME, 980.0, True, "main")
    build_big_top(pf, SMALL_C[0], SMALL_C[1], SMALL_R, SMALL_WALL, SMALL_ROOF, "teal", "cream",
                  225.0, SMALL_NAME, 640.0, True, "small")
    build_aerial_rig(pf)
    # Midway spine: dark base, transverse pavers, kerb edges.
    pf.boxr("midway_base", "deck_a", -PAD_HALF, PAD_HALF, -2100.0, -600.0, 0.0, 10.0, shadow=False)
    xx = -3150.0
    i = 0
    while xx < 3160.0:
        pf.boxr("midway_strip", "deck_b", xx, xx + 132.0, -2090.0, -610.0, 10.0, 15.0, shadow=False)
        xx += 150.0
        i += 1
        bump("midway_pavers")
    pf.boxr("midway_kerb", "deck_b", -PAD_HALF, PAD_HALF, -630.0, -600.0, 0.0, 18.0)
    pf.boxr("midway_kerb", "deck_b", -PAD_HALF, PAD_HALF, -2100.0, -2070.0, 0.0, 18.0)
    # Prize stalls: north row facing south into the midway (gap at the main
    # tent entrance path), south row facing north.
    north_stalls = ((-2600.0, "crimson", "RING TOSS"), (-600.0, "teal", "TIN STAR SHOOT"),
                    (600.0, "gold", "BALLOON DARTS"), (2400.0, "crimson", "PRIZE HOOKS"))
    for j, (sx, mk, nm) in enumerate(north_stalls):
        build_stall(pf, sx, -780.0, -90.0, mk, nm, "n%d" % j)
    south_stalls = ((-2400.0, "gold", "CANDY TWIST"), (-200.0, "crimson", "MILK BOTTLES"),
                    (1900.0, "teal", "SODA FOUNTAIN"))
    for j, (sx, mk, nm) in enumerate(south_stalls):
        build_stall(pf, sx, -1880.0, 90.0, mk, nm, "s%d" % j)
    # Midway lamps and festoon strings along both edges.
    north_lamps = (-3000.0, -1400.0, 300.0, 2300.0)
    south_lamps = (-1400.0, 400.0, 2800.0)
    for lx in north_lamps:
        lamp_post(pf, lx, -680.0)
    for lx in south_lamps:
        lamp_post(pf, lx, -2020.0)
    for i in range(len(north_lamps) - 1):
        festoon(pf, (north_lamps[i], -680.0, 342.0), (north_lamps[i + 1], -680.0, 342.0))
    for i in range(len(south_lamps) - 1):
        festoon(pf, (south_lamps[i], -2020.0, 342.0), (south_lamps[i + 1], -2020.0, 342.0))
    festoon(pf, (-1400.0, -680.0, 342.0), (-1400.0, -2020.0, 342.0), sag=120.0)
    # Benches facing the midway, bins by the stalls, planters on the lawns.
    bench(pf, -100.0, -690.0, -90.0)
    bench(pf, 1200.0, -2010.0, 90.0)
    bench(pf, 200.0, -200.0, 0.0)
    bench(pf, 200.0, 300.0, 0.0)
    for (bx, by) in ((-2280.0, -1050.0), (-280.0, -1050.0), (920.0, -1050.0), (2720.0, -1050.0),
                     (-2080.0, -1620.0), (120.0, -1620.0), (2220.0, -1620.0)):
        pf.cylv("midway_bin", "darkmetal", bx, by, 0.0, 72.0, 26.0)
        pf.cylv("midway_bin_rim", "steel", bx, by, 72.0, 80.0, 28.0)
        bump("bins")
    planter(pf, -100.0, -450.0)
    planter(pf, -2900.0, 200.0)
    planter(pf, 550.0, 1350.0)
    # Ticket booth east of the entry path, rope queue from its front to the path.
    build_ticket_booth(pf, -820.0, -2750.0, 180.0)
    queue_rope(pf, [(-1010.0, -2620.0), (-1010.0, -2920.0), (-1220.0, -2920.0)])
    # Entry arch and cocktail lounge.
    build_entry_arch(pf)
    build_lounge(pf)
    # Warm shadowless lights: tents, midway ends, rig lawn, entry.
    add_light(pf, "main_tent", MAIN_C[0], MAIN_C[1], 640.0, 85.0, 1500.0)
    add_light(pf, "small_tent", SMALL_C[0], SMALL_C[1], 520.0, 65.0, 1150.0)
    add_light(pf, "midway_west", -1900.0, -1350.0, 320.0, 60.0, 1250.0)
    add_light(pf, "midway_east", 1900.0, -1350.0, 320.0, 60.0, 1250.0)
    add_light(pf, "rig_lawn", 1750.0, -120.0, 650.0, 55.0, 1200.0, color=(255, 215, 170))
    add_light(pf, "entry", -1400.0, -2800.0, 320.0, 55.0, 1000.0)
    log("circus ground built on block %s (%s district): pad top %.2f, traced ground %.1f..%.1f"
        % (name, _dist, pad_top, glo, ghi))


# ------------------------------------------------------------------ site search
def candidates_in_order():
    """Block candidates: centre first, then quadrant offsets, districts in order."""
    out = []
    offsets = ((0.0, 0.0), (900.0, 900.0), (-900.0, 900.0), (900.0, -900.0), (-900.0, -900.0))
    for dist in DISTRICT_ORDER:
        try:
            names = OP.district_blocks(dist)
        except Exception as ex:  # noqa: BLE001
            log("site search: district %s unavailable (%s); skipped" % (dist, ex))
            continue
        rects = []
        for nm in names:
            try:
                x0, x1, y0, y1 = OP.block(nm)
            except Exception:  # noqa: BLE001
                continue
            rects.append((nm, (x0 + x1) / 2.0, (y0 + y1) / 2.0))
        if not rects:
            continue
        mx = sum(r[1] for r in rects) / len(rects)
        my = sum(r[2] for r in rects) / len(rects)
        rects.sort(key=lambda r: (r[1] - mx) ** 2 + (r[2] - my) ** 2)
        for (nm, cx, cy) in rects:
            for (ox, oy) in offsets:
                out.append((dist, nm, cx + ox, cy + oy))
    return out


def check_candidate(dist, name, cx, cy):
    """(True, (glo, ghi, pad_top)) when a circus pad centred at (cx, cy) fits."""
    pts = [(cx, cy),
           (cx - 2600.0, cy - 2600.0), (cx - 2600.0, cy + 2600.0),
           (cx + 2600.0, cy - 2600.0), (cx + 2600.0, cy + 2600.0),
           (cx, cy - 3000.0), (cx, cy + 3000.0), (cx - 3000.0, cy), (cx + 3000.0, cy),
           (cx - 3000.0, cy - 3000.0), (cx - 3000.0, cy + 3000.0),
           (cx + 3000.0, cy - 3000.0), (cx + 3000.0, cy + 3000.0)]
    zs = []
    for (x, y) in pts:
        z = CLEAR.ground(x, y)
        if z is None:
            return False, "no ground traced at (%.0f, %.0f)" % (x, y)
        if z <= WZ + 100.0:
            return False, "ground at (%.0f, %.0f) is at/below bay water (z %.1f)" % (x, y, z)
        zs.append(z)
    glo, ghi = min(zs), max(zs)
    if ghi - glo > MAX_SPREAD:
        return False, "ground %.1f..%.1f varies %.0f cm over the pad (too steep for a level pad)" % (glo, ghi, ghi - glo)
    if RWK is not None:
        for (x, y) in pts:
            why = RWK.rw_keepout_why(x, y)
            if why:
                return False, "inside the River Walk keep-out (%s) at (%.0f, %.0f)" % ("+".join(why), x, y)
    if not CLEAR.is_clear(cx - PAD_HALF, cx + PAD_HALF, cy - PAD_HALF, cy + PAD_HALF,
                          glo - 120.0, ghi + TENT_TOP, margin=50.0,
                          what="block %s pad" % name):
        return False, "pad blocked (see skip line above)"
    return True, (glo, ghi, ghi + 12.0)


def find_site():
    """The first block candidate that fits a level, clear, dry circus pad, or None."""
    tried = 0
    for (dist, name, cx, cy) in candidates_in_order():
        tried += 1
        if tried > 120:
            break
        ok, info = check_candidate(dist, name, cx, cy)
        if ok:
            glo, ghi, pad_top = info
            log("site: block %s (%s district) centre (%.0f, %.0f), traced ground %.1f..%.1f, pad top %.2f"
                % (name, dist, cx, cy, glo, ghi, pad_top))
            bump("candidates_tried", tried)
            return (dist, name, cx, cy, glo, ghi, pad_top)
        bump("candidates_rejected")
        log("candidate block %s (%s) at (%.0f, %.0f): refused, %s; next" % (name, dist, cx, cy, info))
    bump("candidates_tried", tried)
    log("site: no block candidate passed every check; nothing is built")
    return None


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
    log("par_circus_tents: start (prefix %s, folder %s)" % (P, FOLDER))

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
    CLEAR = CC.Clearance(own_prefix=P, log=log)

    site = find_site()
    if site is None:
        return False
    (_dist, name, cx, cy, glo, ghi, _pad_top) = site
    CLEAR.claim(cx - PAD_HALF, cx + PAD_HALF, cy - PAD_HALF, cy + PAD_HALF, glo - 120.0, ghi + TENT_TOP)
    log("site claimed: block %s pad x %.0f..%.0f y %.0f..%.0f z %.1f..%.1f"
        % (name, cx - PAD_HALF, cx + PAD_HALF, cy - PAD_HALF, cy + PAD_HALF, glo - 120.0, ghi + TENT_TOP))

    bt = Batch()
    try:
        build_site(bt, site)
    except Exception:  # noqa: BLE001
        log("builder failed, its pieces were dropped (nothing spawned):\n" + traceback.format_exc()[-1500:])
        return False

    actors, instances = bt.flush()
    bump("ism_actors", actors)
    bump("instances", instances)
    spawn_texts()
    spawn_lights()
    log("par_circus_tents: done: big tops, aerial rigs, midway and cocktail lounge on block %s; "
        "%d ISM actors, %d instances, %d signs, %d lights, %d is_clear refusals during the site search"
        % (name, actors, instances, len(TEXTS), len(LIGHTS), CLEAR.skipped))
    log("counts: %s" % (dict(sorted(CNT.items()))))
    log("nothing hidden, nothing moved, nothing removed except pctx_* actors from the previous run")
    return True


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
    try:
        unreal.log("PCTX FAILED\n" + traceback.format_exc()[-2500:])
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
