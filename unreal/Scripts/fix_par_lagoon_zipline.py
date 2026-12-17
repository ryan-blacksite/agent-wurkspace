"""par_lagoon_zipline (SWARM.md job 947, label prefix plzpx_, folder City/Paradise/LagoonZipline).

Ryan's request, word for word (SWARM.md job table row 947): "Lagoon zipline (rideable):
towers on two shores with a zipline across the lagoon and a landing deck bar; the user can
ride it | plzpx_ | City/Paradise/LagoonZipline | | open"

Governing section (SWARM.md, "Passes on 825-917 and paradise layer 11 (918-958, Dec 14)"),
word for word: "941-958 are add-only hangouts for every family: own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's
tower, clear of every earlier job's pieces and every boat lane. The rideable ones
(par_lagoon_zipline, par_lazy_river_loop) must be usable by the user. Every merge gate
and RULES.md rule holds. No final pass."

What it builds and where (found at run time, nothing guessed in advance): one lagoon zipline
facility on a clear, level spot inside a Lagoon Resort block (ring 3 resort blocks E-K x
S9-S10, district_plan.theme_blocks("resort"), job 198's district), at least OP.EDGE_KEEP
inside the block line so no street, sidewalk or neighbour's lot is touched. The facility is
57 m x 34 m on its own stone plinth: a lagoon basin (open water sheet over a pale floor,
stone walls and segmented coping, stepped sand berms sloping into the water at both ends,
entry steps through a gap in the south wall with handrails) between two shores. On the west
shore a steel launch tower (braced legs on foundation pads, a railed deck 7.8 m up reached by
a walkable 52-tread stair flight up the tower's west face and a connector landing, queue
rails, a harness rack with helmets, a lounge bench, planters, festoon lights and a lit
LAGOON ZIPLINE sign) with a launch platform cantilevered over the shore and a head frame
holding the cable anchor. The cable (thin steel wire rope on a sagging centreline, real
pulley-wheel trolleys parked at the heads) runs 30 m across the lagoon water to a catch
frame on the east shore's lower landing deck (brake housing, landing mat, a walkable stair
down to the plinth), dressed as the landing deck bar: counter with a lit strip, back bar
with bottle shelves, stools, a pergola, daybeds and an umbrella on the sand apron, shrub
planters, festoon lights and a lit TOUCAN LANDING BAR sign. Shore dressing on the plinth:
sand aprons, a lifeguard chair facing the lagoon, path bollards, round planters with palms
and shrubs, uplights, and three shadowless warm point lights.

Rideable: the launch deck is reached on foot (stairs traced to the plinth), the rider clips
in at the head frame 10.8 m over the plinth deck, the cable falls at a steady grade about
7 m over the lagoon water at mid-span, and the catch platform meets the rider at the far
shore with stairs down beside the bar. Job 290 handover, the way par_waterpark_tower.py
does it: the rider centreline (seat height under the cable) is written at run time to
unreal/Content/Rides/plzpx_ride_1.json and an actor labelled plzpx_ride_1 tagged WurkRide
stands at the launch platform.

Siting (checked at run time): candidates are lattice points inside each resort block,
centre-out from the district centre; a candidate must keep the whole footprint plus its rim
inside the block's buildable square, stand on dry traced ground (no water, pool or lagoon
surface under any sample point) whose level varies by at most 200 cm, pass
Clearance.is_clear over the full claimed box, and stay off the River Walk keep-out. The
first candidate that passes is claimed and built; if none passes, nothing is built and the
log says why. The resort's own pools and lagoon (rsrx_) are never covered: they block the
clearance box wherever they stand, and the water check rejects their surfaces directly.

Safety: the ONLY actors ever destroyed are plzpx_ from a previous run of this script
(destroyed after every material and mesh has loaded, so a missing asset leaves the old
build intact). Nothing existing is moved, hidden, re-materialled or deleted; nothing is
hidden by this job. Existing materials and meshes only, no new assets; every path was
checked under unreal/Content/ on this branch. Repeated parts are instanced (one
InstancedStaticMeshComponent actor per part and material), signs are lit TextRender actors,
lights cast no shadows, and there are no people.

Run in the live editor (PC session only, after job 198 r3_resort):
    py "Scripts/par_lagoon_zipline.py"
Log: par_lagoon_zipline.txt next to this script. Never saves. Safe to re-run (destroys
only plzpx_* first). Units are centimetres, z is up.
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
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402
import rw_keepout as RWK  # noqa: E402

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

P = "plzpx_"
FOLDER = "City/Paradise/LagoonZipline"
RIDES_DIR = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides"))
LOG = os.path.splitext(__file__)[0] + ".txt"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
TYRE = "/Game/City/Traffic/SM_Traf_Tyre_std"
RIMESH = "/Game/City/Traffic/SM_Traf_Rim_std"
ROUND = "/Game/City/StreetLife/SM_Lifex_RoundPlanter"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first. A key with no loadable path stops the run
# before anything is destroyed (RULES checklist item 8). Every path verified on this branch.
MATS = {
    "stone": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_white": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", SF + "MI_SF_Stone"],
    "pavers": [LX + "M_Lifex_PaverField", "/Game/City/RealBuildings/M_RB_Pavers"],
    "pavers_inlay": [LX + "M_Lifex_PaverInlay", LX + "M_Lifex_PaverField"],
    "glass": [SF + "MI_SF_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass", SF + "MI_SF_PaleStone"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "blackmetal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_AwningTeal"],
    "teal": [LX + "M_Lifex_AwningTeal", "/Game/Bay/MI_Bay_GlassTeal"],
    "coral": [LX + "M_Lifex_FruitRed", SF + "MI_SF_AwningRed"],
    "sand": ["/Game/Bay/M_Bay_Sand", SF + "MI_SF_StoneLight"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "pool_floor": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Stone"],
    "leaf": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "sign": ["/Game/City/RealBuildings/M_RBT_PavilionGlow", LX + "M_Lifex_BulbWarm"],
    "lens": [LX + "M_Lifex_UplightLens", LX + "M_Lifex_BulbWarm"],
    "tyre": ["/Game/City/Traffic/M_Traf_Tyre"],
    "rim": ["/Game/City/Traffic/M_Traf_Rim_std"],
}

NO_SHADOW = ("bulb", "warm", "sign", "lens", "glass", "water", "wire")

# Facility dimensions (local frame: lx along the zipline, ly across, z from the plinth top).
FX = 2850.0        # plinth half length (57 m facility)
FY = 1700.0        # plinth half width
RIM = 150.0        # clearance rim past the footprint, each side
DECK_WALK = 6.0    # plinth walk surface (deck slab top)
LAUNCH_TOP = 786.0   # launch deck walk surface
LAND_TOP = 266.0   # landing deck walk surface
ANCHOR_L = (-1470.0, 0.0, 1105.0)   # cable anchor at the launch head frame
ANCHOR_E = (1470.0, 0.0, 545.0)     # cable anchor at the landing catch frame
SAG = 100.0
CLAIM_H = 1400.0   # claimed height over the plinth base (sign top is 1240)

L = []
COUNT = {}
M = {}
PALM_H = [950.0]
RIDES = []
CLEAR = None
WORLD = None


def log(msg):
    L.append(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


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
            raise RuntimeError("no existing material for '%s' (tried %s)" % (key, ", ".join(paths)))
    for path in (PALM, SHRUB, TYRE, RIMESH, ROUND, CUBE, CYL, SPHERE):
        if not eal.does_asset_exist(path):
            raise RuntimeError("required mesh missing: %s" % path)
    sm = unreal.load_asset(PALM)
    try:
        bb = sm.get_bounding_box()
        PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
    except Exception as ex:  # noqa: BLE001
        log("palm bounds not read (%s); assuming %.0f cm" % (ex, PALM_H[0]))
    log("materials: %d existing assets loaded, none created; palm %.0f cm at scale 1"
        % (len(M), PALM_H[0]))


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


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
                 yaw=yaw, pitch=pitch, sx=ln / 100.0, sy=w / 100.0, sz=h / 100.0)


_flagged = set()


class Batch:
    """Queues instances by part key (one mesh + one material per key) and flushes to ISM actors."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def put(self, key, mesh, mat, t, shadow=True):
        if t is None:
            return
        e = self.q.setdefault(key, [mesh, mat, [], True])
        if not shadow:
            e[3] = False
        e[2].append(t)

    def box(self, key, mat, x0, x1, y0, y1, z0, z1, yaw=0.0, shadow=True):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05:
            return
        self.put(key, CUBE, mat,
                 xform((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, yaw,
                       (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0), shadow)

    def obox(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if min(sx, sy, sz) < 0.05:
            return
        self.put(key, CUBE, mat, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0,
                                       pitch=pitch, roll=roll), shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        if r < 0.3 or abs(z1 - z0) < 0.3:
            return
        self.put(key, CYL, mat,
                 xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, abs(z1 - z0) / 100.0), shadow)

    def ell(self, key, mat, x, y, z, rx, ry, rz, shadow=True):
        if min(rx, ry, rz) < 0.3:
            return
        self.put(key, SPHERE, mat, xform(x, y, z, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def beam(self, key, mat, p, q, w, h=None, shadow=True):
        self.put(key, CUBE, mat, beam_t(p, q, w, h), shadow)

    def mesh(self, key, path, mat, x, y, z, yaw=0.0, s=1.0, sy=None, sz=None, shadow=True):
        self.put(key, path, mat, xform(x, y, z, yaw, s,
                                       s if sy is None else sy, s if sz is None else sz), shadow)

    def text(self, label, txt, x, y, z, yaw, size):
        self.texts.append((label, txt, x, y, z, yaw, size))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        n = 0
        for key, (mesh, mat, ts, shadow) in sorted(self.q.items()):
            sm = unreal.load_asset(mesh)
            if sm is None:
                log("mesh %s did not load: %s skipped" % (mesh, key))
                continue
            a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
            a.set_actor_label(P + key)
            a.set_folder_path(FOLDER)
            root = so.k2_gather_subobject_data_for_instance(a)[0]
            res = so.add_new_subobject(unreal.AddNewSubobjectParams(
                parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                blueprint_context=None))
            handle = res[0] if isinstance(res, tuple) else res
            comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
                so.k2_find_subobject_data_from_handle(handle))
            comp.set_static_mesh(sm)
            if mat is not None:
                comp.set_material(0, M[mat])
                if mat in NO_SHADOW:
                    shadow = False
            comp.set_editor_property("cast_shadow", bool(shadow))
            a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
            for m_ in comp.get_materials():
                if m_ is not None:
                    base = m_.get_base_material()
                    if base is not None and base.get_path_name() not in _flagged:
                        _flagged.add(base.get_path_name())
                        try:
                            mel.set_base_material_usage(
                                base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                        except Exception as ex:  # noqa: BLE001
                            log("ISM usage not flagged on %s: %s" % (base.get_name(), ex))
            comp.set_mobility(unreal.ComponentMobility.STATIC)
            comp.add_instances(list(ts), False, True)
            n += len(ts)
        log("flushed %d instances in %d actors" % (n, len(self.q)))
        bump("instances", n)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, txt, x, y, z, yaw, size):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", txt)
    except Exception:  # noqa: BLE001
        c.set_text(txt)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=255, g=240, b=210, a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as ex:  # noqa: BLE001
        log("text alignment not set for %s: %s" % (label, ex))
    try:
        if eal.does_asset_exist(TEXT_MAT):
            c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as ex:  # noqa: BLE001
        log("text material not set for %s: %s" % (label, ex))
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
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


def ride_mark(label, x, y, z):
    """The WurkRide actor for job 290 at the launch platform: found by label too."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Rides")
    try:
        a.set_editor_property("tags", list(a.tags) + [unreal.Name("WurkRide")])
        log("ride mark %s tagged WurkRide at (%.0f, %.0f, %.0f)" % (P + label, x, y, z))
    except Exception as ex:  # noqa: BLE001
        log("ride mark %s at (%.0f, %.0f, %.0f) (tag not set: %s; find it by label)"
            % (P + label, x, y, z, ex))
    bump("ride marks")


class Frame:
    """Local frame at (ox, oy) turned by yaw: lx forward (the zipline), ly left, z up from oz."""

    def __init__(self, b, ox, oy, yaw, z0=0.0):
        self.b, self.ox, self.oy, self.yaw, self.z0 = b, ox, oy, yaw, z0
        a = math.radians(yaw)
        self.c, self.s = math.cos(a), math.sin(a)

    def world(self, lx, ly):
        return (self.ox + self.c * lx - self.s * ly,
                self.oy + self.s * lx + self.c * ly)

    def at3(self, lx, ly, lz):
        x, y = self.world(lx, ly)
        return (x, y, self.z0 + lz)

    def box(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        (x0, y0), (x1, y1) = self.world(lx0, ly0), self.world(lx1, ly1)
        self.b.box(key, mat, x0, x1, y0, y1, self.z0 + z0, self.z0 + z1, self.yaw)

    def boxc(self, key, mat, lx, ly, zc, sx, sy, sz, pitch=0.0, roll=0.0, dyaw=0.0):
        x, y = self.world(lx, ly)
        self.b.obox(key, mat, x, y, self.z0 + zc, sx, sy, sz,
                    yaw=self.yaw + dyaw, pitch=pitch, roll=roll)

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cyl(key, mat, x, y, self.z0 + z0, self.z0 + z1, r)

    def ell(self, key, mat, lx, ly, zc, rx, ry, rz):
        x, y = self.world(lx, ly)
        self.b.ell(key, mat, x, y, self.z0 + zc, rx, ry, rz)

    def beam(self, key, mat, p, q, w, h=None):
        w0 = self.world(p[0], p[1])
        w1 = self.world(q[0], q[1])
        self.b.beam(key, mat, (w0[0], w0[1], self.z0 + p[2]), (w1[0], w1[1], self.z0 + q[2]), w, h)

    def mesh(self, key, path, mat, lx, ly, z, s=1.0, sy=None, sz=None, dyaw=0.0):
        x, y = self.world(lx, ly)
        self.b.mesh(key, path, mat, x, y, self.z0 + z, self.yaw + dyaw, s, sy, sz)

    def text(self, label, txt, lx, ly, z, size, dyaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, txt, x, y, self.z0 + z, self.yaw + dyaw, size)

    def light(self, label, lx, ly, z, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.z0 + z, intensity, radius, rgb)

    def sub(self, lx, ly, dyaw=0.0, dz=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + dyaw, self.z0 + dz)

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.world(lx, ly) for lx in (lx0, lx1) for ly in (ly0, ly1)]
        return (min(p[0] for p in pts), max(p[0] for p in pts),
                min(p[1] for p in pts), max(p[1] for p in pts))


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def rect_bounds(cx, cy, hx, hy, yaw):
    r = math.radians(yaw)
    ax = abs(math.cos(r)) * hx + abs(math.sin(r)) * hy
    ay = abs(math.sin(r)) * hx + abs(math.cos(r)) * hy
    return cx - ax, cx + ax, cy - ay, cy + ay


# ------------------------------------------------------------------ siting
def trace_label(x, y, z_top=60000.0):
    """Actor label of the first non-HLOD hit below (x, y), or '' — used to reject water."""
    ignore = []
    for _ in range(6):
        r = unreal.SystemLibrary.line_trace_single(
            WORLD, unreal.Vector(x, y, z_top), unreal.Vector(x, y, -20000.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
            unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return ""
        t = h.to_tuple()
        if not t[0]:
            return ""
        a = t[9] if len(t) > 9 else None
        if a is None:
            return ""
        if a.get_class().get_name().startswith("WorldPartitionHLOD") or "HLOD" in a.get_actor_label():
            ignore.append(a)
            continue
        return a.get_actor_label() or ""
    return ""


def sample_ok(cx, cy, yaw, half_x, half_y, nx, ny, max_range, check_labels):
    """(mn, mx) over an nx x ny grid across the rotated rect, or None (logged by caller counts).
    Water surfaces under any sample point reject the spot when check_labels is on."""
    zs = []
    for i in range(nx):
        for j in range(ny):
            lx = -half_x + 2.0 * half_x * i / max(1, nx - 1)
            ly = -half_y + 2.0 * half_y * j / max(1, ny - 1)
            x, y = rel(cx, cy, yaw, lx, ly)
            if RWK.rw_keepout(x, y):
                return None
            z = CLEAR.ground(x, y)
            if z is None:
                return None
            if check_labels:
                lab = trace_label(x, y).lower()
                if "water" in lab or "pool" in lab or "lagoon" in lab:
                    return None
            zs.append(z)
    if max(zs) - min(zs) > max_range:
        return None
    return (min(zs), max(zs))


def gen_candidates(blocks):
    """Candidate centres inside each resort block, centre-out, whole footprint inside EDGE_KEEP."""
    centre = DP.DISTRICTS["resort"]["centre"]
    order = sorted(blocks, key=lambda b: math.hypot(
        (OP.block(b)[0] + OP.block(b)[1]) / 2.0 - centre[0],
        (OP.block(b)[2] + OP.block(b)[3]) / 2.0 - centre[1]))
    cands = []
    for rank, block in enumerate(order):
        x0, x1, y0, y1 = OP.block(block)
        bcx, bcy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        yaw0 = float((rank * 90) % 360)
        yaws = [yaw0, (yaw0 + 90.0) % 360.0, (yaw0 + 180.0) % 360.0, (yaw0 + 270.0) % 360.0]
        for yi, yaw in enumerate(yaws):
            if yaw in (90.0, 270.0):
                hx, hy = FY + RIM, FX + RIM
            else:
                hx, hy = FX + RIM, FY + RIM
            lo_x, hi_x = x0 + OP.EDGE_KEEP + hx, x1 - OP.EDGE_KEEP - hx
            lo_y, hi_y = y0 + OP.EDGE_KEEP + hy, y1 - OP.EDGE_KEEP - hy
            if hi_x < lo_x or hi_y < lo_y:
                continue
            pts = []
            cx = lo_x
            while cx <= hi_x + 1.0:
                cy = lo_y
                while cy <= hi_y + 1.0:
                    pts.append((min(cx, hi_x), min(cy, hi_y)))
                    cy += 850.0
                cx += 850.0
            pts.append((bcx, bcy))
            for (cx, cy) in pts:
                if RWK.rw_keepout(cx, cy):
                    continue
                d = math.hypot(cx - bcx, cy - bcy)
                cands.append((rank, d, yi, cx, cy, yaw, block))
    cands.sort(key=lambda c: (c[0], c[1], c[2]))
    return cands


# ------------------------------------------------------------------ small builders
def build_stair(f, ox, oy, dyaw, run, top_z, width, steps):
    """A walkable stair flight in a sub-frame: bottom at the sub-frame origin (plinth walk
    level), rising along local +x by `run` to top_z. Treads, stringers, support posts to the
    plinth, handrails both sides with posts. Returns the sub-frame."""
    sf = f.sub(ox, oy, dyaw)
    rise = top_z - DECK_WALK
    tread = run / steps
    for i in range(steps):
        zt = DECK_WALK + rise * (i + 1) / steps
        sf.box("stair_tread", "stone_light", i * tread, (i + 1) * tread + 2.0,
               -width / 2.0, width / 2.0, zt - 11.0, zt)
    for syn in (-1.0, 1.0):
        sf.beam("stair_stringer", "steel", (0.0, syn * (width / 2.0 - 10.0), DECK_WALK - 6.0),
                (run, syn * (width / 2.0 - 10.0), top_z - 30.0), 12.0, 28.0)
        sf.beam("stair_rail", "steel", (0.0, syn * (width / 2.0 + 8.0), DECK_WALK + 95.0),
                (run, syn * (width / 2.0 + 8.0), top_z + 95.0), 6.0, 6.0)
    for frac in (0.12, 0.38, 0.62, 0.88):
        lx = run * frac
        zt = DECK_WALK + rise * frac
        if zt > DECK_WALK + 60.0:
            for syn in (-1.0, 1.0):
                sf.cyl("stair_rail_post", "steel", lx, syn * (width / 2.0 + 8.0), zt - 4.0, zt + 95.0, 3.0)
        if zt > DECK_WALK + 130.0:
            for syn in (-1.0, 1.0):
                sf.cyl("stair_post", "steel", lx, syn * (width / 2.0 - 12.0), -40.0, zt - 24.0, 7.0)
    bump("stair flights")
    return sf


def build_festoon(f, tag, corners, z, pole_h=340.0, step=170.0):
    """Festoon poles at the loop corners and bulb strings sagging between them (deck local z)."""
    for (lx, ly) in corners:
        f.cyl(tag + "_fest_pole", "blackmetal", lx, ly, z, z + pole_h, 6.0)
        f.cyl(tag + "_fest_base", "black", lx, ly, z, z + 3.0, 14.0)
    pts = []
    loop = corners + corners[:1]
    for k in range(len(corners)):
        ax, ay = f.world(*loop[k])
        bx, by = f.world(*loop[k + 1])
        seg = math.hypot(bx - ax, by - ay)
        npt = max(2, int(seg / step))
        for i in range(npt):
            t = i / npt
            sag = 55.0 * 4.0 * t * (1.0 - t)
            pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, f.z0 + z + pole_h - sag))
    if pts:
        p0 = pts[0]
        for p1 in pts[1:] + pts[:1]:
            f.b.beam(tag + "_wire", "wire", p0, p1, 2.0, 2.0)
            p0 = p1
    for (x, y, zc) in pts:
        f.b.ell(tag + "_bulb", "bulb", x, y, zc - 10.0, 6.0, 6.0, 8.0)


def build_planter(f, tag, lx, ly, z, h=None, shrub_only=False):
    """Round lathe-turned planter with soil, then a shrub or a palm scaled to h."""
    f.mesh(tag + "_planter", ROUND, "planter", lx, ly, z, s=0.9)
    f.cyl(tag + "_soil", "soil", lx, ly, z + 40.0, z + 47.0, 46.0)
    if shrub_only:
        x, y = f.world(lx, ly)
        f.b.mesh(tag + "_shrub", SHRUB, "leaf", x, y, f.z0 + z + 46.0, f.yaw, 1.1)
    else:
        s = (h or 750.0) / PALM_H[0]
        f.mesh(tag + "_palm", PALM, None, lx, ly, z + 46.0, s=s)
    bump("planters")


def build_uplight(f, tag, lx, ly, z):
    f.cyl(tag + "_uplight_body", "black", lx, ly, z, z + 2.0, 8.0)
    f.cyl(tag + "_uplight_lens", "lens", lx, ly, z + 2.0, z + 3.5, 5.5)


def rail_run(f, tag, lx0, lx1, ly0, ly1, z):
    """One glass rail run along a deck edge with a steel top rail and posts to the deck."""
    h = 110.0
    f.box(tag + "_rail_glass", "glass", lx0, lx1, ly0, ly1, z, z + h)
    # top rail rides 4 cm proud past the glass on both faces
    f.box(tag + "_rail_top", "steel", lx0 - 4.0, lx1 + 4.0, ly0 - 4.0, ly1 + 4.0, z + h, z + h + 8.0)
    ln = math.hypot(lx1 - lx0, ly1 - ly0)
    n = max(1, int(ln / 450.0))
    for i in range(n + 1):
        t = i / n
        cx = lx0 + (lx1 - lx0) * t
        cy = ly0 + (ly1 - ly0) * t
        f.box(tag + "_rail_post", "steel", cx - 4.0, cx + 4.0, cy - 4.0, cy + 4.0, z, z + h)


def build_bar(f, tag, cx, back, deck_z):
    """Bar counter along ly at lx cx with the barkeep side toward back (+lx), stools on the
    guest side (-lx from the counter). z values are absolute local heights from the plinth."""
    f.box(tag + "_counter", "stone_white", cx - 55.0, cx + 55.0, -330.0, 330.0, deck_z, deck_z + 105.0)
    f.box(tag + "_counter_top", "pool_floor", cx - 70.0, cx + 70.0, -345.0, 345.0,
          deck_z + 105.0, deck_z + 112.0)
    f.box(tag + "_counter_glow", "bulb", cx - 59.0, cx - 55.0, -320.0, 320.0,
          deck_z + 14.0, deck_z + 30.0)
    f.box(tag + "_backwall", "black", back - 20.0, back + 20.0, -330.0, 330.0, deck_z, deck_z + 260.0)
    f.box(tag + "_backshelf", "steel", back - 52.0, back - 4.0, -330.0, 330.0,
          deck_z + 124.0, deck_z + 130.0)
    f.box(tag + "_backshelf2", "steel", back - 52.0, back - 4.0, -330.0, 330.0,
          deck_z + 194.0, deck_z + 200.0)
    for i in range(9):
        f.cyl(tag + "_bottle", "bulb", back - 36.0, -280.0 + i * 70.0,
              deck_z + 130.0, deck_z + 154.0, 5.0)
    for i in range(7):
        f.cyl(tag + "_bottle2", "warm", back - 36.0, -210.0 + i * 70.0,
              deck_z + 200.0, deck_z + 226.0, 5.5)
    for i in range(5):
        ly = -240.0 + i * 120.0
        f.cyl(tag + "_stool_seat", "navy", cx - 170.0, ly, deck_z + 62.0, deck_z + 70.0, 24.0)
        f.cyl(tag + "_stool_leg", "steel", cx - 170.0, ly, deck_z, deck_z + 62.0, 4.0)
        f.cyl(tag + "_stool_base", "blackmetal", cx - 170.0, ly, deck_z, deck_z + 3.0, 16.0)


def build_lounger(f, tag, lx, ly, z):
    """A lounger: low base and cushion with a raised backrest at the east (+lx) end,
    facing -lx (the lagoon)."""
    f.box(tag + "_frame", "steel", lx - 95.0, lx + 95.0, ly - 32.0, ly + 32.0, z, z + 22.0)
    f.box(tag + "_cushion", "cream", lx - 95.0, lx + 60.0, ly - 30.0, ly + 30.0, z + 22.0, z + 34.0)
    f.beam(tag + "_back", "cream", (lx + 60.0, ly, z + 26.0), (lx + 118.0, ly, z + 78.0),
           60.0, 12.0)
    f.cyl(tag + "_leg", "steel", lx - 80.0, ly - 24.0, z - 14.0, z, 3.5)
    f.cyl(tag + "_leg", "steel", lx - 80.0, ly + 24.0, z - 14.0, z, 3.5)
    bump("loungers")


# ------------------------------------------------------------------ the facility
def build_facility(b, cx, cy, yaw, mn, mx, base, block):
    f = Frame(b, cx, cy, yaw, z0=base)

    # plinth and deck
    f.box("plinth", "stone", -FX, FX, -FY, FY, mn - 100.0 - base, 0.0)
    f.box("plinth_cap", "concrete", -FX - 10.0, FX + 10.0, -FY - 10.0, FY + 10.0, -8.0, 0.5)
    f.box("deck", "pavers", -FX, FX, -FY, FY, 0.0, DECK_WALK)
    # deck border band, inside the plinth edge (butted corners, no coplanar overlaps)
    bx, by, bw = FX - 150.0, FY - 150.0, 36.0
    f.box("deck_band", "pavers_inlay", -bx, bx, by - bw, by, DECK_WALK, DECK_WALK + 0.7)
    f.box("deck_band", "pavers_inlay", -bx, bx, -by, -by + bw, DECK_WALK, DECK_WALK + 0.7)
    f.box("deck_band", "pavers_inlay", -bx, -bx + bw, -by + bw, by - bw, DECK_WALK, DECK_WALK + 0.7)
    f.box("deck_band", "pavers_inlay", bx - bw, bx, -by + bw, by - bw, DECK_WALK, DECK_WALK + 0.7)

    # ---- lagoon basin: floor, open water, walls, coping, sand berms, entry steps
    f.box("lagoon_floor", "concrete", -1550.0, 1550.0, -850.0, 850.0, -40.0, 18.0)
    f.box("lagoon_floor_in", "pool_floor", -1450.0, 1450.0, -750.0, 750.0, 18.0, 18.6)
    f.box("lagoon_water", "water", -1450.0, 1450.0, -750.0, 750.0, 13.0, 34.0)
    f.box("lagoon_wall_n", "stone", -1550.0, 1550.0, 810.0, 850.0, -40.0, 55.0)
    f.box("lagoon_wall_e", "stone", 1510.0, 1550.0, -810.0, 810.0, -40.0, 55.0)
    f.box("lagoon_wall_w", "stone", -1550.0, -1510.0, -810.0, 810.0, -40.0, 55.0)
    f.box("lagoon_wall_s1", "stone", -1550.0, -200.0, -850.0, -810.0, -40.0, 55.0)
    f.box("lagoon_wall_s2", "stone", 200.0, 1550.0, -850.0, -810.0, -40.0, 55.0)
    # coping: long sides full length, ends butt between them; south side stops at the entry gap
    f.box("lagoon_cope_n", "stone_white", -1600.0, 1600.0, 800.0, 860.0, 55.0, 63.0)
    f.box("lagoon_cope_s1", "stone_white", -1600.0, -240.0, -860.0, -800.0, 55.0, 63.0)
    f.box("lagoon_cope_s2", "stone_white", 240.0, 1600.0, -860.0, -800.0, 55.0, 63.0)
    f.box("lagoon_cope_e", "stone_white", 1500.0, 1600.0, -800.0, 800.0, 55.0, 63.0)
    f.box("lagoon_cope_w", "stone_white", -1600.0, -1500.0, -800.0, 800.0, 55.0, 63.0)
    for jx in range(-1200, 1600, 400):   # coping joint seams on the long sides
        if -280 <= jx <= 280:
            continue
        f.box("lagoon_joint", "concrete", jx - 2.0, jx + 2.0, 800.0, 860.0, 63.0, 63.8)
        f.box("lagoon_joint", "concrete", jx - 2.0, jx + 2.0, -860.0, -800.0, 63.0, 63.8)
    # stepped sand berms sloping into the water at both ends, foam strip at the waterline
    for sgn in (-1.0, 1.0):
        x0 = sgn * 1450.0
        x1 = sgn * 1320.0
        f.box("sand_berm", "sand", min(x0, x1), max(x0, x1), -750.0, 750.0, 18.0, 46.0)
        x0, x1 = sgn * 1320.0, sgn * 1210.0
        f.box("sand_berm", "sand", min(x0, x1), max(x0, x1), -750.0, 750.0, 18.0, 38.0)
        x0, x1 = sgn * 1210.0, sgn * 1120.0
        f.box("sand_ledge", "sand", min(x0, x1), max(x0, x1), -750.0, 750.0, 18.0, 28.0)
        x0, x1 = sgn * 1130.0, sgn * 1070.0
        f.box("sand_foam", "stone_white", min(x0, x1), max(x0, x1), -750.0, 750.0, 30.0, 35.0)
    # entry steps through the south gap: up the outside face, over the wall line, down into
    # the water (the basin floor slab is solid, so the treads stand proud of it)
    f.box("entry_step", "stone_light", -240.0, 240.0, -985.0, -862.0, DECK_WALK - 20.0, 30.0)
    f.box("entry_step", "stone_light", -200.0, 200.0, -862.0, -760.0, 18.0, 55.0)
    f.box("entry_step", "stone_light", -240.0, 240.0, -760.0, -640.0, 18.0, 38.0)
    for sxn in (-1.0, 1.0):
        f.beam("entry_rail", "steel", (sxn * 232.0, -985.0, 125.0),
               (sxn * 232.0, -805.0, 150.0), 6.0, 6.0)
        f.beam("entry_rail", "steel", (sxn * 232.0, -760.0, 150.0),
               (sxn * 232.0, -640.0, 133.0), 6.0, 6.0)
        f.cyl("entry_rail_post", "steel", sxn * 232.0, -975.0, 30.0, 125.0, 3.0)
        f.cyl("entry_rail_post", "steel", sxn * 232.0, -815.0, 55.0, 150.0, 3.0)
        f.cyl("entry_rail_post", "steel", sxn * 232.0, -650.0, 38.0, 133.0, 3.0)
    bump("lagoon basins")

    # sand aprons on the plinth shores (outside the basin, beside each tower)
    for sgn in (-1.0, 1.0):
        for ysgn in (-1.0, 1.0):
            f.box("sand_apron", "sand", sgn * 1600.0, sgn * 2600.0,
                  min(ysgn * 650.0, ysgn * 1150.0), max(ysgn * 650.0, ysgn * 1150.0),
                  DECK_WALK, DECK_WALK + 5.0)

    # ---- launch tower (west shore)
    for lx in (-2400.0, -1800.0):
        for ly in (-550.0, 550.0):
            f.box("launch_pad", "concrete", lx - 70.0, lx + 70.0, ly - 70.0, ly + 70.0,
                  DECK_WALK - 60.0, DECK_WALK + 14.0)
            f.box("launch_leg", "steel", lx - 15.0, lx + 15.0, ly - 15.0, ly + 15.0,
                  DECK_WALK + 14.0, 720.0)
            f.box("launch_baseplate", "blackmetal", lx - 28.0, lx + 28.0, ly - 28.0, ly + 28.0,
                  DECK_WALK + 14.0, DECK_WALK + 18.0)
            bump("tower legs")
    for syn in (-1.0, 1.0):
        f.beam("launch_brace", "blackmetal", (-2400.0, syn * 550.0, 120.0),
               (-1800.0, syn * 550.0, 700.0), 14.0, 14.0)
        f.beam("launch_brace", "blackmetal", (-1800.0, syn * 550.0, 120.0),
               (-2400.0, syn * 550.0, 700.0), 14.0, 14.0)
        f.beam("launch_tie", "blackmetal", (-2400.0, syn * 550.0, 400.0),
               (-1800.0, syn * 550.0, 400.0), 12.0, 12.0)
    for lx2 in (-2400.0, -1800.0):   # braces on the tower's west and east faces too
        f.beam("launch_face_brace", "blackmetal", (lx2, -550.0, 120.0), (lx2, 550.0, 700.0), 14.0, 14.0)
        f.beam("launch_face_brace", "blackmetal", (lx2, 550.0, 120.0), (lx2, -550.0, 700.0), 14.0, 14.0)
        f.beam("launch_face_tie", "blackmetal", (lx2, -550.0, 400.0), (lx2, 550.0, 400.0), 12.0, 12.0)
    for jy in (-500.0, -250.0, 0.0, 250.0, 500.0):   # deck joists under the launch deck
        f.box("launch_joist", "blackmetal", -2550.0, -1650.0, jy - 8.0, jy + 8.0, 692.0, 720.0)
    f.box("launch_deck", "stone", -2550.0, -1650.0, -650.0, 650.0, 720.0, 780.0)
    f.box("launch_deck_top", "pavers", -2550.0, -1650.0, -650.0, 650.0, 780.0, LAUNCH_TOP)
    for jx in (-2250.0, -1950.0):   # paver seam strips on the deck top
        f.box("launch_deck_seam", "concrete", jx - 3.0, jx + 3.0, -650.0, 650.0,
              LAUNCH_TOP, LAUNCH_TOP + 0.7)
    f.box("launch_deck_edge", "steel", -2570.0, -1630.0, -670.0, 670.0, 700.0, 720.0)
    # launch platform cantilevered over the shore toward the water
    f.box("launch_platform", "stone", -1650.0, -1380.0, -260.0, 260.0, 720.0, 780.0)
    f.box("launch_platform_top", "pavers", -1650.0, -1380.0, -260.0, 260.0, 780.0, LAUNCH_TOP)
    f.box("launch_edge_strip", "teal", -1408.0, -1384.0, -260.0, 260.0,
          LAUNCH_TOP, LAUNCH_TOP + 1.5)
    for syn in (-1.0, 1.0):
        f.beam("launch_strut", "steel", (-1800.0, syn * 550.0, 160.0),
               (-1430.0, syn * 210.0, 715.0), 14.0, 14.0)
    # head frame holding the cable anchor
    f.box("head_post", "blackmetal", -1485.0, -1455.0, -92.0, -58.0, LAUNCH_TOP, 1120.0)
    f.box("head_post", "blackmetal", -1485.0, -1455.0, 58.0, 92.0, LAUNCH_TOP, 1120.0)
    f.box("head_top", "blackmetal", -1510.0, -1405.0, -112.0, 112.0, 1090.0, 1120.0)
    f.box("head_anchor", "brass", -1505.0, -1445.0, -34.0, 34.0, 1080.0, 1115.0)
    f.box("head_winch", "blackmetal", -1620.0, -1520.0, -120.0, 120.0, LAUNCH_TOP, LAUNCH_TOP + 90.0)
    f.cyl("head_drum", "steel", -1570.0, 0.0, LAUNCH_TOP + 88.0, LAUNCH_TOP + 120.0, 30.0)
    # stairs up the west face, connector landing into the deck's NW corner (the flight's
    # last tread ends at ly 462, where the connector slab butts it edge to edge)
    build_stair(f, -2720.0, -1250.0, 90.0, 1710.0, LAUNCH_TOP, 200.0, 52)
    f.box("launch_landing", "stone", -2820.0, -2550.0, 462.0, 660.0, 720.0, 780.0)
    f.box("launch_landing_top", "pavers", -2820.0, -2550.0, 462.0, 660.0, 780.0, LAUNCH_TOP)
    for lx in (-2800.0, -2580.0):
        for ly in (480.0, 640.0):
            f.box("landing_post", "steel", lx - 10.0, lx + 10.0, ly - 10.0, ly + 10.0,
                  DECK_WALK, 720.0)
    # glass rails (west side leaves the stair gap y 440..660; east side opens to the platform)
    rail_run(f, "launch", -2550.0, -1650.0, 646.0, 650.0, LAUNCH_TOP)
    rail_run(f, "launch", -2550.0, -1650.0, -650.0, -646.0, LAUNCH_TOP)
    rail_run(f, "launch", -1654.0, -1650.0, -650.0, -260.0, LAUNCH_TOP)
    rail_run(f, "launch", -1654.0, -1650.0, 260.0, 650.0, LAUNCH_TOP)
    rail_run(f, "launch", -2554.0, -2550.0, -650.0, 440.0, LAUNCH_TOP)
    # queue rails guiding guests from the stair landing to the launch gate
    for syn in (-1.0, 1.0):
        f.box("queue_rail", "steel", -2420.0, -1720.0, syn * 300.0 - 4.0, syn * 300.0 + 4.0,
              LAUNCH_TOP + 92.0, LAUNCH_TOP + 100.0)
        for qx in (-2380.0, -2080.0, -1780.0):
            f.box("queue_post", "steel", qx - 4.0, qx + 4.0, syn * 300.0 - 4.0, syn * 300.0 + 4.0,
                  LAUNCH_TOP, LAUNCH_TOP + 92.0)
    f.beam("queue_chain", "blackmetal", (-1720.0, -300.0, LAUNCH_TOP + 100.0),
           (-1702.0, 0.0, LAUNCH_TOP + 86.0), 4.0, 4.0)
    f.beam("queue_chain", "blackmetal", (-1702.0, 0.0, LAUNCH_TOP + 86.0),
           (-1720.0, 300.0, LAUNCH_TOP + 100.0), 4.0, 4.0)
    # lounge bench along the north-east edge (clear of the stair entry and the queue lane),
    # harness rack on the south edge
    f.box("launch_sofa", "black", -2200.0, -1800.0, 475.0, 545.0, LAUNCH_TOP, LAUNCH_TOP + 45.0)
    f.box("launch_sofa_back", "black", -2200.0, -1800.0, 545.0, 575.0,
          LAUNCH_TOP + 45.0, LAUNCH_TOP + 110.0)
    f.box("launch_sofa_seat", "cream", -2190.0, -1810.0, 480.0, 545.0,
          LAUNCH_TOP + 45.0, LAUNCH_TOP + 58.0)
    f.cyl("launch_table_leg", "steel", -1900.0, 415.0, LAUNCH_TOP, LAUNCH_TOP + 52.0, 4.0)
    f.cyl("launch_table_top", "stone_white", -1900.0, 415.0,
          LAUNCH_TOP + 52.0, LAUNCH_TOP + 58.0, 42.0)
    f.box("harness_post", "steel", -2120.0, -2090.0, -580.0, -552.0, LAUNCH_TOP, LAUNCH_TOP + 220.0)
    f.box("harness_post", "steel", -1920.0, -1890.0, -580.0, -552.0, LAUNCH_TOP, LAUNCH_TOP + 220.0)
    f.box("harness_bar", "steel", -2120.0, -1890.0, -572.0, -560.0,
          LAUNCH_TOP + 205.0, LAUNCH_TOP + 213.0)
    for i in range(3):
        hx = -2050.0 + i * 80.0
        f.box("harness_strap", "navy", hx - 5.0, hx + 5.0, -572.0, -560.0,
              LAUNCH_TOP + 120.0, LAUNCH_TOP + 205.0)
        f.ell("helmet", "coral" if i % 2 else "cream", hx, -566.0, LAUNCH_TOP + 205.0,
              17.0, 17.0, 13.0)
    # lit sign on posts behind the platform, facing guests on the deck (-lx)
    f.box("sign_post", "blackmetal", -1615.0, -1595.0, -260.0, -232.0, LAUNCH_TOP, 1240.0)
    f.box("sign_post", "blackmetal", -1615.0, -1595.0, 232.0, 260.0, LAUNCH_TOP, 1240.0)
    f.box("sign_board", "sign", -1622.0, -1598.0, -310.0, 310.0, 1130.0, 1240.0)
    f.text("sign_launch", "LAGOON ZIPLINE", -1636.0, 0.0, 1185.0, 58.0, dyaw=180.0)
    for (lx, ly) in ((-2480.0, -580.0), (-2480.0, 580.0)):
        build_planter(f, "launch", lx, ly, LAUNCH_TOP, shrub_only=True)
        build_uplight(f, "launch", lx + 110.0, ly, LAUNCH_TOP)
    build_festoon(f, "launch", [(-2400.0, -500.0), (-1720.0, -500.0),
                                (-1720.0, 500.0), (-2400.0, 500.0)], LAUNCH_TOP)
    f.light("launch_light", -2000.0, 0.0, LAUNCH_TOP + 250.0, 600.0, 1500.0)

    # ---- landing deck and bar (east shore)
    for lx in (1800.0, 2400.0):
        for ly in (-550.0, 550.0):
            f.box("land_pad", "concrete", lx - 70.0, lx + 70.0, ly - 70.0, ly + 70.0,
                  DECK_WALK - 60.0, DECK_WALK + 14.0)
            f.box("land_leg", "steel", lx - 15.0, lx + 15.0, ly - 15.0, ly + 15.0,
                  DECK_WALK + 14.0, 200.0)
            f.box("land_baseplate", "blackmetal", lx - 28.0, lx + 28.0, ly - 28.0, ly + 28.0,
                  DECK_WALK + 14.0, DECK_WALK + 18.0)
            bump("landing legs")
    f.box("land_deck", "stone", 1650.0, 2550.0, -650.0, 650.0, 200.0, 260.0)
    f.box("land_deck_top", "pavers", 1650.0, 2550.0, -650.0, 650.0, 260.0, LAND_TOP)
    for jx in (1950.0, 2250.0):   # paver seam strips on the deck top
        f.box("land_deck_seam", "concrete", jx - 3.0, jx + 3.0, -650.0, 650.0,
              LAND_TOP, LAND_TOP + 0.7)
    f.box("land_platform", "stone", 1380.0, 1650.0, -260.0, 260.0, 200.0, 260.0)
    f.box("land_platform_top", "pavers", 1380.0, 1650.0, -260.0, 260.0, 260.0, LAND_TOP)
    for syn in (-1.0, 1.0):
        f.beam("land_strut", "steel", (1800.0, syn * 550.0, 90.0),
               (1430.0, syn * 210.0, 195.0), 14.0, 14.0)
    # catch frame and brake housing
    f.box("catch_post", "blackmetal", 1440.0, 1470.0, -92.0, -58.0, LAND_TOP, 560.0)
    f.box("catch_post", "blackmetal", 1440.0, 1470.0, 58.0, 92.0, LAND_TOP, 560.0)
    f.box("catch_top", "blackmetal", 1405.0, 1510.0, -112.0, 112.0, 530.0, 560.0)
    f.box("catch_anchor", "brass", 1445.0, 1505.0, -34.0, 34.0, 520.0, 555.0)
    f.box("brake_post", "blackmetal", 1560.0, 1590.0, -40.0, -16.0, LAND_TOP, 470.0)
    f.box("brake_post", "blackmetal", 1560.0, 1590.0, 16.0, 40.0, LAND_TOP, 470.0)
    f.box("brake_box", "navy", 1500.0, 1620.0, -42.0, 42.0, 430.0, 490.0)
    f.cyl("brake_coil", "steel", 1560.0, 0.0, 486.0, 506.0, 18.0)
    f.box("landing_mat", "navy", 1400.0, 1640.0, -180.0, 180.0, LAND_TOP, LAND_TOP + 8.0)
    # drinks side table on the landing deck, just clear of the bar stools and the north planter
    f.cyl("side_table_leg", "steel", 1980.0, 470.0, LAND_TOP, LAND_TOP + 55.0, 4.0)
    f.cyl("side_table_top", "stone_white", 1980.0, 470.0, LAND_TOP + 55.0, LAND_TOP + 61.0, 38.0)
    f.cyl("side_bottle", "warm", 1965.0, 460.0, LAND_TOP + 61.0, LAND_TOP + 84.0, 4.5)
    f.cyl("side_glass", "pool_floor", 1998.0, 482.0, LAND_TOP + 61.0, LAND_TOP + 69.0, 3.5)
    # life ring on the catch post: an octagon of alternating coral and white blocks
    for k in range(8):
        a = math.radians(k * 45.0 + 22.5)
        f.boxc("life_ring", "coral" if k % 2 else "stone_white",
               1473.0, -75.0 + 26.0 * math.cos(a), 430.0 + 26.0 * math.sin(a),
               13.0, 7.0, 13.0, dyaw=k * 45.0)
    # stairs down the south side to the plinth (the flight's last tread ends at lx 1680,
    # where the connector slab butts it edge to edge)
    build_stair(f, 2350.0, -880.0, 180.0, 668.0, LAND_TOP, 200.0, 18)
    f.box("land_connector", "stone", 1682.0, 1850.0, -980.0, -650.0, 200.0, 260.0)
    f.box("land_connector_top", "pavers", 1682.0, 1850.0, -980.0, -650.0, 260.0, LAND_TOP)
    for lx in (1700.0, 1820.0):
        f.box("connector_post", "steel", lx - 10.0, lx + 10.0, -960.0, -940.0, DECK_WALK, 200.0)
    # glass rails (south side leaves the stair connector gap x 1650..1850; west opens to platform)
    rail_run(f, "land", 1650.0, 2550.0, 646.0, 650.0, LAND_TOP)
    rail_run(f, "land", 1850.0, 2550.0, -650.0, -646.0, LAND_TOP)
    rail_run(f, "land", 2546.0, 2550.0, -650.0, 650.0, LAND_TOP)
    rail_run(f, "land", 1646.0, 1650.0, -650.0, -260.0, LAND_TOP)
    rail_run(f, "land", 1646.0, 1650.0, 260.0, 650.0, LAND_TOP)
    # the landing deck bar at the east end, guests on its west side
    build_bar(f, "bar", 2295.0, 2500.0, LAND_TOP)
    f.box("bar_header", "blackmetal", 2478.0, 2522.0, -230.0, 230.0, LAND_TOP + 260.0, LAND_TOP + 290.0)
    f.box("bar_sign_back", "sign", 2472.0, 2479.0, -210.0, 210.0, LAND_TOP + 228.0, LAND_TOP + 284.0)
    f.text("sign_bar", "TOUCAN LANDING BAR", 2458.0, 0.0, LAND_TOP + 256.0, 34.0, dyaw=180.0)
    # pergola over the bar
    for lx in (2180.0, 2500.0):
        for ly in (-420.0, 420.0):
            f.box("perg_post", "black", lx - 12.0, lx + 12.0, ly - 12.0, ly + 12.0,
                  LAND_TOP, LAND_TOP + 330.0)
    for i in range(7):
        ly = -360.0 + i * 120.0
        f.box("perg_slat", "stone_white", 2160.0, 2520.0, ly - 28.0, ly + 28.0,
              LAND_TOP + 330.0, LAND_TOP + 338.0)
    for syn in (-1.0, 1.0):
        f.box("perg_beam", "black", 2180.0, 2520.0, syn * 420.0 - 10.0, syn * 420.0 + 10.0,
              LAND_TOP + 322.0, LAND_TOP + 330.0)
    # daybeds and umbrella on the south sand apron by the bar deck
    for dy in (-1.0, 1.0):
        build_lounger(f, "daybed", 2050.0, dy * 900.0, DECK_WALK + 5.0)
    f.cyl("umb_pole", "steel", 2220.0, -900.0, DECK_WALK + 5.0, DECK_WALK + 265.0, 5.0)
    f.ell("umb_canopy", "cream", 2220.0, -900.0, DECK_WALK + 272.0, 150.0, 150.0, 45.0)
    f.cyl("umb_finial", "steel", 2220.0, -900.0, DECK_WALK + 308.0, DECK_WALK + 330.0, 4.0)
    for (lx, ly) in ((1720.0, -580.0), (1720.0, 580.0), (2480.0, -580.0)):
        build_planter(f, "land", lx, ly, LAND_TOP, shrub_only=True)
        build_uplight(f, "land", lx, ly + (110.0 if ly < 0 else -110.0), LAND_TOP)
    build_festoon(f, "land", [(1720.0, -500.0), (2400.0, -500.0),
                              (2400.0, 500.0), (1720.0, 500.0)], LAND_TOP)
    f.light("land_light", 2300.0, 0.0, LAND_TOP + 260.0, 550.0, 1400.0)
    f.light("lagoon_light", 0.0, 0.0, 300.0, 400.0, 1800.0, rgb=(200, 225, 255))

    # ---- shore dressing on the plinth
    # lifeguard chair south shore, facing the lagoon (+ly)
    gf = f.sub(-900.0, -1220.0, 90.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            gf.box("guard_leg", "stone_white", sx * 95.0 - 6.0, sx * 95.0 + 6.0,
                   sy * 70.0 - 6.0, sy * 70.0 + 6.0, DECK_WALK, DECK_WALK + 255.0)
    gf.box("guard_floor", "stone_white", -105.0, 105.0, -80.0, 80.0,
           DECK_WALK + 255.0, DECK_WALK + 267.0)
    gf.box("guard_back", "stone_white", -105.0, -95.0, -75.0, 75.0,
           DECK_WALK + 267.0, DECK_WALK + 400.0)
    gf.box("guard_seat", "navy", -90.0, -30.0, -68.0, 68.0, DECK_WALK + 290.0, DECK_WALK + 306.0)
    gf.box("guard_roof", "cream", -120.0, 120.0, -95.0, 95.0, DECK_WALK + 410.0, DECK_WALK + 418.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            gf.box("guard_roof_post", "stone_white", sx * 100.0 - 5.0, sx * 100.0 + 5.0,
                   sy * 80.0 - 5.0, sy * 80.0 + 5.0, DECK_WALK + 267.0, DECK_WALK + 410.0)
    gf.box("guard_board", "coral", 101.0, 108.0, -40.0, 40.0, DECK_WALK + 120.0, DECK_WALK + 255.0)
    bump("lifeguard chairs")
    # path bollards along both walkways
    for ysgn in (-1.0, 1.0):
        for bx2 in (-2400.0, -1200.0, 0.0, 1200.0, 2400.0):
            f.cyl("bollard", "black", bx2, ysgn * 1350.0, DECK_WALK, DECK_WALK + 85.0, 7.0)
            f.cyl("bollard_lens", "lens", bx2, ysgn * 1350.0, DECK_WALK + 85.0, DECK_WALK + 90.0, 5.5)
            bump("bollards")
    # planters with palms on the plinth corners and shore midpoints
    for (lx, ly) in ((-2580.0, -1450.0), (-2580.0, 1450.0), (2580.0, -1450.0), (2580.0, 1450.0)):
        f.box("gplanter", "planter", lx - 90.0, lx + 90.0, ly - 90.0, ly + 90.0,
              DECK_WALK - 20.0, DECK_WALK + 62.0)
        f.box("gsoil", "soil", lx - 74.0, lx + 74.0, ly - 74.0, ly + 74.0,
              DECK_WALK + 46.0, DECK_WALK + 62.0)
        s = 720.0 / PALM_H[0]
        f.mesh("gpalm", PALM, None, lx, ly, DECK_WALK + 62.0, s=s)
        build_uplight(f, "shore", lx - (120.0 if lx > 0 else -120.0),
                      ly - (120.0 if ly > 0 else -120.0), DECK_WALK)
        bump("ground palms")
    for (lx, ly) in ((-1900.0, -1250.0), (1900.0, 1250.0)):
        build_planter(f, "shorepalm", lx, ly, DECK_WALK, h=680.0)

    # ---- cable, trolleys, ride centreline
    s3 = f.at3(*ANCHOR_L)
    e3 = f.at3(*ANCHOR_E)
    span = math.hypot(e3[0] - s3[0], e3[1] - s3[1])

    def cable_pt(t):
        return (s3[0] + (e3[0] - s3[0]) * t,
                s3[1] + (e3[1] - s3[1]) * t,
                s3[2] + (e3[2] - s3[2]) * t - SAG * 4.0 * t * (1.0 - t))

    nseg = max(8, int(span / 250.0))
    prev = cable_pt(0.0)
    for i in range(1, nseg + 1):
        cur = cable_pt(i / nseg)
        b.beam("cable_span", "steel", prev, cur, 4.0, 4.0)
        prev = cur
    bump("cable spans", nseg)
    for t in (0.008, 0.016):
        build_trolley(b, cable_pt(t), yaw)
    build_trolley(b, cable_pt(0.992), yaw)
    ride_pts = []
    for i in range(21):
        p = cable_pt(i / 20.0)
        ride_pts.append([round(p[0], 1), round(p[1], 1), round(p[2] - 110.0, 1)])
    RIDES.append({"job": "par_lagoon_zipline", "ride": P + "ride_1", "prefix": P, "n": 1,
                  "kind": "zipline", "type": "zipline", "name": "LAGOON ZIPLINE",
                  "width": 110.0, "width_cm": 110.0,
                  "top": ride_pts[0], "exit": ride_pts[-1], "points": ride_pts})
    mid = cable_pt(0.5)
    log("cable %.0f cm span, sag %.0f, mid cable %.0f over the plinth deck (%.0f over the water)"
        % (span, SAG, mid[2] - base, mid[2] - (base + 34.0)))
    log("facility on %s at (%.0f, %.0f) yaw %.0f, plinth base %.0f (ground %.0f..%.0f)"
        % (block, cx, cy, yaw, base, mn, mx))
    bump("facilities")


def build_trolley(b, pos, yaw):
    """A zipline trolley: two real pulley wheels (tyres + rims) in side plates, strap and seat."""
    x, y, z = pos
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for dx in (-10.0, 10.0):
        wx, wy = x + ca * dx, y + sa * dx
        b.mesh("trolley_tyre", TYRE, "tyre", wx, wy, z + 12.0, yaw, s=0.20, sy=0.05, sz=0.20)
        b.mesh("trolley_rim", RIMESH, "rim", wx, wy, z + 12.0, yaw, s=0.20, sy=0.05, sz=0.20)
    for syn in (-1.0, 1.0):
        b.obox("trolley_plate", "blackmetal", x - sa * syn * 4.0, y + ca * syn * 4.0,
               z + 12.0, 34.0, 3.0, 20.0, yaw=yaw)
    b.box("trolley_strap", "black", x - 3.0, x + 3.0, y - 3.0, y + 3.0, z - 60.0, z + 2.0, yaw)
    b.box("trolley_seat", "navy", x - 25.0, x + 25.0, y - 20.0, y + 20.0, z - 92.0, z - 62.0, yaw)
    bump("trolleys")


def write_rides():
    """Write the rider centreline for job 290's ride system (the rideable handover)."""
    if not RIDES:
        log("rides: none built, no json written")
        return
    os.makedirs(RIDES_DIR, exist_ok=True)
    for js in RIDES:
        path = os.path.join(RIDES_DIR, js["ride"] + ".json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(js, fh, indent=1)
        log("ride json: %s (%s, %d points, width %.0f)"
            % (path, js["kind"], len(js["points"]), js["width"]))


def destroy_own():
    n = 0
    for a in list(eas.get_all_level_actors()):
        try:
            label = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if label.startswith(P):
            eas.destroy_actor(a)
            n += 1
    log("destroyed %d actors with prefix %s" % (n, P))
    bump("destroyed", n)


# ------------------------------------------------------------------ run
def run():
    global CLEAR, WORLD
    load_materials()
    destroy_own()
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    CLEAR = CC.Clearance(own_prefix=P, log=log)
    blocks = DP.theme_blocks("resort")
    log("district 'resort': %d blocks: %s" % (len(blocks), ", ".join(sorted(blocks))))
    cands = gen_candidates(blocks)
    log("%d candidate spots inside the resort blocks" % len(cands))
    built = 0
    tried = 0
    for (_rank, _d, _yi, cx, cy, yaw, block) in cands:
        if built:
            break
        # quick 3x3 level check, then the full footprint grid with water checks
        quick = sample_ok(cx, cy, yaw, FX + RIM, FY + RIM, 3, 3, 300.0, False)
        if quick is None:
            continue
        gs = sample_ok(cx, cy, yaw, FX + RIM, FY + RIM, 9, 5, 200.0, True)
        if gs is None:
            continue
        mn, mx = gs
        base = mx + 20.0
        x0, x1, y0, y1 = rect_bounds(cx, cy, FX + RIM, FY + RIM, yaw)
        tried += 1
        if not CLEAR.is_clear(x0, x1, y0, y1, mn - 100.0, base + CLAIM_H,
                              what="lagoon zipline on %s" % block):
            continue
        CLEAR.claim(x0, x1, y0, y1, mn - 100.0, base + CLAIM_H)
        batch = Batch()
        before = len(RIDES)
        try:
            build_facility(batch, cx, cy, yaw, mn, mx, base, block)
        except Exception:  # noqa: BLE001
            log("FAILED building on %s:\n%s" % (block, traceback.format_exc()[-1800:]))
            del RIDES[before:]
            continue
        batch.flush()
        # ride mark at the launch platform seat (first centreline point, at the head frame)
        p0 = RIDES[-1]["points"][0] if RIDES else None
        if p0 is not None:
            ride_mark("ride_1", p0[0], p0[1], p0[2] + 30.0)
        built += 1
        log("built lagoon zipline on %s (candidates tried with clear ground: %d)" % (block, tried))
    if not built:
        log("WARNING: no clear level spot in the resort blocks: nothing built (see skips above)")
    try:
        write_rides()
    except Exception as ex:  # noqa: BLE001
        log("FAILED writing ride json: %s\n%s" % (ex, traceback.format_exc()[-1500:]))
    log("built %d lagoon zipline(s); counts: %s" % (built, COUNT))
    log("spots skipped by clearance: %d" % CLEAR.skipped)
    return built


def main():
    try:
        built = run()
    except Exception:
        L.append("PAR_LAGOON_ZIPLINE FAILED")
        L.append(traceback.format_exc())
        built = None
    try:
        with open(LOG, "w") as fh:
            fh.write("\n".join(L) + "\n")
    except Exception as ex:  # noqa: BLE001
        unreal.log_error("par_lagoon_zipline: could not write log: %s" % ex)
    unreal.log("plzpx built %s lagoon zipline(s)" % built)


main()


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
