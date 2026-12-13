"""par_bike_trails (SWARM.md job 568, label prefix pbtx_, folder City/Paradise/BikeTrails):

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"
Job row, word for word: "Bike and scooter trails along the shoreline and the River Walk: a coloured
path, rental racks, water stops, rest benches, lights | pbtx_ | City/Paradise/BikeTrails |  | open"

Governing rules (SWARM.md "Utopia nights out (550-569, Dec 13)"): still Ryan's utopia rule, in new
places only. Additions only, your own prefix and folder, `city_clear.Clearance` before every piece,
stand on `clear.ground(x, y)`, and where that finds nothing usable, skip the spot and log it.
Invented names, no people, no real brands, no browns on furniture. Never build on Ryan's tower or
inside another job's footprint; skip and log instead. Every RULES.md pass holds (bug pass, cleanup
pass, photoreal bar, cross-check by another AI family). No final pass.

What it builds (up to four trail runs, each a whole run or nothing; a run that finds no ground is
logged and skipped, and the script ends cleanly with what fit):
  - HARBOURLINE NORTH / HARBOURLINE MEADOW: two shoreline runs along the bay's west shore (east
    of the bayfront park, heading north), each up to ~190 m of trail, planned step by step with
    ground traces so the ribbon follows dry, level, otherwise-empty ground and stops at anything
    built, wet, steep or missing.
  - RIVERLOOP WEST / RIVERLOOP COVE: two street-level runs flanking the River Walk ring (offset
    4300 cm outside the loop centreline, past the outer plots), at street level only, every point
    refused when `rw_keepout` says it is inside the dig, the plots or the road-bridge box.
Each run, where its steps land:
  - a coloured path: a pale concrete base ribbon with joints, a matte green lane on top, white
    edge lines and centre dashes (never coplanar with each other or the ground);
  - bollard path lamps alternating sides (emissive caps everywhere, a real shadowless point
    light on every fifth);
  - rest areas every fourth step: two slat benches, a planter, a cream umbrella;
  - a drinking-water stop every sixth step: steel post, stone basin with water, bubbler, drain
    grate, a lit WATER sign;
  - small green BIKE route markers facing the riders;
  - a rental hub at the run start (where 4+ steps landed and a 15 x 10 m side pad is clear):
    a lit totem with the run's invented name and HIRE line, an A-frame rack with five rental
    bikes in bright Traffic paints, two kick scooters, and a repair post.
Every piece is instanced (one ISM actor per part); point lights cast no shadows and are capped at
16 for the run, the rest of the glow is emissive. Existing materials only, first choice first,
every path checked under unreal/Content/ on this branch; a missing one stops the run before
anything is destroyed.

Where (found at run time, nothing guessed in advance): shoreline runs probe dry ground above the
bay surface inside their bounds; River Walk runs probe street-level ground round the ring and
refuse keep-out points. Every candidate is refused when a trace is wet, a road, a roof or
furniture, when the ground varies too much, when city_clear disagrees with the scan, or when
Clearance.is_clear fails (that is what keeps every earlier paradise and hangout job's pieces, the
rw_ builds, lanes, doors, stairs and the tram clear: one scan covers all non-pbtx_ actors).
Claimed boxes keep later steps, furniture and runs off earlier ones.

Safety: the only actors ever destroyed are pbtx_* from a previous run of this script (destroyed
after every material has loaded, so a missing asset leaves the old build intact). Nothing existing
is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_bike_trails.py"
Log: par_bike_trails.txt next to this script. Safe to re-run (destroys only pbtx_* first).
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
import district_plan as DP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pbtx_"
FOLDER = "City/Paradise/BikeTrails"

SF = "/Game/City/Storefronts/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"
TR = "/Game/City/Traffic/"
FU = "/Game/City/Furniture/"

# Existing materials only, first choice first. A key with nothing loadable stops the run before
# anything is destroyed (RULES checklist item 8). Every path below was verified under
# unreal/Content/ on this branch.
MATS = {
    "lane_green": [FU + "M_Furn_Green", TR + "M_Traf_Paint_verde"],
    "line_white": [SG + "M_SGN_ReflWhite", PL + "M_PLZ_White"],
    "base": [PL + "M_PLZ_Concrete", PL + "M_PLZ_Stone"],
    "kerb": [PL + "M_PLZ_StoneDark", PL + "M_PLZ_Concrete"],
    "stone": [PL + "M_PLZ_Stone", PL + "M_PLZ_Concrete"],
    "white": [FU + "M_Furn_White", PL + "M_PLZ_White"],
    "black": [PL + "M_PLZ_Black", FU + "M_Furn_Black"],
    "darkmetal": [FU + "M_Furn_DarkMetal", PL + "M_PLZ_DarkMetal"],
    "steel": [PL + "M_PLZ_Steel", FU + "M_Furn_Metal"],
    "chrome": [TR + "M_Traf_Chrome", PL + "M_PLZ_Steel"],
    "glass": [FU + "M_Furn_Glass", TR + "M_Traf_Glass"],
    "panel": [SG + "M_SGN_PanelWhite", PL + "M_PLZ_White"],
    "paneldark": [SG + "M_SGN_Panel", SG + "M_SGN_Black"],
    "alu": [SG + "M_SGN_Galvanised", SG + "M_SGN_Metal"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "glow_green": [SG + "M_SGN_GlowGreen", SG + "M_SGN_GlowWarm"],
    "water": [PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "soil": [FU + "M_Furn_Soil", PL + "M_PLZ_Soil"],
    "shrub": [PL + "M_PLZ_Shrub", PL + "M_PLZ_LeafB"],
    "leaf": [PL + "M_PLZ_LeafA", PL + "M_PLZ_LeafC"],
    "umb_cream": [LX + "M_Lifex_UmbCream", PL + "M_PLZ_White"],
    "tyre": [LX + "M_Lifex_Black", PL + "M_PLZ_Black"],
    "frame_red": [TR + "M_Traf_Paint_red", TR + "M_Traf_Paint_rosso"],
    "frame_blue": [TR + "M_Traf_Paint_blue", TR + "M_Traf_Paint_navy"],
    "frame_green": [TR + "M_Traf_Paint_green", TR + "M_Traf_Paint_verde"],
    "frame_sand": [TR + "M_Traf_Paint_sand", TR + "M_Traf_Paint_perla"],
    "frame_white": [TR + "M_Traf_Paint_argento", FU + "M_Furn_White"],
}

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

STEP = 1200.0          # one ribbon segment every 12 m
LANE_W = 340.0         # green lane width
BASE_W = 400.0         # concrete base width (a pale shoulder each side of the lane)
SLAB_LEN = STEP - 40.0  # 20 cm joints between segments double as expansion gaps
MARGIN = 40.0          # clearance margin round a segment box
MAX_SPREAD = 70.0      # max ground spread under one segment, else the step is skipped
CLAIM_H = 300.0        # height claimed over the lane (a rider with an arm up)
BAY_WATER_Z = -3750.0  # bay surface (tower_city_bay.py / RULES.md)
STREET_Z = DP.G        # street level round the River Walk, -3800
MAX_LIGHTS = 16

FRAME_PAINTS = ("frame_red", "frame_blue", "frame_green", "frame_sand", "frame_white")

# (name, kind, start/arc, bounds, max steps)
RUNS = [
    {"name": "HARBOURLINE NORTH", "kind": "shore", "sx": 5050.0, "sy": -11800.0, "yaw": 90.0,
     "steps": 16, "bx": (3800.0, 5950.0), "by": (-12100.0, -1500.0)},
    {"name": "HARBOURLINE MEADOW", "kind": "shore", "sx": 4600.0, "sy": -6000.0, "yaw": 90.0,
     "steps": 14, "bx": (3400.0, 5950.0), "by": (-6500.0, 1500.0)},
    {"name": "RIVERLOOP WEST", "kind": "rw", "t0": 185.0, "t1": 265.0, "dt": 5.3,
     "off": 4300.0},
    {"name": "RIVERLOOP COVE", "kind": "rw", "t0": 295.0, "t1": 375.0, "dt": 5.3,
     "off": 4300.0},
]

NAMES_HIRE = "BIKE + SCOOTER HIRE"


def log(msg):
    LOG.append(str(msg))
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
                    log(f"material {key}: first choice missing, using {path}")
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)  # first: a failure below still leaves a pbtx_ actor to clean up
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                             new_class=unreal.InstancedStaticMeshComponent,
                                                             blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.k2_find_subobject_data_from_handle(handle)
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:  # Map Check: ISM use flagged on the base material
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    return a


NO_SHADOW = ("glow", "bulb", "line_white", "water", "glass", "umb_cream", "sign", "menu", "panel")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A run builds into its own Batch, merged only if
    its spot checks out, so a failed run leaves nothing behind."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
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

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        if len(self.lights) >= MAX_LIGHTS:
            return
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def count(self):
        return sum(len(ts) for ts in self.q.values())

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


_USED_LABELS = set()


def uniq(label):
    """A label that is unique in the run (a re-run destroys all pbtx_ actors first, so per-run is enough)."""
    n, k = label, 2
    while n in _USED_LABELS:
        n = f"{label}_{k}"
        k += 1
    _USED_LABELS.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the outward normal)."""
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


class Frame:
    """A local frame: lx forward, ly left, z up from oz.
    box() takes lx, ly, z0 (bottom), z1 (top), sx (along x), sy (along y)."""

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
        """A cylinder centred at (lx, ly, zc); pitch -90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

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


def tube(f, label, mk, ax, az, bx, bz, ly, r):
    """A thin tube between two points in the frame's x-z plane (a bike frame tube, a rail)."""
    dx, dz = bx - ax, bz - az
    ln = math.hypot(dx, dz)
    if ln < 1.0 or r < 0.3:
        return
    pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
    f.rod(label, mk, (ax + bx) / 2.0, ly, (az + bz) / 2.0, ln, r, pitch=pitch)


# ------------------------------------------------------------------ ground probes
GROUND_WORDS = ("deck", "paving", "pave", "sand", "lawn", "court", "plinth", "pad", "lot", "ground",
                "landscape", "terrain", "walk", "plaza", "floor", "slab", "boardwalk", "stone",
                "marble", "inlay", "grass", "gravel", "shore", "beach", "soil", "promenade", "path")
BLOCK_WORDS = ("water", "pool", "lagoon", "lake", "roof", "podium", "glass", "umb", "cabana", "canopy",
               "pergola", "wall", "rail", "sign", "house", "rt_deck", "htl_", "villa", "sofa", "chair",
               "lounger", "daybed", "table", "bench", "fire", "fountain", "lamp", "stool", "dj_",
               "curtain", "cushion", "pillow", "towel", "palm", "frond", "tree", "leaf", "shrub",
               "hedge", "bush", "flower", "topiary", "bar_counter", "bar_top", "bar_back", "counter",
               "road", "street", "avenue", "asphalt", "kerb", "curb", "lane", "junction", "crossing",
               "tram", "car_", "veh_", "rsrl", P)


def is_dry(label):
    """True when a traced hit names a surface a trail may cross (never water, a road, a roof or furniture)."""
    if label == "landscape":
        return True
    low = label.lower()
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in GROUND_WORDS)


_world = [None]


def trace_point(x, y, ignore):
    """(z, actor label) of the first hit straight down at (x, y), past HLOD stand-ins; (None, '') on no hit."""
    if _world[0] is None:
        _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(
            _world[0],
            unreal.Vector(x, y, 60000.0), unreal.Vector(x, y, -20000.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
            unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label()
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        if actor is not None and actor.get_class().get_name().startswith("Landscape"):
            return t[5].z, "landscape"
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


# ------------------------------------------------------------------ small builders
def bollard(f, rng, lx, ly, z0, with_light, tag):
    """A low path bollard: dark post, brass collar, warm emissive cap; optionally a real light."""
    f.cyl("bol_base", "darkmetal", lx, ly, z0 - 2.0, z0 + 10.0, 10.0)
    f.cyl("bol_post", "darkmetal", lx, ly, z0 + 8.0, z0 + 88.0, 7.0)
    f.cyl("bol_collar", "alu", lx, ly, z0 + 84.0, z0 + 90.0, 8.0)
    f.cyl("bol_cap", "glow_warm", lx, ly, z0 + 88.0, z0 + 102.0, 8.5)
    if with_light:
        f.light("bol_light_%s" % tag, lx, ly, z0 + 110.0, 800.0, 1600.0)
    bump("bollards")


def bench(f, rng, lx, ly, z0, yaw):
    """A slat bench (white slats, dark frames), facing +x of its own turn; sits on its own pad."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("bench_pad", "stone", 0.0, 0.0, -30.0, 2.0, 130.0, 230.0)
    for k in range(3):
        bf.box("bench_slat", "white", -15.0 + k * 15.0, 0.0, 44.0, 48.0, 13.0, 180.0)
    for k in range(2):
        bf.box("bench_back", "white", -24.0 - k * 2.0, 0.0, 64.0 + k * 19.0, 78.0 + k * 19.0,
               7.0, 180.0, yaw=0.0, pitch=-8.0)
    for side in (-80.0, 80.0):
        bf.box("bench_leg", "darkmetal", 10.0, side, 2.0, 46.0, 8.0, 8.0)
        bf.box("bench_leg", "darkmetal", -18.0, side, 2.0, 46.0, 8.0, 8.0)
        bf.box("bench_rail", "darkmetal", -4.0, side, 40.0, 46.0, 56.0, 6.0)
        bf.box("bench_back_post", "darkmetal", -24.0, side, 44.0, 108.0, 6.0, 6.0)
    bump("benches")


def planter(f, rng, lx, ly, z0):
    """A stone planter with soil and leafy shrubs (no browns: grey stone, green planting)."""
    pf = f.sub(lx, ly, rng.uniform(0.0, 360.0), z0)
    pf.box("plant_box", "stone", 0.0, 0.0, 0.0, 52.0, 130.0, 64.0)
    pf.box("plant_rim", "kerb", 0.0, 0.0, 52.0, 58.0, 138.0, 72.0)
    pf.box("plant_soil", "soil", 0.0, 0.0, 46.0, 52.0, 118.0, 52.0)
    for k in range(3):
        ox = -36.0 + k * 36.0 + rng.uniform(-6.0, 6.0)
        pf.ell("plant_shrub", "shrub", ox, rng.uniform(-10.0, 10.0), 78.0,
               rng.uniform(20.0, 30.0), rng.uniform(18.0, 26.0), rng.uniform(22.0, 34.0))
    pf.ell("plant_leaf", "leaf", 30.0, 12.0, 66.0, 16.0, 14.0, 12.0)
    bump("planters")


def umbrella(f, rng, lx, ly, z0):
    """A cream shade umbrella on a steel pole with a finial."""
    f.cyl("umb_pole", "steel", lx, ly, z0 - 2.0, z0 + 248.0, 3.5)
    f.cyl("umb_foot", "darkmetal", lx, ly, z0 - 2.0, z0 + 8.0, 16.0)
    f.cone("umb_top", "umb_cream", lx, ly, z0 + 238.0, z0 + 318.0, 150.0)
    f.cyl("umb_fin", "darkmetal", lx, ly, z0 + 316.0, z0 + 332.0, 2.5)
    bump("umbrellas")


def water_stop(f, rng, lx, ly, z0, yaw, tag):
    """A drinking-water stop: steel post, stone basin with water, chrome bubbler, drain, lit sign."""
    wf = f.sub(lx, ly, yaw, z0)
    wf.box("ws_pad", "stone", 0.0, 0.0, -30.0, 2.0, 200.0, 170.0)
    wf.box("ws_post", "steel", -60.0, 0.0, 2.0, 122.0, 18.0, 18.0)
    wf.box("ws_sign_panel", "glow_green", -60.0, 0.0, 96.0, 116.0, 4.0, 60.0)
    wf.cyl("ws_basin_out", "stone", 30.0, 0.0, 2.0, 24.0, 34.0)
    wf.cyl("ws_basin_in", "paneldark", 30.0, 0.0, 14.0, 24.0, 27.0)
    wf.cyl("ws_water", "water", 30.0, 0.0, 18.0, 22.0, 26.0)
    wf.cyl("ws_bubbler", "chrome", 30.0, 0.0, 22.0, 34.0, 4.0)
    wf.ell("ws_drop", "water", 30.0, 0.0, 40.0, 2.5, 2.5, 6.0)
    wf.box("ws_button", "chrome", -49.0, 0.0, 60.0, 70.0, 3.0, 10.0)
    wf.box("ws_drain", "paneldark", 30.0, 52.0, 2.0, 4.0, 44.0, 30.0)
    wf.text("ws_sign_%s" % tag, "WATER", -63.0, 0.0, 132.0, 20.0, (235, 245, 255), yaw=180.0)
    bump("water stops")


def route_marker(f, lx, ly, z0, yaw, tag):
    """A small green BIKE route marker facing the oncoming riders."""
    mf = f.sub(lx, ly, yaw, z0)
    mf.box("mk_post", "darkmetal", 0.0, 0.0, 0.0, 150.0, 8.0, 8.0)
    mf.box("mk_panel", "lane_green", 0.0, 0.0, 108.0, 148.0, 4.0, 62.0)
    mf.text("mk_sign_%s" % tag, "BIKE", 3.0, 0.0, 128.0, 16.0, (255, 255, 255), yaw=0.0)
    bump("route markers")


def bike(f, rng, lx, ly, z0, yaw, paint):
    """A rental bike standing on its kickstand, facing local +x of its own turn."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.rod("bike_tyre_f", "tyre", 58.0, 0.0, 34.0, 5.0, 34.0, roll=90.0)
    bf.rod("bike_tyre_r", "tyre", -58.0, 0.0, 34.0, 5.0, 34.0, roll=90.0)
    bf.rod("bike_rim_f", "steel", 58.0, 0.0, 34.0, 6.0, 21.0, roll=90.0)
    bf.rod("bike_rim_r", "steel", -58.0, 0.0, 34.0, 6.0, 21.0, roll=90.0)
    bf.rod("bike_hub_f", "darkmetal", 58.0, 0.0, 34.0, 10.0, 4.0, roll=90.0)
    bf.rod("bike_hub_r", "darkmetal", -58.0, 0.0, 34.0, 10.0, 4.0, roll=90.0)
    for side in (-6.0, 6.0):
        tube(bf, "bike_stay", paint, -58.0, 34.0, -8.0, 40.0, side, 1.8)
        tube(bf, "bike_stay", paint, -38.0, 102.0, -58.0, 34.0, side, 1.8)
    tube(bf, "bike_frame", paint, -8.0, 40.0, 48.0, 100.0, 0.0, 2.6)
    tube(bf, "bike_frame", paint, -8.0, 40.0, -38.0, 106.0, 0.0, 2.6)
    tube(bf, "bike_frame", paint, -38.0, 106.0, 48.0, 100.0, 0.0, 2.4)
    tube(bf, "bike_frame", paint, 42.0, 86.0, 52.0, 114.0, 0.0, 3.0)
    tube(bf, "bike_fork", "darkmetal", 44.0, 88.0, 58.0, 34.0, 0.0, 2.2)
    tube(bf, "bike_stem", "darkmetal", 50.0, 106.0, 54.0, 126.0, 0.0, 2.2)
    bf.rod("bike_bar", "darkmetal", 54.0, 0.0, 126.0, 46.0, 2.2, roll=90.0)
    bf.rod("bike_grip", "tyre", 54.0, 19.0, 126.0, 9.0, 3.0, roll=90.0)
    bf.rod("bike_grip", "tyre", 54.0, -19.0, 126.0, 9.0, 3.0, roll=90.0)
    bf.box("bike_seat", "tyre", -40.0, 0.0, 108.0, 115.0, 26.0, 10.0)
    bf.rod("bike_ring", "darkmetal", -8.0, 6.0, 40.0, 3.0, 11.0, roll=90.0)
    tube(bf, "bike_stand", "darkmetal", -16.0, 32.0, -30.0, 2.0, 7.0, 1.6)
    bump("bikes")


def scooter(f, rng, lx, ly, z0, yaw, paint):
    """A kick scooter: deck, two small wheels, stem and bar."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("scoot_deck", paint, 0.0, 0.0, 10.0, 16.0, 112.0, 20.0)
    sf.box("scoot_grip", "tyre", 0.0, 0.0, 16.0, 17.5, 100.0, 18.0)
    for wx in (-44.0, 44.0):
        sf.rod("scoot_wheel", "tyre", wx, 0.0, 11.0, 6.0, 11.0, roll=90.0)
        sf.rod("scoot_hub", "steel", wx, 0.0, 11.0, 8.0, 3.0, roll=90.0)
    tube(sf, "scoot_stem", "darkmetal", 38.0, 16.0, 50.0, 102.0, 0.0, 2.4)
    sf.rod("scoot_bar", "darkmetal", 50.0, 0.0, 102.0, 42.0, 2.2, roll=90.0)
    sf.rod("scoot_grip", "tyre", 50.0, 18.0, 102.0, 7.0, 3.0, roll=90.0)
    sf.rod("scoot_grip", "tyre", 50.0, -18.0, 102.0, 7.0, 3.0, roll=90.0)
    bump("scooters")


def hub_totem(f, rng, lx, ly, z0, yaw, name, tag):
    """The rental hub totem: posts, a glowing name board, the HIRE line and a map panel.

    Faces are layered 0.5+ cm proud of each other (board, then map, then paint, then text)
    so no two surfaces are coplanar; all text faces +x of the totem, toward the trail."""
    tf = f.sub(lx, ly, yaw, z0)
    for side in (-90.0, 90.0):
        tf.box("hub_post", "darkmetal", 0.0, side, 0.0, 250.0, 10.0, 10.0)
        tf.box("hub_foot", "darkmetal", 0.0, side, 0.0, 10.0, 44.0, 44.0)
    tf.box("hub_board", "paneldark", 0.0, 0.0, 120.0, 250.0, 8.0, 200.0)
    tf.box("hub_stripe", "lane_green", 0.0, 0.0, 206.0, 218.0, 9.0, 200.0)
    tf.box("hub_map", "panel", 0.0, 0.0, 140.0, 196.0, 10.0, 150.0)
    tf.box("hub_map_park", "lane_green", 2.5, -30.0, 150.0, 186.0, 6.0, 60.0)
    tf.box("hub_map_water", "glass", 2.5, 45.0, 150.0, 186.0, 6.0, 40.0)
    tf.box("hub_map_you", "glow_green", 0.0, 0.0, 158.0, 178.0, 12.0, 12.0)
    tf.text("hub_name_%s" % tag, name, 6.0, 0.0, 226.0, 44.0, (255, 255, 255), yaw=0.0)
    tf.text("hub_hire_%s" % tag, NAMES_HIRE, 6.5, 0.0, 134.0, 26.0, (255, 214, 150), yaw=0.0)
    tf.light("hub_light_%s" % tag, 0.0, 0.0, 270.0, 1200.0, 2500.0)
    bump("hub totems")


def build_hub(b, clear, rng, name, hx, hy, hyaw, gz):
    """A rental hub on a side pad: totem, an A-frame rack with five bikes, two scooters, a
    repair post. The pad is levelled from its corners (never floats, never buries the bikes);
    the pad box is checked and claimed; False when the spot is not clear."""
    x0, x1, y0, y1 = rect_bounds(hx, hy, 1600.0, 1100.0, hyaw)
    zs = []
    for ox, oy in ((0.0, 0.0), (-700.0, -450.0), (700.0, -450.0),
                   (-700.0, 450.0), (700.0, 450.0)):
        wx, wy = rel(hx, hy, hyaw, ox, oy)
        z = clear.ground(wx, wy)
        if z is None:
            log(f"hub {name}: no ground under the pad corner")
            return False
        zs.append(z)
    if max(zs) - min(zs) > 150.0:
        log(f"hub {name}: pad ground varies {max(zs) - min(zs):.0f} cm")
        return False
    pad_top = max(zs) + 2.0
    f = Frame(b, hx, hy, pad_top, hyaw)
    if not clear.is_clear(x0, x1, y0, y1, min(zs) - 40.0, pad_top + 320.0, margin=30.0,
                          what=f"{name} hub"):
        return False
    clear.claim(x0, x1, y0, y1, min(zs) - 40.0, pad_top + 320.0)
    f.box("hub_pad", "stone", 0.0, 0.0, min(zs) - 30.0 - pad_top, 0.0, 1600.0, 1100.0)
    f.box("hub_pad_edge", "kerb", 0.0, 552.0, min(zs) - 30.0 - pad_top, 2.0, 1600.0, 12.0)
    f.box("hub_pad_edge", "kerb", 0.0, -552.0, min(zs) - 30.0 - pad_top, 2.0, 1600.0, 12.0)
    hub_totem(f, rng, -550.0, 0.0, 0.0, 0.0, name, name.replace(" ", "").lower())
    for k in range(5):
        ly = -140.0 + k * 70.0
        for tside in (-12.0, 12.0):  # a wheel trough the bike stands in, either side of the wheels
            f.box("rack_trough", "steel", 250.0, ly + tside, 0.0, 8.0, 150.0, 4.0)
        f.box("rack_post", "darkmetal", 250.0, ly - 16.0, 0.0, 82.0, 5.0, 5.0)
        f.box("rack_post", "darkmetal", 250.0, ly + 16.0, 0.0, 82.0, 5.0, 5.0)
        f.box("rack_top", "darkmetal", 250.0, ly, 80.0, 85.0, 5.0, 37.0)
        bike(f, rng, 250.0, ly, 0.0, 0.0, FRAME_PAINTS[k % len(FRAME_PAINTS)])
    scooter(f, rng, 480.0, -80.0, 0.0, 90.0, "frame_blue")
    scooter(f, rng, 480.0, 80.0, 0.0, 90.0, "frame_red")
    f.box("fix_post", "darkmetal", 620.0, -380.0, 0.0, 130.0, 10.0, 10.0)
    f.box("fix_head", "steel", 620.0, -380.0, 130.0, 142.0, 30.0, 12.0)
    f.cyl("fix_pump", "steel", 620.0, -340.0, 0.0, 90.0, 4.0)
    log(f"hub: {name} rental hub with 5 bikes, 2 scooters at ({hx:.0f}, {hy:.0f})")
    bump("rental hubs")
    return True


# ------------------------------------------------------------------ run planning
# Fallback boxes when rw_keepout.py is missing (same ground it guards: the dig site and the
# road-bridge box). Shore runs live outside both; River Walk runs are refused without the helper.
RW_SITE_FALLBACK = (-3290.0, 20000.0, -40000.0, -12400.0)
BRIDGE_FALLBACK = (5800.0, 11200.0, -12200.0, -10000.0)


def keepout(x, y):
    """True when the River Walk keep-out covers x, y (missing helper fails safe: refuse)."""
    if RWK is None:
        r, b = RW_SITE_FALLBACK, BRIDGE_FALLBACK
        return (r[0] <= x <= r[1] and r[2] <= y <= r[3]) or (b[0] <= x <= b[1] and b[2] <= y <= b[3])
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return True


def probe_ok(clear, x, y, z_lo, z_hi, what):
    """Ground at x, y: traced, dry, inside the run's level band, and agreeing with city_clear."""
    z, label = trace_point(x, y, [])
    if z is None:
        return None, "no ground"
    if not (z_lo <= z <= z_hi):
        return None, f"off level ({label} z {z:.0f})"
    if not is_dry(label):
        return None, f"not a trail surface ({label})"
    gz = clear.ground(x, y)
    if gz is None or abs(gz - z) > 80.0:
        return None, "city_clear disagrees"
    if keepout(x, y):
        return None, "River Walk keep-out"
    if what == "shore" and x > 6400.0:
        return None, "too close to the water rect"
    return z, None


def plan_step(clear, kind, cx, cy, yaw, z_lo, z_hi):
    """One 12 m step: try the centre line, then lateral jogs; returns the step dict or (None, reason)."""
    for jog in (0.0, 130.0, -130.0, 260.0, -260.0):
        nx = cx + math.cos(math.radians(yaw + 90.0)) * jog
        ny = cy + math.sin(math.radians(yaw + 90.0)) * jog
        ex = nx + math.cos(math.radians(yaw)) * STEP
        ey = ny + math.sin(math.radians(yaw)) * STEP
        pts = [(nx, ny), ((nx + ex) / 2.0, (ny + ey) / 2.0), (ex, ey),
               rel(nx, ny, yaw, STEP / 2.0, LANE_W / 2.0 + 30.0),
               rel(nx, ny, yaw, STEP / 2.0, -LANE_W / 2.0 - 30.0)]
        zs = []
        bad = None
        for px, py in pts:
            z, why = probe_ok(clear, px, py, z_lo, z_hi, kind)
            if z is None:
                bad = why
                break
            zs.append(z)
        if bad is not None:
            if jog == -260.0:
                return None, bad
            continue
        if max(zs) - min(zs) > MAX_SPREAD:
            if jog == -260.0:
                return None, f"ground varies {max(zs) - min(zs):.0f} cm"
            continue
        x0, x1, y0, y1 = rect_bounds((nx + ex) / 2.0, (ny + ey) / 2.0, STEP, BASE_W + 80.0, yaw)
        why = clear.blocked_by(x0, x1, y0, y1, min(zs) - 30.0, max(zs) + CLAIM_H, margin=MARGIN)
        if why:
            if jog == -260.0:
                return None, f"blocked ({why})"
            continue
        return {"x": nx, "y": ny, "ex": ex, "ey": ey, "yaw": yaw, "jog": jog,
                "zs": zs, "ztop": max(zs) + 2.0}, None
    return None, "no line"


def plan_shore_run(clear, spec, tally):
    """Walk north from the start; stop after three missed steps in a row."""
    steps = []
    cx, cy, yaw = spec["sx"], spec["sy"], spec["yaw"]
    misses = 0
    for _ in range(spec["steps"]):
        got, why = plan_step(clear, "shore", cx, cy, yaw, -3950.0, -3600.0)
        if got is None:
            tally[why] = tally.get(why, 0) + 1
            misses += 1
            if misses >= 3:
                break
            cx += math.cos(math.radians(yaw)) * STEP
            cy += math.sin(math.radians(yaw)) * STEP
            continue
        misses = 0
        if not (spec["bx"][0] <= got["ex"] <= spec["bx"][1]
                and spec["by"][0] <= got["ey"] <= spec["by"][1]):
            tally["out of bounds"] = tally.get("out of bounds", 0) + 1
            break
        steps.append(got)
        cx, cy = got["ex"], got["ey"]
    return steps


def plan_rw_run(clear, spec, tally):
    """Walk the ring arc at the spec offset, chaining end to end like the shore runs (so the
    ribbon butts joint to joint). The heading comes from the ring tangent at the advancing angle;
    every point is keep-out checked and street level only."""
    steps = []
    a, b = DP.ring(spec["off"])
    th = spec["t0"]
    t = math.radians(th)
    cx, cy = DP.LOOP_C[0] + a * math.cos(t), DP.LOOP_C[1] + b * math.sin(t)
    misses = 0
    while th <= spec["t1"]:
        t = math.radians(th)
        yaw = math.degrees(math.atan2(b * math.cos(t), -a * math.sin(t)))
        got, why = plan_step(clear, "rw", cx, cy, yaw, STREET_Z - 300.0, STREET_Z + 300.0)
        if got is None:
            tally[why] = tally.get(why, 0) + 1
            misses += 1
            if misses >= 3:
                break
            cx += math.cos(math.radians(yaw)) * STEP
            cy += math.sin(math.radians(yaw)) * STEP
            th += spec["dt"]
            continue
        misses = 0
        steps.append(got)
        cx, cy = got["ex"], got["ey"]
        th += spec["dt"]
    return steps


# ------------------------------------------------------------------ run building
def build_segment(b, clear, rng, seg, idx, run_tag):
    """The ribbon of one planned step, then its furniture. Claims as it goes."""
    cx, cy, ex, ey, yaw = seg["x"], seg["y"], seg["ex"], seg["ey"], seg["yaw"]
    mx, my = (cx + ex) / 2.0, (cy + ey) / 2.0
    f = Frame(b, mx, my, seg["ztop"], yaw)
    x0, x1, y0, y1 = rect_bounds(mx, my, STEP, BASE_W + 80.0, yaw)
    clear.claim(x0, x1, y0, y1, min(seg["zs"]) - 30.0, max(seg["zs"]) + CLAIM_H)
    zbase = min(seg["zs"]) - 12.0 - seg["ztop"]  # skirt down past the lowest sample: never floats
    f.box("trail_base", "base", 0.0, 0.0, zbase, 0.0, SLAB_LEN, BASE_W)
    f.box("trail_base_edge", "kerb", 0.0, BASE_W / 2.0 + 3.0, zbase, 0.0, SLAB_LEN, 6.0)
    f.box("trail_base_edge", "kerb", 0.0, -BASE_W / 2.0 - 3.0, zbase, 0.0, SLAB_LEN, 6.0)
    f.box("trail_lane", "lane_green", 0.0, 0.0, 0.0, 3.5, SLAB_LEN, LANE_W)
    for side in (-1.0, 1.0):
        f.box("trail_edge", "line_white", 0.0, side * (LANE_W / 2.0 - 9.0), 3.5, 4.7,
              SLAB_LEN - 60.0, 14.0)
    for k in (-1.0, 1.0):
        f.box("trail_dash", "line_white", k * SLAB_LEN / 4.0, 0.0, 3.5, 4.7, 130.0, 12.0)
    bump("segments")
    tag = f"{run_tag}_{idx}"
    side = 1.0 if idx % 2 == 0 else -1.0
    bx, by = rel(mx, my, yaw, 0.0, side * (BASE_W / 2.0 + 110.0))
    gz = clear.ground(bx, by)
    if gz is not None and abs(gz - seg["ztop"]) <= 60.0 and clear.is_clear(
            bx - 40.0, bx + 40.0, by - 40.0, by + 40.0, gz - 10.0, gz + 130.0,
            margin=10.0, what=f"bollard {tag}"):
        clear.claim(bx - 40.0, bx + 40.0, by - 40.0, by + 40.0, gz - 10.0, gz + 130.0)
        bf = Frame(b, bx, by, gz, yaw)
        bollard(bf, rng, 0.0, 0.0, 0.0, idx % 5 == 2, tag)
    else:
        SKIPPED.append(f"bollard {tag}")
    if idx % 4 == 3:
        rx, ry = rel(mx, my, yaw, 0.0, -side * (BASE_W / 2.0 + 500.0))
        rz = clear.ground(rx, ry)
        if rz is not None and abs(rz - seg["ztop"]) <= 50.0 and clear.is_clear(
                rx - 380.0, rx + 380.0, ry - 380.0, ry + 380.0, rz - 20.0, rz + 340.0,
                margin=20.0, what=f"rest {tag}"):
            clear.claim(rx - 380.0, rx + 380.0, ry - 380.0, ry + 380.0, rz - 20.0, rz + 340.0)
            # rf +x points away from the lane; benches face -x (yaw 180), toward the lane
            rf = Frame(b, rx, ry, rz, yaw + (90.0 if side > 0 else -90.0))
            bench(rf, rng, 0.0, -100.0, 0.0, 180.0)
            bench(rf, rng, 0.0, 100.0, 0.0, 180.0)
            planter(rf, rng, -140.0, -80.0, 0.0)
            umbrella(rf, rng, 140.0, 70.0, 0.0)
            bump("rest areas")
        else:
            SKIPPED.append(f"rest {tag}")
            log(f"skip rest {tag}: no clear pad beside the lane")
    if idx % 6 == 5:
        wx, wy = rel(mx, my, yaw, 0.0, side * (BASE_W / 2.0 + 300.0))
        wz = clear.ground(wx, wy)
        if wz is not None and abs(wz - seg["ztop"]) <= 50.0 and clear.is_clear(
                wx - 200.0, wx + 200.0, wy - 200.0, wy + 200.0, wz - 20.0, wz + 180.0,
                margin=20.0, what=f"water {tag}"):
            clear.claim(wx - 200.0, wx + 200.0, wy - 200.0, wy + 200.0, wz - 20.0, wz + 180.0)
            wf = Frame(b, wx, wy, wz, yaw)
            water_stop(wf, rng, 0.0, 0.0, 0.0, 0.0, tag)
        else:
            SKIPPED.append(f"water {tag}")
            log(f"skip water {tag}: no clear pad beside the lane")
    if idx % 5 == 1:
        kx, ky = rel(mx, my, yaw, 100.0, -side * (BASE_W / 2.0 + 120.0))
        kz = clear.ground(kx, ky)
        if kz is not None and abs(kz - seg["ztop"]) <= 60.0 and clear.is_clear(
                kx - 40.0, kx + 40.0, ky - 40.0, ky + 40.0, kz - 10.0, kz + 170.0,
                margin=10.0, what=f"marker {tag}"):
            clear.claim(kx - 40.0, kx + 40.0, ky - 40.0, ky + 40.0, kz - 10.0, kz + 170.0)
            kf = Frame(b, kx, ky, kz, yaw)
            route_marker(kf, 0.0, 0.0, 0.0, 180.0, tag)


def build_run(b, clear, rng, spec, steps):
    """All segments of one planned run, then its rental hub. The hub needs 4+ segments."""
    run_tag = spec["name"].replace(" ", "").lower()
    for i, seg in enumerate(steps):
        build_segment(b, clear, rng, seg, i, run_tag)
    log(f"run {spec['name']}: {len(steps)} ribbon segments")
    if len(steps) < 4:
        log(f"run {spec['name']}: no hub (only {len(steps)} segments)")
        return
    s0 = steps[0]
    for side in (1.0, -1.0):
        hx, hy = rel(s0["x"], s0["y"], s0["yaw"], -900.0, side * 1250.0)
        hz = clear.ground(hx, hy)
        if hz is None or abs(hz - s0["ztop"]) > 100.0:
            continue
        if keepout(hx, hy) or (spec["kind"] == "shore" and hx > 6400.0):
            continue
        if build_hub(b, clear, rng, spec["name"], hx, hy, s0["yaw"], hz):
            return
    SKIPPED.append(f"{spec['name']} hub")
    log(f"skip {spec['name']} hub: no clear side pad at the trailhead")


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()  # before anything is destroyed: a missing asset stops the run intact
    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"destroyed {removed} {P}* actors (this run only)")
    if RWK is None:
        log("rw_keepout import failed: River Walk runs are refused, shoreline runs go on")
    clear = CC.Clearance(own_prefix=P, log=log)
    master = Batch()
    tally_all = {}
    built_runs = []
    for ri, spec in enumerate(RUNS):
        if spec["kind"] == "rw" and RWK is None:
            log(f"run {spec['name']}: skipped (no keep-out helper)")
            SKIPPED.append(spec["name"])
            continue
        rng = random.Random(5680 + ri)
        tally = {}
        try:
            if spec["kind"] == "shore":
                steps = plan_shore_run(clear, spec, tally)
            else:
                steps = plan_rw_run(clear, spec, tally)
        except Exception:
            log(f"planner failed for {spec['name']} (run discarded, nothing merged)\n{traceback.format_exc()}")
            SKIPPED.append(spec["name"])
            continue
        for k, v in tally.items():
            tally_all[k] = tally_all.get(k, 0) + v
        if not steps:
            log(f"run {spec['name']}: no steps landed, skipped")
            SKIPPED.append(spec["name"])
            continue
        rb = Batch()
        try:
            build_run(rb, clear, rng, spec, steps)
        except Exception:
            log(f"builder failed for {spec['name']} (run discarded, nothing merged)\n{traceback.format_exc()}")
            SKIPPED.append(spec["name"])
            continue
        n_pieces = rb.count()
        master.merge(rb)
        built_runs.append((spec["name"], len(steps)))
        log(f"run {spec['name']}: merged {n_pieces} pieces in {len(steps)} segments")
    master.flush()
    log(f"trail runs built: {len(built_runs)} ({', '.join(f'{n} ({s} segs)' for n, s in built_runs) or 'none'})")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    if tally_all:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally_all.items())))
    for key in ("segments", "bollards", "benches", "planters", "umbrellas", "water stops",
                "route markers", "rest areas", "rental hubs", "hub totems", "bikes", "scooters",
                "signs", "lights"):
        if COUNT.get(key):
            log(f"  {key}: {COUNT[key]}")


LOG_PATH = os.path.splitext(__file__)[0] + ".txt"
try:
    run()
except Exception:
    LOG.append("FATAL\n" + traceback.format_exc())
    print("FATAL\n" + traceback.format_exc())
with open(LOG_PATH, "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print(f"wrote {LOG_PATH}")
