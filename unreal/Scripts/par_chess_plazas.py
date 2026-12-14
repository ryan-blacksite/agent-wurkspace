"""par_chess_plazas: Chess and games plazas in the old town squares (job 567 of the office swarm).

SWARM.md job row 567, word for word:
"| 567 | `par_chess_plazas` | Chess and games plazas in the old town squares: stone tables with
boards, a giant chess set, shade trees, cafe seating, lamps | `pchx_` | `City/Paradise/ChessPlazas` |
| open |"

Governing text (SWARM.md, "Utopia nights out (550-569, Dec 13): add-only"): Ryan (Dec 13):
"Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!) ... just add
that stuff in everywhere." Same rules as 418-423: additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing usable. Invented names, no people, no real brands, no browns on furniture, never
Ryan's tower, never inside another job's footprint, and keep clear of every earlier paradise and
hangout job's pieces (read their prefixes at run time). 551, 562 and 569 sit on sand only and
never cut a beach from 318-323. 553 joins the apartment pool decks from the amenity jobs and never
moves them. 554 stays on the canal banks and promenades. 555 keeps the boulevard's road and kerbs;
pieces go on pavements and the median only. Every RULES.md pass holds (bug pass, cleanup pass,
photoreal bar, cross-check by another AI family). No final pass.

What it builds (label prefix pchx_, folder City/Paradise/ChessPlazas; existing materials, engine
shapes and the old town's real prop meshes only, no new assets, nothing hidden, nothing removed
except its own prefix):
- Up to three chess and games plazas on old town (`oldtown`, ring 2 south A-D x S7-S8) block
  interiors, trying the blocks nearest the district centre first (that is where r2_oldtown.py puts
  its cobbled squares and clock tower plaza). Each plaza is one clear, flat, dry site about
  52 x 36 m (plus a grass apron, all at least 5 m inside the block line), checked with
  `city_clear.Clearance`, clear of the River Walk keep-out. A district block with no room is
  logged and the next is tried; a plaza that cannot be built is skipped whole, never half.
- Each plaza: a stone paved pad with a kerb ring and a gated south entrance with a lit
  plaza-name sign; a giant chess board (stone plinth, dark frame, 64 alternating squares, a full
  set of giant pieces in a just-started game, captured pieces on a side plinth); three stone
  chess tables with inlaid boards and small pieces mid-game, each with four stone stools; two
  round draughts tables with red/cream squares and discs mid-game; a cafe corner with three
  bistro sets under market umbrellas and a lit menu board with an invented name; a fire-pit
  seating circle with sofas and benches under festoon lights; benches facing the giant board;
  corner shade trees, planter beds with shrubs and flowers, bollard path lights, gate palms.
  Repeated parts are instanced (one ISM actor per part); point lights cast no shadows and are
  capped, the rest of the night glow is emissive. No people, no real brands.

Photoreal pass (job 610, Dec 13, edited in place by a non-Muse worker): same pchx_ prefix, same
City/Paradise/ChessPlazas folder, same placements unless listed here. What changed:
- Real project meshes where the project has one (every path checked under unreal/Content/ on this
  branch and re-checked at run time; the engine-shape build is the fallback when one is missing, so
  a missing asset degrades the look, never stops the run): the OldTown hangout kit's bistro chairs,
  round dining tables, market umbrellas, lounge sofas, fire pit, long/square/olive planters,
  lantern posts and their lit glass, festoon posts, bulbs and holders, name-sign boards and brass,
  and the table dressing (bottle, goblet, plate, candle) - all /Game/City/Hangout/OldTown/SM_Hotx_*.
- Real construction: the plaza paving is a field of 1 m stone flags with a 2 cm joint over a dark
  base, a 1 m border course 1 cm proud and a stone edge strip on the grass apron; the giant board
  gets a two-tier plinth, a mitred frame and brass corner caps; the table boards get an inlaid
  border band; the chess pieces are lathed profiles (many fine rings) instead of a few fat stacked
  cylinders.
- Lit glass and light: the lantern glass is the kit's lit glass; the gate and menu signs are real
  board-and-brass signs with the lettering on the face and a glass cover on the menu; the festoon
  bulbs are the kit's bulb and holder meshes.
- Bugs fixed: the fire-pit stone ring sat inside the fire bowl (two pieces in the same space) and
  is now a ring round it; the draughts board's corner squares overhung the round top (the top
  radius now holds the 8x8 board); the captured-piece plinth ran 30 cm under the giant board's
  plinth; the plaza kerb was coplanar with the pad's side face; the entrance walk butted into the
  gate pylons; the sofa cushion ran through the backrest.

Run in the live editor (PC session only, after the old town district it sits between):
    py "Scripts/par_chess_plazas.py"
Log: par_chess_plazas.txt next to this script. Safe to re-run: it destroys every pchx_
actor first (after every reused asset path has been loaded, so a missing asset stops the
run before anything is destroyed) and then rebuilds the same plazas on the same blocks.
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

P = "pchx_"
FOLDER = "City/Paradise/ChessPlazas"

PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "field": [LX + "M_Lifex_PaverField"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stonewhite": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "wire": [LX + "M_Lifex_Wire"],
    "line": [SG + "M_SGN_ReflWhite", PLZ + "M_PLZ_White"],
    "paver_band": [LX + "M_Lifex_PaverBand"],
    "paver_border": [LX + "M_Lifex_PaverBorder"],
    "paver_inlay": [LX + "M_Lifex_PaverInlay"],
    "chess_light": [PLZ + "M_PLZ_White"],
    "chess_dark": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "draught_red": [LX + "M_Lifex_FlowerRed"],
    "ball_cream": [LX + "M_Lifex_UmbCream"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "trunk": [PLZ + "M_PLZ_Trunk"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Real project meshes for the photoreal pass (job 610), all from the OldTown hangout kit that
# already dresses this district. Every path checked under unreal/Content/ on this branch; each is
# re-checked at run time and the engine-shape build is the fallback when one is missing, so a
# missing kit asset only costs detail, never stops the run. Local frame: +x is the way the piece
# faces, base at z 0 (hang_oldtown's mesh recipe).
OLD = "/Game/City/Hangout/OldTown/"
KIT = {
    "chair_frame": OLD + "SM_Hotx_chair_frame",
    "chair_pad": OLD + "SM_Hotx_chair_pad",
    "dining_top": OLD + "SM_Hotx_dining_top",
    "dining_base": OLD + "SM_Hotx_dining_base",
    "umb_pole": OLD + "SM_Hotx_umb_pole",
    "umb_canopy_cream": OLD + "SM_Hotx_umb_canopy_cream",
    "umb_canopy_red": OLD + "SM_Hotx_umb_canopy_red",
    "sofa_body": OLD + "SM_Hotx_sofa_body",
    "sofa_cush": OLD + "SM_Hotx_sofa_cush",
    "sofa_pillow": OLD + "SM_Hotx_sofa_pillow",
    "sofa_legs": OLD + "SM_Hotx_sofa_legs",
    "firepit_stone": OLD + "SM_Hotx_firepit_stone",
    "firepit_ash": OLD + "SM_Hotx_firepit_ash",
    "firepit_coals": OLD + "SM_Hotx_firepit_coals",
    "firepit_logs": OLD + "SM_Hotx_firepit_logs",
    "firepit_grate": OLD + "SM_Hotx_firepit_grate",
    "planter_long_stone": OLD + "SM_Hotx_planter_long_stone",
    "planter_long_soil": OLD + "SM_Hotx_planter_long_soil",
    "planter_long_shrub": OLD + "SM_Hotx_planter_long_shrub",
    "olive_planter_stone": OLD + "SM_Hotx_olive_planter_stone",
    "olive_planter_soil": OLD + "SM_Hotx_olive_planter_soil",
    "olive_trunk": OLD + "SM_Hotx_olive_trunk",
    "olive_crown_a": OLD + "SM_Hotx_olive_crown_a",
    "olive_crown_b": OLD + "SM_Hotx_olive_crown_b",
    "lantern_post": OLD + "SM_Hotx_lantern_post",
    "lantern_glass": OLD + "SM_Hotx_lantern_glass",
    "festoon_post": OLD + "SM_Hotx_festoon_post",
    "finial_bulb": OLD + "SM_Hotx_finial_bulb",
    "bulb": OLD + "SM_Hotx_bulb",
    "bulb_holder": OLD + "SM_Hotx_bulb_holder",
    "signpost_dark": OLD + "SM_Hotx_signpost_dark",
    "sign400_board": OLD + "SM_Hotx_sign400_board",
    "sign400_brass": OLD + "SM_Hotx_sign400_brass",
    "sign560_board": OLD + "SM_Hotx_sign560_board",
    "sign560_brass": OLD + "SM_Hotx_sign560_brass",
    "candle": OLD + "SM_Hotx_candle",
    "candle_dish": OLD + "SM_Hotx_candle_dish",
    "bottle": OLD + "SM_Hotx_bottle",
    "goblet": OLD + "SM_Hotx_goblet",
    "plate": OLD + "SM_Hotx_plate",
}
KM = {}   # the KIT meshes that loaded (a missing one falls back, logged)

PLAZA_NAMES = ["GAMBIT SQUARE", "KINGS ROW PLAZA", "CHECKMATE COURT"]
CAFE_NAMES = ["THE GAMBIT CAFE", "ROOK & PAWN", "EN PASSANT"]
SITE_W, SITE_D = 5200.0, 3600.0   # one plaza's pad, 52 x 36 m
FLAT_TOL = 250.0                   # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_PLAZAS = 3
MAX_LIGHTS = 18

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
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
    """Existing materials and meshes only. A key with nothing loadable stops the run before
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
    for key, path in MESHES.items():
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError(f"required mesh missing: {key} {path}")
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing materials and {len(MESHES)} existing meshes loaded, none created")


def load_kit():
    """The real prop meshes for the pass. A missing one is logged and its engine-shape fallback used."""
    for key, path in KIT.items():
        if eal.does_asset_exist(path):
            sm = unreal.load_asset(path)
            if sm is not None:
                KM[key] = sm
                continue
        log(f"kit mesh {key} missing at {path}: its engine-shape fallback is used")
    log(f"kit meshes: {len(KM)}/{len(KIT)} real meshes loaded")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent).
    mesh is a content path or an already-loaded mesh object; mat None keeps the mesh's own materials."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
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
    for _m in comp.get_materials():
        if _m is not None:
            try:
                base = _m.get_base_material()
            except Exception:  # noqa: BLE001
                continue
            if base is not None and base.get_path_name() not in _flagged:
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


NO_SHADOW = ("glow", "bulb", "glass", "line", "bloom", "flower", "ball_", "field", "paver",
             "grass", "soil", "wire", "_sq")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A plaza builds into its own Batch, merged only
    when the whole plaza succeeds.

    NOTE: box/cyl/ell take centre positions and full sizes (engine-centred 100 cm shapes),
    while Frame.box/boxc take bottom/top heights then width/depth. They must not be mixed up:
    passing z0/z1 to Batch.box silently drops the piece (negative size guard).
    """

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, x, y, z, yaw, scale):
        self._put(label, MESHES[key], None,
                  xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

    def kmesh(self, label, key, x, y, z, yaw=0.0, scale=1.0):
        """One instance of a real project mesh; False (nothing placed) when the kit asset didn't load."""
        if key not in KM:
            return False
        self._put(label, KM[key], None, xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))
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
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][2] or "",
                                                                         kv[0][1] if isinstance(kv[0][1], str)
                                                                         else kv[0][1].get_name())):
            shadow = not (any(w in (mk or "") for w in NO_SHADOW)
                          or any(w in label for w in NO_SHADOW))
            mname = mesh.rsplit('/', 1)[-1] if isinstance(mesh, str) else mesh.get_name()
            ism_actor(f"{label}_{mk or 'mesh'}_{mname}", mesh, M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_text_mat = [None, False]   # (asset, tried): loaded once, then reused for every sign


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, 90 faces +y)."""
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
    if not _text_mat[1]:
        _text_mat[1] = True
        if eal.does_asset_exist(TEXT_MAT):
            _text_mat[0] = unreal.load_asset(TEXT_MAT)
    if _text_mat[0] is not None:
        try:
            c.set_editor_property("text_material", _text_mat[0])
        except Exception:  # noqa: BLE001
            pass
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
    """A local frame: lx forward (+x at yaw 0), ly left (+y at yaw 0), z up from oz.
    box() takes bottom/top heights above the frame; boxc() takes a centre height."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0,
                   self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def mesh(self, label, key, lx, ly, z, yaw, scale):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale)

    def kmesh(self, label, key, lx, ly, z=0.0, yaw=0.0, scale=1.0):
        x, y = self.world(lx, ly)
        return self.b.kmesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale)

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
    """True when x, y is inside the River Walk keep-out (never build there). A failed check is
    an error, not a silent 'clear': the plaza is skipped rather than built blind."""
    if RWK is None:
        raise RuntimeError("rw_keepout.py did not import: cannot check the River Walk keep-out")
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception as e:  # noqa: BLE001
        log(f"River Walk keep-out check failed at ({x:.0f}, {y:.0f}): {e}")
        return True


def kit_has(*keys):
    """True when every real mesh key loaded (so a multi-mesh piece is never half placed)."""
    return all(k in KM for k in keys)


# ------------------------------------------------------------------ small parts
def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollard lights")


def lamp_post(f, lx, ly, z0):
    """A tall lantern post. The OldTown kit's turned post and lit glass when loaded, else the
    engine-shape square lantern (stone foot, black post, brass collar, glowing lantern)."""
    if kit_has("lantern_post", "lantern_glass"):
        f.kmesh("lantern_post", "lantern_post", lx, ly, z0)
        f.kmesh("lantern_glass", "lantern_glass", lx, ly, z0)
        bump("lamp posts")
        return
    f.box("lamp_foot", "stone", lx, ly, z0 - 2.0, z0 + 30.0, 46.0, 46.0)
    f.box("lamp_post", "black", lx, ly, z0 + 30.0, z0 + 400.0, 12.0, 12.0)
    f.box("lamp_collar", "brass", lx, ly, z0 + 396.0, z0 + 404.0, 20.0, 20.0)
    f.box("lamp_glass", "bulb_warm", lx, ly, z0 + 404.0, z0 + 448.0, 26.0, 26.0)
    f.box("lamp_cap", "black", lx, ly, z0 + 448.0, z0 + 462.0, 36.0, 36.0)
    f.cyl("lamp_finial", "brass", lx, ly, z0 + 462.0, z0 + 476.0, 3.0)
    bump("lamp posts")


def leaf_tree(f, rng, lx, ly, z0, scale=None):
    """A shade tree in a round stone grate: trunk, limbs and a crown of leaf clusters. The OldTown
    kit's olive tree in its stone planter when loaded (real trunk and crown meshes), else the
    engine-shape tree."""
    if kit_has("olive_planter_stone", "olive_planter_soil", "olive_trunk",
               "olive_crown_a", "olive_crown_b"):
        s = min(1.1, (scale or rng.uniform(0.95, 1.1)) * rng.uniform(0.94, 1.04))
        crown = "olive_crown_a" if rng.random() < 0.5 else "olive_crown_b"
        f.kmesh("olive_planter_stone", "olive_planter_stone", lx, ly, z0)
        f.kmesh("olive_planter_soil", "olive_planter_soil", lx, ly, z0)
        f.kmesh("olive_trunk", "olive_trunk", lx, ly, z0, yaw=rng.uniform(0.0, 360.0), scale=s)
        f.kmesh("olive_crown", crown, lx, ly, z0, yaw=rng.uniform(0.0, 360.0), scale=s)
        bump("trees")
        return
    s = scale or rng.uniform(0.9, 1.25)
    f.cyl("tree_grate", "darkmetal", lx, ly, z0, z0 + 8.0, 78.0)
    f.cyl("tree_soil", "soil", lx, ly, z0 + 8.0, z0 + 12.0, 66.0)
    f.cyl("tree_trunk", "trunk", lx, ly, z0 + 12.0, z0 + 190.0 * s, 11.0 * s)
    for a in (30.0, 150.0, 270.0):
        bx, by = rel(lx, ly, a, 55.0 * s, 0.0)
        f.b.box("tree_limb", "trunk", f.ox + bx, f.oy + by,
                f.oz + z0 + 150.0 * s, 7.0 * s, 7.0 * s, 90.0 * s, yaw=a, pitch=28.0)
    for k in range(6):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(30.0, 95.0) * s
        cx, cy = rel(lx, ly, a, rr, rng.uniform(-30.0, 30.0))
        mk = "leaf" if k % 2 == 0 else "leaf2"
        f.b.ell("tree_crown", mk, f.ox + cx, f.oy + cy,
                f.oz + z0 + rng.uniform(210.0, 300.0) * s,
                rng.uniform(55.0, 85.0) * s, rng.uniform(50.0, 75.0) * s,
                rng.uniform(45.0, 65.0) * s, yaw=rng.uniform(0.0, 180.0))
    bump("trees")


def palm_at(f, rng, lx, ly, z0, scale=None):
    """A palm in a low round stone planter ring, with a shrub at its foot."""
    s = scale or rng.uniform(0.95, 1.25)
    f.cyl("palm_ring", "planter", lx, ly, z0, z0 + 16.0, 78.0)
    f.cyl("palm_soil", "soil", lx, ly, z0 + 16.0, z0 + 20.0, 66.0)
    f.mesh("palm", "palm", lx, ly, z0 + 18.0, rng.uniform(0.0, 360.0), s)
    f.mesh("shrub", "shrub", lx + 105.0, ly + 40.0, z0, rng.uniform(0.0, 360.0),
           rng.uniform(0.55, 0.75))
    bump("palms")


def shrub_at(f, rng, lx, ly, z0, scale=0.8):
    f.mesh("shrub", "shrub", lx, ly, z0, rng.uniform(0.0, 360.0), scale * rng.uniform(0.9, 1.15))
    bump("shrubs")


def flower_dot(f, rng, lx, ly, z0):
    mk = rng.choice(("bloom", "flower_white", "flower_red", "flower_gold"))
    f.ell("flower", mk, lx, ly, z0 + 7.0, 9.0, 9.0, 7.0)
    bump("flower dots")


def planter_bed(f, rng, lx, ly, z0, sx, sy):
    """A low stone planter with soil, shrubs and flower dots (no two surfaces coplanar).
    Shrubs run along the longer side. The OldTown kit's long planter meshes when loaded (one per
    2.5 m of run, turned to the bed's long axis), else the engine-shape bed."""
    if kit_has("planter_long_stone", "planter_long_soil", "planter_long_shrub") \
            and max(sx, sy) >= 252.0:
        if sx >= sy:
            n = max(1, int(sx // 252.0))
            for i in range(n):
                px = lx - sx / 2.0 + (i + 0.5) * (sx / n)
                f.kmesh("planter_long_stone", "planter_long_stone", px, ly, z0, yaw=90.0)
                f.kmesh("planter_long_soil", "planter_long_soil", px, ly, z0, yaw=90.0)
                f.kmesh("planter_long_shrub", "planter_long_shrub", px, ly, z0, yaw=90.0)
        else:
            n = max(1, int(sy // 252.0))
            for i in range(n):
                py = ly - sy / 2.0 + (i + 0.5) * (sy / n)
                f.kmesh("planter_long_stone", "planter_long_stone", lx, py, z0)
                f.kmesh("planter_long_soil", "planter_long_soil", lx, py, z0)
                f.kmesh("planter_long_shrub", "planter_long_shrub", lx, py, z0)
        bump("planter beds")
        return
    f.box("plant_wall", "planter", lx, ly, z0, z0 + 42.0, sx, sy)
    f.box("plant_soil", "soil", lx, ly, z0 + 42.0, z0 + 48.0, sx - 24.0, sy - 24.0)
    if sx >= sy:
        n = max(1, int(sx / 220.0))
        for i in range(n):
            px = lx - sx / 2.0 + (i + 0.5) * (sx / n)
            shrub_at(f, rng, px, ly, z0 + 48.0, scale=rng.uniform(0.7, 0.95))
            if (i + int(abs(ly))) % 2 == 0:
                flower_dot(f, rng, px + 70.0, ly + 20.0, z0 + 48.0)
    else:
        n = max(1, int(sy / 220.0))
        for i in range(n):
            py = ly - sy / 2.0 + (i + 0.5) * (sy / n)
            shrub_at(f, rng, lx, py, z0 + 48.0, scale=rng.uniform(0.7, 0.95))
            if (i + int(abs(lx))) % 2 == 0:
                flower_dot(f, rng, lx + 20.0, py + 70.0, z0 + 48.0)
    bump("planter beds")


def bench(f, lx, ly, z0, yaw=0.0):
    """A stone bench: pale slats on steel end frames with stone feet, a raked backrest on the
    -ly side, so it faces local +ly of its own frame."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-30.0, -10.0, 10.0, 30.0):
        bf.box("bench_seat", "concrete", 0.0, sy, 44.0, 49.0, 220.0, 18.0)
    for z0b, z1b in ((68.0, 76.0), (92.0, 100.0)):
        bf.box("bench_back", "concrete", -3.0, -38.0, z0b, z1b, 220.0, 6.0)
    for z0b, z1b in ((52.0, 60.0), (76.0, 84.0), (100.0, 108.0)):
        bf.box("bench_back", "concrete", 3.0, -40.0, z0b, z1b, 220.0, 6.0)
    for sx in (-98.0, 98.0):
        bf.box("bench_leg", "darkmetal", sx, 0.0, -2.0, 44.0, 8.0, 62.0)
        bf.box("bench_foot", "stone", sx, 0.0, -4.0, -1.0, 22.0, 78.0)
        bf.box("bench_backpost", "darkmetal", sx, -38.0, 44.0, 108.0, 6.0, 6.0)
        bf.box("bench_arm", "darkmetal", sx + (1.0 if sx > 0 else -1.0), -6.0, 62.0, 66.0, 6.0, 72.0)
    bump("benches")


def sofa(f, lx, ly, z0, yaw):
    """A low lounge sofa. The OldTown kit's sofa (real body, cushions, pillows and legs) when
    loaded, else concrete base with pale cushions and navy/cream pillows (no browns)."""
    if kit_has("sofa_body", "sofa_cush", "sofa_pillow", "sofa_legs"):
        sf = f.sub(lx, ly, yaw + 90.0, z0)   # the kit sofa faces +x; this one faces local +ly
        sf.kmesh("sofa_body", "sofa_body", 0.0, 0.0)
        sf.kmesh("sofa_cush", "sofa_cush", 0.0, 0.0)
        sf.kmesh("sofa_pillow", "sofa_pillow", 0.0, 0.0)
        sf.kmesh("sofa_legs", "sofa_legs", 0.0, 0.0)
        bump("sofas")
        return
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "concrete", 0.0, 0.0, 0.0, 45.0, 220.0, 84.0)
    sf.box("sofa_back", "concrete", 0.0, -36.0, 45.0, 105.0, 220.0, 18.0)
    sf.box("sofa_cushion", "fabric_cream", 0.0, 4.0, 45.0, 63.0, 200.0, 64.0)
    sf.box("sofa_pillow", "fabric_navy", -52.0, -5.0, 63.0, 88.0, 84.0, 26.0)
    sf.box("sofa_pillow_b", "fabric_cream", 52.0, -5.0, 63.0, 88.0, 84.0, 26.0)
    bump("sofas")


def chair(f, lx, ly, z0, yaw):
    """A dining chair facing local +x of its own frame. The OldTown kit's bistro chair when loaded."""
    cf = f.sub(lx, ly, yaw, z0)
    if kit_has("chair_frame", "chair_pad"):
        cf.kmesh("chair_frame", "chair_frame", 0.0, 0.0)
        cf.kmesh("chair_pad", "chair_pad", 0.0, 0.0)
        bump("chairs")
        return
    cf.box("chair_seat", "fabric_cream", 0.0, 0.0, 45.0, 50.0, 46.0, 44.0)
    cf.box("chair_back", "fabric_cream", -21.0, 0.0, 50.0, 92.0, 5.0, 44.0)
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            cf.cyl("chair_leg", "darkmetal", sx, sy, -2.0, 45.0, 2.2)
    bump("chairs")


def firepit(f, lx, ly, z0, light_it=True):
    """A stone fire pit with glowing coals. The OldTown kit's ring, ash, coals, logs and grate when
    loaded, else an engine-shape ring round a bowl (the ring sits outside the bowl, never inside it)."""
    if kit_has("firepit_stone", "firepit_ash", "firepit_coals", "firepit_logs", "firepit_grate"):
        for k in ("firepit_stone", "firepit_ash", "firepit_coals", "firepit_logs", "firepit_grate"):
            f.kmesh(k, k, lx, ly, z0)
        bump("fire pits")
        if light_it:
            f.light("fire_light", lx, ly, z0 + 95.0, 130.0, 520.0, (255, 170, 100))
        return
    for k in range(10):
        a = 360.0 * k / 10.0
        cx, cy = rel(lx, ly, a, 150.0, 0.0)
        f.boxc("fire_stone", "stone", cx, cy, z0 + 17.0, 56.0, 88.0, 32.0 + (k % 3) * 2.0,
               yaw=a)
    f.cyl("fire_bowl", "black", lx, ly, z0, z0 + 26.0, 110.0)
    f.cyl("fire_coal", "black", lx, ly, z0 + 26.0, z0 + 32.0, 96.0)
    f.box("fire_flame", "bulb_amber", lx, ly, z0 + 32.0, z0 + 72.0, 24.0, 24.0)
    f.boxc("fire_flame_hi", "bulb_warm", lx, ly, z0 + 84.0, 14.0, 14.0, 26.0)
    bump("fire pits")
    if light_it:
        f.light("fire_light", lx, ly, z0 + 95.0, 130.0, 520.0, (255, 170, 100))


def festoon_post(f, lx, ly):
    """A festoon pole with a glowing finial. Returns the wire attach height above the pad."""
    if "festoon_post" in KM:
        f.kmesh("fest_post", "festoon_post", lx, ly)
        if "finial_bulb" in KM:
            f.kmesh("fest_finial", "finial_bulb", lx, ly, 414.0)
        bump("festoon posts")
        return 405.0
    f.cyl("fest_post", "black", lx, ly, -2.0, 340.0, 3.5)
    f.cyl("fest_cap", "brass", lx, ly, 336.0, 342.0, 5.0)
    bump("festoon posts")
    return 332.0


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=90.0):
    """A sagging wire with warm bulbs between two points (above head height). The OldTown kit's
    bulb and holder meshes when loaded, else small engine-shape bulbs."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    for i, p in enumerate(pts[1:-1]):
        if kit_has("bulb_holder", "bulb"):
            b.kmesh("fest_holder", "bulb_holder", p[0], p[1], p[2], yaw=yaw)
            b.kmesh("fest_bulb", "bulb", p[0], p[1], p[2] - 2.0, yaw=yaw)
        else:
            b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
            b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0,
                  3.6, 3.6, 5.0)
    bump("festoon spans")


# ------------------------------------------------------------------ giant chess
BACK_RANK = ("rook", "knight", "bishop", "queen", "king", "bishop", "knight", "rook")


def lathe(f, label, mk, lx, ly, z0, profile, step=3.0):
    """A turned solid from a profile [(z, radius), ...] bottom to top: stacked engine cylinders
    every few cm, so the silhouette reads as a smooth lathe instead of a few fat drums."""
    rings = []
    for (za, ra), (zb, rb) in zip(profile, profile[1:]):
        n = max(1, int(math.ceil((zb - za) / step)))
        for i in range(n):
            t = i / n
            rings.append((za + (zb - za) * t, ra + (rb - ra) * t))
    rings.append(profile[-1])
    for (za, ra), (zb, rb) in zip(rings, rings[1:]):
        r = (ra + rb) / 2.0
        if zb - za >= 0.2 and r >= 0.3:
            f.cyl(label, mk, lx, ly, z0 + za, z0 + zb, r)


PIECE_BASE = [(0.0, 40.0), (4.0, 42.0), (9.0, 40.0), (13.0, 34.0), (17.0, 30.0)]


def chess_piece(f, lx, ly, z0, kind, dark, yaw=0.0):
    """One giant chess piece on its square: a lathed Staunton silhouette (many fine rings) with
    a contrasting trim ring and a kind-specific head. Dark pieces are black with steel trim,
    light the reverse."""
    cf = f.sub(lx, ly, yaw, z0)
    mk = "chess_dark" if dark else "chess_light"
    trim = "steel" if dark else "darkmetal"
    if kind == "pawn":
        prof = PIECE_BASE + [(24.0, 22.0), (34.0, 16.0), (44.0, 14.0), (52.0, 15.0),
                             (56.0, 21.0), (60.0, 19.0), (64.0, 13.0), (68.0, 10.0)]
    elif kind == "rook":
        prof = PIECE_BASE + [(26.0, 26.0), (40.0, 22.0), (56.0, 19.0), (66.0, 18.0),
                             (72.0, 24.0), (78.0, 26.0), (92.0, 28.0), (96.0, 24.0)]
    elif kind == "knight":
        prof = PIECE_BASE + [(24.0, 24.0), (36.0, 22.0), (48.0, 20.0)]
    elif kind == "bishop":
        prof = PIECE_BASE + [(26.0, 20.0), (40.0, 15.0), (56.0, 13.0), (64.0, 20.0),
                             (70.0, 17.0), (76.0, 12.0), (82.0, 14.0)]
    elif kind == "queen":
        prof = PIECE_BASE + [(28.0, 22.0), (46.0, 17.0), (62.0, 15.0), (74.0, 18.0),
                             (80.0, 26.0), (88.0, 28.0), (100.0, 30.0), (106.0, 26.0)]
    else:   # king
        prof = PIECE_BASE + [(28.0, 22.0), (50.0, 17.0), (68.0, 15.0), (80.0, 18.0),
                             (86.0, 26.0), (94.0, 28.0), (106.0, 30.0), (112.0, 26.0)]
    lathe(cf, "piece_body", mk, 0.0, 0.0, 0.0, prof)
    cf.cyl("piece_trim", trim, 0.0, 0.0, 13.0, 16.0, 35.0)
    if kind == "pawn":
        cf.ell("piece_head", mk, 0.0, 0.0, 80.0, 20.0, 20.0, 21.0)
    elif kind == "rook":
        cf.cyl("piece_crown", mk, 0.0, 0.0, 92.0, 98.0, 28.0)
        for k in range(8):
            cx, cy = rel(0.0, 0.0, k * 45.0, 24.0, 0.0)
            cf.box("piece_crenel", mk, cx, cy, 98.0, 110.0, 10.0, 10.0, yaw=k * 45.0)
    elif kind == "knight":
        cf.ell("piece_chest", mk, 0.0, 0.0, 52.0, 20.0, 18.0, 18.0)
        cf.ell("piece_neck", mk, 0.0, 0.0, 76.0, 18.0, 15.0, 30.0, pitch=-14.0)
        cf.ell("piece_head", mk, 22.0, 0.0, 100.0, 32.0, 15.0, 18.0, pitch=18.0)
        cf.ell("piece_muzzle", mk, 48.0, 0.0, 90.0, 15.0, 12.0, 13.0, pitch=18.0)
        for sy in (-7.0, 7.0):
            cf.boxc("piece_ear", mk, -6.0, sy, 114.0, 9.0, 5.0, 16.0, pitch=-16.0)
        for mz in (56.0, 74.0, 92.0):
            cf.ell("piece_mane", trim, -17.0, 0.0, mz, 9.0, 8.0, 13.0, pitch=-14.0)
    elif kind == "bishop":
        cf.ell("piece_mitre", mk, 0.0, 0.0, 102.0, 24.0, 24.0, 30.0)
        cf.boxc("piece_slash", "chess_light" if dark else "chess_dark", 20.0, 0.0, 106.0,
                6.0, 30.0, 11.0, pitch=35.0, roll=35.0)
        cf.ell("piece_tip", trim, 0.0, 0.0, 136.0, 8.0, 8.0, 8.0)
    elif kind == "queen":
        cf.cyl("piece_crown", mk, 0.0, 0.0, 104.0, 116.0, 30.0)
        for k in range(8):
            cx, cy = rel(0.0, 0.0, k * 45.0, 27.0, 0.0)
            cf.ell("piece_point", trim, cx, cy, 120.0, 7.0, 7.0, 9.0)
        cf.ell("piece_orb", mk, 0.0, 0.0, 126.0, 12.0, 12.0, 12.0)
    else:   # king
        cf.cyl("piece_crown", mk, 0.0, 0.0, 110.0, 124.0, 30.0)
        cf.box("piece_cross_v", trim, 0.0, 0.0, 124.0, 152.0, 10.0, 10.0)
        cf.box("piece_cross_h", trim, 0.0, 0.0, 136.0, 146.0, 32.0, 9.0)
    bump("chess pieces")


def giant_chess(f, lx, ly):
    """A giant chess board: two-tier stone plinth, dark mitred frame with brass corner caps and
    coordinate marks, 64 alternating squares with grout gaps, a full starting set with two centre
    pawns advanced, and three captured pieces waiting on a plinth east of the board."""
    cf = f.sub(lx, ly, 0.0)
    SQ = 150.0
    cf.box("chess_plinth_lo", "stone", 0.0, 0.0, 0.0, 10.0, 1640.0, 1640.0)
    cf.box("chess_plinth_hi", "stone", 0.0, 0.0, 10.0, 14.0, 1560.0, 1560.0)
    cf.box("chess_frame_n", "darkmetal", 0.0, 660.0, 14.0, 20.0, 1440.0, 120.0)
    cf.box("chess_frame_s", "darkmetal", 0.0, -660.0, 14.0, 20.0, 1440.0, 120.0)
    cf.box("chess_frame_e", "darkmetal", 660.0, 0.0, 14.0, 20.0, 120.0, 1200.0)
    cf.box("chess_frame_w", "darkmetal", -660.0, 0.0, 14.0, 20.0, 120.0, 1200.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cf.box("chess_corner", "brass", sx * 660.0, sy * 660.0, 20.0, 26.0, 84.0, 84.0)
    for i in range(8):
        cf.box("chess_coord", "brass", (i - 3.5) * SQ, 660.0, 20.0, 20.5, 20.0, 20.0)
        cf.box("chess_coord", "brass", (i - 3.5) * SQ, -660.0, 20.0, 20.5, 20.0, 20.0)
        cf.box("chess_coord", "brass", 660.0, (i - 3.5) * SQ, 20.0, 20.5, 20.0, 20.0)
        cf.box("chess_coord", "brass", -660.0, (i - 3.5) * SQ, 20.0, 20.5, 20.0, 20.0)
    for i in range(8):
        for j in range(8):
            mk = "chess_light" if (i + j) % 2 == 0 else "chess_dark"
            cf.box("chess_sq", mk, (i - 3.5) * SQ, (j - 3.5) * SQ, 14.0, 15.4, SQ - 2.0, SQ - 2.0)
    top = 15.4
    for i, kind in enumerate(BACK_RANK):
        x = (i - 3.5) * SQ
        chess_piece(cf, x, -3.5 * SQ, top, kind, dark=False, yaw=90.0)
        chess_piece(cf, x, 3.5 * SQ, top, kind, dark=True, yaw=270.0)
    for i in range(8):
        x = (i - 3.5) * SQ
        if i != 4:      # white king pawn already advanced to its e3 square
            chess_piece(cf, x, -2.5 * SQ, top, "pawn", dark=False)
        if i != 3:      # black queen pawn already advanced to its d4 square
            chess_piece(cf, x, 2.5 * SQ, top, "pawn", dark=True)
    chess_piece(cf, 0.5 * SQ, -1.5 * SQ, top, "pawn", dark=False)
    chess_piece(cf, -0.5 * SQ, 1.5 * SQ, top, "pawn", dark=True)
    # captured pieces on their own plinth, east of the board (clear of the board plinth)
    cf.box("chess_cap_plinth", "stone", 1090.0, -500.0, 0.0, 10.0, 520.0, 150.0)
    chess_piece(cf, 940.0, -500.0, 10.0, "pawn", dark=True)
    chess_piece(cf, 1090.0, -500.0, 10.0, "pawn", dark=False)
    chess_piece(cf, 1240.0, -500.0, 10.0, "bishop", dark=True, yaw=180.0)
    bump("giant chess boards")


# ------------------------------------------------------------------ table games
def small_piece(f, lx, ly, z0, kind, dark):
    """A small Staunton-style table piece, about 28 cm tall: chunky turned shapes with a
    contrasting collar. Dark pieces are black, light pieces cream."""
    sf = f.sub(lx, ly, 0.0, z0)
    mk = "chess_dark" if dark else "chess_light"
    trim = "brass" if dark else "darkmetal"
    sf.cyl("tpiece_base", mk, 0.0, 0.0, 0.0, 2.5, 9.0)
    sf.cyl("tpiece_collar", trim, 0.0, 0.0, 2.5, 5.0, 10.0)
    if kind == "pawn":
        sf.cyl("tpiece_stem", mk, 0.0, 0.0, 5.0, 15.0, 4.5)
        sf.ell("tpiece_head", mk, 0.0, 0.0, 19.0, 6.5, 6.5, 6.5)
    elif kind == "rook":
        sf.cyl("tpiece_shaft", mk, 0.0, 0.0, 5.0, 19.0, 6.5)
        sf.cyl("tpiece_top", mk, 0.0, 0.0, 19.0, 24.0, 8.5)
        for sx, sy in ((6.0, 0.0), (-6.0, 0.0), (0.0, 6.0), (0.0, -6.0)):
            sf.box("tpiece_crenel", mk, sx, sy, 24.0, 28.0, 5.0, 5.0)
    elif kind == "knight":
        sf.cyl("tpiece_chest", mk, 0.0, 0.0, 5.0, 14.0, 6.0)
        sf.ell("tpiece_neck", mk, 0.0, 0.0, 18.0, 5.5, 4.5, 10.0, pitch=-14.0)
        sf.ell("tpiece_head", mk, 6.0, 0.0, 24.0, 9.0, 4.5, 5.5, pitch=18.0)
    elif kind == "bishop":
        sf.cyl("tpiece_stem", mk, 0.0, 0.0, 5.0, 16.0, 5.0)
        sf.ell("tpiece_mitre", mk, 0.0, 0.0, 22.0, 7.0, 7.0, 8.5)
        sf.ell("tpiece_tip", trim, 0.0, 0.0, 31.0, 2.5, 2.5, 2.5)
    elif kind == "queen":
        sf.cyl("tpiece_stem", mk, 0.0, 0.0, 5.0, 20.0, 5.5)
        sf.cyl("tpiece_crown", mk, 0.0, 0.0, 20.0, 26.0, 8.5)
        sf.ell("tpiece_orb", trim, 0.0, 0.0, 28.0, 3.5, 3.5, 3.5)
    elif kind == "king":
        sf.cyl("tpiece_stem", mk, 0.0, 0.0, 5.0, 21.0, 6.0)
        sf.cyl("tpiece_crown", mk, 0.0, 0.0, 21.0, 27.0, 9.0)
        sf.box("tpiece_cross_v", trim, 0.0, 0.0, 27.0, 33.0, 2.5, 2.5)
        sf.box("tpiece_cross_h", trim, 0.0, 0.0, 29.5, 31.5, 8.0, 2.5)
    bump("table pieces")


def chess_table(f, lx, ly, opening, rng):
    """A stone chess table: turned pedestal, a square top with a dark edge band and an inlaid
    8x8 board, four round stone stools with navy cushions, and small pieces mid-game."""
    tf = f.sub(lx, ly, 0.0)
    tf.box("ctable_foot", "stone", 0.0, 0.0, 0.0, 8.0, 150.0, 150.0)
    lathe(tf, "ctable_ped", "stone", 0.0, 0.0, 8.0,
          [(0.0, 34.0), (6.0, 30.0), (20.0, 22.0), (40.0, 18.0), (56.0, 20.0),
           (64.0, 26.0), (68.0, 24.0)])
    tf.box("ctable_top", "stone", 0.0, 0.0, 68.0, 80.0, 260.0, 260.0)
    tf.box("ctable_edge_n", "darkmetal", 0.0, 131.0, 68.0, 82.5, 272.0, 10.0)
    tf.box("ctable_edge_s", "darkmetal", 0.0, -131.0, 68.0, 82.5, 272.0, 10.0)
    tf.box("ctable_edge_w", "darkmetal", -131.0, 0.0, 68.0, 82.5, 10.0, 252.0)
    tf.box("ctable_edge_e", "darkmetal", 131.0, 0.0, 68.0, 82.5, 10.0, 252.0)
    tf.box("ctable_board", "black", 0.0, 0.0, 80.0, 81.0, 220.0, 220.0)
    SQ = 26.0
    for i in range(8):
        for j in range(8):
            mk = "chess_light" if (i + j) % 2 == 0 else "chess_dark"
            tf.box("ctable_sq", mk, (i - 3.5) * SQ, (j - 3.5) * SQ, 81.0, 82.0, SQ - 1.0, SQ - 1.0)
    top = 82.0
    for (i, j, kind, dark) in opening:
        small_piece(tf, (i - 3.5) * SQ, (j - 3.5) * SQ, top, kind, dark)
    for k in range(4):
        a = k * 90.0 + 45.0
        sx, sy = rel(0.0, 0.0, a, 210.0, 0.0)
        tf.cyl("ctable_stool", "concrete", sx, sy, 0.0, 44.0, 26.0)
        tf.cyl("ctable_stool_top", "stone", sx, sy, 44.0, 48.0, 30.0)
        tf.cyl("ctable_stool_ring", "darkmetal", sx, sy, 44.0, 45.5, 31.0)
        tf.cyl("ctable_stool_cushion", "fabric_navy", sx, sy, 48.0, 50.5, 27.0)
    bump("chess tables")


def draughts_table(f, lx, ly, rng):
    """A round stone draughts table: turned pedestal, a round top wide enough for the inlaid 8x8
    board, red and cream discs mid-game, and two stone stools facing each other."""
    tf = f.sub(lx, ly, 0.0)
    tf.box("dtable_foot", "stone", 0.0, 0.0, 0.0, 8.0, 140.0, 140.0)
    lathe(tf, "dtable_ped", "stone", 0.0, 0.0, 8.0,
          [(0.0, 32.0), (6.0, 28.0), (20.0, 20.0), (40.0, 16.0), (56.0, 18.0),
           (64.0, 24.0), (68.0, 22.0)])
    tf.cyl("dtable_top", "stone", 0.0, 0.0, 68.0, 80.0, 145.0)
    tf.cyl("dtable_ring", "darkmetal", 0.0, 0.0, 68.0, 76.0, 147.0)
    tf.box("dtable_board", "black", 0.0, 0.0, 80.0, 81.0, 200.0, 200.0)
    SQ = 22.0
    for i in range(8):
        for j in range(8):
            mk = "draught_red" if (i + j) % 2 == 0 else "ball_cream"
            tf.box("dtable_sq", mk, (i - 3.5) * SQ, (j - 3.5) * SQ, 81.0, 82.0, SQ - 1.0, SQ - 1.0)
    top = 82.0
    spots = [(0, 1), (2, 1), (-2, 2), (1, 3), (-1, 4), (3, 3), (-3, 0), (0, -2),
             (2, -3), (-2, -4), (1, 5), (-1, -5)]
    for k, (i, j) in enumerate(spots):
        tf.cyl("dtable_disc", "draught_red" if k % 2 else "ball_cream",
               (i - 0.5) * SQ * 0.9, (j - 0.5) * SQ * 0.9, top, top + 3.0, 9.0)
    for k in range(3):
        tf.cyl("dtable_stack", "ball_cream", 0.0, -120.0, top + k * 3.0,
               top + (k + 1) * 3.0, 9.0)
    for k in range(2):
        tf.cyl("dtable_stack_b", "draught_red", 0.0, 120.0, top + k * 3.0,
               top + (k + 1) * 3.0, 9.0)
    for a in (90.0, 270.0):
        sx, sy = rel(0.0, 0.0, a, 215.0, 0.0)
        tf.cyl("dtable_stool", "concrete", sx, sy, 0.0, 44.0, 26.0)
        tf.cyl("dtable_stool_top", "stone", sx, sy, 44.0, 48.0, 30.0)
        tf.cyl("dtable_stool_ring", "darkmetal", sx, sy, 44.0, 45.5, 31.0)
        tf.cyl("dtable_stool_cushion", "fabric_navy", sx, sy, 48.0, 50.5, 27.0)
    bump("draughts tables")


def bistro_set(f, rng, lx, ly, z0, fabric, chairs=3):
    """A round cafe table with chairs facing it and a market umbrella. The OldTown kit's real
    table, chairs and umbrella when loaded, with a candle, bottle, goblet and plate on top;
    else the engine-shape set."""
    if kit_has("dining_top", "dining_base"):
        f.kmesh("dining_top", "dining_top", lx, ly, z0)
        f.kmesh("dining_base", "dining_base", lx, ly, z0)
        ztop = z0 + 73.0
        if kit_has("candle", "candle_dish"):
            f.kmesh("cafe_candle_dish", "candle_dish", lx + 16.0, ly + 10.0, ztop)
            f.kmesh("cafe_candle", "candle", lx + 16.0, ly + 10.0, ztop)
        if "bottle" in KM:
            f.kmesh("cafe_bottle", "bottle", lx - 14.0, ly - 16.0, ztop,
                    yaw=rng.uniform(0.0, 360.0))
        if "goblet" in KM:
            f.kmesh("cafe_goblet", "goblet", lx + 12.0, ly - 18.0, ztop)
            f.kmesh("cafe_goblet", "goblet", lx - 4.0, ly + 20.0, ztop)
        if "plate" in KM:
            for a in (90.0, 210.0, 330.0):
                px, py = rel(lx, ly, a, 38.0, 0.0)
                f.kmesh("cafe_plate", "plate", px, py, ztop)
    else:
        f.cyl("cafe_top", "stonewhite", lx, ly, z0 + 72.0, z0 + 76.0, 55.0)
        f.cyl("cafe_stem", "darkmetal", lx, ly, z0, z0 + 72.0, 4.0)
        f.cyl("cafe_foot", "darkmetal", lx, ly, z0 - 1.0, z0 + 2.0, 30.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        chair(f, *rel(lx, ly, a, 95.0, 0.0), z0, a + 180.0)
    canopy = "umb_canopy_red" if fabric == "fabric_navy" else "umb_canopy_cream"
    if "umb_pole" in KM and canopy in KM:
        f.kmesh("umb_pole", "umb_pole", lx, ly, z0)
        f.kmesh("umb_canopy", canopy, lx, ly, z0, yaw=rng.uniform(0.0, 360.0))
    else:
        f.cyl("umb_pole", "darkmetal", lx, ly, z0 + 76.0, z0 + 255.0, 2.5)
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(lx, ly, a, 70.0, 0.0)
            f.boxc("umb_panel", fabric, cx, cy, z0 + 238.0, 150.0, 210.0, 2.0,
                   yaw=a, pitch=-14.0)
        f.cyl("umb_finial", "darkmetal", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


# ------------------------------------------------------------------ one plaza
def build_pad(b, cx, cy, gz, foot, hw, hd):
    """The plaza ground: soil and grass apron with a stone edge strip, a dark base slab, a field
    of 1 m stone flags with 2 cm joints, a 1 m border course 1 cm proud, and a kerb ring outside
    the pad with a south entrance gap (local x 110..890). Built through a Frame so z0/z1 stay
    honest (Batch.box takes centre z, never z0/z1). Returns the field top z."""
    tmp = Batch()
    apron = Frame(tmp, cx, cy, 0.0, 0.0)
    gx, gd = hw + 300.0, hd + 300.0
    apron.box("apron_soil", "soil", 0.0, 0.0, foot, gz + 5.0, 2 * gx, 2 * gd)
    apron.box("apron_grass", "grass", 0.0, 0.0, gz + 5.0, gz + 11.0, 2 * gx, 2 * gd)
    for (lx, ly, sx, sy) in ((0.0, gd - 30.0, 2 * gx, 60.0), (0.0, -gd + 30.0, 2 * gx, 60.0),
                            (-gx + 30.0, 0.0, 60.0, 2 * gd - 120.0),
                            (gx - 30.0, 0.0, 60.0, 2 * gd - 120.0)):
        apron.box("apron_edge", "kerb", lx, ly, gz + 11.0, gz + 13.0, sx, sy)
    apron.box("pad_body", "concrete", 0.0, 0.0, foot, gz + 12.0, 2 * hw, 2 * hd)
    nx, ny = int((2 * hw - 200.0) // 100.0), int((2 * hd - 200.0) // 100.0)
    for i in range(nx):
        for j in range(ny):
            apron.box("pad_flag", "field", -hw + 150.0 + i * 100.0, -hd + 150.0 + j * 100.0,
                      gz + 12.0, gz + 13.5, 98.0, 98.0)
    apron.box("pad_border_n", "paver_border", 0.0, hd - 50.0, gz + 12.0, gz + 14.5, 2 * hw, 100.0)
    apron.box("pad_border_s", "paver_border", 0.0, -hd + 50.0, gz + 12.0, gz + 14.5, 2 * hw, 100.0)
    apron.box("pad_border_w", "paver_border", -hw + 50.0, 0.0, gz + 12.0, gz + 14.5, 100.0,
              2 * hd - 200.0)
    apron.box("pad_border_e", "paver_border", hw - 50.0, 0.0, gz + 12.0, gz + 14.5, 100.0,
              2 * hd - 200.0)
    # kerb ring outside the pad (its inner face is 1 cm off the pad's side, so no face is coplanar)
    kv = gz + 30.0
    for (lx, ly, sx, sy) in ((0.0, hd + 17.0, 2 * hw + 64.0, 32.0),
                            (-hw - 17.0, 0.0, 32.0, 2 * hd),
                            (hw + 17.0, 0.0, 32.0, 2 * hd)):
        apron.box("kerb", "kerb", lx, ly, gz + 11.0, kv, sx, sy)
    apron.box("kerb_s_w", "kerb", (-hw - 32.0 + 110.0) / 2.0, -hd - 17.0, gz + 11.0, kv,
              hw + 142.0, 32.0)
    apron.box("kerb_s_e", "kerb", (hw + 32.0 + 890.0) / 2.0, -hd - 17.0, gz + 11.0, kv,
              hw + 32.0 - 890.0, 32.0)
    b.merge(tmp)
    bump("plaza pads", 1)
    return gz + 13.5


def build_plaza(b, cx, cy, gz, foot, name, cafe_name, rng):
    """The whole plaza on its pad: giant chess, table games, cafe corner, fire circle."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    pz = build_pad(b, cx, cy, gz, foot, hw, hd)
    f = Frame(b, cx, cy, pz, 0.0)

    giant_chess(f, -1400.0, -500.0)
    f.light("chess_light", -1400.0, -500.0, 420.0, 50.0, 1400.0)

    # three stone chess tables along the north side, each mid-game from its own opening
    openings = [
        [(4, 1, "pawn", False), (4, 6, "pawn", True), (3, 0, "queen", False),
         (5, 7, "king", True), (2, 2, "knight", False), (6, 5, "bishop", True)],
        [(3, 1, "pawn", False), (3, 6, "pawn", True), (4, 0, "king", False),
         (4, 7, "queen", True), (1, 2, "bishop", False), (6, 6, "rook", True)],
        [(5, 1, "pawn", False), (2, 6, "pawn", True), (6, 0, "rook", False),
         (1, 7, "knight", True), (3, 3, "queen", False), (4, 4, "pawn", True)],
    ]
    for tx, opening in zip((-1700.0, -500.0, 700.0), openings):
        chess_table(f, tx, 1150.0, opening, rng)

    draughts_table(f, 1100.0, -900.0, rng)
    draughts_table(f, 1900.0, -900.0, rng)

    # cafe corner on the east side: three bistro sets under umbrellas, menu board
    bistro_set(f, rng, 1800.0, 1100.0, 0.0, "fabric_cream")
    bistro_set(f, rng, 1800.0, 300.0, 0.0, "fabric_navy")
    bistro_set(f, rng, 1800.0, -500.0, 0.0, "fabric_cream")
    for mx, my in ((1800.0, 1100.0), (1800.0, 300.0), (1800.0, -500.0)):
        planter_bed(f, rng, mx + 330.0, my, 0.0, 120.0, 420.0)
    mf = f.sub(2150.0, -1050.0, 0.0, 0.0)
    if kit_has("signpost_dark", "sign400_board", "sign400_brass"):
        mf.kmesh("menu_post", "signpost_dark", 0.0, 0.0, 0.0, yaw=90.0)
        mf.kmesh("menu_board", "sign400_board", 0.0, 0.0, 172.0, yaw=90.0)
        mf.kmesh("menu_brass", "sign400_brass", 0.0, 0.0, 172.0, yaw=90.0)
        mf.box("menu_glass", "glass", 0.0, -5.5, 148.0, 196.0, 392.0, 1.0)
        mf.text("menu_name", cafe_name, 0.0, -9.0, 172.0, 26.0, (255, 236, 205), yaw=270.0)
        mf.box("menu_glow", "glow_warm", 0.0, 4.0, 140.0, 146.0, 360.0, 4.0)
    else:
        for sx in (-110.0, 110.0):
            mf.box("menu_post", "darkmetal", sx, 0.0, 0.0, 190.0, 10.0, 10.0)
        mf.box("menu_panel", "black", 0.0, 0.0, 120.0, 220.0, 260.0, 12.0)
        mf.text("menu_name", cafe_name, 0.0, -9.0, 170.0, 26.0, (255, 236, 205), yaw=270.0)
        mf.box("menu_glow", "glow_warm", 0.0, 4.0, 110.0, 116.0, 240.0, 4.0)
    mf.light("menu_light", 0.0, -60.0, 200.0, 30.0, 700.0)
    bump("menu boards", 1)

    # entrance walk from the south gate to the fire circle: a stone inlay with a band either side
    f.box("walk_in", "paver_inlay", 500.0, -1000.0, 0.0, 0.6, 500.0, 1400.0)
    f.box("walk_in_band_w", "paver_band", 240.0, -1000.0, 0.0, 1.2, 20.0, 1400.0)
    f.box("walk_in_band_e", "paver_band", 760.0, -1000.0, 0.0, 1.2, 20.0, 1400.0)

    # entrance gate: stone pylons with plinths, a steel beam, a lit name sign facing south
    for gx in (200.0, 800.0):
        f.box("gate_plinth", "stone", gx, -hd + 60.0, -2.0, 18.0, 84.0, 84.0)
        f.box("gate_pylon", "stone", gx, -hd + 60.0, 18.0, 260.0, 56.0, 56.0)
        f.box("gate_shaft", "paver_border", gx, -hd + 60.0, 120.0, 132.0, 62.0, 62.0)
        f.box("gate_cap", "black", gx, -hd + 60.0, 260.0, 274.0, 76.0, 76.0)
        f.box("gate_lamp_frame", "brass", gx, -hd + 30.0, 214.0, 254.0, 30.0, 18.0)
        if "lantern_glass" in KM:
            f.kmesh("gate_lamp_glass", "lantern_glass", gx, -hd + 30.0, 68.0, scale=0.5)
        else:
            f.box("gate_lamp", "bulb_warm", gx, -hd + 29.0, 220.0, 248.0, 22.0, 4.0)
    f.box("gate_beam", "darkmetal", 500.0, -hd + 60.0, 274.0, 286.0, 680.0, 20.0)
    if kit_has("sign560_board", "sign560_brass"):
        f.kmesh("gate_sign_board", "sign560_board", 500.0, -hd + 48.0, 314.0, yaw=90.0)
        f.kmesh("gate_sign_brass", "sign560_brass", 500.0, -hd + 48.0, 314.0, yaw=90.0)
        f.text("gate_name", name, 500.0, -hd + 41.0, 314.0, 34.0, (255, 236, 205), yaw=270.0)
    else:
        f.box("gate_sign", "black", 500.0, -hd + 48.0, 286.0, 344.0, 600.0, 10.0)
        f.text("gate_name", name, 500.0, -hd + 41.0, 315.0, 34.0, (255, 236, 205), yaw=270.0)
    f.light("gate_light", 500.0, -hd + 60.0, 300.0, 40.0, 900.0)
    palm_at(f, rng, -100.0, -1500.0, 0.0, scale=1.1)
    palm_at(f, rng, 1100.0, -1500.0, 0.0, scale=1.0)
    bump("entrance gates", 1)

    # fire-pit seating circle between the giant board and the tables
    firepit(f, 400.0, 250.0, 0.0)
    sofa(f, 50.0, 250.0, 0.0, 270.0)
    sofa(f, 750.0, 250.0, 0.0, 90.0)
    bench(f, 400.0, 590.0, 0.0, yaw=180.0)
    bench(f, 400.0, -90.0, 0.0, yaw=0.0)
    posts = {}
    for (px, py) in ((50.0, -100.0), (750.0, -100.0), (50.0, 600.0), (750.0, 600.0)):
        posts[(px, py)] = festoon_post(f, px, py)
    for (ax, ay, bx, by) in ((50.0, -100.0, 750.0, -100.0), (50.0, 600.0, 750.0, 600.0),
                             (50.0, -100.0, 50.0, 600.0), (750.0, -100.0, 750.0, 600.0)):
        wx0, wy0 = f.world(ax, ay)
        wx1, wy1 = f.world(bx, by)
        ha, hb = posts[(ax, ay)], posts[(bx, by)]
        festoon(b, wx0, wy0, pz + ha, wx1, wy1, pz + hb)

    # festoon over the chess table row: two tall posts, one string
    row_h = []
    for px in (-2250.0, 1250.0):
        row_h.append(festoon_post(f, px, 1150.0))
    wx0, wy0 = f.world(-2250.0, 1150.0)
    wx1, wy1 = f.world(1250.0, 1150.0)
    festoon(b, wx0, wy0, pz + row_h[0], wx1, wy1, pz + row_h[1])

    # benches facing the giant board (north and south of it)
    bench(f, -1400.0, 480.0, 0.0, yaw=180.0)
    bench(f, -1400.0, -1450.0, 0.0, yaw=0.0)

    # tall lantern posts at the pad corners
    lamp_post(f, -hw + 120.0, hd - 120.0, 0.0)
    lamp_post(f, hw - 120.0, hd - 120.0, 0.0)
    lamp_post(f, hw - 120.0, -hd + 120.0, 0.0)
    lamp_post(f, -hw + 120.0, -hd + 120.0, 0.0)

    # planting: corner shade trees, edge planter beds, bollards along the walk
    leaf_tree(f, rng, -hw + 400.0, hd - 350.0, 0.0)
    leaf_tree(f, rng, hw - 400.0, hd - 350.0, 0.0)
    leaf_tree(f, rng, hw - 400.0, -hd + 350.0, 0.0)
    leaf_tree(f, rng, -hw + 400.0, -hd + 350.0, 0.0)
    leaf_tree(f, rng, 2350.0, 700.0, 0.0)
    leaf_tree(f, rng, -2350.0, 1150.0, 0.0)
    planter_bed(f, rng, -1400.0, 1620.0, 0.0, 900.0, 120.0)
    planter_bed(f, rng, 300.0, 1620.0, 0.0, 900.0, 120.0)
    planter_bed(f, rng, -2450.0, -300.0, 0.0, 120.0, 900.0)
    planter_bed(f, rng, 2450.0, -1050.0, 0.0, 120.0, 700.0)
    bench(f, -900.0, 1400.0, 0.0, yaw=180.0)
    for (bx, by) in ((140.0, -1200.0), (860.0, -1200.0), (140.0, -600.0), (860.0, -600.0),
                      (-1100.0, 700.0), (1100.0, 700.0)):
        bollard(f, bx, by, 0.0)
    return f


def try_block(b, clear, block, name, cafe_name, rng):
    """Try the block's centre as a plaza site. Returns the plaza centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        log(f"skip {block} (oldtown): the {SITE_W / 100:.0f} x {SITE_D / 100:.0f} m site "
            f"and its apron do not fit inside the block")
        return None
    for ix in range(5):
        for iy in range(5):
            qx = cx - gx + ix * (2.0 * gx / 4.0)
            qy = cy - gd + iy * (2.0 * gd / 4.0)
            if keepout(qx, qy):
                log(f"skip {block} (oldtown): inside the River Walk keep-out")
                return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
    apron_pts = [(cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd), (cx + gx, cy + gd)]
    zs = []
    for (qx, qy) in pts + apron_pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} (oldtown): no land (water or nothing under it)")
            return None
        zs.append(z)
    pad_zs = zs[:len(pts)]
    if max(pad_zs) - min(pad_zs) > FLAT_TOL:
        log(f"skip {block} (oldtown): ground varies {max(pad_zs) - min(pad_zs):.0f} cm "
            f"over limit {FLAT_TOL:.0f}")
        return None
    gz = max(pad_zs)
    foot = min(zs) - 100.0
    # Block interiors only: streets (asphalt) sit outside OP.block rects, so the site stays off them.
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1700.0,
                           what=f"chess plaza {block} (oldtown)"):
        return None
    local = Batch()
    snap = dict(COUNT)
    snap_seq = dict(SEQ)
    try:
        build_plaza(local, cx, cy, gz, foot, name, cafe_name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        SEQ.clear()
        SEQ.update(snap_seq)
        log(f"plaza FAILED on {block} (oldtown), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1700.0)
    b.merge(local)
    log(f"built {name} on {block} (oldtown) at ({cx:.0f}, {cy:.0f}, pad {gz + 13.5:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    load_kit()
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (block, cx, cy)

    try:
        centre = DP.DISTRICTS["oldtown"]["centre"]
    except Exception:  # noqa: BLE001
        centre = (-30000.0, -85500.0)
    try:
        blocks = OP.district_blocks("oldtown")
    except Exception as e:  # noqa: BLE001
        log(f"skip oldtown: {e}")
        blocks = []
    # nearest the district centre first: that is where r2_oldtown.py puts its squares
    # and clock tower plaza, so the games plazas land on the square blocks when clear
    def _dist(block):
        x0, x1, y0, y1 = OP.block(block)
        return math.hypot((x0 + x1) / 2.0 - centre[0], (y0 + y1) / 2.0 - centre[1])
    for block in sorted(blocks, key=_dist):
        if len(built) >= MAX_PLAZAS:
            break
        rng = random.Random(OP.seed("pchx-" + block))
        idx = len(built)
        at = try_block(batch, clear, block, PLAZA_NAMES[idx], CAFE_NAMES[idx], rng)
        if at is not None:
            built.append((block, at[0], at[1]))
            log(f"oldtown: plaza placed on {block} ({len(built)}/{MAX_PLAZAS})")

    batch.flush()
    log(f"plazas built: {len(built)}/{MAX_PLAZAS} " +
        (", ".join(f"{PLAZA_NAMES[i]} ({blk})" for i, (blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + f"spots not clear: {clear.skipped}")
    if not built:
        log("ERROR: no plaza built at all (every oldtown block was blocked, steep or water)")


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
