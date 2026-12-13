"""par_jazz_clubs: Jazz and piano clubs in Old Town, Uptown and the Arts District (job 550).

SWARM.md job row 550, word for word:
"| 550 | `par_jazz_clubs` | Jazz and piano clubs in Old Town, Uptown and the Arts District: a low stage, a grand piano, velvet booths, a long bar, warm lamps, a street-side terrace | `pjzx_` | `City/Paradise/JazzClubs` |  | open |"

Photoreal pass (job 593, edits this script in place, same prefix and folder): real project meshes
where the kit has one (the Old Town lounge/bar kit for the banquettes, bar counter and back-bar,
bistro chairs, stools, dining tables, planters, festoon posts, lanterns, umbrellas, bottles and
goblets; F89 globe pendants over the bar; the palm and shrub meshes), warm lit glass with a real
interior instead of a glow plane (solid rear wall, ceiling with a warm cove and downlights, framed
art, sconces), real thickness on every counter, table, stage and kerb (marble tops with brass
nosings, a proper kerb height), and no browns (every furniture kit slot re-materialled to stone,
velvet, brass or dark metal). Bugs fixed in the same pass: the pad kerb stood 25 cm proud of the paving,
the stage ran into the west wall, booth cushions cut into the booth back, the booth rug missed one
booth, pendant cords stopped 36 cm under the roof, the host stand floated 3 cm, and the hall's
"dark rear wall" was glass on both sides (the docstring and the build disagreed).

Governing text (SWARM.md, "Utopia nights out (550-569, Dec 13)" and the utopia rule): add-only,
your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, and where that finds nothing usable skip the spot and log it. Invented
names, no people, no real brands, no browns on furniture, never Ryan's tower, never inside
another job's footprint, and keep clear of every earlier paradise and hangout job's pieces
(read their prefixes at run time). 551, 562 and 569 sit on sand only and never cut a beach
from 318-323. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check
by another AI family). No final pass.

What it builds (label prefix pjzx_, folder City/Paradise/JazzClubs; existing materials and kit
meshes only - engine shapes where the kit has none - no new assets, nothing hidden, nothing
removed except its own prefix):
- Up to three jazz clubs, one per district area (tried in order: oldtown ring-2 blocks,
  uptown ring-1 "north" blocks, arts ring-1 "west" blocks), on the first block whose
  interior fits a clear 42 x 42 m site (flat traced land, clear of buildings, clear of the
  River Walk keep-out, never in bay water).
- Each club: a stone pad with a low kerb ring and grass apron; a low hall (cream render end
  walls, dark slatted rear wall with art and sconces, full-height glass front with slim black
  mullions and a transom, deep roof slab with a lit name band); a ceiling with a warm cove,
  beams and downlights; a low stage with a black grand piano, an upright bass, a jazz kit, a
  mic and a music stand under warm cans; a long marble-topped bar with a mirrored, lit
  back-bar and bottles, kit stools and globe pendants; two velvet booths on the rear wall
  (kit banquettes, marble tables, candles and pendants); a dance floor; a street-side terrace
  with cafe sets under umbrellas, hedge planters, heaters, lanterns, bollards and festoon
  lights; a cantilevered entry canopy; and a lit blade sign carrying the club's invented name.
  Repeated parts are instanced (one ISM actor per part); lights cast no shadows. No people,
  no real brands.

Run in the live editor (PC session only, after the districts it sits between):
    py "Scripts/par_jazz_clubs.py"
Log: par_jazz_clubs.txt next to this script. Safe to re-run: it destroys every pjzx_ actor first.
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

P = "pjzx_"
FOLDER = "City/Paradise/JazzClubs"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SGM = SF + "MI/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
SH = "/Game/City/Shops/"
V2 = "/Game/Floors89/V2/"
OT = "/Game/City/Hangout/OldTown/"
EXT = "/Game/Exterior/Props/"
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "field": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "band": [LX + "M_Lifex_PaverBand", LX + "M_Lifex_PaverBorder"],
    "border": [LX + "M_Lifex_PaverBorder", PD + "MI_ParkX_Kerb"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Black"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "marble": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete", SF + "M_SF_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "warm_glass": [SH + "M_SHOP_WarmGlass", SF + "M_SF_Glass"],
    "mirror": ["/Game/Bay/East/Infill/M_Neix_Mirror", SF + "M_SF_Glass"],
    "int_dark": [SF + "M_SF_IntDark", LX + "M_Lifex_Black"],
    "paving": [SGM + "MI_SF_Paving", PD + "MI_ParkX_Pave"],
    "art_a": [SF + "M_SF_ArtA", SF + "M_SF_ArtB"],
    "art_b": [SF + "M_SF_ArtB", SF + "M_SF_ArtA"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "lamp_glow": [LX + "M_Lifex_LampGlow", LX + "M_Lifex_BulbWarm"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SF + "M_SF_DrumGlow"],
    "warm_strip": [SF + "M_SF_WarmStrip", SG + "M_SGN_GlowWarm"],
    "wire": [LX + "M_Lifex_Black", LX + "M_Lifex_Wire"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "velvet_green": [SF + "M_SF_ClothC", SF + "M_SF_PlasterSage"],
    "velvet_navy": [SF + "M_SF_PlasterNavy", SF + "M_SF_ClothA"],
    "velvet_plum": [SF + "M_SF_ClothB"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "candle": [LX + "M_Lifex_Candle"],
    "counter_glow": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
}
TEXT_MAT = SF + "M_SF_Text"

# Real kit meshes (each optional at run time: a missing one keeps the engine-shape build as
# fallback). The Old Town hangout kit is one material slot per mesh, authored facing +x with its
# pivot at the floor (hang_oldtown.py); its slots are overridden here so no piece keeps a brown.
REAL = {
    # lounge seating and tables
    "sofa_body": (OT + "SM_Hotx_sofa_body", ["velvet_plum"]),
    "sofa_cush": (OT + "SM_Hotx_sofa_cush", ["velvet_navy"]),
    "sofa_pillow": (OT + "SM_Hotx_sofa_pillow", ["fabric_cream"]),
    "sofa_legs": (OT + "SM_Hotx_sofa_legs", ["dark_metal"]),
    "chair_frame": (OT + "SM_Hotx_chair_frame", ["dark_metal"]),
    "chair_pad": (OT + "SM_Hotx_chair_pad", ["fabric_sage"]),
    "stool_frame": (OT + "SM_Hotx_stool_frame", ["dark_metal"]),
    "stool_seat": (OT + "SM_Hotx_stool_seat", ["velvet_plum"]),
    "dining_top": (OT + "SM_Hotx_dining_top", ["marble"]),
    "dining_base": (OT + "SM_Hotx_dining_base", ["dark_metal"]),
    # the long bar, its back-bar and what stands on them
    "counter_stone": (OT + "SM_Hotx_counter500_stone", ["stone"]),
    "counter_top": (OT + "SM_Hotx_counter500_top", ["marble"]),
    "counter_dark": (OT + "SM_Hotx_counter500_dark", ["dark_metal"]),
    "counter_brass": (OT + "SM_Hotx_counter500_brass", ["brass"]),
    "backbar_dark": (OT + "SM_Hotx_backbar700_dark", ["dark_metal"]),
    "backbar_shelf": (OT + "SM_Hotx_backbar700_shelf", ["marble"]),
    "bottle": (OT + "SM_Hotx_bottle", ["bottle"]),
    "bottle2": (OT + "SM_Hotx_bottle2", ["bottle"]),
    "goblet": (OT + "SM_Hotx_goblet", ["glass"]),
    "candle": (OT + "SM_Hotx_candle", ["candle"]),
    "candle_dish": (OT + "SM_Hotx_candle_dish", ["brass"]),
    # outside
    "planter_sq": (OT + "SM_Hotx_planter_sq_stone", ["planter"]),
    "planter_sq_soil": (OT + "SM_Hotx_planter_sq_soil", ["soil"]),
    "planter_sq_shrub": (OT + "SM_Hotx_planter_sq_shrub", ["shrub"]),
    "planter_long": (OT + "SM_Hotx_planter_long_stone", ["planter"]),
    "planter_long_soil": (OT + "SM_Hotx_planter_long_soil", ["soil"]),
    "planter_long_shrub": (OT + "SM_Hotx_planter_long_shrub", ["shrub"]),
    "round_planter": (LX + "SM_Lifex_RoundPlanter", ["planter"]),
    "flower_w": (OT + "SM_Hotx_flower_w", ["flower_white"]),
    "flower_r": (OT + "SM_Hotx_flower_r", ["flower_red"]),
    "umb_pole": (OT + "SM_Hotx_umb_pole", ["dark_metal"]),
    "umb_canopy": (OT + "SM_Hotx_umb_canopy_cream", ["fabric_cream"]),
    "festoon_post": (OT + "SM_Hotx_festoon_post", ["dark_metal"]),
    "lantern_post": (OT + "SM_Hotx_lantern_post", ["dark_metal"]),
    "lantern_glass": (OT + "SM_Hotx_lantern_glass", ["lamp_glow"]),
    # hanging globes (F89 V2) and the exterior planting
    "pendant": (V2 + "SM_F89V2_globe_pendant", ["glass", "bulb_warm"]),
    "palm": (EXT + "SM_ext_palm", []),
    "shrub_ext": (EXT + "SM_ext_shrub", []),
}

CLUB_NAMES = ["The Velvet Reed", "Brass & Moon", "The Indigo Key",
              "Satin Syncopation", "The Gilded Reed", "Nocturne House"]
CLUB_STEMS = ["Velvet", "Indigo", "Satin", "Gilded", "Nocturne", "Moonlit",
              "Crescent", "Ebony", "Ivory", "Cadence"]
CLUB_TAILS = ["Reed Room", "Key Club", "Syncopation Hall", "Note Room", "Blue Hour", "After Hours"]

DISTRICT_ORDER = [("oldtown", "oldtown"), ("uptown", "north"), ("arts", "west")]
SITE_HALF = 2100.0
FLAT_TOL = 600.0
WATER_TOL = 5.0
MAX_CLUBS = 3
MAX_LIGHTS = 24

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0, "ism": 0}
M = {}
MESH = {}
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
    """Existing materials only, first choice first. A missing key stops the run before
    anything is destroyed (RULES.md checklist item 8)."""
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
    log(f"materials: {len(M)} existing assets loaded, none created")


def load_meshes():
    """The optional real kit meshes, each with its own bounds (a missing one keeps the
    engine-shape build). Read after load_materials, before anything is destroyed."""
    for key, (path, mat_keys) in sorted(REAL.items()):
        for mk in mat_keys:
            if mk not in MATS:
                raise KeyError(f"kit mesh {key} names material key {mk!r}, which is not in MATS")
        if not eal.does_asset_exist(path):
            log(f"kit mesh {key} ({path}) is missing: the engine-shape build stays")
            continue
        sm = unreal.load_asset(path)
        if sm is None:
            log(f"kit mesh {key} ({path}) did not load: the engine-shape build stays")
            continue
        try:
            bb = sm.get_bounding_box()
            MESH[key] = {"sm": sm, "mats": tuple(mat_keys), "raw": path.startswith(OT),
                         "bounds": ((bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z),
                                    ((bb.max.x + bb.min.x) / 2.0, (bb.max.y + bb.min.y) / 2.0,
                                     (bb.max.z + bb.min.z) / 2.0))}
        except Exception as e:  # noqa: BLE001
            log(f"kit mesh {key}: bounds not read ({e}): the engine-shape build stays")
    log(f"kit meshes: {len(MESH)} of {len(REAL)} loaded")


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
            n = f"The {self.rng.choice(self.stems)} {self.rng.choice(CLUB_TAILS)}"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free name")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mats, transforms, shadow=True):
    """One actor carrying every instance of one mesh and its material list (an ISM component).
    The label is set first, so a failure below still leaves a pjzx_ actor the next run cleans."""
    sm = mesh if not isinstance(mesh, str) else unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)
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
    for i, mat in enumerate(mats):
        if mat is None:
            continue
        try:
            comp.set_material(i, mat)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {label}: material slot {i} not set ({e})")
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for mat in mats:
        base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
        if base is not None and base.get_path_name() not in _flagged:
            _flagged.add(base.get_path_name())
            try:
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "candle")


class Batch:
    """Queues instances by (part label, mesh, material keys), plus text signs and lights.
    flush() makes one ISM actor per queue. A club builds into its own Batch, merged only
    when the whole club succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mks, t):
        for mk in mks:
            if mk not in MATS:
                raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, tuple(mks)), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, [mk], xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, [mk], xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, [mk], xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, mats=None):
        """A real kit mesh (key in MESH) at (x, y, z); mats overrides its material keys."""
        if key not in MESH:
            return False
        self._put(label, key, tuple(mats) if mats else MESH[key]["mats"],
                  xform(x, y, z, yaw, pitch, roll, sx, sy, sz))
        return True

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mks), ts in sorted(self.q.items()):
            shadow = not any(w in mk for mk in mks for w in NO_SHADOW)
            tag = f"{SEQ['ism']:03d}"
            SEQ["ism"] += 1
            if mesh in MESH:
                ism_actor(f"{label}_{mesh}_{tag}", MESH[mesh]["sm"], [M.get(mk) for mk in mks], ts, shadow)
            else:
                ism_actor(f"{label}_{mks[0]}_{mesh.rsplit('/', 1)[-1]}_{tag}", mesh, [M.get(mks[0])], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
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
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (heights above
    the frame) unless *c (a centre height). World pieces are axis-aligned to the frame yaw."""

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

    def mesh(self, label, key, lx, ly, z, sx=1.0, sy=None, sz=None, yaw=0.0, hang=False, mats=None):
        """A real kit mesh standing on z (or hanging from z, its top), centred on lx, ly.
        sx is one scale unless sy/sz are given; a mesh whose pivot is at its base (the Old Town
        kit) is placed raw, any other by its own bounds."""
        m = MESH.get(key)
        if m is None:
            return False
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        x, y = self.world(lx, ly)
        if m["raw"]:
            return self.b.mesh(label, key, x, y, self.oz + z, sx, sy, sz, self.yaw + yaw, mats=mats)
        (bx, by, bz), (cx, cy, cz) = m["bounds"]
        if hang:
            zz = self.oz + z - (cz + bz / 2.0) * sz
        else:
            zz = self.oz + z - (cz - bz / 2.0) * sz
        ox, oy = rel(0.0, 0.0, self.yaw + yaw, cx * sx, cy * sy)
        return self.b.mesh(label, key, x - ox, y - oy, zz, sx, sy, sz, self.yaw + yaw, mats=mats)

    def mesh_h(self, label, key, lx, ly, z, height, yaw=0.0, hang=False, mats=None):
        """A kit mesh scaled to a height in cm (its aspect kept), standing on z or hanging from it."""
        m = MESH.get(key)
        if m is None or m["bounds"][0][2] < 1.0:
            return False
        return self.mesh(label, key, lx, ly, z, height / m["bounds"][0][2], yaw=yaw, hang=hang, mats=mats)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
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
def parasol(f, lx, ly, z0, h=240.0, mk="fabric_cream"):
    """A market parasol: the Old Town umbrella kit (weighted base, pole, ribs, canopy) when it
    loads, else a black pole with four sloped fabric panels and a brass finial."""
    if "umb_pole" in MESH and "umb_canopy" in MESH:
        f.mesh("par_pole", "umb_pole", lx, ly, z0)
        f.mesh("par_canopy", "umb_canopy", lx, ly, z0)
        bump("parasols")
        return
    f.cyl("par_pole_fb", "black", lx, ly, z0, z0 + h, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 70.0, 0.0)
        # each panel a hair above the last: four coplanar panels flicker at the centre
        f.boxc("par_panel", mk, cx, cy, h - 8.0 + k * 0.12, 150.0, 200.0, 2.0, yaw=a, pitch=-12.0)
    f.cyl("par_finial", "brass", lx, ly, z0 + h, z0 + h + 14.0, 3.0)
    bump("parasols")


def planter(f, rng, lx, ly, z0):
    """A stone planter with a clipped shrub and flowers: the Old Town planter kit when it loads,
    else turned stone rings with a shrub and a flower ring."""
    if "planter_sq" in MESH:
        f.mesh("pl_stone", "planter_sq", lx, ly, z0)
        f.mesh("pl_soil", "planter_sq_soil", lx, ly, z0)
        f.mesh("pl_shrub", "planter_sq_shrub", lx, ly, z0)
        f.mesh("pl_flower_w", "flower_w", lx, ly, z0)
        f.mesh("pl_flower_r", "flower_r", lx, ly, z0)
        bump("planters")
        return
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
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 2.0, p[2] + 1.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def cafe_set(f, lx, ly, z0, rng, yaw=0.0, umbrella=True):
    """A round bistro table for two or three: kit table and chairs with glassware and a candle
    when the kit loads, else a turned pedestal table with block chairs."""
    tf = f.sub(lx, ly, yaw, z0)
    if "dining_top" in MESH:
        tf.mesh("cafe_top", "dining_top", 0.0, 0.0, 0.0)
        tf.mesh("cafe_base", "dining_base", 0.0, 0.0, 0.0)
        tf.mesh("cafe_dish", "candle_dish", 18.0, 12.0, 73.0)
        tf.mesh("cafe_candle", "candle", 18.0, 12.0, 73.0)
        tf.mesh("cafe_goblet_a", "goblet", 16.0, -20.0, 73.0)
        tf.mesh("cafe_goblet_b", "goblet", -6.0, 22.0, 73.0)
        if "chair_frame" in MESH:
            for k, a in enumerate((90.0, 210.0, 330.0)):
                px, py = rel(0.0, 0.0, a, 82.0, 0.0)
                cf = tf.sub(px, py, a + 180.0)
                cf.mesh(f"cafe_chair_frame{k}", "chair_frame", 0.0, 0.0, 0.0)
                cf.mesh(f"cafe_chair_pad{k}", "chair_pad", 0.0, 0.0, 0.0)
    else:
        tf.cyl("cafe_base_fb", "black", 0.0, 0.0, -2.0, 68.0, 5.0)
        tf.cyl("cafe_foot", "black", 0.0, 0.0, -2.0, 2.0, 30.0)
        tf.cyl("cafe_top_fb", "stone_white", 0.0, 0.0, 68.0, 72.0, 48.0)
        tf.cyl("cafe_rim", "brass", 0.0, 0.0, 66.0, 69.0, 49.0)
        for k in range(3):
            a = k * 120.0 + 30.0
            px, py = rel(0.0, 0.0, a, 92.0, 0.0)
            tf.boxc("cafe_seat", "dark_metal", px, py, 45.0, 42.0, 42.0, 5.0, yaw=a)
            tf.boxc("cafe_back", "dark_metal", px, py, 80.0, 42.0, 5.0, 50.0, yaw=a)
            for sx in (-15.0, 15.0):
                ex, ey = rel(px, py, a, 0.0, sx)
                tf.box("cafe_leg", "black", ex, ey, -2.0, 45.0, 4.0, 4.0)
        tf.cyl("cafe_glass", "glass", 12.0, 6.0, 72.0, 83.0, 3.2)
        tf.cyl("cafe_glass2", "glass", -14.0, -4.0, 72.0, 82.0, 3.2)
        tf.cyl("cafe_candle_fb", "candle", 0.0, 14.0, 72.0, 84.0, 3.0)
        tf.ell("cafe_flame", "bulb_warm", 0.0, 14.0, 87.0, 2.0, 2.0, 3.0)
    if umbrella:
        if "umb_pole" in MESH and "umb_canopy" in MESH:
            tf.mesh("cafe_umb_pole", "umb_pole", 0.0, 0.0, 0.0)
            tf.mesh("cafe_umb_canopy", "umb_canopy", 0.0, 0.0, 0.0)
        else:
            tf.cyl("cafe_umb_pole_fb", "black", 0.0, 0.0, 72.0, 300.0, 2.2)
            for k in range(4):
                a = k * 90.0
                cx, cy = rel(0.0, 0.0, a, 62.0, 0.0)
                tf.boxc("cafe_umb_panel", rng.choice(("fabric_cream", "fabric_navy", "fabric_sage")),
                        cx, cy, 288.0 + k * 0.12, 132.0, 180.0, 2.0, yaw=a, pitch=-12.0)
            tf.cyl("cafe_umb_finial", "brass", 0.0, 0.0, 300.0, 312.0, 3.0)
    bump("cafe sets")


def booth(f, lx, ly, z0, yaw, velvet, top=420.0):
    """A velvet booth: a kit sofa banquette facing a marble table with two bistro chairs and a
    warm pendant above (the block-built U-booth is the fallback when the kit is missing)."""
    bf = f.sub(lx, ly, yaw, z0)
    pend_z = 286.0
    if "sofa_body" in MESH:
        sf = bf.sub(0.0, -66.0, 90.0)      # the kit sofa faces +x at yaw 0: turn it to face the table
        sf.mesh("booth_sofa", "sofa_body", 0.0, 0.0, 0.0, mats=[velvet])
        sf.mesh("booth_cush", "sofa_cush", 0.0, 0.0, 0.0, mats=[velvet])
        sf.mesh("booth_pillow", "sofa_pillow", 0.0, 0.0, 0.0)
        sf.mesh("booth_legs", "sofa_legs", 0.0, 0.0, 0.0)
        tf = bf.sub(0.0, 40.0)             # the table sits clear of the banquette front
        tf.mesh("booth_table_top", "dining_top", 0.0, 0.0, 0.0)
        tf.mesh("booth_table_base", "dining_base", 0.0, 0.0, 0.0)
        tf.mesh("booth_dish", "candle_dish", 16.0, 8.0, 73.0)
        tf.mesh("booth_candle", "candle", 16.0, 8.0, 73.0)
        tf.mesh("booth_goblet_a", "goblet", 12.0, -18.0, 73.0)
        tf.mesh("booth_goblet_b", "goblet", -14.0, 14.0, 73.0)
        if "chair_frame" in MESH:
            for k, sx in enumerate((-70.0, 70.0)):
                cf = bf.sub(sx, 96.0, -90.0)
                cf.mesh(f"booth_chair_frame{k}", "chair_frame", 0.0, 0.0, 0.0)
                cf.mesh(f"booth_chair_pad{k}", "chair_pad", 0.0, 0.0, 0.0)
    else:
        W, D = 260.0, 150.0
        bf.box("booth_back", velvet, 0.0, -D / 2.0, -2.0, 110.0, W, 24.0)
        # back cushions split into three so the long face never reads as one flat slab
        for i in (-1.0, 0.0, 1.0):
            bf.box("booth_cushion", velvet, i * (W / 3.0), -D / 2.0 + 15.0, 30.0, 96.0, W / 3.0 - 12.0, 6.0)
        bf.box("booth_back_top", "dark_metal", 0.0, -D / 2.0, 110.0, 118.0, W, 28.0)
        for sx in (-1.0, 1.0):
            bf.box("booth_side", velvet, sx * (W / 2.0 - 12.0), 20.0, -2.0, 100.0, 24.0, D - 24.0)
        bf.box("booth_seat", velvet, 0.0, -10.0, 40.0, 52.0, W - 48.0, D - 60.0)
        bf.box("booth_table", "stone_white", 0.0, 45.0, 70.0, 75.0, 150.0, 70.0)
        bf.box("booth_ped", "black", 0.0, 45.0, -2.0, 70.0, 10.0, 10.0)
        bf.cyl("booth_candle_fb", "candle", -30.0, 45.0, 75.0, 88.0, 3.0)
        bf.ell("booth_flame_fb", "bulb_warm", -30.0, 45.0, 91.0, 2.0, 2.0, 3.0)
        bf.cyl("booth_glass", "glass", 30.0, 45.0, 75.0, 86.0, 3.2)
        bf.cyl("booth_glass2", "glass", 52.0, 30.0, 75.0, 85.0, 3.2)
    if "pendant" in MESH:
        bf.mesh("booth_pendant", "pendant", 0.0, 10.0, pend_z, 0.55, hang=True)
        bf.cyl("booth_cord", "black", 0.0, 10.0, pend_z, top, 1.2)
    else:
        bf.cyl("booth_cord_fb", "black", 0.0, 10.0, 296.0, top, 1.2)
        bf.cyl("booth_shade", "brass", 0.0, 10.0, 272.0, 300.0, 22.0)
        bf.ell("booth_bulb", "bulb_warm", 0.0, 10.0, 268.0, 4.0, 4.0, 6.0)
    bump("booths")


def grand_piano(f, lx, ly, z0, yaw=0.0):
    """A black grand piano on a low riser: a curved case with a brass plate and strings, an open
    lid hinged on the spine, a music desk with sheet music, keys, pedals and a velvet bench."""
    pf = f.sub(lx, ly, yaw, z0)
    pf.box("piano_riser", "dark_metal", 0.0, 0.0, -2.0, 12.0, 420.0, 360.0)
    pf.box("piano_riser_top", "black", 0.0, 0.0, 12.0, 15.0, 412.0, 352.0)
    H = 15.0                     # heights below are relative to the riser top
    RIM = H + 72.0               # the case wall's top
    # the case: a soundboard with a rim round it, so the plate and strings are open to the lid
    pf.box("piano_board", "black", -20.0, 0.0, H + 47.0, H + 50.0, 220.0, 150.0)
    pf.ell("piano_tail", "black", -125.0, 0.0, H + 60.0, 62.0, 75.0, 13.0)
    for px, py, sx, sy in ((90.0, 0.0, 10.0, 150.0), (-130.0, 0.0, 10.0, 150.0),
                          (-20.0, -70.0, 220.0, 10.0), (-20.0, 70.0, 220.0, 10.0)):
        pf.box("piano_rim", "black", px, py, H + 50.0, RIM, sx, sy)
    pf.box("piano_waist", "brass", -20.0, 0.0, RIM, RIM + 1.2, 222.0, 152.0)
    # the plate and the strings, seen under the open lid
    pf.box("piano_plate", "brass", -20.0, 0.0, H + 51.0, H + 54.0, 190.0, 120.0)
    for i in range(12):
        pf.box("piano_string", "steel", -20.0, -50.0 + i * 9.0, H + 54.0, H + 54.6, 180.0, 1.0)
    # the lid, hinged along the spine (y = -75) and propped open
    pf.box("piano_lid", "black", -20.0, -6.5, H + 100.5, H + 104.5, 230.0, 150.0, roll=24.0)
    pf.cyl("piano_prop", "brass", 30.0, 30.0, H + 54.0, H + 118.0, 1.6)
    # music desk and sheet music, kept under the open lid
    pf.box("piano_desk", "black", 55.0, 0.0, H + 72.0, H + 100.0, 4.0, 92.0, pitch=-12.0)
    pf.box("piano_sheet", "stone_white", 50.0, 0.0, H + 76.0, H + 94.0, 1.0, 44.0, pitch=-12.0)
    # keys, fallboard and cheek blocks
    pf.box("piano_keys", "stone_white", 110.0, 0.0, H + 47.0, H + 53.0, 30.0, 120.0)
    for i in range(8):
        pf.box("piano_key_b", "black", 117.0, -52.0 + i * 15.0, H + 53.0, H + 56.0, 14.0, 6.0)
    pf.box("piano_fall", "black", 92.0, 0.0, H + 53.0, H + 60.0, 6.0, 124.0)
    for sy in (-63.0, 63.0):
        pf.box("piano_cheek", "black", 108.0, sy, H + 47.0, H + 58.0, 24.0, 12.0)
    # legs with casters, and the pedal lyre
    for sx, sy in ((-90.0, -60.0), (-90.0, 60.0), (80.0, 0.0)):
        pf.cyl("piano_leg", "black", sx, sy, H + 0.0, H + 47.0, 5.0, ry=3.5)
        pf.cyl("piano_caster", "brass", sx, sy, H - 4.0, H + 1.0, 7.0)
    for sy in (-9.0, 9.0):
        pf.box("piano_lyre", "black", 20.0, sy, H + 10.0, H + 47.0, 4.0, 3.0)
    pf.box("piano_pedal_box", "black", 20.0, 0.0, H + 7.0, H + 12.0, 26.0, 32.0)
    for sy in (-12.0, 0.0, 12.0):
        pf.box("piano_pedal", "brass", 36.0, sy, H + 9.0, H + 11.0, 26.0, 8.0)
    # the bench
    pf.box("piano_bench", "velvet_navy", 170.0, 0.0, H + 25.0, H + 33.0, 70.0, 34.0)
    for sx in (-26.0, 26.0):
        pf.box("piano_bench_leg", "black", 170.0 + sx, 0.0, H + 0.0, H + 25.0, 4.0, 30.0)
    bump("grand pianos")


def mic_stand(f, lx, ly, z0):
    """A mic stand beside the piano: a weighted base, a slim pole, a boom and a mic."""
    f.cyl("mic_base", "black", lx, ly, z0 - 2.0, z0 + 4.0, 20.0)
    f.cyl("mic_pole", "steel", lx, ly, z0 + 4.0, z0 + 150.0, 1.8)
    f.rod("mic_boom", "steel", lx, ly, z0 + 148.0, 70.0, 1.5, yaw=35.0, pitch=28.0)
    bx, by = rel(lx, ly, 35.0, 62.0, 0.0)
    f.ell("mic_head", "black", bx, by, z0 + 182.0, 5.0, 5.0, 8.0)
    f.cyl("mic_band", "brass", bx, by, z0 + 176.0, z0 + 182.0, 5.5)
    bump("mic stands")


def music_stand(f, lx, ly, z0):
    """A conductor-style music stand: a tripod, a mast and a tilted desk with a score."""
    mf = f.sub(lx, ly, 0.0, z0)
    for a in (0.0, 120.0, 240.0):
        px, py = rel(0.0, 0.0, a, 16.0, 0.0)
        mf.box("ms_foot", px, py, -2.0, 2.0, 6.0, 6.0)
    mf.cyl("ms_mast", "steel", 0.0, 0.0, 2.0, 96.0, 1.6)
    mf.box("ms_desk", "black", 0.0, 0.0, 96.0, 136.0, 2.0, 44.0, pitch=-18.0)
    mf.box("ms_score", "stone_white", -3.0, 0.0, 100.0, 130.0, 1.0, 36.0, pitch=-18.0)
    bump("music stands")


def double_bass(f, lx, ly, z0):
    """An upright double bass on a stand: an hourglass body with a bridge and strings, a neck
    and scroll, and an endpin. No people."""
    df = f.sub(lx, ly, 0.0, z0)
    df.cyl("bass_endpin", "steel", 0.0, 0.0, -2.0, 28.0, 1.2)
    df.ell("bass_lower", "black", 0.0, 0.0, 72.0, 33.0, 25.0, 46.0)
    df.ell("bass_upper", "black", 0.0, 0.0, 118.0, 27.0, 21.0, 32.0)
    df.box("bass_bridge", "stone_white", 0.0, 0.0, 84.0, 102.0, 5.0, 22.0)
    for sy in (-8.0, -3.0, 3.0, 8.0):
        df.box("bass_string", "steel", -2.0, sy, 100.0, 188.0, 0.6, 0.6)
    df.cyl("bass_neck", "black", 0.0, 0.0, 132.0, 192.0, 3.2)
    df.box("bass_board", "black", -1.0, 0.0, 132.0, 192.0, 3.0, 9.0)
    df.ell("bass_scroll", "black", 0.0, 0.0, 198.0, 4.5, 4.5, 7.0)
    df.box("bass_tail", "black", 0.0, 0.0, 30.0, 86.0, 3.0, 10.0)
    for sy in (-18.0, 18.0):
        df.cyl("bass_stand", "brass", 0.0, sy, -2.0, 6.0, 16.0)
    bump("double basses")


def drum_kit(f, lx, ly, z0):
    """A compact jazz kit: kick facing the room, snare, hi-hat, ride, floor tom and throne.
    No people."""
    kf = f.sub(lx, ly, 0.0, z0)
    kf.rod("kick_shell", "black", 0.0, 0.0, 30.0, 44.0, 30.0, pitch=90.0)
    kf.rod("kick_head", "stone_white", 23.0, 0.0, 30.0, 2.0, 27.0, pitch=90.0)
    kf.rod("kick_hoop", "brass", 21.5, 0.0, 30.0, 2.0, 30.5, pitch=90.0)
    for a in (90.0, 210.0, 330.0):
        px, py = rel(0.0, 0.0, a, 22.0, 0.0)
        kf.box("kick_leg", px, py, 0.0, 12.0, 4.0, 4.0)
    # snare on its stand
    kf.cyl("snare_shell", "steel", 34.0, -26.0, 48.0, 62.0, 17.0)
    kf.cyl("snare_head", "stone_white", 34.0, -26.0, 62.0, 63.0, 16.5)
    kf.cyl("snare_stand", "steel", 34.0, -26.0, 0.0, 48.0, 1.6)
    # hi-hat
    kf.cyl("hat_stand", "steel", 46.0, 34.0, 0.0, 82.0, 1.4)
    kf.cyl("hat_low", "brass", 46.0, 34.0, 78.0, 79.5, 15.0)
    kf.cyl("hat_top", "brass", 46.0, 34.0, 82.0, 83.5, 15.0)
    # ride on a tilted stand
    kf.cyl("ride_stand", "steel", 24.0, 50.0, 0.0, 92.0, 1.4)
    kf.rod("ride_cymbal", "brass", 24.0, 50.0, 93.0, 1.5, 23.0, pitch=14.0)
    # floor tom
    kf.cyl("tom_shell", "black", -18.0, -34.0, 26.0, 62.0, 20.0)
    kf.cyl("tom_head", "stone_white", -18.0, -34.0, 62.0, 63.0, 19.0)
    for a in (60.0, 180.0, 300.0):
        px, py = rel(-18.0, -34.0, a, 18.0, 0.0)
        kf.box("tom_leg", px, py, 0.0, 26.0, 3.0, 3.0)
    # throne
    kf.cyl("throne_seat", "velvet_plum", -40.0, 26.0, 54.0, 62.0, 16.0)
    kf.cyl("throne_stem", "steel", -40.0, 26.0, 0.0, 54.0, 1.8)
    for a in (90.0, 210.0, 330.0):
        px, py = rel(-40.0, 26.0, a, 14.0, 0.0)
        kf.box("throne_foot", px, py, 0.0, 2.0, 5.0, 5.0)
    bump("drum kits")


def palm_planter(f, lx, ly, z0):
    """A lathe-turned stone planter with a potted palm and a low shrub ring."""
    f.mesh("palm_pot", "round_planter", lx, ly, z0)
    f.mesh_h("palm_tree", "palm", lx, ly, z0 + 44.0, 340.0)
    f.mesh("palm_shrub", "shrub_ext", lx + 30.0, ly + 20.0, z0 + 44.0, 0.5)
    bump("palm planters")


def club_bar(f, lx, ly, z0, yaw=0.0):
    """The long bar: the Old Town stone counter with a marble top, panelled front and brass foot
    rail; a lit back-bar with a mirror, shelves of bottles, kit stools and globe pendants."""
    bf = f.sub(lx, ly, yaw, z0)
    W = 560.0
    ceil = 396.0
    if "counter_stone" in MESH:
        cf = bf.sub(0.0, 0.0, 90.0)      # the kit counter's guest side is +x: turn it to face +y
        s = W / 500.0
        cf.mesh("bar_stone", "counter_stone", 0.0, 0.0, 0.0, sy=s)
        cf.mesh("bar_top", "counter_top", 0.0, 0.0, 0.0, sy=s)
        cf.mesh("bar_dark", "counter_dark", 0.0, 0.0, 0.0, sy=s)
        cf.mesh("bar_brass", "counter_brass", 0.0, 0.0, 0.0, sy=s)
    else:
        bf.box("bar_front", "black", 0.0, 0.0, -2.0, 108.0, W, 60.0)
        bf.box("bar_face_panel", "dark_metal", 0.0, 30.5, 10.0, 96.0, W - 40.0, 2.0)
        bf.box("bar_top", "stone_white", 0.0, 0.0, 108.0, 114.0, W + 20.0, 90.0)
        bf.box("bar_rail", "brass", 0.0, 48.0, 18.0, 24.0, W - 20.0, 4.0)
    if "backbar_dark" in MESH:
        bb = bf.sub(0.0, -260.0, 90.0)
        s = W / 700.0
        bb.mesh("bar_back", "backbar_dark", 0.0, 0.0, 0.0, sy=s)
        bb.mesh("bar_shelf", "backbar_shelf", 0.0, 0.0, 0.0, sy=s)
        bb.box("bar_mirror", "mirror", -14.5, 0.0, 30.0, 226.0, 1.0, W - 70.0)
        for sz in (56.0, 100.0, 144.0, 188.0):
            bb.box("bar_strip", "warm_strip", 17.5, 0.0, sz - 8.0, sz - 6.0, 1.0, W - 80.0)
        rng_b = random.Random(7)
        for si, sz in enumerate((61.0, 105.0, 149.0, 193.0)):
            for i in range(6):
                bx = -210.0 + i * 84.0 + rng_b.uniform(-10.0, 10.0)
                bb.mesh("bar_bottle", "bottle2" if (i + si) % 3 == 0 else "bottle",
                        0.0, bx, sz, yaw=rng_b.uniform(0.0, 360.0))
    else:
        bf.box("bar_back", "black", 0.0, -260.0, -2.0, 260.0, W, 30.0)
        bf.box("bar_back_glow", "counter_glow", 0.0, -243.0, 30.0, 240.0, W - 60.0, 1.5)
        for sz in (90.0, 160.0):
            bf.box("bar_shelf", "glass", 0.0, -240.0, sz, sz + 3.0, W - 80.0, 16.0)
        rng_b = random.Random(7)
        for i in range(20):
            bx = -W / 2.0 + 60.0 + i * ((W - 120.0) / 19.0)
            bf.cyl("bar_bottle", "bottle", bx, -240.0, 93.0 if i % 2 else 163.0,
                   (105.0 if i % 2 else 175.0) + rng_b.choice((0.0, 4.0, 8.0)), 4.5)
    # stools on the guest side, facing the counter
    if "stool_frame" in MESH:
        for i in range(6):
            sx = -W / 2.0 + 70.0 + i * ((W - 140.0) / 5.0)
            sf = bf.sub(sx, 118.0, -90.0)
            sf.mesh("bar_stool_frame", "stool_frame", 0.0, 0.0, 0.0, 1.25)
            sf.mesh("bar_stool_seat", "stool_seat", 0.0, 0.0, 0.0, 1.25)
    else:
        for i in range(6):
            sx = -W / 2.0 + 80.0 + i * ((W - 160.0) / 5.0)
            bf.cyl("bar_stool", "dark_metal", sx, 110.0, 58.0, 64.0, 17.0)
            bf.cyl("bar_stool_stem", "black", sx, 110.0, -2.0, 58.0, 2.6)
            bf.cyl("bar_stool_foot", "steel", sx, 110.0, 12.0, 15.0, 14.0)
    # what stands on the counter
    bf.mesh("bar_counter_bottle", "bottle", -30.0, 15.0, 109.0)
    bf.mesh("bar_goblet_a", "goblet", 20.0, -8.0, 109.0)
    bf.mesh("bar_goblet_b", "goblet", 44.0, 12.0, 109.0)
    bf.cyl("bar_shaker", "steel", 70.0, 20.0, 109.0, 133.0, 5.0)
    bf.cyl("bar_ice", "brass", -80.0, 18.0, 109.0, 127.0, 11.0)
    # two globe pendants over the bar
    for sx in (-160.0, 160.0):
        if "pendant" in MESH:
            bf.mesh("bar_pendant", "pendant", sx, 0.0, 300.0, 0.55, hang=True)
            bf.cyl("bar_cord", "black", sx, 0.0, 300.0, ceil, 1.2)
        else:
            bf.cyl("bar_cord_fb", "black", sx, 0.0, 296.0, ceil, 1.2)
            bf.cyl("bar_shade", "brass", sx, 0.0, 272.0, 300.0, 26.0)
            bf.ell("bar_bulb", "bulb_warm", sx, 0.0, 268.0, 4.5, 4.5, 6.5)
    bump("bars")


def blade_sign(f, lx, ly, z0, club_name):
    """A lit blade sign at the terrace corner: a black post with a brass collar and base, a
    brass-framed double-faced lightbox, the club name on the warm face, bulbs along the top."""
    sf = f.sub(lx, ly, 0.0, z0)
    sf.box("blade_base", "dark_metal", 0.0, 0.0, -2.0, 10.0, 44.0, 44.0)
    sf.cyl("blade_post", "black", 0.0, 0.0, 8.0, 340.0, 6.0)
    sf.cyl("blade_collar", "brass", 0.0, 0.0, 60.0, 68.0, 8.0)
    sf.box("blade_cap", "brass", 0.0, 0.0, 340.0, 348.0, 16.0, 16.0)
    sf.box("blade_arm", "black", 0.0, 30.0, 316.0, 324.0, 8.0, 60.0)
    sf.box("blade_board", "black", 0.0, 60.0, 220.0, 320.0, 10.0, 150.0)
    sf.box("blade_frame_t", "brass", 0.0, 60.0, 316.0, 322.0, 14.0, 156.0)
    sf.box("blade_frame_b", "brass", 0.0, 60.0, 218.0, 224.0, 14.0, 156.0)
    for sy in (-1.0, 1.0):
        sf.box("blade_frame_s", "brass", 0.0, 60.0 + sy * 76.0, 220.0, 320.0, 14.0, 6.0)
    sf.box("blade_face_a", "glow_warm", 5.5, 60.0, 228.0, 312.0, 1.0, 138.0)
    sf.box("blade_face_b", "glow_warm", -5.5, 60.0, 228.0, 312.0, 1.0, 138.0)
    sf.text("blade_name", club_name, 7.5, 60.0, 270.0, 13.0, (60, 38, 14), yaw=0.0)
    for i in range(5):
        sf.ell("blade_bulb", "bulb_warm", 0.0, 0.0 + i * 30.0, 326.0, 3.0, 3.0, 3.0)
    bump("blade signs")


def host_stand(f, lx, ly, z0, yaw=0.0):
    """A host stand at the terrace entry: a lectern with a menu card, a lamp and a brass rope."""
    hf = f.sub(lx, ly, yaw, z0)
    hf.box("host_body", "black", 0.0, 0.0, -2.0, 112.0, 60.0, 50.0)
    hf.box("host_face", "dark_metal", 0.0, 26.0, 10.0, 100.0, 50.0, 2.0)
    hf.box("host_top", "marble", 0.0, 0.0, 112.0, 118.0, 66.0, 56.0)
    hf.box("host_menu", "stone_white", 6.0, 0.0, 118.0, 152.0, 1.5, 34.0, pitch=-15.0)
    hf.cyl("host_lamp", "brass", -18.0, 14.0, 118.0, 150.0, 1.8)
    hf.ell("host_glow", "bulb_warm", -18.0, 14.0, 153.0, 4.0, 4.0, 5.0)
    for sx in (-120.0, 120.0):
        hf.cyl("host_post", "brass", sx, 90.0, 0.0, 96.0, 3.0)
        hf.ell("host_knob", "brass", sx, 90.0, 98.0, 4.5, 4.5, 4.5)
    hf.rod("host_rope", "velvet_plum", 0.0, 90.0, 88.0, 240.0, 2.5, pitch=90.0)
    bump("host stands")


# ------------------------------------------------------------------ one club
def hall(b, cx, cy, pz, club_name, rng):
    """The low hall: stage and piano west, long bar east, velvet booths on the rear wall,
    a solid rear wall and a lit glass front onto the terrace."""
    f = Frame(b, cx, cy, pz, 0.0)
    W, D, H = 2200.0, 1400.0, 460.0
    CEIL = H - 60.0
    FLR = 4.5

    # ---- floor: stone apron, paver field with a stone border, a dance floor and a booth rug
    f.box("hall_floor", "stone", 0.0, 0.0, -6.0, 0.5, W + 120.0, D + 120.0)
    f.box("hall_floor_in", "paving", 0.0, 0.0, 0.5, FLR, W, D)
    f.box("hall_floor_bn", "band", 0.0, D / 2.0 - 30.0, FLR, FLR + 0.6, W - 60.0, 60.0)
    f.box("hall_floor_bs", "band", 0.0, -D / 2.0 + 30.0, FLR, FLR + 0.6, W - 60.0, 60.0)
    f.box("hall_floor_be", "band", W / 2.0 - 30.0, 0.0, FLR, FLR + 0.6, 60.0, D - 120.0)
    f.box("hall_floor_bw", "band", -W / 2.0 + 30.0, 0.0, FLR, FLR + 0.6, 60.0, D - 120.0)
    f.box("hall_dance", "stone_dark", 0.0, 80.0, FLR, FLR + 1.0, 560.0, 420.0)
    f.box("hall_dance_edge", "brass", 0.0, -130.0, FLR, FLR + 1.2, 560.0, 6.0)
    f.box("hall_rug", "velvet_plum", -70.0, -420.0, FLR, FLR + 1.5, 700.0, 280.0)

    # ---- rear wall: dark panelled wall, stone wainscot, brass cap, vertical acoustic slats,
    #      framed art and sconces (the old build had glass on this side too)
    f.box("hall_back", "int_dark", 0.0, -D / 2.0 - 2.0, 4.0, H - 26.0, W, 20.0)
    f.box("hall_back_base", "stone_dark", 0.0, -D / 2.0 + 8.0, 4.0, 96.0, W, 4.0)
    f.box("hall_back_cap", "brass", 0.0, -D / 2.0 + 7.0, 96.0, 100.0, W, 6.0)
    for i in range(28):
        f.box("hall_back_slat", "dark_metal", -1050.0 + i * 77.0, -D / 2.0 + 8.5, 100.0, CEIL - 8.0, 3.0, 3.0)
    for ax, amk in ((-260.0, "art_a"), (120.0, "art_b")):
        f.box("art_frame", "brass", ax, -D / 2.0 + 12.0, 210.0, 300.0, 90.0, 4.0)
        f.box("art_panel", amk, ax, -D / 2.0 + 15.0, 216.0, 294.0, 76.0, 1.0)
    for sx in (-520.0, 520.0):
        f.box("sconce_plate", "brass", sx, -D / 2.0 + 12.0, 236.0, 252.0, 8.0, 2.0)
        f.box("sconce_arm", "brass", sx, -D / 2.0 + 18.0, 242.0, 246.0, 3.0, 18.0)
        f.cyl("sconce_shade", "brass", sx, -D / 2.0 + 28.0, 238.0, 256.0, 9.0)
        f.ell("sconce_glow", "bulb_warm", sx, -D / 2.0 + 28.0, 235.0, 4.5, 4.5, 6.0)

    # ---- ceiling: dark base with a dropped perimeter soffit, a warm cove, beams and downlights
    f.box("hall_ceiling", "int_dark", 0.0, 0.0, CEIL, CEIL + 4.0, W - 20.0, D - 20.0)
    f.box("hall_soffit_n", "int_dark", 0.0, D / 2.0 - 90.0, CEIL - 8.0, CEIL, W - 20.0, 160.0)
    f.box("hall_soffit_s", "int_dark", 0.0, -D / 2.0 + 90.0, CEIL - 8.0, CEIL, W - 20.0, 160.0)
    f.box("hall_soffit_e", "int_dark", W / 2.0 - 90.0, 0.0, CEIL - 8.0, CEIL, 160.0, D - 340.0)
    f.box("hall_soffit_w", "int_dark", -W / 2.0 + 90.0, 0.0, CEIL - 8.0, CEIL, 160.0, D - 340.0)
    for sy in (-1.0, 1.0):
        f.box("hall_cove_ns", "warm_strip", 0.0, sy * (D / 2.0 - 170.0), CEIL - 10.0, CEIL - 8.0, W - 360.0, 2.0)
    for sx in (-1.0, 1.0):
        f.box("hall_cove_ew", "warm_strip", sx * (W / 2.0 - 170.0), 0.0, CEIL - 10.0, CEIL - 8.0, 2.0, D - 360.0)
    for i in range(6):
        f.box("hall_beam", "dark_metal", -900.0 + i * 360.0, 0.0, CEIL - 14.0, CEIL - 8.0, 10.0, D - 340.0)
    for i in range(5):
        for j in range(3):
            f.cyl("hall_downlight", "bulb_warm", -800.0 + i * 400.0, -400.0 + j * 400.0,
                  CEIL - 1.5, CEIL - 0.5, 6.0)

    # ---- the envelope: deep roof slab with a black edge, a lit name band and cream end walls
    f.box("hall_roof", "concrete", 0.0, 0.0, H, H + 36.0, W + 160.0, D + 160.0)
    f.box("hall_roof_edge", "black", 0.0, 0.0, H - 26.0, H, W + 164.0, D + 164.0)
    f.box("hall_fascia", "black", 0.0, D / 2.0 + 76.0, H - 78.0, H - 26.0, W - 200.0, 6.0)
    f.box("hall_band", "glow_warm", 0.0, D / 2.0 + 79.5, H - 70.0, H - 34.0, W - 280.0, 1.5)
    f.text("hall_name", club_name, 0.0, D / 2.0 + 84.0, H - 52.0, 20.0, (66, 40, 14), yaw=90.0)
    for sx in (-1.0, 1.0):
        f.box("hall_end", "stone_white", sx * (W / 2.0 - 30.0), 0.0, 4.0, H - 26.0, 60.0, D)
        f.box("hall_end_cap", "brass", sx * (W / 2.0 - 30.0), 0.0, H - 40.0, H - 26.0, 64.0, D + 4.0)
        f.box("hall_end_skirt", "stone_dark", sx * (W / 2.0 + 1.5), 0.0, 4.0, 38.0, 3.0, D)
        for i in range(7):
            f.box("hall_end_rib", "stone_white", sx * (W / 2.0 + 3.0), -600.0 + i * 200.0,
                  38.0, H - 26.0, 6.0, 14.0)

    # ---- the front wall: full-height glass, a lit transom band, slim black mullions, brass doors
    f.box("hall_glass", "glass", 0.0, D / 2.0 - 4.0, 4.0, 316.0, W - 120.0, 3.0)
    f.box("hall_glass_top", "warm_glass", 0.0, D / 2.0 - 4.0, 324.0, H - 26.0, W - 120.0, 3.0)
    f.box("hall_sill", "black", 0.0, D / 2.0 - 4.0, 4.0, 22.0, W - 120.0, 8.0)
    f.box("hall_head", "black", 0.0, D / 2.0 - 4.0, H - 44.0, H - 26.0, W - 120.0, 8.0)
    f.box("hall_transom", "black", 0.0, D / 2.0 - 4.0, 316.0, 324.0, W - 120.0, 10.0)
    n = 10
    for i in range(n + 1):
        mx = -W / 2.0 + 60.0 + i * ((W - 120.0) / n)
        f.box("hall_mull", "black", mx, D / 2.0 - 4.0, 22.0, H - 44.0, 10.0, 8.0)
    # the doors sit on the outside face of the curtain wall (never in its plane)
    f.box("hall_door_l", "warm_glass", -90.0, D / 2.0 - 1.0, 4.0, 300.0, 84.0, 3.0)
    f.box("hall_door_r", "warm_glass", 90.0, D / 2.0 - 1.0, 4.0, 300.0, 84.0, 3.0)
    f.box("hall_door_frame", "brass", 0.0, D / 2.0 - 1.0, 4.0, 306.0, 8.0, 8.0)
    f.box("hall_door_kick", "brass", 0.0, D / 2.0, 4.0, 26.0, 264.0, 2.0)
    for dx in (-110.0, 110.0):
        f.box("hall_pull", "brass", dx, D / 2.0 + 6.0, 120.0, 220.0, 4.0, 4.0)
    f.box("hall_mat", "black", 0.0, D / 2.0 - 90.0, FLR, FLR + 0.5, 320.0, 120.0)

    # ---- the low stage on the west end: platform, steps, slatted backdrop with a warm wash,
    #      a valance and cans, the grand piano, a bass and a drum kit, a mic and a music stand
    f.box("stage_floor", "dark_metal", -740.0, 0.0, FLR, 48.0, 600.0, 900.0)
    f.box("stage_edge", "brass", -442.0, 0.0, 4.0, 49.0, 6.0, 900.0)
    f.box("stage_step1", "stone_dark", -410.0, 0.0, FLR, 30.0, 60.0, 240.0)
    f.box("stage_step2", "stone_dark", -350.0, 0.0, FLR, 16.0, 60.0, 240.0)
    for i in range(18):
        f.box("stage_slat", "black", -1028.0, -425.0 + i * 50.0, 48.0, 340.0, 12.0, 12.0)
    f.box("stage_wash", "warm_strip", -1035.0, 0.0, 60.0, 330.0, 2.0, 840.0)
    f.box("stage_valance", "black", -438.0, 0.0, 356.0, 400.0, 8.0, 900.0)
    f.box("stage_valance_trim", "brass", -434.0, 0.0, 352.0, 356.0, 6.0, 904.0)
    f.box("stage_bar", "dark_metal", -420.0, 0.0, 392.0, 398.0, 10.0, 860.0)
    for sy in (-260.0, 0.0, 260.0):
        f.cyl("stage_can", "black", -420.0, sy, 368.0, 392.0, 7.0)
        f.ell("stage_lens", "bulb_warm", -416.0, sy, 368.0, 5.0, 5.0, 2.0)
    grand_piano(f, -740.0, 0.0, 48.0, yaw=90.0)
    mic_stand(f, -520.0, 300.0, 48.0)
    music_stand(f, -540.0, -260.0, 48.0)
    double_bass(f, -930.0, 300.0, 48.0)
    drum_kit(f, -930.0, -300.0, 48.0)

    # ---- the long bar on the east end, with two velvet booths on the rear wall
    club_bar(f, 700.0, -280.0, 4.0, yaw=0.0)
    velvets = ["velvet_green", "velvet_navy", "velvet_plum"]
    rng.shuffle(velvets)
    for i, vx in enumerate((-260.0, 120.0)):
        booth(f, vx, -430.0, 6.0, yaw=0.0, velvet=velvets[i % 3], top=CEIL - 6.0)
    cafe_set(f, -350.0, 380.0, FLR, rng, yaw=15.0, umbrella=False)
    cafe_set(f, 200.0, 400.0, FLR, rng, yaw=-12.0, umbrella=False)
    cafe_set(f, 600.0, 430.0, FLR, rng, yaw=-8.0, umbrella=False)
    palm_planter(f, 950.0, 450.0, FLR)
    # three globes over the dance floor
    for px in (-200.0, 0.0, 200.0):
        if "pendant" in MESH:
            f.mesh("dance_pendant", "pendant", px, 120.0, 300.0, 0.55, hang=True)
            f.cyl("dance_cord", "black", px, 120.0, 300.0, CEIL, 1.2)
        else:
            f.ell("dance_globe", "bulb_warm", px, 120.0, 290.0, 10.0, 10.0, 12.0)
    # four real lights: a spot over the stage and the piano, one over the bar, one over the booths
    b.light("hall_light_stage", cx - 740.0, cy, pz + 380.0, 300.0, 1000.0, (255, 205, 150))
    b.light("hall_light_bar", cx + 700.0, cy - 280.0, pz + 380.0, 240.0, 900.0, (255, 205, 150))
    for vx in (-260.0, 120.0):
        b.light("hall_light_booth", cx + vx, cy - 430.0, pz + 300.0, 120.0, 600.0, (255, 190, 130))
    bump("halls")


def heater(f, lx, ly, z0):
    """A patio heater: a weighted base, a gas cylinder, a steel mast and a glowing crown under
    a reflector disc."""
    f.cyl("heat_base", "dark_metal", lx, ly, z0 - 2.0, z0 + 6.0, 24.0)
    f.cyl("heat_tank", "steel", lx, ly, z0 + 6.0, z0 + 46.0, 16.0)
    f.cyl("heat_mast", "steel", lx, ly, z0 + 46.0, z0 + 210.0, 2.4)
    f.cyl("heat_burner", "brass", lx, ly, z0 + 196.0, z0 + 208.0, 7.0)
    f.ell("heat_flame", "bulb_amber", lx, ly, z0 + 205.0, 6.0, 6.0, 9.0)
    f.cyl("heat_reflector", "steel", lx, ly, z0 + 210.0, z0 + 214.0, 26.0)
    bump("heaters")


def terrace(b, cx, cy, pz, rng):
    """The street-side terrace south of the hall: a paved terrace with a stone border, cafe
    sets under the umbrella kit, planters and a hedge line, heaters, bollards, festoon lights,
    lanterns and a host stand."""
    f = Frame(b, cx, cy, pz, 0.0)
    f.box("ter_stone", "field", 0.0, 1250.0, -6.0, 4.0, 2600.0, 700.0)
    f.box("ter_band_n", "border", 0.0, 1580.0, 4.0, 4.6, 2520.0, 40.0)
    f.box("ter_band_s", "border", 0.0, 920.0, 4.0, 4.6, 2520.0, 40.0)
    f.box("ter_band_e", "border", 1280.0, 1250.0, 4.0, 4.6, 40.0, 620.0)
    f.box("ter_band_w", "border", -1280.0, 1250.0, 4.0, 4.6, 40.0, 620.0)
    cafe_set(f, -800.0, 1250.0, 4.0, rng, yaw=8.0, umbrella=True)
    cafe_set(f, -80.0, 1250.0, 4.0, rng, yaw=-6.0, umbrella=True)
    cafe_set(f, 640.0, 1250.0, 4.0, rng, yaw=5.0, umbrella=False)
    parasol(f, 1050.0, 1250.0, 4.0, mk="fabric_navy")
    for px, py in ((-1150.0, 980.0), (1150.0, 980.0), (-1150.0, 1520.0), (1150.0, 1520.0)):
        planter(f, rng, px, py, 4.0)
    for px in (-900.0, -450.0, 450.0, 900.0):
        f.mesh("hedge_pot", "planter_long", px, 1520.0, 4.0, yaw=90.0)
        f.mesh("hedge_soil", "planter_long_soil", px, 1520.0, 4.0, yaw=90.0)
        f.mesh("hedge", "planter_long_shrub", px, 1520.0, 4.0, yaw=90.0)
    for px in (-1450.0, 1450.0):
        palm_planter(f, px, 700.0, 0.0)
    for px in (-1150.0, 1150.0):
        heater(f, px, 1420.0, 4.0)
    for px in (-180.0, 0.0, 180.0):
        bollard(f, px, 1600.0, 4.0)
    for px in (-260.0, 260.0):
        f.mesh("entry_lantern_post", "lantern_post", px, 1580.0, 4.0)
        f.mesh("entry_lantern_glass", "lantern_glass", px, 1580.0, 4.0)
    host_stand(f, -1150.0, 1250.0, 4.0, yaw=90.0)
    posts = []
    for px, py in ((-1270.0, 970.0), (1270.0, 970.0), (-1270.0, 1530.0), (1270.0, 1530.0)):
        if not f.mesh_h("ter_post", "festoon_post", px, py, 4.0, 461.0):
            f.cyl("ter_post_fb", "black", px, py, 3.0, 465.0, 3.5)
            f.cyl("ter_cap_fb", "brass", px, py, 461.0, 467.0, 5.0)
        posts.append((cx + px, cy + py, pz + 465.0))
    bump("terrace posts", 4)
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[1][0], posts[1][1], posts[1][2])
    festoon(b, posts[2][0], posts[2][1], posts[2][2], posts[3][0], posts[3][1], posts[3][2])
    b.light("ter_light", cx, cy + 1250.0, pz + 320.0, 200.0, 1100.0, (255, 205, 150))
    b.light("ter_light_entry", cx, cy + 1600.0, pz + 260.0, 120.0, 600.0, (255, 190, 130))
    bump("terraces")


def build_club(b, cx, cy, pz, club_name, rng):
    """The whole club on its pad frame (axis-aligned, centre cx, cy, pad top pz)."""
    f = Frame(b, cx, cy, pz, 0.0)
    hall(b, cx, cy - 350.0, pz, club_name, rng)
    terrace(b, cx, cy - 350.0, pz, rng)
    blade_sign(f, 1500.0, 1050.0, 0.0, club_name)
    for px, py in ((-1650.0, 1350.0), (1650.0, 1350.0), (-1650.0, -1350.0), (1650.0, -1350.0)):
        planter(f, rng, px, py, 0.0)
    for px in (-900.0, -300.0, 300.0, 900.0):
        bollard(f, px, -1350.0, 0.0)
    # a cantilevered entry canopy over the hall doors, with brass tie rods and downlights
    ey = cy + 346.0              # the hall's glass line
    f.box("entry_canopy", "black", 0.0, 471.0, 330.0, 342.0, 520.0, 250.0)
    f.box("entry_canopy_edge", "brass", 0.0, 598.0, 330.0, 344.0, 524.0, 4.0)
    for px in (-262.0, 262.0):
        f.box("entry_canopy_trim", "brass", px, 471.0, 330.0, 344.0, 4.0, 250.0)
        f.rod("entry_tie", "brass", px, 471.0, 372.0, 256.0, 1.5, yaw=90.0, pitch=-77.0)
    for px in (-150.0, 0.0, 150.0):
        f.cyl("entry_downlight", "bulb_warm", px, 500.0, 327.0, 329.0, 5.0)
    b.light("club_light", cx, cy - 350.0, pz + 250.0, 220.0, 1300.0, (255, 200, 140))
    b.light("entry_light", cx, ey + 130.0, pz + 300.0, 160.0, 700.0, (255, 205, 150))


def pad(b, cx, cy, gz, hw, hd, foot):
    """The club's ground: a grass apron with a paved pad and a kerb ring. gz is the highest
    traced ground and foot the lowest minus 40, so the plinth never floats on a slope.
    Returns the pad top the club stands on."""
    x0, x1, y0, y1 = cx - hw, cx + hw, cy - hd, cy + hd
    gx, gd = hw + 300.0, hd + 300.0                      # grass apron past the kerb
    b.box("grass_soil", "soil", cx, cy, foot, gz + 6.0, 2 * gx, 2 * gd)
    b.box("grass_top", "grass", cx, cy, gz + 6.0, gz + 12.0, 2 * gx, 2 * gd)
    b.box("pad_body", "soil", cx, cy, foot, gz + 10.0, 2 * hw, 2 * hd)
    b.box("pad_top", "pave", cx, cy, gz + 10.0, gz + 16.0, 2 * hw, 2 * hd)
    # a stone border inset in the paving, its strips butted (never overlapping at the corners)
    b.box("pad_band_n", "border", cx, y1 - 30.0, gz + 16.0, gz + 16.6, 2 * hw, 60.0)
    b.box("pad_band_s", "border", cx, y0 + 30.0, gz + 16.0, gz + 16.6, 2 * hw, 60.0)
    b.box("pad_band_e", "border", x1 - 30.0, cy, gz + 16.0, gz + 16.6, 60.0, 2 * hd - 120.0)
    b.box("pad_band_w", "border", x0 + 30.0, cy, gz + 16.0, gz + 16.6, 60.0, 2 * hd - 120.0)
    # the kerb ring: its top 2 cm over the paving, not the 25 cm wall it was
    b.box("kerb_n", "kerb", cx, y1 - 15.0, foot, gz + 18.0, 2 * hw, 30.0)
    b.box("kerb_s", "kerb", cx, y0 + 15.0, foot, gz + 18.0, 2 * hw, 30.0)
    b.box("kerb_e", "kerb", x1 - 15.0, cy, foot, gz + 18.0, 30.0, 2 * hd)
    b.box("kerb_w", "kerb", x0 + 15.0, cy, foot, gz + 18.0, 30.0, 2 * hd)
    return gz + 16.0


CANDIDATE_OFFSETS = ((0.0, 0.0), (-600.0, 0.0), (600.0, 0.0), (0.0, -600.0), (0.0, 600.0),
                     (-600.0, -600.0), (600.0, -600.0), (-600.0, 600.0), (600.0, 600.0))


def try_block(b, clear, block, district, club_name, rng):
    """Try candidate sites inside the block. Returns the club centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    bx, by = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    for dx, dy in CANDIDATE_OFFSETS:
        cx, cy = bx + dx, by + dy
        hw = hd = SITE_HALF
        if (cx - hw < x0 + OP.EDGE_KEEP or cx + hw > x1 - OP.EDGE_KEEP
                or cy - hd < y0 + OP.EDGE_KEEP or cy + hd > y1 - OP.EDGE_KEEP):
            continue
        if keepout(cx, cy):
            continue
        pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd),
               (cx + hw, cy + hd), (cx, cy)]
        zs = []
        ok = True
        for (qx, qy) in pts:
            z = land(clear, qx, qy)
            if z is None:
                ok = False
                break
            zs.append(z)
        if not ok:
            continue
        if max(zs) - min(zs) > FLAT_TOL:
            continue
        gz = max(zs)
        foot = min(zs) - 40.0
        gx = hw + 300.0
        if not clear.is_clear(cx - gx, cx + gx, cy - gx, cy + gx, foot, gz + 1100.0,
                               what=f"club {block} ({district})"):
            continue
        local = Batch()
        snap = dict(COUNT)
        try:
            pz = pad(local, cx, cy, gz, 1800.0, 1500.0, foot)
            build_club(local, cx, cy, pz, club_name, rng)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"club FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(cx - gx, cx + gx, cy - gx, cy + gx, foot, gz + 1100.0)
        b.merge(local)
        log(f"built {club_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
        return (cx, cy)
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    load_meshes()               # optional kit meshes; a missing one just keeps the engine build
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    log("pass 593 moves (kept in the same spot otherwise): booth rug recentred to (-70, -420) so it "
        "covers both booths; dance floor 40 cm back to clear the cafe tables; stage floor 10 cm east "
        "to butt the west wall; terrace planters 100 cm in to clear the festoon posts; host stand "
        "down 3 cm onto the terrace; booths deepened for real banquette + chairs")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    club_names = Names(CLUB_NAMES, CLUB_STEMS, "pjzx-club")
    built = []                  # (district, block, cx, cy)

    for district, op_district in DISTRICT_ORDER:
        if len(built) >= MAX_CLUBS:
            break
        try:
            blocks = OP.district_blocks(op_district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pjzx-" + block))
            name = club_names.pop()
            at = try_block(batch, clear, block, district, name, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a club")

    batch.flush()
    log(f"clubs built: {len(built)}/{MAX_CLUBS} " +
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
