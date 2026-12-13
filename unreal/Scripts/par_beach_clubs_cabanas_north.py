"""par_beach_clubs_cabanas_north (SWARM.md job 788, label prefix pbcnx_, folder City/Paradise/NorthBeachClubs):
Beach clubs on the north beaches: daybeds, cabanas, a restaurant pavilion, a DJ deck, umbrellas.

Job row, word for word: "Beach clubs on the north beaches: daybeds, cabanas, a restaurant
pavilion, a DJ deck, umbrellas | `pbcnx_` | `City/Paradise/NorthBeachClubs` |  | open"

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"
Ryan (Dec 13, beaches, word for word): "Get some nice beaches with all kinds of nice beach side
pools with bars in the pools and seating area's and gazebos and cabanas and that nice shit on
the beaches."

Governing rules (SWARM.md "Passes on 712-751 and paradise layer 7 (759-796, Dec 13)", word for
word where it binds this job): "777-796 are add-only hangouts for every family, with the same rules
as 739-758: own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no real
brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces. ... Every
RULES.md pass holds. No final pass." The beaches rules (jobs 318-323) also hold: never on top of
another job's beach, sand never floating over open water, additions only.

What it builds (label prefix pbcnx_, folder City/Paradise/NorthBeachClubs; existing materials and
the project's real palm/leaf meshes only, no new assets, nothing hidden, nothing removed but its
own pbcnx_ actors): up to three beach clubs on the north pad's natural shore, each on its own
stone plinth (top following the traced ground, coping round the edge, stone steps down landward
and seaward where the plinth stands proud), a stone-paver deck at the back and a sand bed with a
darker wet-sand band at the seaward edge:
  - a restaurant pavilion at the back-west corner: white posts, beams, a layered flat roof with a
    black fascia and a lit invented-name sign on its seaward face, a recessed ceiling with a fan
    and pendant lamps, a stone serving counter with a dark fluted front, brass foot rail, back-bar
    shelves with bottles, a till, ice bucket, glasses and a fruit bowl, two or three cloth-topped
    dining tables with chairs facing them and a hanging MENU board;
  - two curtained cabanas beside it: white posts, layered roofs, folded back and side curtains,
    gathered front curtains with tie-backs and a valance, a daybed inside (frame, mattress,
    bolster, pillows, throw, towel roll, book), a side table with a drink, a ceiling fan and a
    hanging lantern;
  - a DJ deck at the front-east corner: a raised stone platform with steps down to a dark dance
    floor edged in warm light, a DJ booth with mixer pads and two turntables facing the dance
    floor, two speaker stacks with drivers on its west corners and two light posts with glowing
    heads at its east corners;
  - daybeds along the seaward edge (three on a full club, two on a compact one) with umbrellas
    between them, side tables, palm planters at the back-east corners, shrub planters, ground
    lanterns, festoon string lights over the front area, and a lit entrance sign by the landward
    steps.
Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and material, the
par_beach_fire_pits.py Batch pattern). Lights cast no shadows. No people, no real brands, no
browns on furniture (white/cream canvas, teal and navy fabric accents, pale stone, black metal).

Where (found at run time, nothing guessed in advance): the natural shore immediately north of the
north pad (bay_slab_n x -4000..9000, y 24000..40000; job 226's dressed shore x -6500..10000,
y 40000..56000), searched with par_beach_fire_pits.py's north-shore finder reused under this
job's prefix: candidate centres x -4250..8450, y from just clear of the pad's north coping
(y >= 40180 at the footprint's south edge) to y 51000, every 400 cm, yaw 180 (landward south,
seaward north). A candidate is accepted only when every traced point under the plinth is a
trusted dry surface (never water, a road, a roof or furniture), level to 200 cm, never on a
beach a beach-club job already built (the traced hit there is one of bchbx_/bchnx_/bchex_/bchfx_/
bchcx_/bchrx_/hbcx_, so jobs 318-323 and 271 keep their sand), clear of the River Walk keep-out,
inside the shore bounds, clear of every other job's footprint (city_clear.Clearance.is_clear over
the whole plinth, cross-checked against clear.ground(x, y)), with open bay water probed within
120 m seaward. Two full clubs (25.0 m x 13.0 m) are tried first; whatever did not fit is then
tried again at a compact size (18.0 m x 11.2 m, same pieces rearranged) up to three clubs in
all. The search lies inside city_clear's coarse WATER plan rectangles, so the Clearance is built
with allow_water=True (the beach_north_pad.py / par_beach_fire_pits.py precedent); the dry
traces, the level check and the water probe are what keep every piece on dry land. A size or
club that fits nowhere is logged and skipped; the run ends cleanly with what fit.

Safety: the only actors ever destroyed are pbcnx_* from a previous run of this script (destroyed
after every material and mesh has loaded, so a missing asset leaves the old build intact).
Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_beach_clubs_cabanas_north.py"
Log: par_beach_clubs_cabanas_north.txt next to this script. Safe to re-run (destroys only pbcnx_* first).
Model: Muse Ember 1.1 Free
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
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "pbcnx_"
FOLDER = "City/Paradise/NorthBeachClubs"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"
HBC = "/Game/City/Hangout/BeachClub/"

# Existing materials only, first choice first. A key with nothing loadable stops the run
# before anything is destroyed (RULES checklist item 8). Every first-choice path below was
# verified under unreal/Content/ on this branch.
MATS = {
    "sand": ["/Game/Bay/M_Bay_Sand", HBC + "M_Hbcx_Sand", SF + "MI_SF_Sand"],
    "sand_wet": [HBC + "M_Hbcx_SandWet", "/Game/Bay/M_Bay_Sand"],
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "white_panel": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "white_paint": [SF + "MI_SF_PaintCream", LX + "M_Lifex_UmbCream"],
    "paver": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "granite": [RB + "M_RB_PathGranite", PL + "M_PLZ_Stone"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "warm_glass": ["/Game/City/Shops/M_SHOP_WarmGlass", SF + "MI_SF_Glass"],
    "glass_teal": ["/Game/Bay/MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber", LX + "M_Lifex_BulbWarm"],
    "glow": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_UmbCream"],
    "navy": [LX + "M_Lifex_UmbNavy", SF + "MI_SF_BlackMetal"],
    "coral": [LX + "M_Lifex_AwningRed", LX + "M_Lifex_FlowerRed"],
    "cushion_white": [SF + "MI_SF_PaintCream", LX + "M_Lifex_UmbCream"],
    "towel": [SF + "MI_SF_PaintCream", LX + "M_Lifex_UmbCream"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "leaf_a": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
    "leaf_b": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "dance_dark": [PL + "M_PLZ_StoneDark", LX + "M_Lifex_Black"],
    "fruit": [LX + "M_Lifex_FruitOrange", LX + "M_Lifex_FruitRed"],
    "bottle_amber": [SF + "MI_SF_Bottle", "/Game/City/Shops/M_SHOP_WarmGlass"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "leaf_a": "/Game/Bay/ParkDetail/SM_ParkX_LeafA",
    "leaf_b": "/Game/Bay/ParkDetail/SM_ParkX_LeafB",
}
REAL = {}              # mesh key -> (min_z, height) at scale 1, from its bounds when it loads
PALM_H_TGT = 720.0     # palm height wanted in a planter (cm)
LEAF_H_TGT = 120.0     # shrub cluster height wanted (cm)

# Invented names only (never a real business). One per club, taken in order.
NAMES = ["CIEL MAR BEACH CLUB", "THE LONG SAND CLUB", "MIRAMAR NORTH CLUB"]

LOG = []
COUNT = {}
SKIPPED = []
M = {}
_world = [None]
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

RIM = 150.0            # the plinth runs this far past the footprint on every side (cm)
DECK_OVER = 16.0       # deck top sits this far over the highest traced ground (cm)
PLINTH_BELOW = 100.0   # the plinth starts this far under the lowest ground, so nothing floats (cm)
GRID = 250.0           # ground-scan grid pitch under a footprint (cm)
MARGIN = 100.0         # clearance margin round a plinth (cm)
SITE_H = 900.0         # build height claimed over a club (palm crowns are the tallest piece)
BAY_WATER_Z = -3750.0  # bay water surface (tower_city_bay.py / RULES.md)
MIN_DRY_Z = BAY_WATER_Z + 8.0
MAX_RANGE = 200.0      # ground height range allowed under a plinth on the north shore (cm)

# Club sizes tried in order: two full clubs first, then compact ones up to three in all.
# "Full" is the club footprint; the plinth adds RIM on every side.
SIZE_FULL = (2500.0, 1300.0)     # (along-shore lx, across-shore ly) cm
SIZE_COMPACT = (1800.0, 1120.0)
MAX_CLUBS = 3

# Candidate centres on the north pad's natural shore (yaw 180: landward south, seaward north).
NORTH_X = (-4250.0, 8450.0)
NORTH_Y1 = 51000.0
SHORE_BOUNDS = (-6400.0, 9900.0, 40180.0, 54750.0)   # x0, x1, y0 (pad coping north edge), y1

# A traced hit on one of these is a beach a beach-club job built: never cut it (318-323, 271).
BEACH_PREFIXES = ("bchbx_", "bchnx_", "bchex_", "bchfx_", "bchcx_", "bchrx_", "hbcx_")


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials and real meshes only, first choice first. A key with nothing loadable
    stops the run before anything is destroyed (RULES checklist item 8)."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log(f"material {key}: first choice missing, using {path}")
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required asset missing: {TEXT_MAT}")
    for path in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh (should be on main): {path}")
    for key, path in MESH_PATHS.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required real mesh missing: {path}")
        bb = unreal.load_asset(path).get_bounding_box()
        REAL[key] = (bb.min.z, max(bb.max.z - bb.min.z, 1.0))
    log(f"materials: {len(M)} existing assets loaded, none created; text material present; "
        f"real meshes: " + ", ".join(f"{k} {v[1]:.0f} cm tall" for k, v in sorted(REAL.items())))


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pbcnx_ actor to clean up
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
    if mat is not None:      # None keeps the mesh's own slot materials (the real kit meshes)
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    try:
        slot_mats = comp.get_materials()          # Map Check: ISM use flagged on each base material
    except Exception:  # noqa: BLE001
        slot_mats = [mat] if mat is not None else []
    for slot_mat in slot_mats:
        base = slot_mat.get_base_material() if slot_mat is not None and hasattr(slot_mat, "get_base_material") else None
        if base is None or base.get_path_name() in _flagged:
            continue
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "sand", "sign", "fruit", "flower", "bottle", "lens")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A club builds into its own Batch, merged only if
    it succeeds, so a failed club leaves nothing behind."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is None:       # a real kit mesh keeps its own slot materials
            mk = "-"
        elif mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (its own size/pivot, scale factors about that pivot)."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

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

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      None if mk == "-" else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []
        return n


_USED_LABELS = set()


def uniq(label):
    """A label that is unique in the run (a re-run destroys all pbcnx_ actors first, so per-run is enough)."""
    n, k = label, 2
    while n in _USED_LABELS:
        n = f"{label}_{k}"
        k += 1
    _USED_LABELS.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). The readable face looks along the actor's +x turned by yaw
    (the city_buses_r.py convention: broad face toward +x takes yaw 0, toward +y takes yaw 90)."""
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
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    try:
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text vertical alignment not set for {label}: {e}")
    mat = unreal.load_asset(TEXT_MAT)
    if mat is not None:
        try:
            c.set_editor_property("text_material", mat)
        except Exception as e:  # noqa: BLE001
            log(f"  note: text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx along the shore, ly landward (south on the north shore at yaw 180, so the
    seaward edge is -ly), z up from oz. box() takes lx, ly, z0 (bottom), z1 (top), sx (along x),
    sy (along y). In a sub-frame, facing degrees run 0 = +lx, 90 = +ly (rot2)."""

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

    def bar(self, label, mk, lx0, ly0, z0, lx1, ly1, z1, thick):
        """A straight square beam between two local points (for rails, wires, umbrella ribs)."""
        x0, y0 = self.world(lx0, ly0)
        x1, y1 = self.world(lx1, ly1)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz < 0 else -90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, self.oz + (z0 + z1) / 2.0,
                   ln, thick, thick, yaw, pitch)

    def cone(self, label, mk, lx, ly, z0, z1, r, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw + yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, lx, ly, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh, mk, lx, ly, z_base, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """An instance of a real kit mesh whose base (bounds min z scaled) stands at local z_base."""
        x, y = self.world(lx, ly)
        key = "leaf_a" if mesh == MESH_PATHS["leaf_a"] else ("leaf_b" if mesh == MESH_PATHS["leaf_b"] else "palm")
        mn_z = REAL[key][0]
        szv = sx if sz is None else sz
        self.b.mesh(label, mesh, mk, x, y, self.oz + z_base - mn_z * szv, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more, raised z cm."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def at3(self, lx, ly, lz):
        x, y = self.world(lx, ly)
        return x, y, self.oz + lz


# ------------------------------------------------------------------ ground, plinth, steps
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def platform(b, f, mn, w, d):
    """The club's stone plinth under the whole footprint (top 12 cm under the frame's oz, the deck
    top), a paver deck slab over the landward part, a sand bed over the seaward part with a
    wet-sand band at its edge (both tops at local z 0, butting edge to edge), and pale coping on
    the plinth rim. The frame must already stand at the deck-top z."""
    plinth_top = f.oz - 12.0
    pw, pd = w + 2 * RIM, d + 2 * RIM
    b.box("plinth", "stone", f.ox, f.oy, (mn - PLINTH_BELOW + plinth_top) / 2.0,
          pw, pd, plinth_top - (mn - PLINTH_BELOW), f.yaw)
    hw, hd = w / 2.0, d / 2.0
    # paver deck over the landward part (ly -44..hd), granite strip at its seaward edge (-60..-44):
    # the two slabs butt edge to edge, no two tops at the same height over the same ground
    f.box("deck", "paver", 0.0, (hd - 44.0) / 2.0, -12.0, 0.0, w, hd + 44.0)
    f.box("deck_edge", "granite", 0.0, -52.0, -12.0, 0.0, w, 16.0)
    # sand bed over the seaward part, wet band at the very edge (tops both z 0, butting at -hd+90)
    f.box("sand_bed", "sand", 0.0, (-hd + 90.0 - 60.0) / 2.0, -12.0, 0.0, w, hd - 150.0)
    f.box("sand_wet", "sand_wet", 0.0, -hd + 45.0, -12.0, 0.0, w, 90.0)
    # coping on the plinth rim, 4 cm proud of the deck top
    f.box("coping", "stone_white", 0.0, hd + RIM - 15.0, -12.0, 4.0, pw, 30.0)
    f.box("coping", "stone_white", 0.0, -(hd + RIM - 15.0), -12.0, 4.0, pw, 30.0)
    f.box("coping", "stone_white", hw + RIM - 15.0, 0.0, -12.0, 4.0, 30.0, pd - 60.0)
    f.box("coping", "stone_white", -(hw + RIM - 15.0), 0.0, -12.0, 4.0, 30.0, pd - 60.0)
    bump("plinth decks")
    bump("sand beds")


def step_flight(clear, f, edge_lx, edge_ly, out_lx, out_ly, width, min_z, what):
    """Stone steps from a plinth edge (centre at local edge_lx, edge_ly, running outward along
    out_lx/out_ly, `width` wide across) down to the traced ground, when the plinth stands more
    than 25 cm proud there. Treads 34 cm, risers up to 17 cm. Returns the tread count (or 0)."""
    gx, gy = f.world(edge_lx + out_lx * 260.0, edge_ly + out_ly * 260.0)
    gz = clear.ground(gx, gy)
    if gz is None:
        log(f"  steps at {what}: no ground outside the plinth, none built")
        return 0
    if min_z is not None and gz <= min_z:
        log(f"  steps at {what}: ground outside is at/below the water ({gz:.0f}), none built")
        return 0
    drop = f.oz - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n < 1 or n > 24 or drop / n > 17.5:
        log(f"  steps at {what}: drop {drop:.0f} cm too steep for stone steps, none built")
        return 0
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    cxw, cyw = f.world(edge_lx + out_lx * (run / 2.0 + 4.0), edge_ly + out_ly * (run / 2.0 + 4.0))
    fw, fd = (run + 8.0, width + 80.0) if abs(out_lx) > 0.5 else (width + 80.0, run + 8.0)
    x0, x1, y0, y1 = rect_bounds(cxw, cyw, fw, fd, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, gz - 40.0, f.oz, margin=0.0, what=what):
        return 0
    px, py = -out_ly, out_lx      # across direction in local coords
    for k in range(n - 1):        # tread k stands (k + 1) risers below the deck top; last riser lands on the ground
        clx = edge_lx + out_lx * (17.0 + 34.0 * k)
        cly = edge_ly + out_ly * (17.0 + 34.0 * k)
        top = -rise * (k + 1)     # local z of this tread's top (deck top is 0)
        bot = gz - 40.0 - f.oz
        if abs(out_lx) > 0.5:
            f.box("step_tread", "stone_white", clx, cly, bot, top, 34.0, width)
        else:
            f.box("step_tread", "stone_white", clx, cly, bot, top, width, 34.0)
    for sgn in (-1.0, 1.0):       # cheek walls
        clx = edge_lx + out_lx * (run / 2.0) + px * sgn * (width / 2.0 + 20.0)
        cly = edge_ly + out_ly * (run / 2.0) + py * sgn * (width / 2.0 + 20.0)
        if abs(out_lx) > 0.5:
            f.box("step_cheek", "stone", clx, cly, gz - 40.0 - f.oz, 8.0, run, 40.0)
        else:
            f.box("step_cheek", "stone", clx, cly, gz - 40.0 - f.oz, 8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, gz - 40.0, f.oz)
    bump("step flights")
    return n


# ------------------------------------------------------------------ small pieces
def ground_lantern(f, lx, ly):
    """A corner ground lantern: dark posts and cap round a warm bulb, standing on the surface."""
    f.cyl("lantern_base", "dark_metal", lx, ly, -2.0, 4.0, 17.0)
    for a in (-11.0, 11.0):
        for b in (-11.0, 11.0):
            f.box("lantern_post", "black", lx + a, ly + b, 4.0, 38.0, 3.0, 3.0)
    f.ell("lantern_bulb", "bulb_warm", lx, ly, 21.0, 8.0, 8.0, 11.0)
    f.box("lantern_cap", "dark_metal", lx, ly, 38.0, 42.0, 26.0, 26.0)
    f.box("lantern_finial", "black", lx, ly, 42.0, 47.0, 8.0, 8.0)
    bump("lanterns")


def bottle_on(f, lx, ly, z0, mk="glass_teal"):
    """One bottle with a neck, standing on a surface at z0."""
    f.cyl("bottle", mk, lx, ly, z0, z0 + 26.0, 4.5)
    f.cyl("bottle_neck", mk, lx, ly, z0 + 26.0, z0 + 36.0, 1.8)
    bump("bottles")


def side_table(f, lx, ly, with_bottle=True):
    """A small round side table with a bottle, standing on the deck or sand."""
    f.cyl("table_base", "dark_metal", lx, ly, -2.0, 4.0, 20.0)
    f.cyl("table_stem", "black", lx, ly, 4.0, 54.0, 3.0)
    f.cyl("table_top", "table_top", lx, ly, 54.0, 58.0, 26.0)
    if with_bottle:
        bottle_on(f, lx + 8.0, ly - 6.0, 58.0)
    bump("side tables")


def chair(f, cx, cy, facing):
    """A dining chair centred at (cx, cy) facing `facing` degrees in the frame plane (0 = +lx,
    90 = +ly): black legs, a cream seat pad and a curved-look back panel. Footprint 46 x 46."""
    g = f.sub(cx, cy, yaw=facing)
    for a in (-18.0, 18.0):
        for b in (-18.0, 18.0):
            g.box("chair_leg", "black", a, b, 0.0, 45.0, 5.0, 5.0)
    g.box("chair_seat_frame", "black", 0.0, 0.0, 45.0, 50.0, 44.0, 44.0)
    g.box("chair_seat", "cream", 2.0, 0.0, 50.0, 58.0, 40.0, 40.0)
    g.box("chair_back", "dark_metal", -20.0, 0.0, 50.0, 96.0, 6.0, 42.0)
    g.box("chair_backpad", "cream", -16.0, 0.0, 62.0, 92.0, 5.0, 36.0)
    bump("chairs")


def dining_table(f, cx, cy):
    """A round dining table with a cream cloth top, two plates and two glasses. Chairs go beside it
    (see restaurant_pavilion)."""
    f.cyl("dtable_base", "dark_metal", cx, cy, -2.0, 4.0, 26.0)
    f.cyl("dtable_stem", "black", cx, cy, 4.0, 68.0, 4.0)
    f.cyl("dtable_cloth", "cushion_white", cx, cy, 68.0, 74.0, 48.0)
    f.cyl("dtable_top", "table_top", cx, cy, 74.0, 78.0, 44.0)
    for dy in (-20.0, 20.0):
        f.cyl("dtable_plate", "white_panel", cx, cy + dy, 78.0, 80.0, 11.0)
        f.cyl("dtable_glass", "glass_teal", cx + 14.0, cy + dy, 78.0, 88.0, 3.2)
    bump("dining tables")


def ceiling_fan(f, cx, cy, z_ceil):
    """A ceiling fan hanging from a ceiling at local z_ceil: downrod, hub, four pitched blades."""
    f.cyl("fan_rod", "black", cx, cy, z_ceil - 26.0, z_ceil, 2.5)
    f.cyl("fan_hub", "dark_metal", cx, cy, z_ceil - 40.0, z_ceil - 26.0, 9.0)
    for k in range(4):
        a = 25.0 + k * 90.0
        bx, by = rel(0.0, 0.0, a, 52.0, 0.0)
        f.boxc("fan_blade", "white_panel", cx + bx, cy + by, z_ceil - 34.0, 84.0, 17.0, 2.5, yaw=a, pitch=8.0)
    bump("ceiling fans")


def palm_planter(f, rng, lx, ly):
    """A stone palm planter 170 x 170 at (lx, ly): body, lip, soil and the real palm mesh scaled
    to about 7.2 m, standing on the soil."""
    f.box("planter_body", "planter", lx, ly, 0.0, 55.0, 170.0, 170.0)
    f.box("planter_lip", "stone_white", lx, ly, 55.0, 63.0, 185.0, 185.0)
    f.box("planter_soil", "soil", lx, ly, 63.0, 68.0, 150.0, 150.0)
    s = PALM_H_TGT / REAL["palm"][1]
    f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, 66.0, yaw=rng.uniform(0.0, 360.0), sx=s, sy=s, sz=s)
    f.cyl("planter_uplight", "glow", lx + 62.0, ly + 62.0, 68.0, 73.0, 9.0)
    bump("palm planters")
    bump("palms")


def shrub_planter(f, rng, lx, ly, along_lx=True):
    """A low stone shrub planter (60 across, 170 along) with two leaf clusters on the soil."""
    sx, sy = (170.0, 60.0) if along_lx else (60.0, 170.0)
    f.box("shrub_planter_body", "planter", lx, ly, 0.0, 44.0, sx, sy)
    f.box("shrub_planter_lip", "stone_white", lx, ly, 44.0, 50.0, sx + 14.0, sy + 14.0)
    f.box("shrub_planter_soil", "soil", lx, ly, 50.0, 54.0, sx - 24.0, sy - 24.0)
    for off in (-42.0, 42.0):
        cx, cy = (lx + off, ly) if along_lx else (lx, ly + off)
        key = "leaf_a" if off < 0 else "leaf_b"
        s = LEAF_H_TGT / REAL[key][1]
        f.mesh("shrub", MESH_PATHS[key], key, cx, cy, 52.0, yaw=rng.uniform(0.0, 360.0),
               sx=s * 1.5, sy=s * 1.5, sz=s)
    bump("shrub planters")
    bump("shrubs", 2)


def daybed_local(g, accent):
    """A daybed in its own sub-frame g (head at -lx, feet at +lx, 230 long x 176 wide): legs,
    frame, mattress, bolster, pillows, throw, towel roll and a book. Stands on g's z 0."""
    for a in (-95.0, 95.0):
        for b in (-70.0, 70.0):
            g.box("bed_leg", "black", a, b, 0.0, 14.0, 8.0, 8.0)
    g.box("bed_frame", "white_panel", 0.0, 0.0, 14.0, 32.0, 230.0, 176.0)
    g.box("bed_mattress", "cushion_white", 0.0, 0.0, 32.0, 50.0, 218.0, 166.0)
    g.box("bed_throw", accent, 75.0, 0.0, 50.0, 56.0, 54.0, 166.0)
    g.rod("bed_bolster", "cushion_white", -85.0, 0.0, 62.0, 150.0, 12.0, roll=90.0)
    for sgn in (-1.0, 1.0):
        g.boxc("bed_pillow", accent, -92.0, sgn * 42.0, 72.0, 18.0, 68.0, 44.0)
    g.boxc("bed_pillow_flat", "cream", -55.0, -30.0, 56.0, 44.0, 62.0, 12.0)
    g.rod("bed_towel", "towel", 85.0, 30.0, 62.0, 80.0, 6.0, roll=90.0)
    g.box("bed_book", "dark_metal", 10.0, 48.0, 50.0, 57.0, 32.0, 24.0)
    g.box("bed_book_pages", "towel", 10.0, 48.0, 57.0, 59.0, 28.0, 20.0)
    bump("daybeds")


def umbrella(f, lx, ly, canopy_mk):
    """A beach umbrella at (lx, ly): weighted base, white pole, a ribbed cone canopy with an edge
    ring and a finial, standing on the sand."""
    f.cyl("umb_base", "dark_metal", lx, ly, -2.0, 10.0, 38.0)
    f.cyl("umb_pole", "white_paint", lx, ly, 6.0, 232.0, 4.0)
    f.cone("umb_canopy", canopy_mk, lx, ly, 228.0, 274.0, 115.0)
    f.cyl("umb_rim", canopy_mk, lx, ly, 226.0, 230.0, 115.0)
    f.ell("umb_finial", "white_paint", lx, ly, 280.0, 7.0, 7.0, 9.0)
    for k in range(6):
        a = math.radians(k * 60.0 + 15.0)
        f.bar("umb_rib", "white_paint", lx, ly, 205.0,
              lx + 108.0 * math.cos(a), ly + 108.0 * math.sin(a), 229.0, 2.0)
    bump("umbrellas")


def cabana(f, cx, cy, accent, curtain_mk="cream"):
    """One curtained cabana centred at (cx, cy), 340 (lx) x 340 (ly), front open toward the sea
    (-ly): white posts, beams, a layered roof, folded curtains, a daybed inside facing the sea,
    a side table, a ceiling fan and a hanging lantern."""
    for a in (-145.0, 145.0):
        for b in (-145.0, 145.0):
            f.box("cab_foot", "black", cx + a, cy + b, 0.0, 4.0, 26.0, 26.0)
            f.box("cab_post", "white_paint", cx + a, cy + b, 4.0, 262.0, 12.0, 12.0)
    # beams: front (sea) and back along lx, sides along ly, all just under the roof
    f.box("cab_beam", "white_paint", cx, cy - 145.0, 246.0, 262.0, 340.0, 14.0)
    f.box("cab_beam", "white_paint", cx, cy + 145.0, 246.0, 262.0, 340.0, 14.0)
    for sgn in (-1.0, 1.0):
        f.box("cab_beam_y", "white_paint", cx + sgn * 145.0, cy, 246.0, 262.0, 14.0, 320.0)
    # layered roof: recessed ceiling panel, white slab, black fascia all round, raised cap
    f.box("cab_ceiling", "cream", cx, cy, 254.0, 262.0, 320.0, 320.0)
    f.box("cab_roof", "white_panel", cx, cy, 262.0, 276.0, 380.0, 380.0)
    f.box("cab_fascia", "black", cx, cy - 192.0, 254.0, 276.0, 388.0, 8.0)
    f.box("cab_fascia", "black", cx, cy + 192.0, 254.0, 276.0, 388.0, 8.0)
    for sgn in (-1.0, 1.0):
        f.box("cab_fascia", "black", cx + sgn * 192.0, cy, 254.0, 276.0, 8.0, 376.0)
    f.box("cab_roofcap", "white_panel", cx, cy, 276.0, 284.0, 260.0, 260.0)
    f.box("cab_roofcap", "dark_metal", cx, cy, 284.0, 288.0, 272.0, 272.0)
    # back curtain (landward) with fold strips on its sea face, side curtains with folds
    f.box("cab_back_curtain", curtain_mk, cx, cy + 148.0, 8.0, 246.0, 320.0, 4.0)
    for k in range(8):
        f.box("cab_back_fold", curtain_mk, cx - 140.0 + k * 40.0, cy + 143.0, 12.0, 242.0, 10.0, 5.0)
    for sgn in (-1.0, 1.0):
        f.box("cab_side_curtain", curtain_mk, cx + sgn * 160.0, cy, 8.0, 246.0, 4.0, 290.0)
        for k in range(7):
            f.box("cab_side_fold", curtain_mk, cx + sgn * 155.0, cy - 120.0 + k * 40.0, 12.0, 242.0, 5.0, 10.0)
    # gathered front curtains at the opening corners with accent tie-backs, and a front valance
    for sgn in (-1.0, 1.0):
        f.box("cab_front_curtain", curtain_mk, cx + sgn * 132.0, cy - 142.0, 8.0, 246.0, 52.0, 34.0)
        f.box("cab_tieback", accent, cx + sgn * 132.0, cy - 142.0, 108.0, 128.0, 58.0, 40.0)
    f.box("cab_valance", accent, cx, cy - 154.0, 214.0, 250.0, 330.0, 4.0)
    for k in range(9):
        f.box("cab_valance_fold", accent, cx - 144.0 + k * 36.0, cy - 158.0, 216.0, 248.0, 10.0, 3.0)
    # daybed inside, head landward (+ly) and feet toward the sea: sub-frame turned -90 (local +lx -> -ly)
    g = f.sub(cx, cy - 10.0, yaw=-90.0)
    daybed_local(g, accent)
    # side table beside the daybed's east side, clear of the gathered curtain
    side_table(f, cx + 122.0, cy - 30.0)
    # ceiling fan over the daybed and a hanging lantern from the front beam
    ceiling_fan(f, cx, cy - 10.0, 254.0)
    f.cyl("cab_lantern_wire", "black", cx, cy - 145.0, 228.0, 246.0, 1.6)
    f.ell("cab_lantern", "bulb_warm", cx, cy - 145.0, 218.0, 9.0, 9.0, 11.0)
    bump("cabanas")


def festoon(f, corners, pole_h=320.0):
    """String-light poles at the (lx, ly) corners, sagging wires looped corner to corner, warm bulbs
    along each span (both wire points computed in the frame, so turned frames stay attached)."""
    tops = []
    for (lx, ly) in corners:
        f.cyl("string_pole", "black", lx, ly, -2.0, pole_h, 6.0)
        f.cyl("string_base", "dark_metal", lx, ly, -2.0, 5.0, 16.0)
        tops.append((lx, ly, pole_h - 5.0))
        bump("string poles")
    for i in range(len(tops)):
        ax, ay, az = tops[i]
        bx, by, bz = tops[(i + 1) % len(tops)]
        span = math.hypot(bx - ax, by - ay)
        sag = min(45.0, span * 0.03)
        pts = []
        for k in range(5):
            t = k / 4.0
            pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, az - sag * math.sin(math.pi * t)))
        for k in range(4):
            f.bar("string_wire", "black", pts[k][0], pts[k][1], pts[k][2], pts[k + 1][0], pts[k + 1][1], pts[k + 1][2], 1.6)
            bump("string wires")
        for t in (0.16, 0.34, 0.5, 0.66, 0.84):
            wx, wy = ax + (bx - ax) * t, ay + (by - ay) * t
            wz = az - sag * math.sin(math.pi * t)
            f.ell("string_bulb", "bulb_warm", wx, wy, wz - 10.0, 4.5, 4.5, 6.0)
            bump("string bulbs")


# ------------------------------------------------------------------ the restaurant pavilion
def restaurant_pavilion(f, rng, cx, cy, w, d, name, n_tables):
    """The open restaurant pavilion centred at (cx, cy), w along lx by d along ly, its long front
    facing the sea (-ly): white posts and beams, a layered roof with a black fascia and the club's
    lit name on the seaward fascia face, a serving counter with a back-bar shelf along the landward
    edge, dining tables with chairs that face them, pendant lamps, a ceiling fan and a MENU board."""
    hx, hy = w / 2.0, d / 2.0
    for a in (-hx + 30.0, hx - 30.0):
        for b in (-hy + 30.0, hy - 30.0):
            f.box("pav_foot", "black", cx + a, cy + b, 0.0, 4.0, 28.0, 28.0)
            f.box("pav_post", "white_paint", cx + a, cy + b, 4.0, 270.0, 14.0, 14.0)
    f.box("pav_beam", "white_paint", cx, cy - hy + 30.0, 252.0, 270.0, w - 20.0, 16.0)
    f.box("pav_beam", "white_paint", cx, cy + hy - 30.0, 252.0, 270.0, w - 20.0, 16.0)
    for sgn in (-1.0, 1.0):
        f.box("pav_beam_y", "white_paint", cx + sgn * (hx - 30.0), cy, 252.0, 270.0, 16.0, d - 44.0)
    # layered roof: recessed ceiling, white slab, black fascia proud of every edge, raised cap
    f.box("pav_ceiling", "cream", cx, cy, 258.0, 270.0, w - 60.0, d - 60.0)
    f.box("pav_roof", "white_panel", cx, cy, 270.0, 286.0, w + 60.0, d + 60.0)
    f.box("pav_fascia", "black", cx, cy - hy - 34.0, 262.0, 286.0, w + 68.0, 8.0)
    f.box("pav_fascia", "black", cx, cy + hy + 34.0, 262.0, 286.0, w + 68.0, 8.0)
    for sgn in (-1.0, 1.0):
        f.box("pav_fascia", "black", cx + sgn * (hx + 34.0), cy, 262.0, 286.0, 8.0, d + 52.0)
    f.box("pav_roofcap", "white_panel", cx, cy, 286.0, 296.0, w - 160.0, d - 160.0)
    f.box("pav_roofcap", "dark_metal", cx, cy, 296.0, 300.0, w - 120.0, d - 120.0)
    # lit name sign on the seaward fascia face: panel 3 cm proud of the fascia, text 3 cm in front
    # of the panel (seaward is -ly; at yaw 180 a seaward face takes text yaw offset -90, city_buses_r).
    size0 = 34.0
    plen = min(w - 60.0, len(name) * size0 * 0.74 + 70.0)
    size = min(size0, (plen - 40.0) / max(1.0, len(name) * 0.74))
    sign_ly = cy - hy - 42.0
    f.box("pav_sign_panel", "dark_metal", cx, sign_ly, 232.0, 268.0, plen, 6.0)
    for sgn in (-1.0, 1.0):
        f.box("pav_sign_bracket", "black", cx + sgn * (plen / 2.0 - 30.0), cy - hy - 38.0, 246.0, 262.0, 8.0, 10.0)
    f.text("pav_sign", name, cx, sign_ly - 6.0, 250.0, size, (255, 226, 180), yaw=-90.0)
    bump("pavilion signs")
    # serving counter along the landward edge: plinth, stone body, dark front panel on the sea face,
    # brass trim and foot rail, pale top with a till, bucket, glasses and fruit bowl
    counter_ly = cy + hy - 80.0
    f.box("counter_plinth", "black", cx, counter_ly, 0.0, 8.0, w - 150.0, 75.0)
    f.box("counter_body", "stone_white", cx, counter_ly, 8.0, 104.0, w - 160.0, 65.0)
    f.box("counter_front", "dark_metal", cx, counter_ly - 34.0, 16.0, 94.0, w - 190.0, 4.0)
    f.box("counter_trim", "brass", cx, counter_ly - 37.0, 88.0, 94.0, w - 190.0, 2.0)
    f.box("counter_top", "table_top", cx, counter_ly, 104.0, 112.0, w - 140.0, 85.0)
    f.rod("counter_footrail", "brass", cx, counter_ly - 58.0, 30.0, w - 240.0, 2.5, pitch=90.0)
    for dy in (-(w / 2.0 - 220.0), 0.0, (w / 2.0 - 220.0)):
        f.box("counter_rail_bracket", "brass", cx + dy, counter_ly - 44.0, 27.0, 33.0, 5.0, 36.0)
    f.box("counter_till", "dark_metal", cx - w / 2.0 + 170.0, counter_ly, 112.0, 134.0, 36.0, 30.0)
    f.box("counter_till_screen", "glow", cx - w / 2.0 + 170.0, counter_ly - 16.0, 134.0, 160.0, 34.0, 4.0)
    f.cyl("counter_bucket", "steel", cx + w / 2.0 - 180.0, counter_ly, 112.0, 132.0, 11.0)
    f.cyl("counter_bucket_rim", "steel", cx + w / 2.0 - 180.0, counter_ly, 132.0, 135.0, 12.0)
    bottle_on(f, cx + w / 2.0 - 180.0, counter_ly, 130.0, mk="glass_teal")
    for i, dy in enumerate((-14.0, 0.0, 14.0)):
        f.cyl("counter_glass", "glass_teal", cx + 60.0 + dy, counter_ly - 10.0, 112.0, 122.0 + i, 3.2)
    f.cyl("counter_bowl", "brass", cx + 160.0, counter_ly + 6.0, 112.0, 122.0, 12.0)
    for dx, dy in ((-4.0, 0.0), (4.0, -2.0), (0.0, 4.0)):
        f.ell("counter_fruit", "fruit", cx + 160.0 + dx, counter_ly + 6.0 + dy, 124.0, 5.0, 5.0, 5.0)
        bump("counter fruit")
    bottle_on(f, cx + 110.0, counter_ly + 8.0, 112.0, mk="bulb_amber")
    # back-bar shelf unit behind the counter, against the landward posts: warm glass back, two shelves
    shelf_ly = cy + hy - 25.0
    f.box("backbar_back", "warm_glass", cx, shelf_ly + 14.0, 108.0, 182.0, w - 220.0, 4.0)
    for sgn in (-1.0, 1.0):
        f.box("backbar_upright", "black", cx + sgn * (w / 2.0 - 120.0), shelf_ly, 100.0, 190.0, 10.0, 10.0)
    for shelf_z in (118.0, 162.0):
        f.box("backbar_shelf", "steel", cx, shelf_ly, shelf_z, shelf_z + 5.0, w - 220.0, 30.0)
        n = max(4, int((w - 260.0) / 64.0))
        for i in range(n):
            by = cx - (n - 1) * 32.0 + i * 64.0 + rng.uniform(-5.0, 5.0)
            bh = rng.uniform(24.0, 32.0)
            mk = ("glass_teal", "bottle_amber", "warm_glass")[(i + int(shelf_z)) % 3]
            f.cyl("backbar_bottle", mk, by, shelf_ly - 4.0, shelf_z + 5.0, shelf_z + 5.0 + bh, 3.4)
            f.cyl("backbar_bottle_neck", mk, by, shelf_ly - 4.0, shelf_z + 5.0 + bh, shelf_z + 13.0 + bh, 1.8)
    # pendant lamps over the counter front and one ceiling fan over the tables
    for dx in (-(w / 2.0 - 160.0), 0.0, (w / 2.0 - 160.0)):
        f.cyl("pav_pendant_rod", "black", cx + dx, counter_ly - 20.0, 196.0, 258.0, 1.6)
        f.ell("pav_pendant", "bulb_warm", cx + dx, counter_ly - 20.0, 186.0, 9.0, 9.0, 12.0)
    ceiling_fan(f, cx, cy - 30.0, 258.0)
    # dining tables in the pavilion's front half, a chair on each long side facing the table
    pitch = 250.0 if n_tables > 2 else 300.0
    for i in range(n_tables):
        tx = cx + (i - (n_tables - 1) / 2.0) * pitch
        ty = cy - hy + 120.0
        dining_table(f, tx, ty)
        chair(f, tx, ty - 82.0, 90.0)     # seaward chair, facing landward (+ly) at the table
        chair(f, tx, ty + 82.0, -90.0)    # landward chair, facing seaward (-ly) at the table
    # hanging MENU board from the front ceiling, east end, facing the sea
    mx = cx + hx - 130.0
    my = cy - hy + 44.0
    f.box("menu_board", "dark_metal", mx, my, 198.0, 244.0, 120.0, 5.0)
    for sgn in (-1.0, 1.0):
        f.cyl("menu_rod", "black", mx + sgn * 45.0, my, 244.0, 258.0, 1.5)
    f.text("menu", "MENU", mx, my - 6.0, 221.0, 17.0, (255, 226, 180), yaw=-90.0)
    bump("restaurant pavilions")
    bump("menus")
    f.light("pav_light", cx, cy, 230.0, 90.0, 1100.0)


# ------------------------------------------------------------------ the DJ deck and dance floor
def dj_deck(f, cx, cy, w, d):
    """The DJ deck platform centred at (cx, cy), w along lx by d along ly, its west (-lx) side
    facing the dance floor: a raised stone platform with three steps down on the dance side, a DJ
    booth with turntables facing the dance floor, speaker stacks at the dance-side corners with
    drivers on their -lx faces, and light posts with glowing heads at the far corners."""
    f.box("dj_platform", "stone", cx, cy, 0.0, 42.0, w, d)
    f.box("dj_platform_top", "dance_dark", cx, cy, 42.0, 48.0, w - 16.0, d - 16.0)
    # three steps down the dance side (-lx), centred on cy
    for k in range(3):
        f.box("dj_step", "stone_white", cx - w / 2.0 - 17.0 - 34.0 * k, cy, 0.0, 36.0 - 12.0 * k, 34.0, 180.0)
    # booth facing the dance floor
    bx = cx + w / 2.0 - 110.0 if w > 300.0 else cx + 20.0
    f.box("dj_booth", "dark_metal", bx, cy, 48.0, 150.0, 110.0, 240.0)
    f.box("dj_booth_front", "black", bx - 58.0, cy, 60.0, 138.0, 6.0, 220.0)
    f.box("dj_booth_led", "glow", bx - 62.0, cy, 128.0, 134.0, 3.0, 200.0)
    f.box("dj_booth_top", "table_top", bx, cy, 150.0, 158.0, 130.0, 260.0)
    f.box("dj_mixer", "black", bx, cy, 158.0, 168.0, 60.0, 90.0)
    for i, dy in enumerate((-30.0, 0.0, 30.0)):
        f.box("dj_mixer_pad", "glow", bx - 34.0, cy + dy, 162.0, 170.0, 8.0, 18.0)
    for sgn in (-1.0, 1.0):
        f.cyl("dj_turntable", "black", bx, cy + sgn * 78.0, 158.0, 164.0, 17.0)
        f.cyl("dj_turntable_label", "cream", bx, cy + sgn * 78.0, 164.0, 166.0, 6.0)
    # speaker stacks at the dance-side corners, drivers on the -lx faces
    for sgn in (-1.0, 1.0):
        sx = cx - w / 2.0 + 45.0
        sy = cy + sgn * (d / 2.0 - 60.0)
        f.box("speaker_stack", "black", sx, sy, 48.0, 208.0, 70.0, 90.0)
        f.box("speaker_grille", "dark_metal", sx - 38.0, sy, 60.0, 196.0, 6.0, 78.0)
        f.rod("speaker_woofer", "dance_dark", sx - 42.0, sy, 168.0, 8.0, 26.0, pitch=90.0)
        f.rod("speaker_woofer_cap", "steel", sx - 44.0, sy, 168.0, 6.0, 10.0, pitch=90.0)
        f.rod("speaker_tweeter", "steel", sx - 42.0, sy, 96.0, 8.0, 13.0, pitch=90.0)
        bump("speaker stacks")
    # light posts at the far corners with glowing heads aimed at the dance floor
    for sgn in (-1.0, 1.0):
        lx = cx + w / 2.0 - 32.0
        ly = cy + sgn * (d / 2.0 - 40.0)
        f.cyl("dj_light_pole", "black", lx, ly, 48.0, 300.0, 4.0)
        f.box("dj_light_head", "black", lx - 14.0, ly, 282.0, 306.0, 28.0, 40.0)
        f.box("dj_light_lens", "glow", lx - 30.0, ly, 288.0, 300.0, 4.0, 30.0)
    f.bar("dj_light_bar", "black", cx + w / 2.0 - 32.0, cy - (d / 2.0 - 40.0), 292.0,
          cx + w / 2.0 - 32.0, cy + (d / 2.0 - 40.0), 292.0, 4.0)
    bump("dj decks")
    f.light("dj_light", cx - 60.0, cy, 260.0, 70.0, 1000.0, (190, 210, 255))


def dance_floor(f, cx, cy, w, d):
    """A dark dance-floor mat with inset panels and a warm light strip round its edge, on the sand."""
    f.box("dance_mat", "dance_dark", cx, cy, 0.0, 3.0, w, d)
    nx = max(2, int(w / 160.0))
    ny = max(2, int(d / 160.0))
    for i in range(nx):
        for j in range(ny):
            px = cx - w / 2.0 + (i + 0.5) * w / nx
            py = cy - d / 2.0 + (j + 0.5) * d / ny
            f.box("dance_panel", "black", px, py, 3.0, 5.0, w / nx - 14.0, d / ny - 14.0)
    f.box("dance_strip", "glow", cx, cy - d / 2.0 + 3.0, 3.0, 6.0, w, 6.0)
    f.box("dance_strip", "glow", cx, cy + d / 2.0 - 3.0, 3.0, 6.0, w, 6.0)
    f.box("dance_strip", "glow", cx - w / 2.0 + 3.0, cy, 3.0, 6.0, 6.0, d - 12.0)
    f.box("dance_strip", "glow", cx + w / 2.0 - 3.0, cy, 3.0, 6.0, 6.0, d - 12.0)
    bump("dance floors")


# ------------------------------------------------------------------ one whole club
def build_club(clear, rng, name, spot):
    """One whole beach club on its own Batch. Raises on any builder error (the caller discards it).
    `spot` carries w, d (footprint) and the traced ground range; the deck top sits DECK_OVER over
    the highest ground under it. Layout in the frame (lx along shore, ly landward +): restaurant
    pavilion back-west, two cabanas back-centre, palm planters back-east, daybeds and umbrellas
    front-west, dance floor front-centre-east, DJ deck front-east facing it."""
    b = Batch()
    w, d = spot["w"], spot["d"]
    hw, hd = w / 2.0, d / 2.0
    full = w >= 2200.0
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"] + DECK_OVER, spot["yaw"])
    platform(b, f, spot["mn"], w, d)
    # --- back row: pavilion, cabanas, palm planters
    pav_w = 800.0 if full else 600.0
    pav_d = 420.0 if full else 360.0
    pav_cx = -hw + 30.0 + pav_w / 2.0
    pav_cy = hd - 250.0
    restaurant_pavilion(f, rng, pav_cx, pav_cy, pav_w, pav_d, name, 3 if full else 2)
    cab_cy = pav_cy
    cab_ax = pav_cx + pav_w / 2.0 + 60.0 + 170.0
    cabana(f, cab_ax, cab_cy, "teal")
    cab_bx = cab_ax + 400.0
    cabana(f, cab_bx, cab_cy, "coral", curtain_mk="teal")
    palm_ly = hd - 170.0
    palm1_x = cab_bx + 170.0 + 50.0 + 85.0
    palm_planter(f, rng, palm1_x, palm_ly)
    if full:
        palm_planter(f, rng, palm1_x + 260.0, palm_ly)
    shrub_planter(f, rng, -hw + 150.0, -60.0, along_lx=False)
    shrub_planter(f, rng, cab_bx + 270.0, 150.0 if full else 120.0, along_lx=False)
    # --- front row: daybeds with umbrellas between, dance floor, DJ deck
    n_beds = 3 if full else 2
    bed_ly = -hd + 220.0
    bed_xs = [-hw + 300.0 + i * 450.0 for i in range(n_beds)]
    for i, bx in enumerate(bed_xs):
        g = f.sub(bx, bed_ly, yaw=-90.0)     # feet toward the sea (-ly), head landward
        daybed_local(g, ("teal", "navy", "coral")[i % 3])
        if i + 1 < n_beds:
            umbrella(f, (bx + bed_xs[i + 1]) / 2.0, bed_ly, "cream" if i % 2 else "teal")
        side_table(f, bx + 150.0, bed_ly - 60.0)
    dj_w = 440.0 if full else 260.0
    dj_d = 400.0 if full else 340.0
    dj_cx = hw - 30.0 - dj_w / 2.0
    dj_cy = -hd + 270.0
    dj_deck(f, dj_cx, dj_cy, dj_w, dj_d)
    dance_w = 500.0 if full else 400.0
    dance_d = 400.0 if full else 340.0
    dance_cx = dj_cx - dj_w / 2.0 - 110.0 - dance_w / 2.0
    dance_cy = -hd + 290.0
    dance_floor(f, dance_cx, dance_cy, dance_w, dance_d)
    # --- dressing: festoon rectangle over the front area, ground lanterns, entrance sign, steps
    # east poles sit 170 in from the edge (not 80): on a compact club the DJ platform's landward
    # corner and its light heads would otherwise meet the pole and the side wire
    festoon(f, [(-hw + 80.0, -60.0), (hw - 170.0, -60.0), (hw - 170.0, -hd + 40.0), (-hw + 80.0, -hd + 40.0)])
    for lx_c in (-600.0, 0.0, 600.0):
        if abs(lx_c) < hw - 100.0:
            ground_lantern(f, lx_c, -hd + 55.0)
    sign_cx = cab_bx + 130.0
    sign_ly = hd - 30.0
    plen = 520.0 if full else 440.0
    for sgn in (-1.0, 1.0):
        f.box("sign_post", "stone", sign_cx + sgn * (plen / 2.0 + 15.0), sign_ly, -2.0, 150.0, 30.0, 30.0)
        f.box("sign_post_cap", "stone_white", sign_cx + sgn * (plen / 2.0 + 15.0), sign_ly, 150.0, 158.0, 36.0, 36.0)
    f.box("entrance_sign", "dark_metal", sign_cx, sign_ly, 62.0, 150.0, plen, 16.0)
    f.box("entrance_sign_trim", "glow", sign_cx, sign_ly + 9.0, 64.0, 70.0, plen - 20.0, 3.0)
    # landward face (+ly local = south world; text yaw offset +90 at frame yaw 180)
    f.text("entrance_name", name, sign_cx, sign_ly + 12.0, 108.0, 24.0, (255, 226, 180), yaw=90.0)
    bump("entrance signs")
    step_flight(clear, f, 0.0, hd + RIM, 0.0, 1.0, 360.0, MIN_DRY_Z, f"{name} landward steps")
    step_flight(clear, f, -hw + 400.0, -(hd + RIM), 0.0, -1.0, 400.0, MIN_DRY_Z, f"{name} seaward steps")
    f.light("club_light", 0.0, -100.0, 280.0, 60.0, 1200.0)
    bump("clubs")
    return b


# ------------------------------------------------------------------ ground scan and spot search
GROUND_WORDS = ("deck", "paving", "pave", "sand", "lawn", "court", "plinth", "pad", "lot", "ground",
                "landscape", "terrain", "walk", "plaza", "floor", "slab", "boardwalk", "stone",
                "marble", "inlay", "beach")
BLOCK_WORDS = ("water", "pool", "lagoon", "roof", "podium", "glass", "umb", "cabana", "canopy", "pergola",
               "pavilion", "gazebo", "wall", "rail", "sign", "house", "gar_slab", "rt_deck", "htl_", "villa_body",
               "villa_core", "bc_house", "sofa", "chair", "lounger", "daybed", "table", "bench",
               "fire", "fountain", "lamp", "stool", "dj_", "speaker", "curtain", "cushion", "pillow", "towel",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower", "topiary", "planter",
               "bar_counter", "bar_top", "bar_back", "counter", "road", "street", "avenue", "asphalt",
               "kerb", "curb", "lane", "junction", "crossing", "tram", "car_", "veh_", "rsrl", P)


def is_dry(label):
    """True when a traced hit names a surface a plinth may stand on (never water, a road, a roof
    or furniture)."""
    if label == "landscape":
        return True
    low = label.lower()
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in GROUND_WORDS)


def trace_point(x, y, ignore):
    """(z, actor label) of the first hit straight down at (x, y), past HLOD stand-ins; (None, '')
    on no hit. Own actors are never traced (they do not exist yet when searching)."""
    if _world[0] is None:
        _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(
            _world[0],
            unreal.Vector(x, y, 60000.0), unreal.Vector(x, y, -20000.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label()
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        if actor is not None and actor.get_class().get_name().startswith("Landscape"):
            return t[5].z, "landscape"
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def try_spot(clear, cx, cy, yaw, w, d, what):
    """A spot check in stages: shore bounds and the River Walk keep-out, 5 quick traces, then the
    full grid under the plinth, then Clearance.is_clear, then a cross-check against city_clear's
    own ground trace. Returns (mn, mx, aabb) or (None, reason)."""
    ahw = (w + 2 * RIM) / 2.0
    ahd = (d + 2 * RIM) / 2.0
    x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
    if x0 < SHORE_BOUNDS[0] or x1 > SHORE_BOUNDS[1] or y0 < SHORE_BOUNDS[2] or y1 > SHORE_BOUNDS[3]:
        return None, "footprint outside the north shore area"
    probes = [(cx, cy)]
    for dx, dy in ((ahw, ahd), (-ahw, ahd), (ahw, -ahd), (-ahw, -ahd)):
        probes.append(rel(cx, cy, yaw, dx, dy))
    if any(RWK.rw_keepout(px, py) for (px, py) in probes):
        return None, "inside the River Walk keep-out"
    quick = [(0.0, 0.0), (ahw - 200.0, ahd - 200.0), (-(ahw - 200.0), ahd - 200.0),
             (ahw - 200.0, -(ahd - 200.0)), (-(ahw - 200.0), -(ahd - 200.0))]
    qz = []
    for dx, dy in quick:
        wx, wy = rel(cx, cy, yaw, dx, dy)
        z, label = trace_point(wx, wy, [])
        if z is None:
            return None, "no ground under the plinth"
        if z <= MIN_DRY_Z:
            return None, f"at/below bay water under the plinth ({label} z {z:.0f})"
        if not is_dry(label):
            return None, f"water, roof, road or furniture under the plinth ({label})"
        if label.lower().startswith(BEACH_PREFIXES):
            return None, f"on a beach built by a beach-club job ({label})"
        qz.append(z)
    if max(qz) - min(qz) > MAX_RANGE + 100.0:
        return None, f"ground varies over {MAX_RANGE:.0f} cm"
    zs = []
    nx = max(3, int(round((w + 2 * RIM) / GRID)))
    ny = max(3, int(round((d + 2 * RIM) / GRID)))
    for i in range(nx + 1):
        for j in range(ny + 1):
            dx = -ahw + (w + 2 * RIM) * i / nx
            dy = -ahd + (d + 2 * RIM) * j / ny
            wx, wy = rel(cx, cy, yaw, dx, dy)
            z, label = trace_point(wx, wy, [])
            if z is None:
                return None, "no ground under the plinth"
            if z <= MIN_DRY_Z:
                return None, f"at/below bay water under the plinth ({label} z {z:.0f})"
            if not is_dry(label):
                return None, f"water, roof, road or furniture under the plinth ({label})"
            if label.lower().startswith(BEACH_PREFIXES):
                return None, f"on a beach built by a beach-club job ({label})"
            zs.append(z)
    mn, mx = min(zs), max(zs)
    if mx - mn > MAX_RANGE:
        return None, f"ground varies over {MAX_RANGE:.0f} cm"
    if not clear.is_clear(x0, x1, y0, y1, mn - PLINTH_BELOW - 20.0, mx + DECK_OVER + SITE_H,
                          margin=MARGIN, what=what):
        return None, "blocked (see Clearance log)"
    for dx, dy in quick:                       # stand on clear.ground, never on a guessed height
        wx, wy = rel(cx, cy, yaw, dx, dy)
        gz = clear.ground(wx, wy)
        if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
            return None, "city_clear ground disagrees with the scan"
    return (mn, mx, (x0, x1, y0, y1)), None


def water_probe_bay(cx, cy, yaw, d):
    """True when open bay water (a water hit at/below the surface) lies within 120 m seaward of
    the footprint: seaward is local -ly (toward the water on the north shore)."""
    r = math.radians(yaw)
    sx, sy = math.sin(r), -math.cos(r)        # world direction of local (0, -1)
    px, py = math.cos(r), math.sin(r)         # world direction of local (1, 0)
    base = d / 2.0
    for lat in (-1200.0, 0.0, 1200.0):
        for k in range(500, 12001, 1000):
            x = cx + sx * (base + k) + px * lat
            y = cy + sy * (base + k) + py * lat
            z, label = trace_point(x, y, [])
            if z is not None and (z <= BAY_WATER_Z + 8.0 or "water" in label.lower()):
                return True
    return False


def find_north_spots(clear, want, size, tally, avoid):
    """The first `want` accepted spots of footprint `size` on the north pad's natural shore
    (yaw 180: landward south, water probed to the north), scanning south to north, west to east,
    keeping `size[0] + 900` cm of centre distance from every spot already in `avoid`."""
    found = []
    w, d = size
    yaw = 180.0
    y_start = SHORE_BOUNDS[2] + d / 2.0 + RIM
    ys = []
    y = y_start
    while y <= NORTH_Y1:
        ys.append(y)
        y += 400.0
    xs = []
    x = NORTH_X[0]
    while x <= NORTH_X[1]:
        xs.append(x)
        x += 400.0
    taken = list(avoid)
    for cy in ys:
        for cx in xs:
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < w + 900.0 for s in taken):
                continue
            got, reason = try_spot(clear, cx, cy, yaw, w, d, "north shore club")
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            if not water_probe_bay(cx, cy, yaw, d):
                tally["no bay water within 120 m seaward"] = tally.get(
                    "no bay water within 120 m seaward", 0) + 1
                continue
            mn, mx, aabb = got
            spot = {"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                    "w": w, "d": d, "where": "north pad shore"}
            found.append(spot)
            taken.append(spot)
            if len(found) >= want:
                return found
    return found


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
    log(f"destroyed previous {P}* actors (this run only); nothing else is destroyed, moved or hidden")
    # allow_water: the north shore sits inside city_clear's coarse WATER plan rectangles; the dry
    # traces, the level check and the water probe in try_spot/water_probe_bay keep every piece on
    # dry land (beach_north_pad.py / par_beach_fire_pits.py precedent).
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    master = Batch()
    built = []
    tally_all = {}

    def fold_tally(tally):
        for k, v in tally.items():
            tally_all[k] = tally_all.get(k, 0) + v

    # Two full-size clubs first, then compact ones up to three in all (names taken in order).
    plan = []
    tally = {}
    full_spots = find_north_spots(clear, 2, SIZE_FULL, tally, [])
    for spot in full_spots:
        plan.append((NAMES[len(plan)], spot))
    fold_tally(tally)
    tally = {}
    if len(plan) < MAX_CLUBS:
        compact_spots = find_north_spots(clear, MAX_CLUBS - len(plan), SIZE_COMPACT, tally,
                                         [s for _, s in plan])
        for spot in compact_spots:
            plan.append((NAMES[len(plan)], spot))
        fold_tally(tally)
    log(f"spots found: {sum(1 for _, s in plan if s['w'] >= 2200.0)} full, "
        f"{sum(1 for _, s in plan if s['w'] < 2200.0)} compact (of {MAX_CLUBS} clubs wanted)")

    for name, spot in plan:
        got, reason = try_spot(clear, spot["cx"], spot["cy"], spot["yaw"], spot["w"], spot["d"], name)
        if got is None:
            log(f"skip {name}: spot no longer clear ({reason})")
            SKIPPED.append(name)
            continue
        mn, mx, aabb = got
        spot = dict(spot, mn=mn, mx=mx, aabb=aabb)
        rng = random.Random(788000 + int(abs(spot["cx"])) + int(abs(spot["cy"])))
        try:
            built_batch = build_club(clear, rng, name, spot)
        except Exception:  # noqa: BLE001
            log(f"builder failed for {name} (club discarded, nothing merged)\n{traceback.format_exc()}")
            SKIPPED.append(name)
            continue
        master.merge(built_batch)
        x0, x1, y0, y1 = aabb
        clear.claim(x0, x1, y0, y1, mn - PLINTH_BELOW - 20.0, mx + DECK_OVER + SITE_H)
        built.append((name, spot))
        log(f"built {name} ({'full' if spot['w'] >= 2200.0 else 'compact'}) at ({spot['cx']:.0f}, {spot['cy']:.0f}), "
            f"{spot['where']}, ground {mn:.0f}..{mx:.0f}, deck top {mx + DECK_OVER:.0f}")

    master.flush()
    log(f"clubs built: {len(built)} ({', '.join(n for n, _ in built) or 'none'})")
    if not built:
        log("ERROR: no club built; the north shore needs at least one fit - check the scan and skip lines above")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    if tally_all:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally_all.items())))
    for key in ("clubs", "restaurant pavilions", "pavilion signs", "menus", "cabanas", "daybeds",
                "umbrellas", "dj decks", "speaker stacks", "dance floors", "ceiling fans", "chairs",
                "dining tables", "entrance signs", "signs", "lights", "plinth decks", "sand beds",
                "step flights", "palm planters", "palms", "shrub planters", "shrubs", "lanterns",
                "string poles", "string wires", "string bulbs", "side tables", "bottles"):
        if COUNT.get(key):
            log(f"  {key}: {COUNT[key]}")
    log("nothing existing hidden, moved or removed; only pbcnx_* actors from the previous run were destroyed")


LOG_PATH = os.path.splitext(__file__)[0] + ".txt"
try:
    run()
except Exception:  # noqa: BLE001
    LOG.append("FATAL\n" + traceback.format_exc())
    print("FATAL\n" + traceback.format_exc())
with open(LOG_PATH, "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print(f"wrote {LOG_PATH}")
