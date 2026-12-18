"""fix_par_sky_trams: par_sky_trams.py (SWARM job 821) as `cable` rides (SWARM row 1193).

SWARM.md job table, row 1193, word for word:
"Script-fix rows so every cable car, gondola and zipline is a `cable` ride: `wonder_cablecar` (329),
`par_gondola_sky_line` (1060), `par_ziplines` (378 and 651), and any other zip or cable line the scripts
build: route points along the cable, cabins or harness seats as ride cars, a station at each end."

This is a copy of par_sky_trams.py (job 821, the other cable cars the row names) with ONLY the ride
contract changed (SWARM.md, "Everything works: the Dec 17 attractions and making the city usable"): the
same prefix, folder, stations, towers, cables and cabins, nothing moved and no new footprints. Changes:
- the cabins keep their tags and also get `WurkRideCar`, `ride:pstmx_cable`, `car:<n>` and `seat:<cm>`
  (the seat drop below each cabin's grip origin);
- one `WurkRideStation` box on each station platform, tagged `type:cable` and `ride:pstmx_cable`;
- a chain of route point actors along the cable centreline, labelled `pstmx_trk_pstmx_cable_<0000>` and
  tagged `WurkRidePoint`, `i:<n>` and `ride:pstmx_cable`, one every 4 m (within the contract's 2-5 m)
  following the sagged cable, yaw along it and pitch its slope.
The original script follows.

par_sky_trams: rideable sky tram over the ship channel (job 821).

SWARM.md job table, row 821, word for word:
"| 821 | `par_sky_trams` | Rideable sky tram over the channel: cable cars between two hilltop stations, each with a lounge (rideable: cabins move on a loop) | `pstmx_` | `City/Paradise/SkyTrams` |  | open |"

SWARM.md, "### Passes on 752-789 and paradise layer 8 (797-837, Dec 13)", word for
word (the part that governs this job): "818-837 are add-only hangouts for every
family, with the same rules as 739-758: own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and
log where that finds nothing, invented names, no people, no real brands, no browns
on furniture, never Ryan's tower, clear of every earlier job's pieces. The rideable
ones (819 wave rider park, 821 sky trams, 826 resort river rapids, 834 dune buggy
park) must be usable by the user. Anything in the bay stays clear of every boat
lane. Every RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia.
Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like
Athens!)..."

What it builds (label prefix pstmx_, folder City/Paradise/SkyTrams; engine shapes
and existing materials only, no new assets): one aerial tram crossing the
north-east ship channel (city_ocean.py heading HC 40 deg, cut half width 12 deg
plus 10 deg falloff) between two hilltop stations, one on each flank of the
channel, each station with a lounge:
  - two stations (SOLANA POINT on the south-east flank, VISTA ALTA on the
    north-west flank), facing across the channel at each other: a pier-raised
    deck (pit between the two boarding platforms, so a cabin floor sits flush
    with the platform top), a mullioned glass hall with portal opening, overhead
    cable rails, bullwheels on columns in the pit, drive and counterweights, a
    roof slab with plant, vents and a beacon, an external stone stair up the
    side from a small forecourt pad with gate piers and an arrival sign, and a
    rear lounge terrace at deck level reached from the hall's rear doors and
    from the stair landing: pergola, bar counter with a bottle gantry and
    stools, a fire table with sofas facing it, a sofa pair with a coffee table,
    high tables, palm and shrub planters, festoon lights, glass parapets and a
    lit invented-name sign;
  - up to two lattice steel towers near the shores (at about 20% and 80% of the
    crossing, searched along the line), each on dry traced ground outside the
    channel cut, with sheave trains for both cables, a work platform, ladder
    and beacon;
  - two cables 260 cm apart on the sagged line station -> towers -> station,
    heights solved so the cable stays clear of the traced ground and lifted
    where a standing piece blocks a span, every laid segment checked with
    Clearance before it is queued;
  - rideable cabins: separate actors pstmx_cabin_<n>, origin at the cable grip,
    tagged WurkCableCabin and WurkSkyTramCabin, spaced evenly along both cables
    (6 per cable) plus one standing at each station platform with its floor
    flush with the platform top. The run log lists each cabin's arc position
    and both cable lengths so the PC can put them on the loop (out on one
    cable, back on the other, round the bullwheels). Cabins stand still here;
    the script itself never animates anything.

Where (found at run time, nothing guessed): station candidates sit on both
channel flanks at angular offsets 28/31/34/37 deg off the centreline (outside
the 12 deg cut plus 10 deg falloff, in the gaps between the earlier channel
bands: mansions 14/18/22, cliff bars 16/20/24, lookouts 27/33, sun decks 30/36,
olive 38/44) at radii 48500..64500 cm from the city centre, radii stepped
between the earlier jobs' grids. Every candidate must pass, in order: River
Walk keep-out and the port search box at centre and footprint corners, dry
traced ground at every pier, deck corner and hall sample (more than 200 cm over
the water) with at most 750 cm of variation, a dry stair foot and forecourt pad
whose top sits below the deck and below the stair tread line, and a full
Clearance check of the whole footprint AABB. The first passing candidate on
each flank wins; the two stations must also stand at least 300 m apart. Towers
additionally need dry ground at centre and plinth corners, an angular offset
of at least 17 deg off the centreline (clear of the shipping lane), and a
clear 520 cm square. If either station fails every candidate, nothing is
built at all (a one-sided tram is not a tram); a tower slot that finds no
clear dry base is logged and skipped, which just lengthens that cable span.
- The whole reach lies inside city_clear's bay-water plan rectangle, so the
  Clearance is made with allow_water=True (the channel_mansions /
  par_cliff_restaurants precedent: the shore hills are dry land inside that
  rectangle). The dry-ground sampling above is the real water guard: any water
  or no-ground sample under a pier, stair or tower skips the site, and towers
  are kept out of the cut and the boat lane by the angular-offset test.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with
  pstmx_, and nothing else. It never moves, hides, re-materials or deletes
  anything it did not make. Its "Removes" is nothing; it hides nothing.
  Materials are all loaded and checked before anything is destroyed.
- Every footprint (station, tower, each forecourt, each cable segment chunk,
  each cabin) is checked with city_clear.Clearance.is_clear before anything
  is placed for it and claimed afterwards. Repeated parts are instanced (one
  ISM actor per part and material); each cabin is one actor with instanced
  parts. Heights stand on clear.ground(x, y) traces only, never guessed.
- Units are centimetres, z is up. No people, no real brands, invented names
  only, no browns. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/fix_par_sky_trams.py"
Log: fix_par_sky_trams.txt next to this script.
Model: Muse Ember 1.1 Free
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
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "pstmx_"
FOLDER = "City/Paradise/SkyTrams"

# Ride contract (SWARM row 1193): the id starts with the job prefix. seat:<cm> is the seat drop from the
# actor origin (the cable grip) down to the bench top, which sits 288 cm under the grip in this cabin.
RIDE = P + "cable"
SEAT = 288.0

WATER_Z = -3750.0                # bay / channel water surface (city_ocean.py)
HC = 40.0                        # ship-channel heading, degrees (city_ocean.py)
PORT_BOX = (9000.0, 25000.0, 11000.0, 33000.0)   # district_plan.PORT_SEARCH grown by 3 km

# Station candidates per flank: (angular offset deg off centreline, radius cm).
# South-east flank (side -1, angle HC - off) first, then north-west (side +1).
CANDS_SE = [(28.0, 48500.0), (31.0, 52500.0), (28.0, 56500.0), (34.0, 48500.0),
            (31.0, 60500.0), (37.0, 52500.0), (28.0, 64500.0), (34.0, 60500.0)]
CANDS_NW = [(31.0, 52500.0), (28.0, 48500.0), (34.0, 56500.0), (28.0, 60500.0),
            (37.0, 48500.0), (31.0, 64500.0), (34.0, 52500.0), (40.0, 56500.0)]
MIN_STATION_GAP = 30000.0        # the two stations stand at least this far apart

# Station local frame: u toward the line (the other station), v left, datum z0 is
# the highest traced ground under the main samples. Deck top local DECK, pit floor
# PIT, platform top PLAT, cable at PLAT + 326 (cabin floor flush with platform).
DECK = 260.0
PIT = DECK - 40.0
PLAT = DECK + 11.0
CABLE_Z = PLAT + 326.0           # station cable height over datum; grip at this z
HALL_TOP = 990.0
PAV = DECK + 5.0                 # rear lounge paving top
MAX_RANGE = 750.0                # max traced-ground range the piers can step into
FOUND_BELOW = 120.0              # foundations start this far under the lowest sample

# Footprint the Clearance check and claim cover, local (u, v): forecourt pad and
# stair foot at the -u/+v corner included.
SU0, SU1 = -2150.0, 1150.0
SV0, SV1 = -700.0, 1020.0
LEGS = [(950.0, 470.0), (950.0, -470.0), (-950.0, 470.0), (-950.0, -470.0),
        (-1700.0, 550.0), (-1700.0, -550.0)]
MAIN_SAMPLES = LEGS + [(-1850.0, -700.0), (1100.0, -700.0), (-1850.0, 700.0), (1100.0, 700.0),
                       (-1000.0, -500.0), (1000.0, -500.0), (-1000.0, 500.0), (1000.0, 500.0),
                       (-1400.0, 0.0), (0.0, 0.0)]
STAIR_SAMPLES = [(-1950.0, 770.0), (-1350.0, 770.0)]
PAD_CORNERS = [(-2150.0, 620.0), (-2150.0, 1020.0), (-1750.0, 620.0), (-1750.0, 1020.0)]
STAIR_U0, STAIR_U1, STAIR_VC = -1920.0, -800.0, 770.0     # tread run (centres), centreline v

TOWER_H = 2600.0                 # nominal sheave height over tower ground
TOWER_MAX = 4800.0               # a tower may grow this much over its ground
TOWER_HALF = 260.0               # checked/claimed half-extent (platform is +-210)
CABLE_SEP = 130.0                # half the cable spacing (cabins are ~184 wide)
CLEAR_MIN = 700.0                # cable keeps this far over the traced ground
SAG_FRAC, SAG_MAX = 0.012, 450.0
CAB_PER_CABLE = 6
CABIN_HALF_X, CABIN_HALF_Y = 165.0, 125.0

NAMES = {-1.0: ("SOLANA POINT", "FAROL LOUNGE"), 1.0: ("VISTA ALTA", "CIMA LOUNGE")}

# Existing materials only. Every path below was checked under unreal/Content on this
# branch. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "furnwhite": ["/Game/City/Furniture/M_Furn_White"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "pavers": ["/Game/City/RealBuildings/M_RB_Pavers"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "glassb": ["/Game/Materials/M_Glass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "darkglass": ["/Game/Bay/MI_Bay_DarkGlass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
    "gloww": ["/Game/City/Signage/M_SGN_GlowWhite"],
    "sign": ["/Game/City/RealBuildings/M_RBT_PavilionGlow"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

M = {}
LOG = []
COUNT = {}
CABIN_LOG = []
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only; a key with nothing loadable stops the run before any destroy."""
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
    for path in (PALM, TEXT_MAT):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required asset missing: {path}")
    log(f"materials: {len(M)} existing assets loaded, none created; palm and text material present")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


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
                 yaw=yaw, pitch=pitch, roll=0.0, sx=ln / 100.0, sy=w / 100.0, sz=h / 100.0)


def cyl_t(p, q, r):
    """Transform for a cylinder (axis local Z) running p -> q, radius r."""
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1e-3:
        return None
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(math.hypot(dx, dy), dz))
    return xform((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0, (p[2] + q[2]) / 2.0,
                 yaw=yaw, pitch=pitch, roll=0.0, sx=r / 50.0, sy=r / 50.0, sz=ln / 100.0)


_sds = [None]
_flagged = set()


def _subobject_system():
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    return _sds[0]


def _flag_ism(mat):
    if mat is None:
        return
    base = mat.get_base_material()
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pstmx_ actor to clean up next run
    a.set_folder_path(FOLDER)
    so = _subobject_system()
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged, or it warns
        _flag_ism(_m)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


def add_ism_component(actor, mesh, mat, transforms, shadow=True):
    """Add one ISM component (instances in the actor's own space) to a placed actor, e.g. a cabin."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    so = _subobject_system()
    root = so.k2_gather_subobject_data_for_instance(actor)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    for _m in comp.get_materials():
        _flag_ism(_m)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, False)
    return comp


NO_SHADOW_MK = ("glow", "bulb", "sign", "gloww")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue,
    then spawns the queued signs and lights. The namespace keeps actor labels unique across batches."""

    def __init__(self, ns):
        self.ns = ns
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if t is None:
            return
        if mk is not None and mk not in MATS:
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

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def beam(self, label, mk, p, q, w, h=None):
        self._put(label, CUBE, mk, beam_t(p, q, w, h))

    def rod(self, label, mk, p, q, r):
        self._put(label, CYL, mk, cyl_t(p, q, r))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        actors = len(self.q)
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not (mk in NO_SHADOW_MK or (mk or "").startswith("glass"))
            ism_actor(f"{self.ns}_{label}_{(mk or 'own')}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk is not None else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []
        return actors, n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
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
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + label)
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward toward the line, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (toward the line), ly left, heights above the datum oz."""

    def __init__(self, b, ox, oy, yaw=0.0, oz=0.0):
        self.b, self.ox, self.oy, self.yaw, self.oz = b, ox, oy, yaw, oz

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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def beam(self, label, mk, p, q, w, h=None):
        """A box beam between local points p and q, each (u, v, z over datum)."""
        p0 = self.world(p[0], p[1])
        q0 = self.world(q[0], q[1])
        self.b.beam(label, mk, (p0[0], p0[1], self.oz + p[2]), (q0[0], q0[1], self.oz + q[2]), w, h)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def palm(self, label, lx, ly, z, s=0.9):
        x, y = self.world(lx, ly)
        yaw = (abs(lx) * 0.37 + abs(ly) * 0.91) % 360.0
        self.b._put(label, PALM, None, xform(x, y, self.oz + z, yaw, 0.0, 0.0, s, s, s))
        bump("palms")

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw, self.oz)


def aabb_of(ox, oy, yaw, u0, u1, v0, v1):
    xs, ys = [], []
    for lx in (u0, u1):
        for ly in (v0, v1):
            x, y = rel(ox, oy, yaw, lx, ly)
            xs.append(x)
            ys.append(y)
    return min(xs), max(xs), min(ys), max(ys)


def polar(r, deg):
    a = math.radians(deg)
    return r * math.cos(a), r * math.sin(a)


def ang_off(x, y):
    """Angular distance (deg) of (x, y) from the channel centreline heading HC."""
    d = abs(math.degrees(math.atan2(y, x)) - HC) % 360.0
    return min(d, 360.0 - d)


# ------------------------------------------------------------------ site search
def dry(z, over=200.0):
    return z is not None and z > WATER_Z + over


def evaluate_station(clear, cand, side, avoid_xy):
    """Full site test for one station candidate. Returns a plan dict, or None (skip logged)."""
    off, r = cand
    x, y = polar(r, HC + side * off)
    tx, ty = polar(r, HC - side * off)          # mirror point across the channel
    yaw = math.degrees(math.atan2(ty - y, tx - x))
    tag = f"station {'SE' if side < 0 else 'NW'} off{off:.0f} r{r:.0f}"
    if avoid_xy is not None and math.hypot(x - avoid_xy[0], y - avoid_xy[1]) < MIN_STATION_GAP:
        log(f"skip {tag} at ({x:.0f}, {y:.0f}): within {MIN_STATION_GAP:.0f} cm of the other station")
        return None
    # River Walk keep-out and the port box first: plain maths, no traces wasted.
    corners = [rel(x, y, yaw, lx, ly) for lx in (SU0, SU1) for ly in (SV0, SV1)]
    for (cx, cy) in [(x, y)] + corners:
        if RWK.rw_keepout(cx, cy):
            log(f"skip {tag} at ({x:.0f}, {y:.0f}): inside the River Walk keep-out")
            return None
        if PORT_BOX[0] <= cx <= PORT_BOX[1] and PORT_BOX[2] <= cy <= PORT_BOX[3]:
            log(f"skip {tag} at ({x:.0f}, {y:.0f}): inside the port search box")
            return None
    # Ground under every main sample must be dry land; stair samples may sit lower.
    gmap = {}
    for (lx, ly) in MAIN_SAMPLES + STAIR_SAMPLES + PAD_CORNERS:
        sx, sy = rel(x, y, yaw, lx, ly)
        z = clear.ground(sx, sy)
        gmap[(lx, ly)] = z
        need = 200.0 if (lx, ly) in MAIN_SAMPLES else 60.0
        if not dry(z, need):
            log(f"skip {tag} at ({x:.0f}, {y:.0f}): sample ({lx:.0f}, {ly:.0f}) ground {z} is water or no ground")
            return None
    mainzs = [gmap[k] for k in MAIN_SAMPLES]
    if max(mainzs) - min(mainzs) > MAX_RANGE:
        log(f"skip {tag} at ({x:.0f}, {y:.0f}): main ground varies {max(mainzs) - min(mainzs):.0f} cm, "
            f"too steep for the piers")
        return None
    z0 = max(mainzs)
    loc = {k: (v - z0) for k, v in gmap.items()}
    # The forecourt pad top must sit below deck level, and the stair's mid ground
    # must sit below its tread line, or the side stair would be buried there.
    pad_top = max(loc[k] for k in PAD_CORNERS) + 10.0
    if pad_top > DECK + 20.0:
        log(f"skip {tag} at ({x:.0f}, {y:.0f}): forecourt pad top {pad_top:.0f} cm local is over the deck")
        return None
    rise = DECK - pad_top
    frac_mid = (-1350.0 - STAIR_U0) / (STAIR_U1 - STAIR_U0)
    tread_mid = pad_top + frac_mid * rise
    if loc[(-1350.0, 770.0)] > tread_mid + 5.0:
        log(f"skip {tag} at ({x:.0f}, {y:.0f}): mid-stair ground {loc[(-1350.0, 770.0)]:.0f} cm is over "
            f"its tread line {tread_mid:.0f} cm")
        return None
    x0, x1, y0, y1 = aabb_of(x, y, yaw, SU0, SU1, SV0, SV1)
    zlo = min(gmap.values()) - FOUND_BELOW
    ztop = z0 + 1250.0
    if not clear.is_clear(x0, x1, y0, y1, zlo - 60.0, ztop, 50.0, what=tag):
        return None
    return {"x": x, "y": y, "yaw": yaw, "z0": z0, "gmap": loc, "pad_top": pad_top,
            "aabb": (x0, x1, y0, y1, zlo - 60.0, ztop), "label": tag, "off": off, "r": r, "side": side}


def find_station(clear, side, avoid_xy):
    cands = CANDS_SE if side < 0 else CANDS_NW
    log(f"station {'SE' if side < 0 else 'NW'}: trying {len(cands)} channel-flank candidates")
    for cand in cands:
        plan = evaluate_station(clear, cand, side, avoid_xy)
        if plan is not None:
            log(f"station {'SE' if side < 0 else 'NW'}: {plan['label']} at ({plan['x']:.0f}, {plan['y']:.0f}) "
                f"yaw {plan['yaw']:.1f}, datum ground {plan['z0']:.0f}")
            return plan
    return None


def find_tower(clear, a_xy, b_xy, frac, other_towers):
    """A clear dry tower base near fraction `frac` of the crossing. (dict or None, skip logged)."""
    dx, dy = b_xy[0] - a_xy[0], b_xy[1] - a_xy[1]
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    px, py = -uy, ux
    yaw = math.degrees(math.atan2(dy, dx))
    nom = (a_xy[0] + dx * frac, a_xy[1] + dy * frac)
    for da in (0.0, 600.0, -600.0, 1200.0, -1200.0, 1800.0, -1800.0, 2600.0, -2600.0):
        for dp in (0.0, 400.0, -400.0, 800.0, -800.0, 1300.0, -1300.0):
            x, y = nom[0] + ux * da + px * dp, nom[1] + uy * da + py * dp
            if math.hypot(x, y) < 38000.0 or ang_off(x, y) < 17.0:
                continue                      # inside the cut / shipping lane, or too close in
            if math.hypot(x - a_xy[0], y - a_xy[1]) < 4500.0 or math.hypot(x - b_xy[0], y - b_xy[1]) < 4500.0:
                continue
            if any(math.hypot(x - t["x"], y - t["y"]) < 9000.0 for t in other_towers):
                continue
            g = clear.ground(x, y)
            if not dry(g, 250.0):
                continue
            corners = []
            ok = True
            for (lx, ly) in ((70.0, 70.0), (70.0, -70.0), (-70.0, 70.0), (-70.0, -70.0)):
                cx, cy = rel(x, y, yaw, lx, ly)
                cz = clear.ground(cx, cy)
                if not dry(cz, 150.0):
                    ok = False
                    break
                corners.append(cz)
            if not ok or max(corners) - min(corners) > 150.0:
                continue
            if not clear.is_clear(x - TOWER_HALF, x + TOWER_HALF, y - TOWER_HALF, y + TOWER_HALF,
                                  g - 80.0, g + TOWER_MAX + 120.0, 20.0, what=""):
                continue
            return {"x": x, "y": y, "g": g, "gmin_rel": min(corners) - g, "frac": frac, "yaw": yaw}
    log(f"tower near {frac:.0%} of the crossing: no clear dry base, skipped (longer cable span)")
    return None


# ------------------------------------------------------------------ cable maths
def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    return (dx / n, dy / n) if n > 1e-6 else (1.0, 0.0)


def left(d):
    return (-d[1], d[0])


def dir_at(pts, i):
    if i == 0:
        return unit((pts[0][0], pts[0][1]), (pts[1][0], pts[1][1]))
    if i == len(pts) - 1:
        return unit((pts[-2][0], pts[-2][1]), (pts[-1][0], pts[-1][1]))
    d0 = unit((pts[i - 1][0], pts[i - 1][1]), (pts[i][0], pts[i][1]))
    d1 = unit((pts[i][0], pts[i][1]), (pts[i + 1][0], pts[i + 1][1]))
    v = (d0[0] + d1[0], d0[1] + d1[1])
    return unit((0.0, 0.0), v)


def solve_heights(pts, caps, clear):
    """Raise cable vertices (towers only; stations are capped at their own z) until the sagged
    cable is CLEAR_MIN over the traced ground on every span."""
    for _ in range(3):
        for i in range(len(pts) - 1):
            p, q = pts[i], pts[i + 1]
            span = math.sqrt((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 + (q[2] - p[2]) ** 2)
            sag = min(SAG_FRAC * span, SAG_MAX)
            need = 0.0
            for k in range(2, 19):
                t = k / 20.0
                g = clear.ground(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
                if g is None:
                    continue
                cz = p[2] + (q[2] - p[2]) * t - 4.0 * sag * t * (1.0 - t)
                need = max(need, g + CLEAR_MIN - cz)
            if need > 0.5:
                pts[i][2] += min(need, max(0.0, caps[i] - pts[i][2]))
                pts[i + 1][2] += min(need, max(0.0, caps[i + 1] - pts[i + 1][2]))


def lift_spans(pts, caps, clear, rounds=2):
    """Raise tower vertices where a span is blocked by something standing, so the cable clears it."""
    for _ in range(rounds):
        raised = 0
        for i in range(len(pts) - 1):
            p, q = pts[i], pts[i + 1]
            span = math.sqrt((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 + (q[2] - p[2]) ** 2)
            sag = min(SAG_FRAC * span, SAG_MAX)
            n = max(1, int(math.ceil(span / 1100.0)))
            hit = False
            for k in range(n):
                t0, t1 = k / float(n), (k + 1) / float(n)
                a = (p[0] + (q[0] - p[0]) * t0, p[1] + (q[1] - p[1]) * t0,
                     p[2] + (q[2] - p[2]) * t0 - 4.0 * sag * t0 * (1.0 - t0))
                c = (p[0] + (q[0] - p[0]) * t1, p[1] + (q[1] - p[1]) * t1,
                     p[2] + (q[2] - p[2]) * t1 - 4.0 * sag * t1 * (1.0 - t1))
                if not clear.is_clear(min(a[0], c[0]) - 45.0, max(a[0], c[0]) + 45.0,
                                      min(a[1], c[1]) - 45.0, max(a[1], c[1]) + 45.0,
                                      min(a[2], c[2]) - 45.0, max(a[2], c[2]) + 45.0, what=""):
                    hit = True
                    break
            if hit:
                for j in (i, i + 1):
                    room = max(0.0, caps[j] - pts[j][2])
                    step = min(300.0, room)
                    if step > 0.5:
                        pts[j][2] += step
                        raised += 1
        if not raised:
            return


def cable_samples(pts, step=1100.0):
    out = []
    for i in range(len(pts) - 1):
        p, q = pts[i], pts[i + 1]
        span = math.sqrt((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 + (q[2] - p[2]) ** 2)
        sag = min(SAG_FRAC * span, SAG_MAX)
        n = max(1, int(math.ceil(span / step)))
        for k in range(n):
            t = k / float(n)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t,
                        p[2] + (q[2] - p[2]) * t - 4.0 * sag * t * (1.0 - t)))
    out.append(tuple(pts[-1]))
    return out


def cable_arclength(pts):
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + math.dist(pts[i - 1], pts[i]))
    return cum


def point_at(pts, cum, s):
    s = max(0.0, min(s, cum[-1]))
    lo, hi = 0, len(cum) - 1
    while lo < hi - 1:
        mid = (lo + hi) // 2
        if cum[mid] <= s:
            lo = mid
        else:
            hi = mid
    p, q = pts[lo], pts[min(lo + 1, len(pts) - 1)]
    seg = (cum[lo + 1] - cum[lo]) if lo + 1 < len(cum) else 1.0
    t = (s - cum[lo]) / seg if seg > 1e-6 else 0.0
    yaw = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t,
            p[2] + (q[2] - p[2]) * t, yaw)


# ------------------------------------------------------------------ shared furniture builders
def glass_rail_x(f, tag, u0, u1, v, z, posts):
    """Glass parapet along local x at fixed v: panes, steel shoe and cap, posts at `posts` (u values)."""
    n = max(1, int(round(abs(u1 - u0) / 210.0)))
    for k in range(n):
        a = u0 + (u1 - u0) * k / n
        b = u0 + (u1 - u0) * (k + 1) / n
        if b - a > 24.0:
            f.boxc(f"{tag}_pane", "roofglass", (a + b) / 2.0, v, z + 57.0, abs(b - a) - 12.0, 4.0, 90.0)
        f.boxc(f"{tag}_shoe", "steel", (a + b) / 2.0, v, z + 6.0, abs(b - a), 10.0, 12.0)
        f.boxc(f"{tag}_cap", "steel", (a + b) / 2.0, v, z + 105.0, abs(b - a), 10.0, 6.0)
    for pu in posts:
        f.box(f"{tag}_post", "blackmetal", pu, v, z, z + 108.0, 10.0, 10.0)


def glass_rail_y(f, tag, v0, v1, u, z, posts):
    """Glass parapet along local y at fixed u: posts at `posts` (v values)."""
    n = max(1, int(round(abs(v1 - v0) / 210.0)))
    for k in range(n):
        a = v0 + (v1 - v0) * k / n
        b = v0 + (v1 - v0) * (k + 1) / n
        if b - a > 24.0:
            f.boxc(f"{tag}_pane", "roofglass", u, (a + b) / 2.0, z + 57.0, 4.0, abs(b - a) - 12.0, 90.0)
        f.boxc(f"{tag}_shoe", "steel", u, (a + b) / 2.0, z + 6.0, 10.0, abs(b - a), 12.0)
        f.boxc(f"{tag}_cap", "steel", u, (a + b) / 2.0, z + 105.0, 10.0, abs(b - a), 6.0)
    for pv in posts:
        f.box(f"{tag}_post", "blackmetal", u, pv, z, z + 108.0, 10.0, 10.0)


def rail_posts(a0, a1, step=210.0, end=True):
    """Post positions along a rail run from a0 toward a1, both ends included unless end=False."""
    n = max(1, int(round(abs(a1 - a0) / step)))
    pts = [a0 + (a1 - a0) * k / n for k in range(n + 1)]
    return pts if end else pts[:-1]


def sofa(f, tag, u, v, zp, yaw=0.0):
    """A two-seat outdoor sofa, long axis across local x of its sub-frame, facing +x of the sub-frame."""
    g = f.sub(u, v, yaw)
    g.box(f"{tag}_base", "blackmetal", 0.0, 0.0, zp, zp + 30.0, 84.0, 200.0)
    g.box(f"{tag}_back", "blackmetal", -38.0, 0.0, zp + 30.0, zp + 82.0, 14.0, 200.0)
    for s in (-1.0, 1.0):
        g.box(f"{tag}_arm", "blackmetal", 0.0, s * 96.0, zp + 30.0, zp + 58.0, 84.0, 12.0)
    g.box(f"{tag}_seat", "cream", 4.0, 0.0, zp + 30.0, zp + 47.0, 72.0, 190.0)
    for s in (-1.0, 1.0):
        g.box(f"{tag}_cush", "navy", -26.0, s * 48.0, zp + 46.0, zp + 76.0, 12.0, 88.0, pitch=-10.0)


def coffee_table(f, tag, u, v, zp):
    f.box(f"{tag}_top", "stonelight", u, v, zp + 38.0, zp + 44.0, 60.0, 120.0)
    f.box(f"{tag}_leg", "blackmetal", u, v, zp, zp + 38.0, 44.0, 90.0)


def bar_stool(f, tag, u, v, zp):
    f.cyl(f"{tag}_base", "blackmetal", u, v, zp, zp + 3.0, 18.0)
    f.cyl(f"{tag}_stem", "steel", u, v, zp + 3.0, zp + 62.0, 3.0)
    f.cyl(f"{tag}_ring", "steel", u, v, zp + 20.0, zp + 23.0, 14.0)
    f.cyl(f"{tag}_seat", "cream", u, v, zp + 62.0, zp + 70.0, 20.0)


def high_table(f, tag, u, v, zp):
    f.cyl(f"{tag}_foot", "blackmetal", u, v, zp, zp + 3.0, 20.0)
    f.cyl(f"{tag}_stem", "blackmetal", u, v, zp + 3.0, zp + 100.0, 4.0)
    f.cyl(f"{tag}_top", "stonelight", u, v, zp + 100.0, zp + 105.0, 34.0)


def planter_shrub(f, tag, u, v, zp, var=0):
    """A stone planter with soil and an irregular multi-cluster shrub (no single smooth ball)."""
    r = 58.0
    f.cyl(f"{tag}_pot", "planter", u, v, zp, zp + 55.0, r)
    f.cyl(f"{tag}_soil", "soil", u, v, zp + 50.0, zp + 56.0, r - 8.0)
    a = math.radians(37.0 * var)
    offs = [(0.0, 0.0, 100.0, 44.0), (30.0, -20.0, 84.0, 32.0), (-28.0, 24.0, 88.0, 30.0),
            (-8.0, -30.0, 112.0, 26.0)]
    for i, (ox, oy, zz, rz) in enumerate(offs):
        rx = ox * math.cos(a) - oy * math.sin(a)
        ry = ox * math.sin(a) + oy * math.cos(a)
        f.ell(f"{tag}_bush{i}", "leaf" if i % 2 else "leafb", u + rx, v + ry, zp + zz, rz * 0.95, rz * 0.95, rz * 0.7)
    bump("shrubs")


def palm_planter(f, tag, u, v, zp):
    f.cyl(f"{tag}_pot", "planter", u, v, zp, zp + 62.0, 95.0)
    f.cyl(f"{tag}_soil", "soil", u, v, zp + 57.0, zp + 63.0, 87.0)
    f.palm(f"{tag}_palm", u, v, zp + 58.0, 0.9)


def pergola(f, tag, u0, u1, v0, v1, zp):
    """Four posts, perimeter beams on top and open slats over the u0..u1 / v0..v1 area; slats run
    along v, stepping along u. A warm strip hangs under the +u beam."""
    for pu in (u0, u1):
        for pv in (v0, v1):
            f.box(f"{tag}_post", "white", pu, pv, zp, zp + 292.0, 14.0, 14.0)
    f.box(f"{tag}_beam_u0", "white", u0, (v0 + v1) / 2.0, zp + 292.0, zp + 306.0, 12.0, abs(v1 - v0) + 20.0)
    f.box(f"{tag}_beam_u1", "white", u1, (v0 + v1) / 2.0, zp + 292.0, zp + 306.0, 12.0, abs(v1 - v0) + 20.0)
    for pv in (v0, v1):
        f.box(f"{tag}_beam_v", "white", (u0 + u1) / 2.0, pv, zp + 292.0, zp + 306.0, abs(u1 - u0) - 12.0, 12.0)
    x = u0
    while x <= u1 + 0.5:
        f.box(f"{tag}_slat", "white", x, (v0 + v1) / 2.0, zp + 306.0, zp + 312.0, 10.0, abs(v1 - v0) + 20.0)
        x += 42.0
    f.box(f"{tag}_led", "bulb", u1, (v0 + v1) / 2.0, zp + 288.0, zp + 292.0, 8.0, abs(v1 - v0) - 60.0)


def string_light(f, tag, p, q):
    """A sagging wire with warm bulbs from local p to q, each (u, v, z)."""
    sag = 26.0
    n = 14
    prev = None
    for k in range(n + 1):
        t = k / float(n)
        cur = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t,
               p[2] + (q[2] - p[2]) * t - 4.0 * sag * t * (1.0 - t))
        if prev is not None:
            f.beam(f"{tag}_wire", "blackmetal", prev, cur, 1.6)
        if 0 < k < n and k % 2 == 0:
            f.ell(f"{tag}_bulb", "bulb", cur[0], cur[1], cur[2] - 5.0, 3.0, 3.0, 4.0)
        prev = cur


def fire_table(f, tag, u, v, zp):
    """A low stone fire table: steel rim, glowing ember bed with dark logs, sofas facing across it."""
    f.box(f"{tag}_base", "darkstone", u, v, zp, zp + 52.0, 140.0, 220.0)
    f.box(f"{tag}_rim_u", "steel", u + 66.0, v, zp + 52.0, zp + 60.0, 8.0, 226.0)
    f.box(f"{tag}_rim_u2", "steel", u - 66.0, v, zp + 52.0, zp + 60.0, 8.0, 226.0)
    f.box(f"{tag}_rim_v", "steel", u, v + 106.0, zp + 52.0, zp + 60.0, 124.0, 8.0)
    f.box(f"{tag}_rim_v2", "steel", u, v - 106.0, zp + 52.0, zp + 60.0, 124.0, 8.0)
    f.box(f"{tag}_embers", "bulb", u, v, zp + 50.0, zp + 56.0, 112.0, 190.0)
    for k in (-1.0, 0.0, 1.0):
        f.rod(f"{tag}_log", "darkstone", u + k * 20.0, v, zp + 60.0, 150.0, 6.0, roll=90.0)


# ------------------------------------------------------------------ station builders
def build_station_deck(f, tag, plan):
    """Piers, deck slab pieces (pit between the platforms), forecourt pad and the side stair."""
    gmap = plan["gmap"]
    pad_top = plan["pad_top"]
    # Piers down to their own traced ground.
    for i, (lu, lv) in enumerate(LEGS):
        gz = gmap.get((lu, lv), -FOUND_BELOW)
        f.box(f"{tag}_pier{i}", "concrete", lu, lv, gz - 60.0, DECK - 58.0, 120.0, 120.0)
        f.box(f"{tag}_piercol{i}", "darkmetal", lu, lv, DECK - 118.0, DECK - 96.0, 144.0, 144.0)
    # Deck: solid rear lounge slab, side decks under the platforms, pit floor between them.
    f.box(f"{tag}_deckrear", "concrete", -1425.0, 0.0, DECK - 60.0, DECK, 850.0, 1400.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_deckside", "concrete", 50.0, s * 465.0, DECK - 60.0, DECK, 2100.0, 470.0)
    f.box(f"{tag}_pitfloor", "darkstone", 50.0, 0.0, DECK - 100.0, PIT, 2100.0, 460.0)
    # Deck nosing strips along the outer edges (gaps where the stair lands and cables exit).
    f.box(f"{tag}_nose_back", "stonelight", -1846.0, 0.0, DECK - 4.0, DECK + 2.0, 8.0, 1400.0)
    f.box(f"{tag}_nose_m", "stonelight", -375.0, -696.0, DECK - 4.0, DECK + 2.0, 2950.0, 8.0)
    f.box(f"{tag}_nose_pa", "stonelight", -1460.0, 696.0, DECK - 4.0, DECK + 2.0, 760.0, 8.0)
    f.box(f"{tag}_nose_pb", "stonelight", 170.0, 696.0, DECK - 4.0, DECK + 2.0, 1860.0, 8.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_nose_front", "stonelight", 1096.0, s * 520.0, DECK - 4.0, DECK + 2.0, 8.0, 340.0)
    build_stair_forecourt(f, tag, plan, pad_top)


def build_stair_forecourt(f, tag, plan, pad_top):
    """Forecourt pad with gate piers and arrival sign, and the open stone stair up the +v side
    of the deck to a flush landing (the parapet gap on that side is where it lands)."""
    gmap = plan["gmap"]
    pad_bot = min(gmap[k] for k in PAD_CORNERS) - 80.0
    f.box(f"{tag}_pad", "stone", -1950.0, 820.0, pad_bot, pad_top, 400.0, 400.0)
    for i in range(4):
        for j in range(4):
            f.boxc(f"{tag}_padpav", "stonelight", -2140.0 + (i + 0.5) * 95.0, 630.0 + (j + 0.5) * 95.0,
                   pad_top + 2.5, 93.0, 93.0, 5.0)
    f.box(f"{tag}_padpath", "darkmetal", -1950.0, STAIR_VC, pad_top + 5.0, pad_top + 7.0, 380.0, 60.0)
    for pv in (660.0, 980.0):
        f.box(f"{tag}_gatepier", "stone", -2100.0, pv, pad_top + 5.0, pad_top + 165.0, 50.0, 50.0)
        f.box(f"{tag}_gatecap", "bulb", -2100.0, pv, pad_top + 165.0, pad_top + 175.0, 56.0, 56.0)
    # Arrival sign board on two posts at the pad edge, name facing the arriving path (-u).
    for pv in (700.0, 940.0):
        f.box(f"{tag}_signpost", "blackmetal", -2060.0, pv, pad_top + 5.0, pad_top + 210.0, 10.0, 10.0)
    f.box(f"{tag}_signboard", "darkmetal", -2060.0, 820.0, pad_top + 60.0, pad_top + 180.0, 8.0, 320.0)
    f.text(f"{tag}_arrsign", plan["name"], -2072.0, 820.0, pad_top + 128.0, size=20.0,
           rgb=(255, 214, 160), yaw=180.0)
    f.light(f"{tag}_pad_light", -2000.0, 820.0, pad_top + 170.0, 700.0, 1500.0)
    # The stair flight: treads from the pad top up to a flush landing at deck level.
    rise = DECK - pad_top
    n = max(6, int(math.ceil(rise / 18.0))) if rise > 0 else 6
    run = STAIR_U1 - STAIR_U0
    for i in range(n):
        top = pad_top + (i + 1) * rise / n
        cu = STAIR_U0 + (i + 0.5) * (run / n)
        f.box(f"{tag}_tread", "stonelight", cu, STAIR_VC, top - 7.0, top, run / n + 3.0, 140.0)
    for dv in (712.0, 828.0):
        f.beam(f"{tag}_stringer", "steel", (STAIR_U0 - 30.0, dv, pad_top + 2.0), (STAIR_U1 + 20.0, dv, DECK + 2.0), 8.0, 18.0)
    post_tops = []
    idxs = list(range(0, n, 4))
    if idxs[-1] != n - 1:
        idxs.append(n - 1)
    for i in idxs:
        top = pad_top + (i + 1) * rise / n
        cu = STAIR_U0 + (i + 0.5) * (run / n)
        f.box(f"{tag}_stpost", "steel", cu, 832.0, top, top + 105.0, 8.0, 8.0)
        post_tops.append((cu, 832.0, top + 102.0))
    if len(post_tops) >= 2:
        f.beam(f"{tag}_strail", "steel", post_tops[0], post_tops[-1], 6.0)
    # A support pier under the mid flight, down to its traced ground.
    frac_mid = (-1350.0 - STAIR_U0) / run
    mid_top = pad_top + frac_mid * rise
    gz = gmap.get((-1350.0, 770.0), pad_top - 200.0)
    f.cyl(f"{tag}_stpier", "concrete", -1350.0, STAIR_VC, gz - 60.0, mid_top - 5.0, 20.0)
    bump("stairs")


def build_hall(f, tag, plan):
    """The glass hall: platforms and pit machinery live here; bullwheels and cable rails."""
    # Platforms both sides, edge and tactile strips, benches, totems.
    for s in (-1.0, 1.0):
        f.box(f"{tag}_plat", "stonelight", 0.0, s * 355.0, DECK, PLAT, 1900.0, 250.0)
        f.box(f"{tag}_platedge", "darkmetal", 0.0, s * 474.0, PLAT, PLAT + 4.0, 1900.0, 12.0)
        f.box(f"{tag}_plattact", "gloww", 0.0, s * 236.0, PLAT, PLAT + 2.0, 1900.0, 12.0)
        for bu in (-600.0, 0.0, 600.0):
            f.box(f"{tag}_benchfr", "blackmetal", bu, s * 380.0, PLAT, PLAT + 38.0, 168.0, 28.0)
            f.box(f"{tag}_benchseat", "white", bu, s * 376.0, PLAT + 38.0, PLAT + 44.0, 180.0, 36.0)
            f.box(f"{tag}_benchback", "white", bu, s * 398.0, PLAT + 44.0, PLAT + 78.0, 180.0, 8.0)
        for tu in (-880.0, 880.0):
            f.box(f"{tag}_totem", "blackmetal", tu, s * 430.0, PLAT, PLAT + 230.0, 12.0, 12.0)
            f.box(f"{tag}_totemface", "sign", tu, s * 422.0, PLAT + 120.0, PLAT + 210.0, 36.0, 4.0)
    # Overhead cable rails through the hall, straps to the roof on the outer rail of each cable.
    for s in (-1.0, 1.0):
        vv = s * CABLE_SEP
        for dv in (-28.0, 28.0):
            f.box(f"{tag}_rail", "darkmetal", 445.0, vv + dv, CABLE_Z - 58.0, CABLE_Z - 26.0, 1290.0, 32.0)
        for su in (-150.0, 350.0, 850.0):
            # Straps sit on the outer rail's outer edge, clear of a passing cabin grip (grip is +-20 in v).
            f.box(f"{tag}_strap", "darkmetal", su, vv + s * 40.0,
                  CABLE_Z - 26.0, HALL_TOP - 40.0, 12.0, 16.0)
        # Portal sheave axle between the rails at the hall front, and its wheel pair.
        f.rod(f"{tag}_paxle", "steel", 1000.0, vv, CABLE_Z - 28.0, 110.0, 5.0, roll=90.0)
        f.rod(f"{tag}_psheave", "steel", 1000.0, vv, CABLE_Z - 27.0, 16.0, 25.0, roll=90.0)
        # Bullwheel on a column in the pit, drive cabinet and counterweights.
        f.cyl(f"{tag}_bwcol", "darkmetal", 0.0, vv, PIT, CABLE_Z - 28.0, 18.0)
        f.box(f"{tag}_bwbase", "darkmetal", 0.0, vv, PIT, PIT + 12.0, 120.0, 120.0)
        f.cyl(f"{tag}_bullwheel", "steel", 0.0, vv, CABLE_Z - 28.0, CABLE_Z - 4.0, 110.0)
        f.cyl(f"{tag}_bwhub", "darkmetal", 0.0, vv, CABLE_Z - 44.0, CABLE_Z + 6.0, 34.0)
    # Drive and counterweights stand in the rear pit behind the bullwheels, clear of every
    # cabin's travel sweep (cabins turn round the bullwheels at u +-240 or less).
    f.box(f"{tag}_drive", "darkmetal", -750.0, 0.0, PIT, PIT + 140.0, 300.0, 240.0)
    f.box(f"{tag}_drivetop", "steel", -750.0, 0.0, PIT + 140.0, PIT + 152.0, 316.0, 256.0)
    f.rod(f"{tag}_motor", "steel", -750.0, 0.0, PIT + 180.0, 220.0, 30.0, pitch=90.0)
    f.box(f"{tag}_cw0", "darkmetal", -450.0, 0.0, PIT, PIT + 45.0, 220.0, 180.0)
    f.box(f"{tag}_cw1", "steel", -450.0, 0.0, PIT + 45.0, PIT + 90.0, 200.0, 160.0)
    f.box(f"{tag}_cw2", "darkmetal", -450.0, 0.0, PIT + 90.0, PIT + 135.0, 180.0, 140.0)
    for (cu, cv) in ((-550.0, -100.0), (-550.0, 100.0), (-350.0, -100.0), (-350.0, 100.0)):
        f.box(f"{tag}_cwrail", "steel", cu, cv, PIT, PIT + 200.0, 10.0, 10.0)
    f.box(f"{tag}_cwbeam", "steel", -450.0, 0.0, PIT + 200.0, PIT + 212.0, 220.0, 210.0)
    # Glass walls: sides, front with the portal opening, rear with the lounge doors.
    for s in (-1.0, 1.0):
        vv = s * 500.0
        for k in range(10):
            f.boxc(f"{tag}_glass_side", "glass", -900.0 + k * 200.0, vv, (DECK + 12.0 + HALL_TOP - 40.0) / 2.0,
                   196.0, 4.0, HALL_TOP - 40.0 - DECK - 12.0)
        for mu in range(-1000, 1001, 200):
            if abs(mu) == 1000:
                continue
            f.box(f"{tag}_mull", "blackmetal", float(mu), vv, DECK, HALL_TOP - 40.0, 8.0, 10.0)
        f.box(f"{tag}_sill", "blackmetal", 0.0, vv, DECK, DECK + 12.0, 2010.0, 12.0)
        f.box(f"{tag}_head", "blackmetal", 0.0, vv, HALL_TOP - 52.0, HALL_TOP - 40.0, 2010.0, 12.0)
        f.box(f"{tag}_trans", "blackmetal", 0.0, vv, 618.0, 626.0, 2000.0, 8.0)
    # Corner posts (once each).
    for su in (-1.0, 1.0):
        for sv in (-1.0, 1.0):
            f.box(f"{tag}_corner", "blackmetal", su * 1000.0, sv * 500.0, DECK, HALL_TOP - 40.0, 14.0, 14.0)
    # Front wall (u +1000): glass beside the portal, glass header over it, portal posts.
    for s in (-1.0, 1.0):
        f.boxc(f"{tag}_glass_front", "glass", 1000.0, s * 425.0, (DECK + 12.0 + HALL_TOP - 40.0) / 2.0,
               4.0, 146.0, HALL_TOP - 40.0 - DECK - 12.0)
        f.box(f"{tag}_sill_f", "blackmetal", 1000.0, s * 425.0, DECK, DECK + 12.0, 12.0, 160.0)
        f.box(f"{tag}_trans_f", "blackmetal", 1000.0, s * 425.0, 618.0, 626.0, 8.0, 150.0)
        f.box(f"{tag}_portalpost", "blackmetal", 1000.0, s * 350.0, DECK, CABLE_Z + 70.0, 16.0, 12.0)
    f.boxc(f"{tag}_glass_hdr", "glass", 1000.0, 0.0, (CABLE_Z + 70.0 + HALL_TOP - 40.0) / 2.0,
           4.0, 700.0, HALL_TOP - 40.0 - CABLE_Z - 70.0)
    for mv in (-175.0, 0.0, 175.0):
        f.box(f"{tag}_mull_hdr", "blackmetal", 1000.0, mv, CABLE_Z + 70.0, HALL_TOP - 40.0, 10.0, 8.0)
    f.box(f"{tag}_head_f", "blackmetal", 1000.0, 0.0, HALL_TOP - 52.0, HALL_TOP - 40.0, 12.0, 1010.0)
    # Rear wall (u -1000): glass beside the opening, header over it, sliding doors parked on it.
    for s in (-1.0, 1.0):
        f.boxc(f"{tag}_glass_rear", "glass", -1000.0, s * 380.0, (DECK + 12.0 + HALL_TOP - 40.0) / 2.0,
               4.0, 236.0, HALL_TOP - 40.0 - DECK - 12.0)
        f.box(f"{tag}_sill_r", "blackmetal", -1000.0, s * 380.0, DECK, DECK + 12.0, 12.0, 250.0)
        f.box(f"{tag}_trans_r", "blackmetal", -1000.0, s * 380.0, 618.0, 626.0, 8.0, 240.0)
        f.box(f"{tag}_rearpost", "blackmetal", -1000.0, s * 260.0, DECK, DECK + 300.0, 12.0, 10.0)
        f.boxc(f"{tag}_doorpark", "glass", -1006.0, s * 385.0, (DECK + 12.0 + DECK + 292.0) / 2.0,
               4.0, 220.0, 280.0)
        f.box(f"{tag}_doorhandle", "steel", -1010.0, s * 278.0, DECK + 110.0, DECK + 190.0, 4.0, 5.0)
    f.boxc(f"{tag}_glass_hdr_r", "glass", -1000.0, 0.0, (DECK + 300.0 + HALL_TOP - 40.0) / 2.0,
           4.0, 520.0, HALL_TOP - 40.0 - DECK - 300.0)
    f.box(f"{tag}_lintel_r", "blackmetal", -1000.0, 0.0, DECK + 292.0, DECK + 300.0, 10.0, 530.0)
    f.box(f"{tag}_track_r", "darkmetal", -1007.0, 0.0, DECK + 292.0, DECK + 301.0, 8.0, 530.0)
    f.box(f"{tag}_head_r", "blackmetal", -1000.0, 0.0, HALL_TOP - 52.0, HALL_TOP - 40.0, 12.0, 1010.0)
    # Roof slab, fascia with LED strips, name panel and lit text facing the line.
    f.box(f"{tag}_roof", "white", 0.0, 0.0, HALL_TOP - 40.0, HALL_TOP, 2240.0, 1240.0)
    f.box(f"{tag}_fascia_f", "darkmetal", 1125.0, 0.0, HALL_TOP - 44.0, HALL_TOP + 4.0, 14.0, 1268.0)
    f.box(f"{tag}_fascia_b", "darkmetal", -1125.0, 0.0, HALL_TOP - 44.0, HALL_TOP + 4.0, 14.0, 1268.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_fascia_s", "darkmetal", 0.0, s * 627.0, HALL_TOP - 44.0, HALL_TOP + 4.0, 2236.0, 14.0)
        f.box(f"{tag}_led_side", "glow", 0.0, s * 636.0, HALL_TOP - 32.0, HALL_TOP - 28.0, 2100.0, 4.0)
        f.box(f"{tag}_led_front", "glow", 1134.0, s * 525.0, HALL_TOP - 32.0, HALL_TOP - 28.0, 4.0, 190.0)
    f.box(f"{tag}_led_back", "glow", -1134.0, 0.0, HALL_TOP - 32.0, HALL_TOP - 28.0, 4.0, 1200.0)
    f.box(f"{tag}_namepanel", "darkmetal", 1135.0, 0.0, HALL_TOP - 38.0, HALL_TOP - 2.0, 6.0, 900.0)
    f.text(f"{tag}_name", plan["name"], 1146.0, 0.0, HALL_TOP - 20.0, size=26.0, rgb=(255, 214, 160))
    # Ceiling light strips under the roof slab.
    for s in (-1.0, 1.0):
        f.box(f"{tag}_ceilstrip", "glow", 0.0, s * 250.0, HALL_TOP - 44.0, HALL_TOP - 40.0, 1600.0, 24.0)
    # Roof plant: HVAC boxes with louvres, a duct run, hatch, beacon and whip antenna.
    f.box(f"{tag}_hvac1", "darkmetal", -500.0, -200.0, HALL_TOP, HALL_TOP + 95.0, 400.0, 300.0)
    f.cyl(f"{tag}_hvac1fan", "steel", -500.0, -200.0, HALL_TOP + 95.0, HALL_TOP + 103.0, 70.0)
    for i in range(3):
        f.box(f"{tag}_louvre", "steel", -297.0, -200.0, HALL_TOP + 18.0 + i * 26.0, HALL_TOP + 26.0 + i * 26.0, 6.0, 260.0)
    f.box(f"{tag}_hvac2", "darkmetal", 550.0, 250.0, HALL_TOP, HALL_TOP + 75.0, 320.0, 240.0)
    f.cyl(f"{tag}_hvac2fan", "steel", 550.0, 250.0, HALL_TOP + 75.0, HALL_TOP + 82.0, 52.0)
    f.box(f"{tag}_duct", "steel", 100.0, -60.0, HALL_TOP, HALL_TOP + 45.0, 800.0, 60.0)
    f.box(f"{tag}_hatch", "darkmetal", -950.0, 450.0, HALL_TOP, HALL_TOP + 55.0, 180.0, 180.0)
    f.box(f"{tag}_hatchhandle", "steel", -950.0, 450.0, HALL_TOP + 55.0, HALL_TOP + 62.0, 60.0, 10.0)
    f.cyl(f"{tag}_beaconmast", "darkmetal", 1030.0, 580.0, HALL_TOP, HALL_TOP + 120.0, 3.0)
    f.ell(f"{tag}_beacon", "glow", 1030.0, 580.0, HALL_TOP + 128.0, 7.0, 7.0, 7.0)
    f.cyl(f"{tag}_whip", "darkmetal", -1030.0, -580.0, HALL_TOP, HALL_TOP + 185.0, 1.5)
    f.ell(f"{tag}_whiptip", "glow", -1030.0, -580.0, HALL_TOP + 190.0, 4.0, 4.0, 4.0)
    f.light(f"{tag}_halllight_a", -300.0, 0.0, HALL_TOP - 90.0, 1600.0, 2600.0)
    f.light(f"{tag}_halllight_b", 500.0, 0.0, HALL_TOP - 90.0, 1400.0, 2400.0)


def build_lounge(f, tag, plan):
    """Rear lounge terrace: pergola bar, fire table, sofa pair, high tables, planting, festoon lights."""
    zp = PAV
    # Paving field on the rear deck (ends at the hall rear wall).
    for i in range(8):
        for j in range(12):
            f.boxc(f"{tag}_pav", "pavers", -1840.0 + (i + 0.5) * 840.0 / 8, -690.0 + (j + 0.5) * 1380.0 / 12,
                   DECK + 2.5, 840.0 / 8 - 2.0, 1380.0 / 12 - 2.0, 5.0)
    # Glass parapets round the rear deck (each corner/junction post made once, by one run).
    glass_rail_y(f, tag + "_rail_back", -690.0, 690.0, -1840.0, zp, rail_posts(-690.0, 690.0)[1:-1])
    glass_rail_x(f, tag + "_rail_m", -1840.0, 1090.0, -690.0, DECK, rail_posts(-1840.0, 1090.0))
    glass_rail_x(f, tag + "_rail_pa", -1840.0, -1080.0, 690.0, DECK, rail_posts(-1840.0, -1080.0))
    # (the +v run from -760 onward and the front segments are built with the hall side below)
    glass_rail_x(f, tag + "_rail_pb", -760.0, 1090.0, 690.0, DECK, rail_posts(-760.0, 1090.0))
    glass_rail_y(f, tag + "_rail_front", 350.0, 690.0, 1090.0, DECK, rail_posts(350.0, 690.0)[:-1])
    glass_rail_y(f, tag + "_rail_front2", -690.0, -350.0, 1090.0, DECK, rail_posts(-690.0, -350.0)[1:])
    # Pergola over the bar corner, bar counter with bottle gantry, pendants, stools.
    pergola(f, tag + "_pg", -1760.0, -1300.0, -470.0, 190.0, zp)
    f.box(f"{tag}_barbody", "granite", -1740.0, -160.0, zp, zp + 104.0, 120.0, 600.0)
    f.box(f"{tag}_bartop", "stonelight", -1740.0, -160.0, zp + 104.0, zp + 112.0, 144.0, 632.0)
    f.box(f"{tag}_barled", "bulb", -1679.0, -160.0, zp + 92.0, zp + 96.0, 3.0, 560.0)
    f.rod(f"{tag}_barfoot", "steel", -1620.0, -160.0, zp + 25.0, 520.0, 4.0, roll=90.0)
    for bv in (-380.0, -160.0, 60.0):
        f.box(f"{tag}_barbracket", "steel", -1650.0, bv, zp, zp + 25.0, 60.0, 6.0)
    for pv in (-460.0, 140.0):
        f.box(f"{tag}_gantrypost", "blackmetal", -1785.0, pv, zp + 104.0, zp + 254.0, 12.0, 12.0)
    f.box(f"{tag}_gantryhead", "blackmetal", -1785.0, -160.0, zp + 242.0, zp + 254.0, 12.0, 612.0)
    f.box(f"{tag}_mirror", "darkglass", -1802.0, -160.0, zp + 112.0, zp + 242.0, 4.0, 560.0)
    for zi, zz in enumerate((zp + 150.0, zp + 198.0)):
        f.box(f"{tag}_shelf", "steel", -1782.0, -160.0, zz, zz + 5.0, 40.0, 560.0)
        for j in range(12):
            mk = ("bulb", "glassb", "glow")[j % 3]
            f.cyl(f"{tag}_bottle", mk, -1775.0, -420.0 + j * 48.0, zz + 5.0, zz + 31.0, 4.5)
    for j in range(9):
        mk = ("glow", "bulb", "glassb")[j % 3]
        f.cyl(f"{tag}_topbottle", mk, -1780.0, -400.0 + j * 56.0, zp + 112.0, zp + 138.0, 4.5)
    for bv in (-380.0, -210.0, -40.0, 130.0):
        bar_stool(f, f"{tag}_bst{int(bv)}", -1580.0, bv, zp)
    for uv in (-320.0, -80.0, 120.0):
        f.cyl(f"{tag}_pendwire", "blackmetal", -1650.0, uv, zp + 230.0, zp + 292.0, 1.5)
        f.ell(f"{tag}_pendbulb", "bulb", -1650.0, uv, zp + 222.0, 7.0, 7.0, 8.0)
    # Lounge sign hung under the pergola's +u beam (panel top butts the beam), facing the fire seating.
    f.box(f"{tag}_signpanel", "darkmetal", -1298.0, -170.0, zp + 248.0, zp + 292.0, 8.0, 600.0)
    f.text(f"{tag}_loungesign", plan["lounge"], -1286.0, -170.0, zp + 270.0, size=20.0, rgb=(255, 214, 160))
    # Fire table with two sofas facing across it.
    fire_table(f, tag + "_fire", -1275.0, -350.0, zp)
    sofa(f, tag + "_firesofa_w", -1440.0, -350.0, zp, yaw=0.0)
    sofa(f, tag + "_firesofa_e", -1090.0, -350.0, zp, yaw=180.0)
    # Sofa pair with coffee table on the open north half.
    sofa(f, tag + "_sofa_n", -1450.0, 560.0, zp, yaw=-90.0)
    sofa(f, tag + "_sofa_s", -1450.0, 300.0, zp, yaw=90.0)
    coffee_table(f, tag + "_coffee", -1450.0, 430.0, zp)
    # High tables with stools.
    for hi, (hu, hv) in enumerate(((-1700.0, 410.0), (-1150.0, -580.0))):
        high_table(f, f"{tag}_hi{hi}", hu, hv, zp)
        for s in (-1.0, 1.0):
            bar_stool(f, f"{tag}_hist{hi}_{int(s)}", hu + s * 62.0, hv, zp)
    # Planting: palms at the back corners, shrubs mid-edge.
    palm_planter(f, tag + "_palm_n", -1750.0, 580.0, zp)
    palm_planter(f, tag + "_palm_s", -1750.0, -580.0, zp)
    planter_shrub(f, tag + "_shr_n", -1200.0, 600.0, zp, var=1)
    planter_shrub(f, tag + "_shr_s", -1450.0, -620.0, zp, var=2)
    # Festoon poles at the lounge corners and sagging wires between them.
    corners = [(-1825.0, -655.0), (-1825.0, 655.0), (-1050.0, 655.0), (-1050.0, -655.0)]
    for ci, (cu, cv) in enumerate(corners):
        f.cyl(f"{tag}_festpole{ci}", "blackmetal", cu, cv, zp, zp + 300.0, 4.5)
        f.box(f"{tag}_festcap", "bulb", cu, cv, zp + 300.0, zp + 308.0, 10.0, 10.0)
    tops = [(cu, cv, zp + 300.0) for (cu, cv) in corners]
    for k in range(4):
        string_light(f, f"{tag}_fest{k}", tops[k], tops[(k + 1) % 4])
    f.light(f"{tag}_loungelight", -1450.0, 0.0, zp + 270.0, 1500.0, 2400.0)
    f.light(f"{tag}_firelight", -1275.0, -350.0, zp + 140.0, 900.0, 1700.0, (255, 170, 90))
    bump("lounges")


def build_station(b, tag, plan):
    f = Frame(b, plan["x"], plan["y"], plan["yaw"], plan["z0"])
    build_station_deck(f, tag, plan)
    build_hall(f, tag, plan)
    build_lounge(f, tag, plan)


# ------------------------------------------------------------------ tower builder
def build_tower(b, t, sheave_z):
    """One lattice pylon: plinth and base enclosure, tapered legs with rings and X bracing, a ladder,
    sheave trains for both cables, work platform and beacon. Datum is the tower centre ground."""
    g = t["g"]
    x, y = t["x"], t["y"]
    f = Frame(b, x, y, t["yaw"], g)
    h = sheave_z - g
    top = h - 320.0
    f.box("plinth", "concrete", 0.0, 0.0, t["gmin_rel"] - 40.0, 55.0, 140.0, 140.0)
    f.box("collar", "darkmetal", 0.0, 0.0, 55.0, 90.0, 124.0, 124.0)
    f.box("trim", "steel", 0.0, 0.0, 90.0, 96.0, 132.0, 132.0)
    # Base enclosure round the leg feet, with an access door on the +v face.
    for s in (-1.0, 1.0):
        f.box("enc_v", "darkmetal", 0.0, s * 70.0, 55.0, 260.0, 144.0, 4.0)
        f.box("enc_u", "darkmetal", s * 70.0, 0.0, 55.0, 260.0, 4.0, 136.0)
    f.box("enc_cap", "steel", 0.0, 0.0, 260.0, 268.0, 152.0, 152.0)
    f.box("door", "steel", 0.0, 74.0, 48.0, 240.0, 76.0, 4.0)
    f.box("doorlintel", "darkmetal", 0.0, 74.0, 240.0, 256.0, 88.0, 6.0)
    f.box("doorhandle", "blackmetal", 28.0, 78.0, 130.0, 150.0, 6.0, 4.0)
    f.box("doorstep", "stonelight", 0.0, 94.0, -20.0, 44.0, 110.0, 48.0)

    def legpt(su, sv, tt):
        r = 60.0 + (26.0 - 60.0) * tt
        return (su * r, sv * r, 96.0 + (top - 96.0) * tt)

    for su in (-1.0, 1.0):
        for sv in (-1.0, 1.0):
            for lv in range(3):
                f.beam("leg", "steel", legpt(su, sv, lv / 3.0), legpt(su, sv, (lv + 1) / 3.0), 14.0, 14.0)
    for lv in range(1, 4):
        ring = [legpt(-1, -1, lv / 3.0), legpt(1, -1, lv / 3.0), legpt(1, 1, lv / 3.0), legpt(-1, 1, lv / 3.0)]
        for k in range(4):
            f.beam("ring", "darkmetal", ring[k], ring[(k + 1) % 4], 9.0, 9.0)
    faces = (((-1, -1), (-1, 1)), ((1, -1), (1, 1)), ((-1, -1), (1, -1)), ((-1, 1), (1, 1)))
    for lv in range(3):
        for (pa, pb) in faces:
            f.beam("brace", "darkmetal", legpt(pa[0], pa[1], lv / 3.0), legpt(pb[0], pb[1], (lv + 1) / 3.0), 6.0, 6.0)
            f.beam("brace", "darkmetal", legpt(pb[0], pb[1], lv / 3.0), legpt(pa[0], pa[1], (lv + 1) / 3.0), 6.0, 6.0)
    # Service ladder on the -v face, above the enclosure, following the taper.
    def lad_r(zz):
        tt = (zz - 96.0) / max(1.0, top - 96.0)
        return 60.0 + (26.0 - 60.0) * tt
    for su in (-1.0, 1.0):
        f.beam("ladder_rail", "steel", (su * lad_r(268.0), -(lad_r(268.0) + 8.0), 268.0),
               (su * 26.0, -34.0, top), 4.0, 4.0)
    zz = 290.0
    while zz < top - 30.0:
        rr = lad_r(zz)
        f.beam("ladder_rung", "steel", (-rr, -rr - 10.0, zz), (rr, -rr - 10.0, zz), 3.0, 3.0)
        zz += 45.0
    # Head: crossbeam, sheave plates and wheels for both cables, hoods, platform, beacon.
    f.box("head", "furnwhite", 0.0, 0.0, top, top + 40.0, 100.0, 340.0)
    f.box("headband", "darkmetal", 0.0, 0.0, top + 8.0, top + 22.0, 108.0, 348.0)
    for s in (-1.0, 1.0):
        vv = s * CABLE_SEP
        for sgn in (-1.0, 1.0):
            f.box("plate", "darkmetal", sgn * 70.0, vv, top + 40.0, h + 24.0, 16.0, 18.0)
        for wu in (-45.0, -15.0, 15.0, 45.0):
            f.rod("sheave", "steel", wu, vv, h - 34.0, 16.0, 30.0, roll=90.0)
            f.rod("sheavehub", "darkmetal", wu, vv + (11.0 if s > 0 else -11.0), h - 34.0, 6.0, 8.0, roll=90.0)
        f.box("hood", "furnwhite", 0.0, vv, h + 24.0, h + 32.0, 190.0, 84.0)
    f.box("platform", "darkmetal", 0.0, 0.0, h - 190.0, h - 178.0, 220.0, 420.0)
    for su in (-1.0, 1.0):
        for sv in (-1.0, 1.0):
            f.beam("strut", "steel", (su * 26.0, sv * 26.0, top), (su * 100.0, sv * 200.0, h - 190.0), 8.0, 8.0)
    for (pu, pv) in ((-110, -210), (110, -210), (110, 210), (-110, 210), (-110, 0), (110, 0), (0, -210), (0, 210)):
        f.box("railpost", "steel", float(pu), float(pv), h - 178.0, h - 95.0, 6.0, 6.0)
    for pz in (h - 145.0, h - 99.0):
        f.box("rail", "steel", 0.0, -210.0, pz, pz + 4.0, 220.0, 4.0)
        f.box("rail", "steel", 0.0, 210.0, pz, pz + 4.0, 220.0, 4.0)
        f.box("rail", "steel", -110.0, 0.0, pz, pz + 4.0, 4.0, 416.0)
        f.box("rail", "steel", 110.0, 0.0, pz, pz + 4.0, 4.0, 416.0)
    f.cyl("beaconmast", "darkmetal", 0.0, 0.0, top + 40.0, h + 52.0, 3.0)
    f.ell("beacon", "glow", 0.0, 0.0, h + 58.0, 7.0, 7.0, 7.0)
    f.light(f"uplight_{abs(int(x)) % 100000}_{abs(int(y)) % 100000}", 0.0, 195.0, 30.0, 600.0, 850.0)
    bump("towers")


# ------------------------------------------------------------------ cabin builder
# ------------------------------------------------------------------ ride contract (SWARM row 1193)
def ride_actor(label, x, y, z, yaw, tags, pitch=0.0):
    """One ride-contract actor (a station box or a route point) with its tags. Returns True if made."""
    try:
        a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
        a.set_actor_label(label)
        a.set_folder_path(FOLDER + "/Rides")
        a.set_editor_property("tags", [unreal.Name(t) for t in tags])
        bump("ride marks")
        return True
    except Exception as e:  # noqa: BLE001
        log(f"  note: ride actor {label} not made: {e}")
        return False


def ride_contract(fa, fb, pts):
    """The two WurkRideStation boxes and the WurkRidePoint chain along the cable (every 4 m)."""
    made = 0
    for (f, tag) in ((fa, "solana"), (fb, "vista")):
        p = f.world(0.0, 355.0)
        if ride_actor(f"{P}station_{tag}", p[0], p[1], f.oz + PLAT, f.yaw,
                      ("WurkRideStation", "type:cable", "ride:" + RIDE)):
            made += 1
    log(f"ride stations: {made} of 2 tagged WurkRideStation type:cable")
    samples = cable_samples(pts)
    cum = cable_arclength(samples)
    total = cum[-1]
    n = 0
    s = 0.0
    while s <= total + 1.0:
        x, y, z, yw = point_at(samples, cum, s)
        x2, y2, z2, _ = point_at(samples, cum, min(s + 60.0, total))
        pitch = math.degrees(math.atan2(z2 - z, math.hypot(x2 - x, y2 - y))) if s + 1.0 < total else 0.0
        ride_actor(f"{P}trk_{RIDE}_{n:04d}", x, y, z, yw,
                   ("WurkRidePoint", "i:%d" % n, "ride:" + RIDE), pitch=pitch)
        n += 1
        s += 400.0
    log(f"ride points: {n} WurkRidePoint actors along {total:.0f} cm of cable, every 4 m")


def build_cabin(n, x, y, z, yaw):
    """One glass cabin: its own actor, origin at the cable grip, tagged for the PC's loop animation."""
    parts = {}

    def add(key, mesh, mk, t):
        if t is not None:
            parts.setdefault(key, (mesh, mk, []))[2].append(t)

    def box(key, mk, x0, x1, y0, y1, z0, z1, yw=0.0):
        xa, xb = sorted((x0, x1))
        ya, yb = sorted((y0, y1))
        za, zb = sorted((z0, z1))
        add(key, CUBE, mk, xform((xa + xb) / 2.0, (ya + yb) / 2.0, (za + zb) / 2.0, yw, 0.0, 0.0,
                                 (xb - xa) / 100.0, (yb - ya) / 100.0, (zb - za) / 100.0))

    def cylz(key, mk, cx, cy, z0, z1, rx, ry):
        add(key, CYL, mk, xform(cx, cy, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, rx / 50.0, ry / 50.0, (z1 - z0) / 100.0))

    # Grip on the cable, twin hanger plates straddling the portal axle, crossbar to the roof cap.
    box("grip", "darkmetal", -45.0, 45.0, -20.0, 20.0, -18.0, 10.0)
    box("griptop", "steel", -52.0, 52.0, -8.0, 8.0, 10.0, 18.0)
    for sx in (-1.0, 1.0):
        box("hanger", "darkmetal", sx * 26.0, sx * 34.0, -6.0, 6.0, -110.0, -16.0)
    box("crossbar", "darkmetal", -70.0, 70.0, -5.0, 5.0, -118.0, -108.0)
    cylz("roof", "furnwhite", 0.0, 0.0, -126.0, -114.0, 150.0, 108.0)
    add("roof", SPHERE, "furnwhite", xform(0.0, 0.0, -112.0, 0.0, 0.0, 0.0, 3.0, 2.16, 0.34))
    cylz("roofrim", "darkmetal", 0.0, 0.0, -132.0, -122.0, 154.0, 112.0)
    add("beacon", SPHERE, "glow", xform(0.0, 0.0, -94.0, 0.0, 0.0, 0.0, 0.12, 0.12, 0.12))
    # Glass drum, elliptical, with mullion posts and two horizontal bands.
    cylz("glassdrum", "glassb", 0.0, 0.0, -330.0, -126.0, 128.0, 92.0)
    for k in range(8):
        a = math.radians(k * 45.0)
        px, py = 128.0 * math.cos(a), 92.0 * math.sin(a)
        add("mullion", CUBE, "darkmetal", xform(px, py, -228.0, math.degrees(a), 0.0, 0.0, 0.05, 0.10, 2.04))
    for k in range(24):
        a0, a1 = math.radians(k * 15.0), math.radians((k + 1) * 15.0)
        for zz in (-320.0, -232.0):
            p = (130.5 * math.cos(a0), 94.0 * math.sin(a0), zz)
            q = (130.5 * math.cos(a1), 94.0 * math.sin(a1), zz)
            add("band", CUBE, "darkmetal", beam_t(p, q, 5.0, 7.0))
    # Doors both sides: glass plug in a dark frame, LED strip, threshold on the interior floor.
    for s in (-1.0, 1.0):
        box("door", "glass", -48.0, 48.0, s * 89.0 - 2.5, s * 89.0 + 2.5, -318.0, -160.0)
        box("doorframe", "darkmetal", -54.0, 54.0, s * 89.0 - 4.5, s * 89.0 + 4.5, -326.0, -318.0)
        box("doorframe", "darkmetal", -54.0, 54.0, s * 89.0 - 4.5, s * 89.0 + 4.5, -168.0, -160.0)
        box("doorframe", "darkmetal", -56.0, -48.0, s * 89.0 - 4.5, s * 89.0 + 4.5, -326.0, -160.0)
        box("doorframe", "darkmetal", 48.0, 56.0, s * 89.0 - 4.5, s * 89.0 + 4.5, -326.0, -160.0)
        box("doorled", "glow", -2.0, 2.0, s * 94.5 - 1.0, s * 94.5 + 1.0, -300.0, -210.0)
        box("thresh", "darkmetal", -52.0, 52.0, s * 85.0 - 7.0, s * 85.0 + 7.0, -326.0, -323.0)
    # Floor ring, skirt with a night stripe, interior floor.
    cylz("floorring", "darkmetal", 0.0, 0.0, -344.0, -330.0, 138.0, 99.0)
    cylz("skirt", "furnwhite", 0.0, 0.0, -358.0, -344.0, 132.0, 95.0)
    cylz("stripe", "gloww", 0.0, 0.0, -352.0, -349.0, 133.0, 96.0)
    cylz("floor", "stonelight", 0.0, 0.0, -330.0, -326.0, 124.0, 88.0)
    # Ceiling panel and warm glow disc hung from the roof cap centre.
    cylz("ceiling", "furnwhite", 0.0, 0.0, -152.0, -146.0, 120.0, 86.0)
    cylz("ceillight", "bulb", 0.0, 0.0, -156.0, -152.0, 64.0, 46.0)
    cylz("ceilpost", "darkmetal", 0.0, 0.0, -152.0, -114.0, 8.0, 8.0)
    # Benches at both ends (inside the ellipse), overhead handrail with two hangers.
    for s in (-1.0, 1.0):
        box("benchbase", "darkmetal", s * 58.0, s * 104.0, -48.0, 48.0, -326.0, -304.0)
        box("benchseat", "cream", s * 56.0, s * 106.0, -48.0, 48.0, -304.0, -288.0)
        box("benchback", "cream", s * 102.0, s * 110.0, -44.0, 44.0, -304.0, -232.0)
    add("handrail", CYL, "steel", xform(0.0, 0.0, -190.0, 0.0, 90.0, 0.0, 0.06, 0.06, 1.7))
    for sx in (-60.0, 60.0):
        add("hangrail", CYL, "steel", xform(sx, 0.0, -171.0, 0.0, 0.0, 0.0, 0.05, 0.05, 0.38))

    try:
        a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        a.set_actor_label(f"{P}cabin_{n}")      # first: a failure below still leaves a pstmx_ actor
        a.set_folder_path(FOLDER + "/Cabins")
        a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
        for key, (mesh, mk, ts) in parts.items():
            shadow = key not in ("glassdrum", "door", "doorled", "stripe", "ceillight", "beacon")
            add_ism_component(a, mesh, M[mk], ts, shadow)
        try:
            a.set_editor_property("tags", [unreal.Name(t) for t in
                                           ("WurkCableCabin", "WurkSkyTramCabin", "WurkRideCar",
                                            "ride:" + RIDE, "car:%d" % n, "seat:%d" % SEAT)])
        except Exception as e:  # noqa: BLE001
            log(f"  note: cabin tags not set on {P}cabin_{n}: {e}")
        bump("cabins")
        return True
    except Exception as e:  # noqa: BLE001
        log(f"cabin {n} not made: {e}")
        return False


def cabin_ground_ok(clear, x, y, z, yaw):
    """True when the traced ground under the cabin (centre and four skirt corners) is at least
    500 cm below the cable, so the skirt (358 cm under the grip) cannot clip the slope."""
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for (lx, ly) in ((0.0, 0.0), (120.0, 90.0), (120.0, -90.0), (-120.0, 90.0), (-120.0, -90.0)):
        gx = x + ca * lx - sa * ly
        gy = y + sa * lx + ca * ly
        g = clear.ground(gx, gy)
        if g is None or z - g < 500.0:
            return False
    return True


def cabin_box_ok(clear, x, y, z, yaw, what=""):
    ca, sa = abs(math.cos(math.radians(yaw))), abs(math.sin(math.radians(yaw)))
    hx = ca * CABIN_HALF_X + sa * CABIN_HALF_Y
    hy = sa * CABIN_HALF_X + ca * CABIN_HALF_Y
    return clear.is_clear(x - hx, x + hx, y - hy, y + hy, z - 370.0, z + 25.0, 50.0, what=what)


# ------------------------------------------------------------------ run
def run():
    load_materials()
    removed = 0
    for a in list(ea.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
                removed += 1
        except Exception:  # noqa: BLE001
            continue
    log(f"removed {removed} old {P}* actors")
    # The whole reach lies inside city_clear's bay-water rectangle, so allow_water=True
    # (the channel_mansions precedent). Dry-ground sampling in the searches is the water guard.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    plan_se = find_station(clear, -1.0, None)
    if plan_se is None:
        log("WARNING: no south-east station site passed; nothing built")
        return
    plan_nw = find_station(clear, 1.0, (plan_se["x"], plan_se["y"]))
    if plan_nw is None:
        log("WARNING: no north-west station site passed; nothing built (a one-sided tram is not a tram)")
        return
    plan_se["name"], plan_se["lounge"] = NAMES[-1.0]
    plan_nw["name"], plan_nw["lounge"] = NAMES[1.0]
    fa = Frame(None, plan_se["x"], plan_se["y"], plan_se["yaw"], plan_se["z0"])
    fb = Frame(None, plan_nw["x"], plan_nw["y"], plan_nw["yaw"], plan_nw["z0"])
    a_xy = (plan_se["x"], plan_se["y"])
    b_xy = (plan_nw["x"], plan_nw["y"])
    log(f"stations: {plan_se['name']} ({plan_se['label']}) and {plan_nw['name']} ({plan_nw['label']}); "
        f"gap {math.hypot(b_xy[0] - a_xy[0], b_xy[1] - a_xy[1]):.0f} cm")

    # Towers near each shore (skipped towers just lengthen the span).
    towers = []
    for fracs in ((0.20, 0.27), (0.80, 0.73)):
        for frac in fracs:
            t = find_tower(clear, a_xy, b_xy, frac, towers)
            if t is not None:
                towers.append(t)
                log(f"tower at {frac:.0%}: ({t['x']:.0f}, {t['y']:.0f}) ground {t['g']:.0f}, "
                    f"angular offset {ang_off(t['x'], t['y']):.1f} deg")
                break
    towers.sort(key=lambda t: t["frac"])
    bump("towers_found", len(towers))

    # Cable route: bullwheel -> portal -> towers -> portal -> bullwheel, heights solved.
    pts = [[a_xy[0], a_xy[1], plan_se["z0"] + CABLE_Z]]
    pa = fa.world(1000.0, 0.0)
    pts.append([pa[0], pa[1], plan_se["z0"] + CABLE_Z])
    for t in towers:
        pts.append([t["x"], t["y"], t["g"] + TOWER_H])
    pb = fb.world(1000.0, 0.0)
    pts.append([pb[0], pb[1], plan_nw["z0"] + CABLE_Z])
    pts.append([b_xy[0], b_xy[1], plan_nw["z0"] + CABLE_Z])
    caps = [pts[0][2], pts[1][2]] + [t["g"] + TOWER_MAX for t in towers] + [pts[-2][2], pts[-1][2]]
    solve_heights(pts, caps, clear)
    lift_spans(pts, caps, clear)
    for i, t in enumerate(towers):
        t["sheave_z"] = pts[i + 2][2]
        log(f"tower {i + 1} sheave height {t['sheave_z']:.0f} ({t['sheave_z'] - t['g']:.0f} cm over its ground)")

    # Build and claim the towers.
    if towers:
        tw_b = Batch("tw")
        for t in towers:
            build_tower(tw_b, t, t["sheave_z"])
            # Claim stops 60 cm under the sheave line so the cable chunks over the sheaves
            # (checked next, bottom at sheave - 45) are not rejected by the tower's own claim.
            clear.claim(t["x"] - TOWER_HALF, t["x"] + TOWER_HALF, t["y"] - TOWER_HALF, t["y"] + TOWER_HALF,
                        t["g"] - 80.0, t["sheave_z"] - 60.0)
        tw_b.flush()

    # Cables and line cabins, one cable at a time.
    cable_b = Batch("cb")
    cabin_n = 0
    centre_total = None
    for side in (-1.0, 1.0):
        cpts = []
        for i, p in enumerate(pts):
            lf = left(dir_at(pts, i))
            cpts.append([p[0] + lf[0] * side * CABLE_SEP, p[1] + lf[1] * side * CABLE_SEP, p[2]])
        samples = cable_samples(cpts)
        cum = cable_arclength(samples)
        total = cum[-1]
        if centre_total is None:
            centre_total = cable_arclength(cable_samples(pts))[-1]
        seg_ok = seg_skip = 0
        for i in range(len(samples) - 1):
            p, q = samples[i], samples[i + 1]
            if not clear.is_clear(min(p[0], q[0]) - 45.0, max(p[0], q[0]) + 45.0,
                                  min(p[1], q[1]) - 45.0, max(p[1], q[1]) + 45.0,
                                  min(p[2], q[2]) - 45.0, max(p[2], q[2]) + 45.0, what=""):
                seg_skip += 1
                continue
            cable_b.rod("strand", "blackmetal", p, q, 4.0)
            seg_ok += 1
        bump("cable_segments", seg_ok)
        log(f"cable {'left' if side > 0 else 'right'}: length {total:.0f} cm, {seg_ok} segments laid"
            + (f", {seg_skip} skipped (blocked)" if seg_skip else ""))
        tw_arcs = []
        for t in towers:
            best = min(range(len(samples)), key=lambda k: (samples[k][0] - t["x"]) ** 2 + (samples[k][1] - t["y"]) ** 2)
            tw_arcs.append(cum[best])
        made = 0
        for k in range(CAB_PER_CABLE):
            s0 = total * (k + 0.5) / CAB_PER_CABLE
            for ds in (0.0, 600.0, -600.0, 1200.0, -1200.0, 1800.0, -1800.0):
                s = s0 + ds
                if s < 3500.0 or s > total - 3500.0:
                    continue
                if any(abs(s - ta) < 2600.0 for ta in tw_arcs):
                    continue
                x, y, z, yw = point_at(samples, cum, s)
                if not cabin_ground_ok(clear, x, y, z, yw):
                    continue
                if not cabin_box_ok(clear, x, y, z, yw):
                    continue
                cabin_n += 1
                if build_cabin(cabin_n, x, y, z, yw):
                    made += 1
                    CABIN_LOG.append(f"{P}cabin_{cabin_n} cable {'left' if side > 0 else 'right'} "
                                     f"arc {s:.0f}/{total:.0f} cm at ({x:.0f}, {y:.0f}, {z:.0f}) yaw {yw:.1f}")
                break
        log(f"cable {'left' if side > 0 else 'right'}: {made} line cabins")

    # One cabin standing at each station platform, floor flush with the platform top.
    for plan, fr, tag in ((plan_se, fa, plan_se["name"]), (plan_nw, fb, plan_nw["name"])):
        px, py = fr.world(430.0, CABLE_SEP)
        z = plan["z0"] + CABLE_Z
        if not cabin_box_ok(clear, px, py, z, fr.yaw, what=f"station cabin {tag}"):
            log(f"station cabin {tag}: blocked, not made")
            continue
        cabin_n += 1
        if build_cabin(cabin_n, px, py, z, fr.yaw):
            CABIN_LOG.append(f"{P}cabin_{cabin_n} station {tag} at ({px:.0f}, {py:.0f}, {z:.0f}) "
                             f"(floor flush with platform top {plan['z0'] + PLAT:.0f})")
        else:
            cabin_n -= 1
            log(f"station cabin {tag} not made")

    cable_b.flush()

    # Stations last (their footprints are claimed only now, so cabin checks above
    # are against the level as found, not against the station boxes).
    for plan, ns in ((plan_se, "sa"), (plan_nw, "sb")):
        sb = Batch(ns)
        try:
            build_station(sb, ns + "_", plan)
            clear.claim(*plan["aabb"])
            sb.flush()
            bump("stations")
            log(f"station {plan['name']}: built (lounge {plan['lounge']})")
        except Exception as e:  # noqa: BLE001
            log(f"station {plan['name']} FAILED: {e} {traceback.format_exc()[-900:]}")

    # Ride contract: a station box at each end and the route points along the cable.
    ride_contract(fa, fb, pts)

    log(f"loop: centreline {centre_total:.0f} cm one way; cabins on the loop are spaced along each "
        f"cable plus one at each platform (see cabin list); tags WurkCableCabin, WurkSkyTramCabin, "
        f"WurkRideCar, ride:{RIDE}, car:<n>, seat:<cm>")
    for line in CABIN_LOG:
        log("cabin: " + line)
    log("hides: none (the section lists no hide-not-delete)")
    log("counts: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log(f"clearance skipped pieces this run: {clear.skipped}")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e} {traceback.format_exc()[-1500:]}")
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write(chr(10).join(LOG))
except Exception:  # noqa: BLE001
    pass
print("PAR_SKY_TRAMS DONE")
