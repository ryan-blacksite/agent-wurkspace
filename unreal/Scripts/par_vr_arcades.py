"""par_vr_arcades: VR arcades (job 966 of the office swarm).

SWARM.md job row 966, word for word:
"| 966 | `par_vr_arcades` | VR arcades: glossy arcade pods, a viewing lounge with sofas and a juice bar | `pvax_` | `City/Paradise/VrArcades` |  | open |"

Governing text (SWARM.md utopia rule, hangout-layer rules and RULES.md city build-out rules):
additions only, in new places only. Destroy only this job's own `pvax_` prefix at the start of the
run; never move, hide, re-material or delete any existing actor. Every spot is checked with
`city_clear.Clearance(own_prefix="pvax_")` before anything is built there, stands on
`clear.ground(x, y)`, and is skipped and logged when it is not clear, has no land under it, or is
too steep. Invented names only, no people, no real brands, no browns on furniture. Real kit
meshes wherever the kit has one (Old Town lounge/bar kit for the sofas, armchairs, tables,
chairs, bar counter and back-bar, stools, bottles, planters, festoon and lantern posts,
umbrellas, fire pit; the F89 V2 globe pendant; exterior palms and shrubs), re-materialled to
stone, velvet, fabric, brass or dark metal so no piece keeps a brown. No new assets, nothing
hidden, no level or asset is ever opened, loaded for edit or saved by this script.

What it builds (label prefix pvax_, folder City/Paradise/VrArcades):
- Up to three VR arcades, at most one per district, tried in order on the first block centre
  that fits a clear, flat 62 x 46 m site in techpark, the Strip (south), campus or cinema:
  * a glossy dark-glass hall on a stone pad with a kerb ring, a deep roof slab with parapet,
    roof plant, a lit name band and a columned entry canopy;
  * ten glossy VR pods (white shell ellipsoid on a dark plinth, LED equator ring, dark visor
    opening with a glowing screen, seat cushion, backrest, footrest, headset stand and
    controllers): six in a north row facing the lounge, three along the west wall facing the
    free-roam arena, and one spare by the arena;
  * a free-roam VR arena: accent floor inlay, four tracking-camera corner posts and two
    standing stations with totem screens and headset stands;
  * a viewing lounge behind a glass rail: kit sofas and armchairs facing the pods, coffee
    tables, and a juice bar along the east wall (kit counter with brass rail, glass back
    shelves, juice dispensers, blenders, fruit crates, goblets, kit stools, globe pendants
    and a menu board);
  * reception desk, locker wall, entry mat, a wall replay screen and interior ceiling coves,
    beams, downlights and star dots;
  * outside: a paved forecourt walkway, a fire-pit lounge terrace and a dining set under an
    umbrella, palm planters, lanterns, festoon spans, bollards, a bike rack, bins, a lit
    pylon sign and a blade sign carrying the venue's invented name, plus rear-yard planting
    and a service door.
Repeated parts are instanced (one ISM actor per part); signs are TextRender actors; point
lights cast no shadows and are capped at 24 for the whole run (the rest is emissive).

Run in the live editor (PC session only):
    py "Scripts/par_vr_arcades.py"
Log: par_vr_arcades.txt next to this script. Safe to re-run: it destroys every pvax_ actor first.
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
import city_plan as CP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pvax_"
FOLDER = "City/Paradise/VrArcades"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SGM = SF + "MI/"
SG = "/Game/City/Signage/"
SH = "/Game/City/Shops/"
V2 = "/Game/Floors89/V2/"
OT = "/Game/City/Hangout/OldTown/"
EXT = "/Game/Exterior/Props/"
BE = "/Game/Bay/East/Infill/"
F9 = "/Game/Materials/Floor9/"
MATS = {
    # ground and paving
    "grass": [PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "band": [LX + "M_Lifex_PaverBand", LX + "M_Lifex_PaverBorder"],
    "paving": [SGM + "MI_SF_Paving", PD + "MI_ParkX_Pave"],
    "int_floor": [SF + "M_SF_InteriorFloor", PD + "MI_ParkX_Pave"],
    # stone and metal
    "stone": [PLZ + "M_PLZ_Stone"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Black"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "marble": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete", SF + "M_SF_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "black_stone": [SF + "M_SF_BlackStone", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "int_dark": [SF + "M_SF_IntDark", LX + "M_Lifex_Black"],
    "mirror": [BE + "M_Neix_Mirror", SF + "M_SF_Glass"],
    "shell_white": [PLZ + "M_PLZ_White", SF + "M_SF_PaleStone"],
    # glass and light
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "warm_glass": [SH + "M_SHOP_WarmGlass", SF + "M_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "lamp_glow": [LX + "M_Lifex_LampGlow", LX + "M_Lifex_BulbWarm"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SF + "M_SF_DrumGlow"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "warm_strip": [SF + "M_SF_WarmStrip", SG + "M_SGN_GlowWarm"],
    "neon_cyan": [SF + "M_SF_NeonCyan"],
    "neon_pink": [SF + "M_SF_NeonPink"],
    "neon_amber": [SF + "M_SF_NeonAmber"],
    "amber_glow": [SF + "M_SF_Amber", SF + "M_SF_NeonAmber"],
    "wire": [LX + "M_Lifex_Black", LX + "M_Lifex_Wire"],
    # fabrics (no browns)
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_red": [SF + "M_SF_AwningRed"],
    "velvet_navy": [SF + "M_SF_PlasterNavy", SF + "M_SF_ClothA"],
    "velvet_plum": [SF + "M_SF_ClothB"],
    "teal": [LX + "M_Lifex_AwningTeal"],
    "felt": [F9 + "M_F9_Felt", LX + "M_Lifex_AwningTeal"],
    # planting
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    # dressing
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "candle": [LX + "M_Lifex_Candle"],
    "art_a": [SF + "M_SF_ArtA", SF + "M_SF_ArtB"],
    "art_b": [SF + "M_SF_ArtB", SF + "M_SF_ArtA"],
}
TEXT_MAT = SF + "M_SF_Text"

# Real kit meshes (each optional at run time: a missing one is logged and its part skipped;
# the engine-shape parts stay). The Old Town kit is authored at real scale facing +x with its
# pivot on the floor (hang_oldtown.py); its single material slot is overridden here so no
# piece keeps a brown.
REAL = {
    "sofa_body": (OT + "SM_Hotx_sofa_body", ["velvet_navy"]),
    "sofa_cush": (OT + "SM_Hotx_sofa_cush", ["fabric_cream"]),
    "sofa_pillow": (OT + "SM_Hotx_sofa_pillow", ["fabric_sage"]),
    "sofa_legs": (OT + "SM_Hotx_sofa_legs", ["dark_metal"]),
    "arm_body": (OT + "SM_Hotx_arm_body", ["velvet_plum"]),
    "arm_cush": (OT + "SM_Hotx_arm_cush", ["fabric_cream"]),
    "arm_pillow": (OT + "SM_Hotx_arm_pillow", ["fabric_sage"]),
    "arm_legs": (OT + "SM_Hotx_arm_legs", ["dark_metal"]),
    "coffee_top": (OT + "SM_Hotx_coffee_top", ["stone_white"]),
    "coffee_legs": (OT + "SM_Hotx_coffee_legs", ["dark_metal"]),
    "dining_top": (OT + "SM_Hotx_dining_top", ["marble"]),
    "dining_base": (OT + "SM_Hotx_dining_base", ["dark_metal"]),
    "chair_frame": (OT + "SM_Hotx_chair_frame", ["dark_metal"]),
    "chair_pad": (OT + "SM_Hotx_chair_pad", ["fabric_sage"]),
    "counter_stone": (OT + "SM_Hotx_counter700_stone", ["stone"]),
    "counter_top": (OT + "SM_Hotx_counter700_top", ["marble"]),
    "counter_dark": (OT + "SM_Hotx_counter700_dark", ["dark_metal"]),
    "counter_brass": (OT + "SM_Hotx_counter700_brass", ["brass"]),
    "backbar_dark": (OT + "SM_Hotx_backbar700_dark", ["dark_metal"]),
    "backbar_shelf": (OT + "SM_Hotx_backbar700_shelf", ["glass"]),
    "stool_seat": (OT + "SM_Hotx_stool_seat", ["velvet_navy"]),
    "stool_frame": (OT + "SM_Hotx_stool_frame", ["dark_metal"]),
    "bottle": (OT + "SM_Hotx_bottle", ["bottle"]),
    "bottle2": (OT + "SM_Hotx_bottle2", ["bottle"]),
    "goblet": (OT + "SM_Hotx_goblet", ["glass"]),
    "candle": (OT + "SM_Hotx_candle", ["candle"]),
    "candle_dish": (OT + "SM_Hotx_candle_dish", ["brass"]),
    "planter_sq": (OT + "SM_Hotx_planter_sq_stone", ["planter"]),
    "planter_sq_soil": (OT + "SM_Hotx_planter_sq_soil", ["soil"]),
    "planter_sq_shrub": (OT + "SM_Hotx_planter_sq_shrub", ["shrub"]),
    "flower_w": (OT + "SM_Hotx_flower_w", ["flower_white"]),
    "flower_r": (OT + "SM_Hotx_flower_r", ["flower_red"]),
    "firepit_stone": (OT + "SM_Hotx_firepit_stone", ["stone"]),
    "firepit_ash": (OT + "SM_Hotx_firepit_ash", ["black"]),
    "firepit_coals": (OT + "SM_Hotx_firepit_coals", ["bulb_amber"]),
    "firepit_logs": (OT + "SM_Hotx_firepit_logs", ["black"]),
    "firepit_grate": (OT + "SM_Hotx_firepit_grate", ["dark_metal"]),
    "lantern_post": (OT + "SM_Hotx_lantern_post", ["dark_metal"]),
    "lantern_glass": (OT + "SM_Hotx_lantern_glass", ["lamp_glow"]),
    "festoon_post": (OT + "SM_Hotx_festoon_post", ["dark_metal"]),
    "bulb": (OT + "SM_Hotx_bulb", ["bulb_warm"]),
    "bulb_holder": (OT + "SM_Hotx_bulb_holder", ["dark_metal"]),
    "finial_bulb": (OT + "SM_Hotx_finial_bulb", ["bulb_warm"]),
    "sign_board": (OT + "SM_Hotx_sign560_board", ["black"]),
    "sign_brass": (OT + "SM_Hotx_sign560_brass", ["brass"]),
    "signpost": (OT + "SM_Hotx_signpost_dark", ["dark_metal"]),
    "umb_pole": (OT + "SM_Hotx_umb_pole", ["dark_metal"]),
    "umb_cream": (OT + "SM_Hotx_umb_canopy_cream", ["fabric_cream"]),
    "strip_glow": (OT + "SM_Hotx_strip_glow", ["bulb_warm"]),
    "pendant": (V2 + "SM_F89V2_globe_pendant", ["glass", "bulb_warm"]),
    "palm": (EXT + "SM_ext_palm", []),
    "shrub_ext": (EXT + "SM_ext_shrub", []),
}

VENUE_NAMES = ["HoloDive VR", "The Podarium", "FarSide Arcade", "Neon Reef VR",
               "Orbital Playhouse", "Second Self VR"]
VENUE_STEMS = ["Holo", "Pod", "Orbital", "Neon", "Far", "Second", "Mirror", "Void"]
VENUE_TAILS = ["Dive", "Playhouse", "Arcade", "Pods", "Reef", "Realm"]

DISTRICT_ORDER = ["techpark", "south", "campus", "cinema"]
SITE_W, SITE_D = 6200.0, 4600.0
FLAT_TOL = 250.0
WATER_TOL = 5.0
MAX_VENUES = 3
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

    def __init__(self, pool, stems, tails, tag):
        self.pool = list(pool)
        random.Random(OP.seed(tag + "-names")).shuffle(self.pool)
        self.stems = list(stems)
        self.tails = list(tails)
        self.rng = random.Random(OP.seed(tag + "-more"))
        self.used = set()

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        for _ in range(1000):
            n = f"{self.rng.choice(self.stems)} {self.rng.choice(self.tails)}"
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
    The label is set first, so a failure below still leaves a pvax_ actor the next run cleans."""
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "candle", "neon", "lamp", "star")


class Batch:
    """Queues instances by (part label, mesh, material keys), plus text signs and lights."""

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
def palm_planter(f, lx, ly, z0, h=300.0):
    """A square stone kit planter with soil, a clipped shrub ring and a palm."""
    f.mesh("palm_pl_stone", "planter_sq", lx, ly, z0)
    f.mesh("palm_pl_soil", "planter_sq_soil", lx, ly, z0)
    f.mesh("palm_pl_shrub", "planter_sq_shrub", lx, ly, z0)
    f.mesh_h("palm", "palm", lx, ly, z0 + 50.0, h)
    bump("palm planters")


def planter(f, lx, ly, z0):
    """A square stone kit planter with soil, a shrub and a ring of flowers."""
    f.mesh("pl_stone", "planter_sq", lx, ly, z0)
    f.mesh("pl_soil", "planter_sq_soil", lx, ly, z0)
    f.mesh("pl_shrub", "planter_sq_shrub", lx, ly, z0)
    for k in range(4):
        x, y = rel(0.0, 0.0, k * 90.0, 30.0, 0.0)
        f.mesh("pl_flower", "flower_w" if k % 2 else "flower_r", lx + x, ly + y, z0)
        f.mesh("pl_flower", "flower_r" if k % 2 else "flower_w", lx - x, ly - y, z0)
    bump("planters")


def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollards")


def waste_bin(f, lx, ly, z0):
    """A dark-metal litter bin with a slatted body, a steel rim and a domed lid."""
    f.cyl("bin_body", "dark_metal", lx, ly, z0, z0 + 84.0, 26.0)
    for k in range(12):
        x, y = rel(lx, ly, k * 30.0, 26.5, 0.0)
        f.box("bin_slat", "black", x, y, z0 + 6.0, z0 + 78.0, 2.0, 3.0, yaw=k * 30.0)
    f.cyl("bin_rim", "steel", lx, ly, z0 + 78.0, z0 + 86.0, 28.0)
    f.cyl("bin_lid", "black", lx, ly, z0 + 86.0, z0 + 92.0, 30.0)
    f.ell("bin_dome", "black", lx, ly, z0 + 92.0, 30.0, 30.0, 4.0)
    f.box("bin_chute", "int_dark", lx + 26.0, ly, z0 + 60.0, z0 + 76.0, 3.0, 22.0)
    bump("bins")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm kit bulbs between two points (above head height)."""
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
              math.degrees(math.atan2(dz, hl)))
    for p in pts[1:-1]:
        b.mesh("fest_holder", "bulb_holder", p[0], p[1], p[2], 1.0, 1.0, 1.0)
        b.mesh("fest_bulb", "bulb", p[0], p[1], p[2], 1.0, 1.0, 1.0)
    bump("festoon spans")


def lounge_sofa(f, lx, ly, z0, yaw=0.0, fabric="velvet_navy"):
    """A real 210 cm lounge sofa (kit body, cushions, pillows and legs). No people."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.mesh("sofa_body", "sofa_body", 0.0, 0.0, 0.0, mats=[fabric])
    sf.mesh("sofa_cush", "sofa_cush", 0.0, 0.0, 0.0)
    sf.mesh("sofa_pillow", "sofa_pillow", 0.0, 0.0, 0.0)
    sf.mesh("sofa_legs", "sofa_legs", 0.0, 0.0, 0.0)
    bump("sofas")


def armchair(f, lx, ly, z0, yaw=0.0):
    """A real 104 cm lounge armchair (kit body, cushion, pillow and legs)."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.mesh("arm_body", "arm_body", 0.0, 0.0, 0.0)
    sf.mesh("arm_cush", "arm_cush", 0.0, 0.0, 0.0)
    sf.mesh("arm_pillow", "arm_pillow", 0.0, 0.0, 0.0)
    sf.mesh("arm_legs", "arm_legs", 0.0, 0.0, 0.0)
    bump("armchairs")


def coffee_set(f, lx, ly, z0, yaw=0.0):
    """A low coffee table with a candle and a glass on top."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.mesh("coffee_top", "coffee_top", 0.0, 0.0, 0.0)
    cf.mesh("coffee_legs", "coffee_legs", 0.0, 0.0, 0.0)
    cf.mesh("coffee_candle_dish", "candle_dish", 0.0, 0.0, 46.0)
    cf.mesh("coffee_candle", "candle", 0.0, 0.0, 51.0)
    cf.mesh("coffee_goblet", "goblet", -18.0, 22.0, 46.0)
    bump("coffee tables")


def dining_set(f, lx, ly, z0, chairs=3, umbrella=None, dress=False):
    """A round marble dining table with kit chairs round it and an optional kit umbrella."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.mesh("dine_base", "dining_base", 0.0, 0.0, 0.0)
    tf.mesh("dine_top", "dining_top", 0.0, 0.0, 0.0)
    for k in range(chairs):
        a = 360.0 / chairs * k + (15.0 if chairs == 3 else 0.0)
        cx, cy = rel(0.0, 0.0, a, 104.0, 0.0)
        cf = tf.sub(cx, cy, a + 180.0)
        cf.mesh("dine_chair_frame", "chair_frame", 0.0, 0.0, 0.0)
        cf.mesh("dine_chair_pad", "chair_pad", 0.0, 0.0, 0.0)
    if umbrella:
        tf.mesh("umb_pole", "umb_pole", 0.0, 0.0, 0.0)
        tf.mesh("umb_canopy", umbrella, 0.0, 0.0, 0.0)
    if dress:
        tf.mesh("dine_candle_dish", "candle_dish", 0.0, 0.0, 73.0)
        tf.mesh("dine_candle", "candle", 0.0, 0.0, 78.0)
    bump("dining sets")


def lantern(f, lx, ly, z0):
    """A kit lantern post with its lit glass."""
    f.mesh("lantern_post", "lantern_post", lx, ly, z0)
    f.mesh("lantern_glass", "lantern_glass", lx, ly, z0)
    bump("lanterns")


def bike_rack(f, lx, ly, z0, yaw=0.0):
    """A bike rack of three steel hoops on a rail."""
    rf = f.sub(lx, ly, yaw, z0)
    rf.box("rack_rail", "steel", 0.0, 0.0, 0.0, 4.0, 280.0, 8.0)
    for i in (-1, 0, 1):
        x = i * 90.0
        for sy in (-30.0, 30.0):
            rf.cyl("rack_post", "steel", x, sy, 0.0, 80.0, 2.5)
        rf.rod("rack_top", "steel", x, 0.0, 80.0, 60.0, 2.5, roll=90.0)
    bump("bike racks")


def blade_sign(f, lx, ly, z0, venue_name):
    """A wide entry sign on two posts beside the walkway, its board carrying the venue name."""
    sf = f.sub(lx, ly, -90.0, z0)
    sf.mesh("blade_post", "signpost", 0.0, 0.0, 0.0, 1.0, 1.0, 1.4)
    sf.mesh("blade_board", "sign_board", 0.0, 0.0, 230.0)
    sf.mesh("blade_brass", "sign_brass", 0.0, 0.0, 230.0)
    sf.text("blade_name", venue_name, 5.0, 0.0, 230.0, 16.0, (230, 220, 200), yaw=0.0)
    bump("blade signs")


def pylon(f, lx, ly, z0, venue_name):
    """A lit pylon sign at the venue's street corner: a stone plinth, two posts and a
    brass-trimmed glow-faced board with the venue's invented name."""
    sf = f.sub(lx, ly, 0.0, z0)
    sf.box("py_base", "stone", 0.0, 0.0, -2.0, 10.0, 300.0, 340.0)
    for sy in (-140.0, 140.0):
        sf.box("py_post", "black", 0.0, sy, 8.0, 300.0, 12.0, 12.0)
        sf.box("py_post_cap", "brass", 0.0, sy, 296.0, 304.0, 16.0, 16.0)
    sf.box("py_frame", "black", 0.0, 0.0, 296.0, 394.0, 10.0, 320.0)
    sf.box("py_frame_top", "brass", 0.0, 0.0, 394.0, 400.0, 14.0, 324.0)
    sf.box("py_face", "glow_warm", 5.5, 0.0, 306.0, 390.0, 1.0, 300.0)
    sf.text("py_name", venue_name, 7.5, 0.0, 348.0, 20.0, (60, 38, 14), yaw=0.0)
    bump("pylon signs")


def fire_pit(f, lx, ly, z0):
    """A real kit fire pit: stone ring, ash, glowing coals, logs and grate, with flames."""
    f.mesh("fire_stone", "firepit_stone", lx, ly, z0)
    f.mesh("fire_ash", "firepit_ash", lx, ly, z0)
    f.mesh("fire_coals", "firepit_coals", lx, ly, z0)
    f.mesh("fire_logs", "firepit_logs", lx, ly, z0)
    f.mesh("fire_grate", "firepit_grate", lx, ly, z0)
    for k in range(6):
        fx, fy = rel(lx, ly, k * 60.0, 18.0, 0.0)
        f.ell("fire_flame", "bulb_amber", fx, fy, z0 + 58.0 + (k % 2) * 6.0, 5.0, 5.0, 12.0)
    bump("fire pits")


# ------------------------------------------------------------------ VR pieces
def vr_pod(f, lx, ly, z0, yaw, accent_mk):
    """One glossy VR pod facing local +x: a floor mat with an accent border, a dark plinth,
    a white egg shell with an LED equator ring, a dark visor opening with a glowing screen,
    seat and back cushions, a footrest, a headset stand and two controllers on the footrest."""
    pf = f.sub(lx, ly, yaw, z0)
    pf.box("pod_mat", "black", 10.0, 0.0, 0.0, 1.8, 280.0, 240.0)
    for sy in (-1.0, 1.0):
        pf.box("pod_mat_edge", accent_mk, 10.0, sy * 116.0, 1.8, 2.4, 280.0, 8.0)
    for sx in (-1.0, 1.0):
        pf.box("pod_mat_edge", accent_mk, 10.0 + sx * 136.0, 0.0, 1.8, 2.4, 8.0, 224.0)
    pf.box("pod_plinth", "black_stone", -25.0, 0.0, 1.8, 16.0, 200.0, 180.0)
    pf.box("pod_plinth_top", "dark_metal", -25.0, 0.0, 16.0, 19.0, 190.0, 170.0)
    # glossy shell: an ellipsoid whose bottom sits on the plinth top (centre z 126, rz 112)
    pf.ell("pod_shell", "shell_white", -30.0, 0.0, 131.0, 92.0, 84.0, 112.0)
    pf.cyl("pod_ring", accent_mk, -30.0, 0.0, 128.0, 134.0, 93.0, 85.0)
    # visor opening on the front (+x) face, proud of the curved shell by a few cm at its edges
    pf.box("pod_visor_frame", "dark_metal", 52.0, 0.0, 66.0, 168.0, 8.0, 88.0)
    pf.box("pod_visor", "black", 57.0, 0.0, 72.0, 162.0, 4.0, 72.0)
    pf.box("pod_screen", accent_mk, 59.5, 0.0, 104.0, 142.0, 1.2, 48.0)
    pf.box("pod_screen_bar", "glow_white", 60.2, 0.0, 132.0, 136.0, 1.0, 32.0)
    # seat, backrest and footrest in front of the shell
    pf.box("pod_back", "velvet_navy", 38.0, 0.0, 50.0, 108.0, 20.0, 100.0)
    pf.box("pod_seat", "fabric_cream", 82.0, 0.0, 38.0, 56.0, 95.0, 100.0)
    pf.box("pod_seat_base", "dark_metal", 82.0, 0.0, 16.0, 38.0, 85.0, 88.0)
    pf.box("pod_foot", "black_stone", 138.0, 0.0, 14.0, 32.0, 55.0, 84.0)
    pf.box("pod_foot_top", "dark_metal", 138.0, 0.0, 32.0, 35.0, 50.0, 78.0)
    # headset stand with a headset, and two controllers resting on the footrest
    pf.cyl("pod_stand_post", "steel", 118.0, 84.0, 1.8, 96.0, 3.0)
    pf.cyl("pod_stand_base", "black", 118.0, 84.0, 1.8, 6.0, 14.0)
    pf.box("pod_headset", "black", 118.0, 84.0, 96.0, 112.0, 16.0, 26.0)
    pf.box("pod_headset_band", "dark_metal", 118.0, 84.0, 110.0, 114.0, 10.0, 24.0)
    pf.box("pod_headset_lens", accent_mk, 127.0, 84.0, 100.0, 108.0, 1.5, 20.0)
    for cy in (-16.0, 16.0):
        pf.boxc("pod_controller", "black", 138.0, cy, 41.0, 22.0, 9.0, 12.0)
        pf.ell("pod_controller_ring", "dark_metal", 146.0, cy, 46.0, 6.0, 6.0, 3.0)
    bump("VR pods")


def standing_station(f, lx, ly, z0, yaw, accent_mk):
    """A free-roam VR station: a totem with a tilted glowing screen, a headset stand with a
    headset, and a floor mat with an accent border."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("st_mat", "black", 10.0, 0.0, 0.0, 1.8, 240.0, 200.0)
    for sy in (-1.0, 1.0):
        sf.box("st_mat_edge", accent_mk, 10.0, sy * 96.0, 1.8, 2.4, 240.0, 8.0)
    sf.box("st_post", "black", -70.0, 0.0, 1.8, 150.0, 18.0, 18.0)
    sf.box("st_base", "dark_metal", -70.0, 0.0, 1.8, 10.0, 70.0, 70.0)
    sf.box("st_frame", "dark_metal", -58.0, 0.0, 128.0, 196.0, 6.0, 110.0, pitch=-10.0)
    sf.box("st_screen", accent_mk, -54.5, 0.0, 134.0, 190.0, 1.2, 94.0, pitch=-10.0)
    sf.cyl("st_stand_post", "steel", 60.0, 60.0, 1.8, 98.0, 3.0)
    sf.cyl("st_stand_base", "black", 60.0, 60.0, 1.8, 6.0, 14.0)
    sf.box("st_headset", "black", 60.0, 60.0, 98.0, 114.0, 16.0, 26.0)
    sf.box("st_headset_lens", accent_mk, 69.0, 60.0, 102.0, 110.0, 1.5, 20.0)
    bump("VR stations")


def juice_bar(f, lx, ly, z0, ceil, yaw=0.0):
    """The juice bar: a real 700 cm kit counter with a brass rail, three juice dispensers,
    blenders and fruit crates on the top, a lit back-bar with glass shelves, bottles and
    glasses, five kit stools, globe pendants and a menu board."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.mesh("bar_stone", "counter_stone", 0.0, 0.0, 0.0)
    bf.mesh("bar_top", "counter_top", 0.0, 0.0, 0.0)
    bf.mesh("bar_dark", "counter_dark", 0.0, 0.0, 0.0)
    bf.mesh("bar_brass", "counter_brass", 0.0, 0.0, 0.0)
    bf.mesh("bar_back_dark", "backbar_dark", -220.0, 0.0, 0.0)
    bf.mesh("bar_back_shelf", "backbar_shelf", -220.0, 0.0, 0.0)
    for z in (61.0, 105.0, 149.0, 193.0):
        bf.box("bar_shelf_glow", "warm_strip", -220.0, 0.0, z - 2.0, z - 1.2, 2.0, 640.0)
        for k in range(9):
            yy = -300.0 + k * 75.0
            bf.mesh("bar_bottle", "bottle" if (k + int(z)) % 2 else "bottle2", -220.0, yy, z)
    # juice dispensers on the counter top, with coloured juice inside glass cylinders
    for k, yy in enumerate((-240.0, 0.0, 240.0)):
        mk = ("amber_glow", "teal", "neon_pink")[k]
        bf.cyl("juice_base", "steel", -18.0, yy, 109.0, 117.0, 17.0)
        bf.cyl("juice_glass", "glass", -18.0, yy, 117.0, 157.0, 15.0)
        bf.cyl("juice_fill", mk, -18.0, yy, 119.0, 149.0, 13.0)
        bf.cyl("juice_lid", "dark_metal", -18.0, yy, 157.0, 163.0, 16.0)
        bf.box("juice_tap", "brass", -4.0, yy, 128.0, 138.0, 12.0, 5.0)
    # blenders and fruit crates at the counter ends, goblets and candles along the top
    for yy in (-320.0, 320.0):
        bf.box("blender_base", "dark_metal", 6.0, yy, 109.0, 121.0, 24.0, 24.0)
        bf.cyl("blender_jar", "glass", 6.0, yy, 121.0, 143.0, 11.0, 9.0)
        bf.box("blender_lid", "black", 6.0, yy, 143.0, 147.0, 20.0, 20.0)
        bf.box("crate", "dark_metal", -22.0, yy, 109.0, 127.0, 36.0, 48.0)
        for oy in (-12.0, 0.0, 12.0):
            bf.ell("crate_fruit", "amber_glow", -22.0, yy + oy, 132.0, 7.0, 7.0, 6.0)
    for k in range(5):
        bf.mesh("bar_goblet", "goblet", 10.0, -280.0 + k * 140.0, 109.0)
    for k in range(5):
        sf = bf.sub(72.0, -280.0 + k * 140.0, 180.0)
        sf.mesh("bar_stool_seat", "stool_seat", 0.0, 0.0, 0.0)
        sf.mesh("bar_stool_frame", "stool_frame", 0.0, 0.0, 0.0)
    for sy in (-220.0, 0.0, 220.0):
        if "pendant" in MESH:
            bf.mesh("bar_pendant", "pendant", 10.0, sy, 300.0, 1.0, hang=True)
        else:
            bf.ell("bar_globe", "bulb_warm", 10.0, sy, 296.0, 9.0, 9.0, 11.0)
        bf.cyl("bar_cord", "black", 10.0, sy, 300.0, ceil, 1.0)
    bf.mesh("bar_strip", "strip_glow", 50.0, 0.0, 96.0, 6.0, sy=1.0, sz=1.0, yaw=90.0)
    # menu board on the back-bar face, facing the stools
    bf.box("menu_board", "int_dark", -196.0, 0.0, 196.0, 262.0, 4.0, 520.0)
    bf.text("menu", "FRESH JUICE  •  SMOOTHIES", -192.0, 0.0, 232.0, 15.0, (255, 214, 150), yaw=0.0)
    bump("juice bars")


def reception_desk(f, lx, ly, z0, yaw=0.0):
    """Entry reception desk: a stone front with a brass kick, a marble top with an accent
    glow strip under it, two small screens and a planter at each end."""
    rf = f.sub(lx, ly, yaw, z0)
    rf.box("desk_front", "stone_dark", 0.0, 0.0, 0.0, 104.0, 70.0, 320.0)
    rf.box("desk_kick", "brass", 36.0, 0.0, 0.0, 10.0, 3.0, 320.0)
    rf.box("desk_top", "marble", 6.0, 0.0, 104.0, 110.0, 92.0, 350.0)
    rf.box("desk_glow", "warm_strip", 44.0, 0.0, 98.0, 104.0, 2.0, 320.0)
    rf.box("desk_panel", "int_dark", 36.5, 0.0, 30.0, 84.0, 1.5, 260.0)
    for sy in (-90.0, 90.0):
        rf.box("desk_screen_neck", "dark_metal", -14.0, sy, 110.0, 128.0, 6.0, 6.0)
        rf.box("desk_screen", "neon_cyan", -10.0, sy, 128.0, 156.0, 3.0, 52.0, pitch=-12.0)
    rf.mesh("desk_plant_l", "planter_sq", 0.0, -210.0, 0.0)
    rf.mesh("desk_plant_l_shrub", "planter_sq_shrub", 0.0, -210.0, 0.0)
    rf.mesh("desk_plant_r", "planter_sq", 0.0, 210.0, 0.0)
    rf.mesh("desk_plant_r_shrub", "planter_sq_shrub", 0.0, 210.0, 0.0)
    bump("reception desks")


def locker_wall(f, lx, ly, z0, yaw=0.0):
    """A locker wall: a dark carcass with two rows of six doors, proud faces and handles."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("locker_body", "int_dark", 0.0, 0.0, 0.0, 196.0, 36.0, 880.0)
    lf.box("locker_top", "dark_metal", 0.0, 0.0, 196.0, 202.0, 44.0, 900.0)
    for row in range(2):
        z0r = 12.0 + row * 96.0
        for k in range(6):
            yy = -365.0 + k * 146.0
            mk = "dark_metal" if (k + row) % 2 else "black_stone"
            lf.box("locker_door", mk, 19.0, yy, z0r, z0r + 84.0, 3.0, 128.0)
            lf.box("locker_vent", "black", 21.0, yy, z0r + 64.0, z0r + 72.0, 1.2, 80.0)
            lf.box("locker_handle", "brass", 22.0, yy + 48.0, z0r + 34.0, z0r + 52.0, 3.0, 6.0)
    bump("locker walls")


# ------------------------------------------------------------------ the hall
HALL_L = 3400.0         # hall length (x)
HALL_W = 2400.0         # hall depth (y)
HALL_H = 560.0
CEIL = HALL_H - 60.0
FLR = 6.0               # interior floor top, above the pad
HALL_HY = 350.0         # hall centre offset in the site frame (forecourt to the south)
ACCENTS = ["neon_cyan", "neon_pink", "neon_amber"]
ACCENT_RGB = {"neon_cyan": (120, 230, 255), "neon_pink": (255, 120, 210), "neon_amber": (255, 190, 110)}


def hall_shell(b, cx, cy, pz, venue_name, accent_mk):
    """The hall: stone slab and interior floor, solid north and end walls with art, ribs and
    sconces, a glass curtain front with mullions, transom and doors on its outside face, a
    columned entry canopy, a lit name band, a deep roof slab with parapet and roof plant,
    and an interior ceiling with coves, beams, downlights and star dots."""
    f = Frame(b, cx, cy, pz, 0.0)
    hf = f.sub(0.0, HALL_HY, 0.0, 0.0)
    W, D, H = HALL_L, HALL_W, HALL_H
    x1 = W / 2.0
    y0, y1 = -D / 2.0, D / 2.0
    # floor: a stone slab edge, a concrete bed and the interior floor field
    hf.box("hall_slab", "stone", 0.0, 0.0, 0.0, 1.0, W + 120.0, D + 120.0)
    hf.box("hall_floor", "concrete", 0.0, 0.0, 1.0, 4.0, W, D)
    hf.box("hall_floor_in", "int_floor", 0.0, 0.0, 4.0, FLR, W - 40.0, D - 40.0)
    hf.box("hall_floor_bn", "band", 0.0, y1 - 60.0, FLR, FLR + 0.6, W - 80.0, 60.0)
    hf.box("hall_floor_bs", "band", 0.0, y0 + 60.0, FLR, FLR + 0.6, W - 80.0, 60.0)
    # the envelope: deep roof slab with a black edge, brass cap, parapet and roof plant
    hf.box("hall_roof_edge", "black", 0.0, 0.0, H - 26.0, H, W + 164.0, D + 164.0)
    hf.box("hall_roof", "concrete", 0.0, 0.0, H, H + 36.0, W + 160.0, D + 160.0)
    hf.box("hall_roof_cap", "brass", 0.0, 0.0, H + 36.0, H + 40.0, W + 168.0, D + 168.0)
    hf.box("parapet_w", "dark_metal", -x1 - 64.0, 0.0, H + 40.0, H + 66.0, 24.0, D + 120.0)
    hf.box("parapet_e", "dark_metal", x1 + 64.0, 0.0, H + 40.0, H + 66.0, 24.0, D + 120.0)
    hf.box("parapet_n", "dark_metal", 0.0, y1 + 64.0, H + 40.0, H + 66.0, W + 152.0, 24.0)
    hf.box("parapet_s", "dark_metal", 0.0, y0 - 64.0, H + 40.0, H + 66.0, W + 152.0, 24.0)
    for k in range(3):
        hf.box("roof_plant", "steel", -900.0 + k * 900.0, 300.0, H + 40.0, H + 100.0, 300.0, 220.0)
        hf.box("roof_plant_vent", "dark_metal", -900.0 + k * 900.0, 300.0, H + 100.0, H + 110.0, 260.0, 180.0)
    hf.box("roof_ac", "steel", 1200.0, -700.0, H + 40.0, H + 96.0, 360.0, 260.0)
    hf.box("roof_ac_fan", "dark_metal", 1200.0, -700.0, H + 96.0, H + 104.0, 200.0, 200.0)
    # corner columns, proud of the walls outside
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            hf.box("corner_col", "black_stone", sx * (x1 - 6.0), sy * (y1 - 6.0), 0.0, H - 26.0, 56.0, 56.0)
    # rear wall (north): dark panels either side of the glass exit opening, stone wainscot
    # with a brass cap in the same segments, framed art, sconces and an accent strip
    for bx, bw in ((-1597.5, 205.0), (197.5, 3005.0)):
        hf.box("hall_back", "int_dark", bx, y1 - 10.0, FLR, H - 26.0, bw, 20.0)
        hf.box("hall_back_base", "stone_dark", bx, y1 - 22.0, FLR, 96.0, bw - 40.0, 4.0)
        hf.box("hall_back_cap", "brass", bx, y1 - 23.0, 96.0, 100.0, bw - 40.0, 6.0)
    hf.box("hall_back_neon", accent_mk, 0.0, y1 - 28.0, 428.0, 436.0, W - 400.0, 3.0)
    for ax, mk in ((-1100.0, "art_a"), (0.0, "art_b"), (1100.0, "art_a")):
        hf.box("art_frame", "brass", ax, y1 - 22.0, 170.0, 310.0, 640.0, 4.0)
        hf.box("art_panel", mk, ax, y1 - 26.0, 182.0, 298.0, 600.0, 3.0)
    for sx in (-1580.0, 1500.0):
        hf.box("sconce", "bulb_warm", sx, y1 - 24.0, 300.0, 340.0, 30.0, 4.0)
    hf.box("rear_door_glass", "glass", -1400.0, y1 - 8.0, FLR, 318.0, 190.0, 3.0)
    hf.box("rear_door_top", "brass", -1400.0, y1 - 7.0, 320.0, 326.0, 200.0, 6.0)
    for dx in (-1448.0, -1352.0):
        hf.box("rear_door_pull", "brass", dx, y1 - 14.0, 110.0, 210.0, 4.0, 4.0)
    # end walls (east and west): stone ribs inside, a warm strip and a replay screen on the west wall
    for sx in (-1.0, 1.0):
        hf.box("end_wall", "stone_dark", sx * (x1 - 10.0), 0.0, FLR, H - 26.0, 20.0, D)
        hf.box("end_strip", "warm_strip", sx * (x1 - 24.0), 0.0, 420.0, 428.0, 3.0, D - 300.0)
        for ry in (-900.0, -300.0, 300.0, 900.0):
            hf.box("end_rib", "int_dark", sx * (x1 - 24.0), ry, FLR, H - 26.0, 8.0, 36.0)
    hf.box("replay_frame", "black", -x1 + 26.0, 0.0, 300.0, 470.0, 6.0, 1500.0)
    hf.box("replay_screen", accent_mk, -x1 + 30.0, 0.0, 312.0, 458.0, 1.5, 1420.0)
    hf.text("replay", "LIVE PLAY", -x1 + 34.0, 0.0, 388.0, 34.0, (20, 24, 30), yaw=0.0)
    # glass curtain front (south): header, panes between mullions, transom, sill and doors.
    # The panes butt the door leaves at x -250..250 with a mullion over each reveal.
    hf.box("front_header", "int_dark", 0.0, y0 + 10.0, 360.0, H - 26.0, W, 20.0)
    hf.box("front_sill", "stone", 0.0, y0 + 10.0, 0.0, 8.0, W, 30.0)
    hf.box("front_transom", "black", 0.0, y0 + 10.0, 354.0, 366.0, W, 14.0)
    for px in (-1430.0, -970.0, -510.0, 510.0, 970.0, 1430.0):
        hf.box("front_glass", "glass", px, y0 + 10.0, FLR, 354.0, 440.0, 4.0)
    for mx in (-1650.0, -1190.0, -730.0, -270.0, 270.0, 730.0, 1190.0, 1650.0):
        hf.box("front_mullion", "black", mx, y0 + 10.0, FLR, 366.0, 12.0, 16.0)
    for dx in (-130.0, 130.0):
        hf.box("door_leaf", "warm_glass", dx, y0 + 12.0, FLR, 320.0, 240.0, 4.0)
        hf.box("door_top", "black", dx, y0 + 12.0, 320.0, 334.0, 248.0, 8.0)
    for dx in (-34.0, 34.0):
        hf.box("door_pull", "brass", dx, y0 + 2.0, 110.0, 210.0, 5.0, 5.0)
    # lit name band on the header's outside face, with the venue's name facing the forecourt
    hf.box("name_band", accent_mk, 0.0, y0 - 6.0, 402.0, 498.0, 2200.0, 10.0)
    hf.box("name_band_trim", "brass", 0.0, y0 - 6.0, 498.0, 504.0, 2200.0, 10.0)
    hf.text("venue_name", venue_name.upper(), 0.0, y0 - 14.0, 452.0, 46.0, (24, 28, 34), yaw=-90.0)
    # entry canopy on two columns, with an accent strip under its front edge
    hf.box("canopy", "concrete", 0.0, y0 - 220.0, 330.0, 342.0, 1240.0, 440.0)
    hf.box("canopy_edge", "black", 0.0, y0 - 434.0, 318.0, 330.0, 1240.0, 12.0)
    hf.box("canopy_glow", accent_mk, 0.0, y0 - 428.0, 312.0, 318.0, 1100.0, 2.0)
    for cxp in (-520.0, 520.0):
        hf.box("canopy_col", "black", cxp, y0 - 380.0, 0.0, 330.0, 16.0, 16.0)
        hf.box("canopy_col_base", "stone", cxp, y0 - 380.0, 0.0, 8.0, 34.0, 34.0)
    hf.box("entry_step", "stone", 0.0, y0 - 60.0, 0.0, 6.0, 700.0, 120.0)
    # interior ceiling: panel, accent cove, beams, downlight discs and star dots
    hf.box("ceiling", "int_dark", 0.0, 0.0, 502.0, 518.0, W - 100.0, D - 100.0)
    hf.box("cove_n", accent_mk, 0.0, y1 - 70.0, 494.0, 500.0, W - 200.0, 6.0)
    hf.box("cove_s", accent_mk, 0.0, y0 + 70.0, 494.0, 500.0, W - 200.0, 6.0)
    hf.box("cove_w", "warm_strip", -x1 + 70.0, 0.0, 494.0, 500.0, 6.0, D - 200.0)
    hf.box("cove_e", "warm_strip", x1 - 70.0, 0.0, 494.0, 500.0, 6.0, D - 200.0)
    for by in (-750.0, 0.0, 750.0):
        hf.box("beam", "black", 0.0, by, 468.0, 502.0, W - 100.0, 42.0)
    for dx in (-1200.0, -400.0, 400.0, 1200.0):
        for dy in (-375.0, 375.0):
            hf.cyl("downlight", "bulb_warm", dx, dy, 466.0, 470.0, 9.0)
    rng = random.Random(OP.seed("pvax-stars-" + venue_name))
    for _ in range(48):
        hf.ell("star", rng.choice(("glow_white", accent_mk, "bulb_warm")),
               rng.uniform(-1500.0, 1500.0), rng.uniform(-1000.0, 1000.0), 500.0, 3.5, 3.5, 2.0)
    bump("hall shells")
    return hf


def build_interior(b, cx, cy, pz, venue_name, accent_mk):
    """Pods, arena, viewing lounge, juice bar, reception and lockers inside the hall."""
    f = Frame(b, cx, cy, pz, 0.0)
    hf = f.sub(0.0, HALL_HY, 0.0, FLR)
    # free-roam arena floor inlay at the west-centre, with corners clear of the pods
    ax0, ax1, ay0, ay1 = -1050.0, 250.0, -750.0, 250.0
    for sy in (ay0, ay1):
        hf.box("arena_edge", accent_mk, (ax0 + ax1) / 2.0, sy, 0.0, 0.8, ax1 - ax0, 6.0)
    for sx in (ax0, ax1):
        hf.box("arena_edge", accent_mk, sx, (ay0 + ay1) / 2.0, 0.0, 0.8, 6.0, ay1 - ay0)
    # tracking-camera posts at the arena corners
    for sx, sy in ((ax0, ay0), (ax0, ay1), (ax1, ay0), (ax1, ay1)):
        hf.cyl("track_post", "steel", sx, sy, 0.0, 262.0, 4.0)
        hf.cyl("track_base", "black", sx, sy, 0.0, 8.0, 16.0)
        hf.box("track_cam", "black", sx, sy, 238.0, 260.0, 22.0, 28.0)
        hf.box("track_lens", accent_mk, sx, sy, 244.0, 254.0, 24.0, 10.0)
    bump("tracking posts", 4)
    # standing stations at the arena's east edge, facing west into it
    standing_station(hf, 420.0, -520.0, 0.0, 180.0, accent_mk)
    standing_station(hf, 420.0, -60.0, 0.0, 180.0, accent_mk)
    # pod rows: six along the north wall facing south to the lounge, three along the west
    # wall facing the arena, and one more at the arena's north-west corner facing east
    for px in (-1100.0, -600.0, -100.0, 400.0, 900.0, 1400.0):
        vr_pod(hf, px, 800.0, 0.0, -90.0, accent_mk)
    for py in (-650.0, -200.0, 250.0):
        vr_pod(hf, -1480.0, py, 0.0, 0.0, accent_mk)
    vr_pod(hf, -1150.0, 420.0, 0.0, 0.0, accent_mk)
    # glass rail between the lounge and the pod aisle, brass top rail on black posts
    hf.box("rail_glass", "glass", 840.0, 380.0, 12.0, 188.0, 800.0, 3.0)
    hf.box("rail_top", "brass", 840.0, 380.0, 188.0, 196.0, 820.0, 8.0)
    hf.box("rail_kick", "black", 840.0, 380.0, 0.0, 12.0, 820.0, 10.0)
    for px in (460.0, 660.0, 860.0, 1060.0, 1240.0):
        hf.box("rail_post", "black", px, 380.0, 0.0, 196.0, 8.0, 8.0)
    bump("glass rails")
    # viewing lounge: one long rug under the whole group, sofas and armchairs south of the
    # rail facing the pods, coffee tables in front of them
    hf.box("lounge_rug", "velvet_plum", 900.0, -330.0, 0.0, 1.6, 1500.0, 520.0)
    for sx in (650.0, 1150.0):
        lounge_sofa(hf, sx, -480.0, 1.6, yaw=90.0)
        coffee_set(hf, sx, -190.0, 1.6, yaw=90.0)
    armchair(hf, 380.0, -480.0, 1.6, yaw=90.0)
    coffee_set(hf, 380.0, -220.0, 1.6, yaw=90.0)
    armchair(hf, 1420.0, -480.0, 1.6, yaw=90.0)
    # juice bar along the east wall, its front facing west into the lounge; its sign on the
    # wall between the end-wall ribs, facing west
    juice_bar(hf, 1380.0, 250.0, 0.0, CEIL, yaw=180.0)
    hf.text("juice_sign", "JUICE BAR", 1674.0, 600.0, 330.0, 30.0, ACCENT_RGB[accent_mk], yaw=180.0)
    # reception desk west of the doors, locker wall along the south-west wall (turned 90
    # degrees so its length runs along x and its doors face into the hall), entry mat
    reception_desk(hf, -520.0, -960.0, 0.0, yaw=-90.0)
    locker_wall(hf, -1200.0, -1150.0, 0.0, yaw=90.0)
    hf.boxc("entry_mat", "black", 0.0, -900.0, 0.9, 560.0, 420.0, 1.8)
    hf.boxc("entry_mat_band", accent_mk, 0.0, -900.0, 2.1, 480.0, 340.0, 0.6)
    # interior neon sign over the pods on the north wall
    hf.text("neon_sign", venue_name.upper(), 200.0, 1168.0, 380.0, 38.0, ACCENT_RGB[accent_mk], yaw=-90.0)
    bump("viewing lounges")
    # interior lights (emissive does most of the work; these lift the rooms)
    hf.light("pod_light", -400.0, 700.0, 430.0, 200.0, 1600.0, ACCENT_RGB[accent_mk])
    hf.light("arena_light", -400.0, -250.0, 430.0, 180.0, 1400.0, (200, 215, 255))
    hf.light("lounge_light", 900.0, -300.0, 380.0, 200.0, 1400.0, (255, 205, 150))
    hf.light("bar_light", 1380.0, 250.0, 340.0, 200.0, 1000.0, (255, 205, 150))
    hf.light("entry_light", 0.0, -900.0, 380.0, 160.0, 1100.0, (255, 205, 150))


def build_exterior(b, cx, cy, pz, venue_name, accent_mk):
    """Forecourt and rear yard: walkway, fire-pit terrace, dining set, planting, signs,
    bollards, a bike rack and bins."""
    f = Frame(b, cx, cy, pz, 0.0)
    # forecourt walkway from the pad's south edge to the entry canopy, with a centre band
    f.box("fore_walk", "paving", 0.0, -1575.0, 0.0, 0.6, 900.0, 1450.0)
    f.box("fore_walk_band", "band", 0.0, -1575.0, 0.6, 1.2, 300.0, 1450.0)
    # fire-pit terrace west of the walkway: pit in the middle, seating facing it
    fire_pit(f, -1800.0, -1600.0, 0.0)
    lounge_sofa(f, -2080.0, -1600.0, 0.0, yaw=0.0)
    lounge_sofa(f, -1520.0, -1600.0, 0.0, yaw=180.0, fabric="velvet_plum")
    armchair(f, -1800.0, -1320.0, 0.0, yaw=-90.0)
    armchair(f, -1800.0, -1880.0, 0.0, yaw=90.0)
    f.box("terrace_deck", "stone", -1800.0, -1600.0, 0.0, 0.8, 1500.0, 1300.0)
    # dining set east of the walkway under an umbrella
    dining_set(f, 1750.0, -1600.0, 0.0, chairs=4, umbrella="umb_cream", dress=True)
    f.box("dine_deck", "stone", 1750.0, -1600.0, 0.0, 0.8, 900.0, 900.0)
    # festoon posts over the fire-pit terrace, wires above head height
    posts = []
    for px, py in ((-2600.0, -2200.0), (-800.0, -2200.0), (-2600.0, -1100.0), (-800.0, -1100.0)):
        f.mesh("pat_post", "festoon_post", px, py, 0.0)
        f.mesh("pat_post_finial", "finial_bulb", px, py, 416.0)
        posts.append((cx + px, cy + py, pz + 400.0))
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[1][0], posts[1][1], posts[1][2])
    festoon(b, posts[2][0], posts[2][1], posts[2][2], posts[3][0], posts[3][1], posts[3][2])
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[2][0], posts[2][1], posts[2][2], sag=50.0)
    festoon(b, posts[1][0], posts[1][1], posts[1][2], posts[3][0], posts[3][1], posts[3][2], sag=50.0)
    # planting: palm planters at the corners and flanking the entry, flower planters along
    # the hall front, lanterns on the walkway, and low shrubs round the pad edges
    for px, py in ((-2800.0, -2000.0), (2800.0, -2000.0), (-2800.0, 2000.0), (2800.0, 2000.0),
                   (-900.0, -1000.0), (900.0, -1000.0)):
        palm_planter(f, px, py, 0.0, h=280.0)
    for px in (-1500.0, -1050.0, 1050.0, 1500.0):
        planter(f, px, -1080.0, 0.0)
    for px, py in ((-620.0, -1400.0), (620.0, -1400.0), (-620.0, -2050.0), (620.0, -2050.0)):
        lantern(f, px, py, 0.0)
    for k in range(9):
        f.mesh_h("apron_shrub", "shrub_ext", -2800.0 + k * 700.0, -SITE_D / 2.0 - 150.0, -12.0, 90.0)
        f.mesh_h("apron_shrub", "shrub_ext", -2800.0 + k * 700.0, SITE_D / 2.0 + 150.0, -12.0, 90.0)
    for k in range(7):
        f.mesh_h("apron_shrub", "shrub_ext", -SITE_W / 2.0 - 150.0, -1800.0 + k * 600.0, -12.0, 90.0)
        f.mesh_h("apron_shrub", "shrub_ext", SITE_W / 2.0 + 150.0, -1800.0 + k * 600.0, -12.0, 90.0)
    # signs, bollards, bike rack and bins
    pylon(f, 2600.0, -1900.0, 0.0, venue_name)
    blade_sign(f, 720.0, -1250.0, 0.0, venue_name)
    for px in (-400.0, 0.0, 400.0):
        bollard(f, px, -2180.0, 0.0)
    for px in (-620.0, 620.0):
        bollard(f, px, -1280.0, 0.0)
    bike_rack(f, 1250.0, -1000.0, 0.0)
    waste_bin(f, -560.0, -1500.0, 0.0)
    waste_bin(f, 2450.0, -1250.0, 0.0)
    # rear yard: service door on the hall's north face outside, planters, a bike rack and a bin
    f.box("service_door", "dark_metal", -800.0, HALL_HY + HALL_W / 2.0 + 6.0, 0.0, 300.0, 180.0, 12.0)
    f.box("service_door_frame", "black", -800.0, HALL_HY + HALL_W / 2.0 + 15.0, 300.0, 312.0, 200.0, 6.0)
    f.box("service_step", "stone", -800.0, HALL_HY + HALL_W / 2.0 + 70.0, 0.0, 6.0, 320.0, 140.0)
    lantern(f, -560.0, HALL_HY + HALL_W / 2.0 + 120.0, 0.0)
    bike_rack(f, 900.0, 1950.0, 0.0, yaw=90.0)
    waste_bin(f, -1250.0, 1750.0, 0.0)
    for px in (-2200.0, 2200.0):
        planter(f, px, 2000.0, 0.0)
    b.light("patio_light", cx - 1800.0, cy - 1600.0, pz + 340.0, 200.0, 1300.0, (255, 205, 150))
    b.light("fore_light", cx, cy - 1700.0, pz + 360.0, 180.0, 1200.0, (255, 205, 150))
    bump("forecourts")


def build_venue(b, cx, cy, pz, venue_name, accent_mk):
    """The whole arcade on its pad frame (axis-aligned, centre cx, cy, pad top pz)."""
    hall_shell(b, cx, cy, pz, venue_name, accent_mk)
    build_interior(b, cx, cy, pz, venue_name, accent_mk)
    build_exterior(b, cx, cy, pz, venue_name, accent_mk)


def pad(b, cx, cy, gz, hw, hd, base):
    """The venue's ground: a grass apron, a paved pad, a paver band and a low kerb ring,
    its body taken down to `base` so a sloped lot never leaves it floating.
    Returns the pad top the venue stands on."""
    f = Frame(b, cx, cy, gz, 0.0)
    gx, gd = hw + 300.0, hd + 300.0                      # grass apron past the kerb
    zb = base - gz                                      # pad body bottom, in the frame
    f.box("grass_soil", "soil", 0.0, 0.0, zb, 2.0, 2 * gx, 2 * gd)
    f.box("grass_top", "grass", 0.0, 0.0, 2.0, 6.0, 2 * gx, 2 * gd)
    f.box("pad_body", "soil", 0.0, 0.0, zb, 12.0, 2 * hw, 2 * hd)
    f.box("pad_top", "pave", 0.0, 0.0, 12.0, 18.0, 2 * hw, 2 * hd)
    f.box("pad_band", "band", 0.0, hd - 60.0, 18.0, 18.6, 2 * hw - 160.0, 60.0)
    f.box("pad_band", "band", -hw + 60.0, 0.0, 18.0, 18.6, 60.0, 2 * hd - 160.0)
    f.box("pad_band", "band", hw - 60.0, 0.0, 18.0, 18.6, 60.0, 2 * hd - 160.0)
    f.box("kerb_n", "kerb", 0.0, hd - 15.0, zb, 24.0, 2 * hw - 60.0, 30.0)
    f.box("kerb_s", "kerb", 0.0, -hd + 15.0, zb, 24.0, 2 * hw - 60.0, 30.0)
    f.box("kerb_e", "kerb", hw - 15.0, 0.0, zb, 24.0, 30.0, 2 * hd)
    f.box("kerb_w", "kerb", -hw + 15.0, 0.0, zb, 24.0, 30.0, 2 * hd)
    return gz + 18.0


def try_block(b, clear, block, district, venue_name, accent_mk):
    """Try the block's centre as an arcade site. Returns the centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    if (cx - hw < x0 + 500.0 or cx + hw > x1 - 500.0
            or cy - hd < y0 + 500.0 or cy + hd > y1 - 500.0):
        return None
    for qx, qy in ((cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd),
                   (cx + hw, cy + hd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} ({district}): no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} ({district}): ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz = max(zs)
    foot = min(zs) - 40.0
    gx, gd = hw + 300.0, hd + 300.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0,
                          what=f"VR arcade {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, hw, hd, foot)
        build_venue(local, cx, cy, pz, venue_name, accent_mk)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"VR arcade FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0)
    b.merge(local)
    bump("VR arcades")
    log(f"built {venue_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    load_meshes()
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    venue_names = Names(VENUE_NAMES, VENUE_STEMS, VENUE_TAILS, "pvax-venue")
    built = []                  # (district, block, name, cx, cy)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_VENUES:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            name = venue_names.pop()
            accent_mk = ACCENTS[len(built) % len(ACCENTS)]
            at = try_block(batch, clear, block, district, name, accent_mk)
            if at is not None:
                built.append((district, block, name, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a VR arcade")

    batch.flush()
    log(f"VR arcades built: {len(built)}/{MAX_VENUES} " +
        (", ".join(f"{n} ({b}, {d} @ {x:.0f},{y:.0f})" for d, b, n, x, y in built) or "none"))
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
