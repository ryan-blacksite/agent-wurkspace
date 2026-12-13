"""par_kayak_launches (SWARM.md job 408, label prefix pkyx_, folder City/Paradise/KayakLaunches):
Kayak and paddleboard launches on calm bay coves and the lakeside: rental huts, racks of
boards and kayaks, a short dock, a smoothie bar.

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"
Job row, word for word: "Kayak and paddleboard launches on calm bay coves and the lakeside:
rental huts, racks of boards and kayaks, a short dock, a smoothie bar | pkyx_ |
City/Paradise/KayakLaunches |  | open"

Governing rules (SWARM.md "Island evenings (406-415, Dec 13)"): still Ryan's utopia rule, in new
places only. Additions only, your own prefix and folder, city_clear.Clearance before every piece,
stand on clear.ground(x, y), and where that finds nothing usable, skip the spot and log it.
Invented names, no people, no real brands, no browns on furniture. Never build on Ryan's tower or
inside another job's footprint; skip and log instead. 408 stays off the River Walk keep-out
(rw_keepout.py), shipping lanes, the port piers and the marina berths, and never cuts a beach built
by 318-323 or a pier from 392. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar,
cross-check by another AI family).

What it builds: up to three launch sites (two on calm bay coves on the north pad's natural shore,
one on the lakeside lake edge), each a whole site or nothing. Each site:
  - a stone-edged paver launch pad with a gravel bed under the racks, and stone steps down where
    the pad stands proud of the shore;
  - a rental hut (planked deck, posts, slatted roof with a gutter, open counter front, glazed
    lit back wall, shelves of folded life vests, paddles on the side wall, lit invented-name
    fascia, menu board);
  - an A-frame kayak rack with four kayaks (bright hulls, dark cockpits) and a standing rack of
    five paddleboards with fins;
  - a short finger dock (staggered planks on joists, paired piles with rope wraps and fenders,
    horned cleats, life-ring post, swim ladder, dock light) reaching toward the probed water,
    two kayaks floating alongside, three mooring buoys;
  - a smoothie bar (counter canopy, lit glazed back bar, blenders, fruit crates, stools on the
    customer side, menu board, two umbrella tables, festoon lights);
  - a life-vest rail and paddle bin by the dock root, an entrance totem, palms, benches facing
    the water, planter beds, bollard path lamps. Repeated parts are instanced (one ISM actor per
    part); point lights cast no shadows and are capped, the rest of the glow is emissive.
Existing materials only, first choice first, every path checked under unreal/Content/ on this
branch; a missing one stops the run before anything is destroyed.

Photoreal pass (SWARM.md job 524, a different AI family from the author): real meshes where the
project kit has one (the palms are SM_ext_palm, sized from its own bounds), real thickness on
every slab (planked decks and docks with staggered joints and a fascia edge, counter tops,
sign boxes), lit glass (warm-lit glazed back bars and display shelves behind real glass), no
browns (grey composite decking, cream canvas, white stone, brushed steel and black metal; no
timber, tan or bronze-brown), no people. Kayaks get a flat deck, a recessed cockpit with a rim,
a seat and foot braces; paddleboards get a rail band, a segmented traction pad and a leash; the
dock gets joists, rope-wrapped piles, horned cleats, a vertical life ring and a dock light. What
the original placed, it still places where it placed it; the few things that were plainly wrong
(stools behind the bar counter, signs turned along the pad instead of facing the water, a kayak
buried behind the entrance totem, menu boards floating 4 cm over the paving) were fixed and
logged, and the hut and bar decks were raised 4 cm off the paving and sized so everything that
stands on them stands on planks.

Where (found at run time, nothing guessed in advance):
  - bay coves: the north pad's natural shore (x -4250..8450, y 42500..51000, yaw 180 so the dock
    faces north into the water), dry level traced shore with bay water probed 24-38 m seaward,
    traces above the bay surface (z -3750);
  - lakeside: ring-3 lakeside blocks (A-D x N8-N9), any of four cardinal yaws, dry level shore
    with lake water probed 24-38 m seaward (the dock head lands ~2 m past it).
Every candidate is refused when it overlaps a hard exclusion (River Walk keep-out, bay piers,
marina berths, port search water, day-club islands, party barges), when any trace is wet, a road,
a roof or furniture, or when Clearance.is_clear fails; claimed boxes keep later sites off earlier
ones. A system that finds nothing is logged and skipped, and the run ends cleanly with what fit.

Safety: the only actors ever destroyed are pkyx_* from a previous run of this script (destroyed
after every material and mesh has loaded, so a missing asset leaves the old build intact). Nothing existing
is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_kayak_launches.py"
Log: par_kayak_launches.txt next to this script. Safe to re-run (destroys only pkyx_* first).
Model: SubQ Savant 1.4 (photoreal pass; base script by Muse Spark 1.3)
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

P = "pkyx_"
FOLDER = "City/Paradise/KayakLaunches"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
PB = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"
TR = "/Game/City/Traffic/"
FU = "/Game/City/Furniture/"
EX = "/Game/Materials/Exterior/"
BAY = "/Game/Bay/"

# Existing materials only, first choice first. A key with nothing loadable stops the run
# before anything is destroyed (RULES checklist item 8). Every path below was verified
# under unreal/Content/ on this branch.
MATS = {
    "timber": [FU + "M_Furn_DarkMetal", SF + "MI_SF_BlackMetal"],
    "timber_light": [SF + "MI_SF_PaintCream", PL + "M_PLZ_White"],
    "deck": [PL + "M_PLZ_Concrete", SF + "MI_SF_Deck"],
    "pale": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone": [PL + "M_PLZ_Stone", SF + "MI_SF_Stone"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "gravel": [PL + "M_PLZ_Concrete", LX + "M_Lifex_PaverField"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "darkmetal": [FU + "M_Furn_DarkMetal", SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "glass": [SF + "MI_SF_Glass", FU + "M_Furn_Glass"],
    "lit": [RB + "M_RB_LitWarm", SG + "M_SGN_GlowWarm"],
    "hull_navy": [TR + "M_Traf_Paint_navy", SF + "MI_SF_PaintNavy"],
    "hull_red": [TR + "M_Traf_Paint_red", TR + "M_Traf_Paint_rosso"],
    "hull_pearl": [TR + "M_Traf_Paint_perla", TR + "M_Traf_Paint_argento"],
    "hull_green": [TR + "M_Traf_Paint_green", TR + "M_Traf_Paint_verde"],
    "hull_blue": [TR + "M_Traf_Paint_blue", SF + "MI_SF_PaintNavy"],
    "hull_cream": [TR + "M_Traf_Paint_perla", TR + "M_Traf_Paint_argento"],
    "board_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "board_cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "vest_orange": [LX + "M_Lifex_FruitOrange", LX + "M_Lifex_AwningRed"],
    "vest_yellow": [LX + "M_Lifex_FruitYellow", LX + "M_Lifex_UmbCream"],
    "vest_red": [LX + "M_Lifex_FruitRed", LX + "M_Lifex_FlowerRed"],
    "counter_glow": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "menu": [SG + "M_SGN_PanelWhite", PL + "M_PLZ_White"],
    "fruit_green": [LX + "M_Lifex_FruitGreen"],
    "fruit_red": [LX + "M_Lifex_FruitRed"],
    "fruit_yellow": [LX + "M_Lifex_FruitYellow"],
    "tabletop": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "white": [FU + "M_Furn_White", PL + "M_PLZ_White"],
    "rope": [LX + "M_Lifex_Wire", SF + "MI_SF_BlackMetal"],
    "leaf": [LX + "M_Lifex_LeafA", PL + "M_PLZ_LeafA"],
    "leaf2": [PL + "M_PLZ_LeafB", PB + "MI_ParkX_Leaf_lime"],
    "shrub": [PL + "M_PLZ_Shrub", PB + "MI_ParkX_Leaf_shrub_a"],
    "bark": [LX + "M_Lifex_Bark", PB + "MI_ParkX_BarkDark"],
    "palm_bark": [EX + "M_Ext_PalmBark", LX + "M_Lifex_Bark"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "grass": [PB + "MI_ParkX_Grass", RB + "M_RBT_Lawn"],
}

# Real project meshes for the photoreal pass (loaded before anything is destroyed, each with
# its built fallback). Every path checked under unreal/Content/ on this branch.
MESH = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",     # pivot at the base, height read from its bounds
}
MS = {}                 # mesh key -> loaded mesh (load_meshes)
PALM_H = [470.0]        # SM_ext_palm height at scale 1, read from its bounds in load_meshes

NAMES = ["TIDE & TIMBER", "PADDLE HOUSE", "STILLWATER"]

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

RIM = 150.0            # a pad runs this far past the site footprint on every side (cm)
PAD_OVER = 14.0        # pad top sits this far over the highest traced ground (cm)
PLINTH_BELOW = 100.0   # a pad starts this far under the lowest ground, so nothing floats (cm)
GRID = 250.0           # ground-scan grid pitch under a footprint (cm)
MARGIN = 120.0         # clearance margin round a pad (cm)
BAY_WATER_Z = -3750.0  # bay water surface (tower_city_bay.py / RULES.md)
MIN_DRY_Z = BAY_WATER_Z + 8.0

# Site layout in the local frame (origin at the site centre, water toward local -ly):
# the launch pad (dry land, traced) holds the hut, racks, bar and dressing; the finger dock
# runs seaward from the pad edge (local lx -200) past the probed waterline.
PAD_LX0, PAD_LX1 = -1950.0, 1950.0      # pad edges in local lx (plinth + RIM past these)
PAD_LY0, PAD_LY1 = -750.0, 2300.0       # pad edges in local ly (the dock leaves the ly0 edge, totem inside)
DOCK_LX = -200.0                        # dock centre line in local lx
DOCK_ROOT_LY = -400.0                   # dock frame origin (the deck now starts at the pad edge)
SITE_H = 700.0          # build height claimed over a site (roof signs top it)

# The probed water must lie this far seaward of the site centre (cm): near enough for a
# short dock to reach, far enough that the pad stays dry. The dock head lands ~2 m past it.
WATER_NEAR, WATER_FAR = 2400.0, 3800.0

MAX_RANGE_BAY = 200.0   # max traced-ground spread under a bay-cove pad (cm)
MAX_RANGE_LAKE = 250.0  # max traced-ground spread under a lakeside pad (cm)

BAY_X = (-4250.0, 8450.0)     # shore-centre candidate range on the north shore
BAY_Y = (42500.0, 51000.0)

# Hard exclusions (x0, x1, y0, y1): the bay piers, the marina berths, the port search water,
# the day-club islands and the party barges (par_boardwalk.py / par_island_clubs.py).
EXCL_RECTS = [
    ("bay pier 1 deck", 6300.0, 10900.0, 1200.0, 2200.0),
    ("bay pier 2 deck", 6300.0, 10200.0, -4800.0, -3800.0),
    ("marina berths", 6200.0, 17700.0, 5400.0, 12100.0),
    ("port search water", 9000.0, 25000.0, 11000.0, 33000.0),
    ("SOLSTICE CAY island", 11950.0, 18050.0, -7800.0, -3200.0),
    ("PALMIRA CAY island", 16950.0, 23050.0, -3800.0, 800.0),
    ("CORALINE CAY island", 18450.0, 24550.0, 1200.0, 5800.0),
    ("NEON TIDE barge", 19900.0, 24100.0, 1300.0, 3700.0),
    ("VELVET CURRENT barge", 18400.0, 22600.0, -4700.0, -2300.0),
    ("GOLDEN WAKE barge", 19900.0, 24100.0, -8700.0, -6300.0),
    ("HARBOUR LIGHT barge", 18400.0, 22600.0, 4300.0, 6700.0),
]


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


def load_meshes():
    """Real project meshes when they exist (each has a built fallback). Loaded before anything is
    destroyed, so a missing mesh only loses its upgrade, never the old build. The palm's height
    comes from its own bounds."""
    for key, path in MESH.items():
        if not eal.does_asset_exist(path):
            log(f"mesh {key}: {path} missing, the built fallback is used")
            continue
        sm = unreal.load_asset(path)
        if sm is None:
            log(f"mesh {key}: {path} did not load, the built fallback is used")
            continue
        MS[key] = sm
        if key == "palm":
            try:
                bb = sm.get_bounding_box()
                PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
            except Exception as e:  # noqa: BLE001
                log(f"  note: palm bounds not read ({e}); assuming {PALM_H[0]:.0f} cm")
    log(f"meshes: {len(MS)} of {len(MESH)} real kit meshes loaded ({', '.join(sorted(MS)) or 'none'})"
        + (f"; palm {PALM_H[0]:.0f} cm tall at scale 1" if "palm" in MS else ""))


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent).
    mat None keeps the mesh's own material slots (a real kit mesh)."""
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pkyx_ actor to clean up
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
    if mat is not None:
        comp.set_material(0, mat)
        base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
        if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
            _flagged.add(base.get_path_name())
            try:
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    return a


NO_SHADOW = ("glow", "led", "bulb", "wire", "sign", "sand", "paint", "line", "cord", "tape",
             "bottle", "vest", "menu", "fruit", "blender", "glass", "lit")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A site builds into its own Batch, merged only if
    its spot checks out, so a failed site leaves nothing behind."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def mesh(self, label, key, x, y, z, yaw=0.0, s=1.0, sy=None, sz=None, mk=None):
        """A real kit mesh from MS (a no-op returning False when it did not load, so the caller
        builds its fallback). mk None keeps the mesh's own material slots."""
        if key not in MS:
            return False
        sy = s if sy is None else sy
        sz = s if sz is None else sz
        self._put(label, MESH[key], mk, xform(x, y, z, yaw, 0.0, 0.0, s, sy, sz))
        return True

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

    MAX_LIGHTS = 5          # per site (hut, dock, bar, two bollards): everything past this is emissive only

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        if len(self.lights) >= self.MAX_LIGHTS:
            log(f"  light cap reached, {label} skipped (its glow stays emissive)")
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
        for (label, mesh, mk), ts in sorted(self.q.items(),
                                           key=lambda kv: (kv[0][0], kv[0][2] or "", kv[0][1])):
            shadow = mk is None or not any(w in mk for w in NO_SHADOW)
            tag = mk if mk is not None else "kit"
            ism_actor(f"{label}_{tag}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_USED_LABELS = set()


def uniq(label):
    """A label that is unique in the run (a re-run destroys all pkyx_ actors first, so per-run is enough)."""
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
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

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


# ------------------------------------------------------------------ ground, pad, steps
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def build_platform(b, f, mn):
    """Stone pad + paver field + gravel rack bed + coping. Returns the pad-top z (= f.oz)."""
    pad_top = f.oz
    plinth_top = pad_top - 12.0
    fcx, fcy = f.world((PAD_LX0 + PAD_LX1) / 2.0, (PAD_LY0 + PAD_LY1) / 2.0)
    pw, pd = (PAD_LX1 - PAD_LX0) + 2 * RIM, (PAD_LY1 - PAD_LY0) + 2 * RIM
    b.box("pad_plinth", "stone", fcx, fcy, (mn - PLINTH_BELOW + plinth_top) / 2.0,
          pw, pd, plinth_top - (mn - PLINTH_BELOW), f.yaw)
    # a stone setting bed, 3 cm under the paver tops, so every joint reads 3 cm deep and not as a
    # trench down to the plinth (four strips round the gravel rack bed, which fills the middle)
    gx0, gx1, gy0, gy1 = -147.0, 1347.0, -147.0, 1647.0     # exactly the paver courses the bed replaces
    for (bx0, bx1, by0, by1) in ((PAD_LX0, PAD_LX1, PAD_LY0, gy0), (PAD_LX0, PAD_LX1, gy1, PAD_LY1),
                                (PAD_LX0, gx0, gy0, gy1), (gx1, PAD_LX1, gy0, gy1)):
        f.box("pad_bed", "stone", (bx0 + bx1) / 2.0, (by0 + by1) / 2.0, -12.0, -3.0, bx1 - bx0, by1 - by0)
    # paver field, 294 cm slabs with 6 cm joints and a darker border course round the edge; the
    # gravel rack bed takes the place of every course that would overlap it, at the same grade
    for i in range(13):
        lx = -1800.0 + 300.0 * i
        for j in range(9):
            ly = -600.0 + 300.0 * j
            if gx0 <= lx - 147.0 and lx + 147.0 <= gx1 and gy0 <= ly - 147.0 and ly + 147.0 <= gy1:
                continue
            mk = "stone" if (i in (0, 12) or j in (0, 8)) else "pavers"
            f.box("pad_paver", mk, lx, ly, -3.0, 0.0, 294.0, 294.0)
    # gravel bed under the racks: its top is the pad grade, so every rack foot stands on it
    f.box("rack_gravel", "gravel", (gx0 + gx1) / 2.0, (gy0 + gy1) / 2.0, -12.0, 0.0, gx1 - gx0, gy1 - gy0)
    # grass apron inside the landward pad edge, under the coping at its end
    f.box("pad_apron", "grass", 0.0, 2070.0, -12.0, -4.0, 3600.0, 460.0)
    # pale coping round the pad edge, 4 cm proud of the paving
    lx0, lx1 = PAD_LX0, PAD_LX1
    ly0, ly1 = PAD_LY0, PAD_LY1
    f.box("pad_coping", "pale", (lx0 + lx1) / 2.0, ly0 + 15.0, -12.0, 4.0, lx1 - lx0, 30.0)
    f.box("pad_coping", "pale", (lx0 + lx1) / 2.0, ly1 - 15.0, -12.0, 4.0, lx1 - lx0, 30.0)
    f.box("pad_coping", "pale", lx0 + 15.0, (ly0 + ly1) / 2.0, -12.0, 4.0, 30.0, ly1 - ly0 - 60.0)
    f.box("pad_coping", "pale", lx1 - 15.0, (ly0 + ly1) / 2.0, -12.0, 4.0, 30.0, ly1 - ly0 - 60.0)
    bump("launch pads")
    return pad_top


def step_flight(clear, f, edge_lx, edge_ly, out_lx, out_ly, width, min_z, what):
    """Stone steps from a pad edge down to the traced ground, when the pad stands more than
    25 cm proud there. Treads 34 cm, risers up to 17 cm. Returns the tread count (or 0)."""
    gx, gy = f.world(edge_lx + out_lx * 260.0, edge_ly + out_ly * 260.0)
    gz = clear.ground(gx, gy)
    if gz is None:
        log(f"  steps at {what}: no ground outside the pad, none built")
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
    cxw, cyw = f.world(edge_lx + out_lx * (run / 2.0 + 4.0), edge_ly + out_ly * (run / 2.0 + 4.0))
    fw, fd = (run + 8.0, width + 80.0) if abs(out_lx) > 0.5 else (width + 80.0, run + 8.0)
    x0, x1, y0, y1 = rect_bounds(cxw, cyw, fw, fd, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, gz - 40.0, f.oz, margin=0.0, what=what):
        return 0
    px, py = -out_ly, out_lx      # across direction in local coords
    for k in range(n - 1):        # tread k stands (k + 1) risers below the deck top
        clx = edge_lx + out_lx * (17.0 + 34.0 * k)
        cly = edge_ly + out_ly * (17.0 + 34.0 * k)
        top = -rise * (k + 1)     # local z of this tread's top (deck top is 0)
        bot = gz - 40.0 - f.oz
        if abs(out_lx) > 0.5:
            f.box("step_tread", "pale", clx, cly, bot, top, 34.0, width)
        else:
            f.box("step_tread", "pale", clx, cly, bot, top, width, 34.0)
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
def palm(f, rng, lx, ly, z0, h):
    """A tall palm: the project's real SM_ext_palm mesh when it loads (sized from its own
    bounds), otherwise a slim ringed trunk with a slight lean and a full crown of drooping
    two-segment fronds."""
    turn = rng.uniform(0.0, 360.0)
    if "palm" in MS:
        wx, wy = f.world(lx, ly)
        s = h / PALM_H[0]
        f.b.mesh("palm", "palm", wx, wy, f.oz + z0, f.yaw + turn, s=s, sz=s * rng.uniform(0.96, 1.06))
        bump("palms")
        return
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    segs = 7
    sh = (h - 60.0) / segs
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "palm_bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        f.cyl("palm_ring", "palm_bark", x + dx, y + dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh + 0.5, r + 2.5)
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
        f.boxc("palm_frond", "leaf", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0, l1, 64.0, 4.0,
               yaw=a, pitch=p, roll=rl)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 40.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "leaf", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0, l2, 40.0, 4.0,
               yaw=a, pitch=p2, roll=rl)
    bump("palms")


def planter_bed(f, rng, lx, ly, z0, length, width):
    """A long low stone planter (hollow walls, coping lip) with clipped shrubs and a flower edge
    (length along local lx)."""
    t = 16.0
    for sy in (-(width - t) / 2.0, (width - t) / 2.0):
        f.box("bed_wall", "stone", lx, ly + sy, z0 - 2.0, z0 + 42.0, length, t)
    for sx in (-(length - t) / 2.0, (length - t) / 2.0):
        f.box("bed_wall", "stone", lx + sx, ly, z0 - 2.0, z0 + 42.0, t, width - 2.0 * t)
    f.box("bed_lip", "pale", lx, ly, z0 + 44.0, z0 + 48.0, length + 8.0, width + 8.0)
    f.box("bed_soil", "soil", lx, ly, z0 + 34.0, z0 + 44.0, length - 2.0 * t - 2.0, width - 2.0 * t - 2.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "shrub", x, ly + rng.uniform(-8.0, 8.0), z0 + 66.0 + (i % 3) * 2.5,
              38.0, width * 0.36, 33.0 - (i % 2) * 2.0)
        if i % 2 == 0:
            f.ell("bed_flower", "vest_red", x + 18.0, ly - width * 0.32, z0 + 52.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def bollard(f, lx, ly, light=False):
    """A low stone bollard path light with a black cap and a glowing lens ring (no two tops at
    one height: the base ends under the lens, the cap over it)."""
    f.cyl("bollard_base", "stone", lx, ly, -14.0, 50.0, 16.0)
    f.cyl("bollard_glow", "glow_warm", lx, ly, 50.0, 56.0, 13.0)
    f.cyl("bollard_cap", "darkmetal", lx, ly, 55.0, 62.0, 17.0)
    if light:
        f.light("bollard_light", lx, ly, 80.0, 250.0, 600.0, (255, 210, 160))
    bump("bollards")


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
        f.b.box("festoon_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
                -math.degrees(math.atan2(dz, hl)))
        bump("festoon spans")
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("festoon_holder", "black", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        f.b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
        bump("festoon bulbs")


def bench(f, lx, ly, facing):
    """A pale stone-slat bench 190 long with a low back, facing `facing` degrees in the frame
    plane (0 = +lx)."""
    bf = f.sub(lx, ly, yaw=facing)
    for k in range(3):
        bf.box("bench_slat", "pale", 0.0, -30.0 + 30.0 * k, 42.0, 48.0, 190.0, 24.0)
    for k in range(2):
        bf.boxc("bench_back", "pale", -24.0 - 5.0 * k, 0.0, 62.0 + 16.0 * k, 190.0, 5.0, 22.0, pitch=-10.0)
    for a in (-80.0, 80.0):
        bf.box("bench_leg", "darkmetal", a, 0.0, 0.0, 42.0, 8.0, 78.0)
        bf.box("bench_leg", "darkmetal", a, -8.0, 40.0, 46.0, 8.0, 10.0)
        bf.boxc("bench_backpost", "darkmetal", -36.0, a, 66.0, 8.0, 8.0, 40.0, pitch=-10.0)
    bump("benches")


def umbrella(f, lx, ly, mk="board_cream"):
    """A market umbrella: weighted base, steel pole, eight three-segment sloping fabric panels
    (narrow at the hub, wide at the rim, shingled so no two faces share a plane), a rib under
    each, a hanging valance and a finial. The rim is at z 230, 2.1 m across."""
    f.cyl("umb_base", "black", lx, ly, 0.0, 7.0, 26.0)
    f.cyl("umb_pole", "steel", lx, ly, 5.0, 262.0, 3.0)
    for k in range(8):
        a = k * 45.0
        dz = 0.3 * k                     # each panel overlaps the next like a shingle
        for (rr, zc, ln, wd) in ((18.0, 254.6, 24.0, 26.0), (47.0, 245.9, 34.0, 46.0),
                                (81.0, 235.7, 34.0, 74.0)):
            cx, cy = rel(lx, ly, a, rr, 0.0)
            f.boxc("umb_panel", mk, cx, cy, zc + dz, ln, wd, 2.0, yaw=a, pitch=-16.7)
        cx, cy = rel(lx, ly, a, 81.0, 0.0)
        f.boxc("umb_rib", "steel", cx, cy, 232.4 + dz, 36.0, 2.0, 2.5, yaw=a, pitch=-16.7)
        ex, ey = rel(lx, ly, a, 100.0, 0.0)
        f.box("umb_valance", mk, ex, ey, 208.0, 231.0, 2.0, 78.0, yaw=a)
    f.cyl("umb_hub", "darkmetal", lx, ly, 258.0, 266.0, 7.0)
    f.cyl("umb_finial", "steel", lx, ly, 266.0, 280.0, 3.5)
    bump("umbrellas")


def stool(f, lx, ly, seat_mk="board_cream"):
    """A round bar stool: weighted disc foot, steel column, footrest ring, cushioned seat."""
    f.cyl("stool_base", "black", lx, ly, 0.0, 5.0, 27.0)
    f.cyl("stool_hub", "darkmetal", lx, ly, 5.0, 9.0, 17.0)
    f.cyl("stool_post", "steel", lx, ly, 9.0, 66.0, 3.5)
    f.cyl("stool_ring", "steel", lx, ly, 30.0, 33.0, 14.0)
    f.cyl("stool_seatbase", "black", lx, ly, 66.0, 70.0, 21.0)
    f.cyl("stool_seat", seat_mk, lx, ly, 70.0, 78.0, 33.0)
    bump("stools")


# ------------------------------------------------------------------ the launch buildings
def plank_deck(f, lx0, lx1, ly0, ly1, top=4.0, mk="deck", border="darkmetal", bw=22.0):
    """A planked deck field (lx0..lx1, ly0..ly1) laid on the paving: a picture-frame border
    board round the edge and planks 14 cm wide with 3 cm gaps, staggered butt joints, every
    top at `top` (4 cm proud of the paving, so no two tops share a height)."""
    f.box("deck_border", border, (lx0 + lx1) / 2.0, ly0 + bw / 2.0, 0.0, top, lx1 - lx0, bw)
    f.box("deck_border", border, (lx0 + lx1) / 2.0, ly1 - bw / 2.0, 0.0, top, lx1 - lx0, bw)
    f.box("deck_border", border, lx0 + bw / 2.0, (ly0 + ly1) / 2.0, 0.0, top, bw, ly1 - ly0 - 2 * bw)
    f.box("deck_border", border, lx1 - bw / 2.0, (ly0 + ly1) / 2.0, 0.0, top, bw, ly1 - ly0 - 2 * bw)
    y = ly0 + bw + 1.5
    row = 0
    while y + 14.0 <= ly1 - bw - 1.5:
        yc = y + 7.0
        x = lx0 + bw
        seg = 0
        while x < lx1 - bw:
            ln = 260.0 if (row + seg) % 2 == 0 else 200.0
            x1 = min(x + ln, lx1 - bw)
            if x1 - x > 8.0:
                f.box("deck_plank", mk, (x + x1) / 2.0, yc, 0.0, top, x1 - x, 14.0)
                bump("deck planks")
            x = x1 + 3.0
            seg += 1
        y += 17.0
        row += 1


def kayak_hull(f, lx, ly, zc, yaw, hull_mk):
    """A sit-on-top kayak lying level: a tapered hull, a recessed dark cockpit inside a raised
    coaming rim, a seat with a backrest, foot braces, deck bungees and bow/stern toggle handles."""
    bf = f.sub(lx, ly, yaw=yaw)
    bf.ell("kayak_hull", hull_mk, -30.0, 0.0, zc, 200.0, 31.0, 20.0)
    bf.ell("kayak_bow", hull_mk, 172.0, 0.0, zc + 3.0, 58.0, 19.0, 13.0)
    bf.ell("kayak_stern", hull_mk, -202.0, 0.0, zc + 2.0, 48.0, 21.0, 12.0)
    # cockpit well and its coaming rim (the rim never covers the well)
    bf.ell("kayak_cockpit", "black", -10.0, 0.0, zc + 20.0, 62.0, 18.0, 5.0)
    for sy in (-19.0, 19.0):
        bf.box("kayak_rim", "black", -10.0, sy, zc + 24.0, zc + 27.0, 127.0, 5.0)
    for sx in (-76.0, 56.0):
        bf.box("kayak_rim", "black", sx, 0.0, zc + 24.0, zc + 27.0, 5.0, 43.0)
    # seat, backrest and foot braces
    bf.box("kayak_seat", "black", -42.0, 0.0, zc + 22.0, zc + 26.0, 42.0, 30.0)
    bf.boxc("kayak_backrest", "black", -64.0, 0.0, zc + 30.0, 5.0, 28.0, 14.0, pitch=-14.0)
    for sy in (-13.0, 13.0):
        bf.box("kayak_foot", "darkmetal", 40.0, sy, zc + 14.0, zc + 20.0, 8.0, 4.0)
    # deck bungees and toggle handles
    for k in range(3):
        bf.box("kayak_bungee", "rope", 110.0 + 16.0 * k, 0.0, zc + 15.0, zc + 16.5, 2.0, 34.0)
    bf.box("kayak_toggle", "rope", 224.0, 0.0, zc + 3.0, zc + 9.0, 9.0, 10.0)
    bf.box("kayak_toggle", "rope", -244.0, 0.0, zc + 3.0, zc + 9.0, 9.0, 10.0)
    bump("kayaks")


def paddle(f, lx, ly, z0, lean, yaw, shaft_mk="steel", axis="y"):
    """A spare paddle leaning on a rack or wall: tapered shaft, flat blade with a narrow tip,
    T grip. In the turned frame, axis "y" leans across it (toward a wall at -x) and axis "x"
    leans along it; pick the axis so the top rests on the rack or wall, never through it."""
    bf = f.sub(lx, ly, yaw=yaw)
    ln = 220.0
    do = math.sin(math.radians(lean)) * ln / 2.0
    off = math.sin(math.radians(lean))
    if axis == "x":
        bf.rod("paddle_shaft", shaft_mk, do / 2.0, 0.0, z0 + ln / 2.0, ln, 2.5, pitch=lean)
        bf.box("paddle_grip", "black", do, 0.0, z0 + ln - 8.0, z0 + ln + 4.0, 4.0, 16.0)
        bf.box("paddle_blade", "board_cream", off * 42.0, 0.0, z0 + 22.0, z0 + 62.0, 46.0, 4.0, pitch=lean)
        bf.box("paddle_blade_tip", "board_cream", off * 16.0, 0.0, z0 + 10.0, z0 + 22.0, 30.0, 4.0, pitch=lean)
    else:
        bf.rod("paddle_shaft", shaft_mk, 0.0, do / 2.0, z0 + ln / 2.0, ln, 2.5, roll=lean)
        bf.box("paddle_grip", "black", 0.0, do, z0 + ln - 8.0, z0 + ln + 4.0, 16.0, 4.0)
        bf.box("paddle_blade", "board_cream", 0.0, off * 42.0, z0 + 22.0, z0 + 62.0, 4.0, 46.0, roll=lean)
        bf.box("paddle_blade_tip", "board_cream", 0.0, off * 16.0, z0 + 10.0, z0 + 22.0, 4.0, 30.0, roll=lean)
    bf.cyl("paddle_collar", "darkmetal", off * 64.0 if axis == "x" else 0.0,
           off * 64.0 if axis != "x" else 0.0, z0 + 62.0, z0 + 66.0, 3.5)
    bump("paddles")


def build_rental_hut(f, rng, name):
    """The rental hut at local (-950, 700), front facing the water (-ly): planked deck, posts,
    slatted roof with a gutter, open counter front, a glazed lit back wall, vest shelves,
    paddles on the side wall, a lit name fascia and a framed menu board."""
    plank_deck(f, -1350.0, -550.0, 400.0, 970.0)
    h = f.sub(-950.0, 700.0, z=4.0)
    # corner and mid posts on steel base plates
    for sx in (-330.0, 0.0, 330.0):
        for sy in (-230.0, 230.0):
            if sx == 0.0 and sy == -230.0:
                continue                       # open in the middle of the counter front
            h.box("hut_post", "timber", sx, sy, 0.0, 280.0, 16.0, 16.0)
            h.box("hut_foot", "darkmetal", sx, sy, 0.0, 4.0, 26.0, 26.0)
    # back wall: solid base and header with a warm-lit glazed band between steel mullions
    h.box("hut_back_base", "timber_light", 0.0, 242.0, 0.0, 90.0, 700.0, 16.0)
    h.box("hut_back_head", "timber_light", 0.0, 242.0, 230.0, 258.0, 700.0, 16.0)
    for sx in (-350.0, -175.0, 0.0, 175.0, 350.0):
        h.box("hut_mullion", "timber", sx, 242.0, 90.0, 230.0, 8.0, 14.0)
    h.box("hut_glass", "glass", 0.0, 243.0, 90.0, 229.0, 700.0, 4.0)
    h.box("hut_glow", "lit", 0.0, 247.0, 94.0, 226.0, 692.0, 2.0)
    # half side walls (front stays open for the counter)
    for sx in (-342.0, 342.0):
        h.box("hut_side", "timber_light", sx, 60.0, 0.0, 260.0, 16.0, 380.0)
        h.box("hut_side_cap", "pale", sx, 60.0, 260.0, 266.0, 22.0, 392.0)
    # slatted roof with overhang, edge trim and a gutter along the water front
    h.box("hut_roof_beam", "timber", 0.0, 0.0, 280.0, 294.0, 780.0, 560.0)
    sx = -372.0
    while sx <= 372.0:
        h.box("hut_slat", "deck", sx, 0.0, 294.0, 300.0, 52.0, 600.0)
        bump("hut slats")
        sx += 88.0
    h.box("hut_roof_edge", "timber", 0.0, -282.0, 280.0, 298.0, 780.0, 4.0)
    h.box("hut_gutter", "darkmetal", 0.0, -286.0, 266.0, 278.0, 776.0, 12.0)
    h.cyl("hut_downspout", "darkmetal", 372.0, -288.0, 0.0, 266.0, 4.0)
    h.box("hut_led", "glow_warm", 0.0, -281.0, 282.0, 288.0, 700.0, 2.0)
    h.light("hut_light", 0.0, 0.0, 250.0, 500.0, 1400.0)
    # counter across the open front: recessed toe kick, body, stone top with a nosing, foot rail
    h.box("hut_counter", "timber", 0.0, -190.0, 10.0, 100.0, 560.0, 60.0)
    h.box("hut_counter_kick", "black", 0.0, -190.0, 0.0, 10.0, 544.0, 52.0)
    for k in range(8):                  # panel grooves on the counter front
        h.box("hut_counter_groove", "black", -266.0 + 76.0 * k, -220.5, 14.0, 96.0, 2.0, 1.0)
    h.box("hut_counter_top", "pale", 0.0, -190.0, 100.0, 106.0, 600.0, 96.0)
    h.box("hut_counter_front", "pale", 0.0, -236.0, 98.0, 104.0, 600.0, 6.0)
    h.box("pos_base", "darkmetal", 190.0, -180.0, 106.0, 112.0, 26.0, 20.0)
    h.boxc("pos_screen", "black", 190.0, -180.0, 120.0, 2.0, 20.0, 16.0, pitch=-18.0)
    h.box("pos_screen_lit", "lit", 190.0, -190.6, 114.0, 126.0, 16.0, 0.6, pitch=-18.0)
    for k in range(8):                  # a stack of folded rental forms
        h.box("hut_forms", "menu", 60.0, -180.0, 106.0 + 1.2 * k, 107.2 + 1.2 * k, 26.0, 20.0)
    h.rod("hut_rail", "steel", 0.0, -252.0, 26.0, 540.0, 2.5, pitch=90.0)
    for sx in (-220.0, 220.0):
        h.box("hut_rail_bracket", "darkmetal", sx, -246.0, 18.0, 26.0, 4.0, 14.0)
    # shelves behind the counter with folded life vests in bright stacks
    for sz0, vm in ((140.0, "vest_orange"), (180.0, "vest_yellow"), (220.0, "vest_red")):
        h.box("hut_shelf", "timber", 0.0, 200.0, sz0 - 2.0, sz0 + 1.0, 560.0, 30.0)
        for sx in (-260.0, 260.0):
            h.box("hut_shelf_bracket", "darkmetal", sx, 200.0, sz0 - 18.0, sz0 - 2.0, 4.0, 26.0)
        vx = -240.0
        while vx <= 240.0:
            h.box("folded_vest", vm, vx, 200.0, sz0 + 1.0, sz0 + 13.0, 52.0, 34.0)
            h.box("folded_vest_strap", "black", vx, 200.0, sz0 + 13.0, sz0 + 14.0, 6.0, 36.0)
            bump("folded vests")
            vx += 68.0
    # paddles racked on the east side wall, tops leaning onto it over a rail
    h.box("paddle_rail", "steel", 357.0, 60.0, 148.0, 152.0, 4.0, 340.0)
    for k in range(5):
        paddle(h, 368.0, -140.0 + 70.0 * k, 0.0, 9.0, 90.0)
    # fascia sign with the invented name, facing the water, on two brackets
    log("  fix: hut name and menu signs turned to face the water (-ly); deck raised 4 cm off the paving")
    plen = min(620.0, max(300.0, len(name) * 30.0 * 0.72 + 90.0))
    h.box("hut_sign_panel", "black", 0.0, -292.0, 210.0, 260.0, plen, 6.0)
    h.box("hut_sign_trim", "glow_warm", 0.0, -295.0, 206.0, 210.0, plen - 20.0, 4.0)
    for sx in (-plen / 2.0 + 20.0, plen / 2.0 - 20.0):
        h.box("hut_sign_bracket", "darkmetal", sx, -290.0, 258.0, 266.0, 5.0, 12.0)
    h.text("hut_sign", name, 0.0, -299.0, 235.0, 30.0, (255, 226, 180), yaw=-90.0)
    # framed menu board on a leg beside the front, standing on the paving off the deck
    m = h.sub(420.0, -160.0, z=-4.0)
    m.box("hut_menu_leg", "darkmetal", 0.0, 0.0, 0.0, 120.0, 8.0, 8.0)
    m.box("hut_menu_frame", "darkmetal", 0.0, 0.0, 118.0, 194.0, 98.0, 8.0)
    m.box("hut_menu", "menu", 0.0, -3.0, 122.0, 190.0, 90.0, 3.0)
    m.box("hut_menu_glow", "glow_warm", 0.0, -4.5, 190.0, 194.0, 82.0, 2.0)
    m.text("hut_menu_text", "RENTALS", 0.0, -6.0, 175.0, 14.0, (60, 60, 60), yaw=-90.0)
    m.text("hut_menu_text2", "KAYAK  SUP", 0.0, -6.0, 150.0, 12.0, (60, 60, 60), yaw=-90.0)
    bump("rental huts")
    bump("hut signs")


def build_kayak_rack(f, rng):
    """An A-frame rack at local (500, 1100) holding four kayaks across two padded rails."""
    r = f.sub(500.0, 1100.0)
    hulls = ("hull_navy", "hull_red", "hull_pearl", "hull_green")
    for ax in (-260.0, 260.0):          # A-frames
        for sgn in (-1.0, 1.0):
            r.box("rack_leg", "timber", ax, sgn * 48.0, 0.0, 196.0, 12.0, 12.0, roll=sgn * 10.0)
            r.box("rack_foot", "darkmetal", ax, sgn * 64.0, 0.0, 3.0, 18.0, 36.0)
        r.box("rack_apex", "timber", ax, 0.0, 190.0, 200.0, 14.0, 140.0)
        r.box("rack_cross", "timber", ax, 0.0, 60.0, 68.0, 12.0, 120.0)
    for rz in (70.0, 150.0):            # long rails the hulls lie across
        for sy in (-22.0, 22.0):
            r.box("rack_rail", "timber", 0.0, sy, rz - 4.0, rz + 4.0, 620.0, 10.0)
            for k in range(4):
                r.box("rack_cradle", "black", -150.0 + 100.0 * k, sy, rz + 4.0, rz + 8.0, 64.0, 12.0)
    for k, hm in enumerate(hulls):
        kayak_hull(r, -150.0 + 100.0 * k, -55.0 if k % 2 == 0 else 55.0, 92.0 if k < 2 else 172.0,
                   90.0 if k % 2 == 0 else -90.0, hm)
    bump("kayak racks")


def build_board_rack(f, rng):
    """A standing rack at local (500, 100) with five paddleboards tilted back on a rail, fins
    out, plus a paddle bin at its end."""
    r = f.sub(500.0, 100.0)
    boards = ("board_teal", "board_cream", "hull_navy", "hull_red", "hull_pearl")
    r.box("boards_base", "timber", 0.0, 0.0, 0.0, 30.0, 620.0, 90.0)
    r.box("boards_back", "timber", 0.0, 42.0, 30.0, 330.0, 620.0, 12.0)
    r.box("boards_back_cap", "darkmetal", 0.0, 42.0, 330.0, 336.0, 620.0, 16.0)
    for k, bm in enumerate(boards):
        bx = -240.0 + 120.0 * k
        bf = r.sub(bx, 8.0, yaw=0.0, z=0.0)
        bf.box("board", bm, 0.0, 0.0, 30.0, 350.0, 80.0, 11.0, roll=10.0)
        for sx in (-40.0, 40.0):        # white rail band round the edge
            bf.box("board_rail", "white", sx, 0.0, 32.0, 348.0, 4.0, 13.0, roll=10.0)
        bf.box("board_rail", "white", 0.0, 0.0, 32.0, 36.0, 76.0, 13.0, roll=10.0)
        bf.box("board_rail", "white", 0.0, 0.0, 344.0, 348.0, 76.0, 13.0, roll=10.0)
        bf.box("board_pad", "black", 0.0, -6.5, 200.0, 292.0, 58.0, 2.0, roll=10.0)
        for j in range(4):              # traction grooves on the deck pad
            bf.box("board_pad_groove", "darkmetal", 0.0, -7.6, 214.0 + 20.0 * j, 218.0 + 20.0 * j, 52.0, 1.0, roll=10.0)
        bf.ell("board_nose", bm, 0.0, 0.0, 348.0, 40.0, 5.5, 20.0, roll=10.0)
        bf.ell("board_tail", bm, 0.0, 0.0, 32.0, 40.0, 5.5, 20.0, roll=10.0)
        bf.box("board_fin", "black", 0.0, 10.0, 30.0, 60.0, 3.0, 24.0, roll=10.0)
        bf.box("board_leash", "rope", 0.0, -8.0, 40.0, 44.0, 3.0, 3.0)
        bf.cyl("board_plug", "darkmetal", 0.0, -8.0, 44.0, 50.0, 2.0)
        bump("paddleboards")
    # spare paddles in a bin at the rack end
    r.box("paddle_bin", "timber", 360.0, 0.0, 0.0, 70.0, 70.0, 70.0)
    r.box("paddle_bin_rim", "darkmetal", 360.0, 0.0, 70.0, 74.0, 76.0, 76.0)
    for k in range(3):
        paddle(r, 348.0 + 12.0 * k, -12.0 + 12.0 * k, 40.0, 14.0, 90.0)
    bump("board racks")


def build_dock(f, water_z, dist):
    """The finger dock from the pad edge (local DOCK_LX, PAD_LY0) seaward past the probed
    waterline: staggered planks on joists and beams, rope-wrapped piles with caps and fenders,
    horned cleats, a vertical life ring, a swim ladder, two floating kayaks and three buoys.
    dist is the probed water distance seaward of the site centre; water_z is the probed water
    surface (absolute z). The head lands 2 m past the probe so the ladder and buoys float even
    where the shore shelves gently."""
    d = f.sub(DOCK_LX, DOCK_ROOT_LY)
    deck_top = 4.0                    # dock deck top: flush with the pad coping, a step over the paving
    root = PAD_LY0 - DOCK_ROOT_LY   # the pad edge (the coping's outer face) in dock-local ly
    length = dist + 600.0 + DOCK_ROOT_LY   # dock head ~2 m past the probed waterline
    half = 120.0
    # planks across the dock, 14 wide with 2 cm joints, each row split into two boards with a
    # staggered joint, over three stringers and a cross joist at every pile pair
    ly = -length
    row = 0
    while ly < root:
        y0, y1 = ly, min(ly + 14.0, root)
        if y1 - y0 > 2.0:
            yc = (y0 + y1) / 2.0
            cut = 78.0 if row % 2 == 0 else 162.0
            for (x0, x1) in ((-half, -half + cut), (-half + cut + 2.0, half)):
                if x1 - x0 > 8.0:
                    d.box("dock_plank", "deck", (x0 + x1) / 2.0, yc, deck_top - 6.0, deck_top,
                          x1 - x0, y1 - y0)
                    bump("dock planks")
        ly += 16.0
        row += 1
    for sx in (-96.0, 0.0, 96.0):
        d.box("dock_stringer", "timber", sx, (root - length) / 2.0, deck_top - 18.0, deck_top - 6.0,
              10.0, root + length)
    for sgn in (-114.0, 114.0):
        d.box("dock_beam", "timber", sgn, (root - length) / 2.0, deck_top - 24.0, deck_top - 10.0,
              14.0, root + length)
        d.box("dock_rubrail", "darkmetal", sgn, (root - length) / 2.0, deck_top - 6.0, deck_top - 2.0,
              4.0, root + length)
    # paired piles every 300 cm, buried 150 cm under the water surface, with caps, rope wraps
    # and rubber fenders on the outer faces
    pile_bot = (water_z - 150.0) - f.oz
    ly = root - 40.0
    while ly >= -length:
        for sgn in (-135.0, 135.0):
            d.cyl("dock_pile", "timber", sgn, ly, pile_bot, deck_top + 24.0, 14.0)
            d.box("dock_pile_cap", "darkmetal", sgn, ly, deck_top + 24.0, deck_top + 30.0, 34.0, 34.0)
            for k in range(3):
                d.cyl("dock_pile_rope", "rope", sgn, ly, deck_top - 18.0 + 6.0 * k, deck_top - 15.0 + 6.0 * k, 15.0)
            if abs(ly + length) < 40.0 or abs(ly - root + 40.0) < 40.0:
                d.box("dock_fender", "black", sgn * 1.13, ly, deck_top - 46.0, deck_top - 8.0, 10.0, 26.0)
            bump("dock piles")
        d.box("dock_joist", "timber", 0.0, ly, deck_top - 30.0, deck_top - 20.0, 250.0, 12.0)
        for sgn in (-1.0, 1.0):
            d.box("dock_pile_bracket", "darkmetal", sgn * 127.0, ly, deck_top - 20.0, deck_top - 6.0, 22.0, 10.0)
        ly -= 300.0
    # horned cleats along both edges
    ly = root - 210.0
    while ly >= -length + 100.0:
        for sgn in (-100.0, 100.0):
            d.box("dock_cleat_base", "darkmetal", sgn, ly, deck_top, deck_top + 3.0, 12.0, 44.0)
            d.box("dock_cleat", "steel", sgn, ly, deck_top + 3.0, deck_top + 9.0, 5.0, 30.0)
            for hy in (-12.0, 12.0):
                d.box("dock_cleat_horn", "steel", sgn, ly + hy, deck_top + 6.0, deck_top + 12.0, 5.0, 8.0)
            bump("dock cleats")
        ly -= 350.0
    # life-ring post at the dock head: a ring of eight segments with four white bands
    rp_y = -length + 80.0
    d.box("ring_post", "timber", 100.0, rp_y, deck_top, deck_top + 150.0, 12.0, 12.0)
    d.box("ring_post_cap", "darkmetal", 100.0, rp_y, deck_top + 150.0, deck_top + 156.0, 18.0, 18.0)
    for k in range(8):
        a = math.radians(k * 45.0)
        cm = "vest_orange" if k % 2 == 0 else "white"
        d.boxc("life_ring", cm, 100.0 + 26.0 * math.cos(a), rp_y - 6.0, deck_top + 110.0 + 26.0 * math.sin(a),
               26.0, 8.0, 10.0, pitch=90.0 - math.degrees(a))
    bump("life rings")
    # swim ladder at the head: standoff brackets, rails into the water, four rungs
    wz = water_z - f.oz
    for sgn in (-30.0, 30.0):
        d.rod("ladder_rail", "steel", -60.0 + sgn, -length - 12.0,
              (deck_top + 50.0 + wz - 150.0) / 2.0, deck_top + 50.0 - (wz - 150.0), 3.5)
        d.box("ladder_bracket", "darkmetal", -60.0 + sgn, -length + 4.0, deck_top - 2.0, deck_top + 6.0, 6.0, 20.0)
    for k in range(4):
        d.rod("ladder_rung", "steel", -60.0, -length - 12.0, wz - 20.0 - 45.0 * k, 60.0, 2.5, roll=90.0)
    bump("dock ladders")
    # dock light on a short post at the root, warm and no shadows
    d.box("dock_light_post", "timber", -100.0, root - 60.0, deck_top, deck_top + 80.0, 8.0, 8.0)
    d.box("dock_light_head", "darkmetal", -100.0, root - 60.0, deck_top + 80.0, deck_top + 88.0, 20.0, 20.0)
    d.b.ell("dock_light_globe", "bulb_warm", *d.world(-100.0, root - 60.0), f.oz + deck_top + 96.0, 9.0, 9.0, 8.0)
    d.light("dock_light", -100.0, root - 60.0, deck_top + 92.0, 260.0, 800.0, (255, 214, 170))
    # two kayaks floating alongside past the waterline, tied to the nearest cleats
    for (kx, ky, kyaw, km) in ((-260.0, (400.0 - dist) - 300.0, 90.0, "hull_blue"),
                               (260.0, (400.0 - dist) - 700.0, -90.0, "hull_cream")):
        kayak_hull(d, kx, ky, wz + 10.0, kyaw, km)
        d.box("mooring_line", "rope", kx / 2.0 + math.copysign(60.0, kx), ky, wz + 12.0, wz + 15.0,
              abs(kx) - 120.0, 2.0)
    # three mooring buoys past the head, roped together
    prev = None
    for k, bx in enumerate((-160.0, 0.0, 160.0)):
        by = -length - 350.0 - 120.0 * k
        d.ell("buoy", "vest_orange", bx, by, wz + 18.0, 25.0, 25.0, 25.0)
        d.cyl("buoy_band", "white", bx, by, wz + 14.0, wz + 22.0, 26.0)
        d.cyl("buoy_tip", "white", bx, by, wz + 38.0, wz + 56.0, 6.0)
        bump("buoys")
        wx, wy = d.world(bx, by)
        if prev is not None:
            ln = math.hypot(wx - prev[0], wy - prev[1])
            d.b.box("buoy_rope", "rope", (prev[0] + wx) / 2.0, (prev[1] + wy) / 2.0, f.oz + wz + 18.0,
                    ln, 3.0, 3.0, math.degrees(math.atan2(wy - prev[1], wx - prev[0])), 0.0, 0.0)
            bump("buoy ropes")
        prev = (wx, wy)
    bump("docks")


def build_smoothie_bar(f, rng, name):
    """The smoothie bar at local (1000, 500), front facing the water (-ly): planked deck, canopy
    on steel posts, counter with a lit front, a warm-lit glazed back bar, stools on the customer
    side, umbrella tables and festoon lights."""
    plank_deck(f, 720.0, 1280.0, 260.0, 710.0)
    s = f.sub(1000.0, 500.0, z=4.0)
    # canopy on four steel posts
    for sx in (-260.0, 260.0):
        for sy in (-190.0, 190.0):
            s.cyl("bar_post", "steel", sx, sy, 0.0, 260.0, 8.0)
            s.cyl("bar_post_foot", "darkmetal", sx, sy, 0.0, 6.0, 14.0)
    for sy in (-190.0, 190.0):
        s.box("bar_beam", "timber", 0.0, sy, 260.0, 274.0, 560.0, 14.0)
    sx = -272.0
    while sx <= 272.0:
        s.box("bar_slat", "board_cream", sx, 0.0, 274.0, 280.0, 52.0, 420.0)
        bump("bar slats")
        sx += 88.0
    s.box("bar_fascia", "timber", 0.0, -206.0, 262.0, 278.0, 560.0, 6.0)
    s.box("bar_canopy_glow", "glow_warm", 0.0, -204.0, 258.0, 262.0, 540.0, 3.0)
    # counter: recessed toe kick, body, stone top with a nosing, lit front, foot rail in front
    s.box("bar_counter", "timber", 0.0, -140.0, 10.0, 100.0, 480.0, 60.0)
    s.box("bar_counter_kick", "black", 0.0, -140.0, 0.0, 10.0, 464.0, 52.0)
    s.box("bar_counter_top", "pale", 0.0, -140.0, 100.0, 106.0, 520.0, 92.0)
    s.box("bar_counter_front", "pale", 0.0, -184.0, 98.0, 104.0, 520.0, 6.0)
    s.box("bar_glow", "counter_glow", 0.0, -171.0, 30.0, 70.0, 470.0, 2.0)
    s.rod("bar_rail", "steel", 0.0, -202.0, 26.0, 450.0, 2.5, pitch=90.0)
    for sx in (-180.0, 180.0):
        s.box("bar_rail_bracket", "darkmetal", sx, -188.0, 18.0, 26.0, 4.0, 28.0)
    # back bar: a warm-lit glazed cabinet with shelves of jars and bottles behind real glass
    s.box("bar_back", "timber", 0.0, 186.0, 0.0, 240.0, 480.0, 12.0)
    s.box("bar_back_lit", "lit", 0.0, 179.0, 26.0, 232.0, 466.0, 2.0)
    for sz0 in (120.0, 195.0):
        s.box("bar_shelf", "timber", 0.0, 170.0, sz0 - 3.0, sz0, 460.0, 26.0)
        s.box("bar_shelf_glow", "glow_warm", 0.0, 170.0, sz0 - 5.0, sz0 - 3.0, 456.0, 20.0)
    s.box("bar_glass", "glass", 0.0, 154.0, 96.0, 230.0, 470.0, 3.0)
    for sx in (-235.0, -78.0, 78.0, 235.0):
        s.box("bar_glass_mullion", "darkmetal", sx, 154.0, 94.0, 234.0, 4.0, 5.0)
    s.box("bar_glass_head", "darkmetal", 0.0, 154.0, 232.0, 236.0, 470.0, 5.0)
    for k, fm in enumerate(("fruit_green", "fruit_red", "fruit_yellow")):
        bx = -150.0 + 150.0 * k
        s.box("bar_jar", "glass", bx, 170.0, 196.0, 226.0, 18.0, 18.0)
        s.box("jar_fruit", fm, bx, 170.0, 198.0, 212.0, 13.0, 13.0)
        s.box("jar_lid", "darkmetal", bx, 170.0, 226.0, 230.0, 20.0, 20.0)
        bump("bar jars")
        s.cyl("bottle", "glass", bx - 36.0, 170.0, 121.0, 160.0, 5.0)
        s.cyl("bottle_neck", "glass", bx - 36.0, 170.0, 160.0, 172.0, 2.5)
        s.cyl("bottle_cap", fm, bx - 36.0, 170.0, 172.0, 175.0, 3.0)
        bump("back bar bottles")
        s.box("fruit_crate", "timber", bx, 60.0, 0.0, 32.0, 70.0, 50.0)
        for j in range(6):
            s.ell("fruit", fm, bx - 20.0 + 20.0 * (j % 3), 60.0 - 12.0 + 24.0 * (j // 3), 36.0, 8.0, 8.0, 8.0)
            bump("fruit")
    # cups and a tip jar on the counter
    for k in range(3):
        s.cyl("cup", "white", -40.0, -160.0, 106.0 + 8.0 * k, 114.0 + 8.0 * k, 4.0)
    s.cyl("tip_jar", "glass", 60.0, -160.0, 106.0, 126.0, 6.0)
    s.cyl("tip_jar_base", "darkmetal", 60.0, -160.0, 106.0, 108.0, 7.0)
    # three blenders on the counter top
    for k, fm in enumerate(("fruit_green", "fruit_red", "fruit_yellow")):
        bx = -150.0 + 150.0 * k
        s.cyl("blender_base", "black", bx, -130.0, 107.0, 131.0, 9.0)
        s.box("blender_jar", "glass", bx, -130.0, 131.0, 161.0, 16.0, 16.0)
        s.box("blend_fruit", fm, bx, -130.0, 133.0, 146.0, 12.0, 12.0)
        s.box("blender_lid", "darkmetal", bx, -130.0, 161.0, 164.0, 18.0, 18.0)
        bump("blenders")
    # stools on the customer side of the counter (they sat behind it before)
    log("  move: smoothie-bar stools from behind the counter to the customer side (ly -196)")
    for sx in (-180.0, 0.0, 180.0):
        stool(s, sx, -196.0, "board_teal" if sx == 0.0 else "board_cream")
    s.light("bar_light", 0.0, -40.0, 240.0, 450.0, 1300.0)
    # fascia sign with the invented name + SMOOTHIES, facing the water
    plen = min(520.0, max(300.0, len(name) * 26.0 * 0.72 + 90.0))
    s.box("bar_sign_panel", "black", 0.0, -196.0, 214.0, 262.0, plen, 6.0)
    s.box("bar_sign_trim", "glow_warm", 0.0, -199.0, 210.0, 214.0, plen - 20.0, 4.0)
    for sx in (-plen / 2.0 + 20.0, plen / 2.0 - 20.0):
        s.box("bar_sign_bracket", "darkmetal", sx, -194.0, 262.0, 272.0, 5.0, 20.0)
    s.text("bar_sign", name + " SMOOTHIES", 0.0, -203.0, 238.0, 24.0, (255, 226, 180), yaw=-90.0)
    # framed menu board on the gravel beside the deck, and two umbrella tables landward of the bar
    mm = s.sub(-330.0, -60.0, z=-4.0)
    mm.box("bar_menu_leg", "darkmetal", 0.0, 0.0, 0.0, 120.0, 8.0, 8.0)
    mm.box("bar_menu_frame", "darkmetal", 0.0, 0.0, 118.0, 194.0, 98.0, 8.0)
    mm.box("bar_menu", "menu", 0.0, -3.0, 122.0, 190.0, 90.0, 3.0)
    mm.box("bar_menu_glow", "glow_warm", 0.0, -4.5, 190.0, 194.0, 82.0, 2.0)
    mm.text("bar_menu_text", "SMOOTHIES", 0.0, -6.0, 172.0, 13.0, (60, 60, 60), yaw=-90.0)
    mm.text("bar_menu_text2", "MANGO  BERRY", 0.0, -6.0, 148.0, 11.0, (60, 60, 60), yaw=-90.0)
    tb = f.sub(1000.0, 830.0)          # the table terrace: at grade, beside the deck
    for tx, tm in ((-320.0, "board_teal"), (320.0, "board_cream")):
        tb.cyl("table_top", "tabletop", tx, 0.0, 86.0, 89.0, 48.0)
        tb.cyl("table_stem", "black", tx, 0.0, 3.0, 86.0, 3.5)
        tb.cyl("table_foot", "black", tx, 0.0, 0.0, 3.0, 30.0)
        stool(tb, tx - 80.0, 0.0, "board_cream")
        stool(tb, tx + 80.0, 0.0, "board_teal")
        bump("cafe tables")
    umbrella(tb, -320.0, 0.0, "board_teal")
    umbrella(tb, 320.0, 0.0, "board_cream")
    bump("smoothie bars")
    bump("bar signs")


def build_shore_dressing(f, rng, name):
    """Vest rail and paddle bin by the dock root, entrance totem, benches facing the water,
    palms, planter beds, bollards and the hut-to-bar festoon."""
    # life-vest rail by the dock root
    v = f.sub(-700.0, -300.0)
    for sx in (-120.0, 120.0):
        v.cyl("vest_post", "steel", sx, 0.0, 0.0, 150.0, 3.0)
    v.rod("vest_rail", "steel", 0.0, 0.0, 150.0, 240.0, 2.5, pitch=90.0)
    for k, vm in enumerate(("vest_orange", "vest_yellow", "vest_red", "vest_orange", "vest_yellow", "vest_red")):
        v.box("hanging_vest", vm, -100.0 + 40.0 * k, 0.0, 92.0, 148.0, 30.0, 6.0)
        bump("hanging vests")
    # entrance totem at the landward edge, readable from the site and from arriving visitors
    t = f.sub(0.0, 1900.0)
    t.box("totem_plinth", "stone", 0.0, 0.0, -2.0, 12.0, 340.0, 60.0)
    t.box("totem_post", "timber", -60.0, 0.0, 12.0, 330.0, 18.0, 18.0)
    t.box("totem_post", "timber", 60.0, 0.0, 12.0, 330.0, 18.0, 18.0)
    t.box("totem_panel", "timber_light", 0.0, 0.0, 190.0, 320.0, 300.0, 10.0)
    t.box("totem_glass", "glass", 0.0, -6.5, 196.0, 314.0, 284.0, 3.0)
    t.box("totem_lit", "lit", 0.0, 6.0, 196.0, 314.0, 284.0, 2.0)
    t.box("totem_trim", "glow_warm", 0.0, -8.0, 186.0, 190.0, 280.0, 2.0)
    t.text("totem_sign", name, 0.0, -9.0, 280.0, 26.0, (255, 226, 180), yaw=-90.0)
    t.text("totem_sub", "KAYAK  SUP  RENTALS", 0.0, -9.0, 240.0, 14.0, (60, 60, 60), yaw=-90.0)
    t.text("totem_sign_back", name, 0.0, 9.0, 280.0, 26.0, (255, 226, 180), yaw=90.0)
    # a display kayak on two cradles beside the totem (it was buried behind the panel before)
    log("  move: display kayak from behind the totem panel to the plinth beside it")
    kayak_hull(t, 340.0, 60.0, 36.0, 0.0, "hull_blue")
    for kx in (240.0, 440.0):
        t.box("kayak_stand", "darkmetal", kx, 60.0, 0.0, 18.0, 10.0, 50.0)
    bump("totems")
    # benches facing the water on both sides of the dock root
    bench(f, -1100.0, -100.0, 270.0)
    bench(f, 700.0, -100.0, 270.0)
    # palms and planter beds along the landward edge
    palm(f, rng, -1600.0, 1700.0, 0.0, rng.uniform(600.0, 720.0))
    palm(f, rng, 1600.0, 1700.0, 0.0, rng.uniform(600.0, 720.0))
    planter_bed(f, rng, -500.0, 1750.0, 0.0, 700.0, 130.0)
    planter_bed(f, rng, 700.0, 1750.0, 0.0, 700.0, 130.0)
    # bollard path lights round the pad
    bollard(f, -1500.0, 600.0, light=True)
    bollard(f, -1500.0, -500.0, light=False)
    bollard(f, 1500.0, 600.0, light=True)
    bollard(f, 1500.0, -500.0, light=False)
    bollard(f, 0.0, 1500.0, light=False)
    # entrance bin and a folded-towel stack on the bench by the dock
    bn = f.sub(250.0, 1850.0)
    bn.cyl("bin_body", "darkmetal", 0.0, 0.0, 0.0, 82.0, 21.0)
    bn.cyl("bin_band", "steel", 0.0, 0.0, 72.0, 78.0, 22.5)
    bn.cyl("bin_lid", "black", 0.0, 0.0, 82.0, 88.0, 22.0)
    bn.cyl("bin_opening", "black", 2.0, 0.0, 86.0, 89.0, 10.0)
    for k in range(3):
        f.box("towel", "board_cream" if k % 2 == 0 else "white", 680.0 + 30.0 * k, -100.0,
              48.0 + 5.0 * k, 53.0 + 5.0 * k, 26.0, 22.0)
    # festoon from the hut roof to the bar canopy
    festoon(f, (-950.0, 700.0, 300.0), (1000.0, 500.0, 280.0), sag=60.0)
    bump("shore dressing")


def build_site(clear, rng, name, spot, min_z):
    """One full launch site on its own Batch: pad, hut, racks, dock, bar, dressing, steps.
    Raises on any builder error (the caller discards the whole site)."""
    b = Batch()
    mn = spot["mn"]
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"] + PAD_OVER, spot["yaw"])
    build_platform(b, f, mn)
    build_rental_hut(f, rng, name)
    build_kayak_rack(f, rng)
    build_board_rack(f, rng)
    build_dock(f, spot["water_z"], spot["dist"])
    build_smoothie_bar(f, rng, name)
    build_shore_dressing(f, rng, name)
    # steps down from the pad where it stands proud, landward and on the west flank
    step_flight(clear, f, 0.0, PAD_LY1, 0.0, 1.0, 360.0, min_z, f"{name} back steps")
    step_flight(clear, f, PAD_LX0, 600.0, -1.0, 0.0, 360.0, min_z, f"{name} west steps")
    bump("launch sites")
    return b


# ------------------------------------------------------------------ ground scan and spot search
GROUND_WORDS = ("deck", "paving", "pave", "sand", "lawn", "court", "plinth", "pad", "lot", "ground",
                "landscape", "terrain", "walk", "plaza", "floor", "slab", "boardwalk", "stone",
                "marble", "inlay", "grass", "gravel", "shore", "beach", "soil", "promenade")
BLOCK_WORDS = ("water", "pool", "lagoon", "lake", "roof", "podium", "glass", "umb", "cabana", "canopy", "pergola",
               "wall", "rail", "sign", "house", "gar_slab", "rt_deck", "htl_", "villa_body",
               "villa_core", "bc_house", "sofa", "chair", "lounger", "daybed", "table", "bench",
               "fire", "fountain", "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower", "topiary",
               "bar_counter", "bar_top", "bar_back", "counter", "road", "street", "avenue", "asphalt",
               "kerb", "curb", "lane", "junction", "crossing", "tram", "car_", "veh_", "rsrl", P)


def is_dry(label):
    """True when a traced hit names a surface a launch pad may stand on (never water, a road,
    a roof or furniture)."""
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


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def excluded(x0, x1, y0, y1):
    """Named hard exclusion (piers, marina, port water, islands, barges), or None."""
    for name, ex0, ex1, ey0, ey1 in EXCL_RECTS:
        if rects_overlap((x0, x1, y0, y1), (ex0, ex1, ey0, ey1)):
            return name
    return None


def pad_corners():
    """Pad corners in the local frame."""
    return ((PAD_LX0, PAD_LY0), (PAD_LX1, PAD_LY0), (PAD_LX0, PAD_LY1), (PAD_LX1, PAD_LY1))


def corridor_ends(dist):
    """(ly0, ly1) of the dock corridor in the local frame: from just inside the dock root
    to 800 cm past the dock head (covers the buoys)."""
    head = DOCK_ROOT_LY - (dist + 600.0 + DOCK_ROOT_LY)   # = -(dist + 600)
    return head - 800.0, DOCK_ROOT_LY + 200.0


def keepout_hit(cx, cy, yaw, dist):
    """True when any probe point of the pad or the dock corridor lies in the River Walk keep-out."""
    if RWK is None:
        return False
    pts = list(pad_corners())
    ly0, ly1 = corridor_ends(dist)
    pts += [(DOCK_LX, (ly0 + ly1) / 2.0), (DOCK_LX, ly0), (DOCK_LX, ly1)]
    for dx, dy in pts:
        wx, wy = rel(cx, cy, yaw, dx, dy)
        try:
            if RWK.rw_keepout(wx, wy):
                return True
        except Exception:  # noqa: BLE001
            return True
    return False


def water_probe(cx, cy, yaw, want_label=None):
    """(water_z, dist) of the first water hit seaward of the site (local -ly), or (None, None).
    Only water between WATER_NEAR and WATER_FAR from the site centre counts: near enough for
    the short dock to reach, far enough that the pad stays dry. want_label limits matches to
    labels containing it (the lakeside lake); None takes bay water (a water hit at/below the
    surface) or any label naming water."""
    r = math.radians(yaw)
    sx, sy = math.sin(r), -math.cos(r)        # world direction of local (0, -1)
    px, py = math.cos(r), math.sin(r)         # world direction of local (1, 0)
    k = WATER_NEAR
    while k <= WATER_FAR:
        for lat in (-1200.0, 0.0, 1200.0):
            x = cx + sx * k + px * lat
            y = cy + sy * k + py * lat
            z, label = trace_point(x, y, [])
            if z is None:
                continue
            low = label.lower()
            if want_label is not None:
                if want_label in low:
                    return z, k
            elif z <= BAY_WATER_Z + 8.0 or "water" in low:
                return z, k
        k += 400.0
    return None, None


def world_rect(cx, cy, yaw, lx, ly, w, d):
    """Axis-aligned bounds of a w x d local rectangle centred at local (lx, ly)."""
    wx, wy = rel(cx, cy, yaw, lx, ly)
    return rect_bounds(wx, wy, w, d, yaw)


def try_spot(clear, cx, cy, yaw, max_range, min_z, water_z, dist, what):
    """A spot check in two stages: 5 quick traces first, then the full grid over the pad,
    then Clearance.is_clear over the pad and over the dock corridor, then a cross-check
    against city_clear's own ground trace. The pad must be dry and level; the corridor only
    needs to be clear (it reaches over the water). water_z/dist are the probed surface and
    distance the dock reaches for. Returns (mn, mx, pad_aabb, corridor_aabb) or (None, reason)."""
    if keepout_hit(cx, cy, yaw, dist):
        return None, "inside the River Walk keep-out"
    pcx = (PAD_LX0 + PAD_LX1) / 2.0
    pcy = (PAD_LY0 + PAD_LY1) / 2.0
    pw = (PAD_LX1 - PAD_LX0) + 2 * RIM
    pd = (PAD_LY1 - PAD_LY0) + 2 * RIM
    x0, x1, y0, y1 = world_rect(cx, cy, yaw, pcx, pcy, pw, pd)
    ly0, ly1 = corridor_ends(dist)
    clx = DOCK_LX
    cly = (ly0 + ly1) / 2.0
    cw, cd = 1000.0, ly1 - ly0
    u0, u1, v0, v1 = world_rect(cx, cy, yaw, clx, cly, cw, cd)
    for rect in ((x0, x1, y0, y1), (u0, u1, v0, v1)):
        hit = excluded(*rect)
        if hit is not None:
            return None, f"inside {hit}"
    # stage 1: pad centre and inset corners must all be dry (cheap reject before the full grid)
    quick = [(pcx, pcy), (PAD_LX0 + 200.0, PAD_LY0 + 200.0), (PAD_LX1 - 200.0, PAD_LY0 + 200.0),
             (PAD_LX0 + 200.0, PAD_LY1 - 200.0), (PAD_LX1 - 200.0, PAD_LY1 - 200.0)]
    qz = []
    for dx, dy in quick:
        wx, wy = rel(cx, cy, yaw, dx, dy)
        z, label = trace_point(wx, wy, [])
        if z is None:
            return None, "no ground under the pad"
        if min_z is not None and z <= min_z:
            return None, f"at/below bay water under the pad ({label} z {z:.0f})"
        if water_z is not None and z <= water_z + 20.0:
            return None, f"at/below the probed water under the pad ({label} z {z:.0f})"
        if not is_dry(label):
            return None, f"water, roof, road or furniture under the pad ({label})"
        qz.append(z)
    if max(qz) - min(qz) > max_range + 100.0:
        return None, f"ground varies over {max_range:.0f} cm"
    # stage 2: the full grid over the pad and its rim
    zs = []
    nx = max(3, int(round(pw / GRID)))
    ny = max(3, int(round(pd / GRID)))
    for i in range(nx + 1):
        for j in range(ny + 1):
            dx = pcx - pw / 2.0 + pw * i / nx
            dy = pcy - pd / 2.0 + pd * j / ny
            wx, wy = rel(cx, cy, yaw, dx, dy)
            z, label = trace_point(wx, wy, [])
            if z is None:
                return None, "no ground under the pad"
            if min_z is not None and z <= min_z:
                return None, f"at/below bay water under the pad ({label} z {z:.0f})"
            if water_z is not None and z <= water_z + 20.0:
                return None, f"at/below the probed water under the pad ({label} z {z:.0f})"
            if not is_dry(label):
                return None, f"water, roof, road or furniture under the pad ({label})"
            zs.append(z)
    mn, mx = min(zs), max(zs)
    if mx - mn > max_range:
        return None, f"ground varies over {max_range:.0f} cm"
    if not clear.is_clear(x0, x1, y0, y1, mn - PLINTH_BELOW - 20.0, mx + PAD_OVER + SITE_H,
                          margin=MARGIN):
        return None, "blocked (see Clearance log)"
    if not clear.is_clear(u0, u1, v0, v1, water_z - 200.0, mx + PAD_OVER + 200.0, margin=50.0):
        return None, "dock corridor blocked (see Clearance log)"
    for dx, dy in quick:                       # stand on clear.ground, never on a guessed height
        wx, wy = rel(cx, cy, yaw, dx, dy)
        gz = clear.ground(wx, wy)
        if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
            return None, "city_clear ground disagrees with the scan"
    return (mn, mx, (x0, x1, y0, y1), (u0, u1, v0, v1)), None


def find_bay_spots(clear, want, tally):
    """The first `want` accepted spots on the north pad's natural shore (yaw 180: the dock
    faces north into the water), scanning south to north, west to east."""
    found = []
    yaw = 180.0
    ys = []
    y = BAY_Y[0]
    while y <= BAY_Y[1]:
        ys.append(y)
        y += 600.0
    xs = []
    x = BAY_X[0]
    while x <= BAY_X[1]:
        xs.append(x)
        x += 600.0
    for cy in ys:
        for cx in xs:
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 6000.0 for s in found):
                continue
            wz, dist = water_probe(cx, cy, yaw)
            if wz is None:
                tally["no bay water 24-38 m seaward"] = tally.get("no bay water 24-38 m seaward", 0) + 1
                continue
            got, reason = try_spot(clear, cx, cy, yaw, MAX_RANGE_BAY, MIN_DRY_Z, None, dist, "bay cove")
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            mn, mx, aabb, corr = got
            found.append({"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                          "corr": corr, "max_range": MAX_RANGE_BAY, "water_z": wz, "dist": dist,
                          "where": "north pad bay cove"})
            if len(found) >= want:
                return found
    return found


def lakeside_block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def lakeside_offsets(lim):
    """Candidate centres round a block centre, nearest first."""
    offs = [(0.0, 0.0)]
    for step in (1500.0, 3000.0, 4500.0):
        if lim >= step:
            for dx, dy in ((step, 0.0), (-step, 0.0), (0.0, step), (0.0, -step),
                           (step, step), (-step, step), (step, -step), (-step, -step)):
                offs.append((dx, dy))
    return offs


def find_lake_spot(clear, tally):
    """The first accepted spot on the lakeside lake edge: dry level shore with lake water
    probed 24-38 m seaward, any of four cardinal yaws."""
    try:
        blocks = OP.district_blocks("lakeside")
    except Exception:  # noqa: BLE001
        blocks = []
    yaws = (0.0, 90.0, 180.0, 270.0)
    for block in blocks:
        try:
            cxb, cyb = lakeside_block_centre(block)
            bx0, bx1, by0, by1 = OP.block(block)
        except Exception:  # noqa: BLE001
            tally["bad lakeside block"] = tally.get("bad lakeside block", 0) + 1
            continue
        lim = min(bx1 - bx0, by1 - by0) / 2.0 - 500.0
        if lim < 0.0:
            tally["lakeside block too small"] = tally.get("lakeside block too small", 0) + 1
            continue
        for dx, dy in lakeside_offsets(lim):
            cx, cy = cxb + dx, cyb + dy
            for yaw in yaws:
                wz, dist = water_probe(cx, cy, yaw, want_label="water")
                if wz is None:
                    tally["no lake water 24-38 m seaward"] = tally.get("no lake water 24-38 m seaward", 0) + 1
                    continue
                got, reason = try_spot(clear, cx, cy, yaw, MAX_RANGE_LAKE, wz + 10.0, wz, dist,
                                       f"lakeside block {block}")
                if got is None:
                    tally[reason] = tally.get(reason, 0) + 1
                    continue
                mn, mx, aabb, corr = got
                return {"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                        "corr": corr, "max_range": MAX_RANGE_LAKE, "water_z": wz, "dist": dist,
                        "where": f"lakeside block {block}"}
    return None


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    load_meshes()               # real kit meshes (each with its built fallback)
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
    log(f"destroyed previous {P}* actors (this run only)")
    # allow_water: the north shore sits inside city_clear's coarse WATER plan rectangles and the
    # docks reach over the water; the dry traces, the level check and the water probes in
    # try_spot/water_probe keep every land piece on dry land (beach_north_pad.py precedent).
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    master = Batch()
    built = []
    tally_all = {}

    def claim_and_log(name, spot):
        x0, x1, y0, y1 = spot["aabb"]
        clear.claim(x0, x1, y0, y1, spot["mn"] - PLINTH_BELOW - 20.0, spot["mx"] + PAD_OVER + SITE_H)
        u0, u1, v0, v1 = spot["corr"]
        clear.claim(u0, u1, v0, v1, spot["water_z"] - 200.0, spot["mx"] + PAD_OVER + 200.0)
        built.append((name, spot))
        log(f"built {name} at ({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f}, {spot['where']}, "
            f"ground {spot['mn']:.0f}..{spot['mx']:.0f}, water {spot['water_z']:.0f} ({spot['dist']:.0f} cm out)")

    # (name, spot, min_z for its step flights) in build order: two bay coves, then the lakeside
    plan = []
    tally = {}
    bay = find_bay_spots(clear, 2, tally)
    for spot in bay:
        plan.append((NAMES[len(plan)], spot, MIN_DRY_Z))
    if len(bay) < 2:
        log(f"bay coves: {len(bay)} of 2 sites found")
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v
    tally = {}
    lake = find_lake_spot(clear, tally)
    if lake is not None:
        plan.append((NAMES[len(plan)], lake, lake["water_z"] + 10.0))
    else:
        log("lakeside: no site found")
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v

    for name, spot, min_z in plan:
        rng = random.Random(4080 + len(built))
        # re-check the exact spot now (earlier sites' claims included) before building
        got, reason = try_spot(clear, spot["cx"], spot["cy"], spot["yaw"],
                               spot["max_range"], min_z, spot["water_z"], spot["dist"], name)
        if got is None:
            log(f"skip {name}: spot no longer clear ({reason})")
            SKIPPED.append(name)
            continue
        try:
            site_batch = build_site(clear, rng, name, spot, min_z)
        except Exception:
            log(f"builder failed for {name} (site discarded, nothing merged)\n{traceback.format_exc()}")
            SKIPPED.append(name)
            continue
        master.merge(site_batch)
        claim_and_log(name, spot)
        log(f"  {name}: pad top z {spot['mx'] + PAD_OVER:.0f}, frame yaw {spot['yaw']:.0f}")
    master.flush()
    log(f"launch sites built: {len(built)} ({', '.join(n for n, _ in built) or 'none'})")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    if tally_all:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally_all.items())))
    for key in ("launch sites", "launch pads", "rental huts", "hut signs", "hut slats", "folded vests",
                "paddles", "kayak racks", "kayaks", "board racks", "paddleboards", "docks",
                "dock planks", "dock piles", "dock cleats", "dock ladders", "life rings", "buoys",
                "buoy ropes", "mooring lines", "deck planks",
                "smoothie bars",
                "bar signs", "bar slats", "blenders", "bar jars", "back bar bottles", "fruit",
                "cafe tables", "stools", "umbrellas",
                "hanging vests", "totems", "benches", "palms", "planter beds", "bollards",
                "festoon spans", "festoon bulbs", "shore dressing", "step flights", "signs", "lights"):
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
