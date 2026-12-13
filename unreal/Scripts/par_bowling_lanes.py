"""par_bowling_lanes: Boutique bowling lounges in ring 2 (job 559 of the office swarm).

SWARM.md job row 559, word for word:
"| 559 | `par_bowling_lanes` | Boutique bowling lounges in ring 2: eight lanes, a lounge bar,
sofas behind the lanes, a games corner, a patio | `pbwlx_` | `City/Paradise/BowlingLanes` |  | open |"

Photoreal pass (job 602, edits this script in place, same prefix `pbwlx_` and folder
City/Paradise/BowlingLanes): real project kit meshes wherever the kit has one (the Old Town
lounge/bar kit for the sofas, armchairs, coffee and dining tables, bistro chairs, bar counter
and back-bar, stools, planters, flowers, festoon and lantern posts, umbrellas, fire pit, bulbs,
bottles, goblets and candles; the F89 V2 globe pendant; the exterior palm and shrub), a real
interior instead of a glow plane (a ceiling with a warm cove, beams and downlights, a slatted,
art-hung rear wall with sconces and a brass cap, stone end walls with ribs, a proper glass
curtain front with a transom and doors on its outside face), real thickness and materials on
every lane, deck, counter, kerb and pad edge, and no browns (every furniture kit slot
re-materialled to stone, velvet, fabric, brass or dark metal). Bugs fixed in the same pass: the
hall slab sat 6 cm inside the pad paving (two tops at one height), the pad kerb stood 25 cm
proud of the paving, the glass entry doors were coplanar with the curtain wall, the bar mirror
hung behind the solid back-bar (invisible), the dartboard floated in mid-air facing away from
every wall, the planter flowers were transformed twice, the lounge sofa defaulted to a metal
material, the lane arrows and the far dot sat 7-14 m too far down the lane, the pin deck cut
into the hall floor, and the front glow plane faked the lit interior.

Governing text (SWARM.md, "Utopia nights out (550-569, Dec 13)" and the utopia rule): Ryan's
utopia rule, in new places only. Additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, and where that finds
nothing usable, skip the spot and log it. Invented names, no people, no real brands, no browns
on furniture. Never build on Ryan's tower or inside another job's footprint; skip and log
instead. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by
another AI family). No final pass.

What it builds (label prefix pbwlx_, folder City/Paradise/BowlingLanes; existing materials and
kit meshes only - engine shapes where the kit has none - no new assets, nothing hidden, nothing
removed except its own prefix):
- Up to two bowling lounges on ring 2 blocks (tried in order: techpark, gardens, wellness,
  sports, oldtown, hillside), on the first block centres that fit a clear 68 x 52 m site (flat
  traced land, clear of buildings, clear of the River Walk keep-out, never in bay water).
  Clearance already scans every other actor in the level, so earlier paradise, hangout, amenity
  and district pieces all block.
- Each lounge: a stone pad with a low kerb and a paver band; a charcoal-and-glass hall with a
  deep roof slab, a lit name band and an entry canopy; a warm interior with a coffered ceiling
  and downlights; eight pale lanes with dark gutters, arrows and dots set where bowlers read
  them, pin decks with ten shaped pins each, masking units with glow strips and lane lights,
  hooded ball returns with glossy balls, scoring consoles; lounge sofas and coffee tables
  behind the lanes; a marble-topped bar with a mirrored, lit back-bar, bottles, glassware and
  kit stools; a games corner (two arcade cabinets, a pool table, a dartboard on the wall); an
  outdoor patio with lounge sets, a fire pit, palm planters, dining sets under umbrellas,
  heaters and festoon lights; a lit pylon sign, bollards, a bike rack and a walkway. Repeated
  parts are instanced (one ISM actor per part); lights cast no shadows. No people, no real
  brands.

Run in the live editor (PC session only, after the ring 2 districts it sits between):
    py "Scripts/par_bowling_lanes.py"
Log: par_bowling_lanes.txt next to this script. Safe to re-run: it destroys every pbwlx_ actor first.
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

P = "pbwlx_"
FOLDER = "City/Paradise/BowlingLanes"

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
    # stone and metal
    "stone": [PLZ + "M_PLZ_Stone"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Black"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "marble": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete", SF + "M_SF_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "int_dark": [SF + "M_SF_IntDark", LX + "M_Lifex_Black"],
    "mirror": [BE + "M_Neix_Mirror", SF + "M_SF_Glass"],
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
    # lounge seating, tables and chairs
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
    # the bar, its back-bar and what stands on them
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
    # outside: planters, umbrellas, fire pit, lights and signs
    "planter_sq": (OT + "SM_Hotx_planter_sq_stone", ["planter"]),
    "planter_sq_soil": (OT + "SM_Hotx_planter_sq_soil", ["soil"]),
    "planter_sq_shrub": (OT + "SM_Hotx_planter_sq_shrub", ["shrub"]),
    "flower_w": (OT + "SM_Hotx_flower_w", ["flower_white"]),
    "flower_r": (OT + "SM_Hotx_flower_r", ["flower_red"]),
    "planter_long": (OT + "SM_Hotx_planter_long_stone", ["planter"]),
    "planter_long_soil": (OT + "SM_Hotx_planter_long_soil", ["soil"]),
    "planter_long_shrub": (OT + "SM_Hotx_planter_long_shrub", ["shrub"]),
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
    "umb_red": (OT + "SM_Hotx_umb_canopy_red", ["fabric_red"]),
    "strip_glow": (OT + "SM_Hotx_strip_glow", ["bulb_warm"]),
    # hanging globes and planting
    "pendant": (V2 + "SM_F89V2_globe_pendant", ["glass", "bulb_warm"]),
    "palm": (EXT + "SM_ext_palm", []),
    "shrub_ext": (EXT + "SM_ext_shrub", []),
}

CLUB_NAMES = ["The Golden Split", "Kingpin & Rye", "Spare Room Royale",
              "Alley Royale", "Gutter & Glow", "The Seventh Pin"]
CLUB_STEMS = ["Golden", "Kingpin", "Spare", "Gutter", "Turkey", "Brooklyn",
              "Pocket", "Anchor", "Lantern", "Velvet"]
CLUB_TAILS = ["Lanes", "Alley", "Social", "Club", "Room", "House"]

RING2_ORDER = ["techpark", "gardens", "wellness", "sports", "oldtown", "hillside"]
SITE_W, SITE_D = 6800.0, 5200.0
FLAT_TOL = 250.0
WATER_TOL = 5.0
MAX_CLUBS = 2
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
    The label is set first, so a failure below still leaves a pbwlx_ actor the next run cleans."""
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "candle", "neon", "lamp")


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


def lane_table(f, lx, ly, z0):
    """A small round lane-side table with two kit stools, a candle and a glass."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.mesh("tbl_base", "dining_base", 0.0, 0.0, 0.0)
    tf.mesh("tbl_top", "dining_top", 0.0, 0.0, 0.0)
    for k in range(2):
        a = k * 180.0 + 20.0
        sf = tf.sub(*rel(0.0, 0.0, a, 96.0, 0.0), a + 180.0)
        sf.mesh("tbl_stool_seat", "stool_seat", 0.0, 0.0, 0.0)
        sf.mesh("tbl_stool_frame", "stool_frame", 0.0, 0.0, 0.0)
    tf.mesh("tbl_candle_dish", "candle_dish", 10.0, -8.0, 73.0)
    tf.mesh("tbl_candle", "candle", 10.0, -8.0, 78.0)
    tf.mesh("tbl_goblet", "goblet", -14.0, 12.0, 73.0)
    bump("lane tables")


def lane_pin(f, lx, ly, z0):
    """One standing pin: a turned white body with two red neck stripes, on the pin deck."""
    f.cyl("pin_foot", "stone_white", lx, ly, z0, z0 + 3.0, 6.2)
    f.cyl("pin_belly", "stone_white", lx, ly, z0 + 3.0, z0 + 10.0, 7.2)
    f.ell("pin_hip", "stone_white", lx, ly, z0 + 14.0, 7.2, 7.2, 6.0)
    f.cyl("pin_waist", "stone_white", lx, ly, z0 + 14.0, z0 + 23.0, 4.4)
    f.cyl("pin_neck", "stone_white", lx, ly, z0 + 23.0, z0 + 30.0, 4.0)
    f.ell("pin_head", "stone_white", lx, ly, z0 + 32.5, 4.6, 4.6, 4.2)
    f.cyl("pin_stripe", "fabric_red", lx, ly, z0 + 24.6, z0 + 26.2, 4.15)
    f.cyl("pin_stripe2", "fabric_red", lx, ly, z0 + 27.6, z0 + 28.7, 4.05)


def bowling_ball(f, lx, ly, zc, mk):
    """One glossy bowling ball with three finger holes on top."""
    f.ell("ball", mk, lx, ly, zc, 11.0, 11.0, 11.0)
    for k in range(3):
        hx, hy = rel(lx, ly, k * 120.0, 7.8, 0.0)
        f.ell("ball_hole", "black", hx, hy, zc + 7.8, 1.7, 1.7, 1.4)


def club_bar(f, lx, ly, z0, ceil, yaw=0.0):
    """The lounge bar: a real 700 cm kit counter with a brass foot rail, a lit back-bar with
    glass shelves and bottles, five kit stools, glassware and globe pendants."""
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
            bf.mesh("bar_bottle", "bottle" if (k + int(z)) % 2 else "bottle2",
                    -220.0, yy, z)
    for k in range(5):
        bf.mesh("bar_goblet", "goblet", 8.0, -280.0 + k * 140.0, 109.0)
    for k in range(5):
        sf = bf.sub(70.0, -280.0 + k * 140.0, 180.0)
        sf.mesh("bar_stool_seat", "stool_seat", 0.0, 0.0, 0.0)
        sf.mesh("bar_stool_frame", "stool_frame", 0.0, 0.0, 0.0)
    for sy in (-220.0, 0.0, 220.0):
        if "pendant" in MESH:
            bf.mesh("bar_pendant", "pendant", 0.0, sy, 300.0, 1.0, hang=True)
        else:
            bf.ell("bar_globe", "bulb_warm", 0.0, sy, 296.0, 9.0, 9.0, 11.0)
        bf.cyl("bar_cord", "black", 0.0, sy, 300.0, ceil, 1.0)
    bf.mesh("bar_strip", "strip_glow", 50.0, 0.0, 96.0, 6.0, sy=1.0, sz=1.0, yaw=90.0)
    bump("bars")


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


def lantern(f, lx, ly, z0):
    """A kit lantern post with its lit glass."""
    f.mesh("lantern_post", "lantern_post", lx, ly, z0)
    f.mesh("lantern_glass", "lantern_glass", lx, ly, z0)
    bump("lanterns")


def heater(f, lx, ly, z0):
    """A patio heater: weighted base, steel pole, lit mushroom head and brass cap."""
    f.cyl("heat_base", "dark_metal", lx, ly, z0, z0 + 8.0, 26.0)
    f.cyl("heat_pole", "steel", lx, ly, z0 + 8.0, z0 + 210.0, 2.6)
    f.cyl("heat_head", "dark_metal", lx, ly, z0 + 196.0, z0 + 214.0, 18.0)
    f.ell("heat_glow", "bulb_amber", lx, ly, z0 + 195.0, 13.0, 13.0, 4.0)
    f.cyl("heat_cap", "brass", lx, ly, z0 + 214.0, z0 + 220.0, 20.0)
    bump("heaters")


def arcade_cabinet(f, lx, ly, z0, yaw, marquee_mk):
    """A stand-up arcade cabinet: black body with real panels, a recessed glowing screen,
    a lit marquee, a control deck with a stick and buttons, a coin door and a kick plate."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("arc_plinth", "black", 0.0, 0.0, 0.0, 12.0, 80.0, 88.0)
    cf.box("arc_body", "black", -2.0, 0.0, 12.0, 150.0, 76.0, 84.0)
    cf.box("arc_back", "dark_metal", -40.0, 0.0, 12.0, 180.0, 4.0, 84.0)
    cf.box("arc_top", "black", -2.0, 0.0, 150.0, 160.0, 80.0, 88.0)
    cf.box("arc_marquee", "black", 38.0, 0.0, 160.0, 196.0, 4.0, 78.0)
    cf.box("arc_marquee_lit", marquee_mk, 40.0, 0.0, 166.0, 190.0, 1.2, 68.0)
    cf.box("arc_screen_bezel", "black", 37.0, 0.0, 100.0, 150.0, 2.0, 70.0)
    cf.box("arc_screen", "neon_cyan", 38.5, 0.0, 106.0, 144.0, 1.0, 58.0)
    cf.box("arc_deck", "dark_metal", 50.0, 0.0, 90.0, 100.0, 28.0, 76.0)
    cf.box("arc_deck_edge", "brass", 64.0, 0.0, 90.0, 92.0, 2.0, 76.0)
    cf.cyl("arc_stick", "steel", 54.0, -18.0, 100.0, 108.0, 1.2)
    cf.ell("arc_stick_top", "fabric_red", 54.0, -18.0, 110.0, 3.0, 3.0, 3.0)
    for by in (-2.0, 12.0):
        cf.cyl("arc_button", "fabric_red", 54.0, by, 100.0, 102.0, 2.5)
    cf.box("arc_coin", "brass", 36.8, 0.0, 40.0, 56.0, 1.5, 14.0)
    cf.box("arc_kick", "steel", 36.5, 0.0, 12.0, 24.0, 1.0, 72.0)
    bump("arcade cabinets")


def pool_table(f, lx, ly, z0, yaw=0.0):
    """A billiard table: dark apron and rails, teal felt, cushions, six pockets, brass feet,
    rail sights, balls, a triangle and a wall cue rack."""
    pf = f.sub(lx, ly, yaw, z0)
    L, W = 254.0, 140.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pf.box("pool_leg", "black", sx * (L / 2.0 - 24.0), sy * (W / 2.0 - 20.0),
                   -2.0, 62.0, 14.0, 14.0)
            pf.cyl("pool_foot", "brass", sx * (L / 2.0 - 24.0), sy * (W / 2.0 - 20.0), -2.0, 2.0, 8.0)
    pf.box("pool_apron", "dark_metal", 0.0, 0.0, 58.0, 72.0, L, W)
    for sy in (-1.0, 1.0):
        pf.box("pool_rail", "black", 0.0, sy * (W / 2.0 - 7.0), 72.0, 84.0, L, 14.0)
    for sx in (-1.0, 1.0):
        pf.box("pool_rail", "black", sx * (L / 2.0 - 7.0), 0.0, 72.0, 84.0, 14.0, W - 28.0)
    pf.box("pool_felt", "felt", 0.0, 0.0, 72.0, 76.0, L - 26.0, W - 26.0)
    for sy in (-1.0, 1.0):
        pf.box("pool_cush", "teal", 0.0, sy * (W / 2.0 - 17.0), 76.0, 82.0, L - 30.0, 8.0)
    for sx in (-1.0, 1.0):
        pf.box("pool_cush", "teal", sx * (L / 2.0 - 17.0), 0.0, 76.0, 82.0, 8.0, W - 30.0)
    for sx in (-1.0, 0.0, 1.0):
        for sy in (-1.0, 1.0):
            pf.cyl("pool_pocket", "black", sx * (L / 2.0 - 7.0), sy * (W / 2.0 - 7.0), 74.0, 86.0, 9.0)
    for k in range(-4, 5):
        if k == 0:
            continue
        for sy in (-1.0, 1.0):
            pf.box("pool_sight", "stone_white", k * 26.0, sy * (W / 2.0 - 3.0), 84.0, 85.0, 4.0, 4.0)
    for i in range(6):
        pf.ell("pool_ball", ("stone_white", "fabric_red", "teal", "black", "brass", "fabric_sage")[i],
               -40.0 + i * 18.0, 12.0 + (i % 2) * 10.0, 80.0, 4.0, 4.0, 4.0)
    pf.box("pool_rack", "black", L / 2.0 + 130.0, 0.0, -2.0, 150.0, 30.0, 60.0)
    pf.rod("pool_cue", "steel", L / 2.0 + 152.0, 12.0, 80.0, 145.0, 1.6)
    pf.rod("pool_cue2", "steel", L / 2.0 + 152.0, -12.0, 80.0, 145.0, 1.6)
    bump("pool tables")


def dartboard(f, lx, ly, z0, yaw=0.0):
    """A dartboard on the wall: a framed backboard, a black board with pale rings and a red
    bull, a brass oche strip on the floor and a chalk scoreboard beside it."""
    df = f.sub(lx, ly, yaw, z0)
    df.box("dart_back", "black", 0.0, 0.0, 90.0, 220.0, 4.0, 96.0)
    df.box("dart_frame", "brass", 2.0, 0.0, 90.0, 94.0, 1.5, 100.0)
    df.ell("dart_board", "black", 3.0, 0.0, 160.0, 2.5, 36.0, 36.0)
    df.ell("dart_ring", "stone_white", 4.0, 0.0, 160.0, 2.9, 24.0, 24.0)
    df.ell("dart_inner", "black", 4.6, 0.0, 160.0, 3.1, 14.0, 14.0)
    df.ell("dart_bull", "fabric_red", 5.0, 0.0, 160.0, 3.3, 7.0, 7.0)
    df.box("dart_oche", "brass", 300.0, 0.0, -2.0, 2.0, 6.0, 120.0)
    df.box("dart_score", "black", 0.0, 140.0, 120.0, 200.0, 4.0, 70.0)
    df.box("dart_score_face", "int_dark", 2.0, 140.0, 124.0, 196.0, 1.0, 62.0)
    for k in range(4):
        df.boxc("dart_score_line", "glow_white", 2.5, 140.0, 132.0 + k * 16.0, 0.6, 54.0, 1.0)
    bump("dartboards")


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


def blade_sign(f, lx, ly, z0, club_name):
    """A wide entry sign on two posts beside the walkway, its board carrying the club name."""
    sf = f.sub(lx, ly, -90.0, z0)
    sf.mesh("blade_post", "signpost", 0.0, 0.0, 0.0, 1.0, 1.0, 1.4)
    sf.mesh("blade_board", "sign_board", 0.0, 0.0, 230.0)
    sf.mesh("blade_brass", "sign_brass", 0.0, 0.0, 230.0)
    sf.text("blade_name", club_name, 5.0, 0.0, 230.0, 16.0, (230, 220, 200), yaw=0.0)
    bump("blade signs")


def pylon(f, lx, ly, z0, club_name):
    """A lit pylon sign at the club's street corner: a stone plinth, two posts and a
    brass-trimmed glow-faced board with the club's invented name."""
    sf = f.sub(lx, ly, 0.0, z0)
    sf.box("py_base", "stone", 0.0, 0.0, -2.0, 10.0, 300.0, 340.0)
    for sy in (-140.0, 140.0):
        sf.box("py_post", "black", 0.0, sy, 8.0, 300.0, 12.0, 12.0)
        sf.box("py_post_cap", "brass", 0.0, sy, 296.0, 304.0, 16.0, 16.0)
    sf.box("py_frame", "black", 0.0, 0.0, 296.0, 394.0, 10.0, 320.0)
    sf.box("py_frame_top", "brass", 0.0, 0.0, 394.0, 400.0, 14.0, 324.0)
    sf.box("py_face", "glow_warm", 5.5, 0.0, 306.0, 390.0, 1.0, 300.0)
    sf.text("py_name", club_name, 7.5, 0.0, 348.0, 20.0, (60, 38, 14), yaw=0.0)
    bump("pylon signs")


# ------------------------------------------------------------------ the hall
LANES = 8
LANE_W = 150.0          # one lane plus its share of gutter, centre to centre
LANE_SURF = 106.0       # the pale lane surface
LANE_LEN = 1850.0       # the lane surface itself
APPR = 480.0            # the approach bowlers walk on
PIN_D = 340.0           # the pin deck past the lane end
HALL_W = 3600.0         # hall depth (y): lanes + returns + seating + bar
HALL_L = 3400.0         # hall length (x): approach + lane + pin deck + service
HALL_H = 620.0
CEIL = HALL_H - 60.0
FLR = 4.5


def lanes_block(b, cx, cy, pz):
    """Eight lanes running forward +x: approach, pale lane surfaces with dark gutters,
    arrows and dots where bowlers read them, pin decks with ten pins each, masking units
    with glow strips and lane lights, hooded ball returns and scoring consoles."""
    f = Frame(b, cx, cy, pz, 0.0)
    total_w = LANES * LANE_W
    # lane block in the 3400 hall: seating -1675..-1250, approach -1250..-770,
    # lanes -770..1080, pin decks 1080..1420, service 1420..1700
    x_lane0 = -HALL_L / 2.0 + 930.0
    x_app0 = x_lane0 - APPR
    x_pin1 = x_lane0 + LANE_LEN
    y0 = -total_w / 2.0
    f.box("appr_floor", "stone_white", x_app0 + APPR / 2.0, 0.0, FLR, FLR + 2.5, APPR, total_w + 500.0)
    for bx in (x_app0 + 12.0, x_app0 + APPR - 12.0):
        f.box("appr_band", "brass", bx, 0.0, FLR + 2.5, FLR + 2.9, 6.0, total_w + 500.0)
    f.box("lane_foul", "brass", x_lane0 - 6.0, 0.0, FLR + 2.5, FLR + 3.0, 6.0, total_w)
    f.box("lane_bed", "dark_metal", x_lane0 + LANE_LEN / 2.0, 0.0, FLR, FLR + 0.5, LANE_LEN, total_w)
    for i in range(LANES):
        yc = y0 + LANE_W * (i + 0.5)
        # pale lane surface with dark gutters; arrows and dots set 0.6 proud (no flicker)
        f.box("lane_surf", "stone_white", x_lane0 + LANE_LEN / 2.0, yc, FLR + 0.5, FLR + 2.5,
              LANE_LEN, LANE_SURF)
        for sy in (-1.0, 1.0):
            f.box("lane_gut", "black", x_lane0 + LANE_LEN / 2.0, yc + sy * 64.0,
                  FLR, FLR + 1.0, LANE_LEN, 22.0)
            f.box("lane_gut_edge", "steel", x_lane0 + LANE_LEN / 2.0, yc + sy * 54.5,
                  FLR + 1.0, FLR + 2.2, LANE_LEN, 3.0)
        # seven arrows in a triangle 4.6 m in, and the 2 m dots
        for k in range(7):
            ay = (k - 3) * 13.0
            ax = x_lane0 + 470.0 + abs(k - 3) * 22.0
            f.box("lane_arrow", "black", ax, yc + ay, FLR + 2.5, FLR + 3.1, 46.0 - abs(k - 3) * 4.0, 5.0)
        for dx in (210.0,):
            for k in range(5):
                f.box("lane_dot", "black", x_lane0 + dx, yc + (k - 2) * 22.0,
                      FLR + 2.5, FLR + 3.1, 7.0, 7.0)
        for k in range(5):
            f.box("appr_dot", "black", x_lane0 - 140.0, yc + (k - 2) * 20.0,
                  FLR + 2.5, FLR + 2.8, 7.0, 7.0)
        # pin deck level with the lane (butted, never overlapping), with a full ten-pin triangle
        f.box("pin_deck", "stone_white", x_pin1 + PIN_D / 2.0, yc, FLR, FLR + 2.5,
              PIN_D, LANE_SURF)
        f.box("pin_back", "black", x_pin1 + PIN_D - 14.0, yc, FLR + 2.5, 150.0, 24.0, LANE_SURF)
        rows = (4, 3, 2, 1)
        px = x_pin1 + PIN_D - 92.0
        for r, count in enumerate(rows):
            for j in range(count):
                py = yc + (j - (count - 1) / 2.0) * 30.5
                lane_pin(f, px - r * 26.0, py, FLR + 2.5)
        # masking unit over the pins with a warm glow strip and a lane light, on two posts
        f.box("mask_unit", "black", x_pin1 + PIN_D / 2.0, yc, 150.0, 260.0,
              PIN_D + 30.0, LANE_W - 20.0)
        for sy in (-1.0, 1.0):
            f.box("mask_post", "black", x_pin1 + 10.0, yc + sy * (LANE_W / 2.0 - 25.0),
                  FLR + 2.5, 150.0, 30.0, 12.0)
        f.box("mask_glow", "warm_strip", x_pin1 - 16.0, yc, 170.0, 200.0, 1.5, LANE_W - 60.0)
        f.box("mask_name", "glow_warm", x_pin1 - 16.0, yc, 205.0, 235.0, 1.5, 120.0)
        f.box("mask_num", "glow_white", x_pin1 - 16.0, yc, 240.0, 254.0, 1.5, 30.0)
    f.box("mask_beam", "int_dark", x_pin1 + PIN_D / 2.0, 0.0, 260.0, 290.0, PIN_D + 30.0, total_w)
    f.box("mask_beam_glow", "warm_strip", x_pin1 - 16.0, 0.0, 262.0, 266.0, 1.5, total_w - 40.0)
    # hooded ball returns between every other lane pair, with a rack of glossy balls
    for i in range(0, LANES, 2):
        yr = y0 + LANE_W * (i + 1)
        rx0, rx1 = x_app0 + 40.0, x_lane0 - 60.0
        f.box("ret_body", "dark_metal", (rx0 + rx1) / 2.0, yr, FLR, FLR + 52.0, rx1 - rx0, 40.0)
        f.box("ret_top", "black", (rx0 + rx1) / 2.0, yr, FLR + 52.0, FLR + 60.0, rx1 - rx0, 44.0)
        f.box("ret_glow", "warm_strip", (rx0 + rx1) / 2.0, yr + 21.0, FLR + 30.0, FLR + 34.0,
              rx1 - rx0 - 30.0, 1.2)
        for lx in (rx0 + 30.0, rx1 - 30.0):
            f.box("ret_leg", "black", lx, yr, FLR, FLR + 30.0, 8.0, 8.0)
        for k, mk in enumerate(("black", "teal", "steel", "fabric_red")):
            bowling_ball(f, rx0 + 50.0 + k * 74.0, yr, FLR + 71.0, mk)
    # scoring consoles at the lane heads, one per pair
    for i in range(0, LANES, 2):
        yr = y0 + LANE_W * (i + 1)
        cf = f.sub(x_lane0 - 110.0, yr + 50.0, 0.0, FLR + 2.5)
        cf.box("score_ped", "black", 0.0, 0.0, 0.0, 96.0, 26.0, 26.0)
        cf.box("score_base", "dark_metal", 0.0, 0.0, 0.0, 10.0, 34.0, 34.0)
        cf.box("score_frame", "black", 0.0, 0.0, 96.0, 128.0, 30.0, 42.0)
        cf.box("score_screen", "neon_cyan", 16.0, 0.0, 100.0, 124.0, 1.5, 24.0)
    bump("lanes", LANES)


def hall_shell(b, cx, cy, pz, club_name):
    """The hall around the lanes: a real interior (ceiling with a warm cove, beams and
    downlights; a slatted, art-hung rear wall with sconces; ribbed stone end walls), a glass
    curtain front with a transom and doors on its outside face, a deep roof slab with an
    overhang, a lit name band and an entry canopy."""
    f = Frame(b, cx, cy, pz, 0.0)
    W, D, H = HALL_L, HALL_W, HALL_H
    x1 = W / 2.0
    y0, y1 = -D / 2.0, D / 2.0
    # floor: a stone slab edge, a concrete bed and a paver field with stone borders
    f.box("hall_slab", "stone", 0.0, 0.0, 0.0, 0.5, W + 120.0, D + 120.0)
    f.box("hall_floor", "concrete", 0.0, 0.0, 0.5, 4.0, W, D)
    f.box("hall_floor_in", "paving", 0.0, 0.0, 4.0, FLR, W - 40.0, D - 40.0)
    f.box("hall_floor_bn", "band", 0.0, y1 - 60.0, FLR, FLR + 0.6, W - 80.0, 60.0)
    f.box("hall_floor_bs", "band", 0.0, y0 + 60.0, FLR, FLR + 0.6, W - 80.0, 60.0)
    f.box("hall_floor_be", "band", x1 - 60.0, 0.0, FLR, FLR + 0.6, 60.0, D - 280.0)
    f.box("hall_floor_bw", "band", -x1 + 60.0, 0.0, FLR, FLR + 0.6, 60.0, D - 280.0)
    # the envelope: deep roof slab with a black edge
    f.box("hall_roof", "concrete", 0.0, 0.0, H, H + 36.0, W + 160.0, D + 160.0)
    f.box("hall_roof_edge", "black", 0.0, 0.0, H - 26.0, H, W + 164.0, D + 164.0)
    f.box("hall_roof_cap", "brass", 0.0, 0.0, H + 36.0, H + 40.0, W + 168.0, D + 168.0)
    for k in range(3):
        f.box("roof_plant", "steel", -900.0 + k * 900.0, 300.0, H + 40.0, H + 100.0, 300.0, 220.0)
        f.box("roof_plant_vent", "dark_metal", -900.0 + k * 900.0, 300.0, H + 100.0, H + 110.0, 260.0, 180.0)
    # rear wall (north): stone wainscot, brass cap, acoustic slats, framed art, sconces,
    # service doors and a glass exit onto the patio
    for bx, bw in ((-1570.0, 140.0), (170.0, 2940.0)):
        f.box("hall_back", "int_dark", bx, y1 - 10.0, 4.0, H - 26.0, bw, 20.0)
        f.box("hall_back_base", "stone_dark", bx, y1 - 22.0, FLR, 96.0, bw - 40.0, 4.0)
        f.box("hall_back_cap", "brass", bx, y1 - 23.0, 96.0, 100.0, bw - 40.0, 6.0)
    f.box("hall_back_header", "int_dark", -1400.0, y1 - 10.0, 320.0, H - 26.0, 200.0, 20.0)
    f.box("patio_door_glass", "glass", -1400.0, y1 - 8.0, FLR, 318.0, 190.0, 3.0)
    f.box("patio_door_frame", "brass", -1400.0, y1 - 7.0, FLR, 316.0, 6.0, 6.0)
    f.box("patio_door_top", "brass", -1400.0, y1 - 7.0, 320.0, 326.0, 200.0, 6.0)
    for dx in (-1448.0, -1352.0):
        f.box("patio_door_pull", "brass", dx, y1 - 14.0, 110.0, 210.0, 4.0, 4.0)
    for i in range(28):
        sx = -1050.0 + i * 77.0
        if 80.0 < sx < 820.0:
            continue                    # the bar mirror hangs here
        if -1520.0 < sx < -1280.0:
            continue                    # the patio door
        f.box("hall_back_slat", "dark_metal", sx, y1 - 23.5, 100.0, CEIL - 8.0, 3.0, 3.0)
    for ax, amk in ((-800.0, "art_a"), (-450.0, "art_b")):
        f.box("art_frame", "brass", ax, y1 - 24.0, 210.0, 300.0, 90.0, 4.0)
        f.box("art_panel", amk, ax, y1 - 26.0, 216.0, 294.0, 76.0, 1.0)
    for sx in (-620.0, -250.0):
        f.box("sconce_plate", "brass", sx, y1 - 24.0, 236.0, 252.0, 8.0, 2.0)
        f.box("sconce_arm", "brass", sx, y1 - 30.0, 242.0, 246.0, 3.0, 18.0)
        f.cyl("sconce_shade", "brass", sx, y1 - 40.0, 238.0, 256.0, 9.0)
        f.ell("sconce_glow", "bulb_warm", sx, y1 - 40.0, 245.0, 4.5, 4.5, 5.0)
    for dx in (-1100.0, 1100.0):
        f.box("hall_service_door", "black", dx, y1 - 22.0, FLR, 214.0, 150.0, 4.0)
        f.box("hall_service_split", "int_dark", dx, y1 - 24.0, FLR, 208.0, 4.0, 4.0)
        f.box("hall_service_trim", "brass", dx, y1 - 24.0, 214.0, 220.0, 156.0, 3.0)
        f.box("hall_service_push", "brass", dx + 55.0, y1 - 26.0, 100.0, 160.0, 4.0, 4.0)
    # end walls: pale stone with a skirt, a brass cap and vertical ribs on the inside face
    for sx in (-1.0, 1.0):
        f.box("hall_end", "stone_white", sx * (x1 - 30.0), 0.0, 4.0, H - 26.0, 60.0, D)
        f.box("hall_end_cap", "brass", sx * (x1 - 30.0), 0.0, H - 42.0, H - 30.0, 64.0, D + 4.0)
        f.box("hall_end_skirt", "stone_dark", sx * (x1 - 61.0), 0.0, FLR, 38.0, 3.0, D)
        for i in range(9):
            f.box("hall_end_rib", "stone_white", sx * (x1 - 62.0), -800.0 + i * 200.0,
                  38.0, H - 42.0, 6.0, 14.0)
    # ceiling: dark base with a dropped perimeter soffit, a warm cove, beams and downlights
    f.box("hall_ceiling", "int_dark", 0.0, 0.0, CEIL, CEIL + 4.0, W - 20.0, D - 20.0)
    f.box("hall_soffit_n", "int_dark", 0.0, y1 - 90.0, CEIL - 8.0, CEIL, W - 20.0, 160.0)
    f.box("hall_soffit_s", "int_dark", 0.0, y0 + 90.0, CEIL - 8.0, CEIL, W - 20.0, 160.0)
    f.box("hall_soffit_e", "int_dark", x1 - 90.0, 0.0, CEIL - 8.0, CEIL, 160.0, D - 340.0)
    f.box("hall_soffit_w", "int_dark", -x1 + 90.0, 0.0, CEIL - 8.0, CEIL, 160.0, D - 340.0)
    for sy in (-1.0, 1.0):
        f.box("hall_cove_ns", "warm_strip", 0.0, sy * (D / 2.0 - 170.0), CEIL - 10.0, CEIL - 8.0, W - 360.0, 2.0)
    for sx in (-1.0, 1.0):
        f.box("hall_cove_ew", "warm_strip", sx * (W / 2.0 - 170.0), 0.0, CEIL - 10.0, CEIL - 8.0, 2.0, D - 360.0)
    for i in range(9):
        f.box("hall_beam", "dark_metal", -1360.0 + i * 340.0, 0.0, CEIL - 14.0, CEIL - 8.0, 10.0, D - 340.0)
    for i in range(5):
        for j in range(5):
            f.cyl("hall_downlight", "bulb_warm", -1200.0 + i * 600.0, -1200.0 + j * 600.0,
                  CEIL - 1.5, CEIL - 0.5, 6.0)
    # the front: full-height glass, a lit transom band, slim black mullions, brass doors
    f.box("hall_glass", "glass", 0.0, y0 + 4.0, 22.0, 316.0, W - 120.0, 3.0)
    f.box("hall_glass_top", "warm_glass", 0.0, y0 + 4.0, 324.0, H - 46.0, W - 120.0, 3.0)
    f.box("hall_sill", "black", 0.0, y0 + 4.0, FLR, 22.0, W - 120.0, 8.0)
    f.box("hall_head", "black", 0.0, y0 + 4.0, H - 44.0, H - 26.0, W - 120.0, 8.0)
    f.box("hall_transom", "black", 0.0, y0 + 4.0, 316.0, 324.0, W - 120.0, 10.0)
    n = 14
    for i in range(n + 1):
        mx = -W / 2.0 + 60.0 + i * ((W - 120.0) / n)
        f.box("hall_mull", "black", mx, y0 + 4.0, 22.0, H - 44.0, 10.0, 8.0)
    # the doors sit on the outside face of the curtain wall (never in its plane)
    f.box("hall_door_l", "warm_glass", -90.0, y0 + 8.0, FLR, 300.0, 84.0, 3.0)
    f.box("hall_door_r", "warm_glass", 90.0, y0 + 8.0, FLR, 300.0, 84.0, 3.0)
    f.box("hall_door_frame", "brass", 0.0, y0 + 9.0, FLR, 300.0, 8.0, 8.0)
    f.box("hall_door_top", "brass", 0.0, y0 + 9.0, 300.0, 306.0, 184.0, 8.0)
    f.box("hall_door_kick", "brass", 0.0, y0 + 10.0, FLR, 26.0, 264.0, 2.0)
    for dx in (-110.0, 110.0):
        f.box("hall_pull", "brass", dx, y0 + 14.0, 120.0, 220.0, 4.0, 4.0)
    f.box("hall_mat", "black", 0.0, y0 + 90.0, FLR, FLR + 0.5, 320.0, 120.0)
    # entry canopy over the doors
    f.box("entry_canopy", "concrete", 0.0, y0 - 135.0, 340.0, 356.0, 720.0, 250.0)
    f.box("entry_canopy_edge", "brass", 0.0, y0 - 258.0, 340.0, 344.0, 724.0, 4.0)
    f.box("entry_canopy_glow", "warm_strip", 0.0, y0 - 254.0, 338.0, 340.0, 700.0, 1.5)
    # lit name band mounted on the front glass head, over the doors
    f.box("hall_fascia", "black", 0.0, y0 - 6.0, H - 104.0, H - 52.0, W - 200.0, 6.0)
    f.box("hall_band", "glow_warm", 0.0, y0 - 9.5, H - 96.0, H - 60.0, W - 280.0, 1.5)
    f.text("hall_name", club_name, 0.0, y0 - 12.0, H - 78.0, 22.0, (66, 40, 14), yaw=-90.0)
    # host stand just inside the doors
    hs = f.sub(-360.0, y0 + 180.0, 0.0, FLR)
    hs.box("host_body", "black", 0.0, 0.0, 0.0, 104.0, 50.0, 40.0)
    hs.box("host_top", "marble", 0.0, 0.0, 104.0, 110.0, 54.0, 114.0)
    hs.box("host_glow", "warm_strip", 0.0, 24.0, 96.0, 100.0, 44.0, 1.0)
    bump("hall shells")


def seating_lounge(b, cx, cy, pz):
    """Sofas, armchairs and coffee tables behind the lanes (the approach end)."""
    f = Frame(b, cx, cy, pz, 0.0)
    for yy in (-420.0, 0.0, 420.0):
        lounge_sofa(f, -1580.0, yy, FLR, yaw=0.0)
        coffee_set(f, -1450.0, yy, FLR)
    for sx in (-1.0, 1.0):
        armchair(f, -1580.0, sx * 230.0, FLR, yaw=0.0)
    bump("seating lounges")


def games_corner(b, cx, cy, pz):
    """The games corner at the hall's west end: two arcade cabinets, a pool table, a
    dartboard on the wall and a high table."""
    f = Frame(b, cx, cy, pz, 0.0)
    f.box("arc_carpet", "black", -1300.0, -1270.0, FLR, FLR + 2.0, 680.0, 820.0)
    f.box("arc_carpet_edge", "brass", -1300.0, -860.0, FLR, FLR + 2.2, 680.0, 4.0)
    arcade_cabinet(f, -1560.0, -1100.0, FLR + 2.0, 0.0, "neon_cyan")
    arcade_cabinet(f, -1560.0, -980.0, FLR + 2.0, 0.0, "glow_warm")
    pool_table(f, -1100.0, -1380.0, FLR + 2.0, yaw=0.0)
    dartboard(f, -1638.0, -560.0, FLR, yaw=0.0)
    lane_table(f, -950.0, -940.0, FLR + 2.0)
    if "pendant" in MESH:
        f.mesh("pool_pendant", "pendant", -1100.0, -1380.0, 420.0, 1.0, hang=True)
    else:
        f.ell("pool_globe", "bulb_warm", -1100.0, -1380.0, 416.0, 10.0, 10.0, 12.0)
    f.cyl("pool_cord", "black", -1100.0, -1380.0, 420.0, CEIL, 1.0)
    bump("games corners")


def patio(b, cx, cy, pz):
    """The outdoor patio north of the hall: a paved terrace with a fire pit and lounge
    sets, dining tables under umbrellas, palm planters, heaters and festoon lights."""
    f = Frame(b, cx, cy, pz, 0.0)
    py = HALL_W / 2.0 + 380.0
    f.box("pat_slab", "stone", 0.0, py, 0.0, 4.0, 3600.0, 760.0)
    f.box("pat_field", "paving", 0.0, py, 4.0, 6.0, 3520.0, 680.0)
    f.box("pat_band_n", "band", 0.0, py + 320.0, 6.0, 6.6, 3520.0, 60.0)
    f.box("pat_band_s", "band", 0.0, py - 320.0, 6.0, 6.6, 3520.0, 60.0)
    z0 = 6.0
    fire_pit(f, 0.0, py, z0)
    lounge_sofa(f, -520.0, py, z0, yaw=0.0)
    lounge_sofa(f, 520.0, py, z0, yaw=180.0)
    armchair(f, 0.0, py - 270.0, z0, yaw=90.0)
    armchair(f, 0.0, py + 270.0, z0, yaw=-90.0)
    dining_set(f, -1350.0, py - 40.0, z0, chairs=3, umbrella="umb_cream", dress=True)
    dining_set(f, 1350.0, py - 40.0, z0, chairs=3, umbrella="umb_red", dress=True)
    for px, pyy in ((-1700.0, py - 300.0), (1700.0, py - 300.0),
                    (-1700.0, py + 300.0), (1700.0, py + 300.0)):
        palm_planter(f, px, pyy, z0, h=260.0)
    heater(f, -900.0, py + 300.0, z0)
    heater(f, 900.0, py + 300.0, z0)
    waste_bin(f, -1700.0, py, z0)
    posts = []
    for px, pyy in ((-1600.0, py - 340.0), (1600.0, py - 340.0),
                    (-1600.0, py + 340.0), (1600.0, py + 340.0)):
        f.mesh("pat_post", "festoon_post", px, pyy, z0)
        f.mesh("pat_post_finial", "finial_bulb", px, pyy, z0 + 416.0)
        posts.append((cx + px, cy + pyy, pz + z0 + 400.0))
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[1][0], posts[1][1], posts[1][2])
    festoon(b, posts[2][0], posts[2][1], posts[2][2], posts[3][0], posts[3][1], posts[3][2])
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[2][0], posts[2][1], posts[2][2], sag=50.0)
    festoon(b, posts[1][0], posts[1][1], posts[1][2], posts[3][0], posts[3][1], posts[3][2], sag=50.0)
    b.light("pat_light", cx, cy + py, pz + 320.0, 220.0, 1200.0, (255, 205, 150))
    bump("patios")


def build_club(b, cx, cy, pz, club_name, rng):
    """The whole lounge on its pad frame (axis-aligned, centre cx, cy, pad top pz)."""
    f = Frame(b, cx, cy, pz, 0.0)
    hall_shell(b, cx, cy, pz, club_name)
    lanes_block(b, cx, cy, pz)
    seating_lounge(b, cx, cy, pz)
    games_corner(b, cx, cy, pz)
    club_bar(f, 450.0, 1430.0, FLR, CEIL, yaw=-90.0)
    f.box("bar_mirror_frame", "brass", 450.0, HALL_W / 2.0 - 26.0, 254.0, 426.0, 720.0, 3.0)
    f.box("bar_mirror", "mirror", 450.0, HALL_W / 2.0 - 23.0, 260.0, 420.0, 700.0, 2.0)
    for tx in (0.0, 520.0, 1040.0):
        dining_set(f, tx, 980.0, FLR, chairs=3, dress=True)
    armchair(f, 1100.0, -1120.0, FLR, yaw=0.0)
    coffee_set(f, 1240.0, -1120.0, FLR)
    patio(b, cx, cy, pz)
    # forecourt south of the hall: walkway, pylon, bike rack, planters and bollards
    f.box("fore_walk", "paving", 0.0, -HALL_W / 2.0 - 400.0, 0.0, 0.6, 380.0, 800.0)
    f.box("fore_walk_band", "band", 0.0, -HALL_W / 2.0 - 400.0, 0.6, 1.2, 300.0, 800.0)
    pylon(f, HALL_L / 2.0 + 500.0, -HALL_W / 2.0 - 600.0, 0.0, club_name)
    bike_rack(f, HALL_L / 2.0 - 200.0, -HALL_W / 2.0 - 600.0, 0.0)
    blade_sign(f, -700.0, -HALL_W / 2.0 - 350.0, 0.0, club_name)
    for px in (-1200.0, -400.0, 400.0, 1200.0):
        bollard(f, px, -HALL_W / 2.0 - 560.0, 0.0)
    for px in (-1500.0, 1500.0):
        planter(f, px, -HALL_W / 2.0 - 250.0, 0.0)
    for px in (-1000.0, 1000.0):
        f.mesh("front_pl_stone", "planter_long", px, -HALL_W / 2.0 - 250.0, 0.0)
        f.mesh("front_pl_soil", "planter_long_soil", px, -HALL_W / 2.0 - 250.0, 0.0)
        f.mesh("front_pl_shrub", "planter_long_shrub", px, -HALL_W / 2.0 - 250.0, 0.0)
    for px in (-420.0, 420.0):
        lantern(f, px, -HALL_W / 2.0 - 260.0, 0.0)
    # low planting round the grass apron
    for k in range(9):
        f.mesh_h("apron_shrub", "shrub_ext", -3200.0 + k * 800.0, -SITE_D / 2.0 - 150.0, -12.0, 90.0)
        f.mesh_h("apron_shrub", "shrub_ext", -3200.0 + k * 800.0, SITE_D / 2.0 + 150.0, -12.0, 90.0)
    for k in range(7):
        f.mesh_h("apron_shrub", "shrub_ext", -SITE_W / 2.0 - 150.0, -2400.0 + k * 800.0, -12.0, 90.0)
        f.mesh_h("apron_shrub", "shrub_ext", SITE_W / 2.0 + 150.0, -2400.0 + k * 800.0, -12.0, 90.0)
    b.light("hall_light_w", cx - 900.0, cy, pz + 520.0, 240.0, 1000.0, (255, 205, 150))
    b.light("hall_light_e", cx + 900.0, cy, pz + 520.0, 240.0, 1000.0, (255, 205, 150))
    b.light("bar_light", cx + 450.0, cy + 1430.0, pz + 330.0, 260.0, 900.0, (255, 200, 140))
    b.light("games_light", cx - 1200.0, cy - 1100.0, pz + 420.0, 180.0, 800.0, (210, 230, 255))
    b.light("club_light", cx, cy - HALL_W / 2.0 - 700.0, pz + 380.0, 200.0, 1100.0, (255, 200, 140))


def pad(b, cx, cy, gz, hw, hd, base):
    """The lounge's ground: a grass apron, a paved pad, a paver band and a low kerb ring,
    its body taken down to `base` so a sloped lot never leaves it floating.
    Returns the pad top the lounge stands on."""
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


def try_block(b, clear, block, district, club_name, rng):
    """Try the block's centre as a lounge site. Returns the lounge centre or None."""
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
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1100.0,
                          what=f"lounge {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, hw, hd, foot)
        build_club(local, cx, cy, pz, club_name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"lounge FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1100.0)
    b.merge(local)
    log(f"built {club_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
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
    club_names = Names(CLUB_NAMES, CLUB_STEMS, "pbwl-club")
    built = []                  # (district, block, cx, cy)

    for district in RING2_ORDER:
        if len(built) >= MAX_CLUBS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pbwl-" + block))
            name = club_names.pop()
            at = try_block(batch, clear, block, district, name, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a lounge")

    batch.flush()
    log(f"lounges built: {len(built)}/{MAX_CLUBS} " +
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
