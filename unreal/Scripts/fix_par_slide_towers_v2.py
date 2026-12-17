"""1091 par_slide_towers_v2 (label prefix pst3x_, folder City/Paradise/SlideTowers2).

Ryan's request, word for word: "Absurd water-slide towers on the apartment towers (requeued): tube slides
spiralling from a roof deck down into the podium pools, a launch cabin, a splash pool, lifeguard chairs".

SWARM.md job table row 1091, word for word: "Absurd water-slide towers on the apartment towers (requeued):
tube slides spiralling from a roof deck down into the podium pools, a launch cabin, a splash pool,
lifeguard chairs | pst3x_ | City/Paradise/SlideTowers2 | | open".

What it builds and where (found at run time, nothing guessed in advance): up to three absurd free-standing
slide towers (one per apartment district first) on clear, level, dry lots inside the apartment districts'
blocks (northwest, neighborhoods and uptown, via district_plan.theme_blocks). Each tower is a ~24 m steel
frame around a concrete core, with a switchback stair tower (three walkable flights and two landings on its
own foundation) up to a railed roof deck at apartment-roof height. On the deck sits the launch cabin: stone
and glass walls, a roof canopy on steel posts, a doorway where the stair flight arrives, and two enclosed
tube entries. From the cabin, two tube slides (teal and coral) spiral about two full turns around the tower
tube centreline radius growing as they fall, on ring-jointed segments with steel trestles, then straighten
out and exit about 70 cm over one shared splash pool at podium level east of the tower (stone basin, coping,
water sheet, entry steps). Dressing stands on its own traced ground or pad: a lifeguard chair facing the
splash pool, foam patches and buoy arcs at the exits, planters, lantern posts, a lit name board and warm
point lights (no shadows). A spot whose whole footprint (stair foundation + tower + spiral corridors + pool)
is not clear, not level, on water, or crossing its block line is skipped and logged, so nothing ever lands
on an existing apartment tower, podium pool, street or neighbour's lot. Ride handover (job 290, the way
par_lagoon_slides.py and par_waterpark_tower.py do it): per slide a centreline json in
unreal/Content/Rides/pst3x_ride_<n>.json (points in cm along the middle of the tube, tube width, top and
exit points) and an actor labelled pst3x_ride_<n> tagged WurkRide at the slide top.

Safety: the ONLY actors ever destroyed are pst3x_ from a previous run of this script. Nothing existing is
moved, hidden, re-materialled or deleted. Every material path reused is checked to exist under
unreal/Content/ on this branch before anything is destroyed (a missing key stops the run intact). New
materials: none; actors only in pst3x_ under City/Paradise/SlideTowers2, clear of Ryan's tower and the
office. No engine-cube look: ringed tube joints, railed switchback stairs, glass cabin walls, coping-ringed
pool basin and planters.

Run in the live editor (PC session only):  py "Scripts/par_slide_towers_v2.py"
Log: par_slide_towers_v2.txt next to this script. Never saves. Safe to re-run (destroys only pst3x_* first).
Units are centimetres, z is up.
Model: Muse Ember 1.1 (Meta)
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
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402 -- import-safe (no Unreal calls at import)
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402
import rw_keepout as RWK  # noqa: E402 -- import-safe; only defines the keep-out helper

P = "pst3x_"
FOLDER = "City/Paradise/SlideTowers2"
RIDES_DIR = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides"))
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first (each path checked under unreal/Content/ on this branch).
# A key with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "timber": ["/Game/Bay/MI_Bay_Boardwalk"],
    "timber_dark": [LX + "MI_Lifex_BarkDark", LX + "M_Lifex_WoodDark"],
    "stone": [SF + "MI_SF_Stone", SF + "MI_SF_StoneLight"],
    "stone_white": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "deck": ["/Game/City/RealBuildings/M_RB_Pavers", LX + "M_Lifex_PaverField"],
    "white": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", SF + "MI_SF_Stone"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "black_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "glass": [SF + "MI_SF_Glass"],
    "slide_teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_FruitGreen"],
    "slide_coral": [LX + "M_Lifex_FruitRed", SF + "MI_SF_AwningRed"],
    "slide_navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_AwningTeal"],
    "cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "leaf": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Stone"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "pool_water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "glow": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "brass": [SF + "MI_SF_BrassGold"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

NO_SHADOW = ("water", "foam", "bulb", "glow", "glass", "uplight")

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

MARGIN = 50.0
DECK_H = 2400.0            # launch deck top over the pad top (~9 storeys: absurd roof-deck height)
TUBE_R = 65.0              # slide tube radius
TUBE_EXIT_H = 70.0         # tube centre over the pool water at the exit
INSET = 1200.0             # every footprint stays this far inside its block line
POOL_L, POOL_W = 1800.0, 1100.0   # splash pool basin, outer size
POOL_CX = 2750.0           # pool centre local lx (east of the tower)
POOL_WALL_H = 130.0        # basin wall above the pad around the pool
POOL_DEPTH = 110.0         # water depth over the basin floor
# local footprint rectangle: stair/sign west end to lifeguard east, spiral north/south
LX_MIN, LX_MAX, LY_MAX = -2600.0, 4500.0, 1600.0
DISTRICTS = ("northwest", "neighborhoods", "uptown")   # the apartment districts
MAX_TOWERS = 3

LOG = []
COUNT = {}
SKIPPED = []
RIDES = []               # (ride label, json dict) written at the end of a successful run
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
WORLD = None


def log(msg):
    LOG.append(str(msg))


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
    so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(mesh)
    if mat is not None:
        comp.set_material(0, mat)
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(),
                                        unreal.MaterialUsage.MATUSSAGE_INSTANCED_STATIC_MESHES)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label if not label.startswith(P) else label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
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
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor("%s_%s" % (label, mk), mesh, M[mk], ts, shadow)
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
    """The WurkRide actor for job 290 at a slide top: found by label too."""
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
    """A local frame: lx forward (+x toward the splash pool), ly left, z up from oz."""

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

    def cyl(self, label, mk, lx, ly, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw + yaw, pitch, roll)

    def tube_seg(self, label, mk, a, c):
        """One enclosed tube segment from local point a to local point c (each (lx, ly, lz))."""
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        mx, my, mz = (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0
        x, y = self.world(mx, my)
        self.b.cyl(label, mk, x, y, self.oz + mz, ln, TUBE_R, self.yaw + yaw, pitch, 0.0)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def at3(self, lx, ly, lz):
        x, y = self.world(lx, ly)
        return (x, y, self.oz + lz)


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
    if unreal.load_asset(CUBE) is None or unreal.load_asset(CYL) is None \
            or unreal.load_asset(SPHERE) is None:
        raise RuntimeError("engine basic shapes did not load")
    log("materials: %d existing assets loaded, none created" % len(M))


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


def gen_spots(clear):
    """Candidate tower centres on a lattice inside the apartment districts' blocks. A candidate must stand
    on dry traced ground (never water), outside the River Walk keep-out, and its whole rotated footprint
    (stair foundation west, spiral wrap, splash pool and lifeguard east) must fit inside the block with
    INSET to spare, so nothing lands on a street or a neighbour's lot. Ranked district by district
    (northwest, neighborhoods, uptown), random within a district."""
    rng = random.Random(OP.seed("par_slide_towers_v2-spots"))
    spots = []
    for order, district in enumerate(DISTRICTS):
        for block in DP.theme_blocks(district):
            x0, x1, y0, y1 = OP.block(block)
            cx = x0 + INSET + 2600.0
            while cx <= x1 - INSET - 2600.0:
                cy = y0 + INSET + 1600.0
                while cy <= y1 - INSET - 1600.0:
                    if RWK.rw_keepout(cx, cy):
                        cy += 900.0
                        continue
                    gz = clear.ground(cx, cy)
                    if gz is None:
                        cy += 900.0
                        continue
                    _, hit_label = trace_hit(cx, cy)
                    if "water" in hit_label.lower():
                        cy += 900.0
                        continue
                    yaw = rng.choice((0.0, 90.0, 180.0, 270.0))
                    ok = True
                    for (lx, ly) in ((LX_MIN, -LY_MAX), (LX_MAX, -LY_MAX), (LX_MIN, LY_MAX), (LX_MAX, LY_MAX)):
                        wx, wy = rel(cx, cy, yaw, lx, ly)
                        if wx < x0 + INSET or wx > x1 - INSET or wy < y0 + INSET or wy > y1 - INSET:
                            ok = False
                            break
                    if not ok:
                        cy += 900.0
                        continue
                    spots.append((cx, cy, yaw, block, district, order, rng.random()))
                    cy += 900.0
                cx += 900.0
    spots.sort(key=lambda s: (s[5], s[6]))
    return spots


# ------------------------------------------------------------------ builders
_CLEAR = [None]


def _ground(x, y):
    return _CLEAR[0].ground(x, y)


def stair_flight_x(f, lane_ly, x_bot, x_dir, z_bot, z_top, width=260.0):
    """One walkable switchback flight along local x: treads rising toward x_dir, stringers, support posts
    to the traced ground, an outer handrail with posts. z_bot/z_top are the flight's local end heights.
    Returns the top edge lx."""
    rise = z_top - z_bot
    n = max(8, int(math.ceil(rise / 17.0)))
    tread = 30.0
    run = n * tread
    for i in range(n):
        top_z = z_bot + (i + 1) * (rise / n)
        f.box("stair_tread", "deck", x_bot + x_dir * (i + 0.5) * tread, lane_ly,
              top_z - 11.0, top_z, tread + 2.0, width)
    mid_lx = x_bot + x_dir * run / 2.0
    pitch_s = x_dir * math.degrees(math.atan2(rise, run))
    for sy in (-1.0, 1.0):
        f.boxc("stair_stringer", "steel", mid_lx, lane_ly + sy * (width / 2.0 - 14.0),
               (z_bot + z_top) / 2.0 - 28.0, math.hypot(run, rise) + 60.0, 12.0, 30.0, pitch=pitch_s)
    for frac in (0.25, 0.75):
        lx_p = x_bot + x_dir * frac * run
        top_p = z_bot + frac * rise - 18.0
        for sy in (-1.0, 1.0):
            wx, wy = f.world(lx_p, lane_ly + sy * (width / 2.0 - 14.0))
            gz = _ground(wx, wy)
            if gz is None:
                continue
            f.b.cyl("stair_post", "steel", wx, wy, (gz - 60.0 + f.oz + top_p) / 2.0,
                    (f.oz + top_p) - (gz - 60.0), 7.0)
    side = -1.0 if lane_ly < 0 else 1.0
    rail_ly = lane_ly + side * (width / 2.0 - 8.0)
    f.boxc("stair_rail", "steel", mid_lx, rail_ly, (z_bot + z_top) / 2.0 + 95.0,
           math.hypot(run, rise), 6.0, 6.0, pitch=pitch_s)
    for frac in (0.05, 0.5, 0.95):
        lx_p = x_bot + x_dir * frac * run
        tz = z_bot + frac * rise
        f.cyl("stair_rail_post", "steel", lx_p, rail_ly, tz - 4.0, tz + 95.0, 3.0)
    bump("stair flights")
    return x_bot + x_dir * run


def landing(f, lx_c, top_z, base, tag):
    """A stair landing slab (top at top_z) on four posts down into the foundation/pad below."""
    f.box("stair_landing", "deck", lx_c, 0.0, top_z - 24.0, top_z, 300.0, 640.0)
    for dx in (-120.0, 120.0):
        for dy in (-290.0, 290.0):
            f.cyl("landing_post", "steel", lx_c + dx, dy, base - 60.0, top_z - 24.0, 9.0)
    bump("stair landings")
    log("  %s landing top at local z %.0f" % (tag, top_z))


def lifeguard(f, lx, ly, face_yaw, base_z):
    """A tall lifeguard chair facing face_yaw: splayed white legs, high seat with a navy cushion,
    a back rest, a small canopy roof and a red rescue board on the side."""
    gf = f.sub(lx, ly, face_yaw, z=base_z)
    for sx, sy in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):
        gf.box("guard_leg", "white", sx * 62.0, sy * 48.0, 0.0, 258.0, 11.0, 11.0)
    gf.box("guard_floor", "white", 0.0, 0.0, 258.0, 270.0, 210.0, 160.0)
    gf.box("guard_back", "white", -100.0, 0.0, 270.0, 412.0, 11.0, 160.0)
    gf.box("guard_seat", "slide_navy", -58.0, 0.0, 296.0, 312.0, 58.0, 118.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            gf.box("guard_roof_post", "white", sx * 108.0, sy * 72.0, 270.0, 414.0, 8.0, 8.0)
    gf.box("guard_roof", "cream", 0.0, 0.0, 414.0, 426.0, 256.0, 204.0)
    gf.box("guard_board", "slide_coral", 58.0, -38.0, 120.0, 240.0, 7.0, 44.0)
    bump("lifeguard chairs")


def planter(f, lx, ly, base_z, tag):
    """A coping-ringed stone planter with soil below the rim and a leafy shrub on the soil."""
    gf = f.sub(lx, ly, 0.0, z=base_z)
    gf.cyl("planter_pot", "planter", 0.0, 0.0, 0.0, 52.0, 55.0)
    gf.cyl("planter_rim", "stone_white", 0.0, 0.0, 52.0, 57.0, 57.0)
    gf.cyl("planter_soil", "soil", 0.0, 0.0, 40.0, 46.0, 49.0)
    gf.ell("shrub_core", "leaf", 0.0, 0.0, 72.0, 30.0, 30.0, 26.0)
    for k, (dx, dy) in enumerate(((-22.0, 0.0), (22.0, 0.0), (0.0, -22.0), (0.0, 22.0), (0.0, 0.0))):
        gf.ell("shrub_leaf", "leaf", dx, dy, 82.0 + (k % 2) * 10.0, 17.0, 17.0, 15.0)
    bump("planters")


def lantern(f, lx, ly, base_z):
    """A black lantern post with a warm emissive globe and cap (light comes from the point lights)."""
    gf = f.sub(lx, ly, 0.0, z=base_z)
    gf.cyl("lantern_base", "black", 0.0, 0.0, 0.0, 2.5, 12.0)
    gf.cyl("lantern_post", "black", 0.0, 0.0, 2.5, 210.0, 2.6)
    gf.cyl("lantern_collar", "steel", 0.0, 0.0, 204.0, 208.0, 4.0)
    gf.cyl("lantern_globe", "bulb", 0.0, 0.0, 210.0, 226.0, 5.5)
    gf.cyl("lantern_cap", "black", 0.0, 0.0, 226.0, 227.5, 5.0)
    bump("lanterns")


def tube_slide(f, pts, mk, name, slide_n, deck_top):
    """An enclosed tube slide along local centreline pts [(lx, ly, lz)...]: overlapping tube segments,
    ring joints every fourth joint, steel trestle posts to the traced ground at quarters, an entry stub
    and pendant bulb under the launch cabin roof at the top, an open exit at the pool end. deck_top is
    the launch deck top in the same local z. Queues the job-290 ride handover."""
    segs = []
    for (ax, ay, az), (bx, by, bz) in zip(pts, pts[1:]):
        d = math.sqrt((bx - ax) ** 2 + (by - ay) ** 2 + (bz - az) ** 2)
        segs.append(d)
    run_ln = sum(segs)
    # tube segments with overlap so the joints stay closed around the bends
    for (ax, ay, az), (bx, by, bz) in zip(pts, pts[1:]):
        d = math.sqrt((bx - ax) ** 2 + (by - ay) ** 2 + (bz - az) ** 2)
        if d < 1.0:
            continue
        t = 12.0 / d
        ex, ey, ez = bx + (bx - ax) * t, by + (by - ay) * t, bz + (bz - az) * t
        sx, sy, sz = ax - (bx - ax) * t, ay - (by - ay) * t, az - (bz - az) * t
        f.tube_seg("slide_tube", mk, (sx, sy, sz), (ex, ey, ez))
        bump("slide tube segments")
    for j in range(0, len(pts), 4):
        (jx, jy, jz) = pts[j]
        (kx, ky, kz) = pts[min(j + 1, len(pts) - 1)]
        dx, dy, dz = kx - jx, ky - jy, kz - jz
        ln = math.sqrt(dx * dx + dy * dy + dz * dz) or 1.0
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        wx, wy = f.world(jx, jy)
        f.b.cyl("slide_ring", "steel", wx, wy, f.oz + jz, 22.0, TUBE_R + 7.0,
                f.yaw + yaw, pitch, 0.0)
        bump("slide joint rings")
    # trestle supports along the run, down to whatever the trace finds (pad, foundation or ground)
    for frac in (0.25, 0.5, 0.75):
        tgt = run_ln * frac
        acc = 0.0
        for idx, ((ax, ay, az), (bx, by, bz)) in enumerate(zip(pts, pts[1:])):
            d = segs[idx]
            if acc + d >= tgt:
                t = (tgt - acc) / d if d > 0 else 0.0
                px, py, pz = ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t
                break
            acc += d
        else:
            continue
        wx, wy = f.world(px, py)
        gz = _ground(wx, wy)
        if gz is None:
            log("slide '%s': no ground under trestle at (%.0f,%.0f), post skipped" % (name, px, py))
            continue
        post_top = f.oz + pz - TUBE_R - 4.0
        post_bot = gz - 80.0
        if post_top - post_bot < 20.0:
            continue
        for off in (-TUBE_R - 14.0, TUBE_R + 14.0):
            ox, oy = f.world(px, py + off)
            f.b.cyl("slide_post", "steel", ox, oy, (post_bot + post_top) / 2.0, post_top - post_bot, 9.0)
        f.box("slide_saddle", "black_metal", px, py, pz - TUBE_R - 12.0, pz - TUBE_R - 2.0,
              40.0, 2.0 * TUBE_R + 40.0)
        bump("slide trestles", 2)
    # entry stub at the cabin face with a pendant rod and bulb under the cabin roof
    (ex0, ey0, ez0) = pts[0]
    f.cyl("slide_entry", mk, ex0, ey0, ez0 - 30.0, ez0 + 110.0, TUBE_R + 15.0)
    f.cyl("hood_pendant", "black", ex0, ey0, ez0 + 120.0, deck_top + 305.0, 2.0)
    f.ell("hood_bulb", "bulb", ex0, ey0, ez0 + 112.0, 6.0, 6.0, 8.0)
    # ride handover (job 290): trigger inside the tube mouth at the entry + centreline json.
    # Points sit just over the tube centreline (an enclosed tube: the rider is inside it).
    top_w = f.at3(ex0, ey0, ez0 - 15.0)
    ride_pts = [[round(top_w[0], 1), round(top_w[1], 1), round(top_w[2] + 30.0, 1)]]
    for (lx, ly, lz) in pts:
        wx, wy = f.world(lx, ly)
        ride_pts.append([round(wx, 1), round(wy, 1), round(f.oz + lz + 10.0, 1)])
    (lx_e, ly_e, lz_e) = pts[-1]
    wx_e, wy_e = f.world(lx_e, ly_e)
    ride_pts.append([round(wx_e, 1), round(wy_e, 1), round(f.oz + lz_e + 10.0, 1)])
    RIDES.append(("ride_%d" % slide_n,
                  {"job": "par_slide_towers_v2", "ride": "%sride_%d" % (P, slide_n),
                   "prefix": P, "n": slide_n, "kind": "slide", "type": "slide", "name": name,
                   "width": 2.0 * TUBE_R, "width_cm": 2.0 * TUBE_R,
                   "top": ride_pts[0], "exit": ride_pts[-1], "points": ride_pts}))
    ride_mark("ride_%d" % slide_n, top_w[0], top_w[1], top_w[2])
    bump("slides")
    log("slide '%s': tube %.0f cm run, entry (%.0f,%.0f) exit over pool (%.0f,%.0f)" % (
        name, run_ln, top_w[0], top_w[1], wx_e, wy_e))


def splash_pool(b, f, pool_cx, pool_cy, water_z, pool_base, tag):
    """The shared splash pool: a stone plinth from the traced ground, a basin (floor, four walls,
    water sheet embedded in the floor, stone coping intersecting the wall tops), entry steps at the
    far side. water_z is the pool water surface in world z, pool_base the plinth bottom in the
    tower frame's local z."""
    pf = f.sub(pool_cx, pool_cy, 0.0, z=0.0)
    floor_top = water_z - POOL_DEPTH - f.oz
    pf.box("pool_plinth", "stone", 0.0, 0.0, pool_base, floor_top, POOL_L + 40.0, POOL_W + 40.0)
    pf.box("pool_floor", "concrete", 0.0, 0.0, floor_top - 30.0, floor_top, POOL_L, POOL_W)
    wt, th = POOL_WALL_H, 40.0
    top0 = floor_top - 40.0
    pf.box("pool_wall_n", "stone", 0.0, POOL_W / 2.0 - th / 2.0, top0, top0 + wt + 40.0, POOL_L, th)
    pf.box("pool_wall_s", "stone", 0.0, -POOL_W / 2.0 + th / 2.0, top0, top0 + wt + 40.0, POOL_L, th)
    pf.box("pool_wall_e", "stone", POOL_L / 2.0 - th / 2.0, 0.0, top0, top0 + wt + 40.0, th, POOL_W)
    pf.box("pool_wall_w", "stone", -POOL_L / 2.0 + th / 2.0, 0.0, top0, top0 + wt + 40.0, th, POOL_W)
    iw_l, iw_w = POOL_L - 2.0 * th, POOL_W - 2.0 * th
    pf.box("pool_water", "pool_water", 0.0, 0.0, floor_top - 0.5, water_z - f.oz, iw_l, iw_w)
    cw = th + 24.0
    pf.box("pool_coping_n", "stone_white", 0.0, POOL_W / 2.0 - th / 2.0, top0 + wt + 32.0,
           top0 + wt + 44.0, POOL_L + 24.0, cw)
    pf.box("pool_coping_s", "stone_white", 0.0, -POOL_W / 2.0 + th / 2.0, top0 + wt + 32.0,
           top0 + wt + 44.0, POOL_L + 24.0, cw)
    pf.box("pool_coping_e", "stone_white", POOL_L / 2.0 - th / 2.0, 0.0, top0 + wt + 32.0,
           top0 + wt + 44.0, cw, POOL_W + 24.0)
    pf.box("pool_coping_w", "stone_white", -POOL_L / 2.0 + th / 2.0, 0.0, top0 + wt + 32.0,
           top0 + wt + 44.0, cw, POOL_W + 24.0)
    for i in range(3):
        pf.box("pool_step", "deck", POOL_L / 2.0 - th - 45.0 - i * 42.0, 0.0,
               floor_top, floor_top + 34.0 * (i + 1), 40.0, 300.0)
    bump("splash pool")
    log("splash pool %s: basin %.0f x %.0f cm, water %.0f cm deep" % (tag, POOL_L, POOL_W, POOL_DEPTH))


def spiral_slide(entry_ly, start_deg, dir_sign, sweep_deg, r0, r1, exit_ly, ease_pow,
                 deck_top, exit_z):
    """Centreline (lx, ly, lz) for one spiralling tube: lead-in east from the cabin entry, then a helix
    wrapping dir_sign * sweep_deg around the tower axis with the radius growing r0 -> r1, then a straight
    run out to the pool exit point. Height falls start -> exit_z by a smoothstep; ease_pow != 1 shifts
    the drop profile so the two opposing spirals cross at different heights instead of intersecting."""
    xy = [(30.0, entry_ly), (300.0, entry_ly)]
    nsp = 49
    for i in range(nsp):
        t = i / float(nsp - 1)
        ang = math.radians(start_deg + dir_sign * sweep_deg * t)
        r = r0 + (r1 - r0) * t
        xy.append((r * math.cos(ang), r * math.sin(ang)))
    (exx, eyy) = xy[-1]
    for i in range(1, 7):
        t = i / 6.0
        xy.append((exx + (2550.0 - exx) * t, eyy + (exit_ly - eyy) * t))
    start_z = deck_top + TUBE_R + 10.0
    pts = []
    for idx, (lx, ly) in enumerate(xy):
        u = idx / float(len(xy) - 1)
        ue = bool(ease_pow != 1.0) and (u ** ease_pow) or u
        e = ue * ue * (3.0 - 2.0 * ue)
        pts.append((lx, ly, start_z + (exit_z - start_z) * e))
    return pts


def build_tower(b, clear, cx, cy, yaw, block, district, tag, names, slide_n0):
    """One absurd slide tower at (cx, cy): switchback stairs west up to the launch cabin on the roof
    deck, two spiralling tube slides wrapping the tower down into the splash pool east (local +x).
    Returns (True, next slide_n)."""
    what = "slide tower %s on %s (%s) at (%.0f,%.0f)" % (tag, block, district, cx, cy)
    gz_c = clear.ground(cx, cy)
    if gz_c is None:
        log("skip %s: no ground at the centre" % what)
        return (False, slide_n0)
    # pad + stair foundation corners: the pad top sets every height on the tower
    f0 = Frame(b, cx, cy, gz_c, yaw)
    corner_gs = []
    for (lx, ly) in ((-520.0, -520.0), (520.0, -520.0), (-520.0, 520.0), (520.0, 520.0),
                     (-2200.0, -320.0), (-600.0, -320.0), (-2200.0, 320.0), (-600.0, 320.0)):
        gz = clear.ground(*f0.world(lx, ly))
        if gz is None:
            log("skip %s: no ground at a pad corner" % what)
            return (False, slide_n0)
        corner_gs.append(gz)
    if max(corner_gs) - min(corner_gs) > 250.0:
        log("skip %s: pad corners not level (range %.0f)" % (what, max(corner_gs) - min(corner_gs)))
        return (False, slide_n0)
    pad_top = max(corner_gs) + 20.0
    pad_bot = min(corner_gs) - 100.0
    f = Frame(b, cx, cy, pad_bot, yaw)
    base = pad_top - pad_bot
    deck_top = base + DECK_H
    water_z = pad_top + (POOL_WALL_H - POOL_DEPTH)
    exit_z = (water_z - pad_bot) + TUBE_EXIT_H
    # pool centre ground must be near pad level (its plinth covers the rest), and never existing water
    pool_wx, pool_wy = f.world(POOL_CX, 0.0)
    pool_gz = clear.ground(pool_wx, pool_wy)
    if pool_gz is None:
        log("skip %s: no ground at the pool centre" % what)
        return (False, slide_n0)
    if abs(pool_gz - pad_top) > 300.0:
        log("skip %s: pool ground %.0f too far from pad top %.0f" % (what, pool_gz, pad_top))
        return (False, slide_n0)
    _, pool_hit = trace_hit(pool_wx, pool_wy)
    if "water" in pool_hit.lower():
        log("skip %s: an existing pool/water body is at the splash pool spot ('%s')" % (what, pool_hit))
        return (False, slide_n0)
    # one axis-aligned clearance box round the whole rotated footprint
    fp = [f.world(lx, ly) for lx in (LX_MIN, LX_MAX) for ly in (-LY_MAX, LY_MAX)]
    qx0 = min(p[0] for p in fp) - MARGIN
    qx1 = max(p[0] for p in fp) + MARGIN
    qy0 = min(p[1] for p in fp) - MARGIN
    qy1 = max(p[1] for p in fp) + MARGIN
    z_hi = pad_bot + deck_top + 520.0
    if not clear.is_clear(qx0, qx1, qy0, qy1, pad_bot - 120.0, z_hi, margin=MARGIN,
                          what=what + " tower+stairs+pool"):
        return (False, slide_n0)
    # slide centrelines: both leave the cabin east face, spiral opposite ways round the tower
    # (714 deg each, ending east again), then run out over the splash pool.
    slides = [
        (spiral_slide(-180.0, -18.0, -1.0, 714.0, 580.0, 1350.0, -320.0, 1.0, deck_top, exit_z),
         "slide_teal", names[0]),
        (spiral_slide(180.0, 18.0, 1.0, 714.0, 620.0, 1420.0, 320.0, 2.0, deck_top, exit_z),
         "slide_coral", names[1]),
    ]
    for (pts, mk, nm) in slides:
        (lx_e, ly_e, lz_e) = pts[-1]
        if abs(lx_e - POOL_CX) > (POOL_L / 2.0 - 120.0) or abs(ly_e) > (POOL_W / 2.0 - 120.0):
            log("skip %s: slide '%s' exit at local (%.0f,%.0f) is not over the pool water" % (what, nm, lx_e, ly_e))
            return (False, slide_n0)
    # ---- build: foundations (tower pad, its cap, the stair foundation strip west)
    f.box("tower_pad", "stone", 0.0, 0.0, 0.0, base, 1120.0, 1120.0)
    f.box("tower_pad_cap", "granite", 0.0, 0.0, base - 2.0, base + 6.0, 1130.0, 1130.0)
    f.box("stair_foundation", "stone", -1455.0, 0.0, 0.0, base + 12.0, 1790.0, 720.0)
    # steel tower legs, ring braces and the concrete core the tubes wrap around
    for dx in (-380.0, 380.0):
        for dy in (-380.0, 380.0):
            f.cyl("tower_leg", "steel", dx, dy, base - 40.0, deck_top - 10.0, 22.0)
    for frac in (0.25, 0.5, 0.75):
        zc = base + (deck_top - base - 10.0) * frac
        for sy in (-1.0, 1.0):
            f.boxc("tower_brace", "steel", 0.0, sy * 380.0, zc, 760.0, 14.0, 14.0)
        for sx in (-1.0, 1.0):
            f.boxc("tower_brace", "steel", sx * 380.0, 0.0, zc, 14.0, 760.0, 14.0)
    f.box("core_shaft", "concrete", 0.0, 0.0, base - 40.0, deck_top - 22.0, 320.0, 320.0)
    f.box("core_glass", "glass", 163.0, 0.0, base + 180.0, deck_top - 300.0, 12.0, 160.0)
    f.box("core_door", "black_metal", 163.0, 0.0, base - 2.0, base + 220.0, 14.0, 92.0)
    # roof deck slab + planks
    f.box("tower_deck", "steel", 0.0, 0.0, deck_top - 22.0, deck_top, 900.0, 900.0)
    for i in range(17):
        mat = "deck" if (i % 4) else "timber"
        f.box("deck_plank", mat, 0.0, -420.0 + i * 52.5, deck_top - 2.0, deck_top + 4.0, 900.0, 48.0)

    def rail_run(lx0, ly0, lx1, ly1):
        ln = math.hypot(lx1 - lx0, ly1 - ly0)
        if ln < 30.0:
            return
        yawr = math.degrees(math.atan2(ly1 - ly0, lx1 - ly0))
        mx, my = (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0
        for dz, th in ((108.0, 7.0), (58.0, 5.0)):
            f.boxc("deck_rail", "steel", mx, my, deck_top + 4.0 + dz, ln, th, th, yaw=yawr)
        for (qx, qy) in ((lx0, ly0), (mx, my), (lx1, ly1)):
            f.cyl("deck_rail_post", "steel", qx, qy, deck_top + 4.0, deck_top + 114.0, 3.5)

    rail_run(-450.0, -450.0, -450.0, -300.0)   # west (-x): stubs clear of the stair arrival gap
    rail_run(-450.0, -40.0, -450.0, 450.0)
    rail_run(-450.0, -450.0, 450.0, -450.0)    # south side: full
    rail_run(-450.0, 450.0, 450.0, 450.0)      # north side: full
    rail_run(450.0, -450.0, 450.0, -270.0)     # east (+x): stubs clear of the two tube lead-ins
    rail_run(450.0, -90.0, 450.0, 90.0)
    rail_run(450.0, 270.0, 450.0, 450.0)
    # ---- launch cabin on the west half of the deck: posts, stone-and-glass walls, canopy roof.
    # The west wall carries the doorway (-300..-40) where the top stair flight arrives.
    for (px, py) in ((-410.0, -330.0), (-410.0, 330.0), (-50.0, -330.0), (-50.0, 330.0)):
        f.cyl("cabin_post", "steel", px, py, deck_top + 4.0, deck_top + 330.0, 9.0)
    f.box("cabin_wall_w_s", "stone_white", -420.0, -320.0, deck_top + 10.0, deck_top + 300.0, 14.0, 40.0)
    f.box("cabin_wall_w_n", "stone_white", -420.0, 150.0, deck_top + 10.0, deck_top + 300.0, 14.0, 380.0)
    for sy in (-1.0, 1.0):
        f.box("cabin_wall_low", "stone_white", -230.0, sy * 333.0, deck_top + 10.0, deck_top + 130.0, 380.0, 14.0)
        f.box("cabin_wall_glass", "glass", -230.0, sy * 333.0, deck_top + 130.0, deck_top + 300.0, 380.0, 10.0)
    f.box("cabin_header", "stone_white", -40.0, 0.0, deck_top + 230.0, deck_top + 300.0, 14.0, 680.0)
    f.box("cabin_trim", "steel", -230.0, 0.0, deck_top + 300.0, deck_top + 315.0, 470.0, 770.0)
    f.box("cabin_roof", "cream", -230.0, 0.0, deck_top + 315.0, deck_top + 335.0, 460.0, 760.0)
    bump("launch cabin")
    # ---- switchback stairs: three flights of 800 cm rise on the stair foundation west of the tower.
    # F1 south lane up east to L1, F2 north lane back west up to L2, F3 south lane up east onto the deck.
    lvl = DECK_H / 3.0
    stair_flight_x(f, -190.0, -1900.0, 1.0, base, base + lvl, width=240.0)
    landing(f, -310.0, base + lvl, base, "east lower")
    stair_flight_x(f, 190.0, -460.0, -1.0, base + lvl, base + 2.0 * lvl, width=240.0)
    landing(f, -2050.0, base + 2.0 * lvl, base, "west upper")
    stair_flight_x(f, -190.0, -1900.0, 1.0, base + 2.0 * lvl, deck_top, width=240.0)
    # ---- the two spiralling tube slides + splash dressing at each exit
    slide_n = slide_n0
    for (pts, mk, nm) in slides:
        slide_n += 1
        tube_slide(f, pts, mk, nm, slide_n, deck_top)
        (lx_e, ly_e, lz_e) = pts[-1]
        wx_e, wy_e = f.world(lx_e, ly_e)
        f.b.ell("splash_foam", "white", wx_e, wy_e, water_z + 3.0, 150.0, 120.0, 2.5)
        for k, ang in enumerate((200.0, 250.0, 290.0, 340.0)):
            bx = wx_e + 200.0 * math.cos(math.radians(ang))
            by = wy_e + 200.0 * math.sin(math.radians(ang))
            if abs(lx_e + 200.0 * math.cos(math.radians(ang)) - POOL_CX) > (POOL_L / 2.0 - 70.0):
                continue
            if abs(ly_e + 200.0 * math.sin(math.radians(ang))) > (POOL_W / 2.0 - 70.0):
                continue
            f.b.ell("splash_buoy", "slide_coral" if k % 2 else "white", bx, by, water_z + 8.0,
                    22.0, 22.0, 26.0)
        bump("splash rings")
    # splash pool basin between the tower and the slide exits
    splash_pool(b, f, POOL_CX, 0.0, water_z, pool_gz - 120.0 - pad_bot, tag)
    # ---- dressing: lifeguard chair, planters (two on the tower pad, one off the pool on traced
    # ground), lanterns on traced ground, name board at the stair foot on traced ground.
    guard_wx, guard_wy = f.world(POOL_CX + POOL_L / 2.0 + 650.0, 750.0)
    guard_gz = clear.ground(guard_wx, guard_wy)
    _, guard_hit = trace_hit(guard_wx, guard_wy)
    if guard_gz is None or "water" in guard_hit.lower():
        log("%s: no dry ground at the lifeguard spot, chair skipped" % what)
    else:
        lg = Frame(b, guard_wx, guard_wy, guard_gz, yaw)
        lifeguard(lg, 0.0, 0.0, 180.0, 0.0)
    for (plx, ply) in ((-470.0, -470.0), (470.0, 470.0)):
        planter(f, plx, ply, base + 6.0, tag)
    pgz = clear.ground(*f.world(POOL_CX - POOL_L / 2.0 - 400.0, -POOL_W / 2.0 - 450.0))
    if pgz is None:
        log("%s: no ground at the pool planter spot, skipped" % what)
    else:
        planter(f.sub(POOL_CX - POOL_L / 2.0 - 400.0, -POOL_W / 2.0 - 450.0, 0.0, z=pgz - pad_bot),
                0.0, 0.0, 0.0, tag + "p")
    for (llx, lly) in ((POOL_CX - POOL_L / 2.0 - 450.0, -POOL_W / 2.0 - 450.0),
                       (POOL_CX + POOL_L / 2.0 + 450.0, POOL_W / 2.0 + 450.0)):
        lgz = clear.ground(*f.world(llx, lly))
        if lgz is None:
            log("%s: no ground at a lantern spot, skipped" % what)
        else:
            lantern(f.sub(llx, lly, 0.0, z=lgz - pad_bot), 0.0, 0.0, 0.0)
    sgz = clear.ground(*f.world(-2100.0, -700.0))
    if sgz is None:
        log("%s: no ground at the sign spot, sign skipped" % what)
    else:
        g = f.sub(-2100.0, -700.0, 0.0, z=sgz - pad_bot)
        g.box("sign_post", "timber_dark", -190.0, 0.0, 0.0, 294.0, 10.0, 10.0)
        g.box("sign_post", "timber_dark", 190.0, 0.0, 0.0, 294.0, 10.0, 10.0)
        g.box("sign_shoe", "brass", 0.0, 0.0, 178.0, 186.0, 14.0, 366.0)
        g.box("sign_panel", "timber", 0.0, 0.0, 184.0, 294.0, 12.0, 360.0)
        g.text("sign_%s_a" % tag, "SLIDE TOWERS", -6.6, 0.0, 242.0, 20.0, (255, 238, 205), yaw=-90.0)
        g.text("sign_%s_b" % tag, "SLIDE TOWERS", 6.6, 0.0, 242.0, 20.0, (255, 238, 205), yaw=90.0)
    f.light("cabin_light_%s" % tag, -150.0, 0.0, deck_top + 260.0, 320.0, 1200.0)
    wx_s, wy_s = f.world(POOL_CX, 0.0)
    f.b.light("splash_light_%s" % tag, wx_s, wy_s, water_z + 260.0, 280.0, 1100.0)
    f.light("stair_light_%s" % tag, -1100.0, 0.0, base + lvl + 300.0, 220.0, 1000.0)
    # claim the whole footprint so later towers keep clear
    clear.claim(qx0, qx1, qy0, qy1, pad_bot - 120.0, z_hi)
    log("%s: built with slides %s; deck %.0f cm over the pad, switchback stairs + cabin to the deck" % (
        what, " and ".join("'%s'" % nm for (_, _, nm) in slides), DECK_H))
    return (True, slide_n)


def write_rides():
    """Write the slide centrelines for job 290's ride system (the rideable handover)."""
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
    clear = CC.Clearance(own_prefix=P, log=log)
    _CLEAR[0] = clear
    spots = gen_spots(clear)
    log("%d candidate apartment-district spots (northwest, neighborhoods, uptown)" % len(spots))
    if not spots:
        log("no buildable spot in the apartment districts: nothing built")
        return
    names = [("HELIX PLUNGE", "CORAL COIL"), ("TIDAL TORNADO", "SKYWRAP"), ("ORBIT DROP", "REEF COIL")]
    batch = Batch()
    made, slide_n = 0, 0
    used = set()
    for phase in (0, 1):          # phase 0: one tower per district; phase 1: fill any remaining slot
        for (cx, cy, yaw, block, district, _order, _r) in spots:
            if made >= MAX_TOWERS:
                break
            if phase == 0 and district in used:
                continue
            tag = "tw%d" % (made + 1)
            pair = names[made % len(names)]
            local = Batch()
            before = len(RIDES)
            try:
                ok, slide_n = build_tower(local, clear, cx, cy, yaw, block, district, tag, list(pair), slide_n)
            except Exception as e:  # noqa: BLE001
                log("FAILED %s on %s: %s\n%s" % (tag, block, e, traceback.format_exc()[-1500:]))
                SKIPPED.append("tower %s on %s (error)" % (tag, block))
                for _label, _js in RIDES[before:]:
                    for a in ea.get_all_level_actors():
                        if a.get_actor_label() == P + _label:
                            ea.destroy_actor(a)
                del RIDES[before:]
                continue
            if not ok:
                del RIDES[before:]
                continue
            batch.merge(local)
            used.add(district)
            made += 1
    batch.flush()
    try:
        write_rides()
    except Exception as e:  # noqa: BLE001
        log("FAILED writing ride json: %s\n%s" % (e, traceback.format_exc()[-1500:]))
        SKIPPED.append("ride json (error)")
    log("placed: " + (", ".join("%s %d" % (k, v) for k, v in sorted(COUNT.items())) or "none"))
    log("towers built: %d of %d (districts %s); slides: %d; ride jsons: %d" % (
        made, MAX_TOWERS, ", ".join(sorted(used)) or "none", len(RIDES), len(RIDES)))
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
