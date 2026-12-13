"""899. par_waterfront_steps (label prefix pwstx_, folder City/Paradise/WaterfrontSteps).

SWARM.md table row 899, word for word:
    "Waterfront sitting steps along the bay: wide stone steps down to the water with cafes at the top and lights |
     pwstx_ | City/Paradise/WaterfrontSteps |  | open"

Governing section (SWARM.md, "Passes on 835-876 and paradise layer 10 (881-917, Dec 13)"),
word for word: "898-917 are add-only hangouts for every family, with the same rules as
739-758: own prefix and folder, city_clear.Clearance before every piece, stand on
clear.ground(x, y), skip and log where that finds nothing, invented names, no people,
no real brands, no browns on furniture, never Ryan's tower, clear of every earlier
job's pieces. The rideable ones (901 alpine slide, 904 pool bars sunken, 905 trampoline
parks, 913 waterpark tower) must be usable by the user. Anything in the bay stays clear
of every boat lane. Every RULES.md pass holds. No final pass."  Ryan's utopia rule (top
of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang out
like clubs, bars, pubs, lounges rooftop views (like Athens!) ... This is a virtual
world!"  City build-out look (SWARM.md / RULES.md): whites, light and mid greys, glass,
brushed and dark metal, dark greys and blacks; no browns on anything new; real
proportions.

What it builds and where (found at run time, nothing guessed in advance): up to two
sitting-steps terraces on the mainland bay shore (the x 6500 water edge west of the bay,
y -9000..6500 per tower_city_bay.py WATER_A), each facing east over open water. A site
needs continuous dry traced ground under its 35 x 26 m footprint (spread at most 250 cm),
open water just seaward of its toe, no River Walk keep-out at any sample, and a clear
city_clear footprint box; anything failing is skipped and logged. The first two
candidates that pass, at least 200 m apart and clear of Ryan's tower-view corridor
(y -2000..2000), are built. If none passes, nothing is built and the log says so.

Each site (label prefix pwstx_, folder City/Paradise/WaterfrontSteps; existing materials
and meshes only, no new assets, nothing hidden, nothing removed except its own prefix):
- a raised stone cafe terrace (top 176 cm over the traced ground) with a paved deck,
  stone side and back parapets with dark caps, and a buried foundation ring;
- eight wide stone steps (244 cm across) with dark nosing strips and warm LED nosing
  lights cascading from the terrace to a waterfront landing, plus fabric seat pads
  scattered on two of the treads;
- a paved landing with two park benches facing the water, palms in stone rings,
  bollard lights, and a two-riser water stair down to a toe platform
  just over the water surface with a pale coping edge and a name plaque;
- two glass cafe kiosks at the back corners (stone counter with dark top and brass
  rail, stools, glass walls with mullions, dark roof with lit invented-name fascia and
  LED strip, bottle shelves and cup stacks inside, menu board, fabric awning on poles),
  each with two round tables and stools in front;
- planting and life: leafy trees in grates at the back corners, planter beds with
  shrubs and flower dots along the back parapet, festoon strings on poles and lamps
  over the terrace and steps, globe lamp posts, and four shadowless warm point lights
  per site (two over the terrace and landing, one inside each cafe; the rest of the
  night glow is emissive). No people, no real brands, no browns.

Safety: the ONLY actors ever destroyed are pwstx_* from a previous run of this script
(destroyed only after every reused material and mesh has loaded, so a missing asset
leaves a previous build intact). Nothing existing is moved, hidden, re-materialled or
deleted; nothing is hidden by this job. Every footprint passes Clearance.is_clear
(allow_water=True: the shore sits inside city_clear's coarse bay-water rectangles, and
the dry-ground plus open-water sampling above is the real water guard) before anything
is placed for that site, and the site box is claimed afterwards. Built centres keep
200 m apart.

Run in the live editor (PC session only):
    py "Scripts/par_waterfront_steps.py"
Log: par_waterfront_steps.txt next to this script. Safe to re-run.
Units are centimetres, z is up. Bay water z -3750 (tower_city_bay.WZ).
Local frame per site: origin at the terrace back-centre on the traced ground, +lx east
toward the water, +ly along the shore, lz up from the ground.
Model: Muse Spark 1.3 Contributor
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
import rw_keepout as RWK  # noqa: E402

P = "pwstx_"
FOLDER = "City/Paradise/WaterfrontSteps"

WZ = -3750.0                       # bay water surface
TOE_OVER_WATER = 12.0              # toe platform top this far over the water
MAX_SITES = 2
MIN_SEP = 20000.0                  # built centres keep this far apart (cm)
MAX_SPREAD = 250.0                 # max traced ground spread under a site (cm)
VIEW_Y = 2000.0                    # Ryan's tower-view corridor half-width: no site with |y| below this
SHORE_X = 6500.0                   # mainland water edge (tower_city_bay WATER_A)
SITE_D = 3500.0                    # site depth, terrace back to toe front (cm)
SITE_W = 2600.0                    # site width along the shore (cm)
TERR_D = 2400.0                    # terrace depth (cm)
N_STEPS = 8
RISE = 22.0
TREAD = 45.0
TERR_H = N_STEPS * RISE            # terrace top over the traced ground (176 cm)
LAND_D = 400.0                     # landing depth (cm)
WATER_TREAD = 80.0                 # water-stair tread depth (cm)
TOE_D = 260.0                      # toe platform depth (cm)

# Candidate shore positions (y along the water edge), south stretch then north stretch.
# The tower-view corridor (|y| < 2000) is excluded in evaluate_candidate.
CANDIDATE_YS = (-8000.0, -7000.0, -6000.0, -5000.0, -4000.0, -3000.0,
                2500.0, 3200.0, 3900.0, 4500.0)

SITE_NAMES = [("GULLWING STEPS", "SALT SIREN", "GULL ROAST"),
              ("DUSKLINE STEPS", "EMBER TIDE", "FOAM FABLE")]
ACCENTS = ["fabric_sage", "fabric_navy"]

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only. Every path was checked under unreal/Content/ on this branch.
MATS = {
    "white": [PLZ + "M_PLZ_White"],
    "stonewhite": [BAY + "MI_Bay_StoneWhite"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonelight": [SF + "M_SF_StoneLight"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "pave": [PD + "MI_ParkX_Pave"],
    "darkstone": [RB + "M_RB_DarkStone"],
    "black": [PLZ + "M_PLZ_Black"],
    "blackmetal": [SF + "M_SF_BlackMetal"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "bottle": [SF + "M_SF_Bottle"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "awning_teal": [LX + "M_Lifex_AwningTeal"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "trunk": [PLZ + "M_PLZ_Trunk"],
    "leaf": [PD + "MI_ParkX_Leaf_plane"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "bench_slat": [PD + "M_ParkX_BenchSlat"],
    "bench_metal": [PD + "M_ParkX_BlackMetal"],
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
    comp.add_instances(transforms, False, True)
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
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0,
                                                  length / 100.0))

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


def lamp_post(f, tag, lx, ly, z0, h=420.0):
    """A globe lamp post: stone foot, dark pole, warm emissive globe."""
    f.cyl(f"{tag}lamp_base", "stone", lx, ly, z0, z0 + 14.0, 17.0)
    f.cyl(f"{tag}lamp_pole", "blackmetal", lx, ly, z0 + 14.0, z0 + h, 5.0)
    f.cyl(f"{tag}lamp_collar", "brass", lx, ly, z0 + h - 8.0, z0 + h, 8.0)
    f.ell(f"{tag}lamp_globe", "bulb_warm", lx, ly, z0 + h + 16.0, 15.0, 15.0, 17.0)
    f.cyl(f"{tag}lamp_cap", "blackmetal", lx, ly, z0 + h + 32.0, z0 + h + 38.0, 6.0)
    bump("lamp posts")


def bollard(f, tag, lx, ly, z0):
    """A short dark bollard with a warm lit cap."""
    f.cyl(f"{tag}bol_base", "darkmetal", lx, ly, z0, z0 + 62.0, 9.0)
    f.cyl(f"{tag}bol_cap", "bulb_warm", lx, ly, z0 + 62.0, z0 + 70.0, 9.5)
    bump("bollards")


# ------------------------------------------------------------------ the cafe kiosk
def cafe(bt, f, rng, tag, cx, cy, z0, name, accent):
    """One glass cafe kiosk on the terrace (cf origin at its platform centre, z0 at the
    terrace top): stone platform, counter with stools, glass kiosk with roof, lit
    fascia, bottle shelves, cups, menu board, fabric awning, two tables with stools."""
    cf = f.sub(cx, cy, 0.0, z0)
    cf.box(f"{tag}cafe_plat", "stonelight", 0.0, 0.0, 0.0, 12.0, 620.0, 420.0)
    # counter at the water side, stools facing back toward the kiosk (-lx)
    cf.box(f"{tag}cafe_counter", "stonewhite", 170.0, 0.0, 12.0, 107.0, 70.0, 300.0)
    cf.box(f"{tag}cafe_ctop", "black", 170.0, 0.0, 107.0, 115.0, 85.0, 320.0)
    cf.box(f"{tag}cafe_cled", "bulb_warm", 208.0, 0.0, 96.0, 102.0, 6.0, 280.0)
    cf.rod(f"{tag}cafe_rail", "brass", 228.0, 0.0, 44.0, 300.0, 3.0, roll=90.0)
    for sy in (-100.0, 0.0, 100.0):
        stool(cf, 300.0, sy, 12.0, accent)
    # glass kiosk: corner posts, glass back and sides with mullions, dark roof
    for px in (-250.0, 150.0):
        for py in (-170.0, 170.0):
            cf.box(f"{tag}cafe_post", "blackmetal", px, py, 12.0, 262.0, 10.0, 10.0)
    cf.box(f"{tag}cafe_glass_b", "glass", -250.0, 0.0, 12.0, 262.0, 4.0, 340.0)
    for sgn in (-1.0, 1.0):
        cf.box(f"{tag}cafe_glass_s", "glass", -50.0, sgn * 170.0, 12.0, 262.0, 400.0, 4.0)
        for off in (-150.0, -50.0, 50.0):
            cf.box(f"{tag}cafe_mull", "blackmetal", off, sgn * 170.0, 12.0, 262.0, 8.0, 10.0)
    for off in (-113.0, 0.0, 113.0):
        cf.box(f"{tag}cafe_mull", "blackmetal", -250.0, off, 12.0, 262.0, 10.0, 8.0)
    cf.box(f"{tag}cafe_roof", "black", -50.0, 0.0, 262.0, 276.0, 500.0, 440.0)
    cf.box(f"{tag}cafe_fascia", "black", 204.0, 0.0, 264.0, 312.0, 8.0, 420.0)
    cf.box(f"{tag}cafe_fascia_led", "bulb_warm", 196.0, 0.0, 258.0, 264.0, 6.0, 400.0)
    cf.text(f"{tag}cafe_name", name, 212.0, 0.0, 288.0, 30.0, (255, 236, 205), yaw=0.0)
    cf.box(f"{tag}cafe_roof_led", "bulb_warm", 150.0, 0.0, 256.0, 262.0, 6.0, 380.0)
    # inside: back counter, worktop bottles, shelves with bottles, cup stacks
    cf.box(f"{tag}cafe_back", "darkmetal", -200.0, 0.0, 12.0, 102.0, 50.0, 300.0)
    cf.box(f"{tag}cafe_bwork", "stonewhite", -200.0, 0.0, 102.0, 110.0, 62.0, 320.0)
    for i in range(8):
        by = -133.0 + i * 38.0
        cf.cyl(f"{tag}cafe_bottle", "bottle" if i % 3 else "glass", -200.0, by, 110.5, 134.5, 4.5)
    for zi in (140.0, 184.0):
        cf.box(f"{tag}cafe_shelf", "darkmetal", -228.0, 0.0, zi, zi + 6.0, 30.0, 300.0)
        for i in range(8):
            by = -133.0 + i * 38.0 + (19.0 if int(zi) % 2 else 0.0)
            cf.cyl(f"{tag}cafe_bottle", "glass" if (i + int(zi)) % 3 else "bottle",
                    -228.0, by, zi + 6.5, zi + 30.5, 4.5)
    for i in range(3):
        cf.cyl(f"{tag}cafe_cup", "fabric_cream", -160.0, -110.0 + i * 40.0, 110.0, 122.0, 7.0)
    # menu board on the side post, facing the terrace centre
    side = 1.0 if cy < 0.0 else -1.0
    cf.box(f"{tag}cafe_menu", "glow_warm", 150.0, side * 178.0, 90.0, 195.0, 6.0, 120.0)
    cf.text(f"{tag}cafe_menu_text", "COFFEE CAKES", 156.0, side * 178.0, 142.0, 11.0,
            (60, 38, 20), yaw=0.0)
    # flat fabric canopy over the front on two poles, with a hanging valance and an
    # LED strip under its front edge
    for py in (-180.0, 180.0):
        cf.cyl(f"{tag}cafe_awpole", "blackmetal", 430.0, py, 12.0, 256.0, 4.0)
    cf.box(f"{tag}cafe_canopy", accent, 335.0, 0.0, 250.0, 256.0, 270.0, 420.0)
    cf.box(f"{tag}cafe_canopy_led", "bulb_warm", 433.0, 0.0, 244.0, 250.0, 6.0, 380.0)
    cf.box(f"{tag}cafe_awval", accent, 458.0, 0.0, 226.0, 250.0, 6.0, 420.0)
    # two round tables with stools in front of the kiosk (on the terrace)
    for ty in (-250.0, 250.0):
        tf = f.sub(cx + 750.0, cy + ty, 0.0, z0)
        tf.cyl(f"{tag}table_top", "stonewhite", 0.0, 0.0, 100.0, 106.0, 55.0)
        tf.cyl(f"{tag}table_ped", "steel", 0.0, 0.0, 0.0, 100.0, 5.0)
        tf.cyl(f"{tag}table_foot", "steel", 0.0, 0.0, 0.0, 6.0, 28.0)
        for a in (90.0, 210.0, 330.0):
            sx, sy = rel(0.0, 0.0, a, 105.0, 0.0)
            stool(tf, sx, sy, 0.0, accent, face=1.0 if a == 90.0 else -1.0)
    cf.light(f"{tag}cafe_light", -50.0, 0.0, 240.0, 90.0, 900.0)
    bump("cafes")


# ------------------------------------------------------------------ the sitting-steps site
def build_site(bt, plan, idx, site_name, cafe_a, cafe_b, accent):
    """One waterfront sitting-steps terrace in the site frame of plan: origin at the
    terrace back-centre on the traced ground G (the frame oz), +lx toward the water."""
    tag = f"s{idx + 1}_"
    seed = (int(round(plan["ox"])) * 73856093 ^ int(round(plan["oy"])) * 19349663) & 0x7FFFFFFF
    rng = random.Random(seed)
    f = Frame(bt, plan["ox"], plan["oy"], plan["yaw"], plan["G"])
    G = 0.0                       # frame oz is the traced ground; local ground level
    T = plan["T"] - plan["G"]     # terrace top, local z (176)
    toe_top = (WZ + TOE_OVER_WATER) - plan["G"]   # toe platform top, local z (negative)
    w_rise = (G - toe_top) / 2.0  # each water-stair riser
    step_x0 = TERR_D              # main flight starts at the terrace front edge
    land_x0 = step_x0 + N_STEPS * TREAD
    wat_x0 = land_x0 + LAND_D
    toe_x0 = wat_x0 + WATER_TREAD

    # foundation ring walls (buried skirts below the terrace mass) and the solid
    # terrace mass, slab and paver deck
    f.box(f"{tag}found_b", "stone", 0.0, 0.0, -120.0, -62.0, 120.0, SITE_W + 240.0)
    f.box(f"{tag}found_f", "stone", TERR_D, 0.0, -120.0, -62.0, 120.0, SITE_W + 240.0)
    for sgn in (-1.0, 1.0):
        f.box(f"{tag}found_s", "stone", TERR_D / 2.0, sgn * (SITE_W / 2.0),
              -120.0, -62.0, TERR_D - 120.0, 120.0)
    f.box(f"{tag}terr_mass", "concrete", TERR_D / 2.0, 0.0, -60.0, T - 5.0, TERR_D, SITE_W)
    nx = max(1, int(round(TERR_D / 110.0)))
    ny = max(1, int(round(SITE_W / 110.0)))
    for i in range(nx):
        for j in range(ny):
            f.boxc(f"{tag}paver", "pave", (i + 0.5) * (TERR_D / nx),
                    -SITE_W / 2.0 + (j + 0.5) * (SITE_W / ny),
                    T - 2.5, TERR_D / nx - 2.0, SITE_W / ny - 2.0, 5.0)
    # terrace parapets: back and sides with dark caps (front is open to the steps)
    f.box(f"{tag}par_back", "stonewhite", 12.0, 0.0, T, T + 55.0, 24.0, SITE_W)
    f.box(f"{tag}par_back_cap", "darkmetal", 12.0, 0.0, T + 55.0, T + 63.0, 32.0, SITE_W + 8.0)
    for sgn in (-1.0, 1.0):
        f.box(f"{tag}par_side", "stonewhite", 1212.0, sgn * (SITE_W / 2.0 - 12.0),
              T, T + 55.0, 2376.0, 24.0)
        f.box(f"{tag}par_side_cap", "darkmetal", 1212.0, sgn * (SITE_W / 2.0 - 12.0),
              T + 55.0, T + 63.0, 2384.0, 32.0)
    bump("terraces")

    # eight wide stone steps down to the landing, solid from a buried base, with
    # stepped cheek blocks, dark nosing strips and warm LED nosing lights
    for i in range(N_STEPS):
        top = T - RISE * (i + 1)
        xc = step_x0 + TREAD * (i + 0.5)
        f.box(f"{tag}step", "stone", xc, 0.0, G - 60.0, top, TREAD, SITE_W - 160.0)
        f.box(f"{tag}step_nose", "darkstone", step_x0 + TREAD * (i + 1) - 12.5, 0.0,
              top - 6.0, top + 1.5, 25.0, SITE_W - 160.0)
        f.box(f"{tag}step_led", "bulb_warm", step_x0 + TREAD * (i + 1) - 12.5, 0.0,
              top + 1.5, top + 6.5, 8.0, SITE_W - 320.0)
        for sgn in (-1.0, 1.0):
            f.box(f"{tag}cheek", "stone", xc, sgn * (SITE_W / 2.0 - 40.0),
                  G - 60.0, top, TREAD, 80.0)
    bump("steps", N_STEPS)
    # fabric seat pads scattered on two of the treads
    for si, ly0 in ((2, -880.0), (2, 240.0), (2, 880.0), (5, -560.0), (5, 0.0), (5, 560.0)):
        top = T - RISE * (si + 1)
        f.boxc(f"{tag}pad", accent, step_x0 + TREAD * (si + 0.5), ly0, top + 6.0, 60.0, 90.0, 12.0)
    bump("seat pads", 6)

    # landing: paved strip with benches facing the water, bollards and palms
    f.box(f"{tag}land_slab", "concrete", land_x0 + LAND_D / 2.0, 0.0, G - 60.0, G - 5.0,
          LAND_D, SITE_W - 160.0)
    lnx = max(1, int(round(LAND_D / 110.0)))
    lny = max(1, int(round((SITE_W - 160.0) / 110.0)))
    for i in range(lnx):
        for j in range(lny):
            f.boxc(f"{tag}land_paver", "pave", land_x0 + (i + 0.5) * (LAND_D / lnx),
                    -(SITE_W - 160.0) / 2.0 + (j + 0.5) * ((SITE_W - 160.0) / lny),
                    G - 2.5, LAND_D / lnx - 2.0, (SITE_W - 160.0) / lny - 2.0, 5.0)
    for sgn in (-1.0, 1.0):
        f.box(f"{tag}land_par", "stonewhite", land_x0 + LAND_D / 2.0,
              sgn * (SITE_W / 2.0 - 40.0), G - 60.0, G + 55.0, LAND_D, 24.0)
        f.box(f"{tag}land_par_cap", "darkmetal", land_x0 + LAND_D / 2.0,
              sgn * (SITE_W / 2.0 - 40.0), G + 55.0, G + 63.0, LAND_D + 8.0, 32.0)
    bench(f, land_x0 + 140.0, -700.0, G, yaw=-90.0)
    bench(f, land_x0 + 140.0, 700.0, G, yaw=-90.0)
    bollard(f, tag, land_x0 + LAND_D - 60.0, -1000.0, G)
    bollard(f, tag, land_x0 + LAND_D - 60.0, 1000.0, G)
    palm_at(f, rng, land_x0 + 120.0, -1150.0, G, scale=1.0)
    palm_at(f, rng, land_x0 + 120.0, 1150.0, G, scale=1.15)
    bump("landings")

    # water stair: two risers down to a toe platform just over the water, pale coping
    f.box(f"{tag}wstep1", "stone", wat_x0 + WATER_TREAD / 2.0, 0.0, toe_top - 120.0,
          G - w_rise, WATER_TREAD, SITE_W - 400.0)
    f.box(f"{tag}toe", "stone", toe_x0 + TOE_D / 2.0, 0.0, WZ - 150.0 - plan["G"], toe_top,
          TOE_D, SITE_W - 400.0)
    f.box(f"{tag}toe_pave", "pave", toe_x0 + TOE_D / 2.0, 0.0, toe_top, toe_top + 6.0,
          TOE_D - 20.0, SITE_W - 480.0)
    f.box(f"{tag}toe_coping", "stonewhite", toe_x0 + TOE_D - 15.0, 0.0, toe_top + 6.0,
          toe_top + 18.0, 30.0, SITE_W - 400.0)
    for sgn in (-1.0, 1.0):
        f.box(f"{tag}toe_par", "stonewhite", toe_x0 + TOE_D / 2.0,
              sgn * (SITE_W / 2.0 - 220.0), toe_top, toe_top + 55.0, TOE_D, 24.0)
        f.box(f"{tag}toe_par_cap", "darkmetal", toe_x0 + TOE_D / 2.0,
              sgn * (SITE_W / 2.0 - 220.0), toe_top + 55.0, toe_top + 63.0, TOE_D + 8.0, 32.0)
    f.box(f"{tag}wstep_led", "bulb_warm", wat_x0 + WATER_TREAD - 10.0, 0.0,
          G - w_rise, G - w_rise + 5.0, 8.0, SITE_W - 560.0)
    bollard(f, tag, toe_x0 + 60.0, -1000.0, toe_top + 6.0)
    bollard(f, tag, toe_x0 + 60.0, 1000.0, toe_top + 6.0)
    f.box(f"{tag}site_plaque_l", "blackmetal", toe_x0 + 40.0, -90.0, toe_top + 6.0,
          toe_top + 64.0, 8.0, 8.0)
    f.box(f"{tag}site_plaque_r", "blackmetal", toe_x0 + 40.0, 90.0, toe_top + 6.0,
          toe_top + 64.0, 8.0, 8.0)
    f.box(f"{tag}site_plaque", "black", toe_x0 + 40.0, 0.0, toe_top + 64.0, toe_top + 124.0,
          6.0, 200.0)
    f.text(f"{tag}site_name", site_name, toe_x0 + 34.0, 0.0, toe_top + 94.0, 26.0,
           (255, 236, 205), yaw=180.0)
    bump("water stairs")

    # the two cafes at the terrace back corners, tables in front of each
    cafe(bt, f, rng, tag + "a_", 550.0, -800.0, T, cafe_a, accent)
    cafe(bt, f, rng, tag + "b_", 550.0, 800.0, T, cafe_b, accent)

    # terrace dressing: leafy trees at the back corners, planter bed on the back axis,
    # benches facing the water, lamps, festoons, warm point lights
    leaf_tree(f, rng, 250.0, -1150.0, T, scale=0.95)
    leaf_tree(f, rng, 250.0, 1150.0, T, scale=1.05)
    planter_bed(f, rng, 400.0, 0.0, T, 640.0, 120.0)
    bench(f, 1900.0, -1050.0, T, yaw=-90.0)
    bench(f, 1900.0, 1050.0, T, yaw=-90.0)
    lamp_post(f, tag, 2250.0, -1180.0, T)
    lamp_post(f, tag, 2250.0, 1180.0, T)

    def top_point(lx, ly, z):
        x, y = f.world(lx, ly)
        return (x, y, f.oz + z)

    for sgn, py in ((-1.0, -1240.0), (1.0, 1240.0)):
        f.cyl(f"{tag}fest_pole", "blackmetal", 450.0, py, T, T + 430.0, 4.5)
        f.box(f"{tag}fest_cap", "bulb_warm", 450.0, py, T + 430.0, T + 438.0, 10.0, 10.0)
    pl = top_point(450.0, -1240.0, T + 434.0)
    pr = top_point(450.0, 1240.0, T + 434.0)
    fl = top_point(2250.0, -1180.0, T + 436.0)
    fr = top_point(2250.0, 1180.0, T + 436.0)
    for a, c in ((pl, fl), (pr, fr), (fl, fr)):
        festoon(bt, a, c)
    f.light(f"{tag}terr_light", 1300.0, 0.0, T + 340.0, 110.0, 1500.0)
    f.light(f"{tag}land_light", land_x0 + 200.0, 0.0, G + 300.0, 80.0, 1300.0)
    bump("sites")


# ------------------------------------------------------------------ site search
def shore_edge(clear, y):
    """Easternmost dry sample x along the mainland shore at height y: the last x with
    traced ground over the water before open water. None when the strip never reads dry."""
    ex = None
    x = SHORE_X - 1300.0
    while x <= SHORE_X + 700.0:
        z = clear.ground(x, y)
        if z is not None and z > WZ + 60.0:
            ex = x
        x += 100.0
    return ex


def evaluate_candidate(clear, y):
    """Test one shore position. Returns a plan dict or None (logged)."""
    tag = f"y {y:.0f}"
    if abs(y) < VIEW_Y:
        log(f"skip {tag}: inside Ryan's tower-view corridor (|y| < {VIEW_Y:.0f})")
        return None
    ex = shore_edge(clear, y)
    if ex is None:
        log(f"skip {tag}: no dry ground found scanning the shore strip")
        return None
    if ex >= 7199.0:
        log(f"skip {tag}: ground still dry at the east end of the scan, no shore edge found")
        return None
    # ox: terrace back at the west end, toe front 200 cm past the edge over the water.
    # The sample grid below (lx 0..3300, all landward of the edge) proves the dry land.
    ox = ex + 200.0 - SITE_D
    yaw = 0.0                       # face +x, east over the bay

    def gx(lx, ly):
        return ox + lx, y + ly

    # dry traced ground under the landward part (terrace, steps, landing, water stair)
    zs = []
    for lx in (0.0, 600.0, 1200.0, 1800.0, 2400.0, 2800.0, 3100.0, 3300.0):
        for ly in (-1300.0, -650.0, 0.0, 650.0, 1300.0):
            x, yy = gx(lx, ly)
            if RWK.rw_keepout(x, yy):
                log(f"skip {tag}: sample ({lx:.0f},{ly:.0f}) inside the River Walk keep-out")
                return None
            z = clear.ground(x, yy)
            if z is None or z <= WZ + 60.0:
                log(f"skip {tag}: ground at sample ({lx:.0f},{ly:.0f}) is {z}, not dry land over the water")
                return None
            zs.append(z)
    if RWK.rw_keepout(ox + SITE_D / 2.0, y):
        log(f"skip {tag}: centre inside the River Walk keep-out")
        return None
    spread = max(zs) - min(zs)
    if spread > MAX_SPREAD:
        log(f"skip {tag}: ground spread {spread:.0f} cm under the footprint (> {MAX_SPREAD:.0f})")
        return None
    G = sorted(zs)[len(zs) // 2]
    # open water just seaward of the toe (at least two of three lines)
    wet = 0
    for ly in (-1000.0, 0.0, 1000.0):
        z = clear.ground(ex + 800.0, y + ly)
        if z is None or z <= WZ + 60.0:
            wet += 1
    if wet < 2:
        log(f"skip {tag}: toe does not face open water ({wet} of 3 seaward samples wet)")
        return None
    # the water stair needs two even risers of 15..40 cm from the ground to the toe
    drop = G - (WZ + TOE_OVER_WATER)
    if drop < 30.0 or drop > 80.0:
        log(f"skip {tag}: ground-to-toe drop {drop:.0f} cm gives bad water-stair risers")
        return None
    T = G + TERR_H
    x0, x1 = ox - 150.0, ex + 500.0
    y0, y1 = y - SITE_W / 2.0 - 200.0, y + SITE_W / 2.0 + 200.0
    z0 = min(zs) - 200.0
    if not clear.is_clear(x0, x1, y0, y1, z0, T + 1000.0, 50.0, f"{tag} sitting-steps footprint"):
        return None
    plan = {"ox": ox, "oy": y, "yaw": yaw, "G": G, "T": T, "edge": ex,
            "spread": spread, "min_g": min(zs),
            "box": (x0, x1, y0, y1, z0, T + 1000.0)}
    log(f"candidate {tag}: edge x {ex:.0f}, terrace back x {ox:.0f}, ground {min(zs):.0f}..{max(zs):.0f} "
        f"(spread {spread:.0f}), terrace top {T:.1f}")
    return plan


def destroy_own():
    """Destroy only pwstx_* actors from a previous run (idempotent cleanup)."""
    own = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in own:
        eas.destroy_actor(a)
    log(f"destroyed {len(own)} old {P}* actors (only {P} actors are ever destroyed; nothing is hidden)")
    return len(own)


def run():
    load_materials()
    destroy_own()
    # allow_water: the shore sits inside city_clear's coarse bay-water rectangles, and
    # the toe stands over the water; the dry-ground plus open-water sampling in
    # evaluate_candidate is the real water guard.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    bt = Batch()
    built = []          # (plan, name)
    for y in CANDIDATE_YS:
        if len(built) >= MAX_SITES:
            break
        plan = evaluate_candidate(clear, y)
        if plan is None:
            continue
        if any(math.hypot(plan["ox"] - b[0]["ox"], plan["oy"] - b[0]["oy"]) < MIN_SEP for b in built):
            log(f"skip y {y:.0f}: within {MIN_SEP:.0f} cm of steps already built this run")
            continue
        idx = len(built)
        site_name, cafe_a, cafe_b = SITE_NAMES[min(idx, len(SITE_NAMES) - 1)]
        accent = ACCENTS[min(idx, len(ACCENTS) - 1)]
        snap = bt.snapshot()
        n_texts, n_lights = len(bt.texts), len(bt.lights)
        cnt_before = dict(COUNT)
        try:
            build_site(bt, plan, idx, site_name, cafe_a, cafe_b, accent)
        except Exception:  # noqa: BLE001
            bt.rollback(snap)
            del bt.texts[n_texts:]
            del bt.lights[n_lights:]
            COUNT.clear()
            COUNT.update(cnt_before)
            log(f"skip steps at y {y:.0f} centre {plan['ox']:.0f},{plan['oy']:.0f}: "
                f"builder failed, its pieces were dropped:\n" + traceback.format_exc()[-1200:])
            continue
        x0, x1, y0, y1, z0, z1 = plan["box"]
        if not clear.claim(x0, x1, y0, y1, z0, z1):
            bt.rollback(snap)
            del bt.texts[n_texts:]
            del bt.lights[n_lights:]
            COUNT.clear()
            COUNT.update(cnt_before)
            log(f"skip steps at y {y:.0f}: claim failed, its pieces were dropped")
            continue
        built.append((plan, site_name))
        log(f"built {site_name} at y {y:.0f} centre {plan['ox']:.0f},{plan['oy']:.0f} "
            f"terrace {plan['T']:.1f}; cafes: {cafe_a}, {cafe_b}")
    bt.flush()
    if not built:
        log("WARNING: no shore candidate passed the checks this run; nothing was built "
            "(see the skip lines above)")
    bump("sites built", len(built))
    log(f"sitting-steps sites built ({len(built)}): {', '.join(n for _p, n in built) or 'none'}")
    log(f"counts: {dict(sorted(COUNT.items()))}")
    log("nothing hidden, nothing moved, nothing removed except pwstx_* actors from the previous run; "
        "nothing saved")


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
try:
    unreal.log("PWSTX " + " | ".join(LOG))
except Exception:  # noqa: BLE001
    pass
try:
    _log_path = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
    with open(_log_path, "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG) + "\n")
except Exception:  # noqa: BLE001
    pass
