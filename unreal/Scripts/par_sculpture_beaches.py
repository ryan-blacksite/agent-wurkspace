"""par_sculpture_beaches: sculpture beaches (SWARM.md job 872 of the office swarm).

SWARM.md job table, row 872, word for word:
"| 872 | `par_sculpture_beaches` | Sculpture beaches: large abstract metal sculptures along a beach
walk with shade sails and benches | `psbcx_` | `City/Paradise/SculptureBeaches` |  | open |"

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"
Ryan (Dec 13, beaches, word for word): "Get some nice beaches with all kinds of nice beach side
pools with bars in the pools and seating area's and gazebos and cabanas and that nice shit on
the beaches."

Governing text (SWARM.md "Passes on 790-834 and paradise layer 9 (838-880, Dec 13)": jobs 861-880
are add-only hangouts with the rules of 739-758, and RULES.md city build-out rules, which bind
this job):
- Additions only, never replace, move, hide or delete anything already built. The ONLY actors
  destroyed are this script's own `psbcx_` prefix, at the start of the run. Removes: nothing.
  Nothing is hidden by this job.
- Every spot checked first with `city_clear.Clearance(own_prefix="psbcx_")`; skip and log
  anything not clear. Stand everything on traced ground / `clear.ground(x, y)`, never on a
  guessed height.
- Stay in the job's places (along a beach walk, on wider beaches), off asphalt, clear of the
  River Walk keep-out and of Ryan's tower, clear of every earlier job's pieces, and (anything
  near the bay) clear of every boat lane. The look: whites, light and mid greys, glass, brushed
  and dark metal, blacks; no browns on furniture or metalwork, no wood, real proportions,
  invented names only, no people, no real brands. Sand is the beach surface itself (jobs
  271/318-323 precedent).
- Pitch convention (the corrected merged-script convention, fix job 152): positive pitch raises
  local +x and tips local +z toward -x; positive roll drops local +y toward -z.

What it builds (label prefix psbcx_, folder City/Paradise/SculptureBeaches; existing materials
and meshes and engine shapes only, no new assets, nothing hidden):
- Up to four sculpture beach walks (two on the north pad's natural shore, one on a Lagoon
  Resort block, one on the far coast), each a level stone plinth (36 m across-shore x 56 m
  along-shore, top following the traced ground, buried 100 cm under the lowest point) carrying:
  a 5.2 m wide paved beach walk down its centre with sand strips either side; five large
  abstract METAL sculptures (5-8 m tall) on stone pads and plinths, three on the seaward sand
  and two on the landward sand, alternating down the walk -- a twisting stack of painted-steel
  slabs, a standing steel ring on a stem, a steel arch, a black orb with a steel equator on a
  drum, three fanned glass sails in a steel rail, stacked black/steel cubes split by dark slabs,
  a wave of steel fins, and three tall steel discs on rods (kinds rotate between walks; the
  centre seaward piece is the hero, scaled up) -- each on a stone cap slab, with pad uplights and
  a small title plaque facing the walk;
  a stone-and-steel bench on the walk edge facing every sculpture; tensioned hypar shade sails
  (cream / teal canvas panels on four steel posts with base plates, caps, shackles and edge
  cables) over three of the benches; a lit entrance sign with the walk's invented name at the
  landward end; bollard path lights (emissive lenses, few real
  shadowless lights); litter bins; palm ring planters at the four corners; and stone steps
  down from the plinth at both walk ends (and toward the water on the bay systems) where the
  plinth stands proud. Repeated parts are instanced (one ISM actor per part). No people, no
  real brands, no browns.

Where (found at run time, nothing guessed in advance; par_beach_volleyball.py's search, reused
under this job's prefix with this job's footprint):
  1. the north pad's natural shore (jobs 226/319 ground: candidate centres x -4250..8450,
     y 42500..51000, yaw 90 so local +lx faces the water to the north), water probed within
     120 m seaward (+lx), ground level to 260 cm over the footprint, centres 90 m+ apart;
  2. the Lagoon Resort blocks (district_plan.theme_blocks("resort"), one walk per block at the
     block centre -- the 56 m walk fits a 90 m block inside the 15 m edge keep with about
     1.5 m to spare), yaw facing the resort centre, resort water probed within 90 m;
  3. the far coast (the polar terrain ring, angles -44..184 degrees outside the north-east
     sea-channel sector, radii 42-59 km, yaw = angle + 180 so +lx faces the tower/water),
     water probed within 120 m seaward.
A candidate is accepted only when every traced point under the plinth is a trusted dry surface
(never water, a road, a roof or furniture), level to its system's tolerance, clear of the
River Walk keep-out at its centre and corners, and `Clearance.is_clear` over the whole plinth
box (margin 120 cm, up to the tallest sculpture). Clearance is created with allow_water=True
only because the north/far shores sit inside city_clear's coarse bay-water plan rectangles;
the dry traces, level checks and water probes are what keep every piece on dry land
(beach_north_pad.py / beach_far_coast.py / par_beach_volleyball.py precedent). A walk builds
into its own Batch and is merged only if its spot still checks out at build time, so a failed
walk leaves nothing half-built; a system that finds nothing is logged and skipped.

Run in the live editor (PC session only, after the beach jobs 271/318-323 and the districts):
    py "Scripts/par_sculpture_beaches.py"
Log: par_sculpture_beaches.txt next to this script. Safe to re-run: it loads every reused asset
first (so a missing asset stops the run before anything is destroyed), then destroys every
psbcx_ actor and rebuilds the same walks on the same found spots.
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

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "psbcx_"
FOLDER = "City/Paradise/SculptureBeaches"

SF = "/Game/City/Storefronts/MI/"
SF2 = "/Game/City/Storefronts/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"
EXT = "/Game/Materials/Exterior/"
# Existing materials only, first choice first. All paths verified under unreal/Content/ on this
# branch. A key with nothing loadable stops the run before anything is destroyed (RULES.md 8).
MATS = {
    "sand": ["/Game/Bay/M_Bay_Sand", SF + "MI_SF_Sand"],
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_dark": [PL + "M_PLZ_StoneDark"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [PL + "M_PLZ_DarkMetal", SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PL + "M_PLZ_Steel"],
    "brass": [SF2 + "M_SF_BrassGold", SF + "MI_SF_BrassGold"],
    "paint_white": ["/Game/City/Traffic/M_Traf_Paint_white", PL + "M_PLZ_White"],
    "glass": ["/Game/Bay/MI_Bay_GlassTeal", SF2 + "M_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "warm_glow": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "lens": [LX + "M_Lifex_UplightLens", SG + "M_SGN_GlowWarm"],
    "warmstrip": [EXT + "M_Ext_WarmStrip", SG + "M_SGN_GlowWarm"],
    "canvas_cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "canvas_teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_UmbCream"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "soil": [PL + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",        # ~9.5 m at scale 1, pivot at the base
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",      # ~1 m at scale 1, pivot at the soil
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

WALK_NAMES = ["TIDEWALK SCULPTURE BEACH", "CORAL LINE GALLERY", "THE STEEL SHORE",
              "HALCYON REEF WALK"]
SCULPT_TITLES = [
    ("Harbour Kite", "A. Hobryn"), ("Low Tide Fan", "S. Prill"), ("Iron Bloom", "E. Undrell"),
    ("Glass Tide", "T. Callish"), ("Nine Turns", "R. Vexley"), ("Quiet Engine", "J. Fennick"),
    ("Paper Sea", "C. Brax"), ("Tide Bell", "M. Sollow"), ("Stone Accord", "L. Marren"),
    ("Counterweight", "D. Ilves"), ("North Figure", "P. Amara"), ("Field Harmonic", "N. Quill"),
    ("Low Veil", "H. Sorren"), ("Third Shore", "I. Vane"), ("Salt Column", "M. Corvath"),
    ("Hollow Choir", "R. Petrell"),
]

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

RIM = 150.0            # a plinth runs this far past the footprint on every side (cm)
SAND_OVER = 16.0       # sand/walk top sits this far over the highest traced ground (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
GRID = 250.0           # ground-scan grid pitch under a footprint (cm)
MARGIN = 120.0         # clearance margin round a plinth (cm)
BAY_WATER_Z = -3750.0  # bay water surface (tower_city_bay.py / RULES.md)
MIN_DRY_Z = BAY_WATER_Z + 8.0
SITE_H = 1100.0        # build height claimed over a walk (tallest sculpture top)
MAX_LIGHTS = 8

# Footprint in the local frame (origin at the footprint centre, lx across-shore toward the
# water, ly along the walk): plinth and rim, sand strips and the paved walk inside it.
FP_LX = 3600.0         # across-shore extent (lx)
FP_LY = 5600.0         # along-walk extent (ly)
WALK_HALF = 260.0      # paved walk half width (lx -260..260)
SAND_OUT = 1600.0      # sand strips run lx 260..1600 and -1600..-260
MAX_RANGE_NORTH = 260.0
MAX_RANGE_RESORT = 200.0
MAX_RANGE_FAR = 320.0

NORTH_X = (-4250.0, 8450.0)          # candidate centre range on the north shore (yaw 90)
NORTH_Y = (42500.0, 51000.0)
CHANNEL_HEADING = 40.0               # city_ocean.py sea channel, degrees
CHANNEL_EXCLUDE = 24.0               # half width 12 + falloff 10, plus margin (beach_far_coast)
FAR_RADII = (42000.0, 44000.0, 46000.0, 48000.0, 50500.0, 53000.0, 56000.0, 59000.0, 62000.0)
MIN_SPACING = 9000.0                 # centres at least this far apart (plinth is 59 x 39 m)


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials and meshes only. A key with nothing loadable stops the run before
    anything is destroyed (RULES.md checklist item 8)."""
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
    for key, path in MESHES.items():
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError(f"required mesh missing: {key} {path}")
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing materials and {len(MESHES)} existing meshes loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a psbcx_ actor to clean up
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
    for _m in comp.get_materials():
        if _m is not None:
            try:
                base = _m.get_base_material()
            except Exception:  # noqa: BLE001
                continue
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "lens", "glass", "bulb", "wire", "sand", "paint")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A walk builds into its own Batch, merged only
    when the whole walk succeeds.

    NOTE: box/cyl/ell/cone take centre positions and full sizes (engine-centred 100 cm shapes),
    while Frame.box takes bottom/top heights above the frame. They must not be mixed up.
    """

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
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

    def cone(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def mesh(self, label, key, mk, x, y, z, yaw, scale):
        self._put(label, MESHES[key], mk, xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

    def bar(self, label, mk, p0, p1, w, h=None):
        """A straight square-section bar from world point p0 to p1 (positive pitch raises local +x,
        the fix-job-152 convention, so pitch = +atan2(dz, horizontal run))."""
        h = w if h is None else h
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or min(w, h) < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self._put(label, CUBE, mk, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2,
                                         yaw, pitch, 0.0, ln / 100.0, w / 100.0, h / 100.0))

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
            ism_actor(f"{label}_{mk or 'mesh'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, -90 faces -y)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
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
    mat = unreal.load_asset(TEXT_MAT)
    if mat is not None:
        try:
            c.set_editor_property("text_material", mat)
        except Exception:  # noqa: BLE001
            pass
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (+x at yaw 0; toward the water for a walk), ly left (+y at
    yaw 0; along the walk), z up from oz (the sand/walk top).
    box()/cyl()/cone() take bottom/top heights above the frame; boxc()/ell()/rod() take a centre height."""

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

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays its axis along local x, roll 90 along local y.
        Negative pitch leans its +z axis toward its yaw direction."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def bar(self, label, mk, p0, p1, thick):
        """A straight square beam between two frame-local points (lx, ly, z)."""
        x0, y0 = self.world(p0[0], p0[1])
        x1, y1 = self.world(p1[0], p1[1])
        self.b.bar(label, mk, (x0, y0, self.oz + p0[2]), (x1, y1, self.oz + p1[2]), thick)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, mk, lx, ly, z, yaw, scale):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, mk, x, y, self.oz + z, self.yaw + yaw, scale)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


# ------------------------------------------------------------------ ground, plinth, sand, walk
def platform(b, f, mn):
    """The walk's stone plinth under the whole footprint (top 12 cm under the frame's oz, the
    sand/walk top = highest traced ground + SAND_OVER), sand strips either side of the paved
    walk butted edge to edge at the same top, and pale coping on the plinth rim.
    The frame must already stand at the sand-top z."""
    plinth_top = f.oz - 12.0
    pw, pd = FP_LX + 2 * RIM, FP_LY + 2 * RIM
    b.box("plinth", "stone", f.ox, f.oy, (mn - PLINTH_BELOW + plinth_top) / 2.0,
          pw, pd, plinth_top - (mn - PLINTH_BELOW), f.yaw)
    # sand strips: 6 slabs a side along ly (850 long, 20 cm joints), lx 260..1600 both sides,
    # butt-jointed to the walk at lx +-260 (same top, no overlap in plan, so no flicker)
    for s in (1.0, -1.0):
        for k in range(6):
            f.box("sand_bed", "sand", s * (WALK_HALF + (SAND_OUT - WALK_HALF) / 2.0), -2175.0 + 870.0 * k,
                  -12.0, 0.0, SAND_OUT - WALK_HALF, 850.0)
    # paved walk: 11 slabs along ly (440 long, 8 cm joints showing the plinth top in the joints)
    for k in range(11):
        f.box("walk_slab", "pavers", 0.0, -2240.0 + 448.0 * k, -12.0, 0.0, 2 * WALK_HALF, 440.0)
    # pale coping on the plinth top edge, 4 cm proud of the sand/walk tops
    lx0, lx1 = -FP_LX / 2.0 - RIM, FP_LX / 2.0 + RIM
    ly0, ly1 = -FP_LY / 2.0 - RIM, FP_LY / 2.0 + RIM
    f.box("coping", "stone_white", 0.0, ly0 + 15.0, -12.0, 4.0, lx1 - lx0, 30.0)
    f.box("coping", "stone_white", 0.0, ly1 - 15.0, -12.0, 4.0, lx1 - lx0, 30.0)
    f.box("coping", "stone_white", lx0 + 15.0, 0.0, -12.0, 4.0, 30.0, ly1 - ly0 - 60.0)
    f.box("coping", "stone_white", lx1 - 15.0, 0.0, -12.0, 4.0, 30.0, ly1 - ly0 - 60.0)
    bump("plinth decks")
    bump("sand beds")
    bump("walk slabs")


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
    cxw, cyw = f.world(edge_lx + out_lx * (run / 2.0 + 4.0), edge_ly + out_ly * (run / 2.0 + 4.0))
    fw, fd = (run + 8.0, width + 80.0) if abs(out_lx) > 0.5 else (width + 80.0, run + 8.0)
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
            f.box("step_tread", "stone", clx, cly, bot, top, 34.0, width)
        else:
            f.box("step_tread", "stone", clx, cly, bot, top, width, 34.0)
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


# ------------------------------------------------------------------ small parts
def bollard(f, lx, ly, z0):
    """A slim black path bollard: foot plate, pole, steel band, warm glowing head and cap."""
    f.box("boll_base", "black", lx, ly, z0, z0 + 3.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "steel", lx, ly, z0 + 58.0, z0 + 64.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 64.0, z0 + 82.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 82.0, z0 + 88.0, 7.0)
    bump("bollard lights")


def bench(f, lx, ly, face_yaw):
    """A beach bench facing `face_yaw` (0 = +lx toward the water, 180 = -lx): three pale stone
    seat slats with gaps, two back slats on steel posts, panel end frames and a warm strip
    recessed under the seat front. Legs bury 2 cm into the sand top (local z 0)."""
    bf = f.sub(lx, ly, face_yaw, 0.0)
    for sy in (-80.0, 80.0):                      # panel end frames (foot, front leg, seat bearer)
        bf.box("bench_frame", "dark_metal", 0.0, sy, -2.0, 42.0, 48.0, 6.0)
        bf.box("bench_frame", "dark_metal", 0.0, sy, 42.0, 46.0, 52.0, 6.0)
        bf.box("bench_post", "dark_metal", -24.0, sy, 42.0, 86.0, 6.0, 6.0)
    for lx_ in (-18.0, 0.0, 18.0):
        bf.box("bench_seat", "stone_white", lx_, 0.0, 42.0, 47.0, 14.0, 180.0)
    bf.box("bench_strip", "warmstrip", 26.0, 0.0, 30.0, 36.0, 4.0, 160.0)
    for z0b, z1b in ((58.0, 68.0), (74.0, 84.0)):
        bf.box("bench_back", "stone_white", -27.0, 0.0, z0b, z1b, 5.0, 180.0)
    bump("benches")


def litter_bin(f, lx, ly, z0):
    """A round black litter bin with a steel rim and a dome lid."""
    f.cyl("bin_body", "black", lx, ly, z0 - 2.0, z0 + 68.0, 28.0)
    f.cyl("bin_rim", "dark_metal", lx, ly, z0 + 64.0, z0 + 72.0, 30.0)
    f.ell("bin_lid", "dark_metal", lx, ly, z0 + 78.0, 30.0, 30.0, 12.0)
    bump("litter bins")


def palm_at(f, rng, lx, ly, z0):
    """A real palm mesh (scaled to about 7 m) in a round stone planter ring with soil at its foot."""
    f.cyl("palm_ring", "stone", lx, ly, z0, z0 + 16.0, 78.0)
    f.cyl("palm_soil", "soil", lx, ly, z0 + 12.0, z0 + 18.0, 66.0)
    f.mesh("palm", "palm", None, lx, ly, z0 + 16.0, rng.uniform(0.0, 360.0), 0.74)
    bump("palms")


def shrub_planter(f, rng, lx, ly, z0, yaw=0.0):
    """A low stone planter (220 x 110, four walls round visible soil) with two shrub meshes."""
    pf = f.sub(lx, ly, yaw, z0)
    for s in (-1.0, 1.0):
        pf.box("planter_wall", "stone", 0.0, s * 49.0, 0.0, 42.0, 220.0, 12.0)
        pf.box("planter_wall", "stone", s * 104.0, 0.0, 0.0, 42.0, 12.0, 86.0)
    pf.box("planter_soil", "soil", 0.0, 0.0, 36.0, 42.0, 196.0, 86.0)
    for dx in (-52.0, 52.0):
        pf.mesh("planter_shrub", "shrub", None, dx, 0.0, 40.0, rng.uniform(0.0, 360.0),
                rng.uniform(1.0, 1.25))
    bump("shrub planters")


def shade_sail(f, lx0, lx1, ly0, ly1, heights, mk):
    """A tensioned hypar shade sail between four posts over a bench: fabric as a grid of thin
    panels following the bilinear surface (pitch = +atan(dz/dx) raises the +x edge, roll =
    -atan(dz/dy) raises the +y edge -- the fix-job-152 convention), steel posts with base
    plates and caps, shackles and edge cables. heights are (x0y0, x1y0, x1y1, x0y1) corner tops;
    posts stand on the local z 0 surface (sand or walk top)."""
    z00, z10, z11, z01 = heights

    def zz(u, v):
        return (z00 * (1 - u) * (1 - v) + z10 * u * (1 - v) + z11 * u * v + z01 * (1 - u) * v)

    for lx, ly, z in ((lx0, ly0, z00), (lx1, ly0, z10), (lx1, ly1, z11), (lx0, ly1, z01)):
        f.box("sail_base", "dark_metal", lx, ly, -2.0, 4.0, 34.0, 34.0)
        f.cyl("sail_post", "steel", lx, ly, 2.0, z + 18.0, 6.5)
        f.cyl("sail_cap", "dark_metal", lx, ly, z + 12.0, z + 20.0, 8.0)
        f.box("sail_shackle", "steel", lx, ly, z - 4.0, z + 6.0, 6.0, 6.0)
        bump("sail posts")
    nx, ny = 4, 5
    dx, dy = (lx1 - lx0) / nx, (ly1 - ly0) / ny
    for i in range(nx):
        for j in range(ny):
            u0, u1 = i / nx, (i + 1) / nx
            v0, v1 = j / ny, (j + 1) / ny
            za, zb = zz(u0, v0), zz(u1, v0)
            zc_, zd = zz(u1, v1), zz(u0, v1)
            cx = lx0 + dx * (i + 0.5)
            cy = ly0 + dy * (j + 0.5)
            cz = (za + zb + zc_ + zd) / 4.0
            dzdx = ((zb + zc_) - (za + zd)) / 2.0 / dx
            dzdy = ((zd + zc_) - (za + zb)) / 2.0 / dy
            pitch = math.degrees(math.atan(dzdx))
            roll = -math.degrees(math.atan(dzdy))
            f.boxc("sail_panel", mk, cx, cy, cz, math.hypot(dx, dzdx * dx) * 1.03,
                   math.hypot(dy, dzdy * dy) * 1.03, 0.8, pitch=pitch, roll=roll)
            bump("sail panels")
    for p0, p1 in (((lx0, ly0, z00), (lx1, ly0, z10)), ((lx1, ly0, z10), (lx1, ly1, z11)),
                   ((lx1, ly1, z11), (lx0, ly1, z01)), ((lx0, ly1, z01), (lx0, ly0, z00))):
        f.bar("sail_cable", "wire", p0, p1, 1.4)
    bump("shade sails")


# ------------------------------------------------------------------ sculptures
def sculpture(f, lx, ly, facing, kind, title, artist, s=1.0):
    """One large abstract metal sculpture on a stone pad and plinth (f is the walk frame, oz at
    the sand top). `facing` is the direction (degrees in the frame plane, 0 = +lx) from the
    sculpture toward the walk; the title plaque faces that way. The piece itself is turned the
    way its profile reads best from the walk (the arch and the fin wave are turned 90 degrees,
    following par_sculpture_parks.py). Everything is metal -- painted steel, brushed steel,
    black metal or glass -- on a stone pad and stone plinth."""
    # pad and plinth sized to the piece: the fin wave's long base needs an elongated plinth
    # along the walk (kind 6, turned 90 degrees) and the glass sails' rail an elongated one
    # across it (kind 4), so every base beam sits fully on its cap, never cantilevered over air
    pad_sx, pad_sy = (620.0, 720.0) if kind == 6 else (620.0, 620.0)
    f.box("sculp_pad", "stone", lx, ly, -2.0, 10.0, pad_sx, pad_sy)
    sf0 = f.sub(lx, ly, 0.0, 10.0)
    for sg in (-1.0, 1.0):                        # dark pad edge strips, butted at the corners
        sf0.box("sculp_pad_edge", "stone_dark", 0.0, sg * (pad_sy / 2.0 - 12.0), 0.0, 3.5, pad_sx, 24.0)
        sf0.box("sculp_pad_edge", "stone_dark", sg * (pad_sx / 2.0 - 12.0), 0.0, 0.0, 3.5, 24.0, pad_sy - 48.0)
    off = 90.0 if kind in (2, 6) else 0.0
    sf = f.sub(lx, ly, facing + off, 10.0)
    if kind == 6:
        pl_sx, pl_sy = 640.0, 300.0
    elif kind == 4:
        pl_sx, pl_sy = 300.0, 440.0
    else:
        pl_sx, pl_sy = 280.0, 280.0
    sf.box("sculp_plinth", "stone_white", 0.0, 0.0, 0.0, 96.0 * s, pl_sx * s, pl_sy * s)
    sf.box("sculp_cap", "stone_dark", 0.0, 0.0, 96.0 * s, 108.0 * s, (pl_sx + 20.0) * s, (pl_sy + 20.0) * s)
    t = 108.0 * s
    if kind == 0:                                # a twisting stack of shrinking painted-steel slabs
        w = 235.0 * s
        for k in range(6):
            sf.boxc("sculp_twist", "paint_white" if k % 2 == 0 else "steel", 0.0, 0.0,
                    t + 42.5 * s, w, w * 0.72, 85.0 * s, yaw=k * 16.0)
            t += 85.0 * s
            w *= 0.84
        sf.ell("sculp_tip", "steel", 0.0, 0.0, t + 16.0 * s, 18.0 * s, 18.0 * s, 18.0 * s)
    elif kind == 1:                              # a standing steel ring in the y-z plane on a stem
        r, n, cz = 235.0 * s, 16, t + 155.0 * s + 235.0 * s
        sf.cyl("sculp_stem", "steel", 0.0, 0.0, t, t + 160.0 * s, 11.0 * s)
        for k in range(n):
            a0 = math.radians(360.0 * k / n)
            a1 = math.radians(360.0 * (k + 1) / n)
            p0 = (0.0, r * math.cos(a0), cz + r * math.sin(a0))
            p1 = (0.0, r * math.cos(a1), cz + r * math.sin(a1))
            wx0, wy0 = sf.world(p0[0], p0[1])
            wx1, wy1 = sf.world(p1[0], p1[1])
            wz0, wz1 = sf.oz + p0[2], sf.oz + p1[2]
            dx, dy, dz = wx1 - wx0, wy1 - wy0, wz1 - wz0
            ln = math.sqrt(dx * dx + dy * dy + dz * dz)
            if ln < 1e-6:
                continue
            ux, uy, uz = dx / ln, dy / ln, dz / ln
            ext = 17.0 * s                       # stretch each chord past both ends: joints stay closed
            f.b.bar("sculp_ring", "steel", (wx0 - ux * ext, wy0 - uy * ext, wz0 - uz * ext),
                    (wx1 + ux * ext, wy1 + uy * ext, wz1 + uz * ext), 32.0 * s)
    elif kind == 2:                              # a steel arch: two piers, caps and a lintel beam
        for sg in (-1.0, 1.0):
            sf.box("sculp_pier", "dark_metal", sg * 100.0 * s, 0.0, t, t + 460.0 * s, 90.0 * s, 90.0 * s)
            sf.box("sculp_piercap", "steel", sg * 100.0 * s, 0.0, t + 460.0 * s, t + 482.0 * s,
                   110.0 * s, 110.0 * s)
        sf.box("sculp_lintel", "steel", 0.0, 0.0, t + 482.0 * s, t + 578.0 * s, 400.0 * s, 105.0 * s)
        sf.ell("sculp_boss", "brass", 0.0, 0.0, t + 598.0 * s, 20.0 * s, 20.0 * s, 20.0 * s)
    elif kind == 3:                              # a black orb on a drum with a steel equator band
        sf.cyl("sculp_drum", "black", 0.0, 0.0, t, t + 135.0 * s, 105.0 * s)
        sf.cyl("sculp_collar", "steel", 0.0, 0.0, t + 128.0 * s, t + 150.0 * s, 116.0 * s)
        sf.ell("sculp_orb", "black", 0.0, 0.0, t + 305.0 * s, 188.0 * s, 188.0 * s, 188.0 * s)
        sf.cyl("sculp_band", "steel", 0.0, 0.0, t + 293.0 * s, t + 317.0 * s, 191.0 * s)
        sf.ell("sculp_finial", "steel", 0.0, 0.0, t + 498.0 * s, 18.0 * s, 18.0 * s, 18.0 * s)
    elif kind == 4:                              # three glass sails fanned in a steel base rail
        sf.box("sculp_sailrail", "steel", 0.0, 0.0, t, t + 42.0 * s, 195.0 * s, 385.0 * s)
        for a in (-18.0, 0.0, 18.0):
            vf = sf.sub(0.0, 0.0, a, t)
            vf.box("sculp_sail", "glass", 0.0, 0.0, 22.0 * s, 475.0 * s, 12.0 * s, 305.0 * s, pitch=10.0)
    elif kind == 5:                              # alternating painted/black cubes split by dark slabs
        y = t
        cs = 165.0 * s
        mats = ("paint_white", "black", "steel")
        for k in range(6):
            sf.boxc("sculp_cube", mats[k % 3], 0.0, 0.0, y + cs / 2.0, cs, cs, cs)
            y += cs
            sf.box("sculp_slab", "stone_dark", 0.0, 0.0, y, y + 10.0 * s, cs + 18.0 * s, cs + 18.0 * s)
            y += 10.0 * s
            cs *= 0.88
    elif kind == 6:                              # a wave of steel fins on a dark base rail
        sf.box("sculp_finbase", "dark_metal", 0.0, 0.0, t, t + 26.0 * s, 575.0 * s, 120.0 * s)
        for k in range(7):
            h = (225.0 + 245.0 * math.sin(math.pi * k / 6.0)) * s
            sf.box("sculp_fin", "paint_white" if k % 2 else "steel", -245.0 * s + k * 82.0 * s, 0.0,
                   t + 26.0 * s, t + 26.0 * s + h, 42.0 * s, 72.0 * s)
    else:                                        # three steel discs of rising height on rods
        for dy, h, r in ((-138.0, 315.0, 128.0), (0.0, 415.0, 152.0), (138.0, 345.0, 138.0)):
            sf.cyl("sculp_rod", "steel", 0.0, dy * s, t, t + (h - r + 14.0) * s, 8.0 * s)
            sf.rod("sculp_disc", "steel", 0.0, dy * s, t + h * s, 22.0 * s, r * s, pitch=90.0)
    # title plaque on the sand in front of the pad, facing the walk, lettering just in front of its face
    pf = f.sub(lx, ly, facing, 0.0)
    # plaque stands toward the walk from the sculpture centre, offset 230 cm along the walk so
    # the bench facing the sculpture does not hide it: the sub-frame's +x already faces the walk
    pf2 = pf.sub(430.0, 230.0, 0.0, 0.0)
    for sy in (-62.0, 62.0):
        pf2.box("plaque_leg", "dark_metal", 0.0, sy, 0.0, 34.0, 6.0, 8.0)
    pf2.box("plaque_panel", "dark_metal", 0.0, 0.0, 34.0, 86.0, 4.0, 185.0)
    pf2.text("sculp_title", f"{title}  \u00b7  {artist}", 7.0, 0.0, 60.0, 9.5, (238, 238, 240))
    # ground uplights on the pad's walk-side edge, flanking the plinth
    for sg in (-1.0, 1.0):
        pf.cyl("sculp_uplight", "dark_metal", 240.0, sg * 100.0, 8.0, 16.0, 14.0)
        pf.cyl("sculp_lens", "lens", 240.0, sg * 100.0, 16.0, 18.5, 10.0)
    bump("sculptures")


SCULPT_SPOTS = [          # (lx, ly, facing, scale): three seaward, two landward, hero in the middle
    (1050.0, -1900.0, 180.0, 1.0),
    (-1050.0, -950.0, 0.0, 1.0),
    (1050.0, 0.0, 180.0, 1.22),
    (-1050.0, 950.0, 0.0, 1.0),
    (1050.0, 1900.0, 180.0, 1.0),
]


# ------------------------------------------------------------------ one walk
def build_walk(clear, rng, name, spot, min_z, walk_idx):
    """One whole sculpture beach walk into its own Batch (the caller claimed the spot):
    plinth, sand, walk, sculptures, benches, shade sails, sign, planting and lights."""
    b = Batch()
    mn = spot["mn"]
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"] + SAND_OVER, spot["yaw"])
    platform(b, f, mn)
    # sculptures and the bench facing each one
    for i, (lx, ly, facing, s) in enumerate(SCULPT_SPOTS):
        kind = (i * 3 + walk_idx * 2) % 8
        title, artist = SCULPT_TITLES[(i * 2 + walk_idx * 3) % len(SCULPT_TITLES)]
        sculpture(f, lx, ly, facing, kind, title, artist, s)
        bench_lx = 480.0 if lx > 0 else -480.0
        # the bench faces its sculpture (the opposite way to the plaque, which faces the walk)
        bench(f, bench_lx, ly, 0.0 if lx > 0 else 180.0)
    # shade sails over the hero bench (seaward centre) and both landward benches
    shade_sail(f, 230.0, 730.0, -380.0, 380.0, (350.0, 395.0, 335.0, 370.0), "canvas_cream")
    shade_sail(f, -730.0, -230.0, 570.0, 1330.0, (395.0, 350.0, 370.0, 335.0), "canvas_teal")
    shade_sail(f, -730.0, -230.0, -1330.0, -570.0, (390.0, 345.0, 365.0, 340.0), "canvas_cream")
    # entrance sign at the landward end of the walk, facing people arriving along -ly
    sx_, sy_ = -1050.0, -2350.0
    f.box("sign_base", "stone", sx_, sy_, -2.0, 12.0, 760.0, 110.0)
    for dx in (-300.0, 300.0):
        # posts mounted behind the panel (backs flush with the panel's back face), never through it
        f.box("sign_post", "black", sx_ + dx, sy_ + 11.0, 10.0, 132.0, 14.0, 14.0)
    f.box("sign_panel", "dark_metal", sx_, sy_, 92.0, 166.0, 680.0, 8.0)
    f.box("sign_strip", "warm_glow", sx_, sy_ - 6.0, 92.0, 100.0, 688.0, 4.0)
    tsize = max(15.0, min(27.0, 620.0 / max(1, len(name))))
    f.text("sign_name", name, sx_, sy_ - 10.0, 129.0, tsize, (255, 244, 224), yaw=-90.0)
    f.text("sign_name_back", name, sx_, sy_ + 10.0, 129.0, tsize, (255, 244, 224), yaw=90.0)
    f.box("sign_cap", "stone", sx_, sy_, 166.0, 178.0, 720.0, 80.0)
    for dx in (-300.0, 300.0):
        f.cyl("sign_uplight", "dark_metal", sx_ + dx, sy_ - 90.0, -2.0, 3.0, 13.0)
        f.cyl("sign_lens", "lens", sx_ + dx, sy_ - 90.0, 3.0, 5.0, 9.0)
    f.light("sign_light", sx_, sy_ - 160.0, 180.0, 160.0, 900.0)
    bump("entrance signs")
    # shrub planters on the sand midway between sculpture pads (seaward ly +-950, landward ly 0
    # are the gaps between pads; the sign end stays clear for arriving walkers)
    shrub_planter(f, rng, 1350.0, 950.0, 0.0)
    shrub_planter(f, rng, -1350.0, 0.0, 0.0)
    # bollard path lights along the walk, midway between the benches, plus bins by two benches
    # (all on the sand strips, lx 260..1600, ly within +-2600 -- never on the bare plinth rim)
    for lx, ly in ((360.0, -950.0), (360.0, 950.0), (-360.0, 0.0), (-360.0, -1900.0), (-360.0, 1900.0),
                   (360.0, -2350.0), (-360.0, 2350.0)):
        bollard(f, lx, ly, 0.0)
    litter_bin(f, 620.0, -2400.0, 0.0)
    litter_bin(f, -620.0, 2400.0, 0.0)
    # palm ring planters at the four sand corners
    for lx, ly in ((1450.0, -2250.0), (1450.0, 2250.0), (-1450.0, -2250.0), (-1450.0, 2250.0)):
        palm_at(f, rng, lx, ly, 0.0)
    f.light("walk_light", 0.0, 0.0, 260.0, 200.0, 1600.0)
    # steps down from the plinth at both walk ends, and toward the water on the bay systems
    ly_edge = FP_LY / 2.0 + RIM
    step_flight(clear, f, 0.0, -ly_edge, 0.0, -1.0, 520.0, min_z, f"{name} south walk steps")
    step_flight(clear, f, 0.0, ly_edge, 0.0, 1.0, 520.0, min_z, f"{name} north walk steps")
    if min_z is not None:
        step_flight(clear, f, FP_LX / 2.0 + RIM, 0.0, 1.0, 0.0, 480.0, min_z, f"{name} seaward steps")
    bump("sculpture beach walks")
    return b


# ------------------------------------------------------------------ ground scan and spot search
GROUND_WORDS = ("deck", "paving", "pave", "sand", "lawn", "court", "plinth", "pad", "lot", "ground",
                "landscape", "terrain", "walk", "plaza", "floor", "slab", "boardwalk", "stone",
                "marble", "inlay")
BLOCK_WORDS = ("water", "pool", "lagoon", "roof", "podium", "glass", "umb", "cabana", "canopy", "pergola",
               "sail", "sculpt", "wall", "rail", "sign", "house", "gar_slab", "rt_deck", "htl_", "villa_body",
               "villa_core", "bc_house", "sofa", "chair", "lounger", "daybed", "table", "bench",
               "fire", "fountain", "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower", "topiary",
               "bar_counter", "bar_top", "bar_back", "counter", "road", "street", "avenue", "asphalt",
               "kerb", "curb", "lane", "junction", "crossing", "tram", "car_", "veh_", "rsrl", P)


def is_dry(label):
    """True when a traced hit names a surface a plinth may stand on (never water, a road, a roof or furniture)."""
    if label == "landscape":
        return True
    low = label.lower()
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in GROUND_WORDS)


_world = [None]


def trace_point(x, y, ignore):
    """(z, actor label) of the first hit straight down at (x, y), past HLOD stand-ins; (None, '') on no hit.
    Outdoor shore search: the trace starts in the sky like city_clear.ground does; a hit on a tree,
    umbrella or canopy above a beach reads as not-dry by its label and the candidate is rejected."""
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
    candidate centre (cx, cy) is the footprint centre. Returns (mn, mx, aabb) or (None, reason)."""
    ahw = (FP_LX + 2 * RIM) / 2.0
    ahd = (FP_LY + 2 * RIM) / 2.0
    for dx, dy in ((0.0, 0.0), (ahw, ahd), (-ahw, ahd), (ahw, -ahd), (-ahw, -ahd)):
        wx, wy = rel(cx, cy, yaw, dx, dy)
        if keepout(wx, wy):
            return None, "inside the River Walk keep-out"
    quick = [(0.0, 0.0), (ahw - 200.0, ahd - 200.0), (-(ahw - 200.0), ahd - 200.0),
             (ahw - 200.0, -(ahd - 200.0)), (-(ahw - 200.0), -(ahd - 200.0))]
    qz = []
    for dx, dy in quick:
        wx, wy = rel(cx, cy, yaw, dx, dy)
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
    zs = []
    nx = max(3, int(round((FP_LX + 2 * RIM) / GRID)))
    ny = max(3, int(round((FP_LY + 2 * RIM) / GRID)))
    for i in range(nx + 1):
        for j in range(ny + 1):
            dx = -ahw + (FP_LX + 2 * RIM) * i / nx
            dy = -ahd + (FP_LY + 2 * RIM) * j / ny
            wx, wy = rel(cx, cy, yaw, dx, dy)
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
    x0, x1, y0, y1 = rect_bounds(cx, cy, FP_LX + 2 * RIM, FP_LY + 2 * RIM, yaw)
    if not clear.is_clear(x0, x1, y0, y1, mn - PLINTH_BELOW - 20.0, mx + SAND_OVER + SITE_H,
                          margin=MARGIN):
        return None, "blocked (see Clearance log)"
    for dx, dy in quick:                       # stand on clear.ground, never on a guessed height
        wx, wy = rel(cx, cy, yaw, dx, dy)
        gz = clear.ground(wx, wy)
        if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
            return None, "city_clear ground disagrees with the scan"
    return (mn, mx, (x0, x1, y0, y1)), None


def water_probe_bay(cx, cy, yaw):
    """True when open bay water (a water hit at/below the surface) lies within 120 m seaward of
    the footprint: seaward is local +lx (the water side of the walk)."""
    for lat in (-2000.0, 0.0, 2000.0):
        for k in range(500, 12001, 1000):
            x, y = rel(cx, cy, yaw, FP_LX / 2.0 + RIM + k, lat)
            z, label = trace_point(x, y, [])
            if z is not None and (z <= BAY_WATER_Z + 8.0 or "water" in label.lower()):
                return True
    return False


def water_probe_resort(cx, cy, yaw):
    """True when resort water (lagoon, beach-club or pool water by label) lies within 90 m of
    the footprint centre in any of the frame's four directions."""
    for dx, dy in ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)):
        for k in range(1000, 9001, 1000):
            for lat in (-1000.0, 0.0, 1000.0):
                x, y = rel(cx, cy, yaw, dx * k - dy * lat, dy * k + dx * lat)
                z, label = trace_point(x, y, [])
                if z is not None and "water" in label.lower():
                    return True
    return False


def far_enough(cx, cy, found):
    return not any(math.hypot(cx - s["cx"], cy - s["cy"]) < MIN_SPACING for s in found)


def find_north_spots(clear, want, tally):
    """The first `want` accepted spots on the north pad's natural shore (yaw 90: +lx faces the
    water to the north, the walk runs east-west), scanning south to north, west to east."""
    found = []
    yaw = 90.0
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
            if not far_enough(cx, cy, found):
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
    """The cardinal yaw facing the district centre (r3_resort's convention, par_beach_volleyball.py)."""
    cx, cy = block_centre(block)
    tx, ty = DP.DISTRICTS["resort"]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def find_resort_spots(clear, want, tally):
    """The first `want` accepted spots on the Lagoon Resort blocks, block centre per block
    (beach_resort.py's search; the 59 m plinth fits a 90 m block inside the 15 m edge keep
    only at the centre, so offsets are not tried), with resort water probed within 90 m."""
    found = []
    blocks = DP.theme_blocks("resort")
    centre = DP.DISTRICTS["resort"]["centre"]
    block_order = sorted(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                                           block_centre(bl)[1] - centre[1]))
    for block in block_order:
        if len(found) >= want:
            break
        yaw = front_yaw(block)
        cx, cy = block_centre(block)
        if not far_enough(cx, cy, found):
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
    return found


def _ang_diff(a, b):
    d = (a - b) % 360.0
    return 360.0 - d if d > 180.0 else d


def find_far_spot(clear, tally):
    """The first accepted spot on the far coast's polar ring (angles outside the sea-channel
    sector, radii nearest the shore first; yaw = angle + 180 puts local +lx seaward toward
    the tower), or None."""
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
        yaw = ang + 180.0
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
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    # allow_water: the north/far shores sit inside city_clear's coarse WATER plan rectangles;
    # the dry traces, level checks and water probes in try_spot/water_probe_* keep every piece
    # on dry land (beach_north_pad.py / beach_far_coast.py precedent). Ryan's tower plaza and
    # every real obstacle still block (PROTECTED is not waived).
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    master = Batch()
    built = []
    tally_all = {}

    def claim_and_log(name, spot):
        x0, x1, y0, y1 = spot["aabb"]
        clear.claim(x0, x1, y0, y1, spot["mn"] - PLINTH_BELOW - 20.0, spot["mx"] + SAND_OVER + SITE_H)
        built.append((name, spot))
        log(f"built {name} at ({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f}, {spot['where']}, "
            f"ground {spot['mn']:.0f}..{spot['mx']:.0f}, sand top z {spot['mx'] + SAND_OVER:.0f}")

    # (name, finder, min_z for its step flights) in build order: north shore x2, resort x1, far coast x1
    plan = []
    tally = {}
    north = find_north_spots(clear, 2, tally)
    for spot in north:
        plan.append((WALK_NAMES[len(plan)], spot, MIN_DRY_Z))
    if len(north) < 2:
        log(f"north shore: {len(north)} of 2 walks found")
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v
    tally = {}
    resort = find_resort_spots(clear, 1, tally)
    for spot in resort:
        plan.append((WALK_NAMES[len(plan)], spot, None))
    if len(resort) < 1:
        log("Lagoon Resort: no walk found")
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v
    tally = {}
    far = find_far_spot(clear, tally)
    if far is not None:
        plan.append((WALK_NAMES[len(plan)], far, MIN_DRY_Z))
    else:
        log("far coast: no walk found")
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v

    for name, spot, min_z in plan:
        rng = random.Random(7200 + len(built))
        # re-check the exact footprint now (earlier walks' claims included) before building
        got, reason = try_spot(clear, spot["cx"], spot["cy"], spot["yaw"],
                               spot["max_range"], min_z, name)
        if got is None:
            log(f"skip {name}: spot no longer clear ({reason})")
            SKIPPED.append(name)
            continue
        # refresh the traced heights: the re-check may have seen a slightly different grid range
        spot = dict(spot)
        spot["mn"], spot["mx"], spot["aabb"] = got
        try:
            built_batch = build_walk(clear, rng, name, spot, min_z, len(built))
        except Exception:  # noqa: BLE001
            log(f"builder failed for {name} (walk discarded, nothing merged)\n{traceback.format_exc()}")
            SKIPPED.append(name)
            continue
        master.merge(built_batch)
        claim_and_log(name, spot)
    master.flush()
    log(f"sculpture beach walks built: {len(built)} ({', '.join(n for n, _ in built) or 'none'})")
    if len(built) < 2:
        log(f"WARNING: only {len(built)} sculpture beach walk(s) placed (want 4; see skip reasons)")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'}); spots not clear: {clear.skipped}")
    if tally_all:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally_all.items())))
    for key in ("sculpture beach walks", "sculptures", "benches", "shade sails", "sail posts",
                "sail panels", "entrance signs", "bollard lights", "litter bins", "palms",
                "shrub planters", "plinth decks", "sand beds", "walk slabs", "step flights",
                "signs", "lights"):
        if COUNT.get(key):
            log(f"  {key}: {COUNT[key]}")
    log("nothing hidden, nothing moved, nothing removed except %s actors from the previous run" % P)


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
