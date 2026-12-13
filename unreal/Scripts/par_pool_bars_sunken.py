"""par_pool_bars_sunken: sunken pool bars (SWARM.md job 904).

SWARM.md job table, row 904, word for word:
"| 904 | `par_pool_bars_sunken` | Sunken pool bars: a bar sunk into the middle of a resort pool with "
"stools in the water and loungers around (rideable: swimmable) | `ppsbx_` | "
"`City/Paradise/SunkenPoolBars` |  | open |"

SWARM.md, "### Passes on 835-876 and paradise layer 10 (881-917, Dec 13)", word for word (the
part that governs this job):
"898-917 are add-only hangouts for every family, with the same rules as 739-758: own prefix and
folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log
where that finds nothing, invented names, no people, no real brands, no browns on furniture,
never Ryan's tower, clear of every earlier job's pieces. The rideable ones (901 alpine slide,
904 pool bars sunken, 905 trampoline parks, 913 waterpark tower) must be usable by the user.
Anything in the bay stays clear of every boat lane. Every RULES.md pass holds. No final pass."
Nothing here is in the bay, and every site stands on dry traced land off the water.

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."
Dec 13: no final passes on the city yet, photoreal passes go on.

What it builds (label prefix ppsbx_, folder City/Paradise/SunkenPoolBars; engine shapes, existing
project materials and the existing real palm/shrub/planter meshes only, no new assets, nothing
hidden, nothing removed except its own prefix): up to 3 ground-level resort pools, each with a
bar sunk into its middle, on dry flat clear ground in the Lagoon Resort district gardens
(ring 3 southwest E-K x S9-S10, DP.theme_blocks("resort")), one per block, at least 90 m apart,
each an invented named place ("SUNKEN ISLAND", "ATOLL BAR", "LAGOON ISLE"). Each place is one
designed composition on a stone podium deck (38 m x 26 m, individual pavers with joints round
the open basin, dark cap course ring, ashlar-free plinth buried under the lowest traced ground):
- a 25 m x 14 m rectangular resort pool: pale tiled floor, submerged entry steps at the east
  end, a submerged bench ledge along the north wall, ring walls and butt-jointed limestone
  coping, open water split into butted strips round the island (never a slab over the bar),
  underwater wall lenses and floor uplights, and a steel ladder with grab rails over the coping;
- the sunken island bar in the middle: a stone island ring rising out of the basin with a
  bartender's pit sunken 105 cm below the deck inside it (entered by submerged steps through a
  gap in the east wall), a counter ring on top with its top only 32 cm above the water, brass
  foot rails under the water on the swimmers' side, a dark central core with three bottle
  shelves on both faces, a lit invented-name board on both faces, a slatted shade canopy on
  posts standing in the water at the island corners, pendant globes over the counter, drinks,
  an ice bucket, a shaker and a till on the top;
- stools in the water: eight submerged pedestal stools along the long sides and two at the
  west end, feet and posts standing on the basin floor, seats 20 cm under the surface, with a
  submerged standing ledge round the island at their feet;
- loungers facing the water along both long deck sides (not in it), with side tables and
  umbrellas behind them; palm planters at the deck corners by the coping, shrub planters
  flanking the east entry path; a glowing segmented inlay round the deck edge, a lit entry
  path with bollards at the east end, festoon strings on poles round the deck, and warm/cool
  shadowless point lights (2 per place, 6 total).
Repeated parts are instanced (one ISM actor per part, material and place). No people, no real
brands, no browns on furniture (bark/soil only inside planters, carried by the palm/shrub
meshes themselves). The pool is swimmable: the water ring round the island is open on all
four sides, the entry steps and ladder get a player in, and the basin is 120 cm deep.

Where (found at run time, nothing guessed in advance): candidate centres on resort blocks,
centre-out per block nearest the resort centre first, yaw facing the district centre
(cardinal). Every candidate must pass, in order: River Walk keep-out clear at centre and
footprint corners; dry traced land (never bay water) on a 7 x 5 grid over the deck with at
most 200 cm of spread; at least 90 m from a place already built this run; and a clear
`city_clear.Clearance` box from below the plinth to 10 m over the deck. The footprint is
claimed before building, and city_clear is the real guard against every earlier job's pieces
(a spot taken by an earlier pool, hotel or cabana row fails clearance and is skipped).
Anything failing is skipped and logged.

Safety: the only actors ever destroyed are ppsbx_* from a previous run, and only after every
reused asset path has loaded (a missing asset stops the run before anything is destroyed).
Nothing existing is moved, rotated, rescaled, re-materialled, hidden or deleted; this job
hides nothing.

Run in the live editor (PC session only, after the resort district 198 is built):
    py "Scripts/par_pool_bars_sunken.py"
Log: par_pool_bars_sunken.txt next to this script. Safe to re-run: same sites, same pieces.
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

P = "ppsbx_"
FOLDER = "City/Paradise/SunkenPoolBars"

LX0, LX1 = -1900.0, 1900.0     # deck footprint along lx (+lx = entry end)
LYH = 1300.0                   # deck half-width along ly
HOLE_LX, HOLE_LY = 1340.0, 800.0    # deck hole: the coping outer faces
POOL_LX = 1250.0               # pool inner half-length (25 m basin)
POOL_LY = 700.0                # pool inner half-width (14 m basin)
FLOOR_TOP = -150.0             # basin floor top, local z (deck top is 0)
WATER_BOT, WATER_TOP = -38.0, -30.0
ILX, ILY = 520.0, 260.0        # island bar outer half extents
PIT_LX, PIT_LY = 480.0, 220.0  # bartender pit inner half extents
PIT_FLOOR = -105.0             # sunken bartender floor top (105 below deck, 75 below water)
CTR_BOT, CTR_TOP = -8.0, 2.0   # counter top slab (107 cm above the pit floor, 32 above water)
FLAT_TOL = 200.0               # max traced ground spread under a site, cm
WATER_TOL = 5.0
WANT = 3
MIN_SPACING = 9000.0           # cm between built place centres
CLAIM_TOP = 1000.0             # claim/check this far over the deck (palms, festoon poles)
DECK_STEP = 12.0               # deck top sits this far over the highest sampled ground
FOUND_BELOW = 150.0            # plinth starts this far under the lowest sampled ground
MAX_LIGHTS = 12

NAMES = ["SUNKEN ISLAND", "ATOLL BAR", "LAGOON ISLE"]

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
    for path in (PALM, SHRUB, ROUND_PLANTER, TEXT_MAT, CUBE, CYL, SPHERE):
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


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM component)."""
    sm = unreal.load_asset(mesh)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a ppsbx_ actor to clean up next run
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
    """A local frame: lx along the pool, ly across, local z from the deck top (oz).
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
    """The four deck strips (lx0, lx1, ly0, ly1) round the basin hole; ov grows the outer edge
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


def water_stool(f, tag, lx, ly, mk):
    """A pedestal stool standing in the pool: foot disc on the basin floor, post rising
    through the water, cushion seat 20 cm under the surface, foot disc on the post."""
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, FLOOR_TOP, FLOOR_TOP + 10.0, 26.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, FLOOR_TOP + 10.0, -62.0, 5.0)
    f.cyl(f"{tag}_footring", "steel", lx, ly, -98.0, -94.0, 16.0)
    f.cyl(f"{tag}_seat", mk, lx, ly, -62.0, -50.0, 30.0)
    bump("water stools")


# ------------------------------------------------------------------ the place build
def build_shell(f, tag, zlo_local):
    """Plinth, dark cap course and individual pavers round the open basin; the glowing path
    inlay and the lit entry path on top of the pavers."""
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
    # Glowing paths: segmented cool strips round the deck edge (butt-jointed corners), with a
    # gap in the east strip where the lit entry path crosses in from the deck edge.
    glow_strip_cross(f, tag, -1750.0, -1175.0, 1175.0)
    glow_strip_cross(f, tag, 1750.0, -1175.0, -150.0)
    glow_strip_cross(f, tag, 1750.0, 150.0, 1175.0)
    glow_strip(f, tag, -1750.0, 1750.0, 1180.0)
    glow_strip(f, tag, -1750.0, 1750.0, -1180.0)
    # Entry path: pale band from the east deck edge to the coping, crossing the glow line.
    f.box(f"{tag}_entry_band", "pathband", 1620.0, 0.0, 0.0, 2.0, 560.0, 180.0)
    bollard(f, tag + "_bol_e1", 1820.0, 170.0)
    bollard(f, tag + "_bol_e2", 1820.0, -170.0)
    bump("decks")


def build_pool(f, tag):
    """The open rectangular basin: tiled floor and walls, the water ring round the island in
    butt-jointed strips, entry steps, bench ledge, underwater lights and the ladder."""
    # Floor (spans under the walls to their outer faces) and walls, butted at the corners.
    f.box(f"{tag}_basin_floor", "basin", 0.0, 0.0, FLOOR_TOP - 25.0, FLOOR_TOP,
          2 * (POOL_LX + 14.0), 2 * (POOL_LY + 14.0))
    for s in (1.0, -1.0):
        f.box(f"{tag}_basin_wall_end", "basin", s * (POOL_LX + 7.0), 0.0, FLOOR_TOP - 25.0, -2.0,
              14.0, 2 * (POOL_LY + 14.0))
        f.box(f"{tag}_basin_wall_side", "basin", 0.0, s * (POOL_LY + 7.0), FLOOR_TOP - 25.0, -2.0,
              2 * POOL_LX, 14.0)
    # Water: four strips butted edge to edge round the island footprint (ILX x ILY), each
    # stopping 6 cm short of the basin walls. No strip runs over the island or its pit.
    f.box(f"{tag}_pool_water_n", "water", 0.0, (ILY + POOL_LY - 6.0) / 2.0, WATER_BOT, WATER_TOP,
          2 * (POOL_LX - 6.0), POOL_LY - 6.0 - ILY)
    f.box(f"{tag}_pool_water_s", "water", 0.0, -(ILY + POOL_LY - 6.0) / 2.0, WATER_BOT, WATER_TOP,
          2 * (POOL_LX - 6.0), POOL_LY - 6.0 - ILY)
    f.box(f"{tag}_pool_water_w", "water", -(ILX + POOL_LX - 6.0) / 2.0, 0.0, WATER_BOT, WATER_TOP,
          POOL_LX - 6.0 - ILX, 2 * ILY)
    f.box(f"{tag}_pool_water_e", "water", (ILX + POOL_LX - 6.0) / 2.0, 0.0, WATER_BOT, WATER_TOP,
          POOL_LX - 6.0 - ILX, 2 * ILY)
    # Dark wet bands just proud of the inside faces, crossing the waterline.
    for s in (1.0, -1.0):
        f.box(f"{tag}_wet_side", "wetstone", 0.0, s * (POOL_LY - 1.0), -38.0, -18.0,
              2 * (POOL_LX - 6.0), 2.0)
        f.box(f"{tag}_wet_end", "wetstone", s * (POOL_LX - 1.0), 0.0, -38.0, -18.0,
              2.0, 2 * (POOL_LY - 6.0))
    # Coping as ~170 cm butt-jointed blocks with 2 cm joints (never one stretched stone):
    # long sides full length, ends butt between their inner faces at the hole edge.
    for s in (1.0, -1.0):
        nseg = 16
        seg = 2 * HOLE_LX / nseg
        for i in range(nseg):
            f.box(f"{tag}_coping_side", "limestone", -HOLE_LX + (i + 0.5) * seg, s * 750.0,
                  -2.0, 10.0, seg - 2.0, 100.0)
        nseg = 8
        seg = 2 * POOL_LY / nseg
        for i in range(nseg):
            f.box(f"{tag}_coping_end", "limestone", s * 1290.0, -POOL_LY + (i + 0.5) * seg,
                  -2.0, 10.0, 100.0, seg - 2.0)
    # Submerged entry steps at the east (+lx) end, treads stepping down west into the water.
    for k, top in enumerate((-35.0, -70.0, -105.0, -140.0)):
        f.box(f"{tag}_pool_step", "basin", 1227.5 - k * 45.0, 0.0, FLOOR_TOP, top, 45.0, 500.0)
    # Submerged bench ledge along the north wall, clear of the end walls.
    f.box(f"{tag}_pool_ledge", "basin", 200.0, 630.0, FLOOR_TOP, -75.0, 800.0, 140.0)
    # Underwater lights: steel-rimmed lenses on the side walls under the surface, kept clear
    # of the steps (lx > 1050) and above the bench ledge (top -75 on the north wall).
    for lx in (-600.0, 0.0, 600.0):
        f.box(f"{tag}_uw_rim", "steel", lx, POOL_LY - 3.0, -72.0, -60.0, 36.0, 6.0)
        f.box(f"{tag}_uw_lens", "coollight", lx, POOL_LY - 5.0, -69.0, -63.0, 28.0, 8.0)
        f.box(f"{tag}_uw_rim", "steel", lx, -(POOL_LY - 3.0), -72.0, -60.0, 36.0, 6.0)
        f.box(f"{tag}_uw_lens", "coollight", lx, -(POOL_LY - 5.0), -69.0, -63.0, 28.0, 8.0)
    for ly in (-450.0, 450.0):
        f.box(f"{tag}_uw_rim", "steel", POOL_LX - 3.0, ly, -72.0, -60.0, 6.0, 36.0)
        f.box(f"{tag}_uw_lens", "coollight", POOL_LX - 5.0, ly, -69.0, -63.0, 8.0, 28.0)
    for lx in (-900.0, 0.0, 900.0):
        for ly in (-450.0, 450.0):
            f.cyl(f"{tag}_uw_floor", "coollight", lx, ly, FLOOR_TOP, FLOOR_TOP + 2.0, 10.0)
    bump("underwater lights", 14)   # 8 wall lenses + 6 floor uplights
    # Steel ladder on the south wall near the west end: rails out of the water, rungs, grab
    # rails over the coping down to footed posts standing on the coping.
    for lx in (-950.0, -870.0):
        f.cyl(f"{tag}_ladder_rail", "steel", lx, -(POOL_LY - 12.0), FLOOR_TOP - 1.0, 78.0, 2.6)
        f.rod(f"{tag}_ladder_grab", "steel", lx, -734.0, 78.0, 100.0, 2.6, roll=90.0)
        f.cyl(f"{tag}_ladder_post", "steel", lx, -780.0, 10.0, 78.0, 2.6)
        f.cyl(f"{tag}_ladder_foot", "steel", lx, -780.0, 10.0, 13.0, 8.0)
    for z in (-110.0, -75.0, -40.0):
        f.rod(f"{tag}_ladder_rung", "steel", -910.0, -(POOL_LY - 12.0), z, 80.0, 2.0, pitch=90.0)
    bump("pools")


def build_island(f, tag, rng, name):
    """The sunken island bar in the middle of the pool: stone ring walls out of the basin,
    the bartender pit sunk below the waterline inside them, the counter ring, the central
    bottle core with lit name boards, the shade canopy on posts in the water, submerged
    standing ledges and foot rails, and the stools in the water facing the counter."""
    # Island walls (40 cm) from the basin floor to the underside of the counter top.
    # The east wall is two segments with a 140 cm gap for the bartender's access steps.
    for s in (1.0, -1.0):
        f.box(f"{tag}_isl_wall", "darkstone", 0.0, s * 240.0, FLOOR_TOP, CTR_BOT, 2 * ILX, 40.0)
    f.box(f"{tag}_isl_wall_w", "darkstone", -500.0, 0.0, FLOOR_TOP, CTR_BOT, 40.0, 2 * PIT_LY)
    for s in (1.0, -1.0):
        f.box(f"{tag}_isl_wall_e", "darkstone", 500.0, s * 145.0, FLOOR_TOP, CTR_BOT, 40.0, 150.0)
    # Wet bands proud of the island's outer faces, crossing the waterline.
    for s in (1.0, -1.0):
        f.box(f"{tag}_isl_wet", "wetstone", 0.0, s * (ILY + 1.0), -38.0, -18.0, 2 * (ILX - 6.0), 2.0)
    f.box(f"{tag}_isl_wet_w", "wetstone", -(ILX + 1.0), 0.0, -38.0, -18.0, 2.0, 2 * (ILY - 6.0))
    for s in (1.0, -1.0):
        f.box(f"{tag}_isl_wet_e", "wetstone", ILX + 1.0, s * 145.0, -38.0, -18.0, 2.0, 150.0)
    # Bartender pit floor, inset 2 cm from the outer faces so nothing is coplanar with them.
    f.box(f"{tag}_pit_floor", "granite", 0.0, 0.0, PIT_FLOOR - 20.0, PIT_FLOOR,
          2 * ILX - 4.0, 2 * ILY - 4.0)
    # Access steps up through the east gap: basin floor, low tread, mid tread flush with the
    # pit floor at the island face.
    f.box(f"{tag}_pit_step_lo", "granite", 580.0, 0.0, FLOOR_TOP, -128.0, 40.0, 140.0)
    f.box(f"{tag}_pit_step_mid", "granite", 539.0, 0.0, FLOOR_TOP, PIT_FLOOR, 42.0, 140.0)
    # Submerged standing ledges round the island for swimmers at the counter.
    for s in (1.0, -1.0):
        f.box(f"{tag}_stand_ledge", "basin", 0.0, s * 295.0, -130.0, -115.0, 920.0, 70.0)
        f.box(f"{tag}_stand_ledge_e", "basin", 555.0, s * 145.0, -130.0, -115.0, 70.0, 150.0)
    f.box(f"{tag}_stand_ledge_w", "basin", -555.0, 0.0, -130.0, -115.0, 70.0, 360.0)
    # Pit linings just proud of the inner faces, from the pit floor to the counter underside.
    for s in (1.0, -1.0):
        f.box(f"{tag}_pit_lining", "darkmetal", 0.0, s * (PIT_LY - 3.0), PIT_FLOOR, CTR_BOT, 960.0, 6.0)
        f.box(f"{tag}_pit_lining_e", "darkmetal", PIT_LX - 3.0, s * 142.0, PIT_FLOOR, CTR_BOT, 6.0, 144.0)
    f.box(f"{tag}_pit_lining_w", "darkmetal", -(PIT_LX - 3.0), 0.0, PIT_FLOOR, CTR_BOT, 6.0, 428.0)
    # Counter top ring (granite, ~180 cm butt-jointed slabs): long sides full length, west
    # end one slab butt between them, east end in two segments leaving the access gap open.
    for s in (1.0, -1.0):
        nseg = 6
        seg = 1080.0 / nseg
        for i in range(nseg):
            f.box(f"{tag}_ctr_top", "countertop", -540.0 + (i + 0.5) * seg, s * 240.0,
                  CTR_BOT, CTR_TOP, seg - 2.0, 90.0)
        f.box(f"{tag}_ctr_top_e", "countertop", 500.0, s * 132.5, CTR_BOT, CTR_TOP, 90.0, 125.0)
    f.box(f"{tag}_ctr_top_w", "countertop", -500.0, 0.0, CTR_BOT, CTR_TOP, 90.0, 390.0)
    # Counter front panels (limestone, ~165 cm butt-jointed blocks) proud of the outer
    # faces, tucked under the top overhang.
    for s in (1.0, -1.0):
        nseg = 6
        seg = 1000.0 / nseg
        for i in range(nseg):
            f.box(f"{tag}_ctr_front", "limestone", -500.0 + (i + 0.5) * seg, s * 263.0,
                  -28.0, -6.0, seg - 2.0, 10.0)
        f.box(f"{tag}_ctr_front_e", "limestone", 523.0, s * 132.5, -28.0, -6.0, 10.0, 125.0)
    for i in range(2):
        f.box(f"{tag}_ctr_front_w", "limestone", -523.0, -190.0 + (i + 0.5) * 190.0,
              -28.0, -6.0, 10.0, 188.0)
    # Brass foot rails on the swimmers' side, bracketed off the island faces under the water.
    for s in (1.0, -1.0):
        f.rod(f"{tag}_footrail", "brass", 0.0, s * 300.0, -75.0, 880.0, 2.5, pitch=90.0)
        for lx in (-300.0, 0.0, 300.0):
            f.box(f"{tag}_footrail_brk", "brass", lx, s * 280.0, -78.0, -72.0, 6.0, 40.0)
    f.rod(f"{tag}_footrail_w", "brass", -595.0, 0.0, -75.0, 300.0, 2.5, roll=90.0)
    for ly in (-110.0, 110.0):
        f.box(f"{tag}_footrail_wbrk", "brass", -575.0, ly, -78.0, -72.0, 40.0, 6.0)
    # Central core: dark stone body on the pit floor, brass trim bands on both faces, three
    # bottle shelves per face, a lit name board over the top shelf, granite cap.
    f.box(f"{tag}_core", "darkstone", 0.0, 0.0, PIT_FLOOR, 162.0, 360.0, 180.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_core_trim", "brass", 0.0, s * 93.0, 38.0, 44.0, 368.0, 6.0)
        f.box(f"{tag}_core_trim", "brass", 0.0, s * 93.0, 108.0, 114.0, 368.0, 6.0)
    for s in (1.0, -1.0):
        for si, shelf_top in enumerate((-6.0, 64.0, 134.0)):
            f.box(f"{tag}_core_shelf_{si}", "darkmetal", 0.0, s * 118.0, shelf_top - 6.0, shelf_top, 320.0, 56.0)
            for lx in (-120.0, 120.0):
                f.box(f"{tag}_core_bracket", "blackmetal", lx, s * 104.0, shelf_top - 18.0, shelf_top - 6.0, 8.0, 28.0)
            for k in range(7):
                lx = -144.0 + k * 48.0 + rng.uniform(-6.0, 6.0)
                f.cyl(f"{tag}_core_bottle", "bottle", lx, s * 118.0, shelf_top, shelf_top + 26.0, 4.0)
                f.cyl(f"{tag}_core_neck", "bottle", lx, s * 118.0, shelf_top + 26.0, shelf_top + 34.0, 1.8)
        # Name board over the top shelf (top bottle at 168, board from 168), with a warm
        # glow strip across the cap front below it.
        f.box(f"{tag}_core_board", "blackmetal", 0.0, s * 97.0, 168.0, 206.0, 340.0, 14.0)
        f.box(f"{tag}_core_boardglow", "glowwarm", 0.0, s * 113.0, 166.0, 172.0, 320.0, 6.0)
        f.text(f"{tag}_core_sign{'_n' if s > 0 else '_s'}", name, 0.0, s * 106.0, 187.0, 30.0,
               (255, 214, 160), yaw=90.0 if s > 0 else 270.0)
    f.box(f"{tag}_core_cap", "granite", 0.0, 0.0, 162.0, 172.0, 400.0, 220.0)
    # Shade canopy: footings and posts in the water at the island corners, perimeter beams
    # butt-jointed at the corners, open slats on top, pendants over the long counters.
    for sx in (1.0, -1.0):
        for sy in (1.0, -1.0):
            f.cyl(f"{tag}_can_foot", "stone", sx * 560.0, sy * 300.0, FLOOR_TOP, -120.0, 20.0)
            f.cyl(f"{tag}_can_post", "blackmetal", sx * 560.0, sy * 300.0, -120.0, 285.0, 5.0)
            f.cyl(f"{tag}_can_collar", "steel", sx * 560.0, sy * 300.0, -38.0, -30.0, 8.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_can_beam", "blackmetal", 0.0, s * 300.0, 285.0, 299.0, 1240.0, 14.0)
        f.box(f"{tag}_can_beam_e", "blackmetal", s * 560.0, 0.0, 285.0, 299.0, 14.0, 586.0)
    for k in range(9):
        ly = -240.0 + k * 60.0
        f.box(f"{tag}_can_slat", "darkmetal", 0.0, ly, 299.0, 307.0, 1180.0, 20.0)
    for lx in (-250.0, 250.0):
        for s in (1.0, -1.0):
            f.cyl(f"{tag}_pend_rod", "black", lx, s * 240.0, 224.0, 299.0, 1.6)
            f.ell(f"{tag}_pend_globe", "bulb", lx, s * 240.0, 216.0, 9.0, 9.0, 11.0)
    # Stools in the water: four along each long side facing the counter, two at the west end.
    for i, lx in enumerate((-360.0, -120.0, 120.0, 360.0)):
        water_stool(f, f"{tag}_stool_n{i}", lx, 420.0, "cream" if i % 2 == 0 else "navy")
        water_stool(f, f"{tag}_stool_s{i}", lx, -420.0, "navy" if i % 2 == 0 else "cream")
    water_stool(f, tag + "_stool_w0", -650.0, 110.0, "cream")
    water_stool(f, tag + "_stool_w1", -650.0, -110.0, "navy")
    # Drinks on the counter top in front of the long-side stools, an ice bucket, a shaker,
    # and a till on the west counter with its screen facing the bartender pit.
    for lx in (-360.0, 120.0):
        for s in (1.0, -1.0):
            f.cyl(f"{tag}_ctr_glass", "warm", lx, s * 240.0, CTR_TOP, CTR_TOP + 10.0, 3.2)
    f.cyl(f"{tag}_ice_bucket", "steel", -420.0, 240.0, CTR_TOP, CTR_TOP + 20.0, 14.0)
    f.cyl(f"{tag}_ice_rim", "steel", -420.0, 240.0, CTR_TOP + 16.0, CTR_TOP + 22.0, 15.5)
    f.cyl(f"{tag}_shaker", "steel", 420.0, -240.0, CTR_TOP, CTR_TOP + 20.0, 5.0)
    f.cyl(f"{tag}_shaker_cap", "blackmetal", 420.0, -240.0, CTR_TOP + 16.0, CTR_TOP + 24.0, 3.5)
    f.box(f"{tag}_till", "blackmetal", -475.0, 0.0, CTR_TOP, CTR_TOP + 22.0, 40.0, 36.0)
    f.box(f"{tag}_till_screen", "glowwarm", -453.0, 0.0, CTR_TOP + 8.0, CTR_TOP + 22.0, 4.0, 34.0)
    bump("island bars")
    # Lights: warm over the island under the canopy, cool over the east water.
    f.light(f"{tag}_isl_light", 0.0, 0.0, 240.0, 700.0, 1500.0, rgb=(255, 205, 150))
    f.light(f"{tag}_pool_light", 900.0, 0.0, 260.0, 600.0, 1800.0, rgb=(150, 200, 255))


def build_sundeck(f, tag):
    """Loungers facing the water along both long sides, side tables, umbrellas behind them,
    palm planters at the coping corners, shrub planters flanking the entry, festoon poles
    and wires round the deck."""
    for s in (1.0, -1.0):
        yaw = -90.0 if s > 0 else 90.0    # local +x (the foot end) toward the pool
        for i, lx in enumerate((-900.0, -300.0, 300.0, 900.0)):
            lounger(f, f"{tag}_lgr{s}{i}", lx, s * 1020.0, yaw=yaw, mk=("cream", "navy", "cream", "navy")[i])
        for i, lx in enumerate((-600.0, 0.0, 600.0)):
            side_table(f, f"{tag}_st{s}{i}", lx, s * 1020.0)
        umbrella(f, f"{tag}_umb{s}a", -600.0, s * 1140.0, "cream")
        umbrella(f, f"{tag}_umb{s}b", 600.0, s * 1140.0, "navy")
    for sx in (1.0, -1.0):
        for sy in (1.0, -1.0):
            palm_planter(f, f"{tag}_palm_{sx}{sy}", sx * 1450.0, sy * 900.0)
    shrub_planter(f, tag + "_shrub_w", -1650.0, 0.0, big=True)
    shrub_planter(f, tag + "_shrub_e1", 1620.0, 260.0)
    shrub_planter(f, tag + "_shrub_e2", 1620.0, -260.0)
    poles = [(-1700.0, -1100.0), (1700.0, -1100.0), (1700.0, 1100.0), (-1700.0, 1100.0)]
    for i, (lx, ly) in enumerate(poles):
        festoon_pole(f, f"{tag}_fp{i}", lx, ly)
    festoon(f, tag + "_fest_s", (-1700.0, -1100.0, 330.0), (1700.0, -1100.0, 330.0))
    festoon(f, tag + "_fest_n", (-1700.0, 1100.0, 330.0), (1700.0, 1100.0, 330.0))
    festoon(f, tag + "_fest_w", (-1700.0, -1100.0, 330.0), (-1700.0, 1100.0, 330.0))
    festoon(f, tag + "_fest_e", (1700.0, -1100.0, 330.0), (1700.0, 1100.0, 330.0))
    bump("festoon poles", len(poles))


def build_site(batch, spot, name, rng):
    tag = spot["tag"]
    f = Frame(batch, spot["cx"], spot["cy"], spot["deck"], spot["yaw"])
    build_shell(f, tag, spot["zlo"] - spot["deck"])
    build_pool(f, tag)
    build_island(f, tag, rng, name)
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


def candidate_offsets(lim):
    """Centre-out offsets on a 1200 cm grid, nearest first, kept inside the block square."""
    offs = [(dx, dy) for dx in (-2400.0, -1200.0, 0.0, 1200.0, 2400.0)
            for dy in (-2400.0, -1200.0, 0.0, 1200.0, 2400.0)
            if max(abs(dx), abs(dy)) <= lim]
    offs.sort(key=lambda o: (math.hypot(o[0], o[1]), o[0], o[1]))
    return offs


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
                                  what=f"sunken pool bar site resort {block}"):
                tally["clearance blocked"] = tally.get("clearance blocked", 0) + 1
                continue
            clear.claim(cx - ex, cx + ex, cy - ey, cy + ey, zlo, deck + CLAIM_TOP)
            tag = f"s{len(found):02d}_"
            found.append({"cx": cx, "cy": cy, "yaw": yaw, "deck": deck, "zlo": zlo, "tag": tag,
                          "where": f"resort block {block}"})
            log(f"site {len(found)}: '{NAMES[len(found) - 1]}' on {block} at ({cx:.0f}, {cy:.0f}) "
                f"yaw {yaw:.0f}, ground {mn:.0f}..{mx:.0f}")
            bump("places")
            break  # one place per block; move on so they spread over the resort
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
        rng = random.Random(9040 + i)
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
