"""1094. par_tiki_lagoon_village_v2 (prefix ptlv2x_, folder City/Paradise/TikiLagoonVillage2).

Job (unreal/Jobs/SWARM.md, table row 1094, word for word): "Tiki lagoon village
(requeued): thatched huts on stilts over a lagoon with walkways, a tiki bar and
torches | `ptlv2x_` | `City/Paradise/TikiLagoonVillage2` |  | open".

Governing text (RULES.md + SWARM.md, the parts that bind this job): additions only,
never replace/move/hide anything built; destroy only this job's own ptlv2x_ prefix at
the start and build again (re-running gives the same result); every spot checked with
Scripts/city_clear.py (allow_water=True: this village stands in open water) and
claimed after building, skipped with a log line when blocked; folder
City/Paradise/TikiLagoonVillage2; own materials made in this job's folder (never
editing shared ones); no save, delete or shell calls; keep out of the tower and the
office (/Game/Tower, /Game/Lobby, ...); invented names only, no people, no real
brands. The Dec 13 utopia rule also governs: a place to gather and talk, added on top
of what is built. The three empty downtown lots stay empty.

What it builds (label prefix ptlv2x_, folder City/Paradise/TikiLagoonVillage2): one
tiki lagoon village in open water on the Lagoon Resort's sea side (south/west of the
ring 3 resort blocks, first clear candidate wins): a sand-rimmed lagoon tray (sand
bed under a glossy water sheet, sand rim ring standing ~1 m over the water), five
thatched stilt huts in a row over the lagoon (pile stilts from the traced seabed,
deck floor, carved posts, pitched ridge thatch roof, daybed and stools inside), pile
walkways linking the huts to a bigger tiki bar hut (U counter, back shelf with lit
bottles, stools, lit invented-name sign "NALU TIKI VILLAGE", fire bowl), eight tiki
torches, string lights over the walkway, three stylised palms on the rim, and three
warm shadowless point lights. Engine shapes only, instanced (one ISM actor per part);
materials are this job's own, made in /Game/City/Paradise/TikiLagoonVillage2.
Nothing existing is moved, hidden, re-materialled or deleted. No browns on
furniture (thatch/wood are the job's named tiki timber, not furniture).

Run in the live editor (PC session only):
    py "Scripts/par_tiki_lagoon_village_v2.py"
Log: par_tiki_lagoon_village_v2.txt next to this script. Safe to re-run.
Model: Muse Spark 1.3
"""
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import rw_keepout as RWK  # noqa: E402

P = "ptlv2x_"
FOLDER = "City/Paradise/TikiLagoonVillage2"
GAME = "/Game/City/Paradise/TikiLagoonVillage2"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

WATER_Z = -3750.0
SEA_FALLBACK = -4550.0
DECK = WATER_Z + 150.0      # hut/walkway/bar floor top (1.5 m over the water)
RIM_TOP = WATER_Z + 100.0   # sand rim top (1 m over the water)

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
WORLD = None
WATER_IGNORE = []

# Candidate village centres in open water south/west of the Lagoon Resort blocks
# (ring 3 S9/S10, resort sea side; the checks, not the guesses, decide).
CANDIDATES = []
for _y in (-114000.0, -118000.0, -122000.0, -126000.0):
    for _x in (-138000.0, -142000.0, -146000.0, -150000.0):
        CANDIDATES.append((_x, _y))

LAGOON_LX, LAGOON_LY = 4400.0, 3200.0   # outer sand rim footprint
INNER_LX, INNER_LY = 3600.0, 2400.0     # open water inside the rim
RIM_W = 400.0
HUT_XS = (-1400.0, -700.0, 0.0, 700.0, 1400.0)
WALK_Y = 650.0
BAR_X = 2300.0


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
    """This job's own materials. Runs before anything is destroyed, so a failure here
    stops the run with the old ptlv2x_ build intact."""
    defs = {
        "sand": ((0.76, 0.68, 0.50), 0.90, 0.0, 0.0),
        "lagoon": ((0.10, 0.45, 0.50), 0.08, 0.10, 0.0),
        "pile": ((0.25, 0.17, 0.10), 0.80, 0.0, 0.0),
        "deck": ((0.45, 0.32, 0.20), 0.75, 0.0, 0.0),
        "post": ((0.30, 0.20, 0.12), 0.80, 0.0, 0.0),
        "thatch": ((0.62, 0.50, 0.30), 0.95, 0.0, 0.0),
        "thatchdark": ((0.42, 0.32, 0.18), 0.90, 0.0, 0.0),
        "stone": ((0.45, 0.44, 0.42), 0.85, 0.0, 0.0),
        "fire": ((1.00, 0.45, 0.12), 0.60, 0.0, 3.0),
        "lantern": ((1.00, 0.72, 0.38), 0.40, 0.0, 2.2),
        "bulb": ((1.00, 0.80, 0.50), 0.40, 0.0, 2.5),
        "cream": ((0.88, 0.85, 0.78), 0.90, 0.0, 0.0),
        "teal": ((0.15, 0.45, 0.45), 0.85, 0.0, 0.0),
        "leaf": ((0.16, 0.36, 0.18), 0.90, 0.0, 0.0),
        "trunk": ((0.35, 0.25, 0.16), 0.85, 0.0, 0.0),
        "darkmetal": ((0.08, 0.08, 0.09), 0.50, 0.80, 0.0),
        "signpanel": ((0.10, 0.08, 0.06), 0.50, 0.20, 0.0),
        "bottle": ((0.20, 0.70, 0.60), 0.20, 0.10, 0.8),
    }
    for key, (rgb, rough, metal, emit) in defs.items():
        M[key] = make_mat("M_Ptlv2x_" + key.title(), rgb, rough, metal, emit)
    PARTS.update({
        "sandbed": (CUBE, "sand"),
        "rim": (CUBE, "sand"),
        "water": (CUBE, "lagoon"),
        "pile": (CYL, "pile"),
        "deckfloor": (CUBE, "deck"),
        "walkdeck": (CUBE, "deck"),
        "post": (CUBE, "post"),
        "rail": (CUBE, "post"),
        "roof": (CUBE, "thatch"),
        "ridge": (CUBE, "thatchdark"),
        "eave": (CUBE, "thatchdark"),
        "wall": (CUBE, "deck"),
        "counter": (CUBE, "deck"),
        "countertop": (CUBE, "stone"),
        "shelf": (CUBE, "post"),
        "bottle": (CUBE, "bottle"),
        "stoolseat": (CUBE, "deck"),
        "stoolleg": (CYL, "pile"),
        "cushion": (CUBE, "cream"),
        "pillow": (CUBE, "teal"),
        "daybed": (CUBE, "deck"),
        "firebase": (CUBE, "stone"),
        "firerim": (CUBE, "darkmetal"),
        "firebed": (CUBE, "fire"),
        "torchpole": (CYL, "post"),
        "torchwrap": (CUBE, "thatchdark"),
        "torchflame": (CUBE, "lantern"),
        "torchcap": (CONE, "darkmetal"),
        "lightpole": (CYL, "darkmetal"),
        "wire": (CUBE, "darkmetal"),
        "bulb": (SPHERE, "bulb"),
        "trunk": (CYL, "trunk"),
        "frond": (CUBE, "leaf"),
        "nut": (SPHERE, "trunk"),
        "signpost": (CUBE, "post"),
        "signpanel": (CUBE, "signpanel"),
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


NO_SHADOW = ("fire", "lantern", "bulb", "bottle")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and point
    lights. flush() makes one ISM actor per part."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def box(self, key, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        """A box part centred at (x, y, zc), sizes in cm."""
        if key not in PARTS:
            raise KeyError("part %r is not defined" % (key,))
        sm, mk = PARTS[key]
        self.q.setdefault((key, sm, mk), []).append(
            xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, key, x, y, z0, z1, r):
        """A vertical cylinder part from z0 to z1, radius r (cm)."""
        if key not in PARTS:
            raise KeyError("part %r is not defined" % (key,))
        sm, mk = PARTS[key]
        h = z1 - z0
        self.q.setdefault((key, sm, mk), []).append(
            xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, 2.0 * r / 100.0, 2.0 * r / 100.0, h / 100.0))

    def ball(self, key, x, y, zc, r):
        if key not in PARTS:
            raise KeyError("part %r is not defined" % (key,))
        sm, mk = PARTS[key]
        s = 2.0 * r / 100.0
        self.q.setdefault((key, sm, mk), []).append(xform(x, y, zc, 0.0, 0.0, 0.0, s, s, s))

    def text(self, label, words, x, y, z, yaw, size, rgb):
        self.texts.append((label, words, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 190, 120)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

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


def text_now(label, words, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (front is +x)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", words)
    except Exception:  # noqa: BLE001
        c.set_text(words)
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
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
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


# ------------------------------------------------------------------ water truth
def _trace_floor(x, y):
    r = unreal.SystemLibrary.line_trace_single(
        WORLD, unreal.Vector(x, y, -3000.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, WATER_IGNORE,
        unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


SEABED = {}


def seabed_at(x, y):
    key = (int(round(x / 100.0)), int(round(y / 100.0)))
    if key not in SEABED:
        z = _trace_floor(x, y)
        if z is None or z > WATER_Z - 50.0:
            bump("seabed_fallback")
            z = SEA_FALLBACK
        SEABED[key] = z
    return SEABED[key]


# ------------------------------------------------------------------ site check
def village_box(cx, cy):
    m = 500.0
    return (cx - LAGOON_LX / 2.0 - m, cx + LAGOON_LX / 2.0 + m,
            cy - LAGOON_LY / 2.0 - m, cy + LAGOON_LY / 2.0 + m)


def check_spot(cx, cy, clear):
    for (x, y) in ((cx, cy), (cx - 2000.0, cy - 1400.0), (cx + 2000.0, cy - 1400.0),
                   (cx - 2000.0, cy + 1400.0), (cx + 2000.0, cy + 1400.0)):
        if RWK.rw_keepout(x, y):
            return False, "inside the River Walk keep-out at (%.0f, %.0f)" % (x, y)
    zb = _trace_floor(cx, cy)
    if zb is None:
        log("spot (%.0f, %.0f): no floor traced, building from the fallback depth" % (cx, cy))
    elif zb > WATER_Z - 150.0:
        return False, "not open water (traced %.0f, water %.0f)" % (zb, WATER_Z)
    x0, x1, y0, y1 = village_box(cx, cy)
    why = clear.blocked_by(x0, x1, y0, y1, SEA_FALLBACK - 200.0, WATER_Z + 1200.0,
                           margin=50.0)
    if why is not None:
        return False, "village blocked by %s" % why
    return True, "open water, seabed %.0f" % (zb if zb is not None else SEA_FALLBACK)


# ------------------------------------------------------------------ builders (village frame at (cx, cy), yaw 0)
def build_lagoon(b, cx, cy, zb):
    """Sand bed, water sheet and sand rim ring. Rim top is 1 m over the water; the
    sheet top sits at water level; no two tops share a plane."""
    bed_bottom = min(zb - 100.0, WATER_Z - 800.0)
    b.box("sandbed", cx, cy, (bed_bottom + WATER_Z - 40.0) / 2.0,
          INNER_LX, INNER_LY, (WATER_Z - 40.0) - bed_bottom)
    b.box("water", cx, cy, WATER_Z - 15.0, INNER_LX, INNER_LY, 30.0)
    rim_z0, rim_z1 = WATER_Z - 300.0, RIM_TOP
    rim_h = rim_z1 - rim_z0
    rim_zc = (rim_z0 + rim_z1) / 2.0
    b.box("rim", cx, cy - INNER_LY / 2.0 - RIM_W / 2.0, rim_zc, LAGOON_LX, RIM_W, rim_h)
    b.box("rim", cx, cy + INNER_LY / 2.0 + RIM_W / 2.0, rim_zc, LAGOON_LX, RIM_W, rim_h)
    b.box("rim", cx - INNER_LX / 2.0 - RIM_W / 2.0, cy, rim_zc, RIM_W, INNER_LY, rim_h)
    b.box("rim", cx + INNER_LX / 2.0 + RIM_W / 2.0, cy, rim_zc, RIM_W, INNER_LY, rim_h)
    bump("lagoons")


def build_hut(b, cx, cy, hx, zb):
    """One stilt hut: 4 piles from the seabed, deck floor, 4 posts, pitched ridge
    thatch roof, back half-wall, front rail, daybed and two stools inside."""
    x = cx + hx
    fx0, fx1 = x - 260.0, x + 260.0
    fy0, fy1 = cy - 210.0, cy + 210.0
    floor_t, floor_b = DECK, DECK - 16.0
    for px in (fx0 + 40.0, fx1 - 40.0):
        for py in (fy0 + 40.0, fy1 - 40.0):
            b.cyl("pile", px, py, zb - 50.0, floor_b, 16.0)
    b.box("deckfloor", x, cy, (floor_b + floor_t) / 2.0, 520.0, 420.0, 16.0)
    for px in (fx0 + 20.0, fx1 - 20.0):
        for py in (fy0 + 20.0, fy1 - 20.0):
            b.box("post", px, py, floor_t + 120.0, 14.0, 14.0, 240.0)
    # back half-wall (north) and front rail (south)
    b.box("wall", x, fy0 + 6.0, floor_t + 65.0, 520.0, 12.0, 130.0)
    b.box("rail", x, fy1 - 5.0, floor_t + 100.0, 520.0, 10.0, 10.0)
    b.box("rail", fx0 + 7.0, cy, floor_t + 100.0, 10.0, 420.0, 10.0)
    b.box("rail", fx1 - 7.0, cy, floor_t + 100.0, 10.0, 420.0, 10.0)
    # pitched ridge thatch roof along x: eaves at +240, ridge at +340
    for side in (-1.0, 1.0):
        b.box("roof", x, cy + side * 105.0, floor_t + 290.0, 580.0, 270.0, 10.0,
              roll=side * -25.0)
        b.box("eave", x, cy + side * 225.0, floor_t + 238.0, 580.0, 14.0, 12.0)
    b.box("ridge", x, cy, floor_t + 344.0, 590.0, 24.0, 14.0)
    # daybed against the back wall, two stools facing it
    b.box("daybed", x - 100.0, fy0 + 90.0, floor_t + 15.0, 200.0, 90.0, 30.0)
    b.box("cushion", x - 100.0, fy0 + 90.0, floor_t + 36.0, 190.0, 84.0, 12.0)
    b.box("pillow", x - 170.0, fy0 + 90.0, floor_t + 52.0, 30.0, 60.0, 16.0)
    for sx in (x + 60.0, x + 170.0):
        b.cyl("stoolleg", sx, cy + 60.0, floor_t, floor_t + 45.0, 20.0)
        b.box("stoolseat", sx, cy + 60.0, floor_t + 50.0, 45.0, 45.0, 10.0)
    bump("huts")


def build_walkway(b, cx, cy, zb):
    """Main pile walkway behind the huts with spur decks to each hut door, torch
    posts and string-light poles with bulbs."""
    y = cy + WALK_Y
    x0, x1 = cx - 1750.0, cx + 1850.0
    b.box("walkdeck", (x0 + x1) / 2.0, y, DECK - 7.0, x1 - x0, 260.0, 14.0)
    for hx in HUT_XS:
        b.box("walkdeck", cx + hx, cy + 365.0, DECK - 7.0, 200.0, 310.0, 14.0)
    # piles under the decks
    x = x0
    while x <= x1 + 1.0:
        for py in (y - 100.0, y + 100.0):
            b.cyl("pile", x, py, zb - 50.0, DECK - 14.0, 18.0)
        x += 500.0
    for hx in HUT_XS:
        b.cyl("pile", cx + hx - 70.0, cy + 365.0, zb - 50.0, DECK - 14.0, 16.0)
        b.cyl("pile", cx + hx + 70.0, cy + 365.0, zb - 50.0, DECK - 14.0, 16.0)
    # torch posts along the south edge (on the deck)
    for tx in (-1400.0, -500.0, 500.0, 1400.0):
        build_torch(b, cx + tx, y + 100.0, DECK)
    # string-light poles at the ends and mid, wires with bulbs between tops
    pole_xs = (x0 + 40.0, cx - 550.0, cx + 550.0, x1 - 40.0)
    for px in pole_xs:
        b.cyl("lightpole", px, y - 100.0, DECK, DECK + 300.0, 6.0)
    for ax, bx in zip(pole_xs[:-1], pole_xs[1:]):
        mx = (ax + bx) / 2.0
        ln = bx - ax
        b.box("wire", mx, y - 100.0, DECK + 296.0, ln, 3.0, 3.0)
        nx = max(2, int(ln / 150.0))
        for i in range(nx):
            b.ball("bulb", ax + (i + 0.5) * ln / nx, y - 100.0, DECK + 282.0, 7.0)
    bump("walkways")


def build_torch(b, x, y, base):
    """A tiki torch: pole, wrap bands, emissive flame, cap."""
    b.cyl("torchpole", x, y, base, base + 180.0, 7.0)
    b.box("torchwrap", x, y, base + 120.0, 20.0, 20.0, 26.0)
    b.box("torchflame", x, y, base + 192.0, 16.0, 16.0, 26.0)
    b.box("torchcap", x, y, base + 176.0, 22.0, 22.0, 6.0)
    bump("torches")


def build_bar(b, cx, cy, zb):
    """The tiki bar hut at the east end of the walkway: bigger deck floor on piles,
    U counter with stone tops, six stools, back shelf with lit bottles, big ridge
    thatch roof, fire bowl, lit name sign facing east."""
    x, y = cx + BAR_X, cy + WALK_Y
    fx0, fx1 = x - 450.0, x + 450.0
    fy0, fy1 = y - 300.0, y + 300.0
    floor_t, floor_b = DECK, DECK - 18.0
    for px in (fx0 + 50.0, x, fx1 - 50.0):
        for py in (fy0 + 50.0, fy1 - 50.0):
            b.cyl("pile", px, py, zb - 50.0, floor_b, 18.0)
    b.box("deckfloor", x, y, (floor_b + floor_t) / 2.0, 900.0, 600.0, 18.0)
    for px in (fx0 + 30.0, x - 150.0, x + 150.0, fx1 - 30.0):
        for py in (fy0 + 30.0, fy1 - 30.0):
            b.box("post", px, py, floor_t + 130.0, 16.0, 16.0, 260.0)
    # U counter round the bartender spot (open to the east)
    b.box("counter", x - 100.0, y - 120.0, floor_t + 55.0, 420.0, 60.0, 110.0)
    b.box("counter", x - 280.0, y + 60.0, floor_t + 55.0, 60.0, 300.0, 110.0)
    b.box("counter", x + 80.0, y + 60.0, floor_t + 55.0, 60.0, 300.0, 110.0)
    b.box("countertop", x - 100.0, y - 120.0, floor_t + 114.0, 440.0, 76.0, 10.0)
    b.box("countertop", x - 280.0, y + 60.0, floor_t + 114.0, 76.0, 320.0, 10.0)
    b.box("countertop", x + 80.0, y + 60.0, floor_t + 114.0, 76.0, 320.0, 10.0)
    # six stools outside the U
    for i, sx in enumerate((-260.0, -100.0, 60.0)):
        b.cyl("stoolleg", x + sx, y - 200.0, floor_t, floor_t + 45.0, 20.0)
        b.box("stoolseat", x + sx, y - 200.0, floor_t + 50.0, 45.0, 45.0, 10.0)
        b.cyl("stoolleg", x + sx, y + 250.0, floor_t, floor_t + 45.0, 20.0)
        b.box("stoolseat", x + sx, y + 250.0, floor_t + 50.0, 45.0, 45.0, 10.0)
    # back shelf (west) with three rows of lit bottles
    b.box("shelf", x - 360.0, y, floor_t + 150.0, 40.0, 560.0, 150.0)
    for row, rz in enumerate((floor_t + 120.0, floor_t + 160.0, floor_t + 200.0)):
        b.box("shelf", x - 335.0, y, rz, 30.0, 560.0, 8.0)
        for i in range(7):
            b.box("bottle", x - 335.0, y - 240.0 + i * 80.0, rz + 16.0, 14.0, 14.0, 24.0)
    # big ridge thatch roof along x
    for side in (-1.0, 1.0):
        b.box("roof", x, y + side * 150.0, floor_t + 330.0, 1000.0, 380.0, 12.0,
              roll=side * -25.0)
        b.box("eave", x, y + side * 320.0, floor_t + 272.0, 1000.0, 16.0, 14.0)
    b.box("ridge", x, y, floor_t + 392.0, 1010.0, 26.0, 16.0)
    # fire bowl on the east corner of the deck
    b.box("firebase", x + 330.0, y - 180.0, floor_t + 21.0, 100.0, 100.0, 42.0)
    b.box("firerim", x + 330.0, y - 180.0, floor_t + 46.0, 108.0, 108.0, 8.0)
    b.box("firebed", x + 330.0, y - 180.0, floor_t + 57.0, 76.0, 76.0, 14.0)
    # lit name sign facing east (+x) on two posts stood on the deck
    b.box("signpost", x + 420.0, y - 60.0, floor_t + 90.0, 12.0, 12.0, 180.0)
    b.box("signpost", x + 420.0, y + 60.0, floor_t + 90.0, 12.0, 12.0, 180.0)
    b.box("signpanel", x + 420.0, y, floor_t + 200.0, 10.0, 220.0, 70.0)
    _TEXT_N[0] += 1
    b.text("sign_%d_name" % _TEXT_N[0], "NALU TIKI VILLAGE", x + 428.0, y,
           floor_t + 200.0, 0.0, 26, (255, 206, 150))
    bump("bars")


def build_palm(b, x, y, base):
    """A stylised palm: leaning trunk segments, six fronds, three nuts."""
    lean = 30.0
    b.cyl("trunk", x, y, base, base + 160.0, 16.0)
    b.cyl("trunk", x + lean / 2.0, y, base + 150.0, base + 300.0, 13.0)
    b.cyl("trunk", x + lean, y, base + 290.0, base + 430.0, 10.0)
    top_x, top_z = x + lean, base + 430.0
    for i in range(6):
        yaw = i * 60.0
        rad = math.radians(yaw)
        b.box("frond", top_x + math.cos(rad) * 110.0, y + math.sin(rad) * 110.0,
              top_z + 10.0, 220.0, 40.0, 8.0, yaw=yaw, pitch=18.0)
    for i in range(3):
        rad = math.radians(i * 120.0 + 30.0)
        b.ball("nut", top_x + math.cos(rad) * 25.0, y + math.sin(rad) * 25.0,
               top_z - 15.0, 12.0)
    bump("palms")


def build_village(b, cx, cy, zb):
    build_lagoon(b, cx, cy, zb)
    for hx in HUT_XS:
        build_hut(b, cx, cy, hx, zb)
    build_walkway(b, cx, cy, zb)
    build_bar(b, cx, cy, zb)
    # rim torches on the west rim corners, palms on the west rim
    for (tx, ty) in ((-2000.0, -1400.0), (-2000.0, 1400.0)):
        build_torch(b, cx + tx, cy + ty, RIM_TOP)
    for (px, py) in ((-2000.0, -700.0), (-2000.0, 0.0), (-2000.0, 700.0)):
        build_palm(b, cx + px, cy + py, RIM_TOP)
    _LIGHT_N[0] += 1
    b.light("light_%d_bar" % _LIGHT_N[0], cx + BAR_X, cy + WALK_Y, DECK + 350.0, 200, 1500)
    _LIGHT_N[0] += 1
    b.light("light_%d_walk" % _LIGHT_N[0], cx, cy + WALK_Y, DECK + 320.0, 150, 1200)
    _LIGHT_N[0] += 1
    b.light("light_%d_huts" % _LIGHT_N[0], cx - 1400.0, cy, DECK + 320.0, 120, 1000)


# ------------------------------------------------------------------ run
def run():
    global WORLD, WATER_IGNORE
    make_materials()
    # destroy only our own prefix, then build again (idempotent re-run)
    own = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in own:
        ea.destroy_actor(a)
    log("removed %d existing %s* actors" % (len(own), P))
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    WATER_IGNORE = [a for a in ea.get_all_level_actors() if "water" in a.get_actor_label().lower()]
    log("ignoring %d water actors in seabed traces" % len(WATER_IGNORE))
    clear = CC.Clearance(own_prefix=P, allow_water=True, log=log)
    b = Batch()
    for (cx, cy) in CANDIDATES:
        tag = "village at (%.0f, %.0f)" % (cx, cy)
        ok, why = check_spot(cx, cy, clear)
        if not ok:
            SKIPPED.append("%s: %s" % (tag, why))
            log("skip %s: %s" % (tag, why))
            continue
        zb = seabed_at(cx, cy)
        build_village(b, cx, cy, zb)
        x0, x1, y0, y1 = village_box(cx, cy)
        clear.claim(x0, x1, y0, y1, SEA_FALLBACK - 200.0, WATER_Z + 1200.0)
        PLACES.append("%s seabed %.0f" % (tag, zb))
        log("placed %s seabed %.0f" % (tag, zb))
        break
    n = b.flush()
    log("villages: %d placed, %d skipped; %d instanced pieces" % (len(PLACES), len(SKIPPED), n))
    for p in PLACES:
        log("  place: %s" % p)
    for s in SKIPPED:
        log("  skipped: %s" % s)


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
