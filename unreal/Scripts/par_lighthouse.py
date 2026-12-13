"""par_lighthouse: a lighthouse on a point where the bay meets the open sea (job 389).

SWARM.md job table, row 389, word for word:
"| 389 | `par_lighthouse` | A lighthouse on a point where the bay meets the open sea, with a bar terrace at its base and a lounge in the lantern room | `plhx_` | `City/Paradise/Lighthouse` |  | open |"

SWARM.md, "### Play and wonder (386-395, Dec 13): add-only", word for word (the part that governs
this job): "Still Ryan's utopia rule, in new places only. Additions only, your own prefix and
folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)` (on the water's
surface for 394), and where that finds nothing usable, skip the spot and log it. Invented names,
no people, no real brands, no browns on furniture. Never build on Ryan's tower or inside another
job's footprint; skip and log instead. 386, 389, 392 and 394 stay off the River Walk keep-out
(`rw_keepout.py`), shipping lanes, the port piers and the marina berths; ... Every RULES.md pass
holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family)."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places
to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

Photoreal pass (job 430, `pass_par_lighthouse`, edits this script in place, same prefix `plhx_` and
folder): keeps every placement of job 389 unless plainly wrong, and fixes the pieces that would not
pass for a photo up close: the tower shaft is now 54 fine courses instead of 18 chunky steps; the
door glass, which was buried behind its solid frame slab, now sits in the frame face; the lantern
glass now meets its mullions, and the lamp hangs from a stem instead of floating; the back-bar
posts, glow strip and pergola strip now touch what they mount on, and the bottles have necks and a
bottle material instead of glowing; festoon bulbs are spheres attached to the wire, not floating
cubes; shrub blobs are the real SM_ext_shrub mesh and the riprap cubes are the real SM_Wallx_Stone
meshes; signs sit 1 cm off their wall instead of floating 4 cm; the paver field now meets the
furniture feet, the foundation ring butts at its corners with no crossed notch, and the parapet
caps meet in an L at the corners instead of overlapping coplanar. One placement moved (logged at
the call): the two view loungers move from 6 m apart to 2.4 m apart so the side table between
them is at hand for both.

What it builds (label prefix plhx_, folder City/Paradise/Lighthouse; engine shapes and existing
materials and meshes only, no new assets): exactly one lighthouse, 27 m of tapered round tower
(white render with two dark granite bands) on a stone point platform:
- the tower: 54 stacked tapered cylinder courses on a circular stone plinth, five small lit slit
  windows spiralling up the sea side, a tall glass door on the land side with stone steps, a
  steel-ringed gallery at the top with a frameless glass balustrade;
- the lantern room: a glass room on a dark plinth with 12 black mullions, a glowing lamp core,
  bench seating and side tables inside it (the lounge in the lantern room), a domed cap, a brass
  finial ball and a lightning rod, and a warm shadowless beacon point light (static, like the
  cable-car cabins of job 329, which "stand still; PC animates later");
- the bar terrace at its base: a 28 x 24 m paver deck on stone foundations, a bar under a pergola
  (counter, stools, back bar with lit bottles), a lounge pergola with facing sofas, a fire-table
  lounge, a dining set, two view loungers, a brass telescope at the glass front rail, planters
  with palms and shrubs, festoon lights over the front viewing strip, a lit invented-name sign
  ("FARO POINT") on a stone blade wall, riprap rocks along the sea edge, and a stone causeway
  path with edge lights running landward from a gate gap in the back parapet.
Where (found at run time, nothing guessed in advance): the headland flanks of the ship-channel
mouth, where city_ocean.py cut the north-east sea channel (heading HC 40 deg, cut half width 12
deg plus 10 deg falloff, radial ramp R0 40000 to R1 47000 cm) through the coast ring. Candidates
sit 24..32 deg off the channel centreline (outside the cut and its falloff, so clear of the
shipping lane) at radii 40500..48000 cm, both sides, smallest radius first. The first candidate
that passes every test is built and the search stops (one lighthouse):
- centre and all four footprint corners outside the River Walk keep-out (rw_keepout.py) and
  outside the port search box (district_plan.PORT_SEARCH grown by 3 km, per the cliff-bars job);
- dry traced ground at every one of 40 footprint samples (platform plus causeway path), with a
  ground range the stone foundations can step into (at most 800 cm);
- a real point: ground 12 m past the front (sea) rail falls at least 250 cm below the deck, or
  reaches open water, on at least two of three sample lines;
- the whole compound box clear under city_clear.Clearance (allow_water=True: the whole channel
  mouth lies inside city_clear's bay-water plan rectangle, the par_hilltop_lookouts /
  par_cliff_bars precedent; the dry sampling above is the real water guard).
Anything failing a test is skipped and logged; if no candidate passes, nothing is built and the
log says so.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with plhx_, and nothing
  else. It never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is
  nothing; it hides nothing. Materials are all loaded and checked before anything is destroyed.
- The footprint is checked with city_clear.Clearance.is_clear before anything is placed and
  claimed afterwards. Repeated parts are instanced (one ISM actor per part and material).
- Units are centimetres, z is up. Deck heights come from traced ground only (`clear.ground`),
  never a guessed height. No people, no real brands, invented names only, no browns. Point
  lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_lighthouse.py"
Log: par_lighthouse.txt next to this script.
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

P = "plhx_"
FOLDER = "City/Paradise/Lighthouse"

WATER_Z = -3750.0
HC = 40.0                    # ship-channel heading, degrees (city_ocean.py)
OFFSETS = (26.0, -26.0, 28.0, -28.0, 30.0, -30.0, 24.0, -24.0, 32.0, -32.0)  # deg off centreline
RADII = (40500.0, 42000.0, 43500.0, 45000.0, 46500.0, 48000.0)
PORT_BOX = (9000.0, 25000.0, 11000.0, 33000.0)   # district_plan.PORT_SEARCH grown by 3 km

PX = 1400.0                  # platform half-depth (lx, +lx faces the channel / the sea)
PY = 1200.0                  # platform half-width (ly)
PATH_LX0 = -3400.0           # causeway path runs from the back edge (lx -PX) to lx PATH_LX0
SAMPLE_LX = (-3400.0, -2800.0, -2100.0, -1400.0, -700.0, 0.0, 700.0, 1400.0)
SAMPLE_LY = (-1200.0, -600.0, 0.0, 600.0, 1200.0)
MAX_RANGE = 800.0            # max traced-ground range over platform + path the foundations can step into
FOUND_BELOW = 120.0          # foundation walls start this far under the lowest traced ground

TX = 500.0                   # tower centre (lx, ly) in the platform frame: toward the sea point
TY = 0.0
TOWER_R0 = 350.0             # tower radius at its base
TOWER_R1 = 215.0             # tower radius at the gallery
TOWER_H = 2700.0             # tower shaft height above its plinth (54 courses of 50 cm)
PLINTH_H = 35.0              # circular stone plinth the shaft stands on

NAME = "FARO POINT"

# Existing materials only. Every path below was checked under unreal/Content on this branch. A key
# with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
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
STONES = ["/Game/Bay/SeawallDetail/SM_Wallx_Stone%d" % i for i in range(6)]  # real riprap stones, ~1 m, centred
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a plhx_ actor to clean up next run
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
    """A local offset (lx forward toward the sea, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (toward the channel/sea), ly left, z absolute. Parts take z0..z1."""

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

    def rock(self, label, mesh, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        """One real SM_Wallx_Stone riprap stone, centred on (lx, ly, zc), gently tilted."""
        x, y = self.world(lx, ly)
        self.b._put(label, mesh, "darkstone", xform(x, y, zc, self.yaw + yaw, pitch, roll, sx, sy, sz))

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ site search
def candidates():
    """(x, y, yaw, label) for every headland site, smallest radius first. yaw faces the channel
    centreline at the same radius (the sea entrance the light marks)."""
    out = []
    ax, ay = math.cos(math.radians(HC)), math.sin(math.radians(HC))
    for r in RADII:
        for off in OFFSETS:
            a = math.radians(HC + off)
            x, y = r * math.cos(a), r * math.sin(a)
            yaw = math.degrees(math.atan2(ay * r - y, ax * r - x))
            out.append((x, y, yaw, f"mouth r{r:.0f} off{off:+.0f}"))
    return out


def dry(z):
    """True when a traced ground height is real dry land well over the water."""
    return z is not None and z > WATER_Z + 60.0


def evaluate(clear, cand):
    """Full site test for one candidate. Returns a plan dict, or None (the skip reason is logged)."""
    x, y, yaw, label = cand
    # River Walk keep-out and the port box first: plain maths, no traces wasted on forbidden ground.
    corners = [rel(x, y, yaw, lx, ly) for lx in (PATH_LX0, PX) for ly in (-PY, PY)]
    for (cx, cy) in [(x, y)] + corners:
        if RWK.rw_keepout(cx, cy):
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the River Walk keep-out")
            return None
        if PORT_BOX[0] <= cx <= PORT_BOX[1] and PORT_BOX[2] <= cy <= PORT_BOX[3]:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the port search box")
            return None
    # Footprint grid (platform plus causeway path): dry land at every sample, or the site is
    # refused (foundations and the causeway need ground under them).
    zs = []
    path_zs = []
    misses = 0
    for lx in SAMPLE_LX:
        for ly in SAMPLE_LY:
            sx, sy = rel(x, y, yaw, lx, ly)
            z = clear.ground(sx, sy)
            if not dry(z):
                misses += 1
            else:
                zs.append(z)
                if lx < -PX:
                    path_zs.append(z)
    if misses:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): {misses}/{len(SAMPLE_LX) * len(SAMPLE_LY)} samples water or no ground")
        return None
    zmin, zmax = min(zs), max(zs)
    if zmax - zmin > MAX_RANGE:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground range {zmax - zmin:.0f} cm over platform + path, "
            f"too steep for one stone foundation")
        return None
    f0 = zmax + 20.0
    deck = f0 + 7.0
    # The point itself: ground past the sea rail must fall away steeply (or reach open water).
    drops = 0
    for ly in (-900.0, 0.0, 900.0):
        sx, sy = rel(x, y, yaw, PX + 1200.0, ly)
        z = clear.ground(sx, sy)
        if z is None or z <= WATER_Z + 120.0 or z <= deck - 250.0:
            drops += 1
    if drops < 2:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): no headland drop past the sea rail ({drops}/3 lines fall away), "
            f"not a point")
        return None
    # Riprap line along the sea edge: traced ground at each rock, so rocks sit in the shore, not on air.
    rocks = []
    for i, ly in enumerate(range(-1200, 1201, 240)):
        sx, sy = rel(x, y, yaw, PX + 250.0, float(ly))
        rocks.append((float(ly), clear.ground(sx, sy), i))
    return {"x": x, "y": y, "yaw": yaw, "label": label, "zmin": zmin, "zmax": zmax,
            "pathmin": min(path_zs) if path_zs else zmin, "f0": f0, "deck": deck,
            "zlo": zmin - FOUND_BELOW, "drops": drops, "rocks": rocks}


# ------------------------------------------------------------------ small builders (from par_cliff_bars)
def parapet(f, tag, lx0, lx1, ly, ztop, h=55.0, cap_lx0=None):
    """A low white parapet wall with a limestone cap along local x at (ly). cap_lx0 lets the cap
    run past the wall end to wrap a corner (see parapet_y), so the two caps butt instead of
    overlapping on the same plane."""
    cap0 = lx0 if cap_lx0 is None else cap_lx0
    f.box(f"{tag}_par", "white", (lx0 + lx1) / 2.0, ly, ztop, ztop + h, abs(lx1 - lx0), 24.0)
    f.box(f"{tag}_cap", "limestone", (cap0 + lx1) / 2.0, ly, ztop + h, ztop + h + 8.0, abs(lx1 - cap0), 32.0)


def parapet_y(f, tag, lx, ly0, ly1, ztop, h=55.0):
    """A low white parapet wall with a limestone cap along local y at (lx). The cap stops 4 cm
    short of the outer end (the end nearer the side parapet): the side cap, extended past its
    wall end by parapet(cap_lx0=...), wraps the corner, so the caps meet face to face."""
    f.box(f"{tag}_par", "white", lx, (ly0 + ly1) / 2.0, ztop, ztop + h, 24.0, abs(ly1 - ly0))
    outer = 1.0 if abs(ly1) > abs(ly0) else -1.0
    f.box(f"{tag}_cap", "limestone", lx, (ly0 + ly1) / 2.0 - outer * 2.0, ztop + h, ztop + h + 8.0,
          32.0, abs(ly1 - ly0) - 4.0)


def glass_rail_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A frameless glass balustrade along local y at (lx): posts, a steel shoe and a glass panel."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 100.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_glass", "roofglass", lx, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 100.0, 4.0, abs(ly1 - ly0))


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
    along (sin32, cos32) in (lx, z): the +z end rises toward +lx (positive pitch would raise
    +lx and tip the objective down to the sea, eyepiece floating off the tube line)."""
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
                f.box(f"{tag}_wire", "blackmetal", mx, my, mz - 1.5, mz + 1.5, ln + 4.0, 2.0, yaw=ang)
            if 0 < i < n and i % 2 == 0:
                # A globe bulb hanging on the wire: centre 8 cm under it, top meets the wire
                # (the old cube sat 2.5 cm clear under the wire, floating).
                f.ell(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 8.0, 4.0, 4.0, 6.0)
            prev = p


# ------------------------------------------------------------------ the lighthouse
def tower_radius(h):
    """Tower radius at height h over the plinth top (taper from TOWER_R0 to TOWER_R1)."""
    return TOWER_R0 + (TOWER_R1 - TOWER_R0) * min(1.0, max(0.0, h / TOWER_H))


def build_shell(f, tag, plan):
    """Stone foundations, paver deck, side/back parapets, the glass sea rail, and the landward
    causeway path. Returns the deck top."""
    f0, deck, zlo = plan["f0"], plan["deck"], plan["zlo"]
    w, d = PX * 2.0, PY * 2.0
    # Foundation ring walls butted into a rectangle ring (front/back span the side walls' outer
    # faces, sides butt between them): no crossed corner notch, no overlapping corner volumes,
    # no coplanar tops outside the slab. Tops sit under the slab, bottoms FOUND_BELOW under the
    # lowest traced ground. (The old buried cross wall under the slab is gone: it was invisible.)
    f.box(f"{tag}_found_f", "stone", PX, 0.0, zlo, f0, 120.0, d + 120.0)
    f.box(f"{tag}_found_b", "stone", -PX, 0.0, zlo, f0, 120.0, d + 120.0)
    f.box(f"{tag}_found_l", "stone", 0.0, PY, zlo, f0, w - 120.0, 120.0)
    f.box(f"{tag}_found_r", "stone", 0.0, -PY, zlo, f0, w - 120.0, 120.0)
    f.box(f"{tag}_slab", "concrete", 0.0, 0.0, f0 - 30.0, deck - 2.0, w, d)
    # Paver field, ~110 cm module with 2 cm joints showing the slab 1.5 cm down (a grout reveal,
    # not a slot to a slab 6.5 cm under the pavers); dark border strips butted edge to edge round
    # the field. Paver tops sit 0.5 cm under the deck (the furniture height), so feet meet the
    # pavers instead of floating 4.5 cm over them as before.
    nx = max(1, int(round(w / 110.0)))
    ny = max(1, int(round(d / 110.0)))
    for i in range(nx):
        for j in range(ny):
            f.boxc(f"{tag}_paver", "stonelight", -PX + (i + 0.5) * w / nx, -PY + (j + 0.5) * d / ny,
                   deck - 3.0, w / nx - 2.0, d / ny - 2.0, 5.0)
    bw = 26.0
    f.box(f"{tag}_bord_n", "darkstone", 0.0, PY - bw / 2.0, f0 + 2.0, deck, w, bw)
    f.box(f"{tag}_bord_s", "darkstone", 0.0, -PY + bw / 2.0, f0 + 2.0, deck, w, bw)
    f.box(f"{tag}_bord_e", "darkstone", PX - bw / 2.0, 0.0, f0 + 2.0, deck, bw, d - 2 * bw)
    f.box(f"{tag}_bord_w", "darkstone", -PX + bw / 2.0, 0.0, f0 + 2.0, deck, bw, d - 2 * bw)
    # Side parapets; back parapet in two runs leaving the causeway gate open (ly +-280, gate piers
    # flank it); glass view rail on the sea edge (+lx) between the side walls.
    parapet(f, f"{tag}_side_n", -PX + 12.0, PX - 12.0, PY - 12.0, deck, cap_lx0=-PX - 4.0)
    parapet(f, f"{tag}_side_s", -PX + 12.0, PX - 12.0, -PY + 12.0, deck, cap_lx0=-PX - 4.0)
    parapet_y(f, f"{tag}_back_n", -PX + 12.0, 280.0, PY - 24.0, deck)
    parapet_y(f, f"{tag}_back_s", -PX + 12.0, -PY + 24.0, -280.0, deck)
    # Sea rail runs post-to-post into the side parapets (ends at their inner faces, no corner gap).
    glass_rail_y(f, f"{tag}_sea_rail", PX - 12.0, -PY + 28.0, PY - 28.0, deck)
    for s in (1.0, -1.0):
        f.box(f"{tag}_gatepier", "stone", -PX + 12.0, s * 250.0, deck, deck + 200.0, 60.0, 60.0)
        f.box(f"{tag}_gatecap", "bulb", -PX + 12.0, s * 250.0, deck + 200.0, deck + 210.0, 64.0, 64.0)
    # Causeway path landward: a stone causeway down to the lowest path ground, paver slabs butted
    # edge to edge on top at deck level, bollard lights on both edges.
    pl0 = plan["pathmin"] - FOUND_BELOW
    f.box(f"{tag}_causeway", "stone", (PATH_LX0 - PX) / 2.0, 0.0, pl0, deck - 5.0, (-PX) - PATH_LX0, 360.0)
    lx = PATH_LX0 + 125.0
    while lx < -PX:
        f.box(f"{tag}_pathslab", "stonelight", lx, 0.0, deck - 5.0, deck, 246.0, 320.0)
        lx += 250.0
    for lx in (-1750.0, -2200.0, -2650.0, -3100.0):
        for s in (1.0, -1.0):
            f.cyl(f"{tag}_bollard", "blackmetal", lx, s * 145.0, deck, deck + 75.0, 5.0)
            f.box(f"{tag}_bollardcap", "bulb", lx, s * 145.0, deck + 75.0, deck + 84.0, 16.0, 16.0)
    return deck


def build_tower(f, tag, deck):
    """Plinth, the tapered shaft with two dark bands, spiral slit windows, the land-side door,
    the gallery with its glass balustrade, and the lantern room with its lounge. Returns the
    lantern-room floor (gallery top)."""
    base = deck + PLINTH_H
    f.cyl(f"{tag}_plinth", "stone", TX, TY, deck, base, 420.0)
    # Fifty-four tapered courses of 50 cm (2.5 cm radius step each: the joints read as fine render
    # coursing, not the old 7.5 cm staircase); the runs at 600-900 cm and 1500-1800 cm are dark
    # granite bands, the rest white render.
    for i in range(54):
        h0 = i * 50.0
        r = tower_radius(h0 + 25.0)
        mk = "darkstone" if 12 <= i <= 17 or 30 <= i <= 35 else "white"
        f.cyl(f"{tag}_shaft", mk, TX, TY, base + h0, base + h0 + 50.0, r)
    bump("tower_courses", 54)
    # A slim steel ring at the gallery springing.
    f.cyl(f"{tag}_ring", "steel", TX, TY, base + TOWER_H - 24.0, base + TOWER_H, tower_radius(TOWER_H) + 16.0)
    # Five slit windows spiralling up: black frame (back 8 cm into the shaft), warm pane, steel sill.
    for (h, a) in ((650.0, 0.0), (1100.0, 45.0), (1550.0, 90.0), (2000.0, 135.0), (2450.0, 180.0)):
        r = tower_radius(h)
        ar = math.radians(a)
        ca, sa = math.cos(ar), math.sin(ar)
        zc = base + h
        f.box(f"{tag}_winframe", "blackmetal", TX + (r + 1.0) * ca, TY + (r + 1.0) * sa,
              zc - 50.0, zc + 50.0, 18.0, 52.0, yaw=a)
        # Pane front sits 1 cm behind the frame front (recessed glazing, not proud of it).
        f.box(f"{tag}_winpane", "warm", TX + (r + 5.0) * ca, TY + (r + 5.0) * sa,
              zc - 38.0, zc + 38.0, 8.0, 38.0, yaw=a)
        f.box(f"{tag}_winsill", "steel", TX + (r + 4.0) * ca, TY + (r + 4.0) * sa,
              zc - 56.0, zc - 48.0, 22.0, 60.0, yaw=a)
    bump("tower_windows", 5)
    # Tall glass door on the land side (-lx), sill on the plinth top, two stone steps down to the deck.
    # The glass sits in the frame face (front 1 cm behind the frame front): it was behind the solid
    # frame slab and invisible, so the door read as a black slab.
    f.box(f"{tag}_doorframe", "blackmetal", TX - TOWER_R0 + 3.0, TY, base, base + 252.0, 24.0, 116.0)
    f.box(f"{tag}_doorglass", "warm", TX - TOWER_R0 - 5.0, TY, base + 10.0, base + 220.0, 6.0, 88.0)
    f.box(f"{tag}_doorpull", "steel", TX - TOWER_R0 - 10.0, TY + 34.0, base + 90.0, base + 150.0, 6.0, 6.0)
    f.box(f"{tag}_step_a", "stone", TX - 420.0 - 55.0, TY, deck, deck + 12.0, 110.0, 180.0)
    f.box(f"{tag}_step_b", "stone", TX - 420.0 - 5.0, TY, deck, deck + 24.0, 90.0, 180.0)
    # Gallery deck, then its glass balustrade: posts, steel shoe, glass chords, dark top rail.
    gal = base + TOWER_H
    f.cyl(f"{tag}_gallery", "darkstone", TX, TY, gal, gal + 24.0, 335.0)
    gtop = gal + 24.0
    npost = 24
    for k in range(npost):
        a = 360.0 * k / npost
        ar = math.radians(a)
        f.box(f"{tag}_galpost", "steel", TX + 310.0 * math.cos(ar), TY + 310.0 * math.sin(ar),
              gtop, gtop + 108.0, 8.0, 8.0)
        am = math.radians(a + 360.0 / npost / 2.0)
        chord = 2.0 * 310.0 * math.sin(math.radians(360.0 / npost / 2.0)) + 8.0
        mx, my = TX + 307.0 * math.cos(am), TY + 307.0 * math.sin(am)
        f.box(f"{tag}_galshoe", "steel", mx, my, gtop, gtop + 12.0, chord, 10.0, yaw=a + 97.5)
        f.box(f"{tag}_galglass", "roofglass", mx, my, gtop + 12.0, gtop + 100.0, chord, 4.0, yaw=a + 97.5)
        f.box(f"{tag}_galtoprail", "blackmetal", mx, my, gtop + 100.0, gtop + 108.0, chord, 8.0, yaw=a + 97.5)
    # Lantern room: dark plinth, glass room with 12 mullions, lamp core, lounge benches inside.
    f.cyl(f"{tag}_lantplinth", "blackmetal", TX, TY, gtop, gtop + 45.0, 215.0)
    gz0, gz1 = gtop + 45.0, gtop + 305.0
    # Faceted glass room: 12 flat panes on the chords between mullions (a solid glass cylinder
    # would hide the lamp and the lounge inside it). Panes sit on the mullions' own radius, so
    # their ends land in the mullion faces instead of floating 1 cm inside them.
    for k in range(12):
        a = 30.0 * k
        ar = math.radians(a)
        am = math.radians(a + 15.0)
        f.box(f"{tag}_mullion", "blackmetal", TX + 186.0 * math.cos(ar), TY + 186.0 * math.sin(ar),
              gz0, gz1, 6.0, 10.0, yaw=a)
        f.box(f"{tag}_lantglass", "roofglass", TX + 186.0 * math.cos(am), TY + 186.0 * math.sin(am),
              gz0, gz1, 86.0, 4.0, yaw=a + 105.0)
    f.cyl(f"{tag}_lampcore", "bulb", TX, TY, gz0 + 35.0, gz1 - 35.0, 58.0)
    f.cyl(f"{tag}_lampcap_b", "blackmetal", TX, TY, gz0 + 21.0, gz0 + 35.0, 78.0)
    f.cyl(f"{tag}_lampcap_t", "blackmetal", TX, TY, gz1 - 35.0, gz1, 78.0)
    # Stem from the lantern floor to the lamp cap (the lamp hung in the air 21 cm over the floor).
    f.cyl(f"{tag}_lampstem", "blackmetal", TX, TY, gz0, gz0 + 35.0, 7.0)
    # Lounge inside the glass: three curved bench segments round the lamp, side tables between.
    for a in (90.0, 210.0, 330.0):
        ar = math.radians(a)
        bx, by = TX + 138.0 * math.cos(ar), TY + 138.0 * math.sin(ar)
        f.box(f"{tag}_lantbench", "concrete", bx, by, gz0, gz0 + 45.0, 38.0, 130.0, yaw=a)
        f.box(f"{tag}_lantcush", "cream", bx, by, gz0 + 45.0, gz0 + 62.0, 34.0, 122.0, yaw=a)
    for a in (150.0, 270.0, 30.0):
        ar = math.radians(a)
        sx, sy = TX + 138.0 * math.cos(ar), TY + 138.0 * math.sin(ar)
        f.cyl(f"{tag}_lanttable", "stonelight", sx, sy, gz0, gz0 + 55.0, 26.0)
    # Top ring, domed cap (its underside is buried in the ring), brass finial and lightning rod.
    f.cyl(f"{tag}_lantring", "darkmetal", TX, TY, gz1, gz1 + 30.0, 205.0)
    f.ell(f"{tag}_dome", "darkmetal", TX, TY, gz1 + 100.0, 235.0, 235.0, 115.0)
    f.ell(f"{tag}_finial", "brass", TX, TY, gz1 + 222.0, 26.0, 26.0, 26.0)
    f.cyl(f"{tag}_rod", "blackmetal", TX, TY, gz1 + 215.0, gz1 + 310.0, 3.0)
    f.ell(f"{tag}_rodtip", "bulb", TX, TY, gz1 + 314.0, 9.0, 9.0, 9.0)
    f.light(f"{tag}_beacon", TX, TY, (gz0 + gz1) / 2.0, 6000.0, 15000.0, (255, 225, 180))
    bump("lighthouses")
    return gtop


def build_bar(f, tag, deck):
    """The bar terrace's bar: pergola, counter with stools, back bar with lit bottles (back-left)."""
    cx, cy = -800.0, -600.0
    pergola(f, tag + "_barpg", cx, cy, 800.0, 700.0, deck)
    f.box(f"{tag}_counter", "blackmetal", cx + 120.0, cy, deck, deck + 104.0, 90.0, 560.0)
    f.box(f"{tag}_ctop", "stonelight", cx + 120.0, cy, deck + 104.0, deck + 112.0, 104.0, 576.0)
    f.box(f"{tag}_cstrip", "bulb", cx + 163.0, cy, deck + 20.0, deck + 26.0, 6.0, 480.0)
    for ly in (-800.0, -600.0, -400.0):
        f.cyl(f"{tag}_stool_seat", "cream", cx + 240.0, ly, deck + 72.0, deck + 80.0, 21.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", cx + 240.0, ly, deck + 8.0, deck + 72.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "blackmetal", cx + 240.0, ly, deck, deck + 8.0, 20.0)
    # Back bar against the back parapet side: posts on the back panel face, three lit shelves
    # with necked bottles (bottle glass, not glowing bulbs), under-shelf strips, a panel strip.
    f.box(f"{tag}_bb_post_l", "blackmetal", cx - 286.0, cy + 200.0, deck, deck + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_post_r", "blackmetal", cx - 286.0, cy - 200.0, deck, deck + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_back", "darkstone", cx - 296.0, cy, deck, deck + 230.0, 8.0, 424.0)
    for z in (deck + 70.0, deck + 120.0, deck + 170.0):
        f.box(f"{tag}_bb_shelf", "stonelight", cx - 272.0, cy, z, z + 5.0, 40.0, 360.0)
        f.box(f"{tag}_bb_strip", "glow", cx - 280.0, cy, z - 3.0, z, 24.0, 360.0)
        for j in range(7):
            mk = ("bottle", "warm", "glass")[j % 3]
            f.cyl(f"{tag}_bottle", mk, cx - 272.0, cy - 150.0 + j * 50.0, z + 5.0, z + 32.0, 5.0)
            f.cyl(f"{tag}_bneck", mk, cx - 272.0, cy - 150.0 + j * 50.0, z + 32.0, z + 40.0, 1.8)
    f.box(f"{tag}_bb_glow", "glow", cx - 288.0, cy, deck + 218.0, deck + 224.0, 8.0, 424.0)
    f.light(f"{tag}_bar_light", cx, cy, deck + 250.0, 1800.0, 2600.0)


def build_lounge(f, tag, deck):
    """Lounge pergola with two facing sofas and a coffee table (back-right)."""
    cx, cy = -800.0, 600.0
    pergola(f, tag + "_loungepg", cx, cy, 800.0, 700.0, deck)
    sofa(f, tag + "_sofa_a", cx - 40.0, cy + 150.0, deck, yaw=-90.0)
    sofa(f, tag + "_sofa_b", cx - 40.0, cy - 150.0, deck, yaw=90.0)
    coffee_table(f, tag + "_ctab", cx - 40.0, cy, deck)
    f.light(f"{tag}_lounge_light", cx, cy, deck + 250.0, 1500.0, 2400.0)


def build_fire_table(f, tag, lx, ly, ztop):
    """A low stone fire table: steel rim, glowing ember bed with dark logs, two sofas facing across it."""
    f.box(f"{tag}_base", "darkstone", lx, ly, ztop, ztop + 52.0, 95.0, 170.0)
    f.box(f"{tag}_rim_f", "steel", lx + 44.0, ly, ztop + 52.0, ztop + 60.0, 8.0, 176.0)
    f.box(f"{tag}_rim_b", "steel", lx - 44.0, ly, ztop + 52.0, ztop + 60.0, 8.0, 176.0)
    f.box(f"{tag}_rim_l", "steel", lx, ly + 84.0, ztop + 52.0, ztop + 60.0, 80.0, 8.0)
    f.box(f"{tag}_rim_r", "steel", lx, ly - 84.0, ztop + 52.0, ztop + 60.0, 80.0, 8.0)
    f.box(f"{tag}_embers", "bulb", lx, ly, ztop + 50.0, ztop + 56.0, 72.0, 148.0)
    for k in (-1.0, 0.0, 1.0):
        f.rod(f"{tag}_log", "darkstone", lx + k * 14.0, ly, ztop + 60.0, 120.0, 6.0, roll=90.0)
    sofa(f, tag + "_sofa_w", lx - 150.0, ly, ztop)
    sofa(f, tag + "_sofa_e", lx + 150.0, ly, ztop, yaw=180.0)
    f.light(f"{tag}_fire_light", lx, ly, ztop + 150.0, 1200.0, 2000.0, (255, 170, 90))


def build_terrace_dressing(f, tag, deck, plan):
    """Front viewing strip (loungers, telescope, sign, festoon), fire table, dining set, planting,
    and the riprap rocks on the traced shore line."""
    # Fire-table lounge, front-left of the tower (clear of the plinth: centre 894 cm from tower centre).
    build_fire_table(f, tag + "_fire", 150.0, -820.0, deck)
    # Dining set, front-right (838 cm from the tower centre).
    dining_set(f, tag + "_dine", 250.0, 800.0, deck)
    # Two view loungers on the sea strip east of the tower, feet to the sea. Moved from 600 cm
    # apart to 240 cm (photoreal pass): at 6 m the shared side table between them was out of
    # reach of both; at 240 cm it sits in the gap, 63 cm from each bed edge.
    lounger(f, tag + "_vl_a", 1100.0, -120.0, deck)
    lounger(f, tag + "_vl_b", 1100.0, 120.0, deck)
    f.cyl(f"{tag}_vl_tab", "stonelight", 1100.0, 0.0, deck + 52.0, deck + 58.0, 22.0)
    f.cyl(f"{tag}_vl_tabped", "blackmetal", 1100.0, 0.0, deck, deck + 52.0, 3.0)
    f.cyl(f"{tag}_vl_tabfoot", "blackmetal", 1100.0, 0.0, deck, deck + 6.0, 14.0)
    telescope(f, tag + "_scope", 1150.0, 950.0, deck)
    # Festoon loop over the front viewing strip only (east of the tower, clear of its shaft).
    festoon(f, tag + "_fest", [(950.0, -1150.0), (950.0, 1150.0), (1350.0, 1150.0), (1350.0, -1150.0)], deck)
    # Sign: a stone blade wall inside the sea rail, lit name facing the sea (+lx) and the terrace,
    # each text 1 cm off its wall face (was 4 cm, visibly floating at glancing angles).
    f.box(f"{tag}_signwall", "stone", PX - 70.0, -650.0, deck, deck + 240.0, 20.0, 480.0)
    f.box(f"{tag}_signcap", "limestone", PX - 70.0, -650.0, deck + 240.0, deck + 248.0, 28.0, 496.0)
    f.text(f"{tag}_sign_sea", NAME, PX - 59.0, -650.0, deck + 135.0, 44.0, (255, 214, 160))
    f.text(f"{tag}_sign_land", NAME, PX - 81.0, -650.0, deck + 135.0, 40.0, (255, 214, 160), yaw=180.0)
    # Planting: palm planters at the back corners, shrubs at the front corners and by the gate.
    palm_planter(f, tag + "_palm_n", -1150.0, 1080.0, deck)
    palm_planter(f, tag + "_palm_s", -1150.0, -1080.0, deck)
    planter_shrub(f, tag + "_pf_n", 1250.0, 1020.0, deck)
    planter_shrub(f, tag + "_pf_s", 1250.0, -1020.0, deck)
    planter_shrub(f, tag + "_pg_n", -1250.0, 480.0, deck, big=True)
    planter_shrub(f, tag + "_pg_s", -1250.0, -480.0, deck, big=True)
    # Riprap along the sea edge: real SM_Wallx_Stone stones (the old 260 x 200 cm darkstone cubes
    # read as blocks in the water), each seated on its traced shore height (or at the waterline),
    # gently tilted, deterministic per stone.
    for (ly, gz, i) in plan["rocks"]:
        jitter = float((i * 37) % 13 - 6)
        ss = 1.0 + 0.12 * float((i * 29) % 5 - 2)
        pitch = float((i * 41) % 21 - 10)
        roll = float((i * 53) % 21 - 10)
        zc = gz + 15.0 if gz is not None and gz > WATER_Z + 60.0 else WATER_Z - 30.0
        f.rock(f"{tag}_rock", STONES[i % 6], PX + 250.0, ly, zc,
               2.4 * ss, 2.0 * ss, 2.0 * ss, yaw=jitter, pitch=pitch, roll=roll)
    bump("rocks", len(plan["rocks"]))


def build_lighthouse(b, plan):
    """Queue the whole lighthouse for a passed plan. Nothing is spawned until Batch.flush()."""
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    deck = build_shell(f, "lh_", plan)
    build_tower(f, "lh_", deck)
    build_bar(f, "lh_", deck)
    build_lounge(f, "lh_", deck)
    build_terrace_dressing(f, "lh_", deck, plan)
    return deck


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole channel mouth lies inside city_clear's bay-water rectangle, so allow_water=True (the
    # par_hilltop_lookouts / par_cliff_bars precedent). Sites still need dry traced ground at every
    # sample and a real headland drop; see evaluate().
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")

    b = Batch()
    built = 0
    cands = candidates()
    log(f"candidates: {len(cands)} channel-mouth headlands (radii {RADII[0]:.0f}..{RADII[-1]:.0f}, "
        f"offsets {min(OFFSETS):+.0f}..{max(OFFSETS):+.0f} deg, both flanks)")
    for cand in cands:
        if built:
            break
        plan = evaluate(clear, cand)
        if plan is None:
            continue
        # Rotated footprint bounding box, rocks and causeway included, plus margin.
        corners = [rel(plan["x"], plan["y"], plan["yaw"], lx, ly)
                   for lx in (PATH_LX0 - 50.0, PX + 450.0) for ly in (-PY - 150.0, PY + 150.0)]
        x0 = min(c[0] for c in corners)
        x1 = max(c[0] for c in corners)
        y0 = min(c[1] for c in corners)
        y1 = max(c[1] for c in corners)
        z0 = plan["zlo"]
        z1 = plan["deck"] + PLINTH_H + TOWER_H + 24.0 + 305.0 + 30.0 + 320.0
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0, what=f"lighthouse ({cand[3]})"):
            continue
        deck = build_lighthouse(b, plan)
        clear.claim(x0, x1, y0, y1, z0, z1)
        built += 1
        log(f"built {NAME} lighthouse at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
            f"({cand[3]}; ground {plan['zmin']:.0f}..{plan['zmax']:.0f}, deck {deck:.0f}, "
            f"{plan['drops']}/3 headland lines)")
        break
    b.flush()
    log(f"done: {built} lighthouse(s), {COUNT}")
    if not built:
        log("WARNING: no channel-mouth headland passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_LIGHTHOUSE DONE")
