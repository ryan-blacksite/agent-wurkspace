"""par_rodeo_boutique_cafes (job 974): Rodeo Drive boutique cafes.

SWARM.md job table, row 974, word for word:
"| 974 | `par_rodeo_boutique_cafes` | Rodeo Drive boutique cafes: luxury storefront cafes with palm-lined
patios and valet bays | `prbcx_` | `City/Paradise/RodeoBoutiqueCafes` |  | open |"

Governing text (SWARM.md paradise hangout layers, the rules of layers 739-758 and 918-958, kept word for
word where they bind):
- "own prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip
  and log where that finds nothing, invented names, no people, no real brands, no browns on furniture,
  never Ryan's tower, clear of every earlier job's pieces and every boat lane. ... Every merge gate and
  RULES.md rule holds. No final pass."
- RULES.md "City build-out rules": additions only; the only actors destroyed are this job's own prefix,
  at the start of the run; every spot checked and claimed; stay inside the job's places; scripts only;
  engine shapes and existing materials, no big files.
- Ryan's utopia rule (top of SWARM.md): "Tons of places to hang out like clubs, bars, pubs, lounges
  rooftop views ... just add that stuff in everywhere."

What it builds (label prefix prbcx_, folder City/Paradise/RodeoBoutiqueCafes; engine shapes, the
project's palm and shrub meshes and existing materials only, no new assets, nothing saved):
The Rodeo Drive streets are Uptown (district_plan theme "uptown") and Fashion Row (theme "fashion"). This
script searches those blocks, in a fixed seeded order, for a clear 25 m x 25 m site kept inside its block
line, and builds up to four boutique cafes (one per block, skipping blocks whose theme use is parking):
- a level stone pad (structural slab skirted down past the lowest ground sample, 1 m paving flags, a dark
  kerb ring) so nothing floats on a slope;
- a luxury storefront cafe hall: stone piers, a pale back wall, a full-height glass front with slim black
  mullions and brass door pulls, a deep roof slab with a lit invented-name fascia, a warm cove inside;
  inside a black-stone coffee counter with a brass foot rail, an espresso machine, a framed pastry
  display case, a back-bar shelf of cups and bottles, a boutique retail wall of bags, boxes and folded
  silk, a glass vitrine, two marble cafe tables with chairs and brass pendants;
- the palm-lined terrace in front: a pale stone deck with a dark inlay border, four bistro tables with
  chairs under cream market umbrellas, a lounge pair with a side table and floor lamp, a host stand, an
  A-frame menu, stone planters with clipped hedges and real palms in stone grates, two lantern posts
  joined by a sagging festoon span, and a lit blade sign;
- a valet bay beside it: a dark bay pad with painted bay lines, a brass-trimmed podium with a bell and a
  lit VALET panel, a canopy on slim posts with a warm soffit and a lit VALET fascia, a key cabinet, two
  brass rope posts with a navy rope, and one real Traffic-kit luxury sedan parked nose-out.
Candidates per block are tried in a fixed order (open centre first, then shifted and turned). Every
footprint passes `is_clear()` before anything is queued there and is claimed after. A spot that is
blocked, steep (ground varies over 100 cm under the pad) or has no ground is skipped and logged; if no
block fits, the run logs that and ends cleanly. Repeated parts are instanced (one InstancedStaticMesh
actor per part, mesh and material); real point lights are three per cafe and cast no shadows; bulbs,
lantern glass and glow strips are emissive materials. Materials and meshes are loaded before anything
is destroyed, so a missing asset stops the run with the old prbcx_ build intact.

Run in the live editor (PC session only, after the Uptown and Fashion Row district jobs):
    py "Scripts/par_rodeo_boutique_cafes.py"
Log: par_rodeo_boutique_cafes.txt next to this script. Safe to re-run: it destroys every prbcx_ actor
first (after the existing-material check passes) and then rebuilds the same cafes.
Model: SubQ Savant 1.4 Free
"""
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

P = "prbcx_"
FOLDER = "City/Paradise/RodeoBoutiqueCafes"
THEMES = ("uptown", "fashion")   # the Rodeo Drive streets

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
SG = "/Game/City/Signage/"
PL = "/Game/City/Plazas/"
PD = "/Game/Bay/ParkDetail/"
RB = "/Game/City/RealBuildings/"
TR = "/Game/City/Traffic/"

# Existing materials only, first choice first. A key with no loadable path stops the run before anything
# is destroyed (RULES.md checklist item 8). Every path was checked under unreal/Content on this branch.
MATS = {
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "pale": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "white": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "concrete": [PL + "M_PLZ_Concrete"],
    "pavers": [LX + "M_Lifex_PaverField"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "glass_upper": [SF + "MI_SF_GlassUpper"],
    "shelf": [SF + "MI_SF_IntDark", SF + "MI_SF_BlackStone"],
    "counter_front": [SF + "MI_SF_BlackStone"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "drum_glow": [SF + "MI_SF_DrumGlow"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire"],
    "charcoal": [SG + "M_SGN_Charcoal"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_shrub_a", PL + "M_PLZ_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_navy": [LX + "M_Lifex_UmbNavy"],
    "awning_sage": [LX + "M_Lifex_UmbSage"],
    "lantern": [RB + "M_RB_Lantern"],
    "paint": [TR + "M_Traf_Paint_nero", TR + "M_Traf_Paint_notte"],
    "car_glass": [TR + "M_Traf_Glass"],
    "tyre": [TR + "M_Traf_Tyre"],
    "rim": [TR + "M_Traf_Rim_lux"],
    "head": [TR + "M_Traf_Head"],
    "tail": [TR + "M_Traf_Tail"],
    "trim": [TR + "M_Traf_Trim"],
    "plate": [TR + "M_Traf_Plate"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"       # on main: unreal/Content/Exterior/Props/SM_ext_palm.uasset
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"     # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset

# The Traffic kit's real luxury car shells (shared with street_traffic.py and r2_traffic.py).
CAR_BODY = TR + "SM_Traf_Body_sedan"
CAR_GLASS = TR + "SM_Traf_Glass_sedan"
CAR_TRIM = TR + "SM_Traf_Trim_sedan"
CAR_TYRE = TR + "SM_Traf_Tyre_lux"
CAR_RIM = TR + "SM_Traf_Rim_lux"
CAR_SPEC = {"len": 430.0, "bw": 90.0, "ax": 130.0, "tw": 24.0, "wr": 33.0,
            "head": (213.0, 42.0, 62.0, 30.0, 8.0), "tail": (-214.5, 42.0, 64.0, 30.0, 8.0),
            "plate": (45.0, 48.0)}

# Invented cafe names only (never a real street or business).
SHOP_NAMES = ["CAFE VELOURA", "MAISON LUMIERE", "THE GILDED CUP", "NOIR ATELIER",
              "PALM & PORCELAIN", "THE IVORY ESPRESSO", "CAFE SABLE", "ATELIER ONDINE"]

LOG = []
COUNT = {}
SKIPPED = []
M = {}
MESHES = {}
PALM_OK = [False]
SHRUB_OK = [False]
LIGHTS = [0]
USED_LABELS = set()
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

SITE_W = 2500.0        # dressed site width (cross street), cm
SITE_D = 2500.0        # dressed site depth (toward the street)
MAX_SHOPS = 4
MAX_SLOPE = 100.0     # ground variation allowed under one pad (cm); more than this: skip the lot
MAX_LIGHTS = 12       # shadowless point lights for the whole job

BLOCKS_INFO = {}       # block -> (x0, x1, y0, y1), set in run()


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def unique_label(base):
    lab = base
    n = 2
    while lab in USED_LABELS:
        lab = "%s_%d" % (base, n)
        n += 1
    USED_LABELS.add(lab)
    return lab


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before anything is destroyed."""
    for key, paths in MATS.items():
        for path in paths:
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                break
        if key not in M:
            raise RuntimeError("no material for %r exists: %s" % (key, paths))
    log("materials: %d existing project materials loaded, no new ones" % len(M))


def load_meshes():
    for key, path in (("palm", PALM), ("shrub", SHRUB)):
        if eal.does_asset_exist(path):
            MESHES[key] = unreal.load_asset(path)
        else:
            MESHES[key] = None
    PALM_OK[0] = MESHES.get("palm") is not None
    SHRUB_OK[0] = MESHES.get("shrub") is not None
    log("kit meshes: palm %s, shrub %s" % ("loaded" if PALM_OK[0] else "missing (built fallback)",
                                         "loaded" if SHRUB_OK[0] else "missing (built fallback)"))


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing
_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mats, transforms, shadow=True):
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        raise RuntimeError("mesh for %s did not load: %s" % (label, mesh))
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    nslots = max(1, comp.get_num_materials())
    for i, mat in enumerate(mats or ()):
        if i < nslots:
            comp.set_material(i, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    unreal.MaterialEditingLibrary.set_base_material_usage(
                        base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(unique_label(P + label))
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW_MATS = ("glass", "glow", "bulb", "lantern", "drum", "head", "tail")


class Batch:
    """Queues instances by (part label, mesh, material key); flush makes one ISM actor per queue, plus
    the queued point lights and text signs. A failed site is dropped whole by discarding its Batch."""

    def __init__(self):
        self.q = {}
        self.lights = []
        self.texts = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in M:
            raise KeyError("material key %r is not loaded" % (mk,))
        self.q.setdefault((label, mesh, mk), []).append(t)

    def _shadow(self, mk):
        return not (mk is not None and any(s in mk for s in NO_SHADOW_MATS))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.lights.extend(other.lights)
        self.texts.extend(other.texts)

    def box(self, label, mk, x, y, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, abs(z1 - z0)) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, (z0 + z1) / 2.0, yaw, pitch, roll,
                                         sx / 100.0, sy / 100.0, abs(z1 - z0) / 100.0))

    def boxc(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        self.box(label, mk, x, y, zc - sz / 2.0, zc + sz / 2.0, sx, sy, yaw, pitch, roll)

    def cyl(self, label, mk, x, y, z0, z1, r, yaw=0.0):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.4:
            return
        self._put(label, CYL, mk, xform(x, y, (z0 + z1) / 2.0, yaw, 0.0, 0.0,
                                       r / 50.0, r / 50.0, h / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.5:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def bar(self, label, mk, p0, p1, w):
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or w < 0.4:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(label, mk, (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0,
                 (p0[2] + p1[2]) / 2.0 - w / 2.0, (p0[2] + p1[2]) / 2.0 + w / 2.0,
                 ln, w, yaw=yaw, pitch=pitch)

    def mesh(self, label, path, mk, x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        self._put(label, path, mk, xform(x, y, z, yaw, 0.0, 0.0, sx, sy, sz))

    def light(self, label, x, y, z, cd, radius, temp=2700.0):
        self.lights.append((label, x, y, z, cd, radius, temp))

    def text(self, label, text, x, y, z, yaw, size, rgb=(255, 226, 186)):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def flush(self):
        for (label, mesh, mk) in sorted(self.q, key=lambda k: (k[0], str(k[1]), str(k[2]))):
            mats = [M[mk]] if mk is not None else []
            ism_actor(label, mesh, mats, self.q[(label, mesh, mk)], shadow=self._shadow(mk))
        n = sum(len(ts) for ts in self.q.values())
        k = len(self.q)
        self.q = {}
        for (label, x, y, z, cd, radius, temp) in self.lights:
            if LIGHTS[0] >= MAX_LIGHTS:
                log("  light budget used up: %s skipped" % label)
                break
            make_light(label, x, y, z, cd, radius, temp)
        self.lights = []
        for t in self.texts:
            spawn_text(*t)
        self.texts = []
        log("instanced %d pieces in %d actors" % (n, k))
        return n


class Frame:
    """A local frame: +x forward (toward the street), +y left, z up from oz."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        wx, wy = self.world(lx, ly)
        return Frame(self.b, wx, wy, self.oz + dz, self.yaw + yaw)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        wx, wy = self.world(lx, ly)
        self.b.box(label, mk, wx, wy, self.oz + z0, self.oz + z1, sx, sy,
                   yaw=self.yaw + yaw, pitch=pitch, roll=roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        self.box(label, mk, lx, ly, zc - sz / 2.0, zc + sz / 2.0, sx, sy, yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, yaw=0.0):
        wx, wy = self.world(lx, ly)
        self.b.cyl(label, mk, wx, wy, self.oz + z0, self.oz + z1, r, yaw=self.yaw + yaw)

    def ell(self, label, mk, lx, ly, lz, rx, ry, rz, yaw=0.0):
        wx, wy = self.world(lx, ly)
        self.b.ell(label, mk, wx, wy, self.oz + lz, rx, ry, rz, yaw=self.yaw + yaw)

    def bar(self, label, mk, p0, p1, w):
        w0 = self.world(p0[0], p0[1])
        w1 = self.world(p1[0], p1[1])
        self.b.bar(label, mk, (w0[0], w0[1], self.oz + p0[2]), (w1[0], w1[1], self.oz + p1[2]), w)

    def mesh(self, label, path, mk, lx, ly, lz, yaw=0.0, sx=1.0, sy=None, sz=None):
        wx, wy = self.world(lx, ly)
        self.b.mesh(label, path, mk, wx, wy, self.oz + lz, yaw=self.yaw + yaw, sx=sx, sy=sy, sz=sz)

    def light(self, label, lx, ly, lz, cd, radius, temp=2700.0):
        wx, wy = self.world(lx, ly)
        self.b.light(label, wx, wy, self.oz + lz, cd, radius, temp)

    def text(self, label, text, lx, ly, lz, yaw, size, rgb=(255, 226, 186)):
        wx, wy = self.world(lx, ly)
        self.b.text(label, text, wx, wy, self.oz + lz, self.yaw + yaw, size, rgb)


# ------------------------------------------------------------------ lights and text
def make_light(label, x, y, z, cd, radius, temp):
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        c.set_editor_property("intensity", float(cd))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("use_temperature", True)
        c.set_editor_property("temperature", float(temp))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(unique_label(P + label))
        a.set_folder_path(FOLDER + "/Lights")
        LIGHTS[0] += 1
        bump("light")
    except Exception as e:  # noqa: BLE001
        log("  light %s not made: %s" % (label, e))


def spawn_text(label, text, x, y, z, yaw, size, rgb):
    try:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", text)
        except Exception:  # noqa: BLE001
            c.set_text(text)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log("  text alignment not set for %s: %s" % (label, e))
        try:
            c.set_editor_property("cast_shadow", False)
        except Exception:  # noqa: BLE001
            pass
        a.set_actor_label(unique_label(P + label))
        a.set_folder_path(FOLDER + "/Text")
        bump("sign_text")
    except Exception as e:  # noqa: BLE001
        log("  text %s not made: %s" % (label, e))


# ------------------------------------------------------------------ small pieces (in a Frame, z from oz)
def bistro_chair(ff):
    """A bistro chair facing +x of its frame: seat, back, back rail and four legs into the seat."""
    ff.box("ch_seat", "black", 0.0, 0.0, 43.0, 46.0, 42.0, 40.0)
    ff.box("ch_seat_cushion", "charcoal", 0.0, 0.0, 46.0, 48.5, 40.0, 38.0)
    ff.box("ch_back", "black", -19.0, 0.0, 46.0, 88.0, 3.0, 38.0)
    ff.box("ch_back_rail", "brass", -21.5, 0.0, 84.0, 88.0, 2.0, 38.0)
    for dx, dy in ((-17.0, -16.0), (-17.0, 16.0), (17.0, -16.0), (17.0, 16.0)):
        ff.box("ch_leg", "black", dx, dy, -0.5, 43.5, 2.5, 2.5)


def cafe_table(ff, rng, chairs=2, umbrella=None):
    """A round cafe table with chairs facing it, a plate and a cup on the pale stone top, and an
    optional market umbrella over it."""
    ff.cyl("ct_top", "table_top", 0.0, 0.0, 69.5, 73.5, 38.0)
    ff.cyl("ct_edge", "brass", 0.0, 0.0, 68.0, 70.0, 40.0)
    ff.cyl("ct_stem", "black", 0.0, 0.0, 2.0, 68.0, 3.0)
    ff.cyl("ct_foot", "black", 0.0, 0.0, -0.5, 2.0, 22.0)
    ff.cyl("ct_plate", "pale", -12.0, 14.0, 73.0, 75.0, 11.0)
    ff.box("ct_cake", "awning_cream", -12.0, 14.0, 74.5, 81.0, 12.0, 10.0)
    ff.box("ct_cake_top", "flower_white", -12.0, 14.0, 81.0, 83.0, 12.4, 10.4)
    ff.cyl("ct_cup", "pale", 14.0, -12.0, 73.0, 80.0, 3.8)
    ff.cyl("ct_vase", "awning_sage", 10.0, 16.0, 73.0, 80.0, 2.2)
    ff.ell("ct_flower", "flower_white", 10.0, 16.0, 83.0, 4.0, 4.0, 4.0)
    if umbrella:
        ff.cyl("umb_pole", "dark_metal", 0.0, 0.0, 2.0, 258.0, 2.4)
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(0.0, 0.0, a, 72.0, 0.0)
            ff.boxc("umb_panel", umbrella, cx, cy, 242.0, 152.0, 214.0, 2.0, yaw=a, pitch=-14.0)
        ff.cyl("umb_finial", "dark_metal", 0.0, 0.0, 252.0, 268.0, 4.0)
        bump("umbrellas")
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-14.0, 14.0)
        cf = ff.sub(*rel(0.0, 0.0, a, 64.0, 0.0), yaw=a + 180.0)   # each chair faces the table
        bistro_chair(cf)
    bump("cafe tables")


def armchair(f, lx, ly, z0, yaw=0.0):
    """A grey lounge armchair facing +x of its frame: charcoal body, pale cushions, brass studs."""
    cf = f.sub(lx, ly, yaw, z0)
    for dx, dy in ((-30.0, -28.0), (-30.0, 28.0), (30.0, -28.0), (30.0, 28.0)):
        cf.box("arm_leg", "black", dx, dy, -2.0, 14.0, 4.0, 4.0)
    cf.box("arm_seat", "charcoal", 0.0, 0.0, 14.0, 34.0, 78.0, 74.0)
    cf.box("arm_cushion", "pale", 0.0, 2.0, 34.0, 44.0, 64.0, 60.0)
    cf.box("arm_back", "charcoal", -36.0, 0.0, 34.0, 104.0, 14.0, 74.0, pitch=-8.0)
    cf.box("arm_back_pad", "pale", -29.0, 0.0, 44.0, 96.0, 9.0, 58.0, pitch=-8.0)
    for sy in (-1.0, 1.0):
        cf.box("arm_side", "charcoal", 2.0, sy * 40.0, 14.0, 62.0, 70.0, 12.0)
        cf.box("arm_side_top", "pale", 2.0, sy * 40.0, 62.0, 68.0, 72.0, 14.0)
    for i in range(5):
        cf.ell("arm_stud", "brass", -43.5, -24.0 + i * 12.0, 96.0, 1.6, 1.6, 1.6)
    bump("armchairs")


def side_table(f, lx, ly, z0, rng):
    """A small round side table: dark pedestal, pale top, a coffee cup and a magazine on it."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.cyl("st_foot", "black", 0.0, 0.0, -2.0, 2.0, 24.0)
    tf.cyl("st_stem", "black", 0.0, 0.0, 2.0, 52.0, 3.0)
    tf.cyl("st_top", "pale", 0.0, 0.0, 52.0, 57.0, 30.0)
    tf.cyl("st_rim", "brass", 0.0, 0.0, 50.5, 53.0, 31.0)
    tf.box("st_mag", "flower_white", -6.0, 4.0, 56.5, 57.5, 24.0, 18.0, yaw=rng.uniform(-12.0, 12.0))
    tf.cyl("st_cup", "pale", 14.0, -10.0, 56.5, 63.5, 3.5)
    bump("side tables")


def floor_lamp(f, lx, ly, z0):
    """A floor lamp: dark base and stem, glowing drum shade, warm bulb inside."""
    f.cyl("fl_base", "black", lx, ly, z0 - 2.0, z0 + 3.0, 16.0)
    f.cyl("fl_stem", "dark_metal", lx, ly, z0 + 3.0, z0 + 150.0, 2.2)
    f.cyl("fl_shade", "drum_glow", lx, ly, z0 + 148.0, z0 + 176.0, 20.0)
    f.cyl("fl_cap", "black", lx, ly, z0 + 176.0, z0 + 180.0, 20.5)
    f.ell("fl_bulb", "bulb_warm", lx, ly, z0 + 160.0, 4.0, 4.0, 6.0)
    bump("floor lamps")


def planter_box(f, rng, lx, ly, z0, yaw=0.0, width=170.0, grow=("leaf", "flower_white")):
    """A stone planter: body, lip overlapping it 0.5 cm, soil below the lip top, clipped leaves and blooms."""
    pf = f.sub(lx, ly, yaw, z0)
    pf.box("fb_body", "planter", 0.0, 0.0, -2.0, 40.0, 40.0, width)
    pf.box("fb_lip", "pale", 0.0, 0.0, 39.5, 46.0, 46.0, width + 8.0)
    pf.box("fb_soil", "soil", 0.0, 0.0, 42.0, 45.5, 32.0, width - 12.0)
    n = max(2, int(width / 30.0))
    for i in range(n):
        u = -width / 2.0 + 15.0 + (width - 30.0) * i / (n - 1)
        zz = 48.0 + rng.uniform(0.0, 8.0)
        if SHRUB_OK[0]:
            pf.mesh("fb_shrub", SHRUB, None, 0.0, u, 45.0, yaw=rng.uniform(0.0, 360.0), sx=0.55)
        else:
            pf.ell("fb_leaf", grow[0], rng.uniform(-5.0, 5.0), u, zz, 15.0, 15.0, 11.0)
        if i % 2 == 0:
            pf.ell("fb_flower", grow[1], 0.0, u, zz + 6.0, 7.0, 7.0, 6.0)
    bump("planters")


def palm_tree(f, lx, ly, z0, s, rng):
    """A real SM_ext_palm (470 cm at scale 1) in a stone grate with uplight lenses; a built
    trunk-and-fronds palm when the mesh is missing."""
    gf = f.sub(lx, ly, 0.0, z0)
    gf.box("palm_grate", "charcoal", 0.0, 0.0, -1.0, 3.0, 180.0, 180.0)
    gf.box("palm_soil", "soil", 0.0, 0.0, 3.0, 5.0, 150.0, 150.0)
    for dx in (-60.0, 60.0):
        for dy in (-60.0, 60.0):
            gf.cyl("palm_uplight", "glow_warm", dx, dy, 5.0, 6.5, 7.0)
    if PALM_OK[0]:
        gf.mesh("palm", PALM, None, 0.0, 0.0, 5.0, yaw=rng.uniform(0.0, 360.0), sx=s)
    else:
        gf.cyl("palm_trunk", "planter", 0.0, 0.0, 5.0, 5.0 + 400.0 * s, 16.0 * s)
        for k in range(9):
            a = k * 40.0
            dx, dy = rel(0.0, 0.0, a, 120.0 * s, 0.0)
            gf.ell("palm_frond", "leaf", dx, dy, 5.0 + 400.0 * s, 130.0 * s, 24.0 * s, 12.0 * s, yaw=a)
    bump("palms")


def hedge_planter(f, rng, lx, ly, z0, width=160.0, yaw=0.0):
    planter_box(f, rng, lx, ly, z0, yaw=yaw, width=width, grow=("leaf2", "flower_white"))


def lantern_post(f, lx, ly, h=300.0):
    """A classic black lantern post with a brass collar, glazed lantern and finial. Returns its top
    (local x, y, z above f.oz) for a festoon span."""
    f.cyl("lamp_base", "black", lx, ly, -2.0, 40.0, 16.0)
    f.cyl("lamp_base2", "black", lx, ly, 40.0, 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, 58.0, h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, h - 52.0, h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, h - 42.0, h + 14.0, 26.0, 26.0)
    f.box("lamp_frame_top", "black", lx, ly, h + 14.0, h + 18.0, 31.0, 31.0)
    f.box("lamp_frame_bot", "black", lx, ly, h - 46.0, h - 42.0, 31.0, 31.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("lamp_frame", "black", lx + sx * 13.5, ly + sy * 13.5, h - 44.0, h + 16.0, 3.0, 3.0)
    f.cyl("lamp_finial", "brass", lx, ly, h + 16.0, h + 30.0, 4.0)
    bump("lantern posts")
    return lx, ly, h + 36.0


def festoon_span(f, p0, p1, sag=45.0, step=230.0):
    """A sagging wire with warm bulbs between two frame-local points (x, y, z above f.oz)."""
    p0w = f.world(p0[0], p0[1])
    p1w = f.world(p1[0], p1[1])
    z0, z1 = f.oz + p0[2], f.oz + p1[2]
    ln = math.hypot(p1w[0] - p0w[0], p1w[1] - p0w[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((p0w[0] + (p1w[0] - p0w[0]) * t, p0w[1] + (p1w[1] - p0w[1]) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        f.b.bar("fst_wire", "wire", a, c, 0.6)
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("fst_holder", "black", p[0], p[1], p[2] - 1.45, p[2] + 2.5, 1.6)
        f.b.ell("fst_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


def menu_stand(f, lx, ly, yaw=0.0):
    """An A-frame menu stand facing local +x of its turn, with a cream panel and dark menu lines."""
    mf = f.sub(lx, ly, yaw, 0.5)
    mf.boxc("menu_board_front", "black", 12.0, 0.0, 43.0, 3.0, 58.0, 88.0, pitch=12.0)
    mf.boxc("menu_board_back", "black", -12.0, 0.0, 43.0, 3.0, 58.0, 88.0, pitch=-12.0)
    mf.boxc("menu_hinge", "brass", 0.0, 0.0, 85.0, 5.0, 62.0, 5.0)
    pcx, pcz = 12.0 + 2.2 * math.cos(math.radians(12.0)), 43.0 + 2.2 * math.sin(math.radians(12.0))
    mf.boxc("menu_panel", "awning_cream", pcx, 0.0, pcz, 1.2, 50.0, 74.0, pitch=12.0)
    for h in (-24.0, -8.0, 8.0, 24.0):
        lx2 = pcx + 1.1 * math.cos(math.radians(12.0)) - h * math.sin(math.radians(12.0))
        lz2 = pcz + 1.1 * math.sin(math.radians(12.0)) + h * math.cos(math.radians(12.0))
        mf.boxc("menu_line", "black", lx2, 0.0, lz2, 0.8, 38.0, 2.2, pitch=12.0)
    bump("menu stands")


def host_stand(f, lx, ly, z0, rng):
    """A small host stand: dark pedestal, pale top, a lit screen, a bell and a stack of menus."""
    hf = f.sub(lx, ly, 0.0, z0)
    hf.box("hs_body", "charcoal", 0.0, 0.0, -1.0, 104.0, 44.0, 64.0)
    hf.box("hs_top", "pale", 0.0, 0.0, 104.0, 110.0, 50.0, 70.0)
    hf.box("hs_screen", "glow_warm", 22.25, 0.0, 70.0, 96.0, 1.5, 42.0)
    hf.cyl("hs_bell", "brass", 0.0, 18.0, 110.0, 118.0, 6.0)
    for i in range(3):
        hf.box("hs_menu", "flower_white", -4.0, -20.0 + i * 3.0, 110.0, 112.5, 22.0, 16.0,
               yaw=rng.uniform(-8.0, 8.0))
    bump("host stands")


# ------------------------------------------------------------------ the valet bay
def car(f, lx, ly, z0, yaw, paint):
    """A parked luxury sedan from the Traffic kit's real meshes: body, glasshouse and trim shells,
    four wheels with rims, lamp lenses and number plates."""
    spec = CAR_SPEC
    half = spec["len"] / 2.0
    cf = f.sub(lx, ly, yaw, z0)
    cf.mesh("valet_car_body", CAR_BODY, paint, 0.0, 0.0, 0.0)
    cf.mesh("valet_car_glass", CAR_GLASS, "car_glass", 0.0, 0.0, 0.0)
    cf.mesh("valet_car_trim", CAR_TRIM, "trim", 0.0, 0.0, 0.0)
    wr, tw = spec["wr"], spec["tw"]
    for dx in (-spec["ax"], spec["ax"]):
        for dy in (-(spec["bw"] + 1.0 - tw / 2.0), spec["bw"] + 1.0 - tw / 2.0):
            cf.mesh("valet_car_tyre", CAR_TYRE, "tyre", dx, dy, wr,
                    sx=2.0 * wr / 100.0, sy=tw / 100.0, sz=2.0 * wr / 100.0)
            cf.mesh("valet_car_rim", CAR_RIM, "rim", dx, dy, wr,
                    sx=2.0 * wr / 100.0, sy=tw / 100.0, sz=2.0 * wr / 100.0)
    hx, hy, hc, lw, hh = spec["head"]
    for dy in (-hy, hy):
        cf.box("valet_car_head", "head", hx, dy, hc - hh / 2.0, hc + hh / 2.0, 6.0, lw)
    tx, ty, tc, lw, th = spec["tail"]
    for dy in (-ty, ty):
        cf.box("valet_car_tail", "tail", tx, dy, tc - th / 2.0, tc + th / 2.0, 4.0, lw)
    zf, zr = spec["plate"]
    cf.box("valet_car_plate", "plate", half + 0.6, 0.0, zf, zf + 11.0, 1.2, 52.0)
    cf.box("valet_car_plate", "plate", -half - 0.6, 0.0, zr, zr + 11.0, 1.2, 52.0)
    bump("cars")


def valet_bay(b, vx, vy, pz, yaw, rng, tag):
    """The valet bay: dark pad with bay lines, podium with bell and lit panel, canopy with a lit
    VALET fascia, key cabinet, brass rope posts with a navy rope and one parked sedan."""
    f = Frame(b, vx, vy, pz, yaw)
    f.box("valet_pad", "charcoal", 0.0, 0.0, 0.0, 3.0, 1000.0, 400.0)
    for sy in (-1.0, 1.0):
        f.box("valet_line", "white", 0.0, sy * 120.0, 3.0, 3.4, 940.0, 6.0)
    # podium under its canopy
    px, py = -350.0, 0.0
    f.box("valet_podium", "black", px, py, 3.0, 108.0, 60.0, 110.0)
    f.box("valet_podium_top", "brass", px, py, 108.0, 113.0, 66.0, 116.0)
    f.box("valet_podium_panel", "glow_warm", px + 31.0, py, 62.0, 96.0, 1.5, 72.0)
    f.text("valet_podium_text_%s" % tag, "VALET", px + 34.0, py, 79.0, 0.0, 12.0, (40, 40, 40))
    f.cyl("valet_bell", "brass", px, py + 34.0, 113.0, 121.0, 6.5)
    f.cyl("valet_bell_top", "brass", px, py + 34.0, 121.0, 123.0, 2.0)
    # canopy on two slim posts, warm soffit, lit VALET fascia
    for sx in (-1.0, 1.0):
        f.box("valet_canopy_post", "steel", px + sx * 130.0, -150.0, 3.0, 258.0, 8.0, 8.0)
        f.box("valet_canopy_post", "steel", px + sx * 130.0, 150.0, 3.0, 258.0, 8.0, 8.0)
    f.box("valet_canopy", "dark_metal", px, 0.0, 258.0, 280.0, 320.0, 360.0)
    f.box("valet_canopy_soffit", "glow_warm", px, 0.0, 256.0, 258.0, 280.0, 320.0)
    f.box("valet_canopy_fascia", "brass", px + 162.0, 0.0, 254.0, 284.0, 4.0, 360.0)
    f.text("valet_canopy_text_%s" % tag, "VALET", px + 166.0, 0.0, 271.0, 0.0, 18.0, (40, 40, 40))
    # key cabinet behind the podium
    f.box("valet_key_cab", "black", px - 90.0, 0.0, 3.0, 160.0, 30.0, 100.0)
    f.box("valet_key_glow", "glow_white", px - 74.0, 0.0, 60.0, 150.0, 1.0, 84.0)
    for i in range(6):
        f.box("valet_key_hook", "brass", px - 72.0, -35.0 + i * 14.0, 96.0, 100.0, 2.0, 4.0)
    # brass rope posts with a navy rope behind the car
    for sy in (-1.0, 1.0):
        f.cyl("valet_rope_post", "brass", -160.0, sy * 170.0, 3.0, 100.0, 4.0)
        f.cyl("valet_rope_post_base", "brass", -160.0, sy * 170.0, 3.0, 8.0, 14.0)
        f.ell("valet_rope_post_knob", "brass", -160.0, sy * 170.0, 102.0, 6.0, 6.0, 6.0)
    f.bar("valet_rope", "awning_navy", (-160.0, -170.0, 92.0), (-160.0, 0.0, 72.0), 2.4)
    f.bar("valet_rope", "awning_navy", (-160.0, 0.0, 72.0), (-160.0, 170.0, 92.0), 2.4)
    f.light("valet_light_%s" % tag, px, 0.0, 230.0, 260.0, 700.0, 2900.0)
    # the car, nose out
    car(f, 120.0, 0.0, 3.0, 0.0, "paint")
    bump("valet bays")


# ------------------------------------------------------------------ the hall
HALL_W, HALL_D, HALL_H = 1700.0, 760.0, 350.0


def coffee_counter(f, rng, tag):
    """The coffee counter facing +x: black-stone front, brass trim and foot rail, pale top, an
    espresso machine, a pastry case, cups and three stools."""
    W = 900.0
    f.box("cc_front", "counter_front", -250.0, -200.0, 7.0, 111.0, 56.0, W)
    f.box("cc_panel", "black", -222.0, -200.0, 21.0, 95.0, 2.0, W - 40.0)
    f.box("cc_trim", "brass", -222.0, -200.0, 95.0, 99.0, 2.5, W - 40.0)
    f.box("cc_top", "pale", -250.0, -200.0, 111.0, 117.0, 84.0, W + 20.0)
    f.box("cc_rail", "brass", -206.0, -200.0, 27.0, 33.0, 4.0, W - 20.0)
    for ry in (-450.0, 50.0):
        f.box("cc_rail_arm", "brass", -214.0, ry, 29.0, 31.0, 16.0, 6.0)
    # espresso machine: chrome body, two group heads, portafilters, steam wand, cups on top
    f.box("cc_machine", "steel", -250.0, -420.0, 117.0, 167.0, 50.0, 150.0)
    f.box("cc_machine_top", "brass", -250.0, -420.0, 167.0, 172.0, 46.0, 140.0)
    for dy in (-30.0, 30.0):
        f.cyl("cc_group", "brass", -222.0, -420.0 + dy, 137.0, 147.0, 8.0)
        f.box("cc_portafilter", "black", -210.0, -420.0 + dy, 132.0, 137.0, 22.0, 8.0, yaw=-20.0)
    f.cyl("cc_wand", "steel", -222.0, -490.0, 120.0, 160.0, 2.0)
    for i in range(3):
        f.cyl("cc_cup", "pale", -250.0, -455.0 + i * 22.0, 172.0, 179.0, 3.6)
    # pastry case on the right half of the counter
    f.box("pc_base", "shelf", -250.0, 60.0, 117.0, 123.0, 64.0, 320.0)
    for sy in (-1.0, 1.0):
        f.box("pc_glass", "glass", -250.0, 60.0 + sy * 158.0, 123.0, 176.0, 60.0, 3.0)
    f.box("pc_glass_top", "glass", -250.0, 60.0, 173.0, 176.0, 64.0, 316.0)
    f.box("pc_edge", "brass", -218.0, 60.0, 121.0, 124.0, 3.0, 320.0)
    for layer, zz in ((0, 123.0), (1, 146.0)):
        f.box("pc_tray", "pale", -250.0, 60.0, zz, zz + 3.0, 56.0, 300.0)
        for i in range(6):
            f.cyl("pc_cake", ("flower_white", "awning_sage", "glow_warm")[i % 3],
                  -250.0, -70.0 + i * 48.0, zz + 3.0, zz + 14.0, 11.0)
    # stools on the +x side
    for i in range(3):
        sy = -430.0 + i * 230.0
        f.cyl("cc_stool_base", "dark_metal", -160.0, sy, 7.0, 11.0, 20.0)
        f.cyl("cc_stool_stem", "steel", -160.0, sy, 11.0, 76.0, 2.8)
        f.cyl("cc_stool_seat", "charcoal", -160.0, sy, 76.0, 84.0, 19.0)
        f.cyl("cc_stool_ring", "brass", -160.0, sy, 28.0, 32.0, 12.0)
    # pendants over the counter
    for sy in (-420.0, -200.0, 20.0):
        f.cyl("cc_cord", "black", -250.0, sy, 264.0, 348.0, 1.2)
        f.cyl("cc_shade", "brass", -250.0, sy, 238.0, 264.0, 20.0)
        f.ell("cc_bulb", "bulb_warm", -250.0, sy, 234.0, 4.0, 4.0, 6.0)
    bump("coffee counters")


def back_bar(f, rng, tag):
    """The back-bar shelf built into the hall's back wall: uprights, four shelves with warm strips,
    cups and bottles, and a lit menu board above it."""
    W = 1000.0
    f.box("bb_back", "shelf", -318.0, -100.0, 20.0, 280.0, 4.0, W)
    f.box("bb_plinth", "shelf", -300.0, -100.0, 7.0, 20.0, 36.0, W)
    for sy in (-1.0, 1.0):
        f.box("bb_upright", "dark_metal", -300.0, -100.0 + sy * W / 2.0, 20.0, 284.0, 34.0, 6.0)
    for i, zz in enumerate((64.0, 116.0, 168.0, 220.0)):
        f.box("bb_shelf", "shelf", -300.0, -100.0, zz, zz + 5.0, 34.0, W - 12.0)
        f.box("bb_strip", "drum_glow", -283.5, -100.0, zz + 5.0, zz + 6.5, 1.5, W - 30.0)
        n = 12
        for k in range(n):
            sy = -100.0 - W / 2.0 + 35.0 + k * ((W - 70.0) / (n - 1))
            if (k + i) % 3 == 0:
                f.cyl("bb_bottle", "glass_upper", -300.0, sy, zz + 5.0, zz + 34.0, 4.2)
                f.cyl("bb_bottle_neck", "glass_upper", -300.0, sy, zz + 34.0, zz + 44.0, 1.8)
            else:
                f.cyl("bb_cup", "pale", -300.0, sy, zz + 5.0, zz + 13.0, 4.0)
                f.cyl("bb_saucer", "pale", -300.0, sy, zz + 4.0, zz + 5.5, 6.5)
    f.box("bb_cornice", "brass", -300.0, -100.0, 284.0, 290.0, 38.0, W + 8.0)
    f.box("bb_menu", "black", -300.0, -100.0, 292.0, 322.0, 2.0, 420.0)
    f.text("bb_menu_text", "ESPRESSO  PATISSERIE", -298.0, -100.0, 306.0, 0.0, 10.0, (255, 226, 186))
    bump("back bars")


def retail_wall(f, rng):
    """A boutique retail wall on the hall's left end wall, facing +y: shelves of handbags, boxed goods
    and folded silk in white, black, navy and sage."""
    W = 620.0
    f.box("rw_back", "shelf", 0.0, -788.0, 7.0, 260.0, W, 4.0)
    for sx in (-1.0, 1.0):
        f.box("rw_upright", "dark_metal", sx * W / 2.0, -768.0, 7.0, 264.0, 6.0, 36.0)
    for i, zz in enumerate((70.0, 128.0, 186.0)):
        f.box("rw_shelf", "shelf", 0.0, -768.0, zz, zz + 5.0, W - 10.0, 34.0)
        f.box("rw_strip", "glow_warm", 0.0, -752.0, zz + 5.0, zz + 6.5, W - 40.0, 1.5)
        n = 5
        for k in range(n):
            sx = -W / 2.0 + 45.0 + k * ((W - 90.0) / (n - 1))
            if (k + i) % 3 == 0:          # a handbag: body, flap and an arc handle
                mk = ("black", "flower_white", "awning_navy")[(k + i) % 3]
                f.box("rw_bag", mk, sx, -764.0, zz + 5.0, zz + 34.0, 34.0, 20.0)
                f.box("rw_bag_flap", "brass", sx, -753.0, zz + 30.0, zz + 34.0, 36.0, 2.0)
                f.ell("rw_bag_handle", "brass", sx, -764.0, zz + 42.0, 12.0, 8.0, 5.0)
            elif (k + i) % 3 == 1:        # a boxed gift
                f.box("rw_box", ("flower_white", "awning_sage")[(k + i) % 2], sx, -764.0, zz + 5.0,
                      zz + 24.0, 30.0, 24.0)
                f.box("rw_box_lid", "black", sx, -764.0, zz + 24.0, zz + 27.0, 32.0, 26.0)
            else:                         # folded silk
                for j in range(3):
                    f.box("rw_silk", ("awning_navy", "flower_white", "awning_sage")[j], sx,
                          -764.0, zz + 5.0 + j * 7.0, zz + 10.0 + j * 7.0, 32.0, 20.0)
    f.box("rw_cornice", "brass", 0.0, -768.0, 260.0, 266.0, W + 10.0, 38.0)
    bump("retail walls")


def vitrine(f, rng):
    """A glass display vitrine on a stone plinth, with a handbag and a silk scarf inside."""
    vx, vy = 180.0, 220.0
    f.box("vt_plinth", "stone", vx, vy, 7.0, 80.0, 60.0, 90.0)
    f.box("vt_base", "brass", vx, vy, 80.0, 83.0, 62.0, 92.0)
    for sy in (-1.0, 1.0):
        f.box("vt_glass", "glass", vx, vy + sy * 44.0, 83.0, 166.0, 56.0, 2.0)
    for sx in (-1.0, 1.0):
        f.box("vt_glass", "glass", vx + sx * 27.0, vy, 83.0, 166.0, 2.0, 84.0)
    f.box("vt_glass_top", "glass", vx, vy, 164.0, 166.0, 56.0, 88.0)
    f.box("vt_top", "brass", vx, vy, 166.0, 169.0, 60.0, 92.0)
    f.box("vt_bag", "black", vx, vy, 83.0, 107.0, 30.0, 36.0)
    f.ell("vt_bag_handle", "brass", vx, vy, 113.0, 12.0, 8.0, 5.0)
    f.box("vt_scarf", "awning_navy", vx, vy + 25.0, 83.0, 87.0, 22.0, 26.0, yaw=18.0)
    bump("vitrines")


def hall(b, hx, hy, pz, yaw, shop_name, rng, tag):
    """The boutique cafe hall at the back of the site: stone piers, pale back wall, glass front with
    mullions, a lit fascia, and the counter, back bar, retail wall, vitrine and interior tables."""
    f = Frame(b, hx, hy, pz, yaw)
    W, D, H = HALL_W, HALL_D, HALL_H
    f.box("hall_floor", "stone", 0.0, 0.0, 0.0, 6.0, W + 120.0, D + 120.0)
    f.box("hall_floor_in", "pale", 0.0, 0.0, 6.0, 7.0, W, D)
    f.box("hall_roof", "concrete", 0.0, 0.0, H, H + 34.0, W + 200.0, D + 200.0)
    f.box("hall_fascia", "black", D / 2.0 + 84.0, 0.0, H - 74.0, H, 6.0, W - 200.0)
    f.box("hall_band", "glow_warm", D / 2.0 + 87.5, 0.0, H - 66.0, H - 34.0, 1.5, W - 280.0)
    f.text("hall_name_%s" % tag, shop_name, D / 2.0 + 90.0, 0.0, H - 50.0, 0.0, 24.0, (40, 40, 40))
    for sy in (-1.0, 1.0):
        f.box("hall_end", "stone", 0.0, sy * (W / 2.0 - 30.0), 7.0, H, D, 60.0)
        f.box("hall_end_cap", "brass", 0.0, sy * (W / 2.0 - 30.0), H - 6.0, H, D + 4.0, 64.0)
    f.box("hall_back", "pale", -D / 2.0 + 30.0, 0.0, 7.0, H, 60.0, W - 120.0)
    f.box("hall_glass", "glass", D / 2.0 - 4.0, 0.0, 7.0, H - 26.0, 3.0, W - 120.0)
    f.box("hall_sill", "black", D / 2.0 - 4.0, 0.0, 7.0, 25.0, 8.0, W - 120.0)
    f.box("hall_head", "black", D / 2.0 - 4.0, 0.0, H - 26.0, H, 8.0, W - 120.0)
    for sy in (-1.0, 1.0):
        f.box("hall_glow", "drum_glow", D / 2.0 - 40.0, sy * 560.0, 7.0, 280.0, 1.5, 480.0)
    n = 7
    for i in range(n + 1):
        mx = -W / 2.0 + 60.0 + i * ((W - 120.0) / n)
        f.box("hall_mull", "black", D / 2.0 - 4.0, mx, 25.0, H - 26.0, 8.0, 10.0)
    f.box("hall_door_l", "glass_upper", D / 2.0 - 1.5, -90.0, 7.0, 290.0, 3.0, 84.0)
    f.box("hall_door_r", "glass_upper", D / 2.0 - 1.5, 90.0, 7.0, 290.0, 3.0, 84.0)
    f.box("hall_door_frame", "brass", D / 2.0 - 1.5, 0.0, 7.0, 296.0, 8.0, 8.0)
    for dy in (-30.0, 30.0):
        f.box("hall_pull", "brass", D / 2.0 + 1.5, dy, 120.0, 220.0, 4.0, 4.0)
    f.box("hall_cove", "glow_warm", 0.0, W / 2.0 - 80.0, H - 5.0, H - 2.0, W - 160.0, 3.0)
    f.box("hall_cove", "glow_warm", 0.0, -W / 2.0 + 80.0, H - 5.0, H - 2.0, W - 160.0, 3.0)
    f.box("hall_cove", "glow_warm", D / 2.0 - 80.0, 0.0, H - 5.0, H - 2.0, 3.0, D - 160.0)
    f.box("hall_cove", "glow_warm", -D / 2.0 + 80.0, 0.0, H - 5.0, H - 2.0, 3.0, D - 160.0)
    f.box("hall_ceiling", "charcoal", 0.0, 0.0, H - 2.0, H, W - 120.0, D - 120.0)
    # framed art on the right end wall
    f.box("hall_art_frame", "brass", -100.0, 787.0, 170.0, 320.0, 320.0, 6.0)
    f.box("hall_art", "charcoal", -100.0, 788.0, 176.0, 314.0, 308.0, 2.0)
    f.ell("hall_art_orb", "glow_warm", -150.0, 790.0, 260.0, 40.0, 2.0, 40.0)
    f.box("hall_art_bar", "brass", -40.0, 790.0, 200.0, 240.0, 120.0, 2.0)
    # interior
    coffee_counter(f, rng, tag)
    back_bar(f, rng, tag)
    retail_wall(f, rng)
    vitrine(f, rng)
    for tx, ty, tyaw in ((-100.0, 450.0, 160.0), (30.0, 680.0, 200.0)):
        tf = f.sub(tx, ty, tyaw, 7.0)
        cafe_table(tf, rng, chairs=2)
    f.box("hall_rug", "charcoal", 0.0, 560.0, 7.0, 7.6, 420.0, 360.0)
    f.light("shop_light_hall_%s" % tag, 0.0, 120.0, 300.0, 480.0, 950.0, 2700.0)
    bump("halls")


# ------------------------------------------------------------------ the terrace
def terrace(b, tx, ty, pz, yaw, shop_name, rng, tag, palms_ok=True):
    """The palm-lined terrace: a pale deck with a dark inlay border, three bistro tables under cream
    umbrellas, a lounge pair, host stand, menu stand, planters, palm grates, lantern posts with a
    festoon span, and a lit blade sign."""
    f = Frame(b, tx, ty, pz, yaw)
    f.box("ter_deck", "pale", 0.0, 0.0, 0.0, 3.4, 1000.0, 1600.0)
    f.box("ter_border", "charcoal", 0.0, 0.0, 3.3, 4.0, 1040.0, 1640.0)
    f.box("ter_band", "stone", 0.0, 0.0, 3.9, 4.4, 960.0, 1560.0)
    for ly in (-520.0, 0.0, 520.0):
        tf = f.sub(-80.0, ly, rng.choice((0.0, 180.0)), 4.4)
        cafe_table(tf, rng, chairs=2, umbrella="awning_cream")
    tf = f.sub(250.0, 180.0, 90.0, 4.4)
    cafe_table(tf, rng, chairs=2, umbrella="awning_cream")
    armchair(f, 300.0, -560.0, 4.4, yaw=-90.0)
    armchair(f, 300.0, -340.0, 4.4, yaw=90.0)
    side_table(f, 300.0, -450.0, 4.4, rng)
    floor_lamp(f, 420.0, -660.0, 4.4)
    host_stand(f, 350.0, 640.0, 4.4, rng)
    menu_stand(f, 430.0, 120.0)
    for py in (-660.0, 660.0):
        planter_box(f, rng, -460.0, py, 4.4, yaw=0.0, width=200.0)
    # palms in stone grates along the street edge, hedge planters between them; the palm strip was
    # checked and claimed by the caller, so palms go only where that strip was clear
    if palms_ok:
        for ly in (-600.0, -200.0, 200.0, 600.0):
            palm_tree(f, 820.0, ly, 0.0, rng.uniform(1.6, 1.9), rng)
        for ly in (-400.0, 0.0, 400.0):
            hedge_planter(f, rng, 820.0, ly, 0.0, width=170.0, yaw=90.0)
    else:
        for ly in (-600.0, -200.0, 200.0, 600.0):
            hedge_planter(f, rng, 820.0, ly, 0.0, width=170.0, yaw=90.0)
        log("  no palm line at '%s': front strip not clear, hedges instead" % shop_name)
    # festoon span along the front edge, between two lantern posts
    tops = []
    for ly in (-750.0, 750.0):
        tops.append(lantern_post(f, 460.0, ly, h=310.0))
    festoon_span(f, tops[0], tops[1], sag=60.0)
    # blade sign on two posts at the terrace corner, facing the walk
    bf = f.sub(-420.0, -680.0)
    for sy in (-110.0, 110.0):
        bf.box("blade_post", "black", 0.0, sy, -2.0, 250.0, 10.0, 10.0)
    bf.box("blade_board", "black", 0.0, 0.0, 240.0, 320.0, 10.0, 260.0)
    bf.box("blade_face", "glow_warm", 5.5, 0.0, 248.0, 312.0, 1.0, 246.0)
    bf.text("blade_name_%s" % tag, shop_name, 7.5, 0.0, 280.0, 0.0, 13.0, (45, 45, 45))
    f.light("shop_light_ter_%s" % tag, 0.0, 100.0, 330.0, 420.0, 1200.0, 2600.0)
    bump("terraces")


# ------------------------------------------------------------------ one site
def site_edges(f, rng):
    """Low hedge planters down both sides of the pad and lit brass bollards at its front corners."""
    for ly, xs in ((-1100.0, (-900.0, -600.0, -300.0)),
                   (1100.0, (-900.0, -600.0, -300.0, 0.0, 300.0))):
        for lx in xs:
            hedge_planter(f, rng, lx, ly, 0.0, width=170.0, yaw=0.0)
    for sy in (-1.0, 1.0):
        f.cyl("edge_bollard", "brass", 1050.0, sy * 1050.0, 0.0, 80.0, 7.0)
        f.cyl("edge_bollard_base", "charcoal", 1050.0, sy * 1050.0, 0.0, 10.0, 14.0)
        f.ell("edge_bollard_top", "glow_warm", 1050.0, sy * 1050.0, 82.0, 5.0, 5.0, 4.0)


def build_shop(b, cx, cy, pz, yaw, shop_name, rng, tag, palms_ok=True):
    """The whole boutique cafe on its pad (centre cx, cy, flag top pz, turned yaw)."""
    f = Frame(b, cx, cy, pz, yaw)
    hx, hy = f.world(-700.0, 0.0)
    hall(b, hx, hy, pz, yaw, shop_name, rng, tag)
    tx, ty = f.world(260.0, 0.0)
    terrace(b, tx, ty, pz, yaw, shop_name, rng, tag, palms_ok)
    vx, vy = f.world(300.0, -1030.0)
    valet_bay(b, vx, vy, pz, yaw, rng, tag)
    site_edges(f, rng)


def laid_flags(f, w, d, mk="pavers", flag=100.0, joint=2.0):
    """Individual 1 m dressing flags over a structural slab: each overlaps the slab 0.5 cm so no two tops
    share a height; the visible 2 cm joint shows the slab beneath."""
    nx = max(1, int(round(w / flag)))
    ny = max(1, int(round(d / flag)))
    fx, fy = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            lx = -w / 2.0 + fx * (i + 0.5)
            ly = -d / 2.0 + fy * (j + 0.5)
            f.box("flag", mk, lx, ly, -3.5, 0.0, fx - joint, fy - joint)
    bump("paving flags", nx * ny)


def pad(b, cx, cy, top, low, yaw):
    """The cafe's ground: structural stone slab skirted down past the lowest sample, paving flags and a
    dark kerb ring. Returns the flag top (top), which everything else stands on."""
    f = Frame(b, cx, cy, top, yaw)
    low_rel = low - top
    f.box("pad_slab", "stone", 0.0, 0.0, low_rel - 30.0, -3.0, SITE_W - 100.0, SITE_D - 100.0)
    laid_flags(f, SITE_W - 140.0, SITE_D - 140.0)
    hw, hd = SITE_W / 2.0 - 35.0, SITE_D / 2.0 - 35.0
    f.box("kerb_n", "charcoal", 0.0, hd, low_rel - 30.0, -1.0, SITE_W - 30.0, 30.0)
    f.box("kerb_s", "charcoal", 0.0, -hd, low_rel - 30.0, -1.0, SITE_W - 30.0, 30.0)
    f.box("kerb_e", "charcoal", hw, 0.0, low_rel - 30.0, -1.0, 30.0, SITE_D - 90.0)
    f.box("kerb_w", "charcoal", -hw, 0.0, low_rel - 30.0, -1.0, 30.0, SITE_D - 90.0)
    bump("pads")
    return top


# ------------------------------------------------------------------ site finding
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def in_block(block, x0, x1, y0, y1, keep=60.0):
    """True when the box is inside its own block, `keep` cm inside the block line."""
    r = BLOCKS_INFO.get(block)
    return (r is not None and x0 >= r[0] + keep and x1 <= r[1] - keep
            and y0 >= r[2] + keep and y1 <= r[3] - keep)


def in_riverwalk(x0, x1, y0, y1):
    """True when the box meets the River Walk ground (district_plan.RW_SITE): cheap insurance."""
    r = DP.RW_SITE
    return x0 < r[1] and r[0] < x1 and y0 < r[3] and r[2] < y1


def sample_deck(clear, cx, cy, w, d, yaw, what, max_slope=MAX_SLOPE, quiet=False):
    """Deck top z for a footprint: 2 cm above the highest of five ground samples, or None (logged) when a
    sample has no ground or the ground varies by more than max_slope."""
    zs = []
    for lx, ly in ((0.0, 0.0), (-w / 2.0 + 40.0, -d / 2.0 + 40.0), (w / 2.0 - 40.0, -d / 2.0 + 40.0),
                   (w / 2.0 - 40.0, d / 2.0 - 40.0), (-w / 2.0 + 40.0, d / 2.0 - 40.0)):
        x, y = rel(cx, cy, yaw, lx, ly)
        z = clear.ground(x, y)
        if z is None:
            if not quiet:
                log("skip %s: no ground" % what)
            return None
        zs.append(z)
    span = max(zs) - min(zs)
    if span > max_slope:
        if not quiet:
            log("skip %s: ground varies %.0f cm" % (what, span))
        return None
    return max(zs) + 2.0, min(zs)


def deck_box(clear, block, cx, cy, w, d, yaw, h, what, margin=50.0, quiet=False):
    """(deck_top, ground_low, palm_strip_ok) for a checked, claimed footprint w x d x h, or None
    (logged). The optional palm strip along the street edge is checked before anything is claimed."""
    s = sample_deck(clear, cx, cy, w, d, yaw, what, quiet=quiet)
    if s is None:
        return None
    top, low = s
    x0, x1, y0, y1 = rect_bounds(cx, cy, w, d, yaw)
    if not in_block(block, x0, x1, y0, y1):
        if not quiet:
            log("skip %s: outside block %s" % (what, block))
        return None
    if in_riverwalk(x0, x1, y0, y1):
        if not quiet:
            log("skip %s: River Walk ground" % what)
        return None
    if not clear.is_clear(x0, x1, y0, y1, low - 20.0, top + h, margin=margin,
                          what="" if quiet else what):
        return None
    # the palm strip (local x 650..1050, y -750..750) is optional: checked before the site is claimed
    corners = [rel(cx, cy, yaw, lx, ly) for lx in (650.0, 1050.0) for ly in (-750.0, 750.0)]
    px0, px1 = min(c[0] for c in corners), max(c[0] for c in corners)
    py0, py1 = min(c[1] for c in corners), max(c[1] for c in corners)
    palm_ok = clear.is_clear(px0, px1, py0, py1, top + 4.0, top + 1000.0, margin=0.0,
                            what="" if quiet else "palm line of %s" % what)
    clear.claim(x0, x1, y0, y1, low - 20.0, top + h)
    if palm_ok:
        clear.claim(px0, px1, py0, py1, top + 4.0, top + 1000.0)
    return top, low, palm_ok


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def theme_uses(theme, blocks):
    """The whole-block use split the district script makes (same seeds), so this script knows which
    block is parking. Mirrors the split in district_plan / the district scripts."""
    mix = DP.THEMES[theme]
    n = len(blocks)
    exact = {k: v * n for k, v in mix.items() if v > 0}
    counts = {k: max(1, int(math.floor(x))) for k, x in exact.items()}
    while sum(counts.values()) > n:
        over = [k for k in counts if counts[k] > 1]
        if not over:
            break
        k = max(over, key=lambda kk: counts[kk] - exact[kk])
        counts[k] -= 1
    while sum(counts.values()) < n:
        k = max(counts, key=lambda kk: exact[kk] - counts[kk])
        counts[k] += 1
    uses = []
    for k in mix:
        uses += [k] * counts.get(k, 0)
    random.Random(OP.seed(theme + "-uses")).shuffle(uses)
    return dict(zip(sorted(blocks, key=OP.seed), uses))


def site_offsets():
    """Deterministic candidate offsets, open centre first, then shifted and further out."""
    out = [(0.0, 0.0)]
    for r in (900.0, 1800.0):
        for dx in (-r, 0.0, r):
            for dy in (-r, 0.0, r):
                if (dx, dy) != (0.0, 0.0):
                    out.append((dx, dy))
    return out


def try_site(b, clear, block, shop_name, rng, tag):
    """Try candidate site centres and turns in the block. Returns the centre or None."""
    cx0, cy0 = block_centre(block)
    n = 0
    for lx, ly in site_offsets():
        for yw in (0.0, 90.0):
            cx, cy = cx0 + lx, cy0 + ly
            what = "boutique cafe %s (%s)" % (block, shop_name)
            r = deck_box(clear, block, cx, cy, SITE_W, SITE_D, yw, 620.0, what, margin=50.0,
                         quiet=n >= 4)
            n += 1
            if r is None:
                continue
            top, low, palm_ok = r
            shop_b = Batch()
            snap = dict(COUNT)
            try:
                pz = pad(shop_b, cx, cy, top, low, yw)
                build_shop(shop_b, cx, cy, pz, yw, shop_name, rng, tag, palms_ok=palm_ok)
            except Exception as e:  # noqa: BLE001
                COUNT.clear()
                COUNT.update(snap)
                log("shop FAILED on %s, nothing from it kept: %s\n%s"
                    % (block, e, traceback.format_exc()[-1200:]))
                return None
            b.merge(shop_b)
            log("built '%s' on %s at (%.0f, %.0f) yaw %.0f (pad %.0f, palms %s)"
                % (shop_name, block, cx, cy, yw, pz, "yes" if palm_ok else "no"))
            return (cx, cy)
    log("%s: %d candidate spots tried, none clear" % (block, n))
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run intact
    load_meshes()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed %d old %s* actors (no other actor touched)" % (len(gone), P))
    clear = CC.Clearance(own_prefix=P, log=log)
    all_blocks = []
    uses = {}
    for theme in THEMES:
        blocks = DP.theme_blocks(theme)
        all_blocks += blocks
        uses.update(theme_uses(theme, blocks))
        for bl in blocks:
            BLOCKS_INFO[bl] = OP.block(bl)
    bounds = (min(r[0] for r in BLOCKS_INFO.values()), max(r[1] for r in BLOCKS_INFO.values()),
              min(r[2] for r in BLOCKS_INFO.values()), max(r[3] for r in BLOCKS_INFO.values()))
    log("Rodeo Drive blocks %d; district bounds %s" % (len(all_blocks), bounds))
    log("uses: " + ", ".join("%s=%s" % (bl, uses[bl]) for bl in sorted(all_blocks, key=OP.seed)))
    batch = Batch()
    names = list(SHOP_NAMES)
    random.Random(OP.seed(P + "names")).shuffle(names)
    built = []
    order = sorted(all_blocks, key=lambda bl: (OP.seed(P + bl), bl))
    for block in order:
        if len(built) >= MAX_SHOPS:
            break
        if uses.get(block) == "parking":
            log("%s (parking): skipped, the parking block stays as built" % block)
            continue
        rng = random.Random(OP.seed(P + block))
        name = names[len(built) % len(names)]
        local = Batch()
        try:
            at = try_site(local, clear, block, name, rng, "s%d" % len(built))
        except Exception as e:  # noqa: BLE001
            log("FAILED site hunt on %s, nothing from it kept: %s\n%s"
                % (block, e, traceback.format_exc()[-1200:]))
            SKIPPED.append("%s (error)" % block)
            continue
        if at is not None:
            batch.merge(local)
            built.append((block, name, at[0], at[1]))
        else:
            SKIPPED.append("%s (nothing fitted)" % block)
            log("%s (%s): no clear room for a boutique cafe" % (block, uses.get(block)))
    batch.flush()
    log("cafes built: %d/%d %s" % (len(built), MAX_SHOPS,
                                   ", ".join("'%s' on %s" % (n, b) for b, n, _, _ in built) or "none"))
    log("placed: " + (", ".join("%s %s" % (k, v) for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped: " + (", ".join(SKIPPED) or "none") + "; spots not clear: %d" % clear.skipped)
    if not built:
        log("Uptown and Fashion Row have no clear room for boutique cafes right now; nothing built.")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-2000:]))
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
