"""par_riad_courtyards: Riad courtyards: Moroccan tiled courtyards with plunge pools, orange trees
and a tea bar (SWARM.md job 1111).

SWARM.md job table, row 1111, word for word:
"| 1111 | `par_riad_courtyards` | Riad courtyards: Moroccan tiled courtyards with plunge pools, orange
trees and a tea bar | `prc2x_` | `City/Paradise/RiadCourtyards` |  | open |"

Governing text (RULES.md "City build-out rules" and the paradise-layer rules):
"Additions only. Never replace, move, hide or delete anything already built... The only actors
you destroy are your own prefix's, at the start of your run." "Import `unreal/Scripts/city_clear.py`,
make one `Clearance(own_prefix=P, log=log)` at the start, and call `is_clear(...)` before you place each
piece (or each group)... After you place something big, `claim(...)` its box. Stand things on
`clear.ground(x, y)`, never on a guessed height." "Stay in your job's places."
Paradise layer: "own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no real
brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces... Every
merge gate and RULES.md rule holds. No final pass."
Utopia rule (SWARM.md top): places to hang out and talk, added on top of what is built.

What it builds (label prefix prc2x_, folder City/Paradise/RiadCourtyards; engine shapes only for
geometry and this job's own flat materials made in /Game/City/Paradise/RiadCourtyards, nothing
hidden, nothing removed except its own prefix, no level-writing calls):
- Up to three Moroccan riad courtyards, at most one per block, tried in `outskirts_plan.seed(block)`
  order at yaw 0 and 90 on a small offset grid: first on the Old Town blocks
  (`district_plan.theme_blocks("oldtown")`, the district of arched stone courts and bistro
  courtyards), then on Garden District blocks (`theme_blocks("gardens")`) if Old Town has no room.
  Each is a 32 x 24 m walled court whose claimed box stays at least 24 m inside its block line
  (never on a street, sidewalk or crossing), on dry traced land varying at most 300 cm, checked
  whole with `Clearance.is_clear` before anything is built and claimed after, and clear of the
  River Walk keep-out. A site that fails while building is skipped whole, never half-built.
- Plaster walls with a dark stone base course, a teal zellige tile wainscot with a white cap and a
  blue stripe, a white band, a teal coping course and stepped merlons along the top; tiled corner
  pilasters; arched tile niches with voussoir rings and hanging lanterns on the north and south
  walls; and a south gate with teal-clad piers, a voussoir arch with spandrel fill, open studded
  doors folded back against the wall, a threshold step, outer lanterns and a lit invented riad name
  plaque beside the gate.
- In the middle, a plunge pool built as deck strips round an OPEN basin (never water inside a solid
  slab): teal pool-tile floor and inner walls, this job's glossy teal water 40 cm below the deck,
  proud pale-stone coping with a teal tile upper course, submerged entry steps at the west end, an
  underwater bench ledge along the north wall, small wall spouts with falling sheets and foam on
  the east side, and a tiled fountain pedestal standing in the water. A teal-and-blue tile border
  and a stepped diamond medallion inlay the deck, with a tiled path from the gate to the pool.
- Around it: orange trees in square tiled planters (four at the pool corners, two flanking the
  gate path) with branch limbs, layered green canopies and orange fruit; a long flower bed along
  the west wall; two loungers on the west deck facing the water; cushioned stone banquettes facing
  the pool on the north and south walls; two low brass tea-tray tables on rugs with floor cushions
  facing them, teapots and amber tea glasses; two lantern posts; festoon string lights sagging
  across the pool; and three capped warm point lights (pool, tea bar, gate).
- A tea bar against the east wall facing west across the pool: teal tile back-bar alcove with two
  glass shelves, a warm glow strip and rows of bottles and tea glasses, a stone counter with a
  striped tile front, pale top and brass foot rail, four stools facing it, a samovar and a bowl of
  oranges on the counter, a striped teal-and-cream canopy on four posts with hanging lanterns,
  and the lit invented tea-bar name on the canopy fascia.
Repeated parts are instanced (one ISM actor per part and material). No people, no real brands,
no browns (sand plaster, teal/blue zellige tile, white stone, brass and dark metal instead).

Run in the live editor (PC session only, after jobs 113 Old Town and 115 Garden District):
    py "Scripts/par_riad_courtyards.py"
Log: par_riad_courtyards.txt next to this script. Safe to re-run: it makes or loads its own
materials and checks the text material first (a missing asset stops the run before anything is
destroyed), then destroys only prc2x_ actors and rebuilds the same riads on the same blocks.
Model: Muse Ember 1.1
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

P = "prc2x_"
FOLDER = "City/Paradise/RiadCourtyards"
ASSETS = "/Game/City/Paradise/RiadCourtyards"

# This job's own materials, made in ASSETS below (name, linear rgb, roughness, metallic, emissive
# multiplier or None). Flat colours only; the zellige tile read comes from the teal/blue/green
# palette, gloss and the geometry (wainscots, borders, medallions, striped fronts).
MAT_SPECS = {
    "plaster": ("M_Prc2x_PlasterSand", (0.66, 0.59, 0.47), 0.85, 0.0, None),
    "plaster_white": ("M_Prc2x_PlasterWhite", (0.80, 0.77, 0.70), 0.80, 0.0, None),
    "stone_pale": ("M_Prc2x_StonePale", (0.68, 0.67, 0.63), 0.65, 0.0, None),
    "stone_dark": ("M_Prc2x_StoneDark", (0.10, 0.11, 0.12), 0.55, 0.0, None),
    "paver": ("M_Prc2x_Paver", (0.62, 0.60, 0.55), 0.75, 0.0, None),
    "paver_dark": ("M_Prc2x_PaverDark", (0.22, 0.23, 0.24), 0.70, 0.0, None),
    "zellige_teal": ("M_Prc2x_ZelligeTeal", (0.015, 0.30, 0.28), 0.28, 0.0, None),
    "zellige_blue": ("M_Prc2x_ZelligeBlue", (0.03, 0.13, 0.38), 0.28, 0.0, None),
    "zellige_emerald": ("M_Prc2x_ZelligeEmerald", (0.03, 0.32, 0.17), 0.28, 0.0, None),
    "pool_tile": ("M_Prc2x_PoolTile", (0.05, 0.42, 0.46), 0.18, 0.0, None),
    "pool_water": ("M_Prc2x_PoolWater", (0.010, 0.17, 0.21), 0.06, 0.0, 0.35),
    "brass": ("M_Prc2x_Brass", (0.52, 0.38, 0.14), 0.35, 1.0, None),
    "black_metal": ("M_Prc2x_BlackMetal", (0.020, 0.020, 0.022), 0.45, 0.8, None),
    "dark_metal": ("M_Prc2x_DarkMetal", (0.08, 0.09, 0.10), 0.40, 0.9, None),
    "steel": ("M_Prc2x_Steel", (0.50, 0.52, 0.54), 0.30, 1.0, None),
    "leaf": ("M_Prc2x_Leaf", (0.045, 0.26, 0.07), 0.85, 0.0, None),
    "leaf_light": ("M_Prc2x_LeafLight", (0.10, 0.38, 0.11), 0.85, 0.0, None),
    "trunk": ("M_Prc2x_Trunk", (0.10, 0.09, 0.075), 0.95, 0.0, None),
    "orange": ("M_Prc2x_Orange", (0.95, 0.42, 0.04), 0.45, 0.0, 0.25),
    "soil": ("M_Prc2x_Soil", (0.035, 0.030, 0.028), 0.95, 0.0, None),
    "cushion_teal": ("M_Prc2x_CushionTeal", (0.02, 0.28, 0.26), 0.90, 0.0, None),
    "cushion_navy": ("M_Prc2x_CushionNavy", (0.03, 0.08, 0.28), 0.90, 0.0, None),
    "cushion_cream": ("M_Prc2x_CushionCream", (0.78, 0.72, 0.58), 0.90, 0.0, None),
    "cushion_saffron": ("M_Prc2x_CushionSaffron", (0.85, 0.52, 0.08), 0.90, 0.0, None),
    "rug_red": ("M_Prc2x_RugRed", (0.38, 0.06, 0.07), 0.95, 0.0, None),
    "awning_teal": ("M_Prc2x_AwningTeal", (0.02, 0.30, 0.28), 0.85, 0.0, None),
    "awning_cream": ("M_Prc2x_AwningCream", (0.80, 0.75, 0.62), 0.85, 0.0, None),
    "glow_warm": ("M_Prc2x_GlowWarm", (1.00, 0.62, 0.28), 0.40, 0.0, 3.0),
    "lantern_glass": ("M_Prc2x_LanternGlass", (1.00, 0.70, 0.32), 0.30, 0.0, 2.2),
    "tea_glass": ("M_Prc2x_TeaGlass", (0.55, 0.28, 0.05), 0.15, 0.0, 0.35),
    "bottle_green": ("M_Prc2x_BottleGreen", (0.03, 0.28, 0.12), 0.15, 0.0, 0.25),
    "shelf_glow": ("M_Prc2x_ShelfGlow", (1.00, 0.75, 0.42), 0.40, 0.0, 2.0),
    "wire": ("M_Prc2x_Wire", (0.04, 0.04, 0.045), 0.60, 0.5, None),
    "mirror_glass": ("M_Prc2x_MirrorGlass", (0.35, 0.50, 0.55), 0.08, 0.4, 0.15),
}
# The one reused asset: the city's lit-sign text material (assigned to our own signs, never edited).
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

RIAD_NAMES = ["RIAD TIZIRI", "DAR ZELLIGE", "RIAD NUR", "CASA ATLAS"]
TEA_NAMES = ["MINT & SAFFRON", "THE ATLAS TEA ROOM", "ZELLIGE TEA BAR", "DAR CHAY"]

SITE_W, SITE_D = 3200.0, 2400.0     # one riad court, 32 x 24 m (local x by y at yaw 0)
MARGIN = 400.0                      # extra clear box round the walls (checked and claimed)
BLOCK_KEEP = 2000.0                 # keep the claimed box this far inside the block line
FLAT_TOL = 300.0                    # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_RIADS = 3
MAX_LIGHTS = 9                      # three per riad: pool, tea bar, gate
WALL_TOP = 300.0                    # plaster body top above the court (band, coping and merlons sit on it)
POOL_W, POOL_D = 1200.0, 750.0      # plunge-pool basin opening (x by y)
POOL_CX = -300.0                    # pool centre offset west, leaving the tea deck at the east end

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]
_text_mat = [None]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
MP = unreal.MaterialProperty

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ own materials
def make_mat(key, name, rgb, rough, metal, emit):
    """One flat material of this job's own, in ASSETS. An existing one is loaded back as it stands,
    so a re-run keeps the first build's colours and never touches another job's assets."""
    path = f"{ASSETS}/{name}"
    if eal.does_asset_exist(path):
        mat = unreal.load_asset(path)
        if mat is not None:
            M[key] = mat
            return mat
    mat = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if mat is None:
        raise RuntimeError(f"could not create material {path}")
    try:
        mat.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: instanced-mesh use not set ({e})")
    col = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(mat)
    M[key] = mat
    return mat


def load_materials():
    """Own materials first, the shared text material checked too: anything missing stops the run
    before anything is destroyed (RULES checklist items 4 and 8)."""
    for key, (name, rgb, rough, metal, emit) in MAT_SPECS.items():
        make_mat(key, name, rgb, rough, metal, emit)
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    _text_mat[0] = unreal.load_asset(TEXT_MAT)
    if _text_mat[0] is None:
        raise RuntimeError(f"required text material did not load: {TEXT_MAT}")
    for mesh in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(mesh) is None:
            raise RuntimeError(f"required engine mesh missing: {mesh}")
    log(f"materials: {len(M)} own materials in {ASSETS}, text material loaded, none shared edited")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is None:
            continue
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


NO_SHADOW = ("glow", "glass", "lantern", "water", "wire", "shelf", "tea", "orange")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A riad builds into its own Batch, merged
    into the run batch only when the whole riad succeeds.

    NOTE: box/cyl/ell/cone take centre positions and full sizes (engine-centred shapes:
    cube 100 cm, cylinder 100 cm tall and across, sphere 100 cm, cone 100 cm across and
    tall), while Frame.box takes bottom/top heights above the frame. They must not be mixed up.
    """

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MAT_SPECS:
            raise KeyError(f"material key {mk!r} is not in MAT_SPECS")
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

    def cone(self, label, mk, x, y, zc, diam, height, yaw=0.0, pitch=0.0, roll=0.0):
        if min(diam, height) < 0.5:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, pitch, roll, diam / 100.0, diam / 100.0, height / 100.0))

    def seg(self, label, mk, p1, p2, thick=2.2):
        """A thin straight bar between two world points (branches, string-light wire runs).
        Positive pitch raises local +x, as the city scripts record."""
        dx, dy, dz = p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]
        length = math.sqrt(dx * dx + dy * dy + dz * dz)
        if length < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(label, mk, (p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0, (p1[2] + p2[2]) / 2.0,
                 length, thick, thick, yaw, pitch, 0.0)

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
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][2] or "", kv[0][1])):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            mname = mesh.rsplit("/", 1)[-1] if isinstance(mesh, str) else mesh.get_name()
            ism_actor(f"{label}_{mk or 'mesh'}_{mname}", mesh, M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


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
    box() takes bottom/top heights above the frame; boxc() takes a centre height.
    Courtyard frames sit at oz 0 with absolute z heights; furniture sub-frames carry
    the deck height in oz and take small relative heights."""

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

    def cone(self, label, mk, lx, ly, zc, diam, height, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + zc, diam, height, self.yaw + yaw, pitch, roll)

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
def hanging_lantern(f, lx, ly, z_top, drop=34.0):
    """A Moroccan hanging lantern: cord, brass cap and base rings, warm glass core, finial."""
    f.cyl("lantern_cord", "black_metal", lx, ly, z_top - drop, z_top, 1.6)
    f.cyl("lantern_ring", "brass", lx, ly, z_top - drop - 4.0, z_top - drop, 8.0)
    f.cyl("lantern_glass", "lantern_glass", lx, ly, z_top - drop - 30.0, z_top - drop - 4.0, 10.0)
    f.cyl("lantern_base", "brass", lx, ly, z_top - drop - 34.0, z_top - drop - 30.0, 11.0)
    f.ell("lantern_finial", "brass", lx, ly, z_top - drop - 38.0, 3.5, 3.5, 5.0)
    bump("hanging lanterns")


def lantern_post(f, lx, ly, z0):
    """A standing lantern post: stepped base, pole, caged warm lantern and a conical cap."""
    f.cyl("post_base", "black_metal", lx, ly, z0 - 2.0, z0 + 34.0, 17.0)
    f.cyl("post_pole", "black_metal", lx, ly, z0 + 30.0, z0 + 238.0, 5.0)
    f.cyl("post_collar", "brass", lx, ly, z0 + 196.0, z0 + 204.0, 7.5)
    f.box("post_lantern_frame", "black_metal", lx, ly, z0 + 238.0, z0 + 244.0, 34.0, 34.0)
    f.box("post_lantern_glass", "lantern_glass", lx, ly, z0 + 244.0, z0 + 282.0, 27.0, 27.0)
    f.box("post_lantern_frame", "black_metal", lx, ly, z0 + 282.0, z0 + 288.0, 34.0, 34.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("post_lantern_bar", "black_metal", lx + sx * 14.5, ly + sy * 14.5,
                  z0 + 244.0, z0 + 282.0, 3.0, 3.0)
    f.cone("post_cap", "black_metal", lx, ly, z0 + 303.0, 54.0, 30.0)
    f.ell("post_finial", "brass", lx, ly, z0 + 322.0, 4.0, 4.0, 6.0)
    bump("lantern posts")


def orange_tree(f, rng, lx, ly, z0, s=1.0):
    """An orange tree in a square tiled planter: teal tile band, soil, trunk with limbs,
    layered canopies and orange fruit."""
    pf = f.sub(lx, ly, 0.0, z0)
    pf.box("orange_planter", "plaster_white", 0.0, 0.0, -2.0, 56.0, 150.0, 150.0)
    for (bx, by, sx, sy) in ((0.0, -77.0, 156.0, 5.0), (0.0, 77.0, 156.0, 5.0),
                             (-77.0, 0.0, 5.0, 156.0), (77.0, 0.0, 5.0, 156.0)):
        pf.box("orange_planter_tile", "zellige_teal", bx, by, 30.0, 50.0, sx, sy)
    pf.box("orange_planter_lip", "stone_pale", 0.0, 0.0, 56.0, 66.0, 166.0, 166.0)
    pf.box("orange_soil", "soil", 0.0, 0.0, 56.0, 63.0, 134.0, 134.0)
    # trunk and three limbs reaching into the canopy (world segments, so the tilt is exact)
    wx, wy = pf.world(0.0, 0.0)
    top = (wx, wy, z0 + 195.0 * s)
    pf.cyl("orange_trunk", "trunk", 0.0, 0.0, 58.0, 195.0 * s, 10.0 * s)
    canopy = [(0.0, 0.0, 292.0, 98.0, 92.0, 76.0),
              (68.0, 42.0, 256.0, 66.0, 62.0, 54.0),
              (-62.0, -48.0, 262.0, 68.0, 64.0, 56.0),
              (10.0, -72.0, 330.0, 62.0, 58.0, 50.0)]
    for (cx0, cy0, cz, rx, ry, rz) in canopy[:3]:
        ex, ey = pf.world(cx0, cy0)
        pf.b.seg("orange_limb", "trunk", top, (ex, ey, z0 + (cz - 18.0) * s), 9.0 * s)
    for (cx0, cy0, cz, rx, ry, rz) in canopy:
        pf.ell("orange_canopy", "leaf" if cz > 280.0 else "leaf_light", cx0 * s, cy0 * s, cz * s,
               rx * s, ry * s, rz * s, yaw=rng.uniform(0.0, 360.0))
    for _ in range(13):      # oranges dot the main canopy surface
        a = rng.uniform(0.0, 2.0 * math.pi)
        rr = rng.uniform(58.0, 100.0) * s
        pf.ell("orange_fruit", "orange", math.cos(a) * rr, math.sin(a) * rr * 0.92,
               292.0 * s + rng.uniform(-52.0, 52.0) * s, 7.5 * s, 7.5 * s, 7.0 * s)
    bump("orange trees")
    bump("orange fruit", 13)


def tea_tray_set(f, rng, lx, ly, z0):
    """A low brass tea tray on a rug: tray table with teapot and tea glasses, floor cushions
    ringed round it facing inward."""
    tf = f.sub(lx, ly, 0.0, z0)
    # rug: deep red field, teal border strips, top 1 cm proud at each step so nothing is coplanar
    tf.box("rug", "rug_red", 0.0, 0.0, 0.0, 2.0, 340.0, 280.0)
    for (bx, by, sx, sy) in ((0.0, -128.0, 340.0, 24.0), (0.0, 128.0, 340.0, 24.0),
                             (-158.0, 0.0, 24.0, 232.0), (158.0, 0.0, 24.0, 232.0)):
        tf.box("rug_border", "zellige_teal", bx, by, 2.0, 3.0, sx, sy)
    tf.cyl("tray_pedestal", "black_metal", 0.0, 0.0, 3.0, 44.0, 5.0)
    tf.cyl("tray_foot", "black_metal", 0.0, 0.0, 3.0, 6.0, 26.0)
    tf.cyl("tray_top", "brass", 0.0, 0.0, 44.0, 48.0, 52.0)
    tf.cyl("tray_rim", "brass", 0.0, 0.0, 48.0, 52.0, 54.0)
    # teapot: squat brass body, lid knob and a short spout block to the north
    tf.ell("teapot", "brass", -12.0, 8.0, 60.0, 17.0, 17.0, 12.0)
    tf.cyl("teapot_lid", "steel", -12.0, 8.0, 70.0, 75.0, 5.0)
    tf.box("teapot_spout", "brass", -12.0, 30.0, 58.0, 66.0, 7.0, 16.0)
    for (gx, gy) in ((22.0, -16.0), (30.0, 14.0), (-34.0, -20.0)):
        tf.cyl("tea_glass", "tea_glass", gx, gy, 52.0, 62.0, 4.6)
    cushions = ("cushion_teal", "cushion_saffron", "cushion_navy", "cushion_cream")
    for k in range(4):
        a = k * 90.0 + 30.0 + rng.uniform(-8.0, 8.0)
        cx0, cy0 = rel(0.0, 0.0, a, 112.0, 0.0)
        cf = tf.sub(cx0, cy0, a + 180.0, 3.0)   # each cushion faces the tray
        cf.box("floor_cushion", cushions[k % 4], 0.0, 0.0, 0.0, 20.0, 62.0, 62.0)
        cf.box("floor_cushion_top", cushions[(k + 2) % 4], 0.0, 0.0, 20.0, 24.0, 50.0, 50.0)
    bump("tea tray sets")


def banquette(f, lx, ly, z0, yaw, length, mk):
    """A cushioned stone banquette facing local +x: stone base, seat cushion, back cushions
    and throw pillows against the back."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("banquette_base", "stone_pale", 0.0, 0.0, 0.0, 42.0, 72.0, length)
    bf.box("banquette_seat", mk, 2.0, 0.0, 42.0, 56.0, 64.0, length - 16.0)
    bf.box("banquette_back", mk, -40.0, 0.0, 56.0, 118.0, 16.0, length - 16.0)
    bf.box("banquette_back_top", "plaster_white", -40.0, 0.0, 118.0, 126.0, 22.0, length - 8.0)
    n = max(2, int(length / 260.0))
    for i in range(n):
        py = -length / 2.0 + (i + 0.5) * length / n
        bf.boxc("throw_pillow", "cushion_saffron" if i % 2 else "cushion_cream",
                -24.0, py, 76.0, 30.0, 52.0, 40.0, yaw=18.0 if i % 2 else -18.0)
    bump("banquettes")


def lounger(f, lx, ly, z0, yaw):
    """A poolside lounger facing local +x: low frame, cushion deck, raised backrest at the -x end."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lounger_frame", "dark_metal", 0.0, 0.0, 20.0, 27.0, 195.0, 66.0)
    lf.box("lounger_cushion", "cushion_cream", 8.0, 0.0, 27.0, 36.0, 180.0, 58.0)
    lf.boxc("lounger_back", "cushion_cream", -108.0, 0.0, 66.0, 125.0, 58.0, 9.0, yaw=180.0, pitch=36.0)
    for dx in (-85.0, 85.0):
        for dy in (-26.0, 26.0):
            lf.box("lounger_leg", "dark_metal", dx, dy, 0.0, 20.0, 6.0, 6.0)
    bump("loungers")


def string_span(f, p1_local, p2_local, pz, sag=55.0, step=110.0):
    """One sagging festoon span between two local points at absolute height pz: segmented wire
    through points on a sine sag, with a warm bulb at each step."""
    x1, y1 = f.world(p1_local[0], p1_local[1])
    x2, y2 = f.world(p2_local[0], p2_local[1])
    span = math.hypot(x2 - x1, y2 - y1)
    n = max(2, int(span / step))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, pz - sag * math.sin(math.pi * t)))
    for i in range(n):
        f.b.seg("string_wire", "wire", pts[i], pts[i + 1], 2.0)
    for i in range(1, n):
        gx, gy, gz = pts[i]
        f.b.cyl("string_holder", "black_metal", gx, gy, gz - 2.0, 4.0, 1.4)
        f.b.ell("string_bulb", "glow_warm", gx, gy, gz - 11.0, 4.2, 4.2, 6.0)
        bump("string bulbs")
    bump("string spans")


# ------------------------------------------------------------------ deck, tiles and plunge pool
def build_deck_pool(f, court, foot):
    """Deck strips round the open pool basin, tiled basin, water, coping, submerged steps and bench,
    fountain pedestal, east spouts, tile border and medallion, and the gate path."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    bw, bd = POOL_W, POOL_D
    px0, px1 = POOL_CX - bw / 2.0, POOL_CX + bw / 2.0
    py0, py1 = -bd / 2.0, bd / 2.0
    strips = [
        (0.0, (-hd + py0) / 2.0, 2 * hw, py0 - (-hd)),
        (0.0, (py1 + hd) / 2.0, 2 * hw, hd - py1),
        ((-hw + px0) / 2.0, 0.0, px0 - (-hw), bd),
        ((px1 + hw) / 2.0, 0.0, hw - px1, bd),
    ]
    for (sx_c, sy_c, sx_l, sy_l) in strips:
        if sx_l <= 0 or sy_l <= 0:
            continue
        f.box("deck_body", "stone_dark", sx_c, sy_c, foot, court - 4.0, sx_l, sy_l)
        f.box("deck_slab", "paver", sx_c, sy_c, court - 4.0, court, sx_l, sy_l)
    # basin floor and inner walls (the water sits in an open basin, never inside a solid deck)
    f.box("pool_floor", "pool_tile", POOL_CX, 0.0, court - 172.0, court - 152.0, bw + 60.0, bd + 60.0)
    f.box("pool_wall", "zellige_teal", POOL_CX, py0 - 10.0, court - 152.0, court - 18.0, bw + 40.0, 20.0)
    f.box("pool_wall", "zellige_teal", POOL_CX, py1 + 10.0, court - 152.0, court - 18.0, bw + 40.0, 20.0)
    f.box("pool_wall", "zellige_teal", px0 - 10.0, 0.0, court - 152.0, court - 18.0, 20.0, bd + 40.0)
    f.box("pool_wall", "zellige_teal", px1 + 10.0, 0.0, court - 152.0, court - 18.0, 20.0, bd + 40.0)
    # open water, its top 40 cm below deck level so the tiled edge reads in it
    f.box("pool_water", "pool_water", POOL_CX, 0.0, court - 43.0, court - 40.0, bw - 12.0, bd - 12.0)
    # proud pale-stone coping round the water, with a stepped teal tile upper course
    f.box("pool_coping", "stone_pale", POOL_CX, py0 - 28.0, court, court + 11.0, bw + 112.0, 56.0)
    f.box("pool_coping", "stone_pale", POOL_CX, py1 + 28.0, court, court + 11.0, bw + 112.0, 56.0)
    f.box("pool_coping", "stone_pale", px0 - 28.0, 0.0, court, court + 11.0, 56.0, bd + 56.0)
    f.box("pool_coping", "stone_pale", px1 + 28.0, 0.0, court, court + 11.0, 56.0, bd + 56.0)
    f.box("pool_coping_top", "zellige_teal", POOL_CX, py0 - 28.0, court + 11.0, court + 15.0, bw + 92.0, 38.0)
    f.box("pool_coping_top", "zellige_teal", POOL_CX, py1 + 28.0, court + 11.0, court + 15.0, bw + 92.0, 38.0)
    f.box("pool_coping_top", "zellige_teal", px0 - 28.0, 0.0, court + 11.0, court + 15.0, 38.0, bd + 38.0)
    f.box("pool_coping_top", "zellige_teal", px1 + 28.0, 0.0, court + 11.0, court + 15.0, 38.0, bd + 38.0)
    # submerged entry steps at the west end, stepping down through the waterline
    for k in range(3):
        top_k = court - 18.0 - k * 42.0
        f.box("pool_step", "pool_tile", px0 + 30.0 + k * 62.0, 0.0, top_k - 16.0, top_k, 64.0, bd - 140.0)
    # underwater bench ledge along the north wall, its top just under the water so it reads through it
    f.box("pool_bench", "pool_tile", POOL_CX - 80.0, py1 - 62.0, court - 152.0, court - 47.0, 860.0, 124.0)
    # fountain pedestal standing in the water east of centre: tiled column, stone bowl, jet and foam
    fx = POOL_CX + 280.0
    f.cyl("fountain_column", "pool_tile", fx, 0.0, court - 152.0, court + 16.0, 52.0)
    f.cyl("fountain_bowl", "stone_pale", fx, 0.0, court + 16.0, court + 28.0, 96.0)
    f.cyl("fountain_bowl_water", "pool_water", fx, 0.0, court + 28.0, court + 31.0, 84.0)
    f.cone("fountain_jet", "pool_water", fx, 0.0, court + 66.0, 30.0, 72.0)
    f.ell("fountain_foam", "plaster_white", fx, 0.0, court + 33.0, 30.0, 30.0, 4.0)
    # two wall spouts on the east coping spilling into the pool
    for sy0 in (-210.0, 210.0):
        f.box("spout_block", "stone_pale", px1 + 26.0, sy0, court + 11.0, court + 42.0, 52.0, 64.0)
        f.box("spout_lip", "brass", px1 - 8.0, sy0, court + 30.0, court + 37.0, 60.0, 30.0)
        f.box("spout_sheet", "pool_water", px1 - 34.0, sy0, court - 39.0, court + 30.0, 6.0, 26.0)
        f.ell("spout_foam", "plaster_white", px1 - 40.0, sy0, court - 38.0, 26.0, 20.0, 3.5)
    # teal tile border inlay round the coping, and a stepped diamond medallion on the east deck
    off = 118.0
    f.box("tile_border", "zellige_blue", POOL_CX, py0 - off, court, court + 2.0, bw + 2 * off, 34.0)
    f.box("tile_border", "zellige_blue", POOL_CX, py1 + off, court, court + 2.0, bw + 2 * off, 34.0)
    f.box("tile_border", "zellige_blue", px0 - off, 0.0, court, court + 2.0, 34.0, bd + 2 * off)
    f.box("tile_border", "zellige_blue", px1 + off, 0.0, court, court + 2.0, 34.0, bd + 2 * off)
    f.boxc("medallion", "zellige_teal", 760.0, 0.0, court + 1.0, 230.0, 230.0, 2.0, yaw=45.0)
    f.boxc("medallion", "zellige_blue", 760.0, 0.0, court + 2.75, 158.0, 158.0, 1.5, yaw=45.0)
    f.boxc("medallion", "plaster_white", 760.0, 0.0, court + 4.0, 78.0, 78.0, 1.0, yaw=45.0)
    # pale path from the gate to the pool's south coping, teal edge strips and diamond way tiles
    f.box("gate_path", "plaster_white", 0.0, (-hd + py0 - 56.0) / 2.0, court, court + 3.0,
          280.0, (py0 - 56.0) - (-hd))
    for ex in (-152.0, 152.0):
        f.box("path_edge", "zellige_teal", ex, (-hd + py0 - 56.0) / 2.0, court, court + 3.0,
              24.0, (py0 - 56.0) - (-hd))
    wy = -hd + 220.0
    while wy < py0 - 120.0:
        f.boxc("path_tile", "zellige_blue", 0.0, wy, court + 4.0, 66.0, 66.0, 2.0, yaw=45.0)
        wy += 230.0
    f.box("gate_step", "stone_pale", 0.0, -hd - 80.0, court - 40.0, court + 4.0, 520.0, 140.0)
    bump("plunge pools")


# ------------------------------------------------------------------ walls, niches and gate
def wall_segment(f, court, cx0, cy0, sx, sy, wainscot_face):
    """One straight wall run: dark base, plaster body, white band, teal coping, and the zellige
    wainscot (teal field, blue stripe, white cap) proud of its court face. wainscot_face is
    (dx, dy) pointing into the court, or None for a run with no wainscot (the tea-bar wall)."""
    f.box("wall_base", "stone_dark", cx0, cy0, court, court + 28.0, sx + 14.0, sy + 14.0)
    f.box("wall_body", "plaster", cx0, cy0, court + 28.0, court + WALL_TOP, sx, sy)
    f.box("wall_band", "plaster_white", cx0, cy0, court + WALL_TOP, court + WALL_TOP + 18.0, sx + 10.0, sy + 10.0)
    f.box("wall_cope", "zellige_teal", cx0, cy0, court + WALL_TOP + 18.0, court + WALL_TOP + 34.0, sx + 16.0, sy + 16.0)
    if wainscot_face is not None:
        dx, dy = wainscot_face
        if dx:
            fx0 = cx0 + dx * (sx / 2.0 + 3.0)
            f.box("wall_wainscot", "zellige_teal", fx0, cy0, court + 30.0, court + 118.0, 6.0, sy - 4.0)
            f.box("wall_wainscot_stripe", "zellige_blue", cx0 + dx * (sx / 2.0 + 7.0), cy0,
                  court + 88.0, court + 98.0, 2.0, sy - 4.0)
            f.box("wall_wainscot_cap", "plaster_white", cx0 + dx * (sx / 2.0 + 5.0), cy0,
                  court + 118.0, court + 126.0, 10.0, sy - 4.0)
        else:
            fy0 = cy0 + dy * (sy / 2.0 + 3.0)
            f.box("wall_wainscot", "zellige_teal", cx0, fy0, court + 30.0, court + 118.0, sx - 4.0, 6.0)
            f.box("wall_wainscot_stripe", "zellige_blue", cx0, cy0 + dy * (sy / 2.0 + 7.0),
                  court + 88.0, court + 98.0, sx - 4.0, 2.0)
            f.box("wall_wainscot_cap", "plaster_white", cx0, cy0 + dy * (sy / 2.0 + 5.0),
                  court + 118.0, court + 126.0, sx - 4.0, 10.0)


def merlon_run(f, court, x0, x1, y0, y1):
    """Stepped merlons along a wall top between two local corners (one of x/y is constant)."""
    top = court + WALL_TOP + 34.0
    if x1 - x0 >= y1 - y0:
        n = max(2, int((x1 - x0) / 140.0))
        for i in range(n):
            mx = x0 + (i + 0.5) * (x1 - x0) / n
            f.box("merlon", "plaster_white", mx, (y0 + y1) / 2.0, top, top + 34.0, 46.0, 26.0)
            f.box("merlon_cap", "zellige_emerald", mx, (y0 + y1) / 2.0, top + 34.0, top + 40.0, 36.0, 20.0)
    else:
        n = max(2, int((y1 - y0) / 140.0))
        for i in range(n):
            my = y0 + (i + 0.5) * (y1 - y0) / n
            f.box("merlon", "plaster_white", (x0 + x1) / 2.0, my, top, top + 34.0, 26.0, 46.0)
            f.box("merlon_cap", "zellige_emerald", (x0 + x1) / 2.0, my, top + 34.0, top + 40.0, 20.0, 36.0)
    bump("merlons")


def arch_niche(f, court, nx, wall_y, inward):
    """An arched tile niche on a north/south wall inner face: sill, teal panel, voussoir ring
    with spandrel fill, side pilasters and a hanging lantern inside."""
    fy = wall_y + inward * 3.0
    spring = court + 185.0
    r = 60.0
    f.box("niche_sill", "plaster_white", nx, wall_y + inward * 8.0, court + 52.0, court + 64.0, 172.0, 24.0)
    f.box("niche_panel", "zellige_blue", nx, fy, court + 64.0, spring, 128.0, 6.0)
    ncol = 5
    col_w = 2.0 * r / ncol
    for j in range(ncol):
        u = -r + (j + 0.5) * col_w
        z_arch = spring + math.sqrt(max(r * r - u * u, 0.0))
        f.box("niche_fill", "zellige_blue", nx + u, fy, z_arch - 6.0, spring + r, col_w + 3.0, 6.0)
    for j in range(7):
        a = 15.0 + j * 25.0
        ar = math.radians(a)
        ux = nx + (r + 13.0) * math.cos(ar)
        uz = spring + (r + 13.0) * math.sin(ar)
        mk = "plaster_white" if j % 2 == 0 else "zellige_teal"
        f.boxc("niche_ring", mk, ux, wall_y + inward * 6.0, uz, 34.0, 14.0, 24.0, pitch=a - 90.0)
    for px in (-76.0, 76.0):
        f.box("niche_pilaster", "plaster_white", nx + px, wall_y + inward * 5.0,
              court + 52.0, spring + r, 16.0, 10.0)
    hanging_lantern(f, nx, wall_y + inward * 20.0, spring + r - 4.0, drop=30.0)
    bump("niches")


def build_gate(f, court, hd, riad_name):
    """The south gate: teal-clad piers, a voussoir arch with spandrel fill and teal coping over
    the opening, studded doors folded back inside, outer lanterns, a lit name plaque beside the
    opening and its gate light."""
    gy = -hd + 20.0
    for px in (-175.0, 175.0):
        f.box("gate_pier", "zellige_teal", px, gy, court, court + 140.0, 70.0, 56.0)
        f.box("gate_pier_cap", "stone_pale", px, gy, court + 140.0, court + 154.0, 86.0, 70.0)
        f.cyl("gate_pier_stud", "brass", px, gy - 32.0, court + 80.0, court + 92.0, 5.0)
    # arch ring over the opening (alternating white stone and teal voussoirs) plus spandrel fill;
    # spring + radius stays under the wall band, so the fill meets the plaster body top cleanly
    spring = court + 140.0
    r = 140.0
    for jx in (-145.0, 145.0):   # jamb fills close the corners between pier caps and the arch curve
        f.box("gate_jamb_fill", "plaster", jx, gy, spring, court + WALL_TOP, 30.0, 40.0)
    ncol = 11
    col_w = 2.0 * r / ncol
    for j in range(ncol):
        u = -r + (j + 0.5) * col_w
        z_arch = spring + math.sqrt(max(r * r - u * u, 0.0))
        f.box("gate_fill", "plaster", u, gy, z_arch - 10.0, court + WALL_TOP, col_w + 4.0, 40.0)
    for j in range(9):
        a = 10.0 + j * 20.0
        ar = math.radians(a)
        ux = (r + 16.0) * math.cos(ar)
        uz = spring + (r + 16.0) * math.sin(ar)
        mk = "stone_pale" if j % 2 == 0 else "zellige_teal"
        f.boxc("gate_ring", mk, ux, gy, uz, 62.0, 58.0, 30.0, pitch=a - 90.0)
    f.box("gate_band", "plaster_white", 0.0, gy, court + WALL_TOP, court + WALL_TOP + 18.0, 400.0, 50.0)
    f.box("gate_cope", "zellige_teal", 0.0, gy, court + WALL_TOP + 18.0, court + WALL_TOP + 34.0, 416.0, 56.0)
    # doors folded back flat against the inner wall either side of the opening, brass studs out
    for sgn in (-1.0, 1.0):
        dxc = sgn * 238.0
        f.box("gate_door", "zellige_emerald", dxc, -hd + 58.0, court, court + 205.0, 150.0, 10.0)
        f.box("gate_door_rail", "brass", dxc, -hd + 65.0, court + 96.0, court + 108.0, 150.0, 3.0)
        for k in range(3):
            for hz in (court + 45.0, court + 160.0):
                f.ell("gate_door_stud", "brass", dxc - 48.0 + k * 48.0, -hd + 66.0, hz, 5.0, 3.0, 5.0)
    # outer wall lanterns flanking the gate, on the south face
    for lx in (-300.0, 300.0):
        f.boxc("gate_lantern", "lantern_glass", lx, -hd - 14.0, court + 205.0, 20.0, 14.0, 30.0)
        f.boxc("gate_lantern_cap", "black_metal", lx, -hd - 14.0, court + 222.0, 26.0, 18.0, 5.0)
        f.boxc("gate_lantern_base", "brass", lx, -hd - 14.0, court + 188.0, 26.0, 18.0, 5.0)
    # lit riad name plaque on the south face east of the gate
    f.box("plaque", "zellige_blue", 620.0, -hd - 6.0, court + 168.0, court + 224.0, 430.0, 12.0)
    f.text("riad_name", riad_name, 620.0, -hd - 15.0, court + 196.0, 27.0, (255, 244, 224), yaw=-90.0)
    f.light("gate_light", 0.0, -hd + 240.0, court + 260.0, 320.0, 1100.0)
    bump("gates")


def build_walls(f, court, riad_name):
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    # south wall in two runs leaving the 300 cm gate opening; north, west and east walls whole
    wall_segment(f, court, (-hw - 150.0) / 2.0, -hd + 20.0, hw - 150.0, 40.0, (0, 1))
    wall_segment(f, court, (150.0 + hw) / 2.0, -hd + 20.0, hw - 150.0, 40.0, (0, 1))
    wall_segment(f, court, 0.0, hd - 20.0, 2 * hw, 40.0, (0, -1))
    wall_segment(f, court, -hw + 20.0, 0.0, 40.0, 2 * hd - 80.0, (1, 0))
    wall_segment(f, court, hw - 20.0, 0.0, 40.0, 2 * hd - 80.0, None)   # tea-bar alcove dresses this face
    # tiled corner pilasters standing proud of both faces
    for (px, py) in ((-hw + 20.0, -hd + 20.0), (hw - 20.0, -hd + 20.0),
                     (-hw + 20.0, hd - 20.0), (hw - 20.0, hd - 20.0)):
        f.box("corner_pilaster", "plaster_white", px, py, court + 28.0, court + WALL_TOP, 64.0, 64.0)
        f.box("corner_pilaster_tile", "zellige_teal", px, py, court + 30.0, court + 126.0, 70.0, 70.0)
        f.box("corner_pilaster_cap", "zellige_teal", px, py, court + WALL_TOP, court + WALL_TOP + 34.0, 74.0, 74.0)
    # stepped merlons along every wall top (the south run passes over the gate coping)
    merlon_run(f, court, -hw, hw, -hd + 20.0, -hd + 20.0)
    merlon_run(f, court, -hw, hw, hd - 20.0, hd - 20.0)
    merlon_run(f, court, -hw + 20.0, -hw + 20.0, -hd + 40.0, hd - 40.0)
    merlon_run(f, court, hw - 20.0, hw - 20.0, -hd + 40.0, hd - 40.0)
    build_gate(f, court, hd, riad_name)
    # niches: three on the north wall, two flanking the gate path on the south wall
    for nx in (-900.0, 0.0, 900.0):
        arch_niche(f, court, nx, hd - 40.0, -1)
    for nx in (-950.0, 950.0):
        arch_niche(f, court, nx, -hd + 40.0, 1)
    bump("walls")


# ------------------------------------------------------------------ the tea bar
def build_tea_bar(f, rng, court, tea_name):
    """A tea bar against the east wall facing west across the pool: tiled alcove with glass
    shelves, glow and bottles, stone counter with a striped tile front and brass rail, stools,
    samovar and oranges on the counter, a striped canopy on posts with hanging lanterns, and
    the lit tea-bar name on the fascia."""
    hw = SITE_W / 2.0
    # back-bar alcove against the east wall (its tile face is the wainscot's replacement here)
    f.box("bar_alcove", "zellige_teal", hw - 58.0, 0.0, court, court + 238.0, 52.0, 1000.0)
    f.box("bar_alcove_inset", "zellige_blue", hw - 88.0, 0.0, court + 54.0, court + 196.0, 6.0, 840.0)
    f.box("bar_alcove_band", "plaster_white", hw - 58.0, 0.0, court + 238.0, court + 252.0, 64.0, 1040.0)
    for k in range(5):      # stepped tile crest along the alcove top
        cy0 = -400.0 + k * 200.0
        f.boxc("bar_crest", "zellige_emerald" if k % 2 else "zellige_blue", hw - 58.0, cy0,
               court + 266.0, 44.0, 44.0, 30.0, yaw=45.0)
    # glass shelves with a warm glow behind them and bottles and tea glasses on them
    for k in range(2):
        sz = court + 86.0 + k * 58.0
        f.box("bar_shelf_glow", "shelf_glow", hw - 98.0, 0.0, sz + 3.0, sz + 6.0, 8.0, 820.0)
        f.box("bar_shelf", "mirror_glass", hw - 112.0, 0.0, sz, sz + 3.0, 38.0, 860.0)
        for j in range(9):
            boty = -380.0 + j * 95.0 + rng.uniform(-6.0, 6.0)
            bh = rng.uniform(20.0, 30.0)
            mk = "bottle_green" if j % 3 == 0 else ("tea_glass" if j % 3 == 1 else "mirror_glass")
            f.cyl("bar_bottle", mk, hw - 112.0, boty, sz + 3.0, sz + 3.0 + bh, rng.uniform(3.4, 4.6))
    # counter: recessed toe kick, stone body, striped tile front, pale top, brass foot rail
    cx = hw - 420.0
    f.box("bar_kick", "black_metal", cx, 0.0, court, court + 10.0, 92.0, 940.0)
    f.box("bar_body", "stone_pale", cx, 0.0, court + 10.0, court + 108.0, 122.0, 1000.0)
    for j in range(11):
        sy0 = -450.0 + j * 90.0
        mk = "zellige_teal" if j % 2 == 0 else "zellige_blue"
        f.box("bar_front_tile", mk, cx - 64.0, sy0, court + 22.0, court + 98.0, 5.0, 74.0)
    f.box("bar_top", "plaster_white", cx, 0.0, court + 108.0, court + 116.0, 172.0, 1060.0)
    f.boxc("bar_footrail", "brass", cx - 84.0, 0.0, court + 32.0, 6.0, 940.0, 6.0)
    for sy0 in (-340.0, 0.0, 340.0):
        f.boxc("bar_rail_arm", "brass", cx - 76.0, sy0, court + 32.0, 14.0, 6.0, 3.0)
    # stools facing the counter (+x local): seat, pole, base and a backrest on the west side
    for sy0 in (-360.0, -120.0, 120.0, 360.0):
        sf = f.sub(cx - 168.0, sy0, 0.0, court)
        sf.cyl("bar_stool_seat", "cushion_teal", 0.0, 0.0, 62.0, 72.0, 23.0)
        sf.cyl("bar_stool_pole", "black_metal", 0.0, 0.0, 6.0, 58.0, 3.2)
        sf.cyl("bar_stool_base", "black_metal", 0.0, 0.0, 0.0, 8.0, 21.0)
        sf.box("bar_stool_back", "dark_metal", -24.0, 0.0, 72.0, 112.0, 5.0, 40.0)
        bump("bar stools")
    # samovar and a bowl of oranges on the counter, plus a row of poured tea glasses
    f.cyl("samovar", "brass", cx, -400.0, court + 116.0, court + 168.0, 27.0)
    f.cone("samovar_lid", "brass", cx, -400.0, court + 178.0, 30.0, 22.0)
    f.cyl("samovar_tap", "steel", cx - 30.0, -400.0, court + 128.0, court + 138.0, 3.5)
    f.ell("orange_bowl", "brass", cx, 380.0, court + 122.0, 34.0, 34.0, 12.0)
    for (ox, oy) in ((0.0, 0.0), (16.0, 10.0), (-15.0, 12.0), (4.0, -18.0)):
        f.ell("bowl_orange", "orange", cx + ox, 380.0 + oy, court + 136.0, 9.0, 9.0, 8.5)
    for j in range(5):
        f.cyl("counter_tea_glass", "tea_glass", cx - 40.0, -140.0 + j * 55.0,
              court + 116.0, court + 127.0, 4.6)
    # canopy on four posts, striped teal-and-cream panels tilted down toward the pool
    for px in (cx - 110.0, cx + 330.0):
        for py in (-550.0, 550.0):
            f.box("bar_post", "black_metal", px, py, court, court + 272.0, 14.0, 14.0)
    for k in range(8):
        py = -472.0 + k * 135.0
        mk = "awning_teal" if k % 2 == 0 else "awning_cream"
        f.boxc("bar_canopy", mk, cx + 80.0, py, court + 282.0, 520.0, 140.0, 9.0, pitch=-7.0)
    f.box("bar_fascia", "black_metal", cx - 188.0, 0.0, court + 232.0, court + 280.0, 12.0, 1060.0)
    f.text("tea_name", tea_name, cx - 198.0, 0.0, court + 256.0, 25.0, (255, 244, 224), yaw=180.0)
    for py in (-320.0, 0.0, 320.0):
        hanging_lantern(f, cx - 90.0, py, court + 268.0, drop=42.0)
    f.light("bar_light", cx - 60.0, 0.0, court + 228.0, 400.0, 1300.0)
    bump("tea bars")


# ------------------------------------------------------------------ planting
def flower_bed_west(f, rng, court):
    """A long planted bed along the west wall: stone kerb, soil, shrubs and saffron flowers."""
    bx, by = -SITE_W / 2.0 + 125.0, 0.0
    f.box("bed_wall", "plaster_white", bx, by, court - 2.0, court + 42.0, 150.0, 1400.0)
    f.box("bed_soil", "soil", bx, by, court + 36.0, court + 40.0, 126.0, 1376.0)
    for i in range(9):
        yy = by - 620.0 + i * 155.0
        f.ell("bed_shrub", "leaf" if i % 2 else "leaf_light", bx + rng.uniform(-14.0, 14.0), yy,
              court + 68.0, 52.0, 58.0, 32.0, yaw=rng.uniform(0.0, 360.0))
        f.ell("bed_flower", "cushion_saffron" if i % 2 else "plaster_white",
              bx + (34.0 if i % 2 else -34.0), yy + 40.0, court + 50.0, 13.0, 11.0, 8.0)
    bump("flower beds")


def topiary_pot(f, lx, ly, z0, kind=0):
    """A clipped topiary in a tiled pot flanking the tea-bar front."""
    f.box("topiary_pot", "plaster_white", lx, ly, z0 - 2.0, z0 + 56.0, 92.0, 92.0)
    f.box("topiary_pot_tile", "zellige_emerald", lx, ly, z0 + 26.0, z0 + 48.0, 98.0, 98.0)
    f.box("topiary_soil", "soil", lx, ly, z0 + 50.0, z0 + 56.0, 76.0, 76.0)
    if kind == 0:
        f.ell("topiary", "leaf", lx, ly, z0 + 112.0, 48.0, 48.0, 52.0)
    else:
        f.cone("topiary", "leaf_light", lx, ly, z0 + 128.0, 82.0, 142.0)
    bump("topiaries")


# ------------------------------------------------------------------ one riad
def build_riad_inframe(b, rng, cx, cy, gz, foot, riad_name, tea_name, yaw):
    """Queue one full riad. Everything is placed through a single Frame at the court centre, so
    yaw 0 and yaw 90 riads are the same code path. gz is the highest traced ground under the
    site and foot the lowest, 120 cm below grade."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    f = Frame(b, cx, cy, 0.0, yaw)
    court = gz + 6.0        # deck top: 6 cm over the highest ground, nothing coplanar with it
    build_deck_pool(f, court, foot)
    build_walls(f, court, riad_name)
    build_tea_bar(f, rng, court, tea_name)
    # orange trees: four at the pool corners and two flanking the gate path
    px0, px1 = POOL_CX - POOL_W / 2.0, POOL_CX + POOL_W / 2.0
    py0, py1 = -POOL_D / 2.0, POOL_D / 2.0
    for (tx, ty) in ((px0 - 270.0, py0 - 270.0), (px1 + 270.0, py0 - 270.0),
                     (px0 - 270.0, py1 + 270.0), (px1 + 270.0, py1 + 270.0),
                     (-430.0, -hd + 330.0), (430.0, -hd + 330.0)):
        orange_tree(f, rng, tx, ty, court, s=rng.uniform(0.92, 1.08))
    flower_bed_west(f, rng, court)
    # loungers on the west deck facing the water
    lounger(f, -1280.0, -280.0, court, 0.0)
    lounger(f, -1280.0, 280.0, court, 0.0)
    # banquettes facing the pool: north wall (facing south) and south-west (facing north)
    banquette(f, -420.0, hd - 155.0, court, -90.0, 1150.0, "cushion_teal")
    banquette(f, -980.0, -hd + 155.0, court, 90.0, 800.0, "cushion_navy")
    # low tea-tray sets on rugs, east deck and north-west deck
    tea_tray_set(f, rng, 880.0, -650.0, court)
    tea_tray_set(f, rng, -850.0, 830.0, court)
    # topiary pots flanking the tea-bar front
    topiary_pot(f, hw - 470.0, -720.0, court, kind=0)
    topiary_pot(f, hw - 470.0, 720.0, court, kind=1)
    # lantern posts on the south-west and north-east decks
    lantern_post(f, -1080.0, -890.0, court)
    lantern_post(f, 380.0, 890.0, court)
    # festoon strings across the pool, anchored on brass plates under the north and south bands
    for ax in (-720.0, 120.0):
        for ay in (-hd + 45.0, hd - 45.0):
            f.boxc("string_anchor", "brass", ax, ay, court + WALL_TOP - 20.0, 22.0, 10.0, 22.0)
    string_span(f, (-720.0, -hd + 48.0), (-720.0, hd - 48.0), court + WALL_TOP - 20.0, sag=58.0)
    string_span(f, (120.0, -hd + 48.0), (120.0, hd - 48.0), court + WALL_TOP - 20.0, sag=58.0)
    f.light("pool_light", POOL_CX + 200.0, 0.0, court + 300.0, 480.0, 1900.0, (210, 235, 220))
    bump("riads")


# ------------------------------------------------------------------ one riad on one block
def try_block(b, clear, block, district, riad_name, tea_name, rng):
    """Try block interiors (two turns, a small offset grid) as a riad site.
    Returns the centre or None; a riad that fails mid-build contributes nothing."""
    x0, x1, y0, y1 = OP.block(block)
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    offsets = [(0.0, 0.0), (600.0, -450.0), (-600.0, 450.0), (600.0, 450.0),
               (-600.0, -450.0), (0.0, 800.0), (0.0, -800.0)]
    for yaw in (0.0, 90.0):
        gx, gd = (hw + MARGIN, hd + MARGIN) if yaw == 0.0 else (hd + MARGIN, hw + MARGIN)
        for (ox, oy) in offsets:
            cx, cy = (x0 + x1) / 2.0 + ox, (y0 + y1) / 2.0 + oy
            if not (x0 + BLOCK_KEEP <= cx - gx and cx + gx <= x1 - BLOCK_KEEP
                    and y0 + BLOCK_KEEP <= cy - gd and cy + gd <= y1 - BLOCK_KEEP):
                continue  # keep clear of streets, sidewalks and the block's street wall
            if keepout(cx - hw, cy - hd) or keepout(cx + hw, cy + hd) or keepout(cx, cy):
                continue
            f = Frame(b, cx, cy, 0.0, yaw)
            pts_local = [(-hw, -hd), (hw, -hd), (-hw, hd), (hw, hd), (0.0, 0.0),
                         (-hw, 0.0), (hw, 0.0), (0.0, -hd), (0.0, hd)]
            zs = []
            ok = True
            for (lx, ly) in pts_local:
                qx, qy = f.world(lx, ly)
                if keepout(qx, qy):
                    ok = False
                    break
                z = land(clear, qx, qy)
                if z is None:
                    ok = False
                    break
                zs.append(z)
            if not ok or len(zs) != len(pts_local):
                continue
            if max(zs) - min(zs) > FLAT_TOL:
                continue
            gz = max(zs)
            foot = min(zs) - 120.0
            if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 800.0,
                                  what=f"riad courtyard {block} ({district})"):
                continue
            local = Batch()
            snap = dict(COUNT)
            try:
                build_riad_inframe(local, rng, cx, cy, gz, foot, riad_name, tea_name, yaw)
            except Exception as e:  # noqa: BLE001
                COUNT.clear()
                COUNT.update(snap)
                log(f"riad FAILED on {block} ({district}), nothing from it kept: {e}\n"
                    f"{traceback.format_exc()[-1200:]}")
                return None
            clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 800.0)
            b.merge(local)
            log(f"built {riad_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, court {gz + 6.0:.0f}, yaw {yaw:.0f})")
            return (cx, cy)
    log(f"skip {block} ({district}): no interior spot with room for a riad")
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # own materials first: a missing asset stops the run before anything is destroyed
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (district, block, cx, cy)

    for district, theme in (("oldtown", "oldtown"), ("gardens", "gardens")):
        if len(built) >= MAX_RIADS:
            break
        try:
            blocks = DP.theme_blocks(theme)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        have = 0
        for block in sorted(blocks, key=OP.seed):
            if len(built) >= MAX_RIADS:
                break
            rng = random.Random(OP.seed("prc2x-" + block))
            riad_name = RIAD_NAMES[len(built) % len(RIAD_NAMES)]
            tea_name = TEA_NAMES[len(built) % len(TEA_NAMES)]
            at = try_block(batch, clear, block, district, riad_name, tea_name, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                have += 1
        if not have:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a riad")
        else:
            log(f"{district}: {have} riad(s) placed")

    batch.flush()
    log(f"riads built: {len(built)}/{MAX_RIADS} " +
        (", ".join(f"{RIAD_NAMES[i % len(RIAD_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log(f"ERROR: only {len(built)} riad(s) built; job 1111 asks for Moroccan tiled courtyards "
            "with plunge pools, orange trees and a tea bar (every block was tried; see the skip lines above)")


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
