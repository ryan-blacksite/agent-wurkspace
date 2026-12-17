"""707 par_lagoon_slides (label prefix plgnx_, folder City/Paradise/LagoonSlides).

Ryan's request, word for word: "Lagoon slide platforms (rideable): a tall timber platform at a lagoon edge
with two tube slides into the water, a ladder, a lifeguard chair".

SWARM.md job table row 707, word for word: "Lagoon slide platforms (rideable): a tall timber platform at a
lagoon edge with two tube slides into the water, a ladder, a lifeguard chair | plgnx_ |
City/Paradise/LagoonSlides | | open".

Governing section (SWARM.md, "Passes on 630-661 and paradise layer 5 (670-716, Dec 13): add-only"), where it
binds this job: additions only, your own prefix and folder, city_clear.Clearance before every piece, stand on
clear.ground(x, y), skip and log where that finds nothing, invented names, no people, no real brands, no browns
on furniture, never Ryan's tower, clear of every earlier job's pieces. The rideable ones (702 snorkel reef, 707
lagoon slides) must be usable: water the user can swim in, a slide with a walkable launch. Anything in the bay
stays clear of every boat lane. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by
another AI family). No final pass.

What it builds and where (found at run time, nothing guessed in advance): up to three timber slide platforms on
clear dry ground at the edges of the Lagoon Resort lagoons (ring 3 resort blocks E-K x S9-S10, job 198's
lagoon_pool water found at run time by its rsrx_/amenity water instances; the platform never stands on water or
inside another job's structure, and a spot with no dry lagoon edge is skipped and logged). Each platform is a
weathered-grey timber tower about 8 m tall with a railed launch deck, a roofed launch hood with two tube entries,
a walkable stair flight plus a ship's ladder to the deck (the walkable launch), and two enclosed tube slides
(teal and coral) that curve apart off the deck and drop into the lagoon, each on steel trestles with ring joints,
an entry hood and an exit about 70 cm over the water. Each platform also gets a lifeguard chair facing the splash
zone, a floating buoy arc and foam patch at the exits, planters, a lantern post, a lit name board with an
invented name, and two warm point lights (no shadows). Ride handover (job 290, the way par_lazy_rivers.py does
it): per slide a centreline json in unreal/Content/Rides/plgnx_ride_<n>.json (points in cm along the middle of
the tube, tube width, top and exit points) and an actor labelled plgnx_ride_<n> tagged WurkRide at the slide top.

Safety: the ONLY actors ever destroyed are plgnx_ from a previous run of this script. Nothing existing is moved,
hidden, re-materialled or deleted; nothing is hidden by this job. Every material path reused is checked to exist
under unreal/Content/ on this branch before anything is destroyed. No engine-cube look: planked timber decks,
ringed tube joints, railed stairs, coping-ringed planters, fabric cushions.

Run in the live editor (PC session only):  py "Scripts/par_lagoon_slides.py"
Log: par_lagoon_slides.txt next to this script. Never saves. Safe to re-run (destroys only plgnx_* first).
Units are centimetres, z is up.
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

P = "plgnx_"
FOLDER = "City/Paradise/LagoonSlides"
RIDES_DIR = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides"))
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first (each path checked under unreal/Content/ on this branch).
# A key with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "timber": ["/Game/Bay/MI_Bay_Boardwalk"],
    "timber_dark": ["/Game/City/StreetLife/MI_Lifex_BarkDark"],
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
    "slide_coral": [SF + "MI_SF_AwningRed", LX + "M_Lifex_FruitRed"],
    "navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_AwningTeal"],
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

WATER_PREFIXES = ("rsrx_", "amrsx_", "amwpx_", "amcpx_")
NO_SHADOW = ("water", "foam", "bulb", "glow", "glass", "uplight")

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

MARGIN = 50.0
PLAT_H = 780.0           # launch deck top over the pad top
TUBE_R = 65.0            # slide tube radius
TUBE_EXIT_H = 70.0       # tube centre over the water at the exit
INSET = 1200.0           # every footprint stays this far inside its block line

LOG = []
COUNT = {}
SKIPPED = []
RIDES = []               # (ride label, json dict) written at the end of a successful run
WATER_PTS = []           # lagoon water instance centres (x, y) found at run time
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
    """A local frame: lx forward (+x toward the water), ly left, z up from oz."""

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


def discover_lagoon_water():
    """Instance centres of lagoon/pool water built by the resort and amenity jobs, so platforms go at a real
    lagoon edge. Read-only; an empty level means no platform is built (logged)."""
    pts = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(WATER_PREFIXES) or "water" not in label.lower():
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            try:
                n = c.get_instance_count()
            except Exception:  # noqa: BLE001
                continue
            for i in range(n):
                try:
                    p = c.get_instance_transform(i, True).transform_location(unreal.Vector(0.0, 0.0, 0.0))
                except Exception:  # noqa: BLE001
                    continue
                pts.append((p.x, p.y))
    if len(pts) > 500:
        step = int(math.ceil(len(pts) / 500.0))
        pts = pts[::step]
    WATER_PTS.extend(pts)
    log("lagoon water found in level: %d instance centres%s" % (
        len(WATER_PTS), " (platforms go at the nearest lagoon edge)" if pts else "; none, nothing builds"))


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


def nearest_water(x, y):
    best, best_d = None, 1e18
    for (px, py) in WATER_PTS:
        d = math.hypot(x - px, y - py)
        if d < best_d:
            best, best_d = (px, py), d
    return best, best_d


def gen_spots(clear, blocks):
    """Candidate platform centres on a lattice inside the resort blocks, ranked nearest a lagoon edge first.
    A candidate must stand on dry traced ground (never on water) at roughly the lagoon terrace height, and its
    whole footprint (platform + stair run behind, slide corridors ahead) must fit inside the block with INSET
    to spare, so nothing lands on a street or a neighbour's lot."""
    rng = random.Random(OP.seed("par_lagoon_slides-spots"))
    spots = []
    for block in blocks:
        x0, x1, y0, y1 = OP.block(block)
        cx = x0 + INSET + 900.0
        while cx <= x1 - INSET - 900.0:
            cy = y0 + INSET + 900.0
            while cy <= y1 - INSET - 900.0:
                if RWK.rw_keepout(cx, cy):
                    cy += 900.0
                    continue
                gz = clear.ground(cx, cy)
                if gz is None:
                    cy += 900.0
                    continue
                nb, d = nearest_water(cx, cy)
                if nb is None or not 900.0 <= d <= 4200.0:
                    cy += 900.0
                    continue
                _, hit_label = trace_hit(cx, cy)
                if "water" in hit_label.lower():
                    cy += 900.0
                    continue
                wz = clear.ground(nb[0], nb[1])
                if wz is None or abs(gz - wz) > 300.0:
                    cy += 900.0
                    continue
                yaw = math.degrees(math.atan2(nb[1] - cy, nb[0] - cx))
                r = math.radians(yaw)
                ca, sa = abs(math.cos(r)), abs(math.sin(r))
                hx = 3900.0 * ca + 1200.0 * sa
                hy = 3900.0 * sa + 1200.0 * ca
                if cx - hx < x0 + INSET or cx + hx > x1 - INSET \
                        or cy - hy < y0 + INSET or cy + hy > y1 - INSET:
                    cy += 900.0
                    continue
                spots.append((cx, cy, yaw, block, d, rng.random(), wz))
                cy += 900.0
            cx += 900.0
    spots.sort(key=lambda s: (s[4], s[5]))
    return spots


# ------------------------------------------------------------------ builders
def stair_flight(f, top_lx, side_ly, deck_top, foot_gz, width=170.0):
    """A walkable straight stair from the traced ground up to the deck edge: treads, stringers, support
    posts to the traced ground, an outer handrail with posts. Returns the foot lx (for the claim box)."""
    rise = deck_top - foot_gz
    n = max(8, int(math.ceil(rise / 17.0)))
    tread = 30.0
    run = n * tread
    top_edge = top_lx
    for i in range(n):
        top_z = deck_top - (i + 1) * (rise / n)
        f.box("stair_tread", "timber", top_edge - (i + 0.5) * tread, side_ly,
              top_z - 11.0, top_z, tread + 2.0, width)
    mid_lx = top_edge - run / 2.0
    pitch_s = math.degrees(math.atan2(rise, run))
    for sy in (-1.0, 1.0):
        f.boxc("stair_stringer", "timber_dark", mid_lx, side_ly + sy * (width / 2.0 - 14.0),
               (deck_top + foot_gz) / 2.0 - 28.0, math.hypot(run, rise) + 60.0, 12.0, 30.0, pitch=pitch_s)
    for frac in (0.2, 0.5, 0.8):
        lx_p = top_edge - frac * run
        top_p = deck_top - frac * rise - 18.0
        for sy in (-1.0, 1.0):
            wx, wy = f.world(lx_p, side_ly + sy * (width / 2.0 - 14.0))
            gz = _ground(wx, wy)
            if gz is None:
                continue
            f.cyl("stair_post", "timber_dark", lx_p, side_ly + sy * (width / 2.0 - 14.0),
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


_CLEAR = [None]


def _ground(x, y):
    return _CLEAR[0].ground(x, y)


def lifeguard(f, lx, ly, face_yaw, base_z):
    """A tall lifeguard chair facing face_yaw: splayed white legs, high seat with a navy cushion, a back rest,
    a small canopy roof and a red rescue board on the side."""
    gf = f.sub(lx, ly, face_yaw, z=base_z)
    for sx, sy in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):
        gf.box("guard_leg", "white", sx * 62.0, sy * 48.0, 0.0, 258.0, 11.0, 11.0)
    gf.box("guard_floor", "white", 0.0, 0.0, 258.0, 270.0, 210.0, 160.0)
    gf.box("guard_back", "white", -100.0, 0.0, 270.0, 412.0, 11.0, 160.0)
    gf.box("guard_seat", "navy", -58.0, 0.0, 296.0, 312.0, 58.0, 118.0)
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
    """A black lantern post with a warm emissive globe and cap (light comes from the platform point lights)."""
    gf = f.sub(lx, ly, 0.0, z=base_z)
    gf.cyl("lantern_base", "black", 0.0, 0.0, 0.0, 2.5, 12.0)
    gf.cyl("lantern_post", "black", 0.0, 0.0, 2.5, 210.0, 2.6)
    gf.cyl("lantern_collar", "steel", 0.0, 0.0, 204.0, 208.0, 4.0)
    gf.cyl("lantern_globe", "bulb", 0.0, 0.0, 210.0, 226.0, 5.5)
    gf.cyl("lantern_cap", "black", 0.0, 0.0, 226.0, 227.5, 5.0)
    bump("lanterns")


def tube_slide(f, pts, mk, name, slide_n, deck_top):
    """An enclosed tube slide along local centreline pts [(lx, ly, lz)...]: overlapping tube segments, ring
    joints every fourth joint, steel trestle posts to the traced ground at thirds, an entry hood at the top
    and an open exit at the water end. deck_top is the launch deck top in the same local z. Queues the
    job-290 ride handover."""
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
    # trestle supports at the thirds, down to whatever the trace finds (deck, sand or basin floor)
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
    f.cyl("hood_post", "timber_dark", ex0 - 160.0, ey0 - 110.0, deck_top + 4.0, ez0 + 300.0, 7.0)
    f.cyl("hood_post", "timber_dark", ex0 - 160.0, ey0 + 110.0, deck_top + 4.0, ez0 + 300.0, 7.0)
    f.box("hood_roof", "timber", ex0 - 70.0, ey0, ez0 + 300.0, ez0 + 314.0, 300.0, 320.0)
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
                  {"job": "par_lagoon_slides", "ride": "%sride_%d" % (P, slide_n),
                   "prefix": P, "n": slide_n, "kind": "slide", "type": "slide", "name": name,
                   "width": 2.0 * TUBE_R, "width_cm": 2.0 * TUBE_R,
                   "top": ride_pts[0], "exit": ride_pts[-1], "points": ride_pts}))
    ride_mark("ride_%d" % slide_n, top_w[0], top_w[1], top_w[2])
    bump("slides")
    log("slide '%s': tube %.0f cm run, entry (%.0f,%.0f) exit over water (%.0f,%.0f)" % (
        name, run_ln, top_w[0], top_w[1], wx_e, wy_e))


def build_platform(b, clear, cx, cy, yaw, block, wz, tag, names, slide_n0):
    """One slide platform at (cx, cy) facing the water (local +x). Returns (True, slides built)."""
    what = "slide platform %s on %s at (%.0f,%.0f)" % (tag, block, cx, cy)
    gz_c = clear.ground(cx, cy)
    if gz_c is None:
        log("skip %s: no ground at the centre" % what)
        return (False, slide_n0)
    # pad corners: the pad top sets every height on the platform
    f0 = Frame(b, cx, cy, gz_c, yaw)
    corner_gs = []
    for (lx, ly) in ((-520.0, -520.0), (520.0, -520.0), (-520.0, 520.0), (520.0, 520.0)):
        gz = clear.ground(*f0.world(lx, ly))
        if gz is None:
            log("skip %s: no ground at a pad corner" % what)
            return (False, slide_n0)
        corner_gs.append(gz)
    pad_top = max(corner_gs) + 20.0
    pad_bot = min(corner_gs) - 100.0
    f = Frame(b, cx, cy, pad_bot, yaw)
    deck_top = (pad_top - pad_bot) + PLAT_H
    deck_bot = deck_top - 22.0
    # stair foot ground (stairs run -x off the pad): sets the claim box and the flight
    foot_wx, foot_wy = f.world(-520.0 - 1500.0, 0.0)
    foot_gz = clear.ground(foot_wx, foot_wy)
    if foot_gz is None:
        foot_gz = pad_top
        log("%s: no ground at the stair foot, flight height taken from the pad" % what)
    rise = (pad_bot + deck_top) - foot_gz
    run = max(8, int(math.ceil(rise / 17.0))) * 30.0
    # boxes: platform + stair run (axis-aligned box round the rotated footprint),
    # both slide corridors, the splash disc
    pad_corners = [f.world(lx, ly) for lx in (-900.0 - run, 900.0) for ly in (-900.0, 900.0)]
    qx0 = min(p[0] for p in pad_corners) - MARGIN
    qx1 = max(p[0] for p in pad_corners) + MARGIN
    qy0 = min(p[1] for p in pad_corners) - MARGIN
    qy1 = max(p[1] for p in pad_corners) + MARGIN
    z_hi = pad_bot + deck_top + 450.0
    corr = []
    for ey in (-150.0, 150.0):
        ex0, ey0 = f.world(380.0, ey)
        ex1, ey1 = f.world(380.0 + 3400.0, ey)
        corr.append((min(ex0, ex1) - 450.0, max(ex0, ex1) + 450.0,
                     min(ey0, ey1) - 450.0, max(ey0, ey1) + 450.0))
    if not clear.is_clear(qx0, qx1, qy0, qy1, pad_bot - 120.0, z_hi, margin=MARGIN, what=what + " pad"):
        return (False, slide_n0)
    for k, (cx0, cx1, cy0, cy1) in enumerate(corr):
        if not clear.is_clear(cx0, cx1, cy0, cy1, wz + 60.0, z_hi, margin=MARGIN,
                              what="%s slide corridor %d" % (what, k)):
            return (False, slide_n0)
    # slide centrelines: entries off the deck front, sine bends apart, exits over the water
    slides = []
    for k, (ey, bend, mk, nm) in enumerate(((-150.0, -320.0, "slide_teal", names[0]),
                                           (150.0, 320.0, "slide_coral", names[1]))):
        nseg = 16
        run_ln = 3100.0
        pts = []
        for i in range(nseg + 1):
            t = i / float(nseg)
            lx = 380.0 + run_ln * t
            ly = ey + bend * math.sin(math.pi * t)
            ease = t * t * (3.0 - 2.0 * t)
            lz = (deck_top + TUBE_R + 10.0) + ((wz - pad_bot) + TUBE_EXIT_H - (deck_top + TUBE_R + 10.0)) * ease
            pts.append((lx, ly, lz))
        slides.append((pts, mk, nm))
    # exits must be over water: traced ground near lagoon level and a water hit under each exit
    for (pts, mk, nm) in slides:
        (lx_e, ly_e, lz_e) = pts[-1]
        wx_e, wy_e = f.world(lx_e, ly_e)
        gz_e = clear.ground(wx_e, wy_e)
        _, hit_label = trace_hit(wx_e, wy_e)
        if gz_e is None or abs(gz_e - wz) > 80.0 or "water" not in hit_label.lower():
            log("skip %s: slide '%s' exit at (%.0f,%.0f) is not over lagoon water "
                "(ground %s, hit '%s')" % (what, nm, wx_e, wy_e,
                                           "none" if gz_e is None else "%.0f" % gz_e, hit_label))
            return (False, slide_n0)
    # ---- build: stone pad, timber posts and braces, planked deck, rails with entry gaps
    f.box("plat_pad", "stone", 0.0, 0.0, 0.0, pad_top - pad_bot, 1040.0, 1040.0)
    f.box("plat_pad_cap", "granite", 0.0, 0.0, pad_top - pad_bot, pad_top - pad_bot + 6.0, 1050.0, 1050.0)
    base = pad_top - pad_bot
    for dx in (-330.0, 330.0):
        for dy in (-330.0, 330.0):
            f.cyl("tower_post", "timber_dark", dx, dy, 6.0, deck_top - 10.0, 18.0)
    for zc in (base + 300.0, base + 560.0):
        for sy in (-1.0, 1.0):
            f.boxc("tower_brace", "timber_dark", 0.0, sy * 330.0, zc, 660.0, 14.0, 14.0)
        for sx in (-1.0, 1.0):
            f.boxc("tower_brace", "timber_dark", sx * 330.0, 0.0, zc, 14.0, 660.0, 14.0)
    f.box("tower_deck", "timber_dark", 0.0, 0.0, deck_bot, deck_top, 780.0, 780.0)
    for i in range(15):
        mat = "timber" if (i % 4) else "timber_dark"
        f.box("deck_plank", mat, 0.0, -364.0 + i * 52.0, deck_top, deck_top + 4.0, 780.0, 48.0)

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

    rail_run(-390.0, -390.0, -390.0, -160.0)      # back (-x): stubs clear of the stair landing
    rail_run(-390.0, 160.0, -390.0, 390.0)
    rail_run(-390.0, -390.0, 390.0, -390.0)       # -ly side: full
    rail_run(-390.0, 390.0, 150.0, 390.0)         # +ly side: gap 150..390 where the ladder lands
    rail_run(390.0, -390.0, 390.0, -260.0)        # front (+x): stubs clear of the two slide entries
    rail_run(390.0, -40.0, 390.0, 40.0)
    rail_run(390.0, 260.0, 390.0, 390.0)
    # stair flight (walkable launch) + ship's ladder up the +ly face through the rail gap
    foot_lx = stair_flight(f, -390.0, 0.0, deck_top, foot_gz - pad_bot)
    for lx_r in (180.0, 360.0):
        f.cyl("ladder_rail", "steel", lx_r, 390.0, base + 6.0, deck_top + 105.0, 4.0)
    z = base + 40.0
    while z < deck_top - 10.0:
        f.boxc("ladder_rung", "steel", 270.0, 390.0, z, 186.0, 6.0, 6.0)
        z += 28.0
    bump("ladders")
    # the two tube slides + splash dressing at each exit
    slide_n = slide_n0
    for (pts, mk, nm) in slides:
        slide_n += 1
        tube_slide(f, pts, mk, nm, slide_n, deck_top)
        (lx_e, ly_e, lz_e) = pts[-1]
        wx_e, wy_e = f.world(lx_e, ly_e)
        f.b.ell("splash_foam", "white", wx_e, wy_e, wz + 3.0, 150.0, 120.0, 2.5)
        for k, ang in enumerate((200.0, 250.0, 290.0, 340.0)):
            bx = wx_e + 260.0 * math.cos(math.radians(ang))
            by = wy_e + 260.0 * math.sin(math.radians(ang))
            f.b.ell("splash_buoy", "slide_coral" if k % 2 else "white", bx, by, wz + 8.0, 22.0, 22.0, 26.0)
        bump("splash rings")
    # lifeguard chair facing the splash, planters, lantern, name boards, lights.
    # Dressing off the pad stands on its own traced ground, never on an assumed height.
    guard_wx, guard_wy = f.world(-700.0, 560.0)
    guard_gz = clear.ground(guard_wx, guard_wy)
    if guard_gz is None:
        log("%s: no ground at the lifeguard spot, chair skipped" % what)
    else:
        lg = Frame(b, guard_wx, guard_wy, guard_gz, yaw)
        lifeguard(lg, 0.0, 0.0, 0.0, 0.0)
    for (plx, ply, ptag) in ((-700.0, -560.0, tag + "s"), (560.0, -560.0, tag + "n")):
        pgz = clear.ground(*f.world(plx, ply))
        if pgz is None:
            log("%s: no ground at planter (%s), skipped" % (what, ptag))
        else:
            planter(f.sub(plx, ply, 0.0, z=pgz - pad_bot), 0.0, 0.0, 0.0, ptag)
    lgz = clear.ground(*f.world(700.0, 560.0))
    if lgz is None:
        log("%s: no ground at the lantern spot, skipped" % what)
    else:
        lantern(f.sub(700.0, 560.0, 0.0, z=lgz - pad_bot), 0.0, 0.0, 0.0)
    # name boards at the stair foot on their own traced ground: two posts, a timber panel on a
    # brass shoe (shoe intersects the panel instead of butting it, so no coplanar faces),
    # lit text on both faces
    sgz = clear.ground(*f.world(foot_lx - 120.0, -300.0))
    if sgz is None:
        log("%s: no ground at the sign spot, sign skipped" % what)
    else:
        g = f.sub(foot_lx - 120.0, -300.0, 0.0, z=sgz - pad_bot)
        g.box("sign_post", "timber_dark", -190.0, 0.0, 0.0, 294.0, 10.0, 10.0)
        g.box("sign_post", "timber_dark", 190.0, 0.0, 0.0, 294.0, 10.0, 10.0)
        g.box("sign_shoe", "brass", 0.0, 0.0, 178.0, 186.0, 14.0, 366.0)
        g.box("sign_panel", "timber", 0.0, 0.0, 184.0, 294.0, 12.0, 360.0)
        g.text("sign_%s_a" % tag, "LAGOON SLIDES", -6.6, 0.0, 242.0, 20.0, (255, 238, 205), yaw=-90.0)
        g.text("sign_%s_b" % tag, "LAGOON SLIDES", 6.6, 0.0, 242.0, 20.0, (255, 238, 205), yaw=90.0)
    f.light("hood_light_%s" % tag, 340.0, 0.0, deck_top + 240.0, 320.0, 1100.0)
    wx_s, wy_s = f.world(3400.0, 0.0)
    f.b.light("splash_light_%s" % tag, wx_s, wy_s, wz + 260.0, 280.0, 1000.0)
    # claim the whole footprint so later platforms keep clear
    clear.claim(qx0, qx1, qy0, qy1, pad_bot - 120.0, z_hi)
    for (cx0, cx1, cy0, cy1) in corr:
        clear.claim(cx0, cx1, cy0, cy1, wz - 150.0, z_hi)
    log("%s: built with slides %s; deck %.0f cm over the pad, stairs + ladder to the deck" % (
        what, " and ".join("'%s'" % nm for (_, _, nm) in slides), PLAT_H))
    return (True, slide_n)


def write_rides():
    """Write the slide centrelines for job 290's ride system (the rideable handover for these slides)."""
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
    discover_lagoon_water()
    names = ["TIDAL PLUNGE", "CORAL DROP", "PALM DIVE", "LAGOON LOOP", "REEF RUN", "SALT SPRAY"]
    if not WATER_PTS:
        log("no lagoon water in the level: platforms need a lagoon edge, nothing built")
        return
    blocks = DP.theme_blocks("resort")
    log("district 'resort': %d blocks: %s" % (len(blocks), ", ".join(sorted(blocks))))
    spots = gen_spots(clear, blocks)
    log("%d candidate lagoon-edge spots ranked nearest the water first" % len(spots))
    batch = Batch()
    made, slide_n = 0, 0
    rng = random.Random(OP.seed("par_lagoon_slides-names"))
    for (cx, cy, yaw, block, _d, _r, wz) in spots:
        if made >= 3:
            break
        tag = "lagoon%d" % (made + 1)
        pair = [names.pop() if names else "SLIDE A", names.pop() if names else "SLIDE B"]
        rng.shuffle(pair)
        local = Batch()
        before = len(RIDES)
        try:
            ok, slide_n = build_platform(local, clear, cx, cy, yaw, block, wz, tag, pair, slide_n)
        except Exception as e:  # noqa: BLE001
            log("FAILED %s: %s\n%s" % (tag, e, traceback.format_exc()[-1500:]))
            SKIPPED.append("platform %s (error)" % tag)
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
        made += 1
    batch.flush()
    try:
        write_rides()
    except Exception as e:  # noqa: BLE001
        log("FAILED writing ride json: %s\n%s" % (e, traceback.format_exc()[-1500:]))
        SKIPPED.append("ride json (error)")
    log("placed: " + (", ".join("%s %d" % (k, v) for k, v in sorted(COUNT.items())) or "none"))
    log("platforms built: %d of up to 3; slides: %d; ride jsons: %d" % (made, len(RIDES), len(RIDES)))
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
