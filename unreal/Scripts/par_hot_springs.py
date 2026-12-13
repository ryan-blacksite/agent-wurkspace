"""par_hot_springs: terraced hot spring pools on a coast hillside (job 395 of the office swarm).

SWARM.md job table, row 395, word for word:
"| 395 | `par_hot_springs` | Terraced hot spring pools stepping down a hillside, steam cards, stone edges, a lodge
with a bar and day beds | `phsx_` | `City/Paradise/HotSprings` |  | open |"

SWARM.md, "### Play and wonder (386-395, Dec 13): add-only", word for word (it governs this job):
"Still Ryan's utopia rule, in new places only. Additions only, your own prefix and folder, `city_clear.Clearance`
before every piece, stand on `clear.ground(x, y)` (on the water's surface for 394), and where that finds nothing
usable, skip the spot and log it. Invented names, no people, no real brands, no browns on furniture. Never build on
Ryan's tower or inside another job's footprint; skip and log instead. 386, 389, 392 and 394 stay off the River Walk
keep-out (`rw_keepout.py`), shipping lanes, the port piers and the marina berths; ... 395 keeps clear of the lookouts
from 373 and the cliff bars from 383. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check
by another AI family)."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang out like
clubs, bars, pubs, lounges rooftop views (like Athens!)..."

Photoreal pass (job 442 `pass_par_hot_springs`, edits this script in place, same phsx_ prefix and folder; every
placement kept unless listed here): rim and spring boulders are the real SM_Terrx_Rock and SM_Wallx_Stone meshes
instead of smooth stone ellipsoids, and the pool stone ring goes from 12 faceted segments to 24 butt-jointed ones;
planter shrubs are the real SM_ext_shrub in the lathe-turned SM_Lifex_RoundPlanter (visible soil under the rim),
fern clumps are SM_ParkX_LeafA/B card clusters instead of flattened leaf ellipsoids, and the palm planters use the
same round planter mesh; the terrace retaining walls are ashlar courses of ~170 x 65 cm blocks with 2 cm joints
butting at the corners (the old single 120 cm cubes stretched the stone texture over metres) and the granite lip,
lodge back-wall panels, wainscot and name blade are segmented the same way; the lodge glass now meets the roof (it stopped 22 cm short all round, leaving an open
slot) with sill/head rails and front mullions, the ceiling glow strip is seated on its beams, the skylights sit on
blackmetal curbs, the back-bar bottles have necks and a bottle material (no glowing bulb bottles), its glow strip
touches the back panel (it floated 17 cm in front of it), and the bar gains a brass foot rail and stool foot rings;
the telescope pitch is flipped to -32 with a mount head, eyepiece and objective rim (at +32 the high end pointed
back at the viewer); festoon bulbs are spheres hanging on the wire between the pergola posts (the old free poles
stood 1 m from the pergola posts and the cube bulbs floated under the wire); the pergola gains mid posts (a 21 m
beam on corner posts only); the glass rail is paneled between its posts; the stairs gain steel handrails on both
cheeks; sofa seat cushions are split in two and their back cushions lean the right way, loungers gain a hinge bar,
day beds two pillows. Moves (all logged at the call): the pool-band planting loop used fixed local x for every
band, so the k=1 set floated over bands 2/3 and the k=3 set sank into band 2 (and the band 0 planter at lx -800
stood in band 1) -- it is now rebuilt band-relative, wholly inside each band and clear of the pools, stairs and
side walls; the lodge-band palm/planter/lantern moved clear of the front and side walls they straddled; the pool
entry steps move 5 cm in so they meet the curved ring instead of gapping at the ends; the steam spreads over the
whole pool instead of one puff cluster in its middle; the view-deck name lettering drops from 42 to 36 cm so the
longest name fits its blade, seated 2 cm off the stone. No browns, no people, invented names unchanged. There is
no sun-lounger, sofa, day-bed or telescope mesh in Content (checked), so those pieces keep their assembled
construction, tightened as above.

What it builds (label prefix phsx_, folder City/Paradise/HotSprings; engine shapes, existing materials and
existing real meshes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to two hillside hot spring retreats, each on a coastal hill ring site found at run time. A retreat is a stepped
  terrace cut of five bands: the lodge terrace at the top, three raised thermal pools stepping down the slope (each a
  stone-ringed basin with a dark mineral liner, a warm underwater glow, open water, entry steps, a rock spring at the
  back spilling water in, soft layered steam, rim boulders and ferns), and a front view deck with a glass rail.
- The lodge: a stone-and-glass pavilion with a bar (stone counter, stools, lit back bar with bottles and a glow
  strip), two day beds, a lounge pair, a roof with skylights and a warm ceiling glow.
- The view deck: a long pergola over three curtained day beds, loungers, a brass telescope, festoon lights, lantern
  posts along the stone path, planter shrubs and palms, and the retreat's lit invented name on a stone blade at the
  view edge.
Where (found at run time, nothing guessed in advance): the coast-hill ring above the bay and the ship channel
(tower_city_bay.coast(), city_ocean.py). Channel-slope sites sit at 39/45 degrees off the channel centreline (outside
the lookouts' 27/33 band, job 373, and the cliff bars' 16/20/24 band, job 383); bay-ring sites sit at radii 640/700 m
(outside both jobs' 440-620 m band). Every candidate must pass, in order: not in the River Walk keep-out
(rw_keepout.py) at its centre or corners, outside the port search box, dry traced ground at every footprint sample
(never water or a roof-only void), walkable terrace steps between the bands, and a clear footprint for every band
(city_clear.Clearance). Blocked or unsuitable sites are skipped and logged; at most two retreats are built.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with phsx_, and nothing else. It never
  moves, hides, re-materials or deletes anything it did not make. Its "Removes" is nothing; it hides nothing.
- Every reused asset and material path is loaded and checked before anything is destroyed (RULES checklist item 8).
- Every band footprint is checked with city_clear.Clearance.is_clear before anything is placed for that site and
  claimed afterwards. Repeated parts are instanced (one ISM actor per part and material).
- The whole coast reach lies inside city_clear's bay-water plan rectangle, so the Clearance is made with
  allow_water=True (the par_hilltop_lookouts / par_cliff_bars precedent: the shore hills are dry land inside that
  rectangle). Dry-ground sampling at every footprint point is the real water guard.
- Units are centimetres, z is up. Deck heights come from traced ground only (`clear.ground`), never a guessed
  height. No people, no real brands, invented names only, no browns on furniture. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_hot_springs.py"
Log: par_hot_springs.txt next to this script. Safe to re-run: same sites, same pieces.
Model: SubQ Savant (job 395 original), Muse Ember 1.1 Free (job 442 photoreal pass)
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
import district_plan as DP  # noqa: E402 -- import-safe, no Unreal calls
import rw_keepout as RWK  # noqa: E402 -- import-safe: audits only as __main__

P = "phsx_"
FOLDER = "City/Paradise/HotSprings"

# ------------------------------------------------------------------ where: the coast-hill ring
HC = 40.0                     # ship-channel heading, degrees (city_ocean.py)
WATER_Z = -3750.0
CHANNEL_OFFS = (39.0, 45.0)    # deg off the channel centreline, each side: outside 373's 27/33 and 383's 16/20/24
CHANNEL_RADII = (44000.0, 48000.0, 52000.0, 56000.0, 60000.0, 64000.0, 68000.0, 72000.0)
BAY_HEADINGS = tuple(float(h) for h in range(-30, 181, 15))
BAY_RADII = (64000.0, 70000.0)  # outside both 373 and 383 (they stop at 62000)
CHANNEL_EXCL = 26.0            # deg around HC excluded on the bay spokes (12 cut + 10 falloff + margin)
PORT_BOX = DP.PORT_SEARCH
MAXB = 2                      # at most two retreats
MIN_SPACING = 15000.0          # cm between built retreat centres

# ------------------------------------------------------------------ the retreat's plan
LX0, LX1 = -1800.0, 1400.0     # footprint along the slope: -lx uphill (lodge), +lx downhill (view)
LY = 1300.0                   # footprint half-width along the contour
BANDS = ((-1800.0, -900.0), (-900.0, -300.0), (-300.0, 300.0), (300.0, 900.0), (900.0, 1400.0))
NB = len(BANDS)
NX, NY = 13, 7                # ground samples over the footprint
MAX_RANGE = 1500.0            # cm, total ground range under the retreat
MAX_BAND_SPREAD = 500.0       # cm, ground range across one band
STEP_MIN, STEP_MAX = 40.0, 380.0   # cm, deck drop from one band to the next
FOUND_BELOW = 180.0           # foundations start this far under the lowest ground of their band
PATH_LY = 1000.0              # the stone path down the slope, along the right side
STAIR_W = 280.0               # stair clear width
STEP_RUN = 28.0
CHECK_TOP = 1200.0           # cm above a deck checked/claimed: lodge roof, palms and festoon all fit

POOLS = (                     # band, pool centre ly, down-slope radius, along-terrace radius
    (1, -80.0, 200.0, 400.0),
    (2, 120.0, 210.0, 420.0),
    (3, -120.0, 195.0, 380.0),
)

NAMES = ["PUA KEA SPRINGS", "WAI OLA BATHS", "LEHUA WARM SPRINGS", "HALE OLA BATHS"]

# Existing materials only, first choice first. Every path below was checked under unreal/Content on this
# branch. A key with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "white": ["/Game/City/Plazas/M_PLZ_White", "/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
    "water": ["/Game/City/Plazas/M_PLZ_Water"],
    "steam": ["/Game/City/Plazas/M_PLZ_Jet"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle", "/Game/City/Storefronts/M_SF_Glass"],
    "leafpk": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane", "/Game/City/StreetLife/M_Lifex_LeafA"],
    "leafpk2": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"            # ~1 m strap-leaf shrub, pivot at the soil
ROUND_PLANTER = "/Game/City/StreetLife/SM_Lifex_RoundPlanter"  # foot at z 0, top z 50, r 61 at scale 1
LEAF_A = "/Game/Bay/ParkDetail/SM_ParkX_LeafA"         # ~100 cm ball of crossed leaf cards, centred
LEAF_B = "/Game/Bay/ParkDetail/SM_ParkX_LeafB"
TERRX_ROCKS = ["/Game/Bay/TerrainDetail/SM_Terrx_Rock1", "/Game/Bay/TerrainDetail/SM_Terrx_Rock2"]  # ~1 m lumpy rocks, centred
WALLX_STONES = ["/Game/Bay/SeawallDetail/SM_Wallx_Stone%d" % i for i in range(6)]  # ~1 m riprap stones, centred
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

M = {}
LOG = []
COUNT = {}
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
    """Existing materials only, first choice first. A key with nothing loadable stops the run before
    anything is destroyed (RULES checklist item 8)."""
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
    for path in (PALM, SHRUB, ROUND_PLANTER, LEAF_A, LEAF_B, TEXT_MAT) + tuple(TERRX_ROCKS) + tuple(WALLX_STONES):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required asset missing: {path}")
    log(f"materials: {len(M)} existing assets loaded, none created; required meshes and text material present")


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
    a.set_actor_label(P + label)      # first: a failure below still leaves a phsx_ actor to clean up next run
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged, or it warns
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "water", "bulb", "sign", "warm", "steam")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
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

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            ism_actor(f"{label}_{(mk or 'own')}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk is not None else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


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
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (down the slope, toward the view), ly left, z absolute. Parts take z0..z1."""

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

    def palm(self, label, lx, ly, z, s=0.9, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b._put(label, PALM, None, xform(x, y, z, self.yaw + yaw, 0.0, 0.0, s, s, s))
        bump("palms")

    def mesh(self, label, mesh, mk, lx, ly, zc, sx=1.0, sy=1.0, sz=1.0, yaw=0.0, pitch=0.0, roll=0.0):
        """One instance of a real mesh at (lx, ly, zc) in this frame; the mesh's own pivot applies."""
        x, y = self.world(lx, ly)
        self.b._put(label, mesh, mk, xform(x, y, zc, self.yaw + yaw, pitch, roll, sx, sy, sz))

    def shrub(self, label, lx, ly, z, s=0.75):
        """One real SM_ext_shrub at the soil (lx, ly, z); yaw is deterministic per spot."""
        yaw = float((int(lx * 7) + int(ly * 13)) % 360)
        self.mesh(label, SHRUB, None, lx, ly, z, s, s, s, yaw=yaw)
        bump("shrubs")

    def rock(self, label, mesh, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        """One real centred rock mesh (SM_Terrx_Rock / SM_Wallx_Stone) at (lx, ly, zc)."""
        self.mesh(label, mesh, mk, lx, ly, zc, sx, sy, sz, yaw=yaw, pitch=pitch, roll=roll)

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ sites
def candidates():
    """(x, y, yaw, label) for every retreat site: the channel slopes first, then the bay ring."""
    out = []
    ca, sa = math.cos(math.radians(HC)), math.sin(math.radians(HC))
    for r in CHANNEL_RADII:
        for side in (-1.0, 1.0):
            for doff in CHANNEL_OFFS:
                a = math.radians(HC + side * doff)
                x, y = r * math.cos(a), r * math.sin(a)
                yaw = math.degrees(math.atan2(sa * r - y, ca * r - x))    # face the channel water
                out.append((x, y, yaw, f"channel r{r:.0f} off{side * doff:+.0f}"))
    for r in BAY_RADII:
        for h in BAY_HEADINGS:
            if abs((h - HC + 180.0) % 360.0 - 180.0) < CHANNEL_EXCL:
                continue                                               # the shipping lane and the channel coves
            a = math.radians(h)
            x, y = r * math.cos(a), r * math.sin(a)
            yaw = math.degrees(math.atan2(-y, -x))                      # face the bay and the city
            out.append((x, y, yaw, f"bay head{h:+.0f} r{r:.0f}"))
    return out


def band_aabb(lx0, lx1, yaw):
    """Half extents (hx, hy) of the axis-aligned box round one rotated band rectangle."""
    pts = [rel(0.0, 0.0, yaw, lx, ly) for lx in (lx0, lx1) for ly in (-LY, LY)]
    return max(abs(p[0]) for p in pts), max(abs(p[1]) for p in pts)


def evaluate(clear, cand, centres):
    """Full site test for one candidate. Returns a plan dict, or None (the skip reason is logged)."""
    x, y, yaw, label = cand
    corners = [rel(x, y, yaw, lx, ly) for lx in (LX0, LX1) for ly in (-LY, LY)]
    for (cx, cy) in [(x, y)] + corners:
        if RWK.rw_keepout(cx, cy):
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the River Walk keep-out")
            return None
    if PORT_BOX[0] <= x <= PORT_BOX[1] and PORT_BOX[2] <= y <= PORT_BOX[3]:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the port search box")
        return None
    for (bx, by, bname) in centres:
        if math.hypot(x - bx, y - by) < MIN_SPACING:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): within {MIN_SPACING:.0f} cm of {bname}")
            return None
    zc = clear.ground(x, y)
    if zc is None or zc <= WATER_Z + 100.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): centre ground {zc} is water or no ground")
        return None
    band_zs = [[] for _ in range(NB)]
    zmin, zmax = None, None
    for i in range(NX):
        lx = LX0 + (LX1 - LX0) * i / (NX - 1.0)
        for j in range(NY):
            ly = -LY + 2.0 * LY * j / (NY - 1.0)
            sx, sy = rel(x, y, yaw, lx, ly)
            z = clear.ground(sx, sy)
            if z is None or z <= WATER_Z + 100.0:
                log(f"skip {label} at ({x:.0f}, {y:.0f}): sample ({lx:.0f}, {ly:.0f}) is water or no ground")
                return None
            for k, (blx0, blx1) in enumerate(BANDS):
                if blx0 - 1.0 <= lx <= blx1 + 1.0:
                    band_zs[k].append(z)
                    break
            zmin = z if zmin is None else min(zmin, z)
            zmax = z if zmax is None else max(zmax, z)
    if any(not zs for zs in band_zs):
        log(f"skip {label}: a band got no ground samples")
        return None
    band_min = [min(zs) for zs in band_zs]
    band_max = [max(zs) for zs in band_zs]
    if zmax - zmin > MAX_RANGE:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground range {zmax - zmin:.0f} cm over the retreat, too steep")
        return None
    for k in range(NB):
        if band_max[k] - band_min[k] > MAX_BAND_SPREAD:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): band {k} ground varies "
                f"{band_max[k] - band_min[k]:.0f} cm, too uneven to terrace")
            return None
    decks = [band_max[k] + 15.0 for k in range(NB)]
    for k in range(NB - 1):
        step = decks[k] - decks[k + 1]
        if not STEP_MIN <= step <= STEP_MAX:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): terrace step {k}->{k + 1} is {step:.0f} cm "
                f"(not {STEP_MIN:.0f}..{STEP_MAX:.0f}; the ground does not fall toward the view)")
            return None
    boxes = []
    for k, (lx0, lx1) in enumerate(BANDS):
        pad0 = 120.0 if k == 0 else 0.0       # the lodge roof overhangs the back edge a little
        hx, hy = band_aabb(lx0 - pad0, lx1, yaw)
        z0 = band_min[k] - 200.0
        z1 = decks[k] + CHECK_TOP
        if not clear.is_clear(x - hx, x + hx, y - hy, y + hy, z0, z1, 50.0,
                             what=f"{label} band {k} ({'lodge' if k == 0 else 'pool' if k < 4 else 'view'})"):
            return None
        boxes.append((x - hx, x + hx, y - hy, y + hy, z0, z1))
    return {"x": x, "y": y, "yaw": yaw, "label": label, "decks": decks, "band_min": band_min,
            "zc": zc, "zmin": zmin, "zmax": zmax, "boxes": boxes}


# ------------------------------------------------------------------ small builders
def ring_points(cx, cy, rx, ry, n):
    return [(cx + rx * math.cos(2.0 * math.pi * i / n), cy + ry * math.sin(2.0 * math.pi * i / n))
            for i in range(n)]


def glass_rail_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A frameless glass balustrade along local y at (lx): posts, a steel shoe and one glass
    panel per bay between the posts (photoreal pass: the old single 24.8 m pane read as one
    sheet; panels now butt the posts with a 1 cm shadow gap each side)."""
    n = max(1, int(round((ly1 - ly0) / step)))
    bay = (ly1 - ly0) / n
    for i in range(n + 1):
        ly = ly0 + bay * i
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 104.0, 8.0, 8.0)
        if i < n:
            f.box(f"{tag}_glass", "roofglass", lx, ly + bay / 2.0, ztop + 12.0, ztop + 102.0, 4.0, bay - 10.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))


def pergola(f, tag, cx, cy, w, d, ztop):
    """Dark posts (corners plus mid posts splitting the long beams into ~7 m bays:
    the old corner-only posts left a 21 m beam span), perimeter beams and open slats
    over a w (lx) x d (ly) area at (cx, cy)."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_post", "blackmetal", cx + sx * w / 2.0, cy + sy * d / 2.0,
                  ztop, ztop + 275.0, 14.0, 14.0)
        for sy in (-1.0, 1.0):       # mid posts at cy +- d/6: three equal bays along each long beam
            f.box(f"{tag}_post", "blackmetal", cx + sx * w / 2.0, cy + sy * d / 6.0,
                  ztop, ztop + 275.0, 14.0, 14.0)
    f.box(f"{tag}_beam_f", "blackmetal", cx + w / 2.0, cy, ztop + 275.0, ztop + 291.0, 12.0, d + 20.0)
    f.box(f"{tag}_beam_b", "blackmetal", cx - w / 2.0, cy, ztop + 275.0, ztop + 291.0, 12.0, d + 20.0)
    f.box(f"{tag}_beam_l", "blackmetal", cx, cy + d / 2.0, ztop + 275.0, ztop + 291.0, w - 12.0, 12.0)
    f.box(f"{tag}_beam_r", "blackmetal", cx, cy - d / 2.0, ztop + 275.0, ztop + 291.0, w - 12.0, 12.0)
    lx = cx - w / 2.0
    while lx <= cx + w / 2.0:
        f.box(f"{tag}_slat", "darkmetal", lx + 4.5, cy, ztop + 291.0, ztop + 299.0, 9.0, d + 20.0)
        lx += 42.0


def sofa(f, tag, lx, ly, ztop, yaw=0.0):
    """A two-seat lounge sofa with cream cushions and a navy throw pillow, facing local +x turned yaw."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_base", "blackmetal", 0.0, 0.0, ztop, ztop + 38.0, 80.0, 210.0)
    g.box(f"{tag}_back", "blackmetal", -37.0, 0.0, ztop + 38.0, ztop + 85.0, 14.0, 210.0)
    g.box(f"{tag}_arm_l", "blackmetal", 0.0, 101.0, ztop + 38.0, ztop + 62.0, 80.0, 12.0)
    g.box(f"{tag}_arm_r", "blackmetal", 0.0, -101.0, ztop + 38.0, ztop + 62.0, 80.0, 12.0)
    # two seat cushions with a shadow gap (photoreal pass: one 196 cm slab read as a block)
    g.box(f"{tag}_seat_l", "cream", 2.0, 49.0, ztop + 38.0, ztop + 54.0, 70.0, 94.0)
    g.box(f"{tag}_seat_r", "cream", 2.0, -49.0, ztop + 38.0, ztop + 54.0, 70.0, 94.0)
    # back cushions lean back: positive pitch tips the top toward -lx (the old -10 leaned them into the seat)
    g.box(f"{tag}_cush_l", "cream", -26.0, 50.0, ztop + 42.0, ztop + 78.0, 12.0, 88.0, pitch=10.0)
    g.box(f"{tag}_cush_r", "cream", -26.0, -50.0, ztop + 42.0, ztop + 78.0, 12.0, 88.0, pitch=10.0)
    g.box(f"{tag}_pillow", "navy", -20.0, 60.0, ztop + 54.0, ztop + 86.0, 16.0, 34.0, yaw=18.0)


def coffee_table(f, tag, lx, ly, ztop):
    f.box(f"{tag}_top", "stonelight", lx, ly, ztop + 38.0, ztop + 44.0, 110.0, 60.0)
    f.box(f"{tag}_shelf", "blackmetal", lx, ly, ztop + 12.0, ztop + 17.0, 92.0, 46.0)
    for sx in (-45.0, 45.0):
        for sy in (-22.0, 22.0):
            f.box(f"{tag}_leg", "blackmetal", lx + sx, ly + sy, ztop, ztop + 38.0, 5.0, 5.0)


def lounger(f, tag, lx, ly, ztop, yaw=0.0):
    """A sun lounger: cushion on a black frame with legs, backrest raised toward -lx."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_bed", "cream", 0.0, 0.0, ztop + 30.0, ztop + 44.0, 185.0, 70.0)
    g.box(f"{tag}_frame", "blackmetal", 0.0, 0.0, ztop + 21.0, ztop + 30.0, 178.0, 62.0)
    for sx in (-80.0, 80.0):
        for sy in (-26.0, 26.0):
            g.box(f"{tag}_leg", "blackmetal", sx, sy, ztop, ztop + 21.0, 6.0, 6.0)
    g.box(f"{tag}_rest", "cream", -72.0, 0.0, ztop + 44.0, ztop + 80.0, 60.0, 70.0, pitch=-28.0)
    g.box(f"{tag}_hinge", "blackmetal", -46.0, 0.0, ztop + 40.0, ztop + 52.0, 12.0, 62.0)


def side_table(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_top", "stonelight", lx, ly, ztop + 52.0, ztop + 58.0, 22.0)
    f.cyl(f"{tag}_collar", "blackmetal", lx, ly, ztop + 42.0, ztop + 52.0, 6.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, ztop, ztop + 52.0, 3.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 14.0)


def planter_shrub(f, tag, lx, ly, ztop, big=False):
    """The lathe-turned round planter (SM_Lifex_RoundPlanter: foot at z 0, rim top z 50, r 61 at
    scale 1, scaled to r) with a visible soil disc just under the rim and one real SM_ext_shrub.
    Photoreal pass: the old solid drum pot held four smooth ellipsoid blobs that read as balls."""
    r = 85.0 if big else 58.0
    rs = r / 61.0
    rim = 50.0 * rs
    f.mesh(f"{tag}_pot", ROUND_PLANTER, "planter", lx, ly, ztop, rs, rs, rs)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + rim - 6.0, ztop + rim - 2.0, r - 10.0)
    f.shrub(f"{tag}_shrub", lx, ly, ztop + rim - 6.0, 1.02 if big else 0.78)
    bump("planters")


def fern_cluster(f, tag, lx, ly, ztop, rng):
    """A fern clump: a low dark heart with three flattened SM_ParkX leaf-card clusters.
    Photoreal pass: the old six flattened leaf ellipsoids read as green discs."""
    f.ell(f"{tag}_heart", "soil", lx, ly, ztop + 7.0, 26.0, 26.0, 7.0)
    for k in range(3):
        mesh = LEAF_A if rng.random() < 0.5 else LEAF_B
        mk = "leafpk" if k % 2 == 0 else "leafpk2"
        s = rng.uniform(0.6, 0.78)
        f.mesh(f"{tag}_frond", mesh, mk, lx + rng.uniform(-20.0, 20.0), ly + rng.uniform(-20.0, 20.0),
               ztop + rng.uniform(13.0, 19.0), s, s * rng.uniform(0.9, 1.1), rng.uniform(0.26, 0.34),
               yaw=rng.uniform(0.0, 360.0))
    bump("ferns")


def palm_planter(f, tag, lx, ly, ztop):
    """A palm in the lathe-turned round planter scaled to r 95 (rim top z 78), soil just under
    the rim, the palm pivot sunk 2 cm into it; turn is deterministic per spot."""
    rs = 95.0 / 61.0
    f.mesh(f"{tag}_pot", ROUND_PLANTER, "planter", lx, ly, ztop, rs, rs, rs)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 72.0, ztop + 76.0, 87.0)
    f.palm(tag + "_palm", lx, ly, ztop + 74.0, 0.9, yaw=float((int(lx * 3) + int(ly * 7)) % 360))


def lantern(f, tag, lx, ly, ztop):
    """A slim path lantern: foot disc, dark post, collar, glass lamp box, warm core, dark cap."""
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 9.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop, ztop + 148.0, 4.0)
    f.cyl(f"{tag}_collar", "blackmetal", lx, ly, ztop + 138.0, ztop + 148.0, 6.5)
    f.box(f"{tag}_box", "glass", lx, ly, ztop + 148.0, ztop + 190.0, 20.0, 20.0)
    f.box(f"{tag}_core", "bulb", lx, ly, ztop + 152.0, ztop + 186.0, 11.0, 11.0)
    f.cyl(f"{tag}_cap", "blackmetal", lx, ly, ztop + 190.0, ztop + 198.0, 14.0)
    bump("lanterns")


def festoon(f, tag, corners, ztop):
    """Sagging lit wires between consecutive corners (a closed loop). The corners are the
    pergola posts and ztop is their beam underside (photoreal pass: the old free poles at
    deck+300 stood 1 m from the pergola posts with a glowing cube cap on each)."""
    for k in range(len(corners)):
        p0, p1 = corners[k], corners[(k + 1) % len(corners)]
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(4, int(span / 90.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 60.0 * 4.0 * t * (1.0 - t)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, ztop - sag)
            if prev is not None:
                mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
                ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                f.box(f"{tag}_wire", "blackmetal", mx, my, mz - 1.5, mz + 1.5, ln + 4.0, 2.0, yaw=ang)
            if 0 < i < n and i % 2 == 0:
                # globe bulb on the wire: centre 7 cm under it, top meets the wire
                # (the old cube bulb floated 2.5 cm clear under the wire)
                f.ell(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 7.0, 4.5, 4.5, 7.0)
            prev = p


def day_bed(f, tag, lx, ly, ztop, yaw=0.0):
    """A low stone day bed with a cream mattress, pillows and a curtained canopy, head at -lx."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_base", "darkstone", 0.0, 0.0, ztop, ztop + 26.0, 220.0, 170.0)
    g.box(f"{tag}_matt", "cream", 0.0, 0.0, ztop + 26.0, ztop + 44.0, 210.0, 160.0)
    g.box(f"{tag}_pillow_l", "cream", -80.0, 34.0, ztop + 44.0, ztop + 58.0, 32.0, 64.0)
    g.box(f"{tag}_pillow_r", "cream", -80.0, -34.0, ztop + 44.0, ztop + 58.0, 32.0, 64.0)
    g.box(f"{tag}_throw", "navy", 58.0, 0.0, ztop + 44.0, ztop + 47.0, 88.0, 150.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            g.cyl(f"{tag}_post", "blackmetal", sx * 106.0, sy * 81.0, ztop, ztop + 228.0, 3.5)
    g.box(f"{tag}_canopy", "cream", 0.0, 0.0, ztop + 228.0, ztop + 236.0, 232.0, 182.0)
    g.box(f"{tag}_curt_back", "cream", 110.0, 0.0, ztop + 40.0, ztop + 228.0, 3.0, 150.0)
    g.box(f"{tag}_curt_l", "cream", -30.0, 84.0, ztop + 120.0, ztop + 228.0, 140.0, 3.0)
    g.box(f"{tag}_curt_r", "cream", -30.0, -84.0, ztop + 120.0, ztop + 228.0, 140.0, 3.0)
    bump("day beds")


def steam(f, tag, lx, ly, ztop, rng, n=5, spread=(170.0, 190.0)):
    """Soft layered steam over hot water: flattened unlit puffs rising and spreading over the
    whole pool (photoreal pass: thinner, wider puffs spread pool-wide instead of one small
    cluster of thick discs in the middle)."""
    for k in range(n):
        z = ztop + 18.0 + k * rng.uniform(24.0, 34.0)
        r = rng.uniform(75.0, 125.0) * (1.0 - 0.09 * k)
        f.ell(f"{tag}_steam", "steam", lx + rng.uniform(-spread[0], spread[0]),
              ly + rng.uniform(-spread[1], spread[1]),
              z, r, r * rng.uniform(0.7, 1.0), rng.uniform(7.0, 14.0), yaw=rng.uniform(0.0, 360.0))
    bump("steam puffs", n)


def thermal_pool(f, tag, lx, ly, rx, ry, deck, rng, n=24):
    """A raised thermal basin on the terrace deck: stone ring wall and cap (24 butt-jointed
    segments; the old 12 left wedge gaps at the joints), real-mesh rim boulders on the cap,
    dark liner, warm glow, open water, entry steps, a rock spring spilling in, ferns and steam.
    Photoreal pass: the boulders and spring stack are the real SM_Terrx_Rock and SM_Wallx_Stone
    meshes instead of smooth stone ellipsoids."""
    pts = ring_points(lx, ly, rx, ry, n)
    for i in range(n):
        p0, p1 = pts[i], pts[(i + 1) % n]
        mx, my = (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        yaw = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        f.box(f"{tag}_ring", "darkstone", mx, my, deck, deck + 30.0, ln + 5.0, 55.0, yaw=yaw)
        f.box(f"{tag}_cap", "stonelight", mx, my, deck + 30.0, deck + 36.0, ln + 5.0, 72.0, yaw=yaw)
        if i % 2 == 0:      # a boulder at every second joint, as the old 12-segment ring had
            rz = rng.uniform(18.0, 30.0)
            f.rock(f"{tag}_rock", TERRX_ROCKS[rng.randrange(len(TERRX_ROCKS))], "stone",
                   p0[0], p0[1], deck + 36.0 + rz, rng.uniform(36.0, 60.0) / 50.0,
                   rng.uniform(36.0, 60.0) / 50.0, rz / 42.0,
                   yaw=rng.uniform(0.0, 360.0), pitch=rng.uniform(-8.0, 8.0), roll=rng.uniform(-8.0, 8.0))
    f.cyl(f"{tag}_liner", "darkstone", lx, ly, deck + 2.0, deck + 8.0, rx - 24.0, ry - 24.0)
    f.cyl(f"{tag}_glow", "glow", lx, ly, deck + 8.5, deck + 9.5, (rx - 24.0) * 0.55, (ry - 24.0) * 0.55)
    f.cyl(f"{tag}_water", "water", lx, ly, deck + 10.0, deck + 22.0, rx - 20.0, ry - 20.0)
    # two stone steps up to the rim on the down-slope side, seated 5 cm into the ring's outer
    # face so the straight step meets the curved ring at its ends instead of gapping
    for k in range(2):
        f.box(f"{tag}_step", "stonelight", lx + rx + 38.5 + k * 32.0, ly,
              deck, deck + 24.0 - k * 12.0, 32.0, 190.0)
    # the spring: a stack of real riprap stones at the back with a thin water sheet running in;
    # each stone is scaled a little proud so it nestles onto the one below instead of floating
    z = deck + 36.0
    for k, r in enumerate((52.0, 36.0, 23.0)):
        rz = r * 0.5
        f.rock(f"{tag}_spring", WALLX_STONES[rng.randrange(len(WALLX_STONES))], "darkstone",
               lx - rx + 12.0 + k * 8.0, ly, z + rz, r / 50.0, r * 0.8 / 50.0, r / 70.0,
               yaw=rng.uniform(0.0, 360.0), pitch=rng.uniform(-8.0, 8.0), roll=rng.uniform(-8.0, 8.0))
        z += 2.0 * rz
    f.box(f"{tag}_trickle", "water", lx - rx + 30.0, ly, deck + 21.0, deck + 120.0, 8.0, 54.0)
    f.ell(f"{tag}_foam", "white", lx - rx + 34.0, ly, deck + 23.0, 30.0, 34.0, 5.0)
    for k, dy in enumerate((ry + 90.0, -(ry + 90.0))):
        fern_cluster(f, f"{tag}_f{k}", lx + 20.0 - k * 40.0, ly + dy, deck, rng)
    steam(f, tag, lx, ly, deck + 22.0, rng, 5, spread=(rx * 0.45, ry * 0.45))
    bump("thermal pools")


def cascade(f, tag, lx0, lx1, z_hi, z_lo, ly):
    """A stone rill carrying water from a pool rim to the terrace edge, then a sheet falling to the
    deck below with foam at its foot. lx0 is the pool rim, lx1 the terrace boundary."""
    f.box(f"{tag}_rill", "water", (lx0 + lx1) / 2.0, ly, z_hi + 12.0, z_hi + 20.0, lx1 - lx0, 54.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_rill_wall", "stone", (lx0 + lx1) / 2.0, ly + s * 32.0, z_hi, z_hi + 22.0,
              lx1 - lx0, 10.0)
    f.box(f"{tag}_sheet", "water", lx1 + 5.0, ly, z_lo + 6.0, z_hi + 21.0, 10.0, 60.0)
    f.ell(f"{tag}_foam", "white", lx1 + 12.0, ly, z_lo + 7.0, 38.0, 50.0, 6.0)
    bump("cascades")


# ------------------------------------------------------------------ the retreat
def pavers(f, tag, lx0, lx1, ly0, ly1, deck, skip=()):
    """The terrace paving: a 110 cm module with 2 cm joints, granite on the path line, skipped where
    a stair sits. Top at deck."""
    nx = max(1, int(round((lx1 - lx0) / 110.0)))
    ny = max(1, int(round((ly1 - ly0) / 110.0)))
    pw, pd = (lx1 - lx0) / nx, (ly1 - ly0) / ny
    laid = 0
    for i in range(nx):
        cx = lx0 + (i + 0.5) * pw
        for j in range(ny):
            cy = ly0 + (j + 0.5) * pd
            if any(sx0 <= cx <= sx1 and sy0 <= cy <= sy1 for (sx0, sx1, sy0, sy1) in skip):
                continue
            mk = "granite" if abs(cy - PATH_LY) < 110.0 else "stonelight"
            f.boxc(f"{tag}_paver", mk, cx, cy, deck - 2.5, pw - 2.0, pd - 2.0, 5.0)
            laid += 1
    bump("pavers", laid)


def wall_blocks(f, tag, fixed, a, b_, axis, z_bot, z_top, thick=120.0):
    """One thick retaining wall as ashlar courses (~170 x 65 cm blocks, 2 cm joints,
    running bond offset half a block on alternate courses, coursed down from z_top). axis 'y'
    runs along ly at lx=fixed; axis 'x' runs along lx at ly=fixed. Photoreal pass: the old
    single cubes per wall stretched the stone texture over whole metres and overlapped at the
    corners; blocks now butt at the corners (the caller stops each run at the next wall's face).
    One block in nine is darkstone, hashed by course/block so the variation never checkerboards."""
    courses = []
    zt = z_top
    while zt > z_bot + 0.5:
        zb = max(z_bot, zt - 65.0)
        courses.append((zb, zt))
        zt = zb
    for ci, (zb, zt) in enumerate(courses):
        segs = []
        start = a - (85.0 if ci % 2 else 0.0)
        while start < b_ - 0.5:
            end = min(b_, start + 170.0)
            lo, hi = max(a, start), min(b_, end)
            if hi - lo > 4.0:
                segs.append([lo, hi])
            start = end
        if len(segs) > 1 and segs[0][1] - segs[0][0] < 30.0:      # no sliver blocks at the run ends
            segs[1][0] = segs[0][0]
            segs.pop(0)
        if len(segs) > 1 and segs[-1][1] - segs[-1][0] < 30.0:
            segs[-2][1] = segs[-1][1]
            segs.pop()
        for bi, (lo, hi) in enumerate(segs):
            mk = "darkstone" if (bi * 7 + ci * 13) % 9 == 4 else "stone"
            mid, ln = (lo + hi) / 2.0, hi - lo - 2.0
            if axis == "y":
                f.box(f"{tag}_block", mk, fixed, mid, zb + 1.0, zt - 1.0 if zt < z_top else zt, thick, ln)
            else:
                f.box(f"{tag}_block", mk, mid, fixed, zb + 1.0, zt - 1.0 if zt < z_top else zt, ln, thick)


def band_shell(f, tag, lx0, lx1, deck, gmin, stair_gap=None):
    """Slab, ashlar retaining walls and the segmented granite lip for one terrace band. The front
    wall keeps a gap for the stairs. Walls butt at the corners: the front (and back, on the first
    band) run the full width, the side walls stop at their faces."""
    cx = (lx0 + lx1) / 2.0
    f.box(f"{tag}_slab", "concrete", cx, 0.0, deck - 45.0, deck - 5.0, lx1 - lx0 - 2.0, 2.0 * LY - 2.0)
    z_bot, z_top = gmin - FOUND_BELOW, deck - 5.0
    runs = [(-LY, LY)] if stair_gap is None else [(-LY, stair_gap[0]), (stair_gap[1], LY)]
    for (a, b_) in runs:
        wall_blocks(f, f"{tag}_front", lx1 - 60.0, a, b_, "y", z_bot, z_top)
    x_start = lx0 + 120.0 if lx0 <= LX0 + 1.0 else lx0
    for s in (1.0, -1.0):
        wall_blocks(f, f"{tag}_side", s * (LY - 60.0), x_start, lx1 - 120.0, "x", z_bot, z_top)
    if lx0 <= LX0 + 1.0:
        wall_blocks(f, f"{tag}_back", lx0 + 60.0, -LY, LY, "y", z_bot, z_top)
    ly = -LY + 60.0
    while ly < LY - 60.0:       # the granite lip as ~170 cm coping blocks with 2 cm joints
        hi = min(LY - 60.0, ly + 170.0)
        f.box(f"{tag}_lip", "granite", lx1 - 20.0, (ly + hi) / 2.0, deck - 5.0, deck + 2.0, 40.0, hi - ly - 2.0)
        ly = hi
    bump("terrace bands")


def stair_count(drop, room):
    """Steps in a run of drop cm descending into a band room cm deep: never overruns the band."""
    n = max(2, int(round(drop / 20.0)))
    return max(2, min(n, int((room - 140.0) / STEP_RUN)))


def stairs(f, tag, boundary, z_hi, z_lo, ly, room):
    """Stone steps from the upper deck (at boundary) down into the lower deck, cheeks on both
    sides and a steel handrail on each cheek (photoreal pass). The rail tube lies along the
    nosing line raised 88 cm: pitch 90-a tips its z axis to descend toward +lx at angle a,
    the same convention as the telescope rod. Posts stand on their tread's cheek top
    (tread top + 26) and embed into the tube. room is how deep the lower band is."""
    drop = z_hi - z_lo
    n = stair_count(drop, room)
    rise = drop / (n + 1.0)
    run = n * STEP_RUN
    for i in range(n):
        top = z_hi - (i + 1) * rise
        lx = boundary + (i + 0.5) * STEP_RUN
        f.box(f"{tag}_tread", "stonelight", lx, ly, z_lo - 80.0, top, STEP_RUN, STAIR_W)
        for s in (1.0, -1.0):
            f.box(f"{tag}_cheek", "stone", lx, ly + s * (STAIR_W / 2.0 + 8.0), z_lo - 80.0,
                  top + 26.0, STEP_RUN, 16.0)
    ang = math.degrees(math.atan2(drop, run))
    for s in (1.0, -1.0):
        sly = ly + s * (STAIR_W / 2.0 + 8.0)
        f.rod(f"{tag}_rail", "steel", boundary + run / 2.0, sly, (z_hi + z_lo) / 2.0 + 88.0,
              math.hypot(run, drop) + 16.0, 3.5, pitch=90.0 - ang)
        for t in (0.03, 0.5, 0.97):
            plx = boundary + t * run
            i = min(n - 1, max(0, int((plx - boundary) / STEP_RUN)))
            cheek_top = z_hi - (i + 1) * rise + 24.0
            rail_z = z_hi - drop * t + 88.0
            f.cyl(f"{tag}_railpost", "steel", plx, sly, cheek_top, rail_z + 2.0, 3.0)
    bump("stairs")


def build_lodge(f, tag, deck):
    """A stone-and-glass lodge pavilion: bar with a lit back bar, two day beds, a lounge pair, skylit roof."""
    lx0, lx1 = -1760.0, -960.0
    ly0, ly1 = -850.0, 850.0
    cx, cy = (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0
    H = 320.0
    f.box(f"{tag}_floor", "granite", cx, cy, deck - 2.0, deck + 3.0, lx1 - lx0 + 60.0, ly1 - ly0 + 60.0)
    ly = ly0                       # back wall as 170 cm stone panels (one slab stretched its texture)
    while ly < ly1:
        hi = min(ly1, ly + 170.0)
        f.box(f"{tag}_back", "stone", lx0, (ly + hi) / 2.0, deck + 3.0, deck + H, 30.0, hi - ly - 2.0)
        ly = hi
    for s in (1.0, -1.0):
        wall_blocks(f, f"{tag}_wain", s * (ly1 - 15.0), lx0, lx1, "x", deck + 3.0, deck + 90.0, thick=30.0)
        # glass now runs to deck+H-8, meeting the fascia (photoreal pass: it stopped at +290,
        # leaving a 22 cm open slot under the roof all round); sill/head rails frame it
        f.box(f"{tag}_glass", "glass", cx, s * (ly1 - 15.0), deck + 92.0, deck + H - 8.0,
              lx1 - lx0 - 40.0, 5.0)
        f.box(f"{tag}_sill", "blackmetal", cx, s * (ly1 - 15.0), deck + 88.0, deck + 96.0,
              lx1 - lx0 - 40.0, 14.0)
        f.box(f"{tag}_head", "blackmetal", cx, s * (ly1 - 15.0), deck + H - 16.0, deck + H - 8.0,
              lx1 - lx0 - 40.0, 14.0)
        for i in range(5):
            lx = lx0 + 20.0 + i * (lx1 - lx0 - 40.0) / 4.0
            f.box(f"{tag}_mull", "blackmetal", lx, s * (ly1 - 15.0), deck + 88.0, deck + H - 4.0, 9.0, 14.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_pier", "stone", lx1, s * (ly1 - 40.0), deck + 3.0, deck + H, 40.0, 80.0)
    f.box(f"{tag}_front_l", "glass", lx1, -525.0, deck + 92.0, deck + H - 8.0, 5.0, 490.0)
    f.box(f"{tag}_front_r", "glass", lx1, 525.0, deck + 92.0, deck + H - 8.0, 5.0, 490.0)
    f.box(f"{tag}_front_head", "blackmetal", lx1, 0.0, deck + H - 16.0, deck + H - 8.0, 14.0, ly1 - ly0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_front_sill", "blackmetal", lx1, s * 525.0, deck + 88.0, deck + 96.0, 14.0, 490.0)
        for off in (-122.0, 122.0):
            f.box(f"{tag}_front_mull", "blackmetal", lx1, s * 525.0 + off, deck + 88.0, deck + H - 4.0, 14.0, 9.0)
    f.box(f"{tag}_roof", "darkmetal", cx, cy, deck + H, deck + H + 22.0, lx1 - lx0 + 180.0, ly1 - ly0 + 180.0)
    f.box(f"{tag}_fascia", "blackmetal", cx, cy, deck + H - 8.0, deck + H, lx1 - lx0 + 190.0, ly1 - ly0 + 190.0)
    for i in range(4):
        lx = lx0 + 60.0 + i * (lx1 - lx0 - 120.0) / 3.0
        f.box(f"{tag}_beam", "darkmetal", lx, cy, deck + H - 22.0, deck + H, 16.0, ly1 - ly0)
    # seated on the beam undersides at deck+H-22 (photoreal pass: it hung 6 cm clear of them)
    f.box(f"{tag}_glow", "bulb", cx, 0.0, deck + H - 28.0, deck + H - 22.0, lx1 - lx0 - 80.0, 8.0)
    for i in range(3):
        f.box(f"{tag}_skycblock", "blackmetal", lx0 + 160.0 + i * 220.0, cy, deck + H + 22.0, deck + H + 28.0,
              170.0, 920.0)
        f.box(f"{tag}_sky", "roofglass", lx0 + 160.0 + i * 220.0, cy, deck + H + 28.0, deck + H + 31.0,
              150.0, 900.0)
    # the bar, left of the room
    bx, by = -1470.0, -430.0
    f.box(f"{tag}_bar", "blackmetal", bx, by, deck + 3.0, deck + 104.0, 90.0, 520.0)
    f.box(f"{tag}_bartop", "stonelight", bx, by, deck + 104.0, deck + 112.0, 110.0, 540.0)
    f.box(f"{tag}_barglow", "bulb", bx + 46.0, by, deck + 16.0, deck + 24.0, 4.0, 470.0)
    # brass foot rail on the customer side, bracketed off the counter front
    f.rod(f"{tag}_footrail", "brass", bx + 85.0, by, deck + 32.0, 440.0, 3.0, roll=90.0)
    for off in (-180.0, 0.0, 180.0):
        f.box(f"{tag}_footbrk", "blackmetal", bx + 63.0, by + off, deck + 29.0, deck + 35.0, 40.0, 4.0)
    for j in range(4):
        sy = by - 195.0 + j * 130.0
        f.cyl(f"{tag}_stool", "cream", bx + 130.0, sy, deck + 72.0, deck + 80.0, 21.0)
        f.cyl(f"{tag}_stoolring", "blackmetal", bx + 130.0, sy, deck + 24.0, deck + 27.0, 16.0)
        f.cyl(f"{tag}_stoolp", "blackmetal", bx + 130.0, sy, deck + 12.0, deck + 72.0, 3.5)
        f.cyl(f"{tag}_stoolf", "blackmetal", bx + 130.0, sy, deck + 3.0, deck + 12.0, 19.0)
    f.box(f"{tag}_bbback", "darkstone", -1712.0, by, deck + 3.0, deck + 240.0, 8.0, 460.0)
    for z in (deck + 70.0, deck + 120.0, deck + 170.0):
        f.box(f"{tag}_bbshelf", "stonelight", -1690.0, by, z, z + 5.0, 36.0, 400.0)
        for j in range(8):
            mk = ("bottle", "warm", "glass")[j % 3]
            f.cyl(f"{tag}_bottle", mk, -1690.0, by - 160.0 + j * 46.0, z + 5.0, z + 34.0, 5.0)
            f.cyl(f"{tag}_bottle", mk, -1690.0, by - 160.0 + j * 46.0, z + 34.0, z + 43.0, 2.2)
    # seated on the back panel face (photoreal pass: it floated 17 cm in front of it)
    f.box(f"{tag}_bbglow", "glow", -1704.0, by, deck + 228.0, deck + 234.0, 6.0, 400.0)
    # two day beds on the right, under the roof
    day_bed(f, tag + "_db1", -1400.0, 380.0, deck + 3.0, yaw=90.0)
    day_bed(f, tag + "_db2", -1400.0, 700.0, deck + 3.0, yaw=90.0)
    # a small lounge pair facing across their table
    sofa(f, tag + "_sofa_a", -1120.0, -180.0, deck + 3.0, yaw=90.0)
    coffee_table(f, tag, -1120.0, 20.0, deck + 3.0)
    sofa(f, tag + "_sofa_b", -1120.0, 220.0, deck + 3.0, yaw=-90.0)
    # pilasters and a lit art panel break up the long back wall
    for i in range(7):
        ly = ly0 + 90.0 + i * (ly1 - ly0 - 180.0) / 6.0
        f.box(f"{tag}_pilaster", "limestone", lx0 + 25.0, ly, deck + 3.0, deck + H, 20.0, 40.0)
    f.box(f"{tag}_artframe", "brass", -1742.0, 127.0, deck + 112.0, deck + 218.0, 8.0, 196.0)
    f.box(f"{tag}_art", "glow", -1737.0, 127.0, deck + 120.0, deck + 210.0, 6.0, 180.0)
    bump("lodges")


def build_view_deck(f, tag, deck, rng, name):
    """The front deck: glass rail, a long pergola over three curtained day beds, loungers, telescope, lights."""
    glass_rail_y(f, tag + "_rail", LX1 - 20.0, -LY + 60.0, LY - 60.0, deck)
    pergola(f, tag + "_pg", 1150.0, 0.0, 420.0, 2100.0, deck)
    for i, ly in enumerate((-650.0, 0.0, 650.0)):
        day_bed(f, f"{tag}_db{i}", 1150.0, ly, deck, yaw=0.0)
    for i, ly in enumerate((-900.0, 900.0)):
        lounger(f, f"{tag}_lg{i}", 1100.0, ly, deck)
        side_table(f, f"{tag}_st{i}", 1000.0, ly + 160.0, deck)
    f.cyl(f"{tag}_scope_foot", "blackmetal", 980.0, 1120.0, deck, deck + 8.0, 24.0)
    f.cyl(f"{tag}_scope_post", "blackmetal", 980.0, 1120.0, deck + 8.0, deck + 142.0, 4.0)
    f.box(f"{tag}_scope_head", "blackmetal", 980.0, 1120.0, deck + 142.0, deck + 154.0, 14.0, 14.0)
    # pitch -32: the tube's +z end rises toward +lx (the view), eyepiece low at the viewer
    # side (photoreal pass: at +32 the high end pointed back at the viewer and the objective
    # dipped toward the sea), following the par_lighthouse telescope convention
    s32, c32 = math.sin(math.radians(32.0)), math.cos(math.radians(32.0))
    f.rod(f"{tag}_scope_tube", "brass", 980.0, 1120.0, deck + 150.0, 70.0, 9.0, pitch=-32.0)
    f.rod(f"{tag}_scope_eye", "blackmetal", 980.0 - 40.0 * s32, 1120.0, deck + 150.0 - 40.0 * c32,
          12.0, 3.5, pitch=-32.0)
    f.rod(f"{tag}_scope_rim", "blackmetal", 980.0 + 37.0 * s32, 1120.0, deck + 150.0 + 37.0 * c32,
          5.0, 10.5, pitch=-32.0)
    # festoon loop hung between the pergola corner posts at their beam underside (deck+275)
    festoon(f, tag + "_fest", [(940.0, -1050.0), (940.0, 1050.0), (1360.0, 1050.0), (1360.0, -1050.0)], deck + 275.0)
    # moved in from (1200, +-1150): the pots straddled the side wall top and front lip there
    planter_shrub(f, tag + "_pv1", 1150.0, -1050.0, deck, big=True)
    planter_shrub(f, tag + "_pv2", 1150.0, 1050.0, deck)
    # the retreat's name on a stone blade at the view edge, lit out over the bay; lettering at
    # 36 cm seated 2 cm off the face so the longest name fits the 420 cm blade
    wall_blocks(f, f"{tag}sign_wall", 1330.0, -810.0, -390.0, "y", deck, deck + 225.0, thick=22.0)
    f.text(f"{tag}sign", name, 1343.0, -600.0, deck + 130.0, 36.0, (255, 214, 160))


def build_site(b, plan, tag, name, rng):
    """Queue one whole retreat for a passed plan. Nothing is spawned until Batch.flush()."""
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    decks = plan["decks"]
    runs = []
    for k in range(NB - 1):
        room = BANDS[k + 1][1] - BANDS[k + 1][0]
        runs.append((BANDS[k][1], stair_count(decks[k] - decks[k + 1], room) * STEP_RUN))
    skips = [[] for _ in range(NB)]
    for k, (boundary, run) in enumerate(runs):
        skips[k + 1].append((boundary - 10.0, boundary + run + 20.0,
                             PATH_LY - STAIR_W / 2.0 - 40.0, PATH_LY + STAIR_W / 2.0 + 40.0))
    for k, (lx0, lx1) in enumerate(BANDS):
        gap = (PATH_LY - STAIR_W / 2.0 - 30.0, PATH_LY + STAIR_W / 2.0 + 30.0) if k < NB - 1 else None
        band_shell(f, f"{tag}b{k}", lx0, lx1, decks[k], plan["band_min"][k], stair_gap=gap)
        pavers(f, f"{tag}b{k}", lx0 + 15.0, lx1 - 42.0, -LY + 30.0, LY - 30.0, decks[k], skips[k])
        if k < NB - 1:
            room = BANDS[k + 1][1] - BANDS[k + 1][0]
            stairs(f, f"{tag}b{k}", lx1, decks[k], decks[k + 1], PATH_LY, room)
        if k:
            lantern(f, f"{tag}ln{k}", lx1 - 120.0, PATH_LY - 240.0, decks[k])
    lantern(f, f"{tag}ln0", -1650.0, 1050.0, decks[0])   # in from ly 1190: the post stood in the side wall
    # the three thermal pools, one per middle band, each with a rill and cascade over the terrace below
    for i, (band, ly, rx, ry) in enumerate(POOLS):
        deck = decks[band]
        thermal_pool(f, f"{tag}p{i}", (BANDS[band][0] + BANDS[band][1]) / 2.0, ly, rx, ry, deck, rng)
        if i < len(POOLS) - 1:
            nb = POOLS[i + 1][0]
            plx = (BANDS[band][0] + BANDS[band][1]) / 2.0
            cascade(f, f"{tag}cs{i}", plx + rx * 0.9, BANDS[band][1], deck, decks[nb], ly - 150.0)
    build_lodge(f, tag + "lodge_", decks[0])
    build_view_deck(f, tag + "view_", decks[4], rng, name)
    # planting and side dressing on the pool bands, band-relative. Photoreal pass fix: the old
    # loop used fixed local x on every band, so the k=1 set floated over bands 2/3, the k=3 set
    # sank into band 2, the lounger straddled the band 2/3 boundary and the palm pot straddled
    # the side wall; every piece now sits wholly inside its own band, clear of pool, stair
    # (ly 860..1140 from each band's top edge) and walls. Offsets keep the old k=2 layout's
    # intent (planters south-west/south-east, fern north-west, palm south-west corner, a
    # lounger pair north-east of the pool).
    for k in (1, 2, 3):
        deck = decks[k]
        c = (BANDS[k][0] + BANDS[k][1]) / 2.0
        planter_shrub(f, f"{tag}pl{k}a", c + 40.0, -950.0, deck, big=True)
        planter_shrub(f, f"{tag}pl{k}b", c + 180.0, -720.0, deck)
        fern_cluster(f, f"{tag}fn{k}", c - 220.0, 650.0, deck, rng)
        palm_planter(f, f"{tag}pm{k}", c - 180.0, -1050.0, deck)
        lounger(f, f"{tag}lg{k}", c + 170.0, 720.0, deck)
        side_table(f, f"{tag}st{k}", c + 170.0, 777.0, deck)
    # band 0 corner dressing, inside the band and clear of the lodge floor (ly +-880) and walls:
    # the old spots straddled the front/side walls (palm) or stood in band 1 on the lodge deck (planter)
    palm_planter(f, f"{tag}pm0", -1150.0, -1020.0, decks[0])
    planter_shrub(f, f"{tag}pl0", -1150.0, 1080.0, decks[0], big=True)
    # warm night light, no shadows
    f.light(f"{tag}lt_lodge", -1200.0, -100.0, decks[0] + 280.0, 1800.0, 2800.0)
    f.light(f"{tag}lt_bar", -1450.0, -430.0, decks[0] + 210.0, 900.0, 1500.0)
    for i, (band, ly, rx, ry) in enumerate(POOLS):
        f.light(f"{tag}lt_p{i}", (BANDS[band][0] + BANDS[band][1]) / 2.0, ly, decks[band] + 180.0,
                1200.0, 2200.0)
    f.light(f"{tag}lt_view", 1150.0, 0.0, decks[4] + 260.0, 1400.0, 2400.0)
    f.light(f"{tag}lt_path", -300.0, PATH_LY, decks[2] + 220.0, 700.0, 1400.0)


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole coast reach sits inside city_clear's bay-water plan rectangle, so allow_water=True (the
    # par_hilltop_lookouts / par_cliff_bars precedent). Dry-ground sampling at every footprint point is
    # the real water guard; see evaluate().
    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    b = Batch()
    built = 0
    centres = []
    cands = candidates()
    log(f"candidates: {len(cands)} coast-hill sites")
    for cand in cands:
        if built >= MAXB:
            break
        plan = evaluate(clear, cand, centres)
        if plan is None:
            continue
        tag = f"s{built:02d}_"
        name = NAMES[built % len(NAMES)]
        rng = random.Random(395 + built)
        build_site(b, plan, tag, name, rng)
        for (x0, x1, y0, y1, z0, z1) in plan["boxes"]:
            clear.claim(x0, x1, y0, y1, z0, z1)
        centres.append((plan["x"], plan["y"], name))
        built += 1
        bump("retreats")
        log(f"built {name} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg ({plan['label']}; "
            f"ground {plan['zmin']:.0f}..{plan['zmax']:.0f}, decks " +
            "/".join(f"{d:.0f}" for d in plan["decks"]) + ")")
    b.flush()
    log(f"done: {built} hot spring retreats, {COUNT}")
    if not built:
        log("WARNING: no coast-hill site passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_HOT_SPRINGS DONE")
