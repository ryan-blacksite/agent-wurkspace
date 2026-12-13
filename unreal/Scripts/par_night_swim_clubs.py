"""par_night_swim_clubs: night swim clubs (SWARM.md job 866).

SWARM.md job table, row 866, word for word:
"| 866 | `par_night_swim_clubs` | Night swim clubs: lit pools under the stars with a DJ booth, "
"loungers, a cocktail bar, glowing paths | `pnscx_` | `City/Paradise/NightSwimClubs` |  | open |"

SWARM.md, "### Passes on 790-834 and paradise layer 9 (838-880, Dec 13)", word for word (the part
that governs this job):
"861-880 are add-only hangouts for every family, with the same rules as 739-758: own prefix and
folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log
where that finds nothing, invented names, no people, no real brands, no browns on furniture,
never Ryan's tower, clear of every earlier job's pieces. ... Anything in the bay stays clear of
every boat lane. Every RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places
to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."
Dec 13: no final passes on the city yet, photoreal passes go on.

What it builds (label prefix pnscx_, folder City/Paradise/NightSwimClubs; engine shapes, existing
project materials and the existing real palm/shrub/planter meshes only, no new assets, nothing
hidden, nothing removed except its own prefix): up to 3 ground-level night swim clubs on dry,
flat, clear ground in the Lagoon Resort district gardens (ring 3 southwest E-K x S9-S10,
DP.theme_blocks("resort")), one per block, at least 90 m apart, each an invented named place
("STARLIT SWIM", "MIDNIGHT LAGUNA", "ECLIPSE POOL CLUB"). Each club is one designed composition
on a stone podium deck (36 m x 24 m, pavers with joints round the open basin, dark cap course
ring, ashlar-free plinth buried under the lowest traced ground):
- a 16 m x 9 m rectangular pool: pale tiled floor, submerged entry steps at the bar end, a
  submerged bench ledge along one side, ring walls and butt-jointed limestone coping, dark water
  lit from below by underwater wall lenses and floor uplights plus a cool light over the water,
  a steel ladder with grab rails over the coping;
- a raised DJ booth at the pool's far (+lx) end: stepped stone platform, counter with a lit
  front strip, two turntables and a mixer on the top, a dark back wall with a cool glow strip
  and the club's lit invented name facing the pool, angled speaker stacks with cones flanking it;
- a cocktail bar across the near (-lx) end: stone counter with a pale top, four stools, a brass
  foot rail, a back bar with three shelves of necked bottles and glow strips, pendant-free warm
  light, the club's name lit on the back panel;
- loungers along both long pool sides facing the water, with side tables and umbrellas behind
  them; round planters with a real palm at the DJ corners and real shrubs at the bar corners;
  glowing paths: a segmented cool-glow strip inlay round the deck edge with a lit entry path
  (pale band plus edge strips and bollards) breaking the south strip; festoon strings on poles
  along both long edges and across both pool ends; warm and cool shadowless point lights
  (3 per club, 9 total).
Repeated parts are instanced (one ISM actor per part). No people, no real brands, no browns on
furniture (bark/soil only inside planters, and the palm/shrub meshes carry their own).

Where (found at run time, nothing guessed in advance): candidate centres on resort blocks,
centre-out per block nearest the resort centre first, yaw facing the district centre (cardinal).
Every candidate must pass, in order: River Walk keep-out clear at centre, footprint corners and
every ground sample; dry traced land (never water) on a 7 x 5 grid over the deck with at most
200 cm of spread; at least 90 m from a club already built this run; and a clear 3D box from
below the plinth to 9 m over the deck. The footprint is claimed before building. Anything
failing is skipped and logged. City_clear is the real guard against every earlier job's pieces
(par_moon_pools' round pools included: a spot they took fails clearance here and is skipped).

Safety: the only actors ever destroyed are pnscx_* from a previous run, and only after every
reused asset path has loaded (a missing asset stops the run before anything is destroyed).
Nothing existing is moved, rotated, rescaled, re-materialled, hidden or deleted.

Run in the live editor (PC session only, after the resort district 198 is built):
    py "Scripts/par_night_swim_clubs.py"
Log: par_night_swim_clubs.txt next to this script. Safe to re-run: same sites, same pieces.
Units are centimetres, z is up. Deck top is local z 0 in every Frame below.
Model: Muse Ember 1.1 Free (opencode-go/muse-ember-1.1-free)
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

P = "pnscx_"
FOLDER = "City/Paradise/NightSwimClubs"

LX0, LX1 = -1800.0, 1800.0     # deck footprint along lx (+lx = DJ end, -lx = bar end)
LYH = 1200.0                   # deck half-width along ly
HOLE_LX0, HOLE_LX1 = -893.0, 893.0   # deck hole: the coping outer faces, drawn 1 cm inside them
HOLE_LY = 529.0
POOL_LX = 800.0                # pool inner half-length (16 m basin)
POOL_LY = 450.0                # pool inner half-width (9 m basin)
FLOOR_TOP = -145.0             # basin floor top, local z (deck top is 0)
WATER_BOT, WATER_TOP = -32.0, -24.0
FLAT_TOL = 200.0               # max traced ground spread under a site, cm
WATER_TOL = 5.0
WANT = 3
MIN_SPACING = 9000.0           # cm between built club centres
CLAIM_TOP = 900.0              # claim/check this far over the deck (palms, festoon poles)
DECK_STEP = 12.0               # deck top sits this far over the highest sampled ground
FOUND_BELOW = 150.0            # plinth starts this far under the lowest sampled ground
MAX_LIGHTS = 12

NAMES = ["STARLIT SWIM", "MIDNIGHT LAGUNA", "ECLIPSE POOL CLUB"]

# Existing materials only, first choice first. Every path below was checked under unreal/Content/
# on this branch. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "basin": ["/Game/City/Plazas/M_PLZ_White"],
    "wetstone": ["/Game/City/Plazas/M_PLZ_StoneDark"],
    "paver": ["/Game/City/StreetLife/M_Lifex_PaverField"],
    "pathband": ["/Game/City/Plazas/M_PLZ_White", "/Game/City/StreetLife/M_Lifex_PaverBorder"],
    "countertop": ["/Game/City/RealBuildings/M_RB_PathGranite", "/Game/City/Plazas/M_PLZ_StoneDark"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass", "/Game/City/Signage/M_SGN_GlowWarm"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "black": ["/Game/City/StreetLife/M_Lifex_Black", "/Game/City/Storefronts/M_SF_Black"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "teal": ["/Game/City/StreetLife/M_Lifex_AwningTeal"],
    "water": ["/Game/City/Plazas/M_PLZ_Water"],
    "coollight": ["/Game/City/Signage/M_SGN_GlowCool", "/Game/City/Signage/M_SGN_GlowWhite"],
    "glowcool": ["/Game/City/Signage/M_SGN_GlowCool"],
    "glowwarm": ["/Game/City/Signage/M_SGN_GlowWarm"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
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
    for path in (PALM, SHRUB, ROUND_PLANTER, TEXT_MAT):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required asset missing: {path}")
    log(f"materials: {len(M)} existing assets loaded, none created; palm, shrub, planter and text material present")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM component)."""
    sm = unreal.load_asset(mesh)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pnscx_ actor to clean up next run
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


NO_SHADOW = ("glow", "water", "bulb", "cool", "glass", "warm")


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
    a.set_actor_label(P + label)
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, local z from the deck top (oz).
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
    """Top z of dry land at x, y: clear.ground, but None over water (or no ground)."""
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
    """The four deck strips (lx0, lx1, ly0, ly1) round the basin hole; ov grows the outer edge
    for a proud cap course and shrinks the hole by the same amount."""
    x0, x1, y0, y1 = LX0 - ov, LX1 + ov, -LYH - ov, LYH + ov
    h0, h1, hy = HOLE_LX0 + ov, HOLE_LX1 - ov, HOLE_LY - ov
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
    n = max(1, int(round((ly1 - ly0) / 250.0)))
    seg = (ly1 - ly0) / n
    for i in range(n):
        a, b = ly0 + i * seg, ly0 + (i + 1) * seg
        f.boxc(f"{tag}_gpathx", "glowcool", lx, (a + b) / 2.0, 1.5, 10.0, seg - 2.0, 3.0)


def bollard(f, tag, lx, ly):
    f.cyl(f"{tag}_body", "black", lx, ly, 0.0, 70.0, 8.0)
    f.cyl(f"{tag}_glow", "bulb", lx, ly, 70.0, 82.0, 8.0)
    f.cyl(f"{tag}_cap", "black", lx, ly, 82.0, 88.0, 9.0)
    bump("bollards")


def lounger(f, tag, lx, ly, yaw=0.0, mk="cream"):
    """A sun lounger whose local +x faces the pool: black frame and legs, fabric cushion,
    hinged raised back at -x (pitch negative lowers the +x end, so the -x end stands high)."""
    g = f.sub(lx, ly, yaw)
    for i in range(6):
        g.box(f"{tag}_slat", "blackmetal", -75.0 + i * 30.0, 0.0, 18.0, 30.0, 26.0, 70.0)
    for dx in (-80.0, 80.0):
        for dy in (-30.0, 30.0):
            g.box(f"{tag}_leg", "blackmetal", dx, dy, 0.0, 18.0, 4.0, 4.0)
    g.box(f"{tag}_cushion", mk, 25.0, 0.0, 30.0, 38.0, 130.0, 64.0)
    g.boxc(f"{tag}_back", mk, -62.0, 0.0, 52.0, 60.0, 64.0, 8.0, pitch=-40.0)
    g.rod(f"{tag}_hinge", "blackmetal", -35.0, 0.0, 40.0, 70.0, 3.0, roll=90.0)
    g.box(f"{tag}_towel", "teal", 55.0, 0.0, 38.0, 41.0, 70.0, 50.0)
    bump("loungers")


def side_table(f, tag, lx, ly):
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, 0.0, 6.0, 14.0)
    f.cyl(f"{tag}_stem", "blackmetal", lx, ly, 6.0, 42.0, 3.0)
    f.cyl(f"{tag}_top", "stonelight", lx, ly, 42.0, 46.0, 22.0)
    bump("side tables")


def umbrella(f, tag, lx, ly, mk):
    """A round poolside umbrella: weighted base, steel pole, hub and finial, eight drooping
    panels whose inner edges meet at the hub."""
    f.cyl(f"{tag}_base", "black", lx, ly, 0.0, 8.0, 22.0)
    f.cyl(f"{tag}_pole", "steel", lx, ly, 8.0, 250.0, 2.5)
    f.cyl(f"{tag}_hub", "steel", lx, ly, 238.0, 252.0, 6.0)
    f.cyl(f"{tag}_finial", "steel", lx, ly, 248.0, 262.0, 4.0)
    for k in range(8):
        a = k * 45.0
        cx, cy = rel(lx, ly, a, 62.0, 0.0)
        f.boxc(f"{tag}_panel", mk, cx, cy, 232.0, 130.0, 100.0, 2.0, yaw=a, pitch=-16.0)
    bump("umbrellas")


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


# ------------------------------------------------------------------ the club build
def build_shell(f, tag, zlo_local):
    """Plinth, dark cap course and individual pavers round the open basin; the glowing path
    inlay and the lit entry path on top of the pavers."""
    for (sx0, sx1, sy0, sy1) in deck_strips(0.0):
        f.box(f"{tag}_plinth", "stone", (sx0 + sx1) / 2.0, (sy0 + sy1) / 2.0, zlo_local, -30.0, sx1 - sx0, sy1 - sy0)
    for (sx0, sx1, sy0, sy1) in deck_strips(4.0):
        f.box(f"{tag}_cap", "darkstone", (sx0 + sx1) / 2.0, (sy0 + sy1) / 2.0, -30.0, -12.0, sx1 - sx0, sy1 - sy0)
    for (sx0, sx1, sy0, sy1) in deck_strips(0.0):
        nx = max(1, int(round((sx1 - sx0) / 112.0)))
        ny = max(1, int(round((sy1 - sy0) / 112.0)))
        for i in range(nx):
            for j in range(ny):
                f.boxc(f"{tag}_paver", "paver", sx0 + (i + 0.5) * (sx1 - sx0) / nx,
                       sy0 + (j + 0.5) * (sy1 - sy0) / ny, -6.0,
                       (sx1 - sx0) / nx - 2.0, (sy1 - sy0) / ny - 2.0, 12.0)
    # Glowing paths: segmented cool strips round the deck edge (butt-jointed corners), with a
    # gap in the south strip where the lit entry path crosses in from the deck edge.
    glow_strip_cross(f, tag, -1650.0, -1015.0, 1015.0)
    glow_strip_cross(f, tag, 1650.0, -1015.0, -710.0)   # the DJ platform covers the middle run
    glow_strip_cross(f, tag, 1650.0, 710.0, 1015.0)
    glow_strip(f, tag, -1650.0, 1650.0, 1020.0)
    glow_strip(f, tag, -1650.0, -1500.0, -1020.0)       # south strip, split at the entry path
    glow_strip(f, tag, -1250.0, 1650.0, -1020.0)
    # Entry path: pale band from the south deck edge to the south glow strip, cool edge strips.
    f.box(f"{tag}_entry_band", "pathband", -1375.0, -1107.5, 0.0, 2.0, 235.0, 185.0)
    f.boxc(f"{tag}_entry_edge_l", "glowcool", -1490.0, -1107.5, 3.5, 10.0, 185.0, 3.0)
    f.boxc(f"{tag}_entry_edge_r", "glowcool", -1260.0, -1107.5, 3.5, 10.0, 185.0, 3.0)
    bollard(f, tag + "_bol_e1", -1520.0, -1080.0)
    bollard(f, tag + "_bol_e2", -1230.0, -1080.0)
    bump("decks")


def build_pool(f, tag):
    """The open rectangular basin: tiled floor and walls, water slab, wet bands, coping on all
    four sides, entry steps at the bar end, bench ledge, underwater lights, ladder."""
    # Floor (spans under the walls to their outer faces) and walls, butted at the corners.
    f.box(f"{tag}_basin_floor", "basin", 0.0, 0.0, FLOOR_TOP - 25.0, FLOOR_TOP, 2 * (POOL_LX + 14.0), 2 * (POOL_LY + 14.0))
    for s in (1.0, -1.0):
        f.box(f"{tag}_basin_wall_end", "basin", s * (POOL_LX + 7.0), 0.0, FLOOR_TOP - 25.0, -2.0, 14.0, 2 * (POOL_LY + 14.0))
        f.box(f"{tag}_basin_wall_side", "basin", 0.0, s * (POOL_LY + 7.0), FLOOR_TOP - 25.0, -2.0, 2 * POOL_LX, 14.0)
    # Water: a slab at the surface over the light floor, 6 cm off the inner walls.
    f.box(f"{tag}_pool_water", "water", 0.0, 0.0, WATER_BOT, WATER_TOP, 2 * (POOL_LX - 6.0), 2 * (POOL_LY - 6.0))
    # Dark wet bands just proud of the inside faces, crossing the waterline.
    for s in (1.0, -1.0):
        f.box(f"{tag}_wet_side", "wetstone", 0.0, s * (POOL_LY - 1.0), -28.0, -12.0, 2 * (POOL_LX - 6.0), 2.0)
        f.box(f"{tag}_wet_end", "wetstone", s * (POOL_LX - 1.0), 0.0, -28.0, -12.0, 2.0, 2 * (POOL_LY - 6.0))
    # Coping: long sides full length, ends butt between their inner faces, 10 cm proud of the
    # pavers and lapping 1 cm into the deck hole so no two faces are coplanar.
    for s in (1.0, -1.0):
        f.box(f"{tag}_coping_side", "limestone", 0.0, s * 480.0, -2.0, 10.0, 1788.0, 100.0)
        f.box(f"{tag}_coping_end", "limestone", s * 844.0, 0.0, -2.0, 10.0, 100.0, 860.0)
    # Submerged entry steps at the bar (-lx) end, treads stepping down into the water.
    for k, top in enumerate((-18.0, -52.0, -86.0, -120.0)):
        f.box(f"{tag}_pool_step", "basin", -782.0 + k * 36.0, 0.0, FLOOR_TOP, top, 36.0, 600.0)
    # Submerged bench ledge along the -ly side wall, corners clear of the end walls.
    f.box(f"{tag}_pool_ledge", "basin", 200.0, -345.0, FLOOR_TOP, -50.0, 800.0, 210.0)
    # Underwater lights: steel-rimmed lenses on the side and DJ-end walls under the surface,
    # kept clear of the steps (lx < -650) and of the bench ledge (lx -200..600 on the -ly wall).
    for ly in (-500.0, 0.0, 500.0):
        f.box(f"{tag}_uw_rim", "steel", ly, POOL_LY - 3.0, -72.0, -60.0, 36.0, 6.0)
        f.box(f"{tag}_uw_lens", "coollight", ly, POOL_LY - 5.0, -69.0, -63.0, 28.0, 8.0)
    f.box(f"{tag}_uw_rim", "steel", -600.0, -(POOL_LY - 3.0), -72.0, -60.0, 36.0, 6.0)
    f.box(f"{tag}_uw_lens", "coollight", -600.0, -(POOL_LY - 5.0), -69.0, -63.0, 28.0, 8.0)
    for ly in (-225.0, 225.0):
        f.box(f"{tag}_uw_rim", "steel", POOL_LX - 3.0, ly, -72.0, -60.0, 6.0, 36.0)
        f.box(f"{tag}_uw_lens", "coollight", POOL_LX - 5.0, ly, -69.0, -63.0, 8.0, 28.0)
    for lx in (-500.0, 0.0, 500.0):
        for ly in (-250.0, 250.0):
            if ly < 0.0 and -200.0 <= lx <= 600.0:
                continue    # the bench ledge covers this floor spot
            f.cyl(f"{tag}_uw_floor", "coollight", lx, ly, FLOOR_TOP, FLOOR_TOP + 2.0, 10.0)
    bump("underwater lights", 10)   # 6 wall lenses + 4 floor uplights (2 floor spots sit under the bench)
    # Steel ladder on the +ly side wall near the DJ end: rails out of the water, rungs, grab
    # rails over the coping down to footed posts standing on the coping.
    for lx in (350.0, 430.0):
        f.cyl(f"{tag}_ladder_rail", "steel", lx, POOL_LY - 12.0, FLOOR_TOP - 1.0, 78.0, 2.6)
        f.rod(f"{tag}_ladder_grab", "steel", lx, 479.0, 78.0, 82.0, 2.6, roll=90.0)
        f.cyl(f"{tag}_ladder_post", "steel", lx, 520.0, 10.0, 78.0, 2.6)
        f.cyl(f"{tag}_ladder_foot", "steel", lx, 520.0, 10.0, 13.0, 8.0)
    for z in (-110.0, -75.0, -40.0):
        f.rod(f"{tag}_ladder_rung", "steel", 390.0, POOL_LY - 12.0, z, 80.0, 2.0, pitch=90.0)
    bump("pools")


def build_bar(f, tag, rng, name):
    """The cocktail bar across the near end: stone counter and pale top, four stools with a
    brass foot rail, back bar with three shelves of necked bottles, lit name on the back panel."""
    # Counter body, pale front panel proud of the pool-side face, pale top overhanging both sides.
    f.box(f"{tag}_bar_body", "darkstone", -1430.0, 0.0, 0.0, 105.0, 140.0, 1200.0)
    f.box(f"{tag}_bar_front", "limestone", -1355.0, 0.0, 15.0, 90.0, 10.0, 1080.0)
    f.box(f"{tag}_bar_top", "countertop", -1430.0, 0.0, 105.0, 113.0, 300.0, 1320.0)
    # Brass foot rail on the customer (+lx) side, under the top overhang, tied into the body.
    f.box(f"{tag}_bar_rail", "brass", -1300.0, 0.0, 32.0, 40.0, 12.0, 1000.0)
    for ly in (-450.0, 450.0):
        f.box(f"{tag}_bar_rail_arm", "brass", -1330.0, ly, 32.0, 40.0, 72.0, 8.0)
    # Four bar stools facing the bar (-lx): foot disc, post, seat.
    for ly in (-420.0, -140.0, 140.0, 420.0):
        f.cyl(f"{tag}_stool_foot", "blackmetal", -1080.0, ly, 0.0, 6.0, 20.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", -1080.0, ly, 6.0, 55.0, 4.0)
        f.cyl(f"{tag}_stool_seat", "navy", -1080.0, ly, 55.0, 63.0, 32.0)
    bump("bar stools", 4)
    # Drinks on the top: bottles at the back, an ice bucket and two glasses at the front.
    for ly in (-300.0, -150.0, 150.0):
        f.cyl(f"{tag}_ctop_bottle", "bottle", -1520.0, ly, 113.0, 140.0, 5.0)
        f.cyl(f"{tag}_ctop_neck", "bottle", -1520.0, ly, 140.0, 148.0, 2.0)
    f.cyl(f"{tag}_ice_bucket", "steel", -1360.0, -450.0, 113.0, 133.0, 16.0)
    f.cyl(f"{tag}_ice_rim", "steel", -1360.0, -450.0, 129.0, 135.0, 17.5)
    for ly in (-140.0, -90.0):
        f.cyl(f"{tag}_drink", "warm", -1360.0, ly, 113.0, 123.0, 4.0)
    # Back bar: dark panel on pilasters, stone cap, three shelves with necked bottles and
    # glow strips under the shelf fronts.
    f.box(f"{tag}_bb_panel", "darkstone", -1729.0, 0.0, 0.0, 330.0, 10.0, 1200.0)
    for ly in (-580.0, 580.0):
        f.box(f"{tag}_bb_pilaster", "blackmetal", -1715.0, ly, 0.0, 330.0, 14.0, 14.0)
    f.box(f"{tag}_bb_cap", "countertop", -1729.0, 0.0, 330.0, 338.0, 22.0, 1232.0)
    for s in range(3):
        z = 70.0 + s * 80.0
        f.box(f"{tag}_bb_shelf_{s}", "countertop", -1695.0, 0.0, z, z + 6.0, 58.0, 1160.0)
        f.box(f"{tag}_bb_strip_{s}", "glowwarm", -1664.0, 0.0, z - 6.0, z, 4.0, 980.0)
        for k in range(9):
            ly = -460.0 + k * 115.0 + rng.uniform(-8.0, 8.0)
            f.cyl(f"{tag}_bb_bottle_{s}_{k}", "bottle", -1687.0, ly, z + 6.0, z + 33.0, 5.0)
            f.cyl(f"{tag}_bb_neck_{s}_{k}", "bottle", -1687.0, ly, z + 33.0, z + 41.0, 2.0)
    # The club's name on the back panel, facing the deck and pool (+lx), clear of the top shelf.
    f.text(tag + "_bar_sign", name, -1722.0, 0.0, 300.0, 40.0, (255, 214, 160))
    bump("cocktail bars")


def build_dj(f, tag, name):
    """The DJ booth at the far end: stepped platform, counter with turntables and mixer, lit
    back wall with the club name facing the pool, angled speaker stacks with cones."""
    # Platform plinth with a granite cap ring, reached by two steps at its front corners.
    f.box(f"{tag}_dj_plat", "stone", 1500.0, 0.0, 0.0, 90.0, 500.0, 1400.0)
    f.box(f"{tag}_dj_platcap", "granite", 1500.0, 0.0, 90.0, 98.0, 520.0, 1420.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_dj_step1", "stone", 1190.0, s * 630.0, 0.0, 45.0, 120.0, 140.0)
        f.box(f"{tag}_dj_step2", "stone", 1220.0, s * 630.0, 45.0, 90.0, 60.0, 140.0)
    # Counter on the platform front: dark body, lit strip on its pool-side face, pale top.
    f.box(f"{tag}_dj_body", "blackmetal", 1335.0, 0.0, 98.0, 198.0, 170.0, 1060.0)
    f.box(f"{tag}_dj_frontglow", "glowcool", 1248.0, 0.0, 150.0, 162.0, 4.0, 1000.0)
    f.box(f"{tag}_dj_top", "countertop", 1350.0, 0.0, 198.0, 206.0, 340.0, 1080.0)
    # Two turntables and a mixer on the top.
    for ly in (-190.0, 190.0):
        f.cyl(f"{tag}_dj_platter", "black", 1350.0, ly, 206.0, 211.0, 19.0)
        f.cyl(f"{tag}_dj_label", "glowwarm", 1350.0, ly, 211.0, 212.0, 7.0)
    f.box(f"{tag}_dj_mixer", "darkmetal", 1350.0, 0.0, 206.0, 216.0, 90.0, 150.0)
    f.boxc(f"{tag}_dj_mixglow", "glowcool", 1303.0, 0.0, 211.0, 4.0, 130.0, 3.0)
    # Back wall behind the booth: dark panel, stone cap, cool glow strip, lit name facing the pool.
    f.box(f"{tag}_dj_back", "black", 1688.0, 0.0, 98.0, 380.0, 16.0, 1400.0)
    f.box(f"{tag}_dj_backcap", "countertop", 1688.0, 0.0, 380.0, 388.0, 28.0, 1424.0)
    f.box(f"{tag}_dj_glowstrip", "glowcool", 1676.0, 0.0, 352.0, 360.0, 4.0, 1300.0)
    f.text(tag + "_dj_sign", name, 1676.0, 0.0, 295.0, 58.0, (190, 225, 255), yaw=180.0)
    # Speaker stacks flanking the booth, toed in toward the pool centre, cones on the -lx faces.
    for s in (1.0, -1.0):
        ly = s * 620.0
        toe = -12.0 * s
        f.box(f"{tag}_spk_base", "darkstone", 1350.0, ly, 98.0, 228.0, 70.0, 70.0, yaw=toe)
        f.rod(f"{tag}_spk_cone", "black", 1312.0, ly, 163.0, 6.0, 24.0, yaw=toe, pitch=90.0)
        f.box(f"{tag}_spk_mid", "darkstone", 1350.0, ly, 228.0, 348.0, 60.0, 60.0, yaw=toe)
        f.rod(f"{tag}_spk_cone2", "black", 1317.0, ly, 288.0, 6.0, 18.0, yaw=toe, pitch=90.0)
        f.box(f"{tag}_spk_top", "blackmetal", 1350.0, ly, 348.0, 428.0, 50.0, 50.0, yaw=toe)
    bump("DJ booths")


def build_sundeck(f, tag):
    """Loungers facing the water along both long sides, side tables, umbrellas behind them,
    planters at the corners, bollards, festoon poles and wires, the club's three lights."""
    for s in (1.0, -1.0):
        yaw = -90.0 if s > 0 else 90.0    # local +x (the foot end) toward the pool
        for i, lx in enumerate((-600.0, -200.0, 200.0, 600.0)):
            lounger(f, f"{tag}_lgr{s}{i}", lx, s * 750.0, yaw=yaw, mk=("cream", "navy", "cream", "navy")[i])
        for i, lx in enumerate((-400.0, 0.0, 400.0)):
            side_table(f, f"{tag}_st{s}{i}", lx, s * 750.0)
        f.box(f"{tag}_towels{s}", "cream", -400.0, s * 750.0, 46.0, 56.0, 36.0, 28.0)
        umbrella(f, f"{tag}_umb{s}a", -400.0, s * 920.0, "cream")
        umbrella(f, f"{tag}_umb{s}b", 400.0, s * 920.0, "navy")
    # Planting: palms in round planters at the DJ corners, big shrubs at the bar corners.
    palm_planter(f, tag + "_palm_l", 1450.0, 850.0)
    palm_planter(f, tag + "_palm_r", 1450.0, -850.0)
    shrub_planter(f, tag + "_shrub_l", -1450.0, 850.0, big=True)
    shrub_planter(f, tag + "_shrub_r", -1450.0, -850.0, big=True)
    # Bollards inside the glow-path corners.
    for sx in (1.0, -1.0):
        for sy in (1.0, -1.0):
            bollard(f, f"{tag}_bol_{sx}{sy}", sx * 1620.0, sy * 980.0)
    # Festoon poles: deck corners plus one pair over each pool end; wires along both long
    # edges and across each pool end, all at pole-top height.
    poles = [(-1700.0, -1100.0), (1700.0, -1100.0), (1700.0, 1100.0), (-1700.0, 1100.0),
             (-850.0, -1050.0), (-850.0, 1050.0), (850.0, -1050.0), (850.0, 1050.0)]
    for i, (lx, ly) in enumerate(poles):
        festoon_pole(f, f"{tag}_fp{i}", lx, ly)
    festoon(f, tag + "_fest_s", (-1700.0, -1100.0, 330.0), (1700.0, -1100.0, 330.0))
    festoon(f, tag + "_fest_n", (-1700.0, 1100.0, 330.0), (1700.0, 1100.0, 330.0))
    festoon(f, tag + "_fest_w", (-850.0, -1050.0, 330.0), (-850.0, 1050.0, 330.0))
    festoon(f, tag + "_fest_e", (850.0, -1050.0, 330.0), (850.0, 1050.0, 330.0))
    bump("festoon poles", len(poles))
    # Night lights: cool over the water, warm at the bar and the DJ booth.
    f.light(f"{tag}_water_light", 0.0, 0.0, 300.0, 800.0, 2200.0, rgb=(150, 200, 255))
    f.light(f"{tag}_bar_light", -1450.0, 0.0, 260.0, 700.0, 2000.0, rgb=(255, 190, 120))
    f.light(f"{tag}_dj_light", 1400.0, 0.0, 300.0, 700.0, 2000.0, rgb=(190, 220, 255))


def build_site(batch, spot, name, rng):
    tag = spot["tag"]
    f = Frame(batch, spot["cx"], spot["cy"], spot["deck"], spot["yaw"])
    build_shell(f, tag, spot["zlo"] - spot["deck"])
    build_pool(f, tag)
    build_bar(f, tag, rng, name)
    build_dj(f, tag, name)
    build_sundeck(f, tag)
    log(f"building '{name}' at ({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f} "
        f"on {spot['where']}: deck top {spot['deck']:.1f}")


# ------------------------------------------------------------------ site search
def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The cardinal yaw facing the district centre (r3_resort's convention)."""
    cx, cy = block_centre(block)
    tx, ty = DP.DISTRICTS["resort"]["centre"]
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


def find_spots(clear):
    """The first WANT accepted spots on resort blocks, one per block, centre-out."""
    found = []
    tally = {}
    blocks = DP.theme_blocks("resort")
    centre = DP.DISTRICTS["resort"]["centre"]
    order = sorted(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                                     block_centre(bl)[1] - centre[1]))
    for block in order:
        if len(found) >= WANT:
            break
        yaw = front_yaw(block)
        cxb, cyb = block_centre(block)
        bx0, bx1, by0, by1 = OP.block(block)
        lim = min(bx1 - bx0, by1 - by0) / 2.0 - max(-LX0, LX1) - 300.0
        offs = [(0.0, 0.0)]
        for step in (1200.0, 2400.0):
            if lim >= step:
                for dx, dy in ((step, 0.0), (-step, 0.0), (0.0, step), (0.0, -step)):
                    offs.append((dx, dy))
        for dx, dy in offs:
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
                                  what=f"night swim club site resort {block}"):
                tally["clearance blocked"] = tally.get("clearance blocked", 0) + 1
                continue
            clear.claim(cx - ex, cx + ex, cy - ey, cy + ey, zlo, deck + CLAIM_TOP)
            tag = f"s{len(found):02d}_"
            found.append({"cx": cx, "cy": cy, "yaw": yaw, "deck": deck, "zlo": zlo, "tag": tag,
                          "where": f"resort block {block}"})
            log(f"site {len(found)}: '{NAMES[len(found) - 1]}' on {block} at ({cx:.0f}, {cy:.0f}) "
                f"yaw {yaw:.0f}, ground {mn:.0f}..{mx:.0f}")
            bump("clubs")
            break  # one club per block; move on so they spread over the resort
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

    batch = Batch()
    for i, spot in enumerate(spots):
        rng = random.Random(8660 + i)
        build_site(batch, spot, NAMES[i], rng)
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
