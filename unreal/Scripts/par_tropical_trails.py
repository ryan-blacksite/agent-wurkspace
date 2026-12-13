"""par_tropical_trails: Hawaii-style jungle garden trails in the big parks (SWARM.md job 370 of the office swarm).

SWARM.md job table, row 370, word for word:
"Hawaii-style jungle garden trails in the big parks: waterfalls into koi ponds, stone paths, tiki-lit bridges, a
hidden garden bar"

SWARM.md, "Paradise hangouts (369-375, Dec 13): add-only", the intro that governs this job, word for word:
"More of Ryan's utopia rule ("Dubai + Vegas + Miami + bougie Chicago + Rodeo Drive + Hawaii paradise ... loaded with
places to hang out"), in new places only. Additions only, your own prefix and folder, `city_clear.Clearance` before
every piece, stand on `clear.ground(x, y)` (on the water's surface for 371-372), invented names, no people, no real
brands, no browns on furniture. Never build on Ryan's tower or inside another job's footprint; skip and log instead.
369 goes on roofs found the way `city_rooftops.py` finds them, never on Ryan's tower. 371-372 keep clear of shipping
lanes, the port piers and the marina berths; 371's islands are new land pieces in the bay, kept off the River Walk
inlet and keep-out (`rw_keepout.py`). 375 reads the avenues from `outskirts_plan.py`. Every RULES.md pass holds (bug
pass, cleanup pass, photoreal bar, cross-check by another AI family)."

SWARM.md, "City build-out rules (Dec 11, jobs 24-33)" (RULES.md), as they apply here:
- Additions only: destroy only your own prefix's actors, at the start of the run. "Removes: nothing."
- Check every spot first with city_clear.Clearance; skip and log anything in the way.
- Stay in your job's places ("in the big parks"); never on Ryan's tower and its plaza.

What it builds (label prefix ptrx_, folder City/Paradise/Trails; engine shapes and existing project meshes and
materials only, no new assets):
Jungle garden trails in the city's big parks. The parks are found at run time: the bayfront park (job 9's parkx_ park) and each landmark park job 92 built in the outskirts (found by clustering oprk_ actors).
Each park gets up to two garden circuits, threaded only through ground Clearance says is free:
- a meandering flagstone trail (irregular pale and grey stone slabs, pebbles, benches, tiki torches, lantern posts),
- a koi pond: a two-course stone rim, dark floor, still water, koi in three colours, lily pads and lotus, reeds,
  edge boulders, a stone lantern, and a rock waterfall at the back with a falling water sheet, a brighter inner
  streak and foam,
- a stream running from the pond under the trail, stone-banked, crossed by an arched stone bridge with black metal
  rails and a tiki torch at each end,
- jungle planting along the trail: ferns, palms, banana plants, bamboo, shrubs, ground cover, flowering clumps,
- a hidden garden bar: a stone-paved deck under a vine-covered pergola, a bar counter with a stone top and brass
  taps, a foliage back wall with lit bottle shelves, stools, a lounge with a fire bowl, planters, hanging lanterns
  and a lit invented name.

Photoreal pass (job 446, pass_par_tropical_trails; same prefix and folder). Every trail, pond, bridge and bar stays
where the base script planned it; nothing outside a claimed box is touched. What the pass fixed and added:
- real meshes instead of engine cubes: benches on SM_ParkX_SlatSeat/SlatBack/Bar, boulders and the falls rocks on
  the SM_Wallx_Stone quarry meshes, flower clumps on stems (they floated);
- koi swim fully under the water surface (their backs broke it), the pond rim and floor are buried on sloped
  ground (the rim floated), bottles stand on their shelves, the deck furniture starts on the deck (2 cm float),
  bridge planks butt with a joint gap (they overlapped), the bar sign clears the foliage wall and the deck edge
  butts at the corners;
- a trail stone is checked clear before it is placed, so a stone can no longer land inside the pond or stream
  claim; the trail closes with a ford stone when the bridge is blocked;
- lit detail: a brass bar rail, backlit bottle shelves, stool collars and cushions, sofa cushions, a lit lens
  in every lantern, bamboo nodes, moss at the falls, lily flowers and mortar beds under the flagstones.

Every piece is checked with city_clear.Clearance first and skipped (and logged) when the spot is not clear; a trail
is planned before it is placed, so a blocked park leaves nothing behind. Nothing else in the level is moved,
hidden, re-materialed or destroyed.

Run in the live editor (PC session only):
    py "Scripts/par_tropical_trails.py"
Log: par_tropical_trails.txt next to this script. Safe to re-run: it destroys every ptrx_ actor first.
"""
import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402

P = "ptrx_"
FOLDER = "City/Paradise/Trails"

LOG = []
COUNT = {}
SKIPPED = []
SITES = []
NAMES = ["The Orchid Lantern", "Fern & Ember", "The Koi Room", "Hala Moon", "The Hidden Frond",
         "Banana Leaf Bar"]
NAME_I = [0]

M = {}
MESH = {}

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

LEAF_A = "/Game/Bay/ParkDetail/SM_ParkX_LeafA"      # ~100 cm ball of crossed leaf cards
LEAF_B = "/Game/Bay/ParkDetail/SM_ParkX_LeafB"
PALM = "/Game/Exterior/Props/SM_ext_palm"           # ~9.5 m palm, pivot at the base
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"         # ~1 m strap-leaf shrub, pivot at the soil
BENCH_SEAT = "/Game/Bay/ParkDetail/SM_ParkX_SlatSeat"   # 180 long y, 9 deep x, 4 thick z, centred
BENCH_BACK = "/Game/Bay/ParkDetail/SM_ParkX_SlatBack"   # 180 long y, 3 deep x, 8 tall z, centred
BENCH_BAR = "/Game/Bay/ParkDetail/SM_ParkX_Bar"         # 100 x 100 x 100 chamfered bar, centred
STONES = ["/Game/Bay/SeawallDetail/SM_Wallx_Stone%d" % i for i in range(6)]  # ~1 m quarry stones, centred
N_STONES = len(STONES)

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
RB = "/Game/City/RealBuildings/"
SG = "/Game/City/Signage/"

# Existing materials only, first choice first. A key with no loadable path stops the run before anything is
# destroyed (RULES checklist item 8). Every path below was checked under unreal/Content/ on this branch.
MATS = {
    "granite": [RB + "M_RB_PathGranite", PLZ + "M_PLZ_StoneDark"],
    "pavers": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Stone"],
    "white": [PLZ + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "concrete": [PLZ + "M_PLZ_Concrete", "/Game/City/Rooftops/M_Roof_Concrete"],
    "water": [PLZ + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": [PLZ + "M_PLZ_Jet", PLZ + "M_PLZ_Glow"],
    "black_metal": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold", LX + "M_Lifex_Bronze"],
    "glass": [SF + "MI_SF_Glass", RB + "M_RB_Glass"],
    "foliage_wall": [SF + "MI_SF_Foliage", "/Game/Materials/Exterior/M_Ext_Leaf"],
    "bottle": [SF + "MI_SF_Bottle", LX + "M_Lifex_BulbWarm"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "shelf_glow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "flame": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbAmber"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "lawn": [PD + "MI_ParkX_Grass", "/Game/Bay/MI_Bay_Lawn"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", PLZ + "M_PLZ_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime", PD + "MI_ParkX_Leaf_plane"],
    "leaf3": [PD + "MI_ParkX_Leaf_oak", PD + "MI_ParkX_Leaf_orn"],
    "fern": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_LeafB"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_b", PD + "MI_ParkX_Leaf_shrub_c"],
    "hedge": [PD + "M_ParkX_HedgeCore", PD + "MI_ParkX_Leaf_shrub_b"],
    "bloom": [PD + "M_ParkX_Bloom", LX + "M_Lifex_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite", PD + "M_ParkX_Bloom"],
    "flower_red": [LX + "M_Lifex_FlowerRed", PD + "M_ParkX_Bloom"],
    "flower_gold": [LX + "M_Lifex_FlowerGold", PD + "M_ParkX_Bloom"],
    "bark": [PD + "MI_ParkX_BarkDark", LX + "MI_Lifex_BarkDark"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "counter": [PD + "MI_ParkX_Pave", PLZ + "M_PLZ_White"],
    "bench_slat": [PD + "M_ParkX_BenchSlat", PLZ + "M_PLZ_White"],
    "bench_metal": [PD + "M_ParkX_BlackMetal", LX + "M_Lifex_Black"],
    "mulch": [PD + "MI_ParkX_Mulch", LX + "M_Lifex_Soil"],
    "warm_down": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", RB + "M_RB_DownlightDim"],
}

NO_SHADOW = ("water", "jet", "glow", "bulb", "flame", "lantern", "glass", "bloom", "shelf", "warm_down", "flower")
MAX_LIGHTS = 18


# ------------------------------------------------------------------ bookkeeping
def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before anything is
    destroyed (RULES checklist item 8)."""
    eal = unreal.EditorAssetLibrary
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
    log(f"materials: {len(M)} existing assets loaded, none created")


def load_meshes():
    eal = unreal.EditorAssetLibrary
    paths = [("leafA", LEAF_A), ("leafB", LEAF_B), ("palm", PALM), ("shrub", SHRUB),
             ("bench_seat", BENCH_SEAT), ("bench_back", BENCH_BACK), ("bench_bar", BENCH_BAR)]
    paths += [("stone%d" % i, p) for i, p in enumerate(STONES)]
    for key, path in paths:
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"mesh {key} missing: {path}")
        MESH[key] = unreal.load_asset(path)
    log(f"meshes: {len(MESH)} existing assets loaded")


eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def inside(rect, x, y, pad=0.0):
    return rect[0] + pad <= x <= rect[1] - pad and rect[2] + pad <= y <= rect[3] - pad


_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m_ in enumerate(mat_list or []):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is None:
            continue
        try:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {_m.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


def mesh_tag(mesh):
    """A short mesh name for ISM labels: one key queued with two meshes must not make two actors with one label."""
    name = mesh if isinstance(mesh, str) else mesh.get_name()
    return name.rstrip("/").rsplit("/", 1)[-1].replace("SM_", "").replace("MI_", "")


class Batch:
    """Queues instances by (part key, mesh, material key); flush() makes one ISM actor per queue, plus the text
    signs and point lights queued with them."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, key, mesh, mk, t, shadow=True):
        self.q.setdefault((key, mesh, mk), [mesh, None if mk is None else M[mk], [], shadow])[2].append(t)

    def mesh(self, key, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None, shadow=None):
        if isinstance(mesh, str) and mesh in MESH:
            mesh = MESH[mesh]
        if shadow is None:
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
        self._put(key, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz), shadow)

    def box(self, key, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=None):
        if min(sx, sy, sz) < 0.4:
            return
        self.mesh(key, CUBE, mk, x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0, shadow)

    def cyl(self, key, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None, shadow=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.25 or length < 0.4:
            return
        self.mesh(key, CYL, mk, x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0, shadow)

    def ell(self, key, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0, shadow=None):
        if min(rx, ry, rz) < 0.25:
            return
        self.mesh(key, SPHERE, mk, x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0, shadow)

    def cone(self, key, mk, x, y, z, length, r, yaw=0.0, shadow=None):
        if r < 0.25 or length < 0.4:
            return
        self.mesh(key, CONE, mk, x, y, z, yaw, 0.0, 0.0, r / 50.0, r / 50.0, length / 100.0, shadow)

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        if len(self.lights) >= MAX_LIGHTS:
            return
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def count(self):
        return sum(len(v[2]) for v in self.q.values())

    def flush(self):
        n = 0
        for (key, mesh, mk), (_, mat, ts, shadow) in sorted(self.q.items(), key=lambda kv: str(kv[0])):
            if not ts:
                continue
            ism_actor(f"{key}_{mk or 'own'}_{mesh_tag(mesh)}", mesh, [mat], ts, shadow)
            n += len(ts)
        for label, text, x, y, z, yaw, size, rgb in self.texts:
            text_now(label, text, x, y, z, yaw, size, rgb)
        for label, x, y, z, intensity, radius, rgb in self.lights:
            light_now(label, x, y, z, intensity, radius, rgb)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor); yaw is the way the sign faces."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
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


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top) unless named *c."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def box(self, key, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(key, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, key, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(key, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, key, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(key, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, key, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch -90 lays it along local +x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(key, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, key, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(key, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def cone(self, key, mk, lx, ly, z0, z1, r, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(key, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw + yaw)

    def mesh(self, key, mesh, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        x, y = self.world(lx, ly)
        self.b.mesh(key, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)


# ------------------------------------------------------------------ ground
WATER_TOL = 5.0


def land(clear, x, y, z_top=60000.0):
    """Ground at x, y, or None over water (the bay's surface is not a place to build a garden)."""
    z = clear.ground(x, y, z_top)
    if z is None or z < -10000.0 or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


def ground_near(clear, x, y, z_ref, tol=200.0):
    z = land(clear, x, y)
    if z is None or abs(z - z_ref) > tol:
        return None
    return z


def site_ground(clear, rect, n=9):
    """The park's ground level: the median of a grid of traces, or None when the land is missing, wet or split
    (fewer than half the samples within 3 m of the median)."""
    zs = []
    for i in range(n):
        for j in range(n):
            x = rect[0] + (rect[1] - rect[0]) * (i + 0.5) / n
            y = rect[2] + (rect[3] - rect[2]) * (j + 0.5) / n
            z = land(clear, x, y)
            if z is not None:
                zs.append(z)
    if not zs:
        return None
    med = sorted(zs)[len(zs) // 2]
    near = [z for z in zs if abs(z - med) <= 300.0]
    if len(near) < max(6, int(len(zs) * 0.5)):
        return None
    return med


# ------------------------------------------------------------------ planting
def fern(f, rng, lx, ly, z0, s=1.0):
    """A fern clump: a few leaf-card rosettes, small and wide."""
    for _ in range(4):
        a = rng.uniform(0.0, 360.0)
        dx, dy = rel(0.0, 0.0, a, rng.uniform(0.0, 18.0) * s, 0.0)
        f.mesh("fern", rng.choice(("leafA", "leafB")), rng.choice(("fern", "leaf2", "leaf")),
               lx + dx, ly + dy, z0 + rng.uniform(10.0, 24.0) * s, yaw=a,
               sx=rng.uniform(0.34, 0.58) * s, sy=rng.uniform(0.34, 0.58) * s, sz=rng.uniform(0.22, 0.36) * s)
    bump("ferns")


def palm(f, rng, lx, ly, z0, h):
    """A real palm mesh at h cm tall (the mesh is ~9.5 m at scale 1, pivot at its base)."""
    s = h / 950.0
    f.mesh("palm", "palm", None, lx, ly, z0 - 2.0, yaw=rng.uniform(0.0, 360.0), sx=s,
           sy=s * rng.uniform(0.92, 1.08), sz=s)
    bump("palms")


def shrub(f, rng, lx, ly, z0, s=1.0):
    f.mesh("shrub", "shrub", None, lx, ly, z0 - 1.0, yaw=rng.uniform(0.0, 360.0), sx=s,
           sy=s * rng.uniform(0.85, 1.15), sz=s * rng.uniform(0.8, 1.2))
    bump("shrubs")


def banana(f, rng, lx, ly, z0, s=1.0):
    """A banana plant: a short striped trunk with big leaves fanning out and drooping."""
    f.cyl("banana_trunk", "bark", lx, ly, z0 - 4.0, z0 + 90.0 * s, 7.0 * s)
    n = rng.randint(5, 7)
    for k in range(n):
        a = k * 360.0 / n + rng.uniform(-14.0, 14.0)
        dx, dy = rel(0.0, 0.0, a, 22.0 * s, 0.0)
        f.ell("banana_leaf", rng.choice(("leaf", "leaf2")), lx + dx, ly + dy,
              z0 + rng.uniform(95.0, 150.0) * s, 42.0 * s, 11.0 * s, 3.0 * s,
              yaw=a, pitch=rng.uniform(28.0, 52.0))
    bump("banana plants")


def bamboo(f, rng, lx, ly, z0, s=1.0):
    """A bamboo clump: thin pale-green canes with node rings and small leaf tops."""
    for _ in range(rng.randint(5, 8)):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.0, 34.0) * s
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        h = rng.uniform(200.0, 380.0) * s
        r = rng.uniform(2.0, 3.4)
        f.cyl("bamboo_cane", "leaf2", lx + dx, ly + dy, z0 - 3.0, z0 + h, r)
        ny = 55.0
        while ny < h - 20.0:
            f.cyl("bamboo_node", "leaf2", lx + dx, ly + dy, z0 + ny, z0 + ny + 2.0, r * 1.3)
            ny += 55.0
        f.ell("bamboo_top", "leaf2", lx + dx, ly + dy, z0 + h - 10.0, rng.uniform(16.0, 26.0),
              rng.uniform(16.0, 26.0), rng.uniform(10.0, 16.0), yaw=a)
    bump("bamboo clumps")


def ground_cover(f, rng, lx, ly, z0):
    for _ in range(rng.randint(3, 5)):
        dx, dy = rel(0.0, 0.0, rng.uniform(0.0, 360.0), rng.uniform(5.0, 40.0), 0.0)
        f.ell("ground_cover", rng.choice(("leaf", "leaf2", "fern")), lx + dx, ly + dy, z0 + rng.uniform(5.0, 12.0),
              rng.uniform(10.0, 22.0), rng.uniform(10.0, 22.0), rng.uniform(4.0, 8.0))
    bump("ground cover")


def flower_clump(f, rng, lx, ly, z0):
    for _ in range(rng.randint(3, 6)):
        dx, dy = rel(0.0, 0.0, rng.uniform(0.0, 360.0), rng.uniform(0.0, 30.0), 0.0)
        h = rng.uniform(18.0, 40.0)
        f.cyl("flower_stem", "leaf2", lx + dx, ly + dy, z0 - 2.0, z0 + h, 0.8)
        f.ell("flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")),
              lx + dx, ly + dy, z0 + h + 2.0, rng.uniform(6.0, 11.0), rng.uniform(6.0, 11.0),
              rng.uniform(5.0, 8.0))
    bump("flower clumps")


def jungle(f, rng, lx, ly, z0, big=True):
    """A jungle planting group on a dark mulch bed: ferns, palms, banana, bamboo, shrubs, ground cover, flowers."""
    f.ell("mulch_bed", "mulch", lx, ly, z0 + 1.5, rng.uniform(55.0, 95.0), rng.uniform(45.0, 80.0), 2.0,
          yaw=rng.uniform(0.0, 360.0))
    k = rng.random()
    if k < 0.30:
        fern(f, rng, lx, ly, z0, rng.uniform(0.9, 1.5))
    elif k < 0.52:
        palm(f, rng, lx, ly, z0, rng.uniform(280.0, 480.0) if big else rng.uniform(220.0, 380.0))
    elif k < 0.66:
        banana(f, rng, lx, ly, z0, rng.uniform(0.8, 1.25))
    elif k < 0.78:
        bamboo(f, rng, lx, ly, z0, rng.uniform(0.7, 1.1))
    elif k < 0.90:
        shrub(f, rng, lx, ly, z0, rng.uniform(0.9, 1.8))
    else:
        fern(f, rng, lx, ly, z0, 1.2)
        ground_cover(f, rng, lx, ly, z0)
    if rng.random() < 0.30:
        ground_cover(f, rng, lx, ly, z0)
    if rng.random() < 0.16:
        flower_clump(f, rng, lx, ly, z0)


# ------------------------------------------------------------------ small props
def boulder(f, rng, lx, ly, z0, s):
    """A half-buried irregular rock: a real SM_Wallx_Stone quarry stone (~1 m at scale 1), tilted and squashed."""
    k = s / 48.0
    f.mesh("boulder", "stone%d" % rng.randrange(N_STONES), rng.choice(("granite", "stone", "stone_dark")),
           lx, ly, z0 + s * 0.16, yaw=rng.uniform(0.0, 360.0), pitch=rng.uniform(-10.0, 10.0),
           roll=rng.uniform(-10.0, 10.0), sx=k, sy=k * rng.uniform(0.8, 1.25), sz=k * rng.uniform(0.5, 0.8))
    bump("boulders")


def tiki(f, rng, lx, ly, z0):
    """A tiki torch: dark pole, brass collar, a black cup and a warm flame."""
    f.cyl("tiki_foot", "black_metal", lx, ly, z0 - 6.0, z0 + 5.0, 10.0)
    f.cyl("tiki_pole", "black_metal", lx, ly, z0 - 5.0, z0 + 148.0, 3.2)
    f.cyl("tiki_collar", "brass", lx, ly, z0 + 138.0, z0 + 150.0, 5.4)
    f.cyl("tiki_cup", "black_metal", lx, ly, z0 + 148.0, z0 + 170.0, 6.6)
    f.cyl("tiki_cup_rim", "brass", lx, ly, z0 + 168.0, z0 + 171.0, 7.0)
    f.ell("tiki_flame", "flame", lx, ly, z0 + 184.0, 4.6, 4.6, 13.0)
    f.ell("tiki_flame_core", "bulb", lx, ly, z0 + 182.0, 2.2, 2.2, 7.0)
    bump("tiki torches")


def lantern_post(f, rng, lx, ly, z0):
    f.cyl("lamp_base", "black_metal", lx, ly, z0 - 2.0, z0 + 30.0, 10.0)
    f.cyl("lamp_base_ring", "brass", lx, ly, z0 + 26.0, z0 + 30.0, 12.0)
    f.cyl("lamp_pole", "black_metal", lx, ly, z0 + 28.0, z0 + 208.0, 4.0)
    f.box("lamp_head", "black_metal", lx, ly, z0 + 204.0, z0 + 212.0, 22.0, 22.0)
    f.box("lamp_glass", "lantern", lx, ly, z0 + 212.0, z0 + 246.0, 17.0, 17.0)
    f.box("lamp_lens", "bulb", lx, ly, z0 + 214.0, z0 + 244.0, 12.0, 12.0)
    f.cone("lamp_cap", "black_metal", lx, ly, z0 + 246.0, z0 + 268.0, 16.0)
    f.ell("lamp_finial", "brass", lx, ly, z0 + 270.0, 2.5, 2.5, 4.0)
    bump("lantern posts")


def bench(f, rng, lx, ly, z0, yaw):
    """A park bench, 1.8 m, on the real ParkX slat and bar meshes (the out_park bench recipe): five seat slats,
    two back slats and chamfered black bar frames; it faces local -x of its turn."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(5):
        bf.mesh("bench_slat", "bench_seat", "bench_slat", -20.0 + k * 10.5, 0.0, 44.0)
    for k in range(2):
        bf.mesh("bench_slat_back", "bench_back", "bench_slat", -26.0, 0.0, 64.0 + k * 11.0)
    for side in (-80.0, 80.0):
        bf.mesh("bench_frame", "bench_bar", "bench_metal", 22.0, side, 22.0, sx=0.04, sy=0.05, sz=0.44)
        bf.mesh("bench_frame", "bench_bar", "bench_metal", -26.0, side, 39.0, sx=0.04, sy=0.05, sz=0.78)
        bf.mesh("bench_frame", "bench_bar", "bench_metal", -2.0, side, 42.0, sx=0.52, sy=0.04, sz=0.04)
    bf.mesh("bench_frame", "bench_bar", "bench_metal", -26.0, 0.0, 76.0, sx=0.035, sy=1.68, sz=0.04)
    bump("benches")


# ------------------------------------------------------------------ trail
STEP = 270.0
MIN_SEG = 6
MAX_TRAIL = 26


def plan_trail(clear, x, y, heading, z_ref, rect):
    """Where a meandering trail can go from x, y: a list of (x, y, z, heading) stones, each checked clear (no
    claims made). It turns away from whatever is in the way, and stops when every turn is blocked."""
    pts = []
    h = heading
    for _ in range(MAX_TRAIL):
        for turn in (0.0, 20.0, -20.0, 42.0, -42.0, 64.0, -64.0, 85.0, -85.0):
            hh = h + turn
            nx = x + math.cos(math.radians(hh)) * STEP
            ny = y + math.sin(math.radians(hh)) * STEP
            if not inside(rect, nx, ny, 420.0):
                continue
            if any(math.hypot(nx - px, ny - py) < 220.0 for px, py, _, _ in pts[:-1]):
                continue
            z = ground_near(clear, nx, ny, z_ref)
            if z is None:
                continue
            if clear.blocked_by(nx - 150.0, nx + 150.0, ny - 120.0, ny + 120.0, z - 12.0, z + 10.0, margin=10.0):
                continue
            pts.append((nx, ny, z, hh))
            x, y, h = nx, ny, hh
            break
        else:
            break
    return pts


def place_trail(f, clear, rng, pts):
    """Place the stones of a planned trail (two irregular flagstones a row), the planting beside it, pebbles,
    benches, tiki torches and lantern posts, claiming each piece. Stops at the first planned stone that is no
    longer clear (the pond or stream claim may have taken it). Returns the number of stones laid."""
    laid = 0
    for i, (x, y, z, h) in enumerate(pts):
        r = rng.uniform(58.0, 76.0)
        ry = rng.uniform(42.0, 58.0)
        why = clear.blocked_by(x - r - 8.0, x + r + 8.0, y - ry - 8.0, y + ry + 8.0, z - 2.0, z + 8.0, margin=6.0)
        if why:
            log(f"trail stops after {laid} stones: stone {i} at ({x:.0f}, {y:.0f}) blocked by {why}")
            break
        yaw = h + rng.uniform(-14.0, 14.0)
        f.b.cyl("trail_bed", "concrete", x, y, z - 1.0, 6.0, r + 7.0, yaw=yaw, ry=ry + 6.0)
        f.b.cyl("trail_slab", rng.choice(("granite", "granite", "pavers", "stone")), x, y, z + 3.0, 6.0,
                r, yaw=yaw, ry=ry)
        if i % 3 == 1:                       # a broken second stone beside the first, so they read irregular
            ox, oy = rel(x, y, yaw + rng.uniform(60.0, 120.0), r + rng.uniform(20.0, 30.0), 0.0)
            f.b.cyl("trail_slab", rng.choice(("granite", "stone")), ox, oy, z + 2.5, 5.0,
                    rng.uniform(22.0, 34.0), yaw=yaw + rng.uniform(-30.0, 30.0), ry=rng.uniform(16.0, 26.0))
        laid += 1
        side = 1.0 if i % 2 else -1.0
        sx2, sy2 = rel(x, y, h + 90.0 * side, rng.uniform(55.0, 70.0), 0.0)
        zs2 = ground_near(clear, sx2, sy2, z, tol=80.0)
        if zs2 is not None:
            f.b.cyl("trail_slab", rng.choice(("granite", "pavers", "stone")), sx2, sy2, zs2 + 2.5, 6.0,
                    rng.uniform(34.0, 46.0), yaw=h + rng.uniform(-25.0, 25.0), ry=rng.uniform(26.0, 38.0))
        clear.claim(x - 150.0, x + 150.0, y - 120.0, y + 120.0, z - 12.0, z + 10.0)
        bump("trail stones", 1 + (1 if zs2 is not None else 0))
        rx, ry2 = rel(x, y, h + 90.0 * -side, rng.uniform(170.0, 260.0), 0.0)
        z2 = ground_near(clear, rx, ry2, z, tol=120.0)
        if z2 is not None and clear.is_clear(rx - 60.0, rx + 60.0, ry2 - 60.0, ry2 + 60.0, z2, z2 + 240.0,
                                            margin=10.0, what=f"plant by stone {i}"):
            clear.claim(rx - 60.0, rx + 60.0, ry2 - 60.0, ry2 + 60.0, z2, z2 + 240.0)
            jungle(f, rng, rx, ry2, z2, big=False)
        if i % 2 == 1:
            ex, ey = rel(x, y, h + 90.0 * side, 120.0, 0.0)
            z6 = ground_near(clear, ex, ey, z, tol=120.0)
            if z6 is not None and clear.is_clear(ex - 35.0, ex + 35.0, ey - 35.0, ey + 35.0, z6, z6 + 80.0,
                                                margin=5.0, what=f"edge plant {i}"):
                clear.claim(ex - 35.0, ex + 35.0, ey - 35.0, ey + 35.0, z6, z6 + 80.0)
                fern(f, rng, ex, ey, z6, rng.uniform(0.6, 0.9))
        if i % 3 == 0:
            px, py = rel(x, y, h - 90.0, rng.uniform(35.0, 55.0), 0.0)
            f.b.ell("pebble", "granite", px, py, z + 2.0, rng.uniform(6.0, 10.0), rng.uniform(5.0, 9.0), 3.0)
        if i % 4 == 2:
            mx, my = rel(x, y, h - 90.0 * side, rng.uniform(70.0, 95.0), 0.0)
            f.b.ell("moss", "lawn", mx, my, z + 1.0, rng.uniform(14.0, 26.0), rng.uniform(12.0, 22.0), 1.2,
                    yaw=rng.uniform(0.0, 360.0))
        if i % 8 == 3:
            gx, gy = rel(x, y, h + 90.0 * side, 150.0, 0.0)
            z7 = ground_near(clear, gx, gy, z, tol=120.0)
            if z7 is not None and clear.is_clear(gx - 55.0, gx + 55.0, gy - 55.0, gy + 55.0, z7, z7 + 90.0,
                                                margin=5.0, what=f"rock {i}"):
                clear.claim(gx - 55.0, gx + 55.0, gy - 55.0, gy + 55.0, z7, z7 + 90.0)
                boulder(f, rng, gx, gy, z7, rng.uniform(40.0, 65.0))
        if i % 5 == 2:
            tx, ty = rel(x, y, h + 90.0, 230.0, 0.0)
            z3 = ground_near(clear, tx, ty, z, tol=120.0)
            if z3 is not None and clear.is_clear(tx - 25.0, tx + 25.0, ty - 25.0, ty + 25.0, z3, z3 + 210.0,
                                                margin=10.0, what=f"tiki {i}"):
                clear.claim(tx - 25.0, tx + 25.0, ty - 25.0, ty + 25.0, z3, z3 + 210.0)
                tiki(f, rng, tx, ty, z3)
        if i % 9 == 5:
            bx, by = rel(x, y, h + 90.0 * side, 300.0, 0.0)
            z4 = ground_near(clear, bx, by, z, tol=120.0)
            if z4 is not None and clear.is_clear(bx - 100.0, bx + 100.0, by - 100.0, by + 100.0, z4, z4 + 95.0,
                                                margin=10.0, what=f"bench {i}"):
                clear.claim(bx - 100.0, bx + 100.0, by - 100.0, by + 100.0, z4, z4 + 95.0)
                bench(f, rng, bx, by, z4, h + 90.0 * side)
        if i % 11 == 6:
            lx, ly = rel(x, y, h - 90.0, 230.0, 0.0)
            z5 = ground_near(clear, lx, ly, z, tol=120.0)
            if z5 is not None and clear.is_clear(lx - 30.0, lx + 30.0, ly - 30.0, ly + 30.0, z5, z5 + 280.0,
                                                margin=10.0, what=f"lantern {i}"):
                clear.claim(lx - 30.0, lx + 30.0, ly - 30.0, ly + 30.0, z5, z5 + 280.0)
                lantern_post(f, rng, lx, ly, z5)
    return laid


# ------------------------------------------------------------------ koi pond + waterfall
POND_RX, POND_RY = 290.0, 195.0


def plan_pond(clear, rng, stone, z_ref, rect):
    """A clear spot beside the trail for the koi pond: returns a dict or None."""
    x, y, z, h = stone
    for off in (470.0, 550.0, 630.0, 400.0):
        for side in (90.0, -90.0):
            cx, cy = rel(x, y, h + side, off, 0.0)
            if not inside(rect, cx, cy, 520.0):
                continue
            zs = []
            for ox, oy in ((-260, -170), (260, -170), (-260, 170), (260, 170), (0, 0)):
                zz = ground_near(clear, cx + ox, cy + oy, z_ref)
                if zz is not None:
                    zs.append(zz)
            if len(zs) < 5 or max(zs) - min(zs) > 50.0:
                continue
            if clear.blocked_by(cx - POND_RX - 80.0, cx + POND_RX + 80.0, cy - POND_RY - 80.0,
                                cy + POND_RY + 80.0, min(zs) - 30.0, max(zs) + 185.0, margin=20.0):
                continue
            return {"cx": cx, "cy": cy, "z": max(zs), "off": off, "side": side, "trail": (x, y, z, h)}
    return None


def build_pond(f, clear, rng, p):
    """The koi pond: a two-course stone rim, dark floor, still water, koi, lilies, reeds, edge boulders, a stone
    lantern and a rock waterfall at its back (the side away from the trail)."""
    pf = Frame(f.b, p["cx"], p["cy"], p["z"], p["trail"][3] + p["side"] + 180.0)
    clear.claim(p["cx"] - POND_RX - 80.0, p["cx"] + POND_RX + 80.0, p["cy"] - POND_RY - 80.0,
                p["cy"] + POND_RY + 80.0, p["z"] - 30.0, p["z"] + 185.0)
    n = 32
    ring = [(math.cos(math.radians(k * 360.0 / n)) * POND_RX,
             math.sin(math.radians(k * 360.0 / n)) * POND_RY) for k in range(n)]
    for k in range(n):
        x0, y0 = ring[k]
        x1, y1 = ring[(k + 1) % n]
        x, y = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        seg = math.hypot(x1 - x0, y1 - y0)
        pf.boxc("pond_rim", "granite", x, y, -19.5, seg + 8.0, 44.0, 81.0, yaw=yaw)   # buried skirt -60..21
    for k in range(n):                       # cap course, half a segment round, so joints don't line up
        x0, y0 = ring[k]
        x1, y1 = ring[(k + 1) % n]
        x, y = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        seg = math.hypot(x1 - x0, y1 - y0)
        pf.boxc("pond_cap", "stone", x, y, 25.75 + (k % 2) * 0.5, seg + 8.0, 54.0, 10.5, yaw=yaw)  # 20.5..31
    pf.ell("pond_floor", "stone_dark", 0.0, 0.0, -5.0, POND_RX - 26.0, POND_RY - 26.0, 18.0)   # -23..13
    pf.ell("pond_water", "water", 0.0, 0.0, 16.0, POND_RX - 32.0, POND_RY - 32.0, 2.0)   # top 18
    for k in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.6)
        kx, ky = rel(0.0, 0.0, a, (POND_RX - 80.0) * rr, 0.0)
        ky *= (POND_RY - 60.0) / (POND_RX - 80.0)
        mk = rng.choice(("flower_red", "flower_white", "flower_gold"))
        pf.ell("koi_body", mk, kx, ky, 15.5, rng.uniform(11.0, 15.0), rng.uniform(4.0, 5.5), 2.0, yaw=a)
        tx, ty = rel(kx, ky, a + 180.0, 11.0, 0.0)
        pf.ell("koi_tail", mk, tx, ty, 15.5, 6.0, 3.0, 1.5, yaw=a)
        fx, fy = rel(kx, ky, a + 90.0, 3.0, 0.0)
        pf.ell("koi_fin", mk, fx, fy, 16.0, 3.0, 1.5, 0.8, yaw=a)
    for k in range(6):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.2, 0.75)
        lx, ly = rel(0.0, 0.0, a, (POND_RX - 70.0) * rr, 0.0)
        ly *= (POND_RY - 50.0) / (POND_RX - 70.0)
        pf.cyl("lily_pad", "lawn", lx, ly, 18.0, 18.6, rng.uniform(9.0, 20.0))
        if k % 2 == 0:
            pf.ell("lotus", rng.choice(("flower_white", "flower_red")), lx + 4.0, ly + 2.0, 22.0,
                   5.0, 5.0, 4.0)
    for k in range(18):
        a = rng.uniform(0.0, 360.0)
        ar = math.radians(a)
        px, py = math.cos(ar) * (POND_RX - 16.0), math.sin(ar) * (POND_RY - 16.0)
        pf.cyl("reed", "leaf", px, py, 10.0, 10.0 + rng.uniform(40.0, 75.0), 1.4)
    for k in range(9):
        a = k * 40.0 + rng.uniform(-12.0, 12.0)
        ar = math.radians(a)
        boulder(pf, rng, math.cos(ar) * (POND_RX + 26.0), math.sin(ar) * (POND_RY + 22.0), 0.0,
                rng.uniform(26.0, 52.0))
    # a stone lantern at the pond's front corner
    lxf, lyf = POND_RX * 0.55, -POND_RY - 55.0
    pf.cyl("stone_lantern_base", "granite", lxf, lyf, 0.0, 18.0, 26.0)
    pf.cyl("stone_lantern_stem", "granite", lxf, lyf, 16.0, 78.0, 10.0)
    pf.box("stone_lantern_light", "lantern", lxf, lyf, 76.0, 106.0, 30.0, 30.0)
    pf.box("stone_lantern_lens", "bulb", lxf, lyf, 79.0, 103.0, 22.0, 22.0)
    pf.cone("stone_lantern_cap", "granite", lxf, lyf, 106.0, 136.0, 30.0)
    pf.ell("stone_lantern_finial", "granite", lxf, lyf, 140.0, 5.0, 5.0, 6.0)
    # the waterfall at the back (local -x): a two-tier rock mound with a lip, a falling sheet, a bright streak,
    # moss and foam where it meets the pond
    for k in range(9):
        bx = -POND_RX - 10.0 + rng.uniform(-35.0, 30.0)
        by = rng.uniform(-95.0, 95.0)
        boulder(pf, rng, bx, by, 20.0 + (k % 3) * 42.0, rng.uniform(45.0, 78.0))
    pf.box("fall_back", "stone_dark", -POND_RX - 30.0, 0.0, 10.0, 130.0, 70.0, 130.0)
    pf.box("fall_sheet", "water", -POND_RX + 20.0, 0.0, 18.0, 112.0, 50.0, 4.0)
    pf.box("fall_streak", "jet", -POND_RX + 23.0, 0.0, 26.0, 104.0, 16.0, 2.0)
    pf.box("fall_sheet2", "water", -POND_RX + 4.0, 0.0, 62.0, 92.0, 44.0, 4.0)
    for k in range(3):                       # lip stones where the water leaves the mound
        pf.mesh("fall_lip", "stone%d" % rng.randrange(N_STONES), "granite",
                -POND_RX + 8.0 + rng.uniform(-6.0, 6.0), -34.0 + k * 34.0, 110.0 + rng.uniform(-5.0, 5.0),
                yaw=rng.uniform(0.0, 360.0), sx=0.55, sy=0.7, sz=0.35)
    for k in range(6):                       # wet moss on the rocks
        pf.ell("fall_moss", "lawn", -POND_RX - rng.uniform(0.0, 40.0), rng.uniform(-70.0, 70.0),
               28.0 + rng.uniform(0.0, 46.0), rng.uniform(10.0, 22.0), rng.uniform(8.0, 18.0), 2.5)
    for k in range(7):
        pf.ell("foam", "white", -POND_RX + rng.uniform(14.0, 40.0), rng.uniform(-30.0, 30.0),
               21.0 + rng.uniform(0.0, 4.0), rng.uniform(6.0, 14.0), rng.uniform(6.0, 12.0), 3.0)
    for k in range(5):
        pf.ell("spray", "jet", -POND_RX + rng.uniform(20.0, 45.0), rng.uniform(-24.0, 24.0),
               40.0 + rng.uniform(0.0, 30.0), rng.uniform(3.0, 6.0), rng.uniform(3.0, 6.0), rng.uniform(6.0, 14.0))
    for _ in range(4):
        fern(pf, rng, rng.uniform(-POND_RX - 80.0, -POND_RX + 40.0), rng.choice((-1.0, 1.0)) * rng.uniform(70.0, 150.0),
             0.0, rng.uniform(0.9, 1.3))
    pf.light("pond_glow", 0.0, 0.0, 60.0, 220.0, 900.0, (200, 230, 255))
    log("pond: koi lowered under the water line; rim skirt and floor buried down the slope; cap joints overlapped")
    bump("koi ponds")


def build_pond_stream_bridge(f, clear, rng, p):
    """The pond, then a stone-banked stream from it under the trail, crossed by an arched stone bridge with black
    rails and a tiki torch. The stream and bridge are checked before anything is claimed or built."""
    x, y, z, h = p["trail"]
    dx, dy = x - p["cx"], y - p["cy"]
    ln = math.hypot(dx, dy) or 1.0
    dx, dy = dx / ln, dy / ln
    er = 1.0 / math.sqrt((dx / POND_RX) ** 2 + (dy / POND_RY) ** 2)   # the rim's radius along this direction
    sx, sy = p["cx"] + dx * (er + 34.0), p["cy"] + dy * (er + 34.0)
    ex, ey = x + dx * 330.0, y + dy * 330.0
    x0, x1 = min(sx, ex) - 140.0, max(sx, ex) + 140.0
    y0, y1 = min(sy, ey) - 140.0, max(sy, ey) + 140.0
    why = clear.blocked_by(x0, x1, y0, y1, z - 25.0, z + 15.0, margin=10.0)
    if why:
        log(f"skip stream at ({x:.0f}, {y:.0f}): blocked by {why}")
        build_pond(f, clear, rng, p)
        return False
    bwhy = clear.blocked_by(x - 140.0, x + 140.0, y - 100.0, y + 100.0, z + 11.0, z + 105.0, margin=10.0)
    build_pond(f, clear, rng, p)
    clear.claim(x0, x1, y0, y1, z - 25.0, z + 15.0)
    mx, my = (sx + ex) / 2.0, (sy + ey) / 2.0
    stream_len = math.hypot(ex - sx, ey - sy)
    sf = Frame(f.b, mx, my, z, math.degrees(math.atan2(dy, dx)))
    sf.box("stream_bed", "stone_dark", 0.0, 0.0, -18.0, 0.0, stream_len, 130.0)
    sf.box("stream_water", "water", 0.0, 0.0, 0.0, 3.0, stream_len, 108.0)
    n = max(3, int(stream_len / 70.0))
    for i in range(n):
        u = -stream_len / 2.0 + 35.0 + (stream_len - 70.0) * i / max(1, n - 1)
        for sy2 in (-1.0, 1.0):
            boulder(sf, rng, u, sy2 * 78.0, 0.0, rng.uniform(16.0, 30.0))
            if rng.random() < 0.55:           # reeds at the water's edge
                sf.cyl("stream_reed", "leaf", u + rng.uniform(-20.0, 20.0), sy2 * rng.uniform(58.0, 66.0),
                       0.0, rng.uniform(28.0, 56.0), 1.2)
    if bwhy:
        log(f"skip bridge at ({x:.0f}, {y:.0f}): blocked by {bwhy}; a ford stone closes the trail")
        f.b.cyl("ford_stone", "granite", x, y, z + 3.0, 6.0, 72.0, yaw=h, ry=52.0)
        return True
    clear.claim(x - 140.0, x + 140.0, y - 100.0, y + 100.0, z + 11.0, z + 105.0)
    bf = Frame(f.b, x, y, z, h)
    W = 150.0
    for sy2 in (-1.0, 1.0):
        bf.box("brg_abut", "stone", -125.0, sy2 * 30.0, -10.0, 10.0, 50.0, 88.0)
        bf.box("brg_abut", "stone", 125.0, sy2 * 30.0, -10.0, 10.0, 50.0, 88.0)
        bf.box("brg_beam", "black_metal", 0.0, sy2 * (W / 2.0 - 5.0), 6.0, 13.0, 264.0, 8.0)
    for k in range(9):
        t = k / 8.0
        px = -112.0 + t * 224.0
        pz = 16.0 + 24.0 * math.sin(math.pi * t)
        bf.box("brg_plank", "pavers", px, 0.0, pz - 7.0, pz, 27.5, W - 6.0)
    for sy2 in (-1.0, 1.0):
        for k in range(5):
            t = k / 4.0
            px = -112.0 + t * 224.0
            pz = 16.0 + 24.0 * math.sin(math.pi * t)
            bf.box("brg_post", "black_metal", px, sy2 * (W / 2.0 - 4.0), pz, pz + 76.0, 4.0, 4.0)
            bf.ell("brg_post_cap", "brass", px, sy2 * (W / 2.0 - 4.0), pz + 77.5, 2.6, 2.6, 2.0)
        for k in range(4):
            ta, tb = k / 4.0, (k + 1) / 4.0
            ax, az = -112.0 + ta * 224.0, 16.0 + 24.0 * math.sin(math.pi * ta) + 78.0
            bx, bz = -112.0 + tb * 224.0, 16.0 + 24.0 * math.sin(math.pi * tb) + 78.0
            l2 = math.hypot(bx - ax, bz - az) or 1.0
            bf.rod("brg_rail", "steel", (ax + bx) / 2.0, sy2 * (W / 2.0 - 4.0), (az + bz) / 2.0, l2, 2.0,
                   pitch=-math.degrees(math.acos(max(-1.0, min(1.0, (bz - az) / l2)))))
    tiki(f, rng, *bf.world(110.0, W / 2.0 + 8.0), z)
    tiki(f, rng, *bf.world(-110.0, -W / 2.0 - 8.0), z)
    bump("bridges")
    return True


# ------------------------------------------------------------------ the hidden garden bar
BAR_HX, BAR_HY = 500.0, 340.0


def plan_bar(clear, rng, stone, z_ref, rect):
    x, y, z, h = stone
    for k in range(8):
        off = 560.0 + k * 130.0
        side = 90.0 if k % 2 == 0 else -90.0
        cx, cy = rel(x, y, h + side, off, 0.0)
        if not inside(rect, cx, cy, 540.0):
            continue
        zs = []
        for ox, oy in ((-360, -250), (360, -250), (-360, 250), (360, 250), (0, 0)):
            zz = ground_near(clear, cx + ox, cy + oy, z_ref)
            if zz is not None:
                zs.append(zz)
        if len(zs) < 5 or max(zs) - min(zs) > 80.0:
            continue
        if clear.blocked_by(cx - BAR_HX, cx + BAR_HX, cy - BAR_HY, cy + BAR_HY, min(zs) - 30.0, max(zs) + 390.0,
                            margin=20.0):
            continue
        return {"cx": cx, "cy": cy, "z": max(zs), "yaw": math.degrees(math.atan2(y - cy, x - cx))}
    return None


def build_bar(f, clear, rng, s, name):
    """The hidden garden bar: paved deck, vine-covered pergola, counter with taps, foliage back wall with lit
    bottle shelves, stools, a lounge with a fire bowl, planters, lanterns and a lit invented name."""
    clear.claim(s["cx"] - BAR_HX, s["cx"] + BAR_HX, s["cy"] - BAR_HY, s["cy"] + BAR_HY, s["z"] - 30.0,
                s["z"] + 390.0)
    bf = Frame(f.b, s["cx"], s["cy"], s["z"], s["yaw"])     # +x is the front, toward the trail
    W, D = 780.0, 560.0
    bf.box("bar_deck", "pavers", 0.0, 0.0, -20.0, 6.0, W, D)
    for sy in (-1.0, 1.0):
        bf.box("bar_deck_edge", "granite", 0.0, sy * (D / 2.0 + 5.0), 5.8, 8.0, W - 2.0, 12.0)
        bf.box("bar_deck_edge", "granite", sy * (W / 2.0 + 5.0), -200.0, 5.8, 8.0, 12.0, 160.0)
        bf.box("bar_deck_edge", "granite", sy * (W / 2.0 + 5.0), 200.0, 5.8, 8.0, 12.0, 160.0)
    bf.box("bar_step", "stone", W / 2.0 + 20.0, 0.0, -20.0, 2.0, 70.0, 240.0)
    bf.box("bar_entry_pad", "granite", W / 2.0 + 60.0, 0.0, -20.0, 1.0, 70.0, 200.0)
    # counter
    bf.box("bar_body", "stone", -120.0, 0.0, 6.0, 104.0, 58.0, 380.0)
    bf.box("bar_top", "counter", -120.0, 0.0, 103.5, 112.0, 74.0, 400.0)
    bf.box("bar_plinth", "black_metal", -93.5, 0.0, 6.0, 18.0, 6.0, 380.0)
    for k in range(5):
        bf.box("bar_rail_post", "black_metal", -78.0, -192.0 + k * 96.0, 6.0, 11.0, 4.0, 4.0)
    bf.rod("bar_rail", "brass", -78.0, 0.0, 11.0, 384.0, 1.6, roll=90.0)
    for k in range(3):
        ty = -120.0 + k * 120.0
        bf.cyl("bar_tap", "brass", -120.0, ty, 112.0, 150.0, 3.0)
        bf.box("bar_tap_head", "brass", -120.0, ty, 148.0, 156.0, 8.0, 8.0)
        bf.cyl("bar_tap_lever", "black_metal", -120.0, ty, 154.0, 160.0, 1.5)
    for k in range(4):                       # glassware and a candle on the counter
        gy = -150.0 + k * 100.0
        bf.cyl("bar_glass_stem", "glass", -140.0, gy, 112.0, 120.0, 1.2)
        bf.cyl("bar_glass", "glass", -140.0, gy, 120.0, 134.0, 3.6)
    bf.cyl("bar_candle", "lantern", -150.0, 0.0, 112.0, 122.0, 4.0)
    bf.ell("bar_candle_flame", "flame", -150.0, 0.0, 126.0, 1.8, 1.8, 4.0)
    # back bar
    bf.box("back_base", "stone", -268.0, 0.0, 6.0, 92.0, 42.0, 360.0)
    bf.box("back_top", "counter", -268.0, 0.0, 91.5, 98.0, 50.0, 370.0)
    bf.box("back_wall", "foliage_wall", -286.0, 0.0, 98.0, 262.0, 10.0, 380.0)
    for k in range(3):
        bf.box("back_shelf", "glass", -272.0, 0.0, 126.0 + k * 44.0, 130.0 + k * 44.0, 34.0, 330.0)
        bf.box("back_glow", "shelf_glow", -276.5, 0.0, 130.6 + k * 44.0, 132.2 + k * 44.0, 8.0, 322.0)
        for j in range(7):
            by = -132.0 + j * 44.0 + rng.uniform(-6.0, 6.0)
            bh = rng.uniform(16.0, 26.0)
            bf.cyl("bottle", rng.choice(("bottle", "glass", "glow_warm", "flower_gold")), -266.0, by,
                   130.0 + k * 44.0, 130.0 + k * 44.0 + bh, rng.uniform(3.0, 4.2))
            bf.cyl("bottle_neck", "glass", -266.0, by, 130.0 + k * 44.0 + bh, 130.0 + k * 44.0 + bh + 6.0, 1.6)
            bf.cyl("bottle_cap", "brass", -266.0, by, 130.0 + k * 44.0 + bh + 6.0,
                   130.0 + k * 44.0 + bh + 7.5, 1.8)
    # stools
    for k in range(4):
        sy = -135.0 + k * 90.0
        bf.cyl("stool_seat", "white", -50.0, sy, 72.0, 80.0, 17.0)
        bf.cyl("stool_cushion", "white", -50.0, sy, 80.0, 84.0, 16.0)
        bf.cyl("stool_collar", "brass", -50.0, sy, 70.0, 72.0, 4.0)
        bf.cyl("stool_pole", "black_metal", -50.0, sy, 6.0, 74.0, 3.0)
        bf.cyl("stool_base", "black_metal", -50.0, sy, 6.0, 9.0, 18.0)
    # pergola over the bar
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            bf.box("perg_post", "black_metal", sx * (W / 2.0 - 30.0), sy * (D / 2.0 - 30.0), 6.0, 292.0, 12.0, 12.0)
    for sy in (-1.0, 1.0):
        bf.box("perg_beam", "black_metal", 0.0, sy * (D / 2.0 - 30.0), 278.0, 292.0, W - 40.0, 10.0)
    n = 8
    for i in range(n):
        px = -W / 2.0 + 50.0 + (W - 100.0) * i / (n - 1)
        bf.box("perg_rafter", "black_metal", px, 0.0, 292.0, 300.0, 6.0, D - 40.0)
    for _ in range(22):
        bf.mesh("perg_vine", rng.choice(("leafA", "leafB")), rng.choice(("leaf", "leaf2", "fern")),
                rng.uniform(-W / 2.0, W / 2.0), rng.uniform(-D / 2.0, D / 2.0), rng.uniform(296.0, 312.0),
                yaw=rng.uniform(0.0, 360.0), sx=rng.uniform(0.35, 0.7), sy=rng.uniform(0.35, 0.7),
                sz=rng.uniform(0.2, 0.35))
    for _ in range(10):                     # tendrils hanging from the rafters
        bf.mesh("perg_vine_hang", rng.choice(("leafA", "leafB")), rng.choice(("leaf", "leaf2", "fern")),
                rng.uniform(-W / 2.0, W / 2.0), rng.uniform(-D / 2.0, D / 2.0), rng.uniform(250.0, 290.0),
                yaw=rng.uniform(0.0, 360.0), sx=rng.uniform(0.2, 0.4), sy=rng.uniform(0.2, 0.4),
                sz=rng.uniform(0.3, 0.5))
    # festoon lights across the lounge, hung post to post
    for k in range(2):
        ax, ay, az = -360.0, -250.0 + k * 500.0, 285.0
        bx, by, bz = 360.0, 250.0 - k * 500.0, 285.0
        bulbs = 7
        for i in range(bulbs):
            t0, t1 = i / float(bulbs), (i + 1) / float(bulbs)
            p0 = (ax + (bx - ax) * t0, ay + (by - ay) * t0, az + (bz - az) * t0 - 40.0 * 4.0 * t0 * (1.0 - t0))
            p1 = (ax + (bx - ax) * t1, ay + (by - ay) * t1, az + (bz - az) * t1 - 40.0 * 4.0 * t1 * (1.0 - t1))
            l2 = math.dist(p0, p1) or 1.0
            bf.rod("festoon_wire", "black_metal", (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0,
                   (p0[2] + p1[2]) / 2.0, l2, 0.6, yaw=math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0])),
                   pitch=-math.degrees(math.acos(max(-1.0, min(1.0, (p1[2] - p0[2]) / l2)))))
            bf.ell("festoon_bulb", "bulb", p1[0], p1[1], p1[2] - 4.0, 3.0, 3.0, 4.5)
    # hanging lanterns
    for k in range(3):
        lx = -20.0 + k * 90.0
        bf.cyl("lantern_cord", "black_metal", lx, 120.0, 240.0, 292.0, 0.8)
        bf.cyl("lantern_cap", "black_metal", lx, 120.0, 232.0, 240.0, 9.0)
        bf.ell("lantern_body", "lantern", lx, 120.0, 224.0, 9.0, 9.0, 11.0)
        bf.ell("lantern_bulb", "bulb", lx, 120.0, 222.0, 4.0, 4.0, 6.0)
        bf.cyl("lantern_base", "black_metal", lx, 120.0, 208.0, 213.0, 6.0)
    # lounge: two sofas facing a table, a fire bowl
    for sy in (-1.0, 1.0):
        by = sy * 170.0
        bf.box("sofa_base", "white", 190.0, by, 6.0, 40.0, 170.0, 66.0)
        bf.box("sofa_cushion", "counter", 190.0, by, 40.0, 48.0, 154.0, 58.0)
        bf.box("sofa_back", "white", 190.0, by + sy * 32.0, 40.0, 78.0, 170.0, 10.0)
        bf.box("sofa_back_cushion", "counter", 190.0, by + sy * 25.0, 48.0, 74.0, 154.0, 8.0)
        bf.box("sofa_arm", "white", 190.0 - 80.0, by, 40.0, 58.0, 10.0, 66.0)
        bf.box("sofa_arm", "white", 190.0 + 80.0, by, 40.0, 58.0, 10.0, 66.0)
    bf.cyl("lounge_table", "counter", 190.0, 0.0, 44.0, 50.0, 40.0)
    bf.cyl("lounge_table_stem", "black_metal", 190.0, 0.0, 6.0, 44.0, 3.0)
    bf.cyl("lounge_candle", "lantern", 190.0, 0.0, 50.0, 62.0, 4.0)
    bf.ell("lounge_candle_flame", "flame", 190.0, 0.0, 66.0, 1.8, 1.8, 4.0)
    bf.cyl("fire_bowl", "black_metal", 285.0, 0.0, 6.0, 34.0, 34.0)
    for k in range(6):                       # lava rocks in the bowl
        a = k * 60.0 + rng.uniform(-18.0, 18.0)
        lx2, ly2 = rel(0.0, 0.0, a, rng.uniform(0.0, 22.0), 0.0)
        boulder(bf, rng, 285.0 + lx2, ly2, 32.0, rng.uniform(8.0, 14.0))
    bf.cyl("fire_glow", "flame", 285.0, 0.0, 34.0, 38.0, 28.0)
    bf.ell("fire_flame", "flame", 285.0, 0.0, 52.0, 12.0, 12.0, 16.0)
    # planters at the deck corners
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            px, py = sx * (W / 2.0 - 60.0), sy * (D / 2.0 - 60.0)
            bf.box("bar_planter", "planter", px, py, 6.0, 48.0, 90.0, 90.0)
            bf.box("bar_planter_soil", "soil", px, py, 44.0, 47.0, 74.0, 74.0)
            fern(bf, rng, px, py, 47.0, 1.0)
    # a hedge screen behind the bar
    for k in range(7):
        hx = -W / 2.0 + 30.0
        hy = -D / 2.0 + 40.0 + k * 80.0
        bf.box("bar_hedge", "hedge", hx, hy, 6.0, 130.0, 60.0, 80.0)
        bf.ell("bar_hedge_top", "hedge", hx, hy, 138.0, 32.0, 40.0, 16.0)
    # the lit name over the back bar, above the top shelf's bottles and hung from the pergola beam
    bf.box("bar_sign_panel", "black_metal", -276.0, 0.0, 254.0, 292.0, 10.0, 300.0)
    bf.box("bar_sign_glow", "glow_warm", -269.5, 0.0, 258.0, 288.0, 2.0, 284.0)
    bf.text("bar_name", name, -267.0, 0.0, 273.0, 26.0, (255, 244, 224))
    log("bar: sign moved 10 cm forward and up onto the pergola (it was buried in the foliage wall); "
        "bottles set on the shelves; deck furniture set on the deck")
    bf.light("bar_light_a", -30.0, 90.0, 220.0, 420.0, 900.0, (255, 200, 140))
    bf.light("bar_light_b", 120.0, -110.0, 190.0, 260.0, 700.0, (255, 190, 130))
    bump("garden bars")


# ------------------------------------------------------------------ one garden
def build_garden(b, clear, rng, sx, sy, heading, z_ref, rect):
    """Plan and build one garden circuit from a start. Returns the number of trail stones laid (0 when there
    was no room for a real trail)."""
    f = Frame(b, 0.0, 0.0, 0.0)      # the world frame: every helper below places in world coordinates
    pts = plan_trail(clear, sx, sy, heading, z_ref, rect)
    if len(pts) < MIN_SEG:
        return 0
    laid = 0
    cut = False
    mid = min(len(pts) - 1, 10)
    p = plan_pond(clear, rng, pts[mid], z_ref, rect)
    if p is None:
        n = place_trail(f, clear, rng, pts)
        laid += n
        cut = n < len(pts)
    else:
        n = place_trail(f, clear, rng, pts[:mid])
        laid += n
        cut = n < mid
        build_pond_stream_bridge(f, clear, rng, p)
        n = place_trail(f, clear, rng, pts[mid + 1:])
        laid += n
        cut = cut or n < len(pts) - mid - 1
    end = pts[-1]
    more = [] if cut else plan_trail(clear, end[0], end[1], end[3], z_ref, rect)
    if len(more) >= 3:
        laid += place_trail(f, clear, rng, more)
        end = more[-1]
    s = None if cut else plan_bar(clear, rng, end, z_ref, rect)
    if s is not None:
        name = NAMES[NAME_I[0] % len(NAMES)]
        NAME_I[0] += 1
        build_bar(f, clear, rng, s, name)
    return laid


# ------------------------------------------------------------------ sites
BAYFRONT = (-3000.0, 5440.0, -12400.0, -3900.0)


def park_sites():
    """The big parks to build in: the bayfront park, then each landmark park of job 92 (clusters of oprk_
    actors). Returns (name, rect, max trails)."""
    sites = [("Bayfront park", BAYFRONT, 2)]
    pts = []
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith("oprk_"):
            l = a.get_location()
            pts.append((l.x, l.y))
    clusters = []
    for x, y in pts:
        for c in clusters:
            if math.hypot(x - c[0], y - c[1]) < 4000.0:
                c[2].append((x, y))
                break
        else:
            clusters.append([x, y, [(x, y)]])
    for i, c in enumerate(clusters):
        if len(c[2]) < 20:
            continue
        xs = [q[0] for q in c[2]]
        ys = [q[1] for q in c[2]]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        sites.append((f"Landmark park {i + 1}", (mx - 2600.0, mx + 2600.0, my - 2600.0, my + 2600.0), 1))
    return sites


def start_spots(clear, rect, z_ref, rng):
    xs = []
    x = rect[0] + 800.0
    while x <= rect[1] - 800.0:
        xs.append(x)
        x += 900.0
    ys = []
    y = rect[2] + 800.0
    while y <= rect[3] - 800.0:
        ys.append(y)
        y += 900.0
    spots = [(x, y) for x in xs for y in ys]
    rng.shuffle(spots)
    out = []
    for x, y in spots:
        z = ground_near(clear, x, y, z_ref)
        if z is not None:
            out.append((x, y, z))
    return out


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    load_meshes()
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    rng = random.Random(370)
    for name, rect, max_trails in park_sites():
        z_ref = site_ground(clear, rect)
        if z_ref is None:
            SKIPPED.append(f"{name} (no flat ground)")
            log(f"skip {name}: no flat ground in the park")
            continue
        SITES.append(name)
        starts = start_spots(clear, rect, z_ref, rng)
        made = 0
        tries = 0
        for sx, sy, z in starts:
            if made >= max_trails or tries >= 6:
                break
            tries += 1
            n = build_garden(batch, clear, rng, sx, sy, rng.uniform(0.0, 360.0), z_ref, rect)
            if n:
                made += 1
                log(f"{name}: a jungle trail from ({sx:.0f}, {sy:.0f}) on ground z {z_ref:.1f}: {n} stones")
            else:
                log(f"{name}: no trail could be laid from ({sx:.0f}, {sy:.0f})")
        if made == 0:
            SKIPPED.append(f"{name} (no trail fitted)")
            log(f"skip {name}: no trail fitted in {tries} tries")
    batch.flush()
    log("sites: " + (", ".join(SITES) if SITES else "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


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
