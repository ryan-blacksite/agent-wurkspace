"""par_samba_clubs (job 1115): Samba clubs (office swarm, paradise layer).

SWARM.md job table, row 1115, word for word:
"| 1115 | `par_samba_clubs` | Samba clubs: bright Rio-style dance clubs with a percussion
stage and a street-side bar | `psc2x_` | `City/Paradise/SambaClubs` |  | open |"

What it builds (label prefix psc2x_, folder City/Paradise/SambaClubs):
Up to two bright Rio-style samba clubs, at most one per district, found at run time
with city_clear.Clearance on ring 2 / ring 3 block interiors (resort, music, market,
oldtown, cinema, sports tried in that order; room-2 and room-3 street blocks first).
Each club stands on clear.ground() samples (its stone slab top sits 2 cm above the
highest sample, flags 0.5 cm above that, a stone skirt slab closing the low side),
stays inside its own block, is claimed after its check, and is skipped whole (logged)
when the spot is blocked, steep, wet or has no ground. The primary footprint is
34.0 m wide x 29.0 m deep (hall plus street terrace); if fewer than two fit, a compact
26.0 m x 22.0 m club is tried on the remaining blocks. At most one club per block.
Each club has:
- an open-front hall in bright carnival colours (emerald, sunny yellow, turquoise,
  coral and white own materials made in City/Paradise/SambaClubs): back wall, low
  stone side walls with glass panels, colourful side panels, a wide open front with
  glass sidelights, a lit invented-name fascia sign, roof beams, a parapet roof and
  an LED strip under the header;
- a percussion stage across the back: raised platform with a dark front, a glowing
  yellow nosing and centre steps against a backdrop of alternating carnival-colour
  slats; surdos (three big drums with coloured shells and white heads), caixas on
  stands, a tamborim rail with four small drums, three tall atabaques, a cuica with
  its stick, an agogo stand with hanging bells, a pandeiro on a stand, amps in the
  back corners, microphone stands along the front edge and speaker stacks flanking
  the stage front angled at the floor;
- a checkerboard dance floor in the middle: turquoise and cream tiles with tight
  joints on a dark base, brass inlay strips at the edges;
- a street-side bar along the left wall running out of the open front onto the
  terrace: stone-topped counter with a brass foot rail and stools facing the floor,
  taps and glasses on the counter, a back-bar with a warm glow panel and three lit
  bottle shelves, pendants, and a canopy roof on posts over the terrace stretch;
- booths along the right wall and beside the stage, ceiling fans over the floor and
  the bar, potted plants flanking the entrance;
- a street-side terrace in front of the open front: a pergola with festoon lights,
  cafe tables with chairs (one under an umbrella), long stone planters with shrubs
  and flowers along the street edge, palms in stone rings, and lit bollards.
Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh
and material). Real point lights are few (four per club), cast no shadows and are
capped; bulbs, glow strips and bottle shelves are emissive materials. No people, no
real brands, invented names only. Nothing is hidden and nothing is saved; the only
actors destroyed are this job's own psc2x_ actors, at the start of the run.

Run in the live editor (PC session only):
    py "Scripts/par_samba_clubs.py"
Log: par_samba_clubs.txt next to this script. Safe to re-run: it loads or makes every
material first (a missing reused asset stops the run before anything is destroyed),
then destroys only psc2x_ actors and rebuilds the same clubs on the same blocks.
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

P = "psc2x_"
FOLDER = "City/Paradise/SambaClubs"
ASSETS = "/Game/City/Paradise/SambaClubs"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"

# Existing materials only, first choice first. A key with no loadable path stops the run
# before anything is destroyed. Every path checked under unreal/Content on main (the
# same paths par_salsa_halls.py and par_dance_pavilions.py already use).
MATS = {
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight"],
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "pavers": [LX + "M_Lifex_PaverField"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SF + "MI_SF_BlackMetal", PL + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "glow_warm": ["/Game/City/Signage/M_SGN_GlowWarm"],
    "litwarm": ["/Game/City/RealBuildings/M_RB_LitWarm"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire"],
    "wood_light": [LX + "M_Lifex_WoodLight"],
    "wood_mid": [SF + "MI_SF_Timber"],
    "wood_dark": [LX + "M_Lifex_WoodDark"],
    "fabric_teal": [LX + "M_Lifex_AwningTeal"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_red": [SF + "MI_SF_AwningRed"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "trunk": [PL + "M_PLZ_Trunk"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "bottle": [SF + "MI_SF_Bottle"],
    "table_top": [LX + "M_Lifex_TableTop"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# This job's own materials, made in its own folder: the bright Rio carnival colours
# (emerald, sunny yellow, turquoise, coral, cream) no existing kit has.
# key: (asset name, (r, g, b), roughness, metallic, emissive strength)
OWN_MATS = {
    "emerald": ("M_Psc2x_Emerald", (0.02, 0.42, 0.20), 0.55, 0.0, 0.0),
    "carnival_yellow": ("M_Psc2x_CarnivalYellow", (0.95, 0.72, 0.05), 0.50, 0.0, 0.0),
    "turquoise": ("M_Psc2x_Turquoise", (0.03, 0.55, 0.62), 0.45, 0.0, 0.0),
    "coral": ("M_Psc2x_Coral", (0.92, 0.28, 0.18), 0.50, 0.0, 0.0),
    "cream_paint": ("M_Psc2x_CreamPaint", (0.92, 0.88, 0.78), 0.60, 0.0, 0.0),
    "tile_cream": ("M_Psc2x_TileCream", (0.88, 0.85, 0.76), 0.35, 0.0, 0.0),
    "glow_yellow": ("M_Psc2x_GlowYellow", (1.0, 0.75, 0.20), 0.50, 0.0, 8.0),
    "glow_turquoise": ("M_Psc2x_GlowTurquoise", (0.15, 0.85, 0.90), 0.50, 0.0, 6.0),
}
CARNIVAL = ("emerald", "carnival_yellow", "turquoise", "coral", "cream_paint")

CLUB_NAMES = ["BAIRRO DO SOL", "VERDE BRILHANTE"]
PRIMARY = (3400.0, 2200.0, 700.0)    # (width ly, hall depth lx, terrace depth lx)
COMPACT = (2600.0, 1600.0, 600.0)
MAX_CLUBS = 2
MAX_LIGHTS = 12
WATER_TOL = 5.0
DISTRICT_ORDER = ["resort", "music", "market", "oldtown", "cinema", "sports"]
OFFSETS = [(0.0, 0.0), (-1800.0, -1800.0), (1800.0, 1800.0), (-1800.0, 1800.0), (1800.0, -1800.0),
           (0.0, -2200.0), (0.0, 2200.0), (-2200.0, 0.0), (2200.0, 0.0)]

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

BLOCKS_INFO = {}       # block -> (x0, x1, y0, y1), set in run()
SEQ = {"text": 0, "light": 0}
_capped = [False]
_text_mat = [None]


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def make_mat(name, rgb, rough, metal, emit):
    """One own material in ASSETS (loaded again on a re-run, never duplicated)."""
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is not None:
        return m
    m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception:  # noqa: BLE001
        pass
    try:
        m.set_editor_property("two_sided", True)
    except Exception:  # noqa: BLE001
        pass
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def load_materials():
    """Existing materials plus this job's own. Anything missing stops the run before
    anything is destroyed."""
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
    for key, (name, rgb, rough, metal, emit) in OWN_MATS.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    if not eal.does_asset_exist(TEXT_MAT) or unreal.load_asset(TEXT_MAT) is None:
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    _text_mat[0] = unreal.load_asset(TEXT_MAT)
    log(f"materials: {len(MATS)} reused, {len(OWN_MATS)} own in {ASSETS}, none edited")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"engine mesh did not load: {mesh}")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base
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


NO_SHADOW = ("glow", "bulb", "wire", "glass", "litwarm")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights
    that go with them. flush() makes one ISM actor per queue. A club builds into its own
    Batch, merged only if it succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS and mk not in OWN_MATS:
            raise KeyError(f"material key {mk!r} is not known")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def seg(self, label, mk, p0, p1, r):
        """A z-up cylinder mesh stretched from world point p0 to world point p1 (festoon wires)."""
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
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (front local +x)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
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
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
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
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top)
    unless named *c."""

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
    """Deck top z for a w x d footprint at (cx, cy) turned yaw: 2 cm above the highest of nine
    ground samples (centre, inset corners and edge midpoints), or None (logged) when a sample
    has no ground, sits on water, or the ground varies by more than max_slope."""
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


def deck_box(clear, block, cx, cy, w, d, yaw, h, what, margin=25.0):
    """(deck_top, ground_low) for a checked, claimed footprint w x d x h at (cx, cy), or None
    (logged). The box starts 20 cm under the lowest sampled ground so the stone skirt is in it."""
    s = sample_deck(clear, cx, cy, w, d, yaw, what)
    if s is None:
        return None
    top, low = s
    x0, x1, y0, y1 = rect_bounds(cx, cy, w, d, yaw)
    if not in_block(block, x0, x1, y0, y1):
        log(f"skip {what}: outside block {block}")
        return None
    if not clear.is_clear(x0, x1, y0, y1, low - 20.0, top + h, margin=margin, what=what):
        return None
    clear.claim(x0, x1, y0, y1, low - 20.0, top + h)
    return top, low


def laid_flags(f, w, d, mk="pavers", flag=100.0, joint=2.0):
    """Individual 1 m dressing flags over a structural slab, in frame f (origin at the footprint
    centre, oz at the flag top). Each flag overlaps the slab 0.5 cm, so no two tops share a
    height (no flicker); the visible joint shows the slab beneath."""
    nx = max(1, int(round(w / flag)))
    ny = max(1, int(round(d / flag)))
    fx, fy = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            lx = -w / 2.0 + fx * (i + 0.5)
            ly = -d / 2.0 + fy * (j + 0.5)
            f.box("flag", mk, lx, ly, -3.5, 0.5, fx - joint, fy - joint)
    bump("paving flags", nx * ny)


def dress_slab(f, w, d, low_rel):
    """The structural stone slab under the flags, reaching down past the lowest sampled ground
    (low_rel is relative to the flag top), so its stone face closes the low side."""
    f.box("deck_slab", "stone", 0.0, 0.0, low_rel - 20.0, -3.0, w, d)


# ------------------------------------------------------------------ small pieces (in a Frame)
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


def palm_tree(f, lx, ly, rng):
    """A palm in a low round stone planter ring: soil, trunk and a crown of leaf clusters."""
    s = rng.uniform(0.95, 1.2)
    f.cyl("palm_ring", "planter", lx, ly, -2.0, 16.0, 78.0)
    f.cyl("palm_soil", "soil", lx, ly, 14.0, 20.0, 66.0)
    f.cyl("palm_trunk", "trunk", lx, ly, 20.0, 20.0 + 210.0 * s, 10.0 * s)
    for k in range(5):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(45.0, 85.0) * s
        cx, cy = rel(lx, ly, a, rr, rng.uniform(-25.0, 25.0))
        f.ell("palm_leaf", "leaf", cx, cy, 20.0 + rng.uniform(220.0, 275.0) * s,
              rng.uniform(45.0, 60.0) * s, rng.uniform(35.0, 45.0) * s, rng.uniform(25.0, 35.0) * s,
              yaw=rng.uniform(0.0, 180.0))
    bump("palms")


def chair(ff):
    """A bistro chair facing +x of its frame: seat, back, brass top rail and four legs."""
    ff.box("ch_seat", "black", 0.0, 0.0, 43.0, 46.5, 42.0, 40.0)
    ff.box("ch_back", "black", -19.0, 0.0, 46.5, 88.0, 3.0, 38.0)
    ff.box("ch_back_rail", "brass", -21.0, 0.0, 84.0, 88.5, 2.0, 38.0)
    for dx, dy in ((-17.0, -16.0), (-17.0, 16.0), (17.0, -16.0), (17.0, 16.0)):
        ff.box("ch_leg", "dark_metal", dx, dy, 0.0, 44.0, 2.5, 2.5)


def cafe_table(ff, rng, umbrella=False):
    """A round terrace cafe table with two chairs facing it and, if umbrella, a market umbrella."""
    ff.cyl("ct_top", "table_top", 0.0, 0.0, 69.5, 74.0, 42.0)
    ff.cyl("ct_edge", "brass", 0.0, 0.0, 67.0, 70.0, 44.0)
    ff.cyl("ct_stem", "black", 0.0, 0.0, 2.0, 68.0, 3.0)
    ff.cyl("ct_foot", "black", 0.0, 0.0, 0.0, 2.0, 22.0)
    ff.cyl("ct_candle", "bulb_amber", 10.0, 8.0, 73.5, 78.0, 2.2)
    ff.cyl("ct_glass", "glass", -14.0, -12.0, 73.5, 84.0, 3.5)
    for k in range(2):
        a = k * 180.0 + rng.uniform(-16.0, 16.0)
        cf = ff.sub(*rel(0.0, 0.0, a, 78.0, 0.0), yaw=a + 180.0)   # each chair faces the table
        chair(cf)
    if umbrella:
        ff.cyl("umb_pole", "black", 0.0, 0.0, 73.5, 248.0, 2.2)  # foot buried 0.5 in the top
        ff.cone("umb_canopy", "fabric_cream", 0.0, 0.0, 208.0, 244.0, 118.0)
        ff.cyl("umb_finial", "black", 0.0, 0.0, 244.0, 256.0, 3.0)
    bump("cafe tables")


def booth(f, lx, ly, rel_yaw, rng):
    """A banquette booth facing local +x of its turn: facing benches, a stone table between
    them, brass back rails, end panels, a candle and a bottle on the table."""
    bf = f.sub(lx, ly, rel_yaw)
    L = 180.0
    bf.box("booth_base", "dark_metal", -62.0, 0.0, 0.0, 42.0, 52.0, L)
    bf.box("booth_seat", "fabric_teal", -58.0, 0.0, 42.0, 54.0, 48.0, L - 14.0)
    bf.box("booth_back", "fabric_teal", -84.0, 0.0, 42.0, 108.0, 16.0, L)
    bf.box("booth_backtop", "brass", -84.0, 0.0, 108.0, 113.0, 18.0, L)
    bf.box("booth_base_f", "dark_metal", 62.0, 0.0, 0.0, 42.0, 52.0, L)
    bf.box("booth_seat_f", "fabric_navy", 58.0, 0.0, 42.0, 54.0, 48.0, L - 14.0)
    bf.box("booth_back_f", "fabric_navy", 84.0, 0.0, 42.0, 108.0, 16.0, L)
    bf.box("booth_backtop_f", "brass", 84.0, 0.0, 108.0, 113.0, 18.0, L)
    for sy in (-45.0, 0.0, 45.0):
        bf.box("booth_seam", "dark_metal", -75.0, sy, 58.0, 100.0, 3.0, 4.0)
        bf.box("booth_seam_f", "dark_metal", 75.0, sy, 58.0, 100.0, 3.0, 4.0)
    bf.box("booth_tleg", "black", 0.0, 0.0, 0.0, 72.0, 14.0, 14.0)
    bf.box("booth_tfoot", "black", 0.0, 0.0, 0.0, 6.0, 50.0, 80.0)
    bf.box("booth_ttop", "stone_white", 0.0, 0.0, 72.0, 79.0, 105.0, 150.0)
    bf.cyl("booth_candle", "bulb_amber", 12.0, 20.0, 78.5, 83.0, 2.4)
    bf.cyl("booth_bottle", "bottle", -16.0, -24.0, 78.5, 102.0, 4.2)
    bf.cyl("booth_glass", "glass", 18.0, -30.0, 78.5, 89.0, 3.4)
    for sy in (-L / 2.0 + 3.0, L / 2.0 - 3.0):
        bf.box("booth_end", "stone", 0.0, sy, 0.0, 82.0, 180.0, 6.0)
    bump("booths")


def ceiling_fan(f, lx, ly, phase):
    """A five-blade ceiling fan hanging from the roof underside (z 430): downrod into the slab,
    motor, hub light, brass cap and five thin blades angled round the hub."""
    f.cyl("fan_rod", "black", lx, ly, 340.0, 434.0, 2.5)
    f.cyl("fan_motor", "dark_metal", lx, ly, 332.0, 357.0, 16.0)
    f.cyl("fan_hub", "dark_metal", lx, ly, 326.0, 334.0, 14.0)
    f.cyl("fan_cap", "brass", lx, ly, 356.0, 362.0, 10.0)
    f.ell("fan_light", "bulb_warm", lx, ly, 320.0, 9.0, 9.0, 7.0)
    for k in range(5):
        a = phase + k * 72.0
        bx, by = rel(lx, ly, a, 44.0, 0.0)
        f.box("fan_blade", "dark_metal", bx, by, 328.0, 331.5, 64.0, 16.0, yaw=a)
    bump("ceiling fans")


def speaker_stack(f, lx, ly):
    """A speaker stack on the floor facing local +x (toward the dance floor): two cabinets,
    cone discs on the front face and a glowing status strip."""
    f.box("spk_cab", "black", lx, ly, 0.0, 112.0, 50.0, 100.0)
    f.box("spk_cab2", "black", lx, ly, 112.0, 202.0, 44.0, 90.0)
    f.box("spk_trim", "dark_metal", lx, ly, 112.0, 118.0, 48.0, 96.0)
    for zi in (58.0, 158.0):
        f.rod("spk_cone", "dark_metal", lx + 27.0, ly, zi, 8.0, 25.0, pitch=90.0)
        f.rod("spk_dust", "black", lx + 32.0, ly, zi, 4.0, 10.0, pitch=90.0)
    f.box("spk_strip", "glow_warm", lx + 23.0, ly, 192.0, 198.0, 4.0, 70.0)
    bump("speaker stacks")


# ------------------------------------------------------------------ percussion (in a Frame, z from oz)
def surdo(f, lx, ly, z0, shell_mk):
    """A surdo: the big samba bass drum. Coloured shell, steel tension rims top and bottom,
    a white head, on three splayed legs with a centre post."""
    f.cyl("surdo_shell", shell_mk, lx, ly, z0 + 14.0, z0 + 82.0, 33.0)
    f.cyl("surdo_rim_t", "steel", lx, ly, z0 + 78.0, z0 + 84.0, 34.5)
    f.cyl("surdo_rim_b", "steel", lx, ly, z0 + 14.0, z0 + 20.0, 34.5)
    f.cyl("surdo_head", "cream_paint", lx, ly, z0 + 82.0, z0 + 85.0, 32.0)
    f.cyl("surdo_post", "dark_metal", lx, ly, z0, z0 + 16.0, 3.5)
    for a in (20.0, 140.0, 260.0):
        gx, gy = rel(lx, ly, a, 24.0, 0.0)
        f.box("surdo_leg", "dark_metal", gx, gy, z0, z0 + 3.0, 48.0, 4.0, yaw=a)
    bump("surdos")


def drum_on_stand(f, lx, ly, z0, label, shell_mk, r, h, stand_h):
    """A caixa / tamborim-class drum on a tripod stand: foot disc, pole, shell, rims, head."""
    f.cyl(label + "_foot", "black", lx, ly, z0, z0 + 4.0, 19.0)
    f.cyl(label + "_pole", "steel", lx, ly, z0 + 4.0, z0 + stand_h, 2.8)
    f.cyl(label + "_shell", shell_mk, lx, ly, z0 + stand_h, z0 + stand_h + h, r)
    f.cyl(label + "_rim", "steel", lx, ly, z0 + stand_h + h - 4.0, z0 + stand_h + h + 1.0, r + 1.2)
    f.cyl(label + "_head", "cream_paint", lx, ly, z0 + stand_h + h, z0 + stand_h + h + 3.0, r - 1.0)
    bump(label + "s")


def atabaque(f, lx, ly, z0, shell_mk, h):
    """An atabaque: a tall hand drum standing on its own base ring, tapered look from stepped
    shells (wide foot, narrower waist, flared rim) with a white head."""
    f.cyl("atb_foot", shell_mk, lx, ly, z0, z0 + 26.0, 24.0)
    f.cyl("atb_waist", shell_mk, lx, ly, z0 + 26.0, z0 + h - 18.0, 19.0)
    f.cyl("atb_rim", "steel", lx, ly, z0 + h - 18.0, z0 + h - 10.0, 23.0)
    f.cyl("atb_head", "cream_paint", lx, ly, z0 + h - 12.0, z0 + h - 9.0, 21.0)
    bump("atabaques")


# ------------------------------------------------------------------ club parts
def build_shell(f, W, HD, lx_b, lx_f, name, rng):
    """Columns, back and side walls in carnival colours, glass, front header with the lit
    name, beams and roof."""
    half = W / 2.0
    post_xs = [lx_b + 45.0, (lx_b + lx_f) / 2.0, lx_f - 45.0]
    for px in post_xs:
        for sgn in (-1.0, 1.0):
            py = sgn * (half - 45.0)
            f.box("post", "cream_paint", px, py, 0.0, 430.0, 26.0, 26.0)
            f.box("post_plinth", "dark_metal", px, py, 0.0, 18.0, 34.0, 34.0)
            f.box("post_collar", "brass", px, py, 388.0, 400.0, 32.0, 32.0)
    # back wall in emerald with yellow panel strips and a brass rail on its inner face
    f.box("back_wall", "emerald", lx_b + 18.0, 0.0, 0.0, 430.0, 36.0, W - 64.0)
    ny = int((W - 120.0) / 250.0)
    for i in range(ny + 1):
        py = -W / 2.0 + 60.0 + i * ((W - 120.0) / max(ny, 1))
        f.box("back_strip", "carnival_yellow", lx_b + 37.0, py, 30.0, 400.0, 4.0, 10.0)
    f.box("back_rail", "brass", lx_b + 38.0, 0.0, 300.0, 312.0, 6.0, W - 64.0)
    # side walls: low stone wall, coping, glass above with mullions and rails, and a row of
    # carnival colour panels inside the glass (above the low wall, below the rail)
    for sgn in (-1.0, 1.0):
        py = sgn * (half - 35.0)
        mid = (lx_b + lx_f) / 2.0
        f.box("side_low", "stone", mid, py, 0.0, 100.0, HD - 90.0, 30.0)
        f.box("side_coping", "stone_white", mid, py, 100.0, 112.0, HD - 90.0, 42.0)
        f.box("side_glass", "glass", mid, py, 111.0, 305.0, HD - 90.0, 4.0)
        f.box("side_rail_t", "dark_metal", mid, py, 305.0, 322.0, HD - 90.0, 14.0)
        f.box("side_rail_m", "dark_metal", mid, py, 196.0, 204.0, HD - 90.0, 8.0)
        nm = int((HD - 90.0) / 475.0)
        for i in range(nm + 1):
            px = lx_b + 45.0 + i * ((HD - 90.0) / max(nm, 1))
            f.box("side_mull", "dark_metal", px, py, 112.0, 305.0, 8.0, 9.0)
        # colour panels stepped inside the glass line, alternating along the wall
        in_py = py - sgn * 5.0
        nseg = max(2, int((HD - 180.0) / 460.0))
        for i in range(nseg):
            px = lx_b + 110.0 + (i + 0.5) * ((HD - 220.0) / nseg)
            mk = CARNIVAL[(i + (0 if sgn > 0 else 2)) % len(CARNIVAL)]
            f.box("side_panel", mk, px, in_py, 210.0, 296.0, (HD - 220.0) / nseg - 24.0, 5.0)
    # front header with the lit name, glass sidelights flanking the open front, brass threshold
    open_w = W * 0.58
    f.box("header", "carnival_yellow", lx_f - 47.0, 0.0, 322.0, 445.0, 30.0, W - 64.0)
    f.box("header_band", "emerald", lx_f - 29.0, 0.0, 322.0, 336.0, 6.0, W - 64.0)
    f.box("header_trim", "turquoise", lx_f - 29.0, 0.0, 428.0, 436.0, 6.0, W - 64.0)
    f.box("sign_board", "black", lx_f - 29.0, 0.0, 342.0, 416.0, 6.0, min(1700.0, W - 300.0))
    f.text("club_sign", name, lx_f - 24.5, 0.0, 379.0, 44.0 if len(name) <= 14 else 34.0,
           (255, 230, 170), yaw=0.0)
    f.box("header_glow", "glow_yellow", lx_f - 47.0, 0.0, 314.0, 322.0, 10.0, W - 200.0)
    f.box("threshold", "brass", lx_f - 45.0, 0.0, 0.0, 4.0, 60.0, open_w)
    for sgn in (-1.0, 1.0):
        seg_w = (half - 45.0) - open_w / 2.0
        if seg_w < 80.0:
            continue
        cy = sgn * (open_w / 2.0 + seg_w / 2.0)
        f.box("front_glass", "glass", lx_f - 45.0, cy, 12.0, 314.0, 5.0, seg_w)
        f.box("front_glass_base", "dark_metal", lx_f - 45.0, cy, 0.0, 12.0, 12.0, seg_w)
        f.box("front_glass_top", "dark_metal", lx_f - 45.0, cy, 308.0, 320.0, 12.0, seg_w)
        for o in (0.25, 0.5, 0.75):
            f.box("front_mull", "dark_metal", lx_f - 45.0, cy + sgn * (o - 0.5) * seg_w, 12.0, 308.0, 9.0, 6.0)
    # roof beams under the roof slab, LED strips under the cross beams, parapet roof
    beam_xs = [lx_b + 250.0, (lx_b + lx_f) / 2.0, lx_f - 250.0]
    for bx in beam_xs:
        f.box("beam", "dark_metal", bx, 0.0, 408.0, 430.0, 18.0, W - 90.0)
        f.box("beam_led", "bulb_warm", bx, 0.0, 402.0, 408.0, 6.0, W - 240.0)
    f.box("beam_l", "dark_metal", (lx_b + lx_f) / 2.0, 0.0, 408.0, 430.0, HD - 90.0, 18.0)
    roof_cx = (lx_b + lx_f) / 2.0
    f.box("roof", "cream_paint", roof_cx, 0.0, 430.0, 450.0, HD + 90.0, W + 90.0)
    f.box("roof_top", "turquoise", roof_cx, 0.0, 450.0, 456.0, HD - 110.0, W - 110.0)
    f.box("parapet_f", "carnival_yellow", lx_f + 36.0, 0.0, 450.0, 484.0, 18.0, W + 90.0)
    f.box("parapet_b", "emerald", lx_b - 36.0, 0.0, 450.0, 484.0, 18.0, W + 90.0)
    f.box("parapet_l", "turquoise", roof_cx, half + 36.0, 450.0, 484.0, HD + 54.0, 18.0)
    f.box("parapet_r", "coral", roof_cx, -half - 36.0, 450.0, 484.0, HD + 54.0, 18.0)
    bump("club shells")


def build_stage(f, dims, rng):
    """The percussion stage across the back: raised platform, steps, a carnival-slat backdrop
    with the club name, surdos, caixas, a tamborim rail, atabaques, a cuica, an agogo stand,
    a pandeiro, amps, microphone stands, and speaker stacks flanking its front."""
    lx_b, stage_d, stage_w = dims["lx_b"], dims["stage_d"], dims["stage_w"]
    stage_f = dims["stage_f"]
    name = dims["name"]
    scx = lx_b + 20.0 + stage_d / 2.0
    f.box("stage_base", "wood_dark", scx, 0.0, 0.0, 72.0, stage_d, stage_w)
    f.box("stage_top", "wood_mid", scx, 0.0, 72.0, 78.0, stage_d - 4.0, stage_w - 4.0)
    for gi in range(1, 4):
        gx = lx_b + 20.0 + gi * (stage_d / 4.0)
        f.box("stage_groove", "dark_metal", gx, 0.0, 78.0, 79.5, 3.0, stage_w - 8.0)
    f.box("stage_front", "dark_metal", stage_f + 2.0, 0.0, 8.0, 62.0, 6.0, stage_w)
    f.box("stage_led", "glow_yellow", stage_f + 5.5, 0.0, 62.0, 68.0, 3.0, stage_w)
    for i, htop in enumerate((54.0, 36.0, 18.0)):
        f.box("stage_step", "stone_white", stage_f + 10.0 + i * 28.0, 0.0, 0.0, htop, 28.0, 150.0)
    # carnival-slat backdrop on the back wall, with the club name lit above it
    f.box("slat_rail_b", "dark_metal", lx_b + 45.0, 0.0, 84.0, 98.0, 40.0, stage_w)
    f.box("slat_rail_t", "dark_metal", lx_b + 45.0, 0.0, 268.0, 282.0, 40.0, stage_w)
    nsl = int(stage_w / 34.0)
    for i in range(nsl):
        py = -stage_w / 2.0 + 17.0 + i * 34.0
        f.box("slat", CARNIVAL[i % len(CARNIVAL)], lx_b + 55.0, py, 98.0, 268.0, 12.0, 20.0)
    f.box("slat_glow", "glow_turquoise", lx_b + 52.0, 0.0, 282.0, 289.0, 8.0, stage_w)
    f.box("stage_sign_board", "black", lx_b + 40.0, 0.0, 298.0, 344.0, 8.0, stage_w * 0.66)
    f.text("stage_sign", name, lx_b + 46.0, 0.0, 321.0, 30.0, (255, 230, 170), yaw=0.0)
    top = 78.0
    # amps at the back corners of the stage
    for sgn in (-1.0, 1.0):
        ay = sgn * (stage_w / 2.0 - 110.0)
        ax = lx_b + 115.0
        f.box("amp", "black", ax, ay, top, top + 52.0, 55.0, 95.0)
        f.box("amp_grille", "fabric_navy", ax + 29.0, ay, top + 8.0, top + 42.0, 4.0, 80.0)
        f.box("amp_strip", "bulb_amber", ax + 29.0, ay, top + 44.0, top + 48.0, 4.0, 80.0)
    # surdos: three big drums across the front of the stage, carnival shells
    for i, fy in enumerate((-0.27, 0.0, 0.27)):
        surdo(f, stage_f - 115.0, stage_w * fy, top, CARNIVAL[i % 3])
    # caixas on stands either side of the centre surdo
    drum_on_stand(f, stage_f - 150.0, -stage_w * 0.13, top, "caixa", "turquoise", 19.0, 22.0, 62.0)
    drum_on_stand(f, stage_f - 150.0, stage_w * 0.13, top, "caixa", "carnival_yellow", 19.0, 22.0, 62.0)
    # tamborim rail: a long stand bar behind the surdos carrying four small drums
    rail_x = stage_f - 285.0
    f.cyl("tamb_foot_l", "black", rail_x, -stage_w * 0.30, top, top + 4.0, 16.0)
    f.cyl("tamb_foot_r", "black", rail_x, stage_w * 0.30, top, top + 4.0, 16.0)
    f.cyl("tamb_post_l", "steel", rail_x, -stage_w * 0.30, top + 4.0, top + 66.0, 2.6)
    f.cyl("tamb_post_r", "steel", rail_x, stage_w * 0.30, top + 4.0, top + 66.0, 2.6)
    f.rod("tamb_rail", "steel", rail_x, 0.0, top + 68.0, stage_w * 0.62, 2.6, roll=90.0)
    for i, fy in enumerate((-0.21, -0.07, 0.07, 0.21)):
        gy = stage_w * fy
        mk = CARNIVAL[(i + 1) % len(CARNIVAL)]
        f.cyl("tamb_shell", mk, rail_x, gy, top + 68.0, top + 84.0, 13.5)
        f.cyl("tamb_head", "cream_paint", rail_x, gy, top + 84.0, top + 87.0, 12.5)
    bump("tamborim rails")
    # atabaques: three tall drums along the back left of the stage
    for i, fy in enumerate((-0.36, -0.27, -0.18)):
        atabaque(f, lx_b + 125.0, stage_w * fy, top, CARNIVAL[(i + 2) % len(CARNIVAL)], 108.0 - 12.0 * i)
    # cuica: a friction drum back right, shell with a white head and its stick angled out
    cu_x, cu_y = lx_b + 145.0, stage_w * 0.32
    f.cyl("cuica_shell", "coral", cu_x, cu_y, top + 30.0, top + 86.0, 20.0)
    f.cyl("cuica_head", "cream_paint", cu_x, cu_y, top + 86.0, top + 89.0, 19.0)
    f.cyl("cuica_stand", "dark_metal", cu_x, cu_y, top, top + 32.0, 3.0)
    f.cyl("cuica_foot", "black", cu_x, cu_y, top, top + 4.0, 18.0)
    f.rod("cuica_stick", "wood_light", cu_x - 6.0, cu_y + 14.0, top + 102.0, 52.0, 1.8, pitch=38.0)
    bump("cuicas")
    # agogo stand: pole with a crossbar and four hanging bells (flattened gold spheres)
    ag_x, ag_y = lx_b + 130.0, stage_w * 0.17
    f.cyl("agogo_foot", "black", ag_x, ag_y, top, top + 4.0, 17.0)
    f.cyl("agogo_pole", "steel", ag_x, ag_y, top + 4.0, top + 118.0, 2.4)
    f.rod("agogo_bar", "steel", ag_x, ag_y, top + 118.0, 76.0, 2.2, roll=90.0)
    for i in range(4):
        by = ag_y - 27.0 + i * 18.0
        f.cyl("agogo_hanger", "dark_metal", ag_x, by, top + 104.0, top + 118.0, 1.2)
        f.ell("agogo_bell", "brass", ag_x, by, top + 98.0, 8.5, 8.5, 7.0)
    bump("agogo stands")
    # pandeiro on a stand at the front right corner of the stage
    drum_on_stand(f, stage_f - 105.0, stage_w * 0.37, top, "pandeiro", "emerald", 15.0, 7.0, 58.0)
    # microphone stands along the stage front edge
    for gy in (-stage_w * 0.30, stage_w * 0.02, stage_w * 0.36):
        gx = stage_f - 60.0
        f.cyl("mic_base", "black", gx, gy, top, top + 4.0, 15.0)
        f.cyl("mic_pole", "dark_metal", gx, gy, top + 4.0, top + 150.0, 1.8)
        f.rod("mic_head", "black", gx + 8.0, gy, top + 156.0, 20.0, 3.4, pitch=55.0)
    # speaker stacks on the floor flanking the stage front
    for sgn in (-1.0, 1.0):
        speaker_stack(f, stage_f + 115.0, sgn * (stage_w / 2.0 + 95.0))
    bump("percussion stages")


def build_dance_floor(f, dims):
    """The checkerboard dance floor: turquoise and cream tiles with tight joints on a dark
    base, brass inlay strips at the edges."""
    df_c, df_l, df_w = dims["df_c"], dims["df_l"], dims["df_w"]
    f.box("dfl_base", "dark_metal", df_c, 0.0, 0.0, 5.0, df_l + 24.0, df_w + 24.0)
    tile = 200.0
    nx = max(1, int(round(df_l / tile)))
    ny = max(1, int(round(df_w / tile)))
    fx, fy = df_l / nx, df_w / ny
    for i in range(nx):
        for j in range(ny):
            lx = df_c - df_l / 2.0 + fx * (i + 0.5)
            ly = -df_w / 2.0 + fy * (j + 0.5)
            mk = "turquoise" if (i + j) % 2 else "tile_cream"
            f.box("dfl_tile", mk, lx, ly, 5.0, 9.0, fx - 2.0, fy - 2.0)
    for sgn in (-1.0, 1.0):
        f.box("dfl_inlay", "brass", df_c, sgn * (df_w / 2.0 + 8.0), 5.0, 9.5, df_l + 16.0, 8.0)
        f.box("dfl_inlay_e", "brass", df_c + sgn * (df_l / 2.0 + 8.0), 0.0, 5.0, 9.5, 8.0, df_w + 8.0)
    bump("checkerboard dance floors")


def build_street_bar(f, dims, rng):
    """The street-side bar along the left (+ly) wall, running out of the open front onto the
    terrace: stone-topped counter with a brass foot rail and stools facing the floor, taps and
    glasses on the counter, a back-bar with three lit bottle shelves, pendants, a lit BAR sign,
    and a canopy roof on posts over the whole run (hall front and terrace stretch)."""
    W = dims["W"]
    half = W / 2.0
    bar_x0, bar_x1 = dims["bar_x0"], dims["bar_x1"]
    bar_l = bar_x1 - bar_x0
    bar_c = (bar_x0 + bar_x1) / 2.0
    counter_ly = half - 330.0
    unit_ly = half - 135.0
    # canopy over counter and back-bar, on four posts clear of both
    for px in (bar_x0 + 40.0, bar_x1 - 40.0):
        for py in (half - 410.0, half - 85.0):
            f.box("bar_post", "black", px, py, 0.0, 300.0, 16.0, 16.0)
            f.box("bar_post_collar", "brass", px, py, 282.0, 294.0, 22.0, 22.0)
    f.box("bar_canopy", "emerald", bar_c, half - 248.0, 300.0, 316.0, bar_l + 60.0, 380.0)
    f.box("bar_canopy_trim", "carnival_yellow", bar_c, half - 248.0, 316.0, 322.0, bar_l + 60.0, 380.0)
    f.box("bar_canopy_led", "glow_yellow", bar_c, half - 60.0, 292.0, 300.0, bar_l, 5.0)
    # counter: base with stone panels, pale top, brass front strip and foot rail
    f.box("bar_base", "dark_metal", bar_c, counter_ly, 0.0, 108.0, bar_l, 80.0)
    for pi in range(5):
        px = bar_x0 + 110.0 + pi * ((bar_l - 220.0) / 4.0)
        f.box("bar_panel", "stone", px, counter_ly - 41.0, 14.0, 96.0, 8.0, 4.0)
    f.box("bar_top", "stone_white", bar_c, counter_ly, 108.0, 118.0, bar_l + 20.0, 115.0)
    f.box("bar_front", "brass", bar_c, counter_ly - 42.0, 84.0, 92.0, bar_l - 40.0, 6.0)
    f.rod("bar_rail", "brass", bar_c, counter_ly - 78.0, 26.0, bar_l - 40.0, 3.0, pitch=90.0)
    for bi in range(4):
        bx = bar_x0 + 120.0 + bi * ((bar_l - 240.0) / 3.0)
        f.box("bar_rail_bracket", "brass", bx, counter_ly - 59.0, 22.0, 30.0, 6.0, 38.0)
    nstool = 5 if bar_l > 1200.0 else 4
    for i in range(nstool):
        sx = bar_x0 + 130.0 + i * ((bar_l - 260.0) / max(nstool - 1, 1))
        sy = counter_ly - 165.0
        f.cyl("bar_stool_seat", "coral" if i % 2 else "turquoise", sx, sy, 74.0, 84.0, 25.0)
        f.cyl("bar_stool_post", "steel", sx, sy, 6.0, 74.0, 3.5)
        f.cyl("bar_stool_foot", "steel", sx, sy, 0.0, 6.0, 17.0)
    for i in range(3):
        tx = bar_c - 200.0 + i * 200.0
        f.cyl("bar_tap", "brass", tx, counter_ly + 32.0, 118.0, 144.0, 2.4)
        f.boxc("bar_tap_head", "black", tx, counter_ly + 32.0, 149.0, 11.0, 11.0, 12.0)
    for i in range(4):
        gx = bar_x0 + 110.0 + i * ((bar_l - 220.0) / 3.0)
        f.cyl("bar_glass", "glass", gx, counter_ly - 28.0, 118.0, 129.0, 3.6)
    # back-bar unit: base cabinet, warm glow panel, end uprights carrying the bottle shelves
    f.box("back_base", "dark_metal", bar_c, unit_ly + 10.0, 0.0, 112.0, bar_l, 58.0)
    f.box("back_base_trim", "brass", bar_c, unit_ly - 20.0, 92.0, 100.0, bar_l - 40.0, 4.0)
    f.box("back_glow", "litwarm", bar_c, unit_ly + 42.0, 36.0, 266.0, bar_l, 6.0)
    for sgn in (-1.0, 1.0):
        f.box("back_upright", "dark_metal", bar_c + sgn * (bar_l / 2.0 - 5.0), unit_ly + 10.0, 36.0, 266.0, 10.0, 58.0)
    for zi in (112.0, 172.0, 232.0):
        f.box("back_shelf", "dark_metal", bar_c, unit_ly + 10.0, zi, zi + 6.0, bar_l, 58.0)
        nb = int(bar_l / 85.0)
        for i in range(nb):
            by = bar_x0 + 55.0 + i * 85.0 + (18.0 if (int(zi) // 60) % 2 else 0.0)
            mk = "bottle" if (i + int(zi)) % 3 else "glass"
            f.cyl("back_bottle", mk, by, unit_ly + 10.0, zi + 6.0, zi + 32.0, 4.6)
    f.box("back_top", "dark_metal", bar_c, unit_ly + 10.0, 266.0, 292.0, bar_l, 58.0)
    f.text("bar_menu", "BAR DA RUA", bar_c, unit_ly - 21.5, 279.0, 15.0, (255, 230, 190), yaw=-90.0)
    for i in range(3):
        px = bar_c - bar_l / 3.0 + i * (bar_l / 3.0)
        f.cyl("bar_pendant_rod", "black", px, counter_ly, 252.0, 302.0, 1.6)
        f.ell("bar_pendant", "bulb_warm", px, counter_ly, 246.0, 10.0, 10.0, 13.0)
    bump("street-side bars")


def build_terrace(f, dims, rng):
    """The street-side terrace in front of the open front: pergola on the right side and across
    the front (the bar canopy covers the left), cafe tables, stone planters with shrubs along
    the street edge, palms, festoon spans and lit bollards at the front corners."""
    W, lx_f, lx_t = dims["W"], dims["lx_f"], dims["lx_t"]
    half = W / 2.0
    terr_c = (lx_f + lx_t) / 2.0
    # pergola: right-side posts/beams and the front beam (the street bar canopy is on the left)
    py_r = -(half - 140.0)
    f.box("terr_post_r_b", "black", lx_f + 90.0, py_r, 0.0, 300.0, 14.0, 14.0)
    f.box("terr_post_r_f", "black", lx_t - 85.0, py_r, 0.0, 300.0, 14.0, 14.0)
    f.box("terr_post_l_f", "black", lx_t - 85.0, half - 140.0, 0.0, 300.0, 14.0, 14.0)
    f.box("terr_collar", "brass", lx_t - 85.0, py_r, 282.0, 294.0, 20.0, 20.0)
    f.box("terr_beam_r", "dark_metal", terr_c, py_r, 300.0, 318.0, lx_t - lx_f - 30.0, 16.0)
    f.box("terr_beam_f", "dark_metal", lx_t - 85.0, 0.0, 300.0, 318.0, 16.0, W - 260.0)
    ns = int((lx_t - lx_f - 120.0) / 210.0)
    for i in range(ns + 1):
        px = lx_f + 80.0 + i * ((lx_t - lx_f - 160.0) / max(ns, 1))
        # slats run only over the right/centre terrace, clear of the bar canopy on the left
        f.box("terr_slat", "dark_metal", px, -175.0, 318.0, 326.0, 10.0, W - 610.0)
    # cafe tables: two on the terrace, clear of the bar stools and the entrance walk
    for (tx, ty, umb) in ((terr_c, -W * 0.24, False), (terr_c + 60.0, W * 0.02, True)):
        tf = f.sub(tx, ty, rng.choice((0.0, 90.0)))
        cafe_table(tf, rng, umbrella=umb)
    # planters along the street edge: one long bed on the right, palms flanking the walk
    f.box("terr_planter", "planter", lx_t - 75.0, -W * 0.27, 0.0, 45.0, 70.0, 520.0)
    f.box("terr_soil", "soil", lx_t - 75.0, -W * 0.27, 44.0, 50.0, 52.0, 490.0)
    for ox in (-33.0, 33.0):
        f.box("terr_planter_rim", "stone_white", lx_t - 75.0 + ox, -W * 0.27, 45.0, 52.0, 14.0, 540.0)
    for oy in (-263.0, 263.0):
        f.box("terr_planter_rim_e", "stone_white", lx_t - 75.0, -W * 0.27 + oy, 45.0, 52.0, 82.0, 14.0)
    for k in range(3):
        f.ell("terr_shrub", "leaf", lx_t - 75.0, -W * 0.27 - 160.0 + k * 160.0, 82.0, 42.0, 58.0, 38.0)
        if k % 2 == 0:
            f.ell("terr_flower", "flower_red" if k == 0 else "flower_white",
                  lx_t - 110.0, -W * 0.27 - 160.0 + k * 160.0, 100.0, 10.0, 10.0, 8.0)
    palm_tree(f, lx_t - 210.0, -W * 0.05, rng)
    palm_tree(f, lx_f + 270.0, -half + 320.0, rng)
    for sgn in (-1.0, 1.0):
        f.cyl("terr_boll_pole", "black", lx_t - 60.0, sgn * (half - 120.0), 0.0, 66.0, 5.5)
        f.cyl("terr_boll_glass", "bulb_warm", lx_t - 60.0, sgn * (half - 120.0), 67.5, 84.0, 5.0)
        f.cyl("terr_boll_cap", "black", lx_t - 60.0, sgn * (half - 120.0), 83.5, 90.0, 7.0)
    festoon_span(f, (lx_f + 90.0, py_r, 300.0), (lx_t - 85.0, py_r, 300.0), sag=40.0)
    festoon_span(f, (lx_t - 85.0, py_r, 300.0), (lx_t - 85.0, half - 140.0, 300.0), sag=55.0)
    bump("street-side terraces")


def build_club(b, clear, block, cx, cy, yaw, name, size, rng, what):
    """One samba club at (cx, cy) turned yaw (local +lx toward the terrace/street side).
    Returns True when built (the footprint is checked and claimed; nothing is queued on failure)."""
    W, HD, TD = size[0], size[1], size[1] + size[2]
    lx_b, lx_f, lx_t = -TD / 2.0, -TD / 2.0 + HD, TD / 2.0
    r = deck_box(clear, block, cx, cy, TD, W, yaw, 560.0, what, margin=25.0)
    if r is None:
        return False
    top, low = r
    f = Frame(b, cx, cy, top, yaw)
    dress_slab(f, TD, W, low - top)
    laid_flags(f, TD, W)
    stage_d = max(320.0, HD * 0.24)
    stage_w = int(W * 0.66)
    stage_f = lx_b + 20.0 + stage_d
    df_l0 = stage_f + 220.0
    df_l = int(HD * 0.46)
    df_w = int(W * 0.44)
    df_c = df_l0 + df_l / 2.0
    bar_x0 = lx_f - 950.0 if W >= 3000.0 else lx_f - 750.0
    bar_x1 = lx_t - 220.0
    dims = {"W": W, "HD": HD, "lx_b": lx_b, "lx_f": lx_f, "lx_t": lx_t,
            "stage_d": stage_d, "stage_w": stage_w, "stage_f": stage_f,
            "df_c": df_c, "df_l": df_l, "df_w": df_w,
            "bar_x0": bar_x0, "bar_x1": bar_x1, "name": name}
    build_shell(f, W, HD, lx_b, lx_f, name, rng)
    build_stage(f, dims, rng)
    build_dance_floor(f, dims)
    build_street_bar(f, dims, rng)
    # booths: along the right wall facing the floor, and one beside the stage on each side
    half = W / 2.0
    booth_ly = half - 151.0
    if W >= 3000.0:
        booth_xs = [df_c - df_l / 2.0 + 130.0, df_c, df_c + df_l / 2.0 - 130.0]
    else:
        booth_xs = [df_c - df_l / 4.0, df_c + df_l / 4.0]
    for bx in booth_xs:
        booth(f, bx, -booth_ly, 90.0, rng)
    booth(f, lx_b + 260.0, -booth_ly, 90.0, rng)
    booth(f, lx_b + 260.0, booth_ly, -90.0, rng)
    # potted plants flanking the entrance, inside the front corners
    for sgn in (-1.0, 1.0):
        potted_plant(f, lx_f - 150.0, sgn * (W * 0.29 + 60.0), rng)
    # ceiling fans: four over the dance floor and one over the hall stretch of the bar
    fan_phase = rng.uniform(0.0, 72.0)
    for fx in (df_c - df_l / 4.0, df_c + df_l / 4.0):
        for fy in (-df_w / 4.0, df_w / 4.0):
            ceiling_fan(f, fx, fy, fan_phase)
    ceiling_fan(f, bar_x0 + 320.0, half - 330.0, fan_phase + 30.0)
    if W >= 3000.0:
        ceiling_fan(f, df_c, -(half - 320.0), fan_phase + 50.0)
    build_terrace(f, dims, rng)
    f.light("dance_light", df_c, 0.0, 350.0, 180.0, 950.0, (255, 205, 150))
    f.light("bar_light", (bar_x0 + lx_f) / 2.0, half - 330.0, 290.0, 120.0, 700.0, (255, 200, 140))
    f.light("stage_light", stage_f - 150.0, 0.0, 320.0, 110.0, 850.0, (255, 210, 160))
    f.light("terr_light", (lx_f + lx_t) / 2.0, 0.0, 280.0, 110.0, 750.0, (255, 198, 132))
    bump("samba clubs")
    log(f"club '{name}' on {block} at ({cx:.0f}, {cy:.0f}) yaw {yaw:.0f} size {W:.0f}x{TD:.0f}")
    return True


# ------------------------------------------------------------------ blocks
def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def try_club(batch, clear, block, cx, cy, yaw, name, size, tag, what):
    """Build one club into its own Batch and merge it only when the whole club succeeds."""
    rng = random.Random(OP.seed(f"psc2x-{block}-{int(cx)}-{int(cy)}-{int(yaw)}-{tag}"))
    local = Batch()
    snap = dict(COUNT)
    try:
        if not build_club(local, clear, block, cx, cy, yaw, name, size, rng, what):
            COUNT.clear()
            COUNT.update(snap)
            return False
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"FAILED club on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        SKIPPED.append(f"club {block} (error)")
        return False
    batch.merge(local)
    return True


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    clear = CC.Clearance(own_prefix=P, log=log)
    candidates = []             # (district, block) in DISTRICT_ORDER, blocks seeded
    for district in DISTRICT_ORDER:
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        for bl in blocks:
            BLOCKS_INFO[bl] = OP.block(bl)
        order = sorted(blocks, key=OP.seed)
        candidates += [(district, bl) for bl in order]
        log(f"{district} blocks tried: {order}")
    if not candidates:
        log("ERROR: no candidate blocks in any district")
        return
    batch = Batch()
    placed = []                 # (district, block, name, tag, cx, cy)
    used_blocks = set()
    for tag, size in (("primary", PRIMARY), ("compact", COMPACT)):
        if len(placed) >= MAX_CLUBS:
            break
        for district, block in candidates:
            if len(placed) >= MAX_CLUBS:
                break
            if block in used_blocks:
                continue
            if any(d == district for d, _, _, _, _, _ in placed):
                continue        # at most one club per district
            cx0, cy0 = block_centre(block)
            done_here = False
            for (ox, oy) in OFFSETS:
                if done_here:
                    break
                wx, wy = rel(cx0, cy0, 0.0, ox, oy)
                for yaw in (0.0, 180.0, 90.0, -90.0):
                    name = CLUB_NAMES[len(placed)]
                    if try_club(batch, clear, block, wx, wy, yaw, name, size, tag, f"samba club {block}"):
                        placed.append((district, block, name, tag, wx, wy))
                        used_blocks.add(block)
                        done_here = True
                        break
            log(f"{block} ({district}): {'club placed' if done_here else 'no clear club spot'} ({tag})")
    batch.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    if placed:
        log("clubs: " + ", ".join(f"'{nm}' on {bl} ({d}, {tg}) at ({x:.0f}, {y:.0f})" for d, bl, nm, tg, x, y in placed))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if not placed:
        log("ERROR: no samba club built; no district block had a clear spot (see skip lines above)")
    elif len(placed) < MAX_CLUBS:
        log(f"ERROR: only {len(placed)} of {MAX_CLUBS} clubs built; the job asks for samba clubs "
            "(every candidate block was tried at both sizes; see the skip lines above)")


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
