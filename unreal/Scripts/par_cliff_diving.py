"""par_cliff_diving: a cliff-diving cove where the coast hills meet deep water (job 396).

SWARM.md job table, row 396, word for word:
"| 396 | `par_cliff_diving` | A cliff-diving cove where the coast hills meet deep water: three jump platforms at
different heights, a ladder back up, a rock-ledge bar | `pcdx_` | `City/Paradise/CliffDiving` |  | open |"

SWARM.md, "### Water and Vegas touches (396-405, Dec 13): add-only", word for word (the part that governs this job):
"Still Ryan's utopia rule, in new places only. Additions only, your own prefix and folder, `city_clear.Clearance` before
every piece, stand on `clear.ground(x, y)` ... 396, 397, 398 and 401 stay off the River Walk keep-out (`rw_keepout.py`),
shipping lanes, the port piers and the marina berths, and never cut a beach built by 318-323 or a pier from 392. ...
396 keeps clear of the cliff bars (383) and hot springs (395). Every RULES.md pass holds (bug pass, cleanup pass,
photoreal bar, cross-check by another AI family)."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang out like
clubs, bars, pubs, lounges rooftop views (like Athens!)..."

Photoreal pass (job 441, `pass_par_cliff_diving`, edits this script in place, same prefix `pcdx_` and
folder): keeps every placement of job 396 unless plainly wrong, and fixes the pieces that would not
pass for a photo up close: the rock lip is now stacked real SM_Wallx_Stone riprap stones (tilted,
deterministic per stone) instead of columns of smooth ellipsoids; planter shrubs are the real
SM_ext_shrub mesh instead of smooth blobs, and the palm turns with each planter; festoon bulbs are
spheres hanging on the wire (the old cubes floated 2.5 cm under it) on footed poles; the back-bar
posts and glow strip now touch the back panel, the shelves carry under-shelf strips and necked
bottles in bottle glass instead of glowing cylinders, and the counter gets a foot rail; the sofa
back cushions recline the right way (pitch sign, SWARM fix 152) and the telescope points up at the
sea with a mount head, eyepiece and objective rim instead of down at the deck; the pergola strip,
shower head, flag ball and sign lettering now touch what they mount on (text 1 cm off its wall);
the front glass rail moves from 60 cm in from the deck edge to 20 cm (matching the side rails, so
no unguarded ledge stands outside it) and meets the side rails at the corners; the terrace
foundations butt into a closed ring instead of overlapping at the corners, and the pavers, platform
tops and grip strips no longer sit coplanar on their slabs; ladder brackets that floated in mid-air
are replaced by tie rods into the platform tips/cliff and foot discs where a ladder stands on a
platform, the ladder landing gets diagonal braces, and the platform braces are re-pitched to slope
up from the cliff to the slab underside (job 396 had the pitch sign backwards, leaving their outer
ends floating under the tips) and anchored above the platform below so they never pierce it.
Placements moved (logged at the calls): the
front rail line (above), the side table into the gap between the two loungers it serves, and the
sign light out of the pylon volume to in front of its face. The pylon is also widened (150->280 cm)
so its name fits its face. No browns, no people, invented name unchanged. There is no sofa, lounger,
ladder or jump-platform mesh in Content (checked), so those pieces keep their assembled construction,
tightened as above.

What it builds (label prefix pcdx_, folder City/Paradise/CliffDiving; engine shapes and existing
materials and meshes only, no new assets): one cliff-diving cove on the bay coast where the hills drop
into deep water:
- a natural rock lip of stacked real riprap stones round the cove, from below the waterline up to
  the cliff edge (kept low in the middle, under the lowest platform);
- a stone bar terrace on the rock ledge at the top of the cliff: paver deck, a bar under a pergola (counter, stools,
  back bar with lit bottles), a fire-table lounge with facing sofas, a dining set, two loungers, planters with palms
  and shrubs, festoon lights, a telescope, a shower, a dive flag, a lit invented-name pylon ("KATERVA COVE"), glass
  rails over the water and warm shadowless night lights;
- three jump platforms cantilevered from the cliff at different heights (scaled to the cliff, roughly 2.7-18 m over
  the water), each a concrete slab with a stone top, steel edge trim, anti-slip strips, side rails and steel
  under-beams with diagonal braces into the rock;
- steel ladders: from the water up to the lowest platform, between the platforms, and from the top platform up to
  the terrace.

Where (found at run time, nothing guessed in advance): the far-coast hill ring round the bay, radial spokes every
12 deg from -36 to 180 deg at radii 44000..62000 cm, facing the bay (the tower). Headings within 26 deg of the
ship-channel heading (HC 40 deg, the shipping lane) are excluded. Every candidate must pass, in order: River Walk
keep-out at centre and all four footprint corners (rw_keepout.py), outside the port search box, at least 3000 cm
from another job's actors (cliff bars pcbx_, hot springs phsx_, the beach clubs, the boardwalk pier, the marina and
port), dry traced ground at every terrace sample with at most 1100 cm range, a cliff at least 650 cm high, and water
or falling ground in front on at least 7 of 9 sample lines (at least 4 of them real water), so it really is a cove
over deep water. Anything failing a test, or blocked by city_clear.Clearance, is skipped and logged.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pcdx_, and nothing else. It never
  moves, hides, re-materials or deletes anything it did not make. Its "Removes" is nothing; it hides nothing.
  Materials are all loaded and checked before anything is destroyed.
- Every group (terrace, rock lip, dive structure) is checked with city_clear.Clearance.is_clear before anything is
  placed for it and claimed afterwards. Repeated parts are instanced (one ISM actor per part and material).
- Units are centimetres, z is up. Heights come from traced ground only (`clear.ground`), never a guessed height.
  No people, no real brands, invented names only, no browns. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_cliff_diving.py"
Log: par_cliff_diving.txt next to this script.
Model: Muse Ember 1.1 Free (job 396 original by SubQ Savant; job 441 photoreal pass)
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

P = "pcdx_"
FOLDER = "City/Paradise/CliffDiving"

WATER_Z = -3750.0
HC = 40.0                    # ship-channel heading, degrees (city_ocean.py)
BAY_HEADINGS = tuple(float(h) for h in range(-36, 181, 12))
BAY_RADII = (44000.0, 50000.0, 56000.0, 62000.0)
CHANNEL_EXCL = 26.0          # deg around HC excluded: the shipping lane and its falloff
PORT_BOX = (9000.0, 25000.0, 11000.0, 33000.0)   # district_plan.PORT_SEARCH grown by 3 km
KEEP_OFF = 3000.0           # cm from another job's actors
MAXSITES = 1

# Other jobs whose pieces share this coast or water; stay KEEP_OFF clear of all of them. Only jobs
# whose pieces can read as flat surfaces (beaches, piers, pontoons) or the same coast family need
# listing here: city_clear already blocks on anything tall, and a prefix whose ISM bounds cover a
# whole district would skip every site for nothing.
OTHER_PREFIXES = (
    "pcbx_", "phsx_", "bchbx_", "bchnx_", "bchex_", "bchfx_", "bchcx_", "bchrx_",
    "pbwx_", "marx_", "portx_", "pwtx_", "pbgx_", "pisx_", "plhx_", "pzlx_", "phlx_",
)

TERR_LX0, TERR_LX1 = -1200.0, 0.0     # terrace: local x (toward the water is +x)
TERR_LY = 1300.0                     # terrace half-width along the shore
SAMPLE_LX = (-1100.0, -850.0, -600.0, -350.0, -100.0)
SAMPLE_LY = (-1200.0, -600.0, 0.0, 600.0, 1200.0)
MAX_RANGE = 1100.0          # max traced-ground range over the terrace the foundations can step into
FOUND_BELOW = 120.0         # foundations start this far under the lowest traced ground
MIN_CLIFF = 650.0           # cm from the terrace deck down to the water surface
FRONT_LX = (1400.0, 2000.0, 2600.0)   # in front of the platforms: the cove water test
FRONT_LY = (-1200.0, 0.0, 1200.0)
NEED_WET = 4                # of 9 front samples must be real water
NEED_DROP = 7               # of 9 must be water or falling ground

PLAT_HALF_W = 170.0
PLAT_TIPS = (1300.0, 1450.0, 1600.0)  # high, mid, low platform tip (the lower reaches furthest out)

NAME = "KATERVA COVE"

# Existing materials only. Every path below was checked under unreal/Content on this branch. A key with
# no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle"],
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
}

PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"   # ~1 m strap-leaf shrub, pivot at the soil
STONES = ["/Game/Bay/SeawallDetail/SM_Wallx_Stone%d" % i for i in range(6)]  # real riprap stones, ~1 m, centred (6-7 are slabs)
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

M = {}
LOG = []
COUNT = {}
OTHER_BOXES = []   # (label, x, y, extent x, extent y) for every other job's static mesh component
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
    for path in (PALM, SHRUB, TEXT_MAT) + tuple(STONES):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required asset missing: {path}")
    log(f"materials: {len(M)} existing assets loaded, none created; palm, shrub, stones and text material present")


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pcdx_ actor to clean up next run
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


NO_SHADOW = ("glow", "bulb", "warm")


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
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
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
    """A local offset (lx forward toward the water, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (toward the water/view), ly left, z absolute. Parts take z0..z1."""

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

    def shrub(self, label, lx, ly, z, s=0.75):
        """One real SM_ext_shrub at the soil (lx, ly, z); yaw is deterministic per planter spot."""
        x, y = self.world(lx, ly)
        yaw = float((int(lx * 7) + int(ly * 13)) % 360)
        self.b._put(label, SHRUB, None, xform(x, y, z, self.yaw + yaw, 0.0, 0.0, s, s, s))
        bump("shrubs")

    def rock(self, label, mesh, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        """One real SM_Wallx_Stone riprap stone, centred on (lx, ly, zc), gently tilted."""
        x, y = self.world(lx, ly)
        self.b._put(label, mesh, mk, xform(x, y, zc, self.yaw + yaw, pitch, roll, sx, sy, sz))

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ site search
def ang_diff(a, b):
    """Smallest absolute difference between headings a and b, degrees."""
    return abs((a - b + 180.0) % 360.0 - 180.0)


def bay_candidates():
    """(x, y, yaw, label) on the far-coast hill ring, yaw facing the bay/tower. The shipping-lane
    headings round the ship channel are left out."""
    out = []
    for r in BAY_RADII:
        for h in BAY_HEADINGS:
            if ang_diff(h, HC) < CHANNEL_EXCL:
                continue
            a = math.radians(h)
            x, y = r * math.cos(a), r * math.sin(a)
            yaw = math.degrees(math.atan2(-y, -x))
            out.append((x, y, yaw, f"bay head{h:+.0f} r{r:.0f}"))
    return out


def dry(z):
    """True when a traced ground height is real dry land well over the water."""
    return z is not None and z > WATER_Z + 60.0


def wet(z):
    """True when a traced height is the water surface (or nothing at all)."""
    return z is None or z <= WATER_Z + 60.0


def other_job_boxes():
    """Bounds of every static mesh component of the other jobs that share this coast and water."""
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
    """Axis-aligned world box of a local rectangle."""
    pts = [rel(x, y, yaw, lx, ly) for lx in (lx0, lx1) for ly in (ly0, ly1)]
    return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))


def evaluate(clear, cand):
    """Full site test for one candidate. Returns a plan dict, or None (the skip reason is logged)."""
    x, y, yaw, label = cand
    # River Walk keep-out and the port box first: plain maths, no traces wasted on forbidden ground.
    corners = [rel(x, y, yaw, lx, ly) for lx in (TERR_LX0, TERR_LX1) for ly in (-TERR_LY, TERR_LY)]
    for (cx, cy) in [(x, y)] + corners:
        if RWK.rw_keepout(cx, cy):
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the River Walk keep-out")
            return None
        if PORT_BOX[0] <= cx <= PORT_BOX[1] and PORT_BOX[2] <= cy <= PORT_BOX[3]:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the port search box")
            return None
    ax0, ax1, ay0, ay1 = world_aabb(x, y, yaw, TERR_LX0 - 50.0, TERR_LX1 + 50.0, -TERR_LY - 50.0, TERR_LY + 50.0)
    near = near_other_jobs((ax0 + ax1) / 2.0, (ay0 + ay1) / 2.0, (ax1 - ax0) / 2.0, (ay1 - ay0) / 2.0)
    if near:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): {near} is within {KEEP_OFF:.0f} cm of another job")
        return None
    zs = []
    misses = 0
    for lx in SAMPLE_LX:
        for ly in SAMPLE_LY:
            sx, sy = rel(x, y, yaw, lx, ly)
            z = clear.ground(sx, sy)
            if not dry(z):
                misses += 1
            else:
                zs.append(z)
    if misses:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): {misses}/{len(SAMPLE_LX) * len(SAMPLE_LY)} terrace samples "
            f"water or no ground")
        return None
    zmin, zmax = min(zs), max(zs)
    if zmax - zmin > MAX_RANGE:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground range {zmax - zmin:.0f} cm over the terrace, "
            f"too steep to found")
        return None
    deck = zmax + 12.0
    H = deck - WATER_Z
    if H < MIN_CLIFF:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): cliff only {H:.0f} cm over the water, not a diving cliff")
        return None
    # The cove: water (or a real drop) in front of the platforms.
    wet_n = drop_n = 0
    for lx in FRONT_LX:
        for ly in FRONT_LY:
            sx, sy = rel(x, y, yaw, lx, ly)
            z = clear.ground(sx, sy)
            if wet(z):
                wet_n += 1
                drop_n += 1
            elif z <= deck - 400.0:
                drop_n += 1
    if wet_n < NEED_WET or drop_n < NEED_DROP:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): only {wet_n}/9 water and {drop_n}/9 falling ground in "
            f"front, no cove")
        return None
    # Jump heights scaled to the cliff, always ordered and always under the terrace.
    hhigh = min(max(H * 0.72, 800.0), 1800.0, H - 150.0)
    hmid = min(max(H * 0.50, 550.0), hhigh - 140.0)
    hlow = min(max(H * 0.28, 300.0), hmid - 140.0)
    return {"x": x, "y": y, "yaw": yaw, "label": label, "zmin": zmin, "zmax": zmax,
            "deck": deck, "zlo": zmin - FOUND_BELOW, "H": H, "wet": wet_n, "drop": drop_n,
            "zhigh": WATER_Z + hhigh, "zmid": WATER_Z + hmid, "zlow": WATER_Z + hlow}


# ------------------------------------------------------------------ shared builders (from par_cliff_bars)
def glass_rail_x(f, tag, lx0, lx1, ly, ztop, step=200.0):
    """A frameless glass balustrade along local x at (ly): posts flush with the glass top, a steel
    shoe and a glass panel."""
    n = max(1, int(round((lx1 - lx0) / step)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 105.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", (lx0 + lx1) / 2.0, ly, ztop, ztop + 12.0, abs(lx1 - lx0), 10.0)
    f.box(f"{tag}_glass", "roofglass", (lx0 + lx1) / 2.0, ly, ztop + 12.0, ztop + 105.0, abs(lx1 - lx0), 4.0)


def glass_rail_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A frameless glass balustrade along local y at (lx): posts flush with the glass top, a steel
    shoe and a glass panel."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 105.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_glass", "roofglass", lx, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 105.0, 4.0, abs(ly1 - ly0))


def parapet_y(f, tag, lx, ly0, ly1, ztop, h=55.0):
    """A low white parapet wall with a limestone cap along local y at (lx)."""
    f.box(f"{tag}_par", "white", lx, (ly0 + ly1) / 2.0, ztop, ztop + h, 24.0, abs(ly1 - ly0))
    f.box(f"{tag}_cap", "limestone", lx, (ly0 + ly1) / 2.0, ztop + h, ztop + h + 8.0, 32.0, abs(ly1 - ly0))


def pergola(f, tag, cx, cy, w, d, ztop):
    """Four dark posts, perimeter beams and open slats over a w x d area at (cx, cy); warm strip under
    the front (+lx) beam, which runs along the bar counter."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_post", "blackmetal", cx + sx * w / 2.0, cy + sy * d / 2.0,
                  ztop, ztop + 280.0, 14.0, 14.0)
    f.box(f"{tag}_beam_f", "blackmetal", cx + w / 2.0, cy, ztop + 280.0, ztop + 296.0, 12.0, d + 20.0)
    f.box(f"{tag}_beam_b", "blackmetal", cx - w / 2.0, cy, ztop + 280.0, ztop + 296.0, 12.0, d + 20.0)
    # Side beams stop at the front/back beams' inner faces, so no beam tops overlap at the corners.
    f.box(f"{tag}_beam_l", "blackmetal", cx, cy + d / 2.0, ztop + 280.0, ztop + 296.0, w - 12.0, 12.0)
    f.box(f"{tag}_beam_r", "blackmetal", cx, cy - d / 2.0, ztop + 280.0, ztop + 296.0, w - 12.0, 12.0)
    x = cx - w / 2.0
    while x <= cx + w / 2.0:
        f.box(f"{tag}_slat", "darkmetal", x + 4.5, cy, ztop + 296.0, ztop + 304.0, 9.0, d + 20.0)
        x += 42.0
    f.box(f"{tag}_strip", "bulb", cx + w / 2.0, cy, ztop + 273.0, ztop + 280.0, 6.0, d - 40.0)


def sofa(f, tag, lx, ly, ztop, yaw=0.0):
    """A two-seat lounge sofa with cream cushions and a navy throw pillow, facing local +x turned yaw."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_base", "blackmetal", 0.0, 0.0, ztop, ztop + 38.0, 80.0, 210.0)
    g.box(f"{tag}_back", "blackmetal", -37.0, 0.0, ztop + 38.0, ztop + 85.0, 14.0, 210.0)
    g.box(f"{tag}_arm_l", "blackmetal", 0.0, 101.0, ztop + 38.0, ztop + 62.0, 80.0, 12.0)
    g.box(f"{tag}_arm_r", "blackmetal", 0.0, -101.0, ztop + 38.0, ztop + 62.0, 80.0, 12.0)
    g.box(f"{tag}_seat", "cream", 2.0, 0.0, ztop + 38.0, ztop + 54.0, 70.0, 196.0)
    # Back cushions recline: positive pitch tips the top of the slab toward -lx (the back panel),
    # so the top rests on it instead of leaning forward over the seat (SWARM fix 152: positive
    # pitch raises local +x, which tips +z toward -x).
    g.box(f"{tag}_cush_l", "cream", -26.0, 50.0, ztop + 42.0, ztop + 78.0, 12.0, 88.0, pitch=10.0)
    g.box(f"{tag}_cush_r", "cream", -26.0, -50.0, ztop + 42.0, ztop + 78.0, 12.0, 88.0, pitch=10.0)
    g.box(f"{tag}_pillow", "navy", -20.0, 60.0, ztop + 54.0, ztop + 86.0, 16.0, 34.0, yaw=18.0)


def coffee_table(f, tag, lx, ly, ztop):
    f.box(f"{tag}_top", "stonelight", lx, ly, ztop + 38.0, ztop + 44.0, 60.0, 110.0)
    for sx in (-22.0, 22.0):
        for sy in (-45.0, 45.0):
            f.box(f"{tag}_leg", "blackmetal", lx + sx, ly + sy, ztop, ztop + 38.0, 5.0, 5.0)


def dining_set(f, tag, lx, ly, ztop):
    """A round white table with four dining chairs facing it."""
    f.cyl(f"{tag}_top", "white", lx, ly, ztop + 70.0, ztop + 76.0, 65.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, ztop, ztop + 70.0, 7.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 30.0)
    for a in (0.0, 90.0, 180.0, 270.0):
        g = f.sub(lx, ly, a)
        g.box(f"{tag}_seat", "cream", 105.0, 0.0, ztop + 42.0, ztop + 50.0, 46.0, 46.0)
        g.box(f"{tag}_backr", "blackmetal", 126.0, 0.0, ztop + 50.0, ztop + 96.0, 6.0, 46.0)
        for sx in (88.0, 122.0):
            for sy in (-18.0, 18.0):
                g.box(f"{tag}_cleg", "blackmetal", sx, sy, ztop, ztop + 42.0, 4.0, 4.0)


def lounger(f, tag, lx, ly, ztop, yaw=0.0):
    """A sun lounger: cushion on a black metal frame with legs, backrest raised toward -lx."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_bed", "cream", 0.0, 0.0, ztop + 30.0, ztop + 44.0, 185.0, 70.0)
    g.box(f"{tag}_frame", "blackmetal", 0.0, 0.0, ztop + 21.0, ztop + 30.0, 178.0, 62.0)
    for sx in (-80.0, 80.0):
        for sy in (-26.0, 26.0):
            g.box(f"{tag}_leg", "blackmetal", sx, sy, ztop, ztop + 21.0, 6.0, 6.0)
    g.box(f"{tag}_rest", "cream", -72.0, 0.0, ztop + 44.0, ztop + 80.0, 60.0, 70.0, pitch=-28.0)
    # Hinge rod where the raised rest meets the bed (pitch -28 raises the -lx end into the rest).
    g.rod(f"{tag}_hinge", "blackmetal", -42.0, 0.0, ztop + 46.0, 70.0, 3.0, roll=90.0)


def side_table(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_top", "stonelight", lx, ly, ztop + 52.0, ztop + 58.0, 22.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, ztop, ztop + 52.0, 3.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 14.0)


def planter_shrub(f, tag, lx, ly, ztop, big=False):
    """A stone planter with soil and one real SM_ext_shrub (the old four smooth ellipsoid blobs
    read as balls up close; the real mesh has strap leaves with gaps)."""
    r = 85.0 if big else 58.0
    f.cyl(f"{tag}_pot", "planter", lx, ly, ztop, ztop + 55.0, r)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 50.0, ztop + 56.0, r - 8.0)
    f.shrub(f"{tag}_shrub", lx, ly, ztop + 52.0, 1.02 if big else 0.78)


def palm_planter(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_pot", "planter", lx, ly, ztop, ztop + 62.0, 95.0)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 57.0, ztop + 63.0, 87.0)
    f.palm(tag + "_palm", lx, ly, ztop + 58.0, 0.9, yaw=float((int(lx * 3) + int(ly * 7)) % 360))


def telescope(f, tag, lx, ly, ztop):
    """A coin telescope: foot, post, a mount head the tube pivots in, eyepiece at the low
    (landward) end and an objective rim at the high (seaward) end. Pitch -32 lays the tube axis
    along (sin32, cos32) in (lx, z): the +z end rises toward +lx (pitch +32 would tip the
    objective down to the deck and float the eyepiece off the post line)."""
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 8.0, 24.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop + 8.0, ztop + 142.0, 4.0)
    f.box(f"{tag}_head", "blackmetal", lx, ly, ztop + 142.0, ztop + 154.0, 14.0, 14.0)
    s32, c32 = math.sin(math.radians(32.0)), math.cos(math.radians(32.0))
    f.rod(f"{tag}_tube", "brass", lx, ly, ztop + 150.0, 70.0, 9.0, pitch=-32.0)
    f.rod(f"{tag}_eye", "blackmetal", lx - 40.0 * s32, ly, ztop + 150.0 - 40.0 * c32, 12.0, 3.5, pitch=-32.0)
    f.rod(f"{tag}_rim", "blackmetal", lx + 37.0 * s32, ly, ztop + 150.0 + 37.0 * c32, 5.0, 10.5, pitch=-32.0)


def festoon(f, tag, corners, ztop):
    """Dark poles at corners with sagging lit wires between consecutive pairs (a closed loop)."""
    for (lx, ly) in corners:
        f.cyl(f"{tag}_polefoot", "blackmetal", lx, ly, ztop, ztop + 5.0, 11.0)
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 300.0, 4.5)
        f.ell(f"{tag}_cap", "bulb", lx, ly, ztop + 304.0, 6.0, 6.0, 6.0)
    for k in range(len(corners)):
        p0, p1 = corners[k], corners[(k + 1) % len(corners)]
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(4, int(span / 90.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 60.0 * 4.0 * t * (1.0 - t)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, ztop + 300.0 - sag)
            if prev is not None:
                mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
                ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                # Pitch the segment along the sag (negative dz toward +x local = pitch atan2(dz, ln),
                # positive pitch raises +x): horizontal boxes stepped down the parabola left a
                # vertical gap at every joint on the steep ends of each span.
                f.box(f"{tag}_wire", "blackmetal", mx, my, mz - 1.5, mz + 1.5, ln + 4.0, 2.0, yaw=ang,
                      pitch=math.degrees(math.atan2(p[2] - prev[2], ln)))
            if 0 < i < n and i % 2 == 0:
                # A globe bulb hanging on the wire: its top meets the wire underside (the old
                # cube sat 2.5 cm clear under the wire, floating).
                f.ell(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 7.5, 4.0, 4.0, 6.0)
            prev = p


# ------------------------------------------------------------------ the cove
def fire_table(f, tag, lx, ly, ztop):
    """A low stone fire table: steel rim, glowing ember bed with dark logs, two sofas facing across it."""
    f.box(f"{tag}_base", "darkstone", lx, ly, ztop, ztop + 52.0, 95.0, 170.0)
    f.box(f"{tag}_rim_f", "steel", lx + 44.0, ly, ztop + 52.0, ztop + 60.0, 8.0, 176.0)
    f.box(f"{tag}_rim_b", "steel", lx - 44.0, ly, ztop + 52.0, ztop + 60.0, 8.0, 176.0)
    f.box(f"{tag}_rim_l", "steel", lx, ly + 84.0, ztop + 52.0, ztop + 60.0, 80.0, 8.0)
    f.box(f"{tag}_rim_r", "steel", lx, ly - 84.0, ztop + 52.0, ztop + 60.0, 80.0, 8.0)
    f.box(f"{tag}_embers", "bulb", lx, ly, ztop + 50.0, ztop + 56.0, 72.0, 148.0)
    for k in (-1.0, 0.0, 1.0):
        f.rod(f"{tag}_log", "darkstone", lx + k * 14.0, ly, ztop + 60.0, 120.0, 6.0, roll=90.0)


def shower(f, tag, lx, ly, ztop):
    """A beach shower: steel riser, brass head and a small drain grate."""
    f.cyl(f"{tag}_pole", "steel", lx, ly, ztop, ztop + 220.0, 4.0)
    f.rod(f"{tag}_arm", "steel", lx, ly, ztop + 215.0, 60.0, 3.0, pitch=90.0)
    # Rain head centred on the arm axis (its top half embeds the arm end; it was tangent to it).
    f.cyl(f"{tag}_head", "brass", lx + 30.0, ly, ztop + 210.0, ztop + 217.0, 12.0)
    f.box(f"{tag}_grate", "darkmetal", lx, ly, ztop - 0.5, ztop + 1.5, 60.0, 60.0)


def flagpole(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_pole", "steel", lx, ly, ztop, ztop + 600.0, 5.0)
    f.ell(f"{tag}_ball", "brass", lx, ly, ztop + 606.0, 8.0, 8.0, 8.0)
    f.box(f"{tag}_flag", "navy", lx, ly - 90.0, ztop + 470.0, ztop + 570.0, 4.0, 170.0)


def sign_pylon(f, tag, name, lx, ly, ztop):
    """A stone pylon with a lit invented name on both broad faces. The pylon is 280 cm wide along
    the shore (was 150, too narrow for the name at readable size, so the lettering spilled past
    the stone); each text sits 1 cm off its face instead of floating 5 cm."""
    f.box(f"{tag}_pylon", "stone", lx, ly, ztop, ztop + 330.0, 90.0, 280.0)
    f.box(f"{tag}_cap", "limestone", lx, ly, ztop + 330.0, ztop + 342.0, 104.0, 296.0)
    f.box(f"{tag}_glow", "glow", lx + 46.5, ly, ztop + 300.0, ztop + 308.0, 3.0, 240.0)
    f.box(f"{tag}_glow_b", "glow", lx - 46.5, ly, ztop + 300.0, ztop + 308.0, 3.0, 240.0)
    f.text(f"{tag}_text", name, lx + 46.0, ly, ztop + 200.0, 26.0, (255, 214, 160))
    f.text(f"{tag}_text_b", name, lx - 46.0, ly, ztop + 200.0, 26.0, (255, 214, 160), yaw=180.0)


def build_bar(f, tag, deck):
    """Bar under its pergola with stools and a lit back bar, on the back-left of the terrace."""
    cx, cy = -880.0, 100.0
    pergola(f, tag + "_pg", cx, cy, 380.0, 900.0, deck)
    f.box(f"{tag}_counter", "blackmetal", -830.0, cy, deck, deck + 104.0, 90.0, 560.0)
    f.box(f"{tag}_ctop", "stonelight", -830.0, cy, deck + 104.0, deck + 112.0, 104.0, 576.0)
    # Counter LED strip flush on the front face (face at -785; it was proud by 5 cm like a trim bar).
    f.box(f"{tag}_cstrip", "bulb", -783.5, cy, deck + 20.0, deck + 26.0, 3.0, 480.0)
    # Foot rail on brackets off the counter front, for the stools.
    f.rod(f"{tag}_footrail", "steel", -758.0, cy, deck + 30.0, 560.0, 3.0, roll=90.0)
    for ly in (-160.0, 100.0, 360.0):
        f.rod(f"{tag}_footrail_br", "steel", -772.0, ly, deck + 30.0, 30.0, 2.5, pitch=90.0)
        f.cyl(f"{tag}_stool_seat", "cream", -710.0, ly, deck + 72.0, deck + 80.0, 21.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", -710.0, ly, deck + 8.0, deck + 72.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "blackmetal", -710.0, ly, deck, deck + 8.0, 20.0)
    # Back bar against the back parapet side: posts on the back panel face (they floated 6 cm in
    # front of it), three lit shelves with necked bottles in bottle glass, under-shelf strips.
    f.box(f"{tag}_bb_post_l", "blackmetal", -1086.0, cy + 200.0, deck, deck + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_post_r", "blackmetal", -1086.0, cy - 200.0, deck, deck + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_back", "darkstone", -1096.0, cy, deck, deck + 230.0, 8.0, 424.0)
    for z in (deck + 70.0, deck + 120.0, deck + 170.0):
        f.box(f"{tag}_bb_shelf", "stonelight", -1072.0, cy, z, z + 5.0, 40.0, 360.0)
        f.box(f"{tag}_bb_strip", "glow", -1056.0, cy, z - 3.0, z, 8.0, 360.0)
        for j in range(7):
            mk = ("bottle", "warm", "glass")[j % 3]
            f.cyl(f"{tag}_bottle", mk, -1072.0, cy - 150.0 + j * 50.0, z + 5.0, z + 32.0, 5.0)
            f.cyl(f"{tag}_bneck", mk, -1072.0, cy - 150.0 + j * 50.0, z + 32.0, z + 40.0, 1.8)
    # Top glow strip on the back panel face, ends embedding into the posts.
    f.box(f"{tag}_bb_glow", "glow", -1088.0, cy, deck + 218.0, deck + 224.0, 8.0, 412.0)


def build_terrace(f, tag, plan):
    """Foundations, paver deck, rails, parapet, bar and lounge furniture, lights."""
    deck, zlo = plan["deck"], plan["zlo"]
    # Foundation walls butted into a closed ring (front/back span the side walls, sides butt
    # between their inner faces at lx -1140..-60): no overlapping corner volumes, and the side
    # walls' outer faces sit flush with the slab edge. The front rises from the water (it is the
    # cliff-side quay), the back steps into the traced slope. Tops sit 5 cm under the deck.
    f.box(f"{tag}_found_front", "darkstone", -30.0, 0.0, WATER_Z - 50.0, deck - 5.0, 60.0, 2 * TERR_LY + 400.0)
    f.box(f"{tag}_found_back", "stone", TERR_LX0 + 30.0, 0.0, zlo, deck - 5.0, 60.0, 2 * TERR_LY)
    for s in (1.0, -1.0):
        f.box(f"{tag}_found_side", "stone", -600.0, s * (TERR_LY - 30.0), WATER_Z - 50.0, deck - 5.0,
              1080.0, 60.0)
    # Slab (top 5.5 cm under the deck, so its top face is not coplanar with the paver undersides)
    # and paver field (5 cm thick, 2 cm joints showing the slab).
    f.box(f"{tag}_slab", "concrete", (TERR_LX0 + TERR_LX1) / 2.0, 0.0, deck - 35.0, deck - 5.5,
          TERR_LX1 - TERR_LX0, 2 * TERR_LY)
    nx = max(1, int(round((TERR_LX1 - TERR_LX0) / 202.0)))
    ny = max(1, int(round(2 * TERR_LY / 202.0)))
    for i in range(nx):
        for j in range(ny):
            f.boxc(f"{tag}_paver", "stonelight", TERR_LX0 + (i + 0.5) * (TERR_LX1 - TERR_LX0) / nx,
                   -TERR_LY + (j + 0.5) * 2 * TERR_LY / ny, deck - 2.5,
                   (TERR_LX1 - TERR_LX0) / nx - 2.0, 2 * TERR_LY / ny - 2.0, 5.0)
    # Back parapet, glass rails over the water (a gap at the ladder landing), and side rails on the
    # water half. Photoreal pass move: the front rail line moves from lx -60 (TERR_LX1 - 60) to
    # lx -20, matching the side rails' 20 cm inset, so no 60 cm ledge stands outside the guardrail
    # along the diving-cliff edge. Runs meet at the corners: front glass ends at ly +-1274 and
    # side glass ends at lx -26, 4 cm from the crossing panel, with no duplicated corner post.
    parapet_y(f, tag + "_par", TERR_LX0 + 70.0, -TERR_LY + 30.0, TERR_LY - 30.0, deck)
    glass_rail_y(f, tag + "_rail_fl", TERR_LX1 - 20.0, -TERR_LY + 26.0, -20.0, deck)
    glass_rail_y(f, tag + "_rail_fr", TERR_LX1 - 20.0, 200.0, TERR_LY - 26.0, deck)
    for s in (1.0, -1.0):
        glass_rail_x(f, tag + "_rail_s", -700.0, TERR_LX1 - 26.0, s * (TERR_LY - 20.0), deck)
    # Bar, fire lounge, dining, loungers, planting, lights.
    build_bar(f, tag, deck)
    fire_table(f, tag + "_fire", -450.0, 700.0, deck)
    sofa(f, tag + "_sofa_w", -600.0, 700.0, deck)
    sofa(f, tag + "_sofa_e", -300.0, 700.0, deck, yaw=180.0)
    coffee_table(f, tag + "_ctab", -450.0, 480.0, deck)
    dining_set(f, tag + "_dine", -650.0, -850.0, deck)
    lounger(f, tag + "_lg_a", -350.0, -700.0, deck, yaw=90.0)
    lounger(f, tag + "_lg_b", -350.0, -450.0, deck, yaw=90.0)
    # Photoreal pass move: the side table moves from (-180, -560), 1.7 m seaward of the lounger
    # pair, into the gap between them at (-350, -575), within reach of both beds (their gap is
    # ly -608..-542 and the table is 44 cm across).
    side_table(f, tag + "_stab", -350.0, -575.0, deck)
    palm_planter(f, tag + "_palm", -1000.0, -1080.0, deck)
    planter_shrub(f, tag + "_shrub_l", -1000.0, 1150.0, deck)
    planter_shrub(f, tag + "_shrub_r", -350.0, 1150.0, deck, big=True)
    telescope(f, tag + "_scope", -200.0, -950.0, deck)
    shower(f, tag + "_shower", -200.0, -1200.0, deck)
    flagpole(f, tag + "_flag", -150.0, 1100.0, deck)
    sign_pylon(f, tag + "_sign", NAME, -120.0, 800.0, deck)
    festoon(f, tag + "_fest", [(-350.0, -1150.0), (-350.0, 1150.0), (-850.0, 1150.0), (-850.0, -1150.0)], deck)
    f.box(f"{tag}_landing", "steel", 70.0, 100.0, deck - 3.0, deck + 1.0, 140.0, 160.0)
    # Diagonal braces under the landing plate, from the cliff face (lx 0, deck-179) up to its
    # underside (lx 120, deck-5). Rod pitch is negative: pitch p maps the cylinder's +z axis to
    # (-sin p, cos p) in (lx, z), so -atan2(dx, dz) aims +z along the brace (as the telescope).
    for ly_b in (40.0, 160.0):
        f.rod(f"{tag}_landbrace", "steel", 60.0, ly_b, deck - 92.0, math.hypot(120.0, 175.0), 4.0,
              pitch=-math.degrees(math.atan2(120.0, 175.0)))
    f.light(f"{tag}_bar_light", -920.0, 100.0, deck + 260.0, 1800.0, 2600.0)
    f.light(f"{tag}_lounge_light", -450.0, 700.0, deck + 260.0, 1200.0, 2200.0)
    f.light(f"{tag}_fire_light", -450.0, 700.0, deck + 130.0, 900.0, 1600.0, (255, 170, 90))
    # Photoreal pass move: the sign light was inside the pylon volume at its cap; it now stands
    # 75 cm in front of the pylon face at sign height.
    f.light(f"{tag}_sign_light", 0.0, 800.0, deck + 220.0, 700.0, 1400.0)


def build_rocks(f, tag, plan):
    """A natural rock lip round the cove: stacked real SM_Wallx_Stone riprap stones (the job 396
    smooth ellipsoid columns read as bubble stacks up close) from under the waterline to the cliff
    edge, kept low in the middle so no stone ever meets a jump platform. Each column keeps the
    old layout and top envelope (lowered 40 cm to absorb the stones' faceted variation): the
    nominal top is the cap the top stone's top sits on, so stone tops stay at least ~90 cm under
    the lowest slab in the middle band and at least ~30 cm under the deck slab at the sides."""
    deck, zlow = plan["deck"], plan["zlow"]
    span = 2.0 * (TERR_LY + 450.0)
    ncol = 26
    nstones = 0
    for i in range(ncol):
        ly = -span / 2.0 + i * span / (ncol - 1)
        # Full height only past the jump-platform width (a stone's y reach is ~190); the middle
        # band stays under the lowest platform so no rock ever meets a slab.
        t = min(1.0, max(0.0, (abs(ly) - 550.0) / 300.0))
        top = (zlow - 170.0) * (1.0 - t) + (deck - 70.0) * t
        zc = WATER_Z - 220.0
        prev = None
        k = 0
        while True:
            ss = 2.2 + 0.75 * (((i * 13 + k * 29) % 5) / 4.0)          # 2.2..2.95 (stones ~220..295 cm)
            fa = 0.92 + 0.04 * ((i * 7 + k * 11) % 5)                  # per-axis 0.92..1.08, as out_seawall
            fb = 0.92 + 0.04 * ((i * 17 + k * 3) % 5)
            fc = 0.92 + 0.04 * ((i * 23 + k * 7) % 5)
            half_h = 44.0 * ss * fc                                     # nominal half height of the stone
            zplace = min(zc, top - half_h)
            if prev is not None and zplace < prev:
                zplace = prev                                           # cap moved down: keep stacking upward
            yaw = float((i * 37 + k * 53) % 360)
            pitch = float((i * 41 + k * 31) % 25 - 12)
            roll = float((i * 53 + k * 17) % 25 - 12)
            mk = "darkstone" if zplace < WATER_Z + 250.0 else ("stone", "limestone", "darkstone")[(i + k) % 3]
            lx = 80.0 + 70.0 * (((i * 5 + k * 19) % 3) / 2.0)           # same face jitter as job 396
            f.rock(f"{tag}_rock", STONES[(i * 3 + k * 7) % len(STONES)], mk, lx, ly, zplace,
                   ss * fa, ss * fb, ss * fc, yaw=yaw, pitch=pitch, roll=roll)
            nstones += 1
            if zplace >= top - half_h - 1.0:
                break
            prev = zplace
            zc = zplace + 54.0 * ss                                     # ~62% of nominal stone height: solid overlap
            k += 1
        bump("rock_columns")
    bump("cliff_stones", nstones)


def jump_platform(f, tag, tip, ztop, below=None):
    """One cantilevered jump platform: slab, stone top, grip strips, edge trim, side rails, under-beams
    and a diagonal brace into the cliff. `below` is the top z of the platform underneath (None for
    the lowest): the brace anchors at least 60 cm above it, so the brace never pierces the slab
    below (the tips step outward going down, and a brace anchored 320 cm under its slab would
    cross the platform beneath on its way up)."""
    w = PLAT_HALF_W
    f.box(f"{tag}_slab", "concrete", tip / 2.0, 0.0, ztop - 30.0, ztop - 5.0, tip, 2 * w)
    # Stone top sunk 0.5 cm into the slab, so the two top faces are not coplanar.
    f.box(f"{tag}_top", "stonelight", (tip - 10.0) / 2.0, 0.0, ztop - 5.5, ztop, tip - 10.0, 2 * w - 10.0)
    for k in range(3):
        f.box(f"{tag}_grip", "darkmetal", tip - 50.0 - k * 26.0, 0.0, ztop - 0.5, ztop + 1.5, 8.0, 2 * w - 40.0)
    f.box(f"{tag}_lip", "steel", tip + 4.0, 0.0, ztop - 10.0, ztop + 2.0, 8.0, 2 * w + 16.0)
    for s in (1.0, -1.0):
        ly = s * (w - 5.0)
        n = max(2, int(round(tip / 180.0)))
        for i in range(n + 1):
            lx = 20.0 + (tip - 40.0) * i / n
            f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 100.0, 6.0, 6.0)
        f.box(f"{tag}_rail", "steel", tip / 2.0, ly, ztop + 100.0, ztop + 106.0, tip - 44.0, 6.0)
        f.box(f"{tag}_beam", "steel", tip / 2.0, s * 110.0, ztop - 40.0, ztop - 30.0, tip, 10.0)
        # Diagonal brace from low on the cliff wall up to the slab underside. Photoreal pass fix:
        # job 396 pitched this +atan2(dx, dz), but pitch p maps a rod's +z axis to (-sin p, cos p)
        # in (lx, z), so the brace ran from high at the cliff down to a floating end under the tip;
        # -atan2(dx, dz) aims +z along (dx, dz) from the anchor to the underside.
        z_anchor = max(WATER_Z + 80.0, ztop - 320.0, (below + 60.0) if below is not None else WATER_Z)
        dx = (tip - 120.0) - (-40.0)
        dz = ztop - 35.0 - z_anchor
        if dx > 40.0 and dz > 10.0:
            f.rod(f"{tag}_brace", "steel", (-40.0 + tip - 120.0) / 2.0, s * 110.0,
                  (z_anchor + ztop - 35.0) / 2.0, math.hypot(dx, dz), 5.0,
                  pitch=-math.degrees(math.atan2(dx, dz)))
    bump("platforms")


def ladder(f, tag, lx, ly0, ly1, z0, z1, tie_lx=None, tie_z=None, feet=False):
    """A steel ladder: two rails and rungs every 30 cm. Photoreal pass: the old standoff brackets
    pointed at nothing (the ladders stand off the platform tips in open air, and the top ladder's
    brackets stopped 36 cm short of the cliff), so they are gone. Instead each ladder gets tie
    rods from its rails into the platform tip or cliff face it serves (tie_lx/tie_z), and foot
    discs where its bottom stands on a platform (feet)."""
    for ly in (ly0, ly1):
        f.cyl(f"{tag}_rail", "steel", lx, ly, z0, z1, 3.5)
        if feet:
            f.cyl(f"{tag}_foot", "steel", lx, ly, z0, z0 + 5.0, 7.0)
        if tie_lx is not None:
            f.rod(f"{tag}_tie", "steel", (lx + tie_lx) / 2.0, ly, tie_z, abs(lx - tie_lx) + 6.0, 2.5, pitch=90.0)
    z = z0 + 25.0
    n = 0
    while z < z1 - 25.0:
        f.rod(f"{tag}_rung", "steel", lx, (ly0 + ly1) / 2.0, z, ly1 - ly0, 2.5, roll=90.0)
        z += 30.0
        n += 1
    bump("ladder_rungs", n)


def build_dive(f, tag, plan):
    """Three jump platforms at different heights, braced off the cliff, joined by steel ladders from
    the water up to the terrace."""
    zhigh, zmid, zlow = plan["zhigh"], plan["zmid"], plan["zlow"]
    tip_h, tip_m, tip_l = PLAT_TIPS
    jump_platform(f, tag + "_hi", tip_h, zhigh, below=zmid)
    jump_platform(f, tag + "_mid", tip_m, zmid, below=zlow)
    jump_platform(f, tag + "_lo", tip_l, zlow)
    ladder(f, tag + "_lad_water", tip_l + 20.0, 60.0, 140.0, WATER_Z - 80.0, zlow + 110.0,
           tie_lx=tip_l, tie_z=zlow)
    ladder(f, tag + "_lad_lm", tip_m + 20.0, 60.0, 140.0, zlow, zmid + 110.0,
           tie_lx=tip_m, tie_z=zmid, feet=True)
    ladder(f, tag + "_lad_mh", tip_h + 20.0, 60.0, 140.0, zmid, zhigh + 110.0,
           tie_lx=tip_h, tie_z=zhigh, feet=True)
    ladder(f, tag + "_lad_ht", 60.0, 60.0, 140.0, zhigh, plan["deck"] + 110.0,
           tie_lx=0.0, tie_z=plan["deck"] - 40.0, feet=True)
    # Small height plaques painted on the cliff beside the ladders, like a real dive spot.
    # 1 cm off the cliff face (lx 0) instead of floating 8 cm in front of it.
    for nm, z in (("lo", zlow), ("mid", zmid), ("hi", zhigh)):
        f.text(f"{tag}_h_{nm}", f"{(z - WATER_Z) / 100.0:.0f} M", 1.0, -260.0, z + 50.0, 14.0, (255, 255, 255))
    # Warm marker lights on the platform noses, no shadows.
    f.light(f"{tag}_lo_light", tip_l - 60.0, 0.0, zlow + 180.0, 500.0, 1200.0)
    f.light(f"{tag}_hi_light", tip_h - 60.0, 0.0, zhigh + 180.0, 500.0, 1200.0)


def build_cove(b, tag, plan):
    """Queue the whole cove for a passed site. Nothing is spawned until Batch.flush()."""
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    build_terrace(f, tag, plan)
    build_rocks(f, tag, plan)
    build_dive(f, tag, plan)
    bump("coves")


# ------------------------------------------------------------------ run
def main():
    load_materials()
    OTHER_BOXES.extend(other_job_boxes())
    log(f"other-job pieces near this coast: {len(OTHER_BOXES)} component bounds from "
        f"{len({b[0] for b in OTHER_BOXES})} actors")
    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")
    # The whole reach sits inside city_clear's bay-water plan rectangle (the par_cliff_bars /
    # par_lighthouse precedent), so allow_water=True; the traced cove test is the real water guard.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    b = Batch()
    built = 0
    cands = bay_candidates()
    log(f"candidates: {len(cands)} bay spoke sites (shipping-lane headings excluded)")
    for cand in cands:
        if built >= MAXSITES:
            break
        plan = evaluate(clear, cand)
        if plan is None:
            continue
        tag = f"s{built:02d}_"
        groups = []
        for name, (lx0, lx1, ly0, ly1), (z0, z1) in (
                ("terrace", (TERR_LX0 - 50.0, TERR_LX1 + 50.0, -TERR_LY - 250.0, TERR_LY + 250.0),
                 (min(plan["zlo"], WATER_Z - 100.0), plan["deck"] + 650.0)),
                ("rock lip", (-150.0, 550.0, -TERR_LY - 650.0, TERR_LY + 650.0),
                 (WATER_Z - 300.0, plan["deck"] + 60.0)),
                ("dive", (-50.0, PLAT_TIPS[2] + 150.0, -350.0, 350.0),
                 (WATER_Z - 100.0, plan["deck"] + 150.0))):
            ax0, ax1, ay0, ay1 = world_aabb(plan["x"], plan["y"], plan["yaw"], lx0, lx1, ly0, ly1)
            if not clear.is_clear(ax0, ax1, ay0, ay1, z0, z1, 50.0, what=f"{tag} {name} ({cand[3]})"):
                groups = None
                break
            groups.append((ax0, ax1, ay0, ay1, z0, z1))
        if groups is None:
            continue
        build_cove(b, tag, plan)
        for (ax0, ax1, ay0, ay1, z0, z1) in groups:
            if not clear.claim(ax0, ax1, ay0, ay1, z0, z1):
                log(f"WARNING: {tag} could not clear vegetation under a claimed group")
        built += 1
        log(f"built {NAME} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg ({cand[3]}): "
            f"cliff {plan['H']:.0f} cm, platforms {plan['zlow'] - WATER_Z:.0f}/"
            f"{plan['zmid'] - WATER_Z:.0f}/{plan['zhigh'] - WATER_Z:.0f} cm over the water, "
            f"{plan['wet']}/9 water and {plan['drop']}/9 falling ground in front")

    b.flush()
    log(f"done: {built} cliff-diving coves, {COUNT}")
    if not built:
        log("WARNING: no cove site passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_CLIFF_DIVING DONE")
