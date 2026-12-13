"""790. par_harbor_swim_baths (label prefix phsbx_, folder City/Paradise/HarborBaths).

Ryan's request, word for word (SWARM.md job table row 790): "Harbor swim baths: open-air
sea baths built into the harbor with lanes, a sauna, sun decks (rideable: swimmable)".

Governing section (SWARM.md, "Passes on 712-751 and paradise layer 7 (759-796, Dec 13)"):
777-796 are add-only hangouts with the same rules as 739-758: your own prefix and folder,
city_clear.Clearance before every piece, stand on clear.ground(x, y), skip and log where
that finds nothing, invented names, no people, no real brands, no browns on furniture,
never Ryan's tower, clear of every earlier job's pieces. The rideable ones (778 lazy canal
tubes, 779 bioluminescent bay, 784 rope courses, 790 harbor swim baths, 792 rooftop mini
golf) must be usable by the user. Anything in the bay stays clear of every boat lane.
Every RULES.md pass holds. No final pass.

What it builds and where (found at run time, nothing guessed): ONE harbor-baths complex
("SALTLINE BATHS", invented name) fixed to the west harbor shore, the first of five
candidate spots that passes every check. Each candidate is centred in a gap between two
posts of the bay's rail_west (posts every ~303 cm at x 6485) so the entry bridge spans
OVER the rail without touching it (the PC opens nothing; the bars still run under the
bridge). The complex is a pile-supported deck 170 cm over the bay water with:
  - a 25 m lane basin (5 lanes, floating lane ropes, start blocks, dark lane lines and
    end-wall target crosses on the pale basin floor under the water, entry ladders);
  - an open-water basin (bench ledge and grab rail under the water, wide entry steps,
    ladders, swim buoys);
  - a glass-front sauna hut (two bench tiers, heater with a glowing stone bed, warm
    light, lit SAUNA sign);
  - changing cubicles with fabric curtains, outdoor shower posts, an attendant kiosk
    with a juice and towel counter;
  - two sun decks (lounger rows with towels, umbrellas, a lifeguard chair, planters,
    festoon lights, an entry sign, a flag mast, glass rails on the open water edges,
    ladders down into the bay and a buoy line enclosing the swim area).
Both basins are sealed tanks with their own water slabs (tops exactly at the bay water
level, never overlapping the bay surface), so the user can swim in still water reached
by steps and ladders from the deck. Everything is instanced (one ISM actor per part and
material), plus a few TextRender signs and a few shadowless warm point lights.

Helpers read and reused: city_clear.py (Clearance with allow_water=True; ground() for
the shore root, is_clear()/claim() for every piece), rw_keepout.py (skipped inside the
River Walk keep-out). Reference scripts: city_marina.py (harbor levels: water -3750,
boardwalk -3700, coping -3678; the step-over-rail precedent), par_swim_platforms.py
(over-water habits: floor trace below the surface, shipping-lane and marina/port
keep-outs), par_mermaid_lagoons.py (sealed-basin water habits, the Batch/Frame shape).

Safety: the ONLY actors ever destroyed are phsbx_* from a previous run of this script
(after every material has loaded, so a missing asset leaves the old build intact).
Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by this
job. Every material path is an existing asset verified under unreal/Content/ on this
branch and re-checked at run time. No new assets are created.

Run in the live editor (PC session only):
    py "Scripts/par_harbor_swim_baths.py"
Log: par_harbor_swim_baths.txt next to this script. Never saves. Safe to re-run
(destroys only phsbx_* first). Units are cm, z is up. Bay water z -3750.
Model: Muse Spark 1.3
"""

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

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

P = "phsbx_"
FOLDER = "City/Paradise/HarborBaths"
LOG = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

WZ = -3750.0            # bay water surface (tower_city_bay.WZ)
DZ = -3590.0            # baths deck walking top (170 cm over the water)
SUB0, SUB1 = -3614.0, -3596.0   # deck substrate slab
PLK0, PLK1 = -3596.0, -3590.0   # deck plank strips
FL = -3900.0            # basin floor top (150 cm of water)
COP0, COP1 = -3590.0, -3583.0   # basin coping lip
MARGIN = 50.0

# Deck rect in the site frame (origin on the seawall face x 6500, +lx east into the
# bay, +ly north along the shore, lz up from DZ). The west strip starts at lx 70
# (x 6570), east of the rail line, and joins the step-over bridge (lx -135..70).
LX0, LX1, LYW = 70.0, 5800.0, 1600.0
# Basins (sealed tanks with their own water slabs).
LANE = (1100.0, 3600.0, 150.0, 1400.0)     # 25 m x 12.5 m, 5 lanes along x
OPENB = (1100.0, 3600.0, -1400.0, -150.0)  # open-water basin
WALL_T = 24.0

# The bay as tower_city_bay.py lays it out: our shore stretch is all in water A.
WATER_A = (6500.0, 60000.0, -9000.0, 60000.0)
# Keep-outs other jobs own.
MARINA_EXCL = (6500.0, 17600.0, 5600.0, 12100.0)   # city_marina (job 29)
PORT_EXCL = (12000.0, 22000.0, 14000.0, 30000.0)   # port_entry island search (job 61)
# city_ocean.py's ship channel (cited, not imported: that script builds on import).
HC, HW, HF, R0 = 40.0, 12.0, 10.0, 40000.0
# rail_west (tower_city_bay.railing): posts every ~303.4 cm from y -9900 at x 6485.
# The five candidates below are the rail-post gap centres in the harbour stretch that
# also dodge the shore bollards (x 6460, every 1900 from y -9000): each centre keeps
# every 180 cm-wide bridge piece 90+50=140 cm from the nearest post (gap half is ~152)
# and 300+ cm from the nearest bollard. Tried in order; runtime checks still decide.
BR_HALF = 90.0          # bridge / west-steps half width
CANDIDATES = (-3983.0, -2466.0, -645.0, 872.0, 2086.0)

LOG_LINES = []
COUNT = {}
M = {}


def log(msg):
    LOG_LINES.append(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# Existing materials only, first choice first. A key with nothing loadable stops the
# run before anything is destroyed (RULES checklist item 8). Every path was verified
# under unreal/Content/ on this branch.
MATS = {
    "white": ["/Game/Bay/MI_Bay_ConcreteWhite", "/Game/City/Plazas/M_PLZ_White"],
    "stone": ["/Game/Bay/MI_Bay_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "deck": ["/Game/Bay/MI_Bay_Boardwalk", "/Game/City/RealBuildings/M_RB_Pavers"],
    "deckb": ["/Game/City/RealBuildings/M_RB_Pavers", "/Game/Bay/MI_Bay_Boardwalk"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass", "/Game/Bay/MI_Bay_GlassTeal"],
    "glass_teal": ["/Game/Bay/MI_Bay_GlassTeal", "/Game/City/Storefronts/M_SF_Glass"],
    "steel": ["/Game/Bay/M_Bay_Steel", "/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "dark_metal": ["/Game/City/Furniture/M_Furn_DarkMetal",
                   "/Game/City/StreetLife/M_Lifex_Black"],
    "black": ["/Game/City/StreetLife/M_Lifex_Black",
              "/Game/City/Furniture/M_Furn_DarkMetal"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold",
              "/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream",
              "/Game/City/Storefronts/M_SF_AwningCream"],
    "teal": ["/Game/City/StreetLife/M_Lifex_AwningTeal",
             "/Game/City/StreetLife/M_Lifex_UmbCream"],
    "orange": ["/Game/City/StreetLife/M_Lifex_FruitOrange",
               "/Game/City/StreetLife/M_Lifex_FruitRed"],
    "red": ["/Game/City/StreetLife/M_Lifex_FruitRed",
            "/Game/City/StreetLife/M_Lifex_FruitOrange"],
    "render": ["/Game/City/RealBuildings/M_RBT_Render",
               "/Game/Bay/MI_Bay_ConcreteWhite"],
    "glow_warm": ["/Game/City/Signage/M_SGN_GlowWarm",
                  "/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "bulb_warm": ["/Game/City/StreetLife/M_Lifex_BulbWarm",
                  "/Game/City/Signage/M_SGN_GlowWarm"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_LeafA", "/Game/City/Plazas/M_PLZ_LeafA"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone",
                "/Game/Bay/MI_Bay_Stone"],
}


def load_materials():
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
            raise RuntimeError("no existing material for '%s' (tried %s)"
                               % (key, ", ".join(paths)))
    log("materials: %d existing assets loaded, none created" % len(M))


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch),
                                           yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM component)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError("mesh for %s did not load: %s" % (label, mesh))
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a phsbx_ actor
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
        blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
        so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:  # Map Check: ISM use
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base,
                                        unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    return a


NO_SHADOW = ("glow", "bulb", "water", "glass", "foam", "flame", "warm")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM
    actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError("material key %r is not in MATS" % mk)
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll,
                                         sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll,
                                        r / 50.0, ry / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll,
                                         r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll,
                                           rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor("%s_%s_%s" % (label, mk, mesh.rsplit("/", 1)[-1]),
                      mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights"
            % (n, len(self.q), len(self.texts), len(self.lights)))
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
    a = eas.spawn_actor_from_class(unreal.TextRenderActor,
                                   unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color",
                          unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment",
                              unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment",
                              unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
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
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2],
                                                      a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx east, ly north, lz up from oz (site frames keep yaw 0)."""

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
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw,
                   pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r,
                   self.yaw, 0.0, 0.0, ry)

    def bar(self, label, mk, lx0, ly0, z0, lx1, ly1, z1, thick):
        x0, y0 = self.world(lx0, ly0)
        x1, y1 = self.world(lx1, ly1)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        # positive pitch raises local +x: the bar's top end sits at z1
        pitch = math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz > 0 else -90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0,
                   self.oz + (z0 + z1) / 2.0, ln, thick, thick, yaw, pitch)

    def cone(self, label, mk, lx, ly, zc, length, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + zc, length, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw,
                   pitch, roll)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def on_bay_water(x, y):
    r = WATER_A
    return r[0] <= x <= r[1] and r[2] <= y <= r[3]


def in_shipping_lane(x, y):
    if math.hypot(x, y) < R0:
        return False
    d = abs((math.degrees(math.atan2(y, x)) - HC + 180.0) % 360.0 - 180.0)
    return d <= HW + HF


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


WORLD = [None]


def floor_z(x, y):
    """Traced seabed just below the water surface (starts under the water plane)."""
    r = unreal.SystemLibrary.line_trace_single(
        WORLD[0], unreal.Vector(x, y, WZ - 5.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE,
        True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


# ------------------------------------------------------------------ site checks
def site_ok(clear, cy):
    """Every static check for a baths site centred at (6500, cy). Returns
    (True, base) or (False, reason)."""
    ox = 6500.0
    tag = "harbor baths at y %.0f" % cy
    # 1. the shore root must be the boardwalk deck, flat
    roots = [clear.ground(ox - 120.0 + dx, cy + dy)
             for dx in (0.0, 60.0) for dy in (-BR_HALF, 0.0, BR_HALF)]
    if any(z is None for z in roots):
        return False, "%s: no shore ground traced at the root" % tag
    if not all(-3720.0 <= z <= -3670.0 for z in roots):
        return False, "%s: shore root not the boardwalk (z %s)" % (
            tag, sorted("%.0f" % z for z in roots))
    if max(roots) - min(roots) > 40.0:
        return False, "%s: shore root not flat (range %.0f)" % (tag, max(roots) - min(roots))
    # 2. deck water: open bay water under the deck, the floors and the buoy line
    for lx, ly in ((800.0, 0.0), (2500.0, 0.0), (4500.0, 0.0), (5700.0, 0.0),
                   (5700.0, -1500.0), (5700.0, 1500.0), (6300.0, 0.0),
                   (6300.0, -1500.0), (6300.0, 1500.0)):
        x, y = ox + lx, cy + ly
        if not on_bay_water(x, y):
            return False, "%s: off the bay water at (%.0f, %.0f)" % (tag, x, y)
        if RWK.rw_keepout(x, y):
            return False, "%s: inside the River Walk keep-out at (%.0f, %.0f)" % (tag, x, y)
        if in_shipping_lane(x, y):
            return False, "%s: inside the ship channel lane" % tag
        gz = clear.ground(x, y)
        if gz is not None and gz > WZ + 30.0:
            return False, "%s: dry ground at z %.0f in the water at (%.0f, %.0f)" % (
                tag, gz, x, y)
    # 3. clear of the marina berths and the port island search
    x0, x1 = ox - 150.0, ox + 6500.0
    y0, y1 = cy - 1750.0, cy + 1750.0
    if rects_overlap((x0, x1, y0, y1), MARINA_EXCL):
        return False, "%s: overlaps the marina berths (job 29)" % tag
    if rects_overlap((x0, x1, y0, y1), PORT_EXCL):
        return False, "%s: overlaps the port island search (job 61)" % tag
    # 4. seabed for the piles and walls
    fzs = [floor_z(ox + lx, cy + ly)
           for lx in (800.0, 2500.0, 4500.0, 5700.0)
           for ly in (-1500.0, 0.0, 1500.0)]
    fzs = [z for z in fzs if z is not None]
    base = (min(fzs) - 100.0) if fzs else -4050.0
    if fzs and max(fzs) > WZ - 60.0:
        return False, "%s: water too shallow (floor %.0f)" % (tag, max(fzs))
    return True, base


def boxes_ok(clear, cy):
    """The three clearance boxes: west steps, the step-over bridge (above the rail
    top of -3595 with room to spare), and the main baths box east of the rail."""
    boxes = [
        ("west steps", 6325.0, 6465.0, cy - BR_HALF, cy + BR_HALF, -3700.0, -3480.0),
        ("step-over bridge", 6455.0, 6570.0, cy - BR_HALF, cy + BR_HALF, -3592.0, -3480.0),
        ("main baths", 6560.0, 13000.0, cy - 1750.0, cy + 1750.0, -4060.0, -2960.0),
    ]
    for what, x0, x1, y0, y1, z0, z1 in boxes:
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, margin=MARGIN,
                              what="%s at y %.0f" % (what, cy)):
            return False
    return True


# ------------------------------------------------------------------ builders
def build_deck(f):
    """Pile-supported deck: substrate pieces round the basins, plank strips, fascia."""
    # substrate (basin holes stay open water pits down to their floors)
    pieces = [
        (LX0, 1100.0, -LYW, LYW),          # west entry strip
        (1100.0, 3600.0, 1400.0, LYW),     # north walk
        (1100.0, 3600.0, -LYW, -1400.0),   # south walk
        (1100.0, 3600.0, -150.0, 150.0),   # mid walk between the basins
        (3600.0, LX1, -LYW, LYW),          # east sun deck
    ]
    for x0, x1, y0, y1 in pieces:
        f.box("substrate", "stone", (x0 + x1) / 2.0, (y0 + y1) / 2.0,
              SUB0 - DZ, SUB1 - DZ, x1 - x0, y1 - y0)
        # dark bed under the plank gaps so the joints read as shadow, not stone
        f.box("plank_bed", "black", (x0 + x1) / 2.0, (y0 + y1) / 2.0,
              SUB1 - DZ - 2.0, SUB1 - DZ, x1 - x0, y1 - y0)
    # plank strips along x, split round the basins, two close composite shades
    # alternating strip by strip (1.5 cm shadow gaps between them)
    ly = -LYW + 12.75
    row = 0
    while ly <= LYW - 12.0:
        in_lane = LANE[2] <= ly <= LANE[3]
        in_open = OPENB[2] <= ly <= OPENB[3]
        if in_lane or in_open:
            segs = [(LX0, LANE[0] if in_lane else OPENB[0]), (3600.0, LX1)]
        else:
            segs = [(LX0, LX1)]
        for sx0, sx1 in segs:
            if sx1 - sx0 >= 10.0:
                f.box("plank", "deck" if row % 2 == 0 else "deckb",
                      (sx0 + sx1) / 2.0, ly, PLK0 - DZ, PLK1 - DZ, sx1 - sx0, 24.0)
        ly += 25.5
        row += 1
    # darker border inlay along the deck edges and round the basins
    for lx, ly, w, d in ((3250.0, 1500.0, 4650.0, 60.0), (3250.0, -1500.0, 4650.0, 60.0),
                         (950.0, 0.0, 60.0, 2940.0), (5700.0, 0.0, 60.0, 2940.0),
                         (2350.0, 0.0, 2500.0, 60.0)):
        f.box("deck_inlay", "black", lx, ly, PLK1 - DZ, PLK1 - DZ + 1.5, w, d)
    bump("deck")


def build_walls_piles(f, base):
    """Outer stone enclosure walls from the seabed and support piles under the deck."""
    wt = 30.0
    # west wall split round the bridge mouth (|ly| < 130 stays open)
    for y0, y1 in ((130.0, LYW), (-LYW, -130.0)):
        f.box("outer_wall", "stone", LX0, (y0 + y1) / 2.0, base - DZ, SUB1 - DZ + 4.0,
              wt, y1 - y0)
    f.box("outer_wall", "stone", LX1, 0.0, base - DZ, SUB1 - DZ + 4.0, wt, 2 * LYW)
    for sgn in (-1.0, 1.0):
        f.box("outer_wall", "stone", (LX0 + LX1) / 2.0, sgn * LYW, base - DZ,
              SUB1 - DZ + 4.0, LX1 - LX0, wt)
    # piles: perimeter rows plus two mid rows under the east deck, down into the bed
    px = LX0
    while px <= LX1 + 1.0:
        for py in (-LYW, 0.0, LYW):
            f.cyl("pile", "dark_metal", px, py, base - DZ, SUB0 - DZ, 14.0)
            f.cyl("pile_cap", "dark_metal", px, py, SUB0 - DZ - 26.0, SUB0 - DZ, 20.0)
        px += 500.0
    py = -LYW + 500.0
    while py <= LYW - 400.0:
        for px in (LX0, LX1):
            f.cyl("pile", "dark_metal", px, py, base - DZ, SUB0 - DZ, 14.0)
        py += 500.0
    # perimeter beam ring tying the pile heads
    for lx, ly, w, d in ((LX0, 0.0, 24.0, 2 * LYW), (LX1, 0.0, 24.0, 2 * LYW),
                         ((LX0 + LX1) / 2.0, LYW, LX1 - LX0, 24.0),
                         ((LX0 + LX1) / 2.0, -LYW, LX1 - LX0, 24.0)):
        f.box("pile_beam", "dark_metal", lx, ly, SUB0 - DZ - 60.0, SUB0 - DZ - 30.0, w, d)
    bump("walls+piles")


def build_basin(f, rect, lanes):
    """A sealed basin: pale floor, lane lines, walls, coping, water slab."""
    x0, x1, y0, y1 = rect
    cx, cy, w, d = (x0 + x1) / 2.0, (y0 + y1) / 2.0, x1 - x0, y1 - y0
    f.box("basin_floor", "white", cx, cy, FL - DZ, FL - DZ + 10.0, w, d)
    # dark wet band where the floor meets the walls
    for lx, ly, ww, dd in ((cx, y0 + 45.0, w - 100.0, 90.0), (cx, y1 - 45.0, w - 100.0, 90.0),
                           (x0 + 45.0, cy, 90.0, d - 100.0), (x1 - 45.0, cy, 90.0, d - 100.0)):
        f.box("basin_wetband", "glass_teal", lx, ly, FL - DZ + 10.0, FL - DZ + 12.0, ww, dd)
    if lanes:
        for k in range(5):
            ly = y0 + 125.0 + k * 250.0
            f.box("lane_line", "black", cx, ly, FL - DZ + 10.0, FL - DZ + 12.0, w - 200.0, 30.0)
        # end-wall target crosses on the inner faces, below the waterline
        for ex in (x0 + WALL_T + 4.0, x1 - WALL_T - 4.0):
            for k in range(5):
                ly = y0 + 125.0 + k * 250.0
                f.box("lane_cross_v", "black", ex, ly, -260.0, -160.0, 8.0, 200.0)
                f.box("lane_cross_h", "black", ex, ly, -215.0, -195.0, 8.0, 120.0)
    # walls (side walls full length, end walls butt between them)
    for sgn, horiz in ((1.0, False), (-1.0, False), (1.0, True), (-1.0, True)):
        if horiz:
            f.box("basin_wall", "stone", cx, cy + sgn * (d / 2.0 - WALL_T / 2.0),
                  FL - DZ - 10.0, SUB1 - DZ + 4.0, w, WALL_T)
        else:
            f.box("basin_wall", "stone", cx + sgn * (w / 2.0 - WALL_T / 2.0), cy,
                  FL - DZ - 10.0, SUB1 - DZ + 4.0, WALL_T, d)
    # the water: one open slab between the walls, top exactly at bay level
    f.box("basin_water", "water", cx, cy, FL - DZ + 10.0, WZ - DZ, w - 2 * WALL_T,
          d - 2 * WALL_T)
    # waterline tile band on the inner walls, straddling the water top
    for sgn, horiz in ((1.0, False), (-1.0, False), (1.0, True), (-1.0, True)):
        if horiz:
            f.box("basin_waterline", "glass_teal", cx, cy + sgn * (d / 2.0 - WALL_T - 1.0),
                  WZ - DZ - 15.0, WZ - DZ + 5.0, w - 2 * WALL_T, 4.0)
        else:
            f.box("basin_waterline", "glass_teal", cx + sgn * (w / 2.0 - WALL_T - 1.0), cy,
                  WZ - DZ - 15.0, WZ - DZ + 5.0, 4.0, d - 2 * WALL_T)
    # coping ring proud of the walls (side runs cover the corners)
    cop_w = 64.0
    for sgn in (-1.0, 1.0):
        f.box("basin_coping", "white", cx + sgn * (w / 2.0 - WALL_T / 2.0), cy,
              COP0 - DZ, COP1 - DZ, cop_w, d + 2 * cop_w)
        f.box("basin_coping", "white", cx, cy + sgn * (d / 2.0 - WALL_T / 2.0),
              COP0 - DZ, COP1 - DZ, w - WALL_T - cop_w, cop_w)
    # dark anti-slip nosing on the coping's inner edge
    for sgn in (-1.0, 1.0):
        f.box("coping_nosing", "black", cx + sgn * (w / 2.0 - WALL_T - 12.0), cy,
              COP1 - DZ, COP1 - DZ + 1.5, 24.0, d - WALL_T)
    bump("basins")


def ladder(f, lx, ly, top_dz=0.0):
    """A swim ladder: two rails grabbing over the coping, five rungs to the floor."""
    for dx in (-25.0, 25.0):
        f.cyl("ladder_rail", "steel", lx + dx, ly, FL - DZ + 10.0, top_dz + 60.0, 4.0)
    for z in (FL - DZ + 60.0, FL - DZ + 160.0, FL - DZ + 260.0, FL - DZ + 360.0,
              top_dz - 20.0):
        f.bar("ladder_rung", "steel", lx - 25.0, ly, z, lx + 25.0, ly, z, 3.0)
    bump("ladders")


def build_lane_gear(f):
    """Start blocks, floating lane ropes with floats, lane signs."""
    x0, x1, y0, y1 = LANE
    for k in range(5):
        ly = y0 + 125.0 + k * 250.0
        # start block standing on the west strip deck at the basin's west edge
        f.box("start_base", "white", x0 - 110.0, ly, 0.0, 45.0, 70.0, 70.0)
        f.box("start_pad", "black", x0 - 110.0, ly, 45.0, 48.0, 66.0, 66.0)
        f.box("start_face", "teal", x0 - 73.0, ly, 5.0, 40.0, 4.0, 60.0)
    # lane sign on the west strip facing the shore entry
    for sy in (500.0, 1050.0):
        f.cyl("lane_sign_post", "dark_metal", 900.0, sy, 0.0, 200.0, 5.0)
    f.box("lane_sign_panel", "dark_metal", 900.0, 775.0, 150.0, 210.0, 8.0, 620.0)
    f.text("lane_sign", "LANE SWIM - 25 M", 894.0, 775.0, 182.0, 40, (255, 236, 210),
           yaw=180.0)
    # lane ropes at the surface: end posts, a dark cord, two-tone floats
    for k in range(6):
        ly = y0 + k * 250.0
        f.cyl("rope_post", "steel", x0 + 30.0, ly, COP1 - DZ, COP1 - DZ + 40.0, 3.0)
        f.cyl("rope_post", "steel", x1 - 30.0, ly, COP1 - DZ, COP1 - DZ + 40.0, 3.0)
        f.bar("rope_cord", "black", x0 + 30.0, ly, WZ - DZ + 1.0, x1 - 30.0, ly,
              WZ - DZ + 1.0, 3.0)
        n = int((x1 - x0 - 60.0) / 70.0)
        for i in range(n + 1):
            fx = x0 + 30.0 + (x1 - x0 - 60.0) * i / max(1, n)
            mk = "orange" if (i // 5) % 2 else "white"
            f.ell("rope_float", mk, fx, ly, WZ - DZ + 2.0, 8.0, 8.0, 8.0)
    bump("lane gear")


def build_open_gear(f):
    """Bench ledge with a grab rail, wide entry steps, ladders, buoys."""
    x0, x1, y0, y1 = OPENB
    cx = (x0 + x1) / 2.0
    # submerged bench ledge along the south wall + stainless grab rail over it
    f.box("bench_ledge", "white", cx, y0 + WALL_T + 45.0, FL - DZ + 10.0, WZ - DZ - 60.0,
          x1 - x0 - 200.0, 90.0)
    for bx in (x0 + 300.0, cx, x1 - 300.0):
        f.cyl("bench_rail_post", "steel", bx, y0 + WALL_T + 45.0, WZ - DZ - 90.0,
              WZ - DZ + 30.0, 3.0)
    f.bar("bench_rail", "steel", x0 + 300.0, y0 + WALL_T + 45.0, WZ - DZ + 30.0,
          x1 - 300.0, y0 + WALL_T + 45.0, WZ - DZ + 30.0, 5.0)
    # submerged entry steps inside the basin against its west wall (open risers:
    # the top two treads stand above the water, the lower two below it)
    for k, top in enumerate((-3650.0, -3700.0, -3750.0, -3800.0)):
        sx = x0 + WALL_T + 30.0 + k * 55.0
        f.box("entry_step", "white", sx + 27.5, -775.0, top - DZ - 14.0, top - DZ,
              55.0, 700.0)
    for sgn in (-1.0, 1.0):
        sy = -775.0 + sgn * 360.0
        f.bar("entry_rail", "steel", x0 + WALL_T + 10.0, sy, COP1 - DZ + 90.0,
              x0 + WALL_T + 250.0, sy, -3800.0 - DZ + 90.0, 5.0)
    ladder(f, x1 - 60.0, -500.0)
    ladder(f, x1 - 60.0, -1100.0)
    # two moored swim buoys bobbing in the basin
    for bx, by in ((x0 + 700.0, -500.0), (x1 - 700.0, -1000.0)):
        f.ell("basin_buoy", "orange", bx, by, WZ - DZ + 2.0, 22.0, 22.0, 22.0)
        f.cyl("basin_buoy_base", "white", bx, by, WZ - DZ - 8.0, WZ - DZ + 2.0, 10.0)
    bump("open-basin gear")


def rail_run(f, lx0, ly0, lx1, ly1, gaps=()):
    """Glass rail: posts, a glass panel band and a steel top rail, with gaps
    (each a (t0, t1) fraction range left open, e.g. at ladders)."""
    ln = math.hypot(lx1 - lx0, ly1 - ly0)
    if ln < 30.0:
        return
    yawr = math.degrees(math.atan2(ly1 - ly0, lx1 - lx0))
    segs, cur = [], 0.0
    for t0, t1 in sorted(gaps) + [(2.0, 2.0)]:
        if t0 > cur:
            segs.append((cur, min(t0, 1.0)))
        cur = max(cur, t1)
    for a, b in segs:
        if b - a < 0.02:
            continue
        mx, my = lx0 + (lx1 - lx0) * (a + b) / 2.0, ly0 + (ly1 - ly0) * (a + b) / 2.0
        seglen = ln * (b - a)
        f.boxc("rail_glass", "glass", mx, my, 55.0, seglen, 3.0, 80.0, yaw=yawr)
        f.boxc("rail_top", "steel", mx, my, 100.0, seglen, 8.0, 8.0, yaw=yawr)
        n = max(2, int(math.ceil(seglen / 300.0)) + 1)
        for i in range(n):
            t = a + (b - a) * i / (n - 1)
            f.cyl("rail_post", "steel", lx0 + (lx1 - lx0) * t, ly0 + (ly1 - ly0) * t,
                  0.0, 104.0, 4.0)
    bump("rails")


def build_entry(f):
    """West steps up from the boardwalk, the step-over bridge over the shore rail,
    the entry sign and the attendant kiosk."""
    # seven treads from the boardwalk deck (-3700) to the bridge plate (-3590);
    # the last tread ends 2 cm shy of the plate (an expansion joint, never touching)
    for k in range(7):
        top = -3700.0 + (k + 1) * (110.0 / 7.0)
        sx0 = 6330.5 + k * 17.5
        f.box("entry_stair", "white", sx0 + 8.75 - 6500.0, 0.0, top - 18.0 - DZ,
              top - DZ, 17.5, 2 * BR_HALF)
    # sloped stringers + handrails over the stair
    for sgn in (-1.0, 1.0):
        sy = sgn * (BR_HALF - 6.0)
        f.bar("stair_stringer", "steel", -169.5, sy, -3700.0 - DZ + 6.0, -44.5, sy,
              -3590.0 - DZ + 6.0, 10.0)
        f.bar("stair_rail", "steel", -169.5, sy, -3700.0 - DZ + 95.0, -44.5, sy,
              -3590.0 - DZ + 95.0, 5.0)
        for t in (0.0, 0.5, 1.0):
            px = -169.5 + 125.0 * t
            surf = -3700.0 - DZ + 110.0 * t
            f.cyl("stair_rail_post", "steel", px, sy, surf, surf + 100.0, 3.0)
    # bridge plate spanning the rail line (its underside clears the rail tops)
    f.box("bridge_plate", "steel", (-45.0 + 70.0) / 2.0, 0.0, -3590.0 - DZ - 8.0,
          -3590.0 - DZ, 115.0, 2 * BR_HALF)
    for sgn in (-1.0, 1.0):
        sy = sgn * (BR_HALF - 6.0)
        for bx in (-35.0, 60.0):
            f.cyl("bridge_rail_post", "steel", bx, sy, -3590.0 - DZ, -3590.0 - DZ + 105.0,
                  3.5)
        f.bar("bridge_rail", "steel", -35.0, sy, -3590.0 - DZ + 100.0, 60.0, sy,
              -3590.0 - DZ + 100.0, 5.0)
        f.bar("bridge_rail_mid", "steel", -35.0, sy, -3590.0 - DZ + 55.0, 60.0, sy,
              -3590.0 - DZ + 55.0, 4.0)
    # entry sign facing the shore (west): posts, panel, lit name
    for sy in (1150.0, 1450.0):
        f.cyl("sign_post", "dark_metal", 250.0, sy, 0.0, 320.0, 6.0)
    f.box("sign_panel", "dark_metal", 250.0, 1300.0, 180.0, 300.0, 8.0, 420.0)
    f.text("sign_name", "SALTLINE BATHS", 244.0, 1300.0, 250.0, 52, (255, 236, 210),
           yaw=180.0)
    f.text("sign_sub", "HARBOUR SWIM", 244.0, 1300.0, 205.0, 30, (170, 200, 205),
           yaw=180.0)
    # attendant kiosk: base, three walls, serving counter, roof, goods, light
    kx, ky = 950.0, -1250.0
    f.box("kiosk_base", "white", kx, ky, -6.0, 8.0, 280.0, 280.0)
    f.box("kiosk_floor", "deck", kx, ky, 8.0, 10.0, 264.0, 264.0)
    for wx, wy, w, d in ((kx - 134.0, ky, 12.0, 280.0), (kx, ky - 134.0, 280.0, 12.0),
                         (kx, ky + 134.0, 280.0, 12.0)):
        f.box("kiosk_wall", "render", wx, wy, 10.0, 250.0, w, d)
    f.box("kiosk_counter", "white", kx + 100.0, ky, 10.0, 105.0, 70.0, 240.0)
    f.box("kiosk_counter_top", "dark_metal", kx + 100.0, ky, 105.0, 110.0, 80.0, 250.0)
    f.box("kiosk_shelf", "white", kx - 100.0, ky, 150.0, 156.0, 60.0, 240.0)
    for i, (ty, mk) in enumerate(((-80.0, "cream"), (-20.0, "teal"), (40.0, "cream"),
                                  (100.0, "teal"))):
        f.box("kiosk_towel", mk, kx - 100.0, ky + ty, 156.0, 176.0, 56.0, 44.0)
    for i, jx in enumerate((-60.0, 0.0, 60.0)):
        f.cyl("kiosk_jug", "glass_teal", kx + 100.0, ky + jx, 110.0, 150.0, 12.0)
        f.cyl("kiosk_jug_lid", "brass", kx + 100.0, ky + jx, 150.0, 158.0, 6.0)
    f.box("kiosk_roof", "white", kx, ky, 250.0, 266.0, 340.0, 340.0)
    f.box("kiosk_fascia", "teal", kx + 140.0, ky, 236.0, 266.0, 6.0, 300.0)
    f.text("kiosk_menu", "JUICE - TOWELS", kx + 144.0, ky, 200.0, 30, (255, 236, 210),
           yaw=0.0)
    f.light("kiosk_light", kx, ky, 230.0, 260.0, 650.0)
    bump("entry+kiosk")


def build_sauna(f):
    """Glass-front sauna hut on the east deck: benches, heater, signs, light."""
    sx, sy, w, d = 4300.0, 950.0, 800.0, 500.0
    f.box("sauna_floor", "deck", sx, sy, 0.0, 6.0, w, d)
    # white walls: north, east, west; the south face is glass with a door gap
    f.box("sauna_wall", "render", sx, sy + d / 2.0 - 6.0, 6.0, 266.0, w, 12.0)
    f.box("sauna_wall", "render", sx + w / 2.0 - 6.0, sy, 6.0, 266.0, 12.0, d)
    f.box("sauna_wall", "render", sx - w / 2.0 + 6.0, sy, 6.0, 266.0, 12.0, d)
    # south glass front: mullions every 80, glass panes, an open door leaf
    door_x = sx - w / 2.0 + 120.0
    px = sx - w / 2.0 + 6.0
    while px <= sx + w / 2.0 - 6.0:
        f.box("sauna_mullion", "dark_metal", px, sy - d / 2.0 + 6.0, 6.0, 250.0,
              8.0, 12.0)
        px += 80.0
    gx = sx - w / 2.0 + 46.0
    while gx <= sx + w / 2.0 - 46.0:
        if not (gx + 36.0 > door_x - 55.0 and gx - 36.0 < door_x + 55.0):
            f.box("sauna_glass", "glass", gx, sy - d / 2.0 + 6.0, 30.0, 240.0, 72.0, 3.0)
        gx += 80.0
    f.box("sauna_transom", "dark_metal", sx, sy - d / 2.0 + 6.0, 240.0, 250.0, w, 12.0)
    f.box("sauna_door", "glass", door_x + 28.0, sy - d / 2.0 - 30.0, 10.0, 230.0, 86.0,
          3.0, yaw=28.0)
    f.cyl("sauna_door_pull", "brass", door_x + 52.0, sy - d / 2.0 - 62.0, 90.0, 170.0,
          2.0)
    # a step up into the doorway from the deck
    f.box("sauna_step", "white", door_x, sy - d / 2.0 - 55.0, 0.0, 12.0, 130.0, 90.0)
    # roof slab with an overhang and a dark fascia
    f.box("sauna_roof", "white", sx, sy, 266.0, 282.0, w + 120.0, d + 120.0)
    f.box("sauna_fascia", "dark_metal", sx, sy - d / 2.0 - 60.0, 250.0, 282.0,
          w + 120.0, 8.0)
    # bench tiers along the north wall (pale composite, never brown)
    for tier, top in ((0, 150.0), (1, 230.0)):
        depth = 90.0 if tier == 0 else 70.0
        by = sy + d / 2.0 - 60.0 - tier * 95.0
        f.box("sauna_bench", "white", sx, by, top - 14.0, top, w - 120.0, depth)
        for bx in (sx - w / 2.0 + 80.0, sx + w / 2.0 - 80.0):
            f.box("sauna_bench_leg", "dark_metal", bx, by, 6.0, top - 14.0, 10.0,
                  depth - 10.0)
    # heater in the east corner: dark body, glowing stones, guard rail
    hx, hy = sx + w / 2.0 - 110.0, sy - d / 2.0 + 130.0
    f.box("sauna_heater", "black", hx, hy, 6.0, 90.0, 90.0, 90.0)
    for i, (ox, oy) in enumerate(((-20.0, -15.0), (5.0, -20.0), (20.0, 5.0),
                                 (-5.0, 20.0), (15.0, -5.0))):
        f.ell("sauna_stone", "glow_warm", hx + ox, hy + oy, 96.0, 12.0, 12.0, 9.0)
    for gx, gy in ((hx - 70.0, hy - 70.0), (hx + 70.0, hy - 70.0), (hx - 70.0, hy + 70.0)):
        f.cyl("sauna_guard", "steel", gx, gy, 6.0, 110.0, 3.0)
    f.bar("sauna_guard_rail", "steel", hx - 70.0, hy - 70.0, 110.0, hx + 70.0, hy - 70.0,
          110.0, 4.0)
    f.bar("sauna_guard_rail", "steel", hx - 70.0, hy - 70.0, 110.0, hx - 70.0, hy + 70.0,
          110.0, 4.0)
    f.text("sauna_sign", "SAUNA", sx, sy - d / 2.0 - 8.0, 300.0, 42, (255, 214, 170),
           yaw=-90.0)
    f.light("sauna_light", sx, sy, 240.0, 320.0, 800.0, (255, 196, 140))
    bump("sauna")


def build_changing_showers(f):
    """Four open changing cubicles with curtains, and two shower posts."""
    for i, mk in enumerate(("cream", "teal", "cream", "teal")):
        ux = 4000.0 + i * 200.0
        uy = -1175.0
        # side + back walls, no roof (open air)
        f.box("change_wall", "render", ux - 90.0, uy, 0.0, 220.0, 10.0, 450.0)
        f.box("change_wall", "render", ux + 90.0, uy, 0.0, 220.0, 10.0, 450.0)
        f.box("change_wall", "render", ux, uy - 220.0, 0.0, 220.0, 190.0, 10.0)
        # curtain rail + fabric curtain drawn to one side of the front
        f.bar("change_rail", "dark_metal", ux - 90.0, uy + 220.0, 215.0, ux + 90.0,
              uy + 220.0, 215.0, 4.0)
        f.box("change_curtain", mk, ux - 45.0, uy + 220.0, 60.0, 212.0, 90.0, 4.0)
        # bench + folded towel inside
        f.box("change_bench", "white", ux + 40.0, uy - 120.0, 45.0, 55.0, 80.0, 180.0)
        f.box("change_towel", "white" if mk == "teal" else "teal", ux + 40.0, uy - 120.0,
              55.0, 65.0, 60.0, 50.0)
    # shower posts: pole, head, knobs, pad and grate
    for sx, sy in ((5200.0, -1150.0), (5200.0, -950.0)):
        f.cyl("shower_base", "dark_metal", sx, sy, 0.0, 10.0, 16.0)
        f.cyl("shower_pole", "steel", sx, sy, 8.0, 220.0, 5.0)
        f.bar("shower_arm", "steel", sx, sy, 215.0, sx, sy + 45.0, 215.0, 4.0)
        f.cyl("shower_head", "steel", sx, sy + 45.0, 208.0, 216.0, 14.0)
        f.box("shower_pad", "black", sx, sy + 20.0, 0.0, 3.0, 120.0, 120.0)
        f.box("shower_grate", "dark_metal", sx, sy + 20.0, 3.0, 5.0, 60.0, 60.0)
        for kx in (-12.0, 12.0):
            f.cyl("shower_knob", "brass", sx + kx, sy - 8.0, 90.0, 110.0, 4.0)
    bump("changing+showers")


def lounger(f, lx, ly, yaw, cushion, towel_mk):
    """A sun lounger: legs, frame, cushion, tilted back, folded towel."""
    g = f.sub(lx, ly, yaw)
    for ax in (-25.0, 25.0):
        for ay in (-70.0, 70.0):
            g.box("lounge_leg", "dark_metal", ax, ay, 18.0, 48.0, 8.0, 8.0)
    g.box("lounge_frame", "white", 0.0, 10.0, 48.0, 60.0, 62.0, 170.0)
    g.box("lounge_cushion", cushion, 0.0, 10.0, 60.0, 70.0, 58.0, 160.0)
    g.box("lounge_back", cushion, 0.0, -95.0, 60.0, 70.0, 58.0, 60.0, pitch=-38.0)
    g.box("lounge_towel", towel_mk, 0.0, 30.0, 70.0, 74.0, 44.0, 80.0)
    bump("loungers")


def umbrella(f, lx, ly, mk):
    f.cyl("umb_base", "dark_metal", lx, ly, 0.0, 10.0, 30.0)
    f.cyl("umb_pole", "white", lx, ly, 8.0, 238.0, 4.0)
    f.cone("umb_canopy", mk, lx, ly, 238.0 + 35.0, 70.0, 160.0)
    f.cyl("umb_finial", "brass", lx, ly, 308.0, 322.0, 3.0)
    bump("umbrellas")


def build_sundeck(f):
    """Loungers, umbrellas, lifeguard chair, planters, festoons, flag, buoy line."""
    # lounger rows on the east deck, all facing the bay (east), cushions
    # alternating, towels opposite
    for r, ly in enumerate((250.0, -250.0)):
        for i, lx in enumerate((3900.0, 4300.0, 4700.0, 5100.0)):
            cushion = "teal" if (i + r) % 2 else "cream"
            towel = "cream" if cushion == "teal" else "teal"
            lounger(f, lx, ly, -90.0, cushion, towel)
    for lx, mk in ((4100.0, "cream"), (4500.0, "teal"), (4900.0, "cream")):
        umbrella(f, lx, 0.0, mk)
    # benches on the mid walkway facing the basins
    for sgn in (1.0, -1.0):
        f.box("deck_bench_seat", "white", 2350.0, sgn * 60.0, 45.0, 55.0, 220.0, 55.0)
        f.box("deck_bench_back", "white", 2350.0, sgn * 95.0, 45.0, 110.0, 220.0, 10.0)
        for bx in (2260.0, 2440.0):
            f.box("deck_bench_leg", "dark_metal", bx, sgn * 60.0, 0.0, 45.0, 10.0, 45.0)
    # lifeguard chair at the east edge, facing the bay
    gx, gy = 5550.0, 0.0
    for ox, oy in ((-60.0, -60.0), (60.0, -60.0), (-60.0, 60.0), (60.0, 60.0)):
        f.bar("guard_leg", "white", gx + ox, gy + oy, 0.0, gx + ox * 0.5, gy + oy * 0.5,
              260.0, 10.0)
    f.box("guard_platform", "white", gx, gy, 260.0, 272.0, 180.0, 180.0)
    f.box("guard_seat", "teal", gx + 20.0, gy, 300.0, 312.0, 70.0, 70.0)
    f.box("guard_back", "teal", gx + 55.0, gy, 312.0, 380.0, 12.0, 70.0)
    f.bar("guard_footrest", "steel", gx - 70.0, gy - 40.0, 250.0, gx - 70.0, gy + 40.0,
          250.0, 4.0)
    for ox in (-70.0, 70.0):
        f.cyl("guard_roof_post", "steel", gx + ox, gy - 70.0, 272.0, 420.0, 3.5)
        f.cyl("guard_roof_post", "steel", gx + ox, gy + 70.0, 272.0, 420.0, 3.5)
    f.box("guard_roof", "cream", gx, gy, 420.0, 432.0, 220.0, 220.0)
    f.ell("guard_buoy", "orange", gx - 95.0, gy, 200.0, 30.0, 12.0, 30.0)
    # planters along the east edge with clipped shrubs
    for py in (-1300.0, -900.0, 900.0, 1300.0):
        f.box("planter", "planter", 5650.0, py, 0.0, 42.0, 200.0, 90.0)
        f.box("planter_soil", "soil", 5650.0, py, 34.0, 40.0, 184.0, 74.0)
        for dx in (-60.0, 0.0, 60.0):
            f.ell("planter_shrub", "leaf", 5650.0 + dx, py, 72.0, 34.0, 30.0, 28.0)
            if dx == 0.0:
                f.ell("planter_flower", "red", 5650.0 + dx, py + 28.0, 66.0, 10.0, 9.0,
                      8.0)
    # festoon poles + sagging wires with warm bulbs over the lounger rows
    poles = [(3800.0, -700.0), (3800.0, 700.0), (5300.0, -700.0), (5300.0, 700.0)]
    for px, py in poles:
        f.cyl("festoon_pole", "dark_metal", px, py, 0.0, 520.0, 6.0)
        f.cyl("festoon_base", "dark_metal", px, py, 0.0, 12.0, 18.0)
        f.ell("festoon_cap", "bulb_warm", px, py, 524.0, 8.0, 8.0, 10.0)
    for (ax, ay), (bx, by) in [((3800.0, -700.0), (3800.0, 700.0)),
                               ((5300.0, -700.0), (5300.0, 700.0))]:
        span = math.hypot(bx - ax, by - ay)
        n = max(4, int(math.ceil(span / 200.0)))
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            x0, y0 = ax + (bx - ax) * t0, ay + (by - ay) * t0
            x1, y1 = ax + (bx - ax) * t1, ay + (by - ay) * t1
            z0 = 520.0 - 60.0 * 4.0 * t0 * (1.0 - t0)
            z1 = 520.0 - 60.0 * 4.0 * t1 * (1.0 - t1)
            f.bar("festoon_wire", "black", x0, y0, z0, x1, y1, z1, 2.0)
            if i < n:
                f.ell("festoon_bulb", "bulb_warm", x1, y1, z1 - 12.0, 6.0, 6.0, 8.0)
    f.light("deck_light_w", 3800.0, 0.0, 450.0, 320.0, 1100.0)
    f.light("deck_light_e", 5300.0, 0.0, 450.0, 320.0, 1100.0)
    # flag mast at the north-east corner
    f.cyl("flag_pole", "steel", 5600.0, 1400.0, 0.0, 600.0, 5.0)
    f.ell("flag_truck", "brass", 5600.0, 1400.0, 604.0, 8.0, 8.0, 8.0)
    f.box("flag", "white", 5665.0, 1400.0, 520.0, 590.0, 130.0, 3.0)
    f.box("flag_stripe", "teal", 5665.0, 1400.0, 548.0, 566.0, 130.0, 3.4)
    # buoy line enclosing the swim area east of the deck
    prev = None
    for i in range(13):
        by = -1500.0 + i * 250.0
        mk = "orange" if i % 2 == 0 else "white"
        f.ell("swim_buoy", mk, 6300.0, by, WZ - DZ + 2.0, 26.0, 26.0, 26.0)
        f.cyl("swim_buoy_base", "white", 6300.0, by, WZ - DZ - 10.0, WZ - DZ + 2.0, 12.0)
        if prev is not None:
            f.bar("swim_rope", "white", 6300.0, prev, WZ - DZ + 2.0, 6300.0, by,
                  WZ - DZ + 2.0, 3.0)
        prev = by
    bump("sundeck")


def build_lights(f):
    """Underwater cool lights in the basins (the warm deck lights queue with the
    festoon poles and the kiosk/sauna)."""
    x0, x1 = LANE[0], LANE[1]
    f.light("lane_uw_w", x0 + 500.0, 775.0, FL - DZ + 60.0, 420.0, 900.0,
            (180, 220, 255))
    f.box("uw_lens", "glass_teal", x0 + 500.0, 775.0, FL - DZ + 52.0, FL - DZ + 58.0,
          30.0, 30.0)
    f.light("lane_uw_e", x1 - 500.0, 775.0, FL - DZ + 60.0, 420.0, 900.0,
            (180, 220, 255))
    f.box("uw_lens", "glass_teal", x1 - 500.0, 775.0, FL - DZ + 52.0, FL - DZ + 58.0,
          30.0, 30.0)
    f.light("open_uw", (OPENB[0] + OPENB[1]) / 2.0, -775.0, FL - DZ + 60.0, 380.0,
            900.0, (180, 220, 255))
    f.box("uw_lens", "glass_teal", (OPENB[0] + OPENB[1]) / 2.0, -775.0,
          FL - DZ + 52.0, FL - DZ + 58.0, 30.0, 30.0)
    bump("uw lights")


# ------------------------------------------------------------------ run
def clear_old():
    mine = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        eas.destroy_actor(a)
    return len(mine)


def run():
    WORLD[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    log("par_harbor_swim_baths: start (prefix %s, folder %s)" % (P, FOLDER))
    load_materials()
    n_old = clear_old()
    log("destroyed %d %s* actors from an earlier run (nothing else is ever destroyed)"
        % (n_old, P))
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    for cy in CANDIDATES:
        ok, base = site_ok(clear, cy)
        if ok is not True:
            log("skip candidate y %.0f: %s" % (cy, base))
            continue
        if not boxes_ok(clear, cy):
            log("skip candidate y %.0f: clearance box blocked (see skip lines above)" % cy)
            continue
        ox = 6500.0
        f = Frame(b, ox, cy, DZ)
        build_deck(f)
        build_walls_piles(f, base)
        build_basin(f, LANE, True)
        build_basin(f, OPENB, False)
        build_lane_gear(f)
        build_open_gear(f)
        ladder(f, LANE[0] + 40.0, 1400.0 - 150.0)
        ladder(f, LANE[0] + 40.0, 150.0 + 150.0)
        # glass rails on the open water edges (gaps at the bay ladders)
        rail_run(f, LX0, LYW, LX1, LYW)
        rail_run(f, LX0, -LYW, LX1, -LYW)
        rail_run(f, LX1, -LYW, LX1, LYW, gaps=[(0.40, 0.46), (0.585, 0.645)])
        ladder(f, LX1 - 20.0, -225.0, top_dz=0.0)
        ladder(f, LX1 - 20.0, 375.0, top_dz=0.0)
        build_entry(f)
        build_sauna(f)
        build_changing_showers(f)
        build_sundeck(f)
        build_lights(f)
        clear.claim(6325.0, 6465.0, cy - BR_HALF, cy + BR_HALF, -3700.0, -3480.0)
        clear.claim(6455.0, 6570.0, cy - BR_HALF, cy + BR_HALF, -3592.0, -3480.0)
        clear.claim(6560.0, 13000.0, cy - 1750.0, cy + 1750.0, -4060.0, -2960.0)
        log("SALTLINE BATHS: built at y %.0f (seabed base %.0f)" % (cy, base))
        bump("sites")
        break
    else:
        log("no clear shore site: nothing built")
    parts = b.count()
    b.flush()
    log("queued %d instanced pieces" % parts)
    log("skipped spots: %d" % clear.skipped)
    for key in sorted(COUNT):
        log("count %s: %d" % (key, COUNT[key]))
    log("nothing hidden, no existing actor moved or removed; only %s* actors from "
        "the previous run destroyed" % P)


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2600:])
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG_LINES) + "\n")
except Exception:  # noqa: BLE001
    pass
