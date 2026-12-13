"""par_beach_volleyball (SWARM.md job 404, label prefix pbvx_, folder City/Paradise/BeachVolleyball):
Beach volleyball courts on the wider beaches: nets, court lines, small bleachers, a beach bar
beside each set of courts.

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"
Ryan (Dec 13, beaches, word for word): "Get some nice beaches with all kinds of nice beach side
pools with bars in the pools and seating area's and gazebos and cabanas and that nice shit on
the beaches."
Job row, word for word: "Beach volleyball courts on the wider beaches: nets, court lines, small
bleachers, a beach bar beside each set of courts | pbvx_ | City/Paradise/BeachVolleyball |  | open"

Governing rules (SWARM.md "Water and Vegas touches (396-405)"): still Ryan's utopia rule, in new
places only. Additions only, your own prefix and folder, city_clear.Clearance before every piece,
stand on clear.ground(x, y), and where that finds nothing usable, skip the spot and log it.
Invented names, no people, no real brands, no browns on furniture. Never build on Ryan's tower or
inside another job's footprint; skip and log instead. "404 courts sit on sand only." Every
RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family).

What it builds: up to five court SETS (two full-size beach volleyball courts sharing one sand bed,
one bleacher bank and one beach bar). Each set:
  - a level sand bed 22.0 m (court length 16 m + 3 m free zones) x 27.0 m (two 8 m courts, a 3 m
    gap between their sidelines, 3 m free zones outside) on a stone plinth whose top follows the
    traced ground (sand top 16 cm over the highest traced point, plinth buried 100 cm under the
    lowest), pale-stone coping round the plinth, paver decks butt-jointed to the sand at the bar and
    bleacher ends, and stone steps down where the plinth stands over 25 cm proud. The courts sit
    on this sand bed and on nothing else: no court is laid on grass, paving or asphalt.
  - court 1 (net top 224 cm) landed white boundary tapes, court 2 (net top 212 cm) navy tapes:
    6 cm tapes butted at the corners, sidelines at +-400 cm from each court centre, end lines at
    +-800 cm, posts 100 cm outside the sidelines with base plates and caps, a 950 cm net with a
    7 cm top tape, a bottom tape, vertical and horizontal cords every 10 cm, white side bands and
    red/white antennae at the sidelines. Spare balls and a ball crate at the east end, team
    benches back to back in the gap between the courts.
  - small bleachers along the landward long side (three tiers, seat and foot planks on steel legs
    with diagonal braces, end steps, back and side rails, folded towels on the seats) and a lit
    "BEACH VOLLEYBALL" board on the back rail.
  - a beach bar beside the courts at the west end: fluted black counter with a stone top, warm LED
    strip and a brass foot rail, five stools, a back bar with three lit bottle shelves behind a
    teal glass back, a slatted canopy on stone posts with hanging lanterns and a lit invented-name
    sign, kegs, an ice chest, a towel rail, two high tables and an umbrella.
  - two palm planters, two shrub beds, slim path lamps and four floodlight poles (two carry real
    shadowless lights; the rest of the glow is emissive material).
All repeated parts are instanced (one actor per part+material, the beach_resort.py Batch pattern);
no engine-cube actors are spawned one by one and no generated meshes are built. Existing materials
only, first choice first, every path checked under unreal/Content/ on this branch; a missing one
stops the run before anything is destroyed.

Where (found at run time, nothing guessed in advance): the wider beaches only, in three systems,
each searched with trace checks before a spot is accepted:
  1. the north pad's natural shore (job 226/319 ground: x -6250..9750, y 40250..54750), courts
     length along the shore, bleachers landward (south), water probed within 120 m to the north;
  2. the Lagoon Resort blocks (district_plan.theme_blocks("resort"), beach_resort.py's block
     search), water probed within 90 m in the frame's four directions (lagoon/pool water);
  3. the far coast (tower_city_bay.coast()'s polar ring, radius 42-62 km, angles -42..182 degrees
     outside the north-east channel sector city_ocean.py cut), bleachers landward, water probed
     within 90 m toward the tower.
The narrow bayfront decks (jobs 271/318: a 4.5 m club strip plus a 3.4 m walkway) cannot hold a
22 x 27 m sand bed, so no court is forced onto them. A candidate is accepted only when every
traced point under the plinth is a trusted dry surface at least 60-180 cm level (per system),
never water, a road, a roof or furniture; for the bay shores every point is also above the bay
water surface (z -3750), and every traced point is cross-checked against clear.ground(). The whole
north/far search lies inside city_clear's coarse WATER plan rectangles, so the Clearance is built
with allow_water=True (the beach_north_pad.py / beach_far_coast.py precedent); the dry traces, the
level check and the water probes above are what keep every piece out of the water and on land, and
every box still passes Clearance.is_clear() before anything is built in it. Claimed boxes then keep
later sets (and later jobs) off earlier ones. One set is tried per name, in order: two on the north
shore, two at the resort, one on the far coast; a system that finds nothing is logged and skipped,
and the run ends cleanly with what fit. The scan ranges also stay clear of the River Walk keep-out
(rw_keepout: x -3290..20000, y -40000..-12400) by construction.

Safety: the only actors ever destroyed are pbvx_* from a previous run of this script (destroyed
after every material has loaded, so a missing asset leaves the old build intact). Nothing existing
is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_beach_volleyball.py"
Log: par_beach_volleyball.txt next to this script. Safe to re-run (destroys only pbvx_* first).
Model: Muse Ember 1.1 Free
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

P = "pbvx_"
FOLDER = "City/Paradise/BeachVolleyball"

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
    "int_bar": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_IntCream"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass_teal": ["/Game/Bay/MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "warm_glow": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "awning_red": [LX + "M_Lifex_AwningRed", SF + "MI_SF_AwningRed"],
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
    "bark": [LX + "MI_Lifex_BarkDark", PB + "MI_ParkX_BarkDark"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "frond": [LX + "M_Lifex_LeafA", PB + "MI_ParkX_Leaf_plane"],
}

# Invented names only (never a real business). One per set, taken in order.
NAMES = ["SPIKE & SALT", "THE NET HOUSE", "CORAL SPIKE", "TIDE LINE CLUB", "SANDHAWK BAR"]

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

RIM = 150.0            # a plinth runs this far past the site footprint on every side (cm)
SAND_OVER = 16.0       # sand top sits this far over the highest traced ground (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
GRID = 250.0           # ground-scan grid pitch under a footprint (cm)
MARGIN = 120.0         # clearance margin round a plinth (cm)
BAY_WATER_Z = -3750.0  # bay water surface (tower_city_bay.py / RULES.md)
MIN_DRY_Z = BAY_WATER_Z + 8.0   # bay-shore footprint traces must stay above this

# Site footprint in the local frame (origin at the sand-bed centre, lx along the courts'
# length, ly across the two courts, bleachers on the +ly side): the sand bed and its free
# zones, the paver decks at the bar (-lx) and bleacher (+ly) ends, nothing past these edges.
FP_LX0, FP_LX1 = -1850.0, 1150.0     # bar deck west edge .. sand east edge + 50
FP_LY0, FP_LY1 = -1450.0, 1850.0     # sand south edge - 100 .. bleacher back + 100
FP_W = FP_LX1 - FP_LX0               # 3000
FP_D = FP_LY1 - FP_LY0               # 3300
FP_C_LX = (FP_LX0 + FP_LX1) / 2.0    # -350, footprint centre offset from the sand centre
FP_C_LY = (FP_LY0 + FP_LY1) / 2.0    # +200
SITE_H = 900.0         # build height claimed over a set (floodlight heads top it)

SAND_LX, SAND_LY = 1100.0, 1350.0    # sand bed half sizes: 22.0 m x 27.0 m
COURT_CENTRES = (-550.0, 550.0)      # the two courts' ly centres (8 m courts, 3 m gap)
NET_TOPS = (224.0, 212.0)            # court 1 / court 2 net heights (men / women)

MAX_RANGE_NORTH = 150.0
MAX_RANGE_RESORT = 150.0
MAX_RANGE_FAR = 180.0

NORTH_X = (-4250.0, 8450.0)          # sand-centre candidate range on the north shore (yaw 180)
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pbvx_ actor to clean up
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
             "antenna", "bottle", "towel")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A set builds into its own Batch, merged only if
    its spot checks out, so a failed set leaves nothing behind."""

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
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def snapshot(self):
        return ({k: len(v) for k, v in self.q.items()}, len(self.texts), len(self.lights))

    def rollback(self, snap):
        counts, nt, nl = snap
        for k in [k for k in self.q if k not in counts]:
            del self.q[k]
        for k, n in counts.items():
            del self.q[k][n:]
        del self.texts[nt:]
        del self.lights[nl:]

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
    """A label that is unique in the run (a re-run destroys all pbvx_ actors first, so per-run is enough)."""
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

    def cone(self, label, mk, lx, ly, z0, z1, r, pitch=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, pitch)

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


# ------------------------------------------------------------------ ground, plinth, sand bed
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def platform(b, f, mn):
    """The set's stone plinth under the whole footprint (top 12 cm under the frame's oz, the sand
    top = highest traced ground + SAND_OVER), the sand bed on it (top = local z 0), paver decks
    flush with the sand at the bar and bleacher ends, and grey coping on the plinth edges.
    The frame must already stand at the sand-top z. Returns the sand-top z."""
    sand_top = f.oz
    plinth_top = sand_top - 12.0
    # footprint + rim, centred on the footprint centre, built in world coords on the batch
    fcx, fcy = f.world(FP_C_LX, FP_C_LY)
    pw, pd = FP_W + 2 * RIM, FP_D + 2 * RIM
    b.box("plinth", "stone", fcx, fcy, (mn - PLINTH_BELOW + plinth_top) / 2.0,
          pw, pd, plinth_top - (mn - PLINTH_BELOW), f.yaw)
    # sand bed: 12 cm of sand on the plinth top, butt-jointed to the paver decks beside it
    f.box("sand_bed", "sand", 0.0, 0.0, -12.0, 0.0, 2 * SAND_LX, 2 * SAND_LY)
    # bar-end paver deck (lx -1850..-1100), slabs segmented along ly with 6 cm joints
    for k in range(6):
        ly = -1125.0 + 450.0 * k
        f.box("bar_deck", "pavers", -1475.0, ly, -12.0, 0.0, 750.0, 444.0)
    # bleacher-end paver deck (ly 1350..1850), slabs segmented along lx with 6 cm joints
    for lx in (-900.0, -300.0, 300.0, 900.0):
        f.box("bleacher_deck", "pavers", lx, 1600.0, -12.0, 0.0, 594.0, 500.0)
    # grey coping beams on the plinth top edge, 4 cm proud of the sand/deck tops
    lx0, lx1 = FP_LX0 - RIM, FP_LX1 + RIM
    ly0, ly1 = FP_LY0 - RIM, FP_LY1 + RIM
    f.box("coping", "stone_white", (lx0 + lx1) / 2.0, ly0 + 15.0, -12.0, 4.0, lx1 - lx0, 30.0)
    f.box("coping", "stone_white", (lx0 + lx1) / 2.0, ly1 - 15.0, -12.0, 4.0, lx1 - lx0, 30.0)
    f.box("coping", "stone_white", lx0 + 15.0, (ly0 + ly1) / 2.0, -12.0, 4.0, 30.0, ly1 - ly0 - 60.0)
    f.box("coping", "stone_white", lx1 - 15.0, (ly0 + ly1) / 2.0, -12.0, 4.0, 30.0, ly1 - ly0 - 60.0)
    bump("plinth decks")
    bump("sand beds")
    return sand_top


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
    # fw/fd are the flight's extents along local lx/ly; rect_bounds turns them with the frame yaw
    x0, x1, y0, y1 = rect_bounds(cxw, cyw, fw, fd, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, gz - 40.0, f.oz, margin=0.0, what=what):
        return 0
    px, py = -out_ly, out_lx      # across direction in local coords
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
        clx = edge_lx + out_lx * (run / 2.0) + px * sgn * (width / 2.0 + 20.0)
        cly = edge_ly + out_ly * (run / 2.0) + py * sgn * (width / 2.0 + 20.0)
        if abs(out_lx) > 0.5:
            f.box("step_cheek", "stone", clx, cly, gz - 40.0 - f.oz, 8.0, run, 40.0)
        else:
            f.box("step_cheek", "stone", clx, cly, gz - 40.0 - f.oz, 8.0, 40.0, run)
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
        if i % 2 == 0:
            f.ell("bed_flower", "render", x + 18.0, ly - width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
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


def ball(f, lx, ly, zc):
    """A volleyball on the sand: a white sphere with navy patches."""
    f.ell("ball", "render", lx, ly, zc, 11.5, 11.5, 11.5)
    for dx, dy, dz in ((11.0, 0.0, 2.0), (-6.0, 9.0, 4.0), (-6.0, -9.0, -3.0)):
        f.ell("ball_patch", "paint_navy", lx + dx * 0.92, ly + dy * 0.92, zc + dz, 4.5, 4.5, 4.5)
    bump("volleyballs")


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


# ------------------------------------------------------------------ the courts
def build_court(f, rng, centre_ly, net_top, line_mk, tape_mk):
    """One beach volleyball court on the sand bed: boundary tapes, posts, net with cords and
    antennae. Court length along lx (end lines at +-800), width along ly (sidelines at
    centre +-400, posts at centre +-500), net across ly at lx 0."""
    # boundary tapes: sidelines run the full length; end lines butt between their inner edges
    for sgn in (-400.0, 400.0):
        f.box("court_line", line_mk, 0.0, centre_ly + sgn, 0.4, 1.6, 1612.0, 6.0)
    for sgn in (-800.0, 800.0):
        f.box("court_line", line_mk, sgn, centre_ly, 0.4, 1.6, 6.0, 794.0)
    bump("court line sets")
    # net posts with base plates and caps
    post_h = net_top + 31.0
    for sgn in (-500.0, 500.0):
        py = centre_ly + sgn
        f.cyl("net_post_base", "dark_metal", 0.0, py, 0.0, 4.0, 28.0)
        f.cyl("net_post", "steel", 0.0, py, 0.0, post_h, 6.0)
        f.cyl("net_post_pad", "dark_metal", 0.0, py, 15.0, 155.0, 9.5)   # padded lower post
        f.ell("net_post_cap", "dark_metal", 0.0, py, post_h + 3.0, 8.0, 8.0, 7.0)
        bump("net posts")
    # net: top tape, bottom tape, side bands, mesh cords every 10 cm
    mesh_bot = net_top - 100.0
    f.box("net_top_tape", tape_mk, 0.0, centre_ly, net_top - 7.0, net_top, 4.0, 960.0)
    f.box("net_bot_tape", tape_mk, 0.0, centre_ly, mesh_bot, mesh_bot + 6.0, 4.0, 960.0)
    for sgn in (-478.0, 478.0):
        f.box("net_side_band", "paint_white", 0.0, centre_ly + sgn, mesh_bot, net_top, 5.0, 6.0)
    ly = centre_ly - 470.0
    while ly <= centre_ly + 470.0:
        f.box("net_cord", "wire", 0.0, ly, mesh_bot + 6.0, net_top - 7.0, 1.2, 1.2)
        bump("net cords")
        ly += 10.0
    z = mesh_bot + 16.0
    while z <= net_top - 17.0:
        f.box("net_cord_h", "wire", 0.0, centre_ly, z, z + 1.2, 1.0, 950.0)
        bump("net cords")
        z += 10.0
    # top rope along the tape and short ties from the tape ends to the posts
    f.rod("net_top_rope", "wire", 0.0, centre_ly, net_top + 1.5, 980.0, 1.2, roll=90.0)
    for sgn in (-1.0, 1.0):
        f.bar("net_tie", "wire", 0.0, centre_ly + sgn * 478.0, net_top - 4.0,
              0.0, centre_ly + sgn * 500.0, post_h - 8.0, 1.6)
    # striped antennae at the sidelines, 80 cm above the tape
    for sgn in (-400.0, 400.0):
        ay = centre_ly + sgn
        for k in range(4):
            mk = "paint_red" if k % 2 == 0 else "paint_white"
            f.cyl("antenna", mk, 0.0, ay, net_top - 10.0 + 20.0 * k, net_top + 10.0 + 20.0 * k, 1.6)
        bump("antennae")
    bump("nets")


def build_bleachers(f, rng):
    """Three-tier bleachers along the landward (+ly) side: seat and foot planks on steel legs
    with diagonal braces, end steps, back and side rails, towels, and a lit board."""
    seat_lys = (1520.0, 1630.0, 1740.0)
    seat_hs = (50.0, 95.0, 140.0)
    for ly, h in zip(seat_lys, seat_hs):
        for k in range(12):        # seat and foot planks in 172 cm segments with 3 cm joints
            lx = -964.0 + 175.0 * k
            f.box("bleacher_seat", "stone_white", lx, ly, h - 6.0, h, 172.0, 45.0)
            f.box("bleacher_foot", "stone_light", lx, ly - 55.0, h - 30.0, h - 25.0, 172.0, 35.0)
        bump("bleacher planks", 24)
        for lx in range(-1040, 1041, 260):
            f.box("bleacher_leg", "dark_metal", float(lx), ly - 12.0, 0.0, h - 6.0, 8.0, 8.0)
            f.box("bleacher_leg", "dark_metal", float(lx), ly + 14.0, 0.0, h - 6.0, 8.0, 8.0)
            f.bar("bleacher_brace", "steel", float(lx), ly - 42.0, 6.0, float(lx), ly + 26.0, h - 10.0, 5.0)
            bump("bleacher legs")
    # end steps up the front of the tiers
    for sgn in (-1.0, 1.0):
        for k, (ly, top) in enumerate(((1478.0, 25.0), (1588.0, 70.0), (1698.0, 115.0))):
            f.box("bleacher_step", "stone_light", sgn * 1110.0, ly, 0.0, top, 110.0, 42.0)
            bump("bleacher steps")
    # back rail on posts behind the top tier, side rails closing both ends
    for lx in range(-1050, 1051, 210):
        f.box("bleacher_rail_post", "dark_metal", float(lx), 1815.0, 0.0, 245.0, 7.0, 7.0)
        bump("bleacher rail posts")
    f.rod("bleacher_rail_top", "steel", 0.0, 1815.0, 245.0, 2100.0, 3.5, pitch=90.0)
    f.rod("bleacher_rail_mid", "steel", 0.0, 1815.0, 150.0, 2100.0, 2.5, pitch=90.0)
    for sgn in (-1.0, 1.0):
        f.box("bleacher_side_post", "dark_metal", sgn * 1062.0, 1410.0, 0.0, 185.0, 7.0, 7.0)
        for z in (95.0, 185.0):
            f.rod("bleacher_side_rail", "steel", sgn * 1062.0, 1610.0, z, 430.0, 3.0, roll=90.0)
        bump("bleacher side rails")
    # lit board on two posts at the back rail, facing the courts (-ly)
    for lx in (-140.0, 140.0):
        f.box("board_post", "black", lx, 1828.0, 0.0, 255.0, 9.0, 9.0)
    f.box("board_panel", "dark_metal", 0.0, 1828.0, 190.0, 258.0, 340.0, 8.0)
    f.box("board_led", "warm_glow", 0.0, 1821.0, 186.0, 190.0, 316.0, 3.0)
    f.text("board", "BEACH VOLLEYBALL", 0.0, 1820.0, 224.0, 25.0, (255, 226, 180), yaw=180.0)
    bump("scoreboards")
    # folded towels left on the seats
    for lx, ly, h, mk in ((-700.0, 1522.0, 50.0, "awning_teal"), (-180.0, 1632.0, 95.0, "cushion"),
                          (420.0, 1522.0, 50.0, "awning_red"), (760.0, 1742.0, 140.0, "awning_teal")):
        f.box("bleacher_towel", mk, lx, ly, h, h + 7.0, 55.0, 40.0)
        bump("towels")
    bump("bleacher banks")


def build_bar(f, rng, name):
    """The beach bar at the west (-lx) end, front facing the courts (+lx): fluted counter,
    stools, back bar with lit bottle shelves, slatted canopy, lit name sign, festoon lights."""
    # counter: base behind a fluted black front, stone top with a warm LED strip, brass foot rail
    f.box("bar_base", "stone_light", -1420.0, 0.0, 10.0, 102.0, 70.0, 900.0)
    f.box("bar_plinth", "black", -1426.0, 0.0, 0.0, 10.0, 82.0, 890.0)
    f.box("bar_top", "stone_white", -1418.0, 0.0, 102.0, 109.0, 116.0, 940.0)
    ly = -430.0
    while ly <= 430.0:
        f.box("bar_fin", "black", -1382.0, ly, 14.0, 100.0, 5.0, 9.0)
        bump("bar fins")
        ly += 22.0
    f.box("bar_led", "warm_glow", -1362.0, 0.0, 98.0, 101.0, 3.0, 880.0)
    f.rod("bar_rail", "brass", -1310.0, 0.0, 28.0, 880.0, 3.0, roll=90.0)
    for ly in (-360.0, -120.0, 120.0, 360.0):
        f.bar("bar_rail_bracket", "brass", -1380.0, ly, 26.0, -1310.0, ly, 28.0, 2.2)
    bump("bar counters")
    for ly in (-360.0, -180.0, 0.0, 180.0, 360.0):
        stool(f, -1240.0, ly, "cushion" if ly % 360 == 0 else "awning_teal")
    f.light("bar_light", -1350.0, 0.0, 230.0, 500.0, 1400.0)
    # back bar: cabinet, teal glass back, uprights, three shelves with lit bottles
    f.box("backbar_cabinet", "dark_metal", -1720.0, 0.0, 0.0, 92.0, 55.0, 900.0)
    f.box("backbar_top", "stone_light", -1720.0, 0.0, 92.0, 98.0, 68.0, 920.0)
    f.box("backbar_glass", "glass_teal", -1743.0, 0.0, 108.0, 268.0, 4.0, 900.0)
    for sgn in (-1.0, 1.0):
        f.box("backbar_upright", "black", -1728.0, sgn * 435.0, 0.0, 272.0, 10.0, 10.0)
    bottle_mks = ("glass_teal", "brass", "render")
    for si, sz0 in enumerate((150.0, 190.0, 230.0)):
        f.box("backbar_shelf", "steel", -1732.0, 0.0, sz0 - 2.0, sz0 + 1.0, 26.0, 880.0)
        ly = -410.0
        i = 0
        while ly <= 410.0:
            mk = bottle_mks[(i + si) % 3]
            f.cyl("bottle", mk, -1732.0, ly, sz0 + 1.0, sz0 + 27.0, 3.2)
            f.cyl("bottle_neck", mk, -1732.0, ly, sz0 + 27.0, sz0 + 35.0, 1.3)
            bump("bottles")
            ly += 52.0
            i += 1
    bump("back bars")
    # canopy: four stone posts, beam ring, slatted roof with sky gaps, hanging lanterns, sign
    for lx in (-1200.0, -1800.0):
        for sgn in (-1.0, 1.0):
            f.cyl("canopy_post", "stone_white", lx, sgn * 520.0, 0.0, 268.0, 7.0)
            bump("canopy posts")
    for lx in (-1200.0, -1800.0):
        f.box("canopy_beam", "stone_white", lx, 0.0, 268.0, 282.0, 14.0, 1060.0)
    for sgn in (-1.0, 1.0):
        f.box("canopy_beam", "stone_white", -1500.0, sgn * 520.0, 268.0, 282.0, 614.0, 14.0)
    ly = -494.0
    while ly <= 494.0:
        f.box("canopy_slat", "awning_cream", -1500.0, ly, 282.0, 288.0, 640.0, 52.0)
        bump("canopy slats")
        ly += 88.0
    for ly in (-320.0, 0.0, 320.0):
        f.cyl("bar_lantern_wire", "wire", -1200.0, ly, 242.0, 268.0, 0.8)
        f.ell("bar_lantern", "bulb_warm", -1200.0, ly, 234.0, 6.0, 6.0, 8.0)
        bump("bar lanterns")
    plen = min(820.0, max(340.0, len(name) * 30.0 * 0.72 + 90.0))
    f.box("bar_sign_panel", "dark_metal", -1190.0, 0.0, 232.0, 276.0, 6.0, plen)
    f.box("bar_sign_trim", "warm_glow", -1186.0, 0.0, 228.0, 232.0, 4.0, plen - 20.0)
    f.text("bar_sign", name, -1182.0, 0.0, 254.0, 30.0, (255, 226, 180))
    bump("bar signs")
    festoon(f, (-1200.0, -360.0, 262.0), (-1200.0, 360.0, 262.0), sag=45.0)
    # kegs, ice chest and a bin at the back-bar ends
    for ly in (-585.0, 585.0):
        f.cyl("keg", "steel", -1700.0, ly, 0.0, 88.0, 30.0)
        f.cyl("keg_rim", "dark_metal", -1700.0, ly, 88.0, 94.0, 24.0)
        bump("kegs")
    f.box("ice_chest", "render", -1620.0, 585.0, 0.0, 52.0, 90.0, 60.0)
    f.box("ice_chest_lid", "steel", -1620.0, 585.0, 52.0, 57.0, 96.0, 66.0)
    f.cyl("bar_bin", "dark_metal", -1560.0, -585.0, 0.0, 62.0, 26.0)
    bump("bar extras")
    # towel rail on the north edge of the bar deck, towels hanging
    for ly in (1020.0, 1300.0):
        f.cyl("towel_post", "steel", -1180.0, ly, 0.0, 150.0, 3.0)
    f.rod("towel_rail", "steel", -1180.0, 1160.0, 150.0, 280.0, 2.5, roll=90.0)
    for ly, mk in ((1090.0, "awning_teal"), (1160.0, "cushion"), (1230.0, "awning_red")):
        f.box("towel", mk, -1180.0, ly, 58.0, 148.0, 3.0, 58.0)
        f.box("towel_fold", mk, -1180.0, ly, 146.0, 152.0, 9.0, 58.0)
    bump("towels")
    # two high tables with stools, an umbrella over the south one
    for ly, umb in ((-950.0, True), (950.0, False)):
        f.cyl("high_table_top", "table_top", -1450.0, ly, 88.0, 91.0, 48.0)
        f.cyl("high_table_stem", "black", -1450.0, ly, 3.0, 88.0, 3.5)
        f.cyl("high_table_foot", "black", -1450.0, ly, 0.0, 3.0, 30.0)
        stool(f, -1370.0, ly, "cushion")
        stool(f, -1530.0, ly, "awning_teal")
        if umb:
            umbrella(f, -1450.0, ly, "awning_teal")
        bump("high tables")
    bump("beach bars")


def floodlight(f, lx, ly, with_light):
    """A floodlight pole at a sand corner: base, tapered pole, tilted twin head aimed at the
    set centre, glowing underside. Two poles per set carry a real shadowless light."""
    f.cyl("flood_base", "dark_metal", lx, ly, -12.0, 14.0, 20.0)   # poles stand on the bare plinth rim corners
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


def build_set(clear, rng, name, spot, min_z):
    """One full set on its own Batch: plinth + sand bed, two courts, bleachers, bar, planting,
    lamps and floodlights, plus the two step flights. Raises on any builder error (the caller
    rolls the whole set back)."""
    b = Batch()
    mn = spot["mn"]
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"] + SAND_OVER, spot["yaw"])
    platform(b, f, mn)
    for centre_ly, net_top, line_mk, tape_mk in (
            (COURT_CENTRES[0], NET_TOPS[0], "paint_white", "paint_white"),
            (COURT_CENTRES[1], NET_TOPS[1], "paint_navy", "paint_white")):
        build_court(f, rng, centre_ly, net_top, line_mk, tape_mk)
    build_bleachers(f, rng)
    build_bar(f, rng, name)
    # balls: one at each net post, two in the crate at the east end of the gap between courts
    ball(f, 150.0, COURT_CENTRES[0] - 560.0, 12.0)
    ball(f, -220.0, COURT_CENTRES[1] + 560.0, 12.0)
    f.box("ball_crate", "dark_metal", 1020.0, 0.0, 0.0, 38.0, 80.0, 55.0)
    f.box("ball_crate_rim", "steel", 1020.0, 0.0, 38.0, 42.0, 86.0, 61.0)
    ball(f, 1005.0, -12.0, 46.0)
    ball(f, 1035.0, 14.0, 48.0)
    bump("ball crates")
    # team benches back to back in the gap between the courts
    bench(f, -350.0, -58.0, -90.0)
    bench(f, -350.0, 58.0, 90.0)
    bench(f, 350.0, -58.0, -90.0)
    bench(f, 350.0, 58.0, 90.0)
    # planting and lights
    palm_planter(f, rng, -1720.0, -1180.0)
    palm_planter(f, rng, -1720.0, 1180.0)
    planter_bed(f, rng, -500.0, -1520.0, -12.0, 900.0, 130.0)   # south beds stand on the bare plinth rim
    planter_bed(f, rng, 600.0, -1520.0, -12.0, 900.0, 130.0)
    lamp_post(f, -1150.0, 1900.0, light=False)
    lamp_post(f, 1150.0, 1900.0, light=False)
    lamp_post(f, -1900.0, -1300.0, light=True)
    floodlight(f, -1220.0, -1470.0, with_light=True)
    floodlight(f, 1220.0, 1470.0, with_light=True)
    floodlight(f, 1220.0, -1470.0, with_light=False)
    floodlight(f, -1220.0, 1470.0, with_light=False)
    # steps down from the plinth at the bar end and behind the bleachers, where it stands proud
    lx_edge = FP_LX0 - RIM
    step_flight(clear, f, lx_edge, 0.0, -1.0, 0.0, 360.0, min_z, f"{name} bar-end steps")
    ly_edge = FP_LY1 + RIM
    step_flight(clear, f, 0.0, ly_edge, 0.0, 1.0, 360.0, min_z, f"{name} bleacher-back steps")
    bump("court sets")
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
    """True when a traced hit names a surface a sand bed may stand on (never water, a road, a roof or furniture)."""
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


def try_spot(clear, cx, cy, yaw, max_range, min_z, what):
    """A spot check in two stages: 5 quick traces first, then the full grid under the plinth,
    then Clearance.is_clear, then a cross-check against city_clear's own ground trace. The
    candidate centre (cx, cy) is the sand-bed centre; the footprint centre is offset inside it.
    Returns (mn, mx, aabb) or (None, reason)."""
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
    if not clear.is_clear(x0, x1, y0, y1, mn - PLINTH_BELOW - 20.0, mx + SAND_OVER + SITE_H,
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
    the footprint: seaward is local -ly (the side opposite the bleachers)."""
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


def find_north_spots(clear, want, tally):
    """The first `want` accepted spots on the north pad's natural shore (yaw 180: bleachers
    landward to the south, water probed to the north), scanning south to north, west to east."""
    found = []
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
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 5000.0 for s in found):
                continue
            got, reason = try_spot(clear, cx, cy, yaw, MAX_RANGE_NORTH, MIN_DRY_Z, "north shore")
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            if not water_probe_bay(cx, cy, yaw):
                tally["no bay water within 120 m seaward"] = tally.get("no bay water within 120 m seaward", 0) + 1
                continue
            mn, mx, aabb = got
            found.append({"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                          "max_range": MAX_RANGE_NORTH, "where": "north pad shore"})
            if len(found) >= want:
                return found
    return found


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


def find_resort_spots(clear, want, tally):
    """The first `want` accepted spots on the Lagoon Resort blocks, centre-out per block
    (beach_resort.py's search), with resort water probed within 90 m."""
    found = []
    blocks = DP.theme_blocks("resort")
    centre = DP.DISTRICTS["resort"]["centre"]
    block_order = sorted(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                                           block_centre(bl)[1] - centre[1]))
    # inside the block's buildable square, including the footprint centre's offset from the sand centre
    lim = OP.EDGE_KEEP * 2.0 - 100.0 - max(FP_W, FP_D) / 2.0 - RIM - 410.0
    offs = block_offsets(lim)
    for block in block_order:
        if len(found) >= want:
            break
        yaw = front_yaw(block)
        cxb, cyb = block_centre(block)
        for dx, dy in offs:
            if len(found) >= want:
                break
            cx, cy = cxb + dx, cyb + dy
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 5000.0 for s in found):
                continue
            got, reason = try_spot(clear, cx, cy, yaw, MAX_RANGE_RESORT, None, f"resort block {block}")
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            if not water_probe_resort(cx, cy, yaw):
                tally["no resort water within 90 m"] = tally.get("no resort water within 90 m", 0) + 1
                continue
            mn, mx, aabb = got
            found.append({"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                          "max_range": MAX_RANGE_RESORT, "where": f"resort block {block}"})
            break        # one set per block; move on so the sets spread over the resort
    return found


def _ang_diff(a, b):
    d = (a - b) % 360.0
    return 360.0 - d if d > 180.0 else d


def find_far_spot(clear, tally):
    """The first accepted spot on the far coast's polar ring (angles outside the sea-channel
    sector, radii nearest the shore first; yaw = angle - 90 puts the bleachers landward and
    the water probe seaward toward the tower), or None."""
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
        clear.claim(x0, x1, y0, y1, spot["mn"] - PLINTH_BELOW - 20.0, spot["mx"] + SAND_OVER + SITE_H)
        built.append((name, spot))
        log(f"built {name} at ({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f}, {spot['where']}, "
            f"ground {spot['mn']:.0f}..{spot['mx']:.0f}")

    # (name, finder, min_z for its step flights) in build order: north shore x2, resort x2, far coast x1
    plan = []
    tally = {}
    north = find_north_spots(clear, 2, tally)
    for spot in north:
        plan.append((NAMES[len(plan)], spot, MIN_DRY_Z))
    if len(north) < 2:
        log(f"north shore: {len(north)} of 2 sets found")
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v
    tally = {}
    resort = find_resort_spots(clear, 2, tally)
    for spot in resort:
        plan.append((NAMES[len(plan)], spot, None))
    if len(resort) < 2:
        log(f"Lagoon Resort: {len(resort)} of 2 sets found")
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v
    tally = {}
    far = find_far_spot(clear, tally)
    if far is not None:
        plan.append((NAMES[len(plan)], far, MIN_DRY_Z))
    else:
        log("far coast: no set found")
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v

    for name, spot, min_z in plan:
        rng = random.Random(4000 + len(built))
        fcx, fcy = rel(spot["cx"], spot["cy"], spot["yaw"], FP_C_LX, FP_C_LY)
        # re-check the exact footprint now (earlier sets' claims included) before building
        got, reason = try_spot(clear, spot["cx"], spot["cy"], spot["yaw"],
                               spot["max_range"], min_z, name)
        if got is None:
            log(f"skip {name}: spot no longer clear ({reason})")
            SKIPPED.append(name)
            continue
        try:
            built_batch = build_set(clear, rng, name, spot, min_z)
        except Exception:
            log(f"builder failed for {name} (set discarded, nothing merged)\n{traceback.format_exc()}")
            SKIPPED.append(name)
            continue
        master.merge(built_batch)
        claim_and_log(name, spot)
        log(f"  {name}: footprint centre ({fcx:.0f}, {fcy:.0f}), sand top z {spot['mx'] + SAND_OVER:.0f}, "
            f"frame yaw {spot['yaw']:.0f}")
    master.flush()
    log(f"court sets built: {len(built)} ({', '.join(n for n, _ in built) or 'none'})")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    if tally_all:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally_all.items())))
    for key in ("court sets", "nets", "net posts", "antennae", "court line sets", "bleacher banks",
                "bleacher legs", "bleacher planks", "bleacher steps", "bleacher rail posts", "bleacher side rails", "scoreboards",
                "beach bars", "bar counters", "bar fins", "back bars", "bottles", "canopy posts",
                "canopy slats", "bar signs", "bar lanterns", "stools", "kegs", "towels",
                "high tables", "volleyballs", "ball crates", "benches", "palms", "palm planters",
                "planter beds", "lamps", "floodlights", "festoon spans", "festoon bulbs",
                "plinth decks", "sand beds", "step flights", "signs", "lights"):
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
