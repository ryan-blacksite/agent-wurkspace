"""par_comedy_clubs: comedy clubs in the Music and Arts districts (job 560).

SWARM.md job table, row 560, word for word:
"| 560 | `par_comedy_clubs` | Comedy clubs in the Music and Arts districts: a brick-backed stage, a mic
| stand, cabaret tables, a marquee sign, a lobby bar | `pcmx_` | `City/Paradise/ComedyClubs` |  | open |"

Governing text (SWARM.md, "Utopia nights out (550-569, Dec 13): add-only"), word for word:
"Ryan (Dec 13): "Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)
... just add that stuff in everywhere." Same rules as 418-423: additions only, your own prefix and
folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing usable. Invented names, no people, no real brands, no browns on furniture, never Ryan's
tower, never inside another job's footprint, and keep clear of every earlier paradise and hangout job's
pieces (read their prefixes at run time)....Every RULES.md pass holds (bug pass, cleanup pass, photoreal
bar, cross-check by another AI family). No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang
out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

Photoreal pass (job 603, edits this script in place, same pcmx_ prefix and folder): real project meshes
where the kit has one (the Old Town lounge kit for the cabaret chairs, tables, bar counter and back-bar,
stools, bottles, goblets, candles, planters, festoon posts and lanterns; the F89 globe pendants over the
bar; the generated sedan kit for the parked cars; exterior palms and shrubs), a lit interior behind the
front glass (warm ceiling cove, ring chandelier, wall sconces, framed art, a mirrored back-bar,
warm-glass end windows), real thickness and materials on every counter, table, stage and kerb (marble
tops, brass nosing and string courses), real asphalt on the drop-off, and no browns (every kit material
slot on the furniture is overridden to stone, marble, brass, velvet or dark metal; the planting keeps its
own green materials). No people. Bugs fixed in the same pass: the blade sign ran through the marquee
canopy with its bottom cap buried in it; the door header and transom filled the same space; a centre
mullion and the sill ran through the double doors; the stage door floated off the back wall and the
back-vent slats off the vent; the pelmet clipped the stage wall; the marquee bulbs were half sunk in the
fascia; the cabaret chairs sat 46 cm off their tables; the forecourt band ran through the benches; and
the stage steps stood 85 cm clear of the stage. Moved (logged): the cabaret chairs in to 88 cm from each
table centre, the stage steps against the stage, the forecourt paver band clear of the benches, and the
pylon island up onto the drive. The fresh-eyes pass then fixed the door lanterns running up through the
marquee, the bar stools facing away from the bar, the back-bar bottles floating 5 cm over their shelves,
two sconces hanging past the end walls, and the floor inlay being too thin to build.

What it builds (label prefix pcmx_, folder City/Paradise/ComedyClubs; existing materials and kit meshes
only, engine shapes where the kit has none, no new assets, nothing hidden, nothing removed except its own
prefix): up to 3 freestanding comedy clubs (tried first for one each in Music Row and the Arts District,
then filled to 3 from either), each a low glass-fronted hall on a stone-paved pad:
  - the hall: pale limestone end and back walls with a dark stone base band, brass string course and
    white cornice, applied warm windows, a full-height glass front with slim black mullions and double
    doors, a deep flat roof slab with a parapet, coping, roof deck, louvred HVAC plant, a vent, a hatch
    and a rooftop name sign, and a lit glow strip along the roof edge;
  - a projecting marquee over the doors: dark canopy with a lit soffit and bulb rows, a tall black fascia
    with a brass edge carrying the club's invented name and the night's act in lit letters with a bulb
    border, a perpendicular blade sign with neon edge strips, and steel tie rods;
  - inside, seen through the glass: a stage against a true-scale running-bond BRICK backdrop (individual
    22 x 7.5 cm bricks in three grey stone tones over a mortar panel) flanked by pleated curtains and a
    pelmet with a bulb strip, a mic stand with boom, mic and cable, a stool and a water table on stage,
    stage monitors, footlights, and a follow-spot truss on goalpost stands with five LED cans aimed at
    the stage;
  - cabaret seating: 11 round tables (nine in three rows, two at the stage front) with candles, glasses
    and menus, three chairs apiece turned to their table, a host stand and a coat check by the doors, a
    ring chandelier and downlights in a dark ceiling with a warm cove;
  - a lobby bar along the west wall: stone counter with a brass foot rail, taps and glassware, five
    stools, a mirrored back-bar with glass shelves and bottles, and three globe pendants;
  - outside: a paved forecourt with standing tables, a rope queue at the entrance, poster cases on the
    front piers, benches, stone planters with shrubs, palms, lanterns, bollards, festoon string lights, a
    bin, a south drop-off strip with kerbs and two parked cars, and a lit pylon sign at the corner.
Repeated parts are instanced (one ISM actor per part, mesh and material set); point lights cast no
shadows (5 per club). No people, no real brands, invented names only, no browns on furniture (the brick
backdrop is muted grey stone tones, as the job's "brick-backed stage" asks; nothing here is a brown
facade).

Where (found at run time, nothing guessed in advance): the blocks of district_plan.theme_blocks("music")
(Music Row, ring 3) and theme_blocks("arts") (the Arts District, outskirts "west"), each block tried in
seeded order (outskirts_plan.seed) at its centre first, then at four ±9 m offsets that still keep the
62 x 46 m apron inside the block line. A candidate passes only when traced ground (clear.ground, land but
never the bay water surface) exists at all nine sample points of the apron, varies by at most
outskirts_plan.SLOPE_BUILD (600 cm, so the stone plinth steps into the slope and nothing floats), is
outside the River Walk keep-out, and the whole apron box is clear under city_clear.Clearance (which is
also what keeps every district building and every earlier paradise piece untouched). The club then stands
on a stone plinth from 120 cm under the lowest sampled ground to a paved pad at the highest sampled
ground + 18 cm, and the apron is claimed so nothing else this run lands on it. One club per block at most.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pcmx_, and nothing else. It
  never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is nothing; it hides
  nothing. Materials and kit meshes are all loaded and checked before anything is destroyed.
- Every site is checked with city_clear.Clearance.is_clear before anything is placed for it and claimed
  afterwards. A club whose builder raises is logged with its traceback and its partial pieces are dropped
  (built into its own Batch, merged only on success).
- Units are centimetres, z is up. Pad heights come from traced ground only (`clear.ground`), never a
  guessed height.

Run in the live editor (PC session only):
    py "Scripts/par_comedy_clubs.py"
Log: par_comedy_clubs.txt next to this script. Safe to re-run: it destroys every pcmx_ actor first.
Model: SubQ Savant 1.4 Free (photoreal pass; the original script was Muse Ember 1.1)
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pcmx_"
FOLDER = "City/Paradise/ComedyClubs"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SGM = SF + "MI/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
ROOF = "/Game/City/Rooftops/"
SH = "/Game/City/Shops/"
GR = "/Game/City/Grid/"
OT = "/Game/City/Hangout/OldTown/"
V2 = "/Game/Floors89/V2/"
EXT = "/Game/Exterior/Props/"
BD = "/Game/Bay/CarsDetail/"
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "soil": [LX + "M_Lifex_Soil"],
    "field": [LX + "M_Lifex_PaverField"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "limestone": [RB + "M_RBT_Limestone"],
    "darkstone": [RB + "M_RB_DarkStone"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "glass_upper": [SF + "M_SF_GlassUpper"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "sign_black": [SG + "M_SGN_Black"],
    "neon_pink": [SF + "M_SF_NeonPink"],
    "neon_cyan": [SF + "M_SF_NeonCyan"],
    "neon_amber": [SF + "M_SF_NeonAmber"],
    "awning_red": [SF + "M_SF_AwningRed"],
    "leaf": [LX + "M_Lifex_LeafA"],
    "leafb": [LX + "M_Lifex_Leaf"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bottle": [SF + "M_SF_Bottle"],
    "candle": [LX + "M_Lifex_Candle"],
    "counter_glow": [LX + "M_Lifex_CounterGlow"],
    "wire": [LX + "M_Lifex_Wire"],
    "roof_dark": [ROOF + "M_Roof_Black"],
    "roof_grey": [ROOF + "M_Roof_Grey"],
    "roof_metal": [ROOF + "M_Roof_Metal"],
    "int_floor": [SF + "M_SF_InteriorFloor"],
    "panel_cafe": [SF + "M_SF_Panel_cafe"],
    "panel_rest": [SF + "M_SF_Panel_restaurant"],
    "black_metal": [SF + "M_SF_BlackMetal"],
    # the pass adds these (all existing on main; first choice first)
    "kerb": [PD + "MI_ParkX_Kerb"],
    "band": [LX + "M_Lifex_PaverBand", LX + "M_Lifex_PaverBorder"],
    "marble": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "asphalt": [GR + "MI_Grid_Asphalt", GR + "M_Grid_Asphalt"],
    "warm_glass": [SH + "M_SHOP_WarmGlass", SF + "M_SF_Glass"],
    "mirror": ["/Game/Bay/East/Infill/M_Neix_Mirror", SF + "M_SF_Glass"],
    "int_dark": [SF + "M_SF_IntDark", LX + "M_Lifex_Black"],
    "art_a": [SF + "M_SF_ArtA", SF + "M_SF_ArtB"],
    "art_b": [SF + "M_SF_ArtB", SF + "M_SF_ArtA"],
    "warm_strip": [SF + "M_SF_WarmStrip", SG + "M_SGN_GlowWarm"],
    "velvet_navy": [SF + "M_SF_PlasterNavy", SF + "M_SF_ClothA"],
    "velvet_plum": [SF + "M_SF_ClothB"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    # the real car kit's materials (bay_cars_detail.py generated the meshes)
    "paint_black": [BD + "M_CarsDetail_Paint_k"],
    "paint_silver": [BD + "M_CarsDetail_Paint_s"],
    "paint_white": [BD + "M_CarsDetail_Paint_w"],
    "car_glass": [BD + "M_Bay_CarGlass"],
    "car_trim": [BD + "M_CarsDetail_Trim"],
    "car_tyre": [BD + "M_CarsDetail_Tyre"],
    "car_rim": [BD + "M_CarsDetail_Rim"],
    "car_head": [BD + "M_CarsDetail_Head"],
    "car_tail": [BD + "M_CarsDetail_Tail"],
    "car_plate": [BD + "M_CarsDetail_Plate"],
}
TEXT_MAT = SF + "M_SF_Text"

# Real kit meshes (each optional at run time: a missing one keeps the engine-shape build as
# fallback). The Old Town hangout kit is one material slot per mesh, authored facing +x with its
# pivot at the floor (hang_oldtown.py); its slots are overridden here so no piece keeps a brown.
REAL = {
    # cabaret seating, the bar and what stands on it
    "chair_frame": (OT + "SM_Hotx_chair_frame", ["dark_metal"]),
    "chair_pad": (OT + "SM_Hotx_chair_pad", ["velvet_plum"]),
    "stool_frame": (OT + "SM_Hotx_stool_frame", ["dark_metal"]),
    "stool_seat": (OT + "SM_Hotx_stool_seat", ["velvet_plum"]),
    "dining_top": (OT + "SM_Hotx_dining_top", ["marble"]),
    "dining_base": (OT + "SM_Hotx_dining_base", ["dark_metal"]),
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
    "round_planter": (LX + "SM_Lifex_RoundPlanter", ["planter"]),
    "flower_w": (OT + "SM_Hotx_flower_w", ["flower_white"]),
    "flower_r": (OT + "SM_Hotx_flower_r", ["flower_red"]),
    "festoon_post": (OT + "SM_Hotx_festoon_post", ["dark_metal"]),
    "lantern_post": (OT + "SM_Hotx_lantern_post", ["dark_metal"]),
    "lantern_glass": (OT + "SM_Hotx_lantern_glass", ["bulb_warm"]),
    # hanging globes (F89 V2) and the exterior planting
    "pendant": (V2 + "SM_F89V2_globe_pendant", ["glass", "bulb_warm"]),
    "palm": (EXT + "SM_ext_palm", []),
    "shrub_ext": (EXT + "SM_ext_shrub", []),
    # the real sedan kit (bay_cars_detail.py): one material slot each
    "car_body_sedan": (BD + "SM_CarsDetail_Body_sedan", ["paint_black"]),
    "car_glass_sedan": (BD + "SM_CarsDetail_Glass_sedan", ["car_glass"]),
    "car_trim_sedan": (BD + "SM_CarsDetail_Trim_sedan", ["car_trim"]),
    "car_tyre": (BD + "SM_CarsDetail_Tyre", ["car_tyre"]),
    "car_rim": (BD + "SM_CarsDetail_Rim", ["car_rim"]),
    "car_lens": (BD + "SM_CarsDetail_Lens", ["car_head"]),
    "car_plate": (BD + "SM_CarsDetail_Plate", ["car_plate"]),
}

CLUB_NAMES = ["THE COPPER MIC", "VELVET HECKLE", "NIGHTJAR COMEDY", "THE MARLOWE ROOM",
              "JUNIPER LIVE", "THE BRASS PUNCHLINE"]
CLUB_STEMS = ["Copper", "Velvet", "Marlowe", "Juniper", "Sable", "Ember",
              "Wren", "Gilded", "Harlow", "Tamsin", "Voss", "Quenby"]
CLUB_TAILS = ["Comedy", "Mic Room", "Live Room", "Stage", "Club"]
ACTS = ["TONIGHT ONE SHOW ONLY", "LATE SHOW FRI & SAT", "OPEN MIC MONDAYS",
        "THE MIDNIGHT SET", "SUNDAY EARLY SHOW"]
NEON_MKS = ["neon_pink", "neon_cyan", "neon_amber"]
NEON_RGHS = [(255, 100, 190), (100, 215, 255), (255, 195, 95)]

SITE_W, SITE_D = 5600.0, 4000.0          # paved pad (x by y)
APX, APY = 3100.0, 2300.0                # apron half extents incl. 300 cm grass ring
PAV_EY = -200.0                          # pavilion centre offset in the site frame (front is +y/ly)
HD_FRONT_MAT_Y = 1100.0                  # entrance mat centre, site-frame ly (pavilion front face is at PAV_EY + 950)
BLOCK_INSET = 400.0                      # apron stays this far inside the block line
CANDIDATE_OFFSETS = [(0.0, 0.0), (900.0, 900.0), (-900.0, -900.0), (-900.0, 900.0), (900.0, -900.0)]
MAX_CLUBS = 3
MAX_LIGHTS = 24
WATER_TOL = 5.0

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0, "ism": 0}
M = {}
MESH = {}
_capped = [False]
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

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
    log(f"materials: {len(M)} existing assets loaded, none created; text material present")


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
    """Invented club names that never run dry and never repeat (seeded, so a re-run matches)."""

    def __init__(self):
        self.pool = list(CLUB_NAMES)
        random.Random(OP.seed("pcmx-names")).shuffle(self.pool)
        self.rng = random.Random(OP.seed("pcmx-more-names"))
        self.used = set()

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        for _ in range(1000):
            n = f"THE {self.rng.choice(CLUB_STEMS).upper()} {self.rng.choice(CLUB_TAILS).upper()}"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free club name")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mats, transforms, shadow=True):
    """One actor carrying every instance of one mesh and its material list (an ISM component)."""
    sm = mesh if not isinstance(mesh, str) else unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pcmx_ actor to clean up next run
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    seen = set()
    for mat in list(mats) + list(comp.get_materials()):
        if mat is None or mat.get_path_name() in seen:
            continue
        seen.add(mat.get_path_name())
        base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
        if base is not None and base.get_path_name() not in _flagged:
            _flagged.add(base.get_path_name())
            try:
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "neon", "candle", "counter", "mirror", "strip")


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
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 = +x, 90 = +y)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + f"{label}_{SEQ['text']}")   # first: a failure below still leaves a pcmx_ actor
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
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
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx along the frame's forward, ly left, z up from oz. Parts take z0..z1
    (heights above the frame) unless *c (a centre height). World pieces are axis-aligned to
    the frame yaw. Site and pavilion frames both run yaw 0 (lx = world +x/east, ly = +y/north,
    so the club front faces +ly)."""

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

    def seg(self, label, mk, p0, p1, thick):
        """A square bar between two frame-local points (lx, ly, z). Positive pitch raises +x,
        so the pitch here is +atan2(dz, horizontal) (SWARM fix 152's convention)."""
        x0, y0 = self.world(p0[0], p0[1])
        x1, y1 = self.world(p1[0], p1[1])
        z0, z1 = self.oz + p0[2], self.oz + p1[2]
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or hl < 0.5:
            return
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, ln, thick, thick,
                   math.degrees(math.atan2(dy, dx)), math.degrees(math.atan2(dz, hl)), 0.0)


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
def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass collar, a warm glowing head under a drip cap."""
    f.cyl("boll_base", "dark_metal", lx, ly, z0 - 2.0, z0 + 3.0, 11.0)
    f.cyl("boll_base_ring", "brass", lx, ly, z0 + 3.0, z0 + 5.0, 9.0)
    f.cyl("boll_pole", "black", lx, ly, z0 + 4.0, z0 + 64.0, 5.0)
    f.cyl("boll_band", "brass", lx, ly, z0 + 60.0, z0 + 66.0, 6.2)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 65.0, z0 + 82.0, 4.6)
    f.cyl("boll_cap", "black", lx, ly, z0 + 81.0, z0 + 88.0, 6.6)
    f.cyl("boll_cap_top", "dark_metal", lx, ly, z0 + 88.0, z0 + 90.0, 4.4)
    bump("bollards")


def waste_bin(f, lx, ly, z0):
    """A dark-metal litter bin with a lid, beside the entrance."""
    f.cyl("bin_body", "dark_metal", lx, ly, z0, z0 + 84.0, 26.0)
    f.cyl("bin_lid", "black", lx, ly, z0 + 84.0, z0 + 96.0, 30.0)
    f.cyl("bin_rim", "steel", lx, ly, z0 + 80.0, z0 + 86.0, 27.5)
    bump("bins")


def planter_rect(f, lx, ly, z0):
    """A row of stone planters (340 along ly, 130 along lx) with soil, clipped shrubs and flowers:
    three square kit planters when the kit loads, else one long stone trough."""
    if "planter_sq" in MESH:
        step = MESH["planter_sq"]["bounds"][0][1] + 6.0     # planters in a row, 6 cm apart
        for i in (-1, 0, 1):
            f.mesh("pl_stone", "planter_sq", lx, ly + i * step, z0)
            f.mesh("pl_soil", "planter_sq_soil", lx, ly + i * step, z0)
            f.mesh("pl_shrub", "planter_sq_shrub", lx, ly + i * step, z0)
        f.mesh("pl_flower_w", "flower_w", lx - 20.0, ly - step, z0)
        f.mesh("pl_flower_r", "flower_r", lx + 20.0, ly + step, z0)
    else:
        f.box("pl_body", "planter", lx, ly, z0, z0 + 55.0, 130.0, 340.0)
        for sy in (-1.0, 1.0):       # a rim, not a lid: the soil strip stays visible
            f.box("pl_cap", "stone_white", lx, ly + sy * 170.0, z0 + 55.0, z0 + 60.0, 140.0, 10.0)
        for sx in (-1.0, 1.0):
            f.box("pl_cap", "stone_white", lx + sx * 65.0, ly, z0 + 55.0, z0 + 60.0, 10.0, 330.0)
        f.box("pl_soil", "soil", lx, ly, z0 + 50.0, z0 + 58.0, 106.0, 316.0)
        for dy, mk in ((-105.0, "leaf"), (0.0, "leafb"), (105.0, "leaf")):
            f.ell("pl_shrub", mk, lx, ly + dy, z0 + 92.0, 58.0, 72.0, 40.0)
    bump("planters")


def bench(f, lx, ly, z0, yaw):
    """A slatted stone-and-black bench, facing the sub-frame's +lx."""
    bf = f.sub(lx, ly, yaw, z0)
    for i in range(5):                       # five stone seat slats, 9 cm wide with 1 cm joints
        bf.box("bench_seat", "stone_white", -20.0 + i * 10.0, 0.0, 42.0, 47.0, 9.0, 300.0)
    bf.box("bench_rail", "black", 0.0, 0.0, 38.0, 42.0, 46.0, 292.0)
    for i in range(4):                      # four back slats stepping back as they rise
        bf.box("bench_back", "black", -22.0 - i * 1.5, 0.0, 47.0 + i * 11.0, 56.0 + i * 11.0, 4.0, 300.0)
    bf.box("bench_top", "brass", -27.0, 0.0, 89.0, 96.0, 7.0, 304.0)
    for sy in (-125.0, 125.0):
        bf.box("bench_leg", "dark_metal", 0.0, sy, 0.0, 38.0, 40.0, 8.0)
        bf.box("bench_leg_foot", "brass", 0.0, sy, 0.0, 3.0, 46.0, 12.0)
    bump("benches")


def bar_stool(f, lx, ly, z0, yaw=0.0):
    """A bar stool: the Old Town kit's upholstered seat on its metal frame, else a round
    cushion with a brass rim and a steel stem on a disc foot. yaw turns its back."""
    if "stool_frame" in MESH and "stool_seat" in MESH:
        f.mesh("stool_frame", "stool_frame", lx, ly, z0, 1.25, yaw=yaw)
        f.mesh("stool_seat", "stool_seat", lx, ly, z0, 1.25, yaw=yaw)
    else:
        f.cyl("stool_seat", "velvet_plum", lx, ly, z0 + 74.0, z0 + 82.0, 19.0)
        f.cyl("stool_rim", "brass", lx, ly, z0 + 72.0, z0 + 75.0, 20.0)
        f.cyl("stool_stem", "steel", lx, ly, z0, z0 + 74.0, 2.6)
        f.cyl("stool_ring", "brass", lx, ly, z0 + 24.0, z0 + 27.0, 14.0)
        f.cyl("stool_foot", "black", lx, ly, z0, z0 + 4.0, 17.0)
    bump("bar stools")


def chair(f, cx, cy, z0, face_yaw):
    """A cabaret chair centred at (cx, cy) on frame f, its seat facing face_yaw (toward its table):
    the Old Town kit chair when it loads, else a framed seat with a padded back."""
    cf = f.sub(cx, cy, face_yaw, z0)
    if "chair_frame" in MESH:
        cf.mesh("chair_frame", "chair_frame", 0.0, 0.0, 0.0)
        cf.mesh("chair_pad", "chair_pad", 0.0, 0.0, 0.0)
    else:
        cf.box("chair_seat", "dark_metal", 0.0, 0.0, 42.0, 47.0, 44.0, 42.0)
        cf.box("chair_seat_pad", "velvet_plum", 0.0, 0.0, 47.0, 50.0, 40.0, 38.0)
        cf.box("chair_back", "black", -20.0, 0.0, 47.0, 90.0, 5.0, 42.0)
        cf.box("chair_pad", "velvet_plum", -16.5, 0.0, 56.0, 82.0, 3.0, 34.0)
        cf.box("chair_back_top", "brass", -20.0, 0.0, 90.0, 93.0, 7.0, 44.0)
        for sx in (-18.0, 18.0):
            for sy in (-17.0, 17.0):
                cf.box("chair_leg", "black", sx, sy, 0.0, 42.0, 4.0, 4.0)
        for sy in (-17.0, 17.0):
            cf.box("chair_stretcher", "black", 0.0, sy, 16.0, 19.0, 38.0, 3.0)
    bump("chairs")


def cabaret_table(f, lx, ly, z0):
    """A round cabaret table with a candle, two glasses and a menu, and three chairs (north,
    east and west sides) turned to the table; the south side stays open to the stage. The
    Old Town kit table is used when it loads, else a brass-rimmed marble top on a pedestal."""
    tf = f.sub(lx, ly, 0.0, z0)
    if "dining_top" in MESH and "dining_base" in MESH:
        tf.mesh("cab_top", "dining_top", 0.0, 0.0, 0.0)
        tf.mesh("cab_base", "dining_base", 0.0, 0.0, 0.0)
        tf.mesh("cab_dish", "candle_dish", 15.0, 4.0, 73.0)
        tf.mesh("cab_candle", "candle", 15.0, 4.0, 73.0)
        tf.mesh("cab_goblet_a", "goblet", -13.0, 16.0, 73.0)
        tf.mesh("cab_goblet_b", "goblet", -11.0, -19.0, 73.0)
        tf.box("cab_menu", "stone_white", 4.0, -13.0, 73.2, 73.9, 13.0, 9.0, yaw=18.0)
    else:
        f.cyl("cab_rim", "brass", lx, ly, z0 + 68.0, z0 + 71.0, 41.0)
        f.cyl("cab_top", "marble", lx, ly, z0 + 70.0, z0 + 75.0, 40.0)
        f.cyl("cab_stem", "black", lx, ly, z0, z0 + 70.0, 4.0)
        f.cyl("cab_foot", "black", lx, ly, z0, z0 + 4.0, 26.0)
        f.cyl("cab_candle", "candle", lx, ly, z0 + 75.0, z0 + 90.0, 3.5)
        f.ell("cab_flame", "bulb_warm", lx, ly, z0 + 93.0, 2.2, 2.2, 3.0)
        for gx, gy in ((17.0, -11.0), (-15.0, 13.0)):
            f.cyl("cab_glass", "glass", lx + gx, ly + gy, z0 + 75.0, z0 + 87.0, 3.2)
    R = 88.0
    chair(f, lx, ly + R, z0, -90.0)    # north chair faces south, to the stage
    chair(f, lx + R, ly, z0, 180.0)    # east chair faces west, to the table
    chair(f, lx - R, ly, z0, 0.0)      # west chair faces east, to the table
    bump("cabaret tables")


def standing_table(f, lx, ly, z0):
    """A round standing drinks table for the forecourt, with two stools."""
    f.cyl("stand_top", "marble", lx, ly, z0 + 104.0, z0 + 109.0, 42.0)
    f.cyl("stand_rim", "brass", lx, ly, z0 + 102.0, z0 + 105.0, 43.0)
    f.cyl("stand_stem", "black", lx, ly, z0, z0 + 104.0, 4.0)
    f.cyl("stand_ring", "brass", lx, ly, z0 + 22.0, z0 + 25.0, 15.0)
    f.cyl("stand_foot", "black", lx, ly, z0, z0 + 4.0, 27.0)
    f.cyl("stand_candle", "candle", lx, ly, z0 + 109.0, z0 + 121.0, 3.2)
    f.ell("stand_flame", "bulb_warm", lx, ly, z0 + 124.0, 2.0, 2.0, 3.0)
    bar_stool(f, lx - 100.0, ly, z0, yaw=0.0)      # both face the table
    bar_stool(f, lx + 100.0, ly, z0, yaw=180.0)
    bump("standing tables")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=55.0, step=240.0):
    """A sagging wire with warm bulbs between two world points (above head height)."""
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
              math.hypot(hl, dz), 1.2, 1.2, math.degrees(math.atan2(dy, dx)),
              math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def parked_car(f, lx, ly, z0, yaw, body_mk):
    """A parked luxury sedan on the drive (z0 is the drive top): the real generated sedan from
    the project's car kit when its meshes load (body, glass, trim, ring tyres and rims, lenses,
    plates), else a box-built sedan with a raked glasshouse, pillars, mirrors, bumpers, grille
    and emissive head and tail lights."""
    cf = f.sub(lx, ly, yaw, z0)
    if ("car_body_sedan" in MESH and "car_glass_sedan" in MESH and "car_trim_sedan" in MESH
            and "car_tyre" in MESH and "car_rim" in MESH):
        # the real generated sedan (bay_cars_detail.py), assembled exactly as that script places it
        paint = {"black": "paint_black", "steel": "paint_silver"}.get(body_mk, "paint_white")

        def part(label, key, px, py, pz, sx=100.0, sy_=None, sz_=None, mks=None):
            x, y = cf.world(px, py)
            cf.b.mesh(label, key, x, y, cf.oz + pz, sx / 100.0, (sx if sy_ is None else sy_) / 100.0,
                      (sx if sz_ is None else sz_) / 100.0, cf.yaw, mats=mks)

        part("car_body", "car_body_sedan", 0.0, 0.0, 0.0, mks=[paint])
        part("car_glass", "car_glass_sedan", 0.0, 0.0, 0.0)
        part("car_trim", "car_trim_sedan", 0.0, 0.0, 0.0)
        wr = 33.0                       # wheel radius; axle 130 cm, tyre face 91 cm, tyre 24 wide
        for s in (-1.0, 1.0):
            for ax in (-130.0, 130.0):
                part("car_tyre", "car_tyre", ax, s * 79.0, wr, 2 * wr, 24.0, 2 * wr)
                part("car_rim", "car_rim", ax, s * 79.0, wr, 2 * wr, 24.0, 2 * wr)
        for s in (-1.0, 1.0):
            part("car_head", "car_lens", 213.0, s * 42.0, 62.0, 6.0, 30.0, 8.0, mks=["car_head"])
            part("car_tail", "car_lens", -214.5, s * 42.0, 64.0, 4.0, 30.0, 8.0, mks=["car_tail"])
        part("car_tail_bar", "car_lens", -215.5, 0.0, 64.0, 1.0, 52.0, 2.0, mks=["car_tail"])
        part("car_plate_f", "car_plate", 215.9, 0.0, 30.0)
        part("car_plate_r", "car_plate", -215.9, 0.0, 48.0)
        bump("parked cars")
        return
    L, W = 470.0, 190.0
    cf.box("car_sill", "black", 0.0, 0.0, 26.0, 42.0, L - 34.0, W + 2.0)
    cf.box("car_body", body_mk, 0.0, 0.0, 40.0, 82.0, L, W)
    cf.box("car_shoulder", body_mk, -6.0, 0.0, 82.0, 93.0, L - 66.0, W - 10.0)
    cf.box("car_hood", body_mk, 137.0, 0.0, 82.0, 89.0, 196.0, W - 18.0)
    cf.box("car_boot", body_mk, -137.0, 0.0, 82.0, 91.0, 196.0, W - 16.0)
    # raked glasshouse: three shrinking layers read as raked screens from any angle
    cf.box("car_cabin_lo", "glass_upper", -20.0, 0.0, 93.0, 111.0, 246.0, W - 30.0)
    cf.box("car_cabin_mid", "glass_upper", -23.0, 0.0, 111.0, 127.0, 222.0, W - 42.0)
    cf.box("car_cabin_hi", "glass_upper", -27.0, 0.0, 127.0, 139.0, 188.0, W - 56.0)
    cf.box("car_roof", body_mk, -30.0, 0.0, 139.0, 145.0, 168.0, W - 62.0)
    for sy in (-1.0, 1.0):
        cf.box("car_pillar_a", "black", 99.0, sy * (W / 2.0 - 18.0), 93.0, 139.0, 7.0, 7.0)
        cf.box("car_pillar_c", "black", -138.0, sy * (W / 2.0 - 18.0), 93.0, 139.0, 7.0, 7.0)
        cf.box("car_pillar_b", "black", -20.0, sy * (W / 2.0 - 20.0), 93.0, 139.0, 6.0, 6.0)
        cf.box("car_mirror", body_mk, 92.0, sy * (W / 2.0 + 7.0), 96.0, 104.0, 14.0, 18.0)
        cf.box("car_door_line", "black", 18.0, sy * (W / 2.0 + 0.6), 44.0, 88.0, 2.0, 0.6)
        cf.box("car_door_line2", "black", -104.0, sy * (W / 2.0 + 0.6), 44.0, 88.0, 2.0, 0.6)
        cf.box("car_handle", "brass", -34.0, sy * (W / 2.0 + 1.8), 78.0, 81.0, 22.0, 3.0)
    cf.box("car_bumper_f", "dark_metal", L / 2.0 - 4.0, 0.0, 30.0, 46.0, 12.0, W - 4.0)
    cf.box("car_bumper_r", "dark_metal", -L / 2.0 + 4.0, 0.0, 30.0, 46.0, 12.0, W - 4.0)
    cf.box("car_grille", "black", L / 2.0 + 2.0, 0.0, 50.0, 68.0, 4.0, 92.0)
    for i in range(3):
        cf.box("car_grille_slat", "steel", L / 2.0 + 4.2, 0.0, 54.0 + i * 5.0, 56.0 + i * 5.0, 1.0, 88.0)
    cf.box("car_plate", "glow_white", -L / 2.0 - 1.0, 0.0, 48.0, 60.0, 2.0, 40.0)
    for sx in (-150.0, 150.0):
        for sy in (-1.0, 1.0):
            cf.rod("car_tyre", "black", sx, sy * (W / 2.0 - 10.0), 36.0, 26.0, 36.0, roll=90.0)
            cf.rod("car_hub", "steel", sx, sy * (W / 2.0 + 3.0), 36.0, 8.0, 17.0, roll=90.0)
            cf.rod("car_hub_cap", "brass", sx, sy * (W / 2.0 + 7.5), 36.0, 2.0, 6.0, roll=90.0)
    for sy in (-1.0, 1.0):
        cf.ell("car_head", "glow_white", L / 2.0 + 5.0, sy * 60.0, 62.0, 8.0, 18.0, 9.0)
        cf.box("car_head_ring", "steel", L / 2.0 + 2.0, sy * 60.0, 54.0, 70.0, 3.0, 38.0)
        cf.box("car_tail_l", "neon_pink", -L / 2.0 - 1.5, sy * 60.0, 60.0, 72.0, 2.0, 38.0)
    bump("parked cars")


def brick_wall(f, z0, height, width, rng):
    """A true-scale running-bond brick backdrop on the stage back wall (frame-local, centred x 0,
    brick backs on ly -880 just inside the back wall's inner face at -890, fronts toward the
    audience at +ly): 22 cm stretchers, 7.5 cm courses, 1 cm mortar joints over a light mortar
    panel, with a stone plinth and coping. Tones are muted greys (no browns)."""
    f.box("brick_mortar", "concrete", 0.0, -885.0, z0, z0 + height, width, 10.0)
    f.box("brick_plinth", "stone_dark", 0.0, -879.0, z0 - 6.0, z0 + 2.0, width + 20.0, 24.0)
    tones = (("stone", 0.62), ("concrete", 0.88), ("darkstone", 1.01))
    nrows = int(height // 8.5)
    made = 0
    for r in range(nrows):
        zc = z0 + 2.0 + r * 8.5 + 3.75
        offset = 11.5 if r % 2 else 0.0
        x = -width / 2.0 + 11.0 + offset
        while x + 10.5 <= width / 2.0:
            u = rng.random()
            mk = tones[0][0] if u < tones[0][1] else (tones[1][0] if u < tones[1][1] else tones[2][0])
            f.boxc("brick", mk, x, -876.0 + rng.uniform(-0.6, 0.6), zc, 21.0, 8.0, 7.5)
            made += 1
            x += 23.0
    f.box("brick_coping", "stone_white", 0.0, -879.0, z0 + height, z0 + height + 8.0, width + 16.0, 22.0)
    bump("bricks", made)


def mic_stand(f, lx, ly, z0):
    """The mic stand at centre stage: weighted base, slim pole, boom reaching toward the
    audience (+ly), mic and head at its end, and a cable sagging back to the pole."""
    f.cyl("mic_base", "black", lx, ly, z0, z0 + 3.0, 19.0)
    f.cyl("mic_pole", "steel", lx, ly, z0, z0 + 152.0, 1.7)
    top = (lx, ly, z0 + 148.0)
    boom_end = (lx, ly + 58.0, z0 + 176.0)
    f.seg("mic_boom", "steel", top, boom_end, 3.2)
    f.seg("mic_body", "black_metal", boom_end, (lx, ly + 74.0, z0 + 182.0), 6.5)
    f.ell("mic_head", "black", lx, ly + 78.0, z0 + 184.0, 7.0, 7.0, 9.0)
    f.seg("mic_cable", "black", boom_end, (lx, ly + 30.0, z0 + 102.0), 1.3)
    f.seg("mic_cable", "black", (lx, ly + 30.0, z0 + 102.0), (lx, ly + 3.0, z0 + 78.0), 1.3)
    bump("mic stands")


def stage_stool(f, lx, ly, z0):
    """The performer's stool on stage: a cushioned round seat on three legs."""
    f.cyl("stage_stool_seat", "black", lx, ly, z0 + 62.0, z0 + 69.0, 19.0)
    f.cyl("stage_stool_cush", "velvet_plum", lx, ly, z0 + 69.0, z0 + 72.0, 17.0)
    for a in (90.0, 210.0, 330.0):
        dx, dy = rel(0.0, 0.0, a, 13.0, 0.0)
        f.cyl("stage_stool_leg", "steel", lx + dx, ly + dy, z0, z0 + 62.0, 2.2)
    bump("stage stools")


# ------------------------------------------------------------------ hall detail helpers
def ring(f, label, mk, lx, ly, z0, z1, r, thick=3.0, n=16):
    """A closed ring of n short bars turned round (lx, ly), joints overlapped a hair."""
    chord = 2.0 * r * math.sin(math.pi / n) + 0.6
    for i in range(n):
        a = 360.0 * i / n
        px, py = rel(lx, ly, a + 180.0 / n, r, 0.0)
        f.box(label, mk, px, py, z0, z1, chord, thick, yaw=a + 90.0 + 180.0 / n)


def sconce(f, lx, ly, zc, face_yaw):
    """A brass wall sconce: plate, arm and a warm globe with a cap, facing face_yaw."""
    sf = f.sub(lx, ly, face_yaw)
    sf.box("sconce_plate", "brass", 0.0, 0.0, zc - 14.0, zc + 14.0, 2.0, 16.0)
    sf.rod("sconce_arm", "brass", 6.0, 0.0, zc, 12.0, 1.2, pitch=90.0)
    sf.ell("sconce_globe", "bulb_warm", 15.0, 0.0, zc, 7.0, 7.0, 9.0)
    sf.cyl("sconce_cap", "brass", 15.0, 0.0, zc + 8.0, zc + 11.0, 3.0)
    bump("sconces")


def framed_art(f, lx, ly, zc, w, h, face_yaw, art_mk="art_a"):
    """A framed picture on the wall: black back, art face, brass frame bars."""
    af = f.sub(lx, ly, face_yaw)
    af.box("art_back", "black", 0.0, 0.0, zc - h / 2.0, zc + h / 2.0, 2.0, w)
    af.box("art_face", art_mk, 1.5, 0.0, zc - h / 2.0 + 4.0, zc + h / 2.0 - 4.0, 1.0, w - 8.0)
    for sy in (-1.0, 1.0):
        af.box("art_frame_v", "brass", 2.0, sy * (w / 2.0 - 1.0), zc - h / 2.0, zc + h / 2.0, 2.0, 2.0)
    for sz in (-1.0, 1.0):
        af.box("art_frame_h", "brass", 2.0, 0.0, zc + sz * (h / 2.0 - 1.0) - 1.0,
               zc + sz * (h / 2.0 - 1.0) + 1.0, 2.0, w)
    bump("art")


def chandelier(f, lx, ly, z_ring, z_top):
    """A brass ring chandelier with warm candle bulbs, hung on three chains."""
    f.cyl("chand_canopy", "brass", lx, ly, z_top - 5.0, z_top, 9.0)
    f.cyl("chand_stem", "brass", lx, ly, z_ring, z_top - 5.0, 1.4)
    ring(f, "chand_ring", "brass", lx, ly, z_ring, z_ring + 4.0, 140.0, 3.0, 16)
    for i in range(16):
        px, py = rel(lx, ly, 22.5 * i, 140.0, 0.0)
        f.cyl("chand_cup", "brass", px, py, z_ring - 3.0, z_ring, 3.0)
        f.ell("chand_bulb", "bulb_warm", px, py, z_ring - 8.0, 3.0, 3.0, 5.0)
    for a in (30.0, 150.0, 270.0):
        px, py = rel(lx, ly, a, 140.0, 0.0)
        f.seg("chand_chain", "brass", (px, py, z_ring + 4.0), (lx, ly, z_top - 5.0), 1.0)
    bump("chandeliers")


# ------------------------------------------------------------------ the hall
def pavilion(b, cx, cy, pz, name, act, neon_mk, neon_rgb, rng):
    """The glass-fronted hall with its stage, cabaret floor and lobby bar, on the pad frame.
    Front (entrance and glass) faces +ly; the stage stands at -ly against the brick wall."""
    f = Frame(b, cx, cy, pz, 0.0)
    FL = 5.0                       # interior floor top, above the pad
    W, D = 3400.0, 1900.0
    HW, HD = W / 2.0, D / 2.0
    WT = 625.0                     # wall top (ceiling panel hangs at 608..620 below this)

    # floors, a brass inlay round the cabaret floor, roof slab with a dark edge band, glow strip,
    # parapet with white coping, roof plant behind louvres, a vent and a roof hatch
    f.box("pav_floor", "stone", 0.0, 0.0, -6.0, 0.5, W + 120.0, D + 120.0)
    f.box("pav_floor_in", "int_floor", 0.0, 0.0, 0.5, FL, W - 120.0, D - 120.0)
    for sy in (-330.0, 800.0):
        f.box("floor_inlay", "brass", 270.0, sy, FL, FL + 0.5, 2340.0, 2.5)
    for sx in (-900.0, 1440.0):
        f.box("floor_inlay", "brass", sx, 235.0, FL, FL + 0.5, 2.5, 1130.0)
    # dark edge band under the roof slab, built as four perimeter bars (a solid box would swallow
    # the hanging ceiling panel and its downlights below it)
    for sy in (-1.0, 1.0):
        f.box("pav_roof_edge", "dark_metal", 0.0, sy * (HD + 72.0), WT - 25.0, WT, W + 164.0, 20.0)
    for sx in (-1.0, 1.0):
        f.box("pav_roof_edge", "dark_metal", sx * (HW + 72.0), 0.0, WT - 25.0, WT, 20.0, D + 124.0)
    f.box("pav_roof", "concrete", 0.0, 0.0, WT, WT + 40.0, W + 160.0, D + 160.0)
    for sy in (-1.0, 1.0):
        f.box("pav_roof_glow", "glow_warm", 0.0, sy * (HD + 83.5), WT - 18.0, WT - 2.0, W - 400.0, 3.0)
    for sx in (-1.0, 1.0):
        f.box("pav_roof_glow", "glow_warm", sx * (HW + 83.5), 0.0, WT - 18.0, WT - 2.0, 3.0, D - 400.0)
    f.box("pav_roof_deck", "roof_dark", 0.0, 0.0, WT + 40.0, WT + 47.0, W - 140.0, D - 140.0)
    for sy in (-1.0, 1.0):
        f.box("pav_parapet", "limestone", 0.0, sy * (HD - 42.0), WT + 40.0, WT + 120.0, W - 120.0, 24.0)
        f.box("pav_coping", "stone_white", 0.0, sy * (HD - 42.0), WT + 120.0, WT + 133.0, W - 120.0, 36.0)
    for sx in (-1.0, 1.0):
        f.box("pav_parapet", "limestone", sx * (HW - 42.0), 0.0, WT + 40.0, WT + 120.0, 24.0, D - 168.0)
        f.box("pav_coping", "stone_white", sx * (HW - 42.0), 0.0, WT + 120.0, WT + 133.0, 36.0, D - 168.0)
    for hx, hy in ((-900.0, -400.0), (700.0, 300.0)):
        f.box("pav_hvac", "roof_grey", hx, hy, WT + 47.0, WT + 207.0, 360.0, 240.0)
        f.box("pav_hvac_cap", "roof_dark", hx, hy, WT + 207.0, WT + 217.0, 380.0, 260.0)
        f.cyl("pav_hvac_fan", "roof_dark", hx, hy, WT + 217.0, WT + 233.0, 70.0)
        f.cyl("pav_hvac_hub", "roof_metal", hx, hy, WT + 233.0, WT + 241.0, 16.0)
        for i in range(-8, 9):
            for sy in (-1.0, 1.0):
                f.box("pav_hvac_louvre", "roof_metal", hx + i * 20.0, hy + sy * 124.0,
                      WT + 60.0, WT + 195.0, 4.0, 6.0)
    f.cyl("pav_vent", "roof_metal", 1200.0, -600.0, WT + 47.0, WT + 255.0, 28.0)
    f.cyl("pav_vent_cap", "dark_metal", 1200.0, -600.0, WT + 255.0, WT + 267.0, 40.0)
    f.box("pav_hatch", "roof_dark", 300.0, 480.0, WT + 47.0, WT + 80.0, 120.0, 120.0)
    f.box("pav_hatch_lid", "roof_metal", 300.0, 480.0, WT + 80.0, WT + 86.0, 136.0, 136.0)
    # rooftop name sign on the front parapet, lit letters on a black panel
    f.box("roof_sign", "sign_black", 0.0, HD - 20.0, WT + 133.0, WT + 213.0, 1800.0, 8.0)
    f.box("roof_sign_edge", "brass", 0.0, HD - 15.5, WT + 213.0, WT + 218.0, 1820.0, 3.0)
    f.text("roof_name", name, 0.0, HD - 12.0, WT + 172.0, 40.0, (255, 214, 150), yaw=90.0)

    # end walls (east/west) in limestone with a dark base band, a brass string course and a white cornice
    for sx in (-1.0, 1.0):
        f.box("pav_end", "limestone", sx * (HW - 30.0), 0.0, FL, WT, 60.0, D)
        f.box("pav_end_base", "stone_dark", sx * (HW + 6.0), 0.0, FL, FL + 120.0, 72.0, D)
        f.box("pav_end_band", "brass", sx * (HW + 8.0), 0.0, FL + 120.0, FL + 124.0, 76.0, D)
        f.box("pav_end_cornice", "stone_white", sx * (HW + 10.0), 0.0, WT - 65.0, WT, 80.0, D)
        for wy in (-700.0, -350.0, 350.0, 700.0):     # stone panel joints, a dark shadow line
            f.box("pav_joint", "stone_dark", sx * (HW + 0.5), wy, FL + 124.0, WT - 65.0, 1.0, 1.5)
    # applied warm windows on both end walls: a lit recess behind glass, frame bars, stone sill
    for sx, wins in ((1.0, (-500.0, 0.0, 500.0)), (-1.0, (-500.0, 500.0))):
        for wy in wins:
            f.box("pav_win_reveal", "int_dark", sx * (HW + 2.0), wy, FL + 227.0, FL + 443.0, 4.0, 256.0)
            f.box("pav_win_glow", "warm_strip", sx * (HW + 4.0), wy, FL + 239.0, FL + 431.0, 1.0, 232.0)
            f.box("pav_win_pane", "warm_glass", sx * (HW + 5.5), wy, FL + 235.0, FL + 435.0, 2.0, 240.0)
            f.box("pav_win_ft", "black_metal", sx * (HW + 6.5), wy, FL + 435.0, FL + 443.0, 8.0, 256.0)
            f.box("pav_win_fb", "black_metal", sx * (HW + 6.5), wy, FL + 227.0, FL + 235.0, 8.0, 256.0)
            for s2 in (-1.0, 1.0):
                f.box("pav_win_fv", "black_metal", sx * (HW + 6.5), wy + s2 * 124.0,
                      FL + 235.0, FL + 435.0, 8.0, 8.0)
            f.box("pav_win_sill", "stone_white", sx * (HW + 16.0), wy, FL + 215.0, FL + 227.0, 32.0, 272.0)

    # back (south) wall: limestone outside, the brick stage backdrop inside; stage door and vent outside
    f.box("pav_back", "limestone", 0.0, -(HD - 30.0), FL, WT, W - 120.0, 60.0)
    # the plinth and its string course are interrupted at the stage door (960..1140), not run behind it
    f.box("pav_back_base", "stone_dark", -340.0, -(HD + 6.0), FL, FL + 120.0, 2600.0, 72.0)
    f.box("pav_back_base", "stone_dark", 1390.0, -(HD + 6.0), FL, FL + 120.0, 500.0, 72.0)
    f.box("pav_back_band", "brass", -340.0, -(HD + 8.0), FL + 120.0, FL + 124.0, 2600.0, 76.0)
    f.box("pav_back_band", "brass", 1390.0, -(HD + 8.0), FL + 120.0, FL + 124.0, 500.0, 76.0)
    f.box("stage_door", "black", 1050.0, -(HD - 2.0), FL, FL + 255.0, 180.0, 6.0)
    f.box("stage_door_top", "black_metal", 1050.0, -(HD - 5.0), FL + 255.0, FL + 263.0, 196.0, 8.0)
    f.box("stage_door_lamp", "bulb_warm", 1050.0, -(HD + 2.0), FL + 278.0, FL + 288.0, 30.0, 8.0)
    f.box("back_vent", "dark_metal", -900.0, -HD, FL + 375.0, FL + 495.0, 500.0, 14.0)
    for vz in (FL + 395.0, FL + 425.0, FL + 455.0):
        f.box("back_vent_slat", "black", -900.0, -(HD + 6.0), vz, vz + 8.0, 460.0, 4.0)

    # front piers, then the glass front: sill and head bands, one glass plane, mullions with brass
    # shoes, transom, double doors with kick plates, pulls and jambs
    for sx in (-1.0, 1.0):
        f.box("pav_pier", "limestone", sx * (HW - 80.0), HD - 30.0, FL, WT, 160.0, 180.0)
        f.box("pav_pier_base", "stone_dark", sx * (HW - 80.0), HD - 21.0, FL, FL + 120.0, 176.0, 194.0)
        f.box("pav_pier_band", "brass", sx * (HW - 80.0), HD - 20.0, FL + 120.0, FL + 124.0, 180.0, 192.0)
    for sx in (-1.0, 1.0):       # the sill runs up to the door bay, not across it (the doors reach the floor)
        f.box("front_sill", "black", sx * 835.0, HD, FL, FL + 55.0, 1410.0, 10.0)
    f.box("front_head", "black", 0.0, HD, WT - 65.0, WT, 3080.0, 10.0)
    f.box("front_glass", "glass", 0.0, HD, FL + 55.0, WT - 65.0, 3080.0, 3.0)
    for i in range(13):
        if i == 6:                  # the centre bay is the double door, not a mullion
            continue
        mx = -1540.0 + i * (3080.0 / 12.0)
        f.box("front_mull", "black_metal", mx, HD + 4.0, FL + 55.0, WT - 65.0, 10.0, 8.0)
        f.box("front_mull_shoe", "brass", mx, HD + 4.0, FL + 55.0, FL + 60.0, 12.0, 10.0)
    f.box("front_transom", "black_metal", 0.0, HD + 4.0, FL + 300.0, FL + 308.0, 3080.0, 8.0)
    f.box("front_threshold", "brass", 0.0, HD + 6.0, FL, FL + 2.0, 260.0, 8.0)
    for dx in (-62.0, 62.0):
        f.box("front_door", "glass_upper", dx, HD + 6.0, FL, FL + 300.0, 120.0, 6.0)
        f.box("front_door_kick", "brass", dx, HD + 8.5, FL + 2.0, FL + 26.0, 112.0, 3.0)
        f.box("front_door_rail_t", "black_metal", dx, HD + 6.0, FL + 296.0, FL + 300.0, 120.0, 8.0)
        for px in (-58.0, 58.0):
            f.box("front_door_stile", "black_metal", dx + px, HD + 6.0, FL + 18.0, FL + 296.0, 4.0, 8.0)
    for px in (-28.0, 28.0):
        f.box("front_pull", "brass", px, HD + 10.0, FL + 105.0, FL + 210.0, 4.0, 4.0)
    f.box("front_door_frame", "brass", 0.0, HD + 6.0, FL + 308.0, FL + 316.0, 260.0, 8.0)
    for px in (-130.0, 130.0):
        f.box("front_door_jamb", "brass", px, HD + 6.0, FL, FL + 308.0, 8.0, 8.0)

    # marquee over the doors: canopy, lit soffit, bulb rows, tall lit fascia with a brass edge,
    # blade sign rising from the canopy, tie rods
    f.box("marq_canopy", "dark_metal", 0.0, HD + 150.0, FL + 335.0, FL + 367.0, 2700.0, 300.0)
    f.box("marq_soffit", "glow_warm", 0.0, HD + 150.0, FL + 331.0, FL + 335.0, 2580.0, 260.0)
    f.box("marq_fascia", "sign_black", 0.0, HD + 294.0, FL + 367.0, FL + 557.0, 2700.0, 12.0)
    f.box("marq_edge", "brass", 0.0, HD + 300.0, FL + 557.0, FL + 563.0, 2720.0, 3.0)
    f.box("marq_edge", "brass", 0.0, HD + 300.0, FL + 361.0, FL + 367.0, 2720.0, 3.0)
    for sx in (-1.0, 1.0):
        f.box("marq_edge_v", "brass", sx * 1351.0, HD + 300.0, FL + 367.0, FL + 563.0, 3.0, 3.0)
    f.text("marq_name", name, 0.0, HD + 306.0, FL + 490.0, 62.0, (255, 214, 150), yaw=90.0)
    f.text("marq_act", act, 0.0, HD + 306.0, FL + 418.0, 30.0, (255, 240, 220), yaw=90.0)
    for bx in range(-1300, 1301, 104):
        for bz in (FL + 382.0, FL + 542.0):
            f.ell("marq_bulb", "bulb_warm", float(bx), HD + 304.0, bz, 5.0, 4.0, 6.0)
    for bz in range(int(FL + 390.0), int(FL + 542.0), 104):
        for sx in (-1.0, 1.0):
            f.ell("marq_bulb", "bulb_warm", sx * 1310.0, HD + 304.0, float(bz), 5.0, 4.0, 6.0)
    for bx in range(-1250, 1251, 125):
        f.ell("marq_soffit_bulb", "bulb_warm", float(bx), HD + 278.0, FL + 326.0, 4.5, 4.5, 5.0)
    blade_x = 1280.0
    f.box("marq_blade", "sign_black", blade_x, HD + 130.0, FL + 372.0, FL + 610.0, 14.0, 260.0)
    for sgn in (-1.0, 1.0):
        f.box("marq_blade_neon", neon_mk, blade_x + sgn * 8.0, HD + 130.0, FL + 385.0, FL + 595.0, 2.0, 240.0)
    f.box("marq_blade_cap", "glow_white", blade_x, HD + 130.0, FL + 610.0, FL + 624.0, 20.0, 272.0)
    f.box("marq_blade_collar", "brass", blade_x, HD + 130.0, FL + 372.0, FL + 378.0, 20.0, 272.0)
    for rx in (-1000.0, 1000.0):
        f.seg("marq_rod", "steel", (rx, HD + 294.0, FL + 552.0), (rx, HD + 6.0, FL + 612.0), 4.0)
    f.light("marq_light", 0.0, HD + 150.0, FL + 295.0, 1500.0, 1700.0, (255, 210, 160))

    # poster cases on the front piers, lit faces with tonight's show, facing the street (+ly)
    for sx, pmk in ((-1.0, "panel_cafe"), (1.0, "panel_rest")):
        px = sx * (HW - 80.0)
        f.box("poster_case", "black", px, HD + 66.0, FL + 170.0, FL + 380.0, 140.0, 12.0)
        f.box("poster_face", pmk, px, HD + 73.0, FL + 185.0, FL + 365.0, 118.0, 2.0)
        f.text("poster_text", "TONIGHT 9PM", px, HD + 80.0, FL + 278.0, 15.0, (20, 18, 16), yaw=90.0)

    # ---- the stage: brick backdrop, curtains and pelmet, platform, mic stand, stool, water table
    brick_wall(f, FL + 6.0, 438.0, 2300.0, rng)
    for sx in (-1.0, 1.0):
        f.box("curtain", "velvet_navy", sx * 1310.0, -881.0, FL + 71.0, FL + 465.0, 300.0, 18.0)
        for i in range(7):
            f.box("curtain_rib", "black", sx * 1310.0 - 126.0 + i * 42.0, -868.0,
                  FL + 71.0, FL + 465.0, 12.0, 10.0)
    f.box("pelmet", "black", 0.0, -880.0, FL + 465.0, FL + 540.0, 2800.0, 18.0)
    f.box("pelmet_trim", "brass", 0.0, -869.5, FL + 540.0, FL + 544.0, 2800.0, 3.0)
    for bx in range(-1300, 1301, 200):
        f.ell("pelmet_bulb", "bulb_warm", float(bx), -870.0, FL + 460.0, 5.0, 5.0, 5.0)
    f.box("stage_body", "black", 0.0, -618.0, FL, FL + 65.0, 2300.0, 500.0)
    f.box("stage_top", "dark_metal", 0.0, -618.0, FL + 65.0, FL + 71.0, 2320.0, 520.0)
    f.box("stage_edge", "brass", 0.0, -370.0, FL + 47.0, FL + 65.0, 2320.0, 6.0)
    f.box("stage_edge_light", "black", 0.0, -362.0, FL + 68.0, FL + 72.0, 2120.0, 10.0)
    for fx in range(-1000, 1001, 200):
        f.cyl("foot_can", "dark_metal", float(fx), -360.0, FL + 71.0, FL + 79.0, 7.0)
        f.ell("foot_lens", "bulb_warm", float(fx), -352.0, FL + 75.0, 4.0, 4.0, 3.0)
    f.box("stage_step", "dark_metal", 1150.0, -500.0, FL, FL + 43.0, 170.0, 220.0)
    f.box("stage_step", "dark_metal", 1320.0, -500.0, FL, FL + 19.0, 170.0, 220.0)
    mic_stand(f, 120.0, -640.0, FL + 71.0)
    stage_stool(f, 560.0, -700.0, FL + 71.0)
    f.cyl("stage_table_top", "marble", -620.0, -660.0, FL + 71.0 + 68.0, FL + 71.0 + 73.0, 30.0)
    f.cyl("stage_table_stem", "black", -620.0, -660.0, FL + 71.0, FL + 71.0 + 68.0, 3.5)
    f.cyl("stage_table_foot", "black", -620.0, -660.0, FL + 71.0, FL + 71.0 + 4.0, 20.0)
    f.cyl("stage_bottle", "bottle", -632.0, -668.0, FL + 144.0, FL + 168.0, 4.5)
    f.cyl("stage_glass", "glass", -604.0, -650.0, FL + 144.0, FL + 156.0, 3.2)
    f.cyl("stage_water", "bottle", 185.0, -595.0, FL + 71.0, FL + 95.0, 4.0)
    # two stage monitors and a taped cable run along the stage edge
    for sx in (-1.0, 1.0):
        mf = f.sub(sx * 620.0, -395.0, -90.0, FL + 71.0)   # the wedge faces the performer, not the wall
        mf.box("monitor_body", "black", 0.0, 0.0, 0.0, 26.0, 52.0, 40.0)
        mf.box("monitor_face", "dark_metal", 16.0, 0.0, 8.0, 18.0, 46.0, 34.0, pitch=-16.0)
    f.box("stage_cable", "black", 0.0, -380.0, FL + 71.0, FL + 74.0, 1900.0, 3.0)

    # spot truss on goalpost stands in front of the stage, five LED cans aimed at the stage
    for sx in (-1.0, 1.0):
        f.cyl("truss_post", "steel", sx * 1180.0, -320.0, FL, FL + 425.0, 6.0)
        f.cyl("truss_chain", "black", sx * 1180.0, -320.0, FL + 438.0, WT - 17.0, 1.8)
    f.box("truss_bar", "dark_metal", 0.0, -320.0, FL + 410.0, FL + 440.0, 2360.0, 14.0)
    f.box("truss_bar_lo", "dark_metal", 0.0, -320.0, FL + 380.0, FL + 390.0, 2360.0, 10.0)
    for cxm in (-800.0, 0.0, 800.0):
        f.box("truss_join", "dark_metal", cxm, -320.0, FL + 390.0, FL + 410.0, 10.0, 12.0)
    for sxc in (-900.0, -450.0, 0.0, 450.0, 900.0):
        p0 = (sxc, -320.0, FL + 428.0)
        tx, ty, tz = sxc * 0.5, -680.0, FL + 95.0
        d = math.sqrt((tx - p0[0]) ** 2 + (ty - p0[1]) ** 2 + (tz - p0[2]) ** 2)
        p1 = (p0[0] + (tx - p0[0]) / d * 44.0, p0[1] + (ty - p0[1]) / d * 44.0, p0[2] + (tz - p0[2]) / d * 44.0)
        f.seg("spot_can", "dark_metal", p0, p1, 18.0)
        f.ell("spot_glow", "bulb_warm", p1[0], p1[1], p1[2], 8.0, 8.0, 8.0)
    f.light("stage_light", 0.0, -430.0, FL + 315.0, 2600.0, 1900.0, (255, 214, 170))
    bump("spot trusses")

    # ---- cabaret floor: nine tables in three rows plus two at the stage front, all facing the stage
    for ty in (-120.0, 260.0, 620.0):
        for tx in (-550.0, 250.0, 1050.0):
            cabaret_table(f, tx, ty, FL)
    for tx in (-650.0, 650.0):
        cabaret_table(f, tx, -260.0, FL)
    chandelier(f, 250.0, 300.0, FL + 400.0, WT - 17.0)
    f.light("house_light", 250.0, 300.0, FL + 375.0, 1600.0, 2200.0, (255, 205, 150))

    # host stand by the doors, with a lit menu sheet, and a coat check on the east side
    f.box("host_body", "black", 480.0, 760.0, FL, FL + 107.0, 64.0, 48.0)
    f.box("host_top", "marble", 480.0, 760.0, FL + 107.0, FL + 115.0, 76.0, 58.0)
    f.boxc("host_menu", "glow_white", 480.0, 760.0, FL + 116.0, 40.0, 30.0, 2.0, yaw=20.0)
    f.box("door_mat", "dark_metal", 0.0, 800.0, FL, FL + 4.0, 300.0, 180.0)
    f.box("coat_body", "black", 1260.0, 830.0, FL, FL + 104.0, 220.0, 56.0)
    f.box("coat_top", "marble", 1260.0, 830.0, FL + 104.0, FL + 112.0, 236.0, 66.0)
    for hx in (-90.0, 90.0):
        f.cyl("coat_post", "brass", 1260.0 + hx, 800.0, FL + 112.0, FL + 168.0, 2.0)
    f.box("coat_rail", "brass", 1260.0, 800.0, FL + 168.0, FL + 171.0, 200.0, 3.0)
    for hx in (-60.0, 0.0, 60.0):
        f.cyl("coat_hook", "brass", 1260.0 + hx, 800.0, FL + 160.0, FL + 168.0, 1.0)

    # ---- lobby bar along the west wall: back-bar with shelves and bottles, counter, stools, pendants
    if "counter_stone" in MESH:
        for i, dy in enumerate((-250.0, 250.0)):
            # the counter top is 530 long on a 500 body, so the second unit sits 0.3 cm higher:
            # the two tops never share a height where they overlap (no flicker at the seam)
            cf = f.sub(-1380.0, 250.0 + dy, 0.0, FL + (0.3 if i else 0.0))
            cf.mesh("bar_stone", "counter_stone", 0.0, 0.0, 0.0)
            cf.mesh("bar_top_kit", "counter_top", 0.0, 0.0, 0.0)
            cf.mesh("bar_dark", "counter_dark", 0.0, 0.0, 0.0)
            cf.mesh("bar_brass", "counter_brass", 0.0, 0.0, 0.0)
        f.box("bar_rail", "brass", -1322.0, 250.0, FL + 15.0, FL + 22.0, 5.0, 960.0)
        for by in (-150.0, 50.0, 250.0, 450.0, 650.0):
            f.box("bar_rail_brk", "brass", -1332.0, by, FL + 15.0, FL + 22.0, 20.0, 6.0)
    else:
        f.box("bar_front", "black", -1380.0, 250.0, FL, FL + 107.0, 80.0, 1000.0)
        f.box("bar_face", "dark_metal", -1338.5, 250.0, FL + 13.0, FL + 87.0, 3.0, 920.0)
        f.box("bar_top", "marble", -1380.0, 250.0, FL + 107.0, FL + 116.0, 130.0, 1060.0)
        f.box("bar_rail", "brass", -1322.0, 250.0, FL + 15.0, FL + 22.0, 5.0, 960.0)
        for by in (-150.0, 50.0, 250.0, 450.0, 650.0):
            f.box("bar_rail_brk", "brass", -1332.0, by, FL + 15.0, FL + 22.0, 20.0, 6.0)
        for ty in (0.0, 250.0, 500.0):
            f.cyl("bar_tap", "steel", -1400.0, ty, FL + 116.0, FL + 150.0, 3.5)
            f.box("bar_spout", "steel", -1388.0, ty, FL + 143.0, FL + 147.0, 26.0, 4.0)
        for gy in (-80.0, 120.0, 380.0, 580.0):
            f.cyl("bar_glass", "glass", -1362.0, gy, FL + 116.0, FL + 128.0, 3.2)
    if "backbar_dark" in MESH:
        bb = f.sub(-1600.0, 250.0, 0.0, FL)     # standing on the interior floor, like the counter
        s = 1000.0 / 700.0
        bb.mesh("bar_back_kit", "backbar_dark", 0.0, 0.0, 0.0, sy=s)
        bb.mesh("bar_back_shelf_kit", "backbar_shelf", 0.0, 0.0, 0.0, sy=s)
        bb.box("bar_mirror", "mirror", -14.5, 0.0, 30.0, 226.0, 1.0, 940.0)
        for sz in (56.0, 100.0, 144.0, 188.0):
            bb.box("bar_strip", "warm_strip", 17.5, 0.0, sz - 8.0, sz - 6.0, 1.0, 940.0)
        rng_b = random.Random(7)
        for si, sz in enumerate((61.0, 105.0, 149.0, 193.0)):
            for i in range(6):
                bx = -210.0 + i * 84.0 + rng_b.uniform(-10.0, 10.0)
                bb.mesh("bar_bottle_kit", "bottle2" if (i + si) % 3 == 0 else "bottle",
                        0.0, bx, sz, yaw=rng_b.uniform(0.0, 360.0))
    else:
        f.box("bar_back_counter", "black", -1595.0, 250.0, FL, FL + 90.0, 70.0, 1000.0)
        f.box("bar_back_top", "marble", -1595.0, 250.0, FL + 90.0, FL + 98.0, 86.0, 1040.0)
        f.box("bar_back", "dark_metal", -1628.0, 250.0, FL, FL + 315.0, 24.0, 1100.0)
        f.box("bar_back_glow", "counter_glow", -1614.0, 250.0, FL + 125.0, FL + 280.0, 4.0, 1000.0)
        for sz in (FL + 130.0, FL + 200.0):
            f.box("bar_shelf", "glass", -1600.0, 250.0, sz, sz + 4.0, 48.0, 1000.0)
        bottle_mks = ("bottle", "glass", "bulb_amber")
        for row, (bz0, bz1) in enumerate(((FL + 134.0, FL + 164.0), (FL + 204.0, FL + 234.0),
                                         (FL + 98.0, FL + 128.0))):
            nb = 14 if row < 2 else 9
            for i in range(nb):
                by = -180.0 + i * (860.0 / max(1, nb - 1)) if nb > 1 else 250.0
                f.cyl("bar_bottle", bottle_mks[(i + row) % 3], -1600.0 if row < 2 else -1595.0, by, bz0, bz1, 4.5)
    f.box("bar_neon", neon_mk, -1638.0, 250.0, FL + 330.0, FL + 338.0, 4.0, 1000.0)
    for by in (-150.0, 50.0, 250.0, 450.0, 650.0):
        bar_stool(f, -1295.0, by, FL, yaw=180.0)     # facing the counter, west of them
    for py in (-100.0, 250.0, 600.0):
        top = FL + 310.0
        if "pendant" in MESH:
            f.mesh("bar_pendant", "pendant", -1380.0, py, top, 0.55, hang=True)
        else:
            f.cyl("bar_shade", "brass", -1380.0, py, FL + 317.0, FL + 345.0, 21.0)
            f.ell("bar_bulb", "bulb_warm", -1380.0, py, FL + 310.0, 4.5, 4.5, 6.5)
            top = FL + 345.0
        f.cyl("bar_cord", "black", -1380.0, py, top, WT - 17.0, 1.2)
    f.light("bar_light", -1350.0, 250.0, FL + 325.0, 1200.0, 1500.0, (255, 205, 150))
    bump("lobby bars")

    # east wall inside: lit poster panels, sconces and framed art, a neon club name over them
    for i, py in enumerate((-450.0, 0.0, 450.0)):
        f.box("east_poster", "black", HW - 65.0, py, FL + 235.0, FL + 435.0, 10.0, 300.0)
        f.box("east_poster_face", "panel_cafe" if i % 2 == 0 else "panel_rest", HW - 72.0, py,
              FL + 251.0, FL + 419.0, 4.0, 268.0)
    for py in (-680.0, 700.0):
        sconce(f, HW - 60.0, py, FL + 330.0, 180.0)
    framed_art(f, HW - 61.0, 850.0, FL + 300.0, 120.0, 160.0, 180.0, "art_b")
    f.text("east_neon", name, HW - 70.0, 0.0, FL + 495.0, 34.0, neon_rgb, yaw=180.0)

    # west wall above the bar: sconces and art either side of the back-bar
    for py in (-620.0, 940.0):
        sconce(f, -(HW - 60.0), py, FL + 380.0, 0.0)
    framed_art(f, -(HW - 61.0), 850.0, FL + 300.0, 120.0, 160.0, 0.0, "art_a")

    # dark ceiling with a warm cove, three beams and recessed downlight discs
    f.box("ceiling", "dark_metal", 0.0, 0.0, WT - 17.0, WT - 5.0, W - 120.0, D - 120.0)
    for sy in (-1.0, 1.0):
        f.box("ceil_cove", "counter_glow", 0.0, sy * (HD - 66.0), WT - 21.0, WT - 17.0, W - 160.0, 4.0)
    for sx in (-1.0, 1.0):
        f.box("ceil_cove", "counter_glow", sx * (HW - 66.0), 0.0, WT - 21.0, WT - 17.0, 4.0, D - 160.0)
    for by in (-500.0, 0.0, 500.0):
        f.box("ceil_beam", "black", 0.0, by, WT - 29.0, WT - 17.0, W - 136.0, 18.0)
    for dx in (-1000.0, 0.0, 1000.0):
        for dy in (-300.0, 250.0, 700.0):
            f.cyl("downlight", "glow_warm", dx, dy, WT - 25.0, WT - 17.0, 9.0)
    bump("pavilions")


def palm_planter(f, lx, ly, z0):
    """A lathe-turned stone planter with a potted palm and a low shrub ring."""
    pot_h = MESH["round_planter"]["bounds"][0][2] if "round_planter" in MESH else 44.0
    if not f.mesh("palm_pot", "round_planter", lx, ly, z0):
        f.cyl("palm_pot_fb", "planter", lx, ly, z0, z0 + pot_h, 32.0)
    f.mesh_h("palm_tree", "palm", lx, ly, z0 + pot_h, 340.0)
    f.mesh("palm_shrub", "shrub_ext", lx + 30.0, ly + 20.0, z0 + pot_h, 0.5)
    bump("palm planters")


def build_club(b, cx, cy, pz, name, act, neon_mk, neon_rgb, rng):
    """One whole club on its pad frame (axis-aligned, centre cx, cy, pad top pz)."""
    f = Frame(b, cx, cy, pz, 0.0)
    pavilion(b, cx, cy + PAV_EY, pz, name, act, neon_mk, neon_rgb, rng)

    # south drop-off strip: asphalt with kerbs, edge lines and a dashed centre line, two parked
    # cars, the pylon corner
    f.box("drv_asphalt", "asphalt", 0.0, -1625.0, 0.0, 1.5, 5200.0, 750.0)
    for sy in (-1.0, 1.0):
        f.box("drv_kerb", "kerb", 0.0, -1625.0 + sy * 365.0, 0.0, 12.0, 5240.0, 20.0)
        f.box("drv_edge_line", "stone_white", 0.0, -1625.0 + sy * 335.0, 1.5, 2.0, 5060.0, 6.0)
    for i in range(-6, 7):
        f.box("drv_dash", "stone_white", i * 400.0, -1625.0, 1.5, 2.5, 200.0, 8.0)
    parked_car(f, -1750.0, -1650.0, 1.5, 2.0, "black")
    parked_car(f, 1700.0, -1580.0, 1.5, 177.0, "steel")
    f.box("pylon_island", "stone", 2350.0, -1720.0, 1.5, 7.5, 700.0, 300.0)
    f.box("pylon_island_top", "stone_white", 2350.0, -1720.0, 7.5, 9.0, 680.0, 280.0)
    pf = f.sub(2350.0, -1720.0, 0.0, 9.0)
    for px in (-150.0, 150.0):
        pf.box("pylon_post", "black", px, 0.0, 0.0, 285.0, 10.0, 10.0)
        pf.cyl("pylon_post_base", "brass", px, 0.0, 0.0, 8.0, 9.0)
    pf.box("pylon_board", "black", 0.0, 0.0, 285.0, 425.0, 560.0, 14.0)
    pf.box("pylon_frame_t", "brass", 0.0, 0.0, 425.0, 432.0, 572.0, 18.0)
    pf.box("pylon_frame_b", "brass", 0.0, 0.0, 278.0, 285.0, 572.0, 18.0)
    for px in (-1.0, 1.0):
        pf.box("pylon_frame_v", "brass", px * 283.0, 0.0, 285.0, 425.0, 6.0, 18.0)
    for sy in (-1.0, 1.0):
        pf.box("pylon_face", "glow_warm", 0.0, sy * 8.5, 300.0, 410.0, 520.0, 3.0)
        pf.text("pylon_name", name, 0.0, sy * 14.0, 355.0, 38.0, (24, 20, 16), yaw=270.0 if sy < 0 else 90.0)
    bump("pylon signs")

    # forecourt (north): entrance mat, paver band, standing tables, rope queue, benches, planters,
    # bollards along the north edge with a centre gap, festoon posts and spans, lanterns, a bin
    f.box("court_mat", "dark_metal", 0.0, PAV_EY + HD_FRONT_MAT_Y, 0.0, 2.5, 340.0, 260.0)
    f.box("court_band", "band", 0.0, 1420.0, 0.0, 1.5, 4000.0, 120.0)
    standing_table(f, -1100.0, 1250.0, 0.0)
    standing_table(f, 0.0, 1650.0, 0.0)
    standing_table(f, 1100.0, 1250.0, 0.0)
    for sx in (-300.0, 0.0, 300.0):
        f.cyl("rope_post", "steel", sx, 1150.0, 0.0, 92.0, 3.5)
        f.cyl("rope_base", "black", sx, 1150.0, 0.0, 3.0, 16.0)
        f.ell("rope_ball", "brass", sx, 1150.0, 96.0, 6.0, 6.0, 6.0)
    for sx in (-1.0, 1.0):
        f.seg("rope", "awning_red", (sx * 300.0, 1150.0, 90.0), (sx * 150.0, 1150.0, 80.0), 4.0)
        f.seg("rope", "awning_red", (sx * 150.0, 1150.0, 80.0), (0.0, 1150.0, 90.0), 4.0)
    bump("rope queues")
    bench(f, -1400.0, 1750.0, 0.0, -90.0)
    bench(f, 1400.0, 1750.0, 0.0, -90.0)
    planter_rect(f, -2450.0, 1350.0, 0.0)
    planter_rect(f, 2450.0, 1350.0, 0.0)
    for bx in (-2400.0, -1600.0, -800.0, 800.0, 1600.0, 2400.0):
        bollard(f, bx, 1925.0, 0.0)
    waste_bin(f, 700.0, 900.0, 0.0)
    for sx in (-1.0, 1.0):
        if "lantern_post" in MESH:
            f.mesh("door_lantern", "lantern_post", sx * 420.0, 1290.0, 0.0)
            f.mesh("door_lantern_glass", "lantern_glass", sx * 420.0, 1290.0, 0.0)
        else:
            f.cyl("door_lantern_fb", "black", sx * 420.0, 1290.0, 0.0, 300.0, 3.0)
            f.ell("door_lantern_glow", "bulb_warm", sx * 420.0, 1290.0, 306.0, 8.0, 8.0, 10.0)
    palm_planter(f, -700.0, 1320.0, 0.0)
    palm_planter(f, 700.0, 1320.0, 0.0)
    posts = []
    for px, py in ((-2400.0, 900.0), (2400.0, 900.0), (-2400.0, 1800.0), (2400.0, 1800.0)):
        if "festoon_post" in MESH:
            f.mesh("court_post", "festoon_post", px, py, 0.0)
            ph = MESH["festoon_post"]["bounds"][0][2]
        else:
            f.cyl("court_post", "black", px, py, 0.0, 460.0, 4.0)
            f.ell("court_post_cap", "bulb_warm", px, py, 464.0, 5.0, 5.0, 6.0)
            ph = 460.0
        wx, wy = f.world(px, py)
        posts.append((wx, wy, pz + ph))
    bump("forecourt posts", 4)
    festoon(b, posts[2][0], posts[2][1], posts[2][2], posts[3][0], posts[3][1], posts[3][2])
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[2][0], posts[2][1], posts[2][2])
    festoon(b, posts[1][0], posts[1][1], posts[1][2], posts[3][0], posts[3][1], posts[3][2])
    f.light("court_light", 0.0, 1400.0, 340.0, 1400.0, 2000.0, (255, 205, 150))
    bump("clubs")


def pad(b, cx, cy, mn, gz):
    """The club's ground: a stone plinth stepping into the slope, a grass ring, and the paved
    pad. Returns the pad top the club stands on (gz + 18)."""
    pz = gz + 18.0
    f = Frame(b, cx, cy, pz, 0.0)
    f.box("plinth", "stone_dark", 0.0, 0.0, mn - 120.0 - pz, -16.0, 2 * APX, 2 * APY)
    f.box("grass_soil", "soil", 0.0, 0.0, -16.0, -2.0, 2 * APX, 2 * APY)
    # grass ring round the pave, its top 0.5 cm below the pad top (never coplanar)
    for sy in (-1.0, 1.0):
        f.box("grass_ring", "grass", 0.0, sy * (APY - 150.0), -2.0, -0.5, 2 * APX, 300.0)
    for sx in (-1.0, 1.0):
        f.box("grass_ring", "grass", sx * (APX - 150.0), 0.0, -2.0, -0.5, 300.0, 2 * APY - 600.0)
    f.box("pad_pave", "pave", 0.0, 0.0, -2.0, 0.0, SITE_W, SITE_D)
    # a 30 cm paver band along the pad's north, east and west edges (the drive covers the south)
    f.box("pad_band", "band", 0.0, SITE_D / 2.0 - 15.0, 0.0, 0.6, SITE_W - 60.0, 30.0)
    for sx in (-1.0, 1.0):
        f.box("pad_band", "band", sx * (SITE_W / 2.0 - 15.0), 0.0, 0.0, 0.6, 30.0, SITE_D)
    return pz


def try_site(batch, clear, cx, cy, block, district, names, built_count):
    """Try one candidate centre. Returns (cx, cy) when a club was built there, else None."""
    what = f"club {block} ({district})"
    pts = [(cx - APX, cy - APY), (cx + APX, cy - APY), (cx - APX, cy + APY), (cx + APX, cy + APY),
           (cx, cy), (cx - APX, cy), (cx + APX, cy), (cx, cy - APY), (cx, cy + APY)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {what} at ({cx:.0f}, {cy:.0f}): no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > OP.SLOPE_BUILD:
        log(f"skip {what} at ({cx:.0f}, {cy:.0f}): ground varies {max(zs) - min(zs):.0f} cm over "
            f"limit {OP.SLOPE_BUILD:.0f}")
        return None
    for (qx, qy) in [(cx, cy)] + [(cx + dx, cy + dy) for dx in (-APX, APX) for dy in (-APY, APY)]:
        if keepout(qx, qy):
            log(f"skip {what} at ({cx:.0f}, {cy:.0f}): inside the River Walk keep-out")
            return None
    gz, mn = max(zs), min(zs)
    pz = gz + 18.0
    foot, top = mn - 120.0, pz + 1180.0
    if not clear.is_clear(cx - APX, cx + APX, cy - APY, cy + APY, foot, top, what=what):
        return None
    name = names.pop()
    act = ACTS[built_count % len(ACTS)]
    neon_mk = NEON_MKS[built_count % len(NEON_MKS)]
    neon_rgb = NEON_RGHS[built_count % len(NEON_RGHS)]
    rng = random.Random(OP.seed("pcmx-" + block))
    local = Batch()
    snap = dict(COUNT)
    try:
        pz2 = pad(local, cx, cy, mn, gz)
        build_club(local, cx, cy, pz2, name, act, neon_mk, neon_rgb, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"club FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - APX, cx + APX, cy - APY, cy + APY, foot, top)
    batch.merge(local)
    log(f"built {name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {pz2:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def district_blocks(theme, outskirts_key, label):
    try:
        blocks = DP.theme_blocks(theme)
        log(f"{label}: {len(blocks)} blocks from district_plan.theme_blocks({theme!r})")
        return blocks
    except Exception as e:  # noqa: BLE001
        log(f"skip district_plan for {label} ({e}); falling back to outskirts_plan {outskirts_key!r}")
        return OP.district_blocks(outskirts_key)


def seek_one(batch, clear, label, blocks, used_blocks, tried, built, names):
    """Find one club site in this district. Returns True when one was built. Candidates already
    tried this run are not retried: claims only ever add obstacles, so a rejected spot stays rejected."""
    for block in sorted(blocks, key=OP.seed):
        if block in used_blocks:
            continue
        x0, x1, y0, y1 = OP.block(block)
        bcx, bcy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        for (ox, oy) in CANDIDATE_OFFSETS:
            cx, cy = bcx + ox, bcy + oy
            if (cx - APX < x0 + BLOCK_INSET or cx + APX > x1 - BLOCK_INSET
                    or cy - APY < y0 + BLOCK_INSET or cy + APY > y1 - BLOCK_INSET):
                continue
            key = (block, cx, cy)
            if key in tried:
                continue
            tried.add(key)
            at = try_site(batch, clear, cx, cy, block, label, names, len(built))
            if at is not None:
                used_blocks.add(block)
                built.append((label, block, at[0], at[1]))
                return True
    log(f"{label}: no block had room for a comedy club this run")
    return False


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    load_meshes()               # optional real meshes; a missing one keeps the engine-shape build
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    names = Names()
    log("pass 603: kit meshes where loaded; cabaret chairs at 88 cm from the table centres (were 108); "
        "stage steps against the stage (were 85 cm clear); forecourt paver band at y 1420 (ran through the "
        "benches); pylon island raised onto the drive (1.5 cm)")
    districts = [("music", "music", "Music Row"),
                 ("arts", "west", "Arts District")]
    blocks_by_label = {}
    for theme, key, label in districts:
        try:
            blocks_by_label[label] = district_blocks(theme, key, label)
        except Exception as e:  # noqa: BLE001
            log(f"skip {label}: no blocks ({e})")
            blocks_by_label[label] = []
    built = []                  # (district label, block, cx, cy)
    used_blocks = set()
    tried = set()

    for _theme, _key, label in districts:
        if len(built) >= MAX_CLUBS:
            break
        if blocks_by_label[label]:
            seek_one(batch, clear, label, blocks_by_label[label], used_blocks, tried, built, names)
    while len(built) < MAX_CLUBS:
        progress = False
        for _theme, _key, label in districts:
            if len(built) >= MAX_CLUBS:
                break
            if blocks_by_label[label] and seek_one(batch, clear, label, blocks_by_label[label],
                                                   used_blocks, tried, built, names):
                progress = True
        if not progress:
            break

    batch.flush()
    per = {}
    for label, _b, _x, _y in built:
        per[label] = per.get(label, 0) + 1
    log(f"clubs built: {len(built)}/{MAX_CLUBS} " +
        ("; ".join(f"{label} {per.get(label, 0)}" for _t, _k, label in districts) or "none") +
        (", ".join(f"{b} ({d}) at ({x:.0f}, {y:.0f})" for d, b, x, y in built) or ", none placed"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log(f"spots not clear: {clear.skipped}")
    if not built:
        log("WARNING: no clear site in the Music or Arts districts this run; nothing was built")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception as e:  # noqa: BLE001
    print(f"could not write the log: {e}")
