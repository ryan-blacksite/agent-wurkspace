"""par_speakeasy_row: a street of hidden-door speakeasies (job 1028 of the office swarm).

SWARM.md job row 1028, word for word:
"| 1028 | `par_speakeasy_row` | Speakeasy row: a street of hidden-door speakeasies with lantern-lit entries and brick facades | `pspk2x_` | `City/Paradise/SpeakeasyRow` |  | open |"

Governing text (RULES.md + SWARM.md, the parts that bind this job): additions only, never
replace/move/hide anything built; destroy only this job's own pspk2x_ prefix at the start and
build again (re-running gives the same result); every spot checked with Scripts/city_clear.py,
stood on clear.ground(x, y), skipped and logged when blocked; folder City/Paradise/SpeakeasyRow;
own materials made in this job's folder (never editing shared ones); no save, delete or shell
calls; keep out of the tower and the office; invented names only, no people, no real brands.

What it builds (label prefix pspk2x_, folder City/Paradise/SpeakeasyRow): up to six narrow
brick-front speakeasy units in a row along one block edge (a street wall), tried first in Old
Town then on downtown business side streets. Each unit is its own freestanding shallow building
(nothing cut into another job's building): brick piers with a lintel band, parapet and coping;
a recessed hidden door leaf standing ajar with brass knob and a warm transom glow; a big shop
window with warm emissive glass, dark mullions and a stone sill, with a lit interior hint
behind it (glow panel, shelf, bottles); a dark fascia board with the joint's invented name and
a small dim decoy trade name; a hanging brass-rod sign; two amber wall lanterns flanking the
door and one warm shadowless point light per unit; a stone stoop, planter pots with shrubs, a
slanted awning over the window and a bench. Engine shapes only, instanced (one ISM actor per
part across all units); materials are this job's own, made in /Game/City/Paradise/SpeakeasyRow.

Run in the live editor (PC session only):
    py "Scripts/par_speakeasy_row.py"
Log: par_speakeasy_row.txt next to this script. Safe to re-run.
Model: Muse Spark 1.3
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
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pspk2x_"
FOLDER = "City/Paradise/SpeakeasyRow"
GAME = "/Game/City/Paradise/SpeakeasyRow"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

LOG = []
COUNT = {}
SKIPPED = []
PLACES = []
M = {}
PARTS = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

# (decoy trade painted small on the fascia, real joint name lit above it)
NAMES = [
    ("BARBER — CLOSE SHAVES", "The Blind Tiger"),
    ("KEYS CUT WHILE YOU WAIT", "Velvet & Rye"),
    ("PIANO TUNER — J. ALDEN", "The Gilded Lark"),
    ("UMBRELLA HOSPITAL", "Half Moon Club"),
    ("TAILOR — H. OKAFOR", "Mabel's Room"),
    ("RADIO REPAIR", "The Cinder Fox"),
]

MAX_UNITS = 6
UNIT_PITCH = 1350.0       # centre-to-centre spacing along the street wall
HALF_W = 575.0            # unit half width (facade 1150 cm wide)
INSET = 800.0             # facade centre this far inside the block edge (stoop reaches 340
                          # toward the street, so it stays inside the block with room to spare)
MAX_SLOPE = 250.0         # ground samples across one unit must lie within this
ROOM_TOP = 520.0          # clearance/claim height above the deck (coping 436 + margin)


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ own materials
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


def make_mat(name, rgb, rough=0.7, metal=0.0, emit=0.0):
    """A flat material in this job's folder, loaded when a previous run already made it."""
    path = "%s/%s" % (GAME, name)
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log("material %s: ISM flag not set (%s)" % (name, ex))
    mel.connect_material_property(_const3(m, rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(
            _const3(m, (rgb[0] * emit, rgb[1] * emit, rgb[2] * emit)), "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def make_materials():
    """This job's own materials. Runs before anything is destroyed, so a failure here stops
    the run with the old pspk2x_ build intact."""
    defs = {
        "brick": ((0.40, 0.14, 0.10), 0.85, 0.0, 0.0),
        "stone": ((0.60, 0.58, 0.55), 0.80, 0.0, 0.0),
        "trim": ((0.05, 0.05, 0.06), 0.55, 0.35, 0.0),
        "door": ((0.06, 0.11, 0.09), 0.50, 0.10, 0.0),
        "brass": ((0.72, 0.53, 0.25), 0.35, 0.90, 0.0),
        "glass": ((1.00, 0.70, 0.40), 0.25, 0.0, 1.6),
        "lantern": ((1.00, 0.60, 0.26), 0.40, 0.0, 2.4),
        "glow": ((0.55, 0.32, 0.15), 0.60, 0.0, 1.1),
        "awning": ((0.10, 0.10, 0.12), 0.70, 0.10, 0.0),
        "leaf": ((0.15, 0.33, 0.15), 0.90, 0.0, 0.0),
        "planter": ((0.24, 0.24, 0.26), 0.80, 0.0, 0.0),
        "board": ((0.07, 0.07, 0.08), 0.60, 0.10, 0.0),
    }
    for key, (rgb, rough, metal, emit) in defs.items():
        M[key] = make_mat("M_Pspk2x_" + key.title().replace("_", ""), rgb, rough, metal, emit)
    PARTS.update({
        "slab": (CUBE, "stone"),
        "pier": (CUBE, "brick"),
        "lintel": (CUBE, "brick"),
        "parapet": (CUBE, "brick"),
        "coping": (CUBE, "stone"),
        "side": (CUBE, "brick"),
        "back": (CUBE, "brick"),
        "roof": (CUBE, "trim"),
        "jamb": (CUBE, "trim"),
        "recess": (CUBE, "trim"),
        "door": (CUBE, "door"),
        "knob": (SPHERE, "brass"),
        "transom": (CUBE, "lantern"),
        "glass": (CUBE, "glass"),
        "mullion": (CUBE, "trim"),
        "sill": (CUBE, "stone"),
        "glowpanel": (CUBE, "glow"),
        "shelf": (CUBE, "trim"),
        "bottle": (CYL, "glass"),
        "fascia": (CUBE, "board"),
        "fasciatrim": (CUBE, "brass"),
        "bracket": (CUBE, "trim"),
        "lanternglass": (CUBE, "lantern"),
        "stoop": (CUBE, "stone"),
        "pot": (CUBE, "planter"),
        "shrub": (SPHERE, "leaf"),
        "awning": (CUBE, "awning"),
        "rod": (CYL, "brass"),
        "hangboard": (CUBE, "board"),
        "benchseat": (CUBE, "stone"),
        "benchleg": (CUBE, "trim"),
    })
    log("materials: %d own assets in %s" % (len(M), GAME))


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh_path, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material."""
    sm = unreal.load_asset(mesh_path)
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glass", "lantern", "glow", "transom", "bottle")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and point lights.
    flush() makes one ISM actor per part across all units."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def mesh(self, key, x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=1.0, sz=1.0):
        if key not in PARTS:
            raise KeyError("part %r is not defined" % (key,))
        sm, mk = PARTS[key]
        self.q.setdefault((key, sm, mk), []).append(xform(x, y, z, yaw, pitch, 0.0, sx, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 190, 120)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: kv[0][0]):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(label, mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights" % (n, len(self.q), len(self.texts), len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []
        return n


_TEXT_N = [0]
_LIGHT_N = [0]


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (front is +x)."""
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
        log("  text alignment not set for %s: %s" % (label, e))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz (the deck top)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, key, lx, ly, z0, w, d, h, yaw=0.0):
        """A box part: (lx, ly) centre in local cm, z0 bottom above deck, w(x)/d(y)/h(z) in cm."""
        x, y = self.world(lx, ly)
        self.b.mesh(key, x, y, self.oz + z0 + h / 2.0, self.yaw + yaw,
                    sx=w / 100.0, sy=d / 100.0, sz=h / 100.0)

    def cyl(self, key, lx, ly, z0, r, h, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.mesh(key, x, y, self.oz + z0 + h / 2.0, self.yaw + yaw,
                    sx=2.0 * r / 100.0, sy=2.0 * r / 100.0, sz=h / 100.0)

    def ball(self, key, lx, ly, zc, r, sz=1.0):
        x, y = self.world(lx, ly)
        s = 2.0 * r / 100.0
        self.b.mesh(key, x, y, self.oz + zc, self.yaw, sx=s, sy=s, sz=s * sz)

    def slab(self, key, lx, ly, z0, w, d, h, yaw=0.0, pitch=0.0):
        """A box part whose centre (not bottom) sits at z0, with optional pitch (awning)."""
        x, y = self.world(lx, ly)
        self.b.mesh(key, x, y, self.oz + z0, self.yaw + yaw, pitch,
                    sx=w / 100.0, sy=d / 100.0, sz=h / 100.0)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        _TEXT_N[0] += 1
        self.b.text("sign_%d_%s" % (_TEXT_N[0], label), text, x, y, self.oz + zc,
                    self.yaw + yaw, size, rgb)

    def light(self, lx, ly, zc, intensity, radius, rgb=(255, 190, 120)):
        x, y = self.world(lx, ly)
        _LIGHT_N[0] += 1
        self.b.light("light_%d" % _LIGHT_N[0], x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


DOOR_OPEN = 145.0  # the hidden door leaf stands ajar, swung into the recess off the street


def build_unit(b, fx, fy, yaw, deck, decoy_name, joint_name, rng):
    """One speakeasy unit. Frame +x faces the street; the building runs back to local x -700."""
    f = Frame(b, fx, fy, deck, yaw)
    # floor slab (top at the deck) and the freestanding shell
    f.box("slab", -330, 0, -24, 1070, 1150, 24)
    f.box("side", -350, 545, 0, 700, 60, 400)
    f.box("side", -350, -545, 0, 700, 60, 400)
    f.box("back", -670, 0, 0, 60, 1150, 400)
    f.box("roof", -345, 0, 396, 710, 1150, 16)
    # brick facade: three piers, lintel band, parapet, stone coping
    f.box("pier", -30, -465, 0, 60, 220, 260)
    f.box("pier", -30, -112.5, 0, 60, 185, 260)
    f.box("pier", -30, 477.5, 0, 60, 195, 260)
    f.box("lintel", -30, 0, 260, 60, 1150, 80)
    f.box("parapet", -30, 0, 340, 60, 1150, 80)
    f.box("coping", -30, 0, 420, 70, 1160, 16)
    # window: stone sill, warm emissive glass set back, dark mullions, lit interior hint
    f.box("sill", -30, 180, 92, 100, 420, 18)
    f.box("glass", -72, 180, 118, 16, 384, 134)
    for my in (63.0, 138.0, 213.0, 288.0):
        f.box("mullion", -58, my, 118, 14, 8, 134)
    f.box("mullion", -58, 180, 181, 14, 384, 8)
    f.box("glowpanel", -260, 180, 60, 12, 360, 240)
    f.box("shelf", -238, 180, 168, 24, 340, 8)
    for i in range(6):
        f.cyl("bottle", -238, 40 + i * 56 + rng.uniform(-6, 6), 176, 9, 34)
    bump("bottles", 6)
    # hidden door: dark jambs, recess, ajar leaf with brass knob, warm transom glow
    f.box("jamb", -100, -351, 0, 200, 8, 260)
    f.box("jamb", -100, -209, 0, 200, 8, 260)
    f.box("recess", -196, -280, 0, 8, 150, 260)
    f.box("recess", -100, -280, -2, 200, 142, 4)
    hinge = f.sub(-60, -347, DOOR_OPEN, 0)
    hinge.box("door", 70, 0, 5, 140, 10, 250)
    hinge.ball("knob", 118, 8, 130, 5)
    bump("hidden doors")
    f.box("transom", -51, -280, 264, 22, 140, 12)
    # fascia: dark board proud of the parapet, brass trim, lit joint name + dim decoy trade
    f.box("fascia", 20, 0, 348, 36, 1150, 44)
    f.box("fasciatrim", 20, 0, 346, 38, 1150, 4)
    f.text("joint", joint_name, 40, 0, 376, 22, (255, 206, 150))
    f.text("decoy", decoy_name, 40, 0, 359, 11, (170, 150, 125))
    # hanging sign on a brass rod, facing along the street
    f.cyl("rod", 65, 480, 310, 4, 130, yaw=90.0)
    f.box("hangboard", 115, 480, 240, 100, 8, 70)
    f.text("hang", "KNOCK TWICE", 115, 486, 275, 10, (255, 206, 150), yaw=90.0)
    # two amber wall lanterns flanking the door + one warm shadowless light over the entry
    for lyy in (-460.0, -100.0):
        f.box("bracket", 7, lyy, 298, 14, 14, 6)
        f.box("lanternglass", 7, lyy, 268, 16, 16, 30)
        f.box("bracket", 7, lyy, 252, 20, 20, 6)
    f.light(130, -280, 290, 90, 800)
    bump("lanterns", 2)
    # stoop, planter pots with shrubs, slanted awning over the window, bench
    f.box("stoop", 115, -280, -4, 230, 170, 20)
    for pyy in (-470.0, -90.0):
        pf = f.sub(150, pyy, rng.uniform(-8, 8))
        pf.box("pot", 0, 0, 0, 64, 64, 64)
        pf.ball("shrub", 0, 0, 104, 40)
        pf.ball("shrub", 20, 12, 128, 26)
    bump("pots", 2)
    f.slab("awning", 70, 180, 305, 180, 470, 8, pitch=-17.0)
    f.box("benchseat", 80, 477.5, 45, 60, 180, 12)
    f.box("benchleg", 80, 412.5, 0, 50, 12, 45)
    f.box("benchleg", 80, 542.5, 0, 50, 12, 45)
    bump("units")


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def edge_slots(rect):
    """Candidate unit centres along each block edge, each facing the street across the
    sidewalk: south edge, then north, east, west."""
    x0, x1, y0, y1 = rect
    slots = []
    if x0 + 800.0 < x1 - 800.0:
        xs = []
        x = x0 + 800.0
        while x <= x1 - 800.0:
            xs.append(x)
            x += UNIT_PITCH
        for x in xs:
            slots.append((x, y0 + INSET, -90.0))
        for x in xs:
            slots.append((x, y1 - INSET, 90.0))
    if y0 + 800.0 < y1 - 800.0:
        ys = []
        y = y0 + 800.0
        while y <= y1 - 800.0:
            ys.append(y)
            y += UNIT_PITCH
        for y in ys:
            slots.append((x1 - INSET, y, 0.0))
        for y in ys:
            slots.append((x0 + INSET, y, 180.0))
    return slots


FOOT = (-700.0, 340.0, -575.0, 575.0)  # local (lx0, lx1, ly0, ly1) covered by one unit


def footprint_world(fx, fy, yaw):
    corners = [rel(fx, fy, yaw, lx, ly) for lx, ly in
               ((FOOT[0], FOOT[2]), (FOOT[1], FOOT[2]), (FOOT[1], FOOT[3]), (FOOT[0], FOOT[3]))]
    return (min(p[0] for p in corners), max(p[0] for p in corners),
            min(p[1] for p in corners), max(p[1] for p in corners))


def sample_points(fx, fy, yaw):
    """Five ground probes across one unit: facade corners, centre, back corners."""
    return [rel(fx, fy, yaw, lx, ly) for lx, ly in
            ((0.0, -500.0), (0.0, 500.0), (-350.0, 0.0), (-650.0, -500.0), (-650.0, 500.0))]


DOWNTOWN_BLOCKS = ["D-N1", "D-S1", "D-N2", "D-S3", "A-N1", "A-S1"]


def run():
    make_materials()
    # destroy only our own prefix, then build again (idempotent re-run)
    own = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in own:
        ea.destroy_actor(a)
    log("removed %d existing %s* actors" % (len(own), P))
    clear = CC.Clearance(own_prefix=P, log=log)
    b = Batch()
    rng = random.Random(1028)
    try:
        blocks = sorted(OP.district_blocks("oldtown"), key=OP.seed)
    except Exception as e:  # noqa: BLE001
        blocks = []
        log("oldtown blocks unavailable (%s)" % e)
    blocks = blocks + [d for d in DOWNTOWN_BLOCKS if d not in blocks]
    name_i = 0
    for block in blocks:
        if len(PLACES) >= MAX_UNITS:
            break
        try:
            rect = OP.block(block)
        except Exception as e:  # noqa: BLE001
            SKIPPED.append("%s: no block rect (%s)" % (block, e))
            log("skip %s: no block rect (%s)" % (block, e))
            continue
        for (fx, fy, yaw) in edge_slots(rect):
            if len(PLACES) >= MAX_UNITS:
                break
            decoy_name, joint_name = NAMES[name_i % len(NAMES)]
            tag = "%s (%.0f, %.0f) %s" % (block, fx, fy, joint_name)
            fx0, fx1, fy0, fy1 = footprint_world(fx, fy, yaw)
            if any(keepout(qx, qy) for qx, qy in
                   ((fx, fy), (fx0, fy0), (fx0, fy1), (fx1, fy0), (fx1, fy1))):
                SKIPPED.append("%s: River Walk keep-out" % tag)
                log("skip %s: River Walk keep-out" % tag)
                continue
            grounds = [clear.ground(x, y) for x, y in sample_points(fx, fy, yaw)]
            if any(g is None for g in grounds):
                SKIPPED.append("%s: no ground" % tag)
                log("skip %s: no ground" % tag)
                continue
            if max(grounds) - min(grounds) > MAX_SLOPE:
                SKIPPED.append("%s: slope %.0f cm" % (tag, max(grounds) - min(grounds)))
                log("skip %s: slope %.0f cm" % (tag, max(grounds) - min(grounds)))
                continue
            deck = max(grounds) + 2.0
            if not clear.is_clear(fx0, fx1, fy0, fy1, min(grounds) - 60.0, deck + ROOM_TOP, what=tag):
                continue
            build_unit(b, fx, fy, yaw, deck, decoy_name, joint_name, rng)
            clear.claim(fx0, fx1, fy0, fy1, min(grounds) - 60.0, deck + ROOM_TOP)
            name_i += 1
            PLACES.append("%s (as %s) on %s at (%.0f, %.0f) yaw %.0f"
                          % (joint_name, decoy_name, block, fx, fy, yaw))
            log("placed %s on %s at (%.0f, %.0f) yaw %.0f" % (joint_name, block, fx, fy, yaw))
    n = b.flush()
    log("units: %d placed, %d skipped; %d instanced pieces" % (len(PLACES), len(SKIPPED), n))
    for p in PLACES:
        log("  place: %s" % p)
    for s in SKIPPED[:40]:
        log("  skipped: %s" % s)
    if len(SKIPPED) > 40:
        log("  ... and %d more skipped" % (len(SKIPPED) - 40))


def main():
    try:
        run()
    except Exception:  # noqa: BLE001
        LOG.append(traceback.format_exc())
        print(traceback.format_exc())
    finally:
        path = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
        with open(path, "w") as fh:
            fh.write("\n".join(LOG) + "\n")
            fh.write("counts: %s\n" % (COUNT,))


if __name__ == "__main__":
    main()

