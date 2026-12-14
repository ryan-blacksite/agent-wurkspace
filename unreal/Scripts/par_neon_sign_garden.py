"""par_neon_sign_garden (SWARM.md job 1100): Neon sign garden.

SWARM.md job table, row 1100, word for word:
"| 1100 | `par_neon_sign_garden` | Neon sign garden: a walk-through yard of giant vintage neon signs
with a night bar | `pnsgx_` | `City/Paradise/NeonSignGarden` |  | open |"

Governing text (unreal/Jobs/RULES.md and the SWARM.md build-out rules, which bind this job):
- Additions only. Nothing already built is replaced, moved, hidden or destroyed. The only actors
  destroyed are this script's own `pnsgx_` prefix, at the start of the run. Removes: nothing.
- Every spot is checked first with `city_clear.Clearance(own_prefix="pnsgx_")`; a spot that is not
  clear is skipped and logged. Everything stands on `clear.ground(x, y)`, never on a guessed height.
- Stay in the job's places: open yard sites centred in outskirts blocks (found at run time from
  `outskirts_plan.py`, so nothing lands on a street), in the Strip and the night districts first
  (south, music, market, then west, northwest, fashion, cinema, oldtown), clear of the River Walk
  keep-out and of Ryan's tower and the bay water (both inside city_clear's protected checks), and
  clear of the three empty downtown lots reserved for later towers (no downtown block is ever
  tried). Keep out of the tower and office folders entirely.
- No level or asset file is written by this script apart from the log text file next to it. New
  materials are this job's own, created only under /Game/City/Paradise/NeonSignGarden/Materials;
  no shared material is edited.
- Look: dark paving, black and steel sign frames, pale stone, brass trim, and coloured neon tube
  and bulb work in pink, cyan, amber, violet, ice, green and red; invented names only, no people,
  no real brands, no browns.

What it builds (label prefix pnsgx_, actor folder City/Paradise/NeonSignGarden; engine shapes and
this job's own materials only, repeated parts instanced one ISM actor per part):
- Up to three walk-through neon sign yards, one per district at most, on the first fitting block
  centre found at run time. A site is a level paved terrace 52 x 36 m inside a 90 m block, traced
  dry land varying at most 100 cm, fully clear over its checked apron up to the top of the tallest
  sign. A district with no fitting block is logged and the next is tried; a yard that cannot be
  built is skipped whole.
- Each yard: a dark paved field in a stone kerb ring with a dark coping and a gated south-west
  entrance (stone piers, a steel arch beam with a neon tube border and the lit name NEON SIGN
  GARDEN, steps down to the traced ground outside); a gravel walking spine down the middle with a
  sign path in front of each sign row and short cross paths joining them, topped at three distinct
  heights so no two tops share one; six giant vintage neon signs in two facing rows of three
  (street names STARLIGHT, VELVET MOON, HOTEL COSMOS and the like, rotating per yard), each a
  dark framed panel on twin steel posts with rear braces and a stone plinth, a neon tube border,
  a row of warm bulbs along the top edge, the invented name in lit letters, a tube motif crown
  above the panel (star, crescent moon, ringed sun, diamond, arrow, flower or wave), and a
  colour-matched uplight at its foot; a night bar pavilion at the east end facing the yard (black
  posts, dark roof, lit fascia with a neon strip, stone counter with a brass rail and five stools,
  a back bar with two glowing shelves of bottles, three pendant bulbs, two high tables with stools);
  benches facing the signs, bollard path lights, corner planters with shrubs and two small trees;
  festoon bulb strings sagging across the spine between the sign posts; and two capped shadowless
  point lights per yard (warm at the bar, cool over the crossing), the rest emissive only.

Run in the live editor (PC session only):
    py "Scripts/par_neon_sign_garden.py"
Log: par_neon_sign_garden.txt next to this script. Safe to re-run: it builds this job's own
materials first (so a failure there stops the run before anything is destroyed), then destroys
every pnsgx_ actor and rebuilds the same yards on the same blocks.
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
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pnsgx_"
FOLDER = "City/Paradise/NeonSignGarden"
ASSETS = "/Game/City/Paradise/NeonSignGarden/Materials"

SITE_W, SITE_D = 5200.0, 3600.0        # one yard terrace, 52 x 36 m
FLAT_TOL = 100.0                       # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_YARDS = 3
MAX_LIGHTS = 12
SIGN_TOP = 880.0                       # clearance height above the traced ground (motif crowns)

# Giant sign faces, rotating per yard: (name, neon material key, motif kind).
SIGN_FACES = [
    ("STARLIGHT", "neon_pink", "star"),
    ("VELVET MOON", "neon_violet", "crescent"),
    ("HOTEL COSMOS", "neon_cyan", "sun"),
    ("SILVER PALM", "neon_ice", "sun"),
    ("MIDNIGHT AUTO", "neon_amber", "diamond"),
    ("PALM COURT", "neon_green", "arrow"),
    ("MOON PALACE", "neon_ice", "crescent"),
    ("THE ELECTRIC STAR", "neon_red", "star"),
    ("ORCHID LOUNGE", "neon_pink", "flower"),
    ("GOLDEN ARROW", "neon_amber", "arrow"),
    ("BLUE HAVEN", "neon_cyan", "wave"),
    ("VENUS", "neon_violet", "star"),
    ("DIAMOND CLUB", "neon_ice", "diamond"),
    ("SUNSET MOTEL", "neon_amber", "sun"),
    ("ORBIT ROOM", "neon_green", "circle"),
    ("LUCID", "neon_pink", "flower"),
    ("NIGHT OWL", "neon_cyan", "crescent"),
    ("RED COMET", "neon_red", "arrow"),
]
NEON_RGB = {
    "neon_pink": (255, 140, 200),
    "neon_cyan": (140, 240, 255),
    "neon_amber": (255, 190, 90),
    "neon_violet": (190, 150, 255),
    "neon_ice": (170, 210, 255),
    "neon_green": (140, 255, 170),
    "neon_red": (255, 120, 100),
}
DISTRICT_ORDER = ["south", "music", "market", "west", "northwest", "fashion", "cinema", "oldtown"]

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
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


# ------------------------------------------------------------------ own materials
def make_mat(name, rgb, rough=0.6, metal=0.0, emit=None):
    """This job's own material under NeonSignGarden/Materials. An existing one is reused as
    created; a new one is built once (base colour, roughness, metallic, optional emissive wash)
    and flagged for instanced use."""
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is not None:
        return m
    m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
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


def build_materials():
    """All materials for this job, made fresh in this job's own folder. None is shared."""
    M.update({
        "pave": make_mat("M_PNSG_Paving", (0.16, 0.16, 0.175), 0.85),            # dark yard field
        "band": make_mat("M_PNSG_Band", (0.07, 0.07, 0.08), 0.70),               # flush dark bands
        "gravel": make_mat("M_PNSG_Gravel", (0.52, 0.52, 0.50), 0.95),           # pale grey paths
        "stone": make_mat("M_PNSG_Stone", (0.60, 0.60, 0.58), 0.75),             # kerbs, plinths
        "stonedark": make_mat("M_PNSG_StoneDark", (0.24, 0.24, 0.26), 0.60),     # coping, bench legs
        "pale": make_mat("M_PNSG_PaleStone", (0.78, 0.78, 0.75), 0.60),          # counter tops, table tops
        "black": make_mat("M_PNSG_Black", (0.018, 0.019, 0.023), 0.50, 0.30),    # sign panels, fascia
        "darkmetal": make_mat("M_PNSG_DarkMetal", (0.075, 0.080, 0.088), 0.40, 0.85),
        "steel": make_mat("M_PNSG_Steel", (0.58, 0.61, 0.64), 0.20, 1.0),        # sign posts, braces
        "brass": make_mat("M_PNSG_Brass", (0.62, 0.45, 0.18), 0.32, 1.0),        # rails, trim
        "soil": make_mat("M_PNSG_Soil", (0.030, 0.031, 0.031), 0.95),
        "bark": make_mat("M_PNSG_Bark", (0.075, 0.077, 0.082), 0.90),            # charcoal bark
        "leaf": make_mat("M_PNSG_Leaf", (0.070, 0.190, 0.058), 0.85),
        "leaf2": make_mat("M_PNSG_LeafLime", (0.115, 0.255, 0.068), 0.85),
        "seat": make_mat("M_PNSG_SeatRed", (0.42, 0.065, 0.075), 0.55),          # bar stool seats
        "bottle_teal": make_mat("M_PNSG_BottleTeal", (0.06, 0.34, 0.36), 0.18, 0.0, emit=0.35),
        "bottle_green": make_mat("M_PNSG_BottleGreen", (0.09, 0.32, 0.16), 0.18, 0.0, emit=0.30),
        "bottle_clear": make_mat("M_PNSG_BottleClear", (0.72, 0.82, 0.85), 0.10, 0.0, emit=0.45),
        "bulb_warm": make_mat("M_PNSG_BulbWarm", (1.00, 0.82, 0.55), 0.40, 0.0, emit=2.2),
        "glow_warm": make_mat("M_PNSG_GlowWarm", (1.00, 0.80, 0.52), 0.45, 0.0, emit=1.8),
        "neon_pink": make_mat("M_PNSG_NeonPink", (1.00, 0.16, 0.55), 0.35, 0.0, emit=3.0),
        "neon_cyan": make_mat("M_PNSG_NeonCyan", (0.10, 0.82, 0.92), 0.35, 0.0, emit=3.0),
        "neon_amber": make_mat("M_PNSG_NeonAmber", (1.00, 0.60, 0.12), 0.35, 0.0, emit=2.6),
        "neon_violet": make_mat("M_PNSG_NeonViolet", (0.55, 0.30, 1.00), 0.35, 0.0, emit=2.6),
        "neon_ice": make_mat("M_PNSG_NeonIce", (0.55, 0.80, 1.00), 0.35, 0.0, emit=2.3),
        "neon_green": make_mat("M_PNSG_NeonGreen", (0.28, 1.00, 0.44), 0.35, 0.0, emit=2.4),
        "neon_red": make_mat("M_PNSG_NeonRed", (1.00, 0.18, 0.12), 0.35, 0.0, emit=2.6),
    })
    log(f"materials: {len(M)} own materials ready in {ASSETS}")
    return M


# ------------------------------------------------------------------ instancing
_sds = [None]


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one engine mesh in one material."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)          # set first: a failure below still leaves a pnsgx_ actor to clean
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    try:
        for _m in comp.get_materials():
            if _m is not None:
                mel.set_base_material_usage(_m.get_base_material(),
                                            unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    except Exception as e:  # noqa: BLE001
        log(f"  note: ISM usage flag not set on {label}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("neon", "bulb", "glow", "bottle")


class Batch:
    """Instances queued by (part label, mesh, material key). box/cyl/ell take centre positions
    and full sizes on the 100 cm engine shapes; bar/seg join two world points."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in M:
            raise KeyError(f"material key {mk!r} is not a known material")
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

    def bar(self, label, mk, p0, p1, w, h=None):
        """A straight square-section bar from world point p0 to p1 (positive pitch raises local +x)."""
        h = w if h is None else h
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or min(w, h) < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self._put(label, CUBE, mk, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                         yaw, pitch, 0.0, ln / 100.0, w / 100.0, h / 100.0))

    def seg(self, label, mk, p0, p1, r):
        """A cylinder (100 cm tall, axis z) stretched from world point p0 to p1."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or r < 0.3:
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
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
            ism_actor(f"{label}_{mk or 'plain'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights queued")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, -90 faces -y)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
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
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small point light, no shadows (Map Check: no shadows a light does not need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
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
    """A local frame: lx forward (+x at yaw 0), ly left (+y at yaw 0), z up from oz.
    box()/cyl() take bottom/top heights above the frame; boxc()/ell()/rod() take a centre height.
    seg() joins two frame-local points (lx, ly, z above oz)."""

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

    def cyl(self, label, mk, lx, ly, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw + yaw, pitch, roll, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays its axis along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def seg(self, label, mk, p0, p1, r):
        """A cylinder between two frame-local points (lx, ly, z-above-oz)."""
        x0, y0 = self.world(p0[0], p0[1])
        x1, y1 = self.world(p1[0], p1[1])
        self.b.seg(label, mk, (x0, y0, self.oz + p0[2]), (x1, y1, self.oz + p1[2]), r)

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


def in_keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ neon tube motifs
def _circle_pts(cu, cv, r, n=20, a0=0.0, a1=360.0):
    pts = []
    steps = max(2, int(round(n * (a1 - a0) / 360.0)))
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        pts.append((cu + r * math.cos(a), cv + r * math.sin(a)))
    return pts


def motif_polylines(kind):
    """Tube motif outlines in panel plane (u along the panel, v up), centred on (0, 0)."""
    if kind == "star":
        pts = []
        for i in range(10):
            a = math.radians(-90.0 + i * 36.0)
            r = 88.0 if i % 2 == 0 else 38.0
            pts.append((r * math.cos(a), r * math.sin(a)))
        pts.append(pts[0])
        return [pts]
    if kind == "crescent":
        outer = _circle_pts(0.0, 0.0, 86.0, 20, 90.0, 270.0)
        inner = []
        for i in range(13):
            t = i / 12.0
            inner.append((-30.0 * math.sin(math.pi * t), 86.0 * math.cos(math.pi * t)))
        return [outer + inner]
    if kind == "sun":
        lines = [_circle_pts(0.0, 0.0, 52.0, 20)]
        for k in range(8):
            a = math.radians(k * 45.0 + 12.0)
            lines.append([(68.0 * math.cos(a), 68.0 * math.sin(a)),
                          (102.0 * math.cos(a), 102.0 * math.sin(a))])
        return lines
    if kind == "diamond":
        return [[(0.0, 96.0), (72.0, 0.0), (0.0, -96.0), (-72.0, 0.0), (0.0, 96.0)],
                [_circle_pts(0.0, 0.0, 26.0, 12)]]
    if kind == "arrow":
        return [[(-95.0, 0.0), (35.0, 0.0)],
                [(15.0, 48.0), (92.0, 0.0), (15.0, -48.0)]]
    if kind == "flower":
        lines = [_circle_pts(0.0, 0.0, 20.0, 12)]
        for k in range(6):
            a = math.radians(k * 60.0 + 90.0)
            lines.append(_circle_pts(52.0 * math.cos(a), 52.0 * math.sin(a), 34.0, 12))
        return lines
    if kind == "wave":
        lines = []
        for off in (26.0, -26.0):
            pts = []
            for i in range(25):
                u = -115.0 + 230.0 * i / 24.0
                pts.append((u, off + 26.0 * math.sin(math.radians(u * 3.2))))
            lines.append(pts)
        return lines
    return [_circle_pts(0.0, 0.0, 80.0, 20)]


def tube_polyline(f, label, mk, pts, y, zc, r=3.2):
    """Neon tube segments through panel-plane points (u, v) at fixed ly=y, centre height zc."""
    for line in pts:
        for i in range(len(line) - 1):
            (u0, v0), (u1, v1) = line[i], line[i + 1]
            f.seg(label, mk, (u0, y, zc + v0), (u1, y, zc + v1), r)


# ------------------------------------------------------------------ small pieces
def bench(f, lx, ly, z0, facing):
    """A stone-and-slat bench at (lx, ly) on the paving, long along x, seat facing `facing`
    (+1 faces +y toward the north signs, -1 faces -y toward the south signs)."""
    for sx in (-78.0, 78.0):
        f.box("bench_leg", "stonedark", lx + sx, ly, z0, z0 + 42.0, 26.0, 52.0)
        f.box("bench_backpost", "darkmetal", lx + sx, ly - facing * 30.0, z0 + 50.0, z0 + 104.0, 18.0, 8.0)
    f.box("bench_seat", "darkmetal", lx, ly, z0 + 42.0, z0 + 50.0, 196.0, 62.0)
    for hz in (78.0, 98.0):
        f.box("bench_back", "darkmetal", lx, ly - facing * 26.0, z0 + hz - 6.0, z0 + hz + 6.0, 196.0, 10.0)
    bump("benches")


def bollard(f, lx, ly, z0):
    """A slim path bollard with a warm lens on top."""
    f.cyl("bollard", "darkmetal", lx, ly, z0 - 2.0, z0 + 68.0, 5.5)
    f.ell("bollard_lens", "bulb_warm", lx, ly, z0 + 72.0, 7.0, 7.0, 8.0)
    bump("bollard lights")


def planter(f, rng, lx, ly, z0, yaw=0.0):
    """A stone planter with soil and three leafy shrubs."""
    pf = f.sub(lx, ly, yaw)
    pf.box("planter", "stonedark", 0.0, 0.0, z0, z0 + 46.0, 340.0, 130.0)
    pf.box("planter_soil", "soil", 0.0, 0.0, z0 + 42.0, z0 + 48.0, 312.0, 102.0)
    for ey in (-57.0, 57.0):
        pf.box("planter_rim", "stone", 0.0, ey, z0 + 46.0, z0 + 54.0, 356.0, 16.0)
    for ex in (-170.0, 170.0):
        pf.box("planter_rim", "stone", ex, 0.0, z0 + 46.0, z0 + 54.0, 16.0, 98.0)
    for dx in (-105.0, 0.0, 105.0):
        pf.ell("planter_shrub", rng.choice(("leaf", "leaf2")), dx, rng.uniform(-14.0, 14.0),
               z0 + 82.0, rng.uniform(52.0, 68.0), 44.0, 40.0, yaw=rng.uniform(0.0, 360.0))
    bump("planters")


def small_tree(f, rng, lx, ly, z0, s=1.0):
    """A small yard tree: charcoal trunk, forked limbs and layered leaf blobs."""
    f.cyl("tree_trunk", "bark", lx, ly, z0 - 4.0, z0 + 250.0 * s, 10.0 * s)
    f.seg("tree_limb", "bark", (lx, ly, z0 + 200.0 * s),
          (lx + 90.0 * s, ly + 40.0 * s, z0 + 310.0 * s), 5.0 * s)
    f.seg("tree_limb", "bark", (lx, ly, z0 + 215.0 * s),
          (lx - 80.0 * s, ly - 50.0 * s, z0 + 320.0 * s), 5.0 * s)
    for dx, dy, hz, r in ((0.0, 0.0, 350.0, 120.0), (85.0, 35.0, 310.0, 75.0), (-75.0, -30.0, 315.0, 70.0)):
        f.ell("tree_leaf", rng.choice(("leaf", "leaf2")), lx + dx * s, ly + dy * s, z0 + hz * s,
              r * s, r * 0.85 * s, r * 0.55 * s, yaw=rng.uniform(0.0, 360.0))
    bump("yard trees")


def stool(f, lx, ly, z0):
    """One bar stool: red seat, brass rim, black post and base disc."""
    f.cyl("stool_seat", "seat", lx, ly, z0 + 62.0, z0 + 70.0, 20.0)
    f.cyl("stool_rim", "brass", lx, ly, z0 + 59.0, z0 + 62.5, 21.0)
    f.cyl("stool_post", "black", lx, ly, z0 + 6.0, z0 + 60.0, 3.5)
    f.cyl("stool_base", "darkmetal", lx, ly, z0 - 1.0, z0 + 7.0, 16.0)
    bump("bar stools")


# ------------------------------------------------------------------ the giant signs
def giant_sign(f, cx, cy, facing, name, mk, motif):
    """One giant freestanding vintage neon sign at (cx, cy), its face toward `facing` (+1 faces +y).

    Twin steel posts on a stone plinth carry a dark panel (620 wide, z 175..575) with a neon tube
    border, a warm bulb row along the top edge and the lit name; a tube motif crown rides above
    the panel on short supports. A colour-matched uplight sits at the foot, facing the panel."""
    rgb = NEON_RGB[mk]
    front_y = cy + facing * 14.0           # panel face, tube plane just proud of it
    text_y = cy + facing * 20.0
    text_yaw = 90.0 if facing > 0 else -90.0
    # plinth and posts (posts behind the panel)
    f.box("sign_plinth", "stone", cx, cy - facing * 8.0, -2.0, 55.0, 740.0, 190.0)
    f.box("sign_plinth_cap", "stonedark", cx, cy - facing * 8.0, 55.0, 63.0, 760.0, 208.0)
    for dx in (-265.0, 265.0):
        f.cyl("sign_post", "steel", cx + dx, cy - facing * 22.0, 55.0, 640.0, 9.0)
        f.ell("sign_postball", "steel", cx + dx, cy - facing * 22.0, 646.0, 13.0, 13.0, 13.0)
        # rear brace from the post foot back to the plinth's back edge
        f.seg("sign_brace", "steel", (cx + dx, cy - facing * 22.0, 260.0),
              (cx + dx, cy - facing * 95.0, 60.0), 5.0)
        f.box("sign_postfoot", "darkmetal", cx + dx, cy - facing * 22.0, 55.0, 75.0, 70.0, 70.0)
    # panel, dark frame behind it slightly larger so the panel reads as inset
    f.box("sign_frame", "darkmetal", cx, cy, 168.0, 582.0, 648.0, 16.0)
    f.box("sign_panel", "black", cx, cy + facing * 5.0, 178.0, 572.0, 620.0, 10.0)
    # neon tube border on the face, inset 20 cm from the panel edges
    if facing > 0:
        corners = [(-290.0, 198.0), (290.0, 198.0), (290.0, 552.0), (-290.0, 552.0), (-290.0, 198.0)]
    else:
        corners = [(290.0, 198.0), (-290.0, 198.0), (-290.0, 552.0), (290.0, 552.0), (290.0, 198.0)]
    sf = f.sub(cx, 0.0, 0.0)
    tube_polyline(sf, "sign_tube", mk, [corners], facing * 14.0, 0.0, r=3.4)
    # warm bulb row along the top edge of the face
    bx = -275.0
    while bx <= 275.0:
        f.ell("sign_bulb", "bulb_warm", cx + bx, cy + facing * 16.0, 562.0, 7.5, 7.5, 7.5)
        bx += 55.0
    # the lit name across the panel
    size = min(54.0, 540.0 / max(1.0, 0.62 * len(name)))
    f.text("sign_name", name, cx, text_y, 372.0, size, rgb, yaw=text_yaw)
    # motif crown above the panel, on two short supports from the panel top
    for dx in (-60.0, 60.0):
        f.seg("sign_crownpost", "steel", (cx + dx, cy, 575.0), (cx + dx, cy + facing * 6.0, 715.0), 4.0)
    tube_polyline(sf, "sign_motif", mk, motif_polylines(motif), facing * 14.0, 762.0, r=3.4)
    f.ell("sign_motif_boss", "bulb_warm", cx, front_y, 762.0, 9.0, 9.0, 9.0)
    # uplight at the foot, lens facing the panel
    f.cyl("sign_uplight", "darkmetal", cx, cy + facing * 105.0, -2.0, 14.0, 11.0)
    f.cyl("sign_uplens", mk, cx, cy + facing * 105.0, 14.0, 19.0, 7.5)
    bump("giant neon signs")


# ------------------------------------------------------------------ the night bar
def night_bar(f, rng, yard_idx):
    """The night bar pavilion at the yard's east end, counter facing west (-x) across the yard."""
    bx, by = 2050.0, 0.0
    bar_name = ["THE NIGHT BAR", "VELVET HOUR BAR", "AFTERGLOW BAR"][yard_idx % 3]
    # pad and posts
    f.box("bar_pad", "stone", bx, by, -2.0, 6.0, 1050.0, 1900.0)
    for (px, py) in ((-420.0, -780.0), (-420.0, 780.0), (420.0, -780.0), (420.0, 780.0)):
        f.box("bar_post", "black", bx + px, by + py, 6.0, 300.0, 22.0, 22.0)
        f.box("bar_postfoot", "darkmetal", bx + px, by + py, 6.0, 20.0, 52.0, 52.0)
    # roof slab with a pale stone cap edge, and the black fascia on its west face
    f.box("bar_roof", "darkmetal", bx, by, 300.0, 322.0, 1020.0, 1860.0)
    f.box("bar_roofcap", "pale", bx, by, 322.0, 332.0, 1060.0, 1900.0)
    f.box("bar_fascia", "black", bx - 505.0, by, 228.0, 302.0, 16.0, 1760.0)
    # neon strip under the fascia's west edge, name lit on the fascia facing west
    f.seg("bar_neonstrip", "neon_pink", (bx - 518.0, by - 820.0, 224.0), (bx - 518.0, by + 820.0, 224.0), 3.4)
    f.text("bar_name", bar_name, bx - 520.0, by, 265.0, 36.0, NEON_RGB["neon_pink"], yaw=180.0)
    # counter on the west face: dark body, pale top, brass foot rail, five stools
    f.box("bar_body", "darkmetal", bx - 360.0, by, 4.0, 106.0, 85.0, 1320.0)
    f.box("bar_top", "pale", bx - 370.0, by, 106.0, 116.0, 125.0, 1440.0)
    f.box("bar_kick", "black", bx - 400.0, by, 4.0, 26.0, 8.0, 1280.0)
    f.rod("bar_footrail", "brass", bx - 430.0, by, 34.0, 1300.0, 3.2, roll=90.0)
    for sy in (-520.0, -260.0, 0.0, 260.0, 520.0):
        stool(f, bx - 520.0, by + sy, 6.0)
    # back bar along the east inner face: cabinet, two glowing shelves, bottles
    f.box("bar_cabinet", "black", bx + 360.0, by, 4.0, 150.0, 70.0, 1300.0)
    f.box("bar_backglow", "glow_warm", bx + 318.0, by, 150.0, 296.0, 6.0, 1240.0)
    for sz in (168.0, 226.0):
        f.box("bar_shelf", "steel", bx + 308.0, by, sz - 3.0, sz + 1.0, 26.0, 1220.0)
        f.box("bar_shelfglow", "glow_warm", bx + 300.0, by, sz + 1.5, sz + 5.0, 8.0, 1180.0)
        for j in range(12):
            boty = by - 540.0 + j * 98.0 + rng.uniform(-10.0, 10.0)
            bh = rng.uniform(22.0, 34.0)
            f.cyl("bar_bottle", rng.choice(("bottle_teal", "bottle_green", "bottle_clear")),
                  bx + 308.0, boty, sz + 1.0, sz + 1.0 + bh, rng.uniform(3.4, 4.6))
    # pendant bulbs under the roof
    for py in (-450.0, 0.0, 450.0):
        f.cyl("bar_pendant_wire", "black", bx - 60.0, by + py, 250.0, 300.0, 1.8)
        f.ell("bar_pendant", "bulb_warm", bx - 60.0, by + py, 238.0, 10.0, 10.0, 13.0)
    f.light("bar_light", bx - 60.0, by, 235.0, 340.0, 1250.0, (255, 190, 140))
    # two high tables west of the bar, two stools each
    for ty in (-560.0, 560.0):
        tx = bx - 780.0
        f.cyl("bar_table_top", "pale", tx, by + ty, 100.0, 109.0, 47.0)
        f.cyl("bar_table_rim", "brass", tx, by + ty, 97.0, 101.0, 48.0)
        f.cyl("bar_table_post", "darkmetal", tx, by + ty, 6.0, 98.0, 5.0)
        f.cyl("bar_table_base", "darkmetal", tx, by + ty, -1.0, 8.0, 30.0)
        stool(f, tx - 95.0, by + ty, 6.0)
        stool(f, tx + 95.0, by + ty, 6.0)
        for dx in (-14.0, 16.0):       # drinks on the top
            f.cyl("bar_glass", rng.choice(("bottle_teal", "bottle_clear")), tx + dx, by + ty + rng.uniform(-12.0, 12.0),
                  109.0, 122.0, 4.2)
    bump("night bars")


# ------------------------------------------------------------------ one yard
def festoon(f, lx, ly0, ly1, z_top, sag=95.0):
    """A sagging bulb string across the spine between two sign posts."""
    y = ly0
    prev_y = None
    prev_z = None
    while y <= ly1 + 0.1:
        t = (y - ly0) / max(1.0, ly1 - ly0)
        z = z_top - sag * math.sin(math.pi * t)
        if prev_y is not None:
            f.seg("festoon_wire", "darkmetal", (lx, prev_y, prev_z), (lx, y, z), 1.6)
        f.ell("festoon_bulb", "bulb_warm", lx, y, z - 9.0, 5.0, 5.0, 7.0)
        bump("festoon bulbs")
        prev_y, prev_z = y, z
        y += 165.0


def build_yard(local, cx, cy, pz_top, foot, gz_out, yard_idx, rng):
    """Queue one whole neon sign yard into the sub-batch `local` (the caller claimed the site)."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    f = Frame(local, cx, cy, pz_top, 0.0)
    foot_rel = foot - pz_top
    # terrace body and the dark paved field on it (paving top is the frame's z 0)
    f.box("terrace_body", "stone", 0.0, 0.0, foot_rel, -10.0, 2 * hw, 2 * hd)
    f.box("pave_field", "pave", 0.0, 0.0, -10.0, 0.0, 2 * hw, 2 * hd)
    # flush dark paving bands across the field, tops 1.5 cm over it (never coplanar)
    for bx in (-1800.0, -900.0, 900.0, 1800.0):
        f.box("pave_band", "band", bx, 0.0, -1.0, 1.5, 26.0, 2 * hd - 60.0)
    # kerb ring with a dark coping; the south run leaves the 520 cm gate gap at lx -1900
    gate_cx = -1900.0
    f.box("kerb_n", "stone", 0.0, hd - 15.0, 0.0, 22.0, 2 * hw, 30.0)
    for gx0, gx1 in ((-hw + 30.0, gate_cx - 300.0), (gate_cx + 300.0, hw - 30.0)):
        f.box("kerb_s", "stone", (gx0 + gx1) / 2.0, -hd + 15.0, 0.0, 22.0, gx1 - gx0, 30.0)
    for s in (-1.0, 1.0):
        f.box("kerb_side", "stone", s * (hw - 15.0), 0.0, 0.0, 22.0, 30.0, 2 * hd - 60.0)
    f.box("kerb_cope_n", "stonedark", 0.0, hd - 15.0, 22.0, 27.0, 2 * hw, 36.0)
    for gx0, gx1 in ((-hw + 30.0, gate_cx - 300.0), (gate_cx + 300.0, hw - 30.0)):
        f.box("kerb_cope_s", "stonedark", (gx0 + gx1) / 2.0, -hd + 15.0, 22.0, 27.0, gx1 - gx0, 36.0)
    for s in (-1.0, 1.0):
        f.box("kerb_cope_side", "stonedark", s * (hw - 15.0), 0.0, 22.0, 27.0, 36.0, 2 * hd - 64.0)
    # gate piers, arch beam with neon border and lit name, steps down outside
    for s in (-1.0, 1.0):
        f.box("gate_pier", "stone", gate_cx + s * 308.0, -hd + 15.0, 0.0, 210.0, 66.0, 66.0)
        f.box("gate_piercap", "stonedark", gate_cx + s * 308.0, -hd + 15.0, 210.0, 222.0, 82.0, 82.0)
        f.ell("gate_pierball", "bulb_warm", gate_cx + s * 308.0, -hd + 15.0, 238.0, 17.0, 17.0, 17.0)
    f.box("gate_beam", "black", gate_cx, -hd + 15.0, 308.0, 368.0, 700.0, 16.0)
    f.seg("gate_tube", "neon_pink", (gate_cx - 325.0, -hd + 4.0, 320.0), (gate_cx + 325.0, -hd + 4.0, 320.0), 3.2)
    f.seg("gate_tube", "neon_pink", (gate_cx - 325.0, -hd + 4.0, 356.0), (gate_cx + 325.0, -hd + 4.0, 356.0), 3.2)
    f.text("gate_name", "NEON SIGN GARDEN", gate_cx, -hd + 1.0, 338.0, 30.0, NEON_RGB["neon_pink"], yaw=-90.0)
    for s in (-1.0, 1.0):
        f.seg("gate_post", "steel", (gate_cx + s * 308.0, -hd + 15.0, 222.0),
              (gate_cx + s * 308.0, -hd + 15.0, 338.0), 6.0)
    drop = pz_top - gz_out
    if drop >= 25.0:
        n = int(math.ceil(drop / 17.0))
        rise = drop / n
        for k in range(n):
            f.box("gate_step", "stone", gate_cx, -hd - 18.0 - 36.0 * k, foot_rel, -rise * (k + 1), 460.0, 36.0)
        bump("gate step flights")
    f.box("gate_threshold", "pave", gate_cx, -hd + 45.0, 0.0, 5.0, 540.0, 90.0)
    # gravel paths: centre spine (top 7), two sign-front paths (top 6), cross paths (top 6.5),
    # so overlapping tops never share a height
    f.box("path_spine", "gravel", -375.0, 0.0, 0.0, 7.0, 4050.0, 340.0)
    for sy in (-1250.0, 1250.0):
        f.box("path_sign", "gravel", -150.0, sy, 0.0, 6.0, 4500.0, 240.0)
    for sx in (-1750.0, 1750.0):
        f.box("path_cross", "gravel", sx, 0.0, 0.0, 6.5, 240.0, 2740.0)
    f.light("yard_glow", -700.0, 0.0, 320.0, 150.0, 1100.0, (170, 210, 255))
    # six giant signs: three facing north across the spine, three facing south
    faces = SIGN_FACES[yard_idx * 6:(yard_idx + 1) * 6]
    for i, lx in enumerate((-1750.0, 0.0, 1750.0)):
        name, mk, motif = faces[i]
        giant_sign(f, lx, 1250.0, -1, name, mk, motif)
    for i, lx in enumerate((-1750.0, 0.0, 1750.0)):
        name, mk, motif = faces[3 + i]
        giant_sign(f, lx, -1250.0, 1, name, mk, motif)
    # festoon strings across the spine over the two outer sign pairs
    festoon(f, -1750.0, -1180.0, 1180.0, 620.0)
    festoon(f, 1750.0, -1180.0, 1180.0, 620.0)
    bump("festoon runs", 2)
    # the night bar at the east end
    night_bar(f, rng, yard_idx)
    # benches on the paving beside the spine, facing the sign rows
    bench(f, -950.0, 300.0, 0.0, 1)
    bench(f, 150.0, 300.0, 0.0, 1)
    bench(f, 950.0, -300.0, 0.0, -1)
    bench(f, -150.0, -300.0, 0.0, -1)
    # bollard lights along the spine edges
    for bx in (-2050.0, -1150.0, -250.0, 650.0, 1450.0):
        bollard(f, bx, 215.0, 0.0)
        bollard(f, bx, -215.0, 0.0)
    # planters at the east corners, small trees at the west corners
    planter(f, rng, 2220.0, 1420.0, 0.0)
    planter(f, rng, 2220.0, -1420.0, 0.0)
    small_tree(f, rng, -2320.0, 1420.0, 0.0, rng.uniform(0.9, 1.05))
    small_tree(f, rng, -2320.0, -1420.0, 0.0, rng.uniform(0.9, 1.05))
    bump("neon sign yards")


# ------------------------------------------------------------------ one yard on one block
def try_block(b, clear, block, district, yard_idx, rng):
    """Try the block's centre-area spots as a yard site. Returns the centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    bcx, bcy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    cands = [(0.0, 0.0)]
    for ox in (-1200.0, 1200.0):
        for oy in (-900.0, 900.0):
            cands.append((ox, oy))
    cands += [(0.0, -1200.0), (0.0, 1200.0), (-1200.0, 0.0), (1200.0, 0.0)]
    random.Random(OP.seed(P + block)).shuffle(cands)
    for (ox, oy) in cands:
        cx, cy = bcx + ox, bcy + oy
        if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
                or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
            continue
        gate_pt = (cx - 1900.0, cy - hd - 180.0)
        if in_keepout(cx - hw, cy - hd) or in_keepout(cx + hw, cy + hd) or in_keepout(cx, cy) \
                or in_keepout(*gate_pt):
            continue
        pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
               (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd), gate_pt]
        zs = []
        ok = True
        for (qx, qy) in pts:
            if in_keepout(qx, qy):
                ok = False
                break
            z = land(clear, qx, qy)
            if z is None:
                ok = False
                break
            zs.append(z)
        if not ok or len(zs) != len(pts):
            continue
        if max(zs) - min(zs) > FLAT_TOL:
            continue
        gz = max(zs)
        foot = min(zs) - 120.0
        if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + SIGN_TOP,
                              what=f"neon sign yard {block} ({district})"):
            continue
        local = Batch()
        snap = dict(COUNT)
        try:
            build_yard(local, cx, cy, gz + 2.0, foot, zs[-1], yard_idx, rng)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"yard FAILED on {block} ({district}), nothing from it kept: {e}\n"
                f"{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + SIGN_TOP)
        b.merge(local)
        log(f"built neon sign yard {yard_idx + 1} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, paving {gz + 2.0:.0f})")
        return (cx, cy)
    log(f"skip {block} ({district}): no interior spot with room for a yard")
    return None


# ------------------------------------------------------------------ run
def run():
    build_materials()             # before anything is destroyed: a failure here stops the run
    for mesh in (CUBE, CYL, SPHERE):
        if unreal.load_asset(mesh) is None:
            raise RuntimeError(f"required engine mesh missing: {mesh}")
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                    # (district, block, cx, cy)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_YARDS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed(P + block))
            at = try_block(batch, clear, block, district, len(built), rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a neon sign yard")

    batch.flush()
    log(f"yards built: {len(built)}/{MAX_YARDS} " +
        (", ".join(f"yard {i + 1} on {blk} ({d})" for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if not built:
        log("ERROR: no yard built; job 1100 asks for a walk-through yard of giant vintage neon "
            "signs with a night bar (every tried block was reported above)")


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
