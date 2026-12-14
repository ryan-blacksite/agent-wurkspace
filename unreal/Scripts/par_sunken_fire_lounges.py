"""par_sunken_fire_lounges: sunken plaza lounges with fire pits, curved sofas and a bar kiosk.

SWARM.md job table, row 1047, word for word:
"| 1047 | `par_sunken_fire_lounges` | Sunken fire lounges: sunken plaza lounges with fire pits, curved "
"sofas and a bar kiosk | `psflx_` | `City/Paradise/SunkenFireLounges` |  | open |"

Governing rules (the paradise layer rules that bind every add-only hangout job: own prefix and
folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log
where that finds nothing usable, invented names, no people, no real brands, no browns on
furniture, never Ryan's tower, never inside another job's footprint or the River Walk keep-out,
clear of every road and boat lane). Every RULES.md pass holds. No final pass.

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places
to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas + Miami +
bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and enjoy the
ambiance of that place while talking to others. This is a virtual world!"

What it builds (label prefix psflx_, folder City/Paradise/SunkenFireLounges; engine shapes and
existing project materials and meshes only - no new assets are created, nothing is hidden, and the
only actors ever destroyed are psflx_* from a previous run of this script): up to 3 sunken plaza
lounges, one per block, at least 90 m apart, each an invented named place ("THE EMBER PIT",
"HALO FIRE LOUNGE", "COVE & EMBER"). Each place is one designed composition on a stone deck
(40 m x 28 m, individual pavers with joints round the sunken bowl, a dark cap course, a plinth
buried under the lowest traced ground, a glowing inlay line round the deck edge):
- the sunken bowl: a 20 m x 13 m seating pit sunk 90 cm below the deck, entered by stone steps
  (4 treads, 18 cm risers) through gaps in the east rim from the entry path and in the west rim
  from the bar deck; dark retaining linings inside the pit walls, a low stone seat wall with
  pale caps and a warm glow line under the cap on all four sides (gapped at the two step entries);
- the fire pit at the centre of the bowl floor: a dark steel plate sunk into the floor, a
  charcoal bed and ash disc, a sixteen-segment steel liner ring, a ring of twelve individual
  rounded stones and an outer pebble ring, three stacked crossed charred logs with glowing ends,
  emissive embers and three still flame cones, and a steel sand bucket beside the ring;
- two curved sofas facing the fire across it: each sofa is a 9-module arc (modules butted along
  a 420 cm radius, 120 degrees of arc) of charcoal frame, cream seat and back cushions, end
  arms on the two gap ends and alternating teal and navy throw pillows, with a 60-degree entry
  gap at the east end and a 60-degree gap at the west end toward the bar steps. Round side
  tables with a bottle stand at the four sofa-end corners of the bowl;
- the bar kiosk on the raised west deck, front facing east over the lounge: four black posts on
  foot discs, a dark-stone counter front under a granite top with brass trim, a warm glow strip
  under the top lip and a brass foot rail on brackets, three stools on the deck in front of it,
  a back bar with two lit bottle shelves, a flat roof on beams with a raised cap, pendant globes
  over the counter, a lit invented-name board on the front fascia, and on the top an ice bucket
  with a bottle, bottles, glasses, a brass fruit bowl, a shaker and a till facing the bartender;
- deck dressing: palm planters at the four deck corners, shrub planters flanking the east entry
  path and the kiosk, four festoon poles with sagging lit strings round the deck, light bollards
  at the entry path and the west corners, a pale entry band from the east deck edge to the pit
  steps, and a low entrance sign on stone piers with the place's invented name. Three shadowless
  point lights per place (orange at the fire, warm over the bowl, warm under the kiosk roof),
  twelve lights in the whole job at most; the rest of the night glow is emissive.
Repeated parts are instanced (one ISM actor per part, material and place; each place builds
into its own batch and is flushed only once it built whole). No people, no real brands, no
browns on furniture. Names are invented.

Where (found at run time, nothing guessed in advance): park-rich outskirts district blocks -
gardens, wellness, resort, campus, lakeside, uptown, neighborhoods
(district_plan.theme_blocks) - tried in that order, blocks nearest each district centre first,
candidate centres centre-out on a 1200 cm grid inside the block (the site always stays at least
15 m inside the block line, so never on a street, sidewalk or crossing), yaw facing the district
centre (cardinal). One lounge per block, at least 90 m from one already built this run. Every
candidate must pass, in order: River Walk keep-out clear at centre and footprint corners; dry
traced land (never bay water, never no ground) on a 7 x 5 grid over the deck with at most
200 cm of spread; and a clear `city_clear.Clearance` box from below the plinth to 10 m over the
deck (the palms and festoon poles included), which is then claimed. city_clear is the real guard
against every earlier job's pieces: a spot taken by an earlier plaza, hotel or pool fails
clearance and is skipped. Anything failing is skipped and logged, and the run ends cleanly with
whatever fit.

Safety: every reused asset path is loaded and checked before anything is destroyed, so a missing
asset stops the run with the previous build intact. Nothing existing is moved, rotated,
rescaled, re-materialled, hidden or removed; this job hides nothing.

Run in the live editor (PC session only):
    py "Scripts/par_sunken_fire_lounges.py"
Log: par_sunken_fire_lounges.txt next to this script. Reaching the same sites on a re-run is by
design: only psflx_* actors are destroyed at the start, then the same pieces rebuild.
Units are centimetres, z is up. Deck top is local z 0 in every Frame below; the bowl floor is -90.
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
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402 -- import-safe, no Unreal calls
import outskirts_plan as OP  # noqa: E402 -- import-safe, no Unreal calls

try:
    import rw_keepout as RWK  # noqa: E402 -- import-safe
except Exception:  # noqa: BLE001
    RWK = None

P = "psflx_"
FOLDER = "City/Paradise/SunkenFireLounges"

LX0, LX1 = -2000.0, 2000.0      # deck footprint along lx (+lx = entry end)
LYH = 1400.0                    # deck half-width along ly
HOLE_LX, HOLE_LY = 1000.0, 650.0        # sunken bowl half extents (deck hole faces)
PIT_FLOOR = -90.0               # bowl floor top, local z (deck top is 0)
SOFA_R = 420.0                  # curved-sofa arc radius about the fire pit
FLAT_TOL = 200.0                # max traced ground spread under a site, cm
WATER_TOL = 5.0
WANT = 3
MIN_SPACING = 9000.0            # cm between built place centres
CLAIM_TOP = 1000.0              # claim/check this far over the deck (palms, festoon poles)
DECK_STEP = 12.0                # deck top sits this far over the highest sampled ground
FOUND_BELOW = 150.0             # plinth starts this far under the lowest sampled ground
MAX_LIGHTS = 12
DISTRICT_ORDER = ("gardens", "wellness", "resort", "campus", "lakeside", "uptown", "neighborhoods")

NAMES = ["THE EMBER PIT", "HALO FIRE LOUNGE", "COVE & EMBER"]

# Existing materials only, first choice first. Every path below was checked under unreal/Content/
# on this branch. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "white": ["/Game/City/Plazas/M_PLZ_White"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "stonedark": ["/Game/City/Plazas/M_PLZ_StoneDark"],
    "paver": ["/Game/City/StreetLife/M_Lifex_PaverField"],
    "pathband": ["/Game/City/Plazas/M_PLZ_White", "/Game/City/StreetLife/M_Lifex_PaverBorder"],
    "countertop": ["/Game/City/RealBuildings/M_RB_PathGranite", "/Game/City/Plazas/M_PLZ_StoneDark"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight", "/Game/City/Storefronts/MI/MI_SF_PaleStone"],
    "palestone": ["/Game/City/Storefronts/MI/MI_SF_PaleStone"],
    "blackmetal": ["/Game/City/Storefronts/MI/MI_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "black": ["/Game/City/StreetLife/M_Lifex_Black", "/Game/City/Storefronts/MI/MI_SF_Black"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel", "/Game/City/Plazas/M_PLZ_Steel"],
    "brass": ["/Game/City/Storefronts/MI/MI_SF_BrassGold"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "teal": ["/Game/City/StreetLife/M_Lifex_AwningTeal"],
    "glass": ["/Game/City/Storefronts/MI/MI_SF_Glass", "/Game/Materials/M_Glass"],
    "bottle": ["/Game/City/Storefronts/MI/MI_SF_Bottle"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass", "/Game/City/Signage/M_SGN_GlowWarm"],
    "glowwarm": ["/Game/City/Signage/M_SGN_GlowWarm"],
    "glowcool": ["/Game/City/Signage/M_SGN_GlowCool"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "bulb_amber": ["/Game/City/StreetLife/M_Lifex_BulbAmber"],
    "fruit": ["/Game/City/StreetLife/M_Lifex_FruitOrange", "/Game/City/StreetLife/M_Lifex_FruitRed"],
    "sand": ["/Game/Bay/M_Bay_Sand"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"                      # ~1 m strap-leaf shrub, pivot at the soil
ROUND_PLANTER = "/Game/City/StreetLife/SM_Lifex_RoundPlanter"    # foot z 0, rim top z 50, r 61 at scale 1
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

M = {}
LOG = []
COUNT = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials and meshes only; anything with no loadable path stops the run
    before any actor is destroyed (RULES.md checklist item 8)."""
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
    for path in (PALM, SHRUB, ROUND_PLANTER, TEXT_MAT, CUBE, CYL, SPHERE, CONE):
        if path.startswith("/Engine/"):
            if unreal.load_asset(path) is None:
                raise RuntimeError(f"missing engine mesh (should be on main): {path}")
        elif not eal.does_asset_exist(path):
            raise RuntimeError(f"required asset missing: {path}")
    log(f"materials: {len(M)} existing assets loaded, none created; palm, shrub, planter and text material present")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()
_USED_LABELS = set()


def uniq(label):
    """A label that is unique in the run (a re-run removes all psflx_ actors first)."""
    n, k = label, 2
    while n in _USED_LABELS:
        n = f"{label}_{k}"
        k += 1
    _USED_LABELS.add(n)
    return n


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM component)."""
    sm = unreal.load_asset(mesh)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + uniq(label))   # first: a failure below still leaves a psflx_ actor to clean up next run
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
        base = _m.get_base_material() if _m is not None and hasattr(_m, "get_base_material") else None
        if base is None or base.get_path_name() in _flagged:
            continue
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "warm", "fruit")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per
    queue. box/cyl take a CENTRE z plus full sizes; Frame converts z0/z1 to centres."""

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

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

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
        for (label, mesh, mk), ts in sorted(self.q.items(),
                                             key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            shadow = mk is None or not any(w in mk for w in NO_SHADOW)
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
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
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
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small point light, no shadows (Map Check: no shadows a light doesn't need)."""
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
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx east, ly north, local z from the deck top (oz).
    Parts take z0..z1 (heights above oz) unless *c (a centre height above oz)."""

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

    def cone(self, label, mk, lx, ly, z0, z1, r, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw + yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def mesh(self, label, mesh, mk, lx, ly, z, sx=1.0, sy=1.0, sz=1.0, yaw=0.0, pitch=0.0, roll=0.0):
        """One instance of a real mesh at (lx, ly, z local); the mesh's own pivot applies."""
        x, y = self.world(lx, ly)
        self.b._put(label, mesh, mk, xform(x, y, self.oz + z, self.yaw + yaw, pitch, roll, sx, sy, sz))

    def palm(self, label, lx, ly, z, s=0.85, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b._put(label, PALM, None, xform(x, y, self.oz + z, self.yaw + yaw, 0.0, 0.0, s, s, s))
        bump("palms")

    def shrub(self, label, lx, ly, z, s=0.9):
        """One real SM_ext_shrub at the soil; yaw is deterministic per spot."""
        yaw = float((int(lx * 7) + int(ly * 13)) % 360)
        self.mesh(label, SHRUB, None, lx, ly, z, s, s, s, yaw=yaw)
        bump("shrubs")

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def land(clear, x, y):
    """Top z of dry land at x, y: clear.ground, but None over bay water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ small parts (local z from the deck top)
def deck_strips(ov):
    """The four deck strips (lx0, lx1, ly0, ly1) round the bowl hole; ov grows the outer edge
    for a proud cap course and shrinks the hole by the same amount."""
    x0, x1, y0, y1 = LX0 - ov, LX1 + ov, -LYH - ov, LYH + ov
    h0, h1, hy = -HOLE_LX + ov, HOLE_LX - ov, HOLE_LY - ov
    return [(x0, h0, y0, y1), (h1, x1, y0, y1), (h0, h1, hy, y1), (h0, h1, y0, -hy)]


def glow_strip(f, tag, lx0, lx1, ly):
    """A segmented cool-glow inlay strip along lx at ly (top 3 cm over the pavers, 2 cm joints)."""
    n = max(1, int(round((lx1 - lx0) / 275.0)))
    seg = (lx1 - lx0) / n
    for i in range(n):
        a, b = lx0 + i * seg, lx0 + (i + 1) * seg
        f.boxc(f"{tag}_gpath", "glowcool", (a + b) / 2.0, ly, 1.5, seg - 2.0, 10.0, 3.0)


def glow_strip_cross(f, tag, lx, ly0, ly1):
    """A segmented cool-glow inlay strip along ly at lx, butt-jointed between the long strips."""
    n = max(1, int(round(abs(ly1 - ly0) / 250.0)))
    seg = (ly1 - ly0) / n if n else 0.0
    for i in range(n):
        a, b = ly0 + i * seg, ly0 + (i + 1) * seg
        f.boxc(f"{tag}_gpathx", "glowcool", lx, (a + b) / 2.0, 1.5, 10.0, abs(seg) - 2.0, 3.0)


def bollard(f, tag, lx, ly):
    f.cyl(f"{tag}_body", "black", lx, ly, 0.0, 70.0, 8.0)
    f.cyl(f"{tag}_glow", "bulb", lx, ly, 70.0, 82.0, 8.0)
    f.cyl(f"{tag}_cap", "black", lx, ly, 82.0, 88.0, 9.0)
    bump("bollards")


def bottle_on(f, tag, lx, ly, z0, mk="bottle"):
    """One bottle with a neck, standing on a surface at z0 (in the given frame's local z)."""
    f.cyl(f"{tag}_bottle", mk, lx, ly, z0, z0 + 26.0, 4.5)
    f.cyl(f"{tag}_bneck", mk, lx, ly, z0 + 26.0, z0 + 36.0, 1.8)
    bump("bottles")


def festoon(f, tag, p0, p1):
    """A sagging lit wire between two local points (lx, ly, z): dark segments overlapping at the
    joints and globe bulbs hanging on the wire, tops meeting it."""
    span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(span / 85.0))
    prev = None
    for i in range(n + 1):
        t = i / float(n)
        sag = 70.0 * 4.0 * t * (1.0 - t)
        p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, p0[2] + (p1[2] - p0[2]) * t - sag)
        if prev is not None:
            mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
            ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
            ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
            f.boxc(f"{tag}_fest_wire", "blackmetal", mx, my, mz, ln + 18.0, 3.0, 3.0, yaw=ang)
        if 0 < i < n and i % 2 == 0:
            f.ell(f"{tag}_fest_bulb", "bulb", p[0], p[1], p[2] - 7.0, 4.5, 4.5, 7.0)
        prev = p


def festoon_pole(f, tag, lx, ly, h=330.0):
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, 0.0, 6.0, 10.0)
    f.cyl(f"{tag}_pole", "blackmetal", lx, ly, 0.0, h, 4.5)
    f.boxc(f"{tag}_cap", "bulb", lx, ly, h + 4.0, 10.0, 10.0, 8.0)


def palm_planter(f, tag, lx, ly):
    """A palm in the lathe-turned round planter scaled to r 95 (rim top z 78), soil disc just
    under the rim, the palm pivot sunk 2 cm into it; turn is deterministic per spot."""
    rs = 95.0 / 61.0
    f.mesh(f"{tag}_pot", ROUND_PLANTER, "planter", lx, ly, 0.0, rs, rs, rs)
    f.cyl(f"{tag}_soil", "soil", lx, ly, 72.0, 76.0, 87.0)
    f.palm(f"{tag}_palm", lx, ly, 74.0, 0.85, yaw=float((int(lx * 3) + int(ly * 7)) % 360))


def shrub_planter(f, tag, lx, ly, big=False):
    """One real SM_ext_shrub in the round planter scaled to r, soil disc just under the rim."""
    r = 85.0 if big else 58.0
    rs = r / 61.0
    rim = 50.0 * rs
    f.mesh(f"{tag}_pot", ROUND_PLANTER, "planter", lx, ly, 0.0, rs, rs, rs)
    f.cyl(f"{tag}_soil", "soil", lx, ly, rim - 6.0, rim - 2.0, r - 10.0)
    f.shrub(f"{tag}_shrub", lx, ly, rim - 6.0, 1.02 if big else 0.78)
    bump("planters")


def side_table_pit(f, tag, lx, ly):
    """A small round side table standing on the bowl floor, with a bottle on top."""
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, PIT_FLOOR, PIT_FLOOR + 4.0, 20.0)
    f.cyl(f"{tag}_stem", "blackmetal", lx, ly, PIT_FLOOR + 4.0, -38.0, 3.0)
    f.cyl(f"{tag}_collar", "brass", lx, ly, -40.0, -38.0, 5.0)
    f.cyl(f"{tag}_top", "palestone", lx, ly, -38.0, -34.0, 26.0)
    bottle_on(f, tag + "_t", lx + 8.0, ly - 6.0, -34.0)
    bump("side tables")


# ------------------------------------------------------------------ the bowl: shell, fire pit, curved sofas
def build_shell(f, tag, zlo_local):
    """Plinth, dark cap course and individual pavers round the bowl hole; the glowing inlay
    line and the pale entry band on top of the pavers; the solid base under the bowl floor."""
    for (sx0, sx1, sy0, sy1) in deck_strips(0.0):
        f.box(f"{tag}_plinth", "stone", (sx0 + sx1) / 2.0, (sy0 + sy1) / 2.0, zlo_local, -30.0, sx1 - sx0, sy1 - sy0)
    for (sx0, sx1, sy0, sy1) in deck_strips(4.0):
        f.box(f"{tag}_cap", "darkstone", (sx0 + sx1) / 2.0, (sy0 + sy1) / 2.0, -30.0, -12.0, sx1 - sx0, sy1 - sy0)
    for (sx0, sx1, sy0, sy1) in deck_strips(0.0):
        nx = max(1, int(round((sx1 - sx0) / 150.0)))
        ny = max(1, int(round((sy1 - sy0) / 150.0)))
        for i in range(nx):
            for j in range(ny):
                f.boxc(f"{tag}_paver", "paver", sx0 + (i + 0.5) * (sx1 - sx0) / nx,
                       sy0 + (j + 0.5) * (sy1 - sy0) / ny, -6.0,
                       (sx1 - sx0) / nx - 2.0, (sy1 - sy0) / ny - 2.0, 12.0)
    # Solid base filling the bowl hole under the floor slab (its sides butt the plinth faces).
    f.box(f"{tag}_pit_base", "stone", 0.0, 0.0, zlo_local, PIT_FLOOR - 20.0,
          2 * HOLE_LX, 2 * HOLE_LY)
    # Glowing paths: segmented cool strips round the deck edge (butt-jointed corners), with a
    # gap in the east strip where the entry band crosses in from the deck edge.
    glow_strip_cross(f, tag, -1750.0, -1245.0, 1245.0)
    glow_strip_cross(f, tag, 1750.0, -1245.0, -200.0)
    glow_strip_cross(f, tag, 1750.0, 200.0, 1245.0)
    glow_strip(f, tag, -1750.0, 1750.0, 1250.0)
    glow_strip(f, tag, -1750.0, 1750.0, -1250.0)
    # Entry band: pale path from the east deck edge to the bowl steps, crossing the glow line.
    f.box(f"{tag}_entry_band", "pathband", 1500.0, 0.0, 0.0, 2.0, 980.0, 300.0)
    bump("decks")


def build_fire_pit(f, tag, rng):
    """The fire pit at the bowl centre, on the pit floor: a sunk steel plate, charcoal bed and
    ash disc, a steel liner ring, a stone ring and pebble ring, stacked charred logs, embers,
    still flame cones and a sand bucket. Every piece stands on or in the floor slab."""
    f.cyl(f"{tag}_fire_plate", "darkmetal", 0.0, 0.0, PIT_FLOOR - 6.0, PIT_FLOOR + 8.0, 100.0)
    f.cyl(f"{tag}_fire_coal", "black", 0.0, 0.0, PIT_FLOOR + 8.0, PIT_FLOOR + 12.0, 94.0)
    f.cyl(f"{tag}_fire_ash", "stonelight", 0.0, 0.0, PIT_FLOOR + 12.0, PIT_FLOOR + 13.0, 66.0)
    for i in range(16):       # steel liner ring inside the stone ring, one segment at a time
        a = math.radians(i * 22.5)
        f.boxc(f"{tag}_fire_liner", "darkmetal", 98.0 * math.cos(a), 98.0 * math.sin(a), PIT_FLOOR + 9.0,
               4.0, 36.0, 18.0, yaw=math.degrees(a))
        bump("fire liner segments")
    for i in range(12):       # rounded boulders, half sunk in the floor slab
        a = math.radians(i * 30.0 + 15.0)
        rr = 122.0 + rng.uniform(-4.0, 4.0)
        s = rng.uniform(0.92, 1.08)
        f.ell(f"{tag}_fire_stone", "stone", rr * math.cos(a), rr * math.sin(a),
              PIT_FLOOR + 8.0 + rng.uniform(-2.0, 2.0), 20.0 * s, 30.0 * s, 16.0 * s,
              yaw=math.degrees(a) + rng.uniform(-4.0, 4.0))
        bump("fire stones")
    for i in range(16):
        a = math.radians(i * 22.5)
        f.ell(f"{tag}_fire_pebble", "stonelight" if i % 2 else "stone",
              164.0 * math.cos(a), 164.0 * math.sin(a), PIT_FLOOR + 3.0, 18.0, 14.0, 9.0,
              yaw=math.degrees(a))
        bump("fire pebbles")
    for k, ang in enumerate((15.0, 75.0, 135.0)):
        zc = PIT_FLOOR + 19.0 + 3.0 * k
        f.rod(f"{tag}_fire_log", "black", 0.0, 0.0, zc, 120.0, 9.0, yaw=ang, pitch=90.0)
        bump("fire logs")
        ar = math.radians(ang)
        for sgn in (-1.0, 1.0):   # ember glow at each log end
            f.ell(f"{tag}_fire_log_end", "bulb_amber", sgn * 60.0 * math.cos(ar), sgn * 60.0 * math.sin(ar),
                  zc, 7.0, 7.0, 4.0)
            bump("fire log ends")
    for i in range(10):
        a = math.radians(i * 36.0 + 18.0)
        rr = 42.0 if i < 6 else 72.0
        f.ell(f"{tag}_fire_ember", "bulb_amber", rr * math.cos(a), rr * math.sin(a),
              PIT_FLOOR + (17.0 if i < 6 else 14.0), 9.0, 7.0, 5.0)
        bump("fire embers")
    f.cone(f"{tag}_flame_outer", "bulb_amber", 0.0, 0.0, PIT_FLOOR + 12.0, PIT_FLOOR + 84.0, 24.0)
    f.cone(f"{tag}_flame_inner", "bulb", 5.0, -3.0, PIT_FLOOR + 12.0, PIT_FLOOR + 66.0, 13.0)
    f.cone(f"{tag}_flame_side", "bulb_amber", -16.0, 12.0, PIT_FLOOR + 12.0, PIT_FLOOR + 62.0, 10.0, yaw=70.0)
    bump("flames", 3)
    # a steel sand bucket by the pit, clear of the east side tables
    f.cyl(f"{tag}_fire_bucket", "steel", 205.0, 150.0, PIT_FLOOR, PIT_FLOOR + 24.0, 13.0)
    f.cyl(f"{tag}_fire_bucket_band", "brass", 205.0, 150.0, PIT_FLOOR + 18.0, PIT_FLOOR + 21.0, 13.5)
    f.cyl(f"{tag}_fire_bucket_sand", "sand", 205.0, 150.0, PIT_FLOOR + 24.0, PIT_FLOOR + 27.0, 11.0)
    bump("sand buckets")
    bump("fire pits")
    f.light(f"{tag}_fire_light", 0.0, 0.0, PIT_FLOOR + 170.0, 60.0, 900.0, (255, 150, 80))


def sofa_module(f, tag, idx, theta_deg, pillow_mk, arm_side):
    """One module of a curved sofa: centred on the SOFA_R arc at angle theta_deg about the fire,
    local +lx facing the fire. Charcoal frame, cream seat and back cushions butted at the back
    panel face, an end arm beyond the base end when arm_side is +1 (local +ly end) or -1, and a
    throw pillow against the back cushion. Width 104 along the tangent, 90 deep radially.
    Feet stand on the bowl floor."""
    a = math.radians(theta_deg)
    cx, cy = SOFA_R * math.cos(a), SOFA_R * math.sin(a)
    g = f.sub(cx, cy, yaw=theta_deg + 180.0)
    t = f"{tag}_sofa{idx:02d}"
    for dx in (-28.0, 28.0):
        for dy in (-38.0, 38.0):
            g.box(f"{t}_leg", "black", dx, dy, PIT_FLOOR, PIT_FLOOR + 12.0, 8.0, 8.0)
    g.box(f"{t}_base", "black", -6.0, 0.0, PIT_FLOOR + 12.0, PIT_FLOOR + 40.0, 76.0, 104.0)
    g.box(f"{t}_backpanel", "black", -38.0, 0.0, PIT_FLOOR + 40.0, PIT_FLOOR + 86.0, 14.0, 104.0)
    g.box(f"{t}_seat", "cream", 0.0, 0.0, PIT_FLOOR + 40.0, PIT_FLOOR + 52.0, 62.0, 100.0)
    g.box(f"{t}_backcush", "cream", -23.0, 0.0, PIT_FLOOR + 52.0, PIT_FLOOR + 84.0, 16.0, 100.0)
    g.ell(f"{t}_pillow", pillow_mk, -12.0, 0.0, PIT_FLOOR + 66.0, 8.0, 18.0, 18.0,
          yaw=8.0 if idx % 2 else -8.0)
    if arm_side:
        g.box(f"{t}_arm", "black", -2.0, arm_side * 57.0, PIT_FLOOR + 12.0, PIT_FLOOR + 62.0, 84.0, 10.0)
    bump("curved sofa modules")


def build_sofas(f, tag):
    """Two 9-module curved sofas (north arc 30..150 deg, south arc 210..330 deg, modules every
    15 deg on the 420 cm radius), end arms on the four gap ends, and a round side table at each
    gap corner of the bowl floor."""
    for i, theta in enumerate(range(30, 151, 15)):       # north sofa, facing south across the fire
        arm = 1 if theta == 30 else (-1 if theta == 150 else 0)
        sofa_module(f, tag, i, float(theta), "teal" if i % 2 else "navy", arm)
    for i, theta in enumerate(range(210, 331, 15)):      # south sofa, facing north across the fire
        arm = 1 if theta == 210 else (-1 if theta == 330 else 0)
        sofa_module(f, tag, 10 + i, float(theta), "navy" if i % 2 else "teal", arm)
    bump("curved sofas", 2)
    for j, (lx, ly) in enumerate(((620.0, 320.0), (620.0, -320.0), (-620.0, 320.0), (-620.0, -320.0))):
        side_table_pit(f, f"{tag}_stab{j}", lx, ly)


def build_rim_steps(f, tag):
    """The seat-wall rim round the bowl (gapped at the east and west step entries), its pale
    caps and under-cap glow lines, the dark retaining linings inside the pit walls, and the
    stone steps down at both ends."""
    # Rim seat walls on the deck, z 0..42 (north/south full length; east/west between them).
    f.box(f"{tag}_rim_n", "stone", 0.0, HOLE_LY + 30.0, 0.0, 42.0, 2 * (HOLE_LX + 60.0), 60.0)
    f.box(f"{tag}_rim_s", "stone", 0.0, -(HOLE_LY + 30.0), 0.0, 42.0, 2 * (HOLE_LX + 60.0), 60.0)
    for sgn, nm in ((1.0, "e"), (-1.0, "w")):
        for s2 in (1.0, -1.0):
            f.box(f"{tag}_rim_{nm}{s2}", "stone", sgn * (HOLE_LX + 30.0), s2 * 410.0, 0.0, 42.0, 60.0, 480.0)
    # Pale caps, z 42..50, overhanging 5 cm; east/west caps butt the north/south caps at ly 645.
    f.box(f"{tag}_rimcap_n", "palestone", 0.0, HOLE_LY + 30.0, 42.0, 50.0, 2 * (HOLE_LX + 65.0), 70.0)
    f.box(f"{tag}_rimcap_s", "palestone", 0.0, -(HOLE_LY + 30.0), 42.0, 50.0, 2 * (HOLE_LX + 65.0), 70.0)
    for sgn, nm in ((1.0, "e"), (-1.0, "w")):
        for s2 in (1.0, -1.0):
            f.box(f"{tag}_rimcap_{nm}{s2}", "palestone", sgn * (HOLE_LX + 30.0), s2 * 407.5, 42.0, 50.0, 70.0, 475.0)
    # Warm glow lines under the cap overhang, on the pit faces.
    f.box(f"{tag}_rimglow_n", "glowwarm", 0.0, HOLE_LY - 2.0, 28.0, 34.0, 2 * HOLE_LX, 4.0)
    f.box(f"{tag}_rimglow_s", "glowwarm", 0.0, -(HOLE_LY - 2.0), 28.0, 34.0, 2 * HOLE_LX, 4.0)
    for sgn, nm in ((1.0, "e"), (-1.0, "w")):
        for s2 in (1.0, -1.0):
            f.box(f"{tag}_rimglow_{nm}{s2}", "glowwarm", sgn * (HOLE_LX - 2.0), s2 * 408.0, 28.0, 34.0, 4.0, 476.0)
    # Dark retaining linings proud of the inside faces, bowl floor to just under the deck edge.
    f.box(f"{tag}_lining_n", "darkstone", 0.0, HOLE_LY - 5.0, PIT_FLOOR, -2.0, 2 * HOLE_LX, 10.0)
    f.box(f"{tag}_lining_s", "darkstone", 0.0, -(HOLE_LY - 5.0), PIT_FLOOR, -2.0, 2 * HOLE_LX, 10.0)
    for sgn, nm in ((1.0, "e"), (-1.0, "w")):
        for s2 in (1.0, -1.0):
            f.box(f"{tag}_lining_{nm}{s2}", "darkstone", sgn * (HOLE_LX - 5.0), s2 * 405.0,
                  PIT_FLOOR, -2.0, 10.0, 470.0)
    # Steps down at both ends: 4 treads of 34 cm run, 18 cm risers, 300 cm wide, from the deck
    # edge (top tread east/west face flush with the hole face) down to the bowl floor.
    for k, top in enumerate((-18.0, -36.0, -54.0, -72.0)):
        f.box(f"{tag}_step_e{k}", "stonelight", HOLE_LX - 17.0 - 34.0 * k, 0.0, PIT_FLOOR, top, 34.0, 300.0)
        f.box(f"{tag}_step_w{k}", "stonelight", -(HOLE_LX - 17.0 - 34.0 * k), 0.0, PIT_FLOOR, top, 34.0, 300.0)
        bump("bowl steps", 2)
    bump("rim walls")


def build_bowl(f, tag, rng):
    """The sunken bowl floor slab, linings and rim (rim_steps), the fire pit and the curved sofas."""
    f.box(f"{tag}_pit_floor", "stonedark", 0.0, 0.0, PIT_FLOOR - 20.0, PIT_FLOOR,
          2 * HOLE_LX - 4.0, 2 * HOLE_LY - 4.0)
    build_rim_steps(f, tag)
    build_fire_pit(f, tag, rng)
    build_sofas(f, tag)


# ------------------------------------------------------------------ the bar kiosk (west deck, front facing +lx)
def build_kiosk(f, tag, rng, name):
    """The bar kiosk centred at lx -1520 on the west deck, front (counter) facing east over the
    lounge: posts, counter with brass foot rail, back bar with lit shelves, a flat roof,
    pendants, lit name board, stools on the deck and drinks dressing on the counter."""
    g = f.sub(-1520.0, 0.0)
    t = f"{tag}_kiosk"
    for a in (-195.0, 195.0):
        for b in (-235.0, 235.0):
            g.cyl(f"{t}_postfoot", "blackmetal", a, b, 0.0, 8.0, 12.0)
            g.box(f"{t}_post", "blackmetal", a, b, 0.0, 285.0, 10.0, 10.0)
    # Counter: dark body, dark-stone front panel proud of the east face, granite top.
    g.box(f"{t}_ctr_body", "blackmetal", 120.0, 0.0, 0.0, 105.0, 90.0, 440.0)
    g.box(f"{t}_ctr_front", "darkstone", 170.0, 0.0, 10.0, 95.0, 10.0, 420.0)
    g.box(f"{t}_ctr_top", "countertop", 125.0, 0.0, 105.0, 115.0, 130.0, 480.0)
    # Brass trim under the top lip (front and both ends) and a warm glow line on the front panel.
    g.box(f"{t}_ctr_trim", "brass", 182.0, 0.0, 100.0, 105.0, 8.0, 440.0)
    for s2 in (1.0, -1.0):
        g.box(f"{t}_ctr_trim_e", "brass", 125.0, s2 * 233.0, 100.0, 105.0, 130.0, 10.0)
    g.box(f"{t}_ctr_glow", "glowwarm", 177.0, 0.0, 94.0, 100.0, 4.0, 400.0)
    # Brass foot rail east of the front panel, bracketed off it.
    g.rod(f"{t}_footrail", "brass", 205.0, 0.0, 25.0, 400.0, 2.5, roll=90.0)
    for b in (-150.0, 0.0, 150.0):
        g.box(f"{t}_rail_brk", "brass", 185.0, b, 22.0, 28.0, 40.0, 6.0)
    # Stools on the deck in front of the counter (customers face west, toward the bartender).
    for i, b in enumerate((-150.0, 0.0, 150.0)):
        st = f"{t}_stool{i}"
        g.cyl(f"{st}_foot", "blackmetal", 270.0, b, 0.0, 6.0, 26.0)
        g.cyl(f"{st}_post", "blackmetal", 270.0, b, 6.0, 62.0, 5.0)
        g.cyl(f"{st}_ring", "steel", 270.0, b, 20.0, 24.0, 18.0)
        g.cyl(f"{st}_seat", "cream" if i % 2 == 0 else "navy", 270.0, b, 62.0, 74.0, 32.0)
        bump("kiosk stools")
    # Back bar: dark panel west of the bartender space, granite cap, two lit bottle shelves.
    g.box(f"{t}_backbar", "darkmetal", -180.0, 0.0, 0.0, 250.0, 20.0, 440.0)
    g.box(f"{t}_backbar_cap", "countertop", -180.0, 0.0, 250.0, 258.0, 36.0, 470.0)
    for si, shelf_top in enumerate((110.0, 180.0)):
        g.box(f"{t}_shelf{si}", "darkmetal", -145.0, 0.0, shelf_top - 6.0, shelf_top, 50.0, 400.0)
        for b in (-150.0, 150.0):
            g.box(f"{t}_shelf_brk", "blackmetal", -162.0, b, shelf_top - 18.0, shelf_top - 6.0, 16.0, 6.0)
        g.box(f"{t}_shelf_glow", "glowwarm", -120.0, 0.0, shelf_top - 12.0, shelf_top - 6.0, 4.0, 380.0)
        for b in (-160.0, -80.0, 0.0, 80.0, 160.0):
            bottle_on(g, f"{t}_sh{si}", -145.0, b + rng.uniform(-4.0, 4.0), shelf_top)
    # Roof: beams on the posts, a flat slab with a raised cap, glow under the east lip, name board.
    for s2 in (1.0, -1.0):
        g.box(f"{t}_beam", "blackmetal", 0.0, s2 * 235.0, 270.0, 285.0, 420.0, 12.0)
    g.box(f"{t}_roof", "darkmetal", 0.0, 0.0, 285.0, 303.0, 460.0, 580.0)
    g.box(f"{t}_roof_cap", "stonedark", 0.0, 0.0, 303.0, 307.0, 400.0, 520.0)
    g.box(f"{t}_roof_glow", "glowwarm", 215.0, 0.0, 279.0, 285.0, 30.0, 520.0)
    g.box(f"{t}_sign_board", "blackmetal", 236.0, 0.0, 238.0, 285.0, 12.0, 380.0)
    g.text(f"{t}_sign", name, 245.0, 0.0, 262.0, 30.0, (255, 214, 160), yaw=0.0)
    # Pendants over the counter and a warm light under the roof.
    for b in (-120.0, 120.0):
        g.cyl(f"{t}_pend_rod", "black", 120.0, b, 240.0, 285.0, 1.6)
        g.ell(f"{t}_pend_globe", "bulb", 120.0, b, 232.0, 9.0, 9.0, 11.0)
    g.light(f"{t}_light", 120.0, 0.0, 230.0, 45.0, 850.0, (255, 205, 150))
    # Dressing on the counter top (top at z 115): ice bucket with a bottle, bottles, glasses,
    # a fruit bowl, a shaker, and a till at the north end with its screen facing the bartender.
    g.cyl(f"{t}_ice_bucket", "steel", 90.0, -120.0, 115.0, 135.0, 14.0)
    g.cyl(f"{t}_ice_rim", "steel", 90.0, -120.0, 131.0, 137.0, 15.5)
    bottle_on(g, f"{t}_ice", 90.0, -120.0, 128.0, mk="glass")
    bottle_on(g, t, 140.0, -40.0, 115.0)
    bottle_on(g, t + "b", 110.0, 60.0, 115.0, mk="glass")
    g.cyl(f"{t}_glass", "warm", 150.0, 20.0, 115.0, 125.0, 3.2)
    g.cyl(f"{t}_glass", "warm", 95.0, 140.0, 115.0, 125.0, 3.2)
    g.cyl(f"{t}_bowl", "brass", 70.0, 180.0, 115.0, 122.0, 12.0)
    for dx, dy in ((-4.0, 0.0), (4.0, -2.0), (0.0, 4.0)):
        g.ell(f"{t}_fruit", "fruit", 70.0 + dx, 180.0 + dy, 125.0, 5.0, 5.0, 5.0)
        bump("counter fruit")
    g.cyl(f"{t}_shaker", "steel", 160.0, 150.0, 115.0, 135.0, 5.0)
    g.cyl(f"{t}_shaker_cap", "blackmetal", 160.0, 150.0, 135.0, 143.0, 3.5)
    g.box(f"{t}_till", "blackmetal", 78.0, -185.0, 115.0, 137.0, 40.0, 36.0)
    g.box(f"{t}_till_screen", "glowwarm", 56.0, -185.0, 123.0, 137.0, 4.0, 34.0)
    bump("bar kiosks")


# ------------------------------------------------------------------ deck dressing and the entrance sign
def entrance_sign(f, tag, name):
    """The low entrance sign on the east-north deck: two stone piers and a lit panel facing east
    (+lx), clear of the entry path (which runs along ly 0) and the north shrub planter."""
    cx, cy = 1750.0, 760.0
    plen = min(360.0, max(260.0, len(name) * 26.0 * 0.72 + 70.0))
    for sgn in (-1.0, 1.0):
        f.box(f"{tag}_sign_pier", "stone", cx, cy + sgn * (plen / 2.0 + 15.0), -2.0, 150.0, 30.0, 30.0)
        f.box(f"{tag}_sign_pier_cap", "palestone", cx, cy + sgn * (plen / 2.0 + 15.0), 150.0, 158.0, 36.0, 36.0)
    f.box(f"{tag}_sign_panel", "blackmetal", cx, cy, 62.0, 150.0, 16.0, plen)
    f.box(f"{tag}_sign_frame", "brass", cx, cy, 56.0, 62.0, 20.0, plen)
    f.box(f"{tag}_sign_frame", "brass", cx, cy, 150.0, 156.0, 20.0, plen)
    f.box(f"{tag}_sign_trim", "glowwarm", cx + 9.0, cy, 64.0, 70.0, 3.0, plen - 20.0)
    f.text(f"{tag}_sign_name", name, cx + 13.0, cy, 108.0, 26.0, (255, 226, 180), yaw=0.0)
    bump("entrance signs")


def build_deck(f, tag, rng, name):
    """Corner palm planters, entry and kiosk shrub planters, festoon poles and strings round the
    deck, entry and west bollards, the entrance sign, and the warm light over the bowl."""
    for sx in (1.0, -1.0):
        for sy in (1.0, -1.0):
            palm_planter(f, f"{tag}_palm_{int(sx)}_{int(sy)}", sx * 1750.0, sy * 1100.0)
    shrub_planter(f, f"{tag}_shrub_e1", 1650.0, 380.0)
    shrub_planter(f, f"{tag}_shrub_e2", 1650.0, -380.0)
    shrub_planter(f, f"{tag}_shrub_k1", -1750.0, 450.0)
    shrub_planter(f, f"{tag}_shrub_k2", -1750.0, -450.0)
    poles = [(-1900.0, -1250.0), (1900.0, -1250.0), (1900.0, 1250.0), (-1900.0, 1250.0)]
    for i, (lx, ly) in enumerate(poles):
        festoon_pole(f, f"{tag}_fp{i}", lx, ly)
    festoon(f, f"{tag}_fest_s", (-1900.0, -1250.0, 330.0), (1900.0, -1250.0, 330.0))
    festoon(f, f"{tag}_fest_n", (-1900.0, 1250.0, 330.0), (1900.0, 1250.0, 330.0))
    festoon(f, f"{tag}_fest_w", (-1900.0, -1250.0, 330.0), (-1900.0, 1250.0, 330.0))
    festoon(f, f"{tag}_fest_e", (1900.0, -1250.0, 330.0), (1900.0, 1250.0, 330.0))
    bump("festoon poles", len(poles))
    bollard(f, f"{tag}_bol_e1", 1500.0, 220.0)
    bollard(f, f"{tag}_bol_e2", 1500.0, -220.0)
    bollard(f, f"{tag}_bol_e3", 1850.0, 220.0)
    bollard(f, f"{tag}_bol_e4", 1850.0, -220.0)
    bollard(f, f"{tag}_bol_w1", -1900.0, 800.0)
    bollard(f, f"{tag}_bol_w2", -1900.0, -800.0)
    entrance_sign(f, tag, name)
    f.light(f"{tag}_lounge_light", 0.0, 0.0, 260.0, 50.0, 1200.0, (255, 190, 130))


def build_site(batch, spot, name, rng):
    tag = spot["tag"]
    f = Frame(batch, spot["cx"], spot["cy"], spot["deck"], spot["yaw"])
    build_shell(f, tag, spot["zlo"] - spot["deck"])
    build_bowl(f, tag, rng)
    build_kiosk(f, tag, rng, name)
    build_deck(f, tag, rng, name)
    log(f"building '{name}' at ({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f} "
        f"on {spot['where']}: deck top {spot['deck']:.1f}")
    bump("places")


# ------------------------------------------------------------------ site search
def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block, district):
    """The cardinal yaw facing the district centre (the entry end, +lx, toward it)."""
    cx, cy = block_centre(block)
    tx, ty = DP.DISTRICTS[district]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def try_spot(clear, cx, cy, yaw):
    """Ground/keep-out probe for one candidate centre. Returns (mn, mx) or (None, why)."""
    if keepout(cx, cy):
        return None, "river walk keep-out"
    for lx in (LX0, LX1):
        for ly in (-LYH, LYH):
            px, py = rel(cx, cy, yaw, lx, ly)
            if keepout(px, py):
                return None, "river walk keep-out (rim)"
    zs = []
    for lx in (-1800.0, -1200.0, -600.0, 0.0, 600.0, 1200.0, 1800.0):
        for ly in (-1200.0, -600.0, 0.0, 600.0, 1200.0):
            px, py = rel(cx, cy, yaw, lx, ly)
            z = land(clear, px, py)
            if z is None:
                return None, "no dry ground"
            zs.append(z)
    mn, mx = min(zs), max(zs)
    if mx - mn > FLAT_TOL:
        return None, f"ground spread {mx - mn:.0f} over {FLAT_TOL:.0f}"
    return (mn, mx), ""


def candidate_offsets(lim):
    """Centre-out offsets on a 1200 cm grid, nearest first, kept inside the block square."""
    offs = [(dx, dy) for dx in (-2400.0, -1200.0, 0.0, 1200.0, 2400.0)
            for dy in (-2400.0, -1200.0, 0.0, 1200.0, 2400.0)
            if max(abs(dx), abs(dy)) <= lim]
    offs.sort(key=lambda o: (math.hypot(o[0], o[1]), o[0], o[1]))
    return offs


def find_spots(clear):
    """The first WANT accepted spots: park-rich district blocks in order, one per block, centre-out."""
    found = []
    tally = {}
    for district in DISTRICT_ORDER:
        if len(found) >= WANT:
            break
        blocks = DP.theme_blocks(district)
        centre = DP.DISTRICTS[district]["centre"]
        order = sorted(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                                         block_centre(bl)[1] - centre[1]))
        for block in order:
            if len(found) >= WANT:
                break
            yaw = front_yaw(block, district)
            cxb, cyb = block_centre(block)
            bx0, bx1, by0, by1 = OP.block(block)
            lim = min(bx1 - bx0, by1 - by0) / 2.0 - max(-LX0, LX1) - 300.0
            for dx, dy in candidate_offsets(lim):
                if len(found) >= WANT:
                    break
                cx, cy = cxb + dx, cyb + dy
                if any(math.hypot(cx - s["cx"], cy - s["cy"]) < MIN_SPACING for s in found):
                    continue
                got, reason = try_spot(clear, cx, cy, yaw)
                if got is None:
                    tally[reason] = tally.get(reason, 0) + 1
                    continue
                mn, mx = got
                deck = mx + DECK_STEP
                zlo = mn - FOUND_BELOW
                if yaw in (0.0, 180.0):
                    ex, ey = -LX0 + 50.0, LYH + 50.0
                else:
                    ex, ey = LYH + 50.0, -LX0 + 50.0
                if not clear.is_clear(cx - ex, cx + ex, cy - ey, cy + ey, zlo, deck + CLAIM_TOP,
                                      what=f"sunken fire lounge site {district} {block}"):
                    tally["clearance blocked"] = tally.get("clearance blocked", 0) + 1
                    continue
                clear.claim(cx - ex, cx + ex, cy - ey, cy + ey, zlo, deck + CLAIM_TOP)
                tag = f"s{len(found):02d}_"
                found.append({"cx": cx, "cy": cy, "yaw": yaw, "deck": deck, "zlo": zlo, "tag": tag,
                              "where": f"{district} block {block}"})
                log(f"site {len(found)}: '{NAMES[len(found) - 1]}' on {block} ({district}) at "
                    f"({cx:.0f}, {cy:.0f}) yaw {yaw:.0f}, ground {mn:.0f}..{mx:.0f}")
                break  # one lounge per block; move on so they spread over the districts
    if tally:
        log("spot rejections: " + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())))
    return found


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    spots = find_spots(clear)
    if not spots:
        log("WARNING: no candidate site passed; nothing was built")
        log(f"skipped: spots not clear: {clear.skipped}")
        return

    for i, spot in enumerate(spots):
        rng = random.Random(10470 + i)
        batch = Batch()
        try:
            build_site(batch, spot, NAMES[i], rng)
        except Exception as e:  # noqa: BLE001
            log(f"site '{NAMES[i]}' failed to build, skipped whole: {e}\n{traceback.format_exc()[-1200:]}")
            continue
        batch.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log(f"skipped: spots not clear: {clear.skipped}")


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
