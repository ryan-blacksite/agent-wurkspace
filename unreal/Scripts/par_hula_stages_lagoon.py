"""par_hula_stages_lagoon (SWARM.md job 981, label prefix phslx_, folder City/Paradise/HulaStagesLagoon).

Ryan's request, word for word (SWARM.md job table row 981):
"Lagoon hula stages: open-air stages by a lagoon with torches and tiered lawn seating".

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"

Governing rules: this row has no section of its own, so it follows the paradise add-only rules in
SWARM.md ("Passes on 825-917 and paradise layer 11 (918-958, Dec 14)"): own prefix and folder,
city_clear.Clearance before every piece, stand on clear.ground(x, y), skip and log where that finds
nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower,
clear of every earlier job's pieces and every boat lane. Every RULES.md rule holds (additions only,
destroy only my own prefix, no save, no shell, assets that exist). No final pass.

What it builds and where (found at run time, nothing guessed in advance): up to two lagoon hula
gardens, each on a clear, level block interior of the Lagoon Resort (ring 3, columns E-K x rows
S9-S10, district_plan.theme_blocks("resort"), job 198's district); if the resort has no room left
the Lakeside, Garden District and Wellness Quarter blocks are tried in turn, and a garden that
fits nowhere is logged and skipped. Each candidate spot keeps its whole footprint at least
EDGE_KEEP inside the block line,
stands on dry traced ground (no water, pool, lagoon, roof or canopy surface under any sample,
spread at most 250 cm), stays out of the River Walk keep-out and passes Clearance.is_clear over
the full claimed box before anything is built there.

Each garden is 52 x 40 m on a stone plinth whose top follows the ground (terrace top 12 cm over
the highest traced ground), with:
  - a lagoon water feature: an elliptical open water sheet over a pale sand bed, ringed by a
    stone basin wall and a segmented pale coping, with a sand beach apron, boulders, a steel
    swim ladder and torches round the coping;
  - an open-air hula stage facing the lawn: a stone stage with a dark floor, a lit nosing strip,
    front steps with handrails, four steel columns, a slatted flat canopy with a dark fascia and
    a warm under-canopy strip, a lit invented-name sign on the fascia, speaker stacks, a drum
    riser with drums, footlights, carved tiki posts and torches at the back corners;
  - tiered lawn seating: three grass tiers rising away from the stage, stone risers and kerbs,
    a paved central aisle with steps between tiers, stone benches, picnic blankets with cushions;
  - an entrance gateway on the top tier: stone posts, a lintel with the garden's lit invented
    name on both faces, torch finials and flower urns;
  - a beach bar at the side of the court: a fluted counter with a pale top and a lit
    under-counter strip, real kit stools, a back bar with lit bottle shelves, a cream canopy on
    posts, hanging lanterns and a lit invented-name sign;
  - a fire lounge: a round stone fire bowl with a flame cluster, four cushioned benches, two
    carved tiki statues and torches;
  - planting and light: palms (the real SM_ext_palm when it loads, a built palm otherwise) with
    uplights, planter shrubs (the real SM_ext_shrub), hibiscus flower beds, path lamps and
    festoon strings over the lawn. Point lights cast no shadows and are capped; the rest of the
    night glow is emissive.
Repeated parts are instanced (one ISM actor per part and material, the tower_city_bay.py Batch
pattern). Existing materials and engine shapes only, no new assets.

Safety: the only actors ever destroyed are phslx_* from a previous run of this script (destroyed
after every material has loaded, so a missing asset leaves the old build intact). Nothing
existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only, after the ring 3 districts it sits between):
    py "Scripts/par_hula_stages_lagoon.py"
Log: par_hula_stages_lagoon.txt next to this script. Safe to re-run (destroys only phslx_* first).
Units are centimetres, z is up.
Model: SubQ Savant 1.4 Free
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402
import rw_keepout as RWK  # noqa: E402

P = "phslx_"
FOLDER = "City/Paradise/HulaStagesLagoon"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
CONE = "/Engine/BasicShapes/Cone"
SPHERE = "/Engine/BasicShapes/Sphere"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"
PB = "/Game/Bay/ParkDetail/"

# Existing materials only, first choice first. A key with no loadable path stops the run before
# anything is destroyed (RULES checklist item 8). Every path was checked under unreal/Content/
# on this branch.
MATS = {
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_dark": [SF + "MI_SF_BlackStone", LX + "M_Lifex_Black"],
    "black_marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble", SF + "MI_SF_BlackStone"],
    "pavers": [LX + "M_Lifex_PaverField", PL + "M_PLZ_Concrete"],
    "pavers_inlay": [LX + "M_Lifex_PaverInlay", LX + "M_Lifex_PaverField"],
    "lawn": ["/Game/Bay/MI_Bay_Lawn", PB + "MI_ParkX_Grass"],
    "sand": ["/Game/Bay/M_Bay_Sand", SF + "MI_SF_StoneLight"],
    "water": [PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", SF + "MI_SF_BlackMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "warm_glow": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "cool_glow": [SG + "M_SGN_GlowCool", SG + "M_SGN_GlowWhite"],
    "glow_strip": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
    "shelf_glow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "flame": ["/Game/Materials/CEO/M_CEO_Flame", SG + "M_SGN_GlowWarm"],
    "awning": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "cushion": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "box_leaf": [PB + "MI_ParkX_Leaf_shrub_a", LX + "M_Lifex_LeafA"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "frond": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "bottle": [SF + "MI_SF_Bottle", LX + "M_Lifex_Black"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Stone"],
}

# Real kit meshes (each loaded before anything is destroyed, like the materials). A missing mesh
# is logged once at load and its builder falls back to a built piece. Paths verified on this branch.
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",                  # pivot at the base, ~9.5 m at scale 1
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",                # ~1 m strap-leaf shrub, pivot at the soil
    "stool": "/Game/FurnitureHQ/bsl_floor9/SM_f9_stool_back",    # faces +x at yaw 0, pivot at the floor
    "planter": "/Game/City/StreetLife/SM_Lifex_RoundPlanter",    # foot z 0, rim top z 50, r 61 at scale 1
}

NO_SHADOW = ("bulb", "warm", "glow", "strip", "sign", "wire", "flame", "water", "glass", "lens",
             "candle", "ember")

# ------------------------------------------------------------------ site numbers
PX, PY = 2600.0, 2000.0     # footprint half extents (52 x 40 m)
RIM = 150.0                # clearance rim past the footprint, each side
TERRACE_OVER = 12.0        # terrace top over the highest traced ground
PLINTH_BELOW = 100.0       # plinth starts this far under the lowest ground
MAX_RANGE = 250.0          # allowed ground spread under one site
CLAIM_H = 900.0            # claimed height over the terrace (canopy top is ~530)
GRID = 850.0               # candidate lattice pitch inside a block

# ------------------------------------------------------------------ garden layout (local frame:
# lx forward, from the entrance toward the stage and the lagoon; ly left; z up from the terrace)
LAG_CX, LAG_CY = 1500.0, 0.0    # lagoon centre
LAG_RX, LAG_RY = 800.0, 1200.0  # lagoon water semi-axes (16 x 24 m)
WATER_TOP = 46.0               # lagoon water surface over the terrace
SAND_TOP = 14.0                # lagoon bed
ST_X0, ST_X1 = -550.0, 50.0    # stage footprint
ST_W = 650.0                  # stage half width (13 m wide)
DECK = 80.0                   # stage deck top
ROOF_Z = 520.0                # canopy underside
TIER_EDGES = (-1150.0, -1580.0, -2010.0, -2600.0)   # tier boundaries, east to west
TIER_RISE = 26.0
AISLE = 170.0                 # aisle half width

STAGE_NAME = "WAI LANI"
GATE_NAME = "WAI LANI HULA"
BAR_NAME = "LEI LANI BAR"

L = []
COUNT = {}
M = {}
REAL = {}
PALM_H = [950.0]
_USED_LABELS = set()
_FLAGGED = set()
LIT = [0]
LIGHT_CAP = 4
CLEAR = None
WORLD = None

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run
    before anything is destroyed (RULES checklist item 8)."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log("material %s: first choice missing, using %s" % (key, path))
                break
        else:
            raise RuntimeError("no existing material for '%s' (tried %s)" % (key, ", ".join(paths)))
    for key, path in MESH_PATHS.items():
        sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
        if sm is None:
            log("  note: real mesh %s missing (%s): built piece used instead" % (key, path))
            continue
        REAL[key] = sm
        if key == "palm":
            try:
                bb = sm.get_bounding_box()
                PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
            except Exception as ex:  # noqa: BLE001
                log("  note: palm bounds not read (%s); assuming %.0f cm" % (ex, PALM_H[0]))
    log("materials: %d existing assets loaded, none created; real meshes %d/%d; palm %.0f cm at scale 1"
        % (len(M), len(REAL), len(MESH_PATHS), PALM_H[0]))


# ---------------------------------------------------------------- transforms and instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def beam_t(p, q, w, h=None):
    """Transform for a box whose local +x runs p -> q, section w (y) x h (z)."""
    h = w if h is None else h
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1e-3:
        return None
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return xform((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0, (p[2] + q[2]) / 2.0,
                 yaw=yaw, pitch=pitch, sx=ln / 100.0, sy=w / 100.0, sz=h / 100.0)


def uniq(label):
    n, k = label, 2
    while n in _USED_LABELS:
        n = "%s_%d" % (label, k)
        k += 1
    _USED_LABELS.add(n)
    return n


class Batch:
    """Queues instances by part key (one mesh + one material per key) and flushes to ISM actors."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def put(self, key, mesh, mat, t, shadow=True):
        if t is None:
            return
        e = self.q.setdefault((key, mesh, mat), [[], True])
        if not shadow:
            e[1] = False
        e[0].append(t)

    def box(self, key, mat, x0, x1, y0, y1, z0, z1, yaw=0.0, shadow=True):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05:
            return
        self.put(key, CUBE, mat,
                 xform((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, yaw,
                       (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0), shadow)

    def obox(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if min(sx, sy, sz) < 0.05:
            return
        self.put(key, CUBE, mat, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0,
                                      pitch=pitch, roll=roll), shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        if r < 0.3 or abs(z1 - z0) < 0.3:
            return
        self.put(key, CYL, mat,
                 xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, abs(z1 - z0) / 100.0), shadow)

    def disc(self, key, mat, x, y, z0, z1, rx, ry, shadow=True):
        if rx < 0.3 or ry < 0.3 or abs(z1 - z0) < 0.05:
            return
        self.put(key, CYL, mat,
                 xform(x, y, (z0 + z1) / 2.0, 0.0, rx / 50.0, ry / 50.0, abs(z1 - z0) / 100.0), shadow)

    def cone(self, key, mat, x, y, z0, z1, r, shadow=True):
        if r < 0.3 or abs(z1 - z0) < 0.3:
            return
        self.put(key, CONE, mat,
                 xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, abs(z1 - z0) / 100.0), shadow)

    def ell(self, key, mat, x, y, z, rx, ry, rz, shadow=True):
        if min(rx, ry, rz) < 0.3:
            return
        self.put(key, SPHERE, mat, xform(x, y, z, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def beam(self, key, mat, p, q, w, h=None, shadow=True):
        self.put(key, CUBE, mat, beam_t(p, q, w, h), shadow)

    def mesh(self, key, path, mat, x, y, z, yaw=0.0, s=1.0, sy=None, sz=None, shadow=True):
        self.put(key, path, mat, xform(x, y, z, yaw, s, sy, sz), shadow)

    def text(self, label, txt, x, y, z, yaw, size):
        self.texts.append((label, txt, x, y, z, yaw, size))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def count(self):
        return sum(len(e[0]) for e in self.q.values())

    def flush(self):
        so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        n = 0
        for (key, mesh, mk), (ts, shadow) in sorted(self.q.items(),
                                                   key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            sm = unreal.load_asset(mesh)
            if sm is None:
                log("mesh %s did not load: %s skipped" % (mesh, key))
                continue
            a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
            a.set_actor_label(P + uniq("%s_%s_%s" % (key, mk or "kit", mesh.rsplit("/", 1)[-1])))
            a.set_folder_path(FOLDER)
            root = so.k2_gather_subobject_data_for_instance(a)[0]
            res = so.add_new_subobject(unreal.AddNewSubobjectParams(
                parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                blueprint_context=None))
            handle = res[0] if isinstance(res, tuple) else res
            comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
                so.k2_find_subobject_data_from_handle(handle))
            comp.set_static_mesh(sm)
            if mk is not None:
                comp.set_material(0, M[mk])
                if any(w in mk for w in NO_SHADOW):
                    shadow = False
            comp.set_editor_property("cast_shadow", bool(shadow))
            a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
            for m_ in comp.get_materials():
                if m_ is None:
                    continue
                base = m_.get_base_material()
                if base is not None and base.get_path_name() not in _FLAGGED:
                    _FLAGGED.add(base.get_path_name())
                    try:
                        mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                    except Exception as ex:  # noqa: BLE001
                        log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), ex))
            comp.set_mobility(unreal.ComponentMobility.STATIC)
            comp.add_instances(list(ts), False, True)
            n += len(ts)
        bump("instances", n)
        log("  flushed %d instances in %d actors" % (n, len(self.q)))
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, txt, x, y, z, yaw, size):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                 unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", txt)
    except Exception:  # noqa: BLE001
        c.set_text(txt)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=255, g=240, b=210, a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as ex:  # noqa: BLE001
        log("  text alignment not set for %s: %s" % (label, ex))
    try:
        if eal.does_asset_exist(TEXT_MAT):
            c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as ex:  # noqa: BLE001
        log("  text material not set for %s: %s" % (label, ex))
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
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
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def rect_bounds(cx, cy, hx, hy, yaw):
    r = math.radians(yaw)
    ax = abs(math.cos(r)) * hx + abs(math.sin(r)) * hy
    ay = abs(math.sin(r)) * hx + abs(math.cos(r)) * hy
    return cx - ax, cx + ax, cy - ay, cy + ay


class Frame:
    """A local frame: lx forward, ly left, z up from z0."""

    def __init__(self, b, ox, oy, yaw, z0=0.0):
        self.b, self.ox, self.oy, self.yaw, self.z0 = b, ox, oy, yaw, z0

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, key, mat, lx0, lx1, ly0, ly1, z0, z1, shadow=True):
        lx0, lx1 = sorted((lx0, lx1))
        ly0, ly1 = sorted((ly0, ly1))
        z0, z1 = sorted((z0, z1))
        if lx1 - lx0 < 0.05 or ly1 - ly0 < 0.05 or z1 - z0 < 0.05:
            return
        x, y = self.world((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        self.b.obox(key, mat, x, y, self.z0 + (z0 + z1) / 2.0, lx1 - lx0, ly1 - ly0, z1 - z0,
                    yaw=self.yaw, shadow=shadow)

    def boxc(self, key, mat, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.obox(key, mat, x, y, self.z0 + zc, sx, sy, sz, yaw=self.yaw + yaw,
                    pitch=pitch, roll=roll, shadow=shadow)

    def cyl(self, key, mat, lx, ly, z0, z1, r, shadow=True):
        x, y = self.world(lx, ly)
        self.b.cyl(key, mat, x, y, self.z0 + z0, self.z0 + z1, r, shadow)

    def disc(self, key, mat, lx, ly, z0, z1, rx, ry, shadow=True):
        x, y = self.world(lx, ly)
        self.b.disc(key, mat, x, y, self.z0 + z0, self.z0 + z1, rx, ry, shadow)

    def cone(self, key, mat, lx, ly, z0, z1, r, shadow=True):
        x, y = self.world(lx, ly)
        self.b.cone(key, mat, x, y, self.z0 + z0, self.z0 + z1, r, shadow)

    def ell(self, key, mat, lx, ly, zc, rx, ry, rz, shadow=True):
        x, y = self.world(lx, ly)
        self.b.ell(key, mat, x, y, self.z0 + zc, rx, ry, rz, shadow)

    def beam(self, key, mat, p, q, w, h=None, shadow=True):
        """A straight beam between two local points (lx, ly, z)."""
        w0 = self.world(p[0], p[1])
        w1 = self.world(q[0], q[1])
        self.b.beam(key, mat, (w0[0], w0[1], self.z0 + p[2]), (w1[0], w1[1], self.z0 + q[2]),
                    w, h, shadow)

    def mesh(self, key, path, mat, lx, ly, z, yaw=0.0, s=1.0, sy=None, sz=None, shadow=True):
        x, y = self.world(lx, ly)
        self.b.mesh(key, path, mat, x, y, self.z0 + z, self.yaw + yaw, s, sy, sz, shadow)

    def text(self, label, txt, lx, ly, z, size, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, txt, x, y, self.z0 + z, self.yaw + yaw, size)

    def light(self, label, lx, ly, z, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.z0 + z, intensity, radius, rgb)

    def sub(self, lx, ly, dyaw=0.0, dz=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + dyaw, self.z0 + dz)


# ---------------------------------------------------------------- siting
def trace_label(x, y, z_top=60000.0):
    """Actor label of the first non-HLOD hit below (x, y), or '' - used to reject water and roofs."""
    ignore = []
    for _ in range(6):
        r = unreal.SystemLibrary.line_trace_single(
            WORLD, unreal.Vector(x, y, z_top), unreal.Vector(x, y, -20000.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
            unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return ""
        t = h.to_tuple()
        if not t[0]:
            return ""
        a = t[9] if len(t) > 9 else None
        if a is None:
            return ""
        if a.get_class().get_name().startswith("WorldPartitionHLOD") or "HLOD" in a.get_actor_label():
            ignore.append(a)
            continue
        return a.get_actor_label() or ""
    return ""


BAD_GROUND = ("water", "pool", "lagoon", "roof", "canopy", "awning")


def sample_half(yaw):
    """Footprint half extents (with the clearance rim) for a site turned yaw degrees."""
    if yaw in (90.0, 270.0):
        return (PY + RIM, PX + RIM)
    return (PX + RIM, PY + RIM)


def sample_ok(cx, cy, yaw, half_x, half_y, nx, ny, max_range, check_labels):
    """(mn, mx) over an nx x ny grid across the rotated rect, or None. Water and roof surfaces
    under any sample point reject the spot when check_labels is on."""
    zs = []
    for i in range(nx):
        for j in range(ny):
            lx = -half_x + 2.0 * half_x * i / max(1, nx - 1)
            ly = -half_y + 2.0 * half_y * j / max(1, ny - 1)
            x, y = rel(cx, cy, yaw, lx, ly)
            if RWK.rw_keepout(x, y):
                return None
            z = CLEAR.ground(x, y)
            if z is None:
                return None
            if check_labels:
                lab = trace_label(x, y).lower()
                if any(w in lab for w in BAD_GROUND):
                    return None
            zs.append(z)
    if max(zs) - min(zs) > max_range:
        return None
    return (min(zs), max(zs))


def gen_candidates(blocks, centre):
    """Candidate centres inside each block, centre-out, keeping the whole footprint inside EDGE_KEEP."""
    order = sorted(blocks, key=lambda b: math.hypot(
        (OP.block(b)[0] + OP.block(b)[1]) / 2.0 - centre[0],
        (OP.block(b)[2] + OP.block(b)[3]) / 2.0 - centre[1]))
    cands = []
    for rank, block in enumerate(order):
        x0, x1, y0, y1 = OP.block(block)
        bcx, bcy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        yaw0 = float((rank * 90) % 360)
        for yi, yaw in enumerate((yaw0, (yaw0 + 90.0) % 360.0, (yaw0 + 180.0) % 360.0,
                                  (yaw0 + 270.0) % 360.0)):
            hx, hy = sample_half(yaw)
            lo_x, hi_x = x0 + OP.EDGE_KEEP + hx, x1 - OP.EDGE_KEEP - hx
            lo_y, hi_y = y0 + OP.EDGE_KEEP + hy, y1 - OP.EDGE_KEEP - hy
            if hi_x < lo_x or hi_y < lo_y:
                continue
            pts = []
            cx = lo_x
            while cx <= hi_x + 1.0:
                cy = lo_y
                while cy <= hi_y + 1.0:
                    pts.append((min(cx, hi_x), min(cy, hi_y)))
                    cy += GRID
                cx += GRID
            pts.append((bcx, bcy))
            for (cx, cy) in pts:
                if RWK.rw_keepout(cx, cy):
                    continue
                d = math.hypot(cx - bcx, cy - bcy)
                cands.append((rank, d, yi, cx, cy, yaw, block))
    cands.sort(key=lambda c: (c[0], c[1], c[2]))
    return cands


# ---------------------------------------------------------------- small shared builders
def ellipse_ring(f, key, mat, cx, cy, rx, ry, z0, z1, width, n=64):
    """A ring of tangent boxes round an ellipse (coping, basin walls). Adjacent segments overlap
    slightly at the joints, so odd segments are 0.2 cm taller: no two top faces share a plane."""
    for k in range(n):
        a0 = 360.0 * k / n
        a1 = 360.0 * (k + 1) / n
        p0 = (cx + rx * math.cos(math.radians(a0)), cy + ry * math.sin(math.radians(a0)))
        p1 = (cx + rx * math.cos(math.radians(a1)), cy + ry * math.sin(math.radians(a1)))
        zz1 = z1 + (0.2 if k % 2 else 0.0)
        f.beam(key, mat, (p0[0], p0[1], (z0 + zz1) / 2.0), (p1[0], p1[1], (z0 + zz1) / 2.0),
               width, zz1 - z0)


def palm(f, rng, lx, ly, z0, h, uplight=True):
    """A palm with an uplight: the real SM_ext_palm scaled to h when it loads, else a ringed trunk
    with drooping fronds. The rng draws are the same either way."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    n = 11
    fronds = []
    for k in range(n):
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(290.0, 380.0)
        p = rng.uniform(-4.0, 26.0) if k % 3 == 0 else -rng.uniform(4.0, 26.0)
        p2 = p - rng.uniform(22.0, 38.0)
        rl = rng.uniform(-12.0, 12.0)
        fronds.append((a, ln, p, p2, rl))
    if "palm" in REAL:
        f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, z0, yaw=la, s=h / PALM_H[0])
    else:
        segs = 7
        sh = (h - 60.0) / segs
        x, y = lx, ly
        for k in range(segs):
            r = 20.0 - k * 1.3
            dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
            f.cyl("palm_trunk", "palm_bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0,
                  z0 + (k + 1) * sh, r)
            f.cyl("palm_ring", "palm_bark", x + dx, y + dy, z0 + (k + 1) * sh - 6.0,
                  z0 + (k + 1) * sh - 2.0, r + 2.5)
            x, y = x + dx, y + dy
        top = z0 + h - 60.0
        f.ell("palm_head", "palm_bark", x, y, top + 20.0, 32.0, 32.0, 52.0)
        for a, ln, p, p2, rl in fronds:
            l1 = l2 = ln * 0.52
            cx, cy = rel(x, y, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
            f.boxc("palm_frond", "frond", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0,
                   l1, 34.0, 2.5, yaw=a, pitch=p, roll=rl)
            ex = math.cos(math.radians(p)) * l1
            ez = top + 40.0 + math.sin(math.radians(p)) * l1
            cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
            f.boxc("palm_frond", "frond", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0,
                   l2, 22.0, 2.5, yaw=a, pitch=p2, roll=rl)
    if uplight:
        f.cyl("palm_uplight", "bulb_warm", lx, ly, z0 + 2.0, z0 + 7.0, 16.0)
        f.ell("palm_uplight_glow", "warm_glow", lx, ly, z0 + 14.0, 22.0, 22.0, 9.0)
    bump("palms")


def shrub(f, rng, lx, ly, z0, s=0.55):
    if "shrub" in REAL:
        f.mesh("shrub", MESH_PATHS["shrub"], None, lx, ly, z0,
               yaw=float(int(lx * 3 + ly * 7) % 360), s=s)
    else:
        f.ell("shrub", "box_leaf", lx, ly, z0 + 26.0 * s, 26.0 * s, 24.0 * s, 26.0 * s)
    bump("shrubs")


def planter(f, rng, lx, ly, size=170.0, z0=0.0):
    """A round stone planter with soil and a shrub (the real kit planter when it loads)."""
    if "planter" in REAL:
        s = size / 122.0
        f.mesh("planter", MESH_PATHS["planter"], "planter", lx, ly, z0, s=s)
        rim = z0 + 50.0 * s
        f.cyl("planter_soil", "soil", lx, ly, rim - 5.0, rim - 4.0, 61.0 * s - 8.0)
    else:
        rim = z0 + 55.0
        f.cyl("planter", "planter", lx, ly, z0 - 2.0, rim, size / 2.0)
        f.cyl("planter_soil", "soil", lx, ly, rim - 3.0, rim, size / 2.0 - 12.0)
    shrub(f, rng, lx, ly, rim - 1.0, s=0.5)
    bump("planters")


def flower_bed(f, rng, lx, ly, length, width):
    """A low stone bed with clipped shrubs and hibiscus flowers (length along lx)."""
    h, t = 34.0, 14.0
    x0, x1, y0, y1 = lx - length / 2.0, lx + length / 2.0, ly - width / 2.0, ly + width / 2.0
    for i, (a0, a1, b0, b1) in enumerate(((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1),
                                          (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t))):
        f.box("bed_wall", "stone", a0, a1, b0, b1, -2.0, h)
        # the long caps are 0.5 cm taller, so the corners never share a top plane
        f.box("bed_cap", "stone_white", a0 - 2.0, a1 + 2.0, b0 - 2.0, b1 + 2.0, h, h + (4.0 if i < 2 else 3.5))
    f.box("bed_soil", "soil", x0 + t, x1 - t, y0 + t, y1 - t, h - 6.0, h)
    n = max(2, int(length / 55.0))
    for i in range(n):
        x = x0 + 40.0 + (length - 80.0) * i / max(1, n - 1)
        shrub(f, rng, x, ly + rng.uniform(-4.0, 4.0), h, s=0.42)
        if i % 2 == 0:
            f.ell("bed_flower", "flower_red", x + 10.0, ly - width * 0.20, h + 18.0, 9.0, 8.0, 6.0)
            f.ell("bed_flower_heart", "flower_gold", x + 10.0, ly - width * 0.20, h + 22.0,
                  3.0, 3.0, 3.0)
    bump("flower beds")


def torch(f, lx, ly, h=215.0, light=False):
    """A tiki torch: dark base, cream shaft with brass bands, brass cup, flame and glow."""
    f.cyl("torch_base", "dark_metal", lx, ly, -2.0, 5.0, 12.0)
    segs = 5
    lo, hi = 5.0, h - 60.0
    for k in range(segs):
        z0 = lo + (hi - lo) * k / segs
        z1 = lo + (hi - lo) * (k + 1) / segs
        f.cyl("torch_shaft", "awning", lx, ly, z0, z1 - 2.0, 2.6)
        f.cyl("torch_band", "brass", lx, ly, z1 - 2.0, z1, 3.2)
    top = h - 60.0
    f.cyl("torch_cup", "brass", lx, ly, top, top + 12.0, 5.0)
    f.cone("torch_flame", "flame", lx, ly, top + 12.0, top + 50.0, 4.0)
    f.ell("torch_ember", "bulb_amber", lx, ly, top + 26.0, 2.5, 2.5, 8.0)
    if light and LIT[0] < LIGHT_CAP:
        LIT[0] += 1
        f.light("torch_light", lx, ly, top + 34.0, 170.0, 520.0, (255, 172, 96))
    bump("tiki torches")


def path_lamp(f, lx, ly, z0=0.0, light=False):
    """A slim path light: dark pole, a brass head with a glowing underside."""
    h = 380.0
    f.cyl("lamp_base", "dark_metal", lx, ly, z0 - 2.0, z0 + 12.0, 15.0)
    f.cyl("lamp_pole", "dark_metal", lx, ly, z0 + 10.0, z0 + h - 40.0, 4.5)
    f.box("lamp_head", "brass", lx - 12.0, lx + 12.0, ly - 12.0, ly + 12.0, z0 + h - 44.0, z0 + h - 30.0)
    f.box("lamp_glow", "warm_glow", lx - 10.0, lx + 10.0, ly - 10.0, ly + 10.0, z0 + h - 46.0, z0 + h - 44.0)
    if light and LIT[0] < LIGHT_CAP:
        LIT[0] += 1
        f.light("path_light", lx, ly, z0 + h - 60.0, 220.0, 620.0, (255, 210, 160))
    bump("path lamps")


def festoon(f, p0, p1, sag=55.0):
    """One sagging festoon wire between two local points (lx, ly, z): wire segments and bulbs."""
    w0 = f.world(p0[0], p0[1])
    w1 = f.world(p1[0], p1[1])
    z0, z1 = f.z0 + p0[2], f.z0 + p1[2]
    span = math.hypot(w1[0] - w0[0], w1[1] - w0[1])
    sag = min(sag, span * 0.08)
    n = max(4, int(math.ceil(span / 240.0)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((w0[0] + (w1[0] - w0[0]) * t, w0[1] + (w1[1] - w0[1]) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        ln = math.hypot(hl, dz)
        # a box whose local +x runs along the wire segment: yaw then pitch (positive pitch raises +x)
        f.b.obox("festoon_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                 ln, 1.0, 1.0, math.degrees(math.atan2(dy, dx)), math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("festoon_holder", "black", p[0], p[1], p[2] - 2.75, p[2], 1.5)
        f.b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 8.0,
                4.0, 4.0, 5.5)
    bump("festoon spans")


def flames(f, lx, ly, z0, r=40.0, n=5, h=70.0):
    """A cluster of flame cones rising from an ember bed, with a warm glow."""
    f.cyl("ember_bed", "bulb_amber", lx, ly, z0 - 1.0, z0 + 2.0, r * 0.85)
    for k in range(n):
        a = k * 360.0 / n
        dx, dy = rel(0.0, 0.0, a, r * 0.55, 0.0)
        hh = h * (0.7 + 0.3 * ((k * 37) % 10) / 10.0)
        f.cone("flame", "flame", lx + dx, ly + dy, z0, z0 + hh, r * 0.3)
        f.ell("ember", "bulb_amber", lx + dx, ly + dy, z0 + hh * 0.35, r * 0.13, r * 0.13, hh * 0.3)
    f.ell("fire_glow", "warm_glow", lx, ly, z0 + 16.0, r * 0.55, r * 0.55, 24.0)
    bump("flame clusters")


def bench(f, lx, ly, z0, length=200.0):
    """A low backless stone bench facing +x (its long side along ly)."""
    f.box("bench_base", "stone", lx - 18.0, lx + 18.0, ly - length / 2.0, ly + length / 2.0,
          z0 - 2.0, z0 + 28.0)
    f.box("bench_top", "stone_white", lx - 22.0, lx + 22.0, ly - length / 2.0 - 4.0,
          ly + length / 2.0 + 4.0, z0 + 27.0, z0 + 36.0)
    bump("benches")


def tier_top(x):
    """Top of the tier (or the forecourt) at local x."""
    if x <= TIER_EDGES[2]:
        return TIER_RISE * 3.0
    if x <= TIER_EDGES[1]:
        return TIER_RISE * 2.0
    if x <= TIER_EDGES[0]:
        return TIER_RISE
    return 0.0


# ---------------------------------------------------------------- the garden pieces
def platform(b, f, mn):
    """The plinth under the whole footprint (top 8 cm under the terrace), the terrace paving and
    the pale perimeter border. The frame stands at terrace top."""
    f.box("plinth", "stone", -PX + 8.0, PX - 8.0, -PY + 8.0, PY - 8.0,
          mn - PLINTH_BELOW - f.z0, -37.0)
    f.box("plinth_cap", "stone_white", -PX, PX, -PY, PY, -38.0, -8.0)
    f.box("terrace", "pavers", -PX, PX, -PY, PY, -9.0, 0.0)
    bw = 60.0
    f.box("terrace_border", "stone_white", -PX, PX, PY - bw, PY, 0.0, 4.0)
    f.box("terrace_border", "stone_white", -PX, PX, -PY, -PY + bw, 0.0, 4.0)
    f.box("terrace_border", "stone_white", PX - bw, PX, -PY + bw, PY - bw, 0.0, 4.0)
    f.box("terrace_border", "stone_white", -PX, -PX + bw, -PY + bw, PY - bw, 0.0, 4.0)
    bump("gardens")


def lagoon(b, f, rng):
    """The lagoon water feature: sand bed, water sheet, basin wall and segmented coping, a sand
    beach apron, boulders, a swim ladder and torches round the coping."""
    cx, cy = LAG_CX, LAG_CY
    rx, ry = LAG_RX, LAG_RY
    f.disc("lagoon_sand", "sand", cx, cy, -2.0, SAND_TOP, rx - 5.0, ry - 5.0)
    f.disc("lagoon_water", "water", cx, cy, WATER_TOP - 2.0, WATER_TOP, rx - 5.0, ry - 5.0)
    ellipse_ring(f, "lagoon_wall", "stone", cx, cy, rx + 20.0, ry + 20.0, -2.0, 51.0, 60.0, n=72)
    ellipse_ring(f, "lagoon_coping", "stone_white", cx, cy, rx + 25.0, ry + 25.0, 50.0, 62.0, 80.0,
                 n=72)
    # sand beach apron west of the coping, rising toward the water
    for x0, top in ((240.0, 2.0), (300.0, 4.0), (360.0, 6.0)):
        f.box("beach_sand", "sand", x0, 640.0, -520.0, 520.0, -2.0, top)
    f.box("beach_edge", "stone", 240.0, 260.0, -520.0, 520.0, -2.0, 8.0)
    # boulders round the rim (parametric ellipse points, never rotated rectangle corners)
    for a in (20.0, 60.0, 120.0, 250.0, 300.0, 340.0):
        bx = cx + (rx + 110.0) * math.cos(math.radians(a))
        by = cy + (ry + 110.0) * math.sin(math.radians(a))
        f.ell("lagoon_rock", "stone", bx, by, 12.0, rng.uniform(40.0, 70.0),
              rng.uniform(34.0, 55.0), rng.uniform(18.0, 28.0))
    # swim ladder on the west coping, rails down into the water
    for s in (-1.0, 1.0):
        f.beam("ladder_post", "steel", (650.0, s * 36.0, 62.0), (650.0, s * 36.0, 108.0), 6.0)
        f.beam("ladder_rail", "steel", (680.0, s * 36.0, 108.0), (760.0, s * 36.0, 8.0), 6.0)
        f.beam("ladder_grip", "steel", (650.0, s * 36.0, 108.0), (680.0, s * 36.0, 108.0), 6.0)
    for k in range(4):
        t = 0.25 + 0.18 * k
        f.beam("ladder_rung", "steel", (680.0 + 80.0 * t, -30.0, 108.0 - 100.0 * t),
               (680.0 + 80.0 * t, 30.0, 108.0 - 100.0 * t), 4.0)
    # torches on the coping
    for k in range(12):
        a = k * 30.0 + 15.0
        if 150.0 < a < 210.0:
            continue
        tx = cx + (rx + 25.0) * math.cos(math.radians(a))
        ty = cy + (ry + 25.0) * math.sin(math.radians(a))
        torch(f.sub(tx, ty, dz=62.0), 0.0, 0.0, h=200.0, light=(k % 5 == 0))
    bump("lagoons")


def tiki(f, lx, ly, h=180.0):
    """A carved stone tiki post facing +lx: body, head, brow, eyes, bared mouth with teeth, headdress."""
    f.box("tiki_body", "stone_light", lx - 17.0, lx + 17.0, ly - 17.0, ly + 17.0, -2.0, h * 0.60)
    f.box("tiki_collar", "brass", lx - 20.0, lx + 20.0, ly - 20.0, ly + 20.0, h * 0.56, h * 0.60 + 1.0)
    f.box("tiki_head", "stone_light", lx - 20.0, lx + 20.0, ly - 22.0, ly + 22.0, h * 0.60, h * 0.94)
    f.box("tiki_brow", "stone_light", lx + 18.0, lx + 26.0, ly - 16.0, ly + 16.0, h * 0.80, h * 0.85)
    for s in (-1.0, 1.0):
        f.box("tiki_eye", "black", lx + 19.0, lx + 23.0, ly + s * 10.0 - 4.5, ly + s * 10.0 + 4.5,
              h * 0.72, h * 0.77)
    f.box("tiki_nose", "stone_light", lx + 18.0, lx + 26.0, ly - 3.5, ly + 3.5, h * 0.66, h * 0.74)
    f.box("tiki_mouth", "black", lx + 17.0, lx + 21.0, ly - 13.0, ly + 13.0, h * 0.62, h * 0.67)
    for k in range(5):
        f.box("tiki_teeth", "stone_white", lx + 20.0, lx + 23.0, ly - 10.0 + 5.0 * k,
              ly - 7.0 + 5.0 * k, h * 0.63, h * 0.66)
    f.cone("tiki_headdress", "flower_red", lx, ly, h * 0.94, h * 0.94 + 28.0, 18.0)
    bump("tiki statues")


def stage(b, f, rng):
    """The open-air hula stage: stone stage, dark floor with a lit nosing, front steps with
    handrails, four steel columns, a slatted flat canopy with a dark fascia, a lit sign,
    speaker stacks, a drum riser and footlights."""
    x0, x1, hw = ST_X0, ST_X1, ST_W
    f.box("stage_base", "stone", x0, x1, -hw, hw, -2.0, DECK - 14.0)
    f.box("stage_top", "stone_light", x0 - 10.0, x1 + 10.0, -hw - 10.0, hw + 10.0,
          DECK - 15.0, DECK - 2.0)
    f.box("stage_floor", "black_marble", x0 - 4.0, x1 + 4.0, -hw + 4.0, hw - 4.0, DECK - 3.0, DECK)
    f.box("stage_nose", "warm_glow", x0 - 9.0, x0 - 1.0, -hw + 10.0, hw - 10.0, DECK - 18.0,
          DECK - 14.0)
    # front steps, 4 treads of 16 rising to the deck, with handrails
    for k in range(4):
        xs = x0 - 128.0 + 32.0 * k
        f.box("stage_step", "stone_light", xs, xs + 32.0, -200.0, 200.0, -2.0, 16.0 * (k + 1))
    for s in (-1.0, 1.0):
        for k in range(3):
            px = x0 - 112.0 + 40.0 * k
            f.cyl("stage_rail_post", "brass", px, s * 215.0, 0.0, 88.0 + 10.0 * k, 3.5)
        f.beam("stage_rail", "brass", (x0 - 128.0, s * 215.0, 108.0), (x0 - 8.0, s * 215.0, 132.0), 4.0)
    # columns
    for lx in (x0 + 20.0, x1 - 20.0):
        for s in (-1.0, 1.0):
            f.cyl("stage_col", "steel", lx, s * (hw - 30.0), DECK, ROOF_Z - 1.0, 9.0)
            f.cyl("stage_col_collar", "brass", lx, s * (hw - 30.0), DECK, DECK + 14.0, 12.0)
    # canopy: rafters under a pale slab with a dark fascia and a brass trim
    cx0, cx1, cy = x0 - 40.0, x1 + 50.0, hw + 55.0
    for k in range(8):
        rx = cx0 + 10.0 + k * (cx1 - cx0 - 20.0) / 7.0
        f.beam("stage_rafter", "dark_metal", (rx, -cy, ROOF_Z - 14.0), (rx, cy, ROOF_Z - 14.0), 7.0, 12.0)
    f.box("stage_fascia", "dark_metal", cx0, cx1, -cy, cy, ROOF_Z - 40.0, ROOF_Z)
    f.box("stage_canopy", "stone_white", cx0 - 10.0, cx1 + 10.0, -cy - 10.0, cy + 10.0,
          ROOF_Z - 1.0, ROOF_Z + 7.0)
    f.box("stage_canopy_trim", "brass", cx0 - 12.0, cx1 + 12.0, -cy - 12.0, cy + 12.0,
          ROOF_Z + 7.0, ROOF_Z + 9.0)
    f.box("stage_canopy_glow", "warm_glow", cx0, cx0 + 4.0, -cy + 20.0, cy - 20.0,
          ROOF_Z - 48.0, ROOF_Z - 42.0)
    # lit name sign on the front fascia
    f.box("stage_sign_panel", "dark_metal", cx0 - 6.0, cx0, -180.0, 180.0, ROOF_Z - 80.0, ROOF_Z)
    f.text("stage_sign", STAGE_NAME, cx0 - 8.0, 0.0, ROOF_Z - 40.0, 34.0, yaw=180.0)
    # back rail between the back columns
    f.box("stage_back_rail", "steel", x1 - 24.0, x1 - 18.0, -hw + 40.0, hw - 40.0, DECK + 60.0, DECK + 66.0)
    f.box("stage_back_rail2", "steel", x1 - 24.0, x1 - 18.0, -hw + 40.0, hw - 40.0, DECK + 100.0, DECK + 104.0)
    # drum riser and drums at the back left
    f.box("drum_riser", "stone_light", -60.0, 40.0, -430.0, -230.0, DECK, DECK + 28.0)
    for k, (d, h) in enumerate(((74.0, 96.0), (58.0, 78.0), (42.0, 60.0))):
        ly = -390.0 + 70.0 * k
        f.cyl("drum_body", "black", -20.0, ly, DECK + 28.0, DECK + 28.0 + h, d / 2.0)
        f.cyl("drum_head", "cushion", -20.0, ly, DECK + 28.0 + h, DECK + 28.0 + h + 4.0, d / 2.0 - 2.0)
        f.cyl("drum_band", "brass", -20.0, ly, DECK + 28.0 + h * 0.55, DECK + 28.0 + h * 0.6,
              d / 2.0 + 2.0)
    # speaker stacks at the front corners, facing the lawn (-x)
    for s in (-1.0, 1.0):
        sx = x0 + 60.0
        sy = s * (hw - 90.0)
        f.box("speaker_base", "dark_metal", sx - 26.0, sx + 26.0, sy - 22.0, sy + 22.0, DECK, DECK + 12.0)
        f.box("speaker_cab", "dark_metal", sx - 30.0, sx + 30.0, sy - 34.0, sy + 34.0, DECK + 12.0,
              DECK + 96.0)
        f.box("speaker_grille", "black", sx - 31.0, sx - 28.0, sy - 28.0, sy + 28.0, DECK + 20.0,
              DECK + 88.0)
        f.box("speaker_glow", "warm_glow", sx - 32.0, sx - 30.0, sy - 4.0, sy + 4.0, DECK + 40.0,
              DECK + 70.0)
        f.box("speaker_cab2", "dark_metal", sx - 26.0, sx + 26.0, sy - 28.0, sy + 28.0, DECK + 96.0,
              DECK + 150.0)
    # footlights
    for k in range(5):
        fy = -hw + 120.0 + k * (2.0 * hw - 240.0) / 4.0
        f.ell("footlight", "warm_glow", x0 - 2.0, fy, DECK + 4.0, 5.0, 5.0, 3.0)
    # carved tiki posts flanking the stage front
    for s in (-1.0, 1.0):
        tiki(f.sub(x0 - 40.0, s * (hw + 80.0)), 0.0, 0.0, h=220.0)
    # torches at the back columns and a warm wash
    for s in (-1.0, 1.0):
        torch(f.sub(x1 - 90.0, s * (hw - 30.0), dz=DECK), 0.0, 0.0, h=190.0)
    f.light("stage_wash", -180.0, 0.0, ROOF_Z - 60.0, 520.0, 1300.0, (255, 200, 150))
    bump("stages")


def seating(b, f, rng):
    """Three lawn tiers on stone risers with kerbs, a paved aisle with steps, benches and blankets."""
    tops = [TIER_RISE * (k + 1) for k in range(3)]
    spans = [(TIER_EDGES[k + 1], TIER_EDGES[k]) for k in range(3)]
    for k, ((x0, x1), top) in enumerate(zip(spans, tops)):
        f.box("tier_base", "stone_light", x0, x1, -1450.0, 1450.0, -2.0, top)
        for s in (-1.0, 1.0):
            ly0, ly1 = (AISLE + 4.0, 1440.0) if s > 0 else (-1440.0, -AISLE - 4.0)
            f.box("tier_lawn", "lawn", x0 + 2.0, x1 - 14.0, ly0, ly1, top - 1.0, top + 2.0)
            f.box("tier_kerb", "stone_white", x1 - 14.0, x1, ly0, ly1, top - 1.0, top + 4.0)
        f.box("aisle", "pavers_inlay", x0, x1, -AISLE, AISLE, top - 1.0, top + 1.0)
        mx = (x0 + x1) / 2.0
        for s in (-1.0, 1.0):
            bench(f, mx, s * 780.0, top + 2.0)
            blanket(f, mx + 70.0, s * 360.0, top + 2.0)
            blanket(f, mx - 90.0, s * 1080.0, top + 2.0)
    # steps in the aisle at each tier boundary (a half-rise tread between two tiers)
    for k, xb in enumerate(TIER_EDGES[1:3]):
        lower = tops[k] + 1.0
        upper = tops[k + 1] + 1.0
        f.box("aisle_step", "stone_white", xb, xb + 24.0, -AISLE, AISLE, lower, (lower + upper) / 2.0)
    bump("tiered seating")


def blanket(f, lx, ly, z0):
    """A picnic blanket with two cushions."""
    f.box("blanket", "awning", lx - 70.0, lx + 70.0, ly - 50.0, ly + 50.0, z0 - 0.5, z0 + 1.2)
    for s in (-1.0, 1.0):
        f.box("cushion", "cushion", lx - 40.0, lx - 10.0, ly + s * 18.0 - 18.0, ly + s * 18.0 + 18.0,
              z0 + 0.7, z0 + 9.0)
    bump("blankets")


def entrance(b, f, rng):
    """The gateway on the top tier: stone posts, a lintel carrying the garden's lit invented name
    on both faces, torch finials and flower urns."""
    zb = TIER_RISE * 3.0
    x = -2540.0
    for s in (-1.0, 1.0):
        f.box("gate_post", "stone", x - 30.0, x + 30.0, s * 230.0 - 30.0, s * 230.0 + 30.0,
              zb - 2.0, zb + 300.0)
        f.box("gate_post_cap", "stone_white", x - 38.0, x + 38.0, s * 230.0 - 38.0, s * 230.0 + 38.0,
              zb + 300.0, zb + 316.0)
    f.box("gate_lintel", "dark_metal", x - 20.0, x + 20.0, -260.0, 260.0, zb + 316.0, zb + 376.0)
    for s in (-1.0, 1.0):
        f.box("gate_sign_panel", "dark_metal", x + s * 20.0 - 3.0, x + s * 20.0 + 3.0,
              -220.0, 220.0, zb + 320.0, zb + 372.0)
        f.text("gate_sign", GATE_NAME, x + s * 27.0, 0.0, zb + 346.0, 26.0, yaw=180.0 if s < 0 else 0.0)
        torch(f.sub(x, s * 230.0, dz=zb + 376.0), 0.0, 0.0, h=150.0, light=(s > 0))
    for s in (-1.0, 1.0):
        planter(f, rng, x + 60.0, s * 360.0, size=150.0, z0=zb)
    f.light("gate_light", x + 40.0, 0.0, zb + 330.0, 260.0, 800.0, (255, 210, 160))
    bump("gateways")


def bar(b, f, rng):
    """The beach bar: fluted counter with a lit strip, kit stools, a back bar with lit bottle
    shelves, a cream canopy on posts, lanterns and a lit invented-name sign."""
    g = f.sub(-100.0, 1725.0, dyaw=-90.0)     # local +x faces south, into the court
    g.box("bar_deck", "pavers", -175.0, 175.0, -300.0, 300.0, -2.0, 6.0)
    # back bar (north side) with lit shelves and bottles
    g.box("backbar", "stone_dark", -175.0, -155.0, -240.0, 240.0, 6.0, 190.0)
    for k in range(3):
        z = 70.0 + 40.0 * k
        g.box("backbar_shelf", "glass", -152.0, -146.0, -230.0, 230.0, z, z + 3.0)
        g.box("backbar_glow", "shelf_glow", -146.0, -144.0, -226.0, 226.0, z + 1.0, z + 3.0)
        ly = -210.0
        while ly <= 210.0:
            hh = rng.uniform(18.0, 30.0)
            g.cyl("bottle", "bottle", -147.0, ly, z + 3.0, z + 3.0 + hh, 4.0)
            g.cyl("bottle_neck", "bottle", -147.0, ly, z + 3.0 + hh, z + 3.0 + hh + 6.0, 1.6)
            ly += 42.0
    g.box("backbar_top", "stone_white", -178.0, -146.0, -246.0, 246.0, 190.0, 196.0)
    # counter
    g.box("bar_counter", "stone_light", -130.0, -60.0, -240.0, 240.0, 6.0, 100.0)
    g.box("bar_top", "stone_white", -142.0, -52.0, -252.0, 252.0, 100.0, 106.0)
    g.box("bar_led", "glow_strip", -58.0, -54.0, -236.0, 236.0, 94.0, 99.0)
    g.box("bar_kick", "black", -134.0, -60.0, -244.0, 244.0, 6.0, 16.0)
    ly = -230.0
    while ly <= 230.0:
        g.box("bar_fin", "dark_metal", -61.0, -57.0, ly - 3.0, ly + 3.0, 12.0, 94.0)
        ly += 24.0
    # canopy on four posts
    for sx in (-160.0, 140.0):
        for sy in (-280.0, 280.0):
            g.cyl("bar_post", "steel", sx, sy, 6.0, 300.0, 7.0)
            g.cyl("bar_post_collar", "brass", sx, sy, 6.0, 20.0, 9.0)
    g.box("bar_fascia", "dark_metal", -180.0, 180.0, -310.0, 310.0, 278.0, 302.0)
    g.box("bar_roof", "awning", -192.0, 192.0, -320.0, 320.0, 302.0, 312.0)
    g.box("bar_roof_ridge", "dark_metal", -60.0, 60.0, -300.0, 300.0, 312.0, 318.0)
    g.box("bar_canopy_glow", "warm_glow", -178.0, -174.0, -270.0, 270.0, 270.0, 278.0)
    g.box("bar_sign_panel", "dark_metal", 176.0, 180.0, -190.0, 190.0, 210.0, 278.0)
    g.text("bar_sign", BAR_NAME, 184.0, 0.0, 240.0, 26.0)
    for sy in (-180.0, 0.0, 180.0):
        g.cyl("bar_lantern", "brass", 0.0, sy, 250.0, 278.0, 3.0)
        g.ell("bar_lantern_globe", "bulb_warm", 0.0, sy, 242.0, 10.0, 10.0, 12.0)
    # stools along the customer side of the counter
    for sy in (-150.0, 0.0, 150.0):
        if "stool" in REAL:
            g.mesh("bar_stool", MESH_PATHS["stool"], None, -25.0, sy, 6.0, yaw=180.0)
        else:
            g.cyl("stool_base", "black", -25.0, sy, 6.0, 10.0, 18.0)
            g.cyl("stool_post", "steel", -25.0, sy, 10.0, 66.0, 3.0)
            g.cyl("stool_seat", "cushion", -25.0, sy, 66.0, 74.0, 18.0)
        bump("stools")
    g.light("bar_light", -40.0, 0.0, 250.0, 380.0, 900.0, (255, 195, 140))
    bump("bars")


def fire_lounge(b, f, rng):
    """A round stone fire bowl with a flame cluster, four cushioned benches, tiki statues, torches."""
    cx, cy = -200.0, -1640.0
    ellipse_ring(f, "fire_bowl", "stone", cx, cy, 110.0, 110.0, -2.0, 34.0, 34.0, n=24)
    f.disc("fire_bowl_inner", "black", cx, cy, 30.0, 33.5, 95.0, 95.0)
    flames(f, cx, cy, 33.5, r=44.0, n=6, h=80.0)
    for k in range(4):
        a = 45.0 + 90.0 * k
        bx, by = rel(cx, cy, a, 230.0, 0.0)
        g = f.sub(bx, by, dyaw=a + 180.0)
        g.box("lounge_bench_base", "dark_metal", -18.0, 18.0, -90.0, 90.0, -2.0, 30.0)
        g.box("lounge_bench_seat", "cushion", -24.0, 24.0, -94.0, 94.0, 30.0, 40.0)
        g.box("lounge_bench_back", "cushion", -30.0, -20.0, -94.0, 94.0, 40.0, 74.0)
    for s in (-1.0, 1.0):
        tiki(f.sub(cx + 130.0, cy + s * 300.0), 0.0, 0.0, h=170.0)
        torch(f.sub(cx - 130.0, cy + s * 300.0), 0.0, 0.0, h=190.0)
    f.light("fire_lounge_light", cx, cy, 120.0, 420.0, 1100.0, (255, 165, 90))
    bump("fire lounges")


def planting(b, f, rng):
    """Palms with uplights, planter shrubs, hibiscus beds, festoon strings and path lamps."""
    for lx, ly in ((-2350.0, 1800.0), (-2350.0, -1800.0), (-1500.0, 1780.0), (-1500.0, -1780.0),
                   (-700.0, 1760.0), (-700.0, -1760.0), (500.0, 1800.0), (500.0, -1800.0),
                   (2280.0, 1640.0), (2280.0, -1640.0)):
        palm(f, rng, lx, ly, 0.0, rng.uniform(620.0, 860.0))
    for lx, ly in ((-2450.0, 600.0), (-2450.0, -600.0)):
        palm(f, rng, lx, ly, TIER_RISE * 3.0, rng.uniform(420.0, 520.0))
    for lx, ly in ((-880.0, 820.0), (-880.0, -820.0), (-380.0, 760.0), (-380.0, -760.0)):
        planter(f, rng, lx, ly, size=170.0)
    flower_bed(f, rng, -760.0, 980.0, 320.0, 110.0)
    flower_bed(f, rng, -760.0, -980.0, 320.0, 110.0)
    flower_bed(f, rng, -1600.0, 1620.0, 420.0, 110.0)
    flower_bed(f, rng, -1600.0, -1620.0, 420.0, 110.0)
    # festoon over the lawn: poles at the tier edges, perimeter strings and two cross strings
    poles = [(-1150.0, 1520.0), (-1800.0, 1520.0), (-2100.0, 1520.0), (-2440.0, 1520.0),
             (-2440.0, -1520.0), (-2100.0, -1520.0), (-1800.0, -1520.0), (-1150.0, -1520.0)]
    for lx, ly in poles:
        f.cyl("fest_pole", "black", lx, ly, -2.0, 340.0, 6.0)
        f.cyl("fest_base", "black", lx, ly, -2.0, 3.0, 14.0)
        f.cyl("fest_cap", "brass", lx, ly, 340.0, 348.0, 7.0)
    for k in range(3):
        festoon(f, (poles[k][0], poles[k][1], 334.0), (poles[k + 1][0], poles[k + 1][1], 334.0))
        festoon(f, (poles[4 + k][0], poles[4 + k][1], 334.0), (poles[5 + k][0], poles[5 + k][1], 334.0))
    for lx in (-1800.0, -2100.0):
        festoon(f, (lx, -1520.0, 334.0), (lx, 1520.0, 334.0))
    f.light("festoon_light", -1800.0, 0.0, 330.0, 300.0, 1500.0, (255, 190, 130))
    for k in range(4):
        lx = -2250.0 + 470.0 * k
        for s in (-1.0, 1.0):
            path_lamp(f, lx, s * (AISLE + 40.0), z0=tier_top(lx) + 2.0, light=(k == 1 and s > 0))
    bump("palm groves")


def build_garden(b, f, rng, mn, mx):
    LIT[0] = 0
    platform(b, f, mn)
    lagoon(b, f, rng)
    stage(b, f, rng)
    seating(b, f, rng)
    entrance(b, f, rng)
    bar(b, f, rng)
    fire_lounge(b, f, rng)
    planting(b, f, rng)
    bump("gardens built")


# ---------------------------------------------------------------- cleanup and run
def destroy_own():
    n = 0
    for a in list(ea.get_all_level_actors()):
        try:
            label = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if label.startswith(P):
            ea.destroy_actor(a)
            n += 1
    log("destroyed %d actors with prefix %s" % (n, P))
    bump("destroyed", n)


DISTRICTS = ("resort", "lakeside", "gardens", "wellness")


def run():
    global CLEAR, WORLD
    load_materials()
    destroy_own()
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    CLEAR = CC.Clearance(own_prefix=P, log=log)
    built = 0
    for district in DISTRICTS:
        if built >= 2:
            break
        blocks = DP.theme_blocks(district)
        centre = DP.DISTRICTS[district]["centre"]
        log("district '%s': %d blocks, centre (%.0f, %.0f)"
            % (district, len(blocks), centre[0], centre[1]))
        cands = gen_candidates(blocks, centre)
        log("%d candidate spots inside '%s'" % (len(cands), district))
        tried = 0
        for (_rank, _d, _yi, cx, cy, yaw, block) in cands:
            if built >= 2:
                break
            quick = sample_ok(cx, cy, yaw, *sample_half(yaw), nx=3, ny=3, max_range=300.0,
                              check_labels=False)
            if quick is None:
                continue
            gs = sample_ok(cx, cy, yaw, *sample_half(yaw), nx=7, ny=5, max_range=MAX_RANGE,
                           check_labels=True)
            if gs is None:
                continue
            mn, mx = gs
            base = mx + TERRACE_OVER
            x0, x1, y0, y1 = rect_bounds(cx, cy, PX + RIM, PY + RIM, yaw)
            tried += 1
            if not CLEAR.is_clear(x0, x1, y0, y1, mn - 100.0, base + CLAIM_H,
                                  what="hula garden on %s" % block):
                continue
            CLEAR.claim(x0, x1, y0, y1, mn - 100.0, base + CLAIM_H)
            rng = random.Random(OP.seed(block) ^ 981)
            batch = Batch()
            fr = Frame(batch, cx, cy, yaw, base)
            try:
                build_garden(batch, fr, rng, mn, mx)
            except Exception:  # noqa: BLE001
                log("FAILED building on %s:\n%s" % (block, traceback.format_exc()[-1800:]))
                continue
            batch.flush()
            built += 1
            log("built hula garden on %s at (%.0f, %.0f) yaw %.0f, ground %.0f..%.0f, terrace %.0f "
                "(clear candidates tried: %d)" % (block, cx, cy, yaw, mn, mx, base, tried))
    if not built:
        log("WARNING: no clear level spot found: nothing built (see skips above)")
    log("built %d hula garden(s); counts: %s" % (built, dict(sorted(COUNT.items()))))
    log("spots skipped by clearance: %d" % CLEAR.skipped)
    return built


def main():
    built = None
    try:
        built = run()
    except Exception:  # noqa: BLE001
        L.append("PAR_HULA_STAGES_LAGOON FAILED")
        L.append(traceback.format_exc())
    try:
        with open(LOG_PATH, "w", encoding="utf-8") as fh:
            fh.write("\n".join(L) + "\n")
    except Exception as ex:  # noqa: BLE001
        unreal.log_error("par_hula_stages_lagoon: could not write log: %s" % ex)
    unreal.log("phslx built %s hula garden(s)" % built)


main()
