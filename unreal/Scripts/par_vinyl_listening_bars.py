"""par_vinyl_listening_bars: vinyl listening bars (job 963).

SWARM.md job row 963, word for word:
"| 963 | `par_vinyl_listening_bars` | Vinyl listening bars: low-lit hi-fi bars with record walls, "
"big speakers and leather lounge seats | `pvlbx_` | `City/Paradise/VinylListeningBars` |  | open |"

Governing text (SWARM.md, the utopia rule and the Paradise-layer rules): add-only, your own
prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`,
and where that finds nothing usable skip the spot and log it. Invented names, no people, no
real brands, no browns on furniture, never Ryan's tower, never inside another job's footprint,
clear of every earlier job's pieces, off the River Walk keep-out and out of the bay water.
Every RULES.md pass holds. No final pass.

What it builds (label prefix pvlbx_, folder City/Paradise/VinylListeningBars; existing
materials and meshes only, no new assets, nothing hidden, nothing removed except its own
prefix):
- Up to three vinyl listening bars, one per district area (tried in order: Old Town, Uptown,
  the Arts District, Music Row, Fashion Row), on the first block whose interior fits a clear
  40 x 30 m site (flat traced land, clear of buildings, clear of the River Walk keep-out,
  never in bay water).
- Each bar: a paved pad with a kerb ring, a grass apron and a small record inlay at the
  entry; a low hall (dark stone end walls, a solid dark rear wall, a full-height glass front
  with slim black mullions, a deep roof slab with a lit name band) holding a record wall of
  lit shelves stacked with sleeves and spines, a hi-fi console with two turntables, a mixer
  and a valve amp with glowing meters, a pair of tall horn speakers on brass-trimmed stands,
  a long fluted bar with a back-lit bottle wall and kit stools, leather lounge chairs facing
  the speakers in pairs round low tables, a window banquette, and warm pendants; a terrace
  behind the glass with a pergola, lounge seats, a fire pit, planters, bollards and festoon
  lights; and a lit entry canopy with a two-sided blade sign carrying the bar's invented name.
  Repeated parts are instanced (one ISM actor per part); lights cast no shadows. No people,
  no real brands, no browns.

Run in the live editor (PC session only, in the Paradise wave):
    py "Scripts/par_vinyl_listening_bars.py"
Log: par_vinyl_listening_bars.txt next to this script. Safe to re-run: it destroys every
pvlbx_ actor first.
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
import city_plan as CP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pvlbx_"
FOLDER = "City/Paradise/VinylListeningBars"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SGM = SF + "MI/"
SG = "/Game/City/Signage/"
HT = "/Game/City/Hangout/Downtown/"
OT = "/Game/City/Hangout/OldTown/"
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "field": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "band": [LX + "M_Lifex_PaverBand", LX + "M_Lifex_PaverBorder"],
    "stone": [PLZ + "M_PLZ_Stone", PLZ + "M_PLZ_Concrete"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Black"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "marble": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete", SF + "M_SF_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "amber": [SF + "M_SF_Amber"],
    "paving": [SGM + "MI_SF_Paving", PD + "MI_ParkX_Pave"],
    "art_a": [SF + "M_SF_ArtA", SF + "M_SF_ArtB"],
    "art_b": [SF + "M_SF_ArtB", SF + "M_SF_ArtC"],
    "art_c": [SF + "M_SF_ArtC", SF + "M_SF_ArtA"],
    "cloth_a": [SF + "M_SF_ClothA"],
    "cloth_b": [SF + "M_SF_ClothB"],
    "cloth_c": [SF + "M_SF_ClothC"],
    "cloth_d": [SF + "M_SF_ClothD"],
    "plaster_navy": [SF + "M_SF_PlasterNavy"],
    "plaster_sage": [SF + "M_SF_PlasterSage"],
    "leather": [HT + "M_Hrtx_FabricSlate", LX + "M_Lifex_UmbNavy"],
    "leather_2": [LX + "M_Lifex_UmbNavy", HT + "M_Hrtx_FabricSlate"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "lamp_glow": [LX + "M_Lifex_LampGlow", LX + "M_Lifex_BulbWarm"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SF + "M_SF_DrumGlow"],
    "wire": [LX + "M_Lifex_Black", LX + "M_Lifex_Wire"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "candle": [LX + "M_Lifex_Candle"],
    "counter_glow": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
    "shelf_glow": [LX + "M_Lifex_ShelfGlow", LX + "M_Lifex_CounterGlow"],
    # the hangout kits' own materials, all on main
    "ht_steel": [HT + "M_Hrtx_Steel"],
    "ht_black": [HT + "M_Hrtx_BlackMetal"],
    "ht_stone": [HT + "M_Hrtx_StoneMid"],
    "ht_stone_pale": [HT + "M_Hrtx_StonePale"],
    "ht_dark": [HT + "M_Hrtx_DarkStone"],
    "ht_soil": [HT + "M_Hrtx_Soil"],
    "ht_flame": [HT + "M_Hrtx_Flame"],
    "ht_coal": [HT + "M_Hrtx_Coal"],
    "fabric_slate": [HT + "M_Hrtx_FabricSlate"],
    "bottle_amber": [HT + "M_Hrtx_BottleAmber"],
    "bottle_clear": [HT + "M_Hrtx_BottleClear"],
    "bottle_green": [HT + "M_Hrtx_BottleGreen"],
}
TEXT_MAT = SF + "M_SF_Text"

# Real Content meshes (each optional at run time: a missing one keeps the engine-shape build).
# The Old Town kit is authored facing +x with its pivot at the floor and one material slot per
# mesh; the downtown hangout kit is the same. Slots are overridden below so no piece keeps a
# brown.
MESHES = {
    "ot_sofa_body": OT + "SM_Hotx_sofa_body",
    "ot_sofa_cush": OT + "SM_Hotx_sofa_cush",
    "ot_sofa_pillow": OT + "SM_Hotx_sofa_pillow",
    "ot_sofa_legs": OT + "SM_Hotx_sofa_legs",
    "ot_chair_frame": OT + "SM_Hotx_chair_frame",
    "ot_chair_pad": OT + "SM_Hotx_chair_pad",
    "ot_stool_frame": OT + "SM_Hotx_stool_frame",
    "ot_stool_seat": OT + "SM_Hotx_stool_seat",
    "ot_table_top": OT + "SM_Hotx_dining_top",
    "ot_table_base": OT + "SM_Hotx_dining_base",
    "ot_bottle": OT + "SM_Hotx_bottle",
    "ot_bottle2": OT + "SM_Hotx_bottle2",
    "ot_goblet": OT + "SM_Hotx_goblet",
    "ot_candle": OT + "SM_Hotx_candle",
    "ot_candle_dish": OT + "SM_Hotx_candle_dish",
    "ot_planter_sq": OT + "SM_Hotx_planter_sq_stone",
    "ot_planter_sq_soil": OT + "SM_Hotx_planter_sq_soil",
    "ot_planter_sq_shrub": OT + "SM_Hotx_planter_sq_shrub",
    "ot_flower_w": OT + "SM_Hotx_flower_w",
    "ot_flower_r": OT + "SM_Hotx_flower_r",
    "ot_umb_pole": OT + "SM_Hotx_umb_pole",
    "ot_umb_canopy": OT + "SM_Hotx_umb_canopy_cream",
    "ot_festoon_post": OT + "SM_Hotx_festoon_post",
    "ot_lantern_post": OT + "SM_Hotx_lantern_post",
    "ot_lantern_glass": OT + "SM_Hotx_lantern_glass",
    "ht_lounge_frame": HT + "SM_Hrtx_LoungeFrame",
    "ht_lounge_fabric": HT + "SM_Hrtx_LoungeFabric",
    "ht_ctable_frame": HT + "SM_Hrtx_CtableFrame",
    "ht_ctable_top": HT + "SM_Hrtx_CtableTop",
    "ht_stool_metal": HT + "SM_Hrtx_StoolMetal",
    "ht_stool_seat": HT + "SM_Hrtx_StoolSeat",
    "ht_planter": HT + "SM_Hrtx_PlanterStone",
    "ht_planter_cope": HT + "SM_Hrtx_PlanterCope",
    "ht_planter_soil": HT + "SM_Hrtx_PlanterSoil",
    "ht_fire_bowl": HT + "SM_Hrtx_FireBowl",
    "ht_fire_rim": HT + "SM_Hrtx_FireRim",
    "ht_fire_coal": HT + "SM_Hrtx_FireCoal",
    "ht_fire_flame": HT + "SM_Hrtx_FireFlame",
    "ht_fire_logs": HT + "SM_Hrtx_FireLogs",
    "ht_bottle": HT + "SM_Hrtx_Bottle",
    "ht_bulb": HT + "SM_Hrtx_Bulb",
    "ht_sofa_frame": HT + "SM_Hrtx_SofaFrame",
    "ht_sofa_fabric": HT + "SM_Hrtx_SofaFabric",
    "ht_sofa_steel": HT + "SM_Hrtx_SofaSteel",
}
MESH_OK = {}
MESH_BB = {}

BAR_NAMES = ["The Wax Room", "Needle & Tone", "The B-Side", "Pressing Matters",
             "Runout Lounge", "Static & Velvet", "The Stylus", "Groove Cellar",
             "Side A", "Deadwax", "The Liner Note", "Hi-Fi Hideaway"]
BAR_STEMS = ["Wax", "Needle", "Groove", "Static", "Stylus", "Runout", "Pressing", "Vinyl", "Tone", "Cue"]
BAR_TAILS = ["Room", "Lounge", "Bar", "Listening Room", "Cellar", "Hideaway"]

# One bar per district area, tried in this order. "north" is Uptown, "west" the Arts District.
DISTRICT_ORDER = ["oldtown", "north", "west", "music", "fashion"]
SITE_W, SITE_D = 4000.0, 3000.0      # the lounge site inside a block (40 x 30 m)
FLAT_TOL = 300.0                     # max ground fall across a site
WATER_TOL = 5.0
MAX_BARS = 3
MAX_LIGHTS = 24
HALL_W, HALL_D, HALL_H = 2000.0, 1200.0, 400.0

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0, "ism": 0}
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials and meshes only, first choice first. A missing material stops the
    run before anything is destroyed (RULES.md checklist item 8); a missing optional mesh is
    logged and its engine-shape fallback is used."""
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
    M["text"] = unreal.load_asset(TEXT_MAT)
    for key, path in MESHES.items():
        MESH_OK[key] = bool(eal.does_asset_exist(path))
    missing = sorted(k for k, ok in MESH_OK.items() if not ok)
    log(f"materials: {len(M)} existing assets loaded, none created; kit meshes "
        f"{len(MESHES) - len(missing)}/{len(MESHES)} present"
        + (f" (missing: {', '.join(missing)}: engine-shape fallbacks)" if missing else ""))


def mesh_bb(key):
    """(min_x, max_x, min_y, max_y, min_z, max_z) of a kit mesh, cached."""
    if key not in MESH_BB:
        bb = unreal.load_asset(MESHES[key]).get_bounding_box()
        MESH_BB[key] = (float(bb.min.x), float(bb.max.x), float(bb.min.y), float(bb.max.y),
                        float(bb.min.z), float(bb.max.z))
    return MESH_BB[key]


def mesh_top(key, s=1.0):
    return mesh_bb(key)[5] * s


def mesh_span(key):
    b = mesh_bb(key)
    return max(1.0, b[1] - b[0], b[3] - b[2])


class Names:
    """Invented names that never run dry and never repeat (seeded, so a re-run matches)."""

    def __init__(self, pool, stems, tag):
        self.pool = list(pool)
        random.Random(OP.seed(tag + "-names")).shuffle(self.pool)
        self.stems = list(stems)
        self.rng = random.Random(OP.seed(tag + "-more"))
        self.used = set()

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        for _ in range(1000):
            n = f"The {self.rng.choice(self.stems)} {self.rng.choice(BAR_TAILS)}"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free name")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load: {mesh}")
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for m_ in comp.get_materials():
        if m_ is None or not hasattr(m_, "get_base_material"):
            continue
        base = m_.get_base_material()
        if base is None or base.get_path_name() in _flagged:
            continue
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "candle", "counter", "shelf",
             "amber", "flame", "bottle", "strip", "lamp")


class Batch:
    """Queues instances by (part label, mesh, material key, shadow), plus text signs and lights.
    flush() makes one ISM actor per queue. A bar builds into its own Batch, merged only when
    the whole bar succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t, shadow=True):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk, bool(shadow)), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0),
                  shadow=not any(w in mk for w in NO_SHADOW))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0),
                  shadow=not any(w in mk for w in NO_SHADOW))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0),
                  shadow=not any(w in mk for w in NO_SHADOW))

    def mesh(self, label, key, mk, x, y, z, yaw=0.0, s=1.0, sz=None, shadow=True):
        """One instance of a real Content mesh (mk None keeps the mesh's own material)."""
        if not MESH_OK.get(key):
            return False
        self._put(label, MESHES[key], mk, xform(x, y, z, yaw, 0.0, 0.0, s, s, s if sz is None else sz),
                  shadow=shadow)
        return True

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 195, 130)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mk, shadow), ts in sorted(
                self.q.items(), key=lambda kv: (kv[0][0], kv[0][1], str(kv[0][2]), kv[0][3])):
            tag = f"{SEQ['ism']:03d}"
            SEQ["ism"] += 1
            ism_actor(f"{label}_{mk or 'own'}_{mesh.rsplit('/', 1)[-1]}_{tag}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 = +x, 90 = +y)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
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
        log(f"  text alignment not set for {label}: {e}")
    try:
        c.set_editor_property("text_material", M["text"])
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (heights above the
    frame) unless *c (a centre height). World pieces are axis-aligned to the frame yaw."""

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
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, mk, lx, ly, z0, yaw=0.0, s=1.0, sz=None, shadow=True):
        x, y = self.world(lx, ly)
        return self.b.mesh(label, key, mk, x, y, self.oz + z0, self.yaw + yaw, s=s, sz=sz, shadow=shadow)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 195, 130)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ small parts
def planter(f, rng, lx, ly, z0):
    """A stone planter with soil, a clipped shrub and a ring of flowers (real kit meshes when
    present, a tightened engine-shape pot otherwise)."""
    if MESH_OK.get("ht_planter") and MESH_OK.get("ht_planter_cope") and MESH_OK.get("ht_planter_soil"):
        s = max(0.4, min(1.8, 88.0 / mesh_span("ht_planter")))
        f.mesh("pl_pot", "ht_planter", "ht_stone", lx, ly, z0, s=s)
        f.mesh("pl_cope", "ht_planter_cope", "ht_stone_pale", lx, ly, z0, s=s)
        f.mesh("pl_soil", "ht_planter_soil", "ht_soil", lx, ly, z0, s=s)
        rim = z0 + max(mesh_top("ht_planter", s), mesh_top("ht_planter_cope", s), mesh_top("ht_planter_soil", s))
        f.ell("pl_shrub", "shrub", lx, ly, rim + 24.0, 32.0, 32.0, 26.0)
        for k in range(6):
            x, y = rel(lx, ly, k * 60.0, 26.0 * s, 0.0)
            f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")), x, y,
                  rim + 4.0, 7.0, 7.0, 5.0)
    else:
        f.cyl("pl_plinth", "stone", lx, ly, z0 - 2.0, z0 + 8.0, 44.0)
        f.cyl("pl_body", "planter", lx, ly, z0 + 8.0, z0 + 62.0, 38.0)
        f.cyl("pl_lip", "planter", lx, ly, z0 + 62.0, z0 + 70.0, 42.0)
        f.cyl("pl_soil", "soil", lx, ly, z0 + 70.0, z0 + 72.0, 34.0)
        f.ell("pl_shrub", "shrub", lx, ly, z0 + 100.0, 34.0, 34.0, 28.0)
        for k in range(6):
            x, y = rel(lx, ly, k * 60.0, 26.0, 0.0)
            f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")), x, y,
                  z0 + 75.0, 7.0, 7.0, 5.0)
    bump("planters")


def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollards")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_socket", "black", p[0], p[1], p[2] - 1.5, 3.0, 1.6)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 8.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def table_lamp(f, lx, ly, z0):
    """A low table lamp: brass stem, glowing drum shade, warm bulb inside."""
    f.cyl("lamp_base", "brass", lx, ly, z0, z0 + 4.0, 10.0)
    f.cyl("lamp_stem", "brass", lx, ly, z0 + 4.0, z0 + 34.0, 1.8)
    f.cyl("lamp_shade", "lamp_glow", lx, ly, z0 + 34.0, z0 + 52.0, 13.0)
    f.cyl("lamp_cap", "black", lx, ly, z0 + 51.0, z0 + 55.0, 13.5)
    f.ell("lamp_bulb", "bulb_warm", lx, ly, z0 + 42.0, 3.0, 3.0, 4.0)
    bump("table lamps")


def low_table(f, lx, ly, z0, rng):
    """A low cocktail table with a candle and two glasses (real kit table when present)."""
    if MESH_OK.get("ht_ctable_frame") and MESH_OK.get("ht_ctable_top"):
        f.mesh("lot_frame", "ht_ctable_frame", "ht_black", lx, ly, z0)
        f.mesh("lot_top", "ht_ctable_top", "ht_stone_pale", lx, ly, z0)
        top = z0 + mesh_top("ht_ctable_top")
    else:
        f.cyl("lot_foot", "black", lx, ly, z0 - 2.0, z0 + 2.0, 26.0)
        f.cyl("lot_stem", "black", lx, ly, z0 + 2.0, z0 + 40.0, 4.0)
        f.cyl("lot_top", "stone", lx, ly, z0 + 40.0, z0 + 46.0, 44.0)
        f.cyl("lot_rim", "brass", lx, ly, z0 + 38.0, z0 + 41.0, 45.0)
        top = z0 + 46.0
    f.cyl("lot_candle", "candle", lx + 10.0, ly - 4.0, top, top + 12.0, 2.8)
    f.ell("lot_flame", "bulb_warm", lx + 10.0, ly - 4.0, top + 15.0, 1.8, 1.8, 2.8)
    for i in range(2):
        a = 140.0 + i * 80.0
        gx, gy = rel(lx, ly, a, 22.0, 0.0)
        f.cyl("lot_glass", "glass", gx, gy, top, top + 10.0, 3.0)
        f.cyl("lot_pour", "amber", gx, gy, top, top + 5.0, 2.2)
    bump("low tables")


def lounge_chair(f, lx, ly, z0, yaw=0.0):
    """A real kit lounge chair (frame + upholstery); the mesh faces +x, the script's chairs face
    +y at yaw 0, so the mesh gets yaw + 90."""
    if MESH_OK.get("ht_lounge_frame") and MESH_OK.get("ht_lounge_fabric"):
        f.mesh("chair_frame", "ht_lounge_frame", "ht_black", lx, ly, z0, yaw=yaw + 90.0)
        f.mesh("chair_fabric", "ht_lounge_fabric", "leather", lx, ly, z0, yaw=yaw + 90.0)
        bump("lounge chairs")
        return
    cf = f.sub(lx, ly, yaw + 90.0, z0)
    cf.box("chair_seat", "black", 0.0, 0.0, 38.0, 52.0, 76.0, 72.0)
    cf.box("chair_cushion", "leather", 0.0, 2.0, 52.0, 60.0, 64.0, 60.0)
    cf.box("chair_back", "black", 0.0, -36.0, 52.0, 116.0, 76.0, 14.0, pitch=-8.0)
    cf.box("chair_back_pad", "leather_2", 0.0, -29.0, 62.0, 106.0, 60.0, 9.0, pitch=-8.0)
    for sx in (-1.0, 1.0):
        cf.box("chair_arm", "black", sx * 41.0, 2.0, 52.0, 82.0, 12.0, 72.0)
        cf.box("chair_arm_top", "dark_metal", sx * 41.0, 2.0, 82.0, 88.0, 14.0, 74.0)
        for sy in (-26.0, 28.0):
            cf.cyl("chair_foot", "brass", sx * 34.0, sy, -2.0, 6.0, 3.0)
    bump("lounge chairs")


def chair_pair(f, lx, ly, z0, yaw, rng):
    """Two lounge chairs facing each other across a low table, with a lamp side table."""
    pf = f.sub(lx, ly, yaw, 0.0)
    d = 100.0
    lounge_chair(pf, 0.0, -d, z0, yaw=0.0)
    lounge_chair(pf, 0.0, d, z0, yaw=180.0)
    low_table(pf, 0.0, 0.0, z0, rng)
    sx, sy = pf.world(0.0, -d - 80.0)
    f.box("side_top", "stone", sx, sy, z0 + 44.0, z0 + 49.0, 44.0, 44.0)
    f.box("side_body", "black", sx, sy, z0 - 2.0, z0 + 43.8, 30.0, 30.0)
    f.box("side_trim", "brass", sx, sy, z0 + 40.0, z0 + 44.0, 32.0, 32.0)
    table_lamp(f, sx, sy, z0 + 49.0)
    bump("chair pairs")


def pendant(f, lx, ly, z0, ceil, n=3, spread=120.0):
    """A linear brass pendant: a ceiling rose, cords, brass shades and warm globes."""
    f.cyl("pd_canopy", "black", lx, ly, ceil - 5.0, ceil, 14.0)
    for i in range(n):
        bx = -spread * (n - 1) / 2.0 + i * spread
        f.cyl("pd_cord", "black", lx + bx, ly, z0 + 30.0, ceil - 5.0, 0.8)
        f.cyl("pd_shade", "brass", lx + bx, ly, z0, z0 + 30.0, 10.0)
        f.cyl("pd_cap", "black", lx + bx, ly, z0 - 2.0, z0, 9.0)
        f.ell("pd_bulb", "bulb_warm", lx + bx, ly, z0 - 8.0, 4.0, 4.0, 5.0)
    bump("pendants")


def art_frame(f, lx, ly, zc, yaw, w=90.0, h=60.0, mk="art_a"):
    """A framed art piece on a wall, its face toward the frame's +x (yaw picks the wall)."""
    af = f.sub(lx, ly, yaw, 0.0)
    af.box("art_frame", "brass", 0.0, 0.0, zc - h / 2.0 - 3.0, zc + h / 2.0 + 3.0, 3.0, w + 6.0)
    af.box("art_canvas", mk, 1.8, 0.0, zc - h / 2.0, zc + h / 2.0, 1.5, w)
    af.box("art_glow", "glow_warm", 3.5, 0.0, zc + h / 2.0 + 1.0, zc + h / 2.0 + 3.0, 1.5, w)
    bump("art frames")


def plant_tall(f, x, y, z0, rng):
    """A tall potted plant: stone pot, dark trunk and layered leafy crowns."""
    f.cyl("plnt_pot", "ht_stone", x, y, z0, z0 + 46.0, 38.0)
    f.cyl("plnt_rim", "ht_stone_pale", x, y, z0 + 46.0, z0 + 50.0, 41.0)
    f.cyl("plnt_soil", "ht_soil", x, y, z0 + 50.0, z0 + 52.0, 34.0)
    f.cyl("plnt_trunk", "wire", x, y, z0 + 52.0, z0 + 120.0, 2.2)
    for i in range(7):
        a = i * 51.4 + rng.uniform(-8.0, 8.0)
        px, py = rel(x, y, a, 14.0 + (i % 3) * 7.0, 0.0)
        f.ell("plnt_leaf", "shrub", px, py, z0 + 96.0 + (i % 4) * 20.0, 22.0, 22.0, 16.0)
    bump("tall plants")


# ------------------------------------------------------------------ vinyl parts
SLEEVE_MKS = ("art_a", "art_b", "art_c", "cloth_a", "cloth_b", "cloth_c", "cloth_d",
              "plaster_navy", "plaster_sage", "stone_white", "black", "brass")


def record_wall(f, lx, ly, z0, yaw, width=800.0, rng=None):
    """The record wall: a black back panel in a brass frame, four lit shelves stacked with
    face-on sleeves (two rows) and record spines (two rows), the shelves glowing underneath."""
    rng = rng or random.Random(11)
    wf = f.sub(lx, ly, yaw, z0)
    wf.box("rw_panel", "black", 0.0, 0.0, -2.0, 300.0, 26.0, width)
    for sz in (0.0, 298.0):
        wf.box("rw_frame", "brass", 2.0, 0.0, sz - 2.0, sz + 3.0, 30.0, width + 8.0)
    for sy in (-1.0, 1.0):
        wf.box("rw_post", "brass", 2.0, sy * (width / 2.0 + 3.0), 0.0, 300.0, 30.0, 6.0)
    rows = (58.0, 128.0, 198.0, 268.0)
    for ri, sz in enumerate(rows):
        wf.box("rw_shelf", "brass", 8.0, 0.0, sz - 3.0, sz, 22.0, width - 20.0)
        wf.box("rw_light", "shelf_glow", 9.5, 0.0, sz - 5.0, sz - 3.0, 18.0, width - 30.0)
        if ri in (0, 2):
            n = int((width - 60.0) // 33.0)
            for i in range(n):
                yy = -width / 2.0 + 33.0 + i * 33.0
                mk = rng.choice(SLEEVE_MKS)
                wf.box("rw_sleeve", mk, 15.0, yy, sz, sz + 30.0, 1.2, 30.0)
                if i and i % 6 == 0:
                    wf.box("rw_divider", "brass", 8.0, yy - 16.5, sz, sz + 30.0, 20.0, 1.5)
        else:
            n = int((width - 70.0) // 12.0)
            for i in range(n):
                yy = -width / 2.0 + 38.0 + i * 12.0
                if rng.random() < 0.08:
                    continue
                mk = rng.choice(SLEEVE_MKS)
                wf.box("rw_spine", mk, 14.0, yy, sz, sz + 29.0, 22.0, 3.0)
        for i in range(5):
            wf.box("rw_tab", "brass", 27.5, -width / 2.0 + 120.0 + i * 150.0, sz + 22.0, sz + 27.0, 1.0, 24.0)
        wf.box("rw_lip", "brass", 26.0, 0.0, sz, sz + 2.0, 2.0, width - 22.0)
    # two framed discs on display above the shelves
    for i, yy in enumerate((-width / 2.0 + 120.0, width / 2.0 - 120.0)):
        wf.rod("rw_disc", "black", 18.0, yy, 345.0, 1.2, 42.0, pitch=90.0)
        wf.rod("rw_disc_label", ("art_b" if i else "art_c"), 19.0, yy, 345.0, 1.0, 13.0, pitch=90.0)
        wf.box("rw_disc_ledge", "brass", 10.0, yy, 300.0, 303.0, 20.0, 90.0)
    bump("record walls")


def speaker(f, lx, ly, z0, yaw=0.0):
    """A tall hi-fi horn speaker: a black cabinet on a black stand with a brass plate, a big
    woofer with a brass ring, a stepped horn tweeter, a brass badge and a little valve amp on
    top with glowing tubes."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("spk_base", "black", 0.0, 0.0, -2.0, 3.0, 60.0, 50.0)
    sf.box("spk_base_trim", "brass", 0.0, 0.0, 3.0, 4.0, 56.0, 46.0)
    sf.box("spk_col", "dark_metal", 0.0, 0.0, 4.0, 40.0, 12.0, 12.0)
    sf.box("spk_plate", "brass", 0.0, 0.0, 40.0, 42.0, 44.0, 36.0)
    sf.box("spk_cab", "black", 0.0, 0.0, 42.0, 172.0, 50.0, 80.0)
    for sy in (-1.0, 1.0):
        sf.box("spk_side", "dark_metal", 0.0, sy * 40.0, 46.0, 168.0, 52.0, 3.0)
    sf.box("spk_top", "stone_dark", 0.0, 0.0, 172.0, 177.0, 52.0, 82.0)
    sf.box("spk_top_trim", "brass", 0.0, 0.0, 177.0, 179.0, 50.0, 78.0)
    # woofer (facing +x)
    sf.rod("spk_woof_ring", "brass", 26.0, 0.0, 95.0, 2.0, 22.0, pitch=90.0)
    sf.rod("spk_woof", "dark_metal", 28.0, 0.0, 95.0, 3.0, 19.0, pitch=90.0)
    sf.rod("spk_cone", "black", 30.5, 0.0, 95.0, 2.0, 14.0, pitch=90.0)
    sf.rod("spk_cone_in", "dark_metal", 32.0, 0.0, 95.0, 1.0, 8.0, pitch=90.0)
    sf.ell("spk_dust", "brass", 32.5, 0.0, 95.0, 1.5, 5.0, 5.0)
    # horn tweeter: a stepped flare
    sf.rod("spk_horn_mouth", "brass", 27.0, 0.0, 140.0, 2.0, 14.0, pitch=90.0)
    sf.rod("spk_horn_a", "dark_metal", 25.0, 0.0, 140.0, 3.0, 10.0, pitch=90.0)
    sf.rod("spk_horn_b", "black", 22.0, 0.0, 140.0, 4.0, 6.5, pitch=90.0)
    sf.rod("spk_horn_c", "dark_metal", 19.5, 0.0, 140.0, 2.0, 4.0, pitch=90.0)
    sf.box("spk_badge", "brass", 27.0, 0.0, 66.0, 72.0, 1.0, 22.0)
    # the little valve amp on top
    sf.box("spk_amp", "black", 0.0, 0.0, 179.0, 191.0, 34.0, 48.0)
    sf.box("spk_amp_face", "brass", 17.0, 0.0, 181.0, 189.0, 1.0, 44.0)
    for i in range(4):
        sf.cyl("spk_tube", "bulb_amber", -12.0 + i * 8.0, -12.0 + i * 8.0, 191.0, 199.0, 2.6)
        sf.ell("spk_tube_glow", "bulb_warm", -12.0 + i * 8.0, -12.0 + i * 8.0, 197.0, 1.8, 1.8, 3.0)
    bump("speakers")


def turntable(f, lx, ly, z0, yaw=0.0, label_mk="art_a"):
    """A turntable: black plinth with brass feet and trim, a platter, a record with a coloured
    label, a spindle and a tonearm with a counterweight."""
    tf = f.sub(lx, ly, yaw, z0)
    tf.box("tt_base", "black", 0.0, 0.0, 2.0, 10.0, 46.0, 40.0)
    tf.box("tt_trim", "brass", 0.0, 0.0, 10.0, 11.0, 44.0, 38.0)
    for sx in (-18.0, 18.0):
        for sy in (-15.0, 15.0):
            tf.cyl("tt_foot", "brass", sx, sy, 0.0, 2.0, 3.0)
    tf.cyl("tt_platter", "dark_metal", 0.0, 0.0, 11.0, 15.0, 17.0)
    tf.cyl("tt_slip", "black", 0.0, 0.0, 15.0, 15.6, 16.0)
    tf.cyl("tt_record", "black", 0.0, 0.0, 15.6, 16.2, 15.0)
    tf.cyl("tt_label", label_mk, 0.0, 0.0, 16.2, 16.5, 5.0)
    tf.cyl("tt_spindle", "steel", 0.0, 0.0, 16.5, 18.2, 0.6)
    tf.cyl("tt_pivot", "brass", -14.0, 14.0, 10.0, 19.0, 3.0)
    tf.rod("tt_arm", "steel", -8.0, 8.0, 17.0, 20.0, 0.7, yaw=-45.0, pitch=90.0)
    tf.cyl("tt_weight", "black", -16.0, 16.0, 15.0, 19.0, 2.5)
    tf.box("tt_cue", "brass", -10.0, 18.0, 11.0, 14.0, 6.0, 2.0)
    bump("turntables")


def mixer(f, lx, ly, z0, yaw=0.0):
    """A small DJ mixer: dark body, black face, brass faders and knobs, a glowing VU strip."""
    mf = f.sub(lx, ly, yaw, z0)
    mf.box("mx_body", "dark_metal", 0.0, 0.0, 0.0, 6.0, 50.0, 34.0)
    mf.box("mx_face", "black", 0.0, 0.0, 6.0, 7.0, 48.0, 32.0)
    for i in range(2):
        for k in range(3):
            mf.box("mx_fader", "brass", -9.0 + i * 18.0, -10.0 + k * 10.0, 7.0, 7.8, 2.0, 8.0)
    for i in range(4):
        mf.cyl("mx_knob", "brass", -15.0 + i * 10.0, 13.0, 7.0, 9.0, 1.8)
    mf.box("mx_meter_l", "glow_warm", -12.0, 2.0, 7.2, 9.7, 10.0, 1.5)
    mf.box("mx_meter_r", "glow_warm", 12.0, 2.0, 7.2, 9.7, 10.0, 1.5)
    bump("mixers")


def valve_amp(f, lx, ly, z0, yaw=0.0):
    """A valve amplifier: black case, brass fascia, four glowing tubes behind a vent, two warm
    VU windows and a row of brass knobs."""
    af = f.sub(lx, ly, yaw, z0)
    af.box("amp_body", "black", 0.0, 0.0, 0.0, 12.0, 40.0, 30.0)
    af.box("amp_face", "brass", 20.5, 0.0, 1.0, 11.0, 1.0, 28.0)
    for i in range(4):
        af.cyl("amp_tube", "bulb_amber", -12.0 + i * 8.0, -6.0, 12.0, 19.0, 2.2)
        af.ell("amp_tube_glow", "bulb_warm", -12.0 + i * 8.0, -6.0, 17.5, 1.6, 1.6, 2.6)
    for sy in (-6.0, 6.0):
        af.box("amp_meter", "glow_warm", 21.0, sy, 4.0, 8.0, 1.0, 7.0)
    for i in range(3):
        af.cyl("amp_knob", "brass", 21.5, -9.0 + i * 9.0, 9.0, 11.0, 1.5)
    bump("amps")


def hifi_console(f, lx, ly, z0, yaw=0.0, rng=None):
    """The listening console: an open-front credenza (black frame, brass legs, stone top) with
    a valve amp in the niche, two turntables and a mixer on top, a crate of records and
    headphones beside it."""
    rng = rng or random.Random(5)
    cf = f.sub(lx, ly, yaw, z0)
    W, D = 460.0, 76.0
    cf.box("con_bottom", "black", 0.0, 0.0, -2.0, 8.0, D, W)
    for sy in (-1.0, 1.0):
        cf.box("con_side", "black", 0.0, sy * (W / 2.0 - 8.0), 8.0, 76.0, D, 16.0)
    cf.box("con_back", "black", -D / 2.0 + 7.0, 0.0, 8.0, 76.0, 14.0, W - 32.0)
    cf.box("con_top", "marble", 0.0, 0.0, 76.0, 82.0, D + 4.0, W + 4.0)
    cf.box("con_top_edge", "brass", 0.0, 0.0, 82.0, 84.0, D + 2.0, W + 2.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cf.cyl("con_leg", "brass", sx * (D / 2.0 - 8.0), sy * (W / 2.0 - 14.0), -8.0, -2.0, 2.2)
    valve_amp(cf, -2.0, -120.0, 8.0, yaw=0.0)
    turntable(cf, 0.0, 110.0, 84.0, label_mk="art_a")
    turntable(cf, 0.0, -110.0, 84.0, label_mk="art_b")
    mixer(cf, 0.0, 0.0, 84.0)
    cf.box("con_slipmat", "cloth_b", 10.0, 165.0, 84.0, 84.6, 22.0, 22.0)
    cf.cyl("con_cable", "wire", -22.0, 80.0, 8.0, 76.0, 1.0)
    cf.cyl("con_cable2", "wire", -22.0, -70.0, 8.0, 76.0, 1.0)
    # a record crate on the floor beside the console, packed with sleeves
    cf.box("crate_bottom", "black", 80.0, 300.0, 0.0, 4.0, 40.0, 52.0)
    cf.box("crate_back", "black", 61.0, 300.0, 4.0, 34.0, 3.0, 52.0)
    for sy in (-1.0, 1.0):
        cf.box("crate_side", "black", 80.0, 300.0 + sy * 25.5, 4.0, 32.0, 40.0, 3.0)
    cf.box("crate_front", "brass", 99.0, 300.0, 12.0, 24.0, 2.0, 52.0)
    for i in range(10):
        cf.box("crate_sleeve", rng.choice(SLEEVE_MKS), 82.0, 300.0 - 22.0 + i * 4.6, 4.0, 32.0, 32.0, 0.8)
    # headphones on a brass stand on the top
    cf.cyl("hp_stand", "brass", -20.0, 180.0, 84.0, 106.0, 1.2)
    cf.box("hp_cup_l", "black", -20.0, 174.0, 96.0, 108.0, 5.0, 8.0)
    cf.box("hp_cup_r", "black", -20.0, 186.0, 96.0, 108.0, 5.0, 8.0)
    cf.box("hp_band_top", "black", -20.0, 180.0, 106.0, 109.0, 6.0, 15.0)
    cf.box("hp_band_l", "black", -20.0, 174.0, 103.0, 107.0, 5.0, 3.0)
    cf.box("hp_band_r", "black", -20.0, 186.0, 103.0, 107.0, 5.0, 3.0)
    bump("hi-fi consoles")


def bottle_wall(f, lx, ly, z0, yaw=0.0, width=700.0):
    """The back-lit bottle wall: black panel, amber glow backing, brass pilasters, glass
    shelves with light lines, and bottle rows (real bottle mesh when present)."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("bw_panel", "black", 0.0, -14.0, -2.0, 280.0, width, 28.0)
    bf.box("bw_back_glow", "counter_glow", 0.0, 0.5, 30.0, 250.0, width - 60.0, 1.5)
    for sx in (-1.0, 1.0):
        bf.box("bw_pilaster", "brass", sx * (width / 2.0 - 8.0), -1.0, 0.0, 252.0, 16.0, 5.0)
    rng_b = random.Random(47)
    for sz in (86.0, 156.0, 226.0):
        bf.box("bw_shelf", "glass", 0.0, 7.0, sz, sz + 3.0, width - 80.0, 16.0)
        bf.box("bw_shelf_light", "shelf_glow", 0.0, 6.0, sz - 4.0, sz - 2.0, width - 84.0, 2.0)
        n = 12
        for i in range(n):
            bx = -width / 2.0 + 70.0 + i * ((width - 140.0) / (n - 1))
            tall = rng_b.random() < 0.3
            h = (30.0 if tall else 20.0) + rng_b.choice((0.0, 3.0, 6.0))
            mk = rng_b.choice(("bottle_amber", "bottle_clear", "bottle_green"))
            if MESH_OK.get("ht_bottle"):
                s = max(0.3, min(2.0, h / max(1.0, mesh_top("ht_bottle"))))
                bf.mesh("bw_bottle", "ht_bottle", mk, bx, 8.0, sz + 3.0, s=s, shadow=False)
            else:
                bf.cyl("bw_bottle", mk, bx, 8.0, sz + 3.0, sz + 3.0 + h, 4.2)
                bf.cyl("bw_neck", mk, bx, 8.0, sz + 3.0 + h, sz + 7.0 + h, 1.6)
    bf.box("bw_frame_top", "brass", 0.0, 0.0, 252.0, 260.0, width - 40.0, 6.0)
    bump("bottle walls")


def bar_stool(f, lx, ly, z0):
    """A bar stool with its seat at a real bar height (76 cm), not the old 64."""
    if MESH_OK.get("ht_stool_seat") and MESH_OK.get("ht_stool_metal"):
        s = max(0.5, min(1.6, 76.0 / max(1.0, mesh_top("ht_stool_seat"))))
        f.mesh("bar_stool", "ht_stool_metal", "ht_black", lx, ly, z0, s=s)
        f.mesh("bar_stool_seat", "ht_stool_seat", "leather", lx, ly, z0, s=s)
    else:
        f.cyl("bar_stool", "dark_metal", lx, ly, z0 + 70.0, z0 + 76.0, 17.0)
        f.cyl("bar_stool_stem", "black", lx, ly, z0 - 2.0, z0 + 70.0, 2.6)
        f.cyl("bar_stool_foot", "brass", lx, ly, z0 + 12.0, z0 + 15.0, 14.0)
    bump("bar stools")


def lounge_bar(f, lx, ly, z0, yaw=0.0, width=600.0, ceil=400.0):
    """The long bar: a fluted counter with a bull-nosed stone top and brass foot rail, stools,
    the back-lit bottle wall behind it, and two warm pendants."""
    bf = f.sub(lx, ly, yaw, z0)
    W = width
    bf.box("bar_front", "stone_dark", 0.0, 0.0, -2.0, 108.0, W, 60.0)
    bf.box("bar_face_panel", "black", 0.0, 30.5, 10.0, 95.8, W - 40.0, 2.0)
    bf.box("bar_face_trim", "brass", 0.0, 31.0, 92.0, 96.0, W - 40.0, 2.5)
    for i in range(max(5, int(W // 50.0))):
        rx = -W / 2.0 + 30.0 + i * ((W - 60.0) / max(1, int(W // 50.0) - 1))
        bf.box("bar_reed", "brass", rx, 32.0, 10.2, 92.0, 4.0, 2.0)
    bf.box("bar_top", "stone", 0.0, 0.0, 108.0, 114.0, W + 20.0, 90.0)
    bf.rod("bar_nose", "stone", 0.0, 45.0, 111.0, W + 20.0, 3.0, pitch=90.0)
    bf.rod("bar_rail", "brass", 0.0, 36.0, 21.0, W - 20.0, 2.0, pitch=90.0)
    for rx in (-W / 2.0 + 80.0, 0.0, W / 2.0 - 80.0):
        bf.box("bar_rail_arm", "brass", rx, 33.0, 19.0, 23.0, 4.0, 8.0)
    bottle_wall(bf, 0.0, -190.0, 0.0, yaw=0.0, width=W)
    for i in range(5):
        sx = -W / 2.0 + 90.0 + i * ((W - 180.0) / 4.0)
        bar_stool(bf, sx, 110.0, 0.0)
    for i in range(3):
        gx = -W / 5.0 + i * (W / 5.0)
        bf.cyl("bar_glass", "glass", gx, 10.0, 114.0, 124.0, 3.2)
        bf.cyl("bar_pour", "amber", gx, 10.0, 114.0, 119.0, 2.2)
    for sx in (-W / 3.0, W / 3.0):
        bf.cyl("bar_cord", "black", sx, 0.0, 296.0, ceil - 6.0, 1.2)
        bf.cyl("bar_shade", "brass", sx, 0.0, 272.0, 301.0, 26.0)
        bf.cyl("bar_shade_cap", "black", sx, 0.0, 300.0, 304.0, 22.0)
        bf.ell("bar_bulb", "bulb_warm", sx, 0.0, 268.0, 4.5, 4.5, 6.5)
    bump("bar counters")


def banquette(f, cx, cy, z0, length=600.0):
    """A leather window banquette: a black plinth, a deep seat cushion, a padded back with a
    brass stitch line and a rolled top, facing -y (into the room)."""
    f.box("bnq_base", "black", cx, cy, z0 - 2.0, z0 + 38.0, length, 90.0)
    f.box("bnq_seat", "leather", cx, cy - 5.0, z0 + 38.0, z0 + 52.0, length - 4.0, 100.0)
    f.box("bnq_seat_edge", "brass", cx, cy - 55.0, z0 + 50.0, z0 + 51.8, length - 4.0, 2.0)
    f.box("bnq_back", "black", cx, cy + 52.0, z0 + 52.0, z0 + 120.0, length, 14.0)
    f.box("bnq_back_pad", "leather_2", cx, cy + 44.0, z0 + 52.2, z0 + 116.0, length - 8.0, 10.0)
    f.box("bnq_roll", "dark_metal", cx, cy + 52.0, z0 + 120.0, z0 + 126.0, length + 4.0, 18.0)
    for i in range(int(length // 120.0)):
        bx = cx - length / 2.0 + 60.0 + i * 120.0
        f.box("bnq_stitch", "brass", bx, cy + 38.5, z0 + 66.0, z0 + 68.0, 2.0, 1.0)
    bump("banquettes")


# ------------------------------------------------------------------ one bar
def hall(b, cx, cy, pz, bar_name, rng):
    """The listening hall: shell, record wall, console, speakers, bar, seats, ceiling."""
    f = Frame(b, cx, cy, pz, 0.0)
    W, D, H = HALL_W, HALL_D, HALL_H
    hw, hd = W / 2.0, D / 2.0
    # floor, rug, roof, ceiling
    f.box("hall_floor", "stone", 0.0, 0.0, -6.5, 0.5, W + 120.0, D + 120.0)
    f.box("hall_floor_in", "concrete", 0.0, 0.0, 0.5, 4.5, W, D)
    f.box("hall_rug", "black", -235.0, -90.0, 4.5, 6.0, 830.0, 820.0)
    for i, (dx, dy, sx, sy) in enumerate(((0.0, 410.0, 830.0, 10.0), (0.0, -410.0, 830.0, 10.0),
                                          (-415.0, 0.0, 10.0, 820.0), (415.0, 0.0, 10.0, 820.0))):
        dz = 0.1 if i >= 2 else 0.0
        f.box("hall_rug_trim", "brass", -235.0 + dx, -90.0 + dy, 6.0 + dz, 7.5 + dz, sx, sy)
    f.box("hall_roof", "concrete", 0.0, 0.0, H, H + 36.0, W + 160.0, D + 160.0)
    f.box("hall_roof_cap", "brass", 0.0, 0.0, H + 36.0, H + 40.0, W + 150.0, D + 150.0)
    # fascia ring only (a full slab here would bury the ceiling and its downlights)
    for sy in (-1.0, 1.0):
        f.box("hall_fascia", "black", 0.0, sy * ((D + 160.0) / 2.0 - 6.0), H - 30.0, H, W + 160.0, 12.0)
    for sx in (-1.0, 1.0):
        f.box("hall_fascia_end", "black", sx * ((W + 160.0) / 2.0 - 6.0), 0.0, H - 29.9, H + 0.1, 12.0, D + 160.0)
    f.box("hall_ceiling", "black", 0.0, 0.0, H - 6.0, H - 2.0, W - 140.0, D - 140.0)
    for bx in (-700.0, -350.0, 0.0, 350.0, 700.0):
        f.box("hall_beam", "dark_metal", bx, 0.0, H - 16.0, H - 6.0, 24.0, D - 140.0)
    for i in range(6):
        dx = -850.0 + i * 340.0
        for sy in (-1.0, 1.0):
            f.cyl("hall_downlight", "glow_warm", dx, sy * 400.0, H - 8.0, H - 6.0, 9.0)
    # end walls on black plinths, brass caps
    for sx in (-1.0, 1.0):
        f.box("hall_end_plinth", "black", sx * (hw - 30.0), 0.0, 4.0, 16.0, 64.0, D + 2.0)
        f.box("hall_end", "stone_dark", sx * (hw - 30.0), 0.0, 16.0, 358.0, 60.0, D)
        f.box("hall_end_cap", "brass", sx * (hw - 30.0), 0.0, 358.2, 372.2, 64.0, D + 4.0)
    # glass front (+y): sill, glass, head, mullions, warm interior panels, a terrace door
    gy = hd - 4.0
    f.box("hall_sill", "black", 0.0, gy, 4.0, 20.0, W - 120.0, 8.0)
    f.box("hall_glass", "glass", 0.0, gy, 20.0, H - 40.0, W - 120.0, 3.0)
    f.box("hall_head", "black", 0.0, gy, H - 40.0, H - 24.0, W - 120.0, 8.0)
    n = 9
    for i in range(n + 1):
        mx = -(W - 120.0) / 2.0 + i * ((W - 120.0) / n)
        f.box("hall_mull", "black", mx, gy, 18.0, H - 38.0, 10.0, 8.0)
        f.box("hall_mull_cap", "brass", mx, gy + 5.0, 18.0, H - 38.0, 6.0, 2.0)
    for i in range(n):
        bx = -(W - 120.0) / 2.0 + (i + 0.5) * ((W - 120.0) / n)
        f.box("hall_glow", "counter_glow", bx, gy - 24.0, 40.0, 300.0, 120.0, 1.5)
    # a terrace door read in the glass front (frame, threshold and pulls)
    f.box("ter_door_thresh", "dark_metal", -300.0, gy - 2.0, 0.0, 5.0, 300.0, 16.0)
    for dx in (-360.0, -240.0):
        f.box("ter_door_frame", "black", dx, gy - 1.5, 20.0, 290.0, 116.0, 5.0)
        f.box("ter_door_pull", "brass", dx + (40.0 if dx < -300.0 else -40.0), gy - 5.0, 110.0, 210.0, 4.0, 4.0)
    f.box("ter_door_post", "brass", -300.0, gy - 1.5, 20.0, 296.0, 4.0, 8.0)
    # the solid rear wall (-y) with the entry doors in the middle
    wy = -hd + 20.0
    for x0, x1 in ((-hw + 60.0, -230.0), (230.0, hw - 60.0)):
        f.box("hall_back", "stone_dark", (x0 + x1) / 2.0, wy, 4.0, 358.0, x1 - x0, 40.0)
        f.box("hall_back_cap", "brass", (x0 + x1) / 2.0, wy, 358.0, 372.0, x1 - x0, 44.0)
    f.box("hall_back_head", "stone_dark", 0.0, wy, 290.0, H - 28.0, 460.0, 40.0)
    # double glass entry doors, bedded into the wall opening, with brass posts and pulls
    for dx in (-115.0, 115.0):
        f.box("hall_door_frame", "black", dx, wy + 20.0, 4.0, 290.0, 226.0, 8.0)
        f.box("hall_door_glass", "glass", dx, wy + 18.0, 8.0, 286.0, 210.0, 3.0)
        f.box("hall_pull", "brass", dx - (60.0 if dx > 0 else -60.0), wy + 24.0, 110.0, 210.0, 4.0, 4.0)
    f.box("hall_door_post", "brass", 0.0, wy + 20.0, 4.0, 296.0, 4.0, 8.0)
    f.box("hall_door_thresh", "dark_metal", 0.0, wy + 20.0, 0.0, 5.0, 460.0, 14.0)
    # perimeter cove glow
    for sy in (-1.0, 1.0):
        f.box("hall_cove", "counter_glow", 0.0, sy * (hd - 52.0), 330.0, 334.0, W - 200.0, 1.0)
    # record wall on the west wall, console and speakers in front of it
    record_wall(f, -hw + 60.0, 0.0, 4.5, 0.0, width=800.0, rng=rng)
    hifi_console(f, -780.0, 0.0, 4.5, yaw=0.0, rng=rng)
    speaker(f, -800.0, 470.0, 4.5, yaw=-8.0)
    speaker(f, -800.0, -470.0, 4.5, yaw=8.0)
    # the bar along the east wall
    lounge_bar(f, 650.0, 0.0, 4.5, yaw=90.0, width=600.0, ceil=H)
    # listening row facing the speakers (west), with a long low table in front
    for yy in (-200.0, 0.0, 200.0):
        lounge_chair(f, -380.0, yy, 6.0, yaw=90.0)
    f.box("long_table_top", "stone", -540.0, 0.0, 44.0, 50.0, 46.0, 450.0)
    f.box("long_table_edge", "brass", -540.0, 0.0, 50.0, 52.0, 48.0, 454.0)
    for yy in (-200.0, 200.0):
        f.box("long_table_leg", "black", -540.0, yy, 4.0, 44.0, 8.0, 8.0)
    for yy in (-130.0, 130.0):
        f.cyl("long_candle", "candle", -540.0, yy, 52.0, 62.0, 2.6)
        f.ell("long_flame", "bulb_warm", -540.0, yy, 65.0, 1.6, 1.6, 2.6)
        f.cyl("long_glass", "glass", -520.0, yy + 20.0, 52.0, 60.0, 3.0)
    # a social pair near the glass and the window banquette
    chair_pair(f, 230.0, -250.0, 4.5, 0.0, rng)
    banquette(f, 200.0, 505.0, 4.5, length=560.0)
    for bx in (0.0, 200.0, 400.0):
        low_table(f, bx, 350.0, 4.5, rng)
    # art beside the entry and greenery in the corners
    art_frame(f, -600.0, -556.0, 240.0, 90.0, w=80.0, h=56.0, mk="art_b")
    art_frame(f, -400.0, -556.0, 240.0, 90.0, w=80.0, h=56.0, mk="art_c")
    plant_tall(f, 860.0, -480.0, 4.5, rng)
    plant_tall(f, -880.0, 540.0, 4.5, rng)
    # pendants over the console
    pendant(f, -780.0, 0.0, 330.0, H - 2.0, n=3, spread=90.0)
    # the lit name band on the glass front, read from the terrace
    f.box("hall_name_band", "glow_warm", 0.0, gy + 5.0, 322.0, 338.0, W - 500.0, 1.5)
    f.text("hall_name", bar_name, 0.0, gy + 7.0, 330.0, 26.0, (255, 236, 205), yaw=90.0)
    # three real lights (the rest is emissive)
    f.light("hall_light_console", -780.0, 0.0, 320.0, 200.0, 900.0, (255, 190, 120))
    f.light("hall_light_seat", -200.0, 0.0, 300.0, 160.0, 800.0, (255, 205, 145))
    f.light("hall_light_bar", 650.0, 0.0, 320.0, 200.0, 900.0, (255, 185, 115))
    bump("halls")


def terrace(b, cx, cy, pz, rng):
    """The terrace north of the hall: stone deck butted to the glass, a pergola, lounge seats,
    a fire pit, planters, bollards and festoon lights."""
    f = Frame(b, cx, cy, pz, 0.0)
    ty = 1100.0
    f.box("ter_stone", "stone", 0.0, ty, -2.0, 4.0, 3000.0, 740.0)
    f.box("ter_band", "band", 0.0, 750.0, 4.0, 6.0, 3000.0, 20.0)
    # pergola over the west half
    posts = []
    for px, py in ((-1300.0, 790.0), (300.0, 790.0), (-1300.0, 1430.0), (300.0, 1430.0)):
        f.cyl("ter_post", "black", px, py, 4.0, 459.0, 3.5)
        f.cyl("ter_cap", "brass", px, py, 455.0, 461.0, 5.0)
        posts.append((cx + px, cy + py, pz + 459.0))
    for py in (790.0, 1430.0):
        f.box("ter_beam", "dark_metal", -500.0, py, 452.0, 466.0, 1640.0, 10.0)
    for px in (-1300.0, 300.0):
        f.box("ter_beam_side", "dark_metal", px, 1100.0, 452.1, 466.1, 10.0, 650.0)
    for i in range(10):
        px = -1260.0 + i * 168.0
        f.box("ter_slat", "steel", px, 1100.0, 466.0, 472.0, 6.0, 650.0)
    bump("terrace posts", 4)
    festoon(b, posts[0][0], posts[0][1], posts[0][2] - 20.0, posts[1][0], posts[1][1], posts[1][2] - 20.0, sag=55.0)
    festoon(b, posts[2][0], posts[2][1], posts[2][2] - 20.0, posts[3][0], posts[3][1], posts[3][2] - 20.0, sag=55.0)
    # lounge seats under the pergola (kit sofa, two kit lounge chairs) and a fire pit east
    if MESH_OK.get("ht_sofa_frame") and MESH_OK.get("ht_sofa_fabric") and MESH_OK.get("ht_sofa_steel"):
        f.mesh("ter_sofa_frame", "ht_sofa_frame", "ht_black", -900.0, 980.0, 4.0, yaw=90.0)
        f.mesh("ter_sofa_fabric", "ht_sofa_fabric", "leather", -900.0, 980.0, 4.0, yaw=90.0)
        f.mesh("ter_sofa_steel", "ht_sofa_steel", "ht_steel", -900.0, 980.0, 4.0, yaw=90.0)
        bump("terrace sofas")
    else:
        f.box("ter_sofa_base", "black", -900.0, 980.0, 2.0, 40.0, 210.0, 80.0)
        f.box("ter_sofa_seat", "leather", -900.0, 980.0, 40.0, 52.0, 210.0, 80.0)
        f.box("ter_sofa_back", "black", -900.0, 1015.0, 52.0, 110.0, 210.0, 14.0)
        bump("terrace sofas")
    lounge_chair(f, -700.0, 1350.0, 4.0, yaw=180.0)
    lounge_chair(f, -450.0, 1350.0, 4.0, yaw=180.0)
    f.box("ter_ctable_top", "marble", -575.0, 1230.0, 44.0, 50.0, 120.0, 70.0)
    f.box("ter_ctable_leg", "black", -575.0, 1230.0, 4.0, 44.0, 12.0, 12.0)
    table_lamp(f, -575.0, 1230.0, 50.0)
    # fire pit
    if all(MESH_OK.get(k) for k in ("ht_fire_bowl", "ht_fire_rim", "ht_fire_coal", "ht_fire_flame")):
        s = max(0.4, min(1.6, 160.0 / mesh_span("ht_fire_bowl")))
        f.mesh("ter_fire_bowl", "ht_fire_bowl", "ht_dark", 800.0, 1120.0, 4.0, s=s)
        f.mesh("ter_fire_rim", "ht_fire_rim", "ht_stone", 800.0, 1120.0, 4.0, s=s)
        f.mesh("ter_fire_coal", "ht_fire_coal", "ht_coal", 800.0, 1120.0, 4.0, s=s)
        f.mesh("ter_fire_flame", "ht_fire_flame", "ht_flame", 800.0, 1120.0, 4.0, s=s, shadow=False)
        if MESH_OK.get("ht_fire_logs"):
            f.mesh("ter_fire_logs", "ht_fire_logs", "ht_coal", 800.0, 1120.0, 4.0, s=s)
    else:
        f.cyl("ter_fire_base", "stone", 800.0, 1120.0, 2.0, 10.0, 130.0)
        f.cyl("ter_fire_wall", "stone_dark", 800.0, 1120.0, 10.0, 52.0, 120.0)
        f.cyl("ter_fire_coals", "black", 800.0, 1120.0, 52.0, 58.0, 96.0)
        f.cyl("ter_fire_ember", "counter_glow", 800.0, 1120.0, 58.0, 62.0, 70.0)
        for k in range(5):
            a = k * 72.0
            fx, fy = rel(800.0, 1120.0, a, 34.0, 0.0)
            f.ell("ter_fire_flame", "bulb_amber", fx, fy, 72.0, 7.0, 7.0, 14.0)
    for k in range(4):
        a = 45.0 + k * 90.0
        bx, by = rel(800.0, 1120.0, a, 200.0, 0.0)
        f.boxc("ter_fire_seat", "dark_metal", bx, by, 46.0, 60.0, 60.0, 6.0, yaw=a)
        for sx in (-22.0, 22.0):
            ex, ey = rel(bx, by, a, 0.0, sx)
            f.box("ter_fire_seat_leg", "black", ex, ey, 4.0, 46.0, 5.0, 5.0)
    # planters and bollards
    for px, py in ((-1400.0, 780.0), (1400.0, 780.0), (-1400.0, 1400.0), (1400.0, 1400.0)):
        planter(f, rng, px, py, 4.0)
    for px in (-600.0, 0.0, 600.0):
        bollard(f, px, 770.0, 4.0)
    f.light("ter_light", 300.0, 1100.0, 320.0, 200.0, 1100.0, (255, 195, 130))
    bump("terraces")


def entry_canopy(f, lx, ly, z0, yaw, bar_name):
    """The lit entry canopy: two slim columns, a deep roof slab with a glowing edge, a lit
    name band, and a two-sided blade sign beside the walk."""
    cf = f.sub(lx, ly, yaw, z0)
    W, D, H = 900.0, 420.0, 320.0
    for sx in (-1.0, 1.0):
        cf.cyl("ent_col", "steel", sx * (W / 2.0 - 60.0), 0.0, -2.0, H, 12.0)
        cf.cyl("ent_foot", "dark_metal", sx * (W / 2.0 - 60.0), 0.0, -2.0, 10.0, 22.0)
        cf.cyl("ent_col_cap", "brass", sx * (W / 2.0 - 60.0), 0.0, H - 8.0, H, 14.0)
    cf.box("ent_roof", "concrete", 0.0, 0.0, H, H + 36.0, W, D)
    cf.box("ent_fascia", "black", 0.0, -D / 2.0 + 6.0, H - 56.0, H - 6.0, W, 12.0)
    cf.box("ent_glow", "glow_warm", 0.0, -D / 2.0 - 2.0, H - 50.0, H - 12.0, W - 100.0, 1.5)
    cf.text("ent_name", bar_name, 0.0, -D / 2.0 - 3.0, H - 31.0, 22.0, (255, 236, 205), yaw=-90.0)
    cf.box("ent_edge", "glow_warm", 0.0, -D / 2.0 + 2.0, H + 36.0, H + 40.0, W - 40.0, 4.0)
    # two-sided blade sign on two posts beside the walk approach: board wide in x, read along the walk
    bf = cf.sub(W / 2.0 + 260.0, -(D / 2.0 + 60.0))
    for sx in (-110.0, 110.0):
        bf.box("blade_post", "black", sx, 0.0, -2.0, 250.0, 10.0, 10.0)
    bf.box("blade_board", "black", 0.0, 0.0, 240.0, 320.0, 260.0, 10.0)
    for sy in (-1.0, 1.0):
        bf.box("blade_face", "glow_warm", 0.0, sy * 5.5, 248.0, 312.0, 246.0, 1.0)
        bf.text("blade_name", bar_name, 0.0, sy * 6.2, 280.0, 18.0, (255, 236, 205), yaw=sy * 90.0)
    bump("entry canopies")


def build_bar(b, cx, cy, pz, bar_name, rng):
    """The whole bar on its pad frame (axis-aligned, centre cx, cy, pad top pz)."""
    f = Frame(b, cx, cy, pz, 0.0)
    hall(b, cx, cy - 150.0, pz, bar_name, rng)
    terrace(b, cx, cy - 150.0, pz, rng)
    # entry walk south of the hall, laid on the pad paving (a paver band, not a buried slab)
    f.box("ent_walk", "paving", 0.0, -1075.0, 0.0, 1.5, 760.0, 650.0)
    f.box("ent_walk_edge", "band", 0.0, -1400.0, 1.5, 3.0, 760.0, 30.0)
    entry_canopy(f, -100.0, -960.0, 0.0, 0.0, bar_name)
    for px in (-720.0, 720.0):
        planter(f, rng, px, -1050.0, 0.0)
    # a record inlay in the entry paving: a dark disc, a brass ring, a pale label and the hole
    f.cyl("inlay_disc", "stone_dark", 0.0, -1100.0, 1.5, 2.0, 260.0)
    f.cyl("inlay_ring", "brass", 0.0, -1100.0, 2.0, 2.5, 262.0)
    f.cyl("inlay_label", "marble", 0.0, -1100.0, 2.5, 2.8, 80.0)
    f.cyl("inlay_hole", "black", 0.0, -1100.0, 2.8, 3.0, 8.0)
    # lawn edging and planting round the pad
    for px, py in ((-1600.0, 1100.0), (1600.0, 1100.0), (-1600.0, -1100.0), (1600.0, -1100.0)):
        planter(f, rng, px, py, 0.0)
    for px, py in ((-650.0, -800.0), (650.0, -800.0), (-650.0, -1250.0), (650.0, -1250.0)):
        bollard(f, px, py, 0.0)
    f.light("ent_light", -100.0, -960.0, 380.0, 200.0, 1100.0, (255, 195, 130))
    bump("bar sites")


def pad(b, cx, cy, gz, zbase, hw, hd):
    """The bar's ground: a paved pad with a kerb ring and a grass apron outside it.
    gz is the highest traced ground, zbase the lowest minus a margin. Returns the pad top."""
    def blk(label, mk, x0, x1, y0, y1, z0, z1):
        """An axis-aligned block from its two corners (Batch takes a centre z, so never pass z0/z1 raw)."""
        b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
              abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))

    gx, gd = hw + 300.0, hd + 300.0
    for (x0, x1, y0, y1) in ((cx - gx, cx + gx, cy + hd + 30.0, cy + gd),
                            (cx - gx, cx + gx, cy - gd, cy - hd - 30.0),
                            (cx - gx, cx - hw - 30.0, cy - hd - 30.0, cy + hd + 30.0),
                            (cx + hw + 30.0, cx + gx, cy - hd - 30.0, cy + hd + 30.0)):
        blk("grass_soil", "soil", x0, x1, y0, y1, zbase, gz + 4.0)
        blk("grass_top", "grass", x0, x1, y0, y1, gz + 4.0, gz + 10.0)
    blk("pad_body", "soil", cx - hw, cx + hw, cy - hd, cy + hd, zbase, gz + 10.0)
    blk("pad_bed", "stone_dark", cx - hw, cx + hw, cy - hd, cy + hd, gz + 10.0, gz + 15.0)
    tile = 400.0
    nx = int(2 * hw // tile)
    ny = int(2 * hd // tile)
    for ix in range(nx):
        for iy in range(ny):
            tx = cx - hw + (ix + 0.5) * tile
            ty = cy - hd + (iy + 0.5) * tile
            h = (ix * 7 + iy * 13 + ix * iy) % 23
            mk = "stone_white" if h == 0 else ("field" if h in (5, 17) else "pave")
            blk("pad_tile", mk, tx - tile / 2.0 + 0.5, tx + tile / 2.0 - 0.5,
                ty - tile / 2.0 + 0.5, ty + tile / 2.0 - 0.5, gz + 15.0, gz + 16.5)
    for i, (mx, my, sx, sy) in enumerate(((cx, cy + hd + 15.0, 2 * hw + 60.0, 30.0),
                                         (cx, cy - hd - 15.0, 2 * hw + 60.0, 30.0),
                                         (cx - hw - 15.0, cy, 30.0, 2 * hd),
                                         (cx + hw + 15.0, cy, 30.0, 2 * hd))):
        # the side runs sit 2 mm higher so the corner overlaps never share a top face
        dz = 0.2 if i >= 2 else 0.0
        blk("kerb_base", "kerb", mx - sx / 2.0, mx + sx / 2.0, my - sy / 2.0, my + sy / 2.0,
            zbase, gz + 12.0 + dz)
        blk("kerb_cap", "kerb", mx - (sx + 4.0) / 2.0, mx + (sx + 4.0) / 2.0,
            my - (sy + 4.0) / 2.0, my + (sy + 4.0) / 2.0, gz + 12.0 + dz, gz + 18.5 + dz)
    return gz + 16.5


def candidate_spots(x0, x1, y0, y1, hw, hd):
    """Where inside a block to try the site: the centre first, then pulled toward each edge."""
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    mx = max(0.0, (x1 - x0) / 2.0 - hw - 800.0)
    my = max(0.0, (y1 - y0) / 2.0 - hd - 800.0)
    out = [(cx, cy)]
    for dx, dy in ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)):
        q = (cx + dx * mx * 0.72, cy + dy * my * 0.72)
        if all(abs(q[0] - o[0]) > 1.0 or abs(q[1] - o[1]) > 1.0 for o in out):
            out.append(q)
    return out


def try_block(b, clear, block, district, bar_name, rng):
    """Try a few spots in the block for a bar site. Returns the bar centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    for (cx, cy) in candidate_spots(x0, x1, y0, y1, hw, hd):
        gx, gd = hw + 300.0, hd + 300.0
        if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
                or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
            continue
        if any(keepout(qx, qy) for qx, qy in ((cx - hw, cy - hd), (cx + hw, cy - hd),
                                             (cx - hw, cy + hd), (cx + hw, cy + hd), (cx, cy))):
            log(f"skip {block} ({district}) at ({cx:.0f}, {cy:.0f}): inside the River Walk keep-out")
            continue
        pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
               (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd),
               (cx - hw - 300.0, cy - hd - 300.0), (cx + hw + 300.0, cy - hd - 300.0),
               (cx - hw - 300.0, cy + hd + 300.0), (cx + hw + 300.0, cy + hd + 300.0)]
        zs = []
        wet = False
        for (qx, qy) in pts:
            z = land(clear, qx, qy)
            if z is None:
                wet = True
                break
            zs.append(z)
        if wet:
            log(f"skip {block} ({district}) at ({cx:.0f}, {cy:.0f}): no land (water or nothing under it)")
            continue
        if max(zs) - min(zs) > FLAT_TOL:
            log(f"skip {block} ({district}) at ({cx:.0f}, {cy:.0f}): ground varies "
                f"{max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
            continue
        gz = max(zs)
        zbase = min(zs) - 40.0
        if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, zbase, gz + 700.0,
                              what=f"vinyl bar {block} ({district})"):
            continue
        local = Batch()
        snap = dict(COUNT)
        try:
            pz = pad(local, cx, cy, gz, zbase, hw, hd)
            build_bar(local, cx, cy, pz, bar_name, rng)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"bar FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            continue
        clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, zbase, gz + 700.0)
        b.merge(local)
        log(f"built {bar_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f}, base {zbase:.0f})")
        return (cx, cy)
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    bar_names = Names(BAR_NAMES, BAR_STEMS, "pvlbx-bar")
    built = []

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_BARS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pvlbx-" + block))
            name = bar_names.pop()
            at = try_block(batch, clear, block, district, name, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a vinyl bar")

    batch.flush()
    log(f"vinyl bars built: {len(built)}/{MAX_BARS} " +
        (", ".join(f"{b} ({d})" for d, b, _, _ in built) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
