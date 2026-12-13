"""par_surf_lagoon (SWARM.md job 552, label prefix psfx_, folder City/Paradise/SurfLagoon).

Ryan's request, word for word (SWARM.md row 552): "A surf lagoon park in ring 3 by the water:
a big wave pool with a sand beach, surf shacks, a lifeguard tower, a beach bar, daybeds".

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons
of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai +
Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to
hang out and enjoy the ambiance of that place while talking to others. This is a virtual
world!"

Governing rules (SWARM.md "Utopia nights out (550-569, Dec 13): add-only"): additions only,
own prefix and folder, city_clear.Clearance before every piece, stand on clear.ground(x, y),
skip and log where that finds nothing usable. Invented names, no people, no real brands, no
browns on furniture, never Ryan's tower, never inside another job's footprint, keep clear of
every earlier paradise and hangout job's pieces (Clearance scans every label prefix at run
time, so their pieces block). Every RULES.md pass holds (bug pass, cleanup pass, photoreal
bar, cross-check by another AI family). No final pass.

What it builds (label prefix psfx_, folder City/Paradise/SurfLagoon; engine shapes and
existing materials only, no new assets): up to two surf lagoon parks, each on its own stone
plinth with a paved deck, each with a lit invented-name sign:
  - a big wave pool: an open-water basin (tiled floor, stone walls, open water sheet, coping
    ring, never a slab over the water), a wave-machine housing on the deep wall with grille
    vents, an underwater ledge along the walls, entry steps through a gap in the east wall;
  - a sand beach sloping into the pool (stepped sand berm, darker wet band and foam strips at
    the waterline, coping where the sand meets the deck);
  - two surf shacks: white render huts with open board counters, racked surfboards in bright
    colours, awnings and lit signs;
  - a lifeguard tower: slanted legs, braced frame, glazed cabin with a warm interior, rail,
    roof, flag and ladder, a LIFEGUARD sign;
  - a beach bar: fluted counter with a stone top and LED strip, stools, a back bar with lit
    bottle shelves, a post canopy, hanging lanterns and a lit invented-name sign;
  - daybeds with post canopies, loungers with umbrellas on the deck, bistro sets, palms
    (the real SM_ext_palm mesh when it loads, a built trunk with leaf-card crown as fallback),
    shrub planters, tiki torches, festoon lights over the bar court, path lamps and bollards.

Where (checked at run time, nothing guessed): the fourteen resort blocks of
district_plan.theme_blocks("resort") (outskirts_plan DISTRICTS_RING3 "resort": columns E-K,
rows S9-S10) and the dry rim bands beyond the district's edge roads (the south band south of
the S10 edge road and the west band west of the K edge road, same rects beach_resort.py
uses). Every candidate spot is traced (dry trusted surface only, never water, a pool, a roof,
a road, furniture or another job's footprint), level-checked, passed through
Clearance.is_clear and claimed after. A park that fits nowhere is logged and skipped; the run
ends cleanly with what fit.

Safety: the only actors ever destroyed are psfx_* from a previous run of this script
(destroyed after every material and mesh has loaded, so a missing asset leaves the old build
intact). Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by
this job.

Run in the live editor (PC session only, after job 198 r3_resort):
    py "Scripts/par_surf_lagoon.py"
Log: par_surf_lagoon.txt next to this script. Safe to re-run (destroys only psfx_* first).
Model: Muse Spark 1.3 Contributor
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "psfx_"
FOLDER = "City/Paradise/SurfLagoon"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
PB = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"

# Existing materials only, first choice first. A key with nothing loadable stops the run
# before anything is destroyed (RULES checklist item 8). Every path was verified under
# unreal/Content/ on this branch.
MATS = {
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "pavers_light": [PB + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "render": [RB + "M_RBT_Render", SF + "MI_SF_StoneLight"],
    "glass": [SF + "MI_SF_Glass"],
    "glass_teal": ["/Game/Bay/MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "warm_glass": ["/Game/City/Shops/M_SHOP_WarmGlass", SG + "M_SGN_GlowWarm"],
    "warm_glow": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningGreen"],
    "awning_red": [LX + "M_Lifex_AwningRed", LX + "M_Lifex_AwningTeal"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "cushion": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "bark": [LX + "MI_Lifex_BarkDark", PB + "MI_ParkX_BarkDark"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "leaf": [PB + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "box_leaf": [PB + "MI_ParkX_Leaf_shrub_a", LX + "M_Lifex_LeafA"],
    "flower_red": [LX + "M_Lifex_FlowerRed", LX + "M_Lifex_FruitRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold", LX + "M_Lifex_FruitYellow"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "candle": [LX + "M_Lifex_Candle", LX + "M_Lifex_BulbWarm"],
    "flame": ["/Game/Materials/CEO/M_CEO_Flame", SG + "M_SGN_GlowWarm"],
    "water": [PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "pool_floor": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "sand": ["/Game/Bay/M_Bay_Sand", SF + "MI_SF_Sand"],
    "sand_wet": [RB + "M_RB_PathGranite", SF + "MI_SF_Paving"],
    "foam": [PL + "M_PLZ_White", LX + "M_Lifex_UmbCream"],
    "board_teal": [LX + "M_Lifex_AwningTeal", "/Game/Bay/MI_Bay_GlassTeal"],
    "board_coral": [LX + "M_Lifex_FlowerRed", LX + "M_Lifex_AwningRed"],
    "board_sun": [LX + "M_Lifex_FruitYellow", LX + "M_Lifex_AwningGold"],
    "board_navy": [LX + "M_Lifex_UmbNavy", "/Game/Bay/MI_Bay_GlassTeal"],
    "jet": [PL + "M_PLZ_Jet", PL + "M_PLZ_Water"],
}

# Real kit meshes (each loaded before anything is destroyed; a missing mesh is logged once
# here and its builder falls back to a built piece). Paths verified under unreal/Content/.
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",        # pivot at the base, ~9.5 m at scale 1
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",      # ~1 m strap-leaf shrub, pivot at the soil
    "leaf": "/Game/City/StreetLife/SM_Lifex_LeafA",    # crossed leaf card for fallback crowns
}
REAL = {}          # mesh key -> loaded StaticMesh (only the ones that exist)
PALM_H = [950.0]   # SM_ext_palm height at scale 1 (read from its bounds when it loads)

# Invented names only (never a real business). Parks take them in order.
NAMES = ["WHITEWATER COVE", "BREAKER BAY"]
BAR_NAMES = ["THE SWELL BAR", "OFFSHORE BAR"]

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

RIM = 150.0              # plinth runs this far past the footprint on every side (cm)
Z_STEP = 20.0            # deck top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0     # plinth starts this far under the lowest ground (cm)
INNER_HALF = 3000.0      # buildable square half-size: 90 m block less OP.EDGE_KEEP a side
GRID = 250.0             # ground-scan grid pitch (cm)
MAX_RANGE_BLOCK = 150.0  # max ground height range under a plinth inside the blocks (cm)
MAX_RANGE_RIM = 200.0    # max ground height range under a plinth on the rim bands (cm)
MARGIN = 100.0           # clearance margin round a plinth (cm)

PARK_W, PARK_D, PARK_H = 5000.0, 4200.0, 1000.0   # surf park footprint and claimed height

# The dry rim bands beyond the district's edge roads (same rects beach_resort.py uses).
SOUTH_BAND = (-136000.0, -56000.0, -128000.0, -122000.0)  # south of S10, faces south (-y)
WEST_BAND = (-146000.0, -140000.0, -118000.0, -98000.0)    # west of K, faces west (-x)

# Ring-3 road rects a park never touches (streets live here; parks keep 500 cm clear).
ROAD_RECTS = [
    (-139330.0, -7330.0, -121500.0, -118500.0),    # south edge road
    (-139330.0, -136330.0, -121500.0, 109500.0),   # outer (west) edge road
    (-127330.0, -124330.0, -121500.0, 109500.0),   # J-K avenue
    (-139330.0, -115330.0, -109500.0, -106500.0),  # cross street between S9 and S10
]


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run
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
    log(f"materials: {len(M)} existing assets loaded, none created")


def load_real_meshes():
    """The real kit meshes that exist (loaded before anything is destroyed, like the
    materials). A missing mesh is logged once here and its builder uses the fallback."""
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a psfx_ actor to clean up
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


NO_SHADOW = ("glow", "lit", "water", "jet", "bulb", "lantern", "wire", "sign", "uplight",
             "flame", "foam", "candle", "warm")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A park builds into its own Batch, merged only if
    its spot checks out, so a failed park leaves nothing behind."""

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
    """A label that is unique in the run (a re-run destroys all psfx_ actors first, so per-run is enough)."""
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
        # positive pitch raises local +x (fix2_arts_life precedent): the old negated pitch
        # tilted every bar against its own slope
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
# Pool basin (local coords): x -2300..-100 (2200 wide), y -1600..+180 (1780 deep).
POOL = {"x0": -2300.0, "x1": -100.0, "y0": -1600.0, "y1": 180.0}
WATER_TOP = -25.0     # open water surface
POOL_FLOOR = -150.0   # basin floor top
WALL_T = 40.0         # basin wall thickness
BEACH_Y = 1300.0      # sand berm runs y +200..+1300, stepping down toward the pool


def platform(b, cx, cy, yaw, w, d, mn, mx):
    """The park's own stone plinth (solid, from under the lowest ground) with a paved deck on
    top (deck top mx + Z_STEP). A pale border band runs round the deck edge, 2 cm proud of it.
    Returns the deck top z."""
    deck = mx + Z_STEP
    ptop = deck - 12.0
    b.box("plinth", "stone", cx, cy, (mn - PLINTH_BELOW + ptop) / 2.0,
          w + 2 * RIM, d + 2 * RIM, ptop - (mn - PLINTH_BELOW), yaw=yaw)
    b.box("deck", "pavers", cx, cy, ptop + 6.0, w, d, 12.0, yaw=yaw)
    # border band: the north/south strips run full length, the east/west strips fit between
    # them, so neighbours butt edge to edge with no coplanar overlap
    for lx, ly, sx, sy in ((0.0, -(d / 2.0 - 30.0), w, 60.0),
                           (0.0, d / 2.0 - 30.0, w, 60.0),
                           (-(w / 2.0 - 30.0), 0.0, 60.0, d - 120.0),
                           (w / 2.0 - 30.0, 0.0, 60.0, d - 120.0)):
        wx, wy = rel(cx, cy, yaw, lx, ly)
        b.box("deck_band", "pavers_light", wx, wy, deck + 1.0, sx, sy, 2.0, yaw=yaw)
    bump("plinth")
    return deck


def wave_pool_walls(f):
    """Basin floor and open water (floor, walls, water, coping: never a slab over the water),
    walls with a 360 cm gap in the east wall for the entry steps, and coping round the rim
    (coping tops sit above the deck, butting the deck edge, never coplanar with it)."""
    x0, x1, y0, y1 = POOL["x0"], POOL["x1"], POOL["y0"], POOL["y1"]
    cx = (x0 + x1) / 2.0
    f.box("pool_floor", "pool_floor", cx, (y0 - WALL_T + 1360.0) / 2.0, POOL_FLOOR - 20.0, POOL_FLOOR,
          x1 - x0 + 2 * WALL_T, 1360.0 - (y0 - WALL_T))
    f.box("pool_water", "water", cx, (y0 + 1340.0) / 2.0, WATER_TOP - 4.0, WATER_TOP,
          x1 - x0, 1340.0 - y0)
    f.box("pool_wall_n", "stone_light", cx, y0 - WALL_T / 2.0, POOL_FLOOR - 20.0, 10.0,
          x1 - x0 + 2 * WALL_T, WALL_T)
    f.box("pool_wall_w", "stone_light", x0 - WALL_T / 2.0, (y0 + y1) / 2.0, POOL_FLOOR - 20.0, 10.0,
          WALL_T, y1 - y0)
    # east wall in two runs: y0..-180 and +180..y1 (the steps land in the gap); each run's
    # coping matches it, so no stub coping crosses the gap
    f.box("pool_wall_e0", "stone_light", x1 + WALL_T / 2.0, (y0 + (-180.0)) / 2.0, POOL_FLOOR - 20.0, 10.0,
          WALL_T, (-180.0) - y0)
    if y1 - 180.0 >= 0.5:
        f.box("pool_wall_e1", "stone_light", x1 + WALL_T / 2.0, (180.0 + y1) / 2.0,
              POOL_FLOOR - 20.0, 10.0, WALL_T, y1 - 180.0)
    # coping strips on the wall tops (top +18, above the deck, butting its edge)
    f.box("pool_coping_n", "stone_white", cx, y0 - WALL_T / 2.0, 10.0, 18.0, x1 - x0 + 2 * WALL_T, WALL_T + 16.0)
    # side copings start past the north coping's edge (y0+8), so no two tops share a patch
    f.box("pool_coping_w", "stone_white", x0 - WALL_T / 2.0, ((y0 + 8.0) + y1) / 2.0, 10.0, 18.0,
          WALL_T + 16.0, y1 - (y0 + 8.0))
    f.box("pool_coping_e0", "stone_white", x1 + WALL_T / 2.0, ((y0 + 8.0) + (-180.0)) / 2.0, 10.0, 18.0,
          WALL_T + 16.0, (-180.0) - (y0 + 8.0))
    if y1 - 180.0 >= 0.5:
        f.box("pool_coping_e1", "stone_white", x1 + WALL_T / 2.0, (180.0 + y1) / 2.0, 10.0, 18.0,
              WALL_T + 16.0, y1 - 180.0)
    # stone curbs where the sand meets the deck and along the beach sides, sunk into the
    # sand (their tops stand above it, never floating over it)
    f.box("beach_coping", "stone_white", cx, 1348.0, -120.0, 12.0, x1 - x0, 32.0)
    f.box("beach_coping_w", "stone_white", x0 - 8.0, (POOL["y1"] + BEACH_Y) / 2.0, -120.0, 12.0,
          32.0, BEACH_Y - POOL["y1"])
    f.box("beach_coping_e", "stone_white", x1 + 8.0, (POOL["y1"] + BEACH_Y) / 2.0, -120.0, 12.0,
          32.0, BEACH_Y - POOL["y1"])
    # underwater ledge along the north and west walls (visible under the surface)
    f.box("pool_ledge_n", "pool_floor", cx, y0 + 40.0, -84.0, -60.0, x1 - x0 - 60.0, 80.0)
    f.box("pool_ledge_w", "pool_floor", x0 + 40.0, (y0 + y1) / 2.0, -84.0, -60.0, 80.0, y1 - y0 - 140.0)
    # entry steps through the east gap: four treads from the deck edge down into the water
    for k, top in enumerate((-20.0, -50.0, -80.0, -110.0)):
        f.box("pool_step", "stone_white", x1 + 70.0 - 60.0 * k, 0.0, top - 40.0, top,
              60.0, 340.0)
    bump("pool walls, coping and steps")


def wave_machine(f):
    """The wave generator on the deep (north) wall: housing behind the wall, three grille
    vents in its face, a cap and a small invented-name plate."""
    x0, x1, y0 = POOL["x0"], POOL["x1"], POOL["y0"]
    cx = (x0 + x1) / 2.0
    f.box("wave_house", "render", cx, y0 - WALL_T - 130.0, 0.0, 260.0, 1300.0, 260.0)
    f.box("wave_cap", "dark_metal", cx, y0 - WALL_T - 130.0, 260.0, 276.0, 1340.0, 300.0)
    for i, dx in enumerate((-420.0, 0.0, 420.0)):
        f.box("wave_vent", "black", cx + dx, y0 - 2.0, -120.0, 0.0, 300.0, 12.0)
        for v in range(5):  # grille bars across each vent mouth, proud of the wall face
            f.box("wave_grille", "steel", cx + dx - 120.0 + 60.0 * v, y0 + 2.0,
                  -120.0, 0.0, 10.0, 8.0)
        f.box("wave_jet", "jet", cx + dx, y0 + 60.0, WATER_TOP - 30.0, WATER_TOP - 8.0, 240.0, 60.0)
    # dark fins up the housing face so it reads as machinery, not a blank wall (kept
    # clear of the centre plate)
    for dx in (-600.0, -450.0, -300.0, 300.0, 450.0, 600.0):
        f.box("wave_fin", "dark_metal", cx + dx, y0 - 36.0, 20.0, 250.0, 12.0, 8.0)
    f.text("wave_plate", "SWELL-9", cx, y0 - WALL_T + 2.0, 120.0, 90.0, (190, 240, 255), yaw=0.0)
    bump("wave machine")


def sand_beach(f, rng):
    """The sand berm sloping into the pool: four stepped slabs down toward the water, a
    darker wet band lying on the top step and foam strips at the waterline."""
    x0, x1, y1 = POOL["x0"], POOL["x1"], POOL["y1"]
    cx, w = (x0 + x1) / 2.0, x1 - x0
    for k, top in enumerate((-6.0, -42.0, -78.0, -114.0)):
        f.box("beach_sand", "sand", cx, y1 + 280.0 * k + 140.0, top - 40.0, top, w, 320.0)
    # wet band lying 2 cm proud on the dry top step, foam strips floating at the waterline
    f.box("beach_wet", "sand_wet", cx, y1 + 230.0, -8.0, -4.0, w - 40.0, 120.0)
    for i in range(4):
        bx = x0 + 260.0 + (w - 520.0) * i / 3.0 + rng.uniform(-30.0, 30.0)
        f.box("beach_foam", "foam", bx, y1 + 300.0 + rng.uniform(-20.0, 20.0), -24.0, -20.0,
              200.0, 22.0, yaw=rng.uniform(-8.0, 8.0))
    bump("sand beach")


def surf_shack(f, rng, lx, ly, yaw, name, boards):
    """A surf shack: white render hut with an open board counter, racked surfboards in
    bright colours outside the front, a fabric awning and a lit sign. Faces yaw."""
    s = f.sub(lx, ly, yaw)
    w, d = 620.0, 460.0
    s.box("shack_plinth", "stone", 0.0, 0.0, -14.0, 6.0, w + 40.0, d + 40.0)
    # back and side walls (front stays open); corner posts and a roof header
    s.box("shack_back", "render", -w / 2.0 + 15.0, 0.0, 6.0, 300.0, 30.0, d)
    s.box("shack_side0", "render", 0.0, -d / 2.0 + 15.0, 6.0, 300.0, w, 30.0)
    s.box("shack_side1", "render", 0.0, d / 2.0 - 15.0, 6.0, 300.0, w, 30.0)
    for sy in (-d / 2.0 + 15.0, d / 2.0 - 15.0):
        s.box("shack_post", "dark_metal", w / 2.0 - 15.0, sy, 6.0, 320.0, 24.0, 24.0)
    s.box("shack_roof", "render", 0.0, 0.0, 300.0, 322.0, w + 60.0, d + 60.0)
    s.box("shack_roof_trim", "dark_metal", 0.0, 0.0, 322.0, 332.0, w + 70.0, d + 70.0)
    # counter with a stone top across the open front, shelves and bottles behind it
    s.box("shack_counter", "render", w / 2.0 - 90.0, 0.0, 6.0, 100.0, 60.0, d - 120.0)
    s.box("shack_top", "stone_white", w / 2.0 - 90.0, 0.0, 100.0, 108.0, 84.0, d - 96.0)
    s.box("shack_shelf", "dark_metal", -w / 2.0 + 60.0, 0.0, 150.0, 158.0, 40.0, d - 160.0)
    for i in range(6):
        by = -d / 2.0 + 110.0 + (d - 220.0) * i / 5.0
        s.cyl("shack_bottle", "flower_gold" if i % 2 else "flower_red", -w / 2.0 + 60.0, by,
              158.0, 184.0, 7.0)
    # board rack outside the front: two rails and bright leaning boards standing on the deck
    for i, mk in enumerate(boards):
        by = -160.0 + 80.0 * i
        s.box("rack_rail", "dark_metal", w / 2.0 + 120.0, by, 6.0, 40.0, 16.0, 300.0)
        s.boxc("surfboard", mk, w / 2.0 + 120.0, by, 100.0, 30.0, 190.0, 9.0, pitch=11.0)
        s.box("board_pad", "black", w / 2.0 + 103.0, by, 96.0, 99.0, 2.0, 60.0)
    # awning over the front on two arms, and a lit name sign panel on the roof edge
    s.box("shack_awning", "awning_teal", w / 2.0 + 130.0, 0.0, 300.0, 312.0, 320.0, d + 40.0)
    for sy in (-d / 2.0 - 10.0, d / 2.0 + 10.0):
        s.bar("shack_arm", "dark_metal", w / 2.0 - 15.0, sy, 320.0, w / 2.0 + 280.0, sy, 306.0, 8.0)
    s.box("shack_sign_panel", "dark_metal", w / 2.0 - 15.0, 0.0, 332.0, 420.0, 8.0, 300.0)
    s.text("shack_sign", name, w / 2.0 - 9.0, 0.0, 376.0, 40.0, (255, 226, 170), yaw=0.0)
    s.light("shack_light", w / 2.0 + 60.0, 0.0, 260.0, 300.0, 800.0)
    bump("surf shacks")


def lifeguard_tower(f, off):
    """A lifeguard tower: four slanted legs with braces, a glazed cabin with a warm
    interior, a front rail, a roof, a flag and a ladder. The cabin front faces off."""
    t = f.sub(300.0, 1560.0, off)
    for sx in (-110.0, 110.0):
        for sy in (-110.0, 110.0):
            t.bar("tower_leg", "stone_white", sx * 1.5, sy * 1.5, 0.0, sx, sy, 330.0, 26.0)
    t.box("tower_brace0", "stone_white", 0.0, 0.0, 120.0, 150.0, 300.0, 20.0)
    t.box("tower_brace1", "stone_white", 0.0, 0.0, 120.0, 150.0, 20.0, 300.0)
    # cabin floor, back/side walls, glazed front band with a warm room behind it
    t.box("tower_floor", "dark_metal", 0.0, 0.0, 330.0, 348.0, 340.0, 340.0)
    t.box("tower_back", "render", -155.0, 0.0, 348.0, 600.0, 30.0, 340.0)
    t.box("tower_side0", "render", 0.0, -155.0, 348.0, 600.0, 340.0, 30.0)
    t.box("tower_side1", "render", 0.0, 155.0, 348.0, 600.0, 340.0, 30.0)
    t.box("tower_inner", "warm_glass", -60.0, 0.0, 360.0, 560.0, 150.0, 280.0)
    for sy in (-100.0, 0.0, 100.0):
        t.box("tower_glass", "glass", 150.0, sy, 420.0, 580.0, 12.0, 92.0)
    t.box("tower_sill", "render", 150.0, 0.0, 380.0, 420.0, 24.0, 340.0)
    t.box("tower_header", "render", 150.0, 0.0, 580.0, 600.0, 24.0, 340.0)
    # front balcony slab, rail, roof with overhang, flag
    t.box("tower_balcony", "dark_metal", 180.0, 0.0, 330.0, 342.0, 60.0, 340.0)
    for sy in (-150.0, 150.0):
        t.box("tower_rail_post", "dark_metal", 200.0, sy, 342.0, 434.0, 10.0, 10.0)
    t.box("tower_rail", "dark_metal", 200.0, 0.0, 424.0, 434.0, 10.0, 310.0)
    t.box("tower_roof", "render", 0.0, 0.0, 600.0, 626.0, 420.0, 420.0)
    t.box("tower_roof_trim", "awning_red", 0.0, 0.0, 626.0, 638.0, 430.0, 430.0)
    t.cyl("tower_flagpole", "steel", -120.0, 120.0, 626.0, 950.0, 5.0)
    t.box("tower_flag", "board_coral", -120.0, 60.0, 880.0, 930.0, 4.0, 120.0)
    # ladder up the back and the LIFEGUARD sign on the cabin front
    for sy in (-40.0, 40.0):
        t.box("tower_ladder_rail", "steel", -176.0, sy, 0.0, 348.0, 8.0, 8.0)
    for k in range(7):
        t.box("tower_rung", "steel", -176.0, 0.0, 30.0 + 45.0 * k, 38.0 + 45.0 * k, 8.0, 88.0)
    t.box("tower_sign_panel", "dark_metal", 162.0, 0.0, 368.0, 432.0, 6.0, 300.0)
    t.text("tower_sign", "LIFEGUARD", 167.0, 0.0, 400.0, 52.0, (255, 90, 80), yaw=0.0)
    t.light("tower_light", 0.0, 0.0, 560.0, 320.0, 900.0)
    bump("lifeguard tower")


def beach_bar(f, rng, name, off):
    """The beach bar: fluted counter with a stone top and LED strip, stools, a back bar
    with lit bottle shelves, a post canopy with a fabric roof and hanging lanterns, a menu
    board and a lit invented-name sign. The counter front faces off (toward the pool)."""
    s = f.sub(1500.0, 800.0, off)
    # counter along ly, customers on +lx
    s.box("bar_plinth", "black", -52.0, 0.0, -2.0, 10.0, 84.0, 380.0)
    s.box("bar_base", "render", -55.0, 0.0, 10.0, 100.0, 66.0, 360.0)
    s.box("bar_top", "stone_white", -48.0, 0.0, 100.0, 108.0, 92.0, 388.0)
    ly = -170.0
    while ly <= 170.0:
        s.box("bar_fin", "dark_metal", -20.0, ly, 14.0, 98.0, 4.0, 8.0)
        ly += 22.0
    s.box("bar_led", "warm_glow", -10.0, 0.0, 98.0, 100.0, 16.0, 330.0)
    for i in range(4):  # stools on the customer side
        sy = -135.0 + 90.0 * i
        s.cyl("stool_base", "black", 60.0, sy, 0.0, 4.0, 20.0)
        s.cyl("stool_post", "steel", 60.0, sy, 4.0, 68.0, 3.0)
        s.cyl("stool_seat", "cushion", 60.0, sy, 68.0, 77.0, 20.0)
    # back bar: shelves with lit bottles and a warm strip under each shelf
    s.box("back_cabinet", "render", -330.0, 0.0, 0.0, 120.0, 60.0, 380.0)
    for z in (150.0, 210.0, 270.0):
        s.box("back_shelf", "dark_metal", -296.0, 0.0, z, z + 6.0, 44.0, 360.0)
        s.box("back_strip", "warm_glow", -296.0, 0.0, z - 4.0, z - 2.0, 40.0, 350.0)
        for i in range(9):
            by = -160.0 + 40.0 * i + rng.uniform(-4.0, 4.0)
            s.cyl("back_bottle", "flower_gold" if (i + int(z)) % 2 else "glass_teal",
                  -296.0, by, z + 6.0, z + 34.0, 7.0)
    s.box("back_panel", "dark_metal", -362.0, 0.0, 120.0, 330.0, 8.0, 380.0)
    # post canopy: four posts, a flat fabric roof with hanging valances, lanterns below
    for sx, sy in ((-260.0, -230.0), (-260.0, 230.0), (120.0, -230.0), (120.0, 230.0)):
        s.box("canopy_post", "dark_metal", sx, sy, 0.0, 330.0, 16.0, 16.0)
    s.box("canopy_roof", "awning_cream", -70.0, 0.0, 330.0, 342.0, 460.0, 520.0)
    s.box("canopy_valance_f", "awning_cream", 160.0, 0.0, 300.0, 330.0, 8.0, 520.0)
    s.box("canopy_valance_b", "awning_cream", -300.0, 0.0, 300.0, 330.0, 8.0, 520.0)
    for sy in (-260.0, 260.0):
        s.box("canopy_valance_s", "awning_cream", -70.0, sy, 300.0, 330.0, 460.0, 8.0)
    s.box("canopy_cap", "dark_metal", -70.0, 0.0, 342.0, 356.0, 60.0, 60.0)
    for i, (lx, ly) in enumerate(((-160.0, -120.0), (-160.0, 120.0), (20.0, 0.0))):
        s.cyl("canopy_cord", "wire", lx, ly, 300.0, 331.0, 1.2)
        s.ell("canopy_lantern", "warm_glow", lx, ly, 288.0, 11.0, 11.0, 13.0)
        if i == 0:
            s.light("bar_light", lx, ly, 282.0, 420.0, 1100.0)
    s.box("bar_sign_panel", "dark_metal", -280.0, 0.0, 342.0, 420.0, 10.0, 320.0)
    s.text("bar_sign", name, -273.0, 0.0, 381.0, 40.0, (255, 200, 140), yaw=0.0)
    s.box("menu_board", "black", 130.0, -140.0, 120.0, 220.0, 8.0, 120.0)
    for my in (-190.0, -90.0):
        s.box("menu_leg", "dark_metal", 130.0, my, 0.0, 120.0, 8.0, 8.0)
    s.text("menu_text", "SWELL MENU", 136.0, -140.0, 200.0, 18.0, (255, 226, 170), yaw=0.0)
    bump("beach bar")


def daybed(f, lx, ly, yaw, canopy_mk):
    """A beach daybed: a low platform with a cushion pad, bolster pillows, a folded towel,
    four posts and a fabric canopy. Faces yaw."""
    d = f.sub(lx, ly, yaw)
    d.box("daybed_base", "dark_metal", 0.0, 0.0, 0.0, 36.0, 220.0, 200.0)
    d.box("daybed_pad", "cushion", 0.0, 0.0, 36.0, 52.0, 200.0, 180.0)
    d.box("daybed_bolster", "cushion", -80.0, 0.0, 52.0, 72.0, 24.0, 150.0)
    for sgn in (-1.0, 1.0):
        d.box("daybed_pillow", "flower_white", -52.0, sgn * 45.0, 52.0, 64.0, 30.0, 40.0)
    d.box("daybed_towel", "flower_gold", 50.0, 0.0, 52.0, 55.0, 70.0, 50.0)
    for sx in (-100.0, 100.0):
        for sy in (-90.0, 90.0):
            d.box("daybed_post", "dark_metal", sx, sy, 0.0, 250.0, 10.0, 10.0)
    d.box("daybed_canopy", canopy_mk, 0.0, 0.0, 250.0, 262.0, 240.0, 220.0)
    d.box("daybed_valance", canopy_mk, 110.0, 0.0, 226.0, 250.0, 6.0, 210.0)
    bump("daybeds")


def lounger(f, lx, ly, yaw):
    """A poolside lounger: a dark frame, a cushion pad, a stepped reclined back, a towel."""
    lf = f.sub(lx, ly, yaw)
    for u in (-68.0, 68.0):
        for v in (-24.0, 24.0):
            lf.box("lounger_leg", "black", u, v, 0.0, 30.0, 6.0, 6.0)
    lf.box("lounger_frame", "dark_metal", 0.0, 0.0, 30.0, 38.0, 176.0, 64.0)
    lf.box("lounger_pad", "cushion", 0.0, 0.0, 38.0, 48.0, 168.0, 58.0)
    lf.box("lounger_back0", "cushion", -82.0, 0.0, 38.0, 52.0, 14.0, 58.0)
    lf.box("lounger_back1", "cushion", -90.0, 0.0, 52.0, 86.0, 14.0, 58.0)
    lf.box("lounger_towel", "flower_white", 30.0, 0.0, 48.0, 51.0, 100.0, 40.0)
    bump("loungers")


def umbrella(f, lx, ly, mk):
    """A parasol: a weighted base, a pole, a fabric cone canopy and a finial ball."""
    f.cyl("umb_base", "dark_metal", lx, ly, 0.0, 9.0, 26.0)
    f.cyl("umb_pole", "steel", lx, ly, 9.0, 245.0, 2.5)
    f.cone("umb_canopy", mk, lx, ly, 275.0, 60.0, 145.0)
    f.ell("umb_finial", "brass", lx, ly, 309.0, 5.0, 5.0, 5.0)
    bump("umbrellas")


def palm(f, rng, lx, ly, z0, h, uplight=True, light=False):
    """A palm with an uplight: the real SM_ext_palm mesh scaled to h above the soil when
    it loads, else a slim ringed trunk with a slight lean and a leaf-card crown. The rng
    draws are the same either way, so every later jittered piece lands where it landed."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    fronds = [(k * 360.0 / 9.0 + rng.uniform(-8.0, 8.0), rng.uniform(-30.0, 30.0)) for k in range(9)]
    if "palm" in REAL:               # pivot at the base; bounds height set the scale at load
        s = h / PALM_H[0]
        f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, z0, yaw=la, sx=s)
        bump("palms real")
        if uplight:
            f.cyl("palm_uplight", "bulb_warm", lx, ly, z0 + 2.0, z0 + 7.0, 18.0)
            f.ell("palm_uplight_glow", "warm_glow", lx, ly, z0 + 14.0, 24.0, 24.0, 10.0)
        if light:
            f.light("palm_light", lx, ly, z0 + 120.0, 200.0, 700.0)
        bump("palms")
        return
    segs, sh = 7, (h - 60.0) / 7.0
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "palm_bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    for a, tilt in fronds:  # leaf-card crown, no smooth blobs
        if "leaf" in REAL:
            f.mesh("palm_leaf", MESH_PATHS["leaf"], None, x, y, top + 30.0, yaw=a, pitch=tilt, sx=2.6)
        else:
            f.ell("palm_leaf", "leaf", x, y, top + 30.0, 120.0, 26.0, 8.0, yaw=a, pitch=tilt)
    f.ell("palm_nuts", "flower_gold", x, y, top, 22.0, 22.0, 22.0)
    if uplight:
        f.cyl("palm_uplight", "bulb_warm", lx, ly, z0 + 2.0, z0 + 7.0, 18.0)
        f.ell("palm_uplight_glow", "warm_glow", lx, ly, z0 + 14.0, 24.0, 24.0, 10.0)
    if light:
        f.light("palm_light", lx, ly, z0 + 120.0, 200.0, 700.0)
    bump("palms")


def planter_bed(f, rng, lx, ly, length, width):
    """A long low stone planter with clipped shrubs and a flower edge."""
    h, t = 40.0, 16.0
    x0, x1, y0, y1 = lx - length / 2.0, lx + length / 2.0, ly - width / 2.0, ly + width / 2.0
    for i, (a0, a1, b0, b1) in enumerate(((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1),
                                         (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t))):
        f.box("bed_wall", "stone", (a0 + a1) / 2.0, (b0 + b1) / 2.0, -2.0, h, a1 - a0, b1 - b0)
        if i < 2:
            f.box("bed_cap", "stone_white", (a0 + a1) / 2.0, (b0 + b1) / 2.0, h, h + 4.0,
                  a1 - a0 + 4.0, b1 - b0)
        else:
            f.box("bed_cap", "stone_white", (a0 + a1) / 2.0, (b0 + b1) / 2.0, h, h + 4.0,
                  a1 - a0, b1 - b0 - 4.0)
    f.box("bed_soil", "soil", lx, ly, h - 6.0, h, length - 2 * t, width - 2 * t)
    n = max(2, int(length / 90.0))
    for i in range(n):
        x = lx - length / 2.0 + 60.0 + (length - 120.0) * i / max(1, n - 1)
        if "shrub" in REAL:
            f.mesh("bed_shrub", MESH_PATHS["shrub"], None, x, ly, h,
                   yaw=float((int(x * 3) + int(ly * 7)) % 360), sx=0.55)
        else:
            f.ell("bed_shrub", "box_leaf", x, ly, h + 28.0, 28.0, width * 0.22, 28.0)
        if i % 2 == 0:
            f.ell("bed_flower", "flower_red", x + 16.0, ly - width * 0.18, h + 22.0, 11.0, 10.0, 8.0)
    bump("planter beds")


def lamp_post(f, lx, ly, h=420.0, light=False):
    """A slim path light: a dark pole on a base plate, a lit head with a glowing underside."""
    f.cyl("lamp_base", "dark_metal", lx, ly, -2.0, 12.0, 16.0)
    f.cyl("lamp_pole", "dark_metal", lx, ly, 10.0, h - 40.0, 5.0)
    f.box("lamp_head", "brass", lx, ly, h - 44.0, h - 30.0, 26.0, 26.0)
    f.box("lamp_glow", "warm_glow", lx, ly, h - 46.0, h - 44.0, 22.0, 22.0)
    if light:
        f.light("path_light", lx, ly, h - 60.0, 260.0, 650.0, (255, 210, 160))
    bump("path lamps")


def bollard(f, lx, ly):
    """A black path bollard with a glowing head band."""
    f.cyl("bollard_body", "black", lx, ly, 0.0, 70.0, 11.0)
    f.cyl("bollard_band", "warm_glow", lx, ly, 52.0, 60.0, 11.5)
    f.cyl("bollard_cap", "black", lx, ly, 70.0, 74.0, 12.0)
    bump("bollards")


def tiki_torch(f, lx, ly, light=False):
    """A tiki torch: dark base, bamboo shaft with brass bands, brass cup, flame and glow."""
    f.cyl("torch_base", "dark_metal", lx, ly, -2.0, 5.0, 12.0)
    f.cyl("torch_shaft", "awning_cream", lx, ly, 5.0, 155.0, 2.6)
    f.cyl("torch_band", "brass", lx, ly, 150.0, 157.0, 3.2)
    f.cyl("torch_cup", "brass", lx, ly, 155.0, 167.0, 5.0)
    f.ell("torch_flame", "flame", lx, ly, 185.0, 4.0, 4.0, 18.0)
    f.ell("torch_glow", "warm_glow", lx, ly, 178.0, 9.0, 9.0, 12.0)
    if light:
        f.light("torch_light", lx, ly, 190.0, 170.0, 520.0, (255, 172, 96))
    bump("tiki torches")


def festoon(f, p0, p1, sag=55.0):
    """One sagging festoon wire between two frame points (lx, ly, z): wire segments and bulbs."""
    w0 = f.world(p0[0], p0[1])
    w1 = f.world(p1[0], p1[1])
    z0, z1 = f.oz + p0[2], f.oz + p1[2]
    span = math.hypot(w1[0] - w0[0], w1[1] - w0[1])
    sag = min(sag, span * 0.08)
    n = max(4, int(math.ceil(span / 260.0)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((w0[0] + (w1[0] - w0[0]) * t, w0[1] + (w1[1] - w0[1]) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        # positive pitch raises local +x (the wire's own direction)
        f.b.box("festoon_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
                math.degrees(math.atan2(dz, hl)))
        bump("festoon spans")
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("festoon_holder", "black", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        f.b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 8.0,
                4.0, 4.0, 5.5)
        bump("festoon bulbs")


def bistro_set(f, rng, lx, ly):
    """A round cafe table with two chairs facing it."""
    f.cyl("bistro_base", "black", lx, ly, 0.0, 3.0, 24.0)
    f.cyl("bistro_post", "black", lx, ly, 3.0, 72.0, 3.0)
    f.cyl("bistro_top", "table_top", lx, ly, 72.0, 76.0, 38.0)
    f.cyl("bistro_drink", "flower_gold", lx + 10.0, ly - 8.0, 76.0, 88.0, 4.0)
    for sgn, dyaw in ((1.0, 180.0), (-1.0, 0.0)):
        cf = f.sub(lx + sgn * 62.0, ly, dyaw)
        cf.box("bistro_seat", "dark_metal", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("bistro_back", "dark_metal", -20.0, 0.0, 48.0, 86.0, 4.0, 40.0)
        for u in (-18.0, 18.0):
            for v in (-18.0, 18.0):
                cf.box("bistro_leg", "dark_metal", u, v, 0.0, 44.0, 4.0, 4.0)
    bump("bistro sets")


def entry_sign(f, name):
    """The park's entrance sign by the south steps: two stone pillars, a panel and a lit
    invented name facing the entrance."""
    for sx in (1150.0, 1650.0):
        f.box("sign_pillar", "stone", sx, 1950.0, -2.0, 300.0, 60.0, 60.0)
    f.box("sign_panel", "dark_metal", 1400.0, 1950.0, 210.0, 290.0, 560.0, 30.0)
    f.box("sign_cap", "stone_white", 1400.0, 1950.0, 290.0, 302.0, 574.0, 44.0)
    f.text("park_sign", name, 1400.0, 1932.0, 250.0, 60.0, (255, 236, 200), yaw=90.0)
    f.light("sign_light", 1400.0, 1880.0, 250.0, 300.0, 800.0)
    bump("entry sign")


def steps_down(b, clear, f, mn, deck, what):
    """Stone steps from the deck's south edge down to the traced ground when the deck
    stands more than 25 cm proud there."""
    gx, gy = f.world(1400.0, PARK_D / 2.0 + 260.0)
    gz = clear.ground(gx, gy)
    if gz is None:
        log(f"  steps at {what}: no ground outside the deck, none built")
        return 0
    drop = deck - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n < 1 or n > 12 or drop / n > 17.5:
        log(f"  steps at {what}: drop {drop:.0f} cm too steep for {n} risers, none built")
        return 0
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    cxw, cyw = f.world(1400.0, PARK_D / 2.0 + run / 2.0 + 4.0)
    x0, x1, y0, y1 = rect_bounds(cxw, cyw, 980.0, run + 80.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, gz - 40.0, deck, margin=0.0, what=what):
        return 0
    for k in range(n - 1):
        cly = PARK_D / 2.0 + 17.0 + 34.0 * k
        top = -rise * (k + 1)
        f.box("step_tread", "stone_light", 1400.0, cly, gz - 40.0 - deck, top, 900.0, 34.0)
    for sgn in (-1.0, 1.0):
        f.box("step_cheek", "stone", 1400.0 + sgn * 470.0, PARK_D / 2.0 + run / 2.0,
              gz - 40.0 - deck, 8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, gz - 40.0, deck)
    bump("step flights")
    return n


# ------------------------------------------------------------------ the park
def build_park(f, rng, name, bar_name):
    """Everything in one surf lagoon park (local coords, deck top = frame oz). Fronts face
    the pool centre, so every seat looks at the water whatever yaw the park was built at."""
    pcx, pcy = -1200.0, -710.0  # pool centre

    def face(px, py):
        return math.degrees(math.atan2(pcy - py, pcx - px)) - f.yaw

    wave_pool_walls(f)
    wave_machine(f)
    sand_beach(f, rng)
    # surf shacks on the east deck, fronts facing the pool
    surf_shack(f, rng, 700.0, -1400.0, face(700.0, -1400.0), "BOARDS & WAX",
               ["board_teal", "board_coral", "board_sun"])
    surf_shack(f, rng, 700.0, -400.0, face(700.0, -400.0), "REEF RENTALS",
               ["board_navy", "board_coral", "board_teal"])
    lifeguard_tower(f, face(300.0, 1560.0))
    beach_bar(f, rng, bar_name, face(1500.0, 800.0))
    # daybeds facing the pool, loungers facing the water, bistro sets by the bar
    daybed(f, 1500.0, 1600.0, face(1500.0, 1600.0), "awning_cream")
    daybed(f, 2300.0, 1600.0, face(2300.0, 1600.0), "awning_teal")
    for i, ux in enumerate((-2100.0, -1500.0, -900.0, -300.0)):
        lounger(f, ux, 1750.0, face(ux, 1750.0))
        if i % 2 == 0:
            umbrella(f, ux + 300.0, 1600.0, "awning_red" if i % 4 == 0 else "umbrella")
    bistro_set(f, rng, 2250.0, 800.0)
    bistro_set(f, rng, 2250.0, 100.0)
    # planting: corner palms with uplights, beds on the east deck, torches on the beach
    palm(f, rng, -2300.0, -1900.0, 0.0, rng.uniform(650.0, 850.0), light=True)
    palm(f, rng, 2350.0, -1900.0, 0.0, rng.uniform(650.0, 850.0))
    palm(f, rng, -2300.0, 1900.0, 0.0, rng.uniform(650.0, 850.0))
    palm(f, rng, -600.0, 1900.0, 0.0, rng.uniform(600.0, 800.0))
    planter_bed(f, rng, 2200.0, -100.0, 500.0, 130.0)
    planter_bed(f, rng, 2200.0, 1100.0, 500.0, 130.0)
    for i, tx in enumerate(range(-2200, 1, 550)):
        tiki_torch(f, float(tx), 1400.0, light=(i == 1))
    lamp_post(f, 900.0, 1950.0, light=True)
    lamp_post(f, 1900.0, 1950.0)
    for bx in (900.0, 1400.0, 1900.0):
        bollard(f, bx, 2050.0)
    # festoon wires over the bar court: four poles, wires round all sides
    pole_tops = []
    for px, py in ((900.0, 300.0), (900.0, 1300.0), (2100.0, 300.0), (2100.0, 1300.0)):
        f.cyl("festoon_pole", "dark_metal", px, py, 0.0, 5.0, 12.0)
        f.cyl("festoon_pole", "dark_metal", px, py, 5.0, 320.0, 4.0)
        pole_tops.append((px, py, 314.0))
        bump("festoon poles")
    for i in range(4):
        p0 = (pole_tops[i][0], pole_tops[i][1], pole_tops[i][2])
        p1 = (pole_tops[(i + 1) % 4][0], pole_tops[(i + 1) % 4][1], pole_tops[(i + 1) % 4][2])
        festoon(f, p0, p1)
    entry_sign(f, name)
    f.light("deck_wash", -1200.0, -700.0, 320.0, 380.0, 1300.0, (190, 225, 255))
    bump("surf parks")


# ------------------------------------------------------------------ ground scan and spot search
GROUND_WORDS = ("deck", "paving", "pave", "sand", "lawn", "court", "plinth", "pad", "lot", "ground",
                "landscape", "terrain", "walk", "plaza", "floor", "slab", "boardwalk", "stone",
                "marble", "inlay", "grass")
BLOCK_WORDS = ("water", "pool", "lagoon", "roof", "podium", "glass", "umb", "cabana", "canopy", "pergola",
               "wall", "rail", "sign", "house", "gar_slab", "rt_deck", "htl_", "villa_body",
               "villa_core", "bc_house", "sofa", "chair", "lounger", "daybed", "table", "bench",
               "fire", "fountain", "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower", "topiary",
               "bar_counter", "bar_top", "bar_back", "counter", "road", "street", "avenue", "asphalt",
               "kerb", "curb", "lane", "junction", "crossing", "tram", "car_", "veh_",
               "rsrx_", "amwpx_", "bchrx_", "r3tr_", "grdx_", "shotx_")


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
    """True when a traced hit names a surface a park may stand on (never water, a roof, a
    road, furniture or another job's footprint)."""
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


def try_spot(clear, cx, cy, yaw, w, d, h, max_range, what):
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
    if max(qz) - min(qz) > max_range + 100.0:
        return None, f"ground varies over {max_range:.0f} cm"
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
    if mx - mn > max_range:
        return None, f"ground varies over {max_range:.0f} cm"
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


def find_block_spot(clear, block_order, w, d, h, max_range, what):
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
            got, reason = try_spot(clear, cx, cy, yaw, w, d, h, max_range, what)
            if got is not None:
                mn, mx, aabb = got
                return {"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                        "where": f"block {block}"}, tally
            tally[reason] = tally.get(reason, 0) + 1
    return None, tally


def find_rim_spot(clear, band, yaw, w, d, h, max_range, what):
    """The first clear dry level spot in a rim band (1000 cm candidate grid), or (None, tally)."""
    tally = {}
    x0, x1, y0, y1 = band
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * (w / 2.0 + RIM) + abs(math.sin(r)) * (d / 2.0 + RIM)
    hy = abs(math.sin(r)) * (w / 2.0 + RIM) + abs(math.cos(r)) * (d / 2.0 + RIM)
    gx0, gx1 = x0 + hx + 100.0, x1 - hx - 100.0
    gy0, gy1 = y0 + hy + 100.0, y1 - hy - 100.0
    if gx0 > gx1 or gy0 > gy1:
        return None, {"band too narrow for the footprint": 1}
    nx = max(1, int((gx1 - gx0) / 1000.0))
    ny = max(1, int((gy1 - gy0) / 1000.0))
    for i in range(nx + 1):
        for j in range(ny + 1):
            cx = gx0 + (gx1 - gx0) * i / max(1, nx)
            cy = gy0 + (gy1 - gy0) * j / max(1, ny)
            if not clear_of_roads(cx, cy, yaw, w, d):
                tally["too near a ring-3 road"] = tally.get("too near a ring-3 road", 0) + 1
                continue
            got, reason = try_spot(clear, cx, cy, yaw, w, d, h, max_range, what)
            if got is not None:
                mn, mx, aabb = got
                return {"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                        "where": f"rim band {band}"}, tally
            tally[reason] = tally.get(reason, 0) + 1
    return None, tally


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    load_real_meshes()          # same: a missing mesh only switches builders to their fallback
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
        rng = random.Random(1000 + idx)
        rim_first = idx >= 1
        tally = {}
        spot = None
        if rim_first:
            for band, yaw in ((SOUTH_BAND, -90.0), (WEST_BAND, 180.0)):
                spot, t2 = find_rim_spot(clear, band, yaw, PARK_W, PARK_D, PARK_H, MAX_RANGE_RIM, name)
                for k, v in t2.items():
                    tally[k] = tally.get(k, 0) + v
                if spot is not None:
                    break
            if spot is None:
                spot, t2 = find_block_spot(clear, block_order, PARK_W, PARK_D, PARK_H,
                                           MAX_RANGE_BLOCK, name)
                for k, v in t2.items():
                    tally[k] = tally.get(k, 0) + v
        else:
            spot, t2 = find_block_spot(clear, block_order, PARK_W, PARK_D, PARK_H,
                                       MAX_RANGE_BLOCK, name)
            for k, v in t2.items():
                tally[k] = tally.get(k, 0) + v
            if spot is None:
                for band, yaw in ((SOUTH_BAND, -90.0), (WEST_BAND, 180.0)):
                    spot, t2 = find_rim_spot(clear, band, yaw, PARK_W, PARK_D, PARK_H,
                                             MAX_RANGE_RIM, name)
                    for k, v in t2.items():
                        tally[k] = tally.get(k, 0) + v
                    if spot is not None:
                        break
        if spot is None:
            for k, v in tally.items():
                tally_all[k] = tally_all.get(k, 0) + v
            log(f"no spot for {name}: {tally}")
            SKIPPED.append(name)
            continue
        park = Batch()
        snap = park.snapshot()
        try:
            deck = platform(park, spot["cx"], spot["cy"], spot["yaw"], PARK_W, PARK_D,
                            spot["mn"], spot["mx"])
            f = Frame(park, spot["cx"], spot["cy"], deck, spot["yaw"])
            build_park(f, rng, name, bar_name)
            steps_down(park, clear, f, spot["mn"], deck, f"{name} steps")
        except Exception:
            park.rollback(snap)
            log(f"builder failed for {name}, spot skipped\n{traceback.format_exc()}")
            SKIPPED.append(name)
            continue
        master.merge(park)
        x0, x1, y0, y1 = spot["aabb"]
        clear.claim(x0, x1, y0, y1, spot["mn"] - PLINTH_BELOW - 20.0, spot["mx"] + Z_STEP + PARK_H)
        built.append((name, spot))
        log(f"built {name} ({PARK_W / 100:.0f}x{PARK_D / 100:.0f} m) at "
            f"({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f}, {spot['where']}, "
            f"ground {spot['mn']:.0f}..{spot['mx']:.0f}")
    master.flush()
    log(f"parks built: {len(built)}; skipped: {SKIPPED or 'none'}")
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
