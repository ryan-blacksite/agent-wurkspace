"""par_open_air_theaters: Small open-air theaters in the hill parks and Old Town (job 641).

SWARM.md job row 641, word for word:
"| 641 | `par_open_air_theaters` | Small open-air theaters in the hill parks and Old Town:
stone tiered seats in a half-circle, a stage with a backdrop wall, lanterns, a bar
at the back | `poatx_` | `City/Paradise/OpenAirTheaters` |  | open |"

Governing text (SWARM.md, "Passes on 550-592 and paradise layer 3 (593-649, Dec 13)"),
word for word: "630-649 are new add-only hangouts for every family. Same rules as
550-569 and 573-592: your own prefix and folder, `city_clear.Clearance` before every
piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing, invented
names, no people, no real brands, no browns on furniture, never Ryan's tower, clear
of every earlier job's pieces."

What it builds (label prefix poatx_, folder City/Paradise/OpenAirTheaters; existing
materials, engine shapes and real project kit meshes only, no new assets, nothing
hidden, nothing removed except its own prefix):
- Up to three small open-air theaters, one per district, tried in this order:
  oldtown (Old Town's squares), hillside (the hill parks), gardens, wellness.
  Each site is read from `outskirts_plan.py` at run time: a 44 x 34 m stone terrace
  (plus a 3 m grass apron) centred in its 90 m block, at least 5 m inside the block
  line at the apron, with traced dry land everywhere under it (spread at most
  300 cm), clear of every existing building with `city_clear.Clearance`, and clear
  of the trails (ptrx_), the dome (pbdx_) and the canopy walks (pcwx_) boxes. A
  district with no fitting block is logged and the next is tried; a theater that
  cannot be built is skipped whole, never half.
- Each theater: a raised stage deck at the north end (planked dark top, LED
  nosing strip, lit invented-name panel on the front fascia, corner steps,
  footlights, monitor wedges); a stone backdrop wall of butted panels with a dark
  valance and side curtains, a lit name sign on its seat face and a warm wash
  light; six half-circle stone seating tiers facing the stage (21 butted arc
  segments each, every tier top clear of the one below, no coplanar faces), split
  by a central stepped aisle with a brass handrail; two flanking speaker stacks
  angled in over the seats; three mic stands and a lectern on the deck; a stone
  bar hut behind the top row (counter with stools and brass foot rail, back bar
  with a lit shelf wall of bottles, taps, menu board, awning on
  posts, lit name fascia, planters at both ends); lanterns, bollards and festoon
  strings over the seats and from the backdrop corners to the bar roof; corner
  planting beds with shrubs, flower dots, leafy trees and palms; a gated south
  entrance with a lit sign. Point lights cast no shadows and are capped; the rest
  of the night glow is emissive. No people, no real brands, no browns.

Photoreal pass (job 680, pass_par_open_air_theaters; same prefix, folder and
placements). Every theater stays on the block and at the spot the base script
picked; nothing outside a poatx_ actor is touched. What the pass fixed and added:
- Real project kit meshes instead of engine cubes where the project has one: the
  tier benches carry two composite seat pads each (SM_ParkX_SlatSeat in
  M_ParkX_BenchSlat); the bar is the SkyPools kit (SM_Pskx_BarBody / BarFins /
  BarTop, SM_Pskx_BackFrame / BackShelf / BackStrip, SM_Pskx_StoolMetal /
  StoolSeat / StoolBack, SM_Pskx_PlanterStone / PlanterCope / PlanterSoil,
  SM_Pskx_Bottle) with its kit materials, and the garden lanterns are the
  Wellness kit (SM_Hwlx_LanternBase / Post / Glow / Frame). No empty slots.
- Bugs: the stage LED nosing, name board and its lettering were buried inside the
  deck front (the LED's face coplanar with it): they now sit proud of it. The
  plank seams were inside the deck top (invisible): the top is now five real
  planks with open joints over a dark body. The backdrop panels ran 60 cm into
  their base course and the side curtains ran through the panels: both re-seated.
  The central aisle was placed 7 m south of the seating arc (the tier centre
  offset was left out) and rose the wrong way: it is now one paved step per tier,
  flush with that tier, inside the arc. The speaker stacks stood on the second
  tier row: they flank the stage on the terrace. The bar cabinet and worktop ran
  into the back wall, the stools stood 36 cm off the counter, the foot rail hung
  past them, and the menu board ran through its posts: all re-seated. The kerb
  ring's side and end runs overlapped at the corners with coplanar tops: mitred.
- Look: the seating reads as stone benches with real composite pads, the bar as a
  proper dark-metal-and-stone counter with a lit bottle wall, and the corner beds
  are stone-edged dark gravel instead of brown mulch (no browns on furniture).
  The stage sign, backdrop name board, bar name and gate sign each get a warm lit
  glass face behind their lettering; the lanterns are glazed real meshes.

Run in the live editor (PC session only):
    py "Scripts/par_open_air_theaters.py"
Log: par_open_air_theaters.txt next to this script. Safe to re-run: it destroys
every poatx_ actor first (after every reused asset path has been loaded, so a
missing asset stops the run before anything is destroyed) and then rebuilds the
same theaters on the same blocks.
Model: SubQ Savant 1.4 Free (photoreal pass 680; base script by Muse Spark)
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
except Exception:  # noqa: E402
    RWK = None

P = "poatx_"
FOLDER = "City/Paradise/OpenAirTheaters"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
SP = "/Game/City/Paradise/SkyPools/"
# Existing materials only, first choice first. Every path was checked under
# unreal/Content/ on this branch.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [LX + "M_Lifex_Soil"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonewhite": [BAY + "MI_Bay_StoneWhite", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White", RB + "M_RBT_Render"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_teal": [LX + "M_Lifex_AwningTeal"],
    "curtain": [LX + "M_Lifex_UmbNavy", SF + "M_SF_Black"],
    "planter": [LX + "M_Lifex_PlanterStone", PLZ + "M_PLZ_Stone"],
    "trunk": [LX + "MI_Lifex_BarkDark", PLZ + "M_PLZ_Trunk"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    # photoreal pass: real kit materials for the real kit meshes (SkyPools and ParkX)
    "bench_slat": [PD + "M_ParkX_BenchSlat", PLZ + "M_PLZ_White"],
    "kit_dark": [SP + "M_Pskx_DarkMetal"],
    "kit_steel": [SP + "M_Pskx_Steel"],
    "kit_stone": [SP + "M_Pskx_WhiteStone"],
    "kit_planter": [SP + "M_Pskx_PlanterStone"],
    "kit_soil": [SP + "M_Pskx_Soil"],
    "kit_glow": [SP + "M_Pskx_GlowWarm"],
    "kit_deck": [SP + "M_Pskx_DeckDark"],
    "bottle_green": [SP + "M_Pskx_BottleGreen"],
    "bottle_clear": [SP + "M_Pskx_BottleClear"],
    "bottle_blue": [SP + "M_Pskx_BottleBlue"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
    "leaf_a": "/Game/Bay/ParkDetail/SM_ParkX_LeafA",
    "leaf_b": "/Game/Bay/ParkDetail/SM_ParkX_LeafB",
    # photoreal pass kit meshes (existing only, every path checked on this branch)
    "slat_seat": PD + "SM_ParkX_SlatSeat",          # 180 long (y) x 9 deep x 4 thick, centred
    "bar_body": SP + "SM_Pskx_BarBody",             # 70 x 500 x 104, base at z 0
    "bar_fins": SP + "SM_Pskx_BarFins",
    "bar_top": SP + "SM_Pskx_BarTop",               # 92 x 512 x 7 top at z 104, pivot at 0
    "back_frame": SP + "SM_Pskx_BackFrame",         # 40 x 500 x 214
    "back_shelf": SP + "SM_Pskx_BackShelf",
    "back_strip": SP + "SM_Pskx_BackStrip",
    "stool_metal": SP + "SM_Pskx_StoolMetal",       # seat at z 76-84
    "stool_seat": SP + "SM_Pskx_StoolSeat",
    "stool_back": SP + "SM_Pskx_StoolBack",
    "planter_stone": SP + "SM_Pskx_PlanterStone",   # 95 x 95 x 52
    "planter_cope": SP + "SM_Pskx_PlanterCope",
    "planter_soil": SP + "SM_Pskx_PlanterSoil",
    "bottle": SP + "SM_Pskx_Bottle",                # 32 tall, base at z 0
    "lantern_base": "/Game/City/Hangout/Wellness/SM_Hwlx_LanternBase",   # 136 tall together
    "lantern_post": "/Game/City/Hangout/Wellness/SM_Hwlx_LanternPost",
    "lantern_glow": "/Game/City/Hangout/Wellness/SM_Hwlx_LanternGlow",
    "lantern_frame": "/Game/City/Hangout/Wellness/SM_Hwlx_LanternFrame",
}
MESH_BOUNDS = {}          # mesh key -> (bounds size, bounds centre) at scale 1
LEAF_MESH = {"leaf": "leaf_a", "leaf2": "leaf_b"}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

THEATER_NAMES = ["HILLTOP ODEON", "OLD STONE STAGE", "PINE HILL THEATER"]
BAR_NAMES = ["ODEON BAR", "STONE STAGE BAR", "HILL BAR"]
ACCENTS = ["fabric_teal", "fabric_sage", "fabric_navy"]
DISTRICT_ORDER = ["oldtown", "hillside", "gardens", "wellness"]
# Jobs whose footprints this one keeps clear of on top of the Clearance scan.
FORBIDDEN_PREFIXES = ("ptrx_", "pbdx_", "pcwx_")

SITE_W, SITE_D = 4400.0, 3400.0    # one theater terrace, 44 x 34 m (apron past it)
FLAT_TOL = 300.0                    # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_THEATERS = 3
MAX_LIGHTS = 18
CLAIM_H = 1300.0                   # clearance box height over the traced ground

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
    """Existing materials and meshes only. A key with nothing loadable stops the run
    before anything is destroyed (RULES.md checklist item 8)."""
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
    for key in MESHES:
        sm = unreal.load_asset(MESHES[key])
        try:
            bb = sm.get_bounding_box()
            MESH_BOUNDS[key] = ((bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z),
                                ((bb.max.x + bb.min.x) / 2.0, (bb.max.y + bb.min.y) / 2.0,
                                 (bb.max.z + bb.min.z) / 2.0))
        except Exception as e:  # noqa: BLE001
            log(f"mesh {key}: bounds not read ({e}); built-in sizes are used")
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing materials and {len(MESHES)} existing meshes loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material."""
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    NOTE: box/cyl/ell all take centre positions and full sizes (engine-centred 100 cm
    shapes), while Frame.box/cyl take bottom/top heights above the frame. They must not
    be mixed up."""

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

    def mesh(self, label, key, x, y, z, yaw, scale, sy=None, sz=None, mk=None):
        sy = scale if sy is None else sy
        sz = scale if sz is None else sz
        self._put(label, MESHES[key], mk,
                  xform(x, y, z, yaw, 0.0, 0.0, scale, sy, sz))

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
    Parts take z0..z1 (heights above the frame) unless *c (a centre height)."""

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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, lx, ly, z, yaw, scale, sy=None, sz=None, mk=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale, sy=sy, sz=sz, mk=mk)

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


def forbidden_boxes(clear):
    """Plan boxes (x0, x1, y0, y1, label) of the trails/dome/canopy pieces to stay clear of.

    city_clear already dropped every flat piece under SURFACE_H (trail slabs, path
    stones), so on top of its obstacle boxes this scans those three prefixes directly,
    instance by instance, whatever their height. If that scan fails for any reason the
    city_clear boxes still protect the tall pieces, and the failure is logged."""
    out = []
    for box, who in clear.boxes:
        if box is None or not who.startswith(FORBIDDEN_PREFIXES):
            continue
        out.append((box[0], box[1], box[2], box[3], who))
    try:
        n0 = len(out)
        for a in eas.get_all_level_actors():
            label = a.get_actor_label()
            if not label.startswith(FORBIDDEN_PREFIXES):
                continue
            for c in a.get_components_by_class(unreal.StaticMeshComponent):
                if not c.is_visible():
                    continue
                sm = c.static_mesh
                if sm is None:
                    continue
                if isinstance(c, unreal.InstancedStaticMeshComponent):
                    bb = sm.get_bounding_box()
                    lo, hi = bb.min, bb.max
                    corners = [unreal.Vector(px, py, pz) for px in (lo.x, hi.x)
                               for py in (lo.y, hi.y) for pz in (lo.z, hi.z)]
                    for i in range(c.get_instance_count()):
                        t = c.get_instance_transform(i, True)
                        pts = [t.transform_location(q) for q in corners]
                        out.append((min(q.x for q in pts), max(q.x for q in pts),
                                    min(q.y for q in pts), max(q.y for q in pts), label))
                else:
                    o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                    out.append((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, label))
        log(f"keep-clear pieces (trails/dome/canopy): {len(out)} plan boxes "
            f"({len(out) - n0} from the direct scan, {n0} already in city_clear)")
    except Exception as e:  # noqa: BLE001
        log(f"note: direct keep-clear scan failed ({e}); using {len(out)} boxes from city_clear only")
    return out


def hits_forbidden(boxes, x0, x1, y0, y1, margin=200.0):
    """The first keep-clear piece overlapping this plan rectangle (grown by margin), or None."""
    for (bx0, bx1, by0, by1, who) in boxes:
        if bx0 < x1 + margin and x0 - margin < bx1 and by0 < y1 + margin and y0 - margin < by1:
            return who
    return None


# ------------------------------------------------------------------ small parts
def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollard lights")


def lantern(f, lx, ly, z0):
    """A garden lantern from the real Wellness kit meshes: stone foot, black post, warm
    glazed lamp and a black frame with a cap, 136 cm tall at scale 1 (scaled to 1.35)."""
    s = 1.35
    for key, mk in (("lantern_base", "black"), ("lantern_post", "black"),
                    ("lantern_glow", "bulb_warm"), ("lantern_frame", "black")):
        f.mesh("lant_" + key, key, lx, ly, z0, 0.0, s, mk=mk)
    bump("lanterns")


def palm_at(f, rng, lx, ly, z0, scale=None):
    """A palm in a low round stone planter ring, with a shrub at its foot."""
    s = scale or rng.uniform(0.95, 1.3)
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


def leaf_mass(b, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
    """A foliage mass in world coords: the real ParkX leaf-card cluster scaled to the
    ellipsoid it replaces, when its mesh bounds read; otherwise the ellipsoid itself."""
    key = LEAF_MESH.get(mk)
    if key is not None and key in MESH_BOUNDS:
        size, centre = MESH_BOUNDS[key]
        if min(size) > 1.0:
            sx, sy, sz = 2.0 * rx / size[0], 2.0 * ry / size[1], 2.0 * rz / size[2]
            r = math.radians(yaw)
            ox, oy = centre[0] * sx, centre[1] * sy
            b.mesh(label, key, x - (math.cos(r) * ox - math.sin(r) * oy),
                   y - (math.sin(r) * ox + math.cos(r) * oy), z - centre[2] * sz,
                   yaw, sx, sy=sy, sz=sz, mk=mk)
            return
    b.ell(label, mk, x, y, z, rx, ry, rz, yaw=yaw)


def leaf_tree(f, rng, lx, ly, z0, scale=None):
    """A small leafy tree in a round stone grate: trunk, limbs and a crown of leaf clusters."""
    s = scale or rng.uniform(0.9, 1.2)
    f.cyl("tree_grate", "darkmetal", lx, ly, z0, z0 + 8.0, 78.0)
    f.cyl("tree_soil", "soil", lx, ly, z0 + 8.0, z0 + 12.0, 66.0)
    f.cyl("tree_trunk", "trunk", lx, ly, z0 + 12.0, z0 + 190.0 * s, 11.0 * s)
    for a in (30.0, 150.0, 270.0):
        cx, cy = rel(0.0, 0.0, a, 55.0 * s, 0.0)
        wx, wy = f.world(lx + cx, ly + cy)
        f.b.box("tree_limb", "trunk", wx, wy, f.oz + z0 + 150.0 * s, 7.0 * s, 7.0 * s,
                90.0 * s, yaw=f.yaw + a, pitch=-28.0)
    for k in range(6):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(30.0, 95.0) * s
        cx, cy = rel(0.0, 0.0, a, rr, rng.uniform(-30.0, 30.0))
        wx, wy = f.world(lx + cx, ly + cy)
        leaf_mass(f.b, "tree_crown", "leaf" if k % 2 == 0 else "leaf2", wx, wy,
                  f.oz + z0 + rng.uniform(210.0, 300.0) * s,
                  rng.uniform(55.0, 85.0) * s, rng.uniform(50.0, 75.0) * s,
                  rng.uniform(45.0, 65.0) * s, yaw=rng.uniform(0.0, 180.0))
    bump("trees")


def gravel_bed(f, lx, ly, sx, sy, tag):
    """A stone-edged dark gravel bed (no brown mulch): edge ring proud of the gravel."""
    f.box("bed_soil_" + tag, "kit_soil", lx, ly, 0.0, 4.0, sx - 20.0, sy - 20.0)
    for (ex, ey, esx, esy) in ((0.0, sy / 2.0 - 10.0, sx, 20.0), (0.0, -sy / 2.0 + 10.0, sx, 20.0),
                              (sx / 2.0 - 10.0, 0.0, 20.0, sy - 40.0),
                              (-sx / 2.0 + 10.0, 0.0, 20.0, sy - 40.0)):
        f.box("bed_edge_" + tag, "stone", lx + ex, ly + ey, 0.0, 10.0, esx, esy)


def stool(f, lx, ly, z0, mk):
    """A bar stool from the real SkyPools kit: steel base and stem, padded seat, low back."""
    f.mesh("stool_metal", "stool_metal", lx, ly, z0, 0.0, 1.0, mk="kit_steel")
    f.mesh("stool_seat", "stool_seat", lx, ly, z0, 0.0, 1.0, mk=mk)
    f.mesh("stool_back", "stool_back", lx, ly, z0, 0.0, 1.0, mk="kit_dark")
    bump("stools")


def mic_stand(df, lx, ly):
    """A straight mic stand on the deck: three feet, slim pole, black mic head."""
    df.cyl("mic_pole", "steel", lx, ly, 0.0, 165.0, 1.8)
    for a in (20.0, 140.0, 260.0):
        cx, cy = rel(lx, ly, a, 26.0, 0.0)
        df.box("mic_foot", "black", cx, cy, 0.0, 3.0, 52.0, 6.0, yaw=a)
    df.ell("mic_head", "black", lx, ly, 172.0, 6.0, 6.0, 9.0)
    bump("mic stands")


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
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, hl))
        b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, yaw, pitch)
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


# ------------------------------------------------------------------ the bar
def bar_unit(f, lx, ly, yaw, rng, name, accent):
    """One theater bar behind the top row, front facing local +x of its own frame:
    a stone hut shell with the real SkyPools bar (dark body, steel fins, stone top),
    stools tucked to it, a kit back bar with lit shelves and real bottles, taps,
    glassware, a menu board, a flat awning on posts and a lit name fascia.
    bf origin is the bar centre on the terrace."""
    bf = f.sub(lx, ly, yaw, 0.0)
    # stone hut shell: back wall, end walls and soffit; the kit bar stands in front
    for sgn in (-1.0, 1.0):
        bf.box("bar_end", "stone", 10.0, sgn * 268.0, 0.0, 250.0, 420.0, 24.0)
    bf.box("bar_back", "stone", -188.0, 0.0, 0.0, 250.0, 24.0, 500.0)
    bf.box("bar_roof", "concrete", -20.0, 0.0, 250.0, 276.0, 480.0, 560.0)
    # kit counter: body and fins (front), stone top (front edge x 211)
    bf.mesh("bar_body", "bar_body", 165.0, 0.0, 0.0, 0.0, 1.0, mk="kit_dark")
    bf.mesh("bar_fins", "bar_fins", 165.0, 0.0, 0.0, 0.0, 1.0, mk="kit_steel")
    bf.mesh("bar_top", "bar_top", 165.0, 0.0, 0.0, 0.0, 1.0, mk="kit_stone")
    bf.box("bar_led", "bulb_warm", 208.0, 0.0, 100.0, 104.0, 6.0, 470.0)
    # brass foot rail under the counter overhang
    bf.boxc("bar_rail", "brass", 218.0, 0.0, 45.0, 5.0, 480.0, 5.0)
    for ry in (-180.0, 0.0, 180.0):
        bf.box("bar_railarm", "brass", 205.0, ry, 42.0, 48.0, 30.0, 6.0)
    # stools, tucked so each seat just meets the counter edge
    for sy in (-180.0, 0.0, 180.0):
        stool(bf, 235.0, sy, 0.0, accent)
    # kit back bar: frame, three shelves and a warm strip, with real bottles on each shelf
    bf.mesh("back_frame", "back_frame", -150.0, 0.0, 0.0, 0.0, 1.0, mk="kit_dark")
    bf.mesh("back_shelf", "back_shelf", -150.0, 0.0, 0.0, 0.0, 1.0, mk="kit_steel")
    bf.mesh("back_strip", "back_strip", -150.0, 0.0, 0.0, 0.0, 1.0, mk="kit_glow")
    bms = ("bottle_clear", "bottle_green", "bottle_blue")
    for si, zi in enumerate((62.0, 112.0, 162.0)):
        for i in range(7):
            by = -180.0 + i * 60.0 + (10.0 if si % 2 else 0.0)
            bf.mesh("bar_bottle", "bottle", -150.0, by, zi, 0.0, 1.0, mk=bms[(i + si) % 3])
    # taps, glassware and an ice bucket on the counter
    for ty in (-90.0, 90.0):
        bf.cyl("bar_tap", "brass", 150.0, ty, 111.0, 133.0, 3.0)
        bf.box("bar_taphandle", "black", 150.0, ty, 133.0, 145.0, 6.0, 6.0)
    for i in range(5):
        bf.cyl("bar_glass", "glass", 175.0, -160.0 + i * 80.0, 111.0, 124.0, 3.2)
    bf.cyl("bar_ice", "steel", 140.0, 0.0, 111.0, 130.0, 13.0)
    bf.cyl("bar_ice_lid", "brass", 140.0, 0.0, 130.0, 132.0, 14.0)
    for dx in (-100.0, 40.0, 180.0):
        bf.cyl("bar_downlight", "bulb_warm", dx, 0.0, 247.0, 250.0, 7.0)
    bf.light("bar_back_light", -120.0, 0.0, 190.0, 30.0, 520.0)
    # menu board in front of the bar
    mf = bf.sub(290.0, -330.0, 0.0)
    for sgn in (-1.0, 1.0):
        mf.box("bar_menupost", "black", 0.0, sgn * 55.0, 0.0, 165.0, 8.0, 8.0)
    mf.box("bar_menu", "black", 0.0, 0.0, 55.0, 165.0, 6.0, 96.0)
    mf.box("bar_menu_glass", "glow_warm", 3.0, 0.0, 62.0, 158.0, 0.6, 88.0)
    mf.text("bar_menu_text", "DRINKS & SNACKS", 4.5, 0.0, 112.0, 12.0, (60, 38, 20))
    # kit planter rows at both ends, with shrubs
    for sgn in (-1.0, 1.0):
        for k in (-1, 0, 1):
            px = k * 130.0
            bf.mesh("bar_planter", "planter_stone", px, sgn * 360.0, 0.0, 0.0, 1.0, mk="kit_planter")
            bf.mesh("bar_planter_cope", "planter_cope", px, sgn * 360.0, 0.0, 0.0, 1.0, mk="kit_stone")
            bf.mesh("bar_planter_soil", "planter_soil", px, sgn * 360.0, 0.0, 0.0, 1.0, mk="kit_soil")
            shrub_at(bf, rng, px, sgn * 360.0, 54.0, scale=rng.uniform(0.55, 0.7))
    # lit name fascia and awning
    bf.box("bar_fascia", "black", 212.0, 0.0, 222.0, 250.0, 16.0, 560.0)
    bf.box("bar_sign", "black", 228.0, 0.0, 194.0, 240.0, 8.0, 420.0)
    bf.box("bar_sign_glass", "glow_warm", 236.0, 0.0, 198.0, 236.0, 0.6, 410.0)
    bf.text("bar_name", name, 237.5, 0.0, 216.0, 26.0, (255, 236, 205))
    bf.box("bar_awning", accent, 300.0, 0.0, 242.0, 250.0, 160.0, 540.0)
    for sgn in (-1.0, 1.0):
        bf.cyl("bar_awning_post", "steel", 360.0, sgn * 220.0, 0.0, 242.0, 3.5)
        bf.cyl("bar_awning_foot", "steel", 360.0, sgn * 220.0, 0.0, 4.0, 15.0)
    bf.light("bar_light", 300.0, 0.0, 232.0, 55.0, 950.0)
    bump("bars")


# ------------------------------------------------------------------ stage and backdrop
def build_stage(f, name):
    """The raised deck and stone backdrop wall. f is the site frame (oz = terrace top
    pz); the deck top is 120 cm over the terrace. The stage faces -ly (the seats sit
    south of it, at negative ly); the backdrop wall stands behind it on the +ly side."""
    # deck body under five real planks with open joints: one walking surface at 120
    f.box("deck_body", "darkmetal", 0.0, 1050.0, 0.0, 112.0, 1400.0, 700.0)
    pw = (1400.0 - 4.0) / 5.0
    for i in range(5):
        px = -700.0 + pw / 2.0 + i * (pw + 1.0)
        f.box("deck_plank", "kit_deck", px, 1050.0, 112.0, 120.0, pw, 700.0)
    # LED nosing and the name board sit proud of the deck front (y 700, facing the seats at -y)
    f.box("deck_led", "bulb_warm", 0.0, 697.0, 106.0, 112.0, 1300.0, 6.0)
    f.box("deck_sign", "black", 0.0, 694.0, 38.0, 102.0, 620.0, 12.0)
    f.box("deck_sign_glass", "glow_warm", 0.0, 687.8, 42.0, 98.0, 600.0, 0.6)
    f.text("stage_name", name, 0.0, 686.8, 70.0, 30.0, (255, 236, 205), yaw=270.0)
    # corner steps down to the terrace (top step 80, bottom step 40, deck 120)
    for sgn in (-1.0, 1.0):
        f.box("stage_step_a", "stone", sgn * 560.0, 662.5, 0.0, 80.0, 260.0, 75.0)
        f.box("stage_step_b", "stone", sgn * 560.0, 587.5, 0.0, 40.0, 260.0, 75.0)
    df = f.sub(0.0, 0.0, 0.0, 120.0)   # deck-top frame (z 0 = deck top, site ly coords)
    # backdrop wall: base course, five stone panels between shallow pilasters, a dark
    # cap, a hung valance, side curtains with pleats, wings and a lit name sign
    f.box("backdrop_base", "stone", 0.0, 1425.0, 0.0, 60.0, 1420.0, 50.0)
    for i in range(5):
        px = -560.0 + i * 280.0
        f.box("backdrop_panel", "stonewhite", px, 1430.0, 60.0, 520.0, 278.0, 40.0)
    for px in (-700.0, -420.0, -140.0, 140.0, 420.0, 700.0):
        f.box("backdrop_pilaster", "stone", px, 1411.0, 60.0, 520.0, 40.0, 14.0)
    f.box("backdrop_cap", "darkmetal", 0.0, 1435.0, 520.0, 545.0, 1420.0, 66.0)
    f.box("backdrop_valance", "curtain", 0.0, 1404.0, 430.0, 500.0, 1340.0, 6.0)
    f.box("backdrop_valance_trim", "brass", 0.0, 1404.0, 424.0, 430.0, 1340.0, 8.0)
    for hx in (-500.0, 0.0, 500.0):
        f.box("backdrop_valance_hang", "brass", hx, 1404.0, 500.0, 520.0, 2.0, 2.0)
    for sgn in (-1.0, 1.0):
        # curtain hems start 2 cm over the deck top so no faces are coplanar with it
        f.box("backdrop_curtain", "curtain", sgn * 640.0, 1285.0, 122.0, 472.0, 120.0, 230.0)
        for k in (-1.0, 0.0, 1.0):
            f.box("backdrop_fold", "curtain", sgn * 640.0 + k * 36.0, 1167.0, 122.0, 472.0, 14.0, 6.0)
        f.box("backdrop_wing", "stone", sgn * 770.0, 1150.0, 0.0, 420.0, 40.0, 620.0)
        f.box("backdrop_wing_cap", "darkmetal", sgn * 770.0, 1150.0, 420.0, 442.0, 60.0, 640.0)
    f.box("backdrop_sign", "black", 0.0, 1401.0, 250.0, 340.0, 900.0, 6.0)
    f.box("backdrop_sign_glass", "glow_warm", 0.0, 1397.4, 256.0, 334.0, 880.0, 0.6)
    f.text("backdrop_name", name, 0.0, 1396.5, 295.0, 34.0, (255, 236, 205), yaw=270.0)
    for sx in (-560.0, -280.0, 280.0, 560.0):
        f.box("sconce_arm", "brass", sx, 1404.0, 378.0, 384.0, 4.0, 12.0)
        f.cyl("sconce_glass", "bulb_warm", sx, 1398.0, 354.0, 384.0, 5.0)
    f.light("backdrop_wash", 0.0, 900.0, 480.0, 60.0, 1400.0)
    # stage gear on the deck (df z 0 = deck top)
    for mx in (-350.0, 0.0, 350.0):
        mic_stand(df, mx, 1000.0)
    df.box("lectern_body", "darkmetal", -450.0, 1150.0, 0.0, 110.0, 60.0, 50.0)
    df.box("lectern_top", "black", -450.0, 1150.0, 110.0, 118.0, 70.0, 60.0)
    for mx in (-150.0, 150.0, 450.0):
        df.box("monitor", "black", mx, 760.0, 0.0, 28.0, 90.0, 70.0)
        df.box("monitor_top", "concrete", mx, 760.0, 28.0, 35.0, 70.0, 50.0)
    bump("monitors", 3)
    for i in range(5):
        fx = -560.0 + i * 280.0
        df.box("footlight", "black", fx, 712.0, 0.0, 14.0, 30.0, 24.0)
        df.ell("footlight_glow", "bulb_amber", fx, 712.0, 18.0, 9.0, 9.0, 6.0)
    bump("footlights", 5)
    for mx in (-350.0, 0.0, 350.0):
        df.box("deck_cable", "black", mx, 875.0, 0.0, 2.0, 7.0, 250.0)
    df.box("deck_cable_main", "black", 175.0, 775.0, 0.0, 2.0, 1050.0, 7.0)
    bump("cable runs", 4)
    # speaker stacks flanking the stage on the terrace (clear of the first tier),
    # angled in over the seats, with real drivers and recessed faces
    for sgn, yaw in ((-1.0, -70.0), (1.0, -110.0)):
        sf = f.sub(sgn * 820.0, 760.0, yaw, 0.0)
        for k in range(2):
            z0 = k * 56.0
            sf.box("spk_cab", "black", 0.0, 0.0, z0, z0 + 56.0, 66.0, 84.0)
            sf.box("spk_face", "darkmetal", 32.0, 0.0, z0 + 3.0, z0 + 53.0, 3.0, 76.0)
            sf.ell("spk_woofer", "darkmetal", 34.0, 0.0, z0 + 24.0, 4.0, 20.0, 20.0)
            sf.ell("spk_horn", "black", 34.0, 0.0, z0 + 44.0, 3.0, 9.0, 8.0)
            for hy in (-1.0, 1.0):
                sf.box("spk_handle", "darkmetal", -34.0, hy * 36.0, z0 + 18.0, z0 + 24.0, 3.0, 14.0)
        sf.box("spk_horn_top", "black", 0.0, 0.0, 112.0, 148.0, 55.0, 55.0)
        bump("speaker stacks", 1)


# ------------------------------------------------------------------ tiered seats
TIERS = 6
TIER_R0 = 950.0
TIER_TREAD = 95.0
TIER_RISER = 45.0
TIER_SEGS = 21
AISLE_HALF = 170.0


def build_tiers(f):
    """Six half-circle stone seating tiers centred on the stage front (0, 700), facing
    the stage (+ly). Each tier is a full-height step so risers read; tops step up 45
    each row so no two share a face. Each bench carries two real composite seat pads.
    A central paved aisle, one step per tier, splits the arc."""
    cy = 700.0
    for k in range(TIERS):
        r_in = TIER_R0 + k * TIER_TREAD
        top = TIER_RISER * (k + 1)
        r_mid = r_in + TIER_TREAD / 2.0
        chord = 2.0 * r_mid * math.sin(math.radians(180.0 / TIER_SEGS) / 2.0)
        edge = None
        for s in range(TIER_SEGS):
            th = math.radians(180.0 + (s + 0.5) * (180.0 / TIER_SEGS))
            px, py = r_mid * math.cos(th), cy + r_mid * math.sin(th)
            if abs(px) - chord / 2.0 < AISLE_HALF:
                continue
            edge = abs(px) - chord / 2.0 if edge is None else min(edge, abs(px) - chord / 2.0)
            yaw = math.degrees(th) - 90.0
            f.box("tier_step", "stone", px, py, 0.0, top, chord + 1.0, TIER_TREAD + 1.0, yaw=yaw)
            f.box("tier_seat", "stonewhite", px, py, top, top + 8.0, chord + 1.0, TIER_TREAD - 12.0, yaw=yaw)
            # two seat pads per segment, each half the chord, on the stone bench
            pad = (chord - 16.0) / 2.0
            for side in (-1.0, 1.0):
                ox, oy = rel(px, py, yaw, side * (pad / 2.0 + 4.0), 0.0)
                f.mesh("tier_pad", "slat_seat", ox, oy, top + 10.0, yaw + 90.0,
                       30.0 / 9.0, sy=pad / 180.0, sz=1.0, mk="bench_slat")
        bump("tier segments", TIER_SEGS)
        # cheek filling the arc gap between the aisle edge and the first kept segment
        if edge is not None and edge > AISLE_HALF + 1.0:
            for sgn in (-1.0, 1.0):
                f.box("aisle_cheek", "stone", sgn * (AISLE_HALF - 1.0 + (edge - AISLE_HALF) / 2.0),
                      cy - r_mid, 0.0, top, edge - AISLE_HALF + 1.0, TIER_TREAD + 1.0)
    # central aisle: one paved step per tier, flush with that tier's bench top and
    # centred on it (the old aisle was 700 cm south of the arc and rose the wrong way)
    for k in range(TIERS):
        r = TIER_R0 + k * TIER_TREAD + TIER_TREAD / 2.0
        f.box("aisle_step", "pave", 0.0, cy - r, 0.0, TIER_RISER * (k + 1) + 8.0,
              2 * AISLE_HALF, TIER_TREAD + 1.0)
    # brass handrails down both sides of the aisle: one level rail per step on posts
    # standing on that step (stepped rails read honestly and never bury or float)
    for sgn in (-1.0, 1.0):
        for k in range(TIERS):
            r = TIER_R0 + k * TIER_TREAD + TIER_TREAD / 2.0
            ay = cy - r
            stop = TIER_RISER * (k + 1) + 8.0
            f.cyl("aisle_post", "brass", sgn * (AISLE_HALF - 30.0), ay, stop, stop + 95.0, 3.0)
            f.box("aisle_rail", "brass", sgn * (AISLE_HALF - 30.0), ay, stop + 95.0, stop + 100.0,
                  5.0, TIER_TREAD)
    bump("aisles", 1)


# ------------------------------------------------------------------ one theater site
def build_theater(b, cx, cy, pz, name, bar_name, variant, rng):
    """The whole theater on its frame (axis-aligned, centre cx, cy, terrace top pz).
    The stage is at the north (+ly) end; the seats face it from the south."""
    f = Frame(b, cx, cy, pz, 0.0)
    accent = ACCENTS[variant % len(ACCENTS)]
    build_stage(f, name)
    build_tiers(f)
    # the bar behind the top row, front facing the seats (+ly toward the stage)
    bar_unit(f, 0.0, -1290.0, 90.0, rng, bar_name, accent)
    # festoon poles flanking the seats, strings over the tiers and to the bar roof
    for (px, py) in ((-1500.0, -250.0), (1500.0, -250.0),
                     (-1500.0, -950.0), (1500.0, -950.0),
                     (-470.0, -1420.0), (470.0, -1420.0)):
        f.cyl("fest_pole", "black", px, py, 0.0, 340.0, 4.0)
        f.cyl("fest_foot", "black", px, py, 0.0, 5.0, 12.0)

    def span(a, bb, za, zb, sag=70.0):
        ax, ay = f.world(a[0], a[1])
        bx, by = f.world(bb[0], bb[1])
        festoon(f.b, ax, ay, f.oz + za, bx, by, f.oz + zb, sag=sag)

    span((-1500.0, -250.0), (1500.0, -250.0), 334.0, 334.0)
    span((-1500.0, -950.0), (1500.0, -950.0), 334.0, 334.0)
    span((-770.0, 1150.0), (-1500.0, -250.0), 420.0, 334.0, sag=90.0)
    span((770.0, 1150.0), (1500.0, -250.0), 420.0, 334.0, sag=90.0)
    span((-470.0, -1420.0), (470.0, -1420.0), 334.0, 334.0, sag=45.0)
    # corner beds: palms at the north corners, leafy trees at the south corners
    for sgn in (-1.0, 1.0):
        gravel_bed(f, sgn * 1700.0, 1250.0, 800.0, 400.0, "n")
        for sx in (-250.0, 250.0):
            shrub_at(f, rng, sgn * 1700.0 + sx, 1200.0, 4.0, scale=rng.uniform(0.7, 1.0))
        palm_at(f, rng, sgn * 1950.0, 1350.0, 4.0, scale=rng.uniform(1.0, 1.25))
        gravel_bed(f, sgn * 1800.0, -1250.0, 700.0, 350.0, "s")
        for sx in (-200.0, 200.0):
            shrub_at(f, rng, sgn * 1800.0 + sx, -1200.0, 4.0, scale=rng.uniform(0.7, 1.0))
            flower_dot(f, rng, sgn * 1800.0 + sx + 60.0, -1140.0, 4.0)
        leaf_tree(f, rng, sgn * 2000.0, -1340.0, 4.0, scale=rng.uniform(1.0, 1.25))
    lantern(f, -1050.0, 800.0, 0.0)
    lantern(f, 1050.0, 800.0, 0.0)
    for (bx, by, bz) in ((-380.0, -1620.0, 0.0), (380.0, -1620.0, 0.0)):
        bollard(f, bx, by, bz)
    # entrance: paved path on the apron, a step up through the kerb gap, a lit gate sign
    f.box("path_gate", "pave", 0.0, -1845.0, -3.0, 1.0, 560.0, 290.0)
    f.box("gate_step", "stone", 0.0, -1685.0, -3.0, 9.0, 560.0, 50.0)
    gf = f.sub(0.0, -1670.0, 0.0, 0.0)
    for sgn in (-1.0, 1.0):
        gf.box("gate_post", "stone", sgn * 153.0, 0.0, 0.0, 210.0, 34.0, 34.0)
    gf.box("gate_beam", "black", 0.0, 0.0, 210.0, 232.0, 340.0, 16.0)
    gf.box("gate_sign", "black", 0.0, -6.0, 232.0, 282.0, 340.0, 10.0)
    gf.box("gate_glass_f", "glow_warm", 0.0, -11.3, 236.0, 278.0, 320.0, 0.6)
    gf.box("gate_glass_b", "glow_warm", 0.0, -0.7, 236.0, 278.0, 320.0, 0.6)
    gf.text("gate_name", name, 0.0, -12.5, 257.0, 22.0, (255, 236, 205), yaw=270.0)
    gf.text("gate_name_b", name, 0.0, 0.5, 257.0, 22.0, (255, 236, 205), yaw=90.0)
    gf.boxc("gate_lamp", "bulb_warm", 0.0, 0.0, 203.0, 30.0, 12.0, 14.0)
    gf.light("gate_light", 0.0, -25.0, 250.0, 35.0, 750.0)
    bump("entrance signs", 1)
    bump("theaters", 1)


def site_base(b, cx, cy, gz, foot, hw, hd):
    """The site ground: grass apron, pad body, stone terrace skin, kerb ring with a
    south entrance gap. Returns the terrace top the theater stands on."""
    g = Frame(b, cx, cy, 0.0)
    gx, gd = hw + 300.0, hd + 300.0                      # grass apron past the kerb
    g.box("grass_soil", "soil", 0.0, 0.0, foot, gz + 5.0, 2 * gx, 2 * gd)
    g.box("grass_top", "grass", 0.0, 0.0, gz + 5.0, gz + 11.0, 2 * gx, 2 * gd)
    g.box("pad_body", "soil", 0.0, 0.0, foot, gz + 12.0, 2 * hw, 2 * hd)
    # a stone terrace skin over the pad body (its top is pz; distinct from the apron top)
    g.box("pad_terrace", "pave", 0.0, 0.0, gz + 12.0, gz + 14.0, 2 * hw, 2 * hd)
    pz = gz + 14.0
    # kerb ring mitred at the corners and inset 1 cm so no face is coplanar with the pad
    for (lx, ly, sx, sy) in ((0.0, hd - 16.0, 2 * hw - 62.0, 30.0),
                             (-hw + 16.0, 0.0, 30.0, 2 * hd - 2.0),
                             (hw - 16.0, 0.0, 30.0, 2 * hd - 2.0)):
        g.box("kerb", "kerb", lx, ly, foot, pz + 25.0, sx, sy)
    g.box("kerb_s_w", "kerb", -(hw - 31.0 + 280.0) / 2.0, -hd + 16.0, foot, pz + 25.0,
          hw - 311.0, 30.0)
    g.box("kerb_s_e", "kerb", (hw - 31.0 + 280.0) / 2.0, -hd + 16.0, foot, pz + 25.0,
          hw - 311.0, 30.0)
    return pz


def try_block(b, clear, forb, block, district, name, bar_name, variant, rng):
    """Try the block's centre as a theater site. Returns the site centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        return None
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
    who = hits_forbidden(forb, cx - gx, cx + gx, cy - gd, cy + gd)
    if who is not None:
        log(f"skip {block} ({district}): trails/dome/canopy piece {who} inside the site")
        return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd),
           (cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd), (cx + gx, cy + gd)]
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
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + CLAIM_H,
                           what=f"theater {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = site_base(local, cx, cy, gz, foot, hw, hd)
        build_theater(local, cx, cy, pz, name, bar_name, variant, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"theater FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + CLAIM_H)
    b.merge(local)
    log(f"built {name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, terrace {pz:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    log("photoreal pass moves: speaker stacks from the tier row to the stage terrace; the aisle "
        "rebuilt inside the arc; bar stools to the counter; the north palm 50 cm and the south "
        "tree 10 cm in off the bed edge; the rear festoon poles 50 cm out")

    clear = CC.Clearance(own_prefix=P, log=log)
    forb = forbidden_boxes(clear)
    batch = Batch()
    built = []                  # (district, block, cx, cy)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_THEATERS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("poatx-" + block))
            if district == "oldtown":
                name, bar_name = "OLD STONE STAGE", "STONE STAGE BAR"
            elif district == "hillside":
                name, bar_name = "HILLTOP ODEON", "ODEON BAR"
            else:
                name = THEATER_NAMES[len(built) % len(THEATER_NAMES)]
                bar_name = BAR_NAMES[len(built) % len(BAR_NAMES)]
            at = try_block(batch, clear, forb, block, district, name, bar_name, len(built), rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a theater")
        else:
            log(f"{district}: theater placed ({len(built)}/{MAX_THEATERS})")

    batch.flush()
    log(f"theaters built: {len(built)}/{MAX_THEATERS} " +
        (", ".join(f"{THEATER_NAMES[i % len(THEATER_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log(f"ERROR: only {len(built)} theater(s) built; job 641 asks for theaters in the "
            "hill parks and Old Town (every district was tried; see the skip lines above)")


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
