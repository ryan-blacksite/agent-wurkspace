"""750. par_sunset_amphitheaters (label prefix psamx_, folder City/Paradise/SunsetAmphitheaters).

SWARM.md table row 750, word for word:
    "Sunset amphitheaters on the west shore: stone tiers facing the water, a small stage,
     a bar at the top | psamx_ | City/Paradise/SunsetAmphitheaters |  | open"

Governing section (SWARM.md, "Passes on 662-711 and paradise layer 6 (717-758, Dec 13)"),
word for word: "739-758 are add-only hangouts for every family, with the same rules as
697-716: own prefix and folder, city_clear.Clearance before every piece, stand on
clear.ground(x, y), skip and log where that finds nothing, invented names, no people,
no real brands, no browns on furniture, never Ryan's tower, clear of every earlier
job's pieces. ... Anything in the bay stays clear of every boat lane. Every RULES.md
pass holds. No final pass."  Ryan's utopia rule (top of SWARM.md): "We need to remember
this needs to be utopia. Tons of places to hang out like clubs, bars, pubs, lounges
rooftop views (like Athens!) ... This is a virtual world!"  City build-out look
(SWARM.md / RULES.md): whites, light and mid greys, glass, brushed and dark metal,
dark greys and blacks; no browns on anything new; real proportions.

What it builds and where (found at run time, nothing guessed in advance): up to two
sunset amphitheaters on the west-facing far shore across the bay - dry land east and
north-east of the bay water, so each theater's tiers face west over the water toward
the sunset. That is the reading par_sunset_piers (job 639) used for its west-facing
shore anchors and beach_far_coast / coast_houses (jobs 321 / 51) used for far-coast
siting, and it is the only shore where a 32 x 36 m stone terrace fits clear: the
mainland west shore is the 9 m west boardwalk deck (x 5600..6500) in front of the
bayfront park, whose lawn beds between the park walks are only 16.5-19 m wide
(out_park.py), and the east pad's west waterfront blocks are built out with Neon
District podiums (bayx_east_towers.py). Site search walks radial spokes from open
bay water (the beach_far_coast.py recipe, simplified), keeping only spokes whose
shore faces west (facing vector has a westward component), beyond the pads and the
south lot (radius 42 km or more), outside the NE sea-channel wedge (heading 40 deg,
city_ocean.py), outside district_plan.PORT_SEARCH, clear of the River Walk keep-out
(rw_keepout.py) and at least 70 m from every coast-house instance. A candidate then
needs dry traced ground at every sample of its 32 x 36 m footprint (spread at most
650 cm, terrace top at least 150 cm over the water) and open water just seaward of
its front edge, and finally a clear city_clear footprint box. Anything failing a
test is skipped and logged; the first two candidates that pass, at least 12 km
apart, are built. If none passes, nothing is built and the log says so.

Each amphitheater (label prefix psamx_, folder City/Paradise/SunsetAmphitheaters;
existing materials and meshes only, no new assets, nothing hidden, nothing removed
except its own prefix):
- a stone foundation ring and terrace slab set on the traced ground (the downhill
  face reads as a retaining wall), stone parapets with dark caps on both sides and
  behind the bar, a glass rail along the front promenade;
- a small raised stage at the water edge (dark deck top, lit invented-name panel on
  its audience fascia, LED nosing, corner steps, footlights, monitor wedges, drum
  riser with kit, keyboard and bench, three mic stands, amp stacks, instrument
  cases) with two lighting columns flanking it and speaker stacks angled in over
  the orchestra floor - open to the water behind the performers, no backdrop wall,
  so the audience sees the act against the sunset;
- six stone seating tiers in two segments split by a central stepped aisle with
  warm aisle lights, dark nosing strips and fabric seat pads on every tier;
- a bar at the top, on a raised platform behind the highest tier at the same level:
  stone counter with a dark top, brass foot rail and five stools, a back bar with
  glass backing, three lit bottle shelves and a worktop bottle row, taps, two high
  tables, a standing menu board, a slatted pergola roof on four posts with a lit
  invented-name fascia, and palms at its corners;
- planting and life: two planter beds with shrubs and flower dots along the
  orchestra floor,
  two leafy trees in stone grates at the front corners, real park benches facing
  the stage and facing the water, blankets on the orchestra floor, festoon strings
  on poles over the tiers and out to the bar pergola, and three shadowless warm
  point lights per theater (the rest of the night glow is emissive). No people, no
  real brands, no browns.

Safety: the ONLY actors ever destroyed are psamx_* from a previous run of this
script (destroyed only after every reused material and mesh has loaded, so a
missing asset leaves a previous build intact). Nothing existing is moved, hidden,
re-materialled or deleted; nothing is hidden by this job. Every footprint passes
Clearance.is_clear (allow_water=True, the far-coast precedent: the shore is dry
land inside city_clear's coarse bay-water rectangles, and the dry-ground plus
open-water sampling above is the real water guard) before anything is placed for
that site, and the site box is claimed afterwards. Built centers keep 12 km apart.

Run in the live editor (PC session only):
    py "Scripts/par_sunset_amphitheaters.py"
Log: par_sunset_amphitheaters.txt next to this script. Safe to re-run.
Units are centimetres, z is up. Bay water z -3750 (tower_city_bay.WZ / city_plan).
Local frame per site: origin at the site centre on the terrace floor, +lx toward
the water (stage, then sunset), +ly along the shore, lz up from the terrace floor.
Model: Muse Ember 1.1 Free
"""

import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else None
if HERE and HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402
import rw_keepout as RWK  # noqa: E402

P = "psamx_"
FOLDER = "City/Paradise/SunsetAmphitheaters"

WZ = -3750.0                      # bay water surface
HALF_D = 1600.0                   # site half-depth along lx (32 m terrace)
HALF_W = 1800.0                   # site half-width along ly (36 m terrace)
MAX_SITES = 2
MIN_SEP = 12000.0                 # built centres keep this far apart
MAX_SPREAD = 650.0                # max traced ground spread under a site (cm)
MIN_TERRACE_OVER_WATER = 150.0    # terrace top at least this far over the water
HOUSE_KEEP = 7000.0               # centre at least this far from a coast house
CLAIM_OVER = 1300.0               # clearance box height over the terrace top

# Spokes tried, most west-facing first. A spoke at angle theta reaches land at
# radius r; the theater there faces yaw theta+180 (back toward the bay centre).
# West-facing means cos(yaw) < -0.35, i.e. cos(theta) > 0.35. The NE sea channel
# (heading 40 deg) is excluded separately in evaluate_candidate.
THETAS = (0.0, 5.0, -5.0, 10.0, -10.0, -20.0, -30.0, 65.0, -40.0, 70.0, -35.0, -15.0)
CHANNEL_HC = 40.0
CHANNEL_EXCL = 22.0               # degrees either side of the channel heading
CHANNEL_R = 36000.0               # channel falloff starts this far out

# World rectangles (x0, x1, y0, y1) a centre may never fall in, expanded past the
# built piece: the east (Neon) pad, the held south lot, the north (Marina) pad.
EXCL_RECTS = [
    ("east pad", 23000.0, 41000.0, -11000.0, 13000.0),
    ("south lot", 5500.0, 31000.0, -41000.0, -8000.0),
    ("north pad", -5000.0, 10000.0, 23000.0, 41000.0),
]
HOUSE_PREFIXES = ("coastx_", "promx_house_", "promx_garage_", "promx_basement_",
                  "bay_coast_coast_house_")

SITE_NAMES = [("LUMEN COVE THEATRE", "LUMEN COVE BAR"),
              ("DUSKHOLM SHELL", "DUSKHOLM BAR")]
ACCENTS = ["fabric_teal", "fabric_navy"]

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. Every path was checked under
# unreal/Content/ on this branch.
MATS = {
    "white": [PLZ + "M_PLZ_White", RB + "M_RBT_Render"],
    "stonewhite": [BAY + "MI_Bay_StoneWhite", PLZ + "M_PLZ_White"],
    "stone": [PLZ + "M_PLZ_Stone", SF + "MI_SF_StoneLight"],
    "stonelight": [SF + "MI_SF_StoneLight", PLZ + "M_PLZ_Stone"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "pave": [PD + "MI_ParkX_Pave", PLZ + "M_PLZ_Stone"],
    "darkstone": [RB + "M_RB_DarkStone", PLZ + "M_PLZ_Stone"],
    "black": [PLZ + "M_PLZ_Black", LX + "M_Lifex_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "blackmetal": [SF + "M_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", "/Game/City/Rooftops/M_Roof_Glass"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber", LX + "M_Lifex_BulbWarm"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_teal": [LX + "M_Lifex_AwningTeal"],
    "planter": [LX + "M_Lifex_PlanterStone", PLZ + "M_PLZ_Stone"],
    "soil": [LX + "M_Lifex_Soil"],
    "trunk": [PLZ + "M_PLZ_Trunk"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "bloom": [PD + "M_ParkX_Bloom", LX + "M_Lifex_FlowerWhite"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "bench_slat": [PD + "M_ParkX_BenchSlat", PLZ + "M_PLZ_White"],
    "bench_metal": [PD + "M_ParkX_BlackMetal", LX + "M_Lifex_Black"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
    "leaf_a": "/Game/Bay/ParkDetail/SM_ParkX_LeafA",
    "leaf_b": "/Game/Bay/ParkDetail/SM_ParkX_LeafB",
    "bench_seat": "/Game/Bay/ParkDetail/SM_ParkX_SlatSeat",
    "bench_back": "/Game/Bay/ParkDetail/SM_ParkX_SlatBack",
    "bench_bar": "/Game/Bay/ParkDetail/SM_ParkX_Bar",
}
MESH_BOUNDS = {}          # mesh key -> (bounds size, bounds centre) at scale 1
LEAF_MESH = {"leaf": "leaf_a", "leaf2": "leaf_b"}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

LOG = []
COUNT = {}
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


M = {}


def load_materials():
    """Existing materials and meshes only. A key with nothing loadable stops the run
    before anything is destroyed (RULES checklist item 8)."""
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
    for key in LEAF_MESH.values():
        sm = unreal.load_asset(MESHES[key])
        try:
            bb = sm.get_bounding_box()
            MESH_BOUNDS[key] = ((bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z),
                                ((bb.max.x + bb.min.x) / 2.0, (bb.max.y + bb.min.y) / 2.0,
                                 (bb.max.z + bb.min.z) / 2.0))
        except Exception as e:  # noqa: BLE001
            log(f"mesh {key}: bounds not read ({e}); the ellipsoid foliage fallback is used")
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing materials and {len(MESHES)} existing meshes loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh {mesh} did not load for {label}")
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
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
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    NOTE: box/cyl/ell take CENTRE positions and full sizes (engine-centred 100 cm
    shapes); Frame.box/cyl below take bottom/top heights. They must not be mixed up."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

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

    def mesh(self, label, key, x, y, z, yaw, scale, sy=None, sz=None, mk=None):
        """A kit mesh instance in world coords. z is the mesh ORIGIN height: the base
        for palm/shrub (base-pivot meshes), the centre for the bench parts."""
        sy = scale if sy is None else sy
        sz = scale if sz is None else sz
        self._put(label, MESHES[key], mk, xform(x, y, z, yaw, 0.0, 0.0, scale, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def snapshot(self):
        return {k: len(v) for k, v in self.q.items()}

    def rollback(self, snap):
        for k in list(self.q):
            if k not in snap:
                del self.q[k]
            else:
                del self.q[k][snap[k]:]

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(),
                                            key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
            ism_actor(f"{label}_{mk or 'mesh'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces
    (0 faces +x, 90 faces +y)."""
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
    try:
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(label if label.startswith(P) else P + label)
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
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (toward the water), ly left, z up from oz.
    box/cyl take local bottom/top heights (z0..z1); boxc/cylc/rod take a centre
    height. Sizes sx (local x) and sy (local y) are full sizes in cm."""

    def __init__(self, b, ox, oy, yaw=0.0, oz=0.0):
        self.b, self.ox, self.oy, self.yaw, self.oz = b, ox, oy, yaw, oz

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
        """A cylinder centred at (lx, ly, zc): pitch 90 lays it along local x,
        roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, lx, ly, zc, yaw=0.0, scale=1.0, sy=None, sz=None, mk=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, self.oz + zc, self.yaw + yaw, scale, sy=sy, sz=sz, mk=mk)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw, self.oz + dz)


# ------------------------------------------------------------------ small builders
def festoon(b, p0, p1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two world points (above head height)."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, hl))
        b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, yaw, pitch)
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


def stool(f, lx, ly, z0, mk, face=-1.0):
    """A bar stool: fabric seat, steel post, disc foot, low backrest behind the
    sitter. face -1 sits facing local -lx (backrest on the +lx side); face +1 the
    other way round."""
    f.cyl("stool_seat", mk, lx, ly, z0 + 62.0, z0 + 70.0, 24.0)
    f.cyl("stool_post", "steel", lx, ly, z0 + 6.0, z0 + 62.0, 4.0)
    f.cyl("stool_foot", "steel", lx, ly, z0, z0 + 6.0, 19.0)
    f.box("stool_back", mk, lx - face * 26.0, ly, z0 + 70.0, z0 + 104.0, 6.0, 44.0)
    bump("stools")


def bench(f, lx, ly, z0, yaw=0.0):
    """A park bench on real meshes (the out_park recipe): five composite seat slats,
    two back slats and chamfered black bar frames. Backrest on the frame's -ly side,
    so it faces the frame's +ly; 220 cm long (the 180 cm slats stretched to match)."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(5):
        bf.mesh("bench_seat", "bench_seat", 0.0, -20.0 + k * 10.5, 46.0, 90.0, 1.0,
                sy=1.2222, mk="bench_slat")
    for k in range(2):
        bf.mesh("bench_back", "bench_back", 0.0, -26.0, 64.0 + k * 11.0, 90.0, 1.0,
                sy=1.2222, mk="bench_slat")
    for sg in (-1.0, 1.0):
        bf.mesh("bench_leg", "bench_bar", sg * 98.0, 22.0, 22.0, 0.0, 0.06,
                sy=0.05, sz=0.44, mk="bench_metal")
        bf.mesh("bench_leg", "bench_bar", sg * 98.0, -26.0, 39.0, 0.0, 0.06,
                sy=0.05, sz=0.78, mk="bench_metal")
        bf.mesh("bench_rail", "bench_bar", sg * 98.0, -2.0, 42.0, 0.0, 0.04,
                sy=0.52, sz=0.04, mk="bench_metal")
    bf.mesh("bench_backrail", "bench_bar", 0.0, -30.0, 76.0, 0.0, 2.0,
            sy=0.035, sz=0.04, mk="bench_metal")
    bump("benches")


def palm_at(f, rng, lx, ly, z0, scale=None):
    """A palm in a low round stone planter ring, with a shrub at its foot."""
    s = scale or rng.uniform(0.95, 1.3)
    f.cyl("palm_ring", "planter", lx, ly, z0, z0 + 16.0, 78.0)
    f.cyl("palm_soil", "soil", lx, ly, z0 + 16.0, z0 + 20.0, 66.0)
    f.mesh("palm", "palm", lx, ly, z0 + 18.0, rng.uniform(0.0, 360.0), s)
    f.mesh("shrub", "shrub", lx + 105.0, ly + 40.0, z0, rng.uniform(0.0, 360.0),
           rng.uniform(0.55, 0.75))
    bump("palms")


def shrub_at(f, rng, lx, ly, z0, scale=0.8):
    f.mesh("shrub", "shrub", lx, ly, z0, rng.uniform(0.0, 360.0), scale * rng.uniform(0.9, 1.15))
    bump("shrubs")


def flower_dot(f, rng, lx, ly, z0):
    mk = rng.choice(("bloom", "flower_white", "flower_red", "flower_gold"))
    f.ell("flower", mk, lx, ly, z0 + 7.0, 9.0, 9.0, 7.0)
    bump("flower dots")


def leaf_mass(b, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
    """A foliage mass in world coords: the real ParkX leaf-card cluster (SM_ParkX_LeafA/B)
    scaled to the ellipsoid it replaces, when its mesh bounds read; otherwise the ellipsoid."""
    key = LEAF_MESH.get(mk)
    if key is not None and key in MESH_BOUNDS:
        size, centre = MESH_BOUNDS[key]
        if min(size) > 1.0:
            sx, sy, sz = 2.0 * rx / size[0], 2.0 * ry / size[1], 2.0 * rz / size[2]
            r = math.radians(yaw)
            ox, oy = centre[0] * sx, centre[1] * sy
            b.mesh(label, key, x - (math.cos(r) * ox - math.sin(r) * oy),
                   y - (math.sin(r) * ox + math.cos(r) * oy), z - centre[2] * sz,
                   yaw, sx, sy=sy, sz=sz, mk=mk)
            return
    b.ell(label, mk, x, y, z, rx, ry, rz, yaw=yaw)


def leaf_tree(f, rng, lx, ly, z0, scale=None):
    """A small leafy tree in a round stone grate: trunk, limbs and a crown of leaf clusters."""
    s = scale or rng.uniform(0.9, 1.2)
    f.cyl("tree_grate", "darkmetal", lx, ly, z0, z0 + 8.0, 78.0)
    f.cyl("tree_soil", "soil", lx, ly, z0 + 8.0, z0 + 12.0, 66.0)
    f.cyl("tree_trunk", "trunk", lx, ly, z0 + 12.0, z0 + 190.0 * s, 11.0 * s)
    for a in (30.0, 150.0, 270.0):
        cx, cy = rel(0.0, 0.0, a, 55.0 * s, 0.0)
        wx, wy = f.world(lx + cx, ly + cy)
        f.b.box("tree_limb", "trunk", wx, wy, f.oz + z0 + 150.0 * s, 7.0 * s, 7.0 * s,
                90.0 * s, yaw=f.yaw + a, pitch=-28.0)
    for k in range(6):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(30.0, 95.0) * s
        cx, cy = rel(0.0, 0.0, a, rr, rng.uniform(-30.0, 30.0))
        wx, wy = f.world(lx + cx, ly + cy)
        leaf_mass(f.b, "tree_crown", "leaf" if k % 2 == 0 else "leaf2", wx, wy,
                  f.oz + z0 + rng.uniform(210.0, 300.0) * s,
                  rng.uniform(55.0, 85.0) * s, rng.uniform(50.0, 75.0) * s,
                  rng.uniform(45.0, 65.0) * s, yaw=rng.uniform(0.0, 180.0))
    bump("trees")


def planter_bed(f, rng, lx, ly, z0, sx, sy):
    """A low stone planter with soil, shrubs and flower dots (no two surfaces coplanar).
    Shrubs run along the longer side."""
    f.box("plant_wall", "planter", lx, ly, z0, z0 + 42.0, sx, sy)
    f.box("plant_soil", "soil", lx, ly, z0 + 42.0, z0 + 48.0, sx - 24.0, sy - 24.0)
    if sx >= sy:
        n = max(1, int(sx / 220.0))
        for i in range(n):
            px = lx - sx / 2.0 + (i + 0.5) * (sx / n)
            shrub_at(f, rng, px, ly, z0 + 48.0, scale=rng.uniform(0.7, 0.95))
            if (i + int(abs(ly))) % 2 == 0:
                flower_dot(f, rng, px + 70.0, ly + 20.0, z0 + 48.0)
    else:
        n = max(1, int(sy / 220.0))
        for i in range(n):
            py = ly - sy / 2.0 + (i + 0.5) * (sy / n)
            shrub_at(f, rng, lx, py, z0 + 48.0, scale=rng.uniform(0.7, 0.95))
            if (i + int(abs(lx))) % 2 == 0:
                flower_dot(f, rng, lx + 20.0, py + 70.0, z0 + 48.0)
    bump("planter beds")


def glass_rail_front(f, tag, lx, ly0, ly1, z0):
    """A frameless glass balustrade along local y at (lx) on the front promenade:
    posts, a steel shoe and a glass panel."""
    n = max(1, int(round((ly1 - ly0) / 300.0)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}rail_post", "steel", lx, ly, z0, z0 + 100.0, 8.0, 8.0)
    f.box(f"{tag}rail_shoe", "steel", lx, (ly0 + ly1) / 2.0, z0, z0 + 12.0, 12.0, abs(ly1 - ly0))
    f.box(f"{tag}rail_glass", "glass", lx, (ly0 + ly1) / 2.0, z0 + 12.0, z0 + 100.0, 4.0, abs(ly1 - ly0))


def speaker_stack(f, tag, lx, ly, z0):
    """A two-box PA stack on the orchestra floor, cones facing the tiers (-lx)."""
    f.box(f"{tag}spk_low", "black", lx, ly, z0, z0 + 95.0, 65.0, 75.0)
    f.box(f"{tag}spk_up", "black", lx, ly, z0 + 95.0, z0 + 190.0, 65.0, 75.0)
    for zc in (48.0, 142.0):
        f.rod(f"{tag}spk_cone", "darkmetal", lx - 36.0, ly, z0 + zc, 8.0, 21.0, pitch=90.0)
    bump("speaker stacks")


def mic_stand(f, tag, lx, ly, z0):
    f.cyl(f"{tag}mic_base", "blackmetal", lx, ly, z0, z0 + 3.0, 13.0)
    f.cyl(f"{tag}mic_post", "blackmetal", lx, ly, z0 + 3.0, z0 + 160.0, 2.2)
    f.ell(f"{tag}mic_head", "black", lx, ly, z0 + 166.0, 5.0, 5.0, 8.0)
    bump("mic stands")


# ------------------------------------------------------------------ the amphitheater
def build_amphitheater(bt, plan, idx, name, bar_name, accent):
    """One sunset amphitheater in the site frame of plan: origin at the site centre,
    terrace floor at plan['T'] (the frame oz), +lx toward the water."""
    tag = f"s{idx + 1}_"
    seed = (int(round(plan["ox"])) * 73856093 ^ int(round(plan["oy"])) * 19349663) & 0x7FFFFFFF
    rng = random.Random(seed)
    f = Frame(bt, plan["ox"], plan["oy"], plan["yaw"], plan["T"])
    zlo = plan["min_g"] - 100.0 - plan["T"]      # foundation bottom, local z (negative)

    # foundation ring walls, slab and the exposed paver zones (orchestra floor and
    # the strip behind the stage); tiers, stage and bar platform sit on the slab
    f.box(f"{tag}found_f", "stone", HALF_D, 0.0, zlo, -7.0, 120.0, 2 * HALF_W + 240.0)
    f.box(f"{tag}found_b", "stone", -HALF_D, 0.0, zlo, -7.0, 120.0, 2 * HALF_W + 240.0)
    f.box(f"{tag}found_l", "stone", 0.0, HALF_W, zlo, -7.0, 2 * HALF_D - 120.0, 120.0)
    f.box(f"{tag}found_r", "stone", 0.0, -HALF_W, zlo, -7.0, 2 * HALF_D - 120.0, 120.0)
    f.box(f"{tag}slab", "concrete", 0.0, 0.0, -37.0, -5.0, 2 * HALF_D, 2 * HALF_W - 48.0)
    for (lx0, lx1) in ((0.0, 600.0), (1400.0, 1600.0)):
        nx = max(1, int(round((lx1 - lx0) / 110.0)))
        ny = max(1, int(round((2 * HALF_W - 48.0) / 110.0)))
        for i in range(nx):
            for j in range(ny):
                f.boxc(f"{tag}paver", "pave",
                       lx0 + (i + 0.5) * (lx1 - lx0) / nx,
                       -(HALF_W - 24.0) + (j + 0.5) * (2 * HALF_W - 48.0) / ny,
                       -2.5, (lx1 - lx0) / nx - 2.0, (2 * HALF_W - 48.0) / ny - 2.0, 5.0)
    # side parapets with dark caps, on the foundation walls (top -7), tiers and
    # platform butted against their inner faces at ly +-1776; back parapet behind
    # the bar, on its platform
    for sgn in (-1.0, 1.0):
        f.box(f"{tag}par_side", "stonewhite", 0.0, sgn * (HALF_W - 12.0), -7.0, 55.0, 2 * HALF_D, 24.0)
        f.box(f"{tag}par_side_cap", "darkmetal", 0.0, sgn * (HALF_W - 12.0), 55.0, 63.0, 2 * HALF_D, 32.0)
    f.box(f"{tag}par_back", "stonewhite", -HALF_D + 12.0, 0.0, 276.0, 331.0, 24.0, 2 * HALF_W - 48.0)
    f.box(f"{tag}par_back_cap", "darkmetal", -HALF_D + 12.0, 0.0, 331.0, 339.0, 32.0, 2 * HALF_W - 40.0)
    bump("terraces")

    # six stone tiers, two segments either side of the central aisle; dark nosing
    # strip proud of each tread front, fabric pads, aisle steps and aisle lights
    for i in range(1, 7):
        top = 45.0 * i
        lx_c = -(i - 0.5) * 170.0
        lx_front = lx_c + 85.0
        for sgn in (-1.0, 1.0):
            seg = (HALF_W - 24.0) - 260.0          # tier ends butt the parapet inner face
            ly_c = sgn * (260.0 + seg / 2.0)
            f.box(f"{tag}tier", "stone", lx_c, ly_c, -5.0, top, 170.0, seg)
            f.box(f"{tag}tier_nose", "darkstone", lx_front - 12.5, ly_c, top - 6.0, top + 1.5, 25.0, seg)
            ly = -1690.0
            while ly <= 1690.0:
                if abs(ly) >= 300.0:
                    f.box(f"{tag}cushion", accent, lx_c - 30.0, ly, top, top + 12.0, 80.0, 55.0)
                ly += 70.0
            f.box(f"{tag}aisle_led", "bulb_warm", lx_c + 70.0, sgn * 266.0, top, top + 6.0, 30.0, 12.0)
        f.box(f"{tag}aisle_step", "stonelight", lx_c, 0.0, -5.0, top, 170.0, 520.0)
        bump("tiers")

    # bar platform behind the top tier, its top level with the top tier (butted
    # edge to edge at lx -1020, no overlap), with its own paving slab
    f.box(f"{tag}bar_plat", "stone", -1310.0, 0.0, -5.0, 270.0, 580.0, 2 * HALF_W - 48.0)
    f.box(f"{tag}bar_pave", "pave", -1310.0, 0.0, 270.0, 276.0, 560.0, 2 * HALF_W - 68.0)

    # ---- the bar (bf origin at the bar centre on the platform top, z0 = platform)
    bf = f.sub(-1340.0, 0.0, 0.0, 276.0)
    bf.box(f"{tag}bar_counter", "stonewhite", 20.0, 0.0, 0.0, 105.0, 70.0, 2300.0)
    bf.box(f"{tag}bar_top", "black", 20.0, 0.0, 105.0, 113.0, 115.0, 2420.0)
    bf.box(f"{tag}bar_led", "bulb_warm", 58.0, 0.0, 92.0, 98.0, 6.0, 2200.0)
    bf.rod(f"{tag}bar_rail", "brass", 105.0, 0.0, 32.0, 2300.0, 3.0, roll=90.0)
    for ry in (-800.0, 0.0, 800.0):
        bf.box(f"{tag}bar_railarm", "brass", 80.0, ry, 29.0, 35.0, 50.0, 6.0)
    for sy in (-820.0, -410.0, 0.0, 410.0, 820.0):
        stool(bf, 160.0, sy, 0.0, accent)
    bf.box(f"{tag}bar_cab", "darkmetal", -180.0, 0.0, 0.0, 95.0, 60.0, 2200.0)
    bf.box(f"{tag}bar_work", "stonewhite", -180.0, 0.0, 95.0, 102.0, 85.0, 2320.0)
    bf.box(f"{tag}bar_glass", "glass", -212.0, 0.0, 102.0, 250.0, 4.0, 2200.0)
    for i in range(12):                       # bottles on the worktop, against the glass
        by = -990.0 + i * 180.0
        bf.cyl(f"{tag}bar_bottle", "bottle" if i % 3 else "glass", -195.0, by, 102.5, 126.5, 4.5)
    for zi in (128.0, 172.0, 216.0):
        bf.box(f"{tag}bar_shelf", "darkmetal", -195.0, 0.0, zi, zi + 6.0, 36.0, 2100.0)
        for i in range(12):
            by = -990.0 + i * 180.0 + (18.0 if int(zi) % 2 else 0.0)
            bf.cyl(f"{tag}bar_bottle", "glass" if (i + int(zi)) % 3 else "bottle",
                   -195.0, by, zi + 6.5, zi + 30.5, 4.5)
    bf.box(f"{tag}bar_pelmet", "blackmetal", -195.0, 0.0, 250.0, 274.0, 50.0, 2300.0)
    bf.box(f"{tag}bar_backled", "bulb_warm", -172.0, 0.0, 244.0, 250.0, 6.0, 2100.0)
    for ty in (-300.0, 300.0):
        bf.cyl(f"{tag}bar_tap", "brass", 35.0, ty, 113.0, 135.0, 3.0)
        bf.box(f"{tag}bar_taphandle", "black", 35.0, ty, 135.0, 147.0, 6.0, 10.0)
    # pergola over the bar terrace: posts, perimeter beams, open slats, lit fascia
    for px in (220.0, -220.0):
        for py in (-1650.0, 1650.0):
            bf.box(f"{tag}perg_post", "blackmetal", px, py, 0.0, 300.0, 14.0, 14.0)
    bf.box(f"{tag}perg_beam_f", "blackmetal", 220.0, 0.0, 300.0, 316.0, 16.0, 3440.0)
    bf.box(f"{tag}perg_beam_b", "blackmetal", -220.0, 0.0, 300.0, 316.0, 16.0, 3440.0)
    for sgn in (-1.0, 1.0):
        bf.box(f"{tag}perg_beam_s", "blackmetal", 0.0, sgn * 1650.0, 300.0, 316.0, 456.0, 16.0)
    sy = -1640.0
    while sy <= 1640.0:
        bf.box(f"{tag}perg_slat", "darkmetal", 0.0, sy, 316.0, 324.0, 456.0, 12.0)
        sy += 45.0
    bf.box(f"{tag}bar_fascia", "black", 232.0, 0.0, 252.0, 300.0, 10.0, 1900.0)
    bf.text(f"{tag}bar_name", bar_name, 240.0, 0.0, 276.0, 34.0, (255, 236, 205), yaw=0.0)
    for sgn in (-1.0, 1.0):                   # high tables with stools at the ends
        bf.cyl(f"{tag}table_top", "stonewhite", 90.0, sgn * 1420.0, 102.0, 108.0, 55.0)
        bf.cyl(f"{tag}table_ped", "steel", 90.0, sgn * 1420.0, 6.0, 102.0, 5.0)
        bf.cyl(f"{tag}table_foot", "steel", 90.0, sgn * 1420.0, 0.0, 6.0, 28.0)
        stool(bf, 175.0, sgn * 1420.0, 0.0, accent)
        stool(bf, 5.0, sgn * 1420.0, 0.0, accent, face=1.0)
    mf = bf.sub(-60.0, -1420.0, 0.0, 0.0)     # standing menu board by the counter end
    for sgn in (-1.0, 1.0):
        mf.box(f"{tag}menu_post", "black", 0.0, sgn * 55.0, 0.0, 150.0, 8.0, 8.0)
    mf.box(f"{tag}menu", "glow_warm", 0.0, 0.0, 60.0, 165.0, 6.0, 130.0)
    mf.text(f"{tag}menu_text", "DRINKS", 6.0, 0.0, 112.0, 11.0, (60, 38, 20), yaw=0.0)
    for sgn in (-1.0, 1.0):                   # palms at the bar platform front corners
        palm_at(bf, rng, 190.0, sgn * 1550.0, 0.0, scale=1.0)
    bf.light(f"{tag}bar_light", 120.0, 0.0, 260.0, 120.0, 1300.0)
    bump("bars")

    # ---- the small stage at the water edge, open behind to the sunset
    f.box(f"{tag}stage_body", "concrete", 1000.0, 0.0, -5.0, 77.0, 800.0, 2300.0)
    f.box(f"{tag}stage_top", "black", 1000.0, 0.0, 77.0, 95.0, 780.0, 2280.0)
    f.box(f"{tag}stage_sign", "black", 594.0, 0.0, 18.0, 82.0, 12.0, 1250.0)
    f.text(f"{tag}stage_name", name, 585.0, 0.0, 50.0, 30.0, (255, 236, 205), yaw=180.0)
    f.box(f"{tag}stage_led", "bulb_warm", 605.0, 0.0, 86.0, 92.0, 10.0, 2200.0)
    for sgn in (-1.0, 1.0):                   # stage steps down to the orchestra floor
        f.box(f"{tag}stage_step_a", "stone", 555.0, sgn * 820.0, -5.0, 60.0, 90.0, 300.0)
        f.box(f"{tag}stage_step_b", "stone", 465.0, sgn * 820.0, -5.0, 30.0, 90.0, 300.0)
    SFZ = 95.0                                # stage deck top, local z
    for i in range(5):                        # footlights along the stage front
        fy = -880.0 + i * 440.0
        f.box(f"{tag}footlight", "black", 640.0, fy, SFZ, SFZ + 14.0, 24.0, 30.0)
        f.ell(f"{tag}footlight_glow", "bulb_amber", 640.0, fy, SFZ + 17.0, 8.0, 8.0, 5.0)
    bump("footlights", 5)
    for sg in (-1.0, 1.0):                    # monitor wedges at the stage front
        f.box(f"{tag}monitor", "black", 700.0, sg * 380.0, SFZ, SFZ + 33.0, 60.0, 90.0)
        f.boxc(f"{tag}monitor_top", "darkmetal", 700.0, sg * 380.0, SFZ + 45.0, 70.0, 90.0, 8.0, pitch=-28.0)
    bump("monitors", 2)
    # drum kit on its riser, stage left (audience right)
    f.box(f"{tag}riser", "concrete", 1180.0, -720.0, SFZ, SFZ + 22.0, 240.0, 340.0)
    f.rod(f"{tag}kick", "darkmetal", 1170.0, -720.0, SFZ + 56.0, 60.0, 34.0, pitch=90.0)
    f.rod(f"{tag}kick_head", "fabric_cream", 1138.0, -720.0, SFZ + 56.0, 4.0, 30.0, pitch=90.0)
    f.cyl(f"{tag}snare", "fabric_cream", 1060.0, -520.0, SFZ + 45.0, SFZ + 59.0, 19.0)
    f.cyl(f"{tag}snare_stand", "steel", 1060.0, -520.0, SFZ, SFZ + 45.0, 2.0)
    for cy in (-880.0, -560.0):
        f.cyl(f"{tag}cym_stand", "steel", 1080.0, cy, SFZ + 22.0, SFZ + 95.0, 2.0)
        f.cyl(f"{tag}cymbal", "brass", 1080.0, cy, SFZ + 95.0, SFZ + 98.0, 25.0)
    bump("drum kits")
    # keyboard and bench, stage right
    f.box(f"{tag}keys_body", "black", 1120.0, 680.0, SFZ + 72.0, SFZ + 80.0, 50.0, 160.0)
    for sgn in (-1.0, 1.0):
        f.box(f"{tag}keys_leg", "blackmetal", 1120.0, 680.0 + sgn * 60.0, SFZ, SFZ + 72.0, 40.0, 10.0)
    f.box(f"{tag}keys_bench", "black", 1010.0, 680.0, SFZ + 48.0, SFZ + 56.0, 35.0, 90.0)
    for sgn in (-1.0, 1.0):
        f.box(f"{tag}keys_bench_leg", "blackmetal", 1010.0, 680.0 + sgn * 32.0, SFZ, SFZ + 48.0, 30.0, 8.0)
    bump("keyboards")
    for my in (-450.0, 0.0, 450.0):
        mic_stand(f, tag, 880.0, my, SFZ)
    for sgn in (-1.0, 1.0):                   # amp stacks at the stage back corners
        f.box(f"{tag}amp_low", "black", 1270.0, sgn * 980.0, SFZ, SFZ + 55.0, 55.0, 75.0)
        f.box(f"{tag}amp_up", "black", 1270.0, sgn * 980.0, SFZ + 55.0, SFZ + 105.0, 55.0, 75.0)
        f.box(f"{tag}amp_grille", "darkmetal", 1241.0, sgn * 980.0, SFZ + 10.0, SFZ + 45.0, 4.0, 60.0)
        f.box(f"{tag}case", "black", 780.0, sgn * 1020.0, SFZ, SFZ + 22.0, 95.0, 55.0)
        f.box(f"{tag}case_lid", "darkmetal", 780.0, sgn * 1020.0, SFZ + 22.0, SFZ + 26.0, 95.0, 50.0)
    bump("amp stacks", 2)
    # lighting columns flanking the stage, lamps facing the performers
    for sgn in (-1.0, 1.0):
        f.cyl(f"{tag}lightcol", "blackmetal", 1330.0, sgn * 1280.0, -5.0, 520.0, 6.0)
        f.box(f"{tag}lighthead", "black", 1330.0, sgn * 1280.0, 520.0, 560.0, 30.0, 60.0)
        for off in (-20.0, 0.0, 20.0):
            f.ell(f"{tag}lightlamp", "bulb_warm", 1312.0, sgn * 1280.0 + off, 540.0, 6.0, 8.0, 10.0)
    bump("light columns", 2)
    speaker_stack(f, tag, 470.0, -1450.0, 0.0)
    speaker_stack(f, tag, 470.0, 1450.0, 0.0)
    f.light(f"{tag}stage_wash", 900.0, 0.0, 480.0, 180.0, 1700.0)
    bump("stages")

    # front promenade behind the stage: glass rail, leafy trees at the corners
    glass_rail_front(f, tag, 1540.0, -(HALF_W - 24.0), HALF_W - 24.0, 0.0)
    for sgn in (-1.0, 1.0):
        leaf_tree(f, rng, 1450.0, sgn * 1620.0, 0.0, scale=0.95)
        planter_bed(f, rng, 250.0, sgn * 1620.0, 0.0, 500.0, 90.0)
    bump("front rails")
    # benches: two on the orchestra floor facing the stage, two on the bar
    # platform facing the stage and the water (bench faces its frame +ly, so a
    # yaw of -90 turns it to face local +lx)
    bench(f, 180.0, -1350.0, 0.0, yaw=-90.0)
    bench(f, 180.0, 1350.0, 0.0, yaw=-90.0)
    bench(bf, 190.0, -1250.0, 0.0, yaw=-90.0)
    bench(bf, 190.0, 1250.0, 0.0, yaw=-90.0)
    # blankets on the orchestra floor
    for (bx, by, byaw, bmk) in ((280.0, -1080.0, 15.0, accent),
                                (310.0, 0.0, -10.0, "fabric_cream"),
                                (280.0, 1080.0, 25.0, "fabric_sage")):
        f.boxc(f"{tag}blanket", bmk, bx, by, 3.0, 160.0, 200.0, 6.0, yaw=byaw)
    bump("blankets", 3)
    f.light(f"{tag}front_light", 1450.0, 0.0, 260.0, 80.0, 1500.0)

    # festoon poles over the tiers and strings out to the bar pergola
    def top_point(lx, ly, z):
        x, y = f.world(lx, ly)
        return (x, y, f.oz + z)
    for sgn in (-1.0, 1.0):
        f.cyl(f"{tag}fest_pole", "blackmetal", 350.0, sgn * 1700.0, 0.0, 420.0, 4.5)
        f.box(f"{tag}fest_cap", "bulb_warm", 350.0, sgn * 1700.0, 420.0, 428.0, 10.0, 10.0)
        f.cyl(f"{tag}fest_pole", "blackmetal", -880.0, sgn * 1700.0, 270.0, 650.0, 4.5)
        f.box(f"{tag}fest_cap", "bulb_warm", -880.0, sgn * 1700.0, 650.0, 658.0, 10.0, 10.0)
    fl = top_point(350.0, -1700.0, 424.0)
    fr = top_point(350.0, 1700.0, 424.0)
    bl = top_point(-880.0, -1700.0, 654.0)
    br = top_point(-880.0, 1700.0, 654.0)
    pl = top_point(-1120.0, -1650.0, 276.0 + 316.0)
    pr = top_point(-1120.0, 1650.0, 276.0 + 316.0)
    for a, c in ((fl, fr), (bl, br), (fl, bl), (fr, br), (bl, pl), (br, pr)):
        festoon(bt, a, c)
    bump("amphitheaters")


# ------------------------------------------------------------------ site search
def collect_house_points():
    """World points of every coast village house instance already in the level."""
    pts = []
    n_actors = 0
    for a in eas.get_all_level_actors():
        lab = a.get_actor_label()
        if not lab.startswith(HOUSE_PREFIXES):
            continue
        n_actors += 1
        comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
        if comps:
            for c in comps:
                for i in range(c.get_instance_count()):
                    t = c.get_instance_transform(i, True)
                    pts.append((t.translation.x, t.translation.y))
        else:
            v = a.get_actor_location()
            pts.append((v.x, v.y))
    log(f"coast villages: {n_actors} house actors, {len(pts)} house points read for the keep-out check")
    return pts


def nearest_house_dist(pts, x, y):
    best = None
    for (hx, hy) in pts:
        d = (hx - x) * (hx - x) + (hy - y) * (hy - y)
        if best is None or d < best:
            best = d
    return math.sqrt(best) if best is not None else 1e18


def in_channel(theta_deg, r):
    if r < CHANNEL_R:
        return False
    d = abs((theta_deg - CHANNEL_HC + 180.0) % 360.0 - 180.0)
    return d < CHANNEL_EXCL


def find_shore_radius(clear, theta_deg):
    """First radius (cm) at or beyond 42 km where the spoke crosses from open water
    to dry land that continues inland: the far-coast shoreline. None if there is none."""
    ca, sa = math.cos(math.radians(theta_deg)), math.sin(math.radians(theta_deg))

    def dry(z):
        return z is not None and z > WZ + 60.0

    zs = []
    r = 12000.0
    while r <= 108000.0:
        zs.append(clear.ground(r * ca, r * sa))
        r += 1500.0
    for i in range(1, len(zs)):
        ri = 12000.0 + i * 1500.0
        if ri < 42000.0:
            continue
        if not dry(zs[i]) or dry(zs[i - 1]):
            continue
        if zs[i] > WZ + 3000.0:
            continue            # a cliff jump, not a shore terrace
        nxt = zs[i:i + 5]
        if len(nxt) < 5 or sum(1 for z in nxt if dry(z)) < 4:
            continue            # a spike (pad roof, island): dry does not continue inland
        return ri
    return None


def evaluate_candidate(clear, theta_deg, house_pts):
    """Test one west-facing far-shore spoke. Returns a plan dict or None (logged)."""
    tag = f"theta {theta_deg:.0f}"
    fric = find_shore_radius(clear, theta_deg)
    if fric is None:
        log(f"skip {tag}: no water-to-land shoreline beyond 42 km on this spoke")
        return None
    rc = fric + 1700.0                       # site centre radius: front edge just inland
    ca, sa = math.cos(math.radians(theta_deg)), math.sin(math.radians(theta_deg))
    ox, oy = rc * ca, rc * sa
    yaw = theta_deg + 180.0                  # face back over the water, toward the sunset
    if in_channel(theta_deg, rc):
        log(f"skip {tag}: inside the NE sea-channel wedge (shipping lane), centre {ox:.0f},{oy:.0f}")
        return None
    for (nm, x0, x1, y0, y1) in EXCL_RECTS:
        if x0 <= ox <= x1 and y0 <= oy <= y1:
            log(f"skip {tag}: centre {ox:.0f},{oy:.0f} inside the {nm}")
            return None
    ps = DP.PORT_SEARCH
    if ps[0] - 3000.0 <= ox <= ps[1] + 3000.0 and ps[2] - 3000.0 <= oy <= ps[3] + 3000.0:
        log(f"skip {tag}: centre {ox:.0f},{oy:.0f} inside the port search water (expanded)")
        return None
    dh = nearest_house_dist(house_pts, ox, oy)
    if dh < HOUSE_KEEP:
        log(f"skip {tag}: {dh:.0f} cm from a coast house (< {HOUSE_KEEP:.0f}), centre {ox:.0f},{oy:.0f}")
        return None
    # traced ground grid over the footprint, plus the River Walk keep-out at the
    # centre, corners and grid points
    zs = []
    for lx in (-HALF_D, -800.0, 0.0, 800.0, HALF_D):
        for ly in (-HALF_W, -900.0, 0.0, 900.0, HALF_W):
            x, y = rel(ox, oy, yaw, lx, ly)
            if RWK.rw_keepout(x, y):
                log(f"skip {tag}: sample ({lx:.0f},{ly:.0f}) inside the River Walk keep-out")
                return None
            z = clear.ground(x, y)
            if z is None or z <= WZ + 60.0:
                log(f"skip {tag}: ground at sample ({lx:.0f},{ly:.0f}) is {z}, not dry land over the water")
                return None
            zs.append(z)
    if RWK.rw_keepout(ox, oy):
        log(f"skip {tag}: centre inside the River Walk keep-out")
        return None
    spread = max(zs) - min(zs)
    if spread > MAX_SPREAD:
        log(f"skip {tag}: ground spread {spread:.0f} cm under the footprint (> {MAX_SPREAD:.0f})")
        return None
    T = max(zs) + 6.0
    if T - WZ < MIN_TERRACE_OVER_WATER:
        log(f"skip {tag}: terrace top would be only {T - WZ:.0f} cm over the water")
        return None
    # open water just seaward of the front edge (at least two of three lines)
    wet = 0
    for ly in (-1200.0, 0.0, 1200.0):
        x, y = rel(ox, oy, yaw, HALF_D + 1000.0, ly)
        z = clear.ground(x, y)
        if z is None or z <= WZ + 60.0:
            wet += 1
    if wet < 2:
        log(f"skip {tag}: front edge does not face open water ({wet} of 3 seaward samples wet)")
        return None
    # conservative axis-aligned box of the rotated footprint for the clearance check
    r = math.radians(yaw)
    ex = HALF_D * abs(math.cos(r)) + HALF_W * abs(math.sin(r))
    ey = HALF_D * abs(math.sin(r)) + HALF_W * abs(math.cos(r))
    z0 = min(zs)
    if not clear.is_clear(ox - ex, ox + ex, oy - ey, oy + ey, z0, T + CLAIM_OVER, 50.0,
                          f"{tag} amphitheater footprint"):
        return None
    plan = {"ox": ox, "oy": oy, "yaw": yaw, "theta": theta_deg, "T": T,
            "min_g": z0, "max_g": max(zs), "spread": spread,
            "box": (ox - ex, ox + ex, oy - ey, oy + ey, z0, T + CLAIM_OVER),
            "r_first": fric, "house_dist": dh}
    log(f"candidate {tag}: centre {ox:.0f},{oy:.0f} yaw {yaw:.0f} terrace {T:.1f} "
        f"ground {min(zs):.0f}..{max(zs):.0f} (spread {spread:.0f}), nearest house {dh:.0f} cm")
    return plan


def destroy_own():
    """Destroy only psamx_* actors from a previous run (idempotent cleanup)."""
    own = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in own:
        eas.destroy_actor(a)
    log(f"destroyed {len(own)} old {P}* actors (only {P} actors are ever destroyed; nothing is hidden)")
    return len(own)


def run():
    load_materials()
    destroy_own()
    # allow_water: far-shore dry land lies inside city_clear's coarse bay-water plan
    # rectangles (the coast_houses / beach_far_coast precedent); the dry-ground and
    # open-water sampling in evaluate_candidate is the real water guard.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    house_pts = collect_house_points()
    bt = Batch()
    built = []          # (plan, name)
    for theta in THETAS:
        if len(built) >= MAX_SITES:
            break
        plan = evaluate_candidate(clear, theta, house_pts)
        if plan is None:
            continue
        if any(math.hypot(plan["ox"] - b[0]["ox"], plan["oy"] - b[0]["oy"]) < MIN_SEP for b in built):
            log(f"skip theta {theta:.0f}: within {MIN_SEP:.0f} cm of an amphitheater already built this run")
            continue
        idx = len(built)
        name, bar_name = SITE_NAMES[min(idx, len(SITE_NAMES) - 1)]
        accent = ACCENTS[min(idx, len(ACCENTS) - 1)]
        snap = bt.snapshot()
        n_texts, n_lights = len(bt.texts), len(bt.lights)
        cnt_before = dict(COUNT)
        try:
            build_amphitheater(bt, plan, idx, name, bar_name, accent)
        except Exception:  # noqa: BLE001
            bt.rollback(snap)
            del bt.texts[n_texts:]
            del bt.lights[n_lights:]
            COUNT.clear()
            COUNT.update(cnt_before)
            log(f"skip amphitheater at theta {theta:.0f} centre {plan['ox']:.0f},{plan['oy']:.0f}: "
                f"builder failed, its pieces were dropped:\n" + traceback.format_exc()[-1200:])
            continue
        x0, x1, y0, y1, z0, z1 = plan["box"]
        if not clear.claim(x0, x1, y0, y1, z0, z1):
            bt.rollback(snap)
            del bt.texts[n_texts:]
            del bt.lights[n_lights:]
            COUNT.clear()
            COUNT.update(cnt_before)
            log(f"skip amphitheater at theta {theta:.0f}: claim failed, its pieces were dropped")
            continue
        built.append((plan, name))
        log(f"built {name} at theta {theta:.0f} centre {plan['ox']:.0f},{plan['oy']:.0f} "
            f"terrace {plan['T']:.1f} facing yaw {plan['yaw']:.0f}; bar: {bar_name}")
    bt.flush()
    if not built:
        log("WARNING: no west-facing far-shore candidate passed the checks this run; nothing was built "
            "(see the skip lines above)")
    bump("sites built", len(built))
    log(f"amphitheaters built ({len(built)}): {', '.join(n for _p, n in built) or 'none'}")
    log(f"counts: {dict(sorted(COUNT.items()))}")
    log("nothing hidden, nothing moved, nothing removed except psamx_* actors from the previous run; "
        "nothing saved")


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
try:
    unreal.log("PSAMX " + " | ".join(LOG))
except Exception:  # noqa: BLE001
    pass
try:
    _log_path = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
    with open(_log_path, "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG) + "\n")
except Exception:  # noqa: BLE001
    pass
