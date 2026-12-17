"""743 par_cliff_slides (label prefix pcslx_, folder City/Paradise/CliffSlides).

SWARM.md job table, row 743, word for word:
"| 743 | `par_cliff_slides` | Cliffside water slides into the bay: tube slides down the channel slopes into a
swim area, a launch deck you can walk to (rideable) | `pcslx_` | `City/Paradise/CliffSlides` |  | open |"

Governing section (SWARM.md, "Passes on 662-711 and paradise layer 6 (717-758, Dec 13)"), word for word
(the part that binds this job): "739-758 are add-only hangouts for every family, with the same rules as
697-716: own prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`,
skip and log where that finds nothing, invented names, no people, no real brands, no browns on furniture,
never Ryan's tower, clear of every earlier job's pieces. The rideable ones (742 mermaid lagoons, 743 cliff
slides, 752 luge track) must be usable: water the user can swim in, a slide with a walkable launch. Anything
in the bay stays clear of every boat lane. Every RULES.md pass holds. No final pass."

Ride handover (SWARM.md, "Apartment amenities (290-299, 360-368, Dec 13)"), word for word: "**Rides (for
job 290):** for every slide or lazy river, write its centreline to `unreal/Content/Rides/<prefix><n>.json`
(points in cm along the middle of the water channel, tube or flume width, `top` and `exit` points), and put
an actor labelled `<prefix>ride_<n>` with the tag `WurkRide` at the top of the slide."

Ryan's utopia/apartment rules (top of SWARM.md): the city is a utopia loaded with places to hang out, and
apartments/amenities there are over-the-top, beautiful, and actually usable ("lagunas/wave pools with beaches
and water parks (that the user can actually go on)").

What it builds and where (found at run time, nothing guessed in advance): up to two cliff-slide complexes,
one on each slope of the north-east sea channel `city_ocean.py` cut (heading HC 40 deg, cut half width
12 deg plus 10 deg falloff, R0 40000 to R1 47000, water z -3750). Candidates sit at angular offsets 26 and
42 deg off the centreline, each side -- between the channel mansions (14/18/22 deg, job 324), the cliff bars
(16/20/24 deg, job 383), the hilltop lookouts (27/33 deg, job 373), the sun decks (30/36 deg, job 704) and
the olive terraces (38/44 deg, job 413) -- at radii 44000..60000 cm. The first site on each side that clears
is built. Every candidate must pass, in order: River Walk keep-out and the port search box at the centre and
footprint corners (rw_keepout.py), at least 3000 cm clear of every other channel job's pieces, dry traced
ground at every launch-deck sample with at most 1200 cm range (so the stone foundations can step into the
slope), a traced stair foot behind the deck, a downhill run to real channel water within 5600 cm at at least
two of three sample lines with at least 650 cm of drop from the deck to the water, and the slide exits and
swim deck at least 13 deg off the channel centreline (outside the shipping lane itself). Anything failing a
test, or blocked by city_clear.Clearance, is skipped and logged.

Each complex is local +x facing the channel centre at its own radius:
  launch terrace: stone foundation walls from 150 cm under the lowest sampled ground up to a planked timber
      deck (pale boards on dark joists and bearers, interior posts), glass rails on the sides and back (gap
      at the stair landing) and front (gap at the two slide entries), entry hoods with pendant bulbs over
      both tube mouths, a lit invented-name pylon, palm and shrub planters, lantern posts and warm lights.
  walkable launch: an open-riser stair flight with stringers, support posts traced to the ground and steel
      handrails from the slope behind up to a landing gap in the back rail -- the deck is reached on foot,
      then the rider walks across the deck to a tube entry.
  two enclosed tube slides (teal and coral): overlapping tube segments on a smoothstepped centreline bending
      apart down the slope, steel ring joints every fourth joint, trestle posts and saddles down to the
      traced ground (to below the waterline where the run ends over the channel), exits about 95 cm over the
      channel water with foam ellipses and splash buoys.
  swim area: a buoy arc with a rope line seaward of the exits, demarcating the cove outside the shipping
      lane, and a floating timber swim deck beside the exits (floats, mooring posts ending below the surface,
      ladders down both long sides, two loungers, a parasol, a lifeguard chair facing the splash zone,
      lanterns). The channel water here is the city's own bay water: the user swims in it.
  rides (job 290, the way par_lagoon_slides.py does it): per slide a centreline json written at run time to
      unreal/Content/Rides/pcslx_ride_<n>.json (points in cm along the middle of the tube, tube width, top
      and exit points) and an actor labelled pcslx_ride_<n> tagged WurkRide at the slide top.

Safety: the ONLY actors ever destroyed are pcslx_ from a previous run of this script. Nothing existing is
moved, hidden, re-materialled or deleted; nothing is hidden by this job. Every material path reused is
checked to exist under unreal/Content/ on this branch before anything is destroyed. The whole channel reach
lies inside city_clear's bay-water plan rectangle, so the Clearance is made with allow_water=True (the
channel_mansions / par_cliff_bars / par_sun_decks precedent: the shore hills are dry land inside that
rectangle). The dry-ground, water-reach and 13 deg boat-lane guards are the real water protection: no deck
stands over water, and only the swim deck, its floats, mooring posts, buoys and foam deliberately sit on it.

Run in the live editor (PC session only):  py "Scripts/par_cliff_slides.py"
Log: par_cliff_slides.txt next to this script. Never saves. Safe to re-run (destroys only pcslx_* first).
Units are centimetres, z is up.
Model: Muse Ember 1.1 Free
Fix (SWARM.md job 1194 `use_existing_rides`, the "Everything works" contract of rows 1162-1196):
the rides this script builds are now tagged for the ride system. The last section of this
copy gives every WurkRide marker its `ride:<id>`, adds a typed WurkRideStation where riders
start and finish and WurkRideCar cars, and turns the centreline this script writes to
Content/Rides into a WurkRidePoint chain every 2-5 m (`i:<n>`, banked on the curves). Row 1194
has no label prefix of its own (its prefix column is "-"), so the fix works inside this
script's own prefix and puts its new actors in City/Attractions/Use/Rides. Nothing is moved,
hidden or deleted and the build above is unchanged: geometry, materials, sizes and placements
are exactly as before. Its log lands next to this copy (fix_<script>.txt).
Model: SubQ Savant 1.4.
"""

import json
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402 -- import-safe (no Unreal calls at import)
import rw_keepout as RWK  # noqa: E402 -- import-safe; only defines the keep-out helper

P = "pcslx_"
FOLDER = "City/Paradise/CliffSlides"
RIDES_DIR = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides"))
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

WATER_Z = -3750.0                 # channel/bay water surface (city_ocean.py, tower_city_bay.py WZ)
HC = 40.0                         # ship-channel heading, degrees (city_ocean.py)
CHANNEL_OFFS = (26.0, 42.0)       # deg off the centreline, each side (between jobs 383/373/413/704 bands)
CHANNEL_RADII = (44000.0, 48000.0, 52000.0, 56000.0, 60000.0)
LANE_EXCL = 13.0                  # deg off HC every water piece keeps: outside the 12 deg shipping cut
MAX_PER_SIDE = 1                  # one complex per slope
KEEP_OFF = 3000.0                 # cm from another channel job's pieces
PORT_BOX = (9000.0, 25000.0, 11000.0, 33000.0)   # district_plan.PORT_SEARCH grown by 3 km

DECK_LX0, DECK_LX1 = -1400.0, 400.0     # launch deck: local x (toward the channel is +x)
DECK_LY = 1400.0                        # launch deck half-width along the shore (ly)
SAMPLE_LX = (-1400.0, -700.0, 0.0, 400.0)
SAMPLE_LY = (-1400.0, -700.0, 0.0, 700.0, 1400.0)
MAX_DECK_RANGE = 1200.0           # traced-ground range over the deck the foundations can step into
FOUND_BELOW = 150.0               # foundations start this far under the lowest sampled deck ground
MIN_DROP = 650.0                  # cm from deck top down to the water: a real cliffside run
MAX_WATER_LX = 5600.0             # the downhill run must reach water by this local x
MIN_EXIT_LX = 2400.0              # ...and not sooner: the slides need a proper downhill length
TUBE_R = 65.0                     # slide tube radius
TUBE_EXIT_H = 95.0                # tube centre over the water at the exit
MARGIN = 50.0

# Other jobs whose pieces share these slopes and this water; stay KEEP_OFF clear of all of them. Only jobs
# whose pieces can read as flat surfaces (sun decks, swim platforms, beaches) or the same channel family
# need listing: city_clear already blocks on anything tall, and a prefix whose ISM bounds cover a whole
# district would skip every site for nothing (par_cliff_diving precedent).
OTHER_PREFIXES = (
    "chmx_", "pcbx_", "phlx_", "psunx_", "potx_", "pclbx_", "pcpx_", "pcdx_", "bchcx_",
    "bchbx_", "bchnx_", "bchex_", "bchfx_", "bchrx_", "pbwx_", "marx_", "portx_", "pwtx_",
    "pbgx_", "pisx_", "plhx_", "pzlx_", "pspfx_", "amhlx_",
)

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first (each path checked under unreal/Content/ on this branch).
# A key with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "timber": ["/Game/Bay/MI_Bay_Boardwalk"],
    "timber_dark": [LX + "MI_Lifex_BarkDark"],
    "stone": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": [SF + "MI_SF_StoneLight", "/Game/City/Plazas/M_PLZ_Stone"],
    "white": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", SF + "MI_SF_Stone"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone", "/Game/City/Plazas/M_PLZ_StoneDark"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "black_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "glass": [SF + "MI_SF_Glass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "slide_teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_FruitGreen"],
    "slide_coral": [SF + "MI_SF_AwningRed", LX + "M_Lifex_FruitRed"],
    "navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_AwningTeal"],
    "cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "leaf": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Stone"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "glow": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "brass": [SF + "MI_SF_BrassGold"],
}
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
NO_SHADOW = ("water", "foam", "bulb", "glow", "glass", "uplight")

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

LOG = []
COUNT = {}
SKIPPED = []
RIDES = []               # (ride label, json dict) written at the end of a successful run
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
WORLD = None
_CLEAR = [None]
OTHER_BOXES = []         # (label, x, y, extent x, extent y) for every other channel job's components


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
    if isinstance(mesh, str):
        mesh = unreal.load_asset(mesh)
    if mesh is None:
        raise RuntimeError("mesh for %s did not load" % label)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label if not label.startswith(P) else label)   # first: a pcslx_ actor cleans up next run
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
    for _m in comp.get_materials():                                   # Map Check: flag ISM use on the base material
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(),
                                        unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError("material key %r is not in MATS" % (mk,))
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
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            ism_actor("%s_%s" % (label, mk or "own"), mesh, M[mk] if mk is not None else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights" % (n, len(self.q), len(self.texts),
                                                                       len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []


_USED_LABELS = set()


def uniq(label):
    n, k = label, 2
    while n in _USED_LABELS:
        n = "%s_%d" % (label, k)
        k += 1
    _USED_LABELS.add(n)
    return n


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
        log("  text alignment not set for %s: %s" % (label, e))
    try:
        if eal.does_asset_exist(TEXT_MAT):
            c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log("  text material not set for %s: %s" % (label, e))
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


def ride_mark(label, x, y, z):
    """The WurkRide actor for job 290 at a slide top: found by label and by tag."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Rides")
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
    """A local frame: lx forward (toward the channel centre), ly left, z absolute. Parts take z0..z1."""

    def __init__(self, b, ox, oy, yaw=0.0):
        self.b, self.ox, self.oy, self.yaw = b, ox, oy, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def tube_seg(self, label, mk, a, c):
        """One enclosed tube segment from local point a to local point c (each (lx, ly, z absolute))."""
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        mx, my = (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0
        x, y = self.world(mx, my)
        self.b.cyl(label, mk, x, y, (a[2] + c[2]) / 2.0, ln, TUBE_R, self.yaw + yaw, pitch, 0.0)

    def palm(self, label, lx, ly, z, s=0.9, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b._put(label, PALM, None, xform(x, y, z, self.yaw + yaw, 0.0, 0.0, s, s, s))
        bump("palms")

    def shrub(self, label, lx, ly, z, s=0.75):
        """One real SM_ext_shrub at the soil (lx, ly, z); yaw is deterministic per planter spot."""
        x, y = self.world(lx, ly)
        yaw = float((int(lx * 7) + int(ly * 13)) % 360)
        self.b._put(label, SHRUB, None, xform(x, y, z, self.yaw + yaw, 0.0, 0.0, s, s, s))
        bump("shrubs")

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)

    def at3(self, lx, ly, z):
        x, y = self.world(lx, ly)
        return (x, y, z)


def load_materials():
    """Existing materials only. A missing key stops the run before anything is destroyed."""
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
    for path in (PALM, SHRUB, TEXT_MAT):
        if not eal.does_asset_exist(path):
            raise RuntimeError("required asset missing: %s" % path)
    if unreal.load_asset(CUBE) is None or unreal.load_asset(CYL) is None \
            or unreal.load_asset(SPHERE) is None:
        raise RuntimeError("engine basic shapes did not load")
    log("materials: %d existing assets loaded, none created" % len(M))


def _ground(x, y):
    return _CLEAR[0].ground(x, y)


def trace_hit(x, y, z_top=60000.0):
    """First non-HLOD hit below (x, y): (z, actor label or ''). Own-prefix actors are ignored."""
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


# ------------------------------------------------------------------ site search
def ang_diff(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def channel_candidates():
    """(x, y, yaw, side, doff, r, label) on both channel slopes. yaw faces the channel centreline at
    the same radius (the sun-decks / cliff-bars convention)."""
    out = []
    ax, ay = math.cos(math.radians(HC)), math.sin(math.radians(HC))
    for r in CHANNEL_RADII:
        for side in (-1.0, 1.0):
            for doff in CHANNEL_OFFS:
                a = math.radians(HC + side * doff)
                x, y = r * math.cos(a), r * math.sin(a)
                yaw = math.degrees(math.atan2(ay * r - y, ax * r - x))
                out.append((x, y, yaw, side, doff, r, "channel r%.0f off%+.0f" % (r, side * doff)))
    return out


def dry(z):
    """True when a traced ground height is real dry land well over the water."""
    return z is not None and z > WATER_Z + 80.0


def wet(z):
    """True when a traced height is the water surface, under it, or no ground at all."""
    return z is None or z <= WATER_Z + 60.0


def other_job_boxes():
    """Bounds of every static mesh component of the other jobs that share these slopes and water."""
    out = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not any(label.startswith(p) for p in OTHER_PREFIXES):
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            try:
                o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
            except Exception:  # noqa: BLE001
                continue
            out.append((label, float(o.x), float(o.y), float(e.x), float(e.y)))
    return out


def near_other_jobs(x, y, hx, hy):
    """Label of another job's actor whose bounds come within KEEP_OFF of the site box, or None."""
    for label, ox, oy, ex, ey in OTHER_BOXES:
        dx = max(abs(ox - x) - ex - hx, 0.0)
        dy = max(abs(oy - y) - ey - hy, 0.0)
        if math.hypot(dx, dy) < KEEP_OFF:
            return label
    return None


def world_aabb(x, y, yaw, lx0, lx1, ly0, ly1):
    pts = [rel(x, y, yaw, lx, ly) for lx in (lx0, lx1) for ly in (ly0, ly1)]
    return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))


def stair_run_for(rise):
    """(steps, run) of the landing stair for a given rise, as stair_flight builds it."""
    n = max(6, int(math.ceil(rise / 17.0)))
    return n, n * 30.0


def evaluate(clear, cand):
    """Full site test for one candidate. Returns a plan dict, or None (the skip reason is logged)."""
    x, y, yaw, side, doff, r, label = cand
    # Semantic guards only, no traces wasted: shipping-lane heading, River Walk keep-out and the port
    # box at the centre, the deck corners and the swim-deck centre.
    swim_cx, swim_cy = rel(x, y, yaw, 4200.0, 2150.0)
    probe_pts = [(x, y), (swim_cx, swim_cy)]
    probe_pts += [rel(x, y, yaw, lx, ly) for lx in (-2600.0, 5600.0) for ly in (-2900.0, 2900.0)]
    for (px, py) in probe_pts:
        if RWK.rw_keepout(px, py):
            log("skip %s at (%.0f, %.0f): inside the River Walk keep-out" % (label, x, y))
            return None
        if PORT_BOX[0] <= px <= PORT_BOX[1] and PORT_BOX[2] <= py <= PORT_BOX[3]:
            log("skip %s at (%.0f, %.0f): inside the port search box" % (label, x, y))
            return None
    ax0, ax1, ay0, ay1 = world_aabb(x, y, yaw, -2600.0, 5800.0, -3000.0, 3000.0)
    near = near_other_jobs((ax0 + ax1) / 2.0, (ay0 + ay1) / 2.0, (ax1 - ax0) / 2.0, (ay1 - ay0) / 2.0)
    if near:
        log("skip %s at (%.0f, %.0f): %s is within %.0f cm of another job" % (label, x, y, near, KEEP_OFF))
        return None
    # Launch deck ground: dry at every sample, range the foundations can step into.
    zs, misses = [], 0
    for lx in SAMPLE_LX:
        for ly in SAMPLE_LY:
            sx, sy = rel(x, y, yaw, lx, ly)
            z = clear.ground(sx, sy)
            if not dry(z):
                misses += 1
            else:
                zs.append(z)
    if misses:
        log("skip %s at (%.0f, %.0f): %d/%d deck samples water or no ground"
            % (label, x, y, misses, len(SAMPLE_LX) * len(SAMPLE_LY)))
        return None
    zmin, zmax = min(zs), max(zs)
    if zmax - zmin > MAX_DECK_RANGE:
        log("skip %s at (%.0f, %.0f): ground range %.0f cm over the deck, too steep to found"
            % (label, x, y, zmax - zmin))
        return None
    deck_top = zmax + 15.0
    if deck_top - WATER_Z < MIN_DROP:
        log("skip %s at (%.0f, %.0f): deck only %.0f cm over the water, not a cliffside launch"
            % (label, x, y, deck_top - WATER_Z))
        return None
    # Stair foot behind the deck (two passes so the traced point sits at the real foot).
    foot_gz = None
    run = 0.0
    for _ in range(2):
        foot_lx = DECK_LX0 - run if run else -2400.0
        fx, fy = rel(x, y, yaw, foot_lx, 0.0)
        foot_gz = clear.ground(fx, fy)
        if not dry(foot_gz):
            log("skip %s at (%.0f, %.0f): no dry ground at the stair foot (lx %.0f)"
                % (label, x, y, foot_lx))
            return None
        _n, run = stair_run_for(deck_top - foot_gz)
    # Downhill run: water must be reached on at least two of three lines, in range, off the lane.
    water_lx = {}
    for ly in (-500.0, 0.0, 500.0):
        found = None
        lx = 400.0
        while lx <= MAX_WATER_LX:
            sx, sy = rel(x, y, yaw, lx, ly)
            if wet(clear.ground(sx, sy)):
                found = lx
                break
            lx += 400.0
        water_lx[ly] = found
    reached = [v for v in water_lx.values() if v is not None]
    if len(reached) < 2:
        log("skip %s at (%.0f, %.0f): water reached on %d/3 downhill lines (need 2)"
            % (label, x, y, len(reached)))
        return None
    exit_lx = water_lx[0.0] - 300.0 if water_lx[0.0] is not None else min(reached) - 300.0
    if not MIN_EXIT_LX <= exit_lx <= MAX_WATER_LX - 300.0:
        log("skip %s at (%.0f, %.0f): slide exit at lx %.0f is too short or too long a run"
            % (label, x, y, exit_lx))
        return None
    # Boat-lane guard: exits and swim deck at least LANE_EXCL off the shipping centreline.
    for (lx, ly, what) in ((exit_lx, -520.0, "exit"), (exit_lx, 520.0, "exit"),
                           (exit_lx + 200.0, 2150.0, "swim deck")):
        wx, wy = rel(x, y, yaw, lx, ly)
        if ang_diff(math.degrees(math.atan2(wy, wx)), HC) < LANE_EXCL:
            log("skip %s at (%.0f, %.0f): %s heading is inside the shipping lane" % (label, x, y, what))
            return None
    return {"x": x, "y": y, "yaw": yaw, "side": side, "label": label, "deck_top": deck_top,
            "zlo": zmin - FOUND_BELOW, "foot_gz": foot_gz, "run": run, "exit_lx": exit_lx,
            "water_lx": water_lx}


# ------------------------------------------------------------------ shared builders
def glass_rail_x(f, tag, lx0, lx1, ly, ztop, step=200.0):
    """A frameless glass balustrade along local x at (ly): posts flush with the glass top, a steel
    shoe and a glass panel."""
    n = max(1, int(round((lx1 - lx0) / step)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n
        f.box("%s_post" % tag, "steel", lx, ly, ztop, ztop + 105.0, 8.0, 8.0)
    f.box("%s_shoe" % tag, "steel", (lx0 + lx1) / 2.0, ly, ztop, ztop + 12.0, abs(lx1 - lx0), 10.0)
    f.box("%s_glass" % tag, "roofglass", (lx0 + lx1) / 2.0, ly, ztop + 12.0, ztop + 105.0, abs(lx1 - lx0), 4.0)


def glass_rail_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A frameless glass balustrade along local y at (lx)."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box("%s_post" % tag, "steel", lx, ly, ztop, ztop + 105.0, 8.0, 8.0)
    f.box("%s_shoe" % tag, "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
    f.box("%s_glass" % tag, "roofglass", lx, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 105.0, 4.0, abs(ly1 - ly0))


def lantern(f, tag, lx, ly, ztop):
    """A black lantern post with a warm emissive globe and cap (light comes from the point lights)."""
    f.cyl("%s_base" % tag, "black", lx, ly, ztop, ztop + 2.5, 12.0)
    f.cyl("%s_post" % tag, "black", lx, ly, ztop + 2.5, ztop + 210.0, 2.6)
    f.cyl("%s_collar" % tag, "steel", lx, ly, ztop + 204.0, ztop + 208.0, 4.0)
    f.ell("%s_globe" % tag, "bulb", lx, ly, ztop + 218.0, 5.5, 5.5, 8.0)
    f.cyl("%s_cap" % tag, "black", lx, ly, ztop + 226.0, ztop + 227.5, 5.0)
    bump("lanterns")


def planter_shrub(f, tag, lx, ly, ztop, big=False):
    """A stone planter with soil and one real SM_ext_shrub (leafy mesh, not a smooth blob)."""
    r = 85.0 if big else 58.0
    f.cyl("%s_pot" % tag, "planter", lx, ly, ztop, ztop + 55.0, r)
    f.cyl("%s_rim" % tag, "stonelight", lx, ly, ztop + 50.0, ztop + 57.0, r + 2.0)
    f.cyl("%s_soil" % tag, "soil", lx, ly, ztop + 50.0, ztop + 56.0, r - 8.0)
    f.shrub("%s_shrub" % tag, lx, ly, ztop + 52.0, 1.02 if big else 0.78)
    bump("planters")


def palm_planter(f, tag, lx, ly, ztop):
    f.cyl("%s_pot" % tag, "planter", lx, ly, ztop, ztop + 62.0, 95.0)
    f.cyl("%s_soil" % tag, "soil", lx, ly, ztop + 57.0, ztop + 63.0, 87.0)
    f.palm("%s_palm" % tag, lx, ly, ztop + 58.0, 0.9,
           yaw=float((int(lx * 3) + int(ly * 7)) % 360))
    bump("palm planters")


def lifeguard(f, tag, lx, ly, face_yaw, ztop):
    """A tall lifeguard chair facing face_yaw (relative): splayed white legs, high seat with a navy
    cushion, a back rest, a small canopy roof and a red rescue board on the side."""
    g = f.sub(lx, ly, face_yaw)
    for sx, sy in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):
        g.box("%s_leg" % tag, "white", sx * 62.0, sy * 48.0, ztop, ztop + 258.0, 11.0, 11.0)
    g.box("%s_floor" % tag, "white", 0.0, 0.0, ztop + 258.0, ztop + 270.0, 210.0, 160.0)
    g.box("%s_back" % tag, "white", -100.0, 0.0, ztop + 270.0, ztop + 412.0, 11.0, 160.0)
    g.box("%s_seat" % tag, "navy", -58.0, 0.0, ztop + 296.0, ztop + 312.0, 58.0, 118.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            g.box("%s_roofpost" % tag, "white", sx * 108.0, sy * 72.0, ztop + 270.0, ztop + 414.0, 8.0, 8.0)
    g.box("%s_roof" % tag, "cream", 0.0, 0.0, ztop + 414.0, ztop + 426.0, 256.0, 204.0)
    g.box("%s_board" % tag, "slide_coral", 58.0, -38.0, ztop + 120.0, ztop + 240.0, 7.0, 44.0)
    bump("lifeguard chairs")


def lounger(f, tag, lx, ly, ztop, yaw=0.0):
    """A sun lounger: cushion on a black metal frame with legs, backrest raised toward -lx."""
    g = f.sub(lx, ly, yaw)
    g.box("%s_bed" % tag, "cream", 0.0, 0.0, ztop + 30.0, ztop + 44.0, 185.0, 70.0)
    g.box("%s_frame" % tag, "black_metal", 0.0, 0.0, ztop + 21.0, ztop + 30.0, 178.0, 62.0)
    for sx in (-80.0, 80.0):
        for sy in (-26.0, 26.0):
            g.box("%s_leg" % tag, "black_metal", sx, sy, ztop, ztop + 21.0, 6.0, 6.0)
    g.box("%s_rest" % tag, "cream", -72.0, 0.0, ztop + 44.0, ztop + 80.0, 60.0, 70.0, pitch=-28.0)
    g.rod("%s_hinge" % tag, "black_metal", -42.0, 0.0, ztop + 46.0, 70.0, 3.0, roll=90.0)


def parasol(f, tag, lx, ly, ztop):
    """A navy parasol: foot, pole and a shallow squashed-sphere canopy (diameter 230, edge 38 cm
    deep) whose underside the pole top enters, with a brass finial ball on top."""
    f.cyl("%s_foot" % tag, "black_metal", lx, ly, ztop, ztop + 8.0, 26.0)
    f.cyl("%s_pole" % tag, "steel", lx, ly, ztop + 8.0, ztop + 248.0, 3.0)
    f.ell("%s_canopy" % tag, "navy", lx, ly, ztop + 252.0, 115.0, 115.0, 38.0)
    f.cyl("%s_hub" % tag, "black_metal", lx, ly, ztop + 282.0, ztop + 292.0, 6.0)
    f.ell("%s_tip" % tag, "brass", lx, ly, ztop + 296.0, 5.0, 5.0, 5.0)
    bump("parasols")


def stair_flight(f, tag, top_lx, side_ly, deck_top, foot_gz, width=320.0):
    """A walkable open-riser stair from the traced ground up to the deck back edge: treads, sloped
    stringers, support posts to the traced ground, steel handrails both sides. Returns the foot lx."""
    rise = deck_top - foot_gz
    n, run = stair_run_for(rise)
    tread = 30.0
    riser = rise / n
    for i in range(n):
        top_z = deck_top - (i + 1) * riser
        f.box("%s_tread" % tag, "timber", top_lx - (i + 0.5) * tread, side_ly,
              top_z - 11.0, top_z, tread + 2.0, width)
    mid_lx = top_lx - run / 2.0
    midz = (deck_top + foot_gz) / 2.0 - 28.0
    ang = math.degrees(math.atan2(rise, run))
    for sy in (-1.0, 1.0):
        f.boxc("%s_stringer" % tag, "timber_dark", mid_lx, side_ly + sy * (width / 2.0 - 14.0),
               midz, math.hypot(run, rise) + 60.0, 12.0, 30.0, pitch=ang)
        f.boxc("%s_rail" % tag, "steel", mid_lx, side_ly + sy * (width / 2.0 - 10.0),
               (deck_top + foot_gz) / 2.0 + 95.0, math.hypot(run, rise), 6.0, 6.0, pitch=ang)
    for frac in (0.15, 0.5, 0.85):
        lx_p = top_lx - frac * run
        tz = deck_top - frac * rise
        for sy in (-1.0, 1.0):
            wx, wy = f.world(lx_p, side_ly + sy * (width / 2.0 - 10.0))
            gz = _ground(wx, wy)
            if gz is not None and tz - 4.0 > gz + 40.0:
                f.cyl("%s_post" % tag, "timber_dark", lx_p, side_ly + sy * (width / 2.0 - 10.0),
                      gz - 60.0, tz - 4.0, 7.0)
            f.cyl("%s_railpost" % tag, "steel", lx_p, side_ly + sy * (width / 2.0 - 10.0),
                  tz - 4.0, tz + 95.0, 3.0)
    bump("stair flights")
    return top_lx - run


def tube_slide(f, tag, pts, mk, name, slide_n, deck_top):
    """An enclosed tube slide along local centreline pts [(lx, ly, z)...] (z absolute): overlapping tube
    segments, ring joints every fourth joint, steel trestle posts to the traced ground at thirds, an entry
    hood at the top. Queues the job-290 ride handover (centreline json + WurkRide mark spawned now)."""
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
        f.tube_seg("%s_tube" % tag, mk, (sx, sy, sz), (ex, ey, ez))
        bump("slide tube segments")
    for j in range(0, len(pts), 4):
        (jx, jy, jz) = pts[j]
        (kx, ky, kz) = pts[min(j + 1, len(pts) - 1)]
        dx, dy, dz = kx - jx, ky - jy, kz - jz
        ln = math.sqrt(dx * dx + dy * dy + dz * dz) or 1.0
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        wx, wy = f.world(jx, jy)
        f.b.cyl("%s_ring" % tag, "steel", wx, wy, jz, 22.0, TUBE_R + 7.0, f.yaw + yaw, pitch, 0.0)
        bump("slide joint rings")
    for frac in (0.33, 0.66):
        tgt = run_ln * frac
        acc = 0.0
        px = py = pz = None
        for idx, ((ax, ay, az), (bx, by, bz)) in enumerate(zip(pts, pts[1:])):
            d = segs[idx]
            if acc + d >= tgt:
                t = (tgt - acc) / d if d > 0 else 0.0
                px, py, pz = ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t
                break
            acc += d
        if px is None:
            continue
        wx, wy = f.world(px, py)
        gz = _ground(wx, wy)
        sub = False
        if gz is None or wet(gz):
            post_bot = WATER_Z - 320.0     # ends below the surface in the channel bed (hidden)
            sub = True
        else:
            post_bot = gz - 80.0
        post_top = pz - TUBE_R - 4.0
        for off in (-TUBE_R - 14.0, TUBE_R + 14.0):
            ox, oy = f.world(px, py + off)
            f.b.cyl("%s_post" % tag, "steel", ox, oy, (post_bot + post_top) / 2.0, post_top - post_bot, 9.0)
        f.box("%s_saddle" % tag, "black_metal", px, py, pz - TUBE_R - 12.0, pz - TUBE_R - 2.0,
              40.0, 2.0 * TUBE_R + 40.0)
        bump("slide trestles", 2)
        if sub:
            log("slide '%s': trestle at (%.0f,%.0f) stands in the water, posts end below the surface" % (name, wx, wy))
    # Entry hood: a vertical tube stub over the first point, a lean-to canopy on two deck posts
    # (both stand on the deck), a pendant rod with a warm bulb under it.
    (ex0, ey0, ez0) = pts[0]
    f.cyl("%s_entry" % tag, mk, ex0, ey0, ez0 - 30.0, ez0 + 110.0, TUBE_R + 15.0)
    f.cyl("%s_hoodpost" % tag, "timber_dark", ex0 - 160.0, ey0 - 110.0, deck_top + 4.0, ez0 + 300.0, 7.0)
    f.cyl("%s_hoodpost" % tag, "timber_dark", ex0 - 160.0, ey0 + 110.0, deck_top + 4.0, ez0 + 300.0, 7.0)
    f.box("%s_hoodroof" % tag, "timber", ex0 - 70.0, ey0, ez0 + 300.0, ez0 + 314.0, 300.0, 320.0)
    f.box("%s_hoodtrim" % tag, "steel", ex0 - 70.0, ey0, ez0 + 292.0, ez0 + 300.0, 308.0, 328.0)
    f.cyl("%s_pendant" % tag, "black", ex0 - 70.0, ey0, ez0 + 175.0, ez0 + 292.0, 2.0)
    f.ell("%s_bulb" % tag, "bulb", ex0 - 70.0, ey0, ez0 + 168.0, 6.0, 6.0, 8.0)
    # Ride handover (job 290): trigger inside the tube mouth at the entry + centreline json.
    top_w = f.at3(ex0, ey0, ez0 - 15.0)
    ride_pts = [[round(top_w[0], 1), round(top_w[1], 1), round(top_w[2] + 30.0, 1)]]
    for (lx, ly, lz) in pts:
        wx, wy = f.world(lx, ly)
        ride_pts.append([round(wx, 1), round(wy, 1), round(lz + 10.0, 1)])
    (lx_e, ly_e, lz_e) = pts[-1]
    wx_e, wy_e = f.world(lx_e, ly_e)
    ride_pts.append([round(wx_e, 1), round(wy_e, 1), round(lz_e + 10.0, 1)])
    RIDES.append(("ride_%d" % slide_n,
                  {"job": "par_cliff_slides", "ride": "%sride_%d" % (P, slide_n),
                   "prefix": P, "n": slide_n, "kind": "slide", "type": "slide", "name": name,
                   "width": 2.0 * TUBE_R, "width_cm": 2.0 * TUBE_R,
                   "top": ride_pts[0], "exit": ride_pts[-1], "points": ride_pts}))
    ride_mark("ride_%d" % slide_n, top_w[0], top_w[1], top_w[2])
    bump("slides")
    log("slide '%s': tube %.0f cm run, entry (%.0f,%.0f) exit over water (%.0f,%.0f)" % (
        name, run_ln, top_w[0], top_w[1], wx_e, wy_e))


# ------------------------------------------------------------------ one complex
def build_complex(b, clear, plan, tag, complex_name, slide_names, slide_n0):
    """Queue one whole cliff-slide complex for a passed candidate. Returns (built, next slide n).
    All clearance checks run before anything is queued; claims follow."""
    x, y, yaw = plan["x"], plan["y"], plan["yaw"]
    deck_top, zlo, exit_lx = plan["deck_top"], plan["zlo"], plan["exit_lx"]
    f0 = Frame(b, x, y, yaw)
    what = "cliff slides %s at (%.0f,%.0f)" % (tag, x, y)
    run = plan["run"]
    z_hi = deck_top + 480.0
    # Clearance boxes first (all is_clear before any claim, so own claims cannot block own checks):
    # the deck + stair footprint, each slide corridor, and the floating swim deck.
    dx0, dx1, dy0, dy1 = world_aabb(x, y, yaw, DECK_LX0 - run - 150.0, DECK_LX1 + 50.0, -DECK_LY - 50.0, DECK_LY + 50.0)
    corridors = []
    for ey in (-170.0, 170.0):
        pts = [f0.world(DECK_LX1 - 20.0, ey), f0.world(exit_lx, ey)]
        corridors.append((min(p[0] for p in pts) - 480.0, max(p[0] for p in pts) + 480.0,
                          min(p[1] for p in pts) - 700.0, max(p[1] for p in pts) + 700.0))
    sx0, sx1, sy0, sy1 = world_aabb(x, y, yaw, exit_lx - 1100.0, exit_lx + 1500.0, 1250.0, 3050.0)
    if not clear.is_clear(dx0, dx1, dy0, dy1, zlo - 50.0, z_hi, margin=MARGIN, what=what + " deck"):
        return (False, slide_n0)
    for k, cj in enumerate(corridors):
        if not clear.is_clear(cj[0], cj[1], cj[2], cj[3], WATER_Z - 150.0, z_hi, margin=MARGIN,
                              what="%s slide corridor %d" % (what, k)):
            return (False, slide_n0)
    if not clear.is_clear(sx0, sx1, sy0, sy1, WATER_Z - 350.0, WATER_Z + 500.0, margin=MARGIN,
                          what=what + " swim deck"):
        return (False, slide_n0)
    # Both exits must really be over channel water now (a boat or a rock there moves the waterline).
    # Accept a water-surface hit, or a trace that passes the surface to the submerged channel bed;
    # reject dry slope just over the waterline, where the tube end would sit in the hill.
    for ey in (-520.0, 520.0):
        wx, wy = f0.world(exit_lx, ey)
        gz_e = clear.ground(wx, wy)
        _hz, hit_label = trace_hit(wx, wy)
        over_water = (gz_e is None or gz_e <= WATER_Z + 30.0
                      or (gz_e is not None and gz_e < WATER_Z - 100.0)
                      or "water" in hit_label.lower())
        if not over_water:
            log("skip %s: exit at (%.0f,%.0f) is not over channel water (ground %s, hit '%s')"
                % (what, wx, wy, "none" if gz_e is None else "%.0f" % gz_e, hit_label))
            return (False, slide_n0)
    f = Frame(b, x, y, yaw)
    # Foundations: closed ring butted at the corners (front/back span the side walls' inner faces),
    # tops tucked 33 cm under the deck top where the bearers land.
    f.box("%s_found_f" % tag, "darkstone", DECK_LX1 - 15.0, 0.0, zlo, deck_top - 30.0, 30.0, 2 * DECK_LY)
    f.box("%s_found_b" % tag, "stone", DECK_LX0 + 15.0, 0.0, zlo, deck_top - 30.0, 30.0, 2 * DECK_LY)
    for s in (1.0, -1.0):
        f.box("%s_found_s" % tag, "stone", (DECK_LX0 + DECK_LX1) / 2.0, s * (DECK_LY - 15.0),
              zlo, deck_top - 33.0, (DECK_LX1 - DECK_LX0) - 60.0, 30.0)
    # Bearers along ly at the deck thirds, joists along lx every 60 cm butting the deck boards.
    for frac in (0.25, 0.5, 0.75):
        blx = DECK_LX0 + (DECK_LX1 - DECK_LX0) * frac
        f.box("%s_bearer" % tag, "timber_dark", blx, 0.0, deck_top - 33.0, deck_top - 15.0,
              16.0, 2 * DECK_LY - 16.0)
        for ly in (-900.0, 0.0, 900.0):
            f.box("%s_post" % tag, "timber_dark", blx, ly, zlo, deck_top - 33.0, 14.0, 14.0)
    ly = -1170.0
    while ly <= 1170.0:
        f.box("%s_joist" % tag, "timber_dark", (DECK_LX0 + DECK_LX1) / 2.0, ly,
              deck_top - 15.0, deck_top - 3.0, (DECK_LX1 - DECK_LX0) - 8.0, 9.0)
        ly += 60.0
    depth = DECK_LX1 - DECK_LX0
    steps = max(1, int(math.ceil((depth - 15.0) / 16.0)))
    pitch = (depth - 15.0) / steps
    for i in range(steps + 1):
        mk = "timber_dark" if i % 6 == 5 else "timber"
        f.boxc("%s_plank" % tag, mk, DECK_LX0 + 7.5 + i * pitch, 0.0, deck_top - 1.5,
               15.0, 2 * DECK_LY, 3.0)
    bump("deck planks", steps + 1)
    # Fascias closing the gap between the foundation tops and the joist ends, all round the deck edge
    # (front/back span the full width; sides butt into their inner faces so corners do not overlap).
    f.box("%s_fascia_f" % tag, "timber_dark", DECK_LX1 - 2.0, 0.0, deck_top - 33.0, deck_top - 3.0,
          4.0, 2 * DECK_LY)
    f.box("%s_fascia_b" % tag, "timber_dark", DECK_LX0 + 2.0, 0.0, deck_top - 33.0, deck_top - 3.0,
          4.0, 2 * DECK_LY)
    for s in (1.0, -1.0):
        f.box("%s_fascia_s" % tag, "timber_dark", (DECK_LX0 + DECK_LX1) / 2.0, s * (DECK_LY - 2.0),
              deck_top - 33.0, deck_top - 3.0, depth - 8.0, 4.0)
    # Glass rails: sides full, back with the stair gap, front with the slide-entry gap.
    for s in (1.0, -1.0):
        glass_rail_x(f, "%s_rail_side" % tag, DECK_LX0 + 16.0, DECK_LX1 - 16.0, s * (DECK_LY - 12.0), deck_top)
    glass_rail_y(f, "%s_rail_back_a" % tag, DECK_LX0 + 12.0, -DECK_LY + 16.0, -190.0, deck_top)
    glass_rail_y(f, "%s_rail_back_b" % tag, DECK_LX0 + 12.0, 190.0, DECK_LY - 16.0, deck_top)
    glass_rail_y(f, "%s_rail_front_a" % tag, DECK_LX1 - 12.0, -DECK_LY + 16.0, -470.0, deck_top)
    glass_rail_y(f, "%s_rail_front_b" % tag, DECK_LX1 - 12.0, 470.0, DECK_LY - 16.0, deck_top)
    # Walkable launch: stair flight up the back to the rail gap (foot height traced in evaluate).
    foot_lx = stair_flight(f, "%s_stair" % tag, DECK_LX0, 0.0, deck_top, plan["foot_gz"], width=320.0)
    # Slide centrelines: entries off the deck front, bending apart, exits over the water.
    slides = []
    for (ey, exit_ey, bend, mk, nm) in ((-170.0, -520.0, -320.0, "slide_teal", slide_names[0]),
                                       (170.0, 520.0, 320.0, "slide_coral", slide_names[1])):
        nseg = 16
        pts = []
        for i in range(nseg + 1):
            t = i / float(nseg)
            lx = (DECK_LX1 - 20.0) + (exit_lx - (DECK_LX1 - 20.0)) * t
            ly = ey + (exit_ey - ey) * t + bend * math.sin(math.pi * t)
            ease = t * t * (3.0 - 2.0 * t)
            z0 = deck_top + TUBE_R + 12.0
            z1 = WATER_Z + TUBE_EXIT_H
            pts.append((lx, ly, z0 + (z1 - z0) * ease))
        slides.append((pts, mk, nm))
    # The tubes must clear the slope all the way down (a bulge between deck and waterline would
    # poke through a tube): traced ground under every centreline joint stays clear of the tube wall.
    for (pts, mk, nm) in slides:
        for (lx, ly, lz) in pts[1:]:
            wx, wy = f0.world(lx, ly)
            gz = clear.ground(wx, wy)
            if gz is not None and not wet(gz) and gz > lz - TUBE_R + 10.0:
                log("skip %s: slide '%s' centreline at lx %.0f clips the slope (ground %.0f, tube underside %.0f)"
                    % (what, nm, lx, gz, lz - TUBE_R))
                return (False, slide_n0)
    slide_n = slide_n0
    for (pts, mk, nm) in slides:
        slide_n += 1
        tube_slide(f, "%s_%s" % (tag, "teal" if mk == "slide_teal" else "coral"), pts, mk, nm, slide_n, deck_top)
        (lx_e, ly_e, _lz_e) = pts[-1]
        f.ell("%s_foam" % tag, "white", lx_e, ly_e, WATER_Z + 3.0, 150.0, 120.0, 2.5)
        for k, ang in enumerate((180.0, 230.0, 270.0, 310.0, 0.0)):
            bx = lx_e + 260.0 * math.cos(math.radians(ang))
            by = ly_e + 260.0 * math.sin(math.radians(ang))
            f.ell("%s_splashbuoy" % tag, "slide_coral" if k % 2 else "white", bx, by, WATER_Z + 8.0, 22.0, 22.0, 26.0)
        bump("splash rings")
    # Swim area: buoy arc with rope segments seaward of the exits, demarcating the cove.
    arc_cx = exit_lx + 100.0
    buoy_pts = []
    for k in range(9):
        ang = math.radians(-70.0 + k * (140.0 / 8.0))
        bx, by = arc_cx + 1050.0 * math.cos(ang), 1050.0 * math.sin(ang)
        buoy_pts.append((bx, by))
        f.ell("%s_buoy" % tag, "slide_coral" if k % 2 else "white", bx, by, WATER_Z - 8.0, 28.0, 28.0, 34.0)
    for (ax2, ay2), (bx2, by2) in zip(buoy_pts, buoy_pts[1:]):
        ln = math.hypot(bx2 - ax2, by2 - ay2)
        f.boxc("%s_rope" % tag, "black", (ax2 + bx2) / 2.0, (ay2 + by2) / 2.0, WATER_Z + 16.0,
               ln + 8.0, 3.0, 3.0, yaw=math.degrees(math.atan2(by2 - ay2, bx2 - ax2)))
    bump("swim buoys", len(buoy_pts))
    # Floating swim deck beside the exits (+ly side): floats, joists, boards, mooring posts,
    # ladders both long sides, loungers, parasol, lifeguard chair, lanterns.
    sd_cx, sd_cy = exit_lx + 200.0, 2150.0
    sd_top = WATER_Z + 35.0
    for fy in (-500.0, 0.0, 500.0):
        # Float tops butt the joist undersides at WATER+20 (centre WATER-15, radius 35).
        f.rod("%s_float" % tag, "timber_dark", sd_cx, sd_cy + fy, WATER_Z - 15.0, 2000.0, 35.0, pitch=90.0)
    ly = sd_cy - 720.0
    while ly <= sd_cy + 720.0:
        f.box("%s_sdjoist" % tag, "timber_dark", sd_cx, ly, WATER_Z + 20.0, WATER_Z + 32.0, 2060.0, 9.0)
        ly += 60.0
    # Fascias round the swim-deck edge, from the float line up to the board undersides.
    f.box("%s_sdfascia_f" % tag, "timber_dark", sd_cx + 1048.0, sd_cy, WATER_Z + 14.0, WATER_Z + 32.0, 4.0, 1500.0)
    f.box("%s_sdfascia_b" % tag, "timber_dark", sd_cx - 1048.0, sd_cy, WATER_Z + 14.0, WATER_Z + 32.0, 4.0, 1500.0)
    for s in (1.0, -1.0):
        f.box("%s_sdfascia_s" % tag, "timber_dark", sd_cx, sd_cy + s * 748.0, WATER_Z + 14.0, WATER_Z + 32.0, 2092.0, 4.0)
    sdepth = 2100.0
    ssteps = max(1, int(math.ceil((sdepth - 15.0) / 16.0)))
    spitch = (sdepth - 15.0) / ssteps
    for i in range(ssteps + 1):
        mk = "timber_dark" if i % 6 == 5 else "timber"
        f.boxc("%s_sdplank" % tag, mk, sd_cx - sdepth / 2.0 + 7.5 + i * spitch, sd_cy,
               WATER_Z + 33.5, 15.0, 1500.0, 3.0)
    for mx in (-950.0, 950.0):
        for my in (-650.0, 650.0):
            f.cyl("%s_moor" % tag, "steel", sd_cx + mx, sd_cy + my, WATER_Z - 260.0, WATER_Z + 42.0, 7.0)
    for s in (1.0, -1.0):
        lx_l = sd_cx
        ly_l = sd_cy + s * 754.0     # rails flush on the deck edge face (deck edge at +-750)
        for rx in (-27.0, 27.0):
            f.boxc("%s_sdladdr" % tag, "steel", lx_l + rx, ly_l, WATER_Z - 40.0, 6.0, 6.0, 240.0)
        z = WATER_Z - 110.0
        while z < sd_top - 6.0:
            f.boxc("%s_sdladrung" % tag, "steel", lx_l, ly_l, z, 55.0, 4.0, 4.0)
            z += 28.0
        bump("swim ladders")
    lounger(f, "%s_lng_a" % tag, sd_cx - 420.0, sd_cy - 320.0, sd_top, yaw=0.0)
    lounger(f, "%s_lng_b" % tag, sd_cx - 420.0, sd_cy + 320.0, sd_top, yaw=0.0)
    parasol(f, "%s_parasol" % tag, sd_cx - 420.0, sd_cy, sd_top)
    lifeguard(f, "%s_guard" % tag, sd_cx - 800.0, sd_cy + 560.0, -90.0, sd_top)
    lantern(f, "%s_sdlant_a" % tag, sd_cx + 900.0, sd_cy - 620.0, sd_top)
    lantern(f, "%s_sdlant_b" % tag, sd_cx + 900.0, sd_cy + 620.0, sd_top)
    # Launch-deck dressing: name pylon, palm and shrub planters, lantern.
    f.box("%s_pylon" % tag, "stone", DECK_LX0 + 250.0, DECK_LY - 250.0, deck_top, deck_top + 330.0, 90.0, 280.0)
    f.box("%s_pyloncap" % tag, "stonelight", DECK_LX0 + 250.0, DECK_LY - 250.0,
          deck_top + 330.0, deck_top + 342.0, 104.0, 296.0)
    f.box("%s_pylonglow" % tag, "glow", DECK_LX0 + 296.5, DECK_LY - 250.0, deck_top + 300.0, deck_top + 308.0, 3.0, 240.0)
    f.box("%s_pylonglow_b" % tag, "glow", DECK_LX0 + 203.5, DECK_LY - 250.0, deck_top + 300.0, deck_top + 308.0, 3.0, 240.0)
    f.text("%s_text" % tag, complex_name, DECK_LX0 + 296.0, DECK_LY - 250.0, deck_top + 200.0,
           22.0, (255, 214, 160), yaw=0.0)
    f.text("%s_text_b" % tag, complex_name, DECK_LX0 + 204.0, DECK_LY - 250.0, deck_top + 200.0,
           22.0, (255, 214, 160), yaw=180.0)
    palm_planter(f, "%s_palmpl" % tag, DECK_LX0 + 250.0, -DECK_LY + 250.0, deck_top)
    planter_shrub(f, "%s_shrub_a" % tag, DECK_LX1 - 250.0, DECK_LY - 250.0, deck_top)
    planter_shrub(f, "%s_shrub_b" % tag, DECK_LX1 - 250.0, -DECK_LY + 250.0, deck_top, big=True)
    lantern(f, "%s_lant" % tag, DECK_LX0 + 250.0, 620.0, deck_top)
    f.light("%s_hoodlight" % tag, DECK_LX1 - 60.0, 0.0, deck_top + 260.0, 900.0, 1600.0)
    f.light("%s_signlight" % tag, DECK_LX0 + 375.0, DECK_LY - 250.0, deck_top + 220.0, 700.0, 1400.0)
    f.light("%s_sdlit" % tag, sd_cx, sd_cy, WATER_Z + 280.0, 800.0, 1500.0)
    # Claims last, once queued: deck+stair, corridors, swim deck.
    clear.claim(dx0, dx1, dy0, dy1, zlo - 50.0, z_hi)
    for cj in corridors:
        clear.claim(cj[0], cj[1], cj[2], cj[3], WATER_Z - 150.0, z_hi)
    clear.claim(sx0, sx1, sy0, sy1, WATER_Z - 350.0, WATER_Z + 500.0)
    log("%s: built '%s' with slides %s; deck %.0f cm over the water, stair foot lx %.0f, exits lx %.0f"
        % (what, complex_name, " and ".join("'%s'" % nm for (_p, _m, nm) in slides),
           deck_top - WATER_Z, foot_lx, exit_lx))
    return (True, slide_n)


def write_rides():
    """Write the slide centrelines for job 290's ride system (the rideable handover for these slides)."""
    if not RIDES:
        log("rides: none built, no json written")
        return
    os.makedirs(RIDES_DIR, exist_ok=True)
    for label, js in RIDES:
        path = os.path.join(RIDES_DIR, label.replace("ride_", P + "ride_") + ".json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(js, fh, indent=1)
        log("ride json: %s (%s, %d points, width %.0f)" % (path, js["kind"], len(js["points"]), js["width"]))


def run():
    global WORLD
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    load_materials()              # before anything is destroyed: a missing material stops the run intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed %d old %s* actors (no other actor touched)" % (len(gone), P))
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    _CLEAR[0] = clear
    OTHER_BOXES.extend(other_job_boxes())
    log("other channel jobs: %d component bounds kept %d cm clear" % (len(OTHER_BOXES), KEEP_OFF))
    complex_names = ["CASCADA DEL CANAL", "SALTO DEL CANAL"]
    slide_name_pool = ["CANAL PLUNGE", "LA BRISA", "SALTO ALTO", "VUELA DEL CANAL"]
    batch = Batch()
    built_sides = set()
    made, slide_n = 0, 0
    cands = channel_candidates()
    log("candidates: %d ship-channel sites (offsets %s deg)" % (len(cands), CHANNEL_OFFS))
    for cand in cands:
        if made >= 2 * MAX_PER_SIDE or len(built_sides) >= 2:
            break
        side = cand[3]
        if side in built_sides:
            continue
        plan = evaluate(clear, cand)
        if plan is None:
            SKIPPED.append(cand[6])
            continue
        tag = "c%d" % (made + 1)
        pair = slide_name_pool[2 * made:2 * made + 2] or ["SLIDE A", "SLIDE B"]
        local = Batch()
        before = len(RIDES)
        try:
            ok, slide_n_next = build_complex(local, clear, plan, tag,
                                             complex_names[made] if made < len(complex_names) else "CASCADA",
                                             pair, slide_n)
        except Exception as e:  # noqa: BLE001
            log("FAILED %s (%s): %s\n%s" % (tag, cand[6], e, traceback.format_exc()[-1500:]))
            SKIPPED.append("complex %s (error)" % tag)
            for _label, _js in RIDES[before:]:
                for a in ea.get_all_level_actors():
                    if a.get_actor_label() == P + _label:
                        ea.destroy_actor(a)
            del RIDES[before:]
            continue
        if not ok:
            del RIDES[before:]
            SKIPPED.append("complex %s at %s" % (tag, cand[6]))
            continue
        slide_n = slide_n_next
        batch.merge(local)
        built_sides.add(side)
        made += 1
    batch.flush()
    try:
        write_rides()
    except Exception as e:  # noqa: BLE001
        log("FAILED writing ride json: %s\n%s" % (e, traceback.format_exc()[-1500:]))
        SKIPPED.append("ride json (error)")
    log("placed: " + (", ".join("%s %d" % (k, v) for k, v in sorted(COUNT.items())) or "none"))
    log("complexes built: %d of up to %d (one per slope); slides: %d; ride jsons: %d"
        % (made, 2 * MAX_PER_SIDE, len(RIDES), len(RIDES)))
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


# ======================================================================================
# use_existing_rides (SWARM.md job 1194): finish this script's rides to the
# "Everything works" contract (SWARM.md rows 1162-1196).
#
# The build above is unchanged and keeps every WurkRide marker it always made. This last
# step gives each ride the contract's tags so the ride system can run it: `ride:<id>` on
# every ride actor, a typed WurkRideStation where riders start and finish, WurkRideCar
# cars, and a WurkRidePoint chain every 2-5 m along the centreline this script wrote to
# Content/Rides (<prefix>trk_<ride>_<0000>, tag `i:<n>`, banked on the curves). Row 1194
# has no prefix of its own, so the new actors keep this script's own prefix and live in
# City/Attractions/Use/Rides. Nothing is moved, hidden or deleted.
# ======================================================================================

def _urf_ride_contract():
    """Tag this script's rides to the contract, reading the Rides json this run wrote."""
    import json
    import math
    import re

    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    use_folder = "City/Attractions/Use/Rides"
    rdir = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides")) if HERE else None
    stem = P.rstrip("_")

    def _clean(p):
        try:
            if p is None or len(p) < 3:
                return None
            return [float(p[0]), float(p[1]), float(p[2])]
        except Exception:  # noqa: BLE001
            return None

    def _ride_points(js):
        pts = []
        for p in js.get("points") or []:
            v = _clean(p)
            if v is not None:
                pts.append(v)
        if len(pts) < 2:
            pts = [v for v in (_clean(js.get("top")), _clean(js.get("exit"))) if v is not None]
        return pts

    def _merge(a, extra):
        try:
            cur = [str(t) for t in a.tags]
        except Exception:  # noqa: BLE001
            cur = []
        tags = cur + [t for t in extra if t not in cur]
        try:
            a.set_editor_property("tags", [unreal.Name(t) for t in tags])
        except Exception as ex:  # noqa: BLE001
            log("  contract: tags not set on %s (%s)" % (a.get_actor_label(), ex))

    # the Rides json files this script wrote (its own prefix only)
    data = []
    if rdir and os.path.isdir(rdir):
        for fn in sorted(os.listdir(rdir)):
            if not (fn.endswith(".json") and fn.startswith(stem)):
                continue
            try:
                with open(os.path.join(rdir, fn), encoding="utf-8") as fh:
                    js = json.load(fh)
            except Exception as ex:  # noqa: BLE001
                log("  contract: %s not readable (%s)" % (fn, ex))
                continue
            if isinstance(js, dict):
                data.append((fn[:-5], js))

    # one ride per WurkRide marker in the level, its json matched by the ride number
    marks = []
    for a in eas.get_all_level_actors():
        lab = a.get_actor_label()
        if not lab.startswith(P):
            continue
        suf = lab[len(P):]
        try:
            tags = [str(t) for t in a.tags]
        except Exception:  # noqa: BLE001
            tags = []
        if "WurkRide" in tags or re.match(r"^ride_\d+$", suf):
            marks.append((suf, a))
    rides, used = [], set()
    for suf, a in marks:
        num = suf.rsplit("_", 1)[-1]
        pick = None
        for jn, js in data:
            if jn not in used and jn.rsplit("_", 1)[-1] == num:
                pick = (jn, js)
                break
        if pick:
            used.add(pick[0])
        rides.append((suf, a, pick[1] if pick else None))
    for jn, js in data:
        if jn not in used:
            rides.append(("ride_" + jn.rsplit("_", 1)[-1], None, js))

    seen = set()
    n_ride = n_act = 0
    for ref, mark, js in rides:
        ref = re.sub(r"[^A-Za-z0-9_]", "_", ref)
        while ref in seen:
            ref += "_b"
        seen.add(ref)
        ride_id = "ride:" + P + ref
        kind = str((js or {}).get("kind") or (js or {}).get("type") or "").lower()
        rtype = "cable" if ("zip" in kind or "gondola" in kind or "cable" in kind) else "track"
        nm = str((js or {}).get("name") or "").lower()
        slide = (js is not None and rtype == "track" and kind not in (
            "lazy_river", "lazy_canal", "lazy_river_bars", "moat_apartments", "kayak",
            "standing_wave", "climb")
            and not any(w in nm for w in ("lazy", "river", "canal", "moat", "kayak", "wave")))
        if mark is not None:
            _merge(mark, ["WurkRide", ride_id])
        pts = _ride_points(js) if js else []
        top = pts[0] if pts else None
        if top is None and mark is not None:
            try:
                loc = mark.get_actor_location()
                top = [loc.x, loc.y, loc.z]
            except Exception:  # noqa: BLE001
                top = None
        if top is not None:
            # the station: a box where you press E to ride and get off, typed
            try:
                st = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(top[0], top[1], top[2]))
                st.set_actor_label(P + "ride_station_" + ref)
                st.set_folder_path(use_folder)
                tags = ["WurkRideStation", "type:" + rtype, ride_id]
                if slide:
                    tags.append("slide")
                _merge(st, tags)
                n_act += 1
            except Exception as ex:  # noqa: BLE001
                log("  contract: station not made for %s (%s)" % (ref, ex))
            if rtype == "cable" and len(pts) >= 2:
                try:
                    st2 = eas.spawn_actor_from_class(unreal.Actor,
                                                     unreal.Vector(pts[-1][0], pts[-1][1], pts[-1][2]))
                    st2.set_actor_label(P + "ride_station_" + ref + "_end")
                    st2.set_folder_path(use_folder)
                    _merge(st2, ["WurkRideStation", "type:cable", ride_id])
                    n_act += 1
                except Exception as ex:  # noqa: BLE001
                    log("  contract: end station not made for %s (%s)" % (ref, ex))
            # the cars
            try:
                car = eas.spawn_actor_from_class(unreal.Actor,
                                                 unreal.Vector(top[0], top[1], top[2] + 30.0))
                car.set_actor_label(P + "ride_car_" + ref + "_1")
                car.set_folder_path(use_folder)
                _merge(car, ["WurkRideCar", "car:1", "seat:0", ride_id])
                n_act += 1
            except Exception as ex:  # noqa: BLE001
                log("  contract: car not made for %s (%s)" % (ref, ex))
        # the path: a WurkRidePoint every 2-5 m, closer than 5 m everywhere
        if len(pts) >= 2:
            step = 350.0
            path = [pts[0]]
            since = 0.0
            for a_, b_ in zip(pts, pts[1:]):
                seg = math.sqrt(sum((b_[k] - a_[k]) ** 2 for k in range(3)))
                if seg < 1e-6:
                    continue
                travelled = 0.0
                while since + (seg - travelled) >= step:
                    need = step - since
                    travelled += need
                    f = travelled / seg
                    path.append([a_[0] + (b_[0] - a_[0]) * f, a_[1] + (b_[1] - a_[1]) * f,
                                 a_[2] + (b_[2] - a_[2]) * f])
                    since = 0.0
                since += seg - travelled
            last_d = math.sqrt(sum((path[-1][k] - pts[-1][k]) ** 2 for k in range(3)))
            if last_d > 100.0:
                path.append(pts[-1])
            for i, q in enumerate(path):
                pv = path[max(0, i - 1)]
                nx = path[min(len(path) - 1, i + 1)]
                dx, dy, dz = nx[0] - pv[0], nx[1] - pv[1], nx[2] - pv[2]
                dh = math.sqrt(dx * dx + dy * dy)
                yaw = math.degrees(math.atan2(dy, dx)) if dh > 1e-6 else 0.0
                pitch = math.degrees(math.atan2(dz, dh)) if dh > 1e-6 else 0.0
                roll = 0.0
                if 0 < i < len(path) - 1:
                    ax, ay = q[0] - pv[0], q[1] - pv[1]
                    bx, by = nx[0] - q[0], nx[1] - q[1]
                    da = math.degrees(math.atan2(ay, ax))
                    db = math.degrees(math.atan2(by, bx))
                    turn = (db - da + 180.0) % 360.0 - 180.0
                    run = max(1.0, (math.sqrt(ax * ax + ay * ay) + math.sqrt(bx * bx + by * by)) / 2.0)
                    roll = max(-30.0, min(30.0, -turn / run * 120.0))
                try:
                    pa = eas.spawn_actor_from_class(
                        unreal.Actor, unreal.Vector(q[0], q[1], q[2]),
                        unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
                    pa.set_actor_label(P + "trk_" + ref + "_%04d" % i)
                    pa.set_folder_path(use_folder)
                    _merge(pa, ["WurkRidePoint", "i:%d" % i, ride_id])
                    n_act += 1
                except Exception as ex:  # noqa: BLE001
                    log("  contract: point %d of %s not made (%s)" % (i, ref, ex))
        n_ride += 1
    log("ride contract: %d rides finished (%d new ride actors: stations, cars, track points; "
        "every WurkRide marker carries its ride id)" % (n_ride, n_act))


try:
    _urf_ride_contract()
except Exception:  # noqa: BLE001
    log("ride contract fix FAILED:\n" + traceback.format_exc()[-2000:])
try:
    _lp = globals().get("LOG_PATH")
    _log = globals().get("LOG")
    if not isinstance(_log, list):
        _log = globals().get("L")
    if not _lp and isinstance(globals().get("LOG"), str):
        _lp = globals().get("LOG")            # scripts that keep the log path in LOG
    if not _lp and HERE:
        _lp = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
    if _lp and isinstance(_log, list):
        with open(_lp, "w", encoding="utf-8") as _fh:
            _fh.write("\n".join(_log) + "\n")
except Exception:  # noqa: BLE001
    pass
