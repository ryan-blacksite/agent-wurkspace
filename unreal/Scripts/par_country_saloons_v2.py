"""par_country_saloons_v2 (job 1012): country saloons (office swarm, paradise layer 13).

SWARM.md job table, row 1012, word for word:
"| 1012 | `par_country_saloons_v2` | Country saloons (requeued): dance-hall saloons with a wooden floor,
a stage and a long bar | `pcs2x_` | `City/Paradise/CountrySaloons2` |  | open |"

The earlier row 987 (prefix pcsx_) failed with a claim only and nothing was handed in, so this is the
requeued job under a new id and prefix; there is no earlier script to start from (checked main and the
old claim branch).

Governing text: this row is in "layer 13" (the 30 Paradise hangout rows 1012-1041, added Dec 14), which
inherits the Paradise hangout rules stated for the layers before it (SWARM.md, e.g. "Passes on 825-917
and paradise layer 11 (918-958, Dec 14)"): "add-only hangouts for every family: own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that finds
nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of
every earlier job's pieces and every boat lane. Every merge gate and RULES.md rule holds. No final pass."
Plus RULES.md "City build-out rules (Dec 11)": additions only, destroy only your own prefix at the
start, and the look rule from SWARM.md "City build-out" (whites, light and mid greys, glass, brushed and
dark metal, no browns, real proportions, invented names) - the wooden floor and the stage boards the job
row asks for are the one wood surface; every other surface stays stone, metal, glass, leather or brass.

What it builds (label prefix pcs2x_, folder City/Paradise/CountrySaloons2; engine shapes and existing
project materials only, no new assets, nothing hidden, nothing saved):
- Up to three country saloons, one per district, tried in order: the neighborhoods (ring 1
  `southwest`), the Estates (`estates`), Old Town (`oldtown`), Lakeside (`lakeside`). Each goes on the
  first block whose interior fits a clear flat footprint (land traced with `clear.ground()` at nine
  points, clear of every earlier job's pieces, inside the block by `outskirts_plan.EDGE_KEEP`, never in
  bay water). A saloon is 22.0 x 23.7 m (hall plus porch) or an 18.0 x 19.9 m compact one if the full
  size does not fit; at most one saloon per block.
- Each saloon is a dance hall: a white board-and-batten and stone pavilion on a stone plinth (closing
  the low side of any fall), with a tall glass front on a porch, a western false front carrying the lit
  invented-name sign and a brass lone star, and a parapet roof.
- Inside: a wooden board floor with a raised wooden dance floor (individual staggered pale-timber
  boards, brass border and a brass lone-star inlay); a live band stage across the back with a slatted
  timber backdrop, a lit band-name sign, a full drum kit, an upright bass, a banjo, a guitar on a stand,
  a fiddle, microphone stands, monitors, amps, speaker stacks and a lit stage truss; a long
  stone-topped bar down one side with a brass foot rail, stools, taps and glasses, and a back-bar with
  mirror panels, three lit bottle shelves and pendant globes; leather booths down the other side;
  round high tables with stools; a cast-iron stove with a flue and two club chairs; a billiard table
  under its lamp; brass wagon-wheel chandeliers over the dance floor and the bar; ceiling fans; an
  upright piano beside the stage.
- On the porch: a timber deck, posts and a slatted porch roof, a front rail with balusters (centre
  walkway open), two benches, planters with shrubs, a brass hitching rail with a stone trough, lanterns
  flanking the swinging doors and festoon lights under the roof.
Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and material); the few
real point lights cast no shadows and are capped; bulbs, glow strips, shelves and signs are emissive.
No people, no real brands, invented names only.

Run in the live editor (PC session only, after the districts it sits between):
    py "Scripts/par_country_saloons_v2.py"
Log: par_country_saloons_v2.txt next to this script. Safe to re-run: it loads every material first (a
missing asset stops the run before anything is destroyed), then destroys only pcs2x_ actors and
rebuilds the same saloons on the same blocks.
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

P = "pcs2x_"
FOLDER = "City/Paradise/CountrySaloons2"

SF = "/Game/City/Storefronts/"
SFI = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
PD = "/Game/Bay/ParkDetail/"

# Existing materials only, first choice first. A key with no loadable path stops the run before
# anything is destroyed (RULES checklist item 8). Every path checked under unreal/Content here.
MATS = {
    "render": [SFI + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "render_warm": [SFI + "MI_SF_StoneLight", PL + "M_PLZ_Stone"],
    "stone": [PL + "M_PLZ_Stone", SFI + "MI_SF_Stone"],
    "stone_light": [SFI + "MI_SF_StoneLight", PL + "M_PLZ_Stone"],
    "stone_white": [PL + "M_PLZ_White", SFI + "MI_SF_PaleStone"],
    "pavers": [LX + "M_Lifex_PaverField"],
    "concrete": [PL + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PL + "M_PLZ_Black"],
    "dark_metal": [SFI + "MI_SF_BlackMetal", PL + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PL + "M_PLZ_Steel"],
    "brass": [SFI + "MI_SF_BrassGold", SF + "M_SF_BrassGold"],
    "glass": [SFI + "MI_SF_Glass", SF + "M_SF_Glass"],
    "mirror": [SG + "M_SGN_ReflWhite", SFI + "MI_SF_Glass"],
    "glow_warm": [SG + "M_SGN_GlowWarm", PL + "M_PLZ_Glow"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "litwarm": [RB + "M_RB_LitWarm"],
    "shelf_glow": [LX + "M_Lifex_ShelfGlow", RB + "M_RB_LitWarm"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "candle": [LX + "M_Lifex_Candle"],
    "wire": [LX + "M_Lifex_Wire"],
    "wood_light": [LX + "M_Lifex_WoodLight"],
    "wood_mid": [SFI + "MI_SF_Timber"],
    "fabric_teal": [LX + "M_Lifex_AwningTeal"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_red": [SFI + "MI_SF_AwningRed"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_shrub_a", PL + "M_PLZ_Shrub"],
    "grass": [PD + "MI_ParkX_Grass"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "bottle": [SFI + "MI_SF_Bottle"],
    "table_top": [LX + "M_Lifex_TableTop"],
}
TEXT_MAT = SF + "M_SF_Text"

SALOON_NAMES = ["THE GOLDEN SPUR", "SILVER SADDLE", "THE LONESOME DOVE", "COPPER CREEK SALOON"]
BAND_NAMES = ["THE DUSTY BOOTS", "WILLOW & THE WANDERERS", "THE LONESOME DOVES", "COPPER CREEK BAND"]

PRIMARY = (2200.0, 1750.0, 620.0)    # (hall width ly, hall depth lx, porch depth lx)
COMPACT = (1800.0, 1450.0, 540.0)
MAX_SALOONS = 3
MAX_LIGHTS = 18
WATER_TOL = 5.0

DISTRICT_ORDER = [("neighborhoods", "southwest"), ("estates", "estates"),
                  ("oldtown", "oldtown"), ("lakeside", "lakeside")]
OFFSETS = [(0.0, 0.0), (-1200.0, 0.0), (1200.0, 0.0), (0.0, -1200.0), (0.0, 1200.0),
           (-1200.0, -1200.0), (1200.0, -1200.0), (-1200.0, 1200.0), (1200.0, 1200.0),
           (-1700.0, 0.0), (1700.0, 0.0), (0.0, -1700.0), (0.0, 1700.0)]

LOG = []
COUNT = {}
SKIPPED = []
M = {}
SEQ = {"text": 0, "light": 0}
_capped = [False]
_text_mat = [None]
_sds = [None]
_flagged = set()

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

BLOCKS_INFO = {}       # block -> (x0, x1, y0, y1), set in run()


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before anything is destroyed."""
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
    if not eal.does_asset_exist(TEXT_MAT) or unreal.load_asset(TEXT_MAT) is None:
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    _text_mat[0] = unreal.load_asset(TEXT_MAT)
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def ism_actor(label, mesh, mat, transforms, shadow=True, collide=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_editor_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not collide:
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "wire", "glass", "litwarm", "mirror", "candle", "shelf_glow")


class Batch:
    """Queues instances by (part label, mesh, material key, collide), plus the text signs and lights that go
    with them. flush() makes one ISM actor per queue. A saloon builds into its own Batch, merged only if it
    succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t, collide=True):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk, collide), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, collide=True):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0), collide)

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None, collide=True):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0), collide)

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def seg(self, label, mk, p0, p1, r):
        """A z-up cylinder mesh stretched from world point p0 to world point p1 (festoon wires, star bars)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.2:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, mk, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                        yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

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
        for (label, mesh, mk, collide), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow, collide)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], [], []
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its front is local +x)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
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
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top) unless named *c."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0, collide=True):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll, collide)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, pitch, roll, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def in_block(block, x0, x1, y0, y1, keep=250.0):
    """True when the box is inside its own block, `keep` cm inside the block line."""
    r = BLOCKS_INFO.get(block)
    return (r is not None and x0 >= r[0] + keep and x1 <= r[1] - keep
            and y0 >= r[2] + keep and y1 <= r[3] - keep)


def sample_deck(clear, cx, cy, w, d, yaw, what, max_slope=150.0):
    """Deck top z for a w x d footprint at (cx, cy) turned yaw: 2 cm above the highest of nine ground
    samples (centre, inset corners and edge midpoints), or None (logged) when a sample has no ground,
    sits on water, or the ground varies by more than max_slope. The caller checks and claims the box."""
    zs = []
    pts = [(0.0, 0.0), (-w / 2.0 + 80.0, -d / 2.0 + 80.0), (w / 2.0 - 80.0, -d / 2.0 + 80.0),
           (w / 2.0 - 80.0, d / 2.0 - 80.0), (-w / 2.0 + 80.0, d / 2.0 - 80.0),
           (0.0, -d / 2.0 + 80.0), (0.0, d / 2.0 - 80.0), (-w / 2.0 + 80.0, 0.0), (w / 2.0 - 80.0, 0.0)]
    for lx, ly in pts:
        x, y = rel(cx, cy, yaw, lx, ly)
        z = clear.ground(x, y)
        if z is None:
            log(f"skip {what}: no ground")
            return None
        if abs(z - CP.WATER_Z) <= WATER_TOL:
            log(f"skip {what}: ground is water")
            return None
        zs.append(z)
    span = max(zs) - min(zs)
    if span > max_slope:
        log(f"skip {what}: ground varies {span:.0f} cm")
        return None
    return max(zs) + 2.0, min(zs)


def site_free(clear, x0, x1, y0, y1, margin=25.0):
    """A cheap plan-only check before any ground trace: is the whole column free of obstacles?"""
    return clear.blocked_by(x0, x1, y0, y1, -20000.0, 20000.0, margin) is None


def deck_box(clear, block, cx, cy, w, d, yaw, h, what, margin=25.0, keep=OP.EDGE_KEEP):
    """(deck_top, ground_low) for a checked, claimed footprint w x d x h at (cx, cy), or None (logged).
    The box starts 20 cm under the lowest sampled ground so the stone skirt slab is inside it."""
    x0, x1, y0, y1 = rect_bounds(cx, cy, w, d, yaw)
    if not in_block(block, x0, x1, y0, y1, keep):
        return None
    if not site_free(clear, x0, x1, y0, y1, margin):
        return None
    s = sample_deck(clear, cx, cy, w, d, yaw, what)
    if s is None:
        return None
    top, low = s
    if not clear.is_clear(x0, x1, y0, y1, low - 20.0, top + h, margin=margin, what=what):
        return None
    clear.claim(x0, x1, y0, y1, low - 20.0, top + h)
    return top, low


def laid_boards(f, cx, cy, w, d, mk_a, mk_b, z0=5.0, z1=9.0, pitch=24.0, seg=220.0, joint=1.2):
    """Individual staggered floor boards over a base, in frame f: every fourth board in mk_b, tight joints,
    each row offset half a board from the last. One layer only, so no two tops share a height."""
    rows = max(1, int(d // pitch))
    py = d / rows
    n = 0
    for j in range(rows):
        ly = cy - d / 2.0 + py * (j + 0.5)
        off = (j % 2) * seg * 0.5
        lx = cx - w / 2.0 - off
        i = 0
        while lx < cx + w / 2.0:
            x0 = max(lx, cx - w / 2.0)
            x1 = min(lx + seg, cx + w / 2.0)
            if x1 - x0 > 20.0:
                f.box("floor_board", mk_a if (i + j) % 4 else mk_b, (x0 + x1) / 2.0, ly, z0, z1,
                      x1 - x0 - joint, py - joint)
                n += 1
            lx += seg + joint
            i += 1
    bump("floor boards", n)


def dress_slab(f, w, d, low_rel):
    """The structural stone slab under the floor, reaching down past the lowest sampled ground (low_rel
    is relative to the floor top), so its stone face closes the low side. Nothing floats."""
    f.box("deck_slab", "stone", 0.0, 0.0, low_rel - 20.0, -6.0, w, d)


# ------------------------------------------------------------------ small pieces (in a Frame, z from oz)
def festoon_span(f, p0, p1, sag=45.0, step=220.0):
    """A sagging wire with warm bulbs between two frame-local points (x, y, z above f.oz)."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    wpts = [f.world(px, py) + (f.oz + pz,) for px, py, pz in pts]
    for a, c in zip(wpts, wpts[1:]):
        f.b.seg("fst_wire", "wire", a, c, 0.5)
    for i, p in enumerate(pts[1:-1]):
        f.cyl("fst_holder", "black", p[0], p[1], p[2] - 2.7, p[2] - 0.2, 1.6)
        f.ell("fst_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


def potted_plant(f, lx, ly, rng):
    """A stone pot with a small trunk and leafy crown clusters, standing on the frame surface."""
    f.cyl("pot", "planter", lx, ly, -2.0, 42.0, 30.0)
    f.cyl("pot_soil", "soil", lx, ly, 40.0, 44.0, 25.0)
    f.cyl("pot_trunk", "dark_metal", lx, ly, 44.0, 105.0, 4.0)
    for k in range(3):
        a = rng.uniform(0.0, 360.0)
        cx, cy = rel(lx, ly, a, 22.0, 0.0)
        f.ell("pot_leaf", "leaf", cx, cy, 118.0 + 8.0 * k, 34.0, 32.0, 28.0)
    bump("potted plants")


def chair(ff):
    """A bistro chair facing +x of its frame: seat, back, brass top rail and four legs (legs run into the seat)."""
    ff.box("ch_seat", "fabric_navy", 0.0, 0.0, 43.0, 46.5, 42.0, 40.0)
    ff.box("ch_seat_trim", "brass", 0.0, 0.0, 46.5, 47.5, 43.0, 41.0)
    ff.box("ch_back", "black", -19.0, 0.0, 46.5, 88.0, 3.0, 38.0)
    ff.box("ch_back_rail", "brass", -21.0, 0.0, 84.0, 88.5, 2.0, 38.0)
    for dx, dy in ((-17.0, -16.0), (-17.0, 16.0), (17.0, -16.0), (17.0, 16.0)):
        ff.box("ch_leg", "dark_metal", dx, dy, 0.0, 44.0, 2.5, 2.5)


def stool(ff):
    """A bar stool: leather seat, steel post, brass foot ring and a base."""
    ff.cyl("st_seat", "fabric_navy", 0.0, 0.0, 74.0, 84.0, 25.0)
    ff.cyl("st_seat_edge", "brass", 0.0, 0.0, 72.0, 74.5, 25.5)
    ff.cyl("st_post", "steel", 0.0, 0.0, 6.0, 72.0, 3.5)
    ff.cyl("st_foot", "steel", 0.0, 0.0, 0.0, 6.0, 17.0)
    ff.cyl("st_ring", "brass", 0.0, 0.0, 26.0, 28.0, 19.0, ry=19.0)
    bump("stools")


def cafe_table(ff, rng, umbrella=None):
    """A round terrace cafe table with two chairs facing it and, if umbrella, a market umbrella."""
    ff.cyl("ct_top", "table_top", 0.0, 0.0, 69.5, 74.0, 42.0)
    ff.cyl("ct_edge", "brass", 0.0, 0.0, 67.0, 70.0, 44.0)
    ff.cyl("ct_stem", "black", 0.0, 0.0, 2.0, 68.0, 3.0)
    ff.cyl("ct_foot", "black", 0.0, 0.0, 0.0, 2.0, 22.0)
    ff.cyl("ct_candle", "candle", 10.0, 8.0, 73.5, 80.0, 2.2)
    ff.cyl("ct_glass", "glass", -14.0, -12.0, 73.5, 84.0, 3.5)
    for k in range(2):
        a = k * 180.0 + rng.uniform(-16.0, 16.0)
        cf = ff.sub(*rel(0.0, 0.0, a, 78.0, 0.0), yaw=a + 180.0)   # each chair faces the table
        chair(cf)
    if umbrella:
        ff.cyl("umb_pole", "black", 0.0, 0.0, 73.5, 248.0, 2.2)  # foot buried in the top
        ff.cone("umb_canopy", umbrella, 0.0, 0.0, 208.0, 244.0, 118.0)
        ff.cyl("umb_finial", "black", 0.0, 0.0, 244.0, 256.0, 3.0)
    bump("cafe tables")


def high_table(ff, rng):
    """A tall round table with a stone top and two stools facing it."""
    ff.cyl("ht_top", "stone_white", 0.0, 0.0, 104.0, 110.0, 44.0)
    ff.cyl("ht_edge", "brass", 0.0, 0.0, 101.0, 104.5, 45.0)
    ff.cyl("ht_stem", "dark_metal", 0.0, 0.0, 4.0, 102.0, 4.0)
    ff.cyl("ht_foot", "dark_metal", 0.0, 0.0, 0.0, 4.0, 26.0)
    ff.cyl("ht_candle", "candle", 8.0, 0.0, 110.0, 124.0, 3.0)
    for k in range(2):
        a = k * 180.0 + rng.uniform(-20.0, 20.0)
        sf = ff.sub(*rel(0.0, 0.0, a, 82.0, 0.0), yaw=a + 180.0)
        stool(sf)
    bump("high tables")


def booth(f, lx, ly, rel_yaw, rng):
    """A banquette booth facing local +x of its turn: facing benches (wall bench at -x), a stone table
    between them, brass back rails, end panels, a candle and a bottle on the table."""
    bf = f.sub(lx, ly, rel_yaw)
    L = 180.0
    bf.box("booth_base", "dark_metal", -62.0, 0.0, 0.0, 42.0, 52.0, L)
    bf.box("booth_seat", "fabric_navy", -58.0, 0.0, 42.0, 54.0, 48.0, L - 14.0)
    bf.box("booth_back", "fabric_navy", -84.0, 0.0, 42.0, 108.0, 16.0, L)
    bf.box("booth_backtop", "brass", -84.0, 0.0, 108.0, 113.0, 18.0, L)
    bf.box("booth_base_f", "dark_metal", 62.0, 0.0, 0.0, 42.0, 52.0, L)
    bf.box("booth_seat_f", "fabric_teal", 58.0, 0.0, 42.0, 54.0, 48.0, L - 14.0)
    bf.box("booth_back_f", "fabric_teal", 84.0, 0.0, 42.0, 108.0, 16.0, L)
    bf.box("booth_backtop_f", "brass", 84.0, 0.0, 108.0, 113.0, 18.0, L)
    for sy in (-45.0, 0.0, 45.0):
        bf.box("booth_seam", "dark_metal", -75.0, sy, 58.0, 100.0, 3.0, 4.0)
        bf.box("booth_seam_f", "dark_metal", 75.0, sy, 58.0, 100.0, 3.0, 4.0)
    bf.box("booth_tleg", "black", 0.0, 0.0, 0.0, 72.0, 14.0, 14.0)
    bf.box("booth_tfoot", "black", 0.0, 0.0, 0.0, 6.0, 50.0, 80.0)
    bf.box("booth_ttop", "stone_white", 0.0, 0.0, 72.0, 79.0, 105.0, 150.0)
    bf.cyl("booth_candle", "candle", 12.0, 20.0, 79.0, 92.0, 2.4)
    bf.cyl("booth_bottle", "bottle", -16.0, -24.0, 79.0, 102.0, 4.2)
    bf.cyl("booth_glass", "glass", 18.0, -30.0, 79.0, 89.0, 3.4)
    for sy in (-L / 2.0 + 3.0, L / 2.0 - 3.0):
        bf.box("booth_end", "stone", 0.0, sy, 0.0, 82.0, 180.0, 6.0)
    bump("booths")


def club_chair(ff):
    """A leather club chair facing +x: seat cushion, tall back, rolled arms, brass studs and short legs."""
    ff.box("cc_seat", "fabric_navy", 0.0, 0.0, 36.0, 52.0, 62.0, 64.0)
    ff.box("cc_seat_trim", "brass", 0.0, 0.0, 52.0, 53.5, 63.0, 65.0)
    ff.box("cc_back", "fabric_navy", -26.0, 0.0, 36.0, 104.0, 18.0, 64.0)
    ff.box("cc_back_top", "brass", -27.0, 0.0, 100.0, 104.5, 20.0, 62.0)
    for sgn in (-1.0, 1.0):
        ff.box("cc_arm", "fabric_teal", 0.0, sgn * 37.0, 44.0, 62.0, 60.0, 12.0)
        ff.box("cc_arm_top", "brass", 0.0, sgn * 37.0, 62.0, 64.0, 58.0, 12.0)
        for dx in (-22.0, 22.0):
            ff.box("cc_leg", "dark_metal", dx, sgn * 27.0, 0.0, 36.0, 4.0, 4.0)
    bump("club chairs")


def wagon_wheel(f, lx, ly, zc, r):
    """A brass wagon-wheel chandelier: rim of butting segments, eight spokes, hub, bulbs under the rim
    and a rod up to the roof."""
    f.cyl("wh_hub", "brass", lx, ly, zc - 8.0, zc + 8.0, 9.0)
    f.cyl("wh_hub_cap", "dark_metal", lx, ly, zc + 8.0, zc + 11.0, 5.0)
    f.cyl("wh_rod", "dark_metal", lx, ly, zc + 11.0, 520.0, 1.8)
    n = 12
    for i in range(n):
        a0, a1 = i * (360.0 / n), (i + 1) * (360.0 / n)
        x0, y0 = rel(lx, ly, a0, r, 0.0)
        x1, y1 = rel(lx, ly, a1, r, 0.0)
        ln = math.hypot(x1 - x0, y1 - y0)
        # chords meet at the polygon vertices (no overlap) and each sits a hair off the last in z,
        # so no two top faces share a height
        f.box("wh_rim", "brass", (x0 + x1) / 2.0, (y0 + y1) / 2.0, zc - 4.0 + (i % 3) * 0.04,
              zc + 4.0 + (i % 3) * 0.04, ln, 5.0, yaw=a0 + 180.0 / n)
    for k in range(8):
        a = k * 45.0
        f.box("wh_spoke", "brass", lx + math.cos(math.radians(a)) * r / 2.0,
              ly + math.sin(math.radians(a)) * r / 2.0, zc - 2.5, zc + 2.5, r, 4.0, yaw=a)
        ex, ey = rel(lx, ly, a, r - 10.0, 0.0)
        f.cyl("wh_socket", "dark_metal", ex, ey, zc - 12.0, zc - 6.0, 3.0)
        f.ell("wh_bulb", "bulb_warm", ex, ey, zc - 19.0, 5.0, 5.0, 7.0)
    bump("wagon wheels")


def star_flat(f, label, mk, lx, ly, zc, r, bar=10.0, depth=0.6):
    """A five-point lone star inlaid flat (horizontal), as ten butting bars on the floor. Each bar
    sits a hair off the last in z so overlapping tops never share a height (no flicker)."""
    pts = []
    for i in range(10):
        a = math.radians(90.0 + i * 36.0)
        rr = r if i % 2 == 0 else r * 0.382
        pts.append((lx + math.cos(a) * rr, ly + math.sin(a) * rr))
    for i in range(10):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % 10]
        ln = math.hypot(x1 - x0, y1 - y0)
        f.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, zc - depth / 2.0 + (i % 3) * 0.03,
              zc + depth / 2.0 + (i % 3) * 0.03, ln, bar, yaw=math.degrees(math.atan2(y1 - y0, x1 - x0)))
    bump("stars")


def star_wall(f, label, mk, lx, zc, r, rad=2.2):
    """A five-point lone star standing in the plane at local x = lx (a brass tube outline on a wall)."""
    pts = []
    for i in range(10):
        a = math.radians(90.0 + i * 36.0)
        rr = r if i % 2 == 0 else r * 0.382
        pts.append((math.cos(a) * rr, zc + math.sin(a) * rr))     # (ly, z)
    for i in range(10):
        (y0, z0), (y1, z1) = pts[i], pts[(i + 1) % 10]
        f.b.seg(label, mk, f.world(lx, y0) + (f.oz + z0,), f.world(lx, y1) + (f.oz + z1,), rad)
    bump("stars")


def ceiling_fan(f, lx, ly, phase):
    """A five-blade ceiling fan hanging from the roof underside (z 520): downrod, motor, hub light,
    brass cap and five thin blades angled round the hub."""
    f.cyl("fan_rod", "black", lx, ly, 430.0, 520.0, 2.5)
    f.cyl("fan_motor", "dark_metal", lx, ly, 412.0, 437.0, 16.0)
    f.cyl("fan_hub", "dark_metal", lx, ly, 406.0, 414.0, 14.0)
    f.cyl("fan_cap", "brass", lx, ly, 436.0, 442.0, 10.0)
    f.ell("fan_light", "bulb_warm", lx, ly, 400.0, 9.0, 9.0, 7.0)
    for k in range(5):
        a = phase + k * 72.0
        bx, by = rel(lx, ly, a, 44.0, 0.0)
        f.box("fan_blade", "dark_metal", bx, by, 408.0, 411.5, 64.0, 16.0, yaw=a)
    bump("ceiling fans")


def pendant(f, lx, ly, zb, r):
    """A hanging globe pendant: cord into the roof, brass cap, warm globe."""
    f.cyl("pend_cord", "black", lx, ly, zb + 16.0, 520.0, 1.2)
    f.cyl("pend_cap", "brass", lx, ly, zb + 14.0, zb + 17.0, 4.5)
    f.ell("pend_globe", "bulb_warm", lx, ly, zb + 5.0, r, r, r)


def bench(f, lx, ly, yaw):
    """A porch bench facing +x of its turn: pale timber seat and back, dark metal legs and armrests."""
    bf = f.sub(lx, ly, yaw)
    bf.box("bench_seat", "wood_light", 0.0, 0.0, 42.0, 48.0, 46.0, 180.0)
    bf.box("bench_back", "wood_light", -20.0, 0.0, 48.0, 92.0, 4.0, 180.0)
    bf.box("bench_back_rail", "dark_metal", -21.5, 0.0, 88.0, 92.5, 2.0, 180.0)
    for sy in (-78.0, 78.0):
        bf.box("bench_leg", "dark_metal", -16.0, sy, 0.0, 42.0, 4.0, 5.0)
        bf.box("bench_leg_f", "dark_metal", 16.0, sy, 0.0, 42.0, 4.0, 5.0)
        bf.box("bench_arm", "dark_metal", 0.0, sy, 60.0, 64.0, 40.0, 4.0)


def stove(f, lx, ly):
    """A cast-iron potbelly stove with a lit firebox door, a top plate, a kettle and a flue to the roof."""
    f.cyl("stove_body", "black", lx, ly, 0.0, 88.0, 26.0)
    f.cyl("stove_band", "brass", lx, ly, 30.0, 34.0, 26.5)
    f.cyl("stove_top", "black", lx, ly, 88.0, 96.0, 31.0)
    f.box("stove_door", "black", lx + 26.0, ly, 22.0, 58.0, 4.0, 24.0)
    f.box("stove_glow", "glow_warm", lx + 28.2, ly, 28.0, 52.0, 1.2, 16.0)
    f.cyl("stove_flue", "black", lx, ly, 96.0, 520.0, 6.0)
    f.cyl("stove_kettle", "dark_metal", lx + 4.0, ly, 96.0, 116.0, 12.0)
    f.cyl("stove_kettle_top", "dark_metal", lx + 4.0, ly, 116.0, 120.0, 5.0)
    f.rod("stove_spout", "dark_metal", lx + 15.0, ly, 108.0, 14.0, 1.6, pitch=40.0)
    bump("stoves")


# ------------------------------------------------------------------ the hall
def build_floor(f, d):
    W, TD = d["W"], d["TD"]
    # z 0 is the walking floor (the frame's oz): the board deck is the datum every piece stands on
    f.box("floor_base", "black", 0.0, 0.0, -13.0, -4.0, TD - 20.0, W - 70.0)
    laid_boards(f, 0.0, 0.0, TD - 20.0, W - 70.0, "wood_light", "wood_mid", -4.0, 0.0)
    f.box("threshold", "brass", d["lx_f"] - 10.0, 0.0, -4.0, 0.5, 26.0, W - 200.0)
    # the raised dance floor: dark base, staggered boards, brass border and a lone-star inlay
    df_c, df_l, df_w = d["df_c"], d["df_l"], d["df_w"]
    f.box("dfl_base", "dark_metal", df_c, 0.0, 0.0, 1.0, df_l + 24.0, df_w + 24.0)
    laid_boards(f, df_c, 0.0, df_l, df_w, "wood_light", "wood_mid", 1.0, 5.0, seg=200.0)
    for sgn in (-1.0, 1.0):
        f.box("dfl_inlay", "brass", df_c, sgn * (df_w / 2.0 + 7.0), 0.0, 5.5, df_l + 20.0, 8.0)
        f.box("dfl_inlay_e", "brass", df_c + sgn * (df_l / 2.0 + 7.0), 0.0, 0.0, 5.3, 8.0, df_w + 8.0)
    star_flat(f, "dfl_star", "brass", df_c, 0.0, 5.0, min(df_w * 0.28, 120.0), bar=9.0, depth=0.7)
    bump("floors")


def build_shell(f, d, name, rng):
    W, HD, half = d["W"], d["HD"], d["half"]
    lx_b, lx_f = d["lx_b"], d["lx_f"]
    rz = 520.0                       # wall top
    # posts round the hall
    for px in (lx_b + 45.0, (lx_b + lx_f) / 2.0, lx_f - 45.0):
        for sgn in (-1.0, 1.0):
            f.box("post", "stone_white", px, sgn * (half - 30.0), 0.0, rz, 26.0, 26.0)
            f.box("post_plinth", "dark_metal", px, sgn * (half - 30.0), 0.0, 18.0, 34.0, 34.0)
    # back wall: white render, stone wainscot and battens
    f.box("back_wall", "render", lx_b + 15.0, 0.0, 0.0, rz, 30.0, W - 70.0)
    f.box("back_wain", "stone", lx_b + 32.0, 0.0, 0.0, 110.0, 8.0, W - 90.0)
    nb = int((W - 130.0) / 62.0)
    for i in range(nb + 1):
        py = -W / 2.0 + 65.0 + i * 62.0
        f.box("back_batten", "wood_light", lx_b + 33.0, py, 110.0, 505.0, 4.0, 7.0)
    # side walls: stone wainscot, render panel, glass band with mullions, header
    mid = (lx_b + lx_f) / 2.0
    for sgn in (-1.0, 1.0):
        py = sgn * (half - 30.0)
        f.box("side_wain", "stone", mid, py, 0.0, 110.0, HD - 90.0, 24.0)
        f.box("side_wain_cap", "stone_white", mid, py, 110.0, 118.0, HD - 90.0, 30.0)
        f.box("side_panel", "render", mid, py, 118.0, 310.0, HD - 90.0, 20.0)
        f.box("side_glass", "glass", mid, py, 310.0, 440.0, HD - 90.0, 4.0)
        f.box("side_rail_b", "dark_metal", mid, py, 306.0, 314.0, HD - 90.0, 10.0)
        f.box("side_rail_t", "dark_metal", mid, py, 436.0, 444.0, HD - 90.0, 10.0)
        nm = int((HD - 90.0) / 430.0)
        for i in range(nm + 1):
            px = lx_b + 45.0 + i * ((HD - 90.0) / max(nm, 1))
            if abs(px - (lx_b + 45.0)) < 30.0 or abs(px - (lx_f - 45.0)) < 30.0:
                continue        # that one is inside a corner post
            f.box("side_mull", "dark_metal", px, py, 314.0, 436.0, 8.0, 10.0)
        f.box("side_header", "render_warm", mid, py, 444.0, 518.0, HD - 90.0, 24.0)
        f.box("side_header_trim", "brass", mid, sgn * (half - 43.0), 444.0, 448.0, HD - 90.0, 4.0)
    # front wall: opening with swinging doors, big windows, header and the name sign
    open_hw = 320.0
    for sgn in (-1.0, 1.0):
        seg0 = open_hw
        seg1 = half - 42.0
        cw = seg1 - seg0
        if cw < 60.0:
            continue
        cy = sgn * (seg0 + cw / 2.0)
        f.box("front_wain", "stone", lx_f - 15.0, cy, 0.0, 110.0, 30.0, cw)
        f.box("front_wain_cap", "stone_white", lx_f - 15.0, cy, 110.0, 116.0, 34.0, cw)
        f.box("front_glass", "glass", lx_f - 15.0, cy, 116.0, 306.0, 4.0, cw - 40.0)
        f.box("front_glass_b", "dark_metal", lx_f - 15.0, cy, 112.0, 120.0, 8.0, cw - 30.0)
        f.box("front_glass_t", "dark_metal", lx_f - 15.0, cy, 302.0, 310.0, 8.0, cw - 30.0)
        for o in (-0.5, 0.0, 0.5):
            f.box("front_mull", "dark_metal", lx_f - 15.0, cy + o * (cw - 40.0) * 0.5, 120.0, 302.0, 8.0, 5.0)
        f.box("front_header", "render_warm", lx_f - 15.0, cy, 310.0, rz, 30.0, cw)
        f.box("front_header_trim", "brass", lx_f - 15.0, cy, 310.0, 314.0, 34.0, cw)
    # the transom over the doors and the header across the opening
    f.box("door_transom", "glass", lx_f - 15.0, 0.0, 310.0, 430.0, 4.0, 2.0 * open_hw)
    f.box("door_transom_t", "dark_metal", lx_f - 15.0, 0.0, 430.0, 438.0, 10.0, 2.0 * open_hw)
    f.box("door_header", "render_warm", lx_f - 15.0, 0.0, 438.0, rz, 30.0, 2.0 * open_hw)
    # swinging saloon doors (waist high, ajar, no collision so the entry stays walkable)
    for sgn in (-1.0, 1.0):
        hinge = sgn * open_hw
        w = 300.0
        a = -sgn * 22.0
        mx, my = rel(hinge, 0.0, a, -sgn * w / 2.0, 0.0)
        wx, wy = f.world(mx, my)
        f.b.box("saloon_door", "wood_light", wx, wy, f.oz + 105.0, w, 6.0, 100.0,
                yaw=f.yaw + a, collide=False)
        f.b.box("saloon_door_rail", "brass", wx, wy, f.oz + 152.0, w, 7.0, 8.0,
                yaw=f.yaw + a, collide=False)
        f.b.box("saloon_door_trim", "dark_metal", wx, wy, f.oz + 56.0, w, 7.0, 6.0,
                yaw=f.yaw + a, collide=False)
    # name sign on the header
    f.box("sign_board", "black", lx_f + 2.0, 0.0, 450.0, 512.0, 6.0, min(1460.0, W - 320.0))
    f.box("sign_trim_t", "brass", lx_f + 4.5, 0.0, 508.0, 514.0, 2.0, min(1460.0, W - 320.0))
    f.box("sign_trim_b", "brass", lx_f + 4.5, 0.0, 448.0, 454.0, 2.0, min(1460.0, W - 320.0))
    f.text("saloon_sign", name, lx_f + 7.5, 0.0, 482.0, 46.0 if len(name) <= 14 else 38.0, (255, 230, 190))
    f.box("header_glow", "bulb_warm", lx_f + 1.0, 0.0, 441.0, 448.0, 6.0, W - 260.0)
    # western false front over the roof with the lone star and a small line
    f.box("false_front", "render", lx_f - 14.0, 0.0, 545.0, 760.0, 28.0, W - 40.0)
    f.box("false_front_cap", "dark_metal", lx_f - 14.0, 0.0, 760.0, 776.0, 34.0, W - 20.0)
    f.box("false_front_trim", "brass", lx_f + 1.0, 0.0, 700.0, 706.0, 4.0, W - 80.0)
    f.box("false_front_band", "bulb_warm", lx_f + 1.0, 0.0, 556.0, 562.0, 4.0, W - 120.0)
    star_wall(f, "front_star", "brass", lx_f + 4.0, 672.0, 74.0, rad=2.2)
    f.text("false_front_text", "DANCE HALL", lx_f + 3.0, 0.0, 588.0, 15.0, (255, 220, 170))
    # roof slab, dark cap, parapet and interior beams with LED strips
    rc = (lx_b + lx_f) / 2.0
    f.box("roof", "stone_white", rc, 0.0, rz, 545.0, HD, W)
    f.box("roof_cap", "dark_metal", rc, 0.0, 545.0, 552.0, HD - 80.0, W - 80.0)
    f.box("parapet_b", "stone_light", lx_b + 11.0, 0.0, 545.0, 590.0, 22.0, W - 20.0)
    for sgn in (-1.0, 1.0):
        f.box("parapet_s", "stone_light", (lx_b + 22.0 + lx_f) / 2.0, sgn * (half - 11.0), 545.0, 590.0,
              HD - 22.0, 22.0)
    for bx in (lx_b + 250.0, rc, lx_f - 250.0):
        f.box("beam", "dark_metal", bx, 0.0, 496.0, 518.0, 18.0, W - 90.0)
        f.box("beam_led", "bulb_warm", bx, 0.0, 490.0, 496.0, 6.0, W - 240.0)
    f.box("beam_l", "dark_metal", rc, 0.0, 496.0, 518.0, HD - 90.0, 18.0)
    # stage backdrop: timber slats on rails, lit behind the band
    stage_w = int(W * 0.62)
    f.box("slat_rail_b", "dark_metal", lx_b + 38.0, 0.0, 20.0, 34.0, 18.0, stage_w)
    f.box("slat_rail_t", "dark_metal", lx_b + 38.0, 0.0, 300.0, 314.0, 18.0, stage_w)
    nsl = int(stage_w / 30.0)
    for i in range(nsl):
        py = -stage_w / 2.0 + 15.0 + i * 30.0
        mk = "wood_mid" if i % 3 == 0 else "wood_light"
        f.box("slat", mk, lx_b + 44.0, py, 34.0, 300.0, 12.0, 18.0)
    f.box("slat_glow", "bulb_warm", lx_b + 41.0, 0.0, 314.0, 321.0, 8.0, stage_w)
    bump("hall shells")


def build_stage(f, d, band, rng):
    W, lx_b = d["W"], d["lx_b"]
    stage_w = int(W * 0.62)
    stage_d = d["stage_d"]
    stage_f = lx_b + 30.0 + stage_d
    scx = lx_b + 30.0 + stage_d / 2.0
    f.box("stage_base", "black", scx, 0.0, 0.0, 74.0, stage_d, stage_w)
    f.box("stage_top", "wood_mid", scx, 0.0, 74.0, 80.0, stage_d - 4.0, stage_w - 4.0)
    for gi in range(1, 4):
        f.box("stage_groove", "dark_metal", lx_b + 30.0 + gi * (stage_d / 4.0), 0.0, 80.0, 81.2, 2.5,
              stage_w - 8.0)
    f.box("stage_front", "dark_metal", stage_f + 2.0, 0.0, 0.0, 62.0, 6.0, stage_w)
    f.box("stage_led", "bulb_warm", stage_f + 5.5, 0.0, 62.0, 67.0, 3.0, stage_w - 40.0)
    for i, htop in enumerate((54.0, 36.0, 18.0)):
        f.box("stage_step", "stone_white", stage_f + 10.0 + i * 28.0, 0.0, 0.0, htop, 28.0, 150.0)
    top = 80.0
    # drum riser and kit at the back centre
    fx = lx_b + 160.0
    f.box("drum_riser", "dark_metal", fx, 0.0, top, top + 16.0, 180.0, 260.0)
    f.box("drum_riser_top", "wood_mid", fx, 0.0, top + 16.0, top + 20.0, 172.0, 252.0)
    rz = top + 20.0
    f.rod("kick_shell", "fabric_red", fx + 10.0, 0.0, rz + 32.0, 30.0, 32.0, pitch=90.0)
    f.cyl("kick_hoop_f", "brass", fx + 26.0, 0.0, rz + 32.0, rz + 34.0, 33.0, pitch=90.0)
    f.cyl("kick_head", "fabric_cream", fx + 28.0, 0.0, rz + 32.0, rz + 32.6, 29.0, pitch=90.0)
    f.cyl("kick_hoop_b", "brass", fx - 6.0, 0.0, rz + 32.0, rz + 34.0, 33.0, pitch=90.0)
    for sgn in (-1.0, 1.0):
        f.cyl("tom_shell", "fabric_red", fx + 26.0, sgn * 26.0, rz + 58.0, rz + 72.0, 12.0)
        f.cyl("tom_head", "fabric_cream", fx + 26.0, sgn * 26.0, rz + 72.0, rz + 73.0, 12.5)
        f.cyl("tom_mount", "dark_metal", fx + 26.0, sgn * 26.0, rz + 50.0, rz + 58.0, 2.0)
    f.cyl("snare_shell", "steel", fx + 40.0, -60.0, rz + 24.0, rz + 38.0, 14.0)
    f.cyl("snare_head", "fabric_cream", fx + 40.0, -60.0, rz + 38.0, rz + 39.0, 14.5)
    f.cyl("snare_stand", "dark_metal", fx + 40.0, -60.0, rz, rz + 24.0, 2.0)
    for (cy, cz, rr) in ((-100.0, rz + 58.0, 18.0), (100.0, rz + 62.0, 20.0), (45.0, rz + 66.0, 14.0)):
        f.cyl("cymbal", "brass", fx + 20.0, cy, cz, cz + 1.2, rr)
        f.cyl("cymbal_stand", "dark_metal", fx + 20.0, cy, rz, cz, 1.6)
    # upright bass
    bx, by = lx_b + 150.0, 330.0
    f.ell("bass_lower", "wood_mid", bx, by, top + 50.0, 26.0, 8.0, 34.0)
    f.ell("bass_upper", "wood_mid", bx, by, top + 92.0, 20.0, 7.0, 24.0)
    f.cyl("bass_neck", "black", bx, by, top + 108.0, top + 196.0, 2.2)
    f.box("bass_head", "black", bx, by, top + 196.0, top + 210.0, 26.0, 4.0, 8.0, pitch=-12.0)
    f.cyl("bass_endpin", "steel", bx, by, top, top + 24.0, 1.4)
    # banjo on a stand and a guitar on a stand
    nx, ny = lx_b + 250.0, -300.0
    f.cyl("banjo_body", "brass", nx, ny, top + 100.0, top + 106.0, 17.0, pitch=90.0)
    f.cyl("banjo_head", "fabric_cream", nx + 4.0, ny, top + 100.0, top + 105.0, 15.0, pitch=90.0)
    f.box("banjo_neck", "black", nx + 22.0, ny, top + 104.0, top + 108.0, 46.0, 4.0, pitch=-16.0)
    f.cyl("banjo_stand", "dark_metal", nx, ny, top, top + 100.0, 1.4)
    gx, gy = lx_b + 250.0, 300.0
    f.ell("guitar_body", "fabric_red", gx, gy, top + 40.0, 20.0, 5.0, 24.0)
    f.box("guitar_neck", "black", gx, gy, top + 52.0, top + 150.0, 5.0, 3.0, pitch=-10.0)
    f.box("guitar_head", "black", gx, gy, top + 148.0, top + 162.0, 12.0, 3.0, 6.0, pitch=-10.0)
    for sgn in (-1.0, 1.0):
        f.box("guitar_stand", "dark_metal", gx + 4.0, gy + sgn * 12.0, top, top + 36.0, 2.0, 2.0, pitch=-14.0)
    # fiddle on a stool
    vx, vy = lx_b + 230.0, -160.0
    f.cyl("fid_stool", "dark_metal", vx, vy, top, top + 44.0, 2.0)
    f.cyl("fid_seat", "fabric_teal", vx, vy, top + 44.0, top + 50.0, 16.0)
    f.ell("fid_body", "wood_mid", vx, vy, top + 60.0, 12.0, 4.0, 9.0)
    f.box("fid_neck", "black", vx, vy, top + 62.0, top + 108.0, 3.0, 2.0, pitch=-24.0)
    # amps at the back corners, monitors at the stage front and mic stands
    for sgn in (-1.0, 1.0):
        ax, ay = lx_b + 80.0, sgn * (stage_w / 2.0 - 80.0)
        f.box("amp", "black", ax, ay, top, top + 52.0, 50.0, 90.0)
        f.box("amp_grille", "fabric_cream", ax + 27.0, ay, top + 8.0, top + 42.0, 4.0, 78.0)
        f.box("amp_strip", "bulb_amber", ax + 27.0, ay, top + 44.0, top + 48.0, 4.0, 78.0)
        mfx = stage_f - 40.0
        f.box("monitor", "black", mfx, sgn * 240.0, top, top + 26.0, 34.0, 62.0)
        f.box("monitor_face", "dark_metal", mfx + 15.0, sgn * 240.0, top + 4.0, top + 22.0, 6.0, 54.0,
              pitch=-22.0)
    for gy in (-stage_w * 0.30, stage_w * 0.02, stage_w * 0.36):
        gx = stage_f - 60.0
        f.cyl("mic_base", "black", gx, gy, top, top + 4.0, 15.0)
        f.cyl("mic_pole", "dark_metal", gx, gy, top + 4.0, top + 150.0, 1.8)
        f.rod("mic_head", "black", gx + 8.0, gy, top + 156.0, 20.0, 3.4, pitch=55.0)
    # speaker stacks flanking the stage front
    for sgn in (-1.0, 1.0):
        sx, sy = stage_f + 115.0, sgn * (stage_w / 2.0 + 95.0)
        f.box("spk_cab", "black", sx, sy, 0.0, 112.0, 50.0, 100.0)
        f.box("spk_cab2", "black", sx, sy, 112.0, 202.0, 44.0, 90.0)
        f.box("spk_trim", "dark_metal", sx, sy, 112.0, 118.0, 48.0, 96.0)
        for zi in (58.0, 158.0):
            f.rod("spk_cone", "dark_metal", sx + 27.0, sy, zi, 8.0, 25.0, pitch=90.0)
            f.rod("spk_dust", "black", sx + 32.0, sy, zi, 4.0, 10.0, pitch=90.0)
        f.box("spk_strip", "glow_warm", sx + 23.0, sy, 192.0, 198.0, 4.0, 70.0)
    # stage truss with par cans
    tc = stage_f - 120.0
    for zz in (452.0, 492.0):
        f.box("truss_chord", "dark_metal", tc, 0.0, zz, zz + 6.0, 8.0, stage_w + 220.0)
    ndiag = int((stage_w + 220.0) / 60.0)
    for i in range(ndiag):
        py = -(stage_w + 220.0) / 2.0 + 30.0 + i * 60.0
        f.box("truss_diag", "steel", tc, py, 458.0, 492.0, 4.0, 4.0, roll=40.0 if i % 2 else -40.0)
    for i in range(4):
        py = -stage_w * 0.36 + i * (stage_w * 0.72 / 3.0)
        f.cyl("par_body", "black", tc, py, 420.0, 452.0, 9.0)
        f.cyl("par_lens", "bulb_warm", tc, py, 416.0, 420.0, 7.5)
    f.text("band_sign", band, lx_b + 50.0, 0.0, 350.0, 26.0, (255, 220, 170))
    bump("band stages")


def build_bar(f, d, rng):
    HD, half = d["HD"], d["half"]
    bar_l = int(HD * 0.63)
    bar_c = -200.0
    counter_ly = half - 330.0
    unit_ly = half - 110.0
    f.box("bar_base", "dark_metal", bar_c, counter_ly, 0.0, 106.0, bar_l, 78.0)
    for pi in range(5):
        px = bar_c - bar_l / 2.0 + 110.0 + pi * ((bar_l - 220.0) / 4.0)
        f.box("bar_panel", "wood_light", px, counter_ly - 41.0, 14.0, 96.0, 110.0, 8.0)
        f.box("bar_panel_trim", "brass", px, counter_ly - 45.0, 92.0, 98.0, 116.0, 2.0)
    f.box("bar_top", "stone_white", bar_c, counter_ly, 106.0, 116.0, bar_l + 20.0, 112.0)
    f.box("bar_top_edge", "brass", bar_c, counter_ly - 55.0, 104.0, 108.0, bar_l + 16.0, 3.0)
    f.box("bar_front", "brass", bar_c, counter_ly - 42.0, 84.0, 92.0, bar_l - 40.0, 6.0)
    f.rod("bar_rail", "brass", bar_c, counter_ly - 78.0, 24.0, bar_l - 40.0, 3.0, pitch=90.0)
    for bi in range(4):
        bx = bar_c - bar_l / 2.0 + 120.0 + bi * ((bar_l - 240.0) / 3.0)
        f.box("bar_rail_bracket", "brass", bx, counter_ly - 59.0, 20.0, 28.0, 6.0, 38.0)
    nstool = 6 if bar_l > 950.0 else 4
    for i in range(nstool):
        sx = bar_c - bar_l / 2.0 + 130.0 + i * ((bar_l - 260.0) / max(nstool - 1, 1))
        stool(f.sub(sx, counter_ly - 160.0))
    for i in range(4):
        tx = bar_c - 180.0 + i * 160.0
        f.cyl("bar_tap", "brass", tx, counter_ly + 32.0, 116.0, 142.0, 2.4)
        f.boxc("bar_tap_head", "black", tx, counter_ly + 32.0, 147.0, 11.0, 11.0, 12.0)
    for i in range(4):
        gx = bar_c - bar_l / 2.0 + 110.0 + i * ((bar_l - 220.0) / 3.0)
        f.cyl("bar_glass", "glass", gx, counter_ly - 28.0, 116.0, 127.0, 3.6)
        f.cyl("bar_bottle", "bottle", gx + 40.0, counter_ly + 24.0, 116.0, 140.0, 4.0)
    # back-bar: base, lit backing, mirror panels, three shelves of bottles and a cornice
    f.box("back_base", "dark_metal", bar_c, unit_ly + 10.0, 0.0, 104.0, bar_l + 100.0, 56.0)
    f.box("back_base_top", "stone_white", bar_c, unit_ly + 10.0, 104.0, 112.0, bar_l + 110.0, 60.0)
    f.box("back_glow", "shelf_glow", bar_c, half - 54.0, 120.0, 344.0, bar_l + 80.0, 5.0)
    npan = 3
    pw = (bar_l + 40.0) / npan
    for i in range(npan):
        px = bar_c - (bar_l + 40.0) / 2.0 + pw * (i + 0.5)
        f.box("mirror_panel", "mirror", px, half - 50.0, 135.0, 330.0, pw - 30.0, 3.0)
        f.box("mirror_frame_t", "brass", px, half - 52.0, 328.0, 336.0, pw - 18.0, 6.0)
        f.box("mirror_frame_b", "brass", px, half - 52.0, 130.0, 138.0, pw - 18.0, 6.0)
        for sgn in (-1.0, 1.0):
            f.box("mirror_frame_s", "brass", px + sgn * (pw - 24.0) / 2.0, half - 52.0, 138.0, 328.0, 6.0, 6.0)
    for zi in (150.0, 216.0, 282.0):
        f.box("back_shelf", "glass", bar_c, unit_ly + 20.0, zi, zi + 4.0, bar_l + 60.0, 30.0)
        f.box("back_shelf_edge", "brass", bar_c, unit_ly + 5.0, zi - 4.0, zi + 2.0, bar_l + 60.0, 2.0)
        nb = int((bar_l + 40.0) / 80.0)
        for i in range(nb):
            by = bar_c - (bar_l + 20.0) / 2.0 + 45.0 + i * 80.0 + (16.0 if (int(zi) // 60) % 2 else 0.0)
            mk = "bottle" if (i + int(zi)) % 3 else "glass"
            f.cyl("back_bottle", mk, by, unit_ly + 20.0, zi + 4.0, zi + 30.0, 4.6)
    f.box("back_top", "dark_metal", bar_c, unit_ly + 10.0, 344.0, 368.0, bar_l + 100.0, 56.0)
    f.box("back_top_trim", "brass", bar_c, unit_ly - 20.0, 366.0, 372.0, bar_l + 60.0, 4.0)
    f.text("bar_menu", "WHISKEY BAR", bar_c, unit_ly - 30.0, 356.0, 15.0, (255, 230, 190), yaw=-90.0)
    for i in range(4):
        px = bar_c - bar_l / 2.0 + 180.0 + i * ((bar_l - 360.0) / 3.0)
        pendant(f, px, counter_ly, 246.0, 11.0)
    bump("bars")


def pool_table(f, lx, ly, yaw):
    """A billiard table: dark body, teal felt, timber rails with brass caps, six pockets, four legs,
    a rack of balls and a cue, under a long three-bulb billiard lamp."""
    pf = f.sub(lx, ly, yaw)
    pf.box("pool_body", "dark_metal", 0.0, 0.0, 20.0, 80.0, 130.0, 260.0)
    pf.box("pool_apron", "brass", 0.0, 0.0, 78.0, 82.0, 134.0, 264.0)
    pf.box("pool_felt", "fabric_teal", 0.0, 0.0, 80.0, 84.0, 114.0, 244.0)
    for sgn in (-1.0, 1.0):
        pf.box("pool_rail_l", "wood_mid", sgn * 61.0, 0.0, 80.0, 90.0, 8.0, 260.0)
        pf.box("pool_rail_e", "wood_mid", 0.0, sgn * 126.0, 80.0, 89.0, 118.0, 8.0)
        pf.box("pool_rail_cap_l", "brass", sgn * 61.0, 0.0, 90.0, 91.5, 9.0, 260.0)
        pf.box("pool_rail_cap_e", "brass", 0.0, sgn * 126.0, 89.0, 90.5, 118.0, 9.0)
    for sy in (-126.0, 0.0, 126.0):
        for sx in (-61.0, 61.0):
            if sy == 0.0 and sx == -61.0:
                continue
            pf.cyl("pool_pocket", "black", sx, sy, 76.0, 88.0, 8.0)
    for sx in (-50.0, 50.0):
        for sy in (-108.0, 108.0):
            pf.box("pool_leg", "dark_metal", sx, sy, 0.0, 20.0, 10.0, 10.0)
    # a rack of balls at one end and the cue ball
    for i in range(3):
        for j in range(i + 1):
            pf.ell("pool_ball", ("fabric_red", "fabric_cream", "brass", "black")[(i + j) % 4],
                   -12.0 + i * 9.0, -86.0 + j * 9.0 - i * 4.5, 86.0, 4.2, 4.2, 4.2)
    pf.ell("pool_ball", "fabric_cream", 14.0, 70.0, 86.0, 4.2, 4.2, 4.2)
    pf.b.seg("pool_cue", "wood_light", pf.world(70.0, -90.0) + (pf.oz + 0.0,),
             pf.world(74.0, 90.0) + (pf.oz + 92.0,), 1.4)
    # the billiard lamp over the table
    for sy in (-80.0, 0.0, 80.0):
        pf.cyl("billiard_cord", "black", 0.0, sy, 270.0, 520.0, 1.1)
        pf.ell("billiard_bulb", "bulb_warm", 0.0, sy, 262.0, 6.0, 6.0, 8.0)
    pf.box("billiard_shade", "dark_metal", 0.0, 0.0, 268.0, 278.0, 44.0, 190.0)
    pf.box("billiard_shade_trim", "brass", 0.0, 0.0, 278.0, 280.0, 46.0, 192.0)
    bump("pool tables")


def build_seating(f, d, rng):
    half = d["half"]
    booth_ly = half - 130.0
    booth_xs = [-450.0, -150.0, 150.0] if d["W"] >= 2100.0 else [-260.0, 60.0]
    for bx in booth_xs:
        booth(f, bx, -booth_ly, 90.0, rng)
    # framed art on the booth wall above the booths
    for i, ax in enumerate(booth_xs):
        mk = "fabric_red" if i % 2 == 0 else "fabric_teal"
        f.box("art_frame", "brass", ax, -half + 42.0, 150.0, 290.0, 146.0, 3.0)
        f.box("art_canvas", mk, ax, -half + 43.5, 156.0, 284.0, 132.0, 1.6)
        f.box("art_plaque", "brass", ax, -half + 44.0, 138.0, 148.0, 40.0, 1.2)
    tx0 = d["lx_f"] - 235.0
    for ty in (-330.0, -20.0, 290.0):
        high_table(f.sub(tx0, ty, rng.choice((0.0, 45.0, 90.0))), rng)
    # the stove corner with two club chairs and a low table (the compact hall leaves it out)
    if d["W"] >= 2100.0:
        stove(f, 420.0, -800.0)
        club_chair(f.sub(300.0, -690.0, -30.0))
        club_chair(f.sub(300.0, -900.0, 30.0))
        f.cyl("low_table_top", "stone_white", 250.0, -795.0, 40.0, 46.0, 34.0)
        f.cyl("low_table_stem", "dark_metal", 250.0, -795.0, 0.0, 40.0, 4.0)
        f.cyl("low_table_foot", "dark_metal", 250.0, -795.0, 0.0, 3.0, 20.0)
        f.cyl("low_table_candle", "candle", 250.0, -795.0, 46.0, 60.0, 3.0)
        pool_table(f, -620.0, -680.0, 0.0)
    # the upright piano beside the stage
    px, py = d["lx_b"] + 70.0, half - 260.0
    f.box("piano_body", "black", px, py, 0.0, 122.0, 62.0, 150.0)
    f.box("piano_top", "black", px, py, 122.0, 128.0, 66.0, 154.0)
    f.box("piano_keys", "fabric_cream", px + 33.0, py, 74.0, 80.0, 8.0, 118.0)
    f.box("piano_key_black", "black", px + 36.0, py, 80.0, 84.0, 4.0, 100.0)
    for sy in (-60.0, 60.0):
        f.box("piano_leg", "black", px + 20.0, py + sy, 0.0, 74.0, 8.0, 8.0)
    f.box("piano_bench", "fabric_navy", px + 62.0, py, 38.0, 44.0, 36.0, 90.0)
    for sy in (-30.0, 30.0):
        f.box("piano_bench_leg", "dark_metal", px + 62.0, py + sy, 0.0, 38.0, 4.0, 4.0)
    f.box("piano_sheet", "fabric_cream", px + 40.0, py, 110.0, 122.0, 2.0, 60.0, pitch=-16.0)
    f.cyl("piano_candle", "candle", px, py - 40.0, 128.0, 142.0, 3.0)
    # potted plants at the front corners and beside the stage
    for lx, ly in ((d["lx_f"] - 60.0, -half + 90.0), (d["lx_f"] - 60.0, half - 90.0),
                   (d["lx_b"] + 90.0, -half + 90.0)):
        potted_plant(f, lx, ly, rng)
    # chandeliers: two over the dance floor (either side of the centre beam), one over the bar
    df_c = d["df_c"]
    wagon_wheel(f, df_c - 180.0, -170.0, 395.0, 62.0)
    wagon_wheel(f, df_c + 220.0, 170.0, 395.0, 62.0)
    wagon_wheel(f, 60.0, half - 330.0, 395.0, 55.0)
    phase = rng.uniform(0.0, 72.0)
    for fx, fy in ((-40.0, -420.0), (-40.0, 420.0), (340.0, -420.0), (340.0, 420.0)):
        ceiling_fan(f, fx, fy, phase)


def build_porch(f, d, rng):
    W, half, lx_f, lx_t = d["W"], d["half"], d["lx_f"], d["lx_t"]
    pc = (lx_f + lx_t) / 2.0
    hitch_x = lx_t - 65.0
    trough_x = lx_t - 105.0
    # porch posts on the outer edge
    for py in (-(half - 100.0), -(half * 0.33), half * 0.33, half - 100.0):
        f.box("porch_post", "stone_white", lx_t - 80.0, py, 0.0, 300.0, 22.0, 22.0)
        f.box("porch_post_base", "dark_metal", lx_t - 80.0, py, 0.0, 18.0, 28.0, 28.0)
    # porch beams and slats under the porch roof
    for py in (-(half - 100.0), half - 100.0):
        f.box("porch_beam_s", "dark_metal", pc, py, 300.0, 318.0, lx_t - lx_f - 10.0, 16.0)
    f.box("porch_beam_f", "dark_metal", lx_t - 80.0, 0.0, 300.0, 316.0, 16.0, W - 160.0)
    f.box("porch_fascia", "dark_metal", lx_t - 76.0, 0.0, 318.0, 336.0, 8.0, W - 120.0)
    f.box("porch_fascia_trim", "brass", lx_t - 72.0, 0.0, 330.0, 334.0, 4.0, W - 130.0)
    ns = int((lx_t - lx_f - 40.0) / 30.0)
    for i in range(ns + 1):
        px = lx_f + 20.0 + i * ((lx_t - lx_f - 40.0) / max(ns, 1))
        f.box("porch_slat", "wood_light", px, 0.0, 318.0, 324.0, 12.0, W - 150.0)
    # rail along the front edge with a centre walkway open
    for sgn in (-1.0, 1.0):
        y0 = sgn * 380.0
        y1 = sgn * (half - 120.0)
        f.box("porch_rail_top", "wood_light", lx_t - 80.0, (y0 + y1) / 2.0, 96.0, 104.0, 10.0, abs(y1 - y0))
        f.box("porch_rail_bot", "wood_light", lx_t - 80.0, (y0 + y1) / 2.0, 18.0, 24.0, 8.0, abs(y1 - y0))
        n = int(abs(y1 - y0) / 140.0)
        for i in range(n + 1):
            yy = y0 + (y1 - y0) * i / max(n, 1)
            f.box("porch_baluster", "dark_metal", lx_t - 80.0, yy, 24.0, 96.0, 4.0, 4.0)
    # benches, a cafe set, planters and lanterns
    bench(f, lx_t - 300.0, -760.0, 90.0)
    bench(f, lx_t - 300.0, 760.0, -90.0)
    cafe_table(f.sub(lx_f + 215.0, 300.0, 0.0), rng)
    for sgn in (-1.0, 1.0):
        f.box("terr_planter", "planter", lx_f + 45.0, sgn * 430.0, 0.0, 45.0, 70.0, 130.0)
        f.box("terr_soil", "soil", lx_f + 45.0, sgn * 430.0, 44.0, 50.0, 52.0, 116.0)
        f.box("terr_planter_rim", "stone_white", lx_f + 45.0, sgn * 430.0, 45.0, 52.0, 82.0, 136.0)
        for k in range(2):
            f.ell("terr_shrub", "leaf", lx_f + 45.0, sgn * 430.0 - 30.0 + k * 60.0, 78.0, 34.0, 26.0, 30.0)
        f.rod("lantern_arm", "brass", lx_f + 8.0, sgn * 380.0, 239.0, 12.0, 1.6, pitch=90.0)
        f.cyl("lantern_body", "glass", lx_f + 14.0, sgn * 380.0, 196.0, 236.0, 9.0)
        f.cyl("lantern_glow", "bulb_warm", lx_f + 14.0, sgn * 380.0, 202.0, 232.0, 6.0)
        f.cyl("lantern_cap", "brass", lx_f + 14.0, sgn * 380.0, 236.0, 242.0, 11.0)
    # hitching rail with a stone trough, off the centre walkway
    hp0, hp1 = -(half - 80.0), -(half - 560.0)
    for py in (hp0, hp1):
        f.cyl("hitch_post", "brass", hitch_x, py, 0.0, 108.0, 5.0)
        f.cyl("hitch_cap", "dark_metal", hitch_x, py, 108.0, 114.0, 6.5)
    f.rod("hitch_rail", "brass", hitch_x, (hp0 + hp1) / 2.0, 96.0, abs(hp1 - hp0), 3.4, roll=90.0)
    f.box("trough", "stone", trough_x, (hp0 + hp1) / 2.0, 0.0, 44.0, 70.0, 420.0)
    f.box("trough_water", "glass", trough_x, (hp0 + hp1) / 2.0, 40.0, 43.0, 52.0, 400.0)
    f.box("trough_foot", "stone", trough_x, (hp0 + hp1) / 2.0, 0.0, 8.0, 84.0, 440.0)
    # festoon spans under the porch roof
    for sgn in (-1.0, 1.0):
        festoon_span(f, (lx_f + 90.0, sgn * (half - 100.0), 300.0),
                     (lx_t - 90.0, sgn * (half - 100.0), 300.0), sag=40.0)
    festoon_span(f, (lx_t - 90.0, -(half - 100.0), 300.0), (lx_t - 90.0, half - 100.0, 300.0), sag=55.0)
    bump("porches")


def build_saloon(b, clear, block, cx, cy, yaw, name, band, size, rng, what):
    """One country saloon at (cx, cy) turned yaw (local +lx toward the porch/street side).
    Returns True when built (the footprint is checked and claimed; nothing is queued on failure)."""
    W, HD, PD = size
    TD = HD + PD
    r = deck_box(clear, block, cx, cy, TD, W, yaw, 780.0, what, margin=25.0)
    if r is None:
        return False
    top, low = r
    f = Frame(b, cx, cy, top, yaw)
    d = {"W": W, "HD": HD, "PD": PD, "TD": TD, "half": W / 2.0,
         "lx_b": -TD / 2.0, "lx_f": -TD / 2.0 + HD, "lx_t": TD / 2.0,
         "stage_d": max(250.0, HD * 0.17)}
    d["df_start"] = d["lx_b"] + 30.0 + d["stage_d"] + 170.0
    d["df_l"] = min(HD * 0.47, d["lx_f"] - 240.0 - d["df_start"])
    d["df_w"] = W * 0.42
    d["df_c"] = d["df_start"] + d["df_l"] / 2.0
    dress_slab(f, TD, W, low - top)
    build_floor(f, d)
    build_shell(f, d, name, rng)
    build_stage(f, d, band, rng)
    build_bar(f, d, rng)
    build_seating(f, d, rng)
    build_porch(f, d, rng)
    f.light("dance_light", d["df_c"], 0.0, 360.0, 190.0, 1000.0, (255, 205, 150))
    f.light("bar_light", -200.0, d["half"] - 330.0, 300.0, 130.0, 720.0, (255, 200, 140))
    f.light("stage_light", d["lx_b"] + 300.0, 0.0, 330.0, 120.0, 880.0, (255, 185, 125))
    f.light("porch_light", (d["lx_f"] + d["lx_t"]) / 2.0, 0.0, 280.0, 110.0, 760.0, (255, 198, 132))
    f.light("booth_light", -150.0, -(d["half"] - 300.0), 300.0, 90.0, 620.0, (255, 195, 135))
    if W >= 2100.0:
        f.light("stove_light", 380.0, -800.0, 90.0, 70.0, 420.0, (255, 170, 110))
    bump("country saloons")
    log(f"saloon '{name}' on {block} at ({cx:.0f}, {cy:.0f}) yaw {yaw:.0f} size {W:.0f}x{TD:.0f}")
    return True


def try_saloon(batch, clear, block, cx, cy, yaw, name, band, size, tag, what):
    """Build one saloon into its own Batch and merge it only when the whole saloon succeeds."""
    rng = random.Random(OP.seed(f"pcs2x-{block}-{int(cx)}-{int(cy)}-{int(yaw)}-{tag}"))
    local = Batch()
    snap = dict(COUNT)
    try:
        if not build_saloon(local, clear, block, cx, cy, yaw, name, band, size, rng, what):
            COUNT.clear()
            COUNT.update(snap)
            return False
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"FAILED saloon on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        SKIPPED.append(f"saloon {block} (error)")
        return False
    batch.merge(local)
    return True


# ------------------------------------------------------------------ blocks
def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run intact
    gone = []                   # only this job's own actors, never anything else
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            gone.append(a)
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    names = list(SALOON_NAMES)
    bands = list(BAND_NAMES)
    built = []                  # (district, block, cx, cy, name)
    for district, op_district in DISTRICT_ORDER:
        if len(built) >= MAX_SALOONS:
            break
        try:
            blocks = OP.district_blocks(op_district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        for bl in blocks:
            BLOCKS_INFO[bl] = OP.block(bl)
        placed_here = False
        for bl in sorted(blocks, key=OP.seed):
            if placed_here:
                break
            bx, by = block_centre(bl)
            for tag, size in (("primary", PRIMARY), ("compact", COMPACT)):
                if placed_here:
                    break
                for dx, dy in OFFSETS:
                    if placed_here:
                        break
                    for yaw in (0.0, 90.0, 180.0, 270.0):
                        name = names[len(built) % len(names)]
                        band = bands[len(built) % len(bands)]
                        if try_saloon(batch, clear, bl, bx + dx, by + dy, yaw, name, band, size, tag,
                                      f"saloon {bl}"):
                            built.append((district, bl, bx + dx, by + dy, name))
                            placed_here = True
                            break
            log(f"{bl} ({district}): {'saloon placed' if placed_here else 'no clear saloon spot'}")
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a saloon")
    batch.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    if built:
        log("saloons: " + ", ".join(f"'{nm}' on {bl} ({di}) at ({x:.0f}, {y:.0f})" for di, bl, x, y, nm in built))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if not built:
        log("ERROR: no country saloon built; every block tried was full or had no usable ground "
            "(see the skip lines above)")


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
