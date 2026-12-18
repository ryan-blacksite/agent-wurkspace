"""fix_par_balloon_field: ridable hot-air balloons (job 1191, a fix of par_balloon_field, job 412).

SWARM.md job table, row 1191, word for word:
"| 1191 | `use_balloon_field` | Ridable hot-air balloons (Ryan, Dec 17, first of the existing
look-only things). Script-fix row: hand in `fix_par_balloon_field.py`, a copy of job 412's
script (`pbfx_`) where each balloon (envelope, burner and basket) is its own actor tagged
WurkRideCar and `ride:<id>`, with a boarding step and gate at each basket, a WurkRideStation
on the field, and a flight route of WurkRidePoint points that rises to about 300 m, drifts
over the bay and the skyline and lands back on the field. A `balloon` ride. Do the same for
any other balloon in the city (search the scripts for balloon). | `pbfx_` |
`City/Attractions/Use/Balloons` |  | open |"

Other balloons in the city: `grep -il balloon unreal/Scripts/*.py` finds only this field
plus "BALLOON POP"/"BALLOON DARTS" prize-stall signs (par_boardwalk, par_pier_arcades,
par_circus_tents, par_boardwalk_rides) - no other hot-air balloon exists, so this field is
the whole job.

What it does (label prefix pbfx_, folder City/Attractions/Use/Balloons; existing materials
and engine shapes only, no new assets, nothing hidden, nothing removed except its own
prefix): a copy of par_balloon_field.py that keeps the same field (same site search, same
pad, bar, lawn, planting, lights) and makes its balloons rideable to the ride contract in
SWARM.md ("Everything works", Dec 17):
- Each of the five balloons is now ONE ride-car actor (pbfx_b<n>_car) instead of pieces
  shared with the other balloons: the envelope, the burner and the basket are separate
  InstancedStaticMeshComponents inside that one actor, whose origin is the basket base on
  the pad, so the ride runtime moves the whole balloon as one car. Tagged `WurkRideCar`,
  `ride:pbfx_balloon` and `car:<n>`, with `seat:36` (the bench seat inside the basket).
  The boarding step and gate are their own actor, tagged `ride:pbfx_balloon`; the launch
  mat, winches, fan, rope coil, ballast bags and spare tanks stay on the ground as ordinary
  field pieces. The old tether lines to the winches are gone: a rideable balloon flies free.
- A boarding step and gate at each basket (two stone steps, gate posts with warm lamps, a
  top handrail and an open brass gate leaf), and a WurkRideStation kiosk on the lawn
  (pbfx_ride_station, tagged `WurkRideStation`, `type:balloon`, `ride:pbfx_balloon`) with a
  lit podium and a "BALLOON RIDE" sign.
- A flight route of WurkRidePoint actors (pbfx_trk_pbfx_balloon_<0000...>, tagged
  `WurkRidePoint`, `i:<n>`, `ride:pbfx_balloon`): it climbs from the balloon row to about
  300 m, loops out toward the bay water and the downtown skyline (each leg capped at 3 km,
  following the nearest real water surface and the downtown grid centre), and comes back
  down to land on the field. The cruise altitude is 300 m over the pad, raised where a tower
  stands under the route (traced, +25 m of clearance), so the balloon never flies through
  the skyline it drifts over.
- Where (unchanged from job 412, found at run time): block interiors from
  `outskirts_plan.py` (all rings), outermost rings first, then by `outskirts_plan.seed`.
  A candidate passes only with: dry traced ground (no water, no gaps) at all nine footprint
  samples, ground spread at most 300 cm, outside the River Walk keep-out at its corners and
  centre, a clear `city_clear.Clearance` box over the whole field up to balloon height
  (which also keeps it out of every other job's footprint and off Ryan's tower), and no
  building-like obstacle box (tall, wide, non-vegetation) within 30 m of the field box in
  any direction. Phase 1 tries block centres; phase 2 (only if phase 1 found nothing)
  retries with the field offset inside the same blocks. The first site that passes wins;
  every rejection is logged. If no site passes, nothing is built and the log says so.

Run in the live editor (PC session only):
    py "Scripts/fix_par_balloon_field.py"
Log: fix_par_balloon_field.txt next to this script. Safe to re-run: it destroys every pbfx_
actor first (after every reused asset path has been loaded, so a missing asset stops the
run before anything is destroyed) and then rebuilds the same field on the same site.
Model: SubQ Savant 1.4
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
import city_plan as CP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pbfx_"
FOLDER = "City/Attractions/Use/Balloons"
RIDE = "pbfx_balloon"                 # the ride id: starts with this row's prefix
RIDE_TAG = "ride:" + RIDE
CRUISE = 30000.0                     # flight route cruise height over the pad (300 m, SWARM.md 1191)
CLEAR_MARGIN = 2500.0                 # route clearance over anything traced under it
LEG_CAP = 3000.0                     # furthest the route reaches toward the bay / the skyline (3 km)
STEP_CRUISE = 5.0                    # route point spacing on the cruise (contract: 2-5 m)
STEP_CLIMB = 3.0                     # closer on the climb and the descent

WATER_Z = CP.WATER_Z
FIELD_W, FIELD_D = 7600.0, 5600.0      # the grass pad, 76 x 56 m
HW, HD = FIELD_W / 2.0, FIELD_D / 2.0
APR = 150.0                            # soil apron showing round the grass pad
FLAT_TOL = 300.0                       # max traced ground spread under the field (cm)
BUILD_DIST = 3000.0                    # 30 m clear of any building (SWARM.md for 412)
BALLOON_TOP = 2200.0                   # envelope crown height over the pad (cm)
MAX_LIGHTS = 10

FIELD_NAME = "SKYMEADOW"
FIELD_SUB = "BALLOON FIELD"
BAR_NAME = "THE TETHER BAR"

PD = "/Game/Bay/ParkDetail/"
LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonedark": [PLZ + "M_PLZ_StoneDark"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "white": [PLZ + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "litwarm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_teal": [LX + "M_Lifex_AwningTeal"],
    "env_red": [LX + "M_Lifex_AwningRed"],
    "env_gold": [LX + "M_Lifex_AwningGold"],
    "trunk": [PLZ + "M_PLZ_Trunk"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "planter": [LX + "M_Lifex_PlanterStone"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Balloon colourways: (envelope, bands and skirt). Navy/cream, red/cream, teal/cream,
# sage/navy, gold/navy -- real balloon liveries, none of them brown.
BALLOON_COLOURS = [
    ("fabric_navy", "fabric_cream"),
    ("env_red", "fabric_cream"),
    ("fabric_teal", "fabric_cream"),
    ("fabric_sage", "fabric_navy"),
    ("env_gold", "fabric_navy"),
]
BALLOON_XS = [-3000.0, -1500.0, 0.0, 1500.0, 3000.0]
BALLOON_LY = 1450.0                    # the row runs along the pad's north side

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0}
M = {}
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
    """Existing materials and meshes only. A key with nothing loadable stops the run before
    anything is destroyed (RULES.md checklist item 8)."""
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
    for key, path in MESHES.items():
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError(f"required mesh missing: {key} {path}")
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing materials and {len(MESHES)} existing meshes loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def add_ism(a, mesh, mat, transforms, shadow=True, world_space=True):
    """Add one InstancedStaticMeshComponent (one mesh, one material) to actor a and fill it.
    world_space=False for parts of a placed actor (a balloon car): instances in the actor's own space."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {a.get_actor_label()} skipped")
        return None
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
    for _m in comp.get_materials():
        if _m is not None:
            try:
                base = _m.get_base_material()
            except Exception:  # noqa: BLE001
                continue
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, world_space)
    return comp


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pbfx_ actor to clean up
    a.set_folder_path(FOLDER)
    add_ism(a, mesh, mat, transforms, shadow)
    return a


def set_tags(a, tags):
    """Actor tags (the ride contract: WurkRideCar, WurkRidePoint, ride:<id>, ...)."""
    try:
        a.set_editor_property("tags", [unreal.Name(t) for t in tags])
    except Exception as e:  # noqa: BLE001
        log(f"  note: tags {tags} not set on {a.get_actor_label()}: {e}")


def special_actor(label, parts, tags, x, y, z):
    """One tagged actor at (x, y, z) carrying one ISM per queued part, instances in its own space
    (a balloon ride car: envelope, burner and basket components in one movable actor)."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Ride")
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for (part, mesh, mk), ts in sorted(parts.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
        if not ts:
            continue
        shadow = not (mk and any(w in mk for w in NO_SHADOW))
        add_ism(a, mesh, M[mk] if mk else None, ts, shadow, world_space=False)
    set_tags(a, tags)
    return a


def point_actor(label, x, y, z, yaw, tags):
    """A bare tagged actor: one ride route point (WurkRidePoint, i:<n>, ride:<id>)."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Route")
    set_tags(a, tags)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "line")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A field builds into its own Batch, merged only
    when the whole field succeeds.

    NOTE: box/cyl/ell take centre positions and full sizes (engine-centred 100 cm shapes),
    while Frame.box/boxc take bottom/top heights above the frame. They must not be mixed up.
    """

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []
        self.specials = []   # (label, parts queue, tags, (x, y, z)): one actor, one ISM per part, tagged
        self.points = []     # (label, (x, y, yaw, z), tags): a bare tagged actor (the ride route)

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, x, y, z, yaw, scale):
        self._put(label, MESHES[key], None,
                  xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

    def rodw(self, label, mk, ax, ay, az, bx, by, bz, r):
        """A thin cylinder from world point a to world point b (cables, tethers, gore seams)."""
        dx, dy, dz = bx - ax, by - ay, bz - az
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r < 0.3:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        self.cyl(label, mk, (ax + bx) / 2.0, (ay + by) / 2.0, (az + bz) / 2.0, ln, r, yaw, pitch, 0.0)

    def text(self, label, text, x, y, z, yaw, size, rgb, tags=None):
        self.texts.append((label, text, x, y, z, yaw, size, rgb, tags))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights
        self.specials += other.specials
        self.points += other.points

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
            ism_actor(f"{label}_{mk or 'mesh'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        ns = 0
        for label, parts, tags, (x, y, z) in self.specials:
            special_actor(label, parts, tags, x, y, z)
            ns += 1
        np_ = 0
        for label, (x, y, yaw, z), tags in self.points:
            point_actor(label, x, y, z, yaw, tags)
            np_ += 1
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {ns} tagged ride actors; "
            f"{np_} route points; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights, self.specials, self.points = {}, [], [], [], []


_text_mat = [None, False]   # (asset, tried): loaded once, then reused for every sign


def text_now(label, text, x, y, z, yaw, size, rgb, tags=None):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, 90 faces +y)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    if not _text_mat[1]:
        _text_mat[1] = True
        if eal.does_asset_exist(TEXT_MAT):
            _text_mat[0] = unreal.load_asset(TEXT_MAT)
    if _text_mat[0] is not None:
        try:
            c.set_editor_property("text_material", _text_mat[0])
        except Exception:  # noqa: BLE001
            pass
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    if tags:
        set_tags(a, tags)
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (+x at yaw 0), ly left (+y at yaw 0), z up from oz.
    box() takes bottom/top heights above the frame; boxc() takes a centre height."""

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
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def mesh(self, label, key, lx, ly, z, yaw, scale):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0, tags=None):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb, tags)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def rodw(self, label, mk, alx, aly, az, blx, bly, bz, r):
        """A world-space rod between two points given in this frame (local z above oz)."""
        ax, ay = self.world(alx, aly)
        bx, by = self.world(blx, bly)
        self.b.rodw(label, mk, ax, ay, self.oz + az, bx, by, self.oz + bz, r)


class RideFrame:
    """The balloon's local frame (its base on the pad): routes every piece by its label into the
    flying car parts (envelope, burner, basket), the boarding gate, or the ground kit (mat,
    winches, fan). The car and gate parts are built in the actor's own space, origin at the
    basket base; the ground kit is built in world space like the rest of the field. Same
    calls as Frame, so balloon() reads the same as in par_balloon_field.py."""

    ENV = ("env", "skirt", "mouth", "crown", "gore")
    BURNER = ("susp", "burner")
    BASKET = ("basket", "tank", "seat")
    BOARD = ("board", "gate")
    GROUND = ("spare", "tank_cradle", "winch", "mat", "fan", "coil", "sandbag")

    def __init__(self, f, car):
        self.f = f              # Frame at the balloon base (world)
        self.car = car          # part name -> Batch (instances in the balloon's own space)

    def _part(self, label):
        if label.startswith(self.BOARD):
            return "gate"
        if label.startswith(self.GROUND):
            return None
        if label.startswith(self.ENV):
            return "envelope"
        if label.startswith(self.BURNER):
            return "burner"
        if label.startswith(self.BASKET):
            return "basket"
        return None

    def _flying(self, label):
        part = self._part(label)
        return (part, self.car[part]) if part else (None, None)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        part, b = self._flying(label)
        if b is None:
            self.f.box(label, mk, lx, ly, z0, z1, sx, sy, yaw, pitch, roll)
        else:
            b.box(label, mk, lx, ly, (z0 + z1) / 2.0, sx, sy, z1 - z0, yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        part, b = self._flying(label)
        if b is None:
            self.f.boxc(label, mk, lx, ly, zc, sx, sy, sz, yaw, pitch, roll)
        else:
            b.box(label, mk, lx, ly, zc, sx, sy, sz, yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        part, b = self._flying(label)
        if b is None:
            self.f.cyl(label, mk, lx, ly, z0, z1, r, ry)
        else:
            b.cyl(label, mk, lx, ly, (z0 + z1) / 2.0, z1 - z0, r, self.f.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        part, b = self._flying(label)
        if b is None:
            self.f.rod(label, mk, lx, ly, zc, length, r, yaw, pitch, roll)
        else:
            b.cyl(label, mk, lx, ly, zc, length, r, self.f.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        part, b = self._flying(label)
        if b is None:
            self.f.ell(label, mk, lx, ly, zc, rx, ry, rz, yaw, pitch, roll)
        else:
            b.ell(label, mk, lx, ly, zc, rx, ry, rz, yaw, pitch, roll)

    def rodw(self, label, mk, alx, aly, az, blx, bly, bz, r):
        part, b = self._flying(label)
        if b is None:
            self.f.rodw(label, mk, alx, aly, az, blx, bly, bz, r)
        else:
            b.rodw(label, mk, alx, aly, az, blx, bly, bz, r)

    def mesh(self, label, key, lx, ly, z, yaw, scale):
        part, b = self._flying(label)
        if b is None:
            self.f.mesh(label, key, lx, ly, z, yaw, scale)
        else:
            b.mesh(label, key, lx, ly, z, yaw, scale)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        return RideFrame(self.f.sub(lx, ly, yaw, z), self.car)


def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over bay water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - WATER_Z) <= 5.0:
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


def building_within(clear, x0, x1, y0, y1, z0, z1, dist):
    """(label, gap cm) of a building-like obstacle within `dist` of the box in plan, or None.

    Building-like means a scanned obstacle box that is tall (>= 5 m), wide in both plan
    axes (>= 4 m) and not vegetation; lamps, cars, trees and road furniture do not count.
    This is the "30 m or more from any building" check in SWARM.md for job 412. The first
    hit inside `dist` is reported (the box is rejected either way).
    """
    for i, (b, who) in enumerate(clear.boxes):
        if b is None:
            continue
        ref = clear.refs[i] if i < len(clear.refs) else None
        if ref is not None and ref[3]:
            continue                      # vegetation never counts as a building
        if b[5] - b[4] < 500.0 or b[1] - b[0] < 400.0 or b[3] - b[2] < 400.0:
            continue
        if b[4] >= z1 or b[5] <= z0:
            continue
        gx = max(x0 - b[1], b[0] - x1, 0.0)
        gy = max(y0 - b[3], b[2] - y1, 0.0)
        gap = math.hypot(gx, gy) if (gx > 0.0 and gy > 0.0) else max(gx, gy)
        if gap < dist:
            return (who, gap)
    return None


# ------------------------------------------------------------------ small parts
def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollard lights")


def leaf_tree(f, lx, ly, z0, variant=0):
    """A small leafy tree in a round stone grate: trunk, limbs and a crown of leaf clusters.
    The crown turns with `variant`, so neighbouring trees differ without any random state."""
    s = 0.95 + 0.07 * (variant % 4)
    f.cyl("tree_grate", "darkmetal", lx, ly, z0, z0 + 8.0, 78.0)
    f.cyl("tree_soil", "soil", lx, ly, z0 + 8.0, z0 + 12.0, 66.0)
    f.cyl("tree_trunk", "trunk", lx, ly, z0 + 12.0, z0 + 190.0 * s, 11.0 * s)
    turn0 = variant * 53.0
    for a in (30.0, 150.0, 270.0):
        ang = a + turn0
        bx, by = rel(lx, ly, ang, 55.0 * s, 0.0)
        f.b.box("tree_limb", "trunk", f.ox + bx, f.oy + by,
                f.oz + z0 + 150.0 * s, 7.0 * s, 7.0 * s, 90.0 * s, yaw=ang, pitch=28.0)
    for k in range(6):
        ang = turn0 + k * 61.0 + 17.0 * (k % 3)
        rr = (45.0 + 13.0 * (k % 3)) * s
        cx, cy = rel(lx, ly, ang, rr, 0.0)
        mk = "leaf" if k % 2 == 0 else "leaf2"
        f.b.ell("tree_crown", mk, f.ox + cx, f.oy + cy,
                f.oz + z0 + (220.0 + 14.0 * (k % 4)) * s,
                (58.0 + 6.0 * (k % 3)) * s, (52.0 + 6.0 * ((k + 1) % 3)) * s,
                (46.0 + 5.0 * (k % 3)) * s, yaw=ang)
    bump("trees")


def palm_at(f, lx, ly, z0, variant=0):
    """A palm in a low round stone planter ring, with a shrub at its foot."""
    s = 0.95 + 0.08 * (variant % 3)
    f.cyl("palm_ring", "planter", lx, ly, z0, z0 + 16.0, 78.0)
    f.cyl("palm_soil", "soil", lx, ly, z0 + 16.0, z0 + 20.0, 66.0)
    f.mesh("palm", "palm", lx, ly, z0 + 18.0, variant * 71.0, s)
    f.mesh("shrub", "shrub", lx + 105.0, ly + 40.0, z0, variant * 37.0, 0.65)
    bump("palms")


def planter_bed(f, lx, ly, z0, sx, sy, variant=0):
    """A low stone planter with soil and a row of leafy shrubs (no two surfaces coplanar)."""
    f.box("plant_wall", "planter", lx, ly, z0, z0 + 42.0, sx, sy)
    f.box("plant_soil", "soil", lx, ly, z0 + 42.0, z0 + 48.0, sx - 24.0, sy - 24.0)
    if sx >= sy:
        n = max(1, int(sx / 220.0))
        for i in range(n):
            px = lx - sx / 2.0 + (i + 0.5) * (sx / n)
            f.ell("plant_bush", "leaf" if (i + variant) % 2 else "leaf2", px, ly, z0 + 92.0, 62.0, 55.0, 48.0)
    else:
        n = max(1, int(sy / 220.0))
        for i in range(n):
            py = ly - sy / 2.0 + (i + 0.5) * (sy / n)
            f.ell("plant_bush", "leaf" if (i + variant) % 2 else "leaf2", lx, py, z0 + 92.0, 55.0, 62.0, 48.0)
    bump("planter beds")


def bench(f, lx, ly, z0, yaw=0.0):
    """A stone bench: pale slats on steel end frames, backrest on the -ly side,
    so it faces local +ly of its own frame."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-24.0, 0.0, 24.0):
        bf.box("bench_seat", "concrete", 0.0, sy, 44.0, 49.0, 220.0, 18.0)
    for bz0, bz1 in ((68.0, 76.0), (92.0, 100.0)):
        bf.box("bench_back", "concrete", 0.0, -36.0, bz0, bz1, 220.0, 6.0)
    for sx in (-98.0, 98.0):
        bf.box("bench_leg", "darkmetal", sx, 0.0, -2.0, 44.0, 8.0, 62.0)
        bf.box("bench_backpost", "darkmetal", sx, -36.0, 44.0, 100.0, 6.0, 6.0)
    bump("benches")


def sofa(f, lx, ly, z0, yaw):
    """A low lounge sofa: concrete base, pale cushion, navy and cream pillows (no browns)."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "concrete", 0.0, 0.0, 0.0, 45.0, 220.0, 84.0)
    sf.box("sofa_back", "concrete", 0.0, -33.0, 45.0, 105.0, 220.0, 18.0)
    sf.box("sofa_cushion", "fabric_cream", 0.0, 4.0, 45.0, 63.0, 200.0, 72.0)
    sf.box("sofa_pillow", "fabric_navy", -52.0, -12.0, 63.0, 88.0, 84.0, 30.0)
    sf.box("sofa_pillow_b", "fabric_cream", 52.0, -12.0, 63.0, 88.0, 84.0, 30.0)
    bump("sofas")


def chair(f, lx, ly, z0, yaw):
    """A dining chair facing local +x of its own frame."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("chair_seat", "fabric_cream", 0.0, 0.0, 45.0, 50.0, 46.0, 44.0)
    cf.box("chair_back", "fabric_cream", -21.0, 0.0, 50.0, 92.0, 5.0, 44.0)
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            cf.cyl("chair_leg", "darkmetal", sx, sy, -2.0, 45.0, 2.2)
    bump("chairs")


def dining_table(f, lx, ly, z0):
    f.cyl("dtab_top", "white", lx, ly, z0 + 72.0, z0 + 78.0, 62.0)
    f.cyl("dtab_post", "darkmetal", lx, ly, z0, z0 + 72.0, 5.0)
    f.cyl("dtab_foot", "darkmetal", lx, ly, z0, z0 + 6.0, 30.0)
    for a in (45.0, 135.0, 225.0, 315.0):
        cx, cy = rel(lx, ly, a, 105.0, 0.0)
        chair(f, cx, cy, z0, a + 180.0)
    for a in (0.0, 120.0, 240.0):
        cx, cy = rel(lx, ly, a, 34.0, 0.0)
        f.cyl("dtab_candle", "bulb_warm", cx, cy, z0 + 78.0, z0 + 92.0, 3.0)
    bump("dining tables")


def coffee_table(f, lx, ly, z0):
    f.box("ctab_top", "white", lx, ly, z0 + 36.0, z0 + 42.0, 130.0, 65.0)
    for sx in (-52.0, 52.0):
        for sy in (-22.0, 22.0):
            f.box("ctab_leg", "darkmetal", lx + sx, ly + sy, z0, z0 + 36.0, 6.0, 6.0)
    f.cyl("ctab_vase", "glass", lx, ly, z0 + 42.0, z0 + 58.0, 7.0)
    f.ell("ctab_bloom", "fabric_cream", lx, ly, z0 + 62.0, 12.0, 12.0, 9.0)
    bump("coffee tables")


def lounge_chair(f, lx, ly, z0, yaw):
    """A sun lounger: steel frame, slung seat, a stepped backrest rising at the -lx
    (head) end, a cream cushion pad and a navy head pillow. Its foot points along +lx."""
    lf = f.sub(lx, ly, yaw, z0)
    for sx in (-72.0, 72.0):
        for sy in (-26.0, 26.0):
            lf.box("loung_leg", "darkmetal", sx, sy, 0.0, 30.0, 6.0, 6.0)
    for sy in (-26.0, 26.0):
        lf.box("loung_rail", "steel", 0.0, sy, 28.0, 34.0, 178.0, 5.0)
    lf.box("loung_deck", "concrete", 18.0, 0.0, 32.0, 38.0, 150.0, 58.0)
    lf.box("loung_pad", "fabric_cream", 22.0, 0.0, 38.0, 45.0, 142.0, 52.0)
    for sx, sz in ((-62.0, 48.0), (-84.0, 62.0), (-106.0, 76.0)):
        for sy in (-26.0, 26.0):
            lf.box("loung_backpost", "steel", sx, sy, 30.0, sz + 5.0, 5.0, 5.0)
        lf.box("loung_backslat", "concrete", sx, 0.0, sz, sz + 5.0, 30.0, 52.0)
        lf.box("loung_backpad", "fabric_cream", sx, 0.0, sz + 5.0, sz + 8.0, 26.0, 46.0)
    lf.box("loung_pillow", "fabric_navy", -106.0, 0.0, 84.0, 96.0, 26.0, 44.0)
    for sy in (-26.0, 26.0):
        lf.box("loung_arm", "darkmetal", 30.0, sy * 1.35, 52.0, 57.0, 110.0, 5.0)
        lf.box("loung_arm_post", "darkmetal", 70.0, sy * 1.35, 30.0, 52.0, 5.0, 5.0)
        lf.box("loung_arm_post", "darkmetal", -20.0, sy * 1.35, 30.0, 52.0, 5.0, 5.0)
    bump("lounge chairs")


def firepit(f, lx, ly, z0):
    for k in range(10):
        a = 360.0 * k / 10.0
        cx, cy = rel(lx, ly, a, 92.0, 0.0)
        f.boxc("fire_stone", "stone", cx, cy, z0 + 16.0, 56.0, 30.0, 32.0, yaw=a + 90.0)
    f.cyl("fire_bowl", "black", lx, ly, z0, z0 + 26.0, 130.0)
    f.cyl("fire_coal", "black", lx, ly, z0 + 26.0, z0 + 32.0, 100.0)
    f.box("fire_flame", "bulb_amber", lx, ly, z0 + 32.0, z0 + 72.0, 24.0, 24.0)
    f.boxc("fire_flame_hi", "bulb_warm", lx, ly, z0 + 84.0, 14.0, 14.0, 26.0)
    f.light("fire_light", lx, ly, z0 + 150.0, 45.0, 750.0, (255, 150, 80))
    bump("fire pits")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


# ------------------------------------------------------------------ one balloon
# Envelope profile: a sphere (rx = ry = 640, rz = 800, centre z 1250 over the pad) with a
# tapered skirt below it. Bands and gore seams follow the sphere radius at their height.
ENV_RX, ENV_RZ, ENV_ZC = 640.0, 800.0, 1250.0


def env_radius(z):
    """Sphere radius at local height z over the pad (0 outside the sphere)."""
    t = (z - ENV_ZC) / ENV_RZ
    if abs(t) >= 1.0:
        return 0.0
    return ENV_RX * math.sqrt(1.0 - t * t)


def profile_radius(z):
    """Envelope surface radius at height z, including the skirt below the sphere."""
    if z < 440.0:
        return 0.0
    if z < 520.0:
        return 300.0                   # skirt_lo cylinder radius
    if z < 565.0:
        return 340.0                   # skirt_mid cylinder radius
    if z < 600.0:
        return 380.0                   # skirt_hi cylinder radius
    return env_radius(z)


def balloon(f, tag, lx, ly, idx):
    """One rideable balloon standing on the pad at (lx, ly): envelope, burner, basket and the
    ground kit. The envelope, burner and basket are built in the balloon's own space (origin
    at the basket base) and flushed as ONE tagged ride-car actor (WurkRideCar, ride:<id>,
    car:<n>, seat:<cm>), so the ride runtime lifts and flies the whole balloon as one car;
    the boarding step and gate are a second tagged actor, the launch mat, winches and fan
    stay on the ground."""
    col_a, col_b = BALLOON_COLOURS[idx % len(BALLOON_COLOURS)]
    car = {"envelope": Batch(), "burner": Batch(), "basket": Batch(), "gate": Batch()}
    bf = RideFrame(f.sub(lx, ly, 0.0), car)
    t = f"{tag}_"
    # launch mat and its white corner markers
    bf.cyl(t + "mat", "darkmetal", 0.0, 0.0, 0.0, 6.0, 340.0)
    bf.cyl(t + "mat_in", "stonedark", 0.0, 0.0, 6.0, 8.0, 300.0)
    for a in (45.0, 135.0, 225.0, 315.0):
        cx2, cy2 = rel(0.0, 0.0, a, 300.0, 0.0)
        bf.boxc(t + "mat_mark", "white", cx2, cy2, 10.0, 46.0, 18.0, 4.0, yaw=a + 90.0)
    # basket: charcoal weave-look walls (no wicker brown), proud horizontal bands, steel rim
    bf.box(t + "basket_base", "black", 0.0, 0.0, 6.0, 18.0, 132.0, 132.0)
    for sgn in (-1.0, 1.0):
        bf.box(t + "basket_wallx", "darkmetal", sgn * 60.0, 0.0, 18.0, 118.0, 12.0, 132.0)
        bf.box(t + "basket_wally", "darkmetal", 0.0, sgn * 60.0, 18.0, 118.0, 108.0, 12.0)
    for bz0 in (44.0, 76.0, 104.0):       # perimeter weave bands, proud of the walls
        for sgn in (-1.0, 1.0):
            bf.box(t + "basket_bandx", "black", sgn * 67.0, 0.0, bz0, bz0 + 7.0, 6.0, 140.0)
            bf.box(t + "basket_bandy", "black", 0.0, sgn * 67.0, bz0, bz0 + 7.0, 128.0, 6.0)
    for sgn in (-1.0, 1.0):               # steel rim strips round the open basket top
        bf.box(t + "basket_rimx", "steel", sgn * 64.0, 0.0, 112.0, 124.0, 16.0, 144.0)
        bf.box(t + "basket_rimy", "steel", 0.0, sgn * 64.0, 112.0, 124.0, 112.0, 16.0)
    for sx in (-62.0, 62.0):
        for sy in (-62.0, 62.0):
            bf.cyl(t + "basket_post", "steel", sx, sy, 6.0, 132.0, 4.0)
    bf.box(t + "basket_floor", "stonedark", 0.0, 0.0, 18.0, 24.0, 104.0, 104.0)
    # bench seat along the basket's north wall, for the passenger (seat:<cm> tags its top)
    bf.box(t + "seat", "fabric_cream", 0.0, 30.0, 24.0, 36.0, 96.0, 34.0)
    bf.box(t + "seat_back", "fabric_cream", 0.0, 47.0, 36.0, 72.0, 96.0, 6.0)
    # two fuel tanks standing in the basket, tops below the rim
    for tx in (-32.0, 32.0):
        bf.cyl(t + "tank", "steel", tx, -30.0, 24.0, 96.0, 17.0)
        bf.cyl(t + "tank_cap", "darkmetal", tx, -30.0, 96.0, 104.0, 9.0)
    # burner frame: uprights from the basket corners to a cross frame, burner block and nozzle
    for sx in (-48.0, 48.0):
        for sy in (-48.0, 48.0):
            bf.rodw(t + "susp", "black", sx, sy, 120.0, sx * 0.45, sy * 0.45, 272.0, 2.5)
    for sy in (-22.0, 22.0):
        bf.box(t + "burner_rail", "darkmetal", 0.0, sy, 262.0, 272.0, 110.0, 8.0)
    bf.box(t + "burner", "black", 0.0, 0.0, 272.0, 296.0, 46.0, 26.0)
    bf.cyl(t + "burner_nozzle", "steel", 0.0, 0.0, 296.0, 322.0, 11.0)
    bf.cyl(t + "burner_tip", "darkmetal", 0.0, 0.0, 322.0, 338.0, 16.0)
    # envelope: sphere, accent bands proud of the surface, skirt, mouth ring, crown cap
    bf.ell(t + "env", col_a, 0.0, 0.0, ENV_ZC, ENV_RX, ENV_RX, ENV_RZ)
    for bz, bh in ((900.0, 44.0), (1250.0, 92.0), (1600.0, 44.0)):
        br = max(env_radius(bz - bh / 2.0), env_radius(bz), env_radius(bz + bh / 2.0)) + 4.0
        bf.cyl(t + "env_band", col_b, 0.0, 0.0, bz - bh / 2.0, bz + bh / 2.0, br)
    bf.cyl(t + "skirt_lo", col_b, 0.0, 0.0, 440.0, 520.0, 300.0)
    bf.cyl(t + "skirt_mid", col_b, 0.0, 0.0, 520.0, 565.0, 340.0)
    bf.cyl(t + "skirt_hi", col_b, 0.0, 0.0, 565.0, 600.0, 380.0)
    bf.cyl(t + "mouth", "black", 0.0, 0.0, 420.0, 446.0, 262.0)
    bf.cyl(t + "mouth_ring", col_a, 0.0, 0.0, 446.0, 464.0, 308.0)
    bf.ell(t + "crown", col_b, 0.0, 0.0, ENV_ZC + ENV_RZ + 8.0, 34.0, 34.0, 26.0)
    # twelve gore seams following the profile from skirt to crown, 5 cm proud of the cloth
    prof = [470.0, 560.0, 660.0, 760.0, 860.0, 960.0, 1060.0, 1160.0, 1260.0, 1360.0, 1460.0,
            1560.0, 1660.0, 1760.0, 1860.0, 1960.0]
    for gi in range(12):
        a = math.radians(gi * 30.0 + idx * 7.0)
        ca, sa = math.cos(a), math.sin(a)
        seq = []
        for z in prof:
            r = profile_radius(z) + 5.0
            seq.append((r * ca, r * sa, z))
        for p0, p1 in zip(seq, seq[1:]):
            bf.rodw(t + "gore", "black", p0[0], p0[1], p0[2], p1[0], p1[1], p1[2], 3.2)
    # winch anchors on the grass (no tether lines: a rideable balloon flies free)
    anchors = [(-520.0, -420.0), (520.0, -420.0), (0.0, -640.0)]
    for (ax, ay) in anchors:
        bf.box(t + "winch", "darkmetal", ax, ay, 0.0, 36.0, 64.0, 44.0)
        bf.rod(t + "winch_drum", "steel", ax, ay, 44.0, 52.0, 13.0, roll=90.0)
        bf.box(t + "winch_foot", "black", ax, ay, 0.0, 6.0, 84.0, 64.0)
    # ground kit: inflation fan pointing at the basket, rope coil, ballast bags, spare tanks
    fan = bf.sub(300.0, -200.0, 146.0)   # local +x now points back at the basket
    fan.box(t + "fan_stand", "darkmetal", 0.0, 0.0, 0.0, 42.0, 44.0, 44.0)
    fan.rod(t + "fan_housing", "black", 0.0, 0.0, 72.0, 46.0, 34.0, pitch=62.0)
    fan.ell(t + "fan_face", "darkmetal", 20.0, 0.0, 86.0, 8.0, 31.0, 31.0, pitch=62.0)
    bf.cyl(t + "coil", "black", -330.0, 150.0, 0.0, 13.0, 48.0)
    bf.cyl(t + "coil_top", "darkmetal", -330.0, 150.0, 13.0, 24.0, 38.0)
    for bx2, by2 in ((-150.0, -120.0), (150.0, -120.0), (-150.0, 130.0)):
        bf.ell(t + "sandbag", "stonedark", bx2, by2, 16.0, 42.0, 26.0, 16.0)
    for tx2 in (250.0, 292.0):
        bf.cyl(t + "spare_tank", "steel", tx2, 190.0, 0.0, 82.0, 17.0)
        bf.cyl(t + "spare_cap", "darkmetal", tx2, 190.0, 82.0, 90.0, 9.0)
    bf.box(t + "tank_cradle", "darkmetal", 271.0, 190.0, 0.0, 10.0, 96.0, 44.0)
    # boarding step and gate on the basket's south side (the lawn side): two stone steps up to
    # the rim, gate posts with warm lamps, a handrail and the gate leaf standing open
    bf.box(t + "board_step", "stone", 0.0, -175.0, 8.0, 30.0, 160.0, 70.0)
    bf.box(t + "board_step_hi", "stone", 0.0, -135.0, 30.0, 58.0, 140.0, 60.0)
    for sx in (-92.0, 92.0):
        bf.box(t + "gate_post", "black", sx, -170.0, 8.0, 150.0, 10.0, 10.0)
        bf.ell(t + "gate_lamp", "bulb_warm", sx, -170.0, 157.0, 6.0, 6.0, 7.0)
    bf.box(t + "gate_rail", "black", 0.0, -170.0, 140.0, 148.0, 174.0, 8.0)
    bf.box(t + "gate_leaf", "brass", -85.0, -122.0, 10.0, 138.0, 6.0, 76.0)
    bump("boarding gates")
    # the ride car: envelope, burner and basket in one actor at the basket base, tagged so the
    # runtime moves it as car <idx> of the balloon ride
    parts = {}
    for part in ("envelope", "burner", "basket"):
        parts.update(car[part].q)
    x, y = f.world(lx, ly)
    f.b.specials.append((f"{tag}_car", parts,
                        ["WurkRideCar", RIDE_TAG, f"car:{idx}", "seat:36"], (x, y, f.oz)))
    # the boarding gate is its own actor, origin at the gate (instances shifted back), so no two
    # actors stand at the same spot
    gate = {k: [unreal.Transform(unreal.Vector(t.translation.x, t.translation.y + 170.0, t.translation.z),
                                 t.rotation, t.scale3d)
                for t in ts] for k, ts in car["gate"].q.items()}
    f.b.specials.append((f"{tag}_gate", gate, [RIDE_TAG], (x, y - 170.0, f.oz)))
    bump("ride cars")
    bump("balloons")
    bump("baskets")


# ------------------------------------------------------------------ field bar
def field_bar(f, lx, ly):
    """The field bar on its stone deck: open pavilion facing north (the lawn and balloons),
    counter with stools on its north side, back bar against the south posts, lit sign
    hanging over the counter facing north, sofas and a dining table on the deck."""
    bf = f.sub(lx, ly, 0.0)
    W, D = 2600.0, 1600.0
    bf.box("bar_deck", "stone", 0.0, 0.0, 0.0, 8.0, W, D)
    df = bf.sub(0.0, 0.0, 0.0, z=8.0)
    # posts and slatted roof
    for px in (-1200.0, 0.0, 1200.0):
        for py in (-700.0, 700.0):
            df.box("bar_post", "black", px, py, 0.0, 300.0, 16.0, 16.0)
    for py in (-700.0, 700.0):
        df.box("bar_beam", "black", 0.0, py, 300.0, 316.0, 2500.0, 16.0)
    for i in range(10):
        df.box("bar_slat", "concrete", -1125.0 + i * 250.0, 0.0, 316.0, 324.0, 80.0, 1500.0)
    # counter along the south side, service face and stools to the north
    df.box("bar_counter", "darkmetal", 0.0, -460.0, 0.0, 104.0, 2000.0, 80.0)
    df.box("bar_ctop", "white", 0.0, -460.0, 101.0, 113.0, 2100.0, 110.0)
    df.box("bar_led", "bulb_warm", 0.0, -414.0, 92.0, 98.0, 2000.0, 8.0)
    df.rod("bar_rail", "brass", 0.0, -378.0, 92.0, 2000.0, 3.0, pitch=90.0)
    for i in range(5):
        sx = -800.0 + i * 400.0
        df.cyl("bar_stool_seat", "fabric_navy", sx, -300.0, 70.0, 80.0, 24.0)
        df.cyl("bar_stool_post", "steel", sx, -300.0, 12.0, 70.0, 3.5)
        df.cyl("bar_stool_foot", "steel", sx, -300.0, 0.0, 10.0, 16.0)
    # back bar against the south posts: cabinet, two shelves of bottles, warm glow behind
    df.box("bb_cab", "darkmetal", 0.0, -660.0, 0.0, 92.0, 1900.0, 55.0)
    df.box("bb_top", "white", 0.0, -660.0, 89.0, 97.0, 1960.0, 65.0)
    df.box("bb_glow", "litwarm", 0.0, -692.0, 0.0, 256.0, 1900.0, 6.0)
    for zi in (140.0, 205.0):
        df.box("bb_shelf", "darkmetal", 0.0, -660.0, zi, zi + 6.0, 1900.0, 58.0)
        for i in range(11):
            bx = -900.0 + i * 180.0 + (35.0 if int(zi) % 2 else 0.0)
            df.cyl("bb_bottle", "bottle" if (i + int(zi)) % 3 else "glass", bx, -660.0, zi + 6.0, zi + 32.0, 4.6)
    df.box("bb_led", "bulb_warm", 0.0, -686.0, 244.0, 250.0, 1900.0, 6.0)
    # lit sign hanging over the counter, facing north (+y, toward the lawn and balloons);
    # two slim rails under the slats carry the sign hangers and the pendant row
    df.box("bar_rail_sign", "black", 0.0, -392.0, 306.0, 316.0, 2100.0, 10.0)
    df.box("bar_rail_pend", "black", 0.0, -460.0, 306.0, 316.0, 2100.0, 8.0)
    for sx in (-760.0, 760.0):
        df.cyl("bar_sign_hanger", "black", sx, -392.0, 252.0, 306.0, 2.0)
    df.box("bar_sign", "black", 0.0, -392.0, 196.0, 256.0, 1700.0, 10.0)
    df.text("bar_name", BAR_NAME, 0.0, -385.0, 226.0, 34.0, (255, 236, 205), yaw=90.0)
    # pendants over the counter
    for px in (-600.0, 0.0, 600.0):
        df.cyl("bar_pend_rod", "black", px, -460.0, 256.0, 306.0, 1.8)
        df.ell("bar_pend", "bulb_warm", px, -460.0, 248.0, 9.0, 9.0, 12.0)
    df.light("bar_light", 0.0, -300.0, 250.0, 55.0, 1200.0)
    # deck seating: sofas west facing the counter, a dining table east
    sofa(df, -950.0, 350.0, 0.0, 180.0)
    sofa(df, -550.0, 350.0, 0.0, 180.0)
    coffee_table(df, -750.0, 190.0, 0.0)
    dining_table(df, 850.0, 380.0, 0.0)
    bump("field bars")
    return df


# ------------------------------------------------------------------ ride: station and flight route
def ride_station(f, lx, ly):
    """The WurkRideStation kiosk on the lawn: a lit boarding podium with posts and a sign, built
    as ONE tagged actor (WurkRideStation, type:balloon, ride:<id>) - the box you press E at to
    board or leave the balloon ride."""
    tb = Batch()
    t = Frame(tb, 0.0, 0.0, 0.0, 0.0)
    t.box("station_base", "stone", 0.0, 0.0, 0.0, 14.0, 260.0, 140.0)
    t.box("station_step", "stone", 0.0, -100.0, 0.0, 8.0, 180.0, 60.0)
    t.box("station_podium", "darkmetal", 0.0, 0.0, 14.0, 108.0, 236.0, 120.0)
    t.box("station_top", "white", 0.0, 0.0, 108.0, 116.0, 250.0, 132.0)
    t.box("station_led", "bulb_warm", 0.0, -60.0, 96.0, 104.0, 200.0, 6.0, shadow=False)
    for sx in (-104.0, 104.0):
        t.box("station_post", "black", sx, 44.0, 116.0, 286.0, 8.0, 8.0)
    t.box("station_sign", "black", 0.0, 44.0, 214.0, 280.0, 232.0, 8.0)
    t.box("station_sign_led", "bulb_warm", 0.0, 39.0, 220.0, 226.0, 210.0, 4.0, shadow=False)
    x, y = f.world(lx, ly)
    f.b.specials.append(("ride_station", tb.q,
                         ["WurkRideStation", "type:balloon", RIDE_TAG], (x, y, f.oz)))
    f.text("station_name", "BALLOON RIDE", lx, ly - 12.0, 247.0, 30.0, (255, 236, 205),
           yaw=270.0, tags=[RIDE_TAG])
    bump("ride stations")


def downtown_point():
    """Centre of the downtown grid (the skyline), from the shared plan."""
    xs = [v for pair in CP.COLS.values() for v in pair]
    ys = [v for pair in CP.ROWS.values() for v in pair]
    return ((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0)


def water_point(clear, cx, cy):
    """A real bay water surface point on the way from (cx, cy) into the nearest bay water
    rectangle (city_clear.WATER), or that rectangle's nearest point when no water is traced."""
    best = None
    for (x0, x1, y0, y1) in CC.WATER:
        qx, qy = min(max(cx, x0), x1), min(max(cy, y0), y1)
        d = math.hypot(qx - cx, qy - cy)
        if best is None or d < best[0]:
            best = (d, qx, qy, x0, x1, y0, y1)
    _d, qx, qy, x0, x1, y0, y1 = best
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    dd = math.hypot(mx - qx, my - qy) or 1.0
    ux, uy = (mx - qx) / dd, (my - qy) / dd
    for i in range(1, 41):                   # walk 400 m at a time into the bay until water is traced
        px, py = qx + ux * 400.0 * i, qy + uy * 400.0 * i
        if not (x0 <= px <= x1 and y0 <= py <= y1):
            break
        z = clear.ground(px, py)
        if z is not None and abs(z - WATER_Z) <= 5.0:
            return (px, py)
    log(f"bay leg: no water traced inside the bay rect, aiming at its nearest point ({qx:.0f}, {qy:.0f})")
    return (qx, qy)


def catmull_chain(ctrl, steps=48):
    """Dense points along a closed Catmull-Rom spline through ctrl (2D points)."""
    out = []
    n = len(ctrl)
    for i in range(n):
        p0, p1, p2, p3 = ctrl[(i - 1) % n], ctrl[i], ctrl[(i + 1) % n], ctrl[(i + 2) % n]
        for k in range(steps):
            s = k / steps
            s2, s3 = s * s, s * s * s
            out.append((0.5 * (2.0 * p1[0] + (-p0[0] + p2[0]) * s
                               + (2.0 * p0[0] - 5.0 * p1[0] + 4.0 * p2[0] - p3[0]) * s2
                               + (-p0[0] + 3.0 * p1[0] - 3.0 * p2[0] + p3[0]) * s3),
                        0.5 * (2.0 * p1[1] + (-p0[1] + p2[1]) * s
                               + (2.0 * p0[1] - 5.0 * p1[1] + 4.0 * p2[1] - p3[1]) * s2
                               + (-p0[1] + 3.0 * p1[1] - 3.0 * p2[1] + p3[1]) * s3)))
    out.append(out[0])
    return out


def resample(poly, step):
    """Points every `step` (or less) along a polyline, from its start to its end."""
    out = [poly[0]]
    acc = 0.0                                # distance walked since the last kept point
    for a, b in zip(poly, poly[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        if seg <= 1e-9:
            continue
        t = step - acc                       # distance into this segment for the next point
        while t <= seg:
            out.append((a[0] + (b[0] - a[0]) * t / seg, a[1] + (b[1] - a[1]) * t / seg))
            t += step
        acc = seg - (t - step)
    if math.hypot(out[-1][0] - poly[-1][0], out[-1][1] - poly[-1][1]) > 1.0:
        out.append(poly[-1])
    return out


def ramp(a, b, step):
    """3D points from a to b every `step`, rising smoothly (smoothstep in z) like a balloon climb."""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    n = max(2, int(math.ceil(math.sqrt(dx * dx + dy * dy + dz * dz) / step)))
    out = []
    for i in range(n + 1):
        s = i / n
        e = s * s * (3.0 - 2.0 * s)
        out.append((a[0] + dx * s, a[1] + dy * s, a[2] + dz * e))
    return out


def build_route(f, clear):
    """The balloon flight route: WurkRidePoint actors (pbfx_trk_pbfx_balloon_<0000>, tagged
    WurkRidePoint, i:<n>, ride:<id>) along a climb from the balloon row to 300 m, a cruise loop
    reaching toward the bay water and the downtown skyline (3 km legs), and a descent that
    lands on the field. 5 m spacing (3 m on the climb and descent), 300 m cruise raised over
    anything tall traced under it."""
    C = (f.ox, f.oy)
    Z0 = f.oz

    def toward(target, cap):
        dx, dy = target[0] - C[0], target[1] - C[1]
        d = math.hypot(dx, dy) or 1.0
        k = min(d, cap)
        return (C[0] + dx / d * k, C[1] + dy / d * k)

    bay = water_point(clear, C[0], C[1])
    sky = downtown_point()
    Tb = toward(bay, LEG_CAP)
    Ts = toward(sky, LEG_CAP)
    E0 = toward(Tb, 300.0)

    def widened(a, b):
        m = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1.0
        return (m[0] - dy / d * 650.0, m[1] + dx / d * 650.0)   # left of a->b: a rounded triangle

    ctrl = [E0, widened(E0, Tb), Tb, widened(Tb, Ts), Ts, widened(Ts, E0)]
    cruise = resample(catmull_chain(ctrl), STEP_CRUISE)[:-1]   # the closing point repeats E0

    def need(x, y):
        z = CRUISE
        g = clear.ground(x, y)
        if g is not None:
            z = max(z, g - Z0 + CLEAR_MARGIN)
        return z

    req = [(i, need(x, y)) for i, (x, y) in enumerate(cruise) if i % 20 == 0 or i == len(cruise) - 1]
    zper = [CRUISE] * len(cruise)
    for (i0, za), (i1, zb) in zip(req, req[1:]):
        for i in range(i0, i1):
            zper[i] = max(za, zb)
    for i in range(req[-1][0], len(cruise)):
        zper[i] = req[-1][1]

    tx, ty = f.world(0.0, BALLOON_LY)          # take off at the middle balloon
    lxw, lyw = f.world(-700.0, 500.0)          # land on the open lawn
    climb = ramp((tx, ty, Z0), (cruise[0][0], cruise[0][1], Z0 + zper[0]), STEP_CLIMB)
    descent = ramp((cruise[-1][0], cruise[-1][1], Z0 + zper[-1]), (lxw, lyw, Z0), STEP_CLIMB)
    full = climb[:-1] + [(x, y, Z0 + z) for (x, y), z in zip(cruise, zper)] + descent[1:]

    for i, (x, y, z) in enumerate(full):
        p = full[max(i - 1, 0)]
        q = full[min(i + 1, len(full) - 1)]
        yaw = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
        f.b.points.append((f"trk_{RIDE}_{i:04d}", (x, y, yaw, z),
                           ["WurkRidePoint", f"i:{i}", RIDE_TAG]))
    bump("route points", len(full))
    top = max(z for (_x, _y, z) in full) - Z0
    log(f"flight route: {len(full)} WurkRidePoint actors ({RIDE_TAG}), climb to {CRUISE:.0f} cm "
        f"(highest point {top:.0f} cm over the pad), cruise toward the bay at ({bay[0]:.0f}, {bay[1]:.0f}) "
        f"and the skyline at ({sky[0]:.0f}, {sky[1]:.0f}), landing back on the field")


# ------------------------------------------------------------------ the field
def build_pad(b, cx, cy, foot, pad_top):
    """The field ground: soil base and apron, grass pad, kerb ring with a south entrance gap
    (local x -2700..-2100). Built through a Frame so z0/z1 stay honest."""
    tmp = Batch()
    apron = Frame(tmp, cx, cy, 0.0, 0.0)
    apron.box("apron_soil", "soil", 0.0, 0.0, foot, pad_top - 6.0, FIELD_W + 2 * APR, FIELD_D + 2 * APR)
    apron.box("pad_grass", "grass", 0.0, 0.0, pad_top - 6.0, pad_top, FIELD_W, FIELD_D)
    apron.box("kerb_n", "kerb", 0.0, HD - 15.0, foot, pad_top + 25.0, FIELD_W, 30.0)
    apron.box("kerb_w", "kerb", -HW + 15.0, 0.0, foot, pad_top + 25.0, 30.0, FIELD_D)
    apron.box("kerb_e", "kerb", HW - 15.0, 0.0, foot, pad_top + 25.0, 30.0, FIELD_D)
    # south kerb in two pieces, leaving the entrance gap at x -2700..-2100
    apron.box("kerb_s_w", "kerb", -3250.0, -HD + 15.0, foot, pad_top + 25.0, 1100.0, 30.0)
    apron.box("kerb_s_e", "kerb", 850.0, -HD + 15.0, foot, pad_top + 25.0, 5900.0, 30.0)
    b.merge(tmp)
    bump("field pads", 1)
    return pad_top


def build_field(b, clear, cx, cy, foot, pad_top):
    """The whole field on its pad: balloons, bar, lawn seating, entrance, planting, lights, the
    ride station and the flight route."""
    build_pad(b, cx, cy, foot, pad_top)
    f = Frame(b, cx, cy, pad_top, 0.0)

    for i, bx in enumerate(BALLOON_XS):
        balloon(f, f"b{i}", bx, BALLOON_LY, i)

    field_bar(f, 1900.0, -1900.0)

    # lawn seating facing the balloons (north): sofas and a low table mid-field...
    sofa(f, -2600.0, -700.0, 0.0, 0.0)
    sofa(f, -1900.0, -700.0, 0.0, 0.0)
    coffee_table(f, -2250.0, -520.0, 0.0)
    # ...a row of lounge chairs with their feet pointing north at the balloons...
    for lx2 in (-1200.0, -650.0, -100.0, 450.0):
        lounge_chair(f, lx2, -350.0, 0.0, 90.0)
    # ...picnic blankets with low tables on the west lawn...
    for i, (px, py, mk) in enumerate(((-3000.0, -1600.0, "fabric_cream"),
                                      (-2300.0, -1900.0, "fabric_navy"),
                                      (-2900.0, -2300.0, "fabric_teal"))):
        f.box("blanket", mk, px, py, 0.6, 3.6, 210.0, 150.0)
        f.box("blanket_top", "white", px, py, 3.6, 5.0, 190.0, 130.0)
        coffee_table(f, px, py, 5.0)
        bump("picnic blankets")
    # ...and a fire-pit circle on the east lawn with sofas facing in
    firepit(f, 3300.0, -300.0, 0.0)
    sofa(f, 3300.0, 320.0, 0.0, 180.0)
    bench(f, 2700.0, -300.0, 0.0, yaw=270.0)
    bench(f, 3300.0, -950.0, 0.0, yaw=0.0)

    # entrance: stone piers and a lit panel facing south (-y, where guests arrive from)
    for gx in (-2700.0, -2100.0):
        f.box("gate_pylon", "stone", gx, -HD + 60.0, -2.0, 258.0, 60.0, 60.0)
        f.box("gate_cap", "black", gx, -HD + 60.0, 258.0, 274.0, 76.0, 76.0)
        f.boxc("gate_lamp", "bulb_warm", gx, -HD + 28.0, 248.0, 30.0, 4.0, 14.0)
    f.box("gate_beam", "black", -2400.0, -HD + 60.0, 258.0, 280.0, 680.0, 20.0)
    f.box("gate_sign", "black", -2400.0, -HD + 48.0, 280.0, 346.0, 600.0, 10.0)
    f.text("gate_name", FIELD_NAME, -2400.0, -HD + 41.0, 322.0, 36.0, (255, 236, 205), yaw=270.0)
    f.text("gate_sub", FIELD_SUB, -2400.0, -HD + 41.0, 294.0, 22.0, (230, 225, 210), yaw=270.0)
    f.light("gate_light", -2400.0, -HD + 120.0, 300.0, 40.0, 900.0)

    # stone-disc path from the gate north to the lawn seating, lanterns alternating sides
    for i in range(5):
        py = -2400.0 + i * 420.0
        f.cyl("walk_disc", "stone", -2400.0, py, -2.0, 18.0, 70.0)
        bump("walk discs")
    for i, py in enumerate((-2100.0, -1250.0)):
        bollard(f, -2280.0 if i % 2 else -2520.0, py, 0.0)

    # festoon poles over the south lawn seating, wires between their tops
    fest_pts = [(-3000.0, -1000.0), (-1500.0, -1000.0), (-1500.0, -100.0), (-3000.0, -100.0)]
    for (px, py) in fest_pts:
        f.cyl("fest_post", "black", px, py, -2.0, 340.0, 3.5)
        f.cyl("fest_cap", "brass", px, py, 336.0, 342.0, 5.0)
    bump("festoon posts", len(fest_pts))
    for (ax, ay, bx2, by2) in ((-3000.0, -1000.0, -1500.0, -1000.0),
                               (-1500.0, -100.0, -3000.0, -100.0),
                               (-3000.0, -1000.0, -3000.0, -100.0),
                               (-1500.0, -1000.0, -1500.0, -100.0)):
        wx0, wy0 = f.world(ax, ay)
        wx1, wy1 = f.world(bx2, by2)
        festoon(b, wx0, wy0, pad_top + 332.0, wx1, wy1, pad_top + 332.0)

    # planting: corner trees, entrance palms, planters by the bar deck and the balloon row ends
    leaf_tree(f, -3450.0, 2300.0, 0.0, variant=0)
    leaf_tree(f, 3450.0, 2300.0, 0.0, variant=1)
    leaf_tree(f, -3450.0, -400.0, 0.0, variant=2)
    leaf_tree(f, 3450.0, -1650.0, 0.0, variant=3)
    palm_at(f, -2850.0, -2450.0, 0.0, variant=0)
    palm_at(f, -1950.0, -2450.0, 0.0, variant=1)
    planter_bed(f, 1900.0, -1040.0, 0.0, 1600.0, 120.0, variant=0)
    planter_bed(f, -3550.0, 1450.0, 0.0, 120.0, 1400.0, variant=1)
    planter_bed(f, 3550.0, 1450.0, 0.0, 120.0, 1400.0, variant=2)
    bench(f, -2600.0, 480.0, 0.0, yaw=0.0)
    bench(f, 1000.0, 480.0, 0.0, yaw=0.0)
    for (px, py) in ((-2700.0, -2150.0), (-2100.0, -2150.0), (-3400.0, 900.0), (3400.0, 900.0)):
        bollard(f, px, py, 0.0)
    f.light("lawn_light", -2250.0, -550.0, 340.0, 45.0, 1400.0)

    # the ride: the boarding station on the lawn, and the flight route over the bay and the skyline
    ride_station(f, 0.0, 700.0)
    build_route(f, clear)
    return f


# ------------------------------------------------------------------ site search
def tier_of(col, row):
    """Outerness tier of a block: 3 in ring 3's outer columns/rows, 0 in the downtown grid."""
    ct = {"J": 3, "K": 3, "H": 2, "I": 2, "E": 1, "F": 1, "G": 1}.get(col, 0)
    rt = {"N8": 3, "N9": 3, "S9": 3, "S10": 3,
          "N6": 2, "N7": 2, "S7": 2, "S8": 2,
          "N3": 1, "N4": 1, "N5": 1, "S4": 1, "S5": 1, "S6": 1}.get(row, 0)
    return max(ct, rt)


def candidate_blocks():
    """Every block in the shared plan, outermost first, seeded within a tier."""
    blocks = [f"{c}-{r}" for c in OP.ALL_COLS for r in OP.ALL_ROWS]
    return sorted(blocks, key=lambda name: (-tier_of(*name.split("-")), OP.seed(name)))


def try_site(clear, cx, cy, what):
    """Ground, keep-out, clearance and 30 m building checks for a field centred at (cx, cy).
    Returns (foot, pad_top) or None; every rejection is logged."""
    for qx, qy in ((cx - HW - APR, cy - HD - APR), (cx + HW + APR, cy - HD - APR),
                   (cx - HW - APR, cy + HD + APR), (cx + HW + APR, cy + HD + APR), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {what}: inside the River Walk keep-out at ({qx:.0f}, {qy:.0f})")
            return None
    pts = [(cx - HW, cy - HD), (cx + HW, cy - HD), (cx - HW, cy + HD), (cx + HW, cy + HD),
           (cx, cy), (cx - HW, cy), (cx + HW, cy), (cx, cy - HD), (cx, cy + HD)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {what}: no dry ground at ({qx:.0f}, {qy:.0f})")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {what}: ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    foot = min(zs) - 100.0
    pad_top = max(zs) + 11.0
    x0, x1, y0, y1 = cx - HW - APR, cx + HW + APR, cy - HD - APR, cy + HD + APR
    ztop = pad_top + BALLOON_TOP
    near = building_within(clear, x0, x1, y0, y1, foot, ztop, BUILD_DIST)
    if near is not None:
        log(f"skip {what}: building {near[0]} only {near[1]:.0f} cm away (need 3000)")
        return None
    if not clear.is_clear(x0, x1, y0, y1, foot, ztop, what=what):
        return None
    return foot, pad_top


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = None

    blocks = candidate_blocks()
    attempts = []
    for name in blocks:                      # phase 1: block centres
        x0b, x1b, y0b, y1b = OP.block(name)
        attempts.append((f"{name} centre", (x0b + x1b) / 2.0, (y0b + y1b) / 2.0))
    offsets = [(500.0, 500.0), (-500.0, 500.0), (500.0, -500.0), (-500.0, -500.0),
               (500.0, 0.0), (-500.0, 0.0), (0.0, 500.0), (0.0, -500.0)]
    for name in blocks:                      # phase 2: offset inside the same blocks
        x0b, x1b, y0b, y1b = OP.block(name)
        cxb, cyb = (x0b + x1b) / 2.0, (y0b + y1b) / 2.0
        for (ox, oy) in offsets:
            attempts.append((f"{name} offset ({ox:.0f}, {oy:.0f})", cxb + ox, cyb + oy))

    for what, cx, cy in attempts:
        if built is not None:
            break
        got = try_site(clear, cx, cy, what)
        if got is None:
            continue
        foot, pad_top = got
        local = Batch()
        snap = dict(COUNT)
        try:
            build_field(local, clear, cx, cy, foot, pad_top)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"field FAILED at {what}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            continue
        x0, x1 = cx - HW - APR, cx + HW + APR
        y0, y1 = cy - HD - APR, cy + HD + APR
        clear.claim(x0, x1, y0, y1, foot, pad_top + BALLOON_TOP)
        batch.merge(local)
        built = (what, cx, cy, pad_top)
        bump("fields built")
        log(f"built {FIELD_NAME} BALLOON FIELD at {what} ({cx:.0f}, {cy:.0f}, pad top {pad_top:.0f}): "
            f"5 rideable balloons, field bar, lawn seating, ride station, flight route")

    batch.flush()
    if built is None:
        log("ERROR: no open site passed the ground, clearance and 30 m building checks; nothing was built")
    else:
        log(f"done: 1 field at {built[0]} ({built[1]:.0f}, {built[2]:.0f}), {COUNT}")
    log(f"spots not clear: {clear.skipped}")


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
