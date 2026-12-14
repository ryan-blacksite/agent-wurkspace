"""1095 par_waterslide_tower_park_v2 (label prefix pwst3x_, folder City/Paradise/WaterslideTower2).

SWARM.md job table row 1095, word for word: "Waterslide tower park (rideable)
(requeued): a tall slide tower with tube and body slides into a splash pool, with
loungers | `pwst3x_` | `City/Paradise/WaterslideTower2` | | open".

Governing rules (unreal/Jobs/RULES.md + SWARM.md): additions only, never delete or
rename a file, never change or destroy anything that is not this job's; destroy only
pwst3x_* actors from a previous run of this script, then build again (re-running
gives the same result); every spot checked with Scripts/city_clear.py before
anything is placed and stood on clear.ground(x, y), skipped and logged when blocked
or not level; own materials made in this job's folder (/Game/City/Paradise/
WaterslideTower2), shared materials never edited; no save, delete or shell calls in
the script; keep out of the tower and the office (/Game/Tower, /Game/Lobby, ...);
invented names only, no people, no real brands; repeated parts instanced (one
InstancedStaticMeshComponent actor per part and material). The Dec 13 utopia rule
also governs: a place to hang out, added on top of what is built.

What it builds and where (found at run time, nothing guessed in advance): one
waterslide tower park on dry, flat, clear ground in the Lagoon Resort blocks
(district_plan.theme_blocks("resort"), outskirts_plan DISTRICTS_RING3 "resort":
columns E-K, rows S9-S10). Candidate centres are generated inside each block so the
whole park footprint (stair run behind the tower, tower pad, splash pool ahead,
lounger decks beside the pool) fits inside the block line, skip the River Walk
keep-out, dry traced ground (never water), and a level range at every sampled
corner; the whole footprint box is then checked with city_clear.Clearance.is_clear
and claimed after building. It plays beside the resort water jobs (amwpx_,
pwptx_) without ever covering them: a spot they occupy is simply blocked and the
next candidate is tried. A spot with no clear, level room is skipped and logged.

The park itself: a stone pad carries a ~12.5 m steel tower (legs, ring braces,
planked launch deck with steel rails and entry gaps, a walkable straight stair
flight from the traced ground to the deck) with roofed entry hoods, and three
slides that curve apart off the deck and drop into one shared open splash pool on
its own basin (plinth, floor, four walls, open water sheet, stone coping, entry
steps): two enclosed tube slides (teal REEF RUN bending south, coral CORAL LOOP
bending north, ring joints, steel trestles to the traced ground, exits about
20 cm over the water) and one open body flume (sun-yellow SUNSET CHUTE: floor,
two side walls with pale rim caps, a water strip, steel legs) whose exit runs
just over the pool. Beside the pool, stone lounger decks on their own plinths
carry two rows of five loungers facing the water (reclined backs, cushions,
pillows, towels), side tables, umbrellas, planters, lantern posts, a lifeguard
chair facing the splash, a lit invented-name sign at the stair foot, foam patches
and buoys at the slide exits, and two warm shadowless point lights. Ride handover
(job 290, the way par_waterpark_tower.py does it): per slide a centreline json in
unreal/Content/Rides/pwst3x_ride_<n>.json (points in cm along the middle of the
tube/flume, width, top and exit points) and an actor labelled pwst3x_ride_<n>
tagged WurkRide at the slide top, so the PC ride system can make every slide
rideable. Engine shapes only (Cube, Cylinder, Sphere, Cone), all instanced.

Safety: the ONLY actors ever destroyed are pwst3x_* from a previous run of this
script (destroyed after this job's own materials are made, so a failure there
leaves the old build intact). Nothing existing is moved, hidden, re-materialled
or deleted; nothing is hidden by this job. Every piece stands either on its own
pad/plinth/deck or on its own traced ground; no two surfaces share a height over
the same ground (deck planks sit 4 cm proud of the deck slab, coping intersects
the pool wall tops, the water sheet is embedded 5 mm into the basin floor).

Run in the live editor (PC session only):  py "Scripts/par_waterslide_tower_park_v2.py"
Log: par_waterslide_tower_park_v2.txt next to this script. Never saves. Safe to
re-run (destroys only pwst3x_* first). Units are centimetres, z is up.
Model: Muse Ember 1.1
"""

import json
import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402 -- import-safe (no Unreal calls at import)
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402
import rw_keepout as RWK  # noqa: E402 -- import-safe; only defines the keep-out helper

P = "pwst3x_"
FOLDER = "City/Paradise/WaterslideTower2"
GAME = "/Game/City/Paradise/WaterslideTower2"
RIDES_DIR = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides"))
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

MARGIN = 50.0
INSET = 900.0            # park footprint stays this far inside its block line
HX0 = 3550.0             # park half-length along the slide run (stair foot to far deck)
HY0 = 1550.0             # park half-width across the lounger decks
TOWER_H = 1250.0         # launch deck top over the pad top
TUBE_R = 65.0            # enclosed tube radius
TUBE_EXIT_H = 85.0       # tube centre over the pool water at the exit
BODY_EXIT_H = 45.0       # body flume floor over the pool water at the exit
POOL_L, POOL_W = 2000.0, 1300.0    # splash pool basin, outer size
POOL_CX = 2100.0         # pool centre local lx (tower centre is 0, +lx toward the pool)
POOL_WALL_H = 130.0      # basin wall above the pad around the pool
POOL_DEPTH = 110.0       # water depth over the basin floor
DECK_LX0, DECK_LX1 = 1050.0, 3250.0        # lounger deck strips along lx
DECK_LY = 1050.0         # lounger deck strip centres at ly +-DECK_LY, width 700

LOG = []
COUNT = {}
SKIPPED = []
RIDES = []               # (ride label, json dict) written at the end of a successful run
RIDE_MARKS = []          # pwst3x_ride_* labels spawned this run (cleaned up on failure)
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
WORLD = None
_CLEAR = [None]

NO_SHADOW = ("water", "foam", "bulb", "glow", "glass")


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM)."""
    if isinstance(mesh, str):
        mesh = unreal.load_asset(mesh)
    if mesh is None:
        raise RuntimeError("mesh for %s did not load" % label)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label if not label.startswith(P) else label)  # first: a failure below is still cleaned up
    a.set_folder_path(FOLDER)
    so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(mesh)
    if mat is not None:
        comp.set_material(0, mat)
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(),
                                        unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by (part label, mesh, material key), plus signs and lights."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in M:
            raise KeyError("material key %r has not been made" % (mk,))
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

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def cone(self, label, mk, x, y, z, r, h, yaw=0.0):
        if min(r, h) < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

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
            ism_actor("%s_%s" % (label, mk), mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights" % (n, len(self.q), len(self.texts),
                                                                      len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []
        return n


_USED_LABELS = set()


def uniq(label):
    n, k = label, 2
    while n in _USED_LABELS:
        n = "%s_%d" % (label, k)
        k += 1
    _USED_LABELS.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (+x)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Signs")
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
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    bump("lights")


def ride_mark(label, x, y, z):
    """The WurkRide actor for job 290 at a slide top: found by label too."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Rides")
    RIDE_MARKS.append(P + label)
    try:
        a.set_editor_property("tags", list(a.tags) + [unreal.Name("WurkRide")])
        log("  ride mark %s tagged WurkRide at (%.0f,%.0f,%.0f)" % (P + label, x, y, z))
    except Exception as e:  # noqa: BLE001
        log("  ride mark %s at (%.0f,%.0f,%.0f) (tag not set: %s; find it by label)" % (P + label, x, y, z, e))
    bump("ride marks")


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (+x toward the splash pool), ly left, z up from oz."""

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

    def cyl(self, label, mk, lx, ly, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw + yaw, pitch, roll)

    def tube_seg(self, label, mk, a, c):
        """One enclosed tube segment from local point a to local point c (each (lx, ly, lz))."""
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        mx, my, mz = (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0
        x, y = self.world(mx, my)
        self.b.cyl(label, mk, x, y, self.oz + mz, ln, TUBE_R, self.yaw + yaw, pitch, 0.0)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def cone(self, label, mk, lx, ly, zc, r, h, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + zc, r, h, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def at3(self, lx, ly, lz):
        x, y = self.world(lx, ly)
        return (x, y, self.oz + lz)


# ------------------------------------------------------------------ own materials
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

    def const3(colour, dy):
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, dy)
        e.set_editor_property("constant", unreal.LinearColor(float(colour[0]), float(colour[1]),
                                                              float(colour[2]), 1.0))
        return e

    def const(value, dy):
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, dy)
        e.set_editor_property("r", float(value))
        return e

    mel.connect_material_property(const3(rgb, 0), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(rough, 150), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(metal, 250), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(const3((rgb[0] * emit, rgb[1] * emit, rgb[2] * emit), 350),
                                      "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def make_materials():
    """This job's own materials. Runs before anything is destroyed, so a failure here
    stops the run with the old pwst3x_ build intact."""
    defs = {
        "stone": ((0.52, 0.52, 0.50), 0.85, 0.0, 0.0),
        "stone_light": ((0.72, 0.71, 0.68), 0.80, 0.0, 0.0),
        "paver": ((0.46, 0.46, 0.44), 0.90, 0.0, 0.0),
        "pool_floor": ((0.45, 0.66, 0.68), 0.40, 0.0, 0.0),
        "water": ((0.02, 0.30, 0.38), 0.12, 0.0, 0.25),
        "foam": ((0.90, 0.92, 0.92), 0.95, 0.0, 0.0),
        "steel": ((0.16, 0.17, 0.19), 0.35, 0.80, 0.0),
        "steel_light": ((0.45, 0.47, 0.50), 0.30, 0.85, 0.0),
        "black_metal": ((0.05, 0.05, 0.06), 0.50, 0.40, 0.0),
        "white": ((0.84, 0.84, 0.82), 0.60, 0.0, 0.0),
        "cream": ((0.84, 0.80, 0.70), 0.90, 0.0, 0.0),
        "slide_teal": ((0.00, 0.34, 0.32), 0.30, 0.0, 0.12),
        "slide_coral": ((0.62, 0.10, 0.05), 0.30, 0.0, 0.12),
        "slide_sun": ((0.74, 0.44, 0.02), 0.30, 0.0, 0.12),
        "cushion_white": ((0.85, 0.84, 0.81), 0.92, 0.0, 0.0),
        "cushion_teal": ((0.02, 0.30, 0.32), 0.92, 0.0, 0.0),
        "cushion_navy": ((0.03, 0.07, 0.16), 0.92, 0.0, 0.0),
        "pillow_coral": ((0.62, 0.15, 0.10), 0.90, 0.0, 0.0),
        "leaf": ((0.13, 0.32, 0.14), 0.90, 0.0, 0.0),
        "planter": ((0.32, 0.32, 0.34), 0.80, 0.0, 0.0),
        "soil": ((0.16, 0.12, 0.08), 0.95, 0.0, 0.0),
        "dark_panel": ((0.04, 0.05, 0.07), 0.45, 0.20, 0.0),
        "brass": ((0.55, 0.38, 0.12), 0.35, 0.90, 0.0),
        "bulb": ((1.00, 0.62, 0.30), 0.40, 0.0, 3.0),
    }
    for key, (rgb, rough, metal, emit) in defs.items():
        M[key] = make_mat("M_Pwst3x_" + key.title(), rgb, rough, metal, emit)
    for path in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(path) is None:
            raise RuntimeError("engine basic shape did not load: %s" % path)
    log("materials: %d own assets in %s" % (len(M), GAME))


def _ground(x, y):
    return _CLEAR[0].ground(x, y)


def trace_hit(x, y, z_top=60000.0):
    """First non-HLOD hit below (x, y): (z, actor label or ''). Own-prefix actors ignored."""
    ignore = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for _ in range(6):
        r = unreal.SystemLibrary.line_trace_single(
            WORLD, unreal.Vector(x, y, z_top), unreal.Vector(x, y, -20000.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return (None, "")
        t = h.to_tuple()
        if not t[0]:
            return (None, "")
        a = t[9] if len(t) > 9 else None
        if a is None:
            return (t[5].z, "")
        cls = a.get_class().get_name()
        if cls.startswith("WorldPartitionHLOD") or "HLOD" in a.get_actor_label():
            ignore.append(a)
            continue
        return (t[5].z, a.get_actor_label() or "")
    return (None, "")


def gen_spots(clear, blocks):
    """Candidate park centres in the resort blocks. A candidate must stand on dry traced
    ground (never water) with its whole footprint (stair run behind, pool ahead, lounger
    decks beside) inside the block line with INSET to spare, so nothing lands on a
    street or a neighbour's lot. Blocked ones are rejected later by build_park."""
    rng = random.Random(OP.seed("par_waterslide_tower_park_v2-spots"))
    spots = []
    for block in blocks:
        x0, x1, y0, y1 = OP.block(block)
        for yaw in (0.0, 90.0, 180.0, 270.0):
            r = math.radians(yaw)
            ca, sa = abs(math.cos(r)), abs(math.sin(r))
            hx = HX0 * ca + HY0 * sa
            hy = HX0 * sa + HY0 * ca
            lo_x, hi_x = x0 + INSET + hx, x1 - INSET - hx
            lo_y, hi_y = y0 + INSET + hy, y1 - INSET - hy
            if hi_x < lo_x or hi_y < lo_y:
                continue
            for fx, fy in ((0.5, 0.5), (0.25, 0.75), (0.75, 0.25)):
                cx = lo_x + fx * (hi_x - lo_x)
                cy = lo_y + fy * (hi_y - lo_y)
                if RWK.rw_keepout(cx, cy):
                    continue
                gz = clear.ground(cx, cy)
                if gz is None:
                    continue
                _, hit_label = trace_hit(cx, cy)
                if "water" in hit_label.lower():
                    continue
                spots.append((cx, cy, yaw, block, rng.random()))
    spots.sort(key=lambda s: s[4])
    return spots


# ------------------------------------------------------------------ builders
def stair_flight(f, top_lx, side_ly, deck_top, foot_gz, width=240.0):
    """A walkable straight stair from the traced ground up to the deck edge: treads,
    stringers, support posts to the traced ground, an outer handrail with posts.
    deck_top and foot_gz are in the frame's local z. Returns the foot lx."""
    rise = deck_top - foot_gz
    n = max(8, int(math.ceil(rise / 17.0)))
    tread = 30.0
    run = n * tread
    top_edge = top_lx
    for i in range(n):
        top_z = deck_top - (i + 1) * (rise / n)
        f.box("stair_tread", "paver", top_edge - (i + 0.5) * tread, side_ly,
              top_z - 11.0, top_z, tread + 2.0, width)
    mid_lx = top_edge - run / 2.0
    pitch_s = math.degrees(math.atan2(rise, run))
    for sy in (-1.0, 1.0):
        f.boxc("stair_stringer", "steel", mid_lx, side_ly + sy * (width / 2.0 - 14.0),
               (deck_top + foot_gz) / 2.0 - 28.0, math.hypot(run, rise) + 60.0, 12.0, 30.0, pitch=pitch_s)
    for frac in (0.2, 0.5, 0.8):
        lx_p = top_edge - frac * run
        top_p = deck_top - frac * rise - 18.0
        for sy in (-1.0, 1.0):
            wx, wy = f.world(lx_p, side_ly + sy * (width / 2.0 - 14.0))
            gz = _ground(wx, wy)
            if gz is None:
                continue
            f.cyl("stair_post", "steel", lx_p, side_ly + sy * (width / 2.0 - 14.0),
                  gz - f.oz - 60.0, top_p, 7.0)
    rail_ly = side_ly + width / 2.0 - 8.0
    f.boxc("stair_rail", "steel", mid_lx, rail_ly, (deck_top + foot_gz) / 2.0 + 95.0,
           math.hypot(run, rise), 6.0, 6.0, pitch=pitch_s)
    for frac in (0.05, 0.5, 0.95):
        lx_p = top_edge - frac * run
        tz = deck_top - frac * rise
        f.cyl("stair_rail_post", "steel", lx_p, rail_ly, tz - 4.0, tz + 95.0, 3.0)
    bump("stair flights")
    return top_edge - run


def lifeguard(f, lx, ly, dyaw, base_local):
    """A tall lifeguard chair facing its local +lx: splayed white legs, high seat with
    a navy cushion, a back rest, a small canopy roof and a red rescue board."""
    gf = f.sub(lx, ly, dyaw, z=base_local)
    for sx, sy in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):
        gf.box("guard_leg", "white", sx * 62.0, sy * 48.0, 0.0, 258.0, 11.0, 11.0)
    gf.box("guard_floor", "white", 0.0, 0.0, 258.0, 270.0, 210.0, 160.0)
    gf.box("guard_back", "white", -100.0, 0.0, 270.0, 412.0, 11.0, 160.0)
    gf.box("guard_seat", "cushion_navy", -58.0, 0.0, 296.0, 312.0, 58.0, 118.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            gf.box("guard_roof_post", "white", sx * 108.0, sy * 72.0, 270.0, 414.0, 8.0, 8.0)
    gf.box("guard_roof", "cream", 0.0, 0.0, 414.0, 426.0, 256.0, 204.0)
    gf.box("guard_board", "slide_coral", 58.0, -38.0, 120.0, 240.0, 7.0, 44.0)
    bump("lifeguard chairs")


def planter(f, lx, ly, base_local):
    """A stone planter with soil below the rim and a leafy shrub on the soil."""
    gf = f.sub(lx, ly, 0.0, z=base_local)
    gf.cyl("planter_pot", "planter", 0.0, 0.0, 0.0, 52.0, 55.0)
    gf.cyl("planter_rim", "stone_light", 0.0, 0.0, 52.0, 57.0, 57.0)
    gf.cyl("planter_soil", "soil", 0.0, 0.0, 40.0, 46.0, 49.0)
    gf.ell("shrub_core", "leaf", 0.0, 0.0, 72.0, 30.0, 30.0, 26.0)
    for k, (dx, dy) in enumerate(((-22.0, 0.0), (22.0, 0.0), (0.0, -22.0), (0.0, 22.0), (0.0, 0.0))):
        gf.ell("shrub_leaf", "leaf", dx, dy, 82.0 + (k % 2) * 10.0, 17.0, 17.0, 15.0)
    bump("planters")


def lantern(f, lx, ly, base_local):
    """A black lantern post with a warm emissive globe and cap (light from point lights)."""
    gf = f.sub(lx, ly, 0.0, z=base_local)
    gf.cyl("lantern_base", "black_metal", 0.0, 0.0, 0.0, 2.5, 12.0)
    gf.cyl("lantern_post", "black_metal", 0.0, 0.0, 2.5, 210.0, 2.6)
    gf.cyl("lantern_collar", "steel_light", 0.0, 0.0, 204.0, 208.0, 4.0)
    gf.cyl("lantern_globe", "bulb", 0.0, 0.0, 210.0, 226.0, 5.5)
    gf.cyl("lantern_cap", "black_metal", 0.0, 0.0, 226.0, 227.5, 5.0)
    bump("lanterns")


def lounger(f, lx, ly, dyaw, base_local, cushion_mk, pillow_mk):
    """One reclined pool lounger standing on base_local, head at local -lx, feet
    toward local +lx: legs, base slab, pitched backrest, head pillow, towel."""
    gf = f.sub(lx, ly, dyaw, z=base_local)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            gf.box("lounger_leg", "steel", sx * 78.0, sy * 24.0, 0.0, 20.0, 8.0, 8.0)
    gf.box("lounger_base", "white", 0.0, 0.0, 18.0, 38.0, 190.0, 62.0)
    gf.box("lounger_cushion", cushion_mk, 6.0, 0.0, 38.0, 50.0, 170.0, 56.0)
    gf.boxc("lounger_back", cushion_mk, -72.0, 0.0, 62.0, 115.0, 56.0, 12.0, pitch=-35.0)
    gf.boxc("lounger_pillow", pillow_mk, -98.0, 0.0, 82.0, 42.0, 44.0, 14.0, pitch=-35.0)
    gf.box("lounger_towel", pillow_mk, 42.0, 0.0, 50.0, 53.0, 62.0, 46.0)
    bump("loungers")


def umbrella(f, lx, ly, base_local):
    """A shade umbrella: steel pole to a cream cone canopy with a tip ball."""
    gf = f.sub(lx, ly, 0.0, z=base_local)
    gf.cyl("umbrella_pole", "steel", 0.0, 0.0, 0.0, 232.0, 3.5)
    gf.cone("umbrella_canopy", "cream", 0.0, 0.0, 248.0, 118.0, 52.0)
    gf.ell("umbrella_tip", "steel_light", 0.0, 0.0, 278.0, 6.0, 6.0, 8.0)
    bump("umbrellas")


def side_table(f, lx, ly, base_local, with_lantern):
    """A round stone side table between loungers, with a small lantern on some."""
    gf = f.sub(lx, ly, 0.0, z=base_local)
    gf.cyl("side_table", "stone_light", 0.0, 0.0, 0.0, 46.0, 20.0)
    gf.cyl("side_table_top", "stone", 0.0, 0.0, 46.0, 52.0, 26.0)
    if with_lantern:
        gf.box("side_table_lantern", "bulb", 0.0, 0.0, 52.0, 66.0, 16.0, 16.0)
    bump("side tables")


def tube_slide(f, pts, mk, name, slide_n, deck_top):
    """An enclosed tube slide along local centreline pts [(lx, ly, lz)...]: overlapping
    tube segments, ring joints every fourth joint, steel trestle posts to the traced
    ground at the thirds, a roofed entry hood at the top. Queues the job-290 ride."""
    segs = []
    for (ax, ay, az), (bx, by, bz) in zip(pts, pts[1:]):
        segs.append(math.sqrt((bx - ax) ** 2 + (by - ay) ** 2 + (bz - az) ** 2))
    run_ln = sum(segs)
    for (ax, ay, az), (bx, by, bz) in zip(pts, pts[1:]):
        d = math.sqrt((bx - ax) ** 2 + (by - ay) ** 2 + (bz - az) ** 2)
        if d < 1.0:
            continue
        t = 12.0 / d
        ex, ey, ez = bx + (bx - ax) * t, by + (by - ay) * t, bz + (bz - az) * t
        sx, sy, sz = ax - (bx - ax) * t, ay - (by - ay) * t, az - (bz - az) * t
        f.tube_seg("slide_tube", mk, (sx, sy, sz), (ex, ey, ez))
        bump("slide tube segments")
    for j in range(0, len(pts), 4):
        (jx, jy, jz) = pts[j]
        (kx, ky, kz) = pts[min(j + 1, len(pts) - 1)]
        dx, dy, dz = kx - jx, ky - jy, kz - jz
        ln = math.sqrt(dx * dx + dy * dy + dz * dz) or 1.0
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        wx, wy = f.world(jx, jy)
        f.b.cyl("slide_ring", "steel", wx, wy, f.oz + jz, 22.0, TUBE_R + 7.0,
                f.yaw + yaw, pitch, 0.0)
        bump("slide joint rings")
    for frac in (0.33, 0.66):
        tgt = run_ln * frac
        acc = 0.0
        for idx, ((ax, ay, az), (bx, by, bz)) in enumerate(zip(pts, pts[1:])):
            d = segs[idx]
            if acc + d >= tgt:
                t = (tgt - acc) / d if d > 0 else 0.0
                px, py, pz = ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t
                break
            acc += d
        else:
            continue
        wx, wy = f.world(px, py)
        gz = _ground(wx, wy)
        if gz is None:
            log("slide '%s': no ground under trestle at (%.0f,%.0f), post skipped" % (name, px, py))
            continue
        post_top = f.oz + pz - TUBE_R - 4.0
        post_bot = gz - 80.0
        for off in (-TUBE_R - 14.0, TUBE_R + 14.0):
            ox, oy = f.world(px, py + off)
            f.b.cyl("slide_post", "steel", ox, oy, (post_bot + post_top) / 2.0, post_top - post_bot, 9.0)
        f.box("slide_saddle", "black_metal", px, py, pz - TUBE_R - 12.0, pz - TUBE_R - 2.0,
              40.0, 2.0 * TUBE_R + 40.0)
        bump("slide trestles", 2)
    (ex0, ey0, ez0) = pts[0]
    f.cyl("slide_entry", mk, ex0, ey0, ez0 - 30.0, ez0 + 110.0, TUBE_R + 15.0)
    f.cyl("hood_post", "steel", ex0 - 160.0, ey0 - 110.0, deck_top + 4.0, ez0 + 300.0, 7.0)
    f.cyl("hood_post", "steel", ex0 - 160.0, ey0 + 110.0, deck_top + 4.0, ez0 + 300.0, 7.0)
    f.box("hood_roof", "cream", ex0 - 70.0, ey0, ez0 + 300.0, ez0 + 314.0, 300.0, 320.0)
    f.box("hood_trim", "steel", ex0 - 70.0, ey0, ez0 + 292.0, ez0 + 300.0, 308.0, 328.0)
    f.cyl("hood_pendant", "black_metal", ex0 - 70.0, ey0, ez0 + 175.0, ez0 + 292.0, 2.0)
    f.ell("hood_bulb", "bulb", ex0 - 70.0, ey0, ez0 + 168.0, 6.0, 6.0, 8.0)
    top_w = f.at3(ex0, ey0, ez0 - 15.0)
    ride_pts = [[round(top_w[0], 1), round(top_w[1], 1), round(top_w[2] + 30.0, 1)]]
    for (lx, ly, lz) in pts:
        wx, wy = f.world(lx, ly)
        ride_pts.append([round(wx, 1), round(wy, 1), round(f.oz + lz + 10.0, 1)])
    (lx_e, ly_e, lz_e) = pts[-1]
    wx_e, wy_e = f.world(lx_e, ly_e)
    ride_pts.append([round(wx_e, 1), round(wy_e, 1), round(f.oz + lz_e + 10.0, 1)])
    RIDES.append(("%sride_%d" % (P, slide_n),
                  {"job": "par_waterslide_tower_park_v2", "ride": "%sride_%d" % (P, slide_n),
                   "prefix": P, "n": slide_n, "kind": "slide", "type": "slide", "name": name,
                   "width": 2.0 * TUBE_R, "width_cm": 2.0 * TUBE_R,
                   "top": ride_pts[0], "exit": ride_pts[-1], "points": ride_pts}))
    ride_mark("ride_%d" % slide_n, top_w[0], top_w[1], top_w[2])
    bump("tube slides")
    log("tube slide '%s': run %.0f cm, entry (%.0f,%.0f) exit over pool (%.0f,%.0f)" % (
        name, run_ln, top_w[0], top_w[1], wx_e, wy_e))


def body_slide(f, pts, mk, name, slide_n, deck_top):
    """An open body flume along local centreline pts: floor slab, two side walls with
    pale rim caps and a water strip per segment (closed end to end), steel legs to
    the traced ground, a roofed entry canopy. Queues the job-290 ride."""
    width = 120.0
    wall_h = 70.0
    wpts = [f.at3(lx, ly, lz) for (lx, ly, lz) in pts]
    run_ln = 0.0
    for a, c in zip(wpts, wpts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        horiz = math.hypot(dx, dy)
        if horiz < 1.0:
            continue
        ln = math.hypot(horiz, dz) + 30.0
        run_ln += ln
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.atan2(dz, horiz))
        mx, my, mz = (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0
        f.b.box("flume_floor", mk, mx, my, mz - 8.0, ln, width, 12.0, yaw=f.yaw + yaw, pitch=pitch)
        r = math.radians(f.yaw + yaw)
        px_, py_ = -math.sin(r), math.cos(r)
        for sgn in (-1.0, 1.0):
            wx = mx + px_ * sgn * (width / 2.0 - 5.0)
            wy = my + py_ * sgn * (width / 2.0 - 5.0)
            f.b.box("flume_wall", mk, wx, wy, mz + wall_h / 2.0 - 10.0, ln, 10.0, wall_h,
                    yaw=f.yaw + yaw, pitch=pitch)
            f.b.box("flume_rim", "stone_light", wx, wy, mz + wall_h - 13.0, ln, 14.0, 6.0,
                    yaw=f.yaw + yaw, pitch=pitch)
        f.b.box("flume_water", "water", mx, my, mz - 1.0, ln - 10.0, width - 44.0, 2.5,
                yaw=f.yaw + yaw, pitch=pitch)
        bump("flume segments")
    for i, (lx, ly, lz) in enumerate(pts):
        if i % 4 != 0 or lz < 300.0:
            continue
        if POOL_CX - POOL_L / 2.0 - 150.0 < lx and abs(ly) < POOL_W / 2.0 + 100.0:
            continue    # never a leg inside the splash pool basin
        wx, wy = f.world(lx, ly)
        gz = _ground(wx, wy)
        if gz is None:
            continue
        f.cyl("flume_leg", "steel", lx, ly, gz - f.oz - 80.0, lz - 14.0, 9.0)
        f.box("flume_leg_foot", "steel", lx, ly, gz - f.oz - 80.0, gz - f.oz - 70.0, 60.0, 60.0)
        bump("flume legs")
    (ex0, ey0, ez0) = pts[0]
    f.cyl("hood_post", "steel", ex0 - 170.0, ey0 - 115.0, deck_top + 4.0, ez0 + 300.0, 7.0)
    f.cyl("hood_post", "steel", ex0 - 170.0, ey0 + 115.0, deck_top + 4.0, ez0 + 300.0, 7.0)
    f.box("hood_roof", "cream", ex0 - 80.0, ey0, ez0 + 300.0, ez0 + 314.0, 320.0, 340.0)
    f.box("hood_trim", "steel", ex0 - 80.0, ey0, ez0 + 292.0, ez0 + 300.0, 328.0, 348.0)
    f.cyl("hood_pendant", "black_metal", ex0 - 80.0, ey0, ez0 + 175.0, ez0 + 292.0, 2.0)
    f.ell("hood_bulb", "bulb", ex0 - 80.0, ey0, ez0 + 168.0, 6.0, 6.0, 8.0)
    top_w = f.at3(ex0, ey0, ez0)
    ride_pts = [[round(top_w[0], 1), round(top_w[1], 1), round(top_w[2] + 30.0, 1)]]
    for (lx, ly, lz) in pts:
        wx, wy = f.world(lx, ly)
        ride_pts.append([round(wx, 1), round(wy, 1), round(f.oz + lz + 15.0, 1)])
    (lx_e, ly_e, lz_e) = pts[-1]
    wx_e, wy_e = f.world(lx_e, ly_e)
    ride_pts.append([round(wx_e, 1), round(wy_e, 1), round(f.oz + lz_e + 15.0, 1)])
    RIDES.append(("%sride_%d" % (P, slide_n),
                  {"job": "par_waterslide_tower_park_v2", "ride": "%sride_%d" % (P, slide_n),
                   "prefix": P, "n": slide_n, "kind": "slide", "type": "slide", "name": name,
                   "width": width, "width_cm": width,
                   "top": ride_pts[0], "exit": ride_pts[-1], "points": ride_pts}))
    ride_mark("ride_%d" % slide_n, top_w[0], top_w[1], top_w[2])
    bump("body slides")
    log("body slide '%s': run %.0f cm, entry (%.0f,%.0f) exit over pool (%.0f,%.0f)" % (
        name, run_ln, top_w[0], top_w[1], wx_e, wy_e))


def splash_pool(f, water_z, pool_base_local):
    """The shared open splash pool: a stone plinth from the traced ground, a basin
    (floor, four walls, water sheet embedded in the floor, stone coping intersecting
    the wall tops), entry steps at the far side. water_z is world, pool_base_local
    is in the park frame's local z."""
    pf = f.sub(POOL_CX, 0.0, 0.0, z=0.0)
    floor_top = water_z - f.oz - POOL_DEPTH
    pf.box("pool_plinth", "stone", 0.0, 0.0, pool_base_local, floor_top, POOL_L + 40.0, POOL_W + 40.0)
    pf.box("pool_floor", "pool_floor", 0.0, 0.0, floor_top - 30.0, floor_top, POOL_L, POOL_W)
    th = 40.0
    top0 = floor_top - 40.0
    wall_top = (water_z - f.oz) + POOL_WALL_H - 30.0   # wall top POOL_WALL_H over the pad
    pf.box("pool_wall_n", "stone", 0.0, POOL_W / 2.0 - th / 2.0, top0, wall_top, POOL_L, th)
    pf.box("pool_wall_s", "stone", 0.0, -POOL_W / 2.0 + th / 2.0, top0, wall_top, POOL_L, th)
    pf.box("pool_wall_e", "stone", POOL_L / 2.0 - th / 2.0, 0.0, top0, wall_top, th, POOL_W)
    pf.box("pool_wall_w", "stone", -POOL_L / 2.0 + th / 2.0, 0.0, top0, wall_top, th, POOL_W)
    iw_l, iw_w = POOL_L - 2.0 * th, POOL_W - 2.0 * th
    pf.box("pool_water", "water", 0.0, 0.0, floor_top - 0.5, water_z - f.oz, iw_l, iw_w)
    cw = th + 24.0
    ct0 = wall_top - 8.0                    # coping intersects the wall tops, never butts them
    pf.box("pool_coping_n", "stone_light", 0.0, POOL_W / 2.0 - th / 2.0, ct0, ct0 + 12.0, POOL_L + 24.0, cw)
    pf.box("pool_coping_s", "stone_light", 0.0, -POOL_W / 2.0 + th / 2.0, ct0, ct0 + 12.0, POOL_L + 24.0, cw)
    pf.box("pool_coping_e", "stone_light", POOL_L / 2.0 - th / 2.0, 0.0, ct0, ct0 + 12.0, cw, POOL_W + 24.0)
    pf.box("pool_coping_w", "stone_light", -POOL_L / 2.0 + th / 2.0, ct0, ct0 + 12.0, cw, POOL_W + 24.0)
    for i in range(3):
        pf.box("pool_step", "stone_light", POOL_L / 2.0 - th - 45.0 - i * 42.0, 0.0,
               floor_top, floor_top + 34.0 * (i + 1), 40.0, 300.0)
    bump("splash pool")
    log("splash pool: basin %.0f x %.0f cm, water %.0f cm deep" % (POOL_L, POOL_W, POOL_DEPTH))


def build_park(b, clear, cx, cy, yaw, block, slide_n0):
    """One waterslide tower park at (cx, cy): tower, two tube slides and one body
    slide into the shared splash pool, lounger decks beside it. Returns (ok, next_n)."""
    what = "waterslide park on %s at (%.0f,%.0f)" % (block, cx, cy)
    f0 = Frame(b, cx, cy, 0.0, yaw)
    sample_locs = [(-560.0, -560.0), (-560.0, 560.0), (560.0, -560.0), (560.0, 560.0),
                   (POOL_CX - POOL_L / 2.0, -POOL_W / 2.0), (POOL_CX - POOL_L / 2.0, POOL_W / 2.0),
                   (POOL_CX + POOL_L / 2.0, -POOL_W / 2.0), (POOL_CX + POOL_L / 2.0, POOL_W / 2.0),
                   (DECK_LX0, -1400.0), (2150.0, -1400.0), (DECK_LX1, -1400.0),
                   (DECK_LX0, 1400.0), (2150.0, 1400.0), (DECK_LX1, 1400.0),
                   (-2900.0, 0.0)]
    grounds = {}
    for (lx, ly) in sample_locs:
        gz = clear.ground(*f0.world(lx, ly))
        if gz is None:
            log("skip %s: no ground at local (%.0f,%.0f)" % (what, lx, ly))
            return (False, slide_n0)
        grounds[(lx, ly)] = gz
    pad_gs = [grounds[(lx, ly)] for lx, ly in sample_locs[:4]]
    if max(pad_gs) - min(pad_gs) > 200.0:
        log("skip %s: pad corners not level (range %.0f)" % (what, max(pad_gs) - min(pad_gs)))
        return (False, slide_n0)
    pad_top = max(pad_gs) + 20.0
    for (lx, ly), gz in grounds.items():
        if abs(gz - pad_top) > 250.0:
            log("skip %s: ground at local (%.0f,%.0f) %.0f too far from pad top %.0f"
                % (what, lx, ly, gz, pad_top))
            return (False, slide_n0)
    pad_bot = min(grounds.values()) - 100.0
    f = Frame(b, cx, cy, pad_bot, yaw)
    PT = pad_top - pad_bot
    DT = PT + TOWER_H
    water_local = PT + 30.0
    water_z = pad_bot + water_local
    deck_top_local = PT + 25.0
    foot_gz = grounds[(-2900.0, 0.0)]
    footprint = [f.world(lx, ly) for lx in (-HX0, 3350.0) for ly in (-HY0, HY0)]
    qx0 = min(p[0] for p in footprint) - MARGIN
    qx1 = max(p[0] for p in footprint) + MARGIN
    qy0 = min(p[1] for p in footprint) - MARGIN
    qy1 = max(p[1] for p in footprint) + MARGIN
    z_hi = pad_bot + DT + 480.0
    if RWK.rw_keepout(cx, cy):
        log("skip %s: inside the River Walk keep-out" % what)
        return (False, slide_n0)
    if not clear.is_clear(qx0, qx1, qy0, qy1, pad_bot - 120.0, z_hi, margin=MARGIN,
                          what=what + " tower+pool+loungers"):
        return (False, slide_n0)
    # slide centrelines: entries at the deck front, sine bends apart, exits over the pool
    slides = []
    for ey, bend, mk, nm, exit_lx in ((-320.0, -430.0, "slide_teal", "REEF RUN", 2700.0),
                                     (320.0, 430.0, "slide_coral", "CORAL LOOP", 2700.0)):
        nseg = 18
        pts = []
        for i in range(nseg + 1):
            t = i / float(nseg)
            lx = 430.0 + (exit_lx - 430.0) * t
            ly = ey + bend * math.sin(math.pi * t)
            ease = t * t * (3.0 - 2.0 * t)
            lz = (DT + 95.0) + ((water_local + TUBE_EXIT_H) - (DT + 95.0)) * ease
            pts.append((lx, ly, lz))
        slides.append(("tube", pts, mk, nm))
    body_pts = []
    for i in range(19):
        t = i / 18.0
        lx = 430.0 + (2800.0 - 430.0) * t
        ly = 90.0 * math.sin(2.0 * math.pi * t)
        ease = t * t * (3.0 - 2.0 * t)
        lz = (DT + 25.0) + ((water_local + BODY_EXIT_H) - (DT + 25.0)) * ease
        body_pts.append((lx, ly, lz))
    slides.append(("body", body_pts, "slide_sun", "SUNSET CHUTE"))
    for (_kind, pts, _mk, nm) in slides:
        (lx_e, ly_e, _lz_e) = pts[-1]
        if abs(lx_e - POOL_CX) >= (POOL_L / 2.0 - 120.0) or abs(ly_e) >= (POOL_W / 2.0 - 120.0):
            log("skip %s: slide '%s' exit at local (%.0f,%.0f) is not over the pool water"
                % (what, nm, lx_e, ly_e))
            return (False, slide_n0)
    # ---- tower pad, legs, braces, planked deck, rails with entry gaps
    f.box("tower_pad", "stone", 0.0, 0.0, 0.0, PT, 1120.0, 1120.0)
    f.box("tower_pad_cap", "stone_light", 0.0, 0.0, PT - 2.0, PT + 6.0, 1130.0, 1130.0)
    for dx in (-420.0, 420.0):
        for dy in (-420.0, 420.0):
            f.cyl("tower_leg", "steel", dx, dy, 6.0, DT - 10.0, 22.0)
    for frac in (0.25, 0.5, 0.75):
        zc = PT + (DT - PT - 10.0) * frac
        for sy in (-1.0, 1.0):
            f.boxc("tower_brace", "steel", 0.0, sy * 420.0, zc, 840.0, 14.0, 14.0)
        for sx in (-1.0, 1.0):
            f.boxc("tower_brace", "steel", sx * 420.0, 0.0, zc, 14.0, 14.0, 840.0)
    f.box("tower_deck", "steel", 0.0, 0.0, DT - 22.0, DT, 1000.0, 1000.0)
    for i in range(16):
        mat = "stone_light" if (i % 4) else "paver"
        f.box("deck_plank", mat, 0.0, -470.0 + i * 62.7, DT - 2.0, DT + 4.0, 1000.0, 58.0)

    def rail_run(lx0, ly0, lx1, ly1):
        ln = math.hypot(lx1 - lx0, ly1 - ly0)
        if ln < 30.0:
            return
        yawr = math.degrees(math.atan2(ly1 - ly0, lx1 - lx0))
        mx, my = (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0
        for dz, th in ((108.0, 7.0), (58.0, 5.0)):
            f.boxc("deck_rail", "steel", mx, my, DT + 4.0 + dz, ln, th, th, yaw=yawr)
        for (qx, qy) in ((lx0, ly0), (mx, my), (lx1, ly1)):
            f.cyl("deck_rail_post", "steel", qx, qy, DT + 2.0, DT + 114.0, 3.5)

    rail_run(-500.0, -500.0, -500.0, -150.0)   # back (-lx): stubs clear of the stair landing
    rail_run(-500.0, 150.0, -500.0, 500.0)
    rail_run(-500.0, -500.0, 500.0, -500.0)    # -ly side: full
    rail_run(-500.0, 500.0, 500.0, 500.0)      # +ly side: full
    rail_run(500.0, -500.0, 500.0, -430.0)     # front (+lx): stubs clear of the three entries
    rail_run(500.0, -210.0, 500.0, -110.0)
    rail_run(500.0, 110.0, 500.0, 210.0)
    rail_run(500.0, 430.0, 500.0, 500.0)
    foot_lx = stair_flight(f, -500.0, 0.0, DT, foot_gz - pad_bot, width=240.0)
    # ---- the three slides + splash dressing at each exit
    slide_n = slide_n0
    for (kind, pts, mk, nm) in slides:
        slide_n += 1
        if kind == "tube":
            tube_slide(f, pts, mk, nm, slide_n, DT)
        else:
            body_slide(f, pts, mk, nm, slide_n, DT)
        (lx_e, ly_e, _lz_e) = pts[-1]
        wx_e, wy_e = f.world(lx_e, ly_e)
        f.b.ell("splash_foam", "foam", wx_e, wy_e, water_z + 3.0, 150.0, 120.0, 2.5)
        for k, ang in enumerate((200.0, 250.0, 290.0, 340.0)):
            bx = wx_e + 200.0 * math.cos(math.radians(ang))
            by = wy_e + 200.0 * math.sin(math.radians(ang))
            if abs(lx_e + 200.0 * math.cos(math.radians(ang)) - POOL_CX) > (POOL_L / 2.0 - 70.0):
                continue
            if abs(ly_e + 200.0 * math.sin(math.radians(ang))) > (POOL_W / 2.0 - 70.0):
                continue
            f.b.ell("splash_buoy", "slide_coral" if k % 2 else "white", bx, by, water_z + 8.0,
                    22.0, 22.0, 26.0)
        bump("splash rings")
    # ---- splash pool basin ahead of the tower
    pool_gs = [grounds[(POOL_CX - POOL_L / 2.0, -POOL_W / 2.0)], grounds[(POOL_CX - POOL_L / 2.0, POOL_W / 2.0)],
               grounds[(POOL_CX + POOL_L / 2.0, -POOL_W / 2.0)], grounds[(POOL_CX + POOL_L / 2.0, POOL_W / 2.0)]]
    splash_pool(f, water_z, min(pool_gs) - pad_bot - 100.0)
    # ---- lounger decks beside the pool, on their own plinths from the traced ground
    for sgn in (-1.0, 1.0):
        strip_gs = [grounds[(DECK_LX0, sgn * 1400.0)], grounds[(2150.0, sgn * 1400.0)],
                    grounds[(DECK_LX1, sgn * 1400.0)]]
        bot = min(strip_gs) - pad_bot - 100.0
        f.box("lounger_deck", "stone", 2150.0, sgn * DECK_LY, bot, deck_top_local - 6.0, 2200.0, 700.0)
        f.box("lounger_deck_slab", "stone_light", 2150.0, sgn * DECK_LY,
              deck_top_local - 6.0, deck_top_local, 2180.0, 680.0)
        dyaw = 90.0 if sgn < 0 else -90.0    # feet toward the pool, heads away from it
        for i, lx in enumerate((1350.0, 1750.0, 2150.0, 2550.0, 2950.0)):
            cushion = "cushion_white" if i % 2 else "cushion_teal"
            pillow = "pillow_coral" if i % 2 else "cushion_navy"
            lounger(f, lx, sgn * DECK_LY, dyaw, deck_top_local, cushion, pillow)
            if i < 4:
                side_table(f, lx + 200.0, sgn * DECK_LY, deck_top_local, with_lantern=(i % 2 == 0))
            if i in (0, 2):
                umbrella(f, lx + 200.0, sgn * 1240.0, deck_top_local)
    # lifeguard chair on the +ly deck far corner, facing the pool (-ly)
    lifeguard(f, 3020.0, 1150.0, -90.0, deck_top_local)
    planter(f, 1180.0, -1250.0, deck_top_local)
    planter(f, 1180.0, 1250.0, deck_top_local)
    lantern(f, 3180.0, -1250.0, deck_top_local)
    lantern(f, 2600.0, 1250.0, deck_top_local)
    # name board at the stair foot on its own traced ground, text on both faces
    sgz = clear.ground(*f.world(foot_lx - 180.0, -430.0))
    if sgz is None:
        log("%s: no ground at the sign spot, sign skipped" % what)
    else:
        g = f.sub(foot_lx - 180.0, -430.0, 0.0, z=sgz - pad_bot)
        g.box("sign_post", "steel", 0.0, -150.0, 0.0, 294.0, 10.0, 10.0)
        g.box("sign_post", "steel", 0.0, 150.0, 0.0, 294.0, 10.0, 10.0)
        g.box("sign_shoe", "brass", 0.0, 0.0, 178.0, 186.0, 14.0, 366.0)
        g.box("sign_panel", "dark_panel", 0.0, 0.0, 184.0, 294.0, 12.0, 360.0)
        g.text("sign_a", "TIDAL TOWER PARK", 8.0, 0.0, 242.0, 22.0, (255, 238, 205), yaw=0.0)
        g.text("sign_b", "TIDAL TOWER PARK", -8.0, 0.0, 242.0, 22.0, (255, 238, 205), yaw=180.0)
    f.light("deck_light", 0.0, 0.0, DT + 260.0, 320.0, 1200.0)
    wx_s, wy_s = f.world(POOL_CX, 0.0)
    f.b.light("splash_light", wx_s, wy_s, water_z + 260.0, 280.0, 1100.0)
    clear.claim(qx0, qx1, qy0, qy1, pad_bot - 120.0, z_hi)
    log("%s: built; deck %.0f cm over the pad, stairs to the deck, %d loungers"
        % (what, TOWER_H, COUNT.get("loungers", 0)))
    return (True, slide_n)


def write_rides():
    """Write the slide centrelines for job 290's ride system (the rideable handover)."""
    if not RIDES:
        log("rides: none built, no json written")
        return
    os.makedirs(RIDES_DIR, exist_ok=True)
    for label, js in RIDES:
        path = os.path.join(RIDES_DIR, label + ".json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(js, fh, indent=1)
        log("ride json: %s (%s, %d points, width %.0f)" % (path, js["kind"], len(js["points"]), js["width"]))


def _destroy_labels(labels):
    wanted = set(labels)
    for a in ea.get_all_level_actors():
        if a.get_actor_label() in wanted:
            ea.destroy_actor(a)


def run():
    global WORLD
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    make_materials()              # before anything is destroyed: a failure stops the run intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    _USED_LABELS.clear()
    log("removed %d old %s* actors (no other actor touched)" % (len(gone), P))
    clear = CC.Clearance(own_prefix=P, log=log)
    _CLEAR[0] = clear
    blocks = DP.theme_blocks("resort")
    log("district 'resort': %d blocks: %s" % (len(blocks), ", ".join(sorted(blocks))))
    spots = gen_spots(clear, blocks)
    log("%d candidate lagoon-resort spots" % len(spots))
    if not spots:
        log("no buildable spot in the resort blocks: nothing built")
        return
    batch = Batch()
    made = 0
    slide_n = 0
    for (cx, cy, yaw, block, _r) in spots:
        if made >= 1:
            break
        local = Batch()
        rides_before = len(RIDES)
        marks_before = len(RIDE_MARKS)
        counts_before = dict(COUNT)
        try:
            ok, slide_n = build_park(local, clear, cx, cy, yaw, block, slide_n)
        except Exception as e:  # noqa: BLE001
            log("FAILED park at (%.0f,%.0f): %s\n%s" % (cx, cy, e, traceback.format_exc()[-1500:]))
            SKIPPED.append("park at (%.0f,%.0f) (error)" % (cx, cy))
            _destroy_labels(RIDE_MARKS[marks_before:])
            del RIDE_MARKS[marks_before:]
            del RIDES[rides_before:]
            COUNT.clear()
            COUNT.update(counts_before)
            continue
        if not ok:
            _destroy_labels(RIDE_MARKS[marks_before:])
            del RIDE_MARKS[marks_before:]
            del RIDES[rides_before:]
            COUNT.clear()
            COUNT.update(counts_before)
            continue
        batch.merge(local)
        made += 1
    batch.flush()
    try:
        write_rides()
    except Exception as e:  # noqa: BLE001
        log("FAILED writing ride json: %s\n%s" % (e, traceback.format_exc()[-1500:]))
        SKIPPED.append("ride json (error)")
    log("placed: " + (", ".join("%s %d" % (k, v) for k, v in sorted(COUNT.items())) or "none"))
    log("parks built: %d of 1; slides: %d; ride jsons: %d" % (made, len(RIDES), len(RIDES)))
    log("skipped: " + (", ".join(SKIPPED) or "none") + "; spots not clear: %d" % clear.skipped)
    log("nothing hidden, no existing actor moved or removed; only %s* actors from the previous run destroyed" % P)


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2600:])
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG) + "\n")
except Exception:  # noqa: BLE001
    pass
