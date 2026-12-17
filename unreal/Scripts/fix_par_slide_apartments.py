"""par_slide_apartments (SWARM.md job 1127, label prefix psax_, folder City/Paradise/SlideApartments).

Ryan's request, word for word (SWARM.md row 1127): "Slide apartments: apartment towers with
a spiral tube slide from the roof down to a resort pool".

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons
of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai +
Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to
hang out and enjoy the ambiance of that place while talking to others. This is a virtual
world!"

Governing rules: additions only (RULES.md city build-out rules, SWARM.md Dec 13 apartment
rule). Only actors whose label starts with psax_ are ever destroyed, and only at the start of
this run. Nothing existing is moved, hidden, re-materialled or deleted. Every spot passes
city_clear.Clearance before anything is built; every structure stands on traced ground via
clear.ground(); spots with no dry level ground are skipped and logged. Invented names only,
no people, no real brands. Whites, pale stone, glass, dark metal and brass trim; colour only
in the slide tubes, fabrics, bottles, flowers and the water.

What it builds: up to two slide-apartment complexes, each on its own stone plinth with a
paved deck, each with a lit invented-name entry sign:
  - a 12-storey apartment tower: white render shaft, dark corner fins, per-floor balconies
    with glass rails on two faces, warm lit windows, a roof deck with parapet, a stair
    bulkhead, a pergola, planters and a lit name band;
  - a spiral tube slide: a coral-and-cream banded tube winding 1.75 turns round its own
    centre from a launch bridge off the tower roof down to the resort pool, on steel posts
    with concrete piers, with a launch arch signed "SLIDE LAUNCH" and an operator cabin;
  - a resort pool: tiled basin floor, stone walls, open water (never a slab over the
    water), coping, entry steps and a submerged ledge, with the slide runout ending above
    the deep end;
  - a pool deck: cabanas with daybeds, loungers with umbrellas, a pool bar with stools,
    bottles, pendants and a canopy, palms in planters, a fire pit with stools, festoon
    poles with warm lights, lamp bollards, a lifeguard chair and path lamps;
  - a ride record per complex for job 290: psax_ride_<n>.json (tube centreline in cm,
    channel width, top and exit) plus a psax_ride_<n> actor tagged WurkRide at the launch.

Where (checked at run time, nothing guessed): the resort blocks of
district_plan.theme_blocks("resort") (ring 3 E-K x S9-S10), centre-out from the district
centre, each footprint kept inside its block. A complex that fits nowhere is logged and
skipped; the run ends cleanly with what fit.

Materials: this job makes its own (M_psax_* in /Game/City/Paradise/SlideApartments),
created at run time; each one falls back to a checked existing material when creation
fails, so a failed creation never stops the run.

Safety: the ONLY actors ever destroyed are psax_* from a previous run of this script
(destroyed after every material and mesh path is verified, so a missing asset leaves the
old build intact). Nothing is hidden by this job.

Run in the live editor (PC session only):  py "Scripts/par_slide_apartments.py"
Log: par_slide_apartments.txt next to this script. Safe to re-run (destroys only psax_*).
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
import district_plan as DP  # noqa: E402 -- import-safe, constants only
import outskirts_plan as OP  # noqa: E402 -- import-safe, constants only

P = "psax_"
FOLDER = "City/Paradise/SlideApartments"
PKG = "/Game/" + FOLDER
RIDES_DIR = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides"))

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"

# Own materials (asset name in PKG, base colour). Created at run time; on any failure the
# loader below falls back to the checked existing materials in FALLBACKS.
OWN_COLORS = {
    "render": ("M_psax_Render", (0.93, 0.91, 0.87)),
    "stone": ("M_psax_Stone", (0.55, 0.55, 0.57)),
    "deck": ("M_psax_Deck", (0.82, 0.79, 0.72)),
    "coping": ("M_psax_Coping", (0.90, 0.89, 0.85)),
    "glass": ("M_psax_GlassTeal", (0.45, 0.75, 0.78)),
    "warmglass": ("M_psax_WarmGlass", (1.00, 0.82, 0.55)),
    "water": ("M_psax_Water", (0.15, 0.55, 0.65)),
    "slideA": ("M_psax_SlideCoral", (0.95, 0.35, 0.30)),
    "slideB": ("M_psax_SlideCream", (0.96, 0.90, 0.78)),
    "fabric": ("M_psax_FabricCream", (0.94, 0.89, 0.78)),
    "fabricteal": ("M_psax_FabricTeal", (0.15, 0.55, 0.55)),
    "metal": ("M_psax_MetalDark", (0.12, 0.12, 0.14)),
    "leaf": ("M_psax_Leaf", (0.25, 0.55, 0.25)),
    "glow": ("M_psax_GlowWarm", (1.00, 0.75, 0.45)),
    "soil": ("M_psax_Soil", (0.25, 0.18, 0.12)),
}

# Existing materials only, first choice first (each path checked under unreal/Content/ on
# this branch at run time). A key with nothing loadable stops the run before anything is
# destroyed (RULES checklist item 8).
FALLBACKS = {
    "render": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "deck": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "coping": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "glass": [SF + "MI_SF_Glass"],
    "warmglass": ["/Game/City/Shops/M_SHOP_WarmGlass", SG + "M_SGN_GlowWarm"],
    "water": [PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "slideA": [LX + "M_Lifex_AwningRed", LX + "M_Lifex_FruitRed"],
    "slideB": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "fabric": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "fabricteal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_UmbNavy"],
    "metal": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "leaf": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "glow": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
}
MATS = dict(FALLBACKS)

# Real kit meshes (loaded before anything is destroyed; a missing mesh is logged once and
# its builder uses a built fallback piece).
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",      # pivot at the base, ~9.5 m at scale 1
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",    # strap-leaf shrub, pivot at the soil
}
REAL = {}          # mesh key -> loaded StaticMesh (only the ones that exist)
PALM_H = [950.0]   # SM_ext_palm height at scale 1 (read from its bounds when it loads)

# Invented names only (never a real business). Complexes take them in order.
NAMES = ["COIL HOUSE", "THE TWIST"]
BAR_NAMES = ["THE CORKSCREW", "THE SPLASH BAR"]

LOG = []
COUNT = {}
SKIPPED = []
RIDES = []         # (ride label, json dict) written at the end of a successful run
M = {}             # material key -> own M_psax_* asset, else checked existing fallback
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

RIM = 150.0            # plinth runs this far past the footprint on every side (cm)
Z_STEP = 20.0          # deck top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # plinth starts this far under the lowest ground (cm)
INNER_HALF = 3000.0    # buildable square half-size: 90 m block less OP.EDGE_KEEP a side
GRID = 250.0           # ground-scan grid pitch (cm)
MAX_RANGE = 150.0      # max ground height range under a plinth (cm)
MARGIN = 100.0         # clearance margin round a plinth (cm)

CX_W, CX_D, CX_H = 4600.0, 3800.0, 4700.0   # complex footprint and claimed height

# Tower (local coords): shaft centre, width/depth, floors, floor height.
TOWER = {"lx": 1300.0, "ly": -900.0, "w": 1400.0, "d": 1400.0, "floors": 12, "fh": 320.0}
TOWER_H = TOWER["floors"] * TOWER["fh"]     # 3840: shaft height over the deck

# Spiral slide (local coords, heights over the deck): helix centre, radius, turns,
# segments, launch height (bridge off the tower roof) and exit height over the pool.
HELIX = {"lx": -900.0, "ly": -100.0, "r": 700.0, "turns": 1.75, "n": 30,
         "top": 3880.0, "exit": 430.0}
TUBE_R = 90.0        # slide tube radius (cm)
RIDE_W = 220.0       # usable channel width for the job-290 ride json

# Resort pool (local coords, heights over the deck).
POOL = {"x0": -2300.0, "x1": -300.0, "y0": -1500.0, "y1": -100.0}
POOL_FLOOR = 40.0    # basin floor top
POOL_WALL = 150.0    # basin wall top
POOL_WATER = 100.0   # open water surface (40 cm of water over the floor, walls above it)


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def make_own_materials():
    """Create this job's own M_psax_* materials in PKG (or reuse them from a previous
    run). Each key falls back to a checked existing material when creation fails, so a
    failed creation never stops the run. Nothing shared is edited."""
    try:
        eal.make_directory(PKG)
    except Exception:
        pass
    for key, (asset, rgb) in OWN_COLORS.items():
        mat = None
        try:
            if eal.does_asset_exist(PKG + "/" + asset):
                mat = unreal.load_asset(PKG + "/" + asset)
                if mat is not None:
                    log(f"own material {asset}: reused")
        except Exception as e:  # noqa: BLE001
            log(f"  note: own material check failed for {asset} ({e})")
            mat = None
        if mat is None:
            try:
                tools = unreal.AssetToolsHelpers.get_asset_tools()
                mat = tools.create_asset(asset, PKG, unreal.Material,
                                         unreal.MaterialFactoryNew())
                expr = unreal.MaterialEditingLibrary.create_material_expression(
                    mat, unreal.MaterialExpressionConstant3Vector, -400, 0)
                expr.constant = unreal.LinearColor(r=rgb[0], g=rgb[1], b=rgb[2], a=1.0)
                try:
                    unreal.MaterialEditingLibrary.connect_material_property(
                        expr, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
                except Exception:  # noqa: BLE001
                    unreal.MaterialEditingLibrary.connect_material_property(
                        expr, "Constant", unreal.MaterialProperty.MP_BASE_COLOR)
                log(f"own material {asset}: created")
            except Exception as e:  # noqa: BLE001
                log(f"  note: own material {asset} not created ({e}); fallback used")
                mat = None
        if mat is not None:
            M[key] = mat
            try:
                base = mat.get_base_material() if hasattr(mat, "get_base_material") else mat
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception:  # noqa: BLE001
                pass


def load_fallbacks():
    """Checked existing materials for every key this job's own creation missed. A key
    with nothing loadable stops the run before anything is destroyed."""
    for key, paths in MATS.items():
        if key in M:
            continue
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
            raise RuntimeError(f"no material for '{key}' (tried {', '.join(paths)})")
    own = sum(1 for k in M if eal.does_asset_exist(PKG + "/" + OWN_COLORS[k][0]))
    log(f"materials: {len(M)} ready ({own} own M_psax_*, rest checked existing fallbacks)")


def load_real_meshes():
    """The real kit meshes that exist (loaded before anything is destroyed). A missing
    mesh is logged once here and its builder uses a built fallback piece."""
    for key, path in MESH_PATHS.items():
        sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
        if sm is None:
            log(f"  note: real mesh {key} missing ({path}): built piece used instead")
            continue
        REAL[key] = sm
        if key == "palm":
            try:
                bb = sm.get_bounding_box()
                PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
            except Exception as e:  # noqa: BLE001
                log(f"  note: palm bounds not read ({e}); assuming {PALM_H[0]:.0f} cm")
    log(f"real meshes: {len(REAL)} of {len(MESH_PATHS)} loaded"
        + (f"; palm {PALM_H[0]:.0f} cm tall at scale 1" if "palm" in REAL else ""))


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a psax_ actor to clean up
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
    if mat is not None:      # None keeps the mesh's own slot materials (the real kit meshes)
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    return a


NO_SHADOW = ("glow", "water", "warmglass", "glass", "bulb", "sign", "uplight", "flame",
             "candle", "foam", "wire")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A complex builds into its own Batch, merged only
    if its spot checks out, so a failed complex leaves nothing behind."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is None:       # a real kit mesh keeps its own slot materials
            mk = "-"
        elif mk not in MATS:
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

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cone centred on x, y, z, apex up, its axis along local z before the turn."""
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (its own size/pivot, scale factors about that pivot)."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def snapshot(self):
        return ({k: len(v) for k, v in self.q.items()}, len(self.texts), len(self.lights))

    def rollback(self, snap):
        counts, nt, nl = snap
        for k in [k for k in self.q if k not in counts]:
            del self.q[k]
        for k, n in counts.items():
            del self.q[k][n:]
        del self.texts[nt:]
        del self.lights[nl:]

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      None if mk == "-" else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_USED_LABELS = set()


def uniq(label):
    """A label that is unique in the run (a re-run destroys all psax_ actors first, so per-run is enough)."""
    n, k = label, 2
    while n in _USED_LABELS:
        n = f"{label}_{k}"
        k += 1
    _USED_LABELS.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the facade's outward normal)."""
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
    """The WurkRide actor for job 290 at a slide launch: found by label too."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Rides")
    try:
        a.set_editor_property("tags", list(a.tags) + [unreal.Name("WurkRide")])
        log(f"  ride mark {P + label} tagged WurkRide at ({x:.0f},{y:.0f},{z:.0f})")
    except Exception as e:  # noqa: BLE001
        log(f"  ride mark {P + label} at ({x:.0f},{y:.0f},{z:.0f}) (tag not set: {e}; find it by label)")
    bump("ride marks")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz.
    box() takes lx, ly, z0 (bottom), z1 (top), sx (along x), sy (along y)."""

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

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def cone(self, label, mk, lx, ly, zc, length, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + zc, length, r, self.yaw)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def tube_seg(self, label, mk, p0, p1, r):
        """A tube segment between two world points (a z-cylinder turned onto p0->p1)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r < 0.3:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        self.b.cyl(label, mk, (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0,
                   (p0[2] + p1[2]) / 2.0, ln, r, yaw, pitch)

    def bar(self, label, mk, lx0, ly0, z0, lx1, ly1, z1, thick):
        """A straight square beam between two local points (for rails, legs, braces)."""
        x0, y0 = self.world(lx0, ly0)
        x1, y1 = self.world(lx1, ly1)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz > 0 else -90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, self.oz + (z0 + z1) / 2.0,
                   ln, thick, thick, yaw, pitch)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


# ------------------------------------------------------------------ site layout
# Traced labels this complex may stand on (bare/graded ground, paving, decks), and labels
# it never stands on (water, pools, roofs, roads, furniture, other jobs' footprints).
GROUND_WORDS = ("deck", "paving", "pave", "sand", "lawn", "court", "plinth", "pad", "lot", "ground",
                "landscape", "terrain", "walk", "plaza", "floor", "slab", "boardwalk", "stone",
                "marble", "inlay", "grass")
BLOCK_WORDS = ("water", "pool", "lagoon", "roof", "podium", "glass", "umb", "cabana", "canopy", "pergola",
               "wall", "rail", "sign", "house", "gar_slab", "rt_deck", "htl_", "villa_body",
               "villa_core", "bc_house", "sofa", "chair", "lounger", "daybed", "table", "bench",
               "fire", "fountain", "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel",
               "slide", "flume", "ride", "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush",
               "flower", "topiary", "bar_counter", "bar_top", "bar_back", "counter", "road", "street",
               "avenue", "asphalt", "kerb", "curb", "lane", "junction", "crossing", "tram", "car_",
               "veh_", "rsrx_", "amrsx_", "amwpx_", "bchrx_", "r3tr_", "grdx_", "shotx_")

# Ring-3 road rects a complex never touches (streets live here; the plinth keeps clear).
ROAD_RECTS = [
    (-139330.0, -7330.0, -121500.0, -118500.0),    # south edge road
    (-139330.0, -136330.0, -121500.0, 109500.0),   # outer (west) edge road
    (-127330.0, -124330.0, -121500.0, 109500.0),   # J-K avenue
    (-139330.0, -115330.0, -109500.0, -106500.0),  # cross street between S9 and S10
]

_world = [None]


def trace_point(x, y, ignore):
    """(z, actor label) of the first hit straight down at (x, y), past HLOD stand-ins; (None, '') on no hit."""
    if _world[0] is None:
        _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(
            _world[0],
            unreal.Vector(x, y, 60000.0), unreal.Vector(x, y, -20000.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
            unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label()
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        if actor is not None and actor.get_class().get_name().startswith("Landscape"):
            return t[5].z, "landscape"
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def is_dry(label):
    """True when a traced hit names a surface a complex may stand on (never water, a pool, a roof,
    a road, furniture or another job's footprint)."""
    if label == "landscape":
        return True
    low = label.lower()
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in GROUND_WORDS)


def clear_of_roads(cx, cy, yaw, w, d):
    """True when the footprint plus its plinth rim keeps 500 cm clear of every ring-3 road rect."""
    x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM + 1000.0, d + 2 * RIM + 1000.0, yaw)
    for rx0, rx1, ry0, ry1 in ROAD_RECTS:
        if x0 < rx1 and rx0 < x1 and y0 < ry1 and ry0 < y1:
            return False
    return True


def try_spot(clear, cx, cy, yaw, w, d, h, what):
    """A spot check in two stages: 5 quick traces first, then the full grid under the plinth,
    then Clearance, then a cross-check against city_clear's own ground trace. Returns
    (mn, mx, aabb) or (None, reason)."""
    ahw = (w + 2 * RIM) / 2.0
    ahd = (d + 2 * RIM) / 2.0
    r = math.radians(yaw)
    # stage 1: centre and inset corners must all be dry (cheap reject before the full grid)
    quick = [(0.0, 0.0), (ahw - 200.0, ahd - 200.0), (-(ahw - 200.0), ahd - 200.0),
             (ahw - 200.0, -(ahd - 200.0)), (-(ahw - 200.0), -(ahd - 200.0))]
    qz = []
    for dx, dy in quick:
        wx = cx + math.cos(r) * dx - math.sin(r) * dy
        wy = cy + math.sin(r) * dx + math.cos(r) * dy
        z, label = trace_point(wx, wy, [])
        if z is None:
            return None, "no ground under the plinth"
        if not is_dry(label):
            return None, f"water, roof, road or furniture under the plinth ({label})"
        qz.append(z)
    if max(qz) - min(qz) > MAX_RANGE + 100.0:
        return None, f"ground varies over {MAX_RANGE:.0f} cm"
    # stage 2: the full grid under the footprint and its rim
    zs = []
    nx = max(3, int(round((w + 2 * RIM) / GRID)))
    ny = max(3, int(round((d + 2 * RIM) / GRID)))
    for i in range(nx + 1):
        for j in range(ny + 1):
            dx = -ahw + (w + 2 * RIM) * i / nx
            dy = -ahd + (d + 2 * RIM) * j / ny
            wx = cx + math.cos(r) * dx - math.sin(r) * dy
            wy = cy + math.sin(r) * dx + math.cos(r) * dy
            z, label = trace_point(wx, wy, [])
            if z is None:
                return None, "no ground under the plinth"
            if not is_dry(label):
                return None, f"water, roof, road or furniture under the plinth ({label})"
            zs.append(z)
    mn, mx = min(zs), max(zs)
    if mx - mn > MAX_RANGE:
        return None, f"ground varies over {MAX_RANGE:.0f} cm"
    x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
    why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW - 20.0, mx + Z_STEP + h, margin=MARGIN)
    if why is not None:
        return None, f"blocked by {why}"
    for dx, dy in quick:                       # stand on clear.ground, never on a guessed height
        wx = cx + math.cos(r) * dx - math.sin(r) * dy
        wy = cy + math.sin(r) * dx + math.cos(r) * dy
        gz = clear.ground(wx, wy)
        if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
            return None, "city_clear ground disagrees with the scan"
    return (mn, mx, (x0, x1, y0, y1)), None


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The cardinal yaw facing the district centre (r3_resort's convention), degrees."""
    cx, cy = block_centre(block)
    tx, ty = DP.DISTRICTS["resort"]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def block_offsets(lim):
    """Candidate centres round a block centre, nearest first; wider when the footprint is small."""
    offs = [(0.0, 0.0)]
    for step in (500.0, 1000.0, 1500.0):
        if lim >= step:
            for dx, dy in ((step, 0.0), (-step, 0.0), (0.0, step), (0.0, -step),
                           (step, step), (-step, step), (step, -step), (-step, -step)):
                offs.append((dx, dy))
    return offs


def find_spot(clear, block_order, w, d, h, what):
    """The first clear dry level spot on the resort blocks, centre-out per block, or (None, tally)."""
    tally = {}
    for block in block_order:
        yaw = front_yaw(block)
        cxb, cyb = block_centre(block)
        lim = INNER_HALF - 100.0 - max(w, d) / 2.0 - RIM
        if lim < 0:
            tally["footprint too big for the buildable square"] = tally.get(
                "footprint too big for the buildable square", 0) + 1
            continue
        for dx, dy in block_offsets(lim):
            cx, cy = cxb + dx, cyb + dy
            if not clear_of_roads(cx, cy, yaw, w, d):
                tally["too near a ring-3 road"] = tally.get("too near a ring-3 road", 0) + 1
                continue
            got, reason = try_spot(clear, cx, cy, yaw, w, d, h, what)
            if got is not None:
                mn, mx, aabb = got
                return {"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                        "where": f"block {block}"}, tally
            tally[reason] = tally.get(reason, 0) + 1
    return None, tally


# ------------------------------------------------------------------ builders
def platform(b, cx, cy, yaw, w, d, mn, mx):
    """The complex's own stone plinth (solid, from under the lowest ground) with a paved deck on
    top (deck top mx + Z_STEP). A pale border band runs round the deck edge, 2 cm proud of it.
    Returns the deck top z."""
    deck = mx + Z_STEP
    ptop = deck - 12.0
    b.box("plinth", "stone", cx, cy, (mn - PLINTH_BELOW + ptop) / 2.0,
          w + 2 * RIM, d + 2 * RIM, ptop - (mn - PLINTH_BELOW), yaw=yaw)
    b.box("deck", "deck", cx, cy, ptop + 6.0, w, d, 12.0, yaw=yaw)
    for lx, ly, sx, sy in ((0.0, -(d / 2.0 - 30.0), w, 60.0),
                           (0.0, d / 2.0 - 30.0, w, 60.0),
                           (-(w / 2.0 - 30.0), 0.0, 60.0, d - 120.0),
                           (w / 2.0 - 30.0, 0.0, 60.0, d - 120.0)):
        wx, wy = rel(cx, cy, yaw, lx, ly)
        b.box("deck_band", "coping", wx, wy, deck + 1.0, sx, sy, 2.0, yaw=yaw)
    bump("plinth")
    return deck


def build_tower(f, name):
    """The 12-storey apartment tower: shaft, fins, balconies, windows, lobby, roof deck."""
    t = TOWER
    cx, cy, w, d, floors, fh = t["lx"], t["ly"], t["w"], t["d"], t["floors"], t["fh"]
    x0, x1, y0, y1 = cx - w / 2.0, cx + w / 2.0, cy - d / 2.0, cy + d / 2.0
    # shaft (one tall box) and dark corner fins
    f.box("shaft", "render", cx, cy, 0.0, TOWER_H, w, d)
    for fx, fy in ((x0, y0), (x0, y1), (x1, y0), (x1, y1)):
        f.box("fin", "metal", fx, fy, 0.0, TOWER_H, 70.0, 70.0)
    # per-floor balconies with glass rails on the west and south faces, warm windows
    for fl in range(floors):
        z = fl * fh
        f.box("balcony", "deck", x0 - 85.0, cy, z + 88.0, 170.0, 1100.0, 24.0)
        f.box("balcony_rail", "glass", x0 - 160.0, cy, z + 100.0, 20.0, 1100.0, 95.0)
        f.box("balcony", "deck", cx, y0 - 85.0, z + 88.0, 1100.0, 170.0, 24.0)
        f.box("balcony_rail", "glass", cx, y0 - 160.0, z + 100.0, 1100.0, 20.0, 95.0)
        for wx in (-350.0, 0.0, 350.0):
            f.box("window_w", "warmglass", x0 - 8.0, cy + wx, z + 190.0, 24.0, 260.0, 180.0)
            f.box("window_s", "warmglass", cx + wx, y0 - 8.0, z + 190.0, 260.0, 24.0, 180.0)
    bump("tower_floors", floors)
    # lit name band on the south face, near the crown
    f.text("name_band", name, cx, y0 - 30.0, TOWER_H - 240.0, 220, (255, 225, 170), yaw=-90.0)
    # ground lobby: dark recess, glass front, canopy, path slabs
    f.box("lobby_recess", "metal", x0 - 20.0, cy, 0.0, 140.0, 140.0, 700.0)
    f.box("lobby_glass", "glass", x0 - 90.0, cy, 0.0, 280.0, 40.0, 620.0)
    f.box("lobby_canopy", "metal", x0 - 260.0, cy, 300.0, 324.0, 360.0, 760.0)
    f.box("lobby_canopy_edge", "glow", x0 - 430.0, cy, 296.0, 312.0, 20.0, 740.0)
    for i in range(3):
        f.box("lobby_path", "coping", x0 - 560.0 - i * 320.0, cy, 2.0, 300.0, 700.0, 8.0)
    # roof: slab, parapet, stair bulkhead, pergola, planters, safety rails
    f.box("roof_slab", "deck", cx, cy, TOWER_H, TOWER_H + 30.0, w + 100.0, d + 100.0)
    f.box("parapet_n", "render", cx, y1 + 30.0, TOWER_H + 30.0, TOWER_H + 140.0, w + 100.0, 40.0)
    f.box("parapet_s", "render", cx, y0 - 30.0, TOWER_H + 30.0, TOWER_H + 140.0, w + 100.0, 40.0)
    f.box("parapet_e", "render", x1 + 30.0, cy, TOWER_H + 30.0, TOWER_H + 140.0, 40.0, d + 100.0)
    f.box("parapet_w", "glass", x0 - 30.0, cy, TOWER_H + 30.0, TOWER_H + 140.0, 30.0, d + 100.0)
    f.box("bulkhead", "render", cx + 350.0, cy + 350.0, TOWER_H + 30.0, TOWER_H + 290.0, 300.0, 420.0)
    f.box("bulkhead_door", "metal", cx + 350.0, cy + 130.0, TOWER_H + 30.0, TOWER_H + 250.0, 160.0, 24.0)
    for px in (-1.0, 1.0):
        for py in (-1.0, 1.0):
            f.box("pergola_post", "metal", cx - 250.0 + px * 260.0, cy + 250.0 + py * 200.0,
                  TOWER_H + 30.0, TOWER_H + 300.0, 36.0, 36.0)
    for i in range(3):
        f.box("pergola_beam", "metal", cx - 250.0, cy + 50.0 + i * 200.0,
              TOWER_H + 300.0, TOWER_H + 336.0, 560.0, 30.0)
    f.box("pergola_top", "fabricteal", cx - 250.0, cy + 250.0, TOWER_H + 336.0, TOWER_H + 352.0, 600.0, 440.0)
    for px, py in ((x0 + 150.0, y1 - 150.0), (x1 - 150.0, y1 - 150.0)):
        f.box("roof_planter", "stone", px, py, TOWER_H + 30.0, TOWER_H + 130.0, 260.0, 260.0)
        f.box("roof_soil", "soil", px, py, TOWER_H + 130.0, TOWER_H + 142.0, 220.0, 220.0)
        shrub_at(f, px, py, TOWER_H + 142.0)
    f.light("roof_light", cx - 250.0, cy + 250.0, TOWER_H + 280.0, 400.0, 1400.0)


def helix_points():
    """Tube centreline points (local coords, heights over the deck): the helix then a
    straight runout over the pool's deep end. Returns (pts, top_pt, exit_pt)."""
    h = HELIX
    total = h["turns"] * 2.0 * math.pi
    th0 = 1.5 * math.pi - total          # start angle: the launch sits west of the tower
    pts = []
    for i in range(h["n"]):
        th = th0 + (i + 0.5) * total / h["n"]
        z = h["top"] - (th - th0) / total * (h["top"] - h["exit"])
        pts.append((h["lx"] + h["r"] * math.cos(th), h["ly"] + h["r"] * math.sin(th), z))
    ex, ey, ez = pts[-1]
    dx = ex - pts[-2][0]                # runout keeps the exit tangent (toward +lx here)
    run = [(ex + dx * 0.55, ey, ez - 45.0), (ex + dx * 1.15, ey, ez - 110.0)]
    pts = pts + run
    return pts, pts[0], pts[-1]


def build_slide(f, ride_pts):
    """The spiral tube slide: banded tube on posts, launch bridge, arch, operator cabin."""
    h = HELIX
    pts = ride_pts
    n = h["n"]
    # tube: alternating coral/cream segments between close joints (60 cm overlap each end)
    for i in range(len(pts) - 1):
        a = pts[max(0, i - 1)] if i == 0 else pts[i - 1]
        b = pts[min(len(pts) - 1, i + 1)]
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0:
            continue
        ux, uy, uz = dx / ln, dy / ln, dz / ln
        p0 = (pts[i][0] - ux * 30.0, pts[i][1] - uy * 30.0, pts[i][2] - uz * 30.0)
        p1 = (pts[i + 1][0] + ux * 30.0, pts[i + 1][1] + uy * 30.0, pts[i + 1][2] + uz * 30.0)
        f.tube_seg("tube", "slideA" if i % 2 == 0 else "slideB", p0, p1, TUBE_R)
    bump("tube_segments", len(pts) - 1)
    # support posts every third helix segment (piers in the pool stand on the basin floor)
    for i in range(1, n, 3):
        px, py, pz = pts[i]
        if POOL["x0"] < px < POOL["x1"] and POOL["y0"] < py < POOL["y1"]:
            base = POOL_FLOOR
            f.box("pier", "stone", px, py, base, base + 60.0, 220.0, 220.0)
        else:
            base = 0.0
        f.cyl("post", "metal", px, py, base, pz - TUBE_R, 28.0)
        f.box("post_cap", "metal", px, py, pz - TUBE_R - 20.0, pz - TUBE_R + 10.0, 200.0, 200.0)
    mx, my, mz = pts[-2]
    f.cyl("post", "metal", mx, my, POOL_FLOOR, mz - TUBE_R, 28.0)
    f.box("pier", "stone", mx, my, POOL_FLOOR, POOL_FLOOR + 60.0, 220.0, 220.0)
    # launch bridge from the tower roof to the helix top, with rails
    sx = ride_pts[0][0]
    tx0, tx1 = TOWER["lx"] - TOWER["w"] / 2.0, sx + 60.0
    f.box("bridge", "deck", (tx0 + tx1) / 2.0, HELIX["ly"], HELIX["top"] - 50.0, HELIX["top"] - 20.0,
          tx1 - tx0, 180.0)
    for side in (-1.0, 1.0):
        f.box("bridge_rail", "glass", (tx0 + tx1) / 2.0, HELIX["ly"] + side * 85.0,
              HELIX["top"] - 20.0, HELIX["top"] + 80.0, tx1 - tx0, 20.0)
    # launch arch signed SLIDE LAUNCH, and the operator cabin on the roof
    ax = sx + 40.0
    for side in (-1.0, 1.0):
        f.box("arch_post", "slideA", ax, HELIX["ly"] + side * 150.0,
              HELIX["top"] - 20.0, HELIX["top"] + 330.0, 40.0, 40.0)
    f.box("arch_beam", "slideA", ax, HELIX["ly"], HELIX["top"] + 330.0, HELIX["top"] + 380.0, 50.0, 350.0)
    f.text("launch_sign", "SLIDE LAUNCH", ax - 40.0, HELIX["ly"], HELIX["top"] + 220.0, 90, (255, 240, 220), yaw=180.0)
    f.box("cabin", "render", TOWER["lx"] - 350.0, -450.0, TOWER_H + 30.0, TOWER_H + 290.0, 260.0, 220.0)
    f.box("cabin_roof", "metal", TOWER["lx"] - 350.0, -450.0, TOWER_H + 290.0, TOWER_H + 314.0, 320.0, 280.0)
    f.box("cabin_counter", "deck", TOWER["lx"] - 490.0, -450.0, TOWER_H + 130.0, TOWER_H + 240.0, 40.0, 200.0)
    f.text("cabin_sign", "SLIDE CREW", TOWER["lx"] - 350.0, -575.0, TOWER_H + 200.0, 70, (255, 225, 170), yaw=-90.0)
    f.light("launch_light", ax, HELIX["ly"], HELIX["top"] + 300.0, 500.0, 1600.0)


def build_pool(f):
    """The resort pool: basin floor, walls, open water, coping, steps, ledge."""
    x0, x1, y0, y1 = POOL["x0"], POOL["x1"], POOL["y0"], POOL["y1"]
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    f.box("basin_floor", "coping", cx, cy, 0.0, POOL_FLOOR, x1 - x0, y1 - y0)
    f.box("wall_n", "stone", cx, y1 - 25.0, 0.0, POOL_WALL, x1 - x0, 50.0)
    f.box("wall_s", "stone", cx, y0 + 25.0, 0.0, POOL_WALL, x1 - x0, 50.0)
    f.box("wall_e", "stone", x1 - 25.0, cy, 0.0, POOL_WALL, 50.0, y1 - y0)
    f.box("wall_w", "stone", x0 + 25.0, cy, 0.0, POOL_WALL, 50.0, y1 - y0)
    # open water sheet: top 50 cm under the wall tops, bottom on the basin floor
    f.box("pool_water", "water", cx, cy, POOL_FLOOR, POOL_WATER, x1 - x0 - 100.0, y1 - y0 - 100.0)
    for lx, ly, sx, sy in ((cx, y1 - 25.0, x1 - x0 + 60.0, 110.0),
                           (cx, y0 + 25.0, x1 - x0 + 60.0, 110.0),
                           (x1 - 25.0, cy, 110.0, y1 - y0 - 60.0),
                           (x0 + 25.0, cy, 110.0, y1 - y0 - 60.0)):
        f.box("coping", "coping", lx, ly, POOL_WALL, POOL_WALL + 20.0, sx, sy)
    # submerged entry steps at the west corner, outer steps up the south wall
    for i in range(3):
        f.box("pool_step", "coping", x0 + 200.0 + i * 130.0, y0 + 200.0,
              POOL_FLOOR + i * 22.0, POOL_FLOOR + 22.0 + i * 22.0, 130.0, 420.0)
    for i in range(2):
        f.box("deck_step", "stone", cx - 400.0 + i * 130.0, y0 - 90.0 - i * 130.0,
              i * 55.0, 55.0 + i * 55.0, 130.0, 130.0)
    # submerged ledge along the north wall you can see under the surface
    f.box("pool_ledge", "coping", cx, y1 - 220.0, POOL_FLOOR, POOL_FLOOR + 24.0, x1 - x0 - 200.0, 160.0)
    bump("pool")


def shrub_at(f, lx, ly, z0):
    """A small leafy shrub on the soil: three overlapping leaf crowns."""
    f.ell("shrub", "leaf", lx, ly, z0 + 45.0, 55.0, 55.0, 45.0)
    f.ell("shrub", "leaf", lx - 30.0, ly + 20.0, z0 + 30.0, 40.0, 40.0, 30.0)
    f.ell("shrub", "leaf", lx + 30.0, ly - 20.0, z0 + 32.0, 42.0, 42.0, 32.0)


def palm_at(f, lx, ly, z0, rng):
    """A palm in a planter: the real kit palm when it loaded, else a built trunk and fronds."""
    f.box("planter", "stone", lx, ly, z0, z0 + 100.0, 260.0, 260.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 100.0, z0 + 112.0, 220.0, 220.0)
    if "palm" in REAL:
        s = 700.0 / PALM_H[0]
        f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, z0 + 112.0,
               yaw=rng.uniform(0.0, 360.0), sx=s, sz=s)
        bump("palms")
        return
    f.cyl("trunk", "soil", lx, ly, z0 + 112.0, z0 + 712.0, 26.0)
    for k in range(5):
        yaw = k * 72.0 + rng.uniform(-8.0, 8.0)
        r = math.radians(yaw)
        f.ell("frond", "leaf", lx + math.cos(r) * 130.0, ly + math.sin(r) * 130.0,
              z0 + 712.0, 150.0, 42.0, 22.0, yaw)
    bump("palms_built")


def cabana(f, lx, ly, rng):
    """A poolside cabana: four posts, a fabric roof, a back curtain, a daybed with cushion."""
    for px in (-160.0, 160.0):
        for py in (-140.0, 140.0):
            f.box("cabana_post", "metal", lx + px, ly + py, 0.0, 280.0, 32.0, 32.0)
    f.box("cabana_roof", "fabric", lx, ly, 280.0, 300.0, 420.0, 380.0)
    f.box("cabana_trim", "fabricteal", lx, ly - 185.0, 240.0, 280.0, 400.0, 16.0)
    f.box("cabana_curtain", "fabric", lx, ly + 150.0, 60.0, 280.0, 380.0, 24.0)
    f.box("daybed", "deck", lx, ly - 20.0, 40.0, 85.0, 300.0, 200.0)
    f.box("daybed_pad", "fabricteal", lx, ly - 20.0, 85.0, 105.0, 280.0, 180.0)
    bump("cabanas")


def lounger(f, lx, ly, yaw):
    """A pool lounger: frame, tilted back, cushion."""
    g = f.sub(lx, ly, yaw)
    g.box("lounger", "deck", 0.0, 0.0, 25.0, 55.0, 190.0, 70.0)
    g.box("lounger_back", "deck", -105.0, 0.0, 55.0, 130.0, 90.0, 70.0, pitch=35.0)
    g.box("lounger_pad", "fabric", 0.0, 0.0, 55.0, 70.0, 185.0, 65.0)
    bump("loungers")


def umbrella(f, lx, ly, mk):
    """A shade umbrella: pole, fabric cone, base."""
    f.box("umbrella_base", "stone", lx, ly, 0.0, 30.0, 90.0, 90.0)
    f.cyl("umbrella_pole", "metal", lx, ly, 30.0, 260.0, 14.0)
    f.cone("umbrella_top", mk, lx, ly, 330.0, 120.0, 150.0)
    bump("umbrellas")


def pool_bar(f, bar_name):
    """The pool bar: counter, stools, back shelf with bottles, pendants, canopy, sign."""
    cx, cy = 1300.0, 800.0
    f.box("bar_counter", "stone", cx, cy, 0.0, 110.0, 800.0, 70.0)
    f.box("bar_top", "deck", cx, cy, 110.0, 122.0, 840.0, 110.0)
    f.box("bar_foot", "metal", cx, cy - 60.0, 20.0, 32.0, 760.0, 16.0)
    for i in range(4):
        sx = cx - 270.0 + i * 180.0
        f.cyl("bar_stool_post", "metal", sx, cy - 160.0, 0.0, 75.0, 12.0)
        f.cyl("bar_stool_seat", "fabricteal", sx, cy - 160.0, 75.0, 95.0, 32.0)
    f.box("bar_shelf", "deck", cx, cy + 220.0, 120.0, 140.0, 760.0, 60.0)
    f.box("bar_back", "render", cx, cy + 270.0, 0.0, 300.0, 800.0, 40.0)
    for i, mk in enumerate(("slideA", "fabricteal", "slideB")):
        f.cyl("bar_bottle", mk, cx - 200.0 + i * 200.0, cy + 220.0, 140.0, 200.0, 22.0)
    for px in (-350.0, 350.0):
        f.box("bar_post", "metal", cx + px, cy - 60.0, 0.0, 340.0, 36.0, 36.0)
        f.box("bar_post", "metal", cx + px, cy + 220.0, 0.0, 340.0, 36.0, 36.0)
    f.box("bar_canopy", "fabric", cx, cy + 80.0, 340.0, 356.0, 860.0, 420.0)
    for px in (-200.0, 200.0):
        f.cyl("bar_pendant", "metal", cx + px, cy, 266.0, 356.0, 8.0)
        f.ell("bar_globe", "glow", cx + px, cy, 240.0, 26.0, 26.0, 26.0)
    f.text("bar_sign", bar_name, cx, cy + 292.0, 210.0, 130, (255, 225, 170), yaw=0.0)
    f.light("bar_light", cx - 200.0, cy, 260.0, 400.0, 1300.0)
    f.light("bar_light", cx + 200.0, cy, 260.0, 400.0, 1300.0)
    bump("bars")


def festoon_pole(f, lx, ly, with_light):
    """A festoon pole: anchor plate, tapered pole, cap, and an optional warm light."""
    f.box("festoon_base", "metal", lx, ly, 0.0, 16.0, 120.0, 120.0)
    f.cyl("festoon_pole", "metal", lx, ly, 16.0, 436.0, 16.0)
    f.ell("festoon_cap", "glow", lx, ly, 448.0, 24.0, 24.0, 18.0)
    if with_light:
        f.light("festoon_light", lx, ly, 420.0, 350.0, 1500.0)


def bollard(f, lx, ly):
    """A lantern bollard: short post with a glowing lens."""
    f.box("bollard", "metal", lx, ly, 0.0, 90.0, 36.0, 36.0)
    f.box("bollard_lens", "glow", lx, ly, 90.0, 130.0, 28.0, 28.0)


def lifeguard_chair(f, lx, ly, yaw):
    """A lifeguard chair facing the pool: legs, cabin, rail, shade."""
    g = f.sub(lx, ly, yaw)
    for px in (-70.0, 70.0):
        for py in (-70.0, 70.0):
            g.box("guard_leg", "metal", px, py, 0.0, 220.0, 24.0, 24.0)
    g.box("guard_cabin", "render", 0.0, 0.0, 220.0, 300.0, 200.0, 180.0)
    g.box("guard_rail", "metal", 110.0, 0.0, 300.0, 360.0, 16.0, 180.0)
    g.box("guard_shade", "fabric", 0.0, 0.0, 360.0, 376.0, 260.0, 240.0)
    g.text("guard_sign", "GUARD", 0.0, -95.0, 265.0, 60, (255, 240, 220))
    bump("lifeguard")


def fire_pit(f, lx, ly, rng):
    """A fire pit with three stools: stone ring, glow, no-smoke light."""
    for k in range(8):
        r = math.radians(k * 45.0)
        f.box("fire_ring", "stone", lx + math.cos(r) * 90.0, ly + math.sin(r) * 90.0,
              0.0, 55.0, 60.0, 60.0, yaw=k * 45.0)
    f.ell("fire_glow", "glow", lx, ly, 60.0, 55.0, 55.0, 30.0)
    f.light("fire_light", lx, ly, 120.0, 300.0, 1200.0, rgb=(255, 170, 100))
    for k in range(3):
        r = math.radians(k * 120.0 + 30.0)
        f.cyl("fire_stool", "fabricteal", lx + math.cos(r) * 260.0, ly + math.sin(r) * 260.0,
              0.0, 55.0, 40.0)
    bump("fire_pits")


def build_deck(f, name, bar_name, rng):
    """The pool deck hangouts round the tower, slide and pool."""
    # loungers with umbrellas along the pool's south edge, facing the water
    for i, lx in enumerate((-1800.0, -1500.0, -1200.0, -900.0)):
        lounger(f, lx, -1700.0, 90.0)
    umbrella(f, -1650.0, -1700.0, "fabric")
    umbrella(f, -1050.0, -1700.0, "fabricteal")
    # cabanas on the north lawn
    for lx, ly in ((-1900.0, 1250.0), (-1200.0, 1400.0), (1500.0, 1450.0)):
        cabana(f, lx, ly, rng)
    # pool bar, fire pit, palms, festoon poles, bollards, lifeguard chair
    pool_bar(f, bar_name)
    fire_pit(f, 400.0, 1500.0, rng)
    for lx, ly in ((2150.0, -1700.0), (-2150.0, 1600.0), (2150.0, 300.0)):
        palm_at(f, lx, ly, 0.0, rng)
    festoon_pole(f, -2000.0, 900.0, True)
    festoon_pole(f, 300.0, 900.0, False)
    festoon_pole(f, -2000.0, -200.0, True)
    festoon_pole(f, 300.0, -200.0, False)
    for lx in (400.0, 800.0, 1200.0, 1600.0):
        bollard(f, lx, 400.0)
    lifeguard_chair(f, -350.0, -1250.0, 135.0)
    # entry sign at the south-west corner, facing out to the street
    f.box("entry_post_l", "metal", -2120.0, -1720.0, 0.0, 300.0, 30.0, 30.0)
    f.box("entry_post_r", "metal", -1880.0, -1720.0, 0.0, 300.0, 30.0, 30.0)
    f.box("entry_board", "render", -2000.0, -1720.0, 180.0, 330.0, 300.0, 30.0)
    f.text("entry_sign", name, -2000.0, -1705.0, 255.0, 110, (255, 240, 220), yaw=45.0)
    f.light("entry_light", -2000.0, -1650.0, 360.0, 350.0, 1300.0)
    bump("deck")


def build_complex(f, name, bar_name, rng):
    """One slide-apartment complex: plinth is built by the caller; tower, slide, pool, deck."""
    ride_local, top_local, exit_local = helix_points()
    build_tower(f, name)
    build_slide(f, ride_local)
    build_pool(f)
    build_deck(f, name, bar_name, rng)
    return ride_local, top_local, exit_local


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    make_own_materials()          # this job's own M_psax_* assets (fallbacks checked next)
    load_fallbacks()              # before anything is destroyed: a missing asset stops the run intact
    load_real_meshes()            # same: a missing mesh only switches builders to their fallback
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
    log(f"destroyed previous {P}* actors (this run only)")
    clear = CC.Clearance(own_prefix=P, log=log)
    blocks = DP.theme_blocks("resort")
    centre = DP.DISTRICTS["resort"]["centre"]
    block_order = sorted(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                                            block_centre(bl)[1] - centre[1]))
    log(f"resort blocks ({len(blocks)}), centre-out order: {', '.join(block_order)}")

    master = Batch()
    built = []
    tally_all = {}
    for idx, (name, bar_name) in enumerate(zip(NAMES, BAR_NAMES)):
        rng = random.Random(4000 + idx)
        spot, tally = find_spot(clear, block_order, CX_W, CX_D, CX_H, name)
        for k, v in tally.items():
            tally_all[k] = tally_all.get(k, 0) + v
        if spot is None:
            log(f"no spot for {name}: {tally}")
            SKIPPED.append(name)
            continue
        cx = Batch()
        snap = cx.snapshot()
        try:
            deck = platform(cx, spot["cx"], spot["cy"], spot["yaw"], CX_W, CX_D,
                            spot["mn"], spot["mx"])
            f = Frame(cx, spot["cx"], spot["cy"], deck, spot["yaw"])
            ride_local, _top, _exit = build_complex(f, name, bar_name, rng)
            world_pts = []
            for lx, ly, z in ride_local:
                wx, wy = rel(spot["cx"], spot["cy"], spot["yaw"], lx, ly)
                world_pts.append([round(wx, 1), round(wy, 1), round(deck + z, 1)])
            ride = {"points": world_pts, "width": RIDE_W, "top": world_pts[0], "exit": world_pts[-1]}
        except Exception:
            cx.rollback(snap)
            log(f"builder failed for {name}, spot skipped\n{traceback.format_exc()}")
            SKIPPED.append(name)
            continue
        master.merge(cx)
        x0, x1, y0, y1 = spot["aabb"]
        clear.claim(x0, x1, y0, y1, spot["mn"] - PLINTH_BELOW - 20.0, spot["mx"] + Z_STEP + CX_H)
        RIDES.append((f"{P}ride_{idx + 1}", ride))
        built.append((name, spot))
        log(f"built {name} ({CX_W / 100:.0f}x{CX_D / 100:.0f} m) at "
            f"({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f}, {spot['where']}, "
            f"ground {spot['mn']:.0f}..{spot['mx']:.0f}")
    master.flush()
    for label, ride in RIDES:
        try:
            os.makedirs(RIDES_DIR, exist_ok=True)
            with open(os.path.join(RIDES_DIR, label + ".json"), "w") as fh:
                json.dump(ride, fh)
            log(f"ride record {label}.json: {len(ride['points'])} centreline points")
        except Exception as e:  # noqa: BLE001
            log(f"  note: ride record {label}.json not written ({e})")
        try:
            tx, ty, tz = ride["top"]
            ride_mark(label[len(P):], tx, ty, tz)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ride mark {label} not spawned ({e})")
    log(f"complexes built: {len(built)}; skipped: {SKIPPED or 'none'}")
    for k in sorted(tally_all):
        log(f"  skip tally: {k}: {tally_all[k]}")
    log(f"counts: {COUNT}")
    log(f"clearance skips: {clear.skipped}; vegetation cleared: {clear.cleared}")


try:
    run()
except Exception:
    log("FATAL\n" + traceback.format_exc())
finally:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
        fh.write("\n".join(LOG) + "\n")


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
