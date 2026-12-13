"""par_art_deco_hotels_pools: art deco hotel pool courtyards (job 791).

SWARM.md job table row 791, word for word:
"| 791 | `par_art_deco_hotels_pools` | Art deco hotel pool courtyards: white deco hotels around a pool courtyard with palms and a bar | `padpx_` | `City/Paradise/DecoPools` |  | open |"

Governing text (SWARM.md, "Passes on 712-751 and paradise layer 7 (759-796, Dec 13)"):
"777-796 are add-only hangouts for every family, with the same rules as 739-758: own
prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`,
skip and log where that finds nothing, invented names, no people, no real brands, no browns
on furniture, never Ryan's tower, clear of every earlier job's pieces. ... Every RULES.md
pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas
+ Miami + bougie Chicago + Rodeo Drive + Hawaii paradise ... all loaded with places to hang out
and enjoy the ambiance of that place while talking to others. This is a virtual world!"

What it builds (label prefix padpx_, folder City/Paradise/DecoPools; existing materials and
kit meshes, plus four flat pastel materials made in this job's folder at run time, no new
assets, nothing hidden, nothing removed except its own prefix): up to three Miami art deco
hotels, one per found site, each a U of white streamline-moderne buildings round a raised
pool courtyard:
- a stepped three-tier back block (3600 cm wide) with rounded front corners, a centre fin
  spine, three sunburst fins with neon caps on the roof, speed-line bands, tall lit glass
  bays and double doors under a neon-edged marquee opening onto the pool deck, and the
  hotel's name in lit letters on a black panel over the marquee;
- two 2-storey side wings facing the pool, with porthole windows on their stepped front
  towers, doors onto the forecourt, speed-line and neon bands, roof parapets, vents and
  clipped hedges along their inner faces;
- the courtyard pool: stone walls and butt-jointed limestone coping (never a slab over the
  water), open water, a glowing waterline strip, an entry tread, a steel ladder, side entry
  steps with a handrail, deck uplights;
- a poolside bar pavilion at the pool's front end: canopy on steel posts with neon edges,
  a panelled stone counter with a glowing under-lip strip and a brass foot rail, four
  submerged swim-up stools in the pool facing it, a back bar with three lit bottle shelves,
  pendant glows and a POOL BAR sign;
- sun decks: lounger rows on both side decks facing the water with side tables and
  umbrellas, two curtained cabanas with daybeds, round stone planters with real palms
  (SM_ext_palm) and shrubs, festoon strings on poles over the pool, lantern bollards;
- a forecourt at the front: entry drive, walkway bands, two name pylons with lit caps and
  planted bases flanking the entry, and a grass apron with a kerbed paved pad round the
  whole site. Repeated parts are instanced (one ISM actor per part); point lights cast no
  shadows and are capped. No people, no real brands, invented names only, no browns.

Where (found at run time, nothing guessed in advance): candidate centres are the centres of
whole blocks in four districts where a deco hotel belongs, outer edge blocks first (the
blocks a district builder most often left empty): the Lagoon Resort (resort), the Strip
(strip), Uptown (uptown) and Fashion Row (fashion), via district_plan.theme_blocks, the
hotel front (its local +lx, the forecourt side) turned toward the district centre. A site is
the block centre with a 47 x 57 m grass apron (the 41 x 51 m paved site inside it), kept
15 m inside the block line (EDGE_KEEP). Every candidate must pass, in order: the River
Walk keep-out at the centre and apron corners, dry traced land (never water) at 25 samples
over the apron with at most 350 cm of spread, and city_clear.Clearance (own prefix padpx_)
over the whole apron box from under the lowest ground to 22 m over the highest; the box is
claimed before building, and each hotel builds into its own batch, merged only whole.
Anything failing is skipped and logged, naming what blocked it. The pad is carried down to
the lowest traced ground under the apron, so no edge floats.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with padpx_, and
  nothing else (after every reused asset path has loaded, so a missing asset stops the run
  before anything is destroyed). It never moves, hides, re-materials or deletes anything it
  did not make. Its "Removes" is nothing; it hides nothing.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed
  for that site and claimed afterwards. It stands on clear.ground(x, y) samples, never a
  guessed height. Units are centimetres, z is up.

Run in the live editor (PC session only):
    py "Scripts/par_art_deco_hotels_pools.py"
Log: par_art_deco_hotels_pools.txt next to this script. Safe to re-run: it destroys every
padpx_ actor first.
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
import district_plan as DP  # noqa: E402 -- import-safe, no Unreal calls
import outskirts_plan as OP  # noqa: E402 -- import-safe, no Unreal calls

try:
    import rw_keepout as RWK  # noqa: E402 -- import-safe
except Exception:  # noqa: BLE001
    RWK = None

P = "padpx_"
FOLDER = "City/Paradise/DecoPools"
GAME = "/Game/City/Paradise/DecoPools"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
BAY = "/Game/Bay/"
SHOP = "/Game/City/Shops/"
# Existing materials only, first choice first. Every path was checked under unreal/Content/
# on this branch. A key with no loadable path stops the run before anything is destroyed
# (RULES checklist 8).
MATS = {
    "white": [PLZ + "M_PLZ_White"],
    "stonewhite": [BAY + "MI_Bay_StoneWhite", PLZ + "M_PLZ_White"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "pavers": [LX + "M_Lifex_PaverField"],
    "paveband": [LX + "M_Lifex_PaverBorder", LX + "M_Lifex_PaverBand"],
    "grass": [PD + "MI_ParkX_Grass"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal"],
    "blackmetal": [SF + "M_SF_BlackMetal"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "warmglass": [SHOP + "M_SHOP_WarmGlass", SF + "M_SF_Glass"],
    "tealglass": [BAY + "MI_Bay_GlassTeal", SF + "M_SF_Glass"],
    "water": [PLZ + "M_PLZ_Water", BAY + "M_Bay_Water"],
    "roofdark": [SF + "M_SF_BlackStone", SHOP + "M_CAF_Roof"],
    "intdark": [SF + "M_SF_IntDark", LX + "M_Lifex_Black"],
    "bark": [PD + "MI_ParkX_BarkDark", LX + "M_Lifex_Soil"],
    "leaf": [LX + "M_Lifex_LeafA", PD + "MI_ParkX_Leaf_plane"],
    "leaf2": [LX + "M_Lifex_LeafB", PD + "MI_ParkX_Leaf_lime"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "cream": [LX + "M_Lifex_UmbCream"],
    "navy": [LX + "M_Lifex_UmbNavy"],
    "sage": [LX + "M_Lifex_UmbSage"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "glowwarm": [SG + "M_SGN_GlowWarm"],
    "glowcool": [SG + "M_SGN_GlowCool"],
    "counterglow": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "neoncyan": [SF + "M_SF_NeonCyan"],
    "neonpink": [SF + "M_SF_NeonPink"],
}
TEXT_MAT = SF + "M_SF_Text"

# Real kit meshes (bounds-scaled at load). Palms and shrubs keep the mesh's own materials
# (empty list); the round planter takes the planter stone. Each is optional with a built
# fallback, so a missing mesh never stops the run.
REAL = {
    "palm": ("/Game/Exterior/Props/SM_ext_palm", []),
    "shrub": ("/Game/Exterior/Props/SM_ext_shrub", []),
    "round_planter": (LX + "SM_Lifex_RoundPlanter", ["planter"]),
}

HOTEL_NAMES = ["CORAL PALMS", "MIRAMAR DECO", "THE AZURE PALMS"]
ACCENTS = [("aqua", "neoncyan"), ("pink", "neonpink"), ("peach", "neonpink"), ("mint", "neoncyan")]

SITE_LX = 4100.0        # paved site, front-back (local lx): forecourt at +lx, back block at -lx
SITE_LY = 5100.0        # paved site, side to side (local ly)
APRON_LX = SITE_LX / 2.0 + 300.0    # grass apron half-extents (local)
APRON_LY = SITE_LY / 2.0 + 300.0
FLAT_TOL = 350.0        # max traced ground spread under an apron, cm
WATER_TOL = 5.0
CLAIM_TOP = 2200.0      # clearance box top over the highest traced ground (fin tops ~2080)
MAX_HOTELS = 3
MAX_LIGHTS = 12

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
MESH = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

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
    anything is destroyed (RULES checklist 8)."""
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
    for key, (path, mat_keys) in sorted(REAL.items()):
        for mk in mat_keys:
            if mk not in MATS:
                raise KeyError(f"kit mesh {key} names material key {mk!r}, which is not in MATS")
        if not eal.does_asset_exist(path):
            log(f"kit mesh {key} ({path}) is missing: the built fallback is used")
            continue
        sm = unreal.load_asset(path)
        if sm is None:
            log(f"kit mesh {key} ({path}) did not load: the built fallback is used")
            continue
        try:
            bb = sm.get_bounding_box()
            MESH[key] = {"path": path, "mats": mat_keys,
                         "bounds": ((bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z),
                                    ((bb.max.x + bb.min.x) / 2.0, (bb.max.y + bb.min.y) / 2.0,
                                     (bb.max.z + bb.min.z) / 2.0))}
        except Exception as e:  # noqa: BLE001
            log(f"kit mesh {key}: bounds not read ({e}); the built fallback is used")
    log(f"materials: {len(M) - 1} existing assets loaded, none created yet; text material present; "
        f"{len(MESH)} of {len(REAL)} kit meshes loaded")


def _node(mat, cls):
    return mel.create_material_expression(mat, cls, -400, -200)


def _const3(mat, rgb):
    e = _node(mat, unreal.MaterialExpressionConstant3Vector)
    e.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    return e


def _const(mat, value):
    e = _node(mat, unreal.MaterialExpressionConstant)
    e.set_editor_property("r", float(value))
    return e


def make_mat(name, rgb, rough=0.8):
    """A flat pastel material in this job's folder, loaded if a previous run made it."""
    path = f"{GAME}/{name}"
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log(f"material {name}: used_with_instanced_static_meshes not set ({ex})")
    mel.connect_material_property(_const3(m, rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, 0.0), "", MP.MP_METALLIC)
    mel.recompile_material(m)
    return m


def build_materials():
    M["aqua"] = make_mat("M_Padpx_Aqua", (0.42, 0.74, 0.73))
    M["pink"] = make_mat("M_Padpx_Pink", (0.95, 0.68, 0.70))
    M["peach"] = make_mat("M_Padpx_Peach", (0.97, 0.79, 0.60))
    M["mint"] = make_mat("M_Padpx_Mint", (0.60, 0.84, 0.72))
    log(f"pastels made in {GAME}: aqua, pink, peach, mint")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh_path, mats, transforms, shadow=True):
    """One actor carrying every instance of one mesh and its material list (an ISM
    component). The label is set first, so a failure below still leaves a padpx_ actor
    that the next run cleans up."""
    sm = unreal.load_asset(mesh_path)
    if sm is None:
        log(f"mesh {mesh_path} did not load: {label} skipped")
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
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


NO_SHADOW = ("glow", "bulb", "neon", "glass", "water", "wire")


class Batch:
    """Queues instances by (part label, mesh, material keys), plus text signs and lights.
    flush() makes one ISM actor per queue, shared across all hotels. A hotel builds into
    its own Batch, merged only when the whole hotel succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mks, t):
        for mk in mks:
            if mk not in MATS and mk not in M:
                raise KeyError(f"material key {mk!r} is not loaded")
        self.q.setdefault((label, mesh, tuple(mks)), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, [mk], xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, [mk], xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, [mk], xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        """A real kit mesh (key in REAL / loaded in MESH)."""
        if key not in MESH:
            return False
        self._put(label, key, MESH[key]["mats"], xform(x, y, z, yaw, pitch, roll, sx, sy, sz))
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
            shadow = not any(w in (mks[0] if mks else "") for w in NO_SHADOW)
            if mesh in MESH:
                ism_actor(f"{label}_{mesh}", MESH[mesh]["path"], [M.get(mk) for mk in mks], ts, shadow)
            else:
                tag = mesh.rsplit("/", 1)[-1]
                ism_actor(f"{label}_{mks[0] if mks else 'own'}_{tag}", mesh,
                          [M[mks[0]]] if mks else [], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 = +x)."""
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
        c.set_editor_property("text_material", M.get("text") or unreal.load_asset(TEXT_MAT))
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
    """A small warm/cool point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the glow is emissive only")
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
    """A local frame: lx toward the forecourt/front, ly to the left, z up from oz.
    Parts take z0..z1 (heights above the frame) unless *c (a centre height)."""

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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, lx, ly, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, lx, ly, z, sx=1.0, sy=None, sz=None, yaw=0.0, hang=False):
        """A real mesh standing on z (or hanging from z, its top), centred on lx, ly.
        sx is a uniform scale unless sy/sz are given; the mesh bounds set the rest."""
        m = MESH.get(key)
        if m is None:
            return False
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        (bx, by, bz), (cx, cy, cz) = m["bounds"]
        wx, wy = self.world(lx, ly)
        ox, oy = rel(0.0, 0.0, self.yaw + yaw, -cx * sx, -cy * sy)
        zz = self.oz + z - (cz + bz / 2.0) * sz if hang else self.oz + z - (cz - bz / 2.0) * sz
        return self.b.mesh(label, key, wx + ox, wy + oy, zz, sx, sy, sz, self.yaw + yaw)

    def mesh_h(self, label, key, lx, ly, z, height, yaw=0.0, hang=False):
        """A real mesh scaled to a height in cm (its own aspect kept), standing on z or hanging from it."""
        m = MESH.get(key)
        if m is None:
            return False
        bz = m["bounds"][0][2]
        if bz < 1.0:
            return False
        return self.mesh(label, key, lx, ly, z, height / bz, yaw=yaw, hang=hang)

    def mesh_d(self, label, key, lx, ly, z, diameter, yaw=0.0):
        """A real mesh scaled to a footprint diameter in cm (x), standing on z."""
        m = MESH.get(key)
        if m is None:
            return False
        bx, by = m["bounds"][0][0], m["bounds"][0][1]
        if bx < 1.0:
            return False
        sx = diameter / bx
        sy = diameter / by if by >= 1.0 else sx
        return self.mesh(label, key, lx, ly, z, sx, sy, sx, yaw=yaw)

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
def planter_pot(f, lx, ly, z0, radius):
    """The stone pot under a round planter: the lathe-turned SM_Lifex_RoundPlanter scaled to
    the diameter when it loads, else a stone cylinder pot. Returns the soil top (local z)."""
    if "round_planter" in MESH:
        diam = 2.0 * radius
        (bx, by, bz), (cx, cy, cz) = MESH["round_planter"]["bounds"]
        if f.mesh_d("pot", "round_planter", lx, ly, z0, diam):
            top = z0 + bz * (diam / bx)   # standing placement puts the mesh minimum at z0
            f.cyl("pot_soil", "soil", lx, ly, top - 9.0, top - 2.0, radius - 10.0)
            return top - 2.0
    f.cyl("pot", "planter", lx, ly, z0, z0 + 56.0, radius)
    f.cyl("pot_lip", "planter", lx, ly, z0 + 52.0, z0 + 64.0, radius + 4.0)
    f.cyl("pot_soil", "soil", lx, ly, z0 + 58.0, z0 + 64.0, radius - 8.0)
    return z0 + 64.0


def fallback_palm(f, lx, ly, z0):
    """A built palm stand-in (tapered trunk box and fronds) when SM_ext_palm is missing."""
    f.cyl("pl_trunk", "bark", lx, ly, z0 - 4.0, z0 + 270.0, 11.0)
    for k in range(6):
        a = 60.0 * k + 15.0
        fx, fy = rel(lx, ly, a, 72.0, 0.0)
        f.ell("pl_frond", "leaf", fx, fy, z0 + 292.0, 64.0, 24.0, 11.0, yaw=a)
    f.ell("pl_heart", "leaf2", lx, ly, z0 + 300.0, 26.0, 26.0, 20.0)


def planter_palm(f, rng, lx, ly, z0, radius=95.0):
    soil_z = planter_pot(f, lx, ly, z0, radius)
    if not f.mesh_h("palm", "palm", lx, ly, soil_z - 4.0, rng.uniform(440.0, 540.0),
                    yaw=rng.uniform(0.0, 360.0)):
        fallback_palm(f, lx, ly, soil_z)
    bump("planter palms")


def planter_shrub(f, rng, lx, ly, z0, radius=72.0):
    soil_z = planter_pot(f, lx, ly, z0, radius)
    if not f.mesh_h("shrub", "shrub", lx, ly, soil_z - 3.0, rng.uniform(85.0, 110.0),
                    yaw=rng.uniform(0.0, 360.0)):
        f.ell("pl_shrub", "shrub", lx, ly, soil_z + 42.0, radius * 0.66, radius * 0.66, 40.0)
        f.ell("pl_shrub2", "leaf2", lx + radius * 0.3, ly - radius * 0.22, soil_z + 26.0,
              radius * 0.4, radius * 0.4, 28.0)
    bump("planter shrubs")


def hedge_run(f, lx, ly, z0, length, yaw=0.0, h=55.0, w=45.0):
    """A clipped hedge run along local lx: a dark soil bed, a leafy body, a paler top."""
    hf = f.sub(lx, ly, yaw, z0)
    hf.box("hedge_bed", "soil", 0.0, 0.0, -4.0, 2.0, length, w + 16.0)
    hf.box("hedge_body", "shrub", 0.0, 0.0, 2.0, 2.0 + h, length, w)
    hf.box("hedge_top", "leaf2", 0.0, 0.0, 2.0 + h, 5.0 + h, length - 4.0, w - 4.0)
    bump("hedge runs")


def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 3.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 64.0, 5.0)
    f.cyl("boll_band", "brass", lx, ly, z0 + 60.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb", lx, ly, z0 + 66.0, z0 + 82.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 80.0, z0 + 88.0, 7.0)
    bump("bollards")


def lounger(f, lx, ly, z0, yaw, accent_mk):
    """A poolside lounger: black frame, cream pad, a raised head pad on supports (feet toward
    local +lx, so yaw turns the feet to the water), a bolster roll and a towel."""
    g = f.sub(lx, ly, yaw, z0)
    for sx in (-78.0, 78.0):
        for sy in (-24.0, 24.0):
            g.box("lg_leg", "black", sx, sy, -1.0, 22.0, 7.0, 7.0)
    for sy in (-28.0, 28.0):
        g.box("lg_rail", "blackmetal", 0.0, sy, 22.0, 31.0, 185.0, 6.0)
    g.box("lg_pad", "cream", 15.0, 0.0, 31.0, 43.0, 150.0, 58.0)
    for sy in (-20.0, 20.0):
        g.box("lg_sup", "blackmetal", -82.0, sy, 31.0, 64.0, 8.0, 8.0)
    g.box("lg_head", "cream", -82.0, 0.0, 64.0, 76.0, 58.0, 58.0)
    g.rod("lg_bolster", accent_mk, -45.0, 0.0, 50.0, 56.0, 8.0, roll=90.0)   # bedded 1 cm into the pad
    g.box("lg_towel", accent_mk, 55.0, 0.0, 43.0, 48.0, 62.0, 40.0)
    bump("loungers")


def side_table(f, lx, ly, z0):
    """A small round stone side table with a warm glowing lantern on top."""
    f.cyl("tbl_base", "blackmetal", lx, ly, z0, z0 + 52.0, 19.0)
    f.cyl("tbl_top", "stonewhite", lx, ly, z0 + 50.0, z0 + 58.0, 30.0)   # bedded 2 cm into the base
    f.ell("tbl_glow", "glowwarm", lx, ly, z0 + 63.0, 7.0, 7.0, 9.0)      # bedded into the top
    bump("side tables")


def umbrella(f, lx, ly, z0, canvas_mk):
    """A shade umbrella: stone foot, steel pole, a fabric dome with a valance rim and a finial."""
    f.box("um_foot", "stone", lx, ly, z0 - 1.0, z0 + 12.0, 64.0, 64.0)
    f.cyl("um_pole", "steel", lx, ly, z0 + 10.0, z0 + 248.0, 4.5)        # bedded into the foot
    f.ell("um_canopy", canvas_mk, lx, ly, z0 + 262.0, 155.0, 155.0, 34.0)
    f.cyl("um_valance", canvas_mk, lx, ly, z0 + 238.0, z0 + 250.0, 155.0)
    f.ell("um_finial", "bulb", lx, ly, z0 + 300.0, 8.0, 8.0, 11.0)       # bedded into the dome
    bump("umbrellas")


def festoon(f, lx0, ly0, lx1, ly1, zc, sag=55.0, step=240.0):
    """A sagging wire with warm bulbs between two local points (above head height)."""
    x0, y0 = f.world(lx0, ly0)
    x1, y1 = f.world(lx1, ly1)
    z0 = f.oz + zc
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        f.b.box("fest_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                math.hypot(hl, dz), 1.2, 1.2, math.degrees(math.atan2(dy, dx)),
                math.degrees(math.atan2(dz, hl)))   # pitch sign as par_moon_pools' festoon
    for p in pts[1:-1]:
        f.b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        f.b.ell("fest_bulb", "bulb", p[0], p[1], p[2] - 7.0, 3.4, 3.4, 4.6)
    bump("festoon spans")


def cabana(f, lx, ly, side, accent_mk):
    """A curtained poolside cabana with a daybed, open toward the pool (the -side ly edge)."""
    z0 = 6.0
    for ox in (-170.0, 170.0):
        for oy in (-150.0, 150.0):
            f.cyl("cab_post", "blackmetal", lx + ox, ly + oy, z0 - 1.0, z0 + 268.0, 5.0)
    f.box("cab_roof", "white", lx, ly, z0 + 262.0, z0 + 288.0, 400.0, 360.0)
    f.box("cab_valance", accent_mk, lx, ly - side * 184.0, z0 + 238.0, z0 + 268.0, 400.0, 10.0)
    for ox in (-196.0, 196.0):
        f.box("cab_valance_side", accent_mk, lx + ox, ly, z0 + 238.0, z0 + 268.0, 10.0, 360.0)
    f.box("cab_neon", "glowwarm", lx, ly - side * 190.0, z0 + 232.0, z0 + 238.0, 396.0, 4.0)
    # Curtains: a full back panel and half-length side panels (front stays open to the pool).
    f.box("cab_curtain_back", accent_mk, lx, ly + side * 150.0, z0 + 40.0, z0 + 240.0, 340.0, 8.0)
    for ox in (-170.0, 170.0):
        f.box("cab_curtain_side", accent_mk, lx + ox, ly + side * 60.0, z0 + 40.0, z0 + 240.0, 8.0, 180.0)
    f.box("cab_bed_base", "blackmetal", lx, ly, z0, z0 + 30.0, 300.0, 240.0)
    f.box("cab_bed_pad", "cream", lx, ly, z0 + 30.0, z0 + 48.0, 290.0, 230.0)
    f.rod("cab_bolster", accent_mk, lx, ly + side * 85.0, z0 + 54.0, 260.0, 9.0, pitch=90.0)
    for ox in (-80.0, 80.0):
        f.box("cab_pillow", "cream", lx + ox, ly + side * 55.0, z0 + 48.0, z0 + 62.0, 70.0, 110.0)
    bump("cabanas")


# ------------------------------------------------------------------ windows and doors
def window_x(f, face_lx, s, ly_c, z0, z1, w, glass_mk):
    """A window on a face running along ly at lx=face_lx, facing s*lx (+1 pool/forecourt side,
    -1 back side): glass bedded 2 cm into the wall and proud of it, black side frames and
    mullion proud of the glass, a stone sill and header. No face is coplanar with the wall."""
    f.box("win_glass", glass_mk, face_lx + s * 3.0, ly_c, z0, z1, 10.0, w)
    f.box("win_sill", "stonewhite", face_lx + s * 7.0, ly_c, z0 - 14.0, z0, 20.0, w + 26.0)
    f.box("win_head", "stonewhite", face_lx + s * 6.0, ly_c, z1, z1 + 12.0, 16.0, w + 26.0)
    for sy in (-1.0, 1.0):
        f.box("win_side", "blackmetal", face_lx + s * 5.0, ly_c + sy * w / 2.0, z0 - 4.0, z1 + 4.0, 14.0, 16.0)
    f.box("win_mull", "blackmetal", face_lx + s * 6.0, ly_c, z0, z1, 12.0, 8.0)
    bump("windows")


def window_y(f, face_ly, s, lx_c, z0, z1, w, glass_mk):
    """A window on a face running along lx at ly=face_ly, facing s*ly. See window_x."""
    f.box("win_glass", glass_mk, lx_c, face_ly + s * 3.0, z0, z1, w, 10.0)
    f.box("win_sill", "stonewhite", lx_c, face_ly + s * 7.0, z0 - 14.0, z0, w + 26.0, 20.0)
    f.box("win_head", "stonewhite", lx_c, face_ly + s * 6.0, z1, z1 + 12.0, w + 26.0, 16.0)
    for sx in (-1.0, 1.0):
        f.box("win_side", "blackmetal", lx_c + sx * w / 2.0, face_ly + s * 5.0, z0 - 4.0, z1 + 4.0, 16.0, 14.0)
    f.box("win_mull", "blackmetal", lx_c, face_ly + s * 6.0, z0, z1, 8.0, 12.0)
    bump("windows")


def door_x(f, face_lx, s, ly_c, w=340.0, z1=290.0):
    """A glazed double door on an lx face: dark glass panels, steel pull handles, a stone
    threshold step on the deck side."""
    f.box("door_glass", "intdark", face_lx + s * 3.0, ly_c, 6.0, z1, 10.0, w)
    f.box("door_mull", "blackmetal", face_lx + s * 6.0, ly_c, 6.0, z1, 12.0, 10.0)
    for sy in (-1.0, 1.0):
        f.box("door_frame", "blackmetal", face_lx + s * 5.0, ly_c + sy * w / 2.0, 2.0, z1 + 6.0, 14.0, 18.0)
        f.cyl("door_handle", "steel", face_lx + s * 10.0, ly_c + sy * 32.0, 95.0, 130.0, 3.0)   # bedded 1 cm into the glass face
    f.box("door_head", "stonewhite", face_lx + s * 6.0, ly_c, z1, z1 + 14.0, 16.0, w + 30.0)
    f.box("door_step", "stone", face_lx + s * 130.0, ly_c, 0.0, 10.0, 260.0, w + 90.0)
    bump("doors")


def glass_for(i):
    """Lit-room variety: every third window is warm-lit glass, the rest clear."""
    return "warmglass" if i % 3 == 0 else "glass"


# ------------------------------------------------------------------ the buildings
def back_block(f, name, accent_mk, neon_mk):
    """The stepped three-tier back block (lx -2050..-1550, ly +-1800), front facing +lx (the pool)."""
    f.box("bk_t1", "white", -1800.0, 0.0, 0.0, 1020.0, 500.0, 3600.0)
    f.box("bk_t1_cornice", "stonewhite", -1800.0, 0.0, 1020.0, 1056.0, 560.0, 3660.0)
    f.box("bk_t2", "white", -1850.0, 0.0, 1056.0, 1396.0, 400.0, 2700.0)
    f.box("bk_t2_cornice", "stonewhite", -1850.0, 0.0, 1396.0, 1428.0, 460.0, 2760.0)
    f.box("bk_t3", "white", -1900.0, 0.0, 1428.0, 1732.0, 300.0, 1800.0)
    f.box("bk_t3_cornice", "stonewhite", -1900.0, 0.0, 1732.0, 1760.0, 360.0, 1920.0)
    # Streamline speed-lines and a neon trim line on the pool face, and the centre fin spine.
    for z0 in (330.0, 670.0):
        f.box("bk_speed", accent_mk, -1544.0, 0.0, z0, z0 + 18.0, 12.0, 3600.0)
    f.box("bk_neon", neon_mk, -1546.0, 0.0, 1002.0, 1020.0, 16.0, 3600.0)
    # Centre fin spine above the name panel (it starts at the panel top, so it never
    # crosses the sign text; it does divide the centre tier-1 window, deco-fashion).
    f.box("bk_spine", accent_mk, -1540.0, 0.0, 446.0, 1002.0, 20.0, 80.0)
    # Rounded front corners: white cylinders centred on the tier-1 corners.
    for sy in (-1.0, 1.0):
        f.cyl("bk_corner", "white", -1550.0, sy * 1800.0, 0.0, 1020.0, 48.0)
    # Sunburst fins on the tier-3 roof with neon caps, and two roof vents behind them.
    for (ly_c, top) in ((-220.0, 2010.0), (0.0, 2080.0), (220.0, 2010.0)):
        f.box("bk_fin", "white", -1850.0, ly_c, 1760.0, top, 120.0, 70.0)
        f.box("bk_fin_cap", neon_mk, -1850.0, ly_c, top, top + 14.0, 140.0, 90.0)
    for ly_c in (-600.0, 600.0):
        f.box("bk_vent", "darkmetal", -1980.0, ly_c, 1760.0, 1835.0, 140.0, 200.0)
        f.box("bk_vent_cap", "blackmetal", -1980.0, ly_c, 1835.0, 1849.0, 160.0, 220.0)
    # Front (pool) face windows: tall ground bays, two upper rows; tier 2 and tier 3 fronts.
    for i, ly_c in enumerate((-1500.0, -950.0, -450.0, 450.0, 950.0, 1500.0)):
        window_x(f, -1550.0, 1.0, ly_c, 30.0, 290.0, 380.0, glass_for(i))
    for i, ly_c in enumerate((-1600.0, -1200.0, -800.0, -400.0, 400.0, 800.0, 1200.0, 1600.0)):
        window_x(f, -1550.0, 1.0, ly_c, 460.0, 620.0, 240.0, glass_for(i))
    for i, ly_c in enumerate((-1600.0, -1200.0, -800.0, -400.0, 0.0, 400.0, 800.0, 1200.0, 1600.0)):
        window_x(f, -1550.0, 1.0, ly_c, 800.0, 960.0, 240.0, glass_for(i))
    for i, ly_c in enumerate((-1200.0, -800.0, -400.0, 0.0, 400.0, 800.0, 1200.0)):
        window_x(f, -1650.0, 1.0, ly_c, 1120.0, 1240.0, 200.0, glass_for(i))
    for i, ly_c in enumerate((-720.0, -360.0, 0.0, 360.0, 720.0)):
        window_x(f, -1750.0, 1.0, ly_c, 1480.0, 1600.0, 180.0, glass_for(i))
    # Back face: a door and two window rows for the street behind. The back face is flush
    # with the site edge, so a stone landing on the grass (top local z -4) takes its step.
    f.box("back_landing", "stone", -2185.0, 0.0, -4.0, 0.0, 300.0, 560.0)
    door_x(f, -2050.0, -1.0, 0.0)
    for i, ly_c in enumerate((-1600.0, -800.0, 0.0, 800.0, 1600.0)):
        window_x(f, -2050.0, -1.0, ly_c, 460.0, 620.0, 240.0, glass_for(i + 1))
        window_x(f, -2050.0, -1.0, ly_c, 800.0, 960.0, 240.0, glass_for(i))
    for i, ly_c in enumerate((-1200.0, -600.0, 600.0, 1200.0)):
        window_x(f, -2050.0, -1.0, ly_c, 60.0, 260.0, 260.0, glass_for(i))
    # Side faces (the short ends): one upper window each, above the wing roofs (the lower
    # floor there is inside the adjoining wing, so no window is dressed on it); the stepped
    # tier-2 and tier-3 side faces over the courtyard get one window each too.
    for s in (-1.0, 1.0):
        window_y(f, s * 1800.0, s, -1800.0, 800.0, 960.0, 200.0, "warmglass")
        window_y(f, s * 1350.0, s, -1850.0, 1120.0, 1240.0, 200.0, "glass")
        window_y(f, s * 900.0, s, -1900.0, 1480.0, 1600.0, 180.0, "warmglass")
    # Entrance: double doors under a marquee, name panel above it on the pool face.
    door_x(f, -1550.0, 1.0, 0.0)
    f.box("marquee", "white", -1400.0, 0.0, 298.0, 326.0, 300.0, 1150.0)
    f.box("marquee_neon", neon_mk, -1244.0, 0.0, 302.0, 322.0, 12.0, 1150.0)
    f.box("marquee_glow", "glowwarm", -1400.0, 0.0, 292.0, 298.0, 260.0, 1000.0)
    for sy in (-480.0, 480.0):
        # Tie rods above the marquee slab, with drop links down to its front top edge.
        f.rod("marquee_rod", "steel", -1400.0, sy, 340.0, 300.0, 4.0, pitch=90.0)
        f.cyl("marquee_link", "steel", -1260.0, sy, 326.0, 344.0, 3.0)
    f.box("sign_panel", "black", -1544.0, 0.0, 350.0, 440.0, 12.0, 1250.0)
    f.box("sign_panel_trim", "stonewhite", -1542.0, 0.0, 344.0, 350.0, 16.0, 1290.0)
    f.box("sign_panel_trim", "stonewhite", -1542.0, 0.0, 440.0, 446.0, 16.0, 1290.0)   # meets the fin spine above
    f.text("hotel_sign", name, -1532.0, 0.0, 395.0, 52.0, (255, 226, 180))
    f.light("entry_light", -1300.0, 0.0, 270.0, 500.0, 1600.0, (255, 205, 150))
    bump("back blocks")


def wing(f, side, accent_mk, neon_mk):
    """One side wing (ly side*1800..side*2450, lx -2050..450) with a stepped porthole tower
    at its front (forecourt) end. side=+1 is the +ly wing."""
    cy = side * 2125.0
    f.box("wg_body", "white", -800.0, cy, 0.0, 680.0, 2500.0, 650.0)
    f.box("wg_cornice", "stonewhite", -800.0, cy, 680.0, 712.0, 2560.0, 710.0)
    f.box("wg_roof", "roofdark", -800.0, cy, 712.0, 722.0, 2380.0, 560.0)
    # Parapet ring on the roof slab.
    for oy in (-268.0, 268.0):
        f.box("wg_parapet", "white", -800.0, cy + oy, 722.0, 782.0, 2380.0, 24.0)
    for ox in (-1978.0, 378.0):
        f.box("wg_parapet", "white", ox, cy, 722.0, 782.0, 24.0, 512.0)
    # Speed-line and neon bands on the pool (inner) face.
    f.box("wg_speed", accent_mk, -800.0, side * 1794.0, 330.0, 348.0, 2400.0, 12.0)
    f.box("wg_neon", neon_mk, -800.0, side * 1792.0, 656.0, 672.0, 2400.0, 16.0)
    # Rounded front corners.
    f.cyl("wg_corner", "white", 450.0, side * 1800.0, 0.0, 680.0, 48.0)
    f.cyl("wg_corner", "white", 450.0, side * 2450.0, 0.0, 680.0, 48.0)
    # Roof vents with louvred fronts.
    for vx in (-1600.0, -900.0):
        f.box("wg_vent", "darkmetal", vx, cy, 722.0, 792.0, 220.0, 160.0)
        f.box("wg_vent_cap", "blackmetal", vx, cy, 792.0, 804.0, 240.0, 180.0)
        for dz in (738.0, 756.0, 774.0):
            f.box("wg_louvre", "black", vx + 114.0, cy, dz, dz + 8.0, 8.0, 130.0)
    # Inner (pool) and outer face windows, two floors.
    for i, lx_c in enumerate((-1700.0, -1200.0, -700.0, -200.0)):
        window_y(f, side * 1800.0, -side, lx_c, 120.0, 300.0, 280.0, glass_for(i))
        window_y(f, side * 1800.0, -side, lx_c, 420.0, 580.0, 280.0, glass_for(i + 1))
        window_y(f, side * 2450.0, side, lx_c, 120.0, 300.0, 280.0, glass_for(i + 2))
        window_y(f, side * 2450.0, side, lx_c, 420.0, 580.0, 280.0, glass_for(i))
    # Front (forecourt) face: a door, small ground windows, upper windows.
    door_x(f, 450.0, 1.0, cy, w=300.0, z1=280.0)
    for i, off in enumerate((-210.0, 210.0)):
        window_x(f, 450.0, 1.0, cy + off, 120.0, 260.0, 120.0, glass_for(i))
    for i, off in enumerate((-170.0, 170.0)):
        window_x(f, 450.0, 1.0, cy + off, 430.0, 580.0, 180.0, glass_for(i + 1))
    # Stepped front tower with a porthole and windows on three faces.
    f.box("wg_tower", "white", 150.0, cy, 680.0, 1020.0, 600.0, 650.0)
    f.box("wg_tower_cornice", "stonewhite", 150.0, cy, 1020.0, 1052.0, 660.0, 710.0)
    f.box("wg_tower_roof", "roofdark", 150.0, cy, 1052.0, 1062.0, 520.0, 560.0)
    f.box("wg_tower_vent", "darkmetal", 60.0, cy, 1062.0, 1130.0, 180.0, 140.0)
    f.rod("port_ring", "blackmetal", 458.0, cy, 850.0, 16.0, 58.0, pitch=90.0)
    f.rod("port_glass", "tealglass", 460.0, cy, 850.0, 20.0, 42.0, pitch=90.0)
    f.rod("port_glow", "glowwarm", 470.0, cy, 850.0, 5.0, 24.0, pitch=90.0)   # front face clears the glass by 2.5 cm
    for i, off in enumerate((-190.0, 190.0)):
        window_x(f, 450.0, 1.0, cy + off, 760.0, 920.0, 170.0, glass_for(i))
    window_y(f, side * 1800.0, -side, 150.0, 760.0, 920.0, 220.0, "warmglass")
    bump("wings")


# ------------------------------------------------------------------ pool, bar, courtyard
def build_pool(f):
    """The raised courtyard pool (lx -1100..1100, ly +-920): deck, walls, butt-jointed
    coping, open water, a waterline glow strip, ladder, entry tread and side steps."""
    f.box("pool_deck", "pavers", -125.0, 0.0, 0.0, 6.0, 2450.0, 3500.0)
    # Deck border bands on the deck top (different height, never coplanar with the field).
    f.box("deck_band", "paveband", 1082.0, 0.0, 6.0, 9.0, 36.0, 3500.0)
    f.box("deck_band", "paveband", -1332.0, 0.0, 6.0, 9.0, 36.0, 3500.0)
    for s in (-1.0, 1.0):
        f.box("deck_band", "paveband", -125.0, s * 1742.0, 6.0, 9.0, 2378.0, 36.0)
    # Basin floor (buried under the deck slab), walls, coping strips butted at the corners.
    f.box("pool_floor", "stonewhite", 0.0, 0.0, -24.0, 0.0, 2200.0, 1840.0)
    for s in (-1.0, 1.0):
        f.box("pool_wall", "stone", s * 1055.0, 0.0, 0.0, 38.0, 90.0, 1840.0)
        f.box("pool_wall", "stone", 0.0, s * 875.0, 0.0, 38.0, 2020.0, 90.0)
        f.box("pool_coping", "stonewhite", s * 1055.0, 0.0, 38.0, 52.0, 150.0, 1960.0)
        f.box("pool_coping", "stonewhite", 0.0, s * 875.0, 38.0, 52.0, 1870.0, 150.0)
    f.box("pool_water", "water", 0.0, 0.0, 18.0, 30.0, 2020.0, 1660.0)
    # Glowing waterline strips bedded into the inner wall faces, just over the water.
    for s in (-1.0, 1.0):
        f.box("pool_glowline", "glowcool", s * 1006.0, 0.0, 25.0, 31.0, 8.0, 1600.0)
        f.box("pool_glowline", "glowcool", 0.0, s * 826.0, 25.0, 31.0, 2004.0, 8.0)
    # Entry tread just inside the front wall and a steel ladder at the back wall.
    f.box("pool_tread", "stonewhite", 955.0, 560.0, 22.0, 36.0, 110.0, 420.0)
    for oy in (-478.0, -422.0):
        f.cyl("lad_rail", "steel", -985.0, oy, 6.0, 66.0, 3.5)
    for rz in (20.0, 32.0, 44.0):
        f.rod("lad_rung", "steel", -985.0, -450.0, rz, 56.0, 3.0, roll=90.0)
    # Entry steps up the +ly side wall with a steel handrail.
    f.box("pool_step", "stone", 700.0, 1005.0, 6.0, 38.0, 420.0, 110.0)
    f.box("pool_step", "stone", 700.0, 1115.0, 6.0, 22.0, 420.0, 110.0)
    f.cyl("rail_post", "steel", 700.0, 975.0, 38.0, 98.0, 3.5)
    f.cyl("rail_post", "steel", 700.0, 1175.0, 6.0, 98.0, 3.5)
    f.rod("rail_top", "steel", 700.0, 1075.0, 98.0, 220.0, 3.5, roll=90.0)
    # Deck uplights at the four deck corners (all four sit on the deck field, top z 6).
    for ox in (-1250.0, 1000.0):
        for oy in (-1600.0, 1600.0):
            f.cyl("pool_uplight", "glowwarm", ox, oy, 5.0, 11.0, 12.0)
    f.light("pool_light", 0.0, 0.0, 300.0, 800.0, 2400.0, (150, 200, 255))
    bump("pools")


def build_pool_bar(f, neon_mk):
    """The poolside bar pavilion at the pool's front end (lx 1070..1830): canopy, panelled
    counter facing the water, submerged swim-up stools, back bar with lit shelves."""
    zf = 5.0   # forecourt slab top the bar stands on
    for oy in (-720.0, 720.0):
        f.cyl("bar_post", "steel", 1720.0, oy, 0.0, 322.0, 7.0)
    for oy in (-780.0, 780.0):   # front posts stand clear of the counter top (ly +-740)
        f.cyl("bar_post", "steel", 1180.0, oy, 0.0, 322.0, 7.0)
    f.box("bar_canopy", "white", 1450.0, 0.0, 322.0, 350.0, 760.0, 1620.0)
    f.box("bar_canopy_glow", "glowwarm", 1450.0, 0.0, 316.0, 322.0, 700.0, 1500.0)
    f.box("bar_neon", neon_mk, 1064.0, 0.0, 328.0, 344.0, 12.0, 1620.0)
    for s in (-1.0, 1.0):
        f.box("bar_neon", neon_mk, 1450.0, s * 816.0, 328.0, 344.0, 760.0, 12.0)
    # Back bar: black panel, stone cap butted to the canopy underside, three lit shelves.
    f.box("bar_back", "black", 1695.0, 0.0, zf, 315.0, 30.0, 1300.0)
    f.box("bar_back_cap", "stonewhite", 1695.0, 0.0, 315.0, 322.0, 70.0, 1380.0)
    f.box("bar_back_glow", "glowwarm", 1676.0, 0.0, 268.0, 278.0, 8.0, 1180.0)
    for si, sz in enumerate((95.0, 155.0, 215.0)):
        f.box(f"bar_shelf_{si}", "stonewhite", 1638.0, 0.0, sz, sz + 6.0, 95.0, 1180.0)
        for k in range(9):
            mk = ("bottle", "glass", "counterglow")[(si + k) % 3]
            h = 28.0 + ((si * 9 + k) % 4) * 4.0
            f.cyl("bar_bottle", mk, 1638.0, -500.0 + k * 125.0, sz + 5.0, sz + 5.0 + h, 4.5)
    # Counter: three stone panels with shadow joints, a pale top, neon under-lip, foot rail.
    for ly_c in (-470.0, 0.0, 470.0):
        f.box("bar_panel", "stone", 1120.0, ly_c, zf, 112.0, 110.0, 440.0)
    f.box("bar_top", "stonewhite", 1120.0, 0.0, 112.0, 124.0, 180.0, 1480.0)
    f.rod("bar_top_rail", "brass", 1045.0, 0.0, 126.0, 1400.0, 3.0, roll=90.0)   # bedded 1 cm into the top edge
    f.box("bar_neon_strip", neon_mk, 1063.0, 0.0, 100.0, 110.0, 10.0, 1400.0)
    f.rod("bar_footrail", "brass", 1015.0, 0.0, 64.0, 1250.0, 4.0, roll=90.0)
    for oy in (-520.0, 520.0):
        f.rod("bar_rail_arm", "steel", 1045.0, oy, 64.0, 70.0, 3.5, pitch=90.0)
    # Bartender standing strip behind the counter and four submerged swim-up stools.
    f.box("bar_stand", "stone", 1400.0, 0.0, zf, zf + 8.0, 500.0, 1400.0)
    for oy in (-510.0, -170.0, 170.0, 510.0):
        f.cyl("bar_stool_drum", "stone", 815.0, oy, 0.0, 28.0, 26.0)
        f.cyl("bar_stool_top", "stonewhite", 815.0, oy, 28.0, 35.0, 31.0)
    # Pendant glows over the counter, hanging from the canopy glow panel.
    for oy in (-420.0, 0.0, 420.0):
        f.cyl("bar_pendant_wire", "black", 1120.0, oy, 285.0, 316.0, 1.3)
        f.ell("bar_pendant", "bulb", 1120.0, oy, 272.0, 10.0, 10.0, 13.0)
    f.text("bar_sign", "POOL BAR", 1668.0, 0.0, 292.0, 42.0, (255, 220, 170), yaw=180.0)
    f.light("bar_light", 1350.0, 0.0, 270.0, 700.0, 1900.0, (255, 190, 120))
    bump("pool bars")


def build_courtyard(f, rng, accent_mk, neon_mk):
    """Sun decks: lounger rows and cabanas on the side decks, planters, hedges, festoons."""
    canvases = [accent_mk, "cream", "navy", "sage"]
    n_canvas = [0]
    for side in (-1.0, 1.0):
        yaw = -90.0 * side   # lounger local +lx (feet) toward the pool
        for i, lx_c in enumerate((-800.0, -380.0, 40.0, 460.0)):
            lounger(f, lx_c, side * 1280.0, 6.0, yaw, accent_mk)
            if i in (1, 3):
                side_table(f, lx_c + 210.0, side * 1280.0, 6.0)
            if i in (0, 2):
                umbrella(f, lx_c + 210.0, side * 1550.0, 6.0, canvases[n_canvas[0] % len(canvases)])
                n_canvas[0] += 1
        cabana(f, 880.0, side * 1380.0, side, accent_mk)
        hedge_run(f, -800.0, side * 1690.0, 6.0, 1200.0)   # fully on the deck field, clear of its border band
        # Round planters: palms at the pool corners, shrubs by the back walk.
        planter_palm(f, rng, -1220.0, side * 1450.0, 6.0)
        planter_palm(f, rng, 1280.0, side * 1450.0, 5.0)
        planter_shrub(f, rng, -1200.0, side * 600.0, 6.0)
    # Festoon poles at the deck corners and strings along both sides and across the back.
    poles = [(-1150.0, -1650.0), (-1150.0, 1650.0), (1250.0, -1650.0), (1250.0, 1650.0)]
    for (px, py) in poles:
        f.cyl("fest_pole", "blackmetal", px, py, 0.0, 348.0, 5.0)
        f.box("fest_cap", "bulb", px, py, 345.0, 355.0, 11.0, 11.0)   # bedded into the pole top
    festoon(f, -1150.0, -1650.0, 1250.0, -1650.0, 348.0)
    festoon(f, -1150.0, 1650.0, 1250.0, 1650.0, 348.0)
    festoon(f, -1150.0, -1650.0, -1150.0, 1650.0, 348.0)
    bump("courtyards")


def build_forecourt(f, rng, name, accent_mk, neon_mk):
    """The front court (lx 1100..2050): paving, entry drive, walkway bands, bollards, and
    two name pylons with planted bases flanking the entry."""
    f.box("fore_pave", "pavers", 1480.0, 0.0, 0.0, 5.0, 760.0, 3500.0)
    f.box("fore_drive", "concrete", 1955.0, 0.0, 0.0, 9.0, 190.0, SITE_LY)
    for s in (-1.0, 1.0):
        f.box("fore_walk_band", "paveband", 1480.0, s * 1030.0, 5.0, 8.0, 760.0, 60.0)
        for lx_c in (1200.0, 1500.0, 1800.0):
            bollard(f, lx_c, s * 880.0, 5.0)
        planter_palm(f, rng, 1580.0, s * 2050.0, 0.0)   # clear of the pylon base (lx 1750..2050)
        planter_shrub(f, rng, 1600.0, s * 1550.0, 5.0)
    for s in (-1.0, 1.0):
        py = s * 2100.0
        f.box("pylon_base", "stone", 1900.0, py, 0.0, 40.0, 300.0, 1040.0)
        f.box("pylon_soil", "soil", 1900.0, py, 40.0, 48.0, 260.0, 1000.0)
        f.box("pylon", "white", 1900.0, py, 48.0, 560.0, 70.0, 850.0)
        f.box("pylon_panel", accent_mk, 1939.0, py, 95.0, 505.0, 8.0, 760.0)
        f.box("pylon_neon", neon_mk, 1900.0, py + s * 432.0, 60.0, 540.0, 90.0, 10.0)
        f.box("pylon_cap", "stonewhite", 1900.0, py, 560.0, 592.0, 120.0, 920.0)
        f.box("pylon_cap_neon", neon_mk, 1900.0, py, 592.0, 604.0, 132.0, 940.0)
        f.text("pylon_sign", name, 1948.0, py, 300.0, 44.0, (32, 30, 28))
        for off in (-300.0, 300.0):
            f.ell("pylon_shrub", "shrub", 1900.0, py + off, 88.0, 55.0, 55.0, 40.0)
        f.ell("pylon_uplight", "glowcool", 2095.0, py, 2.0, 28.0, 28.0, 6.0)   # on the grass apron (top local z -4)
    f.light("fore_light", 1700.0, 0.0, 320.0, 600.0, 2000.0, (255, 200, 140))
    bump("forecourts")


def build_hotel(b, cx, cy, yaw, gz, foot, name, accent_mk, neon_mk, rng):
    """Pad + the whole hotel on its site frame (local lx to the forecourt, ly to the left)."""
    # Pad: grass apron and paved site carried down to the lowest traced ground (foot).
    f = Frame(b, cx, cy, gz, yaw)
    base = foot - gz
    f.box("grass_under", "soil", 0.0, 0.0, base, 4.0, 2 * APRON_LX, 2 * APRON_LY)
    f.box("grass_top", "grass", 0.0, 0.0, 4.0, 12.0, 2 * APRON_LX, 2 * APRON_LY)
    f.box("pad_body", "soil", 0.0, 0.0, base, 10.0, SITE_LX, SITE_LY)
    f.box("pad_top", "pavers", 0.0, 0.0, 10.0, 16.0, SITE_LX, SITE_LY)
    # Paving border bands on the pad top (front band split at the entry drive, ly +-750).
    f.box("pad_band", "paveband", -SITE_LX / 2.0 + 60.0, 0.0, 16.0, 19.0, 40.0, SITE_LY - 80.0)
    for s in (-1.0, 1.0):
        # Side bands butt the front/back bands' inner edges (no overlapping corner tops).
        f.box("pad_band", "paveband", 0.0, s * (SITE_LY / 2.0 - 60.0), 16.0, 19.0, SITE_LX - 160.0, 40.0)
        f.box("pad_band", "paveband", SITE_LX / 2.0 - 60.0, s * 1650.0, 16.0, 19.0, 40.0, 1800.0)
    # Kerb ring round the site (front split at the entry), standing proud of the pad top.
    f.box("kerb_back", "kerb", -SITE_LX / 2.0 + 15.0, 0.0, base, 31.0, 30.0, SITE_LY)
    for s in (-1.0, 1.0):
        # Side kerbs butt the front/back kerbs' inner faces (no overlapping corner tops).
        f.box("kerb_side", "kerb", 0.0, s * (SITE_LY / 2.0 - 15.0), base, 31.0, SITE_LX - 60.0, 30.0)
        f.box("kerb_front", "kerb", SITE_LX / 2.0 - 15.0, s * 1650.0, base, 31.0, 30.0, 1800.0)
    # The hotel stands on the pad top.
    h = Frame(b, cx, cy, gz + 16.0, yaw)
    back_block(h, name, accent_mk, neon_mk)
    wing(h, 1.0, accent_mk, neon_mk)
    wing(h, -1.0, accent_mk, neon_mk)
    build_pool(h)
    build_pool_bar(h, neon_mk)
    build_courtyard(h, rng, accent_mk, neon_mk)
    build_forecourt(h, rng, name, accent_mk, neon_mk)
    bump("hotels")


# ------------------------------------------------------------------ site search
def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(cx, cy, tx, ty):
    """The cardinal yaw whose +lx (the forecourt/front) faces the district centre, the
    r3_resort convention: 0 east, 90 north, 180 west, -90 south."""
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def hotel_names(i):
    return HOTEL_NAMES[i % len(HOTEL_NAMES)], ACCENTS[i % len(ACCENTS)]


def try_block(batch, clear, block, theme, centre, name, accent_mk, neon_mk):
    """Try the block centre as a hotel site. Returns the hotel centre or None."""
    cx, cy = block_centre(block)
    yaw = front_yaw(cx, cy, centre[0], centre[1])
    # Apron half-extents in world axes (cardinal yaw swaps lx/ly at 90/-90).
    if yaw in (90.0, -90.0):
        hx, hy = APRON_LY, APRON_LX
    else:
        hx, hy = APRON_LX, APRON_LY
    x0, x1, y0, y1 = OP.block(block)
    if cx - hx < x0 + OP.EDGE_KEEP - 1.0 or cx + hx > x1 - OP.EDGE_KEEP + 1.0 \
            or cy - hy < y0 + OP.EDGE_KEEP - 1.0 or cy + hy > y1 - OP.EDGE_KEEP + 1.0:
        log(f"skip {block} ({theme}): apron does not fit inside the block's buildable square")
        return None
    for (qx, qy) in ((cx, cy), (cx - hx, cy - hy), (cx + hx, cy - hy), (cx - hx, cy + hy), (cx + hx, cy + hy)):
        if keepout(qx, qy):
            log(f"skip {block} ({theme}): inside the River Walk keep-out")
            return None
    zs = []
    mn = mx = None
    for lx in (-APRON_LX, -1150.0, 0.0, 1150.0, APRON_LX):
        for ly in (-APRON_LY, -1400.0, 0.0, 1400.0, APRON_LY):
            qx, qy = rel(cx, cy, yaw, lx, ly)
            z = land(clear, qx, qy)
            if z is None:
                log(f"skip {block} ({theme}): no dry land at ({qx:.0f}, {qy:.0f})")
                return None
            zs.append(z)
            mn = z if mn is None else min(mn, z)
            mx = z if mx is None else max(mx, z)
            if mx - mn > FLAT_TOL:
                log(f"skip {block} ({theme}): ground varies {mx - mn:.0f} cm over limit {FLAT_TOL:.0f}")
                return None
    gz = max(zs)
    foot = min(zs) - 60.0
    if not clear.is_clear(cx - hx, cx + hx, cy - hy, cy + hy, foot, gz + CLAIM_TOP,
                          what=f"hotel {block} ({theme})"):
        return None
    rng = random.Random(OP.seed("padpx-" + block))
    local = Batch()
    snap = dict(COUNT)
    try:
        build_hotel(local, cx, cy, yaw, gz, foot, name, accent_mk, neon_mk, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"hotel FAILED on {block} ({theme}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - hx, cx + hx, cy - hy, cy + hy, foot, gz + CLAIM_TOP)
    batch.merge(local)
    log(f"built '{name}' on {block} ({theme}) at ({cx:.0f}, {cy:.0f}) yaw {yaw:.0f}, pad top {gz + 16.0:.0f}")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    build_materials()
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (block, theme, cx, cy)

    sources = []
    for theme in ("resort", "strip", "uptown", "fashion"):
        centre = DP.DISTRICTS[theme]["centre"]
        blocks = DP.theme_blocks(theme)
        # Outer edge blocks first: the ones a district builder most often left empty.
        order = sorted(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                                         block_centre(bl)[1] - centre[1]),
                       reverse=True)
        sources.append((theme, centre, order))

    for theme, centre, order in sources:
        if len(built) >= MAX_HOTELS:
            break
        for block in order:
            if len(built) >= MAX_HOTELS:
                break
            name, (accent_mk, neon_mk) = hotel_names(len(built))
            at = try_block(batch, clear, block, theme, centre, name, accent_mk, neon_mk)
            if at is not None:
                built.append((block, theme, at[0], at[1]))
            else:
                SKIPPED.append(f"{block} ({theme})")

    batch.flush()
    log(f"hotels built: {len(built)}/{MAX_HOTELS} " +
        (", ".join(f"{b} ({t})" for b, t, _, _ in built) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if not built:
        log("WARNING: no clear flat site passed every check this run; nothing was built")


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
