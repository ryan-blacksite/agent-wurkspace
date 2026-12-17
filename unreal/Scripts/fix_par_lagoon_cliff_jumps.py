"""1042 par_lagoon_cliff_jumps (label prefix plcjx_, folder City/Paradise/CliffJumps).

Ryan's request, word for word: "Lagoon cliff jumps (rideable): rock ledges over a deep lagoon the user can
jump from, with a beach and snack hut".

SWARM.md job table row 1042, word for word: "| 1042 | `par_lagoon_cliff_jumps` | Lagoon cliff jumps
(rideable): rock ledges over a deep lagoon the user can jump from, with a beach and snack hut | `plcjx_` |
`City/Paradise/CliffJumps` |  | open |".

Governing section (SWARM.md paradise layer: add-only): additions only, your own prefix and folder,
city_clear.Clearance before every piece, stand on clear.ground(x, y), skip and log where that finds nothing,
invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every earlier
job's pieces. The rideable ones must be usable: water the user can swim in, a walkable launch to each ledge
(the ladders plus the beach path up). Anything in the bay stays clear of every boat lane. Every RULES.md pass
holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family). No final pass.

What it builds and where (found at run time, nothing guessed in advance): up to two cliff-jump coves on clear
dry ground at the edges of the Lagoon Resort lagoons (ring 3 resort blocks, job 198's lagoon_pool water found
at run time by its rsrx_/amrsx_ water instances; the rock never stands on another job's structure, and a spot
with no dry lagoon edge is skipped and logged). Each cove is three rock ledges at different heights (about
3.2 m, 5.6 m and 8 m over the water) jutting over a deep lagoon spot, each a stacked-stone rock stack with a
flat stone cap, steel rails behind the lip, and a steel ladder up its back face; a sand beach beside the rock;
a timber snack hut with a counter, stools, an awning and a lit name board; a lifeguard chair facing the splash
zone; a floating buoy arc and foam patch under each lip; planters, a lantern post, and two warm point lights
(no shadows). Ride handover (job 290, the way par_lagoon_slides.py does it): per ledge a centreline json in
unreal/Content/Rides/plcjx_ride_<n>.json (lip point, one mid-air point, splash point, ledge width, top and
splash points) and an actor labelled plcjx_ride_<n> tagged WurkRide at the ledge lip.

Safety: the ONLY actors ever destroyed are plcjx_ from a previous run of this script. Nothing existing is moved,
hidden, re-materialled or deleted; nothing is hidden by this job. Every material path reused is checked to exist
under unreal/Content/ on this branch before anything is destroyed. No engine-cube look: stacked rock, planked
timber, ringed planters, fabric cushions.

Run in the live editor (PC session only):  py "Scripts/par_lagoon_cliff_jumps.py"
Log: par_lagoon_cliff_jumps.txt next to this script. Never saves. Safe to re-run (destroys only plcjx_* first).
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

P = "plcjx_"
FOLDER = "City/Paradise/CliffJumps"
RIDES_DIR = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides"))
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first (each path checked under unreal/Content/ on this branch).
# A key with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "timber": ["/Game/Bay/MI_Bay_Boardwalk"],
    "timber_dark": [LX + "M_Lifex_BarkDark"],
    "stone": [SF + "MI_SF_Stone", SF + "MI_SF_StoneLight"],
    "stone_white": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "sand": ["/Game/Bay/M_Bay_Sand", SF + "MI_SF_Sand"],
    "white": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", SF + "MI_SF_Stone"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "black_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "glass": [SF + "MI_SF_Glass"],
    "navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_AwningTeal"],
    "cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "aqua": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_FruitGreen"],
    "coral": [SF + "MI_SF_AwningRed", LX + "M_Lifex_FruitRed"],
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
LEDGE_H = (320.0, 560.0, 800.0)   # ledge tops over the lagoon water (3.2 m, 5.6 m, 8 m)
LEDGE_W = 420.0                    # ledge slab width across the jump direction
LEDGE_D = 380.0                    # ledge slab depth
INSET = 1200.0                     # every footprint stays this far inside its block line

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
        log("instanced %d pieces in %d actors; %d signs; %d lights" % (
            n, len(self.q), len(self.texts), len(self.lights)))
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
    """The WurkRide actor for job 290 at a ledge lip: found by label too."""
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
    """A local frame: lx forward (+lx toward the water), ly left, z up from oz."""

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
    """Instance centres of lagoon/pool water built by the resort and amenity jobs, so coves go at a real
    lagoon edge. Read-only; an empty level means no cove is built (logged)."""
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
        len(WATER_PTS), " (coves go at the nearest lagoon edge)" if pts else "; none, nothing builds"))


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
    """Candidate cove centres on a lattice inside the resort blocks, ranked nearest a lagoon edge first.
    A candidate must stand on dry traced ground (never on water) at roughly the lagoon terrace height, and
    its whole footprint (rock line + beach + hut behind, splash discs ahead) must fit inside the block with
    INSET to spare, so nothing lands on a street or a neighbour's lot."""
    rng = random.Random(OP.seed("par_lagoon_cliff_jumps-spots"))
    spots = []
    for block in blocks:
        x0, x1, y0, y1 = OP.block(block)
        cx = x0 + INSET + 2600.0
        while cx <= x1 - INSET - 2600.0:
            cy = y0 + INSET + 2600.0
            while cy <= y1 - INSET - 2600.0:
                if RWK.rw_keepout(cx, cy):
                    cy += 1300.0
                    continue
                gz = clear.ground(cx, cy)
                if gz is None:
                    cy += 1300.0
                    continue
                nb, d = nearest_water(cx, cy)
                if nb is None or not 1800.0 <= d <= 5200.0:
                    cy += 1300.0
                    continue
                _, hit_label = trace_hit(cx, cy)
                if "water" in hit_label.lower():
                    cy += 1300.0
                    continue
                wz = clear.ground(nb[0], nb[1])
                if wz is None or abs(gz - wz) > 300.0:
                    cy += 1300.0
                    continue
                yaw = math.degrees(math.atan2(nb[1] - cy, nb[0] - cx))
                r = math.radians(yaw)
                ca, sa = abs(math.cos(r)), abs(math.sin(r))
                # footprint: hut 2600 behind, splash 1500 past the rock line ahead, 1700 each side
                hx = (d + 1500.0) * ca + 1700.0 * sa + 2600.0 * ca
                hy = (d + 1500.0) * sa + 1700.0 * ca + 2600.0 * sa
                if cx - hx < x0 + INSET or cx + hx > x1 - INSET \
                        or cy - hy < y0 + INSET or cy + hy > y1 - INSET:
                    cy += 1300.0
                    continue
                spots.append((cx, cy, yaw, block, d, rng.random(), wz))
                cy += 1300.0
            cx += 1300.0
    spots.sort(key=lambda s: (s[4], s[5]))
    return spots


# ------------------------------------------------------------------ builders
_CLEAR = [None]


def _ground(x, y):
    return _CLEAR[0].ground(x, y)


def ladder(f, lx, ly, face_yaw, base_z, h, stand_off=0.0):
    """A steel ladder h cm tall up a rock face: two rails, rungs every 28 cm, foot discs where it
    stands. base_z is the ladder foot in the caller's frame (relative to f.oz)."""
    gf = f.sub(lx, ly, face_yaw, z=base_z)
    for sy in (-24.0, 24.0):
        gf.cyl("ladder_rail", "steel", stand_off, sy, 0.0, h + 105.0, 4.0)
    z = 30.0
    while z < h - 10.0:
        gf.boxc("ladder_rung", "steel", stand_off, 0.0, z, 6.0, 54.0, 6.0)
        z += 28.0
    for sy in (-24.0, 24.0):
        gf.cyl("ladder_foot", "black_metal", stand_off, sy, -1.5, 1.5, 9.0)
    bump("ladders")


def lifeguard(f, lx, ly, face_yaw, base_z):
    """A tall lifeguard chair facing face_yaw: splayed white legs, high seat with a navy cushion, a back
    rest, a small canopy roof and a coral rescue board on the side."""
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
    gf.box("guard_board", "coral", 58.0, -38.0, 120.0, 240.0, 7.0, 44.0)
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
    """A black lantern post with a warm emissive globe and cap (light comes from the cove point lights)."""
    gf = f.sub(lx, ly, 0.0, z=base_z)
    gf.cyl("lantern_base", "black", 0.0, 0.0, 0.0, 2.5, 12.0)
    gf.cyl("lantern_post", "black", 0.0, 0.0, 2.5, 210.0, 2.6)
    gf.cyl("lantern_collar", "steel", 0.0, 0.0, 204.0, 208.0, 4.0)
    gf.cyl("lantern_globe", "bulb", 0.0, 0.0, 210.0, 226.0, 5.5)
    gf.cyl("lantern_cap", "black", 0.0, 0.0, 226.0, 227.5, 5.0)
    bump("lanterns")


def rock_ledge(f, rl_x, rl_y, top_over_water, wz_rel, name, jump_n):
    """One rock stack with a flat jump ledge: stacked stone boxes stepping back as they rise, boulder
    ellipsoids round the waterline base, a granite-capped slab on top with the lip overhanging the water,
    steel rails behind the lip (open at the lip), and a ladder up the back face. Queues the job-290 ride
    handover for the jump from the lip to the splash below."""
    base = wz_rel - 150.0          # rock starts under the water so it reads as rising out of the lagoon
    top = wz_rel + top_over_water
    # stacked stone courses: each narrower and stepped back (-x) as they rise
    courses = [(980.0, 860.0, 220.0), (800.0, 700.0, 200.0), (640.0, 560.0, 190.0), (500.0, 450.0, 180.0)]
    z = base
    step = 0.0
    for (sx, sy, sh) in courses:
        if z >= top - 60.0:
            break
        hh = min(sh, top - 60.0 - z)
        f.box("rock_course", "stone", rl_x - step, rl_y, z, z + hh, sx, sy)
        # granite seam between courses (sits proud, never coplanar)
        f.box("rock_seam", "granite", rl_x - step, rl_y, z + hh, z + hh + 5.0, sx + 8.0, sy + 8.0)
        z += hh
        step += 55.0
        bump("rock courses")
    # boulders round the waterline base (deterministic offsets, tilted)
    for k, (dx, dy, rx, rz, tilt) in enumerate(((-320.0, -330.0, 150.0, 120.0, 12.0),
                                               (240.0, -360.0, 120.0, 100.0, -9.0),
                                               (-300.0, 330.0, 130.0, 110.0, 7.0),
                                               (300.0, 340.0, 105.0, 90.0, -14.0),
                                               (60.0, 420.0, 140.0, 95.0, 10.0))):
        f.ell("rock_boulder", "stone", rl_x + dx, rl_y + dy, wz_rel - 60.0 + (k % 2) * 40.0,
              rx, rx * 0.85, rz, yaw=tilt)
        bump("rock boulders")
    # ledge slab: stone with a granite cap that sits proud of the stone (no coplanar faces);
    # the lip overhangs the rock face toward the water (+x)
    lip = rl_x - step + 260.0
    f.box("ledge_slab", "stone", lip - LEDGE_D / 2.0 + 60.0, rl_y, top - 44.0, top, LEDGE_D, LEDGE_W)
    f.box("ledge_cap", "granite", lip - LEDGE_D / 2.0 + 60.0, rl_y, top, top + 6.0,
          LEDGE_D + 10.0, LEDGE_W + 10.0)
    # grip strips across the slab (proud of the cap, never coplanar)
    for gx in (-120.0, -40.0, 40.0):
        f.boxc("ledge_grip", "black_metal", lip - LEDGE_D / 2.0 + 60.0 + gx, rl_y, top + 7.5,
               14.0, LEDGE_W - 60.0, 3.0)
    # rails: back (-x) full run, both sides, all open at the lip so the jumper walks straight off
    def rail_run(lx0, ly0, lx1, ly1):
        ln = math.hypot(lx1 - lx0, ly1 - ly0)
        if ln < 30.0:
            return
        yawr = math.degrees(math.atan2(ly1 - ly0, lx1 - lx0))
        mx, my = (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0
        for dz, th in ((100.0, 7.0), (55.0, 5.0)):
            f.boxc("ledge_rail", "steel", mx, my, top + 6.0 + dz, ln, th, th, yaw=yawr)
        for (qx, qy) in ((lx0, ly0), (mx, my), (lx1, ly1)):
            f.cyl("ledge_rail_post", "steel", qx, qy, top + 6.0, top + 112.0, 3.5)

    back = lip - LEDGE_D + 60.0
    rail_run(back - 40.0, rl_y - LEDGE_W / 2.0, back - 40.0, rl_y + LEDGE_W / 2.0)
    rail_run(back - 40.0, rl_y - LEDGE_W / 2.0, lip - 120.0, rl_y - LEDGE_W / 2.0)
    rail_run(back - 40.0, rl_y + LEDGE_W / 2.0, lip - 120.0, rl_y + LEDGE_W / 2.0)
    # ladder up the back face of the rock to the slab (the walkable launch)
    ladder(f, back - 120.0, rl_y + LEDGE_W / 2.0 + 90.0, 180.0, base, (top + 6.0) - base)
    # ride handover (job 290): lip point, one mid-air point, splash point below the lip
    top_w = f.at3(lip, rl_y, top + 6.0)
    splash_w = (top_w[0] + 260.0, top_w[1], f.oz + wz_rel + 10.0)
    mid = ((top_w[0] + splash_w[0]) / 2.0, (top_w[1] + splash_w[1]) / 2.0,
           (top_w[2] + splash_w[2]) / 2.0 + top_over_water * 0.12)
    ride_pts = [[round(v, 1) for v in top_w], [round(v, 1) for v in mid],
                [round(v, 1) for v in splash_w]]
    RIDES.append(("ride_%d" % jump_n,
                  {"job": "par_lagoon_cliff_jumps", "ride": "%sride_%d" % (P, jump_n),
                   "prefix": P, "n": jump_n, "kind": "jump", "type": "jump", "name": name,
                   "width": LEDGE_W, "width_cm": LEDGE_W,
                   "top": ride_pts[0], "exit": ride_pts[-1], "points": ride_pts}))
    ride_mark("ride_%d" % jump_n, top_w[0], top_w[1], top_w[2])
    bump("jump ledges")
    log("ledge '%s': %.0f cm over the water, lip (%.0f,%.0f) splash (%.0f,%.0f)" % (
        name, top_over_water, top_w[0], top_w[1], splash_w[0], splash_w[1]))
    return splash_w


def snack_hut(f, hx, hy, base_z, tag):
    """A timber snack hut: planked floor on a stone pad, four posts, a counter with a brass foot rail,
    a back shelf with necked bottles, a plank roof with steel trim, a cream awning, three stools, a lit
    name board on two posts, and a warm pendant under the roof."""
    gf = f.sub(hx, hy, 0.0, z=base_z)
    gf.box("hut_pad", "stone", 0.0, 0.0, 0.0, 24.0, 640.0, 520.0)
    gf.box("hut_pad_cap", "granite", 0.0, 0.0, 24.0, 30.0, 650.0, 530.0)
    gf.box("hut_floor", "timber", 0.0, 0.0, 30.0, 38.0, 600.0, 480.0)
    for sx, sy in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):
        gf.box("hut_post", "timber_dark", sx * 270.0, sy * 210.0, 38.0, 330.0, 16.0, 16.0)
    # counter across the front (+x face): carcass, top slab proud of the carcass, brass foot rail
    gf.box("hut_counter", "timber_dark", 220.0, 0.0, 38.0, 148.0, 60.0, 420.0)
    gf.box("hut_counter_top", "timber", 220.0, 0.0, 148.0, 156.0, 76.0, 440.0)
    gf.box("hut_footrail", "brass", 262.0, 0.0, 66.0, 72.0, 6.0, 400.0)
    # back shelf with bottle rows (under-shelf glow strip, bottles necked: body + neck)
    gf.box("hut_shelf", "timber_dark", -240.0, 0.0, 170.0, 178.0, 40.0, 420.0)
    gf.box("hut_shelf2", "timber_dark", -240.0, 0.0, 250.0, 258.0, 40.0, 420.0)
    gf.box("hut_shelf_glow", "glow", -238.0, 0.0, 162.0, 166.0, 6.0, 400.0)
    for i in range(7):
        ly = -180.0 + i * 60.0
        for sz, mk in ((178.0, "aqua"), (258.0, "coral")):
            gf.cyl("hut_bottle", mk, -240.0, ly, sz, sz + 26.0, 6.0)
            gf.cyl("hut_bottle_neck", mk, -240.0, ly, sz + 26.0, sz + 38.0, 2.5)
    # plank roof with steel edge trim, carried on the four posts
    for i in range(11):
        mat = "timber" if (i % 4) else "timber_dark"
        gf.box("hut_plank", mat, 0.0, -242.0 + i * 48.4, 330.0, 338.0, 640.0, 44.0)
    gf.box("hut_trim", "steel", 0.0, 0.0, 322.0, 330.0, 652.0, 544.0)
    # cream awning over the counter on two steel arms
    gf.box("hut_awning", "cream", 330.0, 0.0, 268.0, 276.0, 220.0, 460.0)
    for sy in (-200.0, 200.0):
        gf.boxc("hut_awning_arm", "steel", 220.0, sy, 272.0, 230.0, 5.0, 5.0)
    # three stools facing the counter: post, round seat, cushion on the seat (never floating)
    for i, sy in enumerate((-140.0, 0.0, 140.0)):
        gf.cyl("hut_stool_post", "black_metal", 330.0, sy, 38.0, 100.0, 4.0)
        gf.cyl("hut_stool_seat", "timber_dark", 330.0, sy, 100.0, 108.0, 24.0)
        gf.cyl("hut_stool_pad", "navy" if i % 2 else "cream", 330.0, sy, 108.0, 114.0, 21.0)
    # pendant rod with a warm bulb under the roof
    gf.cyl("hut_pendant", "black", 0.0, 0.0, 250.0, 322.0, 2.0)
    gf.ell("hut_bulb", "bulb", 0.0, 0.0, 242.0, 6.0, 6.0, 8.0)
    # name board on two posts beside the hut, lit text on both faces
    gf.box("hut_sign_post", "timber_dark", -420.0, -160.0, 0.0, 294.0, 10.0, 10.0)
    gf.box("hut_sign_post", "timber_dark", -420.0, 160.0, 0.0, 294.0, 10.0, 10.0)
    gf.box("hut_sign_shoe", "brass", -420.0, 0.0, 178.0, 186.0, 14.0, 366.0)
    gf.box("hut_sign_panel", "timber", -420.0, 0.0, 184.0, 294.0, 12.0, 360.0)
    gf.text("sign_%s_a" % tag, "LAGOON BITES", -420.0 - 6.6, 0.0, 242.0, 20.0, (255, 238, 205), yaw=-90.0)
    gf.text("sign_%s_b" % tag, "LAGOON BITES", -420.0 + 6.6, 0.0, 242.0, 20.0, (255, 238, 205), yaw=90.0)
    gf.light("hut_light_%s" % tag, 100.0, 0.0, 300.0, 320.0, 1100.0)
    bump("snack huts")


def build_cove(b, clear, cx, cy, yaw, block, wz, tag, names, jump_n0):
    """One cliff-jump cove at (cx, cy) facing the water (local +x): three rock ledges at different
    heights jutting over the lagoon, a sand beach, a snack hut, a lifeguard chair, buoy arcs and foam
    under each lip, planters, a lantern and two warm lights. Returns (True, next jump n)."""
    what = "cliff-jump cove %s on %s at (%.0f,%.0f)" % (tag, block, cx, cy)
    gz_c = clear.ground(cx, cy)
    if gz_c is None:
        log("skip %s: no ground at the centre" % what)
        return (False, jump_n0)
    # beach corners: the beach top sets every height on the cove
    f0 = Frame(b, cx, cy, gz_c, yaw)
    corner_gs = []
    for (lx, ly) in ((-1400.0, -1400.0), (1400.0, -1400.0), (-1400.0, 1400.0), (1400.0, 1400.0)):
        gz = clear.ground(*f0.world(lx, ly))
        if gz is None:
            log("skip %s: no ground at a beach corner" % what)
            return (False, jump_n0)
        corner_gs.append(gz)
    beach_top = max(corner_gs) + 20.0
    beach_bot = min(corner_gs) - 100.0
    f = Frame(b, cx, cy, beach_bot, yaw)
    deck = beach_top - beach_bot            # beach top in the cove frame
    wz_rel = (wz - beach_bot)               # lagoon water level in the cove frame
    # rock line ahead at the water edge: the nearest water point steers the distance
    nb, d = nearest_water(cx, cy)
    rock_lx = d - 700.0
    ledge_lys = (-750.0, 0.0, 750.0)
    # boxes: whole cove (rock line + beach + hut behind), splash corridors ahead of each lip
    corners = [f.world(lx, ly) for lx in (-2600.0, rock_lx + 1400.0) for ly in (-1700.0, 1700.0)]
    qx0 = min(p[0] for p in corners) - MARGIN
    qx1 = max(p[0] for p in corners) + MARGIN
    qy0 = min(p[1] for p in corners) - MARGIN
    qy1 = max(p[1] for p in corners) + MARGIN
    z_hi = beach_bot + wz_rel + max(LEDGE_H) + 450.0
    corr = []
    for ly in ledge_lys:
        ex0, ey0 = f.world(rock_lx - 200.0, ly)
        ex1, ey1 = f.world(rock_lx + 1400.0, ly)
        corr.append((min(ex0, ex1) - 450.0, max(ex0, ex1) + 450.0,
                     min(ey0, ey1) - 450.0, max(ey0, ey1) + 450.0))
    if not clear.is_clear(qx0, qx1, qy0, qy1, beach_bot - 120.0, z_hi, margin=MARGIN, what=what + " pad"):
        return (False, jump_n0)
    for k, (cx0, cx1, cy0, cy1) in enumerate(corr):
        if not clear.is_clear(cx0, cx1, cy0, cy1, wz + 60.0, z_hi, margin=MARGIN,
                              what="%s splash corridor %d" % (what, k)):
            return (False, jump_n0)
    # every splash must be over lagoon water: traced ground near lagoon level and a water hit under it
    for ly in ledge_lys:
        wx_e, wy_e = f.world(rock_lx + 520.0, ly)
        gz_e = clear.ground(wx_e, wy_e)
        _, hit_label = trace_hit(wx_e, wy_e)
        if gz_e is None or abs(gz_e - wz) > 80.0 or "water" not in hit_label.lower():
            log("skip %s: splash at (%.0f,%.0f) is not over lagoon water "
                "(ground %s, hit '%s')" % (what, wx_e, wy_e,
                                           "none" if gz_e is None else "%.0f" % gz_e, hit_label))
            return (False, jump_n0)
    # ---- build: sand beach blankets (butted edge to edge with small gaps, never the same top twice
    # over the same ground), stone edging toward the rock
    for i, (blx, bly, btw) in enumerate(((-400.0, -700.0, 900.0), (300.0, 200.0, 1000.0),
                                        (-500.0, 800.0, 800.0))):
        f.box("beach_sand", "sand", blx, bly, deck - 26.0 + i * 2.0, deck + i * 2.0, 700.0, btw)
    f.box("beach_edge", "stone", rock_lx - 900.0, 0.0, deck - 30.0, deck + 2.0, 120.0, 2600.0)
    # the three rock ledges, staggered heights along the shore
    jump_n = jump_n0
    splashes = []
    for (ly, h, nm) in zip(ledge_lys, LEDGE_H, names):
        jump_n += 1
        splashes.append(rock_ledge(f, rock_lx, ly, h, wz_rel, nm, jump_n))
    # foam patch + buoy arc at each splash (world-space pieces on the water)
    for k, (sx, sy, sz) in enumerate(splashes):
        f.b.ell("splash_foam", "white", sx, sy, wz + 3.0, 150.0, 120.0, 2.5)
        for j, ang in enumerate((200.0, 250.0, 290.0, 340.0)):
            bx = sx + 260.0 * math.cos(math.radians(ang))
            by = sy + 260.0 * math.sin(math.radians(ang))
            f.b.ell("splash_buoy", "coral" if (j + k) % 2 else "white", bx, by, wz + 8.0, 22.0, 22.0, 26.0)
        bump("splash rings")
    # lifeguard chair facing the middle splash, on its own traced ground
    guard_wx, guard_wy = f.world(rock_lx - 1500.0, 1050.0)
    guard_gz = clear.ground(guard_wx, guard_wy)
    if guard_gz is None:
        log("%s: no ground at the lifeguard spot, chair skipped" % what)
    else:
        lifeguard(Frame(b, guard_wx, guard_wy, guard_gz, yaw), 0.0, 0.0, 0.0, 0.0)
    # snack hut behind the beach on its own traced ground
    hut_wx, hut_wy = f.world(-1900.0, -700.0)
    hut_gz = clear.ground(hut_wx, hut_wy)
    if hut_gz is None:
        log("%s: no ground at the snack hut spot, hut skipped" % what)
    else:
        snack_hut(Frame(b, hut_wx, hut_wy, hut_gz, yaw), 0.0, 0.0, 0.0, tag)
    # planters flanking the beach path and a lantern by the rock, each on its own traced ground
    for (plx, ply, ptag) in ((-1900.0, 700.0, tag + "s"), (200.0, -1250.0, tag + "n")):
        pgz = clear.ground(*f.world(plx, ply))
        if pgz is None:
            log("%s: no ground at planter (%s), skipped" % (what, ptag))
        else:
            planter(f.sub(plx, ply, 0.0, z=pgz - beach_bot), 0.0, 0.0, 0.0, ptag)
    lgz = clear.ground(*f.world(rock_lx - 1100.0, -1050.0))
    if lgz is None:
        log("%s: no ground at the lantern spot, skipped" % what)
    else:
        lantern(f.sub(rock_lx - 1100.0, -1050.0, 0.0, z=lgz - beach_bot), 0.0, 0.0, 0.0)
    # cove sign at the beach path on its own traced ground: two posts, a timber panel on a brass
    # shoe (shoe intersects the panel instead of butting it, so no coplanar faces), lit text both faces
    sgz = clear.ground(*f.world(-2400.0, 300.0))
    if sgz is None:
        log("%s: no ground at the sign spot, sign skipped" % what)
    else:
        g = f.sub(-2400.0, 300.0, 0.0, z=sgz - beach_bot)
        g.box("cove_sign_post", "timber_dark", -190.0, 0.0, 0.0, 294.0, 10.0, 10.0)
        g.box("cove_sign_post", "timber_dark", 190.0, 0.0, 0.0, 294.0, 10.0, 10.0)
        g.box("cove_sign_shoe", "brass", 0.0, 0.0, 178.0, 186.0, 14.0, 366.0)
        g.box("cove_sign_panel", "timber", 0.0, 0.0, 184.0, 294.0, 12.0, 360.0)
        g.text("sign_%s_a" % tag, "CLIFF JUMPS", -6.6, 0.0, 242.0, 20.0, (255, 238, 205), yaw=-90.0)
        g.text("sign_%s_b" % tag, "CLIFF JUMPS", 6.6, 0.0, 242.0, 20.0, (255, 238, 205), yaw=90.0)
    # warm lights: one over the beach and hut, one out over the splash zone
    f.light("cove_light_%s" % tag, -900.0, 0.0, deck + 320.0, 320.0, 1400.0)
    wx_s, wy_s = f.world(rock_lx + 500.0, 0.0)
    f.b.light("splash_light_%s" % tag, wx_s, wy_s, wz + 260.0, 280.0, 1000.0)
    # claim the whole footprint so later coves keep clear
    clear.claim(qx0, qx1, qy0, qy1, beach_bot - 120.0, z_hi)
    for (cx0, cx1, cy0, cy1) in corr:
        clear.claim(cx0, cx1, cy0, cy1, wz - 150.0, z_hi)
    log("%s: built with jumps %s; ledges %.0f/%.0f/%.0f cm over the water, beach + snack hut" % (
        what, " and ".join("'%s'" % nm for nm in names), LEDGE_H[0], LEDGE_H[1], LEDGE_H[2]))
    return (True, jump_n)


def write_rides():
    """Write the jump centrelines for job 290's ride system (the rideable handover for these jumps)."""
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
    names = ["HERON DROP", "CORAL LEDGE", "SALT PLUNGE", "REEF DIVE", "PALM DROP", "LAGOON LEAP"]
    if not WATER_PTS:
        log("no lagoon water in the level: coves need a lagoon edge, nothing built")
        return
    blocks = DP.theme_blocks("resort")
    log("district 'resort': %d blocks: %s" % (len(blocks), ", ".join(sorted(blocks))))
    spots = gen_spots(clear, blocks)
    log("%d candidate lagoon-edge spots ranked nearest the water first" % len(spots))
    batch = Batch()
    made, jump_n = 0, 0
    rng = random.Random(OP.seed("par_lagoon_cliff_jumps-names"))
    for (cx, cy, yaw, block, _d, _r, wz) in spots:
        if made >= 2:
            break
        tag = "cove%d" % (made + 1)
        trio = [names.pop() if names else "CLIFF JUMP" for _ in range(3)]
        rng.shuffle(trio)
        local = Batch()
        before = len(RIDES)
        try:
            ok, jump_n = build_cove(local, clear, cx, cy, yaw, block, wz, tag, trio, jump_n)
        except Exception as e:  # noqa: BLE001
            log("FAILED %s: %s\n%s" % (tag, e, traceback.format_exc()[-1500:]))
            SKIPPED.append("cove %s (error)" % tag)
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
    log("coves built: %d of up to 2; jumps: %d; ride jsons: %d" % (made, len(RIDES), len(RIDES)))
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
