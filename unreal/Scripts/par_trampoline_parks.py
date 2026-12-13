"""par_trampoline_parks (SWARM.md job 905, label prefix ptrpx_, folder City/Paradise/TrampolineParks):
Outdoor trampoline parks by the beach: big trampoline fields with nets, a foam pit, a snack bar
(rideable: usable).

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"
Ryan (Dec 13, beaches, word for word): "Get some nice beaches with all kinds of nice beach side
pools with bars in the pools and seating area's and gazebos and cabanas and that nice shit on
the beaches."
Job row, word for word: "Outdoor trampoline parks by the beach: big trampoline fields with nets,
a foam pit, a snack bar (rideable: usable) | ptrpx_ | City/Paradise/TrampolineParks |  | open"

Governing rules (RULES.md City build-out rules + SWARM.md "City build-out", "Outside cleanup" and
"Wave 2" intros): additions only, your own prefix and folder, city_clear.Clearance before every
piece, stand on clear.ground(x, y), never guess a height. Invented names, no people, no real
brands, no browns. Never build on Ryan's tower or inside another job's footprint; skip and log
instead. Courts sit on dry trusted ground only (never water, roads, roofs or furniture). Every
RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family).

What it builds: up to three trampoline parks (one on the north pad shore, one at the Lagoon
Resort, one on the far coast). Each park, on its own stone plinth with pale coping and a paver
deck (deck top = highest traced ground + 16 cm, plinth buried 100 cm under the lowest):
  - a trampoline field of 12 square trampolines (4 x 3) with steel legs, dark frames, black mats,
    coloured safety pads, and full net enclosures (poles, top rails, vertical cords + bands);
  - a foam pit at the east end: stone walls, ~100 coloured foam cubes, a launch deck with a mini
    trampoline feeding the pit, and a lit "FOAM PIT" board;
  - a snack bar at the west end: fluted black counter with stone top and LED strip, stools, back
    bar with lit bottle shelves, slatted canopy with hanging lanterns and a lit invented-name sign,
    festoon lights, kegs and an ice chest;
  - a glass-panel perimeter rail with a gate gap, an entry sign board, benches, high tables with
    an umbrella, shoe cubbies, palm planters, shrub beds, path lamps and two floodlight poles (one
    carries a real shadowless light; the rest of the glow is emissive material).
All repeated parts are instanced (one actor per part+material, the beach_resort.py Batch
pattern); no engine-cube actors are spawned one by one. Existing materials only, first choice
first, every path checked under unreal/Content/ on this branch; a missing one stops the run
before anything is destroyed. The mats, decks and stairs all use plain static meshes with
collision, so the player can walk up and bounce (rideable: usable).

Where (found at run time, nothing guessed in advance): the wider beaches only, in three systems,
each searched with trace checks before a spot is accepted:
  1. the north pad's natural shore (x -4250..8450, y 42500..51000), field length along the shore,
     water probed within 120 m seaward;
  2. the Lagoon Resort blocks (district_plan.theme_blocks("resort")), resort water probed within
     90 m in the frame's four directions;
  3. the far coast (tower_city_bay's polar ring, radius 42-62 km, angles -42..182 degrees outside
     the north-east channel sector), water probed within 120 m seaward.
A candidate is accepted only when every traced point under the plinth is a trusted dry surface at
least 60-180 cm level (per system), never water, a road, a roof or furniture; for the bay shores
every point is also above the bay water surface (z -3750), and every traced point is cross-checked
against clear.ground(). The whole north/far search lies inside city_clear's coarse WATER plan
rectangles, so the Clearance is built with allow_water=True (the beach_north_pad.py precedent);
the dry traces, the level check and the water probes above are what keep every piece out of the
water and on land, and every box still passes Clearance.is_clear() before anything is built in it.
Claimed boxes then keep later parks (and later jobs) off earlier ones. One park per system, in
order; a system that finds nothing is logged and skipped, and the run ends cleanly with what fit.
The scan ranges also stay clear of the River Walk keep-out by construction, and every candidate
point is checked against rw_keepout as well.

Safety: the only actors ever destroyed are ptrpx_* from a previous run of this script (destroyed
after every material has loaded, so a missing asset leaves the old build intact). Nothing existing
is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_trampoline_parks.py"
Log: par_trampoline_parks.txt next to this script. Safe to re-run (destroys only ptrpx_* first).
Model: Muse Spark 1.3 Contributor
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

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "ptrpx_"
FOLDER = "City/Paradise/TrampolineParks"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
PB = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"
TR = "/Game/City/Traffic/"

# Existing materials only, first choice first. A key with nothing loadable stops the run
# before anything is destroyed (RULES checklist item 8). Every path below was verified
# under unreal/Content/ on this branch.
MATS = {
    "sand": ["/Game/Bay/M_Bay_Sand", SF + "MI_SF_Sand"],
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "glass": [SF + "MI_SF_Glass", SF + "MI_SF_GlassUpper"],
    "glass_teal": ["/Game/Bay/MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "warm_glow": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "awning_red": [SF + "MI_SF_AwningRed", LX + "M_Lifex_AwningRed"],
    "cushion": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "paint_white": [TR + "M_Traf_Paint_white", PL + "M_PLZ_White"],
    "paint_navy": [TR + "M_Traf_Paint_navy", SF + "MI_SF_BlackMetal"],
    "paint_red": [TR + "M_Traf_Paint_red", LX + "M_Lifex_AwningRed"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "render": [RB + "M_RBT_Render", SF + "MI_SF_PaleStone"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "leaf": [PB + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PB + "MI_ParkX_Leaf_lime", PB + "MI_ParkX_Leaf_plane"],
    "box_leaf": [PB + "MI_ParkX_Leaf_shrub_a", PB + "M_ParkX_HedgeCore"],
    "bark": [PB + "MI_ParkX_BarkDark", LX + "M_Lifex_Black"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", PB + "MI_ParkX_BarkDark"],
    "frond": [LX + "M_Lifex_LeafA", PB + "MI_ParkX_Leaf_plane"],
}

# Invented names only (never a real business). One per park, taken in order.
NAMES = ["SKY BOUNCE", "TIDE JUMP", "CORAL SPRING"]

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

RIM = 150.0            # a plinth runs this far past the site footprint on every side (cm)
DECK_OVER = 16.0       # deck top sits this far over the highest traced ground (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
GRID = 250.0           # ground-scan grid pitch under a footprint (cm)
MARGIN = 120.0         # clearance margin round a plinth (cm)
BAY_WATER_Z = -3750.0  # bay water surface (tower_city_bay.py / RULES.md)
MIN_DRY_Z = BAY_WATER_Z + 8.0   # bay-shore footprint traces must stay above this

# Site footprint in the local frame (origin at the field centre, lx along the field length,
# ly across): the trampoline field, the foam pit (+lx), the snack bar (-lx), the rail, the
# entry deck and planting, nothing past these edges.
FP_LX0, FP_LX1 = -2050.0, 1750.0
FP_LY0, FP_LY1 = -1550.0, 1650.0
FP_W = FP_LX1 - FP_LX0               # 3800
FP_D = FP_LY1 - FP_LY0               # 3200
FP_C_LX = (FP_LX0 + FP_LX1) / 2.0    # -150, footprint centre offset from the field centre
FP_C_LY = (FP_LY0 + FP_LY1) / 2.0    # +50
SITE_H = 900.0         # build height claimed over a park (floodlight heads top it)

FIELD_LX, FIELD_LY = -300.0, 0.0    # trampoline field centre in the frame
PITCH = 440.0          # trampoline pitch; unit 380 with a 60 gap
NCOL, NROW = 4, 3
TRAMP = 380.0          # trampoline square side

MAX_RANGE_NORTH = 150.0
MAX_RANGE_RESORT = 150.0
MAX_RANGE_FAR = 180.0

NORTH_X = (-4250.0, 8450.0)          # park-centre candidate range on the north shore
NORTH_Y = (42500.0, 51000.0)
CHANNEL_HEADING = 40.0               # city_ocean.py sea channel, degrees
CHANNEL_EXCLUDE = 24.0               # half width 12 + falloff 10, plus margin (beach_far_coast)
FAR_RADII = (42000.0, 44000.0, 46000.0, 48000.0, 50500.0, 53000.0, 56000.0, 59000.0, 62000.0)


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a ptrpx_ actor to clean up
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
    comp.add_instances(transforms, False, True)
    return a


NO_SHADOW = ("glow", "led", "bulb", "wire", "sign", "sand", "paint", "line", "cord", "tape",
             "net", "bottle", "towel", "foam", "mat")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A park builds into its own Batch, merged only if
    its spot checks out, so a failed park leaves nothing behind."""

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

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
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
    """A label that is unique in the run (a re-run destroys all ptrpx_ actors first, so per-run is enough)."""
    n, k = label, 2
    while n in _USED_LABELS:
        n = f"{label}_{k}"
        k += 1
    _USED_LABELS.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the facade's outward normal)."""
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
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def bar(self, label, mk, lx0, ly0, z0, lx1, ly1, z1, thick):
        """A straight square beam between two local points (for rails, braces, legs)."""
        x0, y0 = self.world(lx0, ly0)
        x1, y1 = self.world(lx1, ly1)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz < 0 else -90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, self.oz + (z0 + z1) / 2.0,
                   ln, thick, thick, yaw, pitch)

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


# ------------------------------------------------------------------ ground, plinth, deck
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def platform(b, f, mn):
    """The park's stone plinth under the whole footprint (top 12 cm under the frame's oz, the
    deck top = highest traced ground + DECK_OVER), the paver deck on it (top = local z 0),
    deck plates segmented with 6 cm joints, and pale coping on the plinth edges.
    The frame must already stand at the deck-top z."""
    fcx, fcy = f.world(FP_C_LX, FP_C_LY)
    pw, pd = FP_W + 2 * RIM, FP_D + 2 * RIM
    plinth_top = f.oz - 12.0
    b.box("plinth", "stone", fcx, fcy, (mn - PLINTH_BELOW + plinth_top) / 2.0,
          pw, pd, plinth_top - (mn - PLINTH_BELOW), f.yaw)
    # paver deck in 240 cm plates with 6 cm joints, flush everywhere (no two tops coincide)
    lx = FP_LX0
    while lx < FP_LX1:
        w = min(240.0, FP_LX1 - lx)
        ly = FP_LY0
        while ly < FP_LY1:
            d = min(240.0, FP_LY1 - ly)
            f.box("deck_plate", "pavers", lx + w / 2.0, ly + d / 2.0, -12.0, 0.0, w - 6.0, d - 6.0)
            bump("deck plates")
            ly += 240.0
        lx += 240.0
    # pale coping beams on the plinth top edge, 4 cm proud of the deck
    lx0, lx1 = FP_LX0 - RIM, FP_LX1 + RIM
    ly0, ly1 = FP_LY0 - RIM, FP_LY1 + RIM
    f.box("coping", "stone_white", (lx0 + lx1) / 2.0, ly0 + 15.0, -12.0, 4.0, lx1 - lx0, 30.0)
    f.box("coping", "stone_white", (lx0 + lx1) / 2.0, ly1 - 15.0, -12.0, 4.0, lx1 - lx0, 30.0)
    f.box("coping", "stone_white", lx0 + 15.0, (ly0 + ly1) / 2.0, -12.0, 4.0, 30.0, ly1 - ly0 - 60.0)
    f.box("coping", "stone_white", lx1 - 15.0, (ly0 + ly1) / 2.0, -12.0, 4.0, 30.0, ly1 - ly0 - 60.0)
    bump("plinths")


def step_flight(clear, f, edge_lx, edge_ly, out_lx, out_ly, width, min_z, what):
    """Stone steps from a plinth edge (centre at local edge_lx, edge_ly, running outward along
    out_lx/out_ly, `width` wide across) down to the traced ground, when the plinth stands more
    than 25 cm proud there. Treads 34 cm, risers up to 17 cm. Returns the tread count (or 0)."""
    gx, gy = f.world(edge_lx + out_lx * 260.0, edge_ly + out_ly * 260.0)
    gz = clear.ground(gx, gy)
    if gz is None:
        log(f"  steps at {what}: no ground outside the plinth, none built")
        return 0
    if min_z is not None and gz <= min_z:
        log(f"  steps at {what}: ground outside is at/below the water ({gz:.0f}), none built")
        return 0
    drop = f.oz - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n < 1 or n > 24 or drop / n > 17.5:
        log(f"  steps at {what}: drop {drop:.0f} cm too steep for stone steps, none built")
        return 0
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    # clearance + claim box over the flight, in world coords
    cxw, cyw = f.world(edge_lx + out_lx * (run / 2.0 + 4.0), edge_ly + out_ly * (run / 2.0 + 4.0))
    fw, fd = (run + 8.0, width + 80.0) if abs(out_lx) > 0.5 else (width + 80.0, run + 8.0)
    x0, x1, y0, y1 = rect_bounds(cxw, cyw, fw, fd, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, gz - 40.0, f.oz, margin=0.0, what=what):
        return 0
    for k in range(n - 1):        # tread k stands (k + 1) risers below the deck top; last riser lands on the ground
        clx = edge_lx + out_lx * (17.0 + 34.0 * k)
        cly = edge_ly + out_ly * (17.0 + 34.0 * k)
        top = -rise * (k + 1)     # local z of this tread's top (deck top is 0)
        bot = gz - 40.0 - f.oz
        if abs(out_lx) > 0.5:
            f.box("step_tread", "stone_light", clx, cly, bot, top, 34.0, width)
        else:
            f.box("step_tread", "stone_light", clx, cly, bot, top, width, 34.0)
    for sgn in (-1.0, 1.0):       # cheek walls
        clx = edge_lx + out_lx * (run / 2.0)
        cly = edge_ly + out_ly * (run / 2.0)
        if abs(out_lx) > 0.5:
            f.box("step_cheek", "stone", clx + 0.0, cly + sgn * (width / 2.0 + 20.0),
                  gz - 40.0 - f.oz, 8.0, run, 40.0)
        else:
            f.box("step_cheek", "stone", clx + sgn * (width / 2.0 + 20.0), cly + 0.0,
                  gz - 40.0 - f.oz, 8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, gz - 40.0, f.oz)
    bump("step flights")
    return n


# ------------------------------------------------------------------ planting and small furniture
def palm(f, rng, lx, ly, z0, h, uplight=True):
    """A tall palm: a slim ringed trunk with a slight lean, a full crown of drooping fronds, an uplight at its foot."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    segs = 7
    sh = (h - 60.0) / segs
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "palm_bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        f.cyl("palm_ring", "palm_bark", x + dx, y + dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh, r + 2.5)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    f.ell("palm_head", "palm_bark", x, y, top + 20.0, 34.0, 34.0, 55.0)
    n = 14
    for k in range(n):                        # each frond arches: a wide inner half, a narrower drooping outer half
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(320.0, 400.0)
        p = rng.uniform(-5.0, 30.0) if k % 3 == 0 else -rng.uniform(5.0, 30.0)
        p2 = p - rng.uniform(25.0, 40.0)
        l1, l2 = ln * 0.52, ln * 0.52
        rl = rng.uniform(-12.0, 12.0)
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0, l1, 64.0, 4.0,
               yaw=a, pitch=p, roll=rl)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 40.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0, l2, 40.0, 4.0,
               yaw=a, pitch=p2, roll=rl)
    if uplight:
        f.cyl("palm_uplight", "bulb_warm", lx, ly, z0 - 2.0, z0 + 3.0, 18.0)
    bump("palms")


def planter_bed(f, rng, lx, ly, z0, length, width):
    """A long low stone planter with clipped shrubs and a flower edge (length along local lx)."""
    f.box("bed_wall", "stone", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "box_leaf", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
    bump("planter beds")


def palm_planter(f, rng, lx, ly):
    """A stone planter 180 x 70 x 45 with soil and one palm rising from it."""
    f.box("palm_planter", "stone", lx, ly, 0.0, 45.0, 180.0, 70.0)
    f.box("palm_soil", "soil", lx, ly, 40.0, 44.0, 164.0, 54.0)
    palm(f, rng, lx, ly, 42.0, rng.uniform(600.0, 720.0))
    bump("palm planters")


def lamp_post(f, lx, ly, light=False):
    """A slim modern path light: a dark pole on a base plate, a lit head with a glowing underside."""
    h = 420.0
    f.cyl("lamp_base", "black", lx, ly, -14.0, 14.0, 16.0)   # bottom buried: lamps stand on pavers or bare plinth
    f.cyl("lamp_pole", "black", lx, ly, 12.0, h - 40.0, 5.5)
    f.box("lamp_arm", "black", lx + 18.0, ly, h - 44.0, h - 36.0, 46.0, 10.0)
    f.box("lamp_head", "dark_metal", lx + 36.0, ly, h - 46.0, h - 34.0, 34.0, 16.0)
    f.box("lamp_glow", "warm_glow", lx + 36.0, ly, h - 47.4, h - 46.0, 30.0, 12.0)
    if light:
        f.light("path_light", lx, ly, h - 60.0, 400.0, 750.0, (255, 210, 160))
    bump("lamps")


def umbrella(f, lx, ly, mk="cushion"):
    """A market umbrella: a steel pole and four sloping fabric panels with a finial."""
    f.cyl("umb_pole", "steel", lx, ly, 0.0, 250.0, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 62.0, 0.0)
        f.boxc("umb_panel", mk, cx, cy, 232.0, 130.0, 100.0, 2.0, yaw=a, pitch=-16.0)
    f.cyl("umb_finial", "steel", lx, ly, 248.0, 262.0, 4.0)
    bump("umbrellas")


def stool(f, lx, ly, seat_mk="cushion"):
    """A round bar stool: disc foot, steel stem, cushioned seat."""
    f.cyl("stool_base", "black", lx, ly, 0.0, 4.0, 26.0)
    f.cyl("stool_post", "steel", lx, ly, 4.0, 68.0, 3.0)
    f.cyl("stool_seat", seat_mk, lx, ly, 68.0, 76.0, 33.0)
    bump("stools")


def bench(f, lx, ly, facing):
    """A team bench 190 long facing `facing` degrees in the frame plane (0 = +lx)."""
    bf = f.sub(lx, ly, yaw=facing)
    bf.box("bench_seat", "stone_white", 0.0, 0.0, 42.0, 48.0, 48.0, 190.0)
    bf.box("bench_back", "stone_white", -24.0, 0.0, 48.0, 92.0, 5.0, 190.0)
    for a in (-15.0, 15.0):
        for b in (-75.0, 75.0):
            bf.box("bench_leg", "dark_metal", a, b, 0.0, 42.0, 6.0, 6.0)
    bump("benches")


def festoon(f, p0, p1, sag=55.0):
    """One sagging festoon wire between two frame points (lx, ly, z): wire segments and warm bulbs."""
    w0 = f.world(p0[0], p0[1])
    w1 = f.world(p1[0], p1[1])
    z0, z1 = f.oz + p0[2], f.oz + p1[2]
    span = math.hypot(w1[0] - w0[0], w1[1] - w0[1])
    sag = min(sag, span * 0.08)
    n = max(4, int(math.ceil(span / 260.0)))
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
        f.b.box("festoon_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
                -math.degrees(math.atan2(dz, hl)))
        bump("festoon spans")
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("festoon_holder", "black", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        f.b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
        bump("festoon bulbs")


# ------------------------------------------------------------------ the trampolines
PAD_MKS = ("paint_navy", "paint_red", "paint_white", "awning_teal")


def build_trampoline(f, rng, lx, ly, pad_mk):
    """One square trampoline on the deck: steel legs, dark frame, black mat, coloured safety
    pads, and a net enclosure (poles, top rails, vertical cords + bands). Mat top ~92 cm."""
    half = TRAMP / 2.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.cyl("tramp_leg", "steel", lx + sx * (half - 30.0), ly + sy * (half - 30.0), 0.0, 80.0, 4.0)
            bump("trampoline legs")
    # frame rails at mat level
    f.box("tramp_frame", "dark_metal", lx, ly - half + 4.0, 76.0, 84.0, TRAMP, 8.0)
    f.box("tramp_frame", "dark_metal", lx, ly + half - 4.0, 76.0, 84.0, TRAMP, 8.0)
    f.box("tramp_frame", "dark_metal", lx - half + 4.0, ly, 76.0, 84.0, 8.0, TRAMP - 16.0)
    f.box("tramp_frame", "dark_metal", lx + half - 4.0, ly, 76.0, 84.0, 8.0, TRAMP - 16.0)
    # steel spring ring just under the pads
    f.box("tramp_spring", "steel", lx, ly - half + 22.0, 68.0, 74.0, TRAMP - 30.0, 3.0)
    f.box("tramp_spring", "steel", lx, ly + half - 22.0, 68.0, 74.0, TRAMP - 30.0, 3.0)
    f.box("tramp_spring", "steel", lx - half + 22.0, ly, 68.0, 74.0, 3.0, TRAMP - 30.0)
    f.box("tramp_spring", "steel", lx + half + 22.0, ly, 68.0, 74.0, 3.0, TRAMP - 30.0)
    # black jumping mat
    f.box("tramp_mat", "black", lx, ly, 80.0, 86.0, TRAMP - 80.0, TRAMP - 80.0)
    # coloured safety pads over the frame (four strips, tops 6 cm over the mat: no flicker)
    f.box("tramp_pad", pad_mk, lx, ly - half + 20.0, 80.0, 92.0, TRAMP, 40.0)
    f.box("tramp_pad", pad_mk, lx, ly + half - 20.0, 80.0, 92.0, TRAMP, 40.0)
    f.box("tramp_pad", pad_mk, lx - half + 20.0, ly, 80.0, 92.0, 40.0, TRAMP - 80.0)
    f.box("tramp_pad", pad_mk, lx + half + 20.0, ly, 80.0, 92.0, 40.0, TRAMP - 80.0)
    # enclosure: six poles, top rails, vertical cords every 12 cm + three bands
    pole_h = 320.0
    corners = [(-half, -half), (half, -half), (half, half), (-half, half),
               (0.0, -half), (0.0, half)]
    for px, py in corners:
        f.cyl("net_pole", "dark_metal", lx + px, ly + py, 0.0, pole_h, 4.0)
        f.ell("net_pole_cap", "dark_metal", lx + px, ly + py, pole_h + 3.0, 6.0, 6.0, 6.0)
        bump("net poles")
    edges = [((-half, -half), (half, -half)), ((half, -half), (half, half)),
             ((half, half), (-half, half)), ((-half, half), (-half, -half))]
    for ei, ((ax, ay), (bx, by)) in enumerate(edges):
        f.bar("net_top_rail", "steel", lx + ax, ly + ay, pole_h - 6.0, lx + bx, ly + by, pole_h - 6.0, 3.5)
        ln = math.hypot(bx - ax, by - ay)
        n = max(2, int(ln / 12.0))
        for i in range(n + 1):
            t = i / n
            # the +lx edge (ei == 1) leaves a 90 cm zip-door gap in its middle: step through there
            if ei == 1 and abs(t - 0.5) * ln < 45.0:
                continue
            f.box("net_cord", "wire", lx + ax + (bx - ax) * t, ly + ay + (by - ay) * t,
                  96.0, pole_h - 8.0, 1.2, 1.2)
            bump("net cords")
    for z in (150.0, 210.0, 270.0):
        f.box("net_band", "wire", lx, ly - half, z, z + 1.5, TRAMP, 1.2)
        f.box("net_band", "wire", lx, ly + half, z, z + 1.5, TRAMP, 1.2)
        f.box("net_band", "wire", lx - half, ly, z, z + 1.5, 1.2, TRAMP)
        # the +lx edge bands stop 45 cm short of the middle: the zip-door gap stays open
        for sgn in (-1.0, 1.0):
            f.box("net_band", "wire", lx + half, ly + sgn * (45.0 + (TRAMP / 2.0 - 45.0) / 2.0),
                  z, z + 1.5, 1.2, TRAMP / 2.0 - 45.0)
        bump("net cords", 5)
    bump("trampolines")


def build_field(f, rng):
    """The 4 x 3 trampoline field: 12 trampolines with alternating pad colours, lane lines
    between the rows, and a low centre aisle marker."""
    for ci in range(NCOL):
        for ri in range(NROW):
            lx = FIELD_LX + (ci - (NCOL - 1) / 2.0) * PITCH
            ly = FIELD_LY + (ri - (NROW - 1) / 2.0) * PITCH
            build_trampoline(f, rng, lx, ly, PAD_MKS[(ci + ri) % len(PAD_MKS)])
    # white lane tapes along the aisles between columns (butt-jointed, 0.4-1.6 over the deck)
    for ci in range(NCOL - 1):
        lx = FIELD_LX + (ci - (NCOL - 1) / 2.0) * PITCH + PITCH / 2.0
        f.box("field_lane", "paint_white", lx, FIELD_LY, 0.4, 1.6, 6.0, NROW * PITCH - 60.0)
    bump("field lanes")


# ------------------------------------------------------------------ foam pit
FOAM_MKS = ("paint_white", "paint_navy", "paint_red", "awning_teal", "cushion")


def build_foam_pit(f, rng):
    """The foam pit at the east end: stone walls, ~100 coloured foam cubes in two layers, a
    launch deck with a mini trampoline feeding the pit, and a lit FOAM PIT board."""
    pit_lx, pit_ly = 1150.0, 0.0
    pw, pd, wall_h, wall_t = 560.0, 500.0, 110.0, 25.0
    # walls (tops 4 cm over the deck plates' neighbours is fine: they stand on the deck)
    f.box("pit_wall", "stone", pit_lx, pit_ly - pd / 2.0, 0.0, wall_h, pw + 2 * wall_t, wall_t)
    f.box("pit_wall", "stone", pit_lx, pit_ly + pd / 2.0, 0.0, wall_h, pw + 2 * wall_t, wall_t)
    f.box("pit_wall", "stone", pit_lx + pw / 2.0, pit_ly, 0.0, wall_h, wall_t, pd)
    # west side open for the launch deck; low kerb instead of a wall
    f.box("pit_kerb", "stone_light", pit_lx - pw / 2.0, pit_ly, 0.0, 14.0, wall_t, pd)
    f.box("pit_floor", "paint_navy", pit_lx, pit_ly, 0.5, 2.5, pw, pd)
    # foam cubes: 7 x 6 grid, two layers, jittered size/tilt and mixed colours
    for ix in range(7):
        for iy in range(6):
            for layer in (0, 1):
                if layer == 1 and rng.random() < 0.35:
                    continue
                cx = pit_lx - pw / 2.0 + 45.0 + ix * 74.0 + rng.uniform(-6.0, 6.0)
                cy = pit_ly - pd / 2.0 + 45.0 + iy * 74.0 + rng.uniform(-6.0, 6.0)
                s = rng.uniform(56.0, 66.0)
                f.boxc("foam_cube", FOAM_MKS[rng.randrange(len(FOAM_MKS))], cx, cy,
                       3.0 + s / 2.0 + layer * 58.0, s, s, s - 4.0,
                       yaw=rng.uniform(-18.0, 18.0), roll=rng.uniform(-8.0, 8.0))
                bump("foam cubes")
    # launch deck west of the pit with a mini trampoline aimed at the cubes
    dlx = pit_lx - pw / 2.0 - 160.0
    f.box("launch_deck", "stone_light", dlx, pit_ly, 0.0, wall_h, 220.0, 300.0)
    f.box("launch_deck_trim", "paint_red", dlx, pit_ly, wall_h, wall_h + 4.0, 220.0, 300.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.cyl("launch_leg", "steel", dlx + sx * 70.0, pit_ly + sy * 90.0,
                  wall_h + 4.0, wall_h + 64.0, 4.0)
    f.box("launch_mat", "black", dlx, pit_ly, wall_h + 64.0, wall_h + 70.0, 170.0, 210.0)
    f.box("launch_pad", "paint_red", dlx, pit_ly - 100.0, wall_h + 64.0, wall_h + 76.0, 220.0, 30.0)
    f.box("launch_pad", "paint_red", dlx, pit_ly + 100.0, wall_h + 64.0, wall_h + 76.0, 220.0, 30.0)
    bump("launch decks")
    # steps up the launch deck's west face: two treads (tops at 73 and 36) onto the 110 deck
    for k, top in enumerate((73.0, 36.0)):
        f.box("launch_step", "stone_light", dlx - 110.0 - 17.0 - 34.0 * k, pit_ly,
              0.0, top, 34.0, 200.0)
    bump("launch steps")
    # lit board on two posts behind the pit, facing the field (-lx)
    for ly in (-140.0, 140.0):
        f.box("foam_board_post", "black", pit_lx + pw / 2.0 + 60.0, ly, 0.0, 255.0, 9.0, 9.0)
    f.box("foam_board_panel", "dark_metal", pit_lx + pw / 2.0 + 60.0, 0.0, 190.0, 258.0, 340.0, 8.0)
    f.box("foam_board_led", "warm_glow", pit_lx + pw / 2.0 + 56.0, 0.0, 186.0, 190.0, 316.0, 3.0)
    f.text("foam_board", "FOAM PIT", pit_lx + pw / 2.0 + 53.0, 0.0, 224.0, 25.0, (255, 226, 180), yaw=180.0)
    bump("foam pits")


# ------------------------------------------------------------------ snack bar
def build_bar(f, rng, name):
    """The snack bar at the west (-lx) end, front facing the field (+lx): fluted counter,
    stools, back bar with lit bottle shelves, slatted canopy, lit name sign, festoon lights."""
    # counter: base behind a fluted black front, stone top with a warm LED strip, steel foot rail
    f.box("bar_base", "stone_light", -1620.0, 0.0, 10.0, 102.0, 70.0, 700.0)
    f.box("bar_plinth", "black", -1626.0, 0.0, 0.0, 10.0, 82.0, 690.0)
    f.box("bar_top", "stone_white", -1618.0, 0.0, 102.0, 109.0, 116.0, 740.0)
    ly = -330.0
    while ly <= 330.0:
        f.box("bar_fin", "black", -1582.0, ly, 14.0, 100.0, 5.0, 9.0)
        bump("bar fins")
        ly += 22.0
    f.box("bar_led", "warm_glow", -1562.0, 0.0, 98.0, 101.0, 3.0, 680.0)
    f.rod("bar_rail", "steel", -1510.0, 0.0, 28.0, 680.0, 3.0, roll=90.0)
    for bly in (-260.0, 0.0, 260.0):
        f.bar("bar_rail_bracket", "steel", -1580.0, bly, 26.0, -1510.0, bly, 28.0, 2.2)
    bump("bar counters")
    for sly in (-240.0, 0.0, 240.0):
        stool(f, -1440.0, sly, "cushion" if sly == 0 else "awning_teal")
    f.light("bar_light", -1550.0, 0.0, 230.0, 500.0, 1400.0)
    # back bar: cabinet, teal glass back, uprights, three shelves with lit bottles
    f.box("backbar_cabinet", "dark_metal", -1900.0, 0.0, 0.0, 92.0, 55.0, 700.0)
    f.box("backbar_top", "stone_light", -1900.0, 0.0, 92.0, 98.0, 68.0, 720.0)
    f.box("backbar_glass", "glass_teal", -1923.0, 0.0, 108.0, 268.0, 4.0, 700.0)
    for sgn in (-1.0, 1.0):
        f.box("backbar_upright", "black", -1908.0, sgn * 335.0, 0.0, 272.0, 10.0, 10.0)
    bottle_mks = ("glass_teal", "steel", "render")
    for si, sz0 in enumerate((150.0, 190.0, 230.0)):
        f.box("backbar_shelf", "steel", -1912.0, 0.0, sz0 - 2.0, sz0 + 1.0, 26.0, 680.0)
        bly = -310.0
        i = 0
        while bly <= 310.0:
            mk = bottle_mks[(i + si) % 3]
            f.cyl("bottle", mk, -1912.0, bly, sz0 + 1.0, sz0 + 27.0, 3.2)
            f.cyl("bottle_neck", mk, -1912.0, bly, sz0 + 27.0, sz0 + 35.0, 1.3)
            bump("bottles")
            bly += 52.0
            i += 1
    bump("back bars")
    # canopy: four stone posts, beam ring, slatted roof with sky gaps, hanging lanterns, sign
    for lx in (-1400.0, -1980.0):
        for sgn in (-1.0, 1.0):
            f.cyl("canopy_post", "stone_white", lx, sgn * 420.0, 0.0, 268.0, 7.0)
            bump("canopy posts")
    for lx in (-1400.0, -1980.0):
        f.box("canopy_beam", "stone_white", lx, 0.0, 268.0, 282.0, 14.0, 860.0)
    for sgn in (-1.0, 1.0):
        f.box("canopy_beam", "stone_white", -1690.0, sgn * 420.0, 268.0, 282.0, 594.0, 14.0)
    bly = -394.0
    while bly <= 394.0:
        f.box("canopy_slat", "awning_cream", -1690.0, bly, 282.0, 288.0, 620.0, 52.0)
        bump("canopy slats")
        bly += 88.0
    for lly in (-220.0, 0.0, 220.0):
        f.cyl("bar_lantern_wire", "wire", -1400.0, lly, 242.0, 268.0, 0.8)
        f.ell("bar_lantern", "bulb_warm", -1400.0, lly, 234.0, 6.0, 6.0, 8.0)
        bump("bar lanterns")
    plen = min(660.0, max(300.0, len(name) * 30.0 * 0.72 + 90.0))
    f.box("bar_sign_panel", "dark_metal", -1390.0, 0.0, 232.0, 276.0, 6.0, plen)
    f.box("bar_sign_trim", "warm_glow", -1386.0, 0.0, 228.0, 232.0, 4.0, plen - 20.0)
    f.text("bar_sign", name, -1382.0, 0.0, 254.0, 30.0, (255, 226, 180))
    bump("bar signs")
    festoon(f, (-1400.0, -300.0, 262.0), (-1400.0, 300.0, 262.0), sag=45.0)
    # kegs, ice chest and a bin at the back-bar ends
    for kly in (-485.0, 485.0):
        f.cyl("keg", "steel", -1900.0, kly, 0.0, 88.0, 30.0)
        f.cyl("keg_rim", "dark_metal", -1900.0, kly, 88.0, 94.0, 24.0)
        bump("kegs")
    f.box("ice_chest", "render", -1820.0, 485.0, 0.0, 52.0, 90.0, 60.0)
    f.box("ice_chest_lid", "steel", -1820.0, 485.0, 52.0, 57.0, 96.0, 66.0)
    f.cyl("bar_bin", "dark_metal", -1760.0, -485.0, 0.0, 62.0, 26.0)
    bump("bar extras")
    # two high tables with stools, an umbrella over the south one
    for tly, umb in ((-950.0, True), (950.0, False)):
        f.cyl("high_table_top", "table_top", -1620.0, tly, 88.0, 91.0, 48.0)
        f.cyl("high_table_stem", "black", -1620.0, tly, 3.0, 88.0, 3.5)
        f.cyl("high_table_foot", "black", -1620.0, tly, 0.0, 3.0, 30.0)
        stool(f, -1540.0, tly, "cushion")
        stool(f, -1700.0, tly, "awning_teal")
        if umb:
            umbrella(f, -1620.0, tly, "awning_teal")
        bump("high tables")
    bump("snack bars")


def perimeter_rail(f):
    """A glass-panel rail round the pad with dark posts and a steel handrail, leaving a 360 cm
    gate gap on the west edge by the snack bar."""
    lx0, lx1 = FP_LX0 - 40.0, FP_LX1 + 40.0
    ly0, ly1 = FP_LY0 - 40.0, FP_LY1 + 40.0
    segs = []  # (ax, ay, bx, by) runs
    gate_ly0, gate_ly1 = -180.0, 180.0
    segs.append((lx0, ly0, lx1, ly0))
    segs.append((lx1, ly0, lx1, ly1))
    segs.append((lx1, ly1, lx0, ly1))
    segs.append((lx0, ly1, lx0, gate_ly1))
    segs.append((lx0, gate_ly0, lx0, ly0))
    for (ax, ay), (bx, by) in [((s[0], s[1]), (s[2], s[3])) for s in segs]:
        ln = math.hypot(bx - ax, by - ay)
        n = max(1, int(round(ln / 170.0)))
        for i in range(n + 1):
            t = i / n
            f.box("rail_post", "dark_metal", ax + (bx - ax) * t, ay + (by - ay) * t,
                  -14.0, 118.0, 9.0, 9.0)
            bump("rail posts")
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            mx, my = ax + (bx - ax) * (t0 + t1) / 2.0, ay + (by - ay) * (t0 + t1) / 2.0
            seg_len = ln / n
            ang = math.degrees(math.atan2(by - ay, bx - ax))
            x, y = f.world(mx, my)
            f.b.box("rail_glass", "glass", x, y, f.oz + 58.0, seg_len - 14.0, 2.0, 108.0, f.yaw + ang)
            bump("rail glass")
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        f.bar("rail_top", "steel", ax, ay, 118.0, bx, by, 118.0, 5.0)
        bump("rail runs")
    # entry sign board across the gate gap: two posts, panel, lit name
    for sly in (gate_ly0 - 40.0, gate_ly1 + 40.0):
        f.box("gate_post", "stone_white", lx0 - 60.0, sly, -14.0, 300.0, 24.0, 24.0)
    bump("gate posts")


def entry_sign(f, name):
    """The entry sign board over the gate gap: panel, LED trim, lit invented name."""
    lx0 = FP_LX0 - 40.0
    f.box("gate_panel", "dark_metal", lx0 - 60.0, 0.0, 250.0, 296.0, 14.0, 480.0)
    f.box("gate_trim", "warm_glow", lx0 - 52.0, 0.0, 246.0, 250.0, 3.0, 460.0)
    f.text("gate_sign", name, lx0 - 48.0, 0.0, 273.0, 26.0, (255, 226, 180), yaw=180.0)
    bump("entry signs")


def shoe_cubbies(f):
    """Open shoe cubbies by the field's west edge: a low shelf wall with cubby holes."""
    for ly in (-700.0, 700.0):
        f.box("cubby_frame", "dark_metal", -1330.0, ly, 0.0, 120.0, 60.0, 200.0)
        f.box("cubby_shelf", "steel", -1330.0, ly, 56.0, 60.0, 56.0, 190.0)
        for k, mk in enumerate(("paint_navy", "paint_red", "cushion")):
            f.box("cubby_shoe", mk, -1330.0, ly - 60.0 + 60.0 * k, 62.0, 74.0, 40.0, 44.0)
            bump("cubby shoes")
        bump("shoe cubbies")


def floodlight(f, lx, ly, with_light):
    """A floodlight pole at a deck corner: base, pole, tilted twin head aimed at the field
    centre, glowing underside. One pole per park carries a real shadowless light."""
    f.cyl("flood_base", "dark_metal", lx, ly, -12.0, 14.0, 20.0)
    f.cyl("flood_pole", "dark_metal", lx, ly, 2.0, 770.0, 6.0)
    ang = math.degrees(math.atan2(-ly, -lx))
    tx, ty = rel(lx, ly, ang, 20.0, 0.0)
    f.bar("flood_neck", "steel", lx, ly, 758.0, tx, ty, 784.0, 6.0)
    f.boxc("flood_head", "dark_metal", tx, ty, 792.0, 26.0, 74.0, 20.0, yaw=ang, pitch=-24.0)
    gx, gy = rel(lx, ly, ang, 30.0, 0.0)
    f.boxc("flood_glow", "warm_glow", gx, gy, 781.0, 20.0, 62.0, 4.0, yaw=ang, pitch=-24.0)
    if with_light:
        f.light("flood_light", gx, gy, 770.0, 700.0, 2300.0, (255, 220, 180))
    bump("floodlights")


def build_park(clear, rng, name, spot, min_z):
    """One full park on its own Batch: plinth + deck, field, foam pit, snack bar, rail,
    seating, planting and lights, plus the step flights. Raises on any builder error (the
    caller discards the whole park)."""
    b = Batch()
    mn = spot["mn"]
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"] + DECK_OVER, spot["yaw"])
    platform(b, f, mn)
    build_field(f, rng)
    build_foam_pit(f, rng)
    build_bar(f, rng, name)
    perimeter_rail(f)
    entry_sign(f, name)
    shoe_cubbies(f)
    # team benches along the south edge facing the field
    bench(f, -300.0, -1150.0, 90.0)
    bench(f, 300.0, -1150.0, 90.0)
    # planting and lights
    palm_planter(f, rng, -1850.0, -1300.0)
    palm_planter(f, rng, -1850.0, 1300.0)
    palm_planter(f, rng, 1550.0, 1300.0)
    planter_bed(f, rng, 200.0, -1420.0, -12.0, 900.0, 130.0)
    planter_bed(f, rng, -1600.0, 1180.0, -12.0, 700.0, 130.0)
    lamp_post(f, -1980.0, 1450.0, light=False)
    lamp_post(f, 1680.0, -1450.0, light=True)
    lamp_post(f, -1400.0, -1450.0, light=False)
    floodlight(f, 1850.0, 1550.0, with_light=True)
    floodlight(f, -1850.0, -1550.0, with_light=False)
    # festoon poles hold the two light spans over the field (poles + caps, lantern at the top);
    # they stand 100 cm clear of the nearest trampoline enclosure
    for px, py in ((-1250.0, -630.0), (-1250.0, 630.0), (650.0, -630.0), (650.0, 630.0)):
        f.cyl("festoon_pole", "dark_metal", px, py, -14.0, 352.0, 5.0)
        f.ell("festoon_pole_cap", "dark_metal", px, py, 355.0, 7.0, 7.0, 7.0)
        f.ell("festoon_pole_lantern", "bulb_warm", px, py, 344.0, 6.0, 6.0, 8.0)
        bump("festoon poles")
    festoon(f, (-1250.0, -630.0, 340.0), (-1250.0, 630.0, 340.0), sag=45.0)
    festoon(f, (650.0, -630.0, 340.0), (650.0, 630.0, 340.0), sag=45.0)
    # a shade sail over the bench row: four poles and one sloped cream panel
    for px, py in ((-450.0, -1400.0), (750.0, -1400.0), (-450.0, -900.0), (750.0, -900.0)):
        f.cyl("shade_pole", "dark_metal", px, py, -14.0, 305.0, 5.0)
        f.ell("shade_pole_cap", "dark_metal", px, py, 308.0, 7.0, 7.0, 7.0)
        bump("shade poles")
    f.box("shade_sail", "awning_cream", 150.0, -1150.0, 300.0, 306.0, 1230.0, 530.0)
    f.box("shade_trim", "steel", 150.0, -1150.0, 294.0, 300.0, 1236.0, 536.0)
    bump("shade sails")
    # steps down from the plinth at the gate end and behind the foam pit, where it stands proud
    lx_edge = FP_LX0 - RIM
    step_flight(clear, f, lx_edge, 0.0, -1.0, 0.0, 360.0, min_z, f"{name} gate-end steps")
    lx_edge2 = FP_LX1 + RIM
    step_flight(clear, f, lx_edge2, 0.0, 1.0, 0.0, 360.0, min_z, f"{name} pit-back steps")
    bump("trampoline parks")
    return b


# ------------------------------------------------------------------ ground scan and spot search
GROUND_WORDS = ("deck", "paving", "pave", "sand", "lawn", "court", "plinth", "pad", "lot", "ground",
                "landscape", "terrain", "walk", "plaza", "floor", "slab", "boardwalk", "stone",
                "marble", "inlay")
BLOCK_WORDS = ("water", "pool", "lagoon", "roof", "podium", "glass", "umb", "cabana", "canopy", "pergola",
               "wall", "rail", "sign", "house", "gar_slab", "rt_deck", "htl_", "villa_body",
               "villa_core", "bc_house", "sofa", "chair", "lounger", "daybed", "table", "bench",
               "fire", "fountain", "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower", "topiary",
               "bar_counter", "bar_top", "bar_back", "counter", "road", "street", "avenue", "asphalt",
               "kerb", "curb", "lane", "junction", "crossing", "tram", "car_", "veh_", "rsrl", P)


def is_dry(label):
    """True when a traced hit names a surface a deck may stand on (never water, a road, a roof or furniture)."""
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


def in_keepout(x, y):
    """True when a candidate point falls in the River Walk keep-out (never build there)."""
    if RWK is not None:
        try:
            return bool(RWK.rw_keepout(x, y))
        except Exception:  # noqa: BLE001
            pass
    return -3290.0 <= x <= 20000.0 and -40000.0 <= y <= -12400.0


def try_spot(clear, cx, cy, yaw, max_range, min_z, what):
    """A spot check in two stages: 5 quick traces first, then the full grid under the plinth,
    then Clearance.is_clear, then a cross-check against city_clear's own ground trace. The
    candidate centre (cx, cy) is the field centre; the footprint centre is offset inside it.
    Returns (mn, mx, aabb) or (None, reason)."""
    if in_keepout(cx, cy):
        return None, "inside the River Walk keep-out"
    fcx, fcy = rel(cx, cy, yaw, FP_C_LX, FP_C_LY)
    ahw = (FP_W + 2 * RIM) / 2.0
    ahd = (FP_D + 2 * RIM) / 2.0
    # stage 1: centre and inset corners must all be dry (cheap reject before the full grid)
    quick = [(0.0, 0.0), (ahw - 200.0, ahd - 200.0), (-(ahw - 200.0), ahd - 200.0),
             (ahw - 200.0, -(ahd - 200.0)), (-(ahw - 200.0), -(ahd - 200.0))]
    qz = []
    for dx, dy in quick:
        wx = fcx + math.cos(math.radians(yaw)) * dx - math.sin(math.radians(yaw)) * dy
        wy = fcy + math.sin(math.radians(yaw)) * dx + math.cos(math.radians(yaw)) * dy
        if in_keepout(wx, wy):
            return None, "inside the River Walk keep-out"
        z, label = trace_point(wx, wy, [])
        if z is None:
            return None, "no ground under the plinth"
        if min_z is not None and z <= min_z:
            return None, f"at/below bay water under the plinth ({label} z {z:.0f})"
        if not is_dry(label):
            return None, f"water, roof, road or furniture under the plinth ({label})"
        qz.append(z)
    if max(qz) - min(qz) > max_range + 100.0:
        return None, f"ground varies over {max_range:.0f} cm"
    # stage 2: the full grid under the footprint and its rim
    zs = []
    nx = max(3, int(round((FP_W + 2 * RIM) / GRID)))
    ny = max(3, int(round((FP_D + 2 * RIM) / GRID)))
    for i in range(nx + 1):
        for j in range(ny + 1):
            dx = -ahw + (FP_W + 2 * RIM) * i / nx
            dy = -ahd + (FP_D + 2 * RIM) * j / ny
            wx = fcx + math.cos(math.radians(yaw)) * dx - math.sin(math.radians(yaw)) * dy
            wy = fcy + math.sin(math.radians(yaw)) * dx + math.cos(math.radians(yaw)) * dy
            z, label = trace_point(wx, wy, [])
            if z is None:
                return None, "no ground under the plinth"
            if min_z is not None and z <= min_z:
                return None, f"at/below bay water under the plinth ({label} z {z:.0f})"
            if not is_dry(label):
                return None, f"water, roof, road or furniture under the plinth ({label})"
            zs.append(z)
    mn, mx = min(zs), max(zs)
    if mx - mn > max_range:
        return None, f"ground varies over {max_range:.0f} cm"
    x0, x1, y0, y1 = rect_bounds(fcx, fcy, FP_W + 2 * RIM, FP_D + 2 * RIM, yaw)
    if not clear.is_clear(x0, x1, y0, y1, mn - PLINTH_BELOW - 20.0, mx + DECK_OVER + SITE_H,
                          margin=MARGIN):
        return None, "blocked (see Clearance log)"
    for dx, dy in quick:                       # stand on clear.ground, never on a guessed height
        wx = fcx + math.cos(math.radians(yaw)) * dx - math.sin(math.radians(yaw)) * dy
        wy = fcy + math.sin(math.radians(yaw)) * dx + math.cos(math.radians(yaw)) * dy
        gz = clear.ground(wx, wy)
        if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
            return None, "city_clear ground disagrees with the scan"
    return (mn, mx, (x0, x1, y0, y1)), None


def water_probe_bay(cx, cy, yaw):
    """True when open bay water (a water hit at/below the surface) lies within 120 m seaward of
    the footprint."""
    fcx, fcy = rel(cx, cy, yaw, FP_C_LX, FP_C_LY)
    r = math.radians(yaw)
    sx, sy = math.sin(r), -math.cos(r)        # world direction of local (0, -1)
    px, py = math.cos(r), math.sin(r)         # world direction of local (1, 0)
    base = FP_D / 2.0
    for lat in (-1200.0, 0.0, 1200.0):
        for k in range(500, 12001, 1000):
            x = fcx + sx * (base + k) + px * lat
            y = fcy + sy * (base + k) + py * lat
            z, label = trace_point(x, y, [])
            if z is not None and (z <= BAY_WATER_Z + 8.0 or "water" in label.lower()):
                return True
    return False


def water_probe_resort(cx, cy, yaw):
    """True when resort water (lagoon, beach-club or pool water by label) lies within 90 m of
    the footprint centre in any of the frame's four directions."""
    fcx, fcy = rel(cx, cy, yaw, FP_C_LX, FP_C_LY)
    for dx, dy in ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)):
        for k in range(1000, 9001, 1000):
            for lat in (-1000.0, 0.0, 1000.0):
                x, y = rel(fcx, fcy, yaw, dx * k - dy * lat, dy * k + dx * lat)
                z, label = trace_point(x, y, [])
                if z is not None and "water" in label.lower():
                    return True
    return False


def find_north_spot(clear, tally):
    """The first accepted spot on the north pad's natural shore (yaw 180), scanning south to
    north, west to east, or None."""
    yaw = 180.0
    ys = []
    y = NORTH_Y[0]
    while y <= NORTH_Y[1]:
        ys.append(y)
        y += 500.0
    xs = []
    x = NORTH_X[0]
    while x <= NORTH_X[1]:
        xs.append(x)
        x += 500.0
    for cy in ys:
        for cx in xs:
            got, reason = try_spot(clear, cx, cy, yaw, MAX_RANGE_NORTH, MIN_DRY_Z, "north shore")
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            if not water_probe_bay(cx, cy, yaw):
                tally["no bay water within 120 m seaward"] = tally.get("no bay water within 120 m seaward", 0) + 1
                continue
            mn, mx, aabb = got
            return {"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                    "max_range": MAX_RANGE_NORTH, "where": "north pad shore"}
    return None


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The cardinal yaw facing the district centre (r3_resort's convention), degrees."""
    cx, cy = block_centre(block)
    tx, ty = DP.DISTRICTS["resort"]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def block_offsets(lim):
    """Candidate centres round a block centre, nearest first."""
    offs = [(0.0, 0.0)]
    for step in (500.0, 1000.0, 1500.0):
        if lim >= step:
            for dx, dy in ((step, 0.0), (-step, 0.0), (0.0, step), (0.0, -step),
                           (step, step), (-step, step), (step, -step), (-step, -step)):
                offs.append((dx, dy))
    return offs


def find_resort_spot(clear, tally):
    """The first accepted spot on the Lagoon Resort blocks, centre-out per block
    (beach_resort.py's search), with resort water probed within 90 m, or None."""
    blocks = DP.theme_blocks("resort")
    centre = DP.DISTRICTS["resort"]["centre"]
    block_order = sorted(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                                           block_centre(bl)[1] - centre[1]))
    # inside the block's buildable square, including the footprint centre's offset from the field centre
    lim = OP.EDGE_KEEP * 2.0 - 100.0 - max(FP_W, FP_D) / 2.0 - RIM - 410.0
    offs = block_offsets(lim)
    for block in block_order:
        yaw = front_yaw(block)
        cxb, cyb = block_centre(block)
        for dx, dy in offs:
            cx, cy = cxb + dx, cyb + dy
            got, reason = try_spot(clear, cx, cy, yaw, MAX_RANGE_RESORT, None, f"resort block {block}")
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            if not water_probe_resort(cx, cy, yaw):
                tally["no resort water within 90 m"] = tally.get("no resort water within 90 m", 0) + 1
                continue
            mn, mx, aabb = got
            return {"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                    "max_range": MAX_RANGE_RESORT, "where": f"resort block {block}"}
    return None


def _ang_diff(a, b):
    d = (a - b) % 360.0
    return 360.0 - d if d > 180.0 else d


def find_far_spot(clear, tally):
    """The first accepted spot on the far coast's polar ring (angles outside the sea-channel
    sector, radii nearest the shore first), or None."""
    angles = []
    seen = set()
    a = 0.0
    step = 6.0
    while True:
        for cand in ((a,) if a == 0.0 else (a, -a)):
            v = cand
            while v < -44.0:
                v += 360.0
            while v >= 360.0:
                v -= 360.0
            if -44.0 <= v <= 184.0 and _ang_diff(v, CHANNEL_HEADING) >= CHANNEL_EXCLUDE and v not in seen:
                seen.add(v)
                angles.append(v)
        a += step
        if a >= 188.0:
            break
    for ang in angles:
        yaw = ang - 90.0
        th = math.radians(ang)
        for rad in FAR_RADII:
            cx, cy = rad * math.cos(th), rad * math.sin(th)
            got, reason = try_spot(clear, cx, cy, yaw, MAX_RANGE_FAR, MIN_DRY_Z, "far coast")
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            if not water_probe_bay(cx, cy, yaw):
                tally["no bay water within 120 m seaward"] = tally.get("no bay water within 120 m seaward", 0) + 1
                continue
            mn, mx, aabb = got
            return {"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                    "max_range": MAX_RANGE_FAR,
                    "where": f"far coast angle {ang:.0f} deg radius {rad:.0f}"}
    return None


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
    log(f"destroyed previous {P}* actors (this run only)")
    # allow_water: the north/far shores sit inside city_clear's coarse WATER plan rectangles;
    # the dry traces, level check and water probes in try_spot/water_probe_* keep every piece
    # on dry land (beach_north_pad.py / beach_far_coast.py precedent).
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    master = Batch()
    built = []
    tally_all = {}

    def claim_and_log(name, spot):
        x0, x1, y0, y1 = spot["aabb"]
        clear.claim(x0, x1, y0, y1, spot["mn"] - PLINTH_BELOW - 20.0, spot["mx"] + DECK_OVER + SITE_H)
        built.append((name, spot))
        log(f"built {name} at ({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f}, {spot['where']}, "
            f"ground {spot['mn']:.0f}..{spot['mx']:.0f}")

    # (name, finder, min_z for its step flights) in build order: north shore, resort, far coast
    finders = [(find_north_spot, MIN_DRY_Z), (find_resort_spot, None), (find_far_spot, MIN_DRY_Z)]
    plan = []
    for i, (finder, min_z) in enumerate(finders):
        tally = {}
        spot = finder(clear, tally)
        for k, v in tally.items():
            tally_all[k] = tally_all.get(k, 0) + v
        if spot is None:
            log(f"system {i}: no park found")
            continue
        plan.append((NAMES[len(plan)], spot, min_z))

    for name, spot, min_z in plan:
        rng = random.Random(9050 + len(built))
        fcx, fcy = rel(spot["cx"], spot["cy"], spot["yaw"], FP_C_LX, FP_C_LY)
        # re-check the exact footprint now (earlier parks' claims included) before building
        got, reason = try_spot(clear, spot["cx"], spot["cy"], spot["yaw"],
                               spot["max_range"], min_z, name)
        if got is None:
            log(f"skip {name}: spot no longer clear ({reason})")
            SKIPPED.append(name)
            continue
        try:
            park_batch = build_park(clear, rng, name, spot, min_z)
        except Exception:
            log(f"builder failed for {name} (park discarded, nothing merged)\n{traceback.format_exc()}")
            SKIPPED.append(name)
            continue
        master.merge(park_batch)
        claim_and_log(name, spot)
        log(f"  {name}: footprint centre ({fcx:.0f}, {fcy:.0f}), deck top z {spot['mx'] + DECK_OVER:.0f}, "
            f"frame yaw {spot['yaw']:.0f}")
    master.flush()
    log(f"parks built: {len(built)} ({', '.join(n for n, _ in built) or 'none'})")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    if tally_all:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally_all.items())))
    for key in ("trampoline parks", "trampolines", "trampoline legs", "net poles", "net cords",
                "field lanes", "foam pits", "foam cubes", "launch decks", "launch steps",
                "snack bars", "bar counters", "bar fins", "back bars", "bottles", "canopy posts",
                "canopy slats", "bar signs", "bar lanterns", "stools", "kegs", "bar extras",
                "high tables", "rail posts", "rail glass", "rail runs", "gate posts",
                "entry signs", "shoe cubbies", "cubby shoes", "benches", "shade poles",
                "shade sails", "palms", "palm planters", "planter beds", "lamps",
                "floodlights", "festoon poles", "festoon spans", "festoon bulbs",
                "plinths", "deck plates", "step flights", "signs", "lights"):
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
