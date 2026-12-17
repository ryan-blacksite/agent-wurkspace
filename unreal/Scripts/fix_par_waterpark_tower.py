"""913 par_waterpark_tower (label prefix pwptx_, folder City/Paradise/WaterparkTower).

Ryan's request, word for word: "Rideable waterpark tower at the lagoon apartments: a tall
slide tower with three tube slides into a splash pool (rideable)".

SWARM.md job table row 913, word for word: "Rideable waterpark tower at the lagoon
apartments: a tall slide tower with three tube slides into a splash pool (rideable) |
pwptx_ | City/Paradise/WaterparkTower | | open".

Governing section (SWARM.md, "Passes on 835-876 and paradise layer 10 (881-917, Dec 13):
add-only"), which binds this job through the 739-758 / 697-716 / 650-669 / 630-649 rule
chain: additions only, your own prefix and folder, `city_clear.Clearance` before every
piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing usable,
invented names, no people, no real brands, no browns on furniture, never Ryan's tower,
clear of every earlier job's pieces. The rideable ones (901 alpine slide, 904 pool bars
sunken, 905 trampoline parks, 913 waterpark tower) must be usable by the user. Anything
in the bay stays clear of every boat lane. Every RULES.md pass holds. No final pass.

What it builds and where (found at run time, nothing guessed in advance): one tall steel
slide tower on dry, flat, clear ground in the Lagoon Resort district (ring 3 resort
blocks E-K x S9-S10, job 198's district; the "lagoon apartments" hotels and villas whose
rsrx_/amrsx_ water this tower plays beside without ever covering). A stone pad carries a
~15 m steel tower with a walkable stair flight to a railed launch deck and three roofed
tube-entry hoods, and three enclosed tube slides (teal, coral, navy)
that curve apart off the deck and drop into one shared open splash pool on its own basin
(walls, floor, water sheet, stone coping, entry steps), each slide on steel trestles with
ring joints, an entry hood and an exit about 70 cm over the pool water. Dressing stands
on its own traced ground: a lifeguard chair facing the splash, a floating foam patch and
buoy arc per exit, planters, lantern posts, a lit name board with an invented name, and
two warm point lights (no shadows). Ride handover (job 290, the way par_lagoon_slides.py
does it): per slide a centreline json in unreal/Content/Rides/pwptx_ride_<n>.json (points
in cm along the middle of the tube, tube width, top and exit points) and an actor
labelled pwptx_ride_<n> tagged WurkRide at the slide top. A spot with no dry lagoon-side
ground, or whose whole footprint (tower + stair run + pool + slide corridors) does not
fit inside its block or clear, is skipped and logged.

Safety: the ONLY actors ever destroyed are pwptx_ from a previous run of this script.
Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by this
job. Every material path reused is checked to exist under unreal/Content/ on this branch
before anything is destroyed. No engine-cube look: ringed tube joints, railed stairs and
deck, coping-ringed pool walls and planters, fabric-look slide colours.

Run in the live editor (PC session only):  py "Scripts/par_waterpark_tower.py"
Log: par_waterpark_tower.txt next to this script. Never saves. Safe to re-run (destroys
only pwptx_* first). Units are centimetres, z is up.
Model: Muse Spark 1.3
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

P = "pwptx_"
FOLDER = "City/Paradise/WaterparkTower"
RIDES_DIR = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides"))
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first (each path checked under unreal/Content/ on this branch).
# A key with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "timber": ["/Game/Bay/MI_Bay_Boardwalk"],
    "timber_dark": [LX + "MI_Lifex_BarkDark", LX + "M_Lifex_WoodDark"],
    "wood_dark": [LX + "M_Lifex_WoodDark", LX + "MI_Lifex_BarkDark"],
    "stone": [SF + "MI_SF_Stone", SF + "MI_SF_StoneLight"],
    "stone_white": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "deck": ["/Game/City/RealBuildings/M_RB_Pavers", LX + "M_Lifex_PaverField"],
    "white": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", SF + "MI_SF_Stone"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_Black"],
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
TOWER_H = 1500.0         # launch deck top over the pad top
TUBE_R = 65.0            # slide tube radius
TUBE_EXIT_H = 70.0       # tube centre over the pool water at the exit
INSET = 1200.0           # every footprint stays this far inside its block line
POOL_L, POOL_W = 1700.0, 1050.0   # splash pool basin, outer size
POOL_WALL_H = 130.0      # basin wall above the pad around the pool
POOL_DEPTH = 110.0       # water depth over the basin floor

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
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_from_handle(handle))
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

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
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


def gen_spots(clear, blocks):
    """Candidate tower centres on a lattice inside the resort blocks. A candidate must stand
    on dry traced ground (never water) at roughly the district grade, and its whole footprint
    (tower pad + stair run behind, pool ahead, slide corridors) must fit inside the block with
    INSET to spare, so nothing lands on a street or a neighbour's lot."""
    rng = random.Random(OP.seed("par_waterpark_tower-spots"))
    spots = []
    jitter = rng.random() * 900.0
    for block in blocks:
        x0, x1, y0, y1 = OP.block(block)
        cx = x0 + INSET + 1600.0 + jitter * 0.1
        while cx <= x1 - INSET - 1600.0:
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
                # the footprint is longest along the slide run: keep it inside the block either way
                yaw = rng.choice((0.0, 90.0, 180.0, 270.0))
                r = math.radians(yaw)
                ca, sa = abs(math.cos(r)), abs(math.sin(r))
                hx = 5200.0 * ca + 1600.0 * sa
                hy = 5200.0 * sa + 1600.0 * ca
                if cx - hx < x0 + INSET or cx + hx > x1 - INSET \
                        or cy - hy < y0 + INSET or cy + hy > y1 - INSET:
                    cy += 900.0
                    continue
                spots.append((cx, cy, yaw, block, rng.random()))
                cy += 900.0
            cx += 900.0
    spots.sort(key=lambda s: (s[4]))
    return spots


# ------------------------------------------------------------------ builders
_CLEAR = [None]


def _ground(x, y):
    return _CLEAR[0].ground(x, y)


def stair_flight(f, top_lx, side_ly, deck_top, foot_gz, width=200.0):
    """A walkable straight stair from the traced ground up to the deck edge: treads, stringers,
    support posts to the traced ground, an outer handrail with posts. Returns the foot lx."""
    rise = deck_top - foot_gz
    n = max(8, int(math.ceil(rise / 17.0)))
    tread = 30.0
    run = n * tread
    top_edge = top_lx
    for i in range(n):
        top_z = deck_top - (i + 1) * (rise / n)
        f.box("stair_tread", "deck", top_edge - (i + 0.5) * tread, side_ly,
              top_z - 11.0, top_z, tread + 2.0, width)
    mid_lx = top_edge - run / 2.0
    pitch_s = math.degrees(math.atan2(rise, run))
    for sy in (-1.0, 1.0):
        f.boxc("stair_stringer", "steel", mid_lx, side_ly + sy * (width / 2.0 - 14.0),
               (deck_top + foot_gz) / 2.0 - 28.0, math.hypot(run, rise) + 60.0, 12.0, 30.0, pitch=pitch_s)
    for frac in (0.2, 0.5, 0.8):
        lx_p = top_edge - frac * run
        top_p = deck_top - frac * rise - 18.0
        for sy in (-1.0, 1.0):
            wx, wy = f.world(lx_p, side_ly + sy * (width / 2.0 - 14.0))
            gz = _ground(wx, wy)
            if gz is None:
                continue
            f.cyl("stair_post", "steel", lx_p, side_ly + sy * (width / 2.0 - 14.0),
                  gz - f.oz - 60.0, top_p, 7.0)
    rail_ly = side_ly + width / 2.0 - 8.0
    f.boxc("stair_rail", "steel", mid_lx, rail_ly, (deck_top + foot_gz) / 2.0 + 95.0,
           math.hypot(run, rise), 6.0, 6.0, pitch=pitch_s)
    for frac in (0.05, 0.5, 0.95):
        lx_p = top_edge - frac * run
        tz = deck_top - frac * rise
        f.cyl("stair_rail_post", "steel", lx_p, rail_ly, tz - 4.0, tz + 95.0, 3.0)
    bump("stair flights")
    return top_edge - run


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
    """An enclosed tube slide along local centreline pts [(lx, ly, lz)...]: overlapping tube
    segments, ring joints every fourth joint, steel trestle posts to the traced ground at thirds,
    an entry hood at the top and an open exit at the pool end. deck_top is the launch deck top in
    the same local z. Queues the job-290 ride handover."""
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
    # trestle supports at the thirds, down to whatever the trace finds (deck or basin floor)
    for frac in (0.33, 0.66):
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
        for off in (-TUBE_R - 14.0, TUBE_R + 14.0):
            ox, oy = f.world(px, py + off)
            f.b.cyl("slide_post", "steel", ox, oy, (post_bot + post_top) / 2.0, post_top - post_bot, 9.0)
        f.box("slide_saddle", "black_metal", px, py, pz - TUBE_R - 12.0, pz - TUBE_R - 2.0,
              40.0, 2.0 * TUBE_R + 40.0)
        bump("slide trestles", 2)
    # entry hood: an open tube stub over the first point, a lean-to canopy on two deck posts
    # (both stand on the deck), a pendant rod with a warm bulb under it
    (ex0, ey0, ez0) = pts[0]
    f.cyl("slide_entry", mk, ex0, ey0, ez0 - 30.0, ez0 + 110.0, TUBE_R + 15.0)
    f.cyl("hood_post", "steel", ex0 - 160.0, ey0 - 110.0, deck_top + 4.0, ez0 + 300.0, 7.0)
    f.cyl("hood_post", "steel", ex0 - 160.0, ey0 + 110.0, deck_top + 4.0, ez0 + 300.0, 7.0)
    f.box("hood_roof", "cream", ex0 - 70.0, ey0, ez0 + 300.0, ez0 + 314.0, 300.0, 320.0)
    f.box("hood_trim", "steel", ex0 - 70.0, ey0, ez0 + 292.0, ez0 + 300.0, 308.0, 328.0)
    f.cyl("hood_pendant", "black", ex0 - 70.0, ey0, ez0 + 175.0, ez0 + 292.0, 2.0)
    f.ell("hood_bulb", "bulb", ex0 - 70.0, ey0, ez0 + 168.0, 6.0, 6.0, 8.0)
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
                  {"job": "par_waterpark_tower", "ride": "%sride_%d" % (P, slide_n),
                   "prefix": P, "n": slide_n, "kind": "slide", "type": "slide", "name": name,
                   "width": 2.0 * TUBE_R, "width_cm": 2.0 * TUBE_R,
                   "top": ride_pts[0], "exit": ride_pts[-1], "points": ride_pts}))
    ride_mark("ride_%d" % slide_n, top_w[0], top_w[1], top_w[2])
    bump("slides")
    log("slide '%s': tube %.0f cm run, entry (%.0f,%.0f) exit over pool (%.0f,%.0f)" % (
        name, run_ln, top_w[0], top_w[1], wx_e, wy_e))


def splash_pool(b, f, pool_cx, pool_cy, water_z, pool_base, tag):
    """The shared open splash pool: a stone plinth from the traced ground, a basin (floor, four
    walls, water sheet embedded in the floor, stone coping intersecting the wall tops), entry
    steps at the far side. water_z is the pool water surface in world z, pool_base the plinth
    bottom in the tower frame's local z."""
    pf = f.sub(pool_cx, pool_cy, 0.0, z=0.0)
    floor_top = water_z - POOL_DEPTH - f.oz
    # stone plinth under the whole basin so nothing floats on ungraded ring-3 ground
    pf.box("pool_plinth", "stone", 0.0, 0.0, pool_base, floor_top, POOL_L + 40.0, POOL_W + 40.0)
    # basin floor slab (top at floor_top, embedded into the pad below)
    pf.box("pool_floor", "concrete", 0.0, 0.0, floor_top - 30.0, floor_top, POOL_L, POOL_W)
    # four walls (rise past the waterline; coping intersects their tops, never butts them)
    wt, th = POOL_WALL_H, 40.0
    top0 = floor_top - 40.0
    pf.box("pool_wall_n", "stone", 0.0, POOL_W / 2.0 - th / 2.0, top0, top0 + wt + 40.0, POOL_L, th)
    pf.box("pool_wall_s", "stone", 0.0, -POOL_W / 2.0 + th / 2.0, top0, top0 + wt + 40.0, POOL_L, th)
    pf.box("pool_wall_e", "stone", POOL_L / 2.0 - th / 2.0, 0.0, top0, top0 + wt + 40.0, th, POOL_W)
    pf.box("pool_wall_w", "stone", -POOL_L / 2.0 + th / 2.0, 0.0, top0, top0 + wt + 40.0, th, POOL_W)
    # water sheet (top is the water surface; bottom embedded 5 mm into the floor)
    iw_l, iw_w = POOL_L - 2.0 * th, POOL_W - 2.0 * th
    pf.box("pool_water", "pool_water", 0.0, 0.0, floor_top - 0.5, water_z - f.oz, iw_l, iw_w)
    # coping ring: stone caps over the wall tops, overhanging inside and out
    cw = th + 24.0
    pf.box("pool_coping_n", "stone_white", 0.0, POOL_W / 2.0 - th / 2.0, top0 + wt + 32.0,
           top0 + wt + 44.0, POOL_L + 24.0, cw)
    pf.box("pool_coping_s", "stone_white", 0.0, -POOL_W / 2.0 + th / 2.0, top0 + wt + 32.0,
           top0 + wt + 44.0, POOL_L + 24.0, cw)
    pf.box("pool_coping_e", "stone_white", POOL_L / 2.0 - th / 2.0, 0.0, top0 + wt + 32.0,
           top0 + wt + 44.0, cw, POOL_W + 24.0)
    pf.box("pool_coping_w", "stone_white", -POOL_L / 2.0 + th / 2.0, 0.0, top0 + wt + 32.0,
           top0 + wt + 44.0, cw, POOL_W + 24.0)
    # entry steps at the far (+x) side, down into the water
    for i in range(3):
        pf.box("pool_step", "deck", POOL_L / 2.0 - th - 45.0 - i * 42.0, 0.0,
               floor_top, floor_top + 34.0 * (i + 1), 40.0, 300.0)
    bump("splash pool")
    log("splash pool %s: basin %.0f x %.0f cm, water %.0f cm deep" % (tag, POOL_L, POOL_W, POOL_DEPTH))


def build_tower(b, clear, cx, cy, yaw, block, tag, names, slide_n0):
    """One waterpark tower at (cx, cy) with three tube slides into a shared splash pool ahead
    (local +x). Returns (True, next slide_n)."""
    what = "waterpark tower %s on %s at (%.0f,%.0f)" % (tag, block, cx, cy)
    gz_c = clear.ground(cx, cy)
    if gz_c is None:
        log("skip %s: no ground at the centre" % what)
        return (False, slide_n0)
    # pad corners: the pad top sets every height on the tower
    f0 = Frame(b, cx, cy, gz_c, yaw)
    corner_gs = []
    for (lx, ly) in ((-560.0, -560.0), (560.0, -560.0), (-560.0, 560.0), (560.0, 560.0)):
        gz = clear.ground(*f0.world(lx, ly))
        if gz is None:
            log("skip %s: no ground at a pad corner" % what)
            return (False, slide_n0)
        corner_gs.append(gz)
    if max(corner_gs) - min(corner_gs) > 200.0:
        log("skip %s: pad corners not level (range %.0f)" % (what, max(corner_gs) - min(corner_gs)))
        return (False, slide_n0)
    pad_top = max(corner_gs) + 20.0
    pad_bot = min(corner_gs) - 100.0
    f = Frame(b, cx, cy, pad_bot, yaw)
    deck_top = (pad_top - pad_bot) + TOWER_H
    # stair foot ground (stairs run -x off the pad): sets the claim box and the flight
    foot_wx, foot_wy = f.world(-560.0 - 2600.0, 0.0)
    foot_gz = clear.ground(foot_wx, foot_wy)
    if foot_gz is None:
        foot_gz = pad_top
        log("%s: no ground at the stair foot, flight height taken from the pad" % what)
    rise = (pad_bot + deck_top) - foot_gz
    run = max(8, int(math.ceil(rise / 17.0))) * 30.0
    # pool centre ahead (+x): tower face at +560, pool near edge clear of the slides' drop
    pool_cx, pool_cy = 560.0 + 2900.0 + POOL_L / 2.0, 0.0
    pool_wx, pool_wy = f.world(pool_cx, pool_cy)
    pool_gz = clear.ground(pool_wx, pool_wy)
    if pool_gz is None:
        log("skip %s: no ground at the pool centre" % what)
        return (False, slide_n0)
    if abs(pool_gz - pad_top) > 200.0:
        log("skip %s: pool ground %.0f too far from pad top %.0f" % (what, pool_gz, pad_top))
        return (False, slide_n0)
    water_z = pad_top + (POOL_WALL_H - POOL_DEPTH)
    # boxes: tower pad + stair run (axis-aligned box round the rotated footprint),
    # the pool basin, three slide corridors, the splash disc
    pad_corners = [f.world(lx, ly) for lx in (-560.0 - run, 560.0) for ly in (-560.0, 560.0)]
    pool_corners = [f.world(pool_cx + dx, pool_cy + dy)
                    for dx in (-POOL_L / 2.0 - 200.0, POOL_L / 2.0 + 200.0)
                    for dy in (-POOL_W / 2.0 - 200.0, POOL_W / 2.0 + 200.0)]
    all_c = pad_corners + pool_corners
    qx0 = min(p[0] for p in all_c) - MARGIN
    qx1 = max(p[0] for p in all_c) + MARGIN
    qy0 = min(p[1] for p in all_c) - MARGIN
    qy1 = max(p[1] for p in all_c) + MARGIN
    z_hi = pad_bot + deck_top + 480.0
    corr = []
    for ey in (-260.0, 0.0, 260.0):
        ex0, ey0 = f.world(500.0, ey)
        ex1, ey1 = f.world(pool_cx + POOL_L / 2.0, ey)
        corr.append((min(ex0, ex1) - 450.0, max(ex0, ex1) + 450.0,
                     min(ey0, ey1) - 450.0, max(ey0, ey1) + 450.0))
    if not clear.is_clear(qx0, qx1, qy0, qy1, pad_bot - 120.0, z_hi, margin=MARGIN,
                          what=what + " tower+pool"):
        return (False, slide_n0)
    for k, (cx0, cx1, cy0, cy1) in enumerate(corr):
        if not clear.is_clear(cx0, cx1, cy0, cy1, water_z - 250.0, z_hi, margin=MARGIN,
                              what="%s slide corridor %d" % (what, k)):
            return (False, slide_n0)
    # slide centrelines: entries at the deck front, sine bends apart, exits over the pool
    slides = []
    for k, (ey, bend, mk, nm) in enumerate(((-260.0, -420.0, "slide_teal", names[0]),
                                            (0.0, 60.0, "slide_coral", names[1]),
                                            (260.0, 480.0, "slide_navy", names[2]))):
        nseg = 18
        run_ln = pool_cx - 300.0
        pts = []
        for i in range(nseg + 1):
            t = i / float(nseg)
            lx = 420.0 + run_ln * t
            ly = ey + bend * math.sin(math.pi * t)
            ease = t * t * (3.0 - 2.0 * t)
            lz = (deck_top + TUBE_R + 10.0) + ((water_z - pad_bot) + TUBE_EXIT_H
                                               - (deck_top + TUBE_R + 10.0)) * ease
            pts.append((lx, ly, lz))
        slides.append((pts, mk, nm))
    # exits must be over the pool water (inside the basin, above the water sheet)
    for (pts, mk, nm) in slides:
        (lx_e, ly_e, lz_e) = pts[-1]
        wx_e, wy_e = f.world(lx_e, ly_e)
        in_pool = abs(lx_e - pool_cx) < (POOL_L / 2.0 - 120.0) and abs(ly_e - pool_cy) < (POOL_W / 2.0 - 120.0)
        if not in_pool:
            log("skip %s: slide '%s' exit at local (%.0f,%.0f) is not over the pool water" % (what, nm, lx_e, ly_e))
            return (False, slide_n0)
    # ---- build: stone pad, steel tower legs and braces, planked deck, rails with entry gaps
    f.box("tower_pad", "stone", 0.0, 0.0, 0.0, pad_top - pad_bot, 1120.0, 1120.0)
    f.box("tower_pad_cap", "granite", 0.0, 0.0, pad_top - pad_bot - 2.0, pad_top - pad_bot + 6.0, 1130.0, 1130.0)
    base = pad_top - pad_bot
    for dx in (-380.0, 380.0):
        for dy in (-380.0, 380.0):
            f.cyl("tower_leg", "steel", dx, dy, 6.0, deck_top - 10.0, 22.0)
    for frac in (0.25, 0.5, 0.75):
        zc = base + (deck_top - base - 10.0) * frac
        for sy in (-1.0, 1.0):
            f.boxc("tower_brace", "steel", 0.0, sy * 380.0, zc, 760.0, 14.0, 14.0)
        for sx in (-1.0, 1.0):
            f.boxc("tower_brace", "steel", sx * 380.0, 0.0, zc, 14.0, 760.0, 14.0)
    f.box("tower_deck", "steel", 0.0, 0.0, deck_top - 22.0, deck_top, 860.0, 860.0)
    for i in range(16):
        mat = "deck" if (i % 4) else "timber"
        f.box("deck_plank", mat, 0.0, -396.0 + i * 52.8, deck_top - 2.0, deck_top + 4.0, 860.0, 48.0)

    def rail_run(lx0, ly0, lx1, ly1):
        ln = math.hypot(lx1 - lx0, ly1 - ly0)
        if ln < 30.0:
            return
        yawr = math.degrees(math.atan2(ly1 - ly0, lx1 - lx0))
        mx, my = (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0
        for dz, th in ((108.0, 7.0), (58.0, 5.0)):
            f.boxc("deck_rail", "steel", mx, my, deck_top + 4.0 + dz, ln, th, th, yaw=yawr)
        for (qx, qy) in ((lx0, ly0), (mx, my), (lx1, ly1)):
            f.cyl("deck_rail_post", "steel", qx, qy, deck_top + 4.0, deck_top + 114.0, 3.5)

    rail_run(-430.0, -430.0, -430.0, -120.0)   # back (-x): stubs clear of the stair landing
    rail_run(-430.0, 120.0, -430.0, 430.0)
    rail_run(-430.0, -430.0, 430.0, -430.0)    # -ly side: full
    rail_run(-430.0, 430.0, 430.0, 430.0)      # +ly side: full
    rail_run(430.0, -430.0, 430.0, -330.0)     # front (+x): stubs clear of the three slide entries
    rail_run(430.0, -180.0, 430.0, -80.0)
    rail_run(430.0, 80.0, 430.0, 180.0)
    rail_run(430.0, 330.0, 430.0, 430.0)
    # launch cabin: the deck stays open to the sky; each slide keeps its own roofed entry
    # hood below with a pendant bulb, and the two point lights wash the deck and the pool
    # stair flight (walkable launch): one straight run from the ground to the deck edge
    foot_lx = stair_flight(f, -430.0, 0.0, deck_top, foot_gz - pad_bot, width=220.0)
    bump("launch cabin")
    # the three tube slides + splash dressing at each exit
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
            # buoys must float on the pool water, never on a wall or the deck
            if abs(lx_e + 200.0 * math.cos(math.radians(ang)) - pool_cx) > (POOL_L / 2.0 - 70.0):
                continue
            if abs(ly_e + 200.0 * math.sin(math.radians(ang)) - pool_cy) > (POOL_W / 2.0 - 70.0):
                continue
            f.b.ell("splash_buoy", "slide_coral" if k % 2 else "white", bx, by, water_z + 8.0,
                    22.0, 22.0, 26.0)
        bump("splash rings")
    # splash pool basin between the tower and the slide exits
    splash_pool(b, f, pool_cx, pool_cy, water_z, pool_gz - 120.0 - pad_bot, tag)
    # lifeguard chair facing the splash, planters, lanterns, name boards, lights.
    # Dressing off the pad stands on its own traced ground, never on an assumed height.
    guard_wx, guard_wy = f.world(pool_cx + POOL_L / 2.0 + 700.0, pool_cy + 700.0)
    guard_gz = clear.ground(guard_wx, guard_wy)
    if guard_gz is None:
        log("%s: no ground at the lifeguard spot, chair skipped" % what)
    else:
        lg = Frame(b, guard_wx, guard_wy, guard_gz, yaw)
        lifeguard(lg, 0.0, 0.0, 180.0, 0.0)
    for (plx, ply, ptag) in ((-800.0, -800.0, tag + "s"), (-800.0, 800.0, tag + "n"),
                             (pool_cx + POOL_L / 2.0 + 500.0, -POOL_W / 2.0 - 500.0, tag + "e")):
        pgz = clear.ground(*f.world(plx, ply))
        if pgz is None:
            log("%s: no ground at planter (%s), skipped" % (what, ptag))
        else:
            planter(f.sub(plx, ply, 0.0, z=pgz - pad_bot), 0.0, 0.0, 0.0, ptag)
    for (llx, lly) in ((pool_cx - POOL_L / 2.0 - 500.0, -POOL_W / 2.0 - 500.0),
                       (pool_cx + POOL_L / 2.0 + 500.0, POOL_W / 2.0 + 500.0)):
        lgz = clear.ground(*f.world(llx, lly))
        if lgz is None:
            log("%s: no ground at a lantern spot, skipped" % what)
        else:
            lantern(f.sub(llx, lly, 0.0, z=lgz - pad_bot), 0.0, 0.0, 0.0)
    # name boards at the stair foot on their own traced ground: two posts, a timber panel on a
    # brass shoe (shoe intersects the panel instead of butting it, so no coplanar faces),
    # lit text on both faces
    sgz = clear.ground(*f.world(foot_lx - 320.0, -320.0))
    if sgz is None:
        log("%s: no ground at the sign spot, sign skipped" % what)
    else:
        g = f.sub(foot_lx - 320.0, -320.0, 0.0, z=sgz - pad_bot)
        g.box("sign_post", "timber_dark", -190.0, 0.0, 0.0, 294.0, 10.0, 10.0)
        g.box("sign_post", "timber_dark", 190.0, 0.0, 0.0, 294.0, 10.0, 10.0)
        g.box("sign_shoe", "brass", 0.0, 0.0, 178.0, 186.0, 14.0, 366.0)
        g.box("sign_panel", "timber", 0.0, 0.0, 184.0, 294.0, 12.0, 360.0)
        g.text("sign_%s_a" % tag, "TIDAL SPIRE", -6.6, 0.0, 242.0, 20.0, (255, 238, 205), yaw=-90.0)
        g.text("sign_%s_b" % tag, "TIDAL SPIRE", 6.6, 0.0, 242.0, 20.0, (255, 238, 205), yaw=90.0)
    f.light("cabin_light_%s" % tag, 0.0, 0.0, deck_top + 240.0, 320.0, 1200.0)
    wx_s, wy_s = f.world(pool_cx, pool_cy)
    f.b.light("splash_light_%s" % tag, wx_s, wy_s, water_z + 260.0, 280.0, 1100.0)
    # claim the whole footprint so later pieces keep clear
    clear.claim(qx0, qx1, qy0, qy1, pad_bot - 120.0, z_hi)
    for (cx0, cx1, cy0, cy1) in corr:
        clear.claim(cx0, cx1, cy0, cy1, water_z - 250.0, z_hi)
    log("%s: built with slides %s; deck %.0f cm over the pad, stairs to the deck" % (
        what, " and ".join("'%s'" % nm for (_, _, nm) in slides), TOWER_H))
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
    names = ["TIDAL PLUNGE", "CORAL DROP", "REEF RUN"]
    blocks = DP.theme_blocks("resort")
    log("district 'resort': %d blocks: %s" % (len(blocks), ", ".join(sorted(blocks))))
    spots = gen_spots(clear, blocks)
    log("%d candidate lagoon-apartment spots" % len(spots))
    if not spots:
        log("no buildable spot in the resort blocks: nothing built")
        return
    batch = Batch()
    made, slide_n = 0, 0
    for (cx, cy, yaw, block, _r) in spots:
        if made >= 1:
            break
        tag = "spire1"
        local = Batch()
        before = len(RIDES)
        try:
            ok, slide_n = build_tower(local, clear, cx, cy, yaw, block, tag, list(names), slide_n)
        except Exception as e:  # noqa: BLE001
            log("FAILED %s: %s\n%s" % (tag, e, traceback.format_exc()[-1500:]))
            SKIPPED.append("tower %s (error)" % tag)
            for a in ea.get_all_level_actors():
                if a.get_actor_label().startswith(P + "ride_"):
                    ea.destroy_actor(a)
            del RIDES[before:]
            continue
        if not ok:
            del RIDES[before:]
            continue
        batch.merge(local)
        made += 1
    batch.flush()
    try:
        write_rides()
    except Exception as e:  # noqa: BLE001
        log("FAILED writing ride json: %s\n%s" % (e, traceback.format_exc()[-1500:]))
        SKIPPED.append("ride json (error)")
    log("placed: " + (", ".join("%s %d" % (k, v) for k, v in sorted(COUNT.items())) or "none"))
    log("towers built: %d of 1; slides: %d; ride jsons: %d" % (made, len(RIDES), len(RIDES)))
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
