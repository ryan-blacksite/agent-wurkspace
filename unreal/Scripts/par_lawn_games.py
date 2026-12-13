"""par_lawn_games: Lawn game gardens in ring 2 (job 405 of the office swarm).

SWARM.md job row 405, word for word:
"| 405 | `par_lawn_games` | Lawn game gardens in ring 2: bocce courts, giant chess, croquet
lawn, a pergola bar, lounge chairs | `pbcx_` | `City/Paradise/LawnGames` |  | open |"

Governing text (SWARM.md, "Water and Vegas touches (396-405, Dec 13): add-only"): still
Ryan's utopia rule, in new places only. Additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, and where that
finds nothing usable, skip the spot and log it. Invented names, no people, no real brands,
no browns on furniture. Never build on Ryan's tower or inside another job's footprint;
skip and log instead. 400, 403 and 405 read blocks from `outskirts_plan.py` and stay off
asphalt. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by
another AI family).

What it builds (label prefix pbcx_, folder City/Paradise/LawnGames; existing materials and
engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three lawn game gardens in ring 2, one per district at most, on the first block
  centre that fits a clear 70 x 50 m site (plus a 3 m grass apron, all at least 5 m inside
  the block line, flat traced dry ground with at most 250 cm of spread, clear of every
  existing building with `city_clear.Clearance`, clear of the River Walk keep-out). Ring 2
  districts tried in this order: gardens, wellness, oldtown, sports, techpark, hillside.
  A district with no fitting block is logged and the next is tried; a garden that cannot be
  built is skipped whole, never half. Only block interiors from `outskirts_plan.py` are
  tried, so nothing ever lands on asphalt.
- Each garden: a grass apron, paved pad and kerb ring with a gated south entrance and a
  lit garden-name sign; two bocce courts (kerb borders, pale gravel, foul lines, balls and
  the jack at the far end, a bead scoreboard at the near end); a croquet lawn (mowing
  stripes, white boundary lines, six hoops, the centre stake, four balls and two mallets
  lying by the start); a giant chess board (stone plinth, alternating squares, a full set
  of giant pieces in a just-started game, captured pieces on a side plinth); a pergola bar
  (stone deck, black posts and slatted roof, counter with stools and brass rail, back bar
  with lit bottles, a lit invented-name fascia, sofas, a dining table and a fire pit under
  string lights); lounge chairs along the croquet south edge and beside the chess board;
  a central fire-pit seating circle with sofas and benches under festoon lights; benches,
  bollard path lights, planter beds, corner trees and entrance palms. Repeated parts are
  instanced (one ISM actor per part); point lights cast no shadows and are capped, the
  rest of the night glow is emissive. No people, no real brands.

Photoreal pass (pass_par_lawn_games, Dec 13, by a different AI family from the author):
the same three gardens on the same blocks, same footprints, same prefix and folder, and
every major piece keeps its centreline. What the pass fixed (the moves are named in the
run log): festoon wires were pitched the wrong way, so every wire segment mirrored its sag
and missed the bulb points; the fire-pit stone ring was buried inside the 130 cm fire
bowl (now rings it); the captured-chess plinth overlapped the board plinth by 30 cm
(moved 30 cm east); croquet balls overlapped the west boundary line (moved 40 cm east);
bocce score beads sat 3 cm inside the scoreboard panel (now on standoffs in front of
it); the grass apron left a 1 cm soil lip round the pad (grass now meets the pad); one
bollard stood in the middle of the cross walk (moved to its north edge). Photoreal
upgrades, same centrelines and no new assets: tapered trunks with root flares and real
shrub-mesh crown clumps on every tree, capped kerbs, a centre line and distance hashes
on the bocce courts, corner flags, capped hoops and mallet grips on the croquet lawns,
trim feet and a rail round the captured chess pieces, a stone border on the board
frame, counter nosing, fluted bar front, stool cushions and glassware in the pergola
bar, bench armrests and back caps, sofa plinths, side tables by the loungers, gate
cheeks and a threshold, a paving medallion at the walk crossing, and planter caps.
No browns on furniture, no people, no new footprints, no new assets.

Run in the live editor (PC session only, after the ring 2 districts it sits between):
    py "Scripts/par_lawn_games.py"
Log: par_lawn_games.txt next to this script. Safe to re-run: it destroys every pbcx_
actor first (after every reused asset path has been loaded, so a missing asset stops the
run before anything is destroyed) and then rebuilds the same gardens on the same blocks.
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

P = "pbcx_"
FOLDER = "City/Paradise/LawnGames"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
FN = "/Game/City/Furniture/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "turf": [RB + "M_RBT_Lawn", PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "field": [LX + "M_Lifex_PaverField"],
    "gravel": [BAY + "MI_Bay_Gravel", BAY + "M_Bay_Sand", LX + "M_Lifex_PaverField"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "mulch": [PD + "MI_ParkX_Mulch"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stonewhite": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "line": [SG + "M_SGN_ReflWhite", PLZ + "M_PLZ_White"],
    "chess_light": [PLZ + "M_PLZ_White"],
    "chess_dark": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "litwarm": [RB + "M_RB_LitWarm"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_teal": [LX + "M_Lifex_AwningTeal"],
    "ball_cream": [LX + "M_Lifex_UmbCream"],
    "ball_navy": [LX + "M_Lifex_UmbNavy"],
    "ball_red": [LX + "M_Lifex_FlowerRed"],
    "ball_teal": [LX + "M_Lifex_AwningTeal"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "trunk": [PD + "MI_ParkX_Bark", PLZ + "M_PLZ_Trunk"],
    "stonedark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Stone"],
    "furn_glass": [FN + "M_Furn_Glass", SF + "M_SF_Glass"],
    "candle": [LX + "M_Lifex_Candle", LX + "M_Lifex_BulbWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "counterglow": [LX + "M_Lifex_CounterGlow", LX + "M_Lifex_BulbWarm"],
    "bollardcap": [LX + "M_Lifex_BollardCap", PLZ + "M_PLZ_Steel"],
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

GARDEN_NAMES = ["BOCCE MEADOW", "THE CROQUET GREEN", "KINGS ROW GARDEN"]
BAR_NAMES = ["THE JACK BAR", "WICKET & RYE", "THE GAMBIT BAR"]
DISTRICT_ORDER = ["gardens", "wellness", "oldtown", "sports", "techpark", "hillside"]
SITE_W, SITE_D = 7000.0, 5000.0     # one garden's pad, 70 x 50 m
FLAT_TOL = 250.0                    # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_GARDENS = 3
MAX_LIGHTS = 24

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


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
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


NO_SHADOW = ("glow", "bulb", "glass", "line", "wire", "bloom", "flower", "ball_")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A garden builds into its own Batch, merged only
    when the whole garden succeeds.

    NOTE: box/cyl/ell take centre positions and full sizes (engine-centred 100 cm shapes),
    while Frame.box/boxc take bottom/top heights above the frame. They must not be mixed up:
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
        # sort on strings only: a mesh entry has mk None, and None < str would raise
        for (label, mesh, mk), ts in sorted(self.q.items(),
                                           key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
            ism_actor(f"{label}_{mk or 'mesh'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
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


def keepout_rect(x0, x1, y0, y1, step=750.0):
    """True when any sampled point of the rectangle is inside the River Walk keep-out.
    Its edges are curved (ellipse arcs, plots), so the four corners and the centre are
    not enough: a site could straddle a channel edge and pass the old 5-point test."""
    if RWK is None:
        return False
    nx = max(2, int(math.ceil((x1 - x0) / step)) + 1)
    ny = max(2, int(math.ceil((y1 - y0) / step)) + 1)
    for i in range(nx):
        x = x0 + (x1 - x0) * i / (nx - 1)
        for j in range(ny):
            y = y0 + (y1 - y0) * j / (ny - 1)
            if keepout(x, y):
                return True
    return False


# ------------------------------------------------------------------ small parts
def bollard(f, lx, ly, z0):
    """A slim black path bollard: stone foot, black base, brass collar, warm glowing
    head under a domed cap."""
    f.cyl("boll_foot", "stone", lx, ly, z0 - 2.0, z0 + 0.8, 13.0)
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_collar", "bollardcap", lx, ly, z0 + 83.0, z0 + 85.5, 7.4)
    f.cyl("boll_cap", "black", lx, ly, z0 + 85.0, z0 + 90.0, 7.0)
    f.ell("boll_dome", "black", lx, ly, z0 + 90.0, 7.0, 7.0, 3.0)
    bump("bollard lights")


def leaf_tree(f, rng, lx, ly, z0, scale=None):
    """A small leafy tree in a round stone grate: a flared, tapered trunk, limbs, a crown
    of leaf clusters and two real shrub-mesh clumps so the silhouette is foliage."""
    s = scale or rng.uniform(0.9, 1.25)
    f.cyl("tree_grate", "darkmetal", lx, ly, z0, z0 + 8.0, 78.0)
    f.cyl("tree_grate_rim", "black", lx, ly, z0 + 8.0, z0 + 10.0, 80.0)
    f.cyl("tree_soil", "soil", lx, ly, z0 + 8.0, z0 + 12.0, 66.0)
    f.cyl("tree_rootflare", "trunk", lx, ly, z0 + 8.0, z0 + 34.0, 19.0 * s)
    f.cyl("tree_trunk_lo", "trunk", lx, ly, z0 + 30.0, z0 + 130.0 * s, 13.0 * s)
    f.cyl("tree_trunk_hi", "trunk", lx, ly, z0 + 125.0 * s, z0 + 195.0 * s, 9.0 * s)
    for a in (30.0, 150.0, 270.0):
        bx, by = rel(lx, ly, a, 55.0 * s, 0.0)
        f.b.box("tree_limb", "trunk", f.ox + bx, f.oy + by,
                f.oz + z0 + 150.0 * s, 7.0 * s, 7.0 * s, 90.0 * s, yaw=a, pitch=28.0)
    for k in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(25.0, 105.0) * s
        cx, cy = rel(lx, ly, a, rr, rng.uniform(-35.0, 35.0))
        mk = "leaf" if k % 2 == 0 else "leaf2"
        f.b.ell("tree_crown", mk, f.ox + cx, f.oy + cy,
                f.oz + z0 + rng.uniform(205.0, 320.0) * s,
                rng.uniform(48.0, 82.0) * s, rng.uniform(44.0, 72.0) * s,
                rng.uniform(40.0, 62.0) * s, yaw=rng.uniform(0.0, 180.0))
    for zz in (120.0, 175.0):                    # real foliage mesh inside the crown
        a = rng.uniform(0.0, 360.0)
        ox, oy = rel(0.0, 0.0, a, rng.uniform(20.0, 55.0) * s, 0.0)
        f.mesh("tree_canopy", "shrub", lx + ox, ly + oy, z0 + zz * s,
               rng.uniform(0.0, 360.0), rng.uniform(1.25, 1.7) * s)
    bump("trees")


def palm_at(f, rng, lx, ly, z0, scale=None):
    """A palm in a low round stone planter ring, with a shrub at its foot."""
    s = scale or rng.uniform(0.95, 1.25)
    f.cyl("palm_ring", "planter", lx, ly, z0, z0 + 16.0, 78.0)
    f.cyl("palm_ring_cap", "stonewhite", lx, ly, z0 + 16.0, z0 + 19.0, 80.0)
    f.cyl("palm_soil", "soil", lx, ly, z0 + 16.0, z0 + 20.0, 66.0)
    f.mesh("palm", "palm", lx, ly, z0 + 19.0, rng.uniform(0.0, 360.0), s)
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
    Shrubs run along the longer side."""
    f.box("plant_wall", "planter", lx, ly, z0, z0 + 42.0, sx, sy)
    for (cx, cy, csx, csy) in ((lx, ly + sy / 2.0 - 6.0, sx, 12.0),
                               (lx, ly - sy / 2.0 + 6.0, sx, 12.0),
                               (lx + sx / 2.0 - 6.0, ly, 12.0, sy - 24.0),
                               (lx - sx / 2.0 + 6.0, ly, 12.0, sy - 24.0)):
        f.box("plant_cap", "stonewhite", cx, cy, z0 + 42.0, z0 + 47.0, csx, csy)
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
    """A stone bench: pale slats on steel end frames, backrest on the -ly side,
    armrests, so it faces local +ly of its own frame."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-24.0, 0.0, 24.0):
        bf.box("bench_seat", "concrete", 0.0, sy, 44.0, 49.0, 220.0, 18.0)
    for z0b, z1b in ((68.0, 76.0), (92.0, 100.0)):
        bf.box("bench_back", "concrete", 0.0, -36.0, z0b, z1b, 220.0, 6.0)
    bf.rod("bench_back_cap", "darkmetal", 0.0, -36.0, 101.5, 224.0, 3.0, pitch=90.0)
    for sx in (-98.0, 98.0):
        bf.box("bench_leg", "darkmetal", sx, 0.0, -2.0, 44.0, 8.0, 62.0)
        bf.box("bench_backpost", "darkmetal", sx, -36.0, 44.0, 100.0, 6.0, 6.0)
        bf.box("bench_arm", "darkmetal", sx, 0.0, 66.0, 72.0, 7.0, 72.0)
        bf.box("bench_arm_post", "darkmetal", sx, 26.0, 49.0, 66.0, 7.0, 7.0)
    bump("benches")


def sofa(f, lx, ly, z0, yaw):
    """A low lounge sofa: concrete base, pale cushion, navy and cream pillows (no browns)."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_plinth", "darkmetal", 0.0, 0.0, 0.0, 4.0, 224.0, 88.0)
    sf.box("sofa_base", "concrete", 0.0, 0.0, 0.0, 45.0, 220.0, 84.0)
    sf.box("sofa_back", "concrete", 0.0, -33.0, 45.0, 105.0, 220.0, 18.0)
    sf.box("sofa_cushion", "fabric_cream", 0.0, 4.0, 45.0, 63.0, 200.0, 72.0)
    sf.box("sofa_pillow", "fabric_navy", -52.0, -12.0, 63.0, 88.0, 84.0, 30.0)
    sf.box("sofa_pillow_b", "fabric_cream", 52.0, -12.0, 63.0, 88.0, 84.0, 30.0)
    bump("sofas")


def chair(f, lx, ly, z0, yaw):
    """A dining chair facing local +x of its own frame."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("chair_seat", "fabric_cream", 0.0, 0.0, 45.0, 50.0, 46.0, 44.0)
    cf.box("chair_back", "fabric_cream", -21.0, 0.0, 50.0, 92.0, 5.0, 44.0)
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            cf.cyl("chair_leg", "darkmetal", sx, sy, -2.0, 45.0, 2.2)
    bump("chairs")


def dining_table(f, lx, ly, z0):
    f.cyl("dtab_top", "stonewhite", lx, ly, z0 + 72.0, z0 + 78.0, 62.0)
    f.cyl("dtab_post", "darkmetal", lx, ly, z0, z0 + 72.0, 5.0)
    f.cyl("dtab_foot", "darkmetal", lx, ly, z0, z0 + 6.0, 30.0)
    for a in (45.0, 135.0, 225.0, 315.0):
        cx, cy = rel(lx, ly, a, 105.0, 0.0)
        chair(f, cx, cy, z0, a + 180.0)
    for a in (0.0, 120.0, 240.0):
        cx, cy = rel(lx, ly, a, 34.0, 0.0)
        f.cyl("dtab_candle", "candle", cx, cy, z0 + 78.0, z0 + 92.0, 3.0)
    bump("dining tables")


def coffee_table(f, lx, ly, z0):
    f.box("ctab_top", "stonewhite", lx, ly, z0 + 36.0, z0 + 42.0, 130.0, 65.0)
    for sx in (-52.0, 52.0):
        for sy in (-22.0, 22.0):
            f.box("ctab_leg", "darkmetal", lx + sx, ly + sy, z0, z0 + 36.0, 6.0, 6.0)
    f.cyl("ctab_vase", "glass", lx, ly, z0 + 42.0, z0 + 58.0, 7.0)
    f.ell("ctab_bloom", "bloom", lx, ly, z0 + 62.0, 12.0, 12.0, 9.0)
    f.box("ctab_book_a", "fabric_navy", lx - 34.0, ly + 18.0, z0 + 42.0, z0 + 45.0, 26.0, 18.0)
    f.box("ctab_book_b", "fabric_cream", lx - 32.0, ly + 19.0, z0 + 45.0, z0 + 47.5, 22.0, 15.0)
    bump("coffee tables")


def lounge_chair(f, lx, ly, z0, yaw):
    """A sun lounger: steel frame, slung seat, a stepped backrest rising at the -lx
    (head) end, a cream cushion pad and a navy head pillow. Its foot points along +lx."""
    lf = f.sub(lx, ly, yaw, z0)
    for sx in (-72.0, 72.0):
        for sy in (-26.0, 26.0):
            lf.box("loung_leg", "darkmetal", sx, sy, 0.0, 30.0, 6.0, 6.0)
    for sy in (-26.0, 26.0):
        lf.box("loung_rail", "steel", 0.0, sy, 28.0, 34.0, 178.0, 5.0)
    lf.box("loung_deck", "concrete", 18.0, 0.0, 32.0, 38.0, 150.0, 58.0)
    lf.box("loung_pad", "fabric_cream", 22.0, 0.0, 38.0, 45.0, 142.0, 52.0)
    # stepped backrest rising toward -lx: three slats on posts (no pitched panel,
    # so the slope can never come out backwards)
    for sx, sz in ((-62.0, 48.0), (-84.0, 62.0), (-106.0, 76.0)):
        for sy in (-26.0, 26.0):
            lf.box("loung_backpost", "steel", sx, sy, 30.0, sz + 5.0, 5.0, 5.0)
        lf.box("loung_backslat", "concrete", sx, 0.0, sz, sz + 5.0, 30.0, 52.0)
        lf.box("loung_backpad", "fabric_cream", sx, 0.0, sz + 5.0, sz + 8.0, 26.0, 46.0)
    lf.box("loung_pillow", "fabric_navy", -106.0, 0.0, 84.0, 96.0, 26.0, 44.0)
    for sy in (-26.0, 26.0):
        lf.box("loung_arm", "darkmetal", 30.0, sy * 1.35, 52.0, 57.0, 110.0, 5.0)
        lf.box("loung_arm_post", "darkmetal", 70.0, sy * 1.35, 30.0, 52.0, 5.0, 5.0)
        lf.box("loung_arm_post", "darkmetal", -20.0, sy * 1.35, 30.0, 52.0, 5.0, 5.0)
    lf.rod("loung_towel", "fabric_teal", 44.0, 0.0, 51.0, 50.0, 6.0, roll=90.0)
    bump("lounge chairs")


def side_table(f, lx, ly, z0, drink="bulb_amber"):
    """A small round drinks table beside a lounger: stone top, steel post and foot,
    a glass with a drink in it."""
    f.cyl("side_top", "stonewhite", lx, ly, z0 + 42.0, z0 + 46.0, 26.0)
    f.cyl("side_post", "darkmetal", lx, ly, z0, z0 + 42.0, 3.0)
    f.cyl("side_foot", "darkmetal", lx, ly, z0, z0 + 4.0, 16.0)
    f.cyl("side_glass", "furn_glass", lx + 8.0, ly + 6.0, z0 + 46.0, z0 + 60.0, 3.5)
    f.cyl("side_drink", drink, lx + 8.0, ly + 6.0, z0 + 48.0, z0 + 57.0, 3.0)
    bump("side tables")


def firepit(f, lx, ly, z0, light_it=True):
    f.cyl("fire_apron", "gravel", lx, ly, z0, z0 + 2.0, 210.0)
    for k in range(10):
        a = 360.0 * k / 10.0
        cx, cy = rel(lx, ly, a, 150.0, 0.0)
        f.boxc("fire_stone", "stone", cx, cy, z0 + 16.0, 56.0, 30.0, 32.0, yaw=a + 90.0)
        f.boxc("fire_stone_cap", "stonedark", cx, cy, z0 + 33.5, 52.0, 26.0, 3.0, yaw=a + 90.0)
    f.cyl("fire_bowl", "black", lx, ly, z0, z0 + 26.0, 130.0)
    f.cyl("fire_bowl_rim", "stonedark", lx, ly, z0 + 26.0, z0 + 30.0, 132.0)
    f.cyl("fire_coal", "black", lx, ly, z0 + 30.0, z0 + 36.0, 100.0)
    f.box("fire_flame", "bulb_amber", lx, ly, z0 + 36.0, z0 + 76.0, 24.0, 24.0)
    f.boxc("fire_flame_hi", "bulb_warm", lx, ly, z0 + 88.0, 14.0, 14.0, 26.0)
    bump("fire pits")
    if light_it:
        f.light("fire_light", lx, ly, z0 + 150.0, 45.0, 750.0, (255, 150, 80))


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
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
        b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


# ------------------------------------------------------------------ bocce
def bocce(f, lx, ly, yaw=0.0):
    """A bocce court: kerb border (north/south bars full length, end bars butted between
    them so corners never overlap), pale gravel, a foul line, balls clustered at the far
    end, the jack beyond them, and a bead scoreboard at the near end."""
    bf = f.sub(lx, ly, yaw, 0.0)
    W, D = 2600.0, 480.0
    bf.box("boc_soil", "soil", 0.0, 0.0, -8.0, 0.0, W + 60.0, D + 60.0)
    bf.box("boc_gravel", "gravel", 0.0, 0.0, 0.0, 4.0, W, D)
    bf.box("boc_kerb_n", "kerb", 0.0, D / 2.0 + 15.0, -8.0, 22.0, W + 60.0, 30.0)
    bf.box("boc_kerb_s", "kerb", 0.0, -D / 2.0 - 15.0, -8.0, 22.0, W + 60.0, 30.0)
    bf.box("boc_kerb_e", "kerb", W / 2.0 + 15.0, 0.0, -8.0, 22.0, 30.0, D)
    bf.box("boc_kerb_w", "kerb", -W / 2.0 - 15.0, 0.0, -8.0, 22.0, 30.0, D)
    # pale stone caps on every kerb, butted at the corners (end caps D-4 so they never overlap)
    bf.box("boc_cap_n", "stonewhite", 0.0, D / 2.0 + 15.0, 22.0, 26.0, W + 60.0, 34.0)
    bf.box("boc_cap_s", "stonewhite", 0.0, -D / 2.0 - 15.0, 22.0, 26.0, W + 60.0, 34.0)
    bf.box("boc_cap_e", "stonewhite", W / 2.0 + 15.0, 0.0, 22.0, 26.0, 34.0, D - 4.0)
    bf.box("boc_cap_w", "stonewhite", -W / 2.0 - 15.0, 0.0, 22.0, 26.0, 34.0, D - 4.0)
    bf.box("boc_foul", "line", -W / 2.0 + 300.0, 0.0, 4.6, 5.2, 8.0, D - 40.0)
    bf.box("boc_centre", "line", 0.0, 0.0, 4.6, 5.2, 8.0, D - 40.0)
    for hx in (-650.0, 650.0):
        bf.box("boc_hash", "line", hx, 0.0, 4.6, 5.2, 6.0, 70.0)
    # eight balls at the far end, four a side, resting on the gravel (centre = top + r)
    spots = [(980.0, -130.0), (1060.0, -60.0), (960.0, 40.0), (1080.0, 120.0),
             (1140.0, -30.0), (1020.0, 170.0), (1180.0, 60.0), (1120.0, -160.0)]
    for i, (bx, by) in enumerate(spots):
        bf.ell("boc_ball", "ball_cream" if i % 2 else "ball_navy", bx, by, 10.5, 6.5, 6.5, 6.5)
    bf.ell("boc_jack", "ball_red", 620.0, 30.0, 7.6, 3.6, 3.6, 3.6)
    # bead scoreboard just west of the near end: posts, panel, a rod of counting beads
    sf = bf.sub(-W / 2.0 - 170.0, 0.0)
    for sy in (-110.0, 110.0):
        sf.box("boc_score_post", "darkmetal", 0.0, sy, 0.0, 190.0, 10.0, 10.0)
    sf.box("boc_score_panel", "black", 0.0, 0.0, 150.0, 220.0, 24.0, 260.0)
    for sy in (-95.0, 95.0):
        sf.rod("boc_score_standoff", "steel", -16.0, sy, 185.0, 10.0, 1.5, pitch=90.0)
    sf.rod("boc_score_rod", "steel", -20.0, 0.0, 185.0, 210.0, 2.0, roll=90.0)
    for i in range(12):
        by = -88.0 + i * 16.0
        sf.ell("boc_score_bead", "ball_cream" if i < 6 else "ball_navy", -20.0, by, 185.0,
               3.0, 3.0, 3.0)
    bump("bocce courts")


# ------------------------------------------------------------------ croquet
def croquet_hoop(f, lx, ly, z0):
    """One croquet hoop: two steel posts and the curved top bar between them (opening
    along local x, so balls pass through east-west)."""
    f.cyl("hoop_post", "steel", lx, ly - 10.0, z0, z0 + 30.0, 1.8)
    f.cyl("hoop_post", "steel", lx, ly + 10.0, z0, z0 + 30.0, 1.8)
    f.rod("hoop_bar", "steel", lx, ly, z0 + 30.0, 22.0, 1.8, roll=90.0)
    for dy in (-10.0, 10.0):
        f.ell("hoop_cap", "line", lx, ly + dy, z0 + 30.0, 2.2, 2.2, 1.6)
    bump("croquet hoops")


def croquet(f, lx, ly):
    """A croquet lawn: turf with mowing stripes, white boundary lines, six hoops in the
    standard layout, the centre stake, four balls at the start and two mallets lying
    on the turf beside them."""
    cf = f.sub(lx, ly, 0.0)
    W, D = 2600.0, 1800.0
    cf.box("cro_soil", "soil", 0.0, 0.0, -8.0, 0.0, W + 40.0, D + 40.0)
    cf.box("cro_turf", "turf", 0.0, 0.0, 0.0, 6.0, W, D)
    for i in range(3):                                   # alternate mowing bands, 0.6 up
        sx = -W / 2.0 + (2 * i + 1) * (W / 6.0)
        cf.box("cro_stripe", "grass", sx, 0.0, 6.0, 6.6, W / 6.0, D)
    # boundary lines just inside the lawn edge, 0.6 above the turf/stripe tops
    cf.box("cro_line_n", "line", 0.0, D / 2.0 - 60.0, 6.6, 7.2, W - 120.0, 10.0)
    cf.box("cro_line_s", "line", 0.0, -D / 2.0 + 60.0, 6.6, 7.2, W - 120.0, 10.0)
    cf.box("cro_line_e", "line", W / 2.0 - 60.0, 0.0, 6.6, 7.2, 10.0, D - 120.0)
    cf.box("cro_line_w", "line", -W / 2.0 + 60.0, 0.0, 6.6, 7.2, 10.0, D - 120.0)
    for hx in (-1000.0, 1000.0):
        for hy in (-620.0, 0.0, 620.0):
            croquet_hoop(cf, hx, hy, 6.6)
    cf.cyl("cro_stake", "black", 0.0, 0.0, 6.6, 95.0, 5.0)
    cf.ell("cro_stake_top", "ball_red", 0.0, 0.0, 101.0, 6.0, 6.0, 6.0)
    for i, mk in enumerate(("ball_cream", "ball_navy", "ball_red", "ball_teal")):
        cf.ell("cro_ball", mk, -1210.0, -180.0 + i * 120.0, 11.5, 5.5, 5.5, 5.5)
    # corner flags: a slim pole with a teal pennant at each corner of the lawn
    for fx in (-W / 2.0 + 100.0, W / 2.0 - 100.0):
        for fy in (-D / 2.0 + 100.0, D / 2.0 - 100.0):
            cf.cyl("cro_flag_pole", "steel", fx, fy, 6.0, 156.0, 1.6)
            cf.box("cro_flag", "fabric_teal", fx - 17.0, fy, 132.0, 154.0, 30.0, 1.6)
    # two mallets lying on the turf by the start: head along y, handle along x, wrapped grips
    for i, my in enumerate((180.0, 260.0)):
        cf.rod("cro_mallet_head", "darkmetal", -1180.0, my, 11.5, 28.0, 5.5, roll=90.0)
        cf.box("cro_mallet_handle", "steel", -1128.0, my, 6.0, 11.0, 100.0, 4.5)
        cf.rod("cro_mallet_grip", "black", -1090.0, my, 8.5, 40.0, 3.5, pitch=90.0)
        bump("croquet mallets")
    bump("croquet lawns")


# ------------------------------------------------------------------ giant chess
BACK_RANK = ("rook", "knight", "bishop", "queen", "king", "bishop", "knight", "rook")


def chess_piece(f, lx, ly, z0, kind, dark, yaw=0.0):
    """One giant chess piece on its square: stacked cylinders, spheres and boxes with a
    contrasting trim ring. Dark pieces are black with steel trim, light the reverse."""
    cf = f.sub(lx, ly, yaw, z0)
    mk = "chess_dark" if dark else "chess_light"
    trim = "steel" if dark else "darkmetal"
    base_r = 42.0 if kind in ("king", "queen", "rook") else 36.0
    cf.cyl("piece_foot", trim, 0.0, 0.0, 0.0, 3.0, base_r + 3.0)
    cf.cyl("piece_base", mk, 0.0, 0.0, 0.0, 12.0, base_r)
    cf.cyl("piece_trim", trim, 0.0, 0.0, 12.0, 18.0, base_r + 2.0)
    if kind == "pawn":
        cf.cyl("piece_stem", mk, 0.0, 0.0, 18.0, 56.0, 17.0)
        cf.cyl("piece_collar", trim, 0.0, 0.0, 52.0, 62.0, 26.0)
        cf.ell("piece_head", mk, 0.0, 0.0, 76.0, 24.0, 24.0, 24.0)
    elif kind == "rook":
        cf.cyl("piece_shaft", mk, 0.0, 0.0, 18.0, 68.0, 25.0)
        cf.cyl("piece_collar", trim, 0.0, 0.0, 68.0, 78.0, 34.0)
        cf.cyl("piece_top", mk, 0.0, 0.0, 78.0, 92.0, 36.0)
        for sx, sy in ((24.0, 0.0), (-24.0, 0.0), (0.0, 24.0), (0.0, -24.0)):
            cf.box("piece_crenel", mk, sx, sy, 92.0, 106.0, 20.0, 20.0)
    elif kind == "knight":
        cf.cyl("piece_chest", mk, 0.0, 0.0, 18.0, 52.0, 24.0)
        cf.ell("piece_neck", mk, 0.0, 0.0, 66.0, 20.0, 17.0, 40.0, pitch=-14.0)
        cf.ell("piece_head", mk, 24.0, 0.0, 92.0, 36.0, 16.0, 20.0, pitch=18.0)
        cf.ell("piece_muzzle", mk, 52.0, 0.0, 82.0, 16.0, 13.0, 14.0, pitch=18.0)
        cf.boxc("piece_ear", mk, -6.0, -7.0, 106.0, 10.0, 6.0, 18.0, pitch=-16.0)
        cf.boxc("piece_ear", mk, -6.0, 7.0, 106.0, 10.0, 6.0, 18.0, pitch=-16.0)
        for i, mz in enumerate((52.0, 72.0, 90.0)):
            cf.ell("piece_mane", trim, -20.0, 0.0, mz, 10.0, 9.0, 15.0, pitch=-14.0)
    elif kind == "bishop":
        cf.cyl("piece_stem", mk, 0.0, 0.0, 18.0, 60.0, 20.0)
        cf.cyl("piece_collar", trim, 0.0, 0.0, 58.0, 68.0, 28.0)
        cf.ell("piece_mitre", mk, 0.0, 0.0, 92.0, 27.0, 27.0, 34.0)
        cf.boxc("piece_slash", "chess_light" if dark else "chess_dark", 23.0, 0.0, 96.0,
                7.0, 34.0, 12.0, pitch=35.0, roll=35.0)
        cf.ell("piece_tip", trim, 0.0, 0.0, 130.0, 9.0, 9.0, 9.0)
    elif kind == "queen":
        cf.cyl("piece_stem", mk, 0.0, 0.0, 18.0, 80.0, 22.0)
        cf.cyl("piece_collar", trim, 0.0, 0.0, 78.0, 90.0, 32.0)
        cf.cyl("piece_crown", mk, 0.0, 0.0, 104.0, 120.0, 35.0)
        for k in range(6):
            cx, cy = rel(0.0, 0.0, k * 60.0, 30.0)
            cf.ell("piece_point", trim, cx, cy, 126.0, 8.0, 8.0, 10.0)
        cf.ell("piece_orb", mk, 0.0, 0.0, 130.0, 13.0, 13.0, 13.0)
    elif kind == "king":
        cf.cyl("piece_stem", mk, 0.0, 0.0, 18.0, 84.0, 24.0)
        cf.cyl("piece_collar", trim, 0.0, 0.0, 82.0, 94.0, 34.0)
        cf.cyl("piece_crown", mk, 0.0, 0.0, 110.0, 128.0, 38.0)
        cf.box("piece_cross_v", trim, 0.0, 0.0, 128.0, 154.0, 11.0, 11.0)
        cf.box("piece_cross_h", trim, 0.0, 0.0, 140.0, 150.0, 36.0, 10.0)
    bump("chess pieces")


def giant_chess(f, lx, ly):
    """A giant chess board: stone plinth, dark frame, 64 alternating squares with grout
    gaps, a full starting set with two centre pawns advanced, and three captured pieces
    waiting on a plinth east of the board."""
    cf = f.sub(lx, ly, 0.0)
    SQ = 150.0
    cf.box("chess_plinth", "stone", 0.0, 0.0, 0.0, 12.0, 1560.0, 1560.0)
    cf.box("chess_frame_n", "darkmetal", 0.0, 660.0, 12.0, 20.0, 1320.0, 120.0)
    cf.box("chess_frame_s", "darkmetal", 0.0, -660.0, 12.0, 20.0, 1320.0, 120.0)
    cf.box("chess_frame_e", "darkmetal", 660.0, 0.0, 12.0, 20.0, 120.0, 1200.0)
    cf.box("chess_frame_w", "darkmetal", -660.0, 0.0, 12.0, 20.0, 120.0, 1200.0)
    # pale stone coping on the frame, butted corner to corner
    cf.box("chess_border_n", "stonewhite", 0.0, 660.0, 20.0, 23.0, 1340.0, 140.0)
    cf.box("chess_border_s", "stonewhite", 0.0, -660.0, 20.0, 23.0, 1340.0, 140.0)
    cf.box("chess_border_e", "stonewhite", 660.0, 0.0, 20.0, 23.0, 140.0, 1180.0)
    cf.box("chess_border_w", "stonewhite", -660.0, 0.0, 20.0, 23.0, 140.0, 1180.0)
    cf.box("chess_plaque", "brass", 0.0, -783.0, 3.0, 9.0, 320.0, 6.0)
    cf.text("chess_plaque_text", "GIANT CHESS", 0.0, -787.0, 6.0, 5.5, (28, 24, 18), yaw=270.0)
    for i in range(8):
        for j in range(8):
            mk = "chess_light" if (i + j) % 2 == 0 else "chess_dark"
            cf.box("chess_sq", mk, (i - 3.5) * SQ, (j - 3.5) * SQ, 12.0, 13.2, SQ - 2.0, SQ - 2.0)
    top = 13.2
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
    # captured pieces on their own plinth, east of the board (moved 30 cm east: the old
    # plinth started at x 750 and overlapped the board plinth, which ends at 780)
    cf.box("chess_cap_plinth", "stone", 1045.0, -500.0, 0.0, 10.0, 520.0, 150.0)
    chess_piece(cf, 860.0, -500.0, 10.0, "pawn", dark=True)
    chess_piece(cf, 1010.0, -500.0, 10.0, "pawn", dark=False)
    chess_piece(cf, 1160.0, -500.0, 10.0, "bishop", dark=True, yaw=180.0)
    for sx in (795.0, 1295.0):
        for sy in (-565.0, -435.0):
            cf.cyl("cap_rail_post", "brass", sx, sy, 10.0, 58.0, 2.0)
    cf.rod("cap_rail_n", "brass", 1045.0, -435.0, 58.0, 500.0, 2.5, pitch=90.0)
    cf.rod("cap_rail_s", "brass", 1045.0, -565.0, 58.0, 500.0, 2.5, pitch=90.0)
    bump("giant chess boards")


# ------------------------------------------------------------------ pergola bar
def pergola_bar(f, lx, ly, bar_name):
    """The pergola bar on the garden's north-east deck: stone deck, black posts, beams
    and slats, a counter with stools and brass rail, back-bar shelves with lit bottles,
    a lit fascia sign facing south, pendants, sofas, a dining table and a fire pit."""
    pf = f.sub(lx, ly, 0.0)
    pf.box("perg_deck", "stone", 0.0, 0.0, 0.0, 8.0, 2400.0, 1600.0)
    for px in (-1100.0, 0.0, 1100.0):
        for py in (-700.0, 700.0):
            pf.box("perg_base", "darkmetal", px, py, 8.0, 14.0, 30.0, 30.0)
            pf.box("perg_post", "black", px, py, 8.0, 308.0, 16.0, 16.0)
            pf.box("perg_cap", "darkmetal", px, py, 308.0, 314.0, 22.0, 22.0)
    for py in (-700.0, 700.0):
        pf.box("perg_beam", "black", 0.0, py, 308.0, 324.0, 2300.0, 16.0)
    for i in range(9):                                   # slats sitting on the beams
        pf.box("perg_slat", "darkmetal", -1000.0 + i * 250.0, 0.0, 324.0, 332.0, 140.0, 1500.0)
    # counter along the north edge, service face to the south: fluted front, stone top,
    # brass nosing and foot rail on brass posts
    pf.box("bar_base", "darkmetal", 0.0, 600.0, 8.0, 112.0, 2000.0, 80.0)
    for i in range(20):
        pf.box("bar_flute", "black", -950.0 + i * 100.0, 558.0, 10.0, 100.0, 14.0, 6.0)
    pf.box("bar_top", "stonewhite", 0.0, 600.0, 112.0, 122.0, 2100.0, 110.0)
    pf.rod("bar_nose", "brass", 0.0, 546.0, 118.0, 2100.0, 3.0, pitch=90.0)
    pf.box("bar_led", "counterglow", 0.0, 550.0, 100.0, 106.0, 2000.0, 4.0)
    pf.rod("bar_rail", "brass", 0.0, 520.0, 100.0, 2000.0, 3.0, pitch=90.0)
    for rx in (-800.0, 0.0, 800.0):
        pf.cyl("bar_rail_post", "brass", rx, 520.0, 8.0, 100.0, 1.6)
    for i in range(9):                                   # 2 m apart: the old 4 m row was sparse
        sx = -800.0 + i * 200.0
        pf.cyl("bar_stool_seat", "fabric_navy", sx, 460.0, 78.0, 88.0, 24.0)
        pf.ell("bar_stool_cushion", "fabric_cream", sx, 460.0, 90.0, 22.0, 22.0, 4.0)
        pf.cyl("bar_stool_post", "steel", sx, 460.0, 14.0, 78.0, 3.5)
        pf.cyl("bar_stool_foot", "steel", sx, 460.0, 8.0, 14.0, 16.0)
    for i in range(6):                                   # glassware and drinks on the counter
        gx = -750.0 + i * 300.0
        pf.cyl("bar_glass", "furn_glass", gx, 620.0, 122.0, 138.0, 3.2)
        pf.cyl("bar_glass_drink", "bulb_amber", gx, 620.0, 124.0, 134.0, 2.6)
    # back bar: posts, two shelves of bottles with brass caps, warm glow behind
    for px in (-1000.0, 1000.0):
        pf.box("back_post", "black", px, 720.0, 8.0, 300.0, 14.0, 14.0)
    pf.box("back_glow", "shelfglow", 0.0, 741.0, 130.0, 250.0, 2000.0, 6.0)
    for zi in (150.0, 215.0):
        pf.box("back_shelf", "darkmetal", 0.0, 720.0, zi, zi + 6.0, 2000.0, 36.0)
        for i in range(31):                              # 60 cm apart: a stocked back bar, not 11 bottles
            bx = -900.0 + i * 60.0 + (30.0 if int(zi) % 2 else 0.0)
            mk = "bottle" if (i + int(zi)) % 3 else "glass"
            h = 26.0 if i % 3 else 34.0
            pf.cyl("back_bottle", mk, bx, 720.0, zi + 6.0, zi + 6.0 + h, 4.6)
            pf.cyl("back_bottle_cap", "brass", bx, 720.0, zi + 6.0 + h, zi + 9.0 + h, 2.6)
    pf.box("back_led", "bulb_warm", 0.0, 700.0, 240.0, 245.0, 2000.0, 4.0)
    # lit fascia on the south beam face, butting the south face of the board
    pf.box("perg_fascia", "black", 0.0, -713.0, 300.0, 360.0, 1800.0, 10.0)
    pf.box("perg_fascia_trim", "brass", 0.0, -713.0, 296.0, 300.0, 1800.0, 12.0)
    pf.text("perg_name", bar_name, 0.0, -720.0, 330.0, 26.0, (255, 236, 205), yaw=270.0)
    # pendants hanging from the slats
    for px in (-600.0, 0.0, 600.0):
        pf.cyl("perg_pendant_canopy", "darkmetal", px, 0.0, 320.0, 324.0, 6.0)
        pf.cyl("perg_pendant_rod", "black", px, 0.0, 268.0, 320.0, 1.8)
        pf.ell("perg_pendant", "bulb_warm", px, 0.0, 262.0, 9.0, 9.0, 12.0)
    pf.light("perg_light", 0.0, 0.0, 260.0, 55.0, 1100.0)
    # lounge seating west, dining table east, fire pit south
    sofa(pf, -650.0, -250.0, 8.0, 270.0)
    sofa(pf, -50.0, -250.0, 8.0, 90.0)
    coffee_table(pf, -350.0, -250.0, 8.0)
    dining_table(pf, 650.0, -200.0, 8.0)
    firepit(pf, 350.0, -550.0, 8.0)
    # festoon strings between the south posts and along the east posts
    wx0, wy0 = pf.world(-1100.0, -700.0)
    wx1, wy1 = pf.world(1100.0, -700.0)
    festoon(pf.b, wx0, wy0, pf.oz + 300.0, wx1, wy1, pf.oz + 300.0)
    vx0, vy0 = pf.world(1100.0, -700.0)
    vx1, vy1 = pf.world(1100.0, 700.0)
    festoon(pf.b, vx0, vy0, pf.oz + 300.0, vx1, vy1, pf.oz + 300.0)
    bump("pergola bars")


# ------------------------------------------------------------------ one garden
def build_pad(b, cx, cy, gz, foot, hw, hd):
    """The garden ground: soil and grass apron, paved pad, kerb ring with a south
    entrance gap (local x 110..890). Built through a Frame so z0/z1 stay honest
    (Batch.box takes centre z, never z0/z1). Returns the pad top z."""
    tmp = Batch()
    apron = Frame(tmp, cx, cy, 0.0, 0.0)
    gx, gd = hw + 300.0, hd + 300.0
    apron.box("apron_soil", "soil", 0.0, 0.0, foot, gz + 5.0, 2 * gx, 2 * gd)
    # grass meets the pad body top (gz+12): at gz+11 a 1 cm soil lip stood proud all round the pad
    apron.box("apron_grass", "grass", 0.0, 0.0, gz + 5.0, gz + 12.0, 2 * gx, 2 * gd)
    apron.box("pad_body", "soil", 0.0, 0.0, foot, gz + 12.0, 2 * hw, 2 * hd)
    apron.box("pad_pave", "pave", 0.0, 0.0, gz + 12.0, gz + 14.0, 2 * hw, 2 * hd)
    pz = gz + 14.0
    inset = 50.0
    apron.box("pad_band_n", "stone", 0.0, hd - inset, pz, pz + 0.6, 2 * hw - 2 * inset, 26.0)
    apron.box("pad_band_s", "stone", 0.0, -hd + inset, pz, pz + 0.6, 2 * hw - 2 * inset, 26.0)
    apron.box("pad_band_e", "stone", hw - inset, 0.0, pz, pz + 0.6, 26.0, 2 * (hd - inset - 13.0))
    apron.box("pad_band_w", "stone", -hw + inset, 0.0, pz, pz + 0.6, 26.0, 2 * (hd - inset - 13.0))
    # side kerbs run 2*d - 60 so they butt the north/south runs instead of overlapping
    # them at the four corners (two solid boxes in the same corner volume)
    for (lx, ly, sx, sy) in ((0.0, hd - 15.0, 2 * hw, 30.0),
                             (-hw + 15.0, 0.0, 30.0, 2 * hd - 60.0),
                             (hw - 15.0, 0.0, 30.0, 2 * hd - 60.0)):
        apron.box("kerb", "kerb", lx, ly, foot, pz + 25.0, sx, sy)
    apron.box("kerb_s_w", "kerb", (-hw + 110.0) / 2.0, -hd + 15.0, foot, pz + 25.0, hw + 110.0, 30.0)
    apron.box("kerb_s_e", "kerb", (hw + 890.0) / 2.0, -hd + 15.0, foot, pz + 25.0, hw - 890.0, 30.0)
    b.merge(tmp)
    bump("garden pads", 1)
    return pz


def build_garden(b, cx, cy, gz, foot, name, bar_name, rng):
    """The whole garden on its pad: games, pergola bar, seating and planting."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    pz = build_pad(b, cx, cy, gz, foot, hw, hd)
    f = Frame(b, cx, cy, pz, 0.0)

    bocce(f, -1400.0, 1350.0)
    bocce(f, -1400.0, 750.0)
    croquet(f, -1700.0, -1100.0)
    giant_chess(f, 1800.0, -1100.0)
    pergola_bar(f, 2000.0, 1100.0, bar_name)

    # paved bands: entrance walk from the south gate, east-west band between the games,
    # and a two-tone medallion where they would cross
    f.box("walk_in", "field", 500.0, -1850.0, 0.0, 4.0, 740.0, 700.0)
    f.box("walk_in_band", "stone", 500.0, -1850.0, 4.6, 5.6, 200.0, 700.0)
    f.box("walk_cross", "field", 0.0, 50.0, 0.0, 4.0, 6400.0, 300.0)
    f.cyl("walk_medal_ring", "stonewhite", 500.0, 50.0, 4.0, 4.6, 140.0)
    f.cyl("walk_medal_core", "darkmetal", 500.0, 50.0, 4.6, 5.2, 95.0)

    # entrance gate: stone pylons, steel beam, lit name sign facing south
    for gx in (200.0, 800.0):
        f.box("gate_pylon", "stone", gx, -hd + 60.0, 0.0, 260.0, 60.0, 60.0)
        f.box("gate_cap", "black", gx, -hd + 60.0, 260.0, 276.0, 76.0, 76.0)
        f.boxc("gate_lamp", "bulb_warm", gx, -hd + 28.0, 250.0, 30.0, 4.0, 14.0)
    f.box("gate_beam", "black", 500.0, -hd + 60.0, 260.0, 282.0, 680.0, 20.0)
    f.box("gate_sign", "black", 500.0, -hd + 48.0, 282.0, 340.0, 600.0, 10.0)
    f.box("gate_sign_glow", "glow_warm", 500.0, -hd + 44.0, 278.0, 282.0, 600.0, 4.0)
    f.text("gate_name", name, 500.0, -hd + 41.0, 311.0, 34.0, (255, 236, 205), yaw=270.0)
    f.light("gate_light", 500.0, -hd + 60.0, 300.0, 40.0, 900.0)
    f.box("gate_threshold", "stone", 500.0, -hd + 60.0, 0.0, 4.0, 540.0, 120.0)
    for cxk in (140.0, 860.0):
        f.box("gate_cheek", cxk, -hd + 60.0, 0.0, 55.0, 60.0, 24.0)
        f.box("gate_cheek_cap", cxk, -hd + 60.0, 55.0, 62.0, 68.0, 30.0)
    palm_at(f, rng, -100.0, -2050.0, 0.0, scale=1.1)
    palm_at(f, rng, 1100.0, -2050.0, 0.0, scale=1.0)
    bump("entrance gates", 1)

    # central fire-pit seating circle at the end of the entrance walk
    firepit(f, 500.0, -1100.0, 0.0)
    sofa(f, 150.0, -1100.0, 0.0, 270.0)
    sofa(f, 850.0, -1100.0, 0.0, 90.0)
    bench(f, 500.0, -760.0, 0.0, yaw=180.0)
    bench(f, 500.0, -1440.0, 0.0, yaw=0.0)
    for (px, py) in ((150.0, -1450.0), (850.0, -1450.0), (150.0, -750.0), (850.0, -750.0)):
        f.cyl("fest_post", "black", px, py, -2.0, 340.0, 3.5)
        f.cyl("fest_cap", "brass", px, py, 336.0, 342.0, 5.0)
    bump("festoon posts", 4)
    for (ax, ay, bx, by) in ((150.0, -1450.0, 850.0, -1450.0), (150.0, -750.0, 850.0, -750.0),
                             (150.0, -1450.0, 150.0, -750.0), (850.0, -1450.0, 850.0, -750.0)):
        wx0, wy0 = f.world(ax, ay)
        wx1, wy1 = f.world(bx, by)
        festoon(b, wx0, wy0, pz + 332.0, wx1, wy1, pz + 332.0)

    # benches on the cross band facing the croquet lawn and the chess board
    bench(f, -1700.0, -60.0, 4.0, yaw=180.0)
    bench(f, 1800.0, -40.0, 4.0, yaw=180.0)
    # lounge chairs: a row facing the croquet lawn, two facing the chess board, with
    # little drinks tables between them
    for lx in (-2800.0, -2300.0, -700.0, 0.0):
        lounge_chair(f, lx, -2150.0, 0.0, 90.0)
    for ly in (-1400.0, -800.0):
        lounge_chair(f, 2700.0, ly, 0.0, 180.0)
    for (sx, sy) in ((-2550.0, -2150.0), (-350.0, -2150.0), (2700.0, -1100.0)):
        side_table(f, sx, sy, 0.0)

    # planting: corner trees, edge planter beds, bollards along the walks
    leaf_tree(f, rng, -3350.0, 2150.0, 0.0)
    leaf_tree(f, rng, 3350.0, 2150.0, 0.0)
    leaf_tree(f, rng, 3350.0, -2150.0, 0.0)
    leaf_tree(f, rng, -3350.0, -2150.0, 0.0)
    planter_bed(f, rng, -1600.0, -2250.0, 0.0, 800.0, 120.0)
    planter_bed(f, rng, 2100.0, -2250.0, 0.0, 800.0, 120.0)
    planter_bed(f, rng, -1600.0, 2250.0, 0.0, 800.0, 120.0)
    planter_bed(f, rng, 2000.0, 2250.0, 0.0, 800.0, 120.0)
    bench(f, -1600.0, 2020.0, 0.0, yaw=180.0)
    planter_bed(f, rng, 3350.0, 200.0, 0.0, 120.0, 800.0)
    planter_bed(f, rng, -3350.0, 200.0, 0.0, 120.0, 800.0)
    # (-3000, 50) stood in the middle of the 3 m cross walk; it now edges it at y 190
    for (bx, by) in ((80.0, -2000.0), (920.0, -2000.0), (80.0, -1600.0), (920.0, -1600.0),
                     (-3000.0, 190.0), (-3200.0, -1400.0)):
        bollard(f, bx, by, 0.0)
    return f


def try_block(b, clear, block, district, name, bar_name, rng):
    """Try the block's centre as a garden site. Returns the garden centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        return None
    if keepout_rect(cx - gx, cx + gx, cy - gd, cy + gd):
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
    foot = min(zs) - 100.0
    # Block interiors only: streets (asphalt) sit outside OP.block rects, so the site stays off them.
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1700.0,
                           what=f"lawn games {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        build_garden(local, cx, cy, gz, foot, name, bar_name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"garden FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1700.0)
    b.merge(local)
    log(f"built {name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {gz + 14.0:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    log("pass_par_lawn_games: fixed festoon wire pitch, fire ring clear of the bowl, "
        "captured-chess plinth +30 cm east, croquet balls +40 cm east, bocce beads on "
        "standoffs, pad grass meets the pad, bollard moved to the walk edge, stool feet "
        "on the deck; no garden or major piece moved otherwise")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (district, block, cx, cy)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_GARDENS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pbcx-" + block))
            idx = len(built)
            at = try_block(batch, clear, block, district, GARDEN_NAMES[idx], BAR_NAMES[idx], rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a garden")
        else:
            log(f"{district}: garden placed ({len(built)}/{MAX_GARDENS})")

    batch.flush()
    log(f"gardens built: {len(built)}/{MAX_GARDENS} " +
        (", ".join(f"{GARDEN_NAMES[i]} ({d} {blk})" for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < MAX_GARDENS:
        log("ERROR: fewer than 3 gardens built; job 405 asks for lawn game gardens in ring 2 "
            "(every ring 2 district was tried; see the skip lines above)")
    if not built:
        log("ERROR: no garden built at all")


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
